#!/usr/bin/env python3
"""Resumable whole-game GT Legends -> GTR2 location conversion.

Discovers every GTL location tree under ``GameData/Locations``, converts each
with ``gtl_to_gtr2.convert_tree()`` using GTR2 config templates (same-name
counterparts where available, otherwise 3Anderstorp substitutes), validates the
result with ``validate_gtr2_tree()``, and records a manifest so unchanged
locations are skipped on later runs.

This is structural/offline validation only, not in-game acceptance.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import gtl_to_gtr2 as gtl

from rf1_whole_game import (_atomic_write_json, _known_archives, _run_deltas,
                            _postpass_cross_track_masfiles, _corpus_root,
                            _source_stamp, _rf1_texture_extension_postpass)

_MANIFEST = "gtl-manifest.json"
_REPORT = "gtl-conversion-report.json"
_MODULES = ("gtl_whole_game", "rf1_whole_game", "gtl_to_gtr2", "gmt_format", "gmt_layout",
            "gmt_semantic", "text_convert")
# Source config suffixes that gtl_to_gtr2 can adapt from a GTR2 template.
_TEMPLATE_SUFFIXES = (".gdb", ".aiw", ".ani", ".car", ".rcd", ".hdc", ".aud")
_GENERIC = {"gdb": "3Anderstorp.gdb", "aiw": "3Anderstorp.AIW",
            "ani": "3Anderstorp.ani", "car": "3Anderstorp.car",
            "rcd": "3Anderstorp.rcd", "hdc": "3Anderstorp.hdc",
            "aud": "3Anderstorp.aud"}


def discover(root: str | Path) -> list[Path]:
    """Enumerate GTL location directories that declare a ``.trk``."""
    base = Path(root)
    if not base.is_dir():
        return []
    return [p for p in sorted(base.iterdir())
            if p.is_dir() and p.name.lower() != "shared"
            and any(f.suffix.lower() == ".trk" for f in p.glob("*") if f.is_file())]


def _fingerprint() -> tuple[str, list[str]]:
    digest = hashlib.sha256()
    module_root = Path(__file__).resolve().parent
    for name in _MODULES:
        path = module_root / f"{name}.py"
        if path.is_file():
            digest.update(name.encode())
            digest.update(path.read_bytes())
            digest.update(b"\0")
    return digest.hexdigest(), list(_MODULES)


def _templates(source_root: Path) -> dict[str, Path]:
    """Map source config basenames to same-name or generic GTR2 templates."""
    gtr_locations = _corpus_root() / "GTR2Steam" / "GameData" / "Locations"
    generic_dir = gtr_locations / "Anderstorp"
    if not generic_dir.is_dir():
        return {}
    generic = {p.name.lower(): p for p in generic_dir.iterdir() if p.is_file()}
    result: dict[str, Path] = {}
    for source in discover(source_root):
        counterpart = gtr_locations / source.name
        if counterpart.is_dir():
            for p in counterpart.iterdir():
                if p.is_file() and p.suffix.lower() in _TEMPLATE_SUFFIXES:
                    result[p.name.lower()] = p
        for p in source.iterdir():
            if not p.is_file() or p.suffix.lower() not in _TEMPLATE_SUFFIXES:
                continue
            key = p.name.lower()
            if key not in result:
                substitute = generic.get(_GENERIC.get(p.suffix.lower()[1:], "").lower())
                if substitute is not None:
                    # Key stays the source basename: gtl_to_gtr2 matches by it.
                    result[key] = substitute
    return result


def convert_one(source: Path, out: Path, templates: dict[str, Path],
                known: set[str], *,
                stock_teammaps2_truck_aliases: bool = False) -> tuple[dict, dict]:
    report = gtl.convert_tree(source, out, include_others=False,
                              templates=templates)
    postpass = _rf1_texture_extension_postpass(
        source, out, (),
        stock_teammaps2_truck_aliases=stock_teammaps2_truck_aliases)
    key = ('texture_extension_postpass' if stock_teammaps2_truck_aliases
           else 'source_backed_texture_extension_postpass')
    report[key] = postpass
    local = {p.name.lower() for p in out.rglob("*")
             if p.is_file() and p.suffix.lower() == ".gtr"}
    problems = gtl.validate_gtr2_tree(out, known | local)
    return report, {"ok": not problems, "problems": problems[:20],
                    "problem_count": len(problems)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("game_data", help="GTL GameData directory (read-only)")
    ap.add_argument("target", help="writable output tree")
    ap.add_argument("--limit", type=int, help="convert at most N locations")
    ap.add_argument("--only", action="append", default=[],
                    help="only convert names containing this text (repeatable)")
    ap.add_argument("--no-resume", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--stock-teammaps2-truck-aliases", action="store_true",
                    help="opt in to stock TeamMaps2 DDS names for GTL truck textures")
    args = ap.parse_args(argv)

    try:
        source_root = Path(args.game_data) / "Locations"
        target = Path(args.target)
        target.mkdir(parents=True, exist_ok=True)
        manifest_path = target / _MANIFEST
        report_path = target / _REPORT
        manifest = (json.loads(manifest_path.read_text())
                    if manifest_path.is_file() else {})
        prior = {}
        if report_path.is_file():
            try:
                prior = {r["key"]: r for r in
                         json.loads(report_path.read_text()).get("results", [])
                         if r.get("key")}
            except json.JSONDecodeError:
                prior = {}
        version, modules = _fingerprint()
        # The opt-in changes output bytes; a successful default-mode manifest
        # must not skip the new conversion (or vice versa).
        if args.stock_teammaps2_truck_aliases:
            version = hashlib.sha256((version + ':stock-teammaps2-truck-aliases').encode()).hexdigest()
        items = discover(source_root)
        if args.only:
            wanted = tuple(word.lower() for word in args.only)
            items = [p for p in items
                     if any(word in p.name.lower() for word in wanted)]
        if args.limit is not None:
            items = items[:max(0, int(args.limit))]

        templates = _templates(source_root)
        known = _known_archives(target, source_root)
        started = time.time()
        results = []
        skipped = converted = invalid = errors = 0
        for source in items:
            key = f"track:{source.name}"
            out = target / "Locations" / source.name
            stamp = _source_stamp(source)
            entry = manifest.get(key)
            if (not args.no_resume and entry and entry.get("stamp") == stamp
                    and entry.get("version") == version and entry.get("ok")
                    and out.is_dir()):
                skipped += 1
                results.append({"key": key, "status": "skipped"})
                continue
            if args.dry_run:
                results.append({"key": key, "status": "planned"})
                continue
            try:
                report, validation = convert_one(
                    source, out, templates, known,
                    stock_teammaps2_truck_aliases=args.stock_teammaps2_truck_aliases)
                ok = validation["ok"] and "error" not in report
                manifest[key] = {"stamp": stamp, "version": version, "ok": ok,
                                 "converted_at": datetime.now(timezone.utc).isoformat(),
                                 "report": report, "validation": validation}
                results.append({"key": key, "status": "converted" if ok else "invalid",
                                "report": report, "validation": validation})
                if ok:
                    converted += 1
                else:
                    invalid += 1
            except Exception as exc:
                errors += 1
                manifest[key] = {"stamp": stamp, "version": version, "ok": False,
                                 "error": f"{type(exc).__name__}: {exc}"}
                results.append({"key": key, "status": "error",
                                "error": f"{type(exc).__name__}: {exc}"})
            if out.is_dir():
                known.update(p.name.lower() for p in out.rglob("*.gtr")
                             if p.is_file())
            _atomic_write_json(manifest_path, manifest)

        if not args.dry_run:
            invalid, converted = _postpass_cross_track_masfiles(
                results, manifest, known, invalid, converted)
            _atomic_write_json(manifest_path, manifest)

        deltas = _run_deltas(prior, results)
        regressions = [key for key, delta in deltas.items()
                       if not delta.get("new_item") and any(delta.values())]
        summary = {"source": str(source_root), "target": str(target),
                   "version": version[:16], "pipeline_modules": modules,
                   "items": len(items), "converted": converted, "skipped": skipped,
                   "invalid": invalid, "errors": errors,
                   "duration_s": round(time.time() - started, 1),
                   "run_delta": {
                       "items_with_new_problems": len(regressions),
                       "new_items": sum(1 for d in deltas.values() if d.get("new_item")),
                       "new_unresolved_refs": sum(len(d.get("unresolved_refs", []))
                                                  for d in deltas.values()),
                       "new_validation_errors": sum(len(d.get("validation_errors", []))
                                                    for d in deltas.values()),
                       "new_failed_meshes": sum(len(d.get("failed_meshes", []))
                                                for d in deltas.values()),
                       "regressed_items": regressions,
                   }}
        if not args.dry_run:
            _atomic_write_json(report_path, {"summary": summary, "results": results,
                                             "run_deltas": deltas})
        print(json.dumps(summary, indent=2))
        return 0 if invalid == 0 and errors == 0 else 1
    except (OSError, json.JSONDecodeError) as exc:
        print(f"gtl_whole_game: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
