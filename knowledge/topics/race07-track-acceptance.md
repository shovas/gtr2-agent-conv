# Race07 track acceptance findings (2026-12-08 to 2026-12-10)

## Client-loadability pipeline for converted tracks

- **MAS type-0 file-type field**: stock GTR2 MAS archives carry a
  per-member file-type field (GMT 17, DDS 23/55|flags). `mas_tool`
  now preserves it; archives written with 0 are rejected
  ("Wrong GMT version"). See `docs/format-findings.md` §14.
- **Texture-record families**: standard (`0x20014`/6, gate 6→3) and
  alternate (`24`/`0xFFFFFFFF`, gate 2→1 / 16→1) with split-field
  join only for the alternate family. `race07_to_gtr2.py`.
- **Constructed texture names**: split fields `BASE\0DIGIT.EXT`
  resolve to concatenated / `%02d` / bare-basename forms; member
  names must be **uppercase** (CUBE registration is case-sensitive:
  `flag_tot00.dds` fails, `FLAG_TOT00.DDS` loads).
- **Counter-suffix fallback**: `FLAG_TOT.DDS` ships as
  `FLAG_TOT00.DDS` (Brno_2007/TEXTURES), packed under the requested
  name.
- **Multi-MAS registration**: declaring stock sibling MAS archives
  (shared `Skies_Central.gtr`/`TeamMaps2.GTR` + same-named stock
  location archives) in the converted `.trk` makes CUBE generation
  deterministic (7/7 vs 1/6 without). Encoded in `_rewrite_trk`.
- **Loose wheel copies**: pit-crew loader runs before the car MAS is
  registered; wheel-assembly GMTs + textures must exist loose beside
  the `.cas` (root only). `race07_vehicle_to_gtr2.py`
  `_emit_loose_wheel_copies`.
- **Material tiers**: `gmt_layout.normalize_material_tiers` rewrites
  starts contiguously (+flags 0x40 when tier3 present).

## Brno specifics (converted, client-tested)

- **Sky whiteout (root cause):** converted MAS packs Race07's
  8×8 DXT5 `skyboxi.dds` (genuine placeholder, 240 B) which
  shadows stock's 1024×128 DXT5 in the declared LowTex MAS
  (`MASFile=Brno.gtr` precedes `3Brno_LowTex.gtr`). Hypothesis;
  not yet visually confirmed (no successful cockpit entry this run).
- **Pit-box wedge (strong lead):** converted `.trk` declares
  `Instance=BRNO_COLLISION { Render=False MeshFile=BRNO_COLLISION.gmt
  CollTarget=True }` which stock lacks; CollTarget instances 414 vs
  354 (+60); 283 extra GMTs (crowd, twall, wallback) vs 99 missing.
- **Session-start race:** `FootController` (RTTI string at
  `0x66ea44`, vtable `0x66ea14`) creation at `0x5571e0` (caller
  `0x557a3e`, per-frame update path) stores unchecked `Bip01`
  bone-lookup results (`0x407790` over BST `[obj+0x1bc]/[obj+0x1c4]`,
  populated by vehgen from stock `.lma` registry) into `[this+0x10]`
  via `0x432420`; first getter update dereferences null
  (`0x432070`). Registry healthy (gdb: 43 lookups, counts 14–69)
  but creation races population. Driver GMTs md5-identical to stock.
  Entry rate ~3/~186 attempts; no converter-side dependency remains.
  Workaround: retry session entry.

## Curitiba (converted, client-tested)

- Loads and drives cleanly (entry + pit-lane merge at 7 m/s, no
  CUBE/material errors, no minidumps). Zero `0x200C8`-family
  texture records — supports the family/context discriminator above.

## Resolver gaps (remaining)

- Pre-fix batch: 126 distinct unresolved track texture names
  (66 absent from corpus, 60 present elsewhere).
- Post-fix full track pass (`wholegame_tracks2`, `--kind track
  --no-resume`, 2 jobs, 5400.5 s): 67/67 tracks converted, 0
  invalid/errors; **107 distinct** unresolved names, classified:
  (a) missing source — 44; (b) resolver gap worth fixing — 0
  (all 61 present-in-corpus names are ambiguous across tracks,
  so the corpus-wide basename index deliberately leaves them
  reported); (c) fragment artifact — 2 (`1.dds`, `2.dds`).
  Track-specific example `def_iga_brandsign_8x1.dds` (Brno_2010)
  is ambiguous across tracks, not uniquely resolvable.
- Resolver fixes landed: stem-presence skip (image files only),
  spaces in filenames, `.scn`/`.trk` mesh refs, sibling textures
  first, counter-suffix fallback with uppercase member names.
- Sky-placeholder skip (2026-12-10): tiny (<1024 B) sky-class
  members (`sky`, `cloud`, `star`, `skybox` tokens) are dropped
  when a stock sibling MAS archive ships a same-named member
  larger than 1024 B (Brno `skyboxi.dds` 240 B vs stock
  `SKYBOXI.DDS` 1024x128). Report counter `placeholder_skipped`;
  regression test in `tests/test_race07_pipeline.py`.

## Cadillac (converted car, client-tested)

- Session entry + cockpit + auto-mode engagement clean. Manual
  scripted engagement stalls deterministically (clutch-pulse
  sequence); auto mode (`Shift Mode=3`) + mouse throttle engages
  (rpm 3900–6500). Recorded as script/physics interaction
  limitation, not a converter defect.
