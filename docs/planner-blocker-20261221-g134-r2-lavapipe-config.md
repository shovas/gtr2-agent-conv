# G134 R2/R3a report — lavapipe + GTR2Config adapter re-bind; remaining stall

- **Date:** 2026-12-21
- **Guidance:** `docs/planner-guidance/G134-20261221-runtime-r2-lavapipe-config-rebind-and-premise-corrections.md` (ACTIVE)
- **Environment:** Wine 11.22 (modern WoW64), Xvfb `:79` 1280x1024x24, prefix
  `/tmp/opencode/gtr2_standalone_prefix`, full-copy scratch sandbox from the
  preserved working sandbox, `VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.x86_64.json`
  (Mesa lavapipe / llvmpipe 26.1.1), `LP_NUM_THREADS`, documented DLL overrides,
  `ulimit -u 400`, nice/ionice, `WINEDEBUG=-all`.
  `tools/gtr2_wine_env.py --check` = PASS (24 checks).

## Pre-registered criteria (R2 / R3)

- **R2 PASS:** GTR2 trace reaches `PlayerFile::Restart`/session within 300 s
  without a pinned-CPU busy loop.
- **R2 FAIL:** `VidMan::Enter` -> `Game::Exit` again, GTR2Config cannot
  save/change `VIDEOGUID`, or crash/minidump.
- **R3a:** same lavapipe env with DXVK device-identity override
  (`customVendorId=0x10de`, `customDeviceId=0x1c03`,
  `customDeviceDesc="NVIDIA GeForce GTX 1060"`), one GTR2 run; discriminates
  adapter identity vs capability rejection.
- One game instance at a time; no mixed variables per game run.

## Results

### R2-pre: GTR2Config adapter re-bind (config dialog, not a game run)

| attempt | outcome |
|---|---|
| 1 | dialog up 3 s; helper failed (`ModuleNotFoundError: gtr2_x11_nav`, cwd=sandbox); 90 s timeout `EXIT=124`; `Config.ini` unchanged |
| 2 | dialog up 2 s; `XSetInputFocus` -> `BadMatch` (window not viewable yet); 90 s timeout `EXIT=124`; `Config.ini` unchanged |
| 3 | dialog up 2 s, waited 8 s; focus set successfully on `0xa00001` ("GTR2 Configuration" 467x375+406+337); `Return` sent; **GTR2Config exit 0**; `Config.ini` saved |

Attempt 3 saved `Config.ini`:
`VIDEOGUID 3EACEB27-4097-191D-721F-E19351F8174C ->
6173656D-3632-312E-2E31-000000000000` (ASCII shape "mesa-26.1.1"), plus
`VIDEOMODE 1->2`, `VIDEORAM 256->-10`, `SYSTEMRAM 0->2047`,
`OBJDETAIL 0->3`, `TEXDETAIL 0->1`, `RUNBENCHMARKS 0->1`, `[AUTOLAUNCH]`
dropped, and some path keys uppercased.

Per G134, the unsafe/dropped values were not kept: the game run used
`Config.ini = backup` with **only the new `VIDEOGUID` replaced**
(`VIDEOMODE=1`, `VIDEORAM=256`, `[AUTOLAUNCH]` restored), i.e. a single
variable vs R1. The GTR2Config-saved bytes were not retained separately
(key diff recorded here).

### R3a: DXVK device-identity override (one GTR2 run)

- `DXVK_CONFIG_FILE` was read (`Found config file`), override applied to the
  reported description, but the reported vendor/device stayed
  `0x1002 / 0x73df` (llvmpipe), i.e. `customVendorId`/`customDeviceId` did not
  take effect in DXVK 3.2 for this device.
- Trace: `Game::Enter -> VidMan::Enter -> Game::Exit -> ... -> OSMan::Exit`
  (same as R1). No `PlayerFile::Restart`.
- **R3a FAIL** as a discriminator (identity override ineffective / rejection
  unchanged).

