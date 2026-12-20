# Planner blocker/progress report — 2026-12-20 (G125 archived-runtime comparison)

## G125 Part A (already satisfied by evidence)
- G125 requested running the archived sandbox as-is (`/tmp/opencode/gtr2_standalone_sandbox`, VeloparkStockCar PLR baseline). This is the same sandbox/config used in G121A/G122 E1-E4/G124 E5 runs (PLR restored to Velopark+BMW baseline). All stalled identically at `Game::Setup()`/`Options::Setup()` (4x `tire_manager 1172: Non-existent tire brand ""`, CPU ~97-99%, no trace progress/minidump). No additional run performed (would duplicate evidence).

## G125 Part B (offline comparison)
- Archived working runtime (`../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/summary.json`, 2026-12-16): Wine 11.22 same binary/source sha256 (`/home/isiconv/wine-11.22-vulkan/bin/wine`), Vulkan enabled, probe 15/15 PASS, NVIDIA GTX 1060 driver **580.196.07**.
- Current: same Wine binary/version/source. NVIDIA driver **580.196.11** (CUDA 13.0) — minor driver update since archive.
- 32-bit Vulkan ICD: user-local `~/.local/share/vulkan/icd.d/nvidia_icd.i686.json` points to missing `/home/isiconv/tmp/opencode/nvidia-580.196.07-extract/32/libGLX_nvidia.so.0`; actual extract exists at `/tmp/opencode/nvidia-580.196.07-extract/32/libGLX_nvidia.so.0` (driver 580.196.07 extract). Corrected-ICD run (G124) still stalled.
- 64-bit ICD/system lib OK (`/usr/lib64/libGLX_nvidia.so.0`).

## Interpretation
- Wine/DXVK binary unchanged. Driver changed 580.196.07 -> 580.196.11. 32-bit NVIDIA Vulkan userspace extract is 580.196.07 while kernel/64-bit userspace is 580.196.11; this mismatch may explain DXVK/Wine busy-loop stall. Corrected path alone did not help (still 07-vs-11 mismatch).
- Needs planner/user decision: provide/install matching 32-bit NVIDIA 580.196.11 GLX/Vulkan userspace (or update ICD+extract consistently) and rerun control; or bisect with 64-bit-only/non-DXVK path not applicable to GTR2.

## Status
Blocked on runtime environment (32-bit NVIDIA Vulkan userspace/driver mismatch suspected). No SCGT bisect until control passes.
