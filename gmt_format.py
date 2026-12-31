"""Structural GMT parser/writer for GTR2/GT Legends GMT files.

Parses known structures and preserves unknown bytes for lossless round-trip.
Based on observed GTR2/GT Legends GMTs; not a complete spec.
"""
from __future__ import annotations

import re
import struct
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

GMT_MAGIC = bytes.fromhex("c8cfd2d8ced8e6c3d6ded8bebba7bf90")


@dataclass
class GmtMeshRecord:
    raw: List[int]  # 27 u32s
    vertex_stride: int = 32

    @property
    def flags(self) -> int: return self.raw[1]
    @property
    def material_index(self) -> int: return self.raw[2]
    @property
    def vertex_count(self) -> int: return self.raw[3]
    @property
    def vertex_offset(self) -> int: return self.raw[4]
    @property
    def index_count(self) -> int: return self.raw[10]
    @property
    def index_offset(self) -> int: return self.raw[11]
    @property
    def vertex_block2_offset(self) -> int: return self.raw[5]
    @property
    def stream2_end(self) -> int: return self.raw[7]
    @property
    def stream3_end(self) -> int: return self.raw[8]
    @property
    def has_extra_vertex_block(self) -> bool:
        vc, vo, v5, v6 = self.raw[3], self.raw[4], self.raw[5], self.raw[6]
        return vc > 0 and v5 == vo + vc * 32 and v6 == vo + vc * 48
    @property
    def vertex_end(self) -> int:
        # rec[6] is usually vo+vc*stride; sometimes 0
        v6 = self.raw[6]
        if v6 > self.vertex_offset:
            return v6
        return self.vertex_offset + self.vertex_count * self.vertex_stride

    @property
    def index_bytes_end(self) -> int:
        return self.index_offset + 4 + self.index_count * 2


@dataclass
class GmtVertexBase:
    # Observed 32-byte base layout: [u32 f0, pos.xyz, norm.xyz, u32 f7]
    # pos/norm are plausible across sampled GTR2/GTL meshes; f0/f7 semantics unconfirmed
    # (may include flags/color/packed UV/tangent bits depending on mesh type).
    f0: int
    x: float
    y: float
    z: float
    nx: float
    ny: float
    nz: float
    f7: int


@dataclass
class GmtVertexExtra:
    # Observed 16-byte extra block for 48-stride meshes: 4 u32/f32 values.
    # Semantics unconfirmed; sampled FUELHOSE/EXT_DRIVER_STYLE01 show [0, NaN, 0, 0].
    raw_u32: List[int]
    raw_f32: List[float]


@dataclass
class GmtMesh:
    record: GmtMeshRecord
    vertex_data: bytes
    index_data: bytes  # includes 4-byte lead + u16 indices as stored
    base_vertices: List[GmtVertexBase] = field(default_factory=list)
    extra_vertices: List[GmtVertexExtra] = field(default_factory=list)
    extra_vertex_data: bytes = b""  # 16-byte/vert block when has_extra_vertex_block
    stream2_data: bytes = b""  # rec[6]..rec[7], layout unconfirmed
    stream3_data: bytes = b""  # rec[7]..rec[8], layout unconfirmed


def mesh_marker(mesh: GmtMesh) -> int | None:
    """Return the per-mesh f0 marker on vertex 0, or None when absent.

    Corpus-verified on 71,547 GTR2/GTL meshes: f0 is nonzero for exactly one
    vertex per mesh, always the first. Its two u16 halves are small integers
    that do not match material index, mesh ordinal or vertex count, so their
    semantics remain unresolved.
    """
    if not mesh.base_vertices:
        return None
    return mesh.base_vertices[0].f0 or None


def split_f0(value: int) -> tuple[int, int, int]:
    """Split a per-mesh f0 marker into its two 16-bit components.

    Corpus invariants: the halves are near-equal in ~49% of markers, and each
    half is separately stable across cross-corpus material families.  ``delta``
    is the ABSOLUTE difference; the raw signed high-minus-low difference is
    mixed (~42% positive, ~55% negative), so do not infer an ordering invariant
    from this helper. Exact encoding remains unresolved.
    """
    low, high = value & 0xFFFF, value >> 16
    return low, high, abs(high - low)


def f0_byte_pair(value: int) -> tuple[int, int]:
    """Expose the two meaningful byte components of an f0 marker.

    Corpus-verified on 30,000 GTR2/GTL mesh markers: in 69.6% of markers both
    u16 halves are byte-sized (bytes 1 and 3 are zero), so the real data is the
    low byte (byte 0) and the byte at offset 2. These two bytes form a pair of
    small integers that are *consecutive* far more often than chance: for an
    even low byte the upper byte equals ``low + 1`` in 60.3% of markers versus
    0.8% under a distribution-preserving shuffle.  This helper exposes that
    verified byte decomposition; the encoding's exact semantics stay unknown.
    """
    return value & 0xFF, (value >> 16) & 0xFF


