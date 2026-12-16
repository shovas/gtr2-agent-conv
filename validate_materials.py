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


def _material_warnings(g) -> list[str]:
    warnings = []
    for mat in g.materials:
        # Heuristic: name beginning with a known surface prefix is fine;
        # otherwise flag only names that look like terrain surfaces.
        # Exempt names measured in stock GTR2 itself (78 archives, 13,526 GMTs,
        # 4,080 distinct material names, 2026-12-12): if GTR2 ships the exact
        # name, the heuristic cannot indicate incompatibility.
        head = mat.name.strip().upper()
        if head in _STOCK_VERIFIED_NAMES:
            continue
        if head and not any(head.startswith(prefix) for prefix in SURFACE_PREFIXES) and any(
            word in head for word in ("GRASS", "GRAVEL", "ASPHALT", "TARMAC", "DIRT", "SAND")
        ):
            suggestion = suggest_surface_prefix(mat.name)
            suffix = (f"; suggest prefix {suggestion}" if suggestion else "")
            warnings.append(
                f"material {mat.name!r} looks like terrain but lacks a "
                f"SimBin prefix{suffix}")
    return warnings


def check_gmt(data: bytes, name: str = "") -> list[str]:
    return _material_warnings(gmt_format.parse_gmt(name, data))


def inspect_gmt_materials(data: bytes, name: str = "") -> dict:
    """Parse one GMT and return material inventory/warnings for diagnostics."""
    g = gmt_format.parse_gmt(name, data)
    names = [mat.name for mat in g.materials]
    indices = [mesh.record.material_index for mesh in g.meshes]
    return {
        "materials": names,
        "material_count": len(names),
        "meshes": len(g.meshes),
        "warnings": _material_warnings(g),
        "empty_material_names": sum(1 for item in names if not item),
        "invalid_material_indices": sum(1 for idx in indices if idx >= len(names)),
    }


def _scan_archive_materials(path: Path) -> dict:
    import collections
    import mas_tool

    result = {
        "archive": str(path), "gmt_scanned": 0, "parse_errors": 0,
        "parse_error_samples": [], "material_warnings": 0,
        "material_warning_names": collections.Counter(),
        "material_warning_samples": [], "material_names": collections.Counter(),
        "empty_material_names": 0, "invalid_material_indices": 0,
        "meshes": 0,
    }
    try:
        _mtype, entries = mas_tool.read_archive(path)
    except Exception as exc:
        result["parse_errors"] = 1
        result["parse_error_samples"].append(f"archive: {type(exc).__name__}: {exc}")
        return result
    for entry in entries:
        if not entry.name.lower().endswith(".gmt") or not entry.data:
            continue
        result["gmt_scanned"] += 1
        try:
            info = inspect_gmt_materials(entry.data, entry.name)
        except Exception as exc:
            result["parse_errors"] += 1
            if len(result["parse_error_samples"]) < 10:
                result["parse_error_samples"].append(
                    f"{entry.name}: {type(exc).__name__}: {exc}")
            continue
        result["meshes"] += info["meshes"]
        result["empty_material_names"] += info["empty_material_names"]
        result["invalid_material_indices"] += info["invalid_material_indices"]
        for mat_name in info["materials"]:
            if mat_name:
                result["material_names"][mat_name] += 1
        for warning in info["warnings"]:
            result["material_warnings"] += 1
            if len(result["material_warning_samples"]) < 10:
                result["material_warning_samples"].append(
                    f"{entry.name}: {warning}")
            # Extract the quoted material name for stable aggregation.
            start = warning.find("'")
            end = warning.find("'", start + 1) if start >= 0 else -1
            key = warning[start + 1:end] if start >= 0 and end > start else warning
            result["material_warning_names"][key] += 1
    return result


