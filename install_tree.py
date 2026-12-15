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
from vehicle_metadata_report import (  # noqa: E402
    audit_car_metadata,
    audit_talent_tree,
    install_talent_tree,
)
from vehicle_package_report import (  # noqa: E402
    _problem_count as _car_problem_count,
    audit_vehicle_package,
)


def _tree_stats(root: Path) -> tuple[int, int]:
    files = [p for p in root.rglob("*") if p.is_file()]
    return len(files), sum(p.stat().st_size for p in files)


def _track_problem_count(result: dict) -> int:
    return (len(result.get("missing_mas", []))
            + len(result.get("missing_trk_meshes", []))
            + len(result.get("aiw_problems", []))
            + len(result.get("gdb_problems", []))
            + len(result.get("gmt_parse_errors", []))
            + len(result.get("hat_problems", [])))


def _compact_car_metadata(meta: dict) -> dict:
    return {
        "car_files": meta.get("car_files", 0),
        "veh_files": meta.get("veh_files", 0),
        "parsed": meta.get("parsed", 0),
        "class_names": sorted((meta.get("classes") or {}).keys()),
        "category_count": len(meta.get("categories") or {}),
        "team_count": len(meta.get("teams") or {}),
        "driver_count": len(meta.get("drivers") or {}),
        "missing_fields": meta.get("missing_fields", {}),
        "missing_classes_count": len(meta.get("missing_classes") or []),
        "duplicate_numbers": meta.get("duplicate_numbers", []),
        "rcd_files_in_tree": meta.get("rcd_files_in_tree", 0),
    }


def _compact_talent_audit(audit: dict) -> dict:
    return {
        "files": audit.get("files", 0),
        "valid": audit.get("valid", 0),
        "invalid": audit.get("invalid", 0),
        "families": audit.get("families", {}),
        "issues": audit.get("issues", [])[:10],
        "parse_errors": audit.get("parse_errors", [])[:10],
        "numeric_issues": audit.get("numeric_issues", [])[:10],
    }


def assemble_install(
    target: str | Path,
    *,
    cars: tuple[str | Path, ...] | list[str | Path] = (),
    tracks: tuple[str | Path, ...] | list[str | Path] = (),
    talent: tuple[str | Path, ...] | list[str | Path] = (),
    dry_run: bool = False,
    replace: bool = False,
    source_compare: bool = False,
    sample_gmt: int = 5,
    manifest_path: str | Path | None = None,
) -> dict:
    """Validate and assemble car/track/talent metadata into GameData."""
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
                entry["trk_searchpaths"] = audit.get("trk_searchpaths", 0)
                entry["trk_mesh_refs"] = audit.get("trk_mesh_refs", 0)
                entry["hat_files"] = audit.get("hat_files", 0)
                entry["hat_valid"] = audit.get("hat_valid", 0)
                entry["missing_trk_meshes"] = len(
                    audit.get("missing_trk_meshes", []))
                entry["hat_problems"] = len(audit.get("hat_problems", []))
            if kind == "car":
                entry["metadata"] = _compact_car_metadata(
                    audit_car_metadata(src))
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

    talent_plan = []
    for raw in talent:
        src = Path(raw)
        base_name = ("" if src.name.lower() == "talent" else src.name)
        dest_rel = (Path("Talent") / base_name) if base_name else Path("Talent")
        entry = {
            "kind": "talent", "source": str(src),
            "dest": dest_rel.as_posix(), "status": "planned",
            "problems": 0, "files": 0, "bytes": 0,
        }
        if not src.is_dir():
            entry["status"] = "error"
            entry["error"] = "source not a directory"
            failure = True
            talent_plan.append(entry)
            continue
        audit = audit_talent_tree(src)
        entry["audit"] = _compact_talent_audit(audit)
        if audit.get("files", 0) == 0:
            entry["status"] = "error"
            entry["error"] = "no .rcd files in source"
            failure = True
            talent_plan.append(entry)
            continue
        entry["problems"] = int(audit.get("invalid", 0))
        rcd_paths = [p for p in src.rglob("*") if p.is_file()
                     and p.suffix.lower() == ".rcd"]
        entry["files"] = len(rcd_paths)
        entry["bytes"] = sum(p.stat().st_size for p in rcd_paths)
        dest_key = entry["dest"].lower()
        if dest_key in seen_dests:
            entry["status"] = "conflict"
            entry["error"] = "duplicate destination in plan"
            conflicts.append(entry["dest"])
            failure = True
        else:
            seen_dests.add(dest_key)
            dest = target / dest_rel
            if dest.exists() and not replace:
                entry["status"] = "conflict"
                entry["error"] = f"destination exists: {dest}"
                conflicts.append(entry["dest"])
                failure = True
            elif entry["problems"]:
                entry["status"] = "warning"
        talent_plan.append(entry)

    plan.extend(talent_plan)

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
        if entry["kind"] == "talent":
            result = install_talent_tree(src, target / "Talent", replace=True)
            entry["copied"] = result["copied"]
            entry["skipped_invalid"] = result["skipped_invalid"]
            entry["status"] = "installed"
            entry["installed_path"] = result["dest"]
            installed.append(entry)
            total_files += result["copied"]
            copied_bytes = 0
            if result["skipped_invalid"] == 0 and Path(result["dest"]).is_dir():
                copied_bytes = sum(
                    p.stat().st_size for p in Path(result["dest"]).rglob("*.rcd")
                    if p.is_file())
            total_bytes += copied_bytes
            continue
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
    ap.add_argument("--talent-source", action="append", default=[],
                    help="source Talent/.rcd tree to validate/install (repeatable)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--replace", action="store_true",
                    help="replace existing destination package directories")
    ap.add_argument("--source-compare", action="store_true")
    ap.add_argument("--sample-gmt", type=int, default=5)
    ap.add_argument("--manifest", default=None,
                    help="install manifest JSON path")
    args = ap.parse_args(argv)
    if not args.car and not args.track and not args.talent_source:
        ap.error("provide at least one --car, --track or --talent-source")
    result = assemble_install(
        args.target, cars=tuple(args.car), tracks=tuple(args.track),
        talent=tuple(args.talent_source),
        dry_run=args.dry_run, replace=args.replace,
        source_compare=args.source_compare, sample_gmt=args.sample_gmt,
        manifest_path=args.manifest)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] in ("installed", "planned") else 1


if __name__ == "__main__":
    raise SystemExit(main())
