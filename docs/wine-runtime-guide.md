# Running GTR2 under Wine — historical Wine 11.21/llvmpipe guide and known limits

> **HISTORICAL GUIDE — not the current setup (updated 2026-12-18).** For the
> canonical current end-to-end recipe (standalone **Wine 11.22 modern-WoW64 +
> Vulkan + DXVK v3.2**, full-copy sandbox/overlay, prefix safety registry,
> exact GTR2Config/GTR2 commands, PE/DLL hashes, evidence boundaries and
> troubleshooting) start at **`docs/gtr2-wine-runtime-quickstart.md`** and run
> `python3 tools/gtr2_wine_env.py --check` for read-only verification. The
> sections below preserve the earlier Wine 11.21 / llvmpipe / UMU-Proton
> experiments and old `mfc100` prefix/`Graphics=x11` advice; they are history,
> not current requirements. In particular the old status table's "menu text
> blank / no route into a driving session" was a Wine 11.21-era finding: the
> current standalone Wine 11.22 + DXVK path renders the menu and completed
> stock E1 full-lap and converted-car/stock-track E4 sessions (Wine runtime
> evidence, not native Windows; see `docs/current-mission.md` for budgets and
> remaining blockers such as E5 FAIL and FT-R2 2/<=2 crash blocker).

This guide records what was required for earlier `GTR2Dedicated.exe`/`GTR2.exe`
experiments under Wine 11.21/llvmpipe. It is a **historical runtime validation**
guide, not a conversion guide, and does not claim converted content is accepted
in game.

> **2026-12-16 reassessment:** historical sections below record earlier
> configurations and must not be read as a blanket claim that Wine cannot run
> GTR2. Earlier Wine/Proton configurations on this host rendered menus, cockpits
> and completed laps; the later UMU-Proton+steamrt4 configuration hit a GDI
> fault chain whose exact cause is still under investigation
> (`docs/runtime-fault-debugging.md`), and the pre-existing host Wine 11.21 build
> was compiled without Vulkan. A separately built, Vulkan-enabled Wine 11.22
> modern-WoW64 runtime is documented in `docs/wine-runtime-bootstrap.md` and
> checked layer by layer with `wine_runtime_probe.py`. The N17/N18 dependency
> classification and the distinction between Wine-runtime and native-Windows
> acceptance are in `docs/windows-dependency-classification.md`. The old
> "only usable runtime" statements below apply only to the tested
> Vulkan-disabled build at that time.
>
> **2026-12-16 verified restoration:** the standalone Wine 11.22 build passed
> 15/15 layered probes (including Vulkan 1.4 GTX 1060 device creation, DXVK
> D3D9, GTR2Config dialog and GTR2 main-menu rendering) and rendered the stock
> Ferrari 360 Modena + Anderstorp session monitor and cockpit under DXVK. See
> `docs/wine-runtime-bootstrap.md` and
> `../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/`; stage
> 16 automated driving/motion telemetry is now verified on stock control
> (25 s run: gear 1, steer -0.98, 113.87 m, max 7.73 m/s after DIK->X keycode,
> top-window focus and scratch PLR mouse-control fixes), while full-lap
> confirmation and the converted-content matrix remain open. This is
> Wine-runtime evidence, not native-Windows validation.

Current verified status (2026-12-18, standalone Wine 11.22 + DXVK v3.2;
see `docs/gtr2-wine-runtime-quickstart.md` and `docs/current-mission.md`):

| Component | Current status |
|---|---|
| `GTR2Config.exe` | Standalone probe rendered `"GTR2 Configuration"` dialog (4,083-color screenshot); interactive save/cancel/clean-exit mappings were **not** re-verified in the current path (historical 11.21/no-hardware save/cancel notes only). |
| `GTR2.exe` client | Standalone Wine 11.22 + DXVK renders menu, sessions, monitor/cockpit; stock E1 full-lap PASS and converted Race07 BMW on stock Anderstorp E4 PASS (Wine runtime, not native Windows). |
| Converted geometry | Converted-car/stock-track E4 PASS; E5 Velopark converted track attempt 4/4 FAIL; Formula Truck FT-R2 2/<=2 spent 0 remaining with post-load crash blocker (2026-12-18 paused/open); converted playability not generally proven. |

