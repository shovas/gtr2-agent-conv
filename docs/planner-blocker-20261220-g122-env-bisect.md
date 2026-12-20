# Planner blocker/progress report — 2026-12-20 (G122 env bisect E1-E4)

## G122 executed (one run per step)
- **E1 fresh Xvfb:** killed reused :79 (owned by this session), started fresh Xvfb :79 (1280x1024x24). Same sandbox/PLR/prefix. 120s timeout.
  - Result: **STALL** same symptom (`Game::Setup()`/`Options::Setup()`, 4x `tire_manager 1172: Non-existent tire brand ""`, CPU ~99%, no minidump/errors, no trace progress). Killed ~63s.
  - Evidence: `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/trace_control_velopark_g122e1_freshxvfb.txt`
- **E3 no trace (deviation: cheaper than E2, done before E2):** same sandbox/prefix/fresh Xvfb, no `+trace=1000`. 120s timeout.
  - Result: **STALL** (CPU ~99% for 60s+, no trace file written as expected). Killed ~63s. Not a trace side effect.
- **E2 fresh sandbox copy:** full `cp -a` of `/tmp/opencode/gtr2_standalone_sandbox` to temp dir (6.4GB), ran from copy. 120s timeout.
  - Result: **STALL** same symptom/trace point. Killed ~63s.
  - Evidence: `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/trace_control_velopark_g122e2_freshsandbox.txt`
  - Temp copy deleted after run.
- **E4 fresh Wine prefix:** created fresh prefix (`wineboot -u`), set basic AeDebug/WineDbg/Audio registry keys, ran control on same sandbox with fresh prefix + fresh Xvfb :79. 120s timeout.
  - Result: **STALL** same symptom/trace point. Killed ~63s.
  - Evidence: `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/trace_control_velopark_g122e4_freshprefix.txt`
  - Temp prefix deleted after run.

## Checks (offline)
- `tools/gtr2_wine_env.py --check` PASS (24) before runs.
- Config/EXE hashes match canonical/archived (`Config.ini` 5df175..., `GTR2.exe` 0d355d9...). PLR restored to Velopark+BMW baseline.
- No GTR2/wineserver leftovers between runs; wineserver -k used.

## Interpretation
- Stall reproduces across fresh Xvfb, no-trace, fresh sandbox copy, and fresh Wine prefix. Not Xvfb/trace/sandbox-dir/prefix state.
- Control track (VeloparkStockCar, previously validated) stalls identically to SCGT runs; SCGT-specific causality is invalid until control passes.
- Remaining suspects: Wine/DXVK/Vulkan/driver/system regression, or a hang in GTR2 setup under this runtime context (busy-loop CPU ~97-99%). Archived good run reached `PlayerFile::Restart` after same tire_manager warnings.
- E5 comparison shows same EXE/config hashes.

## Next (needs planner guidance)
- Diagnostic (no new game launch needed): capture stack/sample during stall (`eu-stack`/`gdb -batch -ex "thread apply all bt"` or `/proc/<pid>/syscall`) on a controlled repro run if planner approves.
- Or test with the older known-good Wine/runtime layout from archived evidence (standalone-wine-20261216) / compare DXVK/Vulkan state.
- No SCGT conversion bisect until control passes.
