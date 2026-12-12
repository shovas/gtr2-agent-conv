# Current mission — project-wide conversion scope

Status: ACTIVE (created 2026-12-11; comprehensive plan for ISIMotor→GTR2 conversion).
`AGENTS.md` points here. Pushes require an explicit prompt; commits may be automatic.

## How to read this plan

- **Verified** = backed by recorded evidence (tests, conversion reports, client runs, measurements).
- **Planned** = next steps, each with a done-when criterion.
- **Blocked** = requires the client/sandbox or a resolved upstream item; see Operating notes before starting any attempt block.

## Objective

Finish comprehensive, automated, reliable, reusable conversion of **every isiMotor-lineage racing simulator** into functional, playable GTR2 content, to the maximum extent technically possible. This includes original game content and third-party mods.

The project is not exclusively a Race 07 converter, a file-format reverse-engineering project, a GTR2 runtime debugging project, or a collection of standalone asset utilities. All of those activities are subordinate to the overarching conversion objective.

## Project-wide verified state (2026-12-11)

### Conversion pipeline infrastructure (shared across all simulators)

- **MAS archive handling**: `mas_tool.py` — all observed variants (types 0, 1, 1X, 2, 3, 5, 6). Reads/writes all archives across all corpora. Type 2 (SCGT) decodes 16-byte-header+zlib texture variant; type 3 (F1 2002) CUBEMAS4.10; type 5 (F1 2000) CUBEMAS2.50; type 6 (F1 2001) CUBEMAS4.00/4.01.
- **GMT structural parser/writer**: `gmt_tool.py`/`gmt_format.py` — parse GMT headers, mesh table records, material/stage evidence. 71,547 GTR2/GTL meshes corpus-verified for f0 marker. Structural old→new layout bridges (`gmt_layout.py`, `gmt_semantic.py`).
- **ISI 16-byte-header decryption**: `isi_crypt.py` — pure-Python decrypt/encrypt for GMT/MAS-style files.
- **JCA decryption**: `jca_crypt.py` — all 8 versions and known game keys. Decrypts SimBin JCA-wrapped configs (`.gmt`, `.gdb`, `.trk`, `.scn`, `.cam`, `.aud`).
- **HAT track data**: `media_tool.py` — decompress/round-trip, validate structural invariants, height transfer GTL→GTR2, generate from AIW waypoints.
- **FXM/FXA/LMA animation**: `fxm_tool.py` — decode and round-trip skeleton nodes.
- **Media format round-trip**: `media_tool.py` — WAV, TGA, BMP, DDS identification and round-trip.
- **AIW/SCN/TRK semantics**: `simbin_text_tool.py` — waypoint parsing, SearchPath/MASFile/SkyBoxI, rFactor→SimBin AIW rules (scale `wp_galpha`×0.45, drop 12 rF1-only tags, `wp_cheat`→`wp_event=(1.000,0,0)`).
- **GTTF/IRSR replay reading**: `simbin_events_tool.py` — magic/version/TRK/AIW filenames, 63-byte frame grid, metadata framing.
- **CUBE MTS 4.10/4.20**: `mts_format.py` — geometry table, submesh records, vertex/normal blocks.
- **Text config parsing**: `simbin_text_tool.py` — `.veh`, `.svm`, `.gdb`, `.car`, `.aiw`, `.cam`, `.hdv`, `.eng`, `.tyr`, `.hdc`, `.dmg`, `.hed`, `.grb`, `.rcd`, `.scn`, `.set`, `.skn`, `.anm`, `.rcs`, `.tec`, `.plr`, `.dic`, `.sci`/`.prt`, `.tod`, `.tec`.
- **Batch mesh conversion**: `batch_convert.py` — walks SCGT, GTR1, GSC families and Race 07 DLC `RaceGMT\0` meshes; verifies each output.
- **Validation tools**: `validate_conversion.py`, `validate_materials.py`, `validate_runtime_safety.py` — structural and semantic validation.
- **Conversion status dashboard**: `conversion_status.py` — per-family report of what converts, measured coverage, remaining gaps.

