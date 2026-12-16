#!/usr/bin/env python3
"""Bounded track regeneration -> audit -> metadata-delta harness.

Runs one converted track package (or an already converted package) through
``track_package_report.audit_package`` and
``track_metadata_delta_report.analyze_pair``, writes a compact JSON evidence
record, and removes conversion scratch unless ``--keep`` is given.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import track_metadata_delta_report as delta_report  # noqa: E402
import track_package_report as package_report  # noqa: E402

CONVERTERS = ("gsc", "race07", "raceroom", "gtl", "rf1", "bmw", "scgt",
              "existing")
_CONFIG_SUFFIXES = (".aiw", ".gdb", ".trk", ".scn")


def _scratch_root() -> Path:
    base = Path(os.environ.get("TMPDIR") or "/tmp") / "opencode"
    base.mkdir(parents=True, exist_ok=True)
    return base


def _conversion_summary(converter: str, report: dict) -> dict:
    out = {"converter": converter, "error": report.get("error")}
    if converter == "gsc":
        mas = report.get("mas") or {}
        converted = failed = written = 0
        for value in mas.values():
            if isinstance(value, dict):
                converted += int(value.get("converted", 0))
                failed += int(value.get("failed", 0))
                written += int(value.get("written", 0))
        out.update({
            "mas_archives": len(mas),
            "meshes_converted": converted,
            "failed_members": failed,
            "written_members": written,
            "unresolved_mas": report.get("unresolved_mas", []),
            "trk_source": report.get("trk_source"),
            "trk": report.get("trk"),
            "parent_config_fallbacks": report.get("parent_config_fallbacks", []),
        })
    elif converter == "race07":
        out.update({
            "meshes": report.get("meshes", 0),
            "converted_racegmt": report.get("converted_racegmt", 0),
            "failed_meshes": len(report.get("failed_meshes", [])),
            "archive_members": report.get("archive_members", 0),
            "unresolved_refs": len(report.get("unresolved_refs", [])),
            "unresolved_mesh_refs": len(report.get("unresolved_mesh_refs", [])),
            "textures": report.get("textures", 0),
        })
    elif converter == "raceroom":
        out.update({
            "gmt_converted": report.get("gmt_converted", 0),
            "gmt_failed": report.get("gmt_failed", 0),
            "copied": report.get("copied", 0),
            "errors": len(report.get("errors", [])),
            "media_decrypted": report.get("media_decrypted", 0),
        })
    elif converter in ("gtl", "rf1", "bmw"):
        for key in ("files", "archives", "trk", "trk_converted", "config",
                    "aiw", "scn", "copy", "adapted", "hat_skipped",
                    "shaders_remapped", "session_keys_added",
                    "ani_blocks_added", "teammaps2_renames",
                    "shared_mas_added"):
            if key in report:
                out[key] = report[key]
        validation = report.get("validation") or {}
        out["validation_ok"] = validation.get("ok")
        out["validation_problems"] = validation.get("problem_count", 0)
        out["validation_samples"] = validation.get("problems", [])[:5]
    elif converter == "scgt":
        archives = report.get("archives") or {}
        converted = sum(int(v.get("converted", 0)) for v in archives.values()
                        if isinstance(v, dict))
        copied = sum(int(v.get("copied", 0)) for v in archives.values()
                     if isinstance(v, dict))
        failed = sum(int(v.get("failed", 0)) for v in archives.values()
                     if isinstance(v, dict))
        adapt = report.get("trk_adaptation") or {}
        out.update({
            "scn": report.get("scn"),
            "archives": len(archives),
            "meshes_converted": converted,
            "copied": copied,
            "failed_members": failed,
            "unresolved_dbmas": report.get("unresolved_dbmas", []),
            "skipped_shared_archives": report.get(
                "skipped_shared_archives", []),
            "instances_emitted": adapt.get("instances_emitted", 0),
            "instances_omitted_unresolved_objfile": adapt.get(
                "instances_omitted_unresolved_objfile", 0),
            "instances_skipped_nonzero_transform": adapt.get(
                "instances_skipped_nonzero_transform", 0),
            "trk": report.get("trk"),
            "gdb": report.get("gdb"),
            "aiw_status": (report.get("aiw") or {}).get("status"),
            "errors": len(report.get("errors", [])),
        })
    return out


def _run_converter(converter: str, source: Path | None,
                   layout: Path | None, target: Path,
                   *, limit: int = 0, jobs: int = 1,
                   content_dir: Path | None = None,
                   name: str | None = None) -> dict:
    if converter == "gsc":
        if source is None or layout is None:
            raise ValueError("gsc converter requires --source and --layout")
        import track_to_gtr2
        return track_to_gtr2.build(
            source, layout, target, limit=limit, jobs=jobs,
            content_dir=content_dir, name=name)
    if converter == "race07":
        if source is None:
            raise ValueError("race07 converter requires --source")
        import race07_to_gtr2
        return race07_to_gtr2.convert_track(source, target)
    if converter == "raceroom":
        if source is None or layout is None:
            raise ValueError("raceroom converter requires --source and --layout")
        import raceroom_track_to_gtr2
        return raceroom_track_to_gtr2.build(
            source, layout, target, limit=limit, jobs=jobs)
    if converter == "gtl":
        if layout is None:
            raise ValueError("gtl converter requires --layout (location dir)")
        import gtl_whole_game
        source_root = layout.parent
        templates = gtl_whole_game._templates(source_root)
        known = gtl_whole_game._known_archives(target, source_root)
        report, validation = gtl_whole_game.convert_one(
            layout, target, templates, known)
        result = dict(report)
        result["validation"] = validation
        return result
    if converter == "rf1":
        if layout is None:
            raise ValueError("rf1 converter requires --layout (layout dir)")
        import rf1_whole_game
        # rFactor keeps layout archives (e.g. ``Essington_Long.mas``) in the
        # parent location folder beside the layout subdirectory, so convert
        # the location tree and audit the named layout inside it.
        location_dir = layout.parent
        locations_root = location_dir.parent
        templates = rf1_whole_game._templates(locations_root, None)
        shared = rf1_whole_game._shared_archives(locations_root)
        known = rf1_whole_game._known_archives(target, locations_root)
        report, validation = rf1_whole_game.convert_one(
            location_dir, target, templates, shared, known)
        result = dict(report)
        result["validation"] = validation
        return result
    if converter == "bmw":
        if layout is None:
            raise ValueError("bmw converter requires --layout (location dir)")
        import rf1_whole_game
        # BMW M3 Challenge stores .trk locations directly under
        # GameData/Locations with .bmw archives and shared archives beside them.
        location_dir = layout
        locations_root = location_dir.parent
        templates = rf1_whole_game._templates(locations_root, None)
        shared = rf1_whole_game._shared_archives(locations_root)
        known = rf1_whole_game._known_archives(target, locations_root)
        report, validation = rf1_whole_game.convert_one(
            location_dir, target, templates, shared, known)
        result = dict(report)
        result["validation"] = validation
        return result
    if converter == "scgt":
        if source is None or layout is None:
            raise ValueError("scgt converter requires --source (SCGT root or "
                             "Scene.mas) and --layout SCN name")
        import scgt_track_to_gtr2
        if source.is_dir():
            root = source
            scene = root / "dat" / "Scene.mas"
        else:
            scene = source
            root = scene.parent.parent
        if not scene.is_file():
            raise ValueError(f"Scene.mas not found at {scene}")
        scn = layout.name if layout.suffix else str(layout)
        result = scgt_track_to_gtr2.convert_layout(
            scene, root, scn, target, name=name)
        if result.get("status") != "converted":
            result["error"] = "; ".join(result.get("errors") or ["SCGT failed"])
        return result
    raise ValueError(f"unsupported converter: {converter}")


def _audit_problem_count(audit: dict) -> int:
    return (len(audit.get("missing_mas", []))
            + len(audit.get("missing_trk_meshes", []))
            + len(audit.get("aiw_problems", []))
            + len(audit.get("gdb_problems", []))
            + len(audit.get("gmt_parse_errors", []))
            + len(audit.get("hat_problems", [])))


def _audit_summary(audit: dict) -> dict:
    problems = {
        "missing_mas": len(audit.get("missing_mas", [])),
        "missing_trk_meshes": len(audit.get("missing_trk_meshes", [])),
        "aiw_problems": len(audit.get("aiw_problems", [])),
        "gdb_problems": len(audit.get("gdb_problems", [])),
        "gmt_parse_errors": len(audit.get("gmt_parse_errors", [])),
        "hat_problems": len(audit.get("hat_problems", [])),
    }
    return {
        "trks": audit.get("trks", 0),
        "trk_refs": audit.get("trk_refs", 0),
        "trk_searchpaths": audit.get("trk_searchpaths", 0),
        "trk_mesh_refs": audit.get("trk_mesh_refs", 0),
        "aiw_files": audit.get("aiw_files", 0),
        "aiw_total_waypoints": audit.get("aiw_total_waypoints", 0),
        "aiw_grid_entries": audit.get("aiw_grid_entries", 0),
        "gdb_files": audit.get("gdb_files", 0),
        "gdb_metadata": audit.get("gdb_metadata", []),
        "gmt_sampled": audit.get("gmt_sampled", 0),
        "material_warnings": audit.get("material_warnings", 0),
        "material_warning_samples": audit.get(
            "material_warning_samples", [])[:10],
        "material_warning_names": audit.get("material_warning_names", {}),
        "hat_files": audit.get("hat_files", 0),
        "hat_valid": audit.get("hat_valid", 0),
        "problems": problems,
        "problem_count": sum(problems.values()),
        "missing_mas": audit.get("missing_mas", [])[:10],
        "missing_trk_meshes": audit.get("missing_trk_meshes", [])[:10],
        "aiw_problems": audit.get("aiw_problems", [])[:10],
        "gdb_problems": audit.get("gdb_problems", [])[:10],
        "gmt_parse_errors": audit.get("gmt_parse_errors", [])[:10],
        "hat_problems": audit.get("hat_problems", [])[:10],
    }


def run_case(family: str, name: str, *, converter: str = "existing",
             source: str | Path | None = None,
             layout: str | Path | None = None,
             package: str | Path | None = None,
             limit: int = 0, jobs: int = 1,
             content_dir: str | Path | None = None,
             sample_gmt: int = 5, keep: bool = False,
             scratch_root: str | Path | None = None) -> dict:
    """Convert (unless existing), audit, and metadata-delta one track case."""
    if converter not in CONVERTERS:
        raise ValueError(f"unknown converter {converter!r}")
    started = time.monotonic()
    source_p = Path(source) if source is not None else None
    layout_p = Path(layout) if layout is not None else None
    content_p = Path(content_dir) if content_dir is not None else None
    package_p = Path(package) if package is not None else None
    work: Path | None = None
    conversion = None
    exit_error = None
    try:
        if converter == "existing":
            if package_p is None or not package_p.is_dir():
                raise ValueError("existing converter requires --package directory")
            target = package_p
        else:
            if not name:
                raise ValueError("converter mode requires --name")
            root = Path(scratch_root) if scratch_root is not None else _scratch_root()
            root.mkdir(parents=True, exist_ok=True)
            work = Path(tempfile.mkdtemp(prefix="track_harness_", dir=root))
            target = work / name
            target.mkdir(parents=True, exist_ok=True)
            conv_started = time.monotonic()
            report = _run_converter(
                converter, source_p, layout_p, target,
                limit=limit, jobs=jobs, content_dir=content_p, name=name)
            conversion = _conversion_summary(converter, report)
            conversion["duration_s"] = round(time.monotonic() - conv_started, 2)
            if report.get("error"):
                exit_error = str(report["error"])
        audit_target = target
        if not list(target.glob("*.trk")) and not list(target.glob("*.TRK")) \
                and layout_p is not None:
            nested = target / layout_p.name
            if nested.is_dir() and (list(nested.glob("*.trk"))
                                    or list(nested.glob("*.TRK"))):
                # RaceRoom keeps a location-relative tree (Models/ + layout
                # subdirectory); audit the layout directory inside it.
                audit_target = nested
        audit_content = content_p
        if converter in ("raceroom", "rf1", "bmw") and audit_content is None:
            # These converters keep Models/archives beside a nested layout
            # subdirectory; resolve relative references from the output root.
            audit_content = target
        audit = package_report.audit_package(
            audit_target, content_dir=audit_content, sample_gmt=sample_gmt)
        a_summary = _audit_summary(audit)
        delta = None
        if converter != "scgt" and source_p is not None and source_p.is_dir():
            delta_source = source_p
            if layout_p is not None and layout_p.is_dir():
                # Prefer the layout directory when it carries its own metadata;
                # otherwise fall back to the location directory (parent-shared
                # AIW/CAM layouts).
                has_cfg = any(
                    p.is_file() and p.suffix.lower() in _CONFIG_SUFFIXES
                    for p in layout_p.iterdir())
                if has_cfg:
                    delta_source = layout_p
            delta = delta_report.analyze_pair(
                family, name, delta_source, audit_target)
        problem_count = a_summary["problem_count"]
        if exit_error:
            status = "error"
        elif problem_count:
            status = "problems"
        elif delta is not None and delta.get("status") != "clean":
            status = "review"
        else:
            status = "clean"
        result = {
            "family": family,
            "name": name,
            "converter": converter,
            "source": str(source_p) if source_p is not None else None,
            "layout": str(layout_p) if layout_p is not None else None,
            "package": str(audit_target),
            "output_root": str(target),
            "conversion": conversion,
            "audit": a_summary,
            "metadata_delta": delta,
            "status": status,
            "error": exit_error,
            "duration_s": round(time.monotonic() - started, 2),
            "scratch_kept": str(work) if (work is not None and keep) else None,
        }
        return result
    finally:
        if work is not None and not keep:
            shutil.rmtree(work, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--family", required=True,
                    help="report family label (e.g. gsc, race07, f1, rf1, gtl)")
    ap.add_argument("--name", default=None,
                    help="sample/package name (defaults from layout/source/package)")
    ap.add_argument("--converter", choices=CONVERTERS, default=None,
                    help="conversion path (default: existing when --package)")
    ap.add_argument("--source", default=None,
                    help="source location directory (or location root)")
    ap.add_argument("--layout", default=None,
                    help="layout directory for track_to_gtr2/raceroom")
    ap.add_argument("--package", default=None,
                    help="already-converted track package for existing mode")
    ap.add_argument("--content-dir", default=None,
                    help="shared archive directory for conversion/audit")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--sample-gmt", type=int, default=5)
    ap.add_argument("--keep", action="store_true",
                    help="keep generated scratch package for inspection")
    ap.add_argument("--report", default=None,
                    help="write harness JSON report to this path")
    ap.add_argument("--json", action="store_true",
                    help="print full JSON result (default when no --report)")
    args = ap.parse_args(argv)
    converter = args.converter
    if converter is None:
        converter = "existing" if args.package else "gsc"
    name = args.name
    if not name:
        if converter == "existing" and args.package:
            name = Path(args.package).name
        elif converter == "scgt" and args.layout:
            name = Path(args.layout).stem
        elif args.layout:
            name = Path(args.layout).name
        elif args.source:
            name = Path(args.source).name
    source_arg = args.source
    if converter in ("gtl", "rf1", "bmw") and source_arg is None:
        source_arg = args.layout
    if converter == "scgt" and name and name.lower().endswith(".scn"):
        name = Path(name).stem
    try:
        result = run_case(
            args.family, name or "", converter=converter,
            source=source_arg, layout=args.layout, package=args.package,
            limit=max(0, args.limit), jobs=max(1, min(args.jobs, 4)),
            content_dir=args.content_dir, sample_gmt=args.sample_gmt,
            keep=args.keep)
    except Exception as exc:
        print(f"track_audit_harness: {type(exc).__name__}: {exc}",
              file=sys.stderr)
        return 2
    if args.report:
        out = Path(args.report)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    if args.json or not args.report:
        print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result.get("status") in ("clean", "review") else 1


if __name__ == "__main__":
    raise SystemExit(main())
