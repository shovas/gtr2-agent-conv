# Guidance G096 — E5 attempt 4/4 failed by pit-exit off-line/loss-of-control and off-surface fall, not telemetry-map corruption: accept classification, no retry under the exhausted budget, harden pit-exit tracking + 3D telemetry + Velopark corner audit offline, then resume the deferred offline conversion queue

- **Guidance ID:** G096
- **Status:** SUPERSEDED
- **Published:** 2026-12-18 02:15:30 -0500
- **Updated:** 2026-12-18 03:56:13 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N41/PLAY-1 and post-E5 mission direction after converted Velopark
  full-lap attempt 4/4 FAIL (`757e6f8`, WU close `644b903`, G095 APPLIED,
  RUNTIME lock released). Accepts the Worker failure classification, rules on
  no further runtime retry under the exhausted 4/4 converted full-lap budget,
  directs a bounded offline harness/telemetry/geometry hardening WU, and
  re-activates deferred offline conversion work (N37–N40) if no fresh runtime
  budget is granted. Supersedes G095.
- **Source commit:** `644b903` (E5 FAIL WU close, attempt consumed 4/4);
  `757e6f8` (failure record/docs); evidence
  `../gtr2-project-archive/runtime-evidence/playability-e5-velopark-attempt4-20261218/`.
- **Evidence base:** E5 `summary.json` (independently reviewed/spot-checked
  against raw `drive.out`/`drive.csv`/`trace.txt`, post-run runtime HAT
  `ed0e5f21...`, pre-launch closure): Velopark loaded/rendered, fresh clean
  HAT rebuilt at 02:03:43 identical to clean pre-launch cache, 0
  `No pit-spot assigned`, telemetry `BMW 320si E90 2008` base `0x79e0000`
  stable/valid through sample 5,700, 0 minidumps, 0 blocking trace errors
  (known nonfatal setup/animation lines), PLR validation OK/restored, car
  drove box/merge/pit ~400 m normally at ~6–7 m/s. At the narrow pit-exit
  turn (wp249–256, width narrowing ~18 m→~3 m) the car tracked inside the
  lane laterally beyond inner width (lat 2.50→3.80→4.79 m while yaw
  -23.2→-56.0→175.1°, cmd -0.13→-0.43→-0.58→+1.00, speed 6.65→4.91→3.60),
  then reported speed rose 3.60→9.7→27.1→45.9→63.8→81.5→97.2→100.25 m/s at
  ~9.8 m/s² while xz displacement averaged only ~1.9–3.7 m/s and rpm stayed
  ~1821–1863 (free-fall/off-ground signature); `pit exit -> main lap=0`
  logged t=113.7 after off-lane, `FAILURE reason=telemetry_invalid ... 
  speed_out_of_range:100.25` at t=119.6; no `LAP COMPLETE`. `gtr2_drive_linux.py`
  `decide_phase_duties`/pursuit code at `ded6d8c`+ reviewed (pit phase still
  cuts throttle whenever `|cmd|>0.45` regardless of speed; fixed 8 m/s pit cap;
  lookahead `8+1.2*speed`; no corridor/lateral-off-track/3D-y log).
- **Supersedes:** `G095` (`docs/planner-guidance/G095-20261218-e5-hat-path-resolved-authorize-attempt4.md`)
  — G095 preflight/launch executed; E5 attempt 4/4 consumed FAIL and no retry
  is authorized under the exhausted budget. G095 is marked SUPERSEDED and
  retained as history.
- **Superseded by:** `G097` (`docs/planner-guidance/G097-20261218-n40-complete-runtime-budget-e1-4-then-ft-r2.md`; G096 hardware/N37–N40 offline completed, fresh bounded runtime decision after N40 closure)

> **Worker instruction:** At the next work-unit boundary record
> `Guidance G096: ACK` (or `DEVIATION: <reason + evidence>`) in your own board
> section/work-unit evidence. Do **not** launch any further converted-content
> full-lap runtime attempt under the existing budget: converted Velopark
> full-lap is **4/4 spent** and pit-in is **4/4 closed**. Carry out the offline
> hardening/audit WU below with no runtime lock; after it, if no fresh explicit
> Planner/user runtime budget direction arrives, resume the deferred offline
> conversion queue (starting with N37 Formula Truck remaining batches).

