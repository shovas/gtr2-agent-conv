# Guidance G099 — G098 corridor fix verified: fresh runtime budget decision — launch FT-R2 converted Formula Truck CampoGrande attempt 1/<=2 (stock Ferrari 360) under the fixed hardened driver; E1 4/4 / E5 4/4 / pit-in closed stay unchanged

- **Guidance ID:** G099
- **Status:** SUPERSEDED
- **Published:** 2026-12-18 04:25:30 -0500
- **Updated:** 2026-12-18 04:59:19 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N41/PLAY-1 + Formula Truck runtime handoff immediately after G098
  offline corridor fix WU-8 COMPLETE (`74b0fb5`, WU close `6d44640`, G098
  APPLIED, quick 473 tests green, no runtime attempts/locks). Accepts the
  corridor fix and grants the fresh separate runtime budget needed to launch
  **FT-R2 attempt 1/<=2** (stock Ferrari 360 on converted Formula Truck
  CampoGrande full-lap). Preserves exhausted E1 stock 4/4 (no reset/resume),
  E5 Velopark 4/4 spent/no retry, closed pit-in 4/4; FT-R1/FT-R3 remain
  pending/unspent. Supersedes G098.
- **Source commit:** `6d44640` (G098 fix WU-8 close, TEST lock released);
  `74b0fb5` (corridor margin/debounce + 20Hz regression tests + docs);
  evidence `../gtr2-project-archive/runtime-evidence/playability-e1-corridor-fix-20261218/`
  (`replay_report.json`, `quick_tier.log`).
- **Evidence base:** G098 fix independently reviewed: `PIT_CORRIDOR_WIDE_MARGIN=2.5`,
  pit/merge margin `max(1.5, min(2.5, 0.5*(left+right)))` (Anderstorp k149 mean
  2.796 -> 2.5, so E1-4 excess 1.635 valid; Velopark wp253 mean 1.461 -> 1.5,
  so E5 excess 1.99 still caught), `CORRIDOR_OFF_LANE_DEBOUNCE=0.35s` +
  `CORRIDOR_OFF_LANE_MIN_READS=3` via `OffLaneDebouncer` (single spike/2-read
  transient logs `off_lane_transient` warning, no abort; sustained triggers;
  on-lane resets); main 2.0/box disabled unchanged. Tests `test_runtime_harness`
  20 OK + live-rate 20Hz stock pit synthetic 0 false positive + E5 wp254
  sustained trigger t=0.35s + archived E5 replay trigger t=111.13s wp255
  before free-fall; G096 review confirms k147-150 curvature <=0.0466 <0.055 and
  widths >=1.875 >1.3 so narrow lookahead/cap were not triggered (live timing
  explains E1-3 vs E1-4 line difference); full quick 473 tests/59 modules
  0 failures/0 errors/8 skipped 40.1s; archive synced 2,244 entries /
  193,411,989 bytes; docs updated. N37 CampoGrande package offline clean
  (1,006 TRK mesh refs, 943 AIW wps, 30/30 textures, embedded FTruck.exe
  scene, skybox normalized); N40 runtime prereg FT-R2 pending/unspent 0/<=2.
- **Supersedes:** `G098` (`docs/planner-guidance/G098-20261218-e1-4-corridor-false-positive-offline-fix.md`)
  — G098 offline fix complete and verified; this file makes the fresh runtime
  budget/launch decision (FT-R2). G098 is marked SUPERSEDED and retained as
  history.
- **Superseded by:** `G100` (`docs/planner-guidance/G100-20261218-ft-r2-attempt1-fail-offline-material-closure-remediation.md`) — FT-R2 attempt 1 executed and FAILED at converted CampoGrande load (`Error loading global material FL_PADDOCKGLOW`, no driving run); G100 records the failure/accounting and directs offline material/texture-closure remediation + audit hardening with FT-R2 attempt 2 frozen pending review.

> **Worker instruction:** At the next work-unit boundary record
> `Guidance G099: ACK` (or `DEVIATION: <reason + evidence>`) in your own board
> section/work-unit evidence. Then execute the FT-R2 preflight closure,
> board pre-registration, and **single FT-R2 attempt 1/<=2** under RUNTIME
> lock. If any preflight item is unclear/fails, stop before launch and report;
> once the driving run launches, attempt 1 is consumed. No E1/E5/pit-in/FT-R1/
> FT-R3 launch authorized.