def f0_vertex_offsets(value: int, previous_vertex_count: int) -> tuple[int, int]:
    """Return how far each meaningful f0 byte sits below the previous mesh's
    vertex count, modulo 256.

    Corpus signal (not a decoder): on 4,826 seeded GTR2 meshes, **84.6%** have
    both offsets in ``1..4`` versus ~0.04% for shuffled bytes; an independent
    9,103-mesh holdout replicates at 82.6%. The dominant pairs are (2, 1)
    (~49%) and (1, 4) (~20%), with no simple mesh property separating them.
    The previous mesh's vertex count — not its index count or file offsets —
    is the reference quantity (87.8% for the low byte alone).
    """
    low, upper = f0_byte_pair(value)
    return ((previous_vertex_count - low) % 256,
            (previous_vertex_count - upper) % 256)


def decode_stream_records(data: bytes, vertex_count: int) -> Optional[List[tuple[float, float, float]]]:
    """Decode a 32-byte-per-vertex extra stream into (u, v, scale) triples.

    Corpus-verified on 1,605 GTR2 meshes whose mesh record has two extra
    32-byte-per-vertex streams (rec[6] < rec[7] < rec[8]): each 32-byte record
    is 8 f32s, and in 20.4% of meshes every record follows the pattern
    ``[U, S, V, S, V, S, V, S]`` (columns 1/3/5/7 equal, columns 2/4/6 equal).
    (The earlier 46.7% figure predated commit 29d6090, which broadened
    ``stream2_data`` extraction to include the single-block layout; the rate
    is measured against a 0% distribution-preserving shuffled baseline.)
    Such streams therefore carry only three distinct values per vertex. This
    helper returns those triples when the pattern holds for the whole mesh,
    and ``None`` otherwise. The values are not yet assigned UV semantics.
    """
    if vertex_count <= 0 or len(data) != vertex_count * 32:
        return None
    rows = [struct.unpack_from("<8f", data, i * 32) for i in range(vertex_count)]
    if not all(row[1] == row[3] == row[5] == row[7]
               and row[2] == row[4] == row[6] for row in rows):
        return None
    return [(row[0], row[2], row[1]) for row in rows]


def stream_column_signature(data: bytes, vertex_count: int) -> Optional[tuple[int, ...]]:
    """Return which of a stream's 8 f32 columns repeat an earlier column.

    Corpus-verified on 2,601 GTR2 meshes: the last column almost always equals
    the second (2,594 meshes, 99.73%); the single most common signature is
    ``(1, 2, 1, 2, 1, 2, 1)`` (46.7%).  The seven exceptions are TRACKnn meshes
    with a distinct material scheme.  This exposes the structural layout only;
    no UV semantics are asserted.
    """
    if vertex_count <= 0 or len(data) != vertex_count * 32:
        return None
    rows = [struct.unpack_from("<8f", data, i * 32) for i in range(vertex_count)]
    signature = []
    for column in range(1, 8):
        earlier = next((k for k in range(column)
                        if all(row[column] == row[k] for row in rows)), None)
        signature.append(earlier if earlier is not None else column)
    return tuple(signature)


def stream_cross_agreement(stream2: bytes, stream3: bytes,
                           vertex_count: int) -> Optional[float]:
    """Fraction of vertices whose stream columns 1 and 2 agree across streams.

    Corpus-verified on 1,731 GTR2 two-stream meshes: the fraction is 1.0 in
    96% of meshes (median 1.0) versus 0.023 when stream3 rows are shuffled
    within the mesh. Stream3's columns 3..7 are zero in every sampled mesh.
    The two streams therefore duplicate one UV-like pair; no UV semantics are
    asserted here.
    """
    if vertex_count <= 0 or len(stream2) != vertex_count * 32 \
            or len(stream3) != vertex_count * 32:
        return None
    agreeing = 0
    for i in range(vertex_count):
        column1 = struct.unpack_from("<f", stream2, i * 32 + 4)[0]
        column2 = struct.unpack_from("<f", stream2, i * 32 + 8)[0]
        other1 = struct.unpack_from("<f", stream3, i * 32 + 4)[0]
        other2 = struct.unpack_from("<f", stream3, i * 32 + 8)[0]
        agreeing += column1 == other1 and column2 == other2
    return agreeing / vertex_count


