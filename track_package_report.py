#!/usr/bin/env python3
"""Aggregate and verify a track-package run directory.

Handles both report shapes used by the track tools:
  * flat  (raceroom_track_to_gtr2): gmt_converted / gmt_failed / copied
  * nested (gsc_track_to_gtr2):      mas { archive: {converted, failed, ...} }

For every layout it prints converted / failed / written, counts the archive
members on disk, and flags any mismatch between the reported written count and
the on-disk archive members.

Usage: track_package_report.py <run-dir> [--content-dir DIR]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mas_tool  # noqa: E402

_STOCK_SHARED_MAS = {
    "misc.gtr", "teammaps2.gtr", "gtr2logos.gtr",
    "skies_central.gtr", "skies_north.gtr", "skies_south.gtr",
    "skies_lowtex_central.gtr", "skies_lowtex_north.gtr",
    "skies_lowtex_south.gtr",
}
_MEMBER_CACHE: dict[tuple[str, int, int], set[str]] = {}
_STOCK_SHARED_MESHES: set[str] | None = None


def _archive_member_names(path: Path) -> set[str]:
    """Lowercase member basenames (MTS/VRL renamed to .gmt) in one archive."""
    try:
        st = path.stat()
        key = (str(path.resolve()), st.st_size, st.st_mtime_ns)
    except OSError:
        return set()
    cached = _MEMBER_CACHE.get(key)
    if cached is not None:
        return cached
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
    _MEMBER_CACHE[key] = names
    return names


def _stock_shared_mesh_names() -> set[str]:
    """Mesh member names in stock GTR2 shared location archives (cached)."""
    global _STOCK_SHARED_MESHES
    if _STOCK_SHARED_MESHES is not None:
        return _STOCK_SHARED_MESHES
    names: set[str] = set()
    try:
        from corpus_paths import CORPUS_ROOT
        shared = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
                  / "shared")
        if shared.is_dir():
            for p in shared.iterdir():
                if p.is_file() and p.suffix.lower() in (".gtr", ".mas"):
                    names |= _archive_member_names(p)
    except Exception:
        pass
    _STOCK_SHARED_MESHES = names
    return names


def totals(report: dict) -> tuple[int, int, int]:
    """Return (converted, failed, written) for either report shape."""
    if "mas" in report:
        conv = sum(m.get("converted", 0) for m in report["mas"].values())
        fail = sum(m.get("failed", 0) for m in report["mas"].values())
        writ = sum(m.get("written", 0) for m in report["mas"].values())
        return conv, fail, writ
    return (report.get("gmt_converted", 0), report.get("gmt_failed", 0),
            report.get("gmt_converted", 0) + report.get("gmt_failed", 0))


def disk_members(package: Path) -> int:
    members = 0
    for archive in package.glob("*.gtr"):
        try:
            _mtype, entries = mas_tool.read_archive(archive, read_data=False)
        except Exception:
            continue
        members += len(entries)
    return members


def _shared_mas_names() -> set[str]:
    names = set(_STOCK_SHARED_MAS)
    try:
        from corpus_paths import CORPUS_ROOT
        shared = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
                  / "shared")
        if shared.is_dir():
            for p in shared.iterdir():
                if p.is_file():
                    names.add(p.name.lower())
    except Exception:
        pass
    return names


def _full_material_closure(package: Path, content_dir: Path | None,
                           trk_mesh_refs: set[str], *,
                           gmts_override: dict | None = None,
                           texture_index_override: set[str] | None = None,
                           mounted_shared_override: set[str] | None = None) -> dict:
    """Full TRK-referenced material/texture closure audit (2026-12-18).

    Follows every unique TRK MeshFile reference (not an alphabetical sample),
    classifies stock shared skybox/std refs separately, parses every
    referenced package GMT, walks active texture records (gate-aware record
    strides), resolves texture basenames against package/content loose files +
    archives + stock shared assets, and reports unproven stage-2 shader names
    against the documented proven catalog.
    """
    import gmt_format
    import gsc_stage_compat
    import shader_stage_audit as ssa
    import track_material_closure as tmc

    package = Path(package)
    gmts = (tmc.collect_package_gmts(package, content_dir)
            if gmts_override is None else gmts_override)
    # Only stock shared archives actually mounted by this package's TRK
    # MASFile lines are available to GTR2.  Treating every stock shared
    # archive as available hid an unmounted Skies_Central.gtr (DAY.GMT) in
    # the RaceRoom Imola runtime attempt.
    mounted_shared = (tmc._mounted_stock_shared_members(package)
                      if mounted_shared_override is None
                      else mounted_shared_override)
    texture_index = (tmc.collect_package_texture_index(package, content_dir)
                     if texture_index_override is None
                     else set(texture_index_override))
    texture_index |= mounted_shared
    refs = sorted({tmc._basename(r) for r in trk_mesh_refs if r})
    shared_refs = sorted(r for r in refs
                         if r not in gmts and r in mounted_shared)
    scanned = [r for r in refs if r in gmts]
    stage_inventory: dict[str, int] = {}
    stage2_inventory: dict[str, int] = {}
    unproven: dict[str, dict] = {}
    unresolved: dict[str, dict] = {}
    materials_scanned = 0
    active_refs = 0
    resolved_refs = 0
    parse_errors = []
    try:
        gfx_shaders = ssa.parse_gfx_shaders()
    except FileNotFoundError:
        gfx_shaders = None
    # The static catalog includes stock GMT observations and selected GFX
    # definitions, but can omit names defined in the reference stock GTR2
    # gfx.gtr. Its already-loaded active definitions establish availability
    # for that reference, independently of content_dir.
    proven = {n.upper() for n in gsc_stage_compat.PROVEN_STAGE_NAMES}
    if gfx_shaders is not None:
        proven.update(name.upper() for name in gfx_shaders)
    shader_over_dx9 = 0
    shader_over_lower = 0
    shader_bounds_overflow = 0
    shader_over_samples: list[dict] = []
    shader_seq_mismatch = 0
    shader_seq_samples: list[dict] = []
    for ref in scanned:
        entry = gmts[ref]
        try:
            parsed = tmc.gmt_format.parse_gmt(entry['label'], entry['data'])
        except Exception as exc:
            parse_errors.append(f"{entry['label']}: {type(exc).__name__}: {exc}")
            continue
        if gfx_shaders is not None:
            try:
                ss = ssa.audit_gmt_shader_stages(
                    entry['data'], entry['label'], shaders=gfx_shaders)
                shader_over_dx9 += len(ss['over_capacity_dx9'])
                shader_over_lower += len(ss['over_capacity_lower'])
                shader_bounds_overflow += len(ss['bounds_overflow'])
                for item in ss['over_capacity_dx9'] + ss['over_capacity_lower']:
                    if len(shader_over_samples) < 10:
                        shader_over_samples.append(item)
                shader_seq_mismatch += len(ss['sequence_mismatches'])
                for item in ss['sequence_mismatches']:
                    if len(shader_seq_samples) < 10:
                        shader_seq_samples.append(item)
            except Exception:
                pass
        for material in parsed.materials:
            materials_scanned += 1
            stages = gsc_stage_compat.material_stage_names(material)
            for level, name in enumerate(stages):
                if not name:
                    continue
                stage_inventory[name] = stage_inventory.get(name, 0) + 1
                if level == 2:
                    stage2_inventory[name] = stage2_inventory.get(name, 0) + 1
                if name.upper() not in proven:
                    item = unproven.setdefault(name, {
                        'count': 0, 'levels': {'0': 0, '1': 0, '2': 0},
                        'samples': []})
                    item['count'] += 1
                    item['levels'][str(level)] += 1
                    if len(item['samples']) < 5:
                        item['samples'].append({
                            'gmt': entry['label'],
                            'material': material.name, 'level': level})
            for rec in gmt_format.material_texture_records(material):
                if not tmc.is_image_name(rec['name']):
                    continue
                active_refs += 1
                base = tmc._basename(rec['name'])
                if base in texture_index:
                    resolved_refs += 1
                elif (rec.get('gate', 1) > 1 and tmc.animated_frame_names(
                        base, texture_index)):
                    resolved_refs += 1
                else:
                    item = unresolved.setdefault(base, {
                        'missing_name': Path(rec['name'].replace('\\', '/')).name,
                        'count': 0, 'samples': []})
                    item['count'] += 1
                    if len(item['samples']) < 5:
                        item['samples'].append({
                            'gmt': entry['label'],
                            'material': material.name,
                            'slot': rec['slot'], 'gate': rec['gate']})
    missing_refs = sorted(r for r in refs
                          if r not in gmts and r not in mounted_shared)
    unproven_stage2 = {
        name: item for name, item in sorted(unproven.items())
        if item['levels'].get('2', 0)
    }
    return {
        'material_closure': {
            'mode': 'full',
            'proven_stage_catalog_version': (
                gsc_stage_compat.PROVEN_STAGE_CATALOG_VERSION
                + ('+stock-gfx-gtr' if gfx_shaders is not None else '')),
            'trk_mesh_refs': len(refs),
            'referenced_gmt_files': len(scanned),
            'referenced_gmt_files_parsed': len(scanned) - len(parse_errors),
            'shared_stock_meshes': shared_refs,
            'shared_stock_mesh_count': len(shared_refs),
            'missing_referenced_gmts': missing_refs,
            'materials_scanned': materials_scanned,
            'active_texture_refs': active_refs,
            'resolved_active_texture_refs': resolved_refs,
            'unresolved_active_texture_names': unresolved,
            'unresolved_active_texture_count': len(unresolved),
            'unresolved_active_texture_slots': sum(
                item['count'] for item in unresolved.values()),
            'stage_name_inventory': dict(sorted(stage_inventory.items())),
            'stage2_name_inventory': dict(sorted(stage2_inventory.items())),
            'unproven_stage_names': dict(sorted(unproven.items())),
            'unproven_stage_count': len(unproven),
            'unproven_stage2_names': unproven_stage2,
            'unproven_stage2_count': len(unproven_stage2),
            'parse_errors': parse_errors[:20],
            'shader_stage_over_capacity_dx9': shader_over_dx9,
            'shader_stage_over_capacity_lower': shader_over_lower,
            'shader_stage_bounds_overflow': shader_bounds_overflow,
            'shader_stage_over_capacity_samples': shader_over_samples,
            'shader_stage_sequence_mismatches': shader_seq_mismatch,
            'shader_stage_sequence_mismatch_samples': shader_seq_samples,
            'clean': (not unresolved and not missing_refs
                      and not parse_errors and not unproven
                      and shader_over_dx9 == 0
                      and shader_over_lower == 0
                      and shader_bounds_overflow == 0),
        },
        'full_closure_unresolved_texture_count': len(unresolved),
        'full_closure_unproven_stage_count': len(unproven),
        'full_closure_unproven_stage2_count': len(unproven_stage2),
        'full_closure_shader_over_capacity_count': (
            shader_over_dx9 + shader_over_lower + shader_bounds_overflow),
    }


def _mounted_gmts(package: Path, content_dir: Path | None,
                  mounts: dict) -> tuple[dict[str, dict], list[str]]:
    """Read one TRK's GMTs, refusing only byte-divergent name collisions."""
    gmts: dict[str, dict] = {}
    collisions: set[str] = set()
    roots = [Path(package)]
    if content_dir is not None and Path(content_dir) != Path(package):
        roots.append(Path(content_dir))
    for root in roots:
        if not root.is_dir():
            continue
        for path in sorted(root.rglob('*')):
            if path.is_file() and path.suffix.lower() == '.gmt':
                key = path.name.lower()
                data = path.read_bytes()
                if key in gmts:
                    if gmts[key]['data'] != data:
                        collisions.add(key)
                else:
                    gmts[key] = {'label': f'loose:{path}',
                                 'data': data,
                                 'archive': None, 'loose': str(path)}
    for row in mounts['mounted_refs']:
        if row['stock_shared']:
            continue
        archive = Path(row['archive'])
        try:
            _mt, entries = mas_tool.read_archive(archive)
        except Exception:
            continue
        for entry in entries:
            key = entry.name.replace('\\', '/').rsplit('/', 1)[-1].lower()
            if not key.endswith('.gmt'):
                continue
            if key in gmts:
                if gmts[key]['data'] != entry.data:
                    collisions.add(key)
            else:
                gmts[key] = {'label': f'{archive.name}:{entry.name}',
                             'data': entry.data, 'archive': str(archive),
                             'loose': None}
    for key in collisions:
        gmts.pop(key, None)
    return gmts, sorted(collisions)


