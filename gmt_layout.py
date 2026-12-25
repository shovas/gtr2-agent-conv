#!/usr/bin/env python3
"""Prototype structural old->new GMT layout conversion.

Verified observations (see docs/gmt-format.md):
  old layout (rF1/Copa/AMS/SCE): magic `...bba8bf90` at 0x1D4, 8-u32 table at 0x174
  new layout (GTL/GTR2):         magic `...bba7bf90` at 0x08,  mesh table at 0x16C

The 8-u32 table at old 0x174 has the same shape as the tail of the new table at
0x16C: (vertex_count, vertex_offset, extra_count, extra_offset, index_count,
index_offset, ...). The old header stores (mesh_count=0, first_record=0) at
0x16C, i.e. no new-style mesh records; this tool synthesizes one 108-byte
mesh record at 0x210 (528) from the old object table.

LIMITATION: geometry semantics are NOT fully converted. The old vertex records
(u16 indices + position floats) are copied verbatim into the new vertex block,
so a rendered result is not guaranteed. This is a structural bridge only;
validate in-game before relying on it.
"""
from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

OLD_MAGIC = bytes.fromhex("c8cfd2d8ced8e6c3d6ded8bebba8bf90")
NEW_MAGIC = bytes.fromhex("c8cfd2d8ced8e6c3d6ded8bebba7bf90")

TABLE_OFF = 0x174
MESH_TABLE_OFF = 0x16C
NAME_OFF = 0x194
MAGIC_OFF_OLD = 0x1D4
MAGIC_OFF_NEW = 0x08
FIRST_RECORD = 0x210
RECORD_SIZE = 108


def is_old(data: bytes) -> bool:
    return len(data) >= 0x1E4 and data[MAGIC_OFF_OLD:MAGIC_OFF_OLD + 16] == OLD_MAGIC


def is_new(data: bytes) -> bool:
    return len(data) >= 24 and data[MAGIC_OFF_NEW:MAGIC_OFF_NEW + 16] == NEW_MAGIC


def old_to_new(data: bytes) -> bytes:
    """Return a new-layout GMT assembled from an old-layout GMT."""
    if not is_old(data):
        raise ValueError("input is not an old-layout GMT")
    obj_off, flags = struct.unpack_from("<II", data, 0)
    table = struct.unpack_from("<8I", data, TABLE_OFF)
    obj_count, obj_offset, vcount, voff, ecount, eoff, icount, ioff = table
    if obj_count < 1:
        raise ValueError("old GMT has no objects")

    out = bytearray(data)

    # Header: magic moves from 0x1D4 to 0x08 (one byte changes: A8 -> A7).
    out[MAGIC_OFF_NEW:MAGIC_OFF_NEW + 16] = NEW_MAGIC
    out[MAGIC_OFF_OLD:MAGIC_OFF_OLD + 16] = bytes(16)
    out[0x04:0x08] = struct.pack("<I", flags)

    # New-layout header at 0x16C holds four (count, offset) pairs:
    #   mesh_count/mesh_first, triangle_table_count/tri_offset,
    #   table_b_count/table_b_offset, table_c_count/vertex_base.
    # The old 8-u32 table is not a new-layout table; leaving it here makes
    # GTR2's fixup iterate the mesh-entry array as 0x24-byte triangle records
    # and overwrite mesh entries.  Zero the optional tables we do not carry
    # and record the first mesh vertex block as the data base.
    out[0x168:MESH_TABLE_OFF] = bytes(MESH_TABLE_OFF - 0x168)
    new_table = (obj_count, FIRST_RECORD, 0, 0, 0, 0, 0, voff, 0, 0)
    out[MESH_TABLE_OFF:NAME_OFF] = struct.pack("<10I", *new_table)

    # One 108-byte mesh record at 0x210, filled from the old object table.
    rec = [0] * 27
    rec[1] = 0x20          # observed flag bit in normal-magic GMTs
    rec[2] = 0             # material index
    rec[3] = vcount
    rec[4] = voff
    rec[5] = eoff
    rec[6] = eoff + ecount * 16
    rec[10] = icount
    rec[11] = ioff
    out[FIRST_RECORD:FIRST_RECORD + RECORD_SIZE] = struct.pack("<27I", *rec)

    # The 8-u32 table at 0x174 does not describe object 0 of multi-object rF1
    # GMTs (e.g. BUILDING43: table vc=313/ic=0 vs submesh 0 vc=753/ic=753).
    # Use the N submesh headers found by gmt_semantic for all N records;
    # validated on 4,703/4,703 multi-object rF1 GMTs (parse + round-trip +
    # relayout). Single-object GMTs keep the original table-based record.
    if obj_count > 1:
        import gmt_semantic
        subs = gmt_semantic.find_submeshes(data)
        for i in range(min(obj_count, len(subs))):
            sub = subs[i]
            extra = [0] * 27
            extra[1] = 0x20
            extra[3] = sub["v_count"]
            extra[4] = sub["v_off"]
            extra[5] = 0
            extra[6] = sub["v_off"] + sub["v_count"] * 32
            extra[10] = sub["i_count"]
            extra[11] = sub["i_off"]
            pos = FIRST_RECORD + i * RECORD_SIZE
            if pos + RECORD_SIZE <= len(out):
                out[pos:pos + RECORD_SIZE] = struct.pack("<27I", *extra)

    # Keep obj_list_offset and all payload bytes as-is.
    out[0:4] = struct.pack("<I", obj_off)
    return normalize_material_tiers(bytes(out))