**Historical status at time of writing (Wine 11.21/no-Vulkan/llvmpipe;
superseded by current standalone status above):**

| Component | Historical status (Wine 11.21) |
|---|---|
| `GTR2Dedicated.exe` | Ran a full session; read GameData `.gdb/.trk/.hat`; accepted converted TRK/AIW. Never opens track mesh archives (also true for stock). |
| `GTR2.exe` client | Old Wine 11.21 build reached a D3D window but menu text was blank and no route into a driving session was found. |
| Converted geometry | Not verified in game at that time. |

## 1. Prerequisites

- A Wine build with working wined3d/OpenGL (development used Wine **11.21**
  in `~/wine/bin/wine`; it was not on `PATH`).
- Xvfb with a **persistent** display. `xvfb-run -a` did not reliably pass
  `DISPLAY` through to Wine; use an explicit background Xvfb instead.
- Mesa software rendering (`LIBGL_ALWAYS_SOFTWARE=1` with llvmpipe).
- `7z` for extracting DLLs from redistributables.
- The GTR2 install available read-only; all experiments must run in an
  isolated overlay (see section 5).

Write these into your shell once:

```sh
export PATH="$HOME/wine/bin:$PATH"
export WINEPREFIX=${TMPDIR:-/tmp}/opencode/winefresh   # dedicated sandbox prefix
export DISPLAY=:77
export LIBGL_ALWAYS_SOFTWARE=1
```

## 2. Build a fresh prefix and install `mfc100.dll`

`GTR2Dedicated.exe` imports `Net_dedicated.dll`, which imports `mfc100.dll`.
Without it the process exits with `status c0000135`.

```sh
wineboot -i

# From the freely redistributable VC++ 2010 runtime (vcredist_x86.exe):
7z x -y vcredist_x86.exe -oout '././././vc_red.cab'
7z x -y out/vc_red.cab -odlls '*mfc100*'
cp dlls/F_CENTRAL_mfc100_x86 \
   "$WINEPREFIX/drive_c/windows/system32/mfc100.dll"
cp dlls/F_CENTRAL_mfc100_x86 \
   "$WINEPREFIX/drive_c/windows/syswow64/mfc100.dll"
```

`winetricks vcrun2010` was tried but failed at a regedit step; the manual
extraction is reliable.

## 3. Force Wine's X11 graphics driver

Wine may otherwise fall back to `nodrv`, producing:

```
err:winediag:nodrv_CreateWindow ... no driver could be loaded
err:d3d:wined3d_caps_gl_ctx_create Failed to create a window
```

Set the registry key in the prefix:

```sh
wine reg add 'HKCU\Software\Wine\Drivers' /v Graphics /t REG_SZ /d x11 /f
```

Start a persistent display and verify it before launching Wine:

```sh
Xvfb :77 -screen 0 1280x1024x24 >${TMPDIR:-/tmp}/opencode/xvfb.log 2>&1 &
xdpyinfo | head -2          # must report display :77
```

With this combination wined3d obtains a GL context; expect a line like:

```
fixme:d3d:wined3d_guess_card ... GL_RENDERER "llvmpipe (LLVM ...)"
```

`GALLIUM_DRIVER=zink` with lavapipe also gives a context but did not improve
anything. Wine itself reports "built without Vulkan support".

## 4. Fix the client startup crash (`VIDEOMODE`)

The client crashed at `0x59D46C` in `TvOverlayMan::CreateOverlays`.
Implementation tracing found the cause: a hardware watchpoint on `0x6FCD44`
showed the value being written from parsing the **`VIDEOMODE`** key in
`Config.ini`, then used as an unchecked list index.

Controlled result:

| `VIDEOMODE` | Outcome |
|---|---|
| `0` or `1` | Client stays alive; `CUBERealtime` window titled `GTR2` appears |
| `2`, `3`, `4`, `8` | Crash at `0x59D46C` |

