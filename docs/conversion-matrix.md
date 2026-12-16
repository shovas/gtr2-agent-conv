# Conversion maturity matrix (per simulator, per content type)

Levels: **0** unsupported/not investigated, **1** source formats inventoried,
**2** individual assets decoded/converted, **3** complete car or track package
generated, **4** package passes offline dependency/structural/semantic validation,
**5** content loads and renders in unmodified GTR2, **6** demonstrably playable
(physics, AI, audio, sessions).

Numbers are the verified measurements recorded in `docs/current-mission.md`;
`?` means the corpus denominator has not been counted yet. Runtime levels (5–6)
require a working GTR2 runtime, which is currently blocked (see WS1) - so no
simulator can advance past 4 until that changes.

| Simulator | Tracks | Cars | Evidence notes |
|---|---|---|---|
| GTR2 (target) | reference | reference | Stock content is the conversion target. |
| GTR (2004) GTR1Vanilla | 4 - 14/14 locations packaged (33,127 converted, 6,875 copied, 3 failed `GMOTOR_GMT_1.00`, 40,002 written); TRK shared names rewritten, IGA_TEXTURES included, audit 0 missing refs; full corpus 36,128 -> 36,125 written; 430 `.gtr` archives | 3 partial - full 19/19 model roots: 232 cars, 2,855 meshes, 5,113 archive members, 960 textures, 0 invalid/failed; 214 report-level unresolved CAS refs classified by audit as 152 external/shared mesh refs (0 package problems); 3 gear-ratio warnings (`gtr1_full_batch_20261215.json`) | Reused source TRKs reference GTR2 shared names (`teammaps2.gtr`, layout `Skies_*`). |
| GT Legends GTLSteam | 4 - 11/11 locations whole-game, 0 invalid; material parity 384/397 existing in stock GTR2 | 4 - full 29/29 model roots: 96 cars, 3,607 meshes, 13,903 archive members, 201 textures, 0 invalid/failed/unresolved; source physics preserved; mid-name style tokens `<N>` resolved (`gtl_full_batch_20261215.json`) | GTL track historically loaded and lapped in client (Level 5 evidence, 2026-12-06); vehicle batch fixed old-layout GMT and gMb encrypted config decoding. |
| Race 07 Race07Complete | 4 - 67/67 tracks converted, 0 validation failures; 107 distinct/150 instance unresolved refs (full corpus) | 4 - 33/33 cars converted, 0 validation failures | Cars accepted by client with a binary patch (Level 5 partial); tracks reach session entry, on-track blocked by runtime. |
| rFactor 1 RF1Vanilla | 4 - 16/16 locations, 0 invalid/errors | 4 - full 13/13 model roots: 272 `.veh`→`.car`, 1,535 meshes, 4,127 archive members, 527 textures, 0 invalid/failed/unresolved meshes, source physics preserved; per-vehicle upgrade `.hdc`/`.eng` variants emitted (e.g. rTrainer 1+1, Rayzor 3+3); 29 non-fatal `.hdc` refs + 1 `.veh` ref + 1 gear-ratio warning + unresolved virtual engine modifiers reported | 2026-12-15 `.veh` packaging: `.hdv→.hdc`, `.ini→.eng/.grb/.dmg`, `.pm→.sp`, `.tbc→.tyr`, `.gen→.cas`, `.sfx→.aud`; upgrade/GenString visual tokens and upgrade HDV/engine arithmetic variants resolved; audio `.aud` emitted. |
| BMW M3 Challenge | 4 - 1/1 track dir (GP+SP TRKs), 0 invalid | 4 - 2/2 vehicle dirs (BMW M3 + Safetycar) strict-valid + audit-clean: 17 `.car`, 57 meshes, 305 archive members (6 `.gtr`, including shared local `STEX.gtr`/`TALENT.gtr`), 33 textures, 0 failed/unresolved | `.bmw` archives are GMOTORMAS10 with GTR2-layout GMTs; converted `.bmw`/`.gtl` refs rewritten to `.gtr`; 26/26 same-name GMTs byte-identical to stock GTR2; 2026-12-15 `vehicle_batch --source-compare` report clean (source torque/gears/mass preserved). |
| Volvo The Game | 3 - 2,026/2,026 GMTs written; Chayka 1,161 + Gothenburg 396 meshes packaged, 0 failed | 3 - pre-packaging batch: 454 meshes, 856 archive members, 16 stubs; 0 failed; post-packaging batch pending (N30) | Same JCA key and layout as RaceRoom. |
| RaceRoom The Game | 4 - 4,226/4,226 GMTs written, 0 errors; Hockenheim GP/National/Short track packages complete (4,009 GMTs each, 0 failed) | 3 - pre-packaging batch: 202 meshes, 840 archive members, 38 stubs, 0 failed; post-packaging batch pending (N30) | Track/config mapping measured (`.aiw` 51/53 shared keys, `.cam` 20/21, `.gdb` 86 shared). |
| RaceRoom The Game 2 | 3 - 10,377/10,377 written (9,405 as-is + 972 racegmt-converted), 0 errors; Hockenheim 3 layouts (12,045) + Imola/Laguna/Nurburgring (5,878) packages complete, 0 failed | 3 - pre-packaging batch: 469 meshes, 1,385 archive members, 102 stubs, 0 failed; post-packaging batch pending (N30) | Hockenheim packages predate media-decryption fix; regenerate on demand. |
| Game Stock Car | 4 - 10/10 locations whole-game | 4 - full 2/2 model roots: 35 `.car`, 221 meshes, 669 archive members, 204 textures, 0 invalid/failed/unresolved, source physics preserved; VectraGT_SC 302.4 hp/1,540 kg clean; audio source/converted refs 42/42 | 2026-12-15 `.veh/.hdv/.ini/.pm/.tbc/.gen/.sfx` packaging; shared MAS converted/resolved; 40.4 s full batch. |
| Stock Car Extreme | 4 - 70/70 layouts packaged: 140,126 GMTs converted, 1,485 failed, 157,283 written (disk-verified) | 4 - full 21/21 model roots: 503 `.veh`→`.car`, 3,617 meshes, 8,584 archive members, 2,473 textures; 20/21 models strict-valid+audit-clean, source physics preserved, 0 converter unresolved refs; `F_Vee` invalid only due 1 zero-face source member `FVee.mas/F_VEE_CPIT_BODY_A.GMT` (2 CAS refs) | Full batch 250.1 s (`sce_full_batch_20261215.json`); 503/503 core refs recovered via embedded GSC.exe overlay (126 entries, 0 decode failures); GenString duplicate placeholder fix resolved 66 `<1>` wheel refs; warnings: 2 gear-ratio, 1 suspension-frequency. |
| Automobilista | 4 - 122/122 layouts packaged: 50,873 GMTs converted, 2,445 failed, 214,587 written; `Caruaru` v2 751/25/1,213 audit clean | 3 partial - **AMS embedded configs solved 2026-12-15** (`.index` path→GUID + `.keyMan` key map + LZMA): source-gap AMS **1,307/1,310 core-complete** via 364 embedded entries (0 decode failures; 3 HDVehicle missing); bounded `ARC_Camaro` batch clean (20 cars/124 meshes/385 members/101 textures); full AMS corpus batch pending (N1/N3/N9) | `--content-dir` converts each archive once; runtime acceptance open; reports `vehicle_source_gaps_post_ams_overlay_20261215.json`, `ams_arc_camaro_overlay_batch_20261215.json`, pre-fix `vehicle_source_gaps_20261215.json`/`ams_complete_subset_batch_20261215.json`. |
| Copa Petrobras de Marcas | 3 - 6/6 track layouts packaged (12,038 converted, 28 failed) | 4 - full 2/2 model roots: 18 `.car`, 910 meshes, 1,234 archive members, 52 textures, 0 invalid/failed/unresolved after GenString numeric token fix; embedded EXE overlays decode 17 configs; audio refs 42/42 | 2026-12-15 full batch 120.4 s; source physics preserved; report `copa_full_batch_20261215.json`. |
| Top Race 2009 | 3 - 18,190/18,311 GMTs written; 24/24 track layouts packaged (36,588 converted, 2 failed, 24 TRKs) | 4 - full 2/2 model roots: 41 cars, 154 meshes, 592 archive members, 241 textures, 0 invalid/failed/unresolved; source physics preserved (`toprace_full_batch_20261215.json`) | Old-layout loose GMT + gMb encrypted config fixes in converter. |
| Superleague Formula 2009 | 3 - 3,734/3,773 GMTs written; 6/6 track layouts packaged (3,636 converted, 0 failed) | 4 - full 2/2 model roots: 19 cars, 128 meshes, 445 archive members, 91 textures, 0 invalid; 3 unresolved .hdc refs non-fatal (`superleague_full_batch_20261215.json`) | gMb encrypted config decoding fixed in shared converter. |
| TC 2000 | 3 - 18,574/18,888 GMTs written; 24/24 track layouts packaged (30,332 converted, 2 failed) | 4 - full 1/1 model root: 36 cars, 277 meshes, 685 archive members, 185 textures, 0 invalid/unresolved; all 14 `.hdv` converted to `.hdc` (`tc2000_full_batch_20261215.json`) | Source `.hdv` gMb1.002f now decrypted in converter; source physics preserved. |
| Lexus IS F Track Time | 4 - oldgmt 1,712/1,712 written; 3/3 track layouts packaged (1,603 converted, 0 failed); carryover 1,573 validated | 4 - full 1/1 model root: 11 cars, 94 meshes, 217 archive members, 11 textures, 0 invalid/unresolved; 1 gear-ratio warning (`lexus_full_batch_20261215.json`) | Mixed plain/encrypted MAS members handled. |
| Sports Car GT | 4 - 61/61 archives packaged v3 (13,292 VRL converted, 1 failed `VEGA/FNCE02`, 2,588 copied, 15,880 written); `.vrl` members renamed `.gmt`; `.scene` AIW warnings source-side; `dat/Scene.mas` 160 old `.scn` + 29 old-format `.aiw` + 5 `.prt` (mapping open N32) | 1 partial - legacy `VEHICLE.MAS` parser/pairing done: 56 `.VEH` + `DEFAULT.VHS`, 6 CDB VRLs/car (336 refs), 0 structural problems; GTR2 car mapping open (N10/N32) | Includes `Mas/*.mas` (59) + `dat/VEHICLE.MAS`, `dat/Scene.mas`; single invalid member classified; archive `scgt_vehicle_probe_20261215.json`. |
| F1 2000 | 4 - 17/17 layouts (14,177 converted, 0 failed, 17,898 written); `.vrl` members renamed `.gmt`, TRK MeshFile `.gmt`; shared CDB/CMAPS resolved; AIW `wp_score` warnings source-side | 2 partial - batch probe 13 model roots/25 cars legacy `.VHS/.VEH` with no `.cas/.eng/.hdc` emitted; old-format mapping open (`f12000_full_batch_20261215.json`) | Batch VRL 25,392/25,392; textures extract as BMP; F1 legacy VHS format needs adapter. |
| F1 Championship Season 2000 | 4 - 17/17 layouts (14,177 converted, 0 failed, 17,898 written; identical to F1 2000) | 2 partial - byte-identical copy of F1 2000; same legacy `.VHS` vehicle path | `.vrl` members renamed `.gmt`, TRK MeshFile `.gmt`; AIW source-side `wp_score` warnings. |
| F1 2001 | 4 - 17/17 layouts (13,803 converted, 3 failed malformed `.mts`, 19,172 written); `.mts` members renamed `.gmt`, TRK MeshFile `.gmt`, materials emitted; audit 0 missing | 3 partial - batch probe 29 cars/770 meshes/1,067 members, unresolved 141 (from 371 after filename-token + `.mts`->`.gmt` fixes), missing `.eng` and per-team TEAM.gtr ambiguity (`f12001_full_batch_20261215.json`) | 17 `.hdv` → `.hdc`; batch family 11,365 `.mts` (90,416/90,419 family total; 3 `not_cube_mts`). |
| F1 2002 | 4 - 17/17 layouts (16,180 converted, 0 failed, 23,325 written); `.mts` members renamed `.gmt`, TRK MeshFile `.gmt`, materials emitted; audit 0 missing | 3 partial - batch probe 29 cars/748 meshes/1,203 members/129 textures, unresolved 117 (from 372), missing `.eng` + shared TEAM.gtr ambiguity (`f12002_full_batch_20261215.json`) | 13,100 MTS members; embedded MTS materials emitted (template fallback). |
| F1 Challenge 99-02 | 3 - 14,834 MTS members; full MTS-family run wrote 90,416/90,419 (200/200 sampled re-parse) | 2 partial - 0 models discovered (descriptor-less archive path open) | Embedded MTS materials parsed and emitted (template fallback for unparseable tables). |
| NASCAR Thunder 2003 | 4 - 60/60 layouts v3: 25,968 converted, 0 failed, 56,692 written; `.mts`->`.gmt`; audit 0 missing (2 source-side AIW bitfields warnings) | 3 partial - batch probe 69 cars/391 meshes/1,365 members/760 textures, unresolved 69 (from 571 after `.mts`->`.gmt` rewrite), audit not clean (`nt2003_full_batch_20261215.json`) | `.hdv`→`.hdc` 70/70. |
| NASCAR Thunder 2004 | 4 - 26 track folders v3 (14,095 converted, 0 failed, 18,542 written); `.mts`->`.gmt`; audit 0 missing | 2 partial - 0 models discovered (descriptor-less archive path open) | 81 `.skn` skins parse. |
| NASCAR SimRacing | 4 - 125/125 layouts v3: 120,939 converted, 0 failed, 167,295 written; `.mts`->`.gmt`; audit 0 missing; MTS batch 90,416/90,419 | 3 partial - batch probe 181 cars/526 meshes/3,297 members/1,533 textures, unresolved 5,457 (from 11,545 after `.mts`->`.gmt` rewrite), audit not clean (`nsr_full_batch_20261215.json`) | Vertex buffer + bind-matrix bone table decoded 2026-12-13. |