def gsc_member_to_gtr2(encrypted: bytes) -> bytes | None:
    """Convert an ISI-encrypted GSC-family GMT member to a GTR2-layout GMT.

    Uses ``gmt_semantic.decode_gsc_member()`` (ISI skip=4) to recover verified
    positions/UVs/faces, then rebuilds the new layout via
    :func:`old_to_new_semantic`.  Returns ``None`` when the member fails any
    geometry quality gate.  No game data is embedded in this module.
    """
    import gmt_semantic
    decoded = gmt_semantic.decode_gsc_member(encrypted)
    if not decoded:
        return None
    return old_to_new_semantic(decoded["data"])


def triangle_table_a(positions, triangles, mesh_index: int = 0) -> bytes:
    """Build GTR2 Table A records (36 bytes/triangle) for ``triangles``.

    Record format verified against stock XCORNERL1S.GMT (header pair 2
    points at a 4-byte zero lead, records follow at +4): three u16 vertex
    indices, a zero u16, mesh index, zero u32, then plane constant,
    centroid xyz and bounding radius as f32. The plane normal uses the
    engine convention cross(v2-v0, v1-v0); the constant is n.centroid.
    """
    out = bytearray()
    for face in triangles:
        a, b, c = (positions[i] for i in face)
        cx = (a[0] + b[0] + c[0]) / 3.0
        cy = (a[1] + b[1] + c[1]) / 3.0
        cz = (a[2] + b[2] + c[2]) / 3.0
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        nx = vy * uz - vz * uy
        ny = vz * ux - vx * uz
        nz = vx * uy - vy * ux
        nlen = (nx * nx + ny * ny + nz * nz) ** 0.5
        if nlen > 1e-12:
            nx, ny, nz = nx / nlen, ny / nlen, nz / nlen
        else:
            nx = ny = nz = 0.0
        plane_d = nx * cx + ny * cy + nz * cz
        radius = max(
            ((p[0] - cx) ** 2 + (p[1] - cy) ** 2 + (p[2] - cz) ** 2) ** 0.5
            for p in (a, b, c)
        )
        out += struct.pack(
            "<4H2I5f", face[0], face[1], face[2], 0,
            mesh_index, 0, plane_d, cx, cy, cz, radius)
    return bytes(out)


