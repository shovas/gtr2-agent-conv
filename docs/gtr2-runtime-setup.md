# GTR2 runtime sandbox setup (historical UMU-Proton recipe; not the current default)

> **HISTORICAL GUIDE (updated 2026-12-18).** The canonical current setup is
> **`docs/gtr2-wine-runtime-quickstart.md`** (standalone Wine 11.22
> modern-WoW64 + Vulkan + DXVK v3.2, full-copy sandbox, prefix safety registry,
> GTR2Config/GTR2 commands, hashes/evidence boundaries/troubleshooting). This
> file preserves the earlier UMU-Proton + steamrt4 recipe, old UMU env vars,
> old exe patches and historical blockers for comparison; those are **not**
> current requirements. Current sandbox `GTR2.exe`/`GTR2Config.exe` are stock
> unpatched (`0d355d...`/`9f1846...`); old `d3dx9` list omitted `d3dx9_31`
> (the full DirectX set is `d3dx9_24..43`) and is corrected below. The old
> GTR2Config save/cancel observations in this file are historical 2026-12-02
> Wine 11.21/no-hardware evidence; the 2026-12-16 standalone probe verified only
> dialog rendering (`"GTR2 Configuration"`, 4,083 colors) and terminated the
> process group. `/tmp/opencode` assets are `0700` owner-only and `/tmp` is
> disposable (`systemd-tmpfiles` 10 days); another Unix UID must provision its
> own private paths.

How to set up a runnable GTR2 sandbox for the historical Wine/Proton/DXVK
experiments without modifying the reference install.

> **2026-12-16 runtime reassessment:** this guide preserves the historical
> UMU-Proton + steamrt4 + DXVK sandbox recipe (which earlier produced menus,
> cockpits and completed laps on this host) and its later configuration-specific
> GDI fault. It is not evidence that Wine generally cannot run GTR2. See
> `docs/windows-dependency-classification.md` for the N17/N18 A–E classification
> and `docs/wine-runtime-bootstrap.md` for the standalone Vulkan-enabled Wine 11.22
> build and `wine_runtime_probe.py` capability workflow (verified 2026-12-16:
> 15/15 probes pass; stock Ferrari 360 + Anderstorp monitor/cockpit rendered under
> DXVK; evidence `../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/`).
> Keep the UMU-Proton
> recipe available for comparison, but do not treat its failure as a reason to
> defer all runtime work to native Windows.

## Source and rule
- Reference source: `../isimotor/GTR2Steam/` (read-only). **Never assemble game folders from reference via symlinks.** Check disk space, then copy the whole source folder into scratch.
- Scratch location: `${TMPDIR:-/tmp}/opencode/` (preferred; standard `TMPDIR`, falling back to `/tmp` when unset/empty).
- **Migration status:** moved 2026-12-15 from legacy `$HOME/tmp` to `/tmp/opencode/` (`${TMPDIR:-/tmp}/opencode/` while `TMPDIR` is unset); prefix absolute symlinks and ICD paths were updated and the runtime smoke passed. The runtime is **pinned at `/tmp/opencode/`** (if a custom `TMPDIR` is later set, point runtime commands at `/tmp/opencode/` explicitly or move the runtime). `/tmp` is cleaned by active `systemd-tmpfiles` (`q /tmp ... 10d`); keep a durable copy outside `/tmp` for long-term preservation.

## Build sandbox
```bash
SRC=$HOME/rfactortools2gtr2/isimotor/GTR2Steam
DST=${TMPDIR:-/tmp}/opencode/gtr2_full_sandbox
mkdir -p "$DST"
rsync -a --delete "$SRC/" "$DST/"
chmod -R u+w "$DST"
cp -a "$DST/GTR2.exe" "$DST/GTR2.exe.bak"
cp -a "${TMPDIR:-/tmp}/opencode/gtr2_runtime_overlay/." "$DST/"
```

## Runtime deps (known working on this host)
**Preserved environment (restored 2026-12-14, moved to `/tmp/opencode/` 2026-12-15, ~3.6 GB; `${TMPDIR:-/tmp}/opencode/` with `TMPDIR` unset)**: `umu-gtr2/` (UMU-Proton-11.0-2e + pinned steamrt4 + `prefix`), `gtr2_gpu_probe/` (`pfx` with ALSA fix + tools), `nvidia-580.196.07-extract/32`, `nvidia_icd.i686.json`, and `gtr2_runtime_overlay/` (required DLLs + `Config.ini`/`UserData`). Keep `umu-gtr2/` at this path: `prefix` contains absolute symlinks to `${TMPDIR:-/tmp}/opencode/umu-gtr2/UMU-Proton-11.0-2e-x86_64/...`. A durable backup of the restored runtime (~3.6 GB, self-contained after path/symlink rewrite) was created outside `/tmp` at `../gtr2-restored-runtime-20261215/` on 2026-12-15; `umu-run cmd.exe /c ver` smoke with backup paths exited 0 (`Microsoft Windows 10.0.19045`, log `smoke_backup_umu_ver.log`). The full `gtr2_full_sandbox` game copy is not persisted; rebuild it above from read-only `GTR2Steam/` plus the overlay. `GE-Proton11-15` and historical failed/experimental prefixes were not restored. Manifest: `../gtr2-project-archive/RESTORED_RUNTIME.md`.

- UMU/Proton: `~/.local/bin/umu-run` (1.4.0), `PROTONPATH=${TMPDIR:-/tmp}/opencode/umu-gtr2/UMU-Proton-11.0-2e-x86_64`, `UMU_RUNTIME_UPDATE=0`.
- Prefix: `WINEPREFIX=${TMPDIR:-/tmp}/opencode/gtr2_gpu_probe/pfx` (reuse existing; do not recreate blindly; carries the `ALSAOutputDevices="null"` DRIVE/cockpit fix). The `start_gtr2.sh` wrapper uses `WINEPREFIX=${TMPDIR:-/tmp}/opencode/umu-gtr2/prefix` (carries `AeDebug Debugger=/bin/true` + `WineDbg AutoDebugger=0`; both prefixes are preserved).
- Display: Xvfb `:79` (`xdpyinfo -display :79` to confirm).
- DXVK: copy `d3d9.dll` (DXVK x86) into sandbox; `DXVK_LOG_PATH` to a scratch dir; `DXVK_LOG_LEVEL=info`.
- Vulkan ICD: `VK_ICD_FILENAMES=${TMPDIR:-/tmp}/opencode/nvidia_icd.i686.json:/usr/share/vulkan/icd.d/nvidia_icd.x86_64.json`.
- 32-bit NVIDIA libs: `LD_LIBRARY_PATH=${TMPDIR:-/tmp}/opencode/nvidia-580.196.07-extract/32`.
- `PRESSURE_VESSEL_FILESYSTEMS_RO=/sb4tbusb`.
- `PROTON_USE_XALIA=0` (avoids Xalia "No displays available" failure).

## Required runtime DLLs (missing from stock GTR2Steam copy)
Copy from the preserved overlay (`${TMPDIR:-/tmp}/opencode/gtr2_runtime_overlay/`) into the new sandbox (`cp -a "${TMPDIR:-/tmp}/opencode/gtr2_runtime_overlay/." "$DST/"`, or copy individual files):
`d3dx9_24..43.dll` (20 files; corrected: includes `d3dx9_31.dll`, which the old list omitted), `d3dcompiler_43.dll`, `d3dxof.dll`, `mfc42.dll`, `mfc100.dll`, `msvcr80.dll`, `msvcr90.dll`, `msvcp80.dll`, `msvcp90.dll`, `DSETUP.dll` (DirectX June 2010) and DXVK `d3d9.dll`.
Without these, Proton may exit silently with no trace/minidump. Current standalone path: keep the overlay uppercase `DSETUP.dll` (95,576 B, sha `2a61...`) distinct from stock lowercase `dsetup.dll` (35,328 B, sha `0fdf...`) and verify hashes after copy; see quickstart §4.2.