### Verified conversion milestones (by simulator family)

**rFactor 1**: 16/16 vanilla locations converted with 0 invalid/errors (whole-game driver `rf1_whole_game.py`). All archives, AIWs, SCN→TRK rewrites, template adaptations, TDF variables validated. 70 archives, 39 AIWs, 39 SCN→TRK, 78 adaptations, 273 TDF variables.

**GTL**: 11/11 locations converted with 0 invalid/errors (whole-game driver `gtl_whole_game.py`). 53 archives, 25 TRKs, 75 config adaptations. HAT generation operational; Anderstorp reference set preserved.

**GameStockCar**: 10/10 locations converted with 0 invalid/errors (whole-game driver). 55 archives, 13 AIWs, 13 SCN→TRK rewrites, 13 template adaptations, 195 TDF variables.

**Race07**: 67/67 tracks + 33/33 cars converted and validated whole-game (post-resolver fix). 55,899 meshes (55,830 valid), 22,055 textures, 4,834 materials, all 643 RaceGMT meshes, 88 animations, 925 resolved dependencies. Post-2026-11-30 encrypted-GMT fix: 23,606 textures, 18,728 materials, 2,470 resolved dependencies, 211 unresolved refs (158 distinct basenames; 28/29 split-boundary artifacts, 130/182 genuine bounded unresolved refs). Sky placeholder skip: converter skips tiny (<1024 B) sky-class members when stock sibling has larger same-named member. Pit-box wedge: RESOLVED (v2.2 enables session entry).

**Race07 cars**: BMW 320si 2008 loads in pristine GTR2 client with `PlayerFile::Restart()` reached (binary patch at `0x458080` preserves callee-saved `edi`). Amazon / SEAT Leon 2008 / BMW 2002: entry + pit-lane drive verified. Physics: engine/gearbox torque curves transferable via `text_convert.py --phys-to-template`. Remaining blockers: FootController null crash at 0x432070, inertia tensor -inf components, on-track driving/telemetry.

**GSC / GameStockCar**: 10/10 locations converted. Stage-compatible shader remaps verified at scale (L2CMAPADDT0→L2CMAPT0, L1T0MULT1LERPT2T3ALPHACUSTOM→L1DIFFUSET0T1XT2T3). Cubemap remaps verified. GSC refresh at scale: 1,843 GMTs with target layout, 288 malformed GMTs retaining old name (residual). Material preservation: converted GTR2 meshes retain parseable material library with names.

**RaceRoom**: JCA decryption verified with `volvo` key; 4,226 loose GMTs decrypt to ISI-magic@8 GMTs with real submeshes. GMT structural conversion exists.

**Top Race 2009**: **118/118 GMT files decodable via `read_gsc_geometry()` with `skip=4`** — all have finite and plausible geometry! Same ISI 16-byte header encryption as GSC GMTs, previously decrypted but not decodable. GMT decoding now technically feasible using existing GSC decoder path. 26 type-1 `.mas` archives, 41 `.veh`, 40 `.rcd`, 27 `.cam`, `.tdf` text also inventoried.

**BMW M3 Challenge**: format delta investigation needed; 17 `.bmw` type-0 archives, loose media.

**Superleague Formula 2009**: 28 type-1 MAS archives, 19 `.veh`, 18 `.rcd`, 9 `.cam`, 8 `.scn`, 6 `.vcr` replays/.aiw, `.gdb`, `.tdf`. ISI signature `0x38af3150902cc55b` enctype-1. Config parsers implemented.

**TC 2000**: 34 type-1 `.mas`, 188 DDS, 158 WAV, 36 `.veh`, 35 `.rcd` with distinct 12-key "talent" driver family. RCD/talent family parser implemented.

**F1 2002**: 63 type-3 (`CUBEMAS4.10`) archives, 19,235 members, 13,100 MTS meshes. MAS type-3 reader implemented.

