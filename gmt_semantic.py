#!/usr/bin/env python3
"""Format-level GMT submesh decoder (GTR2 and rFactor 1 layouts).

Both layouts store a per-submesh header whose u32 magic has a high word of
0x2000 (triangle list) or 0x0000 (strip), and a low word of 0x4011, 0x4015
or 0x4035.  The remaining header fields are at layout-specific offsets.
Vertices are 32-byte records whose first three floats are the position;
UVs live in a separate 32-byte stream; indices are u16 after a 4-byte lead.

This module implements the format observations independently; it does not
copy code from any third-party implementation.  It only reads files.
"""
from __future__ import annotations

import math

import struct
import sys
from pathlib import Path

# GSC-encrypted GMTs (Automobilista/StockCarExtreme/GameStockCar/Copa) that
# decode to old-layout submeshes carry this near-magic at offset 0x1D4 after
# ISI decryption — byte 13 is 0xa8 instead of the standard 0xa6.
GSC_NEAR_MAGIC = bytes.fromhex("c8cfd2d8ced8e6c3d6ded8bebba8bf90")


def is_gsc_decodable(data: bytes) -> bool:
    """Cheap pre-filter: True if an ISI-decrypted GSC GMT has old-layout meshes.

    Corpus-verified on a 200-file sample across four GSC corpora: precision
    0.91, recall 1.00, specificity 0.995 versus ``read_gmt()['submeshes']``.
    Avoids full submesh scans on the ~95% of files with a distinct layout.
    """
    return len(data) >= 0x1E4 and data[0x1D4:0x1D4+16] == GSC_NEAR_MAGIC


MAGIC_HI = (0x2000, 0x0000)
MAGIC_LO = (0x4001, 0x4011, 0x4013, 0x4015, 0x4031, 0x4035,
            0x6011, 0x6015, 0x6035)

SCHEMAS = {
    "gtr2": dict(id=0x04, v_count=0x08, v_off=0x0C, uv_off=0x14,
                 i_count=0x24, i_off=0x28, uv_sub_off=0),
    "rf1": dict(id=0x08, v_count=0x18, v_off=0x04, uv_off=0x0C,
                i_count=0x20, i_off=0x24, uv_sub_off=0),
}

VERTEX_STRIDE = 32
UV_STRIDE = 32


def _field(data: bytes, pos: int, offset: int) -> int:
    return struct.unpack_from("<I", data, pos + offset)[0]


def find_submeshes(data: bytes) -> list[dict]:
    """Scan for valid per-submesh headers in either layout."""
    out = []
    size = len(data)
    # Only a few u32 magic values can start a submesh header. Searching for
    # their byte patterns with bytes.find() runs at C speed. Headers are
    # normally 4-byte aligned, but a few old-layout members place all records
    # on a 2-byte boundary (e.g. Top Race/TC 2000 Baires JET.GMT has its
    # descriptor at 0x2EE), so scan every byte offset and rely on the strict
    # field/bounds validation below to reject accidental matches.
    patterns = [struct.pack("<I", (hi << 16) | lo)
                for hi in MAGIC_HI for lo in MAGIC_LO]
    positions = set()
    for pattern in patterns:
        start = 0
        while True:
            index = data.find(pattern, start)
            if index < 0:
                break
            if index < max(0, size - 0x30):
                positions.add(index)
            start = index + 1
    for pos in sorted(positions):
        magic = struct.unpack_from("<I", data, pos)[0]
        hi, lo = magic >> 16, magic & 0xFFFF
        if hi not in MAGIC_HI or lo not in MAGIC_LO:
            continue
        for name, schema in SCHEMAS.items():
            fields = (schema["id"], schema["v_count"], schema["v_off"],
                      schema["uv_off"], schema["i_count"], schema["i_off"])
            if pos + max(fields) + 4 > size:
                continue
            vc = _field(data, pos, schema["v_count"])
            vo = _field(data, pos, schema["v_off"])
            uo = _field(data, pos, schema["uv_off"])
            ic = _field(data, pos, schema["i_count"])
            io = _field(data, pos, schema["i_off"])
            if not (0 < vc < 200000 and 0 < ic < 600000):
                continue
            if vo == 0 or io == 0 or vo <= pos or io <= pos:
                continue
            if vo + 4 + vc * VERTEX_STRIDE > size:
                continue
            if io + 4 + ic * 2 > size:
                continue
            if uo and uo + 4 + vc * UV_STRIDE > size:
                continue
            out.append({"offset": pos, "schema": name, "id": _field(data, pos, schema["id"]),
                        "is_strip": hi == 0x0000, "v_count": vc, "v_off": vo,
                        "uv_off": uo, "i_count": ic, "i_off": io,
                        "uv_sub_off": schema["uv_sub_off"]})
            break
    return out