def scan_material_tree(root: str | Path, *, jobs: int = 1) -> dict:
    """Scan every archive member GMT under *root* for material diagnostics.

    Recurses through package directories, grouping summaries by the archive's
    parent directory relative to *root* (one row per package). Reports material
    warning names/counts, parse errors, empty names, invalid material indices,
    and the material-name inventory without modifying files.
    """
    root = Path(root)
    if root.is_file():
        archives = [root]
    else:
        archives = sorted(
            p for p in root.rglob("*")
            if p.is_file() and p.suffix.lower() in (".gtr", ".gtl", ".mas"))
    tasks = list(archives)
    if jobs > 1 and len(tasks) > 1:
        import os
        from concurrent.futures import ProcessPoolExecutor
        workers = max(1, min(jobs, len(tasks), os.cpu_count() or 1, 4))
        with ProcessPoolExecutor(max_workers=workers) as pool:
            rows = list(pool.map(_scan_archive_materials, tasks))
    else:
        rows = [_scan_archive_materials(path) for path in tasks]

    def empty_package() -> dict:
        return {
            "archives": 0, "gmt_scanned": 0, "parse_errors": 0,
            "parse_error_samples": [], "material_warnings": 0,
            "material_warning_names": {}, "material_warning_samples": [],
            "material_names": {}, "empty_material_names": 0,
            "invalid_material_indices": 0, "meshes": 0,
        }

    packages: dict[str, dict] = {}
    total = empty_package()
    total["material_names"] = {}
    total_warning_names: dict[str, int] = {}
    total_material_names: dict[str, int] = {}
    for row in rows:
        path = Path(row["archive"])
        rel = path.relative_to(root) if root.is_dir() else Path(path.name)
        package_key = (rel.parent.as_posix()
                       if rel.parent.as_posix() != "." else ".")
        pkg = packages.setdefault(package_key, {
            **empty_package(), "material_warning_names": {},
            "material_names": {}})
        pkg["archives"] += 1
        for key in ("gmt_scanned", "parse_errors", "material_warnings",
                    "empty_material_names", "invalid_material_indices", "meshes"):
            pkg[key] += row[key]
            total[key] += row[key]
        for key in ("parse_error_samples", "material_warning_samples"):
            if len(pkg[key]) < 10:
                pkg[key].extend(row[key][:10 - len(pkg[key])])
        for key, count in row["material_warning_names"].items():
            pkg["material_warning_names"][key] = pkg["material_warning_names"].get(key, 0) + count
            total_warning_names[key] = total_warning_names.get(key, 0) + count
        for key, count in row["material_names"].items():
            pkg["material_names"][key] = pkg["material_names"].get(key, 0) + count
            total_material_names[key] = total_material_names.get(key, 0) + count
    for pkg in packages.values():
        pkg["material_warning_names"] = dict(sorted(pkg["material_warning_names"].items()))
        pkg["material_names"] = dict(sorted(pkg["material_names"].items()))
    total["archives"] = len(rows)
    total["material_warning_names"] = dict(sorted(total_warning_names.items()))
    total["material_names"] = dict(sorted(total_material_names.items()))
    total["unique_material_names"] = len(total_material_names)
    return {
        "root": str(root), "archives": len(rows),
        "packages": dict(sorted(packages.items())), "total": total,
    }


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
    ap.add_argument("--scan-tree", metavar="DIR",
                    help="scan all MAS/GTR/GTL archives under DIR and emit a material diagnostics summary")
    ap.add_argument("--json", action="store_true",
                    help="emit warnings as JSON")
    ap.add_argument("--jobs", type=int, default=1,
                    help="parallel workers for multi-file scans (1 = serial, max 4)")
    args = ap.parse_args(argv)
    if args.scan_tree:
        try:
            summary = scan_material_tree(args.scan_tree, jobs=args.jobs)
        except OSError as exc:
            print(f"validate_materials: {exc}", file=sys.stderr)
            return 2
        if args.json:
            import json
            print(json.dumps(summary, indent=2, sort_keys=True))
        else:
            total = summary["total"]
            print(f"root={summary['root']} archives={summary['archives']} "
                  f"packages={len(summary['packages'])} gmt_scanned={total['gmt_scanned']} "
                  f"parse_errors={total['parse_errors']} "
                  f"material_warnings={total['material_warnings']} "
                  f"unique_material_names={total['unique_material_names']}")
            for key, count in total["material_warning_names"].items():
                print(f"warning_name={key!r} count={count}")
        return 0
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
