# Vehicle conversion and animation

- `.hdv` → `.hdc`: 233 shared keys; `convert_hdv_to_hdc()` preserves template
  comments, CRLF and GTR2-only keys. CLI: `--hdv-to-hdc`.
- ANI: 7,489 Object blocks and 1,576 Motions groups decoded; `validate_ani`
  checks bindings; `validate_ani_assets` resolves 1,652/1,652 stock references;
  conversion preserves the GTL Anderstorp reference set.
- FXM TRS keyframes decode; in-game playback untested.
- Variant teams rely on `.cas` `SearchPath` entries for shared meshes
  (declaration order, direct files only) and on `.hdc` `TireBrand` for a shared
  `.tyr`; both are now resolved conservatively (first matching search dir /
  unique corpus payload only).
- `.eng` / `.grb` value transfer: `text_convert.convert_phys_config()` replaces
  repeated-key blocks (`RPMTorque` torque curves; `ratio`/`bevel` tables within
  `[GEAR_RATIOS]` and `[FINAL_DRIVE]`) with the source's full set of lines and
  value-replaces single shared keys. Template-only keys, comments, section
  headers and CRLF are preserved. All corpora use 250-RPM torque grids with a
  car-specific maximum (33..45 points), so curves are transferred wholesale
  rather than resampled. 146 Race07 `.eng`/`.grb` files are JCA-wrapped and are
  decrypted transparently with `media_tool.decrypt_jca_text()`. CLI:
  `--phys-to-template`.

- **Independent physics checks**: `vehicle_physics_checks.py` derives power,
  per-gear theoretical speed, acceleration, suspension frequency and braking
  from transferred values. `.grb` files are selectable ratio pools: the fitted
  gears are `GearNSetting` indices into the flat `[GEAR_RATIOS]` list (verified
  in-range and strictly descending on all 44 Race07 cars with gear files), and
  `FinalDriveSetting` indexes `[FINAL_DRIVE]` with first-entry fallback when
  out of range. Taking the first pool entries had produced six near-identical
  F3000 ratios; the corrected set is 2.833 → 1.158 (257 km/h top gear).
  Converted Amazon: 200.6 hp derived vs 200 declared (0.3% error), 224.6 km/h
  top gear, no warnings; source torque curve and pools preserved.

Sources: `text_convert.py`, `simbin_text_tool.py`, `anm_format.py`,
`vehicle_physics_checks.py`.

## FootController 6-key fix vs RF1 `.hdv` (2026-12-11)

The 6 critical HDC keys appended by `_fix_hdc_tire_settings()` are:
`SpringMult`, `CGOffsetX`, `DamperMult`, `CorrectedInnerSuspHeight`,
`AllowNoAntiSway`, `RearAntiSwayRate`.

- RF1 `.hdv` files: 22/23 contain all 6 keys; `GameData/Vehicles/rF3/rF3.hdv`
  is missing only `CorrectedInnerSuspHeight`.
- Therefore no explicit `.hdc` emission is needed for the RF1 vehicle pipeline;
  the Race07 `.hdc` binary fix was required because those binary `.hdc` files
  lacked the keys (`gdb_key_values` returned 0 keys).
- RF1 vehicle batch (12 top-level dirs) converts cleanly (0 failed meshes);
  documented failure taxonomy: single class `physics_warning=missing .eng or
  .hdc` (RF1 uses `.hdv`).

## RF1 vehicle batch manifest (task #9, 2026-12-11)

Manifest: `${TMPDIR:-/tmp}/opencode/rf1_vehicle_batch/manifest.json` (12 top-level dirs:
FormulaIS, Hammer, Howston, NationalStockCar, PaceCar, Panoz, Rayzor, RebeZ, Venom,
ZR, rF3, rTrainer). All 12 convert cleanly (0 failed meshes); each carries the single
documented fidelity-gap warning `missing .eng or .hdc`.

Physics fidelity: all 23 source `.hdv` files have matching converted `.hdc` outputs
with identical key sets (0 dropped, 0 added).

## Physics key map across families (measured 2026-12-12)

Key sets read with `gtl.gdb_key_values` over the reference corpora:

| Family | Files | Non-empty | Distinct keys |
|---|---|---|---|
| RF1 `.hdv` | 23 | 23 | 396 |
| GSC `.hdv` | 2 | 2 | 314 |
| GTR2 `.hdc` | 44 | 44 | 236 |
| GTL `.hdc` | 42 | 42 | 255 |
| Race07 `.hdc` | 127 | 35 (binary format) | 247 |

RF1+GSC `.hdv` union (399 keys) vs GTR2 `.hdc` (236): **234 shared**, 165
`.hdv`-only (AI tuning: `abs`, `aiaimspeedsperwp`, `aicornerreductionbase`, ...),
2 `.hdc`-only (`bbodyleft`, `undertray11`). So `convert_hdv_to_hdc()` transfers
the shared keys and fills only the two GTR2-only keys from the template.

## Cross-family .hdv -> .hdc batch (2026-12-12)

`text_convert.convert_hdv_to_hdc()` against a stock GTR2 `.hdc` template:

| Corpus | Converted | Failed |
|---|---|---|
| TC 2000 | 11 | 3 |
| Superleague F2009 | 1 | 1 |
| Top Race 2009 | 1 | 1 |
| F1 2001 | 17 | 0 |
| F1 2002 | 15 | 0 |
| GameStockCar | 2 | 0 |
| NT2003 | 70 | 0 |

Total 117 converted, 5 failed. (The first F1 2001 count of 2 was a
case-sensitivity miss: 15 of its 17 `.hdv` files are uppercase `.HDV`.) All five failures are the same binary `.hdv`
variant: a text-like `//[[gMb1.002f (c)2007    ]] [[...]]` header followed by a
binary payload (not JCA - the first bytes are `//[[`). The text converter
handles only `key=value` text, so this binary variant is unsupported (documented,
not silently dropped). Bounded analysis (2026-12-12): the payload after the text header
has an index of coincidence of 0.0041 (random-like; English text is ~0.066), no single-byte
XOR key reveals known HDV plaintext, and there is no zlib stream - so it is compressed
or encrypted with a non-trivial scheme, not a simple transform.

## Physics checker on stock GTR2 data (2026-12-13)

`vehicle_physics_checks.py` on a stock GTR2 car (`GT/Ferrari 550 Teams`) derives
620.7 hp peak power from the torque curve, 1,180 kg mass and a six-gear ratio list -
sane values for the target format. Its single warning (`missing/invalid tire radius`)
is legitimate: that car directory ships no `.tyr` (tire radius is only checked when a
`.tyr` is present). `.tyr` files have no uppercase variants in the GTR2 corpus, so the
case-sensitive glob is safe.

## Audio configs in the vehicle pipeline (2026-12-13)

`convert_car()` carries `.aud` sound configs: Race07 Teams contain 137 `.aud` and no
`.wav` (the wave payloads live in shared sound archives, as in GTR2), and converted
outputs include them (RaceRoomTheGame 4, BMW 1, GTL 31 in the batch outputs). RF1 `.sfx`
is mapped to `.aud` on the way (see the `.sfx`->`.aud` section).

## NT2003 .hdv -> .hdc output check (2026-12-13)

All 70 NT2003 outputs parse with 234 keys each - the same key count as a stock
GTR2 `.hdc` (`CreationLister.hdc`). Note: `validate_gdb()` is a TRACK `.gdb`
checker (session keys); applying it to `.hdc` flags stock GTR2 files too, so it
must not be used for car physics files.


## `.veh`-family GTR2 packaging (2026-12-15)

`race07_vehicle_to_gtr2.convert_car()` now packages rFactor/GSC/AMS/SCE/Copa car
trees instead of copying `.veh/.hdv/.ini` files unconverted:

| Source | GTR2 output | Conversion rule |
|---|---|---|
| `.veh` | `.car` | merge referenced cockpitinfo keys (source keys win), rewrite HDVehicle/Graphics/Sounds/HeadPhysics refs, drop Cockpit/Cameras/Spinner/Upgrades/Rims refs; add `Driver1` from `Driver`, `Driver2=""`, derive `ExternalDriverPosition` from `Eyepoint` (stock median offset same X, Y−0.800, Z−0.094; reported), default `SteeringWheelAxis=(0.0,0.2,1.0)` when absent (reported) |
| `.hdv` | `.hdc` | `convert_hdv_to_hdc()` against stock GTR2 `.hdc`; rewrite `DamageFile`/`PhysicalModelFile`/`GearFile` to converted filenames, `TireBrand`/`Normal`/`RestrictorPlate` to converted stems; missing GTR2-only keys filled from template; binary `.hdv` variant remains unsupported |
| `*_engine.ini` | `.eng` | content classifies `RPMTorque` engine; `convert_phys_config()` transfers shared values + full torque curve into GTR2 `.eng` template |
| `*gears*.ini` | `.grb` | content classifies `[GEAR_RATIOS]`+`[FINAL_DRIVE]`; `convert_phys_config()` transfers ratio/bevel pools |
| `*damage*.ini` | `.dmg` | content classifies `[PHYSICAL]`/`[VERTEX]`; copied with GTR2 damage constants adapter |
| `*HeadPhysics*.ini` | `.hed` | content classifies `HeadMass`; copied; missing source ref falls back to stock shared `headphysics.hed` (reported) |
| `*susp*.pm` | `.sp` | same `[BODY]/[JOINT&HINGE]` syntax; renamed/adapted |
| `*tyres*.tbc` | `.tyr` | same slipcurve/compound syntax; renamed/adapted + `WetWeather=1` default |
| `.sfx` | `.aud` | existing `convert_sfx_to_aud()` mapping |
| `.gen` | `.cas` | `MASFile` refs rewritten to local converted `.gtr`; source MAS under car tree + ancestor/shared MAS (e.g. `StockV8.mas`, `vehicle_commonmaps.mas`, `cmaps.mas`) converted once; `SearchPath` gets GTR2 tokens; active `MeshFile=<TOKEN>` upgrade tokens resolved via `GEN=<TOKEN>=mesh` first definition in upgrade `.ini` (choice recorded in `gen_token_choices`); unreferenced Spinner `.gen` skipped |

- Source MAS member names are indexed (`.mts/.vrl` renamed `.gmt`) so CAS mesh
  refs inside converted MAS archives do not produce false unresolved refs.