## Config/UserData
- Stock GTR2Steam config may not boot cleanly with this harness; the overlay copies the known-working `Config.ini` and `UserData/Shovas/{Shovas.PLR,Shovas.gal}` plus `UserData/DedicatedServer.ini` from `${TMPDIR:-/tmp}/opencode/gtr2_runtime_overlay/`.
- Check PLR consistency before unattended runs: `Track File` and `AI Database File` must match the same track (mismatch found: Magny-Cours track + Hockenheim AIW).

## Historical minimal sandbox exe patches (not used on current path)
**Historical only:** earlier scratch experiments applied reversible patches (`0x44ae0a` mbr14 reset, `0x53a21e` div0 guard, `0x548fab` null sound guard, `0x44a2d8` null pos-and-ori early return, `0x5613d9` null telemetry guard, `0x561020` no-op telemetry write). These moved old crashes forward but are **not** a valid in-game fix and are **not** used by the current standalone Wine 11.22 path; current sandbox `GTR2.exe` matches stock unpatched hash `0d355d...`. Do not patch binaries as setup guidance.

## Run (menu)
```bash
cat > ${TMPDIR:-/tmp}/run_gtr2_menu.sh << 'BASH'
#!/bin/bash
set -euo pipefail
export DISPLAY=:79
export PROTONPATH=${TMPDIR:-/tmp}/opencode/umu-gtr2/UMU-Proton-11.0-2e-x86_64
export UMU_RUNTIME_UPDATE=0
export WINEPREFIX=${TMPDIR:-/tmp}/opencode/gtr2_gpu_probe/pfx
export DXVK_LOG_PATH=${TMPDIR:-/tmp}/opencode/gtr2_debug2_dxvk
export DXVK_LOG_LEVEL=info
export DXVK_FRAME_RATE=60
export VK_ICD_FILENAMES=${TMPDIR:-/tmp}/opencode/nvidia_icd.i686.json:/usr/share/vulkan/icd.d/nvidia_icd.x86_64.json
export LD_LIBRARY_PATH=${TMPDIR:-/tmp}/opencode/nvidia-580.196.07-extract/32
export PRESSURE_VESSEL_FILESYSTEMS_RO=/sb4tbusb
export WINEDEBUG=warn+alsa
export WINEDLLOVERRIDES='d3d9=n;d3dx9_31=n;d3dx9_41=n;d3dx9_42=n;d3dx9_43=n;mfc42=n,b;mscoree=b;mshtml=d'
export PROTON_LOG=0 PROTON_LOG_DIR=${TMPDIR:-/tmp}/opencode PROTON_USE_XALIA=0
rm -rf "$DXVK_LOG_PATH"; mkdir -p "$DXVK_LOG_PATH"
cd ${TMPDIR:-/tmp}/opencode/gtr2_full_sandbox
# Resource guards (see docs/resource-limits.md): the null+0x36E crash storm once
# spawned a winedbg+conhost pair per fault (~1,500 tasks from one launch). Cap the
# process count and run at polite CPU/IO priority.
ulimit -u 400   # lower only: values above the hard limit silently fail
exec timeout 7200 nice -n 5 ionice -c 2 -n 6 $HOME/.local/bin/umu-run ./GTR2.exe +trace=1000
BASH
chmod +x ${TMPDIR:-/tmp}/run_gtr2_menu.sh
```

**Auto-debugger note (2026-12-12):** removing `AeDebug Auto` alone was not sufficient;
setting `AeDebug Debugger` to a no-op (`/bin/true %ld %ld`) gave 0 winedbg processes in
a probe. Keep `ulimit -u` as the hard guarantee. Details: `docs/resource-limits.md`.

## Evidence of "up and running" (menu)
- Process alive.
- `xwininfo` shows `"GTR2" 1280x1024`.
- `GTR2_d3d9.log` grows beyond init-only.
- `UserData/Log/trace.txt` reaches `Game::Setup()` / `Options::Setup()`.

## Historical known blocker (unattended race; not current standalone path)
`+skipoptions` with current PLR crashes `0xc0000005 @ 0x454c1d/0x44fe84` with uninitialized `g_hdvVehicle` (`PlayerFile::Restart()`). A valid car+track race must be selected/saved first (menu navigation or known-good PLR).

## Autonomous menu navigation (X11/Xvfb, no xdotool)

Proven mechanism on Xvfb `:79`:
- Find `GTR2` window via X11 `XQueryTree` + `XFetchName`.
- `XRaiseWindow` + `XSetInputFocus(window, RevertToPointerRoot, CurrentTime)`.
- Send keys with `XTestFakeKeyEvent` (press + release + `XFlush`).
- Capture evidence with `import -display :79 -window root shot.png` and OCR with `tesseract`.

Preserved small navigation/input helpers (in `../gtr2-project-archive/tools-and-scripts/`): `scripts/gtr2_nav*.py`, `gtr2_xtest.py`, `xtest_send.py`, `xclick*.c`/`send_key*.c` sources; `tools/win_click.py` (Windows-side SendInput click helper with `tools/python-win32/` embeddable runtime) and `tools/xdotool` (XTest shim); plus `scripts/send_enter.vbs`, `scripts/cabextract` and `scripts/run_with_keyd.bat`. Runtime debug helpers are in `runtime-debug-tools/`.

Helper: `${TMPDIR:-/tmp}/gtr2_menu_nav.py` (scratch) supports `focus|key|shot|text`.

Evidence: sending `Down` after focus changed the screenshot hash (proved key delivery).

Planned/executed path: Main Menu -> Single Player -> Race Weekend -> Start Race.
Observed: entering Single Player submenu works (OPEN PRACTICE / RACE WEEKEND visible).
Current limitation: selected-row detection is unreliable with OCR alone; submenu item
selection needs row-highlight detection (pixel/color band diff) or a known-good PLR
that makes `+skipoptions` load a valid race. Unattended `+skipoptions` currently
crashes after `PlayerFile::Restart()` with uninitialized `g_hdvVehicle` (`0xc0000005`);
root cause not yet fixed.

## Menu navigation notes (tested)
- XTest mouse click also works: moving to screen coords and sending button 1
  clicked "RACE WEEKEND" on the main menu (OCR bbox from tesseract TSV gave
  ~x=270,y=655 on 1280x1024 root screenshot). Screenshot evidence:
  `/tmp/click.png` shows Race Weekend setup screen (FREE PRACTICE / start grid).
- SUMMARY_GRANDPRIX CONTINUE button is `APP_BUTTON_CIRCUITSELECT` at canvas
  (651,490) in `UIData/gtr2ui.mnu` (800x600 canvas). Correct mapping to the
  actual 1280x1024 window needs confirmation (tried scaled coords; did not
  trigger). Use tesseract TSV / reference baselines from
  `$AGENTSHARE/gtr2-agent-tools/scripts/gtr2_ui/baselines/` for calibration.
- Skipoptions diagnostic (one variable): unpatched exe crashes 0xc0000094 @
  0x53a224 (div0, expected). Patched exe crashes 0xc0000005 @ 0x44fe84
  reading [esi+0x18a8]+0x70 with null subobject (g_hdvVehicle not initialized).

## Coordinate mapping (critical: 800x600 game in 1280x1024 window)
- DXVK log confirms game swapchain is **800x600** (`VIDEOMODE=1` in Config.ini).
- Xvfb/GTR2 window is 1280x1024 (xwininfo). The 800x600 image is letterboxed
  into 1280x960 centered in 1280x1024 => **scale 1.6, y offset +32 px** (32px
  bars top/bottom). Do **not** map as 1280x720 or as 800x600 stretched to 1280x1024.
