# Formula Truck 2013 corpus (`../isimotor/FormulaTruck2013`)

Refresh date: **2026-12-17 22:22–22:28 -0500**. Probe update: **2026-12-17
23:15 -0500** (N36/FT-1 bounded read-only probe gate passed; see §3/§4 and
archived report). Read-only inventory/probe; no source files were modified,
extracted into the repo, or executed. This topic answers what is present, what
format evidence we have, what is still unknown, and what it means for the
project goal of converting every isiMotor-lineage simulator to GTR2.

## 1. Identity and completeness

| Fact | Evidence |
|---|---|
| Location | `../isimotor/FormulaTruck2013/` resolves through the shared read-only `../isimotor` symlink (target path omitted) |
| Size / files | 4.8 GiB disk; **975 files**, **117 subdirectories**, 5,125,676,286 bytes total; mtime 2026-12-17 21:27:48 -0500 |
| Identity | Reiza Studios Ltda (`uiData/credits.txt`); `FTruck.exe` manifest: `FTruck Steam`, version 1.0.2.0, "Powered by GameShield" |
| Executable | `FTruck.exe` 2,719,760 B, PE32 GUI i386, PE timestamp 2013-03-06 13:51:55 UTC, SHA-256 `6761e54d2da5326e9897aa3859c834a4d3743ff15d895f8f1b4a56a4de8750ac` |
| Pristine archive | `../isimotor/Formula Truck 2013 - SteamPristine-261217.zip` 4,925,494,927 B; 975 files under `Formula Truck 2013/`; exact path+size match to extracted tree (0 mismatches), 4 sampled SHA-256 matches, no encryption |
| Root helpers | `../isimotor/FTruck Config.exe`, `FTruck Dedicated.exe`, `RealFeelPlugin.ini`, `G27Plugin.ini`, `TrackMapPlugin.ini`, plugins/DLLs, `Support/` (104 files incl. DirectX redistributables), `uiData/` (44 files incl. `UI.MAS`, `credits.txt`), `UserData/` 18, `Plugins/` 86, `ReplayFridge/` 4, `Music/` 8.5 MiB, `MovieFiles/` 7.3 MiB |

Completeness caveat: this is a structural inventory, not a conversion run or
runtime acceptance. The ZIP is the immutable pristine copy; the extracted tree
is read-only.

## 2. Content denominators (measured)

- **Tracks/locations:** `Gamedata/Locations/` has **19 directories** = 18 track
  locations + shared `ReizaCommon/`. There are **26 layouts**, all AIW-bearing,
  each containing `.AIW`, `.gdb`, `.cam`, `.cin`, loading JPG and mini TGA:

| Location | Layouts (26) |
|---|---|
| Brasilia | `BrasiliaFTruck`, `BrasiliaFTruckAlt` |
| BuenosAires | `BuenosAires`, `BuenosAires12`, `BuenosAires15`, `BuenosAires8` |
| CampoGrande | `CampoGrande` |
| Caruaru | `Caruaru` |
| Cascavel | `Cascavel` |
| Cordoba | `Cordoba` |
| Curitiba | `CuritibaFTruck`, `CuritibaFTruckAlt` |
| Floripa | `Floripa` |
| Goiania | `Goiania` |
| Guapore | `Guapore` |
| Interlagos | `InterlagosFTruck` |
| Jacarepagua | `Jacarepagua2005`, `JacarepaguaFTruck`, `JacarepaguaOval` |
| Londrina | `LondrinaFTruck` |
| Salvador | `Salvador` |
| SantaCruz | `SantaCruz` |
| Spielberg | `Spielberg`, `SpielbergShort` |
| Taruma | `Taruma` |
| Velopark | `VeloparkFTruck` |

  There are **0 loose track `.scn` and 0 loose `.trk` files**; the only loose
  `.scn` files are `Vehicles/MultiplayerVehicle.SCN` and `Vehicles/Vview.scn`.
  `Locations/` also has `commonmaps.MAS`, `terrain.tdf`, 19 `.tdf` total, and
  13 shared `ReizaCommon/` MAS sky/ad archives.
- **Vehicles:** **27 `.veh`** = 26 in `FTruck2013/` plus 1 PaceCar
  (`Vehicles/PaceCar/F_Truck_SC/F_Truck_SC.veh`). The 26 truck entries are
  spread across **6 makes / 15 teams**: FC (2 teams, 3 veh), Iveco (3, 4),
  Mannheim (3, 5), Skane (3, 5), Volvo (3, 4), VW (1, 5). Loose vehicle assets:
  147 DDS, 9 `.gen`, 28 `.ini`, 2 `.sfx`, 1 `.pm`, team `.mas` archives; 28
  `.rcd` driver files in `Talent/FTruck2013/`.
- **Audio:** `Gamedata/Sounds/` has 181 WAVs across Ambient (9)/CRASH (32)/
  Default (10)/`Formula_Truck` (113)/TireSurface (17), plus 1 non-WAV file in
  `Pit/`; 196 WAVs overall in the tree.
