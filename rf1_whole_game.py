#!/usr/bin/env python3
"""Resumable whole-game rFactor -> GTR2 location conversion.

Discovers every rFactor location tree under ``GameData/Locations`` (a location
may hold several layout variants), converts each with ``text_convert``'s
semantic archive bridge, adapts configs from GTR2 templates, converts the
shared ``commonmaps.mas``, and validates the resulting tree. Results are
recorded in a manifest so interrupted runs resume without reconverting inputs.

This is structural/offline validation only, not in-game acceptance.
"""
from __future__ import annotations
from corpus_paths import CORPUS_ROOT

import argparse
import ast
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import gtl_to_gtr2 as gtl
import text_convert as tc

_MANIFEST = "rf1-manifest.json"
_REPORT = "rf1-conversion-report.json"
_PIPELINE_ROOTS = ("rf1_whole_game", "text_convert", "rf1_to_gtr2",
                   "gtl_to_gtr2", "gmt_format", "gmt_layout", "gmt_semantic")
_TEMPLATE_LAYOUT = "Anderstorp"


def _run_deltas(prior: dict, results: list[dict]) -> dict:
    """Highlight problems newly introduced by this run's converted items.

    Mirrors race07_whole_game._run_deltas: skipped items are carried forward
    unchanged and produce no delta; new items are reported as such rather than
    as regressions.
    """
    def snapshot(result: dict) -> dict:
        report = result.get("report") or {}
        validation = result.get("validation") or {}
        return {
            "status": result.get("status"),
            "unresolved": set(report.get("unresolved_refs") or []) |
            set(report.get("unresolved_cas_refs") or []),
            "failed_meshes": set(report.get("failed_meshes") or []),
            "errors": set(validation.get("errors") or []),
            "warnings": set((report.get("physics") or {}).get("warnings") or []),
        }

    deltas = {}
    for result in results:
        if result.get("status") == "skipped":
            continue
        key = result["key"]
        before = prior.get(key)
        old, new = snapshot(before or {}), snapshot(result)
        delta = {
            "validation_errors": sorted(new["errors"] - old["errors"]),
            "unresolved_refs": sorted(new["unresolved"] - old["unresolved"]),
            "failed_meshes": sorted(new["failed_meshes"] - old["failed_meshes"]),
            "physics_warnings": sorted(new["warnings"] - old["warnings"]),
        }
        if (new["status"] in ("invalid", "error") and
                old["status"] not in ("invalid", "error")):
            delta["status"] = (f"{old['status']}->{new['status']}"
                               if old["status"] else new["status"])
        if before is None:
            delta["new_item"] = True
        deltas[key] = {k: v for k, v in delta.items() if v}
    return deltas


def discover(root: str | Path) -> list[Path]:
    """Enumerate location directories containing ``.scn`` or ``.trk`` files.

    rFactor-lineage titles declare a layout through ``.scn`` (converted to TRK
    by :mod:`text_convert`), while GTR2-era titles such as GT Legends and BMW M3
    Challenge ship ``.trk`` directly. Accepting both keeps one driver usable
    across the lineage; no existing rF1/GSC directory gains a second match
    (verified across RF1Vanilla, GameStockCar, GTLSteam, BMWM3Challenge).
    """
    base = Path(root)
    if not base.is_dir():
        return []
    return [p for p in sorted(base.iterdir())
            if p.is_dir() and any(f.suffix.lower() in (".scn", ".trk")
                                  for f in p.rglob("*") if f.is_file())]


def _source_stamp(path: Path) -> str:
    """Path-sensitive stamp of every source file under one location."""
    digest = hashlib.sha256()
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames.sort()
        for name in sorted(filenames):
            p = Path(dirpath) / name
            try:
                stat = p.stat()
            except OSError:
                continue
            digest.update(str(p.relative_to(path)).encode("utf-8", "replace"))
            digest.update(b"\0")
            digest.update(f"{stat.st_size}:{stat.st_mtime_ns}".encode())
            digest.update(b"\n")
    return digest.hexdigest()