So the required edit to a **sandbox copy** of `Config.ini` is:

```ini
VIDEOMODE=0
VIDEORAM=256
```

The project helper does this safely:

```python
from runtime_sandbox import patch_client_config
patched = patch_client_config(open("Config.ini", "rb").read())
```

Earlier attempts that did **not** help: `SHADERLEVEL`, `VIDEODRIVER`,
`TEXDETAIL`/`OBJDETAIL`, `MESA_GL_VERSION_OVERRIDE`, zink, and patching the
single null-dereference instruction. Do not repeat them.

Optional VRAM gate: `GTR2Config.exe` refuses to start with less than 32 MB
reported. On an **isolated copy only**, file offset `0x53C0` can be changed
from `0x7D` (`jge`) to `0xEB` (`jmp`) to skip the warning; the check is
`cmp eax,0x18`. With `VIDEOMODE=0` this is usually unnecessary for the
dedicated server, which does not show the client configuration dialog.

Standalone scratch probe (2026-12-02, Wine 11.21, Xvfb, no-hardware, same
patch/native-DX env): OK/save persisted tested settings (`VSYNC 1→0`,
`WINDOWEDMODE 0→1`, `SHADERLEVEL 0→3` with combobox sel 1 mapping) and exited
`0`; Cancel left config unchanged but exited `255`; no leftover processes.
GTR2Config rewrote `VIDEORAM/VIDEODRIVER/VIDEOMODE` to `0/0/2` on save in this
env, so before/after diffs must include those fields. FSAA combobox 1202 had
`cnt=0`/`sel=-1` and was not interactable; Fullscreen Anti-Aliasing button
1188 toggled but produced no observed `Config.ini` diff. Static analysis: 1188 -> `0x404760` enables/populates 1202 with "Level 1-4" when capable, else disables/clears AA state; FSAA config is `FSAA=%d` (object+`0x100`). In this no-hardware env 1202 stayed `cnt=0`, so no FSAA persisted.
WM_COMMAND/WndProc
captured: dialog proc `0x406090` (CreateDialogParamA `0x95`), winedbg --gdb
break on `*0x406090 msg==0x111` caught VSYNC/IDOK commands. Cancel exit 255
explained by `[0x526638]==0xFFFFFFFF` return. See `docs/runtime-validation.md`.

Optional native D3DX: Microsoft's freely redistributable DirectX June 2010
runtime supplies the correct `d3dx9_41.dll` (extract
`Mar2009_d3dx9_41_x86.cab`). Install it **into the sandbox prefix only** and
run with `WINEDLLOVERRIDES='d3dx9_41=n'`. It removes the
`d3dx_load_pixels_from_pixels Unhandled filter 0x4` fixmes (29 → 0) but does
**not** restore readable menu text.

## 5. Never write through the read-only install (current clarification)

A past incident damaged two stock files because a sandbox event directory was
a symlink into the game install. **For GTR2 client/GTR2Config use the canonical
full-copy scratch sandbox (`rsync`/`cp -a`; never assemble a client tree from
symlinks) in `docs/gtr2-wine-runtime-quickstart.md`.** GTR2Config writes the
game-folder `Config.ini`; if that path is a symlink into the read-only install,
saving can mutate the stock install.

`runtime_sandbox.py` is retained as an **offline/dedicated overlay helper**. It
now materializes root `Config.ini` as a real copy when present (and `UserData`
plus substitution ancestors as real paths), and `assert_no_mutable_symlinks()`
checks `Config.ini`, `UserData`, substitutions and optional extra mutable paths;
its CLI exits nonzero if mutable symlinks remain. It still symlinks other
untouched game-root files, so do **not** use it as the client/GTR2Config recipe:

```sh
# Offline overlay helper only (not the client full-copy recipe):
python3 runtime_sandbox.py /path/to/GTR2 ${TMPDIR:-/tmp}/opencode/sandbox \
  --substitute GameData/Locations/Hockenheim/NTHockenheim.trk=/path/to/converted.trk
```