def read_positions(data: bytes, sub: dict) -> list[tuple[float, float, float]]:
    start = sub["v_off"] + 4
    return [struct.unpack_from("<3f", data, start + i * VERTEX_STRIDE)
            for i in range(sub["v_count"])]


def read_uvs(data: bytes, sub: dict) -> list[tuple[float, float]]:
    if not sub["uv_off"]:
        return [(0.0, 0.0)] * sub["v_count"]
    start = sub["uv_off"] + 4
    return [struct.unpack_from("<2f", data, start + i * UV_STRIDE + sub["uv_sub_off"])
            for i in range(sub["v_count"])]


def _is_sequential(data: bytes, sub: dict) -> bool:
    start = sub["i_off"] + 4
    for i in range(min(20, sub["i_count"])):
        if struct.unpack_from("<H", data, start + i * 2)[0] != i:
            return False
    return True


def read_faces(data: bytes, sub: dict) -> list[tuple[int, int, int]]:
    ic, io, vc = sub["i_count"], sub["i_off"], sub["v_count"]
    if ic == 0 or _is_sequential(data, sub):
        return [(i, i + 1, i + 2) for i in range(0, vc - 2, 3)]
    start = io + 4
    raw = [struct.unpack_from("<H", data, start + i * 2)[0] for i in range(ic)]
    if sub["is_strip"]:
        faces = [(raw[i], raw[i + 2], raw[i + 1]) if i % 2
                 else (raw[i], raw[i + 1], raw[i + 2])
                 for i in range(len(raw) - 2)]
    else:
        faces = [(raw[i], raw[i + 1], raw[i + 2]) for i in range(0, len(raw) - 2, 3)]
    return [f for f in faces if max(f) < vc and len(set(f)) == 3]


def read_gmt(data: bytes) -> dict:
    """Decode all submeshes of a GMT into a layout-independent representation."""
    subs = []
    for sub in find_submeshes(data):
        item = dict(sub)
        item["positions"] = read_positions(data, sub)
        item["uvs"] = read_uvs(data, sub)
        item["faces"] = read_faces(data, sub)
        subs.append(item)
    return {"submeshes": subs,
            "vertex_count": sum(len(s["positions"]) for s in subs),
            "face_count": sum(len(s["faces"]) for s in subs)}


def read_gtr1_geometry(data: bytes) -> list[dict] | None:
    """Decode geometry behind GTR1 third-magic GMT descriptors.

    Each descriptor from :func:`read_gtr1_descriptors` points to 48-byte
    vertex records (12 floats) and a u16 index list. Corpus-verified on 600
    descriptors: all indices are below the vertex count, and vertex fields
    0-3 and 8-11 are finite with |v| < 1e6 in 4,467/4,467 sampled records.
    Fields 4-6 are unit normals in 20,164/20,164 finite records and are
    exposed as ``normals`` (None for NaN records). Field 7 is a mostly-NaN
    sentinel (4,330/4,467) and is not validated.
    """
    descriptors = read_gtr1_descriptors(data)
    if not descriptors:
        return None
    result = []
    for desc in descriptors:
        vc, ic = desc["v_count"], desc["i_count"]
        if vc <= 0 or ic < 0 or desc["v_off"] + vc * 48 > len(data) or \
                desc["i_off"] + ic * 2 > len(data):
            return None
        vertices = [struct.unpack_from("<12f", data, desc["v_off"] + i * 48)
                    for i in range(vc)]
        indices = struct.unpack_from(f"<{ic}H", data, desc["i_off"])
        if any(i >= vc for i in indices):
            return None
        item = dict(desc)
        item["vertices"] = vertices
        item["indices"] = indices
        item["normals"] = [v[4:7] if all(math.isfinite(x) for x in v[4:7])
                           else None for v in vertices]
        result.append(item)
    return result


def validate_gtr1_geometry(item: dict) -> list[str]:
    """Check the corpus-verified invariants of one decoded descriptor."""
    problems: list[str] = []
    if any(i >= item["v_count"] for i in item["indices"]):
        problems.append("vertex index out of range")
    for n, vertex in enumerate(item["vertices"]):
        for field in (0, 1, 2, 3, 8, 9, 10, 11):
            value = vertex[field]
            if not math.isfinite(value) or abs(value) >= 1e6:
                problems.append(f"vertex {n} field {field} invalid")
                return problems
    for n, normal in enumerate(item["normals"]):
        if normal is not None and abs(math.sqrt(sum(x * x for x in normal)) - 1) >= 0.01:
            problems.append(f"vertex {n} normal is not unit length")
            return problems
    return problems


