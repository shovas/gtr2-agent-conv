# Guidance G097 — N40 Formula Truck offline closure accepted: bounded fresh runtime decision — validate G096 controller live with E1 stock regression attempt 4/<=4, then (if PASS) authorize FT-R2 converted CampoGrande track full-lap <=2 attempts

- **Guidance ID:** G097
- **Status:** SUPERSEDED
- **Published:** 2026-12-18 03:56:30 -0500
- **Updated:** 2026-12-18 04:10:52 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N40/FT-5 acceptance and next N41/N17 runtime decision immediately
  after G096 WU-1/N37/N38/N39/N40 offline closure (`0791480`, WU close
  `d899067`, TEST lock released, tree clean). Preserves E5 Velopark 4/4
  exhausted/no-retry and pit-in 4/4 closed; uses the remaining E1 stock
  regression attempt to validate the G096-hardened controller live; grants a
  fresh, separate, bounded **<=2-attempt FT-R2** converted-track budget
  (CampoGrande with stock Ferrari) only if E1 attempt 4 PASSES. FT-R1/FT-R3
  remain pending/unspent. Supersedes G096.
- **Source commit:** `d899067` (N40 closure WU-5 complete; Formula Truck
  offline N36–N40 closure); `0791480` (N40 truth/archive closure);
  `5e9eb2a`/`8f14feb` N37, `b83fb1a`/`7260401` N38, `6ce8acf`/`d2f1046` N39,
  `bd515cf`/`1b02b95` G096 offline hardening.
- **Evidence base:** N36–N40 archived reports (`conversion-reports/tracks/`
  Formula Truck aggregate 26/26, 32,342 refs; `conversion-reports/vehicles/`
  Formula Truck full batch 27/27 `.veh`/28/28 `.rcd`, 0 audit problems;
  N39 install audit ok/problems[]/collisions[]; N40 closure summary),
  `runtime-evidence/formula-truck-runtime-cells-pending-20261218/preregistration.json`
  (FT-R1/FT-R2/FT-R3 PENDING_UNSPENT, attempts_spent 0), G096 offline
  hardening commit `bd515cf` (pit/narrow-track controller + corridor/3D
  off-surface validators, quick 468 tests green earlier; N40 quick 471 tests
  green), and prior E1/E2/E4/E5 evidence. **Gap identified:** G096 changed
  controller/pit dynamics after the last live stock full-lap (E1 attempt 3,
  272.2 s, `28dd72b`); offline E1/E4 CSV replays passed, but no live stock
  regression has run with `bd515cf` code, so a converted-track attempt now
  would mix unvalidated controller changes with new track content.
- **Supersedes:** `G096` (`docs/planner-guidance/G096-20261218-e5-fail-postmortem-no-retry-offline-hardening-resume-queue.md`)
  — G096 WU-1 hardening and N37–N40 resume are complete; this file makes the
  fresh runtime budget/sequence decision after N40 closure. G096 is marked
  SUPERSEDED and retained as history.
- **Superseded by:** `G098` (`docs/planner-guidance/G098-20261218-e1-4-corridor-false-positive-offline-fix.md`; E1-4 FAIL was corridor-threshold false positive; E1 4/4 spent, FT-R2 0/<=2 unspent/gated pending offline fix + fresh runtime decision)

> **Worker instruction:** At the next work-unit boundary record
> `Guidance G097: ACK` (or `DEVIATION: <reason + evidence>`) in your own board
> section/work-unit evidence. Do **not** launch FT-R2 before E1 attempt 4
> PASSES; do not reuse E5 Velopark 4/4 or pit-in budget. Pre-register each
> runtime cell under RUNTIME lock; once a driving run launches it consumes
> that cell's attempt; no informal retries.

---

## 1. N40 and Formula Truck offline closure accepted

N36–N40 offline integration is complete and verified as **Level 4 offline
packages only** (no runtime/playability claim): tracks 26/26 unique layouts
clean (32,342 TRK refs, 0 problems, embedded `FTruck.exe` scenes/skybox); 27/27
`.veh` (26 FTruck2013 + 1 PaceCar) in 2 audit-clean packages + 28/28 valid
`.rcd` with source-side residuals classified; representative install tree audit
ok (27 cars + CampoGrande + 28 Talent + GDB + shared metadata, 0
problems/collisions); audio/UI inventory/staging residuals explicit; N40 truth
denominators/negative-results/archive manifest reconciled (2,225 entries /
188,194,581 bytes) and quick 471 tests green reported. The runtime handoff
preregistration lists **FT-R1/FT-R2/FT-R3 pending/unspent (attempts_spent 0)**,
separate from N41/E5. Accept closure; do not redo N37–N40.

