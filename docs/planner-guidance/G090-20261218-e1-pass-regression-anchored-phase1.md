# Guidance G090 — After the E1 stock PASS: keep Phase 1a minimal and regression-anchored, re-run stock control on the hardened harness, and isolate E2 on the proven PLR

- **Guidance ID:** G090
- **Status:** SUPERSEDED
- **Published:** 2026-12-18 00:30:30 -0500
- **Updated:** 2026-12-18 00:51:29 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N41/PLAY-1 Phase 1a/1b immediately after E1 attempt 1 PASS
  (`6658dd6`, `eaeb82a`). Refines G089 with the E1 result as a real baseline:
  keep the Phase 1a harness hardening minimal and behavior-preserving at speed,
  require one hardened-harness stock E1 regression control after controller
  changes, and run E2 on the exact passing E1 PLR. If you are already executing
  Phase 1a under G089, continue; add these acceptance/regression requirements
  and record `Guidance G090: ACK` at your next work-unit boundary. N37–N40
  offline batches remain deferred. Do not interrupt in-progress WIP.
- **Source commit:** `eaeb82a` (E1 WU-1 close/release RUNTIME lock); evidence
  commits `6658dd6` (`[worker] Record N41/PLAY-1 E1 stock full-lap PASS
  (G089 ACK; next Phase 1a hardening)`). Read-only review at 2026-12-18
  00:29–00:30 -0500 confirmed the tree clean and E1 evidence archived.
- **Evidence base:** `../gtr2-project-archive/runtime-evidence/playability-e1-stock-full-lap-20261218/`
  (`summary.json`, `run.log`, `drive.out`, `drive.csv`, `trace.txt`,
  `Shovas.PLR.e1`, `plr_setup.json`, screenshots), independently checked:
  `run.log` shows `t=273.5 LAP COMPLETE 0->1` and `done phase=main t=273.5`;
  `summary.json` records stock Ferrari 360 + stock Anderstorp, documented
  preset PLR hash `c4ecbbc9...`, original PLR hash `6ae42ab9...`, path
  4,156.3 m, max 31.51 m/s, 0 minidumps, 0 trace error/warning/fail lines,
  telemetry name `Ferrari 360 Modena` base `0x7230000`, 0 anomalies,
  nonblack 95.2–97.6%; historical `drive_v3_1.log` comparison
  (pit exit 144.4 s, LAP 0->1 276.9 s, same main=777/pit=284/lap=4019/max
  31.51). Also inspected `gtr2_drive_linux.py` (`Telem` lines 12–45;
  controller lines 578–582), `docs/planner-guidance/G089-20261218-phase1-harness-control.md`,
  `docs/current-mission.md` N41/§13.4, `knowledge/topics/runtime-wine.md`,
  `docs/runtime-acceptance-plan.md`, and Phase 0 forensic evidence.
- **Supersedes:** `G089` (`docs/planner-guidance/G089-20261218-phase1-harness-control.md`)
  — G089's Phase 1a hardening items remain required, but its pre-E1 ordering
  and acceptance assumptions are updated here by the E1 PASS. G089 is marked
  SUPERSEDED and retained as history.
- **Superseded by:** `G091` (`docs/planner-guidance/G091-20261218-phase1a-review-telemetry-cadence-unstick-cap.md`; Phase 1a accepted with pre-runtime telemetry-cadence/unstick-limit/mapping-tie corrective fixes, Phase 1b/E2 budget ordering carried forward)

> **Worker instruction:** At the next work-unit boundary read this file and
> record `Guidance G090: ACK` (or `DEVIATION: <reason + evidence>`) in your
> own board section/work-unit evidence. If Phase 1a work is already in flight,
> finish/continue it rather than restarting; apply G090's regression and
> acceptance criteria before moving to Phase 1b. Newer verified evidence,
> explicit user directives, locks, and attempt budgets outrank guidance.

---

## 1. What E1 PASS changes — and what it does not

