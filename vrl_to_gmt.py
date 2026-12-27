#!/usr/bin/env python3
"""Convert a decoded Sports Car GT ``.vrl`` mesh to a GTR2-layout GMT.

The structural GMT writer/relayout code lives in :mod:`gmt_format`; this module
only maps the corpus-verified parts of a VRL mesh into a one-submesh GMT:

* VRL vertex fields 0-2 -> position (16-byte records: xyz + constant zero in
  300/300 sampled files; triangle-adjacency/random distance ratio 0.356)
* normals are computed from the converted triangles (VRL has no normal stream)
* VRL index buffer -> u16 triangle indices (quads triangulated) after the
  standard 4-byte lead
* VRL UV-like coordinates are per corner, so shared vertices are expanded
  into one vertex per corner and the UV pair is written into the GTR2 UV
  block (u at +4, v at +8), matching the dominant real-GTR2 layout.

A real GTR2 GMT is required as a structural template (header region, mesh
record defaults and material tail). It is read at runtime and never copied into
this repository. The output is verified by re-parsing it with
:func:`gmt_format.parse_gmt`.
"""
from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

import gmt_format
import gmt_layout
import simbin_text_tool as stt


def prepare_geometry(vrl: dict) -> tuple[list[tuple[float, float, float]], list[tuple[int, int, int]]]:
    """Return positions and triangles derived from a decoded VRL mesh."""
    positions = [tuple(v[:3]) for v in vrl["vertices"]]
    raw = list(vrl["indices"])
    if len(raw) % 4 == 0:
        triangles = []
        for i in range(0, len(raw), 4):
            a, b, c, d = raw[i:i + 4]
            triangles.extend(((a, b, c), (a, c, d)))
    elif len(raw) % 3 == 0:
        triangles = [tuple(raw[i:i + 3]) for i in range(0, len(raw), 3)]
    else:
        triangles = [tuple(raw[i:i + 3]) for i in range(len(raw) - 2)]
    valid = [t for t in triangles if len(set(t)) == 3 and all(i < len(positions) for i in t)]
    return positions, valid


def prepare_geometry_with_uvs(vrl: dict):
    """Expand shared VRL vertices into per-corner vertices carrying UVs.

    VRL stores UV-like coordinates per *corner* of the index buffer, not per
    shared vertex. Duplicating a vertex for every corner lets each triangle
    keep its own UV values at seams. Returns ``(positions, triangles, uvs)``
    or ``None`` when the coordinate stream is absent/incompatible; callers
    then fall back to the shared-vertex path.
    """
    shared = [tuple(vertex[:3]) for vertex in vrl["vertices"]]
    corners = list(vrl["indices"])
    uvs = list(vrl.get("coords") or [])
    if not corners or len(uvs) != len(corners) or len(corners) > 65536:
        return None
    if any(corner < 0 or corner >= len(shared) for corner in corners):
        return None
    positions = [shared[corner] for corner in corners]
    if len(corners) % 4 == 0:
        triangles = []
        for i in range(0, len(corners), 4):
            triangles.extend(((i, i + 1, i + 2), (i, i + 2, i + 3)))
    elif len(corners) % 3 == 0:
        triangles = [tuple(range(i, i + 3)) for i in range(0, len(corners), 3)]
    else:
        triangles = [tuple(range(i, i + 3)) for i in range(len(corners) - 2)]
    valid = [face for face in triangles
             if len(set(face)) == 3 and max(face) < len(positions)]
    if not valid:
        return None
    return positions, valid, uvs


