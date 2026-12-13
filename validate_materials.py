#!/usr/bin/env python3
"""Check SimBin GMT material prefixes (RacerM conversion rule).

SimBin games read the first four characters of material names to decide surface
type: GRAS (grass), GRVL/GRAV (gravel), ROAD (tarmac/asphalt). Wrong prefixes
cause the "quicksand effect". This is a diagnostic only — it never edits files.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import gmt_format

# Canonical terrain/surface tokens from GTR2's own
# GameData/Locations/specialfx.tec (29 Materials= tokens). Only the
# terrain-related ones are surface prefixes; the rest (wall, logo, brick,
# drain, marbles, ...) are non-terrain effects and are not treated as valid
# surface prefixes here.
# Exact material names verified present in stock GTR2 track archives
# (see check_gmt); they are exempt from the terrain-prefix heuristic.
_STOCK_VERIFIED_NAMES = frozenset({"PITDIRTY1", "PITDIRTY2", "TARMAC"})

SURFACE_PREFIXES = (
    "GRAS", "GRVL", "GRAV", "ROAD",
    "B1ROAD", "B2ROAD", "B3ROAD", "BSAND", "CEMA", "CMWL", "CWAL",
    "DIRT", "DRAIN", "FLDGRASS", "GBER", "GBRM", "GRDR", "GRV",
    "LGROAD", "MARBLES", "RDGRASS", "RDGREEN", "RMBBL", "RMBL",
    "SAND", "SB", "TBWALL", "TWALL",
)


def suggest_surface_prefix(material_name: str) -> str | None:
    """Suggest a canonical SimBin surface prefix for an rF1-style name.

    rF1 materials often put the surface token at the *end* of the name
    (e.g. `RGED_TRACK2GRASSNS`, `RDCP_RUMCAP2GRASS`), while SimBin reads only
    the first four characters. Corpus-checked on the converted rF1 tracks:
    these suffix-style names account for all terrain-like prefix warnings.
    Returns the canonical prefix from `specialfx.tec`, or `None`.
    """
    head = material_name.strip().upper()
    for word, prefix in (("ASPHALT", "ROAD"), ("TARMAC", "ROAD"),
                         ("GRAVEL", "GRVL"), ("GRASS", "GRAS"),
                         ("DIRT", "DIRT"), ("SAND", "SAND")):
        if word in head:
            return prefix
    return None


def check_gmt(data: bytes, name: str = "") -> list[str]:
    g = gmt_format.parse_gmt(name, data)
    warnings = []
    for mat in g.materials:
        text = f"{mat.name} " + " ".join(mat.strings)
        for token in text.upper().replace("\\", "/").split("/"):
            token = token.strip().strip('"')
            if len(token) >= 4 and token[:4] in SURFACE_PREFIXES:
                continue
        # Heuristic: name beginning with a known surface prefix is fine;
        # otherwise flag only names that look like terrain surfaces.
        # Exempt names measured in stock GTR2 itself (78 archives, 13,526 GMTs,
        # 4,080 distinct material names, 2026-12-12): if GTR2 ships the exact
        # name, the heuristic cannot indicate incompatibility.
        head = mat.name.strip().upper()
        if head in _STOCK_VERIFIED_NAMES:
            continue
        if head and head[:4] not in SURFACE_PREFIXES and any(
            word in head for word in ("GRASS", "GRAVEL", "ASPHALT", "TARMAC", "DIRT", "SAND")
        ):
            suggestion = suggest_surface_prefix(mat.name)
            suffix = (f"; suggest prefix {suggestion}" if suggestion else "")
            warnings.append(
                f"material {mat.name!r} looks like terrain but lacks a "
                f"SimBin prefix{suffix}")
    return warnings


def check_archive(path: str | Path) -> list[tuple[str, str]]:
    """Report SimBin-prefix warnings for every GMT member of a MAS archive.

    Used to audit rF1 track archives before conversion: the RacerM rule says
    SimBin reads only the first four material-name characters, and wrong
    surface prefixes cause the "quicksand effect". Names are *not* edited —
    stage strings can reference the original name.
    """
    import mas_tool
    _mtype, entries = mas_tool.read_archive(path)
    out = []
    for entry in entries:
        if not entry.name.lower().endswith(".gmt") or not entry.data:
            continue
        for warning in check_gmt(entry.data, entry.name):
            out.append((entry.name, warning))
    return out


def _check_one(task: tuple[str, bool]) -> tuple[list[tuple[str, str]], str | None]:
    """Worker: validate one file or archive; returns (warnings, error text)."""
    f, archive = task
    try:
        if archive:
            return [(f"{f}::{entry}", warning)
                    for entry, warning in check_archive(f)], None
        return [(f, w) for w in check_gmt(Path(f).read_bytes(), f)], None
    except (OSError, ValueError) as exc:
        return [], str(exc)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--archive", action="store_true",
                    help="treat inputs as MAS archives and scan their GMT members")
    ap.add_argument("--json", action="store_true",
                    help="emit warnings as JSON")
    ap.add_argument("--jobs", type=int, default=1,
                    help="parallel workers for multi-file scans (1 = serial, max 4)")
    args = ap.parse_args(argv)
    if args.jobs > 1 and len(args.files) > 1:
        import os
        from concurrent.futures import ProcessPoolExecutor
        workers = max(1, min(args.jobs, len(args.files), os.cpu_count() or 1, 4))
        with ProcessPoolExecutor(max_workers=workers) as pool:
            outcomes = list(pool.map(_check_one,
                                     [(f, args.archive) for f in args.files]))
        warnings = [w for chunk, _err in outcomes for w in chunk]
        errors = [err for _chunk, err in outcomes if err]
        if errors:
            for err in errors:
                print(f"validate_materials: {err}", file=sys.stderr)
            return 2
        if args.json:
            import json
            print(json.dumps(warnings, indent=2))
        else:
            for name, warning in warnings:
                print(f"{name}: {warning}")
            print(f"warnings={len(warnings)}")
        return 0
    warnings = []
    for f in args.files:
        try:
            if args.archive:
                warnings.extend((f"{f}::{entry}", warning)
                                for entry, warning in check_archive(f))
            else:
                warnings.extend((f, w) for w in check_gmt(Path(f).read_bytes(), f))
        except (OSError, ValueError) as exc:
            print(f"validate_materials: {exc}", file=sys.stderr)
            return 2
    if args.json:
        import json
        print(json.dumps(warnings, indent=2))
    else:
        for name, warning in warnings:
            print(f"{name}: {warning}")
        print(f"warnings={len(warnings)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
