# Current mission — project-wide ISIMotor→GTR2 conversion (detailed plan)

Status: **ACTIVE** — created 2026-12-11; comprehensive evidence-first plan for
ISIMotor→GTR2 conversion across all 35 known isiMotor-lineage simulators.
`AGENTS.md` points here. Pushes require an explicit fresh prompt; commits may be automatic.

This document is the single authoritative source for: what is verified, what is
open, what is blocked, what is a problem, what can be improved, new ideas, and
the ordered task queue. Keep it accurate after every verified finding; never
claim in-game acceptance from offline validation.

---

## How to read this plan

- **Verified** = backed by recorded evidence in this repo (tests, conversion reports, client runs, measurements).
- **Planned** = a next step with a done-when criterion and an execution budget.
- **Blocked** = requires producer/consumer evidence, a capable runtime host, or absent source data.
- **Dead end** = a decisively rejected hypothesis; do not repeat without materially new evidence (`docs/negative-results-index.md`).
- **Structural validity ≠ semantic validity ≠ in-game acceptance.** Never upgrade a claim beyond evidence.

---

## 1. Objective

Finish comprehensive, automated, reliable, reusable conversion of **every isiMotor-lineage
racing simulator** into functional, playable GTR2 content, to the maximum technically
possible extent — original content and third-party mods.

The project is **not** exclusively a Race 07 converter, a format-RE project, or a GTR2
runtime-debug project. Those activities are subordinate to this objective.

**Mission completion condition** (per `AGENTS.md`): every identified applicable simulator
has been systematically addressed, conversion coverage measured against its available
corpus, and all remaining limitations explicitly justified with evidence.

---

## 2. Verified state (2026-12-11)

### 2.1 Shared conversion infrastructure

| Capability | Tool | Verified evidence |
|---|---|---|
| MAS archive handling (types 0/1/1X/2/3/5/6) | `mas_tool.py` | All observed variants; read/write across all corpora |
| GMT structural parser/writer | `gmt_format.py`/`gmt_tool.py` | 71,547 GTR2/GTL meshes; old→new bridges in `gmt_layout.py`/`gmt_semantic.py` |
| ISI 16-byte-header decryption | `isi_crypt.py` | Pure-Python, GSC/TR2009 keys (`skip=4`) |
| JCA decryption | `jca_crypt.py` | 8 versions; `volvo`, `raceroom`, `raceroom_plr`, `old_raceroom` keys |
| HAT track data | `media_tool.py` | Decompress/round-trip; GTL→GTR2 height transfer; AIW generation |
| FXM/FXA/LMA animation | `fxm_tool.py` | Skeleton node decode/round-trip |
| Media round-trip | `media_tool.py` | WAV/TGA/BMP/DDS/PNG identify + round-trip |
| AIW/SCN/TRK semantics | `simbin_text_tool.py` | Waypoints, SearchPath/MASFile/SkyBoxI, rF1→SimBin AIW rules |
| GTTF/IRSR replay | `simbin_events_tool.py` | Magic/version/TRK/AIW, 63-byte frame grid, steering channel |
| CUBE MTS 4.10/4.20 | `mts_format.py` | Geometry table, submesh records, triangle records |
| Text config parsing | `simbin_text_tool.py` | `.veh/.svm/.gdb/.car/.aiw/.cam/.hdv/.eng/.tyr/.hdc/.dmg/.rcd/.scn/.plr/...` |
| Batch mesh conversion | `batch_convert.py` | SCGT/GTR1/GSC/RaceGMT/CUBE MTS families; verified outputs only |
| Vehicle conversion | `race07_vehicle_to_gtr2.py` (shared facade `vehicle_to_gtr2.py`) | Race07 33/33 cars; RF1 12/12 vehicle dirs; HDC key fix; cross-family check (Race07 33/33, RF1 12/12, BMW M3 Challenge, Volvo The Game — 0 failed meshes) |
| RaceRoom conversion | `raceroom_to_gtr2.py` | 60/60 sampled GMTs across both RaceRoom games |
| Validation | `validate_conversion.py`/`validate_materials.py`/`validate_runtime_safety.py` | Structural + semantic validators |
| Status dashboard | `conversion_status.py` | Per-family report (needs refresh — see §6) |

### 2.2 Per-family verified milestones

- **Race07**: 67/67 tracks + 33/33 cars converted & validated whole-game (100/100 items, 0 errors;
  Race07Vanilla's 32 locations are a subset of Race07Complete's 78, so the run covers both).
  FootController crash fixed at converter source 2026-12-11 (6 HDC keys). Full-lap driving +
  pit-in on converted BMW 320si documented. 107 distinct unresolved texture names
  (44 missing source, 61 ambiguous cross-track, 2 fragment artifacts; 150 instances,
  reconciled 2026-12-12 against `wholegame_tracks2/conversion-report.json`); Blocker-6
  `local_dir` fix applied 2026-12-11, not yet re-measured at scale.
- **rFactor 1**: 16/16 locations, 0 invalid/errors; whole-game driver verified. Vehicle inventory
  complete: 272 `.veh`, 23 `.hdv` (all 12 critical Bip01/suspension/inertia keys in 96–100%),
  18 `.pm`, 47 `.gen`, 42 `.scn`; 12/12 top-level vehicle dirs convert cleanly (failure taxonomy:
  single class `physics_warning=missing .eng or .hdc`, a documented fidelity gap — RF1 uses `.hdv`).
- **GTL**: 11/11 locations; whole-game driver verified; HAT generation operational.
- **GameStockCar**: 10/10 locations; whole-game driver verified. Track packages
  (2026-12-13): 13/13 layouts COMPLETE - 58 archives, **21,799 GMTs converted**,
  4,111 copied, **0 failed**, 25,910 members written; every package's written count
  matches its archive members on disk (`$HOME/tmp/opencode/gsc_tracks/`).
- **Automobilista/GSC family**: GSC batch converter verified 20/20 sampled; task #7
  (2026-12-11) raised this to a 500/500 stratified sample (0 failures) via
  `batch_convert.py --limit 500 --jobs 4 --family gsc`; 91,974 old-layout GMTs
  (91,962 GSC-encrypted) inventoried, full-corpus coverage still open.
- **RaceRoom**: `raceroom_to_gtr2.py` converts loose JCA GMTs via `volvo` key to GTR2 layout
  (write as-is) or `RaceGMT\0` variant (via `race_gmt.to_gtr2_gmt`); 14,603 GMTs across
  both games, 60/60 sampled clean; task #7 bounded samples (2026-12-11): 500/500 files
  each game (0 errors, all gtr2-layout) check mode; 150/150 written each game (0 errors)
  write mode; **full corpus run COMPLETE (2026-12-12): 16,629/16,629 GMTs
  written, 0 errors** (RaceRoomTheGame 4,226 all gtr2-layout; RaceRoomTheGame2
  10,377 = 9,405 gtr2-layout + 972 racegmt-converted; VolvoTheGame 2,026 all
  gtr2-layout); reports `$HOME/tmp/opencode/rr_full/*_report.txt`, summary
  `$HOME/tmp/opencode/rr_full/MEASUREMENT.md`; regression tests in
  `tests/test_raceroom_to_gtr2.py`.
- **Top Race 2009**: 118/118 GMTs decodable via `read_gsc_geometry()` with `skip=4`.
- **BMW M3 Challenge**: 26/26 same-name GMTs byte-identical to GTR2; `.bmw` = GMOTORMAS10
  (identical to `.gtr`); GSM discovery blocked by `.scn`-only discovery (see §3 WS8).
- **Superleague F2009**: 6 locations, 19 `.veh` (27 keys), 18 `.rcd` (talent, 15 values),
  3 `.cam`, 6 `.scn` — all parse successfully.
- **TC 2000**: 34 `.mas`, 36 `.veh`, 35 `.rcd` with distinct 12-key talent family; parser implemented.
- **F1 2000/2001/2002**: MAS type-2/5/6 readers verified (118/80/63 archives); MTS partial.
  Track packages (2026-12-13): F1 2000 17/17 layouts - **14,177 MTS meshes converted,
  0 failed, 17,898 written**; F1 2001 17/17 layouts - 20 converted, 10,471 failed
  (its `.mts` are mostly nested MAS payloads), 3,825 written; F1CS2000 17/17 layouts -
  14,177 converted, 0 failed, 17,898 written (identical to F1 2000, the corpora are
  byte-identical copies); all disk-verified.
  F1 2002 track packages COMPLETE (2026-12-13): 17/17 layouts, all `EXIT=0` -
  **316 MTS meshes converted, 11,920 rejected by the geometry quality gate, 4,691 members
  written**; verified with `track_package_report.py` (written counts match disk;
  `$HOME/tmp/opencode/f12002_tracks/`). The track tool now routes `.mts` members through
  the MTS decoder. Shared archives `CDB`/`CMAPS` remain unresolved.
  Task #12 (2026-12-11): 261/261 archives read OK; F12001 `.mts` = nested MAS type-2;
  F12002 MTS 12,632 geometry-decoded, 745 with triangles, 355 GTR2 GMTs written.
  F1CS2000 (2026-12-12): 118 type-5 MAS all read OK, same profile as F12000 (25,392
  `.vrl` + 5,517 `.bmp`); 100/100 sampled VRLs decode with the f1_2000 variant. Both
  F12000 and F1CS2000 are now `vrl` family roots in `batch_convert.py` (regression test).
- **NASCAR SimRacing**: MTS 4.10/4.20 readers; 1,506 `.hdr`/`.dat` MP3 pairs decoded.
- **SCGT**: 61 type-2 `.mas`; VRL→GTR2 converter verified (13,292/13,293 batch members).
  Track packages COMPLETE (2026-12-13, per-archive): 61/61 archives - **13,292 VRL
  meshes converted, 1 failed** (the known invalid member), 2,588 copied, 15,880 members
  written, **189 SCN/AIW configs extracted** from the archives (`$HOME/tmp/opencode/
  scgt_tracks/`). The tool now extracts scene/config members from archives and falls
  back to the VRL converter in isolated attempts.
- **RaceGMT**: full corpus run (2026-12-13) 643/643 written, 0 failures - also confirms
  the case-insensitive scanner finds every RaceGMT file; all 643 outputs re-parse with
  0 material problems.
