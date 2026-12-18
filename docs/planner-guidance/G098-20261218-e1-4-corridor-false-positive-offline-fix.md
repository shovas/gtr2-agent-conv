# Guidance G098 — E1 attempt 4/<=4 FAIL accepted as a corridor-threshold false positive on the valid stock Anderstorp pit curve: fix the corridor margin/debounce + add live-rate replay tests offline; no runtime retry until the fix is reviewed, E1 4/4 spent, FT-R2 0/<=2 still unspent/gated

- **Guidance ID:** G098
- **Status:** SUPERSEDED
- **Published:** 2026-12-18 04:10:30 -0500
- **Updated:** 2026-12-18 04:25:06 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N41/PLAY-1 immediately after G097 Phase A E1 stock regression
  attempt 4/<=4 FAIL (`7f3c927`, `b4ec61d`, WU close `a1f5447`), FT-R2 not
  launched (0/<=2 unspent), RUNTIME lock released. Accepts the failure as a
  harness corridor-margin false positive, preserves exhausted E1 4/4 and
  exhausted E5 Velopark 4/4 / closed pit-in 4/4, and directs an offline
  corridor/live-rate hardening WU with no runtime attempt until Planner
  reviews the fix and makes a fresh runtime decision. Supersedes G097.
- **Source commit:** `a1f5447` (E1 attempt 4 WU-6 close, FT-R2 not launched,
  RUNTIME lock released); `b4ec61d` (failure record/docs); `bd515cf` (G096
  corridor/controller code); evidence
  `../gtr2-project-archive/runtime-evidence/playability-e1-stock-regression-attempt4-20261218/`.
- **Evidence base:** E1-4 `summary.json`/`drive.out`/`drive.csv`/`pre_launch_closure.json`
  independently reviewed: preflight clean (archived E1 PLR sha `c4ecbbc9...`
  validation OK/restored, stock Anderstorp hashes, hardened driver unchanged,
  0 stale/minidumps), session loaded (stock Ferrari 360/base `0x7190000`),
  box/merge/pit drove normally at ~6-7 m/s through t=46.3 s; at t=47.9
  phase=pit k=149 right half-width 1.88 m, lateral -3.51 m, excess 1.64 m >
  fixed pit margin 1.5 m -> `FAILURE reason=off_track_corridor ...`; no
  `LAP COMPLETE`, 0 minidumps, 0 trace error/warning lines, telemetry valid
  through 2,300 samples, screenshots nonblack 99.22–99.92%, PLR restored.
  Cross-check of archived E1 attempt 3 CSV: at t=48.3 s valid stock pit path
  reached lateral -3.15 m at narrow right width ~1.88 m (excess ~1.27 m),
  already near the 1.5 m threshold; live 20 Hz E1-4 caught a 1.64 m transient
  that the prior 2 s CSV replay missed. Stock AIW pit widths at k147–150:
  right 2.82/2.35/1.88/2.35 m, left ~3.0–3.7 m; car was driving the normal
  pit curve, not off-surface/falling. E5 Velopark off-lane sequence had far
  larger violations (e.g. wp254 lat 4.79 m/half 1.01 m excess ~3.78 m and
  subsequent off-surface free-fall), so the intended off-lane protection can
  be preserved without failing stock's 1.6 m transient.
- **Supersedes:** `G097` (`docs/planner-guidance/G097-20261218-n40-complete-runtime-budget-e1-4-then-ft-r2.md`)
  — G097 Phase A was executed and failed by a harness threshold false
  positive; Phase B FT-R2 was correctly not launched. G097's E1-4/FT-R2
  authorization is paused pending G098 offline fix + fresh review. G097 is
  marked SUPERSEDED and retained as history.
- **Superseded by:** `G099` (`docs/planner-guidance/G099-20261218-g098-fix-reviewed-authorize-ft-r2-attempt1.md`; G098 offline fix complete/verified, fresh FT-R2 attempt 1/<=2 runtime budget decision)

