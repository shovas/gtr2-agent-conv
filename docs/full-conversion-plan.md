# Full Conversion Tooling Plan — ISIMotor Lineage -> GTR2

Planning baseline: 2026-12-03; **reconciled 2026-12-12** against verified state.
`docs/current-mission.md` is the authoritative live plan; this document keeps the
original per-simulator checklist and its checked-off progress.

Evidence-first. "Full conversion tooling" means repeatable, validated, documented offline
conversion plus runtime-acceptance evidence on a capable host. No in-game acceptance is
claimed until runtime evidence exists.

Legend: `[x]` done, `[~]` partial (verified slice done, remainder open), `[ ]` open.

## Cross-cutting prerequisites (all sims)

- [x] **Runtime acceptance harness (blocking gate) — protocol defined**: `docs/runtime-acceptance-harness.md`. UMU-Proton+DXVK path documented in `docs/gtr2-runtime-setup.md`; runtime evidence is partial (see `docs/current-mission.md` WS1).
- [x] **Definition of Done (DoD) — defined**: see `docs/runtime-acceptance-harness.md` per-sim DoD checklist and failure taxonomy.
- [x] **Common validators/gates**: `validate_conversion.py`, `validate_materials.py`, `validate_runtime_safety.py`, `conversion_status.py`; sim-specific checks added only with evidence.
- [x] **Artifact policy**: outputs to TMPDIR/explicit target dirs; no game data in repo; reproducible manifests/reports; `pre_push_check.py` + quick tests green before commits.
- [~] **Global blockers to track**: HAT semantics/split criterion, replay `small_b` identity, RaceGMT column 4, GSC opaque GMT/SCE key material, safe unresolved-ref auto-resolution (`docs/status-handoff.md`, `docs/open-issues-research.md`). Several are documented dead ends (`docs/negative-results-index.md`); unresolved-ref work has a bounded `local_dir` fix verified on Brno.

## Recommended execution order

1. Cross-cutting runtime harness + DoD (unblocks acceptance claims).
2. rFactor 1 / gMotor1 + GT Legends (most mature, highest reuse).
3. Race 07 family (good tooling base, known format gaps).
4. GSC family (crypto/opaque blockers; evidence-backed slices only).
5. GTR1 / BMW M3 / other ISIMotor offshoots (reuse-first after core pipelines stable).

## 1. rFactor 1 / gMotor1 -> GTR2

**Current state:** `rf1_to_gtr2.py`, `rf1_whole_game.py`, `text_convert.py`, MAS/SCN/AIW/GDB/TRK/GMT/physics bridging; whole-game runs and validation exist (16/16 locations, 0 invalid/errors).

- [~] Inventory RF1 variants/mod layouts (Locations/Vehicles/Teams, encryption, custom shaders); produce compatibility matrix. `docs/sim-inventory.md` has dry-run observations; vehicle inventory complete (272 `.veh`, 23 `.hdv`, 18 `.pm`, 47 `.gen`, 42 `.scn`).
- [x] Tracks/locations: `rf1_whole_game.py` converted 16/16 locations with 0 invalid/errors; SCN->TRK, AIW/GDB/TDF normalization, sky/weather/fog/light mapping, HAT/vis handling implemented; unresolved-ref handling evidence-backed; tree/material/AIW validators run. Runtime load on capable host remains under WS1.
- [~] Vehicles: GEN/VEH/HDV/TBC/PM/INI/CAS/skins handled by the shared `convert_car()`; 23/23 `.hdv` pairs keep identical key sets; 2026-12-15 `.veh` packaging converts `.veh/.hdv/.ini/.pm/.tbc/.gen/.sfx` to validated GTR2 car configs/archives, and the **full 13/13 model-root batch** is clean: 272 `.veh`→`.car`, 1,535 meshes, 4,127 archive members, 527 textures, 0 invalid, source physics preserved, per-vehicle upgrade `.hdc`/`.eng` variants emitted (rTrainer 1+1 etc.); stock-shared `DamageFile=damage`→`damage.dmg` fallback 27x; 2 parent-shared `.hdc` refs + 1 `.veh` ref + 1 gear-ratio warning + 1 failed mesh group/30 source-side `rF3.mas` members classified (`rf1_post_damage_fallback_20261215.json`). Remaining: virtual upgrader engine modifiers/style tokens, audio/UI/talent packaging, runtime acceptance.
- [~] Audio/media/UI: sounds, UI/icons/menu entries, talent/RCD where applicable.
  Inventory (2026-12-12): Sounds = 517 `.wav` + 4 `.sfx` + 1 `.txt`; UIData = 9 `.wav`,
  7 `.txt`, 6 `.mas`, 4 `.uit`, 4 `.ico`, 3 `.bik`; corpus 23 `.sfx`, 0 `.aud`, 526 `.wav`.
  `.sfx`->`.aud` mapping implemented (`text_convert.convert_sfx_to_aud`) and wired into
  `convert_car()` (verified on RF1 Hammer -> `Hammer.aud`, 91 kept / 73 filled / 0 missing).
