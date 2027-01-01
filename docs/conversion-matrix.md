# Conversion maturity matrix (per simulator, per content type)

Levels: **0** unsupported/not investigated, **1** source formats inventoried,
**2** individual assets decoded/converted, **3** complete car or track package
generated, **4** package passes offline dependency/structural/semantic validation,
**5** content loads and renders in unmodified GTR2, **6** demonstrably playable
(physics, AI, audio, sessions).

Numbers are the verified measurements recorded in `docs/current-mission.md`;
`?` means the corpus denominator has not been counted yet. Runtime levels (5–6)
require a working GTR2 runtime; standalone Wine 11.22 + DXVK restored local
runtime validation on 2026-12-16 (stock control, converted-car cell 2
visual/drive, converted-track cell 1 telemetry, then cell 3 converted
car+skybox-normalized track visual/drive; N35 resolved). Wine-runtime status
is kept separate from native-Windows validation and offline levels 0–4.

## Cross-family full-material audit (2026-12-29, offline)

| Package and path | Referenced GMTs parsed | Active textures resolved | Interpretation |
|---|---:|---:|---|
| Game Stock Car VeloparkStockCar, current GSC track converter | 1,377/1,377 | 11,837/11,837 | Full material closure, zero unproven stages; earlier 3-GMT sample was insufficient evidence. |
| rFactor Essington_Long, current `track_audit_harness.py --converter rf1` via `track_to_gtr2.build` | 586/586 plus ten stock sky meshes | 11,513/11,513 | Fresh full-closure and metadata-clean package; zero failed members and unproven shader stages. The command now selects this path. |
| rFactor Essington_Long, `rf1_whole_game` path (now explicit harness alias `rf1_legacy`) | 592/592 | 11,559/11,559 | Source-backed texture postpass repaired this path (offline; `rf1_essington_whole_texture_postpass_20261229.json`). The pre-fix baseline was 185/11,559; the old 3-GMT sample was false-clean. |
| rFactor Essington_Long, separately retained `track_to_gtr2.build` fixed6 package (2026-12-23) | 591/591 plus ten stock sky meshes | 11,553/11,553 | Existing full-closure package, different converter path and output; it reached Restart but later crashed at `0x51d61f`, so Level 6 remains unproven. |

Reports: `../gtr2-project-archive/conversion-reports/tracks/harness_gsc_velopark_full_material_20261229.json`,
`harness_rf1_essington_long_full_material_20261229.json`,
`harness_rf1_essington_long_current_full_material_20261229.json`, and
`rf1_essington_fixed6_audit_20261223.json`. These are distinct offline
products; do not merge their denominators or infer visual fidelity.

## Level 5 breadth sweep — Wave 1 (2026-12-24/25, measured)

Runtime = standalone Wine 11.22 + DXVK on NVIDIA `:82`, one instance at a time, the
`run_l5_smoke.py` harness. Pass criteria (pre-registered): `PlayerFile::Restart`, 0 minidumps,
0 CUBE errors, a non-SafetyCar vehicle loaded, drive render above 10% non-black. Level 5 is load /
render / telemetry only; it is not a lap or playability claim (Level 6 is separate).

| Simulator | Kind | Result | Minidumps | Drive nonblack % | Evidence |
|---|---|---|---|---|---|
| Volvo – The Game | car | PASS | 0 | 99.99 | `runtime-evidence/l5-breadth-20261224/w1_volvo_car/` |
| Copa Petrobras de Marcas | car | PASS | 0 | 70.5 | `runtime-evidence/l5-breadth-20261224/w1_copa_car/` |
| TC 2000 | car | PASS | 0 | 100.0 | `runtime-evidence/l5-breadth-20261224/w1_tc2000_car/` |
| Lexus IS F Track Time | car | PASS | 0 | 98.15 | `runtime-evidence/l5-breadth-20261224/w1_lexus_car/` |
| Top Race 2009 | car | FAIL | 1 | None | `runtime-evidence/l5-breadth-20261224/w1_toprace_car/` |
| Superleague Formula 2009 | car | PASS | 0 | 100.0 | `runtime-evidence/l5-breadth-20261224/w1_superleague_car/` |
| Volvo – The Game | track | PASS | 0 | 97.0 | `runtime-evidence/l5-breadth-20261224/w1_volvo_track/` |
| Copa Petrobras de Marcas | track | PASS | 0 | 94.22 | `runtime-evidence/l5-breadth-20261224/w1_copa_track/` |
| Top Race 2009 | track | **PASS** | 0 | None (zero-edit `Cabalen`, fresh 2,270,517 B HAT, 29.32% drive, rpm=1190.9) | `runtime-evidence/toprace-cabalen-zeroedit-pass-20261226/` |
| Superleague Formula 2009 | track | PASS | 0 | 96.27 | `runtime-evidence/l5-breadth-20261224/w1_superleague_track/` |
| TC 2000 | track | PASS | 0 | 94.12 | `runtime-evidence/l5-breadth-20261224/w1_tc2000_track/` |
| Lexus IS F Track Time | track | PASS | 0 | 94.48 | `runtime-evidence/l5-breadth-20261224/w1_lexus_track/` |

The fresh **same-title Lexus LISF #1 + Orchard Lake Oval pair** separately
passed Wine Level 5 on 2026-12-30: selected CAS/track and PLR, Restart,
fresh 1,064,813-byte HAT, 97.41% nonblack drive view, `LISF #1` idle
telemetry, zero new client minidumps or blocking CUBE errors. Its track
had 269/269 referenced GMTs and 5,980/5,980 active texture slots resolved
under strict mounted offline audit. This is one converted pair at idle, not
movement, a lap, all Lexus content, visual fidelity, or native-Windows
acceptance. Evidence: `runtime-evidence/
lexus-orchard-pair-20261230.eijMDra4/` in the sibling archive.

Measured Level 5 status by simulator: Volvo (car+track PASS), Copa (car+track PASS),
TC 2000 (car+track PASS), Lexus (car+track and same-title pair PASS), Superleague (car+track PASS),
Top Race 2009 (representative car FAIL minidump; clean Cabalen track PASS).
Level 5 is not claimed for any title without a PASS row above.

## Level 5 breadth sweep — Wave 2 (2026-12-25, mixed results)

Same harness/pass criteria as Wave 1. Control (stock GTR1 Ferrari 360 on
Anderstorp, same harness/PLR path) PASSes, so these are package-specific
failures, not harness failures. Full attempt-by-attempt evidence:
`memory/planner-blocker-20261225.md`, `memory/toprace-f12000-l5-findings.md`.

| Simulator | Kind | Result | Failure stage / signature |
|---|---|---|---|
| Top Race 2009 | track | **PASS** | **Zero-edit Level 5 PASS on NVIDIA `:82`** (2026-12-26): moving stale Dec 25 `GameData/Locations/Cabalen2` (1,200 B, 0-instance `Cabalen.trk`) out of `Locations/` eliminated the `searchgrid.c 327: numInstances=0` / 123 B HAT / `0x45c793` collision. Fresh `Cabalen.hat` = **2,270,517 B**, `restart=True`, `dmps=0`, `cube_err=0`, `monitor=91.52%` (33,604 colors), `drive=29.32%` (9,698 colors, sky+clouds+PIT OUT), `tel=Ferrari Teams - 360 Modena rpm=1190.9`, `pos=[-474.11,-0.51,-27.51]`. Earlier `skyboxi`/two-phase hypothesis retracted. Evidence: `runtime-evidence/toprace-cabalen-zeroedit-pass-20261226/`. |
| Top Race 2009 | car | FAIL | Minidump at non-module address before `PlayerFile::Restart`. |
| F1 2000 | car+track | FAIL | `Error loading global material WC_DRIVER_ARMS` (car scene `tmpvehicle.scn`), minidump `0x6259f0`. The `0x40000` local-bit fix was empirically invalidated (setting it yields "Material global/local mismatch." even on stock RMBL8/Anderstorp) and reverted. |
| NT2003 | track | FAIL | `PlayerFile::Restart` reached, then minidump `0x51d61f` (monitor-slot null). GarPos-origin, spawn HAT-floor coverage, stock AIW, session keys, Max Vehicles, pit-floor HAT, skybox instance, and the `body`-node gate `0x947e48` all rejected as causes; root cause unresolved (ptrace DR watchpoints never fired under Wine). |
| NT2003 | car | **PASS** | Zero-manual-edit Level 5 PASS on NVIDIA `:82` with current `HEAD` (`ffad0cbe`): `27` cars, `237` meshes, `623` mats, `0` stale `DRIVER_ARMS_*.DDS`, `0` empty stages, `624/624` `0x20004011`, `RAINGLOW.TGA`+`RMBLA.TGA` auto-resolved, `audit problems=0`. `PlayerFile::Restart`, **0 minidumps, 0 CUBE errors**, `3ANDERSTORP.hat` 1,896,710 B, monitor 99.02% / drive **100.0%** nonblack (`14,633` colors), telemetry `#2 Richard Childress Racing` rpm 1670.0. **Third MTS-era car Level 5 PASS**. Evidence: `runtime-evidence/nt2003-car-pass-20261226/`. |
| NT2004 | track | FAIL | With converted series tyres installed (converter `convert_series_tyres`, 7 tyres from the RAR overlay; fixes the `Speedway_G3` TireBrandOverride gap): `PlayerFile::Restart` reached, then `0x51d61f`. Same rejected-variable list as NT2003. |
| NT2004 | car | **PASS** | Full 45/45 texture closure (`_resolve_package_gmt_textures` `105ca85a` + `exts_u` fix: `RAINGLOW.TGA` ← `RAINGLOW00.TGA`, `INTERIOR GREY.BMP` ← `INTERIOR GREY.DDS`, `CHEVY/DODGE/FORD/PONTIAC.TGA` ← `*.DDS`, `RMBLA.TGA`): `PlayerFile::Restart`, **0 minidumps, 0 CUBE errors**, `3ANDERSTORP.hat` 1,896,710 B, monitor 99.02% / drive **100.0%** nonblack (`40,847` colors), telemetry `#99 ???` rpm 1708.4. **Second MTS-era car Level 5 PASS**. Evidence: `runtime-evidence/nt2004-car-pass-20261226/`. |
| NASCAR SimRacing (`IRP/Kroger_200`) | track | **PASS** | Zero-manual-edit Level 5 PASS on NVIDIA `:82` after `text_convert.scn_to_trk` comments out stale `IncludeFile=` lines (`7b46bdbe`): `PlayerFile::Restart`, 0 minidumps, 0 CUBE errors, fresh 62,862 B `Kroger_200.hat`, monitor 91.51% / drive 29.32% nonblack, telemetry `Ferrari Teams - 360 Modena` rpm 2240.5. Evidence: `runtime-evidence/nsr-kroger200-track-20261226/`. |
| NASCAR SimRacing (2004 CTS, car 105) | car | **PASS** | Zero-manual-edit Level 5 PASS on NVIDIA `:82` after `_resolve_package_gmt_textures` (`6d40ecf5`: ancestor `wcdriverhelm.bmp`/`wc_driver_arm.bmp`/`wccardriver.bmp` + package-scoped `RMBLA.TGA`): `PlayerFile::Restart`, 0 minidumps, 0 CUBE errors, `3ANDERSTORP.hat` 1,896,710 B, monitor 99.02% / drive **100.0%** nonblack (`43,249` colors), telemetry `#105` rpm 1658.8. Pair compatibility with `Kroger_200`: **FAIL** post-restart `0x51d61f` (`cube_err=0`, `4/4` wheel HAT hits on both cars at Team 0/1 `GarPos`; `runtime-evidence/nsr-pair-cts105-kroger200-20261226/`). Evidence: `runtime-evidence/nsr-cts105-car-pass-20261226/`. |
| F1 2001 | track | FAIL | Raw F1 2001 `.bmp` decode fix (`506a010d`, 266 BMPs) eliminated BOTH `BKA` and `BKAA`: `Austria` now reaches `PlayerFile::Restart=True`, **0 CUBE/material errors**, fresh `Austria.hat` (280,541 B), then hits the separate `0x51d61f` monitor-slot crash with both NGT Ferrari 360 and GT Ferrari 550. Evidence: `runtime-evidence/f12001-austria-track-pass-20261226/`. |
| F1 2001 (Arrows Bo14) | car | **PASS (diagnostic; one-off package)** | Archived one-off Level 5 run reached restart, rendered monitor/drive, reported zero CUBE errors/minidumps, and #14 telemetry (`runtime-evidence/f12001-arrows-l5-pass-20261226/`). This is separate from the latest normal-converter Level 4 family batch: `f1_sp_target_bodies_20261230/f12001.json` verifies 14 roots/29 cars, 5,567 meshes, 7,476 members, 0 errors/invalid/audit problems/failed meshes/unresolved refs, and 14/14 source comparisons. The retained Arrows + School_Arrows slice verifies `Normal=ARROWS`, engine and `gear_ratios.ini` closure, and 0 package problems (`f12001_arrows_post_hdc_fix_20261227.json`). Exact runtime package files/hashes were not retained, so the one-off pass is not provenance-matched to this converter output. Its observed deltas remain open: passing package used `ARMS→F1_ARMS`, appended `fuel_tank`/`driver_head` body entries, and stock `Michelin_GT.tyr`; normal output now adds the stock-standard SP bodies but retains `Instance=ARMS` and `generic.tyr`. Do not promote the remaining edits without source/template semantics. The new family batch carries 14 AUD warnings, kept separate from package errors. |

