# Planner blocker/progress report — 2026-12-20 (G124 E5 diagnostic)

## G124 Part A (offline) findings
- Wine: `wine-11.22` (`~/wine-11.22-vulkan/bin/wine`).
- NVIDIA: GTX 1060 6GB, driver 580.196.11, CUDA 13.0.
- Vulkan loader warns: broken 32-bit ICD `~/.local/share/vulkan/icd.d/nvidia_icd.i686.json` points to missing `/home/isiconv/tmp/opencode/nvidia-580.196.07-extract/32/libGLX_nvidia.so.0` (actual exists at `/tmp/opencode/nvidia-580.196.07-extract/32/libGLX_nvidia.so.0`). 64-bit ICD ok (`/usr/share/vulkan/icd.d/nvidia_icd.x86_64.json` -> `/usr/lib64/libGLX_nvidia.so.0`).
- GTR2/DXVK sandbox files unchanged (`GTR2.exe` 0d355d9..., `Config.ini` 5df175...).

## G124 Part B (one repro run, diagnostic capture)
- Launch: VeloparkStockCar control, Wine 11.22 standalone, Xvfb :79, +trace=1000, `VK_ICD_FILENAMES` overridden to corrected 32-bit ICD + system 64-bit ICD. 120s timeout, killed after ~70s.
- Result: **same stall** at `Game::Setup()`/`Options::Setup()` (4x tire_manager brand warnings), CPU ~98%.
- Diagnostic capture (at ~60s, during stall):
  - `strace -c`: busy loop (not blocked): `rt_sigprocmask` 43%, `read` 26%, `writev` 16%, `write` 14% (21663 calls/10s). Matches ~98% CPU.
  - `strace` sample: tight 64-byte IPC loop on fds 3/4 (Wine server protocol messages), repeated read/write/writev sequence.
  - `gdb -batch thread apply all bt`: no useful symbols (`??` frames only); saved `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/g124_bt.txt`.
  - /proc stack unreadable (permission denied).

## Evidence
- `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/trace_control_velopark_g124_vkicd_fix.txt`
- `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/g124_bt.txt`

## Interpretation
- Correcting the broken 32-bit Vulkan ICD path did **not** fix the stall (may still be worth fixing the user-local ICD file separately).
- Stall is a busy Wine-server IPC loop after `Options::Setup()`, not a blocking syscall. Root cause not identified.
- Possible next diagnostics (planner decision): run with `WINEDEBUG=+sync,+loaddll,+seh` (limited) to file; compare against archived working Wine build/DXVK/prefix behavior; check if 32-bit Vulkan actually works (`vulkaninfo` 32-bit / probe tool with corrected ICD); bisect Wine build/driver changes since 2026-12-16.

## Safety/cleanup
- GTR2 killed, wineserver stopped, Xvfb killed, temp ICD json removed. No sandbox/prefix mutation.
