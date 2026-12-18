# Runtime validation status (historical chronological log, 2026-11-27 onward)

> **Current status (updated 2026-12-18):** for the current working setup start
> with **`docs/gtr2-wine-runtime-quickstart.md`** (standalone Wine 11.22
> modern-WoW64 + Vulkan + DXVK v3.2; read-only check
> `tools/gtr2_wine_env.py --check`). This file is a historical experiment log;
> early "no client session/driving" and Wine 11.21/UMU-Proton findings below
> were superseded by later standalone Wine 11.22 evidence (15/15 probes, stock
> E1 full-lap PASS, converted-car/stock-track E4 PASS, E5 FAIL, FT-R2
> 2/<=2 crash blocker; Wine runtime, not native Windows). The 2026-12-16
> standalone GTR2Config probe verified dialog render only (4,083 colors), not
> interactive save/cancel/clean-exit; the 2026-12-02 save/cancel notes below are
> historical 11.21/no-hardware evidence.

Historical goal: observe GTR2 actually loading converted content. Historical
status at the time of the early log: **partial** —
`GTR2Dedicated.exe` ran a full session consuming converted TRK/AIW, and the old
Wine 11.21 `GTR2.exe` reached a D3D context without entering a client session.
Earlier notes here about "D3D window creation fails" were superseded by the
persistent-Xvfb and `VIDEOMODE` findings below and later runtime evidence.

> **2026-12-16 scope note:** this file is a chronological experiment log; early
> entries (and the 2026-11-27 statements about no client renderer/input route)
> describe the then-current Vulkan-disabled Wine 11.21 configuration. Later
> Wine/Proton configurations on this host reached menus, cockpits, completed
> laps and pit-in (`docs/status-handoff.md`). The later UMU-Proton GDI fault is
> configuration-specific (`docs/runtime-fault-debugging.md`). A standalone
> Vulkan-enabled Wine 11.22 build and capability probes are documented in
> `docs/wine-runtime-bootstrap.md` / `docs/windows-dependency-classification.md`.
> Do not use a Wine-specific failure here to conclude native Windows is required.

For the canonical current end-to-end setup, see `docs/gtr2-wine-runtime-quickstart.md`; `docs/wine-runtime-guide.md` and this log are historical.

## Environment discovered

- Wine **11.21** at `~/wine/bin/wine` (not on PATH by default).
- Existing prefix `~/.wine`, `winetricks` at `old-tmp-files/winetricks`.
- Network access available; winetricks cache at `~/.cache/winetricks/`.
- `Xvfb`, `7z`, `gdb`, `objdump`, `radare2` available. No `cabextract`,
  no system `wine` on PATH.

## Blockers resolved

