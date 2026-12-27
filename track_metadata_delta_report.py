#!/usr/bin/env python3
"""Compare source vs converted track AIW/GDB/TRK/HAT metadata.

Separates intentional converter rule changes (rFactor-only AIW tags, SCN->TRK
schema transition) from unexplained key drops, compares same-layout stock GTR2
key coverage when available, and records HAT presence / stock-template
candidates. Read-only; JSON/CLI.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from corpus_paths import CORPUS_ROOT  # noqa: E402
import simbin_text_tool as stt  # noqa: E402
from media_tool import decrypt_jca_text  # noqa: E402

_KV = re.compile(r"(?m)^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=")
_KEY_WEIRD = re.compile(r"(?m)^\s*\(?\s*([A-Za-z_][A-Za-z0-9_]*)\s*=")
_STOCK_KEYS: dict[str, set[str]] | None = None
_GDB_RGB_PREFIXES = (
    "Sunrise", "Sunset", "Day", "Night", "RainDay", "RainNight",
    "RainSunrise", "RainSunset",
)
_GDB_RGB_CHANNELS = ("Ambient", "Directional", "Fog")
_GDB_KEY_RENAMES = {
    (prefix + channel + "rgb").lower():
    (prefix + channel + "colour").lower()
    for prefix in _GDB_RGB_PREFIXES
    for channel in _GDB_RGB_CHANNELS
}
_GDB_KEY_RENAMES["northdirection"] = "northdir"


def _text(path: Path) -> str:
    data = path.read_bytes()
    if data[:4] == b"\x0f\xb1\xff\xff":
        try:
            data = decrypt_jca_text(data)
        except Exception:
            pass
    return data.decode("latin-1", errors="replace")


def collect_keys(path: Path) -> set[str]:
    return {m.group(1).lower() for m in _KV.finditer(_text(path))}


def _files_with_suffix(root: Path, suffix: str) -> list[Path]:
    if not root.is_dir():
        return []
    return sorted(p for p in root.rglob("*")
                  if p.is_file() and p.suffix.lower() == suffix)


def _union_keys(paths: list[Path]) -> set[str]:
    out: set[str] = set()
    for p in paths:
        out |= collect_keys(p)
    return out


def stock_key_union() -> dict[str, set[str]]:
    global _STOCK_KEYS
    if _STOCK_KEYS is not None:
        return _STOCK_KEYS
    base = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
    out = {}
    for kind, suffix in (("aiw", ".aiw"), ("gdb", ".gdb"), ("trk", ".trk")):
        keys: set[str] = set()
        for loc in sorted(base.iterdir()) if base.is_dir() else []:
            if not loc.is_dir() or loc.name.lower() == "hat_dedicated":
                continue
            keys |= _union_keys(_files_with_suffix(loc, suffix))
        out[kind] = keys
    _STOCK_KEYS = out
    return out


def _norm_name(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", name.lower())


def find_stock_location(name: str) -> Path | None:
    base = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
    if not base.is_dir():
        return None
    want = _norm_name(name)
    for child in sorted(base.iterdir()):
        if child.is_dir() and child.name.lower() != "hat_dedicated" \
                and _norm_name(child.name) == want:
            return child
    return None


def hat_candidates(name: str) -> list[str]:
    hdir = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
            / "HAT_Dedicated")
    if not hdir.is_dir():
        return []
    want = _norm_name(name)
    if not want:
        return []
    hits = []
    for p in sorted(hdir.glob("*.hat")):
        stem = _norm_name(p.stem)
        if stem and (want in stem or stem in want):
            hits.append(p.name)
    return hits


def _compare_keys(source: Path | None, converted: Path | None,
                  stock: Path | None) -> dict:
    src = collect_keys(source) if source is not None else set()
    dst = collect_keys(converted) if converted is not None else set()
    stk = collect_keys(stock) if stock is not None else set()
    return {
        "source_file": source.name if source is not None else None,
        "converted_file": converted.name if converted is not None else None,
        "stock_same_layout_file": stock.name if stock is not None else None,
        "source_keys": len(src),
        "converted_keys": len(dst),
        "dropped": sorted(src - dst),
        "added": sorted(dst - src),
        "missing_vs_stock_same_layout": sorted(stk - dst) if stk else [],
        "extra_vs_stock_same_layout": sorted(dst - stk) if stk else [],
    }


def analyze_pair(family: str, name: str, source_dir: str | Path,
                 converted_dir: str | Path) -> dict:
    source = Path(source_dir)
    converted = Path(converted_dir)
    stock_loc = find_stock_location(name)
    # AIW: compare union keys, classify known rFactor-only dropped tags.
    src_aiw = _files_with_suffix(source, ".aiw")
    dst_aiw = _files_with_suffix(converted, ".aiw")
    stock_aiw = _files_with_suffix(stock_loc, ".aiw") if stock_loc else []
    src_a = _union_keys(src_aiw)
    dst_a = _union_keys(dst_aiw)
    stk_a = _union_keys(stock_aiw) if stock_aiw else set()
    aiw_dropped = sorted(src_a - dst_a)
    aiw_design = sorted(set(aiw_dropped) & set(stt.RFACTOR_ONLY_AIW_TAGS))
    aiw_unexplained = sorted(set(aiw_dropped) - set(stt.RFACTOR_ONLY_AIW_TAGS))
    aiw_report = {
        "source_files": [p.name for p in src_aiw],
        "converted_files": [p.name for p in dst_aiw],
        "source_keys": len(src_a), "converted_keys": len(dst_a),
        "dropped": aiw_dropped,
        "design_dropped_rfactor_only": aiw_design,
        "unexplained_dropped": aiw_unexplained,
        "added": sorted(dst_a - src_a),
        "stock_same_layout_keys": len(stk_a),
        "missing_vs_stock_same_layout": sorted(stk_a - dst_a) if stk_a else [],
    }
    # GDB: compare by basename pairing first, else union.
    src_gdb = _files_with_suffix(source, ".gdb")
    dst_gdb = _files_with_suffix(converted, ".gdb")
    stock_gdb = _files_with_suffix(stock_loc, ".gdb") if stock_loc else []
    src_g = _union_keys(src_gdb)
    dst_g = _union_keys(dst_gdb)
    stk_g = _union_keys(stock_gdb) if stock_gdb else set()
    gdb_renamed = {
        source_key: target_key
        for source_key, target_key in sorted(_GDB_KEY_RENAMES.items())
        if source_key in src_g - dst_g and target_key in dst_g
    }
    gdb_dropped = sorted(src_g - dst_g)
    gdb_unexplained = sorted(set(gdb_dropped) - set(gdb_renamed))
    gdb_report = {
        "source_files": [p.name for p in src_gdb],
        "converted_files": [p.name for p in dst_gdb],
        "source_keys": len(src_g), "converted_keys": len(dst_g),
        "dropped": gdb_dropped,
        "renamed_keys": gdb_renamed,
        "unexplained_dropped": gdb_unexplained,
        "added": sorted(dst_g - src_g),
        "stock_same_layout_keys": len(stk_g),
        "missing_vs_stock_same_layout": sorted(stk_g - dst_g) if stk_g else [],
    }
    # TRK: compare source TRK if present; otherwise compare SCN keys to TRK.
    src_trk = _files_with_suffix(source, ".trk")
    src_scn = _files_with_suffix(source, ".scn")
    dst_trk = _files_with_suffix(converted, ".trk")
    stock_trk = _files_with_suffix(stock_loc, ".trk") if stock_loc else []
    src_t = _union_keys(src_trk)
    dst_t = _union_keys(dst_trk)
    stk_t = _union_keys(stock_trk) if stock_trk else set()
    trk_report = {
        "source_trk_files": [p.name for p in src_trk],
        "source_scn_files": [p.name for p in src_scn],
        "converted_trk_files": [p.name for p in dst_trk],
        "source_keys": len(src_t), "converted_keys": len(dst_t),
        "dropped": sorted(src_t - dst_t),
        "unexplained_dropped": sorted(src_t - dst_t),
        "added": sorted(dst_t - src_t),
        "stock_same_layout_keys": len(stk_t),
        "missing_vs_stock_same_layout": sorted(stk_t - dst_t) if stk_t else [],
    }
    if not src_trk and src_scn:
        src_s = _union_keys(src_scn)
        # SCN -> TRK schema conversion: report source keys not represented in
        # the converted TRK key set (classification, not automatically a bug).
        trk_report["scn_schema_source_keys"] = len(src_s)
        trk_report["scn_schema_dropped_keys"] = sorted(src_s - dst_t)
        trk_report["scn_schema_note"] = (
            "SCN->TRK is a schema conversion; dropped keys require "
            "classification (MASFile/SearchPath rewritten, instance keys).")
    # HAT presence/candidates.
    src_hat = _files_with_suffix(source, ".hat")
    dst_hat = _files_with_suffix(converted, ".hat")
    hat_report = {
        "source_hat_files": [p.name for p in src_hat],
        "converted_hat_files": [p.name for p in dst_hat],
        "converted_has_hat": bool(dst_hat),
        "stock_hat_candidates": hat_candidates(name),
        "note": "converted .hat absence is normal; client generates HAT on first load",
    }
    unexplained = {
        "aiw": aiw_unexplained,
        "gdb": gdb_report["unexplained_dropped"],
        "trk": trk_report["unexplained_dropped"],
    }
    return {
        "family": family, "name": name,
        "source": str(source), "converted": str(converted),
        "same_layout_stock_location": str(stock_loc) if stock_loc else None,
        "aiw": aiw_report, "gdb": gdb_report, "trk": trk_report,
        "hat": hat_report, "unexplained_drops": unexplained,
        "status": "clean" if not any(unexplained.values()) else "review",
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--case", action="append", default=[],
                    help="FAMILY,NAME,SOURCE_DIR,CONVERTED_DIR")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    rows = []
    for raw in args.case:
        parts = [p.strip() for p in raw.split(",", 3)]
        if len(parts) != 4:
            ap.error(f"bad --case (need 4 comma fields): {raw}")
        family, name, src, dst = parts
        rows.append(analyze_pair(family, name, src, dst))
    report = {"cases": rows,
              "summary": {"cases": len(rows),
                          "clean": sum(1 for r in rows if r["status"] == "clean"),
                          "review": sum(1 for r in rows if r["status"] != "clean")}}
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        for r in rows:
            print(f"{r['family']} {r['name']}: {r['status']} "
                  f"unexplained={r['unexplained_drops']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
