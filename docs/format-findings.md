# Consolidated format & reverse-engineering findings

Rejected hypotheses are indexed in `docs/negative-results-index.md`; the
chronological experiment log is `docs/open-issues-research.md`.


**Start here** when working on ISIMotor/SimBin formats, EXEs, or telemetry. This
is a topic-organized index of *verified* findings; `docs/open-issues-research.md`
keeps the chronological experiment log (including superseded claims). Nothing
here is a speculation: each entry has either an independent decoder with
regression tests or an explicitly documented negative.

## 0. SimBin texture lookup is extension-insensitive (2026-11-29)

Material strings name textures by **stem**, not by exact filename. Scanning all
623 stock GTR2 archives (17,117 GMT members) found 1,327 distinct `.tga`
material references: **1,295 (97.6%)** have a `.dds` archive member with the
same stem, while only **20 (1.5%)** have an exact `.tga` member. Example: Brno's
GMTs reference `grdr.tga`, `trackedge01.tga`, `stlit.tga` and `ptlit.tga`; the
first two ship as `GRDR.DDS`/`TRACKEDGE01.DDS` in the track archives and the
last two as `STLIT.DDS`/`PTLIT.DDS` in `Locations/shared/Misc.GTR`. Therefore a
converter must resolve a missing `.tga` reference against same-stem `.dds`
payloads and store the payload under its **real** image name, never under the
`.tga` reference name. Stem candidates must still be content-unique and limited
to image suffixes (a same-stem `.gmt` is a mesh, not a texture). Quick-tier
tests: `test_extension_insensitive_resolution`,
`test_extension_insensitive_texture_reference`.

## 0a. Surface prefixes and GMT v2.10 facts from an external converter (2026-11-29)

The GPLv3 reference converter in `../ac2gtr2/` (`NOTES.md`, `gmt_gtr2.py`,
`verify_install.py`) independently documents GTR2 surface prefixes used by
`specialfx.tec`: `road`, `conc`, `rmbl`, `gras`, `grvl`/`grv`, `dirt`, `cwal`,
`twall`, `grdr`, and maps rF1 prefixes `rdax/rdta/rdcp/rged/stick → road_`,
`grxs → gras_`, `dstg/gtrp → grvl_`, `twal → twall_`, `cem/wall/safer → cwal_`.
This corroborates our `validate_materials` diagnostics and is a candidate
source of *facts* for a future material adapter (reimplement; do not copy the
GPLv3 code). The same notes report 532-byte GMT v2.10 headers and 108-byte mesh
descriptors, consistent with our `gmt_format` model. Its changelog also reports GTR2 runtime hazards we had not catalogued: HAT
memory explosion from degenerate/needle/distant terrain triangles; AIW
`pitspots` >60 or empty `[GRID]`/`[TELEPORT]` crashes; 32-char location folders,
31-char `Instance=` names and 16-char layout IDs; and flicker from coincident
same-normal triangles. These are external reports, not independently reproduced
here. Full source-level notes: `knowledge/topics/ac2gtr2.md`.

## 0b. Corpus cross-check of ac2gtr2 safety rules (2026-11-29)

Read-only scan of all `../<game>/GameData` corpora; these are observations, not
proof of engine limits:

- **Location folders:** maximum name length 13 (GTR2), 12 (GTL), 17 (rF1),
  18 (Race07Complete), 20 (GSC/SCE/AMS); zero folders exceeded 32 characters.
- **`Instance=` names:** GTR2 26,944 instances across 34 TRKs, max length 25;
  GTL 13,322 names, max 25; Race07Complete 33,776 names with **17 >31, max
  48**. Converted Race07 outputs contain **127 >31, max 48**. Therefore the
  ≤31 rule is a GTR2/GTL target constraint, not an ISIMotor-wide rule.
- **`garagespots`:** GTR2 (34 AIWs), GTL (25), rF1 (39), GSC, SCE and AMS all
  have max 3. Race07Complete has 8 AIWs with values 6–40, and 8 converted
  Race07 AIWs still carry them — a concrete GTR2-target mismatch.
- **`pitspots`:** max 52 in every corpus; `startinggrid` up to 122. No corpus
  exceeds ac2gtr2's pitspots 60 threshold, so it remains a heuristic.
- **HAT needles:** real GTR2 HATs have 0.4–1.34% of leaves with >50 m edge and
  <10 m altitude, max edge 126–150 m (Brno/Anderstorp/Barcelona). The external
  "needles crash" rule cannot be universal; it is likely specific to generated
  AC collision geometry.
- **TRK shared archives:** all 34 stock GTR2 TRKs list `TeamMaps2.gtr` and
  `Misc.gtr`; 20 list `Skies_central.gtr`. Converted Race07 TRKs list only
  `Misc.gtr`; runtime impact unknown.

Implemented from this check: the Race07 converter now clamps `garagespots` to
the actual `GarPos` slot count (1..3) and shortens `Instance=` names over 31
characters deterministically. Full table and caveats: `knowledge/topics/ac2gtr2.md`.

## 1. GMT layouts and ISI encryption

- Three generations: **old layout** (magic `c8cfd2d8…bf90` at `0x1D4`, byte 13
  `a8` in GSC/rF1, `a7` in GTR2/GTL), **new layout** (magic at offset `0x08`,
  108-byte mesh records at `0x16C`), and **GTR1 third magic** (handled by
  `gmt_semantic.read_gtr1_geometry()`).
- A fourth variant, **`RaceGMT\0`**, occurs in 643 Race07Complete meshes. It is
  not a standard GMT: `race_gmt.parse_header()` verifies an 8-byte magic,
  u32 printable-name length, the name, a constant flag word `0x04000020`, four
  finite f32 triples (the third repeated as the fourth in **643/643** files),
  then a payload of mixed f32/u16 records. All 643 files parse cleanly; the payload
  geometry is **not** decoded and `parse_gmt()` returns zero meshes for them.
  Payload probing found f32 triples and u16 index triples at 36-/72-byte
  strides in several models (e.g. `PEOPLE_STAND_01`, `SEATS29_LODA`), but the
  stride is not universal across the 643 files, so no record layout is claimed.
  Full-tier test: `test_racegmt_container_parser`. Payload probing found a
  bounded structure in several models: after the header and a prefix, a run of
  36-byte records begins with u16 index triples `(0,1,2), (3,4,5), ...` for at
  least the first eight records (verified in `PEOPLE_STAND_01/02`, `STAND_25`,
  `SEATS29_LODA`). The index sequence later resets with a model-dependent
  period, so only the opening run is asserted. Full-tier test:
  Their five f32 fields are finite and bounded (<1000) in that opening run
  but contain NaNs later, so the alignment is not global. The opening records
  follow `[3x u16 triangle indices][6 zero bytes][u32 record ordinal][5 f32]`
  with the ordinal equal to the record index (0..7 verified in four models).
  Full-tier test: `test_racegmt_payload_has_indexed_36_byte_records`. The
  framing refines further: the six "zero bytes" are actually a **u16 pad plus
  a u32 group index**, giving `[3x u16 indices][u16 0][u32 group][u32 ordinal][5 f32]`.
  In `PEOPLE_STAND_01..05` the table begins at body offset 292 and runs for
  **48 records** with groups 0..4 (counts 8/12/8/14/6); indices restart at
  (0,1,2) at each group boundary. `race_gmt.read_triangle_records()` decodes
  this framing and stops before the following float tables. Full-tier test:
  `test_triangle_record_framing`. Two of the five f32 columns **are positional**:
  across the five `PEOPLE_STAND_0x` variants, columns 1, 2 and 3 shift by
  exactly `header[1]`, `header[2]` and `header[3]`'s per-file deltas
  (agreement at f32 precision, sd < 5e-6 over all 48 triangles). Since the
  header triples are `(max_x, y, z)` and `(min_x, y, z)`, the triple
  `(f3, f1, f2)` is a world-space position inside the header bbox for all
  48 records in all five files. Column 0 is also decoded: a **unit-length
  horizontal projection** of that position,
  `f0 = 0.180519*x + 0.983573*y + 0.00025` (coefficient norm 1.0000015,
  10.4 deg from +y), holding to <0.00045 on all 240 records across the five
  variants. Full-tier test: `test_f0_is_fixed_horizontal_projection`. This
  is now an exact on-disk decoder: immediately after the triangle records a
  count word (48) is followed by one **16-byte** texture-axis entry per record,
  `[cos, 0, sin, 0]`; `race_gmt.read_texture_axes()` returns those pairs and
  `f0 = sin*x + cos*y` reproduces all 240 records to <8e-6. Full-tier test:
  `test_texture_axes_decode_f0`. After the axis entries there is a second
  table: a 12-byte section header then a **contiguous array of 24** 64-byte
  vertices holding `[y,z,x]` world position, `[cos,~0,sin]` axis, two padding
  words (the first NaN) and four repeated `(u,v)` pairs; an earlier reading
  of a leading word as a count of 5 was wrong. A u32 count (24) and 24 u16
  indices `0..23` follow. All five variants share the same UV corners
  (0.73711,-0.00631) and (0.73711,-0.99574).
  `race_gmt.read_racegmt_vertices()` and `read_racegmt_indices()` decode them.
  Full-tier test: `test_vertex_table_has_real_uvs`. The earlier "5-vertex"
  reading and the u16-index mystery are both resolved by the full submesh
  scan: the payload contains **five** `0x20004051` submesh sections, each a
  12-byte header `[magic, group, vertex count]` followed by that many 64-byte
  vertices and a u32+u16 index buffer. Their vertex counts 24/36/24/42/18
  are exactly **3x** the 8/12/8/14/6 triangle records in groups 0..4, and the
  record indices (0,1,2), (3,4,5), ... address the matching group's vertices.
  `race_gmt.read_racegmt_submeshes()` decodes all five, so both triangle
  indices and UVs are resolved. Full-tier test:
  `test_submeshes_resolve_triangle_indices`. Validation must treat the
  three 64-byte words as a **unit normal**, not a horizontal axis: upward
  faces carry `(0,1,0)`. Index buffers are triangle lists (often 1.5x the
  vertex count), not vertex-count strips. With those relaxations
  `read_racegmt_submeshes()` plus `read_variant_submeshes()` decode **643/643** Race07 DLC meshes (~350k
  vertices, ~149k triangles), and all 643 rebuild via `to_gtr2_gmt()` into
  parseable GTR2 GMTs. Coverage was raised from 574 by four assumption removals:
  submesh vertex counts exceed 4,096 (up to 10,515), group indices may start at
  1, the four UV sets may differ, and degenerate zero-normal vertices occur. The two remaining files (`plots01.gmt`/`plots02.gmt` in Zolder09) are a
  distinct simpler RaceGMT variant: a `0x2000403d` header (offset 1255/995,
  unaligned) with 37/32 **88-byte** vertices — `[y,z,x]` position, unit
  normal, NaN/zero pad, unit tangent and bitangent, four UV pairs — followed
  by 51/36 `u16` indices. `read_variant_submeshes()` decodes them, bringing
  coverage to **643/643**. Full-tier tests:
  `test_racegmt_corpus_converts_to_gtr2` and
  `test_variant_submeshes_decode_zolder09_plots`.
  Column 4 of the triangle record remains unassigned.
  Column 4 keeps the same spatial coefficients across variants but has a
  residual of 0.22 under a linear fit; a transform search over x, -x, |x|,
  log|x|, sqrt|x|, 1/x, x^2, the perpendicular horizontal projection and
  hypot(x,y) gives nearly identical correlations (|r| = 0.930..0.939), so
  no simple mapping is implied and column 4 remains unassigned; 113/643 files carry a table at offset 292, so no
  universal payload layout is claimed. Full-tier test:
  `test_f32_columns_track_header_translation`.
- `gmt_layout.is_old()/is_new()` detect layouts; `old_to_new_semantic()` rebuilds
  a new-layout mesh from decoded old-layout geometry. The semantic reader now
  recognizes all observed mesh-record magic low words (`0x4001/11/13/15/31/35`
  and `0x6011/15/35`); previously `0x60xx` files (BRIDGE1, cameras, etc.) had
  zero recognized submeshes. **2026-12-16 AMS full batch:** `0x20004031` was
  present in `gmt_semantic.SUBMESH_MAGICS` but omitted from `MAGIC_LO`; adding
  it decoded previously failing AMS glass/body members (`RZ_GLASS_B`,
  `STOCK_CHV_FRONT_D/E`, `MINI_BODY_A/C`, etc.) and also recovered missed
  submeshes in existing files. AMS full conversion went from 21/45 clean model
  roots (11,616 meshes, 38 failed members, 576 unresolved CAS refs) to 43/45
  clean (12,026 meshes, 0 failed members, 0 unresolved CAS refs; remaining 2
  roots have 3 source-side `.veh` descriptors referencing absent `.hdv` files).
  Source files can also have `&` in mesh names (`FVIN_WH_S&B_LF_A.gmt`); CAS
  MeshFile scanning now preserves non-whitespace names instead of truncating
  at `&`.
- A **template-free container** can be synthesized: `gmt_format.build_synthetic_gmt()`
  builds a valid new-layout GMT from mesh objects alone (zeroed 0x18..0x16C
  header, empty material tail). It parses, round-trips and passes
  `validate_materials.check_gmt()`, but carries no materials/textures, so it is
  a test/fallback container rather than a render-ready conversion.
- GTL archives are already new-layout: 2,529 sampled GMTs from `.gtl` archives
  all carried the new magic, so GTL→GTR2 needs no mesh relayout (only TRK/GDB/
  archive-convention fixes). Full-tier regression test.
- **Critical:** ISI-encrypted GSC-family GMT members must be decrypted with
  `isi_crypt.decrypt_bytes(raw, skip=4)`. `skip=1` leaves a spurious per-file XOR
  layer that *looks* like a "region mask schedule" but corrupts bulk vertices.
  With `skip=4`, 150/150 sampled members have submeshes, plausible positions and
  faces. `gmt_semantic.decode_gsc_member()` implements the validated path;
  `decode_gsc_xor_gmt()` is retained only as a historical artifact path.
- **rF1 structural vs semantic bridge:** `rf1_to_gtr2.convert_bytes()` defaults
  to `gmt_layout.old_to_new()`, which fills only the first mesh record of a
  multi-object GMT; on a 150-member sample that path passes
  `validate_conversion.validate()` **0/150** times (82 sources have >1
  submesh). Passing `relayout=True` uses `old_to_new_semantic()` and passes
  **150/150** with all positions/UVs/faces/f0 preserved. Prefer the semantic
  path for rF1 conversions. Full-tier test:
  `test_rf1_semantic_conversion_validates`.
- `gmt_semantic.find_submeshes()` scans both layouts; `read_gsc_geometry()`
  applies a quality gate (`finite_positions`, `plausible_positions`, `face_count`)
  before any geometry is trusted.

## 2. GSC → GTR2 mesh conversion

- `gmt_layout.gsc_member_to_gtr2(raw_member)` and
  `python3 gmt_layout.py INPUT OUTPUT --gsc` produce GTR2-layout GMTs.
- Verified on 150/150 members: output parses with `gmt_format.parse_gmt()`;
  vertex/face counts, original `f0` markers, normals and `f7` colours are
  preserved (raw 32-byte vertex records are copied, not rebuilt). Index
  integrity verified on 40 converted meshes / 56,273 triangles: no out-of-range
  indices and no degenerate faces. UVs are preserved exactly on 150/150
  sampled members (source vs converted pairs compared byte-for-byte).
- **Winding:** GSC, rF1 old-layout and GTR2 target meshes all show *inverted*
  face winding relative to stored normals (cross-product agreement ~0 forward,
  ~1 reversed). Do **not** flip indices during conversion.
- **GTR1 placeholder descriptors.** Some GTR1 meshes carry a descriptor whose
  index list is entirely `(0, 0, 0)` (Monza `FENCE6P*`, Viper brake lights) while
  their real geometry sits in the rF1-style object mesh (8-u32 table at `0x11c`).
  `gtr1_to_gmt.geometry_from_gtr1()` falls back to that object mesh when the
  descriptor path yields no valid triangle. The last 3 (`Barcelona.gtr`
  `HOUSERED`/`TOWERCONTROL`, `Spa.gtr` `TRACK`) use the `GMOTOR_GMT_1.00`
  container with header `GMOTOR_GMT_1.00\0`, a u32 material count/name table,
  material records, and no `0x11c`/`0x194` table: `gmt_semantic.read_gtr1_gmotor()`
  decodes them from 48-byte vertex records (pos xyz at +0, normal xyz at +12,
  color word `0x00ffffff` at +24, UV/extra floats at +32/+36) and u16 index
  buffers after each vertex run (white-color-marker runs of 48-byte records).
  Housered's sequential 3-index triangle-list buffers (80 tris/240 verts) are
  distinguished from Tower/Track triangle-strip buffers with degenerate
  separators (Tower 350 tris/684 verts; Track 3,337 tris/2,997 verts);
  `gtr1_to_gmt` writes them with UVs, verified geometry/UV round-trip. Result:
  **36,128/36,128 GTR1 archive GMT members decoded (0 failures)**; Barcelona and
  Spa packages rebuild with 0 failed members and audit 0 problems.
- **GTR1 mounted duplicate GMT names (2026-12-30).** A fresh selected-TRK
  audit of 14 converted location roots/18 TRKs found 2,793 per-TRK
  occurrences of referenced GMT basenames duplicated across mounted archives
  in Anderstorp, Brno, Magny-Cours, Monza, Oschersleben and Spa. The source
  Anderstorp P1/base archive pairs differ for all 37 names. The final converted-byte rerun admitted 1,351 per-TRK occurrences with identical payloads (including seven Anderstorp names), while 1,442 divergent occurrences remain withheld. The archive pair, member indices and hashes
  are retained in `gtr1_strict_mounted_closure_20261230/` reports. The HAT
  extractor's first-TRK-order choice is an offline rule; GTR2 client collision
  precedence has not been established. A strict dependency audit must withhold
  divergent duplicate names rather than silently selecting one copy.
- GTR1 48-byte vertices carry UV pairs in fields 9/10 (fields 8/11 are always
  zero in 20,017 sampled vertices). `gtr1_to_gmt.uvs_from_gtr1()` extracts
  them and `gtr1_to_gmt()` writes them into the GTR2 UV block; 30/30 sampled
  conversions reproduce source UVs exactly. UVs are available only for
  descriptor-based GTR1 meshes (213/213 sampled); descriptor-less fallback
  meshes have no UV source (187/187 correctly yield none).
- VRL UVs are per corner, so `vrl_to_gmt.prepare_geometry_with_uvs()` expands
  shared vertices into one vertex per corner and rebases triangle indices.
  25/25 sampled conversions round-trip UVs exactly; shuffled UVs fail >90%.
- **VRL has two layouts.** SCGT: per-vertex sections 32/4/4/4/4/4 bytes, M count at
  table[9], indices at table[10], M-float coordinate arrays at table[11]/[12], and a
  zero 60-byte prefix. F1 2000 / F1CS2000 (`gMb1` variant, 200/200 sampled in F1 2000):
  per-vertex sections 32/16/16/4/4, M count at table[8], indices at table[9], M-float
  coordinate arrays at table[10]/[11]; the 60-byte prefix is not required to be zero.
  `simbin_text_tool.read_vrl()` accepts the F1 variant only when every arithmetic
  invariant holds, indices are in range and coordinates are finite. Converting all
  25,392 F1 2000 VRL members wrote 25,392 verified GTR2 GMTs.
- **SCGT car image provenance (2026-12-30):** a full census of six emitted CDB-derived GMTs per car parsed 336/336 GMTs from 56 car packages and enumerated 3,417 active BMP slots (364 unique names). All 364 names match exactly one type-2 member in source `Mas/Cmaps.mas`; the existing raw BMP decoder yields valid Windows `BM` images. Current packages mount a car-local image archive and independently read back all 3,417 slots. This is exact dependency closure, with runtime lookup and visual fidelity still unknown.
- **GTR2 HDC tire/engine stems (2026-12-30):** stock HDC examples use `TireBrand` as a local `.tyr` basename and `[ENGINE] Normal`/`RestrictorPlate` as a local `.eng` basename. The first SCGT G01B Wine trace exposed missing `G01B_TIRES` and `G01B_ENGINE.ENG`; the emitted files were `G01B.tyr`/`G01B.eng`. The corrected 56-car output names the emitted stems; whether these warnings caused the observed pre-Restart crash remains unproven.
- **SCGT tail texture-name evidence (2026-12-27, ATLN4):** raw scan of all
  465 `atln.mas` VRLs found an ASCII token matching an `ATLNMAP.MAS` BMP
  stem in 451 members. `TRK01.VRL` contains 11 null-padded stems at
  `0x46a0`–`0x472b`; the decoded per-vertex `group_ids` range 0–12. The
  string-table and group-ID relationship is not decoded. Entries 15/16
  delimit count/offset-like post-array records; entries 16–23 delimit eight
  same-count 32-bit arrays in examined layouts, but their fields are
  unassigned. A scan restricted to the inferred post-array tail still finds
  stems in 451/465 files, while distinct stem count equals distinct group-ID
  count in only 103/465; the simple one-name-per-used-ID model is rejected,
  but a translation table remains possible. In six sampled VRLs, entries
  13/14 point to count-sized unit xyz vectors (`w=0`), while entries 15–18
  are consistent with per-face primitive-size/index-offset/direction-index
  records. This interpretation remains unverified; entry 19 is finite float
  data, entries 20–22 are zero, and entry 23 is 52 in the samples, with no
  assigned meanings. Face sizes/offsets span each decoded index buffer, but
  per-vertex `group_ids` stay constant across only 22/91, 20/62, 24/60,
  24/60, 4/6, and 50/131 faces respectively; they are not a direct uniform
  face material selector under this interpretation. **Follow-up resolves
  the map relationship:** after the eight arrays, a face-count-sized u32
  selector array precedes the ordered texture-name slots. For all 451 VRLs
  with recognized names, selectors are contiguous `0..name_count-1` and in
  bounds. This is strong evidence for a per-face texture selector;
  converter/runtime verification remains open. See
  `knowledge/topics/scgt-track-runtime.md` for full scope and next probe.
- `batch_convert.py` includes a `gsc` family; all written meshes are re-parsed
  and pass `validate_materials.check_gmt()`. Round-tripping 40 converted
  meshes through `gmt_format.relayout_gmt()` preserves vertex and stream bytes
  exactly.
- **Converted UV range caveat:** shipped GTR2 UVs are mostly small (median
  |u| 0.39, 98.6% within [-1,1]); converted GSC/VRL UVs are much wider
  (median |u| ~0.99, ~55% within [-1,1]). Source→target UVs are exact, so this
  reflects source content, not a conversion bug — but in-game texture tiling
  correctness remains unverified. A finiteness/bounds guard test is included.
 meshes whose record has
  `rec[6] < rec[7] < rec[8]` carry two extra 32-byte-per-vertex streams. In
  20.4% of 1,600 sampled meshes every 8-float stream record follows
  `[U, S, V, S, V, S, V, S]` — only three distinct values per vertex. The
  earlier 46.7% figure used the narrower pre-29d6090 stream selection; the
  enlarged population still sits far above the 0% shuffled baseline. A flat
  road mesh shows column 2 as a planar world-x projection (r=1.0) with columns
  4/6 as ×10/×15 copies, but this is not general (only 39/447 meshes), so UV
  *semantics* remain unassigned. `gmt_format.decode_stream_records()` exposes
  the verified triples; no UV correctness claim is made.
  A broader invariant: `gmt_format.stream_column_signature()` shows column 7
  equals column 1 in 2,594/2,601 (99.73%) stream meshes; the seven exceptions
  are all TRACKnn meshes with a distinct scheme.
- **Cross-corpus confirmation:** JCA-decrypted Volvo and Race07 GMTs expose
  the same UV blocks and signatures: 300/300 parsed meshes per game had a
  `vc*32` block, with 257/300 (Volvo) and 264/300 (Race07) matching the two
  dominant GTR2 signatures. A per-record shuffle control scores 0%.
- `gmt_format.read_mesh_uvs()` is a unified reader: it returns per-vertex
  (u, v) from the 32-byte record's +4/+8 offsets for both single-block and
  two-stream meshes, and agrees with `gmt_semantic.read_gmt()` on 800/800
  sampled meshes spanning both layouts.
- **Integer tiling ratios:** in the `(1,2,3,4,5,6,1)` UV signature, columns 4
  and 6 are often constant integer multiples of column 2 (e.g. ×5/×8, ×20/×24)
  while columns 1/3/5/7 are binary flags — 915/1,980 meshes; shuffling column 2
  drops the match to 0/500. The rule also decodes in JCA-decrypted Race07
  meshes, so it is not GTR2-only. The ratios are material-associated: among 487
  multi-mesh material groups, 91.6% have identical ratios vs 4.8% for a
  distribution-preserving shuffle. A mesh's own ratio also appears as an f32
  in its material record more often than a ratio drawn from the same
  distribution (0.314 vs 0.160), supporting material-level metadata, but no
  fixed material offset was found. `gmt_format.uv_tiling_factors()` exposes it.
- **Two-stream meshes duplicate one UV pair:** in 1,731 two-stream meshes,
  stream3's columns 3..7 are zero in 100%, and columns 1/2 agree with stream2
  per vertex in 96% of meshes (median agreement 1.0 vs 0.023 for shuffled
  stream3 rows). `gmt_format.stream_cross_agreement()` exposes the check. The
  distinct stream3 column 0 is not world-position derived (median |r| 0.135)
  and, like f0, is nonzero only at vertex 0 — any per-vertex correlation
  between the two is a sparsity artefact.
- **Two UV block layouts, both now parsed:** GTR2 uses either explicit stream
  end markers (`rec[6] < rec[7] < rec[8]`, ~18%) or a single `vc*32` block at
  `rec[6]` running up to the index array (~86%). `parse_gmt()` now exposes
  both as `stream2_data`, and repacking preserves vertex and UV bytes on
  563/563 sampled single-block meshes. The single-block fallback is exposed
  **only** when `index_offset - rec[6] == vertex_count*32`; an earlier broader
  fallback exposed misaligned blocks and broke an existing stream-stride test.
  Which layout is used is **exactly**
  predicted by mesh flag bit `0x20` (`rec[1] & 0x20`): 40,327/40,327 sampled
  meshes agree. All converted outputs use the single-block form with the bit
  clear, so their flags are consistent. In the single-block layout the UV pair sits at
  `rec[6]+4/+8` (dominant signature `(1,2,0,0,0,0,0)`).
- **Converter UV layout corrected:** `old_to_new_semantic()` previously wrote
  a 4-byte count lead before the UV block and placed UVs at `+8/+12`, so
  converted files did not match real GTR2. It now writes a lead-free `vc*32`
  block with UVs at `+4/+8`, and the gtr2 schema's `uv_sub_off` is 0 in both
  `gmt_semantic.py` and `validate_conversion.py`. Converted blocks now have
  exactly the dominant real signature; source/converted UV equality is
  restored in offline validation.

## 3. EXE / embedded-resource code

- `gsc_exe_tool.py` reads the `AXS.GS.0` container in GSC-family EXEs: `.index`
  path→GUID lookup + `.keyMan` GUID→key mapping, SHA-1 + Blowfish-CBC (big-endian,
  derived IV, unaligned-tail fix), `lzma86head` and LZ4 in pure Python. Verified
  vs QuickBMS: Marcas 34/35 files byte-identical. SCE type-1 resources use
  `key_list()[i+11]` fallback (204/204 valid headers, 207/218 extracted).
  **AMS solved 2026-12-15:** `.index` maps 625 encrypted resources to GUIDs in
  `.keyMan`; using path-based keys and LZMA decompression decodes all 365 AMS
  vehicle-config resources (the earlier 626/627 decrypted-comparison claim was
  pre-decompression/unsupported-key-schedule evidence and is superseded).
- `GameStockCar/GSC.exe` embeds five plain GMT images (file offsets
  `0x3a3980`…`0x3a5cb0`) with valid geometry — evidence that `a8` is a genuine
  GSC magic.
- **Static-analysis blockers:** `Marcas.exe`, SCE `GSC.exe`, `AMS.exe` are packer
  stubs; `GameStockCar/GSC.exe` is YMY-packed with loader strings but no code
  xrefs. No static derivation of the ISI skip is possible without unpacking.
- `GTR2Dedicated.exe` also carries the GTTF string and the same pointer-table
  structure (validator `0x526dc0`, fixup `0x52a300`) but no 63-byte frame read
  site either — no serializer recovered from that build.
- `GTR2.exe` (unpacked PE32) code map: GTTF validator `0x527000`, reader
  `0x52be30`, writer `0x52a540`, GMT loader `0x5d68d0`, mesh/shader fixup
  `0x5e9ab0`, shader helpers `0x5e54e0`/`0x5e55e0`, material-library lookup
  `0x5e85c0`. No 63-byte file serializer was found; those 63-byte objects are
  runtime replay state.