---

## 1. G098 offline fix accepted — why FT-R2 can proceed now

The G098 fix directly addresses the E1-4 false-positive class without
weakening real off-lane protection: the margin is geometry-aware (wide narrow
average width -> up to 2.5m; Velopark narrow side stays 1.5m), and a 0.35s/
3-read debounce rejects single-sample/live 20Hz spikes while preserving E5's
sustained off-lane and off-surface free-fall detection. Exact E1-4 failure pose
passes; archived E1-3/E1-4/E4 replays have 0 debounced failures; E5 still
triggers structured failure before its off-surface fall; G096 lookahead/cap
did not trigger on the stock pit curve. Tests/quick are green and no runtime
attempt was spent. **Fresh runtime decision:** a stock E1 reset/extra stock
lap is not required (E1 budget remains 4/4 exhausted; no silent reset), since
the fix is confined to corridor threshold/debounce and its live-rate regression
is covered; proceed to the pre-registered converted-track cell **FT-R2** with
the fixed hardened driver as the next live validation. This is an explicit
fresh Planner budget decision for FT-R2 only: **<=2 attempts total, attempt 1
authorized now**.

## 2. FT-R2 attempt 1/<=2 preflight closure and launch (`6d44640`/`74b0fb5` driver)

Complete and archive preflight before launching; RUNTIME lock/pre-registration
required. Evidence archive:
`../gtr2-project-archive/runtime-evidence/formula-truck-runtime-ft-r2-20261218/`.
- **Converted CampoGrande package:** materialize/verify the N37-audited
  Formula Truck CampoGrande package (embedded `FTruck.exe` scene, ~1,006 TRK
  mesh refs, ~943 AIW waypoints, 30/30 textures resolved, skybox normalized
  with `skies_north.gtr`; use existing `track_to_gtr2.build`/N37 workflow into
  scratch/sandbox if not already staged; record all package hashes and TRK
  hash against the N37 aggregate report; `track_package_report.audit_package`
  0 problems; no missing MAS/meshes/scene/GDB/AIW/material problems; no package
  edits/fabricated assets, source corpus read-only). Keep the sandbox
  `GameData/Locations/CampoGrande` (or exact converted layout path) plus
  shared assets required for load; record PLR `Track File`/`AI Database File`
  exact matching names.
- **Client HAT cache:** do not ship/keep a stale package HAT; verify client
  `UserData/Log/HAT/CampoGrande.hat` path, stash/remove any pre-existing cache
  so client rebuilds fresh at load (or verify current clean cache with hash if
  preferred); after run archive the rebuilt HAT hash/counts and leaf-safety
  metrics if present; `HAT_Dedicated` untouched/documented residual only.
- **PLR:** derive from archived E1 PLR `Shovas.PLR.e1` (sha `c4ecbbc9...`)
  changing **only** 3 lines: `Track File` -> converted
  `...\CampoGrande\CampoGrande.trk`, `Track Description` -> `CampoGrande`,
  `AI Database File` -> converted `...CampoGrande\CampoGrande.AIW`; keep stock
  Ferrari 360 `Vehicle File`/`Reserved Vehicle File`, exact documented preset
  (`Basic Controls=1`, `Shift Mode=0`, `Auto Clutch=0`, `Mouse Steering=1`,
  `Mouse Throttle=1`, `No AI Control=0`) and G/J/F/Q/W/S bindings; assert exact
  3-line diff, validate `expected_car=stock Ferrari 360`,
  `historical_plr_preset()`, `--aiw` layout, `validation_problems=[]`; backup
  original sandbox PLR (`6ae42ab9...`) and restore after.