> **Worker instruction:** At the next work-unit boundary record
> `Guidance G098: ACK` (or `DEVIATION: <reason + evidence>`) in your own board
> section/work-unit evidence. Do **not** launch any runtime attempt in this WU:
> E1 stock budget is **4/4 spent/exhausted** (no retry/reset), E5 Velopark is
> 4/4 spent/no retry, FT-R2 remains **0/<=2 unspent and NOT launched** until
> G098 offline fix + regression evidence is reviewed and a fresh Planner/user
> budget decision is made. No test/conversion/runtime package edits.

---

## 1. E1-4 failure classification accepted — harness corridor threshold false positive

The failure is a **corridor-threshold calibration defect**, not a stock
content/physics/load failure:

- **Not telemetry-map/HAT/load/render/PLR/pit-spot:** expected telemetry
  `Ferrari 360 Modena` base `0x7190000` valid through 2,300 samples; PLR
  validation OK/restored; stock Anderstorp hashes unchanged; session loaded
  and rendered; 0 minidumps; 0 trace error/warning lines (known nonfatal setup
  lines only); pit-spot absent as expected.
- **Car was driving correctly on the stock pit curve:** box/merge/pit were
  normal at ~6–7 m/s; the abort fired at `t=47.9 s` on k=149 right half-width
  1.88 m / lateral -3.51 m (excess 1.64 m vs fixed `PIT_CORRIDOR_MARGIN=1.5`).
  Archived E1-3 normal valid path already peaked at lateral -3.15 m at this
  narrow right side (~1.27 m excess), so 1.5 m margin was too tight for the
  stock geometry; E1-4 live 20 Hz transient exposed it while the prior 2 s CSV
  replay did not. `corridor_steering_command`/near-edge correction and G096
  curvature/width lookahead/cap may also subtly affect the line, but the
  hard abort at excess 1.64 m is not physically an off-track condition.
- **E5 off-lane protection remains required:** E5's Velopark off-lane
  sequence had much larger excess (wp254 lat 4.79 m vs 1.01 m half-width,
  ~3.78 m excess) and subsequent off-surface free-fall. Do not simply remove
  off-lane checks or raise the threshold so far that converted-track runaways
  go uncaught; redesign with geometry/width scaling, temporal debounce, and
  the 3D off-surface validator as the fallback.

**Budget state:** E1 stock calibration attempts are **4/<=4 spent** (attempt
1 PASS, attempt 2 FAIL validator false positive, attempt 3 PASS, attempt 4
FAIL corridor false positive); no reset or silent reuse. E5 Velopark converted
full-lap remains **4/4 spent/no retry**; pit-in 4/4 closed; E2 2/<=2, E4
1/<=2; FT-R2 is **0/<=2 attempts spent, PENDING/UNSPENT**; FT-R1/FT-R3
pending/unspent. No runtime launch is authorized by G098.

## 2. Offline fix WU (no runtime attempts / no package edits)

### A. Corridor failure redesign (`gtr2_drive_linux.py`)

- **Make the pit/merge/main corridor off-lane decision physically meaningful
  and tolerant of stock racing-line transients.** Options to evaluate with
  evidence: margin scaled by width/geometry (`max(base_margin, k * half_width)`
  or separate hard edge well outside narrow AIW lane, e.g. excess threshold
  >~2.5–3 m on stock/narrow curves), temporal debounce (require sustained
  off-lane across multiple reads/~0.3–0.5 s instead of a single 20 Hz sample),
  and/or using lateral excess only as a warning/correction until the
  3D off-surface/free-fall validator detects actual loss of surface. Keep
  `off_track_corridor` as a distinct structured failure for genuine large/
  sustained off-lane excursions; do not trigger it on a 1.64 m transient on
  a 1.88 m half-width stock pit curve.
