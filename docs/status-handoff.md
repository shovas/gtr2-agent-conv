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

## Driving: achieved (straight-line garage exit); remaining: steering/restart

- **Verified drive:** fresh spawn (gear 0 neutral, ~1926 rpm) → pulsed clutch
  (`Q` 20 Hz) + single Shift-Up (`G`, 150 ms) → gear 1 (telemetry-verified) →
  clutch release → idle creep accelerates the car out of the box to
  **5.73 m/s**, position z −35.05 → −21.63 m (13.4 m), stopping/stalling at the
  pit wall. Reproduced twice. Evidence:
  `$HOME/tmp/opencode/gtr2_acceptance/` (`a5_drive_1.png`,
  `a5_full_0/4s/8s/12s.png`, `telem_full.log`, `telem_drive1.log`).
- **Required PLR preset (sandbox):** `Shift Mode="0"`, `Auto Clutch="0"`,
  `Basic Controls="1"` (stock 3/1 ignores gear keys). Pulsed shift trains
  overshoot gears; use single presses + telemetry verification
  (`$rFactorShared$` mapping via `/proc/<pid>/mem`, gear@240/rpm@244 —
  re-search the address every session).
- **Still open:** sustained throttle (pulsed throttle caps ~0.2), steering
  (pulsed/steady XTest steering registers ~0–0.06 — car goes straight),
  engine restart after stall (W/S in all variants: no effect; use Return to
  Garage). Turning onto the pit lane and lapping remain future work; a
  virtual joystick (uinput is root-only here) or XI2-level injection are the
  candidate routes.
- `vehicledata.spt` format still undeciphered (253-byte stride; no plain
  elapsed column) — shared-memory telemetry above is the feedback used.

## Rules reminders

- No `git push` without a new explicit prompt + `python3 pre_push_check.py`.
- Reference installs under `../` are read-only; sandbox edits only in the
  scratch copy (exe patches reversible via `.bak`; PLR edits backed up as
  `.bak-*`; never edit reference PLR).
- Kill game between runs by PID (`kill -9 $(pgrep -x GTR2.exe)`); host
  `wineserver -k` fails (`GLIBC_2.38`).
- Click by detected screenshot coordinates (see `gtr2_screen_nav.py` /
  `gtr2_x11_nav.py` in repo root), accounting for popups.