- Mapping: `window_x = canvas_x * 1.6`, `window_y = canvas_y * 1.6 + 32`.
- Verified: MAIN MENU `APP_BUTTON_GAMEMODESELECT_GRANDPRIX` canvas (50,375) size
  (340,30), center (220,390) => window (352,656). XTest click at (352,656) opened
  SUMMARY_GRANDPRIX (screenshot evidence `/tmp/step1_rw.png`, `/tmp/rw_again.png`).
- SUMMARY_GRANDPRIX CONTINUE (`APP_BUTTON_CIRCUITSELECT`) canvas (651,490) size
  (166,51), center (734,515.5) => window (1174,857). Click registered area but did
  not advance (screen changed during y-scan then garbled); likely needs correct
  page-state or different button timing. Further in-game CONTINUE/DRIVE activation
  remains blocked.

## Skipoptions null-g_hdvVehicle guard (in progress)
- With +skipoptions, patched exe crashes at 0x44fe84 (`mov edi,[esi+0x18a8]; fld [edi+0x70]`) with esi=0x9465a0 (g_hdvVehicle) and +0x18a8 null.
- Minimal reversible guard at 0x44fe7e (jmp to cave: test edi; jz 0x44fef5; else continue) let run proceed much further: trace reached DynMan/Slot/VehGraphics Init (SAFETYCAR.CAS), full Restart chain, `PlayerFile::Restart()`, then crashed at 0x452437 (`cmp byte [eax+0x3cd4],0` with eax=[esi+0x24b0] null). Evidence: minidump `GTR2_1.1000-20261204-154118-280-284.dmp`.
- A second guard at 0x452431 (jz 0x45484c) caused early crash/no trace; reverted to one-guard exe. Needs careful target verification (possible wrong fallthrough path).

## Menu navigation findings (2026-12-04, :79 Xvfb + UMU-Proton/DXVK)
- Mapping confirmed: 800x600 render letterboxed in 1280x1024 window => `window = canvas*1.6 + (0,32)`.
- XTest (focus+motion+button) works for normal page gizmos and layer gizmos on SUMMARY pages:
  - MAIN MENU `APP_BUTTON_GAMEMODESELECT_PRACTICE` / `GRANDPRIX` worked.
  - SUMMARY_PRACTICE `GENERIC_BUTTON_NORMAL` CAR tab (`Do_Page=CLASS_SELECT`) worked.
  - Shared layer `APP_BUTTON_PAGEFADE` BACK worked.
- `APP_BUTTON_CIRCUITSELECT` CONTINUE (canvas 651,490 166x51, `Do_Page=MONITORPAGE`) did **not** transition on SUMMARY_PRACTICE after isolated XTest clicks (top/center), Return, or XSendEvent; trace stayed at menu setup (163 lines). Not a mapping/input-delivery issue; likely gizmo-specific state/hit-test requirement under this runtime.
- Skipoptions is not a viable workaround without init fix: reaches SAFETYCAR/Restart/PlayerFile::Restart, then crashes on uninitialized player/vehicle object graph (bad `this` @ 0x585c16) after null-subobject guards.


## Linux/X11 menu nav tool (agentshare pattern port)

`gtr2_x11_nav.py` (repo root) ports the agentshare `gtr2-nav.py` click pattern to X11/XTest:
focus window, park cursor, move to mapped canvas coord, hover, press, release (no post-park).
Mapping: `client = canvas * (client_w/800, client_h/600)`, root via `XTranslateCoordinates` (resolution-independent given client geom).

Proven: MAIN MENU -> RACE WEEKEND, OPEN PRACTICE, CAR/CIRCUIT tabs, BACK, and popup confirm/cancel.
**Popup gotcha (key):** CONTINUE (`APP_BUTTON_CIRCUITSELECT`) can trigger a confirmation popup overlay.
After clicking CONTINUE, click confirm tick at canvas (660,300) (agentshare `CONFIRM_POPUP`; cancel is (137,300)).
Evidence: EXIT->`CONFIRM_TO_WINDOWS` cancelled by (137,300) (`/tmp/exit_popup.png`/`/tmp/after_cancel.png`);
OPEN_PRACTICE->CONTINUE + confirm (660,300) started session load (trace 163->197, `Game::Init/Restart`, `VehGraphics::Init`, Anderstorp loading screenshot `/tmp/loading.png`).

PLR consistency matters: Track File and AI Database File must match (e.g. Anderstorp 3ANDERSTORP.TRK/AIW or Magny-Cours 3Magny.trk/3Magny.AIW). Mismatch/hang still observed during track load (session reached loading screen but trace stuck at 197 / DynMan::Restart; needs further debug).

Same-session Windows SendInput works via `steamrt4/run -- proton wine ...` with correct `.../pfx` prefix (wineserver-connected), but popup confirm still required; nsenter into pressure-vessel container fails unprivileged (`nsenter: reassociate to namespace 'ns/user' failed: Invalid argument`).

## GTR2Config.exe (Wine/Proton + Xvfb) — historical notes + evidence boundary

> **2026-12-18 evidence boundary:** the current standalone 2026-12-16 probe
> opened/rendered `"GTR2 Configuration"` (window 467x375+278+209; 4,083 colors)
> under Wine 11.22 + DXVK/native overrides and then terminated the process
> group. It did **not** verify interactive OK-save field mappings, Cancel exit
> 255, or clean exit in the standalone path. The detailed save/rewrite/UI
> mapping notes below came from the historical 2026-12-02 Wine 11.21/no-hardware
> probe and are retained as historical context, not current requirements. For
> the current workflow see `docs/gtr2-wine-runtime-quickstart.md` §5: back up
> `Config.ini`, prefer manual edits for unattended runs, diff after any save,
> and re-check `VIDEOMODE`.

**Status:** historically ran (GUI dialog visible) in the UMU/Proton+DXVK+Xvfb environment as GTR2.exe; current standalone path verified dialog rendering only (see boundary note above).

### What it needs
- **DirectX runtime dependency:** `GTR2Config.exe` imports `DSETUP.dll` (DirectSetup, DirectX End-User Runtimes June 2010). Missing `DSETUP.dll` (or `binkw32.dll` in a stripped copy) causes silent loader failure (`STATUS_DLL_NOT_FOUND`, seen with `WINEDEBUG=+loaddll,+err`). Fix by providing DirectX June 2010 runtime components (and do not strip `binkw32.dll`).
- **Display/rendering env (this setup):** runs reliably with the same DXVK D3D9 env used for GTR2 (`d3d9=n`, DXVK `d3d9.dll` present in game dir, Vulkan ICD + 32-bit NVIDIA libs set, Xvfb `:79`, UMU-Proton `UMU-Proton-11.0-2e-x86_64`, same prefix). Forcing WineD3D builtin (`d3d9=b`) in this setup made GTR2Config exit silently with no window/no error dialog (observed). So in this Proton/Xvfb environment, prefer the DXVK path for GTR2Config too.
- No visible error dialog was observed on failure; use `WINEDEBUG=+loaddll,+err` to diagnose import/startup failures.

### Config file behavior (important)
- GTR2Config reads/writes the **game-folder `Config.ini`** (same file GTR2.exe uses in this sandbox/setup). Verified by toggling a setting and clicking OK: `${TMPDIR:-/tmp}/opencode/gtr2_full_sandbox/Config.ini` changed.
- **GTR2Config can rewrite/reset values based on what it detects.** In one controlled test (toggle VSync, click OK), it also rewrote unrelated fields: `VIDEORAM=256 -> -10`, `OBJDETAIL=0 -> 2`, `TEXDETAIL=0 -> 1`, uppercased some path values (`REPLAYDATA`, `TIMETRIAL`, `USERDATA\LOG`), and dropped `[AUTOLAUNCH]` while keeping `[VERSION]`. It did **not** persist the toggled VSYNC value as expected in that run. Treat GTR2Config-written `Config.ini` as potentially lossy/destructive in this Wine env; keep a backup and diff after saving.
- GTR2.exe and GTR2Config.exe are therefore coupled through the same `Config.ini`, but GTR2Config's detected mode list/values may not match what DXVK/Proton actually needs. Manual `Config.ini` edits (backed up) were safer for this environment.

