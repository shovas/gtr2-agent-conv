# Guidance G089 — Harden the harness before judging playability: fix controller deadlock + telemetry validation, then run controlled stock lap/AI calibration

- **Guidance ID:** G089
- **Status:** SUPERSEDED
- **Published:** 2026-12-18 00:16:21 -0500
- **Updated:** 2026-12-18 00:30:51 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** Immediate N41/PLAY-1 Phase 1 execution (next work-unit boundary after
  the currently running E1 attempt 1). Supersedes G088's Phase 1 ordering and
  assumptions based on the completed Phase 0 forensic evidence; N37–N40
  offline batches remain deferred. Do not interrupt the active E1 attempt.
- **Source commit:** `649e35e` (Phase 0 completion) plus read-only review of
  `../gtr2-project-archive/runtime-evidence/playability-forensic-20261217/`
  (`forensic_report.json`, `phase1_preregistration.json`, `README.md`),
  `gtr2_drive_linux.py`, archived acceptance logs, and docs at 2026-12-18
  00:14–00:16 -0500. Worker Phase 1 open commit `45871c4` and its active
  runtime attempt are **not** treated as finished evidence.
- **Evidence base:** Phase 0 forensic report/README/pre-registration;
  `gtr2_drive_linux.py` (`Telem`, controller main loop lines 578–582);
  `../gtr2-project-archive/runtime-evidence/acceptance/drive_v3_1.log`,
  `drive_bonus2.log`, `drive_pilotfix1.log`;
  `../gtr2-project-archive/runtime-evidence/velopark-full-lap-attempts-20261216/`;
  `../gtr2-project-archive/runtime-evidence/velopark-fulllap-attempt3-cell12-20261216/`;
  `docs/current-mission.md` N17/N18/N41, `docs/negative-results-index.md` §13,
  `knowledge/topics/runtime-wine.md`, `docs/runtime-acceptance-plan.md`,
  `docs/status-handoff.md`, `docs/gtr2-runtime-setup.md`.
- **Supersedes:** `G088` (`docs/planner-guidance/G088-20261217-playability-runtime-acceptance.md`)
  — Phase 0 goal fulfilled; G088 Phase 1 ordering/assumptions updated here.
  G088 is marked SUPERSEDED and retained as history.
- **Superseded by:** `G090` (`docs/planner-guidance/G090-20261218-e1-pass-regression-anchored-phase1.md`; E1 attempt 1 PASS provides the stock baseline, Phase 1a items retained with regression-anchored acceptance + hardened E1 regression gate + E2 on exact passing PLR)

> **Worker instruction:** If the pre-registered E1 attempt 1 is still running,
> let it finish cleanly and archive its evidence first; do not kill/restart it
> or touch its WIP. At the next work-unit boundary record `Guidance G089: ACK`
> (or `DEVIATION: <reason + evidence>`) in your own board/work-unit evidence.
> Then apply this prompt with your own judgment. Newer verified evidence,
> explicit user directives, locks, and attempt budgets outrank guidance.

---

## 1. What Phase 0 changed — and why G089 exists

Phase 0 produced concrete, load-bearing evidence that resolves three prior
ambiguities and changes the right order of Phase 1 work. These are the facts
to build on (verify details in `playability-forensic-20261217/`; do not simply
accept my summary where source lines disagree):

1. **Cell4b's Velopark stop was a controller deadlock, not a wall/track
   collision.** Stop `(123.05,-278.49)` maps to main wp146
   `(120.12,-275.43)`, lateral `-3.43 m` within `5.1 m` right width; all 242
   collidable TRK GMTs were scanned: only smooth `ROAD22` (`d <= 0.24 m`,
   y-spans 0.03–0.08 m), rumble `RMBL01` (`d <= 0.77 m`, y-spans 0.04–0.10 m)
   and `GRASS12` (`d <= 1.87 m`, y-spans 0.03–0.34 m) lie within 8 m; nearest
   wall `TWALL01/02` is 13.66 m away; HAT is valid and flat ~1.90–2.02 m.
   Recomputing the controller at that pose gives lookahead 8.34 m, heading
   error `-24.8°`, `cmd=-0.99`; lines 578–582 then force `thr=0.0` and
   `clu>=0.5` whenever `|cmd|>0.5`. At ~0 speed steering cannot reduce heading
   error, so the car is permanently starved of throttle; the logged state
   (`cmd=-1.0`, `thr=0.0`, `clutch=1.0`) and three UNSTICK resets returning to
   the same pose corroborate this. **Do not blame Velopark geometry, do not
   spend converted full-lap attempt 4 on a wall hypothesis, and do not treat
   the converted track as disproven.**
