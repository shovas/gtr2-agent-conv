#!/usr/bin/env python3
"""Shared vehicle conversion facade for ISIMotor-lineage simulators → GTR2.

The implementation lives in :mod:`race07_vehicle_to_gtr2`; it is family-agnostic
and handles both Race07-style `.car/.cas` trees and rFactor/GSC-family
`.veh/.hdv/.gen/.ini` trees:

* Race07 — 33/33 cars converted and validated whole-game.
* rFactor 1 — `.veh` → `.car`, `.hdv` → `.hdc`, `.ini` → `.eng/.grb/.dmg`,
  `.pm` → `.sp`, `.tbc` → `.tyr`, `.gen` → `.cas`, `.sfx` → `.aud`; rTrainer
  24 cars / 51 meshes validate cleanly.
* GSC/AMS/SCE/Copa — `.veh` packaging with converted fuel/gears/tyres/damage/
  suspension/head physics and shared MAS resolution; embedded EXE vehicle
  configs and explicit content roots/overlays are supported for relocated/mod
  trees (e.g. GSC VectraGT_SC 117 meshes in 4 archives, clean validation).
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
from pathlib import Path, PurePosixPath, PureWindowsPath

# Re-export the shared implementation so callers import one stable module
# regardless of which family produced the source tree.
from race07_vehicle_to_gtr2 import (  # noqa: F401
    convert_car,
    validate_output,
    _fix_hdc_tire_settings,
)

FAMILIES = ("Race07", "rFactor 1", "BMW M3 Challenge", "Volvo The Game",
            "Game Stock Car", "Automobilista", "Stock Car Extreme",
            "Copa Petrobras de Marcas")


def parse_source_overlays(values: list[str]) -> dict[Path, bytes]:
    """Read explicit RELATIVE=FILE config payloads for the source VFS."""
    overlays: dict[Path, bytes] = {}
    seen: set[str] = set()
    for value in values:
        if "=" not in value:
            raise ValueError(f"overlay must be RELATIVE=FILE: {value}")
        rel_text, file_text = value.split("=", 1)
        rel_text = rel_text.replace("\\", "/")
        rel = PurePosixPath(rel_text)
        if (not rel_text or rel.is_absolute()
                or PureWindowsPath(rel_text).is_absolute()
                or any(part in ("", ".", "..") for part in rel.parts)):
            raise ValueError(f"overlay path must be a safe relative path: {rel_text}")
        key = rel.as_posix().casefold()
        if key in seen:
            raise ValueError(f"duplicate source overlay path: {rel_text}")
        seen.add(key)
        path = Path(file_text)
        if not path.is_file():
            raise ValueError(f"source overlay file not found: {path}")
        overlays[Path(rel.as_posix())] = path.read_bytes()
    return overlays


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", help="source vehicle directory (any ISIMotor family)")
    ap.add_argument("target", help="writable output directory")
    ap.add_argument("--content-root", default=None,
                    help="explicit vehicle-content root for shared MAS search")
    ap.add_argument("--embedded-exe", default=None,
                    help="explicit GSC-family EXE containing embedded configs")
    ap.add_argument("--no-auto-embedded", action="store_true",
                    help="disable automatic GSC-family embedded EXE discovery")
    ap.add_argument("--prefer-embedded", action="store_true",
                    help="use embedded configs when loose files also exist")
    ap.add_argument("--source-overlay", action="append", default=[],
                    metavar="RELATIVE=FILE",
                    help="mount one config payload into the source VFS; repeatable")
    args = ap.parse_args(argv)
    try:
        source_overlays = parse_source_overlays(args.source_overlay)
    except (OSError, ValueError) as exc:
        print(f"vehicle_to_gtr2: {exc}", file=sys.stderr)
        return 2
    report = convert_car(
        args.source, args.target, content_root=args.content_root,
        embedded_exe=args.embedded_exe,
        auto_embedded=not args.no_auto_embedded,
        prefer_embedded=args.prefer_embedded,
        source_overlays=source_overlays or None)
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
