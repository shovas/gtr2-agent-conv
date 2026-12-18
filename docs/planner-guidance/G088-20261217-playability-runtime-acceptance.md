# Guidance G088 — Prove automated full-lap playability before more offline volume

- **Guidance ID:** G088
- **Status:** SUPERSEDED
- **Published:** 2026-12-17 23:43:28 -0500
- **Updated:** 2026-12-18 00:17:30 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** Next work-unit boundary after the active N37/FT-2 prototype WU-1
  completes; proposed mission card **N41 / PLAY-1** (automated full-lap and
  playability acceptance foundation). Defer remaining routine Formula Truck
  offline track/vehicle batches (N37 FT-T1..FT-T5 completion, N38, N39, N40)
  until the runtime control baseline is established, unless the user directs
  otherwise.
- **Source commit:** `5ebae3a286c86cd1c96ed627f85358e0865d57c8` (2026-12-17
  23:24 -0500) plus read-only research of archived runtime evidence and the
  live runtime sandbox PLR/installed track files at 2026-12-17 23:35–23:43
  -0500. The worker's active N37/FT-2 prototype WU-1 dirty files were **not**
  used as evidence and were not touched.
- **Evidence base:** `docs/current-mission.md` (N17/N18/N35/N36–N40 and
  runtime records), `docs/negative-results-index.md` §§11–12,
  `docs/format-findings.md` §16, `docs/status-handoff.md` driving/lap records,
  `docs/runtime-acceptance-plan.md`, `knowledge/topics/runtime-wine.md`,
  `knowledge/topics/formula-truck-2013.md`,
  `../gtr2-project-archive/runtime-evidence/acceptance/drive_v3_1.log`,
  `drive_bonus2.log`, `drive_pilotfix1.log`,
  `../gtr2-project-archive/runtime-evidence/velopark-full-lap-attempts-20261216/`
  (`summary.json`, `cell4b_drive.csv/.out`, `cell4_trace.txt`),
  `../gtr2-project-archive/runtime-evidence/velopark-fulllap-attempt3-cell12-20261216/`
  (`cell12_run.log`, `run_ai_control_cell12.py`),
  `../gtr2-project-archive/runtime-evidence/velopark-pit-attempt4-cell11-20261216/cell11_run.log`,
  `gtr2_drive_linux.py` + `git log --follow -- gtr2_drive_linux.py`,
  `../gtr2-project-archive/runtime-evidence/configs/gtr2_full_sandbox/UserData/Shovas/Shovas.PLR`,
  and the live standalone sandbox PLR/TRK/AIW files read-only.
- **Supersedes:** `docs/worker-guidance-20261217.md` (broad priorities note) and
  the forward-looking task-ordering advice in Planner review #87 (#87's
  completion-gated review verdicts remain historical record). The Formula
  Truck integration plan `docs/formula-truck-2013-integration-plan.md` remains
  valid source/technical reference; its N37–N40 ordering is deferred, not
  invalidated.
- **Superseded by:** `G089` (`docs/planner-guidance/G089-20261218-phase1-harness-control.md`; Phase 0 completed, Phase 1 ordering/assumptions updated)

> **Worker instruction:** At the start of your next work-unit boundary, record
> `Guidance G088: ACK` (or `DEVIATION: <reason + evidence>`) in your own
> `docs/agent-board.md` section/work-unit evidence, then apply this prompt with
> your own judgment. Finish the currently active N37/FT-2 prototype WU-1 within
> its existing scope first (do not discard uncommitted work); do not launch
> remaining offline Formula Truck batches before this playability phase unless
> the user explicitly directs otherwise. Newer verified evidence, explicit user
> directives, locks, and attempt budgets outrank this guidance; record any
> meaningful deviation with evidence.

---

## 1. What you should accomplish, and why it matters

**Goal of this phase:** turn GTR2 runtime acceptance from ad-hoc short drives
and failed full-lap attempts into a **trustworthy, reproducible playability
foundation**: establish a verified automated full-lap baseline on stock content
under the current standalone Wine 11.22 + DXVK runtime, use it to isolate why
converted full laps have not completed, fix the real cause(s), and define
source-fidelity checks so "playable" means more than "the process didn't
crash."

**Why this is now the most valuable phase:**

