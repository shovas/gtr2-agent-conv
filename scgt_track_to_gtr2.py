#!/usr/bin/env python3
"""Bounded Sports Car GT archive-only track package conversion.

Sports Car GT stores each track layout in ``dat/Scene.mas`` as a ``CUBEASF``
``.SCN`` scene plus old-format ``.AIW`` metadata, while geometry lives in
type-2 ``Mas/*.mas`` archives as world-space ``.VRL`` meshes and texture
archives hold ``.BMP`` members.  This converter emits a GTR2-style loose package
without copying game data into git or inventing missing track semantics:

* resolves the SCN's ``DBMASFile`` archives case-insensitively in ``Mas/`` /
  ``patch/`` (shared archives such as CDB/CMAPS/FONT/PATCH are skipped by
  default and can be opted in with ``--include-shared``);
* converts layout-local VRL archives to GTR2 ``.gtr`` archives with
  ``track_to_gtr2.convert_mas`` (world-space VRL geometry -> GMT, BMPs copied);
* adapts the old ``CUBEASF`` SCN to a GTR2 TRK: ``DBMASFile`` -> ``MASFile``
  (only converted archives), ``ObjFile`` -> ``MeshFile`` (``.vrl`` -> ``.gmt``),
  adds GTR2 SearchPath lines, maps explicit ``CollTarget``/``HatTarget`` flags
  or the old ``Response=Vehicle,Terrain`` tracks to ``CollTarget/HATTarget``,
  and skips instances whose transforms are non-zero (corpus: 4/68,773
  instances, all non-rendered ``xpitin`` markers with 180-degree yaw; no track
  geometry carries a non-identity transform);
* writes GTR2 GDB metadata synthesized only from explicit SCN comments via
  ``scgt_scene.synthesize_gdb_from_scn``;
* leaves the old SCGT AIW schema explicitly unimplemented/blocked (slot-based
  ``AVPos``/``AVPitPos`` records plus old-format waypoint fields/sections have no
  proven GTR2 mapping yet) and records exact blockers instead of fabricating
  GRID/PITS/TELEPORT/waypoint values.

Offline structural validation only - not in-game acceptance.
"""
from __future__ import annotations

import argparse
import json
import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import mas_tool  # noqa: E402
import scgt_scene  # noqa: E402
import track_to_gtr2  # noqa: E402

SHARED_ARCHIVES = frozenset({"cdb.mas", "cmaps.mas", "font.mas", "patch.mas"})
_TRUE_VALUES = frozenset({"true", "yes", "1"})
_SHARED_SCGT_FLGA_ARCHIVES = (
    "ATLNMAP.MAS", "CHTAMAP.MAS", "DONIMAP.MAS", "LIMEMAP.MAS",
    "Mospmap.mas", "Nortmap.mas", "SARDMAP.MAS", "SECAMAP.MAS",
)
_SHARED_SCGT_FLGA_SHA256 = (
    "bcc184452a6e9c0c93630fa6ef6860106d90da2df0d0cdbd03e9c17931916cbe")
_SHARED_SCGT_FLGA_TARGET_MAPS = frozenset({"octamap.mas", "sebamap.mas"})
_DROP_LINE_RE = re.compile(
    r"(?i)^\s*(DataBase\w*|TexMap\w*|FontFile|IncludeFile)\s*=")


def _ship_vrl_template_textures(target: Path) -> list[str]:
    """Copy textures referenced by the VRL template into the package.

    The VRL template material (``track_to_gtr2._gtr2_track_template``)
    references RMBLA.TGA; GTR2 searches loose files in the track folder, so a
    loose copy keeps converted VRL meshes loadable without shipping a whole
    stock archive.
    """
    from corpus_paths import CORPUS_ROOT
    shipped: list[str] = []
    archive = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
               / "Anderstorp" / "Anderstorpmap.gtr")
    if not archive.is_file():
        return shipped
    _mtype, entries = mas_tool.read_archive(archive)
    for entry in entries:
        if entry.name.upper() in ("RMBLA.DDS", "RMBLA.TGA") and entry.data is not None:
            target.mkdir(parents=True, exist_ok=True)
            (target / entry.name.upper()).write_bytes(entry.data)
            shipped.append(entry.name.upper())
    return shipped


def _verified_shared_scgt_flga_bmp(scgt_root: Path) -> bytes | None:
    """Return the BMP if all measured shared SCGT FLGA sources still match.

    Eight unrelated SCGT map archives carry the same 1,552-byte raw FLGA
    payload.  Only use it as a shared dependency when every provenance source
    is present and the bytes still match the corpus-verified digest.
    """
    from corpus_paths import CORPUS_ROOT
    root = Path(scgt_root)
    expected_root = CORPUS_ROOT / "SportsCarGtUsa"
    if root.resolve() != expected_root.resolve():
        return None
    payloads = []
    first_source = None
    first_entry = None
    for archive_name in _SHARED_SCGT_FLGA_ARCHIVES:
        source = _ci_mas_path(root, archive_name)
        if source is None:
            return None
        _kind, entries = mas_tool.read_archive(source)
        matches = [entry for entry in entries
                   if Path(entry.name.replace("\\", "/")).name.upper()
                   == "FLGA.BMP" and entry.data is not None]
        if len(matches) != 1:
            return None
        entry = matches[0]
        if hashlib.sha256(entry.data).hexdigest() != _SHARED_SCGT_FLGA_SHA256:
            return None
        payloads.append(entry.data)
        if first_source is None:
            first_source, first_entry = source, entry
    if not payloads or any(data != payloads[0] for data in payloads[1:]):
        return None
    bmp = track_to_gtr2._decode_archive_bmp_member(first_source, first_entry)
    return bmp if bmp.startswith(b"BM") else None