- **Archives:** **96 MAS files** (68 `.MAS` + 28 `.mas`; 4,533,459,279 bytes):
  70 under `Locations/`, 23 under `Vehicles/`, 1 each under `Scripts/`,
  `Shared/`, and `uiData/UI.MAS`. Every one starts with the 16-byte signature
  `c8cfd2d8ced8e6c9caddd8bebba6bf90`, i.e. standard `mas_tool.MAS_TYPE1`
  (identical sampled signatures in `GameStockCar/`, `StockCarExtreme/`,
  `Automobilista/`; Copa uses the type-1X first-6-byte variant). Read-only
  `python3 mas_tool.py list .../Vehicles/cmaps.mas` works.

## 3. Format evidence and gaps

- **AIW/config text:** sampled layout AIW is plain text `//[[gMa1.002f (c)2007
  ...]]` with `[Features]`/`[GRID]` etc.; sample Brasilia AIW declares
  `waypointspan=4.90`, `pitlanes=1`, `startinggrid=104`, `pitspots=52`,
  `garagespots=3`, `auxspots=8`. Layouts also ship `.gdb`, `.cam`, `.cin` and
  `.tdf`.
- **Embedded EXE container is present and readable at directory level:**
  read-only `python3 gsc_exe_tool.py list ../isimotor/FormulaTruck2013/FTruck.exe`
  reports **AXS.GS.0 version 2, 82 resources**. These include **26 `.scn`
  track resources whose embedded paths match all 26 layout directories**
  (e.g. `Gamedata\Locations\Brasilia\BrasiliaFTruck\BrasiliaFTruck.scn`) and
  vehicle resources not loose on disk — `.hdv`/`.gen`/`.sfx`/`_Susp.pm` for
  the 6 makes, `FTruck2013_Tyres.tbc`, PaceCar `.gen`/`.hdv`/`.sfx`/`_susp.pm`/
  `_tires.tbc`, `Plugins\FTruck.dll`, `Plugins\ReizaFTruck.dll`,
  `rFm\reiza1.rfm`, `steam_api.dll`, `.keyMan`, `.globalSettings`, `.index`/
  metadata records.
- **N36/FT-1 bounded probe passed (2026-12-17 23:15 -0500; read-only, no
  conversion/runtime packages):** `FTruck.exe` AXS.GS.0 v2 decodes via the
  existing GSC-family path: 82 resources, `resource_key_map` 69 entries,
  `key_list` 79. **All 26 `/Locations/**/*.scn` decode successfully (26/26
  `CUBEASF`, 26/26 `parse_scn`), map to all 26 AIW layout dirs (25 exact stems;
  `CuritibaFTruckAlt` -> embedded `curitibaftalt.scn` fallback), and all 187
  MASFile references (67 unique) resolve to loose MAS files (`ReizaCommon/`,
  `Shared/`, location archives; 0 unresolved).** **All 38 embedded `/Vehicles/**`
  configs decode to valid text (10 `.gen`, 9 `.hdv`, 7 `.sfx`, 9 `.pm`, 2
  `.tbc`, 1 `.ini`; 0 decode/text-gate failures);** all 27 `.veh` parse and
  HDVehicle/Graphics/Sounds/Spinner/Cameras/HeadPhysics/Cockpit refs resolve
  loose or embedded (0 missing). Bounded MAS samples: `Vehicles/cmaps.mas`
  (type-1, 16 textures), `Vehicles/rFHUD.mas` (type-1, 17 TGA),
  `Locations/Jacarepagua/JacarepaguaOvalMesh.MAS` (type-1, 239 GMTs, 5 sampled
  small GMTs read/decompressed and `gmt_semantic.decode_gsc_member` decoded
  with plausible finite positions/faces; `gsc_survey.classify` signature
  "Game Stock Car: Formula Truck", decrypt ok). Text parsers verified on
  AIW (942 waypoints/132 branches), GDB (42 keys), CAM (59 cameras), CIN
  (12 events), VEH (24 keys), RCD (28/28 driver files parsed), TDF (21 keys;
  old implicit globals lack `[trackvars]`, advisory). Generic
  `source_vfs.find_embedded_exe` now recognizes `ftruck.exe` case-insensitively
  over uppercase `Gamedata` (synthetic fixture test added). Report:
  `../gtr2-project-archive/conversion-reports/vehicles/formula_truck2013_format_probe_20261217.json`.
  **Still ungenerated/unmeasured:** no track/car GTR2 packages yet; full
  26-layout/27-vehicle conversion counts, audio/UI staging, install-tree audit
  and runtime validation remain N37–N40. Probe only decoded bounded resources
  in memory; no raw payloads stored in repo.

## 4. What this means for our project goals

1. **Coverage denominator closes an `ABSENT` gap.** Formula Truck was a
   declared simulator with no local corpus; the source corpus is now present
   with measured denominators: **26 AIW-bearing track layouts in 18 locations**
   (plus shared ReizaCommon) and **27 `.veh` / 28 `.rcd`** vehicles/drivers.
   `docs/simulator-coverage.md` and `docs/conversion-matrix.md` now record it as
   **present, Level 1 source inventory**, not `ABSENT`; no conversion or runtime
   credit is implied.