```python
from runtime_sandbox import assert_no_mutable_symlinks
assert assert_no_mutable_symlinks(dest, substituted_paths) == []
assert_no_mutable_symlinks(dest, mutable=["GameData/Locations/Event"]) == []
```

The historical `docs/wine-runtime-guide.md` prerequisites above (Wine 11.21 at
`~/wine/bin/wine`, Mesa `LIBGL_ALWAYS_SOFTWARE=1`, `Graphics=x11`, copying
`mfc100.dll` into prefix `system32`/`syswow64`) are superseded by the
standalone Wine 11.22 + DXVK quickstart; the troubleshooting table below is
retained as historical context and its current-path entries are summarized in
§8 of `docs/gtr2-wine-runtime-quickstart.md`.

## 6. Dedicated server — repeatable session

`GTR2Dedicated.exe` uses `UserData/DedicatedServer.ini`. The verified schema
was extracted from the executable's strings:

```ini
[SETTINGS]
GameDatabase="GAMEDATA\Locations\Anderstorp\3Anderstorp.gdb"
RaceName="Probe"
MaxPlayers=2
LobbyBroadcast=0
SessionRace=1
SessionWarmup=0
SessionQualify1=0
SessionPractice1=1
SessionRaceLaps=1
EnableCollisions=1
DifficultyMode=1
SkipFormation=1
RaceStart=0
StartHour=12
DamageMultiplier=0
TireUsage=0
FuelUsage=0
MechFailures=0
Weather=0
RainAmount=0.0
FlagRules=0
AllowAIControl=1
ForceCockpit=0
ConnectionType=0
UploadSpeed=1000
DSFM=0
[TRACKS]
```

`runtime_sandbox.write_ini()` writes this schema. The ini is read, but does
not by itself select the raced track — the server wizard does. The wizard is
a native Win32 dialog; drive it with `BM_CLICK` on child control IDs:

1. `Next` with control ID `1` (mode/class page).
2. `Next` with control ID `1032` (events page; 34 stock events are already selected).
3. `Start` on the final options page.

Two small Win32 helper sources are included so this is reproducible on any
Wine prefix (see `tools/ui_probe.cpp` and `tools/ui_click_id.cpp`):

```sh
wineg++ tools/ui_probe.cpp -o ui_probe.exe
wineg++ tools/ui_click_id.cpp -o ui_click_id.exe
wine ui_probe.exe | head -20              # list windows and child control IDs
wine ui_click_id.exe 1032                 # click a control by ID
wine ui_click_id.exe --name Start         # or by button text
```

The server writes `UserData/Log_Dedicated/Results/*.txt`. Parse and check them
with:

```python
from runtime_sandbox import parse_session_results, acceptance_report
results = parse_session_results(sandbox / "UserData/Log_Dedicated/Results")
print(acceptance_report(results, "NTHockenheim.TRK", 656.7))
```

The same check is available from the status dashboard:

```sh
python3 conversion_status.py --runtime-results \
  sandbox/UserData/Log_Dedicated/Results \
  --expect-scene NTHockenheim.TRK --expect-length 656.7
# Runtime sessions: 1 / Scene matches: 1 / Length matches: 1 / Accepted: yes
```


A successful converted-content run looked like:

```
Scene=GAMEDATA\LOCATIONS\Hockenheim\NTHockenheim.TRK
AIDB=GAMEDATA\LOCATIONS\Hockenheim\NTHockenheim.AIW
Track Length=656.6953     (stock Hockenheim: 3685.7964)
```

**Caveat:** this proves the engine used converted TRK/AIW data. It does not
prove geometry acceptance — the dedicated server never opens track `.gtr`
archives, even for stock tracks.

## 7. Client verification checklist

Launch:

```sh
cd /path/to/sandbox
wine GTR2.exe > client.log 2>&1
```

Expected signs of a healthy start:

- process stays alive;
- top-level window `#32770` "GTR2 Configuration" (accept with `OK`) followed by
  `CUBERealtime` window titled `GTR2`;
