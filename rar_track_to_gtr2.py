#!/usr/bin/env python3
"""Convert F1C/NASCAR Thunder 2004 track layouts from RAR config overlays.

The loose trees carry media archives/skins, while per-layout SCN/GDB/AIW/CAM/
CIN live in RAR4 archives misnamed ``main.dmp``.  This driver extracts the
family config subtree with :mod:`config_archive`, pairs each layout with its
original media location, converts referenced archives through
:func:`track_to_gtr2.build`, and audits every resulting GTR2-style package.
Offline validation only - not in-game acceptance.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import config_archive  # noqa: E402
import track_package_report  # noqa: E402
import track_to_gtr2  # noqa: E402

FAMILIES = {
    "f1c": {"title": "F1C", "track_root": "SeasonData/Circuits"},
    "nt2004": {"title": "NT2004", "track_root": "Season04/Tracks"},
}


def family_track_root(family: str) -> Path:
    from corpus_paths import CORPUS_ROOT
    try:
        info = FAMILIES[family]
    except KeyError as exc:
        raise ValueError(
            f"unknown RAR track family {family!r}; choices: "
            f"{', '.join(sorted(FAMILIES))}") from exc
    return CORPUS_ROOT / info["title"] / info["track_root"]


def discover_layouts(config_root: str | Path) -> list[dict]:
    """Find layout dirs containing SCN configs below an extracted RAR root."""
    root = Path(config_root)
    rows: list[dict] = []
    for scn in sorted(root.rglob("*")):
        if not (scn.is_file() and scn.suffix.lower() == ".scn"):
            continue
        layout_dir = scn.parent
        try:
            rel = layout_dir.relative_to(root)
        except ValueError:
            continue
        if len(rel.parts) < 2:
            continue  # shared root config, not a location/layout directory
        suffixes = {}
        for p in sorted(layout_dir.iterdir()):
            if p.is_file():
                suffixes.setdefault(p.suffix.lower(), []).append(p.name)
        parent_suffixes = {}
        for p in sorted(layout_dir.parent.iterdir()):
            if p.is_file():
                parent_suffixes.setdefault(p.suffix.lower(), []).append(p.name)
        rows.append({
            "key": rel.as_posix(),
            "location": rel.parent.as_posix(),
            "layout": layout_dir.name,
            "config_files": {
                ext: suffixes.get(ext, []) for ext in
                (".scn", ".gdb", ".aiw", ".cam", ".cin")},
            "parent_config_files": {
                ext: parent_suffixes.get(ext, []) for ext in
                (".aiw", ".cam", ".cin", ".gdb")},
            "scn": scn.name,
        })
    return rows


def _audit_summary(audit: dict) -> dict:
    problems = (
        len(audit.get("missing_mas", []))
        + len(audit.get("missing_trk_meshes", []))
        + len(audit.get("trk_scene_problems", []))
        + len(audit.get("aiw_problems", []))
        + len(audit.get("gdb_problems", []))
        + len(audit.get("gmt_parse_errors", []))
        + len(audit.get("hat_problems", [])))
    return {
        "trks": audit.get("trks", 0),
        "trk_refs": audit.get("trk_refs", 0),
        "trk_searchpaths": audit.get("trk_searchpaths", 0),
        "trk_mesh_refs": audit.get("trk_mesh_refs", 0),
        "missing_mas": audit.get("missing_mas", []),
        "missing_trk_meshes": audit.get("missing_trk_meshes", []),
        "trk_scene_problems": audit.get("trk_scene_problems", []),
        "aiw_files": audit.get("aiw_files", 0),
        "aiw_problems": audit.get("aiw_problems", []),
        "aiw_total_waypoints": audit.get("aiw_total_waypoints", 0),
        "aiw_grid_entries": audit.get("aiw_grid_entries", 0),
        "gdb_files": audit.get("gdb_files", 0),
        "gdb_problems": audit.get("gdb_problems", []),
        "gdb_metadata": audit.get("gdb_metadata", []),
        "gmt_sampled": audit.get("gmt_sampled", 0),
        "gmt_parse_errors": audit.get("gmt_parse_errors", []),
        "material_warnings": audit.get("material_warnings", 0),
        "material_warning_names": audit.get("material_warning_names", {}),
        "material_warning_samples": audit.get(
            "material_warning_samples", [])[:20],
        "hat_problems": audit.get("hat_problems", []),
        "problem_count": problems,
    }


def convert_layout(layout_row: dict, media_root: str | Path,
                   config_root: str | Path, target_root: str | Path, *,
                   limit: int = 0, jobs: int = 1,
                   sample_gmt: int = 5) -> dict:
    """Convert/audit one layout from media tree + extracted RAR config tree."""
    media_root = Path(media_root)
    config_root = Path(config_root)
    target_root = Path(target_root)
    key = layout_row["key"]
    layout_name = layout_row["layout"]
    target = target_root / layout_name
    started = time.monotonic()
    row = {
        "key": key, "layout": layout_name,
        "location": layout_row["location"],
        "scn": layout_row.get("scn"),
        "target": str(target),
        "status": "error", "error": None,
        "conversion": None, "audit": None,
    }
    try:
        report = track_to_gtr2.build(
            media_root / layout_row["location"],
            media_root / key,
            target,
            limit=limit, jobs=jobs, name=layout_name,
            config_location=config_root / layout_row["location"],
            config_layout=config_root / key,
            referenced_only=True)
    except Exception as exc:
        row["error"] = f"{type(exc).__name__}: {exc}"
        row["elapsed_s"] = round(time.monotonic() - started, 2)
        return row
    mas = report.get("mas", {})
    conversion = {
        "trk": report.get("trk"),
        "trk_source": report.get("trk_source"),
        "scn_source": report.get("scn_source"),
        "configs": report.get("configs", []),
        "parent_config_fallbacks": report.get("parent_config_fallbacks", []),
        "unresolved_mas": report.get("unresolved_mas", []),
        "archives": len(mas),
        "converted": sum(v.get("converted", 0) for v in mas.values()),
        "copied": sum(v.get("copied", 0) for v in mas.values()),
        "failed": sum(v.get("failed", 0) for v in mas.values()),
        "written": sum(v.get("written", 0) for v in mas.values()),
        "archive_details": mas,
    }
    row["conversion"] = conversion
    audit = track_package_report.audit_package(target, sample_gmt=sample_gmt)
    row["audit"] = _audit_summary(audit)
    row["package_bytes"] = sum(
        p.stat().st_size for p in target.rglob("*") if p.is_file())
    if conversion["unresolved_mas"]:
        row["status"] = "error"
        row["error"] = "unresolved MAS refs: " + ", ".join(
            conversion["unresolved_mas"])
    else:
        row["status"] = "converted"
    row["elapsed_s"] = round(time.monotonic() - started, 2)
    return row


def convert_series_tyres(config_root: str | Path, out_dir: str | Path) -> dict:
    """Convert series ``*.tbc`` tire brands from the overlay to ``*.tyr``.

    Track GDB ``TireBrandOverride`` values (e.g. ``Speedway_G3``) name series
    tire brands that live at the shared Vehicles root of the RAR config
    overlay. Track packages cannot carry them (they belong in the ``Teams``
    tree), so write converted copies to *out_dir* for the install step.
    """
    import race07_vehicle_to_gtr2 as pipeline
    out = Path(out_dir)
    written: list[str] = []
    skipped: list[str] = []
    for tbc in sorted(Path(config_root).rglob("*.tbc")):
        converted, _change = pipeline._adapt_config(
            f"{tbc.stem}.tyr", tbc.read_bytes(), None)
        out.mkdir(parents=True, exist_ok=True)
        target = out / f"{tbc.stem}.tyr"
        if target.exists():
            skipped.append(target.name)
            continue
        target.write_bytes(converted)
        written.append(target.name)
    return {"out_dir": str(out), "written": written, "skipped_existing": skipped}


def convert_all(family: str, target_root: str | Path, *,
                archive: str | Path | None = None,
                media_root: str | Path | None = None,
                only: tuple[str, ...] = (),
                limit: int = 0, jobs: int = 1,
                sample_gmt: int = 5) -> dict:
    """Extract family RAR configs, convert all layouts, return a report."""
    media = Path(media_root) if media_root is not None else family_track_root(family)
    archive_path = (Path(archive) if archive is not None else
                    config_archive.find_config_archive(media))
    if archive_path is None:
        raise FileNotFoundError(f"no RAR config archive found near {media}")
    if not config_archive.is_rar_archive(archive_path):
        raise ValueError(f"not a RAR config archive: {archive_path}")
    rel_prefix = config_archive.relative_prefix_for_root(archive_path, media)
    out_root = Path(target_root)
    out_root.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    report: dict = {
        "family": family, "media_root": str(media),
        "target_root": str(out_root), "layouts": [], "summary": {},
        "scope": "F1C/NT2004 RAR config-overlay track packages "
                 "(SCN/TRK/AIW/GDB/CAM/CIN + referenced archives; offline audit)",
    }
    with tempfile.TemporaryDirectory(
            prefix=f"gtr2_{family}_track_config_") as td:
        info = config_archive.extract_subtree(
            archive_path, rel_prefix, td)
        config_root = Path(info["extracted_family_root"])
        report["config_archive"] = info
        veh_prefix = rel_prefix.rsplit("/", 1)[0] + "/Vehicles"
        with tempfile.TemporaryDirectory(
                prefix=f"gtr2_{family}_series_tyres_") as tv:
            try:
                veh_info = config_archive.extract_subtree(
                    archive_path, veh_prefix, tv)
            except Exception as exc:
                report["series_tyres"] = {"error": str(exc)}
            else:
                report["series_tyres"] = convert_series_tyres(
                    veh_info["extracted_family_root"],
                    out_root / "series_tyres")
        layouts = discover_layouts(config_root)
        if only:
            tokens = tuple(t.lower() for t in only if t)
            layouts = [
                r for r in layouts
                if any(t in r["key"].lower() or t in r["layout"].lower()
                       for t in tokens)]
        report["layout_count"] = len(layouts)
        for row in layouts:
            report["layouts"].append(
                convert_layout(
                    row, media, config_root, out_root,
                    limit=limit, jobs=jobs, sample_gmt=sample_gmt))
    layouts = report["layouts"]
    audits = [r["audit"] for r in layouts if r.get("audit")]
    conv = [r["conversion"] for r in layouts if r.get("conversion")]
    report["summary"] = {
        "layouts": len(layouts),
        "converted": sum(1 for r in layouts if r["status"] == "converted"),
        "errors": sum(1 for r in layouts if r["status"] != "converted"),
        "audited": len(audits),
        "audit_clean": sum(1 for a in audits if a["problem_count"] == 0),
        "audit_problems": sum(a["problem_count"] for a in audits),
        "archives": sum(c["archives"] for c in conv),
        "converted_members": sum(c["converted"] for c in conv),
        "copied_members": sum(c["copied"] for c in conv),
        "failed_members": sum(c["failed"] for c in conv),
        "written_members": sum(c["written"] for c in conv),
        "config_files": sum(len(c["configs"]) for c in conv),
        "trks": sum(a["trks"] for a in audits),
        "trk_mesh_refs": sum(a["trk_mesh_refs"] for a in audits),
        "aiw_files": sum(a["aiw_files"] for a in audits),
        "aiw_waypoints": sum(a["aiw_total_waypoints"] for a in audits),
        "gdb_files": sum(a["gdb_files"] for a in audits),
        "gdb_problems": sum(len(a["gdb_problems"]) for a in audits),
        "aiw_problems": sum(len(a["aiw_problems"]) for a in audits),
        "missing_mas": sum(len(a["missing_mas"]) for a in audits),
        "missing_trk_meshes": sum(
            len(a["missing_trk_meshes"]) for a in audits),
        "trk_scene_problems": sum(
            len(a.get("trk_scene_problems", [])) for a in audits),
        "gmt_sampled": sum(a["gmt_sampled"] for a in audits),
        "gmt_parse_errors": sum(
            len(a["gmt_parse_errors"]) for a in audits),
        "material_warnings": sum(a["material_warnings"] for a in audits),
        "material_warning_names": {
            name: sum(a.get("material_warning_names", {}).get(name, 0)
                      for a in audits)
            for name in sorted({
                n for a in audits
                for n in a.get("material_warning_names", {})})},
        "package_bytes": sum(r.get("package_bytes", 0) for r in layouts),
        "elapsed_s": sum(r.get("elapsed_s", 0) for r in layouts),
    }
    report["duration_s"] = round(time.monotonic() - started, 2)
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--family", required=True, choices=sorted(FAMILIES))
    ap.add_argument("--target-root", required=True)
    ap.add_argument("--archive", default=None,
                    help="RAR config archive (default: nearby main.dmp)")
    ap.add_argument("--media-root", default=None,
                    help="override source track root (default: named family)")
    ap.add_argument("--only", action="append", default=[],
                    help="filter layouts by key/name token (repeatable)")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--sample-gmt", type=int, default=5)
    ap.add_argument("--report", default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        report = convert_all(
            args.family, args.target_root, archive=args.archive,
            media_root=args.media_root, only=tuple(args.only),
            limit=max(0, args.limit),
            jobs=max(1, min(args.jobs, 4)),
            sample_gmt=max(0, args.sample_gmt))
    except Exception as exc:
        print(f"rar_track_to_gtr2: {type(exc).__name__}: {exc}",
              file=sys.stderr)
        return 2
    if args.report:
        out = Path(args.report)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    if args.json or not args.report:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(json.dumps(report["summary"], indent=2, sort_keys=True))
    summary = report["summary"]
    return 0 if summary["errors"] == 0 and summary["audit_problems"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