- If no loose meshes/textures remain, the empty main `.gtr` is omitted and its
  dangling `MASFile` line removed. Otherwise main archive still holds loose files.
- `validate_output()` audits every `.gtr` archive, requires `.car/.cas/.hdc/.eng`,
  checks `HDVehicle/Graphics/Sounds/HeadPhysics` refs (stock-shared names allowed),
  and rejects stale `.mas/.gtl` or non-`.gtr` CAS references (external `.gtr`
  refs are warnings).
- **Verified samples**: RF1 `RF1Vanilla/GameData/Vehicles/rTrainer` — 24 cars,
  51 meshes, 167 archive members, 3 archives, 6 cas, 0 failed/unresolved, physics
  115 hp/573 kg/185.7 km/h top gear, 13 upgrade tokens (defaults reported), 6
  spinner gens skipped. GSC `GameStockCar/GameData/Vehicles/PaceCar/VectraGT_SC`
  — 117 meshes/243 members/4 archives, all physics/audio/graphics config formats
  emitted, clean validation, physics 302.4 hp/1,540 kg/0.34 m tire/5 gears.
  AMS `Automobilista/GameData/Vehicles/ARC_Camaro` previously lacked loose
  `.hdv/.gen/.sfx/.tbc/.pm` and failed validation; **2026-12-15 AMS embedded
  EXE decoding fixed it** (`.index` GUID map + `.keyMan` + LZMA), and the
  bounded `ARC_Camaro` batch is now clean: 20 `.car`/124 meshes/385 members/
  101 textures, 0 unresolved, audit-clean.
- **Source corpus completeness**: AMS 1,268/1,310 and SCE 502/503 `.veh` reference
  an `.hdv` absent from the installed loose corpus (92/27 unique basenames);
  GSC/RF1 `.hdv` refs resolve (0 missing). Embedded EXE overlays recover AMS
  to 1,307/1,310 core-complete (3 HDVehicle missing) and SCE to 503/503.
- **Upgrade visual variants (2026-12-15)**: `convert_car` parses upgrade
  `UpgradeClass`/`AIList`/`UpgradeType`/`UpgradeLevel` blocks and emits
  per-vehicle `.cas` files for differing `AIUpgradeClass` token selections
  (RF1 rTrainer `rtAdvanced` gets LCD/slick variant `.cas`, `rtSchool` shares
  default gauges/standard; 6 variants + 6 defaults). `GenString`/numeric tokens
  and upgrade `HDV=` physics lines remain open/unmapped.
- **Limits**: first-defined upgrade tokens still serve as fallback when no
  AIUpgradeClass selection applies; per-vehicle `GenString` visual variants are
  future work. `.cam` files copied but `Cameras=` dropped; `Upgrades=` behavior
  not translated; no in-game visual/audio acceptance (runtime blocked).


## Vehicle tooling expansion (2026-12-15)

- **Source VFS/embedded overlay**: `source_vfs.py` supplies lazy loose-file
  discovery, in-memory overlay mapping, auto/explicit GSC-family EXE embedded
  vehicle-config discovery/cache, virtual paths relative to `GameData/Vehicles`,
  provenance/collision reporting and a text sanity gate. `convert_car()` accepts
  `content_root`, `source_overlays`, `embedded_exe`, `auto_embedded`,
  `prefer_embedded`/`prefer_overlay`; both vehicle CLIs expose corresponding
  flags. SCE embedded configs (131), Copa (17) and AMS (364 embedded entries
  covering 1,307/1,310 vehicles) decode and overlay cleanly. **AMS solution
  (2026-12-15):** `.index` contains a length-prefixed path↔GUID table (625
  entries) and `.keyMan` maps GUID→key; `resource_key_map()` resolves path keys
  and encrypted chunks are standard `lzma86head` (the old AMS no-decompression
  special case was wrong). All 365 AMS vehicle-config resources decode text;
  source_gap report `vehicle_source_gaps_post_ams_overlay_20261215.json`
  shows AMS 1,307/1,310 complete, 0 decode failures; `vehicle_batch --family ams
  --only ARC_Camaro` clean (20 cars/124/385/101) in
  `ams_arc_camaro_overlay_batch_20261215.json`. `gsc_exe_tool.
  decode_resources(container, predicate)` uses the index map with sequential
  fallback.
- **Per-vehicle visual `.cas`**: `convert_car` parses `UpgradeClass`/`AIList`/
  `UpgradeType`/`UpgradeLevel` blocks and per-`.veh` `GenString` numeric tokens
  (`<123>`/`<456>` etc; e.g. `CRUWHT` -> `CRU`/`WHT`), emits deduplicated
  per-vehicle `.cas` variants and rewrites `.car` `Graphics=`. RF1 rTrainer
  produces 6 `rtAdvanced` variants while `rtSchool` shares default gauges/standard;
  Copa `Marcas` (17 cars/781 meshes/1,003 members) audit-clean with 0 unresolved
  refs after numeric-token resolution. Upgrade `HDV=` physics lines and other
  style/name token forms remain open.
