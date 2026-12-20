# Planner blocker/progress report — 2026-12-20 (G122 env bisect E1-E3)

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

## Checks (offline)
- `tools/gtr2_wine_env.py --check` PASS (24) before runs.
- Config/EXE hashes match canonical/archived (`Config.ini` 5df175..., `GTR2.exe` 0d355d9...). PLR restored to Velopark+BMW baseline.
- No GTR2/wineserver leftovers between runs; wineserver -k used.

## Interpretation
- Stall is not caused by reused Xvfb, not by `+trace=1000`, not by sandbox dir state (fresh copy also stalls). Control track (VeloparkStockCar) stalls identically to SCGT runs.
- Remaining suspects per G122: Wine prefix state (E4), deeper Wine/DXVK/driver issue, or a system/runtime change. Also possible the 120s timeout is insufficient in this environment now (but CPU-active stall at same trace point as before; archived good run reached PlayerFile::Restart after same tire_manager warnings).
- SCGT conversion bisects remain invalid until control passes.

## Next (needs planner guidance / heavier step)
- E4: fresh Wine prefix + probe suite, then control run (needs care not to disturb existing prefix).
- Or inspect why Game::Setup/Options::Setup blocks (Wine/DXVK logs, strace sample) — diagnostic, not a game launch variant.
- No further runtime launch until planner picks next step.
