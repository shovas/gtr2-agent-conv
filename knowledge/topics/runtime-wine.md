# Runtime under Wine

## Current canonical setup (2026-12-18; start here)

- **Canonical runbook:** `docs/gtr2-wine-runtime-quickstart.md` — standalone
  Wine 11.22 modern-WoW64 + Vulkan + DXVK v3.2, full-copy sandbox/overlay,
  prefix safety registry, PE direct-vs-transitive DLL truth/hashes, `DSETUP.dll`
  vs stock `dsetup.dll` case-collision hazard, current-vs-historical GTR2Config
  evidence boundary, exact GTR2Config/GTR2 env/Xvfb/overrides/cleanup commands,
  probe scope/window-size facts, `/tmp/opencode` 0700/disposable limits,
  dynamic GPU/driver recording, troubleshooting.
- **Read-only helper/manifest:** `python3 tools/gtr2_wine_env.py --check`
  (`--json`, `--print-env`, `--list-required`, `--dry-run`, fail-closed
  `--expected-manifest` accepting the archived `gtr2-wine-environment-manifest-v1`
  schema; never launches games/Wine/Xvfb) and
  `../gtr2-project-archive/runtime-evidence/wine-environment-20261218/environment_manifest.json`.
  Any symlink in the canonical sandbox or overlay FAILS; `runtime_sandbox.py`
  materializes root `Config.ini` and the whole `UserData` tree real (recursive
  assertion).
- **Verified 2026-12-18 read-only audit:** Wine `11.22` binary sha `5acd...`,
  wineserver sha `4b33...`, source sha `f172e9...`; prefix safety registry
  AeDebug no-op both hives/WineDbg AutoDebugger=0/ShowCrashDialog=0/
  ALSAOutputDevices=null, no `Graphics=x11`, no prefix `mfc100`, prefix builtin
  d3d9 differs from game-dir DXVK v3.2 `6db168...`; stock EXEs match sandbox
  unpatched (`GTR2.exe 0d355d...`, `GTR2Config.exe 9f1846...`); `GTR2Config`
  directly imports binkw32/d3d9/DSETUP/COMCTL (no direct d3dx9/mfc100),
  `GTR2` directly imports d3dx9_41/d3d9/binkw32/mss32/Net; overlay `d3dx9_31`
  present (old list omission corrected); uppercase `DSETUP.dll` 95,576 B
  `2a61...` coexists with stock lowercase `dsetup.dll` 35,328 B `0fdf...`;
  sandbox full copy 0 symlinks; `/tmp/opencode` dirs `0700` owner-only;
  drive-independent dynamic GPU record `GTX 1060 6GB, 580.196.11` (do not
  hard-code old patch number). GTR2Config current standalone probe verified
  dialog render only; old save/cancel/VRAM-gate notes are historical 11.21/
  no-hardware evidence. No runtime/acceptance budget spent; Wine runtime is
  not native Windows validation.

## Standalone Wine 11.22 runtime restored (verified 2026-12-16)

A user-local modern-WoW64 + Vulkan Wine 11.22 build (`~/wine-11.22-vulkan`) was
built without root/system changes (`docs/wine-runtime-bootstrap.md`, pinned
source SHA-256 and dependency prefix `~/wine-deps`). `wine_runtime_probe.py`
passed all **15/15** layered stages on a fresh prefix: 32/64-bit PE, GDI/X11
screenshot, Vulkan 1.4 instance + logical device on GTX 1060 (2 physical
devices), built-in and native DXVK D3D9 (32+64, present HRESULT 0), D3DX9,
DirectSound8 with ALSA null sink, DirectInput8, cross-process shared memory,
CreateProcess debug events/ReadProcessMemory, `GTR2Config.exe` dialog (4,083
colors), and GTR2 client menu screenshot (51,540 colors). Manual stock control:
stock Ferrari 360 Modena + Anderstorp `FREE PRACTICE -> CONTINUE -> confirm ->
monitor -> DRIVE` reached `Game::Restart`/`VehGraphics::Init`/`PlayerFile::Restart`,
rendered monitor and cockpit via DXVK/Vulkan, and exposed the 40,960-byte
telemetry map (`Ferrari 360 Modena`, gear 0). Evidence:
`../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/` (probe
JSONs, summary, screenshots, DXVK log, trace). **Stage 16 fixed/verified:** the
earlier null input result was a PLR DIK-to-X-keycode bug in the driver (DIK codes
must be mapped DIK+8), plus focusing the render child instead of the top-level GTR2
window, plus scratch PLR `Mouse Steering/Throttle/Brakes=0`. After fixing all
three, a 25 s automated run shifted 0->1, steered to -0.98 and moved 113.87 m along
pit lane at max 7.73 m/s with valid telemetry (`stock_stage16_drive_success_20261216.*`).
**Converted-content matrix 2026-12-16 (Wine runtime, not native Windows):**
cell 1 (stock Ferrari 360 + converted GSC Velopark track) rebuilt a valid
engine HAT (`48,241/63,713/29,757`, `validate_hat` clean) and entered/drove
(gear 0->1, ~165 m, max 8.13 m/s, 0 minidumps) but the 3D frame was black
(closed telemetry-only; residual card N35; discriminators 3/4 in
`knowledge/topics/gtr2-runtime-re.md`). Cell 2 (converted Race07 BMW 320si on
stock Anderstorp) entered the session (`PlayerFile::Restart`, BMW CAS loaded),
reported telemetry name `BMW 320si E90 2008`, shifted gear 0->1, moved 22.77 m
(path 25.33 m) at max 6.85 m/s, 0 minidumps, and rendered the cockpit normally
(43,677 colors, 97.4% non-black; stock control 52,731/99.4%). Trace had only
non-fatal `ExtDriver-ShiftR_M.lma`/GMT-EFX diff warnings; no FootController or
global-material error. `GTR2.exe` SHA-256
`0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f` equals the
stock reference, so the historical `0x458080` binary patch was not used/needed
on this path. Cell 2 outcome (review a): converted-car assets render fine;
the black frame is converted-track-specific. Evidence:
`../gtr2-project-archive/runtime-evidence/converted-bmw-anderstorp-20261216/`
and `.../converted-velopark-20261216/`. **Cell 3 / N35 resolved 2026-12-16:**
skybox-hierarchy-normalized Velopark variant (stock GTR2 `skyboxi`
day/night/... block + `MASFile=skies_north.gtr`) + converted Race07 BMW 320si
entered/drove and rendered cockpit/world/sky normally (**97.4% non-black /
22,405 colors**, mean 64.48 vs v4 black 28.6%/11,903/25.38; telemetry name
`BMW 320si E90 2008`, gear 0->1, 17.18 m displacement, max 2.73 m/s, 0
minidumps; HAT valid `48,241/63,713/29,757`). Root cause was the GSC/rFactor
`skyboxi Render=False -> CLOUDS -> Sky` hierarchy; permanent fix
`track_to_gtr2._normalize_track_skybox` (v5 regen `skybox_normalization` fired,
TRK byte-identical to runtime variant, other files = v4). Evidence:
`../gtr2-project-archive/runtime-evidence/converted-bmw-velopark-skybox-cell3-20261216/`.
Pit-spot warning `No pit-spot assigned` reproduced on Velopark cell 3 (absent
cell 2 Anderstorp); review offline diff narrowed it to source-side
Velopark AIW/GDB schema (converted PITS byte-identical to GSC source; source
lacks `TeamIndex=51` present 34/34 stock GTR2 AIW PITS and lacks
`PitOrder`/`NumberSharingPit`, 32/34 stock). Converter fix (review):
`track_to_gtr2._normalize_aiw_pit_sentinel()` appends stock-shaped
`TeamIndex=51` (last-team PitPos/PitOri + 3x zero Gar/Scr placeholders
matching 34/34 stock shape; record-only diff; idempotent; loose+archive AIW
call sites; `report["aiw_pit_sentinel"]`). Velopark regen in new scratch dir
confirmed sentinel fired once (`TeamIndex=51` count 1, AIW sha256
`1ee1b9fd...`, skybox normalization retained; scratch deleted). GDB
`PitOrder`/`NumberSharingPit` deferred separate variable. Full-lap attempts
on the cell-3 combo loaded/rendered and shifted gear but did not reach
`LAP COMPLETE`: cell4 stalled at final pit-exit turn, cell4b exited pit at
t=143.6 then stopped at main wp146 (123,-279) after 3 unstick cycles; level 7
and pit-in runtime remain open. review sentinel-only attempt 1:
AIW `TeamIndex=51` count 1 (sha `1ee1b9fd...`), GDB unchanged (no
PitOrder/NumberSharingPit), session loaded (0 minidumps, 97.4% non-black) but
trace still 1 `No pit-spot assigned` -> fallback triggered; next single
variable is GDB `PitOrder`/`NumberSharingPit` alone; evidence
`runtime-evidence/velopark-pit-sentinel-cell5-20261216/`. Pit-in attempt 2
(GDB PitOrder+NumberSharingPit paired synthesis prototype derived from AIW
regular TeamIndex 0..16, stock parity 32/34 paired/32/32 co-occur/Vehicles=2)
also failed: session loaded (0 minidumps, 97.4% non-black) but trace still 1
`No pit-spot assigned`; per review config synthesis stopped and
prototype intentionally reverted/not shipped; next debugger breakpoint on
0x403620 assignment; evidence `runtime-evidence/velopark-pit-order-cell6-20261216/`.
Evidence
`runtime-evidence/velopark-full-lap-attempts-20261216/` and
`runtime-evidence/velopark-pit-offline-diff-20261216/`. This is This is
Wine runtime validation, not native-Windows validation.

> **2026-12-16 platform reassessment:** Wine is a valid user-mode runtime and
> reverse-engineering platform; no N17/N18 task is currently classified as
> genuinely requiring native Windows (`docs/windows-dependency-classification.md`).
> Historical Wine/Proton runs completed laps on this host. The later
> UMU-Proton+steamrt4 GDI fault is configuration-specific; source/binary
> inspection does not support the earlier claim that `create_device_manager()`
> fails an access-mask/SD check (`docs/runtime-fault-debugging.md` correction),
> and a fresh `+server` trace showed `MountMgr` failing driver creation
> `c0000022` with `win32u` faulting at `+0x18`/`+0x36e` without that request.
> A standalone, Vulkan-enabled modern-WoW64 Wine 11.22 build and layered
> capability probes are the new test architecture (`docs/wine-runtime-bootstrap.md`,
> `wine_runtime_probe.py`). The old host Wine 11.21 build was fault-free but
> compiled without Vulkan; its failure does not reject all Wine builds.

