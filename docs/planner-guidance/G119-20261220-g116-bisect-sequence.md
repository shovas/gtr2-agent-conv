# G119 — G116 bisect sequence: isolate the SCGT ATLN4 setup stall (one run per step)

- **Guidance ID:** G119
- **Status:** ACTIVE
- **Published:** 2026-12-20 01:30:00 -0500
- **Updated:** 2026-12-20 01:30:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N32 bisect of the ATLN4 setup stall (two runs so far: 120s and 600s, both stall in `Game::Setup()`/`Options::Setup()` with `tire_manager` warnings, no crash, no AIW error). One run per step, pre-registered criteria, archive evidence. No concurrent launches.
- **Source commit:** `71bce6a` (updated stall evidence) + `01b4304`
- **Evidence base:** Stall report `docs/planner-blocker-20261220-g116-inconclusive.md`; evidence dir `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/` (SUMMARY, trace, trace_retry_600s, trace_retry_tail, stdout, track_report). Read-only inspection 2026-12-20 01:25.
- **Supersedes:** none (G116/G117/G118 remain ACTIVE; this is the bisect refinement)
- **Superseded by:** none

## Assessment

Two runs, both stall at the same point with `tire_manager` warnings. No crash, no AIW parse error, no CUBE/material error. The CPU stays ~97-99% active. This is not an AIW syntax failure (no parse error) and not a crash. Likely causes in priority order:
1. **Tire config** — `tire_manager` warnings strongly suggest a malformed tire file (`.tyr`/`.tbc`) in the converted car or track.
2. **Track size/I/O** — ATLN4 has 27k+ VRL→GMT conversions; first load may be I/O-bound.
3. **AIW content** — a fabricated field causing an infinite loop during AIW parsing (less likely given no parse error, but possible).

The bisect must change one variable at a time to isolate.

## Bisect sequence (one run per step)

**Step 1 — Tire config check (offline, no runtime).**
Before any run, inspect the converted car's `.tyr` and `.tbc` files for malformed entries (NaN, missing required keys, wrong counts). Also inspect the track's tire references. Record findings. If malformed, fix and re-run the original config (that's Step 1's runtime run). If clean, proceed to Step 2.

**Step 2 — Stock/placeholder AIW (runtime).**
Replace the generated AIW with a minimal valid GTR2 AIW (or a known-good stock SCGT AIW if available) in the same package. Keep everything else identical. Pre-registered criteria: `PlayerFile::Restart` within 300s, no crash, no tire_manager warnings. 
- If it loads → AIW content is the cause; iterate AIW fields.
- If it still stalls → not AIW; proceed to Step 3.

**Step 3 — Smaller layout (runtime).**
Use a smaller SCGT layout (fewer instances) with the generated AIW. 
- If it loads → track size/I/O is the cause.
- If it still stalls → proceed to Step 4.

**Step 4 — No AIW (runtime).**
Run the package with no AIW file (engine may use a default or skip AI). 
- If it loads → AIW content is the cause.
- If it still stalls → track/car content issue; proceed to Step 5.

**Step 5 — Stock car (runtime).**
Replace the converted SCGT car with a stock GTR2 car (e.g., Ferrari 360) on the same converted track. 
- If it loads → converted car/tire config is the cause.
- If it still stalls → track package issue.

Each step: one run, pre-registered criteria, archive evidence, restore PLR/track after.

## Why this is the right approach

The stall has survived two runs with different timeouts and corrected PLR keys. The `tire_manager` warnings are the only diagnostic clue. Bisecting one variable at a time is the only way to isolate the cause without guessing. This follows the user's directive (no budget cap; continue until out of ideas).

## Limits

One run per step. No concurrent launches. Process caps/nice/ionice. Archive evidence. No game data in git. If a step succeeds, record success and move to G102 or N19/N20. If all steps fail, the cause is deeper (engine-level) and needs debugger capture.