def _ship_verified_shared_scgt_flga(scgt_root: Path, source_archive: Path,
                                    target_archive: Path) -> list[str]:
    """Add the proven shared FLGA bitmap to an OCT/SEB map archive only."""
    if source_archive.name.lower() not in _SHARED_SCGT_FLGA_TARGET_MAPS:
        return []
    bmp = _verified_shared_scgt_flga_bmp(scgt_root)
    if bmp is None or not target_archive.is_file():
        return []
    kind, entries = mas_tool.read_archive(target_archive)
    names = {Path(entry.name.replace("\\", "/")).name.lower()
             for entry in entries}
    if "flga.bmp" in names:
        return []
    entries.append(mas_tool.Entry(
        name="FLGA.BMP", offset=0, size=len(bmp), zsize=0, type=18,
        data=bmp))
    mas_tool.write_archive(target_archive, entries, mas_type=kind)
    return ["FLGA.BMP"]


def _ci_mas_path(root: Path, filename: str) -> Path | None:
    """Resolve a MAS filename case-insensitively under Mas/ then patch/."""
    base = Path(filename.replace("\\", "/")).name
    for sub in ("Mas", "patch", "dat"):
        directory = root / sub
        if not directory.is_dir():
            continue
        for candidate in directory.iterdir():
            if candidate.is_file() and candidate.name.lower() == base.lower():
                return candidate
    return None


def _bool_attr(raw: str | None) -> bool | None:
    if raw is None:
        return None
    value = raw.strip().strip('"').lower()
    if value in _TRUE_VALUES:
        return True
    if value in ("false", "no", "0"):
        return False
    return None


def _parse_response(raw: str | None) -> str | None:
    if not raw:
        return None
    return raw.split("//", 1)[0].strip()


_GTR2_TRK_DEFAULTS = """\r
//-------------------------------------------------------\r
\r
GroupMethod=Dynamic\r
AmbientColor=(125,125,130)\r
\r
FogMode=LINEAR FogIn=(0.00) FogOut=(3000.00) FogDensity=(0.01) FogColor=(120,115,110)\r
\r
Light=FDirect01\r
{\r
 Type=Directional Dir=(0.338743,-0.883505,-0.323532) Color=(255, 255,255)\r
}\r
"""



def _normalize_trk_view(trk_text: str) -> tuple[str, bool]:
    """Replace old SCGT-style View blocks with a GTR2-compatible main view.

    SCGT TRKs use BGClear/ViewFPD/ViewBPD/DepthCue keys and no ClipPlanes;
    GTR2 stock tracks use Clear/Color/Size/Center/FOV/ClipPlanes. Missing
    ClipPlanes can leave the scene clipped/black. Preserve FOV when present.
    Drops old-style extra view blocks (rearview/camera views) that lack
    ClipPlanes; GTR2 uses the main view + in-game camera.
    """
    if re.search(r"(?im)^\s*ClipPlanes\s*=", trk_text):
        return trk_text, False
    if not re.search(r"(?im)^\s*(?:ViewFPD|BGClear|DepthCueIn)\s*=", trk_text):
        return trk_text, False
    newline = "\r\n" if "\r\n" in trk_text else "\n"
    # Capture FOV from first old-style view block.
    fov_m = re.search(r"(?i)ViewFOV\s*=\s*(\([^\)]+\))", trk_text)
    fov = fov_m.group(1) if fov_m else "(77.75, 62.50)"
    repl = newline.join([
        "View=mainview",
        "{",
        "  Clear=True",
        "  Color=(0, 0, 0)",
        "  Size=(1.00, 1.00) Center=(0.5, 0.5)",
        f"  FOV={fov}",
        "  ClipPlanes=(0.50, 3000.00)",
        "  View=rearview",
        "  {",
        "    Clear=True",
        "    Color=(0, 0, 0)",
        "    Size=(512.00, 64.00) Center=(256.00, 32.00)",
        f"    FOV={fov}",
        "    ClipPlanes=(0.50, 300.00)",
        "  }",
        "}",
    ]) + newline

    def _block_span(text, pos):
        depth = 0
        for i in range(pos, len(text)):
            if text[i] == '{':
                depth += 1
            elif text[i] == '}':
                depth -= 1
                if depth == 0:
                    j = i + 1
                    while j < len(text) and text[j] in '\r\n':
                        j += 1
                    return j
        return None

    out = trk_text
    # Replace first mainview block.
    m = re.search(r"(?im)^View\s*=\s*mainview\s*\{", out)
    if not m:
        return trk_text, False
    brace = out.find('{', m.start())
    end = _block_span(out, brace)
    if end is None:
        return trk_text, False
    out = out[:m.start()] + repl + out[end:]
    # Remove remaining old-style view blocks lacking ClipPlanes.
    pos = 0
    while True:
        m = re.search(r"(?im)^View\s*=\s*\S+\s*\{", out[pos:])
        if not m:
            break
        abs_m = pos + m.start()
        brace = out.find('{', abs_m)
        end = _block_span(out, brace)
        if end is None:
            pos = abs_m + 1
            continue
        block = out[abs_m:end]
        if ('ClipPlanes' not in block and
                re.search(r"(?i)(ViewFPD|BGClear|DepthCueIn)", block)):
            out = out[:abs_m] + out[end:]
            pos = abs_m
        else:
            pos = end
    return out, True