def _strict_mounted_closure(package: Path, content_dir: Path | None,
                            trks: list[Path]) -> dict:
    """Per-TRK diagnostic; legacy package-wide closure remains unchanged."""
    import simbin_text_tool as stt
    import track_material_closure as tmc

    layouts = []
    broad_index = tmc.collect_package_texture_index(package, content_dir)
    for trk in trks:
        text = trk.read_text(encoding='latin-1', errors='replace')
        refs = {r for r in stt.parse_trk_refs(text)['mesh'] if r}
        index, mounts = tmc.collect_mounted_package_texture_index(
            package, trk, content_dir)
        gmts, collisions = _mounted_gmts(package, content_dir, mounts)
        shared = set(mounts['mounted_stock_all_member_names'])
        strict = _full_material_closure(
            package, content_dir, refs, gmts_override=gmts,
            texture_index_override=index, mounted_shared_override=shared
        )['material_closure']
        broad = _full_material_closure(
            package, content_dir, refs, gmts_override=gmts,
            texture_index_override=broad_index,
            mounted_shared_override=shared
        )['material_closure']
        unmounted = {}
        for name, row in strict['unresolved_active_texture_names'].items():
            formerly_missing = broad['unresolved_active_texture_names'].get(
                name, {}).get('count', 0)
            newly_missing = row['count'] - formerly_missing
            if newly_missing > 0:
                unmounted[name] = newly_missing
        layouts.append({
            'trk': trk.name, 'mounts': mounts,
            'ambiguous_gmt_members': collisions,
            'strict': strict,
            'broad_texture_control': {
                'active_texture_refs': broad['active_texture_refs'],
                'resolved_active_texture_refs': broad['resolved_active_texture_refs'],
                'unresolved_active_texture_slots': broad['unresolved_active_texture_slots'],
            },
            'unmounted_only_names': unmounted,
            'unmounted_only_slots': sum(unmounted.values()),
        })
    return {
        'mode': 'strict-selected-trk-mounts',
        'layouts': layouts,
        'active_texture_refs': sum(r['strict']['active_texture_refs']
                                   for r in layouts),
        'resolved_active_texture_refs': sum(
            r['strict']['resolved_active_texture_refs'] for r in layouts),
        'unmounted_only_slots': sum(r['unmounted_only_slots'] for r in layouts),
        'clean': all(r['strict']['clean']
                     and not r['ambiguous_gmt_members']
                     and not r['mounts']['ambiguous_archives']
                     and not r['mounts']['missing_archives']
                     and not r['mounts']['unreadable_archives']
                     for r in layouts),
    }


