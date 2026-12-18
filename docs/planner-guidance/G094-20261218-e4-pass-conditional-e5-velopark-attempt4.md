# Guidance G094 — E4 converted BMW PASS accepted: conditional authorization to spend the reserved converted full-lap attempt 4 on E5 (Velopark) after a strict offline readiness audit and pre-registration

- **Guidance ID:** G094
- **Status:** SUPERSEDED
- **Published:** 2026-12-18 01:45:30 -0500
- **Updated:** 2026-12-18 01:56:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N41/PLAY-1 immediately after E4 attempt 1/<=2 PASS
  (`e0f9278`, WU close `bf8418d`) and E5 offline-readiness WU opening
  (`6373526`). Accepts E4 and gives **conditional budget authorization** for
  the sole reserved converted full-lap attempt 4 on E5 converted Race07 BMW
  320si + skybox-normalized GSC Velopark, only after the offline readiness
  audit/pre-registration below is complete and clean. Supersedes G093.
- **Source commit:** `bf8418d` (E4 WU close, G093 APPLIED, RUNTIME lock
  released), `e0f9278` (E4 PASS docs), `6373526` (E5 offline-readiness WU
  open); E4 evidence
  `../gtr2-project-archive/runtime-evidence/playability-e4-converted-bmw-stock-anderstorp-20261218/attempt1_pass/`.
- **Evidence base:** E4 `summary.json` and `source_fidelity.json` (independently
  reviewed: converted BMW telemetry `BMW 320si E90 2008`, base `0x7db0000`,
  checks valid 13,600+ samples; `LAP COMPLETE 0->1` t=277.7 s, path 4,179.9 m,
  max 31.27 m/s, 0 minidumps, 0 blocking trace errors, 1 known nonfatal
  `ExtDriver-ShiftR_M.lma`, nonblack 97.1–97.8%; exact 2-line PLR diff
  `f3b24796...` vs archived E1 `c4ecbbc9...`, validation OK, original
  restored; source constants/gear-speed ratios mapped, residuals explicit).
  Read-only sandbox check at 01:43–01:44 -0500: Velopark package present with
  AIW sha256 `ab6182bd...` (branch157 sentinel+waypoint variant), TRK
  `e533ea...` with stock skybox normalization/`skies_north.gtr`, `Track`
  parses main=399 pit=262 lap~2019.4 m/wps=746 including branch157, HAT files
  present under `UserData/Log/HAT` and `HAT_Dedicated`; prior cell4b stop was
  controller deadlock (now fixed) not wall geometry. G093/G092/G091 evidence
  for E1/E2 and attempt accounting.
- **Supersedes:** `G093` (`docs/planner-guidance/G093-20261218-e2-negative-e4-converted-car-stock-track.md`)
  — E4 PASS fulfilled G093's baseline prerequisite; E5 conditional budget
  authorization and readiness requirements set here. G093 is marked SUPERSEDED
  and retained as history.
- **Superseded by:** `G095` (`docs/planner-guidance/G095-20261218-e5-hat-path-resolved-authorize-attempt4.md`; HAT active-path resolved to client `UserData/Log/HAT`, E5 attempt 4 launch authorized after preflight closure)

> **Worker instruction:** At the next work-unit boundary record
> `Guidance G094: ACK` (or `DEVIATION: <reason + evidence>`) in your own board
> section/work-unit evidence. Complete the offline readiness audit and board
> pre-registration first. Launch E5 **only** if every preflight item below is
> clean; if any item fails or is uncertain, stop before launch, report the
> exact gap, and keep attempt 4 reserved. After launching, the attempt is
> consumed regardless of outcome (no quiet second run).

---

## 1. E4 accepted — what it proves and what it does not