2. **Strong Reiza/GSC-family reuse signal.** All 96 MAS archives are standard
   type-1 (`MAS_TYPE1`, identical header to GSC/SCE/AMS), layouts use
   AIW/GDB/CAM/CIN/TDF text configs, `.veh` entries use Reiza-style fields
   (`Classes="reiza2"`, `HDVehicle`, `Graphics`, `Sounds`, `Category="Formula
   Truck 2013, FC"`), and `FTruck.exe` is an AXS.GS.0 version-2 container. Our
   existing `mas_tool.py`, `simbin_text_tool.py`, `gsc_exe_tool.py`,
   `source_vfs.py`, `track_to_gtr2.py` embedded-scene path, and vehicle batch
   overlay architecture are the natural starting point. **This is a hypothesis
   to verify on intake, not a conversion claim.**
3. **The likely first blocker is the same embedded-resource problem solved
   for SCE/AMS.** There are no loose track `.scn` files and no loose `.hdv`
   vehicle physics files; both are present as named AXS.GS.0 resources in
   `FTruck.exe`. Until a bounded read-only extraction/decryption probe validates
   those 26 `.scn` and embedded `.hdv`/`.gen`/`.tbc` resources (keys, LZMA/LZ4
   modes, text/geometry sanity), track and car conversion claims must stay
   unmeasured.
4. **N37/FT-2 prototype + FT-T1 + FT-T2 clean 2026-12-17 (10/26 unique layouts offline clean; remaining batches deferred behind N41/PLAY-1 per guidance 2026-12-17):**
   prototype `CampoGrande/CampoGrande` built with `track_to_gtr2.build` using
   embedded scene `embedded:FTruck.exe:...CampoGrande.scn` (`jobs=4`, shared
   content): 1 TRK / 1,006 mesh refs / 6 MAS archives / 0 problems, skybox
   normalized, 55.6 s; report
   `conversion-reports/tracks/formula_truck_track_proto_campogrande_20261217.json`.
   Generic registrations: `track_audit_harness` `formula_truck` converter alias
   (same `track_to_gtr2.build` path as gsc) and `track_source_gap_report`/
   metadata root (26/26 direct layouts, 70 archives); quick 57/447 + normal
   80/665 green per review.
   **FT-T1 batch clean 6/6**: Brasilia (`BrasiliaFTruck` 1,425 refs,
   `BrasiliaFTruckAlt` 1,418), BuenosAires (`BuenosAires` 1,803,
   `BuenosAires12` 1,807, `BuenosAires15` 1,825, `BuenosAires8` 1,750);
   aggregate **10,028 TRK mesh refs**, shared content dir, `jobs=4`, 245.0 s,
   every case embedded `FTruck.exe` provenance / non-empty TRK refs / 0 missing
   MAS/meshes/scene/GDB/AIW/material problems; report
   `conversion-reports/tracks/formula_truck_track_regen_batch1_brasilia_buenosaires_20261217.json`.
   **FT-T2 batch clean 4/4** (shared content dir, `jobs=4`, 246.1 s):
   CampoGrande 1,006 (regenerated; prototype duplicate), Caruaru 832, Cascavel
   848, Cordoba 831 = 3,517 refs (unique-new 2,511); all embedded `FTruck.exe`
   provenance, 0 problems; report
   `conversion-reports/tracks/formula_truck_track_regen_batch2_campogrande_caruaru_cascavel_cordoba_20261217.json`.
   Unique progress **10/26 layouts / 13,545 refs**; remaining 16 layouts in
   FT-T3..FT-T5 deferred behind the N41/PLAY-1 playability control baseline
   (guidance 2026-12-17); N38/FT-3 vehicle pipeline (register family, embedded
   configs, 27 `.veh`/28 `.rcd`, PaceCar collision accounting) and N39/N40
   likewise deferred. Runtime stays separate; no runtime claim yet.
