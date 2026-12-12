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
- **GameStockCar**: 10/10 locations; whole-game driver verified.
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
  Task #12 (2026-12-11): 261/261 archives read OK; F12001 `.mts` = nested MAS type-2;
  F12002 MTS 12,632 geometry-decoded, 745 with triangles, 355 GTR2 GMTs written.
  F1CS2000 (2026-12-12): 118 type-5 MAS all read OK, same profile as F12000 (25,392
  `.vrl` + 5,517 `.bmp`); 100/100 sampled VRLs decode with the f1_2000 variant. Both
  F12000 and F1CS2000 are now `vrl` family roots in `batch_convert.py` (regression test).
- **NASCAR SimRacing**: MTS 4.10/4.20 readers; 1,506 `.hdr`/`.dat` MP3 pairs decoded.
- **SCGT**: 61 type-2 `.mas`; VRL→GTR2 converter verified (13,292/13,293 batch members).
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
| Normal | 450 (0 failures) | ~658 s (last measured) | Shared/risky code |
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
     Readiness check 2026-12-12: `start_gtr2.sh` cd'd into
     `gtr2_gpu_probe/sandbox`, which no longer exists; repointed to
     `gtr2_full_sandbox` (backup kept). Bounded attempt 1 of a new cycle
     (2026-12-12): the exact UMU env (no `+skipoptions`) reproduced
     **3,609 page-fault lines at null+0x36E**; trace reaches
     `VidMan::Enter()` (menu) with no `PlayerFile::Restart`. Same signature as
     2026-12-11 -> not a launcher-path artifact. Evidence:
     `$HOME/tmp/opencode/gtr2_blocker3_attempt_20261212/RESULTS.md`.
     Next discriminator: debugger backtrace of the faulting thread to identify
     the object accessed at +0x36E.
  2. **Bounded Blocker-6 measurement** — **DONE 2026-12-11 (task #3)**: reconverted
     Brno and Brno_2007 with the `local_dir` fix; unresolved refs dropped 1→0 and
     3→0 (total 4→0), 0 failed meshes, ~5 min. This is a single-track verification,
     NOT a full-corpus re-measurement — the 176/211 corpus baseline remains untouched.
     Follow-up bounded re-measurement (2026-12-12) on the tracks with the most
     unresolved refs (Karlskoga, Karlskoga_10, Imola_2007): 3/3 converted, 0 invalid,
     0 errors, but **71 unresolved instances across 45 distinct names** remain
     (old report: 69 instances for the same three) -> the `local_dir` fix helps some
     tracks (Brno) but not these; a full-corpus run is still needed for the true count.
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
  Incremental `gsc_survey.py` run (2026-12-12, quick mode): 200 new members classified
  in 45.1 s; cache now 29,233 members (354 archives), including 200 Top Race members
  (`sig=Top Race Simulador 2009`).
- **Next steps**:
  1. **Full corpus coverage measurement**: `batch_convert.py --jobs 4 --limit 0` (4 original
     roots) writing to `$HOME/tmp/opencode/gsc_full/`. Done-when: report with
     scanned/written/skip reasons. Budget: multi-hour; schedule in a dedicated long-running
     session, not a bounded turn (converter writes its report only at completion).
     First attempt (2026-12-12, ~78 min) ABORTED with `unknown ISI signature
     0x3fb527af3ffd5c10` (EXIT=2, 0 outputs) because it ran pre-fix code;
     `decode_gsc_member` now returns `None` for unknown signatures (commit 9767995) and
     the run was relaunched 2026-12-12 with the fixed code.
     **Relaunched run COMPLETE (2026-12-12): 182,709 scanned -> 177,599 written, EXIT=0.**
     Skips: 4,826 `no_gsc_geometry` plus small material-prefix classes (GRDIRTB 98,
     ASPHALTROOF 52, F_DIRT_MISC 44, F_DIRT_TYRE 40, ...). The run started before the
     collision-safe naming fix, so 177,599 conversions landed in 115,527 unique files
     (9.3 GB); the fix is committed and a re-run with it was launched to materialize
     the complete output set. Report: `$HOME/tmp/opencode/gsc_full/report.txt`
     (first-run copy: `report_run1_prefix_collisions.txt`). Stratified validation of
     the first-run outputs (every 100th file): 1,156/1,156 re-parse, 2,100 meshes /
     2,121 materials, 0 material-validation problems.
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
  3. Vehicle/texture conversion where feasible. Vehicle-side (2026-12-12): `convert_car()` on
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
- **Next steps**: 4.20 geometry is hard-blocked (needs external bone data, §4 blocker 11);
  the few 4.10 members with triangles are the only convertible slice; MP3/audio
  packaging remains.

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
- **Status**: first coverage measured. NT2003: 179 MAS type-3 archives all read OK;
  10,397 `.mts`, 4,486 `.tga`, 3,437 `.bmp`, 668 `.anm` members. NT2004: 136 MAS type-3
  all OK; 14,250 `.mts`, 3,966 `.dds`, 1,199 `.tga`, 674 `.anm`, 324 `.bmp`.
  MTS sample (300 each): NT2003 = 296 v4.10 + 4 unparsed, 296 geometry-decoded,
  20 with triangles, 8 GTR2 GMTs written; NT2004 = 300 v4.10, 299 geometry-decoded,
  0 with triangles, 0 written. Vehicle-side (2026-12-12): `convert_car()` on
  NT2003/Vehicles (70 `.veh`) = 760 archive members/760 textures; NT2004/Season04/Vehicles
  = 236 archive members/239 textures; both 0 failed meshes. Physics configs (2026-12-12): all 70 NT2003 `.hdv`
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
| 11 | CUBE MTS 4.20 / skinned geometry | **Hard blocked** | Needs external bone/weight data absent from corpus |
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
5. **`docs/testing-protocol.md` / `AGENTS.md` budget drift**: quick ≤60 s guideline called stale
   in the protocol; reconcile text and measured values. **PARTIAL** (testing-protocol notes
   the ≤60 s guideline stale; measured values re-baselined).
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
6. **Parallel driver pattern elsewhere** — give `batch_convert.py` and corpus validators the
   parent-owned/fork-inherited `ProcessPoolExecutor` design from `race07_whole_game.py`
   (4-job cap, atomic writes). P2.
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
| 3 | Bounded Blocker-6 check on Brno (WS1.2) | P1 | ≤10 min | Unresolved-ref delta measured | DONE (2026-12-11) |
| 4 | BMW M3 discovery + `.bmw` carryover driver (WS8) | P1 | one session | 2/2 locations converted, 0 invalid | DONE (2026-12-11) |
| 5 | Volvo reuse of RaceRoom converter (§7.1) | P1 | one session | 20/20 Volvo GMTs convert | DONE (2026-12-11) |
| 6 | Generalize `convert_car()` / `carryover_to_gtr2.py` (§7.2–7.3) | P1 | one session | Shared module used by ≥2 families | DONE (`vehicle_to_gtr2.py` facade + `carryover_to_gtr2.py`) |
| 7 | Full corpus coverage: Automobilista/GSC (WS5) | P1 | background, hours | Report with scanned/written/reasons | PARTIAL (report 182,709->177,599 recorded; complete artifact set optional) |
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

## 12. Next steps plan (detailed execution plan) — updated 2026-12-12

Status key: **DONE**, **PARTIAL**, **OPEN**, **BLOCKED** (needs runtime or user input),
**DEAD END**. This is the execution plan; §3 holds workstream status, §4 blockers, §7 the
idea backlog. Work top-down.

### 12.0 Where we are

Offline conversion is broadly measured: RaceRoom/Volvo 16,629/16,629 (0 errors), Top
Race 18,190/18,311, Superleague 3,734/3,773, TC 2000 18,574/18,888, Lexus 1,712/1,712,
F1 2000 VRL 25,392/25,392, SCGT 13,292/13,293, F1 2002 MTS 355/12,640, F1 MAS 261/261,
NASCAR SimRacing MTS 26,541 members. The GSC main run completed 182,709 -> 177,599
written (EXIT=0) but on pre-collision-fix code (115,527 unique files); its re-run was
stopped. The critical path is now **runtime acceptance**: every Wine process in the
runtime prefix faults at `null+0x36E` (including `reg.exe`), so the fault is
prefix-wide, not GTR2-specific. The debugger storm is suppressed
(`AeDebug Debugger=/bin/true`) and capped (`ulimit -u`, environment 500/1000) per
`docs/resource-limits.md`.

### 12.1 Runtime acceptance (P0) — critical path

1. **Prefix hygiene test (offline-ish, bounded)** [DONE 2026-12-12]
   - Since `reg.exe` faults too, the prefix is suspect. Probe order: (a) current
     `umu-gtr2/prefix`, (b) `gtr2_gpu_probe/pfx`, (c) a fresh prefix created by
     `umu-run wineboot`.
   - Probe command: `umu-run reg.exe query 'HKCU\\Software\\Wine'` under
     `ulimit -u 400`, `nice 10`, `ionice -c 3`; count `page fault` lines.
   - Done-when: fault reproduced or absent per prefix; a prefix without the fault is
     preferred for all later work. Budget: 3 probes.
   - **Results (2026-12-12):** current prefix faults; `gtr2_gpu_probe/pfx`
     **144 faults**; a fresh prefix **144 faults**; host Wine 11.21
     (`$HOME/wine/bin/wine`) on a fresh prefix: **0 faults, EXIT=0**;
     GE-Proton 11-15: inconclusive (kernel32 load failure).
   - **Conclusion:** the `null+0x36E` fault is **runtime-level** (UMU-Proton 11.0-2e
     environment), not prefix corruption; host Wine is clean.
   - **Module identified and instruction decoded (2026-12-12, `WINEDEBUG=+module` +
     objdump):** the fault address `0x6FFFFDD0661E` maps inside the **64-bit
     `gdi32.dll`** (0x6ffffdce0000-0x6ffffdf97000), at RVA `0x2661E` in
     `GetStockObject`: `mov %gs:0x30,%rax` (TEB64) -> `mov 0x60(%rax),%rax` (PEB) ->
     `mov 0xf8(%rax),%rdx` (PEB->GdiSharedHandleTable) -> `cmpb $0x0,0xe(%rdx)`.
     The fault at `0x36E` means the GDI shared handle table entry is `0x360`, i.e.
     **`GdiSharedHandleTable` is null/uninitialized** in the faulting process, so every
     GDI handle lookup faults. Live PEB reads (gdb, 2026-12-12): `services.exe`
     TEB64=`0x7ffc0000`, PEB=`0x7ffd0000`, `[PEB+0xF8]=0`. Differential test with a GUI
     app (`notepad.exe`): **UMU-Proton 11.0-2e faults in gdi32** (147 faults with no X
     display; 16+ with Xvfb :79 running) while **host Wine 11.21 runs notepad for 30 s
     with 0 faults**. So GDI initialization fails specifically under the UMU-Proton
     runtime on this host. Host Wine experiment (2026-12-12): GTR2.exe launched with
     **0 page faults** but DXVK cannot create a Vulkan instance in this env, and with
     builtin wined3d + software GL it exits cleanly (EXIT=0) without a window because the
     fresh prefix is not configured for GTR2 (no Config.ini/PLR/native DLLs). A
     wined3d + llvmpipe run reaches d3d init (wined3d guesses llvmpipe) then exits
     (EXIT=0) **before writing a trace**. With the 32-bit ICD env set, DXVK still fails
     because **host Wine 11.21 was built without Vulkan support** (`err:vulkan:
     vulkan_init_once Wine was built without Vulkan support`) - so DXVK cannot run under
     host Wine at all in this env. GE-Proton 11-15 retried on a fresh prefix: still
     `could not load kernel32.dll, status c0000135` (0 faults), with only steamrt4
     available. GE's wine run directly reports `could not load ntdll.so: GLIBC_2.38 not
     found` (host glibc 2.34); the steamrt4 runtime provides glibc up to 2.41, so the
     glibc requirement is satisfiable inside the runtime and the umu-run GE failure is a
     DLL-path/pairing issue, not glibc. All three runtime pairings are now
     characterized: UMU-Proton reaches the menu but faults in gdi32; host Wine is
     fault-free but has no Vulkan and wined3d exits early; GE-Proton does not
     initialize under umu. A `+loaddll` probe produced no channel output at all, i.e.
     the failure is in the earliest loader stage (before debug channels); GE's wine
     cannot find kernel32 despite the file being present in `files/lib/wine` (both
     proton scripts set `WINEDLLPATH` identically and their `wine` binaries are the same
     size/arch). A final GDI check under UMU-Proton with Xvfb :79 available: notepad.exe
     creates only a 10x10 window and still faults 140 times -> GDI init is genuinely
     unreliable under UMU-Proton. A `+win32u,+gdi` trace adds: device creation fails with
     `c0000022` (MountMgr, winebus, nsi: access denied inside the container) and a second
     fault variant at `null+0x18` (`0x6FFFFEA4DCF6`). This needs deeper Wine debugging
     than a bounded session allows; recorded as a runtime blocker with exact evidence.
     Offline check 2026-12-12: GE's `ntdll.so` resolves fully against steamrt4's loader
     and libraries (no missing symbols), so the GE failure is in the umu launch path, not
     the runtime's glibc. An `openat` trace pinpoints it: GE's 32-bit wine loader searches
     the pressure-vessel override paths (all ENOENT), then reads the **host
     `/etc/ld.so.cache`** and loads the **host 64-bit `/lib64/libc.so.6`**, exiting 53
     (kernel32 c0000135). The runtime's 32-bit libs are never in its search path;
     injecting `LD_LIBRARY_PATH=/usr/lib/i386-linux-gnu` did not change the outcome.
     Reinterpretation note (2026-12-12): the identified faulting module was the **64-bit**
     gdi32 in 64-bit prefix-service processes (wineboot/services/winedevice), so the
     fault storm may be a service crash-loop separate from the 32-bit GTR2 process --
     this should be checked first in a dedicated session (e.g. count faults per PID).
     Per-PID attribution attempt (2026-12-12, guarded launch with the debugger
     temporarily restored): 110/112 winedbg processes were parented to `pv-adverb`
     (inside the runtime), each fault was on a **unique thread** (~135 faults in 35 s),
     and `+process` logging produced no process-creation lines -- so the faults come
     from a thread-spawn loop inside the container, not from one identifiable process.
     Debugger restored to the `/bin/true` no-op afterwards.
     PEB differential (gdb, 2026-12-12, notepad.exe): **host Wine [PEB+0xF8] =
     0xd50000 (GDI table created) vs UMU-Proton 0 (never created)**; the UMU process
     had loaded `ntdll/win32u/gdi32/user32` but **not `winex11.so`**, while host Wine
     initializes the X11 driver. `+x11drv,+module` produced no x11drv output at all (the
     driver is never attempted) and the prefix registry has no `Software\\Wine\\Drivers`
     Graphics key. A direct check of X visibility inside the container (`Z:` = host `/`)
     was confounded by the startup faults and is inconclusive. Next in a dedicated
     session: instrument win32u's driver load (why winex11 is never tried) - the GDI
     table is only created once an X11 driver initializes. Verified 2026-12-12: X *is*
     reachable inside the container (notepad's DISPLAY=:79 is set and `/tmp/.X11-unix/X79`
     is visible via the process root), yet `winex11` is never even opened (0 mentions in
     a `+module` log) -> win32u fails before driver load, consistent with the
     `c0000022` section/device-creation failures. Container hypotheses RULED OUT
     2026-12-12: a stale wineserver in a different user namespace (all Wine processes
     and the wineserver share one userns), and `/dev/shm` restrictions (16 GB tmpfs,
     writable from inside). The c0000022 cause remains unidentified. Launching GE's wine outside the container cannot locate its own
     DLLs (wine derives the DLL dir from the loader path), so a faithful test needs the
     pressure-vessel path. Both runtime options are now documented blockers: UMU-Proton
     (GDI-init fault storm) and GE-Proton (earliest-loader failure under umu). Next: a
     dedicated Wine-debugging session on the UMU-Proton GDI/win32u init (c0000022 device
     creation) or a manual pressure-vessel GE invocation.
     GE-Proton 11-15 could not initialize (kernel32 load failure) with the current
     runtime, so it was not a usable alternative. Host Wine 11.21 is clean for both the
     64-bit and the `syswow64` reg.exe (0 faults). A pure 32-bit test under UMU-Proton is
     not possible: Proton ignores `WINEARCH=win32` (the fresh prefix still has
     `syswow64`), so the **wow64 hypothesis remains untested**. Next: inspect the TEB/PEB
     of the faulting 32-bit thread (winedbg/gdb break on the exception) or try another
     Proton build/runtime pairing.
2. **GTR2 bounded launch** [OPEN; ≤4 attempts, 1 used in the current cycle]
   - Use `docs/gtr2-runtime-setup.md` recipe (guarded, no `+skipoptions`).
   - Success criterion: reaches `VidMan::Enter()` and stays alive 60 s **without**
     page-fault lines. Done-when: page-fault-free menu.
3. **Session entry + telemetry** (task #2) [BLOCKED on 12.1.2]
   - Navigate to a converted car + track; read `gtr2_drive_linux.py::Telem`
     (name@12-76, gear, pos@140).
   - Done-when: nonzero vehicle name + gear changes + ≥5 m movement.
4. **Pit-spot runtime discriminator** (task #11) [BLOCKED on 12.1.2]
   - Break at `0x42a218` / assign fn `0x4236b2`; inspect the pit-spot tree and the
     queried position when the assignment returns 0.
5. **Inertia −inf trace** (task #10, blocker #2) [BLOCKED on 12.1.2]
   - Trace the `arr244` writer chain (`0x62e700`) stock vs converted; check converted
     `.hdc` output; ≤8 attempts.

### 12.2 Offline conversion completion (P1)

1. **GSC complete output set** [OPEN, optional] — the recorded report is valid
   (182,709/177,599) but the pre-fix run left 115,527 unique files. Re-run with the
   collision-safe naming (`--jobs 4`, ~1 h) if the full artifact set is wanted.
2. **Material-prefix review** [PARTIAL] — 469 GSC-family members were skipped for
   terrain-like material names; the stock index shows only PITDIRTY1/2 and TARMAC are
   real GTR2 names (now exempt). Decide rename-vs-accept for BLACKDIRT and the
   `RGED_*`/`RDCP_*` grass names; do NOT repeat name-only shader substitution
   (documented dead end).
3. **BMW vehicle-side conversion** (WS8) [DONE 2026-12-12] — `convert_car()` on
   `Teams/BMW/BMW M3`: 16 car stubs, 35 archive members, 33 textures, 0 failed meshes;
   `carryover_to_gtr2.py` remains available for same-name assets.
4. **GTL GTL-only materials** (WS3) [OPEN] — map or document the 13 names missing from
   the stock GTR2 index.
5. **GSC vehicle-side + physics mapping** (WS4) [PARTIAL] — batch measured (206 members,
   0 failed); physics key-map detail open.
6. **NT2003/NT2004 config conversion** (WS15) [OPEN] — `.veh/.hdv/.ini` text conversion
   and `.mts` triangle-limited conversion.

### 12.3 Tooling, docs and hygiene (P2)

1. **Resource limits** [DONE 2026-12-12, `docs/resource-limits.md`] — remaining idea:
   pin down the exact Wine switch for `winedbg` (the `/bin/true` Debugger works but is a
   workaround); add a launcher self-check that `ulimit -u` was actually lowered.
2. **`conversion_status.py`** [PARTIAL] — add the newest full-run numbers (GSC main,
   Lexus 1,712, Top Race/Superleague/TC 2000) when convenient.
3. **`knowledge/SUMMARY.md`** [PARTIAL] — coverage table needs the GSC main run and the
   Lexus 1,712 result.
4. **`docs/corpus-reference.md`** [PARTIAL] — add the GSC main run result.
5. **Disk hygiene** [OPEN] — 66.7 G staged in `cleanup-20261207.deleteme` awaits user
   review; `/home` ~86% used.

### 12.4 Documented dead ends (do not repeat)

GMT `f0`, RaceGMT column 4, replay `small_b`, CUBE MTS 4.20 geometry, HAT lateral
criteria, GSC dominant road shader name substitution, runtime UI paths (zink/lavapipe/
XTEST/WM_COMMAND/VIDEOMODE). Full list: `docs/negative-results-index.md`.

### 12.5 Remaining queue status

| Queue item | Status |
|---|---|
| #1 dashboard refresh | DONE (further refresh in 12.3) |
| #2 FootController runtime | BLOCKED (12.1) |
| #3 Blocker-6 bounded | DONE |
| #4 BMW track path | DONE |
| #5 Volvo reuse | DONE |
| #6 shared vehicle module / carryover | DONE |
| #7 GSC full | PARTIAL (report recorded; complete artifacts optional) |
| #8 RaceRoom full | DONE |
| #9 RF1 manifest + key map | DONE |
| #10 inertia arr244 | BLOCKED (12.1) |
| #11 pit-spot | PARTIAL (static classified; runtime discriminator blocked) |
| #12 F1 corpus | DONE (MAS/VRL/MTS/vehicle); texture conversion open |
| #13 Top Race | DONE (full run recorded) |
| #14 Superleague/TC2000/Lexus | DONE (full runs recorded) |
| #15 hard blockers | DEAD END |

---

## Commit history (this session)

The 2026-12-11/12 session added ~57 local commits on top of `origin/master`
(`f88813d` at the last push). Highlights: `vehicle_to_gtr2.py` facade,
`carryover_to_gtr2.py`, batch_convert `--family`/collision-safe names,
parallel RaceRoom `--jobs`, F1 2000 VRL variant, per-run deltas for
rF1/GTL, and full-corpus measurements for RaceRoom/Volvo (16,629/16,629),
Top Race, Superleague, TC 2000, F1 2000 VRL, Lexus and SCGT. Run
`git log --oneline origin/master..HEAD` for the exact list.
