# G126 — Fix 32-bit NVIDIA Vulkan/GLX userspace mismatch (one experiment)

- **Guidance ID:** G126
- **Status:** ACTIVE
- **Published:** 2026-12-20 02:20:00 -0500
- **Updated:** 2026-12-20 02:20:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** Environment fix experiment: the 32-bit NVIDIA Vulkan/GLX userspace (580.196.07 extract) is mismatched with the 64-bit/kernel driver (580.196.11). Correcting the ICD path alone (G124) did not fix the stall. This guidance tests whether setting `LD_LIBRARY_PATH` to include the 580.196.07 32-bit libs (so both GLX and Vulkan use the same version) resolves the busy IPC loop. One run, pre-registered.
- **Source commit:** `270dcf0` (G124 E5 diagnostic: busy IPC loop, broken 32-bit ICD not causal) + `70e3a4f` (G125 comparison: driver/32-bit mismatch suspect)
- **Evidence base:** G124 diagnostic report; G125 comparison report; archived working evidence `standalone-wine-20261216/summary.json` (driver 580.196.07, 15/15 probes, stock Ferrari 360 drove); `tools/gtr2_wine_env.py`. Read-only inspection 2026-12-20 02:15.
- **Supersedes:** none (G125 remains ACTIVE; this is the fix experiment)
- **Superseded by:** none

## Assessment

The E5 diagnostic found a busy Wine-server IPC loop. The 32-bit ICD path was corrected (G124) but the stall persisted. The root cause is likely a version mismatch: 64-bit/kernel uses 580.196.11 while 32-bit userspace uses 580.196.07. The G124 run only fixed the ICD JSON path but did not set `LD_LIBRARY_PATH`, so the 32-bit `libGLX_nvidia.so.0` may still resolve to a different (or missing) version, causing repeated failed loads in a tight loop.

## Experiment (one run)

1. **Set environment:**
   - `VK_ICD_FILENAMES=/tmp/opencode/nvidia-580.196.07-extract/32/nvidia_icd.i686.json:/usr/share/vulkan/icd.d/nvidia_icd.x86_64.json`
   - `LD_LIBRARY_PATH=/tmp/opencode/nvidia-580.196.07-extract/32:/tmp/opencode/nvidia-580.196.07-extract/64:$LD_LIBRARY_PATH` (if 64-bit extract exists; otherwise system 64-bit)
   - Ensure the ICD JSON's `library_path` points to the 07 extract's `libGLX_nvidia.so.0`.

2. **Verify 32-bit Vulkan works:** run `WINEPREFIX=<prefix> wine vulkaninfo` or the probe tool's 32-bit stage. If it fails, the 32-bit userspace is broken and this experiment won't help.

3. **Launch GTR2** on VeloparkStockCar (known-good track), trace=1000, timeout 120s. Capture trace, screenshot, telemetry, CPU%.

4. **Restore:** kill wineserver, unset env, clean up.

**Success:** `PlayerFile::Restart` within 120s, no crash, screenshot non-black > 50%.

**Failure (any one):**
- Same stall (busy IPC loop) → 32-bit userspace mismatch is not the cause (or the fix is insufficient). Proceed to Part B.
- Crash/minidump → record EIP.

## Part B (if experiment fails): downgrade or upgrade

If setting `LD_LIBRARY_PATH` doesn't help:
1. **Option 1 — Downgrade driver to 580.196.07** (requires root/sudo). This matches the archived working runtime exactly. Risk: affects other applications. Requires user authorization.
2. **Option 2 — Extract 32-bit userspace from 580.196.11** (if the driver installer or 32-bit libs are available). Search for `libGLX_nvidia.so.580.196.11` in `/usr/lib*`, `/opt`, or the NVIDIA driver package.
3. **Option 3 — Use UMU-Proton path** (has its own 32-bit libs in steamrt4 overrides). The old recipe (`docs/gtr2-runtime-setup.md`) was preserved but had a GDI fault. May work for runtime validation if configured correctly.

## Why this is the right next step

The G124 diagnostic identified a busy Wine IPC loop, not a blocking syscall. The broken 32-bit ICD path was corrected but the stall persisted. The most likely remaining cause is that the 32-bit `libGLX_nvidia.so.0` is still resolving to a mismatched version (or not found), causing repeated failed loads in the tight loop. Setting `LD_LIBRARY_PATH` ensures the correct 32-bit library is used. This is the cheapest, least-invasive fix experiment available (no root, no driver changes).

## Limits

One run (experiment). Part B requires user authorization for invasive changes (driver downgrade). No concurrent launches. Process caps/nice/ionice. Archive evidence. No game data in git. If the experiment succeeds, the SCGT bisect can resume (earlier stalls were environmental). If it fails, proceed to Part B with user authorization.