5. **N37/FT-2 COMPLETE OFFLINE 2026-12-18 (26/26 unique layouts offline clean;
   Level 4 offline packages only; runtime N17/N18 separate):** resumed from
   the 2026-12-17 park per 2026-12-18 §3 after the offline E5 hardening WU. Batches 3–5
   (16 remaining layouts, shared content dir per batch, `jobs=4`, nice/ionice,
   scratch cleaned, no runtime/package edits):
   - **FT-T3 clean 5/5** (CuritibaFTruck 1,275, CuritibaFTruckAlt 1,093,
     Floripa 1,269, Goiania 920, Guapore 1,040 = 5,597 refs, 418.3 s)
     `formula_truck_track_regen_batch3_curitiba_floripa_goiania_guapore_20261218.json`
   - **FT-T4 clean 6/6** (InterlagosFTruck 1,477, JacarepaguaOval 1,160,
     Jacarepagua2005 1,255, JacarepaguaFTruck 1,189, LondrinaFTruck 858,
     Salvador 888 = 6,827 refs, 501.0 s)
     `formula_truck_track_regen_batch4_interlagos_jacarepagua_londrina_salvador_20261218.json`
   - **FT-T5 clean 5/5** (SantaCruz 963, Spielberg 1,848, SpielbergShort
     1,762, Taruma 659, VeloparkFTruck 1,141 = 6,373 refs, 413.8 s)
     `formula_truck_track_regen_batch5_santacruz_spielberg_taruma_velopark_20261218.json`
   All cases: embedded `FTruck.exe` scene provenance, `trk_source=embedded_scn`,
   skybox normalized, non-empty TRK refs, 0 missing MAS/meshes/scene/GDB/AIW/
   material problems. Aggregate reconciliation
   `formula_truck_track_regen_aggregate_20261218.json`: **26/26 clean unique
   layouts, 18/18 location counts match plan, 32,342 TRK mesh refs total,
   0 problems**; batch reports 1–5 + aggregate archived, archive synced
   **2,207 entries / 186,412,464 bytes**. N38/FT-3 vehicles, N39/FT-4
   metadata/audio/install-tree, N40/FT-5 closure and runtime remain open;
   no Level 5–7/playability claim.
6. **N38/FT-3 COMPLETE OFFLINE 2026-12-18 (27/27 `.veh`, 28/28 `.rcd`;
   Level 4 offline packages only; runtime N17/N18 separate):** registered
   `formula_truck` in `vehicle_batch.FAMILIES` (`FormulaTruck2013/Gamedata/Vehicles`)
   + regression test. Source gap (`formula_truck_vehicle_source_gaps_20261218.json`):
   2 model roots (`FTruck2013` 26 `.veh`, `PaceCar/F_Truck_SC` 1 `.veh`),
   27/27 core-complete, 38 embedded `FTruck.exe` configs added (33+5),
   0 decode failures, 0 core gaps (empty upgrades 27 source-side). Prototype
   PaceCar clean (`formula_truck_vehicle_proto_pacecar_20261218.json`). Full
   batch (`vehicle_batch --family formula_truck --jobs 2 --sample-gmt 5`,
   `formula_truck_vehicle_full_batch_20261218.json`): **2/2 packages converted
   = 27 cars** (26 FTruck2013 + 1 PaceCar), 0 invalid/errors, 195.09 s,
   1,348 meshes, 1,830 archive members, 148 textures, 0 failed meshes/archive
   members, 0 unresolved CAS/MAS/HDC/VEH refs, 0 missing MAS/car
   keys/refs, 0 material warnings, 0 GMT parse errors, **audit problems 0**.
   Source-side residuals classified: 10 physics validation warnings
   (FTruck2013 7: truck `.aud` missing GTR2 audio keys
   `playerenginevolumeminimum`/`tranny*inside` + HeadPhysics `freedamping`
   case; PaceCar 3: `.aud`/HeadPhysics equivalents), 1 source-absent texture
   `vw_twall_b.dds`, 1 `selected gear ratios not decreasing` (source FTruck
   ratios 3.62,3.62,1.8,1.32,1.04,0.9), dropped no-GTR2 keys
   cameras/cockpit/spinner×26; no fabricated physics/configs.
   `formula_truck_talent_metadata_20261218.json`: 28/28 `.rcd` valid (driver
   family), 0 invalid/issues/numeric/parse; `formula_truck_car_metadata_20261218.json`:
   27 `.veh` parsed, classes reiza2 26 + PaceCar NO_AI 1, 7 categories,
   16 teams, duplicate #99 (PaceCar+truck) and missing driver1 27 source
   schema observations, no missing classes. `formula_truck_physics_compat_20261218.json`:
   39 source files (embedded hdv9/ini1/pm9/tbc2, loose ini17/pm1), key/range
   classifications recorded; units/range review residual, no rescale.
   Summary `formula_truck_vehicle_pipeline_summary_20261218.json`; archive
   synced **2,214 entries / 186,949,964 bytes**. N39/FT-4 metadata/audio/
   install-tree and N40/FT-5 closure remain open; no runtime/Level 5–7 claim.

