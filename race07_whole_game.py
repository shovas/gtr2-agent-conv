#!/usr/bin/env python3
"""Resumable whole-game Race07 -> GTR2 conversion driver.

Discovers every location and team under a Race07 GameData directory, converts
each with the dedicated pipeline, and records a manifest so interrupted or
incremental runs resume without reconverting unchanged inputs. Hashes from the
shared asset index are cached on disk.

This produces offline-validated trees; it does not establish in-game
acceptance.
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
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

import corpus_assets
import race07_to_gtr2 as tracks
import race07_vehicle_to_gtr2 as cars
from vehicle_package_report import (audit_problem_count,
                                    audit_vehicle_package, compact_audit,
                                    summarize_audits)

_MANIFEST = "manifest.json"
_CACHE = "asset-cache.json"
_REPORT = "conversion-report.json"
_ASSET_SUFFIXES = frozenset((".gmt", ".mas", ".gtr", ".gtl",
                            ".dds", ".tga", ".bmp", ".jpg"))
_PIPELINE_ROOTS = ("race07_whole_game", "race07_to_gtr2",
                   "race07_vehicle_to_gtr2", "corpus_assets",
                   "vehicle_physics_checks")
_SUFFIXES = (".gmt", ".dds", ".tga", ".bmp", ".jpg")
_MAX_JOBS = 4
_AUDIT_SAMPLE_GMT = 5
# Set by the parent just before forking; workers inherit these read-mostly
# indexes copy-on-write instead of rebuilding multi-GB archive indexes.
_WORKER_INDEXES = None


def discover(game_data: str | Path, kinds: tuple[str, ...]) -> list[dict]:
    """Enumerate convertible locations and teams in deterministic order."""
    root = Path(game_data)
    items = []
    if "track" in kinds:
        base = root / "Locations"
        for path in sorted(base.iterdir()) if base.is_dir() else []:
            if path.is_dir() and any(path.glob("*.trk")):
                items.append({"kind": "track", "name": path.name, "path": path})
    if "car" in kinds:
        base = root / "Teams"
        for path in sorted(base.iterdir()) if base.is_dir() else []:
            if path.is_dir() and (any(path.glob("*.inccar")) or
                                  any(path.glob("*.car"))):
                items.append({"kind": "car", "name": path.name, "path": path})
    return items


def _source_stamp(path: Path) -> str:
    """Order- and collision-resistant stamp of one item's source files."""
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
    """Hash the converter closure (local imports followed transitively).

    A manifest entry is only reusable under the exact code that produced it;
    following imports catches validators, format readers and config adapters
    without requiring a hand-maintained list of dependencies.
    """
    root = Path(__file__).resolve().parent
    queue = list(_PIPELINE_ROOTS)
    seen: set[str] = set()
    digest = hashlib.sha256()
    while queue:
        name = queue.pop(0)
        if name in seen:
            continue
        path = root / f"{name}.py"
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
                if (root / f"{module}.py").is_file() and module not in seen:
                    queue.append(module)
    return digest.hexdigest(), sorted(seen)


def _tree_stamp(root: Path, suffixes: frozenset[str] | None = None) -> str:
    """Stamp corpus files that can influence resolution outside an item."""
    digest = hashlib.sha256()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(filenames):
            if suffixes is not None and Path(name).suffix.lower() not in suffixes:
                continue
            p = Path(dirpath) / name
            try:
                stat = p.stat()
            except OSError:
                continue
            digest.update(str(p.relative_to(root)).encode("utf-8", "replace"))
            digest.update(b"\0")
            digest.update(f"{stat.st_size}:{stat.st_mtime_ns}".encode())
            digest.update(b"\n")
    return digest.hexdigest()