- **BMW/legacy archive refs (2026-12-15)**: `.bmw` archives are now handled
  like `.gtl`/`.mas` in the `.veh`/car conversion loop and `MASFile=` rewrites
  (converted to `.gtr`; unresolved `.gtl`/`.bmw` extension fallback). Shared
  local `STEX.gtr`/`TALENT.gtr` in a car package are included in semantic mesh
  resolution (missing shared archives classify meshes external). BMW M3
  Challenge full `vehicle_batch --source-compare` clean: 2/2 dirs, 17 `.car`,
  57 meshes, 305 archive members (6 `.gtr`), 0 unresolved/failed; report
  `bmw_full_batch_20261215.json`. Quick regression tests added.
- **Batch/audit/install**: `vehicle_batch.py` supports resumable JSON
  manifest/report batches by named family or explicit root (`--limit`, `--only`,
  `--dry-run`, `--no-resume`, `--jobs`, `--output-dir`, overlay/content-root,
  `--source-compare`). `vehicle_package_report.py` audits car/CAS/archive/mesh/
  material closure plus physics parse/validators and source torque/gear/mass
  preservation. `install_tree.py` validates and assembles car/track packages into
  `GameData/Teams` / `GameData/Locations` with dry-run/conflict/manifest support
  (class/talent/series metadata wiring remains open). Real bounded reports in
  `../gtr2-project-archive/conversion-reports/vehicles/`: Copa `CamaroSS_SC`
  1/129/231 clean; Copa `Marcas` 17/781/1,003 clean; SCE `F_Classic` 14/86/300
  clean; RF1 `rTrainer` 24/51/167 clean; all source physics preserved.
- **Audio/UI game-sound resolution + bounded staging (2026-12-16)**: `audio_ui_inventory.py`
  discovers game-level `Sounds`/`Audio`/`UIData` roots, indexes sound media and
  archives, strips `.aud` `:V=` path modifiers, and classifies refs as
  local/game-sound/external. Fresh 24-family report
  `conversion-reports/vehicles/audio_ui_inventory_20261216.json`: 27,881 refs,
  26,337 resolved against 9,663 game sound media files, 1,544 external/missing,
  1,982 `.hdr/.dat` pairs, 103 game UI assets (RF1 1,882/1,900, Race07
  16,073/16,120, GTL 3,165/3,166, GTR1 1,896/1,896, NSR 424/424).
  `stage_audio_assets()` / CLI `--stage-audio-to TARGET_GAMEDATA` copies only
  referenced WAV media into `TARGET_GAMEDATA/Sounds` preserving normalized ref
  paths with SHA-256 hashes, max-files/max-bytes bounds, duplicate/conflict/
  ambiguous/missing/archive-member reporting, overwrite control and UI summary.
  Real probes: Race07 Amazon 64 files/48,599,276 bytes (61 duplicate refs, 0
  missing; `audio_ui_stage_race07_amazon_20261216.json`), GSC VectraGT_SC 1
  file/450,246 bytes + 40 missing source refs (`audio_ui_stage_gsc_vectra_20261216.json`).
  UI/gauge conversion remains inventory-only; stock UIData/Music/Sounds install
  wiring is N8.
- **Audio/UI inventory & comparison (2026-12-15)**: `audio_ui_inventory.py`
  scans loose `.aud/.sfx` maps JCA-aware, counts WAV/MP3/UI/UIData/Sounds
  assets and validates path/numeric rules; counts bare media-like `.sfx` refs
  used by F1/NASCAR. `compare_trees()`/`--converted-root` report source vs
  emitted config/ref/warning deltas. Archived reports:
  `audio_ui_inventory_20261215.json` (24 families; Race07 137 configs/12,131
  refs, RF1 19/1,900, GTL 31/1,374 + 95 UI) and
  `audio_ui_comparison_20261215.json` (RF1 `rTrainer` 115/115 refs, GSC
  `VectraGT_SC` 42/42 refs, both valid, 0 converted warnings). Source WAVs
  mostly live in external/shared sound archives; UI/gauge/sound-bank packaging
  remains open.
- **Full RF1/GSC/Copa/BMW batches (2026-12-15)**: `vehicle_batch --source-compare`
  clean on RF1 full 13/13 model roots (272 cars, 1,535 meshes, 4,127 members,
  527 textures; 12 non-fatal hdc refs/1 veh ref/1 gear warning), GSC full 2/2
  (35/221/669/204), Copa full 2/2 (18/910/1,234/52, 120.4 s), and BMW full 2/2
  (17/57/305). Fixed `_classify_config` to ignore `SFX=...RPMTorque` in
  `*_Upgrades.ini` (was creating spurious `.eng` and false source-compare
  failures on Rayzor/Rhez/Venom). Reports under archive `vehicles/*_full_batch_20261215.json`.
- **Media extension gap inventory (2026-12-15)**: `media_gap_report.py`
  (loose + bounded sampled MAS member extensions across 25 titles, status notes
  for supported/partial/unsupported media categories); archived report
  `conversion-reports/media_gap_20261215.json`. Bink/video unsupported,
  NASCAR `.hdr/.dat` sound-bank packaging partial, UI mostly inventory-only.