2. **Cell4's post-112 s runaway telemetry was a telemetry-map artifact, not a
   physics failure.** `Telem.__init__` caches one 40960-byte mapping base and
   `read()` preads it forever with no identity revalidation or sanity bounds;
   cell4 shows speed climbing 6.84 → 27 → 45 → >200 m/s while position freezes
   near `(2.5,-430)` then drifts thousands of metres, rpm pinned ~1862, wild
   yaw; cell4 base was `0x7190000` vs cell4b `0x7990000`. Do not infer physics
   corruption from unvalidated telemetry; fix validation before any further
   runtime comparison.
3. **AI-control attempt 3 did not test whether built-in AI can drive.**
   Current sandbox PLR line 47 has `No AI Control="1"` (AI never controls car
   except autopit); `Allow AI Control="1"` at line 510 is under multiplayer.
   Binding `(0,23)` → DIK 23 → X keycode 31/`i` is correct, but
   `gtr2_x11_nav.send_key` defaults to a 0.05 s tap versus documented
   ≥0.3–0.4 s toggle holds. Primary blocker is the PLR gate; secondary
   unverified short hold.
4. **Profile provenance needs correction.** The archived
   `runtime-evidence/configs/gtr2_full_sandbox/.../Shovas.PLR` is the stock
   reference profile (Magny-Cours/Lister Storm, `Basic Controls=2`,
   `Shift Mode=3`, `Auto Clutch=1`, `Mouse Steering=0`, `Mouse Throttle=0`,
   `No AI Control=1`), **not** the historically documented Dec-05 driving
   preset (`Basic Controls=1`, `Shift Mode=0`, `Auto Clutch=0`,
   `Mouse Steering=1`, `Mouse Throttle=1`, `No AI Control=0`). Current sandbox
   PLR matches mouse/shift fields but differs on `Basic Controls=2` and
   `No AI Control=1`. No preserved successful preset file was found, so a
   fresh scratch PLR reconstructed from documented values is reasonable — but
   record its hash/diff and verify input response live; do not assume the
   profile drift is the sole cause (cell4b steering/gear channels worked).
5. **Historical success evidence is narrower than G088 stated.** Archived
   `drive_v3_1.log` (stock Anderstorp) has explicit `t=276.9 LAP COMPLETE
   0->1`; `drive_bonus2.log` has `t=273.5 LAP COMPLETE 1->2` with bonus pit-in;
   those are real old-runtime stock full-lap records. But archived
   `drive_pilotfix1.log` ends at `t=237.39` with **no explicit `LAP COMPLETE`
   line** despite `docs/runtime-acceptance-plan.md:39` claiming one at
   238.2 s. Treat the converted-GTL full-lap claim as **unverified/contradicted
   by the archived log** until proven otherwise; correct/qualify the doc claim
   when updating records. Sandbox Hockenheim is stock GTR2Steam content
   (40/40 hashes identical), not converted GTL; converted GTL scratch is
   absent; converted Race07 BMW is installed for budget-gated E4.
6. **E1 attempt 1 is active now:** Worker opened phase 1 (`45871c4`) and
   claimed RUNTIME LOCK at 00:14:54, pre-registering stock Ferrari 360 +
   stock Anderstorp with fresh documented-preset PLR, attempt 1/4 stock
   calibration. Let it complete; capture its result before making changes.

**What remains unknown:** whether current standalone Wine can complete a stock
lap with a corrected harness/PLR; whether built-in AI works with
`No AI Control=0` and a proper hold; whether the Velopark/Bavaria failures are
fully explained by harness bugs or hide track/physics issues; whether converted
content completes a lap; and whether lap completion meets source-fidelity
expectations.

## 2. Recommended strategy — fix known harness defects *before* more runtime attempts

**Key strategic judgment:** Phase 0 already reproduced two code-level harness
defects offline. Running further runtime attempts with a controller that can
deadlock at saturated steering and a telemetry reader that silently trusts a
stale mapping would turn runtime attempts into noisy debugging and risk
misclassifying content failures. **Implement and offline-test the harness
fixes first (Phase 1a), then run bounded runtime calibration (Phase 1b).** The
already-running E1 attempt 1 is the control pre-registration; keep its result
as baseline/diagnostic data, but do not burn additional stock attempts on the
unmodified harness after it finishes.

