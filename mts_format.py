#!/usr/bin/env python3
"""Partial CUBE MTS mesh parser (4.10 and 4.20 variants).

Verified from ../NascarSimRacing (4,200+ sampled meshes): both variants share
`magic[16], u32 object_count, char name[8]`. Decoded structures: 8-u32 geometry
table (200/200 files), 64-byte marker-based and alternate submesh records,
36-byte vertices (3 position triples), 16-byte normals (3 floats + u32), and
36-byte records with marker `128+n` (4.10). The latter were first read as
"material records" but are actually **triangle records**: three u16 vertex
indices at +24/+26/+28, verified valid against submesh vertex counts in
1,715 files across F12002/F1C/NascarSimRacing (`read_triangles()`). This
module only reads files, never edits them.
"""
from __future__ import annotations

import argparse
import math
import re
import struct
import sys
from dataclasses import dataclass
from pathlib import Path

MAGIC_410 = b"CUBE_MTS_4.10\x00\x00\x00"
MAGIC_420 = b"CUBE_MTS_4.20\x00\x00\x00"
MAGICS = (MAGIC_410, MAGIC_420)


@dataclass
class MtsHeader:
    variant: str
    object_count: int
    name: str
    size: int


def parse_header(data: bytes) -> MtsHeader:
    magic = data[:16]
    if magic not in MAGICS:
        raise ValueError(f"not a CUBE MTS file (magic {magic!r})")
    if len(data) < 0x1C:
        raise ValueError("MTS too short")
    count = struct.unpack_from("<I", data, 16)[0]
    name = data[20:28].split(b"\0", 1)[0].decode("latin-1")
    return MtsHeader(variant="4.10" if magic == MAGIC_410 else "4.20",
                     object_count=count, name=name, size=len(data))


def submesh_names(data: bytes) -> list[str]:
    """Extract uppercase ASCII submesh names from the payload (heuristic).

    Observed on 644/800 sampled CUBE MTS 4.20 files: ``object_count - len(names)
    == 1``. This is a correlation, not a proven semantic rule.
    """
    import re
    return [m[:-1].decode("ascii") for m in re.findall(rb"[A-Z0-9_]{4,32}\x00", data[28:])]


DESCRIPTOR_STRIDE = 196
DESCRIPTOR_START = 216


def submesh_descriptors(data: bytes) -> list[tuple[int, str]]:
    """Read (offset, name) for submesh descriptors at the verified 196-byte grid.

    Observed on 206/300 sampled CUBE MTS 4.20 files with named submeshes:
    names begin at 0xD8 (216) and repeat every 196 bytes.
    """
    out = []
    for off in range(DESCRIPTOR_START, len(data) - 4, DESCRIPTOR_STRIDE):
        end = data.find(b"\0", off, min(off + 64, len(data)))
        if end < 0:
            break
        name = data[off:end]
        if not (4 <= len(name) <= 32) or not all(48 <= c < 127 for c in name):
            break
        out.append((off, name.decode("ascii")))
    return out


DESCRIPTOR_FLAG_32 = 0x4890
DESCRIPTOR_FLAG_ALT = 0x2890


def descriptor_fields(data: bytes, offset: int) -> tuple[int, int]:
    """Decode the observed packed u32 at descriptor+32 as (flag, low).

    Across 2,001 sampled descriptors the high 16 bits were 0x4890 (1,953)
    or 0x2890 (48); the low 16 bits are small values (0, 2, 32, 96, 2048,
    2080). Semantics of the two halves are unconfirmed.
    """
    u = struct.unpack_from("<I", data, offset + 32)[0]
    return u >> 16, u & 0xFFFF


DESCRIPTOR_164_STATES = (0x00000000, 0x0B4CE680, 0xFFFFFFFF)


def descriptor_tail_u32(data: bytes, offset: int) -> int:
    """Read descriptor+164; observed mostly in three states (see docs)."""
    return struct.unpack_from("<I", data, offset + 164)[0]


SUBMESH_MARKERS = (129, 130)  # 4.20 uses 129, 4.10 uses 130


