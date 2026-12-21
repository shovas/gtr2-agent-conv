# G135 T1 — NVIDIA 580.196.11 path re-verification (menu automation)

- **Date:** 2026-12-21
- **Guidance:** G135 (ACTIVE), T1
- **Method:** archived E1 procedure `run_e1a4.sh` (Xvfb :79 1280x1024, Wine 11.22, prefix, sandbox, DXVK native overrides, **no `VK_DRIVER_FILES`** = NVIDIA ICD), copied to scratch with only the by-name `pkill -x GTR2.exe` cleanup removed (G135 owned-PID rule).

## Results

- **T1a (archived AIW argument, Anderstorp):** `LOADED=1`; session reached
  (`PlayerFile::Restart`), engine running, telemetry name `BMW 320si E90 2008`,
  pos (38.5, 0.3, 237.9). The drive then aborted with
  `FAILURE reason=plr_layout_mismatch` because the sandbox PLR selects
  VeloparkStockCar while the script passed `3Anderstorp.AIW` - a setup
  mismatch, not a runtime failure.
- **T1b (AIW matched to the PLR: VeloparkStockCar.AIW):** `LOADED=0` - no
  session within the polls. This is the known run-to-run startup/menu
  variance, not a driver regression.

## Conclusion

The NVIDIA path is alive under menu automation (T1a reached a session and
telemetry with no busy-loop symptom), confirming the Dec 20-21 "environment
regression" was menu-idle. A clean full-lap control still needs one run where
the menu reaches the session with matching PLR/AIW; T1b shows the startup
variance can lose a launch. No driver downgrade is needed.

Evidence: `../gtr2-project-archive/runtime-evidence/g135-t1-nvidia-menu-20261221/`.

## T1-complete loop (2026-12-21)

Three sequential NVIDIA-path launches with the PLR-matching `VeloparkStockCar.AIW`
(bounded retry, self-cleaning): sessions loaded intermittently (`LOADED=1` in
launch 1 and parts of 2/3). The one driving launch reached the main lap and
stalled at `pos=(109.1,-284.4)` after 136 s (`FAILURE reason=stalled phase=main`).
No `LAP COMPLETE`; runs 2/3 mostly did not load.

Conclusion: the fast NVIDIA path is alive but the harness driver still cannot
complete a lap (stall/overshoot class), matching the lavapipe controller finding.
The startup/menu variance also persists. Evidence: `/tmp/opencode/g136_t1loop.*`
(scratch; not archived).