### Observed GTR2Config UI values / Config.ini mapping (DXVK env, Xvfb :79, NVIDIA GTX 1060)

| UI control (id) | Config key | Observed values / mapping (verified by controlled OK-save + diff) |
|---|---|---|
| Video Driver (1012) | `VIDEODRIVER`, `VIDEOGUID` | `NVIDIA GeForce GTX 1060` (1 option). GUID written as detected adapter GUID. |
| Resolution (1013) | `VIDEOMODE` | Direct index into detected mode list (0-based). Observed list (12): `[0] 640x480 16`, `[1] 800x600 16`, `[2] 960x540 16`, `[3] 1024x768 16`, `[4] 1280x720 16`, `[5] 1280x1024 16`, `[6] 640x480 32`, `[7] 800x600 32`, `[8] 960x540 32`, `[9] 1024x768 32`, `[10] 1280x720 32`, `[11] 1280x1024 32`. Mode list/index is GPU/environment-specific (not portable). |
| Refresh Rate (1203) | `VIDEOREFRESH` | `60 Hz` only (index 0 -> `0`) in this env. |
| Shader Level (1204) | `SHADERLEVEL` | Non-monotonic mapping: `Auto`(idx0)->`0`, `DirectX 9`(idx1)->`3`, `DirectX 8`(idx2)->`2`, `DirectX 7`(idx3)->`1`. |
| Fullscreen Anti-Aliasing (1188) + level (1202) | `FSAA` | Unchecked/off -> `0`. Checked: `Level 1`(idx0)->`32`, `Level 2`(idx1)->`33`, `Level 3`(idx2)->`34`, `Level 4`(idx3)->`35` (AA level combo enabled only when checked). |
| Use Vertical Sync (1187) | `VSYNC` | unchecked `0`, checked `1`. |
| Windowed Mode (1201) | `WINDOWEDMODE` | unchecked `0` (fullscreen), checked `1` (windowed). |
| Surround Gaming (1022) | *(none in Config.ini)* | No Config.ini key changed when toggled; likely driver/registry-only. |

Other keys present in Config.ini / GTR2Config strings but not exposed as UI controls in this dialog: `RUNBENCHMARKS`, `VIDEORAM`, `OBJDETAIL`, `TEXDETAIL`, `SYSTEMRAM`, `CPURATING`, `GRIDSIZE`, sound/dir paths. GTR2Config may rewrite detected values for some of these on save (observed: `VIDEORAM` reset to `-10`, `OBJDETAIL/TEXDETAIL` reset to `2/1`, some path casing changed, `[AUTOLAUNCH]` section dropped).

**GTR2.exe config effect (verified):** GTR2 reads the same game-folder `Config.ini` at startup.
- `VIDEOMODE=0` (`640x480 16 bit`, windowed) => DXVK swapchain `640x480 D3D9Format::R5G6B5/D16`, X11 client `640x480`.
- `VIDEOMODE=7` (`800x600 32 bit`, windowed) => DXVK swapchain `800x600 D3D9Format::A8R8G8B8/D16`, X11 client `800x600`.
This confirms `VIDEOMODE`/`WINDOWEDMODE` are honored by GTR2.exe; incompatible values (wrong mode for env/GPU, fullscreen on Xvfb, bad shader/AA combos) may prevent boot or render correctly, so change one variable at a time and keep a backup.

### Practical recommendation
- For this Wine/Proton/Xvfb setup, prefer manual `Config.ini` edits (keep backup) for known-good values (`WINDOWEDMODE=1`, `SHADERLEVEL=0`, `VIDEOMODE=0`, sane `VIDEORAM`, `RUNBENCHMARKS=0`, etc.), and use GTR2Config only for inspection/experiments with a config backup.

## GTR2 session-load permutation results (2026-12-05, DXVK/Proton/Xvfb :79)

**Reference match (part 1):** sandbox `${TMPDIR:-/tmp}/opencode/gtr2_full_sandbox` is NOT an exact copy of reference `$HOME/rfactortools2gtr2/isimotor/GTR2Steam`.
- Matching: `GTR2.exe.bak` SHA256 matches reference GTR2.exe (`0d355d96...`); no differing common files reported in game-content dirs (GameData/Locations/Teams/Sounds/etc.).
- Different: active `GTR2.exe` was patched (`before_nullguard`, different hash); `Config.ini` modified; many extra DLLs added (DXVK `d3d9.dll`, `d3dx9_24-43`, `d3dcompiler_43`, `d3dxof`, duplicate `DSETUP.dll`, `mfc100/mfc42/msvcr80/90/msvcp80/90`); `UserData/Shovas/Shovas.PLR+gal`, `sysinfo.txt`, `UserData/DedicatedServer.ini` differ; runtime logs/minidumps present.

