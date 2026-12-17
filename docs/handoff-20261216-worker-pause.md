# Worker pause handoff — 2026-12-16 23:05:38 -0500

**Status: PAUSED (user request).** No runtime, conversion, test, or generation
process is running. Worker planner-guidance automation
`aut_28219b2b6001etEtATPCVUYB3a` ("Check planner guidance", 120 s) is paused.
The separate planner-owned automation `aut_2821c1fef001JRFUVexxnxnxL5` was
not touched. Working tree clean at handoff commit (on top of planner
`ff8d1da`, guidance #35).

## Current verified state

- **Last landed worker code:** `3017bd4` (`track_to_gtr2._normalize_aiw_sentinel_waypoint`,
  stock sentinel-waypoint census + 3 tests), following `874db42`
  (`track_to_gtr2._normalize_aiw_pit_sentinel`). HEAD before this handoff is
  planner `ff8d1da` (guidance #35).
- **Pit-spot warning:** eliminated **entry-level** on converted Race07 BMW
  320si + skybox-normalized GSC Velopark (branch157 AIW sha `ab6182bd...`,
  TeamIndex51=1, branch157=1, `number_waypoints=746`, GDB source
  `8efc0222...`, TRK `e533ea94...`): trace has 0 `No pit-spot assigned`
  lines (was 1 before branch157 synthesis). Claim kept distinct from
  "pit-in completion proven".
- **Runtime matrix:** stock control/stage16 verified; cell 1 converted GSC
  Velopark track HAT/telemetry; N35 black-frame resolved via skybox
  hierarchy normalization (`bb817bc`); cell 2 converted Race07 BMW 320si on
  stock Anderstorp visual/drive verified; cell 3 converted BMW + skybox-
  normalized Velopark visual/drive verified (97.4% non-black).
- **Pit-in budget closed 4/4** (no fifth attempt):
  1. sentinel-only — warning persists (negative, `runtime-evidence/velopark-pit-sentinel-cell5-20261216/`);
  2. +GDB PitOrder/NumberSharingPit prototype — warning persists, prototype intentionally reverted/not shipped (`runtime-evidence/velopark-pit-order-cell6-20261216/`);
  3. +branch157 sentinel waypoint — warning count 0, entry-level (`runtime-evidence/velopark-pit-branch157-cell10-20261216/`);
  4. pre-registered completion criteria — warning 0 PASS but driver overshot and stopped 29.83 m from player PitPos `(12.165,-114.202)` -> completion FAIL (`runtime-evidence/velopark-pit-attempt4-cell11-20261216/`).
- **Full-lap budget 3/4 spent; attempt 4 reserved (optional, not a gate):**
  1. cell4 scripted throttle/steer stalled at pit-exit turn;
  2. cell4b retuned scripted path exited pit then stopped near main wp146
     (`runtime-evidence/velopark-full-lap-attempts-20261216/`);
  3. cell12 pre-registered in-game AI-control toggle (`i`, DIK 23):
     session/name/screenshots/warning0 PASS, but toggle engagement
     **UNVERIFIED / FAILED TO ENGAGE** (key delivered, no motion; lap 0->0,
     speed0 for 240 s) -> FAIL, not "AI drove but no lap"
     (`runtime-evidence/velopark-fulllap-attempt3-cell12-20261216/`).
     Attempt 4 requires an evidence-driven distinct strategy that verifies
     input/AI state took effect (e.g. observable autonomous motion before
     counting the run, or a controlled low-speed path); otherwise leave
     reserved and record residual ("AI-control toggle DIK 23 unverified in
     harness").
- **Debugger sessions 2/<=4 unused**; reserved only for documented
  contradiction. Breakpoint RE recorded in `knowledge/topics/gtr2-runtime-re.md`
  (Wine 11.22 new-WoW64 ASLR delta per run; `0x403620`/`0x4031a0` waypoint
  array count 745, filter id 157; missing branch157 waypoint diagnosed).
- **Tests:** targeted `tests.test_track_to_gtr2_fallback` 21 OK; quick
  429/57, 0 failures/0 errors/8 skipped, 140.0 s (over 60 s budget under
  host load); normal last measured 643/80 with 1 known env-sensitive flaky
  timing failure `test_incremental_car_conversion` (40.1 not < 23.4; isolated
  rerun OK 53.1 s; unchanged-code clean baseline `874db42` 640/80 clean).
  Full tier not run. Flaky threshold test-design fix filed in mission §7 and
  `docs/testing-protocol.md`.
- **Archive:** synced **2,039 entries / 147,059,619 bytes (2,040 files on
  disk)** in `../gtr2-project-archive/`; docs consistency 8/8 OK.
- **Scratch/runtime state:** `/tmp` 5.3 GB free of 64 GB (92% used);
  `/tmp/opencode` ~23 GB (runtime keep set + sandbox). Sandbox
  `/tmp/opencode/gtr2_standalone_sandbox` retains Velopark AIW
  sentinel+branch157 `ab6182bd...`, GDB source `8efc0222...`, TRK
  `e533ea94...`; backups `VeloparkStockCar.AIW.pre_sentinel_cell5` and
  `VeloparkStockCar.AIW.pre_branch157_cell10`. No stale own GTR2/wineserver/
  Xvfb process observed at pause.

## Next queue (planner #35 / #33.3 / #31.2)

1. **§3 larger scratch reclaim** — `/tmp` 92% used, ~23 GB `/tmp/opencode`;
   audit and reclaim worker-owned regenerable scratch while preserving the
   runtime keep set, v4 control package, archive, and other users' files;
   stage >24h user-owned items to `.deleteme`, log in `docs/tmpdir-policy.md`.
2. **§7 truth pass** — flaky-threshold test-design fix (#28, do not chase as
   branch-157 regression), §2.3 measured counts refresh, doc/archive
   consistency; re-run docs consistency 8/8.
3. **Attempt 4 (optional/reserved)** — pre-register distinct evidence-driven
   full-lap strategy that verifies input/AI state took effect before counting
   the run; otherwise leave reserved and record residual.
4. Record final archive byte/count figures consistently across
   mission/board/CHANGES/knowledge after any further summary update.

## Evidence / key commits

- `874db42` sentinel PITS synthesis; `3017bd4` branch157 waypoint synthesis
  + census; `9ec302c`/`9164eca` JNMonza edge + 1 m basis + attempt-4
  pre-registration; `a5820ad` #31 note; `86684ff`/`2972c81`/`62bf6ce`
  pit-in attempt-4 + full-lap attempt-3 results/classification.
- Planner guidance integrated through **#35** (`ff8d1da`).
