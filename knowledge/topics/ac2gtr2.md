# `../ac2gtr2` — external converter deep dive (2026-11-29)

**Status:** read-only reference; **GPLv3** (`LICENSE`). Windows, Python 3.10+,
NumPy, `texconv.exe`; AC input also needs Blender 3.6 + `io_rf2_gmt_release`;
rF1/SCE input needs `masunpack.exe` and (for encrypted SCE GMTs)
`rfactorcrypt.exe`, auto-detected from an AMS tools folder. Repository copy:
**1.5 MB, 32 working files excluding `.git`** (25 Python files, 19,229 lines),
branch `master`, HEAD `b5dc671` (2026-11-29 00:17:54 +0000), 23 commits, tags
`v20261124`–`v20261129`, upstream `https://github.com/HelmetPlusOne/ac2gtr2`.
No code, binaries or game data were copied into this repo; all facts below are
documented from source, not adopted implementations. Full per-file inventory:
`docs/isimotor-new-files-20261217.md`.

## Complete module/file inventory

| File | Lines | Role |
|---|---:|---|
| `ac2gtr2.py` | 261 | Single-executable CLI and drag-and-drop entry point |
| `ac2gtr2.ini` | 64 | Default options (texture scale, smoothness, coarsening, shadows, brightness) |
| `build_track.py`, `convert_multiple_tracks.py` | 466/113 | End-to-end and batch pipeline entry points, install staging |
| `build_dist.py`, `check_setup.py`, `convert.bat` | 554/349/73 | Windows distribution builder, preflight checks, drag-drop launcher |
| `rf1_track.py` | 2,245 | rF1/SCE detection, MAS unpack, SCE decryption, SCN→TRK, AIW sanitization, shared textures, material disambiguation |
| `gmt_gtr2.py` | 1,950 | GMT v2.00/v2.52 → GTR2 v2.10 conversion, shader/material remap, prefix map, face/normal rebuild |
| `blender_stage.py`, `bake_layers.py`, `kn5.py` | 1,308/1,667/344 | AC `.kn5` reader, Blender headless geometry stage, multilayer material baking |
| `convert_track.py`, `finalize_track.py`, `verify_install.py` | 2,269/1,507/726 | AC conversion stage 1, HAT/collision safety/shadow budgets/TRK instancing/menu images/DDS fixes, installed-track verification |
| `make_aiw.py`, `make_cam.py`, `road_smooth.py`, `mesh_coarsen.py`, `backdrop.py` | 1,284/153/247/573/100 | AIW generation, cameras, road Y smoothing, mesh coarsening, horizon backdrop cutting |
| `fix_textures.py`, `parallel.py`, `steam_paths.py`, `track_zip.py`, `sha256sum.py` | 259/74/470/116/42 | Texture conversion, bounded parallelism, path discovery, zip input, checksum helper |
| `tests/test_ac2gtr2.py` (27 tests), `tests/test_multimap_alpha.py` (4 tests) | 1,823/329 | Total **31 tests** covering formats, shaders, AIW, CSP, CLI/dist |
| `README.md`, `NOTES.md`, `DIST_README.md`, `LICENSE`, `.gitignore` | 156/187/167/674/6 | Usage/requirements, GTR2 measurements, runtime caveats, GPLv3, ignore rules |

## GMT v2.10 facts (`NOTES.md`, `gmt_gtr2.py`)

- Header 532 bytes, magic `GMOTOR_GMT_2.10\0` at `0x08`; 108-byte mesh
  descriptors; 36-byte FaceData with **mesh-local** indices and plane distance
  `D = dot(normal, p0)`; 16-byte NormalData `<3f I>`; 32-byte vertex/UV streams,
  optional 24-byte UVTangents. Consistent with our `gmt_format` model.
- AC/rF2 v2.52 uses 888-byte headers and 156-byte descriptors; converter
  rejects unrecognized formats explicitly rather than guessing.
- Material section: 144-byte header, three 264-byte shader levels (`L0/L1/L2`),
  32-byte pad, `u32 ntex`, 172-byte texture records. `L2DIFFUSET0` supports
  ColorKey `0x80` alpha test natively; `L2BUMPSPECMAPT0` needs two `MATH`
  pseudo-textures at stages 3 and 4.
- `gmt_gtr2._map_material_for_gtr2()` (`gmt_gtr2.py:194-282`) maps rF2 shaders
  to stock `L2BUMPT0XT1` / `L2BUMPSPECMAPT0` / `L2DIFFUSET0` with explicit
  stage orders and UV permutations; drops flat spec/normal and downgrades to
  diffuse when a mesh has no tangents.
- `convert_rf1_to_gtr2()` (`gmt_gtr2.py:1697`) converts v2.00 → v2.10; the rF1
  mesh material index is read at descriptor offset `+0x38` (132-byte
  descriptors); tangent stream offset fixed to `+0x1C` (changelog 28 Nov).

## Shader and material adaptation (`gmt_gtr2.py:1198-1232`, `1440-1541`)

