# gog2portable runtime reference (wine/proton/dxvk/xvfb)

**Source:** `agentshare/gog2portable` (read-only shared repo, inspected 2026-12-03). This is a reference summary for our GTR2 runtime harness work; authoritative details remain in the source files.

## Why relevant

gog2portable runs Windows games on this same host (NVIDIA GTX 1060 6GB, driver 580.196.07, Vulkan 1.4.312, Xvfb) using Wine, UMU-Proton, DXVK, Steam Runtime, and a Python test harness. Its patterns directly apply to getting a capable-host GTR2 runtime harness running.

## Key source files

| File | Use for GTR2 |
|---|---|
| `tests/xvfb.py` | Robust Xvfb startup/readiness, file-backed Wine command output, Wine prefix init without DISPLAY, wineserver teardown, XTest key injection. |
| `tests/frame_capture.py` | Mapped-client frame capture, window geometry/bounds checks, WM-reparented window relocation, pixel-diversity heuristic. |
| `tests/wine_profile.py` | AppData/registry inventory and diff (side-effect observation). |
| `tests/run.py`, `tests/test_wine_launcher.py` | Harness orchestration patterns, prompt handling, cleanup. |
| `run-wine.sh` | Simple Wine launcher wrapper; SDL_VIDEO_WINDOW_POS default, virtual desktop, diagnostics. |
| `knowledge/topics/wine-validation.md` | Large troubleshooting/evidence log: UMU-Proton scratch setup, DXVK, x86 NVIDIA ICD/pressure-vessel, Xvfb pitfalls, cleanup, TMPDIR. |
| `knowledge/SUMMARY.md` | High-level validated state. |
| `tests/runtime_evidence.json` | Structured runtime dependency evidence schema. |
| `AGENTS.md`, `tests/README.md` | Test tiers, evidence discipline, publication guard. |

## Host/runtime facts (verified in gog2portable docs, same host)

- GPU: NVIDIA GeForce GTX 1060 6GB, driver 580.196.07, Vulkan 1.4.312. `vulkaninfo --summary` sees GTX 1060 and llvmpipe. Managed sandboxes may hide `/dev/nvidia*` and `/dev/dri` - check in allowed context.
- Xvfb: `/bin/Xvfb`, `/bin/xvfb-run` present. X11 sockets are under `/tmp/.X11-unix`; `TMPDIR` does not relocate them.
- Wine: no system wine installed; gog2portable used local Wine 11.17 build under `.wine-lab/runtime`. Our repo has `~/wine/bin/wine` (Wine 11.21) and other builds under `${TMPDIR:-/tmp}/opencode/gogwine`, `geproton*`.
- UMU-Proton: UMU Launcher 1.4.0 (zipapp, Python 3.11) used successfully; UMU-Proton 11.0-2e with Steam Runtime 4 and DXVK 2.7.1 rendered Night Lights x64 and Tcheco x86 on GTX 1060. GE-Proton 11-15 also referenced in GTR2.1 notes.
- Existing local GTR2 UMU artifacts: `${TMPDIR:-/tmp}/opencode/umu-gtr2/` contains `GE-Proton11-15-x86_64/`, `data/umu/steamrt4/` (Steam Runtime 4 platform 4.0.20261110.268882), `prefix/`, `prefix_gtr2config/`, dl/cache, and umu logs ending at "fsync: up and running". No `umu-run` binary in that dir; logs show umu-launcher 1.4.0 was used.

## Critical patterns to reuse

### 1. Xvfb startup (do not trust display number alone)

`tests/xvfb.py::virtual_display()`:
- Use `Xvfb -displayfd ... -screen 0 WxHx24 -nolisten tcp`.
- Continuously drain stderr; retain only first 256 KiB to avoid runaway logs on socket denial.
- After displayfd returns, verify child alive, probe `xwininfo -display :N -root`, verify child alive again. Only then yield.
- On failure, include Xvfb exit status and log tail; classify as environment failure, not game failure.
- Always close fds and `stop_process` in finally.

### 2. Wine command execution (avoid pipe-hang)