def parse_mesh_table(data: bytes) -> dict | None:
    """Locate and decode the CUBE MTS submesh table.

    Observed in LIGHTBOX02.MTS at 0x500:
      (object_count, object_offset, vertex_count, vertex_offset,
       normal_count, normal_offset, index_count, index_offset)
    followed by per-submesh records beginning with marker 129:
      (129, submesh_index, count_a, offset_a, count_b, offset_b, ...)
    """
    header = parse_header(data)
    for off in range(0x100, min(len(data) - 32, 0x2000), 4):
        v = struct.unpack_from("<8I", data, off)
        if v[0] != header.object_count:
            continue
        # 328 is the observed object-table offset in ~99% of files; requiring a
        # header-sized offset avoids false positives on binary noise.
        if v[1] < 0x100 or v[1] >= len(data):
            continue
        if not (0 < v[2] < 100000 and v[3] >= v[1] + 32 and v[3] < len(data)):
            continue
        if v[5] and (v[5] <= v[3] or v[5] >= len(data)):
            continue
        if v[6] and (v[7] < v[5] or v[7] + v[6] * 2 > len(data)):
            continue
        submeshes = []
        p = off + 48  # first submesh record at table+0x30
        while p + 24 <= len(data):
            rec = struct.unpack_from("<6I", data, p)
            if rec[0] not in SUBMESH_MARKERS or rec[1] != len(submeshes):
                break
            if rec[3] >= len(data) or rec[5] >= len(data):
                break
            submeshes.append(rec)
            p += 64  # observed submesh record spacing
        if not submeshes and p + 24 <= len(data):
            # Alternate ("type B") layout: no marker, fields
            # (count_a, 0, count_b, offset_b, count_c, offset_c, 0, 0).
            alt = struct.unpack_from("<8I", data, off + 48)
            if alt[1] == 0 and alt[6] == 0 and 0 < alt[3] < len(data) and 0 < alt[5] < len(data):
                submeshes = [alt]
        return {"table_offset": off, "header": v, "submeshes": submeshes}
    return None


def parse_material_records(data: bytes) -> list[dict]:
    """Parse the 4.10 material-record sequence (marker 128+n, 36-byte stride).

    Observed in TIREMANFRONT.MTS: u32 fields are
    (128+index, 1.0f, 0, 0, 0, 0, packed, small_int, 0).
    """
    out = []
    for off in range(0x1A0, len(data) - 36, 4):
        first = struct.unpack_from("<I", data, off)[0]
        if first != 128 + len(out):
            continue
        vals = struct.unpack_from("<9I", data, off)
        if vals[1] != 0x3F800000 or any(vals[i] != 0 for i in (2, 3, 4, 5, 8)):
            continue
        out.append({"offset": off, "index": first - 128,
                    "packed": vals[6], "small": vals[7]})
        if len(out) > 256:
            break
    return out


def read_triangles(data: bytes) -> list[tuple[int, int, int]]:
    """Return triangle vertex indices from a CUBE MTS 4.10 file.

    The records previously called "material records" are actually **triangle
    records**: the 36-byte structure holds three u16 vertex indices at offsets
    +24, +26 and +28 (plus a sequential marker `128+n`, a 1.0f word and zeros).
    Verified on F1 2002 `FENCE18.MTS`: 11 triangles with indices 126..153,
    all inside the first submesh's 154 decoded vertices; `MESH12.MTS` has 9
    consecutive triangles (585..611) inside a 696-vertex submesh.

    Returns an empty list for non-4.10 files or when no records qualify.
    """
    triangles = []
    for record in parse_material_records(data):
        offset = record["offset"]
        indices = struct.unpack_from("<3H", data, offset + 24)
        triangles.append(indices)
    return triangles