- Surface prefixes in GTR2 `specialfx.tec`: `road`, `conc`, `lgroad`,
  `b1road`, `b2road`, `b3road`, `marbles`, `gbrm`, `gras`, `logo`, `fldgrass`,
  `rdgrass`, `grv`, `sand`, `sber`, `dirt`, `grav`, `gber`, `bsand`, `brick`,
  `rmbl`, `rmbbl`, `rdgreen`, `drain`, `twall`, `cema`, `cwal`, `cmwl`, `grdr`.
- rF1→GTR2 prefix map: `rdax/rdta/rdcp/rged/stick → road_`, `grxs → gras_`,
  `dstg/gtrp → grvl_`, `twal → twall_`, `cem/wall/safer → cwal_`.
- `RF1_SHADER_STAGE_MAP` (`gmt_gtr2.py:1440-1496`) maps Reiza/rF1-only shaders
  to stock GTR2 shaders with explicit stage slices, e.g.
  `SIMPLEROADSHADERV2 → L2BUMPT0XT1 (0,1,3)`, `RZRUMBLESTRIP → L2BUMPT0 (0,2)`,
  `TERRAINV2MAPPEDVC → L2DIFFUSET0`, `RZTS_WATERADVSHADER → L2CMAPT0 (0,5)`,
  `*LERPT1*VERTEXALPHA → L*DIFFUSET0XT1` / `L2BUMPT0XT1`.
- `_rewrite_rf1_materials()` clears unsupported rF1 material flags, remaps
  surface names, clears the unique-material texture flag, optionally resolves
  texture filenames via `tex_resolver` (stem mismatch `.tga → .dds`), and
  returns the material indices needing `uv4 → uv2` migration.
- `_disambiguate_rf1_materials()` (`rf1_track.py:1449`) renames materials
  colliding across `Moveable=True`, `Change=False` or conflicting shader/stage
  definitions, preventing GTR2 `Material global/local mismatch`.

## rF1/SCE source pipeline (`rf1_track.py`)

- `detect_track_type()` auto-detects `ac`, `rf1`, `sce` (Reiza markers include
  `ReizaCommon`, `AdPack*.MAS`, `CloudsLight.MAS`, `SkyTropical*.MAS`).
- `unpack_mas()` / `decrypt_sce_gmts()` / `decrypt_sce_textures()` use external
  executables; encrypted SCE textures are detected by signature and key
  (e.g. `sign:4b1dca9f960524e8`).
- `sanitize_rf1_aiw()` (`rf1_track.py:691-750`): GTR2 requires
  `garagespots` = per-team slot count **1..3** (some rF1 tracks write the team
  count, e.g. 30, which crashes GTR2 on load); clamps `startinggrid` to the
  real `[GRID]` count and `pitspots` to the real `[PITS]` count.
- `convert_scn_to_trk()` (`rf1_track.py:1035-1104`): emits
  `MASFile=Skies_central.gtr`, `TeamMaps2.gtr`, `Misc.gtr`, GTR2 skybox
  instance, `ClipPlanes=(0.50, 15000.00)` main / `(0.50, 400.00)` rear, and
  shadow policy (`compact` default: receivers only on rendered HATTarget road,
  casters limited to ≤60 m / ≤8000 tris at 32/64, no Texture casters,
  `MaxShadowRange≤200`).
- `_recover_reiza_common_textures()` (`rf1_track.py:443-487`) copies only
  referenced missing textures from `ReizaCommon`/`commonmaps.MAS`/`AdPack*.MAS`,
  matching exact filename and stem; remaining missing common textures get
  neutral 4×4 DXT1 placeholders (a semantics-changing fallback).
- Multi-layout support assigns IDs ≤16 chars with distinct 3/4-char prefixes
  and isolates colliding per-layout overrides in `gmt_<layout>/`,
  `maps_<layout>/`; venue folder names with spaces are sanitized.

## Corpus cross-check of the converter's safety rules (2026-11-29)

**Do not treat ac2gtr2's self-imposed limits as proven ISIMotor/GTR2 rules.**
We checked the actual game corpora read-only:

| Claim | Corpus evidence | Classification |
|---|---|---|
| Location folder ≤32 chars | Max observed: GTR2 13, GTL 12, rF1 17, Race07 18, GSC/SCE/AMS 20 chars; 0 folders >32 anywhere | Consistent, but no counterexample exists; buffer limit not proven by data |
| `Instance=` ≤31 chars | GTR2: 26,944 names across 34 TRKs, max 25, 0 >31; GTL: 13,322 names, max 25; **Race07: 17 names >31, max 48**; converted Race07 outputs: **127 >31, max 48** | GTR2/GTL-consistent; Race07 engine clearly tolerates longer names, so this is a GTR2-target constraint, not universal |
| `garagespots` ≤3 | GTR2/GTL/rF1/GSC/SCE/AMS all max 3; **Race07 has 8 AIWs with 6–40**, and 8 converted Race07 AIWs still carry those values | Strong GTR2-consistent rule and a concrete source-game difference in our output |
| `pitspots` ≤60 | All corpora max 52; no counterexample, but no observed >60 either | Safety heuristic, unproven |
| HAT needles >50 m / distant triangles crash GTR2 | Real GTR2 HATs contain 0.4–1.34% leaves with >50 m edge and <10 m altitude (max edge 126–150 m) | **Not a universal engine rule**; likely a safety heuristic for AC-generated collision geometry. Our long-tail absence remains useful but must not be claimed as required |
| Skybox MAS files in TRK | All 34 stock GTR2 TRKs have `TeamMaps2.gtr` and `Misc.gtr`; 20 have `Skies_central.gtr`. Converted Race07 TRKs have `Misc.gtr` but not the other two | Gap in our TRK rewrite; runtime impact unknown |