def read_mesh_uvs(mesh: GmtMesh) -> Optional[List[tuple[float, float]]]:
    """Return per-vertex (u, v) pairs from any GTR2 UV layout variant.

    All sampled new-layout meshes that expose UV data carry the base pair at
    byte offsets +4/+8 of a 32-byte record: single-block meshes in
    ``stream2_data``, two-stream meshes in either stream (they agree in 96%
    of meshes). Returns ``None`` when no correctly sized stream is present.
    """
    vertex_count = mesh.record.vertex_count
    for stream in (mesh.stream2_data, mesh.stream3_data):
        if stream and len(stream) == vertex_count * 32:
            return [struct.unpack_from("<2f", stream, i * 32 + 4)
                    for i in range(vertex_count)]
    return None


def uv_tiling_factors(data: bytes, vertex_count: int) -> Optional[tuple[float, float]]:
    """Return the per-mesh integer tiling ratios of UV columns 4 and 6.

    In GTR2 meshes whose 8-float stream signature is ``(1,2,3,4,5,6,1)``,
    columns 4 and 6 are frequently constant multiples of column 2 (e.g.
    x5/x8, x20/x24) while columns 1/3/5/7 are binary flags.  Verified on
    915/1,980 sampled meshes; a distribution-preserving shuffle of column 2
    drops the match to 0/500.  Returns ``(ratio4, ratio6)`` when the rule
    holds for every vertex, else ``None``.  This is a structural finding,
    not a claim about engine UV semantics.
    """
    if vertex_count <= 0 or len(data) != vertex_count * 32:
        return None
    rows = [struct.unpack_from("<8f", data, i * 32) for i in range(vertex_count)]
    nonzero = next((row for row in rows if abs(row[2]) > 1e-9), None)
    if nonzero is None:
        return None
    ratios = (nonzero[4] / nonzero[2], nonzero[6] / nonzero[2])

    def holds(column: int, ratio: float) -> bool:
        return all(abs(row[column] - ratio * row[2])
                   <= 1e-3 * max(1.0, abs(row[column])) for row in rows)

    if not holds(4, ratios[0]) or not holds(6, ratios[1]):
        return None
    return ratios


def unpack_vertex_color(value: int) -> tuple[int, int, int, int]:
    """Decode a GTR2 base-vertex f7 word into its four bytes.

    Corpus-verified on 11,841 vertices across 40 GTR2/GTL meshes with varying
    f7: the high byte is always 255 and the three lower bytes are equal
    (grayscale colors such as 0xff343434). This is a packed color, **not** a
    packed UV pair. Byte/channel ordering is not asserted because all sampled
    colors are grayscale.
    """
    return tuple((value >> (8 * i)) & 0xFF for i in range(4))


def _extract_ascii_strings(raw: bytes, min_len: int = 4) -> List[str]:
    out: List[str] = []
    i = 0
    while i < len(raw):
        bch = raw[i]
        if 32 <= bch < 127:
            j = i
            while j < len(raw) and 32 <= raw[j] < 127:
                j += 1
            if j - i >= min_len:
                out.append(raw[i:j].decode('latin-1', 'replace'))
            i = j
        else:
            i += 1
    return out


# New-layout material record offsets verified from GTR2's material serializer
# (`0x5e7350` file order; see docs/format-findings.md §17/addendum and
# gmt_layout.MAT_* offsets). Three shader tiers are stored at
# 0x98 + level * 0x108; the texture count is the u32 at 0x3c8 (968).
MATERIAL_NAME_SIZE = 64
MATERIAL_FLAGS_OFF = 0x40
MATERIAL_SHADER_OFF = 0x98
MATERIAL_SHADER_STRIDE = 0x108
MATERIAL_SHADER_LEVELS = 3
MATERIAL_TEXCOUNT_OFF = 0x3C8


@dataclass
class GmtStage:
    index: int
    name: str
    raw: bytes
    strings: List[str] = field(default_factory=list)
    tail_u32_64: int = 0  # observed; semantics unconfirmed
    tail_u32_65: int = 0  # observed; semantics unconfirmed


@dataclass
class GmtMaterial:
    index: int
    raw: bytes
    name: str
    strings: List[str]
    header_raw: bytes = b""  # first 152 bytes of material record (observed)
    stages: List[GmtStage] = field(default_factory=list)

    @property
    def shader(self) -> Optional[str]:
        """Return the first shader-like string (L0/L1/L2...) or None.

        GMT materials store shader names in the string table; there is no
        dedicated shader field. This convenience property is conservative and
        returns the first match only.
        """
        for s in self.strings:
            if len(s) >= 2 and s[0] == 'L' and s[1] in '012':
                return s
        return None