7. **N39/FT-4 COMPLETE OFFLINE 2026-12-18 (audio/UI inventory, bounded staging, representative install tree audit clean; Level 4 offline packages only; runtime N17/N18 separate):** source audio/UI inventory `formula_truck_audio_ui_inventory_20261218.json`: Gamedata/Sounds 182 media = 181 WAV + 1 MP3 (113 Formula_Truck WAVs; 196 WAVs whole tree), 44 uiData files incl UI.MAS, 1 `.uit` asset (24 BMP/1 JPG), 2 loose audio configs, 84 path refs/80 game-sound/4 external, 0 parse/validation/source-range warnings. Converted installed Teams audio (`formula_truck_converted_audio_inventory_20261218.json`): 9 aud maps, 925 refs, 881 game-sound/44 external, 0 validation/parse warnings. Bounded `stage_audio_assets` staging into scratch install tree copied 121+40 files (104,422,954+17,672,158 B) of referenced source audio; source-side residuals 12 unique missing WAV refs (`Formula_Truck/road_skid.wav`, `pitlimiter.wav`, `pitlimiter_ext.wav`, `Formula_Truck_scrub_int/ext.wav`, `Formula_Truck_skid_int/ext.wav`, `Formula_Truck_turbo_1/2.wav`, `wind_ext.wav`, `Secondary/seat.wav`, `Secondary/mirror.wav`) and 4 unique ambiguous basenames (`CRASH/impact_wall_light.wav`, `Formula_Truck/Formula_Truck_idle.wav`, `Formula_Truck/Formula_Truck_starter.wav`, `Formula_Truck/Formula_Truck_startup.wav`); no fabricated audio.
   Representative scratch install tree: converted `FTruck2013` 26 cars + PaceCar `F_Truck_SC` 1 car + `CampoGrande` track (embedded_scn, 1,006 TRK mesh refs, 943 AIW waypoints, 30/30 textures resolved, 0 problems) + 28 valid Talent `.rcd` + root/championship GDB `ConvertedFTruck` (27/27 `FULL` tags; classes `FULL`/`reiza2`/`PaceCar NO_AI` matched global+championship; 0 missing classes) + stock shared metadata wiring 729 files / 449,882,465 B (Locations/shared9, Sounds692, UIData16, Music7); assembly 4 items/166 files/577,946,277 B, 0 conflicts; **`audit_install_tree` status ok, problems [], collisions []**; parent UIData/Music present; `global_files_missing` only stock SIM_OFFICIAL.gdb/SIM_Specials.gdb + GameData-level UIData/Music (same classification as prior GSC full install). PaceCar `F_Truck_SC` is unique in standalone tree (0 collisions) but AMS corpus also contains `PaceCar/F_Truck_SC` (combined-install collision residual recorded). Reports archived: `formula_truck_install_manifest_20261218.json`, `formula_truck_install_shared_metadata_manifest_20261218.json`, `formula_truck_install_audit_20261218.json`, `formula_truck_install_stage_audio_*_20261218.json`, `formula_truck_install_track_build_20261218.json`, `formula_truck_n39_install_audio_ui_summary_20261218.json`; archive synced **2,223 entries / 188,183,172 bytes**. Quick guard added in `tests/test_simulator_coverage.py`; next N40/FT-5 closure/runtime handoff (no runtime/playability claim).

8. **N40/FT-5 COMPLETE OFFLINE 2026-12-18 (coverage closure/truth pass; runtime cells pending/unspent):** final reconciled denominators: 26 AIW-bearing layouts / 18 track locations + ReizaCommon, 27 `.veh` (26 FTruck2013 + 1 PaceCar `F_Truck_SC`), 28 `.rcd`, 96 MAS, 82 `FTruck.exe` AXS.GS.0 v2 resources. Offline results Level 4 offline-complete: tracks 26/26 clean (32,342 TRK refs, 0 problems), vehicles 27/27 `.veh` in 2 packages (0 invalid/errors, 0 audit problems; 1,348 meshes/1,830 archive members/148 textures), 28/28 `.rcd` valid, install tree audit ok (27 cars + CampoGrande + 28 Talent + GDB/shared metadata 729 files; problems [], collisions []), audio/UI inventory/staging with source-side missing/ambiguous residuals classified; source-side physics/audio/texture/metadata residuals recorded in `docs/negative-results-index.md`; stale Formula Truck "Level 1/no conversion/no local corpus" claims removed from `SOURCES.md`, `corpus-reference.md`, `CAPABILITIES.md`, `simulator-coverage.md`, mission §2.2/§13; guards extended. Runtime handoff separate (N17/N18): `../gtr2-project-archive/runtime-evidence/formula-truck-runtime-cells-pending-20261218/preregistration.json` defines FT-R1 converted FTruck2013 car on stock Anderstorp, FT-R2 stock car on converted CampoGrande, FT-R3 converted car+converted track; each ≤4 entry attempts, **PENDING_UNSPENT / attempts_spent 0**; user runtime budget + RUNTIME lock required before launch; E5 Velopark 4/4 budget/pit-in 4/4 untouched/not reusable; no native-Windows/Level 5–7/playability claim. Archive manifest/README verified after prereg addition (2,225 entries / 188,194,581 bytes; full SHA-256 test); no source data/binaries/secrets committed; scratch cleaned; final offline verdict **Formula Truck 2013 Level 4 offline-complete, runtime unproven**.

## 5. Related docs

- `docs/formula-truck-2013-integration-plan.md` — proposed N36–N40 / FT-1..FT-5
  execution mission plan, gates, denominators, budgets, and runtime handoff.
- `docs/isimotor-new-files-20261217.md` — full 65-entry root inventory (this
  corpus, pristine ZIP, RaceRoom installer ZIPs, `project/` snapshot, stale
  `dirs.list*`).
- `docs/simulator-coverage.md`, `docs/conversion-matrix.md` — declared-scope
  reconciliation and maturity levels.
