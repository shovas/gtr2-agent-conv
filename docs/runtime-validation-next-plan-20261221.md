# Runtime-validation next plan — 2026-12-21 progress review

> Standalone mission-update file: `docs/current-mission.md` (and the old
> `docs/planner-guidance/` index) are currently dirty under the in-flight
> MACP-removal WIP (`worker-remove-macp`, dirty/staged edits at 17:24), so this
> plan was not merged into those files to avoid mixing another agent's WIP.
> Integrate the "Next steps" below into `docs/current-mission.md` §13.5 once
> that work lands.

## Progress reviewed (commits `891d4d57`…`5344a9bf`)

- `891d4d57` — harness startup now prints `speed_scale`, `cap_window` and
  `frozen_window` (Step 3 parameter recording).
- `dc0d7cd0` — T1-complete bounded 3-launch loop on the NVIDIA path
  (Velopark PLR/AIW): sessions loaded intermittently; the one driving launch
  reached the main lap then `FAILURE reason=stalled phase=main` at
  `pos=(109.1,-284.4)` after 136 s; no `LAP COMPLETE`; evidence in scratch
  `/tmp/opencode/g136_t1loop.*` (not archived).
- `075e6702` — offline ATLN4 conversion with `--generate-aiw auto` →
  `ATLD.AIW` (115,251 B); package audit clean (422 TRK mesh refs, 0 missing
  MAS/TRK meshes, 0 AIW/GDB/GMT/material problems); report
  `../gtr2-project-archive/conversion-reports/tracks/scgt_atln4_auto_aiw_20261221.json`.
- `7bbaa727` — `frozen_event_update` + `FROZEN_EVENT`/`FROZEN_EVENTS
  UNRESOLVED` accounting; acceptance PASS must show `UNRESOLVED=0`;
  `tests.test_gtr2_drive_linux` 13/13 OK (independent run 2026-12-21).
- `5344a9bf` — prepared ATLN4 sandbox runtime attempt under lavapipe: exited
  `VidMan::Enter -> Game::Exit`, GTR2Config auto-launched, GTR2.exe DXVK log
  never reached `Creating device:` (trace 187 lines ending `OSMan::Exit`);
  track never loaded; evidence in scratch `/tmp/opencode/g136_n32rt.*` (not
  archived).

## Review verdicts (recorded here; board being removed by WIP)

- **ACCEPTED** `891d4d57`, `075e6702`, `7bbaa727` — code/report verified;
  `tests.test_gtr2_drive_linux` 13/13 OK.
- **ACCEPTED as run record, interpretation corrected** `dc0d7cd0`,
  `5344a9bf` — see Diagnoses below; both conclusions drawn from the runs
  overstate what the evidence shows.

## Diagnoses (from the run artifacts)

### D1 — `dc0d7cd0` (T1-complete) did not test the proven E1 driving baseline

The loop used the sandbox baseline PLR `6ae42ab9…`:
`Track File=VeloparkStockCar`, `Vehicle File=BMW 320si 2008`,
**`Basic Controls="2"` (JOY1 wheel)** and **`No AI Control="1"`**
(verified in `/tmp/opencode/g136_t1loop.a3Iw05/run_1/PLR.backup`, sha
`6ae42ab9…`). The documented keyboard-driving preset (used by the archived
E1/E4 full-lap passes) is `Basic Controls="1"` (= KEYBOARD), `Shift Mode="0"`,
`Auto Clutch="0"`, `Mouse Steering="1"`, `Mouse Throttle="1"`,
`No AI Control="0"`; archived E1 PLR
`../gtr2-project-archive/runtime-evidence/playability-e1-stock-full-lap-20261218/Shovas.PLR.e1`
(sha `c4ecbbc9…`) additionally selects stock Ferrari 360 +
`3Anderstorp.AIW`. Driving keyboard-injected inputs with `Basic Controls=2`
(joystick wheel) explains the main-lap stall/overshoot class; the archived
E1/E4 laps (272–278 s) did not use this profile. Also the VeloparkStockCar
layout (converted GSC track with known tight pit exit, E5 residual) is not
the proven E1 control; stock Anderstorp + Ferrari 360 is. Evidence was left
in `/tmp` scratch — archive it.