def _decode_texture_name_field(field: bytes, *, w0: int, w1: int) -> str:
    """Decode a 64-byte C-string texture name field.

    GSC/Reiza writers leave stale bytes after the NUL when a shorter pseudo
    texture name (e.g. ``MATH``) overwrites a longer name in place; the C
    string ends at the first NUL, so those trailing bytes are not active
    texture references. Explicit split forms are joined; standard record
    one-digit image counters use the client's two-digit counter width. In the
    alternate (24, 0xffffffff) family, an already complete image name wins
    over a stale split suffix.
    """
    first, sep, rest = field.partition(b"\x00")
    if (w0 == 24 and w1 == 0xffffffff
            and first.upper().endswith(
                (b".DDS", b".TGA", b".BMP", b".PNG", b".JPG", b".JPEG"))):
        return first.decode("latin-1", "replace").strip()
    suffix = rest.rstrip(b"\x00")
    image_extensions = (b".DDS", b".TGA", b".BMP", b".PNG",
                        b".JPG", b".JPEG")
    if (sep and len(field) == 64 and len(rest) > len(suffix) and
            (w0, w1) in ((0x20014, 6), (0, 1)) and
            not first.upper().endswith(image_extensions)):
        match = re.fullmatch(rb"([0-9])(\.(?:DDS|TGA|BMP|PNG|JPG|JPEG))",
                             suffix, re.I)
        if match:
            return (first + b"0" + suffix).decode("latin-1", "replace").strip()
    if sep and re.match(rb"^[0-9]+\.[A-Za-z0-9]+$", suffix):
        return (first + suffix).decode("latin-1", "replace").strip()
    return first.decode("latin-1", "replace").strip()


def material_texture_records(material) -> List[dict]:
    """Parse active texture records from a new-layout GMT material record.

    Material record layout (verified from GTR2 serializer / stock + converted
    samples; see docs/format-findings.md): header/stage data ends at 0x3c8
    where the texture count lives; records start at 0x3cc.  A gate-1 record
    is 172 bytes; gate>1 adds a count word, a ``count*4`` blob and 8 bytes
    (``76 + (gate>1 ? 4+count*4+8 : 0) + 96``).  This matches 100% of 5,436
    CampoGrande/Velopark material records and lets audit/resolver inspect
    active texture slots without scanning arbitrary ASCII strings.
    """
    raw = bytes(getattr(material, "raw", b""))
    if len(raw) < MATERIAL_TEXCOUNT_OFF + 4:
        return []
    count = struct.unpack_from("<I", raw, MATERIAL_TEXCOUNT_OFF)[0]
    if count <= 0 or count > 128:
        return []
    pos = MATERIAL_TEXCOUNT_OFF + 4
    records = []
    for slot in range(count):
        if pos + 76 > len(raw):
            break
        field = raw[pos:pos + 64]
        w0, w1, gate = struct.unpack_from("<III", raw, pos + 64)
        name = _decode_texture_name_field(field, w0=w0, w1=w1)
        blob_count = 0
        record_len = 172
        if gate > 1:
            if pos + 80 > len(raw):
                break
            blob_count = struct.unpack_from("<I", raw, pos + 76)[0]
            if blob_count > 4096:
                break
            record_len = 172 + 4 + blob_count * 4 + 8
        if pos + record_len > len(raw):
            break
        records.append({
            "slot": slot, "name": name,
            "field_offset": pos, "record_offset": pos,
            "record_length": record_len,
            "w0": w0, "w1": w1, "gate": gate, "blob_count": blob_count,
            "field_bytes": field,
        })
        pos += record_len
    return records


@dataclass
class GmtFile:
    source_path: Optional[Path]
    original: bytes
    obj_list_offset: int
    flags: int
    magic: bytes
    header_18_16c: bytes  # unknown/preserved
    mesh_first: int
    meshes: List[GmtMesh]
    tail: bytes  # obj_list_offset .. EOF
    materials: List[GmtMaterial] = field(default_factory=list)
    gaps: bytes = b""  # not used; we preserve via original

    @property
    def mesh_count(self) -> int: return len(self.meshes)


def _detect_stride(d: bytes, rec: List[int]) -> int:
    vc, vo = rec[3], rec[4]
    v6 = rec[6]
    if vc <= 0:
        return 32
    if v6 > vo and (v6 - vo) % vc == 0:
        return (v6 - vo) // vc
    # fallback
    if vo + vc * 48 <= len(d) and v6 == vo + vc * 48:
        return 48
    return 32


