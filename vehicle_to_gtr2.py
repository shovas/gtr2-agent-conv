#!/usr/bin/env python3
"""Shared vehicle conversion facade for ISIMotor-lineage simulators → GTR2.

The implementation lives in :mod:`race07_vehicle_to_gtr2`; despite its name it
is already family-agnostic and has been verified on four families:

* Race07 — 33/33 cars converted and validated whole-game.
* rFactor 1 — 12/12 top-level vehicle directories, 0 failures (failure taxonomy:
  a single documented physics warning class, ``missing .eng/.hdc`` — RF1 uses
  ``.hdv``).
* BMW M3 Challenge — Safetycar, BMW M3 (35 archives, 33 textures), 0 failures.
* Volvo The Game — Volvo_S40 (78 meshes, 151 archives), SafetyCar (41 meshes,
  88 archives), 0 failures.

This module is the single import point for vehicle conversion; it adds no new
conversion logic. Game data is never copied into the repository — outputs go
to an explicit target directory outside the repo (TMPDIR).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Re-export the shared implementation so callers import one stable module
# regardless of which family produced the source tree.
from race07_vehicle_to_gtr2 import (  # noqa: F401
    convert_car,
    validate_output,
    _fix_hdc_tire_settings,
)

FAMILIES = ("Race07", "rFactor 1", "BMW M3 Challenge", "Volvo The Game")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", help="source vehicle directory (any ISIMotor family)")
    ap.add_argument("target", help="writable output directory")
    args = ap.parse_args(argv)
    report = convert_car(args.source, args.target)
    if "error" in report:
        print(f"vehicle_to_gtr2: {report['error']}", file=sys.stderr)
        return 2
    validation = validate_output(args.target)
    problems = validation.get("errors", [])
    print(f"meshes={report['meshes']} failed={len(report['failed_meshes'])} "
          f"archives={report['archive_members']} textures={report['textures']} "
          f"validation_ok={validation.get('ok')} problems={len(problems)}")
    return 0 if not report["failed_meshes"] and validation.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