## Declared simulators without a local corpus

The declared scope list (`knowledge/topics/simulator-inventory.md`) is reconciled against
the corpora actually present under `../isimotor/`. No local corpus exists for: **ARCA Sim
Racing**, **Simulador Turismo Carretera**, **STC 2012**, **Formula Truck** and **rFactor
2**; the Race 07 family is covered as present via `Race07Complete` (standalone Race – The
WTCC Game / GTR Evolution / STCC / Race On are not separate local corpora). These remain
unmeasured rather than failed; any future corpus addition needs the same inventory first.
The per-title reconciliation table, alias mapping and missing-corpus intake checklists live in
`docs/simulator-coverage.md` (guarded by `tests/test_simulator_coverage.py`).

## Shared blockers

- **Runtime acceptance (Levels 5–6)**: no page-fault-free GTR2 launch in this
  environment. `win32u` fails before loading `winex11` because the wineserver's
  `check_object_access` denies `\\Device` creation (`c0000022`); the GDI shared handle
  table is never created and 64-bit gdi32 faults at `null+0x36E`. GE-Proton fails in its
  32-bit loader; host Wine was built without Vulkan. See `knowledge/topics/runtime-wine.md`
  and `docs/runtime-fault-debugging.md`.
- ~~**CUBE MTS 4.20 / skinned geometry**~~ **RESOLVED 2026-12-13**: positions are in the
  vertex buffer; skinned vertices carry weights and bone indices plus a bind-matrix bone
  table. 200/200 sampled MTS convert in every corpus.
- **Binary `.hdv` variant** (`gMb1.002f`): payload has random-like entropy, no zlib, no
  single-byte XOR key.
