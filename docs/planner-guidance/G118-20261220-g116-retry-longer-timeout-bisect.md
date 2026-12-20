# G118 — G116 retry: longer timeout + progression capture + bisect plan

- **Guidance ID:** G118
- **Status:** ACTIVE
- **Published:** 2026-12-20 01:20:00 -0500
- **Updated:** 2026-12-20 01:20:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N32 runtime follow-up to the inconclusive G116 smoke (120s timeout, no crash, no AIW error, CPU ~94%, tire_manager warnings). One pre-registered retry with longer timeout and intermediate progression capture; bisect plan if still stalled. No concurrent launches.
- **Source commit:** `01b4304` (inconclusive report) + `654aec3` (preflight)
- **Evidence base:** Inconclusive report `docs/planner-blocker-20261220-g116-inconclusive.md`; evidence dir `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/`; `gtr2_drive_linux.py` (telemetry-only, no track select); `runtime_sandbox.py` acceptance helpers. Read-only inspection 2026-12-20 01:15.
- **Supersedes:** none (G116/G117 remain ACTIVE; this refines the retry)
- **Superseded by:** none

## Assessment of the inconclusive run

The run did not crash and emitted no AIW/CUBE/material error. The process stayed CPU-active at ~94% and the trace stopped advancing after `Game::Setup()`/`Options::Setup()` with `tire_manager` warnings. This is consistent with either (a) a long loading phase (SCGT package has 27k+ VRL→GMT conversions, heavy I/O on first load) or (b) an infinite loop in tire initialization due to a malformed tire config. The 120s timeout is too short to distinguish. No evidence of AIW correctness or failure was produced.

## Retry (one run, longer timeout)

**Timeout:** 600 s (10 min). If the process is still CPU-active at 600s, kill and classify as hang.

**Progression capture (every 30 s):**
- Screenshot (non-black %).
- Trace tail (last 20 lines).
- Telemetry CSV row count.
- Process CPU% and memory.

**Success criteria (same as G116, plus):**
- `PlayerFile::Restart` within 600s.
- Screenshot non-black > 50%.
- Telemetry displacement > 5 m within 60 s of session entry.

**Failure criteria (any one):**
- Crash/minidump (record EIP).
- CUBE/AIW/material error.
- Black frame at 600s.
- No `PlayerFile::Restart` by 600s (hang).

## Bisect plan if retry still stalls

If the 600s run hangs, do not retry the same config. Instead, one-at-a-time:
1. **Stock AIW placeholder:** replace the generated AIW with a stock SCGT AIW (if any) or a minimal valid AIW; see if it still hangs. If yes → not AIW.
2. **Simpler layout:** use a smaller SCGT layout (fewer instances) with the same generated AIW. If it loads → package size/I/O.
3. **Remove generated AIW entirely:** run with no AIW (engine may use default). If it loads → AIW content.
4. **Tire config:** check the converted car's `.tyr`/`.tbc` for malformed entries (tire_manager warnings suggest this).

Each bisect step is one run with pre-registered criteria.

## Why this is the right next step

The first run produced zero discriminating evidence. A longer timeout with progression capture is the cheapest way to distinguish "slow load" from "hang," and the bisect plan provides a clear fallback. This follows the user's directive (no budget cap; continue until out of ideas).

## Limits

One run (retry). Bisect steps are separate runs, one at a time. No concurrent launches. Process caps/nice/ionice. Archive evidence. No game data in git. If the retry succeeds, record success and move to G102 or N19/N20. If it fails, record which bisect step discriminated.