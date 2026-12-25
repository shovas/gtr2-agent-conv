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
