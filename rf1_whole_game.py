#!/usr/bin/env python3
"""Resumable whole-game rFactor -> GTR2 location conversion.

Discovers every rFactor location tree under ``GameData/Locations`` (a location
may hold several layout variants), converts each with ``text_convert``'s
semantic archive bridge, adapts configs from GTR2 templates, converts the
shared ``commonmaps.mas``, and validates the resulting tree. Results are
recorded in a manifest so interrupted runs resume without reconverting inputs.

This is structural/offline validation only, not in-game acceptance.
"""
from __future__ import annotations
from corpus_paths import CORPUS_ROOT

import argparse
import ast
import hashlib
import json
import os
import re
import struct
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import gtl_to_gtr2 as gtl
import gmt_format
import mas_tool
import text_convert as tc
import track_material_closure as tmc

_MANIFEST = "rf1-manifest.json"
_REPORT = "rf1-conversion-report.json"
_PIPELINE_ROOTS = ("rf1_whole_game", "text_convert", "rf1_to_gtr2",
                   "gtl_to_gtr2", "gmt_format", "gmt_layout", "gmt_semantic")
_TEMPLATE_LAYOUT = "Anderstorp"
_MAS_LINE = re.compile(r"^\s*MASFile\s*=\s*(.*?)\s*(?://.*)?$", re.I)
_GTL_STOCK_TRUCK_STEMS = frozenset({
    'obj_trucka', 'obj_trucka_black', 'obj_trucka_blue', 'obj_trucka_bms',
    'obj_trucka_freisinger', 'obj_trucka_grey', 'obj_trucka_jmb',
    'obj_trucka_red', 'obj_trucka_roos', 'obj_trucka_white',
    'obj_trucka_yellow', 'obj_truckb_red', 'obj_truckb_redwhite',
    'obj_truckb_white', 'obj_truckb_yellow',
})