- **Vehicle source-gap taxonomy (2026-12-15)**: `vehicle_source_gap_report.py`
  scans model roots via `SourceVFS` (loose + EXE overlays) and resolves per-.veh
  core refs without conversion. Current archived report
  `vehicle_source_gaps_post_ams_overlay_20261215.json`: SCE 503/503 core-complete
  via 126 embedded entries, Copa 18/18 (17 embedded), GSC 35/35, RF1 271/272,
  **AMS 1,307/1,310 via 364 embedded entries (0 decode failures)**; older
  `vehicle_source_gaps_20261215.json` records the pre-fix AMS 42/1,310 baseline.
  Fixed explicit-extension ref resolution (`Missing.hdv` no longer matches
  `Missing.veh`). SCE representative `F_Extreme` batch clean via embedded overlay:
  24 cars/103 meshes/464 members/193 textures/0 unresolved
  (`sce_fextreme_batch_20261215.json`).
- **Audio/UI per-family gap table (2026-12-15, archived report; counts before some
  later batches)**: `audio_ui_inventory.py` measured 24 families: Race07 137
  configs/16,120 refs, GTL 31/3,166 (+95 UI), RF1 19/1,900, GTR1 19/1,896, Volvo
  9/963, RaceRoom1 4/355, RaceRoom2 7/713, AMS 6/532, NSR 5/424, Superleague 3/191,
  TC2000 2/153, TopRace 3/193, Lexus 2/147, GSC 2/142, SCE 2/130, Copa 1/42, BMW
  2/190, F1 2001/2002 1/50+79, NT2003 1/60, F1 2000/F1CS2000/F1C/NT2004 0; all path
  refs classify external/shared (local 0), UI assets only GTL 95, F1 2002 26, NSR 4;
  audit warnings for AMS 4, NSR 5, F1 2002 1, Lexus 1, Superleague 1, TopRace 1 from
  strict `AUD_NUMERIC_BOUNDS` (source range differences e.g. engineshape 0.67-0.83,
  engineambient 0.5, enginerange 105). Real converted RF1 `rTrainer` (115 refs) and
  GSC `VectraGT_SC` (42 refs) preserve refs with 0 warnings
  (`audio_ui_comparison_20261215.json`); UI/gauge/sound-bank wiring remains open.
- **Inventory/compatibility tools**: `audio_ui_inventory.py` scans loose
  `.aud/.sfx`, media/UI/UIData/Sounds counts and JCA-aware path-map validation
  (archive report `audio_ui_inventory_20261215.json`); `physics_compat_report.py`
  compares source key sets/numeric envelopes vs stock GTR2
  `.hdc/.tyr/.dmg/.hed/.sp/.eng/.grb` (refreshed post-decrypt report
  `physics_compat_post_decrypt_20261215.json`, generated summary
  `docs/physics-compatibility.md`; flags many out-of-stock-envelope fields for
  unit/range review; no speculative rescale); `scgt_vehicle.py` parses SCGT
  `VEHICLE.MAS` `.VEH/.VHS` INI configs and pairs 56 cars x 6 CDB VRLs (0
  structural problems; `scgt_car_to_gtr2.py` maps explicit `.VEH` fields + CDB
  VRLs to GTR2 templates and converts 56/56 packages strict-valid/audit-clean
  with 13 applied/70 unmapped mappings per car; `scgt_all_vehicles_20261216.json`,
  `scgt_vehicle_physics_mappings_20261216.json`; archive
  `scgt_vehicle_probe_20261215.json`).
- **Talent/class metadata + install (2026-12-15)**: `vehicle_metadata_report.py`
  audits `.car/.veh` class/team/driver/number metadata and `.rcd` driver/talent
  trees (`parse_rcd`/`validate_rcd`/`validate_rcd_numeric`, JCA-aware).
  `install_tree.py --talent-source` validates and installs only valid `.rcd`
  files into `GameData/Talent` preserving subdirs. Archived 24-family
  `metadata_talent_audit_20261215.json` (all local `.rcd` valid; e.g. RF1 232,
  Race07 342, GTL 98, AMS 1,082) and real GSC `VectraGT_SC` + `Velopark` +
  `Talent/StockV8` install report `install_tree_gsc_20261215.json` (installed 3
  items/59 files/167,080,508 bytes, 0 problems). Global class-filter/session/
  series/championship `.gdb`, UI and shared stock dependencies remain open.
- **Upgrade HDV physics variants (2026-12-15)**: `_parse_upgrade_file` captures
  UpgradeLevel `HDV=` lines; `apply_hdv_upgrade` applies section assignments and
  numeric `*=`/`+=`/`-=` scalar/tuple operators to base `.hdv` and referenced
  engine `.ini`; `convert_car` emits deduplicated per-vehicle `.hdc`/`.eng`
  variants and rewrites car/hdc refs. RF1 rTrainer `rtAdvanced` gets 1 hdc + 1
  engine variant (TireBrand/setup/EngineInertia/RevLimitRange/Fuel/Lifetime);
  full RF1 13/13 remains clean with variants for Hammer/Howston/Rayzor/Rhez/
  rTrainer etc. Virtual engine keys absent from source (`GeneralTorqueMult`,
  `GeneralPowerMult`, `GeneralEngineBrakeMult`, `TorqueCurveShift`) are reported
  in `unresolved_upgrade_hdv`; duplicate physics lines (`RPMTorque`) preserved.