- All 29 shipped GTL/GTR2 EXEs/DLLs contain **no** `PHS`/`PHYSICS` strings.
- Debug-artifact sweep: no `.pdb`/linker `.map`/COFF symbol tables in any game
  install. `GTR2.exe` embeds an RSDS reference
  (`D:\work\gtr2\workspace\Projects\copperhead\…\GTR2.pdb`, GUID
  `a2746770…`, age 16), but the PDB itself is absent. Exports are only five
  UI/Game entrypoints and RTTI names are UI classes — no format semantics.

## 4. GTTF / IRSR (time trial / replay payloads)

- Container: gzip with `//[[gMb…]]` wrapper; magic `GTTF`/`IRSR`, f32 version,
  u32-length TRK and AIW filenames. `simbin_events_tool.py` is the reader.
  `gzip_simbin_tool.compress_simbin()` writes byte-identical containers by
  patching the XFL/OS header bytes to `00 0b` (verified on 29 GTT + 9 VCR
  files), so a payload-level ghost writer is feasible. GTL replays use the
  same container at version **1.01** (vs GTR2's 1.05): its summary is
  `-1e32` followed by zero-prefixed u24 frame/sub-record counts and an f32
  duration. All four GTL `.Vcr` files parse to exact EOF and rewrap
  byte-identically; all 13 local replays across both games are decoded.
  `simbin_events_tool.set_session_seconds()` already edits that field in place
  (at most four bytes change) and the result rewraps byte-identically apart
  from the edited value.
- Header fields after filenames: `u8, u8, f32, u8, u32`; the f32 is one of
  **36000/43200/46800** (10/12/13 h in seconds — strong inference) across 42
  files. Exposed as `EventFile.session_seconds` etc.
- Header flags distinguish the two containers: all 29 GTTF ghosts have
  `(a,b,c,u) = (0,0,1,0)`, while the nine IRSR replays use several combinations
  (e.g. `b=6` in two "HOT LAP" files, `c=8` in Magny-Cours). Exact flag
  semantics remain unclaimed.
- **Camera coordinates are inverted** relative to AIW waypoints: across 30
  GTR2 tracks with matched `.cam`/`.AIW` pairs, track-mean camera x has the
  opposite sign to track-mean waypoint x in 90% of tracks (vs 53.5% shuffled;
  Pearson r −0.84); y and z show the same tendency (r −0.99 / −0.75). This
  confirms the guitarmaen CAM/AIW note empirically. At point level, negating
  each camera's `ActivationLocation` moves it 4.4× closer to the track's AIW
  waypoints (median 25.2 vs 110.2 world units; 80% of 422 cameras), so the
  inversion applies to individual coordinates, not just track means. The same
  convention holds in rF1 (594/684 cameras, median 15.3 vs 304.6) and GTL
  (246/274, 10.1 vs 113.9), so it is a gMotor-wide storage convention, **not**
  a GTR2-specific conversion step; the rF1→GTR2 pipeline leaves CAM files
  Semantic validation of converted rF1 AIWs shows **zero conversion-introduced
  waypoint problems** across 39 files; the single issue (`Lienz_24H` waypoint
  1437, `wp_perp` norm 0.9461) is present in the source. Full-tier test:
  `test_converted_rf1_aiws_are_semantically_valid`. Separately, the
  `//[[gMa1.` header itself is
  generation-specific: 34/34 sampled rF1 and 25/25 GTL CAMs carry it, while
  34/34 sampled GTR2 and 40/40 Race07 CAMs start directly at `StaticCam=`.
  GTR2 AIWs, unlike CAMs, still carry the header (31/31), so header stripping
  must not be generalised from AIW to CAM without runtime evidence; our tree
  converters preserve the source bytes. Full-tier test:
  `test_cam_header_convention_by_game_generation`.
- All nine shipped `.Vcr` replay files parse with the same reader: gzip +
  gMb wrapper + `IRSR` v1.05, with driver/car/team names and session values
  from the same 36000/43200/46800 set. The GTTF-specific frame-grid detector
  does **not** find their frames (no `01 00 00 34 00 20 00` marker), so their
  frame layout remains a separate, undecoded format. The payload does have a
  an **86-byte period confined to the header region** (first ~0x2000 bytes;
  byte-match 0.78 at lag 86 vs chance, harmonics at 172/258/344). The bulk
  frame data has no 86-byte structure (0.04–0.06 match), so this is a header
  table rather than the frame grid. Static analysis located the ghost writer
  at `GTR2.exe` RVA `0x52a540` (GTTF/IRSR magic branch, 105 sixteen-byte object
  slots at `0x52a6ca`, per-object linked-list serialization) — evidence for
  variable-length object records. Earlier 4-byte-aligned stride scans also
  missed 86 because it is not a multiple of 4. Frame semantics remain
  unknown. The EXE-derived object layout yields a working parser
  (`simbin_events_tool.parse_object_records()`): across all nine GTR2 replays
  it finds chains of 2–6 records whose names are the participants (driver
  entries plus `Safety Marshal`); shuffled payloads yield ~1 chance record.
  Fixed blocks hold `.CAR`/skin names; the trailing f32 pair is an activity
  window `[start, end]` with `-1e32` (`0xF49DC5AE`) meaning unbounded.
  Bulk data shows a separate **20-byte lag excess** over neighbouring

- **Replay frame stream decoded:** `parse_vcr_frames()` consumes the payload
  exactly in **all 9** GTR2 replays: `count_a` frames (declared), each u32
  absolute time + u16 sub-record count, each sub-record u32 header + packed
  size; total sub-record count equals `count_b`, and `last − first` frame time
  equals the summary duration. The first frame time equals the participant
  window start. Bulk data also shows a 20-byte lag excess in 7/9 replays.
  Variants: `Anderstorp.Vcr` has a second continuous 82-frame segment (203
  total, exact EOF), and `Dubai International.Vcr` uses Latin-1 accented
  participant names. `shift_replay_times()` shifts all frame times and
  participant windows consistently while leaving spans and sub-records
  untouched. `simbin_events_tool.py FILE --shift S --out OUT` exposes this as
  a CLI. Driving-school `.dsi` files use the same IRSR/replay frame
  stream: their instructor ghost line equals the decoded driver-state
  positions exactly, one point per frame. All 142 shipped `.dsi` files parse
  to exact EOF (68,916 frames total). Sub-record low-byte tags follow participants: `0..N-2`
  are driver state records, `0x68` accompanies the `Safety Marshal`, and
  `0xff` marks event records whose bodies can contain texture names such as
  `DYTEX000`/`SRTEX000`/`SSTEX000`. A 53-byte driver-state body decodes via
  `vcr_driver_state()`: four u16s at +8 and six f32s starting at byte **29**;
  the first three are smooth world positions (median frame-to-frame step <5 m
  vs ~100× larger for shuffled samples), the fifth (byte 45, `angle_like`) is
  angle-like and correlates with position-derived heading (|r| >0.4 vs a
  shuffled baseline). The fourth float (`small_a`, byte 41) tracks **vertical
  motion**: r=0.13–0.96 (mean 0.641) against position y-delta in 8/8 replays
  (slightly better than per-second vertical velocity); the elevation-to-value
  slope varies ~91x across replays, so the channel has no universal scale
  (seeded permutation p<0.001); the sixth (`small_b`) remains unexplained:
  across the eight long replays its correlations with elevation delta, speed,
  heading rate, lateral acceleration and longitudinal acceleration change
  sign between files and average |r| < 0.25; lags in [-10, +10] likewise give
  no consistent peak (full-tier test
  `test_driver_small_b_unexplained_by_kinematics`).  A separate characterization: `small_b` is a **slow state channel**, with
  lag-1 autocorrelation 0.81–0.999 across five 680–7,446-frame replays versus
  |r| < 0.04 for seeded shuffles. It has no monotonic time trend (r −0.02..−0.22),
  which explains why instantaneous kinematic correlations failed. Full-tier
  test: `test_driver_small_b_is_slow_state_channel`. A second controlled signal: after removing a 50-frame moving-average trend
  from both channels, `small_b` correlates positively with the 20-frame-smoothed
  steering channel (`short_pair_difference`) in **7 of 8** replays (r +0.06..+0.47,
  one -0.08); mean r 0.23 vs 0.00 for seeded shuffles. This is an association
  with the *smoothed* steering-like channel, not a unit mapping or decoder.
  Full-tier test: `test_driver_small_b_tracks_smoothed_steering`.
  Full-tier test: `test_driver_small_a_tracks_elevation_change`. Calibration
  against AIW-derived road gradient is track-dependent (Brno HOT LAP r=0.98,
  Imola r=0.00), so no universal scale conversion is claimed; guarded by
  `test_driver_small_a_aiw_slope_calibration_is_track_dependent`. The four u16s form
  wheel-like pairs: the rear-left/rear-right gap is <1% of the value scale in
  Monza.Vcr, versus a much larger gap after shuffling. Wrapped frame-to-frame
  **Verified signal:** the *difference* `shorts[0] - shorts[1]` correlates
  with position-derived heading rate (next minus current angle) in **8/8**
  replays with >=300 driver states (r = -0.087 to -0.365, mean -0.171; seeded
  corpus permutation p = 0.004), far more consistent than any individual slot
  or speed relationship. Lateral acceleration (speed x heading rate) is only
  a weaker companion (7/8 negative, mean -0.108, p=0.028), so heading rate is
  the primary association. A fixed bicycle-model calibration (wheelbase 2.5 m)
  gives median raw/radian ratios spanning 10^3..10^5 with inconsistent signs,
  so no universal scale conversion is claimed. A further negative: neither the
  **sum** nor the **mean** of the four u16s tracks position-derived speed
  (correlations -0.21..+0.17, positive in only 2/8 replays), so the wheel-like
  values do not encode a shared speed magnitude. Full-tier guard:
  `test_driver_u16_sum_not_speed`. Per-car calibration is also
  unavailable: replay `car` labels are 5-digit menu IDs absent from all shipped
  `.hdc` configs (0 matches). Full-tier guard:
  `test_replay_car_labels_do_not_resolve_to_hdc`. Cross-correlation over lags
  -5..+5 frames has no sharp peak (best lag -1, mean r -0.180 versus -0.171 at
  lag 0), so no timing offset is implied. This is a steering-like channel, but
  no unit mapping is claimed. Full-tier test:
  `test_driver_short_pair_difference_tracks_heading_rate`.
  Raw deltas appeared to correlate with derived speed in 4 of 28 replay/slot pairs
  (|r| > 0.15), but the signs were inconsistent and linear detrending collapsed
  all four to |r| <= 0.109 — a shared slow trend, not a wheel-speed decoder.
  A search over wrap moduli 1024..65536 also found no consistent speed channel
  (best per-replay |r| never exceeds 0.5 in any modulus; full-tier test
  `test_driver_u16_wrap_moduli_not_wheel_speed`). Cumulating four wrapped u16
  totals gives r = 0.90–1.00 with cumulative distance, but that is a shared
  monotonic-trend artifact: the per-frame four-wheel sum has mean |r| < 0.1
  against step distance, at permutation chance. Full-tier test:
  `test_driver_u16_deltas_not_wheel_speed`.
- Every ghost ends with a **20-byte tail** (5 f32s). Its first two floats are
  a per-track fixed point (median distance 0.6 between ghosts of the same
  track vs 178 for random pairs) near that track's final frame position —
  consistent with a start/finish-line coordinate. The remaining three mirror
  the final frame's state: float 3 ≈ final heading (median error 0.0004 rad),
  float 4 ≈ final frame +16 (~0.0003), and float 2 tracks final `slot48_low`
  (|r| 0.993 vs 0.24 shuffled). Full-tier test included.
- **24-byte pre-frame records** immediately precede the frame grid: six f32
  fields `(y, z, heading, f3, f4, x)`. They form the reference racing line.
  `find_preframe_records()` / `reconstruct_frame_x()` expose x; frames get
  `x`, `world_position`, `path_f3`, `path_f4`.
- Frame stride 63 bytes; `read_frames()` also exposes `engine_speed` (+32),
  `slot48_low/high` (packed i16 channels at +48), and CLI `--frames` prints all
  recovered fields.
- Verified mappings / invariants (all permutation-controlled, see tests):
  - frame `+0` = path y, `+4` = path z (r≈1.0);
  - frame `+12` = path heading = `atan2(dx,dz)` (coherence 0.992 vs 0.024);
  - frame `+20` is absolute session time with an arbitrary start offset; its
    **span** (last − first) reproduces the lap time encoded in every ghost
    filename to a median 0.0023 s (max 0.034 s, 29/29 within 0.05 s; 23.59 s
    for shuffled pairings). x is longitudinal progress;
  - path-heading field follows its own x/z tangent (0.973 vs 0.086);
  - frame/path-record count ratio median 2.44, range 1.93–3.49;
  - `+32/speed` clusters near `.grb`-derived gear bands (p≈0.01); `+32/1024`
    is RPM-shaped (1177–5807 across 44,631 frames, 100% in 800–9000, lag-1
    0.992 vs ~0 shuffled), matching the live shared-memory RPM units;
  - `+16` (and ~99.9% of `+8`) lies in [-1,1], consistent with the normalized
    control ranges of the live shared-memory telemetry;
  - `path_f4` decreases with gear index (r −0.200 vs −0.005) — throttle-like;
  - `path_f3` rises mildly with racing-line curvature (median |r| 0.060 vs
    0.019 permuted) and with AIW-derived waypoint curvature (0.142 vs 0.068;
    14/27 files >2× baseline), consistent with a brake-like channel. Its
    associations with raw AIW attributes are all chance-level (|r| ≤ 0.046);
  - `path_f3`/`path_f4` are complementary normalized channels **at the frame
    level**: median correlation **−0.59** (vs −0.001 permuted), median
    `f3+f4 = 1.0`, and `f3 == 0` in 77% of frames — consistent with
    brake/throttle shares but not proven as pedals. At the *source path-record*
    level the relation is much weaker (median sum 0.85, r −0.136 vs 0.009
    permuted), so the frame values are not a verbatim record copy;
  - `path_f4` also tracks curvature (median |r| 0.072 vs 0.020, positive in
    23/29 ghosts) and AIW `galpha` (median |r| 0.276 vs 0.085 shuffled across
    27 ghosts) — associations, not simple pedal semantics;
  - `+48` low i16 tracks steering/path f3; high i16 tracks engine +32;
  - `+36` is an exact quantized float lattice (`±34·4^k`) whose exponent
    **tracks path f4** (median r 0.274 vs 0.016 permuted, positive in all 29
    ghosts) — a magnitude/demand relationship, not yet a decoded unit;
  - bytes `+24..+30` are a fixed marker `01 00 00 34 00 20 00` in all 44,631
    sampled frames; only byte `+31` varies. It tracks engine speed (median
    |r| 0.263 vs 0.021 permuted; 0.198 after removing ±2% clamps, 22/29 files
    above 3× baseline) and path y (0.164) — not merely a random exponent;
  - frame `+16` has a weak, non-clamp-driven engine coupling (|r| 0.152).
- **Corrected artefacts — never repeat these interpretations:**
  - `+8` ↔ `+16` correlation (0.675) collapses to 0.146 when `+16`'s ±1.0
    clamps are removed; it was a saturation artefact.
  - `+36` is not curvature, AIW galpha/width/index, or steering.
  - `+48` raw u32 is misleading; decode as two signed 16-bit halves.
  - `+40/+52/+56/+60` are at chance against kinematics.

### `.hat` header (gMb-wrapped track data) — verified 2026-12-01

The `.hat` body after `generated\x00` begins with a **16-byte header whose
bytes 4:16 are a per-track constant**. Across all 34 GTR2 `.hat` files:
- grouping by track name (15 groups), `body[4:16]` is identical in **24 of 28**
  within-track pairs; a seeded label permutation (1000 shuffles, seed 2026)
  gives mean 1.2 and max 6 matches — `p < 0.001`;
- the 4 mismatches are genuinely different physical layouts (Monza GP vs Jn,
  Hockenheim GP vs national/short), not contradictions;
- `body[0:4]` varies per file even within a track (10/28 matches), so the
  stable identifier is specifically the trailing 12 bytes.

Under `isi_crypt.crypt_info()` this block reads as a 16-byte signature/key
pair, but the derived signature is not in `GAMES` and no cipher is claimed.
The high 32 bits of the "key" (`body[12:16]`) and the f32 at `+8` are both
track-stable; earlier attempts to interpret them as CRC32/adler32/MD5 of the
track name failed.

The body after byte 4 is **deterministic per physical layout**, not salted
ciphertext: grouping all 34 GTR2 files by `body[4:]` yields 28 exact classes,
five of them multi-member (3 Donington, 2 ANDERSTORP, 2 Brno, 2 Magny,
2 Monza — 11 files). Within each class the entire remaining body (1.4–4.7 MB)
is byte-identical, e.g. `3Brno`/`4Brno` agree over 3,782,765 bytes and
`3Monza`/`4Monza` over 2,649,256 bytes. The earlier "high entropy" result
measured byte diversity, not per-file randomness. `body[16:36]` is a distinct
20-byte layout signature (17 values): it groups Dubai ×4, Donington ×3,
Magny ×3 (incl `NTMagny`), Oschersleben ×3, Valencia ×3 and pairs of
ANDERSTORP/Barcelona/Brno/Monza/Spa/NT+SH Hockenheim; its within-track
match rate is the same 24/28 (permutation mean 1.24, max 6).
Semantics of the blob remain undecoded; gMb keys and inner zlib streams are
still ruled out. Full-tier tests: `test_hat_header_bytes_4_to_16_are_track_stable`,
`test_hat_body_is_deterministic_per_layout`.
- **Negative — not a track-asset hash:** neither `body[4:8]` nor `body[12:16]`
  matches CRC32/adler32/MD5(lo/hi) of any of 1,669 candidate strings derived
  from the track name, `.hat` filename or actual asset filenames, nor of the
  contents of 408 files in that track's `Locations` folder. Raw u32 bytes in
  media files looked significant (9/15 tracks) but a distribution-preserving
  control (matching the zero-byte mask) gave 24.9/15 — the hits are coincidences
  in `.tga`/`.bik`/`.jpg` data. Full-tier test:
  `test_hat_track_id_not_a_track_asset_hash`.
- **Cross-game (GTL vs GTR2):** the 32-byte `body[4:36]` layout signature is
  identical for the same physical layout in both games — GTL `NANDERSTORP` and
  GTR2 `3ANDERSTORP`/`SANDERSTORP` all agree; GTL `MBNuerburgring` matches no
  GTR2 file. Seeded name-to-signature permutation: 2 observed co-occurrences
  vs mean 0.127 (1000 shuffles, seed 2026), `p = 0.003`. The bodies still
  diverge quickly (byte agreement from offset 36 falls from 27% in the first
  10 KB to ~1% later), so **no cross-game .hat body conversion rule** is
  claimed. Full-tier test: `test_hat_signature_is_cross_game_stable`.
- The same `body[4:36]` signature also exists in Race07's bare `Ver 0.08`
  variant: Race07 Anderstorp matches GTR2 Anderstorp, 41 Vanilla files form
  18 distinct signatures, and Race07Complete's 93 files form 43. Bodies are
  mostly deterministic per signature too (61/123 same-signature pairs fully
  byte-identical after byte 4). Full-tier test:
  `test_hat_signature_across_three_games`.
- **Decoded:** the 32-byte `body[4:36]` "signature" is four little-endian f64
  **spatial-grid parameters** ``(origin_x, inv_cell_x, origin_z, inv_cell_z)``,
  exposed as `media_tool.hat_grid_params()`. GTR2.exe's height-tree query at
  RVA `0x45de40` computes `ix = int((x-origin_x)*inv_cell_x)`,
  `iz = int((z-origin_z)*inv_cell_z)` and `bucket = ((ix<<5)+iz) & 0x3ff`
  (a 32x32 = 1024-bucket hash) before evaluating a quadratic height surface.
  For GTR2/GTL/Race07 all table records map into `ix,iz ∈ 0..31`; rF1/SCE
  layouts use 64x64 grids with correspondingly larger inverse cell sizes.
  Verified on all 178 local HAT files; 97.9% of sampled records fall inside
  the nominal grid extent (the rest are boundary samples). Grid extent is
  **not** a track-pairing discriminator: AIW waypoints fall inside a matching
  HAT's extent 11/11 times but also inside a mismatched one ~10.9/11 times, so
  no `validate_hat_track_pair()` rule is promoted. Full-tier test:
  `test_hat_signature_decodes_to_spatial_grid_params`.
- The body begins at offset 48 with a **fixed-stride 16-byte record table**:
  each record is `[f32 x, u32 unknown, f32 height, f32 z]` (B is a local
  elevation value — see below), with B roughly constant
  per layout (|B| 0.75–2.9) and A/C varying. Record counts span 7–61,412 and
  are identical across byte-identical bodies (5 multi-member classes, 11
  files); shuffling counts among files breaks that agreement (observed 5 vs
  permutation mean 0.125 / max 3, seed 2026). An 8-byte zero pair follows the
  table before a second stream. Field semantics remain undecoded. Full-tier
  test: `test_hat_body_starts_with_16_byte_record_table`.  **Cross-game height correspondence:** although same-layout tables are not
  reusable by index (B is random, x/z unaligned and <1% of records match), the
  sample *positions* do match: keying GTR2 3Brno and Race07 2007_Brno records
  by `(round(x,2), round(z,2))` matches 37,930/41,530 (91.3%) and their height
  fields agree to mean |diff| 0.00026 — 9,417x better than a seeded
  height-shuffled control (2.41). So `height` is a world-space terrain sample
  shared across games, and a generated/converted HAT can be checked against a
  same-layout reference by position rather than by record order. Full-tier
  test: `test_hat_heights_match_by_position_cross_game`.  **Transfer coverage:** 1/2 GTL and 5/18 Race07Vanilla layout signatures
  have a same-layout GTR2 HAT reference, so `hat_transfer_heights()` applies
  to a limited but real set of shared tracks (Anderstorp, Brno, Monza,
  Oschersleben, Valencia). Full-tier scope test:
  `test_hat_transfer_reference_coverage`.
  **Producer evidence:** `GTR2.exe` contains `..\Source\htree.cpp`, `Mb@`,
  `Ver 0.08 This file is automatically generated`, `.hat` and `HAT\` at
  adjacent RVAs around 0x670118, with the path builder at RVA 0x45e6d0
  (appends `HAT\`, track stem, `.hat`) and a spatial query using `QWORD`
  (double) transforms and a 3-element loop at RVA ~0x45b700 in `htree.cpp`.
  The name "height tree" and the query code support a spatial/terrain-index
  interpretation, but no full decoder is claimed. The dedicated server EXE
  retains the producer diagnostics ``Gaussian elimination for HAT poly failed
  once/twice`` and ``Build HAT database everytime tracks are loaded (for
  development purposes)``; its HAT writer at RVA ~0x45e430 emits the 46-byte
  version string, the u32 at object +0x1028, the four grid doubles, then the
  header counts (first from an external structure, second from function
  0x45b1d0), allocating 0x60- and 0x10-byte element arrays; the record count
  is computed by `0x459480`. The record loop (0x45e680) writes each 16-byte
  record from an array of pointers as `[4 bytes at ptr+0][8 bytes at ptr+0x18]
  [4 bytes at ptr+0x10]` — so the opaque u32 and the height float are adjacent
  fields of the runtime object, and records follow runtime list order rather
  than spatial order (consistent with the weak record-index/waypoint-index
  correlation). After the record table, `0x459610` builds 32-byte structures
  (96 = 3 x 32 bytes allocated per polygon) and `0x45c3d0` writes 8-byte
  prefixes of those structures plus variable linked-list metadata (chains of
  up to three nodes), so the trailing stream is variable-length — consistent
  with the lack of a fixed stride. The apparent 32-byte alignment of tail u32s
  (16.3% vs 3.2% for random bytes) disappears under a byte-shuffled control
  (16.6%), so it is a zero-byte-histogram artifact, not pointer evidence.
  An independent reader in `GTL.exe` (source path
  `C:\DEV\SRC\Cobra\App\Source\htree.cpp`) reads the same 46-byte version
  string, u32 and four grid doubles at RVA ~0x452a10, then allocates 92 bytes
  (`0x5c`) per on-disk record — cross-validating the header roles in a second
  executable. Its record loop copies each 16-byte record as 4 + 8 + 4 bytes at
  stride 16 into runtime structures without interpreting the opaque u32, so
  neither executable contains a decoder for that field. The trailing stream
  is parsed by `0x451080`, which reads two u32 fields and a signed type tag
  restricted to -3..2, then recursively walks 92-byte nodes through
  `0x4503c0` — a tree, not a flat float array, which explains the variable
  length and the failure of all fixed-stride hypotheses. Each node reads a
  **34-byte (0x22) on-disk record** containing a 21-bit field (`&0x1fffff`),
  a 10-bit field (`&0x3ff`, shifted 11) packed with an 11-bit field (`>>21`),
  and three u32 references into the 16-byte record table (`index << 4`) —
  matching the independently observed 34-byte tail periodicity. The frame's
  field offsets are now pinned by exact code evidence in GTL.exe (`.text` RVA
  to file offset = RVA - 0x400000): `0x4503c0` reads exactly `0x22` bytes;
  the 21-bit field sits at node offset 24 and the packed pair at 28 (low 10
  bits `<<11`, high 11 bits from `>>21`); a u16 sits at offset 32; six u32s at
  offsets 0..23 feed three child nodes' `+0x10/+0x14` fields; three indices
  select 16-byte records via `[esi+0x78] + idx*16`. The caller at `0x451111`
  loops over nodes at a **92-byte runtime stride** (`add ebx,0x5c`), with a
  signed control byte at `0x4510e9` dispatching: -1/-2 select one/two nodes,
  non-negative tags take the 16-byte-record branch at `0x451183`. Full-tier
  test: `test_hat_34byte_node_field_framing_code_evidence`. A decisive control test now confirms the framing: scanning Brno's tail for
  the code-derived `[u32, u32, i8 control]` header followed by the indicated
  number of indexed 34-byte nodes finds **1,217** candidates in the first
  100 KB, versus **1** in a seeded byte-shuffled control (1,217×). Control
  bytes observed are -2/-1/0/1/2 (the exact values the reader compares).
  This is strong evidence that the node stream is a sequence of such headers
  with interleaved 34-byte nodes, explaining why flat fixed-stride searches
  failed. Full-tier test: `test_hat_tail_has_code_derived_control_framing`.  A related invariant strengthens validation: the trailing stream is always at
  least `b40 * 34` bytes (ratio 1.029..1.278 over 197 local HATs), i.e. one
  34-byte node per bisection node plus overhead. `validate_hat()` now rejects a
  HAT whose tail is shorter, so a header-and-table-only file cannot pass. A direct on-disk
  search for the node frame was run with the **correct bound** (indices are
  compared against the b40 16-byte-table count, not b44): windows whose three
  index fields are valid are strongly enriched in the tail (3.1% of offsets in
  3Brno, 2.9% in 3Monza, versus 0.1% for a distribution-preserving byte shuffle
  and 0.05–0.07% inside the record table), but their offsets are **uniform
  across all 34 phases** (max/mean rate 1.05) and the longest run at stride 34
  is 5. So the tail does contain node-like index fields, but not as a contiguous
  34-byte-aligned array — consistent with an interleaved typed tree and with
  the framing transform remaining undecoded. Full-tier test:
  `test_hat_tail_node_index_windows_have_no_34byte_phase`. On real
  files, however, the raw tail bytes do not form such a node array: no 34-byte
  phase yields u32 words that are valid record indices, and no embedded zlib
  framing was found, so an additional stream framing layer remains unresolved.
  Full-tier guard in `test_hat_trailing_stream_is_not_plain_float_records`. Full-tier tests: `test_hat_producer_strings_in_dedicated_exe`,
  In GTL.exe the stream's read method is a plain `fread` with no transform;
  the 34-byte node parser receives a separate heap buffer. The reader allocates
  **b44 x 92-byte** runtime nodes and **b40 x 16-byte** stream records
  (`shl eax,4; add eax,4`), though the tail length does not decompose exactly
  into those strides. Full-tier tests:
  `test_hat_trailing_stream_is_not_plain_float_records`,
  `test_hat_producer_strings_in_dedicated_exe`. Although 18 signatures are shared
  across games, the matching bodies are **not reusable**: GTR2 Brno has 40,189
  records vs Race07's 41,530 (3/40,189 records identical at the same index),
  and GTR2 Anderstorp 27,357 vs GTL's 27,185 (24/27,185). Full-tier test:
  `test_hat_record_tables_not_cross_game_reusable`.
  The body header declares **three u32 counts at offsets 36/40/44**
  (`media_tool.hat_declared_counts()`); the third is the authoritative record
  count, verified on **178/178** `.hat` files in 9 corpora (all three header
  variants). A further u32 immediately after the version string (`body[0]`)
  is per-layout stable (identical across Brno variants) but matches no tested
  CRC32/adler32/MD5 of the signature or layout name, and is not a meaningful
  float — it remains opaque. The first count is the input polygon count `n`; the second is exactly
  `T(n)` from GTR2.exe's recursive bisection function `0x45b1d0`
  (`T(0)=0, T(1)=T(2)=1, T(n)=1+T(n//2)+T(n-n//2)` for `n>=3`), exposed as
  `media_tool.hat_bisection_count()` and verified on **178/178** files — no
  clamping is involved (values like 32767/65535 are genuine `T(n)` plateaus).
  The record count is computed by the quadtree node counter `0x459480`.
  The polygon count is not a waypoint-count proxy (r=0.35, p=0.098), but it
  does scale with the grid's covered area across 34 GTR2 layouts (r=0.553,
  seeded permutation p=0.001), consistent with area-driven tessellation.
  Full-tier test: `test_hat_polygon_count_tracks_grid_area`. `hat_record_count()` now uses the declared
  count: the old bounded scan stopped at valid records with `B = 0.0` and
  `U = 0`, undercounting 6/34 files (e.g. Enna 7,558 vs 15,417). Full-tier
  test: `test_hat_record_count_uses_declared_header_count`.
  The f32 triples are **not** AIW waypoint or CAM camera positions: Brno has
  40,189 records vs 1,304 waypoints, and zero records fall within 0.5 units of
  any AIW waypoint or CAM point (same for a shuffled control). Full-tier test:
  `test_hat_records_are_not_aiw_or_cam_positions`.
- The `(A, C)` pair is nevertheless **track-space coordinates**: median
  distance from a sampled record point to the nearest AIW waypoint *segment*
  is 18.2 m (Brno) and 6.2 m (Monza), versus 84.7 m / 96.5 m under a
  distribution-preserving shuffle of the C column (ratio 0.21 / 0.06). They
  are track-surface/boundary samples, not exact waypoints. Full-tier test:
  `test_hat_records_lie_near_track_polyline`.
  The remaining u32 is opaque: correlation with record ordinal is <0.012 in
  Brno/Monza/Dubai, and repeated `(x, z)` points carry different u32 values
  (0/93 duplicate pairs in Brno agree). Full-tier test:
  `test_hat_record_u32_is_not_a_counter_or_position_hash`. Reinterpreting it
  as a float in LE/BE, byte-swapped or sign-flipped form gives plausibility
  rates within 0.03 of random bytes. Information-theoretic check on 20,095
  Brno records: MI(u32, grid bucket) = 7.765 bits vs 7.740 for a shuffled
  control (spatially independent), while MI(height B, bucket) = 4.86 bits —
  a clean separation between an external identifier and a spatial field. Its
  top byte uses all 256 values with only float-exponent-style peaks, so it is
  not a small enum either.
  Full-tier test: `test_hat_record_u32_is_spatially_independent`.
  Its value divided by 2^32 lies in [0,1]
  and its most frequent values match simple fractions (0.2/0.8 at Brno,
  0.75/0.25/0.5/0.125 at Monza), but there is no universal fixed-point step
  (<=5.4% land on 1/1024) and no correlation with normalized arc length or
  elevation; no decoder is claimed. Full-tier tests:
  `test_hat_record_u32_not_a_track_parameter`.
  B is also not AIW `wp_width` or groove width (r=0.11 / 0.24 across 14
  layouts, both below seeded permutation maxima). Full-tier test:
  `test_hat_field_b_not_a_track_width`.
- After the table's 8-byte zero terminator, the trailing stream is also
  non-random but harder to parse: byte-lag 8 agreement is 7.5–10.7% versus
  1.3–1.7% for a seeded shuffle, uniformly across 64 KB blocks, and the most
  frequent matching bytes are float exponent values (0x40/0xC0/0x3C…0x39).
  However no 8-byte phase yields a convincing run of plausible f32 pairs
  (~48% at every phase, same as random), so the stream is not plain packed
  floats. Full-tier test: `test_hat_trailing_stream_has_eight_byte_periodicity`.
  Stronger periodicity exists at **34- and 77-byte strides**: byte agreement
  11.2–16.3% (34) and 11.6–16.1% (77) across Brno/Monza/Enna/Dubai/Anderstorp
  versus ~1.4% for a seeded byte shuffle, with agreement spread fairly evenly
  across all phases of the period (not a single constant field). 43 and 87
  bytes are weaker companions (77 = 34 + 43). No fixed record layout has been
  derived from this yet: the per-phase consensus bytes are 0xC0/0x32 (float
  exponent bytes) and no exact 34- or 77-byte record template occurs, so the
  periodicity reflects repeated exponent values rather than a fixed record.
  Full-tier tests: `test_hat_trailing_stream_has_34_and_77_byte_periodicity`.
  The ~49% of 8-byte windows that decode as two plausible IEEE floats is fully
  explained by the tail's byte histogram (byte-shuffled control 48.5%), so no
  float-record layout is present.
- The table field B has only a **weak track-scale trend**, not a decoder:
  using all 32 GTR2 layout files (including duplicate byte-identical bodies)
  gives r=0.66 against AIW waypoint count, but deduplicating to 14 independent
  layouts gives r=0.495 (seeded permutation p~0.07), and 43 independent
  Race07 layouts give r=0.326 (p~0.04). Duplicates must be collapsed before
  significance testing. B's sign does not encode track direction (18/32
  agreement with AIW signed area, chance 0.56). Full-tier test:
  `test_hat_record_b_weak_track_scale_association`.
  **B is a local elevation value, however:** at a record's own `(x, z)` it
  correlates strongly with the nearest AIW waypoint's y — r = 0.65–0.93 on
  Brno/Monza/Magny/Dubai/Estoril/Imol, versus |r| < 0.1 after shuffling y
  among records. A circular-shift control (preserving spatial autocorrelation)
  has mean r ≈ 0. On flat Dubai the relationship is almost exactly affine
  (robust slope 0.0156, intercept 2.499, MAD 0.0003); on hilly layouts
  outliers arise where an adjacent road section lies directly above/below the
  sample. The scale is track-specific (slopes vary by >10x across layouts,
  with no z-score/min-max law), so no unit mapping is claimed. Full-tier test:
  `test_hat_field_b_tracks_local_elevation`.