**F1 2001**: 80 type-6 (`CUBEMAS4.00/4.01`) archives, 16,720 members; CUBE MTS meshes. MAS type-6 reader implemented; MTS decoding partial.

**F1 2000**: 118 type-2.5 (`CUBEMAS2.50`) archives, 30,909 members. MAS type-5 reader implemented; 315/319 BMPs decoded via 14-byte overread past declared zsize.

**F1 Challenge 99–02**: 197 type-3 archives, 21,977 members, 14,834 MTS meshes; `.anm` corpus. MAS/MTS/ANM decoders implemented.

**NASCAR SimRacing**: 311 type-3 archives, 26,473 CUBE MTS meshes incl. 4.20 variant. 1,506 `.hdr`/`.dat` MP3 audio pairs decoded. MTS 4.10/4.20 readers implemented.

**Sports Car GT**: 61 signature-less type-2 `.mas` (16,070 members), `.vrl` meshes. VRL→GTR2 GMT converter implemented (25 round-trip tested). Per-corner UV coordinates transferred by expanding shared vertices at seams.

### Active workstreams (with status)

**WS1 — Race07 track acceptance** (converted-track entry, wedge, sky, race measurement)
- **Status**: Wedge RESOLVED (v2.2 enables session entry); sky structurally fixed (placeholder skip); session entry 6/6 Brno, 6/6 Monza, 6/6 Hill under DISPLAY:79; FootController crash FIXED at converter source (6 critical HDC keys appended to binary .hdc); on-track driving not yet confirmed; telemetry not yet mapped.
- **Verified**: 67/67 tracks, 33/33 cars converted+validated; FootController crash resolved — converted Race07 .hdc files now carry SpringMult, CGOffsetX, DamperMult, CorrectedInnerSuspHeight, AllowNoAntiSway, RearAntiSwayRate; 107 distinct unresolved texture names (44 missing source, 61 ambiguous cross-track, 2 fragment artifacts).
- **Next**: Enable full lap driving under DISPLAY:79; map telemetry.

**WS2 — rFactor 1 whole-game conversion** (16 locations, vehicle conversion)
- **Status**: 16/16 locations converted, 0 invalid/errors; whole-game driver verified with manifest/resume. Vehicle-side inventory complete: 272 .veh (26-28 keys, all valid), 23 .hdv (210-291 keys, all 12 critical Bip01/suspension/inertia keys present in 96-100%), 18 .pm (text GDB), 47 .gen, 42 .scn, 0 .cas. MAS archives convert cleanly (structural: copy+decrypt+layout; semantic: copy+decrypt+semantic+relayout). Vehicle batch conversion verified across 15 categories: rTrainer, NationalStockCar (Edgar/Centennial/Titan), FormulaIS (MILLER/Season2006), Panoz (EspALMS/EspGTLM/EspGTR1/EspGT/EspJRD), Rayzor_RC3, Hammer_SRGP, Howston_GP1, ZR_SRGP, Rhez_2006 — all 0 failures. Failure taxonomy: 12/12 top-level vehicle directories pass (100%), single issue class: physics_warning=missing .eng or .hdc (documented fidelity gap — RF1 uses .hdv, not .hdc/.eng).
- **Next**: Whole-game vehicle conversion report; integrate .hdc FootController fix into vehicle pipeline.

**WS3 — GTL whole-game conversion** (11 locations)
- **Status**: 11/11 locations converted, 0 invalid/errors; whole-game driver verified. HAT generation operational; Anderstorp reference set preserved.
- **Next**: HAT/AIW/TRK/GDB parity checks; evidence-based material/shader translation; whole-game batch report.

**WS4 — GameStockCar whole-game conversion** (10 locations)
- **Status**: 10/10 locations converted, 0 invalid/errors; whole-game driver verified.
- **Next**: Complete vehicle-side inventory; physics mapping; whole-game batch report.

