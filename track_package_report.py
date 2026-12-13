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
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mas_tool  # noqa: E402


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


def main(argv: list[str]) -> int:
    root = Path(argv[1] if len(argv) > 1 else ".")
    content = None
    if "--content-dir" in argv:
        content = Path(argv[argv.index("--content-dir") + 1])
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