def _pipeline_fingerprint() -> tuple[str, list[str]]:
    """Hash the converter closure so manifest entries expire with code edits."""
    here = Path(__file__).resolve().parent
    queue = list(_PIPELINE_ROOTS)
    seen: set[str] = set()
    digest = hashlib.sha256()
    while queue:
        name = queue.pop(0)
        if name in seen:
            continue
        path = here / f"{name}.py"
        if not path.is_file():
            continue
        seen.add(name)
        data = path.read_bytes()
        digest.update(name.encode())
        digest.update(data)
        digest.update(b"\0")
        try:
            tree = ast.parse(data, filename=str(path))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            modules = []
            if isinstance(node, ast.Import):
                modules = [alias.name.split(".")[0] for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                modules = [node.module.split(".")[0]]
            for module in modules:
                if (here / f"{module}.py").is_file() and module not in seen:
                    queue.append(module)
    return digest.hexdigest(), sorted(seen)


def _atomic_write_json(path: Path, data) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True))
    os.replace(tmp, path)


def _corpus_root() -> Path:
    return CORPUS_ROOT


def _templates(source_root: Path, template_dir: Path | None) -> dict[str, Path]:
    """Map source config basenames to same-name or generic GTR2 templates.

    ``text_convert`` looks templates up by the *source* basename, so the keys
    must stay source-side. Same-name GTR2 counterparts are preferred; the
    generic Anderstorp template for the same suffix is the fallback.
    """
    gtr_locations = _corpus_root() / "GTR2Steam" / "GameData" / "Locations"
    if template_dir is None:
        template_dir = gtr_locations / _TEMPLATE_LAYOUT
    if not template_dir.is_dir():
        return {}
    generic: dict[str, Path] = {}
    for p in template_dir.iterdir():
        if p.is_file() and p.suffix.lower() in (".gdb", ".aiw"):
            generic.setdefault(p.suffix.lower(), p)
    result: dict[str, Path] = {}
    gtr_dirs = ({p.name.lower(): p for p in gtr_locations.iterdir()
                 if p.is_dir()} if gtr_locations.is_dir() else {})
    for source in discover(source_root):
        # rF1 layout folders are named after the variant (Barcelona_GP), so a
        # same-name lookup rarely hits; match the enclosing location folder.
        location = gtr_dirs.get(source.name.lower())
        by_suffix: dict[str, Path] = {}
        if location is not None:
            for p in location.rglob("*"):
                if p.is_file() and p.suffix.lower() in (".gdb", ".aiw"):
                    by_suffix.setdefault(p.suffix.lower(), p)
        for p in source.rglob("*"):
            if not p.is_file() or p.suffix.lower() not in (".gdb", ".aiw"):
                continue
            key = p.name.lower()
            result[key] = by_suffix.get(p.suffix.lower(),
                                        generic.get(p.suffix.lower()))
    return {key: value for key, value in result.items() if value is not None}


def _shared_archives(source_root: Path) -> tuple[Path, ...]:
    """Shared rF1 archives that must be converted into every layout tree.

    Most rF1 corpora keep ``commonmaps.mas`` at the Locations root, but some
    (e.g. GameStockCar) place shared packs in a sibling folder such as
    ``ReizaCommon``. Any top-level folder with no ``.scn`` of its own is treated
    as a shared-archive folder.
    """
    if not source_root.is_dir():
        return ()
    # GTR2-era archives use .bmw (BMW M3 Challenge) or .gtr (GTL); rF1 uses
    # .mas. All are GMOTORMAS10-family archives handled by convert_archive.
    extensions = (".mas", ".bmw")
    found = [p for p in source_root.iterdir()
             if p.is_file() and p.suffix.lower() in extensions]
    for directory in sorted(source_root.iterdir()):
        if not directory.is_dir():
            continue
        if any(f.suffix.lower() in (".scn", ".trk")
               for f in directory.rglob("*") if f.is_file()):
            continue
        found.extend(p for p in directory.iterdir()
                     if p.is_file() and p.suffix.lower() in extensions)
    return tuple(found)


def _known_archives(target: Path, source_root: Path) -> set[str]:
    names: set[str] = set()
    stock = _corpus_root() / "GTR2Steam" / "GameData"
    for root in (stock, target):
        if not root.is_dir():
            continue
        for p in root.rglob("*"):
            if p.is_file() and p.suffix.lower() == ".gtr":
                names.add(p.name.lower())
    return names


