# Planner blocker/progress report — 2026-12-20 (G119 bisect)

## Runs (one per step)
- **Step 4 (no AIW, converted BMW 320si car):** ATLN4 installed with no `.aiw`; PLR pointed to missing `ATLN4.AIW`. 300s timeout, killed at ~1m46s. Trace stalled at `Game::Setup()`/`Options::Setup()` with same 4x `tire_manager 1172: Non-existent tire brand ""` warnings; CPU ~98%, no minidump, no CUBE/AIW/material/parse error. **Same stall. => AIW not the cause.**
- **Step 5 (no AIW, stock 24H BMW M3 GTR car):** same track, PLR vehicle changed to `Teams/24H/BMW M3GTR Teams/BMW Motorsport/04142_G2_BMW_M3GTR.car`. 300s timeout, killed at ~1m34s. Same trace stall, same tire_manager warnings, CPU ~98%, no minidump/errors. **Same stall. => converted BMW 320si car not the cause.**

## Evidence
- `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/trace_no_aiw_g119step4.txt`
- `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/trace_no_aiw_stockcar_g119step5.txt`
- Prior: `trace_retry_600s.txt`, `SUMMARY.md`.

## Interpretation
- Stall is not caused by generated AIW and not by the converted BMW 320si car. Remaining suspects: ATLN4 track package content/load (large/invalid GMT/TRK/MAS reference path), or environment. Tire_manager warning appears even with stock car (may be generic/benign in this setup).
- Step 3 (smaller SCGT layout) or control (stock track with same setup) is next.

## Next
- Run Step 3: smaller SCGT layout (fewest instances) converted package, stock car, no AIW. If loads, ATLN4-specific/size issue. If stalls, SCGT track conversion pipeline issue.