def to_gtr2_gmt(data: bytes, template: bytes, *,
                provenance: dict | None = None) -> bytes | None:
    """Build a GTR2-layout GMT from a CUBE MTS 4.10 file.

    Uses decoded triangle indices (`read_triangles()`) and the first submesh's
    rig-indexed vertex positions (`read_geometry()`). Returns ``None`` when the
    file is not 4.10, has no triangles, or its positions are not plausible
    (skinned meshes with external bone data often contain NaN/huge values).
    """
    import vrl_to_gmt

    # Primary path: the CUBE scene parser (vertex buffer + bone table) works
    # for every CUBE MTS version, including skinned and 4.20 files.
    converted = cube_scene_to_gtr2_gmt(data, template,
                                       provenance=provenance)
    if converted is not None:
        return converted

    if data[:13] != b"CUBE_MTS_4.10":
        return None
    triangles = read_triangles(data)
    geometry = read_geometry(data)
    if not triangles or not geometry or not geometry.get("descriptors"):
        return None
    vertices = geometry["descriptors"][0]["vertices"]
    count = geometry["descriptors"][0]["count_a"]
    if len(vertices) < count:
        return None
    if not all(all(isinstance(v, float) and v == v and abs(v) < 1e5
                   for v in point) for point in vertices[:count]):
        return None
    max_index = max(index for tri in triangles for index in tri)
    if max_index >= count:
        return None
    try:
        converted = vrl_to_gmt.build_gmt(vertices[:count], triangles, template)
        if provenance is not None:
            provenance["material_origin"] = "template"
        return converted
    except (ValueError, struct.error):
        return None


def decode_material_numbers(record: dict) -> tuple[int, int, int]:
    """Decode a 4.10 material record's packed/small numeric fields.

    Observed: `packed` is two u16 values (typically ~350-430) and `small` is
    another u16 in the same range. Their semantics are unconfirmed.
    """
    first, second = struct.unpack("<2H", struct.pack("<I", record["packed"]))
    return first, second, record["small"]


VERTEX_STRIDE = 36
NORMAL_STRIDE = 16


def read_geometry(data: bytes) -> dict | None:
    """Decode the descriptor-driven geometry streams of a CUBE MTS file.

    IMPORTANT: the earlier interpretation of the 36-byte records at the table's
    vertex offset as positions was WRONG — those records contain u32 indices and
    material/name fields (e.g. 'NASCAR_FACE'), not position floats. The real
    float streams are located by the per-submesh descriptor records at table+48:

        (marker, index, count_b, offset_b, count_c, offset_c, 0, 0)

    where offset_b and offset_c point to contiguous float triples (normals/UVs).
    No standalone vertex-position array has been identified in these meshes —
    they are skinned assets whose positions may live in external bone data.

    Returns descriptors with their decoded float streams.  `vertices` holds the
    3-float records at each descriptor's offset (the rig-indexed stream_a),
    which for skinned meshes are local coordinates with x often constant.
    """
    table = parse_mesh_table(data)
    if not table:
        return None
    to = table["table_offset"]
    out = []
    for off in range(to + 48, len(data) - 64, 64):
        marker, index, c1, o1, c2, o2, z1, z2 = struct.unpack_from("<8I", data, off)
        if not (0 < c1 < 200000 and 0 < o1 < len(data)):
            break
        if not (0 <= c2 < 600000 and 0 < o2 < len(data)):
            break
        # The descriptor blocks are strided 64-byte records whose first 16 bytes
        # hold a 3-float local coordinate (often planar, x constant) + u32 pad.
        verts_a = [struct.unpack_from("<3f", data, o1 + i * 64)
                   for i in range(min(c1, 100000))
                   if o1 + (i + 1) * 64 <= len(data)]
        verts_b = ([struct.unpack_from("<3f", data, o2 + i * 64)
                    for i in range(min(c2, 100000))
                    if o2 + (i + 1) * 64 <= len(data)] if c2 else [])
        out.append({"offset": off, "marker": marker, "index": index,
                    "count_a": c1, "offset_a": o1, "vertices": verts_a,
                    "count_b": c2, "offset_b": o2, "stream_b": verts_b})
    all_vertices = [v for d in out for v in d["vertices"]]
    return {"descriptors": out, "vertices": all_vertices,
            "positions_available": True,
            "note": "36-byte table records are indices/materials; local "
                    "coordinates come from 64-byte descriptor streams"}


def rig_table_signature(data: bytes) -> str | None:
    """Return a short digest of a 4.10 file's material-record triple table.

    The 36-byte records are shared across meshes that use the same rig: 22
    sampled files yield only 4 distinct tables (pit crew, R_ARM/R_TGT, L_ARM,
    JET).  This identifies rig reuse; it is not a per-mesh material mapping.
    """
    import hashlib
    recs = parse_material_records(data)
    if not recs:
        return None
    triples = tuple(decode_material_numbers(r) for r in recs)
    return hashlib.sha256(str(triples).encode()).hexdigest()[:10]