def audit_package(package: Path, content_dir: Path | None = None,
                  sample_gmt: int = 5,
                  full_material_closure: bool = False,
                  strict_mounted_closure: bool = False) -> dict:
    """Audit one track package: TRK references, AIW/GDB, GMT sample.

    Returns counts plus lists of missing MASFile names, AIW/GDB problems,
    GMT parse/material problems. Resolution is case-insensitive against the
    package directory, optional shared content dir, and stock GTR2 shared
    archive names (Misc.gtr, TeamMaps2.gtr, Skies_*.gtr, ...).

    With ``full_material_closure=True`` the audit additionally reads *all*
    TRK-referenced package GMTs, resolves every active texture record and
    flags unproven shader names at every stage level in
    ``result["material_closure"]`` (``clean`` requires no unproven names at
    levels 0/1/2 as well as no unresolved textures/missing refs/parse errors).
    """
    import gmt_format
    import simbin_text_tool as stt
    import validate_materials

    package = Path(package)
    shared = _shared_mas_names()
    local = ({p.name.lower() for p in package.rglob("*") if p.is_file()}
             if package.is_dir() else set())
    content = set()
    if content_dir is not None and Path(content_dir).is_dir():
        content = {p.name.lower()
                   for p in Path(content_dir).rglob("*") if p.is_file()}
    result = {
        "package": str(package), "trks": 0, "trk_refs": 0,
        "trk_searchpaths": 0, "trk_searchpath_samples": [],
        "trk_mesh_refs": 0, "missing_trk_meshes": [],
        "trk_scene_problems": [], "trk_hat_target_meshes": 0,
        "missing_mas": [], "aiw_files": 0, "aiw_problems": [],
        "aiw_total_waypoints": 0, "aiw_grid_entries": 0,
        "aiw_features": [],
        "gdb_files": 0, "gdb_problems": [], "gdb_metadata": [],
        "hat_files": 0, "hat_gzip": 0, "hat_valid": 0, "hat_problems": [],
        "gmt_sampled": 0, "gmt_parse_errors": [], "material_warnings": 0,
        "material_warning_samples": [], "material_warning_names": {},
        "texture_refs_sampled": 0, "resolved_texture_refs": 0,
        "unresolved_texture_names": [],
    }
    trk_mesh_refs: set[str] = set()
    trks = sorted(list(package.glob("*.trk")) + list(package.glob("*.TRK")))
    for trk in trks:
        result["trks"] += 1
        text = trk.read_text(encoding="latin-1", errors="replace")
        for line in text.splitlines():
            sp = re.match(r"^\s*SearchPath\s*=\s*(.*?)\s*$", line, re.I)
            if sp:
                value = sp.group(1).split("//", 1)[0].strip().strip('"')
                if value:
                    result["trk_searchpaths"] += 1
                    if len(result["trk_searchpath_samples"]) < 8:
                        result["trk_searchpath_samples"].append(value)
            m = re.match(r"^\s*MASFile\s*=\s*(.+?)\s*$", line, re.I)
            if not m:
                continue
            value = m.group(1).split("//", 1)[0].strip().strip('"')
            if not value:
                continue
            result["trk_refs"] += 1
            name = value.replace("\\", "/").split("/")[-1].lower()
            if (name in local or name in content or name in shared):
                continue
            if name not in result["missing_mas"]:
                result["missing_mas"].append(name)
        mesh_refs = [ref for ref in stt.parse_trk_refs(text)["mesh"] if ref]
        trk_mesh_refs.update(mesh_refs)
        if not mesh_refs:
            # A valid-looking TRK with no MeshFile instances is an empty scene:
            # archives may convert cleanly while the package cannot render.
            # This guard catches synthesized placeholders and failed SCN->TRK
            # extraction instead of reporting them audit-clean.
            result["trk_scene_problems"].append(
                f"{trk.name}: no MeshFile scene references "
                "(empty/synthesized TRK)")
        result["trk_hat_target_meshes"] += len(re.findall(
            r"(?im)^\s*MeshFile\s*=\s*\S+.*\bHATTarget\s*=\s*True\b",
            text))
    if trk_mesh_refs:
        result["trk_mesh_refs"] = len(trk_mesh_refs)
        member_names: set[str] = set(local) | set(content)
        for archive in sorted(list(package.rglob("*.gtr"))
                              + list(package.rglob("*.GTR"))):
            member_names |= _archive_member_names(archive)
        if content_dir is not None and Path(content_dir).is_dir():
            for archive in sorted(Path(content_dir).rglob("*")):
                if archive.is_file() and archive.suffix.lower() in (".gtr", ".mas"):
                    member_names |= _archive_member_names(archive)
        member_names |= _stock_shared_mesh_names()
        result["missing_trk_meshes"] = sorted(
            ref for ref in trk_mesh_refs if ref not in member_names
            and ref not in local)
    for aiw in sorted(list(package.glob("*.AIW")) + list(package.glob("*.aiw"))):
        result["aiw_files"] += 1
        try:
            text = aiw.read_text(encoding="latin-1", errors="replace")
            parsed = stt.parse_aiw(text)
            problems = stt.validate_aiw_waypoints(parsed)
            if not parsed.waypoints:
                problems = list(problems) + ["no waypoints"]
            result["aiw_total_waypoints"] += len(parsed.waypoints)
            result["aiw_grid_entries"] += len(re.findall(
                r"(?mi)^\s*GridIndex\s*=", text))
            if parsed.features:
                result["aiw_features"].append({
                    "file": aiw.name,
                    "features": {k: parsed.features[k]
                                 for k in sorted(parsed.features)[:20]},
                })
            for p in problems:
                result["aiw_problems"].append(f"{aiw.name}: {p}")
        except Exception as exc:
            result["aiw_problems"].append(f"{aiw.name}: parse error {exc}")
    for gdb in sorted(list(package.glob("*.gdb")) + list(package.glob("*.GDB"))):
        result["gdb_files"] += 1
        try:
            ok = gdb.read_bytes()
            text = ok.decode("latin-1")
            from media_tool import decrypt_jca_text
            if ok[:4] == bytes.fromhex("0fb1ffff"):
                text = decrypt_jca_text(ok).decode("latin-1")
            parsed = stt.parse_gdb(text)
            if "race" not in getattr(parsed, "sections", {}):
                # ConfigInfo exposes keys/values; only flag empty parses
                if not getattr(parsed, "values", None):
                    result["gdb_problems"].append(f"{gdb.name}: empty parse")
            values = getattr(parsed, "values", {}) or {}
            meta = {k: values[k] for k in (
                "trackname", "eventname", "grandprixname", "location",
                "length", "racelaps", "racetime", "raceday", "racestart")
                if k in values}
            if meta:
                result["gdb_metadata"].append({"file": gdb.name, "values": meta})
        except Exception as exc:
            result["gdb_problems"].append(f"{gdb.name}: parse error {exc}")
    # HAT files: validate framing/format when present (absence is normal for
    # converted packages because the client generates HAT on first load).
    import media_tool
    for hat in sorted(p for p in package.rglob("*")
                      if p.is_file() and p.suffix.lower() == ".hat"):
        result["hat_files"] += 1
        rel = hat.relative_to(package).as_posix()
        try:
            raw = hat.read_bytes()
            if raw[:2] == b"\x1f\x8b":
                result["hat_gzip"] += 1
                decompressed = media_tool.hat_decompress(hat)
                if decompressed is None:
                    result["hat_problems"].append(
                        f"{rel}: invalid gzip/HAT container")
                    continue
                payload, _info = decompressed
            else:
                payload = raw
            probs = media_tool.validate_hat(payload)
            if probs:
                for item in probs[:10]:
                    result["hat_problems"].append(f"{rel}: {item}")
            else:
                result["hat_valid"] += 1
        except Exception as exc:
            result["hat_problems"].append(
                f"{rel}: {type(exc).__name__}: {exc}")
    if sample_gmt:
        seen = set()
        # Diagnostic texture-name closure across package/content loose files,
        # local/shared archives, and stock GTR2 shared location assets.
        texture_index: set[str] = set(local) | set(content)
        texture_index |= _stock_shared_mesh_names()
        texture_roots = [package]
        if content_dir is not None and Path(content_dir).is_dir():
            texture_roots.append(Path(content_dir))
        for texture_root in texture_roots:
            for archive in texture_root.rglob("*"):
                if (archive.is_file()
                        and archive.suffix.lower() in (".gtr", ".mas")):
                    texture_index |= _archive_member_names(archive)

        def sample_gmt_payload(label: str, data: bytes) -> None:
            key = label.lower()
            if key in seen:
                return
            seen.add(key)
            result["gmt_sampled"] += 1
            try:
                parsed = gmt_format.parse_gmt(label, data)
                if not parsed.meshes:
                    result["gmt_parse_errors"].append(f"{label}: no meshes")
                else:
                    warnings = validate_materials.check_gmt(data, label)
                    result["material_warnings"] += len(warnings)
                    for warning in warnings:
                        if len(result["material_warning_samples"]) < 20:
                            result["material_warning_samples"].append({
                                "gmt": label, "warning": warning})
                        name_match = re.search(r"material '([^']+)'", warning)
                        name = (name_match.group(1) if name_match
                                else "unknown")
                        names = result["material_warning_names"]
                        names[name] = names.get(name, 0) + 1
                    for material in getattr(parsed, "materials", []):
                        for text in getattr(material, "strings", []):
                            if not re.search(
                                    r"\.(?:dds|tga|bmp|jpe?g|png)$",
                                    text, re.I):
                                continue
                            result["texture_refs_sampled"] += 1
                            base = Path(
                                text.replace("\\", "/")).name.lower()
                            if base in texture_index:
                                result["resolved_texture_refs"] += 1
                            elif base not in result["unresolved_texture_names"]:
                                result["unresolved_texture_names"].append(base)
            except Exception as exc:
                result["gmt_parse_errors"].append(
                    f"{label}: {type(exc).__name__}: {exc}")

        archives = sorted(package.glob("*.gtr"))
        if not archives and content_dir is not None and Path(content_dir).is_dir():
            archives = sorted(Path(content_dir).glob("*.gtr"))
        for archive in archives:
            try:
                _mt, entries = mas_tool.read_archive(archive)
            except Exception:
                continue
            for entry in entries:
                if not entry.name.lower().endswith(".gmt") or not entry.data:
                    continue
                sample_gmt_payload(entry.name, entry.data)
                if result["gmt_sampled"] >= sample_gmt:
                    break
            if result["gmt_sampled"] >= sample_gmt:
                break
        # RaceRoom/loose-file packages store converted GMTs directly on disk
        # rather than inside .gtr archives; sample those too.
        if result["gmt_sampled"] < sample_gmt and package.is_dir():
            loose = sorted(
                p for p in package.rglob("*")
                if p.is_file() and p.suffix.lower() == ".gmt")
            for path in loose:
                try:
                    data = path.read_bytes()
                except OSError:
                    continue
                rel = path.relative_to(package).as_posix()
                sample_gmt_payload(f"loose:{rel}", data)
                if result["gmt_sampled"] >= sample_gmt:
                    break
        if result["gmt_sampled"] < sample_gmt \
                and content_dir is not None and Path(content_dir).is_dir():
            loose = sorted(
                p for p in Path(content_dir).rglob("*")
                if p.is_file() and p.suffix.lower() == ".gmt")
            for path in loose:
                try:
                    data = path.read_bytes()
                except OSError:
                    continue
                rel = path.relative_to(Path(content_dir)).as_posix()
                sample_gmt_payload(f"content:{rel}", data)
                if result["gmt_sampled"] >= sample_gmt:
                    break
    if full_material_closure:
        result.update(_full_material_closure(
            package, content_dir, trk_mesh_refs))
    if strict_mounted_closure:
        result['mounted_material_closure'] = _strict_mounted_closure(
            package, content_dir, trks)
    return result


