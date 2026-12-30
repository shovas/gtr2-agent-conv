#!/usr/bin/env python3
"""Assemble a RaceRoom track layout into a GTR2-style loose-file track tree.

RaceRoom keeps its track content loose (thousands of JCA GMTs plus textures)
and references it from a JCA-wrapped ``.trk`` through ``SearchPath`` entries
(no ``MASFile`` lines). This tool:

* converts every loose GMT of the location with ``raceroom_to_gtr2`` and
  writes it at the same relative path (GTR2 finds loose files via SearchPath);
* carries textures and other media unchanged;
* decrypts the JCA-wrapped text configs (``.trk/.gdb/.cam/.aiw/.grd/.cin``)
  and rewrites the layout AIW to SimBin conventions;
* omits source ``.hat`` caches (the shipped RaceRoom HATs are ``ver008``
  caches with no same-layout stock GTR2 signature; let GTR2 regenerate the
  HAT from the converted AIW/TRK like the other track converters);
* leaves the TRK's SearchPath structure intact (paths rewritten to be
  relative to the output root).

The TRK references content through ``SearchPath=GAMEDATA\LOCATIONS\<track>\...``
entries, so the output tree is meant to be installed at
``GameData/Locations/<track>`` for those paths to resolve.

Offline structural validation only - not in-game acceptance.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
from collections import defaultdict
from pathlib import Path

import gmt_format
import mas_tool  # noqa: F401  (kept for parity with the other track tools)
import media_tool
import raceroom_to_gtr2
import simbin_text_tool as stt

CONFIG_SUFFIXES = (".trk", ".gdb", ".cam", ".aiw", ".grd", ".cin", ".ani")


def _ensure_trailing_newline(data: bytes) -> bytes:
    """Ensure SimBin text configs end with ``\\r\\n``.

    ``GTR2.exe`` ``TextFile::NextLine`` (``0x5d9ee0``) returns ``3`` (EOF)
    instead of ``1`` (``}``) when the final line lacks ``0x0a``, causing
    ``AnimationLoader::ParseObject`` (``0x408207``) to infinite-loop after
    ``OnScreen::Init()`` on ``.ani`` files ending with ``}`` without a newline
    (e.g. RaceRoom 2 ``2008_Imola.ani``).
    """
    if data and not data.endswith(b"\n"):
        return data + b"\r\n"
    return data


def _config_bytes(path: Path) -> bytes:
    data = path.read_bytes()
    if data[:4] == b"\x0f\xb1\xff\xff":
        data = media_tool.decrypt_jca_text(data)
    return data


def _ensure_shared_masfiles(data: bytes,
                            names: list[str] | tuple[str, ...]) -> tuple[bytes, list[str]]:
    """Mount stock GTR2 shared archives where a loose RaceRoom TRK omits MASFile.

    RaceRoom tracks ship loose files and no MASFile lines.  GTR2 needs:
    * ``Misc.gtr`` for animated texture frames such as ``ptlit.tga``
      (``PTLIT00.DDS``..``PTLIT04.DDS``);
    * the GDB-region sky archive (``Skies_Central.gtr`` here) for the TRK's
      stock skybox child meshes (``day.gmt``/``night.gmt``/``sun*.gmt``/
      ``moon*.gmt``), which otherwise fail with
      ``CUBE error loading TRK ... Error loading mesh file DAY.GMT``.
    """
    text = data.decode("latin-1")
    lines = text.replace("\r\n", "\n").splitlines()
    insert_at = None
    for i, line in enumerate(lines):
        if re.match(r"(?i)^\s*(?:MASFile|SearchPath)\s*=", line):
            insert_at = i + 1
    if insert_at is None:
        insert_at = 1 if lines else 0
    added: list[str] = []
    for name in names:
        if re.search(r"(?im)^\s*MASFile\s*=\s*" + re.escape(name) + r"\s*$",
                     text):
            continue
        lines.insert(insert_at, f"MASFile={name}")
        insert_at += 1
        added.append(name)
    if not added:
        return data, []
    return ("\r\n".join(lines) + "\r\n").encode("latin-1"), added


def _layout_gdb_region(layout: Path) -> str:
    """Region token from the layout GDB (RaceRoom wraps GDBs with JCA)."""
    for gdb in sorted(list(layout.glob("*.gdb")) + list(layout.glob("*.GDB"))):
        try:
            text = _config_bytes(gdb).decode("latin-1", errors="replace")
        except OSError:
            continue
        match = re.search(r"(?im)^\s*Region\s*=\s*(\w+)", text)
        if match:
            return match.group(1)
    return ""


def _stock_sky_archive(region: str) -> str:
    mapping = {
        "central": "Skies_Central.gtr",
        "north": "Skies_North.gtr",
        "south": "Skies_South.gtr",
    }
    return mapping.get((region or "").strip().lower(), "Skies_Central.gtr")


def _selected_texture_archive_dir(target: Path, layout_dir: Path,
                                  location_name: str) -> Path:
    """Choose an existing location directory searched by every selected TRK."""
    trks = sorted(layout_dir.glob("*.trk")) + sorted(layout_dir.glob("*.TRK"))
    if not trks:
        raise ValueError(f"selected layout has no TRK: {layout_dir}")
    paths_by_trk = []
    for trk in trks:
        text = trk.read_text(encoding="latin-1", errors="replace")
        paths = re.findall(r"(?im)^\s*SearchPath\s*=\s*([^\r\n]+)", text)
        paths_by_trk.append({
            p.strip().strip('"').replace("/", "\\").rstrip("\\").casefold()
            for p in paths})
    for relative in ("Textures", ""):
        candidates = ([p for p in target.iterdir()
                       if p.is_dir() and p.name.casefold() == relative.casefold()]
                      if relative else [target])
        for candidate in candidates:
            expected = f"gamedata\\locations\\{location_name}"
            if relative:
                expected += f"\\{candidate.name}"
            if all(expected.casefold() in paths for paths in paths_by_trk):
                return candidate
    raise ValueError(
        f"selected layout does not search location root or Textures: {layout_dir}")


def _selected_loose_gmts(target: Path, layout_dir: Path,
                         location_name: str) -> tuple[dict[str, Path], set[str]]:
    """Resolve selected TRK mesh names in SearchPath order, refusing conflicts."""
    import track_material_closure as tmc

    trks = sorted(list(layout_dir.glob("*.trk")) + list(layout_dir.glob("*.TRK")))
    found: dict[str, Path] = {}
    conflicts: set[str] = set()
    files_by_dir: dict[Path, dict[str, list[Path]]] = {}
    prefix = f"gamedata\\locations\\{location_name}".casefold()
    for trk in trks:
        text = trk.read_text(encoding="latin-1", errors="replace")
        refs = tmc._trk_mesh_refs(text)
        dirs: list[Path] = []
        for value in re.findall(r"(?im)^\s*SearchPath\s*=\s*([^\r\n]+)", text):
            token = value.strip().strip('"').replace("/", "\\").rstrip("\\")
            folded = token.casefold()
            if folded != prefix and not folded.startswith(prefix + "\\"):
                continue
            parts = token[len(prefix):].strip("\\").split("\\")
            directory = target
            for part in parts if parts != [""] else []:
                if part in (".", "..") or not directory.is_dir():
                    directory = None
                    break
                matches = [p for p in directory.iterdir()
                           if p.is_dir() and p.name.casefold() == part.casefold()]
                if len(matches) != 1:
                    directory = None
                    break
                directory = matches[0]
            if directory is not None and directory.is_dir():
                dirs.append(directory)
        for ref in refs:
            resolved = None
            for directory in dirs:
                if directory not in files_by_dir:
                    index: dict[str, list[Path]] = defaultdict(list)
                    for path in directory.iterdir():
                        if path.is_file():
                            index[path.name.casefold()].append(path)
                    files_by_dir[directory] = index
                matches = files_by_dir[directory].get(ref, [])
                if len(matches) > 1:
                    conflicts.add(ref)
                    break
                if matches:
                    resolved = matches[0]
                    break
            if resolved is not None:
                if ref in found and found[ref] != resolved:
                    conflicts.add(ref)
                else:
                    found[ref] = resolved
    for ref in conflicts:
        found.pop(ref, None)
    return found, conflicts


def bridge_same_stem_dds(location: Path, layout_dir: Path,
                         target: Path) -> dict:
    """Opt-in RaceRoom1 TGA-field bridge to unique, mounted source DDS bytes."""
    location, layout_dir, target = map(Path, (location, layout_dir, target))
    report = {"version": 1, "remapped_fields": [], "refusals": [],
              "gmts_changed": 0, "no_fabricated_bytes": True}

    def refuse(reason: str, **context) -> None:
        report["refusals"].append({"reason": reason, **context})

    try:
        texture_dir = _selected_texture_archive_dir(target, layout_dir, location.name)
    except ValueError:
        refuse("texture_searchpath_missing")
        return report
    if texture_dir.parent != target or texture_dir.name.casefold() != "textures":
        refuse("texture_searchpath_missing")
        return report
    source_index: dict[str, list[Path]] = defaultdict(list)
    for path in location.rglob("*"):
        if path.is_file() and path.suffix.casefold() == ".dds":
            source_index[path.stem.casefold()].append(path)
    gmts, conflicts = _selected_loose_gmts(target, layout_dir, location.name)
    for ref in sorted(conflicts):
        refuse("ambiguous_gmt_mount", gmt=ref)

    candidate_cache: dict[str, tuple[str, dict | None]] = {}
    for ref, gmt_path in sorted(gmts.items()):
        if gmt_path.suffix.casefold() != ".gmt":
            continue
        data = gmt_path.read_bytes()
        try:
            if data[8:24] != gmt_format.GMT_MAGIC:
                raise ValueError("not a new-layout GMT")
            obj_off = struct.unpack_from("<I", data, 0)[0]
            if obj_off < 0x174 or obj_off + 8 > len(data):
                raise ValueError("invalid material table offset")
            tail = data[obj_off:]
            count = struct.unpack_from("<I", tail, 4)[0]
            if not 0 < count <= 4096:
                raise ValueError("invalid material count")
            starts = gmt_format._sequential_material_starts(tail, count)
            if starts is None:
                raise ValueError("ambiguous material boundaries")
            materials = gmt_format.parse_gmt(gmt_path.name, data).materials
            if len(materials) != count:
                raise ValueError("material count mismatch")
        except (ValueError, struct.error) as exc:
            refuse("material_table_ambiguous", gmt=ref, detail=str(exc))
            continue
        out = bytearray(data)
        field_reports = []
        for material, start in zip(materials, starts):
            declared = struct.unpack_from(
                "<I", material.raw, gmt_format.MATERIAL_TEXCOUNT_OFF)[0]
            records = gmt_format.material_texture_records(material)
            if len(records) != declared:
                refuse("texture_records_incomplete", gmt=ref,
                       material=material.name)
                continue
            for rec in records:
                old = rec["name"]
                if Path(old).suffix.casefold() != ".tga":
                    continue
                context = {"gmt": ref, "material": material.name,
                           "slot": rec["slot"], "from": old}
                stem = Path(old).stem.casefold()
                if stem not in candidate_cache:
                    sources = source_index.get(stem, [])
                    if not sources:
                        candidate_cache[stem] = ("source_dds_absent", None)
                    elif len(sources) != 1:
                        candidate_cache[stem] = ("source_stem_ambiguous", None)
                    else:
                        source = sources[0]
                        try:
                            rel = source.relative_to(location)
                            output = target / rel
                            if output.parent != texture_dir:
                                raise ValueError("output_dds_not_on_texture_searchpath")
                            raw = source.read_bytes()
                            decoded = (media_tool.decrypt_jca_bytes(raw, key_name="volvo")
                                       if raw[:4] == b"\x0f\xb1\xff\xff" else raw)
                            if not decoded.startswith(b"DDS "):
                                candidate_cache[stem] = ("source_dds_magic_invalid", None)
                            elif not output.is_file():
                                candidate_cache[stem] = ("output_dds_absent", None)
                            else:
                                output_bytes = output.read_bytes()
                                if decoded != output_bytes:
                                    candidate_cache[stem] = (
                                        "output_dds_payload_mismatch", None)
                                else:
                                    candidate_cache[stem] = ("ok", {
                                        "source": str(rel),
                                        "output": str(output.relative_to(target)),
                                        "source_raw_sha256": hashlib.sha256(raw).hexdigest(),
                                        "source_decoded_sha256": hashlib.sha256(decoded).hexdigest(),
                                        "output_sha256": hashlib.sha256(output_bytes).hexdigest(),
                                        "to": output.name,
                                    })
                        except OSError:
                            candidate_cache[stem] = ("source_or_output_read_error", None)
                        except ValueError as exc:
                            candidate_cache[stem] = (str(exc), None)
                        except Exception:
                            candidate_cache[stem] = ("source_dds_decode_error", None)
                reason, info = candidate_cache[stem]
                if info is None:
                    refuse(reason, **context)
                    continue
                try:
                    target_name = info["to"].encode("ascii")
                except UnicodeEncodeError:
                    refuse("target_field_non_ascii", **context)
                    continue
                if len(target_name) > 63:
                    refuse("target_field_too_long", **context)
                    continue
                field_off = obj_off + start + rec["field_offset"]
                field = data[field_off:field_off + 64]
                if (len(field) != 64 or b"\0" not in field
                        or field.split(b"\0", 1)[0] != old.encode("latin-1")):
                    refuse("texture_field_not_exact", **context)
                    continue
                out[field_off:field_off + 64] = target_name + b"\0" * (64 - len(target_name))
                field_reports.append({**context, **info, "field_offset": field_off})
        if field_reports:
            patched = bytes(out)
            gmt_path.write_bytes(patched)
            before_hash = hashlib.sha256(data).hexdigest()
            after_hash = hashlib.sha256(patched).hexdigest()
            for item in field_reports:
                item["gmt_sha256_before"] = before_hash
                item["gmt_sha256_after"] = after_hash
            report["remapped_fields"].extend(field_reports)
            report["gmts_changed"] += 1
    return report


def build(location: str | Path, layout: str | Path, target: str | Path,
          limit: int = 0, jobs: int = 1,
          sky_archive: str | None = None,
          exact_source_only: bool = False,
          same_stem_dds: bool = False) -> dict:
    """Convert one RaceRoom location into ``target`` keeping relative paths.

    ``jobs > 1`` converts the GMTs in a bounded process pool (the same worker
    design as :func:`raceroom_to_gtr2.convert_tree`); the parent writes them.
    """
    location = Path(location)
    layout = Path(layout)
    target = Path(target)
    if same_stem_dds and not exact_source_only:
        raise ValueError("same_stem_dds requires exact_source_only")
    if (same_stem_dds and
            (location.parent.name.casefold() != "locations" or
             location.parent.parent.parent.name.casefold() != "raceroomthegame")):
        raise ValueError("same_stem_dds requires a RaceRoom The Game location")
    target.mkdir(parents=True, exist_ok=True)
    template = raceroom_to_gtr2.DEFAULT_TEMPLATE.read_bytes()
    gmt_format.parse_gmt("template.gmt", data=template)
    report = {"location": location.name, "layout": layout.name,
              "gmt_converted": 0, "gmt_failed": 0, "copied": 0,
              "configs": [], "source_hats_omitted": [], "errors": [],
              "exact_source_only": exact_source_only,
              "same_stem_dds": same_stem_dds}
    region = _layout_gdb_region(layout)
    selected_sky = sky_archive or _stock_sky_archive(region)
    shared_mas_names = ["Misc.gtr", selected_sky]
    report["gdb_region"] = region
    report["stock_shared_mas"] = shared_mas_names
    files = [p for p in sorted(location.rglob("*")) if p.is_file()]
    gmt_paths = [p for p in files if p.suffix.lower() == ".gmt"]
    if limit:
        gmt_paths = gmt_paths[:limit]
    converted: dict[Path, bytes | None] = {}
    if jobs > 1 and len(gmt_paths) > 1:
        import os
        from concurrent.futures import ProcessPoolExecutor
        tasks = [(str(p.relative_to(location)), str(p)) for p in gmt_paths]
        workers = max(1, min(jobs, os.cpu_count() or 1, 4))
        with ProcessPoolExecutor(max_workers=workers,
                                 initializer=raceroom_to_gtr2._init_worker,
                                 initargs=(template,)) as pool:
            for rel, out, action in pool.map(raceroom_to_gtr2._convert_one, tasks):
                converted[location / rel] = out
                if out is None:
                    report["gmt_failed"] += 1
                    report["errors"].append(f"{rel}: {action}"[:160])
    for path in files:
        rel = path.relative_to(location)
        suffix = path.suffix.lower()
        destination = target / rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        if suffix == ".gmt":
            if limit and path not in gmt_paths:
                continue
            if converted:
                out = converted.get(path)
                if out is None:
                    continue
                destination.write_bytes(out)
                report["gmt_converted"] += 1
                continue
            try:
                dec = raceroom_to_gtr2.decrypt_gmt(path.read_bytes())
                out = None
                if dec is not None:
                    out, _action = raceroom_to_gtr2.convert_bytes(dec, template)
                if out is None:
                    report["gmt_failed"] += 1
                    continue
                destination.write_bytes(out)
                report["gmt_converted"] += 1
            except Exception as exc:  # keep going; classify instead of crashing
                report["gmt_failed"] += 1
                report["errors"].append(f"{rel}: {type(exc).__name__}: {exc}"[:160])
        elif suffix == ".hat":
            report["source_hats_omitted"].append(str(rel))
            continue
        elif suffix in CONFIG_SUFFIXES:
            data = _config_bytes(path)
            if suffix == ".aiw":
                data = stt.aiw_for_simbin(data.decode("latin-1")).encode("latin-1")
            elif suffix == ".gdb":
                # Match GTR2's stock-key/filter/naming rules: foreign GDBs can
                # enter a session but leave monitor slots unpopulated (static
                # 0x51d61f) without the stock key/block set.
                import track_to_gtr2
                data, old_block = track_to_gtr2._rewrite_gdb_block_name(
                    data, path.stem)
                if old_block is not None and old_block != path.stem:
                    report.setdefault("gdb_block_renamed", []).append(
                        {"from": old_block, "to": path.stem})
                data, gdb_info = track_to_gtr2._complete_gdb_for_gtr2(
                    data, path.stem)
                if gdb_info:
                    report["gdb_normalized"] = gdb_info
            elif suffix == ".trk":
                data, added = _ensure_shared_masfiles(
                    data, shared_mas_names)
                if added:
                    report.setdefault("shared_mas_added", []).append(str(rel))
                    report["shared_mas_files_added"] = added
            data = _ensure_trailing_newline(data)
            destination.write_bytes(data)
            report["configs"].append(str(rel))
        else:
            data = path.read_bytes()
            if data[:4] == b"\x0f\xb1\xff\xff":
                # Textures and other media are JCA-wrapped too; GTR2 cannot
                # read the wrapped form, so decrypt them.
                try:
                    # RaceRoom media uses the `volvo` custom key (verified:
                    # DDS payloads decrypt to their DDS magic with it).
                    data = media_tool.decrypt_jca_bytes(data, key_name="volvo")
                    report["media_decrypted"] = report.get("media_decrypted", 0) + 1
                except Exception as exc:
                    report["errors"].append(
                        f"{rel}: jca decrypt failed: {type(exc).__name__}: {exc}"[:160])
            destination.write_bytes(data)
            report["copied"] += 1
    if exact_source_only:
        # A location can reference exact assets in RaceRoom's sibling shared
        # tree. Keep lookup within this source product's Locations tree and
        # delegate ambiguity, JCA decoding and byte provenance to the shared
        # resolver. Put the archive on an explicit selected-TRK SearchPath,
        # then mount it from only that layout; sibling TRKs stay untouched.
        # Exact-only mode never applies aliases or field remaps.
        import track_material_closure
        selected_target = target / layout.relative_to(location)
        archive_dir = _selected_texture_archive_dir(
            target, selected_target, location.name)
        report["exact_texture_resolution"] = (
            track_material_closure.resolve_package_active_textures(
                archive_dir, [location.parent], content_dir=target,
                mounted_shared_from=selected_target,
                gmt_precedence_from=selected_target,
                trk_refs=track_material_closure._package_trk_refs(selected_target),
                source_media_key="volvo", exact_source_only=True))
        resolution = report["exact_texture_resolution"]
        if resolution.get("added_members"):
            archive = Path(resolution["target_archive"])
            if archive.parent != archive_dir:
                raise ValueError(f"resolved archive is outside searched directory: {archive}")
            changed = track_material_closure._append_trk_masfile(
                selected_target, archive.name)
            resolution["trk_changed"] = sorted(set(
                resolution.get("trk_changed", []) + changed))
    if same_stem_dds:
        selected_target = target / layout.relative_to(location)
        report["same_stem_dds_resolution"] = bridge_same_stem_dds(
            location, selected_target, target)
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("location", help="RaceRoom location directory (read-only)")
    ap.add_argument("layout", help="layout directory holding the .trk")
    ap.add_argument("target", help="writable output directory")
    ap.add_argument("--limit", type=int, default=0,
                    help="max GMTs converted (0 = all)")
    ap.add_argument("--jobs", type=int, default=1,
                    help="parallel GMT workers (1 = serial, max 4)")
    ap.add_argument("--sky-archive", default=None,
                    help="override stock sky MAS (e.g. Skies_South.gtr)")
    ap.add_argument("--exact-source-only", action="store_true",
                    help="add only unambiguous exact RaceRoom source textures")
    ap.add_argument("--same-stem-dds", action="store_true",
                    help="RaceRoom1-only opt-in TGA field bridge (requires --exact-source-only)")
    ap.add_argument("--report", default=None, help="write the JSON report here")
    args = ap.parse_args(argv)
    try:
        report = build(args.location, args.layout, args.target, limit=args.limit,
                       jobs=args.jobs, sky_archive=args.sky_archive,
                       exact_source_only=args.exact_source_only,
                       same_stem_dds=args.same_stem_dds)
    except (OSError, ValueError) as exc:
        print(f"raceroom_track_to_gtr2: {exc}", file=sys.stderr)
        return 2
    if args.report:
        Path(args.report).write_text(json.dumps(report, indent=2))
    summary = (f"gmt_converted={report['gmt_converted']} "
               f"gmt_failed={report['gmt_failed']} copied={report['copied']} "
               f"configs={len(report['configs'])} "
               f"hats_omitted={len(report['source_hats_omitted'])} "
               f"errors={len(report['errors'])}")
    if args.exact_source_only:
        resolved = (report.get("exact_texture_resolution") or {}).get(
            "resolved", [])
        summary += f" exact_textures={len(resolved)}"
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