## 2. Fresh bounded runtime decision — Phase A: E1 attempt 4/<=4 stock controller regression first

Because G096 modified controller behavior (pit/merge/box curvature/width
lookahead+cap, corridor margin/counter-steer, speed-aware low-speed duties,
new surface validator) after E1 attempt 3, run the **remaining E1 stock
regression attempt 4/<=4** before any converted-track test. This uses existing
E1 stock budget (not E5/convert budgets):
- **Conditions:** stock Ferrari 360 Modena + stock Anderstorp (`3ANDERSTORP.trk`
  + `3Anderstorp.AIW`), byte-identical archived E1 PLR `Shovas.PLR.e1`
  (sha256 `c4ecbbc9...`; backup/restore sandbox original `6ae42ab9...`),
  current hardened driver head `d899067`/`bd515cf` unchanged, standalone Wine
  11.22 + DXVK, same scripted run command (`--seconds 600 --no-exit-game`),
  RUNTIME lock/pre-registration + clean env/process/minidumps.
- **Pass:** `LAP COMPLETE 0->1` with telemetry validator clean throughout
  (including new `off_track_corridor` / `off_surface_free_fall` / window
  checks; no false positives), 0 `FAILURE` lines, 0 minidumps, 0 blocking trace
  errors/warnings/fails (known nonfatal classified), screenshots nonblack
  >=95%, measured path/time plausible vs E1-3 (272.2 s, 4,158.4 m; report
  measured; no exact-time gate). Archive summary/CSV/out/trace/logs/PLR;
  E1 attempts become 4/<=4 spent.
- **Fail handling:** stop immediately; do **not** launch FT-R2; classify first
  divergence vs E1-3/E5-hardening evidence and fix/regress offline first; E1
  attempt budget then 4/4 (no silent reset). Do not spend any converted-track
  or FT cell on an unvalidated controller.

## 3. Phase B (only after E1 attempt 4 PASS): fresh bounded FT-R2 converted-track cell

**Planner budget decision:** a fresh separate Formula Truck runtime cell
budget of **<=2 pre-registered attempts** is authorized for **FT-R2** only:
stock Ferrari 360 Modena on the converted Formula Truck **CampoGrande**
package. This is not charged to E5 Velopark (4/4 closed/no retry) or pit-in
4/4; FT-R1/FT-R3 remain PENDING_UNSPENT until Planner review after FT-R2.
- **Package materialization/provenance:** materialize/verify the converted
  CampoGrande package matching N37 aggregate report (embedded `FTruck.exe`
  scene, expected TRK mesh refs ~1,006 / AIW wps ~943 / 30 textures, TRK
  sha256 matching report, skybox normalized + skies_north, `audit_package`
  0 problems, no package `.hat`; record package hashes/provenance in archive;
  generate into sandbox/scratch using existing tested pipeline if not already
  present — no source/ref edits, no package fabrication). Preflight client
  runtime HAT cache: archive/remove stale `UserData/Log/HAT/CampoGrande.hat`
  so client rebuilds fresh at load (or verify current clean cache if preferred
  and record hash); post-run archive rebuilt cache hash/counts/leaf safety.
- **PLR:** derive from archived E1 PLR (`Shovas.PLR.e1`) changing only 3 lines
  `Track File` / `Track Description` / `AI Database File` to the converted
  CampoGrande `.trk`/description/`.AIW`; keep stock Ferrari `Vehicle File`/
  `Reserved Vehicle File`, exact documented preset (`Basic Controls=1`,
  `Shift Mode=0`, `Auto Clutch=0`, `Mouse Steering=1`, `Mouse Throttle=1`,
  `No AI Control=0`) and bindings; exact 3-line diff asserted, validate with
  `expected_car=stock Ferrari`, `historical_plr_preset()`, `--aiw` layout;
  backup/restore original sandbox PLR.