E4 attempt 1/<=2 is a solid **PASS**: the converted Race07 BMW 320si 2008
completed a scripted full lap on stock Anderstorp under standalone Wine
11.22+DXVK with the archived E1 PLR changed in only the two Vehicle fields,
the hardened driver, sane telemetry throughout, no minidumps/blocking errors,
rendered screenshots, and an explicit source-fidelity mapping record showing
gear/speed/rpm ratios consistent with the converted `.hdc/.grb/.tyr` constants
and residuals listed. It establishes **converted-car full-lap control on a
known stock track**, not converted-track playability and not full fidelity/native-
Windows status. E4 budget is 1/<=2 used (no further E4 attempt is needed).

## 2. Conditional authorization for E5 — reserved converted full-lap attempt 4

The remaining playability question is converted **track** runtime behavior:
E5 = converted Race07 BMW 320si (same car hashes as E4) + skybox-normalized
GSC Velopark (`VeloparkStockCar.trk` + `.AIW`) under the hardened driver and
standalone Wine, for the **sole remaining converted full-lap attempt
(attempt 4; converting accounting from 3/4 to 4/4 regardless of outcome)**.
Pit-in budget stays 4/4 closed and untouched; do not run bonus/pit-in mode.

**Offline readiness audit (must complete and be archived before any E5
launch):**
1. **Package provenance and known fixes:** verify sandbox `VeloparkStockCar`
   files match the known-good regenerated package and record all hashes:
   AIW includes sentinel `TeamIndex=51` and companion branch157 waypoint
   (currently sha256 `ab6182bd...`; `Track` parse main=399/pit=262/lap~2019 m,
   wps=746 with branch157 present — confirm no duplicate/missing blocks or
   stale pre-fix AIW); TRK has stock skybox normalization (`Instance=skyboxi`
   + `MASFile=skies_north.gtr`, sha `e533ea...` in current sandbox);
   `VeloparkMesh.gtr`/`VeloparkStock.gtr`/`AdPackStockcar.gtr` and other
   package archives match the intended regenerated variant; GDB expected
   schema retained; HAT for this package exists and validates/rebuilds clean
   (current `UserData/Log/HAT/VeloparkStockCar.hat` + `HAT_Dedicated`; record
   hashes and validate triangle/terrain sanity rather than trusting stale
   file time). Do not edit read-only corpora/reference assets; if sandbox
   package hash differs from expected, stop and resolve offline before launch.
2. **Car/PLR/identity:** confirm converted BMW car files hashes equal the
   E4-passing set (from E4 `source_fidelity.json`/`plr_setup.json`), unchanged.
   Build the E5 scratch PLR from the E4-passing PLR (`Shovas.PLR.e4` or
   equivalent reconstructed from archived E1+2 Vehicle lines) changing **only**
   `Track File` → `GAMEDATA\LOCATIONS\VeloparkStockCar\VeloparkStockCar.trk`,
   `Track Description` → `Velopark`, and `AI Database File` →
   `GAMEDATA\LOCATIONS\VeloparkStockCar\VeloparkStockCar.AIW` (exact 3-line
   diff asserted; preserve Vehicle/Reserved Vehicle BMW car, preset
   `Basic Controls=1`/`Shift Mode=0`/`Auto Clutch=0`/`Mouse Steering=1`/
   `Mouse Throttle=1`/`No AI Control=0`, G/J/F/Q/W/S bindings); validate with
   `expected_car=BMW`, `historical_plr_preset()`, correct `--aiw` layout; record
   sanitized diff/hash/`validation_problems=[]`; back up/restore original
   sandbox PLR (`6ae42ab9...`).
3. **Offline checks and pre-registration:** use hardened driver head
   `a116503` or later (no controller/gain/speed-tier changes in this WU; if
   code changes, add unit tests and plan for a stock regression first). Confirm
   current sandbox has no stale processes/socket `:79`, `ulimit -a`/`df -h`,
   clean trace/minidumps; record exact command (`gtr2_drive_linux.py --aiw
   <Velopark AIW> --plr <scratch> --seconds 600 --no-exit-game --log ...`),
   conditions, pass/fail, fallback, attempt counter 4/4, and evidence archive
   path `../gtr2-project-archive/runtime-evidence/playability-e5-velopark-attempt4-<date>/`
   on the board under RUNTIME lock. If any item is incomplete/unclear, stop
   and report instead of spending attempt 4.
