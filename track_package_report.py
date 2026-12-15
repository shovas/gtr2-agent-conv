#!/usr/bin/env python3
"""Aggregate and verify a track-package run directory.

Handles both report shapes used by the track tools:
  * flat  (raceroom_track_to_gtr2): gmt_converted / gmt_failed / copied
  * nested (gsc_track_to_gtr2):      mas { archive: {converted, failed, ...} }

For every layout it prints converted / failed / written, counts the archive
members on disk, and flags any mismatch between the reported written count and
the on-disk archive members.

Usage: track_package_report.py <run-dir> [--content-dir DIR]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mas_tool  # noqa: E402

_STOCK_SHARED_MAS = {
    "misc.gtr", "teammaps2.gtr", "gtr2logos.gtr",
    "skies_central.gtr", "skies_north.gtr", "skies_south.gtr",
    "skies_lowtex_central.gtr", "skies_lowtex_north.gtr",
    "skies_lowtex_south.gtr",
}


def totals(report: dict) -> tuple[int, int, int]:
    """Return (converted, failed, written) for either report shape."""
    if "mas" in report:
        conv = sum(m.get("converted", 0) for m in report["mas"].values())
        fail = sum(m.get("failed", 0) for m in report["mas"].values())
        writ = sum(m.get("written", 0) for m in report["mas"].values())
        return conv, fail, writ
    return (report.get("gmt_converted", 0), report.get("gmt_failed", 0),
            report.get("gmt_converted", 0) + report.get("gmt_failed", 0))


def disk_members(package: Path) -> int:
    members = 0
    for archive in package.glob("*.gtr"):
        try:
            _mtype, entries = mas_tool.read_archive(archive, read_data=False)
        except Exception:
            continue
        members += len(entries)
    return members


def _shared_mas_names() -> set[str]:
    names = set(_STOCK_SHARED_MAS)
    try:
        from corpus_paths import CORPUS_ROOT
        shared = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
                  / "shared")
        if shared.is_dir():
            for p in shared.iterdir():
                if p.is_file():
                    names.add(p.name.lower())
    except Exception:
        pass
    return names


def audit_package(package: Path, content_dir: Path | None = None,
                  sample_gmt: int = 5) -> dict:
    """Audit one track package: TRK references, AIW/GDB, GMT sample.

    Returns counts plus lists of missing MASFile names, AIW/GDB problems,
    GMT parse/material problems. Resolution is case-insensitive against the
    package directory, optional shared content dir, and stock GTR2 shared
    archive names (Misc.gtr, TeamMaps2.gtr, Skies_*.gtr, ...).
    """
    import gmt_format
    import simbin_text_tool as stt
    import validate_materials

    package = Path(package)
    shared = _shared_mas_names()
    local = {p.name.lower() for p in package.iterdir()
             if p.is_file()} if package.is_dir() else set()
    content = set()
    if content_dir is not None and Path(content_dir).is_dir():
        content = {p.name.lower() for p in Path(content_dir).iterdir()
                   if p.is_file()}
    result = {
        "package": str(package), "trks": 0, "trk_refs": 0,
        "missing_mas": [], "aiw_files": 0, "aiw_problems": [],
        "gdb_files": 0, "gdb_problems": [],
        "gmt_sampled": 0, "gmt_parse_errors": [], "material_warnings": 0,
    }
    for trk in sorted(list(package.glob("*.trk")) + list(package.glob("*.TRK"))):
        result["trks"] += 1
        text = trk.read_text(encoding="latin-1", errors="replace")
        for line in text.splitlines():
            m = re.match(r"^\s*MASFile\s*=\s*(.+?)\s*$", line, re.I)
            if not m:
                continue
            value = m.group(1).split("//", 1)[0].strip().strip('"')
            if not value:
                continue
            result["trk_refs"] += 1
            name = value.replace("\\", "/").split("/")[-1].lower()
            if (name in local or name in content or name in shared):
                continue
            if name not in result["missing_mas"]:
                result["missing_mas"].append(name)
    for aiw in sorted(list(package.glob("*.AIW")) + list(package.glob("*.aiw"))):
        result["aiw_files"] += 1
        try:
            text = aiw.read_text(encoding="latin-1", errors="replace")
            parsed = stt.parse_aiw(text)
            problems = stt.validate_aiw_waypoints(parsed)
            if not parsed.waypoints:
                problems = list(problems) + ["no waypoints"]
            for p in problems:
                result["aiw_problems"].append(f"{aiw.name}: {p}")
        except Exception as exc:
            result["aiw_problems"].append(f"{aiw.name}: parse error {exc}")
    for gdb in sorted(list(package.glob("*.gdb")) + list(package.glob("*.GDB"))):
        result["gdb_files"] += 1
        try:
            ok = gdb.read_bytes()
            text = ok.decode("latin-1")
            from media_tool import decrypt_jca_text
            if ok[:4] == bytes.fromhex("0fb1ffff"):
                text = decrypt_jca_text(ok).decode("latin-1")
            parsed = stt.parse_gdb(text)
            if "race" not in getattr(parsed, "sections", {}):
                # ConfigInfo exposes keys/values; only flag empty parses
                if not getattr(parsed, "values", None):
                    result["gdb_problems"].append(f"{gdb.name}: empty parse")
        except Exception as exc:
            result["gdb_problems"].append(f"{gdb.name}: parse error {exc}")
    if sample_gmt:
        seen = set()
        archives = sorted(package.glob("*.gtr"))
        if not archives and content_dir is not None and Path(content_dir).is_dir():
            archives = sorted(Path(content_dir).glob("*.gtr"))
        for archive in archives:
            try:
                _mt, entries = mas_tool.read_archive(archive)
            except Exception:
                continue
            for entry in entries:
                if not entry.name.lower().endswith(".gmt") or not entry.data:
                    continue
                key = entry.name.lower()
                if key in seen:
                    continue
                seen.add(key)
                result["gmt_sampled"] += 1
                try:
                    parsed = gmt_format.parse_gmt(entry.name, entry.data)
                    if not parsed.meshes:
                        result["gmt_parse_errors"].append(f"{entry.name}: no meshes")
                    else:
                        result["material_warnings"] += len(
                            validate_materials.check_gmt(entry.data, entry.name))
                except Exception as exc:
                    result["gmt_parse_errors"].append(
                        f"{entry.name}: {type(exc).__name__}: {exc}")
                if result["gmt_sampled"] >= sample_gmt:
                    break
            if result["gmt_sampled"] >= sample_gmt:
                break
    return result


def main(argv: list[str]) -> int:
    root = Path(argv[1] if len(argv) > 1 else ".")
    content = None
    if "--content-dir" in argv:
        content = Path(argv[argv.index("--content-dir") + 1])
    if "--audit" in argv:
        audited = 0
        bad = 0
        for pkg in sorted(p for p in root.iterdir()
                          if p.is_dir() and not p.name.startswith(".")):
            if not (list(pkg.glob("*.trk")) + list(pkg.glob("*.TRK"))):
                continue
            audited += 1
            res = audit_package(pkg, content_dir=content)
            problems = (len(res["missing_mas"]) + len(res["aiw_problems"])
                        + len(res["gdb_problems"])
                        + len(res["gmt_parse_errors"]))
            if problems:
                bad += 1
            print(f"{pkg.name:44s} trks={res['trks']} refs={res['trk_refs']} "
                  f"missing={len(res['missing_mas'])} "
                  f"aiw={len(res['aiw_problems'])} gdb={len(res['gdb_problems'])} "
                  f"gmt={res['gmt_sampled']}/{len(res['gmt_parse_errors'])} "
                  f"matwarn={res['material_warnings']}"
                  + (f" missing_refs={res['missing_mas'][:4]}" if res['missing_mas'] else ""))
            if problems:
                for key in ("missing_mas", "aiw_problems", "gdb_problems",
                            "gmt_parse_errors"):
                    for item in res[key][:3]:
                        print(f"    {key}: {item}")
        print(f"audited {audited} packages, {bad} with problems")
        return 1 if bad else 0
    reports = sorted(root.glob("*.json"))
    if not reports:
        print(f"no reports under {root}")
        return 2
    total = {"converted": 0, "failed": 0, "written": 0}
    mismatches = []
    print(f"{'layout':44s} {'conv':>6s} {'fail':>5s} {'writ':>6s} {'disk':>6s}")
    for path in reports:
        report = json.loads(path.read_text())
        conv, fail, writ = totals(report)
        package = root / path.stem
        disk = disk_members(package) if package.is_dir() else 0
        if disk == 0 and content is not None and content.is_dir() and "mas" in report:
            # Shared-content layout: resolve each referenced archive by stem.
            for name in report["mas"]:
                archive = content / (Path(name).stem + ".gtr")
                if archive.is_file():
                    try:
                        _mtype, entries = mas_tool.read_archive(archive, read_data=False)
                        disk += len(entries)
                    except Exception:
                        pass
        total["converted"] += conv
        total["failed"] += fail
        total["written"] += writ
        flag = ""
        if package.is_dir() and writ == 0 and disk > 0:
            flag = "  (all reused)"
        elif package.is_dir() and disk != writ:
            mismatches.append((path.stem, writ, disk))
            flag = "  <-- MISMATCH"
        print(f"{path.stem:44s} {conv:6d} {fail:5d} {writ:6d} {disk:6d}{flag}")
    print(f"{'TOTALS':44s} {total['converted']:6d} {total['failed']:5d} {total['written']:6d}")
    if mismatches:
        print(f"written-vs-disk mismatches: {mismatches}")
        return 1
    print("written counts match archive members on disk for every package")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