def gtr1_triangle_coherence(item: dict, fields: tuple[int, ...] = (1, 2, 3),
                            seed: int = 3) -> float | None:
    """Ratio of triangle-adjacent to random distance in a vertex field triple.

    Corpus-verified on 400 GTR1 third-magic descriptors: median 0.439 for
    fields (1,2,3) versus 0.803 for fields (9,10,11), supporting spatial
    (position-like) coherence of the former. This is calibrated evidence,
    not a strict semantic label — texture seams and smooth shading can also
    produce coherence.
    """
    vertices, indices = item["vertices"], item["indices"]
    if len(indices) < 30 or len(indices) % 3:
        return None
    import random
    rng = random.Random(seed)
    limit = min(len(indices), 3000)
    edges = []
    for i in range(0, limit - 2, 3):
        a, b, c = indices[i], indices[i + 1], indices[i + 2]
        for pair in ((a, b), (a, c)):
            if pair[0] < len(vertices) and pair[1] < len(vertices) and pair[0] != pair[1]:
                edges.append(pair)
    if len(edges) < 20:
        return None
    pairs = [(rng.randrange(len(vertices)), rng.randrange(len(vertices)))
             for _ in edges]

    def distance(pair):
        a, b = vertices[pair[0]], vertices[pair[1]]
        return math.sqrt(sum((a[k] - b[k]) ** 2 for k in fields))

    adjacent = sum(distance(p) for p in edges) / len(edges)
    random_d = sum(distance(p) for p in pairs) / len(pairs)
    return adjacent / random_d if random_d > 1e-9 else None


GSC_OPAQUE_FLAGS = (0x04000020, 0x20, 0)


def opaque_gsc_flags(data: bytes) -> int | None:
    """Read the flags word at +4 of an ISI-decrypted opaque GSC GMT.

    Corpus-verified on 800 opaque members across all four GSC corpora: the
    u32 at +4 takes one of `0x04000020` (600), `0x20` (162) or `0` (20) in
    782/800 files. It is a structural marker only — no decoder is implied.
    """
    if len(data) < 8:
        return None
    return struct.unpack_from("<I", data, 4)[0]


OLD_GMT_MAGIC = bytes.fromhex("c8cfd2d8ced8e6c3d6ded8bebba8bf90")
SUBMESH_MAGICS = (0x20004011, 0x20004015, 0x20004031, 0x20004035)


def gsc_xor_magic_key(data: bytes) -> int | None:
    """Return the one-byte XOR mask applied to the file-level GMT magic.

    For 188/200 opaque GSC GMTs sampled from four corpora, all 16 bytes at
    0x1D4 equal ``OLD_GMT_MAGIC ^ K`` for a single constant K. Detection is
    deterministic; it does **not** imply that the rest of the file uses K.
    """
    if len(data) < 0x1E4:
        return None
    key = data[0x1D4] ^ OLD_GMT_MAGIC[0]
    if all(data[0x1D4 + i] ^ key == OLD_GMT_MAGIC[i] for i in range(16)):
        return key
    return None


def gsc_masked_submeshes(data: bytes) -> list[tuple[int, int, int]]:
    """Find submesh headers hidden behind a one-byte XOR mask.

    Returns ``(offset, mask, magic)`` triples. The 4-byte magic relation is
    strong enough to avoid false positives: with mask K, bytes must satisfy
    ``d[i+1]^K == 0x40``, ``d[i+2]^K == 0`` and ``d[i+3]^K == 0x20``.
    """
    hits = []
    for pos in range(len(data) - 4):
        mask = data[pos + 2]
        if data[pos + 1] ^ mask != 0x40 or data[pos + 3] ^ mask != 0x20:
            continue
        magic = int.from_bytes(bytes(b ^ mask for b in data[pos:pos + 4]), "little")
        if magic in SUBMESH_MAGICS:
            hits.append((pos, mask, magic))
    return hits