Details: `docs/format-findings.md` §0b and `docs/open-issues-research.md`.

## Runtime-acceptance knowledge we lacked (highest value)

From `DIST_README.md:11-35` and `finalize_track.py:873-959` (external claims,
corpus-checked above — not independently reproduced in-game):

- **GTR2 HAT crash on large tracks:** zero-area degenerate faces, needle
  slivers (**>50 m span, <10 m wide**), oversized (>50 m) and far-offroad
  (>200 m from AIW waypoints) terrain triangles make GTR2's 2D XZ HTree
  quadtree explode in memory inside `SpecialFX::Init()`. Barriers get
  `HATTarget=False`; empty-collision meshes get `CollTarget/HATTarget=False`;
  skybox/pit-gate GMTs are protected from being overwritten. This recasts our
  HAT v2 "no long-triangle tail" from a pure fidelity deficit into a likely
  runtime-safety property — reproducing the tail may be harmful.
- **AIW crash causes:** `pitspots` >60 with many scattered pit dummies caused
  `SpecialFX::Init()` runtime terminate; empty `[GRID]`/`[TELEPORT]` sections
  cause load crashes, so fallback to `AC_PIT_*`/`AC_HOTLAP_START_*` or
  synthesized waypoints.
- **Path/layout limits:** location folder ≤32 chars (GTR2 80-byte path buffer),
  `Instance=` ≤31 chars (gMotor 32-byte name buffer), layout IDs ≤16 chars.
- **Rendering artefacts:** exact coincident same-normal triangles (≤2 mm vertex
  match, `|dot|≥0.99`) on front/back sign clones cause flicker; CSP
  `SHADER_REPLACEMENT`/`MESH_ADJUSTMENT` rules must be honored for alpha-test
  trees, signs and decals; inactive KN5 nodes must stay `Render=False`.
- **Road surface:** `road_smooth.py` applies a C2 triweight quadratic MLS filter
  in Y (radius `σ = 8 × value`, default 4 m) to remove laser-scan micro-bumps
  for **GTR2's single-point HAT raycaster** while preserving hills and camber.

## Parallelism pattern (`parallel.py:15-74`)

`ordered_map(fn, items, jobs, tmp)` uses a `ThreadPoolExecutor`, caps default
jobs at half the CPUs / at most 6 / free-memory ÷ 2.5 GB, gives each task its
own scratch subfolder to avoid temp-file collisions, preserves input order, and
runs everything serially when `jobs<=1`. Measurement: four texconv jobs finish
a 4096 texture in 16 s vs 60 s serial; six Blender jobs once consumed nearly
all memory on a 32 GB box. Directly relevant to our bounded-parallelism
backlog item, but note the different language/tier.

## Verification suite

`tests/test_ac2gtr2.py` has 27 tests covering GMT v2.10 conversion, MATH stages,
flat-tangent downgrade, face/normal rebuild, degenerate/oversized collision
face dropping, HAT/barrier/skybox handling, layout/Instance limits, menu image
staging, shadow modes, rF1 detection/v2.00 conversion, AIW grid/pit fallbacks,
CSP mesh/shader rules, coincident-face repair and CLI/dist packaging.

## Opportunities for our project (not implemented)

1. **Material/shader adapter (highest value):** our converters add missing GTR2
   keys but never remap rF1/GSCE custom shaders or stage slices; this is the
   most plausible remaining gap for in-game acceptance. Reimplement the
   *facts* independently (GPLv3). Measured targets: 56 stock GTR2 shader labels;
   seeded 10-archive samples found 38 non-stock rF1 strings (`L0SPECULARMAPT0`),
   34 GTL (`L1DIFFUSET0T1XT2`) and 942 GSC across 9 labels, dominated by
   `L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0` (636) — full table in
   `docs/open-issues-research.md`.
2. **Runtime-safety validator:** add checks for degenerate/needle triangles,
   >200 m off-road HAT geometry, pitspots ≤60, non-empty grid/teleport, and
   32/31-char path/Instance limits before claiming acceptance.
3. **HAT strategy:** do not try to reproduce the long-triangle tail blindly;
   treat it as a crash hazard and focus on faithful *near-road* heights.
4. **Missing textures:** neutral DXT1 placeholders are an option for our 44
   unresolved refs, but they change semantics and need an explicit decision.
5. **Volvo/Automobilista support:** multi-layout isolation and venue
   sanitization address part of our documented coverage limits.