### R2: GTR2 control with the GTR2Config-derived VIDEOGUID (one GTR2 run, 300 s)

- DXVK log now shows a full device and swapchain for `GTR2.exe`
  (1280x1024, 4 images, `VK_PRESENT_MODE_IMMEDIATE_KHR`), gamma-ramp warnings.
- Trace: `Game::Enter -> VidMan::Enter -> Game::Setup -> Options::Setup ->
  4x tire_manager "Non-existent tire brand" -> (stall)`.
- Sampled **94.4% CPU** at 19 s; `RUN_EXIT=124` after the 300 s timeout.
- No `SpecialFX::Setup`, no `PlayerFile::Restart`, no minidump.
- **R2 FAIL** (timeout/busy loop, no session).

## Offline comparison with the archived working trace (R3b, no launch)

Working Dec 16 trace: `VidMan::Enter` (151) -> `Game::Setup` (158) ->
`Options::Setup` (160) -> 4x `tire_manager` -> `SpecialFX::Setup` ->
`Steward::Setup` -> `DynMan::Setup` -> `Sound::Setup` -> `OnScreen::Setup` ->
`VidMan::Setup` -> `PlayerFile::Setup` -> `PlayerFile::Restart` (204).

R2 trace: `VidMan::Enter` (180) -> `Game::Setup` (187) -> `Options::Setup` (189)
-> 4x `tire_manager` (190-193) -> stall.

The stall is immediately after `Options::Setup`, before `SpecialFX::Setup`.

## Interpretation

- The adapter GUID was the `VidMan::Enter` gate: with the GTR2Config-saved
  GUID, video initializes fully under lavapipe (R2 got past `VidMan::Enter`
  into `Game::Setup`/`Options::Setup`; R1/R3a exited at `VidMan::Enter`).
- The remaining pinned-CPU stall is the same class as the G129 busy loop and
  reproduces under **lavapipe**, so it is not specific to the NVIDIA Vulkan
  path. It sits between `Options::Setup` and `SpecialFX::Setup`.
- `.HDC` lines are known nonfatal setup lookups (the working trace contains the
  same block) - they are not the failure.
- Driver premise correction: archived working Dec 16-18 DXVK logs already
  reported NVIDIA 580.196.11; G129's 580.196.07 downgrade premise is
  unsupported and G129 is superseded.

## Deviations

- R3a was executed before the R2 game run because GTR2Config could not be
  operated in the first two attempts. Each game run still changed one
  variable vs R1 (R3a: DXVK identity override; R2: `VIDEOGUID` only). The
  GTR2Config attempts are config-dialog runs, not game instances.
- The run wrappers were reaped by the launching shell (SIGHUP) in some cases;
  `RUN_EXIT` was recovered from the log when the wrapper survived, and the
  timeout outcome is visible in the R2 log (`RUN_EXIT=124`). No game process
  was left running; the prefix wineserver was killed after each run.

## Next step (needs a new single-variable lead)

No further run is pre-registered. The next useful diagnostic would be a
bounded sample of the stuck process between `Options::Setup` and
`SpecialFX::Setup` (e.g. `eu-stack`/`gdb` on the busy loop, or DXVK debug
logging) to identify the loop, rather than repeating the same launch.

## Evidence

`../gtr2-project-archive/runtime-evidence/g134-r2-lavapipe-20261221/`:
`Config.ini.before`, `Config.ini.used`, `gtr2config2.log`,
`config2_console.txt`, `config_dialog2.png` (black), `r3a.log`, `dxvk.conf`,
`r2.log`, `trace.txt`.

## Follow-up 2026-12-21 (menu-interaction diagnostic, lavapipe)

A second instrumented run on a private 640x480 Xvfb (`:81`) with the same R2
`Config.ini`/GUID and environment was sampled every 25 s for 300 s:

- `trace.txt` stayed at **192 lines** (last line: 4x `tire_manager`) for the
  whole run while the process used **~90-95% CPU**.