def _readable_dds(data: bytes | None) -> bool:
    """Require the complete first DXT1 image used by GTL/GTR2 truck media."""
    if not data or len(data) < 128 or data[:4] != b'DDS ':
        return False
    height, width = struct.unpack_from('<II', data, 12)
    if (struct.unpack_from('<I', data, 4)[0] != 124
            or struct.unpack_from('<I', data, 76)[0] != 32
            or data[84:88] != b'DXT1' or not (0 < width <= 16384)
            or not (0 < height <= 16384)):
        return False
    level_zero_size = ((width + 3) // 4) * ((height + 3) // 4) * 8
    return len(data) >= 128 + level_zero_size


def _rf1_texture_extension_postpass(source: Path, out: Path,
                                    shared: tuple[Path, ...], *,
                                    stock_teammaps2_truck_aliases: bool = False) -> dict:
    """Replace only active TGA/BMP fields backed by co-mounted source DDS.

    The whole-game driver writes archives in a location tree, sometimes under
    nested layout directories.  The single-layout resolver cannot infer those
    mount contexts, so this pass checks every TRK that mounts each GMT archive.
    It never copies media or borrows a same-stem texture from another location.
    GTL may separately opt in to stock TeamMaps2 truck-name compatibility;
    those aliases remain distinct from exact-source-byte aliases in the report.
    """
    source_archives: dict[Path, Path | None] = {}
    for src in sorted(source.rglob('*')):
        if src.is_file() and src.suffix.lower() in ('.mas', '.gtr', '.gtl', '.bmw'):
            dst = out / src.relative_to(source).with_suffix('.gtr')
            source_archives[dst] = src if dst not in source_archives else None
    for src in shared:
        stem = 'teammaps2' if src.stem.lower() == 'teammaps' else src.stem
        dst = out / (stem + '.gtr')
        source_archives[dst] = src if dst not in source_archives else None

    paths = sorted(p for p in out.rglob('*') if p.is_file()
                   and p.suffix.lower() == '.gtr')
    by_basename: dict[str, list[Path]] = {}
    for path in paths:
        by_basename.setdefault(path.name.lower(), []).append(path)
    # Only exact, readable stock GTR2 mounts may stand in for archives outside
    # the output tree. A missing or unreadable mount still blocks a remap.
    stock_shared_names: dict[str, set[str]] = {}
    stock_truck_images: dict[str, list[dict]] = {}
    stock_dir = CORPUS_ROOT / 'GTR2Steam' / 'GameData' / 'Locations' / 'shared'
    stock_files: dict[str, list[Path]] = {}
    if stock_dir.is_dir():
        for path in stock_dir.iterdir():
            if path.is_file():
                stock_files.setdefault(path.name.lower(), []).append(path)
    stock_allowed = ('misc.gtr', 'skies_central.gtr', 'skies_north.gtr',
                     'skies_south.gtr', 'teammaps2.gtr')
    for stock_name in stock_allowed:
        candidates = stock_files.get(stock_name, [])
        if len(candidates) != 1:
            continue
        path = candidates[0]
        try:
            _mt, stock_entries = mas_tool.read_archive(
                path, read_data=stock_teammaps2_truck_aliases
                and stock_name == 'teammaps2.gtr')
        except Exception:
            continue
        stock_shared_names[stock_name] = {
            Path(e.name.replace('\\', '/')).name.lower() for e in stock_entries}
        if stock_teammaps2_truck_aliases and stock_name == 'teammaps2.gtr':
            for entry in stock_entries:
                name = Path(entry.name.replace('\\', '/')).name
                stem = Path(name).stem.lower()
                if (stem in _GTL_STOCK_TRUCK_STEMS and name.lower() == stem + '.dds'
                        and _readable_dds(entry.data)):
                    stock_truck_images.setdefault(stem, []).append({
                        'name': name, 'archive': str(path), 'member': entry.name,
                        'sha256': hashlib.sha256(entry.data).hexdigest(),
                    })
    source_shared_truck_images: dict[str, list[dict]] = {}
    source_shared_names: set[str] = set()
    if stock_teammaps2_truck_aliases:
        shared_dir = source.parent / 'shared'
        shared_matches = ([p for p in shared_dir.iterdir()
                           if p.is_file() and p.name.lower() == 'teammaps.gtl']
                          if shared_dir.is_dir() else [])
        if len(shared_matches) == 1:
            try:
                _mt, shared_entries = mas_tool.read_archive(shared_matches[0])
            except Exception:
                shared_entries = []
            for entry in shared_entries:
                name = Path(entry.name.replace('\\', '/')).name
                source_shared_names.add(name.lower())
                stem = Path(name).stem.lower()
                if (stem in _GTL_STOCK_TRUCK_STEMS and name.lower() == stem + '.dds'
                        and _readable_dds(entry.data)):
                    source_shared_truck_images.setdefault(stem, []).append({
                        'name': name, 'archive': str(shared_matches[0]),
                        'member': entry.name,
                        'sha256': hashlib.sha256(entry.data).hexdigest(),
                    })
    mounts: list[set[str]] = []
    for trk in sorted(p for p in out.rglob('*') if p.is_file()
                      and p.suffix.lower() == '.trk'):
        names = set()
        for line in trk.read_text(encoding='latin-1', errors='replace').splitlines():
            match = _MAS_LINE.match(line)
            if match:
                name = match.group(1).strip().strip('"').replace('\\', '/').split('/')[-1]
                if name:
                    names.add(name.lower())
        if names:
            mounts.append(names)

    report = {'archives_checked': 0, 'archives_changed': 0,
              'fields_remapped': 0, 'aliases': [], 'changed_members': [], 'skipped': [],
              'source_backed': True}
    if stock_teammaps2_truck_aliases:
        report.update({'stock_teammaps2_truck_aliases_enabled': True,
                       'stock_fields_remapped': 0, 'stock_aliases': []})
    if not mounts:
        return report
    loaded: dict[Path, tuple[int, list]] = {}
    image_index: dict[Path, dict[str, list[dict]]] = {}
    local_dds_stems: set[str] = set()
    local_source_names: set[str] = set()
    for path in paths:
        src = source_archives.get(path)
        if src is None or not src.is_file() or len(by_basename[path.name.lower()]) != 1:
            report['skipped'].append({'archive': str(path.relative_to(out)),
                                      'reason': 'unattributed_or_ambiguous_archive'})
            continue
        try:
            mt, entries = mas_tool.read_archive(path)
            _src_mt, source_entries = mas_tool.read_archive(src)
        except Exception as exc:
            report['skipped'].append({'archive': str(path.relative_to(out)),
                                      'reason': f'archive_read:{type(exc).__name__}'})
            continue
        loaded[path] = (mt, entries)
        source_names: dict[str, list] = {}
        for source_entry in source_entries:
            source_names.setdefault(source_entry.name.lower(), []).append(source_entry)
            local_source_names.add(Path(source_entry.name.replace('\\', '/')).name.lower())
            if source_entry.name.lower().endswith('.dds'):
                local_dds_stems.add(Path(source_entry.name.replace('\\', '/')).stem.lower())
        images: dict[str, list[dict]] = {}
        for entry in entries:
            if entry.name.lower().endswith('.dds'):
                local_dds_stems.add(Path(entry.name.replace('\\', '/')).stem.lower())
            if not entry.name.lower().endswith('.dds') or not entry.data:
                continue
            originals = source_names.get(entry.name.lower(), [])
            # Source duplicates with conflicting payloads and transformed
            # output bytes have no single exact source image provenance.
            if (not originals or any(original.data != entry.data
                                     for original in originals)):
                continue
            original = originals[0]
            stem = Path(entry.name.replace('\\', '/')).stem.lower()
            images.setdefault(stem, []).append({
                'name': Path(entry.name.replace('\\', '/')).name,
                'sha256': hashlib.sha256(entry.data).hexdigest(),
                'source_archive': str(src), 'source_member': original.name,
                'source_sha256': hashlib.sha256(original.data).hexdigest(),
                'archive': str(path.relative_to(out)),
            })
        image_index[path] = images

    for path, (mt, entries) in loaded.items():
        contexts = [names for names in mounts if path.name.lower() in names]
        if not contexts:
            continue
        report['archives_checked'] += 1
        if any((not by_basename.get(mounted)
                and mounted not in stock_shared_names) or
               any(archive not in loaded for archive in by_basename.get(mounted, []))
               for names in contexts for mounted in names):
            report['skipped'].append({'archive': str(path.relative_to(out)),
                                      'reason': 'co_mounted_archive_unattributed_or_unreadable'})
            continue
        refs = set()
        for entry in entries:
            if entry.name.lower().endswith('.gmt') and entry.data:
                try:
                    refs.update(r['basename'] for r in
                                tmc.active_texture_refs_in_gmt(entry.name, entry.data)
                                if Path(r['basename']).suffix.lower() in ('.tga', '.bmp'))
                except Exception:
                    report['skipped'].append({'archive': str(path.relative_to(out)),
                                              'member': entry.name,
                                              'reason': 'gmt_parse'})
        remaps: dict[str, dict] = {}
        eligible_aliases: dict[str, dict] = {}
        eligible_stock_aliases: dict[str, dict] = {}
        for name in sorted(refs):
            stem = Path(name).stem.lower()
            chosen = None
            for names in contexts:
                if any(name in stock_shared_names.get(mounted, set())
                       for mounted in names) or any(
                        Path(entry.name.replace('\\', '/')).name.lower() == name
                       for mounted in names
                       for archive in by_basename.get(mounted, [])
                       for entry in loaded.get(archive, (None, []))[1]):
                    chosen = None
                    break
                candidates = [image for mounted in sorted(names)
                              for archive in by_basename.get(mounted, [])
                              for image in image_index.get(archive, {}).get(stem, [])]
                # Duplicate byte-identical mounts are safe; distinct payloads,
                # absent mounts, or distinct DDS basenames are not.
                identities = {(c['name'].lower(), c['sha256']) for c in candidates}
                if len(identities) != 1:
                    chosen = None
                    break
                if chosen is not None and (chosen['name'].lower(), chosen['sha256']) != next(iter(identities)):
                    chosen = None
                    break
                chosen = candidates[0]
            if chosen is None:
                if (stock_teammaps2_truck_aliases
                        and name == stem + '.tga'
                        and stem in _GTL_STOCK_TRUCK_STEMS
                        and stem not in local_dds_stems
                        and name not in local_source_names
                        and name not in source_shared_names
                        and len(stock_truck_images.get(stem, [])) == 1
                        and len(source_shared_truck_images.get(stem, [])) == 1
                        and all('teammaps2.gtr' in names for names in contexts)
                        and all(not any(
                            name in stock_shared_names.get(mounted, set()) or
                            any(Path(entry.name.replace('\\', '/')).name.lower() == name
                                for archive in by_basename.get(mounted, [])
                                for entry in loaded.get(archive, (None, []))[1])
                            for mounted in names) for names in contexts)):
                    stock_image = stock_truck_images[stem][0]
                    source_image = source_shared_truck_images[stem][0]
                    remaps[name] = {
                        'target': stock_image['name'],
                        'rationale': 'same-stem DDS in explicitly mounted stock TeamMaps2',
                        'fidelity_caveat': 'GTR2 stock image differs from GTL source; visual fidelity unverified',
                    }
                    eligible_stock_aliases[name] = {
                        'archive': str(path.relative_to(out)), 'from': name,
                        'to': stock_image['name'],
                        'stock_archive': stock_image['archive'],
                        'stock_member': stock_image['member'],
                        'stock_sha256': stock_image['sha256'],
                        'source_archive': source_image['archive'],
                        'source_member': source_image['member'],
                        'source_sha256': source_image['sha256'],
                        'source_equals_stock': source_image['sha256'] == stock_image['sha256'],
                        'fidelity_caveat': 'target filename compatibility only; source-image fidelity unverified',
                    }
                    continue
                report['skipped'].append({'archive': str(path.relative_to(out)),
                                          'texture': name,
                                          'reason': 'missing_or_ambiguous_mounted_dds'})
                continue
            remaps[name] = {'target': chosen['name'],
                            'rationale': 'same-stem DDS in source-backed mounted archive',
                            'fidelity_caveat': 'source-authored image, extension alias'}
            eligible_aliases[name] = {
                'archive': str(path.relative_to(out)),
                'from': name, 'to': chosen['name'],
                'target_archive': chosen['archive'],
                'source_archive': chosen['source_archive'],
                'source_member': chosen['source_member'],
                'source_sha256': chosen['source_sha256'],
                'target_sha256': chosen['sha256'],
            }
        if not remaps:
            continue
        changed = False
        field_report = {'remapped_fields': []}
        for entry in entries:
            if not entry.name.lower().endswith('.gmt') or not entry.data:
                continue
            before = entry.data
            start_fields = len(field_report['remapped_fields'])
            converted, patched = tmc._patch_gmt_remaps(
                entry.data, entry.name, remaps, field_report)
            if patched:
                # Reject a malformed patch before rewriting the archive.
                gmt_format.parse_gmt(entry.name, converted)
                entry.data = converted
                report['changed_members'].append({
                    'archive': str(path.relative_to(out)), 'member': entry.name,
                    'before_sha256': hashlib.sha256(before).hexdigest(),
                    'after_sha256': hashlib.sha256(converted).hexdigest(),
                    'field_count': len(field_report['remapped_fields']) - start_fields,
                })
                changed = True
        if changed:
            tmp = path.with_name(path.name + '.rf1tmp')
            try:
                mas_tool.write_archive(tmp, entries, mas_type=mt or 0)
                os.replace(tmp, path)
            finally:
                tmp.unlink(missing_ok=True)
            report['archives_changed'] += 1
            report['fields_remapped'] += len(field_report['remapped_fields'])
            applied_names = {str(field['from']).replace('\\', '/').split('/')[-1].lower()
                             for field in field_report['remapped_fields']}
            if stock_teammaps2_truck_aliases:
                report['stock_fields_remapped'] += sum(
                    str(field['from']).replace('\\', '/').split('/')[-1].lower()
                    in eligible_stock_aliases for field in field_report['remapped_fields'])
                if report['stock_fields_remapped']:
                    report['source_backed'] = False
            report['aliases'].extend(eligible_aliases[name]
                                     for name in sorted(applied_names)
                                     if name in eligible_aliases)
            if stock_teammaps2_truck_aliases:
                report['stock_aliases'].extend(eligible_stock_aliases[name]
                                               for name in sorted(applied_names)
                                               if name in eligible_stock_aliases)
    return report


def _run_deltas(prior: dict, results: list[dict]) -> dict:
    """Highlight problems newly introduced by this run's converted items.

    Mirrors race07_whole_game._run_deltas: skipped items are carried forward
    unchanged and produce no delta; new items are reported as such rather than
    as regressions.
    """
    def snapshot(result: dict) -> dict:
        report = result.get("report") or {}
        validation = result.get("validation") or {}
        return {
            "status": result.get("status"),
            "unresolved": set(report.get("unresolved_refs") or []) |
            set(report.get("unresolved_cas_refs") or []),
            "failed_meshes": set(report.get("failed_meshes") or []),
            "errors": set(validation.get("errors") or []),
            "warnings": set((report.get("physics") or {}).get("warnings") or []),
        }

    deltas = {}
    for result in results:
        if result.get("status") == "skipped":
            continue
        key = result["key"]
        before = prior.get(key)
        old, new = snapshot(before or {}), snapshot(result)
        delta = {
            "validation_errors": sorted(new["errors"] - old["errors"]),
            "unresolved_refs": sorted(new["unresolved"] - old["unresolved"]),
            "failed_meshes": sorted(new["failed_meshes"] - old["failed_meshes"]),
            "physics_warnings": sorted(new["warnings"] - old["warnings"]),
        }
        if (new["status"] in ("invalid", "error") and
                old["status"] not in ("invalid", "error")):
            delta["status"] = (f"{old['status']}->{new['status']}"
                               if old["status"] else new["status"])
        if before is None:
            delta["new_item"] = True
        deltas[key] = {k: v for k, v in delta.items() if v}
    return deltas


def discover(root: str | Path) -> list[Path]:
    """Enumerate location directories containing ``.scn`` or ``.trk`` files.

    rFactor-lineage titles declare a layout through ``.scn`` (converted to TRK
    by :mod:`text_convert`), while GTR2-era titles such as GT Legends and BMW M3
    Challenge ship ``.trk`` directly. Accepting both keeps one driver usable
    across the lineage; no existing rF1/GSC directory gains a second match
    (verified across RF1Vanilla, GameStockCar, GTLSteam, BMWM3Challenge).
    """
    base = Path(root)
    if not base.is_dir():
        return []
    return [p for p in sorted(base.iterdir())
            if p.is_dir() and any(f.suffix.lower() in (".scn", ".trk")
                                  for f in p.rglob("*") if f.is_file())]


def _source_stamp(path: Path) -> str:
    """Path-sensitive stamp of every source file under one location."""
    digest = hashlib.sha256()
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames.sort()
        for name in sorted(filenames):
            p = Path(dirpath) / name
            try:
                stat = p.stat()
            except OSError:
                continue
            digest.update(str(p.relative_to(path)).encode("utf-8", "replace"))
            digest.update(b"\0")
            digest.update(f"{stat.st_size}:{stat.st_mtime_ns}".encode())
            digest.update(b"\n")
    return digest.hexdigest()


def _pipeline_fingerprint() -> tuple[str, list[str]]:
    """Hash the converter closure so manifest entries expire with code edits."""
    here = Path(__file__).resolve().parent
    queue = list(_PIPELINE_ROOTS)
    seen: set[str] = set()
    digest = hashlib.sha256()
    while queue:
        name = queue.pop(0)
        if name in seen:
            continue
        path = here / f"{name}.py"
        if not path.is_file():
            continue
        seen.add(name)
        data = path.read_bytes()
        digest.update(name.encode())
        digest.update(data)
        digest.update(b"\0")
        try:
            tree = ast.parse(data, filename=str(path))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            modules = []
            if isinstance(node, ast.Import):
                modules = [alias.name.split(".")[0] for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                modules = [node.module.split(".")[0]]
            for module in modules:
                if (here / f"{module}.py").is_file() and module not in seen:
                    queue.append(module)
    return digest.hexdigest(), sorted(seen)


def _atomic_write_json(path: Path, data) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True))
    os.replace(tmp, path)