def main(argv: list[str]) -> int:
    root = Path(argv[1] if len(argv) > 1 else ".")
    content = None
    if "--content-dir" in argv:
        content = Path(argv[argv.index("--content-dir") + 1])
    if "--audit" in argv:
        full_closure = "--full-material-closure" in argv
        audited = 0
        bad = 0
        for pkg in sorted(p for p in root.iterdir()
                          if p.is_dir() and not p.name.startswith(".")):
            if not (list(pkg.glob("*.trk")) + list(pkg.glob("*.TRK"))):
                continue
            audited += 1
            res = audit_package(pkg, content_dir=content,
                                full_material_closure=full_closure)
            full_problems = 0
            if full_closure:
                mc = res.get("material_closure") or {}
                full_problems = (mc.get("unresolved_active_texture_count", 0)
                                 + mc.get("unproven_stage_count", 0)
                                 + len(mc.get("missing_referenced_gmts", []))
                                 + len(mc.get("parse_errors", [])))
            problems = (len(res["missing_mas"])
                        + len(res["missing_trk_meshes"])
                        + len(res["trk_scene_problems"])
                        + len(res["aiw_problems"])
                        + len(res["gdb_problems"])
                        + len(res["gmt_parse_errors"])
                        + len(res["hat_problems"]) + full_problems)
            if problems:
                bad += 1
            print(f"{pkg.name:44s} trks={res['trks']} refs={res['trk_refs']} "
                  f"missing={len(res['missing_mas'])} "
                  f"mesh={len(res['missing_trk_meshes'])} "
                  f"scene={len(res['trk_scene_problems'])} "
                  f"aiw={len(res['aiw_problems'])} gdb={len(res['gdb_problems'])} "
                  f"hat={res['hat_files']}/{len(res['hat_problems'])} "
                  f"gmt={res['gmt_sampled']}/{len(res['gmt_parse_errors'])} "
                  f"matwarn={res['material_warnings']} "
                  f"tex={res['resolved_texture_refs']}/"
                  f"{res['texture_refs_sampled']}"
                  + (f" full_gmt={res['material_closure']['referenced_gmt_files']}"
                     f" full_tex={res['material_closure']['resolved_active_texture_refs']}/"
                     f"{res['material_closure']['active_texture_refs']}"
                     f" full_missing={res['material_closure']['unresolved_active_texture_count']}"
                     f" unproven={res['material_closure']['unproven_stage_count']}"
                     f" unproven2={res['material_closure']['unproven_stage2_count']}"
                     if full_closure else "")
                  + (f" missing_refs={res['missing_mas'][:4]}" if res['missing_mas'] else "")
                  + (f" missing_mesh={res['missing_trk_meshes'][:4]}" if res['missing_trk_meshes'] else ""))
            if problems:
                for key in ("missing_mas", "missing_trk_meshes",
                            "trk_scene_problems", "aiw_problems", "gdb_problems",
                            "gmt_parse_errors", "hat_problems"):
                    for item in res[key][:3]:
                        print(f"    {key}: {item}")
        print(f"audited {audited} packages, {bad} with problems")
        return 1 if bad else 0
    reports = sorted(root.glob("*.json"))
    if not reports:
        print(f"no reports under {root}")
        return 2
    total = {"converted": 0, "failed": 0, "written": 0}
    mismatches = []
    print(f"{'layout':44s} {'conv':>6s} {'fail':>5s} {'writ':>6s} {'disk':>6s}")
    for path in reports:
        report = json.loads(path.read_text())
        conv, fail, writ = totals(report)
        package = root / path.stem
        disk = disk_members(package) if package.is_dir() else 0
        if disk == 0 and content is not None and content.is_dir() and "mas" in report:
            # Shared-content layout: resolve each referenced archive by stem.
            for name in report["mas"]:
                archive = content / (Path(name).stem + ".gtr")
                if archive.is_file():
                    try:
                        _mtype, entries = mas_tool.read_archive(archive, read_data=False)
                        disk += len(entries)
                    except Exception:
                        pass
        total["converted"] += conv
        total["failed"] += fail
        total["written"] += writ
        flag = ""
        if package.is_dir() and writ == 0 and disk > 0:
            flag = "  (all reused)"
        elif package.is_dir() and disk != writ:
            mismatches.append((path.stem, writ, disk))
            flag = "  <-- MISMATCH"
        print(f"{path.stem:44s} {conv:6d} {fail:5d} {writ:6d} {disk:6d}{flag}")
    print(f"{'TOTALS':44s} {total['converted']:6d} {total['failed']:5d} {total['written']:6d}")
    if mismatches:
        print(f"written-vs-disk mismatches: {mismatches}")
        return 1
    print("written counts match archive members on disk for every package")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
