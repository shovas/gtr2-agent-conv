#!/usr/bin/env python3
"""Assemble a RaceRoom track layout into a GTR2-style loose-file track tree.

RaceRoom keeps its track content loose (thousands of JCA GMTs plus textures)
and references it from a JCA-wrapped ``.trk`` through ``SearchPath`` entries
(no ``MASFile`` lines). This tool:

* converts every loose GMT of the location with ``raceroom_to_gtr2`` and
  writes it at the same relative path (GTR2 finds loose files via SearchPath);
* carries textures and other media unchanged;
* decrypts the JCA-wrapped text configs (``.trk/.gdb/.cam/.aiw/.grd/.cin``)
  and rewrites the layout AIW to SimBin conventions;
* omits source ``.hat`` caches (the shipped RaceRoom HATs are ``ver008``
  caches with no same-layout stock GTR2 signature; let GTR2 regenerate the
  HAT from the converted AIW/TRK like the other track converters);
* leaves the TRK's SearchPath structure intact (paths rewritten to be
  relative to the output root).

The TRK references content through ``SearchPath=GAMEDATA\LOCATIONS\<track>\...``
entries, so the output tree is meant to be installed at
``GameData/Locations/<track>`` for those paths to resolve.

Offline structural validation only - not in-game acceptance.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import gmt_format
import mas_tool  # noqa: F401  (kept for parity with the other track tools)
import media_tool
import raceroom_to_gtr2
import simbin_text_tool as stt

CONFIG_SUFFIXES = (".trk", ".gdb", ".cam", ".aiw", ".grd", ".cin")


def _config_bytes(path: Path) -> bytes:
    data = path.read_bytes()
    if data[:4] == b"\x0f\xb1\xff\xff":
        data = media_tool.decrypt_jca_text(data)
    return data


def build(location: str | Path, layout: str | Path, target: str | Path,
          limit: int = 0, jobs: int = 1) -> dict:
    """Convert one RaceRoom location into ``target`` keeping relative paths.

    ``jobs > 1`` converts the GMTs in a bounded process pool (the same worker
    design as :func:`raceroom_to_gtr2.convert_tree`); the parent writes them.
    """
    location = Path(location)
    layout = Path(layout)
    target = Path(target)
    target.mkdir(parents=True, exist_ok=True)
    template = raceroom_to_gtr2.DEFAULT_TEMPLATE.read_bytes()
    gmt_format.parse_gmt("template.gmt", data=template)
    report = {"location": location.name, "layout": layout.name,
              "gmt_converted": 0, "gmt_failed": 0, "copied": 0,
              "configs": [], "source_hats_omitted": [], "errors": []}
    files = [p for p in sorted(location.rglob("*")) if p.is_file()]
    gmt_paths = [p for p in files if p.suffix.lower() == ".gmt"]
    if limit:
        gmt_paths = gmt_paths[:limit]
    converted: dict[Path, bytes | None] = {}
    if jobs > 1 and len(gmt_paths) > 1:
        import os
        from concurrent.futures import ProcessPoolExecutor
        tasks = [(str(p.relative_to(location)), str(p)) for p in gmt_paths]
        workers = max(1, min(jobs, os.cpu_count() or 1, 4))
        with ProcessPoolExecutor(max_workers=workers,
                                 initializer=raceroom_to_gtr2._init_worker,
                                 initargs=(template,)) as pool:
            for rel, out, action in pool.map(raceroom_to_gtr2._convert_one, tasks):
                converted[location / rel] = out
                if out is None:
                    report["gmt_failed"] += 1
                    report["errors"].append(f"{rel}: {action}"[:160])
    for path in files:
        rel = path.relative_to(location)
        suffix = path.suffix.lower()
        destination = target / rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        if suffix == ".gmt":
            if limit and path not in gmt_paths:
                continue
            if converted:
                out = converted.get(path)
                if out is None:
                    continue
                destination.write_bytes(out)
                report["gmt_converted"] += 1
                continue
            try:
                dec = raceroom_to_gtr2.decrypt_gmt(path.read_bytes())
                out = None
                if dec is not None:
                    out, _action = raceroom_to_gtr2.convert_bytes(dec, template)
                if out is None:
                    report["gmt_failed"] += 1
                    continue
                destination.write_bytes(out)
                report["gmt_converted"] += 1
            except Exception as exc:  # keep going; classify instead of crashing
                report["gmt_failed"] += 1
                report["errors"].append(f"{rel}: {type(exc).__name__}: {exc}"[:160])
        elif suffix == ".hat":
            report["source_hats_omitted"].append(str(rel))
            continue
        elif suffix in CONFIG_SUFFIXES:
            data = _config_bytes(path)
            if suffix == ".aiw":
                data = stt.aiw_for_simbin(data.decode("latin-1")).encode("latin-1")
            destination.write_bytes(data)
            report["configs"].append(str(rel))
        else:
            data = path.read_bytes()
            if data[:4] == b"\x0f\xb1\xff\xff":
                # Textures and other media are JCA-wrapped too; GTR2 cannot
                # read the wrapped form, so decrypt them.
                try:
                    # RaceRoom media uses the `volvo` custom key (verified:
                    # DDS payloads decrypt to their DDS magic with it).
                    data = media_tool.decrypt_jca_bytes(data, key_name="volvo")
                    report["media_decrypted"] = report.get("media_decrypted", 0) + 1
                except Exception as exc:
                    report["errors"].append(
                        f"{rel}: jca decrypt failed: {type(exc).__name__}: {exc}"[:160])
            destination.write_bytes(data)
            report["copied"] += 1
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("location", help="RaceRoom location directory (read-only)")
    ap.add_argument("layout", help="layout directory holding the .trk")
    ap.add_argument("target", help="writable output directory")
    ap.add_argument("--limit", type=int, default=0,
                    help="max GMTs converted (0 = all)")
    ap.add_argument("--jobs", type=int, default=1,
                    help="parallel GMT workers (1 = serial, max 4)")
    ap.add_argument("--report", default=None, help="write the JSON report here")
    args = ap.parse_args(argv)
    try:
        report = build(args.location, args.layout, args.target, limit=args.limit,
                       jobs=args.jobs)
    except OSError as exc:
        print(f"raceroom_track_to_gtr2: {exc}", file=sys.stderr)
        return 2
    if args.report:
        Path(args.report).write_text(json.dumps(report, indent=2))
    print(f"gmt_converted={report['gmt_converted']} gmt_failed={report['gmt_failed']} "
          f"copied={report['copied']} configs={len(report['configs'])} "
          f"hats_omitted={len(report['source_hats_omitted'])} "
          f"errors={len(report['errors'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