## Historical runtime method (UMU-Proton + DXVK + Vulkan; superseded by standalone Wine 11.22)

This stack HAS produced a working GTR2 client (menus, cockpit, laps) and
Vulkan device creation on this host. Do not conclude "no Vulkan" from the
plain host wine binary - that build lacks Vulkan, but this one works.

- Runtime: `UMU-Proton-11.0-2e-x86_64` via `umu-run` (umu 1.4.0, steamrt4).
- Graphics: DXVK x86 `d3d9.dll` (and native `d3dx9_*`) copied into the game
  directory; WineD3D overrides: `d3d9=n;d3dx9_31=n;d3dx9_41=n;d3dx9_42=n;
  d3dx9_43=n;mfc42=n,b`.
- Vulkan ICD: `VK_ICD_FILENAMES=${TMPDIR:-/tmp}/opencode/nvidia_icd.i686.json:
  /usr/share/vulkan/icd.d/nvidia_icd.x86_64.json` plus
  `LD_LIBRARY_PATH=${TMPDIR:-/tmp}/opencode/nvidia-580.196.07-extract/32`.
- Display: Xvfb `:79` (1280x1024x24); `DISPLAY=:79`.
- Prefix/env: `WINEPREFIX=${TMPDIR:-/tmp}/opencode/umu-gtr2/prefix`,
  `GAMEID=gtr2-smoke`, `PROTONPATH=.../UMU-Proton-11.0-2e-x86_64`,
  `UMU_RUNTIME_UPDATE=0`, the `XDG_*`/`UMU_FOLDERS_PATH` vars, and
  `PRESSURE_VESSEL_FILESYSTEMS_RO=/sb4tbusb`.
- Guards: `ulimit -u 400`, `nice -n 5 ionice -c 2 -n 6`; the prefix's
  `AeDebug Debugger` is a no-op (see `docs/resource-limits.md`).

Evidence that Vulkan works in this stack (`${TMPDIR:-/tmp}/opencode/
gtr2_proton_dxvk32_debug/GTR2_d3d9.log`):

```
info:  Vulkan: Found vkGetInstanceProcAddr in winevulkan.dll @ 0x7906c2b0
info:  Found device: NVIDIA GeForce GTX 1060 (NVIDIA 580.196.7)
GTR2Config_d3d9.log: info:  Creating device:
```

What is still broken is NOT Vulkan: the wineserver denies `\Device` creation
(`check_object_access`), so `win32u` never loads `winex11`, the GDI shared
handle table stays null and 64-bit gdi32 faults at `null+0x36E`
(`docs/runtime-fault-debugging.md`).

Full recipe and UI details: `docs/gtr2-runtime-setup.md`.

- **Client startup fixed**: `VIDEOMODE=0`. Root cause: index `0x6FCD44`, written
  from the VIDEOMODE config key, was dereferenced unchecked at `0x59D46C` in
  `TvOverlayMan::CreateOverlays`. Re-check Config.ini — dialogs can rewrite it.
- Setup: Wine 11.21, fresh prefix, `mfc100.dll`, registry `Graphics=x11`,
  **persistent** Xvfb (`xvfb-run` unreliable), Mesa llvmpipe.
- `GTR2Dedicated.exe`: full session; consumes converted TRK/AIW; **never** opens
  track `.gtr` archives, even for stock content.
- `GTR2.exe`: starts with a D3D context but the in-game `CUBERealtime` UI is
  blank; Win32 dialogs render correctly. No session entry achieved. Native
  Windows or a Vulkan-capable Wine build is the unblock.
- Complete recipe: `docs/wine-runtime-guide.md`; helpers `tools/ui_probe.cpp`
  and `tools/ui_click_id.cpp`; acceptance via
  `runtime_sandbox.acceptance_report()` / `conversion_status.py --runtime-results`.

To-do: a local 32-bit-loader workaround exists (extract `libc6-i386` into
`/tmp`, `patchelf` Proton8's 32-bit `wine` interpreter). It gets Wine 8 running
but GTR2 still fails on DLL imports; see `docs/wine-runtime-guide.md`.

- **External working stack (read-only reference, 2026-11-28):**
  `../tiw-agent-linux-folder/linux/` documents GTR2 2D+VR running on a
  *different* rig with GE-Proton 11, DXVK and **native MS d3dx9** (builtin
  Wine stubs crash GTR2), plus a reproducible prefix builder. Not reproduced
  here (glibc 2.34, no 32-bit loader, Wine 11.21 without Vulkan) and not
  evidence for acceptance of converted content. See `docs/wine-runtime-guide.md`
  and the full inventory/negative in `topics/external-linux-runtime-notes.md`.

- **GTR2Config.exe standalone (2026-12-02, scratch Wine 11.21, Xvfb :79, no-hardware):** save via OK persisted tested settings (`VSYNC 1→0`, `WINDOWEDMODE 0→1`, `SHADERLEVEL 0→3` with combobox sel 1) with `exit=0`; Cancel left config unchanged but `exit=255`; no leftover processes. Dialog proc identified at `0x406090` (CreateDialogParamA); winedbg --gdb captured WM_COMMAND 0x111 for VSYNC/IDOK. Cancel exit 255 explained: dialog returns `[0x526638]`, IDCANCEL sets `0xFFFFFFFF`. GTR2Config rewrote `VIDEORAM/VIDEODRIVER/VIDEOMODE` to `0/0/2` on save. FSAA combobox 1202 `cnt=0` not interactable; AA button 1188 no observed Config.ini diff because 1188->`0x404760` only populates/enables 1202 when capable; FSAA config `FSAA=%d` at object+`0x100`. `winegcc` baked-in include-path failure worked around with `-nostdinc` + `~/wine/include/...`; Resolution 1013 helper persisted `VIDEOMODE 2->0`. See `docs/runtime-validation.md`.

- **2026-12-03 GTR2 GPU acceptance progress (scratch sandbox, NVIDIA GTX 1060 6GB, 580.196.07, Xvfb :79, UMU-Proton-11.0-2e+steamrt4, DXVK v3.2 x32 d3d9.dll native, i686 ICD, `PV_FS_RO=/sb4tbusb`):** DXVK smoke/init verified. `+skipoptions` normally returns 1 from `F_Options_Setup_UIGameLoop` when `DAT_002ea58c==0`, causing `M_Game_Setup` to bail; but `DAT_002ea58c` defaults to 1 in .data, so first skipoptions call returns 0 and should proceed to race load. Restoring the original jne at VA `0x4f33c8` (we had NOPed it) let trace progress through Game/Setup/Init/Restart and vehicle CAS loads to `PlayerFile::Restart`, where it currently spins (98% CPU, EIP progressing, DXVK log init-only 14707 B, no new minidump). Sandbox diagnostic guards applied: Sector penalty skip `0x56acd9`, `M_PenaltyEntry_GetPenaltyDriverIndex` ret0 `0x432070`, CameraMan null-null guard `0x410e8a` (`mov eax,[eax+34]` path when both camera managers null), Animation2 null-this `ret 4` `0x576510`/`0x576550`. **No in-game acceptance yet.**

- **2026-12-05 (UMU-Proton+DXVK sandbox): DRIVE/cockpit entry solved.** Pressing
  DRIVE crashed at `GTR2.exe+0x148FB1` (`mov eax,[ecx]`, `ecx=0` from sound
  endpoint global `0xb6a2ec`): `winealsa` had no usable endpoint (container ALSA
  `default` undefined in steamrt4; `/dev/snd` ACL-denied to the user). Fix:
  prefix registry `HKCU\Software\Wine\Drivers\winealsa.drv`
  `ALSAOutputDevices`=`REG_MULTI_SZ "null"` (game stopped). Cockpit entry then
  works with no new minidump; `vehicledata.spt` grows in-session. Monitor trace
  stopping at `PlayerFile::Restart()` is idle, not a hang. Keyboard profile
  (sandbox): arrows drive, `G`/`J` shift, `F` first, `Q` clutch, `W` ignition,
  `S` starter (stock ignition/starter unbound); Home/PgUp cycle cameras under
  this Wine mapping. Canonical recipe + evidence status:
  `docs/gtr2-runtime-setup.md` (2026-12-05 update).
- **2026-12-05 (later): short driving session achieved.** With
  `Shift Mode="0"`, `Auto Clutch="0"`, pulsed clutch (`Q` 20 Hz) + single
  Shift-Up press → gear 1 (telemetry-verified via `$rFactorShared$` read
  through `/proc/<pid>/mem`); idle creep drove the car 13.4 m out of the box
  to the pit apron at 5.73 m/s (×2). XTest steady holds do not sustain analog
  channels (pulses do, partially: clutch→1.0, throttle→~0.2, steering→~0);
  W/S engine restart did not register. See setup doc evidence table.

- **2026-12-05 (later): full lap + pit-in bonus driven.** `gtr2_drive_linux.py`:
  mouse steering (positional warp, linear to ±1.0) + mouse left-button throttle
  (steady hold = full pedal) are reliable under Wine/Xvfb; keyboard analog
  (steer/throttle steady holds) flickers ~0.1, pulses give partial pedal
  (clutch reaches 1.0), single-press shifts reliable with
  `Shift Mode="0"`/`Auto Clutch="0"`. Verified: garage exit -> pit lane ->
  merge -> complete lap (~277 s, telemetry lap increment) -> pit-in to box
  (pit clipboard/crew) -> Return to Garage. See `docs/gtr2-runtime-setup.md`.

## GDI fault chain under UMU-Proton (2026-12-12/13; cause rechecked 2026-12-16)

Symptom: thousands of `Unhandled page fault ... 000000000000036E` lines and a
winedbg/conhost storm on every launch (see `docs/resource-limits.md`).

**Scope/correction (2026-12-16):** this is the preserved UMU-Proton+steamrt4
configuration, not a general Wine failure. The earlier `create_device_manager()`
access-mask/SD explanation is an unverified hypothesis: both upstream and
UMU-Proton source allocate the manager with `sd=NULL`, and the unstripped
wineserver disassembly matches (`alloc_object` zeroes offsets 0x20/0x28;
`check_object_access` returns TRUE on NULL SD); a fresh `+server` trace showed no
`create_device_manager` request while `MountMgr` driver creation failed
`c0000022` and `win32u` faulted at `+0x18`/`+0x36e`. Treat the listed chain as
historical observations; exact denial point remains open.

Historical decoded chain (evidence in `docs/current-mission.md` WS1 and
`docs/negative-results-index.md` §6):

1. `create_device_manager() = ACCESS_DENIED` in the wineserver (from a
   `WINEDEBUG=+server` trace); MountMgr/winebus/nsi then fail with `c0000022`.
2. `win32u` never loads `winex11` (0 mentions in a `+module` log; no x11drv
   output at all), so `[PEB+0xF8]` (GdiSharedHandleTable) stays 0
   (host Wine has `0xd50000` here).
3. 64-bit `gdi32.GetStockObject` dereferences the null table and faults at
   `null+0x36E`.

Wineserver disassembly (2026-12-13, unstripped binary): `req_create_device_manager`
just allocates the object and calls `alloc_handle(current->process, obj, access,
handle)`. `alloc_handle` reads the object's security descriptor (vtable `+0x50`), masks
the access (`0xf3ffffff`) and calls `check_object_access(obj, token=NULL, &access)`;
on failure it sets `global_error = 0xc0000022` and returns 0. A `+token` trace shows the
process token's user SID is normal (`S-1-5-21-3987300898-2457619554-1022-1000`, the
`isiconv` user), so the denial is an **access-mask/security-descriptor mismatch inside
Wine's object code**, not a broken token.