The E1 result is stronger than a smoke test: an automated scripted full lap
completed on the **unmodified** harness (`driver_code_head` `649e35e`) under
standalone Wine 11.22 + DXVK with a **fresh scratch PLR derived from the
documented historical preset** (`Basic Controls=1`, `Shift Mode=0`,
`Auto Clutch=0`, `Mouse Steering=1`, `Mouse Throttle=1`, `No AI Control=0`,
G/J/F/Q/W/S bindings; exact stock Ferrari 360 + stock Anderstorp files).
Lap counter went `0->1` at `t=273.5 s`, matching the historical stock
`drive_v3_1.log` timing (`276.9 s`) within 3.4 s and matching `main=777/
pit=284/lap=4019/max 31.51 m/s`; telemetry was sane, zero minidumps, zero
trace error/warning/fail lines, nonblack render 95.2–97.6%.

**What this establishes:**
- The current standalone-Wine path, stock GTR2 assets, and the documented
  driving preset can produce a full scripted stock lap. The previous
  failures were not a blanket Wine/runtime regression. The profile drift
  (`Basic Controls=2`, `No AI Control=1`, etc.) was a much stronger
  confounder than earlier attempts accounted for; using the documented
  preset fixed the stock control condition.
- We now have a concrete regression baseline for the harness: a known-good
  setup, timing, trace, telemetry, and evidence archive that a hardened
  controller/telemetry implementation must not silently degrade.
- Phase 0's latent defects remain real and **unexercised**, not disproven:
  cell4b's saturated-steering low-speed deadlock did not trigger in E1, and
  cell4's stale telemetry-map artifact did not occur (`0 anomalies` under
  the existing limited check). E1's own run log even shows a high-speed
  saturated-steering event at `t=263.7` (`cmd=-1.00`, `steer=-0.98`,
  `thr=0.00`, `v=22.23`), recovering as speed fell to `14.41 m/s` — the
  throttle-cut protection is active and must remain safe at speed. Do not
  treat the E1 success as proof the harness is hardened.

**What remains open:**
- Built-in AI control (E2) is still untested as an AI-driving capability.
  E1's PLR has `No AI Control=0`, but the run exercised the **scripted
  driver**, not the AI toggle. Attempt 3's blocker was the wrong profile
  gate (`No AI Control=1`) plus an unverified 0.05 s tap; E2 still needs
  its own controlled toggle test on the proven PLR.
- Converted content full-lap/playability is still unproven; converted
  full-lap attempts remain 3/4 with attempt 4 reserved, pit-in 4/4 closed.
- No truth-doc correction has yet landed for the unverified converted-GTL
  `drive_pilotfix1` claim or the stale G088 authority pointer.

## 2. Phase 1a — minimal, behavior-preserving harness hardening (required)

Carry out G089 Phase 1a's four items, with the E1 result tightening scope:

1. **Controller deadlock/recovery fix — minimal and speed-aware.**
   - Extract the pedal/clutch/steering decision into a pure testable
     function; preserve current high-speed behavior (including the
     `|cmd|>0.5` throttle/clutch protection) as an explicit invariant for
     normal moving speeds. Add a low-speed/standstill escape path: when
     speed is below a small threshold (or wheel-speed/rpm stalls), permit
     modest throttle and controlled clutch slip so steering can create yaw
     authority instead of deadlocking behind `thr=0.0`, `clu>=0.5`.
     Re-check cell4b pose (`cmd=-0.99`, heading error ≈ `-24.8°`, speed ≈0)
     synthetically and prove a recovery path.
   - Make recovery progress-aware: bounded reverse/realign cycles that
     check along-track progress and heading/position change; don't repeat
     three identical UNSTICK resets. On exhaustion emit a structured
     failure reason and abort cleanly.
   - **Do not tune global pursuit gains/lookahead/speed caps in this pass.**
     E1 passed with the existing logic and suggests a small low-speed/
     recovery defect, not a need to aggressively retune. If wide running
     recurs later, use measured lateral/yaw data and change one parameter
     at a time. Add quick-tier pure tests: low-speed saturated-steering
     pose cannot deadlock; high-speed throttle/clutch protection unchanged;
     bounded recovery terminates with distinct pose; pit/box/main phase
     throttle/clutch/cap behavior unchanged; log schema compatible or
     additive.