**Action:** run **T1-baseline**: install the archived E1 PLR (`c4ecbbc9…`,
validate via `validate_plr_profile`), pair with `3Anderstorp.AIW` + stock
Ferrari 360, NVIDIA path (`no VK_DRIVER_FILES`, original
`VIDEOGUID=3EACEB27-4097-191D-721F-E19351F8174C`, Xvfb `:79` 1280x1024x24,
DXVK native overrides, menu automation by screenshot/OCR). Pre-register up to
3 startup attempts (each logged/archived), then run `gtr2_drive_linux.py
--aiw <sandbox>/GameData/Locations/Anderstorp/3Anderstorp.AIW --plr <scratch
E1 PLR>`. PASS: `LAP COMPLETE 0->1` (~273 s class), 0 minidumps, `FROZEN_EVENTS
UNRESOLVED=0`, nonblack screenshots; archive under
`../gtr2-project-archive/runtime-evidence/`. If the matched E1 baseline still
fails, compare against archived E1 CSV with current pure helpers (the
controller tuning changed in WU-89..98: stronger counter-steer, near-edge cap,
curvature lookahead) and determine harness regression vs runtime.

### D2 — `5344a9bf` (N32 runtime) was a deterministic wrong-`VIDEOGUID` failure, not startup variance

The prepared scratch sandbox `Config.ini` has
`VIDEOGUID=3EACEB27-4097-191D-721F-E19351F8174C` (the NVIDIA GUID) while
launched under lavapipe. That is exactly the G133 R1 signature: GTR2 rejects
the adapter at `VidMan::Enter`, auto-launches `GTR2Config.exe` and exits;
DXVK never creates a GTR2.exe device. It is deterministic, not the
intermittent menu/startup variance. (Check the R2 lavapipe Config.ini:
`VIDEOGUID=6173656D-3632-312E-2E31-000000000000` = "mesa-26.1.1", with
`VIDEOMODE=1`, `VIDEORAM=256`.)

**Action:** distinguish and report two failure classes in the launcher:
`VIDMAN_REJECTED` (auto GTR2Config, no GTR2 device, exit `VidMan::Enter`) =
fix `VIDEOGUID` for the chosen ICD, never retry blindly; vs
`MENU_UNRESPONSIVE`/`LOADED=0` = startup/menu variance (retry bounded). For
the N32 SCGT smoke either (a) lavapipe path with the mesa `VIDEOGUID` in the
ATLN4 sandbox `Config.ini`, or (b) NVIDIA path with the original
`VIDEOGUID` and E1 keyboard PLR preset; then verify `PlayerFile::Restart`, 0
`CUBE error`/AIW parse/material errors, cockpit render, and drive a few
metres/telemetry. Archive logs/screenshots.

## Next steps (ordered)

1. **T1-baseline** (NVIDIA + archived E1 keyboard PLR + stock Anderstorp):
   restore the proven keyboard-driving preset and complete a stock full-lap
   (`LAP COMPLETE 0->1`) with archived evidence; use as the acceptance control.
2. **N32 SCGT experimental-AIW smoke** (converted ATLN4 + generated
   `ATLD.AIW`, already offline-audit-clean) with the correct per-path
   `VIDEOGUID`/PLR; record session load + error absence + render/telemetry.
3. **G102 CampoGrande crash repro/discrimination** and **N13 mesh-derived HAT
   runtime load** on a proven runtime path (fast NVIDIA path first; lavapipe
   fallback with the mesa `VIDEOGUID`), one pre-registered run each, archived.
4. **Step 3 finish:** archive E1/E4 CSV replay checks against current
   controller tuning (WU-89..98); require `FROZEN_EVENTS … UNRESOLVED=0` in
   acceptance PASS summaries; keep parameter lines in run logs.
5. **Archive scratch evidence** from `dc0d7cd0` and `5344a9bf` under
   `../gtr2-project-archive/runtime-evidence/` (G134 rule).
6. Fold this plan into `docs/current-mission.md` §13.5 after the
   `worker-remove-macp` WIP is committed.

No attempt caps (user directive 2026-12-20); one game instance at a time;
process caps/nice/ionice; owned PIDs only (never `pgrep/pkill -x GTR2.exe` by
name). No `git push` without a fresh explicit prompt + `pre_push_check.py`.
