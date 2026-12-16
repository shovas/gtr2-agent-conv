# Windows-dependency and runtime-platform classification

Updated 2026-12-16 as part of the standalone Wine runtime reassessment.

## Principle

An EXE, a Win32/DirectX API, a Windows debugger or a shared-memory object does
not by itself make a task Windows-only. Wine is a valid user-mode Windows
execution, debugging and instrumentation environment. A task belongs in category
E only when specific evidence shows that native Windows behaviour, a kernel
driver, proprietary hardware integration or a demonstrated Wine limitation is
required for the task itself.

Keep four separate acceptance statuses: **offline validated**, **Wine runtime
validated**, **native Windows runtime validated**, and **source-fidelity
validated**. Wine evidence is real runtime evidence, but it is never reported as
native Windows validation.

## Categories

- **A** — achievable with native Linux tools, no Wine.
- **B** — achievable by running the original Windows executable under Wine.
- **C** — achievable under Wine with additional dependencies, instrumentation,
  debugging support or graphics configuration.
- **D** — potentially achievable under Wine, pending investigation of a specific
  unsupported or malfunctioning Windows API.
- **E** — genuinely requires native Windows (specific technical justification
  required below).

## Blocking task audit (N17/N18 and dependent work)

| Task / subtask | Category | Evidence and technical justification |
|---|---|---|
| N17 handoff, evidence-bundle format, log/screenshot archival, matrix definitions | A | Markdown/JSON/Python tooling; no Windows execution needed. |
| N17 layered capability probes (loader → prefix → 32/64 PE → GDI/X11 → Vulkan → D3D9 → D3DX9 → audio → DirectInput → shared memory → debugger) | A (Linux/host parts), B/C (Windows-side probes) | MinGW-w64 builds small PE probes; Wine runs them; Xvfb/ImageMagick validate presentation and screenshots. Implemented in `wine_runtime_probe.py` and `tools/wine_probes/wine_probe.cpp`. |
| N17 stock car + stock track control | B/C | GTR2.exe is a user-mode Win32/D3D9 game; historical Wine/Proton runs on this host completed menus, cockpit, laps and pit-in. Needs Vulkan-enabled Wine, compatible DXVK/WineD3D, native `d3dx9_*`, private display and input; no kernel driver is involved. |
| N17 converted car + stock track; stock car + converted track; converted car + converted track | B/C | Same execution path as stock control; differences are converter/content defects, not a Windows requirement. Compare against stock control to separate Wine-specific behaviour. |
| N17 `GTR2Config.exe` execution | B/C | 32-bit Win32 dialog + DirectX/DSETUP imports; previously ran in a Wine/Proton + Xvfb environment. Needs GDI/X11 and D3D9; no native-only API demonstrated. |
| N18 FootController 6-key fix + converted-car shared-memory telemetry | B/C | Runtime behaviour is in converted `.hdc` data and GTR2's shared-memory telemetry. Observation can use `/proc/<pid>/mem` or a MinGW instrumentation process under Wine; existing `gtr2_drive_linux.py` already read telemetry under Wine. |
| N18 inertia tensor / `arr244` writer trace | B/C (D if the selected Wine debug path fails) | Offline disassembly is A; live breakpoints/watchpoints use user-mode debug APIs, GDB as parent of a locally compiled Wine, WineDbg or a MinGW instrumentation DLL. No Windows kernel facility is required. |
| N18 pit-spot assignment debugger breakpoint (`0x403620`/`0x42a218`) | B/C | User-mode breakpoint and memory/register inspection in the game process. Parent-process debugging with a locally built Wine is the planned fallback to restricted attach in a container. |
| N18 global-material registration / instancing include-lib trace | B/C | User-mode game logic, file I/O and D3D9/DLL call tracing; API interception or debugger breakpoints under Wine suffice. |
| N18 HAT loading and mesh-derived HAT runtime check | B/C | File format/loading and rendering validation inside GTR2. Offline HAT analysis is A; runtime HAT acceptance needs a working client renderer, not native Windows. |
| N18 converted track geometry/surfaces, cockpit, physics, AI race starts, completed laps, source-vs-converted comparison | B/C | All are user-mode GTR2 execution and rendering/input/telemetry tasks. Wine runtime differences must be separated with the stock control; native Windows is useful as a reference only if a Wine-specific discrepancy is demonstrated. |
| N18 Brno `FLAG_TOT` race, sky whiteout, pit-box wedge, Cadillac manual engagement | B/C (D only for a specifically identified unsupported API) | Previously reproduced under Wine/Proton; investigation uses game logic/data, debugger, or Direct3D/DirectInput/audio configuration. No Windows-only dependency is established. |
| N18 automated driving / valid telemetry | B/C | Mouse/XTest input and telemetry reading already worked under Wine/Proton; a standalone Vulkan-enabled Wine build tests the same user-mode APIs. |
| Wine reverse-engineering platform (GDB, WineDbg, debug channels, MinGW instrumentation DLL, API hooks) | A/B/C | Locally compiled Wine with symbols and parent-debugger support is the preferred path; unavailable container debugger attachment is a configuration restriction, not evidence that Windows is required. |
| Dedicated server as runtime substitute | B (limited scope) | Runs under Wine but never opens client track `.gtr` archives; it can test server/physics/AIW paths only, not client geometry/rendering acceptance. |