def _sequential_material_starts(tail: bytes,
                                count: int) -> Optional[List[int]]:
    """Walk material records sequentially using the texture-count field.

    GTR2/rF1 material records are variable-length (0x3cc fixed header/stages
    plus one 172-byte or gate>1 record per texture).  Relying on an L0 stage-0
    token misses materials whose stage-0 name is empty or non-L0, which made
    callers fall back to equal-split offsets and corrupt fields in
    ``normalize_material_tiers``.  Return starts only when the walk consumes
    the tail exactly; otherwise let the legacy heuristic handle malformed or
    variant records.
    """
    if count <= 0 or len(tail) < MATERIAL_TEXCOUNT_OFF + 4:
        return None
    starts: List[int] = []
    pos = 8
    for _ in range(count):
        n_off = pos + MATERIAL_TEXCOUNT_OFF
        if n_off + 4 > len(tail):
            return None
        ntex = struct.unpack_from("<I", tail, n_off)[0]
        if ntex > 128:
            return None
        starts.append(pos)
        pos = n_off + 4
        for _slot in range(ntex):
            if pos + 76 > len(tail):
                return None
            gate = struct.unpack_from("<I", tail, pos + 72)[0]
            record_len = 172
            if gate > 1:
                if pos + 80 > len(tail):
                    return None
                blob_count = struct.unpack_from("<I", tail, pos + 76)[0]
                if blob_count > 4096:
                    return None
                record_len = 172 + 4 + blob_count * 4 + 8
            if pos + record_len > len(tail):
                return None
            pos += record_len
    return starts if pos == len(tail) else None


def _find_material_starts(tail: bytes, count: int) -> List[int]:
    sequential = _sequential_material_starts(tail, count)
    if sequential is not None:
        return sequential
    # Heuristic fallback for malformed or variant records without a clean
    # sequential length walk: material records have a NUL-terminated "L0..."
    # shader string
    # at +152. Match the full shader-like token rather than bare b"L0": a
    # material name such as PTBRCKWAL01 contains "L0", and binary fields can
    # contain the two bytes by chance; those false hits previously forced the
    # equal-split fallback and shifted every material boundary (PITWAL01.GMT).
    starts = []
    for match in re.finditer(rb'L0[!-~]{2,}\x00', tail):
        s = match.start() - 152
        if s < 8:
            continue
        name_field = tail[s:s + 64]
        name = name_field.split(b'\0', 1)[0]
        if not name or any(b < 32 or b == 127 for b in name):
            continue
        if b'\0' not in name_field and len(name) >= 64:
            continue
        starts.append(s)
    starts = sorted(set(starts))
    if len(starts) == count and starts[0] == 8:
        return starts
    # Preserve the historical broad match for layouts where the L0 shader
    # token is not a clean NUL-terminated printable string but still yields
    # exactly the declared number of records.
    legacy = sorted({m.start() - 152 for m in re.finditer(b'L0', tail)
                     if m.start() >= 152 and m.start() - 152 >= 8})
    if len(legacy) == count and legacy[0] == 8:
        return legacy
    # Fallback: equal split
    rec_size = (len(tail) - 8) // count if count else 0
    if rec_size <= 0:
        return []
    return [8 + i * rec_size for i in range(count)]


def _parse_materials(tail: bytes) -> List[GmtMaterial]:
    if len(tail) < 8:
        return []
    _h0, _h1, count = struct.unpack_from('<HHI', tail, 0)
    if count <= 0 or count > 4096:
        return []
    starts = _find_material_starts(tail, count)
    if not starts:
        return []
    mats: List[GmtMaterial] = []
    for i, start in enumerate(starts):
        end = starts[i + 1] if i + 1 < len(starts) else len(tail)
        raw = tail[start:end]
        name = raw[:64].split(b'\x00', 1)[0].decode('latin-1', 'replace')
        strings = _extract_ascii_strings(raw)
        stages: List[GmtStage] = []
        if len(raw) >= 152 + 264:
            for si in range(4):
                sb = 152 + si * 264
                if sb + 264 > len(raw):
                    break
                sraw = raw[sb:sb + 264]
                sname = sraw[:64].split(b'\x00', 1)[0].decode('latin-1', 'replace')
                t64, t65 = struct.unpack_from('<II', sraw, 256) if len(sraw) >= 264 else (0, 0)
                stages.append(GmtStage(index=si, name=sname, raw=sraw, strings=_extract_ascii_strings(sraw), tail_u32_64=t64, tail_u32_65=t65))
        mats.append(GmtMaterial(index=i, raw=raw, name=name, strings=strings, header_raw=raw[:152], stages=stages))
    return mats


def _decode_base_vertices(vertex_data: bytes, count: int) -> List[GmtVertexBase]:
    out: List[GmtVertexBase] = []
    for i in range(count):
        off = i * 32
        if off + 32 > len(vertex_data):
            break
        f0, x, y, z, nx, ny, nz = struct.unpack_from('<I3f3f', vertex_data, off)
        f7 = struct.unpack_from('<I', vertex_data, off + 28)[0]
        out.append(GmtVertexBase(f0=f0, x=x, y=y, z=z, nx=nx, ny=ny, nz=nz, f7=f7))
    return out


def _decode_extra_vertices(extra_data: bytes, count: int) -> List[GmtVertexExtra]:
    out: List[GmtVertexExtra] = []
    for i in range(count):
        off = i * 16
        if off + 16 > len(extra_data):
            break
        u = list(struct.unpack_from('<4I', extra_data, off))
        f = list(struct.unpack_from('<4f', extra_data, off))
        out.append(GmtVertexExtra(raw_u32=u, raw_f32=f))
    return out


