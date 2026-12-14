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
| GTR (2004) GTR1Vanilla | 3 - 14/14 locations packaged (39,934 output files, 3 failed members = the `GMOTOR_GMT_1.00` files); full corpus 36,128 scanned -> 36,125 written; 430 `.gtr` archives | 3 - 232 car stubs, 960 archive members, 0 failed | Track-package driver not yet run for GTR1. |
| GT Legends GTLSteam | 4 - 11/11 locations whole-game, 0 invalid; material parity 384/397 existing in stock GTR2 | 3 - 96 car stubs, 201 archive members, 0 failed | GTL track historically loaded and lapped in client (Level 5 evidence, 2026-12-06). |
| Race 07 Race07Complete | 4 - 67/67 tracks converted, 0 validation failures; 107 distinct/150 instance unresolved refs (full corpus) | 4 - 33/33 cars converted, 0 validation failures | Cars accepted by client with a binary patch (Level 5 partial); tracks reach session entry, on-track blocked by runtime. |
| rFactor 1 RF1Vanilla | 4 - 16/16 locations, 0 invalid/errors | 4 - 12/12 top-level vehicle dirs, 0 failed; manifest + key map | Audio: `.sfx`→`.aud` mapping wired (`.aud` emitted). |
| BMW M3 Challenge | 4 - 1/1 track dir (GP+SP TRKs), 0 invalid | 4 - 2/2 vehicle dirs (BMW M3 + Safetycar) convert, 35 archive members, 33 textures, 0 failed | `.bmw` archives are GMOTORMAS10 with GTR2-layout GMTs; 26/26 same-name GMTs byte-identical to stock GTR2. |
| Volvo The Game | 2 - 2,026 GMTs convert (full run with RaceRoom) | 3 - 454 meshes, 856 archive members, 0 failed | Same JCA key and layout as RaceRoom. |
| RaceRoom The Game | 3 - 4,226/4,226 GMTs written, 0 errors; Hockenheim GP/National/Short track packages complete (4,009 GMTs each, 0 failed) | 3 - 202 meshes, 840 archive members, 0 failed | Track/config mapping measured (`.aiw` 51/53 shared keys, `.cam` 20/21, `.gdb` 86 shared). |
| RaceRoom The Game 2 | 3 - 10,377/10,377 written (9,405 as-is + 972 racegmt-converted), 0 errors; Imola/Laguna/Nurburgring packages running | 3 - 469 meshes, 1,385 archive members, 0 failed | |
| Game Stock Car | 4 - 10/10 locations whole-game | 3 - 206 archive members, 0 failed | |
| Stock Car Extreme | 3 - in GSC batch family; 70 track layouts running (2026-12-13) | ? | Shares the ISI skip=4 decoder. |
| Automobilista | 3 - `track_to_gtr2.py` packages tracks (MAS converted + TRK synthesized + SimBin AIW); Ibarra full package 1,473 written (114 quality-gate rejects reviewed: all `no_submeshes`); full-corpus shared-content run in progress | ? | `--content-dir` converts each archive once; runtime acceptance still open. |
| Copa Petrobras de Marcas | 3 - 6/6 track layouts packaged (12,038 converted, 28 failed) | ? | GSC batch family. |
| Top Race 2009 | 3 - 18,190/18,311 GMTs written; 24/24 track layouts packaged (36,588 converted, 2 failed, 24 TRKs) | 3 - 118 meshes, 359 archive members, 0 failed | |
| Superleague Formula 2009 | 3 - 3,734/3,773 GMTs written; 6/6 track layouts packaged (3,636 converted, 0 failed) | 3 - 91 archive members, 0 failed | |
| TC 2000 | 3 - 18,574/18,888 GMTs written; 24/24 track layouts packaged (30,332 converted, 2 failed) | 3 - 156 archive members, 0 failed | 14 `.hdv`: 11 convert to `.hdc`, 3 binary variant unsupported. |
| Lexus IS F Track Time | 4 - oldgmt 1,712/1,712 written; 3/3 track layouts packaged (1,603 converted, 0 failed); carryover 1,573 validated | 3 - 11 archive members, 0 failed | Mixed plain/encrypted MAS members handled. |
| Sports Car GT | 2 - 13,292/13,293 VRL members | ? | Single invalid member classified (internally inconsistent). |
| F1 2000 | 2 - 118/118 MAS read; 25,392 VRL members converted | 3 - 50 archive members, 0 failed | Textures extract as BMP (1,355 in a 40-archive sample). |
| F1 Championship Season 2000 | 2 - 118 type-5 MAS read OK; VRL variant decoded (100/100) | 3 - vehicle batch | Subset of the F1 2000 format family. |
| F1 2001 | 3 - 80/80 MAS read; 17/17 layouts packaged, 13,803 converted / 3 failed, 19,172 written | 3 - 29 archive members | 17 `.hdv` → `.hdc` (15 uppercase `.HDV`, case fix). |
| F1 2002 | 3 - 63/63 MAS read; 13,100 MTS members; 17/17 layouts packaged, 16,180 converted / 0 failed, 23,325 written | 3 - 115 archive members, 129 textures | |
| F1 Challenge 99-02 | 2 - 14,834 MTS members; full MTS-family run wrote 79,054/79,054 | 3 - 42 archive members, 132 textures | |
| NASCAR Thunder 2003 | 2 - 179/179 MAS read; MTS sample 8 written; `.hdv`→`.hdc` 70/70 | 3 - 760 archive members, 760 textures, 0 failed | |
| NASCAR Thunder 2004 | 2 - 136/136 MAS read; MTS sample 0 written | 3 - 236 archive members, 239 textures, 0 failed | 81 `.skn` skins parse. |
| NASCAR SimRacing | 4 - full MTS corpus converts (79,054/79,054 across the five MTS titles) | 3 - 823 archive members, 1,533 textures, 0 failed | Vertex buffer + bind-matrix bone table decoded 2026-12-13. |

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