def prepare_material_submeshes(vrl: dict) -> dict[int, dict]:
    """Fan-triangulate SCGT faces into selector-grouped, UV-preserving meshes.

    The decoded VRL face offsets address the shared corner/index stream, whose
    UVs are also per corner. Every emitted triangle gets three fresh vertices
    so grouping by selector cannot detach a UV from its source corner. Faces
    retain source order within each selector. Degenerate fan triangles are
    skipped; malformed or incomplete face metadata raises ``ValueError``.
    """
    shared = [tuple(vertex[:3]) for vertex in vrl["vertices"]]
    corners = list(vrl["indices"])
    uvs = list(vrl.get("coords") or ())
    sizes = list(vrl.get("face_sizes") or ())
    offsets = list(vrl.get("face_offsets") or ())
    selectors = list(vrl.get("face_material_indices") or ())
    names = list(vrl.get("material_names") or ())
    face_count = len(sizes)
    if (not face_count or len(offsets) != face_count
            or len(selectors) != face_count):
        raise ValueError("VRL has no complete face size/offset/selector arrays")
    if len(corners) != len(uvs):
        raise ValueError("VRL corner index and UV counts differ")
    if names and any(selector < 0 or selector >= len(names)
                     for selector in selectors):
        raise ValueError("VRL face selector is outside the material-name table")

    groups: dict[int, dict] = {}
    expected_offset = 0
    for size, offset, selector in zip(sizes, offsets, selectors):
        if (size < 2 or offset < 0 or offset != expected_offset
                or offset + size > len(corners)):
            raise ValueError("VRL face ranges do not partition the corner stream")
        source = corners[offset:offset + size]
        if any(index < 0 or index >= len(shared) for index in source):
            raise ValueError("VRL face references a missing shared vertex")
        group = groups.setdefault(selector, {
            "name": names[selector] if names else None,
            "positions": [], "triangles": [], "uvs": [],
            "source_faces": 0, "skipped_degenerate": 0,
        })
        group["source_faces"] += 1
        if size == 2:
            # Some non-ATLN SCGT archives carry contiguous two-corner records.
            # They occupy source corners but cannot emit a triangle.
            group["skipped_degenerate"] += 1
            expected_offset += size
            continue
        for fan in range(1, size - 1):
            source_corners = (offset, offset + fan, offset + fan + 1)
            triangle_positions = [shared[corners[i]] for i in source_corners]
            p, q, r = triangle_positions
            u = tuple(q[k] - p[k] for k in range(3))
            v = tuple(r[k] - p[k] for k in range(3))
            cross = (u[1] * v[2] - u[2] * v[1],
                     u[2] * v[0] - u[0] * v[2],
                     u[0] * v[1] - u[1] * v[0])
            if sum(component * component for component in cross) <= 1e-20:
                group["skipped_degenerate"] += 1
                continue
            first = len(group["positions"])
            group["positions"].extend(triangle_positions)
            group["uvs"].extend(uvs[i] for i in source_corners)
            group["triangles"].append((first, first + 1, first + 2))
        expected_offset += size
    if expected_offset != len(corners):
        raise ValueError("VRL face ranges leave corners unassigned")
    return groups


