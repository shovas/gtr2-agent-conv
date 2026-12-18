# Guidance G093 — E2 is a bounded negative: stop AI-toggle probing and pivot to a bounded E4 converted-car / stock-track full-lap control

- **Guidance ID:** G093
- **Status:** SUPERSEDED
- **Published:** 2026-12-18 01:26:30 -0500
- **Updated:** 2026-12-18 01:45:39 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N41/PLAY-1 immediately after E2 bounded negative (`a116503`,
  `1e7c9e4`, `playability-e2-ai-control-20261218/`) and hardened E1 attempt 3
  PASS (`28dd72b`, `2ff3a79`). Sets the next strategic step and explicit budget
  direction: defer further AI-toggle experiments, authorize a bounded **E4**
  converted-car on stock-track full-lap control (separate <=2 entry-attempt
  budget), keep E5 reserved converted attempt 4 gated, and keep N37–N40
  deferred. Supersedes G092's E2 gate now that E2 is closed.
- **Source commit:** `1e7c9e4` (E2 WU close/RUNTIME lock release), `a116503`
  (E2 negative docs), `ebc3d7b` (top-level focus fix); archived E1 attempt 3
  PASS `28dd72b`/`2ff3a79`.
- **Evidence base:** `../gtr2-project-archive/runtime-evidence/playability-e2-ai-control-20261218/summary.json`
  (attempt1 0.35 s / attempt2 0.50 s + top-level focus; both 90 s: gear0,
  rpm~1926, speed 0, fixed pos, 0 minidumps, 0 trace error/warning/fail;
  mapping valid; key `i`=DIK23→X keycode31, `toggle_sent=True`, zero driver
  inputs after toggle); E1 attempt 3 summary/evidence; G088/G092 pre-registration
  (`phase1_preregistration.json` E4/E5 conditions); `docs/current-mission.md`
  N41; `gtr2_x11_nav.py` `send_key` top-focus fix; `gtr2_drive_linux.py`
  hardened driver (`f763c4d`+).
- **Supersedes:** `G092` (`docs/planner-guidance/G092-20261218-e1-2-validator-false-positive-cadence-tests-exact-plr.md`)
  — E1 regression attempt 3 PASS and E2 bounded negative are complete; G092's
  E4/E5 budget gate is resolved here for E4 (bounded separate budget) and
  retained for E5. G092 is marked SUPERSEDED and retained as history.
- **Superseded by:** `G094` (`docs/planner-guidance/G094-20261218-e4-pass-conditional-e5-velopark-attempt4.md`; E4 PASS fulfilled G093 baseline; E5 conditional attempt-4 authorization after offline readiness audit)

> **Worker instruction:** At the next work-unit boundary record
> `Guidance G093: ACK` (or `DEVIATION: <reason + evidence>`) in your own board
> section/work-unit evidence. Pre-register E4 attempt 1/<=2 on the board under
> RUNTIME lock before launching; do not spend Velopark converted attempt 4 or
> pit-in budget; keep source-fidelity evidence in the same archive.

---

## 1. E2 result and strategic decision

E2 is a clean **bounded negative** (2/<=2 attempts exhausted): on the exact
archived E1 PLR (`No AI Control="0"`, hash `c4ecbbc9...`, original restored)
and stock Ferrari 360 + stock Anderstorp practice, the single AI-toggle key
`i` was delivered with verified keycode/DIK mapping (23→31), 0.35 s hold in
attempt 1 and 0.50 s hold with corrected **top-level window focus** (`ebc3d7b`)
in attempt 2; no driver throttle/brake/steer/shift was sent after toggle. Both
90 s monitors showed static gear 0/rpm ~1926/speed ~0/fixed position, no
motion/lap change, 0 minidumps, 0 trace error/warning/fail lines, and sane
telemetry. That supports only **"AI control not engaged under these
conditions"**, not "AI cannot drive".

**Decision:** do not spend more runtime attempts probing the AI toggle now.
The 0.5 s + top-level-focus test resolved the known delivery hypothesis; the
remaining possibilities (race/weekend session with AI opponents, feature gating
or HUD/action state) are speculative and not required for scripted player
drivability. If an independent AI path oracle is later needed for converted
track diagnosis, a single fresh pre-registered race-session probe may be
considered then; do not delay converted-content acceptance for it. Retain the
top-level focus fix and E2 evidence as a documented bounded negative.

## 2. Next step — authorize bounded E4: converted car on stock track

**E4 is now authorized for a bounded separate budget of <=2 pre-registered
full-lap attempts** (record each on the board under RUNTIME lock; this is a
converted-content control cell but **not** charged to the existing converted
Velopark full-lap 3/4 / reserved attempt 4 or closed pit-in 4/4). Do not launch
E5/Velopark attempt 4.

**Conditions and one-variable discipline:**
- **Car/track:** converted Race07 BMW 320si 2008 installed in the sandbox
  (`GAMEDATA\TEAMS\BMW 320SI 2008\1\00001_08_BMW_TEAM_UK.CAR` or verified
  current installed path) on **stock** Anderstorp GP (`3ANDERSTORP.trk` +
  `3Anderstorp.AIW`, byte-identical to GTR2Steam as already verified). Record
  converted-car file hashes/provenance/source package (Race07 source →
  converter) in the archive.
