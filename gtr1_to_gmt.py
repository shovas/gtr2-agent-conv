#!/usr/bin/env python3
"""Convert a GTR1 third-magic GMT to a GTR2-layout GMT.

Uses the corpus-verified parts of :func:`gmt_semantic.read_gtr1_geometry`:
descriptor vertex fields 1-3 (position-like, triangle-adjacency evidence) and
fields 4-6 (unit normals, 20,164/20,164 finite records). Per-descriptor index
buffers are rebased into one combined triangle list. Vertex fields 9/10 are
corpus-verified UV pairs (fields 8/11 are always zero) and are written into
the GTR2 single-block UV layout.

A real GTR2 GMT is required as a structural template at runtime; no game data
is stored in this repository.
"""
from __future__ import annotations

import argparse
import math
import struct
import sys
from pathlib import Path

import gmt_format
import gmt_semantic
import vrl_to_gmt

_TEMPLATE_MATERIAL_CACHE: dict[bytes, dict | None] = {}


def _read_ascii_name(raw: bytes) -> str:
    if b"\0" not in raw:
        return ""
    text = raw.split(b"\0", 1)[0].decode("latin-1", "replace").strip()
    if not text or any(ord(ch) < 32 or ord(ch) >= 127 for ch in text):
        return ""
    return text


def read_gtr1_materials(data: bytes) -> list[dict] | None:
    """Read GTR1 material-table names and primary texture references.

    Each GTR1 material record starts with a 32-byte name, carries a header
    signature word ``0x6890`` at file offset +0x22, a packed flags word at
    +0x64, and texture count at +0x6c.  Texture records begin at +0x70 with a
    32-byte name (variable per-texture metadata follows).  The first texture
    name is therefore at ``record + 0x70``.  Material starts are located by
    the verified header signature; the detected count must match the count
    word in the 8-byte table header (verified on 269/269 sampled GTR1 GMTs
    across 25 archives and all 281 Ferrari_550 GMTs).
    """
    if len(data) < 8:
        return None
    obj_off = struct.unpack_from("<I", data, 0)[0]
    if obj_off < 8 or obj_off + 8 > len(data):
        return None
    tail = data[obj_off:]
    count = struct.unpack_from("<I", tail, 4)[0]
    if not (0 < count <= 128):
        return None
    starts = []
    pos = 0
    while True:
        idx = tail.find(b"\x90\x68", pos)
        if idx < 0:
            break
        pos = idx + 1
        off = idx - 0x22
        if off < 8 or off + 112 > len(tail):
            continue
        name = _read_ascii_name(tail[off:off + 32])
        if not name:
            continue
        ntex = struct.unpack_from("<I", tail, off + 0x6c)[0]
        if not (1 <= ntex <= 32):
            continue
        starts.append((off, name, ntex))
    if len(starts) != count:
        return None
    materials = []
    for off, name, ntex in starts:
        textures = []
        if off + 144 <= len(tail):
            tex = _read_ascii_name(tail[off + 112:off + 144])
            if tex:
                textures.append(tex)
        materials.append({"name": name, "textures": textures,
                          "texture_count": ntex})
    return materials


def _normalize_gtr1_texture(name: str,
                             available_textures: set[str] | dict[str, str] | None = None) -> str:
    """Return a GTR2-resolvable texture filename for a GTR1 material ref.

    With an exact mounted DDS-name map, preserve that member's spelling.
    With source texture stems available, prefer an exact same-stem texture,
    then the animated ``<stem>00.DDS`` first frame (GTR1 stores animation
    bases as ``<base>.TGA`` or extensionless ``<base>`` plus numbered
    ``<base>00.DDS`` members), then shared ``BLACK.DDS`` as a safe fallback.
    Without context, extensionless names use the ``00.DDS`` convention.
    """
    name = name.replace("\\", "/").rsplit("/", 1)[-1].strip()
    if not name:
        return "BLACK.DDS"
    stem = name.rsplit(".", 1)[0] if "." in name else name
    if available_textures is not None:
        available = available_textures
        # Track callers can pass actual mounted member names, in addition to
        # the older vehicle caller's extensionless stems. An exact DDS member
        # is evidence to change a legacy TGA/BMP field to that copied image.
        dds_key = (stem + ".dds").lower()
        if dds_key in available:
            return (available[dds_key] if isinstance(available, dict)
                    else stem + ".DDS")
        if stem.lower() in available:
            return name if "." in name else stem + ".DDS"
        if (stem + "00").lower() in available:
            return stem + "00.DDS"
        if "black" in available:
            return "BLACK.DDS"
        return name if "." in name else stem + "00.DDS"
    if "." not in name:
        return name + "00.DDS"
    return name


