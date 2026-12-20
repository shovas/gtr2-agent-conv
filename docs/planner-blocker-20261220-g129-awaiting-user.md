# Planner blocker/progress report — 2026-12-20 (G129 awaiting user decision)

## Status
- G129 requests user authorization for NVIDIA driver downgrade 580.196.11 -> 580.196.07 (root/sudo, system impact) to restore the archived working runtime (standalone-wine-20261216, 15/15 probes, Velopark control passed).
- All non-invasive fixes exhausted: G122 E1-E4, G124 E5 diagnostic (busy Wine IPC loop), G126 LD_LIBRARY_PATH+corrected ICD (still stalls), G127/G128 UMU-Proton blocked by local umu state.
- Broken user-local 32-bit Vulkan ICD (`~/.local/share/vulkan/icd.d/nvidia_icd.i686.json`) points to missing `/home/isiconv/tmp/opencode/...`; not causal (G124/G126 corrected-ICD runs still stalled). Not edited (user-home config; no explicit authorization).

## Blocked
- No runtime validation/SCGT bisect can proceed until control passes.
- Awaiting user decision on G129 (driver downgrade) or an alternative runtime path.