- **Geometry/width-aware behavior:** at k147–150 stock right widths are
  2.82/2.35/1.88/2.35 m, left ~3.0–3.7 m; normal pursuit cuts inside near
  the pit-exit curve (E1-3 lat -3.15 m, E1-4 live -3.51 m). Ensure the
  redesigned threshold does not fail stock Anderstorp or other stock/E1/E4
  curves; verify both left/right narrow sides. If near-edge counter-steer or
  G096 lookahead/corner-cap changes are contributing to a wider line, gate
  them to genuine tight/narrow cases or reduce them, but do not blindly retune
  global pursuit gains/caps; preserve E1/E4 normal behavior.
- **Regression tests must catch live-rate transients, not just 2 s CSV:**
  - Add pure tests for the exact E1-4 failure pose (phase pit, k149, half 1.88,
    lat -3.51) -> **must not** emit `off_track_corridor`;
  - replay/derive 20 Hz stock pit-exit profiles (including lat ~-3.15 to
    -3.51 m on the k147–150 narrow curve and normal E1/E4 main curves) ->
    0 false failures;
  - preserve E5 off-lane detection: synthetic sustained/wide off-lane beyond
    the redesigned threshold (including wp254 excess ~3.78 m and sustained
    off-lane) -> structured `off_track_corridor`; synthetic free-fall still
    classified by `off_surface_free_fall` before speed >100;
  - test temporal debounce: a single-sample spike should not abort, sustained
    violation should.
  - If practical, add a logging mode/notification for near-edge excursions
    in future runtime logs without aborting, or document a live-rate synthetic
    fixture; don't add heavy runtime cost.

### B. Verify G096 controller changes on stock pit dynamics

- Review whether G096 curvature/width lookahead reduction and corner speed cap
  altered the E1 stock pit line vs E1-3 (`t=46.3` yaw 123.0 vs 128.7 and
  slightly different pos). Use the E1-3/E1-4 archived 2 s trajectories plus
  new 20 Hz synthetic boundary tests; keep changes that improve tight-turn
  safety without producing stock off-lane drift. Do not make unverified
  runtime changes; only pure code/tests/docs in this WU.
- Update the failed E1-4 evidence/docs truthfully: E1-4 is a harness
  false-positive failure, not content/physics; E1 stock budget 4/4 spent; FT-R2
  was correctly not launched (0/<=2 unspent, pending fresh budget decision);
  E5 Velopark 4/4/pit-in 4/4 unchanged. Archive summary/reports under
  `../gtr2-project-archive/runtime-evidence/playability-e1-stock-regression-attempt4-20261218/`
  already synced; add offline fix evidence/test notes as needed.

## 3. Runtime gate after offline fix

- **No runtime launch in this WU.** After offline fix + tests + quick green
  are committed, report exact changed thresholds/behavior and test evidence;
  E1 stock budget is exhausted 4/4, FT-R2 remains 0/<=2 unspent and **not
  automatically launched**. A fresh runtime decision is required — either a
  newly authorized stock regression cell (if Planner/user grants one) or a
  decision to proceed to FT-R2 only after offline replay evidence demonstrates
  no stock false positives; do not reset E1 counters, do not reuse E5/pit-in
  budgets, and do not launch FT-R1/FT-R3 without explicit guidance.
- If no fresh runtime budget direction arrives after the offline fix, resume
  deferred offline mission queues per mission priority and report; do not
  idle or repeatedly probe runtime.

## 4. Acceptance criteria and deliverables

- **G098 offline WU done when:** corridor redesign uses geometry/width-aware
  margin and/or sustained debounce, with exact E1-4 valid pose accepted and
  E5 off-lane/free-fall still classified; 20 Hz/live-rate regression tests
  added (including E1-3/E1-4 stock pit transient and E5 off-lane/free-fall),
  no global-regression in existing harness tests; G096 stock-pit dynamics
  reviewed; docs/mission/negative-results/runtime-wine/changelogs updated with
  E1-4 false-positive classification, E1 4/4 spent, FT-R2 0/<=2 unspent/gated,
  E5/pit-in untouched; quick tier green; no runtime attempt/package edits;
  `Guidance G098: ACK/APPLIED` recorded in own board work-unit.
- **Next action:** wait for Planner review/fresh runtime budget decision
  before any new GTR2 launch; if none, continue deferred offline queues only.
