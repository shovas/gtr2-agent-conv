#!/usr/bin/env python3
"""Parser and bounded classification for Sports Car GT ``dat/Scene.mas``.

SCGT keeps layout configuration inside archive members rather than the loose
folder layout used by later ISI titles: 160 ``CUBEASF`` ``.scn`` scene files,
27 track AIWs (plus two terrain tables), 5 ``.prt`` vehicle/effect prototype
files and one ``.ani`` table.  This module parses those records, inventories the
evidence, and generates GTR2 GDB metadata only from explicit SCN comments.
Unsupported TRK/AIW synthesis is classified with exact blockers instead of
fabricating transforms, waypoints or branch/perp fields.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mas_tool  # noqa: E402

_META_COMMENT_RE = re.compile(
    r'(?m)^\s*//\s*(DescFile|Location|Length|TrackClass)\s*=\s*"([^"]*)"\s*$',
    re.I)

_BLOCK_KINDS = {
    "instance", "child", "group", "view", "animrulename", "light",
}

_TRUE_VALUES = {"true", "yes", "1"}


def _parse_attrs(code: str) -> dict[str, str]:
    attrs: dict[str, str] = {}
    for m in re.finditer(
            r"([A-Za-z_]\w*)\s*=\s*(\([^)]*\)|\"[^\"]*\"|\S+)", code):
        key = m.group(1).lower()
        value = m.group(2).strip().strip('"')
        attrs.setdefault(key, value)
    return attrs


def _next_code_line(lines: list[str], i: int) -> int:
    while i < len(lines):
        code = lines[i].split("//", 1)[0].strip()
        if code:
            return i
        i += 1
    return i


def _parse_block(lines: list[str], i: int) -> tuple[dict, list[dict], int]:
    """Parse lines until the closing brace; return attrs, child blocks, next index."""
    attrs: dict[str, str] = {}
    children: list[dict] = []
    while i < len(lines):
        raw = lines[i]
        code = raw.split("//", 1)[0].strip()
        if not code:
            i += 1
            continue
        if code == "}":
            return attrs, children, i + 1
        if code == "{":
            i += 1
            continue
        m = re.match(r"^([A-Za-z_]\w*)\s*=\s*(\S*)\s*$", code)
        if m:
            j = _next_code_line(lines, i + 1)
            if j < len(lines) and lines[j].split("//", 1)[0].strip().startswith("{"):
                inner_attrs, inner_children, i = _parse_block(lines, j + 1)
                children.append({
                    "kind": m.group(1).lower(), "name": m.group(2),
                    "attrs": inner_attrs, "children": inner_children})
                continue
        attrs.update(_parse_attrs(code))
        i += 1
    return attrs, children, i


def _parse_document(text: str) -> tuple[dict[str, str], list[dict], dict]:
    lines = text.splitlines()
    top_attrs: dict[str, str] = {}
    blocks: list[dict] = []
    i = 0
    while i < len(lines):
        code = lines[i].split("//", 1)[0].strip()
        if not code:
            i += 1
            continue
        m = re.match(r"^([A-Za-z_]\w*)\s*=\s*(\S*)\s*$", code)
        if m:
            j = _next_code_line(lines, i + 1)
            if j < len(lines) and lines[j].split("//", 1)[0].strip().startswith("{"):
                attrs, children, i = _parse_block(lines, j + 1)
                blocks.append({"kind": m.group(1).lower(),
                               "name": m.group(2), "attrs": attrs,
                               "children": children})
                continue
        top_attrs.update(_parse_attrs(code))
        i += 1
    return top_attrs, blocks, {}


def _walk_blocks(blocks: list[dict]):
    for block in blocks:
        yield block
        yield from _walk_blocks(block.get("children", []))


def _num_tuple(raw: str | None) -> tuple[float, ...]:
    if not raw:
        return ()
    try:
        return tuple(float(x) for x in re.findall(
            r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", raw))
    except ValueError:
        return ()


def parse_scn(data: bytes | str, name: str = "") -> dict:
    """Parse one old SCGT CUBEASF ``.scn`` scene file."""
    text = data.decode("latin-1") if isinstance(data, (bytes, bytearray)) else data
    metadata = {m.group(1).lower(): m.group(2).strip()
                for m in _META_COMMENT_RE.finditer(text)}
    dbmas = re.findall(r"(?im)^\s*DBMASFile\s*=\s*([^\s]+)\s*$", text)
    includes = re.findall(r"(?im)^\s*IncludeFile\s*=\s*([^\s]+)\s*$", text)
    top_attrs, blocks, _ = _parse_document(text)
    instances = []
    objfiles: list[str] = []
    for block in _walk_blocks(blocks):
        kind = block.get("kind", "").lower()
        attrs = block.get("attrs", {})
        objfile = attrs.get("objfile")
        if objfile:
            objfiles.append(objfile.replace("\\", "/").lower())
        if kind == "instance":
            instances.append({
                "name": block.get("name", ""),
                "objfile": (objfile or "").replace("\\", "/").lower(),
                "attrs": {k: attrs[k] for k in (
                    "insstart", "insorient", "instart", "inorient",
                    "start", "orient", "objstart", "objorient",
                    "inschange", "insrender", "hattarget", "colltarget",
                    "response")
                    if k in attrs},
                "child_count": len(block.get("children", [])),
            })
    # Some SCN records use Start/Orient on object blocks instead of InsStart.
    starts = len(re.findall(r"(?i)\b(?:InsStart|Start)\s*=", text))
    orients = len(re.findall(r"(?i)\b(?:InsOrient|Orient)\s*=", text))
    return {
        "name": name, "format": "CUBEASF",
        "metadata": metadata,
        "dbmas_files": sorted({x.lower() for x in dbmas}),
        "include_files": sorted({x.lower() for x in includes}),
        "block_kinds": dict(sorted(Counter(
            b.get("kind", "") for b in _walk_blocks(blocks)).items())),
        "instance_count": len(instances),
        "instance_names_sample": [x["name"] for x in instances[:10]],
        "objfile_count": len(objfiles),
        "unique_objfiles": sorted(set(objfiles)),
        "transform_entries": {"starts": starts, "orients": orients},
        "instances": instances,
    }


def parse_prt(data: bytes | str, name: str = "") -> dict:
    """Parse one SCGT ``.prt`` prototype/effect record (not track layout)."""
    text = data.decode("latin-1") if isinstance(data, (bytes, bytearray)) else data
    _top, blocks, _ = _parse_document(text)
    instances = []
    objfiles = []
    actors = Counter()
    for block in _walk_blocks(blocks):
        attrs = block.get("attrs", {})
        if block.get("kind") == "instance":
            instances.append(block.get("name", ""))
        objfile = attrs.get("objfile")
        if objfile:
            objfiles.append(objfile.replace("\\", "/").lower())
            if objfile.upper().startswith("VIRV") or objfile.upper().startswith("VIRT"):
                pass
        actor = attrs.get("actor")
        if actor:
            actors[actor] += 1
    prototype_refs = [x for x in objfiles
                      if x.startswith(("virv", "virt", "vi"))]
    return {
        "name": name,
        "kind": "vehicle_visual_template" if any(
            x.startswith(("virv", "virt")) for x in objfiles) else "effect_or_scene_template",
        "instance_names": instances[:20],
        "instance_count": len(instances),
        "objfile_count": len(objfiles),
        "unique_objfiles": sorted(set(objfiles)),
        "prototype_objfile_count": len(set(prototype_refs)),
        "actors": dict(sorted(actors.items())),
    }


def parse_scgt_aiw(data: bytes | str, name: str = "") -> dict:
    """Parse old SCGT AIW: track waypoints, slots, or terrain table."""
    text = data.decode("latin-1") if isinstance(data, (bytes, bytearray)) else data
    if not re.search(r"(?im)^\s*\[Waypoint\]", text) and re.search(
            r"(?im)^\s*TFID\s*=", text):
        fields = Counter()
        tfids = []
        for line in text.splitlines():
            code = line.split("//", 1)[0].strip()
            if not code or "=" not in code:
                continue
            m = re.match(r"^TFID\s*=\s*(\d+)(.*)$", code, re.I)
            if m:
                tfids.append(int(m.group(1)))
                for km in re.finditer(r"([A-Za-z_]\w*)\s*=\s*(\S+)", code):
                    fields[km.group(1).lower()] += 1
        return {
            "name": name, "kind": "terrain_table",
            "rows": len(tfids), "tfid_values": sorted(set(tfids)),
            "fields": dict(sorted(fields.items())),
            "has_waypoint_section": False,
            "has_slots": bool(re.search(r"(?im)^\s*\[Slot\d+\]", text)),
        }
    slots = []
    for m in re.finditer(
            r"(?ims)^\s*\[Slot(\d+)\]\s*(.*?)(?=^\s*\[|\Z)", text):
        attrs = _parse_attrs(m.group(2))
        slots.append({
            "index": int(m.group(1)),
            "pos": _num_tuple(attrs.get("avpos")),
            "orient": _num_tuple(attrs.get("avorient")),
            "pit_pos": _num_tuple(attrs.get("avpitpos")),
            "pit_ori": _num_tuple(attrs.get("avpitori")),
        })
    waves = len(re.findall(r"(?im)^\s*wave\s*=", text))
    wp_section = re.search(
        r"(?ims)^\s*\[Waypoint\]\s*(.*?)(?=^\s*\[|\Z)", text)
    waypoints = []
    features: dict[str, str] = {}
    lap_length = None
    declared = None
    if wp_section:
        body = wp_section.group(1)
        fields = Counter()
        current = None
        for line in body.splitlines():
            code = line.split("//", 1)[0].strip()
            if not code:
                continue
            m = re.match(r"^([A-Za-z_]\w*)\s*=\s*(.*)$", code)
            if not m:
                continue
            key = m.group(1).lower()
            value = m.group(2).strip()
            if key == "number_waypoints":
                declared = int(float(value))
                continue
            if key == "lap_length":
                lap_length = float(value)
                continue
            if key == "wp_pos":
                if current is not None:
                    waypoints.append(current)
                current = {"wp_pos": _num_tuple(value),
                           "fields": ["wp_pos"]}
                continue
            if current is not None:
                current["fields"].append(key)
                if key == "wp_ptrs":
                    current["wp_ptrs"] = tuple(
                        int(x) for x in re.findall(r"-?\d+", value))
                elif key == "wp_score":
                    current["wp_score"] = _num_tuple(value)
                elif key == "wp_width":
                    current["wp_width"] = _num_tuple(value)
                elif key == "wp_ins":
                    current["wp_ins"] = value.upper()
            fields[key] += 1
        if current is not None:
            waypoints.append(current)
    else:
        fields = Counter()
    # Features section (old AIW may carry scalar metadata before waypoints).
    feat_match = re.search(r"(?ims)^\s*\[Features\]\s*(.*?)(?=^\s*\[|\Z)", text)
    if feat_match:
        for line in feat_match.group(1).splitlines():
            code = line.split("//", 1)[0].strip()
            if "=" in code:
                k, v = code.split("=", 1)
                features[k.strip().lower()] = v.strip()
    ptr_classes = Counter()
    checkpoint_values = Counter()
    ptr_in_range = 0
    for wp in waypoints:
        ptrs = wp.get("wp_ptrs")
        if ptrs and len(ptrs) >= 2:
            if 0 <= ptrs[1] < len(waypoints):
                ptr_in_range += 1
            ptr_classes[ptrs[-1] if ptrs else None] += 1
        score = wp.get("wp_score")
        if score:
            checkpoint_values[int(score[0])] += 1
    gtr2_fields = ("wp_perp", "wp_dwidth", "wp_path", "wp_galpha",
                   "wp_groove_lat", "wp_event", "wp_branchid", "wp_bitfields")
    present = {k: fields.get(k, 0) for k in gtr2_fields}
    ins_refs = Counter(wp.get("wp_ins") for wp in waypoints
                       if wp.get("wp_ins"))
    return {
        "name": name,
        "kind": "track_aiw" if waypoints else "slots_only_or_config",
        "slots": slots,
        "slot_count": len(slots),
        "scene_sounds": waves,
        "features": features,
        "has_waypoint_section": bool(wp_section),
        "declared_waypoints": declared,
        "waypoint_count": len(waypoints),
        "waypoint_count_matches": declared == len(waypoints),
        "lap_length": lap_length,
        "waypoint_field_counts": dict(sorted(fields.items())),
        "wp_ins_references": dict(sorted(ins_refs.items())),
        "waypoint_sample": [
            {"pos": wp.get("wp_pos"), "ptrs": wp.get("wp_ptrs"),
             "score": wp.get("wp_score"), "width": wp.get("wp_width")}
            for wp in waypoints[:2]],
        "ptrs_next_in_range": ptr_in_range,
        "ptrs_last_field_distribution": {
            str(k): v for k, v in sorted(
                ptr_classes.items(), key=lambda kv: (kv[0] is not None, kv[0]))},
        "score_checkpoint_distribution": {
            str(k): v for k, v in sorted(checkpoint_values.items())},
        "gtr2_fields_present": present,
        "gtr2_fields_missing": [k for k, v in present.items() if not v],
        "gtr2_sections_present": [
            s for s in ("Features", "GRID", "PITS", "TELEPORT", "Waypoint")
            if re.search(r"(?im)^\s*\[" + s + r"\]", text)],
        "old_format_note": (
            "SCGT AIW carries wp_pos/wp_ori/wp_width/wp_score/wp_opt/wp_depth/"
            "wp_ins/wp_ptrs waypoints but lacks GTR2 wp_perp/wp_dwidth/wp_path/"
            "wp_galpha/wp_groove_lat/wp_event/wp_branchID/wp_bitfields and "
            "GRID/PITS/TELEPORT sections"),
    }


def synthesize_gdb_from_scn(scn: dict, block_name: str | None = None) -> bytes | None:
    """Build a minimal GTR2-compatible GDB from explicit SCN metadata only.

    ``block_name`` is the GTR2 track identity (installed track folder and
    .trk/.gdb stem). GTR2 only resolves a track whose GDB top-level block
    matches that name: runtime-verified 2026-12-21, a DescFile-derived key
    (``Road_Atlanta`` for folder ``ATLN4``) left RACE WEEKEND at
    ``CIRCUIT: None`` with CONTINUE disabled, and renaming the block to the
    folder name made the circuit resolve and load. Without ``block_name``
    the sanitized DescFile is kept for standalone metadata use.
    """
    meta = scn.get("metadata") or {}
    track = meta.get("descfile")
    if not track:
        return None
    block = re.sub(r"[^A-Za-z0-9_.-]+", "_",
                   block_name if block_name else track).strip("_") or "Track"
    location = meta.get("location", "")
    length = meta.get("length", "")
    length_note = length
    m = re.match(r"^\s*([\d.]+)\s*miles?\s*$", length, re.I)
    if m:
        miles = float(m.group(1))
        km = miles * 1.609344
        length_note = f"{miles:g} mi/{km:.3f} km"
    venue = location or track
    lines = [
        f"// Synthesized from SCGT SCN metadata ({scn.get('name', '')})",
        f"// Source TrackClass={meta.get('trackclass', '')}",
        block,
        "{",
        f"  TrackName = {track}",
        f"  EventName = {track}",
        f"  GrandPrixName = {track}",
        f"  VenueName = {venue}",
        f"  Location = {location}",
    ]
    if length_note:
        lines.append(f"  Length = {length_note}")
    # SettingsFolder is the installed track identity used by GTR2 for
    # UserData settings; derive from the block name (folder/.trk stem).
    lines.append(f"  SettingsFolder = {block}")
    lines.append("  Filter Properties = SCGT *")
    lines.extend(["}", ""])
    return "\r\n".join(lines).encode("latin-1")


def inventory_scene_mas(scene_mas: str | Path, *,
                        scgt_root: str | Path | None = None) -> dict:
    """Inventory/parse all SCGT Scene.mas layout-config members."""
    path = Path(scene_mas)
    _mt, entries = mas_tool.read_archive(path)
    scn_rows = []
    aiw_rows = []
    prt_rows = []
    other = []
    dbmas_refs: Counter = Counter()
    metadata_rows = []
    for entry in entries:
        if entry.data is None:
            continue
        suffix = Path(entry.name).suffix.lower()
        if suffix == ".scn":
            row = parse_scn(entry.data, entry.name)
            scn_rows.append(row)
            dbmas_refs.update(row["dbmas_files"])
            metadata_rows.append({
                "file": entry.name, "metadata": row["metadata"],
                "instances": row["instance_count"],
                "objfiles": row["objfile_count"],
                "dbmas_files": row["dbmas_files"]})
        elif suffix == ".aiw":
            aiw_rows.append(parse_scgt_aiw(entry.data, entry.name))
        elif suffix == ".prt":
            prt_rows.append(parse_prt(entry.data, entry.name))
        else:
            other.append(entry.name)
    track_aiws = [r for r in aiw_rows if r["kind"] == "track_aiw"]
    terrain_aiws = [r for r in aiw_rows if r["kind"] == "terrain_table"]
    unique_layouts = sorted({
        (r["metadata"].get("descfile", ""), r["metadata"].get("location", ""),
         r["metadata"].get("length", ""))
        for r in scn_rows
        if r["metadata"].get("descfile")})
    layout_names = {}
    for desc, loc, length in unique_layouts:
        layout_names.setdefault(desc, []).append(loc)
    # Resolve DBMASFile names against SCGT's Mas/ and patch/ files if root known.
    mas_dir = None
    if scgt_root is not None:
        r = Path(scgt_root)
        mas_dir = r / "Mas" if (r / "Mas").is_dir() else r
    dbmas_status = {}
    if mas_dir is not None:
        present = {p.name.lower() for p in mas_dir.iterdir()
                   if p.is_file()} if mas_dir.is_dir() else set()
        patch = mas_dir.parent / "patch"
        if patch.is_dir():
            present |= {p.name.lower() for p in patch.iterdir()
                        if p.is_file()}
        for name in sorted(dbmas_refs):
            dbmas_status[name] = name.lower() in present
    # Collect wp_ins references from parsed AIWs for SCN cross-checking.
    ins_refs: Counter = Counter()
    for row in track_aiws:
        ins_refs.update(row.get("wp_ins_references", {}))
    scn_instance_names = sorted({
        i["name"].upper() for r in scn_rows for i in r.get("instances", [])
        if i.get("name")})
    scn_objfiles = sorted({o for r in scn_rows for o in r.get(
        "unique_objfiles", [])})
    gdb_candidates = []
    for row in scn_rows:
        if row["metadata"].get("descfile"):
            gdb_candidates.append({
                "scn": row["name"],
                "metadata": row["metadata"],
                "gdb_bytes": len(synthesize_gdb_from_scn(
                    row, Path(row["name"]).stem) or b"")})
    classification = {
        "scn": "parsed: metadata + CUBEASF instance/ObjFile scene graph; "
               "GDB metadata synthesizable from explicit comments; GTR2 TRK "
               "synthesis blocked pending verified VRL transform/orientation "
               "and collision/hat flag semantics",
        "aiw": ("corrected finding: old SCGT AIWs DO carry full [Waypoint] "
                "paths (wp_pos/wp_ori/wp_width/wp_score/wp_opt/wp_depth/"
                "wp_ins/wp_ptrs), not slot-only records; GTR2 AIW synthesis "
                "still blocked by missing wp_perp/wp_dwidth/wp_path/wp_galpha/"
                "wp_groove_lat/wp_event/wp_branchID/wp_bitfields and GRID/"
                "PITS/TELEPORT sections (slots AVPos/AVOrient/AVPitPos/"
                "AVPitOri are a different older grid model)")
                if track_aiws else "no track AIWs parsed",
        "terrain_aiw": "terrain tables parsed; GTR2 specialfx/TDF mapping "
                       "not performed (surface model differs)",
        "prt": "vehicle visual/effect prototype records (VIRV/VIRT ObjFile "
               "references), not track layout configs",
        "ani": "old SCGT animation table; not GTR2 .ani format",
    }
    return {
        "scene_mas": str(path),
        "counts": {
            "entries": len(entries),
            "scn": len(scn_rows),
            "aiw": len(aiw_rows),
            "track_aiw": len(track_aiws),
            "terrain_aiw": len(terrain_aiws),
            "prt": len(prt_rows),
            "other": len(other),
        },
        "layouts": {
            "unique_layouts": len(unique_layouts),
            "tracks": layout_names,
        },
        "scn": {
            "files": len(scn_rows),
            "total_instances": sum(r["instance_count"] for r in scn_rows),
            "total_objfiles": sum(r["objfile_count"] for r in scn_rows),
            "unique_objfiles": len(scn_objfiles),
            "dbmas_refs": dict(sorted(dbmas_refs.items())),
            "dbmas_present": dbmas_status,
            "samples": metadata_rows[:20],
        },
        "aiw": {
            "files": len(aiw_rows),
            "track_files": len(track_aiws),
            "terrain_tables": len(terrain_aiws),
            "total_waypoints": sum(r["waypoint_count"] for r in track_aiws),
            "total_slots": sum(r["slot_count"] for r in track_aiws),
            "files_with_waypoints": sum(
                1 for r in track_aiws if r["waypoint_count"]),
            "lap_lengths": {
                r["name"]: r["lap_length"] for r in track_aiws
                if r["lap_length"] is not None},
            "missing_gtr2_fields_files": {
                r["name"]: r["gtr2_fields_missing"] for r in track_aiws
                if r["gtr2_fields_missing"]},
            "wp_ins_references": dict(sorted(ins_refs.items())),
            "wp_ins_unmatched_scn_instance": sorted(
                k for k in ins_refs if k not in set(scn_instance_names)),
            "samples": [
                {k: r.get(k) for k in (
                    "name", "kind", "slot_count", "waypoint_count",
                    "declared_waypoints", "lap_length",
                    "waypoint_field_counts", "gtr2_fields_missing",
                    "gtr2_sections_present")}
                for r in track_aiws[:5] + terrain_aiws[:2]],
        },
        "prt": {
            "files": len(prt_rows),
            "kinds": dict(sorted(Counter(
                r["kind"] for r in prt_rows).items())),
            "total_instances": sum(r["instance_count"] for r in prt_rows),
            "total_objfiles": sum(r["objfile_count"] for r in prt_rows),
            "rows": prt_rows,
        },
        "gdb_synthesis": {
            "synthesizable_scn_files": len(gdb_candidates),
            "sample": gdb_candidates[:5],
        },
        "classification": classification,
        "other_members": other,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--scene-mas", required=True,
                    help="SportsCarGtUsa/dat/Scene.mas")
    ap.add_argument("--scgt-root", default=None,
                    help="SportsCarGtUsa root for MAS reference checks")
    ap.add_argument("--report", default=None, help="JSON report output path")
    args = ap.parse_args(argv)
    rep = inventory_scene_mas(args.scene_mas, scgt_root=args.scgt_root)
    if args.report:
        Path(args.report).parent.mkdir(parents=True, exist_ok=True)
        Path(args.report).write_text(json.dumps(rep, indent=2, sort_keys=True))
    print(json.dumps(rep, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