- Offline conversion is broad and mature: 25 present track titles have offline
  audits, **SCE 70/70 and AMS 122/122 AIW-bearing layouts** are regenerated and
  audited clean, replaced old-failed reports are documented, and the new
  **Formula Truck N36/FT-1 probe gate passed** (26 embedded scenes, 38 embedded
  configs, 27 `.veh` parse). More offline batch repetition is now a
  low-uncertainty production task compared with the mission-level unknown:
  **whether converted content is actually playable end-to-end.**
- The project's stated objective is **functional, faithful, playable GTR2
  content across every isiMotor-lineage simulator**, not merely Level-4
  archives. Almost all present simulator families are still at offline Level 4
  with no runtime complete-lap proof; runtime levels 5–7 remain the universal
  gate.
- Current standalone-Wine runtime evidence is encouraging but narrow: stock
  25 s drive, converted-car 22.77 m sprint, converted-track short drive/render,
  no full lap. The full-lap attempts that did run on the converted cell stopped
  at a wall/turn or failed to engage AI control. Continuing offline volume
  without resolving this leaves the core mission claim unproven and risks
  repeating the same runtime failure across more titles.

## 2. What the evidence actually says (facts, inferences, unknowns)

### Verified facts (check these yourself; do not assume my summary is complete)

1. **Offline breadth is real but does not imply playability.** SCE 70/70 and
   AMS 122/122 AIW-bearing layouts are offline clean (`199` unique clean packages
   in `reiza_track_regen_reconciliation_20261217.json`, 230,502 mesh refs, 0
   missing/problem fields); Formula Truck N36 probe passed embedded-scene and
   config decode. Offline levels and runtime levels are separate and must stay
   separate. (`docs/current-mission.md`, `knowledge/topics/formula-truck-2013.md`.)
2. **Standalone Wine 11.22 + DXVK runtime works for entry/short driving.**
   `wine_runtime_probe.py` 15/15 layers; stock Ferrari 360 + Anderstorp session
   entered, cockpit rendered, stage-16 25 s drive moved 113.87 m (gear 1, steer
   -0.98, max 7.73 m/s); converted Race07 BMW 320si on stock Anderstorp moved
   22.77 m with cockpit render; converted BMW + skybox-normalized Velopark
   short drive rendered 97.4% non-black and moved 17.18 m; 0 minidumps; stock
   unpatched `GTR2.exe` (`0d355d...`). (`../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/`,
   `converted-bmw-anderstorp-20261216/`, `converted-bmw-velopark-skybox-cell3-20261216/`.)
3. **Full-lap attempts on Velopark/BMW failed, with distinct failure modes.**
   - `cell4`: stayed in pit; failed final pit-exit turn around k=248-251; telemetry
     position diverged after ~112 s; no `LAP COMPLETE`.
   - `cell4b`: exited pit at t=143.6 (`pit exit -> main lap=0`), accelerated to
     ~19.2 m/s, then stopped near `(123,-279)` at main wp146; 3 unstick cycles
     returned to essentially the same point; cmd `+1.00`, steer `0.98`, lat
     `-5.50`, yaw ~172° at rest; no `LAP COMPLETE`. (`velopark-full-lap-attempts-20261216/summary.json`,
     `cell4b_drive.csv/.out`.)
   - `attempt 3`: AI-control toggle `i`/DIK 23 was sent after DRIVE spawn, but
     telemetry stayed at lap 0, gear 0, rpm ~1857, speed 0, fixed position
     `(38.5,237.9)` for 441 rows / 240 s. **Critical new observation from
     read-only PLR inspection: the live standalone sandbox PLR has
     `No AI Control="1"` (line 47, "AI never has control over car (except
     autopit)") while `Allow AI Control="1"` is a multiplayer setting. Therefore
     attempt 3 did not test whether AI control works; the profile forbids it.**
     Also inspect `run_ai_control_cell12.py`/`gtr2_x11_nav.py` key injection and
     PLR `Control - Toggle AI Control="(0, 23)"` before drawing any conclusion.
     (`velopark-fulllap-attempt3-cell12-20261216/`, live
     `${TMPDIR:-/tmp}/opencode/gtr2_standalone_sandbox/UserData/Shovas/Shovas.PLR`.)
   - `cell4c` was aborted by a harness trace-poll false match on nonfatal
     `ExtDriver-ShiftR_M.lma`; it is explicitly **not** a runtime result and is
     not counted.
