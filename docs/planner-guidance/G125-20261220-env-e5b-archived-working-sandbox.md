# G125 — Environment E5b: run the archived working sandbox as-is (isolate runtime regression)

- **Guidance ID:** G125
- **Status:** ACTIVE
- **Published:** 2026-12-20 02:15:00 -0500
- **Updated:** 2026-12-20 02:15:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N32/runtime environment diagnosis: E1-E5 (fresh Xvfb, no trace, fresh sandbox, fresh prefix, diagnostic capture) all stall. The archived working runtime (standalone-wine-20261216) passed all 15 probes and drove stock Ferrari 360 on Anderstorp. This guidance tests whether that exact archived sandbox still works today, isolating a Wine/DXVK/driver/system regression from sandbox/config drift.
- **Source commit:** `270dcf0` (G124 E5 diagnostic: busy IPC loop, broken 32-bit ICD not causal)
- **Evidence base:** E5 diagnostic report `docs/planner-blocker-20261220-g124-e5-diagnostic.md`; archived working evidence `../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/`; `../gtr2-restored-runtime-20261215/`; `tools/gtr2_wine_env.py`. Read-only inspection 2026-12-20 02:10.
- **Supersedes:** none (G124 remains ACTIVE; this is the next diagnostic)
- **Superseded by:** none

## Assessment

The E5 diagnostic revealed a busy Wine-server IPC loop (not a blocking syscall). Correcting the broken 32-bit ICD path did not help. E1-E4 ruled out Xvfb, trace, sandbox dir, and prefix. The remaining suspects are Wine build, DXVK version, NVIDIA driver, or system libraries.

The archived working runtime (`standalone-wine-20261216`) is the single most valuable reference: it passed all 15 probe layers and drove the stock Ferrari 360 on Anderstorp. Running it *as-is* today (without any modification) is the definitive test:
- If it **works** → the current environment has drifted (config, prefix, or a file changed since 12-16). Compare to find the drift.
- If it **stalls** → a Wine/DXVK/driver/system regression occurred between 12-16 and now. Compare versions to identify what changed.

## Experiment (one run)

1. **Use the archived sandbox as-is:** `/tmp/opencode/gtr2_standalone_sandbox` (or restore from `../gtr2-restored-runtime-20261215/gtr2_gpu_probe/sandbox_fresh_attempt/` if the /tmp copy is gone). Do not modify any file.
2. **Verify the archived PLR** points at VeloparkStockCar (it should from the archived config). Check with `strings .../Shovas.PLR | grep "Track File"`.
3. **Run `tools/gtr2_wine_env.py --check`** with the archived prefix to confirm probe layers.
4. **Launch GTR2** with the archived sandbox, trace=1000, timeout 120s. Capture trace, screenshot, telemetry, CPU%.
5. **Do not modify** the archived sandbox; restore it if any mutation occurred.

**Success:** `PlayerFile::Restart` within 120s, no crash, screenshot non-black > 50%.

**Failure (any one):**
- Same stall (CPU ~97%, no trace progress) → environment regression. Proceed to Part B.
- Crash/minidump → record EIP.

## Part B (if archived sandbox stalls): version comparison

If the archived sandbox also stalls, compare:
1. **Wine version:** current `~/wine-11.22-vulkan/bin/wine --version` vs archived (check `../gtr2-restored-runtime-20261215/` or the archived evidence `summary.json`).
2. **DXVK version:** hash/strings of `d3d9.dll` in current prefix vs archived.
3. **NVIDIA driver:** `nvidia-smi` driver version vs archived (if recorded in `standalone-wine-20261216/summary.json`).
4. **Vulkan:** `vulkaninfo` instance/device vs archived.
5. **System:** `uname -r`, `ldd` on wine binary.

Record all differences. If Wine/DXVK/driver changed, that's the cause. If nothing changed, the cause is more subtle (system library, kernel, etc.).

## Why this is the right next step

Running the archived working sandbox as-is is the single most discriminating experiment: it tests whether the environment itself has regressed (independent of any sandbox/prefix/config changes). This is the natural conclusion of the E1-E5 diagnostic sequence. It follows the user's directive (no budget cap; continue until out of ideas).

## Limits

One run (archived sandbox). Part B is offline comparison. No concurrent launches. Process caps/nice/ionice. Archive evidence. No game data in git. If the archived sandbox works, compare to find the drift in the current sandbox. If it stalls, identify the version difference and plan a Wine/DXVK/driver fix.