Wave 2 now has **0 unrun Level 5 halves** (3 MTS cars PASS on `Anderstorp`: NSR `#105`, NT2004 `#99`, NT2003 `#2`; NSR track `IRP/Kroger_200` PASS). **Pair-compatibility matrix (`Kroger_200`):** `Ferrari 360 + Kroger_200` PASS; `NSR #105 + Kroger_200` FAIL `0x51d61f`; `NT2003 #2 + Kroger_200` FAIL `0x51d61f` (`runtime-evidence/pair-nt2003-kroger200-20261226/`); `NT2004 #99 + Kroger_200` FAIL `0x51d61f` (`runtime-evidence/pair-nt2004-kroger200-20261226/`) — all three with `restart=True`, `cube_err=0`, fresh 62,862 B `Kroger_200.hat`, proving a `Kroger_200 × MTS car` interaction. No converter change is claimed for the
global-material class beyond the Top Race X-marker strip above.

| Simulator | Tracks | Cars | Evidence notes |
|---|---|---|---|
| GTR2 (target) | reference | reference | Stock content is the conversion target. |
| GTR (2004) GTR1Vanilla | 3 partial - full corpus **36,128/36,128 archive GMTs decoded** including 3 `GMOTOR_GMT_1.00` meshes (geometry/UV verified); 2026-12-29 sweep converted 33,130/33,130 source location GMTs across 14 roots, 18 GDB/TRK pairs and 11 AIWs with zero conversion or structural audit problems. Full package-wide audit parsed **31,403/31,403 referenced GMTs** and resolved **140,619/147,075 active image refs**; 6,456 slots and 13 metadata reviews remain. The selected-TRK strict audit found **zero unmounted-only slots** on 211,767/220,926 resolved refs in its byte-verified safe per-TRK subset but withheld 1,442 divergent duplicate-GMT occurrences pending loader precedence; its five Spa layouts make that subset denominator non-comparable to the package union. All 14 packages have zero shader sequence mismatches after preserving stock `MATH` sentinels. Emitted mounts observed for nine earlier roots, five unobserved after scratch deletion; current strict sweep resolved all selected archive mounts. Evidence: `gtr1_mounted_dds_sweep_20261229/aggregate.json`, `gtr1_strict_identical_gmt_20261230/aggregate.json`; older metadata baseline `gtr1_track_harness_aggregate_20261227.json` | 3 partial - fresh 19/19 model roots: 232 cars, 4,546 meshes, 15,498 converter archive members, 960 textures, 0 errors/invalid/failed meshes; 19/19 structural validators and 19/19 semantic audits pass, with zero selected unresolved meshes. The converter separately counts 36 raw tokenized CAS refs; the semantic audit retains 18 unselected `Lister_2DW.cas` mesh advisories and one material advisory. Fresh full selected-CAS material census parses 2,797/2,797 GMT occurrences and resolves 34,031/34,068 active image refs across all 232 cars; 10/19 roots are strict complete, with 37 missing image slots and six ambiguous GMT occurrences in the others. The 18 unselected Lister CAS advisories remain separate. No source-physics comparison or GTR1 runtime/fidelity acceptance was performed (`gtr1-selected-material.Z7tk19/audit-summary.json`; structural baseline `gtr1_full_batch_20261229_unselected_cas_audit.json`). | Reused source TRKs reference GTR2 shared names (`teammaps2.gtr`, layout `Skies_*`). |
| GT Legends GTLSteam | 4 - 11/11 locations whole-game, 0 invalid; fresh full audits cover 25 layouts, 6,879/6,879 referenced GMTs parsed and 60,368/60,540 broad active texture slots resolved by default; explicit stock TeamMaps2 truck alias resolves 60,530/60,540 with ten residual slots. All 15 stock truck DDS differ from source bytes; 297 selected GMT-name collisions across layouts withhold strict completeness | 4 - full 29/29 model roots: 96 cars, 3,607 meshes, 13,903 archive members, 201 textures, 0 invalid/failed/unresolved; source physics preserved; mid-name style tokens `<N>` resolved (`gtl_full_batch_20261215.json`). Full selected car audit: 2,474/2,474 referenced GMT occurrences, 30,803/32,049 image references resolved, 4,078 separate unsupported slots and 56 ambiguous GMT occurrences; the later Corvette seven-CAS audit uses a different denominator (`gtl-car-selected.4xTvCS/post-decoder-summary.json`). | GTL track historically loaded and lapped in client (Level 5 evidence, 2026-12-06); current 11-root material sweep is offline only. Vehicle batch fixed old-layout GMT and gMb encrypted config decoding. |
| Race 07 Race07Complete | 4 - 67/67 tracks converted, 0 validation failures; 107 distinct/150 instance unresolved refs (full corpus) | 4 - full post-packaging batch clean: 119/119 model roots, 823 cars, 7,577 meshes, 19,713 archive members, 5,547 textures, 0 invalid/failed/unresolved (185.23 s; `race07_full_batch_20261216.json`; 6 non-fatal derived-power warnings, tire-radius warnings cleared by series-ancestor `.tyr` resolution); whole-game car subset 33/33 clean  Fresh 2026-12-30 exact-key staged sweep: 119/119 roots, 823 cars, 7,577 meshes, 19,720 archive members, zero hard package problems. Full selected-CAS audits cover 159 CAS and parse 11,828/11,828 referenced GMT occurrences; 55,578/55,827 active image-reference occurrences resolve. 86/119 roots are strict complete; 249 image slots across 24 roots and 83 separately unsupported slots across ten roots remain (one root overlaps). The 83 unsupported classifications are within the broader active-slot total, outside the image-reference denominator. Source 17,719-file SHA-256 list is unchanged. This is offline selected dependency evidence, not new runtime/fidelity acceptance (`race07-selected-material.6Qf576/audit-summary.json`). | **2026-12-16 Wine cell 2:** converted Race07 BMW 320si on stock Anderstorp entered/drove and rendered cockpit normally under standalone Wine 11.22 + DXVK with unpatched stock `GTR2.exe` (SHA-256 `0d355d...`; historical `0x458080` patch not used/needed; telemetry `BMW 320si E90 2008`, gear 0->1, 22.77 m, max 6.85 m/s, 0 minidumps; `../gtr2-project-archive/runtime-evidence/converted-bmw-anderstorp-20261216/`). **Cell 3/N35 resolved:** converted Race07 BMW 320si + skybox-normalized GSC Velopark variant rendered cockpit/world/sky normally (97.4% non-black / 22,405 colors vs v4 black 28.6%/11,903) and drove (gear 0->1, 17.18 m, max 2.73 m/s, 0 minidumps); root cause GSC skybox hierarchy fixed in `track_to_gtr2._normalize_track_skybox`. Full-lap cell attempts cell4/cell4b did not yet reach `LAP COMPLETE` (pit-exit turn; main wp146 stop); level 7 and pit-in runtime remain open. Converter now synthesizes stock-shaped AIW `TeamIndex=51` pit sentinel (`track_to_gtr2._normalize_aiw_pit_sentinel`, GDB PitOrder deferred). Sentinel-only runtime attempt 1 and paired GDB PitOrder/NumberSharingPit attempt 2 both loaded (0 minidumps, 97.4% non-black) but `No pit-spot assigned` persisted -> config synthesis stopped, GDB prototype reverted/not shipped. Debugger breakpoint session: PITS id51 resolves sentinel PitPos, waypoint array count 745 non-null, query filter id 157 absent (AIW max branchID 122) -> missing companion branch-157 waypoint. Converter now synthesizes branch157 waypoint (`track_to_gtr2._normalize_aiw_sentinel_waypoint`, stock census base+51, 3 tests, regen both fields once); runtime attempt3/4 entry-level session loaded (0 minidumps, 97.4% non-black) with `No pit-spot assigned` count 0 (was 1). Attempt4 completion criterion failed: driver stopped 29.83 m from PitPos after overshoot (hold 3.05 s); pit-in budget 4/4 exhausted. Full-lap attempt3 (AI-control toggle) failed: lap 0->0, speed 0 for 240 s; full-lap 3/4 spent, attempt4 reserved; next §3 reclaim -> §7 pass. External series `.hdc/.aud/.cam` refs bundled and bare `GearFile` emitted package-local. |
| rFactor 1 RF1Vanilla | 4 - 16/16 locations, 0 invalid/errors; fresh RF1 whole-game postpass sweep: 39/39 layouts structurally valid, 18,885/18,885 referenced GMT instances parsed, 309,852/309,852 active texture-ref instances resolved, 12/39 full-material clean and 27 shader review (shared assets repeated across layout-instance counts; `rf1_whole_texture_sweep_aggregate_20261229.json`). A post-gate 16-root rerun retained those texture/structure counts and 12/39 clean; known shader capacity/sequence warnings are zero, while 9,588 source `L0SPECULARMAPT0` layout-instance occurrences are unproven (`rf1_whole_texture_postgate_aggregate_20261229.json`). Offline only; Essington Wine crash remains open. | 4 - full 13/13 model roots: 272 `.veh`→`.car`, 1,535 meshes, 4,127 archive members, 527 textures, 0 invalid, source physics preserved; per-vehicle upgrade `.hdc`/`.eng` variants emitted (e.g. rTrainer 1+1, Rayzor 3+3); stock-shared `DamageFile=damage`→`damage.dmg` fallback 27x; 2 `.hdc` refs (parent-shared `doublewishbone.pm`) + 1 `.veh` ref (`Default.sfx`) + 1 gear warning + 1 failed mesh group (30 source-side `rF3.mas` members) classified (`rf1_post_damage_fallback_20261215.json`) | 2026-12-15 `.veh` packaging: `.hdv→.hdc`, `.ini→.eng/.grb/.dmg`, `.pm→.sp`, `.tbc→.tyr`, `.gen→.cas`, `.sfx→.aud`; upgrade/GenString visual tokens and upgrade HDV/engine arithmetic variants resolved; audio `.aud` emitted. |
| BMW M3 Challenge | 4 - 1/1 track dir (GP+SP TRKs), 0 invalid | 4 - 2/2 vehicle dirs (BMW M3 + Safetycar) strict-valid + audit-clean: 17 `.car`, 57 meshes, 305 archive members (6 `.gtr`, including shared local `STEX.gtr`/`TALENT.gtr`), 33 textures, 0 failed/unresolved. Full selected car audit parsed 42/42 GMT occurrences and resolved 281/327 image references; 34 are missing and 12 ambiguous (`bmw-selected.EEMvvO/summary.json`). | `.bmw` archives are GMOTORMAS10 with GTR2-layout GMTs; converted `.bmw`/`.gtl` refs rewritten to `.gtr`; 26/26 same-name GMTs byte-identical to stock GTR2; 2026-12-15 `vehicle_batch --source-compare` report clean (source torque/gears/mass preserved). |
| Volvo The Game | 3 - 2/2 source layouts packaged; 2,026/2,026 GMTs written with 0 conversion failures. Full closure audit (`volvo_full_closure_audit_20261227.json`): 1,518 TRK refs, 1,498 referenced GMTs, 13,687/13,687 active texture refs resolved, 0 missing MAS/TRK mesh/AIW/GDB/GMT/HAT problems; refreshed stock-gfx-aware audit leaves one source-authored Chayka texture-stage sequence mismatch and one genuinely unproven Gothenburg reflective shader name across two scaffold materials (two previously flagged stock-defined sky/water names cleared). Kept at Level 3 pending residual fidelity classification. Evidence: `volvo_stock_gfx_catalog_reaudit_20261229.json`. | 4 - full post-packaging batch clean: 8/8 model roots, 16 cars, 444 meshes, 962 archive members, 210 textures, 0 failed/unresolved/invalid, 50.23 s (`volvo_full_batch_20261216.json`); NumPy JCA Blowfish 0.597→0.020 s/281 KB. Full selected car audits resolve 2,883/2,883 image occurrences across eight roots, combining seven unchanged audits with the rebuilt S60 (`volvo-selected.WZtCUk/progress.json`, `s60-fixed-audit.json`). | Same JCA key and layout as RaceRoom; vectorized JCA fast path. |
| RaceRoom The Game | 3 partial - 4,226/4,226 GMTs written, 0 errors; Hockenheim GP/National/Short reconvert 4,009 source GMTs each with 0 failures and 16 byte-verified exact source image members mounted per layout. Fresh full selected-layout audits parse 9,157/9,157 referenced GMT instances and resolve 41,229/41,968 active texture-ref instances (739 residual); 3/3 remain review with the same source-absent `3d_l_people48.gmt` and shader diagnostics. The 4,009 GMTs repeat across layouts; no runtime/fidelity promotion (`raceroom1_hockenheim_full_material_aggregate_20261229.json`). Opt-in source-verified same-stem DDS bridge gains 663 active-ref instances across the three layouts: **41,892/41,968** now resolve with 9,157/9,157 referenced GMT instances parsed. Seventy-six refs across four names remain; all three layouts retain the source-absent mesh and shader diagnostics (`raceroom1_hockenheim_same_stem_aggregate_20261229.json`). | 4 - full post-packaging batch clean: 3/3 models, 38 cars, 192 meshes, 512 archive members, 240 textures, 0 invalid/failed/unresolved (35.29 s, 1 non-fatal derived-power warning; `raceroom1_full_batch_20261216.json`) | Track/config mapping measured (`.aiw` 51/53 shared keys, `.cam` 20/21, `.gdb` 86 shared); NumPy JCA fast path. |
| RaceRoom The Game 2 | 3 - 10,377/10,377 written (9,405 as-is + 972 racegmt-converted), 0 errors; all 6 layouts have full material closure baselines (Imola clean; five remaining cases parsed 11,270/11,270 referenced GMTs). Fresh opt-in production packages for Hockenheim GP/National/Short, Laguna Seca, and Nurburgring raised their five-layout material result from 56,102/59,740 to 58,059/59,740 active refs resolved (+1,957; 1,681 remain), with 11,270/11,270 referenced GMTs parsed, 61 byte-verified exact member records across 30 unique names, selected-TRK archive mounts, and zero field remaps. The 3 Hockenheim layouts each still lack source `3d_l_people48.gmt`; Hockenheim also retains shader sequence/capacity residuals. Separate source geometry census: 10,376/10,376 GMTs passed chunked offline GTR readback; six HATs unassessed; UI/menu GMT excluded. Track maturity stays Level 3; no runtime/fidelity promotion. | 4 - full post-packaging batch clean: 6/6 models, 102 cars, 459 meshes, 1,239 archive members, 593 textures, 0 invalid/failed/unresolved (73.62 s after shared `HeadPhysics/Sounds` stub normalization; `raceroom2_full_batch_20261216.json`) | Opt-in RaceRoom packager `--exact-source-only` production evidence in `rr2_exact_source_packager_five_layout_20261229.json`; earlier probes in `rr2_exact_texture_probe_20261229.json` and source gaps in `rr2_exact_residual_provenance_20261229.json`. |
| Game Stock Car | 4 - 10/10 locations whole-game | 4 - full 2/2 model roots: 35 `.car`, 221 meshes, 669 archive members, 204 textures, 0 invalid/failed/unresolved, source physics preserved; VectraGT_SC 302.4 hp/1,540 kg clean; audio source/converted refs 42/42 | 2026-12-15 `.veh/.hdv/.ini/.pm/.tbc/.gen/.sfx` packaging; shared MAS converted/resolved; 40.4 s full batch. **2026-12-16 Wine cell 1:** converted GSC Velopark track with stock car rebuilt valid engine HAT (`48241/63713/29757`) and entered/drove (gear 0->1, ~165 m, max 8.13 m/s, 0 minidumps) but 3D frame black residual N35 (`../gtr2-project-archive/runtime-evidence/converted-velopark-20261216/`); **N35 resolved in cell 3:** skybox hierarchy normalization (`track_to_gtr2._normalize_track_skybox`) fixed black frame (97.4% non-black / 22,405 colors; converted BMW+Velopark drive verified); evidence `../gtr2-project-archive/runtime-evidence/converted-bmw-velopark-skybox-cell3-20261216/`. |
| Stock Car Extreme | **Embedded scenes resolved 2026-12-17 (70/70 offline regen complete; runtime pending)**: loose `Locations` has 0 `.scn`/0 `.trk`, but `GSC.exe` embeds 70 `.scn` matching all 70 layouts (+ shared `ReizaCommon/AdPackStockcar.MAS`); `track_to_gtr2.build` uses embedded scenes/shared archives when loose scene absent. Regenerated+audited staged batches: 70/70 layouts COMPLETE (full scene-complete regen/audit) — separate physical geometry census: **60,841/60,841 GMTs** passed chunked offline GTR readback; five HATs remain unassessed. This does not promote runtime or package level. — Ortona1-4+SalvadorStockCar, Granja1-6, VeloCitta/CD/TD, Londrina1/2+Kart1-3, SpielbergHist/Vintage, Velopark/Velopark2, Interlagos1/2/GP/Kart1-3, Curitiba1/2/Alt, Kansai/KansaiEast, BuenosAires/12/15/8, Floripa/Kart1-4, Jacarepagua1/2/2005/Oval, Spielberg/SpielbergShort, Interlagos76/Outer/SC80, Brasilia/Brasilia2/BrasiliaAlt, Ribeirao2012/RibeiraoStockCar, Taruma/Taruma, Montreal/Montreal, SantaCruz/SantaCruz, CampoGrande/CampoGrande, MontrealModern/Montreal, BolognaHistoric/BolognaHistoric, Caruaru/Caruaru, Cascavel/Cascavel, Cordoba/Cordoba, Guapore/Guapore, Goiania/Goiania, JacarepaguaHistoric/Jacarepagua (batch28), JohannesburgHistoric/JohannesburgHistoric 1,302 mesh refs (batch29; 182.0 s; non-exact `JohannesburgHist.scn` mapping); all 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized (`reiza_track_regen_batch1_ortonai_brasilia_20261217.json`, `reiza_track_regen_batch2_granjaviana_20261217.json`, `reiza_track_regen_batch3_velocitta_goiania_20261217.json`, `reiza_track_regen_batch4_londrina_tykki_20261217.json`, `reiza_track_regen_batch5_spielberghistoric_foz_20261217.json`, `reiza_track_regen_batch6_velopark_speedland_20261217.json`, `reiza_track_regen_batch7_interlagos_20261217.json`, `reiza_track_regen_batch8_curitiba_hockenheim_20261217.json`, `reiza_track_regen_batch9_kansai_20261217.json`, `reiza_track_regen_batch10_buenosaires_20261217.json`, `reiza_track_regen_batch11_floripa_20261217.json`, `reiza_track_regen_batch12_jacarepagua_20261217.json`, `reiza_track_regen_batch13_spielberg_20261217.json`, `reiza_track_regen_batch14_interlagoshistoric_20261217.json`, `reiza_track_regen_batch15_brasilia_londrina_20261217.json`, `reiza_track_regen_batch16_ribeirao_virginia_20261217.json`, `reiza_track_regen_batch17_taruma_mendig_20261217.json`, `reiza_track_regen_batch18_montreal_modern_20261217.json`, `reiza_track_regen_batch19_santacruz_velocitta_20261217.json`, `reiza_track_regen_batch20_campogrande_curitiba_20261217.json`, `reiza_track_regen_batch21_montrealmodern_ortona_20261217.json`, `reiza_track_regen_batch22_bologna_velopark_20261217.json`, `reiza_track_regen_batch23_caruaru_buskerud_20261217.json`, `reiza_track_regen_batch24_cascavel_20261217.json`, `reiza_track_regen_batch25_cordoba_20261217.json`, `reiza_track_regen_batch26_guapore_20261217.json`, `reiza_track_regen_batch27_goiania_spielberghistoric_20261217.json`, `reiza_track_regen_batch28_jacarepaguahistoric_20261217.json`, `reiza_track_regen_batch29_johannesburghistoric_20261217.json`). Old pre-fix archived packages remain historical/structural-only empty/synthesized TRKs (`trk_scene_problems`), superseded for scene completeness by current 70/70 embedded-scene regen (`reiza_track_regen_reconciliation_20261217.json`: 70/70 clean, 80,442 mesh refs, 24/24 old-failed packages covered). Historical 70/70 layouts packaged (140,126 GMTs converted, 1,485 failed, 157,283 written); **2026-12-16 all 24 old-failed layouts regenerated/audited: 48,269 converted, 0 failed, 54,624 written, 24/24 audit-clean/0 problems (24 TRKs/24,162 AIW waypoints/24 GDB/120 sampled GMTs/0 material warnings) under the pre-guard audit; 26/26 failed archive entries resolved across 14/14 unique location-archives** (`sce_failed_layouts_resolved_20261216.json`) | 4 - full 21/21 model roots: 503 `.veh`→`.car`, 3,617 meshes, 8,584 archive members, 2,473 textures; 20/21 models strict-valid+audit-clean, source physics preserved, 0 converter unresolved refs; `F_Vee` invalid only due 1 zero-face source member `FVee.mas/F_VEE_CPIT_BODY_A.GMT` (2 CAS refs) | Full batch 250.1 s (`sce_full_batch_20261215.json`); 503/503 core refs recovered via embedded GSC.exe overlay (126 entries, 0 decode failures); GenString duplicate placeholder fix resolved 66 `<1>` wheel refs; warnings: 2 gear-ratio, 1 suspension-frequency. Fresh full material closure on Ortona1/SalvadorStockCar parsed 653/653 + 883/883 referenced GMTs and resolved 6,166/6,208 + 8,018/8,108 active texture refs; both retain source-location texture gaps and unproven terrain stages (`sce_ortona1_full_material_closure_20261229.json`, `sce_salvadorstockcar_full_material_closure_20261229.json`). |
| Automobilista | **Embedded scenes resolved 2026-12-17; all 150 source layout dirs now have offline package attempts (122/122 AIW-bearing clean; 24/28 source-no-AIW packages clean but non-raceable; four remain package-review cases with 119 missing mesh refs; runtime pending)**: loose `Locations` has only 2 `.scn` (Caruaru) and 0 `.trk`, but `AMS.exe` embeds 171 `.scn` matching 121/122 AIW-bearing layouts (Caruaru loose); `track_to_gtr2.build` uses embedded scenes when loose scene absent. Regenerated+audited staged batches: 122/122 AIW-bearing layouts COMPLETE — Ortona1+Brasilia+BrasiliaAlt+Caruaru, Granja1-6, Goiania/Outer/ST/Short, Tykki1-4, Foz/FozDrift, Speedland1-4, Interlagos2015 Interlagos/17SC/GP/GP17/Kart1-3/SC, Kansai/KansaiClassic/KansaiDrift/KansaiEast/KansaiGP/KansaiGP17/KansaiST/KansaiWest, BuenosAires/12/15/7/8/9, Floripa/Kart1-4, Jacarepagua1/2/2005/Drift/Oval, Spielberg/GP/GP17/ST/Short, Interlagos76/Outer/SC80, Londrina1/2/Kart1-3, Virginia/GrandCourse/North/Patriot/South, Mendig1/3/4/Drift/ST, MontrealModern Montreal/GP/GP17/ST, VeloCitta/VeloCittaCD/VeloCittaTD, Curitiba1/Alt/ST, Ortona2/3/4, Velopark/Velopark2/VeloparkST, Buskerud1/2/Ice1, Cascavel/CascavelST, Cordoba/CordobaST, Guapore/GuaporeST, SpielbergHist/Vintage (batch27), JacarepaguaHistoric/Jacarepagua (batch28), JohannesburgHistoric/JohannesburgHistoric (batch29), Curvelo/CurveloB + Ibarra/IbarraB (batch30), Salvador/ST + Taruma/C (batch31), ribeirao/Ribeirao/Ribeirao2012 + CampoGrande/CampoGrande (batch32), Ascurra/Montreal/SantaCruz 481/1,332/780 mesh refs (batch33; non-exact `montreal1988.scn` mapping), plus 7 additional source no-AIW Hockenheim layouts (Hockenheim/GP/GP17/Nat/RX/ShortA/ShortB; 1,416/1,419/1,419/1,359/710/1,260/1,258 mesh refs, batch8; 203.6 s first / 12.8-23.3 s reuse; 0 AIW files by source classification, outside 122 denominator); all 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized (`reiza_track_regen_batch1_ortonai_brasilia_20261217.json`, `reiza_track_regen_batch2_granjaviana_20261217.json`, `reiza_track_regen_batch3_velocitta_goiania_20261217.json`, `reiza_track_regen_batch4_londrina_tykki_20261217.json`, `reiza_track_regen_batch5_spielberghistoric_foz_20261217.json`, `reiza_track_regen_batch6_velopark_speedland_20261217.json`, `reiza_track_regen_batch7_interlagos_20261217.json`, `reiza_track_regen_batch8_curitiba_hockenheim_20261217.json`, `reiza_track_regen_batch9_kansai_20261217.json`, `reiza_track_regen_batch10_buenosaires_20261217.json`, `reiza_track_regen_batch11_floripa_20261217.json`, `reiza_track_regen_batch12_jacarepagua_20261217.json`, `reiza_track_regen_batch13_spielberg_20261217.json`, `reiza_track_regen_batch14_interlagoshistoric_20261217.json`, `reiza_track_regen_batch15_brasilia_londrina_20261217.json`, `reiza_track_regen_batch16_ribeirao_virginia_20261217.json`, `reiza_track_regen_batch17_taruma_mendig_20261217.json`, `reiza_track_regen_batch18_montreal_modern_20261217.json`, `reiza_track_regen_batch19_santacruz_velocitta_20261217.json`, `reiza_track_regen_batch20_campogrande_curitiba_20261217.json`, `reiza_track_regen_batch21_montrealmodern_ortona_20261217.json`, `reiza_track_regen_batch22_bologna_velopark_20261217.json`, `reiza_track_regen_batch23_caruaru_buskerud_20261217.json`, `reiza_track_regen_batch24_cascavel_20261217.json`, `reiza_track_regen_batch25_cordoba_20261217.json`, `reiza_track_regen_batch26_guapore_20261217.json`, `reiza_track_regen_batch27_goiania_spielberghistoric_20261217.json`, `reiza_track_regen_batch28_jacarepaguahistoric_20261217.json`, `reiza_track_regen_batch29_johannesburghistoric_20261217.json`, `reiza_track_regen_batch30_curvelo_ibarra_20261217.json`, `reiza_track_regen_batch31_salvador_taruma_20261217.json`, `reiza_track_regen_batch32_ribeirao_campogrande_20261217.json`, `reiza_track_regen_batch33_ascurra_montreal_santacruz_20261217.json`, `reiza_track_regen_batch34_source_no_aiw_adelaide_brandshatch_20261217.json`). AMS source-side no-AIW layouts outside the 122 AIW-bearing denominator (28 total) are now all package-attempted: 24 have clean offline scene/dependency audits but remain non-raceable because the source has no AIW; four are review cases (Hockenheim1977 44 missing meshes, Hockenheim1988 73, Snetterton200 1, Snetterton300 1). The 119 missing references comprise 74 unique names; a names-only scan of all 470 AMS MAS archives found 73 names somewhere in the title and `3dcrowdrescue10.gmt` nowhere. No cross-location mesh was substituted. See `ams_noaiw_remaining_20261227.json` and `reiza_track_regen_reconciliation_20261227.json`. The 122/122 AIW-bearing layouts remain clean; package generation now covers 150/150 source layout directories, with four mesh-review residuals and runtime unproven. Historical 122/122 layouts packaged (50,873 converted/2,445 failed/214,587 written); **2026-12-16 all 36 old-failed layouts regenerated/audited: 53,309 converted, 0 failed, 61,858 written, 36/36 audit-clean/0 problems (36 TRKs/657 mesh refs/44,751 AIW waypoints/47 GDB/180 sampled GMTs/0 material warnings) under the pre-guard audit; all 46 old failed archive entries resolved** (`ams_failed_layouts_resolved_20261216.json`; includes Caruaru v6 776/0/1,238) Velopark2 full closure parsed 1,002/1,002 GMTs and resolved 8,179/8,281 texture refs; 32 exact-name CEMENT_NATURAL.DDS copies from other AMS locations vary across 21 hashes, so no cross-copy is selected. Separate physical GMT geometry census: 92,162/92,162 passed offline exact GTR readback (283 MAS + one RAR, 181 chunks); this does not promote package/material/runtime status | 4 - full AMS vehicle batch: 45 model roots, 43/45 roots and 1,307/1,310 cars clean (1,310 cars, 12,026 meshes, 27,469 archive members, 6,529 textures; 0 failed/unresolved meshes/CAS/HDC/MAS; 0x20004031 GMT magic + `&` mesh names + trailing HDVehicle quote fixes); 2 roots/3 cars source-side invalid (`F_Ultimate_N.hdv`, `Ultima_Gamepad.hdv`, `Ultima_testphysics.hdv` absent loose and in AMS.exe) | `--content-dir` converts each archive once; runtime acceptance open; AMS embedded configs solved (`.index` path→GUID + `.keyMan` key map + LZMA, 1,307/1,310 core-complete); reports `ams_full_batch_20261216.json`, `vehicle_source_gaps_post_ams_overlay_20261215.json`, `ams_arc_camaro_overlay_batch_20261215.json`. Fresh full material closure on Velopark1/Caruaru parsed 997/997 + 653/653 referenced GMTs and resolved 8,089/8,191 + 6,031/6,079 active texture refs; neither is full material-clean (`ams_velopark1_full_material_closure_20261229.json`, `ams_caruaru_full_material_closure_20261229.json`). |
| Formula Truck 2013 | 4 - **N37 DONE OFFLINE 2026-12-18: 26/26 unique AIW-bearing layouts offline clean (Level 4 offline packages only; runtime separate, no playability claim)**: 26 AIW-bearing layouts across 18 track locations (+ `ReizaCommon`; 26 each AIW/GDB/CAM/CIN/TDF, no loose `.scn`/`.trk`); 96 type-1 MAS; `FTruck.exe` AXS.GS.0 v2 82 resources: 26/26 embedded scenes decode/parse/map; **FT-T1 6/6** (10,028 refs), **FT-T2 4/4** (3,517 refs), **FT-T3 5/5** (5,597 refs, 418.3 s), **FT-T4 6/6** (6,827 refs, 501.0 s), **FT-T5 5/5** (6,373 refs, 413.8 s); aggregate **32,342 TRK mesh refs, 0 problems**, embedded `FTruck.exe` provenance/skybox normalized/non-empty TRKs; harness `formula_truck` alias + source-gap/metadata root registered | 4 - **N38 DONE OFFLINE 2026-12-18 (27/27 `.veh`, Level 4 offline packages only; runtime separate, no playability claim)**: `formula_truck` family registered in `vehicle_batch.FAMILIES`; source gap 2 model roots (`FTruck2013`, `PaceCar/F_Truck_SC`), 27/27 core-complete, 38/38 embedded `FTruck.exe` configs decoded, 0 decode failures; full batch 2/2 packages converted = **27 cars** (26 FTruck2013 + 1 PaceCar `F_Truck_SC`), 0 invalid/errors, **0 audit problems**, 1,348 meshes, 1,830 archive members, 148 textures, 0 unresolved CAS/MAS/HDC/VEH/mesh refs; 28/28 `.rcd` valid; source-side residuals classified (10 physics validation warnings, source-absent texture `vw_twall_b.dds`, source gear ratios 3.62/3.62/1.8/1.32/1.04/0.9 warning, duplicate #99 PaceCar+truck, embedded config units/range review); no fabricated physics | `docs/isimotor-new-files-20261217.md`, `knowledge/topics/formula-truck-2013.md`, `docs/formula-truck-2013-integration-plan.md`; probe `formula_truck2013_format_probe_20261217.json`, tracks batches `formula_truck_track_regen_batch1..5_*.json` + aggregate `formula_truck_track_regen_aggregate_20261218.json`, vehicle reports `formula_truck_vehicle_source_gaps_20261218.json`, `formula_truck_vehicle_full_batch_20261218.json`, `formula_truck_talent_metadata_20261218.json`, `formula_truck_car_metadata_20261218.json`, `formula_truck_physics_compat_20261218.json`, `formula_truck_vehicle_pipeline_summary_20261218.json`, N39 audio/install reports `formula_truck_audio_ui_inventory_20261218.json`, `formula_truck_converted_audio_inventory_20261218.json`, `formula_truck_install_audit_20261218.json`, `formula_truck_n39_install_audio_ui_summary_20261218.json` (install audit ok: 27 cars + CampoGrande + 28 Talent + GDB + 729 shared metadata files; 0 problems/collisions; audio/UI inventory + bounded staging, source-side missing/ambiguous audio resid.); pristine ZIP matches 975/975. **Runtime 2026-12-18 2026-12-18:** FT-R2 attempt 1/<=2 (stock Ferrari + converted CampoGrande) launched under RUNTIME lock; GTR2 practice selected Campo Grande but failed load with `CUBE error loading TRK file UserData\\Log\\tmp.TRK: Error loading global material FL_PADDOCKGLOW` before `PlayerFile::Restart`/driving (0 minidumps/0 HAT rebuild); first divergence converted package material/texture load failure (material references missing active `FLOODLIGHT_GLOW.DDS`; full active scan found 12 missing names vs 5-GMT audit sample gap); attempt1 conservatively consumed/FAIL, remaining 1 attempt unlaunched pending offline material/texture-closure fix+audit+review; no converted playability claim; E1/E5/pit-in/FT-R1/R3 unchanged. Evidence `runtime-evidence/formula-truck-runtime-ft-r2-20261218/`. **2026-12-18 offline material/texture closure 2026-12-18 (no runtime):** historical N37 "0 problems/30-of-30 textures" was a 5-GMT sample result; full TRK-referenced closure audit + active texture resolver/provenance + 15-name stage-2 compat map rebuilt CampoGrande candidate closure-clean (996 package GMTs+10 stock skybox refs, 2,152 materials, 10,451/10,451 refs, 0 unresolved/0 unproven2, TRK sha `c24937fc...` unchanged); bounded sweep 6/26 audited (all TRK hashes match N37; Interlagos residual fencepole_s/rmbla_s; 5 layouts additional unproven stage-2 names) and 20/26 explicit residual; no corpus closure/playability claim; FT-R2 attempt2 frozen; evidence `conversion-reports/tracks/g100_formula_truck_20261218/`. **2026-12-18 FT-R2 attempt 2/<=2 FAIL 2026-12-18 (final attempt):** repaired full-closure CampoGrande candidate loaded in GTR2 (`PlayerFile::Restart`, fresh HAT 40,292 leaves, 0 CUBE/material errors; 2026-12-18 material/texture load fix verified at load) then client crashed null-pointer 0xc0000005 read 0x54 at EIP 0x61d61f/minidump before driving; no CSV/full lap; FT-R2 2/<=2 spent/0 remaining no retry; E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged; converted playability UNPROVEN; evidence `runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/`. **2026-12-18 offline crash triage 2026-12-18 (no runtime):** attempt2 post-load crash at static 0x51d61f monitor-slot loop 0x51d550 from 0x4338d4; all four `[driver+0x4010+fc*i]` slot pointers null; same-slot readers guard null elsewhere; populator/writer unlocated (no direct disp 0x4010 store) -> root cause OPEN/blocker; no content/config/harness fix; FT-R2 2/<=2 spent 0 remaining; playability UNPROVEN; evidence `runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/crash_triage/crash_report.json`. **2026-12-18 final offline closure 2026-12-18 (no runtime):** all 26 layouts rebuilt/audited with 57-entry level-aware shape-checked stage map + 14 explicit residual names + resolver v2 (5 new no-fabrication same-family texture fallbacks); 26/26 TRK SHA match N37, 287,227/287,227 active texture refs resolved (0 unresolved), closure-clean 2/26 (CampoGrande, Jacarepagua2005), 24 layouts explicit shape-gap residuals (10 names/2,192 materials; e.g. TERRAINV2E/EUABC/ROADVERGE/MAPPEDVC/ALTERNATEMIX/ROCKROADVERGE 9/11-rec shapes, L0SPECULARMAPT0/L2BUMPSPECMAPT0MULT1CUSTOM/L2SPECULART0XT1/SRPLL25SPECULARMAPT0 partial shapes); 2026-12-18 crash blocker preserved; FT-R2 2/<=2 spent 0 remaining; playability UNPROVEN; evidence `conversion-reports/tracks/formula_truck_track_closure_20261218/final_closure/` |
| Copa Petrobras de Marcas | 3 - fresh 2026-12-27 N28 regeneration + audit: **6/6 layouts, 12,072 GMTs converted, 0 failed, 14,691 members written, 0 package-audit problems**, all six metadata deltas clean (five GMTs sampled/layout). The prior six-layout baseline parsed **6,809/6,809** referenced GMTs and resolved **56,341/56,717** active texture slots. A fresh 2026-12-29 exact-source-only six-layout regeneration and full audit measured **56,495/56,717** resolved (+154), with **6,809/6,809** GMTs parsed, zero conversion/structural failures, and unchanged mesh/texture denominators and shader metrics. The exact-source additions were `GRASSBLADE.DDS` (Brasilia, 148 slots), `STARTLIGHT_GANTRY.DDS` (Curitiba1, 2), and `C_PITBUILDING_CEMENT.DDS` (Goiania, 4); the other three layouts reproduced prior counts. Resolver-reported hashes match the earlier pilots; independent target-member readback was not retained after scratch cleanup. Five layouts have texture residuals; all six have unproven shader stages (13 stage-0/1, 13 stage-2, 742 sequence diagnostics); five layouts have both residual classes and Velopark has shader-only residuals. No aliases/replacements inferred; `FLOODLIGHT_GLOW.DDS` remains ambiguous across three different source payload hashes. Evidence: `copa_exact_six_family_reconciliation_20261229.json`, `copa_exact_only_material_probes_v2_20261228.json`, `copa_texture_exact_name_inventory_20261228.json`, `copa_family_full_material_closure_20261228.json`, `copa_remaining_full_closure_20261228.json`, Taruma closure and N28 aggregate. Separate source geometry census: **12,990/12,990 GMTs** passed chunked offline GTR readback; four HATs remain unassessed. Full closure on Taruma parsed 648/648 GMTs and resolved 6,099/6,101 texture refs; `flagbi.dds` is absent from exact-name source/target inventories and two shader names remain unproven. These structural results do not promote the family; runtime status remains distinct. Evidence: `copa_track_harness_aggregate_20261227.json`, six per-layout reports, and Taruma full-closure/gap inventories. | 4 - full 2/2 model roots: 18 `.car`, 910 meshes, 1,234 archive members, 52 textures, 0 invalid/failed/unresolved after GenString numeric token fix; embedded EXE overlays decode 17 configs; audio refs 42/42 | 2026-12-15 full batch 120.4 s; source physics preserved; report `copa_full_batch_20261215.json`. |
| Top Race 2009 | 3 - fresh 2026-12-27 N28 regeneration + audit: 24/24 layouts, 36,590 GMTs converted, 0 failed, 49,208 members written, 0 package-audit problems (five GMTs sampled per layout). Baires dry/wet both have 0 failed, superseding the duplicate stale Baires count. Full material closure now covers all 24 layouts: **27,488/27,488** referenced GMTs parsed; **117,545/133,733** active texture slots resolved (16,188 unresolved across `raindrop0.DDS`, `PPPFLASHX0.DDS`, and `GRASS_MULTI_BAHIA.TGA`); zero missing TRK meshes or conversion failures. Twenty-two layouts have texture residuals; 23 have unproven shader stages (72 stage-0/1 and 10 stage-2 occurrences; 1,698 sequence mismatches), with both residual classes in 22 layouts. All three unresolved names are absent from the complete 185-file/15-MAS Top Race Locations scan and 3,868-file/623-GTR stock GameData scan (zero archive read errors); no semantic alias/replacement or runtime behavior is inferred, and the rejected Baires stage-map candidates remain blocked. Evidence: `toprace_family_full_material_closure_20261228.json`, `toprace_remaining_full_closure_20261228.json`, and prior Baires closure plus N28 aggregate/per-layout reports. Reclassified the retained 24 metadata reports with the current analyzer: all 13 `*RGB`/`NorthDirection` → `*Colour`/`NorthDir` GDB aliases match in every layout, leaving zero unexplained metadata drops. Packages were not regenerated; this reporting correction does not prove GDB semantic equivalence. Eleven AIW drops are classified rFactor-only; runtime status remains distinct. Evidence: `toprace_track_harness_aggregate_20261227.json` and 24 per-layout reports; full closure `toprace_baires_full_closure_20261227.json`. | 4 - full 2/2 model roots: 41 cars, 154 meshes, 592 archive members, 241 textures, 0 invalid/failed/unresolved; source physics preserved (`toprace_full_batch_20261215.json`) | Old-layout loose GMT + gMb encrypted config fixes in converter. |
| Superleague Formula 2009 | 3 - fresh 2026-12-27 N28 regeneration + audit: **6/6 layouts, 3,636 GMTs converted, 0 failed, 5,961 members written, 0 package-audit problems**, all six metadata deltas clean (five GMTs sampled/layout). Full material closure now covers all six layouts: **3,449/3,449 referenced GMTs parsed; 46,409/48,017 active texture slots resolved**. All six remain `review` with texture residuals; Brianza and Zolder also have unproven shader stages. All 30 unique unresolved names are absent from the 59-file/14-MAS source Locations inventory and 3,985-file/630-GTR stock target inventory; semantic aliases/runtime lookup remain untested. No family promotion. Separate exact-root geometry evidence now reads back 3,773/3,773 GMT members across 13 MAS archives; this structural result does not close material residuals or promote package/runtime status. Evidence: `superleague_full_material_closure_20261227.json`, `superleague_source_texture_gap_inventory_20261227.json`, the N28 aggregate and six per-layout reports, and `progress/outcomes/superleague_geometry_root_v1.json.gz`. Runtime status remains distinct. | 4 - full 2/2 model roots: 19 cars, 128 meshes, 445 archive members, 91 textures, 0 invalid; 3 unresolved `.hdc` refs non-fatal (`superleague_full_batch_20261215.json`) | gMb encrypted config decoding fixed in shared converter. |
| TC 2000 | 3 - fresh 2026-12-27 N28 regeneration + audit: **24/24 layouts, 38,245 GMTs converted, 0 failed, 52,855 members written, 0 package-audit problems** (five GMTs sampled/layout); all metadata deltas clean with the alias-aware GDB comparator; both Baires layouts now have 0 failed. Fresh exact-only reconciliation covers all 24 layouts: **30,659/30,659** referenced GMTs parsed; **111,172/123,822** active texture slots resolved (12,650 unresolved across 21 exact names); zero missing TRK meshes and zero conversion failures. Twenty-three layouts retain unresolved texture slots and 23 retain unproven shader stages (68 stage occurrences; 0 stage-2 unknowns; 2,244 sequence mismatches); 22 layouts have both residual classes. `raindrop0.DDS` contributes 12,418 slots in 12 wet layouts; `PPPFLASHX0.DDS` contributes 80 slots in 22 layouts. A complete exact-name scan finds four residual names in source and 21 absent from the full source product; none of the 25 occurs in stock GTR2. A registered exact-source-only family reconciliation matched archived per-layout residual counts in 24/24 layouts, found zero missing meshes/parse errors and zero field remaps, and added 10 exact source members across Cabalen dry/wet and ElZonda dry/wet; this resolved 80 slots. The earlier isolated SanMartin mismatch was not reproduced; the six `roadverde.tga` counts belong to Cabalen, not SanMartin. Family remains Level 3 because other texture and shader residuals persist; runtime is untested by this offline pass. No family/runtime promotion. Evidence: `tc2000_family_full_material_closure_20261228.json`, `tc2000_remaining_full_closure_20261228.json`, `tc2000_texture_exact_name_inventory_20261228.json`, the SanMartin/ElZonda probe reports, prior Chaco/Baires Wet/Neuquen closure reports, and `tc2000_track_harness_aggregate_20261227.json`. | 4 - full 1/1 model root: 36 cars, 277 meshes, 685 archive members, 185 textures, 0 invalid/unresolved; all 14 `.hdv` converted to `.hdc` (`tc2000_full_batch_20261215.json`) | Source `.hdv` gMb1.002f now decrypted in converter; source physics preserved. |
| Lexus IS F Track Time | 4 - oldgmt 1,712/1,712 written; fresh opt-in CLI converted all 3/3 layouts (1,603 GMTs, 0 failed). Strict mounted audits parse 1,351/1,351 referenced GMTs and resolve 29,903/29,903 active texture refs: Orchard Lake 269/5,980, Essington Long 586/11,513, Toban Short 496/12,410 (`lexus_cli_*_closure_20261230.json`). | 4 - fresh 1/1 model root: 11 cars, 94 meshes, 217 archive members, 11 textures, 0 invalid/unresolved or source-comparison differences; 1 gear-ratio warning (`lexus_pair_car_20261230.json`) | Mixed plain/encrypted MAS members handled. One fresh same-title Lexus/Orchard Lake pair passed Wine Level 5 at idle; other cars/layouts, movement and fidelity remain untested. |
| Sports Car GT | 4 - historical archive-only v3 baseline packaged 61/61 `.mas` archives (13,292 VRLs converted, 1 `VEGA/FNCE02` failure, 2,588 copied, 15,880 written); the fresh 40-layout selector-material sweep below supersedes that baseline for the selected SCN4 packages; `.vrl` members renamed `.gmt`; `.scene` AIW warnings source-side; `dat/Scene.mas` parsed by `scgt_scene.py`: 160 `CUBEASF` `.scn` (40 layouts, 68,773 instances), 27 track `.aiw` with **13,809 waypoints** + 2 terrain tables, 5 `.prt` (vehicle/effect prototypes); GDB metadata synthesizable from SCN comments; **`scgt_track_to_gtr2.py` now converts layout-local VRL/BMP archives + old-SCN→TRK + GDB**: probe 160 SCN/68,773 instances (only 4 non-rendered nonzero transforms), 0 missing/only-shared refs; representative `ATLN1.SCN` 465 VRL→GMT/129 BMP, 257 TRK instances, audit 0 problems (`scgt_track_conversion_20261216.json`); **prior all-layout batch** 40/40 SCN4 layouts (27,061 VRL→GMT, 5,113 copied, 21,359 TRK instances; `scgt_track_all_layouts_20261216.json`); **2026-12-27 selector-material writer sweep** regenerated 40/40 highest-detail layouts; after the `VEGA.MAS::FNCE02.VRL` auxiliary-map bound correction, all 40 cases are `clean` with 27,063 VRL conversions, 5,113 copied-member placements, 21,361 instances, 0 failed members, 0 omitted OBJ instances, and 0 structural audit problems. The 77 other unique failed members were contiguous two-corner faces and are now retained as source ranges while their non-triangulable faces are skipped. The full audit parsed 21,338/21,338 unique TRK-referenced GMTs and resolves 73,081/73,097 active refs after adding a byte-verified shared `FLGA.BMP` to OCT/SEB map outputs; 32/40 layouts have full texture closure. The remaining 16 refs are `FLGB.BMP` (2 each) in OCTA/OCTN/OCTV/OCTW and SEBA/SEBN/SEBV/SEBW; no `FLGB.BMP` exists in the 61 scanned SCGT MAS archives. The shared FLGA payload is identical across eight source map archives (SHA-256 `bcc184452a6e9c0c93630fa6ef6860106d90da2df0d0cdbd03e9c17931916cbe`); insertion is restricted to the two measured map archive families. Earlier sampled `cloudb.bmp` warnings in LIMV4/LIMW4/MOSP4/MOSW4/RMSP4 were not reproduced by full closure and are superseded (`scgt_full_texture_closure_20261227.json`). opt-in experimental auto-AIW is now emitted and independently structure-validated in 40/40 SCN4 packages (27 distinct source AIWs; `scgt_auto_aiw_all_layouts_20261230/`); a fresh 56-car/40-track combined GameData install passed offline dry-run, shared wiring and combined audit with zero package problems/collisions (only expected FULL-tag CAR edits; `scgt_full_combined_20261230/`); old-slot/waypoint semantic fidelity remains blocked/classified; new `scgt_aiw_mapping.py` parses 27 track AIWs/13,809 waypoints/620 slot records (576 grid-capable/599 pit-capable, 21 grid-only/44 pit-only, 0 pointer/count problems) and records GRID candidate, PITS partial, TELEPORT blocked, `wp_pos`/`wp_width` direct, `wp_perp` derived formula calibrated 12 stock AIWs/8,553 points median 2.01e-4, `wp_score` partial, and 7 missing required fields blocked (`scgt_aiw_mapping_20261216.json`) | 4 partial - **full car batch 56/56 `.VEH` strict-valid + audit-clean** (336/336 CDB VRLs converted, 6/car, 7.6 s, historical structural audit only before source-image closure) via `scgt_car_to_gtr2.py --all`; **2026-12-30 source Cmaps repair:** fresh 56/56 clean car packages; independent audit parsed 336/336 emitted GMTs and resolved 3,417/3,417 active BMP slots through mounted local archives (779/779 selected VA slots), with 56/56 geometry GTR hashes unchanged and 56-car install dry run free of collisions/problems (`scgt-car-material-20261230.imkgft7e/`). Wine G01B/stock Anderstorp first cell selected CAS and built stock HAT, then crashed before Restart (`0xc0000005` at static `0x5d0f43`); trace reported the generated HDC's missing tire/engine stems. A 56-car HDC repair now resolves those names, changes exactly three HDC fields per car, leaves all 560 non-HDC package files byte-identical and retains 3,417/3,417 material closure (`scgt-car-hdc-refs-20261230.TcmXUR/`); the corrected G01B/stock Anderstorp Wine check cleared selected tire/engine warnings but repeated the same pre-Restart `0x5d0f43` crash; no Level 5 acceptance. Car loading and physics/image fidelity remain unverified; **13 applied/70 unmapped mappings per car** with added front-brake balance and auto-shift RPM mappings (`scgt_all_vehicles_physics_20261216.json`, `scgt_vehicle_physics_mappings_20261216.json`) | Includes `Mas/*.mas` (59) + `dat/VEHICLE.MAS`, `dat/Scene.mas`; single invalid member classified; reports `scgt_vehicle_probe_20261215.json`, `scgt_g01bmwa_car_20261216.json`, `scgt_all_vehicles_20261216.json`, `scgt_scene_mas_probe_20261216.json`. A controlled ATLN4 Wine archive-only condition passed load/render/telemetry after exact AMBC BMP payload was stored as a smaller zlib member; a fresh ordinary SCGT converter run reproduced those archive bytes and verified 422/422 local GMTs plus 1,604/1,604 active texture refs. A 2026-12-29 Wine camera-view cell reached drive and stable Ferrari telemetry with no minidump, but cockpit/nose/chase views showed black ground and no identifiable road; surface rendering is a confirmed concern, with cause unclassified; a matched stock unlit single-BMP material substitution on `TRK10` did not reveal road. Sustained driving and native-Windows acceptance remain unverified (`atln4-camera-view-20261229/`, `atln4-ambc-compressed-member-20261229/`, `scgt_atln4_type0_integration_20261229.json`). |
| F1 2000 | 4 - 17/17 layouts (14,177 converted, 0 failed, 17,898 written); `.vrl` members renamed `.gmt`, TRK MeshFile `.gmt`; shared CDB/CMAPS resolved; AIW `wp_score` warnings source-side | 4 partial - **25/25 `.VEH` cars strict-valid + audit-clean** (531 team VRLs/corpus→GMT, 21/car, 0 problems, 136 unmapped/fallback fields per car classified, stock `TALENT.GTR` arm textures now explicitly mounted: fresh 25/25-car selected-CAS audit parses 25/25 GMTs and resolves 75/75 active image refs with zero ambiguity or structural problems; stock archive and runtime remain dependencies) via `f12000_car_to_gtr2.py` (`f12000_all_vehicles_20261216.json`); explicit mass/inertia/rear-drive, 3-column RPMTorque, inertia/rev, exact gears/final, tire radii, metadata mapped. School Arrows `G13GPXA` adds one separate training car (21/21 VRLs, 0 audit problems; stock TALENT.GTR arm refs) | Batch VRL 25,392/25,392 plus school 21/21; textures extract as BMP; F1 legacy `.VHS/.VEH` adapter implemented; `f12000_school_arrows_20261227/report.json`; fresh offline stock-mount evidence `f12000-arrows-material-20261230.9B17S4/full-f12000-f1cs2000-summary.json` (runtime/fidelity unverified). |
| F1 Championship Season 2000 | 4 - 17/17 layouts (14,177 converted, 0 failed, 17,898 written; identical to F1 2000) | 4 partial - **25/25 `.VEH` cars strict-valid + audit-clean** (531 VRLs→GMT, 21/car, same `f12000_car_to_gtr2.py` mapping; fresh 25/25-car selected-CAS audit parses 25/25 GMTs and resolves 75/75 active image refs via mounted stock `TALENT.GTR`, zero ambiguity/structural problems) via `f1cs2000_all_vehicles_20261216.json`; school Arrows `G13GPXA` adds one separate training car (21/21 VRLs, 0 audit problems, byte-identical to F1 2000 school output) | `.vrl` members renamed `.gmt`, TRK MeshFile `.gmt`; AIW source-side `wp_score` warnings; F1 legacy `.VHS/.VEH` adapter implemented; `f12000_school_arrows_20261227/report.json`; fresh offline stock-mount evidence `f12000-arrows-material-20261230.9B17S4/full-f12000-f1cs2000-summary.json` (runtime/fidelity unverified). |
| F1 2001 | 4 - 18/18 packages regenerated 2026-12-16 (17 race + Pits): **13,897 converted, 5,484 copied, 0 failed, 19,381 written**; 18/18 audit-clean, 18 TRKs/10,245 mesh refs/17,822 AIW waypoints; `f12001_track_packages_v6_20261216.json`; fresh Austria full-material closure 329/329 GMTs and 966/966 active refs after guarded stock RMBLA.DDS fallback (was 944/966); F12001 MTS 11,365/11,365 | 4 - latest full batch: **14 roots/29 cars, 5,567 meshes, 7,476 members**, 0 errors/invalid/audit problems/failed/unresolved refs, 14/14 source comparisons (0 differences); 14 remaining AUD warnings, with SP target-body warnings cleared (`f1_sp_target_bodies_20261230/f12001.json`). Arrows + School_Arrows slice: 2 roots/5 cars; `Normal=` and gear closure, clean audit. A private title-qualified F1 2001/2002 co-install has 28 roots/58 cars and Austria+Hungary (2 TRKs) with zero offline folder collisions/package problems; 15 shared `.car` and 15 `.cas` basenames plus missing global metadata leave UI/runtime selection open (`f1-cross-title-20261230.couga4xi/`). | 17 `.hdv`→`.hdc`; batch family 11,365 `.mts` (90,419/90,419 total; 0 skipped). |
| F1 2002 | 4 - 17/17 layouts (16,180 converted, 0 failed, 23,325 written); `.mts` members renamed `.gmt`, TRK MeshFile `.gmt`, materials emitted; audit 0 missing | 4 - latest full batch: **14 roots/29 cars, 5,168 meshes, 8,274 members**, 0 errors/invalid/audit problems/failed/unresolved refs, 14/14 source comparisons (0 differences); 14 remaining AUD warnings, with SP target-body warnings cleared (`f1_sp_target_bodies_20261230/f12002.json`). Arrows + School_Arrows slice verifies 5 cars and same-stem `Normal=`/gear closure. The same private two-title install is structurally clean for 58 cars/two tracks; Hungary strict closure is 425/425 GMTs and 1,565/1,565 active refs, while duplicate descriptor basenames and metadata/runtime gates remain open (`f1-cross-title-20261230.couga4xi/`). | 13,100 MTS members; embedded MTS materials emitted (template fallback). |
| F1 Challenge 99-02 | 4 - **67/67 RAR-overlay layouts (17 locations)**: 431 archives, 43,129 converted/44,778 copied/87,907 written, 67 TRK/AIW/GDB/CAM/CIN, 72,723 AIW waypoints, 37,630 TRK mesh refs, 67/67 audit-clean/0 problems (417.45 s; 1 advisory material warning; `f1c_track_config_overlay_20261216.json`); 14,834 MTS family decoded | 4 partial - latest full batch: **44 roots/88 cars, 5,154 meshes, 18,174 members, 352 textures**, 0 errors/invalid/audit problems/failed/unresolved refs, 44/44 source comparisons (0 differences); 88 physics warnings, 21 gear-order warnings. Proof-gated source-material aliases to uniquely mounted `BRIDGESTONE.BMP` and `LCD.BMP` lift full selected-CAS resolution from 7,814 to **8,284/12,172** active image refs across 6,600/6,600 parsed GMT occurrences. The remaining 3,888 `RMBLA.DDS` slots lack this exact source-image proof. No selected image ambiguity; offline material closure remains partial (`f1c-source-stem.X4qek2/audit-summary.json`; earlier census `f1c-selected-material.V0lWfb/aggregate.json`) | Source configs and track SCN/AIW/GDB/CAM/CIN live in `F1C/main.dmp` RAR; embedded MTS materials parsed/emitted. |
| NASCAR Thunder 2003 | 4 - 60/60 layouts v3: 25,968 converted, 0 failed, 56,692 written; `.mts`→`.gmt`; audit 0 missing (2 source-side AIW bitfield warnings) | 4 partial - **70/70 loose `.veh` descriptors package-validated**: fresh regular `Vehicles/` batch 5 roots/69 cars, 1,163 meshes, 2,455 members, 0 errors/invalid/audit problems/failed/unresolved refs, 5/5 source comparisons. Full selected-CAS audit parses 189/189 unambiguous GMT occurrences and resolves 357/357 active image refs; four roots retain six ambiguous selected mesh occurrences, while PaceCar passes strict closure. Separately archived `Options/Earnhardt3` package (237 meshes/363 members) audits 44/44 parsed unambiguous GMTs and 82/83 image refs under the direct CAS-directory lookup rule: `RAINGLOW.TGA` exists in its parent package directory, so target lookup is unproven. Main batch has 10 physics warnings; option SFX has 8 absent optional AUD keys. Evidence `nt2003-selected-material.i9QP4S/aggregate.json` and `nt2003_options_earnhardt3_20261227/report.json`. | `.hdv`→`.hdc` 70/70 including option; fixed multi-token/no-space CAS `.mts` rewrite. |
| NASCAR Thunder 2004 | 4 - **37/37 RAR-overlay event layouts (24 locations)**: 172 archives, 19,079 converted/10,146 copied/29,225 written, 37 TRK/AIW/GDB/CAM/CIN, 34,322 AIW waypoints, 17,701 TRK mesh refs, 37/37 audit-clean/0 problems; 2 advisory material warnings (`nt2004_track_config_overlay_20261216.json`) | 4 partial - latest full batch: **68 roots/68 cars, 9,540 meshes, 18,279 members, 1,058 textures**, 0 errors/invalid/audit problems/failed/unresolved refs, 68/68 source comparisons (0 differences); 68 physics warnings (`nt2004_post_hdc_fix_20261227.json`). Fresh 68/68-root selected-CAS sweep: 3,560/3,560 unambiguous selected GMT occurrences parse and 7,399/7,399 active image refs resolve after provenance-gated stock-template `RMBLA.DDS` packaging in every car; structure and source comparisons match the prior full batch. Another 1,007 differing same-name selected GMT occurrences remain unproven, so strict closure, runtime and source-image fidelity are not promoted (`nt2004-full-sweep.P6kJmr/aggregate.json`). | 81 `.skn` skins parse; source `.veh/.hdv/.ini/.gen/.tbc` and event SCN/GDB/CIN + location AIW/CAM live in `NT2004/main.dmp` RAR. |
| NASCAR SimRacing | 4 - 125/125 layouts v3: 120,939 converted, 0 failed, 167,295 written; `.mts`→`.gmt`; audit 0 missing; MTS batch 90,419/90,419 | 4 - **4 roots/181 cars, 740 meshes, 4,439 members, 1,529 textures**, 0 conversion errors/failed meshes/stale MAS/unresolved meshes. Three roots passed package preflight; the 2004 NNS PaceCar's two CTS HDC/AUD refs resolve uniquely in the verified combined CTS+NNS install (85 cars/502 files/217,760,467 bytes; zero install problems). Full GMT audit found 0 driver-arm bump/mask refs across 588 parsed GMTs. | Fixed multi-token/no-space CAS `.mts` rewrite, loose `.mts` conversion, cross-dir `Graphics=` path; MTS 4.20 skinned vertex/bone decoding added 2026-12-13. |

## Selected-car material closure pilots (2026-12-30, offline)

An opt-in, per-CAR/CAS mounted audit now separates selected GMTs from all GMTs
in selected mounts. The corrected Sports Car GT 56-car control parses 56/56
selected GMTs and resolves 779/779 selected active image slots; its distinct
mounted-archive inventory parses 336/336 GMTs and resolves 3,417/3,417 slots.
The retained Race 07 BMW 320si 2008 package has 14 selected cars sharing one
CAS: 76/76 selected GMTs and 358/358 active image slots resolve. Six stock
`MATH` non-image fields are reported separately. All 42 same-name loose and
archived assets are byte-identical; that supports content equivalence, while
client lookup precedence and source fidelity remain unverified. The default
five-GMT sampled report is unchanged. Evidence:
`../gtr2-project-archive/conversion-reports/vehicles/full-car-material-20261230.ynl4jdtf/`.
These pilots do not promote either family or add runtime acceptance.

## F1 2001/2002 selected-car material census (2026-12-30, offline)

Read-only full selected-CAS audits completed all 14 retained roots and 29
cars per title, with exact input hashes unchanged. F1 2001 parses
1,263/1,263 selected GMT occurrences and resolves 4,469/4,524 active image
slots; F1 2002 parses 1,332/1,332 and resolves 3,366/3,421. Eleven of
14 roots per title have full selected-CAS image closure. The 55 ambiguous
slots/title are FIA `TREAD.BMP` (32) and School `BLACK.BMP` (16+7): each
basename has two different source candidates in CAS-mounted CMAPS and TEAM
archives, and loader precedence is unverified. No selected slot is missing
or unsupported. Separate CAS×mounted inventories parse 11,583/11,583 and
10,760/10,760 GMT occurrences and resolve 24,792/24,897 and
21,288/21,393 active images; Benetton 2001/Renault 2002 have two
inventory-only `BENBODY.BMP` misses each in unselected pit meshes.
Structural Level 4 car maturity and runtime status remain unchanged.
Evidence: `../gtr2-project-archive/conversion-reports/vehicles/f1-selected-material-20261230.3Lospp/`.

## AMS Opala selected-car material census (2026-12-30, offline)

A registered audit of the retained corrected 26-car/three-CAS/six-archive
Opala package parsed 324 unambiguous selected GMT occurrences; 114 other
selected mesh references share 20 names with different payloads in two
mounted archives, so the full selected GMT denominator remains unresolved.
Among the 324 parsed selected GMTs, 1,989/2,310 active image slots resolve;
240 request four tire-state TGA names absent from Opala's three source MAS
tables and the scanned target GTR2 archives, while 81 have competing
mounted payloads. The separate CAS×mounted inventory parses 570 GMTs
and resolves 3,645/4,482 active images. Exact source/package hashes stayed
unchanged. F_Vee and Kart carry different same-name tire images, but no
Opala CAS mount establishes their use. This is partial offline closure;
the prior representative Opala Wine load/render/telemetry result does not
establish every asset's lookup or fidelity. Evidence:
`../gtr2-project-archive/conversion-reports/vehicles/ams-opala-selected-material-20261230.dgxu6N/`.

## SCE StockV8 selected-car material census (2026-12-30, offline)

A registered full audit of the retained 34-car/15-CAS/five-archive package
parsed 1,830/1,830 selected GMT occurrences. Of 14,751 active image-suffixed
slots, 14,706 resolve and 45 `MIRROR.BMP` slots have two different mounted,
source-authentic payloads; none is missing. Another 90 active fields use the
extensionless `stock_night_rearlight` name and remain unsupported by the
auditor. Source maps contain an exact-stem DDS and numbered animation frames,
but lookup semantics are unverified. The separate CAS×mounted inventory parses
2,895/2,895 GMT occurrences and resolves 23,925/23,970 image-suffixed slots,
with the same 45 mirror ambiguities and 90 extensionless fields. Exact
package/source hashes stayed unchanged. The earlier five-GMT sample was clean,
and a representative Wine load/render/telemetry pass remains valid; neither
establishes complete material or title-wide fidelity coverage. Evidence:
`../gtr2-project-archive/conversion-reports/vehicles/sce-stockv8-selected-material-20261230.0ex3d9/`.

## Game Stock Car StockV8 selected-car material census (2026-12-30, offline)

A fresh 34-car package has zero structural audit problems. Its three selected
CAS files reference 186/186 parsable GMT occurrences and resolve
2,373/2,403 active image slots, with zero image ambiguities. The 30 missing
slots request `CLEARLED.TGA` (6), `F309_WHEEL_B.DDS` (12), or
`F309_WHEEL_B_S.DDS` (12). All three names are absent from the nine readable
source vehicle MAS tables and loose files under `GameData/Vehicles`. The
distinct mounted inventory parses 306/306 GMTs and resolves 4,137/4,167
active slots, with the same misses. Source hashes stayed unchanged. This is
partial offline material closure; the existing representative Wine evidence
and Level 4 car packaging status are separate. Evidence:
`../gtr2-project-archive/conversion-reports/vehicles/
gsc-stockv8-selected-material-20261230.eOanZH/`.

## TC 2000 selected-car material census (2026-12-30, offline)

A fresh `TC2000_2009` one-root rebuild produced 36 cars, 277 meshes, 685
archive members and 11 CAS files with zero structural package problems.
The first full audit parsed 365/365 selected GMT occurrences and resolved
2,938/4,527 active image slots. A source/output byte comparison showed
that the audit parser, rather than the converter, constructed the
`f3_rtec_bar.tga0.tga` name from a field whose complete pre-NUL image is
`F3_RTEC_BAR.TGA`. A guarded parser correction passed the normal tier
(900/900, three optional skips). A rerun against the unchanged package
resolves 4,027/4,527 selected slots: all 1,089 false-name misses are
gone, while 500 slots retain different mounted `car_cube.dds` or
`mirror.bmp` candidates. The distinct mounted inventory parses
2,849/2,849 GMTs and resolves 28,985/34,045 image slots, with zero
missing and 5,060 ambiguous. Source and output hashes stayed unchanged.
This is partial offline material closure; Level 4 packaging and any
representative runtime evidence remain separate. Evidence:
`../gtr2-project-archive/conversion-reports/vehicles/
tc2000-selected-material-20261230.Qyl20n/` and
`../gtr2-project-archive/conversion-reports/vehicles/
tc2000-parser-audit-20261230.9ide2m/`.

## RaceRoom The Game 2 selected-car material census (2026-12-30, offline)

Fresh serial builds of all six car roots match the archived 102-car,
459-mesh, 1,239-member structural baseline with zero package errors.
The BMW 320si pilot and five-root expansion parse 411/411 selected GMT
occurrences and resolve 2,175/2,177 active image slots across the
selected CAS paths. Five roots have full selected and mounted-inventory
closure; FormulaRR's two selected misses request
`EXTHELMET_F3000.DDS`, absent by exact basename from both complete
RaceRoom product trees and stock GTR2 GameData. Its distinct mounted inventory
has four misses. Across all roots, the mounted inventory parses 482/482
GMTs and resolves 2,471/2,475 active slots. BMW's Solidvisor and Zanardi
alternate CASs are unselected, so they are outside the selected count.
Source manifests stayed unchanged. This is offline material coverage,
without broader runtime or source-image fidelity acceptance. Evidence:
`../gtr2-project-archive/conversion-reports/vehicles/
raceroom2-bmw320si-selected-material-20261230.b1o27_6t/` and
`../gtr2-project-archive/conversion-reports/vehicles/
raceroom2-five-root-selected-material-20261230.fh1h7gkx/` and
`../gtr2-project-archive/conversion-reports/vehicles/
rr-texture-provenance-20261230.27_4x4oq/`.

## F1 Challenge 99–02 Albert Park material pilot (2026-12-30, offline)

A fresh `Australia/1999_Albert_Park` package is structurally and
metadata clean, with seven output GTR archives and 1,453 written members.
The full package-wide audit parses 745/745 referenced GMTs plus ten stock
sky meshes and resolves 2,570/2,570 active image refs with zero unproven
shader stages. A separate strict selected-TRK mount audit parses 720/720
unambiguous GMTs and resolves 2,370/2,370 active refs in that subset,
but withholds 25 same-basename GMT collisions with differing mounted
payloads. The package-wide result therefore does not prove complete
strict mounted closure or runtime fidelity. Source/config hashes stayed
unchanged. Current TRK/AIW counts differ from the older batch under
documented skybox/sentinel transforms; no historical output byte
comparison was made. Evidence: `../gtr2-project-archive/conversion-reports/
tracks/f1c-albert-full-material-20261230.HkOIJ0/`.

Eight further geographically stratified F1C layouts are also clean on
the package-wide gate: 5,044/5,044 referenced GMTs parsed and
16,174/16,174 active refs resolved, with zero unproven stages.
Their separate strict mounted audits parse 4,834/4,834 GMTs and
resolve 14,895/14,895 active refs in the unambiguous subset, but
withhold 210 duplicate-GMT name occurrences across all eight layouts.
Together with Albert Park, **9/67 layouts** had measured package-wide
material closure at that checkpoint; none had proven complete strict
mounted closure.
Per-layout and aggregate reports:
`../gtr2-project-archive/conversion-reports/tracks/
f1c-eight-full-material-20261230.D1GBE4cE/`.

The subsequent 58-layout remainder completed within its registered
serial limits. Across **all 67 F1C layouts**, 37,094/37,094 referenced
GMT occurrences parse and 122,445/122,449 active image-reference
occurrences resolve package-wide. **63/67 layouts** have full
package-wide closure. The four misses are one `GRASS.BMP` reference
in `JAPAN.gtr:SIDA49.gmt` for each Suzuka 1999–2002 layout. A
separate strict selected-mount audit has **6/67** fully clean layouts;
its unambiguous subset parses 36,154/36,154 GMT occurrences and
resolves 116,820/116,824 active refs, but withholds 940 same-basename
GMT collision occurrences. These are repeated layout occurrences, not
distinct physical assets. Package-wide availability, strict mounted
selection, runtime playability and fidelity remain separate claims.
Evidence: `../gtr2-project-archive/conversion-reports/tracks/
f1c-fiftyeight-full-material-20261230.JxQtfRoZ/`.

An exact-name provenance check found no `GRASS.BMP` in Suzuka's
mounted F1C source archives or stock GTR2 GameData. F1C has two
unmounted, differing same-name images in Belgium and Brazil; no
source-backed Japan alias is established. The four misses remain
explicit source-data gaps for this corpus.

## RaceRoom The Game selected-car material census (2026-12-30, offline)

A fresh serial build of all three RaceRoom1 car roots matches the 38-car,
192-mesh, 512-member structural baseline with zero package errors.
The full selected-CAS audit parses 167/167 GMT occurrences and resolves
785/884 active image refs. Camaro_Race is complete (357/357); FormulaRR
has two `EXTHELMET_F3000.DDS` misses (307/309), matching the name of
RaceRoom2's independently measured residual; SafetyCar has 97 missing
slots across six `C30_*` DDS names (121/218). The aggregate distinct
mounted inventory parses 203/203 GMTs and resolves 956/1,058 refs.
None of the seven exact missing image basenames appears in the full
6,756-file RaceRoom1 product, the 15,163-file RaceRoom2 product or
stock GTR2 GameData's 623 readable GTR tables. Both source and output
manifests are unchanged. This is partial offline material closure;
runtime, fidelity and semantic substitutes remain separate. Evidence:
`../gtr2-project-archive/conversion-reports/vehicles/
raceroom1-three-root-selected-material-20261230.v2ydr8ns/` and
`../gtr2-project-archive/conversion-reports/vehicles/
rr-texture-provenance-20261230.27_4x4oq/`.

## NT2004 Aarons99 selected-car material pilot (2026-12-30, offline)

A fresh one-car Chevy/Aarons99 conversion using the registered `main.dmp`
overlay generated one structurally clean car, 141 GMTs and 268 archive members
with zero audit problems. Unlike the older five-GMT sample, its full selected
CAS audit finds 53 unambiguous referenced GMT occurrences parsed and 15 other
mesh references with two different mounted source candidates across four
names. Among the 53 parsed GMTs, 94/110 active image slots resolve; all 16
missing slots request `RMBLA.DDS` in `cdb.gtr` TL* meshes. The separate
CAS×mounted inventory parses 141/141 GMTs and resolves 341/359 active image
slots. These counts establish partial offline coverage only; they do not
reclassify the prior representative Wine Level 5 pass or prove which source
mesh wins. Evidence: `../gtr2-project-archive/conversion-reports/vehicles/
nt2004-aarons99-full-material-20261230.a0KGm4/`.

## F1 2002 Ferrari + Hungary pair attempt (2026-12-30)

Fresh offline Ferrari package: 2/2 cars, 370 converted GMTs, 0 audit problems;
fresh Hungary: 665 converted GMTs, 425/425 referenced GMTs parsed and
1,565/1,565 active texture refs resolved. A one-shot Wine 11.22 pair smoke
failed in `Options::Setup` at static `0x4bfa20` (one minidump) **before**
selected car/track initialization. There is no F1 2002 converted-car or
converted-pair Level 5 result; the earlier Hungary stock-car PASS remains
separate. The ARMS/CATSTEER similarity to F1 2001 led to a controlled
discriminator below. Evidence: `conversion-reports/install/
f12002_pair_20261230/` and `runtime-evidence/
f12002-ferrari-hungary-20261230.BdNBZC/` in the sibling archive.

A separate private **CAS-only diagnostic** renamed `ARMS` to `F1_ARMS`.
It advanced into `Game::Init`, loaded the Ferrari CAS and generated a
366,245-byte Hungary HAT, then crashed at static `0x44b748` in
`DynMan::Restart` before `PlayerFile::Restart`. The original CAS was restored;
the diagnostic neither promotes the converter nor establishes a Level 5
pair pass. Stock-PE lookup evidence links the new null to source-absent
`fuel_tank` physics body. Evidence: `runtime-evidence/
f12002-arms-cas-diagnostic-20261230.t0gcj29c/`.

The private **SP-only diagnostic** added the two stock target body records
while holding the diagnostic CAS and other selected content fixed. It
advanced past `DynMan::Restart` to `PlayerFile::Restart`, built the same
Hungary HAT, and rendered a 98.92% nonblack monitor, then crashed at the
separate static `0x51d61f` monitor-slot site before a drive view. Normal
CAS/SP bytes were restored. This supports a bounded PM→SP target-body
compatibility change, but still supplies no Level 5 converted pair PASS.
Evidence: `runtime-evidence/
f12002-sp-target-bodies-diagnostic-20261230.qnqgde6h/`.

## Level 5 pair qualification — Volvo S60 + Gothenburg (2026-12-27)

| Pair | Result | Evidence |
|---|---|---|
| Volvo S60 Concept Race #00003 + converted Gothenburg | **PASS** | Registered one-attempt pair smoke: `PlayerFile::Restart`, zero minidumps/CUBE errors, 99.88% nonblack drive render, live Volvo S60 Concept Race telemetry, fresh 266,985-byte HAT. Trace also reports `No pit-spot assigned`; this is not a Level 5 failure, but pit/full-lap behavior remains unproven. | `runtime-evidence/volvo-gothenburg-volvo-car-pair-20261227/attempt1/` |

The Volvo car and Gothenburg track had previously passed separate Level 5
smokes with different counterparts. This pair result qualifies only this exact
car/track package combination for a separately registered Level 6 attempt; no
lap was attempted in this registration. Wine 11.22 + DXVK on NVIDIA `:82`;
not native-Windows acceptance. Full package hashes and criteria are in
`runtime-evidence/volvo-gothenburg-volvo-car-pair-20261227/preregistration.json`.
One Level 6 attempt is now preregistered (600 s driver budget, no retries), but
it remains unspent: an unrelated GTR2 runtime was already active on the shared
host, so the one-at-a-time launch rule deferred execution. Reconsider when no
other GTR2 runtime is active; registration and evidence are in
`runtime-evidence/volvo-gothenburg-volvo-car-pair-20261227/preregistration_level6.json`.

## Level 6 lap qualification — Top Race Cabalen (2026-12-27)

Both registered runs used the clean Cabalen package that passed Level 5,
Wine 11.22 + DXVK on NVIDIA `:82`, and the Level 5 gate passed again in each
run (fresh 2,270,517-byte HAT, rendered drive, zero minidumps/CUBE errors).
The first two registrations were setup aborts before driver input (PLR preset
mismatch; then a driver display mismatch) and are not lap outcomes. The two
valid lap registrations each fail Level 6:

| Pair | Level 5 | Level 6 result | Evidence |
|---|---|---|---|
| Cabalen + converted GTR1 NGT Ferrari #068 ARCADE | PASS | FAIL: stalled in box at `(-474.1,-27.5)` after two bounded UNSTICKs; no merge/main movement. 0 minidumps, `FROZEN_EVENTS=0`, `UNRESOLVED=0`. | `runtime-evidence/toprace-cabalen-full-lap-20261227/attempt3/` |
| Cabalen + stock GTR2 NGT Ferrari 360 Modena #03052 | PASS | FAIL: driver reached main, then its corridor check failed at waypoint 486, `t=161.4s`, `lat=10.63m`, half-width `3.83m`, margin `2m`; no `LAP COMPLETE`. 0 minidumps/CUBE errors, `FROZEN_EVENTS=0`, `UNRESOLVED=0`. | `runtime-evidence/toprace-cabalen-full-lap-20261227/attempt4/` |

Neither result establishes a missing track asset or general track impossibility;
the converted-car stall is box/car-specific, and the stock-car result is a
driver-corridor failure. Do not retry these pairs under the spent registrations.
Runtime evidence is Wine evidence, not native-Windows acceptance. Full
registration ledger: `runtime-evidence/toprace-cabalen-full-lap-20261227/attempt_ledger.json`.

## Level 6 lap qualification — Volvo S60 + Gothenburg (2026-12-27)

The exact Volvo S60 #00003 + Gothenburg pair passed its Level 5 gate in both
registrations. Registration 1 was a setup abort before driver input because
the PLR preset values disagreed with the harness; it is closed and not retried.
Registration 2 used the corrected preset and ran the driver once:

| Pair | Level 5 | Level 6 result | Evidence |
|---|---|---|---|
| Volvo S60 Concept Race #00003 + converted Gothenburg | PASS | FAIL: driver stalled in the box at `(-200.0,222.1)` after one bounded UNSTICK; no movement/merge. `FROZEN_EVENTS=0`, `UNRESOLVED=0`, 0 minidumps/CUBE errors, no `LAP COMPLETE`. | `runtime-evidence/volvo-gothenburg-volvo-car-pair-20261227/attempt_level6_v2/` |

The Level 5 trace warned `No pit-spot assigned`. Static input evidence shows
empty `PitGroup` for Volvo #00003, while Gothenburg GDB has no matching group;
this is consistent with the stall but does not prove the runtime cause. The
single attempt for registration 2 is spent; do not retry this pair. The earlier
setup abort and fresh registration are detailed in the archive ledger. Wine
evidence only, not native-Windows acceptance.

A distinct stock Ferrari 360 #03052 + Gothenburg pair passed Level 5 and was
run once under its own Level 6 registration. It failed at the box too: stall
at `(-213.2,218.5)` after one bounded UNSTICK, no merge/main movement,
`FROZEN_EVENTS=0`, `UNRESOLVED=0`, zero minidumps/CUBE errors. Its trace also
warned `No pit-spot assigned` despite `PitGroup=JMB360`. Together with the
Volvo stall, this suggests a shared Gothenburg box/driver issue more than a
Volvo-only problem, but does not identify whether the cause is track AIW/GDB or
controller behavior. No retry for either pair. Evidence:
`runtime-evidence/stock-ferrari-gothenburg-level6-20261227/attempt1/` and
`preregistration.json`.

Another distinct candidate, Volvo S60 #00003 + stock Anderstorp, completed a
registered Level 6 attempt and **PASSed**: `LAP COMPLETE 0->1` at driver t=289.5
s; 0 frozen/unresolved events, minidumps, or CUBE errors. The run lasted 338.5 s
including load and screenshots; fresh 1,896,710-byte HAT and 99.99% nonblack
drive view. Driver CSV/stdout recorded Volvo telemetry; runtime summary's
telemetry field itself is null. Evidence:
`runtime-evidence/volvo-anderstorp-level6-20261227/attempt1/`; preregistration:
`runtime-evidence/volvo-anderstorp-level6-20261227/preregistration.json`.

## Level 6 lap qualification — Reiza converted pairs (2026-12-29)

Both pairs were independently registered with exact retained package hashes,
historical PLR driving preset, full-copy Wine 11.22/DXVK/NVIDIA sandbox,
and a 600 s driver limit. Each passed the Level 5 gate again but stopped
before any lap movement:

| Converted pair | Level 5 | Level 6 result | Evidence |
|---|---|---|---|
| AMS Velopark/Velopark1.AIW + Opala Rafael Ribeiro #19 | PASS: Restart, 96.98% nonblack drive, fresh 1,793,143-byte HAT, zero dumps/CUBE errors | FAIL at first gear: idle 1,010 rpm → 277 rpm; eight restart attempts remained 0–11 rpm; box stall, zero speed, no lap. `FROZEN_EVENTS=0`, `UNRESOLVED=0`. | `runtime-evidence/ams-velopark-opala-level6-20261229/run1/` |
| SCE Goiania + StockV8 Diego Nunes #70 | PASS: Restart, 84.6% nonblack drive, fresh 3,118,445-byte HAT, zero dumps/CUBE errors | FAIL at first gear: idle 866 rpm → 117 rpm; neutral restarts reached 4,032 rpm, but the box stall guard stopped after one UNSTICK, zero speed, no lap. `FROZEN_EVENTS=0`, `UNRESOLVED=0`. | `runtime-evidence/sce-goiania-stockv8-level6-20261229/run1/` |

The common first-gear transition makes the generic launch routine a concrete
investigation target; it does not establish a physics-converter defect or a
bad AIW route. SCE's `Bad engine launch range` trace warning was also in its
earlier Level 5 pass. A separate short AMS neutral/gear telemetry probe is
registered in `docs/current-mission.md`. These are Wine results; native-Windows
playability and source fidelity remain unverified.

## GTR1 Ferrari_550 short launch probe (2026-12-30)

The freshly converted `022_ARC_GT_F550.car` on stock Anderstorp passed the
Wine Level 5 load/render gate again: `PlayerFile::Restart`, 32.86% nonblack
drive image, selected Ferrari CAS, and zero CUBE errors or minidumps. Neutral
telemetry read 1,677 rpm; first gear held under full clutch. The registered
short probe did **not** reach its >3 m controlled-motion criterion: release
ended after eight seconds at about 0.15 m drift, with minimum measured clutch
0.875. Its RPM feedback and measured-throttle guard allowed only 1.055 s of
release progress (22/160 samples with both throttle commanded and measured
on). Thus the run did not test a substantially engaged clutch or qualify
Level 6. The runner's disk copy changed after registered-hash preflight;
the exact executed bytes were reconstructed in `run_launch_probe_executed.py`
and independently matched the preregistered SHA-256. Evidence:
`runtime-evidence/gtr1-f550-launch-probe-20261230/run1/` and its sibling
`preregistration.json`/`preflight.json`. This is Wine evidence only.

## Stock Car Extreme Interlagos1 full material audit (2026-12-30)

The fresh embedded-scene build wrote 4,125/4,125 archive members across 11
mounts with zero conversion failures; the 1,493 unique TRK mesh references,
AIW and GDB passed structural audit. All **1,483/1,483** referenced package
GMTs parsed. Active textures resolved **11,717/11,751**; the 34 remaining
slots are `FENCEPOLE_S.DDS` (1) and `RMBLA_S.DDS` (33). Five shader names
remain unproven and 240 stage-sequence diagnostics remain, so this layout
adds a measured SCE full-audit denominator but remains **material review**.
The two fewer unique mesh names versus the older N28 report are explained
by subsequent X-marker stripping (`xsector1.gmt`, `xsector2.gmt`); source
hashes were unchanged. Evidence:
`conversion-reports/tracks/sce_interlagos1_full_material_20261230/`.
This offline result does not change SCE's runtime or fidelity maturity.

## GTR1 track residual provenance (2026-12-30)

A read-only selected-mount inventory reconciled all **6,456/6,456**
unresolved package-union active texture slot occurrences across 14 GTR1
location roots. None has an exact-name image member in its selected source
TRK mounts. For nine roots, 3,945 slots are also absent in the checked
stock shared mounts; the five earlier roots' 2,511 slots have **unverified
stock-shared availability** because their retained output-mount lists are
missing. Different-extension same-stem source table entries exist for
5,880 slots but do not establish material-role equivalence. Spa's five
variants have no variant-dependent exact-name result. This excludes a
simple exact-name source carryover fix, while the 1,442 divergent duplicate
GMT per-TRK occurrences and source secondary texture roles remain separate
unknowns. See
`conversion-reports/tracks/gtr1_residual_provenance_survey_20261230/`.
No GTR1 runtime/fidelity or track-level promotion follows.

## Declared simulators without a local corpus

The declared scope list (`knowledge/topics/simulator-inventory.md`) is reconciled against
the corpora actually present under `../isimotor/`. No local corpus exists for: **ARCA Sim
Racing**, **Simulador Turismo Carretera**, **STC 2012** and **rFactor 2**; the Race 07
family is covered as present via `Race07Complete` (standalone Race – The WTCC Game / GTR
Evolution / STCC / Race On are not separate local corpora). **Formula Truck 2013** became
present on 2026-12-17 as `FormulaTruck2013/` and is recorded above at Level 1 source
inventory only (no conversion/runtime claims). Missing titles remain unmeasured rather
than failed; any future corpus addition needs the same inventory first. The per-title
reconciliation table, alias mapping and missing-corpus intake checklists live in
`docs/simulator-coverage.md` (guarded by `tests/test_simulator_coverage.py`).

## Shared blockers

- **Runtime acceptance (Levels 5–6)**: standalone Vulkan-enabled Wine 11.22
  (`~/wine-11.22-vulkan`) + DXVK restores local user-mode runtime validation
  (15/15 probes; stock control, stage-16 drive, converted-car cell 2
  visual/drive without binary patch, converted-track cell 1 telemetry).
  Native-Windows acceptance remains a separate reference status; converted
  track 3D frame black-frame residual is N35 (`docs/negative-results-index.md`
  §11). The historical `win32u`/GDI `null+0x36E` text above described older
  Wine/UMU-Proton configurations (see `knowledge/topics/runtime-wine.md`,
  `docs/runtime-fault-debugging.md`, `docs/wine-runtime-bootstrap.md`).
- ~~**CUBE MTS 4.20 / skinned geometry**~~ **RESOLVED 2026-12-13**: positions are in the
  vertex buffer; skinned vertices carry weights and bone indices plus a bind-matrix bone
  table. 200/200 sampled MTS convert in every corpus.
- **Binary `.hdv` variant** (`gMb1.002f`): payload has random-like entropy, no zlib, no
  single-byte XOR key.