def decode_gsc_xor_gmt(data: bytes) -> tuple[bytes, int] | None:
    """Historical artifact path: undo a whole-file XOR on a skip=1 decryption.

    Retained only for analysing the earlier incorrect ISI skip assumption.
    It restores file/submesh *structure* but not geometry.  Use
    :func:`decode_gsc_member` on the original encrypted member for real
    vertex positions, indices and faces.
    """
    mask = gsc_xor_magic_key(data)
    if mask is None:
        return None
    decoded = bytes(b ^ mask for b in data)
    try:
        info = read_gmt(decoded)
    except Exception:
        return None
    if not info.get("submeshes"):
        return None
    return decoded, mask


def decode_gsc_member(encrypted: bytes) -> dict | None:
    """Decode an ISI-encrypted GSC-family GMT member to real geometry.

    The correct ISI decryption skip for these members is **4**.  Using skip=1
    (the historical assumption) leaves a spurious per-file XOR layer that
    corrupts the bulk vertex/index regions; the earlier "region mask"
    investigation was an artifact of that wrong parameter.

    Verified on 150/150 sampled members across Automobilista, StockCarExtreme,
    GameStockCar and Copa Petrobras de Marcas: all have submeshes, plausible
    positions and faces.  Returns ``None`` if any quality gate fails.
    """
    from isi_crypt import decrypt_bytes  # local import avoids module cycles
    try:
        data = decrypt_bytes(encrypted, 4)
    except ValueError:
        # Not ISI-encrypted (e.g. plain old-layout members): a quality-gate
        # failure, not an error.
        return None
    try:
        info = read_gmt(data)
        quality = read_gsc_geometry(data)
    except Exception:
        return None
    q = quality.get("quality") if quality else None
    if not info.get("submeshes") or not q or not q.get("plausible_positions") \
            or not q.get("face_count"):
        return None
    return {**info, "quality": q, "data": data}


def read_gsc_geometry(data: bytes) -> dict | None:
    """Decode geometry from an ISI-decrypted, decodable GSC old-layout GMT.

    Returns the standard ``read_gmt()`` dict plus a ``quality`` assessment.
    Corpus-verified on 18 decodable files across four GSC corpora: 16/18 have
    all-finite positions, 11/18 all-plausible (|v|<1e6), 12/18 have faces.
    Files failing those checks (e.g. ARMCO04.GMT) contain degenerate/corrupt
    vertex streams; they are flagged, not silently trusted.
    """
    if not is_gsc_decodable(data):
        return None
    result = read_gmt(data)
    positions = [pos for sub in result["submeshes"] for pos in sub["positions"]]
    finite = all(math.isfinite(v) for pos in positions for v in pos)
    plausible = all(abs(v) < 1e6 for pos in positions for v in pos)
    result["quality"] = {
        "finite_positions": finite,
        "plausible_positions": plausible,
        "face_count": result["face_count"],
    }
    return result