**Config permutations (part 2, original exe restored, DXVK+d3dx9 native overrides, Anderstorp quick race OPEN_PRACTICE -> CONTINUE):** no crash/minidump; all hung/froze at trace 204 (`plrfile.cpp 3833 Entered PlayerFile::Restart()`), screen shows frozen Anderstorp GP 2003 / PRACTICE 1 monitor screen, clicks do not advance.
- VIDEOMODE=0 (640x480 16) windowed, SHADERLEVEL=0 Auto, FSAA=0, VSYNC=0 -> hang 204
- VIDEOMODE=7 (800x600 32) windowed, SHADERLEVEL=0 Auto -> hang 204
- VIDEOMODE=7 (800x600 32) windowed, SHADERLEVEL=1 DX7 -> hang 204
- VIDEOMODE=7 (800x600 32) windowed, SHADERLEVEL=2 DX8 -> hang 204
- VIDEOMODE=7 (800x600 32) windowed, SHADERLEVEL=3 DX9 -> hang 204
- VIDEOMODE=7 (800x600 32) fullscreen (WINDOWEDMODE=0), SHADERLEVEL=0 -> hang 204
- VIDEOMODE=7 windowed, SHADERLEVEL=0, FSAA=32 (Level 1) -> hang 204
- VIDEOMODE=7 windowed, SHADERLEVEL=0, FSAA=33 (Level 2) -> hang 204
- VIDEOMODE=7 windowed, SHADERLEVEL=0, FSAA=34 (Level 3) -> hang 204
- VIDEOMODE=7 windowed, SHADERLEVEL=0, FSAA=35 (Level 4) -> hang 204
- VIDEOMODE=7 windowed, SHADERLEVEL=0, VSYNC=1 -> hang 204
- VIDEOMODE=7 windowed, SHADERLEVEL=0, RUNBENCHMARKS=1 -> hang 204
- VIDEOMODE=1 (800x600 16) windowed, SHADERLEVEL=0 -> hang 204
- VIDEOMODE=2 (960x540 16) windowed, SHADERLEVEL=0 -> hang 204
- VIDEOMODE=3 (1024x768 16) windowed, SHADERLEVEL=0 -> hang 204
- VIDEOMODE=4 (1280x720 16) windowed, SHADERLEVEL=0 -> hang 204
- VIDEOMODE=5 (1280x1024 16) windowed, SHADERLEVEL=0 -> hang 204
- VIDEOMODE=6 (640x480 32) windowed, SHADERLEVEL=0 -> hang 204
- VIDEOMODE=8 (960x540 32) windowed, SHADERLEVEL=0 -> hang 204
- VIDEOMODE=9 (1024x768 32) windowed, SHADERLEVEL=0 -> hang 204
- VIDEOMODE=10 (1280x720 32) windowed, SHADERLEVEL=0 -> hang 204
- VIDEOMODE=11 (1280x1024 32) windowed, SHADERLEVEL=0 -> hang 204
- Cross: VIDEOMODE=7, SHADERLEVEL=3 (DX9), VSYNC=1, FSAA=32 -> hang 204
- Fullscreen (WINDOWEDMODE=0) VIDEOMODE=7 + SHADERLEVEL=1 DX7 -> hang 204
- Fullscreen (WINDOWEDMODE=0) VIDEOMODE=7 + SHADERLEVEL=2 DX8 -> hang 204
- Fullscreen (WINDOWEDMODE=0) VIDEOMODE=7 + SHADERLEVEL=3 DX9 -> hang 204
- Cross: VIDEOMODE=7, SHADERLEVEL=1 DX7, VSYNC=1, FSAA=35 -> hang 204
- Cross: VIDEOMODE=0, SHADERLEVEL=1 DX7, VSYNC=1 -> hang 204
- Cross: VIDEOMODE=1, SHADERLEVEL=3 DX9, VSYNC=1 -> hang 204
- Cross: VIDEOMODE=2, SHADERLEVEL=3 DX9, VSYNC=1 -> hang 204
- Cross: VIDEOMODE=5, SHADERLEVEL=1 DX7, FSAA=32 -> hang 204
- Cross: VIDEOMODE=10, SHADERLEVEL=2 DX8, FSAA=33 -> hang 204
- Fullscreen (WINDOWEDMODE=0) VIDEOMODE=9 (1024x768 32) + SHADERLEVEL=2 DX8 -> hang 204
- Cross: VIDEOMODE=9 (1024x768 32), SHADERLEVEL=1 DX7, VSYNC=1, FSAA=32 -> hang 204
- Fullscreen (WINDOWEDMODE=0) VIDEOMODE=10 (1280x720 32) + SHADERLEVEL=1 DX7 + VSYNC=1 -> hang 204
- Fullscreen (WINDOWEDMODE=0) VIDEOMODE=11 (1280x1024 32) + SHADERLEVEL=3 DX9 -> hang 204
- Cross: VIDEOMODE=11 (1280x1024 32), SHADERLEVEL=2 DX8, VSYNC=1, FSAA=35 -> hang 204
- Fullscreen (WINDOWEDMODE=0) VIDEOMODE=1 (800x600 16) + SHADERLEVEL=2 DX8 + FSAA=34 -> hang 204
- Fullscreen (WINDOWEDMODE=0) VIDEOMODE=4 (1280x720 16) + SHADERLEVEL=1 DX7 + FSAA=35 -> hang 204
- Fullscreen (WINDOWEDMODE=0) VIDEOMODE=6 (640x480 32) + SHADERLEVEL=3 DX9 + FSAA=33 -> hang 204
- Fullscreen (WINDOWEDMODE=0) VIDEOMODE=8 (960x540 32) + SHADERLEVEL=1 DX7 + FSAA=35 -> hang 204
- Cross: VIDEOMODE=4 (1280x720 16), SHADERLEVEL=2 DX8, VSYNC=1, FSAA=34 -> hang 204
- Cross: VIDEOMODE=3, SHADERLEVEL=3 DX9, VSYNC=1, FSAA=32 -> hang 204
- Cross: VIDEOMODE=6 (640x480 32), SHADERLEVEL=2 DX8, VSYNC=1 -> hang 204
- Cross: VIDEOMODE=8 (960x540 32), SHADERLEVEL=3 DX9, VSYNC=1 -> hang 204

All 12 videomodes (0-11) tested; shaders 0-3; FSAA off+32-35; VSYNC 0/1; RUNBENCHMARKS 0/1; windowed+fullscreen (all shaders); multiple crosses (DX9/DX8/DX7 + VSYNC/FSAA + different videomodes/fullscreen). Not every full cross-product (12x4x2x5x2x2=1920, impractical at ~3min/case), but all tested single-axis values and representative crosses showed identical hang point (trace 203-204, VidMan/PlayerFile::Restart), no crash/minidump. Some automated nav attempts were NO_TRIGGER flakes (trace stayed 163); manual reruns confirmed hang 204.

**Isolation / debug (parts 3-4):**
- Patched `before_nullguard` exe (earlier tests, same env) hung earlier: trace 198, `DynMan::Restart()` then 1x `driver.cpp 628` only (no CamMan/Render/OnScreen/VidMan/PlayerFile restart). Original exe reached 204 with 2x `driver.cpp 628` then CamMan/Render/OnScreen/VidMan/PlayerFile restart.
- DLL clutter was not the differentiator: original exe + cluttered DLLs also reached 204. Extra DLLs are still risky/unneeded (reference has only binkw32,dsetup,MFC71,mss32,msvcp71,msvcr71,net,net_dedicated); but Net.dll depends on mfc100.dll in this environment.
- Screenshot/OCR evidence (original exe): frozen monitor screen with track name/session visible (`/tmp/gtr2_after_drive.png`), not an interactive prompt; XTest clicks to TOREALTIME/CONTINUE coords produced no trace change.
- gdb (original exe, hung at 204): main thread in `NtWaitForAlertByThreadId`/RtlWaitOnAddress path (or win32u msg wait in other snapshot), thread 4 blocked in `read()` waiting for wineserver socket (`wait_select_reply`), other threads in fsync_wait/NtWait, DXVK threads idle. No crash/minidump.
- `WINEDEBUG=+timestamp,+pid,+tid,+sync` (original exe, hung at 204): one thread looped on `RtlWaitOnAddress addr 017FD904 ... timeout (infinite)` returning `0x101` then waiting again; another waited infinitely on `018AFA68`. Confirms user-space wait/deadlock during restart, not a D3D/render crash.
- Live `strace`/`/proc` (original exe, hung at 204): main thread spinning in futex wake loop (`FUTEX_WAKE` on same addr, no WAIT) / or NtUserPeekMessage+NtYieldExecution loop; a GTR2.exe thread blocked in `read(137, ...)` on `pipe:[...]` (fd137 read / fd138 write, same pipe; wineserver held write end). Wineserver itself remained active (epoll/read/write replies to other threads), indicating GTR2 thread's request is pending server-side (unsatisfied wait/object) rather than wineserver deadlock.
- Windows-stack evidence (gdb + /proc mem scan for GTR2 return sites, 204 hang): anon stack at 0x12afc80+ shows call chain `... 0x63bd64 -> 0x4727fb -> 0x433726 (ret after call 0x4f44d0 at 0x433721 in restart state machine 0x4336f0, state=5) -> 0x4f4617 -> 0x65ca4b -> 0x4c0f41 -> 0x4e6ecd -> 0x59d7fe -> 0x5fd453/0x5fd040 -> 0x4e66e7 -> 0x4ddb3b (ret after call 0x4dd6d0 at 0x4ddb36) -> 0x4dd6d0 ... -> 0x64579c (x2, ret after call 0x645833 at 0x645797 in FPU-control-word/math CRT path; fnstcw/fst loop at 0x645770-0x6457ac)`. This places the blocking/spinning work deep under `0x4dd6d0` reached via `0x4f44d0` from the restart state machine (not after 0x431880 in this run; previous run showed 0x433791 post-0x431880). Both are restart-state-machine paths after PlayerFile::Restart.
- Static RE: `PlayerFile::Restart` (`0x509c00`) is trace-log only; hang is after its return in restart sequence `0x00433630..0x004336e2` (next: `0x545a20` shared-mem reset, then `0x56ac80`, then guarded `0x40dc80/0x567700/0x409040/0x524e70`). State machine `0x4336f0` (state 5) calls `0x4f44d0` at 0x433721 and later `0x431880` at 0x43378c; observed hangs occur inside these restart-path calls. No GTR2 symbols/source/winedbg available for full Windows stack/symbol names.

## Handoff (2026-12-06)