## 5. HAT placement in converted trees

- **HAT node stream fully decoded**: from GTL.exe `0x451080`, each group is
  `u32,u32,i8 control`; control -1/-2 reads 1/2 34-byte leaf records, while
  control 0/1/2 consumes one extra byte and recursively parses two children.
  `media_tool.parse_hat_node_stream()` walks **129/129** local HATs exactly to
  EOF; leaf count equals the declared polygon count and group count equals the
  declared bisection-node count on all 129. `serialize_hat_node_stream()`
  round-trips the stream byte-for-byte on 129/129; a shuffled control fails.
  Quick + full-tier tests: `test_hat_node_stream_parses_to_exact_eof` and
  `test_hat_node_stream_parses_all_corpus_files`. The leaf nodes have verified semantics: each 34-byte leaf's three index
  fields address **spatially adjacent** 16-byte height-sample records, i.e.
  a local triangulation. On six GTR2 HATs (1,500 seeded leaves each) the
  median index-triangle perimeter in true (x,z) is 8.9-12.7 m vs 1364-2091
  m for random triples, and 97.7-98.5% of real triples span <100 m vs
  0-0.1% random (an earlier draft used the height field instead of x and
  reported weaker numbers; corrected).
  `media_tool.hat_leaf_record_indices()` exposes the triples; full-tier
  permutation-controlled test: `test_hat_leaf_indices_address_adjacent_records`. `validate_hat()` uses this check when the stream decodes; full-tier test
  `test_validate_hat_detects_scrambled_leaf_triples`.

- **rF1 per-track `.tdf` → GTR2 `.gdb` track variables**: rF1 ships 12
  per-track `.tdf` files with a `[TRACKVARS]` section; GTR2 ships **0** `.tdf`
  files and reads the same variable names (e.g. `RoadDryGrip`,
  `RoadWetGrip`, `RumbleBumpLen`) from the track's `.gdb`. `text_convert`
  now transfers those overrides with GTR2's canonical spelling, skipping
  rF1-only `RoadMetalGrip`/`RoadDustGrip` (10 keys transferred for Joesville).
  Full-tier test: `test_tdf_track_vars_transfer_to_gdb`.

- **CUBE MTS "material records" are actually triangles** — the 36-byte
  records with marker `128+n`, a 1.0f word and zeros store three u16 vertex
  indices at offsets +24/+26/+28 (e.g. `FENCE18.MTS` has 11 triangles with
  indices 126..153 inside a 154-vertex submesh; `MESH12.MTS` has 9 triangles
  585..611 inside 696 vertices). `mts_format.read_triangles()` decodes them;
  indices are in range for **1,715 files** across F12002/F1C/NascarSimRacing.
  This overturns the earlier "no triangle/index block in this layout"
  conclusion and opens mesh conversion from those generations. The numeric
  triples remain stable across same-name files, so the earlier rig-signature
  observations are not invalidated. Full-tier test:
  `test_material_records_are_triangle_indices`.
  `mts_format.to_gtr2_gmt()` builds one GTR2 mesh per submesh from the decoded
  positions/normals/UVs. **Superseded 2026-12-13/14:** the 2026-12-12 runs
  (F12002 355/12,640, F1C 470/13,769, NASCAR SimRacing 22/26,541) rejected most
  members through an over-strict triangle plausibility gate; the rewritten
  decoder converts every member - full family run 77,338 scanned -> 77,338
  written, 0 failures (400/400 re-sampled 2026-12-14); with prefixed-payload
  detection (2026-12-14) 79,054 scanned -> 79,054 written, 0 failures
  (`${TMPDIR:-/tmp}/opencode/mts_full_v3/`, 200/200 sampled re-parse with UVs).
- **MAS archives can mix plain and ISI-encrypted GMT members** (2026-12-12):
  Lexus IS F Track Time's archives hold 1,614 plain old-layout GMTs and 98 members
  encrypted with the ISI skip=4 scheme (e.g. `pits.mas` PIT_HELMET/STARTBOX/
  TRACKWORKERLEFT/RIGHT, `LISF.mas` LX_DIGITAL). Classification must be per member,
  not per archive: `batch_convert`'s `oldgmt` family tries the plain layout first,
  then the skip=4 decryption, and passes already-GTR2 members through after
  structural verification (Lexus full run: 1,712/1,712 written).
- **ANM carries named bones with TRS keys, but the name offsets drift** (2026-12-13):
  F1 2002 `.anm` members parse to multi-bone files (e.g. 35 bones with `_END`, `MB`,
  `ULDER`, ...) whose keys hold position + quaternion + time. The raw file contains
  the full names (`SHOULDER` at offset 58,641) while the parser reads them 3 bytes
  late (`ULDER`), and the assumed fixed per-bone stride (40-byte header + `declared`
  32-byte keys) does not hold for every bone - consistent with per-bone key counts
  rather than one global count. `anm_format.read_anm()` therefore decodes bone
  transforms but may mis-name/mis-align later bones. Hexdump follow-up: the stored
  names are complete (`LTOE_END`, `RTOE_END`, `RSHOULDER`) and the parser's 12-byte
  window begins 3-4 bytes late; each name is followed by a constant trailer
  (`4b 00 00 14 f4 12 00 db 80 fb 77 18 44 f9 77 ff ff ff ff 24 f4 12 00`).
  Established: the 32-byte key stride is right (evenly spaced times 0.0329, 0.0658,
  ... with unit quaternions on all sampled keys), so the drift is NOT a wrong key
  size - it must come from variable per-bone record sizes (some bones carry extra
  bytes/keys) or a second array per bone (44-byte header + 2x304 32-byte keys +
  36-byte trailer = the observed 19,536 two-bone span). Next step: scan every
  name-like token position in the file and fit the record-size sequence.
- **CUBE MTS vertex buffer decoded** (2026-12-13): geometry table at `CUBE_MTS`+280
  (or +184 pre-4.10) with `(n_sub, p_sub, n_face, p_face)`; submesh records 64 bytes
  `(flags, mat, vc, vo, ic, fo, x)`; vertex stride 48 or 64; positions at record +0;
  stride 64 adds weights (f32x3 at +12) and bone indices (u8x3 at +24, 255 = none);
  bone table at table+24 (136-byte records: u32 -1, 16-float D3D row-vector bind
  matrix, 68-byte name). Faces come from the index buffer (list or D3D strip with
  parity flip) or the face table. This resolves the "positions missing" hypothesis:
  200/200 sampled MTS convert in every corpus.
- **MTS descriptor stream_c structure** (2026-12-13): stream_c spans exactly
  `count_c x 2` bytes and decodes as a **5-float header followed by N 6-float records**
  (e.g. count_c=46 -> 23 floats -> 5 + 3x6). Records share x/z while y varies (a vertical
  chain) and several constants recur (0.799, 0.602, -1.0). The header's second float is a
  small integer per descriptor (1, 2, 0, 2, 4). This is a structured sub-record, not plain
  normals/UVs, and it still carries no bone indices or weights. The record positions also
  lie OUTSIDE the descriptor's stream_a bounding box (e.g. desc1 record x=11.61 vs bbox
  x in [-41.9, 2.0]), so they are not pivots of those vertices - they are in another
  (parent/rig) space. count_c is exactly 10 + 12*N u16 units, confirming the layout.
- **CUBE MTS 4.20 descriptor tables differ from 4.10** (2026-12-13): a 4.20 sample
  (`JNhead.MTS`, `SRhead.MTS`, `MWhead.MTS`) has descriptors like
  `(130, 0, 493, 55276, 1384, 78940, 0, ...)`, `(130, 1, 68, ...)` and a fourth
  descriptor with marker `0x10003`; the trailing field holds large values (e.g.
  184023304, 444) that are not file offsets (the file is 93 KB). A scan for
  weight-like u8 quadruples (two bone indices < 40 whose weights sum to 255) found
  **0** in `WHEELGUN.MTS`. No skinning-weight stream exists in 4.20 either.
- **ANM stores no bone hierarchy** (2026-12-13): each 40-byte bone header carries the
  sequential bone index (0, 1, 2, ...) at +28 plus constant fields
  (`0x12f414, 0x77fb80db, 0x77f94418, 0xffffffff, 0x12f424, declared`) - there is no
  parent index (the file ends exactly at the last bone's keys, so no separate parent
  array either). Hierarchy is only implied by bone names, so composing world-space
  rest transforms is not directly possible.
- **ANM skeletons vs MTS submeshes: no linkage found** (2026-12-13): the F1-era
  ANMs decode (after the layout fix) to 3ds-Max Biped bone names (`BIP01`,
  `BIP01 HEAD`, `BIP01 L CALF`, ..., 127 names across sampled files), while CUBE MTS
  submeshes are named `PEOPLEA`, `WALLA`, `ROAD`, `COLLISIONWALL`, ... - no name
  overlap - and the MTS records carry no per-vertex bone indices or weights. The
  per-rig u16 triples index descriptor vertices (0..442 vs 443 stream_a entries),
  not bones. Nearest-bone matching of submesh centroids against ANM rest
  positions is meaningless too: bone offsets are all < 1 unit (local transforms)
  while mesh centroids span about +/-10 units (median nearest-bone distance 5.3).
  So the ANM skeleton alone does not supply the missing skinning.
- **CUBE MTS payloads are often prefixed; the header is not at offset 0**
  (corrected 2026-12-14, supersedes the 2026-12-12 "nested MAS" reading):
  F1 2001 and F1 2002 `.mts` members usually start with a material/name table
  (u32 count + 8-char names such as `TYRESB`, `ROADA`, floats, texture refs)
  and the `CUBE_MTS_4.01` header sits hundreds or thousands of bytes in.
  Treating that prefix as a MAS type-2 archive produced plausible-looking but
  meaningless "inner entries"; the prefix is MTS metadata, not an archive.
  `parse_cube_scene` already locates the header anywhere and validates the
  submesh table, so detection must use it instead of `startswith(b"CUBE_MTS")`.
  Evidence: F1 2001 6,030/6,032 `.mts` parse and 17/17 track layouts package
  with 3 failed members (`${TMPDIR:-/tmp}/opencode/f12001_tracks_v3/`); F1 2002
  `cdb.mas` 232/232 wheels convert, and 17/17 layouts package with 0 failures
  (`${TMPDIR:-/tmp}/opencode/f12002_tracks_v3/`); `batch_convert --family mts`
  now includes prefixed members. This historical two-member residual was
  superseded by the later versioned-header fix; current F1 2001 scan is
  11,365/11,365. Full-tier test:
  `test_mts_converts_to_gtr2_gmt`, plus the prefixed-member regression in
  `tests/test_track_to_gtr2.py`.

- **Stock track-template image fallback (2026-12-30):** The Anderstorp
  `XCORNERL1S.GMT` template has one RMBL8 material with one active 172-byte
  texture record asking for `RMBLA.TGA`; its selected stock map instead
  contains uniquely readable `RMBLA.DDS` (87,528 bytes, SHA-256
  `4d9a28c97ee9784290809d2a8c1340f9725f168d6487341a31052e137479e52f`).
  The track converter ships that DDS. A guarded exact-field substitution
  aligns the template fallback name with the shipped file only when no
  readable exact TGA is present; shader/geometry bytes stay identical.
  Fresh F1 2001 Austria archive comparison found 159 changed GMT members
  and 294 exact fallback fields, with all non-GMT members unchanged. Only
  22 fields were unresolved active references in TRK-referenced GMTs:
  strict closure rose 944/966→966/966 across 329/329 parsed GMTs. A full
  F1 2001 source inventory (39 MAS/8,322 members) found eight
  `RMBLA.BMP` members and no TGA; the source BMP and stock DDS have distinct
  bytes and no demonstrated visual equivalence. The substitution is target
  lookup compatibility, not source-image fidelity. Evidence:
  `../gtr2-project-archive/conversion-reports/install/f1-cross-title-20261230.couga4xi/`.

- **Material validator uses canonical `specialfx.tec` tokens**: the 29
  `Materials=` tokens in GTR2's own `specialfx.tec` were adopted as the valid
  surface-prefix vocabulary (terrain-related ones only; `BRICK`, `LOGOS`, etc.
  are non-terrain effects). On 40 sampled GTR2 archives, warnings fall from
  433 to 66; on 40 rF1 archives from 470 to 416. Across 100 sampled converted
  RaceGMT outputs, all remain clean. Full-tier tests updated.

- **FXM/LMA→mesh binding resolved from `.ani` files**: 240 `.ani` files
  declare 1,576 named `Motions=` blocks with `Files=` lists of LMA animations
  (separated by `|||`) and 7,489 `Object=` blocks, each binding a `MeshFile`
  (GMT), `ActorFile` (LMA skeleton), `Motions` group, `Pos` and `AutoRotate`.
  `simbin_text_tool.parse_ani()` decodes the chain and `validate_ani()` finds
  zero undeclared motion references across all files. This is the verified
  animation→mesh binding that FXM node TRS keys alone could not provide.
  Full-tier test: `test_ani_binding_corpus`.

- **AIW validator consistency**: `validate_aiw_waypoints()` now accepts
  all-zero `WP_PERP` vectors (9,252 sampled records) and the single known
  0.946-norm vector in RF1Vanilla `Lienz_24H.AIW`, matching the documented
  exemptions in `validate_aiw_path_perp()`. Previously it rejected one
  converted rF1 AIW on that vector. All 39 converted rF1 AIWs now pass
  waypoint, path-perp (with the documented `skip_perp` exemption), and
  TELEPORT validation. Full-tier test:
  `test_converted_rf1_aiws_pass_waypoint_validation`.
  Separately, 22 of 34 rF1-only AIW keys (e.g. `safetycarreleasedist`,
  `slowwhenpushed`, `auxspots`, `teleportwp`) are not in `RFACTOR_ONLY_AIW_TAGS`
  and survive conversion; they have no GTR2 equivalents but are inert to
  GTR2's parser. No drop is applied without a verified mapping.

- **rF2 GMT UVW exporter corroboration** (`rf2-developers-guide/
  docs.studio-397.com/display/DG/3ds+Max+GMT+file+UVW+Export.html`): GMT exports
  up to four UV sets (A/B/C/D) from the first four gTexture slots, two floats
  each; 3ds Max channels -2/-1/0 are vertex alpha/illumination/colour, and
  vertex illumination is not exported. This exactly matches the eight floats
  at offset +32 of each 64-byte RaceGMT vertex — its four repeated `(u,v)`
  pairs are the A/B/C/D sets. `read_racegmt_vertices()` and
  `read_racegmt_submeshes()` now expose all four as `uv_sets`. The exporter
  also notes UV unwraps that create extra vertices increase GMT size, matching
  our vertex-expansion UV work. Full-tier test updated.

- **rF2 track cheat-sheet corroboration** (`rf2-modding-resources/
  rF2_Track_CheatSheet.pdf`): the race-surface SCN instance is named with a
  `RaceSurface` prefix and carries `Deformable`, `HATTarget=True` and
  `CollTarget=True` — consistent with the GTR2/GTL TRK invariant we enforce.
  Its material names use TDF prefixes (`road`, `asph`, `rdcp`, `gras`, `grvl`)
  with a `_WET` suffix, matching the tokens we extracted from GTR2's own
  `specialfx.tec`. SCN `VisGroups` flags are numeric and summed (A=1, B=2,
  C=4, F=32, G=64, H=128, I=256). Terrain vertex-colour channels in this rF2
  shader are black=T1, green=mix-T2, red=mix-T3, blue=blend-T4.A,
  alpha=greyscale — rF2-specific, not a GTR2 f7 rule. The AIW tutorial marks
  "Special Slowdown" (pit speed), "Teleport Spot" and two safety-car locations,
  with 30 grid spots for older tracks (15 teams x 2), corroborating our AIW
  waypoint/pit semantics. No file-format binary spec is present in these docs.

- **HAT caches are regenerated, not converted**: GTL stores engine-generated
  HAT caches in `UserData/LOG/HAT`; GTR2 requires them under
  `GameData/Locations/HAT_Dedicated`, and their bodies are game-specific.
  `gtl_to_gtr2.convert_tree()` now omits `.hat` files from converted trees
  (counted in `hat_skipped`), relying on GTR2's first-load HAT generation
  (`Always Rebuild HAT` in the PLR). Full-tier test:
  `test_hat_files_are_omitted_from_converted_tree`.

- **Producer-side HAT evidence (archived ISI "Creating Tracks" guide,
  `../rF2_onlineTools/`):** tracks declare `HATTarget=True` on their MTS
  instance definitions; the HAT is generated on first load from the track
  geometry, AIW and GDB, and `Always Rebuild HAT` in the PLR forces refresh.
  Corpus check: 34/34 GTR2 and 25/25 GTL TRKs declare `HATTarget=True` on
  their track `MeshFile=` lines (Race07Vanilla does not), so `validate_trk()`
  now requires it. Full-tier test: `test_trk_validator_requires_hattarget`.
  An independent forum note (`../hat-files/`) calls it a "Height Above
  Terrain" cache synthesized from `AIW+TRK+GDB`. No binary spec is published,
  and a report that GTR2-generated HATs work in Race07 while rF1-generated
  ones do not matches our cross-game 0% record-order reuse. Reference only.

- **rF1→GTR2 complete track tree (offline-validated):** the unified
  `text_convert.convert_tree()` converts archives (semantic bridge), SCN→TRK
  and AIW rules, and copies other files. With `--templates` providing GTR2
  `.gdb`/`.aiw` files, session/AIW-only keys are added (17→2 validator
  problems). rF1 keeps shared assets in the *parent* `Locations` folder:
  `commonmaps.mas` holds 44 TGA/DDS/GMT files (skies, smoke/skid textures,
  STARTBOX.GMT) and **none of those 44 names exist in GTR2's stock archives**,
  even though GTR2's own `specialfx.tec` references names such as
  `smokewhite.tga` and `skidwet.tga`. The correct conversion therefore
  converts that parent archive to `commonmaps.gtr` (`shared_archives=` /
  `--shared`) and keeps the TRK's `MASFile=COMMONMAPS.gtr` reference; dropping
  the reference would silence the validator while losing shared assets. With
  the archive present the Joesville tree has **0 validator problems**.
  Template values for a different track are unverified; this is offline
  structural validation only.
  Full-tier tests: `test_unified_rf1_tree_converts_and_validates` and
  `test_unified_conversion_generalizes_across_tracks` — all 16 real rF1 tracks
  convert with **0 GTR2 validator problems** each (BamaSuperspeedway,
  Barcelona, Brianza, Essington, EuroRing, Jacksonville, Jiading, Joesville,
  Lienz, Mills, Montreal, Northamptonshire, Nuerburg, OrchardLake,
  Sardian_Heights, Toban). Archive members are preserved
  exactly on six sampled tracks (source members + the shared `commonmaps`
  archive = converted members, zero lost or gained). Full-tier test:
  `test_rf1_conversion_preserves_all_archive_members`.

- **GTL→GTR2 copy-vs-convert rule** (same basenames under `GameData`): 25/26
  shared `.gmt` meshes are **byte-identical** and safe to copy; the one
  exception (`Teams/M-FPDriver.gmt`) is a genuinely different mesh, not a
  format difference. Every shared text config (`.aiw`, `.cam`, `.gdb`, `.trk`,
  `.aud`, `.car`, `.hdc`, `.tyr`, `.dmg`, `.rcd`) **differs** and must go through
  the conversion rules. Full-tier test:
  `test_gtl_gtr2_same_name_copy_convert_split`.
  Across SimBin siblings the mesh carry-over rate varies sharply: BMW M3
  Challenge 26/26 and GTL 25/26 shared `.gmt` names are byte-identical, but
  Race07Vanilla 0/26, Race07Complete 2/26 and Volvo 0/6 are not (JCA-wrapped
  or genuinely different assets). BMW also shares an identical `.cam` and
  `.hed`. Full-tier test: `test_sibling_corpus_mesh_carryover_rates`.
- **Canonical material tokens from the target corpus:** GTR2's own
  `GameData/Locations/specialfx.tec` declares 29 material tokens through
  `Materials=` lines (`road`, `conc`, `dirt`, `gras`, `grav`, `sand`, `rmbl`,
  `lgroad`, `rdgrass`, ...). The archived `race07-info/` research pack lists a
  wider 173-token set with surface categories. Of the 10 distinct rF1-only
  names flagged by `validate_materials`, **9 contain at least one GTR2 token**
  (e.g. `PDRT_DIRT`->`dirt`, `RDCP_RUMCAP2GRASS`->`gras`, `SANDO`->`sand`);
  `DSTRD_TARMAC` has none. This gives a data-driven candidate mapping, but no
  automatic rename is performed because stage strings reference the original
  name. Full-tier test: `test_rf1_flagged_materials_map_to_gtr2_specialfx_tokens`.

  **Validator caveat:** `validate_materials` flags a small fraction of native
  GTR2 meshes too (69/3,000 sampled), so a warning is not proof of a
  conversion defect. Only 10 distinct rF1-only names are flagged (e.g.
  `PDRT_DIRT`, `RDCP_RUMCAP2GRASS`), all with a surface word in the suffix;
  no safe automatic rewrite is claimed because stage strings can reference
  the original name. Full-tier test:
  `test_validator_flags_some_native_gtr2_materials`.


GTR2 ships every HAT asset under `GameData/Locations/HAT_Dedicated`; GTL uses
`UserData/LOG/HAT` and Race07 keeps them per-track. Since cross-game HAT bodies
are not byte-compatible, `validate_gtr2_tree()` flags any `.hat` outside
HAT_Dedicated as misplaced. Full-tier test: `test_hat_placement_validator`.

- **HAT name = TRK stem (34/34)**: every stock GTR2 location TRK has a
  same-stem HAT in HAT_Dedicated (case-insensitive), and there are no extra HAT
  stems. Converted HATs are therefore written as `<AIW/TRK stem>.hat`; Brno 2007
  yields `2007_Brno.trk` + `HAT_Dedicated/2007_Brno.hat`.

- **AIW `wp_pos.y` needs scale+offset, not a constant offset**: on 25
  same-layout Race07 AIWs, a least-squares fit `hat_height = slope * wp_y +
  intercept` reduced the median nearest-record error from 0.70-11.99 m
  (constant offset) to 0.01-1.46 m (Brno 11.99 -> 0.37 m; Monza 2.44 -> 0.01 m;
  Oschersleben 1.90 -> 1.08 m). Slopes are track-specific (-0.239 to 0.592;
  Monza 0.016, Oschersleben -0.015, Anderstorp 0.592), so a constant is not a
  valid model. `generate_hat_from_aiw()` now fits both terms; uniform AIW shifts
  remain invariant because only the intercept moves. The converter sweep found
  25/25 matched layouts validator-clean; generated output residual medians were
  0.000-0.823 m (p90 <=1.91 m). Implemented and tested in `media_tool.py`;
  details in `docs/open-issues-research.md`.

