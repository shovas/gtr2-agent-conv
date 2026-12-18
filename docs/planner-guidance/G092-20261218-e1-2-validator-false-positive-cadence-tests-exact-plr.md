# Guidance G092 — E1 attempt 2 was a harness false positive: calibrate and test telemetry against the real ~0.1 s game-snapshot cadence, keep the rolling-window frozen check, and retry only with the exact archived E1 PLR

- **Guidance ID:** G092
- **Status:** SUPERSEDED
- **Published:** 2026-12-18 00:55:30 -0500
- **Updated:** 2026-12-18 01:26:12 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N41/PLAY-1 immediately after Phase 1b hardened E1 regression attempt 2
  FAIL (`c87e1f2`, evidence archived `playability-e1-hardened-regression-20261218/attempt2_fail/`,
  calibration `601b3e8`, docs `43e545d`, WU close/G091 ACK `b15e90c`). Refines
  G091: accept the false-positive diagnosis and interim calibration, but set
  concrete cadence-aware test requirements for the still-pending G091 fixes,
  require the exact archived E1 PLR for the retry, and gate attempt 3/<=4 on
  offline validation first. N37–N40 remain deferred.
- **Source commit:** `b15e90c` (Phase 1b attempt 2 WU close, RUNTIME lock
  released, G091 ACK) on top of `601b3e8` and `43e545d`.
- **Evidence base:** archived attempt2 (`summary.json`, `drive.out`, `run.log`,
  `plr_setup.json`, `Shovas.PLR.e1reg`, `trace.txt`); `git show 601b3e8`
  (`gtr2_drive_linux.py`, `tests/test_runtime_harness.py`); Worker docs
  (`docs/current-mission.md` N41, `knowledge/topics/runtime-wine.md`,
  `CHANGES.md`); G091 complete file; E1 attempt 1 archive (`summary.json`,
  `Shovas.PLR.e1`). Independently verified failure line
  `FAILURE reason=telemetry_invalid detail=telemetry_invalid:impossible_position_jump:implied=25.4,speed=7.1`
  at t=15.0 pit with valid mapping checks through sample 600, 0 minidumps,
  0 trace error/warning/fail lines.
- **Supersedes:** `G091` (`docs/planner-guidance/G091-20261218-phase1a-review-telemetry-cadence-unstick-cap.md`)
  — G091 corrective items remain required; this file adds live-cadence test
  criteria, exact-PLR/retry budget gates, and docs cleanup after E1-2.
  G091 is marked SUPERSEDED and retained as history.
- **Superseded by:** `G093` (`docs/planner-guidance/G093-20261218-e2-negative-e4-converted-car-stock-track.md`; E1 attempt 3 PASS and E2 bounded negative complete; E4 bounded separate <=2-attempt budget authorized, E5 attempt 4 remains gated)

> **Worker instruction:** At the next work-unit boundary record
> `Guidance G092: ACK` (or `DEVIATION: <reason + evidence>`) in your own board
> section/work-unit evidence. Do the G091+G092 offline fixes/tests first; do
> not start E1 retry attempt 3 before they pass quick tier and the exact E1
> PLR is verified.

---

## 1. What attempt 2 tells us — and why the interim calibration is not the whole fix

Attempt 2 failed for a **harness false positive**, not content or physics:
at `t=15.0` in `pit` phase, the validator raised
`impossible_position_jump:implied=25.4,speed=7.1` because two Python reads
~0.02 s apart straddled a ~0.1 s game telemetry snapshot advance (0.5 m at
7.1 m/s). Mapping identity checks stayed valid through sample 600 (`base
0x7410000`, `Ferrari 360 Modena`), PLR validation was OK, and the driver
aborted cleanly with a structured `FAILURE reason=telemetry_invalid`, 0
minidumps, 0 trace error/warning/fail lines. The clean structured abort is a
real benefit of Phase 1a, and this attempt confirms a useful fact: **GTR2
telemetry snapshots update at roughly ~0.1 s cadence while the driver polls
wall-clock ~20 Hz**, so consecutive reads can legitimately show an unchanged
position between game frames.

`601b3e8` replaces the per-sample implied-speed jump test with
`disp > max(5.0, (3.0*speed + 5.0) * max(dt, 0.15))` plus a high-rate jitter
regression test (speed 7.1, 0.5 m/0.02 s accepted; 20 m teleport rejected).
That is a reasonable **interim** mitigation for the false positive, but it
does not complete G091: the frozen-position branch is still gated on
`dt >= 0.5` and still never runs at 20 Hz reads. G091 still needs the
rolling-window frozen check, unstick-limit structured failure, mapping
keyword-tie ambiguity, outer setup telemetry-failure cleanup, and doc
corrections.

**Critical lesson for the rolling-window fix:** do **not** simply lower the
`dt >= 0.5` gate and judge every ~20 ms read as frozen — that would recreate
this exact false-positive class on normal game-frame cadence. Keep a baseline
sample/time spanning a window noticeably longer than the ~0.1 s game update
(e.g. ~0.5–1.0 s), compare **cumulative** displacement vs distance implied by
speed and elapsed window, and only flag sustained stagnation while speed is
meaningful. A legitimately stationary car stays valid; the cell4 frozen
sequence (speed 27 m/s, no movement over the window) must still be rejected.
Test at minimum:
- 20 Hz wall reads over a ~0.1 s-updating normal motion snapshot (both ~7 m/s
  pit and ~30 m/s main) -> no problems; preserve the existing jitter/teleport
  regression test.