### Phase 1a — Offline harness hardening and tests (no runtime lock/attempts)

1. **Controller deadlock and recovery fix (`gtr2_drive_linux.py`)**
   - Refactor the main-phase pedal/clutch/steering decision into a pure,
     testable function (or small module) so it can be tested without a game.
     Current unconditional rule at lines 578–582:
     `if abs(cmd)>0.5: clu=max(clu,0.5); thr=0.0` must not starve a nearly
     stationary car whose heading error cannot change without motion.
   - Design a **speed-aware control law**:
     * At low speed / standstill (e.g. speed below a small threshold or
       wheel-speed/rpm stall condition), allow modest throttle and controlled
       clutch slip to move the car and create yaw authority, while steering
       toward the lookahead/track center; do not require `|cmd|` to shrink
       before throttle is available. When moving at speed, retain throttle
       cut/clutch protection for large steering errors to avoid spinning.
     * Add bounded recovery when off-line/against track limits: check along-track
       progress and heading/position change after recovery; reverse only far
       enough/adjust steering so the retry pose differs. Avoid the current three
       identical UNSTICK cycles; bound cycles and abort with a structured
       failure reason if no progress.
     * Consider adding lateral/cross-track error to steering or a curvature/
       speed-aware lookahead to reduce the run-wide pattern (cell4b lateral
       drift -2.77 → -3.43 m at 19–22 m/s on wp132–146). **Prefer a minimal,
       evidence-driven fix first:** control logic has been unchanged since the
       historical successful `d208dad` logs, so prove the minimal deadlock/
       recovery fix on stock control before changing global gains or speed
       caps. If wide running recurs in E1, tune with measured lateral/yaw data
       rather than blind aggression.
   - Add unit tests (quick-tier): synthetic stop pose with large heading error
     must not deadlock (throttle/clutch response non-zero and recovery makes
     progress); high-speed large-cmd behavior remains safe; recovery terminates
     with bounded cycles and distinct pose; no regression in pit/box/main
     phase throttle/cap logic. Test pure functions, not the live XTest loop.
   - Keep CLI/log schema compatible or clearly document additions; add
     structured stop/failure reason lines to aid post-mortems (e.g.
     `FAILURE reason=...`).
2. **Telemetry mapping validation and re-resolution (`Telem`)**
   - Replace the one-shot cached `self.base` assumption with an explicit map
     resolver that records mapping identity (start/end, size, `/proc/pid/maps`
     entry or named mapping) and can re-resolve if the mapping disappears or
     changes. Confirm the vehicle/track identity/name and expected telemetry
     fields; do not silently select a random 40960-byte writable mapping.
   - Add pure validation checks (and log base/name/row-rate at intervals):
     finite floats; plausible speed bounds (e.g. reject > ~100 m/s or
     impossible jumps/inconsistent position), rpm/gear ranges, position jumps/
     drift while speed positive, frozen position with changing speed, wild yaw
     discontinuities. Treat legitimate stationary/pit/stop phases as valid
     (position frozen with speed ~0 is expected); detect identity/mapping loss
     and abort/re-resolve cleanly with a distinct error/classification instead
     of feeding corrupted data to controllers.
   - Ensure cell4's runaway sequence is rejected/re-resolved in tests; add
     unit tests with synthetic mapping/read helpers (monkeypatch/resolver
     injection) and keep real-runtime probe bounded. Preserve CSV fields or
     document added columns.
3. **PLR/profile helper and input validation**
   - Add a small, bounded helper/script (or documented validation in the
     harness) that builds a scratch PLR copy from the documented historical
     preset values, backs up the original, records sanitized diff/hash, and
     verifies:
     `Track File` and `AI Database File` match the `--aiw` layout basename,
     `Vehicle File` matches the selected car, key bindings map to expected
     DIK/X keycodes, and `Mouse Steering/Throttle`, `Shift Mode`, `Auto Clutch`,
     `Basic Controls`, `No AI Control` values are as intended. Never edit
     `../isimotor` or archived reference PLRs; restore the original scratch
     PLR after each run (E1 script already does this).
   - Fix/parameterize `gtr2_x11_nav.send_key` (or the E2 helper) to support a
     documented long hold (≥0.3–0.4 s) and log the actual X keycode/hold sent;
     use that for AI-control toggle rather than the 0.05 s tap.
