# Planner blocker/progress report — 2026-12-20 (G121 control stall)

## G121 Experiment A (control) executed
- Preflight: env check PASS (24). No GTR2/wineserver running. Xvfb :79 already present (reused; not started by this step).
- PLR was already restored to known-good baseline: `VeloparkStockCar/VeloparkStockCar.trk|.AIW` + `BMW 320SI 2008/1/00001_08_BMW_TEAM_UK.CAR`.
- Launched GTR2.exe +trace=1000, timeout 120s (G121 spec). 

## Result: STALL (same symptom as SCGT runs)
- Trace advanced to `Game::Setup()`/`Options::Setup()` then stopped (only 4x `tire_manager 1172: Non-existent tire brand ""` warnings).
- GTR2 stayed CPU-active (~97%) for 60s+ with no further trace lines, no minidump, no CUBE/AIW/material/parse error. Killed at ~64s.
- Evidence: `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/trace_control_velopark_g121a.txt`.

## Interpretation
- **Environment/sandbox/setup issue is now the leading suspect**, not SCGT package content. The same stall occurs on the previously-used VeloparkStockCar control track.
- This invalidates SCGT-specific causality conclusions from G119 steps 3/4/5 (those stalls may be environmental). The AIW-not-cause signal is weaker than before because the control also stalls.
- Possible causes: Xvfb/display state, sandbox config/profile drift, Wine prefix state, missing runtime dependency, or trace/log side effect. Needs env bisect.

## Next (needs planner guidance)
- Verify sandbox/runtime baseline: run `tools/gtr2_wine_env.py --check` (already PASS), confirm Xvfb ownership/state, try fresh display, try without clearing trace in-place, or restore sandbox from overlay/pristine copy.
- Re-run control on a known-clean sandbox before any SCGT bisect.
- Do not attribute SCGT stall to conversion until control passes.