- Screenshots were **not black** (38k-45k colors, mean ~0.32) and changed
  slightly between samples; OCR showed the GTR2 main menu
  (`SINGLE-PLAYER` / `MULTI PLAYER` / `RACE WEEKEND` / `CHAMPIONSHIPS`).
- Main-thread samples alternated between Wine server read/wait,
  `sched_yield`/`NtYieldExecution`, and `NtUserPeekMessage` ->
  `process_driver_events`.
- `strace -c` (6 s): `rt_sigprocmask` 1667, `read` 849, `write` 521,
  `getrusage` 284, `writev` 313, `futex` 283, `sched_yield` 142.

**Interpretation:** the trace file lags/is buffered and is **not** a reliable
hang indicator; the main thread is in the UI message pump while llvmpipe
worker threads rasterize. This refines R2: it is an interactive-render state,
not a crash or a frozen trace point.

**Interaction on the same run:** `Return` navigated main menu -> single-player
submenu -> Race Weekend summary (Velopark, stock class). After entering the
summary, further input (`Return`/`Down`/`Escape` and XTest clicks, including
the CONTINUE button) produced no pixel change; the window stayed alive and
rendering. Absolute XTest mouse clicks were never reliably registered (GTR2
uses relative DirectInput mouse), so CONTINUE activation is unresolved.

**Deviation:** the screenshots/logs of this follow-up were observed in-session
but cleaned with the scratch directory instead of archived; the measured
values above are the durable record. No game instance remains; Xvfb `:81`,
GTR2 and the prefix wineserver were stopped.

## Follow-up 2026-12-21 (keyboard-only navigation attempt)

One bounded run on the same 640x480 lavapipe R2 config tried a keyboard-only path
(`Return`, `Return`, `Tab`, `Return`, `Down`, `Return`, `Space`) with a screenshot
after each step:

- All OCR snapshots stayed on the main/single-player menu screens; the sequence
  did **not** reach the Race Weekend summary (the earlier summary was reached
  with a mouse click on RACE WEEKEND). The submenu appears to require a hovered
  item, which keyboard alone did not provide.
- The process profile was unchanged: ~98.6% CPU, `trace.txt` at 192 lines, main
  thread in a Wine server call (`read_reply_data -> server_call_unlocked ->
  NtReleaseMutant`), llvmpipe threads rasterizing.
- `strace -c` (8 s): `rt_sigprocmask` 6,943, `writev` 1,323, `read` 3,578,
  `write` 2,148, `futex` 1,108, `getrusage` 1,119, `sched_yield` 559.

Outcome: no session loaded; the earlier post-summary input freeze was not
re-reached, so it remains unresolved. The process is again an interactive
render state, not a trace-point hang. Cleanup: GTR2 was killed by the script;
Xvfb `:81` and the prefix wineserver were stopped after the run.

## Follow-up 2026-12-21 (relative-mouse navigation attempt)

One bounded run on the same 640x480 lavapipe R2 config tried relative-mouse
hover/activation (`XTestFakeRelativeMotionEvent`) plus hover-then-`Return` and
long-hover absolute clicks for RACE WEEKEND and CONTINUE, with a screenshot
after each step.

- The driver script aborted after its first screenshot (navigation helper
  error; its stderr was not captured because it ran detached), so no later
  screenshots exist and no click/hover sequence was delivered.
- End-state profile was unchanged: ~98.9% CPU, `trace.txt` at 192 lines, main
  thread in a Wine server call (`read_reply_data -> server_call_unlocked ->
  NtReleaseMutant`), llvmpipe raster threads.
- `strace -c` (8 s): `rt_sigprocmask` 7,021, `writev` 1,336, `read` 3,617,
  `write` 2,174, `futex` 1,123, `getrusage` 1,122, `sched_yield` 561.