## 6. GDB class filters are not cross-era mappable

rF1-era GDBs carry `Filter Properties =` tokens describing **track/season
properties** (`srgrandprix`, `roadcourse`, `2005`, `lienz`, `nscrs`, ...);
across 39 sampled lines only 12 distinct tokens occur and none are `.veh`/`.hdv`
class tags. SimBin GDBs instead use `SpecialClasses` / filter blocks whose keys
resolve to local `.car` class tags (112/117 in an earlier 252-file sweep). The
two token sets overlap by <10%, and no GTR2/GTL GDB field carries the rF1 track
properties (only coincidental `2006` substrings in names/paths). Therefore
**no rF1→SimBin GDB class-mapping rule is derivable** and none is implemented;
a superficial string mapping would be wrong. Full-tier test:
`test_rf1_gdb_filter_properties_not_simbin_car_classes`.

## 7. Vertex `f0` (per-mesh marker on vertex 0)

- **GSC conversion normals** are derived and essentially always unit vectors:
  2 of 130,855 sampled vertices (0.0015%) are zero-length, both in
  `CRU_EXT_PARTS_A.GMT` at symmetric positions (likely degenerate source
  triangles). Full-tier test: `test_gsc_conversion_normals_are_unit`.
- f0 is **preserved from the GMT**, not assigned by GTR2.exe; the shader
  helpers use a small 1/2/3/99 stage-type enum, and there are only 94 shipped
  `.psh`/`.vsh` names — too few for f0's >1,000 values.
- **New controlled signal (not a decoder):** for meshes after mesh 0, f0's
  low byte satisfies `(previous_mesh.vertex_count - f0) % 256 in (1,2)` in
  **81.4%** of 4,005 sampled meshes, versus **1.6%** for a seeded shuffle of
  the low bytes (51.7x). The raw differences cluster at 1/2/257/258/513/514,
  i.e. the same values modulo 256; the high byte is usually low+1. This
  suggests f0 encodes a near-previous-mesh vertex index modulo 256, but no
  exact rule or unit is claimed. Full-tier test:
  `test_f0_low_byte_tracks_previous_mesh_vertex_count_mod256`.
- Verified structure (all with distribution-preserving permutation baselines):
  - halves are near-equal: `|high-low| <= 1` in 49.2% vs 1.4% permuted;
  - each half is separately family-stable (16.3% / 17.3% vs 0.2% / 0.5%);
  - half-sign is family-stable (53.4% vs 18.4%) and skewed negative for
    material/mesh slot 0;
  - half-delta and half-sum inversely track mesh ordinal (r −0.21 / −0.26);
  - **methodology trap:** `split_f0()` returns the ABSOLUTE halfword delta;
    a "high half is never below low half" invariant was an artifact of using
    that helper. Raw signed high-minus-low is mixed (~42% positive, ~55%
    negative). Full-tier guard: `test_f0_split_delta_is_absolute_not_signed`.
  - **mesh 0 is structurally distinct**: median halves 542/678, delta 314 vs
    later meshes 63/63, delta 1; its half-sum also tracks GMT mesh count
    (r≈0.13) and member size (r≈0.16) vs ~0.009 permuted.
  - **Cross-game preservation:** across 2,589 same-length GTR2/GTL meshes with
    identical names, 2,261 (87.3%) have identical f0 values for **all
    submeshes at index >= 1** (permutation mean ~5 matches); in 1,311 of those
    only mesh 0 differs. No simple constant transform explains the mesh-0
    change (287 distinct XOR values in 462 pairs). So the marker is
    authoring-state preserved across games for later meshes, with mesh 0
    game-specific. Member-filename hashes (CRC32/adler32/MD5, raw/upper/lower/
    stem) also fail for mesh 0 (0 exact matches in 3,157 markers), as do simple
    16-bit packings of mesh/material/vertex/index counts and file size.
    Full-tier tests: `test_f0_preserved_cross_game_except_first_submesh`,
    `test_f0_mesh0_not_member_filename_hash`.
- **Terminology correction:** `material_index` equals the mesh ordinal in
  99.97% of meshes; all "material index" findings are really mesh position.
- f0 is strongly associated with material identity (raw-material-equal groups
  show P(f0 equal) 0.347 vs 0.036) but no tested name/record hash reproduces it.
- **Both meaningful bytes track the previous mesh's vertex count (refined
  signal, still not a decoder):** on 4,826 seeded GTR2 mesh pairs, the two
  offsets `(previous_mesh.vertex_count - byte) % 256` are **both in 1..4** for
  **84.6%** of meshes, vs ~0.04% for a distribution-preserving byte shuffle;
  an independent 9,103-mesh archive holdout replicates at **82.6%**. The
  dominant offset pairs are `(2, 1)` (~49%) and `(1, 4)` (~20%), with no
  tested simple mesh property (parity, mod-4, mesh ordinal, index count,
  flags, stream presence) separating them. The reference quantity is the
  previous mesh's **vertex count**, not its index count or file offsets
  (87.8% for the low byte alone; 27.7% for index count, ~1% for offsets).
  `gmt_format.f0_vertex_offsets()` exposes the pair. Quick + full-tier tests:
  `test_f0_both_bytes_track_previous_vertex_count` and
  `test_f0_both_byte_signal_replicates_on_holdout`. The **choice of offset pair** is partly structural: `(1,4)` occurs in
  18.0% of meshes whose previous mesh has no stream3 vs 3.0% when it does
  (train 4,852/984; holdout 19.1% vs 4.1%, 5,130/868). A seeded shuffle of
  the stream3 flags gives 15.5%/16.7%, so the association is real but
  modest, not a deterministic rule. Full-tier test:
  `test_f0_offset_pair_depends_on_previous_stream3`.
  Information-theoretically, MI(material name, f0 low half) is 5.475 bits vs
  4.249 for shuffled controls — a real ~1.2-bit excess, far short of the
  marker's entropy. Independent train/holdout archives replicate the excess
  (1.400 vs 1.486 bits), so it is not an artifact of one corpus subset. The
  signal is family-level: 3-character material prefixes carry nearly the same
  MI excess as exact names (1.094 vs 1.135 bits), so exact spelling adds
  nothing beyond the family. Full-tier test:
  `test_f0_material_signal_is_family_level`. External context: the official
  gMotor 3ds Max exporter docs state "Max List Verts" should be 65535 and extra
  vertex lists are created beyond that, consistent with 16-bit list/vertex
  counts in the format; this does not by itself decode f0.
  Full-tier tests: `test_f0_material_name_carries_limited_information`,
  `test_f0_material_association_replicates_on_holdout`.
  **Working hypothesis only (not established):** an external authoring
  identifier. Decoding it is not required for conversion as long as the word is
  preserved byte-for-byte.
- **Byte-level structure:** in 69.6% of 30,000 sampled markers both u16 halves
  are byte-sized (bytes 1 and 3 are zero), so the real payload is byte 0 and
  byte 2. Those two bytes are usually **consecutive integers**: for an even
  low byte, `high == low + 1` in 60.3% of markers vs 0.8% under a
  distribution-preserving shuffle (odd low bytes most often pair with
  `low - 3`). f0 is therefore a pair of small structured IDs, not a hash.
- **Tested and rejected** (all with distribution-preserving controls where
  applicable): material index (a mesh-0 artefact), material stage indices,
  geometry CRC, material-name/record hashes, shader registry indices, shader
  type enums, material name/stage/string lengths, object-list-offset and file
  bytes, MOS 8-bit element counts, CRC32/sum of the GMT member filename,
  exact f0 u32 reuse in material records (matches were trivial sentinel/ASCII
  values), printable-ASCII reinterpretation of the u32 (1.2% of markers), and
  8-bit slices of hashes of material names / stage strings (`sum`, CRC32, MD5 —
  all at the distribution-preserving expectation, e.g. 47 vs 46.7 expected).
  The reverse association is weak but real: across 16,547 GTR2 markers,
  equal-f0 pairs share an exact material name only 6.7% of the time (vs 0.29%
  shuffled) but share a 3-character material-name prefix 18.8% (vs 3.5%) — a
  family-level association, not a material ID. Full-tier test:
  `test_f0_predicts_material_family_weakly`. CRC16-CCITT and CRC16-IBM of
  material names and stage strings hit f0 bytes at ~0.6% (chance 0.78%), so
  those hash families are also ruled out, as is indexing the material's stage
  strings (hit rate 0.77%, at chance). The cross-family scope is also
  constrained: f0 byte semantics differ in JCA-encrypted Volvo/Race07 GMTs.
  See `docs/open-issues-research.md` for each experiment.
- Tooling: `gmt_format.split_f0()`, `gmt_format.f0_byte_pair()`, `gmt_tool.py info --meshes` and
  `gmt_tool.py f0 FILE` (with invariant warnings). `validate_conversion.validate()` now guards
  byte-exact f0 preservation too (30/30 sampled old→new conversions; metamorphic test flips one
  marker and the report fails).

## 8. `PHYSICS.PHS`

- Five PHS members in GTL `.gtl` archives: four PAR2 `Main`/`RecvSlic` chains,
  one opaque blob. Slice size 384,000; only **3** recovery slices (exponents
  53/58/59) vs ~160 needed for the 61 MB GTL 1.1 updater — reconstruction is
  mathematically insufficient.
- No shipped GTL/GTR2 binary references PHS; GT Legends 0.9.01 updater was not
  found in local mirrors or accessible web sources. Explicitly blocked.

## 9. Methodology rules learned the hard way

The full technique list with worked examples is
`docs/reverse-engineering-playbook.md` (near-duplicate diffs, count/ordinal
anchors, hunting for fitted constants on disk, coverage-driven relaxation,
distribution-preserving controls, reuse of validated writers). It also records
the transferable lessons from the other major unlocks (F1 2000 trailing-byte
members, the rF1 semantic bridge, GTL container rules, HAT position matching,
stale-suite expectations, validator baselines and copy-vs-convert measurement).
Start there when opening a new format; this section keeps the short rules.

- A shuffle control preserves the multiset, so it cannot test whether a value
  distribution is special (e.g. "fraction of packed u16s decoding as small
  floats" is unchanged by shuffling). Use a fresh random-u32 baseline instead:
  replay packed u16 pairs gave 28.7%/36.8% small-f32 rate versus 50.8% random,
  so they are not floats.
1. Prefer the producer/consumer code over more byte statistics; but packed EXEs
   can make this impossible — record the blocker, don't fake it.
2. **Permutation baselines must preserve the observed distribution.** A uniform
   shuffle created a false f0/material-index signal.
3. Remove saturation/clamp frames before claiming a control-field correlation;
   several "steering" results were clamp artefacts.
4. Structural validity ≠ geometric correctness: always apply
   `read_gsc_geometry()` quality gates.
5. Correct superseded claims in place and keep the old log for provenance;
   never silently rewrite history.

## 10. Verification

- Converted GSC→GTR2 GMTs were validated against the independent
  `gtr2-agent-tools` GMT reader (runtime reference only, no code copied):
  20/20 real and converted samples agree on mesh/vertex counts and exact
  triangle lists (17,588 converted faces); GTR1 conversions validated likewise.
  `batch_convert.py` additionally compares GSC source and output UVs byte-for-byte
  (60/60 sampled members) before writing a converted GMT. A full-tier test uses that parser when the
  reference tree is present.
- `validate_conversion.independent_read()` uses only the published field-offset
  schema; with its early `break` removed it finds exactly the same submeshes as
  `gmt_semantic` on 100/100 sampled conversions. `validate()` now cross-checks
  **all** submeshes' positions, UVs and exact triangle lists against that
  independent read, and a metamorphic test verifies that flipping a triangle
  index in the second submesh fails the cross-check. Full-tier tests.
- Tests: `python3 run_tests.py --mode quick|normal|full`; quick tier is kept
  under its budget (20 modules / ~30 s). Normal tier 284 s / 259 tests /
  0 failures, below its 300 s budget; corpus-wide and two specialized modules
  (`test_gmt_relayout`, `test_fixtures`) were moved from quick/normal tiers to
  full tier to restore the budget.
- Safety: `python3 pre_push_check.py` before any push; no push without explicit
  authorization.
- Full suite evidence is recorded in `CHANGES.md` with its starting commit
  caveat; targeted experiments have their own full-tier regression tests.

## 11. MAS trailing-byte overreads (F1 2000 type 2.5)

- 319 `Entry.type == 2` members in the 118 `CUBEMAS2.50` archives of
  `../F12000` carry BMPs with a 30-byte prefix (16-byte palette, 14-byte
  metadata) and a zlib stream at offset 30. The producer stores only the first
  `zsize` bytes of that stream inside the member; the final **14 bytes** sit
  immediately after it (the start of the next member's region, or the archive's
  14-byte tail for the last member). A 14-byte overread is both necessary and
  sufficient: `mas_tool.decode_type25_member()` yields `eof=True` and exactly
  `size` bytes on **315/315** such members (minimal-overread sweep: 14 for all).
- The 315 decoded sizes are all `W*H*3` with power-of-two pixel counts
  256..65,536 (nine distinct sizes), consistent with 24-bit RGB textures.
- The four exceptions are identical 14-byte `TRANS.BMP` transparency blobs
  (`size=28, zsize=14`) with no zlib stream; classified, not converted.
- This mirrors the SCGT type-2 quirk already recorded in `CAPABILITIES.md`
  (`reconstruct_type2_member()`): archive records undercount trailing bytes.
- Raw blobs remain in `Entry.data` so `write_archive()` round-trips unchanged;
  decoded pixels are exposed via `Entry.decoded`. Full-tier test:
  `test_type25_undecoded_members_decode_with_14_byte_overread`.

## 12. Race07 location-tree conversion prerequisites

- **JCA-wrapped configs and textures are common in Race07Complete**: 198
  config files (`.trk`, `.gdb`, `.cam`) across 66 location directories are JCA
  files (`0f b1 ff ff` magic); `.aiw`, `.grd` and `.ani` are plain. DDS/TGA
  textures are also wrapped — 40/40 textures in `Macau_2008` decrypt with the
  default JCA key to valid `DDS ` payloads. `race07_to_gtr2.py` decrypts both
  before writing output; trying the default key first cuts a 40-texture track
  conversion from 77 s to 14 s (the generic `detect_jca_key()` tries four keys).
- **Decrypted Race07 TRK/GDB keys overlap heavily with GTR2**: for
  `Macau_2008`, 13/15 TRK keys and 85/94 GDB keys are shared (GTR2 adds
  `IncludeScene`/`VisGroup`, Race07 adds `IGAID` and event-scheduling keys).
  Plaintext copies are therefore usable without key remapping; extra keys are
  ignored by the target engine.
- **Shared textures must be resolved via the source TRK's `SearchPath`
  entries**: Race07 keeps them outside the track directory (`shared`,
  `Shared_WTCC10`, `shared/Trucks`, `shared/misc`). Parsing those paths and
  indexing image files by basename recovered 13 textures referenced by
  Marrakech meshes; 8 further references are absent from the corpus and are
  reported rather than guessed.
- **Standard Race07 loose GMTs use the GTR2 new layout** (ISI 16-byte magic at
  offset 8). All 1338 GMTs written into the converted Marrakech archive have
  valid magic and mesh tables. `parse_gmt()` is best-effort, so converted
  output is checked with explicit magic/count assertions in
  `race07_to_gtr2.validate_output()`. Race07's JCA v3 mesh payloads use the
  default JCA key; `raceroom_to_gtr2.decrypt_gmt()` now includes that key when
  auto-detected (and as a fallback), in addition to the custom Volvo/RaceRoom
  keys. Three-corpus pilots for Race07Vanilla, VolvoTheGame and RaceRoomTheGame2
  each converted and read back with nonempty meshes; this is decoder-path
  evidence, not full-family validation.
- **Race07 configs lack GTR2-only session/camera/animation keys**: decrypted
  Race07 `.gdb` files miss 15 of the 16 session keys present in every GTR2
  `.gdb`; AIWs lack `scrpos`/`scrori`; ANIs lack up to 7 GTR2 motion blocks.
  Applying the existing template adapters (`adapt_gdb_from_template`,
  `adapt_aiw_from_template`, `adapt_ani_from_template`) reduces
  `validate_gtr2_tree()` problems on converted Macau_2008 from 9 to 0.
  `racetimescaled` differs from `racetime` in 40 stock GTR2 event GDBs, so
  that validator warning is not treated as a conversion defect to "fix".
- **DLC tracks cross-reference textures from other tracks**: Chayka meshes
  reference four textures (`BUILD_05_WALL*.DDS`, `BAKE_BUILD_05C.DDS`,
  `Tower_Walls01.DDS`) that exist only in Marrakech's folder. A corpus-wide
  basename index with a unique-content-hash requirement recovers them;
  `01.dds` has four distinct payloads and is correctly left unresolved.
- **Unresolved dependency classes (six-item whole-game batch):**
  `stlit.tga`/`ptlit.tga` are active material/stage strings of `STLITE.gmt`
  and `PTLIT01/02.gmt` but occur in neither the Race07 nor the GTR2 corpus —
  genuinely absent content, not unused stages. `metal.dds` has eight distinct
  source payloads (16x16 to 128x128 DXT1) and six archived GTR2 payloads;
  three payloads are byte-identical across the games (Anderstorp, Estoril and
  Imola) but none is tied to Marrakech's `BUILD_04.gmt` stage context, so no
  variant is selected.
- **CAS `MeshFile=` parsing:** Race07 ships 861 commented-out mesh references
  across its `.cas` files, and style selectors use `<n>` tokens
  (`LOLA_WHEEL_LF_STYLE<1>.gmt`) satisfied by numbered variants already in
  the team tree. Neither form is a missing dependency.
- **`.cas` `SearchPath=` is authoritative for variant cars:** entries such as
  `GAMEDATA\Teams\WTCC_2007\SEAT Leon Teams` or `GAMEDATA\Teams\Zonda` point
  at the directories the engine searches, in order, for shared meshes. Five
  teams ship fewer than 20 local meshes but declare such paths (Zonda GT,
  SEAT/Chevrolet 2008, BMW 320si 2008, Honda Accord 2008); a corpus-wide
  unique-hash rule alone mislabels their basenames as ambiguous because
  several seasons ship different payloads under the same name. Content-hash
  ancestry corroborates the declared path for SEAT 2008 (26 byte-identical
  shared files with `WTCC_2007` vs 21 with `WTCC_2006`); Chevrolet 2008 shares
  none, so the explicit declaration is the only reliable evidence there.
- **`.hdc` `TireBrand` names a shared `.tyr` basename** (e.g.
  `TireBrand=2008_Yokohama_FWD` → `2008_Yokohama_FWD.tyr`). Sixteen teams ship
  no local `.tyr`; five of them name one with a unique corpus payload.
- Race07 ships its own HAT caches; they are omitted from converted trees and
  expected to be regenerated by GTR2 (same policy as rF1 conversions).

## 13. HAT leaf non-index fields approximate edge-midpoint heights

The 34-byte leaf records hold three packed record indices at offsets 24/28
(`hat_leaf_record_indices()`). Their other meaningful-looking floats are at
offsets 4, 12 and 20: for a seeded 1,000-leaf sample of `3ANDERSTORP.hat`,
**910/910** had all three values within `1e-3` of the three heights obtained
by averaging pairs of the indexed vertices' heights (i.e. the edge midpoints),
versus **6/1,000** for a control pairing leaves with random triples. Tighter
tolerances drop off (520/2,000 at `1e-4`, 64/2,000 at `1e-5`), so this is an
approximation, not byte-exact equality. The floats at offsets 0, 8 and 16 do
not match edge-midpoint x or z coordinates and are frequently zero or
near-random; they are not yet assigned.

This is consistent with a bisection producer that splits triangles at edge
midpoints and caches the new midpoint heights in the parent leaf record. It is
evidence for the recovered bisection hierarchy, not a replacement for tracing
the generator. Follow-up on 3ANDERSTORP and 3Brno (250 leaves each) found the
nearest record to an edge midpoint is ~0.66 m away (median) and only 3-8% of
midpoints have a nearby record with a matching height, so the values are
**not** stored as extra record-table vertices; a 20-neighbour local quadratic
fit at the midpoint was also much worse than simple averaging (mean |error|
0.24 vs 1.6e-4 on Anderstorp). `generate_hat_skeleton()` now writes endpoint
averages into offsets 4/12/20 for newly generated triangles. Details and
method: `docs/open-issues-research.md`.

## 14. MAS type-0/3 records carry a file-type field (client rejects type 0)

Each 256-byte type-0/3 directory record starts with a u32 file-type field
(`mas.bms` skips it as `DUMMY`): the low byte is a file-type enum and the
upper bits are flags. Observed stock values (GTR2 and GTL type-0 archives):
GMT = 17 (every stock GMT entry; GTL source identical), BMP = 18, TGA = 20,
DDS = 23 plain, 55 plain, or 55 with flag bits (`0x237`=567, `0x837`=2103,
`0x2037`=8247) varying by archive. The variant must be preserved verbatim
per entry; it does not correlate with DDS fourcc or stored-vs-zlib.

The GTR2 client's CUBE loader dispatches on this field. With type 0 it
aborts the session with `Wrong GMT version (<got> -- <expected>) for file
X.GMT` (`vidman.cpp 1354`) at the first GMT in TRK order — the two
16-byte strings are file vs. expected GMT magics, so the message looks
like garbage. A/B-verified 2026-12-06: a stock archive recreated by
`mas_tool` fails with type 0 and loads when the field is patched to 17.

`mas_tool` now captures the field into `Entry.type` on read (types 0 and
3), emits the preserved value on write, and infers GMT=17/BMP=18/TGA=20/
DDS=55 from the extension only for fresh entries (plain DDS=55 is proven
in stock GTR2 Misc/Teams archives). Consequence: every archive written
before this fix — all converted trees to date — is unreadable by the
client for GMT/DDS members (the dedicated server never opens meshes, so
it never noticed). Reconversion with the fixed writer, or an in-place
type patch of a type-0 archive, restores loadability. Verified
end-to-end: reconverted GTL NTHockenheim loads and renders cockpit/skybox
in the client (2026-12-06). **Lap claim qualified 2026-12-18 (2026-12-18):**
the archived `drive_pilotfix1.log` ends at t=237.39 s without an explicit
`LAP COMPLETE` line, so the earlier t=238.2 s converted-GTL lap claim is
unverified/contradicted by archived evidence; see
`docs/runtime-acceptance-plan.md` and
`../gtr2-project-archive/runtime-evidence/playability-forensic-20261217/`.

## 15. Race07 car conversion gaps found by client loading (2026-12-06)

Converting one Race07 car (BMW 320si 2008) with the fixed MAS writer and
loading it in the GTR2 client exposed converter gaps that offline
validation missed (the converted tree reported 0 problems/unresolved):

- **Shared assets not emitted:** `Teams/Drivers/<series>` textures
  (e.g. `DRIVER_BODY.DDS`), shared gear files referenced as
  `GearFile="..\wtcc_2007\WTCC_ratios.grb"` in `.hdc`, and `.tyr` files
  (GTR2 expects them at `GameData/Teams/` root, converter left them in
  the series folder). Whole-game discovery also never converts
  `Teams/Drivers` subtrees (no top-level `.car`/`.inccar`).
- **`.car` placeholders:** `PitGroup="PITGROUP_UPDATE_ME""` and
  `Engine="ENGINE_UPDATE_ME"`; missing `Driver=`/`Driver2=` keys
  (converter writes `Driver1`/`driver2` instead). Stock uses
  `PitGroup=""` and proper `Driver=`/`Driver1=`/`Driver2=`.
- **`.hdc` tire settings:** Race07 `TireCompoundSetting` must become
  GTR2 `FrontTireCompoundSetting`/`RearTireCompoundSetting` after
  `TireBrand=` (stock placement) or tire objects stay null.
- **`.cas` shadow textures:** `ShadowObject=(..., Null, ...)` aborts the
  showroom (`vehgen.scn`) load with `Error loading texture NULL`; stock
  uses `AmbientShadA.dds` (found in stock `Teams/STEX.GTR`).
- **RaceGMT materials:** stage name `L0NOLIGHTINGT0` does not exist in
  GTR2 stock (only `L0NOLIGHTING`); `L2CMAPSPECMAPFRESNELT0` likewise
  absent from stock but tolerated in bodywork combos. Materials with
  header byte0 `0x23` (wheel/brakelight/headlight/RPMLIGHT) are rejected
  (`Error loading global material ...`) while byte0 `0x03` passes;
  exact header semantics unresolved.
- **Physics setup crash (fixed):** with graphics loading (sandbox
  instances for wheel/lights/helmet bypassed), setup reached
  `hdvehicle.cp 3509: Vehicle has zero or negative inertia` then
  crashed at `0x4432b6` (2-entry stride-0x28 loop, null entry pointer)
  even with a stock tire brand swapped in. Root cause: GTR2-only
  `.hdc` corner keys absent from the converted file (`CGOffsetX`,
  `DamperMult`, `CorrectedInnerSuspHeight`; `SpringMult` was commented
  out in the Race07 source) — adding them (stock/source values) lets
  setup pass inertia validation and reach the monitor
  (`PlayerFile::Restart`). `Front/RearTireCompoundSetting=1` and a
  stock-`.sp` swap were tested and are *not* the cause. A sandbox-only
  null-guard patch at `0x5d50c0` (code cave `0x66ae61`, exe backup
  `GTR2.exe.bak-20261206-pilot2`) got setup past the first null-object
  setter (`0x5d0f43`) to reach inertia validation. After the keys fix,
  a later null-graphics-slot crash (`0x51d61f`, first vehicle entry)
  remains when tire instances are bypassed in the sandbox `.cas` —
  graphics completeness, not physics.

Evidence: `${TMPDIR:-/tmp}/gtr2_acceptance/pilot2*.png`,
`${TMPDIR:-/tmp}/race07_pilot_fix1`; see `docs/runtime-acceptance-plan.md`.

**Fixes implemented and verified by reconversion (BMW 320si 2008):**
converter now emits shared `.tyr` at the Teams root (and series dir),
shared relative refs such as `GearFile="..\wtcc_2007\WTCC_ratios.grb"`
at the same relative target path, `Driver=`/`Driver2=` keys,
`PitGroup=""`, placeholder `Engine=` removal, per-axle tire compound
settings, GTR2-only corner keys (`CGOffsetX`, `DamperMult`,
`SpringMult` from the commented source value, `CorrectedInnerSuspHeight`)
cas `AmbientShadA.dds` shadow texture, GMT material textures
resolved into the archive (23 resolved, 0 unresolved for the pilot car),
and the `L0NOLIGHTINGT0`→`L0NOLIGHTING` stage-name fix (9 records).
Remaining client blockers after reconversion: wheel-family materials
were rejected (`Error loading global material`). Texture-record
params[2] is a gate/template word and params[3] is the following-blob
count (the serializer at `0x5e7350` reads a `count*4` blob when the
gate word is > 1): normalizing both (6,6)->(3,3) desyncs the stream
and throws `bad_alloc` downstream, so the converter now normalizes
only the gate word (6->3, stock uses 3 or 1) and preserves the blob
count. The rim material still does not pass instancing with the gate
fix alone, and tire-instance GMTs then throw a
C++ exception (`0xe06d7363`) during vehicle graphics setup — isolated
to the rim GMTs (disc/lid/center/shadow GMTs error cleanly instead;
rim mesh records/indices/vertices are sane by our parser, and the
GMTs round-trip byte-identically through `gmt_format`). Tested and
rejected hypotheses for the material rejection: header byte0
`0x23`→`0x03`, header words +64/+132/+136, stage-type tuples,
FRESNEL stage rename, and loose/in-archive texture-name aliases
(`…STYLE100/101/102.DDS`, `…STYLE12.DDS`, `MOTEC_LED_RED*.BMP`,
`00001_`-prefixed variants). The `.hdc` inertia crash (`0x4432b6`,
2-entry stride-0x28 loop in the hdvehicle inertia computation) also
persists with stock tires swapped in. Both need race_gmt
material-record and Race07-physics conversion research (Phase 3),
not sandbox patches.

**Addendum 2 (serializer trace):** the material serializer
(`0x5e7350`) reads count-first material records; per texture record it
reads name64, then words w0/w1/gate(w2), and when gate > 1 reads a
count word (w3) and a `count*4` blob — so (6,6)->(3,3) desyncs the
stream by 12 bytes/record (the resulting throw), while gate-only
normalization keeps sync but still fails template lookup. Header
reads include three version-conditional fields (`+0x110`, `+0x21c`,
`+0x328`: 4 bytes vs 64 bytes chosen by a caller flag) — a layout
mismatch there desyncs everything downstream, including the texture
count at `0x5e75e0`; rim GMTs are the prime suspects for a conditional
field authored in the other layout. Setup-parser sites (`0x4359xx`)
map `.hdc` keys to vehicle-struct offsets (`CGRightSetting` +0xc44,
`CGRearSetting` +0xc84, `FrontTireCompoundSetting` +0xbc4,
`RearTireCompoundSetting` +0xc04, `FuelSetting` +0xd04), matching the
inertia loop's stride-64 entry fields at `+0xbb0`/`+0xbc4`.

**Addendum 6 (instancing getters):** template-id getters
`0x5e53c0`/`0x5e5450` share a selector at runtime `+0xfc` (arg
`0x63` = use selector) choosing fields `+0x108/+0x214/+0x320`
(getter2: `+0x10c/+0x218/+0x324`); lookup `0x5e5260` returns
`textures[index]` from the array at `+0x104` bounded by count at
`+0x100`, else null. During serialization, header word bit5
(`0x20` of the word at file +64) gates a setter call
(`0x5e5790(obj, 2, 255)`) that writes a float field — wheel-family
materials have bit5 set, body/stock mostly clear. Clearing bit5
alone (and combined with header/gate normalization) does not fix
instancing; the selector's origin (constructor `0x5e6290` default
vs serializer reads) is the remaining unknown.