Other work packages that reference runtime validation (N3/N4/N6/N8/N13/N14/N15/
N16/N21/N28/N29/N30/N31/N32): their conversion, audit, metadata, material,
profile, archive and report portions are **A** (native Linux tools); only the
subsequent in-game load/acceptance portion is **B/C** under this same matrix.
They add no newly established category-E requirement.

### Category E

No N17/N18 item is currently classified E. Native Windows would become required
only if a concrete experiment showed one of the following:

1. The task specifically certifies behaviour against Microsoft's Windows or
   Direct3D implementation (final native-Windows reference acceptance).
2. The defect reproduces only on native Windows or requires a Windows kernel
   driver / proprietary hardware integration that Wine cannot supply.
3. A documented Wine-unimplemented or malfunctioning Windows API is the direct
   cause of the task failure and cannot be replaced by another debugger,
   instrumentation path or software renderer.

Final native-Windows acceptance and Wine-runtime acceptance remain distinct
claims; neither replaces the other. Native Windows is an additional reference
platform, not the default prerequisite for runtime work.

## Current runtime status (2026-12-16)

### Historical evidence (must not be generalized)

- Wine/Proton on this Linux host has rendered GTR2 menus, cockpits and completed
  laps on stock and converted content (`docs/runtime-validation.md`,
  `docs/status-handoff.md`). That establishes Wine viability for user-mode GTR2
  execution on the host.
- The preserved `UMU-Proton-11.0-2e` + steamrt4 configuration later hit a
  specific failure chain: MountMgr/winebus/nsi driver creation failed
  `c0000022`, `winex11` was not loaded, the GDI shared handle table stayed null,
  and `null+0x36E` page faults followed (`docs/runtime-fault-debugging.md`). The
  earlier `create_device_manager()` access-check explanation was rechecked in
  2026-12-16 and is not supported by source/binary inspection; exact rejection
  point remains open and is configuration-specific.
- The pre-existing `~/wine/bin/wine` 11.21 build is fault-free in GDI probes but
  was compiled **without Vulkan support** (`vulkan_init_once Wine was built
  without Vulkan support`), so it cannot be the DXVK runtime.
- An inaccessible debugger or pressured container in that specific environment
  is a configuration limitation, not a Windows requirement and not a rejection
  of Wine technology.

### Standalone runtime architecture — VERIFIED 2026-12-16

A user-local Wine **11.22** source build with modern WoW64
(`--enable-archs=i386,x86_64`) and Vulkan enabled was built and tested as a
clean alternative to the pressure-vessel/UMU-Proton configuration. Build recipe
and exact configuration are in `docs/wine-runtime-bootstrap.md`; all 15 layered
capability probes passed on a fresh prefix (32/64 PE, GDI/X11, Vulkan GTX 1060
logical device, built-in and DXVK D3D9, D3DX9, DirectSound8, DirectInput8,
shared memory, debug API, GTR2Config dialog, GTR2 main menu screenshot). Manual
stock control (stock Ferrari 360 Modena + Anderstorp) entered the session and
rendered the monitor and cockpit under DXVK/Vulkan; the telemetry mapping was
present (`Ferrari 360 Modena`, gear 0). Evidence:
`../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/`
(`standalone_wine_11_22_probe_20261216.json`, `summary.json`, screenshots,
DXVK log, trace). This is a separately testable architecture, not another
variation of the existing UMU-Proton container. **Status boundary:** this is
**Wine runtime validated** for stock-control session/cockpit and stage-16
automated 25 s driving (gear 1, steer -0.98, 113.87 m, max 7.73 m/s after fixing
DIK->X keycode mapping, top-window focus and scratch PLR mouse controls);
converted-content matrix and full-lap confirmation remain open, and none of this
is claimed as **native Windows runtime validated**.