- **GTR1 (GTR1Vanilla)**: 430 `.gtr` archives; batch 34,816/36,128 members. Vehicle-side
  (2026-12-12): `convert_car()` on `GameData/Teams` (1,837 files, 232 `.car`/`.veh`) ->
  232 car stubs, 960 archive members, 960 textures, 0 failed meshes. Probe
  (2026-12-12, 3 GMTs per archive): 367 probed, 355 convertible (173 via the
  object-mesh path); the 12 failures are descriptor-bearing meshes whose index lists
  yield no valid triangles (IGA_Barcelona/IGA_ENNA/IGA_OSCHERSLEBEN track meshes,
  Viper brake-light meshes) -> classified as degenerate index data, not a decoder gap.

### 2.3 Test tiers (measured)

| Tier | Tests | Wall | Policy |
|---|---|---|---|
| Quick | 250 (0 failures, 3 skipped) | 27–132 s (load-dependent; ≤60 s guideline stale) | First for any scoped change |
| Normal | 458 (0 failures, 5 skipped) | 564 s (2026-12-13 run, 52 modules) | Shared/risky code |
| Full | 1,041 | ~1,306 s at 4 workers (last measured) | **Explicit prompt only** — never automatic |

---

## 3. Workstream plan (detailed, prioritized)

Each workstream has: **Status**, **Verified**, **Next steps** (with done-when and budget),
**Priority** (P0 = unblocks mission, P1 = high reuse, P2 = breadth), and **Deadline** (none —
long-term; bounded investigation budgets per step).

