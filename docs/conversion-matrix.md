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
| GTR (2004) GTR1Vanilla | 3 - 14/14 locations packaged (39,934 output files, 3 failed members = the `GMOTOR_GMT_1.00` files); full corpus 36,128 scanned -> 36,125 written; 430 `.gtr` archives | 3 - 232 car stubs, 960 archive members, 0 failed | Reused source TRKs reference GTR1-only shared names (`teammaps.gtr`, `Skies.gtr`) — fix planned (§12.6). |
| GT Legends GTLSteam | 4 - 11/11 locations whole-game, 0 invalid; material parity 384/397 existing in stock GTR2 | 3 - 96 car stubs, 201 archive members, 0 failed | GTL track historically loaded and lapped in client (Level 5 evidence, 2026-12-06). |
| Race 07 Race07Complete | 4 - 67/67 tracks converted, 0 validation failures; 107 distinct/150 instance unresolved refs (full corpus) | 4 - 33/33 cars converted, 0 validation failures | Cars accepted by client with a binary patch (Level 5 partial); tracks reach session entry, on-track blocked by runtime. |
| rFactor 1 RF1Vanilla | 4 - 16/16 locations, 0 invalid/errors | 4 - 12/12 top-level vehicle dirs, 0 failed; manifest + key map | Audio: `.sfx`→`.aud` mapping wired (`.aud` emitted). |
| BMW M3 Challenge | 4 - 1/1 track dir (GP+SP TRKs), 0 invalid | 4 - 2/2 vehicle dirs (BMW M3 + Safetycar) convert, 35 archive members, 33 textures, 0 failed | `.bmw` archives are GMOTORMAS10 with GTR2-layout GMTs; 26/26 same-name GMTs byte-identical to stock GTR2. |
| Volvo The Game | 3 - 2,026/2,026 GMTs written; Chayka 1,161 + Gothenburg 396 meshes packaged, 0 failed | 3 - 454 meshes, 856 archive members, 0 failed | Same JCA key and layout as RaceRoom. |
| RaceRoom The Game | 4 - 4,226/4,226 GMTs written, 0 errors; Hockenheim GP/National/Short track packages complete (4,009 GMTs each, 0 failed) | 3 - 202 meshes, 840 archive members, 0 failed | Track/config mapping measured (`.aiw` 51/53 shared keys, `.cam` 20/21, `.gdb` 86 shared). |
| RaceRoom The Game 2 | 3 - 10,377/10,377 written (9,405 as-is + 972 racegmt-converted), 0 errors; Hockenheim 3 layouts (12,045) + Imola/Laguna/Nurburgring (5,878) packages complete, 0 failed | 3 - 469 meshes, 1,385 archive members, 0 failed | Hockenheim packages predate media-decryption fix; regenerate on demand. |
| Game Stock Car | 4 - 10/10 locations whole-game | 3 - 206 archive members, 0 failed | |
| Stock Car Extreme | 4 - 70/70 layouts packaged: 140,126 GMTs converted, 1,485 failed, 157,283 written (disk-verified) | ? | Shares the ISI skip=4 decoder; car-side batch not yet measured (§12.8). |
| Automobilista | 4 - 122/122 layouts packaged: 50,873 GMTs converted, 2,445 failed, 214,587 written with shared `--content-dir` (disk-verified); `Caruaru` unresolved shared refs (§12.6) | ? | `--content-dir` converts each archive once; car-side batch not yet measured (§12.8); runtime acceptance still open. |
| Copa Petrobras de Marcas | 3 - 6/6 track layouts packaged (12,038 converted, 28 failed) | ? | GSC batch family; single-car conversion probe succeeded (`CamaroSS_SC`: 129 meshes, 0 failed); full car batch pending (§12.8). |
| Top Race 2009 | 3 - 18,190/18,311 GMTs written; 24/24 track layouts packaged (36,588 converted, 2 failed, 24 TRKs) | 3 - 118 meshes, 359 archive members, 0 failed | |
| Superleague Formula 2009 | 3 - 3,734/3,773 GMTs written; 6/6 track layouts packaged (3,636 converted, 0 failed) | 3 - 91 archive members, 0 failed | |
| TC 2000 | 3 - 18,574/18,888 GMTs written; 24/24 track layouts packaged (30,332 converted, 2 failed) | 3 - 156 archive members, 0 failed | 14 `.hdv`: 11 convert to `.hdc`, 3 binary variant unsupported. |
| Lexus IS F Track Time | 4 - oldgmt 1,712/1,712 written; 3/3 track layouts packaged (1,603 converted, 0 failed); carryover 1,573 validated | 3 - 11 archive members, 0 failed | Mixed plain/encrypted MAS members handled. |
| Sports Car GT | 2 - 13,292/13,293 VRL members; 61/61 track archives packaged (13,292 converted, 1 failed) | 0/1 - no `.veh/.car` loose files; legacy car data uninvestigated | Single invalid member classified (internally inconsistent). |
| F1 2000 | 2 - 118/118 MAS read; 25,392 VRL members converted | 3 - 50 archive members, 0 failed | Textures extract as BMP (1,355 in a 40-archive sample). |
| F1 Championship Season 2000 | 2 - 118 type-5 MAS read OK; VRL variant decoded (100/100) | 3 - vehicle batch | Subset of the F1 2000 format family. |
| F1 2001 | 3 - 80/80 MAS read; 17/17 layouts packaged, 13,803 converted / 3 failed, 19,172 written; 11,365 `.mts` now in batch family (90,416/90,419 family total) | 3 - 29 archive members | 17 `.hdv` → `.hdc` (15 uppercase `.HDV`, case fix); 6,032 track `.mts` (6,030 valid), 3 `not_cube_mts` skips family-wide. |
| F1 2002 | 3 - 63/63 MAS read; 13,100 MTS members; 17/17 layouts packaged, 16,180 converted / 0 failed, 23,325 written | 3 - 115 archive members, 129 textures | Embedded MTS materials parsed and emitted (template fallback for unparseable tables). |
| F1 Challenge 99-02 | 3 - 14,834 MTS members; full MTS-family run wrote 90,416/90,419 (200/200 sampled re-parse) | 3 - 42 archive members, 132 textures | Embedded MTS materials parsed and emitted (template fallback for unparseable tables). |
| NASCAR Thunder 2003 | 2 - 179/179 MAS read; MTS sample 8 written; `.hdv`→`.hdc` 70/70 | 3 - 760 archive members, 760 textures, 0 failed | |
| NASCAR Thunder 2004 | 2 - 136/136 MAS read; MTS sample 0 written | 3 - 236 archive members, 239 textures, 0 failed | 81 `.skn` skins parse. |
| NASCAR SimRacing | 4 - 125/125 layouts packaged: 92,022 MTS meshes converted, 0 failed, 133,635 written; MTS family 90,416/90,419 | 3 - 823 archive members, 1,533 textures, 0 failed | Vertex buffer + bind-matrix bone table decoded 2026-12-13. |

## Declared simulators without a local corpus

The declared scope list (`knowledge/topics/simulator-inventory.md`) is reconciled against
the corpora actually present under `../isimotor/`. No local corpus exists for: **ARCA Sim
Racing**, **Simulador Turismo Carretera**, **STC 2012**, **Formula Truck** and **rFactor
2**; the Race 07 family is covered as present via `Race07Complete` (standalone Race – The
WTCC Game / GTR Evolution / STCC / Race On are not separate local corpora). These remain
unmeasured rather than failed; any future corpus addition needs the same inventory first.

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