**Addendum 7 (gate=1 rebuild tested):** rebuilding every gate=2/gate=6
texture record in gate=1 layout (172-byte records) still fails
instancing with the clean global-material error (no throw) — the
template key is not the gate word. Serializer consumption is exact
for all gates in-file (flag=0 sums to texcount offset 968; strides
172/196/208 match gate=1/3/6 consumption models; RPMLIGHT gate=2
records at 1164-byte strides desync by ~972B/record and are the
`bad_alloc` source when the steering instance is active). Template-id
fields at runtime `+0x108/+0x214/+0x320` are filled from file words
at serializer offsets 144/408/672 (header params[20], stage0 tail64,
stage1 tail64) — identical between passing body and failing wheel
materials, so the selector at runtime `+0xfc` (constructor default
pending) or another instancing input must differ.

**Addendum 8 (instancing flow):** instancing (`0x61615c` family)
strcmp's the stage-0 name against `L0NOLIGHTING`/`L0DIFFUSET0`
string constants, obtains a stage-template manager via virtual
call `[ebx]+0x278`, sets the template selector to 2 when
`[ebx+0x78] != 0x101` (`0x615fd4`), then copies fields from stage
templates into `textures[ID1]` (getter fields at runtime
`+0x108/+0x214/+0x320`, filled from file words at serializer offsets
144/408/672 = header params[20], stage0 tail64, stage1 tail64 —
identical for passing body and failing wheel materials). The
`Error loading global material` at `0x5ea6e9` is a separate
registry-by-name lookup (`0x5e55e0`) after instancing, so wheel
materials fail either at instancing template lookup or at
registration — distinguishing the two needs the registration call
site in the serializer (after `0x5e77cb` texture-loop exit).

**Addendum 19 (count-field comparison stock vs converted, pilots
101–103, 2026-12-06):** gdb logging at the capped loop heads:
stock `0x62c260` tail shows `ecx=0x16b6a70c count240=20
base244=0x16b6c030`, `edx` counting 20→0 per call (~85 calls/25 s,
healthy termination). Converted (pre-arg3-fix exe) showed
`ecx=0x7bf1d300 count240=0x8fff…` garbage with the tail hit
12,517×/25 s (caller re-entering the function; our `cmp $1,%edx`
cap exits each call after one iteration). With the arg3 lea fix +
restored `0x591061` store (post100 exe), converted tail hits show
a valid object (`count240=5`, `edx` small) — object creation via
`0x402c90` is now sane; the remaining spin is distributed across
`0x43cb90` callee internals and its `0x440xxx` caller (setup
function entry `0x43e1e0`, ~0x900-byte frame, entered once — its
internal loops at `0x43f4f4` etc. are cold). No single hot loop
head has been found in 30+ samples; total work is the sum of many
bounded iterations over substituted-object fields. Next lever
remains upstream field validity (which object fields the
`0x402c90`-returned object carries for converted cars vs stock).

**Addendum 20 (caller chain + count comparison, pilots 101–108,
2026-12-06):** gdb breakpoint sampling in stock vs converted:
stock `0x62c260` tail shows valid object (`count240=20`, `edx`
20→0, ~85 calls/25 s); converted pre-fix showed garbage object
(`ecx=0x7bf1d300`, `count240=0x8fff…`, 12,517 tail hits/25 s —
caller re-entry, each exit via our `cmp $1,%edx` cap). The
`0x62c060` function has exactly one call site (`0x62c54d`, in
wrapper `0x62c470`); that site is cold during the spin window —
the hot caller is the wrapper's own caller at `0x62e835` (inside
`0x62e7d0`), reached via `0x447dc0` from the `0x43e1e0` setup
function (entered once; spin is internal/traversal, not entry
looping). With the arg3 fix the converted `0x62c060` object reads
valid (`count240=5` sampled) yet setup still spins roaming
`0x43xxxx`/`0x62xxxx` math — remaining garbage is in object
*fields* (matrices/counts built from converted vehicle data), one
level below object identity. Cave space is fully exhausted;
further guards must be in-place operand patches.

**Addendum 22 (spin is caller-loop traversal, pilots 116–118,
2026-12-06):** breakpoint counts during the converted spin:
`0x62c060` entry ≥3000 hits (ignored) with `ecx` garbage object
but valid counts after arg3 fix (`f240=0`); Setup440 entry
`0x43e1e0` = 1 hit (entered once); six internal loop heads
(`0x43f4f4`…`0x43f8a0`) = 0 hits/18 s; helper `0x402ec0` = 1
fallthrough hit. 24-sample EIP histogram: `0x43cc00` range 4×,
`0x62de00`/`0x45df00`/`0x402e00`/`0x402f00` 2× each — execution
roams helper callees (`0x43cb90` FP math, `0x402ec0` vec ops,
`0x45de40` table lookup) invoked from Setup440/62e7d0 caller
loops over substituted-object fields. No single loop head
dominates; the remaining garbage is in vehicle sub-object fields
fed by converted `.hdc`/`.cas` data (matrices/counts), consumed
by dozens of bounded-but-numerous iterations. Next lever:
field-level diff of Setup440 object inputs (stock vs converted)
at `0x43e1e0` entry — dump `[ecx+0x0..0x400]` dword ranges in both
and diff offline, rather than more loop caps.

**Addendum 22 (NaN-filled Setup440 objects; stub-instance test,
pilots 119–125, 2026-12-06):** field dumps at Setup440 entry
(`0x43e1e0`, objects at `0x946868` stride `0x500`) show converted
objects filled with quiet-NaN doubles (`0x00000000/0xfff80000`
dword pairs, 132 differing dwords/object) where stock has real
float data. These are the four wheel/corner sub-objects —
uninitialized transforms because their `.cas` instances are
bypassed. Experiments: (1) un-bypassing LFTIRE with original GMTs
fails vehgen (`WHEEL_STYLE1` global lookup) + crash `0x5d53e1`;
(2) stubbing LFTIRE MeshFiles to the known-loading BODY GMT
partially populates object fields (floats appear) but crashes
downstream at `0x450287` on a garbage mgr field (`0x2864caf0`
passes VAL range checks — heap holes again). The NaN fill itself
is the constructor default for unregistered instances; the real
fix is instance registration with *valid* GMTs (vehgen
instancing, Addenda 10–11) or a stub GMT whose materials register
(BODY-material stub registered but transforms/data still wrong
downstream). Sandbox `.cas` restored to bypassed state.

**Addendum 26 (stock-vs-converted manager elements; .hdc zero-value
tests; pilots 162–168, 2026-12-06 — PAUSED):** gdb dumps at
`0x62e835` (watch18/19/20 scripts) compare stock M3 vs converted
BMW manager objects: counts, `cnt240/cnt238` patterns, parent
manager `0xf3e2b0` array contents, and idx1 element indices
(`arr23c+0x7c=6`, `arr244+0x30=0x14..0x18`) are **identical**.
Difference is confined to `arr244` element tails `+0x38..+0x57`:
stock finite floats, converted `+Inf` (`+0x38`) and NaN doubles
(`+0x40/+0x48/+0x50`). Offline `.hdc` diff: key coverage complete;
converted zero-value suspects patched in sandbox to stock values
(AntiSway rates `1.36e11`, FW/RW ranges+settings, radiator/brake
duct settings+drags, `RWPeakYaw` added, DiffPower/NumPitstops) —
monitor still crashes at `0x458085` after `0x447c00`
(`edi=0/esi=0xfff80000`), Restart count 0. Sandbox `.hdc` backup:
`${TMPDIR:-/tmp}/bmw_hdc_pre167.hdc` (scratch backup). Resume: trace writer of arr244 elem
tail fields during registration (`0x62e700` chain) stock-vs-
converted; the Inf at `+0x38` suggests a division by a converted
zero *not* in the key list (check computed divisors, e.g. geometry
derived in `0x443380`).

**Addendum 25 (DynMan manager-loop corruption localized; pilots
144–161, 2026-12-06):** gdb breakpoint logging at `0x62e835` shows
manager `0x947e04` count=11; caller `ebp` turns to `0xfff80000`
during object idx1's processing (idx0/1 entry clean). Return-site
checks (`0x62c470` subcalls) exonerate `0x472470`/`0x62aa70`/
`0x62ac40`/`0x62af00`/`0x62b0d0`/`0x62bb80` frames; corruption is
inside `0x62c060`'s loop stores. Found and fixed a VAL-v4
regression: `VirtualQuery` clobbers `ecx`, breaking cave
`0x5dcf8d` (written for VAL v3) — added `push/pop %ecx` there;
site cave `0x557b1e` now also rejects stack-range destinations
(top byte `0x12`, substitute `0x6fbff0`). A hardware watchpoint
on the saved-`edi` slot (`0x12afc28`) caught a NaN double written
by the cave `fstpl` in one run; other runs corrupt via other
stores (`0x62c194` accumulate etc.) — destinations derive from
parent-array (`[obj+0x22c]`) entries that are garbage because
manager transform arrays are never populated for the converted
car. Skipping the `0x62c194` store alone does not fix the crash
(fault remains `0x458085` after `0x447c00` returns with
`edi=0/esi=0xfff80000`). Source fix needed: trace population of
`[manager+0x22c]` arrays during registration (vs stock), i.e. the
same instance-registration gap as the NaN Setup440 objects.

**Addendum 24 (stock-GMT registration unblocked; VAL v4; pilots
128–143, 2026-12-06):** (1) Stock wheel/disk/spindle GMTs copied
into the converted archive under stock names still failed vehgen
(`BMW_M3GTR_WHEEL_AL…`) until *every* texture they reference was
present: sequential errors `WHEEL_AL` → `TREAD` → `DISC_5` cleared
only after adding WHEEL00/01/02 + 2DWHEEL00–02.DDS (WHEELS.gtr) and
EMAP_TYRE/EMAP_ALUMINIUM/EMAP_RIM + TREAD*.DDS (STEX.GTR). Copying
the full WHEELS+STEX member sets (162 members) made vehgen pass
for tires/spindles/steering/hood/bumper/mirrors. (2) Pilot123's
template cave had clobbered the VirtualQuery-probe cave at
`0x557b1e` (sole caller site `0x62c259` in `0x62c060`); the restored
probe faults because Wine `VirtualQuery(0,…)` returns nonzero.
Replaced by VAL v4 at `0x66af68` (32B): stack-buffer
`VirtualQuery` + `Protect & 0xcc` writable check, substitute =
caller's stack scratch; site cave (20B) saves/restores `ecx`/`edx`
around the call. The `fstpl` site then passes. (3) Crash moved to
the `0x62e7d0` manager loop (object #11, `ebp=0xfff80000`): arrays
`[obj+0x22c/+0x244]` for objects whose instances never register
remain garbage/NaN. (4) DEBRIS5–8 register with original GMTs;
DEBRIS0–4 light GMTs and BACKFIRE (`LOLA_BACKFIRE`) do not—their
texture records use sig `(0x18,-1,2,2)` vs GTR2 `(0x20014,6,g,c)`
with split texture names and no full second name field;
full-name field rewrite alone does not fix registration.
Sandbox workaround: DEBRIS0–4/BACKFIRE/MOTEC re-commented (MOTEC
GMT was never packaged by the converter). Open converter work:
package split-name-reconstructed textures, rebuild non-GTR2
texture records, package MOTEC GMT.

**Addendum 23 (stub-instance experiment, pilots 119–127, 2026-12-06):**
Setup440 entry objects (`0x946868` stride `0x500`) are filled with
quiet-NaN doubles (`0x00000000/0xfff80000` pairs) in converted vs
real float data in stock — uninitialized wheel/corner transforms
(their `.cas` instances are bypassed). Experiments: (1) template
copy cave at Setup440 entry (stock object bytes embedded in
`.rsrc` padding) — crashed at `0x43e252` because the cave clobbered
`ecx` (movsl counter) and because stock pointer fields dangle in
converted heap; abandoned. (2) Un-bypassing LFTIRE with original
GMTs: vehgen `WHEEL_STYLE1` global-material error + crash
`0x5d53e1`. (3) Stubbing all 46 bypassed GMTs to BODY_A clone
data: objects partially populate (floats appear) but crash
downstream (`0x450287` garbage mgr field; then null virtual call
at `0x62e818`, guarded — next null call follows). The NaN-fill
writer was not found via the NaN constant (`0x6b8580` is an SSE
math constant, not a fill loop). Sandbox restored to bypassed
state. The remaining lever is valid GMT registration for
wheel-family materials (vehgen instancing, Addenda 10–11) or a
stub GMT whose *transforms* are correct (BODY clone transforms
are wrong for wheels).

**Addendum 21 (convergence-loop cap; stock DRIVE baseline, pilots
111–115, 2026-12-06):** the `0x458051` loop in the `0x458xxx`
caller is a numeric convergence iteration (tail at `0x45819a`
compares `[esp+0x70]` vs the iterate; exit to `0x4581af` on
convergence) that never converges on substituted-object fields.
Capped at the back-edge `0x4581aa` with a byte counter on the
pre-loop slot `[esp+0x4c]` (exit on wrap, ≤256 iterations; cave
reuses the dead `0x409750` slot, 16 bytes exactly). With the cap,
setup progresses into further subsystems (`0x62e858`, `0x43e4e4`
samples) but still spins roaming setup math with frozen trace —
outer loops over garbage counts remain. Baseline established:
stock DRIVE entry **succeeds** on the pilot29-backup exe (cockpit
screenshot) but also spins on the fully-guarded exe — comparisons
must use identical exe versions. Field writer for Setup440
objects' `+0x110` is the copy routine at `0x447c00` (watchpoint,
stock): `rep movsl` obj+0x3b0→+0x3d0 plus double copies, called
via `0x447b80`/`0x447dc0`; in converted it runs with `ecx`=mgr
global (fields zero) thousands of times. `vehgen.scn` is not
regenerated on stock monitor/DRIVE after Temp clear (generation
trigger still unidentified).

**Addendum 21 (Setup440 internal loops, pilots 104–117, 2026-12-06):**
gdb field logging at the `0x585cab` creation store shows
`0x402c90`-returned object fields **bit-identical** stock vs
converted per vehicle (`f240/f244/f22c` float patterns match) —
object creation is healthy; `+0x240` etc. are float matrix data,
not counts (the `0x62c260` "garbage count" was a misreading: its
`ecx` is a *different* caller-passed object). The setup function
at `0x43e1e0` is called from exactly one site (`0x44e862`) in a
bounded 4-iteration loop over vehicle sub-objects at
`veh+0x2c8` stride `0x500` (the `0x946868` array in logs) — entry
hit once per vehicle in both runs. Its internal loops (sampled
heads `0x43f4f4` etc.) are cold; EIP samples concentrate in its
callee `0x43cb90` and vec helpers, i.e. the spin is Setup440's own
field-processing loops over converted vehicle fields (zero/
garbage), each bounded but very numerous. The remaining lever is
field validity of the vehicle sub-objects themselves (inputs from
converted `.hdc`/`.cas` data), not loop caps.