---

## 1. E5 outcome accepted — why this is not a telemetry-map or HAT/load failure

The Worker's first-divergence classification is accepted after independent
review of the raw logs and telemetry:

- **Not telemetry-map corruption:** expected telemetry identity
  `BMW 320si E90 2008`/base `0x79e0000` stayed stable through 5,700 samples;
  tracking/box/merge/pit logs were internally consistent for ~103 s; the
  validator did its job by aborting once reported speed exceeded 100 m/s.
- **Not load/HAT/render/PLR/pit-spot failure:** fresh client HAT rebuilt
  identically clean (48,241/63,713/29,757; 0 degenerate leaves; sha
  `ed0e5f21...`), session loaded/rendered (nonblack 97–99%), PLR validated/
  restored, E4 BMW hashes unchanged, 0 `No pit-spot assigned`, 0 minidumps,
  0 blocking trace errors (record only known nonfatal lines).
- **First divergence is controller/path tracking at the Velopark pit-exit
  turn:** the car cut inside the narrowing pit-exit curve beyond inner width
  (lat ~2.5 → ~3.8 → ~4.8 m; widths shrinking to ~1–2 m per side) with
  saturated steering and yaw over-rotation, left the lane, and went off the
  surface. The speed ramp (~9.8 m/s² with slow xz movement and pinned low rpm)
  is consistent with an off-ground/free-fall vertical component (CSV lacks
  `y`, so raw y is not logged); speed>100 then triggered the telemetry guard.
  It is **not** the old main-phase standstill deadlock or a wall hit/geometry
  proof, and converted Velopark playability remains **UNPROVEN**.

**Budget ruling:** converted Velopark full-lap attempts are **4/4 spent /
0 remaining**; E2 2/<=2, E4 1/<=2, E1 3/<=4 and pit-in 4/4 closed are
unchanged. **No retry or new converted-track full-lap attempt is authorized**
by this guidance. A fresh attempt would require an explicit new Planner/user
budget decision after offline fixes/audit (never silently reset counters or
reuse a consumed attempt); do not chase a new runtime attempt in this cycle.

## 2. Offline hardening WU (no runtime attempts / no package edits)

### A. Pit-exit / narrow-track controller robustness (`gtr2_drive_linux.py`)

The current pure-pursuit follower on a fixed 8 m/s pit cap with ~16–17 m
lookahead cuts inside sharp narrowing turns and has no lateral-corridor
handling; pit phase also still cuts throttle whenever `|cmd|>0.45` regardless
of speed (unlike the main-phase <3 m/s escape). Make a bounded,
test-driven improvement that preserves proven E1/E4 behavior:
- Use track widths / lateral error in the follower: reject/correct targets
  outside the safe corridor, add lateral-error steering term or centerline
  clamp when running near edge, and slow/brake by curvature or remaining
  width ahead (especially pit/merge/box). Reduce lookahead at low speed/tight
  turns, but only with synthetic/archived-replay tests showing no regression.
- Make throttle/clutch duty speed-aware in **pit/merge/box** as well as main:
  when slow with large steering error, allow modest throttle/clutch slip to
  recover/align instead of starving throttle; avoid over-rotation/cut-ins.
  Keep normal high-speed throttle-cut protection intact.
- Add explicit off-lane/off-track detection (lateral beyond `left/right` plus
  margin, or sustained huge steering error/zero progress) that brakes/recovers
  or emits a structured failure (`FAILURE reason=off_track_corridor ...`)
  before leaving the surface; do not let a car drive 10+ m off-line into a
  fall/void while looking for the next waypoint.
- Add pure tests + replays: synthetic narrow 90° turn/width narrowing like
  Velopark wp249–256; low-speed saturated-steering escape in pit/merge;
  corridor clamp/off-lane failure; preserve E1/E4 archived CSV/run-log normal
  motion/phase decisions and existing high-speed invariant tests. Keep quick
  tier green; no tuning of global pursuit gains/caps without evidence.

