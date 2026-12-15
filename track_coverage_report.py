#!/usr/bin/env python3
"""Summarize archived per-layout GTR2 track conversion reports by suite.

Reads the compact JSON package reports saved under the project archive
(``conversion-reports/tracks/<suite>/*.json``) and aggregates layout counts,
archive member outcomes, configs/TRK presence and unresolved MAS references.
It is a read-only coverage/audit summary; it does not convert packages or claim
in-game acceptance.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

DEFAULT_ARCHIVE = (Path(__file__).resolve().parent.parent /
                   "gtr2-project-archive" / "conversion-reports" / "tracks")

# Canonical final suites (bounded/duplicate historical runs excluded).
SUITES = {
    "ams_full": "Automobilista",
    "copa_tracks": "Copa Petrobras de Marcas",
    "f12000_tracks_v4": "F1 2000",
    "f12001_tracks_v5": "F1 2001",
    "f12002_tracks_v5": "F1 2002",
    "f1cs2000_tracks_v4": "F1 Championship Season 2000",
    "gsc_tracks_v2": "Game Stock Car",
    "gtr1_tracks_v4": "GTR (2004)",
    "nsr_tracks_v3": "NASCAR SimRacing",
    "nt2003_tracks_v3": "NASCAR Thunder 2003",
    "nt2004_tracks_v3": "NASCAR Thunder 2004",
    "rr2_tracks": "RaceRoom The Game 2",
    "rr_hockenheim_layouts": "RaceRoom The Game",
    "sce_tracks": "Stock Car Extreme",
    "scgt_tracks_v3": "Sports Car GT",
    "superleague_tracks": "Superleague Formula 2009",
    "tc2000_fix_v2": "TC 2000",
    "tr2009_tracks": "Top Race 2009",
    "volvo_tracks": "Volvo The Game",
}


def _summarize_reports(files: list[Path]) -> dict:
    row = {
        "layouts": 0, "parse_errors": 0,
        "archives": 0, "converted": 0, "copied": 0, "failed": 0,
        "written": 0, "extracted": 0,
        "unresolved_mas": 0,
        "layouts_missing_trk": 0, "layouts_zero_configs": 0,
        "layouts_with_unresolved_mas": 0,
        "archive_errors": 0,
        "scn_sources": Counter(),
        "config_extensions": Counter(),
        "report_keysets": Counter(),
        "unresolved_samples": [],
    }
    for path in sorted(files):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            row["parse_errors"] += 1
            continue
        if not isinstance(data, dict):
            row["parse_errors"] += 1
            continue
        row["layouts"] += 1
        row["report_keysets"][",".join(sorted(data.keys()))] += 1
        row["scn_sources"][str(data.get("scn_source", "unknown"))] += 1
        configs = data.get("configs") or []
        if not configs:
            row["layouts_zero_configs"] += 1
        for cfg in configs:
            ext = Path(str(cfg)).suffix.lower() or "<none>"
            row["config_extensions"][ext] += 1
        if not data.get("trk"):
            row["layouts_missing_trk"] += 1
        unresolved = data.get("unresolved_mas") or []
        if unresolved:
            row["layouts_with_unresolved_mas"] += 1
            row["unresolved_mas"] += len(unresolved)
            if len(row["unresolved_samples"]) < 5:
                row["unresolved_samples"].append({
                    "report": path.name,
                    "refs": [str(x) for x in unresolved[:5]],
                })
        errors = data.get("errors")
        if isinstance(errors, (list, tuple)):
            row["archive_errors"] += len(errors)
        elif isinstance(errors, int):
            row["archive_errors"] += errors
        if isinstance(data.get("mas"), dict):
            for report in data["mas"].values():
                if not isinstance(report, dict):
                    continue
                row["archives"] += 1
                for key in ("converted", "copied", "failed", "written",
                            "extracted"):
                    value = report.get(key, 0)
                    if isinstance(value, int):
                        row[key] += value
            if row["unresolved_mas"] and "converted" in row:
                pass
        else:
            # RaceRoom/Volvo schema carries top-level totals.
            row["archives"] += int(data.get("source_archives", 0) or 0)
            for key in ("gmt_converted", "copied", "gmt_failed"):
                value = data.get(key, 0)
                if isinstance(value, int):
                    target = {"gmt_converted": "converted",
                              "gmt_failed": "failed"}.get(key, key)
                    row[target] += value
    for key in ("scn_sources", "config_extensions", "report_keysets"):
        row[key] = dict(sorted(row[key].items()))
    return row


def summarize_tree(base: str | Path = DEFAULT_ARCHIVE) -> dict:
    base = Path(base)
    suites = []
    for directory, title in SUITES.items():
        path = base / directory
        if not path.is_dir():
            continue
        files = sorted(p for p in path.glob("*.json") if p.is_file())
        if not files:
            continue
        row = _summarize_reports(files)
        row["suite"] = directory
        row["title"] = title
        row["report_files"] = len(files)
        suites.append(row)
    totals = {
        "suites": len(suites),
        "layouts": sum(r["layouts"] for r in suites),
        "archives": sum(r["archives"] for r in suites),
        "converted": sum(r["converted"] for r in suites),
        "copied": sum(r["copied"] for r in suites),
        "failed": sum(r["failed"] for r in suites),
        "written": sum(r["written"] for r in suites),
        "unresolved_mas": sum(r["unresolved_mas"] for r in suites),
    }
    return {"archive_tracks_root": str(base), "suites": suites,
            "totals": totals,
            "limitations": [
                "Aggregates archived per-package conversion reports; it does "
                "not re-audit converted package trees (many scratch trees were "
                "deleted in cleanup) or verify in-game loading.",
                "unresolved_mas counts reported refs; see SUITE-TASK N15/N16 "
                "for source-side vs converter classification.",
            ]}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tracks-root", default=str(DEFAULT_ARCHIVE))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    report = summarize_tree(args.tracks_root)
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        for row in report["suites"]:
            print(f"{row['title']}: layouts={row['layouts']} "
                  f"archives={row['archives']} converted={row['converted']} "
                  f"failed={row['failed']} written={row['written']} "
                  f"unresolved_mas={row['unresolved_mas']}")
        print("TOTAL", report["totals"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