- `.gtr` opens: `GFX.GTR`, `UIASSETS.GTR`, `UIDATA\GTR2*.GTR`;
- zero `invalid frame` SEH errors.

Known remaining limits:

- Menu text renders as blank rectangles. XTEST clicks/keys, Win32
  `WM_LBUTTONDOWN`, DirectInput polling, vtable breakpoints, `+auto`,
  `+connect`, `RUNBENCHMARKS` and PLR edits did not enter a session.
- GTR2.exe contains an 869-entry UI element-name table at VA `0x6E61E0`
  (e.g. `APP_Button_GameModeSelect_QuickRace` at index 75); its name-to-ID
  function is `0x4C21F0` and the dispatch jump table is `0x4CD57C`. The
  QuickRace factory is `0x4C3B3F` → `0x4CF1D0` with vtable `0x68B954`.
  No activation handler was reachable by the methods tried — this is the
  next research target.
- A readable UI (working renderer or native Windows) is the practical
  unblock for client-side geometry acceptance.

## Online compatibility reports (evaluated)

Wine bug **56326** and Proton issue **3343** report that GTR2 freezes or crashes
when starting a race because Wine's built-in `d3dcompiler` fails with
`E5017: ... Instruction type HLSL_IR_LOOP`. Reported workarounds:

- install native `d3dx9_41.dll` **and** `d3dx9_31.dll`;
- change `VIDEODRIVER=0` to `1` and rerun the configuration tool;
- install `vcrun2010`/`vcredist_x86.exe`, sometimes `mfc42`, `d3dx9_31`,
  `vcrun2003`, `vcrun2005`;
- some setups need DXVK/D9VK and `csmt=0`.

Tested here with Wine 11.21:

- native `d3dx9_41.dll` alone works and removes the filter fixmes;
- adding native `d3dx9_31.dll` with `VIDEODRIVER=1` produced a readable
  **Video Setup** dialog (proof that Win32 UI rendering works) but crashed on
  `OK`;
- `VIDEODRIVER=0` with both native DLLs also crashed before the game window.

So those reports do not transfer directly to this Wine build. The native
`d3dx9_31.dll` is installed in the sandbox prefix but is **not** used via
`WINEDLLOVERRIDES`. The in-game `CUBERealtime` UI remains blank while Win32
dialogs render correctly — a useful boundary for future debugging.

## DXVK alternative — tested, unavailable here

DXVK 3.2 (`d3d9.dll` via Vulkan) was downloaded and installed into the sandbox
prefix with `WINEDLLOVERRIDES='d3d9=n,dxgi=n'` and lavapipe selected via
`VK_ICD_FILENAMES`. DXVK loads (`DXVK: v3.2`) but fails with:

```
err:vulkan:init_vulkan Failed to load Wine graphics driver supporting Vulkan
DxvkInstance::createInstance: Failed to create Vulkan instance
```

Supplying Wine's own `winevulkan.dll` into the prefix and overriding it as
native did not help — the client still crashed. This Wine build cannot provide
a Vulkan instance, so DXVK cannot be used here. All copied DLLs were removed
from the prefix afterwards.

**That specific host Wine 11.21 build lacked Vulkan; a Wine build with working
Vulkan/wined3d (or native Windows as a separate reference platform) is required
for client-side geometry acceptance.**

## External working GTR2/Linux stack (reference only, not reproduced here)

`../tiw-agent-linux-folder/linux/` (reviewed 2026-11-28) is a read-only note set
from a different rig where GTR2 runs end-to-end in 2D and VR. Facts relevant to
our own blocked client:

- Working chain: GE-Proton11-1 (Wine 11.0 Staging) via `umu-run` → DXVK →
  Vulkan → ReShade → Monado/Pimax, on Linux Mint 22.1 with an RTX 4090 and a
  custom 7.0.14 kernel (`gtr2-linux.md`).
