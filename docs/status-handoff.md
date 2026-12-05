# Session handoff — 2026-12-06

Snapshot for clean-context resumption. Authoritative verified state: `knowledge/SUMMARY.md`; history: `CHANGES.md`, `knowledge/CHANGELOG.md`, `docs/open-issues-research.md`.

## Repository state

- Branch `master` (local commits ahead of `origin/master`, **not pushed**; push only on explicit prompt). Recent local commits in this session: `89f7148` (wineserver-active note), `f6d3070`/`98bfb10`/`8cd23a8`/`485457d`/`5b4262b`/`b644e94`/`0015260`/`117edc6`/`d532e6d`/`98393e3`/`4c985c8`/`571a6ae`/`d82e140`/`f3fe774`/`df3ddea`/`a48f780`/`6a3147b`/`610f317`/`f1cf282`/`5af87fb`/`b012f41`/`05bac3c`/`2761b57`/`ca59e33` (GTR2 runtime/config/debug docs + nav scripts). Run `git log --oneline origin/master..master` for exact list.
- Runtime scratch sandbox (disposable): `$HOME/tmp/opencode/gtr2_full_sandbox` (full copy of GTR2Steam, not symlink-assembled). Sandbox restored to original `GTR2.exe` + baseline `Config.ini`; no GTR2 running. `winedbg.exe` temporary copy removed.

## Completed in this session (verified, evidence-backed)

### (1) GTR2 copy verification (done)
- Reference: `../isimotor/GTR2Steam` (`/sb4tbusb$HOME-isifiles/isimotor/GTR2Steam`).
- `sha256sum` match for sandbox `GTR2.exe` and `GTR2.exe.bak` vs reference: `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f` (sandbox restored to original exe).
- `diff -rq`: no differing common game-content files; differences are config/userdata/PLR+gal/sysinfo/DedicatedServer/UIData backups/runtime logs+minidumps and extra DLLs added to sandbox for DXVK/Proton experiments.

### (2) GTR2Config permutations (broadly covered, not full cartesian product)
- Original exe, DXVK/Proton/Xvfb:79, Anderstorp `RACE_WEEKEND -> OPEN_PRACTICE -> CONTINUE`; trace/screenshot/result per case; recorded in `docs/gtr2-runtime-setup.md`.
- Single-axis (all values): VIDEOMODE 0-11 (all 12), SHADERLEVEL 0-3 (Auto/DX7/DX8/DX9), FSAA off/32-35, VSYNC 0/1, RUNBENCHMARKS 0/1, WINDOWEDMODE 0/1 (fullscreen/windowed, all shaders).
- Crosses (22+): VM7+DX9+VSYNC1+FSAA32; VM7+DX7+VSYNC1+FSAA35; VM0+DX7+VSYNC1; VM1+DX9+VSYNC1; VM2+DX9+VSYNC1; VM3+DX9+VSYNC1+FSAA32; VM4 fullscreen+DX7+FSAA35; VM4+DX8+VSYNC1+FSAA34; VM5+DX7+FSAA32; VM6+DX8+VSYNC1; VM6 fullscreen+DX9+FSAA33; VM8+DX9+VSYNC1; VM8 fullscreen+DX7+FSAA35; VM9 fullscreen+DX8; VM9+DX7+VSYNC1+FSAA32; VM10+DX8+FSAA33; VM10 fullscreen+DX7+VSYNC1; VM11 fullscreen+DX9; VM11+DX8+VSYNC1+FSAA35; VM1 fullscreen+DX8+FSAA34.
- Result: **every confirmed case = no crash/minidump, identical hang at trace 203-204** (`vidman.cpp 1423 Entered VidMan::Restart()` / `plrfile.cpp 3833 Entered PlayerFile::Restart()`). Some automated nav attempts were NO_TRIGGER flakes (trace stayed 163); manual reruns confirmed same hang 204.
- Not run: full cartesian product (`12 videomodes x 4 shaders x 2 windowed x 5 FSAA x 2 vsync x 2 runbench = 1920`, ~3 min/case impractical). No config-dependent difference observed.

### (3) Screenshot/prompt analysis (done)
- Screenshots/OCR/crops analyzed (`/tmp/gtr2_after_drive.png` and crops): frozen Anderstorp GP 2003 / `PRACTICE 1` monitor screen with "CONTINUE TO" visible. XTest/click attempts to CONTINUE/TOREALTIME did not advance trace/screen. Frozen load (no responsive prompt/crash dialog), not a clickable confirmation.