### WS1 — Race07 track/car acceptance (P0, active)
- **Status**: Wedge/sky fixed; session entry 6/6 each Brno/Monza/Hill under DISPLAY:79;
  FootController crash FIXED at converter source 2026-12-11 (verified at file level);
  on-track driving on converted cars not confirmed — runtime blocked by page faults at
  null+0x36E at menu (Blocker #3); telemetry all zeros; pit-spot warning persists.
- **Verified**: 67/67 tracks, 33/33 cars; full-lap driving on BMW 320si (stock harness);
  task #2 (2026-12-11): `_fix_hdc_tire_settings` appends all 6 critical keys to binary
  Race07 `.hdc` (6/6 verified); 51/52 sandbox HDCs have all keys (exception: stock SafetyCar).
- **Next steps**:
  1. **Runtime confirmation of converted car** — task #2 attempted 4 bounded launches
     (details: `$HOME/tmp/opencode/gtr2_fc_fix_verify2/RESULTS.md`). Converter-level fix
     PASS; in-game confirmation BLOCKED by unrelated runtime instability (page faults at
     menu, no `PlayerFile::Restart` in trace). Do NOT claim in-game FootController
     verification. Resolve Blocker #3 (runtime stability) before retrying telemetry:
     use the exact successful-run env from `start_gtr2.sh`, no `+skipoptions`, then menu
     navigation to a valid car+track session. Done-when: telemetry shows nonzero vehicle
     name + gear changes + ≥5 m movement. Budget: ≤4 entry attempts per retry cycle.
     Runtime status 2026-12-12/13: `start_gtr2.sh` repointed to `gtr2_full_sandbox`
     (backup kept); a bounded attempt with the exact env reproduced **3,609 page-fault
     lines at null+0x36E** (menu reached via `VidMan::Enter()`, no
     `PlayerFile::Restart`). Root-cause chain and all ruled-out hypotheses:
     `knowledge/topics/runtime-wine.md`; evidence in
     `$HOME/tmp/opencode/gtr2_blocker3_attempt_20261212/RESULTS.md`. Next discriminator:
     debugger backtrace of the faulting thread.
  2. **Bounded Blocker-6 measurement** — **DONE 2026-12-11 (task #3)**: reconverted
     Brno and Brno_2007 with the `local_dir` fix; unresolved refs dropped 1→0 and
     3→0 (total 4→0), 0 failed meshes, ~5 min. This is a single-track verification,
     NOT a full-corpus re-measurement — the 176/211 corpus baseline remains untouched.
     Follow-up bounded re-measurement (2026-12-12) on the tracks with the most
     unresolved refs (Karlskoga, Karlskoga_10, Imola_2007): 3/3 converted, 0 invalid,
     0 errors, but **71 unresolved instances across 45 distinct names** remain
     (old report: 69 instances for the same three) -> the `local_dir` fix helps some
     tracks (Brno) but not these.
     **FULL-CORPUS COUNT COMPLETE (2026-12-13)**: 67 items, 67 converted, 0 invalid,
     0 errors (9,549 s / 2.65 h) -> **107 distinct unresolved names / 150 instances**,
     exactly matching the earlier `wholegame_tracks2` report. The corpus number is now
     confirmed at full scale.
     Evidence: `$HOME/tmp/opencode/blocker6_verify/RESULTS.md`. Do NOT run the full
     67-track sweep in a bounded session (previous run >2 h, 3.4 GB RAM).
  3. **Pit-spot warning**: offline classification (2026-12-12, bounded ≤4 attempts) found
     no track-data anomaly: converted Brno AIW has 19 pitpos / 57 garpos (stock Donington
     16/48); pit spots map monotonically onto the pit-lane tail of the waypoint path in both
     (Brno idx 1285-1303/1304; Donington 949-964/965); GDB PitOrder/sharing counts are
     comparable to stock (Brno 8 entries / sum 13 vs Donington 7-13 entries / sums 14-26,
     so strict equality is not a GTR2 convention); the car-side placeholder PitGroup is
     already cleared by `_fix_car_keys`. Static analysis of GTR2.exe (objdump, 2026-12-12):
     both warning sites (`driver.cpp` lines 898 @ `0x42a1ea` and 6082 @ `0x4236b1`) log only
     when the assignment call returns **0** and global `[0x944608] != 5`; the assigned spot
     is stored at `driver+0x4f90`. The assignment function (`0x403620`) is a nearest-position
     spatial query over a pit-spot tree (position at object `+0x98/+0x9c/+0xa0`, children at
     `+0x110/+0x118/+0x130`). So the warning is a runtime spatial lookup returning 0, not a
     config-parse failure. Remaining discriminator requires a debugger breakpoint (inspect
     the tree and the queried position), blocked by Blocker #3. NOT fully resolved.
- **Guard**: all runtime experiments must use `docs/gtr2-runtime-setup.md` UMU-Proton path.

### WS2 — rFactor 1 whole-game vehicle conversion (P1, active)
- **Status**: 16/16 locations converted; vehicle inventory + 12/12 batch verified.
- **Verified**: 272 `.veh`, 23 `.hdv`, 18 `.pm`; MAS archives convert (structural + semantic);
  failure taxonomy complete (single fidelity-gap warning). Task #6: `vehicle_to_gtr2.py`
  shared facade re-exports the family-agnostic `convert_car()` implementation; verified
  across 4 families (Race07 33/33, RF1 12/12, BMW M3 + Safetycar, Volvo S40 + SafetyCar —
  all 0 failed meshes). No refactor was needed — the implementation was already generic;
  the facade gives one stable import point + CLI and 2 regression tests.
  Audio/UI inventory (2026-12-12): Sounds 517 `.wav` + 4 `.sfx` + 1 `.txt`; UIData 9 `.wav`,
  7 `.txt`, 6 `.mas`, 4 `.uit`, 4 `.ico`, 3 `.bik`; corpus 23 `.sfx` / 0 `.aud` / 526 `.wav`.
  `.sfx`->`.aud` mapping IMPLEMENTED (`text_convert.convert_sfx_to_aud`): keeps shared
  `VS_*` sound keys, drops RF1-only engine-model parameters, fills missing GTR2 template
  keys (verified on `default.sfx` + a stock `.aud`: 91 kept, 73 filled, 0 missing);
  131/166 keys are shared between the formats. Regression tests in `tests/test_text_convert.py`.
  WIRED into `convert_car()` 2026-12-12: a car's `.sfx` is written as `.aud`
  (report key `.sfx->.aud`; verified on RF1 Hammer -> `Hammer.aud`).
- **Next steps**:
  1. **Integrate the HDC FootController fix into the vehicle pipeline**: the 6-key fallback
     lives in `_fix_hdc_tire_settings()`; RF1 uses `.hdv`, not `.hdc`, so confirm whether
     converted RF1 vehicles need an explicit `.hdc` emitted or whether the fix is Race07-only.
     **DECISION 2026-12-11** (recorded in `knowledge/topics/vehicles.md`): the 6
     critical HDC keys (SpringMult, CGOffsetX, DamperMult, CorrectedInnerSuspHeight,
     AllowNoAntiSway, RearAntiSwayRate) are already present in RF1 `.hdv`
     files (22/23; only `rF3.hdv` lacks `CorrectedInnerSuspHeight`), so no explicit
     `.hdv` emission is needed; the Race07 `.hdc` binary fix was required because
     those binary files lacked the keys.
  2. **Whole RF1 vehicle batch report**: DONE (2026-12-11) — manifest at
     `$HOME/tmp/opencode/rf1_vehicle_batch/manifest.json` (12 items: FormulaIS, Hammer,
     Howston, NationalStockCar, PaceCar, Panoz, Rayzor, RebeZ, Venom, ZR, rF3, rTrainer;
     all 0 failed meshes; each carries the single documented physics warning class
     `missing .eng or .hdc`).
  3. **Physics fidelity table**: DONE (2026-12-11) — all 23 source `.hdv` files have a
     matching converted `.hdc` with identical key sets (0 dropped, 0 added keys).

### WS3 — GTL whole-game conversion (P1, active)
- **Status**: 11/11 locations; whole-game driver verified; HAT generation operational.
  Parity check (2026-12-12, converted GTL Hockenheim `gtl_pilot_fix2` vs stock GTR2
  Hockenheim, GP/NT/SH): AIW waypoints near-equal (1,173 vs 1,175; 998 vs 1,000; 748 vs
  750), pitpos 18 vs 19, garpos 54 vs 57, **grid 61 vs 141**; GDB keys 63 vs 88 —
  converted output lacks the stock pit sections (`PitOrder`/`PitGroup`/`NumberSharingPit`,
  absent from the GTL source GDB too), plus `AIWetGrip`, `FrontTireHeatMult`,
  `PlayerTireWear`, `Practice1Day/Start`, and adds weather/fog keys (`AmbientTemp`,
  `Conditions`, `*FogDensity`, `TrackTemp`, `Minute`, ...). Gaps are config-side;
  runtime effect unverified.
  Classification (2026-12-12): the AIW deltas are **source-side, not conversion loss** —
  GTL source = converted exactly (grid 61, pitpos 18, garpos 54) while stock GTR2 has
  141/19/57. Stock-GTR2 GDB key presence across 34 track GDBs: `Practice1Day/Start`
  34/34 (universal), `PitOrder`/`NumberSharingPit` 32/34, `AIWetGrip` 29/34,
  `FrontTireHeatMult` 29/34, `PlayerTireWear` 28/34 (optional). Converted GTL output lacks
  all of them; only the pit sections and session scheduling look potentially meaningful.
  Material-name parity (2026-12-12): converted GTL Hockenheim has 2,117 material instances
  (397 distinct names); **384/397 exist in the stock GTR2 material index** (4,080 names).
  The 13 missing are GTL-specific; 9 have close stock counterparts measured 2026-12-12:
  `DMSB01`->DMSB02/03, `DMSB_GLASS`->DMSB*, `DOORLIGHT`->DOOR*, `FENCE1/2`->FENCE*,
  `GLASS_EMAP`->GLASS*, `STANDLOW3`->STAND*, `STLIT`->STLITA; the 5 `PUBLIEK_A..E` crowd
  materials (Dutch "public") have no same-name stock match but GTR2 uses `CROWD*` /
  `PEOPLEA-B`. So the shader-translation gap is small and bounded.
- **Next steps**: map the 13 GTL-only material names to stock equivalents (or document them
  as intentional); decide whether to copy the `Practice*`/pit keys from the GTR2 template
  into converted GTL GDBs; whole-game batch report (done-when: report with 0 invalid items
  + classified limitations). Vehicle-side (2026-12-12): `convert_car()` on
  `GTLSteam/GameData/Teams` (1,307 files) -> 96 car stubs, 201 archive members,
  201 textures, 2 meshes, 0 failed meshes.

### WS4 — GameStockCar whole-game conversion (P2, active)
- **Status**: 10/10 locations converted and validated. Vehicle-side (2026-12-12):
  `convert_car()` on `GameData/Vehicles` (281 source files, 35 `.veh`) converted
  206 archive members / 206 textures, 0 failed meshes, 0 unresolved refs (single
  documented warning `missing .eng or .hdc`); manifest
  `$HOME/tmp/opencode/veh_family_batch/manifest.json`.
- **Next steps**: physics mapping detail (reuse WS2 key-map method); runtime checks
  where the UMU-Proton harness is available.

### WS5 — Automobilista / GSC full corpus coverage (P1, active)
- **Status**: GSC batch converter verified 20/20 sampled; task #7 (2026-12-11) raised this
  to a 500/500 stratified sample (0 failures) via `batch_convert.py --limit 500 --jobs 4
  --family gsc` across all four roots. Full-corpus enumeration (91,962 GMTs, ~55 GB) is a
  multi-hour job and remains open. Evidence: `$HOME/tmp/opencode/gsc_full/MEASUREMENT.md`.
  Added `--family` CLI option to `batch_convert.py` with regression test.
  Incremental `gsc_survey.py` runs advanced the cache, then a full survey completed
  (2026-12-13): 15,873 s (4.4 h), EXIT=0, 223,668 members classified. **Its "3.1%
  decodable" figure is STALE**: re-checking a sample of cached-False members with the
  current decoder now decodes **100/100**, so the cache was built by older decoder
  versions and understates decodability. The current truth is the batch runs
  (177,599/182,709 = 97.2% of the four original roots, each written mesh UV-verified
  against its decoded source). The stale cache was moved out of the repo
  (`$HOME/tmp/opencode/gsc_gmt_index_STALE_20261213.json`); a fresh survey rebuilds it.
  Track packages (2026-12-13, `track_to_gtr2.py`): Top Race 24/24 layouts
  (36,588 converted), TC 2000 24/24 (30,332), Superleague 6/6 (3,636), Lexus 3/3
  (1,603), Copa 6/6 (12,038 converted, 28 failed). The runner discovers layouts by
  SCN or AIW, resolves `GameData/Locations` case-insensitively and iterates NUL-safely.
  Track-level note: Automobilista locations ship no `.scn` (checked Adelaide:
  none loose and none inside its three MAS), so `rf1_whole_game` discovers 0 items for
  Automobilista; only GMT-level batch conversion applies there for now. Corpus-wide check
  (2026-12-13): of 470 AMS MAS archives, **none packs** `.scn/.trk/.aiw/.gdb/.cam/.grd`;
  those stay loose (AIW 145, GDB 173, CAM 174 files) while only 2 `.scn` and 0 `.trk` exist
  in the whole corpus. So a GTR2 track package for AMS needs the TRK/SCN synthesized from
  GDB + AIW + the mesh archives rather than converted - **implemented 2026-12-13** as
  `track_to_gtr2.py` (MAS -> validated GTR2 archives with GSC GMT decoding,
  JCA-decrypted GDB/CAM/CIN, SimBin AIW, synthesized TRK). Bounded Ibarra run
  (`--limit 40`): 4 archives, 80 GMTs converted, 291 files copied, 0 failed, 371 members
  written; `Ibarra.trk` references all four `.gtr` archives + Misc.gtr; AIW parses with
  954 waypoints; all archives are MAS type 0. Second layout (2026-12-13):
  InterlagosHistoric/Interlagos76 with `--jobs 4` and `--limit 300`: 5 archives,
  628 GMTs converted, 0 failed, 810 members written, `Interlagos76.trk` produced
  (parallel path verified in a real run). A bounded 5-layout AMS loop (limit 200,
  `--jobs 4`) added Ascurra (243 converted / 47 failed), Brasilia + BrasiliaAlt
  (305 / 75 each) and BuenosAires12 (206 / 0), plus the BuenosAires 7/8/9/base variants:
  19 layouts total (added Buskerud, Cordoba, Curitiba and others), 5,433 converted,
  298 failed (the known `no_submeshes` class), 11,573 members written.
  Shared-content mode added (2026-12-13): `--content-dir` converts each location
  archive ONCE (resumable by existence) instead of duplicating it per layout - verified
  on InterlagosHistoric: Interlagos76 filled 115 MB (5 archives, 228 GMTs at limit 100)
  and InterlagosOuter reused all 5 archives, writing only its 5 config files.
  GTR 2004 track packaging COMPLETE (2026-12-13): 18/18 layouts, all `EXIT=0` -
  **47,999 GMTs converted, 2,715 failed (5.4%), 59,702 members written**; verified with
  `track_package_report.py` (written counts match disk for every package;
  `$HOME/tmp/opencode/gtr1_tracks/`).
  Full Automobilista track run COMPLETE (2026-12-13): 122 layouts, all `EXIT=0` -
  **50,873 GMTs converted, 2,445 failed (4.6%), 214,587 members written** with shared
  content (6.6 GB of archives converted once). Verified with
  `track_package_report.py --content-dir`: written counts match disk for every layout
  (`$HOME/tmp/opencode/ams_full/`). The tool is general to the GSC family:
  TC 2000 `Viedma` uses its own SCN (`scn_source=Viedma.SCN`) and produces a valid TRK.
  Full Ibarra package (no limit) COMPLETE: 1,176 GMTs converted, 297 copied,
  **114 failed** (members the geometry quality gate rejects), 1,473 members written.
  Regression test `tests/test_track_to_gtr2.py` (2 tests). Remaining: full-corpus
  runs per title and review of the 114 rejects.
- **Next steps**:
  1. **Full corpus coverage measurement**: `batch_convert.py --jobs 4 --limit 0` (4 original
     roots) writing to `$HOME/tmp/opencode/gsc_full/`. Done-when: report with
     scanned/written/skip reasons. Budget: multi-hour; schedule in a dedicated long-running
     session, not a bounded turn (converter writes its report only at completion).
     First attempt (2026-12-12, ~78 min) ABORTED with `unknown ISI signature
     0x3fb527af3ffd5c10` (EXIT=2, 0 outputs) because it ran pre-fix code;
     `decode_gsc_member` now returns `None` for unknown signatures (commit 9767995) and
     the run was relaunched 2026-12-12 with the fixed code.
     **Relaunched run COMPLETE: 182,709 scanned -> 177,599 written, EXIT=0. COLLISION-FIX
     RE-RUN COMPLETE (2026-12-13): 182,709 scanned -> 177,599 written and
     **177,599 unique files on disk** - written count equals unique files, confirming
     the de-duplication fix.**
     Skips: 4,826 `no_gsc_geometry` plus small material-prefix classes (GRDIRTB 98,
     ASPHALTROOF 52, F_DIRT_MISC 44, F_DIRT_TYRE 40, ...). The run started before the
     collision-safe naming fix, so 177,599 conversions landed in 115,527 unique files
     (9.3 GB); the fix is committed and a re-run with it was launched to materialize
     the complete output set. Report: `$HOME/tmp/opencode/gsc_full/report.txt`
     (first-run copy: `report_run1_prefix_collisions.txt`). Stratified validation of
     the first-run outputs (every 100th file): 1,156/1,156 re-parse, 2,100 meshes /
     2,121 materials, 0 material-validation problems.
     **Collision-safe re-run COMPLETE (2026-12-13)**: 182,709 scanned -> 177,599 written
     (EXIT=0); 45,077 `_2` and 13,777 `_3` de-duplicated outputs, 14 GB. On disk:
     **177,596** - 3 outputs lost to a residual edge case (the de-duplicator counts per
     base name, so a renamed `X_2.gmt` can overwrite a natural `X_2.gmt`; 51 source
     members already carry `_2` stems). Fix planned in §12.1.
     `no_gsc_geometry` classified (2026-12-12, 2 GMTs sampled per archive across all 764):
     916 sampled, 12 failing -> `no_submeshes` 10, `unknown_signature` 2 (decryptable but
     the GMT has no decodable submesh). So the class is dominated by members whose
     post-decryption GMT carries no usable geometry, not by key problems.
  2. **Dependency-resolution validation at scale**: resolved vs unresolved texture refs,
     material preservation, with classified reasons. Done-when: numeric report.
     Bounded evidence (2026-12-12) on the 500 converted GSC sample outputs: 500/500 parse
     with `gmt_format`, 775 meshes / 775 materials, **0 material-validation problems**
     (`validate_materials.check_gmt`). Remaining: source-aided unresolved texture-ref
     matching (needs the source archive index) — DONE 2026-12-12: scanned 764 source MAS
     directory tables (9.5 s, 55,032 member names); the 500 outputs reference 86 distinct
     texture names -> **85 resolved in source, 1 unresolved** (`DUFRY.DDS`; related
     `AO_DUFRY.DDS` and `DUFRYTENT.GMT` exist, so it is a missing source asset).
     Material-prefix notes reviewed (2026-12-12): the stock GTR2 material-name index
     (78 track archives, 13,526 GMTs, 4,080 distinct names) contains `PITDIRTY1`,
     `PITDIRTY2` and `TARMAC` (now exempt from the heuristic in `validate_materials`)
     but not `BLACKDIRT`, the `RGED_*`/`RDCP_*` grass variants, `JUPILER_GRASS`,
     `TORRE WALL DIRT`, `BARANDAS WHITE DIRT` or `BRICKSBLUE_DIRT`.
     **Decision 2026-12-13: accept the notes (advisory), no rename.** Material names are
     referenced by texture/material bindings, there is no stock GTR2 equivalent for these
     names, and the notes are warnings only (the outputs parse and validate).
     StockCarExtreme track packages COMPLETE (2026-12-13): 70/70 layouts, all `EXIT=0` -
     **140,126 GMTs converted, 1,485 failed (1.05%), 157,283 members written** (12 GB).
     Verified with `track_package_report.py`: every package's written count matches its
     archive members on disk (`$HOME/tmp/opencode/sce_tracks/`).

### WS6 — RaceRoom conversion (P1, active)
- **Status**: `raceroom_to_gtr2.py` implemented; 60/60 sampled RaceRoom GMTs convert;
  3 regression tests. Task #5 (2026-12-11): the converter is already source-agnostic
  (auto-detected key + arbitrary source dir), so VolvoTheGame's 2,026 JCA GMTs
  convert with **no functional change** — 30/30 sampled convert (all `gtr2-layout`).
  `python3 raceroom_to_gtr2.py --check ../isimotor/VolvoTheGame` works as-is.
  Bounded stratified samples (2026-12-11): check mode, limit 500 per game —
  RaceRoomTheGame / RaceRoomTheGame2 / VolvoTheGame each 500/500 files, 0 errors,
  all `gtr2-layout`; write-enabled bounded sample, limit 150 per game — each
  150/150 files written, 0 errors, all `gtr2-layout`. Outputs under
  `$HOME/tmp/opencode/rr_sample_out/`.
  Full-corpus run launched in the background (2026-12-11) into
  `$HOME/tmp/opencode/rr_full/` (RaceRoomTheGame 4,226 GMTs, RaceRoomTheGame2
  10,377, VolvoTheGame 2,026; ~3.7 h at ~0.8 s/file; launcher
  `$HOME/tmp/opencode/run_rr_full.sh`; reports per game in
  `$HOME/tmp/opencode/rr_full/*_report.txt`).
  Full run COMPLETE (2026-12-12): 16,629/16,629 GMTs written, 0 errors
  (RaceRoomTheGame 4,226 all gtr2-layout; RaceRoomTheGame2 10,377 = 9,405
  gtr2-layout + 972 racegmt-converted; VolvoTheGame 2,026 all gtr2-layout).
  Vehicle-side batch COMPLETE (2026-12-12, `$HOME/tmp/opencode/veh_family_batch/manifest.json`):
  RaceRoomTheGame 202 meshes / 840 archive members / 680 textures / 38 car stubs;
  RaceRoomTheGame2 469 / 1,385 / 1,034 / 102; VolvoTheGame 454 / 856 / 440 / 16 — all
  0 failed meshes (2,149 s + 3,553 s + 1,789 s).
  Independent validation of the outputs (2026-12-12): 16,629/16,629 re-parse,
  28,755 meshes / 28,756 materials, 0 hard material problems (only advisory
  terrain-prefix notes).
- **Next steps**:
  1. **Full corpus run**: **DONE 2026-12-12** — `raceroom_to_gtr2.py` on both RaceRoom
     games (14,603 GMTs) and VolvoTheGame (2,026 GMTs) into `$HOME/tmp/opencode/rr_full/`:
     16,629/16,629 written, 0 errors (manifest: `$HOME/tmp/opencode/rr_full/MEASUREMENT.md`).
  2. **Vehicle/track config mapping**: RaceRoom ships `.car/.gdb/.aiw/.cam/.aud/.lma/.fxm/.rcs`;
     determine which are GTR2-compatible as-is vs need adapters. Done-when: compatibility table.
     **Compatibility table measured 2026-12-12** across RaceRoomTheGame (144 configs),
     RaceRoomTheGame2 (262) and VolvoTheGame (126): every sampled file of `.aiw`, `.aud`,
     `.cam`, `.car`, `.eng`, `.fxm`, `.gdb`, `.lma`, `.rcs`, `.trk` parses with existing
     tools (0 failures) — `.aiw/.cam/.car/.gdb/.aud/.eng/.rcs/.trk` via
     `simbin_text_tool`, `.fxm/.lma` via `fxm_tool.read_header`. `.hdc/.svm/.ini/.tyr/.scn`
     are handled by the vehicle/text pipeline (`.hdc` via `convert_car`, `.svm` via the
     TC2000 validator, `.ini/.tyr` text, `.scn` by the text tools).
     Key-level compatibility (JCA decrypted, 2026-12-12; RR files / GTR2 files):
     `.aiw` 52/53 keys with **51 shared** (1 RR-only, 2 GTR2-only) -> directly
     compatible; `.cam` 26/21 keys with **20 shared** -> compatible; `.gdb` 149/99
     keys with **86 shared**, 63 RR-only (RaceRoom extensions: aero, brakes,
     applicationid, category...) and 13 GTR2-only. Normalized-name matching found
     **0 of the 63** RaceRoom-only `.gdb` keys with a GTR2 counterpart (they are
     RaceRoom runtime extensions: aero, brakes, category, fog multipliers, difficulty,
     driver...), so the adapter is simply: keep the 86 shared keys, drop the rest, fill
     the 13 GTR2-only keys from the template (what `_adapt_config` already does). The 13
     GTR2-only keys are `ambienttemp`, `conditions`, `minute`, `qualify2day/start`,
     `rainnightfogin`, `roadbumpamp/len`, `tracktemp`, `trackwetness`,
     `unlockgold/pass/points` (weather, second qualifying session, unlocks).
  3. **HAT generation for converted tracks** where a GTR2 reference layout exists.
     Track packaging (2026-12-13): `raceroom_track_to_gtr2.py` assembles a GTR2-style
     loose-file track tree (RaceRoom keeps content loose and references it via TRK
     SearchPaths, with no MASFile entries). Bounded HockenheimGP run: 100 GMTs
     converted, 0 failed, 546 media copied, 24 configs decrypted (TRK 17,489 lines;
     AIW 1,162 waypoints); regression test `tests/test_raceroom_track_to_gtr2.py`.
     **Full HockenheimGP package COMPLETE (2026-12-13, --jobs 4)**: 4,009 GMTs converted,
     **0 failed**, 546 media copied, 24 configs, 0 errors - 4,009 files on disk match the
     written count (219 MB). The National and Short layouts also COMPLETE (each 4,009
     converted / 0 failed / 24 configs / 4,009 on disk), so all 3 Hockenheim layouts are
     packaged (`$HOME/tmp/opencode/rr_hockenheim_layouts/`). SearchPath audit of a package
     TRK (14 entries): the 4 track-specific paths resolve inside the package, while
     10 `GAMEDATA\LOCATIONS\SHARED\*` entries come from the GTR2 installation (as with
     stock tracks).
     RaceRoomTheGame2 track packages (2026-12-13): Hockenheim GP/National/Short COMPLETE
     (each 4,015 GMTs converted, 0 failed, verified against disk) - 12,045 GMTs total;
     Imola_2008/Laguna_Seca/Nurburgring rerun COMPLETE: 5,878 GMTs converted (1,592 +
     1,149 + 3,137), **0 failed**, disk matches exactly, 904 media decrypted
     (`$HOME/tmp/opencode/rr2_tracks/`). The Hockenheim RR2 packages predate the media
     decryption fix (their DDS are JCA-wrapped) and can be regenerated on demand.
     VolvoTheGame track packages COMPLETE (2026-12-13): Chayka 1,161 GMTs + Gothenburg
     396 GMTs converted, **0 failed**, 870 media decrypted, disk matches
     (`$HOME/tmp/opencode/volvo_tracks/`).
     Checked 2026-12-12: the corpus ships only 11 source `.hat` files across the three
     RaceRoom games (Race07 has 93), and the generator needs a same-stem source `.hat`
     plus a converted track tree; no RaceRoom track pipeline exists yet, so this step is
     blocked on track-level conversion, not on HAT tooling.

### WS7 — Top Race 2009 conversion (P2, active)
- **Status**: 26 `.mas`, 41 `.veh`, 40 `.rcd`, 27 `.cam` inventoried. Task #13
  (2026-12-12): full MAS inventory is **18,311 `.gmt` members** (plus 5,100 `.dds`,
  972 `.tga`, 189 `.mp3`, 132 `.bmp`, 58 `.psh`, 37 `.vsh` in 24,807 members / 26 MAS).
  The earlier 118 figure was a subset. 200/200 sampled GMTs decode with the shared
  GSC skip=4 decoder (`decode_gsc_member`); `SimuladorTopRace2009` is now a `gsc`
  family root in `batch_convert.py` (regression test) and a 100/100 batch sample
  converted with 0 failures (`reason[ok]=100`).
- **Full corpus coverage DONE (2026-12-12)**: 18,311 scanned -> **18,190 written**;
  skips classified: 1 `no_gsc_geometry`, 120 material-verification notes
  (`BLACKDIRT` looks like terrain but lacks a SimBin prefix; suggest prefix `DIRT`).
  Report: `$HOME/tmp/opencode/gsc_family_full/SimuladorTopRace2009_report.txt`.
  Vehicle-side (2026-12-12): `convert_car()` on `GameData/Vehicles` converted 118 meshes,
  359 archive members, 241 textures, 0 failed meshes (manifest
  `$HOME/tmp/opencode/veh_family_batch/manifest.json`).
- **Next steps**: review the 120 BLACKDIRT prefix notes (material naming gap, not a
  converter bug); texture/sound conversion.
  Track packages (2026-12-13): full run over all 24 Top Race layouts with
  `track_to_gtr2.py` COMPLETE - 24/24 EXIT=0, 52 archives, **36,588 GMTs converted**,
  12,618 copied, **2 failed**, **49,206 members written**, 72 configs and **24 TRKs**.
  Reports: `$HOME/tmp/opencode/tr2009_tracks/` (per-layout JSON + run.log).

### WS8 — BMW M3 Challenge conversion (P1, active — track path DONE 2026-12-11)
- **Status** (task #4): `.bmw` archives are GMOTORMAS10 (= GTR2 `.gtr`) with GTR2-layout
  GMTs; 26/26 same-name GMTs byte-identical to GTR2. Whole-game track conversion now
  works: `discover()` accepts `.trk` (BMW has 1 location dir with GP+SP TRKs),
  `_shared_archives()` includes `.bmw`, `text_convert.convert_tree()` converts
  `.bmw`→`.gtr`, TRK MASFile `.bmw`→`.gtr` rewrite + teammaps2/Misc conventions applied,
  and `teammaps.bmw`→`teammaps2.gtr` renamed. Real run: **1/1 item converted, 0 invalid,
  0 errors** (13.7 s), 7 valid `.gtr` archives. RF1=16/GSC=10/GTL=11 locations unchanged.
- **Next steps**:
  1. **Vehicle-side conversion**: BMW ships 2 `.car`-family teams with `.hdc/.eng/.tyr`;
     reuse `convert_car()` (WS2) to convert the BMW M3 car. Done-when: car tree converts
     with 0 failures. **DONE 2026-12-12**: `convert_car()` on `Teams/BMW/BMW M3`
     (109 files) -> 16 car stubs, 35 archive members, 33 textures, 0 failed meshes,
     0 unresolved refs, no physics warnings (manifest
     `$HOME/tmp/opencode/veh_family_batch/manifest.json`).
  2. **Generalize as `carryover_to_gtr2.py`**: DONE 2026-12-12 — byte-preserving carryover
     tool for GTR1/BMW/Volvo/GSC source archives into validated GTR2 MAS archives
     (GTR2-layout GMTs + media carried as-is; old-layout counted and skipped; duplicates
     de-duplicated; written archive re-read and byte-compared; optional `--reference`
     same-name classification). Verified on BMW SAFETYCAR.bmw (6/6 carried+validated) and
     teammaps.bmw (18 carried: 2 identical / 16 different vs GTR2 reference); regression
     tests `tests/test_carryover_to_gtr2.py`.

### WS9 — Superleague F2009 conversion (P2, active)
- **Status**: Config parsers verified (6 locations, 19 `.veh`, 18 `.rcd`, 3 `.cam`, 6 `.scn`).
  Task #14 (2026-12-12): 28/28 MAS archives read OK; **3,773 GMT members** (+2,285 dds,
  993 tga, 92 bmp, 58 psh, 37 vsh, 27 jpg, 7 gfx); GMTs are ISI-encrypted with **skip=4**
  (old-layout after decryption, verified `is_old=True`); 100/100 batch sample converted
  through the GSC family (`reason[ok]=100`); `SuperleagueFormula2009` added as a `gsc`
  family root (regression test).
- **Full corpus coverage DONE (2026-12-12)**: 3,773 scanned -> **3,734 written**;
  39 skips all of one class (terrain material names lacking a SimBin prefix:
  GRASS/DIRT/ROAD suggestions, e.g. RGED_TRACK2GRASSNS 13, RDCP_RUMCAP2GRASS 9,
  RGED_OVAL2GRASS 6). Report:
  `$HOME/tmp/opencode/gsc_family_full/SuperleagueFormula2009_report.txt`.
  Vehicle-side (2026-12-12): `convert_car()` on `GameData/Vehicles` converted 91 archive
  members, 91 textures, 0 failed meshes.
  Track packages (2026-12-13): all 6 layouts COMPLETE (EXIT=0) - 19 archives,
  **3,636 GMTs converted**, 2,325 copied, **0 failed**, 5,961 members written,
  including `Magny Cours` (space in the name fixed in the runner by NUL-safe iteration).
- **Next steps**: review the terrain-material prefix notes (naming gap, not a converter
  bug); track/vehicle runtime conversion.

### WS10 — TC 2000 conversion (P2, active)
- **Status**: RCD/talent parser implemented; 34 `.mas`, 36 `.veh`, 35 `.rcd`, 14 `.hdv`, 12 `.svm`.
  Task #14 (2026-12-12): 34/34 MAS archives read OK; **18,888 GMT members** (+3,150 dds,
  1,143 tga, 132 bmp, 58 psh, 37 vsh, 189 mp3); GMTs are ISI-encrypted with **skip=4**
  (old-layout after decryption on 20/20 sampled); 100/100 batch sample converted through
  the GSC family (`reason[ok]=100`); `TC2000` added as a `gsc` family root (regression test).
- **Full corpus coverage DONE (2026-12-12)**: 18,888 scanned -> **18,574 written**;
  skips: 1 `no_gsc_geometry`, 313 material-prefix notes (BLACKDIRT 310 plus 3 unique
  names). Vehicle-side (2026-12-12): 156 archive members, 186 textures, 0 failed meshes.
  Track packages (2026-12-13): full run over all 24 TC 2000 layouts COMPLETE - 24/24
  EXIT=0, 71 archives, **30,332 GMTs converted**, 14,074 copied, **2 failed**,
  **44,406 members written**, 72 configs and 24 TRKs (`$HOME/tmp/opencode/tc2000_tracks/`).
- **Next steps**: review material-prefix notes (naming gap, not a converter bug).

### WS11 — F1 2000/2001/2002 full corpus (P2, active)
- **Status**: MAS readers verified (type 2/5/6; 261 archives); textures decoded (315 + 5,243).
  Task #12 full-coverage measurement (2026-12-11): **261/261 MAS archives read OK, 0 failures**
  (F12000 118: 25,392 .vrl + 5,517 .bmp; F12001 80: 11,365 .mts; F12002 63: 13,100 .mts).
  Structural finding: F12001's `.mts` payloads are **nested MAS type-2 archives**, not CUBE
  MTS (F12002: 12,640 true CUBE MTS 4.10 + 460 nested MAS); a 50-payload F12001 sample read
  50/50 as nested MAS with 169 inner entries (143 extension-less, 25 `.bmp`). F12002 MTS: mesh table 12,632,
  geometry decoded 12,632, **triangles present 745, GTR2 GMT written 355** (supersedes the
  earlier 389/~1,715 estimate, which spanned F12002/F1C/NascarSimRacing). Evidence:
  `$HOME/tmp/opencode/f1_coverage/MEASUREMENT.md`.
- **Next steps**:
  1. ~~Full corpus coverage measurement on all 261 MAS archives~~ **DONE 2026-12-11**.
  2. MTS 4.10 conversion: 355/12,632 F12002 meshes convert to GTR2 GMT (745 have triangles);
     **full F12002 MTS run DONE (2026-12-12): 12,640 scanned -> 355 written,
     12,285 `mts_no_plausible_geometry`, EXIT=0** (outputs under
     `$HOME/tmp/opencode/f12002_mts_full/`). F1 Challenge measured 2026-12-12: 14,834
     `.mts` members (13,769 v4.10 + 1,065 nested-MAS), 13,766 geometry-decoded, 955 with
     triangles, **470 converted**; full F1C MTS run DONE: 13,769 scanned -> 470 written,
     13,299 `mts_no_plausible_geometry`, EXIT=0 (outputs in
     `$HOME/tmp/opencode/f1c_mts_full/`); all 825 written MTS GMTs (355 F12002 +
     470 F1C) re-parse with 0 material problems. Do NOT attempt 4.20 geometry
     (hard blocker, §4).
  3. Vehicle/texture conversion where feasible. Texture extraction demonstrated 2026-12-13:
     40 F1 2000 MAS archives -> 10,773 files (1,355 BMPs) in 178 MB via
     `mas_tool.py extract --as-bmp` (`$HOME/tmp/opencode/f1_textures_bmp/`).
     Vehicle-side (2026-12-12): `convert_car()` on
     the three F1 Vehicles trees converted F12000 50/50, F12001 29/29, F12002 115 archive
     members / 129 textures, 0 failed meshes; F1C 42 archive members / 132 textures and
     F1CS2000 50/50 also convert, 0 failed meshes (manifest
     `$HOME/tmp/opencode/veh_family_batch/manifest.json`). F12000 VRL variant DECODED 2026-12-12:
     `read_vrl()` now falls back to the F1 2000 layout (measured on 200/200 sampled VRLs:
     per-vertex sections 32/16/16/4/4, M count at table[8], index block at table[9], M-float
     coordinate arrays at table[10]/[11]; nonzero 60-byte prefix allowed; accepted only
     when every invariant holds, indices are in range and coords are finite). The journal
     sample went from 0/100 to **100/100 written** (`batch_convert --family vrl` on
     F12000); regression tests added in `tests/test_simbin_text_tool.py`.
     **Full corpus run DONE (2026-12-12)**: 25,392 scanned -> **25,392 written**, all
     `ok`, `EXIT=0` (25,368 files on disk; 24 output-name collisions overwrite, since
     names are `archive_stem_member_stem.gmt`). Report:
     `$HOME/tmp/opencode/f12000_vrl_full/report.txt`.

### WS12 — NASCAR SimRacing (P2, active)
- **Status**: MTS 4.10/4.20 readers; 1,506 MP3 pairs decoded. Full corpus coverage
  (2026-12-12): **26,541 MTS members** (loose + 311 MAS) = **25,757 version 4.20 +
  784 version 4.10**; mesh table/geometry decode on 26,458; **triangles present on only
  22**; 0 convert to GTR2 GMT with the M-FPDriver2 template (no triangle data).
- Vehicle-side (2026-12-12): `convert_car()` on `GameData/Vehicles` (2,664 files, 181
  `.veh`) -> 823 archive members, 1,533 textures, 0 failed meshes (manifest
  `$HOME/tmp/opencode/veh_family_batch/manifest.json`).
- Track assembly (2026-12-13, `track_to_gtr2.py`): 125 layouts, all `EXIT=0` -
  **0 meshes converted, 82,880 MTS rejects** (the 4.20 skinned-geometry hard blocker),
  23,543 members written (textures/configs/TRKs); disk-verified
  (`$HOME/tmp/opencode/nascar_sr_tracks/`). A package with 0 geometry is assembled
  structure only, not usable content.
- **Next steps**: 4.20 geometry is hard-blocked (needs external bone data, §4 blocker 11);
  the few 4.10 members with triangles are the only convertible slice. Audio: the
  1,506 `.hdr`/`.dat` pairs are Miles sound banks; no Miles decoder exists in the
  toolset, so audio packaging is documented as out of scope.

### WS13 — SCGT/VRL conversion (P2, active)
- **Status**: VRL→GTR2 converter verified; full corpus run (2026-12-12):
  **13,292 written + 1 `no_vrl_geometry` = 13,293 members** (`EXIT=0`). The single
  invalid member is `Mas/VEGA.MAS/FNCE02.VRL` (3,344 B): it fails the standard table
  invariant `vertex map out of bounds` (structurally normal 24-vertex table, but the
  vertex-map block contains indices >= vertex count).
- **FNCE02.VRL classified (2026-12-12)**: its vertex-map block is monotonic but references
  indices up to 57 while the header declares 24 vertices (15/24 entries out of bounds) ->
  internally inconsistent (corrupt/truncated), not a decoder variant. Left unsupported.
- **Next steps**: runtime validation where the harness is available.

### WS15 — NASCAR Thunder 2003 / 2004 (P2, new 2026-12-12)
- Track assembly (2026-12-13): NT2003 60 layouts COMPLETE (ALL_DONE) - **406 MTS meshes
  converted, 20,655 rejects** (skinned geometry), 14,260 members written, disk-verified
  (`$HOME/tmp/opencode/nt2003_tracks/`). NT2004 has no loose scene files and its
  archives carry no `.scn/.aiw/.gdb/.cam/.cin` members (checked Atlanta: 0 extracted,
  30 skinned MTS rejects, TRK synthesized), so NT2004 tracks are structure-only.
- **Status**: first coverage measured. NT2003: 179 MAS type-3 archives all read OK;
  10,397 `.mts`, 4,486 `.tga`, 3,437 `.bmp`, 668 `.anm` members. NT2004: 136 MAS type-3
  all OK; 14,250 `.mts`, 3,966 `.dds`, 1,199 `.tga`, 674 `.anm`, 324 `.bmp`.
  MTS sample (300 each): NT2003 = 296 v4.10 + 4 unparsed, 296 geometry-decoded,
  20 with triangles, 8 GTR2 GMTs written; NT2004 = 300 v4.10, 299 geometry-decoded,
  0 with triangles, 0 written. Vehicle-side (2026-12-12): `convert_car()` on
  NT2003/Vehicles (70 `.veh`) = 760 archive members/760 textures; NT2004/Season04/Vehicles
  = 236 archive members/239 textures; both 0 failed meshes. NT2004 skins: 81 `.skn`
  files parse with the existing SKN parser (20/20 sampled: name/model/style/stamps/
  decals/layers). Physics configs (2026-12-12): all 70 NT2003 `.hdv`
  files convert to GTR2 `.hdc` with `text_convert.convert_hdv_to_hdc()` against a stock
  GTR2 template (0 failures; outputs in `$HOME/tmp/opencode/nt2003_hdc/`); NT2004 ships no
  `.hdv`.
- **Next steps**: triangle-limited conversion is the same CUBE-MTS pattern as F1/NASCAR
  SimRacing (skinned meshes need external bone data); text/config conversion and a
  vehicle-side batch remain. Done-when: per-game numeric coverage report.
  Bounded 200-member MTS samples (2026-12-12): NT2003 1 written (199 no plausible
  geometry), NT2004 0 written; NT2003/NT2004 are now `mts` family roots in
  `batch_convert.py` (regression test) so those few convertible members are included.

### WS14 — Lexus IS F Track Time (P2, active)
- **Status**: 21 `.mas`, 11 `.veh`, 5 `.scn`/`.cam`, no loose GMTs; single-car conversion
  infrastructure exists. Dry-run (2026-12-12): 21/21 MAS archives read OK; **1,712 GMT
  members** (+897 dds, 651 tga, 143 bmp, 64 psh, 39 vsh, 25 jpg, 8 gfx, 1 bik);
  200/200 sampled GMTs parse; 100/100 sampled old-layout GMTs convert to GTR2 layout
  (`gmt_layout.old_to_new`) and re-parse OK.
- **Full corpus run DONE (2026-12-12)**: `batch_convert --family oldgmt` on Lexus:
  1,712 scanned -> **1,712 written** (100%). The `oldgmt` family was added this session
  and now handles plain old-layout, ISI-encrypted (skip=4) and already-GTR2-layout
  members. Vehicle-side (2026-12-12): 11 archive members, 11 textures, 0 failed meshes.
- **Track packages (2026-12-13)**: all 3 track layouts COMPLETE (EXIT=0) - 9 archives,
  **1,603 GMTs converted**, 891 copied, **0 failed**, 2,494 members written. This needed
  `convert_mas` to accept plain old-layout members (it now tries already-GTR2 passthrough,
  then plain old->new, then the ISI skip=4 GSC path).
- **Carryover review DONE (2026-12-12)**: `carryover_to_gtr2.py` on the Lexus corpus
  carried **1,573 members validated** (already-GTR2 media + new-layout GMTs),
  counted 1,590 old-layout GMTs as needing conversion, 377 duplicates, 0 invalid,
  0 byte mismatches. Complementary to the oldgmt run (1,614 converted).
- **Robustness fix (2026-12-12)**: running the gsc family over Lexus (plain members)
  crashed the worker pool with `ValueError: unknown ISI signature`; `decode_gsc_member`
  now catches that and returns `None` (quality-gate miss). 592 sampled Lexus GMTs then
  returned `None` with 0 crashes; regression test `test_non_isi_member_returns_none_without_crashing`.
- **Next steps**: runtime validation where the UMU-Proton harness is available.

---

## 4. Blockers — detailed plans

| # | Blocker | State | Next step / reconsider condition |
|---|---|---|---|
| 1 | FootController null crash @ 0x432070 | **RESOLVED** 2026-12-11 | `_fix_hdc_tire_settings()` appends 6 GTR2-only HDC keys; verify on converted car in runtime (WS1.1) |
| 2 | Inertia tensor −inf components | Open | RF1 `.hdv` corpus checked — all finite. Trace `arr244` writer `0x62e700` chain stock vs converted; source normalization needed on converter side, not a config-key issue |
| 3 | On-track driving / cockpit confirmation | Open | **Use UMU-Proton+DXVK path** (`docs/gtr2-runtime-setup.md`); plain Wine fails. Verify telemetry vehicle name/gear on converted car (WS1.1) |
| 4 | Shared-memory telemetry all zeros | Open | `gtr2_drive_linux.py::Telem` already reads correct offsets (lap@4, name@12–76, pos@140, rpm@244); "all zeros" referred to a different memfd. Verify name field on converted car |
| 5 | Pit-spot assignment warning | Open | Classify source: grid/track selection vs car config; `_fix_car_keys` already clears `PITGROUP_UPDATE_ME` |
| 6 | 61 ambiguous unresolved texture refs | Fix applied, unverified at scale | `local_dir=src` added to `corpus_index.resolve()`; bounded single-track verification (WS1.2) |
| 7 | Inertia investigation for converted cars | Open | Same as #2 — converter-side normalization |
| 8 | GMT `f0` exact encoding | Dead end (signals only) | Requires producer/consumer trace; do not repeat statistical sweeps |
| 9 | RaceGMT column 4 | Dead end | No relation to decoded geometry; all 643 meshes convert without it |
| 10 | Replay `small_b` | Dead end | No decoder; correlated with smoothed steering only |
| 11 | CUBE MTS 4.20 / skinned geometry | **RESOLVED 2026-12-13** | Vertex buffer decoded (positions at +0, weights/bone indices, bind-matrix bone table); 200/200 sampled convert in every corpus |
| 12 | HAT leaf non-index fields / split criterion | Dead end (partly) | Lateral ±wp_width insufficient; needs terrain data or producer tessellation rule |
| 13 | Converted-car global-material rejection | Open | Instancing template fetch `0x616109` / `0x5e7f60` include-lib untested; compare stock vs converted load trace |
| 14 | GSC dominant road shader | Dead end | No safe stock rename; needs explicit stage synthesis (would repurpose 3 textures) |

---

## 5. Documented dead ends — do NOT repeat

Full list in `docs/negative-results-index.md`. Summary of guards:

- **GMT f0**: CRC/hash/counts/index-count/stream3/material-channel all rejected; only mod-256
  signal (89.7% offsets 1–4) and family association (~1.2 bits) remain. Preserving `f0` suffices.
- **RaceGMT column 4**: area/edge/y-span/UV/axis/linear-fit all rejected (max error 0.194–0.265);
  no xrefs in Race EXEs.
- **Replay `small_b`**: fixed-point, smoothed steering, yaw-rate, wheel-speed, lagged channels rejected.
- **CUBE MTS 4.20**: no finite position triples; bone data absent.
- **HAT**: not Delaunay (~27–33% empty-circumcircle); extra bytes not split thresholds; needle/long
  leaves are real, not an artifact; strict Delaunay generator cannot reproduce.
- **Runtime/UI**: VRAM gate, native d3dx9_41, zink/lavapipe, XTEST/WM_COMMAND/DirectInput/PLR edits
  — all exhausted; root causes known (VIDEOMODE=0, UMU path needed).
- **External notes**: `../tiw-agent-linux-folder/linux/` has no GTR2.exe RE content; do not re-mine.
- **GSC road shader**: all name-only substitutions rejected (incompatible stage counts).

**Rule**: only rerun a rejected experiment with materially new evidence (producer/consumer code,
new corpus, or changed environment). Add a row to the negative-results index when a hypothesis
is decisively rejected.

---

## 6. Problems to fix (documentation & hygiene — one coherent commit each)

1. ~~**`conversion_status.py` dashboard stale**: no RaceRoom entry; still says "FootController
   session-start race" (fixed); lacks RF1 vehicle batch, WS5/WS7/WS9 findings. Add entries;
   remove fixed-claim. Test: `tests/test_conversion_status.py` (quick tier) must pass.
   **DONE 2026-12-11** (task #1: dashboard refreshed; regression tests added).
2. ~~**`CHANGES.md` stale**: newest entry 2026-10; 7+ commits from 2026-12-11 undocumented.
   Append newest-first entries with `YYYY-MM-DD HH:MM:SS ±HHMM`.
   **DONE 2026-12-11** (entries added per task).
3. ~~**`knowledge/SUMMARY.md` stale**: says "telemetry offsets wrong" — driver now reads correct
   offsets. Update to reflect `gtr2_drive_linux.py` capabilities.
   **DONE 2026-12-11** (telemetry offsets corrected; remaining open item: verify vehicle-name
   field on a converted car, Blocker #4).
4. **`docs/full-conversion-plan.md` stale** (2026-12-03): nearly all boxes unchecked though
   many are done (2/37 checked). Reconcile with §2 verified state; check off completed items,
   keep blockers. **OPEN**.
5. ~~**`docs/testing-protocol.md` / `AGENTS.md` budget drift**~~: reconciled 2026-12-13 - exact
   counts (quick 250 / normal 450 / full 1,041) are consistent across the mission doc, the
   testing protocol and AGENTS.md; the ≤60 s guideline is marked stale with measured ranges.
6. ~~**Runtime path note**: add explicit "use UMU-Proton+DXVK, not plain Wine" to AGENTS.md and
   `docs/current-mission.md` WS1 (plain Wine 11.21 crashes with DXVK Vulkan errors).
   **DONE 2026-12-11**.
7. ~~**Process hygiene**~~: the winedbg/conhost storm (2026-12-12) was killed and the policy
   is documented in `docs/resource-limits.md` (process caps, nice/ionice, jobs caps);
   always `kill -9` the whole tree and verify by cwd/env, not only command name.
   **ADDRESSED 2026-12-12**.
8. **Disk hygiene**: `/home` 85% full (272 GB free); `$HOME/tmp/opencode` ~25.7 GB plus
   56 G staged in `cleanup-*.deleteme`. Follow `docs/tmpdir-policy.md`; never delete staged
   `.deleteme` dirs without user confirmation. **OPEN**.
9. ~~**batch_convert residual name collision (2026-12-13)**~~: 3 of 177,599 outputs were
   lost because de-duplication counted per base name. **FIXED 2026-12-13**: unique final
   names by construction + a `lost_to_collisions` invariant, with a regression test.
---

## 7. Improvements & new ideas (backlog)

1. ~~**Volvo reuse of RaceRoom converter**~~ — **DONE** (task #5; the converter was already
   source-agnostic; VolvoTheGame 2,026/2,026 converted in the full race-room run).
2. ~~**Generalize `convert_car()`**~~ — **DONE** (task #6): `vehicle_to_gtr2.py` facade
   re-exports the family-agnostic implementation used by Race07/RF1/BMW/Volvo/GSC.
3. ~~**`carryover_to_gtr2.py`**~~ — **DONE 2026-12-12**: byte-preserving carryover tool with
   `mas_tool.read_archive` validation and `--reference` classification.
4. **Telemetry blocker may already be solved** — `gtr2_drive_linux.py` reads the correct shared
   map; verify vehicle-name field on converted cars. P0 (mission gate).
5. **Producer/consumer tracing for hard blockers** — the only productive path for `f0`,
   column 4, `small_b`. Use `topics/prior-art-decomp-recomp.md` techniques (vtable patching,
   oracle differential testing, MSVC6 idioms). Time-box ≤8 attempts each.
6. ~~**Parallel driver pattern elsewhere**~~ — `batch_convert.py`, `raceroom_to_gtr2.py` and
   `validate_materials.py` all have `--jobs` (bounded pools, verified equivalence; 2026-12-13).
   Remaining: other validators if they get slow. P2.
7. **HAT lateral coverage** — negatively narrowed (±wp_width insufficient); could use stock-HAT
   height transfer for same-layout tracks rather than AIW terrain synthesis. P2, only with new data.
8. ~~**Per-run deltas in cumulative report**~~ — **DONE 2026-12-12**: `_run_deltas()` now also
   runs in `rf1_whole_game.py` (shared with `gtl_whole_game.py` via import); both reports
   include a `run_delta` summary and per-item `run_deltas`; regression test in
   `tests/test_rf1_whole_game.py`.
9. ~~**Metamorphic HAT regressions**~~ — **DONE**: `tests/test_hat_metamorphic.py` covers
   xz translation, uniform scaling (topology preserved) and uniform height shift with
   auto-fit; seeded rotating samples remain a nice-to-have.

---

## 8. Operating rules

- **Quick tier first, always** for any scoped change; escalate to normal for shared/risky code;
  full only on explicit user prompt, never from hooks/commits/pre-push/generic requests.
- **Always finish the selected tier** before running any refresh/generation/conversion script —
  tests are the evidence those scripts will behave. Never run them concurrently.
- **Report mode, duration, tests run/skipped, failures**; distinguish passing from untested.
- **One coherent change at a time**; auto-commit per AGENTS.md with concise messages.
- **Never `git push` without a fresh explicit prompt** + `python3 pre_push_check.py` passes.
  A push approval is consumed by any later change or failed check.
- **All `../` game installs are read-only**; never copy game data, binaries, or third-party code
  into the repo; never symlink/copy game data to bridge layouts.
- **Scratch**: TMPDIR (`$HOME/tmp`, prefer `$HOME/tmp/opencode`); stage unneeded files into
  `$TMPDIR/*.deleteme` after 24h grace; user reviews/deletes. Keep long-term artifacts in named
  `../` folders.
- **Evidence**: screenshots + logs under `~/tmp/opencode/gtr2_<track>_evidence/`; numbers into this doc.
- **Bounded experiments**: ≤8 attempts per hypothesis, one variable at a time, measurable success
  criteria, prefer reusable fixes, dead ends stay dead.
- **Knowledge maintenance**: consult `knowledge/INDEX.md` at task start, read topic docs then
  originals; record new findings, stale claims, exact retrieval context; update `SUMMARY.md`,
  `SOURCES.md`, `CHANGELOG.md`, and topic docs after every verified change.

---

## 9. Acceleration prompt sequence (Step 1→5)

1. **Differential analysis (offline, high priority)** — compare working vs problematic converted
   item per simulator; record ranked difference table.
2. **Isolation experiments** — one variable at a time (≤8 entry attempts); log whether car/track
   drives ≥5 m from spawn; immediately encode exclusion in converter, add regression test,
   update docs/knowledge, re-verify on fresh conversion.
3. **Fix blockers systematically** — per-simulator: HDC keys, inertia, telemetry, pit-spot,
   ambiguous refs, GMT decoding. One variable at a time, time-boxed.
4. **Measure and document** — exact numbers (successes/attempts), evidence dirs, failure taxonomy;
   update conversion matrix and dashboard.
5. **Pivot** — if progress stalls, preserve findings, record reproducible experiment and exact
   blocker, pivot to another productive workstream. A local blocker is not a project-wide blocker.

**Workstream complete when**: infrastructure verified and reusable, OR all genuine limitations
justified with evidence, OR deferred with a clear roadmap.

---

## 10. Ordered task execution queue

The following is the concrete queue for future sessions. Work top-down; do not skip to later
items while earlier P0 items are actionable. Each item links to its §3/§6/§7 detail.

| # | Task | Priority | Budget | Done-when | Status |
|---|---|---|---|---|---|
| 1 | Refresh `conversion_status.py`, `CHANGES.md`, `knowledge/SUMMARY.md`, `full-conversion-plan.md`, runtime-path note (§6) | P0 | one session | Dashboard matches verified state; changelog current | DONE (2026-12-11) |
| 2 | Verify FootController fix on converted car via UMU-Proton harness (WS1.1) | P0 | ≤4 attempts | Telemetry name/gear/movement nonzero | OPEN (blocked by Blocker #3) |
| 3 | Bounded Blocker-6 check on Brno (WS1.2) | P1 | ≤10 min | Unresolved-ref delta measured | DONE (bounded 2026-12-11; full-corpus 107 distinct/150 instances 2026-12-13) |
| 4 | BMW M3 discovery + `.bmw` carryover driver (WS8) | P1 | one session | 2/2 locations converted, 0 invalid | DONE (2026-12-11) |
| 5 | Volvo reuse of RaceRoom converter (§7.1) | P1 | one session | 20/20 Volvo GMTs convert | DONE (2026-12-11) |
| 6 | Generalize `convert_car()` / `carryover_to_gtr2.py` (§7.2–7.3) | P1 | one session | Shared module used by ≥2 families | DONE (`vehicle_to_gtr2.py` facade + `carryover_to_gtr2.py`) |
| 7 | Full corpus coverage: Automobilista/GSC (WS5) | P1 | background, hours | Report with scanned/written/reasons | DONE (182,709->177,599; complete artifact set verified 177,599 unique files) |
| 8 | Full corpus coverage: RaceRoom (WS6.1) | P1 | background, hours | Manifest 0 errors or classified | DONE (2026-12-12: 16,629/16,629, 0 errors) |
| 9 | Whole RF1 vehicle batch manifest + physics fidelity table (WS2) | P1 | ≤30 min | Manifest + documented key map | DONE |
| 10 | Inertia −inf trace `arr244` writer (blocker #2) | P0 | ≤8 attempts | Root cause + converter fix or exact blocker | BLOCKED (needs stable runtime) |
| 11 | Pit-spot warning classification (blocker #5) | P2 | ≤4 attempts | Evidence-backed source identified | PARTIAL (static: runtime lookup miss at driver.cpp; discriminator blocked) |
| 12 | F1 2000/01/02 full MAS corpus coverage (WS11) | P2 | background | Numeric report | DONE (MAS 261/261; MTS F12002 355, F1C 470; VRL 25,392; vehicles all) |
| 13 | Top Race 2009 decoder integration (WS7) | P2 | one session | Batch report | DONE (full run 18,190/18,311 recorded) |
| 14 | Superleague/TC2000/Lexus full coverage (WS9/10/14) | P2 | background | Per-sim reports | DONE (Lexus 1,712/1,712; Superleague 3,734/3,773; TC 2000 18,574/18,888) |
| 15 | Hard blockers (f0, column 4, small_b, MTS 4.20, HAT) — consumer tracing only (§5) | P3 | ≤8 attempts each | Decoder or documented blocker | DEAD END (do not repeat) |

---

## 11. Definition of mission completion

The project is substantially complete only when:
- every identified applicable simulator (35 in `AGENTS.md`) has been systematically addressed;
- conversion coverage has been measured against its available corpus; and
- all remaining limitations are explicitly justified with evidence (tests, logs, negative results).

No single simulator needs to reach perfection before progressing on others.

---

## 12. Next steps plan (detailed execution plan) — updated 2026-12-13

Status key: **DONE**, **PARTIAL**, **OPEN**, **BLOCKED** (needs runtime or user input),
**DEAD END**. This is the execution plan; §3 holds workstream status, §4 blockers, §7 the
idea backlog. Work top-down.

### 12.0 Where we are (2026-12-13)

Offline conversion is broadly measured and committed. Track packages now exist for every
title in the corpus (GSC family complete: Top Race 24/24, TC 2000 24/24, GSC 13/13,
Superleague 6/6, Lexus 3/3, Copa 6/6, SCE 70/70; Automobilista 122 layouts with shared
content; RaceRoom-family 8 layouts incl. full Hockenheim). The collision-safe GSC
artifact-set re-run COMPLETED after the de-duplication fix: 182,709 scanned -> 177,599
written and **177,599 unique files on disk** (EXIT=0). The full Race07 sweep confirmed the Blocker-6
number at **107 distinct unresolved names / 150 instances** (67/67 tracks, 0 invalid,
0 errors). The old survey's low decodable ratio was withdrawn (stale cache; the batch
runs at 97.2% are the verified truth). Track packaging is now a working converter
capability: `track_to_gtr2.py` builds GTR2-style track directories for the GSC family
(real-SCN or synthesized TRK), with a complete Ibarra package and TC 2000 Viedma
verified. The runtime critical path is a fully documented blocker: the wineserver
returns `create_device_manager() = ACCESS_DENIED` via `check_object_access`, win32u
never loads `winex11`, the GDI shared handle table stays null, and 64-bit gdi32 faults at
`null+0x36E`; GE-Proton fails in its loader and host Wine was built without Vulkan.
The repo is pushed.

### 12.1 Correctness & data integrity (P0, offline, do first)

1. ~~**Fix the batch_convert de-duplicator**~~ [DONE 2026-12-13]
   - Now tracks the set of ALL used final names and bumps the suffix until unused
     (`X.gmt`, `X_2.gmt`, `X_3.gmt`, ...).
   - Regression test: a natural `SAME_2.GMT` member plus two `SAME.GMT` members from
     same-stem archives keep all three outputs distinct
     (`ARCH_SAME`, `ARCH_SAME_2`, `ARCH_SAME_3`).
2. ~~**Add a written-vs-disk invariant**~~ [DONE 2026-12-13]
   - The write loop de-duplicates destinations and reports `lost_to_collisions` (only
     when non-zero); the collision test asserts it is absent.
3. **Record the gsc_full2 manifest** [DONE in this revision, WS5]
4. ~~**Re-run the GSC artifact set only if 12.1.1 changes the outcome**~~ [DONE 2026-12-13]
   - Re-run with the fix: 177,599 written == 177,599 unique files on disk.

### 12.2 Runtime acceptance (P0, BLOCKED - needs a dedicated session)

Established chain (all committed in WS1 and `docs/negative-results-index.md`):
`create_device_manager() = ACCESS_DENIED` -> no `winex11` -> `[PEB+0xF8]=0` ->
gdi32 `GetStockObject` faults at `null+0x36E`. Ruled out: prefix corruption, X access,
userns mismatch, `/dev/shm`, seccomp, uid mismatch, syscall-level EPERM.

1. **Inspect the wineserver-side denial** [OPEN; in-container routes exhausted]
   - `nsenter` into the container is denied (`/proc/<pid>/ns/user` permission denied);
     ptrace of the wineserver/services is denied; the wineserver cannot run under gdb
     outside the container (needs the runtime's glibc). `UMU_CONTAINER_NSENTER` only
     re-enters an existing container, so it is not a bypass.
   - Next idea: a manual pressure-vessel invocation that starts the debugger inside, or a
     runtime that exposes its namespaces.
2. **Alternative runtime pairing** [BLOCKED on user input]
   - GE-Proton needs a newer runtime than the available steamrt4; downloading one is a
     user decision. A native Windows host is likewise user-provided.
3. **After a page-fault-free menu** [BLOCKED on 12.2.1/12.2.2]
   - Session entry + telemetry (task #2), pit-spot breakpoint at `0x42a218` (task #11),
     inertia `arr244` trace (task #10).
4. **Do not repeat** the rejected hypotheses listed in `docs/negative-results-index.md` §6.

### 12.3 Conversion completion (P1, offline)

1. ~~**Pack the RaceRoom vehicle-side outputs into MAS**~~ [DROPPED 2026-12-13] -
   `convert_car` already emits the GTR2 layout (one `.gtr` archive plus loose configs).
2. ~~**`oldgmt` fast path`**~~ [DROPPED 2026-12-13] - skipping already-new members would
   leave incomplete output trees; copying them is correct.
3. **Binary `.hdv` variant** (`gMb1.002f`) [DONE 2026-12-12, bounded] - payload IoC
   0.0041 (random-like), no single-byte XOR key reveals HDV plaintext, no zlib stream ->
   compressed/encrypted with a non-trivial scheme; unsupported and documented.
4. ~~**`carryover_to_gtr2 --reference` JSON output**~~ [DONE 2026-12-13] - the report now
   includes `reference_table` ({name: {result, source_size, reference_size}}) for every
   same-name member; the test asserts its shape.
5. **Material-prefix decisions** [PARTIAL] - the stock index shows only PITDIRTY1/2 and
   TARMAC are real GTR2 names (exempted). BLACKDIRT and the `RGED_*`/`RDCP_*` grass names
   are not in stock GTR2: decide accept-vs-opt-in-rename (do NOT repeat name-only shader
   substitution - dead end).
6. **Remaining asset packaging** [PARTIAL] - F1 textures -> BMP demonstrated
   (10,773 files, 1,355 BMPs from 40 archives); NASCAR `.hdr/.dat` are Miles banks with no
   decoder available (documented out of scope); Race07 `.aud` configs are carried by
   `convert_car` (137 in Teams, no `.wav` there).
7. ~~**`gsc_survey --mode full`**~~ [DONE 2026-12-13, result WITHDRAWN] - 223,668 members
   classified in 15,873 s, but its low decodable ratio is stale-cache noise (sample
   re-check: 100/100 now decode) and the cache was cleared. A fresh survey (~4.4 h) is
   optional; the batch runs are the verified decodability measure (177,599/182,709).
8. ~~**Race07 Blocker-6 full-corpus count**~~ [DONE 2026-12-13] - 67/67 tracks
   (9,549 s): 107 distinct / 150 instances, matching the earlier report.
9. **Full track-package runs per GSC-family title** [IN FLIGHT 2026-12-13] - Top Race
   2009: 24 layouts converting into `$HOME/tmp/opencode/tr2009_tracks/`. Then
   Superleague, TC 2000, Lexus, Copa, SCE (Automobilista full runs done for Ibarra).
10. ~~**Review the 114 Ibarra quality-gate rejects**~~ [DONE 2026-12-13] - all 114 are
   `no_submeshes`: after skip=4 decryption the GMT carries no usable submesh geometry
   (the same dominant class as the GSC `no_gsc_geometry` sample). Not decodable with
   current knowledge; classified, not guessed.
11. ~~**GTL GDB `Practice*`/pit keys**~~ [DONE 2026-12-13] - measured on Hockenheim:
   GTL source 138 keys vs GTR2 template 94; `adapt_gdb_from_template` applies the 15
   session keys (`Practice*`, `Qualify*`, `Warmup*`, `Race*`) when a same-track template
   exists, and the remaining 47 template keys are optional weather/pit/AI extensions
   (`aiwetgrip`, `pitgroup`, `playertirewear`, rain/fog keys) that GTL does not define.
   DECISION: keep the current same-name-template policy (no unverified value copying);
   the adapted GDB validates cleanly.

### 12.4 Tooling, docs and hygiene (P2)

1. **Trim mission doc** [OPEN] - move the long WS1 runtime evidence into
   `knowledge/topics/runtime-wine.md`; keep §12 as the plan.
2. **Disk hygiene** [BLOCKED on user] - 66.7 GB staged in `cleanup-20261207.deleteme`;
   never delete without user confirmation.
3. ~~**Push**~~ [DONE 2026-12-13] - 97 commits pushed (`21e9c8a..a6c13a7`), pre-push PASS;
   later commits are pushed on a fresh explicit prompt only.

### 12.5 Documented dead ends (do not repeat)

GMT `f0`, RaceGMT column 4, replay `small_b`, CUBE MTS 4.20 geometry, HAT lateral
criteria, GSC dominant road shader name substitution, runtime UI paths, and the
runtime hypotheses rejected on 2026-12-12 (see `docs/negative-results-index.md` §6).

### 12.6 Remaining queue status

| Queue item | Status |
|---|---|
| #1 dashboard refresh | DONE |
| #2 FootController runtime | BLOCKED (12.2) |
| #3 Blocker-6 bounded | DONE (full-corpus count 107 distinct / 150 instances confirmed 2026-12-13) |
| #4 BMW track path | DONE |
| #5 Volvo reuse | DONE |
| #6 shared vehicle module / carryover | DONE |
| #7 GSC full | DONE (182,709->177,599; complete artifact set verified: 177,599 unique files; dedup leak fixed) |
| #8 RaceRoom full | DONE |
| #9 RF1 manifest + key map | DONE |
| #10 inertia arr244 | BLOCKED (12.2) |
| #11 pit-spot | PARTIAL (static classified; runtime discriminator blocked) |
| #12 F1 corpus | DONE (MAS/VRL/MTS/vehicle); texture conversion open |
| #13 Top Race | DONE |
| #14 Superleague/TC2000/Lexus | DONE |
| #15 hard blockers | DEAD END |

---

## Commit history (this session)

The 2026-12-11/13 session is pushed through `a6c13a7` (97 commits over
`21e9c8a`), with a few follow-up commits (plan refresh, push status, normal-tier
record) on top. Highlights: `vehicle_to_gtr2.py` facade, `carryover_to_gtr2.py`,
batch_convert `--family`/`--jobs`/collision-safe atomic outputs, parallel RaceRoom,
F1 2000 VRL variant, per-run deltas, case-insensitivity fixes, and full-corpus
measurements for RaceRoom/Volvo, Top Race, Superleague, TC 2000, Lexus,
F1 2000 VRL, RaceGMT, F1C/F12002 MTS, GSC and Race07 (unresolved-ref count).
Run `git log --oneline origin/master..HEAD` for the exact list.