Outcome: no session loaded. This attempt added no navigation evidence; the
next attempt should run the navigation driver in the foreground with captured
stderr (or use the existing `gtr2_drive_linux.py` harness), not another blind
launch. Cleanup: GTR2 killed by the script; Xvfb `:81` and the prefix
wineserver stopped afterwards.

## Follow-up 2026-12-21 (corrected foreground navigation driver)

After fixing the driver (explicit `XTestFakeRelativeMotionEvent` argtypes), one
more bounded run delivered the full sequence (Return, click RACE WEEKEND,
relative jiggle, hover CONTINUE, Return, click CONTINUE):

- UI step diffs were negligible (43/36/38/35 pixels), i.e. the clicks did not
  change the screen this run (whereas the crashed run's RACE WEEKEND click
  changed ~57,750 pixels and showed the summary) - the startup/UI state is
  **intermittent across runs**.
- End profile differed too: process **6.3% CPU**, main thread in
  `enumerate_key` (registry/key-name enumeration), `trace.txt` 188 lines.
- No session loaded; no `PlayerFile::Restart`.

This high run-to-run variance is consistent with a startup race rather than a
deterministic menu state. Evidence archived in
`runtime-evidence/g134-nav-race-20261221/` (`fg_*.png`, `nav_driver.log`,
`nav_driver.py`, `result.txt`, `run.log`). Cleanup: GTR2 killed by the script;
Xvfb `:81` and the prefix wineserver stopped afterwards.

## Breakthrough 2026-12-21 - session loaded under lavapipe

A repeated-launch comparison (2 runs, identical fixed-timeline driver) and one
follow-through run:

- Both comparison runs: the RACE WEEKEND click was responsive (~58,300 px
  change under the 800x600 canvas mapping) and the CONTINUE click changed
  ~56,681 px; `trace.txt` advanced from 192 to 203 lines
  (`Game::Init` / `VidMan::Init`).
- Follow-through run: 204 lines right after CONTINUE; at t=15 s **240 lines and
  `PlayerFile::Restart()` present** (`SESSION REACHED`); the screenshot is the
  GTR2 **"LOADING..."** screen; process ~49.8% CPU; main thread in
  `NtWaitForAlertByThreadId`.

**Conclusion:** the earlier "stall" was menu-idle plus trace buffering, and a
session **does load** under lavapipe at 640x480 with the GTR2Config-derived
`VIDEOGUID`. Runtime validation can resume (enter the session/DRIVE, then N32
SCGT smoke, N17/N18, N13 HAT, G102 candidates). Driving/telemetry/playability is
still unproven. Evidence
`runtime-evidence/g134-lavapipe-session-load-20261221/` (`trace.txt`,
`f_follow_1.png` loading screen, `follow.log`, `state.txt`).

## Follow-up 2026-12-21 - post-`PlayerFile::Restart` loading does not complete

One bounded run on the working lavapipe path navigated to CONTINUE and then polled the
screen every 10 s for 180 s after `PlayerFile::Restart()`:

- `PlayerFile::Restart` appeared 13 s after CONTINUE; `trace.txt` then stayed at
  **240 lines** for the whole 180 s.
- Screenshots at 10/100/180 s were byte-identical and still the GTR2 **LOADING**
  screen (8,461 colors, mean 0.057); OCR found no monitor/DRIVE text.
- Process stayed alive (~21.3% CPU average over the run).
- No DRIVE target was found, so no session entry/telemetry was produced.

So a session *loads* to the `PlayerFile::Restart` marker but the loading screen does
not transition to the monitor within 180 s under lavapipe. The next step is to test
whether the monitor accepts `Return` (default action) or to identify the DRIVE
control from the rendered screen, rather than waiting longer.

**Deviation:** the run script killed processes by `pgrep -x GTR2.exe`; a GTR2.exe
belonging to another workspace was visible on the host. No harm was observed, but
future scripts must filter by the owned sandbox path/PID, never by process name alone.
Evidence `runtime-evidence/g134-lavapipe-loading-stall-20261221/`.

