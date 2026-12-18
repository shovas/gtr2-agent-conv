# Guidance G091 — Phase 1a accepted with three pre-runtime corrective fixes: make frozen-position telemetry detection work at loop cadence, emit a failure at unstick-limit exhaustion, and disambiguate mapping keyword ties

- **Guidance ID:** G091
- **Status:** SUPERSEDED
- **Published:** 2026-12-18 00:51:30 -0500
- **Updated:** 2026-12-18 00:55:25 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N41/PLAY-1 immediately after Phase 1a WU-1 (`4564441`,
  `8dd79bc`, G090 `ACK/APPLIED`) and during/after the pre-registered Phase 1b
  hardened E1 regression attempt 2 opened at `c87e1f2`. **If that runtime
  attempt is in flight, let it finish and archive untouched — do not kill or
  restart it**; the issues below do not invalidate a normal stock full-lap
  controller regression result. Apply this guidance at the next work-unit
  boundary before E2/converted-content runtime work. N37–N40 remain deferred.
- **Source commit:** `8dd79bc` (Phase 1a close) and `c87e1f2` (Phase 1b
  open/active runtime attempt at review time), with read-only inspection of
  `4564441` (`gtr2_drive_linux.py`, `gtr2_x11_nav.py`,
  `tests/test_runtime_harness.py`, docs/changelogs).
- **Evidence base:** `git diff f6cb22d..4564441` source/tests/docs; synthetic
  read-only check at 2026-12-18 00:49–00:50 -0500 against the committed pure
  helpers; archived E1 attempt 1 evidence (`summary.json`, `run.log`,
  `Shovas.PLR.e1`, `plr_setup.json`); G090 criteria; active Worker Phase 1b
  pre-registration (`c87e1f2`).
- **Supersedes:** `G090` (`docs/planner-guidance/G090-20261218-e1-pass-regression-anchored-phase1.md`)
  — G090 Phase 1a is accepted with corrective follow-up below; Phase 1b
  regression/E2 ordering and budget rules carry forward. G090 is marked
  SUPERSEDED and retained as history.
- **Superseded by:** `G092` (`docs/planner-guidance/G092-20261218-e1-2-validator-false-positive-cadence-tests-exact-plr.md`; G091 fixes retained, plus live ~0.1 s game-snapshot cadence tests, exact archived E1 PLR retry requirement, attempt 3 budget gate)

> **Worker instruction:** At the next work-unit boundary record
> `Guidance G091: ACK` (or `DEVIATION: <reason + evidence>`) in your own board
> section/work-unit evidence. Let any in-flight Phase 1b runtime attempt
> finish/archive first. Implement the three offline fixes/tests below with no
> runtime attempts; then proceed with E2 and later budget-gated work.

---

## 1. Review verdict on Phase 1a: sound core, three concrete gaps before trusting it as a runtime guard

The Phase 1a implementation (`4564441`) is a real improvement and mostly
matches G090: `decide_phase_duties` preserves the high-speed
`|cmd|>0.5` throttle/clutch cut and adds a low-speed escape; unstick planning
varies/aborts on repeated pose; `Telem` resolves named mappings instead of a
random fallback and validates identity/sanity; `send_key` defaults to a 0.35 s
hold with keycode logging; PLR helpers and tests were added; the stale
converted-GTL `drive_pilotfix1` claim was correctly qualified. Quick tier is
green (461 tests) and no runtime attempt was spent in Phase 1a.

However, independent inspection of the committed code found **three
pre-runtime correctness gaps** that would make the hardened harness weaker
than its documentation claims once more runtime cells are judged with it:

1. **Frozen-position telemetry detection is effectively disabled at the real
   main-loop cadence.** In `telemetry_sanity_problems` the
   `frozen_position_while_moving` branch requires `dt >= 0.5`:
   ```python
   if (speed > 5.0 and dt >= 0.5 and
           (disp < 0.5 or implied < 0.15 * speed)):
   ```
   The drive loop calls `telem.read()` every ~0.02 s and resets
   `_last_sample_time` on every read, so `dt` is ~0.02 s during normal
   driving and the frozen check never runs. Synthetic check at 00:50:
   `speed=27.28`, identical position, `dt=0.02` -> `[]` (no problem), while
   the same pair with `dt=2.0` correctly reports
   `frozen_position_while_moving`. Cell4's failure sequence would therefore
   only be caught late by the `speed > 100` bound or a rare 0.6 s shift gap,
   not by the frozen-position rule that is supposed to detect the cached-map
   artifact early. **Fix:** make freeze/jump detection window-based rather
   than relying on one 0.5 s sample gap — e.g. keep a baseline sample/time
   spanning ~0.5–1.0 s (rolling window) and compare position displacement
   against speed × elapsed there, while tolerating legitimate lower telemetry
   update rates (do not require every 20 ms read to change position).
   Add a quick-tier test that feeds repeated 20 Hz calls with frozen position
   and speed ~27 m/s and gets a problem, plus normal 20 Hz motion (including a
   slower-update case) and stationary stops remain valid. Replay archived E1
   samples/run log values to prove no false positive on normal lap telemetry.
2. **Unstick limit exhaustion has no structured failure.** In the main loop the
   recovery branch is gated by `if wedge_t[0] > 4.0 and unsticks[0] < 3:`.
   Once three unsticks have run and the car is still wedged
   (`rpm > 800`, `speed < 0.4`), the condition is false forever: no further
   recovery, no abort, no `FAILURE` line — the driver simply sits until
   `--seconds` expires. G090 asked for bounded cycles that abort with a
   structured failure when no progress is possible. **Fix:** add an explicit
   exhausted-limit branch (e.g. `wedge_t > 4.0 and unsticks >= 3` ->
   `FAILURE reason=unstick_limit_exhausted ...` and break) and/or evaluate
   progress on the final cycle; test that the third exhausted attempt yields a
   structured failure rather than an idle timeout. Keep reverse/steer behavior
   unchanged otherwise.
3. **Mapping resolver keyword ties pick the first candidate.** In
   `resolve_telemetry_mapping`, when multiple 40960-byte writable mappings
   match a keyword, `named[0]` is accepted without checking uniqueness or
   matching the previously expected name. On re-resolution this could pick a
   stale/secondary map with the same keyword instead of reporting ambiguity or
   resolving by exact identity. **Fix:** require a unique keyword-named match
   (or pass an expected name to disambiguate exact matches); report
   `ambiguous` when multiple keyword-named candidates remain; add a
   two-same-keyword test. This is lower-frequency than (1)/(2) but cheap to
   make safe.

Minor hygiene while in the same offline pass:
- Telemetry validation failures raised during setup/pre-loop reads (before the
  main `try:`) currently escape as tracebacks without the `FAILURE reason=...`
  line or the `finally: release_all()` cleanup. Wrap the session/setup or catch
  at the outer level so every `TelemetryValidationError` produces a structured
  failure and releases inputs/log handshake cleanly.
- `docs/negative-results-index.md` currently says Phase 1a "rejects
  cell4-style runaway/frozen telemetry" as if fully verified; after fixing (1)
  update tests/evidence wording (true at dt>=0.5 today; cadence-verified only
  after the fix).
- `docs/current-mission.md` N41 row title still says `(guidance G088)` even
  though the row body names G090/G091; update the authority label to the
  current ACTIVE guidance (G091) when updating docs. The N41 card/body and
  runtime-wine topic should record the hardened E1 regression result once
  archived.

These are offline code/test/doc fixes: **no runtime attempt is required for
them**; quick-tier targeted tests + quick suite are the evidence. Because they
do not change normal-speed `decide_phase_duties` behavior or steering/pursuit
gains, they do not by themselves require another stock E1 full lap; the
already-opened hardened E1 attempt 2 remains the controller/PLR regression
control. If you nonetheless change controller/pedal/steering behavior, then
G090's fresh hardened stock E1 regression rule applies (stock attempt budget
still <=4).

## 2. Phase 1b — keep the current attempt untouched, then E2 on the exact passing PLR

1. **Active hardened stock E1 regression attempt 2 (if in flight):** let it
   finish and archive under `playability-e1-hardened-regression-20261218/`
   with commands, PLR hash/diff/validation (`Shovas.PLR.e1` hash
   `c4ecbbc9...`, original restored), logs/CSV/trace/screenshots/summary, and
   compare timing/trace to E1 attempt 1 (`LAP COMPLETE 0->1` 273.5 s, path
   4,156.3 m, sane telemetry, 0 minidumps/trace errors). Record stock E1
   attempt 2/<=4 separately; do not charge converted budgets.