def _corpus_root() -> Path:
    return CORPUS_ROOT


def _templates(source_root: Path, template_dir: Path | None) -> dict[str, Path]:
    """Map source config basenames to same-name or generic GTR2 templates.

    ``text_convert`` looks templates up by the *source* basename, so the keys
    must stay source-side. Same-name GTR2 counterparts are preferred; the
    generic Anderstorp template for the same suffix is the fallback.
    """
    gtr_locations = _corpus_root() / "GTR2Steam" / "GameData" / "Locations"
    if template_dir is None:
        template_dir = gtr_locations / _TEMPLATE_LAYOUT
    if not template_dir.is_dir():
        return {}
    generic: dict[str, Path] = {}
    for p in template_dir.iterdir():
        if p.is_file() and p.suffix.lower() in (".gdb", ".aiw"):
            generic.setdefault(p.suffix.lower(), p)
    result: dict[str, Path] = {}
    gtr_dirs = ({p.name.lower(): p for p in gtr_locations.iterdir()
                 if p.is_dir()} if gtr_locations.is_dir() else {})
    for source in discover(source_root):
        # rF1 layout folders are named after the variant (Barcelona_GP), so a
        # same-name lookup rarely hits; match the enclosing location folder.
        location = gtr_dirs.get(source.name.lower())
        by_suffix: dict[str, Path] = {}
        if location is not None:
            for p in location.rglob("*"):
                if p.is_file() and p.suffix.lower() in (".gdb", ".aiw"):
                    by_suffix.setdefault(p.suffix.lower(), p)
        for p in source.rglob("*"):
            if not p.is_file() or p.suffix.lower() not in (".gdb", ".aiw"):
                continue
            key = p.name.lower()
            result[key] = by_suffix.get(p.suffix.lower(),
                                        generic.get(p.suffix.lower()))
    return {key: value for key, value in result.items() if value is not None}


