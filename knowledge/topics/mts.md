# CUBE MTS 4.20

- 4.10: full geometry decoded via the vertex buffer (the old triangle-record count 745/355/470 is superseded); CUBE MTS payloads are often prefixed with a material/name table before the header. Batch family (2026-12-16): 90,419/90,419 converted across F12001/F12002/F1C/NascarSimRacing/NT2003/NT2004 (0 skipped). Prefixed 4.01 payloads may contain an earlier unversioned `CUBE_MTS`/`CUBE_MTS1` marker before the real `CUBE_MTS_4.01` header; `parse_cube_scene()` now prefers the versioned header for prefixed files while preserving plain-file material-magic skip (`TYRES09.MTS`, `TRESHD11.MTS`, `PPL122.MTS` recovered; F12001 full scan 11,365/11,365; report `f12001_prefixed_mts_20261216.json`). Embedded material tables (plain 4.10 80-byte / 4.20 84-byte / variable special entries; prefixed 4.01) are parsed and emitted to GTR2 material records (`read_cube_materials`, `build_material_tail`); template fallback retained.
- 4.20: the descriptor streams hold unit normals/UVs with sentinel words, but
  **the vertex buffer itself is a different structure** - see the RESOLVED entry
  below (2026-12-13): every sampled 4.20 file now converts.
- NascarSimRacing archives: 26,473 MTS and 748 ANM (345 with `ISIBONE`), no
  skeleton resources; ANM holds bone TRS keys with generic names.
- ~~Geometry cannot be reconstructed from the MTS alone~~ **RESOLVED 2026-12-13**:
  vertex positions ARE in the MTS. The geometry table is at `CUBE_MTS` + 280 (or +184
  for pre-4.10); its submesh records are `(flags, mat, vc, vo, ic, fo, x)`; the vertex
  buffer at `vo` uses stride 48 (`pos@0 normal@12 color@24 uv@32`) or 64 (skinned:
  `pos@0 weights@12 boneidx u8x3@24 normal@28 color@40 uv@48`). Skinned vertices are
  expressed in their bone's space and placed by a bind matrix from the bone table at
  `base+24` (count/offset; 136-byte records: u32 -1, 16-float D3D row-vector matrix,
  68-byte name). Implemented independently in `mts_format.parse_cube_scene()`,
  `read_cube_bones()`, `read_cube_vertices()`, `read_cube_faces()` and
  `cube_scene_to_gtr2_gmt()`; 200/200 sampled MTS convert in every corpus
  (F1 2000/2001/2002, F1 Challenge, NASCAR SimRacing, NASCAR Thunder 2003/2004).
  Cross-checked against the GPLv3 Blender F1 Challenge MTS importer (reference only).

Sources: `mts_format.py`, `anm_format.py`, `docs/open-issues-research.md`.
