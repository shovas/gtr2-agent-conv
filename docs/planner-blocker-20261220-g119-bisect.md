# Planner blocker/progress report — 2026-12-20 (G119 bisect)

## Runs (one per step, sequential)
- **Step 4 (no AIW, converted BMW 320si car):** ATLN4 installed with no `.aiw`; PLR pointed to missing `ATLN4.AIW`. 300s timeout, killed at ~1m46s. Trace stalled at `Game::Setup()`/`Options::Setup()` with same 4x `tire_manager 1172: Non-existent tire brand ""` warnings; CPU ~98%, no minidump, no CUBE/AIW/material/parse error. **Same stall. => AIW not the cause.**
- **Step 5 (no AIW, stock 24H BMW M3 GTR car):** same track, PLR vehicle changed to `Teams/24H/BMW M3GTR Teams/BMW Motorsport/04142_G2_BMW_M3GTR.car`. 300s timeout, killed at ~1m34s. Same trace stall, same tire_manager warnings, CPU ~98%, no minidump/errors. **Same stall. => converted BMW 320si car not the cause.**
- **Step 3 (smallest SCGT layout CHTA4, no AIW, stock 24H car):** converted CHTA4 (219 instances, smallest by instances_emitted) installed with no `.aiw`; PLR pointed to CHTA4.TRK/missing AIW, stock 24H BMW M3 GTR. 300s timeout, killed at ~1m35s. Same trace stall at `Game::Setup()`/`Options::Setup()` with same 4x tire_manager warnings; CPU ~98%, no minidump/errors. **Same stall. => not ATLN4-specific/size-only.**

## Evidence
- `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/trace_no_aiw_g119step4.txt`
- `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/trace_no_aiw_stockcar_g119step5.txt`
- `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/trace_chta4_no_aiw_g119step3.txt`
- Prior: `trace_retry_600s.txt`, `SUMMARY.md`.

## Interpretation
- Stall is not caused by generated AIW, not by converted BMW 320si car, and not ATLN4-specific (smallest SCGT layout also stalls). Common symptom: CPU-active stall after `Options::Setup()` with only `tire_manager 1172: Non-existent tire brand ""` warnings, no parse/material/CUBE/minidump errors.
- Remaining suspects: common SCGT track conversion/package issue (TRK/MAS/GMT/HAT/texture/search-path/runtime expectation), or environment/setup interaction. Tire_manager warning appears even with stock car (may be generic/benign).
- Not evidence of AIW semantic failure/success.

## Next (needs planner guidance)
- Control: load a known-good stock/previously-validated converted non-SCGT track in same sandbox/session to rule out env regression.
- If control passes, bisect SCGT package contents: try package with only minimal TRK/GDB/MAS (no HAT?), or compare against a working converted track structure; inspect trace with higher detail / Wine+D3D logging selectively; check for missing required files (e.g. .HAT/.CAM/.AIW expectations) by comparing to working GTR2 track.
- One run at a time, pre-registered.