- `knowledge/SOURCES.md`, `docs/corpus-reference.md` — source indexes.
- `docs/current-mission.md` §12 N11 (coverage reconciliation card).

9. **Runtime update — 2026-12-18 FT-R2 attempt 1/<=2 FAIL 2026-12-18 (converted CampoGrande load material failure; no driving run):** after 2026-12-18 authorized FT-R2 attempt 1/<=2, CampoGrande was materialized/audited clean offline (TRK sha `c24937fc...`, 1,006 TRK refs, 943 AIW wps, 30/30 sampled textures, skybox normalized) and launched under RUNTIME lock with stock Ferrari and exact 3-line E1-derived PLR (`97f499e0...`; original restored `6ae42ab9...`). GTR2 practice selected `CIRCUIT: Campo Grande` but failed on CONTINUE with `CUBE error loading TRK file UserData\Log\tmp.TRK: Error loading global material FL_PADDOCKGLOW` at first track mesh `NIGHTLIGHT01GLOW.GMT` (TRK index 11); no `PlayerFile::Restart`, driver/CSV never launched, 0 minidumps, 0 HAT rebuild. Classification: converted package material/texture load failure — `FL_PADDOCKGLOW` (in 12 NIGHTLIGHT glow GMTs) references missing active texture `FLOODLIGHT_GLOW.DDS`; source CampoGrandeTextures.MAS lacks it while 5 sibling Formula Truck source tracks contain byte-identical 43,848-byte file; full active texture-record scan found 12 missing names in TRK-referenced GMTs vs `audit_package` 5-GMT sample gap; secondary unproven stage names DIFFUSENOFOG/L2LIGHTFLAREHEADLIGHTS. Attempt 1 conservatively CONSUMED/FAIL, remaining FT-R2 1 attempt NOT launched pending offline material/texture-closure fix + audit + review; E1 4/4/E5 4/4/pit-in closed/E2/E4 unchanged; FT-R1/R3 pending/unspent; no converted playability claim. Evidence `../gtr2-project-archive/runtime-evidence/formula-truck-runtime-ft-r2-20261218/` (`summary.json`, `pre_launch_closure.json`, `missing_texture_scan.json`, package reports/trace/logs/screenshots/pre_launch).

10. **2026-12-18 offline material/texture-closure remediation 2026-12-18 (no runtime launch; FT-R2 attempt 2 frozen):** after 2026-12-18 FT-R2 attempt 1 failed at `Error loading global material FL_PADDOCKGLOW`, 2026-12-18 directed offline resolver/stage-map/audit hardening. Added `gmt_format.material_texture_records` gate-aware active texture parser (first NUL C-string; stale GSC/Reiza bytes after NUL are not active; gate>1 stride), `gsc_stage_compat.py` 15-name stage-2 compatibility map to proven stock/Velopark templates, `track_material_closure.py` provenance resolver (source exact/nested members, counter-suffix aliases, no-fabrication fallback field remaps), and full TRK-referenced closure audit in `track_package_report` (`--full-material-closure`). Fresh CampoGrande scratch candidate (`g100_campo_final.ERzmTE/CampoGrande`, not restaged) resolved all 12 initial active missing textures (FLOODLIGHT_GLOW from Floripa source majority variant sha `aa088af6...`, BUSHBLADE from Cordoba, PWALLMETAL2 from SantaCruz; flags via FLAGB00/BI00/C00/CI00/D00/DI00 source aliases; GRLT/RDLT/YLOLT.BMP -> LIGHTFLAREGLO.TGA field remap) and audited clean: 996 referenced package GMTs +10 shared stock skybox refs, 2,152 materials, 10,451/10,451 active texture refs, 0 unresolved, 0 unproven stage-2, TRK sha `c24937fc...` unchanged, 0 material warnings/GMT parse errors, 185,511,993 B. Bounded sweep audited 6/26 layouts (CampoGrande/BrasiliaFTruck/Caruaru/Goiania/InterlagosFTruck/Taruma): all TRK hashes match N37; 5/6 closure-clean except Interlagos residual `fencepole_s.dds`/`rmbla_s.dds`; other five layouts expose additional unproven stage-2 names (residual); 20/26 layouts remain explicit unbuilt residual. Historical N37 "0 problems/30-of-30 textures" was a 5-GMT sample result; full-closure findings now recorded in `conversion-reports/tracks/g100_formula_truck_20261218/aggregate_report.json`. No runtime launch; FT-R2 remains 1/<=2 consumed with remaining 1 attempt frozen; converted CampoGrande/Formula Truck playability UNPROVEN; stop for review.

