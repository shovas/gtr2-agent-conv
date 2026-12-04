# GTR2 in-game acceptance plan

**Goal:** verifiable GTR2 GPU in-game acceptance on this host (NVIDIA GTX 1060, 580.196.07, Xvfb, UMU/Proton/DXVK32). **No acceptance claim** without evidence: track load, car load, short driving session; growing `GTR2_d3d9.log` (>13KB during load), `xwininfo`, screenshots/frame capture, process/log status.

**Baseline:** DXVK smoke verified (UMU-Proton-11.0-2e, DXVK v2.7.1 x86, GTX 1060, 800x600 D3D9 swapchain, GTR2 1280x1024 IsViewable). Blocker: silent exit/black screen on session-loading transitions; DXVK log stays ~13KB; no seh/page-fault/dump; `d3dx filter 0x4` warnings.

## Experiments (priority order)

1. **DXVK v3.2 x32 game-dir DLL** (gtr2.1 delta). Verify pinned `dxvk-3.2` x32 `d3d9.dll` (SHA-256 per gtr2.1 SETUP), place as `d3d9.dll` next to `GTR2.exe` in fresh sandbox, `WINEDLLOVERRIDES=d3d9=n;mscoree=d;mshtml=d`, keep 32-bit NVIDIA ICD/LD_LIBRARY_PATH/PV FSRO env. Smoke, then deterministic session load.
2. **Clean GE-Proton11-15 prefix**. Fresh prefix, GE-Proton11-15, same 32-bit ICD/DXVK v3.2 env; smoke then session load.
3. **Crash-cause capture** on any failure. `PROTON_LOG=1`, `WINEDEBUG=+seh,+err,+warn` (bounded), inspect steam log, dmesg, prefix dumps, UserData/LOG/trace. Escalate to `+module,+loaddll` or `winedbg --gdb` only if needed.
4. **Deterministic session-load path**. Fix same-session keyd bat; or persistent Win32 input daemon; calibrated pixel/template click; PLR/profile minimal steps; replay via in-game REPLAYS menu. Capture checkpoint screenshots.
5. **Plain Wine 11.21+DXVK32 controlled comparison**. Clean Wine prefix, explicit DXVK v3.2 d3d9.dll native override, same 32-bit NVIDIA ICD env; debug capture if silent exit.

## Evidence bundle per run ($TMPDIR/gtr2-evidence/<ts>/)
`env.txt`, `GTR2_d3d9.log`+size timeline, `xwininfo.txt`, screenshots, steam/proton/wine logs, `process.txt`, `notes.md` with smoke/track/car/driving pass-fail.

## Rules
Isolated scratch sandbox; read-only GTR2 source; Xvfb; `WINEDEBUG=-all` normal; bounded timeouts; `wineserver -k` between tests; no `csmt=0`; no game data in repo; no git push.

## 2026-12-03 status (active)

- **Env:** UMU-Proton-11.0-2e-x86_64 + steamrt4, DXVK v3.2 x32 `d3d9.dll` (native), NVIDIA 580.196.07 32-bit libs, i686 Vulkan ICD, `PV_FS_RO=/sb4tbusb`, Xvfb `:79`, `WINEDLLOVERRIDES=d3d9=n;mscoree=b;mshtml=d`.
- **Progress:** `+skipoptions` path restored (VA `0x4f33c8` jne `0x4f34a0`; `DAT_002ea58c` default 1 => Options_Setup returns 0, Game::Setup proceeds). Trace reaches full race loading: Game/Init/Restart, SafetyCar+Lister CAS, VidMan/Render/OnScreen/CamMan restart, hangs/spins at `PlayerFile::Restart` (98% CPU, EIP progressing, DXVK log init-only 14707 B, no new minidump).
- **Sandbox diagnostic patches (not root cause):** Sector penalty skip `0x56acd9`, `M_PenaltyEntry_GetPenaltyDriverIndex` ret0 `0x432070`, CameraMan null-null guard `0x410e8a`, Animation2 null-this `ret 4` at `0x576510`/`0x576550`. Original `GTR2.exe.bak` kept.
- **Blocker:** no track render/load, no car-in-world, no driving session. Need to get past `PlayerFile::Restart` hang and confirm DXVK log growth/rendering.