def old_to_new_semantic(data: bytes) -> bytes:
    """Convert an old-layout GMT to new layout with decoded geometry.

    Unlike `old_to_new()` (which copies old vertex records verbatim), this
    decodes submeshes via `gmt_semantic` and rebuilds the new-layout vertex,
    UV and index blocks.  Positions, UVs, triangle indices and the material
    tail are preserved; the result parses with `gmt_format.parse_gmt()`.
    """
    import gmt_semantic

    if not is_old(data):
        raise ValueError("input is not an old-layout GMT")
    decoded = gmt_semantic.read_gmt(data)
    subs = decoded["submeshes"]
    if not subs:
        # Semantic decoder found no submeshes. Fall back to structural bridge
        # when the old 0x174 table indicates objects (e.g. 0-mesh-record GMTs
        # with table-described geometry). Keeps conversion from crashing on
        # rare edge cases; geometry semantics are structural only in this path.
        table = struct.unpack_from("<8I", data, TABLE_OFF)
        if table[0] >= 1:
            return old_to_new(data)
        raise ValueError("no decodable submeshes")

    old_obj = struct.unpack_from("<I", data, 0)[0]
    flags = struct.unpack_from("<I", data, 4)[0]
    mat_tail = data[old_obj:]

    cursor = FIRST_RECORD + len(subs) * RECORD_SIZE
    records, blocks = [], bytearray()
    table_a = bytearray()
    for mesh_index, sub in enumerate(subs):
        vc = len(sub["positions"])
        indices = [idx for face in sub["faces"] for idx in face]
        ic = len(indices)
        vo = cursor
        cursor += 4 + vc * VERTEX_STRIDE
        uo = cursor
        # Real GTR2 UV blocks are vc*32 bytes with no count lead, and rec[6]
        # points at the first 32-byte record (u at +4, v at +8).
        cursor += vc * VERTEX_STRIDE
        io = cursor
        cursor += 4 + ic * 2

        rec = [0] * 27
        rec[1] = 0x20004011
        rec[3] = vc
        # The 4-byte u32 count precedes the vertex records; point the record
        # at the first real 32-byte vertex so f0/normals/f7 survive intact.
        rec[4] = vo + 4
        rec[6] = uo
        rec[10] = ic
        rec[11] = io
        records.append(rec)

        raw_vertices = data[sub["v_off"]:sub["v_off"] + vc * VERTEX_STRIDE]
        if len(raw_vertices) != vc * VERTEX_STRIDE:
            raise ValueError("truncated old vertex block")
        blocks += struct.pack("<I", vc) + raw_vertices
        for uv in sub["uvs"]:
            blocks += bytes(4) + struct.pack("<2f", *uv) + bytes(VERTEX_STRIDE - 12)
        blocks += struct.pack("<I", ic)
        blocks += struct.pack("<%dH" % ic, *indices) if ic else b""

        # GTR2's per-triangle table (header 0x174/0x178) is consumed by the
        # engine's HAT builder (0x45dfd0 -> 0x5e7fd0/0x5e9640) and by
        # ray/collision helpers.  Each 36-byte record carries three u16 vertex
        # indices, mesh index (rewritten to entry pointer on load), a Table-B
        # plane index, plane constant, centroid xyz and bounding radius.
        # Engine face normal uses cross(v2-v0, v1-v0) (see triangle_table_a).
        table_a += triangle_table_a(sub["positions"], sub["faces"], mesh_index)

    tri_count = len(table_a) // 36
    tri_offset = cursor
    cursor += 4 + len(table_a) if table_a else 0
    obj_off = cursor

    out = bytearray(obj_off + len(mat_tail))
    out[0x18:MESH_TABLE_OFF] = data[0x18:MESH_TABLE_OFF]
    out[0x168:MESH_TABLE_OFF] = bytes(MESH_TABLE_OFF - 0x168)
    # Copy the source object name if present (new-layout name field at 0x194).
    if len(data) >= NAME_OFF + 64:
        out[NAME_OFF:NAME_OFF + 64] = data[NAME_OFF:NAME_OFF + 64]
    struct.pack_into("<II16s", out, 0, obj_off, flags, NEW_MAGIC)
    first = FIRST_RECORD
    # Four (count, offset) pairs: mesh table, triangle table (Table A),
    # optional Table B (absent -> count 0), and the vertex data base offset.
    vertex_base = records[0][4] if records else 0
    struct.pack_into("<10I", out, MESH_TABLE_OFF, len(subs), first,
                     tri_count, tri_offset if table_a else 0,
                     0, 0, 0, vertex_base, 0, 0)
    for i, rec in enumerate(records):
        struct.pack_into("<27I", out, first + i * RECORD_SIZE, *rec)
    start = first + len(subs) * RECORD_SIZE
    out[start:start + len(blocks)] = blocks
    if table_a:
        struct.pack_into("<I", out, tri_offset, 0)
        out[tri_offset + 4:tri_offset + 4 + len(table_a)] = table_a
    out[obj_off:] = mat_tail
    return normalize_material_tiers(bytes(out))


# Material-record field offsets (relative to record start), verified from
# the GTR2.exe material serializer file order (0x5e7350): name(64) @+0x00,
# flags @+0x40, tier1 (start,count) @+0x90/+0x94, tier1 shader string @+0x98,
# tier2 (start,count) @+0x198/+0x19c, tier2 shader string @+0x1a0,
# tier3 (start,count) @+0x2a0/+0x2a4, tier3 shader string @+0x2a8.
MAT_FLAGS_OFF = 0x40
MAT_T1_OFF = 0x90
MAT_T2_OFF = 0x198
MAT_T3_OFF = 0x2A0

# rFactor/RaceRoom-era material flag bits with no GTR2 target equivalent.
# 0x40000 is the rF1 "local material" bit: GTR2's global material lookup
# excludes entries carrying 0x40000 (`0x5e67f0` mask). Stock GTR2 never uses
# 0x40000 (0/5009 stock material names carry it), so it is cleared by
# default to keep converted entries global-consistent. For material names
# that are NOT in the stock global set, 0x40000 is SET instead, so GTR2
# treats them as local and does not look them up in the global table
# (which would throw "Error loading global material <name>").
# 0x2000/0x200 are the rF2 carbody and unique-local flags; cleared.
# 0x20000 is observed on RaceRoom/Race07-converted grass-blend materials
# (101 in RR2 Imola 2008) but absent from sampled stock GTR2 track
# materials (0/423 sampled); cleared as a non-stock bit.
MAT_FLAG_RF1_LOCAL = 0x00040000
MAT_FLAG_RF2_CARBODY = 0x00002000
MAT_FLAG_UNIQUE_LOCAL = 0x00000200
MAT_FLAG_RACEROOM_BLEND = 0x00020000
UNSUPPORTED_MAT_FLAGS = (
    MAT_FLAG_RF2_CARBODY | MAT_FLAG_UNIQUE_LOCAL
    | MAT_FLAG_RACEROOM_BLEND
)
# 0x40000 is handled separately by normalize_material_tiers (set when the
# material name is absent from the stock global set).

