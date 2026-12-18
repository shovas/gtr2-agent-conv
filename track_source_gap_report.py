#!/usr/bin/env python3
"""Audit loose track layout config availability per source title.

Scans configured title track roots for directories containing loose SimBin/rF1
layout configs (.AIW/.TRK/.SCN/.GDB/.CAM/.CIN), classifies complete layouts
(directly or via unique shared parent AIW/CAM fallback used by track_to_gtr2),
and reports titles whose track data is archive-only/needs custom handling (e.g.
NT2004, Sports Car GT). Read-only; JSON/CLI.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from corpus_paths import CORPUS_ROOT  # noqa: E402
import mas_tool  # noqa: E402

CONFIG_EXTS = frozenset({".aiw", ".trk", ".scn", ".gdb", ".cam", ".cin"})
_ARCHIVE_CONFIG_EXTS = frozenset({
    ".scn", ".aiw", ".gdb", ".cam", ".trk", ".prt", ".veh", ".vhs",
})


def _probe_archive_configs(root: Path) -> dict:
    """Inspect MAS member names for archive-only layout configs/member stats."""
    counts: Counter = Counter()
    member_exts: Counter = Counter()
    total_members = 0
    sources = []
    errors = 0
    for p in sorted(root.rglob("*")):
        if not (p.is_file() and p.suffix.lower() in (".mas", ".gtr", ".gtl")):
            continue
        try:
            _mt, entries = mas_tool.read_archive(p, read_data=False)
        except Exception:
            errors += 1
            continue
        found: Counter = Counter()
        for e in entries:
            total_members += 1
            ext = Path(e.name).suffix.lower() or "<no-extension>"
            member_exts[ext] += 1
            if ext in _ARCHIVE_CONFIG_EXTS:
                found[ext] += 1
        if found:
            counts.update(found)
            if len(sources) < 10:
                sources.append({
                    "archive": p.relative_to(root).as_posix(),
                    "members": dict(sorted(found.items())),
                })
    return {
        "archive_member_total": total_members,
        "archive_member_extensions": dict(sorted(member_exts.items())),
        "archive_config_counts": dict(sorted(counts.items())),
        "archive_config_sources": sources,
        "archive_read_errors": errors,
    }
TRACK_ROOTS = {
    "f12000": ("F12000", "SEASON00/TRACKS"),
    "f1cs2000": ("F1CS2000", "SEASON00/TRACKS"),
    "f12001": ("F12001", "Season01/Tracks"),
    "f12002": ("F12002", "Season02/Tracks"),
    "f1c": ("F1C", "SeasonData/Circuits"),
    "nt2003": ("NT2003", "Tracks"),
    "nt2004": ("NT2004", "Season04/Tracks"),
    "nsr": ("NascarSimRacing", "GameData/Tracks"),
    "gtr1": ("GTR1Vanilla", "GameData/Locations"),
    "gtl": ("GTLSteam", "GameData/Locations"),
    "race07": ("Race07Complete", "GameData/Locations"),
    "race07vanilla": ("Race07Vanilla", "GameData/Locations"),
    "rf1": ("RF1Vanilla", "GameData/Locations"),
    "gsc": ("GameStockCar", "GameData/Locations"),
    "sce": ("StockCarExtreme", "GameData/Locations"),
    "ams": ("Automobilista", "GameData/Locations"),
    "formula_truck": ("FormulaTruck2013", "Gamedata/Locations"),
    "copa": ("CopaPetrobrasdeMarcas", "Gamedata/Locations"),
    "lexus": ("LexusIsfTrackTime", "GameData/Locations"),
    "superleague": ("SuperleagueFormula2009", "GameData/Locations"),
    "toprace": ("SimuladorTopRace2009", "GameData/Locations"),
    "tc2000": ("TC2000", "GameData/Locations"),
    "scgt": ("SportsCarGtUsa", ""),
}


def _ci_child(base: Path, relative: str) -> Path | None:
    cur = base
    if not relative:
        return base if base.is_dir() else None
    for part in Path(relative).parts:
        if not cur.is_dir():
            return None
        found = None
        for child in cur.iterdir():
            if child.name.lower() == part.lower():
                found = child
                break
        if found is None:
            return None
        cur = found
    return cur


def _direct_exts(directory: Path) -> set[str]:
    try:
        return {p.suffix.lower() for p in directory.iterdir()
                if p.is_file() and p.suffix.lower() in CONFIG_EXTS}
    except OSError:
        return set()


def scan_root(root: str | Path) -> dict:
    root = Path(root)
    result = {
        "root": str(root), "exists": root.is_dir(),
        "layout_dirs": 0, "convertible_direct": 0,
        "convertible_via_parent_fallback": 0, "incomplete_no_aiw": 0,
        "missing_counts": {}, "optional_missing_counts": {},
        "incomplete_samples": [],
        "first_level_dirs": 0, "no_loose_config_dirs": 0,
        "archives": 0, "archive_member_total": 0,
        "archive_member_extensions": {}, "archive_config_counts": {},
        "archive_config_sources": [], "archive_read_errors": 0,
    }
    if not root.is_dir():
        return result
    archives = 0
    for p in root.rglob("*"):
        if p.is_file() and p.suffix.lower() in (".mas", ".gtr", ".gtl"):
            archives += 1
    result["archives"] = archives
    first_dirs = [d for d in sorted(root.iterdir()) if d.is_dir()]
    result["first_level_dirs"] = len(first_dirs)
    all_config_dirs: dict[Path, set[str]] = {}
    for d in [root, *[p for p in root.rglob("*") if p.is_dir()]]:
        exts = _direct_exts(d)
        if exts:
            all_config_dirs[d] = exts
    # A directory carrying only shared parent AIW/CAM and containing a child
    # config directory is a location container (e.g. NASCAR/NT2003), not a
    # layout; exclude ancestors of other config dirs.
    layouts = []
    config_dirs = set()
    for d, exts in all_config_dirs.items():
        if any(other != d and d in other.parents for other in all_config_dirs):
            continue
        layouts.append((d, exts))
        config_dirs.add(d)
    # first-level locations whose subtree has no loose layout configs
    no_cfg = 0
    for loc in first_dirs:
        if not any(d == loc or loc in d.parents for d in config_dirs):
            no_cfg += 1
    result["no_loose_config_dirs"] = no_cfg
    missing: Counter = Counter()
    optional_missing: Counter = Counter()
    for layout, exts in layouts:
        result["layout_dirs"] += 1
        parent_exts_files: dict[str, list[Path]] = {}
        if layout.parent != layout:
            for p in layout.parent.iterdir():
                if p.is_file() and p.suffix.lower() in CONFIG_EXTS:
                    parent_exts_files.setdefault(p.suffix.lower(), []).append(p)
        fallback = False
        has_aiw = ".aiw" in exts
        if not has_aiw and len(parent_exts_files.get(".aiw", [])) == 1:
            has_aiw = True
            fallback = True
        # Optional/config variants: track_to_gtr2 can synthesize TRK without
        # SCN/TRK and some engines ship no loose GDB/CAM; report counts rather
        # than marking those layouts unconvertible.
        has_cam = ".cam" in exts or len(parent_exts_files.get(".cam", [])) == 1
        has_gdb = ".gdb" in exts
        has_scn_trk = ".trk" in exts or ".scn" in exts
        for key, ok in (("gdb", has_gdb), ("cam", has_cam),
                        ("scn_or_trk", has_scn_trk)):
            if not ok:
                optional_missing[key] += 1
        if has_aiw:
            if fallback:
                result["convertible_via_parent_fallback"] += 1
            else:
                result["convertible_direct"] += 1
        else:
            result["incomplete_no_aiw"] += 1
            missing["aiw"] += 1
            if len(result["incomplete_samples"]) < 10:
                result["incomplete_samples"].append({
                    "layout": layout.relative_to(root).as_posix(),
                    "present_exts": sorted(exts),
                    "missing": ["aiw"],
                })
    result["missing_counts"] = dict(sorted(missing.items()))
    result["optional_missing_counts"] = dict(sorted(optional_missing.items()))
    if result["layout_dirs"] == 0:
        result.update(_probe_archive_configs(root))
    return result


def scan_titles(families: list[str] | None = None) -> dict:
    names = families or sorted(TRACK_ROOTS)
    rows = []
    for name in names:
        title, rel = TRACK_ROOTS[name]
        root = _ci_child(CORPUS_ROOT / title, rel)
        if root is None:
            rows.append({"family": name, "title": title, "root": str(CORPUS_ROOT / title / rel),
                         "exists": False, "classification": "missing-corpus/root"})
            continue
        data = scan_root(root)
        data["family"] = name
        data["title"] = title
        if not data["exists"]:
            classification = "missing-corpus/root"
        elif data["layout_dirs"] == 0:
            counts = data.get("archive_config_counts") or {}
            if counts:
                classification = (
                    "archive-only-layout-configs (custom extraction/mapping required)")
            else:
                classification = "no-configs-in-loose-or-archives"
        elif data["incomplete_no_aiw"] == 0 and data["convertible_direct"]:
            classification = "complete-loose-configs"
        elif data["incomplete_no_aiw"] == 0 and data["convertible_via_parent_fallback"]:
            classification = "complete-via-parent-fallback"
        else:
            classification = "partial-loose-configs"
        data["classification"] = classification
        rows.append(data)
    return {"titles": rows,
            "summary": {
                "titles": len(rows),
                "present_roots": sum(1 for r in rows if r.get("exists")),
                "layout_dirs": sum(r.get("layout_dirs", 0) for r in rows),
                "convertible_direct": sum(r.get("convertible_direct", 0) for r in rows),
                "convertible_via_parent_fallback": sum(
                    r.get("convertible_via_parent_fallback", 0) for r in rows),
                "incomplete_no_aiw": sum(r.get("incomplete_no_aiw", 0) for r in rows),
                "no_loose_config_dirs": sum(
                    r.get("no_loose_config_dirs", 0) for r in rows),
                "archives_indexed": sum(r.get("archives", 0) for r in rows),
            }}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--family", action="append", default=[],
                    choices=sorted(TRACK_ROOTS))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    report = scan_titles(args.family or None)
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        for r in report["titles"]:
            if not r.get("exists", False):
                print(f"{r['family']:14s} MISSING root {r['root']}")
                continue
            print(f"{r['family']:14s} layouts={r['layout_dirs']:3d} "
                  f"convertible={r['convertible_direct']:3d} "
                  f"fallback={r['convertible_via_parent_fallback']:2d} "
                  f"no_aiw={r['incomplete_no_aiw']:2d} "
                  f"no_cfg_locs={r['no_loose_config_dirs']:2d} "
                  f"archives={r['archives']:4d} "
                  f"archive_cfg={r.get('archive_config_counts',{})} :: {r['classification']}")
        print("TOTAL", report["summary"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
