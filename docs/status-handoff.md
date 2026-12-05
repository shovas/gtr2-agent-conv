# Session handoff — 2026-12-05

Snapshot for clean-context resumption. Canonical setup recipe:
`docs/gtr2-runtime-setup.md` (see its 2026-12-05 update section). History:
`CHANGES.md`, `knowledge/CHANGELOG.md`, `docs/open-issues-research.md`.

## Repository state

- Branch `master`, ahead of `origin/master`, **not pushed** (push only on
  explicit prompt after `python3 pre_push_check.py` passes).
- Scratch runtime sandbox (disposable, full copy — never symlink assembly):
  `$HOME/tmp/opencode/gtr2_full_sandbox` (copy of
  `../isimotor/GTR2Steam`; `GTR2.exe` original, SHA256
  `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`,
  `GTR2.exe.bak` kept). Prefix:
  `$HOME/tmp/opencode/gtr2_gpu_probe/pfx`. Launch script (scratch,
  canonical copy in setup doc): `/tmp/run_gtr2_menu.sh`. Xvfb `:79`.
- Disk: `/home` ~98% full (~38G free) — avoid large copies/builds.

## Current verified state

- **Menu, GTR2Config, monitor, cockpit entry all work** under
  UMU-Proton-11.0-2e + steamrt4 + DXVK (native `d3dx9_*` overrides) on Xvfb :79,
  NVIDIA GTX 1060. Evidence: screenshots in
  `$HOME/tmp/opencode/gtr2_acceptance/` (`accept_00_main.png`,
  `accept_01_summary.png`, `accept_02_monitor.png`,
  `accept_04_cockpit_garage.png`, `controls_*.png`), growing
  `GTR2_d3d9.log` at load, trace Restart chain to `PlayerFile::Restart`,
  `vehicledata.spt` growing in-session.
- **DRIVE crash fixed (sound):** pressing DRIVE crashed at `0x548FB1`
  (null DirectSound endpoint `0xb6a2ec`) because `winealsa` had no usable
  device (container ALSA `default` undefined; `/dev/snd` ACL-denied). Fix:
  prefix registry `HKCU\Software\Wine\Drivers\winealsa.drv`
  `ALSAOutputDevices` = `REG_MULTI_SZ "null"`. Dump count frozen at 111 since
  the 2026-12-05 05:53 crash. Details: setup doc, 2026-12-05 update.
- **Trace stopping at `PlayerFile::Restart()` on the monitor is idle, not a
  hang** (supersedes the Dec 4–5 "hang 204" framing). CONTINUE needs the
  confirmation-tick click (canvas ~(660,300)) when the popup appears.
- **Keyboard profile (sandbox only):** `Basic Controls="1"` (KEYBOARD),
  arrows drive/steer, Shift Up=`G`, Shift Down=`J`, First Gear=`F`,
  Clutch=`Q`, **Ignition=`W`, Starter=`S`** (stock: unbound), `No AI Control="0"`.
  Full in-game-verified tables: setup doc. Input quirks: top-window focus,
  ≥0.3 s holds for toggles, Home/PgUp cycle cameras — avoid for gears.
- **Arrow overlays** (`PIT OUT`, corner icons) are direction indicators only,
  not input prompts.

## Open item: sustained driving (car movement)

- Early throttle holds from the garage did not move the car; chase-cam HUD
  showed the MoTeC RPM needle at zero under throttle. Leading hypothesis:
  engine off/stalled and/or spawn in a high gear (agentshare: "the car can
  start in any gear (the display showed 3 at the box)" — shift to 1st with
  clutch held, verified via telemetry, before throttling).
- Next test (bindings now in place, game currently at Controls page):
  Main Menu → OPEN PRACTICE → CONTINUE → DRIVE (detected red-button center,
  canvas ~(759,554)) → chase cam (PgUp) + HUD on (`2`, long hold) → check RPM
  needle at spawn → if zero, tap Ignition `W`, hold Starter `S` ~2 s → hold
  Clutch `Q`, hold First Gear `F` 0.6 s, release → throttle Up with screenshots
  every 2 s (expect RPM rise + forward creep out of the garage box).
- `vehicledata.spt` format still undeciphered (253-byte sample stride
  confirmed; no plain float32 elapsed column found) — visual HUD/screenshot
  diffs are the current feedback. Agentshare telemetry via
  `Plugins/rFactorSharedMemoryMap.dll` is the Windows-side alternative.

## Rules reminders

- No `git push` without a new explicit prompt + `python3 pre_push_check.py`.
- Reference installs under `../` are read-only; sandbox edits only in the
  scratch copy (exe patches reversible via `.bak`; PLR edits backed up as
  `.bak-*`; never edit reference PLR).
- Kill game between runs by PID (`kill -9 $(pgrep -x GTR2.exe)`); host
  `wineserver -k` fails (`GLIBC_2.38`).
- Click by detected screenshot coordinates (see `gtr2_screen_nav.py` /
  `gtr2_x11_nav.py` in repo root), accounting for popups.