2. **Corrective offline WU (from §1):** fix cadence-aware telemetry validation,
   unstick-limit structured failure, keyword-tie ambiguity (plus outer
   structured failure cleanup); add/adjust tests and replay checks; update
   docs/changelogs; quick green; no runtime spend. Record `Guidance G091:
   APPLIED`.
3. **E2 — built-in AI-control test on the exact proven configuration:**
   reuse the exact archived E1 PLR (`Shovas.PLR.e1` hash `c4ecbbc9...`;
   already `No AI Control="0"`, documented preset and GT bindings; validate
   with `expected_car` + historical preset in preflight and restore original
   sandbox PLR after), same stock Ferrari 360 + stock Anderstorp session
   conditions, RUNTIME lock/pre-registration. Use a bounded E2 helper that
   stops injecting driver throttle/steer after the toggle so an AI motion
   signal is unambiguous, sends the toggle with a verified `>=0.3–0.4 s` hold
   (default `send_key` 0.35 s; log keycode/name/hold), and captures
   before/after telemetry (speed/gear/position/lap, driver steer/thr), trace,
   and screenshots. Success = observable AI motion/lap change with no
   driver-injected throttle/steer, 0 minidumps, evidence archived. If two
   bounded verification attempts show no change, record exact PLR diff,
   keycode/hold, focus, trace and conclude only "AI control not engaged under
   these conditions", not "AI cannot drive". If AI works, treat it as an
   independent path/track oracle for later converted-track diagnostics while
   keeping AI-lap and scripted-player-control evidence distinct.
4. **E4/E5 unchanged:** do not launch converted Race07 BMW/stock Anderstorp or
   BMW+Velopark from this guidance; converted full-lap attempt 4 remains
   reserved and budget-gated, pit-in 4/4 closed. N37–N40 stay deferred.

## 3. Pitfalls and validation

- Do not let the telemetry fix reject normal motion due to coarse telemetry
  updates: use a rolling window and test both 20 Hz changing positions and
  slower-update/stationary cases against archived E1 values; do not simply
  lower `dt` on the current formula without checking false positives.
- Keep controller behavior unchanged beyond the unstick-exhaustion branch; the
  active hardened E1 regression already tests the accepted Phase 1a controller
  and PLR path. One variable per runtime attempt.
- Preserve original/archived PLRs and read-only corpora; never edit
  `Shovas.PLR.e1` or reference profiles. Record sanitized diffs/hashes and
  restore sandbox PLR after runs.
- E2 is still untested: E1's `No AI Control=0` only removes the single-player
  gate; scripted driving in E1 was not an AI test. Conversely, a failed toggle
  under proven PLR/hold is a bounded negative, not proof AI cannot drive.
- Keep stock attempts (E1 1/<=4, attempt 2 reserved now) separate from
  converted full-lap 3/4 + reserved attempt 4 and closed pit-in 4/4. Converted
  playability remains unproven; do not claim Level 5–7 from stock laps.

## 4. Acceptance criteria and deliverables

- **§1 corrective WU done when:** 20 Hz frozen-position telemetry is rejected
  and normal/stationary/replayed E1 samples pass; keyword-tie ambiguity tested;
  third wedged unstick emits `FAILURE reason=unstick_limit_exhausted` (or
  equivalent) and breaks; outer telemetry failure logs structured `FAILURE`
  and releases inputs; targeted new tests + quick tier green; docs truth
  wording and N41 G088 authority label corrected; no runtime attempts spent.
- **Phase 1b done when:** active hardened E1 regression result archived and
  compared (stock attempt 2/<=4); E2 bounded result archived with exact PLR
  hash/keycode/hold evidence and observable result or exact bounded failure;
  RUNTIME lock released; no converted attempt 4/pit-in spend; N37–N40 still
  deferred. Record `Guidance G091: ACK / APPLIED / DEVIATION` in your own
  board/work-unit record and update N41/mission docs/changelogs/evidence.