11. **2026-12-18 FT-R2 attempt 2/<=2 FAIL 2026-12-18 (final remaining attempt; converted CampoGrande loaded then GTR2.exe crashed before driving):** after 2026-12-18 remediation, candidate preflight was clean (11 hashes/TRK `c24937fc...`, full closure 10,451/10,451 refs, 0 unresolved/unproven2/missing, exact 3-line PLR `97f499e0...` with absolute `6ae42ab9...` backup/restore, unchanged driver `64794ad6...`). GTR2 loaded the converted CampoGrande session to `Game::Restart`/`PlayerFile::Restart` with 0 CUBE/TRK/material errors and rebuilt fresh `CampoGrande.hat` (1,597,126 B, 40,292 leaves, default safety problems []), confirming the 2026-12-18 `FL_PADDOCKGLOW` material/texture load failure is fixed at load. GTR2.exe then crashed with minidump (exception `0xc0000005` read 0x54, EIP 0x61d61f/GTR2.exe RVA 0x11d61f, null pointer) while on the session monitor screen; driver setup failed `telemetry_mapping_ambiguous` because game had exited; no drive CSV/full lap; grid/afterdrive/cockpit/end screenshots byte-identical frozen frames; package hashes unchanged, PLR restored. **Classification:** post-load client crash, not material/texture closure failure or telemetry false positive; root cause unresolved. **Accounting:** FT-R2 2/<=2 spent, 0 remaining, no retry; E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged; converted playability UNPROVEN; stage-2/alias/field-remap fidelity caveats remain. Evidence `runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/`; archive synced 2,313 entries / 1,024,047,512 bytes.


12. **2026-12-18 offline crash triage 2026-12-18 (no runtime launch; root cause OPEN; FT-R2 2/<=2 spent 0 remaining unchanged):** archived compact minidump/static-RE report `runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/crash_triage/crash_report.json` (`minidump_reader.py`; dump read in place). Crash `0xc0000005` read 0x54 at static `0x51d61f` (runtime 0x61d61f) in state-5 monitor update `0x51d550` called from `0x4338d4`: all four monitor-slot pointers `[driver+0x4010+i*0xfc]` are null (EDI=0x8046b0, EDX=0); same-slot readers 0x4665f3/0x527d8a guard null, 0x51d550 lacks guard; no direct writer to disp 0x4010 in GTR2.exe.text (only reads/lea) -> population path open blocker. Active count=1, driver Ferrari 360 Modena/JMB Racing, gate [0x947e48] nonzero, UI vector count 1; nearby 4x0xfc wheel region has valid nonzero floats. Load/closure fix remains valid (0 material/CUBE errors, fresh HAT 1,597,126 B/40,292 leaves/0 default safety problems); crash precedes click; HAT invalid, attempt-1 closure, and telemetry false positive refuted. Ranked hypotheses: engine state/population gap > content GDB correlation (Filter Properties/PitStopStrategies etc; E5 Velopark passed with Filter Properties=StockV8 *) > Wine timing > 2026-12-18 package > HAT(refuted). No content/config/harness fix applied; no runtime/fresh budget; converted playability UNPROVEN; evidence `crash_triage/crash_report.json`; archive synced 2,315 entries / 1,024,083,256 bytes.

13. **2026-12-18 offline final N37 26-layout TRK-referenced closure remediation 2026-12-18 (no runtime launch; 2026-12-18 crash blocker preserved/paused; FT-R2 2/<=2 spent 0 remaining unchanged):** `gsc_stage_compat.py` `gsc-stage-compat-v2-20261218` = 57 entries (all shape-checked; 15 2026-12-18 entries plus full-corpus shape verification fixed 6 old entries; levels 0/1/2; exact target-catalog shape/gates) + 14 explicit residual names (no fabricated targets; 71 source-scan unproven names all classified; 45 baseline TRK inventory names -> 10 residual referenced names). `track_material_closure.py` `track-material-resolver-v2-20261218` added 5 no-fabrication same-family field-remap fallbacks (`fencepole_s.dds`->`FENCEPOLE.DDS`, `rmbla_s.dds`->`RMBLA.DDS`, `pitexit_conc_arrow.dds`->`CONC_STRIPED.DDS`, `grass_multe.dds`->`GRASS_DIFFA.DDS`, `red-bricks.dds`->`REDBUILD_BRICKS.DDS`); 32 unique initial missing texture names across 26 layouts resolved. `track_package_report` full-closure clean now rejects unproven shader names at levels 0/1/2. Final 4-worker scratch rebuild/audit: 26/26 audited, 26/26 TRK SHA-256 match N37, 32,342 TRK mesh refs = 32,082 referenced package GMTs + 260 shared stock skybox refs, 59,943 materials, 287,227/287,227 active texture refs resolved (0 unresolved, 0 parse errors), closure-clean 2/26 (CampoGrande, Jacarepagua2005); 24 layouts retain explicit shape-gap residuals (10 names/2,192 materials): L0SPECULARMAPT0 (2/4-6/6 12rec x22, 2/4-6/4 10rec x4, 2/4-6/1 7rec x1); L2BUMPSPECMAPT0MULT1CUSTOM (3/4-7/4 11rec x10); L2SPECULART0XT1 (2/4-6/2 8rec x2); SRPLL25SPECULARMAPT0 (2/4-6/4 10rec x2); TERRAINV2ALTERNATEMIX (1/1-2/7 9rec x54, 2/2-4/7 11rec x27); TERRAINV2E (1/1-2/7 9rec x1753); TERRAINV2EUABC (1/1-2/7 9rec x158); TERRAINV2MAPPEDVC (2/2-4/7 11rec x43, 1/1-2/7 9rec x40); TERRAINV2ROADVERGE (1/1-2/7 9rec x74); TERRAINV2ROCKROADVERGE (1/1-2/7 9rec x2). Evidence `../gtr2-project-archive/conversion-reports/tracks/formula_truck_track_closure_20261218/` (baseline inventory + final_closure/ + stage2_compat_map.json + final_texture_provenance.json + g103_reconciliation_report.json); archive synced **2580 entries / 1,035,188,735 bytes**; no runtime/package restage; converted playability UNPROVEN; stop for review.