4. **Pit-in attempt 4 failed by overshoot, not by warning or load failure.**
   Warning `No pit-spot assigned` count was 0 (improvement), session loaded with
   0 minidumps, but driver passed within 4.92 m of PitPos at ~6.9 m/s, overshot,
   and stopped 29.83 m away; pit-in budget **4/4 exhausted**, no fifth attempt.
   (`velopark-pit-attempt4-cell11-20261216/cell11_run.log`.)
5. **Historical successful full laps exist under an earlier runtime/setup.**
   - `../gtr2-project-archive/runtime-evidence/acceptance/drive_v3_1.log`
     (stock Ferrari 360 + stock Anderstorp, main=777/pit=284/lap=4019):
     `LAP COMPLETE 0->1` at t=276.9 s with normal box->pit->main phases;
     `drive_bonus2.log` continues through `--bonus` pit-in.
   - `../gtr2-project-archive/runtime-evidence/acceptance/drive_pilotfix1.log`
     (stock Ferrari 360 + converted GTL NTHockenheim, per
     `docs/runtime-acceptance-plan.md` 2026-12-06): `LAP COMPLETE 0->1` at
     t=238.2 s.
   - `docs/status-handoff.md` / `docs/format-findings.md` §16 record converted
     Race07 BMW 320si full laps on GP Hockenheim (~268 s) twice, plus pit-in
     bonus. These are archived **historical** results, not claims about the
     current standalone-Wine path.
6. **The current failures are confounded.** Between those historical full-lap
   successes and current attempts, multiple variables changed: runtime path
   (earlier UMU-Proton/steamrt4 vs current standalone Wine 11.22 + DXVK),
   track (stock Anderstorp / converted GTL NTHockenheim / GP Hockenheim vs
   Velopark), car (stock Ferrari / converted BMW), PLR/profile settings and
   `Basic Controls`/bindings, and the driver script gained commits after the
   early success (`git log --follow -- gtr2_drive_linux.py`, including
   `54f67f0` standalone-Wine input delivery). **Do not attribute the failure
   to converted content, the driver algorithm, or Wine without a controlled
   comparison.**

### Inferences / hypotheses to test (not conclusions)

- **H1 — control/harness/PLR regression or profile mismatch.** The archived
  driver achieved full laps on stock+converted content; current driver/profile
  may differ in steering/input/path logic, track AIW selection, PLR settings,
  or runtime input delivery. Strong test: reproduce a stock full lap under
  standalone Wine with exact PLR/AIW match and compare traces against archived
  logs.
- **H2 — Velopark-specific path/track/controller interaction.** `cell4b` got
  through pit and ~20 s of main lap then stopped at a turn. Possible causes:
  speed profile not slowing for turn (curvature/window/cap), lookahead cutting
  corner into wall, source AIW geometry/collision vs converted TRK/HAT
  mismatch, or a track mesh/wall at the path; compare `cell4b` CSV around
  t=150–166, waypoints around index 146, track geometry/HAT, and stock/AIW
  geometry. Do not repeat "wall" guesses without mapping coordinates.
- **H3 — AI-control alternative failed only because `No AI Control=1`.** Test
  in a scratch profile with `No AI Control="0"` (keep backup; do not edit the
  reference/archived PLR), verify the key/DIK mapping and state after toggle,
  and observe whether the built-in AI drives/laps. If it works, it gives an
  independent lap/AI-path oracle; if it fails, record exact trace/input state.
- **H4 — Acceptance semantics are too coarse.** A lap counter increment alone
  does not prove faithful car physics, track geometry, AI behavior, audio, or
  absence of hidden errors. Add telemetry/source-fidelity checks before
  claiming playable/Level 6–7.
- **H5 — More offline conversion is not the bottleneck for playability.**
  Treat N37–N40 offline expansion as deferred opportunity unless/until the
  runtime control baseline is validated; one proven playable vertical slice
  (plus reusable harness) unlocks all families, Formula Truck included.

### Known unknowns

- Does current standalone Wine still reproduce a stock full lap with the
  current script/profile? Under what exact PLR/AIW/config?
- Is the Velopark `cell4b` stall controller tuning, AIW/TRK/HAT mismatch, or
  collision/geometry? What does the trajectory exactly hit?
- What was the exact PLR/profile/script state for archived successful laps, and
  did standalone input changes alter any steering/shift behavior?
- Does built-in AI control drive/lap once `No AI Control=0`? Can an AI opponent
  lap or complete a race on stock/converted tracks?
- What measurable fidelity checks can run in the same harness without a full
  physics simulator?