- **Run/pre-registration:** one RUNTIME lock; hardened driver head `d899067`
  unchanged (no controller/gain/track edits during cell); standalone Wine
  11.22 + DXVK; scripted driver command `--aiw <CampoGrande AIW> --plr
  <scratch> --seconds 600 --no-exit-game --log ...`; evidence archive
  `../gtr2-project-archive/runtime-evidence/formula-truck-runtime-ft-r2-20261218/`
  (or dated path); pre-register attempt 1/<=2 on board with conditions,
  pass/fail, attempt accounting, fallback.
- **Pass (full-lap primary, plus FT-R2 baseline):** session/track load with no
  CUBE/load error; `LAP COMPLETE 0->1` with measured path/time plausible vs
  package AIW lap length (report measured; no exact-time gate); telemetry
  identity `Ferrari 360 Modena` stable, mapping/window/surface/corridor
  validators clean throughout, 0 `FAILURE` lines; 0 minidumps; 0 blocking
  trace errors/warnings/fails (known nonfatal/known package warnings like
  missing `.ani`/lights classified separately); screenshots nonblack >=95%
  with cockpit/world/skybox rendered; full box/merge/pit/main phases; record
  track provenance/fidelity separately (source facts/known residuals explicit,
  no overclaim to full fidelity or native Windows). A full-lap PASS at least
  satisfies FT-R2's short-session baseline; if the car drives/renders cleanly
  but cannot complete a lap within the run, classify first divergence rather
  than claiming pass.
- **Fail handling/retry:** attempt 1 failure -> classify first divergence vs
  E1 attempt4 and E5-hardening evidence; attempt 2 only on one clear,
  evidence-backed hypothesis (e.g., preflight/PLR/layout/harness issue or a
  specific controller corridor/geometry finding), pre-registered separately;
  stop after two attempts regardless; no more FT-R2 attempts without fresh
  Planner/user budget. If failure is a harness/validator false positive or
  offline package/geometry defect, stop and reassess offline rather than
  burning attempt 2. Pit-in/bonus stays excluded.

## 4. Scope/guardrails and post-result direction

- **Budgets preserved/updated:** E1 stock becomes 4/<=4 after Phase A;
  E2 2/<=2 bounded negative; E4 1/<=2 PASS; E5 Velopark converted full-lap
  4/4 exhausted/no retry; pit-in 4/4 closed/untouched; FT-R1/FT-R3 remain
  pending/unspent (0 attempts); FT-R2 <=2 as above; no silent reset/reuse.
- **Offline-only status for Formula Truck tracks/vehicles remains Level 4
  packages** until a runtime cell passes; if FT-R2 PASSES, record it precisely
  as **converted Formula Truck track CampoGrande + stock Ferrari full-lap Wine
  evidence** (not converted FTruck car+track FT-R3, not native Windows, not
  broad Formula Truck runtime acceptance yet). Update N41/N17/N18/N40,
  matrix/coverage/topic/negative-results/changelogs/archive truthfully; keep
  E5 Velopark UNPROVEN.
- If E1-4 FAIL or FT-R2 stops/finishes without remaining budget, return to
  next Planner review / offline queue direction; do not launch FT-R1/FT-R3,
  Velopark, or other runtime cells without fresh guidance.
- Record `Guidance G097: ACK/APPLIED` in own board/work-unit; evidence archive
  sync/SHA checks/PII clean; no pushes.

## 5. Acceptance criteria

- **Phase A done when:** E1 attempt 4/<=4 pre-registered under RUNTIME lock,
  archived, compared to E1-3, and either PASS enabling Phase B or FAIL with
  first-divergence classification and no FT-R2 launch. Record E1 budget 4/<=4.
- **Phase B done when:** FT-R2 preflight clean + board pre-registration,
  attempt1/<=2 archived with package/HAT/PLR hashes and outcome; pass recorded
  as converted track + stock car Wine full-lap with fidelity limits, or exact
  blocker/no-retry documented; attempt accounting updated; RUNTIME lock
  released; docs/mission/matrix/coverage/topic/changelogs/archive synced.
- **Never:** reuse E5 Velopark 4/4 / pit-in 4/4, claim converted FTruck+track
  (FT-R3) or native Windows/full corpus playability from FT-R2 alone, or leave
  uncommitted/hidden evidence.
