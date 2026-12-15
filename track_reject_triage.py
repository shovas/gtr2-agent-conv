#!/usr/bin/env python3
"""Bounded read-only triage of failed track mesh members by failure class.

Scans loose/source MAS archives under GSC-family Locations trees, attempts the
same bounded member conversion used by ``track_to_gtr2`` on a deterministic
sample of mesh members per archive, and classifies failures by structural
reason (missing/unsupported signatures, malformed old/new layout, missing
submeshes, geometry quality gates, MTS/VRL decode gaps). Read-only: no output
archives are written. This quantifies reject classes; it does not change the
quality gates or claim recoveries.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from corpus_paths import CORPUS_ROOT  # noqa: E402
from vehicle_batch import _ci_path  # noqa: E402

MESH_SUFFIXES = frozenset({".gmt", ".mts", ".vrl"})
TRACK_FAMILIES = {
    "gsc": ("GameStockCar", "GameData/Locations"),
    "sce": ("StockCarExtreme", "GameData/Locations"),
    "ams": ("Automobilista", "GameData/Locations"),
    "copa": ("CopaPetrobrasdeMarcas", "Gamedata/Locations"),
    "toprace": ("SimuladorTopRace2009", "GameData/Locations"),
    "tc2000": ("TC2000", "GameData/Locations"),
    "superleague": ("SuperleagueFormula2009", "GameData/Locations"),
    "lexus": ("LexusIsfTrackTime", "GameData/Locations"),
    "rf1": ("RF1Vanilla", "GameData/Locations"),
}


def track_family_root(family: str) -> Path:
    title, sub = TRACK_FAMILIES[family]
    title_path = _ci_path(CORPUS_ROOT, title) or (CORPUS_ROOT / title)
    found = _ci_path(title_path, sub)
    return found if found is not None else title_path / sub


def classify_failure(name: str, data: bytes) -> str:
    """Return a concise structural failure class for a mesh member."""
    import gmt_layout
    import gmt_semantic
    import isi_crypt
    import mts_format
    import track_to_gtr2

    suffix = Path(name).suffix.lower()
    if suffix == ".mts":
        if b"CUBE_MTS" not in data:
            return "mts_no_cube_marker"
        try:
            scene = mts_format.parse_cube_scene(data)
        except Exception:
            scene = None
        if scene is None:
            return "mts_unparsed_scene"
        template = track_to_gtr2._gtr2_template()
        if template is None:
            return "mts_missing_template"
        try:
            converted = mts_format.to_gtr2_gmt(data, template)
        except Exception:
            return "mts_convert_exception"
        return "mts_no_geometry" if converted is None else "mts_output_unparsed"
    if suffix == ".vrl":
        vrl = None
        try:
            import simbin_text_tool as stt
            vrl = stt.read_vrl(data)
        except Exception:
            pass
        if not vrl:
            return "vrl_unparsed"
        if not vrl.get("vertex_count"):
            return "vrl_no_vertices"
        return "vrl_convert_failed"
    if gmt_layout.is_new(data):
        try:
            import gmt_format
            gmt_format.parse_gmt(name, data=data)
        except Exception:
            return "malformed_gtr2_layout"
        return "gtr2_layout_unexpected_failure"
    if gmt_layout.is_old(data):
        try:
            info = gmt_semantic.read_gmt(data)
        except Exception:
            return "malformed_old_layout"
        if not info.get("submeshes"):
            return "old_no_submeshes"
        return "old_convert_failed"
    # Unrecognized layout: distinguish non-ISI payload, unsupported signature,
    # decodable encrypted layout failure, and geometry quality-gate rejections.
    try:
        sign, _key = isi_crypt.crypt_info(data)
    except Exception:
        sign = None
    if sign not in isi_crypt.GAMES:
        if len(data) >= 0x1E4 and gmt_semantic.gsc_xor_magic_key(data) is not None:
            return "masked_old_unsupported_skip"
        return "unknown_signature"
    try:
        decrypted = isi_crypt.decrypt_bytes(data, 4)
    except Exception:
        return "isi_decrypt_failed"
    try:
        info = gmt_semantic.read_gmt(decrypted)
    except Exception:
        return "encrypted_malformed_gmt"
    if not info.get("submeshes"):
        return "encrypted_no_submeshes"
    try:
        quality = gmt_semantic.read_gsc_geometry(decrypted)
    except Exception:
        return "encrypted_geometry_exception"
    q = quality.get("quality") if quality else None
    if not q:
        return "encrypted_not_gsc_decodable"
    if not q.get("finite_positions"):
        return "quality_nonfinite_positions"
    if not q.get("plausible_positions"):
        return "quality_implausible_positions"
    if not q.get("face_count"):
        return "quality_zero_faces"
    return "encrypted_convert_failed"


def _even_sample(items: list, count: int) -> list:
    """Deterministically pick up to ``count`` items spread across a sorted list."""
    if count <= 0 or not items:
        return []
    if len(items) <= count:
        return list(items)
    if count == 1:
        return [items[0]]
    step = (len(items) - 1) / (count - 1)
    indices = sorted({int(round(i * step)) for i in range(count)})
    return [items[i] for i in indices]


def scan_root(root: str | Path, *, max_archives: int | None = None,
              sample_per_archive: int = 20) -> dict:
    """Sample mesh members from source archives under a Locations root."""
    import mas_tool
    import track_to_gtr2

    root = Path(root)
    all_archives = sorted(p for p in root.rglob("*")
                          if p.is_file() and p.suffix.lower() == ".mas")
    archives = (all_archives if max_archives is None
                else _even_sample(all_archives, max_archives))
    summary = {
        "root": str(root), "archives_total": len(all_archives),
        "archives_scanned": 0, "members_sampled": 0,
        "converted_ok": 0, "failed": 0,
        "failure_classes": Counter(), "samples": {},
        "archive_errors": [],
    }
    for archive in archives:
        try:
            _mtype, entries = mas_tool.read_archive(archive)
        except Exception as exc:
            summary["archive_errors"].append(
                {"archive": str(archive.relative_to(root)),
                 "error": f"{type(exc).__name__}: {exc}"})
            continue
        summary["archives_scanned"] += 1
        mesh = sorted(
            (e for e in entries
             if e.data is not None and e.name.lower().endswith(tuple(MESH_SUFFIXES))),
            key=lambda e: e.name.lower())
        for entry in _even_sample(mesh, sample_per_archive):
            summary["members_sampled"] += 1
            converted = None
            try:
                converted = track_to_gtr2._convert_member_bytes(entry.name, entry.data)
            except Exception:
                converted = None
            if converted is not None:
                summary["converted_ok"] += 1
                continue
            summary["failed"] += 1
            reason = classify_failure(entry.name, entry.data)
            summary["failure_classes"][reason] += 1
            bucket = summary["samples"].setdefault(reason, [])
            if len(bucket) < 5:
                bucket.append({
                    "archive": str(archive.relative_to(root)),
                    "member": entry.name, "bytes": len(entry.data),
                })
    summary["failure_classes"] = dict(sorted(summary["failure_classes"].items()))
    return summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--family", action="append", default=[],
                    choices=sorted(TRACK_FAMILIES))
    ap.add_argument("--root", action="append", default=[])
    ap.add_argument("--max-archives", type=int, default=10)
    ap.add_argument("--sample-per-archive", type=int, default=20)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    roots = [("", Path(r)) for r in args.root]
    roots += [(f, track_family_root(f)) for f in args.family]
    if not roots:
        roots = [(f, track_family_root(f)) for f in sorted(TRACK_FAMILIES)]
    reports = []
    for family, root in roots:
        if not root.is_dir():
            reports.append({"family": family, "root": str(root),
                            "error": "root is not a directory"})
            continue
        result = scan_root(root, max_archives=args.max_archives,
                           sample_per_archive=args.sample_per_archive)
        result["family"] = family
        reports.append(result)
    output = {
        "max_archives": args.max_archives,
        "sample_per_archive": args.sample_per_archive,
        "families": reports,
    }
    if args.json:
        print(json.dumps(output, indent=2, sort_keys=True))
    else:
        for r in reports:
            if "error" in r:
                print(f"{r.get('family') or r['root']}: {r['error']}")
                continue
            print(f"{r.get('family') or r['root']}: archives {r['archives_scanned']}"
                  f"/{r['archives_total']} sampled={r['members_sampled']} "
                  f"ok={r['converted_ok']} failed={r['failed']} "
                  f"classes={r['failure_classes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
