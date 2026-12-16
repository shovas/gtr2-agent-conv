#!/usr/bin/env python3
"""Inventory vehicle audio/UI assets for source families or converted trees.

Reports loose audio config/media counts, UI assets and `.aud`/`.sfx` path-map
coverage (JCA-aware via `gtl_to_gtr2.aud_plain`) plus numeric/path validation
problems. Read-only; no game data is copied or modified.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gtl_to_gtr2 as gtl  # noqa: E402
import simbin_text_tool as stt  # noqa: E402
from media_tool import decrypt_jca_text  # noqa: E402

_JCA = b"\x0f\xb1\xff\xff"
_AUDIO_CONFIG_SUFFIXES = {".aud", ".sfx"}
_AUDIO_MEDIA_SUFFIXES = {".wav", ".mp3", ".ogg", ".flac", ".wma"}
_UI_SUFFIXES = {".uit", ".ico", ".bik", ".bmp", ".tga", ".dds", ".jpg", ".gif"}


def _plain(data: bytes, suffix: str) -> bytes:
    if suffix == ".aud":
        try:
            return gtl.aud_plain(data)
        except Exception:
            pass
    if data[:4] == _JCA:
        try:
            return decrypt_jca_text(data)
        except Exception:
            pass
    return data


def scan_tree(root: str | Path) -> dict:
    """Scan one vehicle source/converted root for audio/UI inventory."""
    root = Path(root)
    result = {
        "root": str(root),
        "exists": root.is_dir(),
        "files_total": 0,
        "extensions": {},
        "audio_configs": 0,
        "audio_media": 0,
        "ui_assets": 0,
        "uidata_files": 0,
        "sounds_dir_files": 0,
        "sound_archives": 0,
        "aud_maps": 0,
        "aud_path_refs": 0,
        "aud_local_refs": 0,
        "aud_external_refs": 0,
        "aud_validation_warnings": 0,
        "aud_validation_samples": [],
        "aud_source_range_warnings": 0,
        "aud_source_range_samples": [],
        "aud_parse_errors": [],
    }
    if not root.is_dir():
        return result
    all_names: set[str] = set()
    files = [p for p in root.rglob("*") if p.is_file()]
    result["files_total"] = len(files)
    ext_counts: Counter = Counter()
    for p in files:
        all_names.add(p.name.lower())
        ext = p.suffix.lower()
        if ext in _AUDIO_CONFIG_SUFFIXES or ext in _AUDIO_MEDIA_SUFFIXES \
                or ext in _UI_SUFFIXES or ext == ".uit" or ext == ".ico":
            ext_counts[ext] += 1
        parts_low = [part.lower() for part in p.relative_to(root).parts[:-1]]
        in_uidata = "uidata" in parts_low
        if in_uidata:
            result["uidata_files"] += 1
        if ext in (".uit", ".ico", ".bik") or (
                in_uidata and ext in _UI_SUFFIXES):
            result["ui_assets"] += 1
        if "sounds" in parts_low:
            result["sounds_dir_files"] += 1
            if ext == ".mas":
                result["sound_archives"] += 1
    result["extensions"] = dict(sorted(ext_counts.items()))
    result["audio_configs"] = sum(ext_counts.get(s, 0)
                                  for s in _AUDIO_CONFIG_SUFFIXES)
    result["audio_media"] = sum(ext_counts.get(s, 0)
                                for s in _AUDIO_MEDIA_SUFFIXES)
    for p in sorted(files):
        suffix = p.suffix.lower()
        if suffix not in _AUDIO_CONFIG_SUFFIXES:
            continue
        result["aud_maps"] += 1
        try:
            data = _plain(p.read_bytes(), suffix)
            info = stt.parse_aud(data)
        except Exception as exc:
            result["aud_parse_errors"].append(
                f"{p.relative_to(root).as_posix()}: {type(exc).__name__}: {exc}")
            continue
        problems = stt.validate_aud_map(info)
        if problems:
            source_problems = stt.validate_aud_map(
                info, bounds=stt.AUD_SOURCE_NUMERIC_BOUNDS)
            if not source_problems:
                result["aud_source_range_warnings"] += 1
                if len(result["aud_source_range_samples"]) < 10:
                    result["aud_source_range_samples"].append({
                        "file": p.relative_to(root).as_posix(),
                        "problems": problems[:5]})
            else:
                result["aud_validation_warnings"] += 1
                if len(result["aud_validation_samples"]) < 10:
                    result["aud_validation_samples"].append({
                        "file": p.relative_to(root).as_posix(),
                        "problems": source_problems[:5]})
        for key, values in info.values.items():
            for value in values:
                # parse_aud classifies only backslash values as path keys;
                # F1/NASCAR-era .sfx files use bare WAV filenames, so count
                # those media-like values as path refs too.
                clean = value.rsplit(",", 1)[-1].strip().strip('"')
                media_like = bool(re.search(
                    r"\.(?:wav|ogg|mp3|flac|wma)$", clean, re.I))
                if key not in info.path_keys and "\\" not in clean \
                        and "/" not in clean and not media_like:
                    continue
                result["aud_path_refs"] += 1
                # Values may be "time,path" or bare path; basename check is
                # informational (shared sound archives are often external).
                base = Path(clean.replace("\\", "/")).name.lower()
                if base in all_names:
                    result["aud_local_refs"] += 1
                else:
                    result["aud_external_refs"] += 1
    return result


_COMPARE_FIELDS = (
    "files_total", "audio_configs", "audio_media", "ui_assets",
    "uidata_files", "sounds_dir_files", "sound_archives", "aud_maps",
    "aud_path_refs", "aud_local_refs", "aud_external_refs",
    "aud_validation_warnings", "aud_source_range_warnings",
    "aud_parse_errors", "extensions",
)


def compare_trees(source_root: str | Path,
                  converted_root: str | Path) -> dict:
    """Compare source and converted audio/UI inventory counts/refs."""
    source = scan_tree(source_root)
    converted = scan_tree(converted_root)
    def _view(scan: dict) -> dict:
        return {key: (len(scan[key]) if key in
                      ("aud_parse_errors", "aud_validation_samples",
                       "aud_source_range_samples") else scan[key])
                for key in _COMPARE_FIELDS if key in scan}
    src_view, dst_view = _view(source), _view(converted)
    deltas = {}
    for key in ("audio_configs", "audio_media", "ui_assets", "uidata_files",
                "sounds_dir_files", "aud_maps", "aud_path_refs",
                "aud_local_refs", "aud_external_refs",
                "aud_validation_warnings", "aud_source_range_warnings"):
        deltas[key] = dst_view.get(key, 0) - src_view.get(key, 0)
    return {
        "source_root": str(source_root),
        "converted_root": str(converted_root),
        "source": src_view,
        "converted": dst_view,
        "delta_converted_minus_source": deltas,
        "notes": [
            "Counts are loose-tree scans; audio media in external/shared sound "
            "archives or game Sounds folders is not copied into car packages.",
            "Converted .aud/.sfx maps are replays of source path refs; "
            "external WAV refs are expected to remain external.",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", nargs="?", help="source/converted root directory")
    ap.add_argument("--family", action="append", default=[],
                    help="named corpus family from vehicle_batch.FAMILIES")
    ap.add_argument("--json", action="store_true", help="emit JSON")
    ap.add_argument("--converted-root", default=None,
                    help="optional converted tree to compare with root")
    args = ap.parse_args(argv)
    targets: list[tuple[str, Path]] = []
    if args.root:
        targets.append((Path(args.root).name, Path(args.root)))
    if args.family:
        from vehicle_batch import family_root
        for name in args.family:
            targets.append((name, family_root(name)))
    if not targets:
        ap.error("provide ROOT or --family")
    if args.converted_root and (len(targets) != 1 or args.root is None):
        ap.error("--converted-root requires exactly one positional ROOT")
    reports = [scan_tree(path) | {"family": name} for name, path in targets]
    if args.converted_root:
        reports[0]["comparison"] = compare_trees(
            targets[0][1], args.converted_root)
    if args.json:
        print(json.dumps(reports if len(reports) > 1 else reports[0],
                         indent=2, sort_keys=True))
    else:
        for rep in reports:
            print(f"{rep['family']:16s} files={rep['files_total']} "
                  f"aud_cfg={rep['audio_configs']} media={rep['audio_media']} "
                  f"ui={rep['ui_assets']} uidata={rep['uidata_files']} "
                  f"sounds_dir={rep['sounds_dir_files']} "
                  f"sound_mas={rep['sound_archives']} "
                  f"refs={rep['aud_path_refs']} "
                  f"local={rep['aud_local_refs']} "
                  f"external={rep['aud_external_refs']} "
                  f"warn={rep['aud_validation_warnings']} "
                  f"err={len(rep['aud_parse_errors'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