def build_stage_type_map(materials: List[GmtMaterial]) -> dict:
    """Map new-layout GMT stage name -> dominant type (tail_u32_64).

    Mirrors `race_gmt.build_stage_type_map()`. Per-format maps are required:
    new-layout values differ from RaceGMT (e.g. L1SPECULART0 is 4, not 5).
    Returns `{name: (dominant_type, count, total)}`, ignoring implausible tails.
    """
    from collections import Counter
    counts: dict[str, Counter] = {}
    for material in materials:
        for stage in material.stages:
            if not stage.name or stage.tail_u32_64 >= 100:
                continue
            counts.setdefault(stage.name, Counter())[stage.tail_u32_64] += 1
    return {name: (c.most_common(1)[0][0], c.most_common(1)[0][1], sum(c.values()))
            for name, c in counts.items()}


def parse_gmt(path: str | Path, data: bytes | None = None) -> GmtFile:
    p = Path(path)
    d = data if data is not None else p.read_bytes()
    if len(d) < 0x174:
        raise ValueError(f"GMT too small: {p}")
    obj_off, flags, magic = struct.unpack_from("<II16s", d, 0)
    header_18_16c = d[0x18:0x16C]
    mesh_count, mesh_first = struct.unpack_from("<II", d, 0x16C)
    if not (0 <= mesh_count <= 256 and mesh_first >= 0x174 and mesh_first + mesh_count * 108 <= len(d)):
        # still return a best-effort parse
        mesh_count, mesh_first = 0, mesh_first
    meshes: List[GmtMesh] = []
    for i in range(mesh_count):
        raw = list(struct.unpack_from("<27I", d, mesh_first + i * 108))
        stride = _detect_stride(d, raw)
        rec = GmtMeshRecord(raw=raw, vertex_stride=stride)
        v_end = rec.vertex_end
        i_end = rec.index_bytes_end
        v_data = d[rec.vertex_offset:v_end] if rec.vertex_offset <= len(d) else b""
        i_data = d[rec.index_offset:i_end] if rec.index_offset <= len(d) else b""
        base_vertices = _decode_base_vertices(v_data, rec.vertex_count)
        extra = b""
        extra_vertices: List[GmtVertexExtra] = []
        s2 = b""
        s3 = b""
        if rec.has_extra_vertex_block:
            extra = d[rec.raw[5]:rec.raw[6]] if rec.raw[6] <= len(d) else b""
            extra_vertices = _decode_extra_vertices(extra, rec.vertex_count)
        if rec.raw[6] > 0:
            # Two layouts occur in the corpus: an explicit end marker in
            # rec[7]/rec[8], or a single block at rec[6] that runs up to the
            # index array (86% of sampled GTR2 meshes). Expose both so the UV
            # candidate stream is visible to decoders.
            if rec.stream2_end > rec.raw[6]:
                # Explicit stream end (two-stream layout): preserve the
                # declared blob verbatim, whatever its size.
                end = rec.stream2_end
                if end <= len(d):
                    s2 = d[rec.raw[6]:end]
            else:
                # Single-block fallback: rec[6] runs to the index array.
                # Require the verified vc*32 size so a few anomalous files
                # do not expose misaligned blocks.
                end = rec.index_offset
                if end - rec.raw[6] == rec.vertex_count * 32 and end <= len(d):
                    s2 = d[rec.raw[6]:end]
            if rec.stream3_end > rec.stream2_end and rec.stream2_end > 0:
                s3 = (d[rec.stream2_end:rec.stream3_end]
                      if rec.stream3_end <= len(d) else b"")
        meshes.append(GmtMesh(record=rec, vertex_data=v_data, index_data=i_data, base_vertices=base_vertices, extra_vertices=extra_vertices, extra_vertex_data=extra, stream2_data=s2, stream3_data=s3))
    tail = d[obj_off:] if obj_off <= len(d) else b""
    materials = _parse_materials(tail)
    return GmtFile(
        source_path=p, original=d, obj_list_offset=obj_off, flags=flags, magic=magic,
        header_18_16c=header_18_16c, mesh_first=mesh_first, meshes=meshes, tail=tail, materials=materials, gaps=b""
    )