def _ensure_gtr2_trk_defaults(trk_text: str) -> tuple[str, dict]:
    """Add minimal GTR2 lighting/group defaults when an adapted SCGT TRK lacks them.

    SCGT TRKs carry old-style View/Fog lines and no AmbientColor/Light, which
    can leave converted tracks near-black. Only missing defaults are inserted;
    existing values are preserved.
    """
    stats = {"ambient_added": False, "light_added": False,
             "groupmethod_added": False, "fogmode_added": False}
    out = trk_text
    newline = "\r\n" if "\r\n" in out else "\n"
    defaults = _GTR2_TRK_DEFAULTS.replace("\r\n", newline)
    insert = ""
    if not re.search(r"(?im)^\s*GroupMethod\s*=", out):
        insert += f"GroupMethod=Dynamic{newline}"
        stats["groupmethod_added"] = True
    if not re.search(r"(?im)^\s*AmbientColor\s*=", out):
        insert += f"AmbientColor=(125,125,130){newline}"
        stats["ambient_added"] = True
    if not re.search(r"(?im)^\s*FogMode\s*=", out) and not re.search(r"(?im)^\s*FogIn\s*=", out):
        insert += (f"FogMode=LINEAR FogIn=(0.00) FogOut=(3000.00) "
                   f"FogDensity=(0.01) FogColor=(120,115,110){newline}")
        stats["fogmode_added"] = True
    if not re.search(r"(?im)^\s*Light\s*=", out):
        insert += (f"{newline}Light=FDirect01{newline}{{{newline}"
                   f" Type=Directional Dir=(0.338743,-0.883505,-0.323532) Color=(255, 255,255){newline}"
                   f"}}{newline}")
        stats["light_added"] = True
    if insert:
        # Insert before the first Instance= block (after header/view/fog).
        m2 = re.search(r"(?im)^Instance\s*=", out)
        if m2:
            out = out[:m2.start()] + insert + newline + out[m2.start():]
        else:
            out = out + newline + insert
    return out, stats