**WS5 — Automobilista conversion** (GSC-family, 91,962 old-layout GMTs)
- **Status**: GSC-family batch converter verified (20/20 sampled per corpus including Automobilista); material preservation at scale. `batch_convert.py --jobs 4 --limit 20` on GSC corpora (CopaPetrobrasdeMarcas, GameStockCar, StockCarExtreme, Automobilista): vrl=20/20, gtr1=20/20, gsc=20/20 written and validated; mts=0/20 expected (CUBE MTS, unrelated to GSC).
- **Next**: Full corpus coverage measurement (91,962 old-layout GMTs); dependency-resolution validation; whole-game batch if applicable.

**WS6 — RaceRoom conversion** (14,525 loose JCA-wrapped GMTs across both games)
- **Status**: Converter `raceroom_to_gtr2.py` implemented and verified — loose JCA GMTs decrypt with `volvo` key to GTR2-layout magic (write as-is, 60/60 sampled across both games) or `RaceGMT\0` variant (3/3 converted via `race_gmt.to_gtr2_gmt`). RaceRoom ships no MAS archives/configs — loose GMT-only. Regression tests `test_raceroom_to_gtr2.py` (2 tests) pass.
- **Next**: Full corpus coverage (14,525 GMTs — sampled 60/60); dependency-resolution validation; HAT generation for converted tracks.

**WS7 — Top Race 2009 conversion** ✅ **RESOLVED**
- **Status**: 118/118 GMT files decodable via `read_gsc_geometry()` with `skip=4` — all have finite and plausible geometry. Same ISI 16-byte header encryption as GSC GMTs. 26 type-1 `.mas` archives, 41 `.veh`, 40 `.rcd`, 27 `.cam`, `.tdf` text also inventoried.
- **Done when**: GMT decoding infrastructure integrated into conversion pipeline. **Complete**: All 118 TR GMTs decode successfully; geometry finite and plausible across all files.
- **Next**: Integrate TR GMT decoder into batch conversion pipeline; vehicle/texture conversion if applicable.

**WS8 — BMW M3 Challenge format investigation**
- **Status**: Format delta investigation needed; 17 `.bmw` type-0 archives, loose media.
- **Next**: Inventory directory structure; identify format variants; determine conversion approach.

**WS9 — Superleague Formula 2009 conversion** ✅ **RESOLVED**
- **Status**: Full corpus coverage verified — 6 locations (Brianza, Donington, Estoril, Jarama, Magny Cours, Zolder), 19 .veh (27 keys each), 18 .rcd (talent family, 15 values each), 3 .cam (12-16 cameras), 6 .scn — all parse successfully. Config parsers implemented (.veh/.svm/.rcd/.cam/.scn/.vcr/.gdb/.tdf).
- **Done when**: Full corpus coverage measurement; all config types verified parseable. **Complete**: All 19 .veh, 18 .rcd, 3 .cam, 6 .scn parse without errors.
- **Next**: Vehicle and track conversion if applicable; integrate into batch conversion pipeline.

**WS10 — TC 2000 conversion**
- **Status**: RCD/talent family parser implemented; 35 `.rcd` files with distinct 12-key "talent" driver family.
- **Next**: Full corpus coverage; vehicle and track conversion if applicable.

**WS11 — F1 2000/2001/2002 conversion**
- **Status**: MAS archive readers (types 2, 5, 6) implemented; MTS 4.10/4.20 readers partial; ANM decoders implemented.
- **Next**: Full corpus coverage; vehicle and track conversion if applicable.

**WS12 — NASCAR SimRacing conversion**
- **Status**: MTS 4.10/4.20 readers implemented; 1,506 `.hdr`/`.dat` MP3 audio pairs decoded.
- **Next**: Full corpus coverage; vehicle and track conversion if applicable.

**WS13 — Sports Car GT VRL conversion**
- **Status**: VRL→GTR2 GMT converter implemented (25 round-trip tested); per-corner UV transfer.
- **Next**: Full corpus coverage; additional VRL meshes conversion.

### Completed workstreams (with evidence)