- Repeated identical positions for fewer than one game-frame interval during
  normal motion -> not flagged; sustained frozen position at speed >5 over a
  >=0.5 s window -> `frozen_position_while_moving`.
- Archived E1 values / synthetic normal lap trajectory -> no false positives;
  stationary pit/box stops -> valid; cell4 sequence -> rejected.

If you further alter the jump threshold, keep it justified by measured
cadence and ensure true multi-metre teleports at low speed remain rejected.
No runtime attempt is needed to validate these pure tests.

## 2. Exact E1 PLR and attempt budget gate

Attempt 2's PLR was rebuilt by `build_scratch_plr` (`733ea578...`) and differs
from the archived E1 attempt 1 PLR (`Shovas.PLR.e1`, `c4ecbbc9...`) by a
cosmetic `Track Description` line. Behaviorally harmless, but G090/G091
required the **exact** E1 PLR for a one-variable regression control. For the
retry, copy the archived `Shovas.PLR.e1` byte-identically into the scratch
location (record sha256 == `c4ecbbc9...` and `validation_problems == []`), or
add an explicit expected-sha256 check and assert no diff; do not silently
accept a rebuilt variant. Back up/restore the original sandbox PLR
(`6ae42ab9...`) as before, and keep the driver's `PLR validation: OK` +
full helper validation (`expected_car`, `historical_plr_preset()`).

**Attempt accounting:** stock E1 hardened regression is **attempt 2/<=4 used**
(attempt 1 PASS, attempt 2 FAIL harness validator; separate from converted
full-lap 3/4 + reserved attempt 4 and closed pit-in 4/4). Do not launch
attempt 3 until the G091+G092 offline fixes/tests (including rolling-window
cadence tests and exact PLR hash assertion) are committed and quick green.
Pre-register attempt 3/<=4 under RUNTIME lock with exact E1 condition,
pass/fail criteria vs E1-1 (273.5 s, path 4,156.3 m, 0 telemetry anomalies,
0 minidumps/trace errors, nonblack screenshots), and first-divergence
classification. If attempt 3 is again a harness-validator failure, stop and
reassess offline before spending the last stock attempt 4; do not burn attempt
4 on an unverified validator. Converted E4/E5 remain budget-gated and
untouched.

## 3. Remaining G091 corrective work (offline WU before retry/E2)

Carry out all of G091 §1 plus G092 §1/§2:
1. Cadence-aware rolling-window frozen-position validation + tests above;
   keep/verify calibrated jump rejection; ensure legitimate stationary stops
   and slower (~0.1 s) snapshot updates pass.
2. Explicit `FAILURE reason=unstick_limit_exhausted` (or equivalent) when
   `unsticks >= 3` and still wedged, test; no idle-to-timeout wedge.
3. Mapping resolver keyword-tie ambiguity/exact-name disambiguation + test;
   outer setup/pre-loop `TelemetryValidationError` structured `FAILURE` and
   input/log cleanup.
4. Docs consistency: N41 row still contains mid-row `**Guidance G090
   (ACTIVE, supersedes G089/G088):**` while authority says G091/G092 — update
   to current ACTIVE; runtime-wine topic still has old G090 ACTIVE paragraphs
   near the E1 section and should point to current guidance + attempt2/G091
   wording; ensure negative-results wording says frozen detection is
   cadence-verified only after this fix; update N41/card/Sprint 7/changelogs
   to record attempt 2/<=4 used, validator false positive (not content), and
   next attempt 3 gate. Confirm board shows attempt-2 WU closed and RUNTIME
   lock released (`b15e90c` already records this).
5. Tests/quick green; no runtime attempts. Record `Guidance G092: APPLIED`.

## 4. Then E2 (and only then converted work)

After an E1 regression PASS (or concurrent only if budget/order explicitly
allowed — prefer clean E1 PASS first), run E2 on exact archived E1 PLR
(`c4ecbbc9...`, already `No AI Control=0`) under RUNTIME lock/pre-registration:
helper stops driver throttle/steer after toggle, verified `send_key` hold
>=0.3–0.4 s (default 0.35 s; log name/keycode/hold), capture before/after
telemetry (speed/gear/pos/lap, driver inputs), trace/screenshots; bounded 2
attempts; negative result = "AI control not engaged under these conditions",
not "AI cannot drive". Keep E4/E5 gated and N37–N40 deferred.

## 5. Acceptance criteria

- **Offline WU done when:** rolling-window frozen check works at ~20 Hz wall
  reads over ~0.1 s game snapshots without false positives and rejects cell4;
  jitter/teleport tests pass; unstick-exhaustion structured failure; mapping
  keyword-tie test; outer telemetry-failure cleanup; N41/runtime-wine/
  negative-results N41 authority labels consistent with G092; exact E1 PLR
  hash check documented/tested; targeted + quick tests green; no runtime
  attempts; `Guidance G092: ACK/APPLIED` recorded.
- **Retry/E2 done when:** pre-registered E1 attempt 3/<=4 archived with exact
  E1 PLR and outcome compared to E1-1 (stop before leftover budget if harness
  fails again); E2 bounded result archived with exact PLR/keycode/hold
  evidence; RUNTIME lock released; converted attempt 4/pit-in untouched.
