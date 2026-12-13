#!/usr/bin/env python3
"""Assemble a GSC-family track layout into a GTR2-style track directory.

Covers Automobilista, Game Stock Car, Stock Car Extreme, Copa Petrobras,
Top Race 2009, Superleague F2009, TC 2000 and Lexus - all share the ISI
skip=4 GMT encoding. Automobilista ships mesh/texture MAS archives plus loose
AIW/GDB/CAM/CIN per layout and no SCN/TRK at all (corpus-wide: 2 SCN, 0 TRK);
other titles ship an SCN per layout (used when present). This tool bridges the
gap:

* every MAS archive of the location is converted into a GTR2 MAS (``.gtr``):
  GSC-family GMT members are decoded and rebuilt as GTR2-layout GMTs, other
  members (textures, ...) are carried over unchanged;
* loose ``.gdb/.cam/.cin`` of the layout are copied after JCA decryption, and
  the layout ``.AIW`` is rewritten to SimBin conventions;
* a ``.trk`` is produced from the layout's own SCN when it has one, else
  synthesized from a minimal SCN (SearchPath + MASFile list), via
  ``text_convert.scn_to_trk``.

This produces an offline-validated GTR2 directory tree, not in-game acceptance.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import gmt_format
import gmt_layout
import mas_tool
import media_tool
import simbin_text_tool as stt
import text_convert


def _config_bytes(path: Path) -> bytes:
    data = path.read_bytes()
    if data[:4] == b"\x0f\xb1\xff\xff":
        data = media_tool.decrypt_jca_text(data)
    return data


def convert_mas(source: Path, target: Path, limit: int = 0) -> dict:
    """Convert one AMS MAS archive into a GTR2 MAS archive."""
    _mtype, entries = mas_tool.read_archive(source)
    out_entries = []
    report = {"converted": 0, "copied": 0, "failed": 0}
    for entry in entries:
        if entry.data is None:
            continue
        if limit and report["converted"] >= limit:
            break
        if Path(entry.name).suffix.lower() == ".gmt":
            try:
                converted = gmt_layout.gsc_member_to_gtr2(entry.data)
                if converted is not None:
                    gmt_format.parse_gmt(entry.name, data=converted)
            except Exception:
                converted = None
            if converted is not None:
                entry = mas_tool.Entry(
                    name=entry.name, offset=0, size=len(converted), zsize=0,
                    type=entry.type, flags=entry.flags, data=converted)
                report["converted"] += 1
            else:
                report["failed"] += 1
                continue
        else:
            report["copied"] += 1
        out_entries.append(entry)
    mas_tool.write_archive(target, out_entries, mas_type=0)
    _mtype, written = mas_tool.read_archive(target)
    report["written"] = len(written)
    return report


def build(location: str | Path, layout: str | Path, target: str | Path,
          limit: int = 0) -> dict:
    """Assemble one AMS track layout into ``target`` (a GTR2 track directory)."""
    location = Path(location)
    layout = Path(layout)
    target = Path(target)
    target.mkdir(parents=True, exist_ok=True)
    report: dict = {"location": location.name, "layout": layout.name,
                    "mas": {}, "configs": [], "trk": None}
    gtr_names = []
    archives = sorted(p for p in location.rglob("*")
                      if p.is_file() and p.suffix.lower() == ".mas")
    for source in archives:
        destination = target / (source.stem + ".gtr")
        report["mas"][source.name] = convert_mas(source, destination, limit=limit)
        gtr_names.append(destination.name)

    for path in sorted(layout.iterdir()):
        suffix = path.suffix.lower()
        if suffix in (".gdb", ".cam", ".cin"):
            (target / path.name).write_bytes(_config_bytes(path))
            report["configs"].append(path.name)
        elif suffix == ".aiw":
            text = _config_bytes(path).decode("latin-1")
            (target / path.name).write_bytes(
                stt.aiw_for_simbin(text).encode("latin-1"))
            report["configs"].append(path.name)

    # Prefer the layout's own SCN when it ships one (TC 2000, Top Race,
    # Superleague, Lexus all do); Automobilista has essentially none.
    source_scn = next((p for p in sorted(layout.iterdir())
                       if p.suffix.lower() == ".scn"), None)
    if source_scn is not None:
        scn_text = _config_bytes(source_scn).decode("latin-1")
        report["scn_source"] = source_scn.name
    else:
        scn_lines = ["CUBEASF", "", "SearchPath=."]
        scn_lines += [f"MASFile={name}" for name in gtr_names]
        scn_lines += ["", "View=mainview", ""]
        scn_text = "\r\n".join(scn_lines)
        report["scn_source"] = "synthesized"
    trk = text_convert.scn_to_trk(scn_text, track_name=location.name)
    trk_path = target / f"{layout.name}.trk"
    trk_path.write_text(trk, encoding="latin-1")
    report["trk"] = trk_path.name
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("location", help="AMS location directory (read-only)")
    ap.add_argument("layout", help="layout directory with AIW/GDB/CAM")
    ap.add_argument("target", help="writable output directory")
    ap.add_argument("--limit", type=int, default=0,
                    help="max GMT members converted per archive (0 = all)")
    ap.add_argument("--report", default=None, help="write the JSON report here")
    args = ap.parse_args(argv)
    try:
        report = build(args.location, args.layout, args.target, limit=args.limit)
    except OSError as exc:
        print(f"gsc_track_to_gtr2: {exc}", file=sys.stderr)
        return 2
    if args.report:
        Path(args.report).write_text(json.dumps(report, indent=2))
    total = {k: sum(m[k] for m in report["mas"].values())
             for k in ("converted", "copied", "failed", "written")}
    print(f"archives={len(report['mas'])} converted={total['converted']} "
          f"copied={total['copied']} failed={total['failed']} "
          f"written={total['written']} configs={len(report['configs'])} "
          f"trk={report['trk']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
