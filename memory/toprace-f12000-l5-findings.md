# Top Race 2009 & F1 2000 Level 5 smoke findings (2026-12-25)

## Top Race 2009 car
- Result: FAIL (minidump, no PlayerFile::Restart)
- Crash: random address outside GTR2.exe (0xcc0bdd72 / 0xe6f77951) — likely corrupted function pointer
- Trace: "Could not find .HDC" × many, then crash after Options::Setup
- Car path: TRV6_2009/TRV6_2009/EQUIPOS/Mercedes/Altuna.car
- .hdc exists at TRV6_2009/trv6_09.hdc (one level above EQUIPOS/)
- Hypothesis: .hdc path resolution or Wine-specific issue; needs more investigation

## Top Race 2009 track
- Result: FAIL (CUBE error, 0 minidumps)
- Error: "Error loading global material ROAD_v2"
- ROAD_v2 is in X marker GMTs (XFINISH, XPITIN, XPITOUT, XSECTOR1, XSECTOR2) at end of .gtr
- TC2000 uses identical ROAD_v2 material and X markers but passes
- Minimal track with only X markers also fails (ROAD_v2 global material error)
- Renaming material to any name still fails ("Error loading global material <name>")
- Removing X marker instances from TRK → PASS (90.07% nonblack, 0 cube errors)
- Hypothesis: X marker GMTs trigger a GTR2 code path that treats the first material as global; needs converter fix to exclude X markers from TRK or rename material differently
- Material flags: ROAD_v2 has 03 00 90 68 (vs working materials 03 08 90 68); flag byte difference didn't help when tested

## F1 2000 track+car
- Result: FAIL (minidump 0x6259f0 + CUBE error)
- CUBE: "Error loading global material WC_DRIVER_ARMS" (in vehicle scene tmpvehicle.scn)
- WC_DRIVER_ARMS is an MTS source material name; GTR2 treats it as global
- Same class of issue as Top Race ROAD_v2 (source material name triggers global lookup)
- Needs MTS material name normalization in converter

## Wave 2 conversion issues
- f12001 car: rc=1 (needs investigation)
- nsr car: rc=1 (needs investigation)
- f1c track: 0 trks (rar_track_to_gtr2 issue)
- nt2004 track: rc=1 (needs investigation)

## Quick test status
- 596 tests, 0 failures, 0 errors, 1 skipped (251.6s)
- gsc_stage_compat.py change committed (L2DIFFUSET0XT1XT2 added to proven stages)

## NT2003 Atlanta track+car (2026-12-25) — Level 5 smoke FAIL
- Track package: wave2/tracks/nt2003_Atlanta (Atlanta.trk, 0 minidumps on track alone not separately tested).
- Car first attempt: FAIL, car dir copied alone -> no chevy.cas/.gtr in sandbox ("Error opening MAS file G18G.GTR"). Harness-side install error, not converter: car package is split (`Chevy/ACDelco2/*.car` + shared `Chevy/chevy.cas`, `chevy_src.gtr`, `cdb.gtr`, ...). Install the whole `Chevy/` tree.
- Car second attempt (whole Chevy tree installed as GameData/Teams/Chevy_NT): FAIL, minidump 0x590d5, `CUBE error loading scene file UserData\tmpvehicle.scn: Error loading global material UNIVERSAL`.
- Material `UNIVERSAL` (chevy_src.gtr TLFA.gmt and ~10 other car GMTs: CPITFMID, CPITFUP, DEBRIS01-05, FLAPSMID, FLAPSUP): stages [L0NOLIGHTING, L1USEVERTEXONLY, L2BUMPSPECMAPT0]; 0 stock GTR2 team GMTs use this name. Same error class as Top Race ROAD_v2 and F1 2000 WC_DRIVER_ARMS (source material names GTR2 cannot resolve as globals).
- Unresolved: renaming Top Race ROAD_v2 did not fix (the rename error just moved). TC2000 passes with the identical ROAD_v2 X-marker material, so the trigger is not the name alone. Next work unit: determine the global-material lookup rule (producer/consumer RE of the "Error loading global material" path, or compare a passing stock car's material table) before any converter change.
- Not yet tested: nt2003 track alone (car blocked the smoke). Track-only run is the next single-variable step.

## NT2003 Atlanta track-only (2026-12-25, stock GTR1 Ferrari 360 car) — FAIL
- Pre-registered pass: PlayerFile::Restart, 0 minidumps, 0 CUBE errors, drive non-black >10%, live telemetry.
- Run 1 (package as built): PlayerFile::Restart reached, then minidump static 0x51d61f (monitor-slot null deref, same signature as Formula Truck FT-R2). 0 CUBE errors. HAT built (Atlanta.hat 78,804 B). Result FAIL.
- Source AIW has GarPos=(team,0,0,0) for all 47 teams (45 zero placeholders); PitPos team0 = (-245.36,0,152.81). Team-0 spawn sits at the origin, not on the HAT. track_to_gtr2._project_garpos_to_hat_floor_in_package returns None and changes nothing on zero placeholders; audit_garpos_hat_floors reports clean because it skips them. The audit's "clean" does not cover this case.
- Run 2 (single variable: team0 GarPos -> PitPos x/z, y=0, sandbox copy only): same crash 0x51d61f, minidump, FAIL. GarPos-origin hypothesis REJECTED for NT2003 Atlanta.
- Open: root cause of the 0x51d61f monitor-slot null is still not identified. Remaining candidates: wheel HAT coverage at the spawn (HAT floor exists only 1,694 upward triangles), TDF prefixes on the single HATTarget mesh, or engine population gap. Next single variable: check whether the spawn point lies under any HATTarget triangle (HAT query at PitPos), not further GarPos edits.

## NT2003 spawn HAT query (2026-12-25, offline) — spawn-floor hypothesis REJECTED
- `track_to_gtr2._query_hat_floor_hits` at origin (0,0,0): 0 hits. At team0 PitPos (-245.36,0,152.81): 1 hit, `ROADC` (TDF-valid, `atlanta_physics_trk.gmt`).
- 289/289 grid samples within ±2 m of PitPos0 are TDF-valid HAT floor; all four wheel corners (offsets from HDC: front track 1.739, rear 1.617, wheelbase 2.6) are covered at all 8 headings.
- Conclusion: HAT coverage at the spawn point is complete, so the 0x51d61f monitor-slot null is NOT a missing-floor problem on this track. Next variable must be car/content or engine-state, not spawn HAT.