- **Driver/runtime:** hardened `gtr2_drive_linux.py` head `6d44640`/`74b0fb5`
  unchanged (corridor wide margin 2.5/debounce 0.35s/3 reads; no controller/
  gain edits during cell); standalone Wine 11.22 + DXVK, prefix
  `/tmp/opencode/gtr2_standalone_prefix`, Xvfb :79 1280x1024x24, single GTR2,
  `ulimit -a`/`df -h`, no stale processes/minidumps, clean trace; command
  `gtr2_drive_linux.py --aiw <CampoGrande AIW> --plr <scratch> --seconds 600
  --no-exit-game --log <archive>/drive.csv`.
- **Pre-registration:** board claim under RUNTIME lock recording FT-R2 attempt
  1/<=2 fresh separate budget (attempts_spent 0 -> consumes attempt 1 on
  launch; no E5/E1/pit-in chargers), exact conditions/hashes, pass/fail and
  fallback; do not launch if preflight fails/unclear. Record `Guidance G099:
  ACK/APPLIED` with evidence pointers.

## 3. FT-R2 pass/fail and deliverables

- **PASS (full-lap primary):** session/track load no CUBE/load error;
  `LAP COMPLETE 0->1` with measured path/time plausible vs package AIW lap
  length (report measured, no exact-time gate); telemetry identity `Ferrari
  360 Modena` stable, mapping/window/corridor/off-surface validators clean
  throughout, 0 `FAILURE` lines (transient warnings may be logged but not abort);
  0 minidumps; 0 blocking trace errors/warnings/fails (record known nonfatal
  setup/.HDC/.HED/track `.ani`/lights warnings separately); screenshots
  nonblack >=95% with cockpit/world/skybox rendered; full box/merge/pit/main
  phases; record converted-track provenance/source-fidelity facts and residuals
  separately (e.g. TRK mesh refs/AIW wps/skybox/textures/known Formula Truck
  package residuals). A full-lap pass satisfies FT-R2 short-session baseline;
  record it precisely as **converted Formula Truck track CampoGrande + stock
  Ferrari full-lap Wine evidence**, not FT-R3 combined car+track, native
  Windows, or broad Formula Truck/corpus acceptance. Update N41/N17/N18/N40,
  matrix/coverage/topic/negative-results/changelogs/archive truthfully;
  E5 Velopark remains UNPROVEN.
- **FAIL:** stop immediately (attempt 1 consumed), archive all evidence
  (summary/CSV/out/trace/logs/screenshots/PLR/package/HAT), classify first
  divergence vs G098 replay/E1-4/E5 evidence: preflight/package/HAT load,
  PLR/layout, telemetry map, controller/corridor false positive, real off-lane/
  geometry/physics/collision, shift/engine, trace error/minidump. Attempt 2
  only on one clear, evidence-backed hypothesis after preflight/pre-registration
  and **only** if failure is a distinct fixable hypothesis (not same failure
  twice; no blind retry). If failure is a harness false positive, stop/reassess
  offline rather than burning attempt 2. After two attempts or stop, no further
  FT-R2 attempts without fresh Planner/user budget.
- **Budgets/limits:** FT-R2 <=2 total (attempt 1 authorized now); FT-R1/FT-R3 0
  attempts pending fresh Planner review; E1 4/4 exhausted/no reset; E5
  Velopark 4/4 spent/no retry; pit-in 4/4 closed; E2 2/<=2; E4 1/<=2; no silent
  counter reset/reuse; no runtime attempts outside FT-R2; no push.

## 4. Acceptance criteria

- **FT-R2 launch episode done when:** preflight closure clean and archived,
  board pre-registration under RUNTIME lock, attempt 1 (and at most one
  evidence-driven attempt 2) executed with full evidence, outcome PASS with
  converted-track/stock-car Wine evidence/fidelity limits or exact FAIL
  classification/blocker, RUNTIME lock released, budgets updated (FT-R2
  attempts_spent recorded, FT-R1/R3 untouched, E1/E5/pit-in unchanged), docs/
  mission/matrix/coverage/negative-results/changelogs/archive synced, and
  `Guidance G099: ACK/APPLIED` in own board/work-unit evidence.
- **Never:** claim FT-R3 combined converted car+track, native-Windows or
  broad Formula Truck runtime/Level 5–7 acceptance from FT-R2 alone; retry E5
  Velopark/pit-in; reset E1 counters; launch FT-R1/R3 or other runtime cells
  without fresh Planner/user guidance.