## 2026-12-23 FT-R1 runtime attempt (FAIL)
`vehicle_batch --family formula_truck --only FTruck2013` converted 26 cars /
0 errors (212.49 s). Installing the package under `Teams/FTruck2013` required
sandbox-only path workarounds: nested `FC_Teams/` livery category folder broke
GTR2 CAS search (`Error opening MAS file FTRUCK2013.GTR`) -> added
`SearchPath=<TEAMDIR>..\..`; HDC-referenced `.sp/.eng/.grb` missed at model
root -> copied FC_Teams physics/config files to package root. Then CAS loaded,
`Game::Restart`/`PlayerFile::Restart` reached, but
`hdvehicle.cp 3509: Vehicle has zero or negative inertia in at least one
direction` appeared, followed by static `0x51d61f` null monitor-slot crash
(1 minidump; no cockpit or telemetry drive). Evidence
`../gtr2-project-archive/runtime-evidence/formula-truck-ft-r1-attempt-20261223/`.

### 2026-12-23 packaging fix + flat FT-R1 retest
`race07_vehicle_to_gtr2._flatten_nested_category_layout()` now flattens
`FC_Teams`/`Iveco_Teams`/etc. into the model root and rewrites `.car/.cas`
category prefixes. Clean flattened package installed with PLR path
`Teams/FTruck2013/DF Motorsport/DFogaca.car` resolves CAS and
`.sp/.eng/.grb` directly with no sandbox workarounds; still logs
`hdvehicle.cp 3509: Vehicle has zero or negative inertia` and crashes with
static `0x51d61f` (1 minidump, no cockpit/telemetry). Evidence
`../gtr2-project-archive/runtime-evidence/formula-truck-ft-r1-flat-20261223/`.


### 2026-12-23 HDV corner-key + wheel GMT fixes; FT-R1 runtime load PASS

Two converter bugs blocked FT-R1:

1. **HDV->HDC duplicate corner keys:** `text_convert.convert_hdv_to_hdc`
   resolved keys through a global last-wins parser, so all four corner blocks
   got `[REARRIGHT]` values for `SpinInertia`, `PushrodSpindle/Body`,
   `CamberRange`, pressure, spring/damper multipliers. Fixed in `03c4ce9d`
   with `HdvInfo.section_values` and section-aware replacement. Generated
   `FTruck2013_FC.hdc` now has front `SpinInertia=14.22638129` /
   `PushrodBody=(0,1.46592,-0.02789)` and rear `29.780104375` /
   `(±0.4,2,0)` matching source HDV.
2. **Origin-centred wheel/spindle GMTs:** FT tire/spindle GMT bounds centres
   are ~`(0.001,0,0)` (tire radius 0.5218) while GTR2 expects car-space wheel
   meshes (stock Ferrari 360 wheel centre `(0.864,-0.068,-1.30)`). GTR2
   `AlignWheels`/`0x44b330` uses those graphical centres to position physical
   wheels; all four collapsed to the origin and generated `hdvehicle.cp 3509`
   plus static `0x51d61f`. `_relocate_centered_wheel_gmt` translates each
   corner's wheel/spindle GMTs (archives + loose) by its `.sp` wheel position.
   Post-fix FC archive example: `FDTRK_WH_BLB_LF_A.GMT` bounds centre
   `(1.07841,0.40796,-1.38000)`, `CAL_LF` `(1.04334,0.39147,-1.27505)`.

Both fixes + fresh `vehicle_batch --family formula_truck --only FTruck2013
--jobs 4`: 26 cars, 0 errors, 0 audit problems (1,303 meshes, 1,746 archive
members). Clean sandbox package (no manual edits): `Game::Restart` /
`PlayerFile::Restart` 7 s, 0 inertia warnings, 0 CUBE/material errors,
**0 minidumps**, DRIVE 3D render 99.97% nonblack / 48,151 colors, telemetry
`F C: Djalma Fogaca #72` rpm 821.2 gear 0 pos `(-345.6,-2.21,-35.16)`.
Evidence `../gtr2-project-archive/runtime-evidence/formula-truck-ft-r1-fixed-20261223/`.
Only runtime load/render/telemetry is proven; full-lap/playability remains
unproven. Earlier FT-R1 failures (`formula-truck-ft-r1-attempt-20261223/`,
`formula-truck-ft-r1-flat-20261223/`) are superseded by this root-cause fix.
