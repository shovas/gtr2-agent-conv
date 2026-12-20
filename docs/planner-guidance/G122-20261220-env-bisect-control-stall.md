# G122 — Environment bisect: VeloparkStockCar control now stalls (env suspect)

- **Guidance ID:** G122
- **Status:** ACTIVE
- **Published:** 2026-12-20 01:45:00 -0500
- **Updated:** 2026-12-20 01:45:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N32/runtime environment diagnosis: the known-good VeloparkStockCar control now stalls identically to SCGT runs (`Game::Setup()`/`Options::Setup()`, `tire_manager 1172` warnings, CPU ~97%, no crash). This invalidates SCGT-specific causality; environment/sandbox/setup is the leading suspect. One run at a time, pre-registered.
- **Source commit:** `571f5c8` (control stall report) + `562a9f3` (step 3)
- **Evidence base:** Control stall report `docs/planner-blocker-20261220-g121-control-stall.md`; bisect report `docs/planner-blocker-20261220-g119-bisect.md`; evidence dir `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/` (trace_control_velopark_g121a.txt). `tools/gtr2_wine_env.py --check` PASS 24. Read-only inspection 2026-12-20 01:40.
- **Supersedes:** none (G119-G121 remain ACTIVE; this pivots from SCGT content to environment)
- **Superseded by:** none

## Assessment

The control experiment (VeloparkStockCar, previously drove in converted cell 1 and cell 3) now stalls identically. This means:
- The SCGT package is likely not the cause (the control also fails).
- The environment/sandbox/setup has changed or is in a bad state.
- The `tire_manager 1172: Non-existent tire brand ""` warning appears in all runs, including stock track + stock car, so it may be benign/environmental rather than causal.

Possible causes (in priority order):
1. **Xvfb/display state** — reused display :79 may be in a bad state (stale, wrong depth, etc.).
2. **Sandbox config drift** — `Config.ini` or PLR may have drifted from the working preset.
3. **Wine prefix state** — prefix may have accumulated bad state (registry, cached shaders, etc.).
4. **Trace side effect** — `+trace=1000` may itself cause the stall (unlikely but possible).
5. **Missing runtime dependency** — a DLL or font changed.

## Environment diagnosis (one run at a time)

**Step E1 — Fresh Xvfb + known-good sandbox.**
Kill the reused Xvfb :79. Start a fresh Xvfb on a new display (e.g., :80) with the same parameters (`-screen 0 1280x1024x24`). Use the pristine sandbox from `../gtr2-restored-runtime-20261215/gtr2_gpu_probe/sandbox_fresh_attempt/` or re-assemble from the documented quickstart. Run VeloparkStockCar with the same PLR and trace. If it loads → Xvfb/display was the cause.

**Step E2 — Fresh sandbox from pristine copy.**
If E1 still stalls, assemble a completely fresh sandbox from the preserved runtime assets (`/tmp/opencode/gtr2_standalone_sandbox` or the restored backup) following `docs/gtr2-wine-runtime-quickstart.md`. Do not reuse any mutated config. Run VeloparkStockCar. If it loads → sandbox config drift.

**Step E3 — No trace.**
If E2 still stalls, run without `+trace=1000` (trace may be the side effect). Capture only screenshot + telemetry. If it loads → trace side effect.

**Step E4 — Fresh Wine prefix.**
If E3 still stalls, create a fresh Wine prefix (do not reuse the existing one) and re-run the probe suite (`wine_runtime_probe.py`) to confirm all 15 layers pass. Then run VeloparkStockCar.

**Step E5 — Compare to archived working evidence.**
Compare the current sandbox's `Config.ini`, PLR, and Wine prefix against the archived working evidence (`../gtr2-project-archive/runtime-evidence/converted-bmw-velopark-skybox-cell3-20261216/` and `standalone-wine-20261216/`). Diff to find drift.

## Why this is the right next step

The control experiment was designed to isolate environment from content. It failed identically, which means the environment is the suspect. Continuing SCGT bisects would waste runs. The environment diagnosis steps above are ordered from cheapest (fresh Xvfb) to most expensive (fresh prefix), and each is one run with clear success/failure criteria.

## Limits

One run per step. No concurrent launches. Process caps/nice/ionice. Archive evidence. No game data in git. If E1 succeeds, the SCGT bisect can resume (the earlier stalls were environmental, not content). If all env steps fail, the cause is deeper (Wine/DXVK/driver) and needs a fresh Wine build or driver check.