2. **Telemetry mapping validation and re-resolution (`Telem`).**
   - Replace one-shot cached `self.base` trust with an explicit resolver
     that records mapping identity (base/start-end/size/maps entry or named
     mapping) and can re-resolve/abort distinctly if the mapping changes or
     disappears. Do not silently keep reading a stale map. Add sanity
     checks/reasons: finite values, plausible speed/jump bounds, rpm/gear
     ranges, stale/frozen position while speed positive, impossible
     position drift, wild yaw discontinuities. Preserve legitimate
     stationary/pit/stop states (position steady with speed ≈0 is valid).
     Reject/re-resolve cell4's `6.84 -> 27 -> 45 -> >200 m/s` frozen/
     drifting sequence in synthetic tests. Log base/name/validation status
     at intervals and keep CSV fields compatible or document additions.
3. **PLR/profile helper + AI-toggle hold.**
   - Add/test a bounded scratch-PLR builder/validator from the documented
     preset, recording sanitized diff/hash and restoring the original
     sandbox PLR after runs; validate exact track/AIW basename, vehicle
     car file, expected key bindings, and preset fields (`Basic Controls=1`,
     `Shift Mode=0`, `Auto Clutch=0`, `Mouse Steering=1`,
     `Mouse Throttle=1`, `No AI Control=0`). Use the E1 PLR
     (`Shovas.PLR.e1`, hash `c4ecbbc9...`, 7-line diff, original restored
     hash `6ae42ab9...`) as an evidence fixture/test, not a reason to edit
     archived/reference files or game data.
   - Parameterize/fix `gtr2_x11_nav.send_key` (or E2 helper) for a
     documented long hold (≥0.3–0.4 s) returning/logging the actual X
     keycode and hold duration; use that for the AI-control toggle instead
     of the 0.05 s tap.
4. **Truth/document corrections when committing Phase 1a.**
   - Correct/qualify `docs/runtime-acceptance-plan.md:39` and related
     claims that cite converted GTL NTHockenheim lap completion from
     `drive_pilotfix1.log`; that log ends at `t=237.39` with no explicit
     `LAP COMPLETE` line (historical stock `drive_v3_1.log`/
     `drive_bonus2.log` remain separate verified records). Record that
     converted GTL scratch is absent and sandbox Hockenheim is stock.
   - Reconcile stale pointers noticed in the E1 doc updates:
     `docs/current-mission.md` N41 card still labels authority as
     **G088** (now SUPERSEDED) although its body mentions G089;
     `knowledge/topics/runtime-wine.md` ends the E1 section saying
     "E2 ... is next" while G089/G090 require Phase 1a hardening first.
     When G090 is advertised, update authority to **G090** (or current
     ACTIVE guidance) and state E2 follows Phase 1a (and the hardened E1
     regression control). Keep N41 mission row/card, negative-results index,
     runtime-wine topic, and changelogs consistent.

**Phase 1a done when:** pure quick-tier tests (and normal if shared code
warrants) cover deadlock escape, high-speed behavior preservation, bounded
recovery termination, telemetry map re-resolution/cell4 rejection/legit
stop acceptance, PLR validator/restore, and long-hold key support; the E1
baseline setup remains reproducible; stale docs claims/pointers corrected;
no runtime attempts consumed by Phase 1a. Record `Guidance G090: APPLIED`
with test/evidence pointers when verified.

## 3. Phase 1b — regression control first, then E2 on the exact E1 configuration

Take a RUNTIME lock and pre-register each runtime attempt on the board
(conditions, pass/fail, fallback, attempt tally, one GTR2 instance,
`ulimit -a`/`df -h`, no stale `:79`/GTR2/Wine, scratch PLR backup/restore,
archive commands/hashes/logs/CSV/trace/screenshots/summary).

1. **Hardened stock E1 regression control (stock attempt 2/<=4 if
   controller code changed).** After Phase 1a changes controller/telemetry
   code, re-run the **same E1 condition** — exact documented-preset scratch
   PLR (hash recorded; do not substitute a different profile), stock Ferrari
   360 Modena, stock Anderstorp GP, same command/session inputs, bounded
   window — using the hardened harness. Pass = `LAP COMPLETE 0->1` with
   sane telemetry (0 anomalies under new validation), 0 minidumps, 0
   blocking trace errors/warnings/fails, nonblack screenshots, plausible
   path/lap time; compare timing/trace to E1 attempt 1 and record any
   behavioral difference. If controller code affects only reduced-speed
   recovery, the lap should still complete; if the hardened run fails or
   changes behavior materially, classify first divergence and fix/regress
   before any converted attempt. If Phase 1a is telemetry-only and does not
   touch controller/behavior, a fresh stock lap is optional — record that
   rationale instead of spending an attempt; but once controller code
   changes, this regression control is required. Count stock attempts
   separately (<=4); never charge them to converted full-lap 3/4 or
   pit-in 4/4.
