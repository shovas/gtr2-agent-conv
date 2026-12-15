#!/usr/bin/env python3
"""Offline assembler for converted GTR2 car/track packages into GameData trees.

Validates source packages with the semantic/dependency auditors, detects
destination collisions, copies packages into ``Teams/<name>`` and
``Locations/<name>`` and writes a compact install manifest. This performs
offline layout/dependency assembly only; class/talent/series metadata and
in-game acceptance remain separate tasks.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from track_package_report import audit_package as audit_track_package  # noqa: E402
from vehicle_package_report import (  # noqa: E402
    _problem_count as _car_problem_count,
    audit_vehicle_package,
)


def _tree_stats(root: Path) -> tuple[int, int]:
    files = [p for p in root.rglob("*") if p.is_file()]
    return len(files), sum(p.stat().st_size for p in files)


def _track_problem_count(result: dict) -> int:
    return (len(result.get("missing_mas", []))
            + len(result.get("aiw_problems", []))
            + len(result.get("gdb_problems", []))
            + len(result.get("gmt_parse_errors", [])))


def assemble_install(
    target: str | Path,
    *,
    cars: tuple[str | Path, ...] | list[str | Path] = (),
    tracks: tuple[str | Path, ...] | list[str | Path] = (),
    dry_run: bool = False,
    replace: bool = False,
    source_compare: bool = False,
    sample_gmt: int = 5,
    manifest_path: str | Path | None = None,
) -> dict:
    """Validate and assemble car/track package directories into GameData."""
    target = Path(target)
    plan: list[dict] = []
    seen_dests: set[str] = set()
    conflicts: list[str] = []
    failure = False

    for kind, sources, dest_root in (
            ("car", cars, "Teams"), ("track", tracks, "Locations")):
        for raw in sources:
            src = Path(raw)
            entry = {"kind": kind, "source": str(src),
                     "dest": f"{dest_root}/{src.name}",
                     "status": "planned", "problems": 0,
                     "files": 0, "bytes": 0}
            if not src.is_dir():
                entry["status"] = "error"
                entry["error"] = "source not a directory"
                failure = True
                plan.append(entry)
                continue
            if kind == "car":
                audit = audit_vehicle_package(
                    src, source=src if source_compare else None,
                    sample_gmt=sample_gmt)
                problems = _car_problem_count(audit)
                entry["cars"] = audit.get("cars", 0)
                entry["cas_files"] = audit.get("cas_files", 0)
                entry["local_archives"] = audit.get("local_archives", 0)
            else:
                audit = audit_track_package(src, sample_gmt=sample_gmt)
                problems = _track_problem_count(audit)
                entry["trks"] = audit.get("trks", 0)
                entry["aiw_files"] = audit.get("aiw_files", 0)
                entry["gdb_files"] = audit.get("gdb_files", 0)
            entry["problems"] = problems
            files, nbytes = _tree_stats(src)
            entry["files"], entry["bytes"] = files, nbytes
            dest_key = entry["dest"].lower()
            if dest_key in seen_dests:
                entry["status"] = "conflict"
                entry["error"] = "duplicate destination in plan"
                conflicts.append(entry["dest"])
                failure = True
            else:
                seen_dests.add(dest_key)
                dest = target / dest_root / src.name
                if dest.exists() and not replace:
                    entry["status"] = "conflict"
                    entry["error"] = f"destination exists: {dest}"
                    conflicts.append(entry["dest"])
                    failure = True
                elif problems:
                    entry["status"] = "invalid"
                    failure = True
            plan.append(entry)

    if dry_run or failure:
        return {
            "target": str(target), "dry_run": bool(dry_run),
            "status": "failed" if failure else "planned",
            "conflicts": conflicts, "items": len(plan), "plan": plan,
            "installed": 0, "files": 0, "bytes": 0,
        }

    target.mkdir(parents=True, exist_ok=True)
    installed = []
    total_files = 0
    total_bytes = 0
    for entry in plan:
        src = Path(entry["source"])
        dest_root = "Teams" if entry["kind"] == "car" else "Locations"
        dest = target / dest_root / src.name
        if dest.exists():
            shutil.rmtree(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(src, dest)
        entry["status"] = "installed"
        entry["installed_path"] = str(dest)
        installed.append(entry)
        total_files += entry["files"]
        total_bytes += entry["bytes"]
    result = {
        "target": str(target), "dry_run": False, "status": "installed",
        "conflicts": [], "items": len(plan), "plan": plan,
        "installed": len(installed), "files": total_files,
        "bytes": total_bytes,
    }
    if manifest_path is not None:
        mp = Path(manifest_path)
        mp.parent.mkdir(parents=True, exist_ok=True)
        mp.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return result


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("target", help="target GameData directory (outside repo)")
    ap.add_argument("--car", action="append", default=[],
                    help="converted car package directory (repeatable)")
    ap.add_argument("--track", action="append", default=[],
                    help="converted track package directory (repeatable)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--replace", action="store_true",
                    help="replace existing destination package directories")
    ap.add_argument("--source-compare", action="store_true")
    ap.add_argument("--sample-gmt", type=int, default=5)
    ap.add_argument("--manifest", default=None,
                    help="install manifest JSON path")
    args = ap.parse_args(argv)
    if not args.car and not args.track:
        ap.error("provide at least one --car or --track package")
    result = assemble_install(
        args.target, cars=tuple(args.car), tracks=tuple(args.track),
        dry_run=args.dry_run, replace=args.replace,
        source_compare=args.source_compare, sample_gmt=args.sample_gmt,
        manifest_path=args.manifest)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] in ("installed", "planned") else 1


if __name__ == "__main__":
    raise SystemExit(main())