def _instance_block_lines(block_lines: list[str],
                          converted_members: dict[str, str],
                          stats: dict) -> list[str] | None:
    text = "".join(line.split("//", 1)[0].rstrip() + "\n"
                   for line in block_lines)
    name_match = re.search(r"(?mi)^\s*Instance\s*=\s*(\S+)", text)
    name = name_match.group(1) if name_match else "instance"
    obj_match = re.search(r"(?mi)\bObjFile\s*=\s*([^\s]+)", text)
    if not obj_match:
        stats["instances_without_objfile"] += 1
        return None
    objfile = obj_match.group(1).strip().strip('"')
    stem = Path(objfile.replace("\\", "/")).stem.lower()
    target_name = converted_members.get(stem)
    if target_name is None:
        stats["instances_omitted_unresolved_objfile"] += 1
        stats["omitted_objfiles"][Path(objfile).name.lower()] = (
            stats["omitted_objfiles"].get(Path(objfile).name.lower(), 0) + 1)
        return None
    start_raw = re.search(r"(?mi)\bInsStart\s*=\s*\(([^)]*)\)", text)
    orient_raw = re.search(r"(?mi)\bInsOrient\s*=\s*\(([^)]*)\)", text)
    for value in (start_raw, orient_raw):
        if value is None:
            continue
        nums = [float(x) for x in re.findall(
            r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", value.group(1))]
        if any(abs(x) > 1e-9 for x in nums):
            stats["instances_skipped_nonzero_transform"] += 1
            return None
    response_match = re.search(r"(?mi)^\s*Response\s*=\s*(.+?)\s*$", text)
    response = _parse_response(response_match.group(1) if response_match else None)
    coll_raw = re.search(r"(?mi)\bCollTarget\s*=\s*(\w+)", text)
    hat_raw = re.search(r"(?mi)\bHatTarget\s*=\s*(\w+)", text)
    coll = _bool_attr(coll_raw.group(1) if coll_raw else None)
    hat = _bool_attr(hat_raw.group(1) if hat_raw else None)
    terrain = bool(response and "terrain" in response.lower())
    if coll is None:
        coll = True if terrain else False
        stats["colltarget_from_terrain_response" if terrain else
              "colltarget_default_false"] += 1
    elif coll:
        stats["colltarget_explicit_true"] += 1
    else:
        stats["colltarget_explicit_false"] += 1
    if hat is None:
        hat = True if terrain else False
        stats["hattarget_from_terrain_response" if terrain else
              "hattarget_default_false"] += 1
    elif hat:
        stats["hattarget_explicit_true"] += 1
    else:
        stats["hattarget_explicit_false"] += 1
    stats["instances_emitted"] += 1
    out = [f"Instance={name}\n", "{\n",
           f"  MeshFile={target_name} CollTarget={coll} HATTarget={hat}\n"]
    if response:
        out.append(f"  Response={response}\n")
    out.append("}\n")
    return out


def adapt_scn_to_trk(scn_text: str, converted_archives: list[str],
                     converted_members: dict[str, str],
                     track_name: str = "") -> tuple[str, dict]:
    """Rewrite an old SCGT CUBEASF SCN into a GTR2-layout TRK text.

    ``converted_archives`` are output ``.gtr`` basenames; ``converted_members``
    maps lowercase VRL stems to converted ``.gmt`` member names.  Returns the
    rewritten TRK text and a provenance counter dict.
    """
    lines = scn_text.splitlines(keepends=True)
    converted_stems = {Path(a).stem.lower() for a in converted_archives}
    stats = {
        "instances_emitted": 0, "instances_omitted_unresolved_objfile": 0,
        "instances_skipped_nonzero_transform": 0, "instances_without_objfile": 0,
        "omitted_objfiles": {}, "masfile_rewritten": 0, "masfile_dropped": 0,
        "dropped_data_lines": 0, "searchpath_lines_added": 0,
        "colltarget_explicit_true": 0, "colltarget_explicit_false": 0,
        "colltarget_from_terrain_response": 0, "colltarget_default_false": 0,
        "hattarget_explicit_true": 0, "hattarget_explicit_false": 0,
        "hattarget_from_terrain_response": 0, "hattarget_default_false": 0,
    }
    out: list[str] = []
    i = 0
    header_written = False
    search_written = False

    def emit_searchpath(target: list[str]) -> None:
        nonlocal search_written
        if search_written:
            return
        name = track_name or "Track"
        target.append("\n")
        target.append(f"SearchPath=GameData\\Locations\\{name}\n")
        target.append("SearchPath=GameData\\Locations\\Shared\n")
        stats["searchpath_lines_added"] += 2
        search_written = True

    while i < len(lines):
        raw = lines[i]
        code = raw.split("//", 1)[0].strip()
        if not code:
            out.append(raw)
            i += 1
            continue
        if re.match(r"(?i)^Instance\s*=", code):
            block = []
            depth = 0
            started = False
            while i < len(lines):
                line = lines[i]
                c = line.split("//", 1)[0]
                block.append(line)
                opens = c.count("{")
                closes = c.count("}")
                if opens:
                    started = True
                depth += opens - closes
                i += 1
                if started and depth <= 0:
                    break
            rewritten = _instance_block_lines(block, converted_members, stats)
            if rewritten:
                out.extend(rewritten)
            continue
        if not header_written and code.upper() == "CUBEASF":
            out.append("CUBEASF\r\n")
            header_written = True
            emit_searchpath(out)
            i += 1
            continue
        if not header_written and code:
            # Insert standard header if source unexpectedly lacks it.
            out.append("CUBEASF\r\n")
            header_written = True
            emit_searchpath(out)
        mas = re.match(r"(?i)^\s*(?:DB)?MASFile\s*=\s*(.+?)\s*$", code)
        if mas:
            value = mas.group(1).split("//", 1)[0].strip().strip('"')
            stem = Path(value.replace("\\", "/")).stem.lower()
            if stem in converted_stems:
                out.append(f"MASFile={Path(value.replace(chr(92), '/')).stem}.gtr\n")
                stats["masfile_rewritten"] += 1
            else:
                stats["masfile_dropped"] += 1
            i += 1
            continue
        if _DROP_LINE_RE.match(code):
            stats["dropped_data_lines"] += 1
            i += 1
            continue
        if not search_written and re.match(r"(?i)^\s*SearchPath\s*=", code):
            # Old SCNs do not normally carry SearchPath; if they do keep the
            # inserted GTR2 pair and drop the old value.
            i += 1
            continue
        out.append(raw.replace("HatTarget=", "HATTarget="))
        i += 1
    if not header_written:
        prefix = ["CUBEASF\r\n"]
        emit_searchpath(prefix)
        out = prefix + out
    return "".join(out), stats


def _transform_is_nonzero(value: str | None) -> bool:
    if not value:
        return False
    nums = [float(x) for x in re.findall(
        r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", value)]
    return any(abs(x) > 1e-9 for x in nums)


def probe_scene_geometry(scene_mas: str | Path,
                         scgt_root: str | Path) -> dict:
    """Quantify SCN transform and archive-reference readiness for conversion."""
    scene_mas = Path(scene_mas)
    root = Path(scgt_root)
    _mtype, entries = mas_tool.read_archive(scene_mas)
    member_cache: dict[str, set[str] | None] = {}
    resolved_archives: dict[str, str] = {}
    unresolved_archives: set[str] = set()

    def archive_members(mas_name: str) -> set[str] | None:
        key = Path(mas_name).name.lower()
        if key in member_cache:
            return member_cache[key]
        source = _ci_mas_path(root, mas_name)
        if source is None:
            member_cache[key] = None
            unresolved_archives.add(mas_name)
            return None
        resolved_archives[key] = source.name
        _mt, members = mas_tool.read_archive(source, read_data=False)
        names = {e.name.replace("\\", "/").rsplit("/", 1)[-1].lower()
                 for e in members}
        member_cache[key] = names
        return names

    summary = {
        "scene_mas": str(scene_mas),
        "scns": 0, "instances": 0,
        "non_identity_transform_instances": 0,
        "non_identity_transform_samples": [],
        "transform_fields_checked": [
            "InsStart", "InsOrient", "InStart", "InOrient", "Start",
            "Orient", "ObjStart", "ObjOrient"],
        "unique_objfile_refs_per_scn_sum": 0,
        "objfile_refs_missing_in_dbmas": 0,
        "objfile_refs_only_in_shared_archives": 0,
        "scns_with_missing_refs": 0,
        "missing_ref_samples": [],
        "archives_resolved": 0, "archives_missing": [],
    }
    for entry in entries:
        if entry.data is None or Path(entry.name).suffix.lower() != ".scn":
            continue
        parsed = scgt_scene.parse_scn(entry.data, entry.name)
        summary["scns"] += 1
        dbmas = parsed["dbmas_files"]
        for mas_name in dbmas:
            archive_members(mas_name)
        for inst in parsed["instances"]:
            summary["instances"] += 1
            for field, value in inst.get("attrs", {}).items():
                if field in ("insstart", "insorient", "instart", "inorient",
                             "start", "orient", "objstart", "objorient") \
                        and _transform_is_nonzero(value):
                    summary["non_identity_transform_instances"] += 1
                    if len(summary["non_identity_transform_samples"]) < 20:
                        summary["non_identity_transform_samples"].append({
                            "scn": entry.name,
                            "instance": inst.get("name"),
                            "field": field,
                            "value": value,
                            "response": inst.get("attrs", {}).get("response"),
                        })
                    break
        refs = set(parsed["unique_objfiles"])
        summary["unique_objfile_refs_per_scn_sum"] += len(refs)
        local: set[str] = set()
        shared: set[str] = set()
        for mas_name in dbmas:
            names = archive_members(mas_name)
            if not names:
                continue
            hits = refs & names
            if Path(mas_name).name.lower() in SHARED_ARCHIVES:
                shared |= hits
            else:
                local |= hits
        missing = sorted(refs - local - shared)
        if missing:
            summary["objfile_refs_missing_in_dbmas"] += len(missing)
            summary["scns_with_missing_refs"] += 1
            if len(summary["missing_ref_samples"]) < 20:
                summary["missing_ref_samples"].append(
                    {"scn": entry.name, "refs": missing[:10]})
        summary["objfile_refs_only_in_shared_archives"] += len(
            (refs - local) & shared)
    summary["archives_resolved"] = len(resolved_archives)
    summary["archives_missing"] = sorted(unresolved_archives)
    summary["archive_resolution"] = dict(sorted(resolved_archives.items()))
    return summary


_DETAIL_SCN_RE = re.compile(r"^(?P<base>.+?)(?P<level>[1-4])\.scn$", re.I)


def layout_detail_groups(scene_mas: str | Path,
                         detail_level: int = 4) -> dict:
    """Group SCGT SCNs by base name and document trailing 1..4 detail variants.

    SCGT ships four scene files per layout/weather/time variant.  Higher
    trailing digits contain the superset of scene objects and longer LOD/view
    distances (e.g. ATLN4 422 instances vs ATLN1 257; DNLD4 adds billboards;
    ViewBPD rises 300 -> 350).  This returns each group with the selected
    highest-detail scene and explicit per-level evidence, failing loudly if a
    requested level is absent rather than guessing a fallback.
    """
    path = Path(scene_mas)
    _mt, entries = mas_tool.read_archive(path)
    groups: dict[str, dict] = {}
    unmatched: list[str] = []
    for entry in entries:
        if entry.data is None or Path(entry.name).suffix.lower() != ".scn":
            continue
        stem = Path(entry.name.replace("\\", "/")).stem
        match = _DETAIL_SCN_RE.match(entry.name.replace("\\", "/"))
        if not match:
            unmatched.append(entry.name)
            continue
        base = match.group("base")
        level = int(match.group("level"))
        parsed = scgt_scene.parse_scn(entry.data, entry.name)
        text = entry.data.decode("latin-1")
        view_bpd = [float(x) for m in re.finditer(
            r"(?i)\bViewBPD\s*=\s*\(([^)]*)\)", text)
            for x in re.findall(r"[-+]?\d*\.?\d+", m.group(1))]
        lod_out = [float(x) for x in re.findall(
            r"(?i)\bLODOut\s*=\s*\(([^)]*)\)", text)
            for x in re.findall(r"[-+]?\d*\.?\d+", x)]
        group = groups.setdefault(base, {
            "base": base, "metadata": parsed.get("metadata", {}),
            "variants": []})
        group["variants"].append({
            "level": level, "scn": entry.name, "stem": stem,
            "instances": parsed.get("instance_count", 0),
            "objfiles": parsed.get("objfile_count", 0),
            "unique_objfiles": len(parsed.get("unique_objfiles", [])),
            "view_bpd": max(view_bpd) if view_bpd else None,
            "max_lod_out": max(lod_out) if lod_out else None,
        })
    if detail_level not in (1, 2, 3, 4):
        raise ValueError(f"detail_level must be 1..4 (got {detail_level})")
    selected = []
    for base in sorted(groups):
        group = groups[base]
        group["variants"].sort(key=lambda v: v["level"])
        by_level = {v["level"]: v for v in group["variants"]}
        chosen = by_level.get(detail_level)
        if chosen is None:
            raise ValueError(
                f"layout group {base!r} lacks SCN detail level {detail_level}")
        group["selected"] = chosen["scn"]
        group["selected_level"] = detail_level
        selected.append(group)
    return {
        "scene_mas": str(path), "detail_level": detail_level,
        "groups": selected, "group_count": len(selected),
        "variant_count": sum(len(g["variants"]) for g in selected),
        "unmatched_scns": unmatched,
    }


def _resolve_scgt_aiw_name(entries: list, scn_name: str, requested: str,
                           descfile: str | None = None) -> str | None:
    """Resolve a Scene.mas AIW member name for generate-aiw (explicit or auto).

    Auto order: exact SCN stem; SCN ``DescFile`` weather rule (``wet`` in the
    description -> dry/wet ``<3>W.AIW``, else ``<3>D.AIW``) when that member
    exists; unique 3-char prefix. Otherwise None (caller reports a blocker).
    Note the 4th SCN letter is not a reliable rule: ``V`` variants are wet
    night and must map to the W AIW.
    """
    aiw_names = [e.name for e in entries if e.name.lower().endswith('.aiw')]
    if not requested or requested.lower() == 'auto':
        stem = Path(scn_name).stem.upper()
        # Exact stem match (rare).
        for n in aiw_names:
            if Path(n).stem.upper() == stem:
                return n
        prefix = stem[:3]
        by_stem = {Path(n).stem.upper(): n for n in aiw_names}
        if descfile:
            weather_stem = prefix + ('W' if 'wet' in descfile.lower() else 'D')
            if weather_stem in by_stem:
                return by_stem[weather_stem]
        # Conservative prefix match: first 3 chars, unique among track AIWs.
        matches = [n for n in aiw_names if Path(n).stem.upper().startswith(prefix)]
        if len(matches) == 1:
            return matches[0]
        return None
    # Explicit name (case-insensitive).
    req = requested.replace('\\', '/').rsplit('/', 1)[-1].lower()
    for n in aiw_names:
        if n.lower() == req or Path(n).name.lower() == req:
            return n
    return requested


def convert_layout(scene_mas: str | Path, scgt_root: str | Path,
                   scn_name: str, target: str | Path, *,
                   name: str | None = None, limit: int = 0,
                   include_shared: bool = False,
                   generate_aiw: str | None = None) -> dict:
    """Convert one SCGT Scene.mas SCN layout into a GTR2-style directory."""
    scene_mas = Path(scene_mas)
    root = Path(scgt_root)
    target = Path(target)
    target.mkdir(parents=True, exist_ok=True)
    report: dict = {
        "status": "error", "scene_mas": str(scene_mas), "scgt_root": str(root),
        "scn": scn_name, "target": str(target), "archives": {},
        "unresolved_dbmas": [], "skipped_shared_archives": [],
        "trk_adaptation": None, "gdb": None, "aiw": {
            "emitted": False,
            "status": "blocked_old_schema",
            "blockers": [
                "old SCGT AIW uses Slot AVPos/AVOrient/AVPitPos/AVPitOri "
                "instead of GTR2 GRID/PITS/TELEPORT sections",
                "old waypoint records carry wp_ori/wp_opt/wp_depth/wp_ins and "
                "lack wp_perp/wp_dwidth/wp_path/wp_galpha/wp_groove_lat/"
                "wp_event/wp_branchID/wp_bitfields (wp_score uses old "
                "4-field/checkpoint schema)",
            ],
            "note": "source AIW is not copied or fabricated; mapping remains open",
        },
        "errors": [],
    }
    _mtype, entries = mas_tool.read_archive(scene_mas)
    scn_entry = next(
        (e for e in entries
         if e.name.replace("\\", "/").rsplit("/", 1)[-1].lower()
         == scn_name.lower() and e.data is not None), None)
    if scn_entry is None:
        report["errors"].append(f"SCN {scn_name!r} not found in Scene.mas")
        return report
    scn_text = scn_entry.data.decode("latin-1")
    parsed_scn = scgt_scene.parse_scn(scn_entry.data, scn_entry.name)
    report["metadata"] = parsed_scn["metadata"]
    report["dbmas_files"] = parsed_scn["dbmas_files"]
    report["instance_count"] = parsed_scn["instance_count"]
    converted_archives: list[str] = []
    converted_members: dict[str, str] = {}
    for mas_name in parsed_scn["dbmas_files"]:
        base_low = Path(mas_name).name.lower()
        if base_low in SHARED_ARCHIVES and not include_shared:
            report["skipped_shared_archives"].append(mas_name)
            continue
        source = _ci_mas_path(root, mas_name)
        if source is None:
            report["unresolved_dbmas"].append(mas_name)
            continue
        destination = target / (source.stem + ".gtr")
        try:
            conv = track_to_gtr2.convert_mas(
                source, destination, limit=limit,
                vrl_template=track_to_gtr2._gtr2_track_template(),
                source_root_id=root.name,
                source_archive_relative=source.relative_to(root).as_posix())
        except Exception as exc:
            report["errors"].append(f"{mas_name}: convert failed: {exc}")
            continue
        report["archives"][source.name] = dict(conv, output=destination.name)
        shared_textures = _ship_verified_shared_scgt_flga(
            root, source, destination)
        if shared_textures:
            report["archives"][source.name][
                "verified_shared_textures_added"] = shared_textures
        converted_archives.append(destination.name)
        _mt, members = mas_tool.read_archive(destination, read_data=False)
        for entry in members:
            decl = entry.name.replace("\\", "/").rsplit("/", 1)[-1]
            suffix = Path(decl).suffix.lower()
            if suffix in (".gmt", ".vrl", ".mts"):
                converted_members[Path(decl).stem.lower()] = (
                    Path(decl).stem + ".gmt")
    track_name = name or Path(scn_entry.name).stem
    report["vrl_template_textures"] = _ship_vrl_template_textures(target)
    trk_text, adapt_stats = adapt_scn_to_trk(
        scn_text, converted_archives, converted_members, track_name)
    trk_text, skybox_normalized = track_to_gtr2._normalize_track_skybox(trk_text)
    adapt_stats["skybox_normalized"] = skybox_normalized
    trk_text, view_normalized = _normalize_trk_view(trk_text)
    adapt_stats["view_normalized"] = view_normalized
    trk_text, trk_defaults = _ensure_gtr2_trk_defaults(trk_text)
    adapt_stats["trk_defaults"] = trk_defaults
    trk_text = trk_text.replace("\r\n", "\n").replace("\n", "\r\n")
    trk_path = target / f"{track_name}.trk"
    trk_path.write_bytes(trk_text.encode("latin-1"))
    report["trk"] = trk_path.name
    report["trk_adaptation"] = adapt_stats
    gdb = scgt_scene.synthesize_gdb_from_scn(parsed_scn, track_name)
    if gdb is not None:
        gdb_path = target / f"{track_name}.gdb"
        gdb_path.write_bytes(gdb)
        report["gdb"] = {"file": gdb_path.name, "bytes": len(gdb)}
    else:
        report["gdb"] = None
        report["errors"].append("SCN lacks DescFile metadata for GDB synthesis")
    if generate_aiw:
        aiw_name = _resolve_scgt_aiw_name(
            entries, scn_name, generate_aiw,
            (parsed_scn.get("metadata") or {}).get("descfile"))
        if aiw_name is None:
            report["aiw"] = {
                "emitted": False, "status": "blocked_no_unique_aiw_match",
                "requested": generate_aiw,
                "blockers": ["no unique SCGT AIW match for SCN; pass explicit --generate-aiw <name.AIW>"],
            }
        else:
            aiw_entry = next(
                (e for e in entries
                 if e.name.lower() == aiw_name.lower() and e.data is not None),
                None)
            if aiw_entry is None:
                report["aiw"] = {
                    "emitted": False, "status": "blocked_aiw_not_found",
                    "requested": generate_aiw, "resolved": aiw_name,
                    "blockers": [f"AIW {aiw_name!r} not found in Scene.mas"],
                }
            else:
                try:
                    import scgt_aiw_mapping as _aiw_map
                    parsed = _aiw_map.parse_old_scgt_aiw(aiw_entry.data, aiw_entry.name)
                    text, aiw_report = _aiw_map.generate_complete_aiw(parsed, aiw_entry.name)
                    aiw_path = target / f"{track_name}.aiw"
                    aiw_path.write_bytes(text.encode("latin-1"))
                    report["aiw"] = {
                        "emitted": True,
                        "status": "experimental_synthetic",
                        "source_aiw": aiw_entry.name,
                        "file": aiw_path.name,
                        "bytes": len(text.encode("latin-1")),
                        "blockers": [],
                        "warning": "experimental: syntactically complete but contains fabricated fields; not runtime/semantic-verified",
                        "report": aiw_report,
                    }
                except Exception as exc:
                    report["aiw"] = {
                        "emitted": False, "status": "error",
                        "requested": generate_aiw, "resolved": aiw_name,
                        "blockers": [f"AIW generation failed: {exc}"],
                    }
    report["status"] = "converted" if (report["trk"] and report["gdb"]
                                       and not report["errors"]) else "error"
    return report


def convert_all_layouts(scene_mas: str | Path, scgt_root: str | Path,
                        target_root: str | Path, *,
                        detail_level: int = 4, limit: int = 0,
                        include_shared: bool = False,
                        audit: bool = True, sample_gmt: int = 5,
                        generate_aiw: str | None = None) -> dict:
    """Convert every SCGT layout at one selected SCN detail level.

    Each SCN detail group (e.g. ATLN/ATLW/CHTA/...) becomes one GTR2-style
    directory named after the selected scene stem.  Shared archives are
    converted per layout so every package is self-contained; source-side
    invalid VRL members are reported rather than hidden.
    """
    groups_doc = layout_detail_groups(scene_mas, detail_level=detail_level)
    root = Path(scgt_root)
    out_root = Path(target_root)
    out_root.mkdir(parents=True, exist_ok=True)
    report: dict = {
        "scene_mas": str(scene_mas), "scgt_root": str(root),
        "target_root": str(out_root), "detail_level": detail_level,
        "group_count": groups_doc["group_count"],
        "variant_count": groups_doc["variant_count"],
        "unmatched_scns": groups_doc["unmatched_scns"],
        "layouts": [], "summary": {},
        "scope": "SCGT archive-only track geometry/TRK/GDB all-layout batch "
                 "(old-schema AIW remains blocked)",
    }
    if audit:
        import track_package_report
    for group in groups_doc["groups"]:
        scn = group["selected"]
        stem = Path(scn).stem
        target = out_root / stem
        rep = convert_layout(
            scene_mas, root, scn, target, name=stem, limit=limit,
            include_shared=include_shared, generate_aiw=generate_aiw)
        archives = rep.get("archives", {})
        adapt = rep.get("trk_adaptation") or {}
        row = {
            "base": group["base"], "scn": scn, "stem": stem,
            "selected_level": group["selected_level"],
            "metadata": group["metadata"],
            "detail_variants": group["variants"],
            "status": rep.get("status"),
            "errors": rep.get("errors", []),
            "unresolved_dbmas": rep.get("unresolved_dbmas", []),
            "skipped_shared_archives": rep.get("skipped_shared_archives", []),
            "archives": {
                name: {key: info.get(key) for key in (
                    "converted", "copied", "extracted", "failed", "written",
                    "output")}
                for name, info in sorted(archives.items())},
            "converted_meshes": sum(
                info.get("converted", 0) for info in archives.values()),
            "failed_members": sum(
                info.get("failed", 0) for info in archives.values()),
            "copied_members": sum(
                info.get("copied", 0) for info in archives.values()),
            "instances_emitted": adapt.get("instances_emitted", 0),
            "instances_omitted_unresolved_objfile": adapt.get(
                "instances_omitted_unresolved_objfile", 0),
            "instances_skipped_nonzero_transform": adapt.get(
                "instances_skipped_nonzero_transform", 0),
            "trk_adaptation": adapt,
            "gdb": rep.get("gdb"),
            "trk": rep.get("trk"),
            "aiw_status": (rep.get("aiw") or {}).get("status"),
            "aiw": rep.get("aiw"),
            "package_bytes": sum(
                p.stat().st_size for p in target.rglob("*")
                if p.is_file()) if target.is_dir() else 0,
        }
        if audit:
            if rep.get("status") == "converted":
                aud = track_package_report.audit_package(
                    target, sample_gmt=sample_gmt)
                problems = (
                    len(aud.get("missing_mas", []))
                    + len(aud.get("missing_trk_meshes", []))
                    + len(aud.get("trk_scene_problems", []))
                    + len(aud.get("aiw_problems", []))
                    + len(aud.get("gdb_problems", []))
                    + len(aud.get("gmt_parse_errors", []))
                    + len(aud.get("hat_problems", [])))
                row["audit"] = {
                    "trks": aud.get("trks", 0),
                    "trk_refs": aud.get("trk_refs", 0),
                    "trk_mesh_refs": aud.get("trk_mesh_refs", 0),
                    "gdb_files": aud.get("gdb_files", 0),
                    "gmt_sampled": aud.get("gmt_sampled", 0),
                    "material_warnings": aud.get("material_warnings", 0),
                    "problem_count": problems,
                    "missing_mas": aud.get("missing_mas", []),
                    "missing_trk_meshes": aud.get("missing_trk_meshes", []),
                    "trk_scene_problems": aud.get("trk_scene_problems", []),
                    "gdb_problems": aud.get("gdb_problems", []),
                    "gmt_parse_errors": aud.get("gmt_parse_errors", []),
                    "problems": problems,
                }
            else:
                row["audit"] = None
        report["layouts"].append(row)
    layouts = report["layouts"]
    report["summary"] = {
        "layouts": len(layouts),
        "converted": sum(1 for x in layouts if x["status"] == "converted"),
        "errors": sum(1 for x in layouts if x["status"] != "converted"),
        "converted_meshes": sum(x["converted_meshes"] for x in layouts),
        "failed_members": sum(x["failed_members"] for x in layouts),
        "copied_members": sum(x["copied_members"] for x in layouts),
        "instances_emitted": sum(x["instances_emitted"] for x in layouts),
        "instances_omitted_unresolved_objfile": sum(
            x["instances_omitted_unresolved_objfile"] for x in layouts),
        "instances_skipped_nonzero_transform": sum(
            x["instances_skipped_nonzero_transform"] for x in layouts),
        "audited": sum(1 for x in layouts if x.get("audit")),
        "audit_clean": sum(
            1 for x in layouts
            if x.get("audit") and x["audit"]["problem_count"] == 0),
        "audit_problems": sum(
            x["audit"]["problem_count"] for x in layouts
            if x.get("audit")),
        "material_warnings": sum(
            x["audit"]["material_warnings"] for x in layouts
            if x.get("audit")),
        "gmt_parse_errors": sum(
            len(x["audit"]["gmt_parse_errors"]) for x in layouts
            if x.get("audit")),
        "missing_mas": sum(
            len(x["audit"]["missing_mas"]) for x in layouts
            if x.get("audit")),
        "missing_trk_meshes": sum(
            len(x["audit"]["missing_trk_meshes"]) for x in layouts
            if x.get("audit")),
        "trk_scene_problems": sum(
            len(x["audit"].get("trk_scene_problems", [])) for x in layouts
            if x.get("audit")),
        "package_bytes": sum(x["package_bytes"] for x in layouts),
    }
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--scene-mas", required=True,
                    help="SportsCarGtUsa/dat/Scene.mas")
    ap.add_argument("--scgt-root", required=True,
                    help="SportsCarGtUsa root for Mas/ archives")
    ap.add_argument("--probe", action="store_true",
                    help="inventory SCN transform/archive readiness only")
    ap.add_argument("--all-layouts", action="store_true",
                    help="batch-convert every layout group from Scene.mas")
    ap.add_argument("--detail-level", type=int, default=4, choices=(1, 2, 3, 4),
                    help="SCGT SCN trailing detail variant 1..4 (default 4, "
                         "highest detail)")
    ap.add_argument("--scn", default=None,
                    help="layout SCN member name, e.g. ATLN1.SCN")
    ap.add_argument("--target", default=None,
                    help="output GTR2-style track directory")
    ap.add_argument("--target-root", default=None,
                    help="output root for --all-layouts")
    ap.add_argument("--name", default=None,
                    help="TRK/GDB basename (default: SCN stem)")
    ap.add_argument("--limit", type=int, default=0,
                    help="max GMT members converted per archive (0=all)")
    ap.add_argument("--include-shared", action="store_true",
                    help="also convert CDB/CMAPS/FONT/PATCH shared archives")
    ap.add_argument("--generate-aiw", default=None,
                    help="experimental: emit synthetic GTR2 AIW from Scene.mas "
                         "(AIW member name, or 'auto' = exact stem/DescFile "
                         "weather rule/unique prefix; fabricated fields "
                         "documented in report)")
    ap.add_argument("--report", default=None, help="write JSON report here")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        if args.probe:
            report = probe_scene_geometry(args.scene_mas, args.scgt_root)
        elif args.all_layouts:
            if not args.target_root:
                ap.error("--all-layouts requires --target-root")
            report = convert_all_layouts(
                args.scene_mas, args.scgt_root, args.target_root,
                detail_level=args.detail_level, limit=max(0, args.limit),
                include_shared=args.include_shared,
                generate_aiw=args.generate_aiw)
        else:
            if not args.scn or not args.target:
                ap.error("--scn and --target are required unless --probe or "
                         "--all-layouts")
            report = convert_layout(
                args.scene_mas, args.scgt_root, args.scn, args.target,
                name=args.name, limit=max(0, args.limit),
                include_shared=args.include_shared,
                generate_aiw=args.generate_aiw)
    except Exception as exc:
        print(f"scgt_track_to_gtr2: {type(exc).__name__}: {exc}",
              file=sys.stderr)
        return 2
    if args.report:
        out = Path(args.report)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    if args.json or not args.report:
        print(json.dumps(report, indent=2, sort_keys=True))
    if args.probe:
        return 0
    if args.all_layouts:
        return 0 if report["summary"]["errors"] == 0 else 1
    return 0 if report["status"] == "converted" else 1


if __name__ == "__main__":
    raise SystemExit(main())