- **Full SCE batch (2026-12-15)**: `vehicle_batch --family sce --source-compare
  --jobs 4` completed 21/21 roots, 503 cars, 3,617 meshes, 8,584 archive
  members, 2,473 textures in 250.1 s (`sce_full_batch_20261215.json`). 20/21
  models strict-valid+audit-clean with source physics preserved and 0 converter
  unresolved refs; `F_Vee` residual is source-side: `FVee.mas/F_VEE_CPIT_BODY_A.GMT`
  fails geometry gate (skip=4 decrypt -> old-layout GMT, 0 submeshes/0 faces),
  yielding 2 unresolved CAS refs in its 2 GenString variant `.cas` files.
  Duplicate empty `GenString=` placeholder parsing fix resolved 66 `<1>`
  wheel-token refs; `failed_archive_members`/`failed_meshes` now report source
  archive conversion failures.
- **AMS complete-vehicle subset batch (2026-12-15)**: 4 roots/42 core-complete
  cars (CART_Extreme/1998 29, PaceCar/CamaroSS_SC 11, F_Truck_SC 1, Mini_SC 1)
  converted with `--source-compare --jobs 2` (126.9 s): 891 meshes/1,781 archive
  members/207 textures, 0 converter unresolved refs; 2/4 clean (`CamaroSS_SC`
  11 cars/136 meshes/346 members; `F_Truck_SC` 1/45/84), 2 source-side invalid
  (CART_Extreme 34 unresolved glass refs from 11 failed members; Mini_SC 3 glass
  refs from 3 failed members). All 15 failed source members across 5 archives
  classify `encrypted_no_submeshes` in `ams_subset_failure_triage_20261215.json`.
  **AMS EXE config blocker solved later on 2026-12-15:** `.index` path→GUID +
  `.keyMan` GUID→key + LZMA decoding recovers all 365 config resources (0 decode
  failures), raising source-gap completeness to 1,307/1,310 and making
  `ARC_Camaro` strict-valid/audit-clean (20 cars/124 meshes/385 members/101
  textures, 0 unresolved). Full AMS corpus batch rerun remains the next step.
- **Combined GameData install-tree audit (2026-12-15)**:
  `install_tree.audit_install_tree()` / `--audit-existing` inventories Team car
  metadata/class tags, audits track packages with `Locations/shared`, validates
  Talent `.rcd`, checks expected global/shared files, matches class tags against
  root/track/championship `.gdb` with boundary-safe regex, inventories
  session/championship/parent UIData/Music files, and reports case-insensitive
  collisions. Stock GTR2 control (`install_tree_stock_control_20261215.json`):
  4 car packages/145 cars/79 classes (root 48, track 22, championship 30; 14
  tags not in those GDBs), 15 tracks/34 TRKs/12,197 mesh refs, session 9 root
  GDBs/34 track GDBs/42 championship GDBs/126 files, Talent 223/223 valid,
  parent UIData 16/Music 7, 0 track problems/collisions; global gaps `UIData`/
  `Music` inside GameData (normal game-root siblings).
- **Converted track package audit sample (2026-12-15)**: bounded audit of
  generated GSC Velopark, GTR Anderstorp, GTL Anderstorp and RF1 Joesville
  packages (scratch cleaned): 4 packages/6 TRKs/3,248 TRK mesh refs/6 AIWs/6
  GDBs/20 sampled GMTs → 0 missing MAS/meshes, 0 AIW/GDB/GMT/HAT problems, 0
  material warnings (`converted_package_audit_sample_20261215.json`). All 4
  omit `.hat` (normal; generated on first load), and RF1 whole-game archives
  live in parent location dir (audit with `content_dir=<location>`). Remaining:
  broader converted/combined-install audits and material fidelity diagnostics.
- **Track metadata delta report (2026-12-15)**: `track_metadata_delta_report.py`
  compares source vs converted AIW/GDB/TRK/HAT keys and classifies design drops
  (rFactor-only AIW tags, SCN->TRK schema) vs unexplained drops, same-layout
  stock gaps, and HAT candidates. Sample GSC/GTR/GTL/RF1 report
  `converted_track_metadata_delta_20261215.json`: all 4 clean; no GDB/TRK drops;
  GSC/RF1 AIW only design drops + `wp_event`; GTR/GTL source-side optional
  stock missing weather/lighting keys; Anderstorp stock HAT candidates recorded.
- **Extended track audit/delta 9-family sample (2026-12-15)**: additional
  F1 2000 MONTREAL, F1 2001 Austria, F1 2002 Hungary, Superleague Jarama,
  Lexus OrchardLake packages audited/compared; combined with prior 4 families
  = 9 packages/11 TRKs/4,498 mesh refs/45 sampled GMTs, 7/9 packages clean,
  9/9 metadata delta clean. Source-side residuals: F1 2000 AIW `wp_score`
  1,008 warnings; F1 2001 Austria missing `tyres09.gmt`. Reports
  `converted_package_audit_extended_20261215.json` and
  `converted_track_metadata_delta_extended_20261215.json`.
- **Track audit/delta extension 2 (2026-12-15)**: added Copa Velopark2,
  TC2000 Chaco, Top Race Interlagos, AMS Velopark converted samples; all 4
  audit+delta clean. Combined 13-family sample: 15 TRKs/7,605 mesh refs/65 GMTs,
  11/13 packages clean (source-side F1 2000 wp_score + F1 2001 tyres09 only),
  13/13 metadata delta clean; AMS generation recorded 34 known source-member
  geometry-gate rejects. Reports `converted_package_audit_extended2_20261215.json`
  and `converted_track_metadata_delta_extended2_20261215.json`.