def convert_one(source: Path, out: Path, templates: dict[str, Path],
                shared: tuple[Path, ...], known: set[str]) -> tuple[dict, dict]:
    """Convert and structurally validate one rF1 location tree."""
    report = tc.convert_tree(source, out, templates=templates,
                             shared_archives=shared)
    local = {p.name.lower() for p in out.rglob("*")
             if p.is_file() and p.suffix.lower() == ".gtr"}
    problems = gtl.validate_gtr2_tree(out, known | local)
    return report, {"ok": not problems, "problems": problems[:20],
                    "problem_count": len(problems)}


def _postpass_cross_track_masfiles(results: list[dict], manifest: dict,
                                    known: set[str], invalid: int,
                                    converted: int) -> tuple[int, int]:
    """Reclassify invalid items whose only problems are unresolved MASFile refs
    that became known after validation (cross-track/order-dependent false positives)."""
    for i, res in enumerate(results):
        if res.get("status") != "invalid":
            continue
        val = res.get("validation", {})
        probs = val.get("problems", [])
        if not probs or not all("unresolved MASFile:" in pr for pr in probs):
            continue
        unresolved = [pr.rsplit(": ", 1)[-1].lower() for pr in probs]
        if not all(u in known for u in unresolved):
            continue
        key = res["key"]
        entry = manifest.get(key)
        if not entry or "report" not in entry:
            continue
        validation = {"ok": True, "problems": [], "problem_count": 0,
                      "revalidated": "post-pass: cross-track MASFile refs resolved"}
        manifest[key] = {**entry, "ok": True, "validation": validation}
        results[i] = {**res, "status": "converted", "validation": validation}
        invalid -= 1
        converted += 1
    return invalid, converted


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("game_data", help="rF1 GameData directory (read-only)")
    ap.add_argument("target", help="writable output tree")
    ap.add_argument("--templates", metavar="DIR",
                    help="GTR2 template directory (default: Anderstorp)")
    ap.add_argument("--limit", type=int, help="convert at most N locations")
    ap.add_argument("--only", action="append", default=[],
                    help="only convert names containing this text (repeatable)")
    ap.add_argument("--no-resume", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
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
        version, modules = _pipeline_fingerprint()
        items = discover(source_root)
        if args.only:
            wanted = tuple(word.lower() for word in args.only)
            items = [p for p in items
                     if any(word in p.name.lower() for word in wanted)]
        if args.limit is not None:
            items = items[:max(0, int(args.limit))]

        templates = _templates(source_root,
                               Path(args.templates) if args.templates else None)
        shared = _shared_archives(source_root)
        known = _known_archives(target, source_root)
        started = time.time()
        results = []
        skipped = converted = invalid = errors = 0
        resume = not args.no_resume
        for source in items:
            key = f"track:{source.name}"
            out = target / "Locations" / source.name
            stamp = _source_stamp(source)
            entry = manifest.get(key)
            if (resume and entry and entry.get("stamp") == stamp
                    and entry.get("version") == version and entry.get("ok")
                    and out.is_dir()):
                skipped += 1
                results.append({"key": key, "status": "skipped"})
                continue
            if args.dry_run:
                results.append({"key": key, "status": "planned"})
                continue
            try:
                report, validation = convert_one(source, out, templates, shared,
                                                 known)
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
            except Exception as exc:  # keep converting other locations
                errors += 1
                manifest[key] = {"stamp": stamp, "version": version, "ok": False,
                                 "error": f"{type(exc).__name__}: {exc}"}
                results.append({"key": key, "status": "error",
                                "error": f"{type(exc).__name__}: {exc}"})
            # Make archives produced by this item visible to later validations,
            # avoiding order-dependent false "unresolved MASFile" for cross-track refs.
            if out.is_dir():
                known.update(p.name.lower() for p in out.rglob("*.gtr")
                             if p.is_file())
            _atomic_write_json(manifest_path, manifest)

        # Post-pass: reclassify items invalid only for MASFile refs that became
        # known after their validation (cross-track/order-dependent false positives).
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
        print(f"rf1_whole_game: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