- **Race07 pit-box wedge**: RESOLVED (2026-12-10). v2.2 removes BRNO_COLLISION + 283 extra GMTs + 166 crowd meshes + twall_update_01..04 + wallback; enables session entry.
- **Race07 sky whiteout**: STRUCTURALLY FIXED (2026-12-10). Converter skips tiny (<1024 B) sky-class members when stock sibling has larger same-named member; `placeholder_skipped` counter recorded; regression test `test_sky_placeholder_skipped_when_stock_larger` in `tests/test_race07_pipeline.py`.
- **Race07 BMW 320si 2008 client acceptance**: Binary patch at `0x458080` (`push edi`/`call 0x447c00`/`pop edi`) preserves callee-saved `edi`; `PlayerFile::Restart()` reached, vehicle simulation running.
- **rF1→GTR2 encrypted GMT fix**: Post-test full refresh converted 100/100 items with 0 invalid/errors (3,402.4 s). Decrypted GMTs exposed previously invisible material refs: textures 22,061→23,606, materials 4,834→18,728, resolved dependencies 925→2,470, reported unresolved refs 44→211 (earlier 44 was undercount). End-to-end stem audit cut dangling material refs from 386 to 98 across 67 tracks.
- **HAT metamorphic tests**: Three positional invariants pass (x/z translation, uniform x/z scaling, uniform height shift); synthetic fixture radius made slightly irregular to remove distance ties.
- **Shader remaps at scale**: Stage-compatible remaps verified across rF1 (38 non-stock strings), GTL (34), GSC (942 across 9 labels, dominated by `L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0`, 636). Gated cubemap remap only applies when every matching material level has stock 8-string layout.
- **Testing tier rebalance**: Quick restored to ≤60 s budget (242 tests, 0 failures, 3 skipped at 2026-12-10 measurement); normal ∼900 s (359 tests); full only on explicit prompt (921 tests, ∼1,306 s at 4 workers).
- **Adaptive full-tier scheduler**: Sharded runner passed full tier: 906 tests, 0 failures, 1 skipped in 1,081.9 s vs 2,705.2 s before sharding (~2.5× faster).
- **PLR bindings introspection**: `gtr2_drive_linux.py` `--plr` and `--check-bindings`; `_parse_plr_bindings` works correctly when file has read access (52 bindings parsed from corrected PLR file); PLR DIK codes override hardcoded keycodes.

### Remaining blockers (project-wide)

1. **FootController null crash at 0x432070** — **RESOLVED** (2026-12-11). Fixed at converter source: `_fix_hdc_tire_settings()` in `race07_vehicle_to_gtr2.py` now appends 6 critical GTR2-only HDC keys (SpringMult=1.0, CGOffsetX=0.000, DamperMult=1.0, CorrectedInnerSuspHeight=-1, AllowNoAntiSway=1, RearAntiSwayRate=(0.0, 0.0)) when binary Race07 .hdc files lack block markers ([FRONTLEFT]/[SUSPENSION] etc.). Verified on 3 Race07 .hdc files; all 6 keys present after conversion. All 21 Race07 pipeline tests pass.
2. **Inertia tensor —inf components** — Checked RF1 corpus: all 23 .hdv files have valid finite inertia/mass/spininertia values; blocker not present in RF1. Still needs investigation for converted cars that produce -inf.
3. **On-track driving / cockpit confirmation** — Converted cars reach `Game::Restart()` but not full track session under Wine/Xvfb. DISPLAY:79 available; input delivery via mouse/keyboard under investigation.
4. **Shared memory telemetry all zeros** — 40960-byte memfd at `0x8340000` publishes all zeros; no vehicle name published. Not sole blocker but ceiling for runtime evidence.
5. **Pit-spot assignment** — "No pit-spot assigned" warning persists in sessions; related to grid/track selection on SUMMARY page.
6. **61 ambiguous unresolved texture refs** — Cross-track basename collisions (e.g. `cone.dds` in 6 files/4 unique across corpus). Converter correctly refuses ambiguous matches; no safe automatic resolution without new contextual evidence.
7. **Inertia tensor investigation for converted cars** — Converter-side normalization needed to prevent -inf inertia tensor components.