def build_material_submesh_gmt(vrl: dict, geometry_template: bytes,
                               material_template: bytes,
                               material_template_name: str | None = None,
                               fallback_material_name: str | None = None,
                               fallback_texture_name: str | None = None) -> bytes:
    """Build and reparse-check a selector-grouped SCGT GMT.

    Geometry/layout comes from ``geometry_template``. Each used SCGT selector
    gets one clone of the selected material in ``material_template`` (the
    first when ``material_template_name`` is omitted); that source material
    must have exactly one active texture record. Named selector materials use
    ``<name>.BMP``; when selectors have no names, the optional fallback pair
    supplies a stable material and already-shipped texture name.
    This is a structural serializer; it does not assert shader fidelity or
    that GTR2 resolves the resulting BMP stages in a packaged track.
    """
    groups = prepare_material_submeshes(vrl)
    base = gmt_format.parse_gmt("geometry-template.gmt", data=geometry_template)
    mat_base = gmt_format.parse_gmt("material-template.gmt", data=material_template)
    if not base.meshes:
        raise ValueError("geometry template has no mesh record")
    if not mat_base.materials:
        raise ValueError("material template has no material record")
    template_material = next((material for material in mat_base.materials
                              if material_template_name is None
                              or material.name.casefold()
                              == material_template_name.casefold()), None)
    if template_material is None:
        raise ValueError("requested material template name was not found")
    texture_records = gmt_format.material_texture_records(template_material)
    if len(texture_records) != 1:
        raise ValueError("SCGT material template must have one active texture")

    material_header = bytearray(mat_base.tail[:8].ljust(8, b"\x00"))
    struct.pack_into("<I", material_header, 4, len(groups))
    material_records: list[bytes] = []
    meshes: list[gmt_format.GmtMesh] = []
    table_a_parts: list[bytes] = []
    for material_index, (selector, group) in enumerate(groups.items()):
        material_name = group["name"] or fallback_material_name
        if not material_name:
            raise ValueError(f"SCGT selector {selector} has no material name")
        if group["name"]:
            texture_name = (material_name
                            if material_name.lower().endswith(".bmp")
                            else material_name + ".BMP")
        else:
            texture_name = fallback_texture_name
            if not texture_name:
                raise ValueError(
                    f"SCGT selector {selector} has no fallback texture")
        encoded_name = material_name.encode("latin-1")
        encoded_texture = texture_name.encode("latin-1")
        if len(encoded_name) > 63 or len(encoded_texture) > 63:
            raise ValueError("SCGT material/texture name exceeds GMT field")
        material_raw = bytearray(template_material.raw)
        material_raw[:64] = encoded_name + b"\x00" * (64 - len(encoded_name))
        slot = texture_records[0]["field_offset"]
        if slot < 0 or slot + 64 > len(material_raw):
            raise ValueError("template BMP texture slot is outside its material")
        material_raw[slot:slot + 64] = (
            encoded_texture + b"\x00" * (64 - len(encoded_texture)))
        material_records.append(bytes(material_raw))

        positions = group["positions"]
        triangles = group["triangles"]
        normals = _normals(positions, triangles)
        record = list(base.meshes[0].record.raw)
        record[1] = (record[1] & ~0x2F) | 0x11
        record[2] = material_index
        record[3] = len(positions)
        record[4] = 0
        record[10] = len(triangles) * 3
        record[11] = 0
        vertex_data = _vertex_blob(positions, normals)
        index_data = _index_blob(triangles)
        stream2 = b"".join(
            bytes(4) + struct.pack("<2f", u, v) + bytes(20)
            for u, v in group["uvs"])
        meshes.append(gmt_format.GmtMesh(
            record=gmt_format.GmtMeshRecord(raw=record),
            vertex_data=vertex_data, index_data=index_data,
            stream2_data=stream2))
        table_a_parts.append(gmt_layout.triangle_table_a(
            positions, triangles, material_index))

    tail = bytes(material_header) + b"".join(material_records)
    output = gmt_format.GmtFile(
        source_path=Path("scgt-selector-output.gmt"), original=geometry_template,
        obj_list_offset=base.obj_list_offset, flags=base.flags,
        magic=base.magic, header_18_16c=base.header_18_16c,
        mesh_first=base.mesh_first, meshes=meshes, tail=tail, gaps=b"")
    result = gmt_format.relayout_gmt(
        output, table_a=b"".join(table_a_parts))
    parsed = gmt_format.parse_gmt("scgt-selector-output.gmt", data=result)
    if len(parsed.meshes) != len(groups) or len(parsed.materials) != len(groups):
        raise ValueError("generated SCGT GMT material/mesh count mismatch")
    for index, (mesh, material, group) in enumerate(zip(
            parsed.meshes, parsed.materials, groups.values())):
        if mesh.record.raw[2] != index or mesh.record.material_index != index:
            raise ValueError("generated SCGT GMT mesh material index mismatch")
        textures = gmt_format.material_texture_records(material)
        expected_texture = (group["name"] + ".BMP" if group["name"]
                            else fallback_texture_name)
        if len(textures) != 1 or textures[0]["name"] != expected_texture:
            raise ValueError("generated SCGT GMT texture stage did not reparse")
    return result