`run_wine_command()` writes stdout/stderr to a `TemporaryFile`, not pipes. Wine service descendants can inherit pipes and outlive the requested process, causing `subprocess.run(capture_output=True)` to hang. Use file-backed output for Wine boot/CMD/game/compiler/Mono calls. Keep bounded timeout; on timeout, read snapshot via `os.pread` and raise `WineCommandTimeout` with tail.

### 3. Wine prefix initialization

`initialize_wine_prefix(wine, env, timeout, wine_debug="-all")`:
- Copy env, remove `DISPLAY`, set `WINEDEBUG`.
- Run `wineboot -u` with file-backed output and timeout.
- On any failure, call `stop_wine_runner(None, wine, boot_env)` and re-raise/preserve diagnostics.
- Prefix creation success != game launch success.

### 4. Wine teardown

`stop_wine_runner(process, wine, env)`:
- Run `wineserver -k` (best-effort; status 1 can coexist with successful `-w` on this Wine build - observation, not guarantee).
- Always run `wineserver -w` even if `-k` fails/times out; successful `-w` confirms shutdown.
- Reap launcher process. Preserve original operation exception; report cleanup errors together.

### 5. Frame/window evidence

`frame_capture.py`:
- Do not sample root desktop. Find mapped client/drawing child; crop top-level center if no suitable child.
- Require mapped viewable window inside visible parent/X-root bounds. For WM-reparented clients, detect `WM_STATE` and send EWMH `_NET_MOVERESIZE_WINDOW` with StaticGravity; moving client inside clipped frame is ineffective.
- Pixel-diversity heuristic: >=32 sampled colors and >=10% non-dominant pixels (120x90 sample). Heuristic only - not proof of expected scene/gameplay.
- Missing DXVK log is missing evidence, not proof DXVK failed. Create/check writable `DXVK_LOG_PATH` before run.

### 6. UMU-Proton scratch setup (from wine-validation.md)

- UMU Launcher 1.4.0 zipapp needs Python 3.11 on this host (`python3` is 3.9). Invoke `umu-run-py311`/`python3.11 .../umu-run`.
- Set explicit `TMPDIR` (standard variable; `${TMPDIR:-/tmp}`, falling back to `/tmp`), `XDG_DATA_HOME`, `XDG_CACHE_HOME`, `UMU_FOLDERS_PATH`, `WINEPREFIX`, `GAMEID`, `PROTONPATH`, `UMU_RUNTIME_UPDATE=0` (if runtime already present/verified).
- UMU 1.4.0 auto-Proton download had selector issue against multi-arch release assets; workaround: manually download x86_64 archive + matching SHA-512, verify, extract to `.../Steam/compatibilitytools.d/`, set absolute `PROTONPATH`.
- For prefix executables use absolute Windows path (e.g. `C:\windows\system32\cmd.exe`); expect UMU host-path warning but Proton may say "Executable is inside wine prefix, launching normally" - check exit/output.
- Headless UMU command smoke can hang without DISPLAY; use Xvfb. Command smoke != GUI startup.
- Proton bundled `wine`/`wineserver` must not be run directly on host (GLIBC mismatch possible); keep inside UMU/Steam Runtime.
- `steamrt4` may be needed by UMU-Proton 11.0-2e; cached steamrt3 is not proof enough.

### 7. x86 DXVK / NVIDIA 32-bit (host-specific, scratch-only)

- 32-bit D3D9/Vulkan failures often due to missing x86 ICD/libs in pressure-vessel capture. Do not mix NVIDIA user-space versions; match host driver (580.196.07 here).
- gog2portable resolved Tcheco x86 by extracting matching NVIDIA 580.196.07 32-bit compat libs from official driver archive (`--extract-only`), adding X11 dependency symlinks from SteamRT i386, creating scratch ICD JSON with absolute `library_path`, setting `LD_LIBRARY_PATH` to extracted 32 dir only, and including both arch ICDs in `VK_ICD_FILENAMES`.
- Do not add SteamRT full i386 lib dir to `LD_LIBRARY_PATH` - caused `libc.so.6` GLIBC_PRIVATE loader failure in capsule-capture.
- Validate with game's own DXVK log showing NVIDIA D3D9/D3D11 device, not just helper output.

## GTR2-specific notes

