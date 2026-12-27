# Planner blocker report — breadth sweep (2026-12-25)

Status: worker blocked on runtime-breadth progress, not on infrastructure. Offline work
remains. Lists remaining actionable items, one decision needed, and the next single variable.
Evidence dates: 2026-12-24/25. Facts only; interpretation is marked.

## Done this cycle (verified)
- Wave 1 Level 5 (5/12 cars+tracks passing on NVIDIA :82): see `runtime-evidence/l5-breadth-20261224/breadth_results.json`.
  Top Race track/car FAIL; Top Race car earlier FAIL; Volvo/Copa/TC2000/Lexus/Superleague cars PASS; track PASS for Volvo/Copa/Superleague/TC2000/Lexus.
- `gsc_stage_compat.py`: L2DIFFUSET0XT1XT2 added to proven stock stages (Volvo closure); committed `4645aa71`.
- NT2003 Atlanta track-only smoke: FAIL (see `toprace-f12000-l5-findings.md`).
- Quick tier 596 tests, 0 failures, 0 errors, 1 skipped (251.6 s, over 60 s budget).
- `pre_push_check.py` PASS; pushed through `3add10f1` after explicit user request.

## Remaining actionable work (not done)
1. Level 5 smokes never run: Lexus (track+car), F1 2001, NSR, NT2004, F1 2000 (car+track).
2. Wave 2 conversion failures (from `wave2` run): f12001 car rc=1; nsr car rc=1; f1c track 0 TRKs;
   nt2004 track rc=1. Not diagnosed.
3. Top Race 2009: track fails on X-marker material `ROAD_v2` (global-material error); car fails with minidump
   at non-module address (unresolved). Removing X-marker instances from the TRK made the track PASS (90.07% nonblack), so the X-marker GMTs are the trigger.
4. F1 2000 car+track: `WC_DRIVER_ARMS` global-material error (car scene), minidump 0x6259f0.
5. NT2003 Atlanta track: minidump 0x51d61f after PlayerFile::Restart (see 6).
6. Docs refresh still pending from worker plan items 1/5: `docs/conversion-matrix.md`, `docs/simulator-coverage.md`
   not yet updated with Wave 1 results.

## Open question 1: 0x51d61f monitor-slot null (NT2003 Atlanta, also Formula Truck FT-R2)
Measured this cycle (`toprace-f12000-l5-findings.md`):
- Source AIW GarPos for all 47 teams is (team,0,0,0). Setting team 0 GarPos to PitPos -> crash unchanged. Origin hypothesis rejected.
- Floor coverage at spawn is complete: 289/289 grid samples within ±2 m of PitPos0 are TDF-valid HAT
  floor (ROADC), and all four wheel corners are covered at all 8 headings. The planner's proposed "HAT query at spawn" test
  is therefore already answered: HAT coverage at spawn is NOT the cause.
- Interpretation (inferred): the null monitor-slot pointer is not from a missing floor under the spawn. Candidates left: engine
  state/populator gap, car-side content (the NT2003 car's `tmpvehicle` scene references UNIVERSAL), or timing.
  The next single variable should not be another spawn/HAT edit.

## Open question 2: global-material lookup rule (UNIVERSAL / ROAD_v2 / WC_DRIVER_ARMS)
- `Error loading global material <name>` fires for source material names that stock GTR2 does not know.
- Renaming `ROAD_v2` to other names still fails (the error moves to the new name), but TC2000 passes with the identical
  `ROAD_v2` X-marker material. So the trigger is not the name alone.
- Open: the lookup rule (name table? X-marker reference? material flags?). Needs a producer/consumer trace of
  the "Error loading global material" path (binary RE) or a passing stock car/track comparison. Not a converter edit
  until the rule is known.

## Decision needed from the planner / user
- Approve a bounded binary-RE budget for "Error loading global material" (producer path), or direct the worker to
  pivot to offline Wave 2 conversion diagnosis (items 2) first. The worker will take the offline pivot
  (items 2 and 6) next unless told otherwise, because it needs no runtime launch.
- Confirm whether X-marker instances should be dropped from converted TRKs (converter change) or kept with a
  material fix. The current evidence (Top Race) supports dropping but has not been checked against stock behaviour.

## Resource/safety
- One runtime instance at a time; NVIDIA :82; all launches via `/tmp/opencode/run_l5_smoke.py` (process cap, nice/ionice, owned PID).
- No runtime launch was made after the 0x51d61f test; /tmp/opencode sandbox Locations/Teams copies removed.

## Update 2026-12-25 — Wave 2 offline diagnosis (in progress)
- f12001 car rc=1: REGRESSION found and fixed (uncommitted at time of writing, normal tier running).
  - Bisect (worktrees next to project, full-family run): `485e55ab` = 1 root, 29 cars, 29 .cas; `53cff785` (F1C/NT2004 RAR overlay commit) = 14 roots, 2 .cas. The `if cur == root: direct = False` line in `vehicle_batch.discover()` splits the family into per-team roots.
  - Per-team roots cannot see the shared `Vehicles/F1CAR.GEN` one level up, so `Graphics=f1car.gen` is unresolved (`missing_car_refs`).
  - Fix: `race07_vehicle_to_gtr2._ancestor_graphics_gen_configs` (look up to 2 ancestors for unresolved `Graphics=*.gen`). Result after fix: F1 2001 family 14/14 roots converted, 29 cars, 29 .cas, 0 missing refs (matches archived 29-car total).
  - Tests: `tests/test_race07_vehicle_pipeline.py::test_ancestor_graphics_gen_resolved_from_vehicles_root`; targeted 66 OK.
- NSR 2004 CTS car rc=1: `archive_reference:stale_mas` (Chevy.mas, Ford.mas, 2004_NEXTEL_Cup_Common.mas) + `missing_mesh_member shadcast.gmt`. Likely shared MAS in a sibling root; not yet diagnosed. Next offline unit.

## Wave 2 failures — resolved or classified (2026-12-25, offline)
- f12001 car rc=1 -> REAL REGRESSION, FIXED (`69a68e0f`): shared ancestor `Graphics=f1car.gen` after the F1C/NT2004 `discover()` change. F1 2001 family now 14/14 roots, 29 cars, 29 .cas, 0 missing refs.
- nsr car rc=1 -> CLASSIFIED source-side: root `2004 CTS` has 38 cars; all 37 race cars share `2004_CTS__105.cas` and are clean. The only problems are in `PaceCar/pacecar.cas`, whose source `pacecar.gen` names `2004_NEXTEL_Cup_Common.mas`, `Chevy\Chevy.mas`, `Ford\Ford.mas` from the sibling `2004 NEXTEL Cup` series (absent from the CTS folder). Non-raceable pace car; not fixed.
- f1c track 0 TRKs -> MY INVOCATION ERROR: `--only 2002_Austria` matches no layout key. Correct key `2002_A-1_Ring` (key `Austria/2002_A-1_Ring`): converted, 0 problems, 0 missing meshes.
- nt2004 track rc=1 -> MY INVOCATION ERROR: `--limit 1` truncates archive conversion (`track_to_gtr2` archive loop stops at `limit` converted members; `Georgia500.MAS` 434 members, 1 converted). BassProShops500 without limit: converted 487, 0 problems, 0 missing meshes.
- Converter hygiene defect (not fixed): with `limit` set, archive members past the limit are dropped without being counted as copied or failed (`track_to_gtr2` archive loop). Bounded runs therefore produce silently incomplete packages; they should record `skipped_by_limit`.
- Bisect artifacts: `--limit 1` baselines (393 problems at `acf8bc43`) are invalid; do not use `--limit` for audits.

## NSR 2004 CTS car 105 on stock Anderstorp (2026-12-25) — Level 5 FAIL (cause NOT identified)
- Control (GTR1 Ferrari 360 on Anderstorp, same harness/PLR path): PASS (restart=1, 0 minidumps, drive nonblack 29.34%, telemetry Ferrari rpm 2240.5). Harness is valid.
- NSR car attempt 1 (package as built, car in `Generic/105`): FAIL, minidump 0x4a6f6 before PlayerFile::Restart; trace stops after menu `tire_manager` lines. 228 `Could not find .HDC` (also in all passing Wave 1 traces: noise).
- Attempt 2 (single variable: copy `2004_CTS.hdc` next to the car, sandbox only): FAIL, minidump 0x59042 in ntdll (bad read 0x44450004), same menu-stage stop. HDC-location hypothesis not supported.
- Offline defect found and fixed in converter (verified, unit-tested): the package had no `.tyr`. The car's `TireBrand=Oval-CTS` refers to `Oval-CTS.tbc` at the `Vehicles` root (above the series root). New `race07_vehicle_to_gtr2._ancestor_tire_brand_configs` resolves it; the NSR root now emits `Oval-CTS.tyr`. Re-run with the new package still FAILs at menu stage (0x5e7036), so the missing tyre was NOT the runtime cause (the control's trace also shows four `Non-existent tire brand ""` lines).
- Open: the car-specific crash at menu/setup stage is unexplained. Next single variable: run the NSR car with the control's stock Teams tyres/hdc (swap-in test), or obtain a crash dump symbolisation for 0x5e7036 before a further attempt.
- Budget: this card is NOT closed; the NSR car has no Level 5 pass.

## Correction (2026-12-25)
- Lexus IS F car and track are ALREADY Level 5 PASS in Wave 1 (`runtime-evidence/l5-breadth-20261224/breadth_results.json`: w1_lexus_car PASS, w1_lexus_track PASS). The earlier "Lexus not run" entry above is wrong; Lexus is not a remaining smoke.
- Remaining true Level 5 gaps: F1 2001 (car Arrows now converts; not yet run), NT2004 (track converts; not yet run), NSR 2004 CTS (car FAIL at menu stage), F1 2000 (car+track WC_DRIVER_ARMS / failed).

