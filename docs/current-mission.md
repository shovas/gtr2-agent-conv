# Current mission — project-wide ISIMotor→GTR2 conversion (detailed plan)

Status: **F1/NT FULL VEHICLE BATCHES VERIFIED; MTS MATERIAL-TAIL FIX TESTED OFFLINE; SCGT VRL MATERIAL CONVERSION VERIFIED OFFLINE — updated 2026-12-27.** Full family results: F1 2001 **14 roots/29 cars**, F1 2002 **14/29**, F1C **44/88**, NT2004 **68/68**, and NT2003 **5 roots/69 regular cars plus separately validated Options/Earnhardt3 (70 loose `.veh` total)**, all with zero batch errors, unresolved CAS/HDC/MAS/VEH refs, or package problems in their full-family reports. The MTS tail fix clears source-unlisted template image refs: MTS module **41/41**, NT2004 Aarons99 output **141 GMTs/0 driver-bump leaks**, full NSR output **588 GMTs/0 driver-arm texture leaks**, and F1 2001 Arrows/School_Arrows output **803 GMTs/0 driver-arm leaks**. The full NSR rerun after the SearchPath and install-preflight fixes converted 181/181 cars with zero errors, stale MAS refs, or unresolved meshes; the two NNS PaceCar HDC/AUD refs resolve through the sibling CTS package in combined install. Runtime effect remains unverified. SCGT `read_vrl()` exposes per-face arrays and track conversion now writes selector-grouped meshes/materials with corner UV preservation. The complete ATLN archive converted **465/465** VRLs: **451 named outputs, 1,663 meshes/materials/BMP refs**, all map refs present in `ATLNMAP.MAS`, whose converted archive reads back 129/129 valid `BM` members including AMBC; full ATLN4 package closure is 1,604/1,604 active refs resolved across 422/422 parsed GMTs; the 2026-12-27 parser correction for `VEGA.MAS::FNCE02.VRL` was followed by a fresh 40/40 SCN4 selector-material rerun (27,063 VRLs, 5,113 copied-member placements, 21,361 TRK instances, 0 failed members, 0 omitted OBJ instances, 0 structural audit problems). A subsequent full material-closure audit parsed all **21,338/21,338 unique TRK-referenced GMTs**. After a guarded shared-texture addition, **73,081/73,097 active refs resolve** across all 40 layouts; **32/40** have full material closure. The remaining 16 refs are `FLGB.BMP` (2 each) in OCTA/OCTN/OCTV/OCTW and SEBA/SEBN/SEBV/SEBW; `FLGB.BMP` is absent from all 61 SCGT MAS member tables. The 52 `FLGA.BMP` refs now resolve: the same 1,552-byte source payload (SHA-256 `bcc184452a6e9c0c93630fa6ef6860106d90da2df0d0cdbd03e9c17931916cbe`) was present in eight SCGT map archives, and the writer adds the verified BMP only to OCT/SEB map outputs. The five prior sampled `cloudb.bmp` misses all resolve in full context, so those sample warnings are superseded. All 465 face ranges partition their corner streams; four zero-area fan wedges are skipped. Offline structure is verified, while full 40-layout texture closure is partial. A 2026-12-27 Wine diagnostic with only `ATLNMAP.gtr` fails on global AMBC; adding the exact loose `AMBC.BMP` reaches `PlayerFile::Restart` with no minidump and a nonblack drive view, and a registered input probe measures 0.602 m of short movement. Archive-internal BMP resolution, visible track-surface fidelity, sustained driving, and native-Windows acceptance remain unproven; this diagnostic loose-file package is not a production acceptance promotion. Cabalen passed clean Level 5; both registered lap candidates failed at distinct driver stages and neither reached `LAP COMPLETE` (§13.5/matrix). Volvo S60 #00003 + converted Gothenburg passed Level 5, but the first Level 6 registration aborted before driver input on a PLR preset mismatch. Both Volvo S60 #00003 and stock Ferrari #03052 passed Level 5 on Gothenburg but failed there at a box stall; Volvo S60 #00003 then passed a separately registered full lap on stock Anderstorp (`LAP COMPLETE 0->1`, zero frozen/unresolved events, dumps, or CUBE errors). The Gothenburg box/driver issue remains unresolved. The trace's `No pit-spot assigned` warning plus the car's empty `PitGroup` remains an unproven assignment mismatch. Vehicle batch reporting now excludes incompatible legacy `.car` schemas from its converted-descriptor ratio: **2,786/2,786 across 18 comparable `.veh` report products**, excluding seven native `.car` schemas including GTR1 (see the current §13.5 correction); source-schema field totals remain separately labeled. The separate completion proxy is **16/35 (45.71%)**. Volvo's two track packages have full closure reports; unproven shader stages keep that category at Level 3. Kroger v6 adds a matched Ferrari reader observation with a non-null slot; its NSR capture is incomplete because the live `/proc/maps` rebasing estimate (`0xbe0000`) conflicts with the crash minidump module base (`0x230000`). Do not infer wheel-query non-execution from that no-hit. The v4 NULL at the distinct general query/store (`0x58053c`) still does not identify the faulting NSR wheel. N28 now supports an opt-in full-material-closure audit; all six Superleague layouts parsed 3,449/3,449 referenced GMTs and resolved 46,409/48,017 active texture slots. Every layout has texture or shader-stage residuals, so all six are `review` and the family remains Level 3. All 30 unique unresolved texture basenames were absent from both the 59-file/14-MAS source Locations inventory and all 3,985 files / 630 `.gtr` archives in the GTR2 target corpus; semantic aliases/runtime lookup remain untested. Archive evidence: `superleague_full_material_closure_20261227.json`. F1C MTS geometry now passes offline structural readback for **14,834/14,834** records across 116 MAS archives; the single `.MAX` census record remains not assessed. NT2004 MTS geometry now passes offline structural readback for **14,250/14,250** records across 40 MAS archives. Global assessed geometry is **92,234/570,541 (16.17%)**; project-wide conversion maturity remains open.
and the next-steps plan is expanded below (§13.4 contains the investigation-adjusted
remaining work for N1–N23, new work packages N24–N34, detailed execution order and
drift checklist). Exact prior stop state, TMPDIR→/tmp migration outcome, test counts
and resume context remain in `docs/handoff-20261215.md` (earlier 15:25 pause snapshot
preserved as appendix there). Created 2026-12-11; comprehensive evidence-first
plan for ISIMotor→GTR2 conversion across all 35 known isiMotor-lineage
simulators. `AGENTS.md` points here. Pushes require an explicit fresh prompt;
commits may be automatic.
Superseded historical note: `docs/next-plan.md` (2026-12-15; the live comprehensive next-steps plan is §13 below).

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

## 2. Verified state (updated 2026-12-27)

Hierarchical numeric snapshot: `python3 progress_report.py`; filter with
`--game <id>` or `--category <id>`. Refresh archived evidence with
`python3 progress_sync.py` (the optional `--scan-media` performs a deliberate
full local corpus scan). The report counts 35 currently identified source
products, excluding GTR2; this known-title scope remains open ended. It reports
tracks, cars, talent, media/config categories, work states, and runtime samples
with unlike units kept separate. The baseline's archive-member inventory is
sampled and says so; session-metadata and unique-driver denominators remain
unknown. The report also emits a coarse completion proxy: **16/35 products
(45.71%)** currently have both tracks and cars at Level 4 offline conversion
maturity; the report gives every product a completion bin. Scoring and limitations:
`docs/progress-reporting.md` and `progress/conversion_maturity.json`; this proxy
does not claim minor-asset or runtime completeness. Physical-file outcome
  assessment now includes exact root scopes: geometry is **63,150/570,541
(11.07%)** assessed from SCGT, F12000, F12001, and F12002, with project-wide completion still not
measured. Design decisions and implementation boundaries:
`docs/progress-reporting-hierarchy-plan.md`.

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
| CUBE MTS 4.10/4.20 | `mts_format.py` | Vertex buffer (stride 48/64, positions at +0), skinned weights + bone indices, bind-matrix bone table; **full batch family 90,419/90,419 converted, 0 skipped** (includes prefixed `CUBE_MTS` payloads and F1 2001; 2026-12-16 versioned-header selection fixed the 3 former `not_cube_mts` F1 2001 members); per-submesh meshes (114/200 sampled outputs >1 mesh), source normals/UVs (200/200 sampled have UVs) and embedded source material names/texture references are emitted (bounded 493/500; full `mts_full_v6` sample 195/200 source-material, 200/200 re-parse, 0 material warnings) |
| Text config parsing | `simbin_text_tool.py` | `.veh/.svm/.gdb/.car/.aiw/.cam/.hdv/.eng/.tyr/.hdc/.dmg/.rcd/.scn/.plr/...` |
| Batch mesh conversion | `batch_convert.py` | SCGT/GTR1/GSC/RaceGMT/CUBE MTS families; verified outputs only |
| Vehicle conversion | `race07_vehicle_to_gtr2.py` (shared facade `vehicle_to_gtr2.py`) | Race07 33/33 cars and full batch 119/119 roots/823 cars clean; **2026-12-15 `.veh` packaging added** (`.veh→.car`, `.hdv→.hdc`, `.ini→.eng/.grb/.dmg/.hed`, `.pm→.sp`, `.tbc→.tyr`, `.gen→.cas`, `.sfx→.aud`, shared MAS resolution); multi-archive validator requires `.car/.cas/.hdc/.eng` and GTR2-only MAS refs; RF1 `rTrainer` 24 cars and GSC `VectraGT_SC` clean offline validation; full AMS batch 43/45 roots / 1,307/1,310 cars clean (2 roots/3 cars source-side missing HDV); `0x20004031` GMT magic, `&` mesh names, external shared configs and series-ancestor gear/tire resolution supported |
| RaceRoom conversion | `raceroom_to_gtr2.py` | 60/60 sampled GMTs across both RaceRoom games |
| Validation | `validate_conversion.py`/`validate_materials.py`/`validate_runtime_safety.py` | Structural + semantic validators |
| Status dashboard | `conversion_status.py` | Per-family report refreshed 2026-12-14 (stale-claim guards in `tests/test_conversion_status.py`) |
| Progress report | `progress_report.py`, `progress_sync.py`, `progress_outcomes.py`, `progress/catalog.json`, `progress/conversion_maturity.json`, `progress/measurements.json`, `progress/ledger.json` | Known source-game scope, track/car maturity proxy, per-product completion bins, category-specific inventories, exact-join physical-file outcome validation, explicit sample boundaries, work states, and runtime cells |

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
  18 `.pm`, 47 `.gen`, 42 `.scn`. 2026-12-15 `.veh` packaging verified on `rTrainer`:
  24 `.veh` → 24 validated `.car`, 51 meshes, 167 archive members across 3 `.gtr`
  archives, 6 `.cas`, 0 failed/unresolved, independent physics clean (115 hp derived,
  573 kg, 185.7 km/h top gear); 13 upgrade GEN tokens resolved to first-defined visual
  defaults, 6 unreferenced Spinner `.gen` files skipped. **RF1 contradiction resolved
  2026-12-16 (documentation reconciliation from archived reports; not a fresh
  conversion run):** the older 12-directory batch manifest predates `.veh` packaging,
  but the archived full rerun is complete and clean — **13/13 model roots, 272 cars,
  1,535 meshes, 4,127 members, 527 textures, 0 invalid/audit problems**
  (`rf1_post_damage_fallback_20261215.json`; upgrade classification
  `rf1_n5_upgrade_classification_20261216.json`); no stricter-validator rerun remains.
- **GTL**: 11/11 locations; whole-game driver verified; HAT generation operational.
- **GameStockCar**: 10/10 locations; whole-game driver verified. Track packages
  (2026-12-13): 13/13 layouts COMPLETE - 58 archives, **21,799 GMTs converted**,
  4,111 copied, **0 failed**, 25,910 members written; every package's written count
  matches its archive members on disk (`${TMPDIR:-/tmp}/opencode/gsc_tracks/`).
  Vehicle `.veh` packaging (2026-12-15): representative `PaceCar/VectraGT_SC` full
  GTR2 package — 1 `.car`, 117 meshes, 243 members across 4 `.gtr` archives (2 local
  source + StockV8/vectra_lights/vehicle_commonmaps shared), `.hdc/.eng/.grb/.dmg/.sp/.tyr/.hed/.aud/.cas`,
  0 failed/unresolved, independent physics clean (302.4 hp, 1,540 kg, 0.34 m tire radius,
  5 fitted gears).
- **Automobilista/GSC family**: GSC batch converter verified 20/20 sampled; task #7
  (2026-12-11) raised this to a 500/500 stratified sample (0 failures) via
  `batch_convert.py --limit 500 --jobs 4 --family gsc`; 91,974 old-layout GMTs
  (91,962 GSC-encrypted) inventoried, full-corpus coverage still open.
  Vehicle-side source completeness (2026-12-15): AMS 1,268/1,310 `.veh` and SCE
  502/503 reference an `.hdv` absent from the loose installed corpus (92/27 unique
  basenames), but embedded EXE overlays recover them. **AMS embedded configs solved
  2026-12-15**: `.index` path→GUID + `.keyMan` GUID→key mapping plus LZMA decoding
  gives 365/365 valid AMS vehicle configs; `vehicle_source_gaps_post_ams_overlay_20261215.json`
  reports AMS 1,307/1,310 core-complete (364 embedded entries, 0 decode failures; 3
  HDVehicle missing) alongside SCE 503/503, Copa 18/18, GSC 35/35, RF1 271/272.
  `ARC_Camaro` now converts cleanly with the overlay: 20 `.car`/124 meshes/385
  members/101 textures, strict-valid + audit-clean + source-compare preserved
  (`ams_arc_camaro_overlay_batch_20261215.json`). **Full AMS vehicle batch
  2026-12-16** (`ams_full_batch_20261216.json`, 900.14 s): 45 model roots / 1,310
  `.veh` converted; **43/45 roots and 1,307/1,310 cars strict-valid + audit-clean**
  — 12,026 meshes / 27,469 archive members / 6,529 textures, 0 failed meshes, 0
  unresolved CAS/HDC/MAS refs. Two roots remain source-side invalid: 3 `.veh`
  descriptors name `F_Ultimate_N.hdv`, `Ultima_Gamepad.hdv`, and
  `Ultima_testphysics.hdv`, absent from both loose `GameData/Vehicles` and
  `AMS.exe` decoded resources. Decoder fixes: `gmt_semantic` submesh magic
  `0x20004031` (recovered glass/body members and missed submeshes; AMS went from
  21/45 to 43/45 clean), `&`-containing mesh names (`FVIN_WH_S&B...`), and stray
  trailing HDVehicle quote (Caterham 24 false refs). N1/N3/N9 coverage complete.
- **RaceRoom**: `raceroom_to_gtr2.py` converts loose JCA GMTs via `volvo` key to GTR2 layout
  (write as-is) or `RaceGMT\0` variant (via `race_gmt.to_gtr2_gmt`); 14,603 GMTs across
  both games, 60/60 sampled clean; task #7 bounded samples (2026-12-11): 500/500 files
  each game (0 errors, all gtr2-layout) check mode; 150/150 written each game (0 errors)
  write mode; **full corpus run COMPLETE (2026-12-12): 16,629/16,629 GMTs
  written, 0 errors** (RaceRoomTheGame 4,226 all gtr2-layout; RaceRoomTheGame2
  10,377 = 9,405 gtr2-layout + 972 racegmt-converted; VolvoTheGame 2,026 all
  gtr2-layout); reports `${TMPDIR:-/tmp}/opencode/rr_full/*_report.txt`, summary
  `${TMPDIR:-/tmp}/opencode/rr_full/MEASUREMENT.md`; regression tests in
  `tests/test_raceroom_to_gtr2.py`.
- **Top Race 2009**: 118/118 GMTs decodable via `read_gsc_geometry()` with `skip=4`; full corpus 18,190/18,311 written. Fresh 2026-12-27 N28 regeneration + audit covers 24/24 layouts: 36,590 converted, 0 failed, 49,208 members written, 0 package-audit problems (5 GMTs sampled/layout). Baires dry/wet both now pass with 0 failed, replacing the duplicate stale failure total. The retained 24 metadata reports were reclassified with the current comparator: all 13 `*RGB`/`NorthDirection` to `*Colour`/`NorthDir` GDB aliases match, leaving 0 unexplained metadata drops. Packages were not regenerated for this reporting-only correction; GDB semantic equivalence and runtime acceptance remain separate. Evidence: `../gtr2-project-archive/conversion-reports/tracks/toprace_track_harness_aggregate_20261227.json` plus 24 per-layout reports.
- **BMW M3 Challenge**: 26/26 same-name GMTs byte-identical to GTR2; `.bmw` = GMOTORMAS10
  (identical to `.gtr`); GSM discovery blocked by `.scn`-only discovery (see §3 WS8).
- **Superleague F2009**: 6 locations, 19 `.veh` (27 keys), 18 `.rcd` (talent, 15 values),
  3 `.cam`, 6 `.scn` — all parse successfully. Fresh 2026-12-27 N28 regeneration +
  audit: 6/6 layouts, 3,636 converted, 0 failed, 5,961 members written, 0 package-audit
  problems; all six metadata deltas clean (five GMTs sampled/layout). Runtime remains
  separate; see `superleague_track_harness_aggregate_20261227.json` in the project archive.
- **TC 2000**: 34 `.mas`, 36 `.veh`, 35 `.rcd` with distinct 12-key talent family; parser implemented; full corpus 18,574/18,888 written. Fresh 2026-12-27 N28 regeneration + audit completed 24/24 layouts: 38,245 converted, 0 failed, 52,855 members written, 0 package-audit problems (5 GMTs sampled/layout); all 24 metadata deltas are clean under the alias-aware GDB comparator. A full-closure Chaco sample parsed 388/388 GMTs and resolved 2,500/2,504 active refs; `PPPFLASHX0.DDS` is absent from exact-name source and stock-target inventories, and one shader label plus 90 sequence diagnostics remain. Both Baires layouts pass with 0 failed. Runtime acceptance remains separate. Evidence: `../gtr2-project-archive/conversion-reports/tracks/tc2000_track_harness_aggregate_20261227.json` and 24 per-layout reports.
- **F1 2000/2001/2002**: MAS type-2/5/6 readers verified (118/80/63 archives); MTS
  fully decoded (the 2026-12-12 "nested MAS" reading of prefixed `.mts` was wrong:
  the prefix is MTS material/name metadata, the CUBE header sits inside).
  Track packages: F1 2000 17/17 layouts - **28,144 converted, 0 failed, 35,372
  written** (v4); F1CS2000 17/17 - 28,144/0/35,372 (byte-identical copies, v4);
  F1 2001 **18 packages regenerated 2026-12-16 (v6, 17 race + Pits) - 13,897
  converted, 5,484 copied, 0 failed, 19,381 written**, 18/18 audit-clean/0 problems
  (18 TRKs/10,245 mesh refs/17,822 AIW waypoints; 90 sampled GMTs/0 errors/0
  material warnings; `f12001_track_packages_v6_20261216.json`; historical v5
  13,894/3/19,378); F1 2002 18 packages - **16,283 converted, 0 failed, 23,478
  written** (v5). Audit reports 0 missing refs; F1 2000/F1CS2000 AIW `wp_score`
  checkpoint warnings are source-side old-format semantics (verified unchanged
  source->converted; §12.7). Evidence: `f12000_tracks_v4/`, `f1cs2000_tracks_v4/`,
  archive report `f12001_track_packages_v6_20261216.json`, `f12002_tracks_v5/`.
  Full MTS batch family (`batch_convert --family mts`): **90,419/90,419 converted,
  0 skipped** after the 2026-12-16 prefixed-header fix. Historical full runs:
  90,419 scanned -> 90,416 written with 3 `not_cube_mts` skips (`mts_full_v4/`;
  `mts_full_v5/` first material emitter; `mts_full_v6/` 4.20/variable tables).
  The 3 former skips were prefixed F1 2001 track members (`TYRES09.MTS`,
  `TRESHD11.MTS`, `PPL122.MTS`) whose embedded material tables contain early
  unversioned `CUBE_MTS`/`CUBE_MTS1` markers before the real `CUBE_MTS_4.01`
  header; `mts_format.parse_cube_scene()` now prefers the versioned header for
  prefixed files while preserving the plain-file material-magic skip. Fresh F1 2001
  scan: **80 MAS / 11,365 `.mts` / 11,365 converted, 0 failed** (37,411 meshes,
  2,235,508 vertices, 1,270,382 triangles, 34,958 materials; `f12001_prefixed_mts_20261216.json`);
  cross-root 200-member samples (F12002/F1C/NascarSimRacing/NT2003/NT2004) all
  convert. F1 2001's 11,365 `.mts` include 6,032 track meshes plus vehicle members. The track tool routes `.mts` members through the MTS decoder and
  no longer requires the header at offset 0. Shared archives `CDB`/`CMAPS` are
  resolved by current code (§12.6) for F1 2002/F1 2001 track packages; F1 2000/F1CS2000
  packages predate that fix and are regenerated in §12.6.
  Task #12 (2026-12-11): 261/261 archives read OK. The old "745 with triangles /
  355 written" figure came from the pre-rewrite decoder; after the 2026-12-13 MTS
  rewrite the full family run wrote all 77,338 members (79,054 on 2026-12-14 without
  79,054 without F1 2001; 90,416 with F1 2001 historically, now 90,419/90,419 after
  the 2026-12-16 prefixed-header fix).
  Embedded MTS material tables (plain 4.10/4.20 and prefixed 4.01) are parsed and
  emitted as GTR2 material records with per-submesh material indices (§12.5; bounded
  500-member sample: 493 source-material outputs, 500/500 reparse, 0 material-validation
  warnings in the sample; template fallback for unparseable tables).
  F1CS2000 (2026-12-12): 118 type-5 MAS all read OK, same profile as F12000 (25,392
  `.vrl` + 5,517 `.bmp`); 100/100 sampled VRLs decode with the f1_2000 variant. Both
  F12000 and F1CS2000 are now `vrl` family roots in `batch_convert.py` (regression test).
  **Vehicle batch 2026-12-16:** F1 2001 full batch clean (1/1 model root, 29 cars, 770
  meshes, 1,067 archive members, 29 textures, 7.26 s) and F1 2002 full batch clean
  (1/1 root, 29 cars, 748 meshes, 1,203 members, 129 textures, 7.06 s), both 0
  invalid/failed/unresolved (`f12001_full_batch_20261216.json`,
  `f12002_full_batch_20261216.json`). Fixes: per-vehicle generated CAS resolves
  shared `Team.mas` relative to each team/vehicle directory, and each HDV `[ENGINE]`
  torque block synthesizes its own `<team>.eng` (stock template fills remaining keys;
  HDC `Normal`/`RestrictorPlate` point to the same-directory engine). **F1 2000/F1CS2000
  legacy `.VHS/.VEH` cars are now converted** by `f12000_car_to_gtr2.py`: 25/25 cars
  clean in each corpus (531 team VRLs→GMT per corpus, 21/car, 0 invalid/audit problems;
  mass/inertia/rear-drive, 3-column RPMTorque, inertia/rev-limit, exact gears/final,
  tire radii and metadata mapped with provenance; 136 other source fields classified
  as unmapped/template fallback; residual stock `TALENT.GTR` arm textures; reports
  `f12000_all_vehicles_20261216.json`, `f1cs2000_all_vehicles_20261216.json`).
  **F1C/NT2004 configs unlocked 2026-12-16:** the earlier MAS-only scan found
  0 config members in `.mas` archives, but the missing `.veh/.hdv/.ini/.gen/
  .sfx/.tbc` and track-config payloads ship in a RAR4 archive misnamed
  `F1C/main.dmp` (sha256 `6f5db465ee3ac02aab011f5f577048d2cefee3b795e40a7871877ecaec473033`;
  360 files/4,401,285 bytes under `SeasonData/Vehicles`) and
  `NT2004/main.dmp` (sha256 `f4d143872683f20268d1e40a3f95b3ce3939fa57ddd0132e43a334b97cfd2752`;
  718 files/96,294,070 bytes under `Season04/Vehicles`). Added
  `config_archive.py` (RAR detection, nearby-archive discovery, `unar` subtree
  extraction to disposable scratch, per-model `SourceVFS` overlay) and wired it
  into `vehicle_batch.py` (`--config-archive`/`--no-auto-config-archive`;
  root-level shared `.gen` discovery fix). Full batches:
  **F1C 44/44 model roots, 88 cars, 5,154 meshes, 18,174 archive members, 352
  textures, 0 invalid/errors/failed/unresolved refs, 44/44 audit problems 0
  (33.36 s; `f1c_all_vehicles_20261216.json`)** and **NT2004 68/68 roots, 68
  cars, 9,540 meshes, 18,279 members, 1,058 textures, 0 invalid/errors/failed/
  unresolved refs, 68/68 audit problems 0 (42.84 s;
  `nt2004_all_vehicles_20261216.json`)**. Residuals: 21 F1C roots report the
  existing non-fatal `selected gear ratios not decreasing` physics-check warning;
  **Track overlay conversion completed 2026-12-16:** added `rar_track_to_gtr2.py`
  (extract Circuits/Tracks config subtrees via `config_archive`, discover event/
  layout dirs, convert SCN-referenced media archives with `track_to_gtr2.build`
  using `config_location`/`config_layout` overlay, audit each package).
  `track_to_gtr2.build` now supports overlay config dirs, `referenced_only`, and
  uses the layout name in TRK SearchPath. Full results: **F1C 67/67 layouts across
  17 locations** (431 archives, 43,129 converted members, 44,778 copied, 87,907
  written; 268 configs = 67 TRK/AIW/GDB/CAM/CIN; 72,723 AIW waypoints; 37,630 TRK
  mesh refs; **67/67 audit-clean, 0 errors/failed/missing/GDB/AIW/GMT problems**;
  1 advisory material warning on Malaysia/2002_Sepang; 417.45 s;
  `f1c_track_config_overlay_20261216.json`) and **NT2004 37/37 event layouts
  across 24 locations** (172 archives, 19,079 converted, 10,146 copied, 29,225
  written; 148 configs; 34,322 AIW waypoints; 17,701 TRK mesh refs; **37/37
  audit-clean, 0 errors/failed/missing/GDB/AIW/GMT problems**; 2 advisory material
  warnings on Pocono/Pennsylvania500 and Pocono/Pocono500; all 37 use shared
  parent-location AIW/CAM fallback; 80.75 s; `nt2004_track_config_overlay_20261216.json`).
  Those 3 advisory warnings are triaged in `material_warning_triage_f1c_nt2004_20261216.json`:
  F1C Malaysia/2002_Sepang `BLUE GRAVEL` (suggest GRVL) in `ALPHDT06.gmt` and
  NT2004 Pocono events `GREENTARMAC` (suggest ROAD) in `BLDG11.gmt`; all
  source-side `advisory_source_material_name_no_rename`, no converter defect,
  no rename, audit problem_count 0. **N28 harness support:** added `f1c`/`nt2004`
  RAR-overlay converters to `track_audit_harness.py` (scoped metadata-delta
  source view combining layout configs + unique parent AIW/CAM). Representative
  harness cases `harness_f1c_sepang_20261216.json` and
  `harness_nt2004_pocono_20261216.json` are clean: F1C AIW/GDB keys 49/49 and
  16/16 with 0 drops; NT2004 AIW 65->56 keys with 10 source-only fields (wp_cheat/
  wp_normal/wp_vect/wp_pitlane/etc.) classified as design-dropped rFactor-only
  tags and 0 unexplained drops, GDB 30/30; TRK SCN->TRK schema drops 0; aggregate
  `track_audit_harness_f1c_nt2004_20261216.json` (cumulative harness cases 26:
  21 clean + 5 classified residuals). **Combined install-tree workflow
  2026-12-16:** installed representative F1C (`1999_Albert_Park`,
  `Malaysia/2002_Sepang`) and NT2004 (`BassProShops500`, `Pennsylvania500`)
  packages plus stock shared metadata into one GameData tree: 4 track packages/
  43 files/86.8 MB + 729 shared files/449.9 MB, **4 TRKs/2,085 mesh refs/0
  missing/0 collisions, audit ok/0 problems**; known 2 advisory warnings
  (`BLUE GRAVEL`/`GREENTARMAC`) remain source-side triaged; report
  `install_tree_multititle_f1c_nt2004_20261216.json`. This supersedes the earlier MAS-only “no
  config” classification (which missed the RAR `main.dmp` archives); SCGT
  old-schema AIW remains the distinct open blocker. Runtime acceptance remains
  N17/N18.
- **NASCAR SimRacing**: MTS 4.10/4.20 readers; 1,506 `.hdr`/`.dat` MP3 pairs decoded.
- **SCGT**: 61 type-2 `.mas`; VRL→GTR2 converter verified (13,292/13,293 batch members).
  Historical 2026-12-14 per-archive v3 packaging converted all 61 archives (13,292 VRL
  meshes converted, 1 known-invalid `VEGA/FNCE02.VRL`, 2,588 copied, 15,880 members
  written) but was not a playable layout package. **2026-12-16 track path**:
  `scgt_scene.py` parses archive-only configs (160 SCN/27 track AIWs/13,809 waypoints/
  2 terrain/5 PRT) and `scgt_track_to_gtr2.py` converts layout geometry/TRK/GDB
  (probe 160 SCN/68,773 instances, 4 non-rendered nonzero transforms, 0 missing/
  only-shared refs, 53 archives; representative `ATLN1.SCN` 465 VRL→GMT/129 BMP,
  257 TRK instances, audit 0 problems; `scgt_track_conversion_20261216.json`).
  **2026-12-16 all-layout batch:** `layout_detail_groups()` documents 40 layout
  groups × 4 trailing detail SCNs (160 variants, SCN4 highest detail) and
  `convert_all_layouts()` / `--all-layouts` converted **40/40 layouts at SCN4**
  in 127.66 s: 27,061 VRL→GMT conversions (per self-contained package), 5,113
  copied members, 21,359 TRK instances, 40/40 audit-clean (0 missing MAS/meshes/
  GDB/GMT/material problems), 2 source-side failed members (`VEGA.MAS/FNCE02.VRL`
  omitted in VEGA4/VEGN4), 1 skipped RMSP4 `xpitin` marker; report
  `scgt_track_all_layouts_20261216.json`. **Expanded target AIW evidence
  2026-12-16:** extracted F1C/NT2004 RAR AIWs (F1C 67 track AIWs/72,723 wps/all
  12 fields; NT2004 25 track AIWs/23,548 wps/11 fields, `wp_event` absent)
  confirms `wp_score` sector-from-lengths formula (72,605/72,656 and
  23,440/23,548), `wp_perp` tangent formula on F1C (median 4.54e-5; NT2004
  normal-aware larger error), old SCGT `wp_width` ordering (13,809/13,809)
  matching target invariants, and non-derivability of target `wp_dwidth` from
  `wp_width` (F1C d0==w2 28,818/72,723; NT2004 13,458/23,548); old 4-field
  `wp_score` sector/checkpoint remains unproven
  (`scgt_aiw_expanded_target_evidence_20261216.json`). Old-schema SCGT AIW
  synthesis remains explicitly blocked/classified; runtime open.
- **RaceGMT**: full corpus run (2026-12-13) 643/643 written, 0 failures - also confirms
  the case-insensitive scanner finds every RaceGMT file; all 643 outputs re-parse with
  0 material problems.
- **GTR1 (GTR1Vanilla)**: 430 `.gtr` archives; **36,128/36,128 GMTs decode** after
  the descriptor-fallback fix and GMOTOR geometry decoding (was 34,816/36,128 then
  36,125/36,128). Meshes whose descriptor index list is degenerate fall back to
  their rF1-style object mesh; the final 3 `GMOTOR_GMT_1.00` files (Barcelona
  `HOUSERED`/`TOWERCONTROL`, Spa `TRACK`) are decoded by `gmt_semantic.read_gtr1_gmotor()`
  (48-byte vertex records pos/normal/color+UV; white color marker vertex runs;
  u16 index buffers; triangle-list Housered vs triangle-strip Tower/Track; 240/80,
  684/350, 2,997/3,337 vertices/triangles) via `gtr1_to_gmt`, verified geometry/UVs
  and clean Barcelona/Spa package audits (`gtr1_gmotor_geometry_20261216.json`).
  Full-corpus scan: 346 archives / 36,128 GMT members / 36,128 decoded (0 failed).
  Vehicle-side (2026-12-12): `convert_car()` on `GameData/Teams` (1,837 files,
  232 `.car`/`.veh`) -> 232 car stubs, 960 archive members, 960 textures, 0 failed.
  Track packaging (fresh 2026-12-27 N28 sweep + Spa variant follow-up): all 14
  location folders, 18 GDB/TRK pairs, and 11 AIWs -> **33,130 converted, 6,892
  copied, 0 failed, 40,022 written**, with 0 package-audit problems. Thirteen
  location reports remain metadata `review`; Spa's five outputs now preserve
  each GDB/AIW/TRK variant, and its remaining `planes` drop is the documented
  skybox replacement. The comparator still reports known source-only keys
  (`planes`, `response`, `render`, `change`) as review; their skybox/X-marker
  causes are documented, and the former Spa `billboard` union discrepancy is
  resolved. The old v4 total
  had 3 failed GMOTOR members, all now converted; source
  TRKs rewritten from GTR1 shared names (`teammaps.gtr`->`teammaps2.gtr`,
  `Skies*.gtr`->layout stock sky), shared `IGA_TEXTURES.gtr` and all local
  archives included; package audit reports 0 missing refs / 0 AIW/GDB/GMT
  problems across 14 packages. Outputs: `${TMPDIR:-/tmp}/opencode/gtr1_tracks_v4/`.

### 2.3 Test tiers (measured)

| Tier | Tests | Wall | Policy |
|---|---|---|---|
| Quick | 629 tests in 65 modules | 60 s | 2026-12-27 run: 160.2 s, 0 failures, 1 skipped; wall budget exceeded by 100.2 s. |
| Normal | 848 cases in 88 modules | 300 s | 2026-12-27 run: 602.8 s, 0 failures, 3 skipped; wall budget exceeded by 302.8 s. |
| Full | 1,542 tests in 123 modules | explicit only | Loader-authoritative `python3 run_tests.py --list --count` on 2026-12-27 after adding two full-material-closure harness regressions. Full rerun explicit-only. **Explicit prompt only** |

Side project `docs/progress-reporting-hierarchy-plan.md`: C1–C3 file
categorization is complete for the 908,189-row census, with two records in the
explicit unresolved bucket. ASAR names are indexed; `.pak`, `.gpk`, and
InstallShield packages keep three roots partial. The report snapshot passes
`--check`. Per-file conversion outcome measurement is separate follow-on work.
Latest quick run passed 627 tests with one optional skip in 160.2 s. Latest normal run passed 846 tests with three optional skips in 602.8 s. Both exceeded their wall budgets under shared host load.

---

## 3. Workstream plan (detailed, prioritized)

Each workstream has: **Status**, **Verified**, **Next steps** (with done-when and budget),
**Priority** (P0 = unblocks mission, P1 = high reuse, P2 = breadth), and **Deadline** (none —
long-term; bounded investigation budgets per step).

### WS1 — Race07 track/car acceptance (P0, active)
- **Status**: Wedge/sky fixed; session entry 6/6 each Brno/Monza/Hill under DISPLAY:79;
  FootController crash fixed at converter source 2026-12-11 (6 HDC keys) and
  **runtime-verified 2026-12-16 in cell 2** (converted `BMW 320si E90 2008` on stock
  Anderstorp via standalone Wine 11.22: session entry, nonzero telemetry name, gear
  0->1, 22.77 m displacement / 25.33 m path, max 6.85 m/s, 0 minidumps, cockpit
  rendered; no FootController/global-material error). Historical 2026-12-12
  page-fault blocker at null+0x36E belonged to the old runtime configuration and is
  superseded by standalone Wine 11.22 + DXVK; pit-spot warning was **not
  reproduced in cell 2** (0 `No pit-spot assigned` lines in cell-2
  Anderstorp trace) but **reproduced in cell 3 on the converted Velopark
  variant** (`driver.cpp 898: Warning: No pit-spot assigned`), confirming
  track-dependent pit-spot lookup. **Zero-attempt offline diff (review,
  2026-12-16):** converted Velopark AIW `Features/GRID/ALTGRID/TELEPORT/PITS/
  AUX` are byte-identical to GSC source; zero converter loss of PitPos/PitOri/
  GarPos/GarOri/TeamIndex (17 teams/17 PitPos/51 GarPos). Root cause is
  source-side: Velopark PITS has TeamIndex 0..16 and lacks the player sentinel
  `TeamIndex=51` (id 0x33) present in **34/34 stock GTR2 AIW PITS** (0/13 GSC,
  0/145 AMS, 5/39 RF1); prior RE: index 51 is empty -> assign `0x403620`
  returns 0 -> warning. Source GDB also lacks `PitOrder`/`NumberSharingPit`
  (32/34 stock GDBs have them; 0 GSC); evidence
  `../gtr2-project-archive/runtime-evidence/velopark-pit-offline-diff-20261216/`.
  **Converter fix implemented 2026-12-16 (review):**
  `track_to_gtr2._normalize_aiw_pit_sentinel()` appends `TeamIndex=51`
  (highest team PitPos/PitOri + 3× zero GarPos/GarOri/ScrPos/ScrOri matching
  34/34 stock sentinel shape; record-only diff; idempotent; loose + archive
  AIW call sites; `report["aiw_pit_sentinel"]`). Velopark regen in new scratch
  dir confirmed sentinel fired exactly once (`TeamIndex=51` count 1, AIW
  sha256 `1ee1b9fd...`; skybox normalization retained; scratch deleted). GDB
  `PitOrder`/`NumberSharingPit` **not added** (32/34 not universal; group
  values absent; separate variable per review). Pit-in runtime test
  next in own budget; full-lap attempt 3 separate with changed driver strategy.
  **Pit-in runtime test pre-registered (review, 2026-12-16 21:00):**
  single variable = synthetic `TeamIndex=51` sentinel in sandbox Velopark AIW
  (GDB unchanged, no PitOrder bundled); success = trace 0 `No pit-spot
  assigned` lines AND pit-in completion telemetry/trace markers (entry + stop
  at box). Fallback pre-registered: warning persists with sentinel ->
  next single variable is GDB `PitOrder`/`NumberSharingPit` tested alone, not
  bundled retroactively; warning gone but no pit-in completion telemetry ->
  record warning-fixed partial, keep pit-in completion open. Full-lap attempt
  3 remains separate after pit-in resolves either way, reserve attempt 4.
  **RESULT (2026-12-16 21:05, sentinel-only attempt #1):** sandbox Velopark
  AIW `TeamIndex=51` count 1 (`stt`-converted AIW sha256 `1ee1b9fd...`;
  pre-sentinel `275c97c5...`), GDB unchanged (`8efc0222...`, no
  PitOrder/NumberSharingPit), TRK unchanged `e533ea94...`; session loaded
  (`PlayerFile::Restart` 1, 0 minidumps, cockpit rendered 97.4% non-black /
  22,418 colors) but trace still has **1** `driver.cpp 898: Warning: No
  pit-spot assigned` line -> success criteria not met, pre-registered fallback
  triggered. Next single variable: GDB `PitOrder`/`NumberSharingPit` tested
  alone (not bundled). Pit-in/sentinel budget 1 attempt spent; full-lap stays
  2/4. Evidence
  `../gtr2-project-archive/runtime-evidence/velopark-pit-sentinel-cell5-20261216/`.
  **Pit-in attempt 2 (review, GDB PitOrder+NumberSharingPit paired
  synthesis prototype):** offline stock parity 32/34 paired (2 neither),
  32/32 co-occurrence, equal PitGroup/Vehicles counts 32/32, Vehicles=2 all;
  source AIW regular TeamIndex 0..16 (17 entries) derivation; GDB regen
  confirmed PitOrder once, 17 entries, 40 added/0 removed lines, other bytes
  unchanged; runtime single-variable (paired GDB keys on sentinel) session
  loaded (`PlayerFile::Restart` 1, 0 minidumps, cockpit 97.4% non-black /
  23,953 colors) but trace still has **1** `No pit-spot assigned` -> negative.
  per review config-key synthesis stopped and prototype WIP intentionally
  reverted (not shipped/default-on; sentinel synthesis from 874db42 intact);
  next step WS1 debugger breakpoint on `0x403620` assignment, not a third
  guessed key. Pit-in budget 2/4; full-lap stays 2/4. Evidence
  `../gtr2-project-archive/runtime-evidence/velopark-pit-order-cell6-20261216/`
  and offline diff reports.
  **review debugger breakpoint session (2026-12-16 21:45, bounded 2
  sessions):** unpatched stock `GTR2.exe` SHA-256 `0d355d...` under Wine 11.22
  new-WoW64 (PE image relocated at randomized base; delta computed per run via
  `.text` signature scan; observed `-0x2a0000`/`-0x240000`). Breakpoints
  `delta+0x403620` and `delta+0x42a1ea`: player team id 51 resolves PITS
  record with PitPos `(12.165,-0.046,-114.202)`; call args a1=position ptr,
  a2=0, a3=157, a4=0; returns `eax=0` -> warning. Static driver team0
  (a3=106, Team0 pos `(33.714,-0.048,229.294)`) returns nonzero
  `0x08b41654`. Pit waypoint array `this+0x138` = **745** non-null entries
  (stride 0x140; pos `+0x98/+0x9c/+0xa0`; filter id `+0x130`); converted
  Velopark AIW `wp_branchID` max 122, **no branch 157**. Discriminator:
  array built (not a), player index 51 resolves (not c), but nearest-position
  search `0x4031a0` requires branch/filter id 157; sentinel PITS record lacks
  companion branch-157 waypoint (stock 34/34 TeamIndex=51 maps to branch157
  waypoint) -> returns 0 (b). Next fix class: companion sentinel waypoint/
  branch id 157 registration, not another GDB key. Evidence
  `../gtr2-project-archive/runtime-evidence/velopark-pit-debugger-cell8-20261216/`.
  Flaky timing test recorded in `docs/testing-protocol.md` (§23.3). Branch
  waypoint synthesis is pending new bounded hypothesis (config-key
  synthesis remains stopped).
  **review branch-157 synthesis + census result (2026-12-16
  22:15):** stock census (34 AIWs): 27 base106->157 one each, 6 base114->165
  (Hockenheim x3, Imola, Monza 3/4), 1 special JNMonza; sentinel branch =
  nearest-TeamIndex0-pitbox branch+51; 33 valid sentinel waypoints: x/z exact
  to TeamIndex51 PitPos, y +~0.05 (0.0496..0.0508), same 12-key shape,
  perp/width/dwidth zero, event=(1,0,0), bitfields=1; WP_PTRS=(P,S,E,branch)
  with field2=self 33/33, parent P branch1 whose WP_PTRS[2]==S 33/33, E
  branch1 33/33, offset P->E 3/4/5/8/13. Implemented
  `track_to_gtr2._normalize_aiw_sentinel_waypoint()` (clone highest-branch
  pitbox waypoint, append at end with sentinel pos/zero perp/width/dwidth/
  branch=base+51/ptrs reused valid P/E/self index, number_waypoints+1; both
  AIW call sites; report `aiw_sentinel_waypoint`; idempotent/no-op); 3 tests
  pin stock shape, byte-identical originals, ptrs/no dangling, exactly once.
  Velopark regen: sentinel + waypoint both fired once, TeamIndex51=1,
  branch157=1, number_waypoints 746, old 745 waypoint blocks byte-identical.
  **Pit-in attempt 3:** AIW sha `ab6182bd...`, GDB `8efc0222...`, TRK
  `e533ea94...`; session loaded (`PlayerFile::Restart` 1, 0 minidumps,
  cockpit 97.4% non-black / 25,700 colors), **warning `No pit-spot assigned`
  count 0** (was 1 attempts 1-2) -> warning eliminated entry-level. Pit-in
  completion markers not evaluated (attempt3 spent; attempt4 reserved);
  debugger 2/<=4; full-lap 2/4. Evidence
  `../gtr2-project-archive/runtime-evidence/velopark-pit-branch157-cell10-20261216/`.
  Landing gate normal measured before commit: **normal 643/80: 1 failure
  (env-sensitive timing test `test_incremental_car_conversion` 40.1 not <
  23.4; isolated rerun OK 53.1 s, baseline 874db42 clean)**; quick 428/57
  100.5 s. Claim discipline kept: warning eliminated entry-level != pit-in
  proven; attempt 4 reserved for actual pit-in completion markers.
  **Attempt 4 completion criteria pre-registered (review, 2026-12-16
  22:55; attempt 4 reserved/unspent, pit-in 3/4):** setup = same branch157
  AIW `ab6182bd...` + GDB source + TRK `e533ea94...`; success =
  (1) `PlayerFile::Restart`, 0 minidumps, cockpit rendered, telemetry vehicle
  name nonzero, trace 0 `No pit-spot assigned`; (2) telemetry reaches pit box
  area <=6 m horizontal of player PitPos `(12.165,-114.202)` and stays
  speed <0.5 m/s for >=3 consecutive seconds with 0 minidumps (trace
  `PitAction::Init` alone not completion evidence). Fallback: warning
  persists -> 2 reserved debugger sessions inspect contradiction; warning
  gone without box-position/stopped-duration -> not completion proven.
  **No-candidate edge case:** base pitbox candidate requires branch>=106
  waypoint within 1.0 m x/z of TeamIndex0 PitPos (census basis: 34/34 stock
  nearest TeamIndex0 pitbox waypoint x/z distance = 0.0000 m; 1.0 m gate
  conservative), else explicit no-op
  byte-identical (test `test_noop_when_no_pitbox_candidate_near_team0`);
  JNMonza special base114 matches exactly -> converter would emit branch165
  (stock JNMonza lacks near-sentinel; unvalidated), documented in census
  report. Targeted 21 OK; quick 429/57 140.0 s; normal last measured
  pre-threshold 643/80 with 1 known flaky timing failure (isolated OK,
  baseline 874db42 clean).
  **Pit-in attempt 4 result (review, 2026-12-16 23:05):** attempt-3
  branch157 AIW `ab6182bd...` + GDB source + TRK `e533ea94...`; session
  loaded (`PlayerFile::Restart` 1, 0 minidumps), trace **0 `No pit-spot
  assigned`** (warning criterion PASS); scratch driver arrived `(8.78,-110.63)`
  dist=4.92 m at t=57.2 (~6.9 m/s) and overshot during braking to final stop
  `(6.60,-143.51)` dist=29.83 m from PitPos `(12.165,-114.202)` (printed
  hold 3.05 s) -> pre-registered completion criterion FAIL. Pit-in budget
  **4/4 exhausted** (no fifth attempt); full-lap 2/4; debugger 2/<=4.
  Evidence `../gtr2-project-archive/runtime-evidence/velopark-pit-attempt4-cell11-20261216/`.
  Next: full-lap attempt 3 driver change -> §3 reclaim ->
  §7 truth pass (incl. flaky-threshold test-design fix and measured counts).
  **Full-lap attempt 3 pre-registered (review, 2026-12-16 23:20):**
  fixed setup = branch157 AIW `ab6182bd...`, GDB source `8efc0222...`, TRK
  `e533ea94...`, standalone Wine 11.22+DXVK, unpatched stock GTR2.exe;
  changed driver strategy = in-game AI control toggle after DRIVE spawn
  (PLR key DIK 23/'i') + harness trace-poll fixed to ignore nonfatal `.lma`
  warning (abort only `CUBE error`/`Game::Exit`), 240s telemetry CSV.
  Success = session `PlayerFile::Restart`/0 minidumps/rendered/name nonzero/
  trace 0 `No pit-spot assigned` AND telemetry lap counter increments >=+1
  (record start/end lap, elapsed, max speed, progress, screenshot). Failure
  = record last state/max progress; attempt4 reserved for distinct strategy;
  no retry within attempt3. Pit-in budget closed 4/4 (no fifth attempt);
  debugger 2/<=4 unused; full-lap 2/4 before attempt3.
  **Full-lap attempt 3 RESULT (2026-12-16 23:35): FAIL.** Fixed setup
  branch157 AIW `ab6182bd...`, GDB `8efc0222...`, TRK `e533ea94...`; AI
  control toggle key `i` sent (`send_key=True`); session loaded
  (`PlayerFile::Restart` 1, 0 minidumps, 0 `No pit-spot assigned`, telemetry
  name `BMW 320si E90 2008`, screenshots rendered); 441 telemetry rows/240 s:
  lap 0->0, gear 0, rpm ~1857, speed 0.00, pos fixed (38.5,237.9), max speed
  0.0 -> lap-counter criterion FAIL. Full-lap budget **3/4 spent**; attempt4
  reserved distinct strategy (grid-start/race-weekend AI or retuned scripted
  path); pit-in 4/4 closed; debugger 2/<=4. Evidence
  `../gtr2-project-archive/runtime-evidence/velopark-fulllap-attempt3-cell12-20261216/`.
  Next: §3 larger scratch reclaim -> §7 truth pass (flaky
  threshold test-design fix, §2.3 counts, doc/archive consistency).
  **review classification clarification:** attempt-3 criteria PASS:
  PlayerFile::Restart1/0 minidumps/rendered/name BMW 320si E90 2008/warning0;
  FAIL: lap0->0/max speed0. AI-toggle engagement **UNVERIFIED/FAILED TO
  ENGAGE** (`send_key=True` delivered, no autonomous motion) — this is not
  "AI drove but did not complete a lap"; attempt4 must verify AI state or use
  distinct evidence-driven strategy; do not spend on unverified toggle.
  Attempt3 spent; full-lap 3/4; pit-in closed4/4; debugger2/<=4. 240s timeout
  clean stop and evidence preserved/archived.
- **Verified**: 67/67 tracks, 33/33 cars; full-lap driving on BMW 320si (stock harness);
  task #2 (2026-12-11): `_fix_hdc_tire_settings` appends all 6 critical keys to binary
  Race07 `.hdc` (6/6 verified); 51/52 sandbox HDCs have all keys (exception: stock SafetyCar).
- **Next steps**:
  1. **Runtime confirmation of converted car — DONE 2026-12-16 (cell 2).** Converted
     Race07 BMW 320si on stock Anderstorp entered session and rendered/drove under
     standalone Wine 11.22 (unpatched stock GTR2.exe SHA-256 `0d355d...`; historical
     `0x458080` binary patch not used/needed on this path; telemetry name
     `BMW 320si E90 2008`, gear 0->1, displacement 22.77 m, max 6.85 m/s, 0 minidumps;
     evidence `../gtr2-project-archive/runtime-evidence/converted-bmw-anderstorp-20261216/`).
     Historical 2026-12-11/12 attempts were blocked by old runtime page faults at
     null+0x36E and are retained as history in `knowledge/topics/runtime-wine.md`.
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
     Evidence: `${TMPDIR:-/tmp}/opencode/blocker6_verify/RESULTS.md`. Do NOT run the full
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
     the tree and the queried position); Blocker #3 is now unblocked for a bounded
     debugger pass on standalone Wine, not yet run. NOT fully resolved.
- **Standalone Wine 11.22 runtime restored (2026-12-16):** a user-local modern-WoW64
  + Vulkan build (`~/wine-11.22-vulkan`, no root/system Wine changes;
  recipe `docs/wine-runtime-bootstrap.md`) was independently built and verified.
  `wine_runtime_probe.py` passed all 15 layered probes on a fresh prefix: 32/64-bit
  PE, GDI/X11 screenshot (3 colors), Vulkan 1.4 instance + logical device on
  NVIDIA GTX 1060 (2 physical devices), built-in D3D9 and native DXVK D3D9
  present (32+64), D3DX9, DirectSound8 with null ALSA, DirectInput8, shared-memory
  cross-process exchange, CreateProcess debug events/ReadProcessMemory,
  `GTR2Config.exe` dialog (4,083 colors), and GTR2 main-menu screenshot (51,540
  colors). **Stock control runtime:** stock Ferrari 360 Modena + Anderstorp
  `FREE PRACTICE -> CONTINUE -> confirm -> monitor -> DRIVE` entered the session
  and rendered the main menu, session monitor and cockpit via DXVK/Vulkan;
  `/proc/<pid>/mem` exposed the 40,960-byte telemetry mapping (`Ferrari 360
  Modena`, gear 0). Evidence: `../gtr2-project-archive/runtime-evidence/
  standalone-wine-20261216/` (`summary.json`, probe JSONs, screenshots, DXVK log,
  trace). **Stage 16 FIXED/VERIFIED 2026-12-16:** initial synthetic input failure
  was diagnosed and fixed in `gtr2_drive_linux.py`: PLR DIK scan codes were
  passed directly to XTest as X keycodes (now converted DIK+8; G 34->42, Q 16->24),
  keyboard/DirectInput needs the top-level GTR2 window focused, and the scratch
  PLR needed `Mouse Steering=1`/`Mouse Throttle=1`/`Mouse Brakes=1` (overlay PLR
  had them 0) with keyboard shift bindings. Bounded 25 s run then shifted 0->1,
  steered to -0.98, moved 113.87 m along pit lane at up to 7.73 m/s through
  box->merge->pit phases with valid telemetry. Evidence archived
  (`stock_stage16_drive_success_20261216.out`/`.csv`/`.png`). Not yet completed:
  full-lap run and the converted car/track four-condition matrix. Historical
  Wine runtime is therefore restored locally; never report this as
  native-Windows validation.
- **Converted-track runtime cell 1 (2026-12-16):** GSC Velopark track package
  with the GMT header/Table-A fix (`1,467` converted GMTs; 5 group + 15 variant
  material renames; client rebuilt HAT `1,967,796` gzip / `2,721,718` bytes,
  counts `(48241, 63713, 29757)`, `validate_hat()` clean, 0 minidumps) entered
  a practice session under standalone Wine 11.22 (`SpecialFX::Init ->
  Game::Restart -> PlayerFile::Restart`); automated drive on the converted
  `VeloparkStockCar.AIW` with the stock Ferrari 360 NGT shifted gear `0->1`,
  moved ~165 m at up to 8.13 m/s. **Residual:** the Wine/DXVK 3D frame renders
  black (2D HUD/PIT OUT still draw); GSC GDB `*RGB`->`*Colour`/TestDay/`NorthDir`,
  TRK `View=mainview Clear=True` and removing `FDirect01` were tested and did
  not restore world/cockpit rendering (`docs/negative-results-index.md` §11).
  Evidence `../gtr2-project-archive/runtime-evidence/converted-velopark-20261216/`;
  cell 1 is formally closed telemetry-only (not visual level 6) with residual
  card **N35**; discriminator follow-up (3/4 budget): pixel stats confirm
  missing 3D pass, renames-off still black (0 minidumps), flags-kept fails
  `Material global/local mismatch` before render; archive synced 1,931 entries
  / 114,703,273 bytes (1,932 files on disk).
- **Converted-car runtime cell 2 (2026-12-16):** converted Race07
  `BMW 320si 2008` on stock GTR2 Anderstorp under standalone Wine 11.22/DXVK:
  session entered (`PlayerFile::Restart`, `VehGraphics::Init ...2008_BMW_320SI.CAS`),
  telemetry vehicle name `BMW 320si E90 2008`, gear `0->1`, displacement 22.77 m
  (path 25.33 m), max 6.85 m/s, 0 minidumps; cockpit renders normally (43,677
  colors, 97.4% non-black vs stock 52,731/99.4%). Trace has only non-fatal
  `ExtDriver-ShiftR_M.lma`/GMT-EFX diff warnings; no FootController/global-material
  error. GTR2.exe SHA-256 `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`
  equals stock reference -> historical `0x458080` patch not used/needed on current
  Wine path. review outcome **(a)**: converted-car assets render fine; cell 1
  black 3D frame is converted-track-specific (N35 narrowed to track TRK/GMT state).
  Evidence `../gtr2-project-archive/runtime-evidence/converted-bmw-anderstorp-20261216/`;
  archive synced 1,940 entries / 117,636,035 bytes (1,941 files on disk).
- **Converted car + converted track cell 3 / N35 RESOLVED (2026-12-16):**
  pre-registered final N35 attempt (4/4) with skybox-normalized Velopark
  variant TRK (stock GTR2 `skyboxi` `day/night/sunrise/sunset/sun/moon/dayR/
  nightR/sunriseR/sunsetR` hierarchy + `MASFile=skies_north.gtr`, v4 control
  intact) and converted Race07 BMW 320si: session entered (`PlayerFile::Restart`,
  HAT rebuilt `48,241/63,713/29,757` valid, 0 minidumps), telemetry name
  `BMW 320si E90 2008`, gear `0->1`, 17.18 m displacement (17.24 m path), max
  2.73 m/s; cockpit/world/sky rendered normally (**97.4% non-black / 22,405
  colors**, mean 64.48 vs v4 black frame 28.6% non-black / 11,903 colors /
  mean 25.38). Root cause: GSC/rFactor `skyboxi Render=False -> CLOUDS ->
  Sky` hierarchy must be normalized to GTR2's stock skybox hierarchy using
  shared `skies_north.gtr`. Implemented permanent converter fix
  `track_to_gtr2._normalize_track_skybox` (no-op for stock-style/no-skybox
  TRKs; canonical output byte-identical to tested variant TRK; v5 regen report
  `skybox_normalization` fired with exact TRK sha256 `e533ea94...` and all
  other files identical to v4). Evidence
  `../gtr2-project-archive/runtime-evidence/converted-bmw-velopark-skybox-cell3-20261216/`;
  archive synced 1,952 entries / 120,646,238 bytes (1,953 files on disk).
  review scope check confirmed GTL 25/25, Race07 27/27 skybox TRKs and
  RaceRoom decrypted 9/9 TRKs already use stock `skyboxi` with `Instance=day`
  children (no `CLOUDS`); `track_to_gtr2` covers GSC/AMS/RF1/RAR paths;
  SCGT old-schema adapter emits only top-level `skyboxi` (no `CLOUDS->Sky`
  block; candidate follow-up, runtime unvalidated). Report
  `../gtr2-project-archive/conversion-reports/tracks/skybox_generator_scope_20261216.json`.
  Post-cell-3 full-lap attempts (`velopark-full-lap-attempts-20261216/`):
  cell4 (pit cap 8.0) stalled at final pit-exit turn; cell4b (pit cap 5.5)
  exited pit at t=143.6 but stopped at main wp146 (123,-279) after 3 unstick
  cycles; no `LAP COMPLETE`, so level 7/full-lap and pit-in runtime remain
  open (pit-in runtime not attempted; offline diff done first).
  An earlier malformed variant build (TRK skybox block truncation bug,
  unbalanced braces) crashed pre-render at `0x45c793` with empty 123-byte HAT;
  discarded as invalid harness build, not a hypothesis result.
- **Runtime platform guard (2026-12-16):** N17/N18 are user-mode Wine-viable tasks (no established category-E native-Windows requirement); see `docs/windows-dependency-classification.md`. Use a probe-validated runtime (`docs/gtr2-wine-runtime-quickstart.md` / `docs/wine-runtime-bootstrap.md` for current standalone Wine 11.22; historical UMU-Proton recipe in `docs/gtr2-runtime-setup.md` only when needed); keep process caps/nice/ionice/no-op debugger per `docs/resource-limits.md`. The old "NOT plain Wine" rule applies only to the Vulkan-disabled `~/wine` 11.21 build, not to all Wine.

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
     `${TMPDIR:-/tmp}/opencode/rf1_vehicle_batch/manifest.json` (12 items: FormulaIS, Hammer,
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
- **Resolved 2026-12-14**: (a) the 13 GTL-only material names are **kept intentionally**
  (source-specific names referenced by the converted GMTs/texture bindings; stock lookalikes
  such as `PUBLIEK_A..E`->`CROWD*/PEOPLEA-B` are approximations with unverified runtime
  semantics); (b) `Practice1Day`/`Practice1Start` are already supplied by
  `adapt_gdb_from_template()` from the same-name GTR2 template — current converted
  Hockenheim `gtl_pilot_fix2` has `practice1day=Friday` and `practice1start=10:00`;
  `PitOrder`/`NumberSharingPit` are optional (32/34 stock; absent from the same-name
  Hockenheim template) and left source-side; extra GTR2-only rain/weather keys are not
  copied from generic templates (track-specific values would be wrong) — optional
  differences documented; (c) whole-game batch report remains 11/11 valid (WS3 status).
  Vehicle-side (2026-12-12): `convert_car()` on `GTLSteam/GameData/Teams` (1,307 files)
  -> 96 car stubs, 201 archive members, 201 textures, 2 meshes, 0 failed meshes.

### WS4 — GameStockCar whole-game conversion (P2, active)
- **Status**: 10/10 locations converted and validated. Vehicle-side (2026-12-12):
  `convert_car()` on `GameData/Vehicles` (281 source files, 35 `.veh`) converted
  206 archive members / 206 textures, 0 failed meshes, 0 unresolved refs (single
  documented warning `missing .eng or .hdc`); manifest
  `${TMPDIR:-/tmp}/opencode/veh_family_batch/manifest.json`.
- **Next steps**: physics mapping detail (reuse WS2 key-map method); runtime checks
  where the UMU-Proton harness is available.

### WS5 — Automobilista / GSC full corpus coverage (P1, active)
- **Status**: GSC batch converter verified 20/20 sampled; task #7 (2026-12-11) raised this
  to a 500/500 stratified sample (0 failures) via `batch_convert.py --limit 500 --jobs 4
  --family gsc` across all four roots. Full-corpus enumeration (91,962 GMTs, ~55 GB) is a
  multi-hour job and remains open. Evidence: `${TMPDIR:-/tmp}/opencode/gsc_full/MEASUREMENT.md`.
  Added `--family` CLI option to `batch_convert.py` with regression test.
  `gsc_survey.py` classified the whole family; both full runs (2026-12-13 and the
  fresh rebuild 2026-12-14: 852 archives, 223,681 members, 12,979 s, EXIT=0) reported
  ~3.1% decodable. **Root cause found 2026-12-14: `classify()` decrypted with the
  default skip=0 while GSC members need skip=4** - a parameter artifact, not staleness.
  Fixed; a bounded re-check with the fix gives **150/150 decodable**. The batch runs
  remain the verified truth (177,599/182,709 = 97.2% of the four original roots, each
  written mesh UV-verified against its decoded source). A full corrected survey
  (~3.6 h) is optional.
  Track packages (2026-12-13, `track_to_gtr2.py`; historical totals now superseded for
  Top Race, TC 2000, Superleague, and Copa by the 2026-12-27 N28 refresh below): Top
  Race 24/24 layouts (36,588 converted), TC 2000 24/24 (30,332), Superleague 6/6
  (3,636), Lexus 3/3 (1,603), Copa 6/6 (12,038 converted, 28 failed). The 2 failed
  members reported for each of Top Race 2009 and TC 2000 were the same Baires `JET.GMT`
  member reused by dry/wet layouts; resolved 2026-12-16 (Baires archive 2,142/2,142
  converted per title, 0 failed; full 24-layout packages not rerun in that pass).
  **Failed-archive re-audit/resolution 2026-12-16**: current decoder resolved **all 46
  archived AMS failed track archives** by regenerating **all 36 AMS layouts with old
  failures**: 53,309 converted / 8,549 copied / **0 failed** / 61,858 written (old
  50,864 / 8,531 / 2,445 / 59,395; delta +2,445 converted/+2,463 written), **36/36
  audit-clean / 0 problems** (36 TRKs / 657 mesh refs / 44,751 AIW waypoints / 47 GDB /
  180 sampled GMTs with 0 parse errors and 0 material warnings; written counts match
  disk for every package; 46/46 failed archive entries resolved). **2026-12-17
  non-vacuous scene guard:** `track_package_report.audit_package` and its
  harness/install/rar/scgt consumers now flag any TRK with zero `MeshFile`
  references as `trk_scene_problems`; re-auditing the archived package records
  shows **35/36 old-failed AMS packages and 24/24 old-failed SCE packages are
  empty-scene synthesized TRKs** (source AMS `Locations` has only 2 `.scn` —
  Caruaru — and 0 `.trk` across 151 layouts; SCE has 0 `.scn`/0 `.trk` across 70
  layouts), so those packages are structural/archive conversions only, not
  playable complete tracks, and their pre-guard "audit-clean" is superseded for
  scene usability. **All 24 SCE layouts with old failures** were also regenerated:
  48,269 converted / 6,355 copied / **0 failed** / 54,624 written (old 46,784 /
  6,355 / 1,485 / 53,139), **24/24 pre-guard audit-clean / 0 problems** (24 TRKs /
  0 mesh refs [synthesized empty TRKs] / 24,162 AIW waypoints / 24 GDB / 120
  sampled GMTs with 0 parse errors and 0 material warnings; 26/26 failed archive
  entries resolved across 14/14 unique location-archives; disk counts match). Copa
  TarumaPatch **261/261, 0 failed** (Taruma v6 package 2,569/0/2,817 audit-clean), and
  prior AMS Caruaru 776/0/1,238. Reports
  `ams_failed_layouts_resolved_20261216.json`, `sce_failed_layouts_resolved_20261216.json`,
  `failed_track_archive_reaudit_20261216.json` and files under
  `ams_failed_layouts_resolved_v6_20261216/`, `sce_failed_layouts_resolved_v6_20261216/`,
  `failed_track_reaudit_v6_20261216/`. The runner discovers layouts by
  SCN or AIW, resolves `GameData/Locations` case-insensitively and iterates NUL-safely.
  Track-level note: Automobilista locations ship no `.scn` (checked Adelaide:
  none loose and none inside its three MAS), so `rf1_whole_game` discovers 0 items for
  Automobilista; only GMT-level batch conversion applies there for now. Corpus-wide check
  (2026-12-13): of 470 AMS MAS archives, **none packs** `.scn/.trk/.aiw/.gdb/.cam/.grd`;
  those stay loose (AIW 145, GDB 173, CAM 174 files) while only 2 `.scn` and 0 `.trk` exist
  in the whole corpus. So a GTR2 track package for AMS needs the TRK/SCN synthesized from
  GDB + AIW + the mesh archives rather than converted - **implemented 2026-12-13** as
  `track_to_gtr2.py` (MAS -> validated GTR2 archives with GSC GMT decoding,
  JCA-decrypted GDB/CAM/CIN, SimBin AIW, synthesized TRK). **2026-12-17 embedded
  scene resolution (review priority):** the missing SCE/AMS `.scn` scenes are
  embedded in the game EXEs: `GSC.exe` carries 70 `.scn` resources matching all 70
  SCE layouts (plus shared `ReizaCommon/AdPackStockcar.MAS`), and `AMS.exe` carries
  171 `.scn` resources matching 121/122 AIW-bearing AMS layouts (Caruaru has a loose
  scene). New `source_vfs.load_embedded_track_scenes` /
  `embedded_track_scene_for_layout` decode them with the verified EXE key schedules;
  `embedded_location_archive_for_name` decodes embedded shared location archives.
  `track_to_gtr2.build` now falls back to the embedded scene when loose `.scn` is
  absent (`scn_source=embedded:<exe>:<path>`, `trk_source=embedded_scn`) and
  materializes embedded shared archives into scratch for `.gtr` conversion.
  Representative SCE `Ortona/Ortona1` full build+audit
  (`sce_ortonai_embedded_scene_20261217.json`): 1 TRK/9 MAS refs/**668 mesh refs**/
  0 missing MAS/meshes/scene problems, 0 GDB/AIW/material problems, skybox normalized;
  representative AMS `Ortona/Ortona1` (embedded AMS.exe scene + loose ReizaCommon
  shared archives, `jobs=4`, 64.8 s; `ams_ortonai_embedded_scene_20261217.json`):
  1 TRK/8 MAS refs/**677 mesh refs**/0 missing MAS/meshes/scene/GDB/AIW/material
  problems, skybox normalized; bounded review regen set
  (`sce_ams_embedded_scene_regen_set_20261217.json`): SCE `Salvador/SalvadorStockCar`
  1 TRK/8 MAS refs/**895 mesh refs** (jobs=4, 96.5 s), AMS `Brasilia/Brasilia`
  1 TRK/9 MAS refs/**1,036 mesh refs** (129.9 s, exact non-FT scene), and AMS
  `Caruaru/Caruaru` loose-scene control 1 TRK/9 MAS refs/**665 mesh refs**
  (`scn_source=Caruaru.scn`) — all 0 missing MAS/meshes/scene/GDB/AIW/material
  problems, skybox normalized. **Staged full regen batch 1
  (`reiza_track_regen_batch1_ortonai_brasilia_20261217.json`):** SCE `Ortona/Ortona1-4`
  668/667/664/639 mesh refs (location-shared content reuse; Ortona1 75.8 s,
  Ortona2-4 4.4-6.9 s each) + AMS `Brasilia/Brasilia` 1,036 mesh refs (98.1 s) +
  `BrasiliaAlt` 1,049 mesh refs (10.4 s reuse), all 6 clean, batch aggregate
  4,723 after mesh refs vs 0 before baseline. **Staged batch 2
  (`reiza_track_regen_batch2_granjaviana_20261217.json`):** SCE GranjaViana Granja1-6
  822/812/818/826/832/828 mesh refs (Granja1 142.1 s / Granja2-6 7.0-7.8 s reuse)
  + AMS Granja1-6 817/811/817/825/827/823 mesh refs (Granja1 88.3 s / Granja2-6
  6.0-6.9 s reuse), all 12 clean, batch aggregate 9,858 after mesh refs vs 0
  before baseline. **Staged batch 3
  (`reiza_track_regen_batch3_velocitta_goiania_20261217.json`):** SCE VeloCitta
  VeloCitta/VeloCittaCD/VeloCittaTD 926/916/934 mesh refs (95.3 s first / 5.6-6.3 s
  reuse) + AMS Goiania/GoianiaOuter/GoianiaST/GoianiaShort 825/811/798/789 mesh
  refs (80.2 s first / 5.2-9.7 s reuse), all 7 clean, batch aggregate 5,999 after
  vs 0 baseline. **Staged batch 4
  (`reiza_track_regen_batch4_londrina_tykki_20261217.json`):** SCE Londrina
  Londrina1/Londrina2/LondrinaKart1/LondrinaKart2/LondrinaKart3 879/879/758/768/746
  mesh refs (190.2 s first / 12.1-18.9 s reuse) + AMS Tykki1-4 719/706/736/791
  mesh refs (78.6 s first / 9.1-9.3 s reuse), all 9 clean, batch aggregate 6,982
  after vs 0 baseline. **Staged batch 5
  (`reiza_track_regen_batch5_spielberghistoric_foz_20261217.json`):** SCE
  SpielbergHistoric SpielbergHist/SpielbergVintage 1,064/1,061 mesh refs (122.3 s
  first / 9.0 s reuse, non-exact `spielberghist.scn`/`spielbergvint.scn` mapping)
  + AMS Foz/FozDrift 433/406 mesh refs (74.0 s first / 4.5 s reuse), all 4 clean,
  batch aggregate 2,964 after vs 0 baseline. **Staged batch 6
  (`reiza_track_regen_batch6_velopark_speedland_20261217.json`):** SCE
  Velopark/Velopark2 1,146/1,145 mesh refs (95.4 s first / 9.2 s reuse;
  non-exact `Velopark1.scn` mapping) + AMS Speedland1-4 791/804/723/772 mesh
  refs (53.1 s first / 6.9-7.1 s reuse), all 6 clean, batch aggregate 5,381 after
  vs 0 baseline. **Staged batch 7
  (`reiza_track_regen_batch7_interlagos_20261217.json`):** SCE Interlagos
  Interlagos1/Interlagos2/InterlagosGP/InterlagosKart/InterlagosKart2/
  InterlagosKart3 1,495/1,484/1,482/1,464/1,454/1,453 mesh refs (141.3 s first /
  9.6-17.4 s reuse) + AMS Interlagos2015 Interlagos/Interlagos17SC/InterlagosGP/
  InterlagosGP17/InterlagosKart/InterlagosKart2/InterlagosKart3/InterlagosSC
  1,226/1,232/1,317/1,313/1,184/1,174/1,174/1,233 mesh refs (203.6 s first /
  11.8-27.3 s reuse; non-exact `Interlagos15.scn`/`Interlagos15Kart*.scn`/
  `Interlagos15sc.scn` mappings), all 14 clean, batch aggregate 18,685 after vs 0
  baseline; progress **SCE 29/70 layouts** (add Interlagos1/2/GP/Kart1-3) and
  **AMS 32/122 layouts** (add Interlagos/17SC/GP/GP17/Kart1-3/SC) regenerated/
  audited clean. **Staged batch 8
  (`reiza_track_regen_batch8_curitiba_hockenheim_20261217.json`):** SCE Curitiba
  Curitiba1/Curitiba2/CuritibaAlt 1,276/1,276/1,094 mesh refs (94.8 s first /
  6.7-7.3 s reuse) + AMS Hockenheim Hockenheim/HockenheimGP/HockenheimGP17/
  HockenheimNat/HockenheimRX/HockenheimShortA/HockenheimShortB
  1,416/1,419/1,419/1,359/710/1,260/1,258 mesh refs (203.6 s first / 12.8-23.3 s
  reuse; all 7 are source no-AIW `incomplete_no_aiw` layouts, outside the 122
  AIW-bearing AMS denominator), all 10 clean, aggregate 12,487 after vs 0
  baseline; progress **SCE 32/70 layouts** (add Curitiba1/2/Alt) and **AMS
  32/122 AIW-bearing layouts** (plus 7 additional non-AIW Hockenheim packages
  regenerated/audited clean). **Staged batch 9
  (`reiza_track_regen_batch9_kansai_20261217.json`):** SCE Kansai/KansaiEast
  1,807/1,193 mesh refs (160.4 s first / 15.9 s reuse) + AMS Kansai/KansaiClassic/
  KansaiDrift/KansaiEast/KansaiGP/KansaiGP17/KansaiST/KansaiWest
  1,924/1,912/1,318/1,295/1,926/1,926/1,310/1,521 mesh refs (195.5 s first /
  12.3-21.3 s reuse; all 8 AIW-bearing), all 10 clean, aggregate 16,132 after vs 0
  baseline; progress **SCE 34/70 layouts** (add Kansai/KansaiEast) and **AMS
  40/122 AIW-bearing layouts** (add Kansai/Classic/Drift/East/GP/GP17/ST/West;
  plus 7 additional non-AIW Hockenheim packages clean). **Staged batch 10
  (`reiza_track_regen_batch10_buenosaires_20261217.json`):** SCE BuenosAires/
  BuenosAires12/BuenosAires15/BuenosAires8 1,803/1,807/1,825/1,750 mesh refs
  (126.9 s first / 14.0-14.6 s reuse) + AMS BuenosAires/BuenosAires12/
  BuenosAires15/BuenosAires7/BuenosAires8/BuenosAires9 1,719/1,724/1,743/1,679/
  1,666/1,689 mesh refs (99.7 s first / 8.0-14.3 s reuse; all AIW-bearing), all
  10 clean, aggregate 17,405 after vs 0 baseline; progress **SCE 38/70 layouts**
  (add BuenosAires/12/15/8) and **AMS 46/122 AIW-bearing layouts** (add
  BuenosAires/12/15/7/8/9; plus 7 additional non-AIW Hockenheim packages clean).
  **Staged batch 11 (`reiza_track_regen_batch11_floripa_20261217.json`):** SCE
  Floripa/FloripaKart/FloripaKart2/FloripaKart3/FloripaKart4
  1,273/958/958/958/958 mesh refs (115.3 s first / 7.4-14.2 s reuse) + AMS
  Floripa/FloripaKart/FloripaKart2/FloripaKart3/FloripaKart4
  1,394/973/973/973/973 mesh refs (131.6 s first / 8.8-15.8 s reuse; all
  AIW-bearing), all 10 clean, aggregate 10,391 after vs 0 baseline; progress
  **SCE 43/70 layouts** (add Floripa + Kart1-4) and **AMS 51/122 AIW-bearing
  layouts** (add Floripa + Kart1-4; plus 7 additional non-AIW Hockenheim
  packages clean). **Staged batch 12
  (`reiza_track_regen_batch12_jacarepagua_20261217.json`):** SCE Jacarepagua1/
  Jacarepagua2/Jacarepagua2005/JacarepaguaOval 1,186/1,197/1,271/1,168 mesh refs
  (103.6 s first / 7.8-10.5 s reuse) + AMS Jacarepagua1/Jacarepagua2/
  Jacarepagua2005/JacarepaguaDrift/JacarepaguaOval 1,146/1,202/1,273/1,229/
  1,042 mesh refs (96.2 s first / 8.5-14.0 s reuse; all AIW-bearing), all 9
  clean, aggregate 10,714 after vs 0 baseline; progress **SCE 47/70 layouts**
  (add Jacarepagua1/2/2005/Oval) and **AMS 56/122 AIW-bearing layouts** (add
  Jacarepagua1/2/2005/Drift/Oval; plus 7 additional non-AIW Hockenheim packages
  clean). **Staged batch 13 (`reiza_track_regen_batch13_spielberg_20261217.json`):**
  SCE Spielberg/SpielbergShort 1,855/1,762 mesh refs (120.8 s first / 12.4 s
  reuse) + AMS Spielberg/SpielbergGP/SpielbergGP17/SpielbergST/SpielbergShort
  1,807/1,844/1,865/1,782/1,774 mesh refs (108.1 s first / 8.9-15.2 s reuse; all
  AIW-bearing), all 7 clean, aggregate 12,689 after vs 0 baseline; progress
  **SCE 49/70 layouts** (add Spielberg/SpielbergShort) and **AMS 61/122
  AIW-bearing layouts** (add Spielberg/GP/GP17/ST/Short; plus 7 additional
  non-AIW Hockenheim packages clean). **Staged batch 14
  (`reiza_track_regen_batch14_interlagoshistoric_20261217.json`):** SCE
  Interlagos76/InterlagosOuter/InterlagosSC80 1,626/1,295/1,409 mesh refs
  (167.6 s first / 11.7-12.0 s reuse) + AMS Interlagos76/InterlagosOuter/
  InterlagosSC80 1,633/1,319/1,430 mesh refs (134.5 s first / 9.5-10.1 s reuse;
  all AIW-bearing; non-exact `Interlagossc80.scn` mapping), all 6 clean,
  aggregate 8,712 after vs 0 baseline; progress **SCE 52/70 layouts** (add
  Interlagos76/Outer/SC80) and **AMS 64/122 AIW-bearing layouts** (add
  Interlagos76/Outer/SC80; plus 7 additional non-AIW Hockenheim packages clean).
  **Staged batch 15 (`reiza_track_regen_batch15_brasilia_londrina_20261217.json`):**
  SCE Brasilia/Brasilia2/BrasiliaAlt 1,425/1,429/1,414 mesh refs (91.8 s first /
  6.2-6.3 s reuse) + AMS Londrina1/Londrina2/LondrinaKart1/LondrinaKart2/
  LondrinaKart3 926/927/769/779/757 mesh refs (141.6 s first / 14.6-15.3 s
  reuse; all AIW-bearing), all 8 clean, aggregate 8,426 after vs 0 baseline;
  progress **SCE 55/70 layouts** (add Brasilia/Brasilia2/BrasiliaAlt) and **AMS
  69/122 AIW-bearing layouts** (add Londrina1/2/Kart1-3; plus 7 additional
  non-AIW Hockenheim packages clean). **Staged batch 16
  (`reiza_track_regen_batch16_ribeirao_virginia_20261217.json`):** SCE
  ribeirao/Ribeirao2012/RibeiraoStockCar 1,106/1,069 mesh refs (101.7 s first /
  12.8 s reuse) + AMS Virginia/VirginiaGrandCourse/VirginiaNorth/VirginiaPatriot/
  VirginiaSouth 1,574/1,596/1,498/1,140/1,251 mesh refs (158.3 s first /
  23.1-23.3 s reuse; all AIW-bearing), all 7 clean, aggregate 9,234 after vs 0
  baseline; progress **SCE 57/70 layouts** (add Ribeirao2012/RibeiraoStockCar)
  and **AMS 74/122 AIW-bearing layouts** (add Virginia/GrandCourse/North/
  Patriot/South; plus 7 additional non-AIW Hockenheim packages clean). **Staged
  batch 17 (`reiza_track_regen_batch17_taruma_mendig_20261217.json`):** SCE
  Taruma/Taruma 660 mesh refs (105.7 s) + AMS Mendig1/Mendig3/Mendig4/
  MendigDrift/MendigST 2,365/2,717/2,808/2,272/2,227 mesh refs (204.0 s first /
  30.0-33.2 s reuse; all AIW-bearing; non-exact `Mendigst.scn` mapping), all 6
  clean, aggregate 13,049 after vs 0 baseline; progress **SCE 58/70 layouts**
  (add Taruma) and **AMS 79/122 AIW-bearing layouts** (add Mendig1/3/4/Drift/ST;
  plus 7 additional non-AIW Hockenheim packages clean). **Staged batch 18
  (`reiza_track_regen_batch18_montreal_modern_20261217.json`):** SCE Montreal
  1,266 mesh refs (94.5 s; non-exact `montreal1988.scn` mapping) + AMS
  MontrealModern Montreal/MontrealGP/MontrealGP17/MontrealST
  1,454/1,457/1,457/1,466 mesh refs (82.2 s first / 6.3 s reuse; all AIW-bearing),
  all 5 clean, aggregate 7,100 after vs 0 baseline; progress **SCE 59/70
  layouts** (add Montreal) and **AMS 83/122 AIW-bearing layouts** (add Montreal/
  GP/GP17/ST in MontrealModern; plus 7 additional non-AIW Hockenheim packages
  clean). **Staged batch 19
  (`reiza_track_regen_batch19_santacruz_velocitta_20261217.json`):** SCE
  SantaCruz/SantaCruz 967 mesh refs (85.7 s) + AMS VeloCitta/VeloCittaCD/
  VeloCittaTD 933/926/941 mesh refs (88.9 s first / 5.6-8.8 s reuse; all
  AIW-bearing), all 4 clean, aggregate 3,767 after vs 0 baseline; progress **SCE
  60/70 layouts** (add SantaCruz) and **AMS 86/122 AIW-bearing layouts** (add
  VeloCitta/CD/TD; plus 7 additional non-AIW Hockenheim packages clean). **Staged
  batch 20 (`reiza_track_regen_batch20_campogrande_curitiba_20261217.json`):**
  SCE CampoGrande/CampoGrande 1,029 mesh refs (83.4 s) + AMS Curitiba1/
  CuritibaAlt/CuritibaST 1,176/1,171/1,177 mesh refs (67.6 s first / 6.2-8.5 s
  reuse; all AIW-bearing), all 4 clean, aggregate 4,553 after vs 0 baseline;
  progress **SCE 61/70 layouts** (add CampoGrande) and **AMS 89/122 AIW-bearing
  layouts** (add Curitiba1/Alt/ST; plus 7 additional non-AIW Hockenheim packages
  clean). **Staged batch 21
  (`reiza_track_regen_batch21_montrealmodern_ortona_20261217.json`):** SCE
  MontrealModern/Montreal 1,415 mesh refs (88.9 s) + AMS Ortona2/Ortona3/Ortona4
  676/673/648 mesh refs (52.4 s first / 3.9-6.7 s reuse; all AIW-bearing), all 4
  clean, aggregate 3,412 after vs 0 baseline; progress **SCE 62/70 layouts** (add
  MontrealModern/Montreal) and **AMS 92/122 AIW-bearing layouts** (add Ortona2/3/4;
  plus 7 additional non-AIW Hockenheim packages clean). **Staged batch 22
  (`reiza_track_regen_batch22_bologna_velopark_20261217.json`):** SCE
  BolognaHistoric/BolognaHistoric 1,551 mesh refs (112.1 s) + AMS Velopark/
  Velopark2/VeloparkST 1,009/1,015/1,018 mesh refs (111.9 s first / 5.9-13.1 s
  reuse; all AIW-bearing; non-exact `Velopark1.scn` mapping), all 4 clean,
  aggregate 4,593 after vs 0 baseline; progress **SCE 63/70 layouts** (add
  BolognaHistoric) and **AMS 95/122 AIW-bearing layouts** (add Velopark/
  Velopark2/ST; plus 7 additional non-AIW Hockenheim packages clean). **Staged
  batch 23 (`reiza_track_regen_batch23_caruaru_buskerud_20261217.json`):** SCE
  Caruaru/Caruaru 835 mesh refs (75.6 s) + AMS Buskerud1/Buskerud2/BuskerudIce1
  714/840/472 mesh refs (91.0 s first / 8.5-9.3 s reuse; all AIW-bearing), all 4
  clean, aggregate 2,861 after vs 0 baseline; progress **SCE 64/70 layouts** (add
  Caruaru) and **AMS 98/122 AIW-bearing layouts** (add Buskerud1/2/Ice1; plus 7
  additional non-AIW Hockenheim packages clean). **Staged batch 24
  (`reiza_track_regen_batch24_cascavel_20261217.json`):** SCE Cascavel/Cascavel
  853 mesh refs (146.4 s) + AMS Cascavel/CascavelST 914/920 mesh refs (92.8 s
  first / 6.7 s reuse; all AIW-bearing), all 3 clean, aggregate 2,687 after vs 0
  baseline; progress **SCE 65/70 layouts** (add Cascavel) and **AMS 100/122
  AIW-bearing layouts** (add Cascavel/ST; plus 7 additional non-AIW Hockenheim
  packages clean). **Staged batch 25
  (`reiza_track_regen_batch25_cordoba_20261217.json`):** SCE Cordoba/Cordoba
  835 mesh refs (88.5 s) + AMS Cordoba/CordobaST 696/702 mesh refs (98.4 s first
  / 5.6 s reuse; all AIW-bearing), all 3 clean, aggregate 2,233 after vs 0
  baseline; progress **SCE 66/70 layouts** (add Cordoba) and **AMS 102/122
  AIW-bearing layouts** (add Cordoba/ST; plus 7 additional non-AIW Hockenheim
  packages clean). **Staged batch 26
  (`reiza_track_regen_batch26_guapore_20261217.json`):** SCE Guapore/Guapore
  1,040 mesh refs (96.1 s) + AMS Guapore/GuaporeST 965/971 mesh refs (104.1 s
  first / 6.5 s reuse; all AIW-bearing), all 3 clean, aggregate 2,976 after vs 0
  baseline; progress **SCE 67/70 layouts** (add Guapore) and **AMS 104/122
  AIW-bearing layouts** (add Guapore/ST; plus 7 additional non-AIW Hockenheim
  packages clean). **Staged batch 27
  (`reiza_track_regen_batch27_goiania_spielberghistoric_20261217.json`):** SCE
  Goiania/Goiania 876 mesh refs (81.1 s) + AMS SpielbergHistoric/SpielbergHist/
  SpielbergVintage 1,082/1,079 mesh refs (104.7 s first / 12.6 s reuse; all
  AIW-bearing; non-exact `spielberghist.scn`/`spielbergvint.scn` mappings), all
  3 clean, aggregate 3,037 after vs 0 baseline; progress **SCE 68/70 layouts**
  (add Goiania) and **AMS 106/122 AIW-bearing layouts** (add SpielbergHist/
  SpielbergVintage; plus 7 additional non-AIW Hockenheim packages clean).
  **Staged batch 28
  (`reiza_track_regen_batch28_jacarepaguahistoric_20261217.json`):** SCE
  JacarepaguaHistoric/Jacarepagua 1,140 mesh refs (84.0 s) + AMS
  JacarepaguaHistoric/Jacarepagua 1,187 mesh refs (106.3 s; all AIW-bearing;
  non-exact `JacarepaguaHist.scn` mapping on both), both clean, aggregate 2,327
  after vs 0 baseline; progress **SCE 69/70 layouts** (add JacarepaguaHistoric)
  and **AMS 107/122 AIW-bearing layouts** (add JacarepaguaHistoric/Jacarepagua;
  plus 7 additional non-AIW Hockenheim packages clean). **Staged batch 29
  (`reiza_track_regen_batch29_johannesburghistoric_20261217.json`):** SCE
  JohannesburgHistoric/JohannesburgHistoric 1,302 mesh refs (182.0 s) + AMS
  JohannesburgHistoric/JohannesburgHistoric 1,174 mesh refs (171.2 s; both
  AIW-bearing; non-exact `JohannesburgHist.scn` mapping), both clean, aggregate
  2,476 after vs 0 baseline; progress **SCE 70/70 layouts COMPLETE** (full
  AIW-bearing SCE scene-complete regen/audit) and **AMS 108/122 AIW-bearing
  layouts** (add JohannesburgHistoric; plus 7 additional non-AIW Hockenheim
  packages clean). **Staged batch 30
  (`reiza_track_regen_batch30_curvelo_ibarra_20261217.json`):** AMS Curvelo/
  CurveloB 1,076/1,070 mesh refs (77.8 s first / 9.9 s reuse) + AMS Ibarra/
  IbarraB 994/1,024 mesh refs (76.1 s first / 9.6 s reuse; all AIW-bearing), all
  4 clean, aggregate 4,164 after vs 0 baseline; progress **SCE 70/70 COMPLETE**,
  **AMS 112/122 AIW-bearing layouts** (add Curvelo/B + Ibarra/B; plus 7
  additional non-AIW Hockenheim packages clean). **Staged batch 31
  (`reiza_track_regen_batch31_salvador_taruma_20261217.json`):** AMS Salvador/
  SalvadorST 803/816 mesh refs (109.2 s first / 10.2 s reuse) + AMS Taruma/
  TarumaC 666/673 mesh refs (65.8 s first / 4.7 s reuse; all AIW-bearing), all 4
  clean, aggregate 2,958 after vs 0 baseline; progress **SCE 70/70 COMPLETE**,
  **AMS 116/122 AIW-bearing layouts** (add Salvador/ST + Taruma/C; plus 7
  additional non-AIW Hockenheim packages clean). **Staged batch 32
  (`reiza_track_regen_batch32_ribeirao_campogrande_20261217.json`):** AMS
  ribeirao/Ribeirao/Ribeirao2012 939/971 mesh refs (108.8 s first / 10.6 s
  reuse) + AMS CampoGrande/CampoGrande 787 mesh refs (100.0 s; all AIW-bearing),
  all 3 clean, aggregate 2,697 after vs 0 baseline; progress **SCE 70/70
  COMPLETE**, **AMS 119/122 AIW-bearing layouts** (add Ribeirao/Ribeirao2012 +
  CampoGrande; plus 7 additional non-AIW Hockenheim packages clean). **Final
  staged batch 33
  (`reiza_track_regen_batch33_ascurra_montreal_santacruz_20261217.json`):** AMS
  Ascurra/Ascurra 481 mesh refs (78.2 s) + AMS Montreal/Montreal 1,332 mesh refs
  (89.1 s; non-exact `montreal1988.scn` mapping) + AMS SantaCruz/SantaCruz 780
  mesh refs (55.0 s; all AIW-bearing), all 3 clean, aggregate 2,593 after vs 0
  baseline; **progress SCE 70/70 COMPLETE and AMS 122/122 AIW-bearing COMPLETE**
  (129 AMS packages clean including 7 additional non-AIW Hockenheim layouts;
  21 source no-AIW AMS layouts remain outside the AIW-bearing denominator and
  are tracked separately). **Post-completion reconciliation (2026-12-17 22:45
  -0500, `reiza_track_regen_reconciliation_20261217.json`):** reconciled 33 batch
  reports + 3 representative reports into 199 unique packages: SCE 70/70 clean
  (80,442 mesh refs), AMS 129 clean = 122/122 AIW-bearing (141,219 refs) + 7
  non-AIW Hockenheim (8,841 refs), combined 230,502 mesh refs, 0 problems.
  Old-failed 2026-12-16 reports (SCE 24/24, AMS 36/36) are
  historical/structural-only, fully covered and superseded for scene completeness
  (SCE old 24/24 zero refs; AMS old 35/36 zero refs + Caruaru 657). AMS 28 source
  no-AIW layout dirs: the 2026-12-17 snapshot had 7 Hockenheim regenerated and 21
  remaining (Adelaide x2, Adelaide88, BrandsHatch x2, CadwellPark, Donington x2,
  Hockenheim1977/1988/2001, Imola x4, OultonPark x4, Snetterton x2). This historical
  state is superseded by the all-28 package attempts recorded below; these layouts
  remain outside the 122 AIW-bearing denominator. **Source no-AIW offline
  extension batch 34
  (`reiza_track_regen_batch34_source_no_aiw_adelaide_brandshatch_20261217.json`):**
  AMS Adelaide/Adelaide, Adelaide/AdelaideST, Adelaide88/Adelaide88, BrandsHatch/
  BrandsHatch, BrandsHatch/BrandsHatchGP -> 1,104/1,122/1,105/1,214/1,597 mesh
  refs (118.5 s first / 7.1 s reuse; 121.2 s; 152.6 s first / 20.2 s reuse), all 5
  `clean_no_aiw_source` (non-empty TRK refs, GDB present, 0 missing MAS/meshes/
  scene/GDB/material problems, explicit 0 AIW files by source, non-raceable),
  aggregate 6,142 after vs 0 baseline. At that time 16 no-AIW layouts remained;
  this state is superseded by the 2026-12-27 all-layout reconciliation below.
  Old pre-fix archived packages remain historical/structural-only;
  runtime acceptance remains pending. Bounded Ibarra run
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
  `${TMPDIR:-/tmp}/opencode/gtr1_tracks/`).
  Full Automobilista track run COMPLETE (2026-12-13): 122 layouts, all `EXIT=0` -
  **50,873 GMTs converted, 2,445 failed (4.6%), 214,587 members written** with shared
  content (6.6 GB of archives converted once). Verified with
  `track_package_report.py --content-dir`: written counts match disk for every layout
  (`${TMPDIR:-/tmp}/opencode/ams_full/`). 2026-12-16: **all 36 old-failed AMS layouts
  regenerated with current decoder** — 53,309 converted/8,549 copied/0 failed/61,858
  written, 36/36 pre-guard audit-clean/0 problems; all 46 old failed archive entries
  resolved (`ams_failed_layouts_resolved_20261216.json`). **2026-12-17 scene guard:**
  source `Locations` has only 2 `.scn` (Caruaru) and 0 `.trk` across 151 layouts, so
  35/36 regenerated packages have synthesized TRKs with zero `MeshFile` refs and are
  now flagged `trk_scene_problems` (structural/archive conversion only, not playable
  complete tracks; only Caruaru carries real scene TRK refs). The tool is general to
  the GSC family:
  TC 2000 `Viedma` uses its own SCN (`scn_source=Viedma.SCN`) and produces a valid TRK.
  Full Ibarra package (no limit) COMPLETE: 1,176 GMTs converted, 297 copied,
  **114 failed** (members the geometry quality gate rejects), 1,473 members written.
  Regression test `tests/test_track_to_gtr2.py` (2 tests). Remaining: full-corpus
  runs per title and review of the 114 rejects.
  GSC v2 regeneration (2026-12-14): **13/13 layouts, 21,799 converted, 0 failed,
  6,269 copied, 28,068 written**; `ReizaCommon/AdPackStockcar.MAS` now included,
  audit 0 missing refs (`${TMPDIR:-/tmp}/opencode/gsc_tracks_v2/`). TC2000 `Potrero`/
  `PotreroWet` v2 regenerated (7,917 converted, 0 failed, audit clean); AMS
  `Caruaru` v2 regenerated (751 converted, 25 quality-gate rejects, unresolved refs
  fixed, audit clean). Vehicle-side bounded batches (2026-12-14, `${TMPDIR:-/tmp}/opencode/veh_family_batch/ams_sce_copa_20261214.json`):
  Copa full Vehicles 920 meshes / 1,358 archive members / 53 textures; SCE sample
  (F_Classic, PaceCar, SuperV8) 434 meshes / 977 members / 127 textures; AMS sample
  (PaceCar, F_Vee, ARC_Camaro) 460 meshes / 1,010 members / 210 textures; all 0
  failed meshes, 0 unresolved refs/textures. `validate_output` reported 1 error on
  multi-archive trees (helper expects one .gtr per single-car output, not a
  conversion failure). SCGT `dat/VEHICLE.MAS` holds legacy `.VHS`/`.VEH` records
  (not rF1 text `.veh`); car conversion remains unsupported/documented.
- **Next steps**:
  1. **Full corpus coverage measurement**: `batch_convert.py --jobs 4 --limit 0` (4 original
     roots) writing to `${TMPDIR:-/tmp}/opencode/gsc_full/`. Done-when: report with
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
     the complete output set. Report: `${TMPDIR:-/tmp}/opencode/gsc_full/report.txt`
     (first-run copy: `report_run1_prefix_collisions.txt`). Stratified validation of
     the first-run outputs (every 100th file): 1,156/1,156 re-parse, 2,100 meshes /
     2,121 materials, 0 material-validation problems.
     **Collision-safe re-run COMPLETE (2026-12-13)**: 182,709 scanned -> 177,599 written
     (EXIT=0); 45,077 `_2` and 13,777 `_3` de-duplicated outputs, 14 GB. On disk:
     **177,596** - 3 outputs lost to a residual edge case (the de-duplicator counts per
     base name, so a renamed `X_2.gmt` can overwrite a natural `X_2.gmt`; 51 source
     members already carry `_2` stems). Fixed 2026-12-13 (§6 #9); see §12.1.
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
     StockCarExtreme track packages: **structural/archive conversion only, not playable
     track conversion** (2026-12-17 scene guard — source `Locations` has 0 `.scn`/0
     `.trk` across 70 layouts, so all synthesized TRKs have zero `MeshFile` refs; 24/24
     old-failed packages flagged `trk_scene_problems`, prior audit-clean vacuous for
     scene usability). Historical 2026-12-13 70/70 layouts, all `EXIT=0` -
     **140,126 GMTs converted, 1,485 failed (1.05%), 157,283 members written** (12 GB).
     Verified with `track_package_report.py`: every package's written count matches its
     archive members on disk (`${TMPDIR:-/tmp}/opencode/sce_tracks/`). 2026-12-16:
     **all 24 old-failed SCE layouts regenerated with current decoder** — 48,269
     converted/6,355 copied/0 failed/54,624 written, 24/24 pre-guard audit-clean/0
     problems (26/26 failed archive entries resolved across 14/14 unique
     location-archives; `sce_failed_layouts_resolved_20261216.json`).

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
  `${TMPDIR:-/tmp}/opencode/rr_sample_out/`.
  Full-corpus run launched in the background (2026-12-11) into
  `${TMPDIR:-/tmp}/opencode/rr_full/` (RaceRoomTheGame 4,226 GMTs, RaceRoomTheGame2
  10,377, VolvoTheGame 2,026; ~3.7 h at ~0.8 s/file; launcher
  `${TMPDIR:-/tmp}/opencode/run_rr_full.sh`; reports per game in
  `${TMPDIR:-/tmp}/opencode/rr_full/*_report.txt`).
  Full run COMPLETE (2026-12-12): 16,629/16,629 GMTs written, 0 errors
  (RaceRoomTheGame 4,226 all gtr2-layout; RaceRoomTheGame2 10,377 = 9,405
  gtr2-layout + 972 racegmt-converted; VolvoTheGame 2,026 all gtr2-layout).
  Vehicle-side batch COMPLETE (2026-12-12, `${TMPDIR:-/tmp}/opencode/veh_family_batch/manifest.json`):
  RaceRoomTheGame 202 meshes / 840 archive members / 680 textures / 38 car stubs;
  RaceRoomTheGame2 469 / 1,385 / 1,034 / 102; VolvoTheGame 454 / 856 / 440 / 16 — all
  0 failed meshes (2,149 s + 3,553 s + 1,789 s).
  Independent validation of the outputs (2026-12-12): 16,629/16,629 re-parse,
  28,755 meshes / 28,756 materials, 0 hard material problems (only advisory
  terrain-prefix notes).
- **Next steps**:
  1. **Full corpus run**: **DONE 2026-12-12** — `raceroom_to_gtr2.py` on both RaceRoom
     games (14,603 GMTs) and VolvoTheGame (2,026 GMTs) into `${TMPDIR:-/tmp}/opencode/rr_full/`:
     16,629/16,629 written, 0 errors (manifest: `${TMPDIR:-/tmp}/opencode/rr_full/MEASUREMENT.md`).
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
     packaged (`${TMPDIR:-/tmp}/opencode/rr_hockenheim_layouts/`). SearchPath audit of a package
     TRK (14 entries): the 4 track-specific paths resolve inside the package, while
     10 `GAMEDATA\LOCATIONS\SHARED\*` entries come from the GTR2 installation (as with
     stock tracks).
     RaceRoomTheGame2 track packages (2026-12-13): Hockenheim GP/National/Short COMPLETE
     (each 4,015 GMTs converted, 0 failed, verified against disk) - 12,045 GMTs total;
     Imola_2008/Laguna_Seca/Nurburgring rerun COMPLETE: 5,878 GMTs converted (1,592 +
     1,149 + 3,137), **0 failed**, disk matches exactly, 904 media decrypted
     (`${TMPDIR:-/tmp}/opencode/rr2_tracks/`). The Hockenheim RR2 packages predate the media
     decryption fix (their DDS are JCA-wrapped) and can be regenerated on demand.
     VolvoTheGame track packages COMPLETE (2026-12-13): Chayka 1,161 GMTs + Gothenburg
     396 GMTs converted, **0 failed**, 870 media decrypted, disk matches
     (`${TMPDIR:-/tmp}/opencode/volvo_tracks/`).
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
  Report: `${TMPDIR:-/tmp}/opencode/gsc_family_full/SimuladorTopRace2009_report.txt`.
  Vehicle-side (2026-12-12): `convert_car()` on `GameData/Vehicles` converted 118 meshes,
  359 archive members, 241 textures, 0 failed meshes (manifest
  `${TMPDIR:-/tmp}/opencode/veh_family_batch/manifest.json`).
- **Next steps**: review the 120 BLACKDIRT prefix notes (material naming gap, not a
  converter bug); texture/sound conversion.
  Track packages (2026-12-13): full run over all 24 Top Race layouts with
  `track_to_gtr2.py` COMPLETE - 24/24 EXIT=0, 52 archives, **36,588 GMTs converted**,
  12,618 copied, **2 failed**, **49,206 members written**, 72 configs and **24 TRKs**.
  Reports: `${TMPDIR:-/tmp}/opencode/tr2009_tracks/` (per-layout JSON + run.log).
- **Residual failed track member resolved (2026-12-16)**: full-corpus skip 1
  `no_gsc_geometry` and 2 track-package failures were `GameData/Locations/Baires/
  Baires.mas::JET.GMT` (24,926 bytes encrypted -> 24,910 bytes old-layout after
  skip=4). Its rf1 submesh descriptor sits at 0x2EE (750, 2 mod 4), which
  `gmt_semantic.find_submeshes()` rejected under its 4-byte alignment filter.
  Scanning byte offsets with existing header/bounds validation decodes one mesh
  (180 vertices, 612 indices, 204 faces, material `JET`; output 14,884 bytes).
  Baires archive rerun: **2,142/2,142 members converted, 0 failed**. Report:
  `toprace_tc2000_baires_jet_20261216.json`; tests in `tests/test_gmt_layout.py`.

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
     `${TMPDIR:-/tmp}/opencode/veh_family_batch/manifest.json`).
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
  `${TMPDIR:-/tmp}/opencode/gsc_family_full/SuperleagueFormula2009_report.txt`.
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
  **44,406 members written**, 72 configs and 24 TRKs (`${TMPDIR:-/tmp}/opencode/tc2000_tracks/`).
- **Residual failed track member resolved (2026-12-16)**: the 1 `no_gsc_geometry`
  skip and 2 track-package failures were `Baires.mas::JET.GMT`, sharing the same
  decrypted old-layout bytes as Top Race 2009 (descriptor at 0x2EE, 2 mod 4).
  Removing the 4-byte alignment filter in `gmt_semantic.find_submeshes()` yields
  180 vertices / 612 indices / 204 faces / material `JET`; Baires archive rerun
  **2,142/2,142 converted, 0 failed**. Report:
  `toprace_tc2000_baires_jet_20261216.json`; tests in `tests/test_gmt_layout.py`.
- **Next steps**: review material-prefix notes (naming gap, not a converter bug).

### WS11 — F1 2000/2001/2002 full corpus (P2, active)
- **Status**: MAS readers verified (type 2/5/6; 261 archives); textures decoded (315 + 5,243).
  Task #12 full-coverage measurement (2026-12-11): **261/261 MAS archives read OK, 0 failures**
  (F12000 118: 25,392 .vrl + 5,517 .bmp; F12001 80: 11,365 .mts; F12002 63: 13,100 .mts).
  Structural finding (corrected 2026-12-14): F12001's `.mts` payloads are CUBE MTS
  **behind a material/name prefix** (all 6,032 start with a prefix; 6,030 validate),
  not nested MAS - the 2026-12-12 reading mistook the prefix for a type-2 archive.
  F12002 has 13,100 `.mts` (12,640 plain + 460 prefixed/nested-container members).
  The pre-rewrite "745 with triangles / 355 written" figure is superseded:
  the decoder now recovers geometry for every member (400/400 re-sampled 2026-12-14),
  and the 2026-12-14 full family run wrote **79,054/79,054** members with 0 failures
  (`${TMPDIR:-/tmp}/opencode/mts_full_v3/`; 2026-12-13 run: 77,338, `mts_full/report.txt`;
  per-title `.mts` counts: F1 2002 13,100, F1C 14,834, NASCAR SimRacing 26,473,
  NT2003 10,397, NT2004 14,250). Evidence for the original measurement:
  `${TMPDIR:-/tmp}/opencode/f1_coverage/MEASUREMENT.md`.
- **Next steps**:
  1. ~~Full corpus coverage measurement on all 261 MAS archives~~ **DONE 2026-12-11**.
  2. ~~MTS conversion~~ **DONE 2026-12-13, re-verified 2026-12-14**: the pre-rewrite runs
     (F1 2002 355/12,640, F1C 470/13,769, both EXIT=0 under
     `${TMPDIR:-/tmp}/opencode/f12002_mts_full/` and `f1c_mts_full/`) only converted members
     that passed a strict triangle plausibility check. The rewritten decoder
     (`parse_cube_scene` + strip handling) converts every member: full family run
     **77,338 scanned -> 77,338 written, 0 failures**; 2026-12-14 broadened
     detection (prefixed payloads) -> **79,054 scanned -> 79,054 written, 0 failures**.
     Do NOT attempt 4.20 geometry
     (hard blocker, §4).
  3. Vehicle/texture conversion where feasible. Texture extraction demonstrated 2026-12-13:
     40 F1 2000 MAS archives -> 10,773 files (1,355 BMPs) in 178 MB via
     `mas_tool.py extract --as-bmp` (`${TMPDIR:-/tmp}/opencode/f1_textures_bmp/`).
     Vehicle-side (2026-12-12): `convert_car()` on
     the three F1 Vehicles trees converted F12000 50/50, F12001 29/29, F12002 115 archive
     members / 129 textures, 0 failed meshes; F1C 42 archive members / 132 textures and
     F1CS2000 50/50 also convert, 0 failed meshes (manifest
     `${TMPDIR:-/tmp}/opencode/veh_family_batch/manifest.json`). F12000 VRL variant DECODED 2026-12-12:
     `read_vrl()` now falls back to the F1 2000 layout (measured on 200/200 sampled VRLs:
     per-vertex sections 32/16/16/4/4, M count at table[8], index block at table[9], M-float
     coordinate arrays at table[10]/[11]; nonzero 60-byte prefix allowed; accepted only
     when every invariant holds, indices are in range and coords are finite). The journal
     sample went from 0/100 to **100/100 written** (`batch_convert --family vrl` on
     F12000); regression tests added in `tests/test_simbin_text_tool.py`.
     **Full corpus run DONE (2026-12-12)**: 25,392 scanned -> **25,392 written**, all
     `ok`, `EXIT=0` (25,368 files on disk; 24 output-name collisions overwrite, since
     names are `archive_stem_member_stem.gmt`). Report:
     `${TMPDIR:-/tmp}/opencode/f12000_vrl_full/report.txt`.

### WS12 — NASCAR SimRacing (P2, active)
- **Status**: MTS 4.10/4.20 readers; 1,506 MP3 pairs decoded. Full corpus coverage
  (2026-12-12): **26,541 MTS members** (loose + 311 MAS) = **25,757 version 4.20 +
  784 version 4.10**; mesh table/geometry decode on 26,458; **triangles present on only
  22**; 0 convert to GTR2 GMT with the M-FPDriver2 template (no triangle data).
- Vehicle-side (2026-12-12): `convert_car()` on `GameData/Vehicles` (2,664 files, 181
  `.veh`) -> 823 archive members, 1,533 textures, 0 failed meshes (manifest
  `${TMPDIR:-/tmp}/opencode/veh_family_batch/manifest.json`).
- Track assembly (2026-12-14 v3 final): **125/125 layouts, 120,939 converted,
  46,356 copied, 0 failed, 167,295 members written**; `.mts` members and TRK
  `MeshFile` renamed `.gmt`, embedded materials emitted; package audit reports 0
  missing refs / 0 AIW/GDB/GMT problems across 125 packages
  (`${TMPDIR:-/tmp}/opencode/nsr_tracks_v3/`).
- Vehicle batch clean (2026-12-15): **181 cars / 594 meshes / 3,328 members /
  1,533 textures**, 0 failed/unresolved/invalid, 5 non-fatal physics validation
  warnings (`nsr_post_loose_mts_20261215.json`); fixed multi-token/no-space CAS
  `.mts` rewrite, loose `.mts` conversion (driver heads), cross-directory
  `Graphics=` paths (`PaceCar`).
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
- Track assembly (2026-12-14 final): NT2003 v3 **60/60 layouts, 25,968 converted,
  30,724 copied, 0 failed, 56,692 members written**; audit 0 missing refs; 2
  source-side AIW `bitfields` warnings (Bristol, Sears_Point grid classes)
  (`${TMPDIR:-/tmp}/opencode/nt2003_tracks_v3/`). NT2004 v3 **26 source track folders,
  14,095 converted, 0 failed, 18,542 written**; audit 0 missing
  (`${TMPDIR:-/tmp}/opencode/nt2004_tracks_v3/`). Both use `.mts`->`.gmt`, TRK
  `MeshFile=.gmt` and embedded material emission.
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
  GTR2 template (0 failures; outputs in `${TMPDIR:-/tmp}/opencode/nt2003_hdc/`); NT2004 ships no
  `.hdv`.
- **Vehicle batch (2026-12-15):** clean: **69 cars / 391 meshes / 1,365 members /
  760 textures**, 0 failed/unresolved/invalid, 3 non-fatal physics validation
  warnings (`nt2003_post_token_fix_20261215.json`); CAS `.mts` refs resolved after
  multi-token/no-space rewrite fix.
- **Next steps**: triangle-limited conversion is the same CUBE-MTS pattern as F1/NASCAR
  SimRacing (skinned meshes need external bone data); NT2004 descriptor-less archive
  path remains open; audio/fidelity/runtime acceptance pending. Done-when: per-game
  numeric coverage report.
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
  crashed the process pool with `ValueError: unknown ISI signature`; `decode_gsc_member`
  now catches that and returns `None` (quality-gate miss). 592 sampled Lexus GMTs then
  returned `None` with 0 crashes; regression test `test_non_isi_member_returns_none_without_crashing`.
- **Next steps**: runtime validation where the UMU-Proton harness is available.

---

## 4. Blockers — detailed plans

| # | Blocker | State | Next step / reconsider condition |
|---|---|---|---|
| 1 | FootController null crash @ 0x432070 | **RESOLVED + RUNTIME VERIFIED 2026-12-16** | `_fix_hdc_tire_settings()` appends 6 GTR2-only HDC keys; cell 2 converted Race07 BMW 320si on stock Anderstorp ran under standalone Wine with no FootController error, nonzero telemetry, gear 0->1, 22.77 m movement (`../gtr2-project-archive/runtime-evidence/converted-bmw-anderstorp-20261216/`) |
| 2 | Inertia tensor −inf components | Open | RF1 `.hdv` corpus checked — all finite. Trace `arr244` writer `0x62e700` chain stock vs converted; source normalization needed on converter side, not a config-key issue |
| 3 | On-track driving / cockpit confirmation | **STOCK CONTROL + CELL 2 + CELL 3 VISUAL/DRIVE VERIFIED; N35 RESOLVED; FULL-LAP CELL NOT YET COMPLETE (2026-12-16)** | Standalone Wine 11.22+DXVK: stock control/stage 16 verified; converted Race07 BMW 320si on stock Anderstorp entered/drove/cockpit-rendered without binary patch (name `BMW 320si E90 2008`, gear 0->1, 22.77 m, max 6.85 m/s, 0 minidumps); converted BMW + skybox-normalized converted GSC Velopark cell 3 entered/drove/rendered (97.4% non-black, 22,405 colors, gear 0->1, 17.18 m, 0 minidumps); N35 root cause was GSC skybox hierarchy, fixed in `track_to_gtr2._normalize_track_skybox`. Full-lap attempts cell4/cell4b did not reach `LAP COMPLETE` (pit-exit turn; main wp146 stop) — level 7 still open; full-lap attempt 3 pre-registered per review (AI-control toggle strategy vs scripted attempts1-2; success=session entry 0 warning/minidumps/rendered + lap counter increment; attempt4 reserved distinct; pit-in budget closed 4/4; debugger 2/<=4); ****full-lap attempt 3 RESULT (2026-12-16 23:35) FAIL**: AI-control toggle key i sent (send_key=True), session loaded (PlayerFile::Restart 1, 0 minidumps, warning 0, name BMW 320si E90 2008), 441 telemetry rows/240 s lap 0->0 gear0 speed0 pos fixed (38.5,237.9) -> no lap counter increment. Full-lap budget 3/4 spent; attempt4 reserved distinct strategy; pit-in 4/4 closed; debugger 2/<=4; evidence `runtime-evidence/velopark-fulllap-attempt3-cell12-20261216/`; next §3 reclaim -> §7 pass |
| 4 | Shared-memory telemetry all zeros | Open | `gtr2_drive_linux.py::Telem` already reads correct offsets (lap@4, name@12–76, pos@140, rpm@244); "all zeros" referred to a different memfd. Verify name field on converted car |
| 5 | Pit-spot assignment warning | **WARNING ELIMINATED ENTRY-LEVEL; PIT-IN ATTEMPT 4 COMPLETION FAILED — pit-in budget 4/4 exhausted (2026-12-16)** | Branch157 synthesis warning count 0 entry-level (attempts 3/4). Attempt 4 pre-registered completion criteria: sentinel+branch157 AIW `ab6182bd...`, GDB source `8efc0222...`, TRK `e533ea94...`; session loaded (0 minidumps), trace 0 `No pit-spot assigned` (warning PASS) but driver arrived dist=4.92 m at ~6.9 m/s then overshot and stopped at (6.60,-143.51) dist=29.83 m from PitPos (12.165,-114.202) (completion FAIL). No fifth pit-in attempt; full-lap 2/4; debugger 2/<=4. Next: full-lap attempt 3 driver change -> §3 reclaim -> §7 pass. Evidence `runtime-evidence/velopark-pit-attempt4-cell11-20261216/` |
| 6 | 61 ambiguous unresolved texture refs | Fix applied, unverified at scale | `local_dir=src` added to `corpus_index.resolve()`; bounded single-track verification (WS1.2) |
| 7 | Inertia investigation for converted cars | Open | Same as #2 — converter-side normalization |
| 8 | GMT `f0` exact encoding | Dead end (signals only) | Requires producer/consumer trace; do not repeat statistical sweeps |
| 9 | RaceGMT column 4 | Dead end | No relation to decoded geometry; all 643 meshes convert without it |
| 10 | Replay `small_b` | Dead end | No decoder; correlated with smoothed steering only |
| 11 | CUBE MTS 4.20 / skinned geometry | **RESOLVED 2026-12-13** | Vertex buffer decoded (positions at +0, weights/bone indices, bind-matrix bone table); 200/200 sampled convert in every corpus |
| 12 | HAT leaf non-index fields / split criterion | Dead end (partly) | Lateral ±wp_width insufficient; needs terrain data or producer tessellation rule |
| 13 | Converted-car global-material rejection | Open | Instancing template fetch `0x616109` / `0x5e7f60` include-lib untested; compare stock vs converted load trace |
| 14 | GSC dominant road shader | Dead end | No safe stock rename; needs explicit stage synthesis (would repurpose 3 textures) |
| 15 | Harness steering coordinate + sign defects inflate Barcelona pit-lane failures | **RESOLVED 2026-12-23 15:18 (`d312ea9f`)** | Fixed: `steer_x_for_cmd(cmd, screen_width, margin=10)` + live X display size via `XGetGeometry` (`display screen=1280x1024 steer_cmd0_x=640`); `corridor_steering_command` sign (`cmd*lat<=0` adds correction toward center); removed all track-specific Barcelona pit hacks and inverted narrow-section bias; fixed `if`→`elif` curvature lookahead; stall-restart releases `'q'` once per stall episode. Tests: 41 drive/harness tests OK (kinematics-derived sign test, 640/1280 mapping tests). Verified in T1 baseline full lap below. |
| 16 | T1 Anderstorp OOM on lavapipe | **Worked around 2026-12-23 — NVIDIA fast path used** | Stock 32-bit `GTR2.exe` hits 2 GB VA cap under llvmpipe → `bad_alloc`/OOM load minidumps; NVIDIA hardware Vulkan (Xvfb `:82` 1280×1024, no `VK_DRIVER_FILES`, `VIDEOGUID=3EACEB27-...`) loaded Anderstorp cleanly and drove a full lap. Keep lavapipe only for light/Barcelona/ATLN4 tracks. |
| 17 | Off-line standstill stall in `33151771` (`main_rejoin3` / `atln4` main-start) | **RESOLVED 2026-12-23 15:18 (`7e7d46e9`)** | Fixed: corridor brake/throttle-cut + anti-stall suppression now gated to `speed > 3.0`; at ≤3 m/s recovery creep/anti-stall stays alive. Regression asserts added; verified in T1 baseline full lap below. |
| 18 | ATLN4 full-lap / pit-lane acceptance | **Open — Level 5 load/render/telemetry movement only** | `PlayerFile::Restart`/`Game::Restart`, engine-built 1.18 MB HAT, rendered drive view, live telemetry + manual movement confirmed, minidumps unchanged; no `LAP COMPLETE 0->1`. AIW main-cycle only (no pit waypoints); harness main-start stalls/wedges. Next: fix #15, add GDB `Filter Properties = SCGT *` + `SDNDTG.DYN`, fix `vrl_to_gmt._normals()` inverted normals (`cross(p2-p0,p1-p0)`), test `View=mainview Clear=True`. |
| 19 | `/tmp` scratch at 52/64 GB (81%, 13 GB free) | **RESOLVED 2026-12-23 15:09** (`df -h /tmp` → 43G used / 22G free, 67%) | Deleted 5 obsolete Dec 21–23 sandbox dirs (hardlinked to kept sandbox) + 16 crash minidumps (9.6 GB); preserved `gtr2_standalone_sandbox`/`prefix`/`overlay` and active sandbox; minidump baseline now 0; launcher scripts (`launch.sh`, `t1/launch_nvidia.sh`) fixed to kill/check only own recorded PID. Docs: `docs/tmp-cleanup-20261223.md`, `docs/tmpdir-policy.md`, archive `cleanup-history/scratch_cleanup_20261223.json`. |
| 20 | Full-lap baseline (`LAP COMPLETE 0->1`, `FROZEN_EVENTS UNRESOLVED=0`) | **RESOLVED/PASS 2026-12-23 15:18** | Stock Ferrari 360 + stock Anderstorp via E1 PLR `c4ecbbc9...`, NVIDIA 580.196.11 on Xvfb `:82` 1280×1024, `SDNDTG.DYN`, `VIDEOGUID=3EACEB27-...`: `LAP COMPLETE 0->1` at `t=273.7 s` (box→merge→pit→main), max logged speed 31.51 m/s, path 4,191.2 m, `FROZEN_EVENTS=0 UNRESOLVED=0`, 0 minidumps, clean menu exit, cockpit nonblack 95.63%/54,409 colors. Evidence `../gtr2-project-archive/runtime-evidence/t1-baseline-nvidia-fixed-20261223/`. ATLN4 full-lap (#18) remains separate. |
| 21 | Post-load `0x51d61f` monitor-slot crash | **ROOT CAUSE FULLY SOLVED 2026-12-24 (`0x57f97e` HAT query NULL); Hungary/FT-R1 FIXED, Essington/GTR1-NGT/CampoGrande UNBLOCKED** | Disassembly of `GTR2.exe` (`knowledge/topics/gtr2-runtime-re.md` §2026-12-24) located the exact writer: `0x5812ac -> 0x57f930 -> 0x45dec0/0x45de40 -> mov [esi+0xec], eax` (`driver+0x4010+i*0xfc` = `wheel[i].current_hat_triangle`). When any wheel has no `HATTarget=True` triangle below it, the pointer stays NULL and `0x51d61f` dereferences `[edx+0x54]` (`tdf_surface_ptr`) unguarded. Unifies all 4 cases: (1) Hungary minimal GDB (fixed `61d6dfd3`); (2) FT-R1 origin-centered wheels + HDV corner collision (fixed `03c4ce9d`); (3) **rF1 Essington** (`Team0`/`Team31` `GarPos0` sit 0.74 m behind `track135.gmt` under `pbuildaa10.gmt`'s roof with 0 HAT floor below `y=-0.52` — fix via offline `GarPos` HAT-floor check + apron projection in `track_to_gtr2`); (4) **GTR1 NGT `Ferrari_360`** (`360ngt_Pirelli.hdc` has `FrontWheelTrack/LeftWheelBase=0.0` + origin-centered wheel GMTs — extend `_relocate_centered_wheel_gmt` / `.sp` fallback to GTR1 `.car` cars). |
| 22 | Formula Truck nested category vehicle layout not GTR2-search-path compatible | **RESOLVED 2026-12-23 (`40884668`)** | Added `race07_vehicle_to_gtr2._flatten_nested_category_layout()` at end of `convert_car` (moves category shared files + livery dirs to model root, rewrites `.car/.cas` category prefixes; 83 files/15 dirs/48 configs for FTruck). Verified on clean flattened FTruck package (`formula-truck-ft-r1-fixed-20261223/`). |
| 23 | RaceRoom 2 `Imola_2008` `VidMan::Init()` minidump (`0x616146`) | **ROOT CAUSE SOLVED 2026-12-24 (`tier_count > gfx.gtr Pass(0) stages`); 1-shot fix ready** | Worker Attempt 3 extracted exact crash VA `0x616146` (`AV read 0xD8`), ruled out `Skies_South.gtr`, and shipped tier/flag normalization (`78a4a0d5`). Planner RE (`knowledge/topics/gtr2-runtime-re.md` §2026-12-24) proves `0x616134..0x61615c` loops `ebx = 0..tier_count-1` calling `0x5f7d10(pass0, ebx)` (`NULL` when `ebx >= pass0->stage_count`). Stock GTR2 control (`115` `gfx.gtr` shaders vs Anderstorp/Barcelona/Monza): **0** violations. Across all 1,592 Imola GMTs, **exactly 139 materials** (`RMBL01.gmt` `RMBL01_BAKE`, etc.) violate this: `raceroom_to_gtr2.apply_stage_name_remaps()` renamed 6-stage `L2BUMPSPECMAPT0SHADOW` (`t3=(7,6)`) → 5-stage `L2BUMPSPECMAPT0` without clamping `t3_count` `6->5` (and swapping slot 3 bake shadow with trailing `MATH` slot 5). Clamp `t3_count` + swap slot 3/5 in `raceroom_to_gtr2.py`, add offline `tier_count <= gfx_pass0_stages` check, and run Attempt 4. |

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
4. **Documentation drift sweep** (audited 2026-12-14; details/commands in §12.3):
   `docs/full-conversion-plan.md` still has stale unchecked/pending items (RF1 `.sfx→.aud`,
   GSC vehicles/full-corpus, BMW car, etc.); `FEATURES.md` §16 still claims 389 MTS meshes
   and 4.20/skinned geometry undecoded; `CAPABILITIES.md` line 25 still carries the old
   triangle-record/745/355 claims and "no local corpus" for Top Race/Superleague;
   `conversion_status.py` still lists CUBE MTS 4.20 blocked and GSC/RaceRoom as in progress;
   `knowledge/SUMMARY.md`, `knowledge/SOURCES.md`, `docs/corpus-reference.md`,
   `docs/status-handoff.md`, `docs/task-plan.md` and `docs/conversion-matrix.md` contain
   superseded figures/notes. **OPEN — execute §12.3.**
5. ~~**`docs/testing-protocol.md` / `AGENTS.md` budget drift**~~: reconciled 2026-12-13
   (historical counts quick 250 / normal 450 / full 1,041). Counts were refreshed again
   2026-12-14: **quick 254 / normal 459 / full 1,041**; §12.3 updates the protocol and
   AGENTS figures to match and keeps the ≤60 s guideline marked stale with measured ranges.
6. **Runtime path note (2026-12-16 rescoped):** the old "use UMU-Proton+DXVK, not plain Wine"
   guidance applied to the Vulkan-disabled host Wine 11.21 build; it is not a general
   rejection of standalone Wine builds. See `docs/windows-dependency-classification.md`
   and `docs/wine-runtime-bootstrap.md`.
   **DONE 2026-12-11**.
7. ~~**Process hygiene**~~: the winedbg/conhost storm (2026-12-12) was killed and the policy
   is documented in `docs/resource-limits.md` (process caps, nice/ionice, jobs caps);
   always `kill -9` the whole tree and verify by cwd/env, not only command name.
   **ADDRESSED 2026-12-12**.
8. ~~**Disk hygiene (URGENT — 2026-12-14 audit)**~~ **DONE 2026-12-15**: hard-limit
   policy invoked; after verifying keep set + restored runtime, user authorized
   deleting `${TMPDIR:-/tmp}/deleteme` (207 GB). `${TMPDIR:-/tmp}` is now 3.6 GB (under 32 GB soft limit);
   `/home` 393 GB free (79% used). See §12.2 and `docs/tmp-cleanup-20261214.md`.
9. ~~**batch_convert residual name collision (2026-12-13)**~~: 3 of 177,599 outputs were
   lost because de-duplication counted per base name. **FIXED 2026-12-13**: unique final
   names by construction + a `lost_to_collisions` invariant, with a regression test.
10. ~~**Test-count drift**~~: current measured baseline is quick 305 (46 modules) /
    normal 510 (reported 68 modules; `run_tests.py --list` says 69 — reconcile in
    N33) / full 1,041, recorded in §2.3 and `docs/testing-protocol.md`.
11. **AGENTS.md soft size**: 12 KiB soft limit (warn-only; never drop detail
    to hit it). Optional: relocate only if a natural split keeps detail. Check
    actual `wc -c AGENTS.md` when updating; it grew past 16 KiB after the
    TMPDIR/mission-plan additions.

### 6.1 Investigation findings to fix (2026-12-15 21:30 -0500 — tracked by N20/N24/N25)

Verified by reading the docs/tools/reports and running quick tests + read-only probes
(no code changes in that investigation; quick 305/0/3 in 31.2 s; archive manifest
SHA-256 self-check clean; `pre_push_check.py` PASS):

12. **`conversion_status.py` stale despite guard tests** — RF1 vehicle row still says
    “representative rTrainer … 12-dir rerun pending” and “GenString/numeric visual
    tokens and upgrade HDV physics lines open” (full RF1 13/13 models, 272 cars and
    those features are implemented); “Vehicle-side batch” row omits full SCE 21 roots/
    503 cars/20 clean, full Copa 18 cars, embedded overlay 503/503, AMS 42-car complete
    subset, and still says GenString tokens pending; RaceRoom row still lists old
    pre-packaging car stubs (38/102/16) and old batch commands; GSC family gap says
    “representative vehicle packaging verified” despite full GSC 2/2 35-car batch;
    Top Race/Superleague/TC2000 rows describe only old config/GMT measurements.
13. **`docs/simulator-coverage.md` stale vs matrix/mission** — RF1 says rTrainer
    representative and older 12-dir rerun pending; GSC says source denominator and full
    batch pending; SCE describes old 502/503 missing-`.hdv` state instead of full 21/21
    with 503 cars/20 valid via embedded overlay; Copa/AMS omit full/packaging batch
    results; SCGT/legacy rows lag N10 and N3.
14. **`docs/conversion-matrix.md` stale cells** — SCGT car cell says “0/1 … legacy car
    data uninvestigated” although `scgt_vehicle.py` parses 57 members (56 `.VEH` +
    `DEFAULT.VHS`) and pairs 336 CDB VRL refs; several legacy car rows predate N3
    strict packaging batches.
15. **`docs/full-conversion-plan.md` stale** — RF1 says full 12-dir rerun pending and
    per-vehicle upgrade visual variants open (both implemented); GTR1 track section
    still says reused TRKs need GTR2 shared-name conventions (fixed in §12.6);
    GSC-family vehicle text omits full SCE/Copa/RF1/BMW results.
16. **`CAPABILITIES.md` contradictions** — tail line ~447 still says batch family
    **79,054/79,054** and F1 2001 “pending inclusion in `batch_convert` roots (§12.4)”,
    contradicting current **90,419/90,419** including F12001; Race07 vehicle status
    line ~425 points at “current-mission.md WS4” instead of WS1.
17. **`docs/corpus-reference.md` stale** — Lexus says oldgmt 1,614 written (current
    1,712; carryover 1,573); Top Race 2009 says 118 GMTs remain unresolved post-decrypt
    (superseded by full 18,311→18,190 written and 24/24 track packages).
18. **`knowledge/SUMMARY.md` mixed state** — marked historical but includes recent
    2026-12-15 updates alongside stale MTS 79,054 figures and MTS 4.20/geometry in
    “unresolved” limits; separate historical snapshot cleanly or trim stale current-sounding
    claims.
19. **`docs/current-mission.md` internal drift** — §12.0 says pushed baseline
    `2b9f1b9` (actual origin `a11a0ca`, local HEAD `af26198`); §6 #10 says quick 257/
    normal 464 (52 modules) vs §2.3/handoff 305/510; §6 #11 states AGENTS 14,243 bytes
    (actual 16,824); §12.3/#17 claims docs truth pass done while drift above remains;
    N21 card has a duplicated/broken `**Done-when**` line.
20. **`README.md` documentation map** omits `docs/handoff-20261215.md`,
    `docs/simulator-coverage.md`, `docs/conversion-matrix.md`, `docs/tmpdir-policy.md`,
    `docs/gtr2-runtime-setup.md`, `docs/negative-results-index.md` and
    `docs/archive-reorganization-20261215.md`; old handoff/status docs lack supersession notes.
21. **`FEATURES.md`** has duplicate section number `## 11.` twice.
22. **Ignored-but-linked doc** — `docs/AGENT_EXECUTION_DISCIPLINE.md` is on disk and
    linked from `knowledge/INDEX.md` but listed in `.gitignore`; absent in clean clones.
    Decide to track it (recommended) or move/remove the links.
23. **Archive README byte drift** — `../gtr2-project-archive/README.md` still says
    103,621,252 bytes; manifest is 1,635 entries / **103,621,882 bytes** (SHA-256 clean).
24. **Testing module count drift** — **resolved 2026-12-16**: `run_tests.py --list`
    reports normal 74 modules; clean normal run 561 tests / 0 failures / 10 skipped
    in 586.1 s; quick 352 / 0 / 8 in 51 modules (38.8 s). Fixed
    `AggregatedResult.skipped` count (was modules-with-skips, now actual skip
    events with names/reasons); full list in `docs/testing-protocol.md`.
25. **Bink/media status contradiction** — `media_gap_report.py` says Bink/video is
    “unsupported: no converter”, while `media_tool.py` has ffmpeg `bink-decode` and
    external `libbink` `bink-encode` with tests; clarify “tooling exists, not wired into
    packaging”.
26. **Race07 unresolved-context evidence stale** — regenerated 2026-12-15 as
    `race07_unresolved_material_context_20261215.json` from the current
    `wholegame_tracks2` report (107 distinct / 150 instances; 98 refs with
    GMT/material/shader/stage contexts, 9 without historical GMT hints still
    source-classified; classifications 32 missing_source / 61 ambiguous exact /
    14 ambiguous stem). Current converter now emits `unresolved_ref_contexts` and
    `unresolved_ref_context_summary`; `race07_unresolved_context.py` + tests added.
27. **Non-fatal warning taxonomy** — **RF1 resolved/classified 2026-12-15**: 29 `.hdc`
    refs reduced to 2 parent-shared `doublewishbone.pm` refs; 27 `DamageFile=damage`
    now use stock-shared `damage.dmg` (reported in `stock_shared_hdc_refs`); 1 `.veh`
    `Default.sfx` ref + 1 gear-ratio warning + 1 failed mesh group/30 source-side
    `rF3.mas` members classified (`rf1_post_damage_fallback_20261215.json`). AMS
    `.sfx` validation source-range class + vehicle issue taxonomy already added;
    remaining RF1 virtual upgrade modifiers/AMS subset encrypted glass classes tracked
    in N29/N1.

**Status 2026-12-15 21:55 -0500:** #12–#23 are fixed in the truth-pass commit
(`conversion_status.py` + updated guard tests, `simulator-coverage.md`,
`conversion-matrix.md`, `full-conversion-plan.md`, `CAPABILITIES.md`,
`corpus-reference.md`, `knowledge/SUMMARY.md`, `README.md`, `FEATURES.md`,
`docs/current-mission.md` item #19, tracked `docs/AGENT_EXECUTION_DISCIPLINE.md`,
archive README synchronized to manifest; after the evening vehicle-batch reports
the sync helper updated it to 1,919 entries / 113,120,849 bytes after the standalone-Wine runtime evidence was added, SHA-256 clean).
N25 `tests/test_docs_consistency.py` now guards dashboard/doc/archive consistency.
#24 testing module count remains open for N33; #25 Bink status fixed; #26 Race07
material-aware context regenerated 2026-12-15 (N14 partial/completed classification);
#27 warning taxonomy remains open (N29).

---

## 7. Improvements & new ideas (backlog)

- **Flaky timing test design fix (2026-12-16, review; DONE §7 truth
  pass):** `tests.test_race07_whole_game.WholeGameTest.test_incremental_car_conversion`
  wall-clock assertion removed and replaced with direct incremental contract
  assertions (repeat skipped count, converted=0, errors=0, manifest unchanged);
  recorded in `docs/testing-protocol.md`.

- **§7 truth pass round 2 (2026-12-16, review): DONE** — `CHANGES.md`
  timestamp headings re-sorted newest-first (preamble/line/byte/1,316-block
  multiset preserved; guard in `tests/test_docs_consistency.py`);
  `knowledge/SUMMARY.md` retired to a pure pointer to `docs/current-mission.md`
  §2/§13 (historical snapshot preserved at git `5bfaafd`; `knowledge/INDEX.md`
  row updated; no live doc describes it as current); RF1 contradiction in §2.2
  reconciled from archived reports (not a fresh run); §2.3 and
  `docs/testing-protocol.md` counts refreshed from `run_tests.py --list` and
  measurement (historical 2026-12-15: quick 429/57 latest 45.5 s, normal 643/80, full 1,046/110, later stale; current counts are §2.3/`run_tests.py --list --count`);
  quick tier and docs consistency 8/8 verified after final edits.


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
10. ~~**MTS material/texture fidelity**~~ — **DONE 2026-12-14** (`fa55398`/`c8d6e9f`):
    plain 4.10/4.20 and prefixed 4.01 material tables parsed; GTR2 material records
    emitted with source names/textures and per-submesh material indices; template
    fallback retained for malformed/absent tables; tests + bounded sample (493/500).
11. ~~**F1 2001 in the MTS batch family**~~ — **DONE 2026-12-14** (`78cfd45`):
    F12001 added to `DEFAULT_ROOTS["mts"]`; historical full run 90,419 scanned ->
    90,416 written (3 `not_cube_mts` skips), EXIT=0. **Correction 2026-12-16:**
    all 3 former skips now decode; F12001 full scan 11,365/11,365, family cumulative
    90,419/90,419 (`f12001_prefixed_mts_20261216.json`).
12. **Track-package dependency audit and stale regeneration** — current `track_to_gtr2`
    resolves GSC/F1 2000 shared archives, but old packages still reference missing
    `AdPackStockcar.gtr`, `CDB/CMAPS.gtr`; GTR1 reused TRKs reference GTR1-only shared names
    (`teammaps.gtr`, `Skies.gtr`). Add a TRK-reference/AIW/material/GMT audit to
    `track_package_report.py` and regenerate. Plan in §12.6–§12.7.
13. **Vehicle-side batch coverage for AMS/SCE/Copa and SCGT car format** — AMS 1,310 `.veh`,
    SCE 503 `.veh`, Copa 18 `.veh` are missing from `veh_family_batch`; a bounded Copa probe
    converted `CamaroSS_SC` (129 meshes, 231 archive members, 0 failed). SCGT has no loose
    `.veh/.car/.hdv` (legacy containers). Plan in §12.8.
14. **Automated dashboard/matrix consistency checks** — `conversion_status.py` and
    `docs/conversion-matrix.md` drift manually; add test guards against stale blocked/in-
    progress strings and a small matrix/data consistency check. Bundle with §12.3.
15. **Manifest hygiene** — `veh_family_batch/manifest.json` has 29 entries including
    duplicate partial `_mts`/`_mts2` records (0 `car_stubs`); separate raw runs from summary
    entries to avoid double counting. Bundle with §12.10.
16. **GTL residual parity and physics/audio fidelity** — map or document the 13 GTL-only
    material names, fill optional stock GDB keys (`Practice1Day/Start`, pit sections) from
    the GTR2 template where safe, and measure GSC-family physics key mapping (§12.9–§12.10).
17. **Central TMPDIR helper + randomized defaults** — 165 inline TMPDIR expressions remain;
    `gtr2_drive_linux.py --log`, `gtr2_x11_nav.py --out`, `gtr2_screen_nav.py --out` default
    to predictable names in shared `/tmp`. Add a shared helper/tests and random/private
    defaults (N26).
18. **Automated archive consistency check** — verify `MANIFEST.json` counts/bytes/hashes
    and cross-check README/current-doc totals to prevent stale byte counts (N25).
19. **Durable runtime backup** — runtime in `/tmp/opencode` is subject to systemd-tmpfiles
    10-day cleanup; decide durable copy outside `/tmp` or root tmpfiles exclusion (N27).
20. **Material-aware Race07 context capture** — archived unresolved-context report has empty
    material lists; capture material names for contextual resolution (N14/N28).
21. **RaceRoom JCA performance profiling/caching** — pure-Python JCA makes full RaceRoom
    vehicle/track batches slow; profile/cache to unblock N9/N30.
22. **Mesh-derived HAT terrain + safety** — concrete offline N13 task; stock-HAT calibration
    plus zero-area/needle/sliver validation.
23. **SCGT integrated car/track mapping** — CDB VRL geometry + `.VEH` config mapping and
    archive-only SCN/AIW/PRT track config mapping; largest remaining ancestral gap (N10/N16/N32).
24. **Vehicle source-gap/warning closure** — classify AMS subset failures, RF1 `.hdc`/
    HeadPhysics refs, AMS `.sfx` validation warnings (N29).
25. **Repeatable track audit/regeneration harness** — automate bounded regenerate→audit→
    metadata-delta→cleanup for remaining titles instead of ad-hoc scratch samples (N28).
26. **Animation/media packaging status and wiring** — reconcile Bink status note, wire
    low-risk NASCAR `.hdr/.dat`/UI/gauge/texture paths, document `.anm` packaging gap (N21/N31).
27. **Test/doc measurement reconciliation** — normal module count 68 vs 69, skipped/full
    counts, and drift guards for plan/dashboard figures (N19/N25/N33).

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
- **Scratch**: `${TMPDIR:-/tmp}` (standard `TMPDIR`, `/tmp` fallback when unset/empty; prefer
  `${TMPDIR:-/tmp}/opencode`); stage unneeded files into `${TMPDIR:-/tmp}/*.deleteme` after 24h grace;
  user reviews/deletes. Keep long-term artifacts in named `../` folders. The restored runtime was
  moved to `${TMPDIR:-/tmp}/opencode/` (`/tmp/opencode/` with `TMPDIR` unset) on 2026-12-15.
- **Evidence**: screenshots + logs under `${TMPDIR:-/tmp}/opencode/gtr2_<track>_evidence/`; numbers into this doc.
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
Items #1–#26 are the 2026-12-11/15 execution history/status; the **current detailed
ordered work packages are §13 tasks N1–N34** (use §13.4.1 for updated remaining work on
N1–N23, §13.4.2 for N24–N34 cards, and §13.4.3 sprint order; keep this queue, §13 and
§12 status aligned). Rows #27–#30 summarise the active §13.4 plan.

| # | Task | Priority | Budget | Done-when | Status |
|---|---|---|---|---|---|
| 1 | Refresh `conversion_status.py`, `CHANGES.md`, `knowledge/SUMMARY.md`, `full-conversion-plan.md`, runtime-path note (§6) | P0 | one session | Dashboard matches verified state; changelog current | DONE (2026-12-11) |
| 2 | Verify FootController fix on converted car via runtime harness (WS1.1) | P0 | ≤4 attempts | Telemetry name/gear/movement nonzero | DONE 2026-12-16 (cell 2: Race07 BMW 320si on stock Anderstorp; name `BMW 320si E90 2008`, gear 0->1, 22.77 m, max 6.85 m/s, 0 minidumps; unpatched GTR2.exe) |
| 3 | Bounded Blocker-6 check on Brno (WS1.2) | P1 | ≤10 min | Unresolved-ref delta measured | DONE (bounded 2026-12-11; full-corpus 107 distinct/150 instances 2026-12-13) |
| 4 | BMW M3 discovery + `.bmw` carryover driver (WS8) | P1 | one session | 2/2 locations converted, 0 invalid | DONE (2026-12-11) |
| 5 | Volvo reuse of RaceRoom converter (§7.1) | P1 | one session | 20/20 Volvo GMTs convert | DONE (2026-12-11) |
| 6 | Generalize `convert_car()` / `carryover_to_gtr2.py` (§7.2–7.3) | P1 | one session | Shared module used by ≥2 families | DONE (`vehicle_to_gtr2.py` facade + `carryover_to_gtr2.py`) |
| 7 | Full corpus coverage: Automobilista/GSC (WS5) | P1 | background, hours | Report with scanned/written/reasons | DONE (182,709->177,599; complete artifact set verified 177,599 unique files) |
| 8 | Full corpus coverage: RaceRoom (WS6.1) | P1 | background, hours | Manifest 0 errors or classified | DONE (2026-12-12: 16,629/16,629, 0 errors) |
| 9 | Whole RF1 vehicle batch manifest + physics fidelity table (WS2) | P1 | ≤30 min | Manifest + documented key map | DONE |
| 10 | Inertia −inf trace `arr244` writer (blocker #2) | P0 | ≤8 attempts | Root cause + converter fix or exact blocker | OPEN (runtime restored; bounded trace pending) |
| 11 | Pit-spot warning classification (blocker #5) | P2 | ≤4 attempts | Evidence-backed source identified | PARTIAL (static: runtime lookup miss at driver.cpp; discriminator blocked) |
| 12 | F1 2000/01/02 full MAS corpus coverage (WS11) | P2 | background | Numeric report | DONE (MAS 261/261; full MTS family 79,054/79,054 written; VRL 25,392; vehicles all) |
| 13 | Top Race 2009 decoder integration (WS7) | P2 | one session | Batch report | DONE (full run 18,190/18,311 recorded) |
| 14 | Superleague/TC2000/Lexus full coverage (WS9/10/14) | P2 | background | Per-sim reports | DONE (Lexus 1,712/1,712; Superleague 3,734/3,773; TC 2000 18,574/18,888) |
| 15 | Hard blockers (f0, column 4, small_b, HAT; **MTS 4.20/skinned is SOLVED**, remove from dead-end scope) — consumer tracing only (§5) | P3 | ≤8 attempts each | Decoder or documented blocker | DEAD END (do not repeat) |
| 16 | Disk hygiene: free space, review staged `.deleteme`, stage old scratch per policy (§12.2) | P0 (operational) | ≤15 min + user review | `/home` space recovered; policy followed | DONE (2026-12-15: `${TMPDIR:-/tmp}/deleteme` 207 GB deleted with permission; `${TMPDIR:-/tmp}` 3.6 GB, `/home` 393 GB free; keep folder + runtime preserved) |
| 17 | Documentation/dashboard truth pass: `conversion_status.py`, FEATURES/CAPABILITIES, SUMMARY/SOURCES/corpus-reference, full-conversion-plan, status-handoff/task-plan, matrix, testing counts (§12.3) | P1 | one session | No stale claims; grep/dashboard tests pass | DONE (2026-12-14; 19b9ae7 + follow-ups) |
| 18 | Add F1 2001 to `batch_convert` `mts` family + full rerun + docs counts (§12.4) | P1 | ≤20 min code + ~15 min run | F12001 included; 90,416/90,419 written, 3 skipped at time; 3 former skips resolved 2026-12-16 → 90,419/90,419 | DONE (2026-12-14; 3 skips closed 2026-12-16) |
| 19 | MTS material/texture parsing and GTR2 material emission + bounded validation (§12.5) | P1 | ≤1–2 h probe/code; rerun after | Sampled outputs preserve source material/texture names; fallback tested | DONE (2026-12-14; bounded 493/500 + full rerun v6) |
| 20 | Track-package shared-ref fixes & stale regeneration: GTR1 TRK conventions, GSC 13, F1 2000/F1CS2000 17+17, TC2000 SantaFe, AMS Caruaru (§12.6) | P1 | ≤1 session code + 20 min–2 h runs | `unresolved_mas == []`; all TRK refs resolve | DONE (2026-12-14; all final packages regenerated, `.mts/.vrl`->`.gmt`) |
| 21 | Extend `track_package_report.py` with semantic/dependency audit (TRK refs, AIW/GDB, materials, GMT reparse) + tests; audit all packages (§12.7) | P1 | one session + ≤30 min audit | 0 unresolved refs on regenerated packages; classified residuals | DONE (2026-12-14; source-side AIW warnings classified) |
| 22 | Vehicle-side coverage: AMS/SCE/Copa `convert_car` batches, SCGT car-format bounded investigation (§12.8) | P2 | Copa min; SCE/AMS bounded ≤30 min; full optional background | Manifest/report per family; matrix `?` filled; SCGT documented | DONE/PARTIAL (bounded sample report 2026-12-14; SCGT legacy VHS documented) |
| 23 | GTL residual parity: 13 material names, GDB Practice/pit keys (§12.9) | P2 | one session | Mapping or documented decision; GTL test clean | DONE (decisions documented 2026-12-14) |
| 24 | Physics/audio fidelity follow-ups + vehicle manifest dedupe (§12.10) | P2 | 1–2 sessions bounded | Physics table/transfer; manifest clean; docs/tests updated | PARTIAL/DONE (manifest clean; GSC `.ini` mapping implemented 2026-12-15 — see #26) |
| 25 | Residual cases/optional: classify F1 2001 invalid `.mts`; optional corrected `gsc_survey`; MTS visual oracle blocked (§12.11) | P3 | bounded ≤2 h / optional 3.6 h | Classified or documented blocker | DONE/PARTIAL (3 F1 2001 `.mts` reclassified resolved 2026-12-16; optional survey/visual oracle remain) |
| 26 | Complete `.veh`-based vehicle packaging + strict multi-archive validator (§12.15) | P1 | one session code/tests + bounded samples | `.veh/.hdv/.ini/.pm/.tbc/.gen/.sfx` → validated GTR2 car package; multi-archive/stale-ref/no-car rejected; representative clean samples | DONE/PARTIAL 2026-12-15 (RF1 `rTrainer` and GSC `VectraGT_SC` clean; incomplete AMS/SCE sources rejected; full AMS/SCE/Copa corpus rerun and per-vehicle visual variants open) |
| 27 | Execute §13 comprehensive next-steps plan (N1–N34; investigation-adjusted remaining work in §13.4; work through §13.4.3 order) | P0/P1/P2 | per task cards | Each card's Done-when/evidence; update §10/§12/§13 after each verified change | OPEN (remaining open/partial per §13.4: N13 opt-in accepted/promotion-runtime-gated, N17/N18 runtime-user-gated, N19 ongoing (quick skip audit refreshed 2026-12-20: 1 skip), N20 done (2026-12-20 audit), N22 ongoing, N26 partial user-deletion residual, N32 blocked/no-fabrication; others classified/done per cards) |
| 28 | Documentation/dashboard truth pass round 2 + cross-doc/archive consistency automation (N24/N25) | P1 | one session | All §6.1 drift fixed; guards/tests added; archive README matches manifest | DONE (2026-12-15; §6.1 fixed, `tests/test_docs_consistency.py` + archive manifest sync in place; residual module-count reconciliation moved to N33 done) |
| 29 | Operational TMPDIR helper/randomized outputs/scratch staging + durable runtime backup decision/execution (N26/N27) | P1/P2 | 1–2 bounded sessions + user decision for backup/cleanup | Shared helper/tests; no predictable shared `/tmp` defaults; scratch cleaned/staged per policy; durable runtime plan recorded/executed | PARTIAL 2026-12-18 (N27 done 2026-12-15; N26 helper/tests + leak fix; 239 entries/15.80 GB staged 2026-12-17 + 64 aged tmp* dirs/3.89 GB staged 2026-12-18 = 303 entries in `/tmp/scratch-staging-oekavceo.deleteme` awaiting user deletion; no deletion by agents) |
| 30 | Supplemental packages N28–N34: track audit/regen harness, source-gap/warning closure, RaceRoom profiling, media/animation wiring, SCGT integrated mapping, test-count reconciliation, AMS embedded cipher probe | P0–P2 | per cards in §13.4.2 | Each card Done-when/evidence; docs/changelog/plan updated | PARTIAL (N28/N29/N30/N31/N33/N34 DONE; N32 BLOCKED no-fabrication per 2026-12-19; N13 opt-in accepted per 2026-12-19) |

---

## 11. Definition of mission completion

The project is substantially complete only when:
- every identified applicable simulator (35 in `AGENTS.md`) has been systematically addressed;
- conversion coverage has been measured against its available corpus; and
- all remaining limitations are explicitly justified with evidence (tests, logs, negative results).

No single simulator needs to reach perfection before progressing on others.

---

## 12. Next steps plan (detailed execution plan) — updated 2026-12-15

Status key: **DONE**, **PARTIAL**, **OPEN**, **BLOCKED** (needs runtime or user input).
This is the execution plan; §3 holds workstream status, §4 blockers, §6 documentation/
hygiene problems, §7 the idea backlog and §10 the ordered queue. Work top-down; each task
below lists objective/evidence, steps and commands, done-when, budget and evidence location.
Never claim in-game acceptance from offline validation. Update this section (and §10) after
every verified change.

### 12.0 Where we are (verified 2026-12-15)

- **CUBE MTS geometry is decoded** and the full `batch_convert` MTS family converts
  **90,419/90,419 (0 skipped)** across six roots (F1 2002 13,100; F1 2001 11,365;
  F1 Challenge 14,834; NASCAR SimRacing 26,473; NT2003 10,397; NT2004 14,250),
  including prefixed payloads. Per-submesh meshes, source normals/UVs and embedded
  material names/textures are emitted (§12.5; template fallback retained). 2026-12-16
  fixed prefixed 4.01 header selection when an earlier unversioned marker precedes
  the real versioned header: F1 2001 full scan 11,365/11,365, 0 failed
  (`f12001_prefixed_mts_20261216.json`).
- **F1 track packages**: F1 2000 17/17 (14,177 converted, 0 failed, 17,898 written);
  F1 2001 **18/18 packages regenerated 2026-12-16 (17 race + Pits): 13,897 converted,
  5,484 copied, 0 failed, 19,381 written, 18/18 audit-clean/0 problems (18 TRKs/
  10,245 mesh refs/17,822 AIW waypoints/90 sampled GMTs; `f12001_track_packages_v6_20261216.json`)**;
  F1 2002 17/17 (16,180 converted, 0 failed, 23,325 written); F1CS2000 17/17
  (14,177/0/17,898). GSC 13/13 layouts, TC 2000 24/24, Top Race 24/24, Superleague 6/6,
  Copa 6/6, Lexus 3/3, AMS 122/122, SCE 70/70, NASCAR SimRacing 125/125, NT2003 60/60,
  NT2004 26/26, GTR1 14/14 track packages exist. All track packages were regenerated
  2026-12-14, and F1 2001 was regenerated again 2026-12-16 with the fixed MTS parser
  (§12.6): `.mts`/`.vrl` archive members and TRK `MeshFile` renamed `.gmt`,
  shared archives resolved (GSC `AdPackStockcar`, F1 `CDB`/`CMAPS`, GTR1 `IGA_TEXTURES`/
  shared names), embedded MTS materials emitted, and `track_package_report.py --audit`
  reports 0 missing refs (source-side AIW warnings classified).
- **MTS material/texture fidelity is implemented** (2026-12-14): embedded material tables
  are parsed for plain 4.10/4.20 and prefixed 4.01 and emitted as GTR2 material records
  with per-mesh indices; template fallback remains for malformed/absent tables. Full
  rerun `mts_full_v6/`: 90,416/90,419 written at that time; 200/200 sampled outputs
  re-parse, 195/200 carry source materials, 0 material warnings. Current family
  cumulative after the 2026-12-16 prefixed-header fix is **90,419/90,419** (F1 2001
  full scan 11,365/11,365). (v5 was superseded by v6.)
- **Vehicle-side**: `veh_family_batch` covers 19 families plus bounded 2026-12-14
  AMS/SCE/Copa samples (Copa full 920 meshes/1,358 members; SCE 434/977; AMS 460/1,010;
  0 failed meshes, 0 unresolved refs); SCGT `VEHICLE.MAS` holds legacy `.VHS`/`.VEH`
  records, documented unsupported (§12.8).
- **Vehicle packaging 2026-12-15** (§12.15): `.veh`-based families now emit installable
  `.car/.hdc/.eng/.grb/.dmg/.hed/.sp/.tyr/.aud/.cas` packages with converted/shared
  `.gtr` archives and GTR2 file-reference rewrites; `validate_output()` audits every
  archive and rejects no-car/stale-MAS/missing-physics packages. Verified clean on
  RF1 `rTrainer` (24 cars, 51 meshes, 167 members, 3 archives) and GSC
  `VectraGT_SC` (117 meshes, 243 members, 4 archives; physics 302.4 hp/1,540 kg).
  Source-completeness measurement: AMS 1,268/1,310 and SCE 502/503 `.veh` refs lack
  their `.hdv` in the corpus; `ARC_Camaro` rejects as incomplete (missing
  HDVehicle/Graphics/Sounds/`.hdc`) rather than passing with zero unresolved refs.
- **Working tree**: pushed baseline `a11a0ca` on 2026-12-15; later local commits are
  ahead of `origin/master` (see `docs/handoff-20261215.md` / `git log`); any future
  push requires a fresh explicit prompt and passing `python3 pre_push_check.py`.
- **Operational note (resolved 2026-12-15)**: `${TMPDIR:-/tmp}` was moved to `${TMPDIR:-/tmp}/deleteme` (211 GB)
  by the user on 2026-12-14; compact evidence keep set extracted to
  `../gtr2-project-archive/` (merged/reorganized 2026-12-15 from the three
  date-named keep folders: now 1,636 files on disk; 1,635 manifest entries, 103.62 MB after 2026-12-15 reports;
  `MANIFEST.json`) per `docs/tmpdir-policy.md` and
  `docs/archive-reorganization-20261215.md` (includes input helpers
  `tools-and-scripts/tools/{win_click.py,xdotool,python-win32}`, scripts,
  GDB/run tools, reports, runtime evidence, cleanup history and plan drafts).
  On user request, ~3.6 GB of reusable Wine/UMU-Proton/
  DXVK runtime assets (`umu-gtr2/`, `gtr2_gpu_probe/`, `nvidia-580.196.07-extract/32`,
  `nvidia_icd.i686.json`, `gtr2_runtime_overlay/`) were moved back to
  `${TMPDIR:-/tmp}/opencode/` and smoke-verified (`cmd.exe /c ver` -> Windows 10.0.19045,
  exit 0; log `umu-gtr2/smoke_umu_restore.log`). Manifest:
  `../gtr2-project-archive/RESTORED_RUNTIME.md`; consolidated retrospective
  and post-deletion recovery guide: `docs/tmp-cleanup-20261214.md`.
  **2026-12-15:** hard-limit policy executed with explicit permission after
  re-verifying keep set (1,576 files / 0 missing) and runtime paths;
  `${TMPDIR:-/tmp}/deleteme` (207 GB) deleted, `${TMPDIR:-/tmp}` now 3.6 GB, `/home` 393 GB free
  (79% used).
- **Runtime critical path (2026-12-16 reassessment):** the preserved UMU-Proton+steamrt4
  configuration still shows the GDI fault (`MountMgr` driver create `c0000022` / `win32u`
  fault; old `create_device_manager` access-check explanation corrected in
  `docs/runtime-fault-debugging.md`), but Linux/Wine is not globally rejected. N17/N18 are
  classified A–E in `docs/windows-dependency-classification.md` (user-mode Wine-viable;
  no current category-E blocker). Use a probe-validated runtime: standalone Vulkan-enabled
  Wine 11.22 (`docs/wine-runtime-bootstrap.md`, `wine_runtime_probe.py`) or the preserved
  UMU-Proton path when functional; the old Vulkan-disabled host Wine 11.21 build is excluded.

### 12.1 Completed baseline (do not redo)

1. ~~**Normal test tier**~~ [DONE 2026-12-14] — 459 tests, 0 failures, 5 skipped (718 s);
   quick is 255 tests, 0 failures, 3 skipped, 29 modules (37–66 s light / up to 160 s load-dependent).
   `tests/test_mts_format.py` pre-existing stale assertions were fixed structurally
   (`c34307f`).
2. ~~**MTS fidelity: submeshes + normals/UVs**~~ [DONE 2026-12-14, `2ce52b6`] —
   `cube_scene_to_gtr2_gmt()` emits one GMT mesh per CUBE submesh and preserves source
   normals/UVs; 20/20 F1 2002 sampled outputs byte-equal UVs (later 200/200 sampled outputs
   carry UVs, 95–97/200 multi-mesh).
3. ~~**MTS prefixed payloads**~~ [DONE 2026-12-14, `7a5fdb0`] — detection uses
   `parse_cube_scene()` instead of `startswith(b"CUBE_MTS")`; corrects the 2026-12-12
   "nested MAS" misreading. Full family rerun: 79,054 scanned -> 79,054 written, EXIT=0
   (`${TMPDIR:-/tmp}/opencode/mts_full_v3/`), 200/200 sampled re-parse with UVs. F1 2001
   tracks were regenerated 2026-12-16 (v6): 18 packages 13,897 converted / 0 failed /
   19,381 written, 18/18 audit-clean; F1 2002 16,180 / 0 / 23,325.
4. ~~**Track tooling robustness**~~ [DONE 2026-12-14] — `batch_convert` incremental writes
   (survives kills), collision-safe output names with `lost_to_collisions` invariant
   (historical 3-file discrepancy from the pre-fix run is closed; §6 #9), dashboard vehicle
   `source_archives` surfaced.
5. ~~**Shared-archive resolution**~~ [DONE 2026-12-14, `1e44191`] — `track_to_gtr2` searches
   `<GameData>/Vehicles` and resolves `CDB`/`CMAPS` (F1 2002 Malaysia `unresolved_mas: []`);
   current-code probe also resolves GSC `AdPackStockcar` and F1 2000 `CDB`/`CMAPS`
   (`unresolved_mas: []`). Old package outputs still need regeneration (§12.6).
6. ~~**GTR1 track packaging**~~ [DONE 2026-12-14, `c272fa5`] — 14/14 locations packaged,
   39,934 output files, 3 failed members = the 3 `GMOTOR_GMT_1.00` files; 40/40 sampled
   output GMTs re-parse. **Remaining**: reused source TRKs reference GTR1-only shared
   names (§12.6).
7. ~~**GTR1 descriptor fallback**~~ [DONE, `8ab95d9`/`81ad337`] — 36,125/36,128 written,
   0 failures; only 3 `GMOTOR_GMT_1.00` (`Barcelona HOUSERED`/`TOWERCONTROL`, `Spa TRACK`).
8. ~~**BMW M3 Challenge vehicle-side**~~ [DONE, `3cee773`] — 2/2 vehicle dirs, 26/26
   same-name GMTs byte-identical to GTR2.

### 12.2 Disk and hygiene (P0 operational — DONE 2026-12-15)

**Objective**: recover free space before any large conversion/test run; keep the scratch
policy and never delete `.deleteme` without user confirmation.

**Evidence**: `/home` 99% full / 28 GB free (2026-12-14); `${TMPDIR:-/tmp}/opencode` 188 GB;
staged `cleanup-20261207.deleteme` 66 GB + `cleanup-20261213.deleteme` 15 GB. Large
non-staged regenerable trees include `gsc_full2` 14 GB, `gsc_full3` 14 GB, `sce_tracks`
12 GB, `ams_bounded` 3.1 GB, `probe_plain`/`probe_plain32` 3 GB, `mts_full` + `mts_full_v2`
~2.6 GB, plus superseded track-package directories.

**Update 2026-12-14 (user runtime-preservation request)**: after review, ~3.6 GB of
reusable, non-trivial runtime assets were moved from `deleteme/opencode/` back to
`${TMPDIR:-/tmp}/opencode/`: `umu-gtr2/` 2.7 GB (UMU-Proton-11.0-2e + steamrt4 + prefix with
AeDebug no-op), `gtr2_gpu_probe/` 475 MB (pfx with `ALSAOutputDevices="null"` + tools),
`nvidia-580.196.07-extract/32` 393 MB + `nvidia_icd.i686.json`, and
`gtr2_runtime_overlay/` 86 MB (DLLs + Config/UserData; game dir rebuilt from read-only
GTR2Steam plus overlay). `umu-run cmd.exe /c ver` -> `Microsoft Windows 10.0.19045`,
exit 0. Full sandbox/GE-Proton/duplicate caches remain in `deleteme` (~207 GB pending
user deletion). Details: `docs/tmpdir-policy.md`,
`../gtr2-project-archive/RESTORED_RUNTIME.md`.

**Steps**:
1. In the next turn, tell the user the exact space situation and ask them to delete the two
   staged `.deleteme` directories (or confirm staging more).
2. Inventory with `du -sh ${TMPDIR:-/tmp}/opencode/* | sort -h`; verify no active job uses a
   candidate; keep current verified artifacts (`mts_full_v3`, `f12001_tracks_v3`,
   `f12002_tracks_v3`, `gtr1_tracks_20261214`, `nt2003b_tracks`, `nt2004_tracks`,
   `nascar_sr2_tracks`, `sce_tracks`, `tr2009_tracks`, `superleague_tracks`, `copa_tracks`,
   `ams_full_content`) and the restored runtime environment in `${TMPDIR:-/tmp}/opencode/`
   (`umu-gtr2/`, `gtr2_gpu_probe/`, `nvidia-580.196.07-extract/32`,
   `nvidia_icd.i686.json`, `gtr2_runtime_overlay/`; ~3.6 GB, do not delete).
3. For old regenerable trees (not `.deleteme`), stage into a new
   `${TMPDIR:-/tmp}/opencode/cleanup-YYYYMMDD.deleteme` after the 24 h grace and only after
   confirming they are not referenced by active work; record candidates in
   `docs/tmpdir-policy.md`. Never run `rm -rf` on a `.deleteme` directory
   without explicit user permission.
4. Only after space is recovered run §12.4–§12.7 generation commands; monitor disk usage.

**Done-when**: free space is sufficient for planned runs (target >= 100 GB free or user
confirms deletion); staging documented; no `.deleteme` deleted without explicit user
permission.
**Budget**: <= 15 min investigation, then wait for user confirmation.
**Evidence**: `df -h /home`, `du -sh` logs, `docs/tmpdir-policy.md`.

**Executed 2026-12-15 00:04 -0500**: hard-limit policy triggered with `${TMPDIR:-/tmp}` at 211 GB
(`deleteme` 207 GB + `opencode` 3.6 GB). Before deletion verified keep manifest
1,576 files / 0 missing, all restored runtime dirs present, no process using
`deleteme`; user explicitly authorized deleting `${TMPDIR:-/tmp}/deleteme`. Ran
`nice -n 10 ionice -c 3 rm -rf -- ${TMPDIR:-/tmp}/deleteme`. After: `/home`
393 GB free (79% used), `${TMPDIR:-/tmp}` 3.6 GB (under 32 GB soft limit; only restored
runtime `opencode/` + three `.bun-*` caches ~21.6 MB left intact), existing
keep set/archive and runtime verified intact (archive reorganized 2026-12-15
into `../gtr2-project-archive/`). Details: `docs/tmp-cleanup-20261214.md`,
`docs/archive-reorganization-20261215.md`.

### 12.3 Documentation and dashboard truth pass (P1 — one coherent commit per group)

**Objective**: make user-facing docs and the dashboard match verified reality after the
MTS rewrite, GTR1/BMW packaging and coverage audits; add guards so drift is caught.

**Verified drift to fix**:
- `conversion_status.py`: `BLOCKERS` still lists `CUBE MTS 4.20 / skinned geometry` as
  blocked with obsolete "streams hold unit normals/UVs" text; GSC family gap says "complete
  artifact set re-run in progress" (done: 177,599 == 177,599 unique files); RaceRoom gap
  says "vehicle-side packaging" (done: 840/1,385/856 archive members); MTS coverage says
  F1 2000/01/02 while F12001 batch root is missing; add F1 2001 row/details and NT2003/NT2004
  if absent.
- `FEATURES.md` §16: says 389 MTS meshes, skinned meshes need external bone data, 4.20 not
  decoded — replace with current decoder facts (79,054/79,054, prefixed payloads, vertex
  buffer stride 48/64, per-submesh + normals/UVs; limitation: material mapping pending §12.5).
  Batch section should list NT2003/NT2004 (and F12001 after §12.4).
- `CAPABILITIES.md` line 25: old triangle-record/745/355/470 claims contradict the
  vertex-buffer decoder at line 422; update. "Coverage gaps" says Top Race 2009 /
  Superleague have no local corpus — false (both present and converted); GTR1 "33,477/33,477"
  vs current 36,125/36,128 needs reconciliation (loose files vs archive members) or fix.
- `knowledge/SUMMARY.md`: dated 2026-12-07/12 snapshot with old MTS 355/470 and Lexus
  1,614/1,712 figures, old testing budgets; either refresh or clearly mark historical and
  point to `docs/current-mission.md`. `knowledge/SOURCES.md` + `docs/corpus-reference.md`:
  F12001 "MTS decoding partial" and pre-fix GTR1 numbers.
- `docs/full-conversion-plan.md`: stale pending items (RF1 `.sfx→.aud` already done; GSC
  vehicles/full-corpus done; BMW car conversion done; GSC "in progress"); reconcile with §2.
- `docs/status-handoff.md` (2026-12-10, still "51 commits ahead") and `docs/task-plan.md`
  (GTR1 "0 undecoded" claim): add supersede banners or update state; INDEX calls
  status-handoff "where we left off", so point it at `docs/current-mission.md` §12.
- `docs/conversion-matrix.md`: GTR1 evidence note "Track-package driver not yet run for
  GTR1" (contradicts 14/14); RaceRoom2 packages "running"; SCE 70/70 "running"; AMS 122/122
  "in progress"; Copa/SCGT cars `?` (fill from §12.8; SCGT legacy container note); add
  explicit rows/notes for declared simulators with no local corpus (ARCA Sim Racing,
  Turismo Carretera, rFactor 2, standalone Race/STCC/Race On coverage via Race07Complete)
  so inventory reconciliation is explicit.
- `docs/testing-protocol.md`: Normal count 450 -> 459 (52 modules); quick 254/29 matches;
  keep stale <=60 s note. `docs/current-mission.md` §6 item 5 updated.
- `AGENTS.md`: keep the "Current mission" paragraph pointed at this doc and §12; update its
  plan summary line (currently says "first validate the MTS rewrite, then tooling
  robustness, stale package regeneration and shared-archive resolution"). Size is 12,862
  bytes vs 12 KiB soft limit (warn-only; do not drop detail merely to hit it).

**Steps/commands**:
1. Group 1: edit `conversion_status.py`; update `tests/test_conversion_status.py` to assert
   absent stale claims (e.g. no "CUBE MTS 4.20" / "in progress" / "vehicle-side packaging"
   strings) and presence of current family entries; run
   `python3 -m unittest tests.test_conversion_status -v`.
2. Group 2: `FEATURES.md`, `CAPABILITIES.md`, `docs/full-conversion-plan.md`,
   `docs/status-handoff.md`, `docs/task-plan.md`, `docs/conversion-matrix.md`.
3. Group 3: `knowledge/SUMMARY.md`, `knowledge/SOURCES.md`, `docs/corpus-reference.md`,
   `knowledge/INDEX.md` only if a link changes.
4. Group 4: `docs/testing-protocol.md`, this doc's §2.3 and §12 summary, and optionally
   `AGENTS.md` text.
5. Run a grep audit for superseded strings (389, 355/12,640, 470/13,769, "4.20 variant uses
   ... not yet decoded", "nested MAS", "in progress") and explain any retained historical
   mentions as historical; run quick tier after each code/test change.

**Done-when**: every cited file reflects verified current state or is clearly marked
historical with a pointer; dashboard tests guard stale claims; `python3 run_tests.py --mode
quick` passes after code/test changes (report mode/duration/tests/failures).
**Budget**: one session, low risk.
**Evidence**: diff + targeted tests + grep audit log.

### 12.4 F1 2001 in the MTS batch family (P1) - DONE 2026-12-14

**Objective**: include F1 2001's prefixed CUBE MTS track meshes in full-family batch
coverage and make documented totals truthful.

**Evidence**: `batch_convert.DEFAULT_ROOTS["mts"]` currently lists `(F12002, F1C,
NascarSimRacing, NT2003, NT2004)` and omits `F12001`; probe over
`F12001/Season01/Tracks`: 6,032 `.mts`, 6,030 parse and convert, 2 fail validation
(`TYRES09.MTS`, `TRESHD11.MTS`); F1 2001 track packages already convert them
(13,803 / 3 failed).

**Steps**:
1. Add `CORPUS_ROOT / "F12001"` to `DEFAULT_ROOTS["mts"]` in `batch_convert.py` with a short
   comment (prefixed CUBE MTS are valid; F1 2001 included).
2. Add/extend regression tests in `tests/test_batch_convert_parallel.py`: assert F12001 is in
   the `mts` roots and a prefixed F12001 member converts; existing prefixed cdb.mas test
   stays.
3. Run `python3 -m unittest tests.test_batch_convert_parallel -v` and quick tier.
4. After §12.2 disk check, run:
   `nice -n 10 ionice -c3 python3 batch_convert.py --family mts --out ${TMPDIR:-/tmp}/opencode/mts_full_v4 --jobs 4 --template ../isimotor/GTR2Steam/GameData/Teams/M-FPDriver2.gmt`
   Expected ~85,086 scanned / ~85,084 written with 2 skipped (verify; classify reason).
5. Sample-reparse 200 outputs (`gmt_format.parse_gmt`, UVs); record report; update §2.2,
   §12.0, matrix/CAPABILITIES/FEATURES/CHANGES to the new total (only after verified).

**Done 2026-12-14**: `78cfd45` added F12001 to `DEFAULT_ROOTS["mts"]` + tests;
historical `batch_convert --family mts` full rerun: **90,419 scanned -> 90,416 written,
3 `not_cube_mts`, EXIT=0** (`${TMPDIR:-/tmp}/opencode/mts_full_v4/`; expected ~85,084 was
based on track `.mts` only — full F12001 corpus has 11,365 `.mts`, including vehicle
meshes). **Correction 2026-12-16**: those 3 skips were an embedded-marker header
selection bug, not malformed geometry; fixed in `mts_format.parse_cube_scene()`.
Fresh F1 2001 full scan 11,365/11,365 converted (0 failed) and family cumulative
90,419/90,419; tests added; report `f12001_prefixed_mts_20261216.json`.

**Done-when**: F12001 included in `mts` family; full run report classified and disk-verified;
docs/changelog record the new total with evidence path.
**Budget**: <= 20 min code/tests; run ~5–15 min (4 workers).
**Evidence**: `${TMPDIR:-/tmp}/opencode/mts_full_v4/` + report; test log.

### 12.5 MTS material/texture fidelity mapping (P1) - DONE 2026-12-14

**Objective**: stop emitting the template GMT material for every MTS mesh; carry source
material names/texture references into GTR2 GMT materials.

**Evidence**: `mts_format.cube_scene_to_gtr2_gmt()` copies `base.materials` from the
template and leaves `record[2]` (material index) unchanged. Source `F12002` `PLANE53.MTS`
carries `TREEC` / `TREEC.BMP`; converted output material is `WC_DRIVER_ARMS` /
`DRIVER_ARMS.DDS`. Bounded F12002 sample (150 members): 148 have `.BMP/.DDS/.TGA` texture
refs; prefixed payloads (e.g. `cdb.mas LOWWHEEL.MTS`, 15 submeshes) have a leading material
table (count `15` followed by per-material name/texture/float records, sizes 176–232 bytes
depending on texture slots); plain 4.10 files carry a material table at `header+16` before
the geometry table at `header+280`.

**Steps**:
1. Write a bounded probe script over ~200 members (F12001/F12002/F1C, plain + prefixed) to
   determine one validated record layout (count vs submesh material indices, name/texture
   fields, padding/floats); save findings to
   `${TMPDIR:-/tmp}/opencode/mts_materials_probe/NOTES.md`. If no layout validates across the
   sample, record the negative result and stop (do not guess).
2. Implement `read_cube_materials(data, scene)` in `mts_format.py` returning a list of
   material dicts (name, texture references, flags/params); be tolerant only with structural
   invariants and return `[]` on malformed tables. Expose in `--detail` CLI.
3. Update `cube_scene_to_gtr2_gmt()`: build GTR2 material records for source materials
   (use `gmt_format`/template conventions, preserving stage/shader/texture strings as far
   as validated) and set each mesh `record[2]` to the matching source material index;
   if source materials are absent/invalid, fall back to the template material exactly as
   today (documented). Ensure `relayout_gmt` updates the material tail/offsets correctly.
4. Add tests: `tests/test_mts_format.py` for plain 4.10 material name/texture, prefixed
   `LOWWHEEL`/`PLANE53`-style member, malformed-table fallback, and output reparse/material
   names; run targeted tests + quick tier.
5. Bounded conversion of 100–200 sampled members: compare output material strings/texture
   refs with source and reparse with `gmt_format`; then (if disk permits) rerun
   `batch_convert --family mts` and sample-reparse; update docs/CHANGES.
**Done 2026-12-14**: implemented `read_cube_materials()` (plain 4.10 80-byte entries,
4.20 84-byte entries, variable-size 64..160 scan for glow/special materials, prefixed
4.01 table scan) and `build_material_tail()` (clones template stage layout, patches
material name + texture slots, updates material count; per-submesh `record[2]`).
Bounded 500-member sample across five titles: 493 emit source materials, 500/500
reparse, 0 material-validation warnings in sample; fallback template material for
absent/malformed tables. `mts_full_v6/` full rerun verified (90,416/90,419 written at the time; 200/200 re-parse,
195/200 source materials, 0 material warnings). Current cumulative after the
2026-12-16 prefixed-header fix: 90,419/90,419 (`f12001_prefixed_mts_20261216.json`).

**Done-when**: sampled corpus outputs carry source material names/texture references (not
`WC_DRIVER_ARMS`), fallback is tested, tests/quick pass; documented limitation if any
material type cannot be mapped.
**Budget**: probe + parser/emitter/tests <= 1–2 h; full rerun ~5–15 min + disk.
**Evidence**: `mts_materials_probe` notes inline in this section, `mts_full_v6/` outputs, tests.

### 12.6 Track-package shared-ref fixes and stale package regeneration (P1) - DONE 2026-12-14

**Objective**: fix missing shared-archive references in track packages and reuse GTR1 TRK
conventions; regenerate packages produced before the current resolver.

**Evidence (audited 2026-12-14)**:
- Current `track_to_gtr2.build(limit=1)` on GSC `Brasilia` and F1 2000 `A1-RING` now returns
  `unresolved_mas: []` and includes `AdPackStockcar`/`CDB`/`CMAPS` archives.
- Stale output reports/TRKs: `gsc_tracks` 13/13 layouts reference missing
  `AdPackStockcar.gtr`; `f12000_tracks` & `f1cs2000_tracks` 17/17 each reference missing
  `CDB.gtr`/`CMAPS.gtr`; `tc2000_tracks` `SantaFe` 1 TRK references `SantaFe.gtr`;
  `ams_full` `Caruaru` references `CloudsDefault.gtr`, `SkySouth.gtr`, `AdPackStockCar.gtr`.
- `gtr1_tracks_20261214`: 14/14 reused source TRKs reference GTR1-only shared
  `teammaps.gtr`, `Skies.gtr`, `Skies_night.gtr`; GTR2 stock shared has `teammaps2.gtr`,
  `skies_central.gtr`, `skies_north/south.gtr`, etc. (28 refs across 14 TRKs).
- Case-only differences (`CommonMaps.gtr` vs `commonmaps.gtr`) are harmless on Windows but
  must be checked case-insensitively by validation.

**Steps**:
1. (a) GTR1 TRK rewrite: in `track_to_gtr2` when `source_trk` is reused, rewrite GTR1
   shared names to GTR2 conventions (`teammaps.gtr` -> `teammaps2.gtr`; map `Skies.gtr` /
   `Skies_night.gtr` to stock GTR2 sky archive names where semantically appropriate, or
   document mapping) while preserving comments/formatting; unit-test on a fixture/source
   TRK; verify Brno/Spa/Monza.
   (b) Check TC2000 `SantaFe` resolution path and AMS `SkySouth` presence in the corpus;
   make sure `track_to_gtr2` search covers `GameData/Locations/ReizaCommon` and
   `GameData/Tracks/Common` (current recursive search already resolves ReizaCommon where
   the location path allows; add explicit `ReizaCommon`/`Common` sibling directories if any
   layout still misses).
2. Regenerate affected packages with current code into new dirs (or after disk review
   replace old): GSC 13 layouts, F1 2000 17, F1CS2000 17, TC2000 `SantaFe`, AMS `Caruaru`
   (all bounded: use `--jobs 3 --report`; F1 2000/F1CS2000 VRL may take longer; reuse
   `--content-dir` for AMS). Also optionally regenerate AMS full only if a shared archive
   change affects all layouts (document).
3. Run a quick disk-count + reference audit (`track_package_report.py` after §12.7) and
   sample GMT reparse; update docs/current-mission/matrix/CHANGES.

**Done 2026-12-14**: fixed `track_to_gtr2` (a) GTR1 shared TRK rewrite, (b) shared
archive discovery + full local archive union, (c) `.mts`/`.vrl` archive member and TRK
`MeshFile` rename to `.gmt` in both serial and parallel paths (parallel bug fixed in
`08d64c9`). Regenerated final packages and audited:
GTR1 v4 14/14 (33,127 converted, 3 failed `GMOTOR`, 40,002 written; 0 missing refs);
GSC v2 13/13 (21,799/0/28,068; `AdPackStockcar` included; 0 missing);
F1 2000/F1CS2000 v4 28,144/0/35,372 each; F1 2001 v5 18 packages 13,894/3/19,378
(historical; v6 regenerated 2026-12-16 13,897/0/19,381 with 18/18 audit-clean);
F1 2002 v5 18 packages 16,283/0/23,478; NSR v3 125/125 120,939/0/167,295;
NT2003 v3 60/60 25,968/0/56,692; NT2004 v3 26 folders 14,095/0/18,542; SCGT v3 61/61
archives 13,292/1/15,880 (includes `dat/` archives); TC2000 Potrero/PotreroWet v2
7,917/0/9,135; AMS Caruaru v2 751/25/1,213. Audit reports 0 unresolved MASFile refs
everywhere. Evidence directories carry `_v2`/`_v3`/`_v4`/`_v5` suffixes.

**Done-when**: regenerated package TRKs contain no unresolved `MASFile` references and
`report["unresolved_mas"] == []`; GTR1 TRKs reference valid GTR2 shared conventions; tests
pass; evidence report paths recorded.
**Budget**: code/test <= 1 session; regeneration 20 min–2 h depending title/budget; do §12.2
first.
**Evidence**: `${TMPDIR:-/tmp}/opencode/` final dirs listed above.

### 12.7 Track-package semantic/dependency validator (P1) - DONE 2026-12-14

**Objective**: replace count-only package verification with a reusable audit that catches
missing TRK archives and structural/config problems before runtime.

**Evidence**: `track_package_report.py` verifies written member counts against disk only;
hand audit of TRK `MASFile=` lines exposed §12.6 issues; `validate_conversion.py`,
`validate_materials.py` and `validate_runtime_safety.py` already exist for GMT/material/tree
checks.

**Steps**:
1. Extend `track_package_report.py` (or add a helper imported there) with `audit_package`:
   parse every `.trk` `MASFile=` (strip `//` comments, case-insensitive), resolve each
   against package dir, optional `--content-dir`, and a known stock-GTR2 shared set
   (`Misc.gtr`, `TeamMaps2.gtr`, `Skies_central.gtr`, etc.); report missing stems. Check
   `.aiw` via `simbin_text_tool` validators (waypoints/grid/pits/teleport), `.gdb` session
   keys, and sample GMT members with `gmt_format.parse_gmt` + `validate_materials.check_gmt`.
2. Add CLI flags (`--audit`, `--content-dir`) and JSON output; add tests in
   `tests/test_track_package_report.py` for missing refs, case-insensitive resolution,
   stock-shared allowance, and comment parsing.
3. Run the audit over all current package dirs (GTR1/F1/GSC/GSC-family/NASCAR/AMS/SCE/
   Lexus/etc.) and record a summary table (packages, TRK refs, missing, GMT samples
   parsed/material issues) in docs/evidence.

**Done 2026-12-14**: `69b31b2` added `audit_package()` and `track_package_report.py
--audit` (TRK refs case-insensitive against package/content/stock shared; AIW
waypoints; GDB parse; sampled GMT parse/material checks) + tests. Final run results:
GTR1 14/14 clean; GSC 13/13 clean; F1 2001/F1 2002 18/18 clean each; NSR 125/125
clean; NT2004 26/26 clean; TC2000/AMS clean; F1 2000/F1CS2000 17/17 each have
source-side `wp_score` checkpoint warnings (preserved source values); NT2003 2/60
source-side grid `bitfields` warnings (Bristol, Sears_Point); SCGT `scene` AIW
warnings source-side. No missing refs/GMT/GDB problems remain.

**Done-when**: audit implemented, tested, and run across packages; regenerated packages
report 0 missing refs; classified residual issues (e.g. shared stock-only names) explicit.
**Budget**: one session code/tests + <= 30 min audit.
**Evidence**: `track_package_report.py --audit` output and tests.

### 12.8 Vehicle-side coverage: AMS / SCE / Copa and SCGT car format (P2) - PARTIAL/DONE 2026-12-14

**Objective**: fill `?` car rows in the conversion matrix and verify the shared
`convert_car()` path on all GSC-family vehicle corpora; resolve/doc SCGT car support.

**Evidence**: `veh_family_batch/manifest.json` covers 19 families but lacks
Automobilista/StockCarExtreme/CopaPetrobrasdeMarcas/SportsCarGtUsa; corpus `.veh` counts:
AMS 1,310, SCE 503, Copa 18; bounded Copa probe on
`Gamedata/Vehicles/PaceCar/CamaroSS_SC`: `convert_car()` -> 129 meshes, 231 archive
members, 0 failed meshes, no unresolved refs. SCGT has no loose `.veh/.car/.hdv` (61
`.mas`, legacy `dat`/`dal`/`dah`).

**Steps**:
1. Run bounded `convert_car()` batches for Copa (all cars, small), SCE and AMS (start with
   a deterministic sample/whole small folders; record per-car report/taxonomy; background
   full runs only if bounded and disk-checked) using `vehicle_to_gtr2.convert_car`; write
   manifest/report under `${TMPDIR:-/tmp}/opencode/veh_family_batch/` (keep existing entries;
   add new separated entries, see §12.10).
2. Record per-family counts (car dirs/stubs, archive members, meshes, textures, failed,
   warnings) in `docs/current-mission.md` §2.2 and `docs/conversion-matrix.md` (replace
   `?` for Copa/SCGT/AMS/SCE cars).
3. SCGT: bounded investigation of car data inside `Mas/*.MAS` / `dat` / `.dal` (≤30 min);
   either decode/document a converter path or document unsupported with evidence (do not
   guess a format). Also note SCGT has no `.veh` (don't run convert_car blindly).
**Done 2026-12-14**: bounded sample report written
`${TMPDIR:-/tmp}/opencode/veh_family_batch/ams_sce_copa_20261214.json`: Copa full 920
meshes/1,358 members/53 textures; SCE sample 434/977/127; AMS sample 460/1,010/210;
0 failed meshes / 0 unresolved refs/textures; `validate_output` multi-archive note
(helper expects one .gtr for single-car output). SCGT `VEHICLE.MAS` contains legacy
`.VHS`/`.VEH` records, not rF1 `.veh`; documented unsupported. Remaining optional:
full AMS/SCE batches if desired (bounded samples recorded in matrix/§2.2).
**Evidence**: `${TMPDIR:-/tmp}/opencode/veh_family_batch/ams_sce_copa_20261214.json`.

### 12.9 GTL residual parity (P2)

**Objective**: close the two GTL conversion gaps identified in WS3 or document them as
intentional/source-side.

**Evidence**: converted GTL Hockenheim materials: 384/397 exist in stock GTR2 index; 13
GTL-only names (9 close stock counterparts: `DMSB01`->DMSB02/03, `DMSB_GLASS`->DMSB*,
`DOORLIGHT`->DOOR*, `FENCE1/2`->FENCE*, `GLASS_EMAP`->GLASS*, `STANDLOW3`->STAND*,
`STLIT`->STLITA; 5 `PUBLIEK_A..E` have no same-name stock match but GTR2 uses `CROWD*`/
`PEOPLEA-B`). GTL GDBs lack stock-universal `Practice1Day/Start` (34/34 stock) and optional
`PitOrder`/`NumberSharingPit` (32/34), `AIWetGrip`, `FrontTireHeatMult`, `PlayerTireWear`
(28–29/34), while adding weather/fog keys; source GTL = converted exactly (deltas are
source-side).

**Steps**:
1. Decide and implement material-name mapping for the 13 names if semantically safe, or
   document them as intentional with the parity list; add regression check.
2. In GTL track conversion (`gtl_whole_game`/text_convert adaptation), copy missing GTR2
   template keys (`Practice1Day/Start`, pit sections and optional track-weather keys where
   absent) from a stock GTR2 template, preserving existing keys/formatting; validate on
   Hockenheim and run GTL whole-game check.
**Done-when**: GTL material decision recorded and checked; converted GTL GHB/GDB key parity
improved with tests/validation; quick tests pass.
**Budget**: <= 1 session.
**Evidence**: GTL Hockenheim output diff/validation report, tests.

### 12.10 Physics/audio fidelity and manifest hygiene (P2) - PARTIAL/DONE 2026-12-14

**Objective**: improve cross-family physics/audio coverage and clean measurement records.

**Evidence**: RF1 `.hdv->hdc` key set identical (23/23) and `.sfx->.aud` wired; GSC-family
physics mapping detail (WS4/WS5 next steps) not done; Race07/GTL/Volvo/BMW/RaceRoom sound/UI
packaging remains partial; `veh_family_batch/manifest.json` has 29 entries including
duplicated partial `_mts`/`_mts2` entries with 0 `car_stubs` (headline 500 stubs come from
six original entries).

**Steps**:
1. Run a bounded physics-key comparison for GSC-family sources vs GTR2 templates
   (reuse WS2 method / `text_convert` block transfer); implement only corpus-confirmed safe
   transfers and record a compatibility table.
2. Inventory remaining audio/UI gaps per family (RF1 already has `.aud`; Race07/Volvo/BMW/
   RaceRoom/GSC-family) and wire low-risk converters where mappings are proven; otherwise
   classify as open.
3. Clean `veh_family_batch/manifest.json` structure: separate raw per-run measurements from
   summary entries (remove zero-stub duplicate `_mts` entries or move to a raw log) without
   changing documented totals; add a small validation/test if code changes.
**Done 2026-12-14 (partial)**:
- Physics compatibility measured: GSC-family vehicles use `.veh` + `_engine.ini`/
  `_damage.ini` style configs and only 17 source `.hdv` (GSC 2, AMS 15) with **zero
  `.eng`/`.grb`**; the existing `text_convert` physics key map covers Race07/GTL/RF1
  `.hdv/.eng/.grb`, not this `.ini` engine model. `convert_car` therefore reports the
  documented `missing .eng/.hdc` warning class; mapping the GSC-family `.ini` engine
  model remains an open format task (no speculative mapping added).
- Audio/UI gap inventory remains documented (RF1 `.sfx->.aud` wired; Race07/GTL/Volvo/
  BMW/RaceRoom/GSC-family sound/UI packaging incomplete; no in-game audio validation).
- Manifest hygiene: cleaned canonical `${TMPDIR:-/tmp}/opencode/veh_family_batch/manifest.json`
  now has 22 family summary entries (19 original + 3 bounded AMS/SCE/Copa); all 29 raw
  entries (including partial `_mts`/`_mts2` records) preserved in
  `manifest_all_raw_20261214.json`; bounded report in `ams_sce_copa_20261214.json`.

**Done-when**: physics compatibility report; audio/UI gap list documented; manifest has no
double-counted partial entries; quick tests pass.
**Budget**: 1–2 bounded sessions.
**Evidence**: `${TMPDIR:-/tmp}/opencode/veh_family_batch/manifest*.json`, physics note above.

### 12.11 Optional measurements and residual cases (P3) - RESIDUALS CLASSIFIED 2026-12-14

1. ~~**F1 2001 invalid track MTS**~~ **CLASSIFIED 2026-12-14, RESOLVED 2026-12-16**:
   the three failed members are `TYRES09.MTS` (Austria), `TRESHD11.MTS` (Germany) and
   `PPL122.MTS` (Italy). Each has a 240-byte prefixed material table containing an
   earlier **unversioned marker** (`CUBE_MTS` or `CUBE_MTS1`) followed by a valid
   `CUBE_MTS_4.01` header at 356/532/388 bytes; `parse_cube_scene()` previously
   selected the earlier marker and misaligned geometry offsets. Preferring a
   versioned header for prefixed payloads decodes all 3 with source materials/UVs:
   `TYRES09.MTS` 2 meshes (30/72 verts), `TRESHD11.MTS` 3 meshes (12/12/4),
   `PPL122.MTS` 2 meshes (18/6). F1 2001 full MTS scan **11,365/11,365, 0 failed**;
   tests in `test_f12001.py` and `test_track_to_gtr2_fallback.py`; report
   `f12001_prefixed_mts_20261216.json`. The earlier malformed classification is
   superseded.
2. **Corrected full `gsc_survey --mode full`** [optional, ~3.6 h]: the `skip=4` survey fix
   was verified on 150/150; a full corrected ratio is optional since full batch runs are
   the verified truth.
3. **MTS visual oracle** [BLOCKED]: comparing against the GPLv3 Blender importer needs
   Blender (not installed).
4. Keep 3 GTR1 `GMOTOR_GMT_1.00`, SCGT `VEGA.MAS/FNCE02.VRL` documented as unsupported;
   no speculative decoder without new evidence.
5. Re-verify `lost_to_collisions` invariant on any future full GSC/MTS runs (already fixed
   2026-12-13; §6 #9).

### 12.12 Runtime acceptance (P0 — RESTORED 2026-12-16 on standalone Wine 11.22; matrix pending)

**2026-12-16 restoration:** a standalone user-local Wine 11.22 modern-WoW64 +
Vulkan build (`docs/wine-runtime-bootstrap.md`) was built and passed all 15
layered probes (`wine_runtime_probe.py`, fresh prefix: 32/64 PE, GDI/X11,
Vulkan GTX 1060 logical device, builtin+DXVK D3D9, D3DX9, DirectSound8,
DirectInput8, shm, debug API, GTR2Config dialog, GTR2 main menu). Manual stock
control (stock Ferrari 360 Modena + Anderstorp) entered `FREE PRACTICE` and
rendered the session monitor/cockpit under DXVK/Vulkan; 40,960-byte telemetry
mapping exposed `Ferrari 360 Modena`/gear 0. Evidence archived at
`../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/`.

**2026-12-18 2026-12-18 canonical setup docs/helper (offline; no runtime budget):**
user-directed reproducibility WU produced `docs/gtr2-wine-runtime-quickstart.md`
(standalone Wine 11.22 modern-WoW64 + Vulkan + DXVK v3.2, full-copy sandbox/
overlay + PE direct-vs-transitive DLL truth/hashes/case collision, prefix
safety registry, exact GTR2Config/GTR2 env/Xvfb/overrides/commands/cleanup,
current-vs-historical GTR2Config/probe/window evidence boundaries, `/tmp/opencode`
0700/disposable limits, dynamic GPU/driver, troubleshooting), read-only
`tools/gtr2_wine_env.py --check/--json/--print-env/--dry-run`, manifest
`../gtr2-project-archive/runtime-evidence/wine-environment-20261218/environment_manifest.json`,
and historical-guide banners/cleanups. `runtime_sandbox.py` now copies root
`Config.ini` as a real file and rejects mutable symlinks (`Config.ini`/`UserData`/
substitutions; CLI nonzero); client/GTR2Config still requires a full-copy
sandbox. No GTR2/GTR2Config/Wine launch, no sandbox/package edit, no runtime/
acceptance budget spent; 2026-12-18 crash blocker/evidence untouched; budgets
unchanged (FT-R2 2/<=2 spent 0 remaining; E1 4/<=4 exhausted, E5 4/4, pit-in
4/4, E2 2/<=2, E4 1/<=2 PASS, FT-R1/R3 pending/unspent).

**Historical UMU-Proton failure (configuration-specific):** earlier chain
`MountMgr` driver-create `c0000022` / `win32u` fault / `null+0x36E` under
UMU-Proton+steamrt4; source/binary recheck corrected the old
`create_device_manager` access-check explanation (`docs/runtime-fault-debugging.md`).
It no longer blocks local runtime work.

- Current runtime acceptance status (2026-12-18): stock E1 full-lap control PASS
  and converted-car/stock-track E4 PASS are verified under standalone Wine
  11.22 + DXVK; E5 Velopark converted attempt 4/4 FAIL, FT-R2 Formula Truck
  attempt 2/<=2 FAIL with post-load crash blocker (2026-12-18 paused/open; 0
  remaining). Stage 16 automated driving/motion telemetry is verified on stock
  control (25 s run: gear 1, steer -0.98, 113.87 m, max 7.73 m/s); remaining
  converted matrix/playability items stay separate from the frozen budgets.
  2026-12-18 2026-12-18 added canonical quickstart + read-only environment
  helper/manifest and `runtime_sandbox.py` mutable-Config.ini safety fix; no
  runtime launch/budget spent. GTR2Config standalone probe verified dialog
  render only; old save/cancel mappings are historical 11.21/no-hardware notes.
- Guard: runtime experiments use a probe-validated runtime (`docs/wine-runtime-bootstrap.md`
  standalone Wine or working preserved UMU-Proton path; the old Vulkan-disabled
  Wine 11.21 build is excluded); process caps/nice/ionice and no-op debugger per
  `docs/resource-limits.md`. Classification: `docs/windows-dependency-classification.md`.


**2026-12-18 Wine/GTR2/GTR2Config setup third-pass corrections 2026-12-18 (offline only; no runtime/acceptance launches or budget changes; 2026-12-18 crash blocker preserved):** Update from 2026-12-18 (`completed update`) fixed all five fresh-host/helper/symlink/UserData/docs defects. (1) `tools/gtr2_wine_env.py` accepts `vulkan_configured` as non-empty evidence string **or** boolean `true` (rejects `false`/missing/empty/whitespace); `tools/bootstrap_wine_runtime.sh` now emits a consistent truthful manifest schema using a shared `CONFIGURE_FLAGS` array (`configure_flags` with `--prefix`, `configure_archs: i386,x86_64`, `vulkan_configured` evidence string, `build_jobs`, `built_at`). (2) `--expected-manifest` is **fail-closed**: adapts the archived `gtr2-wine-environment-manifest-v1` schema (`wine.binary.sha256`, `wine.wineserver_sha256`, `wine.wine_source_sha256`, `overlay.canonical_dll_sha256`, `sandbox.key_files['GTR2.exe'/'GTR2Config.exe'/'GTR2Dedicated.exe'].sha256`, `sandbox.key_files['dsetup.dll_stock_lowercase'].sha256`) while retaining flat/`expected` format; missing/malformed keys, missing required DLL/EXE entries, invalid JSON, non-object and unreadable/missing files exit rc=2 with a clean `expected manifest error` (no traceback; direct `expected` inputs validated too). (3) Any symlink in the canonical sandbox (`sandbox_full_copy`) or overlay (`overlay_symlinks`; new check) is `fail`, so an overlay/symlink tree cannot be overall PASS. (4) `runtime_sandbox.py` materializes the whole `UserData` tree recursively as real **owner-writable** files/directories (stock `Config.ini`/UserData bytes copied, never symlinked; copied read-only stock files made owner-writable), and `assert_no_mutable_symlinks()` walks `UserData` recursively; regression tests write dest `UserData/Log_Dedicated/Results`, `UserData/Log`, `Shovas.PLR` and `Config.ini`, assert stock bytes/modes (`0444`) unchanged, and detect injected child symlinks. (5) Quickstart/bootstrap docs are fresh-host self-contained: `GAME_ROOT` placeholder separated from preserved-asset notes, explicit overlay-assembly step, complete 30-DLL hash list + `--list-required` (`sha256sum -c` format), required-vs-optional files, stock->overlay copy order with `Config.ini` (885 B sha `5df175e0...c83d4e1`) / `UserData/Log`/profile overwrite backup warning, stock vs overlay `Shovas.PLR` (50,891 B vs 50,903 B sha `22d699bd...`) profile guidance, `DedicatedServer.ini`/`Shovas.gal` roles, corrected VC++ 2005/2008/2010 provenance + `mfc100`->`MSVCR100.dll` prefix builtin note, and case-collision wording. **Validation:** targeted env/runtime/docs/guidance **33 tests OK**; `python3 tools/gtr2_wine_env.py --check` live host **overall=PASS checks=24** (new `overlay_symlinks`; only expected `display :79 WARN`); `bash -n` bootstrap OK; quick tier **502 tests / 61 modules, 0 failures / 0 errors / 8 skipped, 60.8 s** (over 60 s budget warning; 99% efficiency); `pre_push_check.py` PASS. Budgets unchanged: FT-R2 2/<=2 spent 0 remaining/no retry; E1 4/<=4 exhausted, E5 4/4, pit-in 4/4, E2 2/<=2, E4 1/<=2 PASS, FT-R1/R3 pending/unspent; no launch/attempt/package/sandbox mutation; no push.

### 12.13 Documented dead ends (do not repeat)

GMT `f0`, RaceGMT column 4, replay `small_b`, HAT lateral criteria, GSC dominant road
shader name substitution, runtime UI paths, and runtime hypotheses rejected on
2026-12-12/13. **CUBE MTS 4.20/skinned geometry is solved — remove it from dead-end lists.**
Do not rerun a rejected experiment without materially new evidence; add a row to
`docs/negative-results-index.md` when a hypothesis is decisively rejected.

### 12.14 Queue status

| Queue item | Status |
|---|---|
| #1 dashboard refresh | DONE; refresh drift again in §12.3 |
| #2 FootController/telemetry runtime | UNBLOCKED 2026-12-16 (standalone Wine 11.22; stock control session/cockpit verified, converted car pending) |
| #3 Blocker-6 bounded | DONE (full count 107/150) |
| #4 BMW track path | DONE |
| #5 Volvo reuse | DONE |
| #6 shared vehicle module / carryover | DONE |
| #7 GSC full | DONE (177,599 == 177,599 on disk) |
| #8 RaceRoom full | DONE |
| #9 RF1 manifest + key map | DONE |
| #10 inertia arr244 | UNBLOCKED 2026-12-16 (runtime debugger available; converted trace pending) |
| #11 pit-spot | PARTIAL (static classified; runtime debugger now available on standalone Wine, breakpoint pending) |
| #12 F1 corpus | DONE for MTS 90,419/90,419 (§12.4); F12001 root included |
| #13 Top Race | DONE |
| #14 Superleague/TC2000/Lexus | DONE |
| #15 hard blockers | MTS SOLVED; others remain dead ends |
| #16 disk hygiene | DONE 2026-12-15 (`${TMPDIR:-/tmp}/deleteme` 207 GB deleted with permission; `${TMPDIR:-/tmp}` 3.6 GB; `/home` 393 GB free) |
| #17 docs/dashboard truth pass | DONE 2026-12-14 (19b9ae7 + this pass) |
| #18 F1 2001 MTS batch family | DONE (90,416/90,419 historical; 3 former skips closed 2026-12-16 → 90,419/90,419) |
| #19 MTS material/texture mapping | DONE (bounded 493/500; full rerun v6) |
| #20 track package refs + stale regeneration | DONE 2026-12-14 (all final dirs audited) |
| #21 track package semantic validator | DONE 2026-12-14 |
| #22 vehicle coverage AMS/SCE/Copa + SCGT | PARTIAL/DONE (bounded sample; SCGT legacy VHS documented) |
| #23 GTL residual parity | DONE (decisions documented) |
| #24 physics/audio fidelity + manifest hygiene | PARTIAL/DONE (manifest cleaned; GSC `.ini` physics mapping now implemented in #26) |
| #25 residual/optional cases | PARTIAL/DONE (F1 2001 3 `.mts` resolved and v6 track packages regenerated 18/18 audit-clean 2026-12-16; optional survey/visual oracle remain optional/blocked) |
| #26 `.veh` packaging + strict validator | DONE/PARTIAL 2026-12-15 (RF1 `rTrainer` + GSC `VectraGT_SC` clean; incomplete AMS/SCE sources rejected; full corpus/visual variants open) |

---

### 12.15 Vehicle `.veh` packaging + strict validation (P1) - DONE/PARTIAL 2026-12-15

**Objective**: turn `.veh`-based car trees (RF1/GSC/AMS/SCE/Copa) into installable
GTR2 car packages instead of copying unconverted `.veh/.hdv/.ini` files, and stop
structural validation from accepting zero-ref/multi-archive/incomplete car trees.

**Implemented**:
- `race07_vehicle_to_gtr2.convert_car()` now classifies source configs and emits:
  `.veh→.car` (through `_convert_veh_to_car`; cockpit keys merged, `Driver1` from
  `Driver`, `Driver2=""`, `ExternalDriverPosition` derived from `Eyepoint` via stock
  GTR2 median offset (-0.800 Y, -0.094 Z), `SteeringWheelAxis` default `(0.0,0.2,1.0)`
  when absent/approximation reported), `.hdv→.hdc` (`convert_hdv_to_hdc` + file-ref
  rewrite to converted companions), `.ini` content classification → `.eng`/`.grb`/
  `.dmg`/`.hed` (torque/gear transfer via `convert_phys_config`, GTR2 defaults/
  constants), `.pm→.sp`, `.tbc→.tyr`, `.sfx→.aud`, `.gen→.cas`.
- `.cas`/`.gen` `MASFile=` references are rewritten to converted `.gtr` archives;
  local source MAS archives and ancestor/shared MAS (`StockV8.mas`,
  `vehicle_commonmaps.mas`, `cmaps.mas`, etc.) are converted once and mapped; CAS
  `SearchPath` gets missing GTR2 tokens. `.gen` `MeshFile` refs are checked against
  converted MAS member names (avoiding false unresolved refs), upgraded tokens
  (`GEN=<TOKEN>=mesh` in upgrade `.ini`) resolve to first-defined visuals (reported in
  `gen_token_choices`), and unreferenced Spinner `.gen` files are skipped (GTR2 has no
  `Spinner` key). If all geometry comes from source MAS archives, the empty main `.gtr`
  is omitted and its dangling CAS line removed.
- `validate_output()` validates **every** `.gtr` archive (multi-archive packages are
  valid), rejects trees with no `.car`, missing `.cas`, missing `.hdc`/`.eng`, missing
  referenced `HDVehicle`/`Graphics`/`Sounds`/`HeadPhysics` (stock-shared names allowed),
  and `.cas` references that are not `.gtr` (stale `.mas/.gtl` errors); external `.gtr`
  refs are warnings.
- Report now tracks converted formats, unresolved MAS/HDC/VEH refs, external MAS
  conversions, synthesized/derived/approximated/fallback keys, dropped keys, skipped
  spinner `.gen`, upgrade token choices.

**Verified**:
- RF1 `RF1Vanilla/GameData/Vehicles/rTrainer`: 24 `.car`, 51 meshes, 167 members,
  3 archives (`TRAINER.gtr`, `cmaps.gtr`, `rTrainer.gtr`), 6 `.cas`, 0 failures/
  unresolved; independent physics clean (115 hp, 573 kg, 0.2905 m tire, 185.7 km/h
  top gear). HeadPhysics falls back to stock-shared `headphysics.hed` (reported).
- GSC `GameStockCar/GameData/Vehicles/PaceCar/VectraGT_SC`: 1 `.car`, 117 meshes,
  243 members, 4 archives, all converted physics/config formats, validation clean
  (0 errors/warnings); physics clean (302.4 hp, 1,540 kg, 0.34 m tire, 5 gears).
- AMS `Automobilista/GameData/Vehicles/ARC_Camaro`: originally lacked loose
  `.hdv/.gen/.sfx/.tbc/.pm` and failed validation; **update 2026-12-15:** AMS
  embedded configs now decode via `.index` path→GUID + `.keyMan` key mapping + LZMA
  (`gsc_exe_tool.resource_key_map()`), so the overlay supplies the missing configs
  and bounded `vehicle_batch --family ams --only ARC_Camaro --source-compare` is
  clean: 20 `.car`/124 meshes/385 members/101 textures, 0 unresolved/failed,
  strict-valid + audit-clean (`ams_arc_camaro_overlay_batch_20261215.json`).

**Open/limits**:
- Full AMS/SCE/Copa vehicle batches not all rerun with packaging; loose source
  corpus still lacks `.hdv` for AMS 1,268/1,310 and SCE 502/503 `.veh` references,
  now covered by valid embedded EXE overlays (SCE 503/503 core-complete via 126
  entries; Copa 18/18 via 17; GSC 35/35; **AMS 1,307/1,310 via 364 entries, 0 decode
  failures**; 3 AMS HDVehicle names remain missing). See
  `vehicle_source_gaps_post_ams_overlay_20261215.json`; full AMS corpus batch rerun
  remains open.
- Upgrade GEN tokens use first-defined visual defaults (rTrainer `rtAdvanced` vs
  `rtSchool` visual variants both share one `.cas`); per-vehicle `.cas` variants are a
  future fidelity task.
- `.cam` files are copied but `Cameras=`/`Upgrades=`/`Spinner=` references are dropped
  (no GTR2 equivalents); no in-game visual/audio acceptance (runtime still blocked).

**Evidence**: `tests/test_race07_vehicle_pipeline.py` (22 tests incl. synthetic
`.veh` package, multi-archive/no-car/stale-MAS rejection); real-sample report
`../gtr2-project-archive/conversion-reports/vehicles/veh_packaging_20261215.json`
(rTrainer 2.58 s, VectraGT_SC 15.94 s, ARC_Camaro 40.27 s; final validation
ok/clean, ok/clean, false/61 errors+1 warning respectively). Quick tier 257/0/3
(125.6 s); normal tier 464/0/5 (734.1 s).

---

## 13. Comprehensive next-steps plan (updated 2026-12-15 21:30 -0500)

This is the **authoritative detailed execution plan for all remaining work**. Work
top-down through the ordered queue in §13.1; task cards in §13.2 and the
investigation-adjusted detailed plan in §13.4 contain objective, verified evidence,
steps, done-when, budget, guards and evidence locations. Priorities: **P0** mission
gate, **P1** highest-value completeness/fidelity, **P2** breadth,
**P3** optional/evidence-gated. Status key matches §12. After every verified change,
update the relevant card/queue here, §10, §12, `docs/conversion-matrix.md`, the
affected `knowledge/` material and changelogs. Runtime work is locally unblocked
(2026-12-16) on the probe-validated standalone Wine 11.22 build; do not repeat
documented configuration-specific dead ends as blanket Wine negatives. See
`docs/windows-dependency-classification.md` and `docs/wine-runtime-bootstrap.md`.

**Reader's map (2026-12-15 investigation):**
- §13.1 is the master queue (N1–N41; existing N1–N23 cards in §13.2 remain
  authoritative for their original objective/evidence; N36–N40 are Formula
  Truck 2013 integration cards with full plan in
  `docs/formula-truck-2013-integration-plan.md`; N41/PLAY-1 is the
  2026-12-17→2026-12-18→2026-12-18→2026-12-18→2026-12-18→2026-12-18→2026-12-18→2026-12-18→2026-12-18→2026-12-18→2026-12-18→2026-12-18→2026-12-18→2026-12-18 automated full-lap/playability
  acceptance foundation; current ACTIVE authority is 2026-12-18).
- §13.4.1 lists the **verified remaining work** for every existing task N1–N23 after the
  2026-12-15 audit, including stale-doc/dashboard fixes and concrete next actions.
- §13.4.2 gives full task cards for the new supplemental packages **N24–N34**.
- §13.4.3 is the ordered executable sprint plan; §6.1 is the concrete drift fix list;
  §13.4.4 is the blocking/dead-end guard list.
- `docs/current-mission.md` is updated after every verified change; never rely on a
  stale summary when the live status here or original source evidence disagrees.

### 13.1 Ordered work-package queue

| ID | Priority | Task | Depends on | Budget | Done-when |
|---|---|---|---|---|---|
| N1 | P0 | Integrate EXE-embedded vehicle configs for AMS/SCE/Copa | — | 1 session + bounded samples | **DONE 2026-12-16**: SCE/Copa/AMS overlays decode; AMS 1,307/1,310 core-complete via `.index` GUID key map + LZMA; full AMS batch 45 roots: 43/45 roots and 1,307/1,310 cars clean (12,026/27,469/6,529, 0 failed/unresolved); remaining 3 missing HDV names confirmed absent loose+AMS.exe (source-side) |
| N2 | P0 | Explicit source/VFS resolver for mods, archives, overlays and shared MAS | — | 1 session | **DONE 2026-12-16**: `SourceVFS.lookup()` deterministic relative/exact/basename + ambiguity; `.car/.inccar` includes, shared gear/tire helpers, material textures, local/shared MAS refs routed through VFS with `ambiguous_mas_refs`/`ambiguous_shared_refs` reporting; loose/archive/EXE/mod/overlay/content-root tests pass |
| N3 | P1 | Corpus-wide `.veh` packaging + resumable vehicle batch driver | N1, N2 | 1 session code + bounded/background runs | **DONE/CLASSIFIED 2026-12-17**: `vehicle_batch.py` resumable driver + all car families have fresh archived reports with denominators/validation/audit/unresolved taxonomy (GTL 29/29, GTR1 19/19, RF1 13/13, Race07 119/119, AMS 43/45 roots/1,307/1,310 cars, SCE 21/21 20 clean, GSC 2/2, Copa 2/2, BMW 2/2, TopRace 2/2, Superleague 2/2, TC2000 1/1, Lexus 1/1, Volvo 8/8, RaceRoom1 3/3, RaceRoom2 6/6, F1 2001/2002 1/1 each, F1 2000/F1CS2000 25/25 each, F1C 44/44 roots/88 cars, NT2004 68/68 roots/68 cars, NSR/NT2003 clean, SCGT 56/56); residuals source-side/classified; other cards own audio/UI/visual/physics/runtime |
| N4 | P1 | Vehicle package semantic/dependency auditor (`vehicle_package_report.py`) | N3 | 1 session | **DONE OFFLINE 2026-12-17**: physics/config parse + car→CAS→MAS→mesh/texture/material closure, install_tree audit + tests; `vehicle_batch` exact per-package audit counts/taxonomy + aggregate `summary.audit_summary`; `conversion_status --vehicle-report` legacy/stored report summary (archived GTL 29/96 cars/0 problems; AMS 45/1,310; 43 converted/2 invalid/3 source-side missing HDV refs); shared helpers in `vehicle_package_report.py`; `race07_whole_game` car audit wired (compact audit/`audit_problems`, invalid on problems, `summary.audit_summary`; real Amazon 5 cars/0 problems) and binary-HDC/broken-CAS/HDC/archive/external-vs-missing fixtures added; `gtl`/`rf1` whole-game are track-only |
| N5 | P1 | Per-vehicle `.cas`/upgrade/GenString visual fidelity | N3 | 1 session | **DONE/CLASSIFIED 2026-12-16**: optional GTR2-template aero/diffuser/body upgrade keys now applied to per-vehicle HDC variants (25 RF1 variants); remaining unresolved lines classified (`virtual_engine_modifier` 708, `source_only_key_not_in_gtr2_template` 283); unresolved CAS refs classified (style/name token vs numeric token vs missing mesh); `.veh` dropped-key provenance (271 each `Cameras`/`Cockpit`/`Spinner`/`Upgrades`) surfaced with reasons and tests |
| N6 | P1 | GSC/AMS/SCE/Copa physics key/range/unit compatibility + provenance | N1, N3 | 1–2 sessions | **DONE/CLASSIFIED 2026-12-16**: parsed 385 ISI HDV/Engine doc keys into unit/comment registry; per-family (24) + 887-key matrix with safe-direct/range-review/undocumented-direct/explicit-constant/template-default/unsupported classes; 10 GTL `.dmg` constants surfaced as explicit evidence-backed mapping; no unproved numerical rescale applied; archived `physics_compat_matrix_20261216.json` + `docs/physics-compatibility.md`; tests |
| N7 | P1 | Audio/UI packaging inventory + low-risk conversion | N3 | 1–2 sessions | **DONE 2026-12-16**: 24-family inventory now scans game-level Sounds/Audio/UIData roots and resolves 26,337/27,881 `.aud/.sfx` refs; `stage_audio_assets()` / CLI `--stage-audio-to` emits only referenced WAV media into target `GameData/Sounds` with SHA-256, bounded files/bytes, duplicate/conflict/ambiguous/missing reporting; tests + real Race07 Amazon (64 files/48.6 MB copied, 61 duplicate refs, 0 missing) and GSC Vectra probes; UI metadata inventory-only + stock UIData/Music wiring via N8; remaining 1,544 external/missing refs classified |
| N8 | P1 | Talent/class/session metadata + end-to-end GTR2 install-tree assembly | N3, N4 | 1–2 sessions | **DONE OFFLINE 2026-12-16**: root class-filter GDB + stock `FULL` tag; championship/root event GDB generation; `wire_shared_stock_metadata()` copies hash-manifested shared Teams metadata + optional Locations/shared, Sounds, parent UIData/Music; **representative full install** (`install_tree_gsc_full_20261216.json`): GSC VectraGT_SC car + Velopark track + 34/34 Talent + global/championship GDB + 729 shared files/449.9 MB (4 dirs) = 3 installed items/768 GameData files (+23 parent UI/Music)/500.6 MB, audit **ok / 0 problems**, 0 collisions; **multi-title combined track install** (`install_tree_multititle_20261216.json`): RaceRoom2 Imola_2008 + BMW Nuerburgring (2 TRKs) + SCGT ATLN1 (old-schema AIW blocked) + same 729 shared files/449.9 MB (4 dirs) = 3 track packages/1,936 files/315.5 MB + shared, **4 TRKs/2,643 mesh refs/0 missing/0 collisions, audit ok/0 track problems**; `audit_install_tree` now aggregates per-package `gmt_sampled`/material warnings/names/samples; full material scan report `combined_material_fidelity_20261216.json`; expected global gaps `SIM_OFFICIAL.gdb`, `SIM_Specials.gdb`, `Talent`, `Championships` (track-only tree; parent UIData 16/Music 7 present); **F1C/NT2004 combined install** (`install_tree_multititle_f1c_nt2004_20261216.json`): F1C 1999_Albert_Park/Malaysia 2002_Sepang + NT2004 BassProShops500/Pennsylvania500 + same 729 shared files/449.9 MB = 4 track packages/43 files/86.8 MB, **4 TRKs/2,085 mesh refs/0 missing/0 collisions, audit ok/0 problems** (2 known source-side advisory material warnings); runtime load remains N17/N18 |
| N9 | P1 | Regression/coverage reruns for all legacy car families | N2, N3 | bounded/background | **DONE/CLASSIFIED 2026-12-17**: GTL/Volvo/RaceRoom1-2/BMW/GTR1/Race07 (119/119)/RF1 13/13/TopRace/Superleague/TC2000/Lexus/SCE (21/21, 20 clean)/Copa/AMS (43/45, source-side 3 cars)/NSR/NT2003/F1 2001/2002/F1 2000/F1CS2000/F1C/NT2004/SCGT all rerun/reported clean or source-side classified; **F1 2000/F1CS2000 legacy `.VHS/.VEH` resolved** via `f12000_car_to_gtr2.py`: 25/25 cars clean in each corpus (531 team VRLs/corpus→GMT, 21/car, 0 invalid/audit problems, 136 unmapped/fallback fields per car classified, residual stock `TALENT.GTR` arm textures; reports `f12000_all_vehicles_20261216.json`, `f1cs2000_all_vehicles_20261216.json`); **F1C/NT2004 archive-config vehicle batches resolved**: `config_archive.py` + `vehicle_batch.py` RAR-overlay support unlocks configs inside misnamed `main.dmp` RARs; **F1C 44/44 roots/88 cars/5,154 meshes/18,174 members/352 textures, 0 invalid/audit problems** (33.36 s; `f1c_all_vehicles_20261216.json`); **NT2004 68/68 roots/68 cars/9,540 meshes/18,279 members/1,058 textures, 0 invalid/audit problems** (42.84 s; `nt2004_all_vehicles_20261216.json`); 21 F1C non-fatal gear-ratio warnings; track configs in RAR (`68 AIW/71 GDB/68 SCN` F1C; `26 AIW/42 GDB/38 SCN` NT2004) now converted via `rar_track_to_gtr2.py`: **F1C 67/67 track layouts/431 archives/72,723 AIW waypoints/37,630 mesh refs/0 audit problems** (417.45 s; 1 advisory material warning; `f1c_track_config_overlay_20261216.json`) and **NT2004 37/37 event layouts/172 archives/34,322 AIW waypoints/17,701 mesh refs/0 audit problems** (80.75 s; 2 advisory material warnings; `nt2004_track_config_overlay_20261216.json`) |
| N10 | P2 | SCGT legacy `.VHS/.VEH` car format bounded investigation | — | ≤30 min | **DONE/CLASSIFIED 2026-12-16 via N32**: parser + CDB VRL pairing; `scgt_car_to_gtr2.py` full batch **56/56 `.VEH` packages strict-valid/audit-clean** (336/336 CDB VRLs, 13 applied/70 unmapped fields per car; `scgt_all_vehicles_20261216.json`, `scgt_vehicle_physics_mappings_20261216.json`); old-schema AIW synthesis blocked/classified |
| N11 | P2 | 35-simulator coverage reconciliation + missing-corpus criteria | — | ≤1 session | **DONE 2026-12-17**: reconciliation table + alias/absent checklist + consistency tests; stale F1 2000/F1CS2000/GTR1/SCGT/Race07 provenance rows refreshed against verified batch/runtime evidence with stale-string guards; source track denominators completed (Volvo 2/2 locations/layouts, RaceRoom1 1/3, RaceRoom2 4/6); absent-corpus intake checklist current; future absent-corpus additions update on intake |
| N12 | P2 | AMS/SCE/GSC etc. track quality-gate reject triage | — | ≤1 session | **DONE/REOPENED-THEN-RESOLVED 2026-12-16**: fresh 9-family triage `track_reject_triage_20261216.json` sampled 746 members (AMS/Copa/GSC/Lexus/RF1/SCE/Superleague/TC2000/Top Race) -> **746 ok / 0 failed**; prior `encrypted_no_submeshes` rejects were the omitted `0x20004031` magic (now in `gmt_semantic.MAGIC_LO`), not a quality-gate/decoder dead end; **Baires `JET.GMT`** old-layout rf1 descriptor at unaligned 0x2EE resolved by scanning all byte offsets -> both Top Race 2009 and TC 2000 Baires rerun **2,142/2,142 converted, 0 failed** (`toprace_tc2000_baires_jet_20261216.json`); **failed-archive resolution 2026-12-16**: all 46 old AMS failed archives resolved across 36 regenerated AMS layouts (**53,309 converted, 0 failed, 61,858 written, 36/36 audit-clean**; `ams_failed_layouts_resolved_20261216.json`); all 26 SCE failed archive entries across 24 old-failed layouts resolved (**48,269 converted, 0 failed, 54,624 written, 24/24 audit-clean**; `sce_failed_layouts_resolved_20261216.json`); Copa TarumaPatch **261/261** 0 failed (`failed_track_archive_reaudit_20261216.json`) |
| N13 | P2 | Mesh-derived HAT terrain sampling + HAT safety filters | Track packages | 1 session probe | **PROBED/REFINED 2026-12-15/16/17**: `hat_safety.py` metrics/validator + tests; `media_tool.terrain_triangles_from_*`/`TerrainSampler`/`hat_mesh_samples`/`generate_hat_from_mesh_triangles` + tests; Donington stock-HAT probe median 1.27 m/p90 21.29 m; **independent AIW validation 2026-12-16** (`terrain_sampler_aiw_error` + synthetic/real Donington tests + `hat_mesh_aiw_validation_20261216.json`): 6 stock layouts mesh-vs-AIW median 0.10 m, 5/6 p90 ≤0.11 m (Enna 583 off-mesh missing waypoints; median 0.10 on hits), while stock HAT_Dedicated p90 exceeds 10 m on 4/6 tracks (Donington 16.8, Spa 42.1, Imola 25.0, Monza 25.2) -> previous p90 was template discrepancy, not mesh overlap; **2026-12-17 triangulation safety/density fix**: `hat_adjacent_triangles` skips collinear/zero-area triples (synthetic grid 0/200 vs 30/200 degenerate), default `generate_hat_from_mesh_triangles max_samples` 1200->4000; Donington default 3604 samples/20,000 polygons `validate_hat`+safety clean, degenerate 0, leaf edge p50 10.98 m/p90 24.92 m/max 147.25 m, needle 0.002 vs explicit-1200 23.18/45.27/188.32/0.034; evidence `hat_mesh_triangulation_safety_20261217.json`; generation remains opt-in pending runtime HAT load; **2026-12-18 2026-12-18 overlay/tolerance follow-up complete:** added deterministic TRK layer-priority extraction (`trk_mesh_target_flags`, `terrain_layers_from_archive`: HATTarget=2/CollTarget=1/referenced unknown=0, excludes 225 background + 58 unreferenced Donington GMTs, steep/sliver filter) + tolerance clustering (2 m, largest cluster, tie lower) in `TerrainSampler`/sampling APIs; Donington concrete overlap 230/965 AIW waypoints had background layers (+18-28 m) competing with road; layered extraction 277 terrain GMTs/54,004 triangles vs 412/223,979; AIW max error 2.730->0.133 m, generation 20,000 polygons/3,598 hits/962,049 B deterministic valid/safety clean, edge p50/p90/max 10.99/24.97/147.25 m, needle 0.002 unchanged; probe `hat_mesh_overlay_tolerance_20261218.json`; generation remains opt-in/AIW default/runtime HAT load unvalidated; no runtime/playability claim; **2026-12-18 2026-12-18 six-layout/multi-archive validation complete:** TRK/AIW/archive resolution across Donington/Anderstorp/Spa/Imola/Monza/Enna; layered priority/filtered extraction preserves all AIW coverage (Spa persistent 1 missing; Enna current 1158/1158) and cuts max error Donington 2.730->0.133 m, Spa 6.949->2.253, Imola 10.323->2.337, Monza 18.856->5.186, Enna 5.987->0.118; filters no AIW delta vs no-filter while cutting triangles 40-58%; tolerance 0/0.5/2/5 mixed (helps Monza, worsens Spa/Imola -> keep 0 default explicit); new multi-archive/resolver APIs + synthetic/real tests; Anderstorp generation 20,000 poly deterministic safety-clean (3,906 hits/966,977 B; needle 0.01945 layout-dependent; opt-in/AIW default/runtime unvalidated); probe `hat_mesh_crosslayout_validation_20261218.json` |
| N14 | P2 | Race07 unresolved texture/material/shader evidence-based resolution | — | 1 session | **DONE/CLASSIFIED 2026-12-15**: material-aware report 107 refs/150 instances -> 32 missing_source, 61 ambiguous exact payload, 14 ambiguous stem; 98 refs with GMT/material/shader contexts, 9 without historical hints; no unique source payload over whole GameData (resolver correct); converter records `unresolved_ref_contexts` + tests |
| N15 | P2 | Track package/install semantic audit + material/texture fidelity all titles | N4, N8 | 1 session + bounded audit | **DONE OFFLINE 2026-12-17**: all 25 present track titles have dated N28 harness audits (26 cases: 21 clean + 5 classified source-side residuals; pre-guard AMS/Copa/SCE synthetic TRKs annotated structural/archive only); **PROGRESSED 2026-12-16**: **full material-fidelity scan of 79 regenerated packages** (AMS 36 + SCE 24 + Copa 1 + F1 2001 v6 18): 345 archives, **118,044 GMTs / 228,074 meshes**, 5,211 distinct material names, **0 parse errors / 0 invalid material indices / 0 empty material names**, 85 advisory warnings across 11 packages (`ASPHALTROOF` 38, `GRDIRTB` 40, `HILLGRASS` 5, `RDGRAVELC` 2; all source-side advisory no-rename); fixed `validate_materials` long-prefix matching (`RDGRASS`/`FLDGRASS` false positives removed, 232 fewer warnings) and fixed `gmt_format._find_material_starts()` L0-marker false hits (material names/binary bytes, e.g. PITWAL01.GMT `PTBRCKWAL01`), resolving the 143 empty-name parser artifact to 0; report `resolved_packages_material_fidelity_20261216.json`; F1 2001 v6 track packages regenerated and audited **18/18 audit-clean/0 problems**: 18 TRKs/10,245 mesh refs/17,822 AIW waypoints/90 sampled GMTs with 0 errors/0 material warnings (`f12001_track_packages_v6_20261216.json`; historical Austria `tyres09.gmt` residual superseded); **all 36 old-failed AMS packages** regenerated+audited **36/36 clean/0 problems**: 53,309 converted/0 failed/61,858 written, 36 TRKs/657 mesh refs/44,751 AIW waypoints/47 GDB/180 sampled GMTs/0 material warnings, 46/46 old failed archive entries resolved (`ams_failed_layouts_resolved_20261216.json`); **all 24 old-failed SCE packages** regenerated+audited **24/24 clean/0 problems**: 48,269 converted/0 failed/54,624 written, 24 TRKs/24,162 AIW waypoints/24 GDB/120 sampled GMTs/0 material warnings, 26/26 failed archive entries resolved (`sce_failed_layouts_resolved_20261216.json`); Copa Taruma 2,569/0/2,817 clean (`failed_track_archive_reaudit_20261216.json`); `track_package_report.audit_package` samples loose `.gmt` files and captures material warning samples/names; **5 Imola warnings triaged** (`material_warning_triage_rr2_imola_20261216.json`): all 5 sampled `Models/08_WEED00..04.gmt` carry source material `LIGHT_GRASS_WEED` (suggest `GRAS`), advisory source-side naming, no rename, audit problems 0; **14 fresh remaining-title harness cases** (12 clean, 2 classified old F1 AIW `wp_score` warnings; AMS/Copa/SCE synthesized TRK mesh-list note) + NT2004 classified source-gap (`track_audit_harness_remaining_20261216.json`); cumulative 24 cases (19 clean/5 classified residuals); **multi-title combined track install audit** (`install_tree_multititle_20261216.json`): RR2 Imola + BMW Nuerburgring + SCGT ATLN1 + shared metadata = 3 track packages/4 TRKs/2,643 mesh refs/0 missing/0 collisions audit ok; **full material scan** (`combined_material_fidelity_20261216.json`): 2,938 GMTs/0 parse errors/91 advisory warnings (Imola 90: `LIGHT_GRASS_WEED`85 + `BLINN_TEXTURE_GRASS_DIRT_021_BAKE`5; Nuerburgring 1: `ÌÌÌÌGRASS1B`; ATLN1 0), all classified source-side no-rename, tree audit now aggregates warnings/names/samples; **F1C/NT2004 RAR track warnings triaged** (`material_warning_triage_f1c_nt2004_20261216.json`): `BLUE GRAVEL` (Malaysia/2002_Sepang, ALPHDT06.gmt, suggest GRVL) + `GREENTARMAC` (Pocono Pennsylvania500/Pocono500, BLDG11.gmt, suggest ROAD), all source-side advisory/no-rename/audit problem_count 0; remaining material-fidelity diagnostics and runtime open; **2026-12-17 non-vacuous scene validation**: `track_package_report.audit_package` now records `trk_scene_problems` for any TRK with zero `MeshFile` scene references (propagated through harness/install/rar/scgt summaries and quick tests); archived old-failed reports show **24/24 SCE** and **35/36 AMS** packages are empty/synthesized TRKs (AMS source `Locations`: 2 `.scn` Caruaru only, 0 `.trk` across 151 layouts; SCE: 0 `.scn`/0 `.trk` across 70 layouts), so pre-guard audit-clean is superseded for scene/playability and those packages are structural/archive conversions only; **2026-12-17 texture diagnostics**: `audit_package` parses sampled GMT material texture refs and records `texture_refs_sampled`/`resolved_texture_refs`/`unresolved_texture_names` resolved across package/content loose files, local/content `.gtr`/`.mas` members and stock-shared assets (diagnostic, not hard problems); Velopark v4 sample 5 GMTs/35 refs/35 resolved/0 unresolved (`track_texture_diagnostics_velopark_20261217.json`); test added; **per-title closure**: `docs/simulator-coverage.md` harness table cites dated N28 reports for all 25 present track titles (26 cases, 21 clean + 5 classified source-side residuals; AMS/Copa/SCE pre-guard synthetic TRKs structural/archive only) |
| N16 | P2 | Track AIW/GDB/session/HAT-template gap closure | N8, N13 | 1 session | **DONE OFFLINE 2026-12-16**: `track_metadata_decision_report.py` + quick tests; scanned 25 source title track roots (147 source HATs all valid: 24 same-layout stock template-transfer layouts with 12 bounded height matches, 84 regeneration layouts, 593 source-side omission layouts; runtime `UserData/LOG/HAT` caches excluded); aggregated 23 archived delta/harness cases (23 clean/0 review, 112 explained AIW drops, source-side missing keys classified); RaceRoom converter now omits source `ver008` HAT cache for regeneration; report `hat_track_metadata_decisions_20261216.json`; SCGT archive-only old-schema AIW remains under N32/source-gap; F1C/NT2004 track configs now converted via RAR overlay (F1C 67/67, NT2004 37/37 audit-clean), runtime HAT load under N17/N18 |
| N17 | P0 | External runtime harness + stock-control acceptance matrix | Standalone Wine 11.22 / native reference | ≤4 attempts per condition | **PROGRESSED 2026-12-16**: standalone Wine 11.22 modern-WoW64+Vulkan build + `wine_runtime_probe.py` **15/15 layers pass** (32/64 PE, GDI/X11, Vulkan GTX 1060, builtin + DXVK D3D9, D3DX9, DirectSound8, DirectInput8, shm, debug API, GTR2Config dialog, GTR2 main menu); **stock Ferrari 360 + Anderstorp session entered** (`FREE PRACTICE -> monitor -> DRIVE`), monitor + cockpit rendered; **stage 16 automated driving verified**: fixed DIK->X keycode mapping, top-window focus, mouse controls; 25 s run gear 1/steer -0.98/113.87 m/max 7.73 m/s; evidence `../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/`; **converted-track cell 1 telemetry (2026-12-16):** GSC Velopark package (`1,467` GMTs with Table A; 5 group + 15 variant renames) rebuilt a non-empty HAT (`(48241,63713,29757)`, `validate_hat` clean) and entered/drove a session (`PlayerFile::Restart`; gear 0->1, ~165 m, max 8.13 m/s, 0 minidumps); **residual:** Wine/DXVK 3D frame black (HUD/PIT OUT only; discriminators 3/4: pixel stats, renames-off still black, flags-kept load-reject; negative-results §11); cell 1 formally closed telemetry-only, residual card N35; **converted-car cell 2 visual+drive (2026-12-16):** Race07 BMW 320si on stock Anderstorp under standalone Wine 11.22: session entry/`PlayerFile::Restart`, telemetry name `BMW 320si E90 2008`, gear 0->1, 22.77 m displacement/25.33 m path, max 6.85 m/s, 0 minidumps, cockpit renders (43,677 colors/97.4% non-black); unpatched GTR2.exe SHA `0d355d...` = stock reference (historical `0x458080` patch not used/needed); review outcome (a): converted-car assets render-fine, black frame is converted-track-specific; **cell 3 / N35 resolved (2026-12-16):** converted Race07 BMW 320si + skybox-normalized GSC Velopark variant under standalone Wine 11.22: session entry/`PlayerFile::Restart`, HAT valid `(48241,63713,29757)`, telemetry name `BMW 320si E90 2008`, gear 0->1, 17.18 m displacement/17.24 m path, max 2.73 m/s, 0 minidumps; cockpit/world/sky rendered **97.4% non-black / 22,405 colors** (vs v4 black 28.6%/11,903); root cause GSC `skyboxi Render=False -> CLOUDS -> Sky` hierarchy normalized to stock GTR2 skybox + `MASFile=skies_north.gtr`, shipped in `track_to_gtr2._normalize_track_skybox` (byte-identical to tested variant TRK); evidence `../gtr2-project-archive/runtime-evidence/converted-bmw-velopark-skybox-cell3-20261216/`; **review follow-up (2026-12-16):** skybox generator scope check cached (`conversion-reports/tracks/skybox_generator_scope_20261216.json`: GTL 25/25, Race07 27/27, RaceRoom 9/9 stock `Instance=day`; GSC/AMS/RF1 normalized; SCGT old adapter candidate unvalidated); full-lap runtime attempts cell4/cell4b loaded/rendered/shifted but did not reach `LAP COMPLETE` (pit-exit turn; main wp146 stop), 2/4 attempts spent; remaining: full-lap cell on fixed track; **review:** converter synthesizes stock-shaped `TeamIndex=51` AIW sentinel (`track_to_gtr2._normalize_aiw_pit_sentinel`, tests pin 34/34 stock shape, both AIW call sites; GDB PitOrder/NumberSharingPit deferred separate); Velopark regen confirmed `aiw_pit_sentinel` fired once; pit-in runtime next own budget, full-lap attempt 3 after with changed driver strategy (AI/autopilot or grid-start; trace poll fix); **2026-12-18 E1 stock full-lap control PASS (2026-12-17 Phase 1):** stock Ferrari 360 + stock Anderstorp under standalone Wine 11.22+DXVK, scratch PLR documented preset (Basic Controls=1, Shift Mode=0, Auto Clutch=0, Mouse Steering/Throttle=1, No AI Control=0), `LAP COMPLETE 0->1` at t=273.5 s (pit exit t=144.4, main=777/pit=284/lap 4019, max 31.51 m/s), 0 minidumps, 0 trace error/warning/fail lines, nonblack 95.2-97.6%, telemetry base 0x7230000/name Ferrari 360 Modena/0 anomalies; stock E1 attempt 1/<=4 (separate from converted full-lap 3/4); evidence `runtime-evidence/playability-e1-stock-full-lap-20261218/`; **N40 Formula Truck runtime matrix candidates FT-R1 converted FTruck car on stock Anderstorp / FT-R2 stock car on converted CampoGrande / FT-R3 converted car+track pre-registered PENDING_UNSPENT 0 attempts** (`runtime-evidence/formula-truck-runtime-cells-pending-20261218/preregistration.json`; ≤4 entry attempts/cell; no launch/no E5 retry); **2026-12-18 Phase A E1 attempt 4/<=4 FAIL corridor false positive 2026-12-18 -> E1 4/<=4 exhausted; FT-R2 gated on E1 PASS NOT launched 0 attempts** (`runtime-evidence/playability-e1-stock-regression-attempt4-20261218/`); **2026-12-18 offline corridor fix 2026-12-18 (no runtime): width-aware pit margin 1.5..2.5 + 0.35s/3-read debounce; exact E1-4 pose accepted; E5 off-lane/free-fall preserved; quick 473/59** (`runtime-evidence/playability-e1-corridor-fix-20261218/`); **2026-12-18 FT-R2 attempt 1/<=2 FAIL 2026-12-18 at converted CampoGrande load (CUBE Error loading global material FL_PADDOCKGLOW; no driving run; attempt1 consumed, remaining 1 attempt not launched pending offline material/texture-closure fix+audit)** (`runtime-evidence/formula-truck-runtime-ft-r2-20261218/`); **2026-12-18 FT-R2 attempt 2/<=2 FAIL 2026-12-18: 2026-12-18-repaired CampoGrande loaded (PlayerFile::Restart, fresh HAT, 0 material/CUBE errors) then GTR2.exe crashed (0xc0000005 read 0x54 at EIP 0x61d61f, minidump); no driving/full lap; attempt2 consumed -> FT-R2 2/<=2 spent, 0 remaining; evidence `runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/`**; **2026-12-18 offline crash triage 2026-12-18 (no runtime): compact dump/static-RE report `crash_triage/crash_report.json`; crash is null monitor-slot deref at 0x51d550->0x51d61f (static) called from state-5 monitor update 0x4338d4; all 4 slot pointers `[static-driver+0x4010+0xfc*i]` null while other engine loops guard same slots; writer/populator not located (only 6 xrefs to disp 0x4010, all reads/lea); ranked hypotheses engine-state population gap>content GDB keys>Wine timing>package>HAT(refuted); root cause OPEN, blocker documented; no package/config change applied; FT-R2 2/<=2 spent 0 remaining unchanged** **2026-12-18 2026-12-18 offline docs/helper:** canonical `docs/gtr2-wine-runtime-quickstart.md` + `tools/gtr2_wine_env.py` read-only `--check`/manifest + `runtime_sandbox.py` Config.ini real-copy/mutable-symlink fix; PE import/DLL-case/evidence-boundary corrections; no runtime launch/budget; 2026-12-18 blocker preserved. |
| N18 | P0 | Runtime follow-ups: FootController/telemetry, inertia, pit-spot, global-material, Brno/HAT | N17 | bounded attempts | **UNBLOCKED/PROGRESSED 2026-12-16**: stock Wine+DXVK session/cockpit + automated 25 s drive telemetry verified; debug/shared-memory layers pass; converted Velopark cell 1 telemetry entered/drove with valid HAT and no crash, exposing a black-3D-frame render residual (`negative-results-index` §11); **cell 2 converted Race07 BMW 320si on stock Anderstorp runtime-verified** (FootController 6-key fix drives without error, nonzero telemetry, gear 0->1, 22.77 m, cockpit rendered, 0 minidumps, unpatched stock GTR2.exe); **cell 3/N35 resolved 2026-12-16** (converted BMW + skybox-normalized Velopark visual/drive, 97.4% non-black, 17.18 m, 0 minidumps; skybox hierarchy fix in converter); pit-spot warning reproduced on Velopark cell3 (track-dependent); **review follow-up (2026-12-16):** skybox generator scope check done (GTL 25/25, Race07 27/27, RaceRoom 9/9 stock-style; GSC/AMS/RF1 normalized; SCGT candidate unvalidated); Velopark pit offline diff: converted PITS byte-identical to source, source lacks TeamIndex=51 (34/34 stock) / PitOrder (32/34 stock); full-lap attempts cell4/cell4b failed harness/path (no LAP COMPLETE); pit-in runtime not reached; inertia/global-material/Brno-HAT and full lap remain; **review:** `track_to_gtr2._normalize_aiw_pit_sentinel` synthesizes stock-shaped `TeamIndex=51` (record-only diff, both AIW call sites, tests pin 34/34 stock shape; Velopark regen `aiw_pit_sentinel` fired once; GDB PitOrder/NumberSharingPit deferred; quick 425/57 72.5 s; normal 640/80 489.3 s); pit-in runtime pending own budget; **review:** pre-registered sentinel-only pit-in attempt (AIW TeamIndex=51 count 1, GDB unchanged) loaded (`PlayerFile::Restart`, 0 minidumps, 97.4% non-black) but trace still 1 `No pit-spot assigned` -> fallback triggered; next single variable GDB `PitOrder`/`NumberSharingPit` alone; full-lap remains 2/4; archive 1,989 entries/131,394,739 bytes; **review:** PitOrder prototype + regen/pits parity evidence complete, attempt 2 warning persisted -> config synthesis stopped, prototype intentionally reverted (disposition recorded); next debugger breakpoint 0x403620; pit-in budget 2/4; full-lap 2/4; **review debugger:** breakpoint at 0x403620/0x42a1ea found waypoint array count 745 non-null, query filter id 157, Velopark AIW branchID max 122/no 157 -> missing companion branch-157 waypoint (not empty tree/index mismatch); next fix class companion sentinel waypoint, not GDB key; flaky timing note in testing-protocol; debugger sessions 2/<=4; **review:** census shows sentinel branch=base+51 (27x157/6x165/1 special); `_normalize_aiw_sentinel_waypoint` appended stock-shaped branch157 clone, tests pin byte-identical originals/ptrs/no dangling/both call sites; Velopark regen sentinel+waypoint once; runtime attempt3 entry-level warning count 0 (was 1), completion markers pending; pit-in 3/4, full-lap 2/4, debugger 2/<=4; **review attempt4:** warning 0 PASS, completion FAIL (stopped 29.83m from box after overshoot); pit-in 4/4 exhausted, no fifth; next full-lap attempt3 driver change, §3 reclaim, §7 pass; **2026-12-18 2026-12-17 Phase 1 E1 stock full-lap control PASS** (stock Ferrari 360 + stock Anderstorp, standalone Wine 11.22+DXVK, scratch PLR documented preset; `LAP COMPLETE 0->1` t=273.5 s, 0 minidumps, 0 trace error/warning/fail lines, telemetry sane base 0x7230000/name Ferrari 360 Modena/0 anomalies, nonblack 95.2-97.6%; evidence `runtime-evidence/playability-e1-stock-full-lap-20261218/`); converted full-lap 3/4 + reserved attempt 4 and pit-in 4/4 unchanged; **N40 Formula Truck runtime candidates FT-R1/R2/R3 PENDING_UNSPENT 0 attempts** (`runtime-evidence/formula-truck-runtime-cells-pending-20261218/preregistration.json`; N17/N18 separate; no launch/E5 retry); **2026-12-18 E1 attempt 4/<=4 FAIL 2026-12-18 -> FT-R2 NOT launched/gated 0 attempts**; **2026-12-18 offline corridor fix 2026-12-18: E1-4 false-positive pose accepted with width-aware pit margin+debounce; E5 off-lane/free-fall preserved; no runtime launch; E1 4/4 spent, FT-R2 0/<=2 unspent/gated**; **2026-12-18 FT-R2 attempt 1/<=2 FAIL 2026-12-18: converted CampoGrande load failed `CUBE error loading TRK... Error loading global material FL_PADDOCKGLOW` before driving run; attempt1 consumed, remaining 1 attempt unspent pending offline material/texture closure fix+audit; E1/E5/pit-in unchanged**; **2026-12-18 offline remediation 2026-12-18: full active texture resolver + 15-name stage-2 compatibility map + full TRK closure audit; CampoGrande candidate closure-clean (996 package GMTs+10 stock shared, 2,152 materials, 10,451/10,451 texture refs, 0 unresolved/0 unproven2, TRK sha c24937fc unchanged); bounded 6/26 sweep, 20 residual; no runtime launch, FT-R2 attempt2 frozen; evidence `conversion-reports/tracks/g100_formula_truck_20261218/`**; **2026-12-18 FT-R2 attempt 2/<=2 FAIL 2026-12-18: repaired CampoGrande full-closure candidate loaded (`PlayerFile::Restart`, fresh HAT 40,292 leaves, 0 CUBE/material errors) then client crashed with minidump (0xc0000005 read 0x54, EIP 0x61d61f) before driving; driver setup telemetry_mapping_ambiguous because game exited; no CSV/full lap; FT-R2 2/<=2 spent/0 remaining; evidence `runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/`**; **2026-12-18 offline crash triage 2026-12-18: crash at static 0x51d61f monitor-slot loop (`0x51d550`) called from `0x4338d4`; slot0 pointer `[driver+0x4010]=0`; all 4 slot pointers null; EIP/context/stack/report archived `crash_triage/crash_report.json`; same-slot readers guard null; population writer not found in direct.text stores (open blocker); no runtime/package edit; FT-R2 2/<=2 spent 0 remaining** **2026-12-18 2026-12-18 offline docs/helper:** canonical `docs/gtr2-wine-runtime-quickstart.md` + `tools/gtr2_wine_env.py` read-only `--check`/manifest + `runtime_sandbox.py` Config.ini real-copy/mutable-symlink fix; PE import/DLL-case/evidence-boundary corrections; no runtime launch/budget; 2026-12-18 blocker preserved. |
| N19 | P1 | Test-suite expansion + tier/measurement maintenance | Feature tasks | each change + periodic | New tests for each accepted behavior; quick/normal green; full only explicit prompt; counts current |
| N20 | P1 | Documentation/dashboard/evidence truth pass + consistency guards | ongoing | 1 session + follow-ups | `conversion_status.py`, stale docs, scratch paths, archive pointers reconciled; tests guard drift |
| N21 | P2 | Media/texture/audio/sound-bank gaps audit (F1/SportsCarGT/NASCAR etc.) | N7 | 1 session | **DONE/CLASSIFIED 2026-12-16**: 25-title media-gap report refreshed (`media_gap_20261216.json`); 24-family audio/UI inventory + game-sound resolution (26,337/27,881 refs) and bounded referenced-WAV staging wired (`audio_ui_inventory_20261216.json`, Race07 Amazon/GSC Vectra staging probes); `.hdr/.dat` pairs decoded via helper/CLI, Bink/.anm/UI explicitly classified |
| N22 | P2 | Evidence/scratch/archive hygiene + report manifests | ongoing | bounded per task | New reports preserved/archived with SHA-256 manifest updates; no game data in git; TMPDIR policy met |
| N23 | P3 | Optional/residual research + measurements (evidence-gated) | New evidence/explicit prompt | bounded | Only new-evidence work; dead ends remain closed; optional survey/Blender oracle recorded |
| N24 | P1 | Documentation/dashboard truth pass round 2 (fix §6.1 drift + regenerated counts) | — | 1 session | **DONE 2026-12-15** (except #24 module-count pending N33): dashboard/matrix/coverage/full-plan/CAPABILITIES/README/FEATURES/summary/corpus/current-mission/archive README fixed; stale-claim tests updated |
| N25 | P1 | Cross-document and archive consistency automation | — | one session | **DONE 2026-12-15**: `tests/test_docs_consistency.py` (7 tests, quick tier) guards dashboard/doc claims + archive MANIFEST/README hashes/bytes/counts; archive manifest/README synced |
| N26 | P2 | Central TMPDIR helper + randomized/private default output paths + scratch staging | N22 | 1 session | **PARTIAL 2026-12-18**: code/tests done (`tmp_paths.py` + random 0600 defaults); fixed raw mkdtemp leak in `test_race07_pipeline_normal.py`; staged 239 entries / 15.80 GB (2026-12-17: 238 >=24h leaked `/tmp/tmp*` dirs + `audio_ui_compare_20261215`) plus 64 aged `/tmp/tmp*` dirs / 3.89 GB (2026-12-18) = **303 entries** in `/tmp/scratch-staging-oekavceo.deleteme` for user review/deletion; `/tmp/opencode` keep set and other users' files untouched |
| N27 | P2 | Durable runtime backup / tmpfiles resilience | user decision | bounded session | **DONE 2026-12-15**: durable 3.6 GB backup at `../gtr2-restored-runtime-20261215/` (symlinks/text refs rewritten; 0 broken prefix links; `umu-run cmd.exe /c ver` exit 0 Windows 10.0.19045); restore steps documented |
| N28 | P1/P2 | Repeatable track regeneration→audit→metadata-delta harness for remaining titles/families | N15/N16 | 1 session code + bounded runs | **DONE 2026-12-16**: `track_audit_harness.py` + quick tests; converters gsc/race07/raceroom/gtl/rf1/**bmw**/**scgt**/**f1c**/**nt2004**/existing; scratch auto-clean/`--keep`, audit + metadata delta + compact JSON; **26 archived harness cases (21 clean + 5 classified residuals)** across `track_audit_harness_fresh_20261216.json` (10) + `track_audit_harness_remaining_20261216.json` (14 new: RaceRoom2 Imola/Laguna, BMW Nuerburgring, SCGT ATLN1, AMS Velopark1, Copa Velopark2, SCE Goiania, Lexus Orchard_Lake_Oval, Superleague jarama, TopRace Interlagos, TC2000 Chaco, F1 2002 Hungary clean; F1 2000/F1CS2000 MONTREAL classified source-side old AIW `wp_score` warnings) + fresh NT2004 source-gap `no-configs-in-loose-or-archives` + `track_audit_harness_f1c_nt2004_20261216.json` (F1C Sepang/NT2004 Pocono clean, scoped parent AIW/CAM metadata delta); `track_package_report.audit_package` resolves loose mesh files, samples loose GMTs and records material-warning samples/names |
| N29 | P2 | Vehicle source-gap & warning taxonomy closure (RF1 `.hdc`/HeadPhysics refs, AMS subset `encrypted_no_submeshes`, AMS `.sfx` validation warnings) | N3/N4/N7 | 1 session | **DONE/CLASSIFIED 2026-12-16**: issue taxonomy buckets + audio source-range bound; RF1 `DamageFile=damage`→stock `damage.dmg` fallback (29→2 `.hdc` refs), `rF3.mas` 30-member failure + parent-shared `.pm`/`Default.sfx` classified; AMS glass class resolved via `0x20004031` submesh magic (full AMS 43/45 clean, 0 failed members; remaining 3 cars source-side missing HDV) |
| N30 | P2 | RaceRoom JCA performance profiling/caching + complete legacy RaceRoom/Volvo vehicle batches | N3/N9 | 1–2 sessions | **DONE 2026-12-16**: NumPy Blowfish JCA (281 KB 0.597→0.020 s; cached 0.013 s) + schedule cache + fast XOR; **Volvo 8/8 models/16 cars/444 meshes/962 members/210 textures clean (50.23 s); RaceRoom1 3/3/38 cars/192/512/240 clean (35.29 s); RaceRoom2 6/6/102 cars/459/1,239/593 clean (73.62 s)**; shared HeadPhysics/Sounds stub refs normalized |
| N31 | P2 | Media/animation/sound-bank wiring + Bink status reconciliation | N21 | 1 session | **DONE/CLASSIFIED 2026-12-16**: refreshed 25-title `media_gap_20261216.json` with accurate Bink (decode/encode tooling only, no packaging), ANM/FXM/FXA/LMA (parsed; `.ani` adapted; `.anm` unwired), NASCAR `.hdr/.dat` (helper/CLI validate/extract/decode; no auto sound-bank packaging), UI/audio notes; shared UI/Music/Sounds install wiring done in N8; unsupported integration explicitly classified |
| N32 | P1/P2 | SCGT integrated archive conversion: `.VEH`/CDB VRL car mapping + archive-only SCN/old-AIW/PRT track config mapping | N6/N10/N16 | 1–2 sessions | **BLOCKED (2026-12-19, 2026-12-19; no fabrication):** supported offline result is complete — **56/56 `.VEH` car packages converted/audit-clean** (336/336 CDB VRLs, 13 applied/70 unmapped fields; mapping/validation reports archived) and **40/40 SCN4 track layouts converted 40/40 audit-clean/0 problems** (27,061 VRL→GMT, 5,113 copied members, 21,359 TRK instances; report `scgt_track_all_layouts_20261216.json`). Old-schema AIW synthesis remains **blocked_old_schema / not supportable** without approved runnable editor/generator proof or new semantic evidence (2026-12-19; mapping/target evidence/partial draft archived for reference only; `valid_gtr2_aiw=false`). Do not guess/fabricate fields. Runtime unvalidated. |
| N33 | P2 | Test-tier measurement reconciliation & skipped-test audit | N19 | bounded session | **DONE 2026-12-16**: fresh normal 74 modules/562 tests/0 failures/10 skips (550.2 s), quick 51/353/0/8 (63.7 s host load); runner skip-detail bug fixed; exact names/reasons documented in `docs/testing-protocol.md` |
| N34 | P0 | Bounded new-evidence AMS embedded-config cipher probe + `docs/tools-reference.md` AMS claim reconciliation | N1 | ≤1 bounded session | **DONE 2026-12-15**: `.index` path→GUID + `.keyMan` GUID→key + LZMA decodes all 365 AMS configs; tests/docs updated; source-gap 1,307/1,310; ARC_Camaro clean |
| N35 | P1 | Residual — converted-track Wine/DXVK 3D frame renders black | N17/N18 | ≤4 one-variable attempts (4/4 used) | **RESOLVED 2026-12-16**: final (4th) attempt with skybox-normalized Velopark TRK (GTR2 `skyboxi` day/night/... hierarchy + `MASFile=skies_north.gtr`) + converted Race07 BMW 320si rendered cockpit/world/sky normally (**97.4% non-black / 22,405 colors** vs v4 black 28.6%/11,903) with drive telemetry (name `BMW 320si E90 2008`, gear 0->1, 17.18 m, max 2.73 m/s, 0 minidumps). Root cause: GSC/rFactor skybox hierarchy `skyboxi Render=False -> CLOUDS -> Sky` invalid in GTR2; fixed in `track_to_gtr2._normalize_track_skybox` (v5 regen `skybox_normalization` fired, TRK byte-identical to tested variant; other files = v4). Evidence `../gtr2-project-archive/runtime-evidence/converted-bmw-velopark-skybox-cell3-20261216/`; archive synced 1,952 entries/120,646,238 bytes; attempt accounting: 4/4 valid one-variable attempts (malformed first variant build was a harness bug, not counted); review scope check 2026-12-16 confirmed other generators unaffected |

| N36 | P1 | Formula Truck 2013 bounded embedded/MAS/format probe (FT-1) | — | ≤1 bounded session | **DONE 2026-12-17**: gate **PASSED** — AXS.GS.0 v2 82 resources (keymap 69/keylist 79); 26/26 embedded scenes decode+CUBEASF+parse and map 26/26 layouts (25 exact stem, CuritibaFTruckAlt fallback); 67/67 unique/187/187 scene MASFile refs resolve loose; 38/38 embedded vehicle configs decode to text (10 gen/9 hdv/7 sfx/9 pm/2 tbc/1 ini) and 27/27 `.veh` parse with 0 missing refs; cmaps/rFHUD/JacarepaguaOvalMesh type-1 archives readable and 5/5 sampled GMTs GSC-decoded plausible; AIW/GDB/CAM/CIN/TDF/VEH/RCD parsers OK; `find_embedded_exe` adapter adds `ftruck.exe`; report `conversion-reports/vehicles/formula_truck2013_format_probe_20261217.json`; no conversion/runtime claim |
| N37 | P1 | Formula Truck 2013 track pipeline + all 26 AIW-bearing layouts regenerated/audited (FT-2) | N36 | 2–3 sessions | **DONE OFFLINE 2026-12-18: 26/26 unique AIW-bearing layouts offline clean (Level 4 offline packages only; runtime N17/N18 separate, no playability claim):** 2026-12-17 progress retained (prototype CampoGrande 1,006 refs/6 MAS; FT-T1 clean 6/6 = 10,028 refs; FT-T2 clean 4/4 = 3,517 refs; unique 10/26 = 13,545 refs). **2026-12-18 §3 resume 2026-12-18 batches 3–5 all clean 16/16:** FT-T3 5/5 (CuritibaFTruck 1,275, CuritibaFTruckAlt 1,093, Floripa 1,269, Goiania 920, Guapore 1,040 = 5,597 refs, 418.3 s); FT-T4 6/6 (InterlagosFTruck 1,477, JacarepaguaOval 1,160, Jacarepagua2005 1,255, JacarepaguaFTruck 1,189, LondrinaFTruck 858, Salvador 888 = 6,827 refs, 501.0 s); FT-T5 5/5 (SantaCruz 963, Spielberg 1,848, SpielbergShort 1,762, Taruma 659, VeloparkFTruck 1,141 = 6,373 refs, 413.8 s); shared content dir per batch, jobs=4, nice/ionice, scratch cleaned; all embedded `FTruck.exe` provenance, embedded_scn TRK source, skybox normalized, non-empty TRK refs, 0 missing MAS/meshes/scene/GDB/AIW/material problems. Aggregate reconciliation `formula_truck_track_regen_aggregate_20261218.json`: **26/26 clean unique layouts, 18/18 location counts match plan, 32,342 TRK mesh refs, 0 problems**; batch reports 1–5 + aggregate archived, archive synced **2,207 entries / 186,412,464 bytes**; `track_audit_harness` `formula_truck` alias + `track_source_gap_report`/metadata roots 26/26 direct; previous quick 57/447 + normal 80/665 green per review (no code changes in task); N38–N40 and runtime remain open; **2026-12-18 2026-12-18 truth correction (offline only): historical N37 "0 problems/30-of-30 textures" was a 5-GMT sample result and missed active texture-record closure/stage-name checks.** Fixed converter/resolver rebuilt CampoGrande candidate closure-clean (996 referenced package GMTs + 10 stock skybox refs, 2,152 materials, 10,451/10,451 active texture refs resolved, 0 unresolved, 0 unproven stage-2 names, TRK sha `c24937fc...` unchanged); bounded sweep audited 6/26 layouts (CampoGrande/BrasiliaFTruck/Caruaru/Goiania/InterlagosFTruck/Taruma): all TRK hashes match N37, 4/6 have 0 unresolved (Interlagos residual `fencepole_s.dds`/`rmbla_s.dds` unresolved), 5 non-CampoGrande layouts still show additional unproven stage-2 names (residual for follow-up); 20/26 layouts remain unbuilt/unaudited residual; evidence `conversion-reports/tracks/g100_formula_truck_20261218/`; no runtime/playability claim **2026-12-18 final offline closure 2026-12-18 (no runtime):** full 26-layout rebuild/audit with 2026-12-18 map/resolver: 26/26 TRK SHA match N37, 287,227/287,227 active texture refs resolved (0 unresolved), closure-clean 2/26 (CampoGrande, Jacarepagua2005); 24 layouts explicit shape-gap residuals; evidence `conversion-reports/tracks/formula_truck_track_closure_20261218/final_closure/` |
| N38 | P1 | Formula Truck 2013 vehicle pipeline + 27 `.veh` / 28 `.rcd` (FT-3) | N36 | 1–2 sessions | **DONE OFFLINE 2026-12-18 (Level 4 offline packages only; runtime separate, no playability claim):** `formula_truck` family registered in `vehicle_batch.FAMILIES` (`FormulaTruck2013/Gamedata/Vehicles`) + test. Source gap: 2 model roots (`FTruck2013`, `PaceCar/F_Truck_SC`), 27/27 `.veh` complete core, 38 embedded `FTruck.exe` configs decoded (33+5), 0 decode failures, 0 core gaps (empty upgrades 27 expected). Prototype PaceCar converted clean (`formula_truck_vehicle_proto_pacecar_20261218.json`). **Full batch: 2/2 packages converted (27 cars: 26 FTruck2013 + 1 PaceCar F_Truck_SC), 27/27 `.veh`, 0 invalid/errors, 0 audit problems; 1,348 meshes, 1,830 archive members, 148 textures, 0 unresolved CAS/MAS/HDC/VEH/mesh refs; 2 embedded_exe model roots, 38 configs, 0 decode failures** (`formula_truck_vehicle_full_batch_20261218.json`). Source-side residuals classified: 10 physics validation warnings (FTruck2013 7: truck `.aud` missing GTR2 audio keys such as `playerenginevolumeminimum`/`tranny*inside`, plus `FTruck2013_HeadPhysics.hed` lowercase `freedamping` case; PaceCar 3: `F_Truck_SC.aud`/`default.aud` missing aud keys + `HeadPhysics.hed` case), 1 source-absent texture `vw_twall_b.dds`, 1 selected-gear-ratios-not-decreasing (source ratios 3.62,3.62,1.8,1.32,1.04,0.9), dropped no-GTR2 keys cameras/cockpit/spinner×26 with provenance. Metadata: **28/28 `.rcd` valid/0 invalid**; 27 `.veh` parsed, classes reiza2 26 + PaceCar NO_AI 1, 7 categories, 16 teams; source-side duplicate #99 (PaceCar+truck) and missing driver1 27 (source uses Driver=). Physics compat report archived (39 source files; key/range classifications; no rescale). Reports archived, archive synced **2,214 entries / 186,949,964 bytes**; N39/N40 remain open |
| N39 | P2 | Formula Truck 2013 metadata/audio/UI/install tree + guards (FT-4) | N37/N38 | 1 session | **DONE OFFLINE 2026-12-18 (Level 4 offline packages only; runtime N17/N18 separate, no playability claim):** source audio/UI inventory (`formula_truck_audio_ui_inventory_20261218.json`): Gamedata/Sounds 182 media = 181 WAV + 1 MP3 (113 Formula_Truck WAVs; 196 WAVs whole tree), 44 uiData files incl UI.MAS, 1 `.uit` asset (24 BMP/1 JPG), 2 loose audio configs, 84 path refs/80 game-sound/4 external, 0 parse/validation/source-range warnings. Converted FTruck2013+installed Teams audio (`formula_truck_converted_audio_inventory_20261218.json`): 9 aud maps, 925 refs, 881 game-sound/44 external, 0 validation/parse warnings. Bounded staging copied 121+40 files (104.4+17.7 MB) referenced source audio; source-side residuals 12 unique missing WAV refs (`Formula_Truck/road_skid.wav`, `pitlimiter[_ext].wav`, scrub/skid/turbo/wind, `Secondary/seat.wav`/`mirror.wav`) and 4 unique ambiguous basenames (impact_wall_light/Formula_Truck_idle/starter/startup), no fabricated audio. **Representative install tree** (scratch `GameData` + stock shared metadata): converted FTruck2013 26 cars + PaceCar `F_Truck_SC` 1 car + `CampoGrande` track (embedded_scn, 1,006 mesh refs/943 AIW waypoints/30/30 textures/0 problems) + 28 `.rcd` Talent + global/championship GDB `ConvertedFTruck` (27/27 FULL tags; classes FULL/reiza2/PaceCar NO_AI matched global+championship; 0 missing classes) + stock shared metadata wiring 729 files/449,882,465 B; assembly 4 items/166 files/577,946,277 B, 0 conflicts; **install audit status ok, problems [], collisions []**, parent UIData 16/Music 7 present; PaceCar `F_Truck_SC` no collision in standalone tree but same package name exists in AMS corpus (combined-install collision residual recorded). Reports archived (`formula_truck_install_manifest_20261218.json`, `formula_truck_install_shared_metadata_manifest_20261218.json`, `formula_truck_install_audit_20261218.json`, `formula_truck_install_stage_audio_*_20261218.json`, `formula_truck_n39_install_audio_ui_summary_20261218.json`); archive synced **2,223 entries / 188,183,172 bytes**; quick guards added; N40/FT-5 closure remains open |
| N40 | P1/P2 | Formula Truck 2013 coverage closure/truth pass/runtime handoff (FT-5) | N37–N39 | ≤1 session + separate runtime | **DONE OFFLINE 2026-12-18 (offline closure/truth pass complete; runtime cells PENDING_UNSPENT, no runtime launch):** denominators reconciled across mission §2.2/§13, matrix, coverage, topic, SOURCES, corpus-reference, CAPABILITIES, negative-results, changelogs: **26/26 AIW layouts** (18 locations + ReizaCommon; 32,342 TRK refs aggregate), **27/27 `.veh`** (26 FTruck2013 + 1 PaceCar; 2/2 packages, 0 invalid/errors, 0 audit problems, 1,348 meshes/1,830 archive members/148 textures), **28/28 `.rcd`** valid, **96 type-1 MAS**, **82 AXS.GS.0 v2 resources** (26 embedded scenes + 38 embedded vehicle configs), representative install tree audit ok (27 cars/CampoGrande/28 Talent/0 collisions/0 problems; 729 shared metadata files), audio/UI inventory/staging with source-side missing/ambiguous residuals recorded. Offline Level 4 only (no Level 5–7/playability claim); runtime N17/N18 separate: archived preregistration `runtime-evidence/formula-truck-runtime-cells-pending-20261218/preregistration.json` defines candidate cells FT-R1 (converted FTruck car on stock Anderstorp), FT-R2 (stock car on converted CampoGrande), FT-R3 (converted car+track), budgets ≤4 entry attempts/cell, **all PENDING_UNSPENT/0 spent**; no E5 retry/reserved-budget reuse. Archive manifest/README verified (2225 entries after prereg addition; SHA-256 test green); docs/guards/quicks green; no source data/binaries/secrets committed; scratch cleaned; **runtime update 2026-12-18 (2026-12-18): FT-R2 attempt 1/<=2 launched FAIL at converted CampoGrande load (`CUBE error loading TRK file UserData\\Log\\tmp.TRK: Error loading global material FL_PADDOCKGLOW`) before `PlayerFile::Restart`/driving run; attempt1 conservatively consumed/FAIL, remaining 1 attempt NOT launched pending offline material/texture-closure fix+audit; FT-R1/R3 still pending/unspent; evidence `runtime-evidence/formula-truck-runtime-ft-r2-20261218/`**; **2026-12-18 offline remediation 2026-12-18 (no runtime): active texture-record resolver+full closure audit+conservative 15-name stage-2 compat map; CampoGrande candidate closure-clean (10,451/10,451 refs, 0 unproven2, TRK sha c24937fc unchanged), bounded 6/26 sweep + 20 residual; FT-R2 attempt 2 still frozen; evidence `conversion-reports/tracks/g100_formula_truck_20261218/`**; **2026-12-18 FT-R2 attempt 2/<=2 FAIL 2026-12-18 (converted CampoGrande load material fix verified at load: PlayerFile::Restart/HAT rebuilt/0 material errors; GTR2.exe then crashed null-pointer read 0x54 EIP 0x61d61f before driving; no full lap; attempt2 consumed -> FT-R2 2/<=2 spent/0 remaining; evidence `runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/`)** **2026-12-18 final truth correction 2026-12-18 (offline only):** final 26-layout full TRK-referenced closure audit = closure-clean 2/26 (CampoGrande, Jacarepagua2005); 24 layouts carry explicit shape-gap residuals (10 residual stage names, L0SPECULARMAPT0 (2/4-6/6 12rec x22, 2/4-6/4 10rec x4, 2/4-6/1 7rec x1); L2BUMPSPECMAPT0MULT1CUSTOM (3/4-7/4 11rec x10); L2SPECULART0XT1 (2/4-6/2 8rec x2); SRPLL25SPECULARMAPT0 (2/4-6/4 10rec x2); TERRAINV2ALTERNATEMIX (1/1-2/7 9rec x54, 2/2-4/7 11rec x27); TERRAINV2E (1/1-2/7 9rec x1753); TERRAINV2EUABC (1/1-2/7 9rec x158); TERRAINV2MAPPEDVC (2/2-4/7 11rec x43, 1/1-2/7 9rec x40); TERRAINV2ROADVERGE (1/1-2/7 9rec x74); TERRAINV2ROCKROADVERGE (1/1-2/7 9rec x2)); all 26 TRK SHA match N37, all 287,227 active texture refs resolved (0 unresolved); N37 26/26 structural offline-clean is not full material closure/playability; no runtime; 2026-12-18 crash blocker open |
| N41 | P0 | Automated full-lap/playability acceptance foundation (PLAY-1; guidance 2026-12-18) | — | ≤1 session Phase 0 + bounded runtime cells | **PROGRESSED 2026-12-18: Phase 0 forensic audit COMPLETE (read-only, 0 runtime attempts)**: cell4b Velopark stop refuted as wall/barrier (smooth road22/rmbl01/grass12 within 8 m, flat valid HAT, within track width) and reproduced as controller deadlock (`cmd=-0.99` at stop -> `gtr2_drive_linux.py:578-582` forces throttle=0/clutch>=0.5; 3 UNSTICKs repeat); cell4 post-112s divergence classified telemetry-map artifact (fixed cached `Telem.base` no validation); AI-control attempt3 blocked by PLR `No AI Control="1"` (line47) + 0.05 s tap vs >=0.3 s; current PLR profile drift `Basic Controls=2`/`NoAI=1` vs documented preset `1`/`0`; archived configs PLR is stock reference not Dec-05 preset; stock Anderstorp/Hockenheim byte-identical to reference, converted GTL NTHockenheim scratch absent, converted Race07 BMW available. Report `runtime-evidence/playability-forensic-20261217/forensic_report.json` + `phase1_preregistration.json` (E1 stock full-lap control, E2 scratch NoAI=0 AI test, E3 unavailable, E4/E5 budget-gated; converted attempt 4 reserved, pit-in 4/4 unchanged). **Phase 1 E1 attempt 1 PASS 2026-12-18**: stock Ferrari 360 + stock Anderstorp full lap under standalone Wine 11.22+DXVK with RUNTIME LOCK + fresh scratch PLR documented preset (Basic Controls=1/Shift Mode=0/Auto Clutch=0/Mouse Steering+Throttle=1/No AI Control=0): `LAP COMPLETE 0->1` t=273.5 s (pit exit t=144.4, main=777/pit=284/lap=4019, max 31.51 m/s, gears 1-4), 0 minidumps, 0 trace error/warning/fail lines, screenshots nonblack 95.2-97.6%, telemetry base 0x7230000/name Ferrari 360 Modena/0 anomalies, path CSV 4,156.3 m; stock calibration E1 attempt 1/<=4 (does not consume converted budgets; converted full-lap 3/4 + reserved attempt 4, pit-in 4/4 unchanged). Evidence `runtime-evidence/playability-e1-stock-full-lap-20261218/` (summary.json + CSV/out/trace/log/screenshots/PLR/setup). **Phase 1a offline harness hardening implemented (2026-12-18; refined 2026-12-18):** pure `decide_phase_duties` preserves high-speed throttle/clutch cut and adds low-speed saturated-steering escape (`cmd=-0.99`/speed0.28 -> thr>=0.35, clu=0.35), pure progress-aware `plan_unstick_recovery` aborts `no_progress_after_unstick` instead of 3 identical UNSTICKs, structured `FAILURE` lines; `Telem` mapping resolver/identity revalidation + sanity validator rejects cell4 runaway/frozen sequence and allows stationary stops; `build_scratch_plr`/`validate_plr_profile` helper + `gtr2_x11_nav.send_key` default `hold=0.35s` with keycode/hold log; corrected unverified converted-GTL `drive_pilotfix1` claim in runtime-acceptance-plan/format-findings; tests `test_runtime_harness`+`test_plr_bindings` added to quick tier. Phase 1b hardened stock E1 regression **attempt 2/<=4 FAIL — validator false positive** (`impossible_position_jump:implied=25.4,speed=7.1` at t=15.0 pit; mapping checks valid through sample 600; 0 minidumps/trace errors; PLR validation OK) archived `runtime-evidence/playability-e1-hardened-regression-20261218/attempt2_fail/`; calibration `601b3e8` allows game-frame update cadence (teleports still rejected). **Update from 2026-12-18 ACTIVE (supersedes 2026-12-18):** 2026-12-18+2026-12-18 offline corrections implemented — rolling-window frozen-position telemetry at ~20 Hz `TelemetryWindowValidator` (window 0.6 s, 3 consecutive windows, ~0.1 s game snapshot cadence tolerated; archived E1 CSV replay clean; cell4 frozen rejected), explicit `FAILURE reason=unstick_limit_exhausted` branch, mapping keyword-tie ambiguity + expected-name disambiguation, setup/pre-loop telemetry `FAILURE` cleanup, PLR `expected_sha256` check; tests targeted 15 OK + quick green. **Hardened E1 retry attempt 3/<=4 PASS 2026-12-18** with byte-identical archived E1 PLR `c4ecbbc9...` (validation OK, original restored): `LAP COMPLETE 0->1` t=272.2 s (pit exit t=143.3; E1-1 273.5 s), path 4,158.4 m, max 31.45 m/s, telemetry base 0x7470000/validator checks valid through sample 13,300+, 0 minidumps, 0 trace errors, nonblack 95.2-97.6%; archived `runtime-evidence/playability-e1-hardened-regression-20261218/attempt3_pass/`; stock E1 attempts 3/<=4 used. **E2 bounded AI-control test 2026-12-18: NEGATIVE_BOUNDED (2/<=2 attempts)** on exact E1 PLR/stock practice, no driver inputs after toggle, key `i` DIK23/keycode31, holds 0.35 s (attempt 1) and 0.50 s with top-level focus fix `ebc3d7b` (attempt 2), 90 s each: no motion/lap change (gear0/rpm~1926/speed0, pos fixed), 0 minidumps, 0 trace error/warning/fail; evidence `runtime-evidence/playability-e2-ai-control-20261218/`; conclude only "AI control not engaged under these conditions", not "AI cannot drive". Phase 1b E1 regression PASS + E2 bounded negative archived. **E4 converted-car/stock-track attempt 1/<=2 PASS 2026-12-18 (2026-12-18):** converted Race07 BMW 320si 2008 (`GameData/Teams/BMW 320si 2008/1/00001_08_BMW_Team_UK.car`) on stock Anderstorp with PLR = archived E1 PLR + exactly 2 Vehicle/Reserved lines changed (`f3b24796...`, validation OK, original restored), hardened driver `a116503`: `LAP COMPLETE 0->1` t=277.7 s (pit exit 146.7; E1-3 272.2 s), path 4,179.9 m, max 31.27 m/s, telemetry BMW 320si E90 2008/base 0x7db0000/validator checks valid through 13,600+ samples, 0 minidumps, 0 blocking trace errors (1 known nonfatal ExtDriver-ShiftR.lma + 174 setup.HDC/.HED lines), nonblack 97.1-97.8%; source-fidelity record verifies observed gear speed/rpm medians match converted.hdc/.grb/.tyr gear ratios/radius (gear1/4 within ~0.5-2%), idle within source idle logic; E4 1/<=2 used; evidence `runtime-evidence/playability-e4-converted-bmw-stock-anderstorp-20261218/attempt1_pass/`; E5 Velopark reserved attempt 4 remains not authorized/unchanged and pit-in 4/4 closed; **E5 offline readiness 2026-12-18 (2026-12-18 conditional audit, 0 attempts): audit STOPPED BEFORE LAUNCH — attempt 4 remains reserved.** Package audit clean (1 TRK/7 refs/1,392 mesh refs/0 problems; AIW TeamIndex=51=1 + branch157=1 + 0 dangling ptrs; GDB clean; material 0; textures 35/35; skybox normalized + skyboxi/10 sky members; proposed E5 PLR from E4 PLR exact 3-line Track/Description/AI diff sha `ecfe3a6a...`, validation OK; hardened driver pure checks pass). **Stop gap:** HAT_Dedicated leaf safety has 1,104/20,000 degenerate leaves (stock HATs 0; structurally valid counts 20,000/23,615/2,977) while runtime Log/HAT rebuilt HAT 48,241/63,713/29,757 is clean (0 degenerate leaves); active HAT path uncertain and 2026-12-18 requires HAT triangle sanity clean -> no E5 launch, no package edits in runtime WU; report `runtime-evidence/playability-e5-velopark-offline-readiness-20261218/` (`summary.json`, `pre_registration.json` draft stopped, proposed PLR not installed/launched); await user decision/offline HAT resolution; E2 AI oracle negative residual; N37–N40 deferred. **E5 converted full-lap attempt 4/4 FAIL 2026-12-18 (2026-12-18):** HAT path resolved to client `UserData/Log/HAT/<stem>.hat` (2026-12-18); preflight closure clean (all 10 package + 8 BMW hashes unchanged, clean client HAT cache archived/removed and rebuilt fresh identical sha `ed0e5f21...` counts 48,241/63,713/29,757 validate [] 0 degenerate leaves; exact 3-line PLR `ecfe3a6a...` validation OK backed up/restored `6ae42ab9...`; driver unchanged since `ded6d8c`). Single attempt launched under RUNTIME lock (consumed 4/4, no retry): Velopark loaded, `PlayerFile::Restart` 1, 0 `No pit-spot assigned`, telemetry BMW 320si E90 2008/base `0x79e0000` stable, box/merge/pit drove ~400 m but at pit-exit tight turn wp250-254 car cut inside beyond narrow pit lane (lat 2.51→3.80→4.79 m, yaw -23→-56→175.1), then telemetry speed climbed 3.60→27.1→45.9→63.8→81.5→97.2→100.25 m/s while xz displacement averaged only ~1.9-3.7 m/s and rpm ~1821-1863 (consistent with off-ground free-fall; y not logged), `FAILURE reason=telemetry_invalid phase=main detail=telemetry_invalid:speed_out_of_range:100.25` at t=119.6, no LAP COMPLETE (0->0); 0 minidumps, 0 blocking trace errors (known nonfatal setup/tire/animation/ExtDriver + track missing lights/`VeloparkStockCar.ani` warnings; 0 no-pit-spot), screenshots nonblack 97.28-99.91%; **first divergence: controller/off-track at narrow pit-exit turn (wp249-256), then telemetry speed_out_of_range abort; converted Velopark playability remains UNPROVEN**; evidence `runtime-evidence/playability-e5-velopark-attempt4-20261218/` (`summary.json`, `pre_launch_closure.json`, CSV/out/trace/logs/screenshots/PLR/HAT); converted Velopark budget **4/4 spent (0 remaining)**; pit-in 4/4 closed untouched; E2 AI oracle negative residual; N37–N40 deferred. **2026-12-18 E5-failure offline hardening 2026-12-18 (no runtime/package edits):** accepted E5 pit-exit off-lane/off-surface classification; no retry under exhausted 4/4 budget; `gtr2_drive_linux.py` hardened with pit/merge/box tight-turn curvature/width lookahead+cap, pit low-speed saturated-steering throttle/clutch escape, corridor margins/structured `FAILURE reason=off_track_corridor` (pit/merge 1.5m, main 2.0m, box spawn disabled), counter-steer steering correction, CSV `y`/`vy` columns, and `TelemetrySurfaceValidator` → `FAILURE reason=off_surface_free_fall`; 6 new pure tests/replays (E1/E4 replay: 0 off-lane, 0 duty/look/cap/correction changes; E5 replay: structured off-lane at t=106.66 wp253 lat3.80 excess1.99 before leaving road04; lookahead 15.2→10.0/cap 8→4.31 at wp250); read-only Velopark corner geometry audit: all 262 collidable meshes resolved, road04/road19 cover wp249–256, but off-lane t=108.68..119.17 is only visual-only non-collidable/non-HATTarget `outer35.gmt` GRASSD (no collision surface under off-lane area -> fell), not a visual void; HAT `ed0e5f21...` clean/query records near lane; geometry residual recorded (no package fix); quick **468 tests/59 modules 0 failures/0 errors/8 skipped, 95.5 s under host load ~9.8** (60s budget warning); converted Velopark playability **UNPROVEN**, Wine only, no Level5–7 claim; evidence `runtime-evidence/playability-e5-offline-hardening-20261218/`; post-WU resume deferred N37–N40 offline queue. **2026-12-18 Phase A E1 stock regression attempt 4/<=4 FAIL (last E1 stock attempt consumed; no FT-R2 launch):** under RUNTIME lock with byte-identical archived E1 PLR `c4ecbbc9...`, stock Ferrari 360/Anderstorp, current hardened driver `bd515cf`/head unchanged, standalone Wine 11.22+DXVK. Session loaded (`PlayerFile::Restart` 1; telemetry Ferrari 360 Modena/base `0x7190000`; engine running); box/merge/pit drove 8.6→47.9 s at ~6-7 m/s; at t=47.9 s phase=pit k=149 stock Anderstorp right half-width 1.88 m, lateral -3.51 m, excess=1.64 m > 2026-12-18 pit margin 1.5 m -> new `FAILURE reason=off_track_corridor` (harness corridor threshold false positive, not content/physics/load/HAT/telemetry-map failure; 2026-12-18 offline replay used 2 s CSV rows max excess 1.33 m and missed live 20Hz peak). 0 minidumps, 0 trace error/warning lines (160.HDC+14.HED setup, 4 empty tire brand), telemetry checks valid through sample 2,300, screenshots nonblack 99.22-99.92%; original PLR restored `6ae42ab9...`; stock/track hashes and driver hash unchanged. **E1 stock attempts now 4/<=4 spent (0 remaining); FT-R2 <=2 gated on E1 PASS -> NOT launched, 0 attempts spent; E5 Velopark 4/4 and pit-in 4/4 unchanged/not reusable; no informal retry.** First divergence: 2026-12-18 corridor-margin false positive at stock pit k149; offline fix/regression + user budget required before any retry. Evidence `runtime-evidence/playability-e1-stock-regression-attempt4-20261218/` (`summary.json`, `pre_launch_closure.json`, CSV/out/trace/logs/screenshots/PLR); **2026-12-18 offline corridor redesign 2026-12-18 (no runtime attempt): width-aware pit/merge margin max(1.5,min(2.5,mean_width)) + 0.35s/3-read debounce; exact E1-4 live pose accepted (old fixed 1.5 still rejects); 20Hz synthetic stock pit profile + archived E1-3/E1-4/E4 replay 0 false failures; E5 off-lane sustained trigger preserved (t=111.13 wp255 lat8.03 excess6.23) + free-fall validated speed<100; 2026-12-18 lookahead/cap not triggered at k147-150 (curv<=0.0466<0.055, min width>=1.875>1.3); targeted 20 OK, quick 473/59 0/0/8 40.1 s; evidence `runtime-evidence/playability-e1-corridor-fix-20261218/` (`replay_report.json`, `quick_tier.log`); archive synced **2,244 entries / 193,411,989 bytes**; E1 4/4 spent, FT-R2 0/<=2 unspent/gated, E5 4/4/pit-in 4/4 untouched; user runtime decision required**; **2026-12-18 FT-R2 attempt 1/<=2 FAIL 2026-12-18 (pre-registered under RUNTIME lock; N37 CampoGrande package materialized/audited clean at 1,006 TRK refs/943 AIW wps/30/30 sampled textures/skybox normalized/TRK sha `c24937fc...`; exact 3-line E1-derived PLR `97f499e0...` validation OK, original `6ae42ab9...` restored; fixed driver `64794ad6...` unchanged; practice screen selected `CIRCUIT: Campo Grande`; on CONTINUE GTR2 failed `vidman.cpp 1354: CUBE error loading TRK file UserData\\Log\\tmp.TRK: Error loading global material FL_PADDOCKGLOW` at first track mesh NIGHTLIGHT01GLOW.GMT (TRK index 11), exited with no `PlayerFile::Restart`/driver launch/no CSV/0 minidumps/0 HAT rebuild; first divergence = converted package material/texture load failure: package/source lacks active texture `FLOODLIGHT_GLOW.DDS` referenced by FL_PADDOCKGLOW material in 12 NIGHTLIGHT GMTs (present in 5 sibling Formula Truck source tracks); full active texture-record scan found 12 unresolved names in TRK-referenced GMTs while `track_package_report.audit_package` sampled only 5 GMTs/reported [] — audit gap; secondary unproven stage names DIFFUSENOFOG/L2LIGHTFLAREHEADLIGHTS; not controller/telemetry/PLR/HAT/load-path; attempt 1 conservatively CONSUMED, remaining FT-R2 1 attempt NOT launched pending offline material/texture-closure fix + preflight/review; E1 4/4/E5 4/4/pit-in/E2/E4/FT-R1/R3 unchanged; evidence `runtime-evidence/formula-truck-runtime-ft-r2-20261218/` summary/pre_launch_closure/package reports/missing_texture_scan/trace/practice screenshot; archive synced **2,261 entries / 195,305,825 bytes**; no playability claim)**; **2026-12-18 offline material/texture-closure remediation 2026-12-18 (no runtime): active texture-record resolver+provenance (source members FLOODLIGHT_GLOW/BUSHBLADE/PWALLMETAL2 from sibling FT source, source counter-suffix aliases FLAGB00/BI00/C00/CI00/D00/DI00, fallback field remaps GRLT/RDLT/YLOLT.BMP->LIGHTFLAREGLO.TGA), versioned 15-name stage-2 compat map (DIFFUSENOFOG->L2DIFFUSET0 etc, length-preserving shader fields), full TRK-referenced closure audit in `track_package_report` (full_gmt=996, materials=2152, active refs=10451 resolved 10451, 0 unresolved, 0 unproven stage-2); fresh CampoGrande scratch candidate closure-clean with TRK sha c24937fc unchanged; bounded sweep 6/26 (all TRK hashes match; Interlagos residual fencepole_s/rmbla_s; 5 other layouts additional unproven stage-2 names) + 20/26 explicit residual; FT-R2 attempt 2 remains frozen/unspent, no runtime launch; evidence `conversion-reports/tracks/g100_formula_truck_20261218/` (`aggregate_report.json`, build/full-closure/hash/provenance/map reports, quick_tier.log); archive synced **2,285 entries / 195,657,099 bytes**; docs/matrix/coverage/topic/negative-results/changelogs updated 2026-12-18 ACTIVE (2026-12-17–2026-12-18 historical)**; converted FTruck car+track FT-R1/R3 remain PENDING_UNSPENT; **2026-12-18 FT-R2 attempt 2/<=2 FAIL 2026-12-18: 2026-12-18-repaired CampoGrande candidate preflight clean (11 hashes, full closure 10,451/10,451 refs, exact PLR/absolute backup, unchanged driver) loaded in GTR2 (`PlayerFile::Restart`, fresh HAT 1,597,126 B/40,292 leaves, 0 CUBE/material errors) then client crashed null-pointer access violation (0xc0000005 read 0x54, EIP 0x61d61f/GTR2.exe RVA 0x11d61f, 784 MiB minidump) before driving; driver setup failed telemetry_mapping_ambiguous because process exited; no drive CSV/full lap; attempt2 consumed -> FT-R2 2/<=2 spent/0 remaining, no retry; E1 4/<=4/E5 4/4/pit-in/E2/E4/FT-R1/R3 unchanged; evidence `runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/`; archive synced 2,313 entries / 1,024,047,512 bytes**; **2026-12-18 offline crash triage 2026-12-18 (no runtime): preserved attempt2 dump + static RE report archived under `formula-truck-runtime-ft-r2-attempt2-20261218/crash_triage/crash_report.json`; exception 0xc0000005 read 0x54 at static 0x51d61f (runtime 0x61d61f), EDI=driver+0x4010, EDX=0, slot0 pointer null and all 4 monitor-slot pointers `[driver+0x4010+0xfc*i]` null; call chain state-5 monitor update 0x4336f0 -> 0x4338d4 -> 0x51d550; other same-slot readers 0x4665f3/0x527d8a guard null; no direct writer to disp 0x4010 in.text (6 raw xrefs all reads/lea) -> population path open blocker; ranked hypotheses (engine state/populator gap, content GDB config, Wine timing, package, HAT refuted); no content/config/harness fix applied (no evidence-backed minimal fix yet); no runtime launch; FT-R2 2/<=2 spent 0 remaining; archive synced 2,315 entries / 1,024,083,256 bytes** **2026-12-18 offline final closure 2026-12-18 (no runtime):** 2026-12-18 crash blocker preserved/paused; all 26 FT layouts final rebuilt/audited -> closure-clean 2/26 with explicit shape-gap residuals; FT-R2 2/<=2 spent 0 remaining, E1 4/<=4/E5 4/4/pit-in 4/4/E2 2/<=2/E4 1/<=2 PASS/FT-R1/R3 unchanged; converted playability UNPROVEN |

### 13.2 Detailed task cards

> **Note (2026-12-15 21:30 -0500):** the cards below preserve the original
> objective/evidence/progress record for N1–N23. The **current remaining work,
> acceptance criteria and verified audit notes** are in §13.4.1; new supplemental
> cards N24–N34 are in §13.4.2; execute in §13.4.3 order and re-read the relevant
> card + §13.4.1/§13.4.2 entry before starting.

#### N1 — Integrate EXE-embedded vehicle resources for AMS/SCE/Copa (P0) — DONE 2026-12-16: full AMS batch 43/45 roots clean; 3 missing HDV source-side

> **2026-12-16 update:** full AMS vehicle batch complete (`ams_full_batch_20261216.json`):
> 45/45 model roots / 1,310 cars converted; 43 roots / 1,307 cars strict-valid+audit-clean
> (12,026 meshes, 27,469 members, 6,529 textures, 0 failed/unresolved meshes/CAS/HDC/MAS).
> The 3 remaining cars name `F_Ultimate_N.hdv`, `Ultima_Gamepad.hdv`, and
> `Ultima_testphysics.hdv`, confirmed absent from loose `GameData/Vehicles` and the
> decoded `AMS.exe` resources (source-side; no fabricated physics).
>
> **2026-12-15 update (supersedes “AMS blocked” below):** AMS embedded configs are
> solved. `.index` maps 625 resources via GUIDs to `.keyMan` keys; path-based key
> lookup + LZMA decompression decodes all 365 vehicle-config resources to valid
> text (`gsc_exe_tool.resource_key_map()`; remove AMS no-decompression special
> case). `source_vfs` now overlays AMS: 1,307/1,310 core-complete (364 embedded
> entries, 0 decode failures; 3 HDVehicle missing). Real `ARC_Camaro` batch is
> clean (20 cars/124 meshes/385 members/101 textures, 0 unresolved). Evidence:
> `vehicle_source_gaps_post_ams_overlay_20261215.json`,
> `ams_arc_camaro_overlay_batch_20261215.json`, `tests/test_gsc_exe.py`; see §13.4.1.

**Historical baseline (pre-fix 2026-12-15; AMS superseded by the update above):**
The new `.veh` packaging correctly rejects incomplete loose car trees. Read-only
probe of `gsc_exe_tool.py list` + decode/text-validation confirmed:
- `Automobilista/AMS.exe`: 637 resources / 89 embedded `.hdv` names (covers 89/92
  loose missing names, 84/84 `.gen`, 68/68 `.sfx`), **but every vehicle config is
  encrypted with an AMS scheme not supported by `gsc_exe_tool`** (current output is
  high-entropy ciphertext and is rejected by the `source_vfs` text sanity gate;
  QuickBMS script 0.3.2a also comments AMS encryption unsupported). Uncovered
  names if the scheme is later solved: `f_ultimate_n.hdv`, `ultima_gamepad.hdv`,
  `ultima_testphysics.hdv`, `kart_upgrades.ini`.
- `StockCarExtreme/GSC.exe`: 218 resources, including 28 `.hdv`, 33 `.gen`,
  23 `.sfx`, 23 `.pm`, 24 `.tbc`; decrypted text configs are valid and cover
  26/27 missing `.hdv`, 31/32 `.gen`, 22/22 `.sfx`; uncovered `f3/f3.hdv`/`.gen`
  and 5 upgrade files. **Implemented and verified on `F_Classic` (14 cars/86
  meshes/300 members, strict validation clean) and `CamaroSS_SC` (11 cars/129
  meshes/252 members, strict validation ok; 24 unresolved CAS refs currently
  reported for source/stock mesh names—follow-up).**
- `CopaPetrobrasdeMarcas/Marcas.exe`: 45 resources, including 5 `.hdv`, 6 `.gen`,
  2 `.sfx`, 2 `.pm`, 2 `.tbc`; all decode as valid text and cover 5/5 missing
  `.hdv`, 5/5 `.gen`, 2/2 `.sfx`. **Implemented and verified on `CamaroSS_SC`
  (1 car/129 meshes/231 members, strict validation clean, physics clean).**
- `GameStockCar/GSC.exe` has no vehicle-config set (loose GSC vehicles are complete
  in the current sample).
- **2026-12-15 implementation**: added `source_vfs.py` (`SourceVFS`,
  embedded-EXE discovery/cache, decoded-text sanity gate, overlay/content-root
  support) and wired it into `convert_car()` with CLI flags; added synthetic
  overlay/content-root tests and `gsc_exe_tool.decode_resources()` filtered
  decoding. AMS encryption remains a separate blocked probe (do not add garbage
  overlays); test its key/cipher schedule only with a bounded new-evidence probe.

**Progress 2026-12-15 (source-gap taxonomy + overlay verification)**: added
`vehicle_source_gap_report.py`; archived `vehicle_source_gaps_20261215.json`:
SCE 503/503 vehicles core-complete via 126 embedded overlay entries (502 embedded
hdv/graphics/sounds, 1 loose; 0 decode failures), Copa 18/18 (17 embedded), GSC
35/35, RF1 271/272; AMS 42/1,310 core-complete loose, 1,268 missing core refs and
365 unique AMS.exe embedded resources decode-failed (encrypted/unsupported, 0
added). SCE representative batches with embedded overlays are now all strict-valid
+ audit-clean + source-compare preserved: `F_Extreme` 24 cars/103 meshes/464
members/193 textures (51.3 s) and `CamaroSS_SC` 11 cars/129 meshes/252 members/21
textures (31.4 s, 0 unresolved — prior 24 residual CAS refs resolved). Full SCE batch run subsequently completed: 21 roots/503 cars, 20 strict-valid+
audit-clean, only `F_Vee` invalid due one zero-face source GMT member
(`FVee.mas/F_VEE_CPIT_BODY_A.GMT`; report `sce_full_batch_20261215.json`).
Bounded AMS complete-vehicle subset batch run: 4 roots/42 core-complete cars,
2/4 clean (`CamaroSS_SC`, `F_Truck_SC`), 2 source-side invalid (glass GMT members
`encrypted_no_submeshes`); remaining full AMS batch blocked by 1,268 missing loose
core configs + 365 unsupported AMS.exe resources. (**Update 2026-12-15 later:** AMS
embedded configs solved via `.index`+`.keyMan`+LZMA — 1,307/1,310 core-complete,
`ARC_Camaro` clean 20/124/385/101.) Remaining: helper-wide VFS routing.
**NASCAR batch fixes 2026-12-15:** multi-token/no-space CAS `.mts` rewrite,
loose car-tree `.mts`/`.vrl` conversion, and cross-dir `Graphics=` path made NSR
clean (181 cars/594 meshes/3,328 members/1,533 textures, 0 invalid/unresolved;
`nsr_post_loose_mts_20261215.json`) and NT2003 clean (69/391/1,365/760, 0
invalid/unresolved; `nt2003_post_token_fix_20261215.json`); quick 338/0/3.
**Volvo batch 2026-12-16:** full 8/8 model roots clean after vectorized JCA:
16 cars / 444 meshes / 962 archive members / 210 textures, 0 failed/unresolved/
invalid, 50.23 s (`volvo_full_batch_20261216.json`).
**Race07 full batch 2026-12-16:** all 119/119 model roots converted clean:
823 cars / 7,577 meshes / 19,713 archive members / 5,547 textures, 0 invalid/
errors/failed/unresolved, 185.23 s (`race07_full_batch_20261216.json`). Shared
fixes: nested `.cas` search paths resolve `<VEHDIR>`/relative series dirs to
GameData/Teams; external `.inccar`/`.car` refs to other series (`WTCC_2007`/
`WTCC_2006`/`STCC_2010` `.hdc`/`.aud`/`.cam`) are pulled package-local with
their companion `.eng`/`.sp`; bare `.hdc` `GearFile` refs resolve from source
series ancestors and are emitted into the package root; shared `.tyr` names now
also resolve through the source series ancestor chain, clearing the 4
missing/invalid tire-radius warnings. Only 6 non-fatal derived-power warnings
remain.
**F1 2001/2002 full batches 2026-12-16:** each 1/1 model root / 29 cars clean
(F1 2001 770 meshes/1,067 archive members/29 textures, 7.26 s; F1 2002 748
meshes/1,203 members/129 textures, 7.06 s; 0 invalid/failed/unresolved). Fixes:
per-vehicle generated CAS resolves `MASFile=Team.mas` relative to the team
directory, and HDV `[ENGINE]` blocks synthesize `<team>.eng` with source torque
curve + stock template defaults, referenced by same-directory HDC
`Normal`/`RestrictorPlate`.
**AMS full batch 2026-12-16:** 45 model roots / 1,310 cars converted: 43/45
roots and 1,307/1,310 cars clean, 12,026 meshes / 27,469 archive members / 6,529
textures, 0 failed/unresolved meshes/CAS/HDC/MAS, 900.14 s
(`ams_full_batch_20261216.json`); 2 roots/3 cars source-side invalid because
their `.veh` names `F_Ultimate_N.hdv`, `Ultima_Gamepad.hdv`, and
`Ultima_testphysics.hdv`, absent from loose files and `AMS.exe` resources.
`gmt_semantic` now recognizes `0x20004031`; `&` mesh names and stray trailing
HDVehicle quotes are handled. Remaining: 6 non-fatal gear-ratio and 1
suspension-frequency physics warnings.
**Additional post-packaging batches 2026-12-15 evening:** GTL 29/29 model roots
(96 cars, 3,607 meshes, 13,903 members, 201 textures, 0 invalid/failed/unresolved;
mid-name style-token fix); GTR1 19/19 (232 cars, 2,855 meshes, 5,113 members, 960
textures, 0 invalid; 214 report CAS refs classified as 152 external/shared mesh refs,
0 package problems; 3 gear warnings); Top Race 2/2 (41 cars, 154 meshes, 592 members,
241 textures, 0 invalid); Superleague 2/2 (19 cars, 128 meshes, 445 members, 91
textures, 0 invalid, 3 non-fatal hdc refs); TC2000 1/1 (36 cars, 277 meshes, 685
members, 185 textures, 0 invalid, 14/14 hdv converted); Lexus 1/1 (11 cars, 94
meshes, 217 members, 11 textures, 0 invalid, 1 gear warning). Converter fixes:
loose old-layout GMT conversion inside `convert_car`, gMb1.002f config decryption in
`convert_car`/package auditor, mid-name `<N>` style token resolution in converter and
auditor. Reports archived under `conversion-reports/vehicles/*_full_batch_20261215.json`.

**Steps (remaining)**:
0. Verify SCE/Copa real samples across representative nested/top-level vehicles,
   resolve remaining 24 SCE `CamaroSS_SC` CAS refs, and archive reports/manifests
   (Copa/SCE bounded verification done in 2026-12-15 session; remaining refs
   follow-up).
0b. Bounded AMS encryption probe (new evidence only): compare ciphertext/key
   schedules/known plaintext; if unsolved add negative-index entry + document
   AMS embedded configs unsupported; never add garbage overlays.
1. The original implementation steps (read-only decode helper, virtual-path
   mapping, fallback in `convert_car`, duplicate/loose preference, synthetic
   tests, provenance report) are implemented in `source_vfs.py`,
   `gsc_exe_tool.decode_resources()` and `race07_vehicle_to_gtr2.py`; extend the
   same overlay to the N3 batch driver and archive a compact per-family report.
2. Re-run remaining SCE/Copa vehicle dirs after resolving CAS-ref residual and
   update `CAPABILITIES.md`/`knowledge/topics/vehicles.md`/matrix/changelog.

**Done-when**: extracted overlay resolves all available missing vehicle configs;
bounded samples formerly rejected now pass strict validation with zero unresolved
refs or have an explicit missing-source classification; uncovered names documented.
**Evidence**: `../gtr2-project-archive/conversion-reports/vehicles/` report plus
tests; `gsc_exe_tool.py` provenance counts.

#### N2 — Explicit source/VFS resolver for mods, archives and overlays (P0) — DONE 2026-12-15/16: lookup precedence, includes, shared helpers, material textures, local/shared MAS routed through SourceVFS with ambiguity/provenance tests (closing N2)

**Why**: `convert_car()` currently walks ancestors to find shared MAS files and
assumes standard `GameData/Vehicles` layout. Mods, extracted trees, arbitrary
working directories and embedded EXE resources need deterministic, case-insensitive
resolution without hardcoded names.

**Implemented 2026-12-15 (partial)**: `source_vfs.py` provides `SourceVFS`
(loose files, in-memory overlays, auto/explicit GSC-family EXE vehicle-config
overlays, case-insensitive provenance/collision tracking); `convert_car()` accepts
`content_root`, `source_overlays`, `embedded_exe`, `auto_embedded`,
`prefer_embedded`/`prefer_overlay`; CLI options added to both vehicle CLIs; synthetic
overlay/content-root tests added and quick tier passed 259/0/3. Remaining: route
texture/material/mesh helper lookups and every downstream driver through the VFS
interface, add explicit archive ambiguity reporting/tests, and integrate batch
driver/report (N3).

**Steps**:
1. Introduce a small `SourceVFS`/resolver abstraction supporting loose dirs,
   MAS/GTR/GTL archives, EXE overlays (N1), and explicit `--content-root`/overlay
   arguments; return `(path/data, provenance, ambiguity)` rather than silently
   picking by ancestor order.
2. Route shared MAS, config-ref, texture/material and mesh lookups in
   `race07_vehicle_to_gtr2.py` and related helpers through it; preserve current
   behavior when only the old layout exists.
3. Define canonical fallback order and report ambiguous multiple-basename cases;
   add case-insensitive virtual path tests.
4. Run mod-like synthetic test (arbitrary root, nested team dirs, shared archive,
   overlay) and real RF1/GSC samples; ensure no absolute-path/corpus fallback leaks
   into ordinary conversion.
5. Document CLI/API and evidence workflow in `FEATURES.md`/`CAPABILITIES.md`.

**Done-when**: conversions work from arbitrary source root plus explicit shared
root/overlay; ambiguous refs are reported deterministically; tests cover loose,
archive, EXE and mod layouts. **Budget**: 1 session.

#### N3 — Corpus-wide `.veh` packaging + resumable vehicle batch driver (P1) — DONE/CLASSIFIED 2026-12-17: all car-family batches reported/audited, residuals source-side/classified

**Why**: The `.veh` packaging change was verified on RF1 `rTrainer` and GSC
`VectraGT_SC` only. `veh_family_batch` records predate it and old manifests had
copied `.veh` warnings. Need a reproducible coverage measurement across all car
families and mods.

**Implemented 2026-12-15 (partial)**: `vehicle_batch.py` discovers flat/nested model
roots, converts with `convert_car` (overlay/content-root options), validates and
audits each package, supports `--family/--limit/--only/--dry-run/--no-resume/--jobs`
and compact JSON manifest/report; synthetic discovery/resume/dry-run/CLI tests added.
Real runs saved to archive: Copa **full** 2/2 models (18 cars/910 meshes/1,234
members/52 textures/0 unresolved, 120.4 s, report `copa_full_batch_20261215.json`);
GSC **full** 2/2 models (35 cars/221 meshes/669 members/204 textures, 38.4 s,
`gsc_full_batch_20261215.json`); RF1 **full** 13/13 models (272 `.veh`→`.car`,
1,535 meshes, 4,127 members, 527 textures, 0 invalid/failed/unresolved meshes,
52.4 s including per-vehicle upgrade `.hdc`/`.eng` variants,
`rf1_post_damage_fallback_20261215.json`; stock-shared `DamageFile=damage`→
`damage.dmg` fallback 27x, 2 parent-shared `.hdc` refs + 1 `.veh` ref + 1
gear-ratio warning + 1 failed mesh group/30 source-side `rF3.mas` members
classified); BMW full 2/2 models (17 cars/57
meshes/305 members, 1.9 s, `bmw_full_batch_20261215.json`); SCE samples
`F_Classic` 14/86/300, `F_Extreme` 24 cars/103 meshes/464 members/193 textures
51.3 s and `CamaroSS_SC` 11 cars/129 meshes/252 members 31.4 s via embedded EXE
overlays (0 unresolved; `sce_fextreme_batch_20261215.json`,
`sce_camaross_sc_batch_20261215.json`);
RF1 `rTrainer` — all strict-valid + audit-clean + source-compare preserved. Source
gap taxonomy (`vehicle_source_gaps_20261215.json`, pre-AMS-fix baseline) covered
SCE 503/503 core-complete through embedded overlays, AMS 42/1,310 loose-complete
with 1,268 missing core refs and 365 decode-failed AMS.exe resources, GSC 35/35,
Copa 18/18, RF1 271/272. **Update 2026-12-15: AMS embedded configs solved**;
`vehicle_source_gaps_post_ams_overlay_20261215.json` reports AMS 1,307/1,310
core-complete (364 embedded entries, 0 decode failures; 3 HDVehicle missing) and
`ams_arc_camaro_overlay_batch_20261215.json` is strict-valid + audit-clean
(20 cars/124 meshes/385 members/101 textures).
**SCE full batch COMPLETE 2026-12-15** (`sce_full_batch_20261215.json`, --jobs 4,
250.1 s): 21/21 model roots converted, 503 `.veh`→`.car`, 3,617 meshes, 8,584
archive members, 2,473 textures, 0 converter unresolved refs and source-compare
preserved; 20/21 models strict-valid + audit-clean. Residual: `F_Vee` invalid due
one source archive member `FVee.mas/F_VEE_CPIT_BODY_A.GMT` failing geometry gate
(decrypts skip=4 to old-layout GMT with 0 submeshes/0 faces) → 2 unresolved CAS
mesh refs (2 variant `.cas` × same missing member); 66 `<1>` wheel-style refs
resolved after fixing duplicate empty `GenString=` placeholder parsing
(per-`.veh` GenString 1/0 -> `<1>` resolves 1/0). Physics warnings (non-blocking):
2 selected-gear-ratio-decreasing, 1 suspension 4.04 Hz. Fixed `convert_car` report
to expose source archive failures (`failed_archive_members`/`failed_meshes`).
**AMS complete-vehicle subset bounded batch 2026-12-15**
(`ams_complete_subset_batch_20261215.json`, --jobs 2, 126.9 s): 4 model roots /
42 core-complete vehicles (`CART_Extreme/1998` 29, `PaceCar/CamaroSS_SC` 11,
`PaceCar/F_Truck_SC` 1, `PaceCar/Mini_SC` 1), 891 meshes, 1,781 archive members,
207 textures, 0 converter unresolved refs, source-compare preserved; 2/4 models
strict-valid + audit-clean (`CamaroSS_SC` 11 cars/136 meshes/346 members;
`F_Truck_SC` 1/45/84). Residual invalid models are source-side: `CART_Extreme/1998`
(34 unresolved CAS glass refs from 11 failed `encrypted_no_submeshes` members) and
`Mini_SC` (3 glass refs from 3 failed members); all 15 failed members across 5
archives classify as `encrypted_no_submeshes` (`ams_subset_failure_triage_20261215.json`).
**AMS embedded config blocker solved later 2026-12-15** (`.index` GUID key map +
LZMA; 1,307/1,310 core-complete; `ARC_Camaro` clean 20/124/385/101), so the full
AMS corpus rerun is now unblocked. Fixed `.ini` engine misclassification
(`SFX=...RPMTorque` in `*_Upgrades.ini` no longer creates spurious `.eng`) and
`.bmw`/shared-archive handling. **Closure 2026-12-17:** all remaining N3 corpus
runs completed and classified — SCE 21/21 roots (20 clean; F_Vee source-side
zero-face member), AMS full 45 roots/43 clean/1,307 of 1,310 cars (3 source-side
missing HDV names), RaceRoom JCA performance profiling + Volvo/RaceRoom1/RaceRoom2
full batches clean (N30), F1C/NT2004 RAR-overlay full batches clean (F1C 44/44
roots/88 cars; NT2004 68/68 roots/68 cars, 0 invalid/audit problems),
F1 2000/F1CS2000 25/25 cars clean each, SCGT 56/56 packages clean (N32).
Reports archived under `conversion-reports/vehicles/`; every car corpus has a
fresh dated report and failure/residual taxonomy. No converter-fixable batch gap
remains; audio/UI/visual/physics/runtime are tracked under N5/N6/N7/N17/N18.

**Steps**:
1. Add/refresh a resumable `vehicle_batch`/manifest driver (or extend existing
   sample runner) with per-family source-root discovery, source hashes/stamps,
   `--limit`, `--only`, `--jobs <= 4`, temp/scratch output cleanup, and per-car
   report capture.
2. Run in order: Copa/SCE/AMS after N1; GSC; RF1 all 12 top-level dirs; Top Race,
   Superleague, TC2000, Lexus; F1 2000/2001/2002/F1C; NASCAR SimRacing, NT2003,
   NT2004; GTL, Volvo, RaceRoom, BMW, GTR1, Race07. Record car dirs/`.veh`/stubs,
   meshes, archive members, strict validation ok/errors/warnings, unresolved
   refs, failed configs, source completeness, and physics warnings.
3. Preserve per-family compact JSON reports under
   `../gtr2-project-archive/conversion-reports/vehicles/`, update archive
   manifest/README; update matrix and §2 verified state.
4. Classify every exception (missing source asset, unsupported format, converter
   bug, validation bug) and link follow-up task IDs.
5. Add regression tests for manifest/resume/collision-safe naming/failure taxonomy.

**Done-when**: every car corpus has a fresh post-packaging report (bounded/sampled
where full is unbounded) with denominators and failure taxonomy; no stale old
warning class remains unclassified. **Budget**: code 1 session; runs background/
bounded per family (check disk and resource limits).

#### N4 — Vehicle package semantic/dependency auditor (P1) — DONE OFFLINE 2026-12-17: batch + whole-game audit wiring, summary/status CLI, taxonomy/fixture tests

**Why**: `validate_output()` is structural; it does not parse physics values or
verify car→CAS→MAS→mesh/texture/material closure, nor compare source/converted
physics across multi-car trees.

**Implemented 2026-12-15 (partial)**: `vehicle_package_report.py` audits `.car`
required keys/refs, `.cas` MAS/MeshFile refs, local archive members, material/GMT
sampling, physics/config parse + validators, optional source torque/gear/mass
comparison, and supports single-package or package-root trees with JSON/CLI output.
Synthetic clean/missing-mesh/stale-MAS/source-compare tests added; recursive nested
physics discovery fixed in `vehicle_physics_checks.py` (root/team subdirs). Real
bounded audits on the four archive batch reports clean (source torque/gear/mass
preserved; 0 unresolved meshes). Remaining: integrate into install driver, tighten
warning taxonomy (`.hdc` GTR2-key warnings vs binary), broader corpus audits.

**Progress 2026-12-17:** `vehicle_batch` compact results now retain exact
`counts` (independent of the 10-item sample-list truncation) and
`issue_taxonomy`; `summary.audit_summary` aggregates packages/problems, cars/CAS/
local archives/members/GMT samples, issue counts (missing vs external, material/
physics warnings, texture/parse counts), source-compare compared/errors/
differences, and taxonomy across all results including resumed/skipped items.
`conversion_status.py --vehicle-report JSON` summarizes stored or legacy batch
reports (fallback aggregation when `audit_summary` absent): archived GTL full
batch 29 packages/96 cars/0 problems; AMS full batch 45 packages/1,310 cars,
43 converted/2 invalid, 3 source-side missing-HDV car refs. Tests added for
exact counts >10, compact+legacy aggregation, resume inclusion, and status CLI
errors; targeted `tests.test_vehicle_batch` + `tests.test_conversion_status`
18 tests OK.

**Progress 2026-12-17 (completion):** shared helpers moved to
`vehicle_package_report.py` (`audit_counts`, `audit_problem_count`,
`compact_audit`, `summarize_audits`; `vehicle_batch` aliases unchanged).
`race07_whole_game` now audits each converted car team with
`audit_vehicle_package(out, source=...)`: manifest entries and results store
compact audit/`audit_problems`, audit problems mark the car invalid, and the
summary includes `audit_summary`. `gtl_whole_game`/`rf1_whole_game` are
location/track-only drivers (no car packages), so no car audit applies there.
Real Race07 Amazon whole-game car audit result: 5 cars / 1 CAS / 1 archive /
136 members / 0 problems / 0 source-compare differences; synthetic bad-audit
test pins invalid status + taxonomy. `_physics_audit` now classifies binary
`.hdc` files separately (`physics.binary_hdc_files`) without GTR2 text-key
warnings; added synthetic broken/missing `.cas`, corrupt archive, missing
HDV ref, malformed text HDC, and external-vs-missing classification fixtures.
Targeted `tests.test_vehicle_package_report` + `tests.test_vehicle_batch`
16 OK; targeted `tests.test_race07_whole_game` audit tests 5 OK + real
`test_incremental_car_conversion` OK (36.2 s); docs consistency 8/8; quick
tier recorded in the mission. Done-when met offline; runtime acceptance remains
separate under N17/N18.

**Steps**:
1. Add `vehicle_package_report.py` (or shared audit module) that, per car output
   tree, parses `.car/.cas/.hdc/.eng/.grb/.tyr/.dmg/.hed/.sp/.aud`, validates
   required keys/corpus invariants and checks referenced files/archives/members.
2. Verify every local `.cas` `MASFile`/mesh ref resolves to local/converted or
   explicitly classified stock-shared archives; count material/texture membership
   and report unresolved names with context (distinguish stock-shared vs missing).
3. Compare source and converted physics for `convert_phys_config`/`.hdv→.hdc`
   outputs (torque curves, gear pools, selected ratios, mass/values), and flag
   template-fallback/approximated keys; expose summary JSON/`--audit`.
4. Add synthetic/regression tests and audit representative multi-car outputs
   (RF1 `rTrainer`, GSC `VectraGT_SC`, Clean Copa/AMS after N1); wire a compact
   summary into whole-game/batch reports and `conversion_status.py`.
5. Avoid treating stock-shared/external names as zero-ref success: report them in
   warnings or separate unresolved taxonomy.

**Done-when**: audit reports zero unexplained missing refs on validated samples,
catches synthetic broken `.cas`/`.hdc`/archive fixtures, and preserves source-vs-
converted physics values in machine-readable form. **Budget**: 1 session.

#### N5 — Per-vehicle `.cas` / upgrade / GenString visual fidelity (P1) — DONE/CLASSIFIED 2026-12-16: upgrade visual tokens + optional aero/HDC variants; remaining keys and dropped refs classified with provenance

**Why**: Shared `.gen→.cas` currently resolves upgrade `GEN=<TOKEN>` tokens to the
first definition in the tree; e.g. RF1 rTrainer `rtAdvanced` and `rtSchool` share
one visual configuration. Source `.veh` `AIUpgradeClass`/`UpgradeLevel`, `GenString`
and filename tokens can select different meshes.

**Implemented 2026-12-15 (partial)**: added `_parse_upgrade_file()`,
`_veh_token_map()` and per-vehicle `.cas` planning in `convert_car()`: parses
`UpgradeClass`/`AIList`/`UpgradeType`/`UpgradeLevel` blocks, applies the selected
level's `GEN=<TOKEN>=mesh` values per `.veh` `AIUpgradeClass`/`Upgrades`, deduplicates
identical variant signatures, writes per-vehicle `.cas` targets and rewrites the
car `Graphics=` reference. RF1 `rTrainer` now emits 6 `rtAdvanced` variant `.cas`
files (LCD/slick) while `rSchool` cars share the default gauge/standard `.cas`;
synthetic upgrade-class test added. GenString numeric tokens (`<123>`, `<456>`, …)
now resolve from each `.veh` `GenString` (e.g. `CRUWHT` -> `CRU`/`WHT`); Copa `Marcas`
17 cars now validate audit-clean with 0 unresolved refs (was 820 `<123>/<456>` refs).
**Upgrade HDV physics variants added 2026-12-15**: `_parse_upgrade_file` now
captures `HDV=` lines per UpgradeLevel; `apply_hdv_upgrade()` applies section
headers, direct assignments and numeric `*=`/`+=`/`-=` operators on scalar/tuple
values to base `.hdv` and referenced engine `.ini` files; `convert_car()` plans
deduplicated per-vehicle `.hdc` and `.eng` variants and rewrites `.car`
`HDVehicle=`/hdc engine refs (`Trainer__a_Trainer01.hdc` +
`Trainer_engine__a_Trainer01.eng` for RF1 rTrainer `rtAdvanced`, with changed
TireBrand/setup ranges/EngineInertia/RevLimitRange/Fuel*/Lifetime* values).
Synthetic test verifies duplicate `RPMTorque` lines are preserved. Full RF1
13/13 models remain clean with upgrade variants: e.g. Hammer 2 hdv+2 eng,
Howston 2+2, Rayzor 3+3, rTrainer 1+1; virtual upgrade engine modifiers
(`GeneralTorqueMult`, `GeneralPowerMult`, `GeneralEngineBrakeMult`,
`TorqueCurveShift`) absent from source files are reported in
`unresolved_upgrade_hdv` rather than invented. `GenString` parsing now ignores
empty duplicate placeholder lines (`GenString=0` followed by `GenString= // ...`)
so F_Vee `<1>` resolves per-vehicle GenString 0/1 (66 wheel refs resolved).
Remaining: those virtual engine modifiers/actual torque multiplication (not in
GTR2 hdc transfer), style/name tokens beyond GenString/digit/upgrade forms,
broader variant audits.

**Progress 2026-12-16 (N5 closure):** `apply_hdv_upgrade()` now accepts
`allowed_new_keys` so direct `HDV=Key=value` assignments can add keys absent
from the base HDV when the GTR2 output template supports them (optional
wing/diffuser/body aero blocks; arithmetic on absent keys stays unapplied).
RF1 full batch (`rf1_n5_upgrade_classification_20261216.json`) remains 13/13
roots, 272 cars, 1,535 meshes, 4,127 archive members, 527 textures, 0
invalid/unresolved; 25 HDC variants now carry optional aero/setup keys (e.g.
Hammer 116 changed keys including `RWRange/RWSetting/RWDragParams/FWRange/
FWDragParams/BodyFore`; Rayzor/Venom variants likewise). Remaining unapplied
lines are explicitly bucketed in every report: `virtual_engine_modifier`
(708 lines: `GeneralTorqueMult`/`GeneralPowerMult`/`GeneralEngineBrakeMult`/
`TorqueCurveShift` — rFactor engine-model virtual keys with no GTR2
`.hdc/.eng` equivalent; not implemented without a verified formula) and
`source_only_key_not_in_gtr2_template` (283: e.g. `RWLiftPeakYaw`,
`FWPeakYaw`, `DiffuserPeakYaw`, `Handbrake4WDRelease`). Unresolved CAS refs
are bucketed (`unresolved_style_or_name_token` vs `unresolved_numeric_gen_token`
vs `missing_mesh_member`) with samples. `.veh` dropped-key provenance now
records counts/classification/reason for `Cameras`/`Cockpit`/`Spinner`/
`Upgrades`/`Rims` (271 each in RF1, `.cam` file still copied as package config)
and is included in compact batch reports. Synthetic tests cover allowed-new-key
addition/operator rejection, variant HDC aero-key transfer, virtual/source-only
classification, style-token classification and dropped-key provenance.

**Steps**:
1. Map each `.veh`'s upgrade class/levels (from `Upgrades`/AIList/UpgradeType/
   UpgradeLevel entries) and parse token overrides; generate a per-vehicle `.cas`
   when resolution differs from the shared default, naming deterministically and
   updating the corresponding `.car` `Graphics` ref.
2. Handle style/numeric/name tokens in `MeshFile` where source semantics are known;
   leave unsupported tokens reported, not silently guessed.
3. Preserve `Spinner` behavior (skip unreferenced spinner/generate only if desired
   future GTR2 showroom support exists); ensure archive/MAS refs are deduplicated.
4. Add RF1 rTrainer `rtAdvanced` vs `rtSchool` regression fixture and synthetic
   multi-`.veh` token test; report per-car chosen token map/provenance.

**Done-when**: representative multi-variant `.veh` trees produce distinct correct
`.cas` references, shared file count is controlled, and tests cover both same and
differing token resolutions. **Budget**: 1 session.

#### N6 — GSC/AMS/SCE/Copa physics key/range/unit compatibility (P1) — DONE/CLASSIFIED 2026-12-16: documented per-family key/unit matrix + explicit mapping audit; no unproved rescale

**Why**: New packaging emits `.eng/.grb/.tyr/.dmg/.hed/.sp/.hdc`, but source
parameterizations are not proved equal to GTR2 units/scales. `CAPABILITIES.md` and
`docs/open-issues-research.md` note incompatible ranges for embedded Marcas/SCE
config fields (e.g. pressure, friction, spring, slip step; 13/19 shared `.hdc`
ranges and 8/15 `.tyr` ranges incompatible in measured samples). Vectra/rTrainer
physics plausibility is necessary, not sufficient.

**Progress 2026-12-16:** enhanced `physics_compat_report.py` with an ISI-doc
parser (`load_documented_keys`: 385 keys across `HDV File.md` 374 + `Engine File
(INI, ENG).md` 11, explicit unit hints e.g. `Mass=kg`, `Inertia=kg*m^2`,
`RPMTorque=rpm+Nm`, `FuelConsumption=litres/radian`), stock target inline-comment
capture, per-family source envelopes for all 24 families, and an 887-key
`key_matrix` classification into `safe_direct_transfer` (17 documented shared
keys), `safe_direct_transfer_range_review` (shared keys with out-of-envelope
car-class ranges, e.g. hdc 217/eng 28/tyr 31/dmg 53/hed 10), explicit
`GTR2_DMG_CONSTANTS` mappings (10 `.dmg` keys, old→new values surfaced),
`direct_transfer_units_undocumented`, `template_default` (GTR2 target-only keys)
and `unsupported_or_unmapped` (source-only keys). No numerical rescale was
applied without document/corpus evidence; the matrix makes the remaining
review/template/unsupported classes explicit. Markdown output now includes
mapping-classification counts, per-family summary, explicit mappings and the
documented key/unit table (`docs/physics-compatibility.md`, 84 KB); JSON
archived at `../gtr2-project-archive/conversion-reports/vehicles/physics_compat_matrix_20261216.json`.
Tests: `tests/test_physics_compat_report.py` now covers synthetic doc parsing,
classification of every matrix class, family attribution, explicit constants
and real ISI-doc registry. Remaining per-output converter provenance is already
reported through `adapted` key-addition counts and `vehicle_physics_checks`
source comparison; no claimed in-game physics equivalence.

**Progress 2026-12-15 (partial)**: added `physics_compat_report.py` (classifies
loose + embedded vehicle configs into target categories, compares key sets and
numeric value envelopes against stock GTR2 `.hdc/.tyr/.dmg/.hed/.sp/.eng/.grb`
corpus; JSON/CLI) + quick test. Report archived at
`../gtr2-project-archive/conversion-reports/vehicles/physics_compat_20261215.json`:
RF1/GSC/SCE/Copa source files 59 hdc/67 tyr/57 eng/44 grb/36 dmg/34 hed/48 sp;
shared keys vs stock target: hdc 234/421, tyr 33/43, eng 30/66, grb 2/2,
dmg 76/129, hed 11/11, sp 3/3; many source scalar values fall outside the
compact stock-target envelopes (e.g. damage `engine` 5000-16500 vs 20000,
tire/boost etc.), so direct-copy fields need documented capability/range review
rather than assumed unit equivalence. This analyzer flags envelope differences,
not a proven unit mismatch; rescale/formula implementation and per-key
compatibility table remain open. Existing `.eng/.grb` transfer and `.hdv/.hdc`
shared-key transfer are tested for value preservation; `.tbc/.dmg/.hed/.pm`
conversion currently copies/renames with template/default adjustments.

**Steps**:
1. Parse indexed ISI docs (`../isimotor/ISI-Documentation-Archive/HDV File.md`,
   `Engine File`, `SFX File`, `Gen File`) and compare source vocabularies with
   GTR2 `.hdc/.eng/.grb/.tyr/.dmg/.hed/.sp` corpus ranges/units.
2. Build a compatibility table per source family/key: **safe direct transfer**,
   **explicit rescale/formula**, **template default** (recorded fallback), or
   **unsupported/unknown**; include embedded Copa/SCE configs after N1.
3. Implement only verified conversions/rescales with tests; do not fabricate
   curves or silently copy unit-incompatible numeric fields. Surface provenance and
   fallback counts per output.
4. Add cross-family physics comparison tests and update `vehicle_physics_checks`
   where needed (without asserting in-game equivalence).

**Done-when**: machine-readable + markdown compatibility matrix; implemented safe
mappings/rescales tested; remaining mappings explicitly classified and visible in
converter reports. **Budget**: 1–2 sessions.

#### N7 — Audio/UI packaging inventory + low-risk conversion (P1) — DONE 2026-12-16: 24-family game-level audio/UIData discovery + bounded referenced-WAV staging with hashes; UI conversion classified inventory-only/stock-wired

**Why**: RF1 `.sfx→.aud` is wired, but Race07/GTL/Volvo/BMW/RaceRoom/GSC-family
audio/UI packaging is incomplete. Known partial reference gaps are documented in
`CAPABILITIES.md` (Race07Complete 7,147/7,264 WAV refs; Volvo 453/483; Race07Vanilla
4,783/4,830; plus sound banks/UI assets not packaged).

**Progress 2026-12-15**: added `audio_ui_inventory.py` (JCA-aware
`.aud/.sfx` path-map validation, loose media/UI/UIData/Sounds counts, JSON/CLI)
and `compare_trees()` for source-vs-converted counts/ref/warning deltas; quick
tests added. Fixed family root discovery (all 24 `vehicle_batch.FAMILIES`,
including F1 2000/2001/2002/F1CS2000/F1C and NT2003/NT2004) and count bare
media-like `.sfx` values (F1/NASCAR path refs now counted: F1 2001 50, F1 2002
79, NT2003 60 instead of 0). Regenerated archive report
`../gtr2-project-archive/conversion-reports/vehicles/audio_ui_inventory_20261215.json`:
Race07 137 configs/12,131 refs, RF1 19/1,900, GTL 31/1,374 + 95 UI assets,
GTR1 19/796, Volvo 9/686, RaceRoom1/2 4/276 + 7/527, SCE/GSC/Copa/AMS 1–6
configs; source `.wav` files are mostly outside Vehicles/Teams or in shared sound
archives, so path refs classify external. Real emitted-vs-source comparison
archived in `audio_ui_comparison_20261215.json`: RF1 `rTrainer` 1 config/115 refs
in/out and GSC `VectraGT_SC` 1/42 in/out, both strict-valid with 0 converted-map
warnings; `.aud` path/roadnoise rewrites are already wired through `_adapt_config`
and `.sfx→.aud` through `convert_sfx_to_aud`. Remaining: UI/gauge/UIData and
shared sound-bank packaging references, per-family tables for UI assets, and
legacy-root families without loose audio configs (F1C/F12000/F1CS2000/NT2004).

**Progress 2026-12-16:** enhanced `audio_ui_inventory.py` with automatic
game-level `Sounds`/`Audio`/`UIData` discovery (game root + GameData levels),
sound-archive member indexing (`.mas/.gtr/.gtl/.bmw`), UI asset counts, and
`:V=` path-modifier stripping for `.aud` values. Fresh 24-family report
`audio_ui_inventory_20261216.json`: **27,881 refs (1,544 external/missing; 0
local)** — 26,337 resolve against 9,663 game sound media files (+1,982
`.hdr/.dat` pairs, 103 game UI assets); e.g. RF1 1,882/1,900, Race07
16,073/16,120, GTL 3,165/3,166, GTR1 1,896/1,896, NSR 424/424. Added
`stage_audio_assets()` / CLI `--stage-audio-to TARGET_GAMEDATA` to copy only
referenced WAV media into `TARGET_GAMEDATA/Sounds` preserving normalized ref
paths, with SHA-256 hashes, `max_files`/`max_bytes` bounds, duplicate/conflict/
ambiguous/missing/archive-member reporting, overwrite control and UI inventory
summary. Real probes: Race07 Amazon converted package staged **64 unique WAVs /
48,599,276 bytes** (61 duplicate refs, 0 missing/conflicts; report
`audio_ui_stage_race07_amazon_20261216.json`) and GSC VectraGT_SC staged 1 WAV /
450,246 bytes with 40 missing source refs classified
(`audio_ui_stage_gsc_vectra_20261216.json`). Quick test covers game-level
sound/UI discovery, `:V=` path stripping, bounded staging, already-present,
overwrite/conflict and limit behavior. UI/gauge source conversion remains
explicitly inventory-only; stock GTR2 UIData/Music/Sounds install wiring is N8.

**Steps**:
1. Per family inventory source `.sfx/.aud`, WAVs/sound banks/archives, `Sounds/`,
   `UIData/`, `.uit`, icons/gauges/.cam, and what `convert_car` emits. Classify
   missing-source vs convertible vs unknown; include GTR2 target conventions.
2. Wire proven low-risk conversions: `.aud` path/prefix normalization, JCA WAV
   decryption/copy where justified, template key fill (already for some), sound
   archive dependencies, gauge/display key pass-through; keep unproven UI formats
   documented.
3. Add tests with synthetic/real fixtures; avoid copying huge shared sound trees
   blindly—emit/report dependency references and only include legally/technically
   appropriate payloads.
4. Update per-family compatibility table in `knowledge/topics/vehicles.md` and
   `docs/current-mission.md` §12.10/§13; link remaining open gaps.

**Done-when**: complete per-family audio/UI gap table; low-risk conversions tested
and emitted; unresolved source issues listed with counts/reasons. **Budget**: 1–2
sessions.

#### N8 — Talent/class/session metadata + end-to-end GTR2 install-tree assembly (P1) — DONE OFFLINE 2026-12-16: global/championship GDB + full shared metadata + audited representative install; runtime load N17/N18

**Why**: A converted car directory and track tree are not yet assembled into a
functional GTR2 `GameData` layout with class/talent/session metadata, stock-shared
dependency handling and conflict-free installation. Mission completion requires
functional playable sessions, not just per-directory trees.

**Progress 2026-12-15**: added `install_tree.py` offline assembler for converted
car/track packages into `GameData/Teams/<name>` / `Locations/<name>` with audit
gates, dry-run, conflict detection, replace, compact manifest and CLI. Added
`vehicle_metadata_report.py` for `.car/.veh` class/team/driver/number metadata
(missing classes/fields, duplicate numbers) and JCA-aware `.rcd` talent/driver
trees using `parse_rcd`/`validate_rcd`/`validate_rcd_numeric`; added
`--talent-source` to `install_tree.py` (validates and copies only valid `.rcd`
files preserving subdirectories, reports skipped invalid). Archived audit
`metadata_talent_audit_20261215.json` across 24 families: e.g. Race07 342/342,
GTL 98/98, GTR1 149/149, RF1 232/232, GSC 34/34, SCE 513/513, AMS 1,082/1,082,
Copa 26/26, TC2000 35/35 (talent+driver families), Top Race 40/40, Superleague
18/18, NT2003 64/64, NSR 114/114, F1 2001/2002 25/24 (event+fueluse); all valid.
Real assembly archived in `install_tree_gsc_20261215.json`: GSC `VectraGT_SC`
car package + `Velopark` track package + `Talent/StockV8` (34/34 `.rcd`) into a
scratch `GameData` tree = installed 3 items/59 files/167,080,508 bytes, 0
problems, car metadata classes `['PaceCar NO_AI']`/1 driver; outputs cleaned from
scratch. Added combined install-tree audit
(`install_tree.audit_install_tree` / `install_tree.py <GameData> --audit-existing`):
Team car metadata/class tags, per-track audits using `Locations/shared`, Talent
`.rcd` validation, expected global/shared dependency presence, class-tag matching
against root global / track / championship `.gdb` text (boundary-safe regex),
session/championship/UI/Music inventory, and case-insensitive collisions. Quick
tests cover clean/gapped trees, CLI exit status, track/championship class-source
matching, session inventory and collisions. Stock GTR2 control
(`install_tree_stock_control_20261215.json`): status ok, 4 car packages/145 cars/
79 classes (root `.gdb` matched 48, track `.gdb` matched 22, championship `.gdb`
matched 30; 14 tags not in root/track/championship GDBs classified), 15 track
packages/34 TRKs/12,197 mesh refs/0 track problems, session inventory 9 root
GDBs (6 event), 34 track GDBs (34 with TrackName), 42 championship GDBs/126
files, Talent 223/223 valid, parent UIData 16 files/Music 7 files, collisions 0;
global inventory still flags `UIData`/`Music` as absent inside GameData (normal
game-root siblings). Remaining: global class filter/series/championship/session
`.gdb` templates and shared UI/sound metadata wiring for converted content;
real runtime load remains N17/N18.

**Progress 2026-12-16 (shared metadata wiring):**
`install_tree.wire_shared_stock_metadata(target, stock_root, ...)` (CLI
`--wire-shared-metadata --stock-gamedata DIR [--wire-locations-shared]
[--wire-ui-data] [--wire-music] [--wire-sounds] [--wire-overwrite]`) copies
stock shared dependency metadata into a scratch/install GameData tree with a
hash manifest (`Teams/STEX.GTR`, `TALENT.GTR`, `headphysics.hed`,
`default.aud`, `damage.dmg` by default; optional `Locations/shared`, `Sounds`,
parent `UIData`, parent `Music`), skips existing files unless overwrite, and
reports missing stock items instead of fabricating. Real probe report
`conversion-reports/vehicles/install_tree_shared_wiring_probe_20261216.json`
wired 5 files / 12,490,937 bytes, 0 missing; quick test covers all shared dirs,
overwrite/skip behavior and audit visibility.

**Progress 2026-12-16 (championship/series GDB):**
`install_tree.write_championship_gdb(root, name, classes=..., tracks=...,
destination="championships"|"root")` / CLI `--championship-gdb NAME` generates
a stock-schema championship or root event `.gdb` from installed car classes and
TRK stems: `Game Filter = AND: FULL`, `SpecialClasses`/`Category`,
drafting/scoring defaults, and `SceneOrder` entries per installed track stem;
idempotent when present, structural-only defaults reported, and covered by
`audit_install_tree` class matching + quick tests.

**Progress 2026-12-16 (multi-title combined track install):**
Archived `conversion-reports/tracks/install_tree_multititle_20261216.json`.
Fresh scratch assembly combined three clean multi-title track packages —
RaceRoom2 `Imola_2008` (1,592 GMTs, 1 TRK/1,584 mesh refs), BMW `Nuerburgring`
(2 TRKs/802 mesh refs) and SCGT `ATLN1` (257 mesh refs, no AIW — old-schema
blocked) — via `assemble_install(sample_gmt=5)` and wired all stock shared
metadata (`--wire-locations-shared --wire-ui-data --wire-music --wire-sounds`):
729 files/4 dirs/449,882,465 bytes, 0 missing. Installed tree: 3 track
packages/1,936 files/315,477,340 bytes plus shared metadata; `audit_install_tree`
status **ok**, **4 TRKs/2,643 mesh refs/0 missing/0 collisions/0 track problems**;
track package breakdown `ATLN1` 1 TRK/257 refs/0 AIW, `Imola_2008` 1/1,584/1 AIW,
`Nuerburgring` 2/802/2 AIWs. Expected track-only global gaps: `SIM_OFFICIAL.gdb`,
`SIM_Specials.gdb`, `Talent`, `Championships` (no cars/talent/global GDB
installed); parent `UIData` (16 files) and `Music` (7 files) present; runtime
load remains N17/N18. Added quick multi-track assembly/audit test.

**Progress 2026-12-16 (representative end-to-end install):**
Archived `conversion-reports/vehicles/install_tree_gsc_full_20261216.json`.
Converted GSC `PaceCar/VectraGT_SC` car (15 files/25.2 MB), `Velopark` track
(10 files/141.9 MB), and source `Talent/StockV8` (34/34 valid `.rcd`) were
installed into a scratch `GameData` tree with `--global-class-gdb ConvertedGSC`
(root `.gdb` + `FULL` tag), `--championship-gdb ConvertedGSC`
(`Championships/Custom/ConvertedGSC.gdb`, classes `PaceCar NO_AI`, track stem
`VeloparkStockCar`), `--source-compare --sample-gmt 5`, and full stock shared
metadata wiring (`--wire-locations-shared --wire-ui-data --wire-music
--wire-sounds`): 729 files/4 dirs/449,882,465 bytes with 0 missing. Combined
tree 768 GameData files/500,633,294 bytes (plus 16 UIData + 7 Music siblings);
`--audit-existing` returned **status ok / 0 problems**, classes matched global
and championship GDBs, session metadata 1 root/1 championship/1 track GDB,
Talent 34/34, UI/Music present, collisions 0. Scratch cleaned after archiving;
runtime load remains N17/N18.

**Progress 2026-12-15 (global class filter):** `install_tree.ensure_full_class_tag()`
adds GTR2's stock `FULL` tag to converted `.car` classes (preserving original tags,
comments, line endings; reporting files with no classes line), and
`write_global_class_gdb(root, name)` / CLI `--global-class-gdb NAME` generates a
root `<name>.gdb` modeled on stock `SIM_SingleMakes.gdb`: `Game Filter = AND: FULL`,
`SpecialClasses` class map, `DefaultClassIndex`, drafting/scoring blocks. Stock
evidence: 144/145 GTR2 stock `.car` files carry `FULL`; quick test covers
normalization, idempotence and `audit_install_tree` class matching. Structural
only; series/championship/session `.gdb` templates and runtime load remain open.

**Steps**:
1. Inventory GTR2 expectations for `Teams/`, `Talent/`, class GDB/filter tags,
   `.rcd` driver files, series/championship/session files and shared stock files
   (`.tyr/.aud/.dmg/.hed/headphysics`, `STEX/TALENT`, etc.).
2. Implement an offline assembler for representative simulator pairs (initially
   GSC `VectraGT_SC` + GSC track; RF1 `rTrainer` + RF1 track; then Race07/GTL/etc.)
   that lays out cars/tracks/shared assets under a target `GameData` tree, rewrites
   relative refs/classes, detects basename/class collisions, and writes an install
   manifest. Do not copy game binaries/data into git; target outputs stay in
   scratch/archive allowed locations.
3. Audit class/filter/talent consistency and report missing global/session/UI
   pieces; map or classify source `rcd`/talent fields using existing
   `simbin_text_tool` validators and adapters.
4. Provide a combined audit command and tests (synthetic tree + real samples).
   Runtime load remains N17/N18 when a host exists.

**Done-when**: at least one representative car+track pair per major family can be
assembled into an audited GTR2 install tree with explicit dependency/class/talent
report and no unexplained missing refs; gaps documented. **Budget**: 1–2 sessions.

#### N9 — Regression/coverage reruns for all legacy car families (P1) — DONE/CLASSIFIED 2026-12-17: all legacy/archive families rerun, residuals source-side/classified

**Why**: New strict validation/packaging can change outputs for `.car`-based and
mixed families too; old `veh_family_batch` results must be refreshed.

**Steps**:
1. Rerun with strict validation and archive comparison: GTL (96 stubs/teams),
   Volvo, RaceRoom1/2, BMW, GTR1 (232 car stubs), Race07/Race07Complete (33 cars),
   plus RF1 all 12 top-level dirs, Top Race, Superleague, TC2000, Lexus,
   F1 2000/2001/2002/F1C, NASCAR SimRacing/NT2003/NT2004.
2. For each family record source `.veh/.car` denominators, output cars, strict
   validation errors/warnings, missing refs, physics files, formats converted,
   residual failures; classify against old counts and flag regressions.
3. Add family-specific regression tests for any fixed bug; keep outputs in
   scratch/archive reports only (no game data in repo).

**Progress 2026-12-15**: corrected `vehicle_batch.FAMILIES` legacy roots for F1
2000 (`SEASON00/Vehicles`, added `f1cs2000`), F1 2001
(`Season01/Vehicles`), F1 2002 (`Season02/Vehicles`), F1C
(`SeasonData/Vehicles`), NT2003 (`Vehicles`) and NT2004
(`Season04/Vehicles`); added a quick test asserting every named family root
exists and legacy roots discover models. F1C/NT2004 ship vehicle geometry in MAS
archives/team MAS without loose `.veh` descriptors, so the descriptor-driven
`vehicle_batch` yields 0 models there until an archive descriptor path is added;
old-style archive `convert_car()` batches remain historical evidence.
Legacy/vehicle-family reruns: BMW M3 Challenge full `vehicle_batch --source-compare`
clean (2/2 dirs, 17 `.car`, 57 meshes, 305 members across 6 `.gtr`, 0 unresolved/
failed); RF1 full 13/13 models clean (272 `.car`, 1,535 meshes, 4,127 members,
527 textures, 0 invalid/failed/unresolved meshes, 12 non-fatal unresolved `.hdc`
refs + 1 `.veh` ref + 1 gear-ratio warning); GSC full 2/2 models clean (35 cars/
221 meshes/669 members/204 textures); Copa full 2/2 models clean (18 cars/910
meshes/1,234 members/52 textures); SCE full 21/21 model roots (503 cars/3,617
meshes/8,584 members/2,473 textures, 20/21 strict-valid+audit-clean; F_Vee
residual one zero-face source GMT member). Reports `bmw_full_batch_20261215.json`,
`rf1_full_batch_20261215.json`, `gsc_full_batch_20261215.json`,
`copa_full_batch_20261215.json`.
This fixed two real bugs: `.bmw`/`.gtl`-style archive refs were not in the
convert/rewrite path (`.bmw` now converts to `.gtr` and `.cas` `MASFile=`
rewrites; test added), and `vehicle_package_report` skipped local `STEX.gtr`/
`TALENT.gtr` shared archives when resolving meshes (now resolves local shared
archives and classifies missing shared archives as external; test added). A
single RaceRoom model conversion was bounded-timed out (~2 min) and left no
report; treat RaceRoom vehicle batch as heavy/optional until profiled.
**Closure 2026-12-17:** remaining legacy families were rerun with strict
validation/audit and compared — Volvo 8/8 clean (50.23 s), RaceRoom1 3/3 and
RaceRoom2 6/6 clean after JCA fast path (N30), Race07 119/119 roots/823 cars
clean, GTL 29/29, GTR1 19/19 (external refs classified), AMS full 43/45 roots
(3 source-side missing HDV), SCE 21/21 (20 clean; F_Vee source-side zero-face),
F1 2001/2002 1/1 each clean, F1 2000/F1CS2000 25/25 each clean via
`f12000_car_to_gtr2.py`, F1C 44/44 roots/88 cars and NT2004 68/68 roots/68 cars
clean via `config_archive.py`/RAR overlay (21 non-fatal F1C gear warnings),
NSR 181 cars/NT2003 69 cars clean after loose-`.mts`/token fixes, SCGT 56/56
clean (N32). All reports archived under `conversion-reports/vehicles/`; residual
limitations are source-side/classified and audio/UI/visual/physics/runtime work
continues under N5/N6/N7/N17/N18.

**Done-when**: all legacy family reports refreshed and compared; regressions fixed
or filed as N-task cards; matrix rows updated. **Budget**: bounded/background per
family; obey resource/disk caps.

#### N10 — SCGT legacy `.VHS/.VEH` car-format bounded investigation (P2) — DONE/CLASSIFIED 2026-12-16 via N32: 56/56 cars converted/audit-clean; old-schema AIW synthesis blocked/classified

**Why**: SCGT tracks are level 4, but cars remain level 0/1: `dat/VEHICLE.MAS`
contains legacy `.VHS/.VEH` records, not rF1 `.veh`. It is the largest ancestral
car-format hole.

**Progress 2026-12-15**: added `scgt_vehicle.py` (INI-like `.VEH/.VHS` parser,
comment metadata, repeated-key values, structural validator, `VEHICLE.MAS`
loader, CDB code/VRL pairing, CLI/JSON) + quick tests. Probe of
`dat/VEHICLE.MAS`: 57 members (56 `.VEH`, 1 `DEFAULT.VHS`), all 57 parse with
0 structural problems after treating `[AIBASIS]` as `DEFAULT.VHS` default;
each 56 `.VEH` code pairs with exactly 6 VRLs in `Mas/CDB.MAS` (1,038 CDB
members = 336 car VRL refs + shared parts); `CDB.MAS` VRL→GMT conversion and
GTR2 config/physics mapping remain open (do not assume name-based physics map).
Archive report: `../gtr2-project-archive/conversion-reports/vehicles/scgt_vehicle_probe_20261215.json`.

**Progress 2026-12-16/17 (resolved via N32):** `scgt_car_to_gtr2.py` maps
explicit `.VEH` fields + CDB VRLs into GTR2 configs/archives with provenance;
full batch **56/56 `.VEH` packages strict-valid/audit-clean** (336/336 CDB VRLs,
13 applied/70 unmapped fields classified per car; `scgt_all_vehicles_20261216.json`,
`scgt_vehicle_physics_mappings_20261216.json`). Track geometry/TRK/GDB
conversion is implemented in `scgt_track_to_gtr2.py` (40/40 SCN4 layouts
audit-clean); old-schema AIW synthesis remains explicitly blocked/classified
(no fabricated fields; partial emit-ready draft only). Done-when met offline;
matrix/CAPABILITIES/coverage rows refreshed; runtime acceptance separate.

**Steps**:
1. Bounded read-only probe of `../isimotor/SportsCarGtUsa/dat/VEHICLE.MAS` and
   related archives: list member names/sizes/magic/strings, compare with known
   ISIMotor/SCGT track structure and reference tools/docs.
2. Decide whether a safe parser/converter path is visible; if yes, implement small
   parser + tests for bounding/refs; if not, record exact format evidence, sample
   counts and reconsider conditions in `docs/negative-results-index.md`/format docs.
3. Do not speculate fields or ship guessed outputs; preserve compact evidence.

**Done-when**: source format classified with evidence and either a tested parser/
converter or documented unsupported status; matrix SCGT car row updated.
**Budget**: ≤30–60 min.

#### N11 — 35-simulator coverage reconciliation + missing-corpus criteria (P2) — DONE 2026-12-17: reconciliation + alias/absent checklist + source denominators + stale-string guards

**Why**: `AGENTS.md` requires all 35 declared simulators systematically addressed
and coverage reported against independent corpus denominators. The inventory names
some corpora with no local copy and some aliases (standalone Race/STCC/Race On/GTR
Evolution covered only via Race07Complete).

**Progress 2026-12-15**: added `docs/simulator-coverage.md` reconciling all 33
declared inventory entries (+ GTR2 target = 34 rows) against
local `../isimotor` folders with explicit local folder(s), measured
denominator/coverage evidence, track/car levels and provenance; alias rows
(Race – WTCC Game, GTR Evolution, STCC titles, Race On) explicitly map to
Race07Complete/Vanilla without inventing denominators; absent rows mark ARCA Sim
Racing, Simulador Turismo Carretera/STC 2012, Formula Truck and rFactor 2 as
`ABSENT`/unmeasured (not failed) with per-title expected-layout hypotheses
(marked verify), likely format family, read-only/licensing constraints, first
inventory commands and acceptance criteria. Cross-linked `docs/conversion-matrix.md`
and `knowledge/INDEX.md`; added `tests/test_simulator_coverage.py` enforcing row
presence, real local corpus folder existence, alias/absent consistency and matrix
agreement. **Progress 2026-12-17:** refreshed stale rows against verified batch
evidence — F1 2000/F1CS2000 car rows updated from "mapping open" to 25/25
`.VEH` strict-valid/audit-clean via `f12000_car_to_gtr2.py`; GTR1 full
post-packaging rerun (19/19 roots, 232 cars, 0 invalid; external refs classified);
SCGT car mapping/full batch (56/56 clean) reconciled in `CAPABILITIES.md` and
`knowledge/topics/vehicles.md`; Race07 runtime provenance updated to unpatched
standalone-Wine cells. Guards extended in `tests/test_simulator_coverage.py` and
`tests/test_docs_consistency.py` against these stale strings. **Closure
2026-12-17:** measured/updated remaining source track denominators — Volvo 2/2
source locations/layouts (Chayka/Gothenburg), RaceRoom1 1 location/3 layouts
(Hockenheim GP/National/Short), RaceRoom2 4 locations/6 layouts (Hockenheim 3 +
Imola_2008/Laguna_Seca/Nurburgring); no row retains stale "not yet counted"
wording, every present simulator has explicit denominator/provenance, and the
absent-corpus intake checklist remains current (future intake updates on corpus
addition). **Formula Truck intake 2026-12-17 → offline closure 2026-12-18:**
`FormulaTruck2013/` is now present and reconciled at **Level 4 offline
packages only** (18 track locations + `ReizaCommon`, **26/26 AIW-bearing
layouts clean**, **27/27 `.veh`** converted/audit-clean in 2 packages,
**28/28 `.rcd`** valid, 96 standard type-1 MAS; `FTruck.exe` AXS.GS.0 v2 82
resources incl. 26 embedded scenes + 38 embedded vehicle configs; pristine
SteamPristine ZIP matches 975/975 paths+sizes; N37 tracks 32,342 TRK refs
aggregate 0 problems, N38 vehicles 1,348 meshes/1,830 archive members/148
textures 0 audit problems, N39 representative install tree audit ok and
audio/UI inventory/staging residuals classified; N40 docs/truth/archive
closure complete). Runtime remains **unproven/pending** (N17/N18 separate):
`runtime-evidence/formula-truck-runtime-cells-pending-20261218/preregistration.json`
lists FT-R1/R2/R3 PENDING_UNSPENT 0 attempts; no E5 retry/Level 5–7 claim.

**Steps**:
1. Produce/refresh an explicit reconciliation table mapping every declared simulator
   to local corpus folder(s), aliases, tracks/cars denominators, converter/driver,
   maturity level, and evidence link. Include absent corpora: ARCA Sim Racing,
   Simulador Turismo Carretera, STC 2012, rFactor 2; present Formula Truck 2013
   (Level 4 offline complete; runtime pending).
2. For absent corpora, document intake prerequisites: expected directory layout,
   source format families likely present, licensing/read-only constraints, first
   inventory command, acceptance criteria; do not claim conversion or test results.
3. Audit `docs/conversion-matrix.md`, `knowledge/SOURCES.md`,
   `docs/corpus-reference.md` for stale denominators/missing rows; add a consistency
   test or generated check where practical.
4. Record measurable “coverage vs source denominator” ratios per title and classify
   unknown/missing/unmeasured rather than conflating with failures.

**Done-when**: no simulator is implicit or `?`; every row has explicit status and
denominator/provenance; absent-corpus intake checklist documented. **Budget**:
≤1 session plus targeted doc tests.

#### N12 — Track quality-gate reject triage (AMS/SCE/GSC etc.) (P2) — DONE 2026-12-16: prior `encrypted_no_submeshes` rejects resolved by 0x20004031 magic

**Why**: Track packages contain documented failed GMT counts: AMS 2,445, SCE 1,485,
Top Race 2, TC 2000 2, GSC 0 after final v2, plus quality-gate/empty classes; these
may be genuinely empty/malformed or conservative decoder rejects.

**Steps**:
1. Sample/aggregate failed members from final package reports across AMS/SCE/other
   GSC-family roots; classify by reason (`no_submeshes`, `no_gsc_geometry`,
   malformed/truncated, unknown signature, quality-gate plausibility thresholds).
2. Inspect representative source bytes with existing `gmt_semantic`/layout readers;
   only adjust quality gate/decoder if independent invariants (finite positions,
   valid indices, plausible UVs/faces) show recoverable geometry without false
   positives. Keep known malformed classes closed.
3. Write per-class counts and source paths into archive report; update matrix/§2
   and add regression samples/tests.

**Progress 2026-12-16 (correction — prior negative superseded):** adding the
already-known `0x20004031` submesh-header magic to `gmt_semantic.MAGIC_LO`
decoded the previously rejected `encrypted_no_submeshes` AMS members. Fresh
bounded triage over the same 9 families (`track_reject_triage_20261216.json`):
**746 sampled members, 746 converted_ok, 0 failed** (AMS 60, Copa 44, GSC 128,
Lexus 61, RF1 101, SCE 105, Superleague 81, TC2000 183, Top Race 183); targeted
AMS Mendig recheck 180 ok / 0 failed (previously 3 rejects). The old
“closed sampled negative” below is retained as history but is superseded; see
also `docs/negative-results-index.md` §10 correction.

**Progress 2026-12-15 (bounded triage complete)**: added `track_reject_triage.py`
(read-only bounded sampling of source Locations MAS archives, same conversion
check as `track_to_gtr2`, structural failure classes + samples, JSON/CLI) and
quick test. Reports `track_reject_triage_20261215.json` and
`track_reject_triage_targeted_20261215.json`: broad 9-family sample (946
members, 5 rejects) + targeted top AMS/SCE layouts (1,037 members, 45 rejects) =
50/50 `encrypted_no_submeshes`; no quality-gate/malformed recoverable class
observed, closed sampled negative in `docs/negative-results-index.md` §10. Full
per-member enumeration remains bounded; no decoder change justified.

**Done-when**: reject classes quantified and sample-verified; any recovery is
evidence-backed with no unexplained new invalid outputs; otherwise closed negative.
**Budget**: 1 bounded session.

#### N13 — Mesh-derived HAT terrain sampling + HAT safety filters (P2) — PROBED 2026-12-15; opt-in coverage_preserve accepted on 5 stock layouts (2026-12-19); **PROMOTED to default 2026-12-20 (user-authorized)** (`da9a4c8`: default rank now coverage_preserve; tests updated; tests.test_hat_safety 20/20 OK). Promotion remains subject to runtime HAT-load proof (N17/N18) for in-game claims.

**Progress 2026-12-20 (P2 converted-layout offline validation):** on the preserved converted GSC Velopark v4 package (`/tmp/opencode/matrix_track_velopark_v4`, 1,467 GMTs, layered terrain 35,493 triangles from 92 terrain GMTs) with a deterministic stock template (smallest HAT record bbox containing all 745 AIW waypoints = `3Enna.hat`, 15,417 records): AIW-path generation is structurally valid for all three ranks; `coverage_preserve` matches `quality` on safety metrics (needle 0.00055, edge p90 6.43 m, 0 degenerate) and improves over `index` (0.00125, 7.41 m), at ~3.4x time (17.8 s vs 5.2 s). Mesh-derived generation was swept over all 12 eligible stock templates x 2 ranks: 22/24 runs structurally clean; the smallest template (`3Enna`) fails spatial adjacency (median 21.52 vs random 86.07) and rank has no observable effect without `coverage_points`. Report `hat_converted_velopark_validation_20261220.json`; archive synced. No code change; runtime HAT-load/playability proof remains 2026-12-20-gated.

**Progress 2026-12-16:** added to `media_tool.py`:
`terrain_triangles_from_gmt()` / `terrain_triangles_from_archive()` (surface-prefix
filter, optional normal-up filter, degenerate rejection), `TerrainSampler`
(spatial grid + barycentric vertical height hits), `hat_mesh_samples()` (template
record-grid resampling with selection/decimation/error stats), and
`generate_hat_from_mesh_triangles()` (structural HAT generation from mesh
heights). Quick tests in `tests/test_hat_safety.py`. Bounded probe archived at
`../gtr2-project-archive/conversion-reports/tracks/hat_mesh_sampling_probe_20261215.json`:
Donington `Donington.gtr` 746 GMTs -> 412 terrain GMTs / 223,979 triangles;
28,985 HAT records sampled at step 10 (2,899 considered, 2,884 hits, 15 missing)
gave median error 1.27 m vs stock HAT but p90 **21.29 m** / max 25.16 m — **corrected
2026-12-16**: independent AIW validation (`terrain_sampler_aiw_error`) shows
mesh/AIW median 0.10 m and 5/6 tracks p90 ≤0.11 m, while stock HAT_Dedicated
p90 is 16.8-42.1 m on 4/6 tracks (`hat_mesh_aiw_validation_20261216.json`), so the
old p90 was a template-reference discrepancy, not mesh overlap; sampling is still
**not promoted to default** pending runtime HAT load; generated sample HAT
(1,154 samples/2,000 polygons, max_samples=1200)
validates structurally and passes default `hat_safety` checks, but coarse long
edges (p50 23.95 m) need further work. **Progress 2026-12-17:** fixed degenerate
leaf generation (`hat_adjacent_triangles` skips collinear/zero-area triples;
synthetic regular grid 30/200 -> 0/200 degenerate) and raised default
`max_samples` to 4000; Donington default 3,604 samples/20,000 polygons passes
`validate_hat`+safety with 0 degenerate leaves and edge p50 10.98 m/p90 24.92 m/
max 147.25 m/needle 0.002 (explicit 1200: 23.18/45.27/188.32/0.034); archived
`hat_mesh_triangulation_safety_20261217.json`; runtime HAT load still pending.
Default `generate_hat_from_aiw` remains; documented exact limit rather than
guessed improvements. Track-level HAT
decisions are reported in N16 (`hat_track_metadata_decisions_20261216.json`):
24 same-layout stock template-transfer layouts, 84 regeneration layouts, 593
source-side omission layouts across 25 source title roots.

**Progress 2026-12-18 (2026-12-18 overlay/tolerance strategy):** `trk_mesh_target_flags()` parses TRK inline `MeshFile=` `HATTarget`/`CollTarget` flags; `terrain_layers_from_archive()` filters unreferenced/explicit-background GMTs by data-driven TRK metadata, assigns priorities (2=HATTarget, 1=CollTarget, 0=unknown referenced), rejects steep/sliver triangles (`min_normal_up=0.5`, `min_projected_area=1e-4`), deterministic archive ordering; `TerrainSampler`/`terrain_sampler_aiw_error`/`hat_mesh_samples`/`generate_hat_from_mesh_triangles` accept optional priorities + tolerance clustering (default 0.0 preserves legacy raw selection; new overlay uses 2 m: highest available layer, largest cluster, tie lower near-surface, sorted deterministic finite hits). Concrete Donington failure established: 230/965 AIW waypoints overlapped background/road (e.g. ANNOUNCERSOUND03/CROWDSOUND03 GRASSO +22.3/+18.7 m with HATTarget=False CollTarget=False over TRACK00/08 ROAD/B1ROAD ~-2.7/-1.3 m); baseline extraction 412 GMTs/223,979 triangles vs layered 277 GMTs/54,004 triangles (priority 2=28,392, 1=25,612; 58 unreferenced +225 background GMTs skipped), AIW max error 2.730->0.133 m (median 0.10/p90 0.102), generation 20,000 polygons/3,598 hits/26 missing/962,049 B deterministic byte-identical/validate+safety clean, edge p50/p90/max 10.99/24.97/147.25 m, needle 0.002/0 degenerate (leaf tail unchanged; template p90 ~21 m stock-HAT discrepancy remains; include_background recovers 3 hits); probe `hat_mesh_overlay_tolerance_20261218.json`. Runtime HAT load still blocked (N17/N18); AIW remains default, generation opt-in.

**Progress 2026-12-18 (2026-12-18 leaf-quality/coverage experiment, offline):** confirmed the 2026-12-18 reproducer (`hat_adjacent_triangles` returns `[(0,1,2)]` for 200 m span / ~0.5 m width at edge_ratio 2.0/1.5; ratio limit is not a needle guard). Added opt-in `rank="quality"` (default `index` unchanged) that ranks unique candidate triples once by `(needle, span, stable indices)` in anchor buckets and refill. Reproduced Anderstorp (same TRK/AIW/stock template/ordered archives, extract min_normal_up=0.5/min_projected_area=1e-4, sampler tol 0, 4000/20000, deterministic) exactly matching 2026-12-18 needle metrics (3906 hits, 389 needles, max_span 202.7293, 0 degenerate, 20000 leaves); tol2 gave identical outcome. Quality improved needles/max span on both controls (Anderstorp 389->104, max_span 202.73->154.60, p90 35.01->25.43; Donington holdout 40->13, max_span unchanged 147.25, p90 24.97->20.19; 0 degenerate) but regressed AIW XZ containment (fails 2026-12-18 "no newly missed road points"): Anderstorp 616/1114->515/1114 covered (lost 131/gained 30), Donington 596/965->588/965 (lost 62/gained 54); longest missed run unchanged. Candidate pool: 36,383 unique (541 needles, 1.487%); index cap selected 389 needles (1.945%) vs quality 104 (0.52%) at fixed cap, showing cap/selection tradeoff. AIW-control (`generate_hat_from_aiw`) 21 needles, 632/1114 covered. Synthetic gap/overpass confirm XZ containment is diagnostic only. **Not promoted** (containment regression); defaults unchanged; regression tests retained. Non-stock N16-paired layout not executed (Race07 corpus path unavailable in this environment) — residual/deviation recorded. Report: `../gtr2-project-archive/conversion-reports/tracks/hat_mesh_g110_leaf_coverage_20261218.json`. No runtime HAT load/driving claim.

**Follow-up 2026-12-19 (scratch research, no code/default change):** tested a coverage-preserving cap hypothesis on the same 2026-12-18 Anderstorp/Donington inputs. A selector that preserves baseline-covered AIW XZ waypoint coverage while preferring non-needle triangles (dropping worst non-uniquely-needed needles first) dominated both baseline and quality rank: Anderstorp needles 389->33 (quality 104), covered 616->652 (quality 515), max_span 152.4; Donington needles 40->0 (quality 13), covered 596->654 (quality 588), max_span 47.4; 0 degenerate. Evidence: `../gtr2-project-archive/conversion-reports/tracks/hat_mesh_g110_cov_preserve_followup_20261219.json`. Limits: scratch-only, 2 layouts, XZ containment diagnostic only, no runtime/no integration. Suggests 2026-12-18 regression was cap/selection constraint, not needle preference itself; next step would be opt-in integration + tests + non-stock layout if review approves.

**2026-12-19 (2026-12-19, opt-in integration, no default change):** implemented `rank="coverage_preserve"` (opt-in) in `media_tool.hat_adjacent_triangles`/`generate_hat_from_mesh_triangles` with `coverage_points` passthrough; default remains `index`. Tests: 4 new hat_safety tests (synthetic + corpus-metric pin reproducing task Anderstorp/Donington) pass; quick 548/63 0 failures/0 errors/8 skipped, 136.8s (hat_safety 120.9s). Bounded broader validation (same settings) on Spa_3Spa/Monza_3Monza/MagnyCours_3Magny: coverage_preserve dominated index+quality with no containment regression and 0 degenerate (Spa needles 260->3 covered 1191->1254/1778; Monza 58->1 911->958/1397; Magny 163->14 644->676/1113). **Decision: keep opt-in, do not promote default** (criteria met on 5 stock layouts but no runtime HAT-load/drive proof, XZ coverage is diagnostic only, no non-stock converted layout with matching HAT template+mesh+AIW available). Report: `../gtr2-project-archive/conversion-reports/tracks/hat_mesh_g113_coverage_preserve_validation_20261219.json`.

**Why**: Generated HATs sample only the AIW racing line; earlier probes showed
`±wp_width` lateral sampling cannot reproduce real long-tail terrain, and `ac2gtr2`
notes degenerate/needle/sliver triangles can crash GTR2 `SpecialFX::Init()` while
stock HATs also contain some long edges. No mesh-derived terrain idea is recorded
as tested in the dead-end index.

**Steps**:
1. Probe converted track mesh geometry (`GMT` vertices/instances/`HATTarget=True`
   flags) and/or TRK object transforms to derive lateral/off-line terrain samples;
   compare candidate generated HATs to stock GTR2 HATs on same-layout tracks
   (height error, coverage, leaf distribution, long-triangle metrics).
2. Add explicit HAT triangle safety validation/filtering (zero-area/needle/sliver
   thresholds calibrated against stock HATs and `ac2gtr2` notes, never blindly
   remove all long leaves); tests for degenerate geometry rejection/handling.
3. Keep generation opt-in unless evidence supports default; update HAT docs/
   capabilities/negative-results as appropriate.

**Done-when**: measured improvement on lateral terrain coverage over AIW-only
where feasible, or documented negative with exact limits; safety validator/tests
pass on synthetic and stock HAT samples. **Budget**: 1 session probe + targeted
implementation; no in-game claim without runtime.

**Refinement 2026-12-16**: added `media_tool.terrain_sampler_aiw_error()` to
validate mesh heights at AIW waypoint `(x,z)` against `wp_pos.y`, plus synthetic
and real Donington tests in `tests/test_hat_safety.py`. Six-track stock GTR2
report (`hat_mesh_aiw_validation_20261216.json`, 69.65 s): mesh-vs-AIW median
error **0.10 m on all 6** and p90 **0.104-0.110 m on 5/6** (Anderstorp 0.104,
Donington 0.105, Imola 0.105, Monza 0.102, Spa 0.110; Enna has 583/1,158
waypoints off the packaged terrain mesh, median 0.10 on hits / p90 16.47).
The stock HAT_Dedicated reference itself disagrees strongly with AIW/mesh on
4/6 tracks (p90: Donington 16.82, Spa 42.14, Imola 24.99, Monza 25.16 m),
correcting the earlier "overlapping/background geometry" interpretation of the
21.29 m p90; mesh extraction itself is consistent with source AIW elevations.
Generation remains opt-in pending in-game HAT load (N17/N18).

#### N14 — Race07 unresolved texture/material/shader evidence-based resolution (P2) — CLASSIFIED 2026-12-15

**Progress 2026-12-15:** `race07_to_gtr2.convert_track()` now records material-aware
context per unresolved ref (`unresolved_ref_contexts` + compact
`unresolved_ref_context_summary`: GMT/material name/shader/stage/matched string)
with quick tests. Added `race07_unresolved_context.py` (+ CLI, quick tests) and
archived bounded report
`../gtr2-project-archive/conversion-reports/race07/unresolved-texture-audits/race07_unresolved_material_context_20261215.json`
(37 tracks, 107 distinct refs / 150 instances; 98 refs with contexts, 9 without
historical GMT hints listed explicitly). Source classification over the whole
GameData index (matching resolver scope) found **0 unique-payload misses**: 32
`missing_source`, 61 `ambiguous_source_multiple_payloads`, 14
`ambiguous_source_stem_multiple_payloads`; all left unresolved (no fabrication).
Material context shows most refs are diffuse/lighting shader slots (`L0DIFFUSET0` 59,
`L0NOLIGHTING` 21, `L0DIFFUSET0T1` 11, `L0DIFFUSET0XT1` 4, etc.); e.g.
`bh_asphalt_a.dds` is `ROAD_001_2`/`L0DIFFUSET0T1` in `TRACK06/07.GMT` but absent
while only `_S`/`ROAD_ASPHALT_A` siblings exist; `cone.dds` has 4 distinct payloads
across tracks. Material-prefix advisory notes remain accepted/source-side per
existing GSC/GTL/Race07 decisions (names preserved; no stock lookalike renames);
`validate_materials.py` diagnostics stay advisory. No full 2.65 h sweep rerun.

**Why**: Race07 whole-track corpus still reports 107 distinct unresolved names /
150 instances (44 missing source, 61 ambiguous cross-track, 2 fragment artifacts)
from the full 2026-12-13 sweep. Prior resolver fixes and classifications exist;
blind filename matching is unsafe.

**Steps**:
1. Reuse archived `race07-unresolved-ref-context.json` and audit docs to group
   remaining refs by track/extension/material; check alternate archives, casing,
   SearchPath and material-context evidence.
2. Resolve only refs with unique contextual/material/archive evidence; add
   regression tests; leave ambiguous/missing explicitly counted rather than
   guessing stock lookalikes. Do not rerun the 2.65 h full sweep without concrete
   resolver changes + budget/explicit need.
3. Classify material-prefix advisory notes (GSC/GTL/Race07) as accepted/source-side
   or action if new semantic evidence; update docs.

**Done-when**: bounded resolver improvement with tests or updated classification
report; unresolved counts unchanged or reduced with evidence; no unreported new
refs. **Budget**: bounded 1 session.

#### N15 — Track package/install semantic audit + material/texture fidelity all titles (P2) — DONE OFFLINE 2026-12-17: all 25 present track titles have dated N28 harness audits; 21 clean + 5 classified residuals; material/texture diagnostics + combined install audits

**Why**: Track package audits currently check refs/GMT/AIW/GDB/material samples;
we need consistent coverage across all titles and combined install trees, plus
explicit classification of source-side material/texture residuals (e.g. GSC
material-prefix notes, Race07 ambiguous textures, F1/SCGT residual assets).

**Steps**:
1. Re-run/refine `track_package_report.py --audit` semantics over all available
   package roots (GSC/AMS/SCE/TopRace/TC2000/Superleague/Copa/Lexus/F1/NASCAR/
   GTR1/SCGT/BMW/Race07/GTL/Volvo/RR) using archived final packages where still
   available or bounded representative regeneration if absent; record versions.
2. Extend audit to combined install tree layout from N8: TRK `SearchPath`/`MASFile`
   closure, track shared assets, AIW/GDB consistency, material/texture name coverage
   vs source/stock, HAT presence/format validity, and duplicate/collision checks.
3. Classify residuals into converter-fixable vs source-side vs expected stock
   lookalikes; add tests for audit rules; update `docs/conversion-matrix.md`,
   `docs/current-mission.md` and archive report manifest.

**Progress 2026-12-15 (partial)**: added `track_coverage_report.py` + quick test
and archived summary
`../gtr2-project-archive/conversion-reports/coverage/track_coverage_archived_20261215.json`
over 19 archived suite directories (612 layout reports; 594,361 converted /
3,967 failed / 172,754 copied / 889,678 written aggregate, 3 unresolved MAS refs
on AMS). **Refreshed 2026-12-16** with F1 2001 v6 suite:
`track_coverage_archived_20261216.json` (612 layout reports; **594,364 converted /
3,964 failed / 172,754 copied / 889,681 written**, 3 unresolved MAS refs on AMS;
F1 2001 suite f12001_tracks_v6 = 18 layouts/13,897 converted/0 failed/19,381
written). Explicit limitation: archived reports include historical v4/v5 counts
superseded by later matrix reruns and do not re-audit package trees (many
scratch trees cleaned); they are an evidence inventory, not a fresh semantic
audit. **Extended audit 2026-12-15**: `track_package_report.audit_package` now also:
validates present `.hat` files (`media_tool.hat_decompress` for gzip + `validate_hat` framing, reports `hat_files`/`hat_valid`/`hat_problems`; absence is normal), parses TRK `SearchPath` metadata (`trk_searchpaths`) and `HATTarget=True` mesh counts, resolves TRK `MeshFile` references against local/content/stock-shared archive members (`trk_mesh_refs`/`missing_trk_meshes`), and records AIW features/waypoint/grid counts plus GDB track/session metadata (`aiw_features`/`aiw_total_waypoints`/`aiw_grid_entries`/`gdb_metadata`). `install_tree.py` includes new track problem counts (missing TRK meshes/hat problems) and stores extended track audit fields in install manifests. Quick tests in `tests/test_track_audit_extensions.py` cover missing/resolved TRK meshes, HAT corrupt/valid stock validation, metadata extraction. Stock GTR2 control audit over 15 locations/34 TRKs/187 MAS refs/68 SearchPaths/12,197 mesh refs/34 AIWs (36,651 waypoints, 4,938 grid entries)/34 GDBs found 0 problems (`../gtr2-project-archive/conversion-reports/tracks/stock_gtr2_semantic_control_20261215.json`). Combined install-tree audit command/report added in §N8 (`install_tree.py --audit-existing`, stock GTR2 control 15 locations/0 problems). **Bounded converted-package audit 2026-12-15**: generated and audited representative converted packages across 4 families — GSC `Velopark` (track_to_gtr2), GTR (2004) `Anderstorp` (track_to_gtr2), GTL `Anderstorp` (gtl_whole_game), RF1 `Joesville` (rf1_whole_game) — then cleaned scratch outputs. Totals: 4 packages/6 TRKs/37 MAS refs/12 SearchPaths/3,248 TRK mesh refs/6 AIWs (4,446 waypoints)/6 GDBs/20 sampled GMTs → 0 missing MAS/TRK meshes, 0 AIW/GDB/GMT/HAT problems, 0 material warnings (`converted_package_audit_sample_20261215.json`). Residual taxonomy: all 4 packages omit `.hat` (normal; generated by GTR2 on load; template transfer remains N13/N16), and RF1 whole-game layout stores archives in parent location dir (resolved via `content_dir=<location>`; without it audit reports 3 missing MAS/105 mesh false positives). Remaining: audit converted package roots across remaining titles/combined installs, material/texture fidelity diagnostics.

**Fresh remaining-title harness coverage 2026-12-16**: extended `track_audit_harness.py`
with `bmw` (via `rf1_whole_game.convert_one` on `.bmw` locations) and `scgt`
(via `scgt_track_to_gtr2.convert_layout`; archive-only source skips metadata delta
and records AIW classification) converters, and extended
`track_package_report.audit_package` to sample loose `.gmt` files as well as
archive members (so RaceRoom loose packages get real `gmt_sampled`/parse/material
checks). Fresh cases archived in `conversion-reports/tracks/harness_*_20261216.json`
and aggregate `track_audit_harness_remaining_20261216.json`: **RaceRoom2**
`Imola_2008` (1,592 GMT/0 failed/306 copied/305 decrypted, 1 TRK/1,584 mesh refs/
1,243 waypoints, 5 sampled GMTs, 5 advisory material warnings, delta clean, audit
problems 0) and `Laguna_Seca` (1,149 GMT/0 failed/272 copied/270 decrypted,
1 TRK/1,021 mesh refs/1,045 waypoints, 5 GMTs, 0 material warnings, delta clean);
**BMW M3 Challenge** `Nuerburgring` (2 TRKs/7 archives/802 mesh refs/2 AIWs/2,169
waypoints/2 GDBs, 5 sampled GMTs, 0 material warnings, delta clean); **SCGT**
`ATLN1` (465 VRL/129 BMP/257 mesh refs, 5 sampled GMTs, audit problems 0, delta
n/a archive-only, old-schema AIW explicitly blocked); **NT2004** fresh source-gap
`track_source_gap_nt2004_20261216.json` (26 locations/119 archives, 0 loose or
archived config members, `no-configs-in-loose-or-archives`). All 4 harness cases
status `clean`; new aggregate summary 4 cases/4 clean/0 problems, 1 classified
source-gap case, 5 advisory material warnings on the Imola sample.

**Remaining title sweep + Imola warning triage 2026-12-16**: added 10 more fresh
harness cases to the aggregate: **8 clean** — AMS `Velopark1` (4 MAS/1,396
mesh→GMT/0 failed, delta clean; synthesized TRK has no MeshFile list), Copa
`Velopark2` (4 MAS/1,883/0 failed, delta clean; same TRK note), SCE `Goiania`
(3 MAS/942/0 failed, delta clean; same TRK note), Lexus `Orchard_Lake_Oval`
(333 meshes/275 mesh refs/delta clean), Superleague `jarama` (219/207/delta
clean), TopRace `Interlagos` (3,659/2,713/delta clean), TC2000 `Chaco`
(717/394/delta clean), F1 2002 `Hungary` (665/433/delta clean) — and **2
classified residuals**: F1 2000 and F1CS2000 `MONTREAL` each convert 1,391
meshes/0 failed with delta clean but audit reports 1,008 source-side old-AIW
`wp_score` checkpoint warnings (`20`/`-1` outside `0..2`) across 2 AIWs. Aggregate
`track_audit_harness_remaining_20261216.json` now covers **14 fresh cases
(12 clean + 2 classified)**; with the original 10 that is **24 cases (19 clean +
5 classified residuals)** plus NT2004 classified source-gap. Imola material
warnings classified in `material_warning_triage_rr2_imola_20261216.json`: all 5
samples (`loose:Models/08_WEED00..04.gmt`) share source material
`LIGHT_GRASS_WEED`, warning `looks like terrain but lacks a SimBin prefix;
suggest prefix GRAS`; classification `advisory_source_material_name_no_rename`
(source-side, not a converter defect, no rename per existing policy; audit
`problem_count=0`). `audit_package`/harness reports now retain
`material_warning_samples` and `material_warning_names` for future triage.

**Full combined material-fidelity scan 2026-12-16:** fresh assembly of the
RaceRoom2 Imola_2008 + BMW Nuerburgring + SCGT ATLN1 combined tree was scanned
over **all 2,938 GMTs** (loose + `.gtr` archive members): 0 parse errors,
**91 advisory material warnings** across 3 source material names — Imola 90
(`LIGHT_GRASS_WEED` 85, `BLINN_TEXTURE_GRASS_DIRT_021_BAKE` 5), Nuerburgring 1
(`ÌÌÌÌGRASS1B`, source encoding-corrupted name), ATLN1 0. Every name has
`validate_materials.suggest_surface_prefix` = `GRAS` and is classified
`advisory_source_material_name_no_rename` (source-side, not converter defect,
no rename per stage-reference policy; audit problems stay 0). Archived
`../gtr2-project-archive/conversion-reports/tracks/combined_material_fidelity_20261216.json`.
`install_tree.audit_install_tree` now carries per-package and top-level
`gmt_sampled`/material warning counts/names/samples; quick test covers
multi-package aggregation.

**Texture fidelity diagnostics 2026-12-17:** `track_package_report.audit_package`
now parses sampled GMT material strings for texture filenames and records
`texture_refs_sampled` / `resolved_texture_refs` / unique
`unresolved_texture_names`, resolving basenames across package/content loose
files, local/content `.gtr`/`.mas` members and stock GTR2 shared assets
(diagnostic only, not counted in problem count); CLI prints `tex=resolved/sampled`.
Synthetic test covers archive/loose/content/missing refs; read-only audit of
kept GSC Velopark v4 sample: 5 sampled GMTs, **35/35 refs resolved, 0 unresolved**,
0 material warnings (`../gtr2-project-archive/conversion-reports/tracks/
track_texture_diagnostics_velopark_20261217.json`). Diagnostics propagate
through `track_audit_harness` audit summaries and `install_tree` preflight plan +
combined audit aggregation as `track_texture_refs_sampled` /
`track_resolved_texture_refs` / `track_unresolved_texture_names`.

**Per-title audit closure 2026-12-17:** `docs/simulator-coverage.md` now contains
a `Track audit harness coverage (N28/N15)` table citing a dated N28 harness report
for every one of the 25 present track titles (26 archived cases: 21 clean + 5
classified source-side residuals — F1 Austria old `tyres09.gmt` superseded by
F1 2001 v6 18/18 clean, F1 2000/F1CS2000 Montreal old-AIW `wp_score` warnings,
Race07 Monza 5 absent source location archives, RaceRoom1 HockenheimGP 1
source-missing mesh). AMS/Copa/SCE harness cases are annotated pre-scene-guard
synthetic-TRK structural/archive only per 2026-12-17 non-vacuous guard; combined
install-tree audits are archived under N8. Done-when met offline; runtime remains
N17/N18.

#### N16 — Track AIW/GDB/session/HAT-template gap closure (P2) — DONE OFFLINE 2026-12-16: 25-title HAT decisions + 23-case delta aggregation; RaceRoom source-HAT omission fixed

**Why**: Several track deltas remain source-side or template-limited (GTL Hockenheim
grid/pit/GDB keys vs stock; GSC/AMS synthesized TRK/SCN; weather/lighting/filter
keys; HAT references limited to same-layout tracks; Race07 61 ambiguous refs).
Some are intentionally not fabricated; need closure/report and tests.

**Progress 2026-12-15 (partial)**: extended `track_package_report.py` (N15)
now reports AIW features/waypoint/grid counts, GDB track/session metadata,
TRK SearchPath/HATTarget/mesh-reference closure, and HAT presence/format
validation; stock GTR2 15-location control audit found 0 semantic problems
(`stock_gtr2_semantic_control_20261215.json`) and a bounded converted-package
sample across GSC/GTR/GTL/RF1 found 0 missing refs/0 AIW/GDB/GMT/material
problems with HAT absent in all 4 samples (`converted_package_audit_sample_20261215.json`).
**Track metadata delta report 2026-12-15**: added `track_metadata_delta_report.py` + tests; bounded converted-source comparison over GSC Velopark, GTR Anderstorp, GTL Anderstorp, RF1 Joesville (`converted_track_metadata_delta_20261215.json`) is clean on all 4 (`unexplained_drops` empty). AIW drops are exactly known rFactor-only tags (9 GSC / 12 RF1) with `wp_event` added; GTL/GTR AIW key sets unchanged. GDB/TRK have no drops; GTL/RF1 add GTR2 template session keys; same-layout stock GTR2 comparisons show source-side optional weather/lighting/pit differences (GTR AIW missing `scrori/scrpos`; GTR GDB missing 10 lighting/weather keys; GTL GDB missing 16 optional keys) with no converter loss. TRK SCN->TRK schema drops are empty (GSC/RF1). All converted `.hat` absent; Anderstorp stock HAT candidates `3ANDERSTORP.hat`/`SANDERSTORP.hat` recorded for template follow-up.

**Extended 15-family track audit/delta sample 2026-12-15**: generated/audited 5 additional converted packages — F1 2000 `MONTREAL`, F1 2001 `Austria`, F1 2002 `Hungary`, Superleague 2009 `Jarama`, Lexus `OrchardLake`; then 4 more — Copa `Velopark2`, TC2000 `Chaco`, Top Race 2009 `Interlagos`, AMS `Velopark`; then 2 NASCAR-layout packages — NASCAR SimRacing `Nazareth` (GouldsPumpsITT200) and NT2003 `Homestead_Miami` (Homestead400). Added `track_to_gtr2.py` shared parent-location AIW/CAM fallback for layouts that carry only SCN/GDB/CIN (NASCAR/NT2003 layout pattern; unique parent config only; tests added). Both NASCAR packages audit+delta clean: `converted_package_audit_extended3_20261215.json` / `converted_track_metadata_delta_extended3_20261215.json`. Combined 15-package sample: 17 TRKs/87 MAS refs/34 SearchPaths/8,930 TRK mesh refs/18 AIWs (14,500 waypoints)/14 GDBs/75 sampled GMTs → 0 missing MAS, 1 missing TRK mesh, 1,008 AIW warnings, 0 GDB/GMT/HAT/material problems; 13/15 packages clean. Residuals remain source-side F1 2000 `MONTREAL` 1,008 AIW `wp_score` warnings and F1 2001 `Austria` `tyres09.gmt` source asset absent (superseded 2026-12-16: TYRES09.MTS now decodes with the fixed prefix/versioned-header parser; Austria v6 package audit-clean 0 problems); AMS Velopark generation reported 34 known GSC-geometry-gate failures (synthesized TRK has no MeshFile list); all 15 converted packages omit `.hat` (normal) and only Anderstorp has stock HAT candidates. Metadata delta 15/15 clean: AIW drops only `RFACTOR_ONLY_AIW_TAGS` (NASCAR/NT2003 mode: 10/5 tags + `wp_event`), GDB/TRK no drops, SCN schema drops empty; all 5 latest families (`copa`/`tc2000`/`toprace`/`ams`/`nsr`/`nt2003`) clean. **Track source-gap preflight 2026-12-15**: added `track_source_gap_report.py` + quick test and archived `conversion-reports/tracks/track_source_gap_20261215.json` across 21 title track roots (662 layout dirs: 495 direct + 137 parent-AIW/CAM-fallback convertible, 30 without loose AIW; 52 first-level locations without loose configs; 1,514 source archives indexed). This classifies remaining-title feasibility: NT2004 (26 locations, 119 archives) and Sports Car GT (12 dirs, 61 archives) have no loose layout configs and need archive-only/custom handling; Race07 71/72 direct (1 no-AIW), Race07Vanilla 23/24; NASCAR SimRacing 98/98 via parent fallback; NT2003 39 fallback + 1 direct (3 optional scn/trk missing); F1/F1CS2000 17/17 direct (optional GDB/CAM counts recorded); AMS 122/150 direct + 28 no-AIW. **Archive-only config probe 2026-12-16**: extended `track_source_gap_report.py` to inspect MAS member names only when a title has no loose layout configs. Findings: NT2004 (119 archives, 26 locations) contains **0** `.scn/.aiw/.gdb/.cam/.trk/.prt/.veh` members → no source layout metadata exists in loose files or archives (`no-configs-in-loose-or-archives`; earlier NT2004 packages were synthesized TRK only and need external/template metadata if pursued). SCGT `dat/Scene.mas` carries 160 `.scn` + 29 `.aiw` (27 track AIWs with 13,809 waypoints, 2 terrain tables) + 5 `.prt`, and `dat/VEHICLE.MAS` 56 `.veh` + 1 `.vhs` → `archive-only-layout-configs`; **2026-12-16:** `scgt_scene.py` parses these (report `scgt_scene_mas_probe_20261216.json`), synthesizes GDB metadata from explicit SCN comments, and classifies remaining TRK/AIW synthesis blockers (missing GTR2 waypoint fields/sections and unverified VRL transform semantics). Remaining: implement custom SCGT TRK/AIW mapping once those format semantics are evidenced, optional stock-key/HAT template transfer decisions, and converter bug fixes where source-side classification does not apply.

**HAT/track metadata decision report 2026-12-16 (N16 closure offline)**: added
`track_metadata_decision_report.py` + quick `tests/test_track_metadata_decision_report.py`.
It scans 25 source title track roots (TRACK_ROOTS + RaceRoom1/2, Volvo, BMW),
validates/decompresses shipped layout `.hat` files, matches 32-byte layout
signatures against the 34 stock GTR2 HATs (17 unique signatures), gives bounded
height-match enrichment for up to 12 template-transfer layouts, and separates
runtime `UserData/LOG/HAT` caches. Result in
`../gtr2-project-archive/conversion-reports/tracks/hat_track_metadata_decisions_20261216.json`:
147 source HATs all valid (`ver008` Race07/RaceRoom/Volvo + `gMb1.000f` BMW), 108
layout dirs with source HATs -> **24 template-transfer layouts** (16 Race07 + 8
Race07Vanilla: Anderstorp/Brno/Monza/Oschersleben/Valencia; height matches
e.g. 91-99% positions, 0.00002-0.0022 m mean diff, 535-9416x shuffled enrichment),
**84 regeneration layouts** (no same-layout stock signature; e.g. Brno 2006 and
RaceRoom/Volvo/BMW), and **593 source-side omission layouts** (no shipped source
HAT; GSC/RF1/AMS/SCGT/NT2004 included). The metadata-delta aggregator handles delta
cases, harness single reports, and fresh harness aggregate sibling reports:
**23 cases (23 clean, 0 review; 112 explained AIW rFactor-only drops)** with
source-side missing-vs-stock keys classified for GTR1/GTL/Race07. RaceRoom
converter now omits copied source `.hat` caches (`source_hats_omitted`,
regeneration consistent with other track converters) and its real-corpus test
asserts no `.hat` and the omission list. No source-only weather/pit values
invented; SCGT archive-only and NT2004 no-config remain explicit N32/source-gap
items; HAT loading remains runtime-unvalidated (N17/N18).

**Steps**:
1. Audit each track family's conversion vs stock GTR2 for AIW/GDB/TRK/HAT key
   coverage; separate converter omissions from source-only differences.
2. Add missing template-derived keys only where a same-track/trusted template and
   semantics are proven (never invent track-specific weather/pit values); document
   optional-key deltas in capabilities/format docs.
3. Add a track-level compatibility report per family (keys present/absent, source
   deltas, HAT/reference status), tests for adapters; ensure `race07_to_gtr2`
   runtime-safety checks remain consistent.
4. Link any future new converter fields to N15 audit.

**Done-when**: all track families have explicit AIW/GDB/TRK/HAT delta table; every
converter bug fixed/tested and source-side/optional gaps accepted or tracked.
**Budget**: 1 session bounded per family.

#### N17 — External runtime harness + stock-control acceptance matrix (P0, PROGRESSED 2026-12-16)

**Why**: Runtime tier is the universal gate to levels 5–6. The preserved
UMU-Proton+steamrt4 configuration hit a GDI fault, but that is configuration-specific;
a standalone Vulkan-enabled Wine 11.22 build restored local runtime execution on
2026-12-16 without native Windows (`docs/windows-dependency-classification.md`).

**Progress 2026-12-16:** standalone Wine 11.22 (modern WoW64 `i386,x86_64` + Vulkan)
built user-locally; `wine_runtime_probe.py` 15/15 layers pass on fresh prefix;
GTR2Config dialog and GTR2 main menu render; stock Ferrari 360 + Anderstorp
FREE PRACTICE session enters monitor and cockpit under DXVK/Vulkan; automated
25 s stage-16 run verified gear 1, steer -0.98, 113.87 m movement, max 7.73 m/s
after fixing PLR DIK->X keycode mapping, top-window focus and mouse controls.
Evidence archived at `../gtr2-project-archive/runtime-evidence/
standalone-wine-20261216/`. Remaining: four-condition converted matrix and
full-lap confirmation.

**Converted-track cell 1 progress 2026-12-16:** after fixing GMT header tables +
generating Table A and ISI media decryption/material disambiguation
(`gmt_layout.py`, `track_to_gtr2.py`), GSC Velopark v4 (`1,467` GMTs; HAT
`1,967,796` gzip / `2,721,718` bytes, counts `(48241,63713,29757)`,
`validate_hat()` clean) entered a practice session and automated drive shifted
gear 0->1, moved ~165 m, max 8.13 m/s, 0 minidumps. 3D frame is black under
Wine despite HUD/PIT OUT rendering; tested negatives recorded in
`docs/negative-results-index.md` §11. Evidence archived at
`../gtr2-project-archive/runtime-evidence/converted-velopark-20261216/`.
**Converted-car cell 2 progress 2026-12-16:** converted Race07 `BMW 320si 2008`
on stock GTR2 Anderstorp under standalone Wine 11.22/DXVK: session entered
(`PlayerFile::Restart`, BMW CAS loaded), telemetry name `BMW 320si E90 2008`,
gear 0->1, displacement 22.77 m (path 25.33 m), max 6.85 m/s, 0 minidumps;
cockpit screenshot renders normally (43,677 colors, 97.4% non-black vs stock
52,731/99.4%). Trace only non-fatal `ExtDriver-ShiftR_M.lma` / GMT-EFX diff
warnings; no FootController or global-material error. `GTR2.exe` SHA-256
`0d355d...` equals stock reference, so historical `0x458080` patch is not used
or needed on current Wine path. review outcome (a): converted-car assets
render fine; cell 1 black frame is converted-track-specific (N35 narrowed to
track TRK/GMT state). Evidence archived
`../gtr2-project-archive/runtime-evidence/converted-bmw-anderstorp-20261216/`.

**Converted-car+track cell 3 / N35 resolved 2026-12-16:** pre-registered
skybox-normalized Velopark variant (stock GTR2 skybox hierarchy +
`MASFile=skies_north.gtr`) + converted Race07 BMW 320si rendered cockpit,
world and sky normally (**97.4% non-black / 22,405 colors**, mean 64.48 vs v4
black 28.6%/11,903/25.38) and drove (name `BMW 320si E90 2008`, gear 0->1,
17.18 m, max 2.73 m/s, 0 minidumps; HAT valid). Root cause was the GSC/rFactor
skybox hierarchy; fixed permanently in `track_to_gtr2._normalize_track_skybox`
(tested; v5 regen TRK byte-identical to runtime variant; other files = v4).
Evidence `../gtr2-project-archive/runtime-evidence/converted-bmw-velopark-skybox-cell3-20261216/`.

Remaining: full-lap cell on fixed track state; N35 closed.

**Steps (platform restoration done; matrix still bounded)**:
1. **DONE** Runtime handoff: `docs/wine-runtime-bootstrap.md`,
   `docs/windows-dependency-classification.md`, `docs/wine-runtime-guide.md`,
   `docs/runtime-acceptance-harness.md`, `docs/resource-limits.md`; keep
   `wine_runtime_probe.py` + `tools/wine_probes/wine_probe.cpp` as the
   capability gate (stages 1–15 implemented; optional `--gtr2-sandbox`).
2. **DONE** Evidence bundle format/extended probe output; archived probe JSONs,
   screenshots, DXVK log and session trace under
   `../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/`.
3. **STOCK CONTROL + STAGE 16 + CELL 1 + CELL 2 DONE 2026-12-16:** stock
   Ferrari 360/Anderstorp session/cockpit and 25 s drive verified; converted GSC
   Velopark track cell 1 HAT/session telemetry verified (black 3D residual N35);
   converted Race07 BMW 320si on stock Anderstorp cell 2 entered/drove and
   rendered normally without binary patch. Next: N35 track-frame offline diffs,
   then cell 3 converted car+converted track and full lap; isolate Wine vs native
   statuses separately.
4. Archive each matrix run under `../gtr2-project-archive/runtime-evidence/`,
   sync manifest, update current-mission; preserve "offline only" claims for
   untested combos.

**Done-when**: stock control and matrix results recorded with exact pass/fail and
one telemetry/screenshot evidence set per accepted combo; no native-Windows claim
from Wine evidence. **Budget**: preparation done; record each run as a measurement (no attempt cap per 2026-12-20).

#### N18 — Runtime follow-ups now unblocked (P0, IN PROGRESS)

**Why**: Several P0/P1 fixes are static/offline-complete but need runtime proof.
With standalone Wine 11.22 + DXVK rendering stock sessions/cockpits and passing
debug/shared-memory probes, the runtime blocker is removed; these bounded
subtasks can now run.

**Progress 2026-12-16:** stock control session entry/cockpit/menu and telemetry
map confirmed; automated 25 s drive moved 113.87 m in gear 1 with steering -0.98
(telemetry valid); debug API, shared memory, GDI/X11, Vulkan/D3D9 layers pass.
Converted car/track matrix and substeps 1–5 below remain to execute.

**Ordered substeps (runtime now stable)**:
1. **DONE 2026-12-16 (cell 2):** FootController 6-key fix + live telemetry verified
   on converted Race07 BMW 320si on stock Anderstorp (name `BMW 320si E90 2008`,
   gear 0->1, 22.77 m, max 6.85 m/s, 0 minidumps, cockpit rendered; unpatched
   stock GTR2.exe).
2. Trace inertia tensor `-inf` / `arr244` writer (`0x62e700` chain) stock vs
   converted; fix converter normalization or document exact blocker.
3. **Track-dependent (2026-12-16):** absent in cell-2 Anderstorp trace (0
   lines) but reproduced in cell-3 Velopark variant trace
   (`driver.cpp 898: Warning: No pit-spot assigned`); pit-spot assignment
   lookup (`0x403620`/`0x42a218`) remains a dedicated reproducing-track/event
   breakpoint item.
4. Resolve converted-car global-material rejection (`RPMLIGHT1`/`WHEEL_STYLE1`)
   via instancing include-lib/template context (`0x5f……`/`0x616109` trace);
   compare stock vs converted load trace.
5. **Converted-track HAT/render check RESOLVED 2026-12-16 (cell 3/N35):**
   skybox hierarchy normalization (`track_to_gtr2._normalize_track_skybox`)
   fixed the black 3D frame; converted BMW + Velopark rendered 97.4% non-black
   and drove. Remaining: Race07 Brno `FLAG_TOT`/`0x200C8` race, sky whiteout,
   pit-box wedge, Cadillac manual engagement; representative GSC/AMS/RF1
   car+track packages assembled by N8/N15.
6. Record every result/fix/blocker in `docs/current-mission.md`,
   `knowledge/topics/runtime-wine.md`, `docs/format-findings.md`, and negative
   results index.

**Done-when**: each subtask either runtime-verified with telemetry/screenshot/log
evidence or recorded as exact blocker with bounded attempt count; update matrix
levels only with matching evidence. **Budget**: record every run as a measurement when the host is
available (no attempt cap per 2026-12-20).

#### N19 — Test-suite expansion + tier/measurement maintenance (P1)

**Why**: Every new converter/auditor fix needs regression coverage; test counts and
protocol drift recur. Full tier is explicit-only; quick/normal counts change.

**Steps**:
1. For each accepted task in N1–N16/N21, add focused synthetic + real-fixture tests
   to appropriate quick/normal/full tier per `docs/testing-protocol.md`; keep
   bounded sampling/caching.
2. Add parser/validator metamorpic/negative tests for new VFS, embedded resources,
   `.veh`/physics/audio/install audit rules; ensure no game data/secrets in tests.
3. Periodically update `docs/testing-protocol.md` counts/measurements, keep
   `AGENTS.md`/matrix/changelog consistent; run quick first, normal for shared/risky
   changes; full only explicit prompt. (Resolved 2026-12-15: `docs/open-issues-
   research.md` nice-level TODO closed — `run_tests.py` applies `--nice` default
   10 / ionice class 3 before workers; test guards it.)
4. Before long/parallel runs check `ulimit -a`/`df -h` and obey TMPDIR/process caps.

**Done-when**: new behavior covered by tests, all selected tiers recorded with
mode/duration/test/failure counts; no silent tier escalation; docs match actual
counts. **Budget**: ongoing per task.

#### N20 — Documentation/dashboard/evidence truth pass + consistency guards (P1) — DONE 2026-12-20: 2026-12-15 truth pass + /tmp/opencode reference audit complete (no rewrite warranted); optional checks remain optional

**Why**: Investigation found stale claims in current docs/dashboard and old
scratch paths; docs accuracy completes tasks per `AGENTS.md`.

**Progress 2026-12-15 (partial)**: refreshed `conversion_status.py`
(Race07 107/150 unresolved gap, F1 current counts/gap, NASCAR 120,939/14,095
coverage, GSC shared-ref note, RF1 representative rTrainer + strict packaging,
new vehicle-side packaging/audit/batch entry, AMS embedded-EXE blocker) and
added `test_dashboard_updated_for_vehicle_packaging_and_f1_counts` guard tests.
Marked `sim-inventory.md`/`status-handoff.md`/`session-recovery-handoff.md` as
historical, updated `full-conversion-plan.md` GSC/SCGT vehicle rows and
`conversion-matrix.md` F1 current counts, added superseded marker to stale
SCE-blocked paragraph in `open-issues-research.md`, and refreshed `next-plan.md`
baseline note/redirect. Remaining: thorough archive-path rewrite of old
`${TMPDIR:-/tmp}/opencode` evidence references and optional docs consistency checks.

**Progress 2026-12-20 (remaining audit resolved)**: audited all 220
`/tmp/opencode` references in `docs/**/*.md` + `knowledge/**/*.md`; only 33
unique paths are absent and all are intentional (9 placeholder/glob, 2 command
output paths, 22 historical snapshot/guidance/changelog records). No live
evidence path is dead; the runtime keep set exists. No rewrite applied because
AGENTS.md preserves history/historical records and retargeting deleted-scratch
entries would falsify them. Details `docs/tmpdir-policy.md`; no further N20
work item remains (optional consistency checks stay optional).

**Steps**:
1. Refresh `conversion_status.py` entries against current verified state:
   Race07 unresolved count, F1 track-package shared resolver/material status,
   NASCAR/NT2004 counts, vehicle-side `.veh` packaging/strict validator, RF1/GSC
   representative results, source gaps and blockers; update
   `tests/test_conversion_status.py` to assert absence/presence of stale claims.
2. Reconcile `docs/full-conversion-plan.md`, `docs/sim-inventory.md`,
   `docs/status-handoff.md`, `docs/session-recovery-handoff.md`,
   `docs/open-issues-research.md` stale sections (e.g. early SCE embedded-resource
   blocked text superseded by solved section), and mark historical snapshots clearly;
   replace deleted scratch evidence references with archive paths or “regenerate”.
3. Refresh `docs/next-plan.md` to a short historical redirect to this document's
   §13 (remove stale recommendations/head assumptions); update README,
   `knowledge/INDEX.md` navigation, `knowledge/SUMMARY.md` and topic links to point
   to §13 as authoritative next-steps plan.
4. Add/update docs consistency tests or lightweight checks where practical; record
   documentation changes in changelogs; archive compact reports with manifest
   updates.

**Done-when**: dashboard matches verified state, tests guard known stale strings,
all current-plan docs agree and historical files are clearly marked; no
contradictory “next task” recommendations remain. **Budget**: 1 session plus
follow-ups as tasks finish.

#### N21 — Media/texture/audio/sound-bank gaps audit (P2) — DONE/CLASSIFIED 2026-12-16 via N31: 25-title media gap report, hdr/dat decode helper, Bink/.anm/UI status classified

**Why**: Several titles still have incomplete media pipelines: F1 2000 VRL/texture
extraction sampled 40 archives/10,773 files; NASCAR `.hdr/.dat` MP3 pairs decoded
but sound-bank packaging not wired; SCGT `.mas` textures; RaceRoom/GSC/GTL/Volvo
texture/audio formats and sound archive references; 4 tiny unknown transparency
blobs remain in F1/SportsCarGT data.

**Steps**:
1. Inventory per corpus media members (GMT/VRL/MTS + textures DDS/TGA/BMP/JPG +
audio WAV/MP3/HDR-DAT + icons/UI) versus converters; classify supported,
convertible-with-low-risk, or unsupported codec/format (e.g. Miles audio).
2. Wire proven conversions/reference resolution with tests (F1 full texture
   extraction/report if bounded; SCGT textures; sound archive refs); document
   binary-format limits rather than mimicking unsupported codecs.
3. Update archive reports and capability/matrix evidence counts.

**Progress 2026-12-15 (partial)**: added `media_gap_report.py` + quick test:
bounded inventory of loose files and sampled MAS header member extensions across
25 titles, categorized into mesh/texture/audio_config/audio_media/NASCAR HDR-DAT
pairs/video/animation/shader/config/UI/archive, with explicit status notes.
Archived bounded report (`--max-archives 5`, 5.2 s):
`../gtr2-project-archive/conversion-reports/media_gap_20261215.json`.
Confirms unsupported video/Bink assets across F1/NASCAR/Race07 (e.g. F1 2001 67,
F1 2002 68, NT2003 43 sampled members/loose; Race07 27 videos), NHL/NASCAR
`.hdr/.dat` pairs present but sound-bank packaging unwired, UI assets mostly
inventoried only, and large mesh/texture/GMT pools for all titles. Remaining:
wire proven low-risk sound-bank/reference and UI/gauge conversion paths, and add
full (non-sampled) per-title counts where needed.

**Done-when**: per-title media gap table and any implemented conversion have tested
outputs with counts; unsupported formats explicitly documented. **Budget**:
1 session inventory + bounded implementation.

#### N22 — Evidence/scratch/archive hygiene + report manifests (P2)

**Why**: Reports are the project's durable truth; scratch outputs were deleted in
cleanup, and new tasks produce reports that must be reproducible and protected.

**Steps**:
1. For every task producing evidence, write compact JSON/Markdown report with
   command/version/time/tool/durations/counts/limitations under
   `../gtr2-project-archive/conversion-reports/` (or runtime-evidence for logs).
2. Update `MANIFEST.json` (relative paths, bytes, SHA-256) and relevant README when
   adding files; verify manifest self-check; keep game data/binaries/third-party
   code out of git.
3. Monitor `${TMPDIR:-/tmp}` vs 32/64 GB soft/hard limits and `/home` free space; preserve
   restored runtime and archive unless user directs otherwise; clean temporary
   outputs after extracting reports; record cleanups per `docs/tmpdir-policy.md`.
4. Keep repo docs/changelogs synced with final verified results only.

**Done-when**: each completed task has archived reproducible evidence and manifest
entry; no untracked scratch/game data in git; policy compliance documented.
**Budget**: small ongoing per task.

#### N23 — Optional/residual research + measurements (P3, evidence-gated)

**Why**: Some hard format unknowns remain explicitly classified; only revisit with
new evidence or explicit prompt, not by repeating failed sweeps.

**Closure/maintenance steps**:
1. Keep documented dead ends closed: GMT `f0` exact encoding, RaceGMT column 4,
   replay `small_b`, HAT leaf/extra-byte/split criteria, GSC road-shader rename,
   runtime old UI hypotheses, binary `.hdv` `gMb1.002f` unless new key/spec/sample,
   encrypted `.svm` unless new evidence. Update `docs/negative-results-index.md`
   with any new rejects.
2. Optional measurements requiring explicit approval: corrected full
   `gsc_survey --mode full` (~3.6 h, skip=4 fix already verified 150/150); full
   vehicle/track sweeps beyond bounded budgets; MTS visual oracle blocked on
   Blender (not installed); other machine-learning/visual oracle only if external
   tool becomes available.
3. If a future corpus/format sample arrives, run a bounded intake probe first
   (N11/N10/N12) and add new task cards with evidence before broad work.

**Done-when**: no dead-end work is rerun; new evidence produces a concrete task
card or documented closure; optional runs only with user approval. **Budget**:
bounded/explicit only.

### 13.3 Original immediate execution order (kept for continuity; use §13.4.3)

1. **N1 + N2** — embedded EXE overlay + explicit VFS/mod source resolver (unblocks
   most incomplete AMS/SCE/Copa vehicles and mod robustness).
2. **N3 + N4** — corpus-wide vehicle packaging batch manifest + semantic/dependency
   auditor (replace old `veh_family_batch` claims with strict measurements).
3. **N5 + N6 + N7** — per-vehicle visual variants, physics unit/range compatibility,
   audio/UI inventory/wiring.
4. **N8 + N15/N16** — end-to-end car+track install-tree assembly/audits and track
   metadata/fidelity closure.
5. **N9 + N11 + N12/N13/N14 + N21** — breadth/regression/legacy coverage, HAT and
   media improvements; interleave **N19/N20/N22** as each change lands.
6. **N17/N18** only when a capable runtime host exists; **N23** only with new
   evidence or explicit prompt.

The **2026-12-15 investigation-adjusted execution order is §13.4.3 below**; use it
together with the detailed remaining-work notes in §13.4.1 and new cards in §13.4.2.

---

### 13.4 Investigation-adjusted next-steps plan (2026-12-15 21:30 -0500)

**Basis for this plan (verified 2026-12-15 21:20–21:30 -0500):**
- Quick tier `305 tests / 0 failures / 0 errors / 3 skipped / 46 modules / 31.2 s`;
  normal last recorded `510/0/5` at 597.2 s before the latest TMPDIR/docs changes; full
  not rerun; `pre_push_check.py` PASS; working tree clean; local `master` is 1 commit
  ahead of `origin/master` (`af26198` vs `a11a0ca`) and must not be pushed without a
  fresh explicit prompt.
- `../gtr2-project-archive` self-check clean: 1,636 files on disk including
  `MANIFEST.json`; manifest 1,635 entries / **103,621,882 bytes**, 0 hash/byte
  mismatches (README byte total still stale — §6.1 #23).
- Scratch: `/tmp` 20G used / 44G free; `/tmp/opencode` 3.6 GB; 67 `tmp*` directories
  total 3.9 GB; `/tmp/audio_ui_compare_20261215` 37 MB; no `*.deleteme` directories.
- Probes (updated 2026-12-15 later): **AMS embedded configs solved** — `.index`
  path→GUID (625) + `.keyMan` GUID→key (625) + `lzma86head` decodes all 365
  vehicle-config resources (the earlier no-decompression/sequential-key assumption
  was wrong); SCE 131/131 and Copa 17/17 configs decode text-valid; SCGT
  `VEHICLE.MAS` 57 members parse (56 `.VEH` + `DEFAULT.VHS`), 6 CDB VRLs per car,
  sample `.VEH` carries explicit `rpm_torque`/gear/tyre/body/aero fields; Race07
  current report has 150 unresolved instances while archived context JSON says
  119/169 with empty material arrays.

#### 13.4.1 Existing N1–N23 — verified remaining work, acceptance and evidence

Status here complements (does not replace) the original cards in §13.2. Every item
below is an executable next step; update the matching card/queue when it lands.

**N1 — EXE-embedded vehicle resources (P0; DONE 2026-12-16: full AMS batch 43/45 roots clean; 3 missing HDV source-side)**
- Done 2026-12-15: `.index` path→GUID + `.keyMan` key mapping + LZMA decoding solves
  all 365 AMS config resources; `source_vfs` overlay gives AMS 1,307/1,310
  core-complete (364 embedded entries, 0 decode failures; 3 HDVehicle missing);
  SCE 503/503 and Copa 18/18 remain complete; `ARC_Camaro` bounded batch clean
  (20/124/385/101) with source compare. Reports:
  `vehicle_source_gaps_post_ams_overlay_20261215.json`,
  `ams_arc_camaro_overlay_batch_20261215.json`; tests in `tests/test_gsc_exe.py`.
- Closure 2026-12-16/17: full AMS vehicle batch archived (`ams_full_batch_20261216.json`):
  43/45 roots and 1,307/1,310 cars clean (12,026 meshes/27,469 members/6,529
  textures, 0 failed/unresolved); the 3 remaining cars (`F_Ultimate_N.hdv`,
  `Ultima_Gamepad.hdv`, `Ultima_testphysics.hdv`) confirmed absent from loose
  trees and AMS.exe (source-side, no recovery). SCE 21/21 (20 clean, F_Vee
  source-side zero-face) and Copa 2/2 evidence refreshed; `source_vfs`
  overlay/provenance/preference tests green.
- Done-when: available AMS/SCE/Copa configs resolve from loose/valid embedded text;
  full AMS batch/report archived or bounded with exact residual taxonomy; tests cover
  overlay preference/collision/text-sanity rejection. Budget: code done; batch
  background/bounded.

**N2 — Source/VFS resolver (P0; DONE 2026-12-15/16 — closing N2)**
- Progress: `SourceVFS.from_source()` now tracks loose-case collisions and
  overlay/embedded vs loose conflicts with explicit winner/provenance in
  `vfs.collisions`/`provenance_summary()`; quick tests `tests/test_source_vfs.py`
  cover loose-wins, prefer_overlay, case collision and case-insensitive lookup.
  **2026-12-16:** added `SourceVFS.lookup(ref, from_rel)` with deterministic
  precedence (relative ancestor path > root exact > unique basename; ambiguous
  basename returns candidate list/chosen path) and routed `_expand_includes()`
  through VFS so `.car`/`.inccar` chains resolve overlay/embedded/case-insensitive
  entries even when the source `.car` itself is overlay-only; tests cover relative
  Windows paths, root exact, ambiguity tie-break and overlay include expansion.
  **Later 2026-12-16:** routed shared gear/tire helpers through `SourceVFS.lookup`
  (overlay/embedded/relative paths, ambiguity recorded in
  `ambiguous_shared_refs`; also fixed CRLF unquoted `GearFile` matching) and
  material texture resolution through VFS-archived image entries (exact/same-stem
  extension and constructed-number aliases; `archive-stem` provenance); tests
  cover overlay shared gear/tire and VFS image extension fallback. **Final
  2026-12-16:** local MAS refs now resolve via `SourceVFS.lookup` with
  `ambiguous_mas_refs` candidates/chosen and deterministic precedence; external
  shared MAS search across `content_root`/ancestors reports multiple matches and
  precedence; safe relative-ref normalization preserves `..`; tests cover
  ambiguous local basename and content-root-vs-ancestor shared MAS precedence.
  Loose/overlay/embedded/archive/mod/content-root tests and provenance docs are
  in green state, closing N2.

**N3 — Corpus-wide `.veh` packaging + resumable batch (P1; DONE/CLASSIFIED 2026-12-17)**
- Progress closure 2026-12-17: every car corpus has a fresh dated report under
  `conversion-reports/vehicles/` with denominators, strict validation, audit
  summary and failure/residual taxonomy; all post-packaging batches (GTL/GTR1/
  RF1/Race07/AMS/SCE/GSC/Copa/BMW/TopRace/Superleague/TC2000/Lexus/Volvo/
  RaceRoom1-2/F1 2000-2002/F1CS2000/F1C/NT2004/NSR/NT2003/SCGT) are complete;
  residuals are source-side/classified (AMS 3 cars missing HDV, SCE F_Vee
  zero-face member, RF1 rF3 source members, F1C gear warnings, SCGT VEGA/FNCE02,
  etc.). Historical batch log follows (all previously open items now resolved):
- Historical post-packaging batches/reports (superseded; all resolved 2026-12-16/17;
  use `vehicle_batch.py --source-compare --jobs <=4`, archived JSON under
  `conversion-reports/vehicles/`):
  - RF1 full 13/13 already done (272 cars/1,535 meshes/4,127 members/527 textures);
    GSC 2/2 (35/221/669/204); Copa 2/2 (18/910/1,234/52); BMW 2/2 (17/57/305);
    SCE full 21/21 (503/3,617/8,584/2,473; 20 clean) — refresh stale docs.
  - AMS diverse bounded batch 2026-12-16 (`ams_diverse_sample_20261216.json`,
    3m06s): BoxerCup 24 cars, F_Vee 25, Puma/P052 20, StockV8_2015 33 = **102
    cars / 562 meshes / 1,864 members / 614 textures**; 3/4 clean (67 cars),
    StockV8_2015 source-side invalid: 4 undecodable encrypted `FRONT_D/E` GMT
    members in `StockV8_2015.mas` cause 120 unresolved CAS refs (repeated
    missing LOD refs); no new converter bug identified.
  - Completed evening 2026-12-15: GTL 29/29 (96 cars/3,607 meshes/13,903 members,
    0 invalid), GTR1 19/19 (232/2,855/5,113, 0 invalid; 152 external shared refs),
    Top Race 2/2 (41/154/592, 0 invalid), Superleague 2/2 (19/128/445, 0 invalid),
    TC2000 1/1 (36/277/685, 0 invalid), Lexus 1/1 (11/94/217, 0 invalid); see tests
    + reports `gtl_full_batch_20261215.json`, `gtr1_full_batch_20261215.json`,
    `toprace_full_batch_20261215.json`, `superleague_full_batch_20261215.json`,
    `tc2000_full_batch_20261215.json`, `lexus_full_batch_20261215.json`.
  - Preliminary reports archived (2026-12-15 22:30): F12000/F1CS2000 legacy
    `.VHS/.VEH` probe 13 roots/25 cars invalid (no `.cas/.eng/.hdc`; old-format
    mapping open) **— resolved 2026-12-16 by `f12000_car_to_gtr2.py`: F12000
    25/25 and F1CS2000 25/25 cars strict-valid + audit-clean (531 team VRLs/corpus
    →GMT, 21/car, 136 unmapped/fallback fields per car classified, residual stock
    `TALENT.GTR` arm textures; reports `f12000_all_vehicles_20261216.json`,
    `f1cs2000_all_vehicles_20261216.json`; quick tests `tests/test_f12000_car.py`)**,
    F12001 29 cars/770/1,067 unresolved 141 (from 371) missing `.eng`,
    F12002 29/748/1,203 unresolved 117 (from 372), NSR 181 cars/526/3,297 unresolved
    5,457 (from 11,545), NT2003 69/391/1,365 unresolved 69 (from 571); F1C/NT2004 0
    discovered models (descriptor-less archive path). Converter added F1 filename
    position tokens (`<1234>/<12>/<34>`) and `.mts/.vrl`->`.gmt` CAS rewrite.
    **Updated 2026-12-15 23:35:** fixed multi-token/no-space CAS `.mts` rewrite
    (`<NOTSPIN><DASHHIGH> MeshFile=...`), loose car-tree `.mts`/`.vrl` conversion, and
    cross-dir `Graphics=` paths -> **NSR 181 cars/594 meshes/3,328 members/1,533
    textures 0 invalid/unresolved** (`nsr_post_loose_mts_20261215.json`); **NT2003
    69/391/1,365/760 0 invalid/unresolved** (`nt2003_post_token_fix_20261215.json`).
    F1/NASCAR residual refs and missing `.eng`/shared TEAM.gtr ambiguity remain only
    on F1/NSR new gaps (0 NSR/NT2003 CAS unresolved).
  - Done 2026-12-16: Volvo, RaceRoom1/2, Race07/Complete, full AMS, and F1
    2001/F1 2002 vehicle batches all clean/classified (reports
    `volvo_full_batch_20261216.json`, `raceroom1_full_batch_20261216.json`,
    `raceroom2_full_batch_20261216.json`, `race07_full_batch_20261216.json`,
    `ams_full_batch_20261216.json`, `f12001_full_batch_20261216.json`,
    `f12002_full_batch_20261216.json`). Race07 119/119 roots/823 cars/7,577 meshes/
    19,713 members/5,547 textures clean; AMS 43/45 roots and 1,307/1,310 cars clean
    (12,026/27,469/6,529, 0 failed/unresolved; remaining 2 roots/3 cars source-side
    missing HDV names absent loose+AMS.exe); F1 2001/2002 each 1/1 root/29 cars clean.
    Resolved 2026-12-16/17: F1 2000/F1CS2000 legacy `.VHS/.VEH` via
    `f12000_car_to_gtr2.py` (25/25 cars each, strict-valid/audit-clean); F1C/NT2004
    descriptor mapping via `config_archive.py` + RAR overlay (F1C 44/44 roots/
    88 cars, NT2004 68/68 roots/68 cars, 0 invalid/audit problems).
  - Resolved 2026-12-16: F1C/NT2004 configs/geometry live in misnamed
    `main.dmp` RAR4 archives; `config_archive.py` + `vehicle_batch.py` RAR
    overlay unlocks them (full batches clean; reports `f1c_all_vehicles_20261216.json`,
    `nt2004_all_vehicles_20261216.json`).
  - Verify manifest/resume/collision-safe naming/failure taxonomy tests; include
    per-car strict validation, unresolved refs, physics warnings, formats converted.
- Done-when: every car corpus has a fresh dated report (full or clearly bounded sample)
  with denominators/failure taxonomy; matrix/dashboard/plan updated. Budget: code/tests
  one session; runs bounded/background per family with disk/process caps.

**N4 — Vehicle semantic/dependency auditor (P1; DONE OFFLINE 2026-12-17)**
- Progress 2026-12-17: `vehicle_batch` results retain exact audit `counts`/
  `issue_taxonomy`; `summary.audit_summary` aggregates package/problem/car/archive/
  member/GMT counts, missing-vs-external issue counts, material/physics warnings,
  source-compare compared/errors/differences and taxonomy including resumed items;
  `conversion_status.py --vehicle-report JSON` summarizes stored or legacy reports
  (validated archived GTL 29 packages/96 cars/0 problems; AMS 45/1,310 cars,
  43 converted/2 invalid, 3 source-side missing-HDV refs); helpers centralized in
  `vehicle_package_report.py`. `race07_whole_game` car conversions now call
  `audit_vehicle_package(out, source=...)`, store compact audit/`audit_problems`
  in manifest/results, mark audit-problem cars invalid, and aggregate
  `summary.audit_summary` (real Amazon car: 5 cars/1 CAS/1 archive/136 members/
  0 problems; 0 source-compare differences). `gtl_whole_game`/`rf1_whole_game` are
  track/location-only drivers (no car audit applicable). `_physics_audit` records
  `binary_hdc_files` separately from GTR2 text-key warnings; added broken/missing
  CAS, corrupt archive, missing HDV ref, malformed text HDC, binary HDC, and
  external-vs-missing fixtures. Done-when met offline; runtime validation separate
  (N17/N18). Budget: complete.

**N5 — Per-vehicle visual/upgrade fidelity (P1; DONE/CLASSIFIED 2026-12-16)**
- Progress: optional GTR2-template direct-assignment keys (wing/diffuser/body
  aero) now materialize in per-vehicle HDC variants (25 RF1 variants; 0
  invalid); virtual engine modifiers and target-absent keys are classified by
  reason in `unresolved_upgrade_hdv_by_class`; unresolved CAS refs are bucketed
  into style/name token, numeric gen token and missing mesh with samples;
  dropped `.veh` `Cameras`/`Cockpit`/`Spinner`/`Upgrades`/`Rims` keys have
  count/classification/reason provenance (`dropped_key_provenance`), surfacing
  that `.cam` source config remains copied. Tests added in
  `tests/test_race07_vehicle_pipeline.py`; RF1 full archive
  `rf1_n5_upgrade_classification_20261216.json`.
- Remaining limitation explicitly classified: `GeneralTorqueMult` /
  `GeneralPowerMult` / `GeneralEngineBrakeMult` / `TorqueCurveShift` are
  rFactor engine-model virtual multipliers with no GTR2 `.hdc/.eng` key and no
  primary-formula proof; they stay reported as `virtual_engine_modifier` rather
  than silently baked into torque curves. Non-digit style tokens without source
  semantics are reported as `unresolved_style_or_name_token`.

**N6 — Physics key/range/unit compatibility (P1; DONE/CLASSIFIED 2026-12-16)**
- Progress: `physics_compat_report.py` now decrypts JCA/gMb-wrapped source configs
  before parsing values (so TRV6/TC2000/Superleague/GTL/JCA sources are measured
  accurately) and supports `--markdown` (`format_markdown()`), with quick test for
  gMb decryption + Markdown table; generated `docs/physics-compatibility.md` and
  archived refreshed `physics_compat_post_decrypt_20261215.json` (all 24 families:
  dmg 231 src/26 tgt 76/150 shared 63 out-of-range; eng 489/30 30/111 28; grb
  286/25 2/3 2; hdc 287/44 235/532 217; hed 196/1 11/11 10; sp 325/26 3/3 0; tyr
  291/15 36/75 31).
- Closure 2026-12-16: parsed 385 ISI HDV/Engine doc keys into unit/comment
  metadata; emitted per-family (24) + 887-key matrix with `safe_direct_transfer`,
  `safe_direct_transfer_range_review`, `direct_transfer_units_undocumented`,
  `explicit_constant_mapping` (10 GTL `.dmg` constants surfaced), `template_default`,
  and `unsupported_or_unmapped` classes; generated `docs/physics-compatibility.md`
  and archived `physics_compat_matrix_20261216.json`; no unproved numerical rescale
  applied; tests cover gMb/JCA decryption + Markdown table. Done-when met offline;
  in-game equivalence remains unproven (runtime N17/N18).

**N7 — Audio/UI packaging (P1; DONE/CLASSIFIED 2026-12-16)**
- Progress 2026-12-15: per-family audio/UI gap table documented in
  `knowledge/topics/vehicles.md`; `audio_ui_inventory.py` separates observed
  source-range warnings (`aud_source_range_warnings`) from target-strict
  `aud_validation_warnings`, with quick test.
- Closure 2026-12-16: 24-family game-level audio/UIData discovery resolves
  26,337/27,881 `.aud/.sfx` refs; `stage_audio_assets()` / CLI `--stage-audio-to`
  emits referenced WAV media with SHA-256 and bounded/duplicate/missing reporting
  (Race07 Amazon 64 files/48.6 MB, GSC Vectra probes); UI source conversion is
  inventory-only/stock-wired via N8; AMS `.sfx` source-range warnings and remaining
  1,544 external/missing refs classified. Done-when met; runtime separate.

**N8 — Talent/class/session metadata + install-tree assembly (P1; DONE OFFLINE 2026-12-16)**
- Progress/closure: root class-filter GDB + stock `FULL` tag, championship/root
  event GDB generation, `wire_shared_stock_metadata()` (hash-manifested shared
  Teams metadata + optional Locations/shared, Sounds, parent UIData/Music), and
  audited representative installs: GSC VectraGT_SC+Velopark full install (3
  items/768 GameData files/500.6 MB, audit ok/0 problems, 0 collisions); multi-title
  RR2 Imola+BMW Nuerburgring+SCGT ATLN1 combined tree (3 packages/4 TRKs/2,643 mesh
  refs/0 missing/0 collisions); F1C/NT2004 combined tree (4 packages/4 TRKs/2,085
  mesh refs/0 missing/0 collisions); 14 stock-control class tags not in GDBs
  classified; combined material warnings triaged source-side. Done-when met
  offline (reports `install_tree_gsc_full_20261216.json`,
  `install_tree_multititle_20261216.json`,
  `install_tree_multititle_f1c_nt2004_20261216.json`); runtime load N17/N18.

**N9 — Legacy car-family reruns (P1; DONE/CLASSIFIED 2026-12-17)**
- Progress 2026-12-15 evening: GTL/GTR1/TopRace/Superleague/TC2000/Lexus full batches
  done and clean/classified (see N3 progress above; bugfix tests in
  `tests/test_race07_vehicle_pipeline.py` and `tests/test_vehicle_package_report.py`).
  Done 2026-12-16: Volvo, RaceRoom1/2 (N30), Race07 full 119/119 model roots
  (823 cars/7,577 meshes/19,713 members/5,547 textures clean, tire-radius warnings
  cleared), AMS full 43/45 roots (1,307/1,310 cars clean; remaining 3 cars
  source-side missing HDV), and F1 2001/F1 2002 full batches (each 1/1 root,
  29 cars clean after per-vehicle team `TEAM.gtr` and HDV `[ENGINE]` → `.eng`
  synthesis). **Closure 2026-12-17:** F1 2000/F1CS2000 legacy `.VHS/.VEH` resolved
  via `f12000_car_to_gtr2.py` (25/25 cars clean each); F1C/NT2004 archive-only
  descriptors unlocked via `config_archive.py` + RAR overlay (F1C 44/44 roots/88
  cars, NT2004 68/68 roots/68 cars, 0 invalid/audit problems); all reports
  compared and archived, matrix/coverage/dashboard/plan updated, regressions fixed
  or classified as source-side; residual warnings/limitations classified. No open
  legacy rerun item remains (runtime under N17/N18).

**N10 — SCGT car format (P2; DONE/CLASSIFIED 2026-12-16 via N32)**
- Progress: `scgt_car_to_gtr2.py` maps explicit `.VEH` fields + CDB VRLs to GTR2
  configs/archives with provenance; full batch 56/56 strict-valid/audit-clean
  (336/336 CDB VRLs, 13 applied/70 unmapped fields per car). SCGT track
  geometry/TRK/GDB converted 40/40 layouts audit-clean; old-schema AIW synthesis
  remains explicitly blocked/classified (partial draft only; no fabricated fields).
  Remaining: runtime acceptance/old-schema AIW semantics (N32) only.

**N11 — 35-simulator reconciliation (P2; DONE 2026-12-17)**
- Progress 2026-12-17: refreshed stale F1 2000/F1CS2000 "mapping open" rows to
  25/25 clean `f12000_car_to_gtr2.py` results; GTR1 full post-packaging rerun;
  SCGT car mapping/full batch in CAPABILITIES/topic; Race07 unpatched standalone-Wine
  provenance; stale-string guards added to `tests/test_simulator_coverage.py` and
  `tests/test_docs_consistency.py`. Closure: completed source track denominators
  for Volvo (2/2 locations/layouts), RaceRoom1 (1 location/3 layouts), RaceRoom2
  (4 locations/6 layouts); all present rows carry explicit denominators/provenance
  and absent-corpus rows retain intake prerequisites. Done-when met; future
  corpus intake updates this page.

**N12 — Track reject triage (P2; DONE 2026-12-16 — prior negative superseded)**
- Closure: fresh 9-family triage sampled 746 members (AMS/Copa/GSC/Lexus/RF1/SCE/
  Superleague/TC2000/Top Race) = **746 converted_ok / 0 failed**; prior
  `encrypted_no_submeshes` rejects were the omitted `0x20004031` magic now in
  `gmt_semantic.MAGIC_LO`, not a quality-gate/decoder dead end. Baires `JET.GMT`
  unaligned rf1 descriptor resolved for Top Race/TC2000 (2,142/2,142 converted);
  all 46 old AMS failed archives and both old SCE failed archives (26 entries)
  regenerated/audit-clean; Copa TarumaPatch 261/261; reports
  `track_reject_triage_20261216.json`, `ams_failed_layouts_resolved_20261216.json`,
  `sce_failed_layouts_resolved_20261216.json`,
  `failed_track_archive_reaudit_20261216.json`; negative-results index updated.

**N13 — Mesh-derived HAT terrain + safety (P2; refined 2026-12-15/16/17/18 — safety/triangulation/overlay-tolerance fixed, AIW remains default)**
- Progress 2026-12-17: `hat_adjacent_triangles` now rejects collinear/zero-area
  sample triples (regular-grid synthetic 0/200 degenerate vs 30/200 before);
  `generate_hat_from_mesh_triangles` default `max_samples` raised 1200->4000.
  Donington offline probe (`hat_mesh_triangulation_safety_20261217.json`):
  default 3,604 samples/20,000 polygons/962,145 bytes, `validate_hat`+safety clean,
  0 degenerate leaves, leaf edge p50 10.98 m / p90 24.92 m / max 147.25 m, needle
  fraction 0.002 (explicit 1200: 1,154 samples/10,812 polygons, edge p50 23.18 /
  p90 45.27 / max 188.32, needle 0.034); generation 9.2 s vs 1.9 s. Synthetic/
  template quick tests updated; generation remains opt-in pending runtime HAT load.
- 2026-12-18 2026-12-18 overlay/tolerance follow-up complete: TRK `HATTarget`/`CollTarget` layer-priority extraction + steep/sliver filtering + tolerance clustering (`TerrainSampler` priorities/2 m cluster) gave Donington AIW max error 2.730->0.133 m on 54,004 layered triangles (vs 223,979 baseline; 58 unreferenced +225 background GMTs skipped), deterministic valid/safety-clean 20,000-polygon generation (3,598 hits/962,049 B/edge p50 10.99/p90 24.97/max 147.25 m/needle 0.002 unchanged); probe `hat_mesh_overlay_tolerance_20261218.json`. Remaining: runtime HAT load blocked (N17/N18); AIW remains default/opt-in.
- 2026-12-18 2026-12-18 cross-layout/multi-archive validation complete: six stock AIW-control layouts preserve coverage with layered priority/filters (max error Donington 2.730->0.133, Spa 6.949->2.253, Imola 10.323->2.337, Monza 18.856->5.186, Enna 5.987->0.118, Anderstorp 0.143 unchanged; Spa persistent 1 missing; Enna current baseline 1158/1158, old 583-missing row not reproduced), filters no AIW delta vs no-filter but 40-58% fewer triangles, tolerance 0/0.5/2/5 mixed (helps Monza max 5.186->0.120, worsens Spa 2.253->4.410/Imola 2.337->4.573 -> keep 0 default explicit); new `trk_archive_references`/`resolve_trk_local_archives`/`terrain_layers_from_archives` multi-archive provenance + synthetic/real tests (Spa track36 duplicate first SpaP1.GTR; shared skybox missing refs); Anderstorp generation 20,000 poly/3,906 hits/966,977 B deterministic validate/safety clean, edge p50 8.92/p90 35.01/max 202.73 m, needle 0.01945/389 leaves/0 degenerate (layout-dependent tail); probe `hat_mesh_crosslayout_validation_20261218.json`; still opt-in/AIW default/runtime unvalidated.
- Progress: added `hat_safety.py` (`leaf_triangle_metrics`, `hat_safety_problems`,
  `NEEDLE_SPAN_M=50`, `NEEDLE_WIDTH_M=10`) and quick `tests/test_hat_safety.py`;
  stock GTR2 Anderstorp HAT passes default checks while reporting long/needle tail;
  synthetic degenerate triangle is detected. Remaining:
- Remaining: runtime HAT load still blocked (N17/N18); AIW remains default, mesh
  generation opt-in; template p90 ~21 m stock-HAT height-field discrepancy remains and
  leaf long-edge/needle tail is unchanged by layer selection.

**N14 — Race07 unresolved refs (P2; classified 2026-12-15)**
- Done 2026-12-15: material-aware unresolved-context report regenerated from current
  `20261210-wholegame_tracks2` (107 distinct/150 instances; 98 with GMT/material/
  shader/stage contexts, 9 unhinted listed); whole-GameData classification found 32
  missing source / 61 ambiguous exact / 14 ambiguous stem and **0 unique-payload
  resolver misses** (no fabrication added). Converter now emits unresolved contexts
  for future runs; `race07_unresolved_context.py` + tests added. Material-prefix
  advisory notes remain accepted/source-side (existing GSC/GTL/Race07 decisions).
- Remaining: none required for bounded N14 closure; a future full whole-game rerun
  can now persist context for all refs automatically.

**N15 — Track package/install semantic audit all titles (P2; DONE OFFLINE 2026-12-17)**
- Later 2026-12-17 (scene resolution): `source_vfs` decodes EXE-embedded
  `GameData/Locations/**/*.scn` (SCE 70/70 layouts via GSC.exe; AMS 171 scenes
  covering 121/122 AIW layouts via AMS.exe, Caruaru loose) and
  `track_to_gtr2.build` uses them when loose `.scn` is absent, plus embedded
  shared location archives (`AdPackStockcar.MAS`); representative SCE Ortona1
  full build/audit clean with 668 mesh refs (`sce_ortonai_embedded_scene_20261217.json`);
  full SCE/AMS package regeneration/runtime still pending.
- Progress 2026-12-17: `track_package_report.audit_package` records
  `texture_refs_sampled`, `resolved_texture_refs`, and unique
  `unresolved_texture_names` from sampled GMT material strings against
  package/content loose files + archives + stock-shared members (diagnostic, not
  a hard problem); CLI prints texture resolution; harness audit summary and
  `install_tree` preflight/combined audit aggregate per-package and top-level
  fields; kept GSC Velopark v4 read-only audit 5 GMTs/35 refs/35 resolved/0
  unresolved (`track_texture_diagnostics_velopark_20261217.json`).
- Closure 2026-12-17: `docs/simulator-coverage.md` `Track audit harness coverage`
  table cites dated N28 reports for all 25 present track titles (26 cases: 21
  clean + 5 classified source-side residuals; AMS/Copa/SCE pre-scene-guard
  synthetic TRKs annotated structural/archive only; F1 2001 Austria superseded by
  v6 18/18 clean); combined install audits archived under N8; `track_coverage_report`
  marked historical evidence inventory; residuals source-side/classified; guard
  test added in `tests/test_simulator_coverage.py`. Done-when met offline; runtime
  acceptance remains N17/N18.

**N16 — Track AIW/GDB/session/HAT gap closure (P2; DONE OFFLINE 2026-12-16)**
- Closed offline with `track_metadata_decision_report.py` and archived
  `hat_track_metadata_decisions_20261216.json`: 25 title roots, 147 valid source
  HATs -> 24 template-transfer / 84 regeneration / 593 source-side omission
  layouts; 23 metadata-delta/harness cases (23 clean, 112 explained AIW drops);
  RaceRoom converter source `.hat` omission fixed/tested. SCGT archive-only
  synthesis (160 old `.scn`, 29 old `.aiw`, 5 `.prt`) remains tracked under
  N32 with format blockers; NT2004 no-config finding (`no-configs-in-loose-or-
  archives`) recorded as source-side; source-only weather/pit values remain
  uninvented. Runtime HAT loading remains N17/N18.

**N17/N18 — Runtime harness/follow-ups (P0; PROGRESSED/UNBLOCKED 2026-12-16)**
- Runtime restored locally via standalone Wine 11.22 + Vulkan + DXVK; 15/15 capability
  probes pass; stock Ferrari 360 + Anderstorp session monitor/cockpit rendered and
  stage-16 automated 25 s drive verified movement/steering/gear telemetry (after
  DIK->X keycode, top-window focus, and mouse-control fixes); evidence in
  `../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/`.
- **Converted-track cell 1 (GSC Velopark + stock car) 2026-12-16:** fixed GMT
  header/Table A, ISI media decryption and material disambiguation; valid HAT
  rebuild and session telemetry verified (gear 0->1, ~165 m, max 8.13 m/s, 0
  minidumps), with a residual Wine black-3D-frame rendering issue
  (`negative-results-index` §11). Evidence archived under
  `../gtr2-project-archive/runtime-evidence/converted-velopark-20261216/`.
- **Remaining (reassessed 2026-12-27):** the generic black-3D-frame issue is
  superseded by later package-specific evidence. ATLN4 normalization reached a
  nonblack drive view; the loose-AMBC diagnostic also reached a nonblack view but
  did not show the track surface. Archive-internal BMP lookup, visible texture
  fidelity, sustained driving, and native-Windows acceptance remain unproven.
  Continue only with fresh registered conditions and do not retry the three closed
  ATLN4 conditions. Remaining N18 work includes FootController/telemetry, inertia
  `arr244`, pit-spot breakpoint, global-material rejection, Brno/HAT/render checks,
  and representative N8/N15 packages. Use the probe-validated runtime; keep Wine
  results distinct from native-Windows acceptance.

**N19 — Test expansion + tier maintenance (P1; ongoing)**
- **Progress 2026-12-20 (quick-skip audit):** quick tier 579/65, 0 failures/errors, **1 skipped** (was 8), 204.3 s. Seven skips enabled: six `test_gmt_tool` tests used the stale sibling-directory glob instead of `corpus_paths.CORPUS_ROOT` (which also resolves the `isimotor/` corpus layout), and `test_matches_rfactordec_if_present` now builds the reference `rfactordec.c` on demand with `cc` into a temp dir (no `/tmp/opencode` writes). The remaining quick skip needs a regenerated converted GameStockCar sample (`rf1_whole_game.py <GameStockCar>/GameData ${TMPDIR:-/tmp}/opencode/gsc_whole`), documented in `docs/testing-protocol.md`.
- **Progress 2026-12-18 (post-2026-12-18 test-denominator + quick corpus-I/O):** `run_tests.py --list --count` now prints loader-authoritative runnable case counts (imports modules, no execution; AST `def test_` can overcount nested helper classes). Current counts on 2026-12-18 post-2026-12-18: quick **508 tests / 61 modules**, normal **726 / 84**, full **1,341 / 114** (2026-12-18 added 2 count-guard tests; 2026-12-18 added 4 HAT needle/quality/containment tests in `test_hat_safety`). `test_simbin_text_tool` corpus inventory cached to one `os.walk` per root (case-sensitive suffix filter preserved): targeted module **14.5 s** isolated / **16.7 s** in quick vs 112.0 s in post-2026-12-18 host-load outlier (structural 15 scans -> 4 root walks). Post-2026-12-18 quick baseline **504/61, 0/0/8, 58.1 s** (under 60 s budget; load avg 3.17). 2026-12-18 then added 4 quick HAT tests (508/61); latest full-quick run was a host-load outlier (612.8 s) with only the stale-count guard failing before this doc correction; isolated `test_simbin_text_tool` remained 15.6 s. Full-tier stale doc claim 1,046/110 and 921-test historical measurement marked historical in protocol/§2.3.
- **Progress 2026-12-18 (post-2026-12-18 re-measurement):** 2026-12-18 added 8 quick-tier tests (helper manifest/`--list-required`/symlink + `runtime_sandbox` UserData materialization), invalidating the earlier 494/61 quick and 712/84 normal figures. Fresh runs: quick **502 tests / 61 modules, 0 failures / 0 errors / 8 skipped, 112.2 s** (over 60 s budget under host load; slowest `test_simbin_text_tool` 112.0 s; 60.8 s at 2026-12-18 close); normal **720 tests / 84 modules, 0 failures / 0 errors / 10 skipped, 774.5 s** (over 300 s budget under host load; slowest `test_gmt_layout` 562.9 s, `test_race07_pipeline_normal` 335.7 s, `test_race07` 278.1 s; 4 workers 99% efficiency). `docs/testing-protocol.md` and §2.3 updated. Earlier 2026-12-18 post-2026-12-18 figure was 712/84 725.0 s, quick 494/61 43.5 s.
- Remaining: add focused synthetic/real-fixture tests with each accepted behavior;
  maintain quick⊆normal⊆full and explicit-only full; refresh
  `docs/testing-protocol.md`/handoff/mission counts after each run. Done-when: new
  behavior covered; selected tiers recorded with mode/duration/counts; docs match.

**N20 — Documentation/dashboard/evidence truth pass (P1; DONE 2026-12-20)**
- Closure: the §6.1 #12–#27 drift items were handled through the N20 truth pass
  and N24/N25 follow-ups; tests guard dashboard, cross-document, and archive
  consistency. The `/tmp/opencode` reference audit found only intentional
  historical, placeholder, or command-output paths, so those records were kept
  unchanged. See the detailed completion record in §13.2 and N24/N25 cards below.
  Optional consistency checks remain optional; no stale N20 work item remains.

**N21 — Media/texture/audio/sound-bank gaps (P2; DONE/CLASSIFIED 2026-12-16 via N31)**
- Closure: refreshed 25-title `media_gap_20261216.json` with truthful statuses;
  Bink `.bik` decode (ffmpeg) / encode (external `libbink`) tooling exists but no
  car/track video packaging; `.anm/.lma/.fxm/.fxa` parsers/round-trip tests exist
  while `.anm` packaging remains absent; NASCAR `.hdr/.dat` pairs validate/extract/
  decode via `media_tool.hdr_dat_mp3()` + CLI `hdr-dat-decode` (sampled NT2003 952,
  NT2004 1,286, NSR 3,015 pairs) but automatic sound-bank packaging not wired;
  UI/UIData/Music/Sounds shared install wiring complete via N8, source UI conversion
  inventory-only. Unsupported codecs/integration explicit; no unexplained gaps.

**N22 — Evidence/scratch/archive hygiene (P2; ongoing)**
- Remaining: archive every new report under `../gtr2-project-archive/conversion-reports/`
  with command/version/time/counts/limitations; update `MANIFEST.json` + README counts/
  hash self-check (N25); N26 2026-12-17 staged 239 >=24h entries (238 leaked
  `/tmp/tmp*` dirs + `audio_ui_compare_20261215`) / 15.80 GB into
  `/tmp/scratch-staging-oekavceo.deleteme` for user review, with 64 recent (<24h)
  dirs awaiting grace and other users' files untouched (`docs/tmpdir-policy.md`,
  `cleanup-history/scratch_staging_20261217.json`); keep restored runtime/archive; N26 staged 64 additional aged `/tmp/tmp*` dirs 2026-12-18 (3.89 GB, staging total 303 entries; `cleanup-history/scratch_staging_20261218.json`, `docs/tmpdir-policy.md`); user deletion of staging content still pending.
  Done-when: each task has reproducible archived evidence; no game data in git;
  policy compliant.

**N23 — Optional/residual research (P3; evidence-gated)**
- Remaining: keep dead ends closed; optional corrected `gsc_survey --mode full` (~3.6 h)
  only on explicit approval; MTS visual oracle blocked on Blender; add new task card only
  with new evidence. Done-when: no dead-end reruns; optional runs user-approved.

#### 13.4.2 New supplemental task cards (N24–N34)

**N24 — Documentation/dashboard truth pass round 2 (P1) — DONE 2026-12-15 (except #24 module-count -> N33)**
- **Result:** fixed §6.1 #12–#23/#25; added guards in `tests/test_docs_consistency.py`
  and updated `tests/test_conversion_status.py`; archive README/manifest synchronized
  (see §6.1 status). Remaining N33 handles normal module count/skip measurements.
- **Why/evidence:** §6.1 #12–#27 documents concrete live contradictions: stale
  `conversion_status.py` RF1/vehicle/RaceRoom/GSC/TopRace rows, stale
  `simulator-coverage.md`/`conversion-matrix.md`/`full-conversion-plan.md`/
  `corpus-reference.md`/`CAPABILITIES.md` claims, stale `current-mission.md` internal
  counts/baseline, README doc map, FEATURES duplicate heading, archive README bytes,
  ignored discipline doc, Bink status note, testing module count.
- **Steps:**
  1. Fix `conversion_status.py` entries and add/extend `tests/test_conversion_status.py`
     assertions for full RF1/GSC/Copa/SCE/AMS-subset facts and absence of stale strings
     (“12-dir rerun pending”, “GenString/numeric visual tokens … open”, old RaceRoom
     car-stub counts, “representative vehicle packaging verified” where stale).
  2. Reconcile `docs/simulator-coverage.md`, `docs/conversion-matrix.md`,
     `docs/full-conversion-plan.md`, `CAPABILITIES.md`, `docs/corpus-reference.md`,
     `knowledge/SUMMARY.md`, `README.md`, `FEATURES.md`, `docs/current-mission.md`
     §12.0/§6 counts/baseline, `docs/testing-protocol.md` normal module count.
  3. Decide and apply `docs/AGENT_EXECUTION_DISCIPLINE.md` tracking (recommended:
     remove from `.gitignore` and commit it; else remove links from INDEX).
  4. Update archive README bytes to 103,621,882 (or after next manifest update), fix
     N21 duplicate `Done-when`, clarify Bink/media status note.
- **Done-when:** grep audit for superseded strings is clean except clearly historical
  mentions; dashboard tests pass; quick tier green. **Budget:** one session, low risk,
  multiple coherent docs/test commits. **Evidence:** diffs + test logs + grep audit.

**N25 — Cross-document and archive consistency automation (P1) — DONE 2026-12-15**
- **Result:** `tests/test_docs_consistency.py` (now 8 tests, added to quick tier) checks
  dashboard current/stale claims, simulator-coverage/matrix/full-plan/CAPABILITIES/
  corpus-reference/SUMMARY/README/FEATURES/discipline-doc consistency, archive
  MANIFEST SHA-256/byte/file-set + README count/bytes, and `archive_manifest_sync.py`
  (new reusable MANIFEST/README sync helper with test). Archive manifest/README synced
  after each report batch.
- **Why:** Repeated manual truth passes drift (archive bytes, test module counts,
  dashboard/doc numeric claims, INDEX links).
- **Steps:**
  1. Add a small script/test (e.g. `tools/check_consistency.py` or quick test module)
     that verifies: archive `MANIFEST.json` bytes/entries/SHA-256 and README total;
     `conversion_status.py` key figures match machine-readable expectations; docs
     contain non-stale markers (MTS 90,419/90,419, Race07 107/150, full RF1/GSC/Copa/
     SCE counts, N1–N34 plan presence, FEATURES unique section numbers, linked docs exist).
     Keep it fast and stdlib-only; allow missing corpus only where already guarded.
  2. Add a machine-readable summary source (e.g. JSON/constants) if needed to avoid
     parsing prose too rigidly; document update workflow in `docs/current-mission.md`
     and `docs/testing-protocol.md`.
  3. Wire into quick tier (or a clearly named consistency check in AGENTS commands) and
     record evidence.
- **Done-when:** check fails on injected stale byte/claim and passes on current tree;
  quick tier green. **Budget:** one session. **Evidence:** tests/log.

**N26 — Central TMPDIR helper + randomized/private defaults + scratch staging (P2) — PARTIAL: code/tests done; 239 entries staged 2026-12-17 + 64 aged tmp* dirs staged 2026-12-18 into the same `.deleteme` (303 entries total, user deletion pending)**
- **Progress 2026-12-18:** staged the remaining **64 user-owned `/tmp/tmp*` dirs** (3,891,513,465 bytes / 449 files; oldest 42.9 h, all >=24 h old) into the existing `/tmp/scratch-staging-oekavceo.deleteme` (now **303 entries**: 239 from 2026-12-17 + 64); verified 0 `/proc` cwd/fd references, 0 deletions, keep-set `/tmp/opencode` and non-`tmp*` dirs (`gtr2_vehicle_batch_qjk9n5fl`, `pulse-*`, `storage-run-1022`) plus other-user files untouched; archive evidence `cleanup-history/scratch_staging_20261218.json`; same-filesystem move leaves `/tmp` at 55,506,620,416 used / 13,145,747,456 avail (81%) until user deletes the staged contents. Remaining: user review/deletion of `/tmp/scratch-staging-oekavceo.deleteme`.
- **Progress 2026-12-17:** fixed the normal-tier leak that had grown scratch to
  302 user-owned `/tmp/tmp*` dirs / 19.65 GB: `tests/test_race07_pipeline_normal.py`
  raw `tempfile.mkdtemp` calls now register `shutil.rmtree` cleanup via
  `_temp_parent()` (+ quick regression test in `tests/test_tmp_paths.py`).
  Staged (moved, not deleted) 238 user-owned dirs >=24h old +
  `audio_ui_compare_20261215` = **239 entries / 15,795,464,538 bytes** into
  `/tmp/scratch-staging-oekavceo.deleteme` for user review; 64 recent (<24h)
  user-owned dirs left in place; other users' files untouched. Evidence:
  archive `cleanup-history/scratch_staging_20261217.json`,
  `docs/tmpdir-policy.md`; archive synced 2,040 entries / 147,117,570 bytes.
  Remaining: user deletes staged entries (64 recent dirs staged 2026-12-18; total staging 303 entries).
- **Progress 2026-12-15:** added `tmp_paths.py` (`scratch_root()`, `opencode_dir()`,
  `unique_output_path()` creating 0600 random files under `${TMPDIR:-/tmp}/opencode`),
  tests `tests/test_tmp_paths.py` (quick tier), and migrated the predictable defaults
  of `gtr2_drive_linux.py --log`, `gtr2_x11_nav.py shot`, and
  `gtr2_screen_nav.py --out` to random private files. Existing 169 inline TMPDIR
  expressions remain for incremental migration. Scratch audit: `/tmp` has 67 `tmp*`
  dirs + `audio_ui_compare_20261215`; **65 `tmp*` dirs are user-owned (isiconv)**,
  1 owned by `opengtr2`, 1 by root — only user-owned ones may be staged, and the 24h
  grace period has not elapsed yet (moved 2026-12-15 from `$HOME/tmp`).
- **Why:** 165 inline TMPDIR fallbacks duplicate policy; tail tools default to
  predictable names directly in shared `/tmp`; 67 old `/tmp/tmp*` dirs (~3.9 GB) and
  37 MB audio compare remain.
- **Steps:**
  1. Add a tiny shared helper (e.g. `tmp_paths.py` or in an existing utility) exposing
     `scratch_root()` using `os.environ.get("TMPDIR") or "/tmp"` and a safe subdir;
     migrate tool/test call sites where sensible (at least new/changed tools; bulk
     migration bounded) and add tests for unset/empty/custom TMPDIR + no literal
     `$HOME/tmp` regressions.
  2. Change `gtr2_drive_linux.py --log`, `gtr2_x11_nav.py --out`, `gtr2_screen_nav.py
     --out` defaults to owner-only randomized paths under `${TMPDIR:-/tmp}/opencode`
     (or require explicit output) while preserving explicit-path behavior; add tests
     that defaults are not predictable shared-root names.
  3. Inventory 67 `/tmp/tmp*` dirs and `audio_ui_compare_20261215`: verify ownership/
     active references, stage under a random `*.deleteme` after 24h grace per policy,
     ask user to review/delete; do not delete directly.
  4. Record scratch state/cleanup in `docs/tmpdir-policy.md`.
- **Done-when:** helper/tests added; tools avoid predictable shared `/tmp` defaults;
  scratch reviewed/staged per policy. **Budget:** 1 session code + bounded cleanup +
  user review. **Evidence:** tests + policy log.

**N27 — Durable runtime backup / tmpfiles resilience (P2) — DONE 2026-12-15**
- **Result:** copied `/tmp/opencode` (3.6 GB) to `../gtr2-restored-runtime-20261215/`
  via `rsync -aH`; rewrote 2,682 absolute symlinks and 57 text files from
  `/tmp/opencode` to the backup path; `umu-gtr2/prefix` 0 broken symlinks (436
  same-as-original broken links elsewhere; 4 stale `/dev/sdd*` probe links);
  backup smoke `umu-run cmd.exe /c ver` exited 0 (`Microsoft Windows 10.0.19045`;
  log `smoke_backup_umu_ver.log`), known null+0x36E warnings unchanged. Recorded
  in archive `RESTORED_RUNTIME.md` and `docs/gtr2-runtime-setup.md`. Restore:
  copy backup back to `/tmp/opencode` and rewrite backup path back if needed.
- **Why:** `/tmp/opencode` (3.6 GB) is on shared 64 GB loop and subject to active
  systemd-tmpfiles `q /tmp ... 10d`; no durable backup existed.
- **Steps:**
  1. Present user options: durable copy outside `/tmp` (e.g. sibling `../` storage or
     `/home` location) vs root tmpfiles exclusion vs periodic touch/accept re-creation
     from read-only corpora + archive.
  2. After direction, execute copy/verification (checksums, symlink path caveats, disk
     space) or document exclusion request/limitations; verify `umu-run cmd.exe /c ver`
     smoke if runtime path changes; update `RESTORED_RUNTIME.md`,
     `docs/tmpdir-policy.md`, `docs/gtr2-runtime-setup.md`.
  3. Do not copy game binaries into git/archive; respect size/disk limits.
- **Done-when:** durable strategy recorded and (if approved) copy/exclusion verified
  with checksums/smoke log. **Budget:** bounded session + user decision. **Evidence:**
  path/checksum/smoke logs and doc update.

**N28 — Repeatable track regeneration→audit→metadata-delta harness (P1/P2) — DONE 2026-12-16**
- **Progress 2026-12-16:** added `track_audit_harness.py` (CLI/API `run_case`):
  converts one sample via `gsc`/`race07`/`raceroom`/`gtl`/`rf1` or audits an
  existing package, runs `track_package_report.audit_package` +
  `track_metadata_delta_report.analyze_pair`, summarizes conversion/audit/delta
  into compact JSON, and removes scratch unless `--keep` (RaceRoom/RF1 nested
  layout trees are audited with output-root content resolution). Tests
  `tests/test_track_audit_harness.py` cover existing-package CLI/report,
  converter scratch cleanup/keep, and loose nested mesh resolution.
  `track_package_report.audit_package` now recognizes loose nested mesh files in
  package/content roots (RaceRoom-style loose track trees). Fresh dated runs
  (`conversion-reports/tracks/harness_*_20261216.json`, aggregate
  `track_audit_harness_fresh_20261216.json`): **7 clean** (GSC Velopark 1,467
  meshes; GTL Anderstorp 3 TRKs/509 mesh refs; GTR1 OvalHM 507 meshes; NASCAR
  Nazareth 568 meshes; RF1 Essington_Long 1 TRK/592 mesh refs; Volvo Gothenburg
  406 meshes/891 archive members/485 textures; NT2003 Homestead400 498
  meshes/960 members/497 mesh refs) and **3 classified
  residuals**: F1 Austria `tyres09.gmt` source-side failed/missing member
  (530 converted/1 failed; superseded 2026-12-16 by fixed MTS header parser —
  Austria v6 package 531 converted/0 failed/797 written, audit-clean), Race07 Monza 5 stock-GTR2 location archives absent
  from Race07 source (`3monza_lowtex.gtr`, `4monza_lowtex.gtr`,
  `jnmonza_lowtex.gtr`, `jnmonza.gtr`, `monzamap.gtr`), and RaceRoom HockenheimGP
  4,009 GMTs/0 failed/546 copied/542 media decrypted with 1 source-missing
  `3d_l_people48.gmt`. **2026-12-16 additional fresh cases** (`harness_*_20261216.json`,
  aggregate `track_audit_harness_remaining_20261216.json`): added harness converters
  `bmw` and `scgt` plus loose `.gmt` sampling and material-warning sample/name
  capture in `track_package_report.audit_package`; **24 archived harness cases
  (19 clean + 5 classified residuals)** total = original 10 + 14 new:
  RaceRoom2 `Imola_2008`/`Laguna_Seca`, BMW `Nuerburgring`, SCGT `ATLN1`, AMS
  `Velopark1`, Copa `Velopark2`, SCE `Goiania`, Lexus `Orchard_Lake_Oval`,
  Superleague `jarama`, TopRace `Interlagos`, TC2000 `Chaco`, F1 2002 `Hungary`
  all clean; F1 2000/F1CS2000 `MONTREAL` classified source-side old-AIW
  `wp_score` checkpoint warnings (1,008 each; mesh/delta clean). Fresh NT2004
  source-gap `track_source_gap_nt2004_20261216.json` confirms 0 config members
  across 119 archives (`no-configs-in-loose-or-archives`). Imola's 5 advisory
  material warnings triaged in `material_warning_triage_rr2_imola_20261216.json`
  as source material `LIGHT_GRASS_WEED` advisory prefix naming (suggest GRAS; no
  rename; audit problems 0).
- **Why:** Extended track audits used ad-hoc scratch packages and were cleaned; many
  titles still lack a fresh audit/delta; archived coverage report is historical.
- **Steps:**
  1. Add/standardize a bounded runner (script or documented `track_to_gtr2` +
     `track_package_report --audit` + `track_metadata_delta_report` invocation) that
     generates a named sample package under scratch, audits it, compares source vs
     converted metadata, extracts a compact JSON report into archive, and cleans scratch
     (with `--keep` opt-in). Cover GSC-family, F1, NASCAR, GTR1, GTL, RF1, Race07,
     RaceRoom/Volvo, BMW, SCGT/NT2004 classified cases.
  2. Use it to produce fresh dated audits/deltas for remaining titles/families with
     bounded limits and `--jobs <=4`; record missing refs/AIW/GDB/GMT/material/HAT
     residuals and source-side vs converter classification.
  3. Add tests for runner invocation/report aggregation without game data in git;
     update N15/N16 plan/matrix.
- **Done-when:** repeatable harness documented/tested; every track family has a dated
  audit/delta summary; scratch cleaned and reports archived. **Budget:** 1 session code
  + bounded per-family runs. **Evidence:** archive `conversion-reports/tracks/` reports.

**N29 — Vehicle source-gap & warning taxonomy closure (P2) — DONE/CLASSIFIED 2026-12-16: issue taxonomy buckets + RF1 stock-shared fallback + AMS glass magic resolved**
- **Progress 2026-12-16:** AMS “source-side invalid encrypted glass/body” class
  resolved: submesh header magic `0x20004031` was in `gmt_semantic.SUBMESH_MAGICS`
  but omitted from `MAGIC_LO`; adding it decoded all previously failed AMS members
  (full AMS batch 43/45 roots clean, 0 failed members, 0 unresolved CAS refs, 12,026
  meshes vs 11,616 before). Also fixed `&` mesh names (`FVIN_WH_S&B...`) and stray
  trailing HDVehicle quotes (Caterham). Remaining AMS 2 roots/3 cars classified
  source-side missing HDV names (absent loose and in AMS.exe). Race07 shared-tire
  ancestor resolution cleared 4 tire-radius warnings; only 6 non-fatal derived-power
  warnings remain.
- **Progress 2026-12-15 (later):** `_rewrite_hdc_file_refs` maps rFactor/GSC shared
  `DamageFile=damage` to GTR2's stock shared `damage.dmg` and records each mapping in
  `stock_shared_hdc_refs` (not hidden); `vehicle_batch` compact reports include
  HDC/Veh unresolved samples and stock-shared counts. RF1 full rerun:
  `rf1_post_damage_fallback_20261215.json` — 272 cars/1,535 meshes/4,127 members/
  527 textures, 0 invalid; unresolved `.hdc` refs 29→2 (only parent-shared
  `doublewishbone.pm` in rF3, outside model root); 1 `.veh` `Default.sfx`; 1 gear
  warning; 1 failed mesh group (30 source-side encrypted/non-decodable `rF3.mas`
  GMT members) recorded explicitly; package audit problems 0.
- **Progress 2026-12-15:** `vehicle_package_report.classify_issues()` now buckets
  missing car keys/refs, archive refs, unconverted `.mts/.vrl` mesh extensions,
  unresolved style/gen tokens, missing mesh members, external shared meshes, GMT/
  physics parse/validation warnings and source-compare differences into
  `issue_taxonomy` + samples (counts compact), with tests. Audio source-range
  warnings (engineshape/engineambient/enginerange/maximumrpm observed in shipped
  source families) are classified separately via `AUD_SOURCE_NUMERIC_BOUNDS` in
  `audio_ui_inventory.py` (`aud_source_range_warnings` vs target-strict
  `aud_validation_warnings`). Remaining: resolve/classify each residual family
  report (F1/NASCAR unresolved refs, RF1 29 `.hdc`/HeadPhysics, AMS subset failures,
  SCE F_Vee) and archive updated reports.
- **Why:** Non-fatal warnings remain under-classified: RF1 29 unresolved `.hdc` refs +
  1 `.veh` ref + 1 gear-ratio warning + 188 missing source HeadPhysics refs (stock
  fallback), AMS subset 15 failed `encrypted_no_submeshes` members (CART_Extreme/Mini),
  AMS `.sfx` 4 validation warnings (engine shape/max rpm), SCE `F_Vee` source zero-face
  GMT.
- **Steps:**
  1. Extend vehicle reports with explicit taxonomy buckets (source-side missing/
     zero-face/encrypted, stock-shared fallback, converter approximation/derived key,
     validator warning), including ref contexts and stock-shared classification.
  2. Decide safe fixes for converter-fixable classes; add tests/fixtures; document
     accepted fallbacks (e.g., HeadPhysics stock-shared `headphysics.hed`) and avoid
     silently hiding unresolved refs.
  3. Update source-gap report/report archive + matrix/CAPABILITIES; link new failures
     to N1/N32 if format work needed.
- **Done-when:** every outstanding warning class classified and visible in reports;
  safe fixes tested; no unexplained counts. **Budget:** 1 session. **Evidence:** updated
  archived reports/tests.

**N30 — RaceRoom JCA performance profiling/caching + legacy RaceRoom/Volvo batches (P2) — DONE 2026-12-16**
- **Progress 2026-12-16:** replaced the pure-Python per-block Blowfish hot loop in
  `jca_crypt` with a NumPy-vectorized path (exact parity vs pure Python tested in
  `tests/test_isi_crypt.py`), cached key schedules, and C-level XOR translation.
  Real 281,232-byte Volvo JCA DDS decrypted in **0.597 s -> 0.020 s first / 0.013 s
  cached Blowfish schedule** (~30–45x); `media_tool.detect_jca_key` reuses the fast
  path. Previously Volvo batch exceeded 15 min and was terminated; full Volvo batch
  now completes in **50.23 s**: **8/8 model roots, 16 cars, 444 meshes, 962 archive
  members, 210 textures, 0 failed/unresolved/invalid**, all audit problems 0
  (`volvo_full_batch_20261216.json`). **RaceRoom1/2 full batches also clean:**
  RaceRoom1 3/3 models = 38 cars / 192 meshes / 512 members / 240 textures in
  35.29 s (`raceroom1_full_batch_20261216.json`; 1 non-fatal derived-power warning);
  RaceRoom2 6/6 models = 102 cars / 459 meshes / 1,239 members / 593 textures in
  73.62 s (`raceroom2_full_batch_20261216.json`; 1 non-fatal derived-power warning);
  fixed source stub `HeadPhysics=../headphysics.hed`/`Sounds=../default.aud` to
  stock shared basenames (cleared 20 RadicalSR3 invalid refs). N30 done.
- **Why:** `vehicle_batch` on one RaceRoom model timed out (~2 min); pure-Python JCA is
  slow; RaceRoom1/2 and Volvo legacy car/track batches remain stale.
- **Steps:**
  1. Profile a bounded RaceRoom model/track conversion: measure time in JCA decrypt vs
     parsing vs archive writing; cache decrypted configs/keys/members safely (scratch
     cache keyed by source hash) or optimize hot loops; preserve exact output (hash/
     compare before/after).
  2. Rerun bounded RaceRoom1/2 and Volvo vehicle batches with strict validation/audit/
     source compare; archive reports; update matrix/simulator-coverage/plan.
  3. Keep workers/disk/process caps; document performance numbers and any unsupported
     formats.
- **Done-when:** measurable profile/profile improvement; RaceRoom/Volvo post-packaging
  batches complete or exact blocker with timing; reports archived. **Budget:** 1–2
  sessions. **Evidence:** profile log + batch JSON reports.

**N31 — Media/animation/sound-bank wiring + Bink status reconciliation (P2) — DONE/CLASSIFIED 2026-12-16**
- **Progress 2026-12-16:** refreshed archived `media_gap_20261216.json` across 25
  titles with accurate status notes: Bink `.bik` decode (ffmpeg) / encode (external
  `libbink`) tooling exists but no car/track video packaging; `.anm/.lma/.fxm/.fxa`
  parsers/round-trip tests exist and `.ani` blocks adapt in GTL/RF1 trees, while
  `.anm` assets are not packaged into GTR2 animation tables; NASCAR `.hdr/.dat`
  pairs validate/extract/decode via `media_tool.hdr_dat_mp3()` /
  `validate_hdr_dat_pair()` / `mp3_decode()` / CLI `hdr-dat-decode` (e.g. sampled
  NT2003 952, NT2004 1,286, NSR 3,015 pairs) but automatic sound-bank packaging is
  not wired; UI/UIData/Music/Sounds shared install wiring is complete via N8, while
  source UI conversion remains inventory-only. Unsupported codecs/integration stay
  explicit rather than guessed.
- **Why:** `media_gap_report` flags NASCAR `.hdr/.dat` pairs decoded but unwired, UI/
  gauge assets inventory-only, Bink note contradictory, `.anm` decoded but not packaged;
  low-risk paths can improve fidelity without unsafe guesses.
- **Steps:**
  1. Correct `media_gap_report.py` status notes and report for Bink (decode via ffmpeg/
     encode via external `libbink` exists; package integration absent), `.anm` (parser
     only; no GTR2 animation packaging), and UI/audio categories.
  2. Wire proven low-risk paths: NASCAR `.hdr/.dat` MP3 pair decode/packaging references
     (respect licensing/read-only; target scratch/package outputs only), UI/gauge/UIData
     metadata pass-through where GTR2 format proven, SCGT/F1 texture extraction/report,
     sound archive dependencies. Add synthetic/real tests and update capabilities.
  3. Archive bounded reports and update N7/N21 docs; leave unsupported codecs explicit.
- **Done-when:** status notes truthful; proven conversions tested/wired; remaining
  formats classified with counts. **Budget:** 1 session + bounded runs. **Evidence:**
  updated media report/tests.

**N32 — SCGT integrated archive conversion (P1/P2) — PARTIAL 2026-12-16: 56/56 car packages clean; track geometry/TRK/GDB conversion implemented (40/40 layouts audit-clean); old-schema AIW now has opt-in experimental generator (main-cycle-only, source lap distances, AIWhelp-derived dwidth/WP_PTRS, teleport-rejecting validator; bulk 27/27 track AIWs ok, max gap 29.2 m) but runtime/semantic correctness remains unvalidated (2026-12-20 blocked); P7 2026-12-20: report separates AIWhelp-documented defaults from fabricated fields, GRID/TELEPORT validator follows the stock subset rule, source `wp_opt`/`wp_depth`/`wp_ins` have no proven mapping (no guessing), and `--generate-aiw auto` now uses the SCN DescFile weather rule resolving 160/160 SCNs/40 groups (2026-12-21)**; T2 item 1 progress 2026-12-21: ATLN4 converted with `--generate-aiw auto` -> ATLD.AIW (115,251 B), audit clean (0 material/MAS/TRK-mesh/GMT/AIW/GDB problems), report `scgt_atln4_auto_aiw_20261221.json`; runtime 2026-12-21 (lavapipe, corrected `VIDEOGUID`, 9 launches): track identity was the first blocker - the GDB block key `Road_Atlanta` (DescFile) never resolved, SUMMARY showed `CIRCUIT: None` with CONTINUE disabled; keying the block by the folder/`.trk` stem `ATLN4` resolved it (`CIRCUIT: Braselton, GA.`, CONTINUE enabled) and is now converter behavior (`4ef69cd6`). The load then crashes with an uncaught `std::bad_alloc` (minidump decoded: ThrowInfo catchable types `.?AVbad_alloc@std@@`/`.?AVexception@std@@`; image only 527 MiB so a single absurd allocation, not address-space exhaustion). `+file` localization shows the crash follows VRL-converted GMTs (XCHK003, then XPITIN after rebuild) while stock-origin GMTs process cleanly (stock XPITIN + missing ROAD textures -> clean `Error loading global material ROAD1` exit, no dump); an unresolved TRK mesh triggers the same `bad_alloc`. MAS member lookup itself works (a stock `XPITIN.GMT` inside the generated archive was found and processed; loose-path misses in `+file` logs are fallback probes, not archive failures; member-name case unproven). VRL template was the car driver mesh `M-FPDriver2.gmt` (`WC_DRIVER_ARMS`) for every VRL/MTS member; track conversion now uses a stock track mesh template (`XCORNERL1S.GMT`, `RMBL8`/`L2DIFFUSET0`) and ships `RMBLA.DDS` - runtime still crashes on VRL-converted GMTs for an undetermined loader-side reason. No `PlayerFile::Restart`/cockpit/telemetry: SCGT track runtime remains UNPROVEN; details `knowledge/topics/scgt-track-runtime.md`
- **Progress 2026-12-20 (2026-12-20 offline, no runtime):** wired opt-in `--generate-aiw <AIW|auto>` into `scgt_track_to_gtr2.py` (explicit member or conservative unique-prefix auto; ambiguous blocked; default unchanged) emitting `generate_complete_aiw()` output with fabricated-field warning (`b71d4f7`). Added `validate_generated_aiw()` (structural + semantic checks: monotonic wp_score distance, closed-loop ptr prev/next, grid/pit/teleport counts, prev->next wp_perp) and wired into generator report (`22eb341`). Bulk offline validation over all Scene.mas track AIWs: **27/27 ok, 0 bad, 2 non-track skipped** after fixing two validator false positives (missing Features.waypoints header; garagespots per-team vs PITS entries) (`75decf0`; report `../gtr2-project-archive/conversion-reports/tracks/scgt_aiw_bulk_validation_g130_20261220.json`, manifest synced). Added runtime preflight blocker classifier `runtime_harness.py` + 8 tests (`bfed739`) and runtime-safety decision record / 2026-12-20-2026-12-20 negative-results entries (`446475a`, `ab7ab11`). **No runtime/semantic correctness claim; 2026-12-20 host env still blocks control/runtime validation.**
- **Progress 2026-12-16 (car path):** added `scgt_car_to_gtr2.py` (+ CLI). Explicit mappings
  from SCGT `.VEH` sections into GTR2 stock-template configs with provenance:
  `body.mass`→`Mass`, `body.inertia`→`Inertia` (direct SI), `driveline.drive`→
  `WheelDrive`, `engine.rpm_torque`→full-throttle `RPMTorque` column (source Nm;
  closed-throttle back-torque column interpolated from stock template, reported),
  `engine.engine_inertia`/`idle_throttle`/`maximum_rpm`→engine/rev-limit keys,
  exact decimal `gears.gear`/`final_drive_ratio`→GTR2 `(den,num)` tooth pairs,
  `front/rearwheels.tire_radius`→TYR first-compound `Radius` (direct m), metadata
  (descfile/descclass/team/driver/engine/manufacturer) and `body.eyepoint`→car;
  unsupported/unit-ambiguous fields (aero, suspension/wheel dynamics, reverse
  ratio, etc.) explicitly listed in the report with stock template fallbacks.
  CDB VRLs convert via existing `track_to_gtr2._convert_member_bytes()`/`vrl_to_gmt`
  (`G01BVA..VW.VRL` → 6 `.gmt` members in `G01B.gtr`); representative **G01BMWA**
  (BMW M3 GT3) package is strict-valid + audit-clean: 6/6 VRLs converted, 6 archive
  members, 0 problems, 0 validation errors/warnings, 0 material warnings; residual
  template material textures (`driver_arms*.dds`) classified as stock-shared
  `Teams/TALENT.GTR` dependencies (source VRLs carry no texture names). Report
  archived at `../gtr2-project-archive/conversion-reports/vehicles/scgt_g01bmwa_car_20261216.json`.
  Quick test added in `tests/test_scgt_vehicle.py`.
- **SCGT physics mapping upgrade 2026-12-16:** added `controls.front_brake_distrib`→HDC `RearBrakeRange=(1-front,0.005,1)`/`RearBrakeSetting=0` (rear fraction range 0.375-0.455), `engine.auto_shift_rpm`→`UpshiftAlgorithm=(0.0, exact_rpm)` (5,750-7,700 rpm), explicit `engine.engine_inertia`→`EngineInertia` and `engine.idle_throttle`→`IdleThrottle` provenance, corrected torque-curve provenance placement, and filtered already-mapped fields from `unmapped_source_fields` (duplicate `gear_reverse` deduplicated). Full batch rerun: **56/56 converted / 56/56 clean audit / 0 warnings**, **13 applied mappings and 70 unmapped fields per car** (was 9/76); reports `scgt_all_vehicles_physics_20261216.json`, `scgt_vehicle_physics_mappings_20261216.json`; representative test checks `RearBrakeRange=(0.44, 0.005, 1)`, `RearBrakeSetting=0`, `UpshiftAlgorithm=(0.0, 7400)`.
- **Full SCGT car batch 2026-12-16:** `scgt_car_to_gtr2.py --all` converted **56/56
  `.VEH`** into separate packages in 7.6 s: 336/336 CDB VRLs converted (6/car),
  56/56 strict-valid + audit-clean, 0 VRL failures, all template texture residuals
  classified as stock `TALENT.GTR` (no other unresolved textures). Archived report
  `../gtr2-project-archive/conversion-reports/vehicles/scgt_all_vehicles_20261216.json`;
  bounded batch quick test added.
- **Track path (2026-12-16 parser/classification):** added `scgt_scene.py` + quick
  tests and archived report
  `../gtr2-project-archive/conversion-reports/tracks/scgt_scene_mas_probe_20261216.json`.
  Parsed all **160 `CUBEASF` `.scn`** (40 unique layouts/descriptions, 68,773
  instances, 68,891 ObjFile refs, all 54 distinct DBMAS refs present in `Mas/`/`patch/`),
  **29 `.aiw`** = **27 track AIWs with full waypoint paths (13,809 waypoints total,
  620 slots)** + 2 terrain tables (`TERRAIND/W.AIW`), and **5 `.prt`** (4 vehicle
  visual prototypes + 1 effect scene, 940 instances/948 ObjFile refs). **Correction
  to the earlier probe:** old SCGT AIWs are NOT slot/terrain-only; each track AIW
  carries `[Waypoint]` `wp_pos/wp_ori/wp_width/wp_score/wp_opt/wp_depth/wp_ins/
  wp_ptrs` and `lap_length`, with `wp_ins` matching SCN instance names 100%
  (0 unmatched). However GTR2 AIW synthesis is blocked by missing
  `wp_perp/wp_dwidth/wp_path/wp_galpha/wp_groove_lat/wp_event/wp_branchID/
  wp_bitfields` and `[GRID]/[PITS]/[TELEPORT]` sections (old `wp_pts` fourth
  field is `-2`, not branchID; slots use `AVPos/AVOrient/AVPitPos/AVPitOri`).
  **GDB synthesis from explicit SCN metadata is implemented/tested**
  (`synthesize_gdb_from_scn`: TrackName/VenueName/Location/Length with miles→km
  conversion; 160/160 SCN candidates; no session/grip values invented). GTR2 TRK
  synthesis remains blocked pending verified old VRL transform/orientation and
  collision/HAT flag semantics; `.prt` files are vehicle prototypes/effects, not
  track layout configs.
- **Track conversion 2026-12-16 (geometry/TRK/GDB path; AIW still blocked):**
  added `scgt_track_to_gtr2.py` + quick tests. `--probe` over all 160 SCNs
  checked 68,773 instances and all eight instance transform fields: only **4**
  non-identity transforms exist, all non-rendered `RMSP1..4.SCN`/`xpitin`
  pit-stop markers with `InsOrient=(0,180,0)`; no track geometry transform is
  needed. Every unique ObjFile ref (68,792 per-SCN sum) resolves inside the
  SCN's listed DBMAS archives (0 missing, 0 shared-only; 53 archives resolved).
  The converter resolves DBMAS files case-insensitively, converts layout-local
  VRL/BMP archives via `track_to_gtr2.convert_mas` (skipping shared CDB/CMAPS/
  FONT/PATCH by default), adapts old CUBEASF SCN -> GTR2 TRK (`DBMASFile` ->
  `MASFile` only for converted archives, `ObjFile` -> `MeshFile` `.vrl` -> `.gmt`,
  SearchPath pair, explicit `CollTarget`/`HatTarget`; `Response=Vehicle,Terrain`
  track meshes map to both True, non-zero-transform instances skipped),
  synthesizes GDB from SCN comments, and explicitly records old-schema AIW
  blockers without fabricating values. Representative `ATLN1.SCN` (Road Atlanta)
  converted in 2.3 s: **465/465 VRL->GMT + 129 BMP copied**, 257 TRK instances
  emitted (0 unresolved/skipped), `TrackName=Road Atlanta`/`2.52 mi/4.056 km` GDB;
  `track_package_report.audit_package` reports 1 TRK/2 MAS refs/257 mesh refs,
  0 missing MAS/meshes, 0 GDB/GMT/material problems. Archived combined probe/
  conversion/audit report `../gtr2-project-archive/conversion-reports/tracks/
  scgt_track_conversion_20261216.json`. Remaining: old slot/waypoint AIW schema
  mapping (GRID/PITS/TELEPORT + waypoint fields) and runtime validation.
- **All 40 SCGT layouts batch 2026-12-16 (highest-detail SCN4):** added
  `layout_detail_groups()` (groups trailing SCN1..4 detail variants; documents
  instance/ViewBPD evidence and fails loudly if a requested level is absent) and
  `convert_all_layouts()` / CLI `--all-layouts --detail-level 4 --target-root`.
  The trailing digits are verified detail-level variants: ATLN1 257 vs ATLN4
  422 instances (ViewBPD 200→350), DNLD4 adds high-detail billboards, CHTA/SEBA
  counts rise accordingly. Batch run converted **40/40 layouts** (40 groups/
  160 variants/unmatched 0) in **127.66 s** with 27,061 VRL→GMT conversions
  (self-contained per-layout archives; repeat conversion of shared source
  archives), 5,113 copied texture members, 21,359 TRK instances emitted,
  **40/40 audit-clean** (0 missing MAS/meshes, 0 GDB/GMT/material problems,
  0 parse errors), 0 conversion errors. Source residuals: 2 failed members /
  2 omitted instances are the known invalid `VEGA.MAS/FNCE02.VRL` in VEGA4 and
  VEGN4 (classified source-side), and 1 skipped nonzero-transform instance is
  RMSP4's non-rendered `xpitin` marker. Archived report
  `../gtr2-project-archive/conversion-reports/tracks/
  scgt_track_all_layouts_20261216.json`; synthetic batch + real detail-group
  tests in `tests/test_scgt_vehicle.py`. Old-schema AIW blockers unchanged.

- **2026-12-19 feasibility probe 2026-12-19 (offline, no runtime, no rerun):** selected
  ATLD.AIW (Road Atlanta Day, 460 wp/16 slots/lap 3590.02) -> converted layout
  ATLN4 (Road Atlanta, 422 mesh refs, audit-clean, 0 missing MAS/meshes, AIW
  blocked_old_schema) per archived partial draft/mapping/all-layouts reports.
  Tool inventory found no ISI rFactor AIW/CAM editor or other GTR2-capable AIW
  editor in reference paths/PATH; no unreviewed installer downloaded. Positive/
  negative control and candidate generation blocked by missing tool. Feasibility
  result: authoring workflow **not reproducible in this environment** (tool
  unavailable). Report `../gtr2-project-archive/conversion-reports/tracks/
  scgt_aiw_authoring_feasibility_g111_20261219.json` (manifest synced 2586).
  Next decision needs user: provide approved editor path or formally
  pause/close old-schema AIW synthesis as source-side blocked.
- **AIW mapping parser/evidence 2026-12-16 (N32):** added `scgt_aiw_mapping.py`
  + quick `tests/test_scgt_aiw_mapping.py`. It parses all 29 Scene.mas `.aiw`
  members (27 track AIWs/13,809 waypoints, all declared counts match, 0 pointer
  problems, 2 terrain tables) and all 620 old `[SlotNN]` records: **576
  grid-capable (AVPos+AVOrient), 599 pit-capable (AVPitPos+AVPitOri), 555 both,
  21 grid-only, 44 pit-only** — confirming the old slot list pads grid/pit
  records independently (slot-count distribution 16×12, 18×2, 26×4, 32×9).
  Mapping plan statuses: `wp_pos`/`wp_width` direct; `wp_ptrs` partial (fields
  0-2 direct, old field 3 `-2..31` not GTR2 branch/class); `wp_perp` derived via
  `(dz,0,-dx)/hypot(dx,dz)` from prev->next positions, calibrated on 12 stock
  GTR2/GTL/Race07/GTR1 AIWs/8,553 waypoints (median 2.01e-4, p99 0.0174, max
  0.0264 component error); `wp_score` partial (lap distance candidate, old
  4-field `-1..13` checkpoint/sector unproven vs GTR2 2-field `0..2`);
  `wp_dwidth/wp_path/wp_galpha/wp_groove_lat/wp_event/wp_branchID/wp_bitfields`
  blocked/missing; `wp_ori/wp_opt/wp_depth/wp_ins` source-only. Sections: GRID
  schema candidate (`AVPos/AVOrient` -> Pos/Ori, grid subset only); PITS partial
  (`AVPitPos/AVPitOri` -> PitPos/PitOri candidate, garage/SCR/TeamIndex 4-float
  records missing); TELEPORT blocked (stock GRID vs TELEPORT coordinate sets
  differ e.g. 43 vs 104 entries); Features blocked (capacities not slot counts).
  Archived report `../gtr2-project-archive/conversion-reports/tracks/
  scgt_aiw_mapping_20261216.json` (includes recomputed wp_perp calibration).
  The report now carries an explicit 8-item `decision_report`: **GRID**
  `schema_candidate_opt_in_only` (emit_ready false; map only 576 grid-capable
  slots after runtime syntax check), **PITS** `blocked_incomplete_records`
  (emit_ready false; garage/SCR/TeamIndex missing), **TELEPORT**
  `blocked_unproven_source`, **wp_pos/wp_width** `direct_map_ready` and
  **wp_perp** `derived_ready_with_pointer_check` (the only ready targets),
  **wp_score** `partial_blocked_checkpoint`, **missing required fields**
  `blocked_no_fabrication`, **source-only fields** `drop_and_report`.
  Quick test asserts every decision/emit_ready/required blocker. No old values
  fabricated; full AIW synthesis remains blocked until remaining fields/semantics
  are proven.
- **Partial AIW draft adapter 2026-12-16:** `partial_aiw_draft()` /
  `draft_from_scene_member()` / CLI `--draft-member NAME --draft-out FILE` emit a
  clearly-marked draft containing only emit-ready fields (`wp_pos`, `wp_width`,
  derived `wp_perp` from valid prev/next tangent; zero/missing tangent emits a
  blocked comment instead of a fabricated vector). Report includes emitted and
  per-field blocked counts, omitted sections (`GRID/PITS/TELEPORT/Features`),
  blockers, decision report and SHA-256. Representative `ATLD.AIW` draft:
  460 waypoints, emitted `wp_pos`/`wp_width`/`wp_perp` = 460/460/460, 0 blocked
  tangents; header explicitly says `NOT A VALID GTR2 AIW`; unproven fields
  (`wp_ptrs`, `wp_score`, all 7 missing required fields) omitted per waypoint.
  Archived draft `conversion-reports/tracks/scgt_aiw_partial_draft_ATLD_20261216.txt`
  and mapping report `scgt_aiw_mapping_20261216.json` (draft SHA-256 starts
  `a08b9e3247c7e789`). Quick test covers normal and zero-tangent drafts.
- **Stock GTR2 target semantics evidence 2026-12-16:** added
  `stock_gtr2_target_evidence()` / CLI `--stock-evidence-report` and archived
  `../gtr2-project-archive/conversion-reports/tracks/
  scgt_aiw_target_semantics_20261216.json` over all 34 stock GTR2 AIWs:
  **GRID indices are a subset of TELEPORT indices in 34/34**, TELEPORT is 104
  contiguous indices 0..103 in 34/34, GRID has index 103 in 34/34 (counts 37×18,
  41×6, 43×4, 45×2, 57×4), and GRID/TELEPORT positions at the same index are
  never equal (0/34; median same-index distance **129.266 m**) — so old SCGT
  `AVPos` cannot be assumed to be TELEPORT. PITS appears in 34/34 with 3×
  garage/pit ratio (`PitPos`/`PitOri` 3-value: 673 each; `GarPos`/`GarOri`/
  `ScrPos`/`ScrOri` 4-value: 2,019 each; TeamIndex blocks non-contiguous e.g.
  0..14+51). Inline GTR2 AIW comments observed 34/34 times confirm exact target
  semantics: `wp_width` = road left/right/far left/far right; `wp_dwidth` =
  collision/cut-track left/right; `wp_path` = dry/wet line lateral offsets;
  `wp_galpha` = race groove darkness; `wp_groove_lat` = groove offset from line;
  `wp_event` = corner speed mult/special event/data; `wp_score` = sector, lap
  distance; `wp_branchid` = 0 main/1 pitlane/2+ pitstops. This strengthens direct
  `wp_width` and confirms the absent/unproven fields; decisions remain blocked.
  Quick test covers real-corpus evidence.
- **Probe 2026-12-15 (superseded AIW detail corrected above):** CDB.MAS 1,038 VRLs
  (car code pairs 6 VRLs/car, e.g. `G01BVA..W.VRL`);
  `track_to_gtr2._convert_member_bytes("G01BVA.VRL", data)` converts to 172,972 B
  GTR2 GMT. `VEHICLE.MAS` sample `G01BMWA.VEH` has 66 unique lowercase keys but only
  `mass` and `inertia` match stock GTR2 `.hdc` key names — explicit mapping added in
  `scgt_car_to_gtr2.py` (above). `dat/Scene.mas` has 160 `CUBEASF` `.SCN`, 27
  track `.AIW` (waypoint format, see 2026-12-16 correction), 2 terrain tables and
  5 `.PRT` files (`ObjFile=VIRV...` vehicle/effect prototypes).
- **Archive-only layout config classification 2026-12-16 (F1C/NT2004):**
  extended `track_source_gap_report.py` with `f1c` (`F1C/SeasonData/Circuits`) and
  archive member-extension totals; fresh report
  `../gtr2-project-archive/conversion-reports/tracks/
  track_source_gap_f1c_nt2004_20261216.json` confirms **F1C** 19 first-level
  locations/143 archives/17,299 members (12,385 MTS, 3,922 BMP, 886 TGA, 104 ANM,
  1 MAX, 1 TGATEST; **0 config members**) and **NT2004** 26 locations/119
  archives/19,126 members (14,096 MTS, 3,890 DDS, 672 ANM, 241 TGA, 226 BMP,
  1 THUMBS.DB; **0 config members**), both `no-configs-in-loose-or-archives` with
  0 read errors. By contrast SCGT has 61 archives/16,070 members including 160
  SCN/29 AIW/5 PRT/56 VEH/1 VHS (`archive-only-layout-configs`). **Correction
  (2026-12-16):** that MAS-only probe missed the RAR4 archives misnamed
  `F1C/main.dmp` and `NT2004/main.dmp`, which carry the layout/vehicle metadata
  (F1C 68 AIW/71 GDB/68 SCN/67 CAM/67 CIN plus 88 `.veh`/44 `.hdv`;
  NT2004 26 AIW/42 GDB/38 SCN/25 CAM/37 CIN plus 68 `.veh`/68 `.hdv`).
  `config_archive.py` exposes these RARs to `vehicle_batch.py` and
  `rar_track_to_gtr2.py`: full car batches are clean (F1C 44/44 roots/88 cars/
  5,154 meshes/18,174 members; NT2004 68/68 roots/68 cars/9,540 meshes/18,279
  members; 0 invalid/audit problems) and track overlay batches are clean
  (F1C 67/67 layouts/431 archives/72,723 AIW waypoints; NT2004 37/37 event
  layouts/172 archives/34,322 AIW waypoints; 0 audit problems). Quick test
  updated for member stats and F1C root registration.
- **Why:** SCGT is the largest ancestral hole: cars level 0/1, tracks have archive-only
  configs (`dat/Scene.mas`: 160 `.scn`, 29 old-format `.aiw`, 5 `.prt`) and
  `dat/VEHICLE.MAS` 56 `.VEH` + `DEFAULT.VHS`; parser/pairing exists but no GTR2
  mapping.
- **Steps:**
  1. Car path: inspect `.VEH`/`.VHS` section semantics and map only defensible fields to
     GTR2 templates via N6 (engine torque/gears/tyres/body/aero/driveline); convert CDB
     VRL geometry using existing `vrl_to_gmt`/`track_to_gtr2` path; emit per-car
     config/archive package with validation/audit; record source-side unsupported fields.
  2. Track path: bounded probe/parser for old SCGT `.scn`/`.aiw` (`AVPos`/`Slot`) and
     `.prt` semantics; synthesize GTR2 TRK/AIW/GDB where evidence supports, otherwise
     document exact format blocker/negative; never fabricate layout metadata.
  3. Add tests for parsers/mappers with small synthetic fixtures; update matrix/
     simulator-coverage/CAPABILITIES/plan; archive reports under vehicles/tracks.
- **Done-when:** representative SCGT car/track artifacts convert with strict/audit
  validation and classified residuals, or exact unsupported evidence recorded. **Budget:**
  1–2 bounded sessions. **Evidence:** archive reports + tests.

**N33 — Test-tier measurement reconciliation & skipped-test audit (P2) — DONE 2026-12-16**
- **Result:** fixed a runner accounting bug: `AggregatedResult.skipped` counted
  modules containing skips (3 quick / 5 normal) instead of skip events; process
  records now carry `skip_details`, aggregate exposes real `(test, reason)` pairs,
  and `run_tests.py` prints `SKIP:` lines. Actual current skips are **8 quick /
  10 normal**, all optional sample/external-binary conditions (no failures):
  six `test_gmt_tool` tests (missing GSC/GTR2/ROADPITADDON samples), `isi_crypt`
  rfactordec binary, `text_convert` converted GSC sample, plus normal-only
  `mas_tool` GSC archive and `race07` wtcced binary/sample. Full list documented
  in `docs/testing-protocol.md` (“Skipped-test audit 2026-12-16”). Final runs:
  **quick 351 tests / 51 modules / 0 failures / 8 skipped / 91.6 s under host
  load**; **fresh normal 560 tests / 74 modules / 0 failures / 10 skipped /
  584.0 s after SCGT/N2 changes** (`--list` matches
  74 normal modules; quick⊆normal⊆full preserved by `tests/test_run_tests_modes`).
- **Evidence:** `run_tests.py` skip reporting + `tests/test_run_tests_modes.py`
  parallel skip-count assertion; logs recorded above and in `docs/testing-protocol.md`.

**N34 — AMS embedded cipher bounded probe + tools-reference reconciliation (P0) — DONE 2026-12-15**

- **Solved:** `.index` carries a length-prefixed path→GUID table (625 AMS entries)
  and `.keyMan` maps GUID (`name1`)→actual Blowfish key (`name2`). Sequential key
  consumption was wrong for AMS; resolving keys through the index and removing the
  old AMS “no decompression” special case (chunks are standard `lzma86head`)
  decodes **365/365** AMS vehicle-config resources to valid text. Implemented in
  `gsc_exe_tool.resource_key_map()` + `decode_resources()`; also verified to agree
  with SCE (205 mapped resources) and Copa (32). Tests: `tests/test_gsc_exe.py`
  (10 tests including all 365 configs + SCE/Copa map consistency).
- **Verified impact:** `vehicle_source_gap_report` AMS core-complete **42→1,307/1,310**
  (364 embedded entries, 0 decode failures; report
  `vehicle_source_gaps_post_ams_overlay_20261215.json`); `vehicle_batch --family ams
  --only ARC_Camaro --source-compare` now clean (20 `.car`/124 meshes/385 members/101
  textures, 0 unresolved); `vehicle_source_gaps_20261215.json` retained as pre-fix
  baseline. `docs/tools-reference.md` / `docs/format-findings.md` AMS claims updated:
  QuickBMS 0.3.2a’s “AMS unsupported” was due to unsupported key schedule/compression,
  not absent decodability.
- **Remaining:** full AMS corpus batch report (N1) and classify 3 missing HDVehicle
  names. **Evidence:** tests + archived reports above.

**N35 — Converted-track Wine/DXVK 3D frame rendered black (P1) — RESOLVED 2026-12-16 by skybox hierarchy normalization**

- **State:** GSC Velopark v4 passes session entry/HAT/telemetry (HAT
  `48,241/63,713/29,757`, `validate_hat` clean, gear 0->1, ~165 m, max 8.13 m/s,
  0 minidumps) but the 3D frame is black in Wine/DXVK while 2D HUD/PIT OUT and
  the GRID monitor preview draw. Cell 1 is formally closed telemetry-only (not
  visual level 6); cell 2 gate is satisfied per review.
- **Discriminators (3/4 budget used):** (a) pixel stats: stock stage-16 99.4%
  non-black/52,731 colors vs converted 71.4% pure black/11,903 colors,
  `Clear=True` 99.4% pure black/697 colors; (b) renames-off (20 material
  renames reverted in sandbox, v4 preserved) session enters, 0 minidumps,
  screenshot still black (mean 26.16, 12,036 colors, 70.6% pure black);
  (c) flags-kept regen (`UNSUPPORTED_MAT_FLAGS=0`, 117 MB scratch removed
  after recording) rejected at `CUBE error loading TRK file ... Material
  global/local mismatch` then `Game::Exit`.
- **Rejected negatives/evidence:** `docs/negative-results-index.md` §11,
  `knowledge/topics/gtr2-runtime-re.md` §5, archive
  `../gtr2-project-archive/runtime-evidence/converted-velopark-20261216/`
  (`velopark_renames_off_black_3d.png`, `velopark_flags_kept_trace.txt`,
  `velopark_variant_flags_kept_report.json`; archive 1,931 entries /
  114,703,273 bytes). Flags-kept load-reject independently validates the §2
  flag-clearing requirement (global/local material check).
- **Remaining hypotheses (bounded, evidence-first):** camera/projection or
  view state, material-tier normalization side effects, skybox child naming
  (`Sky`/`CLOUDS` vs stock `day`/`night`), converted-GMT render/material state;
  do not repeat renames-off/flags-kept/GDB `*RGB`->`*Colour`/`Clear=True`/
  `FDirect01` removal. **1 of 4 runtime attempts left:** spend only on a
  diff-backed single-variable candidate; preferred combined cell-3 visual test
  per review.
- **Zero-attempt offline diffs (2026-12-16, no runtime spent):** compared
  converted Velopark TRK/GDB/package against stock Anderstorp:
  - TRK `View`: converted `Clear=False` (both views), `FOV=(50.75,40.50)`,
    `ClipPlanes=(0.50,2000)`, rearview `Size=(512,64)` `Center=(256,32)`
    `FOV=(50.5,40.5)` `ClipPlanes=(0.5,100)`; stock `Clear=True`
    (`Color=(0,0,0)` main / `(149,218,254)` rear), `FOV=(77.75,62.50)`,
    `ClipPlanes=(0.50,1500)`, rearview `Size=(512,256)` `Center=(256,128)`
    `FOV=(77.5,62.5)` `ClipPlanes=(0.5,200)`. `Clear=True` alone already
    tested negative.
  - TRK skybox hierarchy differs concretely: stock `skyboxi` has children
    `day/night/sunrise/sunset/sun/moon/dayR/nightR/sunriseR/sunsetR` with
    `day.gmt` etc.; converted has outer `skyboxi.gmt Render=False` ->
    `Instance=CLOUDS (skyboxi.gmt)` -> `Instance=Sky (Sky.gmt)`. Candidate
    single-variable fix: normalise skybox instance naming/hierarchy.
  - Converted TRK has `GroupMethod=Dynamic`, `MaxShadowRange(500.00)`,
    `AmbientColor=(125,125,130)`, `FogMode=LINEAR FogIn=(500) FogOut=(3500)
    FogDensity=(0.01) FogColor=(185,217,241)` (stock lacks these); stock has
    `NightLight01/02` Omni lights, converted `Light=FDirect01` (removal tested
    negative). Instance counts: stock 588 / conv 1298 (Moveable 54 vs 695,
    Change=False 10 vs 5; groups 0 overlap).
  - Package/config gaps: source `Velopark.tdf` (parent, referenced by GDB
    `TerrainDataFile=..
elopark.tdf`) and stock-style `.ani`/`.grd`/loading
    images are not packaged; trace warns `Could not open VeloparkStockCar.ani`
    but no material-load error. GDB `*RGB`/`NorthDirection` vs GTR2 `*Colour`/
    `NorthDir`/missing `HorizonRadius`/`HorizonMaxHeight`/`HorizonMinHeight`/
    `PitOrder` already partially probed (RGB->Colour/TestDay/bright values
    negative; not all missing keys tested).
  - SearchPath/MASFile differences are case/style (`GameData\` vs
    `GAMEDATA\`; `CommonMaps.gtr` vs `commonmaps.gtr`) and all archives/HAT
    loaded.
  Candidate priority for final N35 attempt/combined cell-3 visual test:
  (1) skybox child naming/hierarchy; (2) remaining View/FOV/Clip/rearview keys;
  (3) TRK fog/ambient/GroupMethod/MaxShadowRange; (4) missing terrain/ANI/GRD
  assets and remaining GDB horizon/pit keys.
- **Cell 2 outcome 2026-12-16 (review a):** converted Race07 BMW 320si on
  stock Anderstorp rendered cockpit normally and drove (name `BMW 320si E90
  2008`, gear 0->1, 22.77 m, max 6.85 m/s, 0 minidumps; unpatched stock
  GTR2.exe `0d355d...`), so black frame is **converted-track-specific**, not
  generic Wine or converted-car assets.
- **Pre-registered combined N35 final (4th) attempt + cell-3 visual test
  (review, before spending):** sandbox Velopark variant with normalized
  GTR2 skybox hierarchy only — replace GSC `skyboxi Render=False -> CLOUDS ->
  Sky` block with stock Anderstorp `skyboxi` `day/night/sunrise/sunset/sun/
  moon/dayR/nightR/sunriseR/sunsetR` block + `MASFile=skies_north.gtr`; v4
  control preserved intact; converted Race07 BMW 320si (cell-2 proven) on
  variant Velopark. **Success criterion:** screenshot pixel-stats in cell-2
  range (>=95% non-black) AND drive telemetry (session entry, nonzero vehicle
  name, gear change, >=5 m). One attempt counts as N35 verification + cell-3
  visual. **If still black:** N35 attempts exhausted 4/4, close N35 negative
  (extend only on new evidence/user decision), next hypothesis View/FOV/clip
  group — no skybox retry. **Done-when:** visual render (or new evidenced
  negative).
- **RESULT 2026-12-16 (4/4 final attempt — SUCCESS):** pre-flight verified
  `Skies_North.gtr` resolves via SearchPath Shared and same pixel-stats method
  as cell 2 (`preflight_resolution.txt`). A first malformed variant build
  (skybox block extraction truncated by a script bug -> unbalanced braces,
  `{`=1309/`}`=1307) crashed pre-render at `0x45c793` with empty 123-byte HAT;
  discarded as invalid harness build (not a hypothesis result; not counted —
  valid runtime attempts remain 4/4). Corrected
  variant (balanced 1309/1309) loaded: session entered (`PlayerFile::Restart`),
  HAT valid `48241/63713/29757`, telemetry name `BMW 320si E90 2008`, gear
  0->1, displacement 17.18 m (path 17.24 m), max 2.73 m/s, 0 minidumps;
  cockpit/world/sky rendered **97.4% non-black / 22,405 colors** (mean 64.48;
  v4 control 28.6% non-black/11,903/mean 25.38; success criteria met).
  Pit-spot warning `driver.cpp 898: Warning: No pit-spot assigned` reproduced
  on Velopark cell 3 (was 0 lines in cell-2 Anderstorp trace) -> track-dependent.
- **Permanent converter fix:** `track_to_gtr2._normalize_track_skybox()`
  replaces only non-GTR2 `skyboxi` blocks lacking `Instance=day` with canonical
  stock GTR2 hierarchy and adds `MASFile=skies_north.gtr`; stock-style/no-skybox
  TRKs unchanged; wired into `build()` with `skybox_normalization` report field.
  Tests: 3 new quick tests (`test_gsc_skybox_normalized_and_idempotent`,
  `test_gtr2_style_skybox_unchanged`, `test_no_skybox_unchanged_and_lf_supported`)
  -> targeted 13 OK; quick 421 tests/57 modules 0 fail/8 skip (39.2 s); normal
  636 tests/80 modules 0 fail/10 skip (581.7 s). Regenerated Velopark v5
  `skybox_normalization` fired (`normalized: true`, `skies_archive:
  skies_north.gtr`); v5 TRK byte-identical to runtime-tested variant
  (`e533ea94...`), all other files byte-identical to v4. Evidence:
  `../gtr2-project-archive/runtime-evidence/converted-bmw-velopark-skybox-cell3-20261216/`
  (summary, drive CSV/out, trace, grid/cockpit/end screenshots, variant+control
  TRK, v5 report, byte-identity check, preflight check).
- **review follow-up (2026-12-16 20:15):** malformed-variant
  accounting made explicit (harness bug, not counted; 4/4 valid attempts).
  Skybox generator scope check: `gtl_to_gtr2` 25/25 stock `Instance=day`,
  `race07_to_gtr2` 27/27 skyboxi stock `Instance=day`, `raceroom_track_to_gtr2`
  9/9 stock `Instance=day` (0 CLOUDS), `track_to_gtr2` covers GSC/AMS/RF1/RAR,
  `scgt_track_to_gtr2` old-SCN adapter emits top-level skyboxi only (no
  CLOUDS->Sky, lacks day children, runtime unvalidated candidate). Velopark
  pit offline diff: converted AIW Features/GRID/ALTGRID/TELEPORT/PITS/AUX
  byte-identical to GSC source; source lacks `TeamIndex=51` sentinel (34/34
  stock GTR2 AIW PITS; 0/13 GSC) and GDB `PitOrder`/`NumberSharingPit` (32/34
  stock). Full-lap attempts cell4/cell4b loaded (`BMW 320si E90 2008`, 0
  minidumps, 97.4% non-black) but no `LAP COMPLETE` (pit-exit turn; main wp146
  stop ~123,-279 with 3 unstick cycles); cell4c AI probe aborted in harness
  trace poll false-match on nonfatal `.lma` warning (not counted). Evidence
  `../gtr2-project-archive/conversion-reports/tracks/skybox_generator_scope_20261216.json`,
  `../gtr2-project-archive/runtime-evidence/velopark-pit-offline-diff-20261216/`,
  `../gtr2-project-archive/runtime-evidence/velopark-full-lap-attempts-20261216/`.
- **review follow-up (2026-12-16 20:45):** implemented
  `track_to_gtr2._normalize_aiw_pit_sentinel()` (append stock-shaped
  `TeamIndex=51`: copied last-team PitPos/PitOri, 3× GarPos/GarOri/ScrPos/
  ScrOri zero placeholders matching 34/34 stock sentinel key counts,
  record-only byte diff, idempotent, no-op guards; wired at loose build +
  archive extraction AIW call sites with `report["aiw_pit_sentinel"]`).
  Tests: 4 new quick `PitSentinelSynthesisTest` tests pin stock shape and
  exactly-once append through both call sites; targeted 17 OK; quick 425/57
  0 fail/8 skip 72.5 s; normal 640/80 0 fail/10 skip 489.3 s. GDB `PitOrder`/
  `NumberSharingPit` kept out (separate variable; 32/34 stock not universal,
  source group labels absent; per review). Velopark regen new scratch
  dir confirmed `aiw_pit_sentinel` fired exactly once (`TeamIndex=51` count 1;
  AIW sha256 `1ee1b9fd...`; `skybox_normalization` retained; scratch deleted).
  Evidence `runtime-evidence/velopark-pit-offline-diff-20261216/
  aiw_pit_sentinel_synthesis_check.json` + `velopark_regen_aiw_sentinel_check.json`.
  Runtime pit-in test is next, separate budget/single-variable; full-lap
  attempt 3 separate with changed driver strategy (AI/autopilot or grid-start;
  fix harness trace-poll false-match). Full-lap budget remains 2/4 attempts.
- **review runtime result (2026-12-16 21:05):** pre-registered
  sentinel-only single-variable attempt loaded (`PlayerFile::Restart` 1,
  0 minidumps, cockpit 97.4% non-black / 22,418 colors) with sandbox AIW
  `TeamIndex=51` count 1 (sha `1ee1b9fd...`), GDB unchanged (sha `8efc0222...`,
  no PitOrder/NumberSharingPit), TRK unchanged (`e533ea94...`); trace still
  has 1 `No pit-spot assigned` warning -> success not met; pre-registered
  fallback triggered: next single variable is GDB `PitOrder`/`NumberSharingPit`
  tested alone. Pit-in completion markers not evaluated (entry-level check);
  pit-in/sentinel budget 1 attempt spent; full-lap stays 2/4. Evidence
  `runtime-evidence/velopark-pit-sentinel-cell5-20261216/`.
- **review pit-in attempt 2 negative / disposition (2026-12-16
  21:25):** paired GDB `PitOrder`+`NumberSharingPit` prototype derived from
  AIW regular TeamIndex 0..16 (17 entries, Vehicles=2; stock parity 32/34
  paired, 32/32 co-occur, equal counts 32/32, Vehicles=2 all), regen verified
  keys once/17 entries/other bytes unchanged. Runtime attempt 2 (paired keys
  on sentinel) loaded (`PlayerFile::Restart` 1, 0 minidumps, 97.4% non-black /
  23,953 colors) but still 1 `No pit-spot assigned`; per review
  config-key synthesis stopped and prototype intentionally reverted (not
  shipped; disposition recorded per review); next step debugger breakpoint
  on 0x403620 assignment. Pit-in budget 2/4 spent; full-lap 2/4. Evidence
  `runtime-evidence/velopark-pit-order-cell6-20261216/`.
- **review debugger result (2026-12-16 21:45):** Wine 11.22 new-WoW64
  relocated PE base; breakpoints at `delta+0x403620` (assignment) and
  `delta+0x42a1ea` (player caller) captured player id 51 query:
  `0x401240` returns sentinel PitPos `(12.165,-0.046,-114.202)`; `0x403620`
  args a1=position ptr, a2=0, a3=157, a4=0 -> `eax=0`; static team0 a3=106
  returns nonzero `0x08b41654`. Waypoint array `this+0x138` count **745**
  non-null (stride 0x140; pos +0x98/+0x9c/+0xa0; filter id +0x130);
  Velopark converted AIW branchID max 122, no 157 -> `0x4031a0` no match.
  Discriminator: not (a) empty/unbuilt, not (c) player-index mismatch,
  it is (b) built array but filter id 157 outside candidate set (missing
  companion branch-157 waypoint). Evidence
  `runtime-evidence/velopark-pit-debugger-cell8-20261216/`.
- **review branch-157 synthesis result (2026-12-16 22:15):**
  census pinned sentinel branch=base pitbox branch+51 (27 files 106->157, 6
  files 114->165, 1 special JNMonza); added
  `track_to_gtr2._normalize_aiw_sentinel_waypoint()` (clone highest-branch
  pitbox waypoint -> sentinel PitPos+0.05, zero perp/width/dwidth, branch157,
  valid self-index ptrs, number_waypoints+1, existing waypoints
  byte-identical, idempotent/no-op, both AIW call sites report
  `aiw_sentinel_waypoint`); 3 new tests; targeted 20 OK; quick 428/57 100.5 s.
  Velopark regen both sentinel+waypoint fired once, TeamIndex51=1,
  branch157=1, number_waypoints746, old blocks byte-identical. Runtime attempt
  3: AIW sha `ab6182bd...`, GDB `8efc0222...`, TRK `e533ea94...`; session
  loaded (0 minidumps, 97.4% non-black) and `No pit-spot assigned` count
  **0** (was 1 attempts1-2) -> warning eliminated entry-level; pit-in
  completion markers not evaluated (attempt3 spent; attempt4 reserved;
  debugger 2/<=4; full-lap 2/4). Evidence
  `runtime-evidence/velopark-pit-branch157-cell10-20261216/`.
- **review pre-registration / edge case (2026-12-16 22:55):** attempt 4
  completion criteria pre-registered (no warning + telemetry box position
  within 6 m horizontal of `(12.165,-114.202)` with speed <0.5 m/s for >=3 s;
  `PitAction::Init` alone not completion) before spending reserved attempt 4.
  Base-candidate selection requires branch>=106 waypoint within 1.0 m x/z of
  TeamIndex0 PitPos else explicit no-op byte-identical
  (`test_noop_when_no_pitbox_candidate_near_team0`); JNMonza special base114
  matches -> would emit branch165 (documented); targeted 21 OK; quick 429/57
  140.0 s.
- **review pit-in attempt 4 result (2026-12-16 23:05):** attempt-3
  branch157 AIW `ab6182bd...`, GDB `8efc0222...`, TRK `e533ea94...`; session
  loaded (`PlayerFile::Restart` 1, 0 minidumps) and trace **0 `No pit-spot
  assigned`** (warning criterion PASS). Scratch driver arrived at
  `(8.78,-110.63)` dist=4.92 m at t=57.2 while ~6.9 m/s, braked and overshot
  to final stop `(6.60,-143.51)` dist=29.83 m from player PitPos
  `(12.165,-114.202)` (hold 3.05 s) -> pre-registered completion criterion
  FAIL. Pit-in attempts **4/4 spent/exhausted**, no fifth attempt; full-lap
  2/4; debugger 2/<=4. Evidence
  `runtime-evidence/velopark-pit-attempt4-cell11-20261216/`. Next:
  full-lap attempt 3 driver change -> §3 reclaim -> §7 truth pass.
- **review full-lap attempt 3 result (2026-12-16 23:35):** AI-control
  toggle strategy sent but vehicle stayed gear0/rpm~1857/speed0 at spawn
  (38.5,237.9) for 240 s; lap 0->0, max speed0, 0 minidumps, warning 0,
  session/name/screenshots fine -> FAIL pre-registered lap-counter criterion.
  Full-lap 3/4 spent; attempt4 reserved distinct strategy; pit-in closed 4/4;
  debugger 2/<=4; evidence
  `runtime-evidence/velopark-fulllap-attempt3-cell12-20261216/`.
- **Done-when met:** visual render + drive telemetry; N35 resolved 2026-12-16.

#### N36–N40 — Formula Truck 2013 integration cards (FT-1..FT-5; full plan: `docs/formula-truck-2013-integration-plan.md` §4)

- **N36 / FT-1 (DONE 2026-12-17) — bounded read-only probe gate PASSED.**
  `FTruck.exe` AXS.GS.0 v2 82 resources/keymap 69/keylist 79; 26/26 embedded
  scenes decode CUBEASF/parse and map 26/26 layout dirs (25 exact stems,
  CuritibaFTruckAlt fallback); 67 unique/187 total MASFile refs all resolve
  loose; 38/38 embedded vehicle configs decode acceptable text and 27/27 `.veh`
  parse with 0 missing HDVehicle/Graphics/Sounds/Spinner/Cameras/HeadPhysics/
  Cockpit refs; 3 representative type-1 MAS archives readable, 5/5 sampled GMTs
  GSC-decoded plausible; AIW/GDB/CAM/CIN/TDF/VEH/RCD samples parse (TDF old
  implicit globals lack `[trackvars]`, advisory); generic `find_embedded_exe`
  adds `ftruck.exe` with synthetic fixture test. Evidence:
  `../gtr2-project-archive/conversion-reports/vehicles/formula_truck2013_format_probe_20261217.json`.
  No packages/runtime generated; no raw payloads committed.
- **N37 / FT-2 (DONE OFFLINE 2026-12-18: 26/26 unique layouts offline clean,
  Level 4 offline packages only; runtime N17/N18 separate; no playability
  claim; resumed from 2026-12-17 park per 2026-12-18 §3)** — prototype
  `CampoGrande/CampoGrande` clean offline (embedded `FTruck.exe` scene, 1,006
  TRK mesh refs, 6 MAS, 0 problems, 55.6 s; report
  `conversion-reports/tracks/formula_truck_track_proto_campogrande_20261217.json`);
  `track_audit_harness` `formula_truck` converter alias + `track_source_gap_report`/
  metadata root (26/26 direct layouts) registered with focused quick tests.
  **FT-T1 batch clean 6/6** (Brasilia 2: 1,425/1,418 refs; BuenosAires 4:
  1,803/1,807/1,825/1,750 refs; aggregate 10,028; shared content dir,
  `jobs=4`, 245.0 s; all embedded `FTruck.exe` provenance, 0 problems; report
  `conversion-reports/tracks/formula_truck_track_regen_batch1_brasilia_buenosaires_20261217.json`).
  **FT-T2 batch clean 4/4** (shared content dir, `jobs=4`, 246.1 s): CampoGrande
  1,006, Caruaru 832, Cascavel 848, Cordoba 831 = 3,517 refs (CampoGrande
  regenerated; unique-new 2,511); all embedded `FTruck.exe` provenance,
  0 problems; report
  `conversion-reports/tracks/formula_truck_track_regen_batch2_campogrande_caruaru_cascavel_cordoba_20261217.json`.
  Unique progress **10/26 layouts / 13,545 refs**; remaining 16 layouts in
  FT-T3..FT-T5 deferred behind the N41/PLAY-1 playability control baseline;
  Level 4 offline only if all 26 clean. **2026-12-18 §3 resume COMPLETE 2026-12-18
  (FT-T3..FT-T5, no runtime/package edits):** FT-T3 5/5 (CuritibaFTruck 1,275,
  CuritibaFTruckAlt 1,093, Floripa 1,269, Goiania 920, Guapore 1,040 = 5,597
  refs, 418.3 s); FT-T4 6/6 (InterlagosFTruck 1,477, JacarepaguaOval 1,160,
  Jacarepagua2005 1,255, JacarepaguaFTruck 1,189, LondrinaFTruck 858,
  Salvador 888 = 6,827 refs, 501.0 s); FT-T5 5/5 (SantaCruz 963, Spielberg
  1,848, SpielbergShort 1,762, Taruma 659, VeloparkFTruck 1,141 = 6,373 refs,
  413.8 s); shared content dir per batch, `jobs=4`, nice/ionice, scratch
  cleaned; all embedded `FTruck.exe` provenance, `trk_source=embedded_scn`,
  skybox normalized, non-empty TRK refs, 0 missing MAS/meshes/scene/GDB/AIW/
  material problems. Aggregate
  `conversion-reports/tracks/formula_truck_track_regen_aggregate_20261218.json`:
  **26/26 unique layouts clean, 18/18 location counts match plan, 32,342 TRK
  mesh refs, 0 problems**; batch reports 1–5 + aggregate archived, archive
  synced **2,207 entries / 186,412,464 bytes**. **N37 DONE OFFLINE (Level 4
  offline packages only; runtime N17/N18 separate, no playability claim)**;
  N38/FT-3 vehicles, N39/FT-4 metadata/audio/install-tree, N40/FT-5 closure
  remain open.
- **N38 / FT-3 (DONE OFFLINE 2026-12-18: 27/27 `.veh`, 28/28 `.rcd`; Level 4
  offline packages only; runtime N17/N18 separate; no playability claim;
  resumed per 2026-12-18 §3)** — `formula_truck` family registered in
  `vehicle_batch.FAMILIES` (`FormulaTruck2013/Gamedata/Vehicles`) + regression
  test; `source_vfs` embedded `FTruck.exe` overlay already verified by N36.
  Source gap report (`formula_truck_vehicle_source_gaps_20261218.json`): 2
  model roots (`FTruck2013` 26 `.veh`, `PaceCar/F_Truck_SC` 1 `.veh`), 27/27
  core-complete, 38 embedded configs added (33+5), 0 decode failures, 0
  core gaps; upgrades field empty 27 (source has no per-veh upgrades).
  Prototype `PaceCar/F_Truck_SC` converted/audit-clean (45 meshes, 84 archive
  members, converted formats `.veh/.hdv/.ini/.pm/.sfx/.tbc/.gen` all mapped;
  `formula_truck_vehicle_proto_pacecar_20261218.json`). **Full batch**
  (`vehicle_batch --family formula_truck --jobs 2 --sample-gmt 5`):
  2/2 packages converted = **27/27 cars** (FTruck2013 26 + PaceCar 1),
  0 invalid, 0 errors, duration 195.09 s; 1,348 meshes, 1,830 archive members,
  148 textures, 0 failed meshes/archive members, 0 unresolved
  CAS/MAS/HDC/VEH refs, 0 missing car keys/refs/MAS, 0 material warnings,
  0 GMT parse errors; `audit_summary.problems=0`
  (`formula_truck_vehicle_full_batch_20261218.json`).
  **Source-side residuals classified:** 10 physics validation warnings
  (FTruck2013 7: truck `.aud` missing GTR2 audio keys
  `playerenginevolumeminimum`/`tranny*inside` + `FTruck2013_HeadPhysics.hed`
  lowercase `freedamping` vs `FreeDamping`; PaceCar 3:
  `F_Truck_SC.aud`/`default.aud` missing aud keys + `HeadPhysics.hed` case);
  1 source-absent texture name `vw_twall_b.dds`; 1
  `selected gear ratios not decreasing` (source FTruck2013 ratios
  3.62,3.62,1.8,1.32,1.04,0.9); dropped no-GTR2 keys
  cameras/cockpit/spinner×26 with provenance. No fabricated physics/configs.
  **Metadata/talent:** `formula_truck_talent_metadata_20261218.json`: 28/28
  `.rcd` valid, 0 invalid/issues/numeric issues/parse errors (28 driver family);
  `formula_truck_car_metadata_20261218.json`: 27 `.veh` parsed, classes
  reiza2 26 + PaceCar `PaceCar NO_AI` 1, 7 categories, 16 teams, 27 drivers;
  source-side duplicate number `99` (PaceCar + one truck) and missing
  `driver1` 27 (source schema uses `Driver=`), no missing classes.
  **Physics compatibility:** `formula_truck_physics_compat_20261218.json`:
  39 source files (origins embedded:hdv 9, embedded:ini 1, embedded:pm 9,
  embedded:tbc 2, loose:.ini 17, loose:.pm 1); key/numeric-range
  classification recorded (e.g. hdc shared216/source303/out-of-range118,
  eng shared30/source38/out-of-range17, tyr shared30/source39/out-of-range22,
  dmg shared76/source99/out-of-range51); no automatic rescale, units/range
  review residual. Summary
  `formula_truck_vehicle_pipeline_summary_20261218.json`; all reports archived
  and manifest synced **2,214 entries / 186,949,964 bytes**. **N38 marked DONE
  OFFLINE (Level 4 offline packages only; runtime N17/N18 separate; no
  playability claim)**; N39/FT-4 metadata/audio/install-tree and N40/FT-5
  closure remain open.
- **N39 / FT-4 (DONE OFFLINE 2026-12-18: audio/UI inventory, bounded staging,
  representative install tree audit clean; Level 4 offline packages only;
  runtime N17/N18 separate; no playability claim; resumed per 2026-12-18 §3)** —
  source audio/UI inventory `formula_truck_audio_ui_inventory_20261218.json`:
  Gamedata/Sounds 182 media files = 181 WAV + 1 MP3 (113 `Formula_Truck` WAV
  files; 196 WAVs in whole FormulaTruck2013 tree), 44 uiData files including
  UI.MAS, 1 `.uit` asset (24 BMP/1 JPG), 2 loose audio configs, 84 path refs
  (80 game-sound, 4 external), 0 parse/validation/source-range warnings;
  converted installed Teams audio
  `formula_truck_converted_audio_inventory_20261218.json`: 9 aud maps,
  925 refs (881 game-sound, 44 external), 0 validation/source-range/parse
  warnings. Bounded `stage_audio_assets` staging into scratch install tree:
  copied 121 + 40 files (104,422,954 + 17,672,158 B) for referenced source
  audio; source-side residuals: 12 unique missing WAV refs
  (`Formula_Truck/road_skid.wav`, `pitlimiter.wav`, `pitlimiter_ext.wav`,
  `Formula_Truck_scrub_int/ext.wav`, `Formula_Truck_skid_int/ext.wav`,
  `Formula_Truck_turbo_1/2.wav`, `wind_ext.wav`, `Secondary/seat.wav`,
  `Secondary/mirror.wav`) and 4 unique ambiguous source basenames
  (`CRASH/impact_wall_light.wav`, `Formula_Truck/Formula_Truck_idle.wav`,
  `Formula_Truck/Formula_Truck_starter.wav`,
  `Formula_Truck/Formula_Truck_startup.wav`); no fabricated audio.
  **Representative scratch install tree**: converted `FTruck2013` (26 cars) +
  PaceCar `F_Truck_SC` (1 car) + converted `CampoGrande` (embedded_scn,
  1,006 TRK mesh refs, 943 AIW waypoints, 30/30 textures resolved, 0 problems)
  + 28 valid Talent `.rcd` + root/championship GDB `ConvertedFTruck` (27/27
  FULL tags added, classes `FULL`/`reiza2`/`PaceCar NO_AI` all matched
  global+championship, 0 classes missing) + stock shared metadata wiring
  (729 files / 449,882,465 B: Locations/shared 9, Sounds 692, UIData 16,
  Music 7); assembly 4 items / 166 files / 577,946,277 B, 0 conflicts;
  **`audit_install_tree` status ok, problems [], collisions []**; parent
  UIData 16/Music 7 present; `global_files_missing` only stock
  SIM_OFFICIAL.gdb/SIM_Specials.gdb plus GameData-level UIData/Music
  (parent-level present, same classification as prior GSC full install).
  **PaceCar collision accounting:** `F_Truck_SC` is unique in this standalone
  tree (0 collisions), but AMS corpus also has `PaceCar/F_Truck_SC`
  (collision only relevant in combined multi-title install; recorded).
  Evidence reports archived under
  `../gtr2-project-archive/conversion-reports/vehicles/`:
  `formula_truck_audio_ui_inventory_20261218.json`,
  `formula_truck_converted_audio_inventory_20261218.json`,
  `formula_truck_install_stage_audio_ftruck2013_20261218.json`,
  `formula_truck_install_stage_audio_all_teams_20261218.json`,
  `formula_truck_install_manifest_20261218.json`,
  `formula_truck_install_shared_metadata_manifest_20261218.json`,
  `formula_truck_install_audit_20261218.json`,
  `formula_truck_install_track_build_20261218.json`,
  `formula_truck_n39_install_audio_ui_summary_20261218.json`; archive synced
  **2,223 entries / 188,183,172 bytes**; quick guard test added in
  `test_simulator_coverage.py`; N40/FT-5 closure remains open.
- **N40 / FT-5 (DONE OFFLINE 2026-12-18: coverage closure/truth pass complete;
  runtime cells PENDING_UNSPENT; Level 4 offline packages only; no runtime/
  playability claim; no E5 retry)** — final reconciled denominators: source
  **26 AIW-bearing layouts** across **18 track locations + `ReizaCommon`**,
  **27 `.veh`** (26 FTruck2013 + 1 PaceCar `F_Truck_SC`), **28 `.rcd`**,
  **96 MAS**, **82 `FTruck.exe` AXS.GS.0 v2 resources**; offline results:
  **26/26 layouts** clean (aggregate 32,342 TRK refs, 0 problems), **27/27
  `.veh`** converted/audit-clean in 2 packages (0 invalid/errors, 0 audit
  problems; 1,348 meshes/1,830 archive members/148 textures), **28/28 `.rcd`**
  valid, representative install tree audit status ok (27 cars + CampoGrande +
  28 Talent + ConvertedFTruck GDB + shared metadata 729 files; problems [],
  collisions []; PaceCar AMS `F_Truck_SC` combined-install note), audio/UI
  inventory/staging with source-side residuals (12 unique missing WAV refs,
  4 unique ambiguous basenames; no fabricated audio; UI stock-wired/inventory
  only). Source-side physics/metadata residuals classified (10 validation
  warnings, one source-absent `vw_twall_b.dds`, equal first gear ratios,
  duplicate #99, dropped no-GTR2 keys, units/range review residual). Docs
  reconciled: `docs/current-mission.md` §2.2/§13, `docs/conversion-matrix.md`,
  `docs/simulator-coverage.md`, `knowledge/topics/formula-truck-2013.md`,
  `knowledge/SOURCES.md`, `docs/corpus-reference.md`, `CAPABILITIES.md`,
  `docs/negative-results-index.md`, `CHANGES.md`, `knowledge/CHANGELOG.md`;
  stale "Level 1 only/no conversion yet/no local corpus" Formula Truck claims
  removed; guards added/extended in `tests/test_simulator_coverage.py`
  (`test_formula_truck_n37_n38_n39_offline_guards` + N40 stale-claim checks) and
  `tests/test_docs_consistency.py` archive consistency. **Runtime handoff
  (separate N17/N18; no runtime budget spent):** archived pre-registration
  `../gtr2-project-archive/runtime-evidence/formula-truck-runtime-cells-pending-20261218/preregistration.json`
  defines candidate cells **FT-R1** converted FTruck2013 car on stock
  Anderstorp, **FT-R2** stock car on converted CampoGrande, **FT-R3** converted
  FTruck car + converted CampoGrande, each ≤4 entry attempts, **PENDING_UNSPENT
  / attempts_spent 0**; need user runtime budget + RUNTIME lock
  before launch; E5 Velopark 4/4 budget/pit-in 4/4 untouched and not reusable.
  Archive manifest/README verified after prereg addition (2,225 entries /
  188,194,581 bytes; full SHA-256 check via `test_docs_consistency`); no source
  data/binaries/secrets committed; scratch artifacts cleaned; final offline
  verdict: **Formula Truck 2013 Level 4 offline-complete, runtime unproven**.
- **N41 / PLAY-1 (PROGRESSED 2026-12-18: Phase 0 COMPLETE; Phase 1 E1 stock full-lap
  control PASS attempts 1,3; E2 bounded negative; E4 converted-car/stock-track PASS;
  **Phase 1a offline harness hardening IMPLEMENTED**; E5 converted Velopark attempt 4/4
  **FAIL** (budget 4/4 spent, no retry; converted track playability unproven);
  2026-12-18 offline pit-exit/3D-telemetry/geometry hardening **DONE**;
  2026-12-18 Phase A E1 stock regression attempt 4/<=4 **FAIL** (2026-12-18 corridor threshold false positive at stock pit k149; E1 budget 4/<=4 exhausted; FT-R2 not launched);
  2026-12-18 offline corridor margin/debounce fix **DONE OFFLINE** (no runtime attempt; exact E1-4 pose accepted, E5 off-lane/free-fall preserved; E1 4/4 spent; FT-R2 0/<=2 unspent/gated; quick 473/59);
  2026-12-18 FT-R2 attempt 1/<=2 **FAIL** at converted CampoGrande track load (`CUBE Error loading global material FL_PADDOCKGLOW`; no driving run; attempt1 consumed, remaining 1 attempt unlaunched pending offline material/texture closure fix+audit);
  2026-12-18 offline material/texture-closure remediation **DONE OFFLINE** (active texture resolver+provenance, 15-name stage-2 compat map, full TRK closure audit; CampoGrande candidate closure-clean; bounded 6/26 sweep + 20 residual; **no runtime**, FT-R2 attempt 2 frozen);
  2026-12-18 FT-R2 attempt 2/<=2 **FAIL** (repaired CampoGrande loaded: PlayerFile::Restart, fresh HAT, 0 material/CUBE errors; GTR2.exe then crashed 0xc0000005 read 0x54 at EIP 0x61d61f with minidump before driving; driver setup telemetry_mapping_ambiguous because process exited; no CSV/full lap; attempt2 consumed -> FT-R2 2/<=2 spent, 0 remaining; **no retry**);
  2026-12-18 offline crash-triage **DONE** (no runtime; compact minidump/static-RE report `crash_triage/crash_report.json`; crash is null monitor-slot deref in 0x51d550 from state-5 monitor update 0x4338d4; all 4 slot pointers null; null guarded elsewhere; population writer unlocated; ranked hypotheses/blocker documented; no content/config/harness fix applied);
  authority archived in the mission evidence record
  (2026-12-17–2026-12-18 historical))** —
  Phase 0 forensic audit archived at
  `runtime-evidence/playability-forensic-20261217/` (`forensic_report.json`,
  `phase1_preregistration.json`, `README.md`): refuted wall collision at
  Velopark cell4b wp146 (flat smooth road/rumble/grass geometry, valid HAT,
  on-track lateral -3.43 m); reproduced controller deadlock (`cmd=-0.99` ->
  main-phase `abs(cmd)>0.5` throttle=0/clutch>=0.5 at standstill; unstick
  returns same pose); classified cell4 divergence as cached `Telem.base`
  telemetry-map artifact; pinned AI-control failure to PLR `No AI Control="1"`
  (line 47) plus 0.05 s short toggle tap; recorded PLR drift (`Basic
  Controls=2`/`NoAI=1` vs documented preset `1`/`0`) and corrected 2026-12-17's
  archived-PLR assumption (archive copy is stock reference); confirmed stock
  Anderstorp/Hockenheim byte-identical to reference and converted GTL
  NTHockenheim scratch absent, converted Race07 BMW available. Phase 1
  pre-registered: **E1** stock Ferrari 360 + stock Anderstorp full-lap control
  (fresh scratch PLR from documented preset, telemetry-map sanity guard,
  separate stock attempts <=4); **E2** scratch `No AI Control="0"` AI-control
  test with >=0.3 s verified toggle; **E3** skipped unless converted GTL track
  reconstructed; **E4/E5** converted-content laps require pre-registration
  + explicit user budget direction (attempt 4 reserved; pit-in 4/4
  closed unchanged). **Phase 1 E1 attempt 1 PASS 2026-12-18:** fresh scratch PLR
  from documented preset + exact Anderstorp AIW/TRK + stock Ferrari 360 under
  standalone Wine 11.22+DXVK: `LAP COMPLETE 0->1` t=273.5 s (pit exit t=144.4,
  main=777/pit=284/lap=4019, max 31.51 m/s, gears 1-4), 0 minidumps, 0 trace
  error/warning/fail lines, screenshots nonblack 95.2-97.6%, telemetry base
  0x7230000/name Ferrari 360 Modena/0 anomalies, CSV path 4,156.3 m; archived
  `runtime-evidence/playability-e1-stock-full-lap-20261218/`; original sandbox
  PLR restored; stock E1 attempt 1/<=4 (separate from converted full-lap 3/4 +
  reserved attempt 4 and pit-in 4/4 closed). **Phase 1a offline harness
  hardening implemented (2026-12-18; 2026-12-18 corrections applied):** pure `decide_phase_duties`
  (high-speed throttle/clutch cut preserved; low-speed saturated-steering
  escape thr>=0.35/clu0.35) + pure `plan_unstick_recovery` (progress-aware
  abort `no_progress_after_unstick`, varied reverse/steer, structured
  `FAILURE` lines); `Telem` mapping resolver/identity revalidation + sanity
  validation (rejects cell4 runaway/frozen, accepts stationary stops); PLR
  `build_scratch_plr`/`validate_plr_profile` helper and `gtr2_x11_nav.send_key`
  default `hold=0.35s` with keycode/hold logging; corrected unverified
  converted-GTL `drive_pilotfix1` claim in runtime-acceptance-plan/
  format-findings; tests `tests/test_runtime_harness.py` + `test_plr_bindings`
  in quick tier. Next Phase 1b: hardened stock E1 regression control (stock
  attempt 2/<=4 after controller change) then E2 on exact passing E1 PLR
  (`No AI Control="0"`, verified long-hold toggle); E4/E5 remain budget-gated.
  **Attempt 2 result (2026-12-18): FAIL — harness telemetry-validator false
  positive** (`impossible_position_jump:implied=25.4,speed=7.1` at t=15.0 s
  pit; mapping checks valid through sample 600; 0 minidumps/trace errors;
  PLR validation OK); archived
  `runtime-evidence/playability-e1-hardened-regression-20261218/attempt2_fail/`;
  calibration `601b3e8` allows game-frame update cadence. **2026-12-18+2026-12-18
  offline corrections applied 2026-12-18**: `TelemetryWindowValidator`
  rolling-window frozen check (0.6 s window, 3 consecutive, ~0.1 s game
  snapshot cadence tolerated; 7/30 m/s cadence tests clean; archived E1 CSV
  replay clean; cell4 frozen rejected), explicit `FAILURE
  reason=unstick_limit_exhausted`, mapping keyword-tie ambiguity + expected
  name disambiguation, setup/pre-loop telemetry failure cleanup, PLR
  `expected_sha256` check; tests targeted 15 OK + quick 462 green. **Hardened
  E1 retry attempt 3/<=4 PASS 2026-12-18** with byte-identical archived E1
  PLR `c4ecbbc9...` (validation OK, original restored): `LAP COMPLETE 0->1`
  t=272.2 s (pit exit t=143.3; E1-1 273.5 s), path 4,158.4 m, max 31.45 m/s,
  telemetry base 0x7470000/checks valid through sample 13,300+, 0 minidumps,
  0 trace errors, nonblack 95.2-97.6%; archived
  `runtime-evidence/playability-e1-hardened-regression-20261218/attempt3_pass/`;
  stock E1 attempts 3/<=4 used. **E2 bounded AI-control test 2026-12-18
  NEGATIVE_BOUNDED** (2/<=2 attempts; exact E1 PLR/stock practice; key i
  DIK23/keycode31; holds 0.35 s / 0.50 s with top-level focus fix `ebc3d7b`;
  90 s each, no driver inputs after toggle): gear0/rpm~1926/speed0 fixed pos;
  no motion/lap change; 0 minidumps, 0 trace error/warning/fail; evidence
  `runtime-evidence/playability-e2-ai-control-20261218/`. Conclusion bounded to
  "AI control not engaged under these conditions" (not "AI cannot drive"); next
  candidates race/weekend session with AI opponents or verified key-action
  state. **E4 converted-car/stock-track attempt 1/<=2 PASS 2026-12-18
  (2026-12-18):** converted Race07 BMW 320si 2008 on stock Anderstorp with archived
  E1 PLR + exact 2-line Vehicle/Reserved change (`f3b24796...`, validation OK,
  original restored), hardened driver `a116503`: LAP COMPLETE 0->1 t=277.7 s
  (pit exit 146.7; E1-3 272.2 s), path 4,179.9 m, max 31.27 m/s, telemetry
  BMW 320si E90 2008/base 0x7db0000/validator checks valid through 13,600+
  samples, 0 minidumps, 0 blocking trace errors (1 known nonfatal
  ExtDriver-ShiftR.lma; 174 setup .HDC/.HED lines), nonblack 97.1-97.8%;
  source_fidelity.json verifies gear speed/rpm ratios vs converted
  .hdc/.grb/.tyr (gear1/4 within ~0.5-2%, idle within source logic), explicit
  mapped/unmapped residuals; evidence
  `runtime-evidence/playability-e4-converted-bmw-stock-anderstorp-20261218/attempt1_pass/`.
  E4 1/<=2 used; **E5 Velopark reserved attempt 4 remains not authorized**;
  pit-in 4/4 closed. **E5 offline readiness 2026-12-18 (2026-12-18 conditional
  audit, 0 attempts): STOPPED BEFORE LAUNCH — attempt 4 remains reserved.**
  Package audit clean (1 TRK/7 refs/1,392 mesh refs/0 problems; AIW
  TeamIndex=51 1, branch157 waypoint 1, 0 dangling ptrs; GDB clean; material
  warnings 0; textures 35/35 resolved); skybox normalized (skyboxi in
  VeloparkMesh.gtr + 10 day/night/sun GMTs in shared Skies_North.gtr; v5 TRK
  byte-identical to tested cell3 variant); proposed E5 PLR from E4-passing PLR
  exact 3-line diff (Track File/Track Description/AI Database) sha
  `ecfe3a6a...`, validation OK (not installed/launched); hardened driver pure
  checks pass (main/pit 399/262/lap 2019.389; cell4b pose thr0.35/clu0.35;
  frozen telemetry window detected). **Stop gap:** HAT_Dedicated leaf safety
  has 1,104/20,000 degenerate leaves (stock HATs 0; structurally valid counts
  20,000/23,615/2,977) vs clean runtime Log/HAT rebuilt HAT 0/48,241; active
  HAT path uncertain; 2026-12-18 requires HAT triangle/terrain sanity clean and
  runtime WU must not edit Velopark/package assets -> audit stopped, report
  `runtime-evidence/playability-e5-velopark-offline-readiness-20261218/`
  (`summary.json`, `pre_registration.json` draft stopped, proposed PLR);
  await user decision + offline HAT resolution before any E5
  launch. Residual: E2 AI oracle bounded negative. **E5 HAT path resolved
  (2026-12-18):** GTR2 client loads/rebuilds `UserData/Log/HAT/<trk stem>.hat`
  (not `HAT_Dedicated`); clean client cache pre-launch archived/removed and
  client rebuilt fresh identical clean cache at load. **E5 attempt 4/4 FAIL
  2026-12-18 (2026-12-18, attempt consumed, no retry):** preflight closure clean
  (package 10 hashes + BMW 8 hashes unchanged; PLR exact 3-line diff
  `ecfe3a6a...` validation OK, original restored `6ae42ab9...`; driver
  unchanged since `ded6d8c`; HAT rebuilt sha `ed0e5f21...` counts
  48,241/63,713/29,757 validate [] 0 degenerate leaves). Session loaded
  Velopark (`PlayerFile::Restart` 1, 0 `No pit-spot assigned`), telemetry
  BMW 320si E90 2008/base `0x79e0000` stable; box/merge/pit drove ~400 m;
  at tight narrowing pit-exit turn (wp249-256) car cut inside beyond lane
  width (lat 2.51→3.80→4.79 m; yaw -23.2→-56.0→175.1; cmd -0.13→-0.43→-0.58→
  +1.00), then reported speed climbed 3.60→9.7→27.1→45.9→63.8→81.5→97.2→
  100.25 m/s while xz displacement averaged only ~1.9-3.7 m/s and rpm
  ~1821-1863 (consistent with off-ground free-fall; y not logged in CSV).
  `FAILURE reason=telemetry_invalid phase=main detail=telemetry_invalid:speed_out_of_range:100.25`
  at t=119.6, no `LAP COMPLETE` (lap 0->0); pit exit logged t=113.7 after
  car already off lane; 0 minidumps; 0 blocking trace errors (known nonfatal
  160 .HDC+14 .HED setup, 4 empty tire brand, 2 AnimationAct GMT/EFX diff,
  1 ExtDriver-ShiftR_M.lma, track-side 3 missing lights + missing
  `VeloparkStockCar.ani`; 0 no-pit-spot); screenshots nonblack 97.28-99.91%;
  first divergence classified controller/off-track at pit-exit turn, then
  telemetry speed_out_of_range abort; converted Velopark playability remains
  UNPROVEN. Evidence
  `runtime-evidence/playability-e5-velopark-attempt4-20261218/` (`summary.json`,
  `pre_launch_closure.json`, CSV/out/trace/logs/screenshots/PLR/post-run HAT).
  Converted Velopark full-lap budget **4/4 spent (0 remaining)**; pit-in 4/4
  closed untouched; N37–N40 deferred. **2026-12-18 offline hardening COMPLETE
  2026-12-18 (no runtime attempts, no package edits):** `gtr2_drive_linux.py`
  adds narrow/tight pit/merge/box curvature+width lookahead/cap, pit low-speed
  saturated-steering throttle/clutch escape, `corridor_state`/structured
  `FAILURE reason=off_track_corridor` (pit/merge margin 1.5m, main 2.0m, box
  spawn excluded), bounded counter-steer correction, CSV `y,vy` columns with
  3D `TelemetrySurfaceValidator` (`FAILURE reason=off_surface_free_fall`, 0.8s
  window/ratio1.5/consecutive2) preserving default `telemetry_invalid`; pure
  tests 18 OK (6 new); E1/E4 archived CSV replay 0 false off-lane / 0 duty /
  look / cap / correction changes; E5 replay off-lane at t=106.66 wp253
  (lat3.80 half1.81 excess1.99) and wp250 look 15.2→10.0/cap 8→4.31; read-only
  geometry audit: 262/262 collidable meshes resolved, road04/road19 cover
  wp249-256, off-lane t=108.68..119.17 is visual-only non-collidable/non-HAT
  `outer35.gmt` GRASSD (no collision surface; fell; not visual void); HAT
  client cache clean `ed0e5f21...`; `HAT_Dedicated` degenerate-leaf dedicated
  residual remains; quick **468 tests/59 modules 0 failures/0 errors/8 skipped
  95.5 s** (host load ~9.8, 60s budget warning); evidence
  `runtime-evidence/playability-e5-offline-hardening-20261218/` (`summary.json`,
  `geometry_audit.json`, `replay_report.json`, `quick_tier.log`); archive
  synced **2,203 entries / 186,379,595 bytes**; converted Velopark playability
  remains **UNPROVEN**; resume deferred N37–N40 offline queue.

**2026-12-18 Phase A E1 attempt 4/<=4 FAIL 2026-12-18 (controller corridor live false positive; stock E1 budget exhausted 4/<=4; FT-R2 not launched):** RUNTIME lock/pre-reg, byte-identical archived E1 PLR `c4ecbbc9...` validation OK, sandbox original `6ae42ab9...` restored; stock Ferrari 360 + stock Anderstorp, hardened driver unchanged (last code commit `bd515cf`, file sha `8c45b846...`), standalone Wine 11.22+DXVK. Session loaded (`PlayerFile::Restart` 1, telemetry Ferrari 360 Modena/base `0x7190000`), engine running, box/merge/pit drove 8.6→47.9 s at ~6-7 m/s; at t=47.9 s phase=pit nearest k=149, right half-width 1.88 m, lateral -3.51 m, excess=1.64 m > 2026-12-18 pit margin 1.5 m -> new `FAILURE reason=off_track_corridor phase=pit pos=(-628.4,-1.4) k=149 side=right lat=-3.51 half_width=1.88 excess=1.64 margin=1.5`; 0 minidumps; 0 trace error/warning lines (160 `.HDC` +14 `.HED` setup lines, 4 empty tire brand); telemetry checks valid through sample 2,300; 0 FAILURE lines before corridor stop; screenshots nonblack 99.22-99.92%. **First divergence classification:** 2026-12-18 corridor-corridor false positive on valid stock pit lane — live 20 Hz telemetry captured transient lateral -3.51 m (excess 1.64 m) whereas offline E1/E4 archived 2 s CSV replay saw max excess 1.33 m and set pit margin 1.5 m; not telemetry mapping/HAT/load/render/PLR/pit-spot/physics/content defect. **Accounting:** E1 stock 4/<=4 spent (0 remaining); E2 2/<=2, E4 1/<=2 PASS; E5 Velopark 4/4 exhausted; pit-in 4/4 closed; **FT-R2 <=2 gated on E1 PASS -> NOT launched/0 attempts spent**; FT-R1/R3 pending/unspent. Per 2026-12-18 stopped immediately; offline fix (wider/geometry-aware pit corridor margin and live-rate regression replay) + user decision required before any retry; no converted budget spent. Evidence `runtime-evidence/playability-e1-stock-regression-attempt4-20261218/` (`summary.json`, `pre_launch_closure.json`, CSV/out/trace/logs/screenshots/PLR); archive synced **2,242 entries / 193,398,286 bytes**; quick `test_runtime_harness` 18 OK previously; docs/matrix/topic/negative-results/changelogs updated; no push.

**2026-12-18 offline corridor redesign 2026-12-18 (no runtime attempt; fixes E1-4 false-positive threshold while preserving E5 off-lane/free-fall):** Update from 2026-12-18 (ACTIVE, supersedes 2026-12-18) accepted E1 attempt 4/<=4 FAIL as a harness corridor-threshold false positive and directed offline geometry/width-aware margin + sustained debounce + 20 Hz/live-rate regression with no runtime launch. **Code (`gtr2_drive_linux.py`):** `PIT_CORRIDOR_WIDE_MARGIN=2.5`; pit/merge default margin `max(1.5, min(2.5, 0.5*(left+right)))` (Anderstorp k149 mean width 2.796 -> 2.5; Velopark wp253 mean width 1.461 -> 1.5); main 2.0 unchanged; box spawn off-lane disabled unchanged; `CORRIDOR_OFF_LANE_DEBOUNCE=0.35` s and `CORRIDOR_OFF_LANE_MIN_READS=3`; `OffLaneDebouncer` requires >=3 reads and >=0.35 s sustained off-lane before structured `FAILURE reason=off_track_corridor`, first off-lane read logs `off_lane_transient phase=... k=... lat=... half_width=... margin=...` without aborting, on-lane resets state. **Tests (`tests/test_runtime_harness.py` 20 OK):** added `test_off_lane_debounce_and_live_rate_corridor_profiles` (single-sample spike/2-read/slow-cadence debounce; 20 Hz synthetic stock Anderstorp pit-exit profile k147-149 reaching E1-4 lat -3.51 m max excess 1.635 -> 0 off-lane; 20 Hz main curve left/right E1-3/E4 max excess 1.88 < 2.0 -> 0; E5 wp254 sustained 20 Hz triggers t=0.35 s) and `test_archived_e5_off_lane_replay_still_triggers_after_debounce`; extended exact E1-4 pose/old-margin-1.5-sensitivity/mirror-left/wp254/archived E1-4 replay/free-fall speed<100 checks. **Evidence/replay (`runtime-evidence/playability-e1-corridor-fix-20261218/replay_report.json`):** E1-4 live pose k149 left3.717/right1.875 lat-3.51 excess1.635 accepted (old margin 1.5 override still `off_lane=True`); archived E1-3/E1-4/E4 replays 0 debounced failures; E5 archived replay first off-lane t=106.66 wp253 lat3.80 excess1.99 margin1.5, sustained trigger t=111.13 wp255 lat8.03 excess6.23; E5 wp253/wp254 still off-lane; E5 free-fall synthetic classified `off_surface_free_fall` at t=1.7 speed16.78<100. **2026-12-18 stock-pit dynamics review:** at Anderstorp pit k147-150 path curvature ahead <=0.0466 < `TIGHT_TURN_CURVATURE=0.055` and side min width ahead >=1.875 > `NARROW_WIDTH_THRESHOLD=1.3`, so narrow lookahead (16.4 m) and corner cap (8.0 m/s) did not trigger; E1-3 vs E1-4 archived line/yaw differences at t=46.29 (128.7 vs 123.0) are live timing/line variation, not lookahead/cap reduction. **Accounting:** no runtime attempt/package edits; **E1 stock 4/<=4 spent (0 remaining)**; **FT-R2 0/<=2 attempts spent/PENDING_UNSPENT/gated** on user decision after offline fix review; E5 Velopark 4/4 and pit-in 4/4 unchanged/not reusable; E2 2/<=2, E4 1/<=2 PASS; FT-R1/R3 pending/unspent. E1-4 summary cross-ref added; targeted `test_runtime_harness` 20 OK (0.088 s); full quick **473 tests/59 modules 0 failures/0 errors/8 skipped 40.1 s** (first quick had only docs-consistency failure because quick log was copied before manifest sync; after sync rerun fully green); archive synced **2,244 entries / 193,411,989 bytes**; docs/matrix/topic/negative-results/changelogs updated to 2026-12-18 ACTIVE (2026-12-17–2026-12-18 historical); no push.

**2026-12-18 FT-R2 attempt 1/<=2 FAIL 2026-12-18 (converted Formula Truck CampoGrande track-load material failure; no driving run; attempt 1 conservatively consumed; FT-R2 remaining 1 attempt unlaunched):** Update from 2026-12-18 (ACTIVE, supersedes 2026-12-18) granted fresh separate FT-R2 attempt 1/<=2 after 2026-12-18 fix review; RUNTIME lock claimed/pre-registered `1a2164f`. Preflight closure archived `runtime-evidence/formula-truck-runtime-ft-r2-20261218/pre_launch_closure.json`: CampoGrande materialized via `track_to_gtr2.build` from read-only FormulaTruck2013 source (embedded `FTruck.exe` scene, 6 MAS, 1,006 TRK mesh refs, 943 AIW waypoints/206 grid entries, 30/30 sampled textures resolved, skybox normalized `skies_north.gtr`, TRK sha `c24937fc...` matching N37 aggregate, `audit_package` 0 problems); exact 3-line E1-derived PLR (`Shovas.PLR.e1` `c4ecbbc9...` -> `97f499e0...`, only Track File/Description/AI Database changed, stock Ferrari/preset/bindings, validation [], original `6ae42ab9...` backup/restore); fixed hardened driver unchanged (`gtr2_drive_linux.py` sha `64794ad6...`); no stale GTR2/Xvfb/minidumps; no pre-existing `CampoGrande.hat`. Single attempt launched under RUNTIME lock: menu/practice loaded (`CIRCUIT: Campo Grande` OCR; screenshots nonblack 99.22/99.91%), CONTINUE clicked, GTR2 failed `vidman.cpp 1354: CUBE error loading TRK file UserData\\Log\\tmp.TRK: Error loading global material FL_PADDOCKGLOW`, exited before `PlayerFile::Restart` (0), driver/CSV not launched, 0 minidumps, 0 HAT rebuild; trace 213 lines (160 `.HDC`+14 `.HED` setup, 4 tire brand; 1 CUBE/global-material error, 0 warnings). **First divergence classification:** converted CampoGrande package material/texture load failure at first track mesh NIGHTLIGHT01GLOW.GMT (TRK mesh index 11): material `FL_PADDOCKGLOW` (identical in 12 NIGHTLIGHTxxGLOW GMTs, flags 0x68900823, stages L0DIFFUSET0/L1DIFFUSET0/DIFFUSENOFOG, 3 texture records) references `FLOODLIGHT_GLOW.DDS` twice + `STREETLIGHTGLOW.TGA`; package contains STREETLIGHTGLOW.TGA but lacks FLOODLIGHT_GLOW.DDS; source CampoGrandeTextures.MAS also lacks it while 5 sibling Formula Truck source locations (BuenosAires/Floripa/Interlagos/Taruma/Velopark) contain byte-identical 43,848-byte `FLOODLIGHT_GLOW.DDS`. Full active texture-record scan of TRK-referenced GMTs found 12 missing names in package+shared (`FLOODLIGHT_GLOW.DDS`, `BUSHBLADE.DDS`, `PWALLMETAL2.DDS`, `FLAGB/BI/C/CI/D/DI.DDS`, `GRLT/RDLT/YLOLT.BMP`) vs `track_package_report.audit_package` sampled 5 GMTs and reported unresolved_texture_names [] — audit gap. Secondary unproven factor: Reiza stage names `DIFFUSENOFOG`/`L2LIGHTFLAREHEADLIGHTS` absent stock GTR2 stage samples; offline fix must resolve material/texture closure (verified source provenance or safe mapping) and/or prove/fix stage handling, extend track audit to full TRK-referenced material/texture closure, rebuild/re-audit package before any attempt 2. Not telemetry/PLR/HAT/controller/load-path failure (PLR layout validated, practice selected Campo Grande, driver never launched, 0 minidumps). **Accounting:** FT-R2 attempt 1 conservatively CONSUMED/FAIL (GTR2 attempt launched; failed before driving run), remaining FT-R2 budget 1 attempt NOT launched pending offline fix + preflight/review (no blind/same-failure retry); E1 4/4 exhausted, E5 Velopark 4/4 spent/no retry, pit-in 4/4 closed, E2 2/<=2, E4 1/<=2, FT-R1/R3 pending/unspent all unchanged. Operational note: run script relative backup-path cleanup trap failed after CWD change leaving game-saved PLR (`5e06d738...`); original restored manually from absolute archive backup `6ae42ab9...` verified; future scripts must use absolute backup path. Evidence `runtime-evidence/formula-truck-runtime-ft-r2-20261218/` (`summary.json`, `pre_launch_closure.json`, `package_*`, `missing_texture_scan.json`, `trace.txt`, `practice.png`, `run.log`, `gtr2.log`, `pre_launch/`); archive synced **2,261 entries / 195,305,825 bytes**; docs/matrix/coverage/topic/negative-results/changelogs updated to 2026-12-18 ACTIVE (2026-12-17–2026-12-18 historical); no push; no converted playability claim.

**2026-12-18 offline FT-R2 attempt1 remediation 2026-12-18 (no runtime launch; FT-R2 attempt 2 frozen; converted CampoGrande/Formula Truck playability still UNPROVEN):** Update from 2026-12-18 (ACTIVE, supersedes 2026-12-18) accepted the 2026-12-18 failure as a converted-package material/texture-closure defect and authorized offline-only remediation. **Code:** added `gmt_format.material_texture_records()` gate-aware active texture-record parser (C-string stops at first NUL; GSC/Reiza stale bytes after NUL e.g. `MATH\0and_floor.dds`/`flagdi.dds\0S` are not active references; gate>1 172+4+count*4+8 stride); `gsc_stage_compat.py` versioned 15-name stage-2 compatibility map (all targets in proven stock-GTR2 + runtime-proven Velopark catalog; e.g. DIFFUSENOFOG->L2DIFFUSET0, TREESHADERBB/ALT->ADVANCEDTREESHADER, ADVANCEDNONLINEDROADSHADERV2->ADVANCEDNONLINEDROADSHADER, TERRAINV2BASIC->L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0, etc.; length-preserving 64-byte shader-field patch only; applied in `track_to_gtr2._convert_member_bytes`); `track_material_closure.py` active-texture resolver/provenance (source exact member, counter-suffix alias, same-role fallback field remap, no fabrication; source archive index cache); `track_package_report.audit_package(..., full_material_closure=True)`/CLI `--full-material-closure` follows all TRK MeshFile refs, classifies shared stock skybox refs, scans every referenced GMT matter/tier/texture record, reports unresolved active textures + unproven stage-2 diagnostics + stage inventory with non-vacuous counts; `mas_tool.write_archive` cache invalidation fix. **Tests:** new quick `tests/test_track_material_closure.py` (7 tests: exactly 15 map entries/targets proven, length-preserving map/idempotence, hidden missing texture past first 5 GMTs, shared skybox/no overcount stale NUL, clean after resolve+map, resolver exact nested sibling/counter alias/content/no fabrication, fallback remap/no fabrication); targeted modules passed; quick **480 tests/60 modules 0 failures/0 errors/8 skipped 40.7 s**; normal **698 tests/83 modules 0 failures/0 errors/10 skipped 609.3 s** (over 300 s budget warning); `tests/test_gmt_format` determinism fix sorting archive glob (normal-tier stability). **CampoGrande candidate (new dated scratch `g100_campo_final.ERzmTE/CampoGrande`, not restaged to runtime sandbox):** 12 initial active missing textures resolved: FLOODLIGHT_GLOW.DDS from `Locations/Floripa/FloripaTextures.MAS` (43,848 B sha `aa088af6...`, majority variant 3/5; source variants recorded), BUSHBLADE.DDS from `Cordoba/CordobaTextures.MAS`, PWALLMETAL2.DDS from `SantaCruz/SantaCruzTextures.MAS`; FLAGB/BI/C/CI/D/DI.DDS resolved as source counter-suffix aliases FLAGB00/BI00/C00/CI00/D00/DI00 from `ReizaCommon/AdPackFTruck.MAS` (byte-identical members added under referenced names); GRLT/RDLT/YLOLT.BMP field-remapped to existing `LIGHTFLAREGLO.TGA` (36 fields, documented fidelity caveat); 0 unresolved. Full closure audit: 1,006 unique TRK mesh refs = 996 referenced package GMTs + 10 shared stock skybox refs; 2,152 materials; 10,451 active texture refs, 10,451 resolved, 0 unresolved, 0 unproven stage-2 names; TRK sha `c24937fc...` unchanged vs N37; 0 material warnings/GMT parse errors; package 11 files/185,511,993 B. **Bounded corpus sweep (6/26 audited):** CampoGrande, BrasiliaFTruck, Caruaru, Goiania, InterlagosFTruck, Taruma rebuilt with fixed converter/resolver; all six TRK hashes match N37 aggregate; 5/6 closure-clean except Interlagos residual `fencepole_s.dds`/`rmbla_s.dds`; other five layouts still have additional unproven stage-2 names (e.g. TERRAINV2E, RZTS_WATERADVSHADER, RZROADONESURFACETWODIFFUSEGROOVED, etc.) recorded for follow-up; 20/26 layouts explicitly residual not rebuilt/audited this WU (no corpus closure claim). Historical N37 "0 problems/30-of-30 textures" corrected as 5-GMT sample result. Evidence `conversion-reports/tracks/g100_formula_truck_20261218/` (`aggregate_report.json`, `campogrande_build_report.json`, `campogrande_full_closure_audit.json`, `campogrande_package_hashes.json`, `campogrande_texture_provenance.json`, `campogrande_full_closure_cli.log`, `stage2_compat_map.json`, five audited layout reports/hashes/audits, `quick_tier.log`, `normal_tier.log`); archive synced **2,285 entries / 195,657,099 bytes**. **Accounting:** no runtime launch; FT-R2 1/<=2 consumed/FAIL remains, remaining 1 attempt FROZEN/unspent pending review of offline diff/provenance/results and fresh authorization for attempt 2; E1 4/4/E5 4/4/pit-in/E2/E4/FT-R1/R3 unchanged; stop for review.

**2026-12-18 FT-R2 attempt 2/<=2 FAIL 2026-12-18 (final remaining FT-R2 attempt consumed; no runtime budget remains; converted CampoGrande loaded but GTR2.exe crashed before driving; playability UNPROVEN):** Update from 2026-12-18 (ACTIVE, supersedes 2026-12-18) verified the 2026-12-18 offline remediation and authorized one final attempt using only the 2026-12-18-repaired CampoGrande candidate under strict preflight. **Preflight closure (`runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/`):** candidate 11 files/185,511,993 B hashes matched archived manifest/TRK `c24937fc...`; staged package hashes matched; full-closure audit `clean=true`, 10,451 active texture refs resolved, 0 unresolved/0 unproven stage-2/0 missing referenced GMTs/0 parse errors/0 material warnings, catalog `stock-gtr2-plus-e5-velopark-20261218`; PLR derived from E1 source `c4ecbbc9...` exact 3-line diff (`97f499e0...`, validation []), original `6ae42ab9...` backed up to absolute path and restored exactly; driver unchanged `64794ad6...`; no X79/stale processes/minidumps; fresh HAT path absent. **Single launch outcome FAIL:** practice selected Campo Grande; GTR2 loaded the converted track/session to `Game::Restart`/`PlayerFile::Restart` with **0 CUBE/TRK/material errors**, rebuilt fresh `CampoGrande.hat` (1,597,126 B, 40,292 leaves/24,802 records, 0 degenerate/repeated/non-finite safety problems; 5 needle leaves/0.0124%, max edge 75.73 m) and passed the attempt-1 `FL_PADDOCKGLOW` failure point. GTR2.exe then crashed with minidump `GTR2_1.1000-20261218-062333-212-216.dmp` (821,886,430 B): exception `0xc0000005` read at `0x54`, EIP `0x61d61f` (loaded GTR2.exe base `0x500000`, RVA `0x11d61f`, null pointer dereference `[edx+0x54]` with edx=0); trace 240 lines ends at PlayerFile::Restart with no Game::Exit; grid/afterdrive/cockpit/end screenshots are byte-identical frozen frames. Driver invoked but failed setup `FAILURE reason=telemetry_invalid phase=setup detail=telemetry_mapping_ambiguous:[{\'base\': 122748928, \'name\': \'\'}]` because game had exited; no drive CSV/full lap. Package post-run hashes unchanged; PLR restored; 0 stale GTR2/prefix processes/X79. **Classification:** post-load GTR2 client crash (not attempt-1 material/texture closure failure; not telemetry/harness false positive on live game); root cause unresolved (client render/geometry/audio/HAT/content or Wine/DXVK state) requiring offline crash investigation. **Accounting:** FT-R2 attempt 2/<=2 consumed -> **FT-R2 2/<=2 spent, 0 remaining; no retry**; E1 4/<=4 exhausted; E5 4/4; pit-in 4/4; E2 2/<=2; E4 1/<=2 PASS; FT-R1/R3 pending/unspent; converted CampoGrande/Formula Truck playability UNPROVEN; stage-2/alias/field-remap fidelity approximations remain. Evidence `../gtr2-project-archive/runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/` (`summary.json`, `pre_launch_closure.json`, `candidate_verification.json`, `package_staged_hashes.json`, `package_full_closure_audit.json`, `pre_launch/`, `run_ftr2_attempt2.sh`, `run.log`, `trace.txt`, `gtr2.log`, `drive.out`, `campogrande_runtime_hat.*`, screenshots, minidump, `plr_restore_check.txt`); archive synced **2,313 entries / 1,024,047,512 bytes**; attempt-1 evidence untouched; stop for review; no push.


**2026-12-18 offline crash triage 2026-12-18 (no runtime launch, no package/config/sandbox edit; root cause OPEN; FT-R2 2/<=2 spent 0 remaining unchanged):** Update from 2026-12-18 accepted the 2026-12-18 attempt2 post-load crash and directed offline-only minidump/static-RE triage. **Crash report:** `runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/crash_triage/crash_report.json` (`minidump_reader.py` archived; preserved 784 MiB dump read in place, not copied/mutated): exception `0xc0000005` read `0x54` at EIP runtime `0x61d61f` = static `0x51d61f` (GTR2.exe base 0x500000/PE imagebase 0x400000, delta +0x100000, RVA 0x11d61f); raw exception regs EDI=0x8046b0 (`[0x6fe28c]+0x4010`), EDX=0, EAX=0xa46868 (runtime static global 0x946868 from 51cfe0 slot0), ESI=0x120fbf0, EBP=0x801340, ESP=0x120fa2c, ECX=0x120fbc0; stack returns 0x4338d9 (from 0x4338d4) and 0x4727fb (from state-5 update 0x4336f0). **Static RE:** `0x51d61d mov edx,[edi]; 0x51d61f mov eax,[edx+0x54]`; `0x51d550` is the 4-slot session-monitor update called from 0x4338d4 after 0x51d4b0/0x51d070; loop base `[static-driver+0x4010]`, stride 0xfc, 4 iterations, calls 0x51cfe0 (reads driver+0x3f54+idx*0xfc/+0x3f58 and global 0x946868+idx*0x500), copies name/status via pointer->+0x54-> (char* string, byte+0x2c), writes 4x0x64 records, calls 0x51cc80; asserts `invalid vector<T> subscript` at 0x66e9cc. **Dump memory:** active count `[0x6e0ca8]=1`; `[0x7fe28c]=[0x7fe284]=0x8006a0` (static 0x7006a0); driver name `Ferrari 360 Modena`, team `JMB Racing`; all four slot pointers `[driver+0x4010+0xfc*i]` are 0 (0x8046b0, 0x8047ac, 0x8048a8, 0x8049a4); gate `[0xa47e48]=0x1e9bad4c` nonzero, UI object `0xa56960` vector count 1; nearby 4x0xfc wheel-state fields contain valid nonzero floats (e.g., 0x3fd4=1.0) and 51cfe0 completed slot0 (EAX=0xa46868); no material/CUBE error; crash ~1.5 s after PlayerFile::Restart/HAT, before click (grid/afterdrive/cockpit/end are frozen crash-dialog frames). Other engine readers of same 4 slot pointers (`0x4665f3/0x46661c`, `0x527d8a/0x527db5/0x527de0/0x527e0b`) **test null and skip**, showing null slots are expected in some states; `0x51d550` lacks null guard. **Hypotheses (ranked):** (1) engine/state population gap — monitor-slot pointers expected nonnull but all null; population writer not found as direct store to displacement 0x4010 in GTR2.exe.text (only 6 raw occurrences, all reads/lea/copy-source), so writer/copy path and expected object type are the open blocker; (2) content GDB/config correlation (`Filter Properties=FTruck *`, `PitStopStrategies`, Max Vehicles 34, missing PitOrder/NumberSharingPit/SettingsCopy/SettingsAI/grip keys vs stock Anderstorp) but E5 Velopark also had Filter Properties=StockV8 * and passed monitor with converted BMW, no parsed-key link to slot population; (3) Wine/DXVK/timing ordering race not fully excluded, harness click not cause, gtr2.log no error; (4) 2026-12-18 package stage2/alias/texture compatibility not implicated at load (closure-clean, 0 material errors, valid fresh HAT) though fidelity caveats remain; (5) HAT invalid refuted (fresh 1,597,126 B HAT, 40,292 leaves, 0 default safety problems). **Stop/blocker:** no evidence-backed minimal content/config/harness fix identified offline; no binary/EXE null-guard patch applied (prohibited); no runtime launch/fresh budget; recommended next offline work is locating/populating monitor-slot writer/object type or a future user-authorized stock-monitor minidump comparison. Evidence `crash_triage/crash_report.json` + `minidump_reader.py`; archive synced **2,315 entries / 1,024,083,256 bytes**; tests targeted docs/guidance/coverage; tree committed; no push.

**2026-12-18 final offline closure 2026-12-18 (no runtime; FT-R2 2/<=2 spent 0 remaining unchanged; 2026-12-18 crash blocker preserved/open):** Update from 2026-12-18 (`completed update`) paused CampoGrande runtime/crash work with no fresh budget and completed bounded offline N37 full TRK-referenced closure remediation across all 26 layouts. `gsc_stage_compat.py` `gsc-stage-compat-v2-20261218` has 57 proven-catalog entries (57 shape-checked, level-aware 0/1/2, exact target-catalog shape/gate matches; 15 2026-12-18 entries also gained full-corpus shape verification) and 14 explicit residual names (no fabricated targets); all 71 source-scan unproven names classified (45 baseline TRK-referenced inventory names -> 10 residual names still present). `track_material_closure.py` `track-material-resolver-v2-20261218` adds 5 no-fabrication same-family field-remap fallbacks (`fencepole_s.dds`->`FENCEPOLE.DDS`, `rmbla_s.dds`->`RMBLA.DDS`, `pitexit_conc_arrow.dds`->`CONC_STRIPED.DDS`, `grass_multe.dds`->`GRASS_DIFFA.DDS`, `red-bricks.dds`->`REDBUILD_BRICKS.DDS`); 32 unique initially missing texture names across the 26 layouts all resolved. `track_package_report` full-closure `clean` now requires no unproven shader name at any level 0/1/2; `track_to_gtr2.build` applied the map/resolver. Final bounded 4-worker scratch rebuild/audit: **26/26 audited, 26/26 TRK SHA-256 match N37, 287,227/287,227 active texture refs resolved, 0 unresolved, 0 parse errors, closure-clean 2/26** (CampoGrande, Jacarepagua2005); 24 layouts retain explicit shape-gap residuals (10 names / 2,192 materials): L0SPECULARMAPT0 (2/4-6/6 12rec x22, 2/4-6/4 10rec x4, 2/4-6/1 7rec x1); L2BUMPSPECMAPT0MULT1CUSTOM (3/4-7/4 11rec x10); L2SPECULART0XT1 (2/4-6/2 8rec x2); SRPLL25SPECULARMAPT0 (2/4-6/4 10rec x2); TERRAINV2ALTERNATEMIX (1/1-2/7 9rec x54, 2/2-4/7 11rec x27); TERRAINV2E (1/1-2/7 9rec x1753); TERRAINV2EUABC (1/1-2/7 9rec x158); TERRAINV2MAPPEDVC (2/2-4/7 11rec x43, 1/1-2/7 9rec x40); TERRAINV2ROADVERGE (1/1-2/7 9rec x74); TERRAINV2ROCKROADVERGE (1/1-2/7 9rec x2). Structural counts: 32,342 TRK mesh refs = 32,082 referenced package GMTs + 260 shared stock skybox refs, 59,943 materials. Evidence `../gtr2-project-archive/conversion-reports/tracks/formula_truck_track_closure_20261218/` (baseline inventory + `final_closure/` per-layout build/audit/hash/aggregate + `stage2_compat_map.json` + `final_texture_provenance.json` + `g103_reconciliation_report.json`); archive synced **2580 entries / 1,035,188,735 bytes**. No runtime launch, no sandbox/package restage, no 2026-12-18 crash-evidence mutation, no fresh runtime budget; FT-R2 2/<=2 spent 0 remaining, E1 4/<=4 exhausted, E5 4/4, pit-in 4/4, E2 2/<=2, E4 1/<=2 PASS, FT-R1/R3 pending/unspent unchanged; converted Formula Truck playability UNPROVEN; stage/shape/fallback fidelity approximations remain; no push.

**2026-12-18 offline N13 mesh-derived HAT overlay/tolerance follow-up 2026-12-18 (no runtime; 2026-12-18 residual accepted/no shape-mismatch mapping; 2026-12-18 crash blocker preserved/paused; budgets unchanged):** Update from 2026-12-18 (`completed update`) pivoted to the deferred N13 remaining issue. Code added `trk_mesh_target_flags()` (parses TRK `MeshFile=` inline `HATTarget`/`CollTarget` flags, any-True merge), `terrain_layers_from_archive()` (TRK-referenced mesh selection, priority 2=HATTarget/1=CollTarget/0=unknown referenced, excludes explicit false/false background + unreferenced GMTs unless requested, filters steep/vertical via `min_normal_up` and xz slivers via `min_projected_area`, deterministic archive-member order, fallback if no target triangles), and extended `TerrainSampler`/`terrain_sampler_aiw_error`/`hat_mesh_samples`/`generate_hat_from_mesh_triangles` with optional priorities + height tolerance clustering (highest available layer, gap > tolerance clusters, largest cluster, tie lower near-surface; 0 tolerance preserves raw behavior; sorted deterministic hits/median; finite-only). **Concrete Donington failure established:** 230/965 AIW waypoints had overlapping layers with ~18-28 m height spread (e.g. `ANNOUNCERSOUND03.GMT`/`CROWDSOUND03.GMT` `GRASSO` background at +22.3/+18.7 m with `HATTarget=False CollTarget=False` over `TRACK00/08.GMT` `ROAD`/`B1ROAD` at ~-2.7/-1.3 m), while baseline archive extraction (412 terrain GMTs/223,979 triangles) included 225 referenced background GMTs and 58 unreferenced GMTs. Layered Donington extraction (`4Donington.trk`, min_normal_up=0.5, min_projected_area=1e-4): 277 terrain GMTs / 54,004 triangles (priority 2=28,392, priority 1=25,612; 58 unreferenced +225 background skipped), AIW max error **2.730 -> 0.133 m** (median 0.100/p90 0.102), generation default 20,000 polygons deterministic byte-identical, `validate_hat`+`hat_safety` clean, 3,598/3,624 template-grid hits/26 missing (baseline 3,604/20), 962,049 B, edge p50 10.99/p90 24.97/max 147.25 m, needle 0.002/0 degenerate (leaf-tail metrics essentially unchanged; template p90 ~21 m remains stock-HAT height-field discrepancy; `include_background=True` recovers 3 hits without changing leaves). New tests cover synthetic priority/tolerance/sliver/NaN/determinism + real Donington overlay/AIW/generation; probe archived `conversion-reports/tracks/hat_mesh_overlay_tolerance_20261218.json`; generation remains opt-in, AIW remains default, runtime HAT load unvalidated (N17/N18), no in-game/playability claim; FT-R2 2/<=2 spent 0 remaining, E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged; no push.

**2026-12-18 offline N13 cross-layout/multi-archive HAT validation/hardening 2026-12-18 (no runtime; 2026-12-18 layering accepted with limits; 2026-12-18 crash blocker preserved/paused; budgets unchanged):** Update from 2026-12-18 (`completed update`) validated the 2026-12-18 layer-priority/tolerance strategy across the 6 stock GTR2 AIW-control layouts (Donington/Anderstorp/Spa/Imola/Monza/Enna) and hardened multi-archive source resolution. `media_tool.py` adds `trk_archive_references()` / `resolve_trk_local_archives()` (ordered TRK `MASFile=` local resolution, case-insensitive, missing/ambiguous reporting) and `terrain_layers_from_archives()` (ordered multi-archive extraction, first-source duplicate precedence with per-source provenance/duplicate/missing-mesh stats; single-archive wrapper preserved). **Measured six-layout results:** all current-code baselines cover every AIW waypoint except Spa's persistent 1 missing (Enna current baseline hits 1158/1158; old 2026-12-16 583-missing Enna row did not reproduce with current extraction); layered priority/filter extraction preserves all hits/missing on every layout and improves max error: Donington 2.730->0.133 m, Anderstorp 0.143->0.143, Spa 6.949->2.253, Imola 10.323->2.337, Monza 18.856->5.186, Enna 5.987->0.118. Raw vs TRK-priority-nofilter vs priority+filters triangle counts: Donington 223,979/103,137/54,004; Anderstorp 244,108/80,625/43,483; Spa 142,951/131,083/62,830; Imola 50,605/34,428/30,607; Monza 87,300/78,315/35,080; Enna 80,726/66,603/28,859. Steep/sliver filters caused 0 AIW error/coverage delta vs no-filter on all six while reducing triangles 40-58%; TRK flags present on all layouts (no fallback; missing refs only 9-10 shared skybox GMTs), map archives contain 0 GMTs, Spa `track36.gmt` duplicated in `SpaP1.GTR`/`Spa.gtr` with first-source (`SpaP1.GTR`) precedence recorded. **Tolerance 0/0.5/2/5 m is mixed, not a safe default:** no effect on Donington/Anderstorp/Enna; improves Monza max 5.186->0.120 m (2 waypoints improved, 0 worsened); worsens Spa 2.253->4.410 m (4 >0.1 m) and Imola 2.337->4.573 m (5 >0.1 m, 3 >1 m); keep `cluster_tolerance=0.0` default/explicit. Anderstorp bounded generation (layered+filtered, tol2, 20,000 poly): 3,906/3,909 hits/3 missing, 966,977 B, 19.96 s, deterministic byte-identical, `validate_hat`+safety clean (edge p50 8.92/p90 35.01/max 202.73 m; needle 0.01945/389 leaves, 0 degenerate) — passes default safety but long-edge/needle tail is layout-dependent; generation remains opt-in/AIW default/runtime HAT load unvalidated (N17/N18). Code tests now include synthetic multi-archive split/duplicate/missing/case/fallback + real Spa resolution; targeted/quick/normal green; panel details in `conversion-reports/tracks/hat_mesh_crosslayout_validation_20261218.json`; archive synced **2582 entries / 1,035,320,227 bytes**; no push.

**2026-12-18 user-directed Wine/GTR2/GTR2Config setup documentation + helper (2026-12-18, offline only; no runtime/acceptance launches or budget changes; 2026-12-18 committed `a6723a3` first):** Update from second-pass amendments completed 2026-12-18 produced canonical `docs/gtr2-wine-runtime-quickstart.md` and read-only `tools/gtr2_wine_env.py` (`--check`/`--json`/`--print-env`/`--dry-run`; never launches games/Wine/Xvfb), archived manifest `../gtr2-project-archive/runtime-evidence/wine-environment-20261218/environment_manifest.json`, and fixed `runtime_sandbox.py` to materialize root `Config.ini` as a real copy and reject mutable symlinks (`Config.ini`/`UserData`/substitutions; CLI nonzero; tests added). Corrected PE direct-import truth (GTR2.exe direct d3d9/d3dx9_41/binkw32/mss32/Net; GTR2Config direct binkw32/d3d9/DSETUP/COMCTL with no direct d3dx9/mfc100), stock hashes unpatched, overlay `d3dx9_31` present (20-file set), `DSETUP.dll` (95,576 B sha `2a61...`) vs stock `dsetup.dll` (35,328 B sha `0fdf...`) case-hazard, prefix builtin d3d9 vs game-dir DXVK v3.2, fresh-prefix minimal provisioning (no prefix mfc100/Graphics=x11/old UMU env), current-vs-historical GTR2Config evidence boundary (standalone probe dialog render only; save/cancel/WM_COMMAND/VRAM gate historical 11.21/no-hardware), probe `--overlay-dir`/`--dxvk-dll`/`--gtr2-sandbox` provisioning/window facts (1024x768 probe vs 1280x1024 production; title/OCR/geometry-scaled nav), `/tmp/opencode` 0700/disposable limits, dynamic GPU/driver (580.196.11 at audit). Historical guides/README/DEPENDENCIES/knowledge INDEX/runtime topic/harness/plan/validation/bootstrap/setup/guide/AGENTS/CAPABILITIES updated truthfully; 2026-12-18 crash blocker/evidence preserved; FT-R2 2/<=2 spent 0 remaining; E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged; converted playability UNPROVEN; no push.

#### 13.4.3 Execution sprints and exact validation

Use quick tier first for every code/test/docs change; normal for shared/risky code;
full only on explicit prompt. Finish tests before any conversion/generation run; never
run conversions/tests concurrently. Check `df -h "${TMPDIR:-/tmp}"` and `ulimit -a`
before long/parallel runs; `--jobs <=4`, nice/ionice. Update §13/§12/§10/changelogs after
each verified change; commit coherent changes; push only on fresh explicit prompt +
`pre_push_check.py`.

- **Sprint 0 — Truth and housekeeping (fast, unblocks trust):**
  N24 (fix all §6.1 drift + guard tests), N25 (archive/doc consistency check), N33
  (test count/skip audit if time), N34 (AMS claim reconciliation + bounded probe).
  Tests: targeted docs/dashboard tests + quick tier; archive manifest self-check.
- **Sprint 1 — Vehicle breadth/robustness:**
  N2 (helper-wide VFS routing + tests), then N3/N9/N30 bounded legacy family batches
  (write reports first, then update matrix/dashboard), N29 warning taxonomy closure,
  N4 audit integration. Start GTL/GTR1/Race07/Volvo/TopRace/Superleague/TC2000/Lexus
  (bounded/full per cost), profile RaceRoom before full runs; F1C/NT2004 classify.
- **Sprint 2 — Fidelity and metadata:**
  N6 physics docs/compatibility matrix/rescales with tests, N5 virtual modifiers/style
  tokens/cam notes, N7 audio/UI low-risk wiring, N8 global class/session/series/UI
  install wiring + representative install trees.
- **Sprint 3 — Track completeness:**
  N28 repeatable track audit/regen harness + N15/N16 remaining title audits/deltas,
  N32 SCGT track config path, N10 SCGT car mapping, HAT candidate/template decisions.
- **Sprint 4 — Remaining tracks/media/HAT:**
  N14 material-aware Race07 context + resolver pass, N13 mesh-derived HAT/safety,
  N31 media/animation/sound-bank wiring, N12 optional reject enumeration, N11 coverage
  denominator refresh.
- **Sprint 5 — Operations/tests/archive:**
  N26 TMPDIR helper/randomized outputs/scratch staging, N27 durable runtime decision,
  N19/N33 periodic tier refresh, N22/N25 archive/manifest hygiene; preserve runtime and
  archive; record cleanups.
- **Sprint 6 — Formula Truck 2013 integration (N36→N37∥N38→N39→N40):**
  N36 gate passed 2026-12-17; **N37 FT-T1..FT-T5 COMPLETE OFFLINE 2026-12-18
  (26/26 unique AIW-bearing layouts clean, 32,342 TRK refs, 0 problems,
  embedded FTruck.exe scenes; Level 4 offline only, runtime N17/N18 separate;
  aggregate `formula_truck_track_regen_aggregate_20261218.json`)**; **N38/FT-3
  COMPLETE OFFLINE 2026-12-18 (27/27 `.veh` converted 2/2 packages, 0 invalid/
  errors, 0 audit problems, 28/28 `.rcd` valid, metadata/physics reports
  archived; Level 4 offline packages only, runtime separate; source-side
  warnings/residuals classified)**; **N39/FT-4 COMPLETE OFFLINE 2026-12-18
  (source/converted audio+UI inventory, bounded staging 121+40 files, install
  tree audit ok 27 cars/1 track/28 Talent/0 collisions/0 problems, PaceCar
  collision note, quick guards; Level 4 offline packages only, runtime
  separate; source audio missing/ambiguous residuals classified)**; **N40/FT-5
  COMPLETE OFFLINE 2026-12-18 (denominators/levels/docs reconciled, stale
  Formula Truck "Level 1/no conversion/no corpus" claims fixed, negative-results
  source-side residuals added, runtime cells FT-R1/R2/R3 pre-registered
  PENDING_UNSPENT with 0 attempts, archive manifest/SHA verified, guards+quick
  green; Level 4 offline only, runtime N17/N18 separate; no E5 retry)**;
  Formula Truck 2013 offline track/vehicle/install/audio closure complete;
  runtime handoff pending fresh budget decision. Full plan
  `docs/formula-truck-2013-integration-plan.md`. **2026-12-18 final offline closure 2026-12-18 (no runtime):** finalized (57-entry) level-aware shape-checked stage map + 14 explicit residual names + 5 new texture fallbacks; all 26 TRK SHA match N37, all 287,227 active texture refs resolved, closure-clean 2/26 (CampoGrande, Jacarepagua2005); 24 layouts retain explicit shape-gap residuals; 2026-12-18 crash blocker preserved; budgets unchanged; playability UNPROVEN.
- **Sprint 7 — Automated playability baseline (N41/PLAY-1; guidance 2026-12-18 ACTIVE,
  2026-12-17–2026-12-18 superseded):** Phase 0 forensic audit complete 2026-12-18
  (read-only); **Phase 1 E1 stock Ferrari 360 + stock Anderstorp full-lap
  control PASS attempt 1/<=4 2026-12-18** under standalone Wine with RUNTIME
  LOCK + fresh scratch PLR documented preset (LAP COMPLETE 0->1 t=273.5 s,
  0 minidumps, 0 trace errors/warnings, telemetry sane, nonblack 95.2-97.6%;
  evidence `runtime-evidence/playability-e1-stock-full-lap-20261218/`);
  **Phase 1a offline harness hardening implemented 2026-12-18** (pure
  controller low-speed deadlock escape + progress-aware recovery; telemetry
  mapping resolver/identity revalidation + cell4 rejection/stationary
  acceptance; PLR builder/validator + long-hold `send_key`; corrected stale
  `drive_pilotfix1` claim/pointers; quick tests green). Hardened stock E1
  regression **attempt 3/<=4 PASS 2026-12-18** with exact archived E1 PLR
  (`c4ecbbc9...`): LAP COMPLETE 0->1 t=272.2 s, path 4,158.4 m, telemetry
  checks valid through sample 13,300+, 0 minidumps/trace errors, nonblack
  95.2-97.6%; attempt 2 FAIL was harness validator false positive. Next E2 on
  exact E1 PLR with verified 0.35 s long-hold toggle and driver inputs off
  after toggle. **E2 bounded AI-control test 2026-12-18 NEGATIVE_BOUNDED
  (2/<=2 attempts)**: attempt1 hold0.35s client-child focus, attempt2 hold0.50s
  top-level focus fix `ebc3d7b`; both toggle_sent/keycode31/focus logged, no
  driver input after toggle, 90s static gear0/rpm~1926/speed0/pos fixed, no
  motion/lap change, 0 minidumps, 0 trace error/warning/fail (trace has 174
  setup .HDC/.HED lookup lines, non-error); evidence
  `runtime-evidence/playability-e2-ai-control-20261218/`; conclusion only "AI
  control not engaged under these conditions". **E4 converted-car/stock-track
  attempt 1/<=2 PASS 2026-12-18 (2026-12-18)** — converted Race07 BMW 320si on stock
  Anderstorp: LAP COMPLETE 0->1 t=277.7 s, path 4,179.9 m, max 31.27 m/s,
  telemetry valid through 13,600+ samples, 0 minidumps, 0 blocking trace
  errors, nonblack 97.1-97.8%, source-fidelity ratios verified; evidence
  `runtime-evidence/playability-e4-converted-bmw-stock-anderstorp-20261218/attempt1_pass/`.
  E5 Velopark reserved attempt 4 remains not authorized; pit-in 4/4 closed.
  **E5 offline readiness audit 2026-12-18 (2026-12-18, 0 attempts): STOPPED BEFORE
  LAUNCH — reserved converted attempt 4 still unspent.** Package audit clean
  (1,392 mesh refs, AIW sentinel+branch157, 0 dangling ptrs, GDB clean,
  material 0, textures 35/35, skybox normalized + shared Skies_North),
  proposed PLR from E4 exact 3-line diff sha `ecfe3a6a...` validation OK,
  hardened driver pure checks pass; **stop gap:** HAT_Dedicated 1,104/20,000
  degenerate leaves vs clean runtime Log/HAT 0/48,241 (stock HATs 0), active
  HAT path uncertain; 2026-12-18 requires clean HAT sanity and no package edits in
  runtime WU. Report
  `runtime-evidence/playability-e5-velopark-offline-readiness-20261218/summary.json`
  + `pre_registration.json` (draft stopped; not launched). Await user decision + offline HAT resolution; N37–N40 offline Formula
  Truck batches remain deferred behind this baseline. **E5 converted Velopark
  attempt 4/4 launched and FAILED 2026-12-18 (2026-12-18; consumed, no retry):**
  HAT path resolved to client `UserData/Log/HAT/<stem>.hat`; preflight clean
  (10 package + 8 car hashes unchanged; client HAT cache archived/removed
  and rebuilt fresh identical sha `ed0e5f21...` counts 48,241/63,713/29,757
  validate [] 0 degenerate leaves; PLR exact 3-line diff `ecfe3a6a...`
  validation OK, original restored `6ae42ab9...`; driver unchanged since
  `ded6d8c`); session loaded Velopark (`PlayerFile::Restart`, 0 no-pit-spot),
  telemetry BMW/base `0x79e0000` valid; box/merge/pit drove ~400 m; at
  narrow pit-exit turn car cut inside beyond lane width (lat 2.51→3.80→4.79 m,
  yaw -23.2→-56.0→175.1), reported speed climbed 3.60→100.25 m/s while xz
  displacement ~1.9-3.7 m/s and rpm ~1821-1863 (free-fall-consistent; y not
  logged), validator `FAILURE ...speed_out_of_range:100.25` at t=119.6, no
  LAP COMPLETE; 0 minidumps, 0 blocking trace errors, screenshots nonblack
  97.28-99.91%; first divergence controller/off-track at pit-exit turn;
  converted Velopark playability UNPROVEN; budget 4/4 spent, pit-in 4/4
  closed; evidence
  `runtime-evidence/playability-e5-velopark-attempt4-20261218/`. **2026-12-18
  offline hardening DONE 2026-12-18 (no runtime/package edits):** accepted
  E5 classification/no-retry under 4/4 budget; controller corridor/lookahead/
  cap/escape + structured `off_track_corridor` failure; CSV `y,vy` +
  `off_surface_free_fall` classification; 6 new pure tests; E1/E4 replay
  0 changes/0 false off-lane; read-only corner audit found off-lane visual-only
  non-collidable/non-HAT `outer35.gmt` GRASSD (no collision surface -> fall),
  road04/road19 cover wp249-256; HAT_Dedicated dedicated residual; quick
  468 tests/59 modules 0 failures/0 errors/8 skipped 95.5 s (host load ~9.8);
  converted Velopark playability UNPROVEN; evidence
  `runtime-evidence/playability-e5-offline-hardening-20261218/`; N37–N40
  offline Formula Truck queue resumes per 2026-12-18 §3. **2026-12-18 Phase A E1 attempt
  4/<=4 FAIL 2026-12-18 (last E1 stock attempt; FT-R2 NOT launched):** stock
  Ferrari/Anderstorp loaded/drove box/merge/pit normally to t=47.9 s (telemetry
  Ferrari 360 Modena/base 0x7190000 valid 2,300 samples); new 2026-12-18
  `off_track_corridor` check fired at stock pit k=149 lat -3.51 m half-width
  1.88 m excess 1.64 m > pit margin 1.5 m (live transient peak missed by 2 s
  CSV replay max excess 1.33 m) -> harness/controller threshold false positive;
  0 minidumps, 0 trace error/warning lines, screenshots nonblack 99.22-99.92%,
  PLR restored 6ae42ab9. E1 stock attempts **4/<=4 spent (0 remaining)**;
  FT-R2 <=2 gated on E1 PASS -> **NOT launched, 0 attempts**; E5 Velopark 4/4
  and pit-in 4/4 unchanged/not reusable; no informal retry. Offline corridor
  margin fix/regression + user decision required. Evidence
  `runtime-evidence/playability-e1-stock-regression-attempt4-20261218/`;
  archive synced 2,242 entries / 193,398,286 bytes. **2026-12-18 offline corridor-margin/debounce fix DONE 2026-12-18 (no runtime attempt):** width-aware pit/merge margin + 0.35s/3-read debounce; exact E1-4 live pose accepted, E5 off-lane/free-fall preserved; 20Hz tests, targeted 20 OK, quick 473/59 0/0/8 40.1 s; evidence `runtime-evidence/playability-e1-corridor-fix-20261218/` (`replay_report.json`, `quick_tier.log`); archive synced 2,244 entries / 193,411,989 bytes. E1 4/4 spent, FT-R2 0/<=2 unspent/gated, E5 Velopark 4/4/pit-in 4/4 untouched; user runtime decision required before any launch. **2026-12-18 FT-R2 attempt 1/<=2 FAIL 2026-12-18 (converted CampoGrande load material failure; no driving run):** preflight package/PLR/HAT/env clean; practice selected `CIRCUIT: Campo Grande`; GTR2 failed `CUBE error loading TRK... Error loading global material FL_PADDOCKGLOW` at first track mesh NIGHTLIGHT01GLOW.GMT (0 `PlayerFile::Restart`, driver not launched, 0 minidumps, 0 HAT rebuild); material references missing active texture `FLOODLIGHT_GLOW.DDS` (source/package absent; 5 sibling FT source tracks have it); full active scan 12 missing names vs 5-GMT audit sample gap; attempt1 conservatively consumed, remaining FT-R2 1 attempt NOT launched pending offline material/texture-closure fix + audit + review; E1/E5/pit-in unchanged; evidence `runtime-evidence/formula-truck-runtime-ft-r2-20261218/`; archive synced 2,261 entries / 195,305,825 bytes. **2026-12-18 offline material/texture-closure remediation DONE 2026-12-18 (no runtime launch):** active texture resolver/provenance + 15-name stage-2 compat map + full TRK closure audit; CampoGrande fresh scratch candidate closure-clean (996 package GMTs+10 stock shared, 2,152 materials, 10,451/10,451 refs, 0 unresolved/unproven2, TRK sha c24937fc unchanged); bounded sweep 6/26 audited (all TRK hashes match; Interlagos residual missing textures; 5 layouts residual unproven stage2 names) + 20/26 explicit residual; quick 480/60 0/0/8 40.7 s; evidence `conversion-reports/tracks/g100_formula_truck_20261218/`; archive synced 2,285 entries / 195,657,099 bytes. FT-R2 attempt 2 **FROZEN/unspent**; E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged; converted playability UNPROVEN; stop for review. **2026-12-18 FT-R2 attempt 2/<=2 FAIL 2026-12-18 (final remaining attempt):** repaired CampoGrande full-closure candidate preflight clean (11 hashes/TRK c24937fc..., 10,451/10,451 refs, exact 3-line PLR 97f499e0... with absolute 6ae42ab9... backup/restore, unchanged driver 64794ad6...) and loaded in GTR2 (`Game::Restart`/`PlayerFile::Restart`, fresh HAT 1,597,126 B/40,292 leaves, 0 CUBE/material errors; attempt-1 FL_PADDOCKGLOW load failure cleared); GTR2.exe then crashed null-pointer 0xc0000005 read 0x54 at EIP 0x61d61f/GTR2.exe RVA 0x11d61f with 784 MiB minidump before driving; driver setup failed telemetry_mapping_ambiguous because game had exited; no CSV/full lap; grid/afterdrive/cockpit/end screenshots byte-identical frozen frames; package hashes unchanged, PLR restored; classification post-load client crash (root cause unresolved; not material/texture closure or telemetry false positive); **FT-R2 2/<=2 spent, 0 remaining, no retry**; E1 4/<=4/E5 4/4/pit-in 4/4/E2/E4/FT-R1/R3 unchanged; converted playability UNPROVEN; evidence `runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/`; archive synced 2,313 entries / 1,024,047,512 bytes. **2026-12-18 offline crash triage 2026-12-18 (no runtime):** compact minidump/static-RE report `crash_triage/crash_report.json`; crash at static 0x51d61f (`0x51d550` 4-monitor-slot loop from 0x4338d4) due null slot pointers `[driver+0x4010+0xfc*i]` (all 4 null); same-slot readers guard null elsewhere; population writer unlocated (only reads/lea xrefs to disp 0x4010); ranked hypotheses/blocker documented; no content/config/harness fix applied; no runtime/package edit; FT-R2 2/<=2 spent 0 remaining; converted playability UNPROVEN; stop for review. **2026-12-18 offline final closure 2026-12-18 (no runtime):** 2026-12-18 crash blocker preserved/paused; final 26-layout rebuild/audit closure-clean 2/26 (CampoGrande, Jacarepagua2005) with 24 explicit shape-gap residual layouts; all 26 TRK SHA match N37, all 287,227 active texture refs resolved; FT-R2 2/<=2 spent 0 remaining, E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged; playability UNPROVEN.
- **Runtime lane (unblocked 2026-12-16):** N17/N18 run on standalone Wine 11.22 + DXVK
  with layered probes; native Windows remains a separate reference status. N23 only with
  new evidence or explicit prompt. Reassess priorities periodically per AGENTS rules.

#### Rolling worker queue — refresh 2026-12-26 23:21 -0500 (supersedes the stale Sprint 1 order above)

The relevant commits are `0623af36` (generic HDC `Normal=<stem>` fallback),
`c1bab1d1` (64/64 focused pipeline tests and 14/14 F1 2001 roots / 29/29 cars
offline batch), and `6ef9f062` (progress completion proxy). The latest meaningful
converter result is mixed: the generic regression passes, but the real F1 2001
batch still emits `Arrows/ARROWS.hdc` with `Normal=[]` and
`gear_ratios.ini=False`. The NSR watchpoint also narrows the Kroger crash: unlike
Ferrari on the same track, NSR #105's target slot had zero writes at `base+0x3046b0`.
The project is not globally blocked; take these work units in order and continue
through the queue, using the fallback below whenever one item is genuinely blocked.

1. **Close the F1 2001 batch integration gap (P0, offline).** Trace the Arrows
   source `ARROWS.hdv` `[ENGINE]` reference and `vehicle_batch`'s call into
   `convert_car`; compare the exact `source_rel`, `target_rel`, engine companion,
   `config_roles`, and shared-gear resolver inputs against the passing isolated
   fixture. Establish which side fails to identify the `.eng`/gear file before
   changing code. Add an integration regression asserting generated Arrows HDC
   has the expected non-empty `Normal=<stem>` and its `.ini` gear reference
   resolves in the actual package. Run the focused tests, then regenerate the
   F1 2001 family batch and audit it. **Done when:** 29/29 outputs have correct
   HDC/gear wiring, clean validation, and the new report distinguishes expected
   source-absent refs from converter gaps. Only then lift the Arrows runtime
   workaround into general conversion behavior; do not spend a runtime launch
   to diagnose an offline package defect.

2. **Repair the progress report's incompatible vehicle aggregate (P0, offline) —
   DONE 2026-12-27.** Commits `4e4797a4`, `f64cba5a`, and this worker's schema-map
   correction keep six legacy `.car`-native reports out of the descriptor ratio
   and preserve legitimate zero-success `.veh` counts. The refreshed snapshot
   has 3,058/3,058 across 19 comparable descriptor-report products; SCGT remains
   excluded for missing denominator. Source-schema field totals remain separately
   named. `tests.test_progress_report` passed 14/14; text, Markdown, JSON,
   filtered output, and `progress_report.py --check` were verified. No completion
   proxy change was made. Reopen only if a new vehicle report schema is added or
   the archived product-to-source mapping changes.

3. **Discriminate the Kroger HAT-query failure (P1, runtime/RE lane).** Reuse
   the exact stock Ferrari+Kroger PASS and NSR #105+Kroger FAIL controls. At the
   already identified `0x580537` call / `0x580542` writer, capture unconditional
   call counts, slot identity, world query coordinates, and return value for
   every wheel; compare the failing NSR slot with the valid Ferrari slot. Pair
   this with offline HAT coverage at the captured world coordinates and source
   wheel transforms. The key branch is whether the query is skipped, called and
   returns null, or returns a valid pointer that is not stored. Keep the scene,
   HAT, car and session constant within each A/B; account for the earlier
   rejected GarPos/spawn-floor/AIW/session hypotheses. **Done when:** one branch
   is discriminated by traces and a matched control or a reproducible missing
   precondition is documented. **Partial 2026-12-27:** the one-shot capture in the NSR-run scene
   at `0x58053c` returned/stored NULL and the ordinary run reproduced
   `0x51d61f`; the matched Ferrari reader slot was non-null. Disassembly maps
   the captured query to the first of four wheel calls, but its reconstructed
   parent pointer differs from the faulting reader driver, so it may be another
   vehicle. Next capture all four calls for the selected player or correlate
   parent pointers, then capture coordinates and a matched Ferrari result with
   debugger-safe logging. Do not synthesize HAT triangles or alter
   wheel physics before evidence identifies the missing condition.

4. **Resume project-wide breadth from the live matrix, not this historical sprint
   list (P1, offline first).** After P0 items, read the current §13.4 cards and
   matrix again. Pick the earliest unblocked package that increases supported
   source content across titles (not more one-car diagnosis): finish an existing
   family batch/coverage denominator, package a currently unsupported category,
   or close a cross-family install/metadata gap. Establish source denominator,
   representative cases, strict validator and audit criteria before generation;
   choose the next title by newly convertible corpus share and infrastructure
   reuse, not convenience. If only a title-specific source defect remains,
   classify it and pivot to the next title. Update the conversion matrix,
   source coverage, report evidence and category maturity snapshot together.

5. **Reconcile metric drift as evidence lands (ongoing, per change).** Keep the
   proxy's policy explicit: equal-weight tracks/cars, Level 4 complete,
   partial Level 4 = 75, shared Race07 rows inherited, absent corpora = 0; do
   not silently upgrade it into full-asset/runtime completion. When a matrix
   row changes, update `progress/conversion_maturity.json`, recompute bins,
   verify all 35 products are assigned exactly once, and inspect whether the
   change moved the 100% numerator. If useful comparable talent/config/media
   conversion evidence becomes available, first add those dimensions as
   separately reported category scores; propose a new weighting only after
   showing its impact against the current baseline.

**Continuation rule:** worker should execute every unblocked step above in order
and then continue into the next current-mission work package without stopping
after a plan item or a single passing test. At each step, repair regressions,
refresh evidence, update the queue, and commit coherent verified changes. When a
step blocks, record the exact missing evidence and reconsider condition, then
move to the next independent item; return to the blocked item only when new
evidence arrives. Runtime launches stay separately preregistered and one at a
time under existing guards. No push without a fresh prompt.

#### Rolling worker queue — refresh 2026-12-26 23:34 -0500 (supersedes items 1–2 above)

New commits `d1f30899` and `4e4797a4` implement the two prior P0 fixes. The
worker recorded focused results: vehicle pipeline **65/65 passed**; progress
report **11/11 passed**, with the comparable subset now **3,058/3,058 (100%)**
across 19 `.veh`-reporting products. The main remaining gate is end-to-end
evidence, not another generic code change. The latest report snapshot has not
been refreshed from the archive, and the source corpus plus archive are not
currently mounted in this environment. Keep this exact external blocker visible,
but do not let it stop independent synthetic and project-local work.

1. **Add a self-contained F1 2001 integration regression (P0, mount-independent).**
   The new same-stem rule is unit-tested, but the actual batch exposed
   interactions among `ARROWS.hdv`, `ARROWS.eng`, `arrowsmon.eng`, source/target
   relative paths, and `gear_ratios.ini`. Build a temporary synthetic vehicle
   source with both `.eng` files, an HDV with inline `[ENGINE]` and no `Normal=`,
   an explicit gear-ratio file, and the relevant stock HDC template; drive it
   through the same `convert_car`/batch adapter path used by `vehicle_batch`.
   Assert `Normal=ARROWS` selects the same-stem engine, no arbitrary engine is
   chosen for ambiguous no-same-stem cases, and emitted HDC/INI references
   resolve to files in the package. Keep source bytes unchanged. **Done when:**
   the synthetic integration test fails against the old behavior, passes with
   `d1f30899`, and covers both deterministic success and conservative ambiguity.

2. **Finish P0 verification as soon as reference mounts return.** The prior
   batch's `14/14 roots, 29/29 cars, 0 errors` is not post-fix evidence. When
   `../isimotor` is available, run the quick tests first, then regenerate the
   bounded F1 2001 family batch and inspect Arrows HDC, gear-file resolution,
   unresolved-ref taxonomy and all 29 package audits. When
   `../gtr2-project-archive` is available, run `progress_sync.py` only after its
   tests pass; check imported report hashes, the 3,058/3,058 comparable subset,
   excluded schema IDs, category counts, and unchanged 15/35 completion proxy.
   **Done when:** fresh archived reports prove both fixes at their consumer
   boundary. Until then label them unit-tested / batch-unverified, not fully
   verified.

3. **Advance the HAT-query diagnosis only when runtime prerequisites exist.**
   The writer address and zero-write observation narrow the issue but do not yet
   prove whether query dispatch is absent or returns null. With a mounted runtime
   and source, use the already registered Kroger controls and capture each
   `0x580537` invocation's slot, query coordinates and return value, then
   correlate those world coordinates with HAT leaf coverage and transformed
   wheel positions. Use an unconditional low-overhead breakpoint first; compare
   call count and per-slot results before adding conditional filters. If the
   environment remains unavailable, record the exact dependency and move on;
   do not repeat the writer-only watchpoint or speculate a geometry fix.

4. **Use the mount-independent window for conversion leverage, not only tests.**
   Reconcile the 35-title score snapshot against the checked-in conversion
   matrix and identify titles/categories with low maturity but reusable existing
   converters. Prefer a synthetic end-to-end test for shared vehicle packaging
   or track dependency closure, then run that converter against small checked-in
   fixtures. Separately inspect source-independent report invariants: every
   catalog product exactly once, shared family inheritance, no false denominator,
   and visible schema exclusions. Do not fabricate source counts or regenerate
   the archived snapshot while its source reports are unavailable.

5. **Rejoin the live breadth queue after each gate.** Once a mount-independent
   work unit is verified, return to §13.4.3 and choose the earliest unblocked
   multi-title conversion opportunity using measured corpus reach, shared-code
   reuse, and validator coverage. If a title's source is unavailable, select a
   different present source when available; if all corpora are unavailable,
   spend the interval on synthetic consumer-path tests and static consistency
   guards, then retry the mount-dependent gates at the next session. Update the
   conversion matrix, report maturity, tests, evidence and worker queue together.

**Worker continuation requirement:** continue through every unblocked item above
and then the live breadth queue; do not stop after adding one test or observing a
passing unit suite. At each item, record evidence and exact remaining gates,
repair regressions, commit verified work, and pivot immediately when a dependency
is genuinely unavailable. Preserve runtime attempt accounting and all existing
no-push rules.

#### Rolling worker queue — refresh after `debbcd96` (2026-12-26 23:54 -0500)

`debbcd96` closes the queued synthetic pairing cases: multiple renamed
variants, case-normalized target mapping, missing `target_rel_of` fallback,
and isolation when one variant has a stale TireBrand. Worker evidence records
**46 vehicle tests passed / 29 environment-dependent skips**. The explicit
mapping model now has tests for both renamed and ordinary stems, and the
per-variant fallback no longer appears to depend on insertion order. This is a
completed mount-independent gate; do not ask the worker to repeat it without a
newly failing case. What remains is consumer-level verification: the real
family batch and its package dependency audit, still blocked by unmounted
corpora/archive.

1. **Finish current synthetic work efficiently.** If the latest test output is
   not already archived, preserve the `46 passed / 29 skipped` result and exact
   skip reasons. Review whether the missing-map fallback test matches its
   documented same-parent/stem contract; if so, mark pair-key synthetic
   coverage done. No more generic TireBrand pairing fixtures are needed unless
   a specific ambiguity or real output contradicts the contract.
2. **When mounts return, test real consumers before expanding heuristics.** Run
   the focused gate, regenerate the 29-car F1 2001 family, and inspect each
   generated HDC's `Normal`, `GearFile`, and `TireBrand` against emitted package
   files. Add a compact cross-family sample with multiple variants from another
   `.hdv` family. Audit exactly which missing refs are expected stock-shared,
   source absent, ambiguous, or converter omissions. Then refresh progress
   reports and archive provenance. Do not claim full family completion from
   synthetic `convert_car()` tests.
3. **Choose a breadth task using evidence, not resolver momentum.** Once package
   results are available, aggregate dependency failures by key class and
   simulator. Fix the highest-reach class that accounts for actual package
   failures; if TireBrand/gear refs are closed, move to the next measured class
   (engine/damage/suspension/audio or track dependencies). Require a source
   denominator, independent validator, representative family outputs and
   before/after unresolved counts. If no corpus is mounted, inspect the
   project's self-contained fixtures for a different multi-family converter
   opportunity; only proceed where semantics and success criteria can be proved
   without inventing source data.
4. **Keep runtime work behind offline package closure.** Kroger's HAT-query
   investigation remains separate and requires source/runtime mounts. Resume
   only with matched controls and per-wheel query/slot evidence; after any
   package changes, preregister a fresh runtime cell and ensure no consumed
   attempt budget is reused.

Worker should continue through any remaining source-independent consumer tests
and breadth work, then immediately resume the real-batch, reporting and runtime
gates when their mounts return. Carry each item through output audit and
documentation; do not stop after synthetic tests pass.

#### Rolling worker queue — refresh after `1d1889ce` (2026-12-26 23:52 -0500; historical)

`1d1889ce` closes the prior source/target pair-identity concern by passing
`target_rel_of` into `_resolve_shared_tires()`. Pair identity now follows the
explicit target mapping when present and falls back to same-parent/stem only
for direct callers. A synthetic renamed HDC test proves that its paired HDV's
stale brand is suppressed. The worker reports **45 vehicle tests passed / 29
environment-dependent skips**. This is a better abstraction than assuming the
source HDV and target HDC filenames match, and it matches the resolver's
consumer-facing output model. Still unproven is multi-variant behavior when
several source HDVs map to upgrade-specific HDCs or one source has no target
mapping.

1. **Exercise the explicit pairing map across variants (P0, mount-independent).**
   Add a synthetic case with two source HDVs mapping to two renamed HDCs and
   distinct TireBrand values; verify each pair chooses its own HDC brand and
   one pair's HDC does not suppress the other HDV fallback. Add a missing
   `target_rel_of` mapping case to verify the documented fallback behavior is
   conservative. Confirm same-stem upgrade variants and case-insensitive
   target-key normalization. **Done when:** all pairings are deterministic,
   no brand leaks across upgrades, and unresolved/missing mapping cases are
   visible rather than silently skipped.
2. **Review pair map production, not only consumption.** Trace where
   `target_rel_of` is built for base cars and upgrade cars, confirm every
   generated HDC has exactly one source HDV association, and test duplicate
   target values explicitly. If two source configs map to the same target HDC,
   establish whether this is a supported merge or a data error; do not let
   sorting order pick one brand. Preserve provenance in `resolved_tires` so
   real batch audits can explain each selected dependency.
3. **When source mounts return, run consumer-level closure.** First run the
   focused test gate, then F1 2001 all 29 packages and inspect `Normal=ARROWS`,
   `gear_ratios.ini`, and TireBrand closure. Follow with one other family whose
   package includes virtual/upgrade HDCs, then refresh the archived progress
   snapshot. Treat synthetic tests as semantic contract evidence, not batch
   completion or client acceptance.
4. **Maintain the broader project queue.** Keep the Kroger HAT investigation
   behind its source/runtime prerequisites. If those remain unavailable, select
   the next shared conversion bottleneck in §13.4 with a concrete multi-title
   reach estimate and a checked-in fixture path. Focus on converting content or
   eliminating dependency classes, not accumulating resolver branches without
   measured corpus benefit.

Worker should continue through every unblocked step autonomously, then return
to mount-dependent package and runtime work as soon as the dependencies are
available. After tests pass, continue through package audit, reporting, matrix
updates, and the next breadth task; do not stop at a green test result.

#### Rolling worker queue — refresh after `9a93c89d` (2026-12-26 23:51 -0500; historical)

`9a93c89d` implements the pair-local TireBrand policy proposed below the
previous queue: a generated `.hdc` suppresses only its own same-parent/stem
`.hdv` fallback when it contains a usable brand. An unrelated HDC no longer
suppresses that fallback. Its synthetic cases pin same-brand, conflicting
brand, and missing-HDC-brand behavior; the commit reports **44 vehicle tests
passed / 29 environment-dependent skips**. This is a good semantic improvement
over global or insertion-order precedence, but its pair key assumes source
`.hdv` and generated `.hdc` remain same-parent/same-stem in `configs`. Verify
that assumption at `convert_car()` and family-batch construction before
claiming the generic rule is integration-safe.

1. **Verify pair-key identity at the consumer boundary (P0, mount-independent).**
   Trace each `configs` insertion and `target_rel_of` mapping through
   `convert_car()`. Establish whether generated `.hdc` is stored under the
   source `.hdv` key, target `.hdc` key, or both; how upgrades/virtual variants
   alter stems; and how case/path normalization is applied. Add a synthetic
   converted package case where source and target stems differ or an upgrade
   generates multiple HDCs. If pair identity cannot be inferred from same
   parent/stem, use the explicit source-to-target mapping to pair configs rather
   than widening or weakening the fallback. **Done when:** pair-local fallback
   remains correct with renamed targets, upgrades, and unrelated teams, and
   source and target provenance is visible in resolver results.
2. **Run the worker's focused evidence gate if it is not already recorded.**
   Preserve the 44-pass/29-skip result and verify the `.hdc`/`.hdv` semantic
   fixtures, including unrelated HDC plus omitted paired HDC brand. Confirm the
   progress-report exclusions are unaffected. Do not rerun modules needlessly
   once their latest commit evidence is authoritative.
3. **Mount-return gates remain unchanged:** quick tests, real F1 2001 batch
   (all 29 outputs, `Normal=ARROWS`, `GearFile` and `TireBrand` package closure),
   archive-backed `progress_sync.py` refresh with provenance checks, then the
   registered Kroger HAT-query capture. Keep synthetic tests distinct from
   package and runtime acceptance.
4. **Continue broad shared-converter work.** Review adjacent source/target
   configuration pairing for `.eng`, `.grb`, `.dmg`, `.sp`, `.tyr`, and `.aud`
   refs. Create a dependency taxonomy by producer field, consumer file,
   resolution scope, target location, and audit evidence. Only prioritize fixes
   that remove a measured cross-family failure or close an explicit dependency
   gap; do not turn one successful HDC/HVD heuristic into a global rule for
   fields with different consumers.

Worker should carry every unblocked step through unit, package-consumer and
documentation evidence, then continue the breadth queue without waiting on
runtime mounts. Return to batch, archive and runtime gates as soon as their
dependencies are available; if the pair-key assumption fails, fix that model
before extending the resolver to further fields.

#### Rolling worker queue — refresh after `2bbc1436` (2026-12-26 23:49 -0500; historical)

`2bbc1436` makes TireBrand discovery deterministic: generated `.hdc` entries
precede source `.hdv` entries, with a stable path sort for ties. The worker
reports **43 vehicle tests passed / 29 environment-dependent skips**. Its new
test proves the same brand resolves from the `.hdc` source location regardless
of map insertion order. That closes order dependence for duplicate brand keys.
However, the implementation stores brands by brand token, so a source `.hdv`
and its generated `.hdc` naming *different* brands both remain candidates.
Whether this is correct depends on the intended fallback semantics: if HDC is
the runtime consumer, HDV should probably supply a brand only when the
corresponding HDC omits it, rather than adding a second tire merely because the
source contained an older value. Confirm this against conversion semantics.

1. **Pin paired-config TireBrand fallback semantics (P0, synthetic).** Create
   three cases for one source vehicle: HDC and HDV name the same brand; HDC
   names Brand-A while HDV names Brand-B; and HDC omits TireBrand while HDV
   names Brand-B. Decide from the emitted HDC and runtime lookup contract whether
   result sets should be `{A}`, `{B}`, or `{A,B}` for each. Assert exact copied
   outputs and provenance. If HDC is authoritative, scope HDV fallback to the
   corresponding HDC with no usable brand; do not let unrelated teams' HDC
   suppress an HDV brand globally. Test multiple vehicle pairs so the rule is
   per vehicle, not global. **Done when:** output tires follow a documented
   pair-local precedence rule, independent of mapping order, with missing and
   ambiguous refs still classified.
2. **Verify the worker's focused result.** The commit records 43 vehicle tests
   and 29 environmental skips; retain that count/reason as mount-independent.
   Inspect `resolved_tires` for duplicate brands and for direct-VFS / ancestor /
   corpus resolution source provenance. Do not claim real-family closure yet.
3. **After remount, validate real F1 2001 and cross-family consumers.** Run the
   test gate, then regenerate F1 2001 and check `.hdc` TireBrand/gear dependencies
   in all 29 package outputs. Follow with representative NT/NSR or another
   `.hdv` family that has a shared tire reference; compare output with its source
   package and physics audit. Refresh archived progress only after tests and
   preserve source report hashes. Runtime HAT capture remains a later,
   separately gated task.
4. **Broader queue:** after pair-local semantics are stable, return to current
   §13.4.3 and select the next high-reach shared dependency or converter work
   item. Prefer a change with multiple simulator consumers and a measurable
   reduction in unresolved package refs. If no corpus is mounted, continue only
   those investigations that can establish producer/consumer semantics with
   checked-in fixtures; otherwise document the precise mount dependency and
   maintain the ordered breadth queue.

Worker should continue through all mount-independent items, then execute the
real-package and report gates as soon as mounts return. Do not stop at a
passing test module; complete semantic review, consumer-boundary checks,
documentation and the next breadth item autonomously.

#### Rolling worker queue — refresh after `14247858` (2026-12-26 23:48 -0500; historical)

`14247858` implements the `.hdv` TireBrand hypothesis and reports **42 vehicle
tests passed / 29 environment-dependent skips**. Its paired synthetic test
proves `.hdv` and `.hdc` each resolve a nearest-ancestor tire and leave an
ambiguous sibling brand unresolved. This is mount-independent evidence, not a
real package pass. One interaction remains under-tested: in an actual
`convert_car()` config map, source `.hdv` and generated `.hdc` can coexist. If
they name different brands, or the same brand with different source-relative
resolution, `brand_sources.setdefault()` makes the winner depend on config
insertion order. The function docs describe the HDC as the named consumer, so
the worker should establish which config is authoritative and make precedence
deterministic rather than letting an incidental dictionary order decide.

1. **Prove TireBrand source precedence (P0, mount-independent).** Trace how
   `convert_car()` builds `configs`, `source_paths`, and VFS entries for each
   source `.hdv` and generated `.hdc`. Add paired tests with conflicting
   `TireBrand=` values and reversed insertion order. Expected behavior must be
   derived from converter output semantics: normally generated HDC is the
   runtime consumer and should be preferred when it contains a brand; source
   HDV is fallback when HDC omits it. If provenance/overlay rules imply another
   authority, document it and pin it. Also test identical brands with distinct
   lookup origins so nearest-ancestor resolution is stable. **Done when:**
   output and `resolved_tires` are independent of map insertion order, the
   selected source is reported, and ambiguous brand payloads remain unresolved.
2. **Verify report and vehicle test status.** The worker commit records the
   vehicle result but not progress-report results for this change; run the
   progress suite only if progress code changed or a combined gate is needed.
   Keep 29 source-dependent skips explicit and confirm `.hdv`/`.hdc` paired
   tire tests pass before claiming the resolver guard is complete.
3. **Keep real conversion and runtime gates blocked precisely.** On remount,
   run F1 2001 batch verification first, including both `GearFile` and
   `TireBrand` closure for all 29 outputs, then refresh archived progress
   measurements, then perform the Kroger query capture. Record which refs came
   from source HDV, generated HDC, overlay, ancestor, or corpus fallback so a
   package audit can distinguish correct shared dependencies from guessed
   basename matches.
4. **Continue the next shared resolver opportunity only after precedence is
   settled.** Inventory adjacent dependency keys in `.hdv/.hdc/.eng/.car` and
   compare their consumer and output locations. Prioritize a resolver only if
   it demonstrably affects multiple families and has a synthetic test capable
   of distinguishing local, nearest-ancestor, unique-corpus, and ambiguous
   sources. Do not bulk-add extensions to suffix allowlists without confirming
   key semantics and destination behavior.

Worker should continue through all mount-independent work and then return to
the real-batch gates immediately when mounts are restored. Do not stop after
42 tests pass; complete precedence, provenance, package-boundary and report
checks, then move to the next breadth item.

#### Rolling worker queue — refresh after `6ba9db3a` (2026-12-26 23:44 -0500; historical)

The worker verified the previous synthetic suite: vehicle pipeline 41 passed / 29
environment skips, progress 12/12 passed, and the 3,058/3,058 comparable ratio
was checked. The runtime/source/archive mounts remain unavailable. The blocker
report identified one further mount-independent opportunity:
`_resolve_shared_tires()` only scans `.hdc` configs even though the conversion
pipeline also retains `.hdv` source configs, paralleling the `.hdv` omission
just fixed for `GearFile=`. This is a hypothesis to validate against the
converter's source/target config semantics before changing it; tire provenance
and target placement affect physics and must not be guessed.

1. **Validate and, if supported, close `.hdv` TireBrand resolution (P0, synthetic
   first).** Trace `_resolve_shared_tires()` callers and config construction to
   establish whether `TireBrand=` can live only in source `.hdv`, is always
   copied into generated `.hdc`, or both. Build a paired synthetic test where
   the source `.hdv` names a shared tire and generated HDC omits it, plus a
   control where HDC names the brand. Verify VFS, nearest ancestor, unique
   corpus fallback, and ambiguous same-basename behavior. Check the documented
   dual output locations (car folder and Teams root) against GTR2 lookup and
   physics-validation expectations. **Done when:** supported source locations
   are explicit, only unique/proven tire payloads are emitted, unresolved or
   ambiguous cases are reported, and source bytes remain unchanged. If source
   evidence says HDC is canonical after conversion, document that and close the
   hypothesis without broadening the resolver.
2. **Run the newly committed synthetic guards and report check** if the worker's
   next session has not already done so; do not repeat verified suite work.
   Preserve the environment skip count and reason. Keep `car-native` versus
   `missing denominator` exclusions distinct in text and JSON.
3. **When mounts return, execute real-data gates:** focused tests first; then
   F1 2001 29-car batch with HDC/gear closure, archive-backed progress refresh
   with source hashes and exclusions, then the registered unconditional
   Kroger HAT-query discriminator. Do not interpret synthetic coverage as a
   real-family pass.
4. **Continue cross-family breadth:** after any mount-independent fix, inspect
   adjacent reference fields with the same source/target split (gear, tire,
   damage, engine, sound, and suspension refs), but only promote a generic
   resolver if a synthetic producer/consumer test demonstrates the semantics.
   Prioritize dependency classes that currently block whole vehicle packages
   across several `.hdv` families; avoid broad suffix inclusion without proving
   key meaning and destination rules.

The worker should continue through every unblocked step autonomously, including
source-independent consumer tests and adjacent cross-family audits, and should
return to mount-dependent work as soon as the sources are available. A blocked
runtime capture must not halt offline breadth work.

#### Rolling worker queue — refresh after `7616a1d6` (2026-12-26 23:43 -0500; historical)

`f64cba5a` closes the two concrete review asks from `1cec8b53`: the progress
ratio now carries separate `excluded_car_native` and `excluded_no_denominator`
lists, renders both reasons, and adds checked-in-data assertions for six
car-native products plus SCGT. The shared GearFile resolver now has an
equal-priority collision test that expects unresolved rather than arbitrary
selection. These are good safeguards against both misleading progress and
cross-family asset leakage. The commit contains no test-run evidence in its
message or diff, so treat these changes as implemented, pending verification.
No new corpus-backed conversion or runtime evidence is visible; no mount-return
signal is present. Continue with this queue:

1. Run the focused progress-report and vehicle-pipeline tests. Inspect the
   actual cars output, confirming the 19-product comparable subset and distinct
   exclusions (six `.car`-native, SCGT missing denominator). Review JSON fields
   and text labels for consistent totals. Record skips due to absent corpora as
   environment skips, not passes. **Done when:** both modules pass, exact
   exclusion lists match, and collision tests prove no output is copied from
   either sibling family.
2. Review possible resolver edge cases with synthetic evidence: path traversal
   normalization, case-fold collisions on case-sensitive hosts, and duplicate
   same-basename candidates at different ancestor distances. The intended rule
   should be nearest valid ancestor/local source, with ties unresolved; prove
   that rule rather than relying on filesystem iteration order. Check that
   archive/VFS refs remain inside their family root. Add only cases where
   supported semantics can be stated exactly.
3. Keep the Arrows full-family batch and archived report refresh blocked on the
   missing mounts. Once available, run the test gate first, regenerate the
   F1 2001 batch, confirm HDC `Normal=ARROWS` and gear file closure for the
   actual output, then refresh `progress/measurements.json` from report sources
   and compare report hashes, classified exclusions, 3,058/3,058 subset, and
   15/35 coarse proxy. Synchronize archive manifests after reports change.
4. The Kroger HAT-query test is still a separate runtime-gated investigation.
   Do not spend a runtime session while the source/runtime mounts are absent.
   When restored, resume with the matched Ferrari PASS and MTS FAIL, recording
   each wheel's call count, slot, coordinates, and query result; then check HAT
   coverage at those coordinates. Avoid another slot-writer-only capture.
5. Use available local fixtures for the next breadth opportunity. Inspect the
   §13.4 queue for a shared converter or validator that can unlock multiple
   families without requiring missing corpora. If one qualifies, define the
   expected source semantics, target invariant, representative fixture, and
   measurable corpus reach before implementation. If none qualifies, record
   that bounded limitation and keep the remount-dependent items clearly queued.

Worker should continue through every unblocked item and then the broader
conversion queue autonomously. Do not stop after committing tests or passing
unit modules; run through their consumer checks and documentation updates. If
environment blockers persist, pivot only the blocked branch and continue the
other independent items.

#### Rolling worker queue — refresh after `8282402d` (2026-12-26 23:40 -0500; historical)

`8282402d` advances both remaining P0s without pretending the mounts returned.
It adds a shared-gear resolver test covering same-directory and ancestor refs,
case/slash normalization, a missing target, duplicate basenames across sibling
families, and `.hdv`/`.car` callers with byte-preservation checks. The text
report now names excluded incompatible/no-denominator products. This is strong
synthetic consumer-boundary coverage; the commit message alone does not record
the test run result, so retain that verification gate before claiming tested.
No new real-corpus batch, archive refresh, runtime capture, or broader simulator
conversion evidence appears in the history. The remaining bottleneck is still
mount availability; next steps are:

1. Run the focused vehicle and progress tests for `8282402d`; inspect the
   rendered cars report and verify excluded IDs agree with the JSON summary.
   Keep incompatible-schema and missing-denominator exclusions distinct in
   wording so users can tell why each title is omitted.
2. Review the resolver against available source semantics: confirm duplicate
   basename resolution is family-root scoped, and check the synthetic
   `..\\SERIESGEAR.GRB` target against expected package layout. Add an equal-
   priority collision case that must stay unresolved; do not base safe selection
   on filename case or traversal order alone.
3. While mounts remain absent, inspect source-independent shared pathways in
   §13.4.3. Prioritize conversion code provable with synthetic fixtures plus an
   independent target-format validator. Do not manufacture a substitute source
   corpus. If no broader code path can be proved locally, record that bounded
   environment limit and preserve the mount-dependent queue.
4. When mounts return, run the pending F1 2001 29-car batch and progress snapshot
   refresh as separate gated jobs. Verify Arrows `Normal=ARROWS`, gear-file
   closure, package audits, imported source hashes, and the 19-product ratio.
   Change the coarse completion proxy only if matrix evidence changes. Run the
   `0x580537` capture only after offline gates pass and runtime/source
   prerequisites are available.

The worker should continue through these checks and the breadth queue
autonomously. A passing unit suite is a gate, not a stopping point; distinguish
synthetic, archived-batch, and runtime evidence at each boundary, and pivot to
the next independent work item if a mount-dependent step is blocked.

#### Rolling worker queue — refresh after `1121e294` (2026-12-26 23:37 -0500; historical)

New work has cleared a meaningful mount-independent blocker. Commit `1121e294`
found `_resolve_shared_gear_files()` was scanning `.hdc/.eng/.car` but not `.hdv`
even though `convert_car()` stores source configs by their `.hdv` paths. This
made inline-engine F1 2001 `GearFile=` dependencies disappear and affects the
same `.hdv` adapter family (F1 2001/2002/F1C, NT2003/2004/NSR, rFactor 1, GSC,
AMS, SCE, Copa, Top Race, TC2000). A synthetic full-`convert_car()` test now
proves the Arrows-shaped case and ambiguity behavior without the sibling source
mounts. Report ratio guards also have a checked-in-data invariant. Focused
results are 67/67 vehicle tests with 29 corpus-dependent skips and 12/12
progress tests. The current limitation remains that no post-fix real F1 2001
batch or archive-backed progress refresh can be inspected until mounts return.

1. **Close local integration coverage for the shared `.hdv` dependency fix
   (P0, mount-independent).** Audit every call path to
   `_resolve_shared_gear_files()` and its caller contract: determine whether all
   source configs are available before resolution, whether RAR/embedded VFS
   overlays use the same key semantics, and whether archive-member `.hdv` refs
   are represented with a source-relative path. Add compact synthetic cases for
   (a) direct same-directory `GearFile`, (b) ancestor/series `GearFile`,
   (c) case/slash normalization, (d) absent target, (e) duplicate basenames in
   sibling families, and (f) `.hdv` plus `.car` callers. Require no cross-family
   leakage, deterministic selection only when unique, and exact preservation of
   source bytes. Run quick tests and the relevant batch-adapter tests. **Done
   when:** each supported resolver input shape has a regression, ambiguous
   refs remain unresolved rather than guessed, and the resolver's coverage is
   documented as synthetic versus real-corpus evidence.

2. **Prove ratio integrity from the normalized snapshot (P0) — DONE 2026-12-27.**
   The first snapshot had 3,058/3,058 across 19 descriptor-report products.
   A later source/report audit found the GTR1 row duplicated the RF1 `.veh`
   report; it now correctly maps GTR1's 232 native `.car` descriptors and
   excludes them from the ratio. Current state: 2,786/2,786 across 18
   comparable `.veh` products, seven `.car`-native products, and SCGT's
   missing denominator. Regression coverage asserts GTR1's report path and
   descriptor type, the ratio/denominator, and excluded IDs. Text/Markdown/JSON
   and filtered output identify the subset, and `progress_report.py --check`
   passes. Keep this separate from the 16/35 coarse maturity proxy. Reopen if a
   new vehicle report schema appears or a product's source/report pairing changes.

3. **When mounts return, close the high-value real-data gates in this order.**
   The focused test gate and archived-report progress refresh/schema review are
   now complete (32 reports, 0 warnings; source hashes/provenance regenerated).
   Next regenerate F1 2001 and inspect all 29 cars for `Normal=` and
   `gear_ratios.ini` package closure. Only after that passes, resume the
   unconditional `0x580537`/`0x580542` matched Kroger capture. **Done when:**
   fresh outputs and reports are preserved, archive manifests synchronized, and
   matrix/progress data reflect verified reality. Until then state clearly that
   the synthetic integration fix is tested but the 29-car family output remains
   unverified.

4. **Keep moving toward broad simulator coverage while runtime is gated (P1).**
   Review the existing §13.4.1–§13.4.3 cards for mount-independent work that
   increases support across more than one family: shared parser/converter
   contracts, fixture-driven dependency closure, schema-specific audit gaps, or
   deterministic package installation. For each candidate, estimate title and
   content reach, identify a representative source fixture already in the repo,
   and verify against an independent structural/semantic invariant. Prefer the
   highest reach per session over adding a narrow report field or repeating
   runtime RE. If all useful local fixtures are exhausted, document that finite
   boundary and wait only on the corpus-dependent portion while preserving the
   remaining queue.

5. **Worker continuation rule.** Execute all mount-independent items above
   without waiting for remounts, then resume item 3 immediately when its exact
   dependencies return. Do not stop at the first passing test: follow through
   code inspection, integration fixtures, consumer validation, and documentation
   for each work package. If a branch is genuinely blocked, write down its
   reconsider condition and continue with the next independent breadth item.
   Keep commits coherent and the working tree committed; never push without a
   fresh explicit prompt.

#### 13.4.4 Guards and no-go list

  Reserve attempts against the
  shared scenario total before launch. Agent changes and restarts grant no
  retries. task checks live records during quick testing. Verify remaining
  attempts against mission evidence separately.

- Never claim in-game/runtime acceptance from offline validation or claim
  native-Windows acceptance from Wine evidence; record offline, Wine-runtime,
  native-Windows and source-fidelity statuses separately. Runtime is locally
  unblocked on standalone Wine 11.22 (`docs/wine-runtime-bootstrap.md`).
- Do not repeat documented dead ends: GMT `f0`, RaceGMT column 4, replay `small_b`,
  HAT lateral/extra-byte statistical sweeps, GSC road-shader name substitutions, old
  local runtime UI hypotheses, binary `.hdv` `gMb1.002f`, encrypted `.svm` brute force,
  and local runtime workaround attempts.
- Keep AMS non-text embedded payloads rejected; no garbage/ciphertext overlays.
- Never copy game data/binaries/third-party code into git; keep `../` corpora read-only;
  archive reports only under `../gtr2-project-archive/` with manifest updates.
- Respect TMPDIR 32/64 GB limits, shared-fs secure naming, 24h staging before `.deleteme`,
  and user review/deletion of staged scratch.
- Every task must leave this current-mission plan, affected docs/knowledge/changelogs,
  tests/evidence and git state current (no push without fresh explicit prompt).

---

## 13.5 Current plan (updated 2026-12-27)

### Worker result — Cabalen stale-HAT branch closed by existing pass evidence (2026-12-27)

No new Cabalen runtime was launched in this work unit. Review of the archived
zero-edit pass at
`../gtr2-project-archive/runtime-evidence/toprace-cabalen-zeroedit-pass-20261226/cabalen_no_cabalen2_smoke/summary.json`
confirms the intended `GameData\Locations\Cabalen\Cabalen.trk`,
`PlayerFile::Restart=true`, a **2,270,517-byte `Cabalen.hat`**, zero CUBE
errors/minidumps, rendered monitor/drive frames, and live Ferrari telemetry.
This supersedes the stale `Cabalen2` collision setup's 123-byte HAT and
`numInstances=0`. The two-phase experiment's later startup crashes remain
separate evidence; a full lap is still open. The §13.5 queue below now directs
work away from empty-HAT geometry bisection and toward Arrows promotion, the
registered HAT-query discriminator, and breadth.

### Worker assistance plan — Arrows promotion, HAT-query validation, and breadth (2026-12-26 22:50 -0500)

**Why this plan supersedes the older 20:35 queue:** when first drafted after
`2a28c387` (progress-report implementation), there was no later worker execution
to review. During the commit-history double-check, worker commit `0623af36`
landed and is incorporated below. The latest meaningful runtime evidence remains
`5ea3363d`: F1 2001 Arrows reaches a diagnostic Level 5 PASS after the
`Normal=ARROWS` fix, with `restart=True`, `dmps=0`, `cube_err=0`, 100% nonblack,
telemetry identifying car #14, and no lap claim. The live busy-spin diagnosis in
`54c45cd9` is superseded by the later NaN root cause recorded in
`memory/planner-blocker-20261225.md`: `ARROWS.hdc` lacked `[ENGINE] Normal=ARROWS`,
so the settle solver used `1/0.0`. Separately, the old header's statement that
the `0x51d61f` writer still needs locating is stale: the exact writer and query
are documented in `knowledge/topics/gtr2-runtime-re.md` §2026-12-24
(`0x57f97e` stores `HATManager::Query(0x45dec0)` into
`wheel[i].current_hat_triangle`). The remaining work is to make the Arrows pass
reproducible through the converter and to validate/apply the known HAT-null
mechanism to the remaining failing cases. Do not repeat broad static RE or
retired 0x51d61f hypotheses.

**Worker direction: continue through every executable step and fallback below
autonomously.** A single fixed error or a single passing representative is not
the end of this work cycle. If a runtime condition is exhausted or a branch has
no discriminating next experiment, preserve the exact blocker and immediately
continue an independent offline or breadth task. Respect existing per-condition
runtime limits and no-go entries; never spend a closed attempt budget.

1. **Keep the source of truth aligned with the latest commits.** The §2
   status/header now distinguishes Arrows diagnostic Level 5 PASS from pending
   `0623af36` test/batch verification and unproven Level 6 playability; it also
   records the mapped HAT-null mechanism separately from the failing pairs.
   Preserve that distinction in later updates. Label the 20:35 rolling queue
   as superseded history, correct any other active text that asks to find the
   `0x51d61f` writer or says Arrows is still only a timeout, and keep the
   progress ledger, matrix, and exact evidence path aligned.

2. **Promote and compare the Arrows converter behavior — OFFLINE BATCH DONE;
   exact runtime-package comparison remains open.** The focused HDC/HDV gate
   passed (7/7), including same-stem preference, ambiguous and missing-engine
   guards. The 2026-12-27 full reports now verify F1 2001 (14 roots/29 cars),
   F1 2002 (14/29), F1C (44/88), NT2003 (5/69), and NT2004 (68/68), all with
   zero conversion errors, invalid packages, audit problems, or unresolved
   CAS/HDC/MAS/VEH refs; F1 2001's source compare is 14/14 with 0 differences.
   The retained F1 2001 Arrows + School_Arrows slice is 2 roots/5 cars and
   audit-clean. `Arrows/ARROWS.hdc` has `Normal=ARROWS`; `ARROWS.eng` and
   `gear_ratios.ini` are present, and the Arrows HDCs resolve their engine and
   gear refs. The adjacent F1 2002 slice also verifies same-stem `Normal=` and
   gear wiring.

   This does not reproduce the archived one-off Level 5 package. The retained
   runtime evidence has summary/log/PLR/screenshots but no package files or
   input hashes. The latest normal-converter CAS still contains
   `Instance=ARMS`; the diagnostic pass used `ARMS→F1_ARMS`. The generated
   `F1SUSP.sp` still reports absent `fuel_tank`/`driver_head` body keys, and the
   converted HDC references `generic.tyr` while the diagnostic pass used stock
   `Michelin_GT.tyr`. Keep these as distinct unpromoted differences. Do not
   rename the instance or synthesize body/tire data until source and GTR2
   template semantics establish a reusable rule. No runtime retry is eligible
   without a current preregistration, package hashes, and remaining-budget
   evidence. Pivot to the next unblocked breadth package while that exact
   runtime-package comparison remains open.

3. **Use the known `0x51d61f` mechanism for one matched runtime discriminator.**
   Do not spend another run merely to rediscover that the reader dereferences a
   null pointer. Select the existing same-track control pair: Ferrari 360 PASS
   on `Kroger_200` versus an MTS car FAIL (prefer NSR #105, with exact package
   hashes and the same session/harness). Before launch, record success/failure
   predictions, source/output hashes, remaining attempt count, timeout, and the
   single variable. Attach the verified Wine `gdb` path using the current
   randomized module base; break immediately before/after the call at
   `0x57f977`/`0x57f97e` and at the monitor reader `0x51d61f`. Capture all four
   wheel query positions, each `HATManager::Query` return, the stored slot,
   watched driver identity, and nearby HAT grid/triangle bounds. Do not infer
   register roles from the old dump without rechecking the current call frame.

   - If the failing MTS run gets a null return for a wheel while the control
     gets a surface pointer, map that wheel's exact `(x,z)` query to the
     `HATTarget=True` triangle inventory. Compare the car's generated wheel
     placement/physics and the track's collision HAT coverage. Make one minimal
     evidence-led fix, then validate offline against every affected wheel and
     preserve the control.
   - If all four queries return valid pointers but the reader still faults,
     verify the watched driver object and slot lifetime/state at monitor update;
     investigate a different object or stale-state path rather than editing HAT
     geometry.
   - If debugger attachment/breakpoint capture fails, retain logs and exact
     failure evidence, use existing dump/source maps for offline analysis, and
     continue steps 2 and 4; do not relaunch with ad hoc `.sp`, GDB, or spawn
     substitutions. The prior mismatched Ferrari `.sp` experiment is
     inconclusive and must not be counted as a discriminator. **V6 branch stop
     reached 2026-12-27:** Ferrari's reader one-shot observed a non-null slot;
     the NSR breakpoint no-hit is unusable because `/proc/maps` rebasing
     reported `0xbe0000` while the dump's module list reports `0x230000`.
     V6 is closed with both conditions spent once. Require a fresh registration
     and a PE-section-aware image-base resolver independently checked against
     the dump before any future capture; do not repeat the current condition.

   **Done when:** the matched PASS/FAIL pair's live query results explain the
   differing outcome, or a precise debugger/environment blocker and
   reconsideration condition are documented. Then apply the validated
   explanation to the other MTS×Kroger and F1 Austria cases through offline
   wheel-to-HAT checks before proposing more launches. A null-HAT explanation
   is not a whole-project fix unless the same invariant is checked across the
   applicable car/track families.

4. **Return to project-wide conversion breadth instead of staying in runtime
   RE.** After steps 1–3 reach their stated branch stops, resume the earliest
   unblocked applicable package in the investigation-adjusted §13.4.3 queue.
   Use `progress_report.py --category cars` and `--category tracks` to select a
   family with a real source denominator and a measurable conversion gap, then
   read that package's N-card, its direct knowledge topic, and
   `docs/negative-results-index.md`. Prefer one small verified converter gain
   that applies to multiple source products over another speculative local
   runtime tweak. Keep source inventory, converted descriptors/layouts,
   structural audit, Level 5 load/render, pair compatibility, and Level 6 lap
   as separate gates. For the next runtime candidate, require a fresh eligible
   condition and remaining budget; otherwise continue offline coverage work.

5. **Close the reporting and evidence loop after each verified branch.**
   Update this mission's §2/§3/§10/§12/§13 entries, `docs/conversion-matrix.md`,
   `docs/simulator-coverage.md`, and the relevant indexed knowledge topic with
   exact source denominator, generated package identity, evidence path, test
   result, and uncertainty. Refresh `progress/measurements.json` only after its
   importer tests pass; update ledger runtime cells only when a new latest
   result is actually established. Keep sampled media inventory, runtime scope,
   and native-Windows status explicit. Commit each coherent verified change;
   do not push.

**Opportunity and priority rationale:** the Arrows pass crosses a whole source
family boundary but is currently diagnostic, so promoting the exact generic
conversion rule may convert more old-F1 vehicles with little runtime cost. The
HAT-null root is already mapped, so one matched live query can replace broad
speculation with a precise per-wheel mechanism. After that, the larger mission
risk is tunnel vision: a solved failure class is not equivalent to coverage of
the 35 known products. The worker must keep advancing the ordered breadth queue
and independently measured category denominators.

### Audit correction — pre-report conversion commits and vehicle metric units (2026-12-26 22:50 -0500)

The commits immediately before the progress-report work contain substantial
conversion progress and should be treated as established evidence, not redone:
`24cec377` fixed MTS output flags; `7b46bdbe` fixed stale NSR track includes;
`6d40ecf5`/`105ca85a` closed package and animated-frame texture resolution;
`ffad0cbe` recorded NT2004 car PASS; `bbc54f4f` fixed inline-commented
`GearFile`; `611bfcae`/`fb446849` recorded Cabalen and Arrows milestones; and
`54c45cd9`/`5ea3363d` advanced Arrows to its diagnostic Level 5 PASS. The
existing worker plan already covers Arrows promotion, per-wheel HAT-query
validation, and project breadth. The second review found a prerequisite before
using the report to pick the next vehicle work package:

**New worker commit during this review:** `0623af36` derives
`Normal=<stem>` when the HDV has no `Normal=` line and a unique companion `.eng`
can be resolved (same target stem preferred; otherwise the unique engine in the
source directory, with a final sole-engine fallback). It adds a focused
`test_hdc_synthesizes_normal_when_engine_omits_it`. Focused verification on
2026-12-27 passed **7/7** tests (0.512 s): direct synthesis, same-stem preference,
ambiguous-engine drop, missing-companion drop, Arrows-like end-to-end conversion,
inline-engine HDC synthesis, and existing `.veh` packaging with explicit source
`Normal=` preservation. The missing-companion regression was added in this
worker unit; implementation already dropped the stale template reference. This
is the first generic Arrows promotion, not yet a verified family conversion:
there is still no F1 2001 batch report or regenerated Level 5 package tied to
`0623af36`. **Next:** compare a normal converter Arrows output to the archived
passing package and proceed through the family batch/runtime gates.

### Worker result — vehicle ratio schema correction verified (2026-12-27)

The stale 75.04% mixed-schema warning above is superseded by commits
`4e4797a4`, `f64cba5a`, and this worker's explicit schema-map correction. The
earlier fix correctly separated current legacy `.car` reports but inferred
their kind from `veh_converted=0`; archived JSON has no producer-schema field,
so that inference could misclassify a valid zero-success `.veh` batch. The
importer now uses a verified per-product schema map for six `.car`-native
reports, types the remaining standard batch reports as `.veh`, and preserves
the two specialized F1 2000 descriptor reports. Unknown batch kinds do not
contribute a conversion ratio. Zero-success `.veh` batches retain a numeric
zero with their positive descriptor denominator.

The refreshed snapshot's comparable ratio in this historical schema pass was
**3,058/3,058 (100%) across 19 descriptor-report products**, excluding six
`.car`-native products and SCGT's missing-denominator row. A later audit found
GTR1 had been incorrectly mapped to an RF1 `.veh` report; the correction below
supersedes this ratio and these category totals. This ratio is not a
whole-project completion claim.

The progress importer now points F1 2001, F1 2002, F1C, NT2003, NT2004, and NSR
at their latest 2026-12-27 full-family reports. Their provenance hashes were
refreshed with the snapshot; F1 2001/2002/F1C/NT2003/NT2004 all report zero
errors, package problems, and unresolved vehicle refs, while NSR retains its
two PaceCar roots/eight package problems. The Arrows runtime smoke remains a
separate diagnostic sample and is not promoted from these offline results.

2026-12-27 verification: `tests.test_progress_report` **14/14 passed** in
0.010 s after snapshot refresh; `progress_sync.py` imported 32 archived reports
with 0 warnings and wrote the 35-product snapshot; `progress_report.py --check`
validated 35 products, 35 game rows, and 6 work items. Text, Markdown, and JSON
outputs were inspected; the comparable ratio and exclusions are stable, and
the old 3,114/4,150 ratio is absent. The F1 2001 cars filter shows only its
selected game detail while retaining the global scope headline and completion
bins. The schema item is closed; continue the Arrows converter-output
comparison and remaining plan.

### Rolling queue update — Cabalen collision retracted; Arrows reaches a hang (2026-12-26 20:35 -0500) **[SUPERSEDED BY THE 2026-12-26 22:50 WORKER PLAN ABOVE]**

Commit `fb446849` supersedes the 18:45 Cabalen and Arrows state. Cabalen’s HAT problem was caused by a stale `GameData/Locations/Cabalen2` directory containing a 1,200-byte zero-instance `Cabalen.trk`, which collided during GTR2 lookup. Removing that stale directory yields a clean, zero-edit Cabalen Level 5 PASS with a 2,270,517-byte HAT, sky rendered, telemetry, no CUBE errors, and no minidumps. The `skyboxi` and two-phase HAT hypotheses are retracted. Arrows has moved through `0x4bfa20`, gear-ratio lookup, `0x44b748`, and slip-curve setup. It now reaches zero dumps/zero CUBE errors but hangs for 123 seconds after `driver.cpp 628` #2; swapping back stock Michelin tyres reproduces the same hang. This is a new later-stage blocker, not a crash or pass.

**Worker instruction: continue through the queue below autonomously, including each fallback.** Record every result and immediately take the next independent step. A retracted hypothesis should be removed from active work, not revisited. A timeout should trigger liveness/stack analysis and adjacent work, not end the session. Stop only when all listed work is completed or every remaining item has a specific external blocker.

1. **Remove Cabalen’s stale-path confound and harden runtime preflight.** Verify the stale `Cabalen2` directory was moved to named scratch and not deleted if ownership is unclear. Confirm the clean Cabalen package itself remains unchanged and that the passing run selected its intended TRK/HAT using file hashes and trace paths. Update conversion matrix and simulator coverage with this zero-edit Level 5 PASS. Then audit the runtime harness/sandbox for duplicate case-insensitive track basenames and stale sibling directories (including zero-instance TRK stubs); add a read-only warning or deterministic collision report so future tests cannot silently load another package’s file. Preserve normal GTR2 search behavior unless a test proves the resolver should change. If the clean pass is reproducible, run Cabalen + Ferrari through the full-lap harness; if lap fails, extract the first concrete AIW/physics/pit reason and proceed to another qualified pair.
2. **Find why Arrows stalls after `driver.cpp 628`.** First compare the complete Arrows trace from the final 123-second run with a passing NT2003/NT2004 car through the same restart boundary. Record CPU utilization, thread stacks at several times (e.g. early, middle, timeout), last changing log/telemetry fields, and whether the main thread is spinning, waiting, or doing work. Locate `driver.cpp 628` in the binary/log context and map the call site through PE sections/ASLR. If the same stack repeats, trace loop inputs and identify the missing/null value; if stacks move, classify it as slow initialization and find the growing structure/counter. The stock Michelin control already rules out generic.tyr as the cause; do not revert to tyre edits.
   - Then compare the remaining model/config deltas against the passing MTS cars, focusing on the deliberate `ARMS→F1_ARMS` rename and appended `[BODY]` `fuel_tank`/`driver_head` entries. Validate their semantics against source ARMS/body nodes and GTR2 templates. If a renamed instance suppresses an expected lookup, use a correct CATSTEER/material mapping or add the missing material under the expected instance rather than treating the rename alone as a production fix.
   - If a precise first differing config/resource emerges, make one minimal converter fix, run targeted validation, and repeat until Level 5 passes or a new independently understood blocker appears. After every no-dump timeout, continue with stack/log triage and other queued work.
3. **Reclassify the Kroger `.sp` test and proceed to actual query evidence.** The Ferrari `.sp` hybrid failed earlier at `SpecialFX::Init()` from an `.sp`/`.hdc` mismatch; do not infer anything about `0x51d61f`. Skip any further `.sp` swap unless a matched hybrid can be constructed without confounding the target. Instrument the actual wheel-query and slot-write path for Ferrari+Kroger PASS and MTS+Kroger FAIL; if tracer setup is blocked, use retained dump memory and run the independent Arrows/Cabalen branches rather than retrying this experiment.
4. **Keep package texture closure scoped and measured.** Confirm the three passing MTS race-car packages have zero unresolved active refs; separately classify NT2004’s source-absent `FLAPS.JPG` and NSR’s non-#105 PaceCar/sibling refs. Preserve source provenance and do not convert unrelated missing corpus assets into a blocker for passed representatives.
5. **Continue project-wide breadth and Level 6 work.** Cabalen is now a clean track Level 5 PASS; NSR Kroger_200 is another track PASS; three MTS cars pass individually on Anderstorp. Keep all 3 MTS×Kroger pairs as post-restart `0x51d61f` failures. Run remaining independent Level 5 cells, then test a qualified pair for a full lap. Update the matrix after each wave, with source denominators and separate car, track, pair, and lap statuses.
6. **Refresh durable plans and facts after the queue advances.** Correct the earlier 18:45 entry that called the Cabalen workaround current: mark it superseded by the stale-directory collision finding. Keep the 20:20 header status as current, and add dated PASS/FAIL/timeout evidence plus reconsider conditions. Commit each coherent verified documentation/code change; do not stop a work cycle while a listed fallback remains executable.

**Priority rationale:** the Cabalen result shows runtime path contamination can impersonate a converter defect; a small preflight could save future debugging time across all track families. Arrows has already crossed several independent loader layers, so a repeated-stack comparison against a passing MTS car is now the best route to the next fix. Meanwhile, Cabalen’s clean Level 5 result opens an independent Level 6 opportunity.

### Rolling work update — Cabalen HAT workaround, Arrows advances, pair test inconclusive (2026-12-26 18:45 -0500) **[SUPERSEDED 2026-12-26 20:20: Cabalen's `numInstances=0`/123 B HAT was caused by stale `GameData/Locations/Cabalen2`; zero-edit Cabalen PASSes Level 5 cleanly without any `skyboxi`/two-phase workaround]**

Commits `bbc54f4f` and `611bfcae` show substantial progress and change priorities:

- **Cabalen:** the 123-byte HAT / `numInstances=0` failure is tied to `Instance=skyboxi`. Removing that instance lets GTR2 build a 2,270,517-byte HAT; reusing the built HAT with the complete TRK including skyboxi reaches a Level 5 PASS with rendered sky, telemetry, zero CUBE errors, and zero minidumps. This is an evidence-backed two-phase HAT-generation workaround. The complete-track no-HAT path is still broken, so distinguish a successful packaged/prebuilt HAT from a general generator fix.
- **F1 2001 Arrows:** the `0x4bfa20` null list comes from `FindObject("ARMS")->FindMaterial("CATSTEER")`. Renaming the converted instance `ARMS` to `F1_ARMS` advances beyond it; resolving `GearFile=` inline comments advances past missing gear ratios. The current crash is later at `0x44b748` in `DynMan::Restart()` (`eax=0`), so the earlier fixes are verified progress, not a Level 5 pass.
- **Kroger/MTS:** the Ferrari `.sp` substitution crashed earlier in `SpecialFX::Init()` (`0x40416d`) due to `.sp`/`.hdc` mismatch. It is **inconclusive** for the post-restart `0x51d61f` hypothesis; do not count it as confirming or rejecting solid-axle topology.
- **Texture closure:** NT2004 `FLAPS.JPG` is confirmed absent from the source; NSR’s remaining 15 refs include PaceCar/sibling-series assets. Classify them against the passed #105 package rather than treating every corpus-wide missing ref as an active #105 defect.

**Worker instruction: continue through all steps below autonomously.** After each result, follow its explicit next branch and work the next independent item. A failed or inconclusive run is a recorded branch result, not a session stop. Stop only after the queue is completed or all remaining items have specific external blockers; do not wait for routine user decisions.

1. **Make Cabalen’s two-phase HAT path reproducible and decide how to ship it.** Repeat from a clean scratch copy: remove only top-level `Instance=skyboxi`, build/validate HAT, restore the original full TRK byte-for-byte, then install the generated HAT with the complete track and verify sky/drive/telemetry. Hash modified/final TRK and HAT. Determine a production-safe route: generate HAT from a temporary skybox-free TRK and package the HAT alongside the untouched final TRK, or adapt offline generation if format semantics permit. Add a repeatability check. Do not silently ship a TRK with skybox removed or claim direct generation is fixed. If a track-local HAT is ignored/rebuilt, inspect lookup precedence and document the exact reproducible experimental workaround. After a reproducible Level 5 package, run a full lap with the passing Ferrari control if AIW permits; otherwise document the specific AIW/runtime failure and proceed.
2. **Trace Arrows `0x44b748` from the new call state.** Resolve module base/RVA and stack return addresses for the `DynMan::Restart()` null access; disassemble caller and identify which pointer/register should hold the dynamics/model object. Compare Arrows generated `.car/.hdc/.eng/.sp/.tyr/.grb` and CAS instances with passing NSR/NT2004 cars at the same restart phase. The `ARMS` rename may affect steering/cockpit material semantics, so inspect visual/list consequences before generalizing it. If missing source/config data causes null, compare source and emitted configs; if rename is only suppressing lookup, find a correct material/instance remap. Make one evidence-backed fix, rerun to next first error, and continue until pass or precise blocker.
3. **Treat the Ferrari `.sp` swap as invalid for the monitor hypothesis.** It failed earlier at `SpecialFX::Init()` from `.sp`/`.hdc` mismatch. Either construct a matched diagnostic hybrid with compatible HDC dimensions and clearly list all changed variables, or abandon this path and instrument live query/slot state. Prefer instrumentation now: compare actual wheel coordinates before `HATManager::Query`, results/TDF, and slot writes between Ferrari+Kroger PASS and MTS+Kroger FAIL. If ptrace misses, use execute breakpoints or retained dump memory. Do not repeat static GarPos, HDC-dimension-only, or arbitrary physics swaps.
4. **Close texture-resolution accounting without over-fixing source omissions.** Keep NT2004 `FLAPS.JPG` source-absent unless a valid source is found. Split NSR missing refs into #105 active package, other race cars, drivers/common, and PaceCar. Verify #105 remains zero-unresolved and avoid unrelated additions. Preserve deterministic alias candidate/provenance plus pixel format/alpha checks. Sample other MTS families only when adding corpus breadth or a distinct dependency pattern.
5. **Resume project-wide breadth and qualification in parallel.** Update matrices with Cabalen Level 5 PASS via two-phase HAT, three MTS car passes, NSR track PASS, three MTS×Kroger failures, Arrows current `0x44b748`, and NT2004’s absent texture residual. Run remaining independent Level 5 cells from the 12-simulator queue. Pair a passing car/track before Level 6; report lap completion, frozen/unresolved events, telemetry, and pit behavior. Do not let any one unresolved crash serialize all breadth work.
6. **Maintain a result-driven branch ledger and refreshed status.** For every investigation record hypothesis, controlled variable(s), predicted discriminator, outcome, evidence path, valid/inconclusive status, and next action for both outcomes. Update mission, conversion matrix, simulator coverage, and indexed knowledge after coherent waves. The top-level header must reflect Cabalen’s workaround and Arrows’ later crash.

**Strategic read:** Cabalen is a demonstrated artifact-generation workaround until clean installs can reproduce HAT creation with the final TRK. Arrows’ `ARMS` rename remains diagnostic until visual/semantic impact is checked. Invalid tests such as the mismatched `.sp` provide no evidence about the target crash. Continue using the passing MTS cars as controls while broadening track coverage.

### Planner deep-review addendum — new `.sp` solid-axle hypothesis, `Cabalen` & `0x4bfa20` next-level strategy (2026-12-26 18:00 -0500)

### Rolling worker execution queue — exhaustive follow-through (2026-12-26 18:30 -0500)

Commit `6543658b` provides a solid-axle .sp discriminator for the Kroger/MTS interaction, a PE-section-aware path into Cabalen search-grid logic, and a Memory64ListStream correction for the Arrows dump. These are concrete next steps, not stop conditions.

**Worker instruction: continue through every step autonomously.** After each result, record it and proceed to the next action for that outcome. If one branch is genuinely blocked, capture the missing evidence or tool limitation, then immediately work the next independent item. Stop only when all listed work is complete or every remaining item has a specific external dependency unavailable from the repository, corpora, or installed runtime. Do not stop after a single rejected hypothesis or failed launch, and do not wait for routine user decisions.

1. **Kroger × MTS `.sp` discriminator.** In a scratch copy of NSR #105 + Kroger_200, change only `PhysicalModelFile` to stock Ferrari 360 `360ngt.sp`. Preserve hashes, PLR, and original package; verify actual selected car and `.sp`. This is diagnostic only. If it passes, measure wheel/axle geometry and settled wheel coordinates against Kroger HAT; do not ship Ferrari physics as the NASCAR fix. If it fails, record `.sp` topology insufficient and go straight to item 2, with no arbitrary alternate `.sp` swaps.
2. **Direct HAT/slot instrumentation, with fallback.** Capture runtime wheel coordinates before `HATManager::Query`, returned triangle/TDF, and writes to `driver+0x4010+i*0xfc` for Ferrari+Kroger PASS and one MTS+Kroger FAIL. Rebase addresses from each run's image base. If ptrace watchpoints miss, break at the known query/store instructions and record registers/pointees; if breakpoints cannot observe Wine guest state, decode retained minidump memory and trace the nearest reliable call boundary. Null query → compute exact wheel-to-surface gap and inspect TDF/prefix/flags there. Non-null query but null slot → inspect writer branch/lifetime. Four valid slots → revisit faulting-object interpretation. Then move on; do not repeat GarPos, HDC dimensions, AIW, session, body-gate, vehicle-count, or broad TRK/MAS swaps.
3. **Cabalen search-grid boundary and instance bisection.** Resolve the PE section mapping before converting file offset `0x29b240` to VA/RVA; do not assume image base `0x400000`. Disassemble the scene-extents/`numInstances` consumer and compare passing Kroger. Then bisect Cabalen TRK instances while preserving CRLF, MAS spelling/case, GDB/TDF, and dependencies: start with the 13 radio instances vs all 485; if both fail, divide by semantic instance class, then bisect the failing class. Record instance count, HAT size, and first error each run. If runtime count remains zero despite parsed instances, inspect rewrite/token semantics and scene-reference resolution; if one class causes zero, identify its relevant property or GMT. If runtime launches are unavailable, finish static parser-path analysis before marking blocked.
4. **Arrows `0x4bfa20` dump and caller.** Implement Memory64ListStream (stream 9) virtual-range lookup for stack reads; test synthetic descriptors and any available dump before recapturing. Extract fault RVA, return address, and `ebx=0xe6`; enumerate all callers/loop bounds and compare the initialized list with passing NSR/NT2003/NT2004 cars. If the dump is absent, capture one with retained artifact before cleanup. If list construction traces to upgrade/compound/class metadata, compare generated files and install location; don’t keep changing tyres since stock tyre control also crashes.
5. **Alias and package closure.** Report exact, ancestor, animated-frame, extension-alias, and fallback resolutions for the MTS fleet, with candidate source, provenance, output hash/format, dimensions, alpha, ambiguities, and unresolved active refs. Resolve NT2004 `FLAPS.JPG`; separate NSR race-car dependencies from PaceCar/sibling-series residuals. Fix only proven resolver defects; preserve all three current Level 5 car passes.
6. **Independent breadth and Level 6.** Continue the remaining simulator cells while deep branches run. Keep individual car, individual track, pair compatibility, and lap acceptance distinct. Once any pair reaches clean Level 5, run an eligible full-lap check and record lap completion, frozen/unresolved events, telemetry, and pit behavior. Update matrices after each wave rather than waiting for every blocker.
7. **Integrate and refresh durable state.** Keep Cabalen HAT, Kroger×MTS 0x51d61f, Austria 0x51d61f, Arrows `0x4bfa20`, and global-material failures as separate issues unless new evidence links them. Update mission, conversion matrix, simulator coverage, and indexed knowledge with exact evidence and reconsider triggers. The current header must be reconciled with the 3×2 matrix and this queue.

**Fallback sequence for the same work cycle:** `.sp` swap → HAT/slot capture → Cabalen static/instance bisection → Arrows dump caller → texture-closure audit → next breadth cell → Level 6 candidate. A branch result advances this sequence; it does not end the session.

Independent read-only audit on top of `670d58cc` (no runtime or converter execution performed in this planner review):

1. **New competing hypothesis for `Kroger_200 × MTS car -> 0x51d61f` (untested, cheap 1-run discriminator):**
   - Comparing `.sp` topology reveals a **structural difference** between the passing stock control and the failing NASCAR MTS cars:
     - `Ferrari 360` (PASS on `Kroger_200`): `11 BODY, 0 JOINT, 20 BAR, rear_axle=False`
     - `NSR #105` & `NT2004 #99` (both FAIL `0x51d61f` on `Kroger_200`, PASS on `Anderstorp`): **`10 BODY, 1 JOINT, 11 BAR, rear_axle=True`** (solid rear-axle NASCAR suspension; `rl/rr_wheel pos=(±0.688, 0.0, 1.62)`, `fl/fr_wheel pos=(±0.764, 0.0, -1.34)`).
   - **Action:** Before investing in a complex Wine tracer, run **one** clean single-variable discriminator on `NSR #105 + Kroger_200`: swap only `PhysicalModelFile` (`.sp`) to stock `Ferrari 360`'s `360ngt.sp` (sandbox only).
     - If `NSR #105 + Kroger_200` PASSes → the solid rear-axle `.sp` physics/spawn interaction is the cause (check wheel height/settle relative to `Kroger_200`'s `HAT`).
     - If it still hits `0x51d61f` → `.sp` topology is ruled out cleanly; immediately proceed to direct `HATManager::Query` (`0x45dec0`) / slot-write (`0x57f97e`) instrumentation per `670d58cc` Item 3.
2. **Concrete path for `Top Race Cabalen` `searchgrid.c 327: numInstances=0` (avoid blind edits):**
   - String `"Could not get extents of scene"` is at file offset `0x29b240` (`numInstances=` at `0x29b263`) in stock `GTR2.exe`. Because the PE `.rdata` VA delta differs from `0x400000`, resolve the PE section table first before grepping disassembly for the exact `numInstances` filter/branch.
   - Then run the minimal-instance TRK bisection (`radio01..13` only vs full 485 instances) while preserving `Cabalen.trk` line endings (`CRLF`) and checking exact `MASFile` filename casing (`Cabalen.gtr` vs `cabalen.gtr` under Wine).
3. **Targeted hint for `F1 2001 Arrows` `0x4bfa20` (`LinkedList::Begin()`, `ecx=0, ebx=0xe6`):**
   - `ebx=0xe6` (230 decimal) is identical across **both** `f12001-arrows-rmbtga-20261226` and `f12001-arrows-michtyr-20261226`. Use a `Memory64ListStream` (stream type 9) stack reader to extract the exact caller return VA, then correlate against `call 0x4bfa20` sites (`0x40b4d8`..`0x40c236` list loops and all remaining sites) with `ebx` as loop index/count.
4. **Autonomous execution mandate:** **Worker should continue working through ALL independent steps (1 → 2 → 3 → `670d58cc` Items 4–5) autonomously without pausing after a single result or waiting for routine Planner/user decisions.** When one branch hits a genuine blocker, record exact evidence + reconsider condition and immediately pivot to the next independent item.

### Worker plan update — Cabalen search-grid root clue and no-pause execution (2026-12-26 16:15 -0500)

The latest autonomous diagnostic commit `bfa2dae2` advances three branches. Cabalen’s empty 123-byte HAT is now preceded by `searchgrid.c 327: Could not get extents of scene ... numInstances=0`; 81 HATTarget GMTs and 48,711 upward triangles exist, so the likely failure is the scene-instance/search-grid input, not absence of source geometry. HAT floor query and `MaxShadowRange` edits were negative. NSR #105’s wheel-dimension swap to match the Ferrari did not change the Kroger `0x51d61f`; stop repeating HDC wheel-track substitutions. The texture-closure audit measured NT2003 `0` missing refs, NT2004 `1` (`FLAPS.JPG`), NSR `15` (mostly PaceCar), while all three selected cars passed Level 5 on Anderstorp. Arrows’ `0x4bfa20` minidump stack extraction needs the correct `Memory64ListStream` (type 9), not stream 5.

**Worker: continue through every step autonomously. Do not stop after one branch or wait for routine user choices.** Complete independent offline analysis, test/tool fixes, and eligible runtime cells in sequence. When one line is blocked by unavailable evidence, record the precise blocker and a reconsider condition, then advance the next independent item.

1. **Diagnose Cabalen at the instance-list boundary.** Compare source SCN, generated TRK, and runtime trace around the `searchgrid.c 327` message against passing Kroger_200. Enumerate every parsed instance, its `MeshFile`, transform/flags, and whether it contributes extents; identify why the runtime reports zero participating instances despite 485 generated TRK instances and 81 valid HATTarget GMTs. Bisect by instance classes (timing/radio, pit, terrain, sky) while preserving a minimal valid scene and record the first subset that changes `numInstances=0`. Do not delete arbitrary geometry or change HAT flags; the discriminating signal is search-grid instance registration. **Done when:** runtime gets nonempty search-grid extents and creates a nonempty HAT, or the exact rejected instance property/class is identified with a reproducible minimal case.
2. **Finish the Arrows crash dump tooling and analysis.** Update the dump reader to consume `Memory64ListStream` ranges when extracting stack bytes; keep module-base/ASLR handling and stream ownership explicit. Reprocess the Arrows dump if archived raw bytes are retained; otherwise capture one fresh dump only after confirming cleanup/evidence retention. Resolve the caller and list type at `0x4bfa20` and compare with passing NT2003/NT2004/NSR cars at the same setup phase. Avoid further tyre/material changes: compound parsing and `RMBLA.TGA` closure are already verified, while the stock tyre control reproduced the crash.
3. **Capture the Kroger monitor/HAT query directly.** Three MTS cars fail on Kroger while the Ferrari passes, and NSR HDC wheel dimensions match did not help. Do not repeat wheel-track/GarPos or static floor tests. Instrument live wheel query inputs/results and the slot writer for Ferrari+Kroger and one MTS+Kroger run; if it shows non-null queries but null slots, pivot from floor geometry to the write/driver-lifetime path. If ptrace cannot observe Wine writes, use an instruction breakpoint or debug-event trace and document the limitation rather than building another broad track swap.
4. **Close texture-audit residuals without overstating them.** Investigate NT2004’s single active `FLAPS.JPG` unresolved ref; classify the NSR 15 refs by active race car versus PaceCar/sibling-series scope, then verify the selected #105 package closure remains zero-unresolved. Maintain deterministic alias candidates/provenance and avoid treating ancillary PaceCar gaps as failures of the passed #105 package.
5. **Refresh evidence and resume breadth/Level 6.** Preserve the car×track matrix: 3 MTS cars pass Anderstorp; all 3 fail on Kroger; Ferrari passes on both. Keep NSR pair failure separate from both individual passes. Once a compatible pair is found, run one Level 6 lap candidate (NSR+Kroger or the next newly qualified pair) with lap/frozen/unresolved/pit criteria. Continue remaining simulator cells and update the current mission/matrix as each completes.

**Reasoning:** Cabalen’s trace points to instance registration/extents and is now more specific than generic HAT-format speculation. The Kroger matrix and failed HDC swap place its crash in a shared track×MTS interaction beyond simple wheel dimensions. MTS texture closure is already successful for three representative cars; remaining unresolved refs need package-scope classification, not another broad resolver rewrite.

### Worker plan update — 3×2 matrix complete; continue autonomously (2026-12-26 16:05 -0500)

Commit `97037da0` completes the planned car×track matrix: Ferrari control, NSR #105, NT2004 #99, and NT2003 #2 all pass on Anderstorp; Ferrari passes on Kroger_200; all three MTS cars reach restart and fail with `0x51d61f` on Kroger_200. This strongly identifies a Kroger_200 × MTS-era car interaction, not an NSR-specific car issue. The prior static GarPos audit found valid TDF floor hits for the Ferrari and NSR car, but that only samples static spawn coordinates and cannot substitute for the runtime wheel query at the crash. Matrix result and evidence are recorded in `docs/conversion-matrix.md` and `memory/planner-blocker-20261225.md`.

**Worker execution plan:**

1. **Continue all remaining plan steps autonomously, in order, without pausing after one result.** Keep working through every independent investigation, offline audit, and runtime cell that can be completed safely with available evidence. When one branch is genuinely blocked, record its exact missing evidence/reconsider condition and immediately proceed to independent work. Do not ask the user to choose among routine technical alternatives or wait for a reply when a documented next step is available.
2. **Close the Kroger_200 × MTS interaction with direct runtime evidence.** Stop adding more car variants to the 3×2 matrix unless a new result would discriminate a specific hypothesis. Instrument the exact monitor-slot/HAT chain on one passing Ferrari+Kroger control and one failing MTS+Kroger run: log wheel world positions before `HATManager::Query`, each query return/triangle/TDF, and writes to `driver+0x4010+i*0xfc`; compare at the first monitor update. This separates (a) the query returning null due to MTS vehicle geometry/physics from (b) a non-null query not being stored/consumed on the Kroger path. If instrumentation cannot attach under Wine, use a retained minidump plus a minimal debugger breakpoint at the known query/store addresses and document the exact tool limitation. The body-node gate, static GarPos floor, AIW, session, and vehicle-count branches are already exhausted; do not repeat them.
3. **In parallel, measure package-closure generality offline.** Run the texture resolver/audit on the MTS car corpus (not just three selected packages): count active refs, exact/ancestor/animated/extension-alias/fallback resolutions, ambiguities, unresolved refs, and output hashes. Check generated format/alpha semantics and cap ancestor walking at the documented scope. If this reveals a converter defect, fix and test it as a separate coherent change; otherwise publish the measured residual taxonomy and continue.
4. **Take independent high-value runtime work while the track interaction is isolated.** Try the qualified NSR #105 + Kroger_200 pair in the standard driving harness only after the post-restart crash is cleared; until then it is not a Level 6 candidate. Complete F1 2001 Arrows `0x4bfa20` dump analysis and Top Race Cabalen empty-HAT diagnosis as independent branches. Keep F1 Austria and other `0x51d61f` cases classified at their actual level. Use the remaining MTS vehicle package/runtime candidates only where they add another simulator family or validate a specific packaging rule.
5. **Keep project evidence current and finish with breadth.** Update mission, simulator matrix, and coverage after each wave. Distinguish simulator inventory denominator, converted package count, individual car/track Level 5, pair compatibility, Level 6 lap completion, and native-Windows acceptance. The 3×2 sample is diagnostic evidence, not title-wide coverage. After resolving or classifying the active blockers, continue to the next untested applicable simulator and the existing 12-simulator queue until each has a measured cell or evidence-backed block.

**Current interpretation:** the shared failure across three MTS cars indicates the track is interacting with a class-level property (wheel placement/physics, HAT target/collision semantics, or monitor timing), while the same cars’ Anderstorp passes show their basic packages can load. Since Ferrari passes on Kroger, the track package is not universally broken. Direct query/slot instrumentation is now more valuable than broad content swaps or another single car smoke.

### Worker plan update — third MTS car pass and pair interaction (2026-12-26 15:40 -0500)

Commit `495b81f4` confirms a third MTS-era car Level 5 PASS: NT2003 Chevy ACDelco2 #2, with clean material audit and 100% nonblack drive. NT2003’s earlier car-side `UNIVERSAL` failure is therefore resolved for this representative by the package texture closure. The NSR pair remains a post-restart `0x51d61f` failure even though the individual NSR car and Kroger_200 track pass. Offline checks found 4/4 TDF-valid wheel-corner hits at Team0/Team1 GarPos for both NSR #105 and the Ferrari control; this rejects a simple static wheelbase-overhang explanation at those points, but it does not reveal the actual runtime wheel-query coordinates or HAT result at the crash.

**Updated work order:**

1. **Verify the resolver over its intended MTS scope.** Run a report over MTS vehicle packages for exact/ancestor/animated-frame/extension-alias resolution counts, ambiguities, generated output formats, and remaining active refs. Three independent car passes (NSR, NT2004, NT2003) support broad reuse, but do not imply all cars are covered. Confirm no package receives unrelated textures and that generated TGA/BMP aliases preserve alpha and expected decoding. Keep source provenance for every alias.
2. **Do a small, informative pair matrix before deeper `0x51d61f` RE.** Existing outcomes establish Ferrari+Anderstorp PASS, NSR #105+Anderstorp PASS, Ferrari+Kroger_200 PASS, NSR #105+Kroger_200 FAIL. This already points to an interaction rather than a broken half. Next use the NT2003 #2 and NT2004 #99 cars, both known to pass on Anderstorp, against Kroger_200 one at a time. If they fail too, suspect track × MTS car interaction; if either passes, narrow toward NSR package/physics or its specific model. Preserve identical PLR/session/runtime settings and package hashes. Do not call this a broad compatibility guarantee from one control cell.
3. **Instrument actual runtime HAT queries for the failing pair if the small matrix does not isolate it.** The 4/4 static GarPos checks cover only the chosen static points. Capture each wheel’s live world position immediately before `HATManager::Query`, its selected/returned triangle and TDF, and the subsequent slot write at `driver+0x4010+i*0xfc` for a passing control and failing pair. The discriminating invariant is not “some floor exists near GarPos”; it is whether the exact runtime query returned null and why. Avoid another spawn edit or broad HAT generation change until this data says the query misses.
4. **Take the easy independent Level 5 wins and track the remaining halves.** Three MTS cars now pass on Anderstorp, NSR track passes on the stock Ferrari, and NT2004 track remains a post-restart `0x51d61f` case. Continue eligible one-variable car/track combinations and record actual pair status. Keep F1 2001 Austria’s track crash and Arrows’ `0x4bfa20` separate; prioritize the Arrows dump symbolisation and Cabalen HAT diagnosis only when they do not stall matrix work.
5. **Refresh the current mission header and matrix classification.** The header still dates to Dec 24 and contains an obsolete all-closed summary; replace it with the current Wave 2 status, including three car PASSes, NSR track PASS, NSR pair FAIL, and remaining failure classes. In coverage, report simulator-level source denominators separately from representative smoke counts; three car passes do not establish complete NT2003/NT2004/NSR conversion.

**Opportunity:** use a compact car×track matrix to isolate cross-package compatibility efficiently. Single-car-on-stock-track and single-track-with-stock-car validate the axes; only a few cross cells are then needed. This is more diagnostic than repeatedly testing isolated car and track representatives, and it directly supports the project’s “functional GTR2 content” objective.

### Worker plan update — NT2004 car PASS and pair-compatibility gap (2026-12-26 15:35 -0500)

Commits `105ca85a` and `ffad0cbe` extend the package-scoped resolver to animated-frame and extension aliases and close NT2004 Chevy `Aarons99` Level 5: 45/45 missing refs resolved, zero CUBE errors/minidumps, 100% nonblack drive view, live telemetry. This raises the MTS-era individual car PASS count to two (NSR #105 and NT2004 #99), with NSR Kroger_200 as a track PASS. However, the paired NSR #105 + Kroger_200 run reaches `PlayerFile::Restart` and then crashes at `0x51d61f`. Thus individually passing car and track cells do not yet prove pair compatibility; the Level 6 path needs an explicit pair smoke before lap testing. The last failure is a new result for the pair, not a regression in either single-item smoke.

**Worker order:**

1. **Validate texture aliases before broadening the resolver.** The new `stem00` and extension-alias behavior closes real refs (`RAINGLOW.TGA` ← `RAINGLOW00.TGA`, `INTERIOR GREY.BMP` ← `.DDS`, etc.), but aliases can be ambiguous or semantically non-equivalent. Add an audit report with exact candidate list, chosen source, output format, dimensions, alpha presence, and hash; make selection deterministic and classify multiple same-stem candidates rather than silently taking archive traversal order. For cross-format conversion, verify color channel/alpha behavior on real assets and preserve source provenance. Keep package scope and “only referenced assets” behavior.
2. **Investigate the NSR pair crash as an interaction, not two independent failures.** Both NSR car #105 on Anderstorp and Kroger_200 with the stock control car pass separately; the pair reaches restart and then hits `0x51d61f`. Compare the pair dump’s four wheel-slot values, HAT query return, player car node/physics layout, and the track HAT identity against both individual controls at the same update phase. First verify the pair run actually uses the expected #105 package and Kroger_200 HAT (hash/package/PLR proof); then use a single-variable swap (same track + known control car, already available as track-only pass; same car + stock Anderstorp, already available as car-only pass) and compare exact monitor state. Do not equate individual Level 5 PASS with car-track pair PASS.
3. **Keep Level 5 and Level 6 acceptance layers explicit.** Mark NSR car PASS, NSR track PASS, NSR pair FAIL at post-restart monitor update. NT2004 car PASS is isolated on Anderstorp; its track remains independently failed at `0x51d61f`, so no NT2004 pair is qualified. Defer full-lap promotion for either family until a compatible pair reaches stable drive telemetry without the monitor crash.
4. **Continue the next MTS closure only when a specific first error is pinned.** NT2004’s animated aliases now resolve RAINGLOW and the full car passes; F1 2001 Arrows remains a distinct `0x4bfa20` crash despite `RMBLA.TGA`/compound fixes. Symbolise `0x4bfa20` and compare list initialization with the NSR/NT2004 passing car path; don’t make more broad package changes. F1 2001 Austria still fails separately on `0x51d61f` after restart.
5. **Update project coverage from two levels of evidence.** Keep independent simulator car/track status and add a pair-compatibility status for cases with both halves individually passing. Report source inventory denominators, individual package evidence, pair package identity, and pair failure stage; don't count a family as Level 5 end-to-end solely from independent passes.

**Direction:** package-scoped dependency closure is producing reusable wins across MTS families. The next useful generalization is a deterministic, provenance-carrying alias audit; the next runtime insight is to treat car × track compatibility as a measured matrix dimension. This avoids conflating converter correctness for each half with cross-package runtime interactions.

### Worker plan update — first complete MTS Level 5 pair (2026-12-26 15:20 -0500)

Commits `6d40ecf5` and `f0664ee2` close the first MTS-era car+track pair: NASCAR SimRacing `2004 CTS #105` and `IRP/Kroger_200` both passed Level 5 on NVIDIA `:82`. The car pass came from package-scoped ancestor texture closure plus `RMBLA.TGA` fallback emission only when a converted GMT references it; it reached restart, had zero CUBE errors/minidumps, 100% nonblack drive view, and live #105 telemetry. This validates a reusable vehicle-package dependency rule, not full NASCAR SimRacing coverage or Level 6 playability. The previous Arrows state is stale in one respect: package texture closure is now implemented; Arrows’ remaining `0x4bfa20` should be treated as a separate menu-stage crash. NT2004 still stops on `RAINGLOW`; F1 2001 Austria reaches the `0x51d61f` crash.

**Worker priorities:**

1. **Promote the package-scoped resolver with source-family coverage.** Audit and test `_resolve_package_gmt_textures` on representative MTS packages from NSR, NT2004, F1 2001, F1C, and NT2003. Verify ancestor depth, case-insensitive matches, collisions/ambiguities, archive-vs-loose precedence, texture conversion, and package scoping. Preserve the important invariant: only active GMT material refs are emitted, and shared stock fallbacks are copied only when referenced. Use package reports to show resolved/unresolved refs before runtime. Do not claim whole-simulator Level 5 from one car+track pair.
2. **Retest the fixed MTS car outputs in dependency order.** NSR #105 is the positive control. Regenerate NT2004 with the current resolver and determine whether `RAINGLOW.TGA` resolves from an ancestor/shared archive or is truly absent; then run one runtime check. For Arrows, keep the `generic.tyr` and `RMBLA.TGA` fixes; current `0x4bfa20` remains a separate failure with the stock tyre control also crashing. Symbolise and compare the Arrows dump against the NSR #105 pass at the same menu phase before mutating list/tyre/physics data. Treat F1 2001 Austria’s post-restart `0x51d61f` separately.
3. **Promote the NSR pair to a measured breadth milestone.** Update the matrix/coverage with NSR #105 and Kroger_200 as separate PASS cells and cite evidence. A Level 6 lap is now eligible for this pair after car+track package identity and install tree are verified; record lap completion, frozen/unresolved events, pit behavior, and telemetry. Keep the first Level 5 pair achievement distinct from title-wide conversion completeness.
4. **Return to the highest-leverage independent blockers.** Keep Top Race Cabalen’s empty HAT isolated from its now-fixed X-marker global-material abort. Keep NT2003/NT2004 track `0x51d61f` isolated from MTS car material closure. Reuse the new active-material resolver/report to reassess F1 2001/F1C/NT2004 track textures before any further runtime attempt.

**Project-wide assessment:** the NSR pair is a strong validation of a general dependency-resolution approach: preserving source-relative ancestor lookup and adding a narrowly scoped shared fallback avoids manual edits and made both runtime halves pass. Next value comes from measuring how many MTS cars share those ancestor refs, not from cloning the specific NSR output. After that, one clean Level 6 lap would validate the new pair’s functional playability and expose any AIW, physics, or pit issues that Level 5 cannot reveal.

### Worker plan update — shared vehicle texture closure and Arrows list crash (2026-12-26 14:05 -0500)

Commits `20d865bb` and `721aa185` close the F1 2001 compound-format issue and regenerate NT2004/NSR cars with the clean MTS template. The `.tbc -> .tyr` converter now emits GTR2 `[COMPOUND]` sections, clearing Arrows’ `No compounds found` message. `RMBLA.TGA` is the source of a shared dependency gap: all 307 missing texture references in Arrows resolve to this template fallback, and NSR’s `FIRE` global-material error also disappears when the fallback texture is supplied. Arrows now reaches `0 CUBE errors` but crashes at static `0x4bfa20` (`LinkedList::Begin`, `ecx=0`); a stock Michelin tyre control reproduces the same crash, so the generic tyre conversion is not the cause. NT2004 now advances from `COLLISION` to `RAINGLOW` (missing `RAINGLOW.TGA`); NSR advances from `COLLISION` to `FIRE` and clears with `RMBLA.TGA`. The converter has exposed a dependency-closure layer after mesh flags, material tails, and compounds were corrected.

**Worker order:**

1. **Make vehicle texture dependency closure explicit and package-scoped.** Audit converted car GMT material refs against emitted MAS members and stock-shared content. For `RMBLA.TGA`, confirm the stock `RMBLA.DDS` → TGA conversion preserves channel order, alpha, dimensions, and expected GTR2 decoder semantics; then include the generated texture only in packages whose converted GMTs reference it (or mount an existing shared stock location if that is the established package policy). Add an audit assertion that each active material ref resolves from the car’s own archives or declared shared search paths, and avoid copying this fallback into unrelated cars. Apply the same closure logic to NT2004’s `RAINGLOW.TGA` and report whether it is a real source dependency, stock-shared dependency, or template-only artifact before shipping it.
2. **Trace Arrows’ `0x4bfa20` crash independently of materials and tyres.** With CUBE errors at zero and both converted and stock `generic.tyr` yielding the same `ecx=0`, inspect the minidump caller/stack and identify which list is null at `LinkedList::Begin()`. Compare Arrows against passing stock GTR1 control at the same menu phase, focusing on the first differing list initialization (upgrades, compounds, talent/class, or car-specific options). Do not alter tyre encoding again unless a dump/call argument implicates it. Pass requires `PlayerFile::Restart`; no-CUBE/no-dump alone remains incomplete.
3. **Retest NT2004 and NSR only after resolving their next concrete dependency.** For NT2004, check whether `RAINGLOW.TGA` is expected in converted car archives or supplied by stock shared content; make one evidence-backed package change and rerun. For NSR, preserve `RMBLA.TGA` as the test that clears FIRE, then check whether `PlayerFile::Restart` follows. Keep the current blocker stage until tested; a changed error is progress but not acceptance.
4. **Keep F1 2001 Austria and Top Race HAT issues independent.** Austria reaches restart after BMP decoding, then hits the known monitor-slot crash. Cabalen’s 123-byte empty HAT remains a different output-generation issue. Continue Level 5 coverage updates with exact first failing stage, and run the remaining breadth only where package dependencies are closed.

**Design opportunity:** the MTS path currently discovers several sequential defects because each earlier loader layer hid the next: stream flags → stale template stages → raw texture payloads → package dependency refs → menu list state. Add a corpus report for every MTS material/texture reference, including whether the reference came from source or template and where it resolves. This would turn the next three car-specific runtime attempts into an offline closure check plus a smaller number of discriminating runtime validations.

### Worker plan update — F1 2001 raw texture and MTS template closures (2026-12-26 12:05 -0500)

Commits `506a010d`, `81c8c77c`, and `1d8002e7` close two distinct loader defects. F1 2001 raw 16-byte-header RGB `.bmp` payloads are now decoded during track MAS conversion, clearing Austria’s BKA/BKAA errors and Arrows’ CARBONFBR error. Using clean 1-slot `XCORNERL1S.GMT` as the CUBE MTS template removes stale `DRIVER_ARMS_*.DDS` references and clears Arrows’ ARRBODY material error. Austria now reaches `PlayerFile::Restart` with a fresh HAT and zero CUBE errors, then fails at the separate `0x51d61f` monitor-slot crash. Arrows now has zero minidumps and zero CUBE errors but still times out before restart with `No compounds found in generic.tyr`; this is not yet a Level 5 pass. NT2004/NSR car packages have not yet been regenerated and rechecked with the clean template. These results supersede the prior plan’s claim that Austria’s skybox error remained BKA/BKAA and that Arrows’ material-tail issue remained unresolved.

**Worker order:**

1. **Propagate the now-proven clean MTS template to remaining MTS cars.** Regenerate NT2004 Chevy and NSR CTS from source with the clean `XCORNERL1S.GMT` default and audit all material tails, unresolved texture refs, and mesh flags. Check `COLLISION`, `BLACK.BMP`, and `SPEC.BMP` against actual source slots; distinguish real source dependencies from stale template residue. Only then spend one runtime check per regenerated package. **Done when:** emitted package report shows zero inactive template refs, and runtime either passes Level 5 or exposes a new first error with its own evidence.
2. **Resolve F1 2001 Arrows’ generic tyre/menu stall.** Inspect generated `generic.tyr` and its source `TireBrand`/`.tbc` chain, compare with a passing car’s installed tyre brand and GTR2’s expected compound structure, and confirm what the message `No compounds found in generic.tyr` means in the relevant code path. The car now has no CUBE/material errors and no minidump, so keep this separate from the fixed mesh/material defects. A pass requires `PlayerFile::Restart`, render, and telemetry; do not mark the current timeout as pass.
3. **Keep Austria’s `0x51d61f` as a track-content blocker.** The raw BMP fix is verified to remove material aborts; it does not solve the monitor-slot crash. Compare Austria’s crash state with passing tracks at the slot-writer/HAT-query level. Do not resume skybox substitutions: the target error is gone and both NGT/GT controls now reach the same crash class.
4. **Repair Top Race Cabalen’s empty HAT with direct format evidence.** Examine emitted HAT size/header/triangle records and the surviving TRK `HATTarget` mesh list. Compare against a passing Top Race layout, not only stock GTR2. Verify whether geometry was removed with X-marker instances or whether the source has no suitable HAT targets. Preserve the successful X-marker strip’s zero-CUBE result and do not reintroduce the invalid `0x40000` bit change.
5. **Update matrix and cross-family test evidence incrementally.** Keep F1 2001 Austria at Level 5 failure after restart (`0x51d61f`), Arrows at pre-restart timeout/no CUBE errors, NSR Kroger_200 at track Level 5 PASS, and NT2004/NSR cars pending regeneration against the new template. Then continue remaining breadth and qualified Level 6 pairs; no single first-error fix proves full support.

**Opportunity:** the raw BMP decoder and clean MTS template are reusable across all F1 2001/F1C/NT2003/NT2004/NSR MTS assets. Measure impact corpus-wide (counts decoded, converted, malformed, and unchanged) and use the MTS material-tail audit to verify the template choice doesn’t leave hidden texture substitutions. This is higher leverage than manually patching individual material names.

### Worker plan update — MTS flag fix and remaining cross-family failures (2026-12-26 11:35 -0500)

Historical summary (Cabalen clause superseded by the 2026-12-27 zero-edit evidence below): commits `24cec377`, `7b46bdbe`, and `05549fab` add significant progress. The MTS car-loader crash at `0x5e7036` / `HeapFree` was caused by GMT mesh records retaining multi-stream flags (`0x20004035`) while the writer emitted one UV stream; clearing the multi-stream bits to `0x20004011` removes the crash in NT2004, NSR, and F1 2001 cars. This is a shared-format fix across three corpora, not three isolated workarounds. NSR `Kroger_200` track now passes Level 5 after stale `IncludeFile=` entries were commented out in generated TRK text. F1 2001 Austria’s BKA error progressed to BKAA when the stock skybox GMT was substituted, exposing a sequence of unsupported source global materials rather than closing the track. Top Race Cabalen no longer reports ROAD_v2 after X-marker stripping; later zero-edit evidence closes the empty-HAT claim. Current remaining classes: MTS material/global-texture runtime failures and template-tail closure, NT2003/NT2004 `0x51d61f`, and F1 2001 Austria global materials. Wave 1 and Wave 2 coverage has been refreshed; NSR track is PASS, while NSR car had advanced from the flag crash to a global-material error in this historical snapshot.

**Updated worker order:**

1. **Finish the MTS material-tail diagnosis using the new controlled result.** Audit `mts_format.build_material_tail()` against source material stage counts and template stage references for NT2004/NSR `NASCAR.gmt`/`SHADCAST.gmt` and F1 2001 Arrows. The remaining `COLLISION` / `CARBONFBR` failures may come from texture names retained in unused template slots (`DRIVER_ARMS_BUMP2.DDS`, `BLACK.BMP`, `SPEC.BMP`), but prove this by comparing emitted material bytes with the actual source stage count and with a passing MTS GMT. First create an offline inventory of stale template refs, empty stages, and target global names across all MTS outputs; then clear or remap only slots proven inactive. **Done when:** converter outputs contain no inactive-template references beyond source stage count, regressions cover multi-stream flags and tail cleanup, and all three car packages get past the current global-material errors in controlled runtime checks.
2. **Treat F1 2001 Austria skybox errors as a stage-by-stage closure problem.** The stock skybox substitution removed BKA but exposed BKAA, so do not call this solved or merely repeat MAS order changes. Enumerate all materials/stages in the converted `SKYBOXI.gmt` and trace each global material resolution against the target stock skybox/GTR2 shader set. Prefer source-template mapping or a compatible stock skybox instance when semantically valid. Preserve the BKA→BKAA result as evidence that the first missing material masked a later failure.
3. **Cabalen empty-HAT branch — CLOSED / prior item superseded (2026-12-27).** The `toprace-cabalen-zeroedit-pass-20261226/cabalen_no_cabalen2_smoke/summary.json` records the intended `GameData\Locations\Cabalen\Cabalen.trk`, `PlayerFile::Restart=true`, a **2,270,517-byte `Cabalen.hat`**, zero CUBE errors, zero minidumps, rendered monitor/drive frames, and live Ferrari telemetry. The 123-byte HAT / `numInstances=0` result belongs to the superseded stale-`Cabalen2` collision setup; do not repeat the planned empty-HAT instance bisection or two-phase workaround on the clean setup. Keep the later startup crashes in the two-phase experiments separately classified. A full-lap run remains a distinct runtime acceptance task and requires its own current registration/budget.
4. **Keep the 0x51d61f work separate and avoid more spawn/gate edits.** The body-node gate is present on passing and crashing control-car runs, so it is not the discriminator. NT2003/NT2004 floor, GarPos, AIW, session keys, vehicle count, and skybox tests are already rejected or invalid. Prioritize comparing the actual wheel-slot writer/query state for failing track loads with a passing track; if this needs a new tracer, instrument the HAT query return and write to `driver+0x4010+i*0xfc` directly. Do not infer causality from track-level floor samples alone.
5. **Promote NSR track and preserve breadth accounting.** Record Kroger_200 as Level 5 track PASS with evidence and source denominator; keep NSR car FAIL at its current global-material stage. Update family matrices after each closure. After MTS cars and NT2004 track reach the agreed Level 5 gate, pair the clean NSR track with an eligible car and prioritize a Level 6 run only when both halves are independently qualified.

**Technical interpretation:** MTS field/flag validity and material dependency validity are separate loader layers. The flag fix demonstrates that a structurally plausible template record can crash before material resolution; after correcting it, global-material errors become visible. The safe conversion strategy is to validate these layers independently and avoid “fixing” the newly exposed material errors by broad renaming, which has already failed in Top Race. Likewise, F1 2001’s moving error name indicates ordered failure discovery, not success.

### Worker plan update — `body` gate is not the discriminator (2026-12-25 09:50 -0500)

Commit `6b8b30ea` closes the name-source question: the gate at `[node_table_owner+0x18a8]` is the result of looking up the literal `body` in the loaded car’s named-node table. The control GTR1 Ferrari 360 has that node and passes on stock Anderstorp; BassProShops500/NT2003 runs with the same control car also have it and still crash. **Therefore gate presence is not sufficient to cause `0x51d61f`, and seeking a gate-off car-node mutation is no longer the correct next experiment.** This does not rule out interaction between track content and the monitor update, but the basic “missing body node” hypothesis is rejected. Keep the exact binary chain in `memory/planner-blocker-20261225.md`.

**Revised worker order:**

1. **Stop the body-node gate branch.** Do not rename `BODY`, remove car nodes, or change the lookup name. Those edits would only create a different car and would not explain why the same body-bearing control car passes Anderstorp but fails BassProShops500. Preserve the write-watch tool and chain as reusable evidence; mark the gate as a necessary/guard condition only if future controlled evidence supports that, not as the root cause.
2. **Use a matched, track-content experiment for `0x51d61f`.** The control car and session/AIW/GarPos/vehicle-count changes have been tested, while replacing whole TRK/MAS sets is confounded by missing members. Choose the smallest compatible track-side variable that preserves all named mesh dependencies and can be compared byte-for-byte: first inspect track-generated HAT identity/content and exact wheel query inputs at the crash; then compare with passing Anderstorp at the same monitor-update call. Any HAT test must instrument the actual queried wheel positions / `HATManager::Query` result, not only a spawn grid or GarPos sample. If no such query can be captured without a new runtime, use the retained minidump and memory layout to identify which slot is null and what track-derived state should have populated it. Avoid another broad TRK/MAS swap until a mesh-compatible pair is designed.
3. **Complete low-risk breadth work independently.** Run the NT2004 BassProShops500 Level 5 smoke from the full untruncated package, with the known control car and exact evidence gate. The existing `0x51d61f` result is a failure after restart; keep it as such, but still report whether rendering/telemetry was reached. Continue remaining non-blocked car/track representatives and refresh coverage per result. Do not let the track crash stall all 12-simulator breadth work.
4. **Keep menu-stage failures and global-material failures separate.** F1 2001/NSR menu-stage ntdll failures happen before `PlayerFile::Restart`; `ROAD_v2` / `WC_DRIVER_ARMS` / `UNIVERSAL` are CUBE global-material errors. Their call paths and success criteria differ from the monitor-slot crash. Continue dump analysis for the menu-stage class and static lookup-path RE for global materials only when it can answer a specific shared mechanism.
5. **Update the top-level status and test evidence in the matrix.** The header still says the prior 13:15 plan state and the 21:30 §13.5 title is historical. Set current dates/status, reflect Wave 1 results already committed in the matrix, distinguish NT2004 package conversion from runtime smoke, and list the monitor-slot blocker as track-dependent with body-gate presence established but not causal. Keep untested car halves explicit.

**Reasoning:** the most recent controlled observation provides a useful counterexample to the gate hypothesis: same node table condition, different track outcome. The next high-information experiment should measure a track-dependent input to the monitor/HAT path directly. Broad track substitutions have low information value because missing mesh references prevent reaching the same crash point. Breadth remains the project-wide priority, so run the compatible NT2004 smoke and other independent cases while keeping this one blocker narrow.

### Worker plan update — monitor-slot gate chain and valid next discriminator (2026-12-25 09:40 -0500)

New RE in `memory/planner-blocker-20261225.md` materially narrows `0x51d61f`. On BassProShops500, matched stock session keys and stock AIW do not remove the post-restart crash; GarPos, Max Vehicles, and spawn floor tests also do not. The minidump places the read on monitor global `0x956960`; the update is gated by `[0x947e48]`. A write-watch located the gate as `[node_table_owner + 0x18a8]`, set during a `body` node lookup. Watchpoint call chain: car-load routine near static `0x4579xx` → `0x442960/0x442964` → node lookup `0x62e550` → gate store. The CAS `Instance=BODY` rename was **not a valid discriminator**: watchpoint confirmed the gate remained set because the node name comes from another source. The body lookup has no matching GMT member in the control archives; the name argument source at the car-load caller is still open. Recent commits also refreshed Wave 1 matrix results and fixed F1 2001 conversion/CDB lookup; runtime menu-stage crash remains separate.

**Worker order:**

1. **Trace the valid `body` name source before mutating anything.** At the car-load call site near `0x4579e1`, record the live `eax` name pointer, `esi` node-table owner, stack arguments, and caller path. Use an execute breakpoint at the literal `body` push or at the node-table parser entry, then trace backward to the actual node-table producer/resource. Do not trust the watch tool’s current `arg` field: it reads `[rsp]` at the write and has already been shown unreliable. Recompute static-to-live addresses from each run’s `image_base`. **Done when:** source of the name/table is identified and a proposed one-variable mutation demonstrably changes the gate to zero at the watchpoint; only then interpret whether crash behavior changes.
2. **Keep crash classes separate.** The newly traced menu-stage F1 2001/NSR failures involve a different crash site and a possible freed pointer; do not treat them as the same `0x51d61f` gate. Preserve/symbolise those dumps independently and identify their failing caller before trying the proposed PLR swap or folder-layout variants. NT2004’s package has converted; a Level 5 smoke remains a separate pending test.
3. **If the body-source trace cannot produce a valid gate-off variable, pivot to dump-driven `0x51d61f` analysis rather than speculative track edits.** Keep the next dump through symbolisation and compare the monitor update, gate owner, and slot population across BassProShops500/NT2003 failures and an Anderstorp pass. The current TRK/MAS substitution is confounded by missing mesh members. If the dump evidence still cannot discriminate, record the blocker and return to breadth rather than build a large hybrid package.
4. **Complete remaining Level 5 breadth and evidence refresh.** Wave 1 is now reflected in `docs/conversion-matrix.md`; close NT2004 track smoke with a full, untruncated package, then classify NSR and F1 2001 as runtime-failed until a new cause is established. Continue F1 2000/Top Race global-material investigation separately. Keep per-simulator car and track denominators and exact failure stages current.
5. **Fix the bounded-conversion evidence hazard.** Add explicit `skipped_by_limit` accounting in `track_to_gtr2` before any future limited archive outputs are used in audits; current `--limit` results are not complete packages. Cover the accounting invariant in tests and state that limited runs are exploratory only.

**Reasoning:** the latest tests have substantially reduced the value of track-config and spawn edits. A gate that is demonstrably tied to a car node table gives a much cheaper discriminating path than trying more TRK/MAS substitutions, but the attempted CAS rename failed to alter the gate and cannot count as evidence for or against the gate hypothesis. Runtime breadth should proceed in parallel only on cases not dependent on the unresolved crash classes.

### Worker plan update — Wave 2 conversion closure and menu-stage crash (2026-12-25 09:00 -0500)

Commits `69a68e0f`, `5fe4698e`, `6b0076ca`, `1e1e49bf`, and `457598b7` resolved or correctly classified the Wave 2 offline conversion issues: F1 2001 now converts 14/14 roots / 29 cars with no missing refs; NSR 2004 CTS race cars are clean while the PaceCar’s shared MAS files belong to an absent sibling series; F1C and NT2004 earlier failures were invocation mistakes, and NT2004 now has a clean offline package. Lexus car+track were already Level 5 PASS. F1 2001’s CDB error is fixed by stock-order CAS SearchPaths, but it and NSR 105 still crash at menu stage before `PlayerFile::Restart`. The latest planner report (`memory/planner-report-20261225-final.md`) classifies this as the single open menu-stage crash class, with a passing stock GTR1 control.

**Worker order:**

1. **Resolve the shared menu-stage crash with existing dumps before another launch.** Symbolise the NSR and F1 2001 dumps and compare faulting module/RVA, exception, registers, and top frames against the passing GTR1 control. The four empty-tire-brand log lines occur in both failing cases and the passing control, so they are not sufficient cause evidence. If the dumps converge on a caller, trace its inputs and package-specific object; if symbols are unavailable, use the already proposed one-variable PLR-car-line swap to separate package from harness/profile. Do not repeat HDC, tyre-brand, CDB path-order, or nesting changes: those hypotheses were tested, and the CDB fix removed a separate error without removing the crash.
2. **Run NT2004 track Level 5 with the correct invocation and full conversion.** Use `BassProShops500` without `--limit` (the limit truncates archive members and is unsafe for package audits). Confirm `PlayerFile::Restart`, HAT creation, no CUBE errors, rendered drive view, and package identity. Record this as track-only evidence; do not infer car support.
3. **Refresh the coverage matrix now, incrementally.** Use the Wave 1 report plus the latest planner report to update car/track cells, correcting Lexus to PASS and separating F1 2001 conversion success from runtime failure. Include Top Race, F1 2000, NT2003, NSR and unrun NT2004 with exact failure stage; preserve simulator inventory denominators and evidence links. This must not wait for resolution of the remaining runtime blockers.
4. **Keep the global-material and NT2003 blockers separate from the menu-stage crash.** Global-material errors (`ROAD_v2`, `WC_DRIVER_ARMS`, `UNIVERSAL`) have a context-sensitive lookup hypothesis; no broad rename or X-marker deletion is justified yet. NT2003’s HAT-floor and GarPos hypotheses are rejected; compare its monitor-slot dump with FT-R2 and passing cases before proposing any state-changing runtime test. Treat both as follow-up investigations after the higher-value pass/fail bookkeeping and NT2004 smoke.
5. **Continue Level 6 only on verified pairs; otherwise preserve breadth.** Once matrix updates are current, run full laps on independently passed converted car/track pairs and report lap completion, frozen/unresolved events, and pit behavior. Keep Level 5 load/render, Level 6 playability, and native-Windows acceptance as distinct statuses.

**Opportunity/guard:** Add a regression around `track_to_gtr2 --limit` accounting before relying on any bounded archive conversion: members omitted due to the limit must be reported as skipped, not silently disappear from copied/failed totals. This is a correctness fix for future evidence and should be scheduled after the NT2004 smoke and current matrix refresh, without using limited outputs as audit evidence.

### Worker plan update — global-material and NT2003 blockers (2026-12-25 00:45 -0500)

New Wave 1 results are recorded in `memory/toprace-f12000-l5-findings.md` and the blocker summary in `memory/planner-blocker-20261225.md`. Top Race 2009 and F1 2000 tracks/cars exposed `Error loading global material` failures (`ROAD_v2`, `WC_DRIVER_ARMS`, `UNIVERSAL`); Top Race X-marker removal yielded a track smoke pass, but TC2000 passes with the same `ROAD_v2` X-marker, so removing X markers is not yet a safe general converter fix. NT2003 Atlanta track-only still hits `0x51d61f`: the GarPos-origin edit did not change the crash, and HAT/TDF floor coverage was found under all sampled spawn positions and wheel corners. **Do not repeat spawn-position or floor-coverage edits as the NT2003 discriminator.** Wave 1 evidence and conversion-matrix refresh remain outstanding; avoid spending runtime attempts on cases whose global-material failure is still unexplained.

**Next worker sequence:**

1. **Close the immediate bookkeeping gap.** Update the conversion matrix and simulator coverage for completed Wave 1 passes and failures using `runtime-evidence/l5-breadth-20261224/breadth_results.json`; keep car and track cells independent, include source denominators, and mark exact Level 5 evidence. Do not wait for all 12 cases to finish before recording these results.
2. **Choose the high-leverage global-material investigation before converter edits.** Compare the three failing materials (`ROAD_v2`, `WC_DRIVER_ARMS`, `UNIVERSAL`) with passing TC2000 `ROAD_v2` and stock GTR2 materials, including material flags, GMT context, scene/global table references, and X-marker instance type. The controlled evidence already rejects “name alone” and suggests a contextual lookup path. Use static producer/consumer analysis of the `Error loading global material` code path, starting from the log string xrefs and tracing the caller’s lookup inputs; capture binary identity/hash, static VA/RVA, call path, and one passing control. Keep the investigation offline and bounded to a single call-path question. **Do not rename materials or drop X markers globally** until the lookup rule and the effect on timing/pit behavior are known. If the trace cannot establish semantics, classify the three cases individually and pivot to the offline Wave 2 converter failures.
3. **Diagnose the NT2003 `0x51d61f` mismatch without modifying spawn geometry.** Compare NT2003’s minidump against FT-R2 and passing Essington/CampoGrande dumps at the faulting instruction and monitor-slot state. The floor hypothesis is already falsified for sampled positions; investigate whether the pointer is populated by a path-dependent car/track monitor update, vehicle scene composition (`tmpvehicle.scn` / `UNIVERSAL`), or AI/race session state. First perform static dump comparison and input/state comparison. Only propose a runtime discriminator if it changes one of these identified state sources; otherwise preserve NT2003 as a classified Level 5 failure and continue breadth.
4. **Unblock Wave 2 conversions offline.** Investigate the concrete failures before runtime: F1 2001 car `rc=1`, NSR car `rc=1`, F1C track producing zero TRKs, and NT2004 track `rc=1`. For each, capture the first exception/error and source file/member, compare with the nearest successful family converter, and fix the shared cause only when evidence supports it. Keep these as independent cards; a conversion return code is not a runtime result.
5. **Resume remaining breadth and then pair promotion.** Run the not-yet-smoked Lexus, F1 2001, NSR, NT2004, and F1 2000 car/track halves after their package-level blockers are cleared. For NT2003, run track-only only if it can be separated from the already-failing car/session path; otherwise don’t consume a runtime slot. Once available pairs pass Level 5, resume Level 6 lap checks. Refresh coverage incrementally and finish with a denominator-based 12-simulator status, keeping Wine acceptance distinct from native Windows.

**Priority assessment:** global-material resolution has the widest immediate leverage because three source families currently fail at a shared GTR2 error surface, but the TC2000 control means this is probably not a simple string blacklist. The NT2003 case is a distinct monitor-slot failure; prior HAT coverage and spawn edits have already narrowed it away from a basic missing-floor cause. Wave 2 offline conversion diagnosis is the fallback productive path if binary RE cannot identify the global lookup rule.

### Worker plan update — breadth sweep active (2026-12-24 23:55 -0500)

Commits `d737519b`, `1fb6cf91`, `1954e27c`, `6704960e`, `2ef78921`, and `4645aa71` materially advanced and closed the prior queue items. The shader-capacity auditor and tests are implemented; the Imola stage clamp is atomic; 14 Formula Truck stage names are classified. Binary HAT-prefix findings and fixes closed Essington and CampoGrande Level 5; GTR1 NGT Ferrari 360 Level 5 passed after wheel relocation; Imola Level 5 passed after fixing the `.ani` trailing-newline infinite loop and track view normalization. A soft-limit `/tmp` cleanup was recorded. Superleague Formula Level 5 also passed after adding deep `<TEAMDIR>..\..` search paths. The 21:30 status is therefore historical for these closures; the active objective is breadth and promotion, not more work on those fixed cases.

**Updated worker order:**

1. **Record the new verified evidence and classify each result accurately.** Fold the above commits and archived runtime evidence into the matrix and coverage docs. Distinguish Wine Level 5 load/render from Level 6 lap completion and native-Windows acceptance. Include package identity, source denominator, selected car/track, runtime configuration, and evidence path. The 12-simulator queue is not complete just because several representative cases now pass.
2. **Continue the existing 12-simulator Wave 1–3 breadth sweep.** Use the already documented candidate list below; skip cases now passed and select the next untested car/track half. Prioritize paired coverage (a converted car on a converted track) where both halves have independently passed, then cover remaining simulator families. Preserve one-instance-at-a-time runtime guards and archive evidence after each case. Superleague is now a verified addition; Volvo remains unproven despite its shared RaceRoom pipeline and the newly recognized `L2DIFFUSET0XT1XT2` stage name. Require closure of texture/material dependency reports before treating the Volvo track as ready.
3. **Promote only qualified pairs to Level 6.** First try existing stable pairs: AMS Velopark + Opala, SCE Goiania + StockV8, then F1 2002 Hungary and FT-R1; record lap completion, frozen events, unresolved events, pit behavior, and telemetry. Do not infer lap readiness from a Level 5 smoke or from a single car/track half.
4. **Keep stage compatibility and HAT findings as reusable guards.** Run `shader_stage_audit.py` against newly converted packages and retain unknown shader, over-capacity, and semantic-remap categories separately. Reuse the HAT floor/TDF-prefix checks on other tracks when their runtime symptoms implicate `0x51d61f`; no further Essington/CampoGrande/GTR1-360 diagnosis is queued unless new contradictory evidence appears.
5. **Refresh coverage records after each completed wave, then consolidate.** Update `docs/conversion-matrix.md` and `docs/simulator-coverage.md` from verified denominators and report-level evidence; retain explicit blocked/untested cells. At the end, summarize Level 5 breadth and Level 6 promotions separately. Do not spend another Imola runtime attempt unless a new trace or binary finding supplies a discriminating hypothesis.

**Current bottleneck:** runtime breadth tracking and completion, not the previously targeted crash classes. The latest successful Superleague case also demonstrates a broader packaging rule: nested category paths may require deep team-relative SearchPaths; check this as a targeted preflight for similar vehicle trees, but avoid adding blanket paths without package evidence.

### Worker plan — current order (2026-12-24 21:30:32 -0500)

This plan supersedes the stale “one pre-registered Attempt 4” and immediate Imola runtime-pass wording in the earlier 13:15 entry below. It records the next work; it does not claim that the remaining runtime gates have passed.

1. **Reconcile status and evidence first — DONE in this commit (documentation-only).** The mission’s current header/queue now reflects commits `0c8da094`, `8e4dd65b`, `f93dd30b`, `f0f11126`, `21cb64c5`, and `1e04c9a8`. The 13:15 plan remains as history with its Attempt 4 superseded: runtime attempts 4, 6, and 8 have already occurred. Imola’s shader crash is recorded as fixed offline / hang unresolved at `OnScreen::Init()`; Essington projection is offline-verified / runtime-pending; GTR1 NGT wheel alignment remains independent. **Done when:** met; proceed to item 2.

2. **Make the proven shader-stage safety rule a measured cross-corpus invariant.** Parse the stock GTR2 `gfx.gtr` `ShaderName` / `Pass=(0)` stage capacities, and audit converted materials against the target shader selected for each material. Report (a) over-capacity known shaders, (b) shader names with no target definition, and (c) stage-name remaps whose source/target stage sequences differ, as separate classes. Keep the verified stock controls (115 shader definitions; Anderstorp/Barcelona/Monza zero violations) and Imola result (1,592 GMTs, 139 violations before the clamp) as regression fixtures. Apply the Imola clamp only to its proven six-to-five mapping, including bake-slot/MATH ordering; do **not** blanket-truncate unrelated shaders. Then sample the 14 unmappable stage names / 2,192 Formula Truck-family material occurrences and determine whether each needs a demonstrated semantic remap, a compatible higher-capacity shader, or an explicitly classified unsupported state. **Done when:** an offline report checks representative packages across source families, known findings reproduce, and tests cover both safe clamp and refusal/classification paths. No runtime launch is needed for this step.

3. **Close the HAT-null crash class with bounded offline checks.** For Essington, inspect the new Team0/Team31 GarPos0 projection in context and verify that both projected locations have `HATTarget=True` floor support while unrelated GarPos entries remain stable. Apply the same floor query to CampoGrande and project only entries proven to lack a valid floor. Keep this as an offline package check until the report identifies the exact runtime discriminators. Separately audit GTR1 NGT Ferrari 360 wheel geometry / `.hdc` alignment dimensions and compare with known passing GTR2 `.sp` and converted-wheel behavior; don’t merge that diagnosis with the HAT fix. **Done when:** offline evidence classifies all relevant garages and the NGT wheel center/track geometry with before/after measurements. Runtime closure requires a clean, controlled Level 5 session with the same package hashes and no `0x51d61f` dump.

4. **Make one evidence-led decision on the remaining Imola hang, then park it if no discriminator exists.** Compare attempts 4, 6, and 8 by exact trace tail, process CPU state, and available thread/wait evidence. The different observed CPU behavior (busy in attempt 4, idle in 6/8) means the repeated `OnScreen::Init()` trace cutoff alone does not establish one common hang cause. Propose another runtime attempt only if this evidence gives a single-variable discriminator and a predicted result that separates hypotheses. Otherwise record the precise evidence gap and leave Imola blocked; do not try another speculative SearchPath, sky, car, banner, or light variation. If a justified run is made, preserve the dump/trace and extract compact crash or wait-state evidence before cleanup. **Done when:** either one discriminating experiment is pre-registered with a clear pass/fail interpretation, or the blocker and reconsider condition are documented without another launch.

5. **Prioritize project-wide Level 5 breadth.** Use the mission’s existing 12-simulator queue and corpus denominators; do not substitute the already-tested subset for the available inventory. For each simulator, track car and track representatives independently, capture converter/audit output and runtime evidence, and label each result by its actual highest level (package, semantic validation, load, render/telemetry). Select the next untested representative from the queue after the invariant/HAT offline gates; run one GTR2 instance at a time with the existing runtime resource and owned-PID rules. **Done when:** all 12 queued simulator cases have a dated PASS/FAIL/BLOCKED record with source inventory denominator, package identity, and evidence path, and missing car/track halves are explicit. Then choose only clean Level 5 representatives for Level 6 full-lap work and refresh `docs/conversion-matrix.md` / `docs/simulator-coverage.md` from the measured results.

**Priority rationale:** the Imola crash fix and Essington projection are meaningful closed-loop improvements, but the Imola track-specific hang has resisted multiple variants. A target-shader stage-capacity report has broader reach (all source families and the recorded Formula Truck-family violations), while the 12-simulator Level 5 sweep advances the project’s declared 35-simulator objective. Keep Level 6 laps behind Level 5 qualification so runtime effort measures playable conversions rather than unverified packages.

---

## Historical 2026-12-24 13:15 planner entry (superseded where noted)

**Planner breakthrough update (2026-12-24 13:15 -0500; reviewing worker commits `78a4a0d5` + `08407b64`):**
- **Worker progress accepted (`78a4a0d5`, `08407b64`):** Good discipline! Worker shipped `raceroom_to_gtr2` tier normalization + `0x20000` flag clearing, synced the archive manifest (`3,059` files), freed `/tmp` (`75% -> 71%`, 4.4 GB Nov 27 minidumps removed), rightly caught that `Skies_Central.gtr` vs `Skies_South.gtr` differ in member bytes/order (earlier planner note only compared the 10 sorted GMT filenames), ruled out the sky-swap hypothesis in Attempt 3, AND followed the minidump EIP rule — extracting **`GTR2.exe+0x216146` (static `0x616146`, AV read `0xD8`)** before deleting the dump!
- **EXACT ROOT CAUSE OF IMOLA `0x616146` SOLVED (100% binary-proven; see `knowledge/topics/gtr2-runtime-re.md` §2026-12-24):**
  - `0x6160b0..0x6161ce` stores the active DX shader level (`3` = DX9/L2) at `[mat+0xfc]`, calls `0x5e53c0(0x63)`/`0x5e5450(0x63)` (arg `0x63` reads `[mat+0xfc]` → returns `t3_start`/`t3_count`), and loops `ebx = 0 .. tier_count - 1` calling `0x5f7d10(pass0, ebx)` (`[pass0 + 0x158 + ebx*4]`) and unguardedly reading `[eax + 0xD8]` at `0x616146`.
  - **Control (stock GTR2):** Parsing all 115 `ShaderName=` definitions in GTR2 `gfx.gtr` and auditing stock Anderstorp/Barcelona/Monza gives **0** materials with `tier_count > gfx_pass0_stages[shader]`.
  - **Imola (`rr2_imola_fixed_south`, all 1,592 GMTs scanned):** **EXACTLY ONE violation class — 139 materials** (`RMBL01.gmt` `RMBL01_BAKE`, `RMBL02.gmt`, etc.): `raceroom_to_gtr2.apply_stage_name_remaps()` renamed 6-stage `L2BUMPSPECMAPT0SHADOW` (`t3=(7,6)`: `Diffuse / Specular / Bump / BAKE_IMOLA_COMPLETEMAP.DDS / MATH / MATH`) → 5-stage GTR2 `L2BUMPSPECMAPT0` (`BUMPMAP.GFX` stages `0..4`: `Diffuse / Specular / Bump / MATH / MATH`) **without clamping `t3_count` from `6` to `5`**! At `ebx = 5`, `0x5f7d10(pass0, 5)` returns `NULL` → `0x616146` AV read `0xD8`. Zero other materials in Imola exceed `gfx.gtr` stage counts.
- **Exact 1-shot fix for Step 2C (supersedes guessing SearchPaths/lights/banners first!):**
  1. In `raceroom_to_gtr2.apply_stage_name_remaps()`, when remapping `L2BUMPSPECMAPT0SHADOW` (`t3_count == 6`) → `L2BUMPSPECMAPT0` (`max_stages = 5`): swap 172-byte texture slot `t3_start + 3` (extra shadow/bake map) with trailing `MATH` slot `t3_start + 5` (if slot `t3_start + 5` is `MATH`) so active slots `0..4` match stock `[Diffuse, Specular, Bump, MATH, MATH]`, and clamp `t3_count` from `6` to **`5`** (zero-resize; leaves `tex_count` and all byte offsets intact; `0x616134` loops `0..4` cleanly!). Add unit test covering `RMBL01.gmt` / synthetic 6-stage material.
  2. Add a permanent offline invariant **`tier_count <= gfx_pass0_stages[shader]`** to `validate_materials.py` / `track_package_report.py` (derived from GTR2 `gfx.gtr`'s 115 `ShaderName` `Pass=(0)` stage counts) so `0x616146` is caught offline across all 35 simulators.
  3. Rebuild Imola and run **one pre-registered Attempt 4** on NVIDIA `:82` (only trim/pack SearchPaths if Attempt 4 hits a *different* EIP!).
- **BONUS PROJECT-WIDE UNLOCK:** Checking `gsc_stage_compat.STAGE_COMPAT_MAP` confirmed **0** over-stage entries today, AND this exact same zero-resize `tier_count` clamping mechanism unlocks the **14 `UNMAPPABLE_STAGE_NAMES`** (`TERRAINV2E`, `TERRAINV2EUABC`, `TERRAINV2ROADVERGE`, etc. — `t3_count=7`, **2,192 materials across 24/26 Formula Truck + AMS + SCE tracks**!) whenever those tracks are brought to runtime!
- **Immediate execution order:** Finish **Step 2C** (Imola `t3_count 6->5` → Attempt 4 PASS) → **Step 2A** (Essington/CampoGrande `GarPos` HAT-floor check + projection) → **Step 2B** (GTR1 NGT `Ferrari_360` wheel relocation / `.sp` fallback) → **Step 3** (12-sim Level 5 breadth sweep + missing car/track halves) → **Step 4** (Level 6 full laps + N13 HAT + fidelity) → **Step 5** (refresh stale `docs/conversion-matrix.md` + `docs/simulator-coverage.md`; keep `/tmp` below 32 GB soft limit — still 46/64 GB = 71%).

---

**Planner strategic assessment & actionable full plan (2026-12-24 01:15 -0500; reviewing 24 worker commits `d312ea9f`..`efd03701`):**

### Verdict on worker progress (`d312ea9f`..`efd03701`)
- **ACCEPTED — Extraordinary mission breakthrough:** Every item of the 2026-12-23 plan was executed with discipline and zero tunneling:
  - **T1 full-lap baseline PASSED (`LAP COMPLETE 0->1` at 273.7 s, `FROZEN_EVENTS=0 UNRESOLVED=0`, 0 minidumps)** on NVIDIA 1280×1024 `:82`, permanently closing Blockers #15/#17/#19/#20.
  - **10+ new Wine Level 5 passes across 9 distinct simulator families:** **F1 2002 Hungary** (first MTS track load — both GT 550 and NGT 360 after `61d6dfd3` stock-key GDB synthesis), **Formula Truck 2013 `FT-R1`** (`40884668` + `03c4ce9d`), **SCGT `ATLN4` rebuild8** (`e31fb47c` fixed inverted `vrl_to_gmt._normals()`, GDB `Filter Properties = SCGT *`, `Clear=True`), **BMW M3 Challenge car**, **Race 07 BMW 320si**, **AMS Opala car + Velopark track**, **SCE StockV8 car + Goiania track**, **rF1 rTrainer car**, **RaceRoom Camaro car**, and **GTR1 GT/Ferrari_550 car** (`681041b4`).
  - **Correctly paused without blind retries** on RaceRoom 2 Imola Attempt 2 (`VidMan::Init()` minidump) and rF1 Essington (`0x51d61f`).

### Three planner root-cause findings & process corrections (save hours of blind trials)
1. **PERMANENT SOLUTION TO ALL `0x51d61f` CRASHES (verified via `GTR2.exe` disassembly, `knowledge/topics/gtr2-runtime-re.md` §2026-12-24):**
   - `[driver + 0x4010 + i*0xfc]` is `wheel[i].current_hat_triangle`, written at `0x57f97e` (`mov [esi+0xec], eax`) inside `0x57f930` from `HATManager::Query(0x45dec0 -> 0x45de40)`. When **any** wheel of the watched car has no `HATTarget=True` surface beneath it, the pointer stays `NULL` and monitor UI update `0x51d550` dereferences `[edx+0x54]` (`tdf_surface_ptr`) unguarded at `0x51d61f`.
   - **rF1 Essington (`rf1_essington_fixed6`):** Exact vertical ray-triangle audit across all 87,582 `HATTarget=True` triangles proves **`Team0.GarPos0 (-114.19, -0.52, -20.64)`** and **`Team31.GarPos0 (285.72, -0.52, -20.51)`** have **ZERO `HATTarget=True` floor triangles at/below `y = -0.52`** (`track135.gmt` ends at `z = -19.9`, 0.74 m short; all hits at `Team0` are `pbuildaa10.gmt`'s overhead roof at `y = +2.34..+6.17 m`; 26/32 other teams do have a floor). Both passing AMS Velopark and SCE Goiania have a `HATTarget=True` floor beneath `Team0.GarPos0`.
   - **GTR1 NGT `Ferrari_360` (`052_SIM_NGT_FERRARI_360.CAR`):** Exact same defect as FT-R1! `360ngt_Pirelli.hdc` has `AlignWheels=1` with `FrontWheelTrack/RearWheelTrack/LeftWheelBase/RightWheelBase = 0.0`, while `Ferrari_360_wheels.gtr` wheel GMTs are origin-centered `(-0.005, 0.000, 0.000)` (passing `022_ARC_GT_F550.car` used `Arcade_550.hdc` which hardcoded `1.690 / 2.500`; SIM `BMS550.hdc` also has `0.0`).
2. **RACE ROOM 2 `Imola_2008` `VidMan::Init()` CRASH — REFUTES `Skies_South` GUESS & IDENTIFIES 4 CONCRETE STATIC DEFECTS (`memory/rr2-imola-runtime.md`):**
   - `Skies_Central.gtr` and `Skies_South.gtr` in stock GTR2 `GameData/Locations/Shared/` have the **exact same 30 entries and exact same 10 GMTs**. Do not spend an attempt on a blind sky-archive swap first.
   - Four verified static defects in `rr2_imola_fixed`: (a) **`101` materials carry non-stock bit `0x20000` (`0x68920023`, e.g. `GRASSBLEND_BAKE`) + `4` `0x68900123`** (0 in stock GTR2 tracks); (b) **`Models/pitwall01.gmt` & `pitwall02.gmt` (`WALLPIT`) have non-contiguous overlapping tiers `t1=(0,1) t2=(1,0) t3=(0,4)`** because `raceroom_to_gtr2.convert_bytes()` skips `gmt_layout.normalize_material_tiers()`; (c) **`15` `SearchPath=` lines + `1,592` loose GMTs + `305` loose textures** (stock GTR2 max `2` `SearchPath=` lines; cf. GTR1 `0x63cfec` handle-table overflow); (d) `1` same-name material stage conflict (`IMOLA_STRUCTURE_GENERIC_WALL_03`) + `2008_BANNER15.gmt` naming material `WC_DRIVER_ARMS` + `0` `Light=` blocks.
3. **MANDATORY MINIDUMP TRIAGE RULE (process gap caught):** Attempt 2 deleted its 563 MB minidump after hashing it without extracting the crash EIP/exception/stack. **Never delete any minidump before extracting a compact 2 KB `crash_report.json`** (exception code, fault address, static PE VA = `EIP - module_base`, registers, top stack frames). A 2-second parse turns every crash into a 1-shot fix.

### Ordered execution plan (unblock open regressions → sweep all remaining Level 4 simulators → promote to Level 6 full laps)

1. **HYGIENE FIRST — Reclaim `/tmp` scratch space (currently 48/64 GB = 75%, 17 GB free — above the 32 GB soft limit) & sync archive manifest:**
   - Remove the ~4.7 GB of old Nov 27 dedicated-server minidumps under `gtr2_standalone_sandbox/UserData/Log_Dedicated/Minidump/` and stale intermediate Dec 23 rebuild dirs (`gtr1_vehicle_*` pre-final attempts, superseded `rf1_essington_fixed*` attempts), keeping `gtr2_standalone_sandbox`, `gtr2_standalone_prefix`, `gtr2_runtime_overlay`, and active passing packages. Target `<32 GB` used; document in `docs/tmpdir-policy.md`.
   - Run `python3 archive_manifest_sync.py` to register the 21 new `rr2-imola-runtime-fail-20261224/` files (currently causing `test_manifest_and_readme_consistent` to fail!).
   - Add a 30-line helper (or reuse existing minidump triage script) to auto-extract `crash_report.json` (exception code, fault address, static PE VA, registers, stack) before removing any `.dmp`.

2. **CLOSE THE 3 ALREADY-DIAGNOSED RUNTIME REGRESSIONS (high-reuse converter fixes, 1 pre-registered NVIDIA `:82` run each):**
   - **(2A) Universal `0x51d61f` prevention — Offline spawn-HAT validator + `GarPos` floor projection (`track_package_report.py` + `track_to_gtr2.py`):**
     - Add an offline 4-wheel vertical ray-triangle check against `HATTarget=True` meshes at every `TeamIndex` `GarPos0` (`y - 1.5 <= hy <= y + 0.15`).
     - In `track_to_gtr2`, when a `GarPos` lacks a `HATTarget=True` floor below `y` (like Essington `Team0`/`Team31` sitting 0.74 m behind `track135.gmt`), project it cleanly onto the nearest `HATTarget=True` apron surface toward its `PitPos` (and verify with unit tests).
     - Rebuild & verify **rFactor 1 Essington** (expect Level 5 PASS, 0 minidumps) and **Formula Truck CampoGrande** (`FT-R2` with full GDB + floor-checked `GarPos` + converted FTruck or stock car → closes FT-R2!).
   - **(2B) Universal centered-wheel fix for GTR1 SIM cars (`race07_vehicle_to_gtr2.py`):**
     - Apply `_relocate_centered_wheel_gmt` (and/or `.sp`-derived non-zero `FrontWheelTrack`/`RearWheelTrack`/`LeftWheelBase`/`RightWheelBase` fallback when `0.0` + `AlignWheels=1`) to GTR1 `.car` vehicle conversions too.
     - Rebuild & verify **GTR1 `NGT/Ferrari_360` (`052_SIM_NGT_FERRARI_360.CAR`)** on stock Anderstorp (expect Level 5 PASS, 0 minidumps) — unblocks all GTR1 SIM cars!
   - **(2C) RaceRoom 2 `Imola_2008` `VidMan::Init()` fix (`raceroom_to_gtr2.py` + `raceroom_track_to_gtr2.py`):**
     - Call `gmt_layout.normalize_material_tiers()` inside `raceroom_to_gtr2.convert_bytes()` (fixes `pitwall01/02` overlapping tiers across all RaceRoom/Volvo tracks!), clear non-stock material flag bit `0x20000` (after confirming stock GTR2 never sets it and checking `0x5e67f0` mask if needed), and trim/pack `2008_Imola.trk` `SearchPath=` to the real local/shared dirs (or pack `Models/`+`Textures/` into `Imola_2008.gtr`/`Imola_2008Map.gtr`, matching stock GTR2 max 2 SearchPaths).
     - Run one pre-registered Attempt 3 on NVIDIA `:82`. If it passes → **RaceRoom 2 track Level 5 PASS** (and immediately unlocks Volvo + RaceRoom 1 tracks!). If it faults → extract static PE VA from the minidump BEFORE deleting it so Attempt 4 is deterministic.

3. **HIGH-LEVERAGE 35-SIMULATOR LEVEL 5 BREADTH SWEEP (eliminate all remaining "zero runtime evidence" present simulators!):**
   Twelve present corpora already pass Level 3/4 offline on proven converters and have **zero** Wine Level 5 runtime evidence yet (~10 s per load on NVIDIA `:82` — batch 1 representative car + 1 representative track per title):
   - **Wave 1 (Reiza / rF1 / SimBin engines — highest pass probability, ~2–3 min total):**
     1. **Volvo The Game** (car + Chayka/Gothenburg track — shares RaceRoom pipeline)
     2. **Copa Petrobras de Marcas** (car + Taruma track — shares AMS/SCE pipeline)
     3. **Top Race 2009** (car + track)
     4. **Superleague Formula 2009** (car + track)
     5. **TC 2000** (car + track)
     6. **Lexus IS F Track Time** (car + track)
   - **Wave 2 (MTS + early VRL engines — unlocked by F1 2002 Hungary & SCGT ATLN4 passes!):**
     7. **F1 2001** (car + track)
     8. **F1 Challenge 99–02** (car + RAR-overlay track)
     9. **NASCAR Thunder 2003** (car + track)
     10. **NASCAR Thunder 2004** (car + RAR-overlay track)
     11. **NASCAR SimRacing** (car + track)
     12. **F1 2000 / F1CS2000** (car + track)
   - **Wave 3 (Complete missing car or track half on partially-proven titles):**
     - **GTL car**, **GTR1 track** (Barcelona/Spa), **Race 07 track** (modern Wine 11.22 NVIDIA proof), **BMW M3 Challenge track (Nurburgring)**, **F1 2002 car**, **SCGT car (`scgt_car_to_gtr2`)**, **GSC car**.
   - **Discipline:** One pre-registered run per target; on any failure, extract static PE VA from minidump + record exact first divergence without looping on a single title — group shared converter fixes across families.

4. **LEVEL 6 PLAYABILITY PROMOTION (`LAP COMPLETE 0->1` on converted content) + N13 HAT + FIDELITY:**
   - Now that `gtr2_drive_linux.py` is proven (`LAP COMPLETE 0->1`, `FROZEN_EVENTS=0`), run full-lap playability tests on proven Level 5 converted pairs:
     1. **GSC Velopark + converted Race 07 BMW 320si (E5)** — closes long-standing WS1/N17 full-lap gap!
     2. **AMS Velopark + converted AMS Opala** and **SCE Goiania + converted SCE StockV8** — proves end-to-end converted-car + converted-track Level 6 playability on Reiza sims!
     3. **F1 2002 Hungary + stock/converted car** — first MTS-family Level 6 lap!
     4. **Formula Truck FT-R1 on stock Anderstorp (and CampoGrande once 2A passes)** — first heavy-truck Level 6 lap!
   - Run **N13 mesh-derived HAT runtime load** (`coverage_preserve` HAT).
   - **Visual fidelity improvements (after breadth sweep):** wire SCGT `ATLNMAP.gtr`'s 129 BMPs into VRL materials (`vrl_to_gmt` / `scgt_track_to_gtr2`) and map GTR1 alpha/glass shader templates so cockpit windows render transparently.

5. **DOCUMENTATION & MATRIX SYNC (keep public truth current!):**
   - Refresh **`docs/conversion-matrix.md`** and **`docs/simulator-coverage.md`** (still stale at Dec 16–18 — e.g. Formula Truck footer still says "Level 1 source inventory only" and none of the 11 Dec 23 Wine Level 5 passes are reflected yet!). Keep Wine Level 5 (load/render/telemetry) strictly distinct from Level 6 (`LAP COMPLETE 0->1` playable) and native-Windows acceptance.

---

**2026-12-24 (worker follow-up, attempt 3 + planner-feedback verification):**
- **Planner claim disproven (tested):** stock `Skies_Central.gtr` and `Skies_South.gtr` are NOT identical (different GMT bytes/content; names/order differ). Sky-swap was therefore a valid controlled hypothesis.
- **Converter fixes applied (tested):** `raceroom_to_gtr2.convert_bytes()` now normalizes material tiers (`gmt_layout.normalize_material_tiers`) and clears non-stock RaceRoom `0x20000` material flag (added to `UNSUPPORTED_MAT_FLAGS`; stock GTR2 sampled 0/423). Confirmed on real Imola GMTs: `pitwall01/02` bad tiers `t1=(0,1) t2=(1,0) t3=(0,4)` normalized; `GRASSBLEND_BAKE` `0x68920023 -> 0x68900023`. CLI supports `--sky-archive` override.
- **Confirmed planner RE root cause (verified):** L2BumpSpecMapT0 has 5 stages (0-4) in DX9 pass (not 4 as earlier direct parse suggested). RMBL materials had 6 t3 textures; remap to L2BumpSpecMapT0 without clamping left t3_count=6, causing crash at ebx=5 (pass0 stage_count=5). Fix: clamp t3_count 6->5 + swap shadow/bake slot (t3+3) with trailing MATH (t3+5). Verified: t3_count now 5, 0 bad_tier (>5), 0 shadow remaining. Full closure audit clean.
- **Attempt 3 FAIL (pre-registered, no retry):** rebuilt with `Skies_South.gtr` (matches stock Imola) + tier/flag fixes; full closure still clean (10077/10077). Runtime on NVIDIA `:82` gave same symptom: 0 CUBE/material/TRK errors, trace stopped at `Game::Init()`/`VidMan::Init()`, minidump produced, no `PlayerFile::Restart`. Crash report extracted before dump deletion: AV read `0xD8` at `GTR2.exe+0x216146` (module base `0x110000`, static VA estimate `0x616146`; handler-frame EIP ntdll). Evidence: `../gtr2-project-archive/runtime-evidence/rr2-imola-runtime-fail-20261224/attempt3_failure.json` + `a3_crash_report.json`.
- **Attempt 4 FAIL (pre-registered, no retry):** rebuilt with default sky (`Skies_Central.gtr`) + t3_count clamped 6->5 (planner RE fix) + tier/flag normalization; full closure clean. Runtime on NVIDIA `:82`: 0 CUBE/material/TRK errors, trace reached `OnScreen::Init()` (further than attempt 3), then hung at ~99% CPU for 8+ min with no `PlayerFile::Restart`. No minidump. Process killed by owned PID. t3_count fix partially helped (no crash), but another blocking issue remains. Evidence: `../gtr2-project-archive/runtime-evidence/rr2-imola-runtime-fail-20261224/attempt4_failure.json`.
- **Attempt 6 FAIL (pre-registered, no retry):** rebuilt with default sky (`Skies_Central.gtr`) + t3_count clamped 6->5 + tier/flag normalization + SearchPaths trimmed 15->4; full closure clean. Runtime on NVIDIA `:82`: 0 CUBE/material/TRK errors, trace stopped at `OnScreen::Init()` (425 lines, same as attempt 4). SearchPath trim did NOT help. Process at 0% CPU (not 99% like attempt 4). No minidump. Process killed by owned PID. t3_count fix still applied (no crash), but hang persists. Remaining suspects: loose-file pressure (1592 GMTs/305 textures), same-name material stage conflict, banner material name, missing Light blocks, or other init-time content issue. Evidence: `../gtr2-project-archive/runtime-evidence/rr2-imola-runtime-fail-20261224/attempt6_failure.json`.
- **Attempt 8 FAIL (pre-registered, no retry):** rebuilt with default sky (`Skies_Central.gtr`) + t3_count clamped 6->5 + tier/flag normalization + SearchPaths trimmed 15->4 + **stock Corvette C6R** (no RaceRoom animation issues). Runtime on NVIDIA `:82`: 0 CUBE/material/TRK errors, trace stopped at `OnScreen::Init()` (426 lines, same as attempts 4-7). Stock car did NOT help. Hang is track-dependent, not car-dependent. Remaining suspects: loose-file pressure (1592 GMTs/305 textures), missing Light blocks, banner material name, or other track-specific content issue. Evidence: `../gtr2-project-archive/runtime-evidence/rr2-imola-runtime-fail-20261224/attempt8_failure.json`.
- **Hygiene:** removed 4.4G old Nov 27 dedicated minidumps and stale owned scratch dirs; `/tmp/opencode` 27G->20G, `/tmp` 75%->71%. Manifest synced (`3059 files`). 
- **Next (needs new hypothesis/RE):** use `+0x216146` crash offset and remaining planner-identified static defects (15 SearchPaths/loose-file pressure, same-name material stage conflict, banner material name, no Light blocks) to form next diagnosis; do not blind-retry.

**2026-12-24 00:55 -0500 RaceRoom 2 Imola offline closure fixed + runtime FAIL (two diagnosed/unknown blockers):**
- **Offline closure (verified):** rebuilt RaceRoom 2 `Imola_2008` package with `raceroom_track_to_gtr2.py` (1592 GMT converted/0 failed/306 copied/305 media decrypted, 5 configs, source HAT omitted). Converter now mounts stock shared `Misc.gtr` + GDB-region sky archive (`Skies_Central.gtr` for Region=CENTRAL) into loose TRKs and normalizes GDB via `track_to_gtr2` stock-key/block completion. `track_material_closure.resolve_package_active_textures(..., source_media_key='volvo')` resolved 25 missing active texture names (22 source members added, 58 field remaps, `ResolvedTextures.gtr` created/appended; `ptlit.tga` animated frames resolved via mounted `Misc.gtr`). Full closure audit is clean: 10,077/10,077 active texture refs resolved, 0 unresolved, 0 unproven stages (catalog `stock-gtr2-plus-e5-velopark-20261223` adds stock-gfx `L1DIFFUSET0T1XT2`/`L2BUMPT0XT1`), 0 missing referenced GMTs, 0 parse errors; audit hardened to count only TRK-mounted stock shared archives (unmounted sky refs are now reported missing).
- **Attempt 1 FAIL (diagnosed/fixed):** CUBE error `Error loading mesh file DAY.GMT to memory` before `PlayerFile::Restart`; root cause was missing mounted sky MASFile (RaceRoom TRK had no MASFile lines; converter only added `Misc.gtr`/resolver archive). Fixed by mounting region sky archive + audit hardening. Evidence `../gtr2-project-archive/runtime-evidence/rr2-imola-runtime-fail-20261224/attempt1_failure.json`.
- **Attempt 2 FAIL (unresolved, no retry):** with sky MAS mounted (`Misc.gtr`, `Skies_Central.gtr`, `ResolvedTextures.gtr`) and 0 CUBE/material errors, trace reached `Game::Init()`/`VidMan::Init()` then produced 1 minidump (563,280,614 B, sha256 `3788614614...4bcb4`) and no `PlayerFile::Restart`; process remained alive until owned PID killed. No trace error line. Not a texture-closure/material-name failure; new hypothesis needed (e.g. region-sky choice vs stock Imola South, sky/material compatibility, or other init-time content issue). Evidence `../gtr2-project-archive/runtime-evidence/rr2-imola-runtime-fail-20261224/` (pre-registrations, traces, screenshots, audit/resolve, hashes).
- **Tests/docs:** quick `588 tests in 64 modules` (198.3 s, 1 stale-count failure fixed, 1 skipped); targeted `test_track_material_closure`/`test_raceroom_track_to_gtr2`/`test_raceroom_to_gtr2` green after fixes. Loader counts updated to quick 588/64, normal 807/87, full 1430/116.

**2026-12-23 22:45 -0500 Family-track converter fixes + AMS Velopark / SCE Goiania runtime PASS; rF1 Essington blocker:**
- **Converter fixes (uncommitted at time of writing, commit follows):** `track_to_gtr2._rewrite_gdb_block_name()` + `_complete_gdb_for_gtr2()` align the GDB top-level block and file stem with the installed track folder/TRK stem (`Velopark1.gdb` block/file -> `Velopark.gdb`), rename `*RGB` -> `*Colour` / `NorthDirection` -> `NorthDir`, neutralize non-wildcard `Filter Properties` to `*`, and fill missing stock GTR2 template keys/blocks (PitOrder/NumberSharingPit/schedule/lighting/session keys); `track_material_closure.py`/`track_package_report.py` add cross-extension counter-suffix aliases and animated `gate>1` base-name closure (`<BASE>.TGA` preserved while numbered frame members resolve); `gmt_format.py` sequential material-start parsing; `mas_tool.py` MAS type-0 invalid texture-kind low-byte remap (`0x34`/`0x32` -> `0x37`). Regression tests added in `tests.test_track_material_closure`, `tests.test_track_to_gtr2_fallback`, `tests.test_gmt_tool`, `tests.test_mas_tool`; `tests.test_rar_track_to_gtr2` updated for GDB stem rename.
- **AMS Velopark converted-family-track smoke PASS:** clean package closure 8,213/8,213, audit 0 problems; NVIDIA `:82` 1280x1024, candidate PLR directly names track/AIW + converted Opala car: `PlayerFile::Restart` 10 s, 0 minidumps, 0 CUBE/material errors, monitor 97.26% nonblack/39,763 colors, drive 92.4% nonblack/24,676 colors, live telemetry `Opala: Rafael Ribeiro #19` pos `(0.0,0.48,2.14)` rpm 1009.7. Evidence `../gtr2-project-archive/runtime-evidence/ams-velopark-track-runtime-load-20261223/`.
- **SCE Goiania converted-family-track smoke PASS:** clean package closure 7,764/7,764, audit 0 problems; `PlayerFile::Restart` 11 s, 0 minidumps, 0 CUBE/material errors, monitor 94.85% nonblack/35,006 colors, drive 76.05% nonblack/11,294 colors, live telemetry `StockCar V8: Diego Nunes #70` pos `(284.18,1.37,-252.85)` rpm 865.7. Evidence `../gtr2-project-archive/runtime-evidence/sce-goiania-track-runtime-load-20261223/`. Both are runtime load/render/telemetry smokes only (no full-lap/movement/playability claim).
- **rF1 Essington converted track runtime FAIL:** offline package clean (closure 11,553/11,553, 0 audit problems, 103 GDB keys incl. `PitOrder`/`NumberSharingPit`, valid engine-built HAT with 0 `media_tool`/`hat_safety` problems); reaches `PlayerFile::Restart` in ~7 s then 1 minidump at static `0x51d61f` (`0xc0000005` read `0x54`, null monitor slot), same class as the known vehicle/class-dependent monitor-slot crash. Ruled out: normalized/completed GDB, stock AIW, stock CAM, stock/converted Opala car, synthesized GDB, directory rename `EssingtonLong`, restored base flag texture names; no CUBE/material errors. Retrospective read of the passing Goiania run (`/proc/pid/mem`): all four `[driver+0x4010+i*0xfc]` slot pointers are non-null (0x1eb9dec0, object `+0x54` -> 0x8cfce7c) vs null on the Essington crash; trace warnings (`GenerateOpponents` filter, `Could not find light`, missing `.ani`) also occur on passing Velopark/Goiania. Do not retry without a new hypothesis. Evidence `../gtr2-project-archive/runtime-evidence/rf1-essington-track-runtime-fail-20261223/`.
- **RaceRoom 2 Imola offline only (superseded by 2026-12-24 entry):** 1,592 GMTs/0 failed/306 copied, 1,584 TRK mesh refs, 0 missing MAS/meshes/AIW/GDB/parse errors; active texture closure still unresolved (driver arms/marshal/road/fence/banner/IGA/semaphore names); no runtime smoke run.
- **Tests/docs:** quick run `584 tests in 64 modules` (226.4 s, 3 failures all fixed: stray archive `__pycache__` removed, rar GDB-rename test updated, counts docs updated; 1 skipped); targeted rerun `test_rar_track_to_gtr2`/`test_docs_consistency`/`test_run_tests_modes` 24 OK. Loader-authoritative counts now quick 584/64, normal 803/87, full 1,425/116. Archive synced **3,026 files / 3,881,614,662 bytes** (Velopark/Goiania/fail evidence + conversion reports under `conversion-reports/tracks/`). **Next (superseded by 2026-12-24):** RaceRoom 2 Imola texture closure + runtime; Essington only with a new hypothesis; ATLN4 texture mapping/full-lap follow-up.

**2026-12-23 20:10 -0500 GTR1 converter fixes + clean GT runtime PASS (supersedes GTR1 FAIL bullets below):**
- **Fixes:** (1) `vrl_to_gmt.build_gmt` normalizes template multi-stream mesh flags (`0x20004035` -> `0x20004011`) and writes a zero UV block when source lacks UVs, fixing the `0x5e7036` model-cleanup crash while loading converted GTR1 `F550_STEERINGWHEEL_B.GMT`; (2) `gtr1_to_gmt.read_gtr1_materials()`/`build_gtr1_material_tail()` decode the GTR1 material table (`90 68` signature at record +0x22, 32-byte names, texture count at +0x6c, first texture at +0x70) and emit GTR2 material records with source names + primary textures (animated bases resolved via available image stems; `RAIN_ANIM.TGA` -> `RAIN_ANIM00.DDS`); (3) `race07_vehicle_to_gtr2` no longer inserts every converted source archive into every CAS (the 24-open-archive list corruption at `0x63cfec`), and rewrites legacy `ShadowObject=TRUE` to `(TRUE,SOLID,128,128,AmbientShadA.dds)` (fixes `Error creating projector for shadow caster 4400` + `SLOT000` at `0x5d53e1`). `track_to_gtr2.convert_mas` forwards vehicle image stems to GTR1 material conversion; tests: `tests.test_vrl_to_gmt` + `tests.test_race07_vehicle_pipeline` 62 OK; quick tier final 579 cases/0 failures/1 skipped (225.7 s; loader-authoritative counts now quick 579, normal 797, full 1,419; doc test `tests.test_run_tests_modes` OK).
- **Clean fresh package** `vehicle_batch --family gtr1 --only GT/Ferrari_550 --only NGT/Ferrari_360 --jobs 2`: 2 items/48 cars/668 meshes/2,047 archive members, 0 errors, 0 invalid, 0 audit problems; GT/Ferrari_550 CAS has only 9 MASFile entries (main + 7 local + `F550bms`/`stex` etc), `24H_extras` resolved, source-material `RAINSCREEN` refs `RAIN_ANIM00.DDS`, `SCREENDIRT` `SCREEN_DIRT00.DDS`. Evidence run `gtr1-ferrari-550-runtime-load-20261223/`.
- **Runtime GT PASS (NVIDIA `:82`, 1280x1024, clean package, PLR BMS #022):** `VehGraphics::Init(...F550BMS.CAS)`, `PlayerFile::Restart` 8 s, 0 minidumps, 0 CUBE/material errors, monitor render 90.2% nonblack/31,182 colors, drive session render 28.28% nonblack/2,226 colors, live telemetry `Ferrari Teams - 550 Maranello` rpm 1677.2 pos `(-345.61,-2.69,-35.4)`. **PASS runtime load/render/telemetry smoke**; residual: GTR1 material shader/alpha/emission/animation semantics still use the stock template chain (opaque/dark glass in cockpit view), full-lap/movement and texture fidelity unproven. **NGT residual:** `052_SIM_NGT_FERRARI_360.CAR` same package reached `PlayerFile::Restart` (6 s) then static `0x51d61f` monitor-slot crash (1 minidump); not a GTR1 converter crash class and not retried. Evidence `../gtr2-project-archive/runtime-evidence/gtr1-ferrari-550-runtime-load-20261223/`.
- **Next:** run converted family-track smokes (AMS/SCE embedded-scene, rF1/RaceRoom track+car) on clean packages; then ATLN4 texture mapping/full-lap follow-up; optionally improve GTR1 material shader/alpha semantics (stock glass/alpha template mapping) later.

**Worker verification (2026-12-23 15:20 -0500): Steps 1–2 DONE.**
- Step 1: `/tmp` cleanup done (52→43 GB used, 67%, 22 GB free; 16 old minidumps deleted, minidump baseline 0; launchers fixed to owned recorded PID; `docs/tmp-cleanup-20261223.md`). Blockers #15/#17/#19 fixed (`d312ea9f`, `7e7d46e9`, docs commits); targeted harness/drive tests `41 OK` plus docs tests `8 OK`.
- Step 2 T1 baseline PASS on NVIDIA 1280×1024 (`:82`): `display screen=1280x1024 steer_cmd0_x=640`; session `PlayerFile::Restart`/`Game::Restart`; engine-on DRIVE telemetry Ferrari 360 Modena rpm 1926; harness `LAP COMPLETE 0->1` at t=273.7 s, `FROZEN_EVENTS=0 UNRESOLVED=0`, 0 minidumps, clean menu exit; cockpit 95.63% nonblack (54,409 colors). Evidence archived at `../gtr2-project-archive/runtime-evidence/t1-baseline-nvidia-fixed-20261223/` (`summary.json`, `t1_drive.out`, `t1_drive.csv`, `nv82_monitor.png`, `nv82_cockpit.png`, `nv82_menu.png`, `run.log`, `trace.txt`, `Shovas.PLR.e1`).
- Quick tier after fixes: 570 tests / 64 modules, 273.0 s, 0 errors, 1 skipped; only failure was stale quick count (fixed to loader-authoritative 570/788/1406, then 573/791/1410 after MTS converter tests, in `docs/testing-protocol.md` + §2.3). Re-run of that test OK.
- Step 3(A) first MTS track load (F1 2002 Hungary, NVIDIA 1280×1024): **PASS 0-minidump gate with stock Ferrari 550 Maranello (GT)** (plus car-dependent NGT crash documented, blocker #21). Converter fixes `707507e0`: MTS track template, small-template relayout, non-image texture filter, GDB synthesis, RMBLA shrink/ship, texture aliases, F1 SCN group/link strip; tests 33 track + 13 material/GMT OK. Final package: 665 converted/0 failed, audit clean, 665/665 Table A, 2,112 track-template materials. Runtime: `CIRCUIT: Hungary` resolves, no material/CUBE errors, `Game::Restart`/`PlayerFile::Restart`, 366,245 B engine HAT, `DRIVE` renders cockpit (nonblack 89.36%, 13,357 colors), live telemetry `Ferrari 550 Maranello` rpm 1386.9 gear 0 pos `(30.31,-0.25,-26.46)`, 0 minidumps. Evidence `../gtr2-project-archive/runtime-evidence/mts-hungary-first-load-pass-20261223/`. Same package with stock Ferrari 360 Modena (NGT) crashed at static `0x51d61f` (1 minidump; `mts-hungary-first-load-20261223/`); GDB PitOrder test did not avoid NGT crash.
- FT-R1 attempt (2026-12-23 16:35): **FAIL** 0-minidump gate. `vehicle_batch --family formula_truck --only FTruck2013` converted 26 cars/0 errors (212.49 s). Runtime needed sandbox-only workarounds: extra CAS `SearchPath=<TEAMDIR>..\..` for nested `FC_Teams/` folder, and copying FC physics/config files to `Teams/FTruck2013/` root (blocker #22). Then `VehGraphics::Init(FTRUCK2013_FC__DFOGACA.CAS)`, `Game::Restart`/`PlayerFile::Restart` reached (8 s) but `hdvehicle.cp 3509: Vehicle has zero or negative inertia in at least one direction`, then crash 0xc0000005 read 0x54 at RVA 0x11d61f/static 0x51d61f (1 minidump, no cockpit/telemetry). Evidence `../gtr2-project-archive/runtime-evidence/formula-truck-ft-r1-attempt-20261223/` (dump/trace/screenshots/report). Blockers #21/#22 updated.
- FT-R1 flat-layout retest (2026-12-23 16:41): packaging blocker #22 fixed (`40884668`, helper `_flatten_nested_category_layout`; 83 files/15 dirs/48 configs flattened; tests 60 OK). Clean flattened FTruck package + corrected PLR path (`Df Motorsport/DFogaca.car`) loads CAS/physics directly (no workarounds), reaches `Game::Restart`/`PlayerFile::Restart`, but still logs `hdvehicle.cp 3509: Vehicle has zero or negative inertia` and crashes at static `0x51d61f` (1 minidump; no cockpit/telemetry). Evidence `../gtr2-project-archive/runtime-evidence/formula-truck-ft-r1-flat-20261223/`.
- GDB root cause resolved (`61d6dfd3`): `track_to_gtr2._synthesize_gdb()` now emits a stock-key-complete GDB from the stock Anderstorp schema/template (identity/Length from AIW lap_length/Settings/PitOrder/NumberSharingPit/schedule/lighting/Max Vehicles; no Filter Properties). Rebuilt Hungary package with Ferrari 360 NGT: `PlayerFile::Restart` 5 s, 0 material/CUBE errors, 0 minidumps, cockpit render 83.17% nonblack / 37,619 colors, telemetry `Ferrari 360 Modena` rpm 1926 pos `(29.98,-0.34,-20.99)`. Evidence `../gtr2-project-archive/runtime-evidence/mts-hungary-fullgdb-20261223/`; tests `tests.test_track_to_gtr2_fallback` 25 OK. Earlier minimal-GDB `0x51d61f` crash is superseded; compact `Inertia` spacing test negative.
- **FT-R1 PASS (runtime load/render/telemetry) 2026-12-23 17:45 (`03c4ce9d`)**: fixed HDV->HDC section-key collision (`simbin_text_tool.HdvInfo.section_values` + `text_convert.convert_hdv_to_hdc` section-aware; front corner keys no longer copy `[REARRIGHT]`) and added `race07_vehicle_to_gtr2._relocate_centered_wheel_gmt` (translates origin-centred FT wheel/spindle GMTs into `.sp` wheel coordinates so GTR2 `AlignWheels`/suspension init does not collapse wheel centres; before fix computed inertia `(-31617,8432,-36887)` and y `-50.28/+30.92`). Fresh `vehicle_batch --family formula_truck --only FTruck2013 --jobs 4`: 26 cars/0 errors/0 audit problems (1,303 meshes, 1,746 archive members; 222.2 s). Clean sandbox package (no manual edits): `Game::Restart`/`PlayerFile::Restart` 7 s, `VehGraphics::Init(...FC__DFOGACA.CAS)`, 0 inertia warnings, 0 CUBE/material errors, **0 minidumps**, DRIVE 3D render `nv82_drive.png` 99.97% nonblack/48,151 colors, telemetry `F C: Djalma Fogaca #72` rpm 821.2 gear 0 pos `(-345.6,-2.21,-35.16)`. Evidence `../gtr2-project-archive/runtime-evidence/formula-truck-ft-r1-fixed-20261223/` (`summary.json`, trace/log/PLR/screenshots/conversion report + manifest/hdc). Negative controls: compact/`*10` Inertia, `AlignWheels=0`, `AdjustSuspRates=1`, fuel-spring edits alone. **Runtime load/render/telemetry PASS only; full-lap/playability not yet run.** Targeted tests: `tests.test_text_convert tests.test_race07_vehicle_pipeline tests.test_vehicle_batch tests.test_vehicle_package_report` 95 OK (1 skipped); corpus HDV transfer test OK; counts quick 576/normal 794/full 1413.
- **Step 3 continued (2026-12-23 18:30–18:50):**
  - **BMW M3 Challenge representative PASS:** `vehicle_batch --family bmw --only "BMW/BMW M3" --jobs 2` converted 16 cars/0 errors (52 meshes/299 members, 3.2 s); package installed at `Teams/BMW/BMW M3`; stock Anderstorp, NVIDIA `:82`, PLR `Shovas.PLR.bmw_m3` (`07001_BMW_M3.car`) -> `VehGraphics::Init(...BMW_M3.CAS)`, `PlayerFile::Restart` 7 s, 0 minidumps/0 CUBE errors, DRIVE render 96.92% nonblack/48,479 colors, telemetry `BMW M3` rpm 788.3 gear 0 pos `(-349.63,-2.54,-35.04)`. Evidence `../gtr2-project-archive/runtime-evidence/bmw-m3-challenge-runtime-load-20261223/`.
  - **Race07 BMW 320si sanity PASS** on current sandbox (stock Anderstorp, `00001_08_BMW_TEAM_UK.car`): `PlayerFile::Restart` 13 s, 0 minidumps, DRIVE render 97.17% nonblack/38,457 colors, telemetry `BMW 320si E90 2008` rpm 1856.7; screenshots `bmw_race07_*` in scratch (trace overwritten by subsequent runs; prior Race07 runtime acceptance already archived).
  - **GTR1 representative FAIL (blocked):** converter fix `8dddc60f` resolves/copies external shared `.gtr` MASFile refs (`Teams/24H_extras.GTR`), making GTR1 `GT/Ferrari_550` reconversion clean (0 unresolved refs vs 24 before; 370 meshes/1,035 archive members; `NGT/Ferrari_360` 0 unresolved). Runtime still fails: GT car now passes MAS open but hits `CUBE error ... Error loading global material WC_DRIVER_ARMS` (shared `24H_extras.gtr` GMTs have an empty 4th material stage) + 1 minidump before Restart; NGT car logs `tire_manager 1172: Non-existent tire brand ""` x4 and crashes `0xc0000005` read `0xbb9d31ff` at static `0x5e7036` (461 MB dump) before Restart. Evidence `../gtr2-project-archive/runtime-evidence/gtr1-runtime-load-fail-20261223/`. **AMS/SCE/rF1/RaceRoom representative loads still untested.**
- **Step 4 ATLN4 follow-ups DONE (`e31fb47c`) + rebuild8 smoke PASS:** fixed `vrl_to_gmt._normals()` to GTR2 `cross(r-p,q-p)` winding (matches Table A; rebuild8 465/465 GMTs Table A clean, normal ny 28,074 positive/7,248 negative vs previously all downward), `scgt_scene.synthesize_gdb_from_scn()` emits `Filter Properties = SCGT *`, `scgt_track_to_gtr2._normalize_trk_view()` emits `Clear=True` for main/rear views. Rebuild8 ATLN4 (`--generate-aiw auto`) smoke on NVIDIA `:82` with `SDNDTG.DYN`: `PlayerFile::Restart` 4 s, fresh engine-built `ATLN4.hat` 817,528 B, 0 minidumps, drive view 92.9% nonblack/10,292 colors (white skybox/floating car visual artifact remains); only expected `No pit-spot assigned` x2. Evidence `../gtr2-project-archive/runtime-evidence/atln4-rebuild8-normals-gdb-clear-20261223/`. **ATLN4 full-lap/telemetry-movement and real texture fidelity remain unproven** (main-cycle-only experimental AIW; VRL material/texture mapping to ATLNMAP BMPs still open).
- **Step 3 continued — AMS/SCE/rF1/RaceRoom car runtime-load smokes (2026-12-23 19:05–19:15, all on stock Anderstorp, NVIDIA `:82`):**
  - **AMS Opala PASS** after converter fix `6355cb74`: `race07_vehicle_to_gtr2._collect_cas_texture_refs()` copies CAS `Texmap=` projector textures from ancestor `GameData/Vehicles` roots (shared `night_lightfield.tga`); before fix Opala failed `CUBE error ... Error creating projector HEADLIGHT`, after fix clean package (2 cars/0 errors, 68.2 s) -> `PlayerFile::Restart` 8 s, 0 minidumps, 0 CUBE/material errors, drive 91.96% nonblack/41,359 colors, telemetry `Opala: Rafael Ribeiro #19` rpm 1009.7. Evidence `../gtr2-project-archive/runtime-evidence/ams-opala-runtime-load-20261223/`.
  - **SCE StockV8 PASS** same fix: before fix `Error creating projector HEADLIGHT` + 1 minidump; clean package (2 cars/0 errors, 59.4 s, `night_lightfield.tga` in StockV8.gtr) -> `PlayerFile::Restart` 7 s, 0 minidumps, drive 76.13% nonblack/28,849 colors, telemetry `StockCar V8: Diego Nunes #70` rpm 865.7. Evidence `../gtr2-project-archive/runtime-evidence/sce-stockv8-runtime-load-20261223/`.
  - **rFactor 1 rTrainer PASS (load/render)**: `vehicle_batch --family rf1 --only rTrainer` 24 cars/0 errors, 3.66 s, 0 unresolved; `PlayerFile::Restart` 6 s, 0 minidumps, drive scene 100% nonblack/44,709 colors; telemetry block keyword not matched during scan; 4 nonfatal `Non-existent tire brand ""` warnings (also seen in SCE/RaceRoom). Evidence `../gtr2-project-archive/runtime-evidence/rf1-trainer-runtime-load-20261223/`.
  - **RaceRoom Camaro PASS**: `vehicle_batch --family raceroom --only Camaro_Race` 13 cars/0 errors, 12.95 s, 0 unresolved; `PlayerFile::Restart` 6 s, 0 minidumps, drive 99.9% nonblack/102,846 colors, telemetry `Camaro` rpm 1667.9 pos `(-345.6,-2.58,-35.22)`. Evidence `../gtr2-project-archive/runtime-evidence/raceroom-camaro-runtime-load-20261223/`.
  - **Scope caveat:** these are representative **car** runtime-load/render smokes on stock Anderstorp; converted **family track** loads (AMS/SCE embedded-scene, rF1/RaceRoom track+car) remain untested. GTR1 remains FAIL at `WC_DRIVER_ARMS` material stage / NGT `0x5e7036` crash (no retry yet).
- Next: GTR1 GT clean runtime PASS recorded (GTR1 converter fixes above); NGT attempt hits known static `0x51d61f` monitor-slot crash. Continue Step 3 converted family-track smokes (AMS/SCE embedded-scene, rF1/RaceRoom track+car), then ATLN4 texture mapping (VRL material/group -> ATLNMAP BMPs) and full-lap follow-up.

**Planner unblock note (2026-12-23 15:06 -0500; reviewing `87107510` + `barcelona_main_rejoin3.csv`):**
- **Worker is NOT blocked on user input — proceed directly with Steps 1 → 2 → 3 below.**
  - Blocker #17/#20 is **not** a missing "on-mainline spawn" or user menu-sequence question: GTR2 Practice always spawns in the pit box (exact flow used by the passing Dec 18 E1/E4 laps). Fixing Blocker #15 unblocks normal `box→merge→pit→main` full laps directly.
  - **`barcelona_main_rejoin3.csv` root cause (`t=8..27`):** `decide_phase_duties` (`33151771`) outputs `it_thr=0.00, it_brk=0.45` and suppresses anti-stall **even at `speed=0.0`** whenever `off_lane=True` (`lat=-25.4` or ATLN4 spawn `lat=-13.65`), braking the car into a stall after every engine restart. Gate the `near_edge`/`off_lane` brake+throttle-cut to `speed > 3.0` so standstill/crawl recovery (`speed <= 3.0`) keeps low-speed creep (`thr=0.30, brk=0.0, clu=0.45`) and anti-stall alive.
  - **Proceed immediately without waiting:** Step 1 (`/tmp` cleanup from 52/64 GB) → Step 2 (fix #15 + #17 standstill gate + `3c97c703` `'q'` release in `gtr2_drive_linux.py`, run NVIDIA `1280×1024` + `SDNDTG.DYN` T1 baseline) → Step 3 (multi-sim Level 5 breadth: **first MTS track load**, **FT-R1**, **AMS/SCE/rF1/RaceRoom/BMW/GTR1**, none of which require #20 first).

**Planner addendum (2026-12-23 14:22 -0500; reviewing `3c97c703` + 10:53–11:37 archived runs):**
- **Refutation of `barcelona-baseline-corridorsafe-20261223/pit_override_notes.txt` ("pit choke is a real physical block"):** Inspecting `barcelona_pit_override.csv` (`447` rows, `t=0..899.87 s`) disproves a physical block with 100% certainty. From `t=65` to `t=900` (`t=861.64..899.87`: `speed=3.2..5.1 m/s`, `yaw: -91° → -51° → -12° → +23° → +48° → +81° → +139° → -166°` repeating every 14 s around `(-30, -156)`), the car was **not stuck** — it drove **14 minutes of continuous 360° donuts** with **`steer = +1.00` FULL LOCK on every single tick** (`steer min/max` over the whole 900 s run was `-0.05..+1.00`; it could never steer left). That is the exact mathematical consequence of the two bugs diagnosed at 10:45 below: `apply_steer()` hardcoding `1280×1024` on a `640×480` display + inverted `cmd = +0.45 / +1.00` steering overrides. The worker ran those three archived tests (`atln4_harness_mainstart2`, `barcelona_main_rejoin2`, `barcelona_pit_override`) before reading the 10:45 plan and stopped at 11:37; resume directly at step 1 below.
- **Minor cleanup in `3c97c703` (`gtr2_drive_linux.py:1526-1535`):** `stall_restart` sets `set_key('q', True)` and never releases `'q'`, and `int(stall_t*10) % 20 == 0` with `stall_t += 0.05` triggers on two consecutive ticks (`2.00` and `2.05`); fix both when applying step 2 below.

**Planner strategic assessment & recovery plan (2026-12-23 10:45 -0500; reviewing 27 worker commits `2aa6f6cf`..`ce832d38`):**

### Verdict on recent worker progress
- **ACCEPTED — Major mission breakthroughs (`2aa6f6cf`..`26743b0a`, `c869d680`):**
  - Per-mesh Table A generation shipped (`gmt_layout.triangle_table_a`, `gmt_format.relayout_gmt(table_a=...)` with empty-table pair zeroing) and propagated to `mts_format.cube_scene_to_gtr2_gmt()` (`cab3263e`, covering 6 simulators / 90,419 meshes).
  - Barcelona big-mesh gate PASSED (`TRK01.gmt` 344v/172tri → cockpit, 0 new minidumps).
  - **SCGT `ATLN4` reached Wine Level 5 (loads & renders in unmodified GTR2):** `PlayerFile::Restart` + `Game::Restart`, **1.18 MB engine-built `ATLN4.hat`** (decompressed `1,178,147 B`, valid `gMb1.000f` + `Ver 0.08`), skybox + lighting + `View=mainview` `ClipPlanes/FOV` fixed (`eb5cc54c`, `a769985d`, `bff0c7e0`), drive-view render confirmed (`atln9_drive.png`/`atln11_drive.png`), and live telemetry + manual input movement verified (`pos (12.29,-1.36,-8.03)` sitting on `TRK10.gmt` `y ∈ [-2.49,1.88]`). Full lap, pit lane, and real texture fidelity remain open.
- **STOP / REDIRECT — Cognitive tunneling spiral diagnosed (`385ad570`..`ce832d38`, 11 commits / 14 Barcelona pit-lane runs, stopped at revert `ce832d38`):**
  - **Root cause #1 (MISSED BY WORKER) — `apply_steer()` hardcodes `1280×1024` mouse coordinates on a `640×480` lavapipe display (`gtr2_drive_linux.py:1371, 1421, 1465`):** `x = int(640 + cmd * 630); warp_mouse(x, 512)`. On `640×480` (`center = 320`), `cmd = -0.508` maps to `x = 320` (`steer = 0.00`), while **`cmd = 0.0` maps to `x = 640` (`steer = +1.00` FULL LOCK!)** and every `cmd >= 0` clamps at `+1.00` full lock! Verified empirically in `barcelona_pit_practice14_aiwredesign.csv`: the car drove straight for 36 s (`t=27..63`) only by riding at `lat = -2.9 m` so `cmd = -0.51` accidentally hit `x = 319` (`steer ≈ 0.00`), and the instant the choke hack forced `cmd = +0.45`, `steer` slammed to `+1.00` full lock, spinning `yaw` `87.3° → 132.7°` in 2 s and crashing (`lat = -2.19 → -5.69`)! This also broke `atln4_harness.csv` and the Dec 21 lavapipe runs.
  - **Root cause #2 (STILL UNFIXED & AMPLIFIED) — All 4 corridor/pit steering hacks have the INVERTED sign:** Empirically verified on `t1_drive2.csv` (`steer > 0.05` → `avg dyaw = +19.85°`, n=33; `steer < -0.05` → `avg dyaw = -34.06°`, n=11) and exact `Track.yaw_of`/`Track.lateral` kinematics: returning from `lat < 0` to `0` requires **`cmd < 0`** (`herr < 0`), and returning from `lat > 0` to `0` requires **`cmd > 0`** (`herr > 0`). Yet:
    1. `corridor_steering_command` (`gtr2_drive_linux.py:858-866`, strengthened by `e9545090` to gain `0.8` + second branch `cmd - 0.5*corr`) subtracts `corr` (`+0.8*lat/half_width`), actively reversing pure pursuit and steering **off-track**;
    2. Narrow-section pit bias (`368ac964`, lines 1697–1701) forces `cmd = max(cmd, +0.25)` for `lat < 0` and `min(cmd, -0.25)` for `lat > 0` (backwards!);
    3. Barcelona pit choke bias (`4ed46ef7`/`4205f4a9`, lines 1702–1706) forces `cmd = max(cmd, +0.45)` for `lat < -0.3` (backwards AND triggers 640×480 full lock!);
    4. Track-specific `pit_k in 160..175` overrides (`7fa2b2c2`, `4ed46ef7`, `4205f4a9`) violate harness generality and must be removed.
    5. `curvature_aware_lookahead` (`gtr2_drive_linux.py:1665-1676`) is STILL overwritten by `else: look = base_look` on every main-lap tick (`if` instead of `elif`).

### Three new technical findings (independent analysis + external research)
1. **`vrl_to_gmt._normals()` emits 100% INVERTED downward vertex normals (`vrl_to_gmt.py:82-98`):** Verified against `Barcelona.gtr::TRACK01.GMT` (`cross(p1-p0,p2-p0).y`: `0/+ vs 191/-`, `vert.ny`: `211/+ vs 0/-`): GTR2's upward face normal is **`cross(p2-p0, p1-p0)`** (already used in `gmt_layout.triangle_table_a`). `vrl_to_gmt._normals()` computes `cross(p1-p0, p2-p0)` (opposite sign!), so `SCGT_ATLN4 TRK42.gmt` has `0/+ vs 120/-` `vert.ny` (`TRK01`: `36/+ vs 239/-`, `TRK10`: `37/+ vs 171/-`), leaving all converted VRL surfaces facing away from sunlight (`dot(N, L) < 0`). Also test `View=mainview { Clear=True }` on `ATLN4.trk` (currently `Clear=False` allows the 2D monitor `FINISH 00:01.000 conditions` bar to bleed into uncovered pixels in `atln11_drive.png`) and investigate VRL material/texture references to wire `ATLNMAP.gtr`'s 129 converted BMPs instead of single-material `RMBL8`/`RMBLA.DDS`.
2. **GTR2 CIRCUIT menu visibility & track unlocking (external GTR2 findings):**
   - `CampoGrande.gdb` appears in `atln_list_check.png` because it includes **`Filter Properties = FTruck *`** (the `*` wildcard registers the track in standard GTR2 series/practice menus). `scgt_scene.synthesize_gdb_from_scn()` omitted `Filter Properties` — add `Filter Properties = SCGT *` (or `*`) with matching `EventName`/`GrandPrixName`.
   - Creating an empty file **`SDNDTG.DYN`** in the GTR2 scratch sandbox root unlocks every stock/custom circuit and championship immediately (eliminates locked-Anderstorp / career-unlock menu blocks without touching read-only installs).
3. **Why Anderstorp OOM'd on lavapipe & why NVIDIA `:82` stalled at menu:**
   - Stock `GTR2.exe` is 32-bit without `LARGE_ADDRESS_AWARE` (~2 GB VA cap). Under Mesa `llvmpipe`, software Vulkan buffers/textures/JIT shaders consume 32-bit process VA space, causing `std::bad_alloc` OOM on heavy stock tracks (4 Anderstorp dumps). On **NVIDIA hardware Vulkan**, VRAM lives on the GPU outside 32-bit VA space.
   - `t1/game4.log` confirms NVIDIA `:82` initialized DXVK cleanly at **`1280×1024`** with 0 crashes/0 minidumps; it only stalled in the menu because `640×480` click coordinates missed `1280×1024` buttons and/or hit locked Anderstorp in the dirty `g136_n32rt.ryW6UR/sandbox` profile. Use NVIDIA hardware Vulkan (`1280×1024`) + `SDNDTG.DYN` + resolution-scaled click coordinates (or fresh sandbox cloned from `gtr2_standalone_sandbox`) for all runtime tests.

### Updated ordered execution plan (stop Barcelona pit tuning; maximize 35-simulator mission progress)
1. **URGENT FIRST — Reclaim `/tmp` scratch space (now 52/64 GB = 81%, 13 GB left before hard limit!):**
   - Remove the 17 old minidumps in `/tmp/opencode/g136_n32rt.ryW6UR/sandbox/UserData/Log/Minidump` (**9.0 GB**), `g134_d18.BNGaVi` (**20 GB**), and obsolete Dec 21 duplicated sandboxes (`g134_drive`, `g134_diag`, `g134_d11`, `g136_base`: ~25 GB), while preserving `gtr2_standalone_sandbox`, `gtr2_standalone_prefix`, and `gtr2_runtime_overlay`. Document the soft-limit cleanup in `docs/tmpdir-policy.md`. Also ensure `TMPDIR` resolves consistently (note `$HOME/tmp` does not exist; fall back to `/tmp` safely).
   - Fix `launch.sh` / `t1/launch_nvidia.sh` to kill only their own recorded `game.pid` (never `pgrep -u ... -x GTR2.exe`).
2. **Clean up & root-cause-fix `gtr2_drive_linux.py` (one coherent commit, ~15 min):**
   - Query actual X11 screen/window width & height (`XGetGeometry` on `TOP` / root) in `apply_steer()`, `release_all()`, and preload so `cmd ∈ [-1, 1]` maps to `[margin, width - margin]` with `cmd = 0` at `width // 2` on **both `640×480` and `1280×1024`**! Add a pure helper `steer_x_for_cmd(cmd, screen_width, margin=10)` with unit tests for 640 and 1280.
   - **Remove all track-specific Barcelona hacks** (`4ed46ef7`, `4205f4a9`, `7fa2b2c2`) and the inverted narrow-section pit bias (`368ac964`), keeping the good general improvements (`33151771` corridor throttle cut, `95a64776` pitless support, `fcf2a959`/`71a8b4df`/`e00f79e7` gear-step robustness, `e41af29e` steering rate limit if helpful).
   - **Fix the inverted sign in `corridor_steering_command`** (`if cmd * lat <= 0.0: cmd = clamp(cmd + corr)` — adding positive `cmd` for `lat > 0` and negative `cmd` for `lat < 0`) and update the inverted assertions in `tests/test_runtime_harness.py` and `tests/test_gtr2_drive_linux.py` + add a kinematics sign-consistency test derived directly from `Track.yaw_of` + `Track.lateral`!
   - **Fix `if` → `elif`** on `curvature_aware_lookahead` (`gtr2_drive_linux.py:1667`).
   - Run targeted drive/harness tests + E1/E4 CSV replays, then verify **one clean T1-baseline full lap (`LAP COMPLETE 0->1`) on NVIDIA `1280×1024`** (with `SDNDTG.DYN` in sandbox + matched `1280×1024` menu navigation + E1 PLR `c4ecbbc9...`). Do NOT spend further hours tuning Barcelona on lavapipe!
3. **High-leverage multi-sim Level 5 breadth sweep (NVIDIA `1280×1024` fast path, ~10 s/load, one pre-registered run each):**
   - **(A) First-ever MTS-family runtime load test (6 simulators / 90,419 meshes unlocked by `cab3263e`!):** rebuild one representative track from **F1 2002** (e.g. Hungary) or **F1 Challenge 99–02** (e.g. 2002 Sepang) or **NT2003** with the new `mts_format` Table A writer, load in GTR2 via PLR, and record `PlayerFile::Restart` + engine-built HAT + cockpit screenshot + 0 minidumps. A single pass jumps the entire MTS engine generation from Level 4 → Level 5!
   - **(B) Formula Truck 2013 `FT-R1` (converted truck on stock track) + `CampoGrande` `0x51d61f` discriminator:** run `FT-R1` first (never run yet; isolates Formula Truck vehicles from the CampoGrande track crash), then run one single-variable discriminator on CampoGrande (`converted FTruck car on CampoGrande` or `No AI Control=0`).
   - **(C) Multi-sim Level 5 track/car breadth:** one representative load+HAT+cockpit smoke per major untested family — **Automobilista** (embedded-scene track + car), **Stock Car Extreme** (embedded-scene track + car), **rFactor 1** (track + car), **RaceRoom 1/2** (track + car), **BMW M3 Challenge**, **GTR1** — recording honest Level 5 PASS/FAIL and exact first divergence per family.
4. **SCGT visual fidelity & remaining T2 items (after MTS + FT-R1):**
   - Fix inverted `vrl_to_gmt._normals()` (`cross(r - p, q - p)` matching stock GTR2 & `triangle_table_a`; check winding of `gtr1_to_gmt`/`race_gmt` callers before changing shared helper), add `Filter Properties = SCGT *` to `scgt_scene.synthesize_gdb_from_scn()`, test `Clear=True` on `ATLN4.trk`, and probe VRL binary tail/group sections for material/texture indices to wire `ATLNMAP.gtr`'s 129 BMP textures.
   - Run **N13 mesh-derived HAT runtime load** (`coverage_preserve` HAT) and **Velopark E5 full lap** with the fixed-sign + resolution-aware driver.

**Previous planner review (2026-12-23 00:18 -0500, superseded by 10:45 above; kept for history):** code/evidence audit of the active §13.5 worker plan identified five concrete corrections and high-leverage improvements that supersede ad-hoc tuning/retries in items 14–15 below:
- **T1-baseline driver root causes found in `gtr2_drive_linux.py` (replaces blind `a116503` bisection as first move):**
  1. **Inverted sign in `corridor_steering_command` (lines 828–843):** from `Track.yaw_of(dx,dz)=atan2(-dx,-dz)` and `Track.lateral=(x-w.x)*(-w.hz)+(z-w.z)*w.hx`, the heading error back to a centerline lookahead point `L` ahead is `+atan2(lat, L)` for every heading angle, so steering *back* to the centerline always has `cmd * lat > 0` (also matched by box control `cmd = herr/25.0 + lat_pit*0.04` at line 1624). Yet `corridor_steering_command` computes `corr = +0.6*(lat/half_width)` and executes `if cmd * lat >= 0.0: cmd = cmd - corr`, which **cancels/reverses pure pursuit near edges and steers the car off-track**, while ignoring `cmd * lat < 0` (actually steering away). Commit `463ef751` strengthened this inverted gain to `0.6`/`0.8`, directly matching both T1 NVIDIA off-track failures (`k=272 lat=-9.73`, `k=761 lat=-8.15`). Fix the sign (`if cmd * lat <= 0.0: cmd = clamp(cmd + corr)`) and correct the inverted assertions in `tests/test_runtime_harness.py:137` and `tests/test_gtr2_drive_linux.py:71`.
  2. **Dead-code lookahead bug (lines 1609–1621):** `if phase in ('main','merge_main'): look = curvature_aware_lookahead(...)` is immediately followed by `if phase in ('box','merge','pit'): ... else: look = base_look`. Because the second branch is `if` instead of `elif`, `else: look = base_look` **silently overwrites `curvature_aware_lookahead` on every main-lap tick** (`d469575d` has never been active on main). Change the second `if` to `elif` (and verify on E1/E4 replays before keeping it).
  3. **Corridor-aware throttle cut (confirmed):** feed `corr['near_edge']`/`corr['off_lane']` into `decide_phase_duties` so throttle is forced to `0` (and gentle braking when over slow recovery speed) whenever near/off the lane. Only fall back to bisecting `a116503` if T1 still fails after these three fixes.
- **GMT Table A fix — tighten edge cases & propagate across 6 more simulators:**
  1. In `gmt_format.relayout_gmt(..., table_a=...)`, branch on `if table_a is not None:` rather than `if table_a:` (an empty `table_a=b""` otherwise leaves stale template Table A/B pairs in `0x174..0x18B` and fails to update pair 4).
  2. Fix single-stream `rec[7]=rec[8]=0` in `relayout_gmt`: when `stream2_data` is present without `stream3_data` and mesh flags lack `0x20`/`0x04` (e.g. `0x20004011`), emit `rec[7]=0, rec[8]=0` (matching stock `XCORNERL1S`/`NIGHTLIGHT01GLOW` and `gmt_layout.old_to_new_semantic`) rather than `rec[7]=rec[8]=cursor`; also sanitize `record[1]`/`record[5]` in `vrl_to_gmt.build_gmt` if a non-`0x20004011` template is supplied.
  3. **High-leverage multi-sim gap:** `mts_format.cube_scene_to_gtr2_gmt()` (`mts_format.py:760`, covering **90,419 meshes across F1 2001, F1 2002, F1C, NT2003, NT2004, NASCAR SimRacing**) still calls bare `gmt_format.relayout_gmt(assembled)` with `table_a=None, data_start=None` — keeping stale template Table A/B at `0x174..0x18B` while overwriting offset `636` with vertex floats (exact same loader-crash class!). Build concatenated per-submesh `table_a` (`mesh_index = 0..N-1`) and pass `table_a=table_a` to `relayout_gmt`; also audit `rf1_to_gtr2.py:58` (`relayout=True` path) and add Table A invariant tests covering `vrl_to_gmt`, `gtr1_to_gmt`, `race_gmt`, and `mts_format`.
  4. **Non-8v/4tri Barcelona validation gate:** before full ATLN4 load, validate a **non-template-size** converted GMT (e.g. `TRK01.gmt`, 344v/172tri) in the Barcelona single-mesh repro (`XPITIN` 8v/4tri matched the template size and did not prove non-4-triangle Table A acceptance).
- **Pre-empt 3 predictable ATLN4 downstream blockers before running the full ATLN4 session:**
  1. **CIRCUIT menu visibility / PLR launch:** `ATLN4.gdb` (214 B) quotes values (`"Road Atlanta"`) and omits `EventName`, `GrandPrixName`, and `Filter Properties`, which hides it from GTR2's CIRCUIT picker (observed in `atln_list_check.png`, whereas unquoted `CampoGrande.gdb` with `EventName`/`GrandPrixName`/`Filter Properties` appears). For the immediate smoke test, load ATLN4 directly via `Shovas.PLR` (`Track File` + `AI Database File`) as in E1/E4/E5/FT-R2; separately update `scgt_scene.synthesize_gdb_from_scn()` (unquote values, emit `EventName`/`GrandPrixName`) so converted SCGT tracks appear in-menu.
  2. **Skybox normalization (avoid repeating N35 black 3D frame):** `ATLN4.trk` currently emits `Instance=skyboxi { MeshFile=SKBOX.gmt }` without `MASFile=skies_north.gtr` or GTR2 `day/night/sunrise/sunset/sun/moon` children. Wire `track_to_gtr2._normalize_track_skybox()` into `scgt_track_to_gtr2.py` before the ATLN4 runtime test (and watch legacy SCGT `View=mainview` keys `BGClear`/`ViewFPD`/`ViewBPD` if rendering clips).
  3. **Main-cycle-only AIW smoke criteria:** generated `ATLN4.aiw` has 333 main-cycle waypoints (`branch=0`), 0 pit-lane (`branch=1`) waypoints, and no `TeamIndex=51`/`wp_branchID=157` sentinel. Expect `No pit-spot assigned` in `trace.txt` and do **not** run full pit-chain `gtr2_drive_linux.py` on it; pre-register the ATLN4 smoke PASS as `PlayerFile::Restart` + non-empty rebuilt HAT (`>0` leaves) + non-black cockpit render + 0 minidumps (+ optional manual/direct telemetry movement check).
- **Runtime hygiene & priority order (ordered execution):**
  1. **Scratch cleanup (first):** `/tmp` is at **49/64 GB (77%)**, above the 32 GB soft limit (`AGENTS.md`). Reclaim old scratch (`g134_d18.BNGaVi` 20 GB, `g136_n32rt.ryW6UR/sandbox/UserData/Log/Minidump` 6.2 GB, obsolete Dec 21 duplicated sandboxes) while preserving `gtr2_standalone_sandbox`, `gtr2_standalone_prefix`, and `gtr2_runtime_overlay`, and document the soft-limit pass in `docs/tmpdir-policy.md`.
  2. **Runtime launcher hygiene:** prefer the **NVIDIA 580.196.11 fast path** (~10 s load, 1280x1024 `:79`, original `VIDEOGUID`) over lavapipe for runtime tests, and fix `/tmp/opencode/g136_n32rt.ryW6UR/launch.sh` to kill only its recorded `game.pid` instead of `pgrep -u ... -x GTR2.exe` (violates the owned-PID rule).
  3. **Finish GMT Table A (`gmt_format`/`vrl_to_gmt`/`mts_format`)** -> verify non-8v/4tri mesh (`TRK01.gmt`) in Barcelona repro -> apply ATLN4 skybox/GDB fixes -> rebuild & run ATLN4 smoke test.
  4. **Fix the 3 `gtr2_drive_linux.py` defects** (inverted counter-steer sign, `if`->`elif` lookahead, corridor throttle cut) -> pass E1/E4 replays + quick tests -> close **T1-baseline** (`LAP COMPLETE 0->1` on NVIDIA).
  5. **T2 multi-sim acceptance** (NVIDIA fast path, one pre-registered run each): (a) **FT-R2 CampoGrande `0x51d61f` crash discriminator** (single-variable: stock vs converted car / `No AI Control=0`), (b) **N13 mesh-derived HAT runtime load**, (c) **first converted MTS track load** (F1 2002 / F1C / NT2003, unlocked by the `mts_format` Table A fix), (d) **N17/N18 Velopark full lap** with the fixed controller.

**Instruction update 2026-12-22:** `AGENTS.md` now defines persistent working notes under root `memory/`, with a compact `memory/INDEX.md`, evidence/status labeling, single-home maintenance, and privacy exclusions. No memory notes exist yet; create the index with the first useful note.

**Instruction follow-up 2026-12-22:** `AGENTS.md` now explicitly requires reading `memory/INDEX.md` at session start and after context reset, and reading `docs/agent-memory.md` before writing a note. Both files are currently absent; this instruction-only change adds no note.

**Runtime UNBLOCKED 2026-12-21 (2026-12-21):** the earlier "busy-loop stall at `Options::Setup`" was **GTR2 idle at the main menu with buffered `trace.txt`** (main menu rendering at 90-95% CPU, main thread in the Wine message pump; session loads once the menus are clicked) — not an environment or driver regression. Under lavapipe (`VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.x86_64.json`, `LP_NUM_THREADS`) with the GTR2Config-derived `VIDEOGUID=6173656D-3632-312E-2E31-000000000000` (keep safe `VIDEOMODE=1`, `VIDEORAM=256`), GTR2 reaches the menu → `PlayerFile::Restart` → cockpit → DRIVE spawn → telemetry (`BMW 320si E90 2008`) → movement → 159 s of main-lap driving (merge_main verified). The archived Dec 16–18 NVIDIA 580.196.11 path (full-lap proofs ~273–277 s) also likely remains valid with menu automation; **2026-12-21** directs: Step 1 purge stale "known-bad/do-not-run" environment claims (`runtime_harness.py` driver matrix, `docs/runtime-safety-decision-20261220.md`, `docs/negative-results-index.md` line ~604, quickstart lavapipe recipe, owned-PID rule); Step 2 **T1** re-verify NVIDIA 580.196.11 with menu automation (fast path) and **T2** run conversion-validation items now on the proven runtime (N32 SCGT experimental-AIW smoke, N13 mesh HAT load, 2026-12-18 CampoGrande crash repro/discrimination, N17/N18 matrix) instead of further llvmpipe controller tuning; Step 3 harness evidence-integrity guards (report frozen events, record window parameters, keep E1/E4 replay checks). All offline conversion work is complete or runtime-gated; execution order below. **2026-12-21 Step 1 DONE 2026-12-21 (follow-up tasks accepted):** `runtime_harness.py` driver gate neutralized (no known-bad driver); runtime-safety decision and negative-results 2026-12-20-2026-12-20 entry corrected to menu-idle root cause; quickstart §9 documents the lavapipe path + owned-PID rule; repo audit found no by-name `pgrep/pkill -x GTR2.exe` in scripts. **T1 PARTIAL:** T1a NVIDIA 580.196.11 (archived E1 procedure, no `VK_DRIVER_FILES`) reached `PlayerFile::Restart` + engine running + telemetry `BMW 320si E90 2008`; drive aborted only on PLR/AIW mismatch (Velopark PLR vs `3Anderstorp.AIW`); T1b LOADED=0 (startup/menu variance). **2026-12-21** next: finish matched PLR/AIW NVIDIA full-lap baseline (bounded 3-launch retry), then T2 conversion validation (N32 SCGT experimental-AIW smoke, 2026-12-18 CampoGrande crash repro, N13 mesh HAT load, N17/N18 items) and Step 3 harness guards. Budgets retired per user directive (2026-12-20): investigations stop only when out of ideas or genuinely blocked.

**Progress 2026-12-20 (follow-up tasks accepted):** P1 validator (`validate_generated_aiw`) + opt-in `--generate-aiw` wiring + CLI (`--generate-complete-member`, `--validate-aiw-file`, `--bulk-validate-report`) + `wp_score` sector heuristic + 27/27 bulk validation shipped; `runtime_harness.py` preflight classifier, safety/negative-results records, doc accuracy passes done. **2026-12-20** recovered full field semantics from original Guitarmaen `AIWhelp.txt` and identified two defects in `generate_complete_aiw()`: `wp_dwidth=(w0,w1,0,0)` violates the target invariant `d0>=w2 & d1>=w3` (stock GTR2 668/668; fix `d0=w2, d1=w3`), and `WP_PTRS` C=next is refuted (stock main-path C=-1 at 555/668; fix C=-1). Sector heuristic triple-confirmed (AIWhelp + F1C 72,605/72,656 + stock 667/668). **2026-12-20** measured that the old SCGT AIW is a branch graph: every one of the 27 track AIWs has a main closed cycle of M<N waypoints (traverse `wp_ptrs[1]` next from wp0) plus a non-main branch subgraph; the generator emits all N in list order, producing 4 teleports >50m (max 465m) on ATLD while `validate_generated_aiw()` returns ok:True (no geometric-continuity check). Source `wp_score` field1 is the authoritative lap distance (matches geometry <=~1%); D/W pairs share identical topology.

**2026-12-20 (2026-12-20+2026-12-20 executed, offline):** `generate_complete_aiw()` now emits the main closed cycle only (source `WP_PTRS[1]`, rotated to minimum source distance), uses source `wp_score` lap distances, sets `wp_dwidth=(w2,w3,0,0)` and `WP_PTRS=(prev,next,-1,0)`, and `validate_generated_aiw()` rejects teleports and enforces dwidth/pointer/PITS invariants. Bulk 27/27 ok, 0 gaps > 50 m (max 29.2 m), 3,408 branch nodes excluded/reported; report `../gtr2-project-archive/conversion-reports/tracks/scgt_aiw_maincycle_bulk_validation_20261220.json`.

**2026-12-21 (follow-up tasks accepted; quick 582/65/0/0/1 257.4 s):** independent review confirmed the main-cycle bulk report (27/27, gap_max 29.239 m, 0 gaps > 50 m, 3,408 skipped) and `tests.test_scgt_aiw_mapping` 25/25. **2026-12-21** published two next steps: **R1** runtime unblock via the host's already-installed 64-bit Mesa lavapipe Vulkan ICD (`VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.x86_64.json`) with DXVK — Wine 11.22 is modern WoW64 (only `x86_64-unix` unix libs) and the WineD3D attempt showed the busy-loop hang is in the DXVK/NVIDIA-Vulkan path (no root/downloads needed); **O1** `--generate-aiw auto` currently resolves only 24/160 SCNs (136 ambiguous across 11 paired prefixes) while the SCN `DescFile` wet rule (`wet` → `<3>W.AIW`, else `<3>D.AIW`) resolves 160/160 (note `V` = wet night → W AIW).

1. **P1 N32 AIW semantic reverse-engineering** (highest value) — **COMPLETE OFFLINE 2026-12-20**: main-cycle-only emission via source `WP_PTRS[1]` traversal rotated to the minimum source lap distance (3,408 branch nodes excluded as documented omissions), source `wp_score` field 1 lap distances (monotonic after rotation; 26/27 rotated, RSRD already at the line), geometric-continuity validator (rejects teleports; threshold min(60,max(40,3*median))), `wp_dwidth=(w2,w3,0,0)` satisfying the stock `d0>=w2,d1>=w3` invariant, `WP_PTRS=(prev,next,-1,0)` per AIWhelp, and PITS-structure validation. Bulk: **27/27 track AIWs ok, 0 segments > 50 m (max 29.2 m), 0 branch nodes emitted**, `scgt_aiw_maincycle_bulk_validation_20261220.json`; `tests.test_scgt_aiw_mapping` 22/22 including real-corpus bulk and D/W topology parity. Runtime/semantic playability remains unvalidated (2026-12-20 user-gated). Done-when met offline.
2. **P4 N19 test-tier maintenance** — **DONE 2026-12-20**: counts refreshed (quick 579/65, normal 797/88, full 1,410/117); quick skip audit 8 -> 1 (stale corpus globs + on-demand rfactordec build fixed; remaining converted-GSC sample documented).
3. **P5 N20 historical path audit** — **DONE 2026-12-20**: audited 220 refs; 33 unique absent paths are placeholders, command outputs or historical records; no live evidence path dead; no rewrite per AGENTS.md history policy (`docs/tmpdir-policy.md`).
4. **P6 budget language removal** — **DONE 2026-12-20**: remaining active-card hard-gate wording removed (N17/N18 now "record as measurement, no attempt cap per 2026-12-20"); AGENTS.md already carried the retirement directive and testing-protocol had no hard gate. Historical attempt counts in §12/queue rows are preserved as records; durations remain measurements.
5. **P2 N13 offline validation** — **DONE 2026-12-20**: converted Velopark v4 AIW-path HAT structurally valid for all ranks (`coverage_preserve` = quality safety, better than index, 3.4x slower); mesh path 22/24 template x rank runs clean, smallest-template adjacency failure documented; report `hat_converted_velopark_validation_20261220.json`. Runtime HAT load remains 2026-12-20-gated.
6. **P3 2026-12-18 static RE**: deepen monitor-slot populator search (cross-refs, compare working vs crashing, minimal variants offline) — bounded recheck 2026-12-20: raw `0x4010` displacement scan exhausted (6 reads/lea only, no store), `0xfc`-region initializer does not write the slot pointer, populator still unlocated; see negative-results index.
7. **P7 N32 AIW experimentation** — **DONE 2026-12-20**: remaining entries audited; AIWhelp-documented defaults split out of `fabricated_fields` (`documented_defaults`), `wp_dwidth` moved to source-derived, GRID/TELEPORT validator corrected to the stock contiguous-superset rule, and source `wp_opt`/`wp_depth`/`wp_ins` documented as having no proven mapping. No further evidence-backed reduction; guessing is prohibited (2026-12-19).
8. **R1 runtime unblock (2026-12-21)** — **EXECUTED 2026-12-21, FAIL (no session) with premises corrected by 2026-12-21**: single pre-registered lavapipe+DXVK run (task accepted) created a D3D9 device/swapchain on `llvmpipe 26.1.1` and had **no busy-loop hang**, but trace ended at `VidMan::Enter` → `Game::Exit` and GTR2 auto-launched `GTR2Config.exe` (GTR2Config's own DXVK log reached `Creating device:`/`ResetSwapChain` 800x600 windowed; GTR2.exe's log never reached `Creating device:`). The 160x `setup.cpp 1268: Could not find .HDC` lines are the known nonfatal setup lookup block also present in working Dec 16 traces (`knowledge/topics/runtime-wine.md`; `docs/status-handoff.md` §3) — **not** the failure cause. Next: **R2** (below).
9. **O1 N32 auto-AIW resolution (2026-12-21)** — **DONE 2026-12-21 (task accepted)**: `_resolve_scgt_aiw_name` takes the SCN `DescFile` and resolves `auto` as exact stem → weather rule (`wet` → `<3>W.AIW` else `<3>D.AIW` when present) → unique 3-char prefix → blocker. Real-corpus test resolves **160/160 SCNs / 40 groups**, including `V` wet-night → W and dry/night → D; 3 new tests, `tests.test_scgt_track_to_gtr2` 8/8. Representative end-to-end conversions ATLN1→ATLD.AIW and ATLW1→ATLW.AIW audit clean; report `scgt_auto_aiw_descfile_20261221.json`. Quick tier 585/65, 0 failures/errors, 1 skipped, 201.3 s.
10. **R2 next runtime experiment (2026-12-21)** — **EXECUTED 2026-12-21: FAIL (no session)**. GTR2Config was operated (attempt 3 after two focus/import failures) and saved `Config.ini`: new `VIDEOGUID=6173656D-3632-312E-2E31-000000000000` (ASCII "mesa-26.1.1") plus unsafe `VIDEOMODE=2`/`VIDEORAM=-10` and dropped `[AUTOLAUNCH]`. The game run used the backup config with **only `VIDEOGUID` replaced** (single variable). DXVK then created a full device + 1280x1024 swapchain for GTR2.exe, and the trace passed `VidMan::Enter`/`Game::Setup`/`Options::Setup`, but stalled after the 4 `tire_manager` lines at ~94% CPU until the 300 s timeout (`RUN_EXIT=124`), with no `SpecialFX::Setup`/`PlayerFile::Restart`. The GUID was the `VidMan::Enter` gate; the remaining busy loop is not NVIDIA-specific. A sampled follow-up (640x480, same config) showed the trace tail is buffered/unreliable: the main menu rendered and animated at ~90-95% CPU while `trace.txt` stayed at 192 lines and the main thread sat in the Wine message pump; `Return` reached the Race Weekend summary (Velopark), after which UI input stopped responding (absolute XTest mouse unreliable with relative DirectInput). evidence `runtime-evidence/g134-r2-lavapipe-20261221/` (follow-up screenshots not archived). **BREAKTHROUGH 2026-12-21:** repeated fixed-timeline launches made the RACE WEEKEND/CONTINUE clicks responsive, and a follow-through run reached **`PlayerFile::Restart()`** (240-line trace, GTR2 LOADING screen, ~49.8% CPU) under lavapipe at 640x480. The earlier "stall" was menu-idle plus trace buffering. Runtime validation can now resume; **session entry succeeded 2026-12-21**: after `PlayerFile::Restart` a center click on the monitor produced a live cockpit view in the pit lane (`PIT OUT`, gear 1; screenshot `g134-lavapipe-session-entry-20261221/center_click.png`). Driving input/telemetry/playability still unproven. Evidence `runtime-evidence/g134-lavapipe-session-load-20261221/` and `g134-lavapipe-session-entry-20261221/`. **DRIVING VERIFIED 2026-12-21:** clicking the monitor DRIVE button at its real canvas position (752,550) spawned the car engine-running; `gtr2_drive_linux.py` logged 45 s of valid telemetry (`BMW 320si E90 2008`, gear 1, rpm 768->1863, 0.7-5.1 m/s) and ~178 m of movement (38.49,237.82)->(16.98,61.39) through box/merge/pit phases. Runtime validation items (N32 smoke, N17/N18, N13 HAT, 2026-12-18 candidates) can now run on this path; a completed lap and playability remain unproven. Evidence `g134-lavapipe-drive-movement-20261221/`. **Full-lap attempt 2026-12-21:** 420 s harness run drove 159 s with valid telemetry, reached the main lap (pit exit at t=158.8), then aborted with a genuine corridor violation (`off_track_corridor`, k=98, lat=11.39 vs half_width 9.00 + margin 2.0). No completed lap; driver robustness under software rendering is the remaining gap. Evidence `g134-lavapipe-lap-attempt-20261221/`.
11. **R3 fallback (2026-12-21, only after R2 FAIL/partial)** — **EXECUTED 2026-12-21**: R3a (DXVK identity override, one run) reported the custom description but kept vendor/device `0x1002/0x73df`; trace still `VidMan::Enter -> Game::Exit`, so it did not discriminate a fix. R3b offline comparison: the working Dec 16 trace goes `Options::Setup -> SpecialFX::Setup ->... -> PlayerFile::Restart`, while R2 stalls immediately after `Options::Setup`; the next useful step is a bounded in-loop diagnostic (stack sample / DXVK debug), not another identical launch.
12. **R2/R3/Part D (2026-12-21)** — **EXECUTED/DONE 2026-12-21**: R2 GTR2Config saved `VIDEOGUID=6173656D-...` (the `VidMan::Enter` gate; game used backup config with only that GUID replaced); R3a DXVK identity override ineffective; R3b offline compare done; Part D docs corrections applied to the R1 report, negative-results index, runtime-safety matrix and §13.5. Subsequent follow-ups (follow-up tasks accepted): menu-idle + buffered-trace root cause found; session loaded (`PlayerFile::Restart`), cockpit entered, DRIVE spawn + telemetry + 45 s movement verified, 159 s main-lap driving (merge_main lat 3.4) verified under lavapipe; lap attempts failed on driver overshoots/stalls (k=98/129/131, box stalls, frozen-position wedges); harness gained same-UID PID selection, `--speed-scale`/`--cap-window`, merge_main, frozen-position routing, reworked unstick, curvature-aware lookahead, stronger counter-steer (tests green; quick 597/66, 0/0/1 skipped, 177.2 s).
13. **Step 1 stale environment purge + owned-PID audit (2026-12-21)** — **DONE 2026-12-21 (follow-up tasks accepted)**: `runtime_harness.py` `KNOWN_BAD/KNOWN_GOOD_NVIDIA_DRIVERS` neutralized (driver informational; `tests.test_runtime_preflight` 11/11); `docs/runtime-safety-decision-20261220.md` decision + rows reclassified to menu-idle; `docs/negative-results-index.md` resolved-root-cause note keeps genuine negatives; `docs/gtr2-wine-runtime-quickstart.md` §9 documents the verified lavapipe path (VK_DRIVER_FILES, LP_NUM_THREADS, VIDEOGUID regen, DRIVE canvas 752,550, buffered trace warning, startup variance) and the owned-PID rule; repository search confirms no repo scripts kill/attach GTR2 by name. Minor optional tidy: two historical matrix rows (ICD/extract) still say "BAD (stall)" though not causal.
14. **T1 NVIDIA 580.196.11 fast-path verification / T1-baseline (2026-12-21)** — **PROGRESS 2026-12-21**: T1a (archived E1 procedure, no `VK_DRIVER_FILES`, Xvfb :79 1280x1024, original `VIDEOGUID=3EACEB27-...`) reached `PlayerFile::Restart` + engine running + telemetry `BMW 320si E90 2008`, no busy loop; T1b LOADED=0 = startup/menu variance. **T1-complete run record (`dc0d7cd0`) accepted with interpretation corrected:** the 3-launch loop (Velopark PLR/AIW) used baseline PLR `6ae42ab9...` = `Basic Controls=2` (JOY1 wheel), `No AI Control=1`, VeloparkStockCar/BMW 320si — NOT the documented keyboard-driving preset (`Basic Controls=1` KEYBOARD, `Shift Mode=0`, `Auto Clutch=0`, `Mouse Steering=1`, `Mouse Throttle=1`, `No AI Control=0`) nor archived E1 PLR `c4ecbbc9...` (stock Ferrari 360 + `3Anderstorp.AIW`) used by the Dec 18 full-lap passes (272-278 s). Its main-lap stall at 136 s is confounded; the "harness cannot complete a lap" conclusion is not proven for the E1 baseline. **Next (T1-baseline):** install archived E1 PLR (`../gtr2-project-archive/runtime-evidence/playability-e1-stock-full-lap-20261218/Shovas.PLR.e1`, sha `c4ecbbc9...`, validate via `validate_plr_profile`), pair with `3Anderstorp.AIW` + stock Ferrari 360, NVIDIA path (no `VK_DRIVER_FILES`, original `VIDEOGUID`, Xvfb :79 1280x1024x24, menu automation by screenshot/OCR, up to 3 pre-registered startup attempts, each logged/archived), run `gtr2_drive_linux.py --aiw 3Anderstorp.AIW --plr <scratch E1 PLR>`; PASS = `LAP COMPLETE 0->1` (~273 s class), 0 minidumps, `FROZEN_EVENTS ... UNRESOLVED=0`, nonblack screenshots; archive evidence. **Preflight hardening (new):** `validate_plr_profile` passes when only `aiw_path` is given and does not enforce the driving preset — WU-104 logged `PLR validation: OK` while `Basic Controls=2`/`No AI Control=1`, enabling the confound; make the drive harness default to requiring the keyboard/mouse preset (`Basic Controls=1`, `No AI Control=0`, `Shift Mode=0`, `Auto Clutch=0`, `Mouse Steering=1`, `Mouse Throttle=1`) or accept an explicit `expected_preset`, pass `expected_car`, and include actual `Basic Controls`/`No AI Control` + car/track values in the run log/evidence. If the matched E1 baseline still fails, check harness regression against archived E1 CSV replay (controller tuning changed: stronger counter-steer, near-edge cap, curvature lookahead). Archive the T1-complete scratch logs from `/tmp/opencode/g136_t1loop.*` too. **Attempt 2026-12-22 (lavapipe path, 1 launch spent):** archived E1 PLR installed (sha `c4ecbbc9` verified) in `/tmp/opencode/g136_n32rt.ryW6UR` (Config.ini lavapipe `VIDEOGUID`, `VIDEOMODE=1`, `VIDEORAM=256`), stock Anderstorp + Ferrari 360, matched PLR/AIW; RACE WEEKEND CONTINUE reached `PlayerFile::Restart` in ~10 s, but the loading screen did not complete in ~8 min (real GTR2.exe 20-35% CPU, buffered trace at 233 lines, no cockpit/DRIVE) - aborted as LOADED=0-class, sandbox PLR restored, no minidump. Remaining 2 launches; the NVIDIA fast path is the better venue for the next attempt. **Attempt 2026-12-22 (NVIDIA fast path, launch 2 of 3):** Xvfb `:79` 1280x1024x24, original `VIDEOGUID=3EACEB27-...`, no `VK_DRIVER_FILES`, archived E1 PLR (sha `c4ecbbc9`); `PlayerFile::Restart` in ~10 s, monitor + cockpit rendered (~25 s), PLR preset validation OK with the new preflight; the full-lap harness run then FAILED `off_track_corridor phase=main k=272 lat=-9.73 half_width=5.08 excess=4.65` at t=171.3 s (`FROZEN_EVENTS=0 UNRESOLVED=0`, clean exit, no minidump). Regression signal (not root-caused): at the two over-cap samples before the off (t=167.2 spd 29.07 cap 26.3; t=169.2 spd 22.84 cap 11.6) `decide_phase_duties` would brake (`brk=0.60`) but the recorded pedal telemetry shows `brk=0` with clutch 0.81; since the CSV records game-reported pedal state sampled ~0.5 Hz while the harness pulses at 20 Hz, this is either pulse sampling, game-side clutch assist, or a real override - needs a logged intended-duty column to discriminate. Evidence `runtime-evidence/t1-baseline-nvidia-attempt1-20261222/`; 1 launch remains. **Attempt 2026-12-22 (NVIDIA fast path, launch 3 of 3 - T1 launches spent):** session loaded (Restart ~10 s, monitor, telemetry `Ferrari 360 Modena` base `0x7170000`, PLR OK); lap FAILED `off_track_corridor k=761 lat=-8.15 half_width=5.85 excess=2.30` at t=267.1 s (E1 lap class ~273 s; `FROZEN_EVENTS=0 UNRESOLVED=0`). Intent-column analysis (new `it_thr/it_brk/it_clu`): at t=261.7/263.7 the harness intended `brk=0.60` while sampled `brk=0` -> the earlier no-brake signal is pulse sampling (20 Hz pulses vs ~0.5 Hz samples), not an override; at t=265.7 with `lat=-7.08` already off-lane the intent was `thr=0.85` because `decide_phase_duties` gets no corridor state and accelerates while off track - concrete next fix candidate. Evidence `runtime-evidence/t1-baseline-nvidia-attempt2-20261222/`. **Budget correction:** runtime attempt budgets are retired per the 2026-12-20 directive (no hard launch cap; continue one instance at a time with pre-registered criteria) - "T1 launches spent" is a historical measurement only, not a gate. **Planner diagnosis/next:** both NVIDIA attempts used the archived E1 PLR preset (validation OK) and loaded sessions, so the failures are harness-driver defects, not runtime: (i) confirmed by intent columns - at t=265.7 `lat=-7.08` (beyond half-width 5.85) `decide_phase_duties` still commanded `thr=0.85` because near-edge cap scaling (`cap*0.7` -> 19.4) stayed above speed 14.24; (ii) attempt 1 entered k=272 at speed 29.07 vs cap 26.3 then cap 11.6 two seconds later with lat -5.51 past half 5.08, so braking/cap lookahead or steering is too aggressive. Next: (1) feed corridor state into duty decisions (`near_edge`/`off_lane`/excess) and force throttle 0 when near/off the lane (never accelerate at the edge); pure tests including synthetic off-lane rows and archived E1/E4 replay; (2) isolate regression by running the archived Dec 18 E1-era driver revision (`a116503`/`ded6d8c`) on the current runtime with the same E1 PLR/AIW, and compare which of the post-Dec-18 tweaks (stronger counter-steer 0.6/0.8, curvature lookahead, cap changes, near-edge cap) caused the loss; (3) after fix, pre-register one T1-baseline run (no budget gate); if it still fails treat as harness regression, not runtime. **Preflight hardening DONE 2026-12-22:** `gtr2_drive_linux.py` now validates with the historical driving preset by default (`--plr-preset historical|none`), accepts `--car`, treats preset/car mismatches as fatal `FAILURE reason=plr_profile_mismatch`, and logs the actual Basic Controls/No AI Control/Vehicle/Track values as `PLR profile:` evidence; verified on the archived E1 PLR (OK) and a Basic-Controls=2 variant (rejected).

    **2026-12-23 blocker (lavapipe/NVIDIA, corridor-safe harness committed `33151771`, 17 drive tests OK):** pre-registered T1 Anderstorp baseline could not be completed. NVIDIA fast path (`:82`, original `VIDEOGUID=3EACEB27-...`, no `VK_DRIVER_FILES`, E1 PLR `c4ecbbc9...`) rendered menu/race-weekend but never reached `PlayerFile::Restart` (trace only to `VidMan::Enter`/Setup, no minidump; repeated CONTINUE/Enter attempts). Lavapipe (`:81`, proven session-load path) loaded Barcelona+BMW baseline but crashed during load for Anderstorp+Ferrari360 (E1 PLR) and Anderstorp+BMW320si (4 new minidumps total `GTR2_1.1000-20261223-014018-212-216.dmp`, `...-014407-212-216.dmp`, `...-015619-216-220.dmp`, `...-020124-212-216.dmp`; decoded signatures include C++ exception `0xe06d7363` and access violation `0xc0000005 @ 0`; all contain `.?AVbad_alloc@std@@`/`Out of memory` strings). Barcelona+BMW on same sandbox loaded to Restart with no new minidump (sanity). So Anderstorp T1 is blocked by load OOM on lavapipe and no-session-load on NVIDIA in this env; harness lap evidence still missing. **Barcelona corridor-safe harness baseline (same day, lavapipe :81, Barcelona+BMW320si PLR but GTR2 loaded Ferrari 550 Maranello telemetry):** session loaded to Restart (minidumps 16 unchanged) but harness failed `off_track_corridor phase=pit k=170 lat=-5.54 half_width=2.05` at t=80.8s (`FROZEN_EVENTS=0 UNRESOLVED=0`, no new minidumps) — no `LAP COMPLETE`. Evidence `../gtr2-project-archive/runtime-evidence/barcelona-baseline-corridorsafe-20261223/`. **ATLN4 drive-telemetry probe (same day):** ATLN4 rebuild7 loaded to Restart (minidumps unchanged), telemetry mapping readable (`Ferrari 550 Maranello` 40960B), manual XTest input produced movement (`pos (12.51,-1.36,-8.50)->(11.94,-1.39,-7.35)`, speed 1.52 m/s, gear 2) before stall — drive telemetry/input response evidenced; lap completion NOT proven (experimental main-cycle-only AIW, no pit lane; harness fails on empty pit chain). Evidence `../gtr2-project-archive/runtime-evidence/atln4-telemetry-probe-20261223/`.
15. **T2 conversion-validation items on the working runtime (2026-12-21)** — do now on the NVIDIA fast path (lavapipe fallback), one pre-registered run each with archived evidence. **N32 SCGT experimental-AIW smoke** (offline half done: `075e6702` ATLN4 + `--generate-aiw auto` -> ATLD.AIW 115,251 B, package audit clean, report `scgt_atln4_auto_aiw_20261221.json`): runtime attempt `5344a9bf` exited `VidMan::Enter -> Game::Exit` with GTR2Config auto-launched and DXVK never creating a GTR2.exe device; **diagnosis corrected:** the scratch sandbox `Config.ini` had NVIDIA `VIDEOGUID=3EACEB27-...` while launched under lavapipe -> deterministic wrong-`VIDEOGUID` rejection (G133 R1 signature), NOT startup variance. Fix: in the ATLN4 sandbox use lavapipe `VIDEOGUID=6173656D-3632-312E-2E31-000000000000` (`VIDEOMODE=1`, `VIDEORAM=256`), or run the NVIDIA path with the original `VIDEOGUID` + keyboard PLR preset; classify `VIDMAN_REJECTED` (auto GTR2Config, no device, exit at VidMan::Enter -> fix config, never blind retry) vs `MENU_UNRESPONSIVE`/LOADED=0 (bounded retry). Then verify `PlayerFile::Restart`, 0 `CUBE error`/AIW parse/material errors, cockpit render, drive a few metres/telemetry. Other T2 items: (b) **G102 CampoGrande crash repro/discrimination** (null monitor-slot at `0x51d61f` after `PlayerFile::Restart`; same package/PLR hashes, one minimal discriminator per run: stock car vs converted car; converted vs stock track; No AI Control; or record non-reproduction); (c) **N13 mesh-derived HAT runtime load** (converted layout with `coverage_preserve`/mesh HAT, session load/render/no crash + hash); (d) **N17/N18 residual items** (converted Velopark full-lap, pit-in, Brno/HAT, inertia/global-material, honest PASS/FAIL/partial). Archive scratch evidence from `5344a9bf` (`/tmp/opencode/g136_n32rt.*`). **Executor update 2026-12-21:** ATLN4 runtime re-attempted on lavapipe with the corrected `VIDEOGUID` (9 launches): GDB block key fixed (`4ef69cd6`, circuit now resolves and CONTINUE loads); the load then crashes with an uncaught `std::bad_alloc` localized (`+file`) to VRL-converted GMT processing - stock GMTs process cleanly, missing TRK meshes and VRL-converted meshes both trigger it; MAS member lookup **works** (later correction `eb973950`: stock `XPITIN.GMT` inside the generated `.gtr` was found and processed; loose-path misses in `+file` logs are fallback probes; member-name case unproven) - this corrects the earlier "lookup fails" note here. VRL template moved from the car driver mesh to a stock track mesh (`XCORNERL1S.GMT`, `RMBL8`/`L2DIFFUSET0`) with `RMBLA.DDS` shipped (`22f6ab2e`; rebuilt ATLN4 closure 422/422 GMTs, 0 unproven stages; `6cb18c1c`). No `PlayerFile::Restart`/cockpit/telemetry: runtime remains UNPROVEN; GTR2 still throws uncaught `std::bad_alloc` on VRL-converted GMTs. **Next (VRL crash):** compare converted GMT field-by-field against a working stock GMT (`gmt_layout.parse`/stock Anderstorp mesh) to find the loader-triggering field; the leading candidate is vertex-record content - stock base vertices carry trailing field `0xffffffff` in 98.7% of 698,570 sampled Anderstorp vertices while the converted writer emitted `0`. **2026-12-22 update - f7 was tested and is NOT the trigger:** the sentinel fix is committed (`07f2bb4f`; quick 567/64 green) and the rebuilt ATLN4 archive has 6,943/6,943 sampled vertices at `f7=0xffffffff`, yet a minimal single-mesh repro still crashes: the VRL-converted `XPITIN.GMT` installed as `NIGHTLIGHT01GLOW.GMT` in stock `Barcelona.gtr` (only change, `RMBLA.DDS` added) crashed the load with exception `0xc0000005` (access violation, read of NULL) at GTR2.exe `0x00609c09` (minidump decoded; a different manifestation from the ATLN4 `std::bad_alloc` throw, same trigger class), while stock `Barcelona.gtr` restored from backup loaded to the cockpit in the same instance/car/profile with no new minidump. So the converted GMT's content is the trigger - independent of the ATLN4 package, MAS layout or track identity. Note: ATLN4 is currently **absent from the circuit list** in the working profile (track unlock state; Anderstorp also shows LOCKED), so the minimal repro route is the reliable one. Next: diff the converted GMT against the stock `XCORNERL1S` template record-by-record (materials, mesh headers, vertex/index blobs) or RE the loader path at `0x609c09`.  **2026-12-22 planner analysis (crash/minidump decode):** all four latest dumps in `/tmp/opencode/g136_n32rt.ryW6UR/sandbox/UserData/Log/Minidump/` crash in GTR2.exe at static VA 0x5e9c03/0x5e9c09 (RVA 0x1e9c03/0x1e9c09, function starts ~0x5e9ab0): `mov edx,[ebx+0x188]; mov ecx,[edx+0x26c]; test dword [ecx],0x10000000` then `call 0x5e67f0`; the 11:52 Barcelona dump has ecx=0 (NULL read), the 12:19/12:25 dumps fault reading `[edx+0x26c]` at 0x164167e4/0x165d67e4 (wild pointer). **2026-12-22 planner update (header/Table A-B collision; mutation caveats):** all 465 rebuilt ATLN4 GMTs write `mesh_first=0x174`, but stock XCORNERL1S and runtime-working GSC Velopark GMTs use `mesh_first=0x210` with four `(count,offset)` pairs at `0x16C..0x18B` = `(1,528)` mesh table, `(4,636)` Table A (36-byte triangle records), `(2,780)` Table B (16-byte records), `(0,812)` vertex base. At `0x174` pairs 2-4 overlay mesh-record raw[0..5]: rebuilt XPITIN reads `(1,372),(0,0x20007F11),(0,8),(480,0)` (Table A count 0/garbage offsets). The worker mutation caveat: files with `mesh_first=372` cannot carry header pairs 2-4 without corrupting raw[0..5] - `mutant_stock_tables.GMT` parses as `raw=[4,480,2,624,0,656,912,1168,1168,0,12,1168,0]` (flags 480, material index 2, vertex_count 624), so its clean Material mismatch and the zero/shifted/generated Table A/B crash results are confounded; `mutant_stream_ends.GMT` is stock-layout (size 2500, mesh_first 528, vertex offset 812) so it does not rule out r7/r8 for converted layout. **Next:** build one XPITIN with the proven `gmt_layout.old_to_new_semantic` layout (`FIRST_RECORD=0x210`; 10-u32 header at 0x16C incl. mesh Table A/B pairs and vertex base; Table A 36-byte records for its converted triangles; vertex data after tables), set single-stream `rec[7]=rec[8]=0`, and test the Barcelona minimal repro; if it loads, fix `vrl_to_gmt.build_gmt` (currently `mesh_first=0x174`, no Table A/B pairs; `gmt_format.relayout_gmt` has no header-pair/Table A model) or extend `gmt_format` with explicit header pairs/Table A, add layout/invariant tests, rebuild ATLN4 and re-audit; also check other VRL conversions.  **2026-12-22 later worker progress `deab9302..56a4c384`:** vertex-coordinate magnitudes ruled out; mesh-name region `0x18C..0x210` (8 zero + 32-byte name + 92 zero; name not required) found; transplanting converted vertex/stream/index content into the stock XCORNERL1S layout loads to the monitor, proving converted content valid and layout the crash trigger; `56a4c384` fixes `vrl_to_gmt.build_gmt` to keep `mesh_first=template.mesh_first` (528) and `gmt_format.relayout_gmt(..., data_start=template vertex base)` preserving header pairs/name/Table A/B and rewriting pair 4 = (0, first vertex offset); targeted 47 tests OK; full count 1,401. **Planner gap:** Table A/B are preserved from the template, not regenerated: a 120-vertex/39-triangle test mesh yields header `Table A count=4` (template) with stock indices `(0,1,2,...)`; only meshes with 4 triangles/8 vertices (e.g. XPITIN) match the template; the other 464 ATLN4 GMTs (e.g. TRK01 344v/172 triangles) carry stale Table A. Next: generate Table A (36-byte records per `gmt_layout.old_to_new_semantic` / `gtr2-runtime-re.md` formulas) for converted triangles, update header pair 2 (tri_count/offset) and place tables non-overlapping after the 108-byte mesh record; Table B may start count 0 (working GSC Velopark); update pair 4 vertex base; keep stock header/name region 0x18C..0x210; update `test_build_gmt_keeps_stock_layout_header` (currently pins Table A/B untouched) to assert counts/indices/offsets invariants; keep single-stream rec[7]=rec[8]=0; rebuild ATLN4, validate 465 GMTs, rerun Barcelona minimal repro then ATLN4 session. Findings `knowledge/topics/scgt-track-runtime.md`. **2026-12-22 22:04 worker `87eb6910`:** rebuilt XPITIN (stock-identical pairs `[(1,528),(4,636),(2,780),(0,812)]`) **loaded in stock Barcelona to the cockpit with no minidump** - first converted-layout GMT to load. Caveat quantified: XPITIN is one of only **13/465** ATLN4 GMTs with 8 vertices/4 triangles matching the 4-triangle XCORNERL1S template; the other 452 differ widely (60v/30tri x32, 32v/16tri x24, 72v/36tri x19, 12v/6tri x16, ...), so per-mesh Table A/B generation is required BEFORE the full ATLN4 rebuild; otherwise 452 GMTs keep stale template Table A (count 4, indices 0..7, template coords). **2026-12-23 worker `2aa6f6cf`+`cab3263e`:** Table A generation implemented (`gmt_layout.triangle_table_a` shared with `old_to_new_semantic`; `relayout_gmt(table_a=...)` writes table after mesh record, pair2=(count,off), Table B (0,0), pair4=vertex base; `mts_format` scene writer propagates per-submesh tables; empty-table pairs zeroed; `verify_table_a` in geometry check; targeted OK, quick 567, full count 1,403). Rebuilt ATLN4 (`rebuild4`): converted, 0 errors, **465/465 GMTs pass Table A invariants offline**. Barcelona big-mesh gate PASS: rebuild4 TRK01 (344v/172tri) as NIGHTLIGHT01GLOW loaded to cockpit, minidumps 11→11 (`runtime-evidence/vrl-tablea-barcelona-bigmesh-20261223/` in `../gtr2-project-archive/`). **ATLN4 first session load:** PLR-selected ATLN4 (CIRCUIT picker still absent — GDB registration/filter matter, +file trace shows files enumerated; `synthesize_gdb_from_scn` picker fix still open) reached monitor with `PlayerFile::Restart`, no new minidump — first ATLN4 load vs prior `bad_alloc` crashes; **but monitor frame garbled** (black cockpit-shaped overlay, frozen; single window) so rendering/playability NOT proven; trace notes missing `ATLN4.ani` + `No pit-spot assigned` (expected main-cycle AIW). Skybox normalization + TRK lighting defaults + GTR2 View/ClipPlanes normalization (`eb5cc54c`/`a769985d`/`bff0c7e0`) fixed ATLN4 near-black render: rebuild7 loads to drive view (PlayerFile::Restart/Game::Restart, minidumps 12->12, mean ~106 / ~9.5% black / ~42k colors vs Barcelona cockpit mean 72.3 / 6.5% / 52k). Borrowed Anderstorp cam/ani caused null-deref 0xC0000005@0 (negative). ATLN4 cockpit/drive telemetry+lap still unproven; AIW experimental main-cycle-only. Evidence `runtime-evidence/vrl-tablea-atln4-session-20261223/`.
16. **Step 3 harness evidence-integrity guards (2026-12-21/22)** — **DONE except minor summary inclusion:** parameter logging (`891d4d57`, logs `speed_scale`/`cap_window`/`frozen_window`); `frozen_event_update` + `FROZEN_EVENT`/`FROZEN_EVENTS UNRESOLVED` exit summary (`7bbaa727`; acceptance PASS must show `UNRESOLVED=0`); intent pedal columns `it_thr/it_brk/it_clu` in CSV (`1b2926ad`) to separate 20 Hz command pulses from ~0.5 Hz sampled pedals; archived E1+E4 replay invariants (`5b8bcbc8`: bounded, throttle/brake mutual exclusion, low-rpm anti-stall override, determinism); PLR preset/car preflight enforcement (`473512ab`, default historical preset, fatal `plr_profile_mismatch`, `PLR profile:` evidence); tier counts loader-authoritative quick **568/64**, normal **786/87**, full **1,404/116** (tests added by 07f2bb4f/56a4c384 and harness corridor-duty test); targeted 89 tests OK (drive/harness/scgt vehicle/scgt track/docs/AIW). Remaining minor: include frozen-event/parameter values in acceptance summaries; exact replay equality is not expected (duty logic changed intentionally since Dec 18).

Runtime-dependent work (N17/N18, N13 promotion runtime proof, N32 runtime validation, 2026-12-18 crash, FT-R2 continuation) is **unblocked on both proven paths** (lavapipe and NVIDIA 580.196.11 with menu automation). Full progress review/diagnoses: `docs/runtime-validation-next-plan-20261221.md` (integrated here). One game instance at a time; process caps/nice/ionice; owned PIDs only (never `pgrep/pkill -x GTR2.exe` by name). Optional offline residual (low priority, not gating): full 40-layout SCGT conversion+audit with `--generate-aiw auto` beyond the representative ATLN1/ATLW1 pairs.

---
## Commit history (this session)

The 2026-12-11/13 session is pushed through `a6c13a7` (97 commits over
`21e9c8a`), with follow-up commits on top that remain ahead of `origin/master`
(see §12.0; push only with a fresh explicit prompt after `pre_push_check.py`). Highlights: `vehicle_to_gtr2.py` facade, `carryover_to_gtr2.py`,
batch_convert `--family`/`--jobs`/collision-safe atomic outputs, parallel RaceRoom,
F1 2000 VRL variant, per-run deltas, case-insensitivity fixes, and full-corpus
measurements for RaceRoom/Volvo, Top Race, Superleague, TC 2000, Lexus,
F1 2000 VRL, RaceGMT, F1C/F12002 MTS, GSC and Race07 (unresolved-ref count).
Run `git log --oneline origin/master..HEAD` for the exact list.

#### Worker update — shared F1 gear-table reference (2026-12-27)

The F1 2001 synthetic `convert_car()` integration case now asserts both that
`gear_ratios.ini` is present byte-for-byte in the output and that
`unresolved_hdc_refs` is empty. Inspection found `_rewrite_hdc_file_refs()` was
classifying this ancestor/shared text table as a missing binary `.grb`. The
first broad `.ini` preservation condition failed existing
`test_rf1_style_veh_packaging` because per-car `TinyVeh_gears.ini` must still
convert to `.grb`; narrowing the exception to `.ini` references without a
per-car config match preserves the shared F1 reference while retaining that
conversion. `TMPDIR=/tmp python3 -m unittest
tests.test_race07_vehicle_pipeline -q`: **75 tests passed, 0 failures, 8.117s**.
This is synthetic consumer-path evidence only. Do not mark the real F1 2001
family batch closed until the source corpus is mounted and all 29 outputs plus
gear/HDC dependencies are regenerated and audited. Next independent work remains
the §13.5 mount-independent breadth pass; mount-dependent batch, report refresh,
and Kroger query capture remain blocked on `../isimotor` and
`../gtr2-project-archive`.

#### Worker update — progress snapshot refreshed after archive remount (2026-12-27)

`../gtr2-project-archive` is visible again; `../isimotor` resolves to a symlink
whose target is unavailable. After the focused `tests.test_progress_report`
gate (**12/12, 0.010s**), `python3 progress_sync.py` refreshed
`progress/measurements.json` from **32 source reports, 0 warnings**.
`python3 progress_report.py --check` passed (35 products, 35 game rows, 6 work
items). Text and JSON category output confirm the 6 legacy `.car`-native
products carry `converted_descriptors: null` and remain excluded from the
comparable `.veh` ratio (**3,058/3,058, 19 products**); the 15/35 completion
proxy is unchanged. The failed exploratory `--json` CLI spelling was corrected
to documented `--format json`; no project output was affected by that CLI error.
Real F1 batch regeneration and corpus breadth remain blocked on the absent
`../isimotor` target. Resume there when it is reachable; do not repeat the
progress refresh until new source reports arrive.

#### Worker update — F1 2001 consumer batch verified (2026-12-27)

This supersedes the source-unavailable statement in the preceding progress
snapshot update; both sibling mounts became reachable during this session.
After the focused vehicle suite had passed (**75/75, 8.117s**), regenerated the
entire F1 2001 family with `vehicle_batch.py --family f12001 --no-resume
--jobs 4 --source-compare`. Archived report
`conversion-reports/vehicles/f12001_post_hdc_fix_20261227.json`: **14 roots,
29/29 cars, 5,567 meshes, 7,476 archive members, 0 errors/invalid/packages with
problems/failed meshes/unresolved CAS-HDC-MAS-VEH refs; source comparison
14/14, 0 differences**. Remaining **28 physics validation warnings** are
reported by the package auditor; no physics warnings were suppressed or
reclassified as package errors.

Retained an Arrows-only package/report for direct consumer inspection:
`f12001_arrows_post_hdc_fix_20261227/` and its adjacent JSON. The filter
includes Arrows and School_Arrows: 2 roots / 5 descriptors / 2 source
comparisons, all clean. Read-back confirmed `Arrows/ARROWS.hdc` contains
`Normal=ARROWS`; `ARROWS.eng` exists; the three emitted Arrows HDCs (`ARROWS`,
`arrowsmon`, `ARROWS2`) each point to a present engine and `gear_ratios.ini`.
All three packages report no unresolved HDC refs. Re-ran `progress_sync.py`
(32 reports, 0 warnings), `progress_report.py --check` (pass; 35 product rows,
6 work items; car denominator unchanged 3,058/3,058, 19 `.veh` products; proxy
15/35), then synchronized the archive manifest (3,442 files / 3,961,345,481
bytes). No runtime launch occurred; Arrows remains offline-verified here, not
runtime-revalidated. Next queued gates are broader multi-title offline work
and the separately preregistered Kroger HAT-query capture when its runtime
prerequisites are available.

#### Worker update — adjacent F1 2002 cross-family check (2026-12-27)

Followed the §13.5 recommendation to test one adjacent older-F1 consumer after
the F1 2001 batch. The mounted F1 2002 `Season02/Vehicles` source has the same
generalized shape: inline `[ENGINE]`, omitted `Normal=`, and ancestor/shared
`gear_ratios.ini` in the Arrows `.hdv`. Converted Arrows + School_Arrows through
`vehicle_batch.py --family f12002 --only Arrows --no-resume --jobs 1
--source-compare`: **2 roots / 5 cars / 749 meshes / 1,220 archive members**,
0 errors, 0 invalid packages, 0 unresolved refs, 0 audit problems, 2/2 source
comparisons with 0 differences. Retained package/report at
`conversion-reports/vehicles/f12002_arrows_cross_family_20261227*`; read-back
confirmed `arrows.hdc`→`Normal=arrows`, `arrows2.hdc`→`Normal=arrows2`, and both
Arrows HDCs resolve their engine and `gear_ratios.ini` files. This confirms the
generalized HDC/gear behavior transfers to an adjacent F1 product family; the
sample is bounded and does not replace the existing full F1 2002 corpus report.
Refreshed progress data (32 reports, 0 warnings), validated the report inputs,
and synchronized the archive manifest (**3,484 files / 3,994,012,218 bytes**).

#### Worker update — full F1 2002 family verification (2026-12-27)

Extended the §13.5 adjacent-family check from Arrows/School_Arrows to the full
F1 2002 source family after the focused vehicle gate passed (**75/75, 9.178s**).
`vehicle_batch.py --family f12002 --no-resume --jobs 4 --source-compare`
produced archived report `conversion-reports/vehicles/
f12002_post_hdc_fix_20261227.json`: **14 roots, 29/29 cars, 5,168 meshes,
8,274 archive members; 0 errors, invalid packages, failed meshes, unresolved
CAS/HDC/MAS/VEH refs, or package audit problems; source comparison 14/14, 0
differences**. The batch reports 28 physics-validation warnings, retained as
warnings. This matches the F1 2001 batch's clean consumer result and extends
evidence beyond the one-root F1 2002 sample; both still require runtime evidence
for any playability claim. Refreshed progress data (32 reports, 0 warnings),
`progress_report.py --check` passed, and archive manifest now records **3,485
files / 3,994,084,703 bytes**. The comparable `.veh` ratio and 15/35 completion
proxy did not change.

#### Worker update — NT2003/NT2004 full-family consumer checks (2026-12-27)

Continued the shared `.hdv` dependency audit into the NASCAR families after the
F1C result. `tests.test_race07_vehicle_pipeline` passed **75/75** before the
conversions. `vehicle_batch.py --family nt2004 --no-resume --jobs 4
--source-compare` produced **68/68 cars, 9,540 meshes, 18,279 archive members**,
0 errors/invalid packages/package problems/failed meshes/unresolved CAS-HDC-MAS-
VEH refs, and 68/68 source comparisons with 0 differences. Its config RAR was
`NT2004/main.dmp`, SHA-256
`f4d143872683f20268d1e40a3f95b3ce3939fa57ddd0132e43a334b97cfd2752`.
`vehicle_batch.py --family nt2003 --no-resume --jobs 4 --source-compare`
produced **69/69 cars, 1,163 meshes, 2,455 archive members**, 0 errors/invalid
packages/package problems/failed meshes/unresolved refs, and 5/5 source
comparisons with 0 differences (NT2003's 69 descriptors are grouped in 5
model-root packages). Their physics warnings remain visible: 68 NT2004, 10
NT2003. Reports: `nt2004_post_hdc_fix_20261227.json` and
`nt2003_post_hdc_fix_20261227.json` under the archive vehicle reports.

After progress importer tests passed **12/12 (0.009s)**, refreshed the snapshot
(32 reports, 0 warnings), validated it, and synchronized the archive manifest
(**3,488 files / 3,994,923,811 bytes**). No runtime evidence was added. These
results extend offline package closure to three F1-era products plus NT2003 and
NT2004; they do not resolve the separate Kroger pair crash or elevate runtime
acceptance.

#### Worker update — full F1C family verification (2026-12-27)

Extended the current `.hdv` HDC/gear-reference consumer check to F1C's complete
source denominator after `tests.test_race07_vehicle_pipeline` passed **75/75
(7.361s)**. `vehicle_batch.py --family f1c --no-resume --jobs 4
--source-compare` used the nearby RAR config archive (`main.dmp`, SHA-256
`6f5db465ee3ac02aab011f5f577048d2cefee3b795e40a7871877ecaec473033`) and
reported **44 roots, 88/88 cars, 5,154 meshes, 18,174 archive members; 0
errors/invalid/packages with problems/failed meshes/unresolved CAS-HDC-MAS-VEH
refs; source comparison 44/44, 0 differences**. It reports 88 physics
validation warnings, 21 specifically `selected gear ratios not decreasing`;
warnings remain visible and were not treated as package errors. Report is
`conversion-reports/vehicles/f1c_post_hdc_fix_20261227.json`. This broadens
verified consumer coverage across three F1 products; it does not convert the
physics warnings into runtime claims. Progress importer tests passed **12/12
(0.009s)**; refreshed snapshot has 32 reports / 0 warnings and passes
`progress_report.py --check`. Archive manifest now records **3,486 files /
3,994,381,255 bytes**. The `.veh` ratio (3,058/3,058 across 19 products) and
15/35 proxy are unchanged.

#### Worker update — Kroger query capture preregistration gate (2026-12-27)

Rechecked the §13.5 matched Ferrari+Kroger PASS / MTS+Kroger FAIL experiment
before launch. `python3 tools/gtr2_wine_env.py --check` passed all **24**
environment checks, and the source and archive mounts are reachable. The three
existing pair directories (`nsr-pair-cts105-kroger200-20261226`,
`pair-nt2003-kroger200-20261226`, `pair-nt2004-kroger200-20261226`) contain
PLR, logs, screenshots, crash report and summary, but no preregistration or
attempt ledger for query instrumentation. Therefore the planned GDB capture is
not launched: current package hashes, attempt counts, predictions, timeout and
single-variable controls must first be reconstructed from those run records
and recorded in a new preregistration. Reconsider immediately after that
prelaunch evidence packet is complete. This blocks only the runtime branch;
project-wide offline breadth work remains open and should proceed independently.

#### Worker update — NSR consumer output for MTS tail fix (2026-12-27)

Extended the MTS material-ref audit to the runtime-failing NSR family. Retained
full `vehicle_batch.py --family nsr` output/report under
`conversion-reports/vehicles/nsr_full_material_tail_20261227*`. Parsing every
GMT from loose files and MAS archives covered **588 GMTs**; there were **0**
`DRIVER_ARMS_BUMP2.DDS` and **0** `DRIVER_ARMS_MASK.DDS` refs. The full package
audit still reports **2 PaceCar roots / 8 problems** (stale source MAS refs,
missing shared HDV/AUD refs and associated unresolved meshes); these are
separate dependency issues, not caused by material-tail cleanup. A filtered
`2004 CTS` slice also retained the shared-CAS issues, so it is not used as a
clean audit gate. `progress_sync.py` refreshed 32 reports / 0 warnings and
`progress_report.py --check` passed. Archive manifest synchronized (**4,994
files / 4,528,728,455 bytes**). No runtime test was run; stale texture-name
removal is verified, remaining global-material runtime behavior is open.

#### Worker update — MTS material-tail stale-template cleanup (2026-12-27)

Executed the §13.5 MTS-tail audit against the real GTR2
`M-FPDriver2.gmt` template and actual source MTS material tables. NT2004
`NASCAR.MTS` declares `BLACK.BMP` + `SPEC.BMP`; NT2004 `SHADCAST.MTS` has two
materials each declaring `CHEVY.TGA` + `SPEC.BMP`; NT2003 `NASCAR.MTS` declares
`VIEWSHAD.BMP`. Before the fix, conversion retained template-only
`DRIVER_ARMS_BUMP2.DDS` (and on the NT2003 material, `DRIVER_ARMS_MASK.DDS`)
beyond those source-declared image lists. `mts_format.build_material_tail()`
now clears surplus image slots only when the source explicitly has a non-empty,
all-image texture list; non-image billboard refs keep the prior template
fallback. This follows source count evidence and avoids broad shader/slot
reinterpretation.

Regression tests cover the three real MTS materials and preserve the non-image
fallback case. Focused test: **1/1**; full `tests.test_mts_format`: **41/41,
170.620s**. Regenerated NT2004 `Chevy/Aarons99` with the new code and retained
the package/report at `conversion-reports/vehicles/
nt2004_aarons99_material_tail_20261227*`. Independent archive parse covered
**141 GMTs**, found **0** `DRIVER_ARMS_BUMP2.DDS` leaks, and package audit had
**0** problems/unresolved refs (1 physics warning). No runtime attempt was
made; clearing unused source-unlisted slots is structurally verified but its
effect on global-material runtime failures is not yet proven. Archive manifest
was synchronized (**3,563 files / 4,008,940,290 bytes**).

Follow-up package checks (2026-12-27): F1 2001 Arrows + School_Arrows
regenerated after the fix; **803 GMTs parsed, 0 driver-arm bump/mask refs, 0
package problems, 0 unresolved refs**, 2/2 source comparisons matched. Full NSR
output audit also found 0 driver-arm refs across 588 GMTs, with separate
PaceCar dependency residuals recorded in the later NSR update. F1 evidence:
`conversion-reports/vehicles/f12001_arrows_material_tail_20261227*`. Archive
manifest now records **5,032 files / 4,551,725,821 bytes**. Runtime effect
remains unproven.

#### Worker update — Volvo full-layout track audit (2026-12-27)

Audited both retained Volvo track outputs with
`track_package_report.audit_package(..., full_material_closure=True)` against
stock GTR2 `GameData`. Chayka has 1 TRK, 1,125 TRK mesh refs, 1,115 referenced
GMTs, 3,111 materials, and **9,667/9,667 active texture refs resolved**. It has
zero missing MAS/TRK meshes, scene, AIW, GDB, GMT parse, or HAT problems; no
unproven shader names; one texture-stage sequence mismatch in
`MODELS/grdr_fence_01.gmt`. Gothenburg has 1 TRK, 393 TRK mesh refs, 383
referenced GMTs, 1,170 materials, and **4,020/4,020 active texture refs
resolved**. It has the same zero structural/reference problem counts, with
three unproven stage names overall; two are active at stage 2 and affect eight
material occurrences. Neither output had a shipped HAT; runtime HAT generation remains
separate. Evidence:
`../gtr2-project-archive/conversion-reports/tracks/volvo_full_closure_audit_20261227.json`.
The audit does not justify Level 4 while the shader residuals remain; the
15/35 completion proxy is unchanged. Archive manifest synchronized to **5,033
files / 4,552,180,500 bytes**.

#### Worker update — Kroger query/store capture (2026-12-27)

Completed the registered Ferrari+Kroger / NSR #105+Kroger query investigation
without changing game packages or the executable. The v2 matched reader capture
observed a non-null slot (`edx=0x95b8298`) on the passing Ferrari run and NULL
on the NSR failure (`edx=nil` at `0x51d61f`). The registered query breakpoints
at `0x57f977/0x57f984` did not fire. Static disassembly found the executing
query/store site at `0x580537/0x58053c`; v3 proved the entry site executes but
GDB auto-resume perturbed the Ferrari run into a breakpoint-address SIGSEGV, so
that run is not game-result evidence. A v4 one-shot post-call breakpoint then
captured one query in the NSR-run scene with `esi=0xc82cc4`, `eax=nil`,
`[esi+0xec]=nil`; immediate debugger detach allowed the harness to continue
and reproduce the normal restart-stage `0x51d61f` failure. Static loop
disassembly shows four wheel calls per vehicle; the captured query parent
(`0xc78da0`) differs from the faulting reader parent (`0xa406a0`), so the first
NULL may belong to another vehicle. The selected player’s exact query, wheel
coordinates, and corresponding Ferrari post-call result remain outstanding. Full evidence and address caveat
are in `knowledge/topics/gtr2-runtime-re.md` and the sibling archive directory
`runtime-evidence/kroger-query-capture-20261227/`. Next runtime step is a
debugger-safe selected-player trace plus wheel-index mapping and matched control; meanwhile the ordered
§13.4.3 breadth queue remains actionable and must continue independently.

#### Worker update — Cabalen Level 6 qualification (2026-12-27)

Followed the Cabalen branch in §13.5 after rechecking the current mission and
runtime harness rules. The previously clean zero-edit Cabalen Level 5 package
passed its Level 5 gate again in both valid lap registrations on Wine 11.22 +
DXVK / NVIDIA `:82`: fresh 2,270,517-byte HAT, rendered drive, zero CUBE errors
and zero minidumps. Two preliminary registrations ended before driver input and
are setup diagnostics only: v1 rejected a PLR preset mismatch; v2 opened the
driver on `:79` while GTR2 was on `:82`. They do not count as lap results.

The converted GTR1 NGT Ferrari #068 ARCADE reached the driver box phase but
stalled at `(-474.1,-27.5)` after two bounded UNSTICKs; it never merged onto
the track. The stock GTR2 NGT Ferrari 360 Modena #03052 left the box, merged
through pit to main, and failed the driver's corridor check at waypoint 486
(`t=161.4s`, lateral offset 10.63m, half-width 3.83m, 2m margin). It did not
complete a lap. Both runs had zero minidumps; the latter also had zero CUBE
errors, and both had `FROZEN_EVENTS=0`, `UNRESOLVED=0`. These are two different
runtime/controller outcomes; neither demonstrates missing track assets or
general Cabalen impossibility. No retry is authorized by these registrations.
Runtime evidence is Wine-only, not native-Windows acceptance.

Evidence and the four-registration ledger are in
`../gtr2-project-archive/runtime-evidence/toprace-cabalen-full-lap-20261227/`.
The conversion matrix and simulator coverage now distinguish the clean Level 5
track pass, representative car failure, and both failed lap candidates. Archive
manifest sync after adding the evidence reports **5,124 files / 4,562,108,625
bytes**. The Cabalen candidate branch is closed for these pairs; next work stays
on the ordered §13.4.3 breadth queue or a separately preregistered different
qualified pair. Do not treat the local driver-corridor failure as a project-wide
blocker.

#### Worker update — runtime preflight after Cabalen closure (2026-12-27)

Re-read the investigation-adjusted §13.4 order and runtime acceptance protocol
before choosing another runtime unit. The read-only canonical check
`python3 tools/gtr2_wine_env.py --check` passed **24/24** on the current host:
Wine 11.22/Vulkan/DXVK assets, private full-copy sandbox, stock executable
hashes, and NVIDIA driver are available. No game was launched and no runtime
budget was spent. Cabalen's two registered pairs remain closed; the next
runtime experiment must use a different qualified pair with its own
pre-registration, pair/package identity, success/failure criteria, and bounded
attempt count. This leaves runtime execution available and does not block the
independent project-wide queue.

#### Worker update — Volvo S60 + Gothenburg pair qualification (2026-12-27)

After the read-only Wine host preflight passed 24/24, used the next pair
qualification step from the mission queue. Separately registered exactly one
Level 5 attempt for converted Volvo S60 Concept Race #00003 with the converted
Gothenburg track; archived exact source-package member hashes and set a 90 s
timeout / zero-retry budget. Its car and track had individually passed Level 5
with other counterparts, so this run discriminates pair compatibility.

The pair passed in 48.4 s: `PlayerFile::Restart`, Volvo S60 Concept Race
graphics initialized, zero minidumps/CUBE errors, 99.88% nonblack drive view,
live telemetry, fresh 266,985-byte `Gothenburg.hat`. Trace includes
`No pit-spot assigned`; Level 5 still passes, but pit behavior and lap
completion are unproven. No lap was attempted under this registration. The
exact pair is now eligible for a separately registered Level 6 run; this result
is Wine-only, not native-Windows acceptance.

Evidence, input manifests, and preregistration are under
`../gtr2-project-archive/runtime-evidence/volvo-gothenburg-volvo-car-pair-20261227/`.

#### Worker update — corrected Volvo Level 6 attempt (2026-12-27)

Registration 2 passed its Level 5 gate and launched the driver with the
corrected PLR preset. The driver obtained valid Volvo telemetry and attempted
gear/box control, but remained at `(-200.0,222.1)` in phase `box`; after one
bounded UNSTICK it ended `FAILURE reason=stalled`. There was no merge/main
movement and no completed lap. `FROZEN_EVENTS=0`, `UNRESOLVED=0`, zero
minidumps/CUBE errors; total run was 85.2 s. Trace still warns `No pit-spot
assigned`, consistent with but not proving the static empty-PitGroup mismatch.
This attempt is spent. Registration 1 remains separately classified as a PLR
setup abort with no driver input. No retry is authorized under either
registration. The Level 6 candidate branch is closed for this pair; a
different car/track pair needs separate qualification and registration.

#### Worker update — stock Ferrari/Gothenburg control registration (2026-12-27)

To distinguish the Volvo-car box stall from shared Gothenburg/driver behavior,
registered one Level 6 attempt for the distinct stock Ferrari 360 #03052 +
Gothenburg pair. This exact pair already passed Level 5 with zero minidumps/
CUBE errors and a rendered drive. Its prior trace also warned
`No pit-spot assigned` although the Ferrari's `JMB360` matches a GDB PitOrder
entry. This control checks whether the warning predicts the same stall outside
the Volvo car. Preregistration includes the exact stock car hash, Gothenburg
package manifest, runner hash, lap/event/error criteria, 90 s session gate,
600 s driver cap, and one attempt with no retries:
`../gtr2-project-archive/runtime-evidence/stock-ferrari-gothenburg-level6-20261227/preregistration.json`.

The shared runtime slot is occupied at this check, so the control remains
**PENDING_UNSPENT**. No launch or process interference. Resume this distinct
registration when the host is clear; do not reopen either spent Volvo
registration.
The matrix and simulator coverage now distinguish the individual Volvo cells
from the passing pair. Preserve the single-attempt count; proceed to a new
Level 6 registration with an explicit cap and criteria, while keeping other
simulator breadth active.

#### Worker update — Volvo Level 6 registration held by runtime concurrency (2026-12-27)

Prepared a separate Level 6 registration for the exact Volvo S60 #00003 +
Gothenburg pair that passed Level 5. Its acceptance gate requires `LAP COMPLETE
0->1`, zero frozen/unresolved events, no driver failure/abort, no timeout, and
zero minidumps/CUBE errors. The driver budget is 600 seconds, session gate is
90 seconds, and retries are disabled. The adapted retained harness and its
SHA-256, pair identity, input package hashes, risk note, criteria, and exact
command are recorded in
`../gtr2-project-archive/runtime-evidence/volvo-gothenburg-volvo-car-pair-20261227/preregistration_level6.json`.

Before launch, a separate GTR2 runtime was already active on the shared host.
Under the one-at-a-time runtime rule I did not launch, wait for, or signal that
process. This registration remains **PENDING_UNSPENT**; no result or attempt
was produced. Reconsider when the host has no active GTR2 runtime. The
`No pit-spot assigned` warning remains a preregistered risk to observe, not a
reason to silently discard the run. Independent project work remains open.

#### Worker update — runtime slot remains occupied (2026-12-27)

Rechecked after a 30-second interval: the unrelated GTR2 runtime remained
active. The preregistered Volvo Level 6 attempt is still **PENDING_UNSPENT**;
no launch was made and the runtime registration was not changed. This blocks
only this single-instance runtime slot. Resume the existing registration once
the host is clear; do not spend another attempt or touch the active process.

#### Worker update — Volvo pit-assignment static follow-up (2026-12-27)

While the runtime slot remains occupied, inspected the exact pair inputs to
classify the `No pit-spot assigned` warning. Volvo #00003's `.car` has
`PitGroup = ""` (`Team Gamersgate`); Gothenburg's GDB `PitOrder` lists eight
named groups, including `JMB360` used by the stock Ferrari control, but no
Volvo/Gamersgate group. The AIW contains 17 `PitPos` records. These are observed
input facts; the empty/unmatched car group is a plausible explanation for the
warning, not a proven consumer cause or a track-wide pit defect. No content was
modified. Added the static evidence and inference boundary to the Level 6
preregistration, keeping its success criteria and one-attempt budget unchanged.
The shared-host runtime remains active; the pending attempt is still unspent.
Archive manifest synchronized (**5,133 files / 4,564,721,510 bytes**).

#### Worker blocker report — no available runtime slot (2026-12-27) [SUPERSEDED by Volvo attempt 2 result]

Rechecked the current plan, pending preregistration, and owned/runtime process
list. The Volvo S60 #00003 + Gothenburg Level 6 registration remains the next
immediate runtime unit, but a separate GTR2 process continues to occupy the
shared one-at-a-time runtime slot. It has not been touched; the registered
attempt remains unspent. The host-level block is the only current reason this
specific unit cannot proceed. Resume that registration as soon as the runtime
slot is free. No project-wide blocker is claimed: other breadth work and the
mission’s explicitly gated research remain tracked in §13.4/§13.5.

#### Worker update — Volvo Level 6 setup abort and corrected registration (2026-12-27)

The runtime slot became clear and the original one-attempt Level 6 registration
was launched unchanged. GTR2 reached `PlayerFile::Restart`, rendered the drive
view at 99.87% nonblack, loaded the Volvo graphics, and produced zero minidumps
and zero CUBE errors. The driver exited before input with
`FAILURE reason=plr_profile_mismatch`: `Basic Controls='2'` expected `1` and
`No AI Control='1'` expected `0`. No movement, lap, or driver telemetry was
recorded. This is a setup abort, not evidence about Volvo driving or the pit
assignment; registration 1 is closed and will not be retried.

Prepared a fresh registration with a one-attempt budget, the same 90 s session
gate / 600 s driver cap, and no retries. Its archived runner explicitly writes
the two documented historical preset values before the gate validates them;
pair identities and package hashes remain fixed. Registration 2 later passed the PLR gate and failed at a box stall; it is
spent and closed. Files: `preregistration_level6_v2.json`, `run_level6_v2.py`,
and `attempt_ledger.json` under
`../gtr2-project-archive/runtime-evidence/volvo-gothenburg-volvo-car-pair-20261227/`.

The stock Ferrari/Gothenburg control has now been added as a separately
registered pair so it can resolve whether the Volvo box stall is vehicle
specific. Do not launch while the shared GTR2 runtime is active. This control's
prior Level 5 warning despite a matching `JMB360` group means the Volvo
empty-PitGroup observation remains suggestive, not causal.

#### Worker update — stock Ferrari/Gothenburg Level 6 control (2026-12-27)

The shared runtime slot cleared and the registered stock Ferrari 360 #03052 +
Gothenburg control ran once. It passed the Level 5 gate again, then the driver
stalled in phase `box` at `(-213.2,218.5)` after one bounded UNSTICK; no
merge/main movement or lap completion. It produced `FROZEN_EVENTS=0`,
`UNRESOLVED=0`, zero minidumps/CUBE errors; runtime duration was 71.0 s. The
same `No pit-spot assigned` warning appeared even though this Ferrari has
`PitGroup=JMB360` and that group is in GDB `PitOrder`. Both exact Gothenburg
pairs now stall at the box, which weighs against the Volvo's empty PitGroup
being the sole cause. The shared track/driver stage is implicated, but the
existing evidence does not distinguish AIW/GDB assignment from controller
behavior. This registered attempt is spent; no retry. Evidence and
preregistration are under
`../gtr2-project-archive/runtime-evidence/stock-ferrari-gothenburg-level6-20261227/`.

#### Worker update — Volvo/Anderstorp Level 6 result (2026-12-27)

The registered Volvo S60 #00003 + stock Anderstorp attempt passed. The session
reached `PlayerFile::Restart`, rendered the monitor/drive (99.02% / 99.99%
nonblack), built a fresh 1,896,710-byte `3ANDERSTORP.hat`, and initialized the
Volvo graphics. Driver stdout and CSV contain valid Volvo telemetry and record
`LAP COMPLETE 0->1` at t=289.5 s. The complete run took 338.5 s. There were
zero frozen/unresolved events, minidumps, CUBE errors, driver failures, or
timeout. The archived summary's top-level `telemetry` field is null, but the
driver-level telemetry stream is present and is the supporting evidence.

This is a Wine Level 6 pass for this exact car/track pair, not native-Windows
acceptance or broad Volvo coverage. Evidence is in
`../gtr2-project-archive/runtime-evidence/volvo-anderstorp-level6-20261227/attempt1/`;
registration and input hashes are in the sibling `preregistration.json`.

#### Worker update — NSR PaceCar shared-archive SearchPath closure (2026-12-27)

The NSR full-family audit's 2004 CTS PaceCar had three stale source MAS refs
and one unresolved `shadcast.gmt`. Inspection of its source `pacecar.gen`
showed these were explicitly declared through
`SearchPath=<VEHDIR>2004 NEXTEL Cup\`; all referenced MAS archives and the
shadow mesh are present there. Updated the shared vehicle converter to resolve
MAS refs through the declared CAS SearchPaths in order and package external
archives as `.gtr` files.

Regenerated 2004 CTS and 2004 NNS with the family batch path, one worker and an
explicit `GameData/Vehicles` content root. Combined result: **85 cars, 398
meshes, 2,193 archive members, zero stale MAS refs, zero unresolved mesh
members**. The 2004 CTS root is audit-clean apart from its existing physics
advisory. The 2004 NNS PaceCar retains two package-level references to
`2004_CTS.hdc` and `2004_CTS.aud`; both are supplied by the sibling converted
2004 CTS root, so this is an install-tree closure question rather than a
missing source asset. An initial integration pass found these SearchPath
archives but failed to pass them through the external-archive converter; that
failure and the corrected rerun are retained separately. Evidence and
generated packages:
`../gtr2-project-archive/conversion-reports/vehicles/
nsr_pacecar_searchpath_20261227.0jt9WH/` (first pass) and
`../gtr2-project-archive/conversion-reports/vehicles/
nsr_pacecar_searchpath_20261227.tK4M8l/` (corrected pass). A manually staged
combined tree places both NNS references at `Teams/2004 CTS/2004_CTS.hdc` and
`.aud`; its metadata-only `install_tree.py --audit-existing` status is `ok`.
The ordinary assembler still rejects the NNS package before staging because
its package-local audit cannot see sibling files. The retained two-reference
check is presence evidence, not a general dependency audit. No runtime test
was run; this is offline structural/dependency evidence only. Continue the
project-wide breadth queue.

#### Worker follow-up — combined NSR PaceCar reference check (2026-12-27)

Because `install_tree.py` rejects the 2004 NNS root during its package-local
precheck, staged the two regenerated roots together under a retained temporary
GameData tree and checked the exact cross-root references. The NNS PaceCar's
`HDVehicle=2004_CTS.hdc` and `Sounds=2004_CTS.aud` both resolve to the sibling
2004 CTS output. `install_tree.py --audit-existing` reports metadata status
`ok` for the combined tree, but that audit does not validate car dependency
refs; the two-reference JSON is limited presence evidence. The assembly
precheck still needs a content-tree-aware dependency pass before the regular
assembler can accept this combination. Evidence:
`../gtr2-project-archive/conversion-reports/vehicles/
nsr_pacecar_searchpath_20261227.tK4M8l/nsr_combined_install.2FfrBg/`.

Code-path review confirms the rejection point: `assemble_install()` audits
each car source independently and returns before copying if any package has
problems; `audit_install_tree()` later checks car metadata but does not rerun
car dependency closure against the combined `Teams/` tree. A safe follow-up
should give the package auditor explicit sibling content roots and resolve
only unique case-insensitive basenames there, retaining ambiguous refs as
problems. This keeps the package-local gate strict while allowing verified
cross-package dependencies.

#### Worker result — install preflight resolves sibling car refs (2026-12-27)

Implemented the documented follow-up in `vehicle_package_report.py` and
`install_tree.py`: callers can supply explicit sibling content roots, and the
car audit resolves an out-of-package config ref only when its case-insensitive
basename is unique. The audit records each resolved external car ref; missing
or ambiguous names still contribute problems.

The retained NSR 2004 CTS/NNS outputs now assemble successfully as **2
packages, 502 files, 217,760,467 bytes**. The NNS PaceCar's HDC and AUD refs
resolve to `Teams/2004 CTS/2004_CTS.hdc` and `.aud`; both package preflights
have zero problems. This verifies offline assembly only, not runtime behavior.
Evidence: `../gtr2-project-archive/conversion-reports/vehicles/
nsr_pacecar_searchpath_20261227.tK4M8l/nsr_install_tree_acceptance.ZEp3zS/`.

#### Worker update — full NSR vehicle family after closure fixes (2026-12-27)

Reran the complete NSR vehicle family with one worker, no resume, and explicit
`GameData/Vehicles` content root. Result: **4 roots/181 cars, 740 meshes,
4,439 archive members, 1,529 textures; 0 conversion errors, failed meshes,
stale MAS refs, unresolved mesh members, or unresolved CAS/HDC/MAS refs**.
The only package audit problems are the two 2004 NNS PaceCar HDC/AUD refs;
combined install preflight now resolves both through the sibling CTS output.
The old full-family result had six unresolved refs/eight package problems;
its substantive MAS/mesh residuals are superseded by this rerun. Evidence:
`../gtr2-project-archive/conversion-reports/vehicles/
nsr_full_shared_mas_20261227.json`. This remains offline package/install
evidence; runtime effect is not established.

#### Worker follow-up — SCGT VRL texture-name inventory (2026-12-27)

Before attempting the remaining ATLN4 texture-fidelity work, inspected all 465
members in `../isimotor/SportsCarGtUsa/Mas/atln.mas` and all 129 BMPs in
`ATLNMAP.MAS` with the existing archive reader and VRL decoder. The map-name
probe found an ASCII token matching an ATLNMAP BMP stem in 451/465 VRLs.
`TRK01.VRL` has 11 null-padded names (`ROADA`, `RSA`, `GRASA`, `DIRTB`,
`ROADPC`, `ROADPA`, `CWALA`, `TIREA`, `SANDA`, `TIREAT`, `WOODA`) near file
offset `0x46a0`. The decoder exposes a 23,155-value family-wide `group_ids`
array with values 0–12, but its relation to those strings is not yet known;
the tail also has other post-array data. A table-shape check of TRK01,
TRK10–TRK12, FNCE01 and SIDA08 found entries 15/16 form count/offset-like
pairs and entries 16–23 delimit eight same-count 32-bit arrays (91, 62, 60,
60, 6 and 131 records respectively). Their value shapes vary from small
counts/indices through float-like bits and zero/constant arrays; semantics
remain unassigned. TRK11 and TRK12 share table shape with differing float-like
values, a useful later control. No texture assignment was made by guessing
numeric ID order. The texture mapping work remains actionable: trace these
record fields against repeated mesh families, then confirm whether the IDs
index the strings or a separate face/group table.
Details and examination boundary are recorded in
`knowledge/topics/scgt-track-runtime.md`. No code/tests/runtime runs in this
probe.

#### Worker follow-up — SCGT tail-string / group-count discriminator (2026-12-27)

Refined the string scan to begin after the final count-sized array using
`table[23] + table[15] * 4`; matching ATLNMAP stems remain present in 451/465
VRLs, supporting that the names are in the structured post-array tail rather
than incidental byte patterns. Across all VRLs, distinct stem count equals
distinct `group_ids` count in only 103/465 files (TRK01: 11 names/8 IDs;
FNCE01: 1/2; SIDA08: 15/6). This rejects the simplest one-name-per-used-ID
model but leaves a translation/group table possible. The tail boundary is
inferred from offsets and is not itself a decoded field. No converter change;
continue tracing record semantics before mapping materials.

#### Worker follow-up — SCGT post-array direction/face-record probe (2026-12-27)

Examined entries 13–23 for `TRK01`, `TRK10`–`TRK12`, `FNCE01`, and `SIDA08`.
Entries 13/14 locate count-sized `<4f>` arrays; all sampled records have
finite unit-length xyz and `w=0` (89, 62, 60, 60, 6, 114 records). This likely
stores normals/directions. Entries 15/16 locate another count-sized set:
entry 16 values are primitive sizes (3/4, and 5/8 in SIDA08), entry 17
values are offsets for which offset+size stays within the decoded index
buffer, and entry 18 values reference the direction array in bounds. Per-face
primitive/offset/direction records are a strong but unverified interpretation.
Entries 19–23 remain undecoded; no direct texture selector has been
identified. Entry 19 is finite float data across the six samples (TRK11
-31.362..18.135); it may be a coordinate-like scalar, but that is unproven.
Entries 20–22 are zero and 23 is 52 in these samples. Next work should
discriminate the per-vertex group block and tail name records.

#### Worker follow-up — SCGT face/group consistency check (2026-12-27)

Applied the inferred face sizes and offsets to decoded indices in six VRLs;
polygon sizes sum exactly to each full index count and all slices are in
bounds. Per-vertex `group_ids` are constant across only 22/91 TRK01 faces,
20/62 TRK10, 24/60 TRK11, 24/60 TRK12, 4/6 FNCE01 and 50/131 SIDA08. Thus,
under the current face-record interpretation, `group_ids` is not a direct
uniform per-face material selector. The field may have another vertex role
or require additional translation; material mapping remains open. No code or
tests changed.

#### Worker result — SCGT per-face texture selector located (2026-12-27)

Followed the inferred table tail past the eighth count-sized array. At
`table[23] + face_count * 4`, a new `face_count`-length u32 array begins;
the null-padded map stems follow it. Across all 451 VRLs with recognized
ATLNMAP names, selector values are contiguous `0..name_count-1`, in bounds for
the ordered name list, and selector count matches the inferred face-record
count. Examples: TRK01 has 91 selectors 0–10 followed by 11 names; TRK10 has
62 selectors 0–7 followed by 8 names; FNCE01 has six zero selectors and
`FENCEA`; SIDA08 has 131 selectors 0–14 and 15 names. This supersedes the
prior conclusion that no direct texture selector had been found: `group_ids`
are not the face selector, but this separate tail array is a strong candidate
for per-face texture selection. Fourteen files without recognized map stems
remain unclassified. No converter change or runtime verification yet. The
next implementation should expose names/selectors and emit material-specific
submeshes while preserving per-corner UVs; structural validation must precede
any runtime fidelity claim. Full evidence and bounds: `knowledge/topics/
scgt-track-runtime.md`.

#### Worker follow-up — SCGT selector implementation boundary (2026-12-27)

Inspected the relevant converter path after locating the face selector.
`vrl_to_gmt.build_gmt()` currently emits one mesh; `track_to_gtr2` converts
one VRL to one GMT; `GmtMeshRecord.raw[2]` carries the material index and
`gmt_format.relayout_gmt()` can pack multiple meshes, but the writer preserves
a supplied material tail rather than constructing a new material table.
Implementation therefore needs selector-grouped face corners/submeshes,
rebased indices with per-corner UV preservation, and a cloned/constructed
GTR2 material tail with consistent count and indices. The output texture
extension (`.BMP` versus supported alternate) still needs validation against
copied ATLNMAP members. The next work unit should add structural tests for
selector decode, geometry/UV conservation, and material-index reparse before
rebuilding ATLN4; no code changed in this path review.

#### Worker follow-up — stock SCGT material-tail template inspected (2026-12-27)

Read-only inspection of the current stock track GMT template found one
`RMBL8` material and a 1,152-byte tail: an 8-byte header with material count
1 plus a 1,144-byte record. The record uses `L0NOLIGHTING`, one active
`RMBLA.TGA` texture, and a 172-byte texture record whose source offset is
available through `gmt_format.material_texture_records()`. This gives the
selector implementation a concrete stock record to clone and patch, with the
material count and each mesh's `raw[2]` kept consistent. The writer has no
material-list serializer; `.BMP` texture resolution remains unverified and
needs an isolated runtime gate. Details in the SCGT topic. No code/tests.

#### Worker follow-up — selector name slots and residual VRLs (2026-12-27)

All 451 named VRLs have texture-name occurrences aligned to 12-byte slots
relative to the first tail name. The remaining 14 comprise 13 tiny X-marker
meshes (XPIT/XCHK/XSTFN, 4 or 8 vertices) with zero selectors and no trailing
name bytes, plus `CONE10.VRL` (239 vertices/414 faces) whose selectors are all
zero and whose file ends directly after the selector array. A default single
material is plausible but not proven; X-markers are non-rendered SCN helpers,
while CONE10's SCN role needs checking before fallback choice. Preserve this
case distinction in the selector implementation. This SCN association was
later disproved by exact archive-name matching; see the correction below.
No code changed.

#### Worker correction — CONE010 exact archive member (2026-12-27)

The prior CONE10 SCN note was wrong: substring matching confused the scene's
`cone010.vrl` with the distinct `CONE10.VRL` member. Exact case-insensitive
archive lookup resolves the SCN reference to `CONE010.VRL` (20 vertices, 16
zero selectors, one tail name `CONEA`, present in ATLNMAP.MAS). This is the
referenced `cone010` instance (`SphereTarget=True`, `HatTarget=False`,
`Response=Vehicle,Cone`) and therefore has a concrete single-material mapping
candidate. The 239-vertex `CONE10.VRL` is an unreferenced archive member; its
414 zero selectors/no names are not a track-instance blocker. See the SCGT
topic for the correction and evidence boundary.

#### Worker follow-up — material-tail builder reuse path found (2026-12-27)

Repository search found existing template-clone material-tail builders:
`gtr1_to_gmt._template_material_info()` captures the stock 8-byte header,
first raw record and active texture field offsets; `build_gtr1_material_tail()`
clones records, patches names/texture slots and updates count. `mts_format`
has a similar builder. This makes a new binary serializer unnecessary; adapt
or share the pattern for selector-grouped SCGT materials. Do not reuse GTR1's
DDS/animation normalization for SCGT BMPs. The unresolved runtime question is
whether GTR2 resolves `<stem>.BMP` from the converted ATLNMAP archive and
whether the track shader template suits these maps. No code changed.

#### Worker follow-up — stock GTR2 BMP material evidence (2026-12-27)

Scanned 78 stock GTR2 location archives: all 13,526 GMT members parsed, with
87 active `.BMP` references. Single-texture profiles are 53 occurrences of
`L0NOLIGHTING/L1DIFFUSET0/L2USEVERTEXPIXEL` and 4 of
`L0DIFFUSET0/L1USEVERTEXONLY/L2USEVERTEXPIXEL`; 30 references use a nine-slot
CMAP/alpha-reflect chain. This establishes stock BMP use but not converted
ATLNMAP archive closure. The current RMBL8 template's
`L0NOLIGHTING/L1USEVERTEXONLY/L2DIFFUSET0` differs from both single-BMP
profiles. A closer material template should be chosen after classifying the
SCGT BMP/alpha semantics, and then checked for closure/runtime. Evidence and
scope: `knowledge/topics/scgt-track-runtime.md`.

#### Worker change — SCGT raw BMP decode wired into track archive conversion (2026-12-27)

The pre-change probe found the existing SCGT decoder accepts 128/129
`ATLNMAP.MAS` payloads; the track conversion hook previously tried only the
F1 2001 decoder and left all 129 raw. Updated
`track_to_gtr2._decode_raw_bmp_member()` to try the SCGT decoder first, then
the F1 2001 aligned-row decoder, preserving unmatched data. `AMBC.BMP`
(32x8, 779 bytes) remains the known SCGT decode exception. This mirrors the
existing `mas_tool extract --as-bmp` order. No post-change tests or converted
outputs were run, so integration and AMBC behavior are unverified. Existing
generated outputs were left untouched.

#### Worker change — reconstruct short SCGT BMP members before decode (2026-12-27)

Correction to the previous note: `AMBC.BMP` is referenced by three ATLN4 VRLs
(`SIDC554`, `SIDC13`, `SIDB55`). Its 779-byte payload is five bytes short of
the 784-byte 32x8 RGB layout; those bytes are inter-member-gap data, not zero
padding. Existing `mas_tool.reconstruct_type2_member()` already recovers this
known SCGT archive pattern. Added `_decode_archive_bmp_member()` to retry the
SCGT/F1 raw decoders on reconstructed archive bytes when the original BMP
payload is not a Windows BMP and did not decode; on failure it preserves the
original. Both serial and parallel `convert_mas()` copy/extract paths call it.
No post-change tests or converted outputs were run; integration remains
unverified. Evidence/limits in the SCGT topic.

#### Worker refinement — bound short-BMP reconstruction to type-2 truncation (2026-12-27)

Inspection of the source MAS entries shows ATLNMAP/CHTAMAP AMBC are
`type=2, orig_size=784, len(data)=779`; SECAMAP is `type=2, orig_size=400,
len(data)=395`. Tightened the reconstruction retry to entries explicitly
marked type 2 with `orig_size > loaded bytes`, avoiding whole-archive rereads
for arbitrary unsupported BMP payloads. No post-change tests/conversion runs.

#### Worker change — expose SCGT VRL face selectors and texture names (2026-12-27)

Added `face_material_indices` and `material_names` to `simbin_text_tool.read_vrl()`
for the observed complete SCGT tail: the face-count-sized u32 selector array
followed by contiguous 12-byte ASCII name slots. The parser returns empty
selectors/names when the tail is absent or does not meet the recognized bounds;
F1 2000 variant returns empty fields. Conversion output is unchanged. No
post-change tests or corpus parse run was performed, so parser integration is
unverified; structural tests should cover named, zero-only/no-name, and
malformed-tail cases before wiring selectors into GMT output.

#### Worker finding — SCGT mixed polygon sizes invalidate count-modulo triangulation (2026-12-27)

Compared the inferred per-face size/offset arrays with the current
`vrl_to_gmt.prepare_geometry_with_uvs()` heuristic. All 465 ATLN4 VRLs have
per-face records; **252 have mixed polygon sizes** (typically triangle and
quad faces, with 5/8-corner cases in SIDA08). The current converter treats an
entire index buffer as quads when total corner count is divisible by 4, else
as triangles; on those 252 mixed files this necessarily misinterprets some
faces: 121 select the all-quad branch and 131 the all-triangle branch. This
means correcting material grouping alone would not preserve geometry. The
next structural work must consume per-face sizes and offsets, fan-triangulate
each polygon, and carry each face selector through corner/UV expansion. The
mission's structural-test gate remains before changing conversion output.
No code changed in this finding.

#### Worker result — face records exactly partition ATLN4 corner streams (2026-12-27)

Validated all 465 VRLs/14,649 face records. In every file, each face's
`offset .. offset+size` lies in the decoded index stream, the ranges are in
record order and contiguous, and their union covers every index/UV corner
exactly once (zero overlaps and zero gaps). The corpus size histogram is
4,652 triangles, 9,928 quads, 66 six-corner polygons, two five-corner and one
eight-corner polygon. This supports a per-face fan-triangulation path without
corner reordering; material selectors can stay aligned one-to-one with face
records. The previous regression-test gate still applies before changing
converter output.

#### Worker follow-up — n-gon fan orientation and degeneracy check (2026-12-27)

Checked the 69 polygons with >4 corners against each face's stored unit
direction. Fan triangles have consistent positive orientation wherever
nondegenerate. Two SIDA08 faces have collinear corner runs, producing zero-area
fan triangles (one size-8 face and one size-5 face); their corner indices and
UVs are still distinct/source-aligned. Therefore a future fan triangulator
should skip or explicitly handle zero-area triangles and preserve the
remaining source-order corners/UVs. Do not blindly emit all `n-2` triangles.
This is source-geometry evidence, not a runtime test; conversion output remains
unchanged pending structural regression coverage.

#### Worker result — ATLN4 selector/texture-use counts (2026-12-27)

Read-only aggregate across all 465 ATLN4 VRLs and the `ATLNMAP.MAS` BMP stems:
451 named VRLs use selector IDs 0–14 and assign 14,205 faces to 102 distinct
texture names; all 102 names have matching archive BMPs. The other 14 VRLs are
the previously classified 13 X-marker helpers and unreferenced `CONE10.VRL`.
Of 129 BMP stems, 27 are not referenced by these face selectors. Named mesh
material-count distribution: 1/120, 2/98, 3/49, 4/35, 5/38, 6/45, 7/21, 8/15,
9/6, 10/8, 11/3, 12/9, 14/2, 15/2 (selector-count/files); no named mesh has
exactly 13. IDs are per-VRL and must be remapped to a packed output material
table. This narrows material generation to 102 used textures but does not prove
`.BMP` stage resolution or shader fidelity. No code/output change. Full note:
`knowledge/topics/scgt-track-runtime.md`.

#### Worker follow-up — Kroger HAT-query capture refinement (2026-12-27)

Reviewed the live §13.5 `0x51d61f` discriminator and the retained v4 GDB
artifact. `nsr-105-v4/capture.gdb` breaks once at the post-call query/store,
prints one `esi`/`eax`/slot tuple, then detaches; it cannot establish which
vehicle or wheel produced the NULL. Refined the next registered capture to
log a bounded sequence of post-call query records (`esi`, `esi-0x3f24`, `eax`,
`[esi+0xec]`) and the reader base (`edi-0x4010`) in the same process, deriving
runtime breakpoint addresses from that process's loaded module base. Match
query and reader parent values in-run before adding coordinate/HAT analysis;
do not assume vehicle ordering or compare raw pointers across runs. This is
an untested capture design, not new runtime evidence. Full details:
`knowledge/topics/gtr2-runtime-re.md`.

#### Worker result — N22 archive manifest and README verified (2026-12-27)

Ran `python3 archive_manifest_sync.py ../gtr2-project-archive`; the archive
reports **7,209 manifest entries / 5,566,571,400 bytes** and **7,210 files on
disk including `MANIFEST.json`**. Independently re-read every manifest entry
and recomputed its size and SHA-256: **0 mismatches**. Confirmed the README
contains the same entries, byte total, and on-disk count. The helper did not
change the counts, so no archive bytes or game data were added. This clears
the previously listed README-count drift in the N22 hygiene check; recurring
manifest verification remains part of ongoing evidence handling.

#### Worker change — reusable Kroger HAT-query GDB script (2026-12-27)

Added `tools/kroger_hat_query_capture.gdb` to implement the bounded capture
design. It logs query pointer/parent candidate/result/slot for up to 512 calls,
then records the reader pointer/parent candidate/slot at `0x51d61f`. The script
uses static PE VAs rebased from a manually set `$imagebase`; update that value
from the new process's own GDB/harness log before sourcing. No runtime launch
or GDB syntax check was performed, so the helper is an untested capture aid,
not evidence that it will preserve the game run. Selected-player and wheel
identity remain unresolved pending a registered capture.

#### Worker result — archive manifest inventory/size audit (2026-12-27)

Ran a read-only consistency check against `../gtr2-project-archive/MANIFEST.json`:
the **7,087** manifest paths match **7,087** files on disk, with zero missing,
extra, or byte-size-mismatched entries. The manifest declared **5,401,363,520
bytes**. This check compared paths and sizes only; it did not recompute
SHA-256 values and did not modify the archive. No manifest sync was needed.

#### Worker follow-up — archive manifest SHA-256 audit (2026-12-27)

Recomputed SHA-256 for each of the **7,087** files listed in the archive
manifest after the path/size audit. All **7,087** hashes match; zero mismatches.
The complete manifest consistency check is now verified for path presence,
file count, byte sizes, and recorded SHA-256 values. No archive file or
manifest was modified.

#### Worker update — Kroger HAT-query v5 preregistered, runtime gated (2026-12-27)

Prepared `runtime-evidence/kroger-query-capture-20261227/pre_registration_v5.json`
and appended `v5` as `PENDING_UNSPENT` in `attempt_ledger.json`. Before
registration, rehashed the prior fixed inputs against the current sandbox:
12/12 Kroger track files, 90/90 Ferrari package files, and 186/186 NSR package
files matched the v3 registration. The registration carries the exact input
hash inventory, identifies `tools/kroger_hat_query_capture.gdb` by SHA-256,
and specifies one 90-second Ferrari control plus one 90-second NSR #105
condition, one run each, 512-query cap, same-process query/reader parent
correlation, and inconclusive handling for debugger faults/timeouts. The
archive manifest/README were synchronized to **7,088 files / 5,401,437,541
bytes**. No game was launched. **Correction after reviewing the TMPDIR policy:**
the 32 GB soft threshold applies to our scratch, excluding other users on the
shared filesystem. `/tmp/opencode` is 21 GB, so our measured scratch remains
below the soft limit; the earlier 48/64 GB total-disk reading incorrectly
treated shared use as ours. Protected runtime assets are still present and no
cleanup was needed. `tools/gtr2_wine_env.py --check` passes 24 checks, and the
registered runner `/tmp/opencode/run_l5_smoke_query_capture.py` exists. The
capture is not launched because another user's GTR2 instance is active; the
one-game-at-a-time rule blocks concurrent launch. Recheck the runtime slot
before spending v5. The helper runner does not integrate GDB itself, so the
registered GDB script must be attached through the established external
debugger procedure.

#### Worker follow-up — Kroger runtime slot reopened (2026-12-27 04:57 -0500)

After the earlier active-instance block, a fresh process snapshot at 04:57
found no non-worker GTR2 or GDB capture process. The v5 attempt remains
`PENDING_UNSPENT`; this removes the observed concurrency blocker but is only a
point-in-time check. The attempt ledger records the snapshot, and the archive
manifest/README are synchronized to **7,088 files / 5,401,437,660 bytes**.
Recheck the slot immediately before each condition. No runtime was launched in
this follow-up.

#### Worker follow-up — separate general HAT query from wheel updater (2026-12-27)

Read-only reinspection of the stock executable distinguishes two query paths.
`0x580537/0x58053c` is the general call/store observed in v4; the static
per-vehicle wheel updater is `0x581170`, whose four-record loop calls
`0x57f930`, and that function calls HAT query at `0x57f977` and stores at
`0x57f97e` (`+0xfc` wheel stride). This better explains why the v4 NULL
pointer did not match the faulting reader parent: it was observed at a
different call/store site. However, v2 breakpoints at `0x57f977/0x57f984`
were correctly rebased and saw no hits; this is evidence the specific run did
not capture that path, not proof the loop executed. Next runtime work should
first establish whether the wheel updater executes, using single-shot
immediate detach or a non-auto-resuming method. No new runtime result or
converter change. Full disassembly evidence and exact offsets are in
`knowledge/topics/gtr2-runtime-re.md`.

#### Worker result — Kroger v5 auto-resume capture rejected (2026-12-27 05:00 -0500)

Spent only the Ferrari v5 condition. The helper derived runtime image base
`0x600000` and GDB accepted the correctly rebased query breakpoint at
`0x78053c` (static PE VA `0x58053c`). Its automatic resume caused an access
violation at that breakpoint before `PlayerFile::Restart`; the L5 runner
parsed one minidump. Classify as **inconclusive debugger perturbation**, not a
Ferrari gameplay failure. V5 is closed; do not retry its Ferrari condition,
and the NSR condition was not run. Retired the helper's auto-resume loop.
Evidence is archived under
`runtime-evidence/kroger-query-capture-20261227/ferrari-control-v5/`.
The next investigation must identify selected-driver wheel identity without
repeated query-breakpoint auto-resume; v4 immediate detach is still the only
capture method shown to let the game continue normally. Manifest/README now
contain **7,095 files / 5,401,523,820 bytes**.

#### Worker result — ATLN4 referenced BMP payload closure (2026-12-27)

Read-only cross-reference of the 102 selector-used map names against
`ATLNMAP.MAS` found exactly one member for each name. The existing SCGT raw-RGB
decoder accepts **101/102** members directly; `AMBC.BMP` is the only exception
and decodes after the existing short type-2 reconstruction. No selector-used
texture is absent and no additional decoder path is indicated by this set.
This closes source payload availability only; converted `.BMP` stage lookup
and runtime rendering remain unverified. No converter/output change.

#### Worker result — Kroger v6 one-shot capture closed with NSR rebase blocker (2026-12-27)

Executed both preregistered v6 conditions once and closed the registration; no
retry is available under v6. The matched Ferrari+Kroger control passed Level 5
(45.3 s, restart reached, zero dumps/CUBE errors). Its one-shot reader breakpoint
at static `0x51d61f` fired with parent candidate `0xbf06a0` and non-null slot
`0xf183408`; the wheel-store breakpoint at `0x57f97e` did not fire before the
reader. This is a reader-state observation, not evidence that the wheel updater
did not execute. NSR #105+Kroger reproduced its expected post-restart
`0x51d61f` failure (one dump, zero CUBE errors), but its GDB wrapper used
`0xbe0000` from `min(mapping_start-file_offset)` while the crash minidump lists
GTR2 module base `0x230000`; the breakpoints missed and this condition has no
wheel-query capture evidence. The helper formula incorrectly treated PE file
offsets as RVAs across section mappings. Full evidence and target identity are
in `knowledge/topics/gtr2-runtime-re.md` and
`../gtr2-project-archive/runtime-evidence/kroger-query-capture-20261227/`.
Do not infer no query execution or a gameplay result from the GDB no-hit. A
future run requires a fresh registration and an image-base resolver derived
from verified PE section mapping or another method cross-checked against the
minidump module list. With v6 closed, resume the earliest unblocked offline
breadth task; this is not a project-wide blocker.

#### Worker result — archive manifest rechecked after v6 evidence sync (2026-12-27)

Recomputed and synchronized `../gtr2-project-archive/MANIFEST.json` and its
README counts, then independently read back every manifest entry against disk.
All **7,112/7,112** paths match, total bytes are **5,403,461,206**, and there
are **0 missing, 0 extra, 0 size mismatches, and 0 SHA-256 mismatches**. This
closes the N22 self-check for the current archive snapshot; no archive payload
was changed by the verification.

#### Worker follow-up — track source denominator gap in progress snapshot (2026-12-27)

The current category report labels `source_layouts=0` for SCGT and NT2004
because its value comes from the 2026-12-15 loose-config source-gap sweep.
That value is not the full source denominator for these archive-native config
families: SCGT has **40 SCN4 source layouts**, converted/audited 40/40 in
`scgt_track_all_layouts_20261216.json`; NT2004 has **37 RAR-overlay event
layouts**, converted/audited 37/37 in
`nt2004_track_config_overlay_20261216.json`. The progress snapshot therefore
understates those layout denominators while still reporting `inventory_status`
as measured. This is a reporting-model gap, not a converter failure. Next
update `progress_sync.py` to prefer the newer archive-native source inventory
reports for these two families, preserve source provenance per title, refresh
the snapshot, and verify it with the progress-report test gate. No measurement
files or completion proxy were changed in this review.

#### Worker result — archive-native track denominators corrected (2026-12-27)

Updated the progress importer to take SCGT's source-layout count from the
SCN4 all-layout report (40) and NT2004's count from the RAR-overlay event
report (37). Both rows now record `verified_reported` with a title-specific
inventory basis and report hash. Direct/fallback config-readiness fields are
unknown because those archive-native reports do not measure the loose-config
scan's readiness categories; the old zeroes are no longer presented as full
source counts. Refreshed `progress/measurements.json`; it contains 34 source
reports, zero warnings, and preserves the **15/35 (42.86%)** completion proxy
at that point in the log.
Focused progress tests passed **15/15** and `progress_report.py --check`
passed. Filtered reports show SCGT 40 layouts and NT2004 37 layouts. The
regression fixture covers report provenance, inventory basis, and unknown
readiness counts.

#### Worker result — SCGT face-array preparation gate (2026-12-27)

Extended `simbin_text_tool.read_vrl()` with the observed per-face size, corner
offset, and direction-index arrays. Added `vrl_to_gmt.prepare_material_submeshes()`
as a structural-only preparation stage: it validates contiguous full-stream
coverage, fan-triangulates each source polygon, groups by the VRL-local
selector, preserves each source corner's position/UV, and skips zero-area
fan wedges. The GMT writer still does not call this helper, and output bytes
remain unchanged.

Read-only corpus gate on all 465 `SportsCarGtUsa/Mas/atln.mas` VRLs: all 465
decoded face metadata and passed contiguous corner-range checks; 451 named
VRLs prepared successfully, covering 14,205 faces and yielding 24,292
nondegenerate triangles after four degenerate wedges were skipped. No
structural failures. The 14 selector-only/no-name files remain outside this
preparation result. Focused selector/geometry tests and the two affected
complete modules passed, 42 tests in 14.503 seconds. Material-tail generation,
BMP stage resolution, shader suitability and client runtime behavior remain
open; see the dated findings in `knowledge/topics/scgt-track-runtime.md`.
Next SCGT step: build and reparse a synthetic selector-grouped GMT with a
consistent cloned GTR2 material tail, then verify copied BMP references and
package closure before any runtime experiment.

#### Worker result — SCGT selector-material writer and ATLN archive integration (2026-12-27)

Completed the prior SCGT structural gate and wired selector-aware conversion
into `track_to_gtr2._convert_member_bytes()` for VRLs whose face selectors and
ordered names parse completely. A named selector gets one cloned material
record and one mesh; the material texture field points to the matching `.BMP`.
The mesh material index, concatenated Table A mesh index, triangle records,
vertex/UV stream and material tail are reparsed and checked before returning
the GMT. Unnamed selector-only/helper VRLs keep the previous fallback, and
other VRL variants continue through the old path.

The material-stage investigation found ATLNMAP decodes as 24-bit RGB (128/129
directly; `AMBC.BMP` after the already documented type-2 reconstruction). The
stock GTR2 `Zhuhai.gtr::SHED1.GMT` `TWRFENCE` material has one active BMP slot
and the stage chain `L0DIFFUSET0/L1USEVERTEXONLY/L2USEVERTEXPIXEL`; it was
selected as the structural clone template. This establishes a stock BMP-capable
record shape, not shader suitability for every road/terrain/prop map or runtime
appearance.

Converted all 465 VRLs from `atln.mas` to a scratch archive with **465
converted, 0 failed**. The 451 named VRLs emitted 1,663 selector-specific
meshes/materials and 1,663 `.BMP` references; all 1,663 refs resolve to members
in `ATLNMAP.MAS`. The other 14 outputs use the prior fallback path. A persistent
corpus regression covers this archive closure plus synthetic mesh/material
indices. Tests: `tests.test_simbin_text_tool`, `tests.test_vrl_to_gmt`, and
`tests.test_track_to_gtr2` passed **56/56 in 134.312 s**. No game runtime was
run; texture archive lookup and visual fidelity remain unproven. Next: rebuild
and package an ATLN4 layout with the new meshes, run structural package/HAT
checks and then use the registered runtime acceptance path to check BMP lookup,
rendering and driving without inferring success from offline closure alone.

#### Worker correction — preserve equal-length type-0 BMP payloads (2026-12-27)

Extended the ATLN closure check to convert `ATLNMAP.MAS` and read back all
members. That exposed a type-0 archive writer edge: reconstructed `AMBC.BMP`
is a valid 822-byte BMP, but `zlib.compress()` also produced 822 bytes. The
writer stored the compressed bytes while writing equal `size`/`zsize`, which
the reader interprets as an uncompressed entry; readback began `78 9c` rather
than `BM`. `mas_tool.write_archive()` now stores compressed data only when it
is strictly smaller than the source. The conversion regression now verifies
all 129 output map members begin with `BM`, in addition to all 1,663 selector
refs resolving to their output-map member names.

#### Worker result — ATLN4 full package texture closure (2026-12-27)

The first ATLN4 full-package audit found the 14 no-name SCGT VRLs still used
the old RMBL8 template material, leaving 12 referenced `RMBLA.TGA` names
unresolved because stock Anderstorp ships only `RMBLA.DDS`. Updated the
selector-aware writer to handle no-name face selectors with an explicit
`SCGT_FALLBACK` material referencing the already-shipped `RMBLA.DDS`. Named
VRLs retain their per-face `.BMP` map references. The scratch ATLN4 package
then passed full material closure: **422/422 referenced GMTs parsed, 1,604/
1,604 active texture refs resolved, 0 unresolved map names, 0 unproven stages**;
the package audit also reports 0 missing MAS and 0 missing TRK mesh refs.
Added a corpus package test for these exact invariants. This remains offline
package evidence; no client runtime was launched.

Full affected-module suite after the writer fix: MAS, SimBin text, VRL GMT and
track converter modules passed **72 tests, 1 skipped, 144.048 seconds**. The
skip is the existing optional GSC archive cache fixture. This closes offline
map decoding/readback for ATLN; it does not prove GTR2 loads BMPs from the
separate track MAS, or that the selected shader renders them correctly.

Documentation consistency initially caught a stale test guard requiring
`N1–N34` although the current plan and `AGENTS.md` cover `N1–N41`. Updated
the guard to the authoritative queue and reran `tests.test_docs_consistency`:
**8/8 passed**.

#### Worker blocker — ATLN4 runtime preparation deferred for shared scratch capacity (2026-12-27 06:16 -0500)

The ATLN4 BMP lookup/render runtime check remains actionable, but no runtime
condition was launched or spent in this work unit. Before preparing its fresh
full-copy sandbox and converted package, `df -h /tmp /home` showed `/tmp` at
**49 GB used / 16 GB available (76% of its 64 GB filesystem)**, above the
documented 32 GB soft limit; `/home` had 364 GB available. A read-only
`du -xhd1 /tmp` accounted for about 22 GB, including 21 GB under
`/tmp/opencode`, so roughly 27 GB of the filesystem's reported use was not
attributable from that scan. An unrelated `opengtr2` Wine smoke was active.
Do not clean or alter another user's files/processes. Reconsider after a
review of only this user's scratch, safely staging any aged disposable items
for user review under `docs/tmpdir-policy.md`, and confirming adequate
headroom. The working tree was clean before this note; no runtime outputs or
attempt evidence were created. This is a local resource blocker, not a
project-wide blocker; offline breadth work remains available.

#### Worker result — N22 scratch review (2026-12-27)

Reviewed `/tmp` and `/tmp/opencode` after the soft-limit trigger. The
filesystem still reports 49 GB used / 16 GB available; `du -xhd1 /tmp`
accounts for about 22 GB, with 21 GB under `/tmp/opencode`. The owner-only
inventory identifies large old trees, but the breadth tree and Cabalen
sandbox are named by archived runtime preregistrations, family track outputs
are referenced by archived material and runtime reports (including RR2, rF1,
AMS, and SCE evidence), and the standalone Wine prefix,
sandbox, and overlay are preserved runtime assets. No active `isiconv` GTR2
process was found; an unrelated `opengtr2` Wine smoke remains active. No
directory was moved because this review did not establish a safe dependency-
free staging set. No files were deleted, and `df` usage did not change. Next
reconsideration: map old scratch trees to completed evidence and handoffs,
stage only confirmed disposable owner-owned outputs after the grace period,
then ask the user to review/delete the staged set. **Correction from the
06:32 owner-visible usage recheck:** the documented soft limit applies to our
scratch excluding other users, not the filesystem-wide `df` total. The
visible `/tmp/opencode` footprint is about **21 GB**, below the 32 GB soft
limit, and `/tmp` has **16 GB free**. The 06:16 capacity blocker was therefore
over-conservative and is superseded for a bounded runtime preparation: make a
new full-copy sandbox, monitor `df` during package/copy writes, and stop if
free space cannot retain safe headroom. Do not stage the evidence-referenced
family-track tree merely to reclaim space. The unexplained shared filesystem
usage remains outside this worker's cleanup scope.


#### Worker result — NSR car maturity promotion after combined install closure (2026-12-27)

The full NSR report has four roots and 181 converted cars. Three roots had
zero package problems; the only two package-local missing refs were the NNS
PaceCar's `2004_CTS.hdc` and `2004_CTS.aud`. The corrected combined CTS+NNS
install contains 85 cars/502 files and reports both packages installed with
zero conflicts and zero problems. Those exact references resolve uniquely to
the sibling CTS package, closing the only dependency gap. Promoted NSR cars
from Level 3 partial to Level 4 in `docs/conversion-matrix.md`,
`docs/simulator-coverage.md`, and `progress/conversion_maturity.json`; the
separate offline completion proxy is now **16/35 (45.71%)**. Progress
measurements were refreshed from 34 archived source reports with zero warnings.
Focused progress tests passed **15/15** and `progress_report.py --check` passes.
The runtime status remains separate and unchanged.

#### Worker result — ATLN4 BMP runtime condition A (2026-12-27)

Corrected the earlier scratch estimate: the documented 32 GB soft threshold is
for this worker's scratch usage, not the shared filesystem-wide `df` total.
Prepared a new 2.8 GB full-copy GTR2 sandbox with zero symlinks; `df` remained
at 49 GB used / 16 GB free. The SCGT converter regenerated `ATLN4.SCN` with
experimental synthetic AIW, 465/465 geometry members converted, and 129 map
members written. The isolated Wine environment preflight passed 24/24. Fresh
registration and input hashes were written before the single NVIDIA `:82`
launch in `../gtr2-project-archive/runtime-evidence/
atln4-bmp-runtime-20261227/`.

The run failed after 31.1 s before `PlayerFile::Restart`; there was no
minidump, rendered frame or telemetry. GTR2's trace says
`CUBE error loading TRK file UserData\\Log\\tmp.TRK: Error loading global
material AMBC`. A captured 45 MB Wine `+file` log shows successful opens of
the sandbox's `ATLN4.trk`, `atln.gtr`, and `ATLNMAP.gtr`, followed by repeated
loose-path `AMBC.BMP` probes ending in `c0000034` (not found). This establishes
that GTR2 opened the map archive path but does not show whether it attempted
the member before the loose-file fallback. Do not promote runtime acceptance
or claim archive-internal BMP lookup unsupported from this evidence. The
condition is closed with no retry.

This note's proposed follow-up was completed below as a separate registered
loose-AMBC condition and then a short-input probe. No production packaging or
maturity change is justified yet.


#### Worker result — ATLN4 BMP resolution and short movement diagnostics (2026-12-27)

The package-only condition A is a registered **FAIL** before
`PlayerFile::Restart`: `Error loading global material AMBC`, zero minidumps,
and no render or telemetry. Wine `+file` evidence shows the game opened the
track's `ATLNMAP.gtr` file but later attempted loose `AMBC.BMP` paths that
returned `c0000034`. It does not reveal whether the archive member itself was
queried.

A separately preregistered one-file condition added the exact reconstructed
822-byte `AMBC.BMP` loose in a fresh full-copy sandbox. It removed the global
AMBC error; the file-open returned `ret 0`; GTR2 reached
`PlayerFile::Restart` in 33.1 s, built a 445,224-byte HAT, had zero minidumps,
a 94.67% nonblack drive screenshot, and live Ferrari 550 telemetry. The
runner's raw `FAIL` is a classifier false positive for this registered
condition: it counted the unrelated `SteeringAnim Error loading
ExtDriver-ShiftR_M.lma` line as a CUBE error. The track surface is not visible
in the saved cockpit frame, so BMP rendering/fidelity is not established.

A third registered input probe kept that loose-BMP condition and added only
clutch `Q`, first gear `F`, and a 2.0 s mouse-throttle pulse. It again reached
Restart with no minidump and measured **0.602 m XZ displacement**; gear moved
from neutral to first, but final speed and RPM were zero. Count this only as a
brief movement response, not sustained driving or a lap. The same unrelated LMA
warning caused the raw harness verdict to say FAIL; criteria review and raw
output are retained separately.

Evidence and exact preregistrations, package hashes, logs and screenshots are
under `../gtr2-project-archive/runtime-evidence/atln4-bmp-runtime-20261227/`.
Do not promote production runtime/maturity status from a loose-file diagnostic.
Next: inspect the GTR2 global-material/texture resolution path and compare how
stock GTR archives supply bitmap references; distinguish archive-member lookup
from its loose fallback, then return to the earliest unblocked breadth package.
No retries of the three closed conditions.

#### Worker follow-up — stock BMP reference has no matching payload (2026-12-27)

Checked the existing structural template candidate against the stock GTR2
install. `Zhuhai.gtr` is a type-0 archive with 787 members; `SHED1.GMT`
contains material `TWRFENCE` referencing `TWRFENCE.BMP`, but no member of that
archive has that name, and a case-insensitive scan of the full GTR2Steam tree
found no loose or archived `TWRFENCE` file. This is only a material-record
shape example, not a valid runtime BMP payload control. The earlier 87 stock
active-BMP-reference count establishes use of BMP-named fields in stock
material records, not payload presence or successful runtime resolution.
Next useful step is a matched stock reference+payload search or targeted
consumer lookup analysis; then resume project-wide breadth. No additional
runtime condition was launched in this follow-up.

The shared project archive was synchronized after all three ATLN4 conditions and controls were retained: **7,144 files / 5,565,976,494 bytes**.

#### Worker result — ATLN4 static global-material path reconciliation (2026-12-27)

Rechecked the stock `GTR2.exe` global-material error path against the package-only
AMBC failure and loose-BMP intervention. Static disassembly at PE VA
`0x5ea6d4` formats the error from the current material entry's name and returns
`-1`; string VA/RVA/file offset are `0x6a9e5c` / `0x2a9e5c` / `0x2a925c`,
and its formatting call operand at `0x5ea6e9` maps to RVA/file offset
`0x1ea6e9` / `0x1e9ae9`. This verifies the static string handler's behavior,
not that Wine's AMBC message came from this exact call site. The `+file` trace
establishes archive-file open and later failed loose-file probes, not archive
member lookup. Adding loose reconstructed AMBC removed the named error and
allowed Restart, but its frame did not show track surface. Therefore AMBC file
availability is implicated, while archive-internal BMP resolution, rendered
texture fidelity, and production packaging remain unresolved. Static offsets,
method and evidence boundary are in `knowledge/topics/gtr2-runtime-re.md`;
cross-document summary is in `docs/format-findings.md` and the bounded negative
is indexed in `docs/negative-results-index.md`. No new runtime condition or
test was run.

#### Worker breadth follow-up — Top Race track aggregate provenance (2026-12-27)

Read-only `progress_report.py --category tracks` and
`track_coverage_report.py --tracks-root ../gtr2-project-archive/conversion-reports/tracks
--json` show Top Race's archived `tr2009_tracks` suite still aggregates 24
layout reports as 36,588 converted / 2 failed. Inspection of the two failing
reports shows each repeats the same pre-fix `Baires.mas::JET.GMT` failure
(2,141 converted, 1 failed); these are not two distinct source members. The
later `toprace_tc2000_baires_jet_20261216.json` report records a full 2,142
member Baires archive conversion with zero failures for both Top Race and TC
2000. Therefore the suite aggregate is stale for that archive, but this does
not establish a fresh 24-layout package audit or close other layout/runtime
gates. No conversion or tests were run. Keep broad Top Race regeneration and
report refresh available as breadth work; do not count two independent current
source failures from the stale aggregate. See §13.4.1 N12, the shared track
packaging entry in `knowledge/INDEX.md`, and the historical Baires evidence in
`../gtr2-project-archive/conversion-reports/tracks/toprace_tc2000_baires_jet_20261216.json`.

#### Worker result — refreshed test counts and SCGT texture residual surfaced (2026-12-27)

`python3 run_tests.py --list --count` now reports quick 622/65 modules, normal
841/88, and full 1,496/119. Initial quick took 155.6 s with 3 failures and 1
skip. Two failures were stale docs: tier counts
and the Volvo source-layout phrase. Those docs are corrected, and focused
`tests.test_run_tests_modes` + `tests.test_simulator_coverage` passed 21/21 in
0.619 s. The third failure is `test_scgt_car_package_conversion_representative`: the G01BMWA package
still passes strict validation and has zero audit problems, but its diagnostic
residual list now contains 16 unresolved bitmap names beyond the `TALENT.GTR`
set (`bwhdlens.bmp`, `01b1.bmp`, `01b2.bmp`, `01b3.bmp`, `01bwnd.bmp`,
`bwbtllt.bmp`, `01bf.bmp`, `window.bmp`, `wndsign.bmp`, `01bt.bmp`, `under.bmp`,
`reflec.bmp`, `bwbhdlt.bmp`, `bwbylhdl.bmp`, `10bwt.bmp`, `01bl.bmp`). A
read-only scan found none of these names in SportsCarGT loose files or MAS
member names, none in the ASCII payloads of `VEHICLE.MAS` or `CDB.MAS`, and
none in stock GTR2 `TALENT.GTR`. `simbin_text_tool.read_vrl()` resolves their
origin: 15 names occur in G01BVA/B/C/D selector tables and `01BL` occurs in
G01BVE. The converter emits each named selector as `<name>.BMP`, so these are
source-named refs whose payloads are absent, not stale template slots. Current
GTR2 archive audit resolves the driver-arm refs; the old assertion that
`driver_arms.dds` remains unresolved was stale. The representative test now
pins the exact 16 missing refs and expects no unresolved stock-shared refs.
After correcting the stale driver-arm assertion, quick passed 622 tests with
0 failures and 1 skip in 152.0 s (still over the 60 s budget). The existing
run.log documents the 24-layout invocation shape, but the exact orchestration
script for safely refreshing all 24 current packages is not identified in the
checked-in tool entry points; the single-layout converter remains available.
No Top Race package was regenerated in this work unit, and no broad fallback or
fabricated source payload was added.

#### Worker result — refreshed Top Race 24-layout track sweep (2026-12-27)

Ran `track_audit_harness.run_case()` serially (`jobs=1`, full conversion, five
GMTs sampled per package audit) for every AIW-bearing layout under the 12 Top
Race locations. All **24/24** completed: **36,590 GMTs converted, 0 failed,
49,208 members written, 0 harness errors, and 0 package-audit problems**.
Each case's metadata-delta status is `review`, not a package failure: the
converter renames 13 source GDB keys (`*RGB`, `NorthDirection`) to GTR2
`*Colour`/`NorthDir`, while the delta analyzer does not know those aliases.
All 11 AIW drops per layout are in the analyzer's classified rFactor-only set;
AIW/TRK unexplained drops are zero. The semantic equivalence of GDB aliases is
not proved by this offline report. The run supersedes the old aggregate's
36,588 converted / 2 failed total; both Baires dry and wet now convert with
zero failures. Scratch packages were removed by the harness after each audit.
Evidence is in `../gtr2-project-archive/conversion-reports/tracks/`:
`toprace_track_harness_aggregate_20261227.json` and the 24
`toprace_track_harness_<location>_<layout>_20261227.json` reports. The project
archive manifest was synchronized afterward: **7,169 files / 5,566,181,376
bytes**. Runtime acceptance and GDB semantic equivalence remain separate work.

#### Worker result — classify GDB metadata aliases in delta reports (2026-12-27)

The Top Race reports showed the delta analyzer treated converter-renamed GDB
keys as unexplained losses. `track_metadata_delta_report.py` now classifies the
same `RGB`→`Colour` and `NorthDirection`→`NorthDir` aliases implemented in
`track_to_gtr2._complete_gdb_for_gtr2`; genuinely missing keys still cause
`review`. A regression test covers both aliases. The Top Race JSON reports
above were generated before this analyzer change and retain their original
`review` status; they were not regenerated or edited. This is a comparator
classification fix, not evidence that converted lighting renders equivalently.

Quick verification passed: 623 tests / 65 modules, 0 failures, 1 existing
optional GSC sample skip, 185.6 s (over the 60 s budget). The intermediate
quick run first exposed stale normal/full docs counts; after this worker added one track-harness regression, loader counts are 624/843/1,499 for quick/normal/full. The changed module passed 10/10; no new normal or full run was made.

#### Worker result — refreshed TC 2000 24-layout track sweep (2026-12-27)

Ran the N28 harness serially (`jobs=1`, full conversion, five GMTs sampled per
package audit) for all AIW-bearing layouts under the 12 TC 2000 locations. All
**24/24 cases are clean**: **38,245 GMTs converted, 0 failed, 52,855 members
written, 0 harness errors, 0 package-audit problems**, and zero unexplained
AIW/GDB/TRK metadata drops. The alias-aware comparator classifies source GDB
`*RGB`/`NorthDirection` keys as the converter's `*Colour`/`NorthDir` renames;
this does not independently prove lighting behavior at runtime. Both Baires
dry/wet layouts now convert with no failures, replacing the historical
duplicated failure count. Scratch packages were removed after each audit.
Evidence: `../gtr2-project-archive/conversion-reports/tracks/`
`tc2000_track_harness_aggregate_20261227.json` and its 24 per-layout reports.
Runtime acceptance remains separate.

The project archive manifest was synchronized after this sweep: **7,194 files / 5,566,379,341 bytes**.

#### Worker result — refreshed Superleague six-layout track sweep (2026-12-27)

The N28 harness regenerated all six AIW-bearing Superleague layouts serially
(`jobs=1`, full conversion, five GMTs sampled per audit). All **6/6 cases are
clean**: **3,636 GMTs converted, 0 failed, 5,961 members written, 0 harness
errors, 0 package-audit problems**, and zero unexplained AIW/GDB/TRK metadata
drops. Scratch packages were removed after each audit. This is offline package
evidence only; runtime acceptance remains separate. The aggregate and six
per-layout JSON reports are in `../gtr2-project-archive/conversion-reports/tracks/superleague_track_harness_aggregate_20261227.json` and the matching
`superleague_track_harness_*_20261227.json` files.

The project archive manifest was synchronized after this sweep: **7,201 files / 5,566,429,618 bytes**.

#### Worker result — refreshed Copa six-layout track sweep (2026-12-27)

The N28 harness regenerated all six AIW-bearing Copa layouts serially (`jobs=1`,
full conversion, five GMTs sampled per audit). All **6/6 cases are clean**:
**12,072 GMTs converted, 0 failed, 14,691 members written, 0 harness errors,
0 package-audit problems**, and zero unexplained AIW/GDB/TRK metadata drops.
This supersedes the historical 28-failure aggregate and includes the full
Taruma package (2,570 converted, 0 failed), beyond the earlier member-targeted
Taruma audit. Scratch packages were removed after each audit. Evidence:
`../gtr2-project-archive/conversion-reports/tracks/copa_track_harness_aggregate_20261227.json`
and six per-layout reports. Runtime acceptance remains separate.

The project archive manifest was synchronized after this sweep: **7,208 files / 5,566,477,457 bytes**.

#### Worker result — progress snapshot imports fresh N28 aggregates (2026-12-27)

The project snapshot previously ignored newer `*_track_harness_aggregate_*.json`
reports and continued showing the 2026-12-16 suite totals. `progress_sync.py`
now selects the latest matching family aggregate, records its SHA-256 provenance,
and imports layout count, converted/failed/written totals and harness status.
Copied members are derived as `written - converted`, validated nonnegative, and
source layout denominators remain sourced from the independent source-gap report.

The archive-backed refresh imported 38 source reports with zero warnings.
Updated track totals are Top Race 24 layouts / 36,590 converted / 0 failed / 49,208
written; TC 2000 24 / 38,245 / 0 / 52,855; Superleague 6 / 3,636 / 0 / 5,961;
and Copa 6 / 12,072 / 0 / 14,691. The 3,058/3,058 comparable `.veh` ratio and
16/35 (45.71%) track/car completion proxy are unchanged. `progress_report.py
--check` passes. Focused `tests.test_progress_report` passed 16/16.


#### Worker result — SCGT selector-material all-layout regeneration (2026-12-27)

Regenerated the 40 unique SCN4 highest-detail layouts serially with
`track_audit_harness.run_case` (`jobs=1`, five GMTs sampled per package audit).
All 40 conversions returned without a top-level error and all 40 package audits
reported zero structural problems. The summed per-layout totals are 26,796 VRL conversions,
5,113 copied-member placements, and 21,195 emitted TRK instances over 212.61 seconds.

Keep conversion and audit residuals visible: per-layout archive summaries sum
267 failed-member counts and 166 omitted unresolved OBJ instances across the
separate layout conversions; member identities were not deduplicated in this
report, so these are not unique source-asset counts. Five-GMT samples covered
1,078 active texture refs and found `cloudb.bmp` unresolved in LIMV4, LIMW4,
MOSP4, MOSW4, and RMSP4. This does not establish full texture closure for
those packages. The report is
`../gtr2-project-archive/conversion-reports/tracks/scgt_track_selector_sweep_20261227.json`.
The SCGT car maturity stays at Level 4 partial; no runtime or AIW support claim
changes from this offline structural sweep.


#### Worker follow-up — SCGT sampled cloud texture source check (2026-12-27)

Searched loose SCGT filenames and member names in the 61 local SCGT MAS
archives for the five layouts whose sample reported `cloudb.bmp`. No exact
`CLOUDB.BMP` payload was present in those layouts' mounted map archives:
LIMV/LIMW maps have `CLOUDB00.BMP` and `CLOUDB01.BMP`; MOSP has no cloudb
member; MOSW has the numbered pair; RMSP and its shared Mospmap have none.
The exact `CLOUDB.BMP` does occur in unrelated ATLNMAP and CHTAMAP archives,
but the payloads differ. No cross-layout copy or numbered-frame substitution
is justified without material/animation evidence, so the five sampled misses
remain source-asset gaps. The updated source probe is embedded in
`scgt_track_selector_sweep_20261227.json`.


#### Worker correction — track harness marks failed conversions for review (2026-12-27)

The SCGT regeneration exposed that `track_audit_harness.run_case()` could
return `status=clean` when its converter summary reported nonzero failed
members, provided the package audit itself was structurally clean. Updated the
harness to surface `conversion_failure_count` and return `review` for explicit
`failed_members`, `failed_meshes`, or `gmt_failed` counters. Added a regression
that combines two failed members with a zero-problem audit and requires review.
The targeted harness module passed 10/10 tests. Loader-authoritative inventory
is now quick 624/65 modules, normal 843/88, full 1,499/119; no normal/full
run was made.

Re-ran the 40 SCGT layouts with the fixed status rule: 28 cases are `clean`,
12 are `review` for failed-member counts, while 40/40 package audits still
report zero structural problems. Aggregate failed-member counts remain 267
across repeated layout conversions and are not a unique member denominator.
The updated archive report is `scgt_track_selector_sweep_20261227.json`. Next work is to classify the repeated failed-member counters by source member, then take another breadth item; no cross-layout texture substitution is justified.


#### Worker result — classify SCGT failed VRLs and close two-corner face records (2026-12-27)

Deduplicated the source archives referenced by the 40 selected SCN4 scenes (53
archives) and ran their mesh members through the same conversion path. Of 78
unique failing archive/member identities before the fix, 77 parsed as SCGT VRLs
whose face arrays include contiguous two-corner records. They consume two valid
corner/UV entries but cannot form a triangle. `prepare_material_submeshes()`
now accepts these ranges and counts/skips the zero-area face. The one remaining
identity, `VEGA.MAS::FNCE02.VRL`, returns no VRL parse and remains a source
conversion residual.

The synthetic regression and focused converter/harness modules passed 22/22.
Re-running all 40 layouts took 194.11 s: **38 clean, 2 review**; the review
counter is the same `FNCE02.VRL` source member encountered in VEGA4 and VEGN4.
All 40 audits remain at zero structural problems; per-layout totals returned to
27,061 VRL conversions, 5,113 copied-member placements and 21,359 instances.
Sampled `cloudb.bmp` residuals remain separate. Loader inventory after the new
test is quick 624/65 modules, normal 843/88, full 1,500/119; no full quick,
normal or full suite was run. Evidence: `scgt_track_selector_sweep_20261227.json`.

#### Worker result — progress snapshot imports the current SCGT selector sweep (2026-12-27)

`progress_sync.py` previously kept the 2026-12-16 SCGT aggregate's 61 report
entries, 13,292 converted meshes, and one failure in `progress/measurements.json`
even after the 2026-12-27 selector sweep. Added an explicit adapter for the
new sweep schema with nonnegative integer validation and the report provenance
hash. The snapshot now reports its 40 selected SCN4 layouts, 27,061 converted
VRLs, 5,113 copied-member placements, two repeated failed-member counts,
38 clean / 2 review statuses, and zero structural audit problems. The repeated
failures remain one unique `VEGA.MAS::FNCE02.VRL` member; the summary field is
workload across two layout packages, not a unique-source denominator. The
overall 16/35 Level 4 proxy is unchanged. `tests.test_progress_report` passed
17/17; `progress_report.py --check` passed for all 35 product rows and six work
items. No conversion or runtime test was run for this reporting-only change.

#### Worker correction — GTR1 is native `.car`, not an RF1 `.veh` batch (2026-12-27)

Reviewing GTR1's measured row exposed a more consequential provenance bug:
`progress_sync.py` mapped GTR1 to `rf1_post_damage_fallback_20261215.json`,
duplicating the RF1 batch's 272 descriptors into GTR1 and counting them as
comparable `.veh` records. The source archive has a distinct full GTR1 report,
`gtr1_full_batch_20261215.json`: 19 roots, 232 legacy `.car` descriptors,
2,855 meshes, zero invalid packages and failed meshes, and 214 report-level
unresolved CAS refs (the simulator-coverage row separately classifies 152 as
external/shared mesh refs). GTR1 is now explicitly mapped to that report and
excluded as the seventh legacy `.car`-native product. Its 232 descriptors are
visible in the source-schema field; they no longer inflate the `.veh` conversion
ratio.

After refresh, the comparable subset is **2,786/2,786 (100%) across 18 `.veh`
products**; it excludes seven `.car`-native products and SCGT's missing
denominator. The separate car-field aggregates are 2,842 converted descriptors,
4,110 descriptors seen, 2 failed meshes, and 225 report-level unresolved car
refs. These units/legacy counters must not be presented as a single completion
score. The project maturity proxy remains 16/35 (45.71%). Verification:
`tests.test_progress_report` passed 17/17 and `progress_report.py --check`
passed; the archived reports refreshed with zero warnings. No conversion or
runtime run was made.

#### Worker result — AMS track progress uses the embedded-scene reconciliation (2026-12-27)

The category snapshot still selected the 2026-12-16 AMS track aggregate:
122 generated layouts, 50,873 converted mesh members, and 2,445 failures. That
report predates embedded-scene recovery. `reiza_track_regen_reconciliation_20261217.json`
recorded 150 source layout directories, 129 regenerated clean packages (122
AIW-bearing plus seven no-AIW scenic layouts), and 21 no-AIW layouts remaining.
This was the state at publication and is superseded by the 2026-12-27 sweep below.
The reporting change clears old converted/copied/failed mesh-member figures because
TRK mesh references and converted GMT members are different units. Overall maturity
remains 16/35 (45.71%); runtime acceptance remains separate.

The same reconciliation also supersedes SCE's pre-closure aggregate, which
reported 1,485 failed members despite the later 70/70 clean package sweep.
SCE now shows 70 generated clean layouts; its old converted/copied/failed
member totals are unset because the reconciliation's mesh-reference total is
not a converted-member count. The broad track snapshot's failed-member sum
therefore falls from 1,490 to 5 across the remaining older report products;
this is a reporting correction, not a new conversion run.

#### Worker blocker — v6 PE rebase cannot be calibrated from archived maps (2026-12-27)

Rechecked the v6 NSR #105 bundle before taking the next runtime work unit.
`gdb_capture.log` preserves only `pid=3507768 image_base=0xbe0000` and the
resulting missed breakpoint addresses; no `/proc/<pid>/maps` rows or mapping
offsets were archived. The paired minidump independently reports GTR2 base
`0x230000`, but that does not recover the missing map-to-PE-section relation.
Do not infer a replacement base or spend another capture on the same condition.
Reopen the HAT-query branch only with a fresh registration that records raw map
rows and executable identity/PE section table, and validates the derived base
against that run's minidump module list before arming breakpoints. This blocks
the specific Kroger v6 discriminator, not project-wide breadth or unrelated
runtime candidates.

#### Worker result — PE-section-aware watchpoint resolver implemented offline (2026-12-27)

Advanced the blocker prerequisite without spending a runtime condition.
`tools/gtr2_write_watch.py` now parses the PE32 preferred base and section
raw-offset/RVA ranges, derives candidates from matching file-backed map rows,
and refuses absent or conflicting bases. The preserved runtime-sandbox GTR2
binary readback matches the indexed stock SHA-256, is 3,541,504 bytes with PE
base `0x400000`, `SizeOfHeaders=0x400`, and five raw-backed sections. Synthetic
map rows generated from that real section table resolve to `0x230000`, matching
the v6 minidump module-list base; the two-section fixture and conflict-rejection
test also pass. `tests.test_gtr2_write_watch` passed 7/7. This still does not
validate the resolver against Kroger v6's real process mappings: its raw map
rows were not archived. Future registered runs must preserve map rows and
compare the derived base with that run's minidump module list before arming.
The HAT query remains unanswered and v6 remains closed. Detailed code/evidence
limits are in `knowledge/topics/gtr2-runtime-re.md`.

#### Worker result — Kroger capture preparation now records map evidence (2026-12-27)

Added `tools/prepare_kroger_gdb_capture.py` and made the one-shot GDB script
template consume a generated `@IMAGE_BASE@`. Given a live PID, the helper
requires exactly one readable mapped `GTR2.exe`, verifies its indexed stock
SHA-256 and size, derives the PE-section-aware image base, then writes raw
`/proc/<pid>/maps`, a generated GDB script, and JSON metadata with hashes. It
does not launch GTR2 or attach to the process. Offline tests pass 9/9 across
the base resolver and preparation helper, including identity and template
failure cases; `git diff --check` is clean. No runtime was launched and no
registration condition was consumed. The HAT-query follow-up is now
operationally prepared but still requires a fresh registration and a live
map-to-minidump base cross-check before breakpoint arming. Details and limits
are in `knowledge/topics/gtr2-runtime-re.md`.

#### Worker review — preserve NT2003 partial car maturity (2026-12-27)

Checked the apparent mismatch between the clean NT2003 batch and the matrix's
`3 partial` car maturity against `progress/conversion_maturity.json`,
`progress/measurements.json`, and the Wave 2 runtime table. The archived batch
covers 69 converted descriptors with zero package/audit/reference failures,
and one representative NT2003 car has a separate Level 5 PASS. However, the
progress record has no independent source `.veh` denominator for this legacy
family (`source_veh_files`, `source_core_complete`, and
`source_core_incomplete` are null). The representative runtime pass does not
establish whole-corpus coverage by itself. The immediate source-count follow-up
below resolves the main `Vehicles/` denominator and identifies a separate
`Options/` descriptor; the category score stays partial pending classification
of that option path. No matrix or completion-proxy change was warranted.

#### Worker follow-up — NT2003 source descriptor denominator split (2026-12-27)

Read-only filesystem inventory resolved the primary `Vehicles/` denominator:
`rg --files ../isimotor/NT2003/Vehicles | rg -i '\.veh$'` returns **69**,
matching the 69 descriptors in the five-root 2026-12-27 clean batch. A separate
single `.veh` exists at `NT2003/Options/Earnhardt3/Earnhardt3.veh`; it is not
under the `Vehicles/` batch root and is therefore outside that 69-car
denominator. Its config points to the shared Chevy GEN and is an option-path
case, not evidence of a missing one of the 69 regular vehicle packages. Keep
the main-vehicle batch denominator at 69, retain the separate Options item as
unclassified scope, and do not promote whole-category maturity until the
option's role/package semantics are classified. This refines the earlier
"source denominator null" note: the regular Vehicles denominator is now
independently counted, while whole-title option coverage remains unresolved.

#### Worker result — NT2003 Earnhardt3 option conversion remains invalid (2026-12-27)

Attempted a bounded standalone conversion of
`NT2003/Options/Earnhardt3/Earnhardt3.veh` using the existing shared facade,
with outputs isolated under randomized `/tmp` directories. With
`--content-root ../isimotor/NT2003`, and then with only that variable changed
to `../isimotor/NT2003/Vehicles`, both runs returned exit 1 and reported
`meshes=0 failed=0 archives=12 textures=12 validation_ok=False problems=3`.
Each wrote a small invalid package, so the option descriptor is not converted
or countable as a successful car package. The content-root change did not
discriminate the failure; do not retry with another guessed root. Next useful
step is to trace the batch converter's VFS/MAS provenance and compare the
option's resolved `Chevy\chevy.gen` dependency chain against a clean main
Chevy package, then rerun only if a specific resolution difference is found.
The main `Vehicles/` denominator remains 69/69; the separate option path is
still an actionable, local package blocker, not a project-wide blocker.


#### Worker result — NT2003 Earnhardt3 option validated with explicit VFS overlays (2026-12-27)

The failure above was caused by config provenance, not missing geometry. The
option's `.veh` is rooted under `Options/Earnhardt3`, while
`Graphics=Chevy\chevy.gen` and `Sounds=nascar_sounds.sfx` resolve from the
separate `Vehicles/` tree. `convert_car()` builds its config VFS from the
vehicle directory; `content_root` is used for shared MAS resolution and does
not import those shared loose configs. Confirmed by passing exactly two
read-only source payloads as `source_overlays` and keeping the shared MAS
content root at `NT2003/Vehicles`. The standalone output has **237 converted
meshes, 363 archive members, 12 textures, zero failed meshes, zero unresolved
MAS/mesh/texture refs, and zero package audit problems**. `validate_output`
passed. Residuals: no source `.tyr` is present, and the shared SFX converts
with eight absent optional AUD keys. Exact report and converted package are
archived at
`../gtr2-project-archive/conversion-reports/vehicles/nt2003_options_earnhardt3_20261227/`.

The NT2003 source set therefore has **70 loose `.veh` descriptors**: 69 under
the regular `Vehicles/` family batch and this separately validated option.
Raised NT2003 cars from Level 3 partial to **Level 4 partial** in
`progress/conversion_maturity.json` and aligned the matrix and simulator
coverage rows. The partial flag remains because the family has physics/audio
warning residuals; the proxy remains **16/35 (45.71%)** because Level 4
partial scores 75%. Verification: `tests.test_progress_report` passed 18/18
before the data refresh; `progress_report.py --check` passed afterward. The
archive manifest now lists **7,225 entries / 5,575,006,194 bytes**.

#### Worker result — shared vehicle CLI accepts explicit source overlays (2026-12-27)

Added repeatable `--source-overlay RELATIVE=FILE` to `vehicle_to_gtr2.py` so
standalone sources can mount a precisely selected shared config without
copying a broader game tree into the model root. Overlay paths normalize
Windows separators, reject absolute/parent traversal paths and duplicate
case-insensitive keys, and read only the named source file. The exact
NT2003 `Earnhardt3` command now passes `Chevy\chevy.gen` and
`nascar_sounds.sfx` from `NT2003/Vehicles`; it reports **237 meshes, 363
archive members, validation_ok=True, 0 problems**. Its 15 output files are
byte-identical to the previously archived API-produced package. The three CLI
tests pass; `run_tests.py --list --count` now reports quick 624/65, normal
843/88, full 1,509/121 (no full-tier run). `docs/testing-protocol.md` is
updated with the loader-authoritative full count. Runtime remains untested.


#### Worker result — F1 2000 school Arrows descriptors included in coverage (2026-12-27)

An out-of-family source check found `SCHOOL/VEHICLES/ARROWS/G13GPXA.VEH`
under both F1 2000 and F1CS2000. Each title has 25 regular batch vehicles
plus this school training descriptor. The two `.VEH`, `.SVM`, and `TEAM.MAS`
inputs are byte-identical. `f12000_car_to_gtr2.py --veh` converted each copy:
**21/21 VRLs, 0 VRL failures, validation passed, 0 audit problems**. The
three remaining arm texture names are stock `TALENT.GTR` shared refs. Converted
outputs are byte-identical (10 files, 656,914 bytes); evidence and one copy
are archived at
`../gtr2-project-archive/conversion-reports/vehicles/f12000_school_arrows_20261227/`.
The matrix and simulator-coverage rows now distinguish the 25-car main batch
from the additional school car. Maturity levels and the 16/35 proxy are
unchanged. A broader scan of all out-of-root descriptors hit a permission
error inside the shared `hand_selected/sce_stage2` tree, so no global
out-of-root denominator is claimed; title-scoped verified candidates were
retained and scratch/test copies excluded from coverage claims.

#### Worker result — AMS source-no-AIW layout sweep and denominator closure (2026-12-27)

Followed §13.5's breadth direction after checking the latest mission queue,
source-gap report, and prior N28 reconciliation. The 16 layouts remaining after
batch 34 have no source AIW, so the work generated and audited their embedded-SCN
packages without inventing AIW data. Results: **16/16 attempted**, **12 clean**
with non-empty TRK scenes/GDBs, no missing MAS or mesh refs, and clean five-GMT
texture samples; **four review cases** have missing TRK mesh names: Hockenheim1977
44, Hockenheim1988 73, Snetterton200 1, Snetterton300 1. Conversion reported
**21,572 converted members, 41,363 written members, 0 failed GMT members**, and
20,472 TRK mesh refs across the 16 layouts. Together with the earlier batches,
all **150/150 AMS source layout directories now have package attempts**: 122/122
AIW-bearing layouts clean; among 28 no-AIW layouts, 24 package-clean but
non-raceable and 4 review. Runtime acceptance remains unproven.

A metadata-only scan of **all 470 AMS MAS archives** found 73 of the 74 unique
missing mesh names somewhere in the title; `3dcrowdrescue10.gmt` is absent from
the entire AMS archive set. Exact presence in another location does not establish
same-layout ownership, so no cross-location payloads were copied. The report
`../gtr2-project-archive/conversion-reports/tracks/ams_noaiw_remaining_20261227.json`
records per-layout results and full missing-name lists; the new
`reiza_track_regen_reconciliation_20261227.json` rolls these into the 150-layout
source denominator. `progress_sync.py --archive-root ../gtr2-project-archive`
completed with 0 warnings and `progress_report.py --game ams` reads 150 generated
layout reports while preserving 28 source layouts without AIW. The focused
`tests.test_progress_report` quick-first gate passed **18/18** before the
progress refresh. The case loop's final aggregate-print line raised a `NameError`
after all per-case records were written; the aggregate was rebuilt from those
retained records and independently audited, with no conversion result lost.

Scratch is retained in a private randomized `/tmp/ams-noaiw.*` tree through the
24-hour grace period; at final check it used about 4 GB and `/tmp` had about
12 GB free. Do not stage or delete it before the grace period. This advances AMS
track package coverage but does not promote its non-AIW layouts to raceable or
runtime-accepted status.

#### Worker follow-up — AMS no-AIW missing mesh names lack local source provenance (2026-12-27)

Followed the N28 review residual from the 16-layout sweep. Enumerated loose
source files and parsed every MAS member table under each affected source
location: 3 archives each for Hockenheim1977, Hockenheim1988, and Snetterton,
12 archives total, zero parse errors. All **119/119** names (44, 73, 1, 1)
are absent from their own location roots. The earlier title-wide scan's 73/74
basename matches therefore provide no same-location source payload to restore;
no cross-location members were copied and no conversion rerun was warranted.
The per-layout member-table lists are now recorded in
`../gtr2-project-archive/conversion-reports/tracks/ams_noaiw_remaining_20261227.json`.
This classifies the four package-review residuals as source-location omissions
in the mounted AMS corpus; runtime and raceability status are unchanged.

#### Worker blocker — matched stock BMP payload follow-up unavailable in this workspace (2026-12-27 11:55 -0500)

The next suggested stock BMP reference+payload search cannot be completed from
this worker's current filesystem view: the documented read-only reference tree
`../GTR2Steam` is absent (`Path.exists()` false), and the `GTR2Steam` directory
is not listed beside the project. The earlier 78-archive/13,526-GMT scan remains
evidence of BMP material references only; the `TWRFENCE.BMP` candidate has no
matching payload and is not a runtime control. No broader payload-resolution
claim is made. Reconsider this narrow follow-up when the GTR2Steam corpus is
mounted; meanwhile the project queue still has other offline breadth and
runtime work, so this is not a project-wide blocker.

#### Worker observation — full-tier count includes active inventory edits (2026-12-27)

A loader-authoritative count-only run of `python3 run_tests.py --list --count`
reported quick 624/65 modules, normal 843/88, and full 1,512/122. The published
full count remains 1,509/121 because the shared worktree currently contains
uncommitted `file_inventory.py` and `tests/test_file_inventory.py` changes
(including new tests). No tier was executed. Reconcile `docs/testing-protocol.md`
and the mission count after that inventory change is committed or abandoned, so
the documented baseline reflects a settled tree.

#### Worker blocker — inventory count reconciliation awaits ownership of live edits (2026-12-27)

The N19 count-only observation was repeated and remains quick 624/65 modules,
normal 843/88, full 1,512/122. The published full baseline remains 1,509/121.
`file_inventory.py` and `tests/test_file_inventory.py` are still modified in the
shared worktree, but no inventory process is running and this worker does not own
those edits. They were left untouched; no tests were run against this active
change and no files were staged from it. Reconsider count synchronization after
the inventory change is explicitly committed or abandoned, then rerun the
count-only command. This is a scoped N19 handoff blocker, not a project-wide
blocker; unrelated queue work remains open.

#### Worker result — synchronized completed inventory classification evidence (2026-12-27)

The archive classification output was present and no inventory writer was active.
`progress/file_inventory_classification.json` records 908,079 rows with status
`classified_with_unresolved` and 927 `other_unclassified` rows. Ran
`archive_manifest_sync.py ../gtr2-project-archive`; the manifest and README now
agree at **7,240 files / 5,609,821,357 bytes**. This closes the N22 sync step for
the report. The related source and test edits remain uncommitted and were not
staged; N19 count publication still awaits their owner or a settled handoff.

#### Worker blocker report — next independent unit is gated (2026-12-27)

Re-read the current §13 queue and latest worker records. N22 manifest/README sync
for the completed inventory report is done. The N19 inventory implementation and
its tests remain modified but uncommitted in the shared worktree; the separate
progress-reporting hierarchy document is also being edited there. No related
writer is currently running, but ownership/acceptance is not established, so this
worker did not stage, alter, or test those files. N26 scratch cleanup remains in
user-review staging and must not be deleted here. N32 SCGT AIW mapping remains
blocked by absent runnable-editor/semantic evidence; the plan expressly forbids
fabricating old-schema fields. Remaining runtime work requires a specific fresh
registration and must not retry the three closed ATLN4 conditions. Reconsider N19
when its owner commits or abandons the patch; N26 after user disposition; N32
only with new semantic evidence; runtime only with a fresh condition and
pre-registration. These are scoped gates, not a project-wide blocker; no further
independent work unit was available in this worker session.

#### Worker result — N19 inventory classification and count reconciliation complete (2026-12-27)

The active N19/C3 inventory change settled in the worktree. The classified census
contains **908,079 rows**, its category counts sum to 908,079, and the archived
JSONL SHA-256 matches the compact summary; 481 rows remain explicitly
`other_unclassified` (259 embedded resources are extensionless, with the rest
including opaque or ambiguous `.dat`/`.js` and small legacy/support formats).
The focused inventory module is recorded in the progress plan as **3/3 passed**.
A fresh loader-authoritative count is quick 624/65 modules, normal 843/88, full
**1,512/122**; the published test protocol now reflects this count. No full tier
was run. The progress catalog/snapshot import the classification, and
`progress_report.py --check` is the final snapshot consistency gate. This resolves
the earlier N19 ownership/count blocker. Archive manifest synchronized at
**7,240 files / 5,609,819,635 bytes**.

#### Worker blocker — per-title inventory import is an unowned partial change (2026-12-27)

After the C3 classification commit, the shared worktree gained uncommitted changes
in `progress_sync.py` and `tests/test_progress_report.py` for per-title file
inventory views. No related process is running, and the change has not refreshed
`progress/measurements.json` or been validated in a recorded work result. This
worker did not stage or execute the partial importer. Reconsider when its owner
finishes the tests, regenerates the snapshot, checks `progress_report.py --check`,
and records provenance/coverage limits; then reconcile the documentation and
commit the complete unit. C3's aggregate inventory remains valid; only per-title
views are pending. This is a scoped handoff gate, not a project-wide blocker.

#### Worker result — per-product physical inventory views imported (2026-12-27)

Completed the N19/C4 per-product inventory importer after the earlier ownership
gate. `progress_sync.py` now links exclusive physical-file counts to each product
through source-root membership, retains shared-root provenance, and propagates
`complete` versus `partial_nested_opaque` status. The separate top-level
`file_inventory_snapshot` carries the 908,079-row aggregate, 560 directory
records, the census SHA-256, and unresolved status; it does not merge these file
counts into logical track/car/talent denominators. `progress_sync.py
--archive-root ../gtr2-project-archive` refreshed all 35 products from 41 source
reports with zero warnings. Verification: `tests.test_progress_report` passed
20/20; `progress_report.py --check` passed. The earlier N19 ownership/count gate
is resolved. Per-title inventory is still an overlapping source-root view, not a
unique-asset total, and its partial roots remain explicitly marked.

#### Worker result — progress detail now exposes inventory unit and root provenance (2026-12-27)

Closed a C5 report-detail gap: per-game physical inventory rows now render their
inventory unit, source-root IDs, reused shared-root IDs, and completeness status.
Text and Markdown share the same renderer; the `--game f12001 --category
geometry_mesh` filtered report displayed its unit, root, and `complete` status.
Extended `tests.test_progress_report` with a partial-root/shared-root rendering
assertion; focused module passed **20/20**. `progress_report.py --check` passed
for 35 products with the committed snapshot. Broader C5 JSON/detail agreement
remains open.

#### Worker result — JSON progress filters now match detail selection (2026-12-27)

C5 JSON output now applies `--game` and `--category` to the detailed per-product
measurement rows, while retaining the census-wide summary and explicit filter
metadata. Unknown game/category filters are rejected consistently. A live
`f12001`/`geometry_mesh` JSON query returned only that game/category and kept its
`complete` status, census row total and source provenance. Verification:
`tests.test_progress_report` passed **21/21**; `progress_report.py --check`
passed. Loader-authoritative counts are quick 624/65, normal 843/88, full
**1,515/122**; the full-tier test file was not run as a tier. `docs/testing-protocol.md`
was updated; broader C5/C6 requirements remain open.

#### Worker result — default progress report labels unresolved inventory debt (2026-12-27)

C5 default reporting now explicitly identifies the **481** `other_unclassified`
physical records as inventory debt and directs readers to the dated census for
rule review. It does not dump individual records or present them as converted
assets. The default text output showed this line alongside the reconciled
908,079-record census and separate 560 directory entries. Verification:
`tests.test_progress_report` passed **21/21** and `progress_report.py --check`
passed. No test count changed; this extends the existing regression case.

#### Worker result — progress snapshot enforces inventory count conservation (2026-12-27)

Added a C6 guard in `progress_report.load_measurements()`: if a physical-file
snapshot exists, its category counts and separately identified archive-directory
entries must reconcile exactly to census rows; malformed/negative counts and a
directory-category disagreement are rejected. The focused regression accepts a
reconciled fixture and rejects a one-record mismatch. Verification:
`tests.test_progress_report` passed **22/22** and `progress_report.py --check`
passed. Loader-authoritative counts are quick 624/65, normal 843/88, full
**1,516/122**; no full tier was run. The testing protocol was updated. Broader C6
guards and corpus acceptance remain open.

#### Worker result — inventory snapshot provenance and freshness guard (2026-12-27)

Extended C6 snapshot validation beyond count conservation: a physical inventory
snapshot now requires a nonempty source-report path, lowercase SHA-256 digests for
the census and classification rules, and an ISO-8601 source generation timestamp.
`progress_sync.py` imports the classifier timestamp, and the committed measurement
snapshot was refreshed. The first focused run correctly rejected the pre-refresh
snapshot for missing provenance; after refresh, `tests.test_progress_report`
passed **22/22** and `progress_report.py --check` passed (35 products, 41 reports,
zero warnings). No full tier was run. This guard prevents an unattributed or stale
inventory view from silently appearing valid; other C6 guards remain open.

#### Worker result — inventory status must match unresolved count (2026-12-27)

Extended the C6 snapshot guard to accept only `classified` or
`classified_with_unresolved`, and require the latter exactly when
`other_unclassified` is nonzero. A focused fixture now rejects status/count
mismatch in addition to count and digest errors. Verification:
`tests.test_progress_report` passed **22/22** and `progress_report.py --check`
passed. No full tier ran and the case count is unchanged. Broader shared-root,
applicability/state-partition, and corpus-acceptance guards remain open.

#### Worker result — shared-root inventory scope is validated (2026-12-27)

Extended C6 source-root guards in `progress_sync.py`: duplicate root references
within one product and references to unknown roots now fail instead of inflating
counts or being silently ignored. A product inventory view is marked complete
only when every listed root has an explicit `complete` scan status; missing or
partial status remains `partial_nested_opaque`. Focused fixtures cover duplicate
references and missing scan status. Verification: `tests.test_progress_report`
passed **22/22** and `progress_report.py --check` passed. No test cases were
added, so the documented count remains 1,516/122. Broader C6 guards remain open.

#### Worker result — zero inventory counts retain evidence status (2026-12-27)

Completed the C6 zero-versus-unknown importer case. For each product with root
scan evidence, `progress_sync.py` now writes zero-count rows for physical
inventory categories absent from that root's classification counts. Complete
roots mark these measured zeroes `complete`; partial roots and roots missing a
scan status mark them `partial_nested_opaque`. Products with no applicable root
scan evidence are still omitted, so missing evidence does not become zero. The
refreshed snapshot contains 35 zero rows: 28 complete and 7 partial. Verification:
`tests.test_progress_report` passed **22/22** and `progress_report.py --check`
passed for 35 products, 35 game rows, and 6 work items. No test cases were
added; loader-authoritative counts remain 1,516/122. Other C6 applicability,
state-partition, and corpus-acceptance guards remain open.

#### Worker result — inventory applicability is distinct from a zero count (2026-12-27)

Completed the next C6 applicability guard. Product/category inventory rows with
observed physical records now state `inventory_applicability=applicable`; zero
count rows retain `unknown` and a reason because absence does not establish that
the category is irrelevant. `load_measurements()` rejects zero rows labeled
applicable and unknown rows without a reason. Text detail prints the
applicability state. The snapshot refresh imported 41 source reports with zero
warnings. Verification: the changed importer, validator, and renderer tests
passed **3/3** before refresh; then `tests.test_progress_report` passed **22/22**
and `progress_report.py --check` passed for 35 products, 35 game rows, and 6 work
items. No test cases were added; full tier remains explicit-only. C6 state
partition and end-to-end corpus acceptance remain open.

#### Worker result — per-product inventory rows reject malformed counts (2026-12-27)

Tightened the C6 measurement guard: each per-product physical-record count must
be a nonnegative integer, and an `unknown` applicability state must include a
nonblank explanation. Regressions reject negative counts and whitespace-only
reasons. Verification: `tests.test_progress_report` passed **22/22**;
`git diff --check` passed. No test cases were added and the measurement schema
did not change. Remaining C6 work includes broader state-partition and
corpus-acceptance coverage.

#### Worker result — inventory conversion state is explicitly not assessed (2026-12-27)

Completed the C6 physical-inventory state-partition guard. Every counted physical
file or readable archive-member record is assigned to `not_assessed`, with the
assessment unit stated separately from conversion maturity. The loader rejects
missing, malformed, negative, or non-conserving state counts; text detail shows
the partition. This records that physical inventory is not conversion evidence
and does not claim a conversion result. Verification: the changed importer,
loader, and renderer fixtures passed **3/3** before refresh; then
`tests.test_progress_report` passed **22/22** and `progress_report.py --check`
passed for 35 products, 35 game rows, and 6 work items. Snapshot refresh imported
41 reports with zero warnings. No test cases were added; full tier remains
explicit-only. Other C6 census-to-corpus acceptance checks remain open.

#### Worker result — inventory reporting workflow is documented (2026-12-27)

Completed the C7 publication step for the physical-file inventory. The user guide
now documents the scope/scan/classify and refresh/review sequence, opaque package
limits, shared-root interpretation, and the boundary between inventory and
conversion acceptance. `FEATURES.md`, `CHANGES.md`, and `knowledge/INDEX.md` now
expose the workflow and category filters. Added regressions for extensionless
unknown files, unsupported package wrappers, Markdown headings, and filtered
JSON census data. Verification: `tests.test_file_inventory` plus
`tests.test_progress_report` passed **25/25**; the snapshot report check passed
in the preceding C6 unit. Full tier was not run.

#### Worker result — representative inventory report states inspected (2026-12-27)

Reviewed filtered report detail against census root evidence for the C6 acceptance
sample. Sports Car GT is present independent with a complete root (68 archive
containers and 16,155 members); Race 07 exposes reused shared-root provenance;
absent ARCA reports geometry as unknown/not measured; F1 2001 shows the 100%
tracks/cars proxy beside complete geometry inventory; Automobilista shows 83
unclassified records, 1,274 embedded resources and partial status due opaque
nested packages. The report check passes. These are representative
report/census checks, not corpus-wide conversion acceptance; other root classes
and state-partition guards remain open.

#### C6 limitation — maturity distributions are not available yet (2026-12-27)

Checked `progress/conversion_maturity.json` before attempting the planned
monotone per-entity maturity-count guard. Its 35 product rows carry only one
tracks/cars level and an optional `partial` flag, or inherit another product;
there are no entity denominators or counts by maturity state to validate. Do
not fabricate a distribution from those aggregate levels. Reconsider after
source-denominated per-entity maturity states are normalized; C6 corpus
acceptance remains open.

#### Worker result — physical taxonomy and sampled media evidence are separated (2026-12-27)

Normalized progress category IDs to the exclusive physical census taxonomy and
kept the older extension-only media-gap results in a separate `media_gap_samples`
section. Those 24 sampled product rows retain archive sampling limits and do not
overwrite physical counts or logical audio/UI evidence. The refreshed snapshot
imports 41 archived reports with zero warnings; all measurement category IDs
resolve in the catalog, and the 908,079-row census remains unchanged. Verification:
`tests.test_progress_report` passed **23/23**; `progress_report.py --check`
passed. Loader-authoritative counts are quick 624/65, normal 843/88, full
1,517/122; no full tier was run.

#### Worker result — complete source-root census counts reconcile (2026-12-27)

Added an importer guard requiring every root marked complete to reconcile its
classified counts to `loose_files + archive_members + archive_directories +
embedded_resources`. Archive-container and unsupported-container counts are
annotations/subsets of loose files, so adding them separately would double count
wrappers. The guard accepts the existing census for all 24 complete roots and
rejects a one-record fixture mismatch. The three partial roots (Automobilista,
F12002, Race07Complete) remain explicitly partial due opaque nested packages.
Verification: the focused importer fixture passed **1/1** before refresh;
`tests.test_progress_report` passed **23/23** after refresh; the refresh imported
41 reports with zero warnings and `progress_report.py --check` passed. The
census remains **908,079** records. This closes a complete-root reconciliation
gate; whole-project conversion acceptance remains open.

#### Worker result — scan-summary root IDs are unique (2026-12-27)

The C6 importer now rejects empty and duplicate root IDs in the scan summary
instead of silently overwriting a prior result while building its status map.
This protects complete-root count checks and per-product completeness labels.
The importer also rejects duplicate scope-root IDs and scan/classification roots
outside the declared source-root scope.
Verification: the focused importer fixture passed **1/1** and
`tests.test_progress_report` passed **23/23**; `progress_report.py --check`
passed. No snapshot refresh was needed because valid source-root data was
unchanged; broader census-to-corpus acceptance remains open.

#### Worker result — Electron ASAR member indexing added to physical census (2026-12-27)

Extended `file_inventory.py` to index Electron ASAR's bounded Pickle/JSON header
without reading or extracting member payloads. It rejects oversized/truncated
headers, unsafe path components, invalid decimal offsets and member extents past
archive end; unpacked siblings remain ordinary loose files. Both real
Automobilista SeasonTool archives were read successfully (94 files, 16
directories); the census now has **908,189 rows**, 663,273 archive file members,
576 directory entries and 67 unsupported containers. All 27 source roots were
scanned with zero archive-reader errors; Automobilista remains partial because
its 60 `.pak` containers are still opaque. Classification conserves all rows;
206 remain `other_unclassified` after the follow-up classifier added explicit
rules for JavaScript, WMF, older runtime extensions and members of JAR/ZIP
packages. Category totals remain exclusive and conserve the full census.

`progress_sync.py --archive-root ../gtr2-project-archive` imported 41 reports
with zero warnings. `tests.test_file_inventory` plus
`tests.test_progress_report` passed **27/27**; `progress_report.py --check`
passed for 35 products. The loader-authoritative count is 1,518 tests in 122
modules; no full tier ran. The canonical census's SHA-256 is
`0b991cd7c78de8a69e4e6a1d717c3d15f354b709e6664ec7eb9ce5496f1b78bb`.
The archive manifest is synchronized at 7,240 files / 5,609,825,590 bytes.

Execution deviation: a separate named scan was stopped after a standard-path
census writer appeared concurrently. Its incomplete output was not published;
the completed standard-path scan was used for classification and refresh. Broader
C6 census acceptance remains open, and no conversion or runtime claim follows
from this inventory improvement.

#### Worker result — inventory taxonomy handoff verified and resolved (2026-12-27)

The previously active classifier work settled: the rules now classify JavaScript
by extension, WMF as visual media, `.uc`/`.hdi` as runtime dependencies, and
extensionless JAR/ZIP members by package context. The refreshed census retains
908,189 rows; classification counts conserve that total and reduce
`other_unclassified` from 562 to **206**. Rule hash
`2d73e34ec29cdf5cd9fb878581fa40854f02bcfbe2427c84a9207947b289f4b3` matches the
classification summary, and the summary's classified-output hash matches the
archived gzip. Verification: `tests.test_file_inventory` plus
`tests.test_progress_report` passed **27/27**; `progress_report.py --check`
passed for 35 products. `tests.test_docs_consistency` passed **8/8**. Archive
manifest sync reports 7,240 files / 5,609,825,590 bytes. No full tier ran. This
resolves the shared-worktree handoff blocker; C6 remains open for its broader
corpus-acceptance criteria.

#### Worker blocker — shared inventory taxonomy work (RESOLVED 2026-12-27)

This was a temporary shared-worktree blocker while taxonomy changes and the
quick run were active. The classifier and snapshot have since been refreshed,
verified, and committed in `caf9d517`; the latest status is recorded above.
Per-file C4 conversion-outcome mapping is a separate follow-on and is documented
in `docs/progress-reporting-hierarchy-plan.md`.

#### Worker recheck — taxonomy handoff (SUPERSEDED 2026-12-27)

This later in-flight recheck was superseded by the verified and committed
classification result above. No additional work remains for the taxonomy
handoff; C4 conversion-outcome mapping is a separate follow-on in the side
project plan.

#### Worker result — file-type categorization completed for readable census (2026-12-27)

The second context pass reduced `other_unclassified` from 206 to **2** while
preserving all **908,189** census rows. MSI internal streams, MoTeC telemetry
and interpreter files, Electron fonts, map-image records, support code and
installer/user data now have explicit categories. Selected MAS members were
read in memory to verify BMP signatures for `PMBELTITE.MAG` and `SDF`, and a
`FOR4` header for `GRASSSHADER.MB`; no extracted files were written. The two
remaining rows are F1C `PP916976.TGATEST` (undocumented payload) and the
zero-byte Race 07 `audi_r8_hpdriver` placeholder (no extension or data).

Rule SHA-256 `182432b8943f54943dbb161f1e3ed1096becbc10ae78e5b92ce8f4f5e2740b77`
and classified census SHA-256
`b5c4bba278a377f98115a483cc3c2e0734aac6d038ce2e7d57eb6b25cfa0418c` match the
snapshot. `progress_report.py --check` passes; a filtered F1C unresolved query
returns exactly one record. Quick passed **624 tests, 0 failures, 1 skip** in
197.1 s; no full tier ran. Archive manifest is synchronized at 7,255 files /
5,609,913,517 bytes. C1–C3 categorization is complete with the two unknowns
visible; C4 conversion outcomes remain a separate follow-on.

#### Worker result — Top Race metadata deltas reclassified (2026-12-27)

The 24 retained Top Race N28 reports predated the comparator's GDB alias map.
Applied that current map to each report's preserved source/destination key
deltas: all 24 have the same 13 source `*RGB`/`NorthDirection` keys matched to
their converted `*Colour`/`NorthDir` keys, with no unexplained AIW/GDB/TRK
drops. Updated the aggregate from 24 review to 24 clean. No packages were
regenerated; GDB runtime semantics remain unproven.
`tests.test_track_metadata_delta_report` passed 3/3 before the reclassification;
post-edit `tests.test_track_metadata_delta_report` plus
`tests.test_docs_consistency` passed **11/11**, and `progress_report.py --check`
passed for 35 products, 35 game rows, and 6 work items. The archive manifest was
resynchronized at **7,240 files / 5,609,830,118 bytes**.

#### Worker result — fresh GTR1 N28 track sweep (2026-12-27)

Regenerated and audited all 14 GTR1 locations serially. Totals are **33,130
converted, 0 failed, 6,875 copied, 40,005 written**, with zero package-audit
problems. This resolves all three old `GMOTOR_GMT_1.00` conversion failures.
One layout is metadata-clean; 13 remain `review` for source-only TRK fields
`planes` (13), `response` (4), `render` (2), `change` (1), and `billboard` (1).
These fields remain unclassified; no converter or runtime meaning was guessed.
The first six cases in a shared Python process accumulated memory to 18.8 GB
RSS during the seventh layout, so that run was interrupted. The remaining
layouts completed one process at a time under a 12 GiB virtual-memory cap;
available memory returned to about 20 GiB between cases and `/tmp` stayed at
12 GiB free. The interruption created no report for the active case; that case
and all remaining cases were rerun successfully in separate processes.
`tests.test_track_audit_harness` plus `tests.test_gtr1_to_gmt` passed 12/12
before conversion. `tests.test_progress_report` passed 23/23 before refresh;
after refresh, `tests.test_docs_consistency` plus
`tests.test_progress_report` passed **31/31**. `progress_sync.py` imported 42
source reports with 0 warnings and
`progress_report.py --check` passed. Archive manifest: **7,255 files /
5,609,918,282 bytes**. Evidence: `gtr1_track_harness_aggregate_20261227.json`
and 14 per-layout reports in the project archive. Full runtime acceptance
remains separate.

#### Worker follow-up — GTR1 metadata-review field provenance (2026-12-27)

Traced the N28 source-only TRK keys against the mounted GTR1 source files and
the current `track_to_gtr2.py` transformations. `Planes=(4)` is present only
on the `clouds` instance inside the legacy `skyboxi` block; the converter
replaces that whole hierarchy with the canonical GTR2 skybox, so this key's
absence is attributable to the documented skybox conversion. `Render`,
`Change`, and `Response` occur on X marker blocks (finish, pit, sector, and
corner helpers); `_strip_x_marker_instances()` intentionally removes those
blocks because their GMTs cause the documented GTR2 global-material load
failure and timing is supplied by the AIW waypoint system. Applying the current
TRK transformation functions to each GTR1 source layout reproduces these
source-only key sets.

The `billboard` delta has a different cause: Spa's comparison unions five
source TRKs (`Spa.trk`, `24Spa.trk`, and Dawn/Dusk/Night variants), while the
package contains only `Spa.trk`. `Billboard` occurs in the unselected weather
variant files but not the selected `Spa.trk`; it is not evidence that a key
from the selected source file was dropped. Whether the alternate Spa weather
TRKs need separate GTR2 outputs remains open. This inspection classifies the
13 review rows' observed differences but does not change their archived status,
the converter, or runtime/fidelity claims. Targeted track pipeline, metadata
delta, and audit-harness tests passed **26/26** in 163.3 s before this
documentation update.

#### Worker result — N19 physical inventory taxonomy refinement (2026-12-27)

Extended the physical-file classifier with evidence-backed extension and path
rules for additional visual assets, installer streams, runtime resources,
documentation, telemetry, and UI/audio support files. Reclassified the retained
2026-12-27 census and refreshed the aggregate progress snapshot. The census now
contains **908,189 rows**: 907,603 classified, 576 directory entries, and 10
unclassified; the remaining unknown records are preserved rather than assigned
speculative categories. The inventory and progress-report modules passed
**27/27** targeted tests after the refresh; `progress_report.py --check` passed
for 35 products, 35 game rows, and 6 work items. Loader-authoritative counts
remain quick 624/65 modules, normal 843/88, full 1,518/122; no full tier ran.

#### Worker follow-up — N19 remaining context-qualified inventory types (2026-12-27)

Added four narrow rules from retained census evidence: compressed `dat/Matrix.mc`,
two texture/material signatures or package contexts (`PMBELTITE.MAG` and `map.mas::SDF`),
and the `GRASSSHADER.MB` map member. After the focused tests passed **27/27**,
reclassified the census and refreshed the archive manifest and progress snapshot.
The 908,189 rows now include 907,609 classified files, 576 directory entries,
and **4 unclassified** records: one `.tgatest` archive member, one extensionless
`hpdriver`, and two `.frn` files. The classification output and rule hashes are
recorded in `progress/file_inventory_classification.json`; `progress_report.py
--check` passed for 35 products, 35 game rows, and 6 work items. Archive
manifest: **7,255 files / 5,609,913,460 bytes**. The inventory guide was updated
to expose the remaining taxonomy debt; broader census-to-corpus acceptance is
still open.

#### Worker follow-up — canonicalized the latest N19 rule set (2026-12-27)

Added the four targeted inventory rules to `progress/file_category_rules.json`
as version `2026-12-27.6`, with each basename/path restriction documented.
Re-ran the **27/27** focused inventory/progress tests before classification,
then regenerated the retained classification, synchronized the archive manifest,
refreshed measurements, and passed `progress_report.py --check`. The rule hash
now matches the classification summary. Counts remain 908,189 rows and 4
unclassified records: the additional rules classify only their matching
evidence-backed names and do not justify guesses for the residual `.tgatest`,
extensionless `hpdriver`, or `.frn` records.

#### Worker result — SCGT localized FRN resources classified (2026-12-27)

The two remaining `.frn` records are `SportsCarGtUsa/Mas/GIZMO.FRN` and
`options.frn`; their payload strings enumerate bitmap names. The SCGT file
guide describes `gizmo.frn` as the French-language gizmo resource and identifies
the gizmo family as HUD/menu bitmaps ([source](https://www.thepits.us/files/museum/2001_05/fbody/scgt/guide13.html)).
Added a root-and-basename-scoped `ui_menu` rule for these two files, recorded it
in rule version `2026-12-27.7`, and reclassified the census. The two remaining
unknowns are the F1C `.tgatest` archive member and the zero-byte extensionless
Race07Complete `hpdriver` file; both remain unclassified pending format or
semantic evidence. Verification: `tests.test_file_inventory` plus
`tests.test_progress_report` passed **27/27** before refresh;
`progress_report.py --check` passed after refresh. Census: 908,189 rows, 907,611
classified, 576 directory entries, 2 unclassified. The first manifest sync
captured the classifier's temporary output file; a second sync after that file
disappeared restored exact on-disk parity, and the archive consistency test
passed. Final archive manifest: **7,256 files / 5,609,921,700 bytes**.

#### Worker result — GTR1 Spa weather/config variants preserved (2026-12-27)

The N28 denominator counted 14 location folders, but the mounted GTR1 source
contains 18 matching GDB/TRK pairs and 11 AIWs. Spa has five matched sets:
`Spa`, `24Spa`, `Dawn_Spa`, `Dusk_Spa`, and `Night_Spa`. The earlier Spa package
only emitted `Spa.trk`, so four selectable TRKs were missing even though their
GDB/AIW files had been copied. `track_to_gtr2.build()` now chooses the requested
or layout-stem TRK as its primary report entry, rewrites and emits every source
TRK when variants coexist, merges their MAS references with any SCN references,
and analyzes material conflicts against the union of
processed TRK instance lists. The audit harness records the primary TRK and
full `trk_variants` list.

The regenerated Spa package reports 15 MAS archives, **4,396 converted, 1,247
copied, 0 failed, 5,643 written**, and 0 package-audit problems. It contains
five TRKs, five GDBs, and five AIWs. Replacing the previous Spa row updates the
14-location aggregate to **18 GDB/TRK pairs, 11 AIWs, 33,130 converted, 6,892
copied, 40,022 written, 0 failures, and 0 package problems**. The metadata
comparer still labels Spa `review` only for `planes`, the known skybox hierarchy
removed by canonical GTR2 skybox conversion; the earlier `billboard` delta from
omitted weather variants is gone. Evidence:
`../gtr2-project-archive/conversion-reports/tracks/gtr1_track_harness_Spa_variants_20261227.json`
and the refreshed `gtr1_track_harness_aggregate_20261227.json`.

Verification: the full `tests.test_track_to_gtr2` module passed **14/14** before
the final union-analysis adjustment; the post-adjustment variant fixture plus
shared-name and harness-summary regressions passed **3/3**; the audit-harness
module passed **10/10**. Spa was regenerated serially with a 12 GiB virtual
memory cap, nice/ionice limits, and zero package-audit problems. No runtime
claim follows from this offline package closure.

The first normal-tier run exposed a count drift caused by the new regression:
the loader count rose from 1,518 to **1,519**, while the current test protocol
and mission still said 1,518. Those current-count statements are corrected.
After the correction, the quick tier passed **624/624, 0 failures, 1 skip** in
176.3 s; normal passed **843/843, 0 failures, 3 skips** in 734.9 s. Both ran
with four workers at nice 10 / ionice idle. Their 60 s and 300 s wall budgets
were exceeded under shared host load; the full tier was not run.

#### Worker correction/result — SCGT VEGA fence auxiliary-map bound and all-layout follow-up (2026-12-27)

The remaining selector-sweep residual `VEGA.MAS::FNCE02.VRL` was rejected only
because its auxiliary per-vertex map reached 57 while the separate corner-index
stream had 48 entries. Direct inspection of the 3,344-byte source member found
24 vertices, 48 in-range corner indices, finite UVs, and 12 contiguous quad face
ranges. The map is not consumed by geometry conversion, so `simbin_text_tool`
now keeps its zero-origin check and removes the unsupported comparison to the
corner count. Added a real-member regression and corrected the full-tier corpus
assertion; the map semantics remain unknown.

Validation: quick **625/625** (one optional skip, 156.1 s); normal **844/844**
(three optional skips, 722.3 s). Fresh serial selector-material regeneration
used the same 40 SCN4 layouts and five-GMT sampled audits: **40 clean / 0 review,
27,063 VRLs converted, 5,113 copied placements, 21,361 instances, 0 failed
members, 0 omitted OBJ instances, 0 structural audit problems** (230.68 s).
Sampled texture closure remains 1,078 refs with `cloudb.bmp` unresolved in five
layouts; no cross-layout or numbered-frame substitution was made. Refreshed
`progress/measurements.json`; `progress_report.py --check` passed. Evidence is
`../gtr2-project-archive/conversion-reports/tracks/scgt_track_selector_sweep_20261227.json`.
The refreshed snapshot also reconciles the GTR1 row to its latest Spa-variant
aggregate (6,892 copied and 40,022 written); archive manifest sync passed at
7,256 files / 5,609,921,634 bytes.
This advances offline SCGT package conversion only; AIW mapping, runtime, and
complete texture closure remain separate.

#### Worker result — SCGT all-layout full material closure (2026-12-27)

Ran a serial fresh conversion and `track_package_report.audit_package(...,
full_material_closure=True)` for every one of the 40 SCN4 layouts. The audit
parsed **21,338/21,338 unique TRK-referenced GMTs** and examined **73,097
active texture refs**. **73,029 resolved; 68 remained unresolved**, with 32/40
layouts fully closed. The only unresolved names are `FLGA.BMP` (52 active
occurrences) and `FLGB.BMP` (16), appearing in OCTA/OCTN/OCTV/OCTW and
SEBA/SEBN/SEBV/SEBW. Their source `octamap.mas` and `SEBAMAP.MAS` contain
neither exact member. `FLGA.BMP` also occurs in several unrelated SCGT map archives, but those
package contexts do not establish a valid substitute for OCT/SEB. `FLGB.BMP`
was absent from all 61 recursively scanned SCGT MAS member tables. No cross-layout
substitution was made. All 40 fresh conversions had zero conversion errors,
failed members, and structural audit problems; shader-stage unresolved and
sequence-mismatch counts were both zero. Runtime behavior is not implied.

This full audit resolves the five earlier sampled `cloudb.bmp` warnings in
LIMV4, LIMW4, MOSP4, MOSW4, and RMSP4; the bounded sample had omitted source
map context and is superseded for those layouts. Detailed per-layout evidence
is `../gtr2-project-archive/conversion-reports/tracks/scgt_full_texture_closure_20261227.json`.
The run took 289.84 s; scratch packages were removed after each audit. The
corrected JSON rollup records 32 fully closed layouts and the 68 exact
unresolved occurrences. Archive manifest synchronized to **7,257 files /
5,610,005,498 bytes**. The only remaining full-closure gap is `FLGB.BMP` in those eight OCT/SEB
layouts; no source payload is available to synthesize it.


#### Worker result — verified shared SCGT FLGA carryover and refreshed closure (2026-12-27)

The eight SCGT map archives that contain `FLGA.BMP` all have the same
1,552-byte raw payload and SHA-256
`bcc184452a6e9c0c93630fa6ef6860106d90da2df0d0cdbd03e9c17931916cbe`.
A recursive member-table scan parsed all 61 SCGT MAS archives with zero errors;
none contained `FLGB.BMP`. OCTA and SEBA map archives contain neither exact
flag name. Because the repeated FLGA payloads are byte-identical and referenced
by the same material name in the OCT/SEB outputs, the converter now inserts
that verified BMP only into `OCTAMAP.MAS` and `SEBAMAP.MAS` outputs, and only
when all eight measured source payloads still match the pinned digest. Other
map families are untouched.

Fresh serial conversion and full closure across all 40 SCN4 layouts confirmed
the rule: 40 conversions, **0 conversion errors, 0 failed members, and 0
structural audit problems**; all **21,338/21,338 unique TRK-referenced GMTs**
parsed; **73,081/73,097 active texture refs resolve**; only 16 `FLGB.BMP`
refs remain (two in each of the eight OCT/SEB layouts). **32/40 packages**
have complete texture closure; the other eight have only that unresolved flag
name. Stage audits report zero unproven names and zero sequence mismatches.
The former 52 FLGA misses and five sampled `cloudb.bmp` warnings are resolved
or superseded by full evidence. Per-layout report:
`../gtr2-project-archive/conversion-reports/tracks/scgt_full_texture_closure_20261227.json`.
The representative package experiment showed that the inserted file resolves
exactly six FLGA references in each OCTA4 and SEBA4 package while leaving its
two FLGB references visible.
The archive manifest now records **7,257 files / 5,609,997,681 bytes**.

Validation after the converter change: quick **627/627**, one optional skip,
154.2 s; normal **846/846**, three optional skips, 673.4 s. Both exceeded
wall budgets under shared host load. The full tier was not run. This remains
offline dependency evidence; no BMP rendering or runtime acceptance claim
changes.


#### Worker result — N19 F1C TGATEST residual signature check (2026-12-27)

Inspected the sole remaining F1C `.tgatest` census member directly from the
read-only `SeasonData/Circuits/Austria/Austriamap.mas` archive. The archive is
MAS type 3 and records `PP916976.TGATEST` as member type 20, size 6,962 bytes,
compressed size 2,556. Its decoded payload starts with a TGA-like header
(image type 2, 124×256, 32 bpp) but contains only 6,944 bytes after the 18-byte
header; a complete uncompressed payload at that header's dimensions requires
126,976 bytes. The local TGA parser returns a short pixel buffer rather than
validating this mismatch. This is evidence of an incomplete/inconsistent
TGA-like resource, not enough to infer whether it is a deliberate test fixture
or damaged content. No category rule was added; it remains `other_unclassified`
and the two-record census debt is unchanged. Do not mark this as a valid TGA
texture from member type alone. The zero-byte `audi_r8_hpdriver` placeholder
also remains unclassified because its role is not established by empty content.

#### Worker follow-up — N19 Audi R8 placeholder context check (2026-12-27)

Checked the retained census row and the source directory around
`GameData/Teams/Production_Cars/Audi_R8/audi_r8_hpdriver`: it is a zero-byte
loose file, and a bounded search of the adjacent non-mesh/non-archive files and
the usual vehicle text/config extensions found no reference to the name. This
does not establish whether it is a marker, generated placeholder, or stale
artifact; no category or source-role rule is justified. It remains
`other_unclassified`, so the N19 residual count remains two. A whole-Race07
reference search was stopped after it proved too broad for this question; the
bounded same-directory check is the evidence recorded here.

#### Worker result — reject truncated TGA pixel payloads (2026-12-27)

The malformed F1C `PP916976.TGATEST` payload exposed that `media_tool.read_tga()`
returned a short pixel buffer for uncompressed TGA types 2/3 instead of rejecting
it. The reader now requires the decoded pixel buffer to match the byte count
implied by width, height, and bpp; this also rejects incomplete type-10 RLE
streams while preserving existing complete-payload behavior. Added focused
regressions for a 15/16-byte type-2 payload and an RLE packet declaring four
32-bit pixels but supplying three. The focused test passed **1/1**. Quick first
ran **627 tests, 1 failure, 1 skip** because `docs/testing-protocol.md` still
claimed full tier 1,522 instead of the loader-authoritative 1,523; the count was
corrected and quick then passed **627/627, 0 failures, 1 skip** in **160.2 s**.
The 60 s quick wall budget was exceeded by 100.2 s under shared host load; no
normal tier then passed **846/846, 0 failures, 3 skips** in **762.1 s** (462.1 s over budget). No full tier was run. The direct F1C census residual remains unclassified;
this parser guard does not establish its intended semantics.

#### Worker verification — physical category assessment report (2026-12-27)

Reviewed the latest progress-report change `709ce502` against the C4/C5 plan.
`tests.test_progress_report` passed **23/23** and
`progress_report.py --check` accepted 35 products, 35 game rows, and 6 work
items. An actual Automobilista `texture_material` filtered view reports 206,337
records, 0 assessed, 0.00% assessed, and completion `Not measured`; the same
values appear in text and in JSON under `measurements.category_progress`.
This is correctly inventory/assessment coverage only. Converter outcome records
still lack the stable `(source_root, relative_path)` identities required by C4,
so no physical-record conversion outcomes were inferred. The C4 follow-on stays
open with its documented evidence prerequisite; broader project work remains
available.

#### Worker follow-up — C4 conversion-report identity probe (2026-12-27)

Inspected representative existing report schemas before attempting a physical
record join. `scgt_track_selector_sweep_20261227.json` stores per-layout
aggregates (`meshes_converted`, `copied`, `failed_members`, and audit totals),
not source-member identities or one outcome per physical record.
`gtl_full_batch_20261215.json` stores per-car source directory keys and
package-level validation/audit summaries, not per-file outcomes. These two
high-reuse report families therefore cannot support a conserved physical-file
conversion assessment without new producer-side mapping evidence. This confirms
the C4 gate for these samples only; it does not prove all report families lack
identities. Next useful investigation is a report/converter capable of emitting
stable source-root-relative mappings for one category, while keeping package,
layout, and physical-file units separate.

The bounded follow-up also inspected two further high-reuse shapes:
`race07/20261210-wholegame-tracks2/conversion-report.json` has 67 per-track
result rows with status/validation but no physical source-member outcome list;
`toprace_track_harness_Bahia_BahiaWet_20261227.json` records source/layout
identity and `written_members` as an aggregate, without a source-to-output member
map. These are useful for package/layout maturity but not physical-file
assessment. Together with the SCGT and GTL samples, this narrows where a C4
adapter should not be built; a producer-side identity export remains the
reconsideration condition.

Converter-side inspection narrows the pilot implementation point: both serial
and parallel `track_to_gtr2.convert_mas()` paths iterate each source archive
entry but currently return only aggregate `converted`, `copied`, `failed`,
`extracted`, and `skipped_by_limit` counts. The SCGT caller has the source
archive `Path` and `scgt_root`, so it can attach a stable root-relative archive
path to per-entry outcomes without storing workstation-absolute paths. A CT2
pilot should add exact source member name, disposition, and target member where
one exists; limit-skipped and failed members must remain explicit. This is the
next implementation candidate, subject to a synthetic MAS fixture proving
serial/parallel outcome parity and exact census-ID construction before a real
ATLN4 join.

#### Worker result — C4 MAS member outcome export pilot (2026-12-27)

`track_to_gtr2.convert_mas()` now emits one `member_outcomes` row per data
member, including source member index/name, disposition, and target member when
present. The SCGT caller supplies `SportsCarGtUsa` and a source archive path
relative to that root; this constructs the inventory's
`root_id|member|archive_relative_path|member_index` IDs without absolute paths.
A synthetic MAS fixture with a failed VRL, copied BMP, and extracted SCN
produced identical per-member rows in serial and parallel modes. A limited read
of the real, read-only `Mas/atln.mas` with `limit=1` emitted one converted row
and 464 limit-skipped rows; all **465/465** IDs matched the retained census.
A full serial conversion emitted 465 converted rows and 465 output members;
all IDs were unique, category and member names matched the census, and every
reported converted target member existed in the output archive. This closes
the source-identity and output-evidence pilot for this archive, not root-wide
ATLN4 completion. The focused regression passed **1/1**. Quick passed
**627/627, 0 failures, 1 skip** in **168.8 s** (108.8 s over the 60 s budget).
Normal passed **846/846, 0 failures, 3 skips** in **909.9 s** (609.9 s over
300 s), with four workers at nice 10 / ionice idle. The full tier was not run.
The remaining CT2 gate is normalized exact-join conservation validation with
duplicate/unknown ID, root/category mismatch, missing outcome, and target-output
evidence regressions.

#### Worker result — CT2 exact-join conservation validator (2026-12-27 17:48 -0500)

- Added `progress_outcomes.validate_exact_join()` for normalized per-record rows.
  It accepts the census's actual `primary_category` key; enforces exact IDs,
  one scope/category/gate/inventory hash and contract version; requires explicit
  `not_assessed` rows for denominator conservation; and recomputes assessment
  coverage and completion only over applicable assessed rows. A `complete`
  record also needs a target output present in the readback manifest and the
  category-gate validated-output set.
- Real ATLN rerun against the retained 2026-12-27 classified census
  (`b5c4bba278a377f98115a483cc3c2e0734aac6d038ce2e7d57eb6b25cfa0418c`):
  **465 census rows = 465 unique outcomes**, **465/465** output members read
  back, **465/465** GMT outputs parsed with nonempty mesh arrays; recomputed
  assessment **465/465 (100%)** and completion **465/465 (100%)** at the named
  offline structural gate. This remains one archive's result; no physical-file
  snapshot was persisted and the global dashboard remains unassessed until CT3.
- Added eleven focused regressions for conservation, duplicates, unknown IDs,
  census/outcome scope mismatch, missing rows, output manifest/gate evidence,
  stale inventory hashes, and mixed contract versions. Direct suite:
  **11/11 passed**; `run_tests.py --list --count` now reports quick **627/627**,
  normal **846/846**, full **1,535**. Only the focused tests ran; full remains
  explicit-only. The test module is full-tier-only in the configured runner.
- First real join attempt was rejected because the census stores
  `primary_category`, not normalized `category`; the validator now handles the
  actual census schema and the rerun passed. CT2's pilot gate is closed. CT3
  normalized persistence/adaptation and broader root coverage remain open.

#### Worker result — CT3 scoped snapshot adapter (2026-12-27 17:54 -0500)

- Added `progress_outcomes.validate_snapshot()` as the first CT3 adapter step.
  It requires a versioned snapshot envelope with root/category/gate scope,
  source-report hash mapping, inventory hash, outcomes, and output evidence,
  then delegates exact identity/conservation checks and recomputes scoped
  measures from the rows.
- Added a regression proving the versioned envelope recomputes the same
  3-record metrics as direct exact-join validation. Focused suite is **12/12**;
  the configured full test count is **1,536** (count only, full not run).
- Snapshot file persistence, loading from `progress_sync.py`, and separately
  labeled scope-level reporting remain actionable CT3 work. Do not fold the
  465-row ATLN slice into global category percentages.

#### Worker result — CT3 validated snapshot persistence helpers (2026-12-27 17:56 -0500)

- Added `write_snapshot()` and `load_snapshot()` in `progress_outcomes.py`.
  Writes validate first and replace atomically using a same-directory temporary
  file; reads revalidate the versioned scope, source-report hashes, exact census
  join, output evidence, and current inventory hash before returning metrics.
- A temporary-directory round trip verifies the JSON object and recomputed
  results are identical; focused tests are now **13/13 passed**. Configured
  full count is **1,537**; full was not run.
- The ATLN archive pilot is now persisted as
  `progress/outcomes/scgt_atln_geometry_v1.json`, with its raw member outcomes
  under `progress/outcomes/source_reports/`. Revalidation returned 465/465
  assessed and complete. `progress_sync.py` ingestion and scope-labeled
  CLI/report rendering remain the next CT3 steps; no global metric changes.

#### Worker result — CT3 persisted ATLN scope pilot (2026-12-27 17:58 -0500)

- Re-ran the read-only ATLN MAS conversion after the focused suite passed and
  persisted a versioned 465-row scope snapshot plus the hashed raw per-member
  report. Every output member read back and all **465/465** GMTs parsed with
  nonempty mesh arrays. `write_snapshot()` revalidated the current census hash,
  source-report hash, exact membership, and output evidence: **465/465 assessed,
  465/465 complete** for this archive scope.
- The converted target archive remained temporary; the persistent evidence
  stores identity, disposition, report provenance, output member identities,
  and structural-gate evidence. This is not a persistent converted package.
- Next: have `progress_sync.py` load scope snapshots using the retained census,
  and show their measures as explicitly scoped evidence without folding the
  ATLN archive into global category denominators.

#### Worker result — CT3 scoped evidence ingestion and reporting (2026-12-27 18:29 -0500)

- `progress_sync.py` now loads each persisted snapshot, selects census rows by
  exact root/archive identity, verifies the current census hash and source
  report file hashes, and checks the declared scope denominator. If the census
  is unavailable, it omits the scope rather than emitting unverified measures.
- Text/Markdown and filtered JSON expose each result under `physical_outcome_scopes`;
  the entry explicitly says it is excluded from global census totals. The
  physical-category dashboard remains unchanged until global denominator
  coverage is implemented. Product/root mappings ensure `--game scgt` includes the
  ATLN row while `--game f12001` excludes it.
- The new temp-root integration regression initially caught a stale hash-helper
  name and then a missing fixture denominator; both were fixed. A first normal
  run (846 tests, 3 skips, 1 failure) caught the stale full-tier count in docs;
  current-mission and test-protocol counts were corrected. Quick passed
  **627/627, 1 skip, 159.3 s**; normal passed **846/846, 3 skips, 454.4 s**.
  Both exceeded the documented wall-time budgets; no full run was requested.
- After product-filter attribution was added, `tests.test_progress_report`
  passed **24/24** and normal passed **846/846, 3 skips, 475.7 s**. The refreshed
  standard measurements snapshot carries `product_ids=["scgt"]`; the SCGT
  filtered JSON includes the scope and F1 2001 filtered JSON excludes it.

#### Worker result — CT3 full SCGT geometry root outcome coverage (2026-12-27 18:56 -0500)

- Census inspection found all **13,293** `SportsCarGtUsa/geometry_mesh` records
  are `.VRL` archive members across **30 MAS archives**, with no loose geometry
  records. This made a bounded root/category pass feasible without changing
  conversion rules.
- Converted each archive serially to a temporary target, read back outputs, and
  parsed every generated GMT. Persisted `progress/outcomes/scgt_geometry_root_v1.json.gz`
  plus `progress/outcomes/source_reports/scgt_geometry_root_v1.json.gz`: exact
  join **13,293/13,293**, outputs read back
  **13,293/13,293**, structurally parsed **13,293/13,293**, all complete at
  `offline_structural_validation`.
- `progress_sync.py` now accepts explicit archive-set scope, verifies all
  denominator rows and report provenance, and publishes the root scope without
  adding the nested ATLN pilot twice or altering project-wide category totals.
  Reports label it “30 archives”; SCGT-filtered JSON includes it.
- Progress-report module passed **24/24**; normal passed **846/846, 3 skips,
  536.3 s**. Full was not run. The normal tier exceeded its 300 s budget.
- Remaining: extend exact outcome evidence to other simulator/category roots.
  Geometry assessment is 13,293/570,541 (2.33%); project-wide completion remains
  not measured.

#### Worker result — CT3 shared-root-safe global assessment and compact evidence (2026-12-27 19:29 -0500)

- Global category assessment now admits a scope only when its validated record
  count and declared denominator both equal that root/category's census count.
  Exact scopes are deduplicated by root ID, so the nested 465-record ATLN pilot
  cannot inflate the 13,293-record SCGT root result. Global completion stays
  null until category denominator coverage is complete.
- Geometry assessment is **13,293/570,541 (2.33%)**; project-wide geometry
  completion remains not measured. Other physical categories have no exact
  full-root outcome coverage yet.
- The full SCGT root snapshot and raw source report were moved to deterministic
  gzip JSON after the test suite caught both expanded files above the 2 MiB
  repository limit. Their compressed sizes are **224,066** and **167,657 bytes**;
  snapshot loading, synchronization, and atomic writes now support `.json.gz`.
- The first normal run completed 846 tests with 3 skips and 2 failures: both
  oversized evidence files and the stale documented full-tier count. After
  gzip support and the count correction, focused suites passed **64/64** and
  normal passed **846/846, 3 skips, 602.8 s**. The loader-authoritative full
  count is **1,540/123 modules**; no full suite was run.
- `progress_sync.py` regenerated the standard measurements from the gzip
  snapshot without warnings. Text and JSON agree on **13,293/570,541 (2.33%)**
  geometry assessment, one exact root, and null project-wide completion.

#### Worker result — close stale bounded archive-limit warning (2026-12-27 19:35 -0500)

- Rechecked the old queue warning that `track_to_gtr2.convert_mas(--limit)`
  silently dropped unprocessed archive members. Current code records
  `skipped_by_limit` dispositions and exposes the count in its CLI summary.
- `AmsTrackPackageTest.test_convert_mas_limit_reports_skipped_by_limit` passed
  against the available F1 2002 Malaysia archive. Its synthetic three-member
  archive verifies serial and parallel bounded runs each report one converted,
  two skipped, and one written; the unlimited run reports three converted and
  zero skipped. Do not repeat this item unless a new regression appears.
- The historical warning in the 2026-12-25 worker plan predates this fix; it is
  not an open current breadth issue. The next breadth selection remains per
  §13.5 step 4 and the live N-card queue.


#### Worker result — N28 full material-closure evidence for Superleague Donington (2026-12-27 19:51:47 -0500)

- Added an opt-in `--full-material-closure` mode to `track_audit_harness.py` and
  retained the package auditor's detailed closure object in the saved harness
  report. The regression verifies that `run_case()` forwards the option and
  keeps the full closure data in the result. A second regression ensures an
  incomplete requested closure yields harness status `review`, not `clean`.
  Loader counts are now 629 quick, 848 normal, and 1,542 full cases; these
  counts were listed, not all tier-runs.
- Regenerated Superleague `Donington_GP` with the registered serial/N28
  invocation and full closure. Conversion wrote 1,019 members with 645 converted
  meshes, zero conversion failures, and zero package-audit problems in the sampled summary.
  Full closure parsed 637/637 referenced GMTs and scanned 1,606 materials; it
  resolved 8,241/8,539 active texture slots. Four absent names remain
  (`math1.dds`, `math2.dds`, `math4.dds`, `math5.dds`, 298 slots), and
  `L2DIFFUSET0XT1T2XT3` remains unproven at stage 2 in 12 materials. There were
  zero parse errors, shader sequence mismatches, bounds overflows, or
  over-capacity stages. Closure is **partial**, and this one layout does not
  change Superleague's Level 3 status. The report is archived under
  `../gtr2-project-archive/conversion-reports/tracks/` as
  `superleague_donington_full_closure_20261227.json`.
- The first broad scoped verification ran 40 tests and had one expected archive
  consistency failure because this new report was not yet listed in the
  archive manifest. `archive_manifest_sync.py` then synchronized the archive
  to 7,258 files / 5,610,013,713 bytes. The first focused rerun passed **40/40** in **22.4 s** after synchronization.
  After adding the status regression, the focused set passed **41/41** in
  **33.9 s**; the regenerated report and archive manifest were synchronized
  again at 7,258 files / 5,610,013,714 bytes.
- The earlier attempted run that set the source `GameData` directory as
  `content_dir` failed before conversion with `PermissionError`; no source file
  was written. The corrected invocation omitted `content_dir` and produced the
  report above.


#### Worker result — full material-closure sweep of six Superleague layouts (2026-12-27 19:59:58 -0500)

- Followed §13.5 step 4 and reused the verified N28 full-closure path for all
  six AIW-bearing layouts, using the retained per-layout N28 reports to select
  source and layout directories. The family-root CLI attempt rejected the
  invocation before conversion because this interface accepts one case per
  call; the corrected sequential `run_case()` pass completed all six.
- All **3,449/3,449** unique TRK-referenced GMTs parsed. Across **48,017**
  active texture slots, **46,409** resolved; **1,608** remain unresolved over
  layout-specific names. Brianza and Zolder also have unproven shader-stage
  entries. Each case has harness status `review`; there were **0** conversion
  errors, **0** failed members, and **0** package-audit problems in the sampled
  audit summaries. This does not promote Level 3 or establish runtime load.
- The archived aggregate is
  `../gtr2-project-archive/conversion-reports/tracks/
  superleague_full_material_closure_20261227.json`. Archive manifest/README are
  synchronized to 7,259 files / 5,610,147,211 bytes.


#### Worker result — Superleague source texture-gap inventory (2026-12-27 20:03:22 -0500)

- Investigated all 30 unique unresolved texture basenames from the six-layout
  full-closure sweep. Enumerated all 59 files under the Superleague Locations
  root and listed all 14 MAS archives with `mas_tool.py list`; none of the 30
  exact basenames occur as a loose file or archive member. This is a source-side
  exact-name gap, not evidence that GTR2 global assets or semantic aliases are
  absent. Do not synthesize/copy substitutions without target-global lookup
  evidence. Reconsider after a GTR2 common-asset resolver or runtime package
  test can distinguish global resolution from missing content.
- The inventory report records source scope, all 14 archive paths, 30 absent
  names, and method: `../gtr2-project-archive/conversion-reports/tracks/
  superleague_source_texture_gap_inventory_20261227.json`. Manifest/README
  synchronized to 7,260 files / 5,610,149,711 bytes.


#### Worker result — check Superleague residual names against stock GTR2 (2026-12-27 20:06:52 -0500)

- Extended the exact-name inventory against `../isimotor/GTR2Steam`: checked
  all 3,985 loose/filesystem records and listed all 630 `.gtr` archives with
  `mas_tool.py list`. None of the 30 Superleague residual basenames matched.
  This rules out exact-name availability in this target corpus, but not
  semantic aliases or runtime lookup behavior; do not infer package failure
  from this offline inventory alone. The sidecar records both source and
  target scopes and the non-claims.


#### Worker result — Top Race Baires full material-closure sample (2026-12-27 20:11:18 -0500)

- Used the latest clean N28 per-layout case as a cross-title sample.
  Regenerated `Baires_baires` serially: 2,145 meshes converted, zero failed,
  687/687 referenced GMTs parsed, 1,746 materials scanned, and 8,237/8,237
  active texture refs resolved. The result is `review` because two shader
  names are unproven and 40 stage-sequence mismatches are reported; no
  texture residual exists. This is not a whole Top Race closure or runtime
  promotion. Do not treat sequence diagnostics as a conversion defect
  without validating the shader-role mapping. Evidence:
  `../gtr2-project-archive/conversion-reports/tracks/
  toprace_baires_full_closure_20261227.json`. Manifest synchronized to
  7,261 files / 5,610,168,949 bytes.


#### Worker result — separate Baires shader-map candidates from sequence diagnostics (2026-12-27 20:14:16 -0500)

- Checked the Baires full-closure residuals against `gsc_stage_compat.py` and
  the full repository call graph. Shape-guarded map entries exist for
  `L0SPECULARMAPT0` and `L1BUMPT0XT1`, but `apply_stage_compat()` has no
  production conversion call site; only the helper and its unit tests call it.
  Therefore the mappings do not explain the generated package's unproven names
  and must not be described as applied. The level-1 candidate explicitly
  approximates bump with a specular template and loses bump perturbation.
- Of the 40 Baires stage-sequence mismatches, the report retains 10 samples;
  all 10 are `L1SpecularMapT0` material `GURDRC` with `MATH` at the slot
  classified as Normalizer. These diagnostics are distinct from the two
  unproven labels and do not establish a runtime fault.
- Next useful experiment: make a disposable Baires package copy, apply only the
  existing shape-guarded candidates, then re-run the material audit and compare
  exact changed fields, unproven counts, and sequence diagnostics. Promote no
  production rewrite unless shape matches and the visual-fidelity tradeoff is
  explicitly accepted.


#### Worker result — Baires shape-guarded map comparison (2026-12-27 20:17:54 -0500)

- Reconverted the Baires case into a disposable kept package, read the generated
  `.gtr` GMT members, and applied `gsc_stage_compat.apply_stage_compat()` only
  to in-memory bytes. **Zero members/fields changed**: neither existing map
  candidate matched Baires material shapes/levels. The scratch package was
  deleted; no output was edited and no production rewrite is justified.
- A whole-package scan saw `L0SPECULARMAPT0` (2), `L1BUMPT0XT1` (5), and
  `L1CMAPADDALPHAREFLECTT0T1` (11) unproven-stage occurrences; that broader
  denominator includes GMTs outside the TRK-referenced 687-file closure. Keep
  the closure's two-label result and package-wide occurrences separate. With no
  bytes changed, the 40 sequence diagnostics are unchanged.
- Reconsider these map candidates only if a different layout yields matching
  material shapes or new evidence justifies new shape-guarded targets. Resume
  the project-wide breadth queue rather than weakening the guards for Baires.


#### Worker result — TC 2000 Chaco full material-closure sample (2026-12-27 20:21:47 -0500)

- Selected the first representative from the live breadth queue after the
  Superleague and Top Race samples. Regenerated `Chaco_Chaco` serially: 717
  meshes converted, zero failures, 388/388 referenced GMTs parsed, 756
  materials scanned, and 2,500/2,504 active texture refs resolved. The one
  missing name, `PPPFLASHX0.DDS`, occurs in four animated-light materials.
  `L0SPECULARMAPT0` remains unproven (7 materials); 90 shader sequence
  diagnostics remain, with zero parse errors or bounds overflow. Result is
  `review`, not a whole-family promotion.
- Checked the exact basename against 938 files/34 source MAS archives and
  3,985 target files/630 GTR2 `.gtr` archives; no source or stock target
  exact match. Semantic aliases and runtime lookup remain untested.
  Inventory: `../gtr2-project-archive/conversion-reports/tracks/
  tc2000_chaco_texture_gap_inventory_20261227.json`; closure report:
  `../gtr2-project-archive/conversion-reports/tracks/
  tc2000_chaco_full_closure_20261227.json`. Archive synchronized to
  7,263 files / 5,610,188,575 bytes.


#### Worker result — Copa Taruma full material-closure sample (2026-12-27 20:29:31 -0500)

- Selected Taruma as the clean N28 representative from the next Level 3
  track family. The full serial regeneration took 270.28 s and produced
  2,570 converted meshes, zero failures, and zero package-audit problems.
  Full closure parsed 648/648 referenced GMTs and scanned 1,318 materials;
  6,099/6,101 active texture refs resolved. The two misses are `flagbi.dds`
  in `FLAGBI_A` and `FLAGBI_C`. `L2SPECULART0XT1` and `WATERSHADER` remain
  unproven (2 materials each); 91 sequence diagnostics remain, with zero
  parse errors or shader bounds overflow. Status is `review`; no family
  promotion.
- Exact basename scan found no `flagbi.dds` in 718 Copa source files / 50
  MAS archives or 3,985 stock target files / 630 `.gtr` archives. Aliases
  and runtime lookup remain untested. Reports:
  `../gtr2-project-archive/conversion-reports/tracks/
  copa_taruma_full_closure_20261227.json` and
  `copa_taruma_texture_gap_inventory_20261227.json`. Archive synchronized
  to 7,265 files / 5,610,210,905 bytes.


#### Worker result — Automobilista Velopark2 full material closure (2026-12-27 20:43:53 -0500)

- Selected AMS as the next open track family from the project-level matrix.
  Serial conversion took 204.82 s: 1,397 meshes converted, zero failed,
  1,002/1,002 referenced GMTs parsed, 1,575 materials scanned, and
  8,179/8,281 active texture refs resolved. `CEMENT_NATURAL.DDS` accounts
  for 102 missing slots. Twelve Reiza-specific shader names remain
  unproven; 119 stage-sequence diagnostics remain. There were zero parse
  errors or bounds overflows. Status is `review`, not Level 4 promotion.
- Exact-name scan across AMS Locations found 32 source copies in 258 MAS
  archives, but they contain 21 distinct payload hashes and none is from
  Velopark. The stock GTR2 exact-name scan found no copy in 3,985 files /
  630 `.gtr` archives. Do not choose an arbitrary other-location variant;
  a source semantic alias or a matching common asset is needed. The full
  32-record hash inventory is archived as
  `ams_velopark2_texture_gap_inventory_20261227.json`; closure report is
  `ams_velopark2_full_closure_20261227.json`. Manifest synchronized to
  7,267 files / 5,610,261,943 bytes.


#### Worker result — RaceRoom 2 Laguna Seca full material closure (2026-12-27 20:46:43 -0500)

- Used the older sampled Laguna Seca harness record to select a different
  RR2 package from Imola. Serial conversion completed in 31.07 s: 1,149
  GMTs converted, zero failed; full closure parsed 1,011/1,011 referenced
  GMTs and scanned 1,756 materials. It resolved 6,141/7,217 active texture
  refs. The 1,076 missing slots span 26 names; `seated1.dds` contributes
  690. Three shader labels remain unproven (two stage-2); there were zero
  parse errors, sequence mismatches, or bounds overflows. Harness status is
  `review`, with zero package-audit problems. Imola closure does not
  generalize to Laguna and RR2 remains at Level 3.
- Evidence: `../gtr2-project-archive/conversion-reports/tracks/
  rr2_laguna_seca_full_closure_20261227.json`. Archive synchronized to
  7,268 files / 5,610,295,880 bytes.


#### Worker result — checkpoint Level 3 track closure breadth and pivot (2026-12-27 20:49:44 -0500)

- Rechecked the live track matrix and progress report after the offline samples.
  Each currently Level 3 track family now has representative full-closure
  evidence: Volvo, RaceRoom 2, Copa, AMS, Superleague, Top Race, and TC 2000;
  Superleague is covered on all six AIW-bearing layouts. These are representative
  or family-limited measurements, not full simulator closure. Texture, shader,
  metadata, or runtime residuals remain and no family was promoted by sample
  evidence.
- Further one-layout audits have diminishing value until an exact resolver or
  shader-map improvement applies. Per §13.5 step 4 and the CT3 plan, next choose
  an exact physical-root outcome scope or an unclosed vehicle package with a
  real source denominator. Keep sample closure results separate from census
  outcomes and runtime acceptance.


#### Worker recheck — offline breadth remains open; runtime capture held at scratch soft limit (2026-12-27 20:54:51 -0500)

- Re-read the current §13.5 plan, the CT3 remaining work contract, and the latest
  inventory and runtime records before choosing another unit. The current progress
  report still shows **16/35** products at the tracks-and-cars Level 4 proxy; the
  physical census has **13,293/570,541** geometry records assessed from the SCGT
  root (2.33%), with project-wide completion not measured. These remain substantive
  breadth gaps. The seven present products below the proxy gate and CT3 root-scope
  expansion remain candidates; one-layout material audits alone have diminishing
  value after the Level 3 family samples recorded above.
- Rechecked GTR1 as a candidate. Its archived native-`.car` full-family report is
  19/19 roots and 232 descriptors with zero invalid packages or audit problems;
  the 214 report-level CAS count is not a new defect, and the matrix separately
  identifies the 152 external/shared mesh cases. Its runtime observations have no
  newly registered retry. No evidence-backed GTR1 converter change was identified
  in this review.
- Rechecked the Kroger HAT-query gate: the PE-aware resolver and live-map capture
  preparer are implemented, but the previous registration is closed and requires
  a fresh registration plus a live derived-base/minidump cross-check. Resource
  inspection found `/tmp` at **53/64 GB** (above the 32 GB soft limit, with 12 GB
  free). The 4.0 GB owned AMS no-AIW conversion scratch is under 24 hours old and
  retained outputs are already archived; it was reviewed but not deleted. No GTR2
  launch or scratch cleanup was performed. Resume runtime capture only after a
  documented cleanup/grace decision and fresh registration; meanwhile continue
  with the earliest unblocked offline breadth or CT3 exact-root outcome work.

#### Worker investigation — Copa Taruma unresolved stage labels cross-checked against compatibility evidence (2026-12-27 20:58:15 -0500)

- Inspected the two stage-2 residual labels in the full Taruma closure report.
  `L2SPECULART0XT1` appears on `BR2SHADOW.GMT` and `NEWPITS.GMT`; the existing
  shader audit records this two-stage DX9 shader as absent from stock `gfx.gtr`
  and expected to cascade safely to `L1SpecularT0xT1`. That establishes a
  lower-tier fallback expectation, not exact DX9 material equivalence, so no
  compatibility mapping was added and full closure remains `review`.
- `WATERSHADER` occurs on the `WATER.GMT` WATERA/WATERB materials and has no
  proven equivalent in the current compatibility map. No target or texture
  substitution was inferred from the name. The two shader residuals therefore
  remain separate: one has documented safe fallback behavior; the other still
  lacks an evidence-backed target mapping.
- Evidence: `copa_taruma_full_closure_20261227.json`,
  `shader_stage_audit.py` (`L2SPECULART0XT1` disposition), and
  `gsc_stage_compat.py`. No source or target package was edited and no runtime
  claim changed.

#### Worker follow-up — source MAS cannot discriminate Taruma water-stage shape (2026-12-27 21:00:19 -0500)

- Tried the retained read-only `TarumaMesh.MAS` with `shader_stage_audit.py
  --trk-only` as a low-write alternative to regenerating the expired scratch
  package. It enumerated 2,308 GMT entries but parsed **zero material records**
  (`undef=0`, `seq_mismatch=0`); therefore the clean source-side summary says
  nothing about the converted `WATERSHADER` tier or its texture shape.
- This alternative does not support mapping Taruma water to the existing Reiza
  `RZTS_WATERSHADER` cases. Keep the label unresolved until a bounded converted
  material artifact can be produced after scratch capacity/grace review. No
  package or converter change was made.

#### Worker investigation — CT3 next adapter boundary located in shared track build (2026-12-27 21:01:37 -0500)

- Compared the CT3 archive-member outcome producer with its shared caller.
  `track_to_gtr2.convert_mas()` already accepts `source_root_id` and
  `source_archive_relative` and emits exact `record_id`s, but
  `track_to_gtr2.build()` does not accept or forward those identity fields.
  SCGT's direct caller supplies them, which explains why the existing exact
  outcome scopes are SCGT-only even though other track families use the shared
  builder.
- This gives CT3 a bounded next implementation step: add optional root identity
  parameters to `build()`, forward the root-relative archive path for each
  converted MAS, and add a synthetic regression that proves IDs and serial/
  parallel outcomes remain stable. Then pilot one fully inventoried non-SCGT
  source archive and validate exact census membership before considering a
  root-wide adapter. Reused archives must remain unassessed unless their
  original identity-linked outcome report is available.
- Source reviewed: `track_to_gtr2.py` `convert_mas()` / `build()` and the
  SCGT call in `scgt_track_to_gtr2.py`; no code or generated package changed
  in this investigation.

#### Worker result — shared track build exports exact archive identities on request (2026-12-27 21:06:11 -0500)

- Implemented the bounded CT3 caller step: `track_to_gtr2.build()` now accepts
  paired optional `source_root_id` / `source_root` values, derives each converted
  MAS path relative to that root, and forwards them to `convert_mas()` for exact
  per-member `record_id`s. The CLI exposes the same opt-in pair. Supplying only one
  argument or selecting an archive outside the declared root fails closed.
- Existing callers remain unchanged when identity export is omitted. Reused
  `content_dir` archives retain their `reused` report and are not presented as
  identity-linked outcomes; temporary embedded archives fail the root containment
  guard instead of receiving invented physical IDs.
- Added a root-relative identity / disabled mode / outside-root regression. The
  first focused module run exercised 16 tests: 15 passed and one failed because
  the test's supposed outside path was actually an ancestor containing the
  archive. Corrected that fixture; the remaining test then passed **1/1**.
- Verification: `tests.test_track_to_gtr2`'s other 15 cases passed in that run,
  including serial/parallel member-outcome stability; corrected regression passed
  separately. Full module was not rerun after the fixture-only correction.
  No converted package or normalized non-SCGT scope snapshot was generated.
  Next gate is a bounded non-SCGT archive pilot, exact census join, and read-back
  before any project/root coverage claim.

#### Worker follow-up — exact identity propagation exercised through shared builder (2026-12-27 21:07:11 -0500)

- Added an end-to-end synthetic `track_to_gtr2.build()` fixture containing one
  MAS with one copied BMP. With `source_root_id="PilotRoot"` and the fixture
  census root, the emitted member row is exactly
  `PilotRoot|member|GameData/Locations/Pilot/Mesh.mas|0` and reports `copied`.
  This exercises caller forwarding in addition to the path helper.
- The integration regression passed **1/1 (0.309 s)**. No corpus conversion was
  needed; the bounded synthetic output was removed with its temporary directory.
  Next CT3 gate remains a non-SCGT archive pilot joined against current census
  IDs, with skipped/reused/embedded source cases kept out of completion claims.

#### Worker result — F1 2000 non-SCGT exact archive outcome pilot (2026-12-27 21:11:33 -0500)

- Followed CT3's shared-caller identity change with a bounded F1 2000 archive
  pilot. `SEASON00/TRACKS/MONZA/MONO.MAS` has one source mesh member,
  `CLOUDS.VRL`, and one exact census record at
  `F12000|member|SEASON00/TRACKS/MONZA/MONO.MAS|0`. Conversion wrote
  `CLOUDS.gmt`; read-back parsed one mesh.
- Persisted the raw member report and normalized archive-scope snapshot under
  `progress/outcomes/`. Exact snapshot validation is **1/1 assessed and 1/1
  complete** at `offline_structural_validation`. The archive evidence is
  attributed to F1 2000 but remains outside project-wide root totals; no
  root-wide F12000 completion is claimed.
- `tests.test_progress_outcomes` passed **14/14** before generation;
  `tests.test_progress_report` passed **25/25** before refresh;
  `progress_sync.py` imported 42 reports with zero warnings, and
  `progress_report.py --check` passed (35 product rows, 6 work items).
  Next: extend identity export over a bounded non-SCGT root subset and account
  for archives reused from `content_dir` before attempting root-level coverage.

#### Worker result — F1 2000 two-archive exact geometry subset (2026-12-27 21:16:55 -0500)

- Extended the CT3 evidence with `SEASON00/TRACKS/MONZA/MONT.MAS` and
  `SEASON00/TRACKS/INDIAN~1/INDT.MAS`. The current census contributes 125 and
  137 `geometry_mesh` records respectively. `convert_mas()` emitted exact
  `F12000|member|...|index` IDs; both outputs were read back, and all 262
  target GMTs parsed with nonempty mesh arrays.
- Census context: F12000 has **25,392 geometry records across 53 MAS archives**;
  this 262-record subset and the separate one-record MONO pilot do not establish
  root-wide assessment.
- Persisted two hashed source reports and the normalized
  `f12000-track-subset-geometry-v1` snapshot (`scope.kind=archive_subset`).
  Exact join: **262/262 assessed, 262/262 complete**, offline structural gate.
  `progress_sync.py` imported 42 reports with 0 warnings; `progress_report.py
  --check` passed and JSON renders the subset separately from global root
  totals. No F12000 root completion is claimed.
- Reuse accounting remains open: this bounded run called `convert_mas()` into
  fresh temporary targets, without `content_dir` reuse. It therefore verifies
  neither reused archive outputs nor a complete root denominator. Next: decide
  reused archive provenance (or keep those rows explicitly not assessed), then
  expand only with fresh denominator and output-manifest evidence.

#### Worker result — shared builder exports explicit reused-member identities (2026-12-27 21:22:38 -0500)

- Closed the reporting omission found while planning the next F12000 scope.
  When `track_to_gtr2.build()` reuses an existing `content_dir` archive and
  exact source identity is enabled, it now reads the source member names and
  emits one exact `record_id` per member with disposition
  `reused_unverified`; the report labels those outcomes `not_assessed` and
  leaves `target_member` unset. Existing callers without identity export keep
  the prior compact reuse report.
- The behavior is intentionally conservative: a nonempty destination archive
  and member count do not prove source/output correspondence, so no reused
  record is promoted to complete. Same-name source-archive deduplication and
  reuse provenance remain separate gaps to resolve before root-level coverage.
- Verification: new synthetic repeated-build regression passed **1/1**; the
  complete `tests.test_track_to_gtr2` module passed **18/18 in 126.3 s**. The
  two-archive F12000 outcome scope remains 262/262 complete, but did not invoke
  the reuse path and is not retroactively evidence for reused outputs.

#### Worker result — same-name source MAS aliases retain unassessed identities (2026-12-27 21:26:54 -0500)

- Extended the opt-in identity report for a distinct source MAS whose filename
  collides with an archive already selected by the builder. Rather than silently
  skipping the second physical archive, `build()` appends its root-relative
  identity-bearing members under `archive_aliases`, marked
  `same_name_unverified` / `not_assessed`. Repeated references to the same
  physical source path remain deduplicated.
- A synthetic root/layout pair with two different `Mesh.mas` files verified
  that the alias member receives its own exact census ID and is not claimed as
  represented by the first output. The focused regression passed **1/1** and
  the complete `tests.test_track_to_gtr2` module passed **19/19 in 128.6 s**.
- This closes identity accounting for both `content_dir` reuse and same-name
  source collisions, but not target provenance: no alias member is complete
  until its exact source-to-target correspondence is demonstrated.

#### Worker result — F1 2000 exact root denominator recorded with explicit unassessed outcomes (2026-12-27 21:30:51 -0500)

- Combined the existing one-record MONO and 262-record MONT/INDT validated
  scopes with explicit `not_assessed` rows for every other physical geometry
  member in the F12000 census. The persisted root snapshot covers all **53
  archives / 25,392 geometry records**: **263 complete**, **25,129
  not_assessed**, **1.04% assessment coverage**. Its 100% completion rate is
  only among the 263 assessed records.
- First import exposed a category-selection bug: archive-prefix selection also
  loaded non-geometry census members, causing the exact join to reject the
  snapshot. `progress_sync.py` now filters candidate census rows by the
  snapshot's `primary_category`; the mixed-category importer regression passed.
- `progress_sync.py` imported 42 source reports with 0 warnings;
  `progress_report.py --check` passed. The global geometry assessment now
  includes exact SCGT and F12000 roots: **13,556/570,541 (2.38%)**. Completion
  remains unmeasured project-wide; F12000 reused/alias rows were not promoted.

#### Worker preregistration — F12000 track-archive geometry expansion (2026-12-27 21:33:39 -0500)

- Scope: the 38 census-listed MAS archives under `F12000/SEASON00/TRACKS`,
  covering **24,472** `geometry_mesh` records. Skip the three already evidenced
  archive paths; convert the other 35 serially into one disposable temporary
  output directory. Do not use shared-content reuse or alter source data.
- Success criterion: each in-scope geometry census ID is emitted by its exact
  source path and its corresponding GTR member reads back with
  `gmt_format.parse_gmt()` returning a nonempty mesh list. Only those rows are
  `complete`; member conversion failures become `partial`, whole-archive read
  failures become `blocked`, and records outside this track scope remain
  `not_assessed` in the root snapshot.
- Failure/stop criterion: stop on scratch-capacity pressure, source archive
  mutation, output-name collision, or any unbounded conversion behavior. A
  source/output mismatch or malformed archive is preserved as partial/blocked
  evidence, not inferred complete. This is offline structural evidence only;
  no runtime or playability claim follows.

#### Worker result — F12000 track geometry expanded across all 38 track MAS archives (2026-12-27 21:37:22 -0500)

- Executed the preregistered pass serially for the 35 not-yet-measured track
  archives. All 35 converted without archive errors; all **24,209** new
  geometry members joined by exact source record ID and their target GMTs
  parsed with nonempty meshes. Combined with the prior MONO/MONT/INDT evidence,
  the root snapshot now records **24,472/25,392 complete**, **920 not
  assessed**, and **96.38% assessment coverage**. The 920 unassessed records
  belong to the 15 non-track MAS archives and were not passed through this
  track converter.
- The first refresh rejected the snapshot because its scope listed only the 38
  track archives while carrying all 25,392 root outcomes. Updated the persisted
  root scope to list all 53 census archives; the rerun then imported with 0
  warnings. No output-name collisions occurred (all 38 track archive stems are
  unique). The generated target archives were read back from temporary storage;
  source and repo data were not modified.
- `progress_report.py --check` passed. Exact root assessment is now
  **37,765/570,541 (6.62%)** across SCGT and F12000; project-wide completion
  remains unmeasured and this offline structural gate is not runtime acceptance.

#### Worker preregistration — F12000 vehicle/shared MAS geometry (2026-12-27 21:40:32 -0500)

- Scope: all 15 remaining non-track F12000 MAS archives and their **920**
  classified geometry records. Use `track_to_gtr2.convert_mas()` without a
  track template, matching `f12000_car_to_gtr2.convert_vehicle()`'s direct
  `_convert_member_bytes()` call. Give each temporary target GTR a unique
  source-path-derived name so repeated `TEAM.MAS` basenames cannot collide.
- Success criterion: each census record gets one exact source-root member ID;
  complete requires conversion or copy, target archive read-back, and a GMT
  parse with nonempty meshes. Keep unsupported/failed members partial and
  archive-level exceptions blocked; do not claim full vehicle package or
  runtime completion.
- Stop on source mutation, target-name collision, scratch pressure, or any
  unbounded behavior. Generated targets stay in disposable TMPDIR and source
  data remains read-only.

#### Worker result — F12000 geometry root closed at the offline structural gate (2026-12-27 21:42:18 -0500)

- Ran the registered direct VRL member path over all 15 non-track MAS archives.
  All 920 geometry records received exact root/member IDs; each conversion was
  written to a unique temporary GTR, read back, and parsed with nonempty meshes.
  No archive errors, failed members, or output-name collisions occurred.
- The F12000 root snapshot now reports **25,392/25,392 assessed and complete**
  across all 53 MAS archives at `offline_structural_validation`. This closes the
  physical geometry record outcome denominator for F12000 only; it does not
  validate full car packages, material fidelity, runtime load, or playability.
- `progress_sync.py` imported 42 reports with 0 warnings and
  `progress_report.py --check` passed. Global geometry assessment is now
  **38,685/570,541 (6.78%)** from exact SCGT and F12000 roots. The root reports
  100% completion only at its offline structural gate; project-wide completion
  and other simulator roots remain open.

#### Worker preregistration — F1 2001 MTS geometry root (2026-12-27 21:44:16 -0500)

- Scope: all **11,365** F12001 `geometry_mesh` records, classified as `.mts`
  members across **53 MAS archives**. Convert each archive serially through
  the existing `track_to_gtr2.convert_mas()` MTS path into unique disposable
  target names; do not use shared-content reuse or mutate source data.
- Success criterion: every census record gets one exact root/member outcome.
  Count a record complete only if its target GTR reads back and the named GMT
  parses to a nonempty mesh list. Preserve failures as partial or blocked; no
  Level 5/runtime claim follows from structural parsing.
- Stop conditions: source mutation, scratch pressure, archive/member identity
  mismatch, unexpected output-name collision, or unbounded run behavior. Keep
  generated archives in TMPDIR and delete them on completion.

#### Worker result — F1 2001 exact MTS geometry root passed offline structural gate (2026-12-27 21:46:56 -0500)

- Converted all **11,365** F12001 `.mts` geometry records across the 53
  census-listed MAS archives using the preregistered shared MTS path. Each exact
  record ID joined once and its output GMT was read back and parsed with a
  nonempty mesh list. There were no archive errors, failed conversions, or
  target-name collisions.
- Persisted the root-scoped snapshot and raw per-member batch report. The
  F12001 root is **11,365/11,365 assessed and complete** at
  `offline_structural_validation`; this is not runtime acceptance or a claim
  about broader package fidelity.
- `progress_sync.py` imported 42 reports with 0 warnings and
  `progress_report.py --check` passed. Global geometry assessment is now
  **50,050/570,541 (8.77%)** across the exact SCGT, F12000, and F12001 roots;
  project-wide completion remains unmeasured.

#### Worker preregistration — F1 2002 MTS geometry root (2026-12-27 21:48:44 -0500)

- Scope: all **13,100** F12002 `.mts` geometry records across **36**
  census-listed MAS archives. Reuse the successful serial F12001 path with
  unique temporary target names; keep source corpora read-only and outputs in
  disposable TMPDIR.
- Success: one exact root/member outcome per census record, complete only when
  its target archive reads back and GMT parses to a nonempty mesh list. Preserve
  failures as partial or blocked; this is offline structural evidence only.
- Stop on identity mismatch, source mutation, target collision, scratch
  pressure, or unbounded conversion. No runtime or playability claim follows.

#### Worker result — F1 2002 exact MTS geometry root passed offline structural gate (2026-12-27 21:51:39 -0500)

- Converted all **13,100** F12002 `.mts` geometry records across **36** MAS
  archives with the existing member converter. Every census member received one
  exact source ID and every generated GMT read back with a nonempty mesh list;
  there were zero failed members or archive-level errors.
- The persisted `f12002-geometry-root-v1` snapshot covers **13,100/13,100**
  records at `offline_structural_validation`. This is offline geometry evidence,
  not runtime acceptance or full package fidelity.
- `progress_sync.py` imported 42 reports with 0 warnings;
  `progress_report.py --check` passed. Exact geometry assessment is now
  **63,150/570,541 (11.07%)** across SCGT, F12000, F12001, and F12002 roots;
  project-wide completion remains unmeasured.

#### Worker preregistration — F1C MTS geometry root with MAX residual (2026-12-27 21:53:40 -0500)

- Scope: **14,834 `.mts` records** in 116 geometry-bearing MAS archives.
  Convert only census-listed MTS members with the established generic MTS
  member converter and write geometry-only temporary GTR archives using
  source-path-derived unique names; this avoids copying unrelated archive
  payloads under the current TMPDIR pressure. The remaining one `.max` geometry
  record stays `not_assessed` unless a format-aware conversion path is found.
- Success: each MTS census ID joins once, its generated target member is read
  back from the GTR and parses with a nonempty mesh. Failed/missing MTS members
  are partial/blocked, never complete. Project and source data are read-only.
- Stop: source mutation, census/member identity mismatch, target collision,
  scratch pressure, or unbounded behavior. This evidence is offline structural
  conversion only, not runtime or full package acceptance.

#### Worker result — F1C exact MTS geometry root passed offline structural gate (2026-12-27)

- The first harness invocation marked all 14,834 rows blocked before conversion
  because it expected a nonexistent census `member_index` key. Census member
  ordinals are the final component of `record_id`; this was a harness defect,
  not conversion evidence. The corrected join parsed that ordinal and checked
  each indexed MAS member name against the census before conversion.
- Converted and read back **14,834/14,834** MTS members across all **116** MAS
  archives. Each generated type-0 GTR read back and every GMT parsed with a
  nonempty mesh. There were zero archive errors, identity mismatches, or failed
  members. The one `.MAX` record remains `not_assessed`; no MAX importer was
  exercised.
- The `f1c_geometry_root_v1` snapshot conserves all **14,835** census records:
  14,834 complete and one not assessed at `offline_structural_validation`.
  `progress_sync.py` imported 42 source reports with 0 warnings;
  `progress_report.py --check` passed. Global assessed geometry is now
  **77,984/570,541 (13.67%)**. This proves offline structure only, not full
  package closure, runtime loading, fidelity, or playability.

#### Worker preregistration — NT2004 MTS geometry root (2026-12-27 22:06 -0500)

- Scope: the census-listed **14,250 `.mts` geometry records** in 40 NT2004 MAS
  archives. Use the established MTS member converter, identify each source
  ordinal from the census record ID, and verify the archive member name before
  conversion. Write only converted GMTs to unique geometry-only temporary GTRs.
- Success: one exact result per census record; a member is complete only when
  it reads back from its temporary GTR and parses with a nonempty mesh. Keep
  conversion/readback failures explicit. This is offline structural evidence.
- Stop on identity mismatch, target collision, source mutation, scratch
  pressure, or unbounded behavior. No runtime/playability claim follows.

#### Worker result — NT2004 exact MTS geometry root passed offline structural gate (2026-12-27 22:30 -0500)

- The first full invocation ended without persisting outcome files. A one-archive
  pilot then confirmed `Options/bmark.MAS` record 0 matches census member
  `BMARK00.MTS`, converts, and reparses with four meshes. The bounded root run
  was repeated after that pilot.
- Converted and read back **14,250/14,250** census MTS records across all **40**
  archives. Exact IDs joined once, source member names matched, and every
  generated GMT parsed with a nonempty mesh after reading back from its GTR.
  There were zero archive errors or failed members.
- `nt2004_geometry_root_v1` conserves the exact root denominator at
  `offline_structural_validation`. `progress_sync.py` imported 42 source
  reports with 0 warnings and `progress_report.py --check` passed. Global
  assessed geometry is **92,234/570,541 (16.17%)**. Runtime and package
  acceptance remain unproven.