- [x] Whole-game batch: resumable manifest, per-item status, dry-run, bounded parallelism, failure taxonomy; regression corpus from representative samples.
- [ ] **DoD:** selected RF1 sample set offline-clean; at least one track and one car load/run in GTR2 on capable host with evidence.

## 2. GT Legends -> GTR2

**Current state:** `gtl_to_gtr2.py`, `gtl_whole_game.py`; close to GTR2-era formats.

- [~] Inventory GTL-specific deltas vs GTR2 (classes, HDC/physics, sounds, shaders, trackside objects). GTLSteam dry-run 11 items/0 errors verified; delta audit pending.
- [~] Tracks: whole-location conversion across all GTL locations verified (11/11); HAT/AIW/TRK/GDB parity checks and evidence-based material/shader translation remain.
- [~] Vehicles: VEH/HDC/skins/talent/sounds/classes; physics mapping with documented approximations; GMT/cockpit/gauges/wheels/damage/LOD checks. 2026-12-12: `convert_car()` on GTL Teams -> 96 car stubs, 201 archive members/textures, 0 failed meshes.
- [x] Packaging/batch: resumable whole-game driver, manifests, validation reports.
- [ ] **DoD:** GTL sample track+car load in GTR2 on capable host; offline batch report clean or with classified known limitations.

## 3. Race 07 / GTR Evo / STCC / WTCC / RaceRoom family -> GTR2

**Current state:** `race07_to_gtr2.py`, `race07_whole_game.py`, `race07_vehicle_to_gtr2.py`, RaceGMT/MTS work, texture/media tooling; RaceRoom converter `raceroom_to_gtr2.py`.

- [~] Inventory variant matrix (Race07Complete, GTR Evo, STCC, WTCC, RaceRoom): encryption, PSSG/MTS/RaceGMT variants, audio, classes. RaceRoom/Volvo GMTs decrypt via JCA keys; RaceGMT decoded.
- [x] Tracks: 67/67 Race07 tracks converted and validated whole-game; unresolved refs classified (107 distinct: 44 missing source, 61 ambiguous cross-track, 2 fragment artifacts); RaceGMT/MTS/GMT bridge coverage documented; AIW/TRK/GDB/weather/lighting/HAT handling implemented. Runtime acceptance remains under WS1.
- [~] Vehicles: 33/33 cars converted and validated; skins/teams/classes handled; physics mapping documented (6 critical HDC keys fix verified). Sounds/UI assets remain.
- [~] Known blockers: RaceGMT column 4 / unknown fields documented as dead ends pending discriminating evidence; FXM/animation binding runtime validation pending.
- [x] Batch/reporting: resumable whole-game conversion, per-item manifests, failure categories.
- [~] **DoD:** representative Race07-family track+car offline-validated; car accepted by client (binary patch evidence); track runtime smoke partially evidenced (session entry, on-track blocked by runtime stability).

## 4. GSC / Stock Car Extreme / Copa Petrobras de Marcas / Automobilista family -> GTR2

**Current state:** GSC GMT decode/re-encrypt paths, JCA/ISI crypto tools, corpus measurements; `batch_convert.py --family gsc` covers 7 corpora (the four GSC titles plus Top Race 2009, Superleague F2009, TC 2000).