## Session ENTERED under lavapipe 2026-12-21

One bounded run on the proven lavapipe path after `PlayerFile::Restart()`:

- The monitor screen was up (pre-`Return` screenshot 19,348 colors, mean 0.309).
- `Return` changed 6,876 px (monitor highlight); a second `Return` changed 20 px.
- A center click (canvas 400,300) changed **73,299 px** and the screenshot is the
  **cockpit view in the pit lane** (`PIT OUT`, gear 1, driver A. Priaux).
- `trace.txt` remained buffered at 240 lines during the interaction; the
  screenshot is the authoritative evidence, not the trace tail.

This is the first in-session (cockpit) state reached under lavapipe. Driving
input, telemetry and a lap are still unproven, and G102 remains open.
Evidence `runtime-evidence/g134-lavapipe-session-entry-20261221/`
(`center_click.png` cockpit, step screenshots, `drive.log`, `trace.txt`).

## Telemetry attach under lavapipe 2026-12-21

- The drive harness attached to the running game's shared telemetry mapping:
  `telem base=0x80b0000 name='BMW 320si E90 2008'`, start
  `gear=0 rpm=0 yaw=3.4 pos=(38.50,0.34,237.86)` - telemetry/shared memory works
  in the lavapipe session.
- It aborted with `engine not running at start (need fresh DRIVE spawn)`.
  Sending ignition (`w`) and starter (`s`; PLR `Ignition=17`, `Starter=31`) did
  not raise rpm in the cockpit spawn reached by the center click.
- Harness defect fixed: `Telem` selected `pgrep -x GTR2.exe | head -1`, which
  picked another user's GTR2 process and raised `/proc/<pid>/mem`
  PermissionError. It now selects only same-UID GTR2 processes
  (`find_gtr2_pid`/`_same_uid`) with an explicit `--pid` override;
  `tests.test_gtr2_drive_linux` covers it.
- Remaining gap: the cockpit spawn has the engine off; the harness needs a
  DRIVE-style spawn (engine running) or a working in-car start sequence.

Evidence `runtime-evidence/g134-lavapipe-telemetry-attach-20261221/`.

## Driving verified under lavapipe 2026-12-21

The DRIVE button was clicked at its real position (monitor bottom-right; root
(602,440) = 800x600 canvas (752,550) - an earlier click passed canvas (600,440)
and missed). The car then spawned engine-running and `gtr2_drive_linux.py`
drove it for 45 s:

- telemetry `base=0x80d0000 name='BMW 320si E90 2008'`, 2,000+ samples valid;
- gear 1, rpm 768 -> 1863, speeds 0.7-5.1 m/s;
- position (38.49, 237.82) -> (16.98, 61.39) in XZ = ~178 m of path through
  phases box -> merge -> pit.

This is the first verified car movement under lavapipe. A completed lap,
N17/N18 acceptance and the N32 SCGT smoke can now be run on this path;
playability beyond 45 s is still unproven. Evidence
`runtime-evidence/g134-lavapipe-drive-movement-20261221/`.

## Full-lap attempt under lavapipe 2026-12-21

A 420 s harness run on the working path drove for **159 s** with valid telemetry
(7,400 samples, `BMW 320si E90 2008`) and reached the main lap (`pit exit ->
main lap=0` at t=158.8). At t=159.1 the harness aborted with a genuine
corridor violation:

```
FAILURE reason=off_track_corridor phase=main pos=(11.2,-442.3) k=98
        side=left lat=11.39 half_width=9.00 excess=2.39 margin=2.0
```

So the car drives out of the pit and onto the main lap, but the harness driver
overshoots the first corner under software rendering; no completed lap was
captured. This is a driver-robustness gap, not a runtime/load failure.
Evidence `runtime-evidence/g134-lavapipe-lap-attempt-20261221/`.

## AI-control attempt under lavapipe 2026-12-21