4. **Evidence/truth docs corrections (when committing Phase 1a)**
   - Correct/qualify `docs/runtime-acceptance-plan.md:39` and related
     status/format-findings claims about converted GTL NTHockenheim where the
     archived `drive_pilotfix1.log` lacks `LAP COMPLETE`; retain the historical
     stock `drive_v3_1.log`/`drive_bonus2.log` records as separate evidence.
   - Add/retain negative-result entries for wall hypothesis, telemetry artifact,
     AI-toggle PLR gate, and archived-PLR mislabel; update
     `knowledge/topics/runtime-wine.md`, mission/N41 and changelogs per
     protocol. Do not claim runtime revisions as Level 5–7 until verified.

### Phase 1b — Bounded stock runtime calibration (RUNTIME LOCK, pre-registered)

Use the hardened harness. First let the already-running E1 attempt 1 finish and
archive its result; treat it as diagnostic/control baseline, count it in the
stock E1 attempt tally (<=4), and do not rerun the unmodified harness
mindlessly. Pre-register every subsequent run (conditions, pass/fail,
fallback, attempt count) on the board under RUNTIME LOCK. One GTR2 instance at
a time; `ulimit -a`/`df -h "${TMPDIR:-/tmp}"`; verify no stale `:79`/GTR2/wine;
backup/restore scratch PLR; archive commands, sanitized PLR/TRK/AIW/car
hashes, CSV/trace/log/screenshots/summary under
`../gtr2-project-archive/runtime-evidence/playability-e1-stock-full-lap-20261218/`
or dated task dirs.

1. **E1 — Stock full-lap control (stock Ferrari 360 + stock Anderstorp GP).**
   Conditions: matching `3ANDERSTORP.trk` + `3Anderstorp.AIW` + Ferrari car,
   fresh documented-preset scratch PLR with recorded diff/hash, standalone
   Wine 11.22 + DXVK. Success: telemetry lap counter increments 0→1, full lap
   path/lap time consistent with `lap_length=4019` / ~277 s historical stock
   record (report measured, no exact-time gate), 0 minidumps, 0 blocking
   trace errors (record known nonfatal warnings separately), rendered
   screenshot ≥95% nonblack, telemetry map sanity passed throughout. If it
   fails: classify first divergence vs `drive_v3_1.log` (pit box/merge/pit/
   main, steering/throttle-cut/shift/anti-stall, PLR binding/input, telemetry
   map); test one hypothesis per attempt; stop after two identical failures
   without a new hypothesis. Stock calibration attempts are tracked separately
   (<=4) and **must not consume converted full-lap attempt 4 or pit-in 4/4**.
2. **E2 — Built-in AI-control alternative (stock practice, scratch PLR).**
   Copy PLR to scratch, set `No AI Control="0"` (verify exact line and backup;
   leave `Allow AI Control` multiplayer value as-is), verify
   `Control - Toggle AI Control=(0,23)` → X keycode 31/`i`, focus top window,
   send a verified ≥0.3 s hold after DRIVE/session ready, and log keycode/
   hold + telemetry/trace state before/after. Success: observable AI motion
   (gear/speed/position/lap change, no driver throttle/steer after toggle),
   0 minidumps, evidence archived. If bounded 2 verification attempts show no
   change, record exact PLR diff/keycode/trace and conclude nothing beyond
   "AI control not engaged under conditions X"; do not claim AI cannot drive.
   If AI works, evaluate it as an independent **path/track/AI oracle** for
   later converted-track checks and AI-lap acceptance; keep it distinct from
   scripted player-control physics tests.
3. **E3 — converted GTL NTHockenheim reproduction:** currently unavailable
   (scratch absent; sandbox Hockenheim is stock GTR2Steam). Skip/deprioritize
   unless a later explicit plan reconstructs the converted GTL package; do not
   treat the unverified historical claim as a control result.
4. **E4/E5 — converted-content gates:** **do not launch** converted car
   (Race07 BMW on stock Anderstorp) or converted car+track (Velopark) full-lap
   runs from this guidance alone. E4 requires board pre-registration plus
   explicit planner/user budget direction (existing converted full-lap 3/4,
   attempt 4 reserved; pit-in 4/4 closed); E5 requires Phase 1a/1b baseline
   validated, offline re-audit of any converter/harness fix, and explicit
   authorization before spending attempt 4. Never silently reset counters or
   include stock calibration in converted budgets.