- A fresh-prefix GTR2 crash was traced to **Wine's builtin d3dx9 stubs**;
  `winetricks -q d3dx9` (native Microsoft DLLs) fixed it. Diagnosis was a
  `WINEDEBUG=+loaddll` diff against a working prefix
  (`prefix-wine-gtr2-next.md`). Our own native `d3dx9_41.dll` test removed
  fixmes but did not make the `CUBERealtime` UI readable, so this is advice
  for a *fresh GE-Proton prefix*, not a repeat of the same experiment.
- `prepare-gtr2-prefix.sh <target>` is a 13-stage reproducible prefix builder
  (with `SKIP_VR`/`SKIP_OXRMC`/`SKIP_SPEECH`/`SKIP_MOTION` flags) worth adapting
  **only if** a Vulkan-capable GE-Proton becomes usable on this host.
- The launchers pass CCGEP-plugin arguments to `GTR2.exe`: `-ccnovr`/`-ccvr`,
  `-ccvm-w:<px>`/`-ccvm-h:<px>`, `-ccvm-bless`, `-cccon`, `-trace=<n>`,
  `-cclsr`. They are not proven native engine options and the plugin is absent
  from our reference install, so they are a lead, not a tested workaround for
  the blank `CUBERealtime` UI.
- `place-links.sh` links shared target assets (`specialfx.tec`,
  `LENS_FLARE_SUN.dds`, `GTR233_WIPER*`) into every install; useful context for
  dependency/material work. `controllers.md` records the observed GTR2 DI8 FFB
  effect shape (zero-magnitude sine with force in `DIPERIODIC.lOffset`).
  Full inventory and negatives: `knowledge/topics/external-linux-runtime-notes.md`.
- Transfer limits: that rig has glibc ≥ 2.38, a system 32-bit loader and a
  Vulkan-capable GPU; this host has glibc 2.34, no `/lib/ld-linux.so.2`, and
  Wine 11.21 built without Vulkan. No file from that folder was copied into
  this repo or into a game install. **Client-side geometry acceptance of
  converted content remains unverified.**

## Alternative Wine builds — tested

- **GE-Proton 11-14**: Wine 11 requires GLIBC_2.38; this host has 2.34, so
  `wine` fails with `version GLIBC_2.38 not found`.
- **GE-Proton 8-32**: Wine 8 runs (`wine64 --version` → wine-8.0-staging), but
  GTR2.exe is 32-bit and the host lacks `/lib/ld-linux.so.2`, so launch fails
  with `could not open`. The 32-bit loader would need a system-level install.
- Therefore, at that time, the custom Wine 11.21 WoW64 build was the only
  tested runtime here; it is the one used for the historical results in this
  guide. It is not a rejection of newer standalone Vulkan-enabled Wine builds
  (`docs/wine-runtime-bootstrap.md`).

## To-do: 32-bit loader / Proton path (2026-11-28)

**Question:** can GE-Proton 8 (or another Vulkan-capable Wine) actually run
32-bit GTR2.exe here? Current status: **partially solved, not working**.

Facts established:
- Host glibc 2.34; no `/lib/ld-linux.so.2`; `sudo -n` requires a password.
- GE-Proton 11 needs GLIBC_2.38 → unusable.
- GE-Proton 8's `wine64` works, but its 32-bit `wine` needs a loader.
- **Local workaround exists:** download `libc6-i386` (Ubuntu 22.04, 2.35)
  into `/tmp`, extract with `ar x` + `tar xf data.tar.*` (`dpkg-deb` is not
  installed), then `patchelf --set-interpreter ... --set-rpath ...` on the
  Proton 32-bit `wine` binary. With `LD_LIBRARY_PATH=<extracted>/lib32`,
  `wine --version` reports `wine-8.0 (Staging)`.
- With that patched binary, `wineboot.exe -i` creates a usable 32-bit prefix,
  but GTR2.exe still fails to import `d3dx9_41.dll`, `d3d9.dll`,
  `d3dcompiler_47.dll`, `wined3d.dll` and `libvkd3d-1.dll` from the prefix.

A follow-up attempt copied Wine's 32-bit builtin DLLs into the patched
prefix's `syswow64` alongside the native Microsoft D3DX/DXVK DLLs. GTR2.exe
still failed on the same import chain (`libvkd3d-1.dll` → `wined3d.dll` →
`d3dcompiler_47.dll` → `d3dx9_41.dll` → `d3d9.dll`), so the patched-Wine route
is not resolved.