def _stock_global_materials() -> set[str]:
    '''Load the cached stock global-material-name set (built from GTR2Steam).'''
    path = Path(__file__).with_name("stock_global_materials.txt")
    if not path.is_file():
        return set()
    return {line.strip().upper() for line in path.read_text().splitlines()
            if line.strip()}


def _is_stock_global(name: str) -> bool:
    stock = _stock_global_materials()
    if not stock:
        return True  # no data: preserve old behaviour (clear the bit)
    return name.strip().upper() in stock


def normalize_material_tiers(data: bytes) -> bytes:
    """Rewrite material texture-tier starts to contiguous GTR2 ranges.

    GTR2's texture accessor (0x5e5260) bounds-checks indices against the
    stage-array count (tier1+tier2+tier3 counts) and returns null beyond
    it; scene instancing (0x616134) then dereferences null. Stock GTR2
    records are contiguous (tier2_start == tier1_start+tier1_count,
    tier3_start == tier2_start+tier2_count), but rF1-authored records
    copied verbatim by this bridge may not be (e.g. tier1=(0,1),
    tier2=(3,1), tier3=(4,3) with only 5 texture entries: tier3 indices
    4..6 exceed the array). Verified live: with contiguous starts the
    converted BMW BODY materials load and render in SHOWROOM.
    Counts and all other bytes are unchanged.
    """
    import gmt_format

    if len(data) < 8:
        return data
    out = bytearray(data)
    obj_off = struct.unpack_from("<I", out, 0)[0]
    if obj_off < 8 or obj_off + 8 > len(out):
        return data
    tail = bytes(out[obj_off:])
    _h0, _h1, count = struct.unpack_from("<HHI", tail, 0)
    if count <= 0 or count > 4096:
        return data
    starts = gmt_format._find_material_starts(tail, count)
    for s in starts:
        base = obj_off + s
        if base + MAT_T3_OFF + 8 > len(out):
            continue
        t1_start, t1_count = struct.unpack_from("<II", out, base + MAT_T1_OFF)
        t2_start, t2_count = struct.unpack_from("<II", out, base + MAT_T2_OFF)
        t3_start, t3_count = struct.unpack_from("<II", out, base + MAT_T3_OFF)
        if max(t1_start, t1_count, t2_start, t2_count, t3_start, t3_count) > 128:
            continue
        want_t2 = t1_start + t1_count
        want_t3 = want_t2 + t2_count if t3_count else t3_start
        changed = False
        if t2_start != want_t2:
            struct.pack_into("<I", out, base + MAT_T2_OFF, want_t2)
            changed = True
        if t3_count and t3_start != want_t3:
            struct.pack_into("<I", out, base + MAT_T3_OFF, want_t3)
            changed = True
        orig_flags = struct.unpack_from("<I", out, base + MAT_FLAGS_OFF)[0]
        # Clear the rF1 local bit first; re-set it only for names absent from
        # the stock global set (so GTR2 treats them as local, not global).
        flags = orig_flags & ~MAT_FLAG_RF1_LOCAL & ~UNSUPPORTED_MAT_FLAGS
        raw_name = bytes(out[base:base + 64]).split(b"\0", 1)[0].decode("latin-1", "replace").strip()
        if not _is_stock_global(raw_name):
            flags |= MAT_FLAG_RF1_LOCAL  # make it local: no global lookup
        if changed and t3_count:
            flags |= 0x40
        if flags != orig_flags:
            struct.pack_into("<I", out, base + MAT_FLAGS_OFF, flags)
    return bytes(out)


VERTEX_STRIDE = 32


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--gsc", action="store_true",
                    help="input is an ISI-encrypted GSC-family GMT member")
    args = ap.parse_args(argv)
    try:
        data = Path(args.input).read_bytes()
        if args.gsc:
            converted = gsc_member_to_gtr2(data)
            if converted is None:
                print("error: member failed geometry validation", file=sys.stderr)
                return 1
        else:
            converted = old_to_new(data)
        Path(args.output).write_bytes(converted)
    except (OSError, ValueError) as exc:
        print(f"gmt_layout: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