- (1) Sandbox GTR2.exe/.bak SHA256 matches `../isimotor/GTR2Steam/GTR2.exe` (`0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`); no differing common game-content files.
- (2) All single-axis GTR2Config values + 22+ crosses tested/recorded; every confirmed case hangs identically at trace 203-204, no crash/minidump. Full 1920-case cartesian product not executed.
- (3) Screenshots/OCR analyzed: frozen PRACTICE 1 / "CONTINUE TO" monitor, non-responsive clicks, no prompt.
- (4) Hang narrowed to restart path `0x4336f0` state5 -> `0x4f44d0` -> `0x4dd6d0` -> FPU CRT `0x645833/0x6448d7`; main thread `NtUserPeekMessage`/`NtYieldExecution` spin, another GTR2 thread blocked on pending wineserver reply (`read(137)`, wineserver active). Exact owner not symbol-mapped/fixed.
- winedbg: post-hoc `umu-run ... winedbg.exe --command "info proc"` failed/timed out (`Proton: Error: unable to use parent for game drive, path /home`; no winedbg output). Launching GTR2 under winedbg from start (`umu-run ./winedbg.exe ./GTR2.exe +trace=1000`) starts both processes, but non-interactive stdin piping via umu-run/pressure-vessel did not deliver commands/output; interactive terminal run required (see `docs/status-handoff.md`).

## Update 2026-12-05 — DRIVE/cockpit entry fixed; canonical setup

This section supersedes the "hang at 204" conclusions above. The trace stopping at
`plrfile.cpp 3833 Entered PlayerFile::Restart()` on the monitor screen is the normal
idle state waiting for input, not a hang. Two discoveries completed session entry:
the confirmation-popup tick after CONTINUE (above), and the sound-device fix below.

### What finally unblocked getting into a race session (pressing DRIVE)

- **Symptom:** menus and the session monitor loaded normally, but pressing DRIVE
  (red button, monitor/garage page) crashed reproducibly:
  `UserData/Log/Minidump/GTR2_1.1000-20261205-055314-280-284.dmp`,
  `0xC0000005` at `GTR2.exe+0x148FB1` (`0x00548FB1`), `mov eax,[ecx]` with `ecx=0`
  after `mov ecx,[0xb6a2ec]` — the DirectSound endpoint object was null.
- **Root cause:** no usable Windows audio endpoint inside the Proton container.
  `winealsa.drv` enumerates ALSA cards and opens `plughw:N,M`; on this host
  `/dev/snd` PCMs are ACL-denied to uid `isiconv` (`aplay` reports no soundcards /
  "Host is down"), and ALSA `default` is undefined inside steamrt4
  (`Unknown PCM default` in the launch log). DSOUND therefore created no endpoint,
  and GTR2's monitor→realtime transition dereferenced the null object.
- **Fix (prefix registry, with the game stopped):** set
  `HKCU\Software\Wine\Drivers\winealsa.drv` value `ALSAOutputDevices` to the
  `REG_MULTI_SZ` single string `null` (in `.../pfx/pfx/user.reg`:
  `"ALSAOutputDevices"=hex(7):6e,00,75,00,6c,00,6c,00,00,00,00,00`; Wine rewrites
  it as `str(7):"null\0"` on save — same value). `winealsa` then offers the ALSA
  `null` PCM as the DSOUND device. Verified: gdb showed the endpoint global at
  `0xb6a2ec` non-null in-session; DRIVE enters the cockpit with **no new minidump**
  (dump count frozen at 111 since the 05:53 crash), DSOUND mixer threads run, and
  `UserData/vehicledata.spt` grows from ~28 KB at cockpit entry.
- **What did not fix it:** `ALSA_CONFIG_PATH` null-default (still `Unknown PCM
  default` inside pressure-vessel), and hiding `/proc/asound/cards` (untested
  fallback). Do not patch `GTR2.exe` for this; keep the exe original (SHA256 in
  `docs/status-handoff.md`).
- Re-apply/verify at any time with:
  `grep -a ALSAOutputDevices ${TMPDIR:-/tmp}/opencode/gtr2_gpu_probe/pfx/pfx/user.reg`
  and by counting dumps before/after a DRIVE click.

### Canonical launch notes (deltas from the script above)

- `timeout 7200` (2 h) for long sessions; `WINEDEBUG=warn+alsa` only when
  diagnosing sound (noisy ALSA errors are expected even when healthy — the
  `default` open fails, the registry `null` device is what DSOUND uses). Use
  `WINEDEBUG=-all` for routine runs.
- Stop the game between runs by PID: `kill -9 $(pgrep -x GTR2.exe)`. Direct host
  `wineserver -k` fails here (`GLIBC_2.38 not found`); do not rely on it. Avoid
  `pgrep -f` patterns that match your own invoking shell.
- GTR2Config uses the **same** environment (`umu-run ./GTR2Config.exe`, DXVK
  `d3d9=n` path): forcing WineD3D builtin (`d3d9=b`) made it exit silently with
  no window in this setup. Its missing-DLL failure (`DSETUP.dll`, DirectX
  End-User Runtimes June 2010, 32-bit `DSETUP.dll` copied into the sandbox root)
  shows only via `WINEDEBUG=+loaddll,+err`. Its save remains lossy (see the
  mapping table above): back up `Config.ini` first and diff after OK.

### Keyboard controls — verified in-game (Main Menu > CONTROLS > BUTTONS)

Device shown selected: **KEYBOARD** (yellow); JOY1–JOY3 `No Controller Detected`.
Current sandbox profile (PLR codes are DirectInput codes; UI names verified
2026-12-05 against `UserData/Shovas/Shovas.PLR`):

| Tab | Action → Button (current sandbox) |
|---|---|
| DRIVING | Accelerate UP, Brake DOWN, Steer Left LEFT, Steer Right RIGHT, Shift Up G, Shift Down J, Neutral NUM LK, Clutch Q, Pit Speed Limiter L, LCD Mode SPACE |
| ACCESSORIES | Pit Request Position 7, Pit Request Status 8, Pit In Request 9, Menu Select ENTER, Menu Up UP, Menu Down DOWN, Menu Val. Increase RIGHT, Menu Val. Decrease LEFT, Headlights H, Brake Bias (F) `[`, Brake Bias (R) `]` |
| GAME | Toggle Autopilot I, Vehicle Labels TAB, Reset Car E, Instant Replay R, Pause P, Time Acceleration K, Driving View LF SHIFT, Look Left V, Look Right N, Look Behind B, Toggle Mouse Look —, Zero Mouse Look — |
| EXTRA | Reverse Gear —, First Gear F, Second–Seventh Gear —, **Ignition W, Starter S**, Horn —, Handbrake —, Look Up/Down/Roll — |

- **Ignition/Starter:** in the stock reference profile both are **unbound**
  (`(0, 89)`, shown `--`), as are Reverse/2nd–7th gears. Stock session entry
  therefore relies on the game's auto engine-start. The sandbox profile binds
  Ignition=`W` `(0,17)` and Starter=`S` `(0,31)` (plus First Gear=`F` `(0,33)`,
  Shift Up=`G` `(0,34)`, Shift Down=`J` `(0,36)`, arrows for drive) so a stalled
  engine / wrong-gear spawn can be recovered by keyboard; the Controls page
  confirms W/S/F/G/J. Sandbox-only: never edit the reference PLR.
- Stock contrasts (reference `Shovas.PLR`): `Basic Controls="2"` (JOY1 wheel),
  Accelerate `(1,4)`, Brake `(1,3)`, Steer `(1,2)/(1,1)`, Shift Up/Down
  `(1,13)/(1,14)`, `No AI Control="1"`. Sandbox: `Basic Controls="1"`,
  `No AI Control="0"`.
