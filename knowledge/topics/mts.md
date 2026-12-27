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

## 2026-12-27 material-tail template slot audit

**Tested offline:** `build_material_tail()` previously patched only the
source-declared image slots in its first template material and left any
remaining template image names intact. With GTR2's
`GTR2Steam/GameData/Teams/M-FPDriver2.gmt` template (four stage records and
three image-name slots), real source material tables declared only two image
textures in NT2004 `cdb.mas` `NASCAR.MTS` (`BLACK.BMP`, `SPEC.BMP`) and
`SHADCAST.MTS` (`CHEVY.TGA`, `SPEC.BMP`). The converted materials also retained
the template-only `DRIVER_ARMS_BUMP2.DDS`. NT2003 `cdb.mas` `NASCAR.MTS`
declared `VIEWSHAD.BMP` and retained both `DRIVER_ARMS_MASK.DDS` and
`DRIVER_ARMS_BUMP2.DDS`. These are beyond the source table's declared image
list; their runtime stage semantics were not inferred from the name alone.

`mts_format.build_material_tail()` now clears surplus image slots only when
the source explicitly provides a non-empty list consisting entirely of image
refs. When source refs include non-image media such as `.BIK`, the existing
template fallback is retained. Regression coverage checks all three real
NT2003/NT2004 MTS materials plus the non-image fallback. Focused MTS module:
**41/41 passed, 170.620s**. An NT2004 `Aarons99` package regenerated with the
change parsed **141 GMTs**, had **0** remaining `DRIVER_ARMS_BUMP2.DDS` refs,
and audited with 0 package problems/unresolved refs; its one physics warning
remains. A full NSR material audit parsed **588 GMTs** with **0**
`DRIVER_ARMS_BUMP2.DDS` or `DRIVER_ARMS_MASK.DDS` refs. The subsequent complete
NSR vehicle batch found **0** stale MAS refs and **0** unresolved mesh members;
the sole package audit residual is two 2004 NNS PaceCar HDC/AUD refs, resolved
against the sibling CTS root by combined install preflight. Evidence:
`../gtr2-project-archive/conversion-reports/vehicles/nt2004_aarons99_material_tail_20261227/`,
`vehicles/nsr_full_material_tail_20261227/`, and
`vehicles/nsr_full_shared_mas_20261227.json`. The F1
2001 Arrows/School_Arrows subset also regenerated cleanly: **803 GMTs**, 0
audit problems, and 0 driver-arm bump/mask refs. Evidence:
`vehicles/f12001_arrows_material_tail_20261227/` and adjacent JSON report.

This is structural/material-reference evidence only. It does not establish
that clearing every such slot fixes the remaining MTS global-material runtime
failures; apply the rule to other source shapes only when their declared image
lists and target material structure match this tested condition.

## 2026-12-27 NSR PaceCar shared-archive SearchPath closure

The prior NSR audit's stale MAS and `shadcast.gmt` findings for the 2004 CTS
PaceCar were converter misses, not absent source assets. Source
`NascarSimRacing/GameData/Vehicles/2004 CTS/PaceCar/pacecar.gen` declares
`SearchPath=<VEHDIR>2004 NEXTEL Cup\` and MAS refs for
`2004_NEXTEL_Cup_Common.mas`, `Chevy\Chevy.mas`, and `Ford\Ford.mas`.
All three archives exist under that explicit source SearchPath; their members
include the PaceCar's shared shadow mesh. `race07_vehicle_to_gtr2.py` now
resolves MAS refs through CAS SearchPaths in declared order and converts
external archives to local `.gtr` files.

Focused `vehicle_batch.run_batch()` regeneration of NSR `2004 CTS` and `2004
NNS` (one worker, explicit `GameData/Vehicles` content root) produced 85 cars,
398 meshes, and 2,193 archive members with zero stale MAS refs and zero
unresolved mesh members. The 2004 CTS root now has no package problems (one
existing physics advisory). The 2004 NNS PaceCar still has two package-level
references to `2004_CTS.hdc` / `2004_CTS.aud`, which are present in the sibling
converted 2004 CTS root; resolving their install-tree relationship is separate
from the SearchPath archive fix. Evidence and retained packages:
`../gtr2-project-archive/conversion-reports/vehicles/
nsr_pacecar_searchpath_20261227.tK4M8l/`. Structural audit only; no runtime
claim.