### (4) Crash/hang debug (partial, evidence-backed)
- Symptom is a **deadlock/spin hang (no crash/minidump)** at trace 203-204 after `PlayerFile::Restart`.
- `WINEDEBUG=+sync`: repeating `RtlWaitOnAddress addr 017FD904 ... timeout (infinite)` returning `0x101` loop + another infinite wait on `018AFA68`.
- `strace`/`/proc`: main GTR2 thread spinning `futex` wake / `NtUserPeekMessage`+`NtYieldExecution` loop; another GTR2 thread blocked in `read(137)` on shared pipe (`fd137` read / `fd138` write; wineserver held write end). Wineserver remained active serving other requests, so request is pending server-side (unsatisfied wait/object), not wineserver deadlock.
- gdb/proc stacks: pipe-reading thread = Wine-internal `wait_select_reply` (no recoverable GTR2 frame). Other GTR2 threads in fsync/NtWait; DXVK idle.
- Windows-stack evidence (gdb + `/proc/<pid>/mem` GTR2 return-site scan): anon stack shows `... 0x433726` (ret after `call 0x4f44d0` at `0x433721`, restart state machine `0x4336f0` state 5) -> `... -> 0x4ddb3b` (ret after `call 0x4dd6d0` at `0x4ddb36`) -> `0x4dd6d0` -> `... -> 0x64579c (x2)` (ret after `call 0x645833` at `0x645797`; FPU CRT/x87 `fnstcw/fxam/fnstsw/fscale` path `0x645770..0x6458xx`). Earlier run also showed `0x433791` (post-`call 0x431880` at `0x43378c`) — both restart-state-machine paths after `PlayerFile::Restart`.
- Static RE: `PlayerFile::Restart` (`0x509c00`) is trace-only/ret; restart sequence `0x00433630..0x004336e2` continues to `0x545a20`, `0x56ac80`, guarded `0x40dc80/0x567700/0x409040/0x524e70`; state machine `0x4336f0` calls `0x4f44d0` and later `0x431880`.
- Isolation: patched `before_nullguard` exe hung earlier (trace 198, `DynMan::Restart`/1x `driver.cpp`); original reaches 204. DLL clutter not differentiator.
- winedbg attach attempts: (a) post-hoc `umu-run ... winedbg.exe --command "info proc"` failed/timed out (`Proton: Error: unable to use parent for game drive, path /home`; no winedbg output). (b) launching GTR2 under winedbg from start (`umu-run ./winedbg.exe ./GTR2.exe +trace=1000`) **starts both processes**, but non-interactive stdin piping via umu-run/pressure-vessel did not deliver commands/output.

## Blocked / needs user or env

- **Exact hang owner/cause not fixed:** needs a working Windows-side debugger attach in the same Proton/steamrt prefix (or alternate Wine/Proton debug runtime) to identify the pending server-side wait/object owner and the exact blocking call inside `0x4dd6d0`/FPU CRT restart path.
- **Practical debug path:** run winedbg interactively (manual terminal) so commands can be entered. Proven-start command (starts GTR2 under winedbg in this env):

```bash
cd $HOME/tmp/opencode/gtr2_full_sandbox
export WINEPREFIX=$HOME/tmp/opencode/gtr2_gpu_probe/pfx
export PROTONPATH=$HOME/tmp/opencode/umu-gtr2/UMU-Proton-11.0-2e-x86_64
export PRESSURE_VESSEL_FILESYSTEMS_RO=/sb4tbusb
export VK_ICD_FILENAMES=$HOME/tmp/opencode/nvidia_icd.i686.json:/usr/share/vulkan/icd.d/nvidia_icd.x86_64.json
export LD_LIBRARY_PATH=$HOME/tmp/opencode/nvidia-580.196.07-extract/32${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}
export WINEDEBUG=-all
export WINEDLLOVERRIDES='d3d9=n;d3dx9_31=n;d3dx9_41=n;d3dx9_42=n;d3dx9_43=n;mfc42=n,b;mscoree=b;mshtml=d'
export PROTON_LOG=0 PROTON_USE_XALIA=0 DISPLAY=:79
$HOME/.local/bin/umu-run ./winedbg.exe ./GTR2.exe +trace=1000
```

At winedbg prompt: `cont`, reproduce hang (`RACE_WEEKEND -> OPEN_PRACTICE -> CONTINUE`), Ctrl+C in winedbg, then `info threads`, `thread <id>`, `bt`, `info stack` (focus on thread blocked in server wait / main thread). Paste output for mapping to exact owner.
- **Disk note:** `/home` ~98% full (39G free) at time of handoff; avoid large copies/builds.
- **No git push performed.** Push only on explicit user request after `python3 pre_push_check.py` passes.

## Next verifiable tasks

1. Capture winedbg Windows-side stacks/wait object for hung session (manual interactive run above) and map to exact blocking owner inside `0x4dd6d0` / restart state machine.
2. If owner identified, test one controlled runtime fix (single variable: Proton/Wine build, fsync/esync setting, or minimal content/profile isolation) and re-run with trace/screenshot/DXVK evidence.
3. After hang fixed, click DRIVE/TOREALTIME on monitor page and capture required in-game acceptance evidence (growing `GTR2_d3d9.log`, `xwininfo`, screenshots/frame capture, process/log status showing track load, car load, short driving session).
4. Keep docs consistent (`docs/gtr2-runtime-setup.md`, this handoff, `knowledge/topics/runtime-wine.md` as needed).