Ruled out with measurements: prefix corruption (fresh prefix faults too), X
access (DISPLAY and the X79 socket are visible inside the container), user
namespace mismatch, `/dev/shm` restrictions, seccomp filters, uid mismatch,
and a failing syscall (strace shows no EPERM for the object creation).
Alternatives: GE-Proton 11-15 fails in its 32-bit loader path; host Wine 11.21
is fault-free but that host build lacks Vulkan. Note that Vulkan itself DOES work
under UMU-Proton + DXVK here: `GTR2_d3d9.log` records `Found device: NVIDIA GeForce
GTX 1060` and `GTR2Config_d3d9.log` `Creating device:` - the `null+0x36E` fault is
independent of Vulkan. Host-Wine attempt 2 (2026-12-13):
GTR2.exe starts the GTR2Config configurator (small windows at 615,602 rendering
blank white under wined3d/llvmpipe) and never reaches the menu. Hand-editing
Config.ini is not a workaround - its gMa header carries a content hash, so a hand
edit makes GTR2 re-run the configurator. Next: copy a known-good Config.ini/UserData
from a working prefix, or make the configurator render (needs a Vulkan-enabled Wine).

Sources: `docs/gtr2-wine-runtime-quickstart.md`, `tools/gtr2_wine_env.py`, `runtime_sandbox.py`, `docs/wine-runtime-bootstrap.md`, historical `docs/runtime-validation.md`, `docs/wine-runtime-guide.md`, `docs/gtr2-runtime-setup.md`, `docs/runtime-acceptance-plan.md`.

## Playability Phase 0 forensic audit (2026-12-18, guidance 2026-12-17)

Read-only audit before Phase 1 runtime attempts (0 attempts spent; evidence
`../gtr2-project-archive/runtime-evidence/playability-forensic-20261217/`):

- **Cell4b Velopark stop was controller deadlock, not a wall.** Stop
  `(123.05,-278.49)` maps to main wp146 `(120.12,-275.43)` lateral `-3.43 m`
  within right width `5.1 m`, on-track/rumble, aligned with local tangent.
  All 242 TRK-collidable GMTs scanned: only smooth `ROAD22`/`RMBL01`/`GRASS12`
  within 8 m (y-spans <=0.34 m); nearest wall 13.66 m; HAT valid and terrain
  flat (heights ~1.90-2.02 m wp140-150). At stop the current controller
  computes lookahead 8.34 m -> target `(130.84,-274.01)` -> heading error
  `-24.8 deg` -> `cmd=-0.99`; `gtr2_drive_linux.py:578-582` then forces
  `throttle=0.0` and `clutch>=0.5` when `|cmd|>0.5`, so a stationary car can
  never reduce heading error and deadlocks (logged cmd -1.00/thr 0/clutch 1;
  3 UNSTICK reversals return to same pose). Pursuit/duty/shift logic has no
  diff hunks since `d208dad`; failure is a controller robustness bug exposed
  by running wide (lat -2.77 to -3.43 m), not proof Velopark geometry is broken.
- **Cell4 post-112 s runaway telemetry is a telemetry-map artifact.**
  `Telem.__init__` (`gtr2_drive_linux.py:12-35`) caches one 40960-byte map
  base; `read()` (`36-45`) preads it with no identity/revalidation or bounds
  checks. Cell4 base `0x7190000` (cell4b `0x7990000`) shows speed 6.8 -> 27 ->
  45 -> >200 m/s with frozen/drifting position, pinned rpm, wild yaw. E1
  must validate/re-resolve telemetry mapping and abort/classify on divergence.
- **AI-control attempt3 blocked by PLR `No AI Control="1"`** (current PLR
  line 47; `Allow AI Control="1"` line 510 is multiplayer-only). Toggle
  binding `(0,23)` DIK 23=I -> X keycode 31 is correct, but
  `gtr2_x11_nav.send_key` taps only 0.05 s vs docs' >=0.3-0.4 s hold. E2
  retests in a scratch PLR copy with `No AI Control="0"` and verified hold.
- **Profile drift and archived-PLR correction:** current sandbox PLR has
  `Basic Controls=2`, `No AI Control=1` (mouse/shift fields match documented
  preset `Shift Mode=0`/`Auto Clutch=0`/`Mouse Steering=1`/`Mouse Throttle=1`,
  keyboard G/J/F/Q/W/S bindings). Archived
  `runtime-evidence/configs/gtr2_full_sandbox/.../Shovas.PLR` is the stock
  reference (Magny-Cours/Lister, `Basic Controls=2`, `Shift Mode=3`,
  `Auto Clutch=1`, mouse 0/0), not the Dec-05 successful driving preset
  (`Basic Controls=1`, `No AI Control=0`, mouse 1/1); no preserved copy of
  that preset was found. E1 reconstructs a fresh scratch PLR from documented
  values.
- **Historical asset availability:** sandbox Anderstorp (24/24) and
  Hockenheim (40/40) files are sha256-identical to
  `../isimotor/GTR2Steam` stock (Hockenheim is stock GTR2, not converted GTL).
  Converted GTL NTHockenheim `/tmp/gtl_pilot_fix2` is absent (GTL source corpus
  exists for later reconstruction); converted Race07 BMW 320si is installed in
  sandbox for E4. Archived full laps: `drive_v3_1.log` LAP COMPLETE 0->1 at
  276.9 s, `drive_bonus2.log` 1->2 at 273.5 s; `drive_pilotfix1.log` ends at
  t=237.39 without explicit LAP COMPLETE line.
- **Phase 1 pre-registered:** E1 stock Ferrari 360 + stock Anderstorp full-lap
  control under standalone Wine (fresh scratch PLR documented preset,
  telemetry sanity guard, separate stock attempts <=4); E2 scratch
  `No AI Control="0"` AI-control test; E3 skipped unless converted GTL track
  reconstructed; E4/E5 converted-content laps require pre-registration
  + explicit user budget direction (attempt 4 reserved; pit-in 4/4
  closed unchanged). See `phase1_preregistration.json`.

## N41/PLAY-1 Phase 1 E1 stock full-lap control PASS (2026-12-18, guidance 2026-12-17)

Under standalone Wine 11.22 + DXVK, stock Ferrari 360 Modena + stock Anderstorp
GP (`3ANDERSTORP.trk` + `3Anderstorp.AIW`) completed an automated full lap on
**E1 attempt 1** (stock calibration; separate from converted full-lap 3/4 and
pit-in 4/4). Scratch PLR derived from the documented historical driving preset
(`Basic Controls=1`, `Shift Mode=0`, `Auto Clutch=0`, `Mouse Steering=1`,
`Mouse Throttle=1`, `No AI Control=0`; G/J/F/Q/W/S bindings; exact Track/AI/
Vehicle match; original sandbox PLR backed up and restored). `gtr2_drive_linux.py`
logged `pit exit -> main lap=0` at t=144.4 s and **`LAP COMPLETE 0->1` at
t=273.5 s** (historical `drive_v3_1.log`: pit exit 144.4 s, lap complete
276.9 s; same `main=777 pit=284 lap=4019`, max speed 31.51 m/s). Telemetry
name `Ferrari 360 Modena`, base `0x7230000`, 0 anomalies (no cell4-style map
divergence), 0 minidumps, 0 trace error/warning/fail lines, screenshots
nonblack 95.2–97.6%, CSV path 4,156.3 m. Evidence:
`../gtr2-project-archive/runtime-evidence/playability-e1-stock-full-lap-20261218/`
(`summary.json`, CSV/out/trace/log/screenshots/PLR/setup). This re-establishes
the stock scripted full-lap control baseline under the current runtime. Wine
evidence, not native Windows; converted-content playability remains unproven.
**Update from 2026-12-18** (published 2026-12-18 06:13:36, ACTIVE, supersedes
2026-12-18) verified
2026-12-18 offline remediation and authorized the single final FT-R2 attempt 2/<=2
with the 2026-12-18-repaired CampoGrande candidate; attempt 2 was launched and
FAILED after load (client crash/minidump; below), consuming the last FT-R2
attempt -> **FT-R2 2/<=2 spent, 0 remaining; no retry**; E1 4/<=4/E5 4/4/
pit-in/E2/E4/FT-R1/R3 unchanged. **Update from 2026-12-18** (04:58:12, SUPERSEDED) had
directed offline-only remediation and frozen attempt 2 accepts 2026-12-18
FT-R2 attempt 1/<=2 FAIL as a converted CampoGrande material/texture-closure
defect and directs offline-only active texture resolver/provenance + 15-name
stage-2 compatibility map + full TRK-referenced closure audit + CampoGrande
rebuild/bounded sweep; **no runtime launch; FT-R2 attempt 2 remains FROZEN/
unspent**; E1 4/4/E5 4/4/pit-in/E2/E4/FT-R1/R3 unchanged. **Update from 2026-12-18**
(04:25:30, SUPERSEDED) had granted FT-R2 attempt 1/<=2; attempt 1 FAILED at
converted-track load (`CUBE error loading TRK ... Error loading global material
FL_PADDOCKGLOW`, before driving run; below), conservatively consuming attempt 1.
**Update from 2026-12-18** (04:10:30, SUPERSEDED) had accepted E1-4 false-positive
classification and directed the offline corridor fix; **Update from 2026-12-18**
(03:56:30, SUPERSEDED) had accepted N36–N40 offline closure and granted E1-4
then if PASS FT-R2 (E1-4 FAILed on corridor false positive, FT-R2 then not
launched). E5 Velopark 4/4 exhausted/no-retry, pit-in 4/4 closed, FT-R1/R3
remain pending/unspent. **2026-12-18** (02:15:30, SUPERSEDED) had resolved E5
failure/no-retry and offline hardening/N37–N40 resume; **2026-12-18** resolved HAT
path/authorized single E5 launch; **2026-12-18** accepted E4 PASS/conditional E5.
Hardened E1 regression attempt 2 (2026-12-18) FAILed on a harness validator
false positive; attempt 3/<=4 PASSed with byte-identical E1 PLR; attempt 4
2026-12-18 FAILed on 2026-12-18 corridor threshold false positive (below).