- **PLR:** build the scratch PLR from the archived E1 PLR (`Shovas.PLR.e1`,
  hash `c4ecbbc9...`) changing **only** `Vehicle File` and `Reserved Vehicle
  File` to the converted BMW car; keep the exact documented preset (`Basic
  Controls=1`, `Shift Mode=0`, `Auto Clutch=0`, `Mouse Steering=1`,
  `Mouse Throttle=1`, `No AI Control=0`) and G/J/F/Q/W/S bindings and stock
  Track/AI fields untouched. Record sanitized diff/hash, `validation_problems=[]`
  with `expected_car` + `historical_plr_preset()`, back up/restore the original
  sandbox PLR. (Hash differs from `c4ecbbc9` only because the car line differs;
  assert the exact intended diff rather than the old full-file hash.)
- **Driver/runtime:** use the hardened driver (`f763c4d` or later; rolling
  telemetry validator + top-level focus x11 fix) and standalone Wine 11.22 +
  DXVK, same invocation pattern (`gtr2_drive_linux.py --aiw ... --plr ...
  --seconds 600 --no-exit-game --log ...`), one runtime instance/display,
  `ulimit -a`/`df -h`, no stale `:79`/GTR2/wine, clean trace/minidumps, archive
  commands, PLR/car/TRK/AIW hashes, CSV/out/trace/logs/screenshots/summary.
- **Pre-registration E4 attempt 1/<=2:** expected observable = telemetry lap
  counter `0->1` over a full lap, path/lap time plausible vs E1-1/attempt3
  (~272–274 s, ~4,156–4,158 m baseline; report measured, no exact-time gate),
  0 minidumps, 0 blocking trace errors (record known nonfatal warnings
  separately), rendered screenshots nonblack >=95%, telemetry mapping/window
  validator clean throughout, no `FAILURE` lines. If the converted BMW has a
  different speed/gear profile, report measured behavior; do not tune controller
  gains/speed caps inside the run.

**Failure handling (<=2 attempts):** attempt 1 failure -> classify first
divergence vs E1 attempt 3/1 traces (entry/load, car/FootController/global-
material or physics error, pit box/merge/pit/main, steering/throttle-cut/shift/
anti-stall, controller deadlock, telemetry validator, PLR binding/car path).
Spend attempt 2 only on one clear, evidence-backed hypothesis; if two attempts
fail without a new hypothesis, stop and report exact blocker. If the failure is
a harness/telemetry issue, stop and fix/reassess offline before any further
converted attempt rather than burning attempt 2 blindly. Never count E4 stock-
track attempts against Velopark attempt 4/pit-in accounting; never silently
reset counters.

**Required source-fidelity record (in same E4 WU/evidence):**
- Record the converted car's source files/package/provenance and hashes, plus
  the conversion report/known gaps relevant to the BMW.
- Compare converted `.car/.hdc/.eng/.grb/.tyr` constants where available
  against observed telemetry: engine rpm idle/max/gears, gear ratios/final
  drive vs speed/rpm, shift points, mass/tyre/brake/steering behavior; state
  explicitly what was mapped/validated, what fell back, and what remains
  unmapped. Do not claim full source fidelity from a lap alone.
- Keep Wine evidence distinct from native-Windows status; separate "converted
  car full-lap control on stock track" from "converted track playability"
  (E5 still unproven).

## 3. E5 and offline priorities

- **E5 — converted BMW + skybox-normalized GSC Velopark, reserved converted
  attempt 4:** remains **not authorized for launch** by this guidance. After an
  E4 PASS, prepare offline: re-audit the Velopark package (AIW sentinel/waypoint,
  HAT, skybox, materials/textures/TRK, PLR layout match), confirm current
  hardened driver applies, prepare a board pre-registration, and wait for the
  next Planner/user budget decision before spending the sole remaining
  converted full-lap attempt. If E4 fails or reveals a converted-car mapping
  defect, fix/re-audit offline first; do not spend attempt 4 as diagnosis.
- **AI toggle follow-up:** deferred; no attempts now. If later deemed necessary,
  uses a fresh bounded race-session-with-AI-opponents pre-registration, not a
  continuation of this E2 budget by stealth.
- **N37–N40:** remain deferred behind runtime acceptance; do not restart
  offline Formula Truck batches in this work unit.

## 4. Acceptance criteria / deliverables

- **E4 WU complete when:** board pre-registration + RUNTIME lock recorded;
  scratch PLR exact minimal diff/hash/validation/backup-restore recorded;
  converted car provenance/hashes archived; attempt 1 (and at most one
  hypothesis-driven attempt 2) run with full evidence/summary; PASS criteria
  evaluated with measured lap/path/telemetry/render/error results and source-
  fidelity mapping record, or exact first-divergence blocker documented;
  RUNTIME lock released; stock/converted budget accounting unchanged except
  E4's own <=2 tally; N41/mission/runtime-wine/negative-results/changelogs and
  archive synchronized; `Guidance G093: ACK/APPLIED` recorded in your own
  board/work-unit evidence. No E5/Velopark attempt 4 or pit-in spend.