def context_version(root: Path, target_game: Path | None = None) -> tuple[str, list[str]]:
    """Combined stamp of converter code, shared assets and target templates."""
    fingerprint, modules = _pipeline_fingerprint()
    digest = hashlib.sha256(fingerprint.encode())
    if root.is_dir():
        digest.update(_tree_stamp(root, _ASSET_SUFFIXES).encode())
    if target_game is not None and target_game.is_dir():
        digest.update(_tree_stamp(target_game).encode())
    return digest.hexdigest(), modules


def _target_game_dir(root: Path) -> Path:
    """Stock GTR2 GameData directory used for templates/archives."""
    return CORPUS_ROOT / "GTR2Steam" / "GameData"


def _build_indexes(root: Path, dst: Path):
    """Build per-process asset indexes loaded from the shared on-disk caches.

    Workers never save these caches; the parent merges their hash updates and
    writes each cache exactly once after all futures complete.
    """
    index = corpus_assets.AssetIndex(
        [root], cache=dst / _CACHE, suffixes=_SUFFIXES,
        decrypt=lambda data: _decrypt_cached(data))
    target_game = _target_game_dir(root)
    target_index = None
    if target_game.is_dir():
        target_index = corpus_assets.AssetIndex(
            [target_game], cache=dst / "target-asset-cache.json",
            suffixes=_SUFFIXES, archives=True,
            decrypt=lambda data: _decrypt_cached(data))
    return index, target_index, target_game


def _hat_option_version(generate_hat: bool,
                        hat_template: str | Path | None) -> str:
    """Manifest-version suffix for output-affecting HAT generation options."""
    template_key = str(Path(hat_template).resolve()) if hat_template else ""
    return f"|hat={int(bool(generate_hat))}|template={template_key}"


def _clamp_jobs(jobs: int) -> int:
    """Bound requested parallelism to a safe, positive worker count."""
    try:
        return max(1, min(int(jobs), _MAX_JOBS))
    except (TypeError, ValueError):
        return 1


def _atomic_write_json(path: Path, data) -> None:
    """Replace ``path`` atomically so a crash cannot truncate the manifest."""
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True))
    os.replace(tmp, path)


def _coverage(report: dict, validation: dict) -> dict:
    """Per-dimension evidence recorded for one converted item."""
    physics = report.get("physics") or {}
    unresolved = (len(report.get("unresolved_refs") or []) +
                  len(report.get("unresolved_cas_refs") or []) +
                  len(report.get("unresolved_mas_refs") or []) +
                  len(report.get("unresolved_hdc_refs") or []) +
                  len(report.get("unresolved_veh_refs") or []))
    resolved_mesh_refs = sum(
        1 for item in ((report.get("resolved_corpus") or []) +
                       (report.get("resolved_search") or []))
        if str(item.get("ref", "")).lower().endswith(".gmt"))
    return {
        "meshes": int(report.get("meshes", 0)) + resolved_mesh_refs,
        "resolved_mesh_refs": resolved_mesh_refs,
        "failed_meshes": len(report.get("failed_meshes") or []),
        "valid_meshes": int(validation.get("gmt_count", 0)),
        "racegmt": int(report.get("converted_racegmt", 0)),
        "textures": int(report.get("textures", 0)),
        "materials": int(report.get("materials", 0)),
        "animations": int(report.get("animations", 0)),
        "cars": int(report.get("car_stubs", 0)) or int(validation.get("cars", 0)),
        "physics_checked": int(bool(physics) and "error" not in physics),
        "physics_warnings": len(physics.get("warnings") or []),
        "split_artifact_refs_ignored": int(report.get(
            "split_artifact_refs_ignored", 0)),
        "unresolved": unresolved,
        "resolved": (len(report.get("resolved_shared") or []) +
                     len(report.get("resolved_corpus") or []) +
                     len(report.get("resolved_search") or []) +
                     len(report.get("resolved_tires") or []) +
                     len(report.get("resolved_target") or []) +
                     len(report.get("resolved_stem") or [])),
    }


