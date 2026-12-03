#!/usr/bin/env python3
"""Corpus-backed GTR2-target safety checks for a converted location tree.

Errors are limits that every local GTR2/GTL/rF1/GSC/SCE/AMS corpus satisfies
(`garagespots` 1..3, `Instance=` ≤31 chars, location folder ≤32 chars).
Advisories are external-converter heuristics or stock conventions that are not
proven engine rules (`pitspots` ≤60, non-empty GRID/TELEPORT, shared MAS files).

This tool never rewrites files; it reports potential in-game blockers only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

MAX_GARAGESPOTS = 3
MAX_INSTANCE = 31
MAX_FOLDER = 32
ADVISORY_PITSPOTS = 60
SHARED_MAS = ("skies_central.gtr", "teammaps2.gtr", "misc.gtr")


def _text(path: Path) -> str:
    return path.read_text(encoding="latin-1", errors="replace")


def _sections(text: str) -> dict[str, str]:
    parts = re.split(r"(?m)^(\[[A-Za-z]+\])\s*$", text)
    return {parts[i].upper(): parts[i + 1]
            for i in range(1, len(parts), 2)}


def validate_tree(root: str | Path) -> dict:
    base = Path(root)
    locations = base / "Locations" if (base / "Locations").is_dir() else base
    result = {"tree": str(base), "errors": [], "advisories": [],
              "counts": {"aiw": 0, "trk": 0, "instance_names": 0}}

    if locations.is_dir():
        for folder in sorted(p for p in locations.iterdir() if p.is_dir()):
            if len(folder.name) > MAX_FOLDER:
                result["errors"].append(f"folder {folder.name}: "
                                        f">{MAX_FOLDER} characters")

    for path in sorted(base.rglob("*")):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        if suffix == ".aiw":
            result["counts"]["aiw"] += 1
            text = _text(path)
            garages = re.search(r"(?im)^\s*garagespots\s*=\s*(\d+)", text)
            if garages and int(garages.group(1)) > MAX_GARAGESPOTS:
                result["errors"].append(
                    f"{path.name}: garagespots={garages.group(1)} "
                    f"> {MAX_GARAGESPOTS}")
            pits = re.search(r"(?im)^\s*pitspots\s*=\s*(\d+)", text)
            if pits and int(pits.group(1)) > ADVISORY_PITSPOTS:
                result["advisories"].append(
                    f"{path.name}: pitspots={pits.group(1)} "
                    f"> {ADVISORY_PITSPOTS} (heuristic)")
            sections = _sections(text)
            for name in ("[GRID]", "[TELEPORT]"):
                if not re.search(r"(?im)^\s*\w+\s*=", sections.get(name, "")):
                    result["advisories"].append(
                        f"{path.name}: empty {name} section")
        elif suffix == ".trk":
            result["counts"]["trk"] += 1
            text = _text(path)
            names = [m.group(1) for m in
                     re.finditer(r"(?im)^\s*Instance\s*=\s*(\S+)", text)]
            result["counts"]["instance_names"] += len(names)
            long_names = [name for name in names if len(name) > MAX_INSTANCE]
            if long_names:
                result["errors"].append(
                    f"{path.name}: {len(long_names)} Instance names "
                    f">{MAX_INSTANCE} chars (e.g. {long_names[0][:20]}...)")
            mas = {m.group(1).lower() for m in
                   re.finditer(r"(?im)^\s*MASFile\s*=\s*(\S+)", text)}
            missing = [name for name in SHARED_MAS if name not in mas]
            if missing:
                result["advisories"].append(
                    f"{path.name}: stock shared archives not referenced: "
                    + ", ".join(missing))
    result["ok"] = not result["errors"]
    return result


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("tree", help="converted GTR2 location tree")
    ap.add_argument("--json", action="store_true", help="emit full JSON report")
    args = ap.parse_args(argv)
    if not Path(args.tree).is_dir():
        print(f"validate_runtime_safety: not a directory: {args.tree}", file=sys.stderr)
        return 2
    report = validate_tree(args.tree)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"tree: {report['tree']}")
        print(f"counts: {report['counts']}")
        for issue in report["errors"]:
            print(f"ERROR: {issue}")
        for issue in report["advisories"]:
            print(f"ADVISORY: {issue}")
        print("OK" if report["ok"] else
              f"FAIL: {len(report['errors'])} error(s)")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