def _normals(positions: list[tuple[float, float, float]],
             triangles: list[tuple[int, int, int]]) -> list[tuple[float, float, float]]:
    accum = [[0.0, 0.0, 0.0] for _ in positions]
    for a, b, c in triangles:
        p, q, r = positions[a], positions[b], positions[c]
        u = [q[k] - p[k] for k in range(3)]
        v = [r[k] - p[k] for k in range(3)]
        # GTR2 expects face normals oriented as cross(r - p, q - p)
        # (the same winding used by gmt_layout.triangle_table_a); the old
        # cross(q - p, r - p) emitted every converted VRL surface normal
        # inverted/away from sunlight.
        cross = (v[1] * u[2] - v[2] * u[1],
                 v[2] * u[0] - v[0] * u[2],
                 v[0] * u[1] - v[1] * u[0])
        for idx in (a, b, c):
            for k in range(3):
                accum[idx][k] += cross[k]
    out = []
    for n in accum:
        length = sum(x * x for x in n) ** 0.5
        out.append(tuple(x / length for x in n) if length > 1e-12 else (0.0, 1.0, 0.0))
    return out


# Stock base vertex records carry this trailing field as 0xffffffff in
# 98.7% of 698,570 sampled Anderstorp vertices (the rest are packed
# 0xff?????? colours); 0 is not a stock value.
VERTEX_F7_SENTINEL = 0xFFFFFFFF


def _vertex_blob(positions, normals) -> bytes:
    out = bytearray()
    for pos, normal in zip(positions, normals):
        out.extend(struct.pack("<I6fI", 0, *pos, *normal,
                               VERTEX_F7_SENTINEL))
    return bytes(out)


def _index_blob(triangles: list[tuple[int, int, int]]) -> bytes:
    flat = [i for triangle in triangles for i in triangle]
    if not flat:
        return struct.pack("<I", 0)
    if max(flat) >= 65536:
        raise ValueError("VRL vertex index exceeds u16 range; mesh needs splitting")
    return struct.pack("<I", 0) + struct.pack(f"<{len(flat)}H", *flat)


