# G133 R1 pre-registration and result — lavapipe (software Vulkan) DXVK control

- **Date:** 2026-12-21 (pre-registered before launch)
- **Guidance:** `docs/planner-guidance/G133-20261221-runtime-lavapipe-and-n32-auto-aiw.md` (ACTIVE)
- **Setup:** full-copy sandbox from the preserved working sandbox
  (`/tmp/opencode/gtr2_standalone_sandbox` -> fresh `/tmp/opencode/g133_r1.*/sandbox`),
  prefix `/tmp/opencode/gtr2_standalone_prefix`, Xvfb `:79` (1280x1024x24),
  VeloparkStockCar converted track + stock BMW 320si (same PLR control as G121A/G125).
  `tools/gtr2_wine_env.py --check` = **overall PASS, checks=24**.
- **Single changed variable vs the last control run:** Vulkan ICD selection for DXVK:
  `VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.x86_64.json` (Mesa lavapipe /
  llvmpipe, Vulkan 1.4.348) plus `LP_NUM_THREADS` (llvmpipe worker threads).
  No prefix, Wine binary, sandbox layout, DXVK version or GTR2 config change.
- **Pre-check:** `vulkaninfo --summary` with the lavapipe ICD lists
  `llvmpipe (LLVM 22.1.8, 256 bits)` (PHYSICAL_DEVICE_TYPE_CPU).
- **Command (one game instance, 300 s timeout):**

```sh
export WINE_BIN="$HOME/wine-11.22-vulkan/bin/wine"
export WINEPREFIX=/tmp/opencode/gtr2_standalone_prefix
export WINEDEBUG=-all
export WINEDLLOVERRIDES='d3d9=n;d3dx9_31=n;d3dx9_41=n;d3dx9_42=n;d3dx9_43=n;mfc42=n,b;mscoree=b;mshtml=d'
export DISPLAY=:79
export VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.x86_64.json
export LP_NUM_THREADS=$(( $(nproc) > 2 ? $(nproc) - 1 : 1 ))
cd "$R1DIR/sandbox"
(ulimit -u 400; nice -n 5 ionice -c 2 -n 6 timeout -k 5 300 "$WINE_BIN" ./GTR2.exe +trace=1000)
```

- **Pre-registered criteria (from G133):**
  - **PASS:** reaches `PlayerFile::Restart`/session within 300 s **without** a
    pinned-CPU busy loop at `Game::Setup()`; ideally telemetry displacement or a
    non-black screenshot.
  - **PARTIAL:** menu/loading advances but is very slow (>300 s) or renders black.
  - **FAIL:** same at-`Game::Setup()` busy loop, crash/minidump, or DXVK rejects
    the lavapipe device.
  - **No mixed variables:** only the Vulkan ICD selection changes vs the last control.

## Result

**Outcome: FAIL (no session) - but the DXVK/NVIDIA busy-loop hang did NOT reproduce.**

- DXVK v3.2 selected the software device and created a D3D9 device/swapchain:
  `Found device: llvmpipe (LLVM 22.1.8, 256 bits) (llvmpipe 26.1.1)`, 31.2 GiB heap,
  requested presentation 800x600 windowed R5G6B5/D16.
- GTR2.exe did not stall at `Game::Setup()`/`Options::Setup()` and showed no
  pinned-CPU busy loop: the trace reached video setup, logged **160x**
  `setup.cpp 1268: Could not find .HDC`, then exited cleanly
  (`VidMan::Enter` -> `Game::Exit` -> ... -> `OSMan::Exit`). No minidump
  (`UserData/Log/Minidump` empty). CPU sample at t=45 s shows no GTR2.exe;
  the auto-launched `GTR2Config.exe` dialog was at 99.4% (typical GUI spin) and
  was killed together with the prefix wineserver after the run.
- Interpretation **(corrected by G134)**: the `.HDC` lines are known nonfatal
  setup lookups (the working Dec 16 trace contains the same block); the actual
  R1 failure is inside `VidMan::Enter` (video setup rejection), after which
  GTR2 auto-launches `GTR2Config.exe`. The driver premise is also corrected:
  the archived working Dec 16-18 DXVK logs already report NVIDIA
  **580.196.11**, so G129's 580.196.07 downgrade premise is unsupported and
  G129 is superseded by G134.
- Per the pre-registration this is FAIL (no session), so no second run with
  mixed changes. Follow-up R2/R3 results are in
  `docs/planner-blocker-20261221-g134-r2-lavapipe-config.md`.
- Evidence (archive `runtime-evidence/g133-r1-lavapipe-20261221/`):
  `run.log` (DXVK device + swapchain), `trace.txt`, `shot_45.png`
  (1280x1024), `cpu_samples.txt`, `run_r1.sh`.