def _shared_archives(source_root: Path) -> tuple[Path, ...]:
    """Shared rF1 archives that must be converted into every layout tree.

    Most rF1 corpora keep ``commonmaps.mas`` at the Locations root, but some
    (e.g. GameStockCar) place shared packs in a sibling folder such as
    ``ReizaCommon``. Any top-level folder with no ``.scn`` of its own is treated
    as a shared-archive folder.
    """
    if not source_root.is_dir():
        return ()
    # GTR2-era archives use .bmw (BMW M3 Challenge) or .gtr (GTL); rF1 uses
    # .mas. All are GMOTORMAS10-family archives handled by convert_archive.
    extensions = (".mas", ".bmw")
    found = [p for p in source_root.iterdir()
             if p.is_file() and p.suffix.lower() in extensions]
    for directory in sorted(source_root.iterdir()):
        if not directory.is_dir():
            continue
        if any(f.suffix.lower() in (".scn", ".trk")
               for f in directory.rglob("*") if f.is_file()):
            continue
        found.extend(p for p in directory.iterdir()
                     if p.is_file() and p.suffix.lower() in extensions)
    return tuple(found)


def _known_archives(target: Path, source_root: Path) -> set[str]:
    names: set[str] = set()
    stock = _corpus_root() / "GTR2Steam" / "GameData"
    for root in (stock, target):
        if not root.is_dir():
            continue
        for p in root.rglob("*"):
            if p.is_file() and p.suffix.lower() == ".gtr":
                names.add(p.name.lower())
    return names