def build_gmt(positions: list[tuple[float, float, float]],
              triangles: list[tuple[int, int, int]],
              template: bytes,
              normals: list[tuple[float, float, float]] | None = None,
              uvs: list[tuple[float, float]] | None = None,
              tail: bytes | None = None) -> bytes:
    """Build a one-submesh GTR2 GMT from positions/triangles and a template.

    ``uvs``, when supplied, are written into the GTR2 UV block (u at +4,
    v at +8 of each 32-byte record), matching the dominant real layout.
    """
    base = gmt_format.parse_gmt("template.gmt", data=template)
    if not base.meshes:
        raise ValueError("template GMT has no mesh record to use as a default")
    template_record = list(base.meshes[0].record.raw)

    if normals is None:
        normals = _normals(positions, triangles)
    vertices = _vertex_blob(positions, normals)
    indices = _index_blob(triangles)
    vc, ic = len(positions), len(triangles) * 3
    if vc == 0:
        raise ValueError("VRL mesh has no vertices")

    record = template_record[:27] + [0] * max(0, 27 - len(template_record))
    record = record[:27]
    # The builder emits base vertices + one UV block (single-stream 64-byte
    # layout).  Templates such as the stock car driver mesh carry extra
    # multi-stream flags (0x20004035 = bits 0x04/0x20 for additional raw[7]/
    # raw[8] streams); preserving them made the GTR2 loader treat the UV/
    # index blocks as extra streams and crash during model cleanup (GTR1
    # F550_STEERINGWHEEL_B, static 0x5e7036).  Match the stock single-stream
    # record flags used by gmt_layout.old_to_new_semantic (0x20004011).
    record[1] = (record[1] & ~0x2F) | 0x11
    record[3] = vc
    record[4] = 0  # relayout_gmt recomputes all offsets
    record[10] = ic
    record[11] = 0

    if not uvs:
        # GTR1 descriptor-less fallbacks have no UV source; still emit a
        # valid zero UV block so the single-stream layout declared by flags
        # points at allocated data instead of the index/material tail.
        uvs = [(0.0, 0.0)] * vc
    if len(uvs) != vc:
        raise ValueError("UV count does not match vertex count")
    stream = b"".join(bytes(4) + struct.pack("<2f", u, v) + bytes(20)
                      for u, v in uvs)
    mesh = gmt_format.GmtMesh(
        record=gmt_format.GmtMeshRecord(raw=record),
        vertex_data=vertices,
        index_data=indices,
        stream2_data=stream,
    )
    # Keep the template's stock layout base. Header pairs 2-4 at 0x16C and
    # the mesh-name region in front of the first vertex block are what the
    # GTR2 loader requires: converted content inside a stock layout loads
    # to the monitor, while the old compact layout (mesh_first=0x174,
    # record overwriting pairs 2-4) crashes the loader. Table A is now
    # generated per converted triangle (36-byte records; the template's
    # stale Table A only matched 8v/4tri meshes such as XPITIN) and Table
    # B is count 0, as in the runtime-proven gmt_layout writer. Fall back
    # to the preserved-template-tables path only for synthetic templates
    # whose mesh_first cannot carry header pairs 2-4 at all.
    output = gmt_format.GmtFile(
        source_path=Path("converted.gmt"),
        original=template,
        obj_list_offset=base.obj_list_offset,
        flags=base.flags,
        magic=base.magic,
        header_18_16c=base.header_18_16c,
        mesh_first=base.mesh_first,
        meshes=[mesh],
        tail=base.tail if tail is None else tail,
        gaps=b"",
    )
    if base.mesh_first >= 0x18C:
        table_a = gmt_layout.triangle_table_a(positions, triangles, 0)
        return gmt_format.relayout_gmt(output, table_a=table_a)
    return gmt_format.relayout_gmt(
        output, data_start=base.meshes[0].record.raw[4])


def vrl_to_gmt(vrl: dict, template: bytes) -> bytes:
    """Build a one-submesh GTR2 GMT from a decoded VRL mesh dict."""
    expanded = prepare_geometry_with_uvs(vrl)
    if expanded is None:
        positions, triangles = prepare_geometry(vrl)
        uvs = None
    else:
        positions, triangles, uvs = expanded
    return build_gmt(positions, triangles, template, uvs=uvs)


def verify_table_a(data: bytes, positions, triangles) -> list[str]:
    """Check header pair 2 / Table A against the converted triangles.

    Stock layout: pair 2 at 0x174 is ``(triangle_count, offset)`` and the
    36-byte records start at offset+4 (4-byte lead). Only checked when the
    mesh table starts at/after 0x18C (pairs 2-4 do not overlay the record);
    synthetic compact templates keep the historical preserved-tables path.
    """
    if len(data) < 0x18C:
        return ["Table A: file too small"]
    mesh_first = struct.unpack_from("<I", data, 0x16C + 4)[0]
    if mesh_first < 0x18C:
        return []
    problems: list[str] = []
    count, off = struct.unpack_from("<2I", data, 0x174)
    if count != len(triangles):
        problems.append(f"Table A count {count} != triangles {len(triangles)}")
    mesh_end = mesh_first + 108
    if count and not (mesh_end <= off and off + 4 + count * 36 <= len(data)):
        problems.append("Table A offset/length out of bounds")
        return problems
    vertex_off = struct.unpack_from("<I", data, 0x184 + 4)[0]
    if count and vertex_off < off + 4 + count * 36:
        problems.append("Table A overlaps vertex block")
    vc = len(positions)
    for i, tri in enumerate(triangles[:count]):
        rec = struct.unpack_from("<4H2I5f", data, off + 4 + i * 36)
        if tuple(rec[:3]) != tuple(tri):
            problems.append(f"Table A triangle {i} indices mismatch")
            break
        if max(tri) >= vc:
            problems.append(f"Table A triangle {i} index out of range")
            break
        centroid = tuple(sum(positions[j][k] for j in tri) / 3.0 for k in range(3))
        if any(abs(a - b) > 1e-3 for a, b in zip(rec[7:10], centroid)):
            problems.append(f"Table A triangle {i} centroid mismatch")
            break
    return problems