- [x] Inventory per-title crypto/keys/container variants (JCA, ISI GM, SCE/GSC opaque GMTs): all seven gsc-family corpora verified with the ISI skip=4 member decoder; JCA keys documented in `jca_crypt.py`.
- [~] Crypto/material access: supported decrypt paths with tests; unsupported/unknown keys explicitly marked; no key material shipped or guessed.
- [x] Tracks: GameStockCar whole-game 10/10 locations converted; GSC-family full batch COMPLETE: 182,709 scanned -> 177,599 written, 177,599 unique files on disk (EXIT=0); track packages complete for AMS 122/122, SCE 70/70, Top Race 24/24, TC 2000 24/24, Superleague 6/6, Copa 6/6, Lexus 3/3. GSC-specific shader/material naming remains documented as a dead end for the dominant road shader.
- [~] Vehicles: 2026-12-15 `.veh`/`.hdv`/`.ini`/`.gen`/`.pm`/`.tbc`/`.sfx` → GTR2 packaging implemented (`.car/.hdc/.eng/.grb/.dmg/.hed/.sp/.tyr/.aud/.cas` + shared `.gtr`) with per-vehicle upgrade/GenString visual `.cas` variants and upgrade `HDV=`/engine variants; embedded EXE overlays decode SCE (131), Copa (17) and **AMS (364 embedded entries, all 365 config resources; 1,307/1,310 core-complete)** configs. Full post-packaging batch/audit reports clean: GSC 2/2 model roots (35 cars/221 meshes/669 members/204 textures), Copa 2/2 (18/910/1,234/52), SCE 21/21 (503/3,617/8,584/2,473; 20/21 clean, `F_Vee` source-side zero-face member), RF1 13/13 (272/1,535/4,127/527), BMW 2/2 (17/57/305), AMS `ARC_Camaro` (20/124/385/101 clean). Remaining: full AMS batch, legacy post-packaging family reruns (N3/N9/N30), virtual engine modifiers/style tokens, physics unit/range review (N6), audio/UI/talent wiring.
- [~] Validation: offline structural validation + strict multi-archive/no-car/stale-MAS rejection + differential checks on decrypted/decoded assets (500/500 GSC sample; 100/100 samples for Top Race, Superleague, TC 2000, Lexus); representative GSC car+track offline validation now exists (VectraGT_SC car + GSC 10/10/13/13 track packages).
- [~] **DoD:** representative GSC-family track+car offline-validated (VectraGT_SC + GSC track packages 2026-12-15; SCE/Copa/RF1 representative cars strict-valid + audited 2026-12-15); full-corpus vehicle completeness partly blocked on AMS embedded encryption/loose `.hdv` gaps; runtime smoke test pending capable host.

## 5. GTR1 / Power & Glory / BMW M3 Challenge / other ISIMotor offshoots -> GTR2

**Current state:** `gtr1_to_gmt.py` and format analysis exist; BMW M3 Challenge track path done; Lexus dry-run done. Reuse-first.