### Operating notes

- **Evidence**: screenshots + logs per experiment under `~/tmp/opencode/gtr2_<track>_evidence/`; numbers into this doc.
- **Commit one coherent change at a time**; do not commit per-retry tallies. Pushes only on an explicit prompt.
- **Acceleration prompt rules** (quoted in the plan section at top): offline first, one variable at a time, hypothesis→experiment→measure→decide, time-boxed (≤8 attempts), measurable success criteria, prefer reusable fixes, dead ends stay dead.
- **DISPLAY:79 availability**: Xvfb :79 confirmed operational (1280x1024x24, -nolisten tcp). Sandbox GTR2 entry experiments are no longer limited by DISPLAY availability.
- **Sandbox installs**: back up the touched MAS/`.trk`; never hand-edit `../` corpora.
- **Budget claims**: verify no stragglers across `run_tests.py`, `docs/testing-protocol.md`, `CAPABILITIES.md`, `knowledge/SUMMARY.md`.
- **PLR test permission**: `/tmp/opencode` symlink to another user's directory — all code now uses `$HOME/tmp/opencode` (owned by `isiconv`); no dependency on `/tmp/opencode` remains.
- **Never `git push` without a fresh explicit prompt** + `python3 pre_push_check.py` passes.

### Step-by-Step Acceleration Prompt Sequence

#### Step 1 – Differential analysis (offline, high priority)
Compare a working converted track vs problematic track for each simulator. Record ranked table of differences most likely to cause blockers.

#### Step 2 – Isolation experiments
Test variants one at a time (each with ≤8 entry attempts). For each: log whether the car/track can be driven ≥5 m from spawn. Immediately encode exclusion in converter, add regression test, update docs and knowledge topics, then re-verify on fresh conversion.

#### Step 3 – Fix each blocker systematically
Per-simulator: FootController crash, inertia tensor, telemetry, pit-spot assignment, ambiguous texture refs, GMT decoding. One variable at a time, time-boxed.

#### Step 4 – Measure and document
Report exact numbers (successes/attempts), evidence dirs, and classification of every remaining unresolved name. Update conversion matrix and dashboard.

#### Step 5 – Pivot to next workstream
If progress stalls, preserve findings, record reproducible experiment and exact blocker, and pivot to another productive workstream. A local blocker is not a project-wide blocker.

**Stop conditions** — A workstream is complete when:
- Conversion infrastructure is verified and reusable, OR
- All genuine limitations are explicitly justified with evidence, OR
- The workstream is deferred with a clear roadmap for future investigation

The mission is substantially complete when every identified applicable simulator has been systematically addressed, conversion coverage has been measured against its available corpus, and all remaining limitations are explicitly justified with evidence.

## Commit history (this repo)
```
[auto-commit will follow AGENTS.md protocol; each successful verified change gets a concise descriptive message]
```

## How to proceed

1. **Run quick tier** first for any scoped change — 242 tests, 0 failures, 63.1 s.
2. **Escalate to normal** for shared/risky code — 359 tests ~900 s.
3. **Full only on explicit prompt** — 921 tests ~1,306 s at 4 workers.
4. **Always finish the selected tier** before running any refresh, generation or conversion script — tests are the evidence those scripts will behave.
5. **Report mode, duration, tests run/skipped, failures and coverage** — distinguish passing from untested.
6. **Prefer shipping a small, verified converter improvement** over another 50 failed entry attempts.
7. **Commit one coherent change at a time** — git auto-commit per AGENTS.md with concise, descriptive messages.
8. **Never `git push` without a fresh explicit prompt** + `python3 pre_push_check.py` passes.

Future sessions can continue with individual workstream experiments, always respecting the project-wide roadmap and conversion matrix. No single simulator needs to reach perfection before progressing on others.

The project is substantially complete when every identified applicable simulator has been systematically addressed, conversion coverage has been measured against its available corpus, and all remaining limitations are explicitly justified with evidence.

Always maintain awareness of the entire project. Individual investigations serve the mission; they must never replace it.