Installing the native Microsoft `d3dx9_41.dll` into the patched prefix's
`syswow64` removes the whole `libvkd3d`/`wined3d`/`d3dcompiler_47` chain; the
last remaining import failure is `d3d9.dll`. DXVK's 32-bit `d3d9.dll` imports
the Universal CRT (`api-ms-win-crt-*.dll`), which this Proton build and the
host prefixes lack, so it cannot be loaded. Installing VC++ 2022 CRT into the patched prefix was attempted with
`vc_redist.x86.exe /install /passive /norestart`, but the installer exits 126
and creates no `api-ms-win-crt-*.dll` files (a 32-bit `libgcc_s.so.1` was first
extracted from Ubuntu's `libgcc-s1:i386` into the loader directory). Supplying
a native Windows d3d9.dll or installing the CRT under native Windows remains
the unblock.



**Next steps when resumed:** populate the patched prefix's `syswow64` with
Wine's builtin 32-bit DLLs *and* the native Microsoft D3DX DLLs, or run Proton
through its own launcher (`proton script`) which sets these up; retry DXVK +
lavapipe and check whether the in-game `CUBERealtime` UI becomes readable.

If a system-level `glibc-i386` install becomes possible (user action), the
patchelf workaround is unnecessary. The existing Wine 11.21 WoW64 build was the
only tested fallback at the time; modern-WoW64 standalone builds avoid the
32-bit Linux loader dependency entirely (`docs/wine-runtime-bootstrap.md`).

## 8. Troubleshooting quick reference

| Symptom | Cause / fix |
|---|---|
| `Library mfc100.dll ... not found` | Copy `mfc100.dll` into prefix `system32` and `syswow64` |
| `nodrv_CreateWindow ... no driver could be loaded` | Set `Graphics=x11`; use persistent Xvfb, not `xvfb-run` |
| `wined3d_caps_gl_ctx_create Failed to create a window` | Same as above; verify `xdpyinfo` on the chosen display |
| Client exits/crashes at `0x59D46C` | `VIDEOMODE` ≥ 2; set `VIDEOMODE=0` |
| Client suddenly starts crashing after earlier runs | The Video Setup dialog or a config sweep may have rewritten `Config.ini` — re-check `VIDEOMODE` before debugging anything else |
| "Insufficient video memory" dialog | `GTR2Config` VRAM check on an isolated copy, or ignore with `VIDEOMODE=0` |
| `GTR2Config.exe` Cancel exits 255 | Explained (static+runtime): dialog loop returns `[0x526638]`; IDCANCEL sets `0xFFFFFFFF`, IDOK sets `1` and reruns dialog; WM_CLOSE preserves non-`0xFFFFFFFE`. Caller propagates it; `0xFFFFFFFF` becomes 255 in bash. Config unchanged, no leftover process. |
| `GTR2Config.exe` rewrites VIDEO* fields on save | In no-hardware probe it set `VIDEORAM/VIDEODRIVER/VIDEOMODE` to `0/0/2`; include these in before/after diffs. |
| `winegcc` fails with baked-in build-home `.../wine/include` permission denied | Workaround: compile with `-nostdinc -I~/wine/include/wine/windows -I~/wine/include -I$(gcc -print-file-name=include) -I/usr/include` and Win32 API (avoid stdio) to produce `.exe.so` helpers. Verified by recompiling/running a Resolution 1013 helper (VIDEOMODE 2->0, exit 0). |
| Menu text blank | Wine D3DX/font path; native d3dx9_41 removes fixmes but not the blank text |
| `File not found` after `+connect 127.0.0.1` | This token did not provide a usable direct-IP path |
| Test suite fails with `Errno 28` | Wine trace/minidump files filled `/tmp`; remove `*.log` and `Minidump/` directories and rerun |

For the chronological evidence behind each item, see `docs/runtime-validation.md`.