### Phase 2 — Turn results into reusable acceptance/fidelity evidence

- If E1 succeeds, record the first verified stock full-lap baseline under the
  current standalone-Wine path with fixed harness/PLR; compare path/lap time/
  telemetry sanity to archived stock record, and use it as the control row for
  future converted-content cells.
- Add source-fidelity checks in the same evidence: for stock comparison,
  verify lap path distance vs AIW `lap_length` (4019), gear/RPM/speed/shift
  trace plausibility, no hidden errors; for later converted cars, compare
  `.hdc/.eng/.grb/.tyr` constants to observed telemetry and record unmapped/
  fallback fields; for tracks, verify path/waypoint coverage, collisions/
  materials/visual; keep offline/Wine/native/source-fidelity statuses separate
  in docs/matrix.
- Generalize only what is proven: pure harness/validation helpers + tests;
  do not rewrite the whole driver or chase lap time before correctness and
  reliability are demonstrated.

## 3. Assumptions to challenge and pitfalls

- **Do not treat the wall/track hypothesis or AI-failure test as settled**;
  Phase 0 refuted/confounded them. Do not spend attempt 4 on a geometry fix or
  declare AI cannot drive from a `No AI Control=1` run.
- **Do not assume the controller deadlock fix alone makes every run pass.**
  It only removes a reproduced low-speed trap; E1 may reveal platoon/pit/input/
  path issues or running-wide behavior requiring measured tuning. Avoid
  simultaneous changes (profile + controller + track + car) in one attempt;
  one variable per run, record exact PLR/AIW/track/car hashes.
- **Do not trust the historical converted-GTL claim without its explicit log
  line;** `drive_pilotfix1.log` ends at t=237.39; use stock `drive_v3_1`/
  `drive_bonus2` as the verified archived control evidence, and reconstruct
  fresh consistent evidence for anything else.
- **Profile drift is a hypothesis, not proven sole cause.** `Basic Controls`
  2 vs 1 and `No AI Control` 1 vs 0 need controlled checking; mouse/shift
  channels worked in cell4b. Record sanitized diff/hash and restore scratch
  PLR; never modify reference/archived PLR or game binaries.
- **Telemetry validation must not reject legitimate stops.** Distinguish a
  stationary pit/stop (speed~0, position steady) from frozen position with
  high/changing speed; validate mapping identity too, not just numeric ranges.
- **Guard against lingering runtime/process state.** Check display `:79`,
  GTR2/Wine/Xvfb, minidumps, trace freshness before every run; one instance;
  bounded `nice`/`ionice`/`ulimit`; clean scratch/TMPDIR; archive evidence
  outside git.
- **Do not claim playable/Level 5–7 from lap counter alone.** Include render,
  telemetry integrity, path/lap distance, error trace, and later source-
  fidelity checks; distinguish Wine vs native Windows; never push without a
  fresh explicit user prompt.

## 4. Acceptance criteria, budgets, and deliverables

- **Phase 1a done when:** controller deadlock/recovery fix and telemetry
  validation/re-resolution are implemented with quick-tier unit/replay tests
  (and normal if shared code warrants), E2 hold fix/PLR validation helper
  exists, cell4b/cell4 state replay tests prove no deadlock/corruption feeds
  control, stale docs claim about `drive_pilotfix1` corrected, and evidence/
  docs/changelogs updated. No runtime attempts required for Phase 1a.
- **Phase 1b done when:** already-running E1 attempt 1 is archived and counted;
  hardened E1 stock full-lap either passes with full evidence or has an exact
  classified blocker with bounded attempts (<=4 stock) and one-variable
  next hypothesis; E2 AI-control either works with observable motion/evidence
  or exact bounded failure; no converted full-lap attempt 4/pit-in budget
  consumed; RUNTIME lock released.
- **Record `Guidance G089: ACK / APPLIED / DEVIATION`** in your own board/
  work-unit record; update N41/PLAY-1 mission card, negative-results-index,
  runtime-wine topic, CHANGES/knowledge changelog, and archive manifest when
  verified results land. G088 remains historical (superseded); keep its
  accepted Phase 0 evidence intact.
- **Scale:** Phase 1a is a bounded offline/harness fix+test pass (one WU/session
  where feasible); Phase 1b is bounded runtime calibration under RUNTIME LOCK;
  converted-content E4/E5 remain separate budget-gated decisions.