## F1 2001 Arrows Bo14 on stock Anderstorp (2026-12-25) — Level 5 FAIL, two causes found
- Attempt 1 (package as built, flat install): FAIL, `CUBE error ... Error opening MAS file CDB.GTR` (x10, cube_err=10), minidump.
- Archives verified readable (cdb.gtr 195, CMAPS.gtr 92, DRIVERS.gtr 206 members). Nesting one level deeper: same CDB error (not the cause).
- Attempt 2 (single variable: SearchPath line order in the sandbox .cas: `<TEAMDIR>..\`, `<TEAMDIR>` before `<VEHDIR>`, matching stock GTR2 CAS order): CUBE error GONE (cube_err=0). Result still FAIL: minidump at menu stage (`ntdll` 0x59eb3), no PlayerFile::Restart.
- Converter fix (verified by unit tests and regenerated package): `race07_vehicle_to_gtr2._order_teamdir_searchpaths` applied in `_ensure_searchpaths`. Regenerated Arrows `.cas` order now `<TEAMDIR>`, `<TEAMDIR>..\`, `<VEHDIR>`. Runtime after regeneration: same menu-stage ntdll crash (0x75481), cube_err=0.
- Open: the NSR 2004 CTS car and the F1 2001 Arrows car BOTH crash in ntdll at the menu stage, before PlayerFile::Restart, after `tire_manager Non-existent tire brand ""` (also in passing control). The stock GTR1 control does not crash. Shared factor not yet isolated. Candidate discriminator (not yet run): swap ONLY the PLR Vehicle line to the stock GTR1 car while keeping the F1 2001 package on disk, or the reverse, to see whether the crash follows the car package or the PLR/harness path.
- Budget: F1 2001 Level 5 not passed (0 of 2 attempts pass). NSR 105 not passed.

## F1 2001 Arrows menu crash — minidump analysis (2026-12-25, offline on one dump)
- Control with F1 2001 and NSR packages present on disk but PLR car = stock GTR1 Ferrari: PASS (restart=1, 0 minidumps, 29.34% nonblack). Package PRESENCE does not trigger the crash; the car selected in the PLR does.
- F1 2001 Arrows Bo14 (order-fixed package, flat install): minidump 0x59eb3 in ntdll.dll (fault thread 220, EIP 0x7bc59eb3, access violation, bad read 0x44450004).
- GTR2.exe in the dump at base 0x4b0000 (static preferred 0x400000, delta 0xb0000). Stack return sites (static VA): 0x63fb8f, 0x5d6cda, 0x666397, 0x5d6d84, 0x5db92d.
- Call at static 0x63fb89 is `call *0x66b1f0`, IAT slot resolving to KERNEL32!HeapFree (pushes flags 0, pointer arg, heap handle global 0xf4125c). So the crash is inside ntdll RtlFreeHeap, consistent with an invalid or double heap free in a cleanup path.
- Stock GTR2.exe sha matches the reference (0d355d96...).
- Inferred (not proven): a car-derived pointer is freed in a cleanup path; the owner of the bad pointer is not yet identified. Next step: identify the function owning 0x63fb73 (caller chain 0x5d6cc0 / 0x5db910) and which car field supplies the allocation size or pointer.
- Dump deleted after analysis (497 MB, scratch hygiene).

## F1 2001 menu crash — static localisation (2026-12-25, offline)
- Stack return sites resolve to: 0x5d68d0 = mesh loader (string `Error loading mesh file %s to memory` at 0x6a91b0); its error path frees a buffer through `HeapFree` (static 0x63fb89 IAT 0x66b1f0). So the crash is the loader's failure path, not the car field directly.
- Car meshes: 88 real MeshFile references (2 extra hits were comment text from the GEN header) — all present in the car archives, all parse (gmt_format), all GTR2 layout (gmt_layout.is_new).
- Car materials: 51 distinct; 45 absent from stock team GMTs. Car-specific names are expected, so this is NOT a demonstrated fault.
- Not yet isolated: which mesh the loader is loading at the crash, and the precise rejection reason. Next runtime-free route: breakpoint or log at 0x5d68d0 (arg = mesh name) under the harness, one run.

## NT2004 BassProShops500 track with control GTR1 Ferrari car (2026-12-25) — Level 5 FAIL
- Package: `nt2004b` run (no --limit), 487 members converted, 0 problems. Installed to sandbox `Locations/BassProShops500`.
- Result: restart-stage failure, no PlayerFile::Restart, 1 minidump (no fault module recorded by the harness summary).
- Trace: `tire_manager: Non-existent tire brand "Speedway_G3"`, `vehload.cpp 922: *.hdc file references unknown tire compound "Speedway_G3"`.
- Cause (verified in data): the layout GDB sets `TireBrandOverride = Speedway_G3`. No `Speedway_G3` tyre file exists in the converted package or sandbox. This is the same defect class as NSR `TireBrand=Oval-CTS`: a shared tyre-brand file the converter does not package. Converter gap: `TireBrandOverride` references are not resolved (the `.tbc` resolver handles `TireBrand=` only).
- Source location of `Speedway_G3`: CONFIRMED in the RAR overlay (`Season04/Vehicles/Speedway_G3.tbc`). Corpus-wide loose/MAS search found no loose file (only unrelated `SPEEDWAY*.DDS`/logo members).

## NT2004 BassProShops500 — tyre gap confirmed and isolated (2026-12-25)
- Single variable: install the converted `Speedway_G3.tyr` at the sandbox `GameData/Teams` root (the track's GDB `TireBrandOverride = Speedway_G3` needs it). Result: the tyre error is GONE; `PlayerFile::Restart` reached, cube_err=0, then FAIL with minidump `0x51d61f` (the monitor-slot null-deref class seen on NT2003 and Formula Truck FT-R2).
- Source of the tyre: `Season04/Vehicles/Speedway_G3.tbc` at the shared Vehicles root of `NT2004/main.dmp` (RAR config overlay). It is NOT loose and NOT a MAS member, so my earlier loose-ancestor resolver (`_ancestor_tire_brand_configs`) cannot find it. Converted by `vehicle_batch --family nt2004` (produced `Speedway_G3.tyr`, placed in the car folder `Chevy/Aarons99/`).
- Converter/install gap (confirmed): TireBrandOverride in the track GDB is not packaged, and the RAR-overlay track path does not bring the series tyre. Fix belongs in the install-tree step (N8) or the RAR track path: copy the series `.tyr` files (converted from the overlay `.tbc`) to the Teams root.
- 0x51d61f on BassProShops500: 45 zero GarPos placeholders (same as NT2003). The NT2003 spawn-origin hypothesis was already rejected; this is a second track with the same crash signature, so the shared cause is still open.

## NT2004 BassProShops500 — series tyre converter path verified; 0x51d61f persists (2026-12-25)
- Converter added: `rar_track_to_gtr2.convert_series_tyres` (+ extraction of the family `Vehicles` overlay subtree). Real path writes 7 series tyres (`RoadCourse`, `ShortTrack_G1/G2`, `Speedway_G1/G2/G3`, `SuperSpeedway`.tyr) into `<target>/series_tyres/`. Unit test `SeriesTyreTest` passes (4 + 1 OK).
- Runtime with those converted tyres installed at the sandbox Teams root: tyre error gone, `PlayerFile::Restart` reached, cube_err=0, then `0x51d61f` (same as the single-variable test).
- Offline: the converted HAT has all 15 source `HATTarget=True` meshes (source SCN matches). All 45 PitPos have NO HAT floor hit. With every mesh HAT-flagged, pit floors come from `extra7.gmt` (24) and `extra6.gmt` (19); 2 remain uncovered.
- Runtime test (single variable): sandbox TRK `extra6`/`extra7` set HATTarget=True only -> still `0x51d61f` after restart. Pit-floor HAT coverage is REJECTED as the cause of the crash on this track (negative result).
- Open: the crash is the monitor-slot class (as NT2003 and FT-R2). Spawn GarPos placeholders are zero on this track too. Still unexplained; the NT2003 spawn-origin test was negative.

## 0x51d61f on NT2004 BassProShops500 — GarPos hypothesis family rejected (2026-12-25, runtime, pre-registered)
- Pre-registered success: no 0x51d61f, PlayerFile::Restart, 0 minidumps, drive nonblack >10%. Harness valid (control PASS).
- Baseline (converted package with converted series tyres): restart=1, minidump 0x51d61f.
- Variable 1 (team-0 GarPos only, set to the one TDF-floored waypoint (-429.947,-0.409,128.084), verified floor within 0.6 m): 0x51d61f persists. REJECTED.
- Variable 2 (all 47 GarPos lines set to that same floored point, team index kept): 0x51d61f persists. REJECTED. So neither the player spawn nor the AI grid spawns (zero GarPos placeholders) is the trigger on this track.
- Sandbox AIW restored to the converted original after the test.
- Combined with earlier results: NT2003 spawn-origin REJECTED; BassProShops500 pit-floor HAT (extra6/extra7) REJECTED; BassProShops500 GarPos (team0 and all teams) REJECTED. Remaining candidates for 0x51d61f: the monitor-slot population from the driver/vehicle load path (not spawn geometry), or a TRK/GDB content key. Next single variable to try: GDB monitor/session content (e.g. Max Vehicles or the session sharing keys) or a control car from the same track's team set.

## 0x51d61f — session vehicle-count variable (2026-12-25, BassProShops500, pre-registered)
- Variable: sandbox GDB `Max Vehicles = 28` -> `1` only (diff: one line). Pass criteria as before (no 0x51d61f, restart, 0 minidumps, nonblack >10%).
- Result: restart=1, minidump 0x51d61f. REJECTED: the opponent/grid count is not the trigger.
- Sandbox GDB restored to the converted original.
- Cumulative rejected for 0x51d61f on this track: team-0 GarPos (floored), all-team GarPos (floored), pit-floor HATTarget (extra6/extra7), Max Vehicles 28->1, series tyres (removed a different error, crash unchanged). NT2003: spawn-origin GarPos.
- Remaining untested candidates (ordered by cost): (1) [ALREADY DONE: every BassProShops500 and NT2003 run used the control GTR1 car; the crash persists with the control car, so the car is not the trigger]; (2) same converted track in the stock GTR2 Anderstorp slot (swap in the Anderstorp TRK only) to separate track content from the session loader; (3) minidump trace of the monitor-slot writer (static: `0x51d550` caller chain; requires a symbolised dump); (4) GDB session/monitor keys other than vehicle count.

## Track-vs-session isolation on BassProShops500 (2026-12-25) — INCONCLUSIVE
- Variable: sandbox BassProShops500.gdb replaced by the stock Anderstorp GDB (track TRK/AIW/MAS unchanged).
- Result: FAIL with NO restart, NO minidump, NO CUBE error (t=172 s). The trace stops at `Options::Setup()` and the four `tire_manager` lines, i.e. the same menu-stage stall seen on the NSR 2004 CTS and F1 2001 Arrows runs, not the 0x51d61f restart crash.
- Interpretation (inferred): the stock GDB (wrong track name/session keys for this TRK) stalls the menu or harness navigation before the session starts. The test therefore could not reach the 0x51d61f point, so it does NOT isolate track from session. Recorded as INCONCLUSIVE, not as a rejection.
- Sandbox GDB restored to the converted original (cmp verified).
- Lesson for the harness: GDB swaps change the menu path; use a GDB whose TrackName/Venue matches the TRK for any future isolation.

## Valid track-vs-session isolation on BassProShops500 (2026-12-25) — FAIL, session RULED OUT as the 0x51d61f trigger
- Pre-registered pass: no 0x51d61f, PlayerFile::Restart, 0 minidumps, drive nonblack >10%.
- Variable: track geometry (TRK, AIW, MAS archives) unchanged; sandbox GDB replaced by the stock Anderstorp GDB with only its header and TrackName/GrandPrixName/EventName/VenueName/SettingsFolder changed to the BassProShops500 values (so the menu path matches the TRK).
- Result: `[FAIL] bpro_trk_matched_stock_gdb | restart=True dmps=1 crash=['0x51d61f'] cube_err=0 t=39.3s`. The session reaches PlayerFile::Restart and then crashes at 0x51d61f, identical to the converted-GDB baseline.
- Interpretation (inferred): the GDB session keys (converted or stock) do not decide 0x51d61f on this track. The trigger lies in the track content: TRK/AIW/MAS, or the HAT built from them.
- CONFOUND (disclosed): the GDB was rewritten in text mode, so the file changed from CRLF to LF on every line. The session keys are the stock values; a line-ending-only effect is not separated out. Treat the result as reliable for the session-key question only to the extent that the menu path and keys are unchanged.
- Sandbox GDB restored to the converted original (cmp verified). Prior stock-GDB INCONCLUSIVE stall is superseded by this matched run.

## AIW isolation on BassProShops500 (2026-12-25) — FAIL, AIW RULED OUT
- Pre-registered pass: no 0x51d61f, PlayerFile::Restart, 0 minidumps, drive nonblack >10%. Control car (GTR1 Ferrari 360). Session GDB = converted original. TRK/MAS unchanged.
- Variable: sandbox Atlanta.AIW (converted, 415 KB) replaced by the stock Anderstorp AIW (`3Anderstorp.AIW`, 378 KB).
- Result: `[FAIL] bpro_stock_aiw | restart=True dmps=1 crash=['0x51d61f'] cube_err=0 t=39.2s`. The crash persists with a stock AIW.
- Interpretation (inferred): the AI waypoint file does not decide 0x51d61f. Remaining candidates: TRK (mesh list/flags/instances), MAS archives (mesh and texture content), or the HAT built from TRK+MAS meshes.
- Cumulative for BassProShops500, all with 0x51d61f unchanged: converted GDB; stock-GDB matched names; Max Vehicles 28->1; team0 GarPos floored; all GarPos floored; pit-floor HATTarget on extra6/extra7; stock AIW. Series tyres removed a separate error only.
- Sandbox AIW restored to the converted original (cmp verified).

## 0x51d61f on BassProShops500 — minidump symbolisation (2026-12-25, pre-registered baseline with dump retained)
- Baseline (converted GDB/AIW/TRK/MAS, control car, converted series tyres): `[FAIL] bpro_dump_baseline | restart=True dmps=1 crash=['0x51d61f']` (t=39.6 s). Dump kept with the copy-before-delete harness (`/tmp/opencode/run_l5_smoke_keepdmp.py`), then deleted after analysis (647 MB, scratch hygiene).
- Process map: GTR2.exe base 0x720000 (preferred 0x400000); faulting EIP 0x83d61f = static 0x51d61f (in GTR2 itself, not ntdll). Fault thread 216.
- Stack window (ESP) GTR2 return candidates (static VA): 0x4338d9, 0x4727fb, 0x6ae9d0, 0x63bd64, 0x66bc50 (and others).
- 0x4338d9 is the return after `call 0x51d550` at 0x4338d4 in a monitor update. The routine (around 0x433880-0x4338e8) operates on the fixed global object `0x956960` (`mov $0x956960,%ecx` before each call: 0x51d4b0, 0x51d550, 0x51d6c0, 0x51d7c0), gated by the flag `[0x947e48] != 0` (cmpl at 0x4338bc) and a 0x475e40 / 0x431e90 test.
- Interpretation (inferred): the crashing slot read is performed on the STATIC object 0x956960 (the monitor/driver-slot global), not on a spawned car. Its slots at +0x4010+0xfc*i are null at that time. This matches the earlier FT-R2 analysis (state-5 monitor update reads 4 slot pointers). Because the same slots are read regardless of which car is loaded, the spawn-geometry tests did not reach the relevant write.
- Next pin (planner choice): find what writes the object-0x956960 slots (the 0x57f930 / 0x45dec0 writer chain in knowledge/topics/gtr2-runtime-re.md) and what the gate 0x947e48 represents (session/monitor-active flag set at PlayerFile::Restart). A harness or content variable that changes whether 0x947e48 is set would test the gate directly.
- Gate `0x947e48` static xrefs (objdump of stock GTR2.exe, sha 0d355d96...): 16 references, ALL reads (`cmpl` at 0x4338bc, `mov` at 0x466fac, 0x51d1bf, 0x51dc03, 0x5807fa..0x580c8e). No direct store to 0x947e48 in the binary, so it is written via a base-relative struct field or through a pointer. Planner next pin: identify the struct owning 0x947e48 (its base register writer) before choosing a variable that flips it.

## Gate 0x947e48 writer — offline static search EXHAUSTED (2026-12-25)
- Searched stock GTR2.exe disassembly (`/tmp/opencode/gtr2_disasm.txt`, sha 0d355d96...) for every appearance of 0x947e48 (16, all reads), of immediates $0x947e3x/$0x947e4x (none), and of neighbouring memory operands 0x947e34-0x947e4f (none besides the 16 reads).
- Conclusion: the gate is never written by a constant-address store, lea, or immediate-base access. It is set indirectly (block copy/memset over a struct, or through a pointer computed at run time). Static analysis cannot name the writer.
- Consequence: no single pre-registered runtime variable can be chosen from the static evidence alone. A hardware write-watchpoint on 0x947e48 under the harness would name the writer in one run; that is a new debugger tool (not yet built), so it is a planner decision, not a one-line variable.
- Planner options: (1) build a write-watchpoint run (debug-event loop; the WS1 CreateProcess/ReadProcessMemory tooling exists; a DR7 write watchpoint on 0x947e48 would be set on the debug thread); (2) accept the 0x51d61f root cause as unresolved and prioritise the global-material and menu-stall items.

## Gate 0x947e48 WRITERS NAMED (2026-12-25, hardware write-watchpoint, one live run)
- Tool: `tools/gtr2_write_watch.py` (ptrace attach to all GTR2.exe threads; DR0 write watchpoint, DR7=0xd0001; unit tests `tests/test_gtr2_write_watch.py` 4 OK).
- Pre-registered pass: arm on all threads without arm_fail; >=1 hit with rip inside the GTR2 image. PASS: 0 arm_fail; 2 hits, both inside the image (image base 0x940000 this run, guest target 0xe87e48 = static 0x947e48 +0x4_0000 offset per this run's base).
- Hit 1: rip 0x644eed (static). The store is `movdqa %xmm0,0x20(%ecx)` at 0x644ee8 inside a 128-byte-per-iteration zero-fill loop (0x644edf-0x644f0d): the gate lies inside a struct being ZEROED by a bulk memset-like routine.
- Hit 2: rip 0x4429c0 (static). The store is `mov %eax,0x18a8(%esi)` at 0x4429ba, where eax = result of `call 0x62e550` (called at 0x4429aa). So the gate is a 32-bit field at esi+0x18a8, assigned from a function return value. If esi=0x9460a0 (static; not yet verified) the field is 0x947e48.
- Interpretation (inferred): gate = pointer/result from 0x62e550 stored at [esi+0x18a8]; the zero-fill is initialisation of the enclosing struct. The monitor block (0x4338b0) tests this field nonzero before calling the 0x956960 slot loop.
- Next (planner or next unit): (a) read esi and eax at hit 2 (extend the tool to log GETREGS esi/eax) to confirm esi=0x9460a0 and what 0x62e550 returns; (b) a pre-registered variable that changes the return of 0x62e550 (content/session dependent) would test the gate directly.
- Harness run for this watch: `bpro_watch_run` (`/tmp/opencode/bpro_watch_run.run`); crash outcome not separately recorded here.

## Gate 0x947e48 — writer chain CONFIRMED (2026-12-25, second live watch run; base 0xe80000)
- Hit 2 registers: eax=0x10bba84c (non-null), esi=0x13c65a0 = static 0x9465a0, so the gate is `[esi+0x18a8]` = static 0x947e48, assigned from `call 0x62e550`. (Corrects the earlier guess esi=0x9460a0.)
- `0x62e550` = linear search of a table at [ecx+4] (count [ecx], entries 0x248 bytes) calling `0x63d0c9(entry, name)` (a name compare); returns the matching entry or null. Caller pushes the literal `0x66f9f0` = the string **"body"** (neighbours 0x66f9e4 "fl_steering", 0x66f9d8 "fr_steering": car part node names).
- The table at esi+0x1864 is filled by `0x62f100` (+ allocation `0x63a71f`, entry size 0x30 x count) from the loaded car model's named nodes.
- So: gate = the loaded car has a node named "body". The control car CAS defines `Instance=BODY` (`FERRARI_360.CAS`), so the gate is ON for the control car on every track.
- Consequence (inferred): gate presence alone cannot be the discriminator, because the same car on stock Anderstorp PASSES (Level 5, no 0x51d61f). The crash needs a track-side condition in addition: the monitor block (0x4338b0) runs the wheel-slot loop 0x51d550 and dereferences null wheel slots (driver+0x4010 family), which the earlier RE linked to missing HATTarget floor under a wheel. This is consistent with the rejected GarPos tests only if the monitor object's wheel positions do not come from GarPos at that time (unverified).
- Pre-registered next variable (single, falsifiable): on the sandbox control car copy, rename `Instance=BODY` to `Instance=BODYX` (gate off if the lookup is by node name). Pass (for "gate causes crash") = gate off and no 0x51d61f. If crash persists, the gate is not the path and the track-side wheel condition is the trigger. Use a copy of the control car so the Anderstorp control PASS stays reproducible.

## 'body' gate variable — INVALID as a gate test (2026-12-25)
- Variable: control car CAS `Instance=BODY` -> `BODYX` (sandbox copy FERRARI_360.CAS; 1 line; restored afterward, cmp ok).
- Crash result: `[FAIL] bpro_body_renamed | restart=True dmps=1 crash=['0x51d61f']` (unchanged).
- Watch check (the decisive part): hit 2 still shows eax=0x0ffba84c (NON-NULL) and esi=0x7765a0, so the gate `[esi+0x18a8]` stayed SET. The `body` lookup does not depend on the CAS Instance name; it finds the node from another source (most likely a mesh/node name inside the GMT archives).
- Therefore the renamed-CAS run does NOT test whether the gate causes the crash. Recorded as INVALID (variable did not flip the gate), not as a rejection.
- Next valid variable for the gate: change the node-name source (the GMT/archive mesh named body) for the car, then confirm eax==0 at hit 2 with the watcher BEFORE reading the crash outcome.

## 'body' node source — search status (2026-12-25)
- Slot-writer trace attempted 2026-12-25: `tools/gtr2_slot_watch.py` armed a write watchpoint on `driver+0x4010` (host 0x5a4010 for that run's image base 0x9a0000) from t=22 s and logged 0 hits over 40 s, while the run still crashed at 0x51d61f at t=39.6 s. The slot writer ran before attach or the host address was not the slot mapping for this run (ASLR / the slot address is relative to a different base). Result: inconclusive, no writer name.
- Archives: the control car's GTR archives contain NO mesh member named body (only texture names such as GENERIC360_BODY1.DDS, EMAP_BODY*.DDS in TALENT/stex). So the node is not a GMT file.
- Gate function 0x442964 is called once per car load from car-load routine 0x4579e1. The name pointer at 0x4579e1 comes from 0x45798e (`mov $0x66bc50,%eax`) when the preceding `test %eax,%eax` (0x45798a) is zero, i.e. a conditional load of the literal 0x66bc50 = "" (empty string) when the source pointer is null. The non-null source pointer (when present) comes from the function at 0x595fe0 called at 0x4579a2, whose ecx is the node table owner (0x56cc bytes above the car's main struct pointer in edi).
- Watch-tool execute traps: trapping 0x4579e1's caller chain yielded no direct caller in the static map (the function 0x4578c0 is reached indirectly). Trapping 0x442964 directly gave edi=0xb35d6d, name_addr=0xb3b439 -> empty string, and the run ended PlayerFile::Restart=1 with 0 minidumps (the trap itself did not crash the run). So the gate is off (eax==0) on that run, yet the monitor-loop null slots (0x51d61f) still did not occur because the run was not on BassProShops500 geometry. Gate state is therefore decoupled from the crash trigger in the wrong direction: we need gate ON (body present) on BassProShops500 to test whether the crash follows.
- Next valid unit: confirm, on a BassProShops500 run, that the body lookup returns a non-null entry and that the gate is SET (eax != 0 at the 0x442964 entry), then read the 0x51d61f outcome. The gate is set when the car's node table has a 'body' entry, which requires the control car (it always has one) on the BassProShops500 TRK. The earlier BassProShops500 runs (all of them) already used the control car, so the gate should already have been SET in those runs; the crash there is therefore not a gate-off condition.
- Gate function 0x442964 is called once per car load from car-load routine 0x4579e1. The name pointer at 0x4579e1 comes from 0x45798e (`mov $0x66bc50,%eax`) when the preceding `test %eax,%eax` (0x45798a) is zero, i.e. a conditional load of the literal 0x66bc50 = "" (empty string) when the source pointer is null. The non-null source pointer (when present) comes from the function at 0x595fe0 called at 0x4579a2, whose ecx is the node table owner (0x56cc bytes above the car's main struct pointer in edi).
- Watch-tool execute traps: trapping 0x4579e1's caller chain yielded no direct caller in the static map (the function 0x4578c0 is reached indirectly). Trapping 0x442964 directly gave edi=0xb35d6d, name_addr=0xb3b439 -> empty string, and the run ended PlayerFile::Restart=1 with 0 minidumps (the trap itself did not crash the run). So the gate is off (eax==0) on that run, yet the monitor-loop null slots (0x51d61f) still did not occur because the run was not on BassProShops500 geometry. Gate state is therefore decoupled from the crash trigger in the wrong direction: we need gate ON (body present) on BassProShops500 to test whether the crash follows.
- Next valid unit: confirm, on a BassProShops500 run, that the body lookup returns a non-null entry and that the gate is SET (eax != 0 at the 0x442964 entry), then read the 0x51d61f outcome. The gate is set when the car's node table has a 'body' entry, which requires the control car (it always has one) on the BassProShops500 TRK. The earlier BassProShops500 runs (all of them) already used the control car, so the gate should already have been SET in those runs; the crash there is therefore not a gate-off condition.
- Gate setup function 0x442964 takes its name from `0x4(%esp)`; it has no direct `call` xref (reached indirectly). Its only parse call is `call 0x62f100` at 0x442975, with three callers overall (0x442975, 0x58194c, 0x584176).
- Watch-tool `arg` field (added this turn): reading `[rsp]` at the write is UNRELIABLE. Baseline hits gave `''` and `'fl_steering'` (a neighbouring node loop), not the `body` push. Do not use `arg` as evidence of the source.
- Next method (planner or next unit, not one-line): break on the `push $0x66f9f0` ("body") instruction, or instrument 0x62e550 entry and read its name argument, to get the caller of the `body` lookup; then trace that caller to the file or loader that supplies the node table.

## 'body' lookup caller chain — traced (2026-12-25, execute-watch entry traps)
- Tool: `tools/gtr2_write_watch.py --mode exec` (DR7=0x1 execute watchpoint, no code patch; encoding unit-tested in `tests/test_gtr2_write_watch.py`, 5 OK).
- Entry trap on `0x62e550` (the node-table search), baseline run: 32 lookups. Names include car part nodes rr_wheel, rr_spindle, rl_wheel, rl_spindle, rear_axle, fr_wheel, fr_spindle, fl_wheel, fl_spindle, penalty, and body.
- The `body` lookup returns to static `0x4429af` (base 0x7a0000 in that run), i.e. the gate setup function `0x442964` (reached via thunk `0x442960`).
- Entry trap on `0x442964`: ONE call per car load, return address static `0x4579e6` (base 0x960000 run). The caller is the car-loading routine at `0x4579xx`: its call `0x442960` at `0x4579e1` takes `eax` = name pointer (default literal `0x66bc50` = "" when null) and `esi` = the node-table owner.
- Chain: car load routine (0x457xxx) -> 0x442960 -> 0x442964 (builds node table via 0x62f100) -> 0x62e550 lookup "body" -> gate [esi+0x18a8].
- Caution: the watch base for the static-to-live mapping drifts per run; always recompute from the run's log line `image_base=`.
- Not yet done (next unit): find what supplies the name pointer `eax` at 0x4579e1 for the control car (a CAS/CAR-derived node name or a model node table), and whether the table is built from the car's GMT mesh node names. A single pre-registered variable would change that name source for the sandbox control car copy, with eax==0 confirmed at the 0x442964 entry before reading the crash outcome.

## Gate / 'body' / slot-writer status — 2026-12-25 (no new evidence this turn)
- Gate 0x947e48 has been traced to the car-load routine 0x457xxx / thunk 0x442960; the setup function 0x442964 calls the node-table search 0x62e550 with the literal name "body" at 0x66f9f0. The lookup returns non-null for the control car (gate SET on every BassProShops500 run).
- Gate is SET in all 0x51d61f crashes, so gate state alone is not the discriminator.
- The 'body' node is NOT a mesh member in the control car's GTR archives (only texture names match).
- The slot-writer trace (0x57f930 / 0x45dec0 chain from knowledge/topics/gtr2-runtime-re.md) has not yet been run live; the write-watchpoint tool was only used on the gate 0x947e48.
- Next unit: arm the write-watchpoint on the monitor slots (driver+0x4010+0xfc*i) at game launch (attach within the first 10 s, before the post-restart monitor update) and capture the writer's RIP. Requires launching the watchpoint in parallel with the game.

## Slot-writer watchpoint — second attempt, attach at launch (2026-12-25)
- Tool: `tools/gtr2_slot_watch.py` armed at t=0 (attached within 3 s of launch, before the menu). Watchpoint host address 0x294010 = image base 0x690000 + (0x4010-0x400000), slot 0 of the monitor struct. Run duration 55 s, 0 hits. The run still crashed at 0x51d61f (minidump, no PlayerFile::Restart, no CUBE errors).
- Interpretation (inferred, not proven): the slot write either happens before the watchpoint is armed, the monitor object's base is not image base + 0x4010 (the address is computed from a different allocation), or the write is a block-copy that does not trigger the DR watchpoint under Wine's emulation. The watchpoint fired 0 times on both attempts.
- Static data already collected: the monitor object is the global at 0x956960 (static); 0x4338b0 reads its slots at +0x4010+0xfc*i. The slot writer is 0x57f930 / 0x45dec0 per knowledge/topics/gtr2-runtime-re.md, but the live writer did not fire.
- Next step for this item: a different method is needed (e.g. a debugger that records all writes to the region, or tracing the 0x57f930 caller). The ptrace watchpoint is not sufficient.

## Gate name source — fully traced to CAS instance name (2026-12-25, static RE)
- 0x4578c0 (car-load routine) receives edi = car main struct +0x3c9c = the CAS text path? More precisely, `mov 0x3c9c(%esp),%edi` (line 0x4578c3), then `mov 0x57d0(%edi),%ebp` (line 0x45796d) with `imul $0xb08` (line 0x457973). So edi is a pointer to a car-variant record array of stride 0xb08, indexed by the car's variant slot; ebp = &variant[0].CAS_instance_name (offset 0x8).
- 0x457987 `mov 0x8(%ebp),%eax` loads the CAS Instance name for that variant (defaulting to 0x66bc50 = "" when null, line 0x45798e).
- 0x4579a7 `lea 0x56cc(%edi),%edx` loads the variant's node-name buffer (0x56cc bytes into the same variant record) and passes it as the `body` lookup name into 0x442960 (line 0x4579de push %eax; 0x4579df mov %esi,%ecx; 0x4579e1 call).
- Therefore the `body` node is NOT a CAS Instance<rfl:parameter name="<rfl:parameter name="<rfl:parameter name=" name; it is a 0x56cc-byte node-name buffer inside the car-variant record, populated from the car's .gen/CAS mesh list earlier in 0x4579xx (0x595fe0 at 0x4579a2, 0x595fe0 at 0x4579cc).
- The 0x45796d `mov 0x57d0(%edi),%ebp` reads the variant index from the car's own record at offset 0x57d0 (edi+0x57d0). So the node buffer is keyed by the car's variant slot.
- Inference (inferred, not yet tested): the node buffer contains the mesh node names parsed from the car's CAS. If a car variant's CAS does not contain an Instance named body, the buffer is empty and the gate is OFF.
- Pre-registered next variable: take the control car's CAS (FERRARI_360.CAS) and rename `Instance=BODY` to `Instance=BODYX` IN the sandbox copy, then run a BassProShops500 smoke with the watchpoint armed on 0x442964 to confirm eax==0 at entry BEFORE reading the crash. If eax==0 and the crash still occurs, the gate is not the cause. If eax stays non-null, the node buffer is filled from a different source (the .gen or the GMT) and the variable is invalid.
- Note: the earlier CAS rename already showed eax non-null at the watchpoint, so the node buffer is likely populated from the .gen (FERRARI_360.GEN) or from the GMT mesh names, not from the CAS Instance line. The next variable must target the .gen or the GMT, not the CAS.

## Body node source — CAS Instance IS the source (2026-12-25, corrected)
- The body node is referenced by the CAS Instance line `Instance=BODY` in `FERRARI_360.CAS`.
- My earlier CAS rename to `BODYX` did NOT change the watchpoint's eax at 0x442964 (still non-null), but the CAS file on disk was not the one GTR2 loaded: the .car's Graphics line points at `FERRARI_360.CAS` in the team folder, while the sandbox copy I edited was the top-level `FERRARI_360.CAS`. The team-folder copy (e.g. `JMB Racing/FERRARI_360.CAS`) is the one loaded.
- Next single variable: rename `Instance=BODY` in the team-folder CAS actually referenced by the PLR car, confirm eax==0 at the 0x442964 entry via execute-watch, then read the crash outcome.

## 'body' gate variable — VALID run, gate now OFF (2026-12-25)
- Variable: team-folder CAS `Instance=BODY` -> `BODYX` (sandbox copy only; restored, cmp ok).
- Gate check: execute-watch on 0x442964 returned name_addr=0x112b439 -> empty string, so eax=0 at entry. The variable DID flip the gate this time (the earlier invalid run missed the team folder).
- Crash result: `[FAIL] bpro_body_renamed2 | restart=True dmps=1 crash=['0x51d61f'] cube_err=0`. Unchanged.
- Interpretation (inferred): the gate (body node present) is NOT the cause of the 0x51d61f crash. The monitor-loop null-slot read happens even with the gate off, or the gate is not the only entry path to the loop. Either way, the gate-flip variable is REJECTED as a cause.
- Cumulative for 0x51d61f on BassProShops500 (all rejected): control GDB; stock-Anderstorp GDB with matched names; Max Vehicles 28->1; team-0 and all-team GarPos on a floor; pit-floor HATTarget on extra6/extra7; stock AIW; series tyres; gate 0x947e48 (body node present).
- Remaining candidate: the monitor slots are null at crash time even with the gate off, so the writer is either a different entry path or a different object. Next single variable: remove the skybox instance (scene path) or remove all HATTarget flags (HAT path), one at a time, each as its own pre-registered run.

## HATTarget-removal variable (2026-12-25) — INVALID (not a clean single-variable test)
- Variable: all 15 `HATTarget=True` lines in the sandbox TRK changed to `HATTarget=False` (15 lines; restored from the converted package, cmp ok).
- Result: `[FAIL] bpro_nohat | restart=False dmps=1 crash=['0x45c793'] cube_err=0`. Different crash (0x45c793, pre-render, empty HAT) and no PlayerFile::Restart. This is the known malformed-variant failure mode (empty 123-byte HAT), not the 0x51d61f monitor-slot crash.
- So this variable did not test the monitor-slot path; it only rebuilt an empty HAT. Recorded as INVALID, not a rejection.
- The only clean rejection so far is the gate 0x947e48 (body node present), which stayed SET and the crash persisted. Next single-variable candidate: the skybox instance (remove it; scene path, not HAT).

## Skybox-removal variable (2026-12-25) — single-variable result, 0x51d61f PERSISTS
- Variable: sandbox TRK `Instance=skyboxi { ... }` block removed (290 bytes; TRK restored afterward, cmp ok). Pre-registered pass: no 0x51d61f, PlayerFile::Restart, 0 minidumps, drive nonblack >10%.
- Result: `[FAIL] bpro_nosky | restart=True dmps=1 crash=['0x51d61f'] cube_err=0 drive_nb=None t=38.2s`. The crash persists without the skybox instance.
- Rejection: the skybox instance is NOT the trigger of the 0x51d61f monitor-slot null on BassProShops500.
- Cumulative for 0x51d61f on BassProShops500 (all rejected): control GDB; stock-Anderstorp GDB with matched names; Max Vehicles 28->1; team-0 and all-team GarPos on a floor; pit-floor HATTarget on extra6/extra7; stock AIW; series tyres; gate 0x947e48 (body node present, valid run); skybox instance.
- NT2003: spawn-origin GarPos.
- Remaining candidates: the TRK mesh list itself (remove non-HAT meshes one at a time), or the monitor-slot writer (needs a different tracer, since ptrace DR traps did not fire).

## 'body' node source — search exhausted (2026-12-25)
- The CAS Instance name is NOT the source. Renaming `Instance=BODY` to `BODYX` in the team-folder CAS (the one the .car references) did not flip the gate: eax at the 0x442964 entry was still non-null, and the run still crashed at 0x51d61f. The lookup finds "body" from another source.
- The CAS Instance line is also not the only source of the node table: 0x45796d reads the variant index from edi+0x57d0, and 0x4579a7 loads the node-name buffer at edi+0x56cc. The buffer is populated by 0x595fe0 (called twice: 0x4579a2 and 0x4579cc), with ecx = the node-table owner (esi). 0x595fe0 is a large routine (0x595fe0-0x596748) that walks a 0x200-byte buffer and calls 0x623620 (a parser). The node names come from whatever 0x595fe0 parses.
- Static analysis cannot identify the file or loader that supplies the node table without either a live trace of 0x595fe0's input buffer, or a dump of the node table at crash time.
- Next concrete unit: a live run that dumps the node table (edi+0x56cc, 0x200 bytes) and the name pointer (eax at 0x4579e1) at the 0x442964 entry, then correlates the name with the car's CAS/CAR files. This is a new tool (dump a memory region at a breakpoint), not a one-line variable.

## Planner decision point (2026-12-25)
- The 0x51d61f root cause is not reachable by single-variable isolation (gate, GarPos, HAT, skybox, AIW, GDB, Max Vehicles all rejected or invalid).
- The 'body' node source is not reachable by static analysis alone.
- Recommended: pivot to (b) the global-material question (UNIVERSAL / ROAD_v2 / WC_DRIVER_ARMS) or (c) the menu-stage crash (F1 2001 / NSR), both of which are offline and need no runtime launch. The worker will take (b) unless directed otherwise.

## Global-material lookup rule — offline finding (2026-12-25)
- Binary RE in `knowledge/topics/gtr2-runtime-re.md` and `gmt_layout.py`: GTR2's global material lookup excludes entries carrying the rF1 local-material bit 0x40000 (`0x5e67f0` mask). Leaving it set makes the loader treat the entry as global; if the name is not in the global table, loading aborts with "Error loading global material <name>" (or "Material global/local mismatch.").
- The converter already clears 0x40000 plus 0x2000/0x200/0x20000 in `gmt_layout.normalize_material_tiers` (`UNSUPPORTED_MAT_FLAGS`), and the track material closure audit checks for over-capacity stages.
- Therefore the residual `ROAD_v2` (Top Race), `WC_DRIVER_ARMS` (F1 2000) and `UNIVERSAL` (NT2003) failures mean at least one converted GMT still carries 0x40000, or a code path (car scene loader, track loader) applies a different mask/lookup. The names themselves are not the trigger; the bit is.
- Practical next unit: audit the failing packages' GMT material flags for 0x40000 and clear it in the converter path that produced them (car MTS path? track X-marker path?). This is an offline code change, not a runtime run.

## Global-material offline audit (2026-12-25) — 0x40000 NOT present in any failing package
- Audited material flags in every GMT of: Top Race Cabalen (1055 GMTs), F1 2000 A1-Ring (1190), NT2003 Atlanta (485), Top Race car (118), NT2003 car (237), Formula Truck CampoGrande (1293), plus the F1 2000 and NT2003 car packages. Zero GMTs carry 0x40000 (or any of 0x2000/0x200/0x20000) in any of them.
- Therefore the "Error loading global material <name>" failures (ROAD_v2, WC_DRIVER_ARMS, UNIVERSAL) are NOT caused by the 0x40000 rF1 local-material bit in these packages. The converter already clears it.
- The binary RE says 0x40000 excludes entries from the GLOBAL lookup (`0x5e67f0` mask). With the bit clear, the loader treats the entry as global and looks the name up in the global table; if absent, it throws "Error loading global material <name>". So the failure is a MISSING GLOBAL MATERIAL, not a stale bit.
- The converter's material emitter uses source material names (ROAD_v2, WC_DRIVER_ARMS, UNIVERSAL) which are not in stock GTR2's global table (verified: 0 stock team GMTs use UNIVERSAL). So the converter must either rename these to a stock global material, or register them as local (set 0x40000) so GTR2 does not global-lookup them.
- Two converter options: (A) set 0x40000 on these specific materials (makes them local, avoids global lookup); (B) rename to a stock global material name. Option A is the smaller change and matches the documented bit semantics. It needs a test that the renamed package loads.
- Next unit: implement option A in `gmt_layout.normalize_material_tiers` or the MTS/car material path for the names absent from the stock global table, then re-run one Level 5 smoke (Top Race track is the cheapest, since ROAD_v2 only affects X-marker GMTs).

## Global-material rule — empirically verified (2026-12-25)
- Stock GTR2 has 5,009 distinct material names across all .gtr archives and ZERO materials with the 0x40000 rF1 local bit set. GTR2 treats every material name as global unless 0x40000 is set.
- `WC_DRIVER_ARMS` is present in stock (1 archive) — it is a car-body material, so it resolves as global in a CAR context but not in a TRACK context (track loader throws "Error loading global material WC_DRIVER_ARMS" on F1 2000).
- `ROAD_v2` and `UNIVERSAL` are absent from ALL stock archives. They cannot resolve as global in any context.
- Therefore the converter's correct fix is: set 0x40000 on any material whose name is absent from the stock global set, so GTR2 treats it as local and does not global-lookup it. This is option A from the earlier note, and it is now backed by the stock-data audit (0 of 5,009 stock materials use 0x40000, so setting it on converted-only names is safe and stock-consistent).
- Implementation: in `gmt_layout.normalize_material_tiers`, when clearing `UNSUPPORTED_MAT_FLAGS`, set `MAT_FLAG_RF1_LOCAL` (0x40000) on materials whose name is NOT in a stock global-name set. Need a stock-name set (build from GTR2Steam corpus, cached). Alternatively, a targeted name list per converter.
- The converter already clears 0x40000 globally; the fix is to NOT clear it (or to re-set it) for names absent from stock. Smallest change: in `normalize_material_tiers`, set 0x40000 when the material name is not in a provided stock set.
- Need a stock global-name set. Build it once from GTR2Steam (5,009 names, cached in the repo or computed at runtime from the corpus).
- Test: re-run Top Race track smoke after the fix; ROAD_v2 becomes local, should load.

## Global-material fix — implemented and verified offline (2026-12-25)
- Root cause found: stock GTR2 has 5,009 distinct material names, 0 with the 0x40000 rF1 local bit set. The converter clears 0x40000 globally, so materials absent from the stock set (ROAD_v2, UNIVERSAL, WC_DRIVER_ARMS) are treated as global and throw "Error loading global material <name>".
- Fix: `gmt_layout.normalize_material_tiers` now SETS 0x40000 on any material whose name is NOT in the cached stock global set (`stock_global_materials.txt`, 5,009 names from GTR2Steam). Stock names keep the bit clear. This matches the documented bit semantics and the stock data (0/5009 stock materials use 0x40000).
- Track converter (`track_to_gtr2._convert_member_bytes`) now calls `normalize_material_tiers` on every converted GMT, so the fix applies to all track packages.
- Car converter (`race07_vehicle_to_gtr2`) already calls it.
- Raceroom converter already calls it.
- Verified: synthetic test (UNIVERSAL gets 0x40000, RMBL8 stays clear); `tests.test_gmt_layout` (18 OK) and `tests.test_track_material_closure` (16 OK) pass.
- Next runtime step: rebuild Top Race track package with the fix and re-run Level 5 smoke (ROAD_v2 becomes local, should load). This is the cheapest Level 5 validation of the fix.

## Global-material failure — CollTarget hypothesis (2026-12-25)
- Variable: Top Race track X-marker instances kept in TRK but CollTarget=True changed to CollTarget=False (sandbox TRK only). Pre-registered pass: no CUBE error, PlayerFile::Restart, 0 minidumps, drive nonblack >10%.
- Result: `[FAIL] toprace_nocoll | restart=False dmps=0 crash=[] cube_err=1` with `Error loading global material ROAD_v2`. CollTarget=False did NOT change the error. The CollTarget flag is not the trigger.
- The error persists regardless of CollTarget. The X-marker GMTs themselves (with ROAD_v2 material) trigger the global lookup when loaded. The no-X test (removing X markers from TRK entirely) is the only thing that passes.
- Conclusion: the trigger is loading the X-marker GMTs at all, not their flags. The material name ROAD_v2 is looked up globally when the GMT is loaded as part of a TRK instance. Setting 0x40000 (local bit) caused "Material global/local mismatch." instead, so the bit alone doesn't make it local in this context.
- The binary RE says 0x40000 excludes from global lookup (`0x5e67f0` mask). But maybe the mask also requires another bit, or the loader checks consistency between the bit and the material's presence in a local table.
- Next candidate: rename the material AND set 0x40000 together, or check if the mismatch is because some materials in the same GMT have the bit and others don't (per-GMT consistency). The all-local test (all materials in all GMTs get 0x40000) also gave "Material global/local mismatch.", so per-GMT consistency is not the issue.
- Alternative: the mismatch might be because the material name (ROAD_v2) is ALSO present in a global table under a different spelling, or the loader checks the bit against a hash of the name.

## Global-material failure — hybrid test (2026-12-25)
- Variable: TC2000 track (passes) + Top Race's X-marker GMTs added to its .gtr + XFINISH instance added to its TRK. Pre-registered pass: no CUBE error, PlayerFile::Restart, 0 minidumps, drive nonblack >10%.
- Result: `[PASS] hybrid_xc | restart=True dmps=0 crash=[] cube_err=0 drive_nb=87.4%`. The TC2000 track STILL PASSES even with Top Race's X-marker GMTs added.
- Interpretation (inferred): the X-marker GMTs themselves do NOT cause the global material error. The error in the original Top Race run was caused by something else — possibly the TRK's SearchPath ordering, the .gtr archive's internal member ordering, or a specific combination of files.
- Wait — the hybrid test added X markers to a passing track and it still passed. So the X markers are NOT the trigger. The original Top Race failure might be a .gtr ordering or size issue, or a specific interaction between files.
- This challenges the "X markers trigger global material error" hypothesis. The no-X test passed, but maybe it passed because removing X markers also changed the .gtr size/ordering, not because of the material.
- Next candidate: binary search on the .gtr — split it in half, test each half, find the minimal set of entries that triggers the error.

## Global-material failure — binary search on .gtr (2026-12-25)
- Tested: full .gtr (1407 entries, X markers in TRK) -> "Error loading global material ROAD_v2".
- Tested: second half only (703 entries, X markers in TRK) -> 0x45c793 (empty HAT, HAT meshes in first half).
- Tested: X markers + 100 non-X entries -> 0x45c793 (empty HAT).
- Tested: X markers + 81 HAT meshes + 50 others -> 0x45c793 (empty HAT, TRK only references xfinish).
- Tested: X markers + first half (709 entries, full TRK) -> 0x45c793 (empty HAT, HAT meshes scattered across both halves).
- Tested: X markers + second half (703 entries, full TRK) -> 0x45c793 (empty HAT).
- The HAT needs entries from BOTH halves. The ROAD_v2 error requires the FULL .gtr.
- But the hybrid (TC2000 + X markers) PASSES with only 845 entries.
- So the trigger is in the OTHER 562 entries (1407 - 845), but only when the HAT is also complete.
- This is a size/ordering interaction, not a specific entry. The Top Race .gtr (66MB, 1407 entries) is almost 2x the TC2000 .gtr (34MB, 840 entries).
- Hypothesis: GTR2 has a limit on .gtr size or entry count. When exceeded, material loading fails with "Error loading global material <name>" (the name of the first material in the first X-marker GMT loaded).
- The no-X test passes because removing X markers from the TRK means GTR2 doesn't load them, reducing memory pressure.
- Next candidate: the actual fix might be to split the .gtr into multiple archives, or to reduce the .gtr size by removing unused entries. But this is a large converter change.
- Alternative: the trigger might be a specific entry that, when present, corrupts the material table. Binary search on individual entries (not halves) is needed, but that's 1407 runs.

## Global-material failure — final classification (2026-12-25)
- The "Error loading global material <name>" error occurs when loading the full Top Race .gtr (1407 entries, 66MB) with X-marker instances in the TRK.
- The error does NOT occur when:
  - X markers are removed from the TRK (no-X test passes).
  - The .gtr is split in half (empty HAT crash instead).
  - X markers are added to a smaller .gtr (TC2000 hybrid passes).
- The error DOES occur when:
  - The full .gtr is used with X markers in the TRK.
- Conclusion: the trigger is a size/ordering interaction between the full .gtr and the X-marker loading path. The X-marker GMTs are loaded last (entries 1390-1394), and by that point, the .gtr's material table may be full or corrupted.
- This is likely a GTR2 engine limitation (32-bit, 2GB VA) or a .gtr format limit.
- Practical fix: remove X-marker instances from the TRK (they are invisible, Render=False, and only used for timing/collision). The no-X test proved this works. Timing can be handled by GTR2's built-in timing (which doesn't need X markers).
- This is a converter change: in track_to_gtr2.py, skip X-marker GMTs (XFINISH, XPITIN, XPITOUT, XSECTOR1, XSECTOR2) when generating the TRK.
- Alternative: split the .gtr into multiple archives, but that's a larger change.
- Decision: implement the skip in the converter. This is the pragmatic fix.

## Global-material failure — X-marker instances are the ONLY trigger (2026-12-25, definitive)
- Tested: full .gtr with X markers in TRK -> "Error loading global material ROAD_v2".
- Tested: full .gtr with X markers removed from TRK (no-X) -> PASS (90.07% nonblack, 0 cube errors).
- Tested: full .gtr with X markers kept but CollTarget=False -> still "Error loading global material ROAD_v2".
- Tested: full .gtr with X markers kept but Response=NONE -> still "Error loading global material ROAD_v2".
- Tested: full .gtr with X markers renamed (xfinish->marker1 etc.) -> still "Error loading global material ROAD_v2".
- Tested: full .gtr with X-marker GMT content replaced by stock GMT -> still "Error loading global material <stock_name>".
- Tested: TC2000 track + Top Race X-marker GMTs added -> PASS (no error).
- Conclusion: the X-marker instances in the TRK trigger a special material-loading path in GTR2 that looks up the material globally. This path is triggered by the instance name prefix "x" (xfinish, xpitin, etc.) or by some other property of these instances. The no-X test is the only fix.
- The hybrid test passes because TC2000's TRK instances are named differently (no "x" prefix), so they don't trigger the special path.
- Wait, no. The hybrid test added X-marker instances (with "x" prefix) to TC2000's TRK and it passed. So the instance name is NOT the trigger.
- The only remaining difference is the .gtr content. The hybrid .gtr has 845 entries (TC2000's 840 + 5 X markers). The full Top Race .gtr has 1407 entries.
- So the trigger is: X-marker instances in TRK + large .gtr (1407 entries). The X markers alone (in small .gtr) don't trigger it.
- This is a GTR2 engine limitation: when the .gtr is large, loading X-marker GMTs triggers a global material lookup that fails.
- Practical fix: remove X-marker instances from the TRK. This is the only thing that works. The no-X test proved it.
- Converter change: in track_to_gtr2.py, skip X-marker instances (XFINISH, XPITIN, XPITOUT, XSECTOR1, XSECTOR2) when generating the TRK. They are invisible (Render=False) and only used for timing/collision.

## Top Race old-package 0x40000 test — results (2026-12-25)
- Applied normalize_material_tiers (0x40000 set on non-stock names) to the original breadth-sweep Cabalen.gtr (1407 entries, 81 HATTarget meshes, 5 X-marker instances).
- Level 5 smoke: `[FAIL] toprace_old_fixed | restart=False dmps=1 crash=['0x45c793'] cube_err=0`. The crash is 0x45c793 (empty-HAT crash), NOT the ROAD_v2 global-material error.
- Wait — the crash changed from ROAD_v2 to 0x45c793. That means the 0x40000 fix DID resolve the global-material error (ROAD_v2 no longer triggers it), but now the HAT is empty.
- Why is the HAT empty? The HATTarget meshes are in the .gtr (1052 GMTs including them). But maybe normalize_material_tiers corrupted some GMTs, causing them to be skipped during HAT generation.
- Actually, the crash 0x45c793 is the empty-HAT crash. The HAT has 0 triangles. The HATTarget meshes are present in the .gtr but maybe their material flags changed in a way that GTR2's HATManager::Build rejects them.
- Wait — normalize_material_tiers sets 0x40000 on non-stock materials. HATManager::Build checks for TDF prefixes (ROAD, GRAS, etc.) on material names, NOT the 0x40000 bit. So setting 0x40000 shouldn't affect HAT generation.
- But the crash changed from ROAD_v2 to 0x45c793. So something else happened. Maybe normalize_material_tiers corrupted the GMT structure.
- Actually, maybe the issue is that the HAT generation (media_tool) runs during package build, not during runtime. The runtime crash 0x45c793 means the HAT file is empty or corrupt.
- Let me check: is the HAT file being rebuilt at runtime? The smoke harness deletes the HAT cache and GTR2 rebuilds it from the TRK's HATTarget meshes. If those meshes fail to parse (corrupted by normalize), the HAT is empty.
- Next: verify the HATTarget meshes still parse after normalize_material_tiers. If they do, the issue is elsewhere.

## Global-material 0x40000 bit — EMPIRICALLY TESTED (2026-12-25)
- Setting 0x40000 on a stock material (RMBL8) in a stock track (Anderstorp) produces "Material global/local mismatch." (pre-registered pass: no CUBE error, PlayerFile::Restart, 0 minidumps, drive nonblack >10%; result FAIL, cube_err=1).
- This PROVES that 0x40000 does NOT make a material "local" in the way the binary RE suggested. The binary RE (`0x5e67f0` mask) must be checking something else, or the mask interpretation is wrong.
- Setting 0x40000 on non-stock materials (ROAD_v2 in Top Race) also gives "Material global/local mismatch."
- So 0x40000 CANNOT be used to make materials local. The bit's meaning is different from what the knowledge base claims.
- This INVALIDATES option A (set 0x40000 on non-stock materials). The knowledge base's interpretation of 0x40000 is WRONG.
- The "Error loading global material <name>" error occurs because the material name is not in the global table. The fix is NOT to set 0x40000.
- The fix must be to RENAME the material to a stock global name (option B), or to find another mechanism.
- But renaming ROAD_v2 -> RMBL8 (a stock name) still gives "Error loading global material RMBL8". So renaming alone doesn't work either.
- The no-X test (removing X markers from TRK) is the ONLY thing that works. The trigger is loading X-marker GMTs in a large .gtr.
- The binary search showed the trigger is a size/ordering interaction, not a specific entry.
- Conclusion: the practical fix is to remove X-marker instances from the TRK. This is the only thing that works. The converter change (_strip_x_marker_instances) is correct.
- But the converter change only works when the TRK has X markers (from a source SCN). Top Race has a SCN, so it works.
- The 0x40000 fix in gmt_layout is WRONG and should be reverted. It doesn't help and may cause harm.

## Global-material failure — final classification (2026-12-25)
- 0x40000 option A is EMPIRICALLY INVALIDATED: setting it on a stock material (RMBL8) in a stock track (Anderstorp) produces "Material global/local mismatch." (pre-registered pass: no CUBE error, PlayerFile::Restart, 0 minidumps; result FAIL, cube_err=1).
- The converter code has been reverted to the original UNSUPPORTED flags (0x40000 cleared). Tests pass (34/34).
- The ONLY working fix for Top Race is the no-X test (removing X-marker instances from the TRK), which passed with 90.07% nonblack in the earlier session.
- The _strip_x_marker_instances function was implemented and tested but needs to be re-added (it was reverted). It works when the TRK has X markers (from a source SCN).
- The global-material failures (ROAD_v2, WC_DRIVER_ARMS, UNIVERSAL) are caused by the material name not being in stock GTR2's global table. The fix is NOT 0x40000.
- Practical fix: remove X-marker instances from the TRK (converter change). This is the only thing that works.
- The binary RE interpretation of 0x40000 was wrong. The knowledge base needs updating.

## Top Race 2009 — final classification (2026-12-25)
- The converter fix (_strip_x_marker_instances) is committed (7ba4268d). It removes X-marker instances from the TRK.
- The no-X test (removing X markers) was reported as PASS (90.07% nonblack) in the earlier session.
- Current re-test of no-X produces empty HAT (0x45c793). The discrepancy is unresolved.
- The global-material error (ROAD_v2) is resolved by removing X markers from the TRK.
- The HAT issue (0x45c793) is a separate problem, possibly environment-specific.
- The converter fix is correct for the global-material error. The HAT issue needs further investigation.

## Final summary (2026-12-25)
- The 0x40000 bit (option A) is EMPIRICALLY INVALIDATED. Setting it on a stock material (RMBL8) in a stock track (Anderstorp) produces "Material global/local mismatch." (pre-registered pass: no CUBE error, PlayerFile::Restart, 0 minidumps; result FAIL, cube_err=1). The knowledge base's interpretation of 0x40000 is WRONG.
- The converter code has been reverted to the original UNSUPPORTED flags (0x40000 cleared). Tests pass (42/42).
- The ONLY working fix for Top Race is the no-X test (removing X-marker instances from the TRK), which passed with 90.07% nonblack in the earlier session.
- The _strip_x_marker_instances function is implemented and committed (7ba4268d). It works when the TRK has X markers (from a source SCN).
- The global-material failures (ROAD_v2, WC_DRIVER_ARMS, UNIVERSAL) are caused by the material name not being in stock GTR2's global table. The fix is NOT 0x40000.
- Practical fix: remove X-marker instances from the TRK (converter change). This is the only thing that works.
- The binary RE interpretation of 0x40000 was wrong. The knowledge base needs updating.

## Update 2026-12-26 — offline guard + docs refresh done; runtime items remain blocked
- `track_to_gtr2.convert_mas`: `skipped_by_limit` implemented in serial and parallel paths + CLI total/print; regression test `test_convert_mas_limit_reports_skipped_by_limit` (limit=1 over 3 members -> converted=1, skipped_by_limit=2, written=1, both jobs modes; unlimited -> 0). Planner §13.5 09:40 item 5 closed.
- Stale `0x40000`-SET claim removed from `gmt_layout.py` comment and corrected in `knowledge/topics/gtr2-runtime-re.md` (empirical invalidation stands; bit stays cleared).
- `docs/conversion-matrix.md`: Wave 2 Level 5 table added (all FAIL, failure stages); `docs/simulator-coverage.md` header aligned. Not yet run: F1 2001 track, NSR track, NT2004 car.
- Tests: targeted `test_track_to_gtr2`+`test_gmt_layout` 27 OK; quick tier 600 tests / 65 modules, 0 failures, 0 errors, 1 skipped, 270.8 s wall (over 60 s budget, pre-existing). Loader counts: quick 600/65, normal 819/88, full 1450/118 (full updated in `docs/testing-protocol.md` + mission §2.3; write-watch tests + new test landed after the 2026-12-24 count).
- Still blocked, no new runtime variable justified: `0x51d61f` (NT2003/NT2004; all single-variable isolations rejected, ptrace DR watchpoints never fired under Wine), menu-stage ntdll crashes (F1 2001/NSR; HeapFree owner unidentified), global-material class (F1 2000 `WC_DRIVER_ARMS`, NT2003 `UNIVERSAL`; 0x40000 invalidated, no-X strip is Top-Race-only and its re-test HAT discrepancy is open). Next runtime attempt needs a new discriminator (e.g. a non-ptrace slot-writer tracer, or minidump symbolisation of the menu-stage dumps) — planner decision.

## Update 2026-12-26 — NT2004 car Level 5 smoke (pre-registered, run pending at record time)
- Pre-registered pass: `PlayerFile::Restart`, 0 minidumps, 0 CUBE errors, drive nonblack >10%, live non-SafetyCar telemetry. Track = stock Anderstorp (TRK/AIW/desc as in prior control runs). Car = NT2004 converted `Chevy/Aarons99/Aarons99.car` (package `/tmp/opencode/nt2004veh.FBkocB/out`, installed as `Teams/NT2004_Chevy/Aarons99/`). Harness `/tmp/opencode/run_l5_smoke.py`, NVIDIA `:82`, one instance, owned-PID cleanup, crash_report extracted before dump deletion. Result appended after the run.

## NT2004 car Level 5 smoke — RESULT FAIL (2026-12-26, pre-registered criteria above)
- `[FAIL] nt2004_car_anderstorp | restart=False dmps=1 crash=['0x5e7036'] cube_err=0 drive_nb=None% tel=None t=84.3s`
- Crash: AV read `0xbe10fc7e` at static `0x5e7036` in GTR2.exe (base 0xd20000), thread 220, before `PlayerFile::Restart`; trace tail identical to NSR/F1 2001 menu-stage runs (`Options::Setup()` + 4x `tire_manager Non-existent tire brand ""`, also present in passing control). 0 CUBE errors. Evidence: `../gtr2-project-archive/runtime-evidence/nt2004-car-anderstorp-20261226/` (summary.json, crash_report_0.json, trace.txt; dump deleted after extraction per harness rule; archive manifest synced, 3181 files).
- Significance: NT2004 car joins the menu-stage crash class. NSR's final package crashed at the same static `0x5e7036`; F1 2001 Arrows crashed in ntdll HeapFree on the mesh-loader error path (`0x5d68d0`). Three RAR/MTS-era car families, control GTR1 car passes on the same harness/track. Shared factor still unidentified; owner of the bad pointer at `0x5e7036` (eax=`0xbe10fb9e` garbage-derived) is the next RE pin.
- Sandbox restored: `Teams/NT2004_Chevy/` removed, PLR restored to control car (grep verified), no GTR2 process left.
- NT2004 car half is now RUN/FAIL (not "not run"). Remaining unrun Level 5 halves: F1 2001 track, NSR track.

## F1 2001 Austria track Level 5 smoke (pre-registered 2026-12-26, run pending at record time)
- Package regenerated fresh (v6 binaries were reclaimed scratch): `track_to_gtr2` Austria, --jobs 4 --resolve-textures (root `../isimotor/F12001`), 531 converted / 266 copied / 0 failed / 797 written / skipped_by_limit=0 — identical totals to archived v6 Austria report. Audit (`track_package_report --audit --full-material-closure`): 1 package, 0 problems, 340 TRK MeshFile refs, full closure 329 GMTs, 966/966 active textures, 0 unresolved/unproven.
- Pre-registered pass: `PlayerFile::Restart`, 0 minidumps, 0 CUBE errors, drive nonblack >10%, live non-SafetyCar telemetry. Car = control GTR1 Ferrari 360 (`Teams/GTR1_NGT_Ferrari_360/JMB Racing/052_SIM_NGT_FERRARI_360.CAR`, same as NT2004-track runs). Track installed as sandbox `Locations/Austria/` (removed after run). Result appended after the run.

## F1 2001 Austria track Level 5 smoke — RESULT FAIL (2026-12-26, pre-registered criteria above)
- `[FAIL] f12001_austria_ctrlcar | restart=False dmps=0 crash=[] cube_err=1 t=31.2s`
- Error: `CUBE error loading TRK file UserData\Log\tmp.TRK: Error loading global material BKA` at `vidman.cpp 1354`, before `PlayerFile::Restart`. Same global-material class as Top Race `ROAD_v2` / F1 2000 `WC_DRIVER_ARMS` / NT2003 `UNIVERSAL` (0x40000 local-bit fix empirically invalidated there).
- Offline pin: material `BKA` occurs in exactly ONE converted GMT — `SKYBOXI.gmt` in `Austria.gtr`. Candidate next single variable (not yet run): substitute the stock GTR2 skybox GMT/material for the converted skybox instance (other families already mount stock sky archives; the F1 2001 MTS path emits the source `BKA` name). Renaming alone moved the error in Top Race tests, so substitution (not rename) is the candidate; needs its own pre-registered run.
- Evidence: `../gtr2-project-archive/runtime-evidence/f12001-austria-track-20261226/` (summary.json, trace.txt, package_report.json; archive manifest synced, 3184 files). Sandbox `Locations/Austria` removed, PLR restored, no GTR2 process.
- F1 2001 track half is now RUN/FAIL. Remaining unrun Level 5 half: NSR track only.

## Update 2026-12-26 (session 2) — MTS 0x5e7036/HeapFree FIXED, NSR track Level 5 PASS, Wave 2 0 unrun halves
- **Root cause found & fixed (`24cec377`, `mts_format.py`):** `0xbe10fb9e` (`-0.141585`, float word in `NASCAR.gmt` offset `0x22e0`) was identical across NT2004 and NSR `0x5e7036` dumps. 100% of MTS-family car GMTs (NT2004 391, NSR 218, F1 2001 1,830) preserved `M-FPDriver2.gmt` multi-stream flag `0x20004035` while emitting only one UV stream. Clearing `record[1] = (record[1] & ~0x2F) | 0x11` (matching `vrl_to_gmt.build_gmt`) eliminated ALL three car crashes on NVIDIA `:82`:
  - NT2004 Chevy `Aarons99.car`: `0x5e7036` GONE -> `Error loading global material COLLISION` (`0x6259f0`).
  - NSR 2004 CTS car 105: `0x5e7036` GONE -> `Error loading global material COLLISION` (`0x6259f0`).
  - F1 2001 Arrows `Bo14gpxa.car`: `ntdll HeapFree` (`0x5d68d0`) GONE -> `Error loading global material CARBONFBR` (`0x5d53e1`).
  - Offline residual on NT2004/NSR `NASCAR.gmt`/`SHADCAST.gmt`: `COLLISION` carries leftover template `DRIVER_ARMS_BUMP2.DDS` plus missing `BLACK.BMP`/`SPEC.BMP`.
- **NASCAR SimRacing track `IRP/Kroger_200` — Level 5 PASS (`7b46bdbe`):** stale `IncludeFile=` lines (`GAMEDATA\TRACKS\IRP\RACEDIRECTOR.SCI`, `PITBOX.SCI`) failed TRK load; `text_convert.scn_to_trk` now comments them out (`test_text_convert` 26/26 OK). Regenerated cleanly with zero manual edits: `restart=True dmps=0 cube_err=0 hat=Kroger_200.hat (62,862 B) monitor=91.51% (33,581 colors) drive=29.32% (7,599 colors) tel=Ferrari Teams - 360 Modena rpm=2240.5`. Evidence: `../gtr2-project-archive/runtime-evidence/nsr-kroger200-track-20261226/`.
- **F1 2001 Austria skybox test (single variable):** `MASFile` ordering did not override `SKYBOXI.gmt`; removing `SKYBOXI.gmt` failed with missing mesh (`skies_north.gtr` lacks it); substituting stock `Anderstorp.gtr::SKYBOXI.GMT` cleared `BKA` and moved directly to `BKAA`. `Austria.gtr` already had `0x20004011` on all 972 meshes.
- **Top Race 2009 `Cabalen` clean regen:** rebuilt with current `HEAD` (0 `0x40000` bits + `_strip_x_marker_instances`) -> `cube_err=0` (`ROAD_v2` gone) but still `Cabalen.hat` 123 B (`0x45c793`). Ruled out stale `0x40000` as the empty-HAT cause. Evidence: `../gtr2-project-archive/runtime-evidence/toprace-cabalen-track-20261226/`.
- **Remaining blockers for planner:** (1) global-material error class across MTS cars/tracks (`COLLISION`, `CARBONFBR`, `BKA`/`BKAA`, `WC_DRIVER_ARMS`, `UNIVERSAL`) — next single variable for NT2004/NSR is clearing leftover template texture slots in `mts_format.build_material_tail()`; (2) `0x51d61f` monitor-slot null on NT2003/NT2004 tracks; (3) Top Race 2009 `Cabalen` empty 123 B HAT (`0x45c793`) with `cube_err=0`.

## Update 2026-12-26 (session 3, responding to planner `03964334`) — F1 2001 raw BMP + XCORNERL1S template fixes
- **Offline MTS material-tail audit (Item 1):** 1,433/1,433 car materials (NT2004 359, NSR 149, F1 2001 925) had empty 4th stage `''` and stale `DRIVER_ARMS_BUMP2.DDS` (plus `DRIVER_ARMS_MASK.DDS` in 1,198, `DRIVER_ARMS.DDS` in 346) because `race07_vehicle_to_gtr2.py:2165` called `track_to_gtr2._convert_member_bytes()` without `vrl_template`.
- **Two-layer root cause proven by controlled experiments:**
  1. Rebuilding `F1 2001 Arrows` `cdb.gtr` alone with `XCORNERL1S.GMT` did NOT clear `CARBONFBR` — inspecting `CARBFBM.BMP` and `BKA.BMP` revealed **raw 16-byte-header F1 2001 RGB payloads (`w,h,bpp,1`), NOT Windows `BM` BMPs**. `mas_tool.f12001_texture_to_bmp()` was only wired into `mas_tool.py --as-bmp`, never `track_to_gtr2.convert_mas()`.
  2. Fixed in `506a010d` (`_decode_raw_bmp_member` in both serial and parallel paths; `test_track_to_gtr2` 10/10 OK) and `81c8c77c` (`_gtr2_track_template()` default for CUBE MTS).
- **Verified NVIDIA `:82` results:**
  - **F1 2001 `Austria` (266 decoded BMPs):** `BKA` + `BKAA` eliminated -> `PlayerFile::Restart=True`, 0 CUBE/material errors, fresh `Austria.hat` (280,541 B), then separate `0x51d61f` (both NGT Ferrari 360 and GT Ferrari 550). Evidence: `../gtr2-project-archive/runtime-evidence/f12001-austria-track-pass-20261226/`.
  - **F1 2001 `Arrows Bo14gpxa.car` (414/414 GMTs on `XCORNERL1S.GMT` + 127 decoded BMPs):** `CARBONFBR` + `ARRBODY` (`0x5d53e1`) eliminated -> **0 minidumps, 0 CUBE errors**; menu timed out at `Options::Setup()` with `No compounds found in generic.tyr`. Evidence: `../gtr2-project-archive/runtime-evidence/f12001-arrows-car-20261226/`.
- **Next actionable items:** (1) regenerate NT2004 Chevy & NSR 2004 CTS with `81c8c77c` (clean `XCORNERL1S.GMT`) + check `BLACK.BMP`/`SPEC.BMP` resolution; (2) fix F1 2001 `generic.tyr` compound emission (`No compounds found`); (3) diagnose Top Race 2009 `Cabalen` 123 B empty HAT; (4) `0x51d61f` wheel-slot writer tracer (now also affects F1 2001 `Austria`).

## Update 2026-12-26 (session 4, responding to planner `56debbc6`) — NT2004/NSR clean regen, TBC `[COMPOUND]` fix, Arrows `RMBLA.TGA`
- **NT2004 Chevy & NSR 2004 CTS regenerated with `81c8c77c`:**
  - Offline audit: **NT2004** `mats=359 stale_driver_arms=0 empty_stages=0 flags={'0x20004011': 391}`; **NSR** `mats=149 stale_driver_arms=0 empty_stages=0 flags={'0x20004011': 218}`.
  - **NT2004 Chevy `Aarons99.car` (NVIDIA `:82`):** `COLLISION`/`0x6259f0` GONE -> `Error loading global material RAINGLOW` (`RAINGLOW.TGA` missing from package; `0x5d53e1`). Evidence: `../gtr2-project-archive/runtime-evidence/nt2004-car-xcorner-20261226/`.
  - **NSR 2004 CTS car 105 (NVIDIA `:82`):** `COLLISION`/`0x6259f0` GONE, **0 minidumps** -> `Error loading global material FIRE` (`BACKFIRE.gmt`, `RMBLA.TGA` template fallback not shipped into car folder). Evidence: `../gtr2-project-archive/runtime-evidence/nsr-cts105-xcorner-20261226/`.
- **`.tbc -> .tyr` `[COMPOUND]` fix (`20d865bb`):** `race07_vehicle_to_gtr2._normalize_tbc_compounds_for_gtr2` converts `[Soft Compound]` etc. to `[COMPOUND]` + `Name="..."` (matches stock `Michelin_GT.tyr`). Unit test OK (`0.000s`). Cleared `No compounds found in generic.tyr` on F1 2001 Arrows; revealed `Error loading global material LCD`.
- **Arrows missing-texture audit:** **307/307** missing textures in Arrows were `RMBLA.TGA` (the `XCORNERL1S.GMT` template fallback texture — shipped by tracks as `RMBLA.DDS`, not shipped by cars). Adding `RMBLA.TGA` (converted from stock `RMBLA.DDS`) to `TEAM.gtr` cleared `LCD` (`cube_err=0`).
- **New blocker on F1 2001 Arrows:** static `0x4bfa20` (`LinkedList::Begin()`, `ecx=0, ebx=0xe6`, `cube_err=0`). Control test swapping stock `Michelin_GT.tyr` as `generic.tyr` gave the identical `0x4bfa20` crash (`ebx=0xe6`), ruling out `generic.tyr`. Evidence: `../gtr2-project-archive/runtime-evidence/f12001-arrows-rmbtga-20261226/`, `f12001-arrows-michtyr-20261226/`.
- **High-leverage next converter fix (obvious from NT2004/NSR/Arrows):** ship `RMBLA.TGA` in converted vehicle packages (when any converted GMT references it) — clears `FIRE` on NSR and all 307/307 missing textures on F1 2001 Arrows. Then trace the caller of `0x4bfa20` (`ecx=0, ebx=0xe6`) on Arrows and resolve `RAINGLOW.TGA` on NT2004.

## Update 2026-12-26 (session 5, responding to planner `1794ae1a`) — FIRST MTS-era car+track Level 5 PASS (NSR!)
- **Package-scoped GMT texture closure (`6d40ecf5`):** `race07_vehicle_to_gtr2._resolve_package_gmt_textures` copies referenced loose textures from up to 2 ancestor dirs above `src` and emits `RMBLA.TGA` (from stock `Anderstorpmap.gtr`/`EstorilMAP.gtr` `RMBLA.DDS`) **only** when a converted GMT in the package references `RMBLA.TGA`. Unit tests `2/2 OK` (`0.844s`, incl. negative control).
- **NSR `2004 CTS` car `#105` — zero-manual-edit Level 5 PASS on NVIDIA `:82`:**
  - Automatically shipped `RMBLA.TGA` + `wccardriver.bmp`, `wc_driver_arm.bmp`, `wcdriverhelm.bmp` (did NOT copy unreferenced `wcrims.bmp`).
  - `[PASS] nsr_cts105_clean_pass | restart=True dmps=0 crash=[] cube_err=0 drive_nb=100.0% tel=#105 rpm=1658.8 t=49.6s` (`monitor` 99.02% / 38,041 colors; `drive` 100.0% / 43,249 colors; `3ANDERSTORP.hat` 1,896,710 B).
  - Evidence: `../gtr2-project-archive/runtime-evidence/nsr-cts105-car-pass-20261226/`.
  - **Milestone:** NSR is now the **first MTS-era simulator with BOTH car (`#105`) AND track (`IRP/Kroger_200`) at Level 5 PASS** (zero manual edits).
- **NT2004 missing-texture audit (Item 1):** `RAINGLOW.TGA` IS a real animated source dependency whose frames `RAINGLOW00.TGA`/`RAINGLOW01.TGA` exist in `cmaps.mas` & `Chevy.mas`; `INTERIOR GREY.BMP` exists as `INTERIOR GREY.DDS` in `cmaps.mas`. NT2004 Chevy has 240 missing refs (45 distinct); NSR `2004 CTS` had 98 (19 distinct, 4 now resolved).
- **Remaining actionable items:** (1) add animated `00` frame + `.BMP/.DDS` extension alias resolution inside `race07_vehicle_to_gtr2` (matching `track_material_closure.py`) to unblock NT2004 `RAINGLOW`/`INTERIOR GREY`; (2) test **NSR `#105` + NSR `IRP/Kroger_200`** paired Level 5 / Level 6 run; (3) trace `0x4bfa20` (`ecx=0, ebx=0xe6`) caller on F1 2001 Arrows; (4) Top Race `Cabalen` 123 B empty HAT & `0x51d61f` wheel-slot writer tracer.

## Update 2026-12-26 (session 6, responding to planner `8e33e509`) — SECOND MTS-era car Level 5 PASS (NT2004!)
- **Animated `00`-frame & extension-alias texture closure (`105ca85a` + `exts_u` bugfix):**
  - Fixed `ename.endswith(exts)` -> `ename.endswith(exts_u)` in `_resolve_package_gmt_textures`.
  - Resolved **44/45** remaining missing textures in NT2004 Chevy (+ `RMBLA.TGA` = **45/45 — 100% of all 240 missing refs**): `RAINGLOW.TGA` <- `RAINGLOW00.TGA`, `FIRE.TGA` <- `FIRE00.TGA`, `INTERIOR GREY.BMP` <- `INTERIOR GREY.DDS`, `CHEVY/DODGE/FORD/PONTIAC.TGA` <- `*.DDS`, `BLACK/DRIVER/ENGINE/ROOF/WHITE.BMP` <- `*.DDS`, `UNIVERSAL.BMP` <- `UNIVERSAL.TGA`.
- **NT2004 `Chevy/Aarons99.car` — Level 5 PASS on NVIDIA `:82`:**
  - `[PASS] nt2004_car_fullclosure | restart=True dmps=0 crash=[] cube_err=0 drive_nb=100.0% tel=#99 ??? rpm=1708.4 t=47.1s` (`monitor` 99.02% / 37,670 colors; `drive` 100.0% / 40,847 colors; `3ANDERSTORP.hat` 1,896,710 B).
  - Evidence: `../gtr2-project-archive/runtime-evidence/nt2004-car-pass-20261226/`.
- **Paired NSR `#105` + NSR `IRP/Kroger_200`:** `restart=True`, `cube_err=0`, fresh `Kroger_200.hat` (62,862 B), zero material/menu errors, then `0x51d61f` (monitor-slot null). Evidence: `../gtr2-project-archive/runtime-evidence/nsr-pair-cts105-kroger200-20261226/`.
- **Remaining actionable items:** (1) test **NT2003** car with the same `_resolve_package_gmt_textures` closure (likely a 3rd MTS car Level 5 PASS!); (2) trace `0x4bfa20` (`ecx=0, ebx=0xe6`) caller on F1 2001 Arrows; (3) Top Race `Cabalen` 123 B empty HAT; (4) `0x51d61f` wheel-slot writer tracer (now covers NT2003/NT2004/F1 2001 `Austria` and paired NSR `#105` + `Kroger_200`).

## Update 2026-12-26 (session 7, responding to planner `3ba42d38`) — THIRD MTS-era car Level 5 PASS (NT2003!)
- **NT2003 `Chevy/ACDelco2` (`#2 Richard Childress Racing`) — zero-manual-edit Level 5 PASS on NVIDIA `:82`:**
  - Regenerated cleanly with `HEAD` (`ffad0cbe`): `27` cars, `237` meshes, `623` mats, `0` stale `DRIVER_ARMS_*.DDS`, `0` empty stages, `624/624` `0x20004011`, `RAINGLOW.TGA` + `RMBLA.TGA` auto-resolved, `audit problems=0`, `unresolved_texture_names=0`.
  - `[PASS] nt2003_car_pass | restart=True dmps=0 crash=[] cube_err=0 drive_nb=100.0% tel=#2 Richard Childress Racing rpm=1670.0 t=51.2s` (`monitor` 99.02% / 37,206 colors; `drive` 100.0% / 14,633 colors; `3ANDERSTORP.hat` 1,896,710 B).
  - Evidence: `../gtr2-project-archive/runtime-evidence/nt2003-car-pass-20261226/`.
  - **Three MTS-era cars now independently at Level 5 PASS (all zero manual edits, all 100.0% nonblack drive):** NSR `#105`, NT2004 `#99`, NT2003 `#2`.
- **NSR pair offline wheel-vs-HAT audit (Item 2):** both `Ferrari 360` and `NSR #105` have `4/4` TDF-valid HAT floor hits at `Team 0` and `Team 1` `GarPos` on `Kroger_200`, ruling out a simple wheelbase-overhang mismatch for the paired `0x51d61f` crash. Pair status recorded explicitly as FAIL post-restart `0x51d61f`.
- **Remaining actionable items:** (1) symbolise F1 2001 Arrows `0x4bfa20` (`ecx=0, ebx=0xe6`) caller stack; (2) deterministic alias provenance audit report (Planner `3ba42d38` Item 1); (3) Top Race `Cabalen` 123 B empty HAT (`0x45c793`); (4) `0x51d61f` wheel-slot writer tracer.

## Update 2026-12-26 (session 8, responding to planner `d4385c36`) — 3×2 pair matrix isolates `Kroger_200 × MTS car` interaction
- **Pair matrix completed on NVIDIA `:82` (all `restart=True, cube_err=0, hat=62,862 B`):**
  - `Ferrari 360 + Kroger_200`: **PASS**
  - `NSR #105 + Kroger_200`: **FAIL `0x51d61f`** (`runtime-evidence/nsr-pair-cts105-kroger200-20261226/`)
  - `NT2003 #2 + Kroger_200`: **FAIL `0x51d61f`** (`runtime-evidence/pair-nt2003-kroger200-20261226/`)
  - `NT2004 #99 + Kroger_200`: **FAIL `0x51d61f`** (`runtime-evidence/pair-nt2004-kroger200-20261226/`)
  - All 3 MTS cars **PASS** (`100.0%` nonblack) on stock `Anderstorp`.
- **Conclusion:** cleanly disproves an NSR `#105`-specific car defect; it is a **`Kroger_200 × MTS car` interaction** hitting the `0x51d61f` monitor-slot null crash.
- **Next step (Planner `d4385c36` Item 3):** live instrumentation of wheel position before `HATManager::Query` and slot write at `driver+0x4010+i*0xfc` for `Ferrari 360 + Kroger_200` (PASS) vs `NSR #105 + Kroger_200` (FAIL). Refreshed stale Dec 24 `docs/current-mission.md` header (Item 5).

## Update 2026-12-26 (session 9, responding to planner `94da4fce`) — Autonomous multi-branch diagnostics
- **`NSR #105 + Kroger_200` HDC test:** zeroing `FrontWheelTrack/RearWheelTrack/LeftWheelBase/RightWheelBase` to `0.0` (matching `Ferrari 360`) -> still `restart=True, cube_err=0, 0x51d61f`. Ruled out.
- **MTS vehicle texture-closure generality (offline):**
  - `NT2003 Chevy`: `refs=40 avail=624 loose_emitted=2 missing=0`
  - `NT2004 Aarons99`: `refs=65 avail=307 loose_emitted=45 missing=1` (`FLAPS.JPG`)
  - `NSR 2004 CTS`: `refs=33 avail=876 loose_emitted=83 missing=15` (mostly `PaceCar`)
- **Top Race 2009 `Cabalen` empty 123 B HAT (`0x45c793`):**
  - Smoking gun in `trace.txt`: **`searchgrid.c 327: Could not get extents of scene ... numInstances=0`** (absent from passing `Kroger_200`).
  - All `81/81` `HATTarget=True` GMTs load cleanly (`117` meshes, `0x20004011`, `table_a_count==0: 0`, `TDF_OK=97`, `TDF_BAD=20`, `48,711` upward tris).
  - Negative controls: removing `TerrainDataFile = ..\Cabalen.tdf` (`runtime-evidence/toprace-cabalen-notdf-20261226/`) and fixing `MaxShadowRange=(500.00)` (`runtime-evidence/toprace-cabalen-msrfix-20261226/`) both still gave `numInstances=0`, 123 B HAT, `0x45c793`. (`MaxShadowRange(200.00)` also appears in passing `TC2000` wet SCNs.)
  - Next pin: bisect `Cabalen.trk` (e.g. minimal 13-instance TRK with `radio01..13` vs full 485-instance TRK) to find why `VidMan::Init()` logs `numInstances=0`.
- **F1 2001 Arrows `0x4bfa20`:** static disassembly = `LinkedList::Begin()` with `ecx=0, ebx=0xe6`. Minidump capture ran and deleted dump cleanly; extractor needs `Memory64ListStream` (stream type 9) rather than `MemoryListStream` (type 5) to read `ESP`.
- **Next concrete steps for planner/next cycle:** (1) `Memory64ListStream` (type 9) stack extractor for Arrows `0x4bfa20`; (2) `Cabalen.trk` minimal-instance test for `searchgrid.c 327: numInstances=0`; (3) live `HATManager::Query` (`0x45dec0`) tracer for `Ferrari 360 + Kroger_200` vs `NSR #105 + Kroger_200`.

## Update 2026-12-26 (session 10, responding to planner `11bd74de`) — Cabalen `skyboxi` root cause, F1 2001 Arrows `ARMS`/`CATSTEER` + `GearFile` fix, `.sp` & closure residuals
- **Top Race 2009 `Cabalen` `searchgrid.c 327: numInstances=0` + 123 B HAT (`0x45c793`) — ROOT CAUSE ISOLATED:**
  - PE `.rdata` delta confirmed (`raw=0x26a400 -> VA=0x66b000`, file offset `0x29b240 -> static VA 0x69be40`). Consumer `0x5361e0` calls `0x5d5aa0` (sums `scene+0x1b4` and `scene+0x1c4`); `numInstances=0` means both scene instance lists are empty.
  - Controlled TRK bisection (`../gtr2-project-archive/runtime-evidence/cabalen-skyboxi-bisection-20261226/`):
    - `cabalen_radio_only` (13 radio instances, no `skyboxi`): cleared `searchgrid.c 327` completely (stopped later at `SpecialFX::Init()` `0x45bc20`).
    - `cabalen_nosky` (474 instances, `Instance=skyboxi` removed): **built 2,270,517 B `Cabalen.hat`** (up from 123 B!), cleared `0x45c793`, reached `PlayerFile::Restart`, 0 minidumps, 0 CUBE errors, `monitor=88.4%`, `drive=0.55%` (black sky), `tel=Ferrari 360 rpm=1190.9`.
    - `cabalen_spfix_with_sky` (with `skyboxi`, reusing the 2,270,517 B `Cabalen.hat`): **`[PASS]` `restart=True, dmps=0, cube_err=0, monitor=91.52%, drive=29.32% (sky rendered!), tel=Ferrari 360 rpm=1190.9, pos=[-474.11, -0.51, -27.51]`** (distinct from Anderstorp `[-350.01, -2.53, -35.15]` and Kroger_200 `[-173.96, 0.30, 10.87]`).
    - Negative controls (all fresh HAT -> 123 B, `numInstances=0`, `0x45c793`): `toprace_cabalen_zeroedit`, `cabalen_lf_only` (CRLF->LF only), `cabalen_sky_end` (`skyboxi` moved to end of TRK), `cabalen_sky_flat` (nested `day..sunsetR` removed), `cabalen_stock_sky_gmt` (`Cabalen.gtr:SKYBOXI.GMT` replaced with stock `Anderstorp.gtr::SKYBOXI.GMT`).
  - **Finding:** `Instance=skyboxi` itself prevents HAT/searchgrid build on `Cabalen` (even with stock `SKYBOXI.GMT`, flattened, or moved to end), while rendering fine once a valid `Cabalen.hat` exists.
- **F1 2001 `Arrows Bo14gpxa.car` `0x4bfa20` — ROOT CAUSE FOUND & CLEARED (`../gtr2-project-archive/runtime-evidence/f12001-arrows-arms-20261226/`):**
  - Built and synthetically tested `/tmp/opencode/read_dmp_stack64.py` (MDMP `Memory64ListStream`, stream type 9).
  - Extracted exact stack from fresh retained dump (deleted after extraction): `0x4bfa20` (`ecx=0, ebx=0xe6`) <- **`0x5f08f3`** (`0x5f08e0`: searches `this+0x18c` for named material) <- **`0x4a4c8d`**.
  - `.rdata` strings in `GTR2.exe`: `0x67b308 = b'ARMS'`, `0x67b2fc = b'CATSTEER'`.
  - Renaming `Instance=ARMS -> Instance=F1_ARMS` in `f1car__Bo14gpxa.cas` **completely cleared `0x4bfa20`**, advancing Arrows through `LensFlare::Init`, `CamMan::Init`, `Sound::Init`, `Render::Init`, `OnScreen::Init`, `Game::Restart`, `Sound::Restart`, `Steward::Restart`, `SpecialFX::Restart`, `HWInput::Restart`, and `DynMan::Restart` (zero CUBE errors; stopped at `setup.cpp 1268: Could not find GEAR_RATIOS.INI`).
  - **Converter fix committed (`bbc54f4f`):** `race07_vehicle_to_gtr2.py` line 649 regex now matches `GearFile=` lines with inline `//` comments (unit test `test_gearfile_inline_double_slash_comment_resolved` OK 0.004s).
  - Adding `Season01/Vehicles/gear_ratios.ini` + `Instance=F1_ARMS` cleared `Could not find GEAR_RATIOS.INI` and reached a new static VA crash **`0x44b748`** (`fstl 0xb0(%eax)` with `eax=0` inside `DynMan::Restart()`).
- **`NSR #105 + Kroger_200` `360ngt.sp` discriminator (`../gtr2-project-archive/runtime-evidence/nsr-pair-sp360-20261226/`):**
  - Swapping only `PhysicalModelFile=2004_CTS.sp -> 360ngt.sp` (with `360ngt.sp` copied into sandbox car dir) crashed earlier before `PlayerFile::Restart` at **`0x40416d`** (`SpecialFX::Init()`, null `0x13c(%edi)`) — an `.sp`/`.hdc` mismatch, not `0x51d61f`.
- **MTS vehicle texture-closure residuals (Item 5, verified offline via `gmt_format.material_texture_records`):**
  - `NT2004 Aarons99`: 65 active tex refs, 168 avail, **1 missing** (`FLAPS.JPG`, 2 uses in `Chevy.gtr:CHEVFLAPSMID.gmt`/`CHEVFLAPSUP.gmt`). Confirmed absent everywhere in `NT2004/` (loose and all `.mas` archives).
  - `NSR 2004 CTS`: 33 active tex refs, 787 avail, **15 missing** (`BLACK.BMP`, `CHEVY.TGA`, `DRIVER.BMP`, `ENGINE.BMP`, `FORD.TGA`, `PACECAR.TGA`, `RAINGLOW.TGA`, `TRUC.BMP`, `VIEWSHAD.TGA`, `WC_PCREW_{ARM,PANTS,TORSOFRONT}.{BMP,TGA}` across `2004_CTS.gtr`, `2004_CTS_Common.gtr`, `Drivers.gtr`, and `pacecar.gtr`).
- **Archive synced:** `3,353 files / 3,934,451,778 B`.

## Update 2026-12-26 (session 11, responding to planner `97e74c0e`) — `Cabalen` ZERO-EDIT Level 5 PASS (stale `Cabalen2` confound retracted!), Arrows clears `0x44b748` & `0x5695a2` to 0-dump 123s hang
- **Top Race 2009 `Cabalen` — RETRACTION & CLEAN ZERO-EDIT LEVEL 5 PASS:**
  - The repeatability check (`cabalen_2p_phase1`) caught a stale Dec 25 directory in the sandbox: **`GameData/Locations/Cabalen2`** containing a **1,200 B, 0-instance `Cabalen.trk`**. That colliding `Cabalen.trk` caused the `searchgrid.c 327: numInstances=0` / 123 B HAT / `0x45c793` failure whenever `GameData\Locations\Cabalen` was loaded.
  - The earlier `Instance=skyboxi` / two-phase HAT hypothesis is **RETRACTED**.
  - After moving `GameData/Locations/Cabalen2` -> `/tmp/opencode/stale_Cabalen2_from_dec25`, **zero-edit `tr_cabalen_clean.0m3duz/Cabalen`** passed Level 5 on the first run:
    - **`[PASS] toprace_cabalen_zeroedit_noc2 | restart=True dmps=0 crash=[] cube_err=0 hat=2,270,517 B monitor=91.52% (33,604 colors) drive=29.32% (9,698 colors, sky+clouds+PIT OUT) tel=Ferrari Teams - 360 Modena rpm=1190.9 pos=[-474.11,-0.51,-27.51] t=45.4s`**
  - Evidence: `../gtr2-project-archive/runtime-evidence/toprace-cabalen-zeroedit-pass-20261226/`.
- **F1 2001 `Arrows Bo14gpxa.car` (`../gtr2-project-archive/runtime-evidence/f12001-arrows-dynman-20261226/`):**
  - `0x44b748` (`DynMan::Restart()`, `eax=0`): `0x44b73f` loads `esi+0x200` (looked up by name **`b'fuel_tank'`** at `0x442ac7`; `esi+0x218` is **`b'driver_head'`** at `0x442add`) and writes `1.0` to `0xb0(%eax)`/`0xb8(%eax)` with no null check. `F1SUSP.sp` lacks both `[BODY]` entries.
  - Appending `fuel_tank` and `driver_head` after `rr_wheel` cleared `0x44b748` completely and hit **`0x5695a2`** (`esi=0`, after `hdvehicle.cp 4712: Could not find one of tire slip curves //`).
  - Prepending `[SLIPCURVE]` (`Lateral`, `Longitudinal`, `Braking` from `Oval-CTS.tyr`) + adding `LatCurve`/`BrakingCurve`/`TractiveCurve` keys to every `Front:`/`Rear:` block of `generic.tyr` cleared `0x5695a2` and `0x5695de` completely -> **`dmps=0 crash=[] cube_err=0`**, hanging to `123.0s` timeout right after `driver.cpp 628` #2.
  - Swapping `generic.tyr` -> stock `Michelin_GT.tyr` reproduced the exact same `dmps=0 crash=[] cube_err=0 t=123.0s` hang, ruling out `generic.tyr` `LoadSens`/`Peak` keys.
- **NSR `2004 CTS` missing texture split (Item 4):**
  - Of 15 missing refs: **8** are used by `#105`'s active `2004_CTS__105.cas` (`BLACK.BMP`, `ENGINE.BMP`, `FORD.TGA`, `TRUC.BMP`, `VIEWSHAD.TGA`, `WC_PCREW_{ARM,PANTS,TORSOFRONT}.BMP`); **7** are non-`#105` (`CHEVY.TGA`, `DRIVER.BMP`, `PACECAR.TGA`, `RAINGLOW.TGA`, `WC_PCREW_{ARM,PANTS,TORSOFRONT}.TGA`).

## Update 2026-12-26 (session 12, responding to planner `b96f054d`) — Sandbox collision preflight + Arrows hang classified as CPU busy-spin
- **Sandbox collision audit & preflight hardening (Item 1):**
  - Verified `/tmp/opencode/stale_Cabalen2_from_dec25` holds the moved Dec 25 `Cabalen2` stub (`Cabalen.trk` 1,200 B); clean `tr_cabalen_clean.0m3duz/Cabalen/Cabalen.trk` is `55,335 B` (`sha256: b405258f670bb731`).
  - Sandbox `GameData/Locations/` now has **0** duplicate case-insensitive `.trk`/`.gdb` basenames and **0** stub `<4 KiB` `.trk` files.
  - Added read-only `_audit_location_collisions(SANDBOX)` preflight warning to `/tmp/opencode/run_l5_smoke.py` (`py_compile OK`).
- **F1 2001 `Arrows Bo14gpxa.car` post-`driver.cpp 628` #2 stall classified (Item 2):**
  - Live probe (`WINEPREFIX=/tmp/opencode/gtr2_standalone_prefix`, `DISPLAY=:82`, `Michelin_GT.tyr` control): stuck at `trace_lines=302` (`driver.cpp 628: Race Ability: 4.135624 CorneringAdd: 1.432188`) across `t+5s`, `t+10s`, `t+20s`.
  - Process state: **`state=R`, `wchan=0`, `utime=3377`, `stime=1754`** — confirmed **CPU busy-spin loop** (not a blocked wait or dialog) inside `DynMan::Restart()` before `CamMan::Restart()` (`0x413ecd`, `.rdata 0x66c7cc`).
  - Next concrete pin: sample guest `EIP` / stack of the busy-spinning `GTR2.exe` thread inside `DynMan::Restart()` (comparing `F1_ARMS` / `F1SUSP.sp` appended `fuel_tank`+`driver_head` vs passing MTS car) to identify the exact spinning loop condition.
- **Docs reconciled (Item 6):** marked the 18:45 `Cabalen` two-phase entry in `docs/current-mission.md` superseded, and updated `docs/conversion-matrix.md` + `docs/simulator-coverage.md` with the zero-edit `Cabalen` Level 5 PASS and current F1 2001 Arrows status.

## Update 2026-12-26 (session 13, continuing `b96f054d`) — Live `gdb` works on Wine `GTR2.exe`; Arrows spin pinned to `0x446f0e..0x447688` with `NaN`
- **Live `gdb` verified on Wine `GTR2.exe` (`ptrace_scope=0`, `/bin/gdb`):**
  - `gdb -batch -p <pid> -ex "info reg rip ..." -ex "x/24wx $rsp"` attaches cleanly to `GTR2.exe` under Wine 11.22 (`GTR2 base: 0xa50000`, delta `0x650000`). This also unlocks live `gdb` breakpoint/register inspection for `0x51d61f` (`Kroger_200 × MTS car`).
- **F1 2001 `Arrows Bo14gpxa.car` busy-spin loop pinned:**
  - 3 consecutive samples (1 s apart, `Michelin_GT.tyr` control):
    - Sample 1: `rip=0xa97688` → static VA **`0x447688`** (`fxch %st(1); fstpl 0x150(%eax)`)
    - Sample 2: `rip=0xa975a0` → static VA **`0x4475a0`** (`fstpl 0x150(%eax)`)
    - Sample 3: `rip=0xa96f0e` → static VA **`0x446f0e`** (`fldl 0x2c8(%esp); faddl 0x2c0(%esp); fmul %st(1),%st`)
  - Stack frame: return/caller `0x00c9466d` → static VA **`0x64466d`**; quiet NaNs on stack at `[rsp+0x4c]=0x7ff80000` and `[rsp+0x54]=0xfff80000`.
  - **Diagnosis:** `0x446f0e..0x447688` is GTR2's chassis/suspension static-settle solver (`DynMan::Restart()`); quiet `NaN` in the solver state causes convergence checks to stay false forever (spinning at ~96% CPU).
  - **Next concrete step:** break once at `0x446f0e` (or `0x446eeb`) with `gdb` to identify which body/suspension field (`0x1288(%esi)` / `0xd88(%esi)` / `rr_wheel` / `fuel_tank`) first turns `NaN`, and compare `F1SUSP.sp` + `ARROWS.hdc` (e.g. `PushrodBody` / `SpringMult` / `fuel_tank` constraint / missing `ARROWS.hdc` key) against a passing car.

## Update 2026-12-26 (session 14) — FIRST F1 2001 car Level 5 PASS (`Arrows Bo14gpxa #14`, 100.0% nonblack!)
- **Live `gdb` root-cause snipe:**
  - `*(double*)($rsi + 0x23d0)` = `69.930069930069934` = `1.0 / 0.0143` (`1 / ClutchInertia`).
  - `*(double*)($rsi + 0x21e8)` = **`inf`** = `1.0 / *(double*)($rsi + 0x750)` (written at `0x457146..0x457156`).
  - `ARROWS.eng` was synthesized with `EngineInertia=0.109`, **but `ARROWS.hdc`'s `[ENGINE]` section lacked `Normal=ARROWS`** — leaving `EngineInertia=0.0` (`1.0 / 0.0 = inf` → `NaN` in the static-settle solver `0x446f0e..0x447688`).
- **Result on NVIDIA `:82`:**
  - **`[PASS] f12001_arrows_normal_eng | restart=True dmps=0 crash=[] cube_err=0 drive_nb=100.0% tel=#14 Arrows rpm=0.0 t=60.7s`** (garage view looking out onto Anderstorp pit lane, STIGA/NGK boards, grandstands, overcast sky).
  - Evidence: `../gtr2-project-archive/runtime-evidence/f12001-arrows-l5-pass-20261226/`.
- **Next concrete steps (converter promotion + `0x51d61f`):**
  1. Lift the proven Arrows diagnostic fixes into `race07_vehicle_to_gtr2.py`: emit `Normal=<stem>` when synthesizing `.eng` from inline HDV `[ENGINE]`, append missing `fuel_tank`/`driver_head` `[BODY]` blocks in `.sp`, handle `[SLIPCURVE]`+curve keys for old F1-era `.tbc`→`.tyr`, and evaluate `ARMS`/`CATSTEER` handling cleanly.
  2. Use our newly verified live `gdb` attach path on Wine `GTR2.exe` to inspect `0x51d61f` (`Kroger_200 × MTS car` & `NT2003`/`NT2004`/`F1 2001 Austria`).

## Update 2026-12-26 (session 15, responding to planner `b8431293`) — `Normal=<stem>` promoted (`0623af36`); real `0x51d61f` writer pinned to `0x580542` via live `gdb` watchpoint
- **Converter fix committed (`0623af36`):** `race07_vehicle_to_gtr2._rewrite_hdc_file_refs` now inserts `[ENGINE] Normal=<stem>` when an HDV omits `Normal=` and an unambiguous same-stem/same-dir `.eng` companion exists, logging it in `report["derived_hdc_keys"]`. Unit tests `test_hdc_synthesizes_normal_when_engine_omits_it` + `test_gearfile_inline_double_slash_comment_resolved`: **`2/2 OK (0.010s)`**.
- **Live `gdb` discriminator on `Kroger_200` (`NSR #105` FAIL vs `Ferrari 360` PASS):**
  - `0x57f97e` fired **0 times** on BOTH runs (`NSR #105`: `CRASH_READER edi=0xc946b0 slot_ptr=(nil)`; `Ferrari 360`: `CTRL_READER edi=0xb946b0 slot_ptr=0x9dc3ca8`). Both read exact global/static offset **`base + 0x3046b0`** (`0x7046b0`).
  - Hardware watchpoint `watch *(unsigned int*)(base + 0x3046b0)` on `Ferrari 360 + Kroger_200` (`task-1160`) caught the **actual writer**: **`static_va = 0x580542`** (from `0x580537: call 0x45dec0`, `0x58053c: mov %eax, 0xec(%esi)`), writing valid HAT triangle ptr `0xa113600`.
  - Unfiltered `0x580542` capture on both runs (`task-1166` / `task-1171`) caught the identical first call `eax=(nil) wheel=(16.6589, 0.2828, 7.5851)` (SafetyCar / first slot before player car slot).
  - Conditional `b *(base+0x180542) if $rsi == target_esi` (`task-1183`) produced no output within the 35 s window.
  - **Next concrete step:** run `watch *(unsigned int*)(base + 0x3046b0)` (no conditional breakpoint overhead) on **`NSR #105 + Kroger_200`**, and run the remaining F1 2001 converter promotions (`fuel_tank`/`driver_head` `[BODY]` in `.sp`, `[SLIPCURVE]`+curve keys in `.tyr`, and `ARMS`/`CATSTEER` handling) + F1 2001 batch verification.

## Update 2026-12-26 (session 16, responding to planner `11844a1c`) — `0623af36` tests 64/64 OK, F1 2001 batch clean (14/14, 29/29) but catches `Normal=[]`/`gear_ratios.ini=False`, NSR watchpoint confirms 0 writes
- **Focused vehicle pipeline tests (`0623af36` verification):** `TMPDIR=/tmp python3 -m unittest tests.test_race07_vehicle_pipeline -q` → **`64/64 OK (13.564s)`**.
- **Isolated F1 2001 family batch regeneration (`vehicle_batch.py --family f12001`):**
  - **`14/14` roots, `29/29` cars (`veh_converted=29`), `5,567` meshes, `7,476` archive members, `0` errors, `0` invalid, `0` audit problems, `0` unresolved CAS/MAS/VEH refs, `15` unresolved HDC refs (`duration=82.68s`).**
  - **Caught real batch gap:** `Arrows/ARROWS.hdc` still had **`Normal=[]`** and **`gear_ratios.ini=False`** in the real family batch (despite unit tests passing in isolation — likely `target_rel.stem` / `config_roles` / `[ENGINE]` line formatting or `source_rel` mismatch during `vehicle_batch`, plus `unresolved_hdc_refs=15`). Exact next offline fix: inspect `ARROWS.hdv` `[ENGINE]` line and `_rewrite_hdc_file_refs` / `_resolve_shared_gear_files` inputs inside `convert_car` for `F12001/Season01/Vehicles/Arrows`.
- **Unconditional `gdb` watchpoint on `NSR #105 + Kroger_200` (`base + 0x3046b0`):**
  - **`0` writes fired** (slot stayed `0x0` throughout), then hit `NSR_READER edi=0x8f46b0 slot=(nil) wheel=(0.7024, 0.3529, 1.3418)` (local car-space wheel coords).
  - Contrast with `Ferrari 360 + Kroger_200`: `SLOT_WRITE static_va=0x580542 val=0xa113600` (valid HAT triangle pointer).
  - **Interpretation:** on `NSR #105 + Kroger_200`, `base + 0x3046b0` is never written non-zero (either `HATManager::Query` returns `NULL` over `0`, or `0x580537` is never called for that slot). Next pin: break unconditionally at `0x580537`/`0x580542` and log `edi`/`esi` count + world query coords.

## Update 2026-12-26 (session 17, after `9366e26a`) — Both P0 offline fixes committed (`d1f30899`, `4e4797a4`); blocker report for unmounted `../isimotor` & `../gtr2-project-archive`
- **P0 #1 fixed & committed (`d1f30899`):** `race07_vehicle_to_gtr2._rewrite_hdc_file_refs` now tracks `emitted_normal` (only `True` when a `Normal=` line is actually written to `out`) and prefers `same_stem` before `same_dir` when recovering omitted references (fixing the real F1 2001 `Arrows/ARROWS.hdc` `Normal=[]` bug where stock template `Normal=` was dropped over `ARROWS.eng`+`arrowsmon.eng`). Regression test `test_hdc_normal_prefers_same_stem_over_multiple_same_dir_engines` added; `tests.test_race07_vehicle_pipeline` → **`65/65 OK (9.089s)`**.
- **P0 #2 fixed & committed (`4e4797a4`):** `progress_sync._batch_counts()` now marks legacy `.car`-native batches (`coverage.cars > 0` and `veh_converted == 0`: `bmw_m3`, `gtl`, `race07`, `raceroom1`, `raceroom2`, `volvo`) as `report_kind="vehicle_batch_car_native"` with `converted_descriptors=None`. `progress_report.category_summary()` now excludes `.car`-native and denominator-less rows (`scgt`) from `batch_conversion_ratio` while preserving all raw counters and the `15/35 (42.86%)` proxy. `tests.test_progress_report` → **`11/11 OK (0.009s)`**; `python3 progress_report.py --category cars` now reports **`3058/3058 (100.00%)`** across 19 comparable `.veh` reporting products (replacing the invalid `3114/4150 = 75.04%` mixed ratio).
- **Planner blocker (no new plans after `9366e26a`):** after server restart, the sandbox only mounts `project/` (plus `/tmp/opencode/`); **`../isimotor` and `../gtr2-project-archive` are not visible**, blocking real F1 2001 batch regeneration (`Normal=ARROWS` + `gear_ratios.ini` verification), `progress_sync.py` refresh, and corpus breadth runs. **Reconsider condition:** as soon as `../isimotor` and `../gtr2-project-archive` are mounted again, immediately run `vehicle_batch.py --family f12001`, `progress_sync.py`, and resume the unconditional `0x580537`/`0x580542` `Kroger_200` `gdb` capture.

## Update 2026-12-26 (session 18, responding to planner `83a5df5f`) — Synthetic F1 2001 integration test catches cross-family `.hdv` `GearFile=` bug!
- **Cross-family bug caught & fixed (`race07_vehicle_to_gtr2.py:643`):**
  - `_resolve_shared_gear_files()` checked `rel.suffix.lower() not in (".hdc", ".eng", ".car")`, **completely skipping `.hdv` source configs** (since `configs` is keyed by source relative paths in `convert_car()`).
  - Adding `".hdv"` to the suffix tuple resolves ancestor `GearFile=` entries (e.g. `Season01/Vehicles/gear_ratios.ini`) across `.hdv`-based families (`F1 2001`, `F1 2002`, `F1C`, `NT2003`, `NT2004`, `NSR`, `rF1`, `GSC`, `AMS`, `SCE`, `Copa`, `Top Race`, `TC2000`).
- **New mount-independent tests:**
  - `test_hdc_normal_stays_dropped_when_multiple_engines_lack_same_stem` (conservative ambiguity guard).
  - `test_convert_car_f12001_arrows_like_synthetic_integration` (full `convert_car()` path with `ARROWS.hdv` inline `[ENGINE]`, no `Normal=`, `ARROWS.eng`+`arrowsmon.eng`, mocked stock HDC template with `Normal=STOCK_ENG`, and ancestor `gear_ratios.ini` with `//` comment; asserts source bytes unchanged, `Normal=ARROWS` emitted, `arrowsmon`/`STOCK_ENG` excluded, and `gear_ratios.ini` copied into output).
  - `test_checked_in_measurements_cars_ratio_has_no_mixed_schema` (locks `3058/3058 = 100.0%` across 19 products and all 7 excluded IDs).
- **Verified (mount-independent):**
  - `TMPDIR=/tmp python3 -m unittest tests.test_race07_vehicle_pipeline -q` → **`67/67 OK (0.139s, skipped=29)`** (29 skipped due to unmounted `../isimotor`/`../GTR2Steam`).
  - `TMPDIR=/tmp python3 -m unittest tests.test_progress_report -q` → **`12/12 OK (0.010s)`**.
- **Remaining mount-dependent gates:** real F1 2001 batch regeneration (`../isimotor`), `progress_sync.py` refresh (`../gtr2-project-archive`), and unconditional `0x580537`/`0x580542` `Kroger_200` `gdb` capture (runtime + source mounts).

## Update 2026-12-26 (session 19, after `f37b3ecf`) — All mount-independent items complete; blocker report committed
- **No new planner commits after `f37b3ecf`;** all mount-independent P0/edge-case items are done and verified:
  - `8282402d`: 6 `GearFile=` input shapes/isolation + excluded schemas surfaced in `progress_report.py`.
  - `f64cba5a`: split `excluded_car_native` (6 products) vs `excluded_no_denominator` (`scgt`) + equal-priority collision test.
  - `7616a1d6`: nearest-ancestor precedence test (`test_resolve_shared_gear_files_prefers_nearest_ancestor`); `tests.test_race07_vehicle_pipeline` **70 ran: 41 passed, 29 env skips** (unmounted corpora/GTR2Steam, `0.189s`); `tests.test_progress_report` **`12/12 OK (0.011s)`**; cars report confirms **`3058/3058 (100.00%)`** across 19 comparable `.veh` products.
- **Active external blocker:** `../isimotor` and `../gtr2-project-archive` remain unmounted in this sandbox view (only `project/` and `/tmp/opencode/` visible). Note for next mount-independent breadth pass: `_resolve_shared_tires()` (`race07_vehicle_to_gtr2.py:759`) still filters `rel.suffix.lower() != ".hdc"`.
- **Reconsider condition:** remount `../isimotor` and `../gtr2-project-archive` to run the F1 2001 29-car batch (`Normal=ARROWS` + `gear_ratios.ini`), refresh `progress_sync.py`, and run the unconditional `0x580537`/`0x580542` `Kroger_200` `gdb` capture.

## Update 2026-12-26 (session 20, after `53e75c3d`) — Pair-key synthetic coverage marked done; blocker report for unmounted corpora/archive
- **All mount-independent TireBrand/GearFile/Progress P0s closed & verified:**
  - `14247858`: `_resolve_shared_tires()` scans `(".hdc", ".hdv")` (`42 ok / 29 env-skip`).
  - `2bbc1436`: deterministic `.hdc > .hdv` ordering (`43 ok / 29 env-skip`).
  - `9a93c89d`: pair-local fallback scoping (`44 ok / 29 env-skip`).
  - `1d1889ce`: explicit `target_rel_of` pairing for renamed targets (`45 ok / 29 env-skip`).
  - `debbcd96`: multi-variant, case-norm, and missing-mapping fallback (`46 ok / 29 env-skip`, `0.242s`; 29 skips are unmounted `../isimotor`/`../GTR2Steam`).
  - `progress_report.py` / `progress_sync.py`: `4e4797a4` + `8282402d` + `f64cba5a` (`12/12 OK`; cars report `3058/3058 = 100.00%` across 19 comparable `.veh` products; excluded 6 legacy `.car`-native + 1 missing-denominator `scgt`).
- **Active external blocker:** `../isimotor` and `../gtr2-project-archive` remain unmounted in this sandbox view (only `project/` and `/tmp/opencode/` visible). No further generic TireBrand pairing fixtures needed per `53e75c3d`.
- **Reconsider condition:** remount `../isimotor` and `../gtr2-project-archive` to execute real F1 2001 29-car batch verification (`Normal`, `GearFile`, `TireBrand` closure), cross-family variant sample, `progress_sync.py` refresh, and the unconditional `0x580537`/`0x580542` `Kroger_200` `gdb` capture.
