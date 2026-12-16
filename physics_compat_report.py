#!/usr/bin/env python3
"""Report source-vs-GTR2 physics config key and numeric-range compatibility.

Read-only analyzer over local vehicle corpora (loose configs plus decoded
vehicle configs embedded in GSC-family EXEs) compared with stock GTR2
`.hdc/.tyr/.dmg/.hed/.sp/.eng/.grb` ranges. It exposes shared key names and
numeric values outside target-corpus envelopes; it does not claim unit
equivalence or rescale values automatically.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from corpus_paths import CORPUS_ROOT  # noqa: E402

_KV_RE = re.compile(r"(?m)^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^\r\n]*)")
_NUM_RE = re.compile(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?")
_SOURCE_EXT_ROLES = {
    ".hdv": "hdc", ".tbc": "tyr", ".tyr": "tyr", ".pm": "sp",
    ".sp": "sp", ".dmg": "dmg", ".hed": "hed", ".eng": "eng", ".grb": "grb",
}
_TARGET_EXT_ROLES = {
    ".hdc": "hdc", ".tyr": "tyr", ".dmg": "dmg", ".hed": "hed",
    ".sp": "sp", ".eng": "eng", ".grb": "grb",
}


def _plain(data: bytes) -> bytes:
    """Decrypt JCA/gMb-wrapped physics configs before parsing values."""
    if data[:4] == b"\x0f\xb1\xff\xff":
        try:
            from media_tool import decrypt_jca_text
            return decrypt_jca_text(data)
        except Exception:
            return data
    if data.startswith(b"//[[gM") and data[6:7] != b"a":
        try:
            import isi_gm_crypt as gm
            name = gm.detect_keynum(data)
            if name is not None:
                dec = gm.decrypt_gm_file(data, gm.GM_KEYNUMS[name])
                if dec is not None and gm.printability(dec) > 0.9:
                    return dec
        except Exception:
            pass
    return data


def classify_source(rel: Path, data: bytes) -> str | None:
    """Classify a source physics/config file into a target category."""
    suffix = rel.suffix.lower()
    if suffix in _SOURCE_EXT_ROLES:
        return _SOURCE_EXT_ROLES[suffix]
    if suffix != ".ini":
        return None
    text = data.decode("latin-1", errors="replace").lower()
    if "rpmtorque" in text:
        return "eng"
    if "[gear_ratios]" in text and "[final_drive]" in text:
        return "grb"
    if "[physical]" in text or "[vertex]" in text:
        return "dmg"
    if "headmass" in text:
        return "hed"
    return None


def _parse_values(data: bytes) -> dict[str, list[str]]:
    text = _plain(data).decode("latin-1", errors="replace")
    out: dict[str, list[str]] = defaultdict(list)
    for m in _KV_RE.finditer(text):
        value = m.group(2).split("//", 1)[0].strip().strip('"')
        out[m.group(1).lower()].append(value)
    return out


def _numeric_values(values: list[str]) -> list[float]:
    result = []
    for raw in values:
        text = raw.strip()
        if not text:
            continue
        # Scalar or tuple values made only of numbers, commas, parentheses.
        if not re.fullmatch(r"[\d\s.,+\-eE()]+", text):
            continue
        nums = _NUM_RE.findall(text)
        try:
            result.extend(float(n) for n in nums)
        except ValueError:
            pass
    return result


def _stats(files: list[tuple[str, bytes]]) -> dict[str, dict]:
    keys: dict[str, set[str]] = defaultdict(set)
    ranges: dict[str, dict[str, list[float]]] = defaultdict(dict)
    counts: Counter = Counter()
    for cat, data in files:
        counts[cat] += 1
        vals = _parse_values(data)
        for key, values in vals.items():
            keys[cat].add(key)
            nums = _numeric_values(values)
            if nums:
                import math
                cur = ranges[cat].setdefault(key, [min(nums), max(nums)])
                cur[0] = min(cur[0], min(nums))
                cur[1] = max(cur[1], max(nums))
    return {"counts": dict(counts), "keys": {k: sorted(v) for k, v in keys.items()},
            "ranges": {k: {kk: vv for kk, vv in v.items()}
                       for k, v in ranges.items()}}


def collect_target_files(root: Path | None = None) -> list[tuple[str, bytes]]:
    root = root or (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams")
    files = []
    if not root.is_dir():
        return files
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        cat = _TARGET_EXT_ROLES.get(p.suffix.lower())
        if cat:
            files.append((cat, p.read_bytes()))
    return files


def collect_source_files(roots: list[Path]) -> tuple[list[tuple[str, bytes]], dict]:
    files: list[tuple[str, bytes]] = []
    origins = Counter()
    for root in roots:
        if not root.is_dir():
            continue
        for p in sorted(root.rglob("*")):
            if not p.is_file():
                continue
            suffix = p.suffix.lower()
            if suffix not in _SOURCE_EXT_ROLES and suffix != ".ini":
                continue
            try:
                data = _plain(p.read_bytes())
            except OSError:
                continue
            cat = classify_source(p, data)
            if cat:
                files.append((cat, data))
                origins[f"loose:{suffix}"] += 1
        # Decode embedded vehicle configs from a game EXE if present.
        try:
            from source_vfs import find_embedded_exe, load_embedded_vehicle_resources
            exe = find_embedded_exe(root)
            if exe is not None:
                embedded = load_embedded_vehicle_resources(exe)
                for _virt, (display, data) in embedded.resources.items():
                    cat = classify_source(Path(display), data)
                    if cat:
                        files.append((cat, data))
                        origins[f"embedded:{display.rsplit('.', 1)[-1].lower()}"] += 1
        except Exception:
            pass
    return files, dict(origins)


def compare_stats(source: dict, target: dict) -> dict:
    report = {}
    for cat in sorted(set(source["keys"]) | set(target["keys"])):
        skeys = set(source["keys"].get(cat, []))
        tkeys = set(target["keys"].get(cat, []))
        shared = sorted(skeys & tkeys)
        out_of_range = []
        sranges = source["ranges"].get(cat, {})
        tranges = target["ranges"].get(cat, {})
        for key in shared:
            if key not in sranges or key not in tranges:
                continue
            smin, smax = sranges[key]
            tmin, tmax = tranges[key]
            if smin < tmin - 1e-9 or smax > tmax + 1e-9:
                out_of_range.append({
                    "key": key, "source_range": [smin, smax],
                    "target_range": [tmin, tmax]})
        report[cat] = {
            "source_files": source["counts"].get(cat, 0),
            "target_files": target["counts"].get(cat, 0),
            "source_keys": len(skeys),
            "target_keys": len(tkeys),
            "shared_keys": len(shared),
            "source_only_keys": sorted(skeys - tkeys)[:30],
            "target_only_count": len(tkeys - skeys),
            "numeric_out_of_target_range": out_of_range[:30],
            "numeric_out_of_target_range_count": len(out_of_range),
            "compatibility_status": (
                "shared key names only; direct copy requires unit/range review"
                if out_of_range else
                "shared key names; no out-of-range scalar values observed"),
        }
    return report


def format_markdown(report: dict) -> str:
    """Render a compact Markdown compatibility summary table."""
    lines = [
        "# Physics compatibility summary (source vs stock GTR2)",
        "",
        "Generated from local corpus envelopes; values require unit/range",
        "review before rescaling (no silent equivalence is assumed).",
        "",
        "| Category | Source files | Target files | Shared/Source keys | "
        "Out-of-range keys | Status |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for cat, row in sorted(report.get("categories", {}).items()):
        lines.append(
            f"| {cat} | {row.get('source_files', 0)} | "
            f"{row.get('target_files', 0)} | "
            f"{row.get('shared_keys', 0)}/{row.get('source_keys', 0)} | "
            f"{row.get('numeric_out_of_target_range_count', 0)} | "
            f"{row.get('compatibility_status', '')} |")
    lines.append("")
    lines.append("Out-of-envelope keys are reported as warnings, not as proven "
                 "unit conversions; see `physics_compat_report.py --json` for "
                 "per-key source/target ranges and source-only keys.")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--family", action="append", default=[],
                    help="named family from vehicle_batch.FAMILIES")
    ap.add_argument("--root", action="append", default=[],
                    help="explicit source vehicle root")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--markdown", action="store_true",
                    help="print a Markdown compatibility summary table")
    args = ap.parse_args(argv)
    from vehicle_batch import FAMILIES, family_root
    roots = [family_root(f) for f in args.family] if args.family else []
    roots += [Path(r) for r in args.root]
    if not roots:
        roots = [family_root(f) for f in sorted(FAMILIES)]
    source_files, origins = collect_source_files(roots)
    target_files = collect_target_files()
    source_stats = _stats(source_files)
    target_stats = _stats(target_files)
    report = {
        "source_roots": [str(r) for r in roots],
        "source_origins": origins,
        "source_counts": source_stats["counts"],
        "target_counts": target_stats["counts"],
        "categories": compare_stats(source_stats, target_stats),
    }
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    elif args.markdown:
        print(format_markdown(report), end="")
    else:
        print(f"source files: {sum(source_stats['counts'].values())} "
              f"target files: {sum(target_stats['counts'].values())}")
        for cat, row in report["categories"].items():
            print(f"{cat:4s} src={row['source_files']:5d} tgt={row['target_files']:3d} "
                  f"keys={row['shared_keys']}/{row['source_keys']} "
                  f"out_of_range={row['numeric_out_of_target_range_count']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