- **NASCAR/NT2003 parent-layout fallback (2026-12-15)**: `track_to_gtr2.py`
  now falls back to a unique parent-location AIW/CAM when a layout subdir
  ships only SCN/GDB/CIN (verified on NASCAR SimRacing Nazareth and NT2003
  Homestead_Miami); layout-local configs always win, tests in
  `test_track_to_gtr2_fallback.py`. Both converted packages audit+delta clean
  (`converted_package_audit_extended3_20261215.json` /
  `converted_track_metadata_delta_extended3_20261215.json`); combined sample
  now 15 packages/13 audit-clean/15 delta-clean.
- **Track source-gap preflight (2026-12-15/16)**: `track_source_gap_report.py`
  audited 21 track roots/662 layout dirs: 495 direct + 137 parent-AIW/CAM-
  fallback convertible, 30 no-AIW, 52 locations with no loose configs; Race07
  71/72 direct; NASCAR SimRacing 98 fallback; NT2003 39 fallback+1 direct.
  Archive-only MAS member probe: NT2004 0 config members across 119 archives
  (no loose/archive layout metadata); SCGT `dat/Scene.mas` 160 old `.scn`/27
  track `.aiw` (13,809 waypoints; corrected from earlier slot-only probe) +2
  terrain/5 `.prt` + `VEHICLE.MAS` 56 `.veh`/1 `.vhs` (custom extraction/mapping
  required; `scgt_scene.py` parses/classifies and synthesizes GDB metadata;
  report `conversion-reports/tracks/scgt_scene_mas_probe_20261216.json`). Report
  `conversion-reports/tracks/track_source_gap_20261215.json`.
  **F1C/NT2004 RAR config archives (2026-12-16):** `config_archive.py` detects
  RAR4 archives misnamed `main.dmp`, extracts selected subtrees with `unar` to
  disposable scratch, and builds per-model `SourceVFS` overlays;
  `vehicle_batch.py` auto-detects them (`--config-archive` override). Full clean
  batches: F1C 44/44 roots/88 cars/5,154 meshes/18,174 members/352 textures
  (33.36 s; `f1c_all_vehicles_20261216.json`, 21 non-fatal gear-ratio warnings)
  and NT2004 68/68 roots/68 cars/9,540 meshes/18,279 members/1,058 textures
  (42.84 s; `nt2004_all_vehicles_20261216.json`), both 0 invalid/audit problems.
  Those RARs also carry track configs (F1C 68 AIW/71 GDB/68 SCN/67 CAM/67 CIN;
  NT2004 26 AIW/42 GDB/38 SCN/25 CAM/37 CIN); `rar_track_to_gtr2.py` converts
  the Circuits/Tracks subtrees: **F1C 67/67 layouts/431 archives/72,723 AIW
  waypoints/37,630 mesh refs/0 audit problems** (417.45 s; 1 advisory material
  warning; `f1c_track_config_overlay_20261216.json`) and **NT2004 37/37 event
  layouts/172 archives/34,322 AIW waypoints/17,701 mesh refs/0 audit problems**
  (80.75 s; 2 advisory material warnings; shared parent AIW/CAM fallback;
  `nt2004_track_config_overlay_20261216.json`). The 3 advisory material warnings
  (F1C BLUE GRAVEL in ALPHDT06.gmt, NT2004 GREENTARMAC in BLDG11.gmt) are triaged
  source-side no-rename in `material_warning_triage_f1c_nt2004_20261216.json`.
  `track_audit_harness.py` now has `f1c`/`nt2004` converters with a scoped
  metadata-delta source view (layout configs + unique parent AIW/CAM): F1C Sepang
  and NT2004 Pocono harness cases are clean (AIW/GDB key drops 0 unexplained;
  NT2004 10 source-only AIW tags classified as rFactor-only design drops; TRK
  SCN->TRK schema drops 0); aggregate `track_audit_harness_f1c_nt2004_20261216.json`
  (cumulative 26 cases: 21 clean + 5 classified residuals). **All-layout batch
  2026-12-16:** `layout_detail_groups()` documents 40 groups × 4 trailing detail
  SCNs (SCN4 highest detail) and `convert_all_layouts()` / `--all-layouts`
  converted 40/40 SCN4 layouts (27,061 VRL→GMT per self-contained package, 5,113
  copied members, 21,359 TRK instances, 40/40 audit-clean, 127.66 s; source-side
  VEGA/FNCE02 omitted in VEGA4/VEGN4, RMSP4 xpitin skipped;
  `conversion-reports/tracks/scgt_track_all_layouts_20261216.json`).
