#!/usr/bin/env python3
"""Byte-preserving archive carryover for ISIMotor sources into GTR2.

Carries members that are already GTR2-compatible from source archives
(GTR1 ``.mas``, BMW ``.bmw``, Volvo/GSC ``.mas`` ...) into a validated GTR2
MAS archive without re-encoding them:

* GMT members are carried only when they are already GTR2-layout
  (``gmt_layout.is_new``); old-layout GMTs are counted as needing conversion
  and skipped.
* Non-GMT members (textures and other media) are carried as-is.
* Duplicate member names are de-duplicated (first occurrence wins).
* With ``--reference`` each carried member is compared against a same-named
  member in a GTR2 reference tree and classified identical/different.
* The written archive is re-read with ``mas_tool.read_archive`` and every
  carried member is byte-compared against the source payload.

Game data is never copied into the repository: the target archive is written
to an explicit output path.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import gmt_layout
import mas_tool
import gmt_format

ARCHIVE_SUFFIXES = (".mas", ".bmw", ".gtr", ".gtl", ".sp", ".gfx")


def iter_archives(source: Path):
    if source.is_file():
        yield source
        return
    for path in sorted(source.rglob("*")):
        if path.is_file() and path.suffix.lower() in ARCHIVE_SUFFIXES:
            yield path


def reference_index(root: Path | None) -> dict[str, bytes]:
    """Map lowercased member name -> bytes for every archive under ``root``."""
    index: dict[str, bytes] = {}
    if root is None or not root.is_dir():
        return index
    for archive in iter_archives(root):
        try:
            _mtype, entries = mas_tool.read_archive(archive)
        except Exception:
            continue
        for entry in entries:
            if entry.data is None:
                continue
            index.setdefault(entry.name.lower(), entry.data)
    return index


def carryover(source: Path, target: Path, reference: Path | None = None,
              limit: int = 0) -> dict:
    """Carry GTR2-compatible members from ``source`` into ``target``."""
    report = {"carried": 0, "needs_conversion": 0, "invalid": 0,
              "not_archive": 0,
              "duplicates": 0, "same_name_identical": 0,
              "same_name_different": 0, "other": 0, "archives": 0}
    reference_table: dict[str, dict] = {}
    ref = reference_index(reference)
    carried: list[mas_tool.Entry] = []
    seen: set[str] = set()
    for archive in iter_archives(source):
        try:
            _mtype, entries = mas_tool.read_archive(archive)
        except Exception:
            # ``.sp``/``.gfx`` can be plain configs, not archives: only count a
            # file as invalid when its signature claims to be a MAS.
            try:
                mas_tool._mas_type(mas_tool.read_signature(archive))
            except Exception:
                report["not_archive"] += 1
                continue
            report["invalid"] += 1
            continue
        report["archives"] += 1
        for entry in entries:
            if limit and report["carried"] + report["other"] >= limit:
                break
            data = entry.data
            if data is None:
                continue
            key = entry.name.lower()
            if key in seen:
                report["duplicates"] += 1
                continue
            seen.add(key)
            suffix = Path(entry.name).suffix.lower()
            if suffix == ".gmt":
                try:
                    gmt_format.parse_gmt(entry.name, data=data)
                except Exception:
                    report["invalid"] += 1
                    continue
                if not gmt_layout.is_new(data):
                    report["needs_conversion"] += 1
                    continue
            ref_data = ref.get(key)
            if ref_data is not None:
                identical = ref_data == data
                if identical:
                    report["same_name_identical"] += 1
                else:
                    report["same_name_different"] += 1
                reference_table[entry.name] = {
                    "result": "identical" if identical else "different",
                    "source_size": len(data),
                    "reference_size": len(ref_data)}
            carried.append(mas_tool.Entry(
                name=entry.name, offset=0, size=len(data), zsize=0,
                type=entry.type, flags=entry.flags, data=data))
            report["carried"] += 1

    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    mas_tool.write_archive(target, carried, mas_type=0)

    # Validate the written archive: re-read and byte-compare every member.
    _mtype, written = mas_tool.read_archive(target)
    written_by_name = {e.name: e.data for e in written}
    mismatches = [e.name for e in carried
                  if written_by_name.get(e.name) != e.data]
    report["validated"] = len(carried) - len(mismatches)
    report["mismatches"] = mismatches[:10]
    report["target"] = str(target)
    report["reference_table"] = reference_table
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", help="source archive or directory of archives")
    ap.add_argument("target", help="output GTR2 MAS archive (.gtr)")
    ap.add_argument("--reference", default=None,
                    help="optional GTR2 reference tree for same-name classification")
    ap.add_argument("--limit", type=int, default=0,
                    help="max members to carry (0 = all)")
    ap.add_argument("--report", default=None, help="write the JSON report here")
    args = ap.parse_args(argv)
    try:
        report = carryover(Path(args.source), Path(args.target),
                           Path(args.reference) if args.reference else None,
                           limit=args.limit)
    except OSError as exc:
        print(f"carryover_to_gtr2: {exc}", file=sys.stderr)
        return 2
    if args.report:
        Path(args.report).write_text(json.dumps(report, indent=2))
    print(" ".join(f"{k}={v}" for k, v in report.items()
                   if k not in ("mismatches", "reference_table")))
    return 0 if not report["mismatches"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