4. **Launch discipline:** one GTR2 instance/display only; no parallel
   tests/conversions; verify package load/PLR validation/session entry; run the
   hardened scripted driver with the exact pre-registered command and no
   on-the-fly tuning. If launch aborts before a lap attempt due to environment/
   harness setup (no game session/failed menu/PLR validation), record it as a
   setup abort, not a completed converted full-lap attempt, and only restart if
   the pre-registration explicitly allows; any actual driving run that ends
   in failure/timeout consumes attempt 4 — no informal retry. If in doubt, stop
   and report.

**E5 pass criteria:** `LAP COMPLETE 0->1` full lap on Velopark (telemetry lap
increment; measured path/time plausible vs AIW lap ~2,019 m, report measured;
no exact-time gate); telemetry identity `BMW 320si E90 2008`, mapping/window
validator clean throughout, 0 `FAILURE` lines; 0 minidumps; 0 blocking trace
errors/warnings/fails (record known nonfatal warnings separately; confirm
`No pit-spot assigned` and prior pit-sentinel warnings absent or explicitly
classified); rendered screenshots nonblack >=95% with cockpit/world/skybox
evidence; full path/pit exit/merge/main phases completed; if a stop/retry
occurs, classify by telemetry/trace before any claim. Record this as converted
car + converted track full-lap Wine evidence, with source-fidelity status
separate from E4's stock-track car mapping and from native-Windows status. Do
not claim broad corpus/full-simulator fidelity from one cell.

**E5 failure handling (last converted attempt):** if it fails, stop
immediately, classify the first divergence vs E4/E1 traces and the cell4b
geometry evidence (load/package/HAT/render, telemetry mapping, PLR layout,
start/pit box/merge/pit/main, controller deadlock/off-track/wall stop, shift/
rpm/gear mismatch, AIW/pit sentinel, trace error/minidump), archive all
evidence, and state exact blocker + offline next hypothesis. **Do not retry
without a new explicit Planner/user budget decision**; attempt 4 is consumed
even on failure. If a pre-launch offline audit item reveals a package/converter
defect, stop before spending attempt 4 and propose the offline fix/re-audit.

## 3. Guardrails

- **Do not touch Velopark assets or converter code inside this runtime WU.**
  If audit finds a discrepancy, stop and report; offline regeneration/re-audit
  is a separate work unit/decision.
- **Do not change E1/E2/E4 accounting:** E1 3/<=4, E2 2/<=2 bounded negative,
  E4 1/<=2 PASS, pit-in 4/4 closed; E5 consumes reserved converted attempt 4
  only when launched. N37–N40 remain deferred; no AI-toggle probing restart.
- **Do not claim playable/lap proof from load/render alone or from another
  car's stock-track lap.** Keep exact attempt/evidence provenance and checks in
  docs/changelogs/archive; restore scratch PLR; never edit read-only corpora.
- **Preserve successful E1/E4 regression evidence** and the hardened harness
  tests; no runtime attempts outside the single pre-registered E5 run.

## 4. Acceptance criteria

- **Offline readiness WU done when:** audit record with hashes/validation for
  Velopark AIW/TRK/HAT/archives and BMW car, exact 3-line E5 PLR diff +
  validation + backup/restore, clean environment/process check, and board
  E5 pre-registration (attempt 4/4) are committed; `Guidance G094: ACK` /
  `APPLIED` recorded in your own board/work-unit evidence. No attempt 4 spent
  yet if audit is stopped for a gap.
- **E5 runtime done when:** single pre-registered attempt launched only after
  clean audit, outcome PASS or classified FAIL archived with commands, PLR/
  package/car hashes, CSV/out/trace/logs/screenshots/summary, and docs/mission/
  runtime-wine/negative-results/changelogs/archive updated; converted attempt
  accounting now 4/4; pit-in 4/4 unchanged; RUNTIME lock released; N37–N40
  still deferred. If clean audit fails, report exact blocker with attempt 4
  still reserved and no launch.
