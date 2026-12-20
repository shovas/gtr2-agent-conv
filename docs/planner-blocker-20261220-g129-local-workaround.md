# Planner blocker/progress report — 2026-12-20 (G129 local userspace workaround attempts)

## User directive
"Find the solution as your own local user in your local wine environment" (no system driver downgrade / no root).

## Attempts (one GTR2 run each, controlled)

1. **wined3d builtin (`d3d9=b`) on Wine 11.22 + Xvfb :79** (no DXVK)
   - Result: **no hang**. Exited at video init (`Could not find .HDC`, trace reached VidMan::Enter then clean exit). Confirms DXVK/32-bit NVIDIA Vulkan path is the busy-loop trigger.
   - Evidence: `/tmp/g129_wined3d.out`, trace tail in shell evidence.

2. **Wine 11.21 (`~/wine/bin/wine`, no Vulkan) on 11.22 prefix** 
   - Result: invalid (wineserver version mismatch / prefix upgrade conflict). Aborted, wineserver killed. No GTR2 evidence.

3. **Matching 580.196.11 32-bit NVIDIA userspace** (extracted from `https://us.download.nvidia.com/tesla/580.196.11/NVIDIA-Linux-x86_64-580.196.11.run` to `/tmp/opencode/nvidia-580.196.11-extract/32`, ICD + `LD_LIBRARY_PATH` set)
   - Result: **same busy-loop stall** at `Game::Setup()`/`Options::Setup()` (4x tire_manager warnings), CPU ~98%. 
   - Rules out 32-bit/64-bit userspace version mismatch as sole cause.

4. **wined3d + 32-bit Mesa software GL** (downloaded/extracted Rocky 9 mesa i686 rpms to temp; `LIBGL_DRIVERS_PATH`/`LD_LIBRARY_PATH` pointed at them, `d3d9=b`)
   - Result: **no hang**, but same video-init exit (`Could not find .HDC`). Temp mesa extract cleaned up.

## Conclusion
- DXVK/native-d3d9 + NVIDIA 32-bit Vulkan/GL on driver 580.196.11 hangs (busy Wine IPC loop). Not fixed by matching 32-bit 580.196.11 userspace.
- wined3d avoids the hang but cannot initialize GTR2 video in this Xvfb/env (HDC/GLX/DRI3 limitations; no 32-bit NVIDIA GLX usable without the problematic path? / Xvfb has no DRI3).
- No no-root userspace fix found that both avoids hang and initializes GTR2 video.
- Remaining viable fix: driver downgrade to 580.196.07 (root, G129) or a different display/GPU runtime path with working 32-bit GL.

## Artifacts
- `/tmp/opencode/nvidia-580.196.11-extract/32` kept (392MB, may be useful). 800MB download scratch cleaned.