## 3. Recommended technical strategy (phased; bounded)

### Phase 0 — Zero-runtime forensic audit (do this first; no runtime lock needed)

Produce a concise, evidence-backed diagnosis before spending runtime attempts.
Inspect/cross-check (read-only; record file paths, line numbers/commits):

1. **Historical vs current driver/profile diff**
   - Compare archived successful logs (`drive_v3_1.log`, `drive_pilotfix1.log`)
     with current `gtr2_drive_linux.py` and `git log -p d208dad..HEAD -- gtr2_drive_linux.py`.
     Note commit `54f67f0` and any changes to input keycode mapping, mouse
     steering/throttle, shifts, path/lap detection, TMPDIR paths, PLR parsing.
   - Compare archived PLR(s) under
     `../gtr2-project-archive/runtime-evidence/configs/...` and current
     sandbox PLR: `Track File`, `Vehicle File`, `No AI Control`, `Allow AI
     Control`, `Basic Controls`, `Shift Mode`, `Auto Clutch`, `Mouse
     Steering`, `Mouse Throttle`, `Control - ...` bindings, `AllowAIControl`.
     Check whether `--plr` default path in the driver matches the actual
     sandbox PLR, and whether the track file and `--aiw` layout names match
     (historical NT-vs-GP trap: mismatched TRK/AIW sent the racing line through
     a wall). Capture a sanitized profile hash/diff in evidence; never modify
     the archived/reference PLR.
   - Verify `gtr2_drive_linux.py` parser/controller assumptions against real
     stock and Velopark AIWs: `parse_aiw` (`wp_score` second field assumption,
     `wptrs`, branch chains), `follow`, `speed_profile` curvature window/cap,
     `ahead_point`, `nearest` window, steering sign/yaw/lateral convention,
     shift thresholds, anti-stall, pit->main transition. Compare main/pit
     counts and lap length for stock Anderstorp, GTL NTHockenheim, Velopark.
2. **Velopark trajectory post-mortem**
   - Reconstruct `cell4b_drive.csv` around t=143–166: position vs nearest
     waypoint, lateral error, yaw, steering saturation, command/cap, speed;
     map point `(123,-279)` / wp146 against AIW waypoints, TRK mesh/HAT/wall
     geometry and screenshot. Determine whether the desired lookahead point
     lies across a wall/off track, whether the speed cap is too high for the
     turn, whether steering saturates, or whether telemetry/Pose diverges.
   - Check whether `cell4` position drift was telemetry-map corruption / scan
     mismatch vs physics; compare `Telem` map selection/base/name across runs.
     Do not infer physics failure from a telemetry artifact without checking.
3. **AI-control/key-path audit**
   - Confirm `No AI Control="1"` blocks toggle; inspect `Control - Toggle AI
     Control="(0, 23)"` DIK→X keycode path in `gtr2_x11_nav.py`/`send_key` and
     PLR `Allow AI Control` semantics; plan a scratch-PLR test with
     `No AI Control="0"` and a single-key toggle, confirming observable
     driver/rpm/position/lap change.
4. **Archive availability check for historical success combos**
   - Determine whether converted GTL NTHockenheim and/or Race07 BMW GP
     Hockenheim assets/sandboxes still exist read-only or can be reconstructed
     from archived packages; if not, record exactly what is unavailable and
     design equivalent controls (stock Anderstorp + converted BMW 320si).

**Phase 0 deliverable:** compact forensic report in scratch/report (and archived
when a durable finding exists, e.g. `runtime-evidence/playability-forensic-.../`)
listing evidence-cited hypotheses ranked by discriminating value, plus a
pre-registration note for Phase 1. **No blind code tuning yet.** Do not use
runtime attempts while another agent holds runtime/test/conversion locks.

### Phase 1 — Bounded control calibration and isolated experiments (runtime lock)

Pre-register each experiment (conditions, exact PLR/AIW/car/track, expected
observable, pass/fail, fallback interpretation, attempt count). **Control
calibration runs on stock content are not converted-content full-lap attempts
and must not silently reset or consume the existing converted full-lap attempt
budget** (currently 3/4 spent; attempt 4 reserved; pit-in 4/4 closed). If a
converted full-lap attempt is proposed, record a pre-registration on the board
and get explicit planner/user budget direction before spending it; never
launch attempt 4 as a casual test.

Execute in this order, stopping/revising when a hypothesis is resolved:

1. **E1 — Stock full-lap control under current standalone Wine.** Stock Ferrari
   360 + stock Anderstorp GP, matching PLR `Track File` and `--aiw
   3Anderstorp.AIW`, fresh scratch sandbox/profile derived from a known working
   PLR and exact driver invocation. Use current `gtr2_drive_linux.py` first;
   success = telemetry lap counter increments (`0→1`), path travels the lap
   (expected length/time relative to archived `lap=4019` / ~277 s), 0 minidumps,
   0 blocking trace errors, rendered cockpit/world evidence, CSV/trace/log
   archived. If it fails, classify first divergence vs archived success traces
   (pit box/merge/pit/main, steering sign/saturation, shift/anti-stall, input
   mapping, PLR binding, telemetry base) and do not spend converted attempts.
   If a failure repeats twice with no new hypothesis, stop and report the exact
   blocker.
2. **E2 — AI-control alternative.** In a scratch copy of PLR set
   `No AI Control="0"` (keep pristine backup; verify exact modified lines),
   keep `Control - Toggle AI Control` mapped to a verified key, launch stock
   practice, toggle after session/DRIVE readiness, and log telemetry + trace
   + keycode. Test whether built-in AI moves the car/laps. If it works, record
   it as an independent harness/path oracle and consider AI-opponent/lap
   validation; if not, record exact evidence and stop bounded probing.
3. **E3 — Historical converted-track reproduction.** If converted GTL
   NTHockenheim or Race07 BMW GP Hockenheim packages/sandboxes are available,
   run the corresponding stock/converted combo with exact matching PLR track
   and AIW under standalone Wine; compare to archived lap logs (238.2 s /
   ~268 s). This separates "standalone Wine/runtime regression" from
   "Velopark-specific issue." If assets are unavailable, record that and use
   E4 as next control.
4. **E4 — Converted car on stock track.** Converted Race07 BMW 320si on stock
   Anderstorp full-lap attempt (cell 2 previously only 22 m). Verify lap
   counter, distance, no minidumps/FootController/global-material errors, and
   render/telemetry. This establishes converted-car playability beyond sprint
   movement.
5. **E5 — Converted car + converted track (Velopark or current clean
   representative).** Only after E1/E3/E4 give a validated control baseline and
   with explicit pre-registered attempt accounting for the reserved converted
   full-lap attempt. If `cell4b` stall was controller/path-specific, apply the
   diagnosed fix or bounded offline re-tuning first; if AIW/TRK geometry, fix
   converter/package and re-audit offline before runtime.

At every step preserve `../gtr2-project-archive/runtime-evidence/<date-task>/`
with exact commands, PLR/TRK/AIW/car hashes (sanitized), screenshots, logs,
telemetry CSV, summary JSON and attempt count; clean only own scratch per
policy. Keep `TEST/CONVERSION/RUNTIME` locks honest; never run concurrent game
instances/displays; check `ulimit -a`/`df -h` and process cleanup.

### Phase 2 — Fix the actual root cause(s), with regression evidence

Depending on Phase 0/1:

- **Harness/driver bug or controller weakness:** edit `gtr2_drive_linux.py`/
  a small harness module surgically. Add offline synthetic unit tests for pure
  logic (AIW parsing/branch following, speed-profile curvature, lookahead
  geometry, steering/yaw sign, lap transition, PLR DIK→X keycode mapping,
  telemetry bounds, failure classification). Preserve the archived successful
  behavior; log target/actual lateral error, cap, steering saturation and
  reason for stops so future runs are diagnosable. Prefer a simpler robust
  controller (curvature feedforward/braking lookahead, lower safe caps) only
  with telemetry evidence, not blind gain changes.
- **Track/converter issue (e.g. source AIW vs TRK/HAT geometry/wall/collision):**
  trace from source GSC AIW/SCN through `track_to_gtr2`/`gmt_layout` to target
  TRK/GMT/HAT; add a focused offline geometry check and regression test; fix
  converter and regenerate/audit affected package; verify the same layout with
  a controlled runtime test only after offline evidence.
- **Runtime/input/profile issue:** isolate exact difference from the historical
  successful path (environment, Wine version/prefix, input path, display,
  PLR); document in `knowledge/topics/runtime-wine.md`/mission; never claim
  native Windows from Wine evidence. Keep a reproducible launcher/config
  template (not game binaries) in repo if it is durable evidence.