1. **No Wine on PATH** — use `export PATH=~/wine/bin:$PATH`.
2. **`mfc100.dll` missing** (needed by `Net_dedicated.dll` →
   `GTR2Dedicated.exe`). `winetricks vcrun2010` downloaded the redistributable
   but failed at a regedit step. Extracted the DLL manually:
   - `7z x -y <vcredist_x86.exe> -oout '././././vc_red.cab'`
   - `7z x -y out/vc_red.cab -odlls '*mfc100*'`
   - copy `F_CENTRAL_mfc100_x86` to
     `~/.wine/drive_c/windows/{system32,syswow64}/mfc100.dll`
   (Earlier PHS research needed MFC42 for GTL's Net.dll; that is a different
   blocker. GTR2's own EXEs import no MFC at all.)

## What now works

`wine GTR2Dedicated.exe -h` starts, resolves all DLL imports, and:

- enumerates `GAMEDATA\Championships\Custom\*.gdb` (40+ files),
- opens every `GAMEDATA\LOCATIONS\<track>\<event>.gdb` and `.trk`
  (verified for Anderstorp, Barcelona, Brno, Donington, Dubai, Enna, Estoril,
  Hockenheim, Imola, Magny-Cours, ...),
- enumerates `GAMEDATA\LOCATIONS\HAT_Dedicated\` and all `.hat` filenames.

This is a real runtime consumer check: files our converters emit (`.trk`,
`.gdb`, `.hat`) are exactly the ones the engine opens/enumerates. The
`validate_gtr2_tree()` placement rule for `.hat` agrees with the observed
`HAT_Dedicated` enumeration.

Reproduce:

```
cd ../GTR2Steam
export PATH=~/wine/bin:$PATH WINEPREFIX=~/.wine
WINEDEBUG=+file timeout 60 wine GTR2Dedicated.exe -h > trace.txt 2>&1
grep -oE 'CreateFileW L"[^"]*GAMEDATA[^"]*"' trace.txt | sort -u
```

## Remaining blocker

Direct3D window creation fails under Xvfb:

```
err:d3d:wined3d_caps_gl_ctx_create Failed to create a window.
err:d3d:wined3d_adapter_gl_init Failed to get a GL context for adapter ...
```

Tried: `xvfb-run` with 1024x768 and 1280x1024, `LIBGL_ALWAYS_SOFTWARE=1`,
`GALLIUM_DRIVER=llvmpipe`, `MESA_GL_VERSION_OVERRIDE=3.3`, Wine DLL overrides
(disabling d3d9 breaks imports, so not viable). The environment's DRI3/EGL
setup does not provide a GL context to Wine.

## Decisive control: minimal D3D9 program fails identically (2026-11-27)

To rule out a GTR2-specific problem, a standalone 12-line D3D9 program was
compiled with `wineg++` against Wine's own headers and run under Xvfb:

```cpp
#include <windows.h>
#include <d3d9.h>
int main() {
    LPDIRECT3D9 d = Direct3DCreate9(D3D_SDK_VERSION);
    if (!d) return 1;
    D3DPRESENT_PARAMETERS p = {};
    p.Windowed = TRUE;
    p.SwapEffect = D3DSWAPEFFECT_DISCARD;
    IDirect3DDevice9* dev = 0;
    HRESULT hr = IDirect3D9_CreateDevice(
        d, D3DADAPTER_DEFAULT, D3DDEVTYPE_HAL, GetDesktopWindow(),
        D3DCREATE_SOFTWARE_VERTEXPROCESSING, &p, &dev);
    return hr == D3D_OK ? (dev ? 0 : 2) : 3;
}
```

```
wineg++ d3dtest.cpp -o d3dtest64.exe -ld3d9   # succeeds
xvfb-run -a wine d3dtest64.exe                 # exit 3
```

It fails with the **same** errors as GTR2Dedicated.exe:
`nodrv_CreateWindow L"The explorer process failed to start"` and
`wined3d_caps_gl_ctx_create Failed to create a window`. A 32-bit build was
not possible (`gnu/stubs-32.h` missing), but Wine is a WoW64 build with a
single shared wined3d, so the 64-bit control exercises the same code path.

**Conclusion:** the D3D failure is entirely environmental (Wine's window/GL
driver in this container), not a property of GTR2 or of any converted file.
No amount of conversion work can resolve it; see the unblock list below.

## What would unblock full runtime validation

- A working X server with Mesa software rendering that Wine can bind to
  (`glxinfo -B` currently unavailable), or
- Wine built with Vulkan/D3D support (this build reports built without
  Vulkan), or
- A headless loader / standalone track validator that consumes the same
  `.gdb`/`.trk`/`.hat` parsing path without D3D.

## Important caveat

File enumeration/reading is **not** in-game acceptance. Distinguish:
structural validity (our offline validators), semantic compatibility (field
meaning), runtime loading (files opened), visual correctness (rendering), and
functional in-game acceptance (driving). This setup reaches only the third.

## Additional D3D experiments (2026-11-29)

- `glxinfo -B` under Xvfb reports Mesa llvmpipe 26.1.1, OpenGL 4.6, direct
  rendering — so X/Mesa itself works. Wine still reports
  `wined3d_caps_gl_ctx_create Failed to create a window` at 16/24/32-bit
  depths, with or without `LIBGL_ALWAYS_SOFTWARE`/`GALLIUM_DRIVER=llvmpipe`.
- Only x86_64 `libGL.so.1` is installed. The i686 Mesa RPMs were downloaded
  and extracted locally (`dnf download --arch i686 mesa-libGL mesa-dri-drivers`
  + `rpm2cpio`), but `mesa-libGL.i686` provides only `libGLX_mesa.so.0`,
  not `libGL.so.1`; passwordless `sudo` is unavailable for a system install.
- Wine is a WoW64 build (i386-windows DLLs, x86_64-unix .so), so a 32-bit GL
  library may not be the issue. A virtual-desktop `explorer /desktop=` launch
  failed with `ShellExecuteEx failed: Module not found`.
- **What would unblock:** a Wine build with working wined3d window creation,
  or a headless loader that consumes `.gdb`/`.trk`/`.hat` without D3D.

## Runtime progress: GL context now works, device creation still fails (2026-11-27)

A follow-up control refined the earlier "purely environmental" conclusion.
The decisive difference is **how the X display is provided**: `xvfb-run -a
wine ...` did not propagate `DISPLAY` into the Wine processes reliably, so
`winex11.drv` never initialised and `nodrv_CreateWindow` fired. A persistent
Xvfb plus an explicit x11 driver setting gets much further:

```sh
export PATH="$HOME/wine/bin:$PATH"
export WINEPREFIX=${TMPDIR:-/tmp}/opencode/winefresh
wineboot -i
wine reg add 'HKCU\Software\Wine\Drivers' /v Graphics /t REG_SZ /d x11 /f
Xvfb :77 -screen 0 1280x1024x24 &
DISPLAY=:77 LIBGL_ALWAYS_SOFTWARE=1 wine d3dtest64.exe
```

Verified results:

- `wined3d_guess_card` now reports
  `GL_RENDERER "llvmpipe (LLVM 22.1.8, 256 bits)"` — a **real GL context is
  created**, so the old `wined3d_caps_gl_ctx_create Failed to create a window`
  blocker is a *configuration artifact*, not an intrinsic container limit.
- `Direct3DCreate9` succeeds, but `IDirect3D9_CreateDevice(...D3DDEVTYPE_HAL,
  D3DCREATE_SOFTWARE_VERTEXPROCESSING...)` still returns a failure HRESULT
  (control exit 3) and emits repeated `err:seh:call_seh_handlers invalid frame`
  messages from wined3d/WGL. With a real `CreateWindowA` window the control
  hangs instead. `GALLIUM_DRIVER=softpipe`, GL-version overrides and
  `MESA_LOADER_DRIVER_OVERRIDE=swrast` did not get past this.
- **The SEH failure was specific to the minimal control program, not to
  GTR2.** Running the real `GTR2Dedicated.exe -h` under the same setup (after
  copying `mfc100.dll` into the fresh prefix) gives exit 124 from a 75-second
  timeout — i.e. the process **stays alive** — with a working llvmpipe GL
  context and **zero** `invalid frame` SEH errors. The minimal control's
  `GetDesktopWindow()`/window path, not wined3d itself, triggered the crash.

## GTR2Dedicated now reaches a D3D-initialised, GameData-loaded state (2026-11-27)

```
cd ../GTR2Steam
export PATH="$HOME/wine/bin:$PATH"
export WINEPREFIX=${TMPDIR:-/tmp}/opencode/winefresh          # fresh prefix, Graphics=x11, mfc100.dll
DISPLAY=:77 LIBGL_ALWAYS_SOFTWARE=1 \
  WINEDEBUG=+file timeout 75 wine GTR2Dedicated.exe -h > trace.txt 2>&1
```

Observed:

- `wined3d_guess_card` with `GL_RENDERER "llvmpipe (LLVM 22.1.8, 256 bits)"`;
  **no** `wined3d_caps_gl_ctx_create` failures and **0** SEH frame errors.
- **958** distinct GameData paths opened, including **83 `.gdb`** and
  **34 `.trk`** files across the stock tracks (e.g.
  `GAMEDATA\LOCATIONS\Anderstorp\3ANDERSTORP.trk`).
- `HAT_Dedicated` is enumerated via directory scans.

This promotes the earlier file-trace check from a pre-D3D state to a
**D3D-initialised runtime consumer check**: the engine opens exactly the
`.gdb`/`.trk` files our converters emit, with graphics up. It is still **not**
in-game acceptance — no converted track has been selected for a session, and
the dedicated-server configuration schema (`DedicatedServer.ini`, `TrackName`,
`SessionRace`, ...) is not yet established. **Precise unblock:** determine the
dedicated-server session configuration needed to actually load and race a
converted track, then observe whether it accepts the converted files.

## Dedicated-server configuration and UI automation (2026-11-27)

Extracted from `GTR2Dedicated.exe` strings and verified against the running
process:

- The config file is **`UserData\DedicatedServer.ini`** (not the game root).
  Its schema is `[SETTINGS]` with keys `GameDatabase`, `RaceName`,
  `MaxPlayers`, `LobbyBroadcast`, `UniqueLobbyUsername/Password`,
  `SessionRace{,Laps,Mins}`, `SessionWarmup{,Mins}`,
  `SessionQualify1/2{,Mins}`, `SessionPractice1/2{,Mins}`,
  `EnableCollisions`, `DifficultyMode`, `SkipFormation`, `RaceStart`,
  `StartHour`, `DamageMultiplier`, allow/assist flags, `Weather`,
  `RainAmount`, `FlagRules`, `ConnectionType`, `UploadSpeed`, `DSFM`, plus a
  `[TRACKS]` section header. A sandbox with symlinked game files confirmed
  the engine opens this exact path (`CreateFileW L"UserData\\DedicatedServer.ini"`).
- Changing `GameDatabase` to a nonexistent file, and adding plausible
  `[TRACKS]` entries (`0=`, `1=`, `Track0=`), produced **identical** startup
  file traces (same 34 `.trk` / 83 `.gdb` opens, 0 SEH errors). The ini is
  read but does not by itself select a track at startup; the bundled
  `Support/GTR2_dedicated_server.txt` says track/session changes come from
  the server's **Next Event / Next Session** buttons or client votes.
- The native UI is fully reachable from Wine. `EnumWindows`/`EnumChildWindows`
  finds the `#32770` "GTR2 Dedicated Server" wizard with pages for
  mode/class, **"Available Events:" / "Selected Events:"** (ListBox id 1003
  has 34 items), server options, and race assists. `SendMessage(h, BM_CLICK)`
  works: clicking `+`, `Next`, `Next`, `Start` advanced the wizard and a
  `Afx:...:0 "Socket Notification Sink"` window appeared (network up).
- **Still not a race session:** after `Start`, file tracing shows the same
  34 `.trk` opens and **zero `.mas`/`.gtr`** archive opens, so no converted
  track's geometry was loaded.

**Correction to the "owner-drawn" hypothesis (2026-11-27):** the event
ListBox entries are ordinary **UTF-16LE strings**. `LB_GETTEXT` via
`SendMessageA` truncates at the first NUL byte of the UTF-16 code unit, which
produced the misleading single letters (`A`, `B`, `D`, ...). Dumping raw item
bytes and decoding as UTF-16LE yields all 34 stock event names: Anderstorp,
Barcelona, Brno GP, Donington, Enna Pergusa, Estoril, Hockenheim, Imola,
Magny-Cours, Monza, Oschersleben, Spa-Francorchamps, Valencia, Dubai and
Zhuhai variants. `LB_GETITEMDATA` is 0 because no per-item data is attached,
not because the control is owner-drawn.

**Unblock:** selecting an event is still unresolved. `LB_SETCURSEL`,
`LB_SETSEL`, `WM_COMMAND/LBN_SELCHANGE`, `BM_CLICK` on `+`/`>>`, and real
mouse clicks on both the item and the button all left the "Selected Events"
ListBox (id 1000) empty. Either the commit message is different or those
controls belong to a hidden wizard page. Once an event is committed and a
session starts, check whether GTR2 opens the converted `.mas`/`.gtr` members
and accepts them; alternatively connect a game client and use its Chat vote
buttons.

Sandbox recipe (keeps the read-only install untouched): create a directory of
symlinks to the GTR2 files, add `UserData/DedicatedServer.ini`, and run
`wine GTR2Dedicated.exe` from there under the persistent Xvfb setup.

## Converted rF1 track files in a live session (2026-11-27)

A sandbox (`${TMPDIR:-/tmp}/opencode/gtr2conv`) was built with symlinks to all stock GTR2
files, except that `GameData/Locations/Anderstorp` held the converted Joesville
tree: `3ANDERSTORP.trk` and `3ANDERSTORP.AIW` were replaced with the converted
rF1 versions, and the converted `JoesVille_Speedway*.gtr` /
`commonmaps.gtr` archives were placed beside them. A `Joesville` alias
directory made the converted TRK's `SearchPath=GameData\Locations\Joesville`
resolvable. The dedicated-server wizard was driven to `Start` as above.

Verified with `WINEDEBUG=+file`:

- The engine **opened the converted TRK** from the converted search path:
  `CreateFileW L"GAMEDATA\\LOCATIONS\\Joesville\\3ANDERSTORP.trk"`.
  No SEH errors occurred.
- It **enumerated** the converted archives (`FindNextFileW returning
  L"JoesVille_Speedway.gtr"`, `..._map.gtr`) but **did not open them**; the
  only `.gtr` files actually opened were shared stock archives
  (`CREW.GTR`, `STEX.GTR`, `TEAMMAPS.GTR`, `SKIES_*.GTR`).
- The server then advanced through the other 34 stock events (e.g. Hockenheim
  car files were loaded), so the substituted event was exercised only during
  initial load.

This is the first time **converter output** was consumed by a D3D-initialised
GTR2 process: the converted `.trk` was found and opened, with no crash. It is
still not geometry acceptance — the converted mesh archives were enumerated
but not loaded, which is consistent with a dedicated server not needing track
meshes for rendering.

**Unblock:** confirm whether the dedicated server ever loads track mesh
archives (a client-rendered session may be required), and whether `MASFile`
resolution in converted TRKs needs stock archive names. Then check whether a
client accepts the converted geometry.

## Full game client: D3D works, VRAM gate blocks session (2026-11-27)

`wine GTR2.exe` under the same persistent-Xvfb / x11 / llvmpipe setup starts
and creates a D3D device (`wined3d_device_set_software_vertex_processing device
014653A0`, 0 SEH errors), but stops at a `#32770 "GTR2 Configuration"` dialog
containing `Insufficient video memory detected. A minimum of 32 MB of free
video memory required.` Clicking `OK` leaves the dialog up; no session starts.

Tried without success:

- setting `VIDEORAM=256` in a local copy of `Config.ini` (the stock file has
  `VIDEORAM=-52`; the game recomputes it from D3D-reported VRAM);
- Wine registry `HKCU\Software\Wine\Direct3D\VideoMemorySize = 512`;
- `LIBGL_ALWAYS_SOFTWARE=1` with llvmpipe (already required for any GL context).

**Unblock:** a renderer that reports >=32 MB of video memory to D3D
(`IDirect3DDevice9::GetDeviceCaps` / `D3DCAPS9`, likely from wined3d's GL
renderer), or a code-level bypass of this configuration gate. Until then the
client path cannot load any track — converted or stock — so the dedicated
server remains the only runtime harness that reaches a session.

## Converted track accepted in a completed dedicated-server session (2026-11-27)

A controlled substitution proved the engine **parses converter output**, not
just opens the file:

- Sandbox `GameData/Locations/Hockenheim/NTHockenheim.trk` and
  `NTHockenheim.AIW` were replaced with the converted rF1 Joesville TRK/AIW;
  converted `.gtr` archives were placed beside them.
- The dedicated server was driven to `Start` and **completed a Practice1
  session**, writing `UserData/Log_Dedicated/Results/Probe_..._Practice1.txt`
  with `Scene=GAMEDATA\LOCATIONS\Hockenheim\NTHockenheim.TRK`,
  `AIDB=...NTHockenheim.AIW` and **`Track Length=656.6953`**.
- The stock Hockenheim GDB declares `Length = 2.294 mi/3.692 km`, and an
  earlier unmodified session wrote `Track Length=3685.7964`. The converted
  Joesville GDB declares `Length = .656 KM / .41 Miles`. The change to
  656.6953 m therefore comes from the **converted track files**, proving the
  engine consumed and used them. Zero SEH errors.

This is the first **game-accepted** consumption of converter output: a real
GTR2 process ran a full session using converted rF1 TRK/AIW data. Limits:
the dedicated server still did not open the converted `.gtr` mesh archives
(only `CREW.GTR`/`STEX.GTR`/`TEAMMAPS.GTR` were loaded), so **geometry
acceptance remains unverified**, and the client path is still blocked by the
VRAM/crash issue above.


## Dedicated server never loads track meshes — control (2026-11-27)

Decisive control for the "converted `.gtr` files are only enumerated" result:
with the **stock** `NTHockenheim.trk`/`.AIW` restored, a completed
Practice1 session again opened only `CREW.GTR`, `STEX.GTR`,
`TEAMMAPS.GTR`, `SKIES_*.GTR`. It never opened the stock `NTHockenheim.gtr`
(16 directory-enumeration mentions, zero `CreateFileW`). Therefore the
absence of converted `.gtr` opens is a property of the **dedicated server
harness** (which needs no rendered track geometry), not a defect in the
converted archives or their `MASFile` references.

**Unblock:** geometry acceptance cannot be tested with `GTR2Dedicated.exe`
at all; it requires a client-rendered session, which is currently blocked by
the post-config crash after the VRAM-gate bypass. Do not spend further time
adjusting converted `MASFile`/`SearchPath` lines for the dedicated server.

## Sandbox incident and repair (2026-11-27)

During the Hockenheim substitution, the sandbox event directory was a symlink
into the read-only `GTR2Steam` install. `rm`/`cp` therefore modified the stock
`NTHockenheim.trk` and `.AIW` in place, and the attempted restore created
self-referential symlinks (`ELOOP`). The damage was detected by the normal
test suite (`test_aiw_parse_from_reference_corpus`: 58 != 59; two
`test_gtl_to_gtr2` failures). Both files were restored from the independent
local install at `/vmhost-smbofficelinux/home_ollama/GTR2-Steam-231208/`;
the full normal suite passes again. Byte-identity with the previous copies is
not guaranteed, and no further experiments should mutate symlinked corpus
paths.


## Client crash diagnosis (2026-11-27)

`WINEDEBUG=+seh` on the patched-client run shows the fatal exception:
`EXCEPTION_ACCESS_VIOLATION` at `0x59D46C` (GTR2.exe RVA `0x19D46C`),
reading address `0x8`, i.e. a null pointer returned by `call 0x5FD1B0`
at `0x59D45F` and dereferenced unchecked by `mov edx,[eax+0x8]`
(`0x5FD1B0` looks up an element in an array at `this+0x120` and returns
NULL when out of range). The crash happens after the VRAM-gate patch and
`OK`, before any session files are opened.

A minimal patch of a **temporary sandbox copy** of `GTR2.exe` (file offset
`0x19C86C`, `8b 50 08` -> `31 d2 90`, skipping only that dereference) made
the process exit quietly with no session and no `.gtr` opens — so the crash
is one symptom of a broader D3D/renderer capability mismatch, not a single
fixable instruction. Original game binaries were not modified.

**Unblock:** a renderer supporting the D3D capabilities GTR2 expects (working
Vulkan/Wine or native Windows reference). Do not continue binary-patching on
llvmpipe; the 2026-12-16 standalone Wine 11.22 + DXVK path resolves this.

## Client crash call-site detail (2026-11-27)

`0x59D450` dereferences the result of `0x5FD1B0(this, index)` without a
null check. Static call sites show the index comes from the global at
`0x6FCD44` (`0x59EB8E` -> push eax -> `0x59D450`, and the getter at
`0x59D4D0`), against a lookup object at `0xF3A468`. Under llvmpipe that
lookup returns NULL, so the game crashes during graphics setup. No write to
`0x6FCD44` appears in static code, so the value is set through an imported
/path imported table; identifying which capability it represents would need
dynamic tracing in a working renderer. Binary patching is not a productive
route here.


## Config sweep for the client crash — negative (2026-11-27)

Tried `SHADERLEVEL` 0/1/2 and `VIDEODRIVER` 0/1 in a real sandbox copy of
`Config.ini` (with the VRAM gate already bypassed). Every combination still
crashed after `OK`; `VIDEODRIVER=1` merely left the crash dialog on screen.
So the null lookup at `0x59D46C` is not selected by those user settings.
This closes the simple config route; a working renderer remains the unblock.


## Alternate renderer zink — negative (2026-11-27)

`GALLIUM_DRIVER=zink` with lavapipe
(`VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.x86_64.json`) gives
`GL_RENDERER "zink Vulkan 1.4(llvmpipe ...)"` and a D3D device, but GTR2.exe
still ends at `GTR2 1.1000 has crashed` before any session. No new capability
path was found; Wine itself reports "built without Vulkan support" as before.


## Safe sandbox builder (2026-11-27)

`runtime_sandbox.build_sandbox()` codifies the historical substituted-file
workflow: every ancestor of a substituted path becomes a **real directory**,
root `Config.ini` is materialized as a **real copy** (never a symlink into the
read-only install), the whole `UserData` tree is materialized recursively as
real directories/files (stock profiles/logs copied, never symlinked) with a
`DedicatedServer.ini` written from the verified key schema, and untouched files
elsewhere remain symlinks. `assert_no_mutable_symlinks()` checks `Config.ini`,
`UserData` recursively (including all descendants), substituted paths/ancestors
and optional extra mutable paths; the CLI exits nonzero if mutable symlinks
remain. Verified that the stock install is
untouched, substituted bytes/Config.ini copies land in the sandbox, and siblings
remain symlinks. **Client/GTR2Config caveat:** this helper still symlinks other
untouched files, so use the canonical full-copy scratch sandbox in
`docs/gtr2-wine-runtime-quickstart.md` for client/GTR2Config runs. CLI:
`python3 runtime_sandbox.py GAME_DIR TARGET --substitute REL=FILE`. Unit tests:
`tests/test_runtime_sandbox.py`.


## Reproduced with the safe sandbox builder; Boot Client negative (2026-11-27)

Using `runtime_sandbox.build_sandbox()` (all substituted files in real
directories, `assert_no_mutable_symlinks()` empty), the converted Joesville
TRK/AIW plus converted `.gtr` files were substituted into the Hockenheim
event. A driven dedicated-server session again wrote a Practice1 result with
`Scene=...NTHockenheim.TRK` and **`Track Length=656.6953`**, confirming the
partial runtime acceptance is reproducible with the safe workflow.

Clicking the server UI's `Boot Client` button produced no client track
loaded: the only `.gtr` opens remained shared archives (`CREW`, `STEX`,
`TEAMMAPS`, `SKIES_*`), with 0 SEH errors. So the built-in client-boot path
does not provide geometry acceptance either.


## CLIENT STARTUP CRASH ROOT CAUSE FOUND — VIDEOMODE (2026-11-27)

Dynamic tracing with `winedbg --gdb` (breakpoint `0x59D46C`, hardware
watchpoint on `0x6FCD44`) found the actual producer of the failing index:

- at the crash `eax = 0` (lookup result), and `0x6FCD44 = 2`;
- a hardware watchpoint caught `0x6FCD44` being written from `0x41D754`,
  where `0x41D735` calls a config parser with the literal key **`VIDEOMODE`**
  (`0x66D2B8`) and stores the parsed value;
- the lookup is in `TvOverlayMan::CreateOverlays` (`0x59D450`) against the
  list at `global + 0x120`; the list has no entry for index 2, so the
  unchecked `mov edx,[eax+0x8]` at `0x59D46C` faults.

**This was a configuration artifact, not a Wine/D3D capability deficit.**
Controlled sweep with the VRAM gate already bypassed:

```
VIDEOMODE=0  -> process alive, top window: CUBERealtime 'GTR2'   (WORKS)
VIDEOMODE=1  -> process alive, top window: CUBERealtime 'GTR2'   (WORKS)
VIDEOMODE=2/3/4/8 -> crash at 0x59D46C
```

With `VIDEOMODE=0` the client opens `GFX.GTR`, `UIASSETS.GTR`, and the
`UIDATA\GTR2*.GTR` UI archives, enumerates all GameData GDBs, and renders a
`CUBERealtime` window (textures are blank under llvmpipe, but the UI tree and
file loads work). `runtime_sandbox.patch_client_config()` applies this fix
deterministically. Earlier config sweeps varied `SHADERLEVEL`/`VIDEODRIVER`,
never `VIDEOMODE`, so this lever was previously missed.

**Next:** navigate the client UI (or connect it to the dedicated server) to
load a session and check whether converted track `.gtr` archives open.


### Client UI state after the VIDEOMODE fix (2026-11-27)

The client reaches a full-screen `CUBERealtime` "GTR2" window and opens the
UI archives (`GFX.GTR`, `UIASSETS.GTR`, `UIDATA\GTR2OPTIONS*.GTR`,
`UIDATA\GTR2TEXTOPTIONS.GTR`) plus all GameData GDBs, with 0 SEH errors.
Screenshots via `DISPLAY=:77 import -window root` show menu layouts as gray /
pale rectangles with no readable text (font/texture rendering under
llvmpipe), so menu items cannot be identified visually. Coordinate mouse
clicks and synthetic Enter/arrow keys did not produce a session in the
screen locations tried; one transition from the initial splash to a menu did
occur but could not be attributed conclusively to a click.

**Unblock for geometry acceptance:** identify the client menu bindings (from
`UIDATA` assets, GTR2 UI documentation, or a working renderer where text is
readable), or connect the client to the already-working dedicated server over
the network, then drive a session and check for track `.gtr` opens. The
startup crash itself is solved and should not be re-investigated.


### UI text diagnosis (2026-11-27)

`WINEDEBUG=+seh` on menu navigation shows repeated
`fixme:d3dx:d3dx_load_pixels_from_pixels Unhandled filter 0x4` (trilinear)
from Wine's d3dx9 implementation. This explains the blank white/grey menu:
UI textures are loaded but filtered/failed through an unsupported path.
`TEXDETAIL=0`/`OBJDETAIL=0` did not change it. No native Microsoft
`d3dx9_41.dll` exists in any local corpus (only Wine's own built-ins).

**Unblock for readable UI:** a native d3dx9 DLL or a Wine d3dx build handling
filter 0x4, then repeat XTEST menu navigation. XTEST (`XTestFakeButtonEvent`
via native X11) works and changes menu screens; synthetic `mouse_event`
inside Wine did not. `+connect 127.0.0.1` and `RUNBENCHMARKS=1` did not
auto-start a session.


### Native d3dx9_41.dll test (2026-11-27)

Downloaded Microsoft's freely redistributable `directx_Jun2010_redist.exe`
(~96 MB) and extracted `Mar2009_d3dx9_41_x86.cab` to obtain the genuine
`d3dx9_41.dll` (4.0 MB). Installed it only into the sandbox Wine prefix
(`system32` and `syswow64`) with `WINEDLLOVERRIDES='d3dx9_41=n'`.

Result: the client still starts with `VIDEOMODE=0` and the
`Unhandled filter 0x4` fixmes drop from 29 to **0**, proving the native DLL
is used. The menu text is nevertheless still blank rectangles, so the filter
fixme was not the sole cause of unreadable UI. XTEST clicks and XTEST key
events changed menu layouts but did not reach a session or open any track
archives (`.gtr` opens stayed at the same 8 UI archives).

**Unblock unchanged:** identify the actual menu control path (readable UI on
a working renderer, UI layout definition, or a network/console entry point)
before client-side geometry acceptance can be tested.


## UI element table found (2026-11-27)

GTR2.exe contains an 869-entry table of UI element name pointers at file
offset `0x2E53E0` (VA `0x6E61E0`), including
`APP_Button_GameModeSelect_QuickRace`, `_Practice`, `_GrandPrix`,
`_Championship`, `_TimeTrial`, `_DrivingSchool`, `_Multiplayer`. A function at
`0x4C21F0` compares a supplied name against this table (869 strcmp calls,
limit `0x365`) and dispatches through a jump table at `0x4CD57C`. This gives
a concrete implementation handle for future UI automation: resolve a named
element to its ID, then find/invoke its activation handler, instead of blind
coordinate clicking. Winedbg can breakpoint this function (it is hit
repeatedly during startup), so click-driven hits can be distinguished with an
auto-continue command sequence.


### QuickRace UI element dispatch detail (2026-11-27)

The name-to-ID function's jump table at `0x4CD57C` maps index 75
(`APP_Button_GameModeSelect_QuickRace`) to handler `0x4C3B3F`: it allocates a
280-byte object, stores `0x28` at `[obj+0x18]`, calls `0x4CF1D0(obj, 2)`, and
returns it. `0x4CF1D0` installs vtable `0x68B954` and stores the value `2` at
`[obj+0x114]`; neighbouring buttons use similar constructors. This is the
element **factory**, not the click action — calling it would only construct a
button. The activation handler is likely a separate virtual method on that
vtable, so future automation should locate the vtable slot invoked on mouse
release rather than the factory.


### QuickRace vtable slot0 test (2026-11-27)

The QuickRace button's vtable differs from a generic button only in slot 0
(`0x4D0C10` vs `0x4CF220`); all other slots are identical. A breakpoint at
`0x4D0C10` with auto-continue across startup, followed by XTEST clicks on
menu regions, recorded **0 hits**, so slot 0 is not the mouse-release
activation path (likely a constructor/destructor). No usable activation
handler was found by this route.


### UI input method audit (2026-11-27) — no session entry

- `WINEDEBUG=+dinput` shows the game polls DirectInput devices, but only a
  mouse enumeration line appears; XTEST button events do not produce visible
  DirectInput button-state activity.
- Direct `PostMessage(WM_LBUTTONDOWN/UP)` to the `CUBERealtime` window
  changes the screenshot hash, but moving the mouse away changes it again —
  so the changes are hover/animation, not stable navigation.
- Command-line tokens found in GTR2.exe: `-JoinMoRe`, `+auto`, `+dedicated`,
  `+password "`. Running `GTR2.exe +auto` still opens only UI archives (8
  `.gtr` files) with no track session and 0 SEH errors.
- Breakpoints on four shared UI vtable slots after startup recorded 0 hits
  on XTEST clicks.

**Conclusion (historical 2026-11-27 config):** no input/automation route found
so far reached a session with the Vulkan-disabled Wine 11.21 build. A readable
renderer under a working Vulkan/Wine configuration (or native Windows as a
separate reference) was the unblock; standalone Wine 11.22 now passes that renderer
check (see top scope note).



## 2026-12-02 host re-check (same local blocker)

On the current host a discrete GPU is available (`vulkaninfo --summary`:
NVIDIA GeForce GTX 1060 6 GB, Vulkan 1.4.341, proprietary driver 580.196.07;
`/dev/dri/card0`), but this does **not** unblock client acceptance locally:

- `~/wine/bin/wine --version` is still `wine-11.21`, documented in
  `docs/wine-runtime-guide.md` as built without Vulkan support.
- A readable **32-bit Vulkan ICD** does exist in a Steam runtime tree
  (`.../steamrt4/.../lib/i386-linux-gnu/libvulkan.so.1.4.309`) and **DXVK**
  (`d3d9.dll`) inside a readable **GE-Proton 11.15** tree, but no 32-bit ICD is
  installed in this account and this Wine build still has no Vulkan support.
- The **working** GE-Proton 11 + DXVK + native `d3dx9_41` stack lives in
  another account's directory and is **not reproduced** here: `proton`/
  `umu-run` are non-executable, `umu-run` needs Python 3.11 + its own Steam
  runtime loader, and the bundled glibc 2.38 cannot load on this older host
  (`version GLIBC_2.38 not found`). It remains reference-only, as recorded in
  `knowledge/topics/external-linux-runtime-notes.md`.

A bounded sandbox probe was then attempted: `runtime_sandbox.py` overlay +
patched `Config.ini`, persistent Xvfb, isolated Wine prefix, `mfc100.dll`
extracted from `vcredist_x86.exe` into the prefix only (guide §2). With
`WINEDLLOVERRIDES=mscoree=d`, `GTR2.exe` **starts and launches
`gtr2config.exe`/client windows** (exit 0; libEGL warns DRI3 unavailable, so
no accelerated rendering; a screenshot was captured but not reliably readable
on this image-less session). **No client session was entered and no converted
geometry was loaded; in-game acceptance is not claimed.** A readable
GE-Proton/DXVK stack or a native-Windows run remains the unblock.

### GTR2Config.exe standalone save/cancel probe (2026-12-02, scratch Wine; historical)

> **Evidence boundary (updated 2026-12-18):** these save/cancel/WM_COMMAND/
> VRAM-gate results are historical Wine 11.21/no-hardware observations. The
> current 2026-12-16 standalone Wine 11.22 probe verified only that
> `GTR2Config.exe` opened/rendered `"GTR2 Configuration"` (window
> 467x375+278+209; 4,083 colors) and then terminated the process group; do not
> present old save/cancel mappings as freshly verified current behavior. See
> `docs/gtr2-wine-runtime-quickstart.md` §5.

Bounded scratch probe (no repo game-data changes; read-only `../isimotor/GTR2Steam/GTR2Config.exe` copied to scratch). Scratch: `${TMPDIR:-/tmp}/opencode/gtr2_gpu_probe/sandbox/GTR2Config.exe` with only `0x53C0 0x7D→0xEB` patch, `WINEPREFIX=${TMPDIR:-/tmp}/opencode/gtr2_gpu_probe/wineprefix_gtr2config_alone`, `DISPLAY=:79` (Xvfb), `WINEDEBUG=-all`, `WINEDLLOVERRIDES=mscoree=d;mshtml=d;d3dx9_31=n;d3dx9_41=n`, Wine 11.21 (`~/wine/bin/wine`), native `d3dx9_31.dll`/`d3dx9_41.dll`/`mfc100.dll` in sandbox. No `Hardware Error` observed in save/cancel logs.

| Action | Helper/control | Config change | Exit | Leftover proc |
|---|---|---:|---:|---|
| Save (OK) | VSYNC checkbox 1187, `BM_SETCHECK` unchecked + `WM_COMMAND` BN_CLICKED + IDOK | `VSYNC 1→0` | 0 | no |
| Save (OK) | VSYNC checkbox 1187, `BM_SETCHECK` checked + `WM_COMMAND` BN_CLICKED + IDOK | `VSYNC 0→1` | 0 | no |
| Save (OK) | Windowed Mode checkbox 1201 | `WINDOWEDMODE 0→1` | 0 | no |
| Save (OK) | Windowed Mode checkbox 1201 (unchecked) | `WINDOWEDMODE 1→0` | 0 | no |
| Save (OK) | Shader Level combobox 1204, `CB_SETCURSEL` 1 + `CBN_SELCHANGE` + IDOK | `SHADERLEVEL 0→3` (sel 1 maps to config 3) | 0 | no |
| Save (OK) | Shader Level combobox 1204, `CB_SETCURSEL` 0 + `CBN_SELCHANGE` + IDOK | `SHADERLEVEL 3→0` (sel 0 maps to config 0) | 0 | no |
| Save (OK) | Shader Level combobox 1204, `CB_SETCURSEL` 2 + `CBN_SELCHANGE` + IDOK | `SHADERLEVEL 3→2` (sel 2 maps to config 2) | 0 | no |
| Save (OK) | Shader Level combobox 1204, `CB_SETCURSEL` 3 + `CBN_SELCHANGE` + IDOK | `SHADERLEVEL 2→1` (sel 3 maps to config 1) | 0 | no |
| Save (OK) | Multi-setting: VSYNC unchecked + Windowed checked + Shader sel 1, then IDOK | `VSYNC 1→0, WINDOWEDMODE 0→1, SHADERLEVEL 0→3` | 0 | no |
| Save (OK) | Resolution combobox 1013, `CB_SETCURSEL` 0 + `CBN_SELCHANGE` + IDOK (helper compiled with `winegcc -nostdinc` workaround) | `VIDEOMODE 2→0` | 0 | no |
| Save (OK) | Resolution combobox 1013, `CB_SETCURSEL` 1 + `CBN_SELCHANGE` + IDOK (helper compiled with `winegcc -nostdinc` workaround) | `VIDEOMODE 2→1` | 0 | no |
| Save (OK) | Resolution combobox 1013, `CB_SETCURSEL` 2 + `CBN_SELCHANGE` + IDOK (helper compiled with `winegcc -nostdinc` workaround) | `VIDEOMODE 0→2` | 0 | no |
| Save (OK) | Video Driver combobox 1012, `CBN_SELCHANGE` + IDOK (`winegcc -nostdinc` helper) | no `Config.ini` diff observed (`cnt=1 sel=0`) | 0 | no |
| Save (OK) | Surround Gaming button 1022, `BM_SETCHECK` checked + `WM_COMMAND` + IDOK (`winegcc -nostdinc` helper) | no `Config.ini` diff observed | 0 | no |
| Cancel | IDCANCEL (with/without UI change) | no saved change | 255 | no |

Additional observations/gaps:
- `GTR2Config.exe` rewrote video fields on save in this no-hardware env: `VIDEORAM 256→0`, `VIDEODRIVER 1→0`, `VIDEOMODE 0→2` while persisting the intended setting change. Before/after diffs must include these fields.
- FSAA combobox 1202 had `cnt=0 sel=-1` (not interactable in this env). Fullscreen Anti-Aliasing button 1188 toggled in UI (`cur=1`) and OK exited `0`, but no `Config.ini` diff was observed. Static analysis: 1188 WM_COMMAND calls `0x404760`; when enabled/capable it checks 1188, enables and populates 1202 with "Level 1-4", else disables/clears 1202 and zeros AA state. Config read/write uses `FSAA=%d` / `FSAA` at object+`0x100`; 1202 selchange sets `[0x526648]`. In this no-hardware env 1202 remained `cnt=0`, explaining why no FSAA value persisted.
- Static control/config map (dialog proc `0x406090`, 2026-12-02): `1012` Video Driver CBN_SELCHANGE -> stores item data/selection, updates driver globals; `1013` Resolution CBN_SELCHANGE -> updates mode globals (`[0x526660]`/mode lookup); `1187` VSYNC BM_GETCHECK -> `[0x526644]`; `1201` Windowed Mode BM_GETCHECK -> `[0x52663c]`; `1202` FSAA CBN_SELCHANGE -> `[0x526648]` via "Level 1-4"; `1204` Shader Level CBN_SELCHANGE -> CB_GETITEMDATA -> `[0x52538c]`; `IDOK=1`/`IDCANCEL=2` send `WM_CLOSE`; config strings present include `VSYNC`, `SHADERLEVEL`, `WINDOWEDMODE`, `FSAA`, `VIDEOMODE`, `VIDEODRIVER`, `VIDEORAM`, `VIDEOREFRESH`, `VIDEOGUID`. `1022` Surround Gaming had no obvious WM_COMMAND case in `0x406090` (falls to default in scanned range); runtime toggled+OK exit 0, no `Config.ini` diff observed.
- Cancel exit code is consistently `255` in this scratch Wine run; save is `0`. No leftover `gtr2config.exe`/`winedbg`/scratch `wineserver` observed after cleanup.
- WM_COMMAND/WndProc captured (2026-12-02): dialog proc at `0x406090` (CreateDialogParamA template `0x95`, own PeekMessage/IsDialogMessage/DispatchMessage loop at `0x407256`). winedbg --gdb conditional breakpoint on `*0x406090 if *(unsigned int*)($esp+8)==0x111` caught `hwnd=0x10056 msg=0x111 wparam=0x4a3 lparam=0x10082` (VSYNC 1187, BN_CLICKED) and `wparam=0x1 lparam=0x1008a` (IDOK, BN_CLICKED). VSYNC persisted `1→0`, exit 0.
- Cancel exit 255 explained: dialog loop returns `[0x526638]`; IDCANCEL sets it to `0xFFFFFFFF`, IDOK sets `1` then reruns dialog; WM_CLOSE preserves non-`0xFFFFFFFE` values. Caller returns that value; `0xFFFFFFFF` becomes 255 in bash (low 8 bits).
- Helpers were winegcc-built `.exe.so` + shell launchers (not `wine wmsg.exe` noop). No GTR2.exe main-menu/in-game acceptance claimed.


## External `gog2portable` Wine/DXVK/Xvfb/UMU review (2026-12-02)

Read-only review of the readable mirror
`<read-only-SMB-mirror>/gog2portable/project`
(`<agentshare>/gog2portable` is not readable in this session; docs/run-wine
files there were not readable, but the SMB mirror is). Findings (not copied
game data/binaries; reference only):

- Project-local **Wine 11.17 WoW64** (Kron4ek build) + `wineserver`, used with
  **Xvfb** (1280x800x24 / 1024x768 virtual desktop; `LIBGL_ALWAYS_SOFTWARE=1`,
  Mesa llvmpipe; separate displays avoid races; `wineboot` should not init with
  Xvfb attached; managed sandboxes may block Wineserver's Unix socket — use an
  approved unsandboxed local-socket context; `DISPLAY`/`XDG_RUNTIME_DIR` needed).
  `run-wine.sh` disables Wine Mono/Gecko (`WINEDLLOVERRIDES=mscoree,mshtml=`),
  uses `GOG_WINE_BIN`, per-title `WINEPREFIX`, and `wine explorer /desktop=`.
- **DXVK** manually staged 32-bit `d3d9.dll` (DX9) / `d3d11.dll`+`dxgi.dll`
  (D3D11); `WINEDLLOVERRIDES=native-first`; `DXVK_HUD`, `DXVK_LOG_PATH`,
  `DXVK_CONFIG_FILE`, `DXVK_STATE_CACHE_PATH`, `d3d9.countLosableResources=false`.
  External records verify DXVK backend init + rendering for *other* titles, not
  GTR2. DXVK 3.2 needs Wine 10.1+ + NVIDIA 575+; here Wine 11.17 + NVIDIA 580.
- **UMU/Proton**: `umu-run` + explicit `PROTONPATH`, `PROTON_VERB=run`,
  `XDG_DATA_HOME`, `WINEPREFIX`, `STEAM_COMPAT_DATA_PATH`; needs Python 3.10+
  (have 3.11.13), **not** to repoint raw `wine` at GE-Proton; external adapter
  warns of glibc; here `GLIBC_2.38 not found`. Not reproduced.
- Verified native **mfc100.dll** from `vcredist_x86.exe` extraction into an
  isolated prefix; app-local DirectX DLLs (`d3dx9_xx`, `d3d9`, `dxgi`,
  `d3dcompiler`, `xinput`) not guaranteed; Wine built-in `d3dx9` ≠ Windows.
- **Reproduced** `wine cmd /c echo ok` (exit 0) and `GTR2.exe` start (exit 0)
  with Wine 11.17 by copying `wine`/`wineserver` + `lib` locally and `chmod +x`
  on non-executable share files; no Mono/Gecko. **Not** GTR2 DXVK rendering,
  no session, no converted-geometry acceptance.

Source docs reviewed: external `AGENTS.md`, `DEPENDENCIES.md`, `CAPABILITIES.md`,
`FEATURES.md`, `CHANGES.md`, `run-wine.sh`, `knowledge/INDEX.md`,
`knowledge/SUMMARY.md`, `knowledge/topics/wine-validation.md`.


## `<agentshare>/gog2portable` readable re-check (2026-12-02)

Permissions fixed: docs/scripts are readable; `run-wine.sh` executable. This is a
**GOG→portable-ZIP** converter, **not a GTR2 conversion source**; **no explicit
open-source license**, and no game data should be copied. Use as reference only.
Project-local `.wine-lab/` is absent in this checkout; use `GOG_WINE_BIN` or
fetch pinned `wine-11.17-amd64-wow64.tar.xz` SHA-256
`3211db09...5997c6287d`. **Pertinent to GTR2 runtime validation:**

- `knowledge/topics/wine-validation.md` (now ~200 KB) has a reusable
  `virtual_display()`: Xvfb `-displayfd`, exact-display `xwininfo -root`,
  child-liveness checks, drained stderr, 256 KiB log cap, cleanup; no removing
  other users' `/tmp/.X11-unix`; `TMPDIR` doesn't relocate X11; **approved
  unsandboxed local-socket** context; `DISPLAY` unset for `wineboot -u`.
- Frame proof uses **mapped target client** not bare root; color +
  non-dominant pixel thresholds; **XTest** for generated `choice` prompts;
  file-backed output, not `capture_output=PIPE`; `wineserver` scoped cleanup;
  `GOG_WINE_DIAGNOSTICS=1`; `DXVK_LOG_PATH` (create dir); `DXVK_HUD=0`; app-local
  native DLLs; `winegcc` needs `gcc-15` or `--cc-cmd`, local `bin` on `PATH`.
- `GOG_WINE_*`: `GOG_WINE_BIN`, `WINEPREFIX`, `WINEDLLOVERRIDES`, `GOG_WINE_DESKTOP`,
  `GOG_WINE_DIAGNOSTICS`, `TMPDIR`; **Mono/Gecko** handling; **don't `wine`
  host python**; **Wine-side state under `/tmp/.wine-*`** not moved live.
- **UMU/Proton (2026-12-01, external evidence, not repeated for GTR2):**
  official UMU **1.4.0** pinned `e17b257d...`, scratch zipapp
  `python3.11 umu-run`, `umu-run-py311`, `TMPDIR`, `XDG_DATA_HOME`,
  `XDG_CACHE_HOME`, `UMU_FOLDERS_PATH`, `PIP_CACHE_DIR`, `WINEPREFIX`,
  `GAMEID=umu-default`, `PROTONPATH` exact **UMU-Proton 11.0-2e x86_64**,
  `PROTON_VERB=run`, `UMU_RUNTIME_UPDATE=0`, `xvfb-run`, absolute Windows
  `C:\windows\system32\cmd.exe`; Steam Runtime 3 vs 4 by build; don't run
  Proton `wineserver` on host (needs `GLIBC_2.38`); no inherited `VK_*`;
  `UMU_LOG=1` may print env/credentials. **DXVK 2.7.1** external rendered x64
  D3D11 + x86 D3D9; x86 needs matching **NVIDIA 580.196.07** extract-only `32/`
  libs + scratch ICD (`library_path`, `libGLX_nvidia.so.0`, i386 X11 aliases,
  `VK_ICD_FILENAMES` x86+x64, `LD_LIBRARY_PATH`); don't mix NVIDIA versions;
  `PROTON_USE_WINED3D=1` fallback; `d3d9.countLosableResources=False`.
- Automatic UMU-Proton fetch can misparse 4-asset releases; external used
  manual SHA-512 x86_64 download; not a GTR2 finding. **Not reproduced here.**