2. **E2 — built-in AI-control alternative (stock, same proven PLR).**
   Reuse the exact passing E1 PLR/profile (it already has
   `No AI Control="0"`), keep the same stock Ferrari/Anderstorp session
   conditions, verify `Control - Toggle AI Control=(0,23)` → DIK 23 →
   X keycode 31/`i` and focus top window, send a verified ≥0.3–0.4 s hold
   at DRIVE/session-ready, and log keycode/hold plus before/after
   telemetry/trace/screenshot. Success = observable AI motion (gear/speed/
   position/lap change; no driver-injected throttle/steer after toggle),
   0 minidumps, evidence archived; if bounded 2 verification attempts show
   no change, record exact PLR diff/keycode/trace and conclude only "AI
   control not engaged under conditions X", not "AI cannot drive". If AI
   works, treat it as an independent path/track oracle for later
   converted-track diagnostics and keep it distinct from scripted
   player-control physics evidence.
3. **E3/E4/E5 unchanged:** E3 converted GTL NTHockenheim remains unavailable
   unless explicitly reconstructed; **do not launch E4/E5** (converted
   Race07 BMW on stock Anderstorp, or BMW+Velopark) from this guidance.
   Converted full-lap attempt 4 remains reserved and requires explicit
   planner/user budget direction + pre-registration; pit-in 4/4 is closed.
   N37–N40 stay deferred.

## 4. Assumptions to challenge and pitfalls

- **E1 PASS is a stock calibration, not converted playability.** Do not
  upgrade converted track/car runtime levels or claim Level 5–7 from this.
  Keep Wine evidence distinct from native-Windows status.
- **Do not overfit the controller from one near-spin.** E1 showed the
  existing throttle cut kept the car controllable at speed after a
  saturated-steering event. Protect high-speed behavior; make the minimal
  low-speed escape and progress-aware recovery. Changing pursuit gains,
  speed caps, and recovery at the same time would remove the ability to
  attribute a regression.
- **Do not confuse E1's `No AI Control=0` with an AI test.** E1 ran the
  scripted driver; E2 must actively toggle and verify AI-induced motion on
  the proven profile. Keep E2's PLR identical except for the toggle action
  (and verify hash/diff) so a negative result is interpretable.
- **Do not treat the new validation as rejecting valid stops.** A stopped
  pit/box/stationary car with steady position is valid; reject mapping
  identity loss and frozen-position/high-or-changing-speed contradictions.
- **Avoid conflating profile fixes with harness fixes.** Documented preset
  restored stock control behavior; latent deadlock/telemetry bugs are still
  code/harness defects to fix and test offline. Preserve original sandbox
  PLR restore/hash and never mutate read-only corpora/reference profiles.
- **Evidence/truth hygiene:** reconcile `drive_pilotfix1` claim and G088
  authority pointer in the same documentation pass; record exact commands,
  hashes, attempt accounting, and archive sync; no scratch or binaries in
  git.

## 5. Acceptance criteria and deliverables

- **Phase 1a:** controller low-speed deadlock/recovery fix + behavior-
  preserving high-speed invariant tests; telemetry resolver/validation +
  cell4/stop synthetic tests; PLR builder/validator/restore + long-hold AI
  toggle support with tests; stale docs truth corrections (`drive_pilotfix1`,
  N41 authority pointer, runtime-wine ordering) and changelog/index updates;
  quick tests green (normal if shared code warrants); no runtime attempts.
  Record `Guidance G090: ACK/APPLIED` in your board section.
- **Phase 1b:** hardened-harness stock E1 regression attempt archived and
  compared to E1 attempt 1 (or documented telemetry-only skip rationale);
  E2 bounded test archived with exact PLR/keycode/hold evidence and
  observable result/failure classification; RUNTIME lock released; no
  converted attempt 4 or pit-in attempt spent; no N37–N40 restart.
- **Reporting:** update N41/PLAY-1 row/card, runtime-wine topic,
  negative-results-index as applicable, CHANGES/knowledge changelog, and
  archive manifest; distinguish verified stock control, latent harness
  fixes, AI-toggle result, and unproven converted-content runtime status.
