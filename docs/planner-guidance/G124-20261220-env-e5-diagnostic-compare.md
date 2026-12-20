# G124 — Environment E5: diagnostic capture + compare against archived working runtime

- **Guidance ID:** G124
- **Status:** ACTIVE
- **Published:** 2026-12-20 02:00:00 -0500
- **Updated:** 2026-12-20 02:00:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N32/runtime environment diagnosis: E1-E4 (fresh Xvfb, no trace, fresh sandbox, fresh prefix) all stall identically. E5 captures diagnostic data (stack sample, Wine debug, env diff, DXVK log) and compares against the archived working runtime (standalone-wine-20261216, 15/15 probes, stock Ferrari 360 drove). One controlled repro run for diagnostic capture only.
- **Source commit:** `64409d3` (G122 E4 fresh-prefix stall)
- **Evidence base:** Env bisect report `docs/planner-blocker-20261220-g122-env-bisect.md`; archived working evidence `../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/`; `../gtr2-restored-runtime-20261215/`; `tools/gtr2_wine_env.py`; `docs/wine-runtime-bootstrap.md`. Read-only inspection 2026-12-20 01:55.
- **Supersedes:** none (G122/G123 remain ACTIVE; this is E5)
- **Superseded by:** none

## Assessment

E1-E4 all stall. The cause is below the prefix: Wine build, DXVK version, NVIDIA driver, Vulkan state, or system libraries. The archived working runtime (2026-12-16) passed all 15 probes and drove the stock Ferrari 360 on Anderstorp. Something changed between then and now. The EXE and Config.ini hashes match, so the difference is in the runtime environment.

## E5 — Diagnostic capture (one controlled repro + no new game variant)

### Part A: Environment comparison (offline, no launch)

1. **Wine build:** `wine --version` and `wine --version` from the archived build (`../gtr2-restored-runtime-20261215/.../wine --version`). Compare. If different → Wine build regression.
2. **DXVK version:** Check `d3d9.dll` (DXVK) version in current prefix vs archived. `strings .../d3d9.dll | grep -i dxvk` or check file hash.
3. **NVIDIA driver:** `nvidia-smi` (driver version, CUDA version). Compare to archived (if recorded).
4. **Vulkan:** `vulkaninfo --summary` (instance version, device). Compare.
5. **System libraries:** `ldd` on `wine` and `GTR2.exe` dependencies. Check for missing/changed libs.
6. **Environment variables:** diff `env` output against archived (if saved). Check `WINEPREFIX`, `WINELOADER`, `DXVK_*`, `VK_*`, `DISPLAY`.

Record all findings in a diagnostic report.

### Part B: Stack sample (one repro run, diagnostic only)

1. Launch GTR2 on VeloparkStockCar with the same pre-registered setup, trace=1000, timeout 120s.
2. At ~60s (during the stall), capture: `gdb -batch -p <pid> -ex "thread apply all bt"` (full backtrace) and `cat /proc/<pid>/stack` (kernel stack).
3. Also capture `strace -p <pid> -e trace=file,process -c` for 5s (syscall summary).
4. Kill the process after capture. Do not let it run to timeout.

Record the backtrace and syscall summary. The backtrace will show exactly where the main thread is stuck (Wine, DXVK, GTR2 code, or a system call).

### Part C: Wine debug channel (optional, if E5A/B inconclusive)

Run with `WINEDEBUG=+loaddll,+seh,+tid` (limited channels) to see DLL loading and exceptions. This is diagnostic, not a new game variant. Capture to file.

## Interpretation guide

- **Backtrace in GTR2 code (0x4xxxxxx):** game-level hang; inspect the function and its inputs.
- **Backtrace in wine/dxvk (winevulkan, dxvk):** Wine/DXVK regression; compare build versions.
- **Backtrace in a system call (futex, poll, etc.):** synchronization issue; check for deadlocks.
- **strace shows repeated failed syscalls:** missing file/resource.
- **DXVK log shows device loss:** Vulkan/driver issue.

## Why this is the right next step

E1-E4 exhausted all cheap environment variables (Xvfb, trace, sandbox, prefix). The remaining unknowns are Wine/DXVK/driver/system state. E5 Part A is fully offline (no launch). Part B requires one launch but is diagnostic only (capture + kill, not a full run). This is the highest-information, lowest-risk step available. It follows the user's directive (no budget cap; continue until out of ideas).

## Limits

Part A: offline, no launch. Part B: one launch, diagnostic capture + kill at ~60s (not a full run). Part C: optional diagnostic. No concurrent launches. Process caps/nice/ionice. Archive evidence. No game data in git. If E5 identifies a root cause (e.g., Wine version mismatch), fix it and re-run the control (VeloparkStockCar) as a separate step. If E5 is inconclusive, the cause may be a subtle system change and needs a fresh Wine build or driver reinstall.