def read_gtr1_gmotor(data: bytes) -> dict | None:
    """Decode the GTR1 ``GMOTOR_GMT_1.00`` container geometry variant.

    Observed on the 3 remaining GTR1 archive members (Barcelona HOUSERED/
    TOWERCONTROL, Spa TRACK): 48-byte vertex records carry pos xyz, normal xyz,
    colour word 0x00ffffff, pad, then UV/extra floats at +32/+36.  Vertex runs
    (identified by the white colour word at +24) are followed by u16 index
    arrays up to the next run/EOF.  Housered's sequential 3-index triangle-list
    buffers are distinguished from triangle-strip buffers with degenerate
    separators by index length and vertex-normal agreement.
    """
    if not data.startswith(b"GMOTOR_GMT_1.00\x00"):
        return None
    color = b"\xff\xff\xff\x00"
    positions_all = []
    offsets = []
    start = 0
    while True:
        idx = data.find(color, start)
        if idx < 0:
            break
        offsets.append(idx)
        start = idx + 1
    if not offsets:
        return None
    raw_runs = []
    run = [offsets[0]]
    for off in offsets[1:]:
        if off - run[-1] == 48:
            run.append(off)
        else:
            raw_runs.append(run)
            run = [off]
    raw_runs.append(run)
    valid_runs = []
    for group in raw_runs:
        if len(group) < 3:
            continue
        vstart = group[0] - 24
        if vstart < 0 or vstart + len(group) * 48 > len(data):
            continue
        records = []
        ok = True
        for i in range(len(group)):
            off = vstart + i * 48
            x, y, z, nx, ny, nz = struct.unpack_from("<6f", data, off)
            color_word, pad = struct.unpack_from("<II", data, off + 24)
            u, v = struct.unpack_from("<2f", data, off + 32)
            vals = (x, y, z, nx, ny, nz, u, v)
            if not all(math.isfinite(val) for val in vals):
                ok = False
                break
            if any(abs(val) >= 1e6 for val in (x, y, z)):
                ok = False
                break
            if abs(math.sqrt(nx * nx + ny * ny + nz * nz) - 1.0) > 0.01:
                ok = False
                break
            if color_word != 0x00FFFFFF or pad != 0:
                ok = False
                break
            records.append(((x, y, z), (nx, ny, nz), (u, v)))
        if ok:
            valid_runs.append((vstart, records))
    if not valid_runs:
        return None
    valid_runs.sort(key=lambda item: item[0])

    def _normal_score(tris, verts):
        if not tris:
            return 0.0
        total = 0.0
        for a, b, c in tris:
            pa, pb, pc = verts[a][0], verts[b][0], verts[c][0]
            u = (pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2])
            v = (pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2])
            fn = (u[1] * v[2] - u[2] * v[1],
                  u[2] * v[0] - u[0] * v[2],
                  u[0] * v[1] - u[1] * v[0])
            length = math.sqrt(sum(c * c for c in fn))
            if length < 1e-12:
                continue
            dot = sum(fn[k] * verts[a][1][k] for k in range(3)) / length
            total += abs(dot)
        return total / len(tris)

    def _valid_triangles(raw_tris, verts):
        out = []
        for a, b, c in raw_tris:
            if len({a, b, c}) != 3:
                continue
            pa, pb, pc = verts[a][0], verts[b][0], verts[c][0]
            u = (pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2])
            v = (pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2])
            fn = (u[1] * v[2] - u[2] * v[1],
                  u[2] * v[0] - u[0] * v[2],
                  u[0] * v[1] - u[1] * v[0])
            if sum(c * c for c in fn) < 1e-18:
                continue
            out.append((a, b, c))
        return out

    positions = []
    normals = []
    uvs = []
    triangles = []
    submeshes = []
    for index, (vstart, verts) in enumerate(valid_runs):
        nverts = len(verts)
        vend = vstart + nverts * 48
        next_start = (valid_runs[index + 1][0] if index + 1 < len(valid_runs)
                      else len(data))
        gap = next_start - vend
        if gap < 0 or gap % 2:
            return None
        indices = struct.unpack_from(f"<{gap // 2}H", data, vend)
        if indices and max(indices) >= nverts:
            return None
        list_tris = [
            (indices[i], indices[i + 1], indices[i + 2])
            for i in range(0, len(indices) - 2, 3)]
        strip_tris = [
            (indices[i], indices[i + 1], indices[i + 2])
            for i in range(len(indices) - 2)]
        list_valid = _valid_triangles(list_tris, verts)
        strip_valid = _valid_triangles(strip_tris, verts)
        use_list = False
        if len(indices) == nverts and nverts % 3 == 0 and list_valid:
            use_list = (_normal_score(list_valid, verts)
                        >= _normal_score(strip_valid, verts) - 0.05)
        chosen = list_valid if use_list else strip_valid
        if not chosen:
            return None
        base = len(positions)
        for pos, normal, uv in verts:
            positions.append(pos)
            normals.append(normal)
            uvs.append(uv)
        local_tris = [(base + a, base + b, base + c)
                      for a, b, c in chosen]
        triangles.extend(local_tris)
        submeshes.append({
            "vertex_offset": vstart, "vertex_count": nverts,
            "index_offset": vend, "index_count": len(indices),
            "primitive": "triangle_list" if use_list else "triangle_strip",
            "triangle_count": len(local_tris),
        })
    if not positions or not triangles:
        return None
    return {
        "positions": positions, "normals": normals, "uvs": uvs,
        "triangles": triangles, "submeshes": submeshes,
    }