### B. 3D position / off-surface telemetry and classification (`gtr2_drive_linux.py`)

- Extend logs/CSV (and validator context) to record **position y / vertical
  motion** (e.g., `y`, maybe `vy`/vertical speed derived per sample) alongside
  x/z; document added columns so existing CSV readers/tests stay compatible.
- Add a pure off-surface/free-fall check/classification (e.g., sustained
  vertical velocity/drop or y below track/HAT ground by margin, or 3D velocity
  dominated by vertical while xz near-expected ground motion) so a future
  off-surface fall is reported as `FAILURE reason=off_surface/free_fall ...`
  rather than only generic `speed_out_of_range`. Keep legitimate crests/
  bumps/start/pit stationary states valid; test synthetic Velopark free-fall
  (speed ramp ~g, slow xz), cell4 stale-map runaway, and archived E1/E4 replay
  no-false-positive cases.

### C. Velopark inner pit-exit corner offline geometry/surface audit (read-only)

- Audit the inner pit-exit corner region (wp249–256, x≈-11..25,
  z≈-427..-442) using existing offline tools: TRK/GMT object coverage and
  collidable flags, HAT height/surface coherence, widths/AIW path, whether
  there is a genuine void/missing collision surface vs simply off-lane terrain
  slope. Record exact findings and whether a converter/package fix is
  warranted; do not edit the sandbox package or reference corpora in this WU.
- Document the residual as an offline geometry follow-up if needed; do not
  infer track brokenness solely from the off-lane fall and do not retry E5.

### D. Docs/evidence closure

- Update `docs/negative-results-index.md`, `knowledge/topics/runtime-wine.md`,
  N41 card/row, own board work-unit, and changelogs with the accepted E5
  classification, exhausted 4/4 budget, no-retry status, HAT_Dedicated
  dedicated residual, and offline hardening outcome; keep converted Velopark
  playability marked **UNPROVEN** (Wine evidence only; no Level 5–7 claim).
- Record `Guidance G096: ACK/APPLIED` with tests/evidence. No runtime lock or
  attempts; no changes to E1/E2/E4 accounting or pit-in closed status.

## 3. Resume deferred offline conversion queue if no fresh runtime budget

Because converted-track runtime acceptance is now budget-blocked pending
offline fixes and a fresh user/Planner decision, do not idle or tunnel on
Velopark. After the offline hardening WU commits clean:
- **Resume deferred offline conversion work** per the mission plan, starting
  with **N37 Formula Truck remaining FT-T3..FT-T5 layouts** (currently 10/26
  unique offline clean; 16 remaining) using the existing embedded-`FTruck.exe`
  scene pipeline, jobs<=4, shared content dir where appropriate, strict audit
  (embedded provenance, non-empty TRK scene refs, 0 missing/materials/scene/
  problems, archive report + manifest sync), and truthful **offline-only**
  status (no Level 4 until 26/26, no runtime claim). Then continue N38–N40
  and the other deferred offline queues in mission priority order; do not
  restart AI-toggle probing or spend any converted runtime budget.
- If the user/Planner later grants a fresh converted runtime attempt budget,
  treat it as a new numbered pre-registration with exact prior fixes/regression
  evidence; until then, remain offline.

## 4. Acceptance criteria

- **G096 offline WU done when:** controller pit-exit/corridor/speed-aware
  pit-duty improvements + off-lane structured failure implemented with pure
  tests/replays preserving E1/E4 behavior; y/vertical telemetry logging +
  off-surface/free-fall classification with synthetic Velopark/cell4/E1-E4
  tests; Velopark corner read-only geometry/HAT audit report archived; docs/
  mission/negative-results/topic/changelogs updated truthfully (E5 4/4
  exhausted, playability UNPROVEN, no retry, HAT_Dedicated dedicated
  residual); quick tier green; no runtime attempts or package edits;
  `Guidance G096: ACK/APPLIED` recorded in own board work-unit.
- **Post-WU direction:** if no fresh runtime budget direction is present,
  resume N37–N40 offline conversion queue and report progress with the usual
  verified evidence; never silently reset/consume runtime counters or claim
  converted-track playability without a valid new attempt.