def _template_material_info(template: bytes) -> dict | None:
    if template in _TEMPLATE_MATERIAL_CACHE:
        return _TEMPLATE_MATERIAL_CACHE[template]
    info = None
    try:
        base = gmt_format.parse_gmt("template.gmt", data=template)
        if base.materials and len(base.tail) >= 8:
            material = base.materials[0]
            # MATH is a stock shader sentinel, not an image dependency.
            # Replacing it with the source diffuse name creates invalid
            # non-Math fields in the template's Math stages.
            slots = tuple(r["field_offset"]
                          for r in gmt_format.material_texture_records(
                              material)
                          if r["name"].strip().upper() != "MATH")
            if slots:
                info = {
                    "header": bytes(base.tail[:8]),
                    "raw": bytes(material.raw),
                    "slots": slots,
                }
    except Exception:
        info = None
    _TEMPLATE_MATERIAL_CACHE[template] = info
    return info


def build_gtr1_material_tail(data: bytes, template: bytes,
                             available_textures: set[str] | dict[str, str] | None = None
                             ) -> bytes | None:
    """Build a GTR2 material tail from GTR1 source materials using a template.

    The GTR2 material record structure/shader layout is taken from the stock
    runtime template; material names and primary texture references are
    converted from the GTR1 material table.  Template image slots are
    pointed at the source primary texture so template-only images (e.g.
    ``DRIVER_ARMS_MASK.DDS``) do not leak into converted packages.  The
    template's procedural ``MATH`` sentinel fields retain their stock value.
    """
    materials = read_gtr1_materials(data)
    if not materials:
        return None
    info = _template_material_info(template)
    if info is None:
        return None
    header = bytearray(info["header"])
    struct.pack_into("<I", header, 4, len(materials))
    out = [bytes(header)]
    for material in materials:
        raw = bytearray(info["raw"])
        name = material["name"].encode("latin-1", "ignore")[:63]
        raw[0:64] = name + b"\0" * (64 - len(name))
        source_tex = (material["textures"][0]
                      if material["textures"] else "BLACK.DDS")
        tex = _normalize_gtr1_texture(source_tex, available_textures)
        encoded = tex.encode("latin-1", "ignore")[:63]
        for slot in info["slots"]:
            if slot + 64 <= len(raw):
                raw[slot:slot + 64] = encoded + b"\0" * (64 - len(encoded))
        out.append(bytes(raw))
    return b"".join(out)


def _object_mesh_geometry(data: bytes) -> tuple[list, list, list] | None:
    """Descriptor-less fallback: rF1-style 32-byte positions + u16 triangles."""
    obj = gmt_semantic.read_gtr1_object_mesh(data)
    if not obj or not obj["positions"] or not obj["triangles"]:
        return None
    # Some object-mesh records contain NaN sentinel components; zero them
    # rather than dropping vertices, which would break triangle topology.
    positions = [tuple(0.0 if not math.isfinite(x) else x for x in pos[:3])
                 for pos in obj["positions"]]
    triangles = [tuple(t) for t in obj["triangles"]
                 if len(set(t)) == 3 and max(t) < len(positions)]
    if not positions or not triangles:
        return None
    return positions, vrl_to_gmt._normals(positions, triangles), triangles


def _gmotor_geometry(data: bytes) -> tuple[list, list, list] | None:
    obj = gmt_semantic.read_gtr1_gmotor(data)
    if not obj or not obj["positions"] or not obj["triangles"]:
        return None
    return obj["positions"], obj["normals"], obj["triangles"]