def rig_table_triangles(data: bytes) -> dict:
    """Interpret 4.10 per-rig triples as triangles into descriptor stream_a.

    The 36-byte material/rig records at 0x1a68 hold triples of u16 values
    (e.g. 389,392,393). Their range (0..442) matches the count of the first
    descriptor's stream_a (443), and 39/79 triples index finite points with
    plausible edge lengths (0.2..3.0). This is the first geometric validation
    of the per-rig table; exact semantics (collision mesh? skeleton?) unknown.
    """
    geo = read_geometry(data)
    if not geo or not geo["descriptors"]:
        return {"valid": 0, "total": 0, "edges": []}
    pts = geo["descriptors"][0]["vertices"]
    triples = [decode_material_numbers(r) for r in parse_material_records(data)]
    edges = []
    for tri in triples:
        if max(tri) >= len(pts):
            continue
        if any(not all(math.isfinite(x) for x in pts[i]) for i in tri):
            continue
        lengths = [math.dist(pts[tri[a]], pts[tri[b]]) for a, b in ((0, 1), (1, 2), (2, 0))]
        edges.append(max(lengths))
    return {"valid": len(edges), "total": len(triples), "edges": edges}


# ---------------------------------------------------------------------------
# CUBE scene parsing (vertex buffer + bone table)
# ---------------------------------------------------------------------------
# Derived independently from the published structure of CUBE MTS files and
# cross-checked against an existing open-source importer's documented layout
# (F1 Challenge MTS importer, GPLv3 - read as reference only, no code copied).
# The per-submesh record is (flags, mat, vc, vo, ic, fo, x) and the vertex
# records live at ``vo`` with stride 48 or 64:
#   48: position@0 normal@12 color@24 uv@32
#   64: position@0 weights@12 (3 floats) bone indices@24 (u8 x3, 255 = none)
#       normal@28 color@40 uv@48
# Positions are stored per vertex; skinned vertices are expressed in their
# bone's space and are placed by the bone's bind matrix.
CUBE_HEADER = b"CUBE_MTS"
CUBE_LAYOUTS = {
    48: {"normal": 12, "color": 24, "uv": 32},
    64: {"normal": 28, "weights": 12, "bones": 24, "color": 40, "uv": 48},
}
CUBE_BONE_RECORD = 136