- Our repo already has `docs/wine-runtime-guide.md`: Wine 11.21, Xvfb, software rendering, GTR2Dedicated.exe works; GTR2.exe client reaches CUBERealtime with `VIDEOMODE=0` but menu text blank; no in-game converted geometry verified. D3DX native dll helps fixmes, not menu text.
- `runtime_sandbox.py` protects read-only install; use it.
- `umu-gtr2` artifacts suggest prior UMU/Proton attempts; logs show "fsync: up and running" only - no evidence of rendered game/frame. Reproduce carefully with evidence capture.
- For capable-host acceptance, prefer GPU/DXVK path over llvmpipe software path where possible; capture DXVK device log and mapped frame/screenshot.

## Pitfalls (high value)

- `xvfb-run -a` can be unreliable with Wine; prefer explicit Xvfb + readiness probe.
- `TMPDIR` does not move X11 sockets or Wine server lock dirs; inspect only owned stale lock-only residue after server stopped.
- Wine server lock-only dirs under `/tmp/.wine-UID` can be recreated; never move live/other-user files.
- `DISPLAY` unset for `wineboot -u` avoids control.exe hang on this host.
- "No DXVK log" != DXVK failed. Black/white screenshot != no GPU. Window title regex may miss Proton Unity/game titles.
- `WINEDLLOVERRIDES` for diagnostics can cause missing-runtime failures; separate diagnostic override from real launch policy.
- Don't claim in-game acceptance without mapped window/frame/log evidence on capable host.

## 2026-12-03 GTR2 harness verification (this host)

- **UMU smoke:** `umu-run` 1.4.0 + `UMU-Proton-11.0-2e-x86_64` + steamrt4 + Xvfb `:79` ran `C:\windows\system32\cmd.exe /c ver` -> `Microsoft Windows 10.0.19045` (success). Expected non-fatal warnings: amdxcffx64.dll copy, dbus-launch, game-drive path.
- **GTR2.exe (PE32, 32-bit) under Proton/DXVK:** launched via UMU-Proton in existing scratch sandbox; no GTR2 window after 45s. Only `xalia_dxgi.log` produced; xalia saw NVIDIA GTX 1060 via DXVK but GTR2 produced no DXVK log/window. Likely 32-bit Vulkan ICD/loader gap (host has only x86_64 Vulkan ICDs; no 32-bit NVIDIA ICD/libs found).
- **GTR2.exe under Proton + `PROTON_USE_WINED3D=1`:** also no window after 45s (needs further debug; WINEDEBUG suppressed).
- **GTR2.exe baseline under plain Wine 11.21 (`~/wine/bin/wine`, `LIBGL_ALWAYS_SOFTWARE=1`, Xvfb `:79`):** window appeared - `xwininfo`: `"GTR2"` 1280x1024+0+0, IsViewable, TrueColor depth 24. Confirms sandbox/display functional.
- **32-bit DXVK blocker:** to use DXVK/GPU for GTR2, host needs matching 32-bit NVIDIA Vulkan ICD/libs in pressure-vessel capture (see gog2portable x86 NVIDIA 580.196.07 extraction workaround). No NVIDIA .run archive or 32-bit libs found in searchable locations.

## Suggested next actions for our project

1. ~~Verify/install UMU Launcher 1.4.0~~ **Done** (2026-12-03, `~/.local/bin/umu-run`).
2. ~~Smoke test cmd.exe through UMU-Proton~~ **Done** (2026-12-03).
3. **GTR2 GPU path:** obtain/install matching 32-bit NVIDIA 580.196.07 Vulkan user-space libs/ICD for pressure-vessel (or install distro i686 NVIDIA libs matching driver) and retry GTR2.exe with DXVK; capture DXVK device log + mapped window/screenshot.
4. **Debug Proton/WineD3D GTR2 no-window:** rerun with `WINEDEBUG=+err,+warn` (bounded) to identify why Proton wined3d path produced no window; compare with plain Wine 11.21 working baseline.
5. **Runtime acceptance smoke:** once GTR2 window renders reliably on GPU path, run `docs/runtime-acceptance-harness.md` smoke protocol (menu, track load, car load, short session) with evidence capture.
6. Document evidence in `docs/runtime-validation.md`; do not claim acceptance without clear in-game/menu/track evidence.