def _run_deltas(prior: dict, results: list[dict]) -> dict:
    """Highlight problems newly introduced by this run's converted items.

    Skipped items are carried forward unchanged and produce no delta. New
    items are reported as such rather than as regressions.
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


def _convert_one(item: dict, game_data: str, target: str, version: str,
                 order: int, generate_hat: bool = False,
                 hat_template: str | Path | None = None) -> dict:
    """Convert one item in process-local state; no shared files are written.

    Each worker builds its own indexes from the on-disk caches and returns the
    manifest entry, report/validation and any newly computed hashes to the
    parent, which owns all shared state.
    """
    root = Path(game_data)
    dst = Path(target)
    key = f"{item['kind']}:{item['name']}"
    out = dst / ("Locations" if item["kind"] == "track" else "Teams") / item["name"]
    stamp = _source_stamp(item["path"])
    inherited = _WORKER_INDEXES
    if inherited is None:
        index, target_index, _ = _build_indexes(root, dst)
    else:
        index, target_index = inherited
    try:
        audit = None
        if item["kind"] == "track":
            report = tracks.convert_track(item["path"], out, asset_index=index,
                                          target_index=target_index,
                                          generate_hat=generate_hat,
                                          hat_template=hat_template)
            valid = tracks.validate_output(out)
            audit_problems = 0
        else:
            report = cars.convert_car(item["path"], out, asset_index=index)
            valid = cars.validate_output(out)
            audit = audit_vehicle_package(
                out, source=item["path"], sample_gmt=_AUDIT_SAMPLE_GMT)
            audit_problems = audit_problem_count(audit)
        ok = "error" not in report and valid["ok"] and audit_problems == 0
        entry = {"stamp": stamp, "version": version, "ok": ok,
                 "converted_at": datetime.now(timezone.utc).isoformat(),
                 "archive_members": report.get("archive_members", 0),
                 "coverage": _coverage(report, valid)}
        if audit is not None:
            entry["audit_problems"] = audit_problems
            entry["audit"] = compact_audit(audit)
        result = {"key": key, "status": "converted" if ok else "invalid",
                  "report": report, "validation": valid}
        if audit is not None:
            result["audit"] = compact_audit(audit)
    except Exception as exc:
        entry = {"stamp": stamp, "version": version,
                 "ok": False, "error": repr(exc)}
        result = {"key": key, "status": "error", "error": repr(exc)}
    result["entry"] = entry
    result["hashes"] = dict(index._hashes)
    result["order"] = order
    return result


def coverage_totals(manifest: dict) -> dict:
    """Aggregate per-dimension coverage across every manifest entry."""
    totals = Counter()
    for entry in manifest.values():
        for key, value in (entry.get("coverage") or {}).items():
            if isinstance(value, (int, float)):
                totals[key] += value
    return dict(sorted(totals.items()))


def convert_game(game_data: str | Path, target: str | Path,
                 kinds: tuple[str, ...] = ("track", "car"),
                 limit: int | None = None, resume: bool = True,
                 dry_run: bool = False, only: tuple[str, ...] = (),
                 jobs: int = 1, generate_hat: bool = False,
                 hat_template: str | Path | None = None,
                 hat_dry_run: bool = False) -> dict:
    """Convert all discovered items, skipping unchanged completed ones.

    ``jobs`` bounds worker processes: 1 keeps the in-process path, >1 uses a
    process pool. Discovery, resume filtering, the manifest and both asset
    caches stay parent-owned; workers only write their own output tree.
    """
    global _WORKER_INDEXES
    start = time.monotonic()
    jobs = _clamp_jobs(jobs)
    root = Path(game_data)
    dst = Path(target)
    dst.mkdir(parents=True, exist_ok=True)
    manifest_path = dst / _MANIFEST
    manifest = {}
    if resume and manifest_path.is_file():
        try:
            manifest = json.loads(manifest_path.read_text())
        except (OSError, ValueError):
            manifest = {}
    report_path = dst / _REPORT
    prior_results = {}
    if resume and report_path.is_file():
        try:
            prior = json.loads(report_path.read_text())
            prior_results = {res["key"]: res for res in prior.get("results", [])
                             if isinstance(res, dict) and res.get("key")}
        except (OSError, ValueError):
            prior_results = {}
    index, _target_index, target_game = _build_indexes(root, dst)
    _WORKER_INDEXES = (index, _target_index)
    version, pipeline_modules = context_version(root, target_game)
    # HAT generation is an output-affecting option, so enable/disable and an
    # explicit template must invalidate resumed items. Without this, a track
    # converted before the flag was set would be skipped and never get a HAT.
    template_key = str(Path(hat_template).resolve()) if hat_template else ""
    version += _hat_option_version(generate_hat, hat_template)
    items = discover(root, kinds)
    if only:
        wanted = tuple(name.lower() for name in only)
        items = [item for item in items
                 if any(word in item["name"].lower() for word in wanted)]
    if limit is not None:
        items = items[:limit]
    if hat_dry_run:
        plan = []
        for item in items:
            if item["kind"] != "track":
                continue
            out = dst / "Locations" / item["name"]
            src = Path(item["path"])
            if not out.is_dir():
                plan.append({"key": f"track:{item['name']}", "track": item["name"],
                             "status": "missing_target"})
                continue
            entries = tracks._generate_hats(src, out, hat_template, dry_run=True)
            plan.append({"key": f"track:{item['name']}", "track": item["name"],
                         "status": "planned", "hat_generated": entries})
        return {
            "source": str(root), "target": str(dst),
            "hat_dry_run": True, "items": len(plan),
            "generate": sum(1 for p in plan for e in p.get("hat_generated", [])
                            if "path" in e and "skipped" not in e and "error" not in e),
            "skipped": sum(1 for p in plan for e in p.get("hat_generated", [])
                           if "skipped" in e),
            "errors": sum(1 for p in plan if p["status"] == "missing_target")
                      + sum(1 for p in plan for e in p.get("hat_generated", [])
                            if "error" in e),
            "plan": plan,
        }
    pending = []
    results_by_order = {}
    skipped = 0
    for order, item in enumerate(items):
        key = f"{item['kind']}:{item['name']}"
        out = dst / ("Locations" if item["kind"] == "track" else "Teams") / item["name"]
        stamp = _source_stamp(item["path"])
        entry = manifest.get(key)
        if (resume and entry and entry.get("stamp") == stamp and
                entry.get("version") == version and
                entry.get("ok") and out.is_dir()):
            skipped += 1
            carried = dict(prior_results.get(key) or {"key": key})
            carried["status"] = "skipped"
            results_by_order[order] = carried
            continue
        if dry_run:
            results_by_order[order] = {"key": key, "status": "planned"}
            continue
        pending.append((order, item))

    def commit(result: dict, order: int) -> None:
        results_by_order[order] = {
            k: v for k, v in result.items()
            if k not in ("entry", "hashes", "order")}
        if "entry" in result:
            manifest[result["key"]] = result["entry"]
        if result.get("hashes"):
            index._hashes.update(result["hashes"])
        if not dry_run:
            _atomic_write_json(manifest_path, manifest)

    try:
        if jobs == 1:
            for order, item in pending:
                commit(_convert_one(item, str(root), str(dst), version, order,
                                    generate_hat, hat_template), order)
        else:
            with ProcessPoolExecutor(max_workers=jobs) as pool:
                futures = {
                    pool.submit(_convert_one, item, str(root), str(dst),
                                version, order, generate_hat, hat_template):
                        (order, item)
                    for order, item in pending
                }
                for future in as_completed(futures):
                    order, item = futures[future]
                    try:
                        result = future.result()
                    except Exception as exc:
                        key = f"{item['kind']}:{item['name']}"
                        result = {"key": key, "status": "error", "error": repr(exc),
                                  "entry": {"stamp": _source_stamp(item["path"]),
                                            "version": version, "ok": False,
                                            "error": repr(exc)}}
                    commit(result, order)
    finally:
        _WORKER_INDEXES = None
    index.save_cache()
    results = [results_by_order[order] for order in sorted(results_by_order)]
    current_keys = {res["key"] for res in results}
    all_results = [prior_results[key] for key in sorted(prior_results)
                   if key not in current_keys] + results
    deltas = _run_deltas(prior_results, results)
    regressions = [key for key, delta in deltas.items()
                   if not delta.get("new_item") and any(delta.values())]
    summary = {
        "source": str(root), "target": str(dst),
        "items": len(items), "converted": sum(r["status"] == "converted" for r in results),
        "skipped": skipped, "invalid": sum(r["status"] == "invalid" for r in results),
        "errors": sum(r["status"] == "error" for r in results),
        "duration_s": round(time.monotonic() - start, 1),
        "asset_index": index.report(),
        "version": version[:16],
        "generate_hat": bool(generate_hat),
        "hat_template": template_key or None,
        "pipeline_modules": pipeline_modules,
        "coverage": coverage_totals(manifest),
        "manifest_items": len(manifest),
        "report_items": len(all_results),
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
        },
    }
    unresolved = Counter()
    for result in all_results:
        report = result.get("report", {})
        for ref in report.get("unresolved_refs", []) or report.get("unresolved_cas_refs", []):
            unresolved[ref] += 1
    summary["unresolved_refs"] = dict(unresolved.most_common())
    physics_warnings = Counter()
    for result in all_results:
        for warning in result.get("report", {}).get("physics", {}).get("warnings", []):
            physics_warnings[warning] += 1
    summary["physics_warnings"] = dict(physics_warnings.most_common())
    failures = defaultdict(list)
    for result in all_results:
        for message in result.get("validation", {}).get("errors", []):
            cause = message.split(":", 1)[-1].strip().split()[0] if ":" in message else message[:40]
            failures[cause].append(result["key"])
    summary["failure_groups"] = {k: len(v) for k, v in failures.items()}
    summary["audit_summary"] = summarize_audits(all_results)
    if not dry_run:
        (dst / _REPORT).write_text(json.dumps(
            {"summary": summary, "results": all_results,
             "run_deltas": deltas}, indent=2))
    return summary


def _decrypt_cached(data: bytes) -> bytes:
    """Use the track converter's JCA logic without duplicating it."""
    return tracks._decrypt_jca(data)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("game_data", help="Race07 GameData directory (read-only)")
    ap.add_argument("target", help="writable output tree")
    ap.add_argument("--kind", choices=("track", "car", "both"), default="both")
    ap.add_argument("--limit", type=int, help="convert at most N items")
    ap.add_argument("--no-resume", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", action="append", default=[],
                    help="only convert names containing this text (repeatable)")
    ap.add_argument("--jobs", type=int, default=1,
                    help=f"worker processes (1 default, max {_MAX_JOBS})")
    ap.add_argument("--generate-hat", action="store_true",
                    help="generate GTR2 HATs for tracks with same-layout "
                         "stock references (opt-in)")
    ap.add_argument("--hat-template", metavar="HAT",
                    help="explicit same-layout GTR2 .hat template")
    ap.add_argument("--hat-dry-run", action="store_true",
                    help="report which tracks would generate/skip HATs "
                         "without writing files or manifests")
    args = ap.parse_args(argv)
    kinds = ("track", "car") if args.kind == "both" else (args.kind,)
    try:
        report = convert_game(args.game_data, args.target, kinds,
                              limit=args.limit, resume=not args.no_resume,
                              dry_run=args.dry_run,
                              only=tuple(args.only), jobs=args.jobs,
                              generate_hat=args.generate_hat,
                              hat_template=args.hat_template,
                              hat_dry_run=args.hat_dry_run)
    except OSError as exc:
        print(f"race07_whole_game: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