- [~] Inventory supported variants and file layout/encryption deltas vs RF1/GTL/GTR2. BMW `.bmw` = GMOTORMAS10 with GTR2-layout GMTs (26/26 same-name byte-identical); Lexus 1,712 GMT members; Superleague/TC2000/Top Race counted under the GSC family.
- [~] Tracks: MAS/GTR/GMT/SCN/TRK/AIW/GDB conversion; older GMT/texture/shader quirks -> GTR2-compatible outputs. BMW whole-game track 1/1 converted (0 invalid); Lexus 3/3 packages (1,603 converted, 0 failed); GTR1 14/14 locations packaged; **36,128/36,128 archive GMTs decoded including the 3 `GMOTOR_GMT_1.00` containers** (`gmt_semantic.read_gtr1_gmotor`; geometry/UV verified; Barcelona/Spa regenerated packages 0 failed/0 audit problems; `gtr1_gmotor_geometry_20261216.json`); GTR1 shared TRK names rewritten (`teammaps2.gtr`, layout `Skies_*`) and packages audited 0 missing refs.
- [~] Vehicles: older HDV/TBC/TGM conventions, cockpit/gauges/damage/skins via shared `convert_car()`; BMW M3 + Safetycar full 2/2 dirs strict-valid+audit-clean (17 cars/57 meshes/305 members/6 `.gtr`, 33 textures, source physics preserved); GTR1 full post-packaging rerun 19/19 model roots: 232 cars, 2,855 meshes, 5,113 archive members, 960 textures, 0 invalid/failed; 214 report-level unresolved CAS refs classified as 152 external/shared mesh refs by audit (0 package problems; `gtr1_full_batch_20261215.json`). Sports Car GT `VEHICLE.MAS` `.VEH/.VHS` configs are parsed and paired with CDB VRLs (56 `.VEH`/1 `.VHS`, 0 structural problems, 6 VRLs/car = 336 refs); `scgt_car_to_gtr2.py` now maps explicit `.VEH` sections into GTR2 template configs and archives CDB VRLs; representative `G01BMWA` is strict-valid/audit-clean (`scgt_g01bmwa_car_20261216.json`); full batch 56/56 `.VEH` packages strict-valid/audit-clean (336/336 CDB VRLs, 7.6 s; `scgt_all_vehicles_20261216.json`). F1 2000/F1CS2000 legacy `.VEH` vehicles now convert via `f12000_car_to_gtr2.py`: **25/25 cars clean in each corpus** (531 team VRLs→GMT, 21/car, 0 audit problems; `f12000_all_vehicles_20261216.json`, `f1cs2000_all_vehicles_20261216.json`). F1C/NT2004 missing configs live in RAR4 `main.dmp` archives; `config_archive.py` + `vehicle_batch.py` RAR-overlay support converted **F1C 44/44 roots/88 cars/5,154 meshes/18,174 members/352 textures** (33.36 s; `f1c_all_vehicles_20261216.json`) and **NT2004 68/68 roots/68 cars/9,540 meshes/18,279 members/1,058 textures** (42.84 s; `nt2004_all_vehicles_20261216.json`), both 0 invalid/audit problems (21 non-fatal F1C gear-ratio warnings); track configs in those RARs are converted via `rar_track_to_gtr2.py`: **F1C 67/67 layouts (17 locations), 431 archives, 72,723 AIW waypoints, 37,630 TRK mesh refs** (417.45 s; `f1c_track_config_overlay_20261216.json`) and **NT2004 37/37 event layouts (24 locations), 172 archives, 34,322 AIW waypoints, 17,701 TRK mesh refs** (80.75 s; `nt2004_track_config_overlay_20261216.json`), all audit-clean/0 problems (3 advisory material warnings total). Scene configs parsed/classified by `scgt_scene.py` (160 SCN, 27 track AIWs/13,809 waypoints, 2 terrain, 5 PRT; GDB synthesis; `scgt_scene_mas_probe_20261216.json`); `scgt_track_to_gtr2.py` now converts layout geometry/TRK/GDB (probe 160 SCN/68,773 instances, 4 non-rendered transforms, 0 missing refs; representative `ATLN1.SCN` 465 VRL→GMT/129 BMP, 257 TRK instances, audit 0 problems, `scgt_track_conversion_20261216.json`; **all-layout batch** converted 40/40 SCN4 highest-detail layouts (27,061 VRL→GMT, 5,113 copied, 21,359 TRK instances, 40/40 audit-clean, 127.66 s; source-side VEGA/FNCE02 omitted, RMSP4 xpitin skipped; `scgt_track_all_layouts_20261216.json`)); old-slot/waypoint AIW mapping parser/evidence added (`scgt_aiw_mapping.py`: 27 track AIWs/13,809 waypoints/620 slot records, 576 grid-capable/599 pit-capable, 0 pointer/count problems, GRID candidate/PITS partial/TELEPORT blocked, `wp_perp` derivation calibrated, 7 required fields blocked; `scgt_aiw_mapping_20261216.json`), full AIW synthesis remains open (N32).
- [~] Validation: differential checks against known GTR2 equivalents where available (BMW byte-identical check); manifests/reports.
- [ ] **DoD:** representative track+car offline-validated and runtime smoke-tested on capable host.

## Cross-sim QA and release readiness

- [x] Test matrix: quick/normal/full per `docs/testing-protocol.md`; sim-specific smoke fixtures; no auto-escalation to full.
- [x] Golden samples: tests use read-only reference corpora; no game data committed.
- [x] Failure taxonomy: format-unknown, missing evidence, unsupported encrypted content, conversion bug, validation bug, runtime blocker (documented in whole-game drivers).
- [x] Docs: `CAPABILITIES.md`, `FEATURES.md`, `CHANGES.md`, `DEPENDENCIES.md`, `docs/status-handoff.md`, `knowledge/*` maintained; implemented/partial/experimental/blocked distinguished.
- [x] Performance: bounded parallelism, caching, resumable manifests, dry-run modes.