def build_synthetic_gmt(meshes: List[GmtMesh], flags: int = 0x20,
                        tail: bytes = b"", mesh_first: int = 0x174) -> bytes:
    """Build a structurally valid new-layout GMT without a template file.

    Corpus-verified: the zeroed 0x18..0x16C header region and an empty material
    tail parse cleanly and pass `validate_materials.check_gmt()`. The result is
    useful as a test fixture or a fallback container, but it carries **no
    materials or textures**, so it is not a render-ready GTR2 replacement for
    a real template. Callers must supply fully built `GmtMesh` objects.
    """
    if not meshes:
        raise ValueError("at least one mesh is required")
    container = GmtFile(
        source_path=Path("synthetic.gmt"),
        original=bytes(mesh_first + len(meshes) * 108 + 4),
        obj_list_offset=0,
        flags=flags,
        magic=GMT_MAGIC,
        header_18_16c=bytes(0x16C - 0x18),
        mesh_first=mesh_first,
        meshes=meshes,
        tail=tail,
        gaps=b"",
    )
    return relayout_gmt(container)


def relayout_gmt(g: GmtFile, align: int = 4,
                 data_start: int | None = None,
                 table_a: bytes | None = None) -> bytes:
    """Rebuild a GMT with all mesh blobs packed contiguously after the mesh table.

    Unlike :func:`write_gmt`, which edits data in place at the original offsets,
    this recomputes every offset in the 108-byte mesh records and in the file
    header. Use it after a mesh's data changed size (e.g. vertices were added).

    ``data_start``: when given, mesh blobs are packed starting there instead of
    right after the mesh table, and everything before it (header pairs 2-4,
    Table A/B data and the mesh-name region) is preserved from ``original``.
    Header pair 4 (vertex-base count/offset) is rewritten to ``(0, first mesh
    vertex offset)``, matching stock GTR2 files. This produces the stock-like
    layout the GTR2 loader requires for VRL-converted tracks.

    ``table_a``: when given (36-byte triangle records, see
    ``gmt_layout.triangle_table_a``), a generated Table A is written right
    after the mesh table (4-byte zero lead at the header-pair-2 offset,
    records at +4, matching stock files), header pair 2 becomes
    ``(record count, table offset)``, pair 3 (Table B) becomes ``(0, 0)``
    as in the runtime-proven ``gmt_layout.old_to_new_semantic`` writer, and
    mesh blobs follow the table. Pair 4 is rewritten as for ``data_start``.
    Mutually exclusive with ``data_start``.

    Per-mesh blobs are copied verbatim in this order: vertex block (base 32-byte
    records, plus the trailing 16-byte-per-vertex extra block when present),
    stream 2, stream 3, then the index blob (whose leading 4 bytes and trailing
    4 bytes are preserved exactly as parsed). The material tail is appended last
    and ``obj_list_offset`` is rewritten. Bytes 0..mesh_first (including the
    unknown region between the fixed header and the mesh table) are preserved.

    Unknown gap bytes that existed *between* the original blobs are not carried
    over; use :func:`write_gmt` when an in-place, byte-for-byte lossless edit is
    required. The returned bytes reparse with :func:`parse_gmt` with identical
    mesh blob contents, counts, materials and tail.

    Verified invariants (41,899 sampled GTR2 meshes): vertex blob length is
    at least ``vertex_count * (48 if extra block else 32)`` (legacy rF1
    conversions may carry a larger extra block, preserved verbatim) and index
    blob length is ``4 + index_count * 2``; a ValueError is raised otherwise.
    """
    if data_start is not None and table_a is not None:
        raise ValueError("data_start and table_a are mutually exclusive")
    if table_a is not None and len(table_a) % 36:
        raise ValueError("table_a length must be a multiple of 36")
    count = len(g.meshes)
    # The template may be a small stock mesh (e.g. the track template
    # XCORNERL1S is 2,500 B) reused for an output with more mesh records than
    # the template had; mesh records are rewritten below, so only require the
    # header/name region up to mesh_first to exist and zero-extend as needed.
    if g.mesh_first < 0x174 or g.mesh_first > len(g.original):
        raise ValueError("invalid mesh table location")
    if align < 1 or (align & (align - 1)) != 0:
        raise ValueError("align must be a positive power of two")

    def pad(pos: int) -> int:
        return (pos + align - 1) & ~(align - 1)

    records: list[list[int]] = []
    blobs: list[tuple[int, bytes]] = []
    table_a_off = 0
    if table_a is not None:
        # Generated Table A sits right after the mesh table, before the
        # vertex blobs (stock order); pair 3 (Table B) is zeroed below.
        # An explicitly empty table still rewrites pairs 2-4 (count 0).
        preserve_end = g.mesh_first + count * 108
        cursor = pad(preserve_end)
        if table_a:
            table_a_off = cursor
            blobs.append((table_a_off, struct.pack("<I", 0) + table_a))
            cursor += 4 + len(table_a)
    else:
        cursor = pad(data_start if data_start is not None
                     else g.mesh_first + count * 108)
        preserve_end = (max(g.mesh_first + count * 108, cursor)
                        if data_start is not None else g.mesh_first)
    if data_start is not None and preserve_end > len(g.original):
        raise ValueError("data_start beyond original file")
    for m in g.meshes:
        rec = list(m.record.raw)
        vc = m.record.vertex_count
        ic = m.record.index_count
        extra = m.record.has_extra_vertex_block
        expect_v = vc * (48 if extra else 32)
        # Legacy rF1 conversions can carry an extra block whose record count
        # differs from vertex_count, so the blob may exceed vc*32. Preserve it
        # verbatim and mark rec[6] at its actual end; reparse then reads the
        # same blob (verified in gmt_tool/rf1 pipeline tests).
        if len(m.vertex_data) < expect_v:
            raise ValueError(f"mesh {len(records)}: vertex blob {len(m.vertex_data)} < {expect_v}")
        if len(m.index_data) != 4 + ic * 2:
            raise ValueError(f"mesh {len(records)}: index blob {len(m.index_data)} != {4 + ic * 2}")

        vo = cursor
        blobs.append((vo, m.vertex_data))
        cursor += len(m.vertex_data)
        rec[3] = vc
        rec[4] = vo
        rec[5] = vo + vc * 32 if extra else 0
        # Preserve the anomalous r6==0 case seen in one original mesh; otherwise
        # r6 marks the end of the combined base+extra vertex block. A nonzero
        # r6 is required for streams to be recognised on reparse.
        has_streams = bool(m.stream2_data or m.stream3_data)
        rec[6] = (0 if (m.record.raw[6] == 0 and not has_streams)
                  else vo + len(m.vertex_data))

        if has_streams:
            # raw[7]/raw[8] are END offsets of stream2/stream3 respectively;
            # both streams start at raw[6] (the end of the vertex block).
            blobs.append((cursor, m.stream2_data))
            cursor += len(m.stream2_data)
            rec[7] = cursor
            blobs.append((cursor, m.stream3_data))
            cursor += len(m.stream3_data)
            rec[8] = cursor
        else:
            rec[7] = rec[8] = 0

        io = pad(cursor)
        blobs.append((io, m.index_data))
        cursor = io + len(m.index_data)
        rec[10] = ic
        rec[11] = io
        records.append(rec)

    obj_off = pad(cursor)
    blobs.append((obj_off, g.tail))
    cursor = obj_off + len(g.tail)

    out = bytearray(cursor)
    copy_end = min(preserve_end, len(g.original))
    out[:copy_end] = g.original[:copy_end]
    struct.pack_into("<II16s", out, 0, obj_off, g.flags, g.magic)
    out[0x18:0x16C] = g.header_18_16c[:0x154].ljust(0x154, b"\x00")
    struct.pack_into("<II", out, 0x16C, count, g.mesh_first)
    if table_a is not None:
        struct.pack_into("<II", out, 0x174, len(table_a) // 36,
                         table_a_off if table_a else 0)
        struct.pack_into("<II", out, 0x17C, 0, 0)
    if (data_start is not None or table_a is not None) and records:
        # Vertex-base pair: stock files carry (0, first vertex offset).
        struct.pack_into("<II", out, 0x184, 0, records[0][4])
    for i, rec in enumerate(records):
        struct.pack_into("<27I", out, g.mesh_first + i * 108, *rec)
    for off, blob in blobs:
        if off + len(blob) > len(out):
            raise ValueError("relayout overflow")
        out[off:off + len(blob)] = blob
    return bytes(out)