def verify_gmt_geometry(data: bytes, positions, triangles, normals) -> list[str]:
    """Re-parse a generated GMT against expected geometry."""
    problems: list[str] = []
    try:
        parsed = gmt_format.parse_gmt("generated.gmt", data=data)
    except Exception as exc:
        return [f"parse failed: {exc}"]
    if len(parsed.meshes) != 1:
        return [f"expected 1 mesh, got {len(parsed.meshes)}"]
    mesh = parsed.meshes[0]
    if mesh.record.vertex_count != len(positions):
        problems.append("vertex count mismatch")
    if mesh.record.index_count != len(triangles) * 3:
        problems.append("index count mismatch")
    problems.extend(verify_table_a(data, positions, triangles))
    if mesh.base_vertices and len(mesh.base_vertices) != len(positions):
        problems.append("decoded vertex count mismatch")
    if mesh.base_vertices:
        for out, pos, normal in zip(mesh.base_vertices, positions, normals):
            if any(abs(a - b) > 1e-3 for a, b in zip((out.x, out.y, out.z), pos)):
                problems.append("position mismatch")
                break
            if any(abs(a - b) > 1e-3 for a, b in zip((out.nx, out.ny, out.nz), normal)):
                problems.append("normal mismatch")
                break
    return problems


def verify_gmt_uvs(data: bytes, uvs: list[tuple[float, float]]) -> list[str]:
    """Check a generated GMT's UV block against expected corner UV pairs."""
    try:
        parsed = gmt_format.parse_gmt("generated.gmt", data=data)
    except Exception as exc:
        return [f"UV parse failed: {exc}"]
    if not parsed.meshes or not parsed.meshes[0].stream2_data:
        return ["missing UV stream"]
    stream = parsed.meshes[0].stream2_data
    if len(stream) != len(uvs) * 32:
        return ["UV stream size mismatch"]
    recovered = [struct.unpack_from("<2f", stream, i * 32 + 4)
                 for i in range(len(uvs))]
    return [] if recovered == uvs else ["UV mismatch"]


def verify_gmt(data: bytes, vrl: dict) -> list[str]:
    """Re-parse a VRL-generated GMT; return problems (empty means verified)."""
    expanded = prepare_geometry_with_uvs(vrl)
    if expanded is None:
        positions, triangles = prepare_geometry(vrl)
        uvs = None
    else:
        positions, triangles, uvs = expanded
    problems = verify_gmt_geometry(data, positions, triangles,
                                   _normals(positions, triangles))
    if uvs is not None:
        problems.extend(verify_gmt_uvs(data, uvs))
    return problems


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("vrl", help="decoded .vrl member (binary file)")
    ap.add_argument("template", help="real GTR2 .gmt used as a structural template")
    ap.add_argument("output", help="destination .gmt path")
    args = ap.parse_args(argv)
    try:
        vrl = stt.read_vrl(Path(args.vrl).read_bytes())
        template_data = Path(args.template).read_bytes()
    except OSError as exc:
        print(f"vrl_to_gmt: {exc}", file=sys.stderr)
        return 2
    if vrl is None:
        print("invalid .vrl")
        return 1
    data = vrl_to_gmt(vrl, template_data)
    problems = verify_gmt(data, vrl)
    if problems:
        print("verification failed:", problems)
        return 1
    try:
        Path(args.output).write_bytes(data)
    except OSError as exc:
        print(f"vrl_to_gmt: {exc}", file=sys.stderr)
        return 2
    print(f"wrote {args.output}: {vrl['vertex_count']} vertices, "
          f"{vrl['index_count']} indices")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