Scratch PLR set `No AI Control="0"`, the car was spawned with DRIVE, and `i`
(Toggle AI Control, DIK 23) was pressed. Telemetry for the next 240 s showed
the car **stationary** at the pit position: `lap=0 gear=0 rpm=1857 v=0.00
pos=(38.5,237.9)` at every 2 s sample. AI control did not engage/drive under
lavapipe, so the harness-driven path remains the only one that produces
movement. Evidence `runtime-evidence/g134-lavapipe-ai-control-20261221/`.

## Slowed lap attempt (speed-scale 0.7) 2026-12-21

Added `--speed-scale` to the harness (scales the corner speed-cap profile; pure
helper `scale_speed_profile` with tests). A run at 0.7 aborted early:
`FAILURE reason=stalled phase=box pos=(38.3,237.2)` at t=8.0 - the car did not
leave the pit box, so the k=98 corridor test was not reached. This may be the
same intermittent spawn behavior seen earlier; a slower cap in the box phase is
not proven safe. Evidence `runtime-evidence/g134-lavapipe-slow-lap-20261221/`.

## Targeted cap-window lap attempt 2026-12-21

With `--cap-window 98:10:0.55` (local speed cap around the failing corner) the run
reached the main lap at t=151.2 and failed at the same corner:

```
t=151.6 FAILURE reason=off_track_corridor phase=main pos=(12.3,-442.5) k=98
        side=left lat=11.00 half_width=9.00 excess=2.00 margin=2.0
```

The lateral excess improved marginally (11.39 -> 11.00 m) but the corridor was
still violated exactly at the margin boundary. A local speed cap alone is not
the fix; the next lever is steering/lookahead or the racing-line target at the
pit-exit corner. Evidence `runtime-evidence/g134-lavapipe-capwindow-lap-20261221/`.

## merge_main fix verified; new frozen-position guard 2026-12-21

With the `merge_main` phase the pit-exit corridor failure is gone:

```
t=159.6 pit exit -> main merge (lap=0)
t=162.6 merged to main lap=0 lat=3.4
FAILURE reason=telemetry_invalid detail=telemetry_invalid:frozen_position_while_moving_window:speed=6.8,disp=0.00,dt=1.19
done phase=main t=192.0
```

The car merged onto the main line (lat 3.4 m) and drove ~30 s before the telemetry window validator aborted on a frozen position while speed was non-zero. This is either a low-FPS position-update lag (software rendering) or a real wall wedge; the harness wedge-recovery path cannot run because the validator aborts first. Next fix: route this specific reason to unstick recovery or widen the window for low frame rates, with evidence from the CSV position history.
Evidence `runtime-evidence/g134-lavapipe-mergemain-lap-20261221/`.

## Widened frozen-position window result 2026-12-21

`TelemetryWindowValidator` window widened 0.6 -> 2.0 s (still 3 consecutive
evaluations). The rerun merged to main at t=154.8 (lat 3.8), then failed:

```
FAILURE reason=telemetry_invalid
  frozen_position_while_moving_window:speed=10.9,disp=0.00,dt=3.99
```

A 4 s window with exactly zero displacement at 10.9 m/s is **not** low-FPS lag:
it is a real position freeze (wall wedge with spinning wheels, or a stale
position field). The widened window did its job by distinguishing that. The
harness unstick path requires `speed<0.4`, so it cannot recover this state -
the next fix is to route sustained frozen-position to the unstick recovery.
Evidence `runtime-evidence/g134-lavapipe-frozenpos-lap-20261221/`.

## Unstick-routing lap attempt 2026-12-21

The unstick routing is implemented and tested (`wedge_condition`; frozen-only
window problems are nonfatal), quick tier 595/66 green. The lap attempt could
not exercise it because this launch hit the known spawn variance: the DRIVE
click did not produce an engine-running car (`start gear=0 rpm=0`, in-car start
fallback stayed at rpm 0), so the harness aborted at start. This is the same
intermittent UI/spawn behavior recorded earlier, not an unstick failure.
Evidence `runtime-evidence/g134-lavapipe-unstick-lap-20261221/`.