def geometry_from_gtr1(data: bytes) -> tuple[list, list, list] | None:
    """Return (positions, normals, triangles) from all GTR1 descriptors.

    Some files carry a placeholder descriptor whose index list is degenerate
    (``(0, 0, 0)``) while the object mesh holds the real geometry; those fall
    back to :func:`_object_mesh_geometry` instead of failing.
    """
    descriptors = gmt_semantic.read_gtr1_geometry(data)
    if not descriptors:
        geometry = _object_mesh_geometry(data)
        if geometry is not None:
            return geometry
        return _gmotor_geometry(data)
    positions: list = []
    normals: list = []
    triangles: list = []
    for item in descriptors:
        base = len(positions)
        for vertex in item["vertices"]:
            positions.append(tuple(vertex[1:4]))
            normal = tuple(vertex[4:7])
            if not all(math.isfinite(x) for x in normal):
                normal = (0.0, 1.0, 0.0)
            normals.append(normal)
        # GTR1 index lists are triangle strips with degenerate separator
        # triangles. Use a sliding window so valid triangles between
        # separators are not lost.
        raw = list(item["indices"])
        groups = [tuple(raw[i:i + 3]) for i in range(len(raw) - 2)]
        for a, b, c in groups:
            if len({a, b, c}) == 3 and max(a, b, c) < item["v_count"]:
                triangles.append((base + a, base + b, base + c))
    if not positions or not triangles:
        return _object_mesh_geometry(data)
    return positions, normals, triangles


def uvs_from_gtr1(data: bytes) -> list[tuple[float, float]] | None:
    """Return UV pairs from GTR1 48-byte vertex fields 9/10.

    Corpus-verified on 20,017 sampled GTR1 vertices: fields 8 and 11 are
    always zero, while fields 9/10 hold UV-like values (91.7% / 82.6% within
    [-2, 2], with tiled world-space coordinates outside). Descriptor-less
    meshes carry no such stream and return None.
    """
    descriptors = gmt_semantic.read_gtr1_geometry(data)
    if not descriptors:
        obj = gmt_semantic.read_gtr1_gmotor(data)
        return obj["uvs"] if obj and obj.get("uvs") else None
    uvs = []
    for item in descriptors:
        for vertex in item["vertices"]:
            uvs.append((vertex[9], vertex[10]))
    return uvs or None


def gtr1_to_gmt(data: bytes, template: bytes,
                available_textures: set[str] | dict[str, str] | None = None) -> bytes:
    """Build a one-submesh GTR2 GMT from GTR1 third-magic GMT bytes."""
    geometry = geometry_from_gtr1(data)
    if geometry is None:
        raise ValueError("no decodable GTR1 geometry")
    positions, normals, triangles = geometry
    uvs = uvs_from_gtr1(data)
    if uvs is not None and len(uvs) != len(positions):
        uvs = None
    tail = build_gtr1_material_tail(data, template, available_textures)
    return vrl_to_gmt.build_gmt(positions, triangles, template, normals, uvs,
                                tail=tail)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("gmt", help="GTR1 third-magic .gmt file")
    ap.add_argument("template", help="real GTR2 .gmt used as structural template")
    ap.add_argument("output", help="destination .gmt path")
    args = ap.parse_args(argv)
    try:
        geometry = geometry_from_gtr1(Path(args.gmt).read_bytes())
        template_data = Path(args.template).read_bytes()
    except OSError as exc:
        print(f"gtr1_to_gmt: {exc}", file=sys.stderr)
        return 2
    if geometry is None:
        print("no decodable geometry")
        return 1
    positions, normals, triangles = geometry
    data = vrl_to_gmt.build_gmt(positions, triangles, template_data, normals)
    problems = vrl_to_gmt.verify_gmt_geometry(data, positions, triangles, normals)
    if problems:
        print("verification failed:", problems)
        return 1
    try:
        Path(args.output).write_bytes(data)
    except OSError as exc:
        print(f"gtr1_to_gmt: {exc}", file=sys.stderr)
        return 2
    print(f"wrote {args.output}: {len(positions)} vertices, {len(triangles)} triangles")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