def write_gmt(g: GmtFile) -> bytes:
    """Reconstruct GMT preserving original bytes for unknown/gap regions.

    This updates known structural fields (header, mesh table, mesh data locations as-is)
    and writes mesh vertex/index blobs and tail at their original offsets. Use
    :func:`relayout_gmt` when a mesh blob changed size and offsets must be rebuilt.
    """
    out = bytearray(g.original)
    # header
    struct.pack_into("<II16s", out, 0, g.obj_list_offset, g.flags, g.magic)
    out[0x18:0x16C] = g.header_18_16c[:0x154].ljust(0x154, b"\x00")
    struct.pack_into("<II", out, 0x16C, len(g.meshes), g.mesh_first)
    # mesh records and data
    for i, m in enumerate(g.meshes):
        off = g.mesh_first + i * 108
        struct.pack_into("<27I", out, off, *m.record.raw)
        vo = m.record.vertex_offset
        io = m.record.index_offset
        ve = vo + len(m.vertex_data)
        ie = io + len(m.index_data)
        if ve <= len(out):
            out[vo:ve] = m.vertex_data
        if ie <= len(out):
            out[io:ie] = m.index_data
    # tail
    if g.obj_list_offset + len(g.tail) <= len(out):
        out[g.obj_list_offset:g.obj_list_offset + len(g.tail)] = g.tail
    return bytes(out)