def convert_one(source: Path, out: Path, templates: dict[str, Path],
                shared: tuple[Path, ...], known: set[str]) -> tuple[dict, dict]:
    """Convert and structurally validate one rF1 location tree."""
    report = tc.convert_tree(source, out, templates=templates,
                             shared_archives=shared)
    report['rf1_texture_extension_postpass'] = (
        _rf1_texture_extension_postpass(source, out, shared))
    local = {p.name.lower() for p in out.rglob("*")
             if p.is_file() and p.suffix.lower() == ".gtr"}
    problems = gtl.validate_gtr2_tree(out, known | local)
    return report, {"ok": not problems, "problems": problems[:20],
                    "problem_count": len(problems)}


def _postpass_cross_track_masfiles(results: list[dict], manifest: dict,
                                    known: set[str], invalid: int,
                                    converted: int) -> tuple[int, int]:
    """Reclassify invalid items whose only problems are unresolved MASFile refs
    that became known after validation (cross-track/order-dependent false positives)."""
    for i, res in enumerate(results):
        if res.get("status") != "invalid":
            continue
        val = res.get("validation", {})
        probs = val.get("problems", [])
        if not probs or not all("unresolved MASFile:" in pr for pr in probs):
            continue
        unresolved = [pr.rsplit(": ", 1)[-1].lower() for pr in probs]
        if not all(u in known for u in unresolved):
            continue
        key = res["key"]
        entry = manifest.get(key)
        if not entry or "report" not in entry:
            continue
        validation = {"ok": True, "problems": [], "problem_count": 0,
                      "revalidated": "post-pass: cross-track MASFile refs resolved"}
        manifest[key] = {**entry, "ok": True, "validation": validation}
        results[i] = {**res, "status": "converted", "validation": validation}
        invalid -= 1
        converted += 1
    return invalid, converted


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("game_data", help="rF1 GameData directory (read-only)")
    ap.add_argument("target", help="writable output tree")
    ap.add_argument("--templates", metavar="DIR",
                    help="GTR2 template directory (default: Anderstorp)")
    ap.add_argument("--limit", type=int, help="convert at most N locations")
    ap.add_argument("--only", action="append", default=[],
                    help="only convert names containing this text (repeatable)")
    ap.add_argument("--no-resume", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    try:
        source_root = Path(args.game_data) / "Locations"
        target = Path(args.target)
        target.mkdir(parents=True, exist_ok=True)
        manifest_path = target / _MANIFEST
        report_path = target / _REPORT
        manifest = (json.loads(manifest_path.read_text())
                    if manifest_path.is_file() else {})
        prior = {}
        if report_path.is_file():
            try:
                prior = {r["key"]: r for r in
                         json.loads(report_path.read_text()).get("results", [])
                         if r.get("key")}
            except json.JSONDecodeError:
                prior = {}
        version, modules = _pipeline_fingerprint()
        items = discover(source_root)
        if args.only:
            wanted = tuple(word.lower() for word in args.only)
            items = [p for p in items
                     if any(word in p.name.lower() for word in wanted)]
        if args.limit is not None:
            items = items[:max(0, int(args.limit))]

        templates = _templates(source_root,
                               Path(args.templates) if args.templates else None)
        shared = _shared_archives(source_root)
        known = _known_archives(target, source_root)
        started = time.time()
        results = []
        skipped = converted = invalid = errors = 0
        resume = not args.no_resume
        for source in items:
            key = f"track:{source.name}"
            out = target / "Locations" / source.name
            stamp = _source_stamp(source)
            entry = manifest.get(key)
            if (resume and entry and entry.get("stamp") == stamp
                    and entry.get("version") == version and entry.get("ok")
                    and out.is_dir()):
                skipped += 1
                results.append({"key": key, "status": "skipped"})
                continue
            if args.dry_run:
                results.append({"key": key, "status": "planned"})
                continue
            try:
                report, validation = convert_one(source, out, templates, shared,
                                                 known)
                ok = validation["ok"] and "error" not in report
                manifest[key] = {"stamp": stamp, "version": version, "ok": ok,
                                 "converted_at": datetime.now(timezone.utc).isoformat(),
                                 "report": report, "validation": validation}
                results.append({"key": key, "status": "converted" if ok else "invalid",
                                "report": report, "validation": validation})
                if ok:
                    converted += 1
                else:
                    invalid += 1
            except Exception as exc:  # keep converting other locations
                errors += 1
                manifest[key] = {"stamp": stamp, "version": version, "ok": False,
                                 "error": f"{type(exc).__name__}: {exc}"}
                results.append({"key": key, "status": "error",
                                "error": f"{type(exc).__name__}: {exc}"})
            # Make archives produced by this item visible to later validations,
            # avoiding order-dependent false "unresolved MASFile" for cross-track refs.
            if out.is_dir():
                known.update(p.name.lower() for p in out.rglob("*.gtr")
                             if p.is_file())
            _atomic_write_json(manifest_path, manifest)

        # Post-pass: reclassify items invalid only for MASFile refs that became
        # known after their validation (cross-track/order-dependent false positives).
        if not args.dry_run:
            invalid, converted = _postpass_cross_track_masfiles(
                results, manifest, known, invalid, converted)
            _atomic_write_json(manifest_path, manifest)

        deltas = _run_deltas(prior, results)
        regressions = [key for key, delta in deltas.items()
                       if not delta.get("new_item") and any(delta.values())]
        summary = {"source": str(source_root), "target": str(target),
                   "version": version[:16], "pipeline_modules": modules,
                   "items": len(items), "converted": converted, "skipped": skipped,
                   "invalid": invalid, "errors": errors,
                   "duration_s": round(time.time() - started, 1),
                   "run_delta": {
                       "items_with_new_problems": len(regressions),
                       "new_items": sum(1 for d in deltas.values() if d.get("new_item")),
                       "new_unresolved_refs": sum(len(d.get("unresolved_refs", []))
                                                  for d in deltas.values()),
                       "new_validation_errors": sum(len(d.get("validation_errors", []))
                                                    for d in deltas.values()),
                       "new_failed_meshes": sum(len(d.get("failed_meshes", []))
                                                for d in deltas.values()),
                       "regressed_items": regressions,
                   }}
        if not args.dry_run:
            _atomic_write_json(report_path, {"summary": summary, "results": results,
                                             "run_deltas": deltas})
        print(json.dumps(summary, indent=2))
        return 0 if invalid == 0 and errors == 0 else 1
    except (OSError, json.JSONDecodeError) as exc:
        print(f"rf1_whole_game: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