**Addendum 20 (field writer identified, pilots 111–113, 2026-12-06):**
gdb watchpoint on the Setup440 object field at `0x946978`
(`0x946868+0x110`) in a stock run: 328 hits, all from the field-copy
routine at `0x447c00` (`rep movsl` at `0x447c3a`, copying 8 dwords
obj+0x3b0 → obj+0x3d0, plus double field copies; `ecx=5` at hits).
The same field in converted reads 0 at Setup440 entry — the copy
routine (called via `0x447b80`/`0x447dc0` chain) either never runs
for converted objects or runs with a garbage `this`. Field-level
comparison at creation (`0x585cab` store): returned-object fields
are **bit-identical** stock vs converted (`f240/f244/f22c` float
patterns match per vehicle) — `+0x240` etc. are float matrix data,
not counts; the `0x62c260` tail "count" interpretation was wrong
(the loop compares `edx` against that float's bits as int). The
garbage `ecx` object at that tail (`0x7bf1d300`) is a *different*
object (caller-passed), identical in both runs during load.

**Addendum 19 (stock control + vehgen generation, pilots 99–106,
2026-12-06):** stock M3 GTR DRIVE transition **succeeds** with the
pilot29-backup exe (cockpit screenshot, driver arms/wheel/dash
rendered) but **spins** with the fully-guarded post85/post100 exe —
the guards are not inert on stock paths (zero substitutions change
loop advancement), so converted-car comparisons must use the same
exe for both sides. `vehgen.scn` files in the Wine Temp are only
generated occasionally (none regenerated on stock monitor load or
DRIVE in pilot106 after clearing Temp; last batch is from the
pilot41 era) — the stock-vs-converted scene diff needs a
generation trigger identified first (vehicle change in garage?).
Field comparison at `0x62c260` (pilot104/105): stock object
`ecx=0x16b6a70c count240=20 base244` valid, `edx` counting 20→0;
converted object `ecx=0x7bf1d300 count240=0x8fff…` garbage with
12.5k tail hits/25 s — but the *same* garbage object appears in
stock during load phase (pilot105, post100 exe: identical
`ecx/f240/f244/f22c` values), so garbage-count fields at that
stage are not converted-specific; converted differs in that the
caller loop re-enters the function indefinitely instead of
progressing (outer count/advance condition reads a field that
stock initializes during load and converted does not — the same
upstream initialization gap as `[veh+0x4444]`, one level up).

**Addendum 18 (cache field clarified; converted cache sets, pilots 99–100,
2026-12-06):** gdb tracing corrected the Addendum 16/17 field
arithmetic: inside `0x585c10` the cache field is at `esi+0x4444`
with `esi = veh+0x10`, i.e. `veh+0x4454` — not `veh+0x4444` (the
`0x591xxx` function's own field, a different dword). Stock timeline
(99k breakpoint hits at `0x585c16`): cache reads 0 at every entry
through monitor idle, then becomes nonzero during DRIVE setup via
the `0x585cab` store (402c90 return), and stock cockpit entry
succeeds (screenshot verified). Converted run: cache also becomes
nonzero (`0xa084c94`, 8719 hits) via the same `0x585c10` path — so
the `0x402c90` object creation itself works in converted; the spin
is downstream consumers reading garbage *fields* of the returned
object (built from converted vehicle matrices/counts). The
`0x591035` arg3 fix (pass `veh+0x3e64` instead of unset `edi`) and
restored original `0x591061` store are reapplied on the post85 exe
(sandbox state `post100`); the earlier scratch-object store is
superseded. Remaining spin loops iterate over garbage counts in
returned-object fields (`+0x240`/`+0x138` families); per-loop caps
are the current tool, upstream field-validity is the open question.

**Addendum 17 (spin localization negative, pilots 89–90, 2026-12-06):**
breakpoint sampling during the DRIVE spin exonerates the obvious
loop heads: `0x62c260` tail = 1 hit/14 s (`edx` is a stack value at
the hit, `lim=0`), `0x43cb90` entry = 1 hit/14 s (fallthrough
entries; return addresses vary `0x440865`/`0x4409b1`/`0x440bd4`),
`0x43f4f4` small loop = 0 hits/12 s. 16-sample EIP histogram roams
`0x43cc7a`–`0x43d608`, `0x62a2ff`–`0x62c12c`, `0x402f0d`, `0x5d1838`,
`0x6013e1`, `0x634333` with no dominant address — the spin is broad
setup traversal (many subsystems × garbage counts from substituted
objects), not one hot loop. Trace stays frozen at
`PlayerFile::Restart` (222 lines) for 4+ minutes at ~99% CPU with
no dump. Next lever is upstream (why `0x402c90`'s object argument
is null for converted cars — `[vehicle+0x4444]` initialization
during `.cas` load), not more per-loop caps.

**Addendum 16 (cache-poisoning fix + cave logic bug, 2026-12-06):**
the `0x591055` substitution (`edi := ebx` when `0x402c90` returns
null) poisons the `[vehicle+0x4444]` cache that `0x585c10` returns
to every consumer — subsequent setup code treats the borrowed vec
pointer as an object (float fields at `+0x110/+0x114`, garbage
counts). Fixed at the store site `0x591061`: the cache now stores a
zeroed scratch object at `0x6fc400` (`.data` BSS padding) instead of
`edi` (15-byte cave, site jmp overwrites only the 6-byte store);
verified live (`[veh+0x4444] == 0x6fc400`). Consumers then read
zero fields (counts 0 → loops exit; pointers 0 → VAL substitutes).
Also found by byte-audit: the `0x58a460` cave (v3) never had a
lower-bound check — its first compare is `0x80000000` with the
`jb` path falling through to "ok", so `ecx=0` passed straight to
the `flds` fault. Rewritten compactly via two VAL calls (31 bytes,
in the same 72-byte slot; VAL v3 uses only `eax`, so `ecx` survives
the second call). Pilot88: monitor loads, DRIVE spins ~99% CPU
roaming `0x43xxxx`/`0x62xxxx` setup math (EIP samples `0x43d4f9`,
`0x402f0d`, `0x62b9a2`; trace frozen, no dump) — remaining outer
loops over substituted-object counts are the open target; the
`0x585cab` store inside `0x585c10` may re-poison the cache when
`0x402c90` returns garbage (guard when observed).

**Addendum 15 (62c2xx setup loop series + VAL v3, 2026-12-06):**
after the `0x4021a4` cap, monitor-load setup reaches the `0x62c2xx`
accumulation loop (byte-offset `esi`, stride `0x58`, tail count
`edx` vs `[ecx+0x240]`; `ecx` is the garbage `0x402c90`-cache object
from Addendum 13). Faults in sequence, each guarded: head check
`0x62c198` in-place capped (`cmp $0x10000,%esi; jae` — same 12
bytes, no cave needed); tail check `0x62c260` in-place capped
(`cmp $1,%edx`, the loop back-edge — the head check alone never
fires because the tail jumps to `0x62c1aa`, past it); index read
`0x62c227` clamped (`and $0xffff,%eax` cave at `0x62c221`); value
read `0x62c22a` (`fsubrl (%eax,%edi,8)`) — VAL-passed garbage
pointers (`0x3fe83fe4`) faulted on unmapped heap holes, and small
integers (`0x14`) passed VAL v2, so VAL is now v3: nonzero,
`>=0x10000`, `<0x20000000` (alignment check dropped to fit the
27-byte slot; in-place upgrade). The store at `0x62c25d`
(`fstpl (%eax)`) cannot use the `.text` substitute (RX pages fault
on write at `Z+edi*8` past `.text` end) — guarded with a
`VirtualQuery` probe cave (IAT `0x66b0b4`, buffer `0x6fbff0`,
skip store when return==0). Lessons: `VirtualQuery` clobbers
`edx` (caller-saved) — save the pointer on the stack across the
call, not in a register; the MBI buffer at `0x6fbff0` shares the
`0x4021a4` counter dword, so each probe overwrites it with the
region BaseAddress (cap then trips immediately — benign here but
order-dependent); `VirtualQuery` return!=0 does not imply writable
(`MEM_FREE` regions query successfully — a `Protect` check via
`cmpb $1, buf+20` was designed but did not fit the 34-byte slot;
return-check-only cave is flown). Current state (pilot85): monitor
loads, DRIVE transition spins ~99% CPU in the `0x62xxxx`/`0x43xxxx`
setup math (EIP samples roam `0x43c184`–`0x43d608`, `0x62a2ff`,
`0x633309`; trace frozen at `PlayerFile::Restart`; no dump) —
suspect outer loops over garbage counts from substituted objects.
Cave space is fully exhausted; remaining guards must be in-place
operand patches (as at `0x62c198`/`0x62c260`) or slot reuse.

**Addendum 14 (shared tails, loop cap, setup spin, 2026-12-06):**
three findings from pilots 56–65. (1) *Shared-tail bypasses:* several
guarded blocks are also entered by jumps from other functions that
skip the load guards — e.g. `jle` at `0x58a783` lands directly on
`0x58a7cd` (the `flds 0x94(%esi)` tail of the `0x58a7a0` function),
and `0x45045c`'s `fldz` fallback does not repair `ecx` for the
downstream `flds 0x9c(%ecx)` at `0x45046d`. Guards must sit at the
common tail/site (`0x58a7cd`, `0x45046d`, `0x55b711` — the latter
proves the pattern: with only the load-site guard at `0x55b705` the
crash persisted with `ecx=eax=0`; the site guard at `0x55b711`
cleared it). Rel8/rel32/jcc32 target scans into a block are now
part of the guard workflow. (2) *Inner list-walk cycle:* the walk at
`0x4021a4` (`esi=[edi+0x110]`, backlink `[esi+0x114]==edi`) cycles
forever on converted cars because the `0x402c90`-returned object's
`+0x110` chain self-references; process spins at 99% CPU in the
`0x582030` callee with trace frozen. Capped with a global counter
(`0x6fbff0`, `.data` padding): init cave at `0x402196`, inc/check
cave at `0x4021a4` (cap `0x10000` → exit inner loop to `0x402326`).
Frame-accounting lesson: the entry `push eax` is cleaned by the
callee (`ret $4`), so the return address sits at loop-head
`[esp+0x30]` — a stack counter there produced `EIP=0x1`; all other
frame locals are per-iteration temps, hence the global counter.
Cave space is now exhausted in the usual padding pools; later
guards reuse/extend existing cave slots in place (verified CC
padding after the `0x402196` cave; absolute-addressing short
encodings fit the old `0x4021a4` cave's 27 bytes exactly).
(3) *Next spin:* with the walk capped (counter reads 1, walk exits),
monitor-load setup proceeds into the `0x440xxx` setup function
(~0x900-byte frame, repeated `0x43cb90` FP-math calls; EIP samples
`0x43c184`–`0x43d608`, `0x632f68`) and spins there (trace frozen at
`PlayerFile::Restart`, no dump). Suspect: a caller loop count from
a substituted/garbage object, analogous to the capped walk. Also
recorded: `0x585c10` returns `[vehicle+0x4444]` (the cached
`0x402c90` result, written back at `0x591061`/`0x585cab`) — the
pilot29-era `edi:=ebx` substitution at `0x591055` therefore poisons
`+0x4444` with a vec pointer that later consumers treat as an
object; replacing that substitution with a zeroed scratch object
is an open improvement.

**Addendum 13 (DRIVE-transition crash chain, sandbox guards, 2026-12-06):**
with the sandbox `.cas` bypasses + patched `.hdc` (Addendum 12) the
monitor loads; clicking DRIVE then crashes sequentially, each sandbox
exe guard moving the fault forward (order varies run-to-run). Sites,
all with the converted vehicle object incompletely registered:
(1) monitor slot loop `0x51d61d` — null first field of a 100-byte-stride
slot array; guarded (skip null entry). (2) Vec helper `0x5a0600` null
`this`; guarded at entry (`ret $4`). (3) Vec3-subtract `0x405610`:
arg3 is `edi+4` where `edi` is the return of lookup `0x402c90` = 0
(its object arg is null) — fixed caller-side at `0x591055`
(`edi := ebx`, the lookup's arg1 vec) plus entry validation;
downstream dot helper `0x405640` faults from the same `edi=0`.
(4) `0x42a55d`/`0x42a563`: `vehicle+0x4ee0[0]` (pointer array,
zero-initialized by the sole store at `0x420e62`) is null →
`flds 0x1c(%edx)`; guarded with `fldz` fallback. (5) Vehicle
sub-object at `vehicle+0x3e64` (returned by `0x585c10`) holds float
bits at `+0x110`/`+0x114` (`0xbe2f1004`, `0x3fcccccd`=0.9f) where
consumers expect pointers; guarded consumers: `0x58a460`,
`0x5359e6`, `0x58a7bd`, `0x55b705`. Suspect writers (unproven):
indexed float store at `0x58904b` (`vehicle+0x3f74 + rand*0xfc`)
overwriting pointer slots, or the attachment init at `0x51b1cd`
(`mov %ebp,0x3f78(%esi)`, name-lookup fills at `0x516cc5`) never
running for converted cars. (6) `0x5097f3`: `cmp %ebx,0x130(%edi)`
with `edi=[eax+0x4454]=0` on the branch where `[eax+0x39e4]!=0`
skips the registering call `0x4494c0` (global `0x9465a0`) — guarded
treat-as-equal. (7) `0x450281`: `[mgr+0xc8]` (mgr `0x9465a0`) is 0 →
`flds 0x98(%ebx)`; guarded by substituting a zero-object pointer
(base adjusted so `+0x98..+0xb0` reads land in zero padding) —
note later reads of other pointer fields from the substitute
(`+0x110`) yield code/padding bytes, hence (8). (8) `0x450424` block:
`ecx` garbage (`0x75c98503`, NaN `0x7fc00000`) dereferenced at
`0x45045c`/`0x45046d`/`0x45047e` — `ecx` sanitized once at `0x450424`
via the shared validator (below); `0x45045c` also individually
guarded. Shared validator stub (sandbox exe `.text` padding,
`0x66af68`): input `eax`, returns value or pointer to a zero buffer
(`0x66af4d` region) when null, misaligned, or `>= 0x40000000`
(v2; v1's sign-bit check passed NaN bits `0x7fc00000`). Two guard
bugs were found and fixed in-session: a rel8 displacement patch
overwrote a `jne` opcode (fault at stub+11), and an `fstps`/`flds`
opcode mixup (`d9 5c` vs `d9 44`) invalidated one pilot run.
Latest state (pilot55): monitor reached, then crash at `0x55b711`
with `esi` itself garbage (`0xf9e4bb4`) and `ecx=eax=0` despite the
intact `0x55b705` cave + validator (only rel32 entry to `0x55b711`
is the cave's jump-back; a rel8 jump into the block or thread
context difference — fault tid 288 vs main 284 — is suspected;
dump was deleted after a regs-only scan, preserve full dump next
time). Also observed: click sequences can desync onto the SUMMARY
screen (CONTINUE sometimes needs a second click), and setup logs
`tire_manager 1172: Non-existent tire brand ""` x4 (brand empty at
that stage despite `TireBrand=2008_Yokohama_RWD` in the `.hdc`).
Guards are sandbox-exe-only and substitute zeros/no-ops (semantics
unverified); inventory in `docs/gtr2-runtime-setup.md`.

**Addendum 12 (converted-car inventory diffs, 2026-12-06):** section/key
inventories of `.sp` and `.car` are **identical** between the converted
BMW 320si and stock BMW M3 GTR. The `.hdc` differs: `SpringMult` per
corner exists only as the Race07 comment `//SpringMult=0.94` (the
parser ignores it; earlier existence checks were fooled by the
comment), and `[SUSPENSION] AllowNoAntiSway` + `RearAntiSwayRate` and
`[DIFFUSER] DiffuserRake/DiffuserLimits/DiffuserStall` are absent.
`GEAR6SETTING` absence is correct (`ForwardGears=5`; the stock
reference is a 6-speed). Sandbox `.hdc` patched 2026-12-06
(`SpringMult=0.94` uncommented per corner, `AllowNoAntiSway=1`,
`RearAntiSwayRate=(0.0, 0.0)`, stock-neutral diffuser values);
porting these defaults into `race07_vehicle_to_gtr2.py` is pending.

**Addendum 11 (registration/query side, corrected, 2026-12-06):**
`0x5e67f0` is a list duplicate-search, not a registrar: it probes
`this+0x24` via `0x5e7a30(list, arg2)`, iterates with `0x48b0b0`, and
matches when `(entry_word0 & arg3)==0` and the strings at `+4` are
equal (2-byte-stride compare); nonzero return = duplicate found
(serializer frees the copy at `0x5e783e`), zero = proceed (sets bit0
of the material word0). Before it, the serializer calls
`0x5e6210(manager, material, &local)`, which builds a 4-char ID
string (hash/time/rand via `0x63cf16`/`0x63cf28`, chars clamped
`0x30..0x7e`) copied into `material+0x44` by `0x63b920`. Query side
(`0x5ea6xx` loop over `[ebx+0x16c]`, stride `0x6c`): material object
at `entry+4`, getter `0x5e55e0(obj, 0x63, &local)`; failure prints
`Error loading global material %s` with the entry name at `+8`;
neighboring strings are `Material global/local mismatch.` and
`Ghost material global/local mismatch.`, plus `Could not find
shader %s for mesh %s`. A GMT material-lib **include** mechanism
exists in wrapper `0x5e7f60` (`this+0x168` count, `+0x16c` array;
args include-name at `[ebp+0x14]`, has-include byte at `[ebp+0x18]`;
errors `Invalid material lib for GMT include file %s.` /
`Error opening GMT include file %s.`), but the GMT-load caller at
`0x60c52a` passes include=0 — whether stock vehicle scenes load a
shared lib that registers wheel/RPM templates is untested.
Instancing flow refined: virtual `[ebx]+0x278` fetch (buffer, `edi`)
→ template `[esi+0x58]`; selector 2 written to `[esi+4]+0xfc` when
`[ebx+0x78]!=0x101`; if template==`edi`, its name (getter
`0x5e55e0(obj,1)`) is `strcmp`ed against `L0NOLIGHTING` to choose
`L0DIFFUSET0` vs `L0BUMPT0` for a second fetch; both paths converge
on `0x5fa040(template, 0)` at `0x616102`, null → abort `0x6161c6`,
then getters `0x5e53c0`/`0x5e5450` with arg `0x63`.

**Addendum 10 (vehgen material rejection — record-level exonerations,
2026-12-06):** a sequential parser using the serializer consumption
model parses converted and stock GMT material tails exactly and
resyncs every record; RPMLIGHT1 (gate=2, count=2, stride 192,
record 1164) is stride-consistent — the earlier RPMLIGHT
stride-desync suspect (Addendum 4, texture-loop) is refuted for
this material. Full header-word diffs (22 words @ record+64..+151,
stage tails, mid24): converted `HUBS_SPINDLES` vs converted
`WC_TEAM_BODY` are **identical** in every compared word; converted
RPMLIGHT1 vs stock RPMLIGHT1 differ only in hdr0 bit16, hdr words
@120/@124 (0 vs 1.0f), @132 (2 vs 5), @136 (2 vs 6), while their
texture sigs are identical `(0,1,2,2)`. Sandbox A/B tests that did
**not** change the vehgen/tmpvehicle global-material errors
(`RPMLIGHT1`, `BMW_320SI_WHEEL_STYLE1`): transplanting the stock
RPMLIGHT header words; rebuilding every gate>1 texture record in
gate=1 layout (119 records, all wheel/steering/light GMTs);
clearing mesh-record word1 bit29 (`0x20004011`->`0x4011`, 101
records; all converted GMTs have it, no stock GMT does); setting
GMT flags to `0x4000000` (76 files); adding missing texture
members. Texture audit: 32 texture refs, only 5 missing under
candidate forms (stem, stem+`.DDS`, stem+`00.DDS`, `00001_`-prefixed):
`BMW_320SI_WHEEL_STYLE1` (only `00016_`/`00017_` `STYLE100+`
present), `MOTEC_LED_RED` (absent; stock has
`MAGNETTI_MT940_REDLIGHT00.DDS`), `BMW_320SI_LIGHTS`, plus global/
pseudo `MATH` and `BFA`. MAS member types already match stock
(GMT=17, DDS=55) and the `.cas` steering block matches stock form.
Conclusion: rejection is instancing/registration *context*
(template manager/fetch above), not the record/file bytes tested.

**Addendum 9 (registration/instancing):** after the texture loop the
serializer calls `0x5e67f0(file, material, 0, arg)`; nonzero return
frees the material unregistered (later registry-by-name lookup then
fails with `Error loading global material`). That function
normalizes the name (per-char transform via `0x63db7c`, 0x400 cap)
and lookups via `0x5e4fd0`. Instancing getters `0x5e53c0`/`0x5e5450`
share selector field `+0xfc` (arg `0x63` = use selector) choosing
fields `+0x108/+0x214/+0x320` (getter2 `+0x10c/+0x218/+0x324`),
filled from file words at serializer offsets 144/408/672; lookup
`0x5e5260` returns `textures[index]` from array at `+0x104` bounded
by count at `+0x100`. Header bit5 (`0x20` of the word at file +64)
gates setter `0x5e5790(obj,2,255)` (=1.0f into field `+0x54`) during
serialization. Bar lookup `0x442d80` writes zero vectors on miss
(deterministic), so the inertia crash is a registration/lookup
failure upstream, not garbage memory.

**Addendum 5 (gate normalization tested):** rebuilding every
gate=2/gate=6 texture record in gate=1 layout (172-byte records,
blob dropped) still fails instancing with the clean
`Error loading global material` (no throw) — so the template
lookup key is not the gate word. The serializer consumption model
is otherwise exact (flag=0 sums to the texture-count offset; all
rim gate/count pairs sane in-file). Next RE target: the template-id
computation in getter `0x5e53c0` (selector at runtime `+0xfc`
chooses fields `+0x108`/`+0x218`/`+0x324`) and lookup `0x5e5260`.

**Addendum 4 (inertia lookup):** `0x443380` looks up `fl_steering`/
`fr_steering` via `0x442d80(this, key, default_float_by_value, out)` —
the third argument is the float at vehicle `+0x42c` passed *by value*,
not a pointer. On lookup failure the out-buffer is left unwritten
(stack garbage), which explains the nondeterministic inertia crash
(one run reached the monitor with garbage non-zero elements, most
crash at `0x4432b6` on a zero element). Stock-`.sp` swap and
`Front/RearTireCompoundSetting=1` do not change the outcome; the
lookup failing for converted cars points at `.sp` bar registration
(or the config store it queries) rather than `.hdc` values. Setup
parser sites map `CGRightSetting` +0xc44, `CGRearSetting` +0xc84,
`FrontTireCompoundSetting` +0xbc4, `RearTireCompoundSetting` +0xc04,
`FuelSetting` +0xd04.

**Addendum 4 (texture-loop consumption):** per-record serializer
consumption is `76 + (gate>1 ? 4 + count*4 + 8 : (bit18 ? 8 : 0)) +
96` bytes (name64 + w0/w1/gate + optional count/blob/words + common
tail incl. a second 64-byte name read), which matches file strides
exactly for gate=1 (172), gate=3 (196) and gate=6 (208). RPMLIGHT1-5
records use gate=2 with **1164-byte strides** — ~972 bytes/record more
than the serializer consumes, desyncing every subsequent read in that
GMT (garbage counts -> `bad_alloc` at `0x5e7671`). Converter fix
direction: rebuild gate=2 texture records in gate=1 layout (truncate
the inter-record padding, gate:=1) or re-author RPMLIGHT materials
from stock templates.

**Addendum 3 (serializer consumption):** flag=0 consumption sums
exactly to the texture-count offset (968) for stock/body/rim alike,
so no desync occurs in header/stage reads; all texture-record
gate/count pairs in the rim GMT file are sane. The `bad_alloc`
divergence is therefore in the texture loop's trailing reads
(post-blob fields at `0x5e7690`+) or in a later material's records.
RPMLIGHT1 texture records have 1164-byte strides (gate=2, count=2)
vs 208 (wheel, gate=6) / 196 (stock FL, gate=3) / 172 (gate=1) —
trailing-field consumption per gate value is the open question.
Instancing template ids come from getter `0x5e53c0`/`0x5e5450`
(selector at runtime `+0xfc` chooses fields `+0x108`/`+0x218`/
`+0x324`); header word bit5 (`0x20` of the word at file +64) gates a
setter call `0x5e5790` during serialization.

**Addendum (material tiers, verified live):** the three getters select
per-quality-tier (start,count) ranges over the material's texture-entry
array (entry stride `0x1e4`, name at entry+0x0c; array count at
object+0x100 = sum of tier counts; bounds-checked accessor `0x5e5260`
returns null for index > count). Serializer `0x5e7350` file order per
record: name@+0x00(64), flags@+0x40, vec16s, +0xec/+0xf0, float,
tier1(start,count)@+0x90/+0x94, tier1 shader string@+0x98(64), 8×24
table, tier2@+0x198/+0x19c, tier2 shader@+0x1a0(64), 8×24, tier3@
+0x2a0/+0x2a4, tier3 shader@+0x2a8(64), 8×24, 32B, stage-array count,
texture records. (The parser's stage0/stage1 "tail_u32_64/65" are
exactly tier2/tier3 start/count — not stage types.) Stock records are
contiguous (tier2_start=tier1_start+tier1_count, tier3 likewise);
rF1-authored `WC_TEAM_BODY` (t1=(0,1), t2=(3,1), t3=(4,3), 5 entries)
is not, so tier3 instancing indices 5,6 return null and crash at
`0x61615c`. Converter fix: `gmt_layout.normalize_material_tiers`
rewrites starts contiguously (+flags bit 0x40 when tier3 present);
sandbox-verified: converted BMW body renders fully textured in
SHOWROOM. Vehgen token filter (`0x578xxx`): lines are commented unless
mode matches — NOTSPIN∈{0,5}, SPIN≠0, LOW=1, MED=2, HIGH=3, MAX=4,
EXPO=5 — SHOWROOM is mode 5, hence stock `<EXPO>` showroom body lines.

**Addendum:** the `Error loading global material` path
(`O_BaseGz.cpp:8759`, xref `0x5ea6e9`) is a registry lookup by name
(`0x5e55e0`) that runs *after* instancing (`0x61615c` family), which
copies stage fields into a global-material object obtained from a
manager by a template id computed at `0x5e53c0`; that lookup returns
null for wheel/brakelight/RPMLIGHT/helmet combos. The tire-instance
throw is `std::bad_alloc` (RTTI type name recovered from the
minidump) from a `count*4` allocation at `0x5e7671` in the GMT
serializer (`0x5e7500` family), where the count comes from a mesh
object field (`[edi+0x4c]`) filled by earlier serializer reads —
isolation: rim GMTs active are required, mesh0-stripped still
throws, GMT flags bit26 (`0x4000000`, the stock 2.10 marker) makes no
difference. Disc-GMT copies of the
wheel material differ from rim copies only in offset-like words at
record offset 1136+. Open questions: how the template id is computed
from stage combo/header, where the serializer's count field diverges
for rim GMTs (layout/version dispatch), what the loader expects from
wheel-GMT mesh roles (stock wheels: 7 meshes/materials; Race07
rims: 2), and which `.hdc` fields feed the hdvehicle inertia matrix
at `0x443380`.

## 16. Converted Race07 car drives a full lap; texture-record families (2026-12-08)

**Result:** the converter-produced BMW 320si 2008 archive (no manual
MAS patches) loads in the pristine GTR2 client, enters a session,
exits the pits, and completes a lap (`LAP COMPLETE 0->1`, t≈268 s on
GP Hockenheim; cockpit + telemetry evidence in
`${TMPDIR:-/tmp}/opencode/gtr2_bmw_evidence/`). Client loading of converted
Race07 GMTs required fixing three texture-record issues beyond §15:

- **Split texture-name fields have two loader behaviors.** Race07 GMTs
  store some texture names as `BASE\0DIGIT.EXT` inside 64-byte name
  fields. In standard texture records (params signature `0x20014`/6 at
  name+64, e.g. wheel STYLE1, and the `0`/1 family, e.g. MOTEC_LED_RED)
  the loader reconstructs the name with its `"%s%.2d%s"` counter
  construction (`STYLE102.DDS`, `MOTEC_LED_RED01.BMP`) and split fields
  load fine. In the alternate record family (params signature
  `24`/`0xFFFFFFFF`, e.g. backfire/headlight/brakelight glow materials)
  the loader reads only the pre-NUL basename and material registration
  fails (`Error loading global material LOLA_BACKFIRE` /
  `HEADLIGHT_BMW_320SI` at `vehgfx.cpp:2642`, then the `SLOT000`
  null-instance crash). Converter fix: join split fields
  (`BASE\0D.EXT` → `BASED.EXT`, length-preserving) **only** for the
  `24`/`0xFFFFFFFF` family (`_join_split_texture_fields`); joining
  standard-family fields breaks their counter construction
  (`MOTEC_LED_RED1.BMP` exact lookup misses).
- **Alternate-family gate words must be 1.** Those records carry
  params[2]=2 (head/brake lights) or 16 (backfire); normalization to 1
  (blob count params[3] untouched) lets the materials register
  (client-verified one material at a time: RPMLIGHT1 → LOLA_BACKFIRE →
  HEADLIGHT_BMW_320SI → session entry). Implemented in
  `_fix_gmt_texture_params` alongside the standard-family 6→3 rule.
- **Constructed texture names must exist in the car archive.** For
  every split/joinable texture field the loader may ask for the
  concatenated name, the `"%02d"` form, and the bare basename; corpus
  files exist under only one convention (often car-number-prefixed,
  e.g. `00016_..._STYLE102.dds`). The converter now packs every
  resolvable constructed candidate and aliases unresolved sibling
  forms to a resolved form's data (sandbox MAS carried exactly these
  alias copies: `BFA3.DDS`, `BMW_320si_LIGHTS1.DDS`,
  `BMW_320si_WHEEL_STYLE1/12.DDS`). Car-number-prefixed DDS files also
  register their unprefixed alias on packing.

**2026-12-30 Honda three-digit split limit.** The WTCC_2006 Honda LF
spindle GMT has a standard-family `(0x20014, 6, 6, 6)` record at
decrypted offset 6776 with `HONDA_ACCORD_WHEEL_STYLE1\0102.DDS` in its
64-byte name field. One-root converted output preserves that field and
the selected local archive contains `...STYLE102.dds`. The current
offline auditor concatenates the field into `...STYLE1102.DDS` and
reports a miss. The client lookup for this *three-digit* suffix was
not observed; the one-digit loader behavior above does not establish
it. Keep the miss conservative until a controlled lookup test. Exact
field hex, hashes, control record and package counts are in
`../gtr2-project-archive/conversion-reports/vehicles/race07-selected-material.6Qf576/honda-split-lookup-discriminator.json`.

**Layout trap (not a converter bug):** the sandbox PLR loaded
`NTHockenheim.TRK` while the driver followed `GPHockenheim.AIW`; the
GP line crosses an NT tyre wall at (366,185), producing a
deterministic crash there. PLR `Track File`/`AI Database File` and the
driver's `--aiw` must name the same layout.

## 17. GTR2 runtime GMT/HAT reverse engineering (2026-12-16)

Detailed addresses, structs, call chains, minidump methodology and open
questions are in the indexed topic
[`knowledge/topics/gtr2-runtime-re.md`](../knowledge/topics/gtr2-runtime-re.md).
Key verified results: PE loaded base varies per run (report PE VA/RVA and
module-base delta); GMT header has four `(count, offset)` pairs at file
`0x16c..0x18c` (mesh table, 36-byte Table A triangles, 16-byte Table B
plane/normal records, vertex-data base); wrong Table A pair makes fixup
`0x5e9ab0` rewrite the mesh-entry array in 0x24-byte strides and corrupt
entries (`ROAD01` `+0x08` pointer crash in uploader `0x6110b0`); Table A
missing makes `SpecialFX::Init` (`0x45e6d0` -> `0x45dfd0`) build a 0-record
`UserData/Log/HAT/<stem>.hat` then crash at `0x45c793` in the 33x33 HAT grid
sampler `0x45d8a0`/`0x45c710`. Table A record formulas and accessor addresses
(`0x5e7fd0`, `0x5e9640`, `0x5e9740`, `0x5e9820`, `0x6011f0`, `0x609a10`) are
documented in the topic.

**2026-12-16 N35 resolution (skybox hierarchy):** the converted-track black
3D frame was caused by the GSC/rFactor `skyboxi Render=False -> CLOUDS -> Sky`
hierarchy being invalid in GTR2. Normalizing it to stock GTR2 `skyboxi`
(`day/night/sunrise/sunset/sun/moon/dayR/nightR/sunriseR/sunsetR`) +
`MASFile=skies_north.gtr` fixed the frame (97.4% non-black / 22,405 colors vs
28.6%/11,903) and cell-3 drive telemetry; permanent fix
`track_to_gtr2._normalize_track_skybox` (v5 regen TRK byte-identical to tested
variant `e533ea94...`). Details in `knowledge/topics/gtr2-runtime-re.md`.

**2026-12-16 converted-track v4 verification:** generating the four header
pairs and 36-byte Table A records makes GTR2 rebuild a valid Velopark HAT from
the converted GMTs (`1,967,796`-byte gzip / `2,721,718`-byte body, counts
`(48241, 63713, 29757)`, `validate_hat()` clean) and enter the session
(`SpecialFX::Init -> Game::Restart -> PlayerFile::Restart`); automated drive
telemetry shows gear `0->1`, ~165 m movement, max 8.13 m/s, 0 minidumps.
**Residual:** the Wine/DXVK 3D frame is black (2D HUD/PIT OUT still draw; stale
GRID pixels visible through the windshield with TRK `Clear=False`, all-black
with `Clear=True`); GSC GDB `*RGB`->`*Colour`/TestDay/`NorthDir` fixes and
removing TRK `FDirect01` did not restore it — see `docs/negative-results-index.md`
§11 and `knowledge/topics/gtr2-runtime-re.md`.

**Track material disambiguation evidence:** the static/Moveable/Change=False
material clutter is resolved offline by `track_to_gtr2._disambiguate_track_materials`
(group suffix `_m`/`_nc`, variant `_v2...`). Stock GTR2 control: 34 TRKs,
26,604 top-level instances excluding `skyboxi`; 1,667 moveable-only, 321
`Change=False`-only and 23,937 static-only mesh-name groups, with **0 meshes
shared** across static/moveable, static/Change=False, or moveable/Change=False.
The overlap precedence (static wins over moveable; moveable wins over
Change=False) therefore never fires on stock content; the renamed Velopark v4
package (5 group + 15 variant renames) loaded through session init with no
`Material global/local mismatch` trace error (per-class isolation not run).

**2026-12-16 pit-spot assignment debugger (`0x403620`/`0x4031a0`, GTR2.exe
SHA-256 `0d355d...`):** standalone Wine 11.22 new-WoW64 relocates PE32 image
at randomized base (delta per run; don't hardcode); breakpoints at
`delta+0x403620`/`delta+0x42a1ea` showed player team index 51 resolves PITS
record PitPos `(12.165,-0.046,-114.202)` but waypoint array (`this+0x138`
count 745, base `this+0x13c`, stride 0x140, filter id at `+0x130`, pos at
`+0x98/+0x9c/+0xa0`) has no branch id 157 (Velopark AIW max 122), so nearest
search `0x4031a0` returns 0; static team0 id106 returns nonzero. Root class:
missing companion branch-157 waypoint, not GDB key. Full record in
`knowledge/topics/gtr2-runtime-re.md` (review section).

**2026-12-16 sentinel waypoint census (review):** across 34 stock
GTR2 AIWs, 27 have one wp_branchID=157 waypoint (base pitbox branch 106), 6
have one branch165 (base 114: Hockenheim x3, Imola, Monza 3/4), 1 special
JNMonza none; sentinel branch = nearest TeamIndex0 pitbox branch + 51.
Position x/z exact TeamIndex51 PitPos, y +~0.05; perp/width/dwidth zero;
WP_PTRS=(P,S,E,branch) self-index field2, parent P branch1 back-ref 33/33,
exit E branch1 nearest/nearest+1. `track_to_gtr2._normalize_aiw_sentinel_waypoint`
appends cloned branch157 waypoint; runtime attempt3 warning count 0 (was 1).
Details in `knowledge/topics/gtr2-runtime-re.md` / archive
`runtime-evidence/velopark-pit-branch157-cell10-20261216/branch157_stock_census.json`.

**2026-12-16 review edge behavior:** sentinel waypoint synthesis base
candidate requires branch>=106 waypoint within 1.0 m x/z of TeamIndex0
PitPos (34/34 stock nearest TeamIndex0 pitbox waypoint x/z distance =
0.0000 m; 1.0 m gate conservative); no candidate -> explicit no-op byte-identical AIW (no fallback).
JNMonza special base114 matches exactly -> converter would emit branch165
(stock special lacks near-sentinel; unvalidated).

## 2026-12-18 material texture-record closure and GSC stage-2 compatibility (2026-12-18)

- **Active texture-record parsing:** new-layout GMT material texture records
  start at material +0x3cc after the u32 texture count at +0x3c8. Record
  length is 172 bytes for gate=1 and `172 + 4 + blob_count*4 + 8` when
  `params[2]` (gate) > 1, matching 100% of 5,436 CampoGrande/Velopark material
  records. Texture names are C strings ending at the first NUL; GSC/Reiza
  writers can leave stale bytes after NUL when overwriting a shorter name
  (observed `MATH\0and_floor.dds`, `flagdi.dds\0S`, `cubemap_2.dds\0xtras.dds`)
  — those trailing bytes are **not** active texture references; `MATH` is a
  pseudo-texture slot and is ignored by image resolution. Only Race07's
  explicit `BASE\0DIGIT.EXT` split form is joined.
- **Formula Truck stage-2 compatibility:** the 15 stage-2 shader names absent
  from stock GTR2 + runtime-proven E5 Velopark are mapped conservatively to
  proven templates with matching tier/texture-slice shapes and semantic roles
  (`DIFFUSENOFOG -> L2DIFFUSET0`, `TREESHADERBB/ALT -> ADVANCEDTREESHADER`,
  `ADVANCEDNONLINEDROADSHADERV2 -> ADVANCEDNONLINEDROADSHADER`,
  `LINEDROADSHADERV2 -> LINEDROADSHADER`, `SIMPLEROADSHADERV2 ->
  SIMPLEROADSHADER`, `TERRAINV2BASIC -> L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0`,
  `RZTS_FLAGANIMATION/RZGRASSSPRITES/RZRUMBLESTRIP -> DIFFUSEAOBUMPALPHASPEC`,
  `DIFFUSEALPHAMASK -> DIFFUSEALPHASPEC`, `ADVANCEDROADSHADERV2 ->
  L2BUMPSPECMAPT0MULT1MULT2CUSTOM`, `L2BUMPCMAPADDALPHAREFLECTT0 ->
  L2BUMPSPECMAPT0`, `RZSHADOWSHADER/L2LIGHTFLAREHEADLIGHTS -> L2DIFFUSET0`).
  Only the exact 64-byte NUL-terminated shader field is patched
  (length-preserving, idempotent); map is in `gsc_stage_compat.py` with
  rationale/visual-fidelity caveats and proven-catalog membership assertions.
- **Full closure audit:** `track_package_report.audit_package(...,
  full_material_closure=True)` / `--full-material-closure` follows all TRK
  MeshFile refs (case-insensitive dedup), classifies shared stock skybox refs,
  scans every referenced package/content GMT's materials and active texture
  records, resolves against package/content loose files+archives+stock shared
  assets, and reports unresolved active textures + unproven stage-2 names with
  counts/samples. CampoGrande candidate (2026-12-18 rules): 996 referenced package
  GMTs +10 stock shared refs, 2,152 materials, 10,451/10,451 active texture
  refs resolved, 0 unresolved, 0 unproven stage-2 names, TRK `c24937fc...`
  unchanged. Evidence `../gtr2-project-archive/conversion-reports/tracks/
  g100_formula_truck_20261218/`. No runtime launch in this offline WU.


## 2026-12-18 offline crash triage — GTR2.exe monitor-slot null deref (2026-12-18; no runtime launch)

- **Target/dump:** GTR2.exe sha256 `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f` (PE imagebase 0x400000, size 0xba9000; loaded base 0x500000 -> delta +0x100000; RVA `0x11d61f`); archived minidump `runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/GTR2_1.1000-20261218-062333-212-216.dmp` read in place. Compact report `crash_triage/crash_report.json`.
- **Exception:** `0xc0000005` read at `0x54`, EIP runtime `0x61d61f` = static `0x51d61f`, RVA `0x11d61f`; regs EDI=`0x8046b0` (= runtime driver `0x8006a0` + `0x4010`), EDX=0, EAX=`0xa46868` (runtime global 0x946868), ESI=`0x120fbf0`, EBP=`0x801340`, ESP=`0x120fa2c`, ECX=`0x120fbc0`; stack return `0x4338d9` (call site 0x4338d4), then `0x4727fb` (state-5 update 0x4336f0).
- **Faulting loop:** `0x51d550` (session monitor 4-slot update) calls `0x51d070` and `0x51cfe0` (driver+0x3f54+idx*0xfc/+0x3f58 and global `0x946868+idx*0x500`), then iterates 4 slots at `[static-driver+0x4010]` stride `0xfc`: `0x51d61d mov edx,[edi]; 0x51d61f mov eax,[edx+0x54]`; then copies name/status from `edx->+0x54->{char* string at +0, byte type at +0x2c}`; output 4x0x64 records to UI callback 0x51cc80; asserts `invalid vector<T> subscript` (`0x66e9cc`). Caller `0x4338d4` is in state-5 session screen update `0x4336f0` after `0x51d4b0`; gated by `[0x947e48] != 0` at `0x4338bc`.
- **Memory:** active count `[0x6e0ca8]=1`; `[0x6fe28c]=[0x6fe284]=0x8006a0` (static 0x7006a0); driver name at +0x5538 `Ferrari 360 Modena`, team +0x5578 `JMB Racing`; `[driver+0x39e4]=0`; gate `[0x947e48]=0x1e9bad4c` nonzero; UI object `0x956960` (runtime 0xa56960) vector count 1. All four monitor-slot pointer words at `[driver+0x4010+i*0xfc]` (runtime 0x8046b0/0x8047ac/0x8048a8/0x8049a4) are **0**. Nearby 4x0xfc wheel/tire state records (source bases +0x3f14/+0x4010/+0x410c/+0x4208 in 0x5841f0/0x591250 copy loops; wheel names fl/fr/rl/rr_spindle at 0x5819..) contain valid nonzero floats (0x3fd4/0x40d0/0x41cc/0x42c8 = 1.0). 0x51cfe0 completed slot0 (EAX=0xa46868).
- **Null is expected elsewhere:** `0x4665f3/0x46661c` and `0x527d8a/0x527db5/0x527de0/0x527e0b` read the same slot pointers and explicitly `test`/`cmp` null before dereferencing; `0x51d550` has no null check. No direct store to displacement `0x4010` in GTR2.exe `.text` (only 6 raw occurrences: reads/lea/copy-source), so the pointer populator/writer and expected object type are an open static-RE blocker.
- **Open questions/hypotheses:** see `knowledge/topics/gtr2-runtime-re.md` 2026-12-18 section and `docs/negative-results-index.md`; no runtime/package/config/harness fix applied; no EXE null-guard patch (prohibited).

## 2026-12-18 full-corpus stage-shape classification and texture fallback provenance (2026-12-18; offline-only)

- **Material shape signature used for 2026-12-18:** per-level `(tail_u32_64, tail_u32_65)` pairs for stages 0/1/2 (parsed from each stage raw +256), active texture-record count, and per-record gate values from `gmt_format.material_texture_records` (gate>1 record stride preserved). A mapped shader field is patched only when this exact shape exists in the target shader template catalog; stage level restrictions (`levels`) prevent wrong-tier patches. `gsc_stage_compat` version `gsc-stage-compat-v2-20261218` contains 57 entries mapped to the 64-name proven stock-GTR2 + E5-Velopark catalog and 14 explicit residual names; all 71 source-scan unproven stage names are classified. 2026-12-18 also found stage-0/1 unproven names (`L0CMAPSPECT0`, `L0SPECULARMAPT0`, `L1BUMPT0XT1`, `L1CMAPSPECT0`, `L1CMAPLERPALPHAREFLECTT0`, `L1DIFFUSET0T1XT2`, `L2CMAPLERPALPHAREFLECTT0`) and proven-template stage templates can coexist with different stage-0/1 names; exact shape + level matching is required.
- **Residual shape families (no exact target-template shape in proven catalog):** 9-record terrain tails 1/1,2/7 (TERRAINV2E, TERRAINV2EUABC, TERRAINV2ROADVERGE, TERRAINV2MAPPEDVCABC/D, TERRAINV2ROCKROADVERGE), 11-record terrain tails 2/2,4/7 (TERRAINV2ALTERNATEMIX/TERRAINV2MAPPEDVC second variant), partial variants L0SPECULARMAPT0 12/10/7-rec, L2BUMPSPECMAPT0MULT1CUSTOM 11-rec 3/4,7/4, L2SPECULART0XT1 8-rec 2/4,6/2, SRPLL25SPECULARMAPT0 10-rec 2/4,6/4. Do not fabricate stage template names or map shape-mismatched records.
- **Texture fallback provenance:** active texture resolution prefers exact same-title source members (majority-hash SHA-256 recorded) then source counter-suffix aliases; source-absent names get length-preserving field remaps to existing package/content same-family textures with rationale + visual-fidelity caveat and no fabricated image bytes. 2026-12-18 resolver v2 adds `fencepole_s.dds`->`FENCEPOLE.DDS`, `rmbla_s.dds`->`RMBLA.DDS`, `pitexit_conc_arrow.dds`->`CONC_STRIPED.DDS`, `grass_multe.dds`->`GRASS_DIFFA.DDS`, `red-bricks.dds`->`REDBUILD_BRICKS.DDS`; 32 unique initially missing names across the 26 layouts all resolve (287,227/287,227 active texture refs). Full closure audit final: 26/26 TRK SHA match N37, closure-clean 2/26; evidence `../gtr2-project-archive/conversion-reports/tracks/formula_truck_track_closure_20261218/`. No runtime launch.

## N13/2026-12-18 TRK HATTarget/CollTarget layer flags and mesh-derived HAT overlay (2026-12-18; offline)

- **TRK mesh target flags:** GTR2 TRK `Instance` `MeshFile=` lines carry inline `HATTarget=True|False` and `CollTarget=True|False` flags; `media_tool.trk_mesh_target_flags()` parses them case-insensitively per mesh basename, counting instances and merging duplicate instances with any-True precedence (flags absent stay None; inline `//` comments ignored). Donington `4Donington.trk` has 698 mesh refs; 130 meshes carry HATTarget=True (568 false); archive has 746 GMTs, and layered filtering skipped 58 unreferenced +225 referenced false/false background GMTs among terrain material entries.
- **Overlay/tolerance semantics:** `terrain_layers_from_archive()` uses priority 2=HATTarget, 1=CollTarget (and not HATTarget), 0=unknown referenced; explicit false/false background and unreferenced GMTs excluded unless requested; `min_normal_up=0.5` + `min_projected_area=1e-4` reject steep/vertical and xz-projected sliver triangles; deterministic sorted archive-member/triangle order. `TerrainSampler` picks the highest available priority layer at a query point, clusters finite heights with gap > `cluster_tolerance` (2 m in overlay probe), chooses largest cluster and on ties the lower near-surface cluster, then median/min/max (`selection`); default `cluster_tolerance=0.0`/no priorities preserves legacy raw API. Median of even counts is averaged; hits/order finite/deterministic.
- **Measured Donington result:** baseline 412 GMTs/223,979 triangles vs layered 277/54,004 (priority 2=28,392,1=25,612; 58 unreferenced+225 background GMTs skipped); AIW 965/965 hits max error 2.730->0.133 m (median 0.100/p90 0.102); deterministic 20,000-polygon generation validate_hat+hat_safety clean (3,598 hits, 26 missing, 962,049 B; edge p50 10.99/p90 24.97/max 147.25 m; needle fraction 0.002/0 degenerate; template p90 ~21 m unchanged stock-HAT height discrepancy). Probe `../gtr2-project-archive/conversion-reports/tracks/hat_mesh_overlay_tolerance_20261218.json`. Runtime HAT loading remains unvalidated (N17/N18); AIW remains default, generation opt-in.

## 2026-12-18 N13 six-layout/multi-archive HAT source resolution and ablation findings (2026-12-18; offline)

- **Archive layout / TRK MASFile resolution:** `trk_archive_references()` returns ordered unique `MASFile=` basenames (comments stripped); `resolve_trk_local_archives()` resolves direct local `.gtr/.mas/.gtl` files case-insensitively in ordered search dirs, choosing first deterministic candidate and reporting `unresolved` (shared stock archives) and `ambiguous` candidates. All six GTR2 stock control layouts resolved local main+map archives in TRK order (`Donington.gtr`+`DoningtonMAP.GTR`; `Anderstorp.gtr`+`Anderstorpmap.gtr`; `SpaP1.GTR`+`Spa.gtr`+`SpaMAP.gtr`; `4Imol.gtr`+`4Imolmap.gtr`; `Monza.gtr`+`Monzamap.gtr`; `enna.gtr`+`ennamap.gtr`) with unresolved `Misc/TeamMaps/skies/GTR2logos` shared archives and no ambiguity; map archives have 0 `.gmt` entries. TRK inline flags cover all referenced meshes for all six (hat_none=0/coll_none=0; no fallback), with explicit false/false background 235-637 per layout; shared `day/dayr/moon/night/.../sunset*` skybox refs are the 9-10 missing referenced meshes not present locally. Spa `track36.gmt` appears in both `SpaP1.GTR` (first TRK archive) and `Spa.gtr`; multi-archive extraction selects first source and records the ignored duplicate; single-archive API preserved.
- **Shape-density/ablation summary:** raw vs priority-nofilter vs priority+filtered triangles per layout: Donington 223,979/103,137/54,004; Anderstorp 244,108/80,625/43,483; Spa 142,951/131,083/62,830; Imola 50,605/34,428/30,607; Monza 87,300/78,315/35,080; Enna 80,726/66,603/28,859. AIW coverage same for all variants (Spa 1 persistent missing; Enna 1158/1158); tolerance 0/0.5/2/5 m mixed (no effect 3 layouts, Monza max 5.186->0.120 m, Spa 2.253->4.410 m, Imola 2.337->4.573 m) -> keep 0 default explicit. Full rows/provenance in `../gtr2-project-archive/conversion-reports/tracks/hat_mesh_crosslayout_validation_20261218.json`.

## AIW waypoint field semantics (AIWhelp.txt, 2026-12-20)

Primary source: `../isimotor/guitarmaen-aiw-cam-editor-gtr2-qt/original-guitarmaen-aiw-cam-editor-main/AIWhelp.txt` (original Guitarmaen AIW/CAM editor help; answers recurring AIW-semantics questions).

- `wp_width=(w0,w1,w2,w3)`: w0/w1 = road left/right edges; w2/w3 = far (course) left/right edges (`w2>=w0`, `w3>=w1`).
- `wp_dwidth=(d0,d1,d2,d3)`: d0/d1 = distance the car may go left/right of the AIW line before trackside collision detection activates; d2/d3 = left/right edge-of-track adjustments for cut-track detection (0 = cut threshold at the track edge). Stock GTR2 satisfies `d0>=w2` and `d1>=w3` 668/668 (Anderstorp), equality 125/668; F1C/NT2004 72,723/72,723.
- `WP_PTRS=(A,B,C,D)`: main-track waypoint A=prev, B=next, C=-1, D=0. C is a branch target only at grid/pit/box transitions (stock Anderstorp C=-1 555/668). D is the waypoint class (0 track, 1 pit, 2..105 grid, >=106 pit box) and matches `wp_branchID`.
- `wp_score=(sector,distance)`: sector index and distance from lap start; `sector_1_length`/`sector_2_length` are distances from the start to the end of the first/second sector.
- `wp_event=(a,b,c)`: a = speed adjustment (1.000 = none); b/c special events; the only used form is `1,18` = slow-to-pit speed, placed just before the pit-entry waypoint.
- `wp_path=(dry,wet)`: lateral distance along `wp_perp` to the dry/wet line. `wp_galpha` = groove darkness (cosmetic); `wp_groove_lat` = groove lateral offset.
- `wp_bitfields`: 0 = regular AI-line waypoint, 1 = grid-spot or pit-box waypoint.

Old SCGT source fields `wp_opt`, `wp_depth` and `wp_ins` have no proven GTR2 mapping (`wp_opt` varies per waypoint, `wp_depth` is a hex blob, `wp_ins` is a mesh instance name) - do not guess target fields from them. `[TELEPORT]` is not documented in AIWhelp, and stock GTR2 uses a contiguous fixed table (commonly 104 entries) of which the GRID indices are a subset; it is not a copy of the GRID list.

Empirically, old SCGT AIWs are branch graphs: each track AIW has a main closed cycle (M<N, traversed via `WP_PTRS[1]`) plus a branch subgraph reachable via `WP_PTRS[2]`; branch nodes carry `WP_PTRS[3]==-2`. Source `wp_score` field 1 is the lap distance (monotonic along the main cycle except one wrap; matches geometry within ~1%). D/W variants share topology and field-0 sequences. Branch semantics remain unproven.


## 2026-12-23 Formula Truck FT-R1 runtime-load root causes: HDV corner-key collision + origin-centred wheel GMTs (03c4ce9d)

- **HDV->HDC duplicate-key collision:** `simbin_text_tool.parse_hdv` keeps a global last-wins `values` dict, so `text_convert.convert_hdv_to_hdc` copied `[REARRIGHT]` values into every `[FRONTLEFT]/[FRONTRIGHT]/[REARLEFT]/[REARRIGHT]` duplicate key. On Formula Truck `FTruck2013_FC.hdc` this replaced front `SpinInertia=14.22638129`, front `PushrodSpindle/Body=(0,-0.534/1.4659,-0.0279)`, `CamberRange=(-4,0.1,41)`, front pressure/spring/damper values with rear ones. `HdvInfo.section_values` now records `(section,key)` values and `convert_hdv_to_hdc` matches same-section keys first (unique-section keys still transfer globally). Verified generated FC hdc front/rear sections match source HDV.
- **Wheel/spindle GMT coordinate space:** Formula Truck wheel/spindle GMTs are modeled around the local origin (e.g. `FDTRK_WH_BLB_LF_A.GMT` bounds centre `(0.000912, ~0, ~0)`, radius 0.522 m from `Radius=0.5218`), unlike stock GTR2 wheel GMTs authored at car coordinates (`FERRARI_360_WHEEL_LF_A_STYLE5.GMT` bounds centre `(0.864,-0.068,-1.30)`). GTR2 `AlignWheels`/suspension init reads the four wheel-instance mesh centres and relocates physical bodies to them; with origin-centred meshes all four corners collapse (static GDB breakpoint at `0x44d424`: computed inertia `(-31617.3, 8432.48, -36887.2)`, body positions front y `-50.28`, rear y `+30.92`), triggering `hdvehicle.cp 3509` then the static `0x51d61f` monitor crash. Root cause confirmed at `0x44b330`/`0x44beaa`/`0x44c211`/`0x44ce88`: corner wheel-centre vector is built from the `.cas` wheel mesh bounds centre.
- **Converter fix:** `race07_vehicle_to_gtr2._relocate_centered_wheel_gmt()` resolves each `.cas` `LFTIRE/RFTIRE/LRTIRE/RRTIRE` + `LFSPINDLE/...` mesh groups to the `.car -> .hdc -> .sp` wheel positions (`fl_wheel/fr_wheel/rl_wheel/rr_wheel`), and if a tire mesh's bounds centre is near the origin, translates that corner's wheel and spindle GMT vertices by the `.sp` wheel vector (archive and loose GMTs; idempotent because already car-space meshes fail the near-origin check). Generated FC archive center check after fix: `WH_BLB_LF_A` `(1.07841,0.40796,-1.38000)`, `CAL_LF` `(1.04334,0.39147,-1.27505)`.
- **Negative controls:** compacting/`*10` scaling `[GENERAL].Inertia` did not remove the warning (huge scale removed only the warning but still crashed); stock 360 `.sp` removed warning/crash on the broken package; per-body `BumpStopRisingSpring` / fuel mass edits did not isolate it; setting `AlignWheels=0` or `AdjustSuspRates=1` alone did not help; the section-aware HDC fix alone plus origin-centred meshes still produced `(-27564.4, 8432.5, -32865.3)` and crash. Only both converter fixes plus wheel GMT translation produced clean runtime load.
- **Runtime verification:** fresh `vehicle_batch --family formula_truck --only FTruck2013 --jobs 4` with both fixes: 26 cars/0 errors, 0 audit problems, 1,303 meshes, 1,746 archive members, 0 minidumps. Clean sandbox package (no manual edits): `Game::Restart`/`PlayerFile::Restart` in 7 s; `VehGraphics::Init(...FTRUCK2013_FC__DFOGACA.CAS)`; 0 `Vehicle has zero or negative inertia`; 0 CUBE/material errors; DRIVE -> 3D session render `nv82_drive.png` (1280x1024, 99.97% nonblack, 48,151 colors); live telemetry `F C: Djalma Fogaca #72` rpm 821.2 gear 0 pos `(-345.6,-2.21,-35.16)`; evidence `../gtr2-project-archive/runtime-evidence/formula-truck-ft-r1-fixed-20261223/`. This is runtime-load/render/telemetry acceptance only, not a full-lap/playability claim.


## 2026-12-23 ATLN4 VRL normals/GDB/view fixes; GTR1 external shared .gtr MASFile

- **VRL vertex normals (`e31fb47c`):** `vrl_to_gmt._normals()` computed `cross(q-p, r-p)`, opposite GTR2's `cross(r-p, q-p)` winding used by `gmt_layout.triangle_table_a`; converted VRL surfaces therefore had downward vertex normals and rendered unlit/away from sunlight. Flipped cross order; rebuild8 ATLN4 has 465/465 GMTs passing Table A invariants and normal `ny` counts 28,074 positive / 7,248 negative (previous sampled TRK01/TRK42 were 0 positive vs all negative on horizontal-dominated checks). GTR1 `gtr1_to_gmt` uses the shared helper and targeted GTR1 tests pass.
- **SCGT GDB registration:** `scgt_scene.synthesize_gdb_from_scn()` now emits `Filter Properties = SCGT *` (external finding from working `CampoGrande.gdb` `Filter Properties = FTruck *`); the block identity remains the folder/TRK stem `ATLN4` (resolved 2026-12-21).
- **SCGT TRK view Clear:** `scgt_track_to_gtr2._normalize_trk_view()` now emits `Clear=True` for both `View=mainview` and its rearview child (matching stock GTR2; `Clear=False` let monitor overlay pixels bleed into uncovered frame areas).
- **External shared `.gtr` MASFile (`8dddc60f`):** `race07_vehicle_to_gtr2._rewrite_masfile_refs()` only handled `.mas/.gtl/.bmw`, leaving GTR1 `MASFile=24H_extras.GTR` references untouched and uncopied. GTR1 Ferrari_550 failed `CUBE error ... Error opening MAS file 24H_EXTRAS.GTR` and reported 24 external mesh refs. Including `.gtr` in resolution/copy produces `24H_extras.gtr` in the target (GTR1 Ferrari_550: 370 meshes/1,035 archive members, 0 unresolved refs; NGT Ferrari_360: 0 unresolved).
- **Runtime (NVIDIA `:82`, 1280x1024):** ATLN4 rebuild8 smoke PASS = `PlayerFile::Restart` 4 s + fresh `ATLN4.hat` 817,528 B + 0 minidumps + rendered drive view 92.9% nonblack/10,292 colors (`Clear=True`, normals fixed); residual white skybox/floating car visible, full-lap/texture fidelity unproven. GTR1 remains FAIL: GT Ferrari_550 now gets past MAS open but fails `WC_DRIVER_ARMS` material (shared `24H_extras.gtr` GMTs have an empty 4th stage) + 1 minidump before Restart; NGT Ferrari_360 logs `tire_manager 1172: Non-existent tire brand ""` x4 and crashes at static `0x5e7036` (`0xc0000005` read `0xbb9d31ff`, 461 MB dump) before Restart. Evidence `../gtr2-project-archive/runtime-evidence/atln4-rebuild8-normals-gdb-clear-20261223/` and `gtr1-runtime-load-fail-20261223/`.


## 2026-12-23 Reiza CAS projector Texmap resolution (AMS/SCE runtime load)

- **Failure:** converted AMS `Opala` and SCE `StockV8` packages loaded `VehGraphics::Init` then failed with `CUBE error loading scene file UserData\tmpvehicle.scn: Error creating projector HEADLIGHT` (SCE also 1 minidump), no `PlayerFile::Restart`. Source CAS has `Projector=Headlight { ... Texmap=night_lightfield.tga }`; the texture lives in `GameData/Vehicles/night_lightfield.tga` (parent of every model root), not in the model dir or CAS SearchPaths, and the converter did not copy it.
- **Fix (`6355cb74`):** `race07_vehicle_to_gtr2._collect_cas_texture_refs()` scans each CAS `Texmap=` reference, resolves loose files from the model dir and ancestor content roots (`src.parent`, `search_roots`), and stores them in the model main archive under their referenced basename. Unit test uses synthetic `TinyCar.cas` + parent `night_lightfield.tga`; `tests.test_race07_vehicle_pipeline` 55 OK. Rebuilt AMS/SCE packages contain `night_lightfield.tga` in `Opala.gtr`/`StockV8.gtr`; clean runtime smokes PASS (`PlayerFile::Restart`, 0 minidumps, live telemetry/animation; evidence dirs `ams-opala-runtime-load-20261223`, `sce-stockv8-runtime-load-20261223`).
- **Related smokes:** rFactor 1 `rTrainer` and RaceRoom `Camaro_Race` representative cars also load/render with 0 minidumps on stock Anderstorp (`rf1-trainer-runtime-load-20261223`, `raceroom-camaro-runtime-load-20261223`); converted family track loads remain untested.


## 2026-12-23 GTR1 runtime-load converter fixes (Ferrari_550 GT runtime PASS)

- **Mesh multi-stream flag mismatch (`vrl_to_gmt.build_gmt`):** stock template
  `M-FPDriver2.gmt` has mesh flags `0x20004035` (bits `0x04`/`0x20` declare
  extra raw[7]/raw[8] streams). `build_gmt` emits base vertices plus only a
  single UV block (the 64-byte packed layout) but preserved the template flags,
  so GTR2 read UV/index/material-tail bytes as additional streams and crashed
  in model cleanup at static `0x5e7036` (`0xc0000005`, while loading converted
  `F550_STEERINGWHEEL_B.GMT`). `build_gmt` now normalizes mesh flags to the
  stock single-stream value `0x20004011` (same as
  `gmt_layout.old_to_new_semantic`) and emits a zero UV block when the source
  has no UVs. Header/Table A layout from `gmt_format.relayout_gmt` is retained.
- **GTR1 material table format and conversion (`gtr1_to_gmt`):** a GTR1 GMT
  material tail has u32 material count at +4; each material record starts with
  a 32-byte name, signature bytes `90 68` at +0x22, flags at +0x64, texture
  count at +0x6c, and first texture name at +0x70 (32-byte field). Texture
  metadata after the name is variable-length (animated textures carry frame
  lists), so material starts are found by the `90 68` signature and validated
  against the declared count (281/281 Ferrari_550 GMTs, 269/269 sampled GTR1
  GMTs). `build_gtr1_material_tail()` builds GTR2 material records from the
  stock `M-FPDriver2` template with the source material name and its three
  image fields pointed at the primary source texture; the two stock `MATH`
  sentinel fields remain procedural rather than being overwritten with image
  names. Extensionless bases
  resolve to the `<base>00.DDS` first frame (e.g. `COCKPIT_BEAM` ->
  `COCKPIT_BEAM00.DDS`). Vehicle callers with only image-stem inventory retain
  existing extended names (`.TGA`/`.BMP`); track callers with one exact DDS
  member in the selected source TRK's mounted archives emit that member's
  spelling. Unknown names fall back to
  `BLACK.DDS`; the vehicle converter pre-scans car and ancestor
  `Teams`/`Vehicles` archive image stems so `RAIN_ANIM.TGA` resolves to
  `RAIN_ANIM00.DDS`. The earlier assumption that the template's empty 4th
  material stage caused the GTR1 `WC_DRIVER_ARMS` failure was wrong: stock
  `M-FPDriver2.gmt` itself parses with 4 stages/empty stage 3; the runtime
  failure was missing `DRIVER_ARMS_MASK.DDS`/`DRIVER_ARMS_BUMP2.DDS` in the
  GTR1 `TALENT.GTR` archive because the stock driver material had been reused.
  GTR1 `TALENT.GTR` does carry generic `DRIVER_ARMS.DDS`, `DRIVER_BODY.DDS`
  and `DRIVER_HELMET.DDS`, so source-material conversion resolves them.
  The 2026-12-29 Estoril full-material pilots distinguish the two defects:
  the old five-image-field template yielded 2,215 shader-role sequence
  mismatches and 725/11,078 active image refs resolved across 866/866 parsed
  TRK-referenced GMTs; preserving `MATH` fields removes the sequence warnings
  and reduces the true image denominator to 6,648. A selected-mount,
  case-preserving same-stem DDS bridge then resolves 6,201/6,648 active image
  refs. In a before/after comparison of all generated GMTs, 4,498 fields
  became the template's literal `MATH` and 5,838 fields changed to an exact
  mounted source DDS member name; all other bytes were unchanged, with 386
  source/output DDS payloads matching by SHA-256. The 447 remaining active
  refs and GTR1 source shader/slot semantics remain review items; 133 of
  2,203 decoded source materials in `Estoril.gtr` declare three textures,
  whereas the current reader exposes only the primary texture.
- **GTR1 multi-texture record gate (2026-12-30):** independently read back
  exact source archive/member hashes and material offsets for Estoril
  `PITLANE01.GMT`/`A10HOUSE.GMT`, Anderstorp `BLENDS1.GMT`, and Barcelona
  `GARAGEWINDOWS.GMT`. The sampled two- and three-texture records have names
  at material `+0x70`, `+0xc4`, and `+0x118` (84-byte stride), with spans
  `112 + 84 × ntex` up to the next material signature. Estoril `ROADPIT`
  at file `0x2502` has names `ROADPIT.TGA`, `ROADBMPA.TGA`, `ROADBMPB.TGA`
  and a 364-byte span. Some single-texture records have extra trailing data;
  the stride is not proof of a universal fixed-size record. More importantly,
  source texture ordinal is **not** a proven GTR2 shader-role mapping. The
  stock target template's three image roles are diffuse/specular/bump, but
  no source shader identifier or controlled runtime evidence links records
  1/2 to specular/bump. No converter stage mapping was changed. Exact samples,
  offsets and hashes: `../gtr2-project-archive/conversion-reports/tracks/
  gtr1_multitexture_grammar_20261230/report.json`.
- **Stock GTR2 archive-member search (2026-12-30, static):** the stock
  executable's generic file-open path (`0x5d9e35`) walks archive-handle list
  `0xf3aec0` from its head and returns the first nonnull member stream;
  member-open (`0x5eced0`) selects the first matching 0x100-byte record in
  one archive (`0x5ecaf0`). The handle insertion path (`0x5ed266`) appends
  nodes. This establishes first-match behavior for that path only. CAS
  `MASFile=` mount order and image/mesh caller reachability remain unproven,
  so divergent F1/Opala/StockV8 duplicate names remain ambiguous. Exact PE
  identity, VA/RVA/file offsets and control flow are indexed in
  `knowledge/topics/gtr2-runtime-re.md` §2026-12-30.
- **CAS MASFile over-injection corrupted GTR2 archive handles (`0x63cfec`):**
  the converter inserted every converted source archive (including sibling
  team/livery `.gtr` files under the same model folder) into each source
  `.cas`. GTR2 opened 24 MAS archives (global UI/CREW/team skin plus CAS
  entries); the archive handle at list node 23 was overwritten with float
  vertex data (`0x3f...` values), and member lookup then treated float words as
  pointers and faulted in the `strcasecmp` loop at static `0x63cfec` with a
  garbage second argument. Removing the redundant insertion loop (source
  `.cas` references are already resolved/rewritten by
  `_rewrite_masfile_refs`, and the main archive is inserted separately) leaves
  Ferrari_550 BMS CAS with 9 MAS archives and no crash.
- **Legacy `ShadowObject=TRUE` syntax:** GTR1 CAS files use
  `ShadowObject=TRUE`; GTR2 VehGen expects
  `ShadowObject=(type,mode,width,height,texture)`. With the bare boolean GTR2
  failed `Unable to read vehgen.scn: Error creating projector for shadow
  caster 4400`, then `Could not find instance "SLOT000"` and crashed with a
  null deref at static `0x5d53e1`. `race07_vehicle_to_gtr2` now rewrites the
  GTR1 boolean to `ShadowObject=(TRUE,SOLID,128,128,AmbientShadA.dds)`
  (`AmbientShadA.dds` resolves in the copied `stex.gtr` shared archive).
- **Runtime (NVIDIA Vulkan `:82`, 1280x1024, clean final package, no manual
  sandbox edits, PLR selects BMS #022):** `VehGraphics::Init(...F550BMS.CAS)`,
  `Game::Restart`/`PlayerFile::Restart` in 8 s, 0 minidumps, 0 CUBE/material
  errors, monitor render 90.2% nonblack/31,182 colors, drive session render
  28.28% nonblack/2,226 colors (dark cockpit dominated by opaque
  glass/interior materials), live telemetry `Ferrari Teams - 550 Maranello`
  rpm 1677.2 pos `(-345.61,-2.69,-35.4)`. Evidence
  `../gtr2-project-archive/runtime-evidence/gtr1-ferrari-550-runtime-load-20261223/`.
  Residual: GTR1 material shader/alpha/emission/animation semantics still use
  the template `M-FPDriver2` shader chain and primary texture (glass renders
  opaque/dark), full-lap/movement and texture fidelity remain unproven. NGT
  Ferrari_360 on the same clean package reached `PlayerFile::Restart` (6 s)
  then hit the known vehicle/class-dependent static `0x51d61f` monitor-slot
  crash (1 minidump); not retried.

## 2026-12-23 Family-track conversion/runtime: GDB identity, texture closure, AMS/SCE PASS, rF1 Essington blocker

- **GDB block/file identity:** GTR2 resolves a PLR-selected track only when the
  GDB top-level block key matches the installed track folder/TRK stem. AMS
  `Velopark/Velopark1.gdb` names the block after the layout variant while the
  converted TRK/folder is `Velopark`; `track_to_gtr2._rewrite_gdb_block_name()`
  rewrites the block and (single-config case) renames the file to `<stem>.gdb`.
  `_complete_gdb_for_gtr2()` also renames rF1-era `*RGB` lighting keys to
  `*Colour` and `NorthDirection` to `NorthDir`, neutralizes non-wildcard
  `Filter Properties` to `*`, and inserts missing stock GTR2 template keys and
  top-level blocks (`PitOrder`, `NumberSharingPit`, schedule/lighting/session
  keys) while preserving source values/identity.
- **Texture closure:** `track_material_closure.py` resolves cross-extension
  counter-suffix aliases and animated `gate>1` textures (base image preserved
  while numbered frame members resolve); `track_package_report.py` full closure
  recognizes animated frame sequences. `gmt_format.py` material-record starts
  are parsed sequentially rather than by signature scan; `mas_tool.py` remaps
  MAS type-0 invalid texture-kind low bytes `0x34`/`0x32` to `0x37` (DDS).
- **Runtime PASS (NVIDIA Vulkan `:82`, 1280x1024, clean rebuilt packages):**
  AMS Velopark (`closure 8,213/8,213`, 0 audit problems) with converted Opala:
  `PlayerFile::Restart` 10 s, 0 minidumps, 0 CUBE/material errors, monitor
  97.26% nonblack/39,763 colors, drive 92.4% nonblack/24,676 colors, live
  telemetry `Opala: Rafael Ribeiro #19` pos `(0.0,0.48,2.14)` rpm 1009.7.
  SCE Goiania (`closure 7,764/7,764`, 0 audit problems) with converted
  StockV8: `PlayerFile::Restart` 11 s, 0 minidumps, 0 CUBE/material errors,
  monitor 94.85% nonblack/35,006 colors, drive 76.05% nonblack/11,294 colors,
  live telemetry `StockCar V8: Diego Nunes #70` pos `(284.18,1.37,-252.85)`
  rpm 865.7. Evidence `../gtr2-project-archive/runtime-evidence/ams-velopark-track-runtime-load-20261223/`
  and `sce-goiania-track-runtime-load-20261223/`. Runtime load/render/telemetry
  smokes only, not full-lap/playability proof.
- **rF1 Essington runtime blocker:** package offline-clean (closure
  11,553/11,553, 0 audit problems, 103 GDB keys incl. `PitOrder`/
  `NumberSharingPit`; engine-built HAT validates with 0 `media_tool`/
  `hat_safety` problems) but after `PlayerFile::Restart` (~7 s) GTR2 crashes
  with 1 minidump at static `0x51d61f` (`0xc0000005` read `0x54`, null monitor
  slot), 0 CUBE/material errors. Ruled out as cause: normalized/completed GDB,
  stock AIW/CAM, stock or converted Opala car, synthesized GDB, directory
  rename `EssingtonLong`, base flag texture names. Passing Goiania memory has
  all four `[driver+0x4010+i*0xfc]` slot pointers non-null (object `+0x54` ->
  0x8cfce7c); Essington null. Trace light/`.ani`/`GenerateOpponents` warnings
  also appear on passing Velopark/Goiania. Do not retry without a new
  hypothesis. Evidence `../gtr2-project-archive/runtime-evidence/rf1-essington-track-runtime-fail-20261223/`.
- **RaceRoom 2 Imola offline:** 1,592 GMTs/0 failed/306 copied, 1,584 TRK mesh
  refs, 0 missing MAS/meshes/AIW/GDB/parse errors; active texture closure still
  unresolved; not runtime-smoked.

## GTR2.exe VidMan::Init RaceRoom Imola crash (2026-12-24, RE)

- **Target:** `GTR2.exe` (sandbox), size 3,541,504 bytes, SHA256 `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`, PE32 i386 imagebase `0x400000`.
- **Observed crash (attempt 3, RaceRoom 2 Imola_2008):** minidump exception `0xC0000005` read access at `0x000000D8` (param0=0 read, param1=0xD8). Fault runtime address `0x00326146` (module base `0x00110000`) = RVA `0x216146` = static VA `0x616146`. Handler-context EIP was `ntdll.dll+0xdc80` (minidump captured in handler); exception record address is the faulting instruction.
- **Disassembly (objdump / Capstone `i386`):** function `0x6160b0..0x6161ce` stores the active DX shader level (`1`=DX7/L0, `2`=DX8/L1, `3`=DX9/L2) into `[mat+0xfc]`, then calls `0x5e53c0(0x63)` and `0x5e5450(0x63)` on `mat` (`[esi+4]`). Argument `0x63` selects `[mat+0xfc]` (for DX9=`3`: returns `t3_start` at `[mat+0x320]` and `t3_count` at `[mat+0x324]`). The loop `0x616134..0x6161c0` iterates `ebx = 0 .. tier_count - 1`, fetches shader `Pass=(0)` via `0x5fa040([esi+0x58], 0)`, calls `0x5f7d10(pass0, ebx)` (`[pass0 + 0x158 + ebx*4]`, NULL if `ebx > 7` or stage slot unpopulated), and unguardedly dereferences `[eax + 0xD8]`, `[eax + 0xDC]`, `[eax + 0xE0]` into `mat->GetTexture(edi)` (`0x5e5260`) at `+0x8C/+0x90/+0x94`. Faulting instruction: `0x616146: mov 0xd8(%eax),%eax` with `EAX=NULL`.
- **Root cause (verified offline 2026-12-24, `knowledge/topics/gtr2-runtime-re.md`):** any GMT material whose active `tier_count` exceeds the target shader's `Pass=(0)` stage count in GTR2 `gfx.gtr` triggers `0x5f7d10(pass0, ebx) == NULL` → `0x616146` AV read `0xD8`. Stock GTR2 control (115 parsed `gfx.gtr` `ShaderName`s vs Anderstorp/Barcelona/Monza): **0** violations. Scanning all 1,592 GMTs in `rr2_imola_fixed_south` found **exactly 1** violating class — **139 materials** (`RMBL01.gmt` `RMBL01_BAKE`, etc.) where `raceroom_to_gtr2.apply_stage_name_remaps()` renamed 6-stage `L2BUMPSPECMAPT0SHADOW` (`t3=(7,6)`: Diffuse/Spec/Bump/BakeShadow/MATH/MATH) to 5-stage GTR2 `L2BUMPSPECMAPT0` (`BUMPMAP.GFX` stages `0..4`: Diffuse/Spec/Bump/MATH/MATH) without clamping `t3_count` from `6` to `5` (and moving `MATH` into stage 3). At `ebx = 5`, `pass0->slot[5]` is `NULL` → crash.
- **Evidence:** `../gtr2-project-archive/runtime-evidence/rr2-imola-runtime-fail-20261224/a3_crash_report.json`, `attempt3_failure.json`, `a3_trace.txt`.
- **SCGT VRL face topology (2026-12-27):** corpus comparison of all 465
  ATLN4 VRLs found 252 mixed-size face lists. Face sizes include 4,652
  triangles, 9,928 quads, 66 six-corner faces, two five-corner faces and one
  eight-corner face. `vrl_to_gmt.prepare_geometry_with_uvs()` currently
  selects all-quads vs all-triangles from total index-count divisibility, so
  it misreads at least one polygon in every mixed-size file (121 all-quad
  branch, 131 all-triangle). Use face size/offset records and preserve
  per-corner UV/texture selector when updating geometry conversion; add
  structural regression coverage before changing output.
- **SCGT face-offset partition (2026-12-27):** all 465 ATLN4 VRLs / 14,649
  inferred face records have contiguous, in-bounds, non-overlapping face
  ranges covering every index/UV corner exactly once. This supports ordered
  per-face fan triangulation with UV preservation; converter output remains
  unchanged pending structural regression coverage.
- **SCGT n-gon fan behavior (2026-12-27):** all nondegenerate fan triangles
  across 69 faces with 5/6/8 corners align with the stored face direction;
  two SIDA08 faces contain collinear runs and yield zero-area fan triangles.
  A converter must handle degenerate triangles explicitly and preserve corner
  UV/selector alignment; no runtime acceptance is inferred.
- **SCGT two-corner face records (2026-12-27):** a deduplicated survey of the
  53 MAS archives referenced by 40 SCN4 layouts found 77 otherwise decodable
  VRLs with size-2 faces. Their ranges are valid and contiguous, but two corners
  cannot form a triangle. The material-submesh writer now consumes their range,
  records them as skipped zero-area faces, and continues with later faces. A
  separate source member `VEGA.MAS::FNCE02.VRL` still does not parse; do not
  classify it as a size-2 case. Fresh 40-layout verification: 38 clean, 2
  review for that one member repeated in two layouts; all structural audits
  clean.
- **SCGT auxiliary vertex-map extent (2026-12-27):** `VEGA.MAS::FNCE02.VRL`
  has 24 vertices, 48 valid corner indices, finite UV values, and 12 complete
  quad face records. Its per-vertex auxiliary map starts at zero but reaches
  57, unlike the separate 48-entry corner stream. The map is not consumed by
  geometry conversion, so treating its values as corner indices falsely
  rejected this otherwise structurally valid source mesh. The parser retains
  the zero-origin check and no longer applies that unsupported upper bound;
  this does not claim the map's semantics are understood. A real-corpus
  regression covers the exact member. Evidence and limits:
  [`knowledge/topics/scgt-track-runtime.md`](../knowledge/topics/scgt-track-runtime.md).


### GTR2 HAT query/update call-site distinction (2026-12-27)

For stock `GTR2.exe` SHA-256 `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f` (PE ImageBase `0x400000`), do not conflate the general query/store at PE VAs `0x580537/0x58053c` with the four-wheel updater: `0x581170` loops through four `0x57f930` calls (`+0xfc` stride), and `0x57f930` calls HAT query at `0x57f977`, storing at `0x57f97e`. The v4 NULL at `0x58053c` had a different reconstructed parent from the faulting reader. Exact examination depth, file offsets, negative evidence, and runtime limits: [`knowledge/topics/gtr2-runtime-re.md`](../knowledge/topics/gtr2-runtime-re.md).

Runtime capture caution: Kroger v6's Ferrari reader one-shot observed a
non-null slot, but the NSR capture's `/proc/maps` image-base estimate was
invalid (`0xbe0000` vs minidump module base `0x230000`) because it subtracted
PE file offsets as if they were RVAs. The NSR breakpoint no-hit is inconclusive;
do not infer wheel-updater non-execution. Details and evidence are indexed in
[`knowledge/topics/gtr2-runtime-re.md`](../knowledge/topics/gtr2-runtime-re.md).

### 2026-12-27 SCGT VRL face records exposed for structural preparation

`simbin_text_tool.read_vrl()` exposes SCGT face sizes, corner offsets, face
direction indices, texture selectors, and material-name slots from the
observed post-array tail. `vrl_to_gmt.prepare_material_submeshes()` now
consumes face sizes/offsets/selectors to fan-triangulate by source face and
group by VRL-local selector, carrying the source corner position and UV into
each emitted triangle. Zero-area fan wedges are skipped; malformed/non-
partitioning ranges raise an error. The GMT writer does not yet consume this
helper, so converted output was unchanged at that stage. This was the initial
preparation gate; the later selector-specific writer below now consumes it
for named SCGT VRLs.

Read-only corpus verification: all 465 ATLN4 VRLs expose face metadata and
partition the complete index/UV corner stream; all 451 named VRLs prepare
successfully (14,205 faces, 24,292 emitted triangles, four zero-area wedges
skipped, zero structural failures). The 14 unnamed selector-only/helper
members are not yet included in output preparation. Focused structural cases
and both affected test modules passed, 42 tests in 14.503 s. Those initial
findings did not establish material-tail generation, BMP stage resolution,
shader suitability, or runtime rendering; details and evidence boundaries are in
[`knowledge/topics/scgt-track-runtime.md`](../knowledge/topics/scgt-track-runtime.md).

### 2026-12-27 SCGT selector-specific GMT and BMP material output

`track_to_gtr2` now routes complete SCGT face-selector/name tails through a
selector-aware writer. It emits one GTR2 mesh/material per used selector,
keeps each fan-triangle corner's position and UV together, sets mesh material
indices and Table A mesh indices, and clones the stock
`Zhuhai.gtr::SHED1.GMT` `TWRFENCE` material's one-BMP stage. A structural
prototype for `TRK01.VRL` reparses as 11 meshes/materials and all 11 generated
BMP refs occur in `ATLNMAP.MAS`.

Full `atln.mas` conversion in isolated scratch: **465/465 VRLs converted, 0
failed**; 451 named VRLs emitted 1,663 meshes/materials and 1,663 BMP refs,
all present in `ATLNMAP.MAS`. The other 14 no-name selector/helper members
now use one `SCGT_FALLBACK` material referencing the packaged `RMBLA.DDS`.
A persistent test repeats this full-archive conversion and closure check. The selected stock profile is a
structural BMP-capable match only; runtime lookup, shader suitability and
visual fidelity remain unverified. See
[`knowledge/topics/scgt-track-runtime.md`](../knowledge/topics/scgt-track-runtime.md)
for source texture characteristics, exact template evidence and boundaries.

The full ATLN4 package audit covered 422 referenced GMTs and 1,604 active
texture refs: **422 parsed, 1,604 resolved, 0 unresolved, 0 unproven shader
stages, 0 missing MAS refs, 0 missing TRK meshes**. This discovered and fixed
the no-name fallback's `RMBLA.TGA` ref, which had no matching shipped file;
the stock texture available in the package was `RMBLA.DDS`. Offline package
closure does not prove runtime archive lookup or rendered appearance.

### 2026-12-27 Type-0 MAS equal-compressed-size readback edge

The reconstructed ATLN `AMBC.BMP` is an 822-byte valid BMP, and its zlib
stream is also 822 bytes. Type-0 archive readers treat `size == zsize` as the
uncompressed marker, so `mas_tool.write_archive()` previously wrote the
compressed stream with equal size fields and readback returned bytes starting
`78 9c`, not `BM`. The writer now stores payload bytes verbatim whenever
compressed data is not strictly smaller. Converting `ATLNMAP.MAS` then reading
back its 129 members yields `BM` headers for all 129, including AMBC. The
full ATLN regression verifies the generated GMT BMP refs against those
read-back map members. This is an archive serialization fix; it does not prove
the game resolves textures from the separate MAS at runtime.

### 2026-12-27 GTR2 global-material error xref versus ATLN4 BMP probes

On stock `GTR2.exe` SHA-256
`0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`
(PE32 ImageBase `0x400000`), GNU objdump confirms the `0x5ea6d4` error path
formats `Error loading global material %s` from the current entry's material
name and returns `-1`. String VA `0x6a9e5c` = RVA `0x2a9e5c`, file offset
`0x2a925c`; the formatting call operand at `0x5ea6e9` = RVA `0x1ea6e9`,
file offset `0x1e9ae9`. The adjacent `0x5ea692` path invokes material getter
`0x5e55e0` with selector `0x63`. This confirms the static meaning of the
string site, but does not establish which caller emitted the Wine ATLN4 AMBC
message.

In the registered ATLN4 conditions, package-only A emitted the AMBC global
material error and logged failed loose AMBC probes; B added the reconstructed
822-byte AMBC BMP loose and removed that error, reaching `PlayerFile::Restart`.
This controlled change associates file availability with the failure, but
does not expose archive-member lookup or prove the static xref was reached.
The B screenshot did not show track surface. Archive resolution and visible
texture fidelity remain open; details and binary offsets are in
[`knowledge/topics/gtr2-runtime-re.md`](../knowledge/topics/gtr2-runtime-re.md)
and runtime evidence under `../gtr2-project-archive/runtime-evidence/atln4-bmp-runtime-20261227/`.

### 2026-12-29 Type-0 raw BMP member runtime discriminator

The failed ATLN4 package's `ATLNMAP.gtr` had 129 valid BMP members; only
`AMBC.BMP` was stored raw (`size=zsize=822`). A read-only scan found 255
stock GTR2 archived BMP members and none with equal size fields. Default
zlib compressed AMBC to exactly 822 bytes, forcing the type-0 writer to store
raw BMP bytes. `zlib.compressobj(level=3, wbits=15, memLevel=2,
strategy=Z_DEFAULT_STRATEGY)` produced a 798-byte stream decoding to the
**identical** 822-byte BMP (SHA-256 `b9f45cf1...ea9b`). A canonical archive
repack preserved all 129 decoded members, names, order, and types and changed
only this member's encoding plus required offsets/header size.

In one preregistered, full-copy Wine condition, the repacked archive reached
`PlayerFile::Restart`, built a 445,224-byte HAT, produced a 94.67% nonblack
drive frame and live Ferrari 550 telemetry, with zero minidumps and no AMBC
or CUBE material error. Loose AMBC file probes still failed. The runner's raw
FAIL was a known classifier false positive for an unrelated steering LMA
warning; the registered load/render/telemetry criteria passed on review.
This comparison strongly implicates type-0 raw/equal-size member handling
under Wine, but does not reveal internal member reads, prove rendered surface
fidelity, sustained driving, or native-Windows behavior. The type-0 writer
now tries that smaller alternate zlib encoding only when default compression
is non-smaller; it retains raw storage if the alternative also fails to shrink.
Normal regression passed 863 tests, and rewriting the original 129 decoded
members through the production writer yielded a byte-identical archive to the
Wine-tested variant (SHA-256 `13512bd0...6189`). Full evidence:
`../gtr2-project-archive/runtime-evidence/atln4-ambc-compressed-member-20261229/`.
A fresh ordinary SCGT ATLN4 conversion subsequently generated all six files
with zero errors. Its map archive had the same SHA-256 and 129/129 member
readback; 422/422 package-local GMTs, ten stock shared sky GMTs, and
1,604/1,604 active local texture refs resolved. Integration report:
`../gtr2-project-archive/conversion-reports/tracks/scgt_atln4_type0_integration_20261229.json`.

## 2026-12-28 Gothenburg pit-assignment breakpoint registration blocked before launch

For stock GTR2.exe SHA-256
`0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`, PE32
preferred ImageBase `0x400000`, the registered sites are PE VA `0x403620`
(RVA `0x3620`, `.text` file offset `0x2a20`) and caller return `0x42a1ea`
(RVA `0x2a1ea`, file offset `0x295ea`). `.text` maps RVA `0x1000` to raw
offset `0x400`. The first registration failed before site-byte checks because
its GDB validator compared the live header ImageBase field `0xb20000` to the
preferred disk base. That observed field was not independent proof of the
mapping base. V2 corrected the plan to derive the base from the exact
file-offset-zero mapping, require agreement with the live header, verify an
executable exact-path `.text` map and both site bytes, and wait through runner
cleanup. The v2 preflight then found an unrelated active runtime in the shared
one-instance slot. No attach, signal, or launch occurred; no breakpoint or
lookup evidence was collected. V2 remains registered, not launched, with zero
attempts consumed. Evidence and reconsideration conditions are in
`docs/current-mission.md` and the indexed
`knowledge/topics/gtr2-runtime-re.md` entry for 2026-12-28.

## 2026-12-28 Gothenburg v3/v4 debugger validation did not reach call sites

On the unchanged stock GTR2.exe PE32 (`0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`), GDB 17.2 attached during two fresh Wine sessions using the stock Ferrari #03052 and the exact 854-file Gothenburg package. Both sessions reached `PlayerFile::Restart`, rendered, reported Ferrari telemetry, and had zero minidumps/CUBE errors; each trace repeated `No pit-spot assigned`. Telemetry speed and gear were zero, so neither run demonstrates movement or pit-in.

V3 independently resolved the base from the exact-path file-offset-zero mapping and passed live PE identity/ImageBase agreement, then failed because `.text` RVA `0x1000` was absent from the exact-path mapping list. V4 kept that base rule and searched all parsed process maps; the same RVA was absent from every returned mapping. Neither reached the registered site signatures at PE VA `0x403620` (RVA `0x3620`, file offset `0x2a20`) and `0x42a1ea` (RVA `0x2a1ea`, file offset `0x295ea`); no breakpoint/query evidence exists. Do not infer a lookup return or pit assignment cause from these runs. A fresh registration must capture the full live map and resolve the PE section address independently before trying the call sites. Full binary identity and exact logs are in `knowledge/topics/gtr2-runtime-re.md` and the v3/v4 evidence directories under `../gtr2-project-archive/runtime-evidence/`.


### 2026-12-28 current-package recheck — converted BMW global-material error not reproduced

The 2026-12-16 accepted converted Race07 BMW 320si #2008 + stock Anderstorp run loaded the converted CAS, reached `PlayerFile::Restart`, rendered and moved 22.77 m with zero minidumps. Its retained trace contains no global-material or `vehgen.scn` rejection, and no `.cas` bypass was used. This supersedes the 2026-12-06 `RPMLIGHT1` / `BMW_320SI_WHEEL_STYLE1` failure as a current blocker for that output. The underlying instancing/include-lib mechanism (`0x616109` / `0x5e7f60`) remains unverified for other packages or a specifically reproduced generated-vehgen load. Preserve the old pilot negatives; do not rerun them without a new exact reproducer. Evidence: `../gtr2-project-archive/runtime-evidence/converted-bmw-anderstorp-20261216/cell2_summary.json` and `cell2_trace.txt`.

## 2026-12-29 Volvo stock shader catalog and source material residuals

The full track-material audit had used a static list of names observed in
stock GTR2 GMTs plus selected stock definitions, even though it separately
parsed the reference `gfx.gtr` for stage capacity. The reference `gfx.gtr`
(SHA-256 `4a13d5f44113fce59171fdb4eabc9349c14ade6f8c63780bf42f4a708ea43010`)
defines `L0SkyMapT0` in `DIFFUSE.GFX` (one diffuse stage) and
`L2BumpCmapSpecMapT0` in `BUMPMAP.GFX` (six diffuse/specular/bump/cube/math/math
stages). The Gothenburg source JCA-decrypted skybox and water GMTs match the
retained converted GMT bytes and material slot shapes. Unioning parsed stock
shader definitions into the audit's proven-name set removes these two false
warnings; a fresh two-layout audit retains 1,498/1,498 referenced GMTs and
13,687/13,687 active texture refs, with no structural/metric drift.

Gothenburg still has two scaffold materials using `L2DiffuseT0Reflect`, absent
from stock `gfx.gtr`. Chayka's `grdr_fence_01.gmt` source-authored DX9
`L2SpecularT0` slot order differs from stock SPECULAR.GFX's expected
diffuse/math/math role order. No exact fidelity-preserving remap or reorder is
established. Detailed GMT/GFX member offsets and source context:
`knowledge/topics/volvo-track-materials.md`; refreshed report:
`../gtr2-project-archive/conversion-reports/tracks/volvo_stock_gfx_catalog_reaudit_20261229.json`.

## 2026-12-29 RF1 two-slot L0 specular-map shader and Jacksonville material tables

Read-only source comparison: `RF1Vanilla/GameData/Shared/coreshaders.mas::SPECULAR.GFX`
has an active `ShaderName=L0SpecularMapT0` definition (line 626). Its DX7
pass 0 binds `(0, DiffuseMap, Modulate)` and `(1, SpecularMap, SpecularMap)`
with `PixelShader=FixedSpecMA` and `vs11_gouraudSpecMap.vsh`; pass 1 repeats
the two texture roles. In `GTR2Steam/gfx.gtr::SPECULAR.GFX`, the same source
definition is commented out. Active `L0SpecularT0` has one diffuse stage and
`PixelShader=FixedM`; active `L0SpecularT0xT1` has two diffuse/modulate stages
and `PixelShader=FixedMM`. The parsed stock catalog contains 115 active
shader names and zero two-stage pass-0 definitions with a `SpecularMap`
role. Equal capacity alone cannot justify either target name for
Jacksonville's two-slot `WIRES` materials. The retained source name is an
explicit compatibility/fidelity unknown, not proof of specular rendering.

Direct source parse of `JACKSONVILLE.mas::{BLIMPTETHERS,PHONEPOLES01,PHONEPOLES02}.GMT`
finds `WIRES` with `t1=(0,2)` and `WIREA.DDS`, `WIREA_S.DDS`; L1/L2 are
vertex sentinels. The shape-gated output preserves this stage in all three
GMTs. Separate `JUMBO01.GMT`, `JUMBO02.GMT`, `JUMBOTRUCK01.GMT` already
fail the parser's sequential material-boundary walk in the source:
declared material counts 6, 6, 7 and fallback-parsed binaryish names. The
output audit's binaryish unproven names cannot yet be classified as real
authored shader strings; resolve this source record variant first. Evidence:
`../gtr2-project-archive/conversion-reports/tracks/rf1_jacksonville_shader_shape_gate_20261229.json`.

### F1 2002 `.pm` body compatibility at GTR2 runtime (2026-12-30)

The source F1 2002 `f1susp.pm` and emitted `f1susp.sp` are byte-identical
(SHA-256 `4242ab4a09a3c90092b51eae0ae0a233e48f4d4de6f60768af10e8cde0fa0be0`):
nine source bodies, no `fuel_tank` or `driver_head`. A controlled private
CAS rename advanced the converted Ferrari/Hungary Wine run past menu init,
then `DynMan::Restart` faulted at static GTR2 PE VA `0x44b748`, writing via
a null `fuel_tank` body pointer. Stock PE lookup and all 26 sampled stock
GTR2 `.sp` files establish those two names as target requirements/defaults;
the target body values are not source Ferrari measurements. This is a
source-to-target schema gap, not a PM decode/copy failure. A private
two-body private discriminator cleared `0x44b748` and reached Restart, then
failed at the separate `0x51d61f` monitor-slot reader before drive view.
The production PM-to-SP path now inserts only missing target-standard bodies;
both F1 family batches pass exact SP byte/readback checks. This is offline
target compatibility, not a Level 5 pair acceptance. Address chain,
loaded-base caveat and evidence are in `knowledge/topics/gtr2-runtime-re.md`.

## TC 2000 tach texture field: pre-NUL full name plus suffix (2026-12-30)

In `TC2000_2009/autos.mas`, the decrypted `FIAT_TACH.GMT` and
`MEGANE_TACH.GMT` each contain 99 material texture fields of the form
`f3_rtec_bar.tga\0 0.TGA\0...` (actual bytes have no space between the
NUL and `0`; hex prefix
`66 33 5f 72 74 65 63 5f 62 61 72 2e 74 67 61 00 30 2e 54 47 41 00`).
The first field begins at offset `0x72e6` in each decrypted source GMT
and `0x6b6e` in each emitted GMT. All 198 source/output 64-byte fields
are identical, with record words `24`, `0xffffffff`, gate `2`.
`autos.mas` contains `F3_RTEC_BAR.TGA` (4,140 bytes, SHA-256
`9e04ab7645c1a921ba0d53658972030703c1e626ecde20f1c49ba0e0dc12ed89`)
and no constructed `.TGA0.TGA` name. The current
`gmt_format._decode_texture_name_field` joins any `BASE\0DIGIT.EXT`
pattern, producing `f3_rtec_bar.tga0.TGA`; this accounts for 1,089
selected-CAS audit misses (99 fields × 11 CAS references), although the
converter did not alter these fields. The distinct 500 selected
`CAR_CUBE.DDS`/`MIRROR.BMP` duplicate-image ambiguities are unrelated.

The parser now preserves the pre-NUL name when the alternate record words
are `24`/`0xffffffff` and it already ends in an image extension; §16
Race07 split names without a complete pre-NUL extension still join. Two
focused regressions and the normal tier (900/900, three optional skips)
passed. A parser-only rerun on the unchanged TC 2000 package resolved
the 1,089 selected false-name slots; the 500 duplicate-image slots
remain ambiguous. This verifies offline audit interpretation, not GTR2
runtime lookup or source-image fidelity. Detailed source/output hashes,
offsets and bounded controls: `../gtr2-project-archive/conversion-reports/
vehicles/tc2000-selected-material-20261230.Qyl20n/
tach_texture_field_discriminator.json`; post-fix audit:
`../gtr2-project-archive/conversion-reports/vehicles/
tc2000-parser-audit-20261230.9ide2m/`.
