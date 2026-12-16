#!/usr/bin/env python3
"""Bounded per-corpus media extension gap inventory.

Scans loose files and MAS archive member names (header only, no extraction) for
selected source titles and classifies extensions into media categories and
conversion status notes. Read-only; no game data is copied into the repository.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from corpus_paths import CORPUS_ROOT  # noqa: E402
import mas_tool  # noqa: E402

TITLES = (
    "SportsCarGtUsa", "F12000", "F12001", "F12002", "F1C",
    "NT2003", "NT2004", "NascarSimRacing", "GTR1Vanilla", "GTLSteam",
    "Race07Complete", "Race07Vanilla", "BMWM3Challenge", "VolvoTheGame",
    "RaceRoomTheGame", "RaceRoomTheGame2", "RF1Vanilla", "GameStockCar",
    "StockCarExtreme", "CopaPetrobrasdeMarcas", "Automobilista",
    "LexusIsfTrackTime", "SuperleagueFormula2009", "SimuladorTopRace2009",
    "TC2000",
)

# category -> extensions
CATEGORY_EXTS = {
    "mesh": {".gmt", ".mts", ".vrl"},
    "texture": {".dds", ".tga", ".bmp", ".jpg", ".jpeg", ".png", ".gif"},
    "audio_config": {".aud", ".sfx"},
    "audio_media": {".wav", ".mp3", ".ogg", ".flac", ".wma"},
    "nascar_audio_pair": {".hdr", ".dat"},
    "video": {".bik", ".avi", ".mp4"},
    "animation": {".anm", ".lma", ".fxm", ".fxa"},
    "shader": {".psh", ".vsh", ".gfx", ".fx"},
    "shape_config": {".gen", ".cas", ".inccar", ".car", ".veh", ".hdv",
                     ".hdc", ".eng", ".grb", ".dmg", ".hed", ".sp", ".tyr",
                     ".tbc", ".pm", ".ini", ".svm", ".rcd", ".tdf", ".rcs"},
    "track_config": {".trk", ".scn", ".aiw", ".gdb", ".cam", ".cin"},
    "ui": {".uit", ".ico", ".set"},
    "archive": {".mas", ".gtr", ".gtl", ".bmw", ".gfc"},
}
EXT_CATEGORY = {ext: cat for cat, exts in CATEGORY_EXTS.items() for ext in exts}

STATUS_NOTES = {
    "mesh": "supported/convertible: GMT passthrough; old-layout/VRL/MTS/GSC/GTR1 decoded by converters (known malformed exceptions remain).",
    "texture": "supported passthrough/normalization where source codec is standard DDS/TGA/BMP/JPG/PNG; exotic/unknown texture blobs are not decoded.",
    "audio_config": "supported maps: JCA-aware .aud parsing/path rewrites and RF1 .sfx->.aud via convert_sfx_to_aud.",
    "audio_media": "external/shared WAV/MP3 references are not copied blindly; loose WAV copy/decryption only where a converter wires it; codec support varies.",
    "nascar_audio_pair": "partial/decoded: .hdr/.dat Miles MP3 pairs validate/extract via media_tool.hdr_dat_mp3()/validate_hdr_dat_pair() and decode with mp3_decode() (CLI hdr-dat-decode); no automatic sound-bank packaging into car/track packages is wired yet.",
    "video": "partial/tooling-only: media_tool.py decodes Bink (.bik) via ffmpeg and encodes Bink-1 via external libbink (TGQ decode via ffmpeg), but no video asset is wired into car/track packaging (GTR2 video/UI integration unproven).",
    "animation": "partial/decoded: ANM/FXM/FXA/LMA formats have parsers/round-trip tests; `.ani` blocks adapt in GTL/RF1 trees, but `.anm` assets are not packaged into GTR2 car/track animation tables.",
    "shader": "partial: JCA shader sources decrypt/parse as reference; GTR2 stage-name/shader remapping is conservative (no unsafe renames).",
    "shape_config": "supported text/config conversion where applicable (.veh/.hdv/.ini/.pm/.tbc/.tga etc); binary encrypted variants / unsupported families remain classified.",
    "track_config": "supported track config conversion/synthesis via track converters and text tools, with source-side deltas reported.",
    "ui": "partial: UI assets are inventoried; many formats/templates remain unpackaged or unsupported.",
    "archive": "supported archive readers for observed MAS/GTR/GTL/BMW variants; source archives are read-only.",
}


def _even_sample(items: list, count: int | None) -> list:
    if count is None or count <= 0 or len(items) <= count:
        return list(items)
    if count == 1:
        return [items[0]]
    step = (len(items) - 1) / (count - 1)
    return [items[i] for i in sorted({int(round(j * step))
                                      for j in range(count)})]


def scan_title(root: str | Path, *, max_archives: int | None = None) -> dict:
    """Count loose files and sampled archive member extensions for one title."""
    root = Path(root)
    result = {
        "root": str(root), "exists": root.is_dir(),
        "loose_files": 0, "loose_extensions": {},
        "archives_total": 0, "archives_scanned": 0,
        "archive_members": 0, "archive_extensions": {},
        "categories": {}, "total_extensions": {}, "archive_errors": [],
        "status_notes": STATUS_NOTES,
    }
    if not root.is_dir():
        return result
    loose: Counter = Counter()
    all_files = [p for p in root.rglob("*") if p.is_file()]
    result["loose_files"] = len(all_files)
    for p in all_files:
        loose[p.suffix.lower() or "<none>"] += 1
    result["loose_extensions"] = dict(sorted(loose.items()))
    archives = sorted(p for p in all_files if p.suffix.lower() == ".mas")
    result["archives_total"] = len(archives)
    selected = _even_sample(archives, max_archives)
    members: Counter = Counter()
    for archive in selected:
        result["archives_scanned"] += 1
        try:
            _mt, entries = mas_tool.read_archive(archive, read_data=False)
        except Exception as exc:
            result["archive_errors"].append({
                "archive": str(archive.relative_to(root)),
                "error": f"{type(exc).__name__}: {exc}"})
            continue
        for entry in entries:
            ext = Path(entry.name.replace("\\", "/")).suffix.lower() or "<none>"
            members[ext] += 1
            result["archive_members"] += 1
    result["archive_extensions"] = dict(sorted(members.items()))
    total = loose + members
    result["total_extensions"] = dict(sorted(total.items()))
    cats: Counter = Counter()
    for ext, count in total.items():
        cats[EXT_CATEGORY.get(ext, "other")] += count
    result["categories"] = dict(sorted(cats.items()))
    return result


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--title", action="append", default=[],
                    help="corpus folder title (repeatable; default all curated)")
    ap.add_argument("--root", action="append", default=[],
                    help="explicit root directory (repeatable)")
    ap.add_argument("--max-archives", type=int, default=5,
                    help="evenly sampled archives per title (0 = all)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    targets: list[tuple[str, Path]] = []
    for title in args.title:
        targets.append((title, CORPUS_ROOT / title))
    for raw in args.root:
        p = Path(raw)
        targets.append((p.name, p))
    if not targets:
        targets = [(t, CORPUS_ROOT / t) for t in TITLES]
    max_archives = args.max_archives if args.max_archives > 0 else None
    rows = []
    for title, root in targets:
        row = scan_title(root, max_archives=max_archives)
        row["title"] = title
        rows.append(row)
    report = {"max_archives": max_archives, "titles": rows,
              "status_notes": STATUS_NOTES}
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        for row in rows:
            if not row["exists"]:
                print(f"{row['title']}: missing")
                continue
            print(f"{row['title']}: loose={row['loose_files']} "
                  f"archives={row['archives_scanned']}/{row['archives_total']} "
                  f"members={row['archive_members']} "
                  f"cats={row['categories']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