### Phase 3 — Playability and source-fidelity acceptance matrix

Once a full lap is reliable, make "playable" measurable and portable:

1. **Acceptance layers (keep separate):** session entry; rendered cockpit/
   world/sky + screenshots; telemetry identity/gear/movement; full lap(s)/
   path distance vs AIW lap length; pit lane/box behavior; AI control/opponent
   laps where available; error trace/minidumps; offline audit remains
   separate. Update `docs/conversion-matrix.md` row levels only when each
   claim matches evidence; Wine ≠ native.
2. **Source-fidelity checks in the same run:** parse converted car `.hdc`/
   `.eng`/`.grb`/`.tyr` and compare observed telemetry to expected gear ratios/
   speed-vs-RPM/top speed/braking/acceleration; verify gear shifts and no
   template/fallback mismatch; verify track lap distance vs source AIW
   `lap_length`, path/waypoint coverage, no wall/off-track/unexpected collision,
   material/asset resolution and cockpit/audio references; record unmapped/
   template/fallback fields explicitly. Treat lap counter alone as necessary,
   not sufficient.
3. **Multi-family rollout (after one vertical slice passes):** choose
   representative families across engine generations (e.g. Race07, GSC/AMS/
   SCGT, GTL, RF1/rF1-family, and Formula Truck 2013 once N37/N38 packages
   exist), run bounded cells and archive results; generalize the harness rather
   than per-title hacks. Deferred Formula Truck N37–N40 work resumes with this
   playability gate as acceptance criteria; do not count offline packages as
   playable.

## 4. Assumptions to challenge (do not accept them uncritically)

- **"Velopark content is broken."** Current evidence is confounded by
  runtime/profile/car/harness changes since historical successful laps;
  diagnose with controls before changing converter or track.
- **"AI-control failed / AI cannot drive."** The loaded PLR has
  `No AI Control="1"`, which by definition prevents AI control; retest with a
  scratch `No AI Control="0"` profile and verified key injection.
- **"The driver script worked before, so the script is fine."** It gained
  commits and profile-dependent behavior since archived logs; verify exact
  current invocation and PLR path against archived control runs.
- **"More speed/aggression will make the lap."** `cell4b` stopped at a turn
  with saturated steering (`cmd=1.00`, `steer=0.98`) and lateral/edge error;
  diagnose speed profile, lookahead, path geometry, and collisions first.
- **"A lap counter increment proves playable/fidelity."** No—verify no hidden
  errors, source-consistent physics/route/visuals, and redundancy via stock/
  AI control where feasible.
- **"Stock calibration uses the same attempt budget as converted tests."**
  Define and record separate accounting; never secretly reset converted full-
  lap/pit budgets or spend reserved attempt 4 without pre-registration and
  planner/user direction.
- **"MORE offline batches are always progress."** Offline breadth already
  exists; prioritize the mission-level unknown until a playable baseline is
  proven, then return to corpus coverage with a stronger acceptance bar.

## 5. Common pitfalls and potential dead ends

- **Track/AIW mismatch:** ensure PLR `Track File` and `--aiw` refer to the
  same layout (historical NT-vs-GP wall trap). Record exact basenames/paths.
- **PLR/profile drift:** `Basic Controls`, `Shift Mode`, `Auto Clutch`,
  `No AI Control`, mouse steering/throttle, bindings, and PLR path can change
  input/physics; back up and record sanitized profile diff/hash per run.