def read_gtr1_object_mesh(data: bytes) -> dict | None:
    """Decode the GTR1 descriptor-less variant via the object-table streams.

    Files without the 0x194 descriptor grid (e.g. shadow meshes) carry, at the
    object table (0x11c's object_offset), an rF1-style 8-u32 table whose stream
    offsets point to:
      - positions: 30 records of 32 bytes, first 3 floats are (x,y,z)
      - indices:   u16 triangles after a 4-byte lead
    Validated on ARMCOSHAD01.GMT: 30 positions, 83 triangles, all indices < 30.
    """
    table = read_gtr1_table(data)
    if table is None:
        return None
    obj = table["object_offset"]
    if obj + 32 > len(data):
        return None
    v1, o1, e1, e2 = struct.unpack_from("<4I", data, obj + 12)
    if not (0 < v1 < 100000 and 0 < o1 < len(data)):
        return None
    # Outer 0x11c table: vertex_offset is the 36-byte triangle-record block,
    # index_offset is the position stream (32-byte records, first 3 floats xyz).
    tri_off, pos_off = table["vertex_offset"], table["index_offset"]
    positions = [struct.unpack_from("<3f", data, pos_off + 4 + i * 32)
                 for i in range(min(v1, 100000))
                 if pos_off + 4 + (i + 1) * 32 <= len(data)]
    triangles = []
    for i in range(min(table["vertex_count"], 100000)):
        off = tri_off + i * 36 + 4
        if off + 6 > len(data):
            break
        triangles.append(struct.unpack_from("<3H", data, off))
    return {"positions": positions, "triangles": triangles,
            "count": v1, "position_offset": pos_off, "triangle_offset": tri_off}


def read_gtr1_table(data: bytes) -> dict | None:
    """Read the universal rF1-style 8-u32 table at 0x11c in GTR1 GMTs.

    Verified on 20,000/20,000 sampled GTR1 archive GMTs.  Shape matches the
    old rF1 table at 0x174: (object_count, object_offset, vertex_count,
    vertex_offset, extra_count, extra_offset, index_count, index_offset).
    Vertex records use a 32-byte stride in this stream.
    """
    if len(data) < 0x13C:
        return None
    values = struct.unpack_from("<8I", data, 0x11C)
    oc, oo, vc, vo, ec, eo, ic, io = values
    if not (0 < oc < 30000 and 0 < vc < 200000 and 0 < vo < len(data)):
        return None
    if vo + vc * 32 > len(data) + 1000:
        return None
    return {"offset": 0x11C, "object_count": oc, "object_offset": oo,
            "vertex_count": vc, "vertex_offset": vo,
            "extra_count": ec, "extra_offset": eo,
            "index_count": ic, "index_offset": io}


def read_gtr1_vertices(data: bytes, sub: dict) -> list[dict]:
    """Decode GTR1 48-byte vertex records.

    Layout: u32 packed UV (two u16), pos xyz (3 f32), normal xyz (3 f32),
    u32 ARGB colour (usually 0xFFFFFFFF), 16 extra bytes.  Validated by unit
    normals across the local GTR1 corpus (40/40 in a sample file).
    """
    out = []
    for i in range(sub["v_count"]):
        off = sub["v_off"] + i * 48
        if off + 48 > len(data):
            break
        extra = struct.unpack_from("<4f", data, off + 32)
        out.append({"offset": off,
                    "uv_packed": struct.unpack_from("<I", data, off)[0],
                    "position": struct.unpack_from("<3f", data, off + 4),
                    "normal": struct.unpack_from("<3f", data, off + 16),
                    "color": struct.unpack_from("<I", data, off + 28)[0],
                    "uv": (extra[1], extra[2]),
                    "extra_padding": (extra[0], extra[3])})
    return out


def read_gtr1_descriptors(data: bytes) -> list[dict]:
    """Read the GTR1 (2004) 64-byte submesh descriptor grid at 0x194.

    Each record is `(vertex_count, vertex_offset, index_count, index_offset)`;
    records continue until an implausible entry is reached. Verified on real
    GTR1 archives: vertex blocks are 32-byte records and index blocks are u16
    arrays after a 4-byte lead. Full vertex-field semantics remain undecoded.
    """
    out = []
    for off in range(0x194, len(data) - 64, 64):
        vc, vo, ic, io = struct.unpack_from("<4I", data, off)
        if not (0 < vc < 100000 and 0 < ic < 600000):
            break
        if vo == 0 or io == 0 or vo + vc * 32 > len(data) or io + ic * 2 > len(data):
            break
        out.append({"offset": off, "v_count": vc, "v_off": vo,
                    "i_count": ic, "i_off": io})
    return out


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="+")
    args = ap.parse_args(argv)
    for f in args.files:
        try:
            g = read_gmt(Path(f).read_bytes())
            print(f, "submeshes=", len(g["submeshes"]),
                  "vertices=", g["vertex_count"], "faces=", g["face_count"])
            for s in g["submeshes"][:5]:
                print("  ", hex(s["offset"]), s["schema"], "id", s["id"],
                      "v", s["v_count"], "f", len(s["faces"]))
        except OSError as exc:
            print(f"gmt_semantic: {exc}", file=sys.stderr)
            return 2
        except Exception as exc:
            print(f"{f} ERROR {exc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