- Input quirks under Proton/Xvfb (verified): give X focus to the **top-level**
  GTR2 window before sending keys; use **≥0.3–0.4 s holds** for toggles/shifts
  (~80 ms taps intermittently miss, e.g. HUD toggle); **Home and PgUp cycle
  camera views** in this Wine key mapping (Driving View is Left Shift, PLR
  `(0,42)`) — do not use them for gears. Letter keys (Q/F/G/J/W/S) and arrows
  deliver as edges; steady XTest holds do **not** sustain analog channels
  (throttle/steering flicker near zero — X server keymap shows held-down, but
  Wine DI does not). **Pulsed keys (~20 Hz press/release) work materially
  better**: pulsed clutch reaches 1.0, pulsed throttle ~0.15–0.2, single
  150 ms shift presses engage gears. SendInput helpers and second `umu-run`
  instances do not help (second instance stalls on the busy prefix).
- Manual shifting requires the agentshare keyboard preset values (sandbox PLR):
  `Shift Mode="0"`, `Auto Clutch="0"` (stock `3`/`1` ignores gear keys). The car
  spawns in **neutral** (gear 0, ~1926 rpm idle): pulse clutch, single
  Shift-Up press → gear 1, release clutch → idle creep drives the car out of
  the box (to 5.7 m/s). Pulsed shift trains overshoot (0→1→2). Verify every
  shift on telemetry before throttling; throttling in the wrong gear stalls
  the engine, and W/S restart attempts did not register (use Return to Garage
  for a fresh engine).
- Telemetry without Windows APIs: the plugin mapping `$rFactorShared$`
  (40960 B, gear int@240, rpm float@244, velocity@152, position@140) is a
  Wine memfd region in the game process — find the 40960-byte `rwxs` region
  in `/proc/<pid>/maps`, confirm vehicle/track strings at +12/+76, read via
  `/proc/<pid>/mem`. Address changes per session: search every run (a
  hardcoded address silently reads stale memory).

### On-track arrow overlays

The large arrow icons seen in the cockpit (e.g. `PIT OUT`) and corner-severity
icons are **direction indicators only** (PLR: `Pit Direction Indicator`,
`Corner Markers`, `Pit Spot Marker`). They appear briefly to show the route or
an approaching corner. They do not prompt for keyboard input and imply nothing
about which gear to use. Ignore them for input automation.

### Evidence status (2026-12-05)

| Requirement | Status | Evidence |
|---|---|---|
| Menu + GTR2Config operation | ✅ | Screenshots, `GTR2_d3d9.log`, Config.ini diffs |
| Track + car load (monitor) | ✅ | Trace Restart chain to `PlayerFile::Restart`, monitor screenshots (Anderstorp GP 2003, Ferrari 360) |
| Cockpit entry via DRIVE | ✅ | Cockpit screenshots, no new minidump, `vehicledata.spt` growing in-session |
| Sustained driving (car movement) | ✅ full lap + pit-in bonus | `gtr2_drive_linux.py` (repo root): garage exit (mouse-steering preload), pit lane, merge, complete lap (~277 s, telemetry lap increment), pit-in to box (pit clipboard + crew service screenshots), Return to Garage to monitor. Evidence in `${TMPDIR:-/tmp}/opencode/gtr2_acceptance/` (`a5_drive_1.png`, `a12_pitlane.png`, `a18_main.png`, `a19_pitin.png`, `a20_garage_menu.png`, `a23_garage.png`; logs `drive_v3_1.log`, `drive_bonus2.log`) |

### Driving the car in the sandbox (verified 2026-12-05)

Driver: `gtr2_drive_linux.py` (repo root). Prerequisites: cockpit (DRIVE from
monitor), PLR preset `Basic Controls="1"`, `Shift Mode="0"`, `Auto Clutch="0"`,
`Mouse Steering="1"`, `Mouse Throttle="1"`, keyboard drive bindings
(Accelerate UP / Brake DOWN / Steer arrows / Shift Up `G` / Shift Down `J` /
First Gear `F` / Clutch `Q` / Ignition `W` / Starter `S`). Run:
`python3 gtr2_drive_linux.py --seconds 1300 [--bonus] --log ${TMPDIR:-/tmp}/drive_log.csv`
(add `--stop-after-merge` for a garage-exit-only test). It reads
`$rFactorShared$` telemetry via `/proc/<pid>/mem`, parses the AIW pit/main
chains (structure after agentshare `trackmap.py`; box exit via nearest
pit-stop waypoint like agentshare), and drives pursuit-style with the input
channels that actually work under Wine/Xvfb:

- **Steering: mouse (positional, reliable).** Pointer x offset from centre
  640 maps linearly to steer (−0.688 at 440 px). Warp absolute each tick.
- **Throttle: left mouse button** (`Mouse Throttle=1`): steady hold ramps
  pedal to 1.0, engine to the 8950 limiter. Duty-pulse at 20 Hz for part throttle.
- **Brake:** keyboard DOWN pulses (~0.2 effective; right mouse button did not register).
- **Clutch:** keyboard `Q` pulses at 20 Hz (channel reaches 1.0).
- **Shifts:** single 150 ms `G`/`J` presses with pulsed clutch, verified on telemetry.
- Keyboard steering/throttle steady holds are **unreliable** under Wine DI
  (flicker ~0.1; autorepeat ramp engages only stochastically) — do not depend on them.

Verified flow (Anderstorp GP `3Anderstorp.AIW`, Ferrari 360): spawn neutral →
steering preload (mouse) → gear 1 → box exit to pit-stop point → merge onto
pit lane (west) → pit lane at ~7 m/s → pit exit merge → main lap (to ~31 m/s,
gear 4; lap complete in ~277 s) → optional `--bonus` pit-in at lapdist ~3340
back into the box (pit clipboard + crew service), ESC → Return to Garage.
Caveats: `--bonus` pit-in stop uses brake+clutch with a speed-reading stop
condition; engine stall restart via W/S did not register (Return to Garage
for a fresh engine); game auto-resets to monitor after a stall timeout.

**Graceful exit (default on):** the driver exits GTR2 via in-game menus when it
finishes or aborts — pause (ESC) → Return to Garage → LEAVE TRACK → confirm
tick (660,300) → EXIT → confirm tick — and verifies the process is gone
(`--no-exit-game` opts out). The launch script's `timeout 7200` is only a
safety net; manual menu-exit coordinates were verified live 2026-12-05.

## Converted-car sandbox exe guards + pilot notes (2026-12-06)

Sandbox-only `GTR2.exe` patches (never repo code; backup
`GTR2.exe.bak-20261206-pilot29` predates the latest guards). Method:
find zero/`0xCC` padding runs in `.text` excluding already-used cave
ranges, verify original bytes at the site, jmp to a cave, jump back
to the next original instruction. Shared pointer validator stub at
`0x66af68` (input `eax` → validated value or substitute scratch;
**current version is VAL v4** — stack-buffer `VirtualQuery` +
`Protect & 0xCC` writable check, see the VAL v4 paragraph below;
historical v1 checked nonzero/4-aligned/`< 0x40000000`, v3 range
`[0x10000, 0x20000000)`).
Zero/substitute buffers are verified writable padding/scratch
(v3 used 16 B at `0x66af4d`; v4 substitutes the caller's stack
buffer area). Sandbox exe md5 (pilot168 pause state):
`64a778114ac5032f…`; restore point `GTR2.exe.bak-20261206-pilot161pre`.