- **Legacy car conversion fixes + full batches (2026-12-15 evening)**: loose
  old-layout/GSC-encrypted `.gmt` car files now convert via `track_to_gtr2._convert_member_bytes`
  instead of being copied raw (fixed 118+ bad-magic members in Top Race); gMb1.002f
  encrypted `.hdv/.ini/.pm/.tbc` configs decrypt via `isi_gm_crypt` in `convert_car` and
  `vehicle_package_report` (fixed TRV6/TC2000/Superleague physics); mid-name `<N>`
  style tokens (`..._STYLE<1>_LF_A.gmt`) resolve numbered local/archive/corpus variants
  in converter and auditor (GTL 0 unresolved). Full batch reports:
  `gtl_full_batch_20261215.json` (29/29 roots, 96 cars, 3,607 meshes, 13,903 members,
  201 textures, 0 invalid), `gtr1_full_batch_20261215.json` (19/19, 232 cars, 2,855
  meshes, 5,113 members, 960 textures, 0 invalid; 152 external/shared mesh refs),
  `toprace_full_batch_20261215.json` (2/2, 41/154/592/241, 0 invalid),
  `superleague_full_batch_20261215.json` (2/2, 19/128/445/91, 0 invalid, 3 non-fatal
  hdc refs), `tc2000_full_batch_20261215.json` (1/1, 36/277/685/185, 0 invalid),
  `lexus_full_batch_20261215.json` (1/1, 11/94/217/11, 0 invalid, 1 gear warning).
- **Physics checks**: `vehicle_physics_checks.py` now searches nested team paths
  recursively for `.eng/.grb/.hdc/.tyr` (multi-team trees such as Copa `Marcas`).
- **Typical commands**:
  - `python3 vehicle_batch.py --family copa --source-compare --report out.json`
  - `python3 vehicle_package_report.py <converted-tree> --source <source-dir> --json`
  - `python3 install_tree.py <GameData> --car <car-pkg> --track <track-pkg> --dry-run`
  - `python3 audio_ui_inventory.py --family rf1 --json`
  - `python3 physics_compat_report.py --family rf1 --family gsc --json`
  - `python3 scgt_vehicle.py ../isimotor/SportsCarGtUsa/dat/VEHICLE.MAS --cdb ../isimotor/SportsCarGtUsa/Mas/CDB.MAS`


### GTR1 material conversion + runtime load (2026-12-23)

- GTR1 GMT material records: 32-byte name at record start, `90 68` signature at
  +0x22, flags at +0x64, texture count at +0x6c, first texture name (32 bytes)
  at +0x70; texture metadata length varies (animation frame lists). Material
  starts are scanned via the signature and checked against the header count
  (`read_gtr1_materials`: 281/281 Ferrari_550, 269/269 sampled GTR1).
- `gtr1_to_gmt.build_gtr1_material_tail()` maps source names/primary textures
  onto stock GTR2 material records (the three image slots are set to the
  normalized primary ref; extensionless animated bases -> `<base>00.DDS`;
  the two procedural `MATH` slots remain stock; unknown -> `BLACK.DDS`).
  `track_to_gtr2._convert_member_bytes` passes vehicle
  image stems (`convert_car` pre-scan of car + Teams/Vehicles ancestor archives)
  so `RAIN_ANIM.TGA` resolves to `RAIN_ANIM00.DDS`.
- GTR1 `TALENT.GTR` carries generic `DRIVER_ARMS.DDS`/`DRIVER_BODY.DDS`/
  `DRIVER_HELMET.DDS`; source-material conversion resolves driver refs without
  injecting stock GTR2 textures. `race07_vehicle_to_gtr2` also normalizes legacy
  `ShadowObject=TRUE` to the GTR2 tuple and no longer injects all converted
  source archives into each CAS (prevents GTR2's 24-handle archive list
  corruption). Clean GT/Ferrari_550 smoke PASS (`PlayerFile::Restart` 8 s, 0
  minidumps, telemetry; drive view dark/opaque windows residual). Evidence
  `../gtr2-project-archive/runtime-evidence/gtr1-ferrari-550-runtime-load-20261223/`.

### GTR1 multi-texture record gate (2026-12-30)

- **Observed, source bytes:** `Estoril.gtr` (`a918fe8a…`) member
  `PITLANE01.GMT` (`e0facd87…`) has `ROADPIT` at file `0x2502`, `ntex=3`,
  next material at `0x266e` (364-byte span = 112 + 3×84). Its names begin at
  material `+0x70`, `+0xc4`, `+0x118`: `ROADPIT.TGA`, `ROADBMPA.TGA`,
  `ROADBMPB.TGA`. `Anderstorp.gtr::BLENDS1.GMT` independently has the same
  three-name/364-byte shape; `Barcelona.gtr::GARAGEWINDOWS.GMT` has two
  names/280-byte span. `Estoril.gtr::A10HOUSE.GMT` is a one-name/196-byte
  control. Exact hashes and offsets: `../gtr2-project-archive/conversion-reports/
  tracks/gtr1_multitexture_grammar_20261230/report.json`.
- **Inferred boundary, limited scope:** the sampled two/three-texture records
  follow 84-byte per-texture strides. Some single-texture records have extra
  trailing data, and a material's final span need not end at the final texture
  record. Do not apply a universal fixed-length parser without a boundary and
  count check.
- **Unknown role:** source ordinal positions do not prove correspondence to
  GTR2 `DiffuseMap`, `SpecularMap`, and `BumpMap` slots. The current stock
  `M-FPDriver2.gmt` template has those three image roles plus two `Math`
  sentinels, but no source shader identifier or controlled visual result maps
  source records 1/2 to the latter two image roles. Hold material-stage
  conversion until such evidence exists; preserve the primary-only output and
  label its fidelity limitation.
