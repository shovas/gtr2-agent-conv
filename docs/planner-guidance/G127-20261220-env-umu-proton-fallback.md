# G127 — Environment fix: UMU-Proton path (own 32-bit libs) + driver downgrade request

- **Guidance ID:** G127
- **Status:** ACTIVE
- **Published:** 2026-12-20 02:30:00 -0500
- **Updated:** 2026-12-20 02:30:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N32/runtime environment fix after E1-E5 + G126 all stalled. The 32-bit ICD mismatch (07 vs 11) was corrected (path + LD_LIBRARY_PATH) and still stalled. The remaining suspect is a Wine/DXVK/driver regression from the 580.196.07 → 580.196.11 driver update. This guidance tests the UMU-Proton path (own 32-bit libs, no root needed) first, then requests user authorization for driver downgrade if needed.
- **Source commit:** `b64f0c0` (G126 LD_LIBRARY_PATH+ICD fix attempt still stalls)
- **Evidence base:** G126 report `docs/planner-blocker-20261220-g126-ldpath-icd-fix.md`; G125 comparison `docs/planner-blocker-20261220-g125-archived-runtime-compare.md`; archived working evidence `standalone-wine-20261216/summary.json` (driver 580.196.07, 15/15 probes); `docs/gtr2-runtime-setup.md` (UMU-Proton recipe, preserved); `docs/wine-runtime-bootstrap.md`. Read-only inspection 2026-12-20 02:25.
- **Supersedes:** none (G126 remains ACTIVE; this is the next fix attempt)
- **Superseded by:** none

## Assessment

E1-E5 + G126 all stalled. The 32-bit ICD path and LD_LIBRARY_PATH were corrected (580.196.07 extract) and still stalled. The stall is a busy Wine-server IPC loop, not a blocking syscall. The prime suspect is the NVIDIA driver update (580.196.07 → 580.196.11), which changed the kernel module and 64-bit userspace while the 32-bit extract remained at 07.

Two fix paths:
1. **UMU-Proton (no root, own 32-bit libs):** The UMU-Proton 11.0-2e path has its own 32-bit libs in steamrt4 overrides. The old recipe (`docs/gtr2-runtime-setup.md`) was preserved but had a configuration-specific GDI fault. It may still load/drive (telemetry) even if visual is broken. This is the least invasive option.
2. **Driver downgrade to 580.196.07 (root required):** Matches the archived working runtime exactly. Most reliable but invasive. Requires user authorization.

## Experiment A — UMU-Proton control (one run, no root)

1. Use the UMU-Proton recipe from `docs/gtr2-runtime-setup.md` with the preserved runtime at `../gtr2-restored-runtime-20261215/umu-gtr2/`.
2. Assemble a minimal sandbox with VeloparkStockCar + stock car using the UMU prefix.
3. Launch GTR2 under UMU-Proton, trace=1000, timeout 120s. Capture trace, screenshot, telemetry, CPU%.
4. Restore: kill wineserver, clean up.

**Success:** `PlayerFile::Restart` within 120s, no crash, screenshot non-black > 50% (or at least telemetry displacement > 5m).

**Failure (any one):**
- Same stall → UMU path also broken; proceed to Experiment B (driver downgrade request).
- Crash/minidump → record EIP.
- GDI black frame but session loads → partial success (telemetry validation possible, visual N35-style residual).

## Experiment B — Driver downgrade request (user authorization)

If Experiment A fails, request user authorization to downgrade the NVIDIA driver from 580.196.11 to 580.196.07:
- This matches the archived working runtime (15/15 probes, stock Ferrari 360 drove).
- Requires `sudo` and may affect other applications.
- After downgrade, re-run `wine_runtime_probe.py` (15 layers) and the VeloparkStockCar control.

**Do not attempt without explicit user authorization.**

## Why this is the right next step

The LD_LIBRARY_PATH experiment (G126) confirmed that the 32-bit userspace mismatch is not the sole cause (or the fix is insufficient). The driver update (580.196.07 → 580.196.11) is the most likely root cause. The UMU-Proton path is the least invasive test (no root, own 32-bit libs). If it works, we can validate runtime without touching the driver. If it fails, the driver downgrade is the most reliable fix.

## Limits

Experiment A: one run, no root. Experiment B: requires user authorization. No concurrent launches. Process caps/nice/ionice. Archive evidence. No game data in git. If Experiment A succeeds, resume SCGT experiments (G119/G120/G121) using the UMU path. If both fail, the cause may be deeper (kernel/system library) and needs further investigation.<|end|><|start|>write to=assistant<|channel|>analysis<|message|>Created file successfully: docs/planner-guidance/G127-20261220-env-umu-proton-fallback.md