| Site | Condition | Fallback |
|---|---|---|
| `0x5d50c0` (pre-existing) | null object in setter path | skip call |
| `0x51d61d` monitor slot loop | slot first field null | skip entry |
| `0x5a0600` vec helper | null `this` | `ret $4` |
| `0x405610` vec3-subtract | arg `< 0x10000` (incl. `edi+4` with `edi=0`) | zero out-vec |
| `0x591055` caller of `0x402c90` | return null | `edi := ebx` (arg1 vec) — superseded at the store site by scratch-object cache (next row) |
| `0x591061` cache store `[veh+0x4444]` | stores the substituted vec pointer (poisons later `0x585c10` consumers) | store zeroed scratch object `0x6fc400` instead |
| `0x42a55d` | `[vehicle+0x4ee0]` invalid | `fldz` |
| `0x58a477` (in `0x58a460`), `0x5359e6`, `0x58a7bd`, `0x55b705` | sub-object `+0x110/+0x114` float-bits/invalid | zero-buffer pointer via validator |
| `0x5097f3` | `edi=0` compare | treat as equal |
| `0x450281` | `[mgr+0xc8]=0` | zero-object substitute pointer |
| `0x450424` | `ecx` garbage | sanitize `ecx` via validator |
| `0x45045c` | `ecx` invalid at `flds` | `fldz` (does not repair `ecx` downstream) |
| `0x45041b` | `[ebx+0x110]` garbage (cave bytes via substitute object) | validate `ecx` before `fdivs` |
| `0x45046d` | `ecx=0` at `flds` despite upstream guards | site guard: validate `ecx` |
| `0x58a7cd` | shared tail entered from `0x58a783` (`jle`), bypassing load guards | site guard: validate `eax` |
| `0x55b711` | `ecx=eax=0` despite load guards at `0x55b705` | site guard: validate both |
| `0x402196` + `0x4021a4` | inner `+0x110` list walk cycles (self-referencing object) | global counter (`0x6fbff0`, cap `0x10000`) → exit inner loop |
| `0x62c198` (in-place) | loop head count `[ecx+0x240]` garbage | `cmp $0x10000,%esi; jae` (same 12 bytes, no cave) |
| `0x62c260` (in-place) | loop tail count `edx` vs garbage `[ecx+0x240]` (back-edge skips head check) | `cmp $1,%edx` (same 6 bytes) |
| `0x62c221` | wild index `[entry+0x30]` into array at `[ecx+0x22c]` | cave: `and $0xffff,%eax` clamp |
| `0x62c22a` | garbage pointer value used as `fsubrl` base | VAL call in cave `0x5dcf8d` (push/pop `%ecx` around VAL since v4 — `VirtualQuery` clobbers caller-saved regs) |
| `0x62c25d` (`fstpl`) | store to unmapped heap hole / RX `.text` substitute / stack-range dest | VAL v4 call + stack-range (`0x12…`) top-byte reject in cave at `0x557b1e` (31 B: `addl $0x58,-0x8(%ebp); push %ecx/%edx; call VAL; pop %edx/%ecx; cmpb $0x12,3(%eax); jne store; mov $0x6fbff0,%eax; store: fstpl (%eax); jmp 0x62c25f`) |
| `0x458080` (binary patch) | `edi` callee-saved register corrupted by `0x447c00` (rep movsd + `mov edi,[ebx+0x1864]` → `edi`=0 or float bits) | `push edi` / `call 0x447c00` / `pop edi` around the call — replaces 5-byte `call` with 15-byte sequence at `0x458080-0x45808e`. Backup: `GTR2.exe.bak-pilot172-edi-preserve`. |

VAL v4 (shared validator, in-place at `0x66af68`, 32 B of the
33 B slot before cave `0x66af89`): stack-buffer `VirtualQuery`
(28 B MBI in the caller's frame) + `Protect & 0xCC` writable-bit
check; substitute = caller's own stack scratch (`%esp` in VAL
frame). Supersedes v3 (range checks only — passed read-only
`.rdata` pointers like `0x66b085` now faulting at `fstpl`, and
Wine `VirtualQuery(0,…)` returns nonzero so a return-value probe
alone is insufficient). **v4 clobbers `ecx`/`edx`** (callee
`VirtualQuery`): every calling cave must save/restore them
(site cave `0x557b1e` and cave `0x5dcf8d` do; other known VAL
callers — `0x48d811`, `0x4d18bb`, `0x522662`, `0x536c71`,
`0x54a758` caves — were audited pilots 144–161 and do not rely
on `ecx/edx` preservation). Lessons retained: save pointer on
stack across `VirtualQuery`; its MBI buffer must not share the
loop-counter dword `0x6fbff0` (v4 uses a stack buffer instead).
Cave space is exhausted (no free ≥28 B runs; ≥20 B runs none
either — verified pilots 144–161); remaining guards are in-place
operand patches or slot reuse. Current state (pilot174–175):
**BREAKTHROUGH** — `0x458080` binary patch (`push edi`/`pop edi` around
`call 0x447c00`) fixes the crash at `0x458085` (edi preservation).
Converted BMW 320si accepted by GTR2: `Game::Restart()` → `DynMan::Restart()`
→ `driver.cpp` Race Ability/CorneringAdd values updating each frame.
Minidump at `0x458087` with `edi=0x3f547ae1` (float bit pattern from
`[object+0x1864]`, not 0) — `edi` preserved but contains bad data from
arr244 Inf/NaN propagation. Game continues running despite minidump.
`hdvehicle.cpp:3509` "Vehicle has zero or negative inertia in at least one
direction" — arr244 element tails `+0x38..+0x57` contain `+Inf`/NaN
(stock finite). See `docs/format-findings.md` §15 Addenda 25–26 and
`docs/status-handoff.md` (2026-12-07).

Shared-tail warning: guard the common tail, not only load sites
(`jle` at `0x58a783` jumps straight to `0x58a7cd`); scan
rel8/rel32/jcc32 targets into a block before guarding. Counter
placement warning: loop-head `[esp+0x30]` in the `0x402100`
function is the *return address* (entry arg push is callee-cleaned)
— a stack counter there crashes with `EIP=0x1`; all frame locals
are per-iteration temps, hence the global counter in `.data`
padding. Cave space is exhausted; reuse/extend existing cave slots
in place (verify following padding first). Current state
(pilot65): monitor load passes the capped walk, then spins ~99%
CPU in the `0x440xxx` setup function calling `0x43cb90` (no dump,
trace frozen at `PlayerFile::Restart`).

Bugs found in guards themselves (check displacements/opcodes after
writing): rel8 patch overwrote a `jne` opcode in the validator
(fault at stub+11); `fstps` (`d9 5c`) vs `flds` (`d9 44`) mixup
invalidated pilot52; caves placed at `.text` start (`0x401000`) are
zero padding — verify against a backup before reuse.

Pilot pitfalls (converted BMW, bypassed `.cas`): click sequences can
desync onto the SUMMARY screen — CONTINUE (733,515 canvas) sometimes
needs a second click; wait for `PlayerFile::Restart` in `trace.txt`
before DRIVE (759,554), click DRIVE twice (first may only focus).
Crash dialogs appear ~30–60 s after the click (dump writing);
screenshot early shows a clean monitor — always check
`UserData/Log/Minidump/` and the crash-window list before concluding.
Minidump analysis: fault VA from ExceptionStream; registers at
CONTEXT+156 (`edi,esi,ebx,edx,ecx,eax,ebp,eip`, then SegCs/EFlags/Esp
— `esp` is the 11th dword); thread stacks come from the Memory64
list (stream 9 ranges), not ThreadList RVAs. **Scan dumps before
deleting them** (pilot55 lost its stack this way); delete after
reading — dumps are ~500 MB and `/home` is ~97% full. Kill by exact
PID (`kill -9 $(pgrep -x GTR2.exe)`); never pattern-kill.
Setup also logs `tire_manager 1172: Non-existent tire brand ""` x4
for the converted car (uninvestigated). Evidence screenshots:
`${TMPDIR:-/tmp}/gtr2_acceptance/pilot{28b,32,33,34,35,36b,37,38,39,40,41,42,43,44,45,46b,47b,48,49,50b,51,52,53,54,54b,54c,55}_*.png`;
fault-by-fault RE detail in `docs/format-findings.md` §15 Addenda 10–13.
