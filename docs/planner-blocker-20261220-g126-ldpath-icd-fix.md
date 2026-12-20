# Planner blocker/progress report — 2026-12-20 (G126 32-bit NVIDIA userspace env fix)

## G126 experiment (one run)
- Env: `VK_ICD_FILENAMES=/tmp/opencode/nvidia_icd.i686.json:/usr/share/vulkan/icd.d/nvidia_icd.x86_64.json` (correct 32-bit ICD path) + `LD_LIBRARY_PATH=/tmp/opencode/nvidia-580.196.07-extract/32:$LD_LIBRARY_PATH`.
- 32-bit GLX/Vulkan libs present in extract (`libGLX_nvidia.so.0` -> 580.196.07).
- Launch: VeloparkStockCar control, Wine 11.22 standalone, fresh Xvfb :79, +trace=1000, 120s timeout.

## Result: STALL (same symptom)
- Trace reached `Game::Setup()`/`Options::Setup()` then stopped (4x `tire_manager 1172: Non-existent tire brand ""`), CPU ~97%, no minidump/errors/trace progress. Killed ~64s.
- Evidence: `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/trace_control_velopark_g126_ldpath_icd.txt`.

## Interpretation
- Corrected ICD path + LD_LIBRARY_PATH to 580.196.07 32-bit extract did not fix the stall. The 07/11 userspace-vs-driver mismatch may still be causal in a way LD_LIBRARY_PATH cannot fix (kernel module/ABI mismatch), or the cause is different.
- G124 showed busy Wine-server IPC loop on fds 3/4.

## Next (needs planner/user authorization)
- G126 Part B Option 1: downgrade NVIDIA driver to 580.196.07 (requires root/sudo; impacts system). **Needs user authorization.**
- Option 2: obtain matching 32-bit NVIDIA 580.196.11 userspace libs and update ICD.
- Option 3: UMU-Proton path (has own 32-bit libs) — different runtime path.
- Also consider non-Vulkan/DXVK path? (not supported by current standalone build; historical Wine 11.21 no-Vulkan build was old default).

No further runtime launch without user/planner decision.