- **Input channel issues:** mouse steering/throttle is positional/steady-hold;
  keyboard analog is unreliable; XTest keycodes require DIK→X conversion for
  PLR-keyed actions. Do not assume a sent key was delivered—verify telemetry/
  state change (attempt 3's `i` toggle requires PLR check + state check).
- **Harness artifacts:** trace-poll false matches (e.g. `ExtDriver-ShiftR_M.lma`
  in `cell4c`), stale telemetry map/base, fixed position or zero speed due
  wrong map or session state, process/Xvfb/prefix leaks, stale display `:79`.
  Require a fresh sandbox/prefix state, cleanup logs, and cross-check telemetry
  name/base/row rate.
- **Blind tuning / repeated identical attempts:** define one variable and a
  stopping rule; after two identical failures without a new hypothesis, stop
  and return to diagnosis.
- **Overclaiming:** never label offline audits as playable, Wine as native,
  a short sprint as a lap, or a single lap as full fidelity. Archive evidence
  and preserve exact attempts/residuals.
- **Preserve existing Formula Truck work:** finish current N37 prototype WU-1
  cleanly and keep its evidence; defer remaining N37–N40 batches rather than
  discarding or misreporting them. Do not touch the user's separate pauses/
  directives.

## 6. Deliverables and acceptance criteria

This phase is complete only when:

1. **Forensic evidence** exists: a concise report/evidence bundle explaining
   historical vs current harness/profile/runtime differences, the Velopark
   `cell4b` stall (with trajectory/geometry evidence), the `No AI Control="1"`
   finding, and the exact plan/control comparison. No unverified blame.
2. **Stock full-lap control** under the current standalone Wine 11.22 path is
   either **verified** (telemetry lap counter increment, expected path/lap
   time, 0 minidumps/blocking errors, rendered evidence, commands logged) or
   recorded as an **exact classified blocker** with bounded attempts and
   discriminating next step. Attempts are tracked and preserved.
3. **AI-control alternative** is resolved (works with `No AI Control="0"` and
   verified key/state, with evidence; or exact failure/blocker recorded).
4. **Converted full-lap outcome** is recorded under honest budget/evidence
   rules: either a verified converted car+track lap under current runtime (with
   pre-registered attempt accounting) or an exact classified content vs
   harness vs runtime distinction. The pit-in 4/4 budget remains exhausted;
   converted full-lap attempt 4 remains reserved unless explicitly authorized.
5. **Implementation fixes/tests:** any harness/converter fix is committed with
   focused offline regression tests, quick tier (and normal for shared code)
   results recorded; no game data/binaries/private paths in repo; archive
   manifest synced.
6. **Fidelity/acceptance plan** exists: measurable source-fidelity checks and a
   bounded multi-family runtime rollout plan; offline/runtime/native/fidelity
   layers remain separate in docs/matrix.
7. **Docs/coordination updated:** create/park proposed mission card N41/PLAY-1
   in `docs/current-mission.md` with updated N37–N40 status; update N17/N18,
   negative-results-index, `knowledge/topics/runtime-wine.md`,
   `knowledge/topics/formula-truck-2013.md` if relevant, CHANGES/knowledge
   changelog, archive/manifest, and record `Guidance G088: APPLIED` with
   evidence in your board/work-unit record (or record a reasoned deviation).
   Do not push without a fresh explicit user prompt.

## 7. Budgets, locks, and coordination

- **Phase 0:** ≤1 bounded session, read-only/no runtime. Record commands and
  file:line/commit citations.
- **Phase 1 runtime:** one run at a time; claim `RUNTIME LOCK`; pre-register
  each run; do not run concurrent tests/conversions; check `ulimit -a`,
  `df -h "${TMPDIR:-/tmp}"`, cleanup processes/Xvfb/prefix; stock calibration
  attempts bounded (≤4 per condition), one variable per attempt; converted
  full-lap attempts remain under existing budget/attempt-4 restriction.
- **Phase 2 code:** quick tests first, normal for shared converter/tooling
  changes; full only explicit user prompt; archive reports/manifests; no push.
- **Scope handling:** finish current N37 prototype WU before switching; mark
  remaining N37–N40 work `PARKED`/OPEN honestly in mission/board with reason
  "deferred behind N41/PLAY-1 playability baseline" unless user directs
  otherwise; keep all existing locks/claims/read-only corpus/safety rules.
- **Independence:** if you disagree with any hypothesis, test it and record
  the result; this guidance is a technical proposal, not permission to ignore
  new evidence or exceed budgets.

## Related records

- `docs/multi-agent-protocol.md` §§3.2–3.3 — Planner strategy/guidance lifecycle.
- `docs/planner-guidance/README.md` — handoff index and statuses.
- `docs/current-mission.md` N17/N18/N35/N36–N40, runtime tables.
- `docs/negative-results-index.md` §§11–12 — converted-track/runtime negatives.
- `docs/format-findings.md` §16 and `docs/runtime-acceptance-plan.md` —
  historical successful full-lap/converted-car records.
- `../gtr2-project-archive/runtime-evidence/` — archived evidence referenced
  above (acceptance logs, Velopark attempts, configs).
- `knowledge/topics/runtime-wine.md`, `knowledge/topics/gtr2.1-runtime-reference.md`,
  `docs/wine-runtime-bootstrap.md`, `docs/resource-limits.md`.