## DRIVE-retry lap attempt 2026-12-21

The in-instance retry worked: the first telemetry read after DRIVE showed
`rpm=1857 gear=0` and the harness proceeded. The drive then repeated the
verified merge and failed later at another corner:

```
t=158.1 pit exit -> main merge (lap=0)
t=161.0 merged to main lap=0 lat=3.5
t=192.7 FAILURE reason=off_track_corridor phase=main pos=(65.8,-327.1) k=129
        side=right lat=-8.68 half_width=6.47 excess=2.21 margin=2.0
```

No frozen-position wedge occurred, so the unstick route was not needed. The
remaining gap is driver cornering quality (overshoot at k=129, 2.21 m beyond
the margin); the next tune is stronger corridor counter-steer / lower
near-edge speed, not runtime bring-up.
Evidence `runtime-evidence/g134-lavapipe-retry-lap-20261221/`.

## Unstick routing exercised at runtime 2026-12-21

With the strengthened counter-steer the run again spawned engine-running (retry) and merged
(lat 3.6), then at the k=129 corner:

```
t=190.0 UNSTICK #1 at (61,-329) gear=1 reverse=2.0s steer=0.00
FAILURE reason=no_progress_after_unstick phase=main pos=(61.1,-329.1) k=129 unsticks=1
```

So the frozen/wedge routing did run the reverse recovery, but the car did not move
after it (no progress) and the harness aborted. The car is genuinely wedged at
k=129; reverse for 2 s did not free it. A completed lap is still not captured.
Evidence `runtime-evidence/g134-lavapipe-unstick-verified-20261221/`.

## Reworked-recovery lap attempt 2026-12-21 (box stall)

Engine came up via retry (`rpm=1857`), but the harness aborted in the box phase:
`FAILURE reason=stalled phase=box pos=(37.1,234.0)` at t=10.2 - the car did not
leave the pit box this run, so the reworked recovery was not exercised again.
This is the known intermittent spawn/drive variance. Evidence
`runtime-evidence/g134-lavapipe-box-stall-20261221/`.

## Multi-attempt lap loop 2026-12-21

One game instance, up to three harness attempts (the car stays in the session):
attempt 1 drove to the main lap and failed off-track at k=131
(`lat=-9.41 half_width=6.03 excess=3.39`); attempts 2/3 aborted engine-off at
the stopped position (`rpm=0`), so no recovery was exercised and no lap was
captured. The harness driver's cornering quality remains the limiting factor;
repeated within-session attempts do not reset the car state.
Evidence `runtime-evidence/g134-lavapipe-loop-lap-20261221/`.

## Curvature-aware lookahead lap attempt 2026-12-21

Attempt 1 stalled in the box (`pos=(38.3,237.1)`, t=6.7) and attempt 2 aborted engine-off, so the curvature-aware lookahead was not meaningfully exercised at runtime. Box-phase spawn variance persists. Evidence `runtime-evidence/g134-lavapipe-curv-lap-20261221/`.

## N32 SCGT runtime load attempt 2026-12-21 (discrimination)

Prepared sandbox: converted ATLN4 package + generated ATLD.AIW, PLR Track File/AI Database pointed at ATLN4. The lavapipe launch produced no CUBE/AIW/material errors, but GTR2.exe exited at `VidMan::Enter -> Game::Exit` (DXVK log for GTR2.exe never reached `Creating device:`; GTR2Config was auto-launched) and the trace ended with `OSMan::Exit` at 187 lines. The ATLN4 track was therefore never loaded - this is the known startup/VidMan variance, not an ATLN4 rejection. Telemetry was unavailable because the process had exited. Next: retry until `VidMan::Enter` passes (as in earlier runs), then verify `PlayerFile::Restart` and the absence of track-load errors.