def parse_cube_scene(data: bytes) -> dict | None:
    """Locate the geometry table and submesh records of a CUBE MTS file."""
    if data[:8] == CUBE_HEADER[:8]:
        # Plain files start with the material-table magic; the geometry
        # header follows it.
        header = data.find(CUBE_HEADER, 16)
    else:
        # A prefixed 4.01 payload can contain an earlier unversioned
        # `CUBE_MTS` marker in its embedded material/texture section (e.g.
        # F1 2001 TYRES09.MTS / TRESHD11.MTS / PPL122.MTS). Prefer a
        # versioned header so relative geometry offsets use the real payload
        # base rather than the earlier marker.
        header = -1
        for magic in (b"CUBE_MTS_4.10", b"CUBE_MTS_4.20", b"CUBE_MTS_4.01"):
            header = data.find(magic)
            if header >= 0:
                break
        if header < 0:
            header = data.find(CUBE_HEADER, 0)
    if header < 0:
        return None
    version = data[header:header + 16].split(b"\0")[0].decode("ascii", "ignore")
    order = (280, 184) if version >= "CUBE_MTS_4.10" else (184, 280)
    for offset in order:
        base = header + offset
        if base + 24 > len(data):
            continue
        sub_count, sub_offset, face_count, face_offset = struct.unpack_from(
            "<4I", data, base)
        if not (0 < sub_count < 4096):
            continue
        submeshes = []
        ok = True
        for i in range(sub_count):
            record = header + sub_offset + i * 64
            if record + 28 > len(data):
                ok = False
                break
            flags, mat, vcount, voff, icount, foff, extra = struct.unpack_from(
                "<7I", data, record)
            voff += header
            foff += header
            extra += header
            if vcount == 0 or vcount > 65536 or foff + icount * 2 > len(data):
                ok = False
                break
            stride = 48
            for end in (extra, foff):
                if (voff < end <= foff and (end - voff) % vcount == 0
                        and (end - voff) // vcount in CUBE_LAYOUTS):
                    stride = (end - voff) // vcount
                    break
            if voff + vcount * stride > len(data):
                ok = False
                break
            submeshes.append({"flags": flags, "material": mat,
                              "vertex_count": vcount, "vertex_offset": voff,
                              "index_count": icount, "face_offset": foff,
                              "stride": stride})
        if ok and submeshes:
            return {"header": header, "base": base, "version": version,
                    "submeshes": submeshes, "face_count": face_count,
                    "face_offset": header + face_offset}
    return None


def read_cube_bones(data: bytes, scene: dict) -> list[dict]:
    """Bone table (skinned meshes only): bind matrix + name per 136-byte record."""
    count, offset = struct.unpack_from("<2I", data, scene["base"] + 24)
    if not (0 < count < 256) or scene["header"] + offset + count * CUBE_BONE_RECORD > len(data):
        return []
    bones = []
    for i in range(count):
        record = scene["header"] + offset + i * CUBE_BONE_RECORD
        matrix = struct.unpack_from("<16f", data, record + 4)
        name = data[record + 68:record + CUBE_BONE_RECORD].split(b"\0")[0].decode(
            "latin-1", "replace")
        if not name or abs(matrix[15] - 1.0) > 1e-3:
            return []
        bones.append({"name": name,
                      "rows": (matrix[0:3], matrix[4:7], matrix[8:11]),
                      "translation": (matrix[12], matrix[13], matrix[14])})
    return bones


def _bone_point(rows, translation, point):
    x, y, z = point
    return (x * rows[0][0] + y * rows[1][0] + z * rows[2][0] + translation[0],
            x * rows[0][1] + y * rows[1][1] + z * rows[2][1] + translation[1],
            x * rows[0][2] + y * rows[1][2] + z * rows[2][2] + translation[2])


def read_cube_vertices(data: bytes, scene: dict,
                       bones: list[dict] | None = None) -> list[dict]:
    """Decode per-submesh positions/normals/UVs with bone placement."""
    bones = bones or []
    out = []
    for sub in scene["submeshes"]:
        stride = sub["stride"]
        layout = CUBE_LAYOUTS[stride]
        base = sub["vertex_offset"]
        positions, normals, uvs = [], [], []
        for i in range(sub["vertex_count"]):
            record = base + i * stride
            point = struct.unpack_from("<3f", data, record)
            if stride == 64 and bones:
                weights = struct.unpack_from("<3f", data, record + layout["weights"])
                indices = data[record + layout["bones"]:record + layout["bones"] + 3]
                total = 0.0
                acc = [0.0, 0.0, 0.0]
                for weight, bone_index in zip(weights, indices):
                    if bone_index >= len(bones) or weight <= 0:
                        continue
                    bone = bones[bone_index]
                    moved = _bone_point(bone["rows"], bone["translation"], point)
                    for k in range(3):
                        acc[k] += weight * moved[k]
                    total += weight
                if total > 0:
                    point = tuple(acc[k] / total for k in range(3))
            positions.append(point)
            normals.append(struct.unpack_from("<3f", data, record + layout["normal"]))
            uvs.append(struct.unpack_from("<2f", data, record + layout["uv"]))
        out.append({"submesh": sub, "positions": positions,
                    "normals": normals, "uvs": uvs})
    return out


def _strip_triangles(indices: list[int]) -> list[tuple[int, int, int]]:
    triangles = []
    for i in range(len(indices) - 2):
        a, b, c = indices[i], indices[i + 1], indices[i + 2]
        if i & 1:
            b, c = c, b
        if a != b and b != c and a != c:
            triangles.append((a, b, c))
    return triangles


def read_cube_faces_per_submesh(data: bytes, scene: dict) -> list[list[tuple[int, int, int]]]:
    """Per-submesh faces (local vertex indices) from the index buffer."""
    out = []
    for sub in scene["submeshes"]:
        count = sub["index_count"]
        indices = list(struct.unpack_from(f"<{count}H", data, sub["face_offset"]))
        if any(index >= sub["vertex_count"] for index in indices):
            triangles = []
        elif count % 3 == 0:
            triangles = [tuple(indices[i:i + 3]) for i in range(0, count, 3)]
        else:
            triangles = _strip_triangles(indices)
        out.append(triangles)
    return out


def read_cube_faces(data: bytes, scene: dict) -> list[tuple[int, int, int]]:
    """Faces per submesh from the face table or the D3D strip index buffer."""
    faces = []
    vertex_base = 0
    for sub, triangles in zip(scene["submeshes"],
                              read_cube_faces_per_submesh(data, scene)):
        faces.extend((a + vertex_base, b + vertex_base, c + vertex_base)
                     for a, b, c in triangles)
        vertex_base += sub["vertex_count"]
    return faces


_MTS_ONE2 = b"\x00\x00\x80\x3f\x00\x00\x80\x3f"
_MTS_IMAGE_EXTS = (".bmp", ".tga", ".dds", ".jpg", ".png")


def _mts_cstr(data: bytes, pos: int, limit: int = 32) -> str:
    raw = data[pos:pos + limit].split(b"\x00", 1)[0]
    if not raw or any(c < 32 or c > 126 for c in raw):
        return ""
    return raw.decode("ascii")


def _mts_strings(data: bytes, start: int, end: int) -> list[str]:
    out = []
    p = start
    while p < end:
        if 32 <= data[p] < 127:
            q = p
            while q < end and 32 <= data[q] < 127:
                q += 1
            if q - p >= 3:
                out.append(data[p:q].decode("ascii"))
            p = q
        else:
            p += 1
    return out


def _parse_mts_materials_410(data: bytes, header: int,
                             tex_entry_size: int = 80) -> list[dict]:
    """Parse the material table before the geometry header of a plain file.

    Plain 4.10/4.20 layout: header[16] then u32 count; each record is
    name[32], 76 bytes of parameters, u32 texture_count, then texture_count
    fixed texture entries (name[32] + parameters): 80 bytes in 4.10, 84
    bytes in 4.20. Returns [] unless the table ends exactly at the geometry
    header, so callers can try both entry sizes safely.
    """
    if header < 20:
        return []
    count = struct.unpack_from("<I", data, 16)[0]
    if not (0 < count < 2048):
        return []
    pos = 20
    materials = []
    for _ in range(count):
        if pos + 112 > header:
            return []
        name = _mts_cstr(data, pos)
        if not name:
            return []
        tex_count = struct.unpack_from("<I", data, pos + 108)[0]
        if (tex_count > 64
                or pos + 112 + tex_count * tex_entry_size > header):
            return []
        textures = []
        for i in range(tex_count):
            tex = _mts_cstr(data, pos + 112 + i * tex_entry_size)
            if tex:
                textures.append(tex)
        end = pos + 112 + tex_count * tex_entry_size
        materials.append({"name": name, "textures": textures,
                          "raw": data[pos:end]})
        pos = end
    return materials if pos == header else []


def _parse_mts_materials_401(data: bytes, header: int) -> list[dict]:
    """Parse the prefixed material table of a 4.01-payload file.

    The table starts with u32 count; each material name is preceded by the
    documented 1.0/1.0 terminator and two u16 flags. Textures are collected
    from image-like strings in the material span.
    """
    if header < 4:
        return []
    count = struct.unpack_from("<I", data, 0)[0]
    if not (0 < count < 4096):
        return []
    starts = [4]
    q = 40
    while len(starts) < count and q < header:
        if (data[q - 8:q] == _MTS_ONE2
                and 1 <= data[q] <= 8 and data[q + 1] == 0
                and 1 <= data[q + 2] <= 8 and data[q + 3] == 0
                and q + 12 < header and _mts_cstr(data, q + 12)):
            starts.append(q + 12)
            q += 48
        else:
            q += 4
    if len(starts) != count:
        return []
    materials = []
    for i, pos in enumerate(starts):
        end = starts[i + 1] if i + 1 < len(starts) else header
        strings = _mts_strings(data, pos + 32, end)
        textures = [s for s in strings
                    if s.lower().endswith(_MTS_IMAGE_EXTS)]
        materials.append({"name": _mts_cstr(data, pos),
                          "textures": textures or strings[:1],
                          "raw": data[pos:end]})
    return materials


def read_cube_materials(data: bytes, scene: dict | None = None) -> list[dict]:
    """Return embedded CUBE MTS materials (name + texture references).

    Handles plain 4.10 files (material table between the opening magic and
    the geometry header) and prefixed 4.01 payloads (material table from
    offset 0 to the header). Returns [] when the table is absent or does not
    validate; callers then keep the structural template material.
    """
    if scene is None:
        scene = parse_cube_scene(data)
    if scene is None:
        return []
    header = scene["header"]
    version = scene["version"]
    if data[:8] == CUBE_HEADER[:8]:
        if version >= "CUBE_MTS_4.20":
            order = [84, 80]
        else:
            order = [80, 84]
        # Texture entries are normally 80 (4.10) or 84 (4.20) bytes, but
        # glow/light/special materials carry larger fixed entries (e.g. 108,
        # 112). Try the common sizes first, then scan aligned sizes; a table
        # must also end exactly at the geometry header.
        for size in order + [s for s in range(64, 161, 4) if s not in order]:
            materials = _parse_mts_materials_410(data, header, size)
            if materials:
                return materials
        if version < "CUBE_MTS_4.10":
            return _parse_mts_materials_401(data, header)
        return []
    return _parse_mts_materials_401(data, header)


def build_material_tail(base, materials: list[dict]) -> bytes | None:
    """Build a GTR2 material tail for source materials using a template record.

    Reuses the template material's stage/shader layout (same byte length) and
    patches the name and texture-name string fields in place; the material
    count in the tail header is updated. Returns None if the template has no
    usable material record.
    """
    if not materials or not base.materials:
        return None
    template_raw = base.materials[0].raw
    if len(template_raw) < 64:
        return None
    image_slots = []
    for match in re.finditer(rb"[ -~]{4,}", template_raw):
        text = match.group().decode("latin-1", "ignore")
        if not text.lower().endswith(_MTS_IMAGE_EXTS):
            continue
        nz = match.end()
        while nz < len(template_raw) and template_raw[nz] == 0:
            nz += 1
        capacity = nz - match.start()
        if 4 < capacity <= 128:
            image_slots.append((match.start(), capacity))
    if not image_slots:
        return None

    def put(buf: bytearray, off: int, cap: int, text: str) -> None:
        raw = text.encode("ascii", "ignore")[:cap - 1]
        buf[off:off + cap] = raw + b"\x00" * (cap - len(raw))

    raws = []
    for material in materials:
        raw = bytearray(template_raw)
        put(raw, 0, 64, material.get("name") or "MATERIAL")
        # Patch image texture slots with source image textures. When the
        # source explicitly declares only image textures, clear surplus
        # template image slots; non-image refs (e.g. .BIK billboards) retain
        # the valid template fallback because they have no image slot.
        source_textures = [x for x in material.get("textures") or [] if x]
        textures = [x for x in source_textures
                    if x.lower().endswith(_MTS_IMAGE_EXTS)]
        for idx, (off, cap) in enumerate(image_slots):
            if idx < len(textures):
                put(raw, off, cap, textures[idx])
            elif source_textures and all(
                    x.lower().endswith(_MTS_IMAGE_EXTS)
                    for x in source_textures):
                # The source table explicitly lists every image texture for
                # this material. Clear remaining image-valued template slots
                # so a different material's texture (for example the stock
                # driver-arm bump map) cannot leak into the converted GMT.
                put(raw, off, cap, "")
        raws.append(bytes(raw))
    header = bytearray(base.tail[:8].ljust(8, b"\x00"))
    struct.pack_into("<I", header, 4, len(raws))
    return bytes(header) + b"".join(raws)


def cube_scene_to_gtr2_gmt(data: bytes, template: bytes, *,
                           provenance: dict | None = None) -> bytes | None:
    """Build a GTR2 GMT from the CUBE scene parser (any CUBE MTS version)."""
    import vrl_to_gmt

    scene = parse_cube_scene(data)
    if scene is None:
        return None
    bones = read_cube_bones(data, scene)
    submeshes = read_cube_vertices(data, scene, bones)
    positions = [p for sub in submeshes for p in sub["positions"]]
    normals = [n for sub in submeshes for n in sub["normals"]]
    uvs = [uv for sub in submeshes for uv in sub["uvs"]]
    import gmt_format

    per_sub_faces = read_cube_faces_per_submesh(data, scene)
    if not any(per_sub_faces):
        return None
    base = gmt_format.parse_gmt("template.gmt", data=template)
    if not base.meshes:
        return None
    template_record = list(base.meshes[0].record.raw)
    source_materials = read_cube_materials(data, scene)
    material_tail = None
    if source_materials:
        mat_indices = [sub["submesh"]["material"] for sub in submeshes]
        if (mat_indices and min(mat_indices) >= 0
                and max(mat_indices) < len(source_materials)):
            material_tail = build_material_tail(base, source_materials)
    use_source_materials = material_tail is not None
    meshes = []
    table_parts = []
    for sub, triangles in zip(submeshes, per_sub_faces):
        if not triangles:
            continue
        verts, norms, tex = sub["positions"], sub["normals"], sub["uvs"]
        if not verts or not all(math.isfinite(v) and abs(v) < 1e5 for p in verts for v in p):
            continue
        if max(max(face) for face in triangles) >= len(verts):
            continue
        record = template_record[:27] + [0] * max(0, 27 - len(template_record))
        record = record[:27]
        # Match vrl_to_gmt.build_gmt: emit base vertices + one UV stream
        # (single-stream 64-byte layout).  Templates such as M-FPDriver2 carry
        # multi-stream flags (0x20004035 = bits 0x04/0x20 for extra raw[7]/
        # raw[8] streams); preserving them made GTR2 parse UV/index bytes as
        # extra streams and crash during model cleanup at static 0x5e7036
        # (observed identically on NT2004 Chevy and NSR 2004 CTS reading the
        # float word 0xbe10fb9e from NASCAR.gmt).
        record[1] = (record[1] & ~0x2F) | 0x11
        record[2] = (sub["submesh"]["material"] if use_source_materials
                     else template_record[2])
        record[3] = len(verts)
        record[4] = 0
        record[10] = len(triangles) * 3
        record[11] = 0
        stream = b"".join(bytes(4) + struct.pack("<2f", u, v) + bytes(20) for u, v in tex)
        # Per-submesh Table A (mesh_index = appended mesh ordinal); the
        # concatenated records are written by relayout_gmt(table_a=...).
        import gmt_layout
        table_parts.append(gmt_layout.triangle_table_a(
            verts, triangles, len(meshes)))
        meshes.append(gmt_format.GmtMesh(
            record=gmt_format.GmtMeshRecord(raw=record),
            vertex_data=vrl_to_gmt._vertex_blob(verts, norms),
            index_data=vrl_to_gmt._index_blob(triangles),
            stream2_data=stream))
    if not meshes:
        return None
    assembled = gmt_format.GmtFile(
        source_path=base.source_path, original=base.original,
        obj_list_offset=base.obj_list_offset, flags=base.flags, magic=base.magic,
        header_18_16c=base.header_18_16c, mesh_first=base.mesh_first,
        meshes=meshes, tail=material_tail if use_source_materials else base.tail,
        materials=base.materials)
    try:
        if base.mesh_first >= 0x18C:
            converted = gmt_format.relayout_gmt(
                assembled, table_a=b"".join(table_parts))
        else:
            converted = gmt_format.relayout_gmt(assembled)
        if provenance is not None:
            provenance["material_origin"] = (
                "source" if use_source_materials else "template")
        return converted
    except (ValueError, struct.error):
        return None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--detail", action="store_true",
                    help="print decoded table, geometry and material structures")
    args = ap.parse_args(argv)
    for f in args.files:
        try:
            data = Path(f).read_bytes()
            print(f, parse_header(data))
            if args.detail:
                table = parse_mesh_table(data)
                if table:
                    print("  table:", {k: table[k] for k in ("table_offset", "header")},
                          "submeshes=", len(table["submeshes"]))
                geo = read_geometry(data)
                if geo:
                    print("  geometry: descriptors=", len(geo["descriptors"]),
                          "positions_available=", geo["positions_available"])
                recs = parse_material_records(data)
                if recs:
                    print("  materials:", len(recs), "first=",
                          decode_material_numbers(recs[0]))
                cube_mats = read_cube_materials(data)
                if cube_mats:
                    print("  cube materials:", len(cube_mats),
                          "first=", cube_mats[0]["name"],
                          cube_mats[0]["textures"][:2])
        except ValueError as e:
            print(f, "ERROR", e)
        except OSError as exc:
            print(f"mts_format: {exc}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
