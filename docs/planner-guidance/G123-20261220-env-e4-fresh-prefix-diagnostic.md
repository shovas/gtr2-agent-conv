# G123 — Environment E4: known-good restored prefix + diagnostic (one run)

- **Guidance ID:** G123
- **Status:** ACTIVE
- **Published:** 2026-12-20 01:50:00 -0500
- **Updated:** 2026-12-20 01:50:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N32/runtime environment diagnosis: E1-E3 (fresh Xvfb, no trace, fresh sandbox copy) all stall identically. E4 uses the restored known-good prefix (`../gtr2-restored-runtime-20261215/gtr2_gpu_probe/pfx/`) to isolate Wine prefix drift. E5 (diagnostic strace/Wine debug) as fallback. One run at a time.
- **Source commit:** `4b4b32b` (G122 env bisect E1/E3/E2 report)
- **Evidence base:** Env bisect report `docs/planner-blocker-20261220-g122-env-bisect.md`; restored runtime at `../gtr2-restored-runtime-20261215/`; `tools/gtr2_wine_env.py`; `docs/gtr2-wine-runtime-quickstart.md`; `docs/wine-runtime-bootstrap.md`. Read-only inspection 2026-12-20 01:45.
- **Supersedes:** none (G122 remains ACTIVE; this is E4-E5)
- **Superseded by:** none

## Assessment

E1 (fresh Xvfb), E2 (fresh sandbox copy), E3 (no trace) all stall identically on VeloparkStockCar. The remaining suspect is the Wine prefix or deeper Wine/DXVK/driver. A known-good restored prefix exists at `../gtr2-restored-runtime-20261215/gtr2_gpu_probe/pfx/` (from the 2026-12-16 standalone Wine verification, 15/15 probe layers passed). Using it directly isolates prefix drift from Wine/DXVK/driver issues.

## E4 — Known-good restored prefix (one run)

1. **Do not mutate the restored prefix.** Copy it to a working location (e.g., `/tmp/opencode/gtr2_prefix_e4/`) or use it read-only via `WINEPREFIX=`.
2. **Assemble a minimal sandbox** using the restored prefix + a known-good VeloparkStockCar package + stock car (BMW 320si or 24H). Use the standard PLR (Track File / AI Database File pointing at VeloparkStockCar).
3. **Run `tools/gtr2_wine_env.py --check`** with the restored prefix to confirm all 15 probe layers pass.
4. **Launch GTR2** under standalone Wine 11.22 with trace=1000, timeout 300s. Capture trace, screenshot, telemetry, CPU%.
5. **Restore:** kill wineserver, clean up.

**Success:** `PlayerFile::Restart` within 300s, no crash, screenshot non-black > 50%.

**Failure (any one):**
- Same stall → prefix is not the cause; deeper Wine/DXVK/driver issue. Proceed to E5.
- Crash/minidump → record EIP.
- Different error → new diagnostic.

**Interpretation:**
- If loads → current sandbox prefix has drifted; replace it with the restored one and re-run SCGT experiments.
- If still stalls → Wine/DXVK/driver or system-level issue; proceed to E5.

## E5 — Diagnostic (if E4 stalls)

If E4 still stalls, capture diagnostic data without a new game launch variant:
1. **Wine debug channel:** run with `WINEDEBUG=+loaddll,+module,+seh` (limited, not full trace) to see DLL loading and exceptions. This is diagnostic, not a new game variant.
2. **strace sample:** `strace -p <pid> -e trace=file,process -c` for 10s during the stall to identify blocked syscalls.
3. **Compare environment:** diff `env` output between the current shell and the 2026-12-16 working session (archived in `../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/`).
4. **DXVK log:** check for Vulkan device loss or shader compilation hang.

Record findings. Do not launch another game variant until E5 is analyzed.

## Why this is the right next step

E4 is the last cheap isolation (prefix drift vs. Wine/DXVK/driver). The restored prefix is a known-good baseline from the 2026-12-16 verification (15/15 probes, stock Ferrari 360 drove). If it also stalls, the cause is below the prefix (Wine build, DXVK, driver, or system). E5 provides the diagnostic data to identify which.

## Limits

One run (E4). E5 is diagnostic, not a game launch. No concurrent launches. Process caps/nice/ionice. Archive evidence. No game data in git. If E4 succeeds, replace the sandbox prefix and resume SCGT experiments (G119/G120/G121). If E4 fails, analyze E5 before further runs.