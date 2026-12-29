#!/usr/bin/env python3
"""Semantic/dependency audit for converted GTR2 car packages.

Unlike ``race07_vehicle_to_gtr2.validate_output()`` (which checks archive/GMT
structure and required car keys), this auditor checks the full package closure:
- every `.car` reference resolves locally or is a known stock shared file;
- `.cas` MAS references and active `MeshFile=` entries resolve to local
  archive members (or are explicitly classified as external/shared);
- physics/config files parse and pass corpus validators (warnings are kept
  separate from parse errors);
- optional `--source` comparison checks that source torque curves, gear pools
  and mass values survive conversion (including embedded EXE overlays).

Usage:
    vehicle_package_report.py <package-or-root> [--source DIR] [--json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gmt_format  # noqa: E402
import gtl_to_gtr2 as gtl  # noqa: E402
import mas_tool  # noqa: E402
import simbin_text_tool as stt  # noqa: E402
import validate_materials  # noqa: E402
from media_tool import decrypt_jca_text  # noqa: E402

_JCA_MAGIC = b"\x0f\xb1\xff\xff"
_SHARED_CAR_FILES = frozenset({
    "headphysics.hed", "default.aud", "stex.gtr", "talent.gtr",
})
_SHARED_ARCHIVES = frozenset({"stex.gtr", "talent.gtr"})
_PHYSICS_SUFFIXES = (".eng", ".grb", ".hdc", ".tyr", ".dmg", ".hed", ".sp", ".aud")


def _plain(data: bytes) -> bytes:
    if data.startswith(b"//[[gM") and data[6:7] != b"a":
        import isi_gm_crypt
        name = isi_gm_crypt.detect_keynum(data)
        if name is not None:
            dec = isi_gm_crypt.decrypt_gm_file(
                data, isi_gm_crypt.GM_KEYNUMS[name])
            if dec is not None and isi_gm_crypt.printability(dec) > 0.9:
                return dec
    if data[:4] == _JCA_MAGIC:
        try:
            return decrypt_jca_text(data)
        except Exception:
            return data
    return data


def _clean_ref(raw: str) -> str:
    value = str(raw).split("//", 1)[0].strip()
    if len(value) >= 2 and value[0] == value[-1] == '"':
        value = value[1:-1].strip()
    return value.replace("\\", "/")


def _active_meshes(text: str) -> list[str]:
    refs: list[str] = []
    in_block = False
    for line in text.splitlines():
        stripped = line.strip()
        if in_block:
            if "*/" in stripped:
                in_block = False
            continue
        if stripped.startswith("//"):
            continue
        if stripped.startswith("/*"):
            if "*/" not in stripped:
                in_block = True
            continue
        refs.extend(re.findall(r"MeshFile\s*=\s*([^\s]+)", line, re.I))
    return refs


def _genstring_mesh_candidates(ref: str,
                               genstrings: set[str]) -> set[str]:
    """Expand numeric-position CAS tokens using car GenString values.

    CAS selectors such as ``<12>_CHASSIS.gmt`` select characters 1 and 2
    from the consuming car's ``GenString``. Values may be letters (e.g.
    ``CR0061`` -> ``CR``), not only digits. This helper returns candidate
    relative names; callers must still require an exact CAS-scoped member/file
    match for every distinct consuming-car selection.
    """
    tokens = re.findall(r"<([^<>]+)>", ref)
    if not tokens or not genstrings:
        return set()
    candidates: set[str] = set()
    for genstring in genstrings:
        def replace(match):
            token = match.group(1)
            if not token.isdigit():
                return match.group(0)
            indexes = [int(char) - 1 for char in token]
            if any(index < 0 or index >= len(genstring)
                   for index in indexes):
                return match.group(0)
            return "".join(genstring[index] for index in indexes)

        expanded = re.sub(r"<([^<>]+)>", replace, ref)
        if "<" in expanded or ">" in expanded:
            # A known consumer with a malformed or out-of-range selector
            # prevents proving the CAS ref resolved for the full car set.
            return set()
        candidates.add(expanded.replace("\\", "/").lower())
    return candidates


def _archive_members(path: Path, cache: dict[str, set[str]]) -> set[str]:
    key = str(path.resolve()).lower()
    if key in cache:
        return cache[key]
    names: set[str] = set()
    try:
        _mt, entries = mas_tool.read_archive(path, read_data=False)
        for entry in entries:
            raw = entry.name.replace("\\", "/").rsplit("/", 1)[-1].lower()
            if raw.endswith((".mts", ".vrl")):
                raw = Path(raw).stem + ".gmt"
            names.add(raw)
    except Exception:
        names = set()
    cache[key] = names
    return names


def _resolve_file(package: Path, base: Path, ref: str,
                  basename_index: dict[str, list[Path]]) -> Path | None:
    clean = _clean_ref(ref)
    if not clean:
        return None
    for root in (base, package):
        candidate = root / clean
        if candidate.is_file():
            return candidate
    # Walk upward from base to package for parent-relative references.
    cur = base
    while True:
        candidate = cur / clean
        if candidate.is_file():
            return candidate
        if cur == package or cur.parent == cur:
            break
        cur = cur.parent
    base_name = clean.rsplit("/", 1)[-1].lower()
    matches = basename_index.get(base_name, [])
    return matches[0] if len(matches) == 1 else None


def _package_relative_name(base: str, ref: str) -> str | None:
    """Normalize a referenced path without allowing it to leave a package."""
    normalized_ref = ref.replace("\\", "/")
    if (normalized_ref.startswith("/")
            or re.match(r"^[A-Za-z]:/", normalized_ref)):
        return None
    parts: list[str] = []
    for part in (base.replace("\\", "/") + "/" + normalized_ref).split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if not parts:
                return None
            parts.pop()
        else:
            parts.append(part.lower())
    return "/".join(parts)


def _physics_audit(package: Path) -> dict:
    result = {
        "files": {}, "parse_errors": [], "validation_warnings": [],
        "binary_hdc_files": [],
        "values": {"eng_curves": [], "grb_pools": [], "hdc_masses": []},
    }
    files: dict[str, list[Path]] = defaultdict(list)
    for p in sorted(package.rglob("*")):
        if p.is_file() and p.suffix.lower() in _PHYSICS_SUFFIXES:
            files[p.suffix.lower()].append(p)
    result["files"] = {k: len(v) for k, v in sorted(files.items())}
    for suffix, paths in sorted(files.items()):
        for path in paths:
            rel = path.relative_to(package).as_posix()
            try:
                data = _plain(path.read_bytes())
                problems: list[str] = []
                if suffix == ".eng":
                    info = stt.parse_eng(data)
                    problems = stt.validate_eng(info)
                    result["values"]["eng_curves"].append(
                        tuple((round(a, 6), round(b, 6), round(c, 6))
                              for a, b, c in info.torque_curve))
                elif suffix == ".grb":
                    info = stt.parse_grb(data)
                    problems = stt.validate_grb(info)
                    result["values"]["grb_pools"].append((
                        tuple(info.gear_ratios), info.final_ratio, info.bevel))
                elif suffix == ".hdc":
                    vals = gtl.gdb_key_values(data)
                    if vals.get("mass") is not None:
                        m = re.search(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?",
                                      vals["mass"])
                        if m:
                            result["values"]["hdc_masses"].append(float(m.group()))
                    if b"\x00" in data[:4096]:
                        # Binary HDC files carry binary keys, not GTR2 text
                        # keys; classify them without text-validator warnings.
                        result["binary_hdc_files"].append(rel)
                    else:
                        problems = gtl.validate_hdc(data)
                elif suffix == ".tyr":
                    problems = gtl.validate_tyr(data)
                elif suffix == ".dmg":
                    info = stt.parse_dmg(data)
                    problems = stt.validate_dmg(info)
                elif suffix == ".hed":
                    info = stt.parse_hed(data)
                    problems = stt.validate_hed(info)
                elif suffix == ".sp":
                    info = stt.parse_sp(data)
                    problems = stt.validate_sp(info)
                elif suffix == ".aud":
                    problems = gtl.validate_aud(data)
                if problems:
                    result["validation_warnings"].append(
                        {"file": rel, "problems": problems[:8]})
            except Exception as exc:
                result["parse_errors"].append(
                    f"{rel}: {type(exc).__name__}: {exc}")
    return result


def _source_compare(source: Path, physics: dict) -> dict:
    """Compare converted physics values against source configs (with overlays)."""
    from source_vfs import SourceVFS

    try:
        vfs = SourceVFS.from_source(source)
    except Exception as exc:
        return {"error": repr(exc)}
    src_eng: set[tuple] = set()
    src_grb: set[tuple] = set()
    src_masses: list[float] = []
    config_data: dict[Path, bytes] = {}
    for entry in vfs.files():
        suffix = entry.rel.suffix.lower()
        if suffix in (".veh", ".hdv", ".ini"):
            try:
                config_data[entry.rel] = _plain(entry.read())
            except Exception:
                pass
        if suffix not in (".ini", ".eng", ".grb", ".hdv"):
            continue
        try:
            data = _plain(entry.read())
        except Exception:
            continue
        if suffix in (".ini", ".eng"):
            try:
                info = stt.parse_eng(data)
                if info.torque_curve:
                    src_eng.add(tuple((round(a, 6), round(b, 6), round(c, 6))
                                      for a, b, c in info.torque_curve))
            except Exception:
                pass
        if suffix in (".ini", ".grb"):
            try:
                info = stt.parse_grb(data)
                if info.gear_ratios:
                    src_grb.add((tuple(info.gear_ratios),
                                 info.final_ratio, info.bevel))
            except Exception:
                pass
        if suffix in (".hdv", ".hdc"):
            vals = gtl.gdb_key_values(data)
            try:
                if vals.get("mass") is not None:
                    src_masses.append(float(vals["mass"].split("//")[0].strip()))
            except ValueError:
                pass
    # Per-vehicle upgrade HDV lines can legitimately change physics values
    # (e.g. Mass*=...) without changing the base source HDV file. Include the
    # resulting upgrade-modified masses as valid source values.
    if config_data:
        try:
            import race07_vehicle_to_gtr2 as r07
            upgrade_cache: dict[Path, dict] = {}
            for veh_rel, veh_data in sorted(config_data.items()):
                if veh_rel.suffix.lower() != ".veh":
                    continue
                veh_vals: dict[str, str] = {}
                for line in veh_data.decode("latin-1", errors="replace").splitlines():
                    body = line.split("//", 1)[0]
                    m = re.match(r"^\s*([A-Za-z_][\w]*)\s*=\s*(.*)$", body)
                    if m:
                        veh_vals[m.group(1).lower()] = m.group(2).strip()
                hdv_raw = veh_vals.get("hdvehicle")
                if not hdv_raw:
                    continue
                hdv_rel = r07._find_source_config_ref(
                    config_data, hdv_raw, veh_rel)
                if hdv_rel is None or hdv_rel.suffix.lower() != ".hdv":
                    continue
                lines = r07._veh_upgrade_hdv_lines(
                    veh_rel, veh_data, config_data, upgrade_cache)
                if not lines:
                    continue
                new_hdv, _detail = r07.apply_hdv_upgrade(
                    config_data[hdv_rel], lines, only_existing=True)
                if new_hdv == config_data[hdv_rel]:
                    continue
                vals = gtl.gdb_key_values(new_hdv)
                if vals.get("mass") is not None:
                    try:
                        src_masses.append(
                            float(vals["mass"].split("//")[0].strip()))
                    except ValueError:
                        pass
        except Exception:
            pass
    conv_eng = set(physics["values"].get("eng_curves") or [])
    conv_grb = set(physics["values"].get("grb_pools") or [])
    conv_masses = {round(v, 4) for v in (physics["values"].get("hdc_masses") or [])}
    src_mass_set = {round(v, 4) for v in src_masses}
    result = {
        "torque_curves_source": len(src_eng),
        "torque_curves_converted": len(conv_eng),
        "torque_curves_preserved": conv_eng <= src_eng if src_eng else None,
        "gear_pools_source": len(src_grb),
        "gear_pools_converted": len(conv_grb),
        "gear_pools_preserved": conv_grb <= src_grb if src_grb else None,
        "mass_source": len(src_mass_set),
        "mass_converted": len(conv_masses),
        "mass_preserved": conv_masses <= src_mass_set if src_mass_set else None,
        "differences": [],
    }
    if src_eng and not result["torque_curves_preserved"]:
        result["differences"].append("converted torque curve not present in source")
    if src_grb and not result["gear_pools_preserved"]:
        result["differences"].append("converted gear pool not present in source")
    if src_mass_set and not result["mass_preserved"]:
        result["differences"].append("converted mass not present in source")
    return result


def classify_issues(result: dict) -> dict[str, list[str]]:
    """Bucket package audit findings into remediation/taxonomy classes."""
    buckets: dict[str, list[str]] = defaultdict(list)
    for item in result.get("missing_car_keys", []):
        buckets["missing_car_keys"].append(str(item))
    for item in result.get("missing_car_refs", []):
        buckets["missing_car_refs"].append(str(item))
    for key in ("missing_mas", "stale_mas", "invalid_mas"):
        for item in result.get(key, []):
            buckets[f"archive_reference:{key}"].append(str(item))
    for entry in result.get("unresolved_meshes", []):
        ref = str(entry).split(": ", 1)[-1]
        if re.search(r"\.(?:mts|vrl)$", ref, re.I):
            buckets["unconverted_mesh_extension"].append(str(entry))
        elif "<" in ref:
            buckets["unresolved_style_or_gen_token"].append(str(entry))
        else:
            buckets["missing_mesh_member"].append(str(entry))
    for entry in result.get("external_meshes", []):
        buckets["external_shared_mesh"].append(str(entry))
    for entry in result.get("unreferenced_cas_meshes", []):
        buckets["unreferenced_cas_mesh"].append(str(entry))
    for item in result.get("gmt_parse_errors", []):
        buckets["gmt_parse_error"].append(str(item))
    if result.get("material_warnings"):
        buckets["material_warning"].append(str(result["material_warnings"]))
    physics = result.get("physics") or {}
    for item in physics.get("parse_errors", []):
        buckets["physics_parse_error"].append(str(item))
    for item in physics.get("validation_warnings", []):
        buckets["physics_validation_warning"].append(str(item))
    compare = result.get("source_compare") or {}
    for item in compare.get("differences", []):
        buckets["source_compare_difference"].append(str(item))
    return {key: sorted(values) for key, values in sorted(buckets.items())}


_AUDIT_LIST_FIELDS = (
    "missing_car_keys", "missing_car_refs", "missing_mas", "stale_mas",
    "invalid_mas", "external_mas", "unresolved_meshes", "external_meshes",
    "unreferenced_cas_meshes",
    "gmt_parse_errors", "unresolved_texture_names",
)
_AUDIT_PROBLEM_FIELDS = (
    "missing_car_keys", "missing_car_refs", "missing_mas", "stale_mas",
    "invalid_mas", "unresolved_meshes", "gmt_parse_errors",
    "physics_parse_errors", "source_compare_differences",
)


def audit_counts(audit: dict) -> dict:
    """Exact audit issue counts independent of compact-list truncation."""
    physics = audit.get("physics") or {}
    compare = audit.get("source_compare") or {}
    counts = {key: len(audit.get(key) or []) for key in _AUDIT_LIST_FIELDS}
    counts.update({
        "physics_parse_errors": len(physics.get("parse_errors") or []),
        "physics_validation_warnings": len(
            physics.get("validation_warnings") or []),
        "physics_binary_hdc_files": len(
            physics.get("binary_hdc_files") or []),
        "material_warnings": int(audit.get("material_warnings") or 0),
        "texture_refs_sampled": int(audit.get("texture_refs_sampled") or 0),
        "source_compare_differences": len(compare.get("differences") or []),
    })
    return counts


def audit_problem_count(audit: dict) -> int:
    """Number of blocking/unexplained problems in one audit result."""
    counts = audit_counts(audit)
    return sum(counts.get(key, 0) for key in _AUDIT_PROBLEM_FIELDS)


def compact_audit(audit: dict) -> dict:
    """Compact JSON-safe summary of one package audit result."""
    return {
        "problems": audit_problem_count(audit),
        "cars": audit.get("cars", 0),
        "cas_files": audit.get("cas_files", 0),
        "local_archives": audit.get("local_archives", 0),
        "archive_members": audit.get("archive_members", 0),
        "gmt_sampled": audit.get("gmt_sampled", 0),
        "counts": audit_counts(audit),
        "issue_taxonomy": dict(audit.get("issue_taxonomy") or {}),
        "issue_taxonomy_samples": dict(
            audit.get("issue_taxonomy_samples") or {}),
        "gmt_parse_errors": audit.get("gmt_parse_errors", [])[:10],
        "material_warnings": audit.get("material_warnings", 0),
        "texture_refs_sampled": audit.get("texture_refs_sampled", 0),
        "unresolved_texture_names": audit.get(
            "unresolved_texture_names", [])[:10],
        "missing_car_keys": audit.get("missing_car_keys", [])[:10],
        "missing_car_refs": audit.get("missing_car_refs", [])[:10],
        "missing_mas": audit.get("missing_mas", [])[:10],
        "stale_mas": audit.get("stale_mas", [])[:10],
        "invalid_mas": audit.get("invalid_mas", [])[:10],
        "external_mas": audit.get("external_mas", [])[:10],
        "unresolved_meshes": audit.get("unresolved_meshes", [])[:10],
        "external_meshes": audit.get("external_meshes", [])[:10],
        "unreferenced_cas_meshes": audit.get(
            "unreferenced_cas_meshes", [])[:10],
        "physics_parse_errors": audit.get("physics", {}).get("parse_errors", [])[:10],
        "physics_validation_warnings": len(
            audit.get("physics", {}).get("validation_warnings", [])),
        "source_compare": audit.get("source_compare"),
    }


def summarize_audits(results: list[dict]) -> dict:
    """Aggregate compact/full package audits across a batch result list."""
    totals = {key: 0 for key in (
        "cars", "cas_files", "local_archives", "archive_members",
        "gmt_sampled")}
    counts: Counter = Counter()
    taxonomy: Counter = Counter()
    packages = 0
    packages_with_problems = 0
    problems = 0
    compared = 0
    compare_errors = 0
    for result in results:
        audit = result.get("audit") or {}
        if not audit:
            continue
        packages += 1
        pkg_problems = int(audit.get("problems", 0) or 0)
        problems += pkg_problems
        if pkg_problems:
            packages_with_problems += 1
        for key in totals:
            totals[key] += int(audit.get(key, 0) or 0)
        pkg_counts = audit.get("counts")
        if not isinstance(pkg_counts, dict):
            pkg_counts = audit_counts(audit)
        for key, value in pkg_counts.items():
            counts[key] += int(value or 0)
        for key, value in (audit.get("issue_taxonomy") or {}).items():
            if isinstance(value, (int, float)):
                taxonomy[key] += int(value)
        compare = audit.get("source_compare")
        if isinstance(compare, dict):
            compared += 1
            if compare.get("error"):
                compare_errors += 1
    return {
        "packages": packages,
        "packages_with_problems": packages_with_problems,
        "problems": problems,
        **totals,
        "counts": dict(sorted(counts.items())),
        "source_compare": {
            "compared": compared,
            "errors": compare_errors,
            "differences": counts.get("source_compare_differences", 0),
        },
        "issue_taxonomy": dict(sorted(taxonomy.items())),
    }


def audit_vehicle_package(package: str | Path, *,
                          source: str | Path | None = None,
                          sample_gmt: int = 5,
                          content_roots: tuple[str | Path, ...] = ()) -> dict:
    """Audit one converted car tree; optionally resolve unique sibling refs."""
    package = Path(package)
    result = {
        "package": str(package), "cars": 0, "cas_files": 0,
        "local_archives": 0, "archive_members": 0,
        "missing_car_keys": [], "missing_car_refs": [],
        "resolved_external_car_refs": [],
        "missing_mas": [], "stale_mas": [], "invalid_mas": [],
        "external_mas": [], "unresolved_meshes": [], "external_meshes": [],
        "unreferenced_cas_meshes": [],
        "gmt_sampled": 0, "gmt_parse_errors": [], "material_warnings": 0,
        "texture_refs_sampled": 0, "unresolved_texture_names": [],
        "physics": {"files": {}, "parse_errors": [],
                    "validation_warnings": [], "binary_hdc_files": [],
                    "values": {}},
        "source_compare": None,
        "issue_taxonomy": {},
        "issue_taxonomy_samples": {},
    }
    if not package.is_dir():
        result["missing_car_refs"].append(f"not a directory: {package}")
        buckets = classify_issues(result)
        result["issue_taxonomy"] = {k: len(v) for k, v in buckets.items()}
        result["issue_taxonomy_samples"] = {k: v[:5] for k, v in buckets.items()}
        return result
    package_resolved = package.resolve()
    local_files = [p for p in package.rglob("*") if p.is_file()]
    local_package_file_names = {
        p.relative_to(package).as_posix().lower() for p in local_files
        if package_resolved in p.resolve().parents}
    basename_index: dict[str, list[Path]] = defaultdict(list)
    for p in local_files:
        basename_index[p.name.lower()].append(p)
    for raw_root in content_roots:
        root = Path(raw_root)
        if not root.is_dir():
            continue
        for p in root.rglob("*"):
            if p.is_file() and package_resolved not in p.resolve().parents:
                basename_index[p.name.lower()].append(p)
    local_gtrs = [p for p in local_files if p.suffix.lower() == ".gtr"]
    archive_member_cache: dict[str, set[str]] = {}
    all_archive_member_names: set[str] = set()
    for gtr in local_gtrs:
        all_archive_member_names |= _archive_members(gtr, archive_member_cache)
    all_file_names = {p.name.lower() for p in local_files}

    car_paths = [p for p in local_files if p.suffix.lower() == ".car"]
    cas_paths = [p for p in local_files if p.suffix.lower() == ".cas"]
    cas_genstrings: dict[str, set[str | None]] = defaultdict(set)
    result["cars"] = len(car_paths)
    result["cas_files"] = len(cas_paths)
    if not car_paths:
        result["missing_car_refs"].append("no .car files in package")

    for car in sorted(car_paths):
        rel = car.relative_to(package).as_posix()
        values = gtl.gdb_key_values(_plain(car.read_bytes()))
        genstring = _clean_ref(values.get("genstring", ""))
        graphics = values.get("graphics")
        if graphics:
            cas_path = _resolve_file(package, car.parent, graphics,
                                     basename_index)
            if cas_path is not None and cas_path.suffix.lower() == ".cas":
                cas_genstrings[str(cas_path.resolve())].add(genstring or None)
        missing_keys = [k for k in gtl.GTR2_CAR_ONLY_KEYS if k not in values]
        if missing_keys:
            result["missing_car_keys"].append({"file": rel, "keys": missing_keys})
        for key in ("hdvehicle", "graphics", "sounds", "headphysics"):
            raw = values.get(key)
            if not raw:
                continue
            ref = _clean_ref(raw)
            base = ref.rsplit("/", 1)[-1].lower()
            if base in _SHARED_CAR_FILES:
                continue
            found = _resolve_file(package, car.parent, ref, basename_index)
            if found is None:
                result["missing_car_refs"].append(
                    f"{rel}: {key}={ref}")
            elif package_resolved not in found.resolve().parents:
                result["resolved_external_car_refs"].append({
                    "file": rel, "key": key, "ref": ref,
                    "source": str(found),
                })

    local_archives_used: set[str] = set()
    cas_archives: dict[str, set[Path]] = {}
    for cas in sorted(cas_paths):
        rel = cas.relative_to(package).as_posix()
        text = _plain(cas.read_bytes()).decode("latin-1", errors="replace")
        refs = re.findall(r"(?im)^\s*MASFile\s*=\s*([^\r\n]+)", text)
        if not refs:
            result["missing_mas"].append(f"{rel}: no MASFile reference")
        local_for_cas: set[Path] = set()
        has_external = False
        for raw in refs:
            value = _clean_ref(raw)
            if not value:
                continue
            low = value.lower()
            if low.endswith((".mas", ".gtl", ".bmw")):
                result["stale_mas"].append(f"{rel}: {value}")
                continue
            if not low.endswith(".gtr"):
                result["invalid_mas"].append(f"{rel}: {value}")
                continue
            base = low.rsplit("/", 1)[-1]
            if base in _SHARED_ARCHIVES:
                found = _resolve_file(package, cas.parent, value,
                                      basename_index)
                if found is not None and found.suffix.lower() == ".gtr":
                    local_for_cas.add(found)
                    local_archives_used.add(str(found.resolve()))
                else:
                    has_external = True
                continue
            found = _resolve_file(package, cas.parent, value, basename_index)
            if found is not None and found.suffix.lower() == ".gtr":
                local_for_cas.add(found)
                local_archives_used.add(str(found.resolve()))
                continue
            result["external_mas"].append(f"{rel}: {value}")
            has_external = True
        cas_archives[rel] = local_for_cas
        members = set()
        for gtr in local_for_cas:
            members |= _archive_members(gtr, archive_member_cache)
        cas_consumers = cas_genstrings.get(str(cas.resolve()), set())
        genstrings = {value for value in cas_consumers if value}
        unknown_genstring_consumer = None in cas_consumers
        for ref in _active_meshes(text):
            low = ref.lower()
            if low in members or low in all_file_names:
                continue
            expanded_names = _genstring_mesh_candidates(ref, genstrings)
            if genstrings and re.search(r"<\d+>", ref):
                # Every distinct consuming-car selection must exist. A shared
                # CAS can serve multiple cars; accepting an intersection lets
                # one present variant hide another car's missing mesh. Archive
                # membership is limited to this CAS's own MAS closure. Loose
                # files may resolve only through the CAS or package root, and
                # must remain inside the package tree.
                all_selected_exist = (bool(expanded_names)
                                      and not unknown_genstring_consumer)
                if all_selected_exist:
                    for expanded in expanded_names:
                        basename = expanded.rsplit("/", 1)[-1]
                        if basename in members:
                            continue
                        cas_rel_dir = cas.parent.relative_to(
                            package).as_posix()
                        loose_candidates = {
                            _package_relative_name(cas_rel_dir, expanded),
                            _package_relative_name(".", expanded),
                        }
                        if not any(
                                candidate in local_package_file_names
                                for candidate in loose_candidates
                                if candidate is not None):
                            all_selected_exist = False
                            break
                if all_selected_exist:
                    continue
            elif not genstrings and "<" in ref:
                before, _, rest = ref.partition("<")
                after = rest.split(">", 1)[1] if ">" in rest else ""
                pattern = re.compile(
                    r"^" + re.escape(before.lower()) + r"\d+"
                    + re.escape(after.lower()) + r"$")
                if any(pattern.match(m) for m in members) or any(
                        pattern.match(n) for n in all_archive_member_names):
                    continue
            entry = f"{rel}: {ref}"
            if not cas_consumers:
                # The package may carry alternate CAS files that no car
                # selects. Keep their raw unresolved refs visible without
                # treating them as failed active car dependencies.
                result["unreferenced_cas_meshes"].append(entry)
            elif has_external or not local_for_cas:
                result["external_meshes"].append(entry)
            else:
                result["unresolved_meshes"].append(entry)

    result["local_archives"] = len(local_archives_used)
    for gtr in local_archives_used:
        if gtr in archive_member_cache:
            result["archive_members"] += len(archive_member_cache[gtr])
        else:
            result["archive_members"] += len(
                _archive_members(Path(gtr), archive_member_cache))

    # Sample materials/GMTs from local archives.
    sampled = 0
    seen_gmt: set[str] = set()
    for gtr in sorted(local_gtrs):
        try:
            _mt, entries = mas_tool.read_archive(gtr)
        except Exception as exc:
            result["gmt_parse_errors"].append(f"{gtr.name}: archive error {exc}")
            continue
        for entry in entries:
            if not entry.name.lower().endswith(".gmt") or not entry.data:
                continue
            key = entry.name.lower()
            if key in seen_gmt:
                continue
            seen_gmt.add(key)
            sampled += 1
            result["gmt_sampled"] += 1
            try:
                parsed = gmt_format.parse_gmt(entry.name, entry.data)
                if not parsed.meshes:
                    result["gmt_parse_errors"].append(f"{entry.name}: no meshes")
                result["material_warnings"] += len(
                    validate_materials.check_gmt(entry.data, entry.name))
                for material in getattr(parsed, "materials", []):
                    for text in getattr(material, "strings", []):
                        if re.search(r"\.(?:dds|tga|bmp|jpe?g|png)$", text, re.I):
                            result["texture_refs_sampled"] += 1
                            base = Path(text.replace("\\", "/")).name.lower()
                            if base not in all_archive_member_names \
                                    and base not in all_file_names:
                                if base not in result["unresolved_texture_names"]:
                                    result["unresolved_texture_names"].append(base)
            except Exception as exc:
                result["gmt_parse_errors"].append(
                    f"{entry.name}: {type(exc).__name__}: {exc}")
            if sampled >= sample_gmt:
                break
        if sampled >= sample_gmt:
            break

    result["physics"] = _physics_audit(package)
    if source is not None:
        result["source_compare"] = _source_compare(
            Path(source), result["physics"])
    buckets = classify_issues(result)
    result["issue_taxonomy"] = {key: len(values)
                                for key, values in buckets.items()}
    result["issue_taxonomy_samples"] = {
        key: values[:5] for key, values in buckets.items()}
    return result


def _problem_count(res: dict) -> int:
    return audit_problem_count(res)


def _discover_packages(root: Path) -> list[Path]:
    if not root.is_dir():
        return [root]
    if any(p.suffix.lower() == ".car" for p in root.rglob("*") if p.is_file()):
        return [root]
    pkgs = []
    for child in sorted(root.iterdir()):
        if child.is_dir() and any(
                p.suffix.lower() == ".car" for p in child.rglob("*")
                if p.is_file()):
            pkgs.append(child)
    return pkgs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("package", nargs="?", default=".",
                    help="converted car package/tree (or directory of packages)")
    ap.add_argument("--source", default=None,
                    help="source vehicle directory for physics comparison")
    ap.add_argument("--json", action="store_true", help="emit JSON report")
    ap.add_argument("--sample-gmt", type=int, default=5,
                    help="number of GMT members to material-check per package")
    args = ap.parse_args(argv)
    root = Path(args.package)
    packages = _discover_packages(root)
    if not packages:
        packages = [root]
    reports = []
    bad = 0
    for pkg in packages:
        res = audit_vehicle_package(
            pkg, source=Path(args.source) if args.source else None,
            sample_gmt=args.sample_gmt)
        reports.append(res)
        if _problem_count(res):
            bad += 1
    if args.json:
        print(json.dumps(reports if len(reports) > 1 else reports[0],
                         indent=2, sort_keys=True))
    else:
        for res in reports:
            print(
                f"{Path(res['package']).name:36s} cars={res['cars']} "
                f"cas={res['cas_files']} archives={res['local_archives']} "
                f"members={res['archive_members']} "
                f"missing_refs={len(res['missing_car_refs'])} "
                f"missing_mas={len(res['missing_mas']) + len(res['stale_mas']) + len(res['invalid_mas'])} "
                f"external_mas={len(res['external_mas'])} "
                f"unresolved_meshes={len(res['unresolved_meshes'])} "
                f"physics_err={len(res['physics']['parse_errors'])} "
                f"gmt={res['gmt_sampled']}/{len(res['gmt_parse_errors'])} "
                f"source_diffs={len((res['source_compare'] or {}).get('differences', []))}")
            for key in ("missing_car_keys", "missing_car_refs", "missing_mas",
                        "stale_mas", "invalid_mas", "unresolved_meshes",
                        "gmt_parse_errors"):
                for item in res[key][:3]:
                    print(f"    {key}: {item}")
            for item in res["physics"]["parse_errors"][:3]:
                print(f"    physics: {item}")
            for item in (res["source_compare"] or {}).get("differences", [])[:3]:
                print(f"    source_compare: {item}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