## N41/PLAY-1 Phase 1a offline harness hardening (2026-12-18, guidance 2026-12-18)

Implemented in `gtr2_drive_linux.py` / `gtr2_x11_nav.py` with quick-tier tests
`tests/test_runtime_harness.py` + `tests/test_plr_bindings.py`:
- Pure `decide_phase_duties` preserves high-speed `|cmd|>0.5` throttle/clutch
  protection (E1's t=263.7 event remains safe) and adds a low-speed (<3 m/s)
  deadlock escape (`thr>=0.35`, `clu=0.35`); cell4b pose (speed 0.28, cmd
  -0.99) no longer yields `thr=0`/clutch cut.
- Pure `plan_unstick_recovery` is progress-aware: varying reverse duration and
  steering offset; identical pose/waypoint after recovery aborts with structured
  `FAILURE reason=no_progress_after_unstick` instead of three identical resets.
  Stalled/telemetry failures now emit `FAILURE reason=...` lines.
- `Telem` now resolves the 40960-byte mapping by recorded identity/base/name
  (no random fallback; keyword match or unique printable named candidate),
  revalidates map presence/name periodically and on identity change, and runs
  pure `telemetry_sanity_problems` (finite values, speed/rpm/gear/yaw/lap
  bounds, frozen position while moving, impossible position/speed jumps, wild
  yaw discontinuity) while accepting legitimate stationary stops. Cell4's
  runaway sequence is rejected in tests; telemetry failure cleanly aborts.
- `build_scratch_plr`/`validate_plr_profile`/`historical_plr_preset` build and
  validate scratch profiles from the documented preset (backup, sanitized
  diff/hash, exact Track/AI/vehicle match, G/J/F/Q/W/S bindings); driver logs
  `PLR validation: OK` and aborts on `plr_layout_mismatch`.
- `gtr2_x11_nav.send_key` defaults to `KEY_HOLD=0.35 s` (CLI `--key-hold`) and
  logs `send_key name=... keycode=... hold=... release=...`; E2 uses this long
  hold on `No AI Control="0"`.
- Truth corrections: `docs/runtime-acceptance-plan.md` and
  `docs/format-findings.md` now qualify the unverified converted-GTL
  NTHockenheim lap claim (`drive_pilotfix1.log` ends t=237.39 without explicit
  `LAP COMPLETE`); stock `drive_v3_1.log`/`drive_bonus2.log` and E1 remain
  separate verified records. No runtime attempts consumed by Phase 1a.
- **Phase 1b hardened stock E1 regression attempt 2 (2026-12-18) FAIL —
  harness validator false positive, not content/physics:** session loaded with
  `PLR validation: OK` and valid telemetry mapping (`Ferrari 360 Modena`, base
  `0x7410000`, checks valid through sample 600); at t=15.0 s pit phase the
  validator rejected a legitimate high-rate sample
  (`impossible_position_jump:implied=25.4,speed=7.1`) because wall dt ~0.02 s
  straddled a ~0.1 s game snapshot advance. Driver aborted cleanly with
  `FAILURE reason=telemetry_invalid`; 0 minidumps, 0 trace error/warning/fail
  lines; PLR validated/backed up/restored. Evidence
  `../gtr2-project-archive/runtime-evidence/playability-e1-hardened-regression-20261218/attempt2_fail/`.
  Calibration `601b3e8` tolerates game-frame cadence while rejecting
  teleports; stock E1 attempts 2/<=4 used; converted full-lap 3/4 + attempt 4
  reserved, pit-in 4/4 unchanged.
- **2026-12-18+2026-12-18 offline corrections applied (2026-12-18, tests expanded):**
  - `TelemetryWindowValidator` rolling-window frozen-position check at ~20 Hz
    wall reads over ~0.1 s game snapshots (0.6 s window, 3 consecutive failed
    windows, ~0.3 s evaluation cadence): 7 and 30 m/s snapshot-cadence motion
    and brief sub-frame holds pass; ~1 Hz slower update passes; stationary
    stops valid; archived E1 CSV replay has 0 problems; sustained frozen
    position at speed >5 rejected with `frozen_position_while_moving_window`;
    cell4 sequence rejected. Existing jitter/teleport regression preserved.
  - Explicit `unstick_limit_exhausted()` + live branch prints structured
    `FAILURE reason=unstick_limit_exhausted ...` and breaks after 3 exhausted
    recoveries instead of idling to timeout.
  - Mapping resolver rejects multiple same-keyword candidates as `ambiguous`
    unless `expected_name` matches exactly one; `PLR validate_plr_profile`
    supports `expected_sha256` (E1 archive hash asserted `c4ecbbc9...`).
  - Setup/pre-loop `TelemetryValidationError` now prints structured
    `FAILURE reason=telemetry_invalid phase=...`, releases inputs, closes log
    handshake via `_read_or_fail`; established mapping resolver treats
    keyword ties safely and re-resolves by expected name.
  - Guidance current authority was **2026-12-18** at that WU (now **2026-12-18 ACTIVE**,
    2026-12-17–2026-12-18 historical); N41 row/card/Sprint 7, negative-results index,
    changelogs, and testing-protocol quick counts updated. No runtime attempts
    consumed by 2026-12-18 offline WU.
- **Phase 1b hardened stock E1 regression attempt 3/<=4 PASS (2026-12-18):**
  byte-identical archived E1 PLR (`Shovas.PLR.e1` sha `c4ecbbc9...` asserted,
  `validation_problems=[]`, original sandbox PLR restored `6ae42ab9...`),
  stock Ferrari 360 Modena + stock Anderstorp GP, hardened driver `f763c4d`:
  `pit exit -> main lap=0` t=143.3 s, **`LAP COMPLETE 0->1` t=272.2 s** (E1-1:
  273.5 s), path 4,158.4 m, max 31.45 m/s, telemetry `Ferrari 360 Modena`
  base `0x7470000`; rolling-window/validator checks valid through samples
  13,300+, no validator failures; 0 minidumps, 0 trace error/warning/fail
  lines; screenshots nonblack 95.2–97.6%. Evidence
  `../gtr2-project-archive/runtime-evidence/playability-e1-hardened-regression-20261218/attempt3_pass/`
  (`summary.json`, CSV/out/trace/logs/screenshots/PLR setup). Stock E1
  attempts 3/<=4 used (attempt1 PASS, attempt2 FAIL harness validator,
  attempt3 PASS); converted full-lap 3/4 + attempt 4 reserved and pit-in 4/4
  unchanged. Hardened harness is now regression-anchored; next is E2
  AI-control toggle on exact E1 PLR.

## N41/PLAY-1 Phase 1b E2 AI-control bounded negative (2026-12-18, 2026-12-18 §4)

Bounded two-attempt E2 AI-control verification on the exact archived E1 PLR
(`Shovas.PLR.e1` sha `c4ecbbc9...`, validation OK, original sandbox PLR
restored), stock Ferrari 360 Modena + stock Anderstorp practice under
standalone Wine 11.22 + DXVK. Toggle key `i` matches PLR
`Control - Toggle AI Control=(0,23)` DIK 23 -> X keycode 31; **zero driver
throttle/brake/steer/shift input was sent after the toggle**:

- Attempt 1: prior client-child focus, 0.35 s hold; `toggle_sent=True`;
  90 s monitor static `gear0/rpm~1926/speed~0`, pos unchanged, no motion/lap
  change.
- Attempt 2: after `gtr2_x11_nav.send_key` focus fix `ebc3d7b` (raise +
  `XSetInputFocus` top-level, log `focus=top:...`), 0.50 s hold;
  `toggle_sent=True`, keycode 31/focus logged; 90 s static `gear0/rpm~1926/
  speed~0` pos `(-355.263,-2.566,-35.047)`; no motion/lap change.
- Both attempts: 0 minidumps, 0 trace error/warning/fail lines (trace has 174
  non-error source setup `.HDC/.HED` lookup lines), telemetry mapping/validator
  checks valid throughout, screenshots at pre/3/10/30/60/post-toggle.
- **Bounded conclusion:** AI control not engaged under these conditions
  (single-player stock practice). This is not evidence that built-in AI cannot
  drive; candidate follow-ups are a race/weekend session with AI opponents/grid
  or verifying the toggle action state via HUD/trace/Controls.
- Evidence:
  `../gtr2-project-archive/runtime-evidence/playability-e2-ai-control-20261218/`
  (`summary.json`, attempt1/attempt2 dirs). E2 2/<=2 verification attempts
  used; stock E1 regression 3/<=4 (attempt3 PASS) unchanged; converted
  full-lap 3/4 + attempt 4 reserved and pit-in 4/4 closed unchanged.

## N41/PLAY-1 Phase 1b E4 converted car on stock track PASS (2026-12-18, 2026-12-18)

**E4 attempt 1/<=2 PASS** under standalone Wine 11.22 + DXVK: converted
Race07 BMW 320si 2008 (`GameData/Teams/BMW 320si 2008/1/00001_08_BMW_Team_UK.car`,
telemetry `BMW 320si E90 2008`) + **stock Anderstorp** (`3ANDERSTORP.trk`/
`3Anderstorp.AIW`, hashes unchanged from GTR2Steam), hardened driver `a116503`.
Scratch PLR derived from archived E1 PLR `Shovas.PLR.e1` (`c4ecbbc9...`) with
**exactly 2 lines changed** (`Vehicle File` and `Reserved Vehicle File` to the
converted BMW; sha `f3b24796...`, diff asserted, `validation_problems=[]`,
`expected_car` + `historical_plr_preset()`, original sandbox PLR restored
`6ae42ab9...`). `pit exit -> main lap=0` t=146.7 s; **`LAP COMPLETE 0->1`
t=277.7 s** (vs E1-3 272.2 s / E1-1 273.5 s), path 4,179.9 m, max 31.27 m/s,
max rpm 4,884, gears 1-4; telemetry base `0x7db0000`, mapping/window/validator
checks valid through 13,600+ samples, no validator failures, no `FAILURE`
lines; 0 minidumps; 0 blocking trace error/warning/fail lines (1 known
nonfatal `ExtDriver-ShiftR_M.lma`; 174 non-error setup `.HDC/.HED` lookup
lines); screenshots nonblack 97.1–97.8%. Evidence
`../gtr2-project-archive/runtime-evidence/playability-e4-converted-bmw-stock-anderstorp-20261218/attempt1_pass/`
(`summary.json`, `source_fidelity.json`, CSV/out/trace/logs/screenshots/PLR
setup).

**Source-fidelity record (summary; see `source_fidelity.json`):** converted car
provenance/hashes archived (`.car` `01134c2e...`, `.cas` `c3771ace...`, `.hdc`
`fd7be84d...`, `.eng` `defa77eb...`, `.sp`, `.aud`, `.cam`, team `.gtr`);
source constants read: `.car` Weight=1170, HP=280@8300 rpm, Transmission
5_SPD_HBX; `.hdc` Mass=1140 kg, TireBrand=2008_Yokohama_RWD, ForwardGears=5,
GearFile `..\wtcc_2007\WTCC_ratios.grb`, FinalDriveSetting=0, Gear settings
0/15/25/32/37, BrakeTorque=3300 Nm; `.eng` IdleRPMLogic=(1700,1900),
RevLimitRange=8500, EngineInertia=0.11, torque peak 270.1 Nm@6750; `.tyr`
Radius=0.305 m; `.grb` selected ratios 4.0/2.786/2.125/1.75/1.379 with final
drive first ratio 2.833. Observed start idle 1857 rpm is inside source idle
logic; observed speed/rpm medians by gear (1: 0.00277, 2: 0.00381, 3: 0.00505,
4: 0.00642) match theoretical `2*pi*0.305/(ratio*final*60)` for gear1
(0.002817) and gear4 (0.00644) within ~0.5–2% (gear2/3 sparse post-shift
samples within ~5%), confirming converted `.hdc/.grb/.tyr` values are active,
not template fallback. Explicitly unvalidated/unmapped: exact aero/damper/
upgrade balance, brake decel/tyre peak grip/steer-lock feel, audio/visual
fidelity beyond render/lap checks, and native-Windows status. E4 accounting:
1/<=2 used; stock E1 3/<=4; E2 2/<=2 bounded negative; **E5 Velopark reserved
converted attempt 4 remains not authorized/unchanged**; pit-in 4/4 closed.

## N41/PLAY-1 E5 Velopark offline readiness (2026-12-18, 2026-12-18 conditional audit; no runtime; STOPPED BEFORE LAUNCH)

Offline re-audit/pre-registration preparation after E4 PASS; **0 runtime
attempts spent; E5 NOT launched; converted Velopark attempt 4 remains
reserved.** 2026-12-18 strict audit result: **STOPPED BEFORE LAUNCH** because
`HAT_Dedicated` leaf safety has 1,104/20,000 degenerate leaves while runtime
rebuilt Log/HAT is clean (0/48,241); active HAT path is uncertain and 2026-12-18
requires clean HAT triangle/terrain sanity with no package edits in runtime WU.
Evidence:
`../gtr2-project-archive/runtime-evidence/playability-e5-velopark-offline-readiness-20261218/`
(`summary.json`, `pre_registration.json`, proposed PLR file, v5 report/byte
identity copy).

- **Package audit clean:** `track_package_report.audit_package` on sandbox
  `VeloparkStockCar`: 1 TRK / 7 refs / 2 SearchPaths / 1,392 mesh refs / 0
  missing MAS/TRK meshes/trk_scene_problems / 0 AIW/GDB/GMT parse problems /
  0 material warnings / 35/35 texture refs resolved. Hashes recorded (TRK
  `e533ea94...`, AIW `ab6182bd...`, GDB `8efc0222...`, archives).
- **AIW:** 746 waypoints (main 399/pit 262/lap 2019.389), TeamIndex=51
  sentinel 1, branch157 companion waypoint 1, 0 dangling WP_PTRS; pre-sentinel
  backup had 0/0. PITS sentinel PitPos `(12.165,-0.046,-114.202)` and
  sentinel waypoint at `(12.165,0.004,-114.202)` branch157.
- **Skybox:** TRK normalized `skyboxi` hierarchy with day/night/sunrise/sunset/
  sun/moon/dayR/nightR/sunriseR/sunsetR children; `skyboxi.GMT` in
  `VeloparkMesh.gtr`, 10 skybox GMTs + DDS in shared `Skies_North.gtr`; v5
  `skybox_normalization.normalized=true`; v5 TRK byte-identical to tested
  cell3 variant.
- **HAT residual:** `HAT_Dedicated` structurally valid (counts
  20,000/23,615/2,977) but leaf safety reports 1,104/20,000 degenerate leaves
  (needle 0.00095, max edge 140 m); runtime `UserData/Log/HAT` rebuilt HAT
  (48,241/63,713/29,757) has 0 degenerate leaves, needle 0.00120, max edge
  76.4 m and was the valid active HAT in cell3/attempt3. Decide whether to
  keep proven runtime-rebuilt HAT path or regenerate/replace HAT offline before
  E5 launch.
- **Proposed E5 PLR (not installed/launched):** derived from E4-passing PLR
  (`Shovas.PLR.e4` sha `f3b24796...`, archived E4 attempt1) with exact
  3-line diff (Track File, Track Description, AI Database File to Velopark;
  Vehicle/Reserved BMW preserved), sha `ecfe3a6a...`,
  `validation_problems=[]`, preset/Bindings unchanged; original sandbox PLR
  backed up/restored at execution.
- **Hardened driver applies:** pure Track parse main399/pit262/lap2019.389;
  cell4b pose `decide_phase_duties('main',0.28,31.19,-0.99,1,1859)` ->
  `thr=0.35`, `clu=0.35` (deadlock fixed); `TelemetryWindowValidator` detects
  frozen sequence; top-focus `send_key`/PLR validator available.
- **Status:** STOPPED_BEFORE_LAUNCH_HAT_TRIANGLE_SANITY_GAP; reserved
  converted attempt 4 stays unspent; requires user decision +
  offline HAT resolution (confirm active HAT path or regenerate/replace HAT
  offline) before any launch; pit-in 4/4 closed unchanged; E2 AI oracle
  remains bounded negative; Wine evidence only.

## N41/PLAY-1 E5 converted BMW + Velopark attempt 4/4 FAIL (2026-12-18, 2026-12-18)

Single authorized launch of the sole reserved converted full-lap attempt
**4/4**; **attempt consumed on launch, no retry, converted Velopark full-lap
budget now 4/4 spent (0 remaining); converted Velopark playability remains
UNPROVEN**. Evidence:
`../gtr2-project-archive/runtime-evidence/playability-e5-velopark-attempt4-20261218/`
(`summary.json`, `pre_launch_closure.json`, `Shovas.PLR.e5proposed` install/
backup, `pre_launch/VeloparkStockCar.hat.pre_e5`, `post_run_runtime_hat.gzip`,
`drive.csv`, `drive.out`, `run.log`, `trace.txt`, `gtr2.log`, screenshots).

- **HAT path resolved (2026-12-18):** client uses/rebuilds
  `UserData/Log/HAT/VeloparkStockCar.hat`; clean pre-launch cache (sha
  `ed0e5f21...`, 1,967,796 B, counts 48,241/63,713/29,757, validate [],
  leaf 0/48,241 degenerate) was archived/removed so the client rebuilt fresh
  at track load (mtime 2026-12-18 02:03:43, byte-identical sha/counts,
  validate [], 0 degenerate leaves); `HAT_Dedicated` sha `c090268d...`
  untouched (dedicated-server/offline-generator degenerate-leaf residual
  remains a separate follow-up).
- **Pre-launch closure clean:** all 10 Velopark package hashes matched
  readiness audit (TRK `e533ea94...`, AIW `ab6182bd...`, GDB `8efc0222...`,
  archives) and all 8 E4 BMW car hashes matched; no package/asset edits.
  Proposed E5 PLR installed after backup of original `6ae42ab9...`: sha
  `ecfe3a6a...`, exact 3-line diff from E4 PLR `f3b24796...` (Track File/
  Track Description/AI Database), `validation_problems=[]` with
  expected_car/historical preset/AIW/expected_sha256; original restored
  `6ae42ab9...` after run. Hardened driver unchanged since `ded6d8c` (later
  than `a116503`; `gtr2_drive_linux.py` sha `986a9248...`, nav `482acb54...`);
  standalone Wine 11.22 + DXVK, single GTR2/Xvfb :79, 0 minidumps pre.
- **Result FAIL (session loaded/drove/render OK; pit-exit off-track then
  telemetry abort):** Velopark practice loaded (`CIRCUIT: Velopark` OCR;
  `PlayerFile::Restart` 1; 0 `No pit-spot assigned`); telemetry identity
  `BMW 320si E90 2008` base `0x79e0000` stable, mapping/validator valid
  through sample 5,700; box (t=2.0-4.6), merge (4.6-9.2), pit (9.2-113.7)
  drove ~400 m up the pit lane at ~6-7 m/s. At the tight narrowing 90°-class
  pit-exit turn (wp249-256, width narrows from ~18 m to ~3 m) the controller
  cut inside beyond the inner edge: wp250 t=104.66 lat 2.51 m (within wide
  wp250 8.5/4.7), wp253 t=106.66 lat 3.80 m beyond wp253 width 1.81/1.11,
  wp254 t=108.68 lat 4.79 m beyond wp254 width 1.96/1.01 with yaw
  -23.2→-56.0→175.1 and cmd -0.13→-0.43→-0.58→+1.00. From t=108.68 to
  119.17 x,z displacement averaged only ~1.9-3.7 m/s while reported 3D speed
  climbed 3.60→9.7→27.1→45.9→63.8→81.5→97.2→100.25 m/s (~9.8 m/s²) with
  rpm ~1821-1863 and gear shifts 1→2→3→4, consistent with off-ground
  free-fall (y not logged in CSV). `pit exit -> main lap=0` logged t=113.7
  after car was already ~10 m laterally off path; at t=119.6
  `FAILURE reason=telemetry_invalid phase=main detail=telemetry_invalid:speed_out_of_range:100.25`
  (configured `TELEMETRY_MAX_SPEED=100.0`); no `LAP COMPLETE` (lap 0->0).
- **Classification / residuals:** first divergence = **controller/off-track
  at narrow pit-exit turn**, then telemetry speed_out_of_range abort; not
  telemetry-map identity corruption (name/base stable; earlier x,z implied
  ~7.08 vs reported 6.65 m/s), not HAT/load/render (fresh clean HAT,
  screenshots nonblack 97.28-99.91%, 0 minidumps), not PLR/car mapping, not
  pit-spot/branch157 (0 warnings), not low-speed deadlock (speed ~4.9-6.7,
  no UNSTICK), not blocking trace error (known nonfatal: 160 `.HDC` + 14
  `.HED` setup lines, 4 empty tire brand, 2 AnimationAct GMT/EFX diff,
  1 ExtDriver-ShiftR_M.lma; track-side 3 missing lights + missing
  `VeloparkStockCar.ani`; 0 no-pit-spot). Offline next hypotheses: add pit-exit
  corridor/lateral guard + slower/tighter lookahead and log 3D y; audit
  collidable surface/HAT at the inner pit-exit corner (terrain triangles
  sample 0.15-25 m positive/spiky heights, needs offline geometry probe);
  classify off-ground/free-fall separately in validator. Wine evidence only,
  not native Windows; converted-track playability remains unproven.

## N41/PLAY-1 2026-12-18 E5-failure offline hardening (2026-12-18; no runtime attempts/package edits)

2026-12-18 accepted the E5 attempt 4/4 failure classification and ruled **no retry**
under exhausted converted Velopark full-lap budget 4/4 (pit-in 4/4 closed;
E1 3/<=4, E2 2/<=2, E4 1/<=2 unchanged). Offline WU evidence:
`../gtr2-project-archive/runtime-evidence/playability-e5-offline-hardening-20261218/`
(`summary.json`, `replay_report.json`, `geometry_audit.json`, `quick_tier.log`).

- **Controller robustness (`gtr2_drive_linux.py`):** added pure helpers
  `corridor_state`/`off_track_corridor_failure` (pit/merge margin 1.5 m, main
  margin 2.0 m, box spawn excluded by design; structured
  `FAILURE reason=off_track_corridor phase=... pos=... k=... lat=... half_width=... excess=... margin=...`),
  bounded `corridor_steering_command` counter-steer only when near/over edge
  and base command steers away from centerline, `path_curvature_ahead`/
  `path_min_width_ahead` + `narrow_path_lookahead`/`pit_corner_speed_cap`
  for pit/merge/box tight turns (curvature >0.055 rad/m, narrow side width
  <1.3 m; main profile unchanged), and speed-aware low-speed pit saturated-
  steering throttle/clutch escape (speed<3.0 allows thr>=0.35/clu>=0.35,
  high-speed throttle cut preserved).
- **3D telemetry (`gtr2_drive_linux.py`):** CSV header now appends `y,vy`
  (17 columns: `t,phase,gear,rpm,speed,x,z,yaw,steer,thr,brk,clutch,cmd,lat,cap,y,vy`;
  `format_telemetry_log_row`; `vy` derived from consecutive y/dt). Added pure
  `TelemetrySurfaceValidator` (window 0.8 s, min_speed 8, min_vertical 4,
  vertical/horizontal ratio 1.5, 2 consecutive windows) before generic sanity;
  vertical-dominated off-surface/free-fall raises
  `TelemetryValidationError(reason='off_surface_free_fall')` and driver logs
  `FAILURE reason=off_surface_free_fall ...`; default reason remains
  `telemetry_invalid`. Stationary/start/pit, normal crest/slope and cell4
  stale-map runaway do not trigger off-surface; E1/E4 archived CSV replay
  clean.
- **Replay results (`replay_report.json`):** E1 attempt3 + E4 attempt1 archived
  CSVs: **0** off-lane failures, **0** duty differences vs legacy, **0**
  lookahead/cap changes, **0** counter-steer command corrections (preserved
  normal motion/phase decisions). E5 archived CSV: new corridor check triggers
  at t=106.66 phase=pit k=253 (lat 3.80, left half-width 1.81, excess 1.99 >
  margin 1.5) before leaving `road04.gmt`; at wp250 t=104.66 new lookahead
  10.0 m vs old 15.2 m and cap 4.31 vs 8.0. Synthetic narrow 90° corner tests
  exercise lookahead/cap; synthetic free-fall (~9.8 m/s² vertical, ~2 m/s xz)
  classifies `off_surface_free_fall` before speed>100 while crest/slope/
  stationary/pit/cell4 controls stay clean.
- **Read-only Velopark inner pit-exit geometry/HAT audit (`geometry_audit.json`):**
  TRK 1,397 instances / 262 collidable instances, 262/262 unique collidable
  meshes resolved in `VeloparkMesh.gtr`; corner region x=-25..40, z=-455..-415
  has 1,905 collidable triangles from 13 meshes. `road04.gmt` (ROADE,
  CollTarget=True HATTarget=True) covers wp249-255 and `road19.gmt` (ROADA,
  True/True) covers wp256; widths narrow to ~1.0-1.9 m at wp253-256. E5
  off-lane positions t=108.68..119.17 are covered only by visual-only
  `outer35.gmt` GRASSD (**CollTarget=False, HATTarget=False**); no collidable
  triangle exists there (nearest collidable 1-10 m away), so once the car left
  the narrow collidable road it had no collision surface and fell. This is
  **not a visual-scene void** and not proof the road path at wp249-256 is
  missing; package/converter follow-up question is whether outer grass
  `outer35.gmt` should be collidable/HATTarget in GTR2 for off-lane safety
  (not changed in this WU; do not infer track brokenness or retry E5). Client
  HAT cache `ed0e5f21...` (48,241/63,713/29,757; 0 degenerate leaves; hash
  verified) has nearest terrain records around the corner; `HAT_Dedicated`
  1,104/20,000 degenerate leaves remains a dedicated-server/offline-generator
  residual, not a client blocker.
- **Tests:** targeted `test_runtime_harness` 18 OK; quick tier **59 modules /
  468 tests, 0 failures, 0 errors, 8 skipped, 95.5 s** under host load average
  ~9.8 (60 s budget warning; prior 52.5 s); docs/guidance/coverage green.
  Converted Velopark playability remains **UNPROVEN** (Wine evidence only; no
  Level 5–7 claim); budget 4/4 spent / no retry; resume deferred offline
  N37–N40 queue per 2026-12-18 §3.

## N41/PLAY-1 2026-12-18 offline corridor-margin/debounce redesign (2026-12-18; no runtime attempt)

- **Update from 2026-12-18 ACTIVE:** accepted E1 attempt 4/<=4 FAIL as a harness
  corridor-threshold false positive on the valid stock Anderstorp pit curve;
  directed offline geometry/width-aware margin + sustained debounce + 20 Hz/
  live-rate regressions preserving E5 off-lane/free-fall; no runtime launch
  (E1 4/4 spent, FT-R2 0/<=2 unspent/gated, E5 4/4/pit-in 4/4 untouched).
- **Implementation (`gtr2_drive_linux.py`):** `PIT_CORRIDOR_WIDE_MARGIN=2.5`,
  pit/merge default margin `max(1.5, min(2.5, 0.5*(left+right)))` (Anderstorp
  k149 mean width 2.796 -> 2.5; Velopark wp253 mean 1.461 -> 1.5); main 2.0
  unchanged; box off-lane disabled unchanged. `CORRIDOR_OFF_LANE_DEBOUNCE=0.35`
  s + `CORRIDOR_OFF_LANE_MIN_READS=3`; `OffLaneDebouncer` requires >=3 reads
  and >=0.35 s sustained off-lane before structured
  `FAILURE reason=off_track_corridor`; first off-lane read logs
  `off_lane_transient phase=... k=... lat=... half_width=... margin=...`
  without aborting; on-lane resets state. E1-4 exact live pose k149
  left3.717/right1.875 lat-3.51 excess1.635 is accepted under margin2.5 and
  still rejected under old fixed margin1.5 (regression sensitivity).
- **Tests (`tests/test_runtime_harness.py` 20 OK):** debounce single-spike/
  2-read/slow-cadence cases; 20 Hz synthetic stock Anderstorp pit-exit profile
  k147-149 reaching lat -3.51 (max excess 1.635, 0 off-lane); 20 Hz main
  curve E1-3/E4 edge lines 0 off-lane; E5 wp254 sustained 20 Hz debounce
  trigger t=0.35 s; archived E5 replay still triggers (first off-lane
  t=106.66 wp253 lat3.80 excess1.99 margin1.5; sustained trigger t=111.13
  wp255 lat8.03 excess6.23); E1-3/E1-4/E4 archived replays 0 debounced
  failures; synthetic free-fall classified `off_surface_free_fall` at t=1.7
  speed16.78<100; extended exact-pose/left-mode/wp254/archived-E1-4 checks.
- **2026-12-18 stock-pit dynamics review:** at Anderstorp pit k147-150 curvature
  ahead <=0.0466 < `TIGHT_TURN_CURVATURE=0.055` and side min width ahead
  >=1.875 > `NARROW_WIDTH_THRESHOLD=1.3`, so narrow lookahead (16.4 m) and
  corner cap (8.0 m/s) did not trigger; E1-3 vs E1-4 archived yaw/line
  differences at t=46.29 (128.7 vs 123.0) are live timing/line variation, not
  lookahead/cap reduction.
- **Verification/accounting:** no runtime attempt/package edits; targeted
  `test_runtime_harness` 20 OK (0.088 s); full quick **473 tests/59 modules,
  0 failures, 0 errors, 8 skipped, 40.1 s** (after manifest sync; first quick
  had only archive-log manifest failure); evidence
  `../gtr2-project-archive/runtime-evidence/playability-e1-corridor-fix-20261218/`
  (`replay_report.json`, `quick_tier.log`); E1-4 summary cross-ref added;
  archive synced **2,244 entries / 193,411,989 bytes**. E1 stock 4/<=4 spent;
  FT-R2 0/<=2 unspent/gated; E5 Velopark 4/4 and pit-in 4/4 unchanged/not
  reusable; user runtime decision required before any launch;
  if none, continue deferred offline queues. Wine evidence only; no
  converted playability claim.

## N41/PLAY-1 2026-12-18 FT-R2 attempt 1/<=2 FAIL — converted CampoGrande load material failure (2026-12-18; no driving run)

- **Update from 2026-12-18 ACTIVE:** fresh separate FT-R2 attempt 1/<=2 authorized
  (stock Ferrari 360 on converted Formula Truck CampoGrande full-lap) under
  RUNTIME lock/pre-registration (`1a2164f`, 04:26:26 -0500), fixed driver
  unchanged (`gtr2_drive_linux.py` sha `64794ad6...`; last code commit
  `74b0fb5` from 2026-12-18), E1 4/4/E5 4/4/pit-in closed/FT-R1/R3/preserved.
- **Preflight closure (`../gtr2-project-archive/runtime-evidence/formula-truck-runtime-ft-r2-20261218/`):**
  CampoGrande materialized from read-only FormulaTruck2013 via
  `track_to_gtr2.build` (embedded `FTruck.exe` scene, 6 MAS, 1,006 TRK refs,
  943 AIW waypoints/206 grid entries, 30/30 sampled textures, skybox
  normalized `skies_north.gtr`, TRK sha `c24937fc...` matching N37 aggregate,
  audit 0 problems); exact 3-line E1-derived PLR (`c4ecbbc9...` ->
  `97f499e0...`, only Track File/Description/AI Database changed; validation
  []), original sandbox PLR `6ae42ab9...` backed up/restored; no pre-existing
  `CampoGrande.hat`, 0 stale procs/minidumps.
- **Attempt 1 executed FAIL:** GTR2 menu opened, practice screen selected
  `CIRCUIT: Campo Grande` (OCR; poll/practice screenshots nonblack 99.22%/
  99.91%); on CONTINUE `vidman.cpp 1354: CUBE error loading TRK file
  UserData\Log\tmp.TRK: Error loading global material FL_PADDOCKGLOW`;
  `Game::Exit` followed. No `PlayerFile::Restart` (0), driver/CSV never
  launched, 0 minidumps, 0 HAT rebuild; trace 213 lines (160 `.HDC`+14 `.HED`
  setup, 4 tire brand, 1 CUBE/global-material error, 0 warnings).
- **First divergence classification:** converted CampoGrande package
  material/texture load failure at first track mesh `NIGHTLIGHT01GLOW.GMT`
  (TRK mesh index 11): material `FL_PADDOCKGLOW` (identical in 12
  NIGHTLIGHTxxGLOW GMTs; flags 0x68900823; stages L0DIFFUSET0/L1DIFFUSET0/
  DIFFUSENOFOG; 3 texture records) references `FLOODLIGHT_GLOW.DDS` twice +
  `STREETLIGHTGLOW.TGA`. Package has STREETLIGHTGLOW.TGA but lacks
  FLOODLIGHT_GLOW.DDS; source CampoGrandeTextures.MAS also lacks it while 5
  sibling Formula Truck source locations (BuenosAires/Floripa/Interlagos/
  Taruma/Velopark) have byte-identical 43,848-byte FLOODLIGHT_GLOW.DDS. Full
  active texture-record scan of TRK-referenced GMTs found 12 missing names in
  package+shared (`FLOODLIGHT_GLOW.DDS`, `BUSHBLADE.DDS`, `PWALLMETAL2.DDS`,
  `FLAGB/BI/C/CI/D/DI.DDS`, `GRLT/RDLT/YLOLT.BMP`) vs `track_package_report.
  audit_package` sampled 5 GMTs and reported unresolved [] — audit gap.
  Secondary unproven factor: Reiza stage names DIFFUSENOFOG/
  L2LIGHTFLAREHEADLIGHTS absent stock GTR2 stage samples; offline fix must
  resolve material/texture closure and/or stage handling and extend the audit
  before attempt 2. Not telemetry/PLR/HAT/controller/load-path failure.
- **Accounting/notes:** FT-R2 attempt 1 conservatively CONSUMED/FAIL (GTR2
  attempt launched; failed before driving run); remaining FT-R2 1 attempt NOT
  launched pending offline material/texture-closure fix + preflight/review (no blind retry); E1 4/4/E5 4/4/pit-in/E2/E4/FT-R1/R3 unchanged. Run
  script relative backup path cleanup trap failed after CWD change leaving
  game-saved PLR `5e06d738...`; original restored manually `6ae42ab9...`;
  future scripts must pass absolute backup path. Evidence
  `runtime-evidence/formula-truck-runtime-ft-r2-20261218/` (`summary.json`,
  `pre_launch_closure.json`, `package_*`, `missing_texture_scan.json`,
  `trace.txt`, `practice.png`, `run.log`, `gtr2.log`, `pre_launch/`); archive
  synced **2,261 entries / 195,305,825 bytes**; docs/matrix/coverage/topic/
  negative-results/changelogs updated 2026-12-18 ACTIVE (2026-12-17–2026-12-18 historical);
  no converted playability claim.

## N41/N37 2026-12-18 offline material/texture-closure remediation (2026-12-18; no runtime launch; FT-R2 attempt 2 frozen)

- **Update from 2026-12-18 ACTIVE:** directed offline-only remediation after 2026-12-18
  FT-R2 attempt 1 FAIL; no GTR2/Wine launch authorized; FT-R2 budget remains
  1/<=2 consumed/FAIL, remaining 1 attempt frozen/unspent pending review of offline fix/provenance/tests.
- **Implementation:** `gmt_format.material_texture_records` gate-aware active
  texture-record parser (C-string first NUL; GSC/Reiza stale bytes after NUL
  ignored; gate>1 172+4+count*4+8 stride); `gsc_stage_compat.py` versioned
  15-name stage-2 compatibility map (all targets in proven stock-GTR2 +
  runtime-proven E5 Velopark catalog; length-preserving 64-byte shader-field
  patch only; DIFFUSENOFOG->L2DIFFUSET0 etc); `track_material_closure.py`
  active-texture resolver/provenance (source exact member, source counter-
  suffix alias, same-role fallback field remap, no fabricated image bytes);
  `track_package_report.audit_package(..., full_material_closure=True)` / CLI
  `--full-material-closure` follows all TRK MeshFile refs, classifies shared
  stock skybox refs, scans every referenced GMT, reports active texture closure
  + unproven stage-2 diagnostics with non-vacuous counts; `mas_tool.
  write_archive` cache invalidation fix.
- **CampoGrande candidate (new dated scratch `g100_campo_final.ERzmTE/
  CampoGrande`, not restaged to runtime sandbox):** 12 initial active missing
  textures resolved: FLOODLIGHT_GLOW.DDS (`FloripaTextures.MAS`, 43,848 B sha
  `aa088af6...`, majority of 5 sibling source tracks; variants recorded),
  BUSHBLADE.DDS (`CordobaTextures.MAS`), PWALLMETAL2.DDS (`SantaCruzTextures.
  MAS`), FLAGB/BI/C/CI/D/DI.DDS as source counter-suffix aliases FLAGB00/BI00/
  C00/CI00/D00/DI00 (`ReizaCommon/AdPackFTruck.MAS`), GRLT/RDLT/YLOLT.BMP
  field-remapped to existing `LIGHTFLAREGLO.TGA` (36 fields, fidelity caveat);
  0 unresolved. Full closure audit: 996 referenced package GMTs +10 shared
  stock skybox refs (1,006 unique TRK mesh refs), 2,152 materials, 10,451/
  10,451 active texture refs resolved, 0 unresolved, 0 unproven stage-2 names;
  TRK sha `c24937fc...` unchanged; 0 material warnings/GMT parse errors;
  package 11 files/185,511,993 B.
- **Bounded sweep (6/26):** CampoGrande, BrasiliaFTruck, Caruaru, Goiania,
  InterlagosFTruck, Taruma rebuilt; all TRK hashes match N37; 4/6 closure-clean
  besides CampoGrande; Interlagos residual `fencepole_s.dds`/`rmbla_s.dds`;
  five layouts still have additional unproven stage-2 names (residual);
  20/26 layouts explicit residual not rebuilt/audited (no corpus closure
  claim). Historical N37 "0 problems/30-of-30 textures" clarified as a
  5-GMT sample result.
- **Tests/evidence:** new quick `tests/test_track_material_closure.py` 7 tests;
  quick **480 tests/60 modules 0 failures/0 errors/8 skipped 40.7 s**; normal **698 tests/83 modules 0 failures/0 errors/10 skipped 609.3 s** (over 300 s budget warning);
  `tests/test_gmt_format` archive-glob determinism fix; evidence
  `../gtr2-project-archive/conversion-reports/tracks/
  g100_formula_truck_20261218/` (`aggregate_report.json`, build/closure/hashes/
  provenance/map reports, CLI log, quick_tier.log, normal_tier.log); archive synced **2,284
  entries / 195,654,246 bytes**. No runtime launch; converted CampoGrande/
  Formula Truck playability remains UNPROVEN; stop for review.

## N41/PLAY-1 2026-12-18 FT-R2 attempt 2/<=2 FAIL — converted CampoGrande loaded (material closure fixed), then GTR2.exe crashed after PlayerFile::Restart (2026-12-18; final remaining attempt consumed)

- **Update from 2026-12-18 ACTIVE:** verified 2026-12-18 offline remediation; authorized single final FT-R2 attempt 2/<=2 with 2026-12-18-repaired CampoGrande candidate under strict preflight; no other runtime budgets. RUNTIME lock claimed/pre-registered before launch; no retry.
- **Preflight (`runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/`):** candidate `/tmp/opencode/g100_campo_final.ERzmTE/CampoGrande` 11 files/185,511,993 B all hashes matched `campogrande_package_hashes.json` (TRK `c24937fc...`); staged into sandbox CampoGrande only and hashes matched; full-closure audit clean (10,451/10,451 active texture refs, 0 unresolved/unproven2/missing/parse errors/material warnings, catalog `stock-gtr2-plus-e5-velopark-20261218`); no pre-existing CampoGrande.hat; E1-derived exact 3-line PLR (`c4ecbbc9...` -> `97f499e0...`, validation []) with original `6ae42ab9...` backed up to absolute path and restored exactly; unchanged driver `64794ad6...`; no stale process/X79/minidumps.
- **Attempt 2 execution:** practice selected `CIRCUIT: Campo Grande`; `CONTINUE` loaded converted track/session to `Game::Restart`/`PlayerFile::Restart` with **0 CUBE/TRK/material errors** (2026-12-18 `FL_PADDOCKGLOW` load failure fixed by 2026-12-18 closure/map/alias repair); fresh client `CampoGrande.hat` built (1,597,126 B, sha `dd83363d...`, 40,292 leaves/24,802 records, 0 degenerate/repeated/non-finite default safety problems, 5 needle leaves 0.0124%, max edge 75.73 m). **Then GTR2.exe crashed:** minidump `GTR2_1.1000-20261218-062333-212-216.dmp` (821,886,430 B, sha `570fd772...`), exception `0xc0000005` read address `0x54`, EIP `0x61d61f` (loaded GTR2.exe base `0x500000`, RVA `0x11d61f`, null-pointer `[edx+0x54]` deref with edx=0); trace 240 lines ends at `PlayerFile::Restart` with no `Game::Exit`; grid/afterdrive/cockpit/end screenshots byte-identical frozen frames. Driver launched but failed at setup `FAILURE reason=telemetry_invalid phase=setup detail=telemetry_mapping_ambiguous:[{'base': 122748928, 'name': ''}]` because game process had exited; no drive CSV/telemetry/full lap. Package hashes unchanged after run; PLR restored exact; 0 stale GTR2/prefix processes/X79; sandbox minidump removed after archive copy.
- **Classification/accounting:** post-load GTR2 client crash (not attempt-1 global-material/texture closure failure; not telemetry/harness false positive on a live game); root cause unresolved (client render/geometry/audio/HAT/content or Wine/DXVK state), needs offline postmortem. PASS criteria unmet -> FAIL; **FT-R2 2/<=2 spent, 0 remaining; no retry**; E1 4/<=4, E5 4/4, pit-in 4/4, E2 2/<=2, E4 1/<=2 PASS, FT-R1/R3 pending/unspent unchanged; converted CampoGrande/Formula Truck playability UNPROVEN; stage-2/alias/field-remap fidelity approximations remain. Evidence `runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/` (`summary.json`, preflight/audit/hashes/PLR/HAT/trace/logs/screenshots/minidump/`plr_restore_check.txt`); attempt-1 archive untouched; archive synced **2,313 entries / 1,024,047,512 bytes**; no push.


## 2026-12-18 offline crash triage — 2026-12-18 attempt2 post-load monitor-slot null deref (2026-12-18; no runtime launch)

- **Update from 2026-12-18 ACTIVE:** accepted 2026-12-18 FT-R2 attempt 2/<=2 FAIL and directed offline-only minidump/static-RE triage; no GTR2/Wine launch, no package/sandbox edit, no fresh budget; FT-R2 2/<=2 spent 0 remaining; E1 4/<=4/E5 4/4/pit-in/E2/E4/FT-R1/R3 unchanged.
- **Triage report:** `runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/crash_triage/crash_report.json` (+ `minidump_reader.py`); dump read in place, not copied/mutated. Exception `0xc0000005` read `0x54`, EIP runtime `0x61d61f`/static `0x51d61f` (GTR2.exe base 0x500000, delta +0x100000, RVA 0x11d61f); EDI=0x8046b0 (`[0x6fe28c]+0x4010`), EDX=0, EAX=0xa46868, stack returns 0x4338d9 (from 0x4338d4) and 0x4727fb.
- **Static RE:** `0x51d550` is state-5 session monitor 4-slot update called from 0x4338d4; `0x51d61d mov edx,[edi]; 0x51d61f mov eax,[edx+0x54]`; iterates 4 slots at static-driver `+0x4010` stride 0xfc, filling 4x0x64 records via 0x51cfe0 and pointer->+0x54-> (string at +0, byte +0x2c). All four slot pointers are null in the dump (0x8046b0 etc); same-slot readers 0x4665f3/0x527d8a guard null, 0x51d550 does not. No direct writer to displacement 0x4010 in GTR2.exe .text (6 raw xrefs all reads/lea) — populator/object type remains the open blocker.
- **Hypotheses/classification:** (1) engine/state population gap (most supported; null slot pointers, missing null check); (2) content GDB differences (`Filter Properties=FTruck *`, PitStopStrategies, Max Vehicles 34, missing PitOrder/NumberSharingPit/SettingsCopy/SettingsAI/grip keys) only correlational — E5 Velopark also had Filter Properties=StockV8 * and passed monitor/started driving with converted BMW; (3) Wine/DXVK timing race not fully excluded, harness click not cause (crash ~1.5s after Restart/HAT before click; gtr2.log only DXVK warn); (4) 2026-12-18 package stage2/alias/texture compatibility not implicated at load (0 material/CUBE errors, valid fresh HAT 1,597,126 B/40,292 leaves/0 default safety problems); (5) HAT invalid refuted.
- **Stop:** no evidence-backed safe content/config/script fix identified offline; no binary null-guard patch applied (prohibited); no runtime launch. Recommended next offline step: locate/populate monitor-slot writer/object type (static RE/dataflow including memcpy/team/session registration) or future user-authorized stock-monitor diagnostic dump; converted CampoGrande/Formula Truck playability UNPROVEN. Archive synced 2,315 entries / 1,024,083,256 bytes; no push.

## 2026-12-18 offline final N37 Formula Truck closure remediation (2026-12-18; no runtime launch)

Update from 2026-12-18 paused CampoGrande/crash runtime investigation with no fresh budget (2026-12-18 open monitor-slot/populator blocker preserved unchanged; FT-R2 2/<=2 spent 0 remaining; E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged) and directed bounded offline N37 remediation. Final 26-layout rebuild/audit with 57-entry shape-checked level-aware stage map + 14 explicit residual names + resolver v2 fallbacks: 26/26 TRK SHA match N37, 287,227/287,227 active texture refs resolved (0 unresolved), closure-clean 2/26 (CampoGrande, Jacarepagua2005); 24 layouts retain explicit shape-gap residuals. No GTR2/Wine launch, no runtime sandbox/package edit, no runtime budget change, no 2026-12-18 crash-evidence mutation; converted playability UNPROVEN; evidence `conversion-reports/tracks/formula_truck_track_closure_20261218/` (archive synced 2580 entries / 1,035,188,735 bytes).

## 2026-12-28 Gothenburg pit-assignment diagnostic — v2 blocked before launch

N18's corrected one-shot registration uses the unchanged stock Ferrari #03052
and exact Gothenburg input set. Its final shared-slot guard found an active
GTR2 runtime outside this task's ownership. Private process details were
inaccessible; no attach, signal, or other process action occurred. The
registered diagnostic did not launch and remains at **0 attempts consumed**;
the Xvfb instance started for this task was stopped. No new session, render,
telemetry, pit assignment, or playability evidence was collected. The
privacy-safe prelaunch record is archived under
`pit-assignment-gothenburg-breakpoint-v2-20261228/prelaunch_blocker.json`.
Retry this registration only when the shared runtime slot is idle and all
registered identity, environment, display and space checks pass. This Wine
guard result makes no native-Windows claim. Exact PE site coordinates and
prior-registration analysis are in `knowledge/topics/gtr2-runtime-re.md` and
`docs/format-findings.md`.

## 2026-12-28 Gothenburg diagnostic follow-up — v2 runner guard, v3/v4 Level 5 only

After v2's unrelated shared-runtime preflight block cleared, its single runner
invocation failed before creating GTR2: writing the task-owned sandbox
`Shovas.PLR` raised `PermissionError` because its mode was `0444`. The wrapper
attempt directory remained empty. No debugger attached. V3 preregistered one
fresh launch with only temporary owner-write permission; v4 was separately
registered after v3 exposed a `.text` mapping validation issue. Both sessions
reached `PlayerFile::Restart`, rendered 97.0% nonblack drive frames, produced
Ferrari telemetry, and had zero minidumps/CUBE errors. Both traces repeated
`No pit-spot assigned`; telemetry speed/gear were zero. These are Level 5
load/render observations, not movement, pit-in, playability, or native-Windows
acceptance.

GDB 17.2 attached in v3 and v4 but did not reach call-site byte checks. V3's
exact-path map filter returned no `.text` mapping at RVA `0x1000`; v4 searched
all parsed process mappings and still returned none. Neither installed a
breakpoint or captured a lookup result. The mapping cause is unresolved; no
unchanged retry is eligible. The PLR's exact original bytes/hash and mode
`0444` were restored after both runs. Full identity, criteria, logs, and
reconsideration requirements are in `knowledge/topics/gtr2-runtime-re.md` and
`docs/current-mission.md` §13.5; evidence is archived under the corresponding
v2/v3/v4 pit-assignment runtime directories. No native-Windows claim follows.

## 2026-12-29 Reiza converted-pair first-gear stalls (Wine Level 6)

The AMS `Velopark.trk`/`Velopark1.AIW` + Opala Rafael Ribeiro #19 and SCE
`Goiania.trk`/`Goiania.AIW` + StockV8 Diego Nunes #70 pairs each passed a fresh
Wine 11.22/DXVK/NVIDIA Level 5 load/render gate with the intended converted
car, nonblack drive view, fresh HAT, zero minidumps and zero CUBE errors.
The historical-preset `gtr2_drive_linux.py` Level 6 attempt then stalled at
first-gear engagement in both cases: Opala idle 1,010→277 rpm, SCE idle
866→117 rpm, with zero sustained movement or completed laps. Telemetry
identity and PLR preflight were valid; both runs reported `FROZEN_EVENTS=0`
and `UNRESOLVED=0`. The source-preserved Opala engine has low idle
`IdleRPMLogic=(810,1190)` and `StarterTiming=(3.9,0.8,1.3)`; the driver
currently releases clutch from .9→.6→.2 and applies only .45→.25 throttle
through the shift. This comparison suggests a launch-control mismatch but
does not prove it. SCE additionally emits the same `Bad engine launch range`
warning seen in its older Level 5 trace and has converted
`LaunchRPMLogic=(8100,2250)`; its causal role remains unknown.

Before these runs, `validate_plr_profile()` incorrectly required equal TRK
and AIW stems, rejecting the archived passing AMS profile. It now validates
the explicit AIW path, selected track location and presence, with a synthetic
wrong-layout regression. Focused quick 5/5 and normal 867/867 passed. The
two registered short probes reached first gear with clutch fully in. The
first aliased its throttle pulse at 50 ms control cadence; the second
confirmed measured throttle above 0.3 before release but aborted at 5,504
rpm because its dropout guard also fired during intentional RPM-feedback
throttle-off. Measured clutch remained 1.0 and motion was only 0.03 m, so
neither probe tested a loaded release. Do not repeat the probes unchanged or
alter source physics from these results. A new condition would need to
distinguish intentional throttle-off from input loss and prove measured
clutch release. Evidence and current plan:
`docs/current-mission.md` §13.5 and sibling archive directories
`runtime-evidence/ams-velopark-opala-level6-20261229/` and
`runtime-evidence/sce-goiania-stockv8-level6-20261229/`, plus both
`ams-velopark-launch-probe*20261229/` archives. No native-Windows
or source-fidelity promotion follows.
