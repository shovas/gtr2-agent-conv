# Session handoff — 2026-12-10

> **Historical handoff record.** Live status, task queue and detailed plan are
> `docs/current-mission.md` (§2 verified state, §10 queue, §12 execution records,
> §13 comprehensive N1–N23 plan); old scratch paths below refer to deleted TMPDIR
> outputs and should be treated as historical evidence pointers only.
> Path status (2026-12-19, 2026-12-19): historical `gtr2_full_sandbox` scratch paths below are not present in current `/tmp/opencode`; current runtime uses standalone `gtr2_standalone_*` paths per `docs/gtr2-wine-runtime-quickstart.md`.


> **Historical snapshot.** The live verified state, ordered queue and detailed
> execution plan are `docs/current-mission.md` (§10, §12, updated 2026-12-14).
> Runtime/repository figures below (commit count, disk free, MTS state) predate
> the 2026-12-12/14 work; use the mission doc before acting.

Snapshot for clean-context resumption. Canonical setup recipe:
`docs/gtr2-runtime-setup.md` (see its 2026-12-05 update section). History:
`CHANGES.md`, `knowledge/CHANGELOG.md`, `docs/open-issues-research.md`.

## Repository state

- Branch `master`, 51 commits ahead of `origin/master` as of 2026-12-12 (push only on
  explicit prompt after `python3 pre_push_check.py` passes).
- Driver exits GTR2 gracefully via menus by default (`--no-exit-game` opts out); the 7200 s launch timeout is only a safety net (verified 2026-12-05: process gone after menu exit).

Scratch runtime sandbox (disposable, full copy — never symlink assembly):
  `${TMPDIR:-/tmp}/opencode/gtr2_full_sandbox` (copy of
  `../isimotor/GTR2Steam`; `GTR2.exe` original, SHA256
  `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`,
  `GTR2.exe.bak` kept). Prefix:
  `${TMPDIR:-/tmp}/opencode/gtr2_gpu_probe/pfx`. Launch script (scratch,
  canonical copy in setup doc): `/tmp/run_gtr2_menu.sh`. Xvfb `:79`.
- Disk: `/home` ~85% full (271G free at 2026-12-12).

## Current verified state

- **Menu, GTR2Config, monitor, cockpit entry all work** under
  UMU-Proton-11.0-2e + steamrt4 + DXVK (native `d3dx9_*` overrides) on Xvfb :79,
  NVIDIA GTX 1060. Evidence: screenshots in
  `${TMPDIR:-/tmp}/opencode/gtr2_acceptance/` (`accept_00_main.png`,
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
- **Converted BMW 320si now drives in-session on the PRISTINE exe**
  (pilots 448–471; lap completed pilots 486–508): cockpit screenshot
  (pit-out view, roll cage/dash, `A. Priaulx` plate), telemetry
  `BMW 320si E90 2008` live, and `gtr2_drive_linux.py` drove a full
  lap (`LAP COMPLETE 0->1`, t≈268 s, gear 4 / 31 m/s) on GP
  Hockenheim — twice (hand-fixed sandbox MAS, then pure converter
  output `bmw_rebuild6`, md5 `e8e1c771…`). Sandbox requirements:
  PLR WTCC segment + manual bindings (`Shovas.PLR.bak-p486-gphock`:
  p384 bindings, GP Hockenheim track) and pristine exe
  (`04652476…`; pilot259 patches not needed). NT-vs-GP trap: with
  `NTHockenheim.TRK` loaded, the GP AIW racing line crosses a tyre
  wall at (366,185) — PLR `Track File` and the driver's `--aiw`
  must name the same layout. All sandbox-only MAS fixes are now in
  the converter: material-tier normalization, FRESNEL stage rename,
  car-number-prefixed DDS unprefixed aliases, constructed texture
  names (`%02d` counter forms + split-field aliases), split-field
  join for alternate-family records, and alternate-family gate
  normalization (see `docs/format-findings.md` §16). Evidence:
  `${TMPDIR:-/tmp}/opencode/gtr2_bmw_evidence/` (`p508_lap6.png`,
  `p505_gate2.png`, `p487_lap.png`), `/tmp/bmw_drive_log7.csv`.

- **Post-2026-12-05 progress (missions complete):** full-corpus
  batch (33/33 cars, 67/67 tracks converted+validated); SEAT Leon
  2008 + BMW_2002 spot-checks pass (entry/cockpit/drive, 0 pit-crew
  errors); Cadillac entry-only (manual scripted engagement stalls
  deterministically, auto mode engages cleanly); Curitiba converted
  track loads and drives; Brno converted track loads intermittently
  (CUBE `FLAG_TOT` registration + FootController session-start
  crash, sky whiteout, pit-box wedge — see `docs/current-mission.md`
  WS1). Loose wheel copies slimmed to root-only (42 files BMW).
  Sandbox working config: Anderstorp PLR + GT-series BMW (rebuild8,
  `Teams/GT/BMW 320si 2008/`); Amazon/SEAT/2002/Cadillac installed
  under `Teams/GT/`; converted Brno/Curitiba under `Locations/`.

## Driving: complete (garage exit, pit lane, lap, pit-in bonus)

- **Verified full lap:** `gtr2_drive_linux.py` (repo root) drives spawn ->
  mouse-steering preload -> gear 1 -> pit-stop point -> merge -> pit lane ->
  pit exit -> main lap -> `LAP COMPLETE` (~277 s) -> `--bonus` pit-in to box
  (pit clipboard/crew screenshots) -> ESC/Return to Garage (monitor).
  Evidence: `${TMPDIR:-/tmp}/opencode/gtr2_acceptance/` (a5/a12/a18/a19/a20/a23
  screenshots; `drive_v3_1.log`, `drive_bonus2.log`, `drive_log.csv`).
- **Reliable input channels under Wine/Xvfb:** mouse steering (positional
  warp), mouse left-button throttle (steady hold = full), keyboard pulses
  for brake/clutch, single-press keyboard shifts. Keyboard steady-hold
  analog (steer/throttle) is flickery (~0.1) — do not depend on it.
- **PLR preset (sandbox):** `Basic Controls="1"`, `Shift Mode="0"`,
  `Auto Clutch="0"`, `Mouse Steering="1"`, `Mouse Throttle="1"`, arrows +
  `G`/`J`/`F`/`Q`/`W`/`S` keyboard bindings. Backup `.bak-*` files sit next
  to the sandbox PLR; never edit the reference PLR.
- **Still open:** faster laps (throttle duty shaping on straights), steering
  is solved via mouse; W/S stall restart still does not register (use
  Return to Garage); other layouts/cars untested; driver script is
  Anderstorp-tuned via its AIW argument.
## Rules reminders

- No `git push` without a new explicit prompt + `python3 pre_push_check.py`.
- Reference installs under `../` are read-only; sandbox edits only in the
  scratch copy (exe patches reversible via `.bak`; PLR edits backed up as
  `.bak-*`; never edit reference PLR).
- Kill game between runs by PID (`kill -9 $(pgrep -x GTR2.exe)`); host
  `wineserver -k` fails (`GLIBC_2.38`).
- Click by detected screenshot coordinates (see `gtr2_screen_nav.py` /
  `gtr2_x11_nav.py` in repo root), accounting for popups.

## What to do next

The full plan (next steps per workstream) is `docs/current-mission.md` §12
(detailed next-steps plan) and its ordered task queue. As of 2026-12-12:

- **Runtime**: blockers #3 (page faults at menu), #4 (telemetry name field),
  #5 (pit-spot warning), #2/#7 (inertia −inf) and #13 (global-material
  rejection) remain open; the FootController crash is fixed at converter source
  (6 HDC keys). Use the UMU-Proton+DXVK path, never plain Wine.
- **Corpus runs**: GSC main full run relaunched (in flight); everything else
  re-measured (RaceRoom/Volvo, Top Race, Superleague, TC 2000, Lexus, F1 2000
  VRL, SCGT, F1 MTS, NT2003/04 first coverage).
- **Docs**: keep `docs/current-mission.md` authoritative; full-conversion-plan
  is reconciled; corpus-reference carries the measured numbers.
- Scratch staging dirs (`cleanup-20261207.deleteme` 56 G) await user review.

## Session handoff — 2026-12-06 late (pilots 119–168, PAUSED)

Continuation record for the Phase 2 converted-car effort. Read with
`docs/format-findings.md` §15 Addenda 22–26 and
`docs/runtime-acceptance-plan.md` (pilots 89–168 updates).
**Objective still unmet: no converted-BMW cockpit entry or telemetry.**
Monitor load crashes in DynMan vehicle setup before
`PlayerFile::Restart` (Restart count 0, fault `0x458085`).

### Repository / sandbox state at pause

- Repo `master` at `35799ac` (+ this doc commit), **18 commits ahead of
  origin, unpushed** (last push `904d819`; AGENTS.md push protocol applies).
- Game stopped; minidumps deleted. Sandbox root:
  `${TMPDIR:-/tmp}/opencode/gtr2_full_sandbox/` (49G free on `/home`).
- Sandbox `GTR2.exe` md5 prefix `64a778114ac5032f`: post-pilot100 guards +
  VAL v4 (`0x66af68`) + site cave `0x557b1e` (31B, stack-range reject) +
  cave `0x5dcf8d` ecx-save (18B). Backups in sandbox root:
  `GTR2.exe.bak-20261206-pilot161pre` (pre-skip-store; use to restore),
  `GTR2.exe.bak-20261206-pilot153pre`, `GTR2.exe.bak-20261206-pilot139pre`,
  plus older `pilot29`/`post85`/`pilot2`. Patch scripts in `/tmp`:
  `patch_valv4.py`, `patch_pilot153.py`, `patch_62c25d.py`,
  `patch_valv2.py`, `pilot130_patch.py`, `pilot135_patch.py`,
  `pilot140_patch.py`, `pilot141_patch.py`.
- PLR (`UserData/Shovas/Shovas.PLR`): converted BMW
  (`GAMEDATA\TEAMS\BMW 320SI 2008\1\00001_08_BMW_TEAM_UK.CAR`) on converted
  Hockenheim NT. Backup (converted state): `Shovas.PLR.bak-20261206-pilot162conv`.
  Stock swap recipe (used pilots 162/164): replace the BMW vehicle string
  (both `Vehicle File=` and `Reserved Vehicle File=`) with
  `GAMEDATA\TEAMS\24H\BMW M3GTR Teams\BMW Motorsport\04142_G2_BMW_M3GTR.CAR`.
- `.cas` (`2008_BMW_320si.cas`): SLOT/COCKPIT/WHEELEXT/wipers/RAINSCREEN/
  EXTDRIVERBODY/EXTDRIVERHEAD/FWING/RWING + **stock-GMT tires×4,
  spindles×4, steering (`BMW_M3GTR_STEERINGWHEEL_A.GMT`), DEBRIS5–8 on**;
  DEBRIS0–4, BACKFIRE, MOTEC, FPDRIVER commented (see below).
  Backups: `/tmp/bmw_cas_bypassed3.cas` (fully bypassed), `/tmp/bmw_cas_pilot134.cas`.
- Archive (`BMW 320si 2008.gtr`): converter output (`/tmp/BMW320si_pre_stub.gtr`
  = clean base) + all `BMW_M3GTR_WHEELS.GTR` and `STEX.GTR` members copied in
  (162 added) + placeholder `LIGHTS/LIGHTS1/BFA/BFA3.DDS` (EMAP copies) +
  split texture-name fields rewritten to full names in DEBRIS/BACKFIRE GMTs.
- `.hdc` (`2008_BMW_320si.hdc`): hand-patched fix5-era file; pilots 167–168
  set AntiSway rates `(1.36e11, 4.0)`, FW/RW ranges+settings, radiator/brake-duct
  settings+drags, `RWPeakYaw=(12.0, 0.90)`, DiffPower/NumPitstops to stock
  values (no effect on crash). Pre-patch backup: `/tmp/bmw_hdc_pre167.hdc`.
  Converter repo code (`bbfa047`) already emits the corner/anti-sway/diffuser
  keys; a fresh reconversion was **not** yet installed/tested.

### What pilots 119–168 established

1. **Setup440 NaN objects (119–127):** converted corner objects
   (`0x946868` stride `0x500`) are quiet-NaN filled because bypassed
   instances never register transforms. Template-copy cave abandoned
   (clobbered `ecx`; dangling stock pointers). BODY-clone stub GMTs
   partially populate then crash downstream. Full detail Addendum 23.
2. **Vehgen registration = texture-member completeness (128–134):**
   stock wheel/disk GMTs in the converted archive fail sequentially
   (`WHEEL_AL` → `TREAD` → `DISC_5`) until *every* referenced texture
   is a member (WHEEL00–02, 2DWHEEL, EMAP_TYRE/ALUMINIUM/RIM,
   TREAD*.DDS). Copying full WHEELS+STEX sets fixes tires/spindles/
   steering/hood/bumper/mirrors. DEBRIS0–4 lights + BACKFIRE still
   rejected: texture-record sig `(0x18,-1,2,2)` vs GTR2
   `(0x20014,6,gate,count)`, split names, no full second name —
   name-field rewrites alone insufficient. MOTEC GMT never packaged
   by converter. Addendum 24.
3. **Cave clobber repair + VAL v4 (128–143):** pilot123's template
   cave had overwritten the VirtualQuery-probe cave at `0x557b1e`
   (sole site `0x62c259`). Restored probe faults under Wine
   (`VirtualQuery(0,…)` returns nonzero). VAL v4 (`0x66af68`, 32B):
   stack-buffer `VirtualQuery` + `Protect & 0xCC` check,
   substitute = caller stack scratch; site cave saves `ecx/edx`.
   See `docs/gtr2-runtime-setup.md` guard table (updated).
4. **Manager-loop localization (144–161):** gdb at `0x62e835` —
   manager `0x947e04` count=11; caller `ebp` corrupts to
   `0xfff80000` during **idx1** inside `0x62e7d0→0x62c060`.
   Hardware watchpoint on saved-`edi` slot `0x12afc28` caught a NaN
   double written by the cave `fstpl` (PC `0x557b38`) in one run;
   other runs corrupt via `0x62c194`/other stores (heap garbage is
   run-dependent). Found+fixed VAL-v4 `ecx`-clobber regression in
   cave `0x5dcf8d` (push/pop %ecx) and added stack-range (`0x12…`)
   destination rejection at the site cave. Single-store skip at
   `0x62c194` insufficient. Addendum 25.
5. **Stock-vs-converted diff (162–168):** identical manager counts/
   fields, parent arrays (`0xf3e2b0` contents byte-identical), element
   indices (`+0x7c=6`, `+0x30=0x14..0x18`). Divergence confined to
   `arr244` element tails `+0x38..+0x57`: converted `+Inf` at `+0x38`,
   NaN doubles at `+0x40/+0x48/+0x50`; stock finite. `.hdc` key
   coverage complete; zero-value patches (pilot 167–168) did not
   change the crash (`0x458085`, Restart 0). Addendum 26.

### Gdb scripts and logs (in `/tmp`, may need regeneration)

- Scripts: `watch62.gdb` (manager loop fields), `watch3.gdb` (subcall
  sites idx10), `watch4.gdb` (BB80 entries+stores), `watch5.gdb`
  (return checks), `watch6.gdb` (stage checks), `watch7.gdb` (idx9),
  `watch8.gdb` (ebp per idx), `watch9.gdb` (idx1 sites),
  `watch10.gdb` (store dests), `watch11.gdb` (convergence loop),
  `watch12.gdb` (0x447c00 fields), `watch13.gdb` (stack dumps),
  `watch14.gdb` (dynamic watchpoint arm), `watch15.gdb` (cave path),
  `watch16.gdb` (stack-range stores), `watch17.gdb` (fixed watchpoint),
  `watch18.gdb` (OBJ+parent dumps), `watch19.gdb` (elem dumps),
  `watch20.gdb` (5-elem dumps). Earlier: `phaseA–I.gdb`, `stock.gdb`.
- Logs: `/tmp/gdb_watch14{4,5,6,7,8,9}.log`, `/tmp/gdb_watch15{0..9}.log`,
  `/tmp/gdb_stock162.log`, `/tmp/gdb_conv163.log`, `/tmp/gdb_stock164.log`,
  `/tmp/gdb_conv165.log`, `/tmp/gdb_conv166.log`.
- Attach recipe (proven): launch → clicks OPEN PRACTICE ×2 (correct path
  `gtr2_x11_nav.py` — the `gdr2_x11_nav.py` typo silently no-ops) →
  `gdb -p $PID -x script.gdb > log 2>&1 &` → sleep 8 → CONTINUE ×2 →
  wait ~50 s → `kill -INT $GPID`, `kill -9 $PID` (exact PIDs only).
  Breakpoint commands must be in `-x` script files (batch `-ex commands`
  blocks don't work). gdb-intercepted crashes may not write minidumps.

### Pitfalls learned

- Pilot123 template cave clobbered a live guard cave — **verify any
  repurposed cave slot's sole-caller sites before overwriting**
  (scan E8/E9 targets; only `0x62c259` → `0x557b1e`).
- VAL v4 (`VirtualQuery` call) clobbers `ecx/edx` — every cave calling
  VAL must save/restore them (site cave does; `0x5dcf8d` now does).
- Heap garbage (`0x7bf1d300`, stack-range dests) is run-dependent;
  a store site exonerated in one run may corrupt in another.
  Prefer source fixes over per-site guards.
- Minidump CONTEXT can be garbage when the stack itself is corrupted
  (pilot143 `esp=0xfff80008`); trust gdb live captures over dump regs.
- Stock car also crashes on the fully-guarded exe (pilot164 SIGSEGV
  `0x4581a2`) — guards are not inert on stock paths; A/B must use
  identical exe versions and watch for guard-caused stock faults.

### Resume checklist

1. Verify sandbox state vs this record (exe md5 `64a778114ac5032f…`,
   PLR BMW lines, `.cas` instance states above). Restore from backups
   in sandbox root / `/tmp` if anything drifted.
2. Trace writer of `arr244` element tail fields (`+0x38..+0x57`)
   during registration: breakpoints at the `0x62e700` chain /
   constructor `0x6296c0` family, stock-vs-converted, watching
   `+0x38` (Inf) computation — identify the zero divisor (likely a
   computed geometry value, not a raw `.hdc` key).
3. Fix at source (converter and/or `.hdc` values), reconvert pilot
   car with current converter, install fresh tree, retest
   monitor→DRIVE; verify cockpit screenshot + `$rFactorShared$`
   telemetry (`/tmp/telem.py`), then hardware-style lap evidence via
   `gtr2_drive_linux.py --aiw <converted NT AIW>`.
4. Also outstanding converter gaps: DEBRIS0–4/BACKFIRE texture-record
   rebuild to GTR2 sig, MOTEC GMT packaging, split-name texture
   packaging (`LIGHTS1`, `BFA3`).
5. Phase 3 untouched: GMT `f0`, RaceGMT col 4, FXM playback,
   replay `small_b`, CUBE MTS 4.20.
6. Commits may be automatic (AGENTS.md); **never push without a
   fresh explicit prompt** + `python3 pre_push_check.py`.

## Session handoff — 2026-12-07 (pilots 169–175, CONVERTED CAR ACCEPTED)

**BREAKTHROUGH:** converted BMW 320si accepted by GTR2 client —
`PlayerFile::Restart()` reached, vehicle simulation running. This is the
first time a converted (non-GTR2) car has been accepted by the client.

### Binary patch applied (0x458080 crash fix)

Root cause: `0x447c00` (copy routine called at `0x458080`) corrupts `edi`
(callee-saved register) via `rep movsd` + `mov edi,[ebx+0x1864]`. After
`0x447c00` returns, `0x458085: fld qword ptr [edi+0x80]` crashes with
`edi=0` (or a float bit pattern from `[object+0x1864]`).

Fix: binary patch at `0x458080` in `GTR2.exe`:
- Before: `e8 bb fb ff ff dd 87 80 00 00 00 89 f9`
  (`call 0x447c00; fld [edi+0x80]; mov ecx,edi`)
- After: `57 e8 7a fb fe ff 5f dd 87 80 00 00 00 89 f9`
  (`push edi; call 0x447c00; pop edi; fld [edi+0x80]; mov ecx,edi`)

This preserves `edi` across the `0x447c00` call, matching the x86
callee-saved convention. Backup: `GTR2.exe.bak-pilot172-edi-preserve`.

Patch verified via capstone disassembly:
```
0x458080: push         edi
0x458081: call         0x447c00
0x458086: pop          edi
0x458087: fld          qword ptr [edi + 0x80]
0x45808d: mov          ecx, edi
```

### What pilots 169–175 established

1. **Converted car accepted (pilots 169–174):** after the `0x458080` patch,
   the game loads the converted BMW, reaches `Game::Restart()` →
   `DynMan::Restart()` → `driver.cpp` with Race Ability/CorneringAdd values
   updating each frame. Trace shows:
   ```
   game.cpp 936: Entered Game::Restart()
   dynman.cpp 773: Entered DynMan::Restart()
   driver.cpp 628: Race Ability: 5.03 CorneringAdd: 0.98
   driver.cpp 898: Warning: No pit-spot assigned
   hdvehicle.cp 3509: Vehicle has zero or negative inertia in at least one direction
   driver.cpp 628: Race Ability: 5.92 CorneringAdd: 0.54
   ```
   **No crash at `0x458085`** — the patch works. Game proceeds into vehicle
   simulation. Minidump at `0x458087` with `edi=0x3f547ae1` (float bit
   pattern, not 0) — `edi` is preserved but now contains a float from
   `[object+0x1864]` instead of a valid pointer. Game continues running
   despite the minidump (handled exception).

2. **`arr244` Inf/NaN confirmed as physics root cause:**
   `hdvehicle.cpp:3509` "Vehicle has zero or negative inertia in at least
   one direction" — inertia computed from arr244 element fields that contain
   Inf/NaN. Static analysis of GTR2.exe:
   - `0x62c470` called per-object during registration, calls `0x62c060`
   - `0x62c060` reads arr244 element fields at +0x18,+0x20,+0x28,+0x40,+0x48,+0x50
     and object fields at +0xf0,+0xf8,+0x100,+0x108,+0x110,+0x118,+0x120
   - No `fdiv` in arr244 processing code — Inf/NaN comes from element/object
     fields already containing bad values
   - `.hdc` has `Inertia=(1450.0, 1500.0, 295.0)` (all positive) — the .hdc
     values are fine; arr244 computation overrides them with Inf/NaN

3. **`.hdc` not found during setup** (`setup.cpp:1268: Could not find .HDC`
   ×~100) — path lookup issue during setup, but .hdc found later during
   vehicle load (VehGraphics::Init uses `..\2008_BMW_320SI.CAS`).

4. **TireBrand added to .car file:**
   `TireBrand=2008_Yokohama_RWD` added to
   `00001_08_BMW_Team_UK.car` (matches .hdc value).

### Sandbox state at pause (2026-12-07)

- Repo `master` at `cd7d785` (+ this doc commit), **22 commits ahead of
  origin, unpushed** (last push `904d819`; AGENTS.md push protocol applies).
- Game stopped; minidumps cleaned. Sandbox root:
  `${TMPDIR:-/tmp}/opencode/gtr2_full_sandbox/` (~38G free on `/home`).
- Sandbox `GTR2.exe` md5 prefix `64a778114ac5032f` + **binary patch at
  `0x458080`** (verified). Backups:
  `GTR2.exe.bak-pilot172-edi-preserve` (pre-patch),
  `GTR2.exe.bak-20261206-pilot161pre` (pre-skip-store).
- PLR: converted BMW (`GAMEDATA\TEAMS\BMW 320SI 2008\1\00001_08_BMW_TEAM_UK.CAR`)
  on converted Hockenheim NT.
- `.car`: `TireBrand=2008_Yokohama_RWD` added.
- `.hdc`: hand-patched fix5-era file (AntiSway `(1.36e11, 4.0)`, FW/RW
  ranges+settings, radiator/brake-duct settings+drags, RWPeakYaw,
  DiffPower/NumPitstops).
- `.cas`: stock-GMT tires×4, spindles×4, steering; DEBRIS5–8 on;
  DEBRIS0–4/BACKFIRE/MOTEC/FPDRIVER off.

### Resume checklist

1. **Fix `arr244` Inf/NaN at source** — trace writer of `arr244` element tail
   fields (`+0x38..+0x57`) during registration: breakpoints at `0x62c470` /
   `0x62c060`, stock-vs-converted. The Inf at `+0x38` implies a computation
   (likely geometry-derived) dividing by a converted zero. Fix at source
   (converter and/or `.hdc` values), not with per-site guards.
2. **Fix `edi` crash at `0x458087`** — `[object+0x1864]` contains a float
   bit pattern instead of a pointer. This is data corruption from arr244
   Inf/NaN propagation; fixing the arr244 issue may resolve it too.
3. **Get car on track** — couldn't navigate past garage/session start with
   X11 clicks (X11 input segfaults under Wine/UMU). Try keyboard input via
   Python ctypes/XTest, or find the correct "Exit Garage" button coordinates.
4. **Telemetry** — offsets in `/tmp/telem.py` and `gtr2_drive_linux.py`
   (`Ferrari`/`360` vehicle name check) don't match our GTR2 version or
   BMW vehicle. Need to find correct `$rFactorShared$` mapping.
5. Phase 3 untouched: GMT `f0`, RaceGMT col 4, FXM playback,
   replay `small_b`, CUBE MTS 4.20.
6. Commits may be automatic; **never push without fresh explicit prompt** +
   `python3 pre_push_check.py`.

---

## 2026-12-07 — pilot 179–186 (arr244 +0x38 Inf source found; NaN tail unresolved)

### Confirmed
- **`+0x38` Inf source is `0x62dcd0` (sqrt-magnitude store) in function `0x62dc30..0x62dcd4`**
  (GTR2.exe). gdb watch (`/tmp/watch_38.gdb`, pilot 181) showed 20/20 hits with
  `st0=inf` at `0x62dcd0: fstp qword ptr [eax+0x38]` (also stored to
  `esi+0x38` at `0x62dcc9`), for arr244 elements (esi `0x13b56910` stride
  `0x58`). Caller `0x705d6d` (unwound poorly under Wine). Discarding the result
  (`fstp st(0); nop; ...` over the 12-byte tail) keeps +0x38 finite
  (`~0.346-0.408`, values written earlier by `0x62a17f`) — verified by
  memory dump (pilot 182).
- **`+0x40/+0x48/+0x50` remain NaN** even with the +0x38 Inf store discarded.
  Watched stores `0x62da30/0x62da49/0x62db7a/0x62db93/0x62db30/0x62c618/0x62ca8d/0x62cb2b`
  (pilot 184) — all finite values, no NaN/Inf. The actual NaN writer for arr244
  element tail +0x40/+0x48/+0x50 is still unidentified (watchpoint filtered by
  game PC range was attempted via `/tmp/watch_nan2.gdb` but noisy / wrong
  element targeted; needs a per-element watch on the NaN-bearing element).
- **`0x458080` "edi-preserve" patch was misaligned**: it overwrote the
  `fadd qword ptr [esp+0x28]` (`dc 44 24 28`) at `0x45808d` with `89 f9` and
  left `24 28` as `and al,0x28`. `0x447c00` already saves/restores `edi/esi/ebx`
  and returns `ret 8`, so the extra push/pop was unnecessary. Restored original
  bytes `0x458070..0x4580b0` from `GTR2.exe.bak-pilot172-edi-preserve`.
- **`0x447c00` noop experiment** (ret 8) did not remove `hdvehicle.cp 3509`
  warning/minidump. Reverted.
- **Crash mode**: SIGSEGV/minidump at `0x458087` (`fld [edi+0x80]`) with
  restored original code = bad memory at `edi+0x80` after `0x447c00` ran on
  corrupted state (likely heap corruption from NaN/Inf propagation), not the
  earlier edi-register-clobber symptom.

### Sandbox state (after pilot 186)
- `GTR2.exe` = original `0x458070..0x4580b0` bytes + **one defensive patch**:
  `0x62dcc9..0x62dcd4` discards sqrt result (`fstp st(0); nop; mov eax,[edi+0x10]; pop edi; nop; nop; pop esi; ret; nop`) so Inf is not stored to `+0x38`. This removes +0x38 Inf but does NOT resolve the inertia warning/minidump (tail +0x40/+0x48/+0x50 still NaN).
- Backups: `GTR2.exe.bak-pilot172-edi-preserve` (pre-458080), `GTR2.exe.bak-pilot180-arr244-sanitize2` (original 0x62da10 area), `GTR2.exe.bak-pilot181-pre-dcd0`, `GTR2.exe.bak-pilot185-pre-nandisc`, `GTR2.exe.bak-pilot186-pre-447c00noop`.
- TMPDIR cleaned: ~56G staged into `${TMPDIR:-/tmp}/opencode/cleanup-20261207.deleteme/` (delete to reclaim; manifest `docs/tmpdir-cleanup-20261207.md`).

### Next (concrete)
1. Identify the actual NaN writer for arr244 element tail `+0x40/+0x48/+0x50` (the element that ends up NaN in dump, not just element 0 of the first DCC9 hit). Use gdb `watch` with a PC filter (`$pc < 0x10000000`) and set the watch on the NaN-bearing element address after locating it in-process (break late, scan arr244 objects for NaN, then watch that address in a second run or via gdb python). Candidates not yet watched in practice: `0x44d13e`, `0x43c007/43c00f/43c019`, `0x44f009/44f022`, `0x455e6c/455e84/455e72/455e8c`, `0x4704xx`, `0x4484b1/448767`, `0x62c9ed/62cfd3`.
2. Once NaN source is known, fix at source (bad upstream input / zero-length vector / invalid geometry) rather than blanket-discarding stores.
3. Re-test monitor→DRIVE: require no `hdvehicle.cp 3509` and no minidump/SIGSEGV at `0x458087`, then navigate to cockpit/track and capture screenshot/telemetry evidence (map telemetry for BMW/GTR2).

## 2026-12-07 — pilot 187–189 (NaN writer found: 0x62dce0 zero-vector normalization)

- **NaN writer identified** (gdb watch on object 6 arr244 element 0, `+0x40/+0x48/+0x50`): function `0x62dce0..0x62de62` computes a 3-component vector, takes `sqrt` (`call 0x63b180`) then normalizes by `1/sqrt` (`fld1; fdivrp st(1)` at `0x62de00`) and stores to `esi+0x40/48/50` and `[edi+0x10]+0x40/48/50` (`0x62de41..0x62de5b`). When the vector length is 0, `1/0 = Inf` and `0*Inf = NaN` (components were already NaN/degenerate from upstream inputs). Watch hits: `pc=0x62de4a/0x62de53/0x62de5e` writing `-nan` to object 6 element 0.
- **Confirmed NaN removed** by skipping `0x62dce0` (`ret` at entry): pilot 189 mem dump shows object 6 +0x40/+0x48/+0x50 finite (near-zero) instead of NaN. But `hdvehicle.cp 3509` and minidump/SIGSEGV at `0x458085` persist because skipped function also left inertia-related outputs as zero/degenerate (and skipped useful `+0x18/+0x20/+0x28` work).
- **Upstream cause (not yet fixed):** `0x62dce0` receives a zero-length/degenerate input vector for converted BMW (object 6 arr244, 5 elements). The degenerate geometry comes from converted vehicle data (likely .hdc/.pm/.hdv-derived physics/geometry feeding arr244). Needs source-data fix or a safe guard that preserves `+0x18/+0x20/+0x28` and only guards the normalization tail.

### Sandbox state (after pilot 189)
- `GTR2.exe` = original 0x458080 bytes + `0x62dcc9` discard (removes +0x38 Inf) + `0x62dce0 ret` (removes +0x40/+0x48/+0x50 NaN but leaves zero/degenerate inertia). This is **diagnostic, not a final fix**.
- Backups: `.bak-pilot189-pre-de00` (has dcd0 discard, no dce0 patch).

## 2026-12-07 — pilot 190–192 (0x62dce0 passes, drive attempt)

- **0x62de00 (1/sqrt) watch** (`/tmp/watch_de00.gdb`): pass 1 (hits 1-60) st0 finite (0.25..0.59) for arr244 elements `f899a98..f899f78` (object 6 arr244) with object context `edi=13b1a* / esi8=1376e*`. Pass 2 (hits 61-80) same arr244 elements but different context (`edi=13b564* / esi8=13b56b*`, same `ecx4=13b5499c`) gives `st0=inf`; pass 3 (81+) cascades to `-nan`. Confirms second-pass inputs for object 6 arr244 are already degenerate (Inf), so NaN is upstream of 0x62dce0 normalization.
- **inv=1.0 experiment** (`fstp st(0); fld1` at 0x62de00, restores +0x18/+0x20/+0x28 work): mem dump still showed NaN in +0x40/+0x48/+0x50 because components were already NaN/Inf; confirms source components are bad, not just the divide.
- **Diagnostic state (current exe):** original 0x458080 bytes + `0x62dcc9` discard (+0x38 Inf removed) + `0x62dce0 ret` (NaN removed, but zero/degenerate inertia; skips +0x18/+0x20/+0x28). Backups include `.bak-pilot189-pre-de00` (dcd0 discard + original 0x62dce0).
- **Drive/session attempt (pilot 192, diagnostic exe):** navigated monitor→DRIVE (same X11 clicks), sent Return/F1/throttle. Trace reached `Game::Restart()/DynMan::Restart()/driver.cpp Race Ability`; minidump `GTR2_1.1000-20261207-122343-280-284.dmp` created but process stayed running (`YES`). `hdvehicle.cp 3509` still logged. Screenshots captured: `/tmp/gtr2_drive_1.png`, `/tmp/gtr2_drive_2.png` (review needed; cockpit/on-track not confirmed by telemetry).
- **Telemetry mapping:** GTR2 40960-byte writable maps probed (0x8340000 name empty/all-zero, others garbage names); no rFactor-style `$rFactorShared$` car-name match found. `gtr2_drive_linux.py` name-match broadened (commit 99b6efc) but offsets/mapping for GTR2 remain unknown.

### Remaining blocker (concrete)
- Fix object 6 arr244 second-pass degenerate input (converted BMW data / converter / HDV-HDC chain) so `0x62dce0` can run normally without producing Inf/NaN, then restore 0x62dce0 and verify no `hdvehicle.cp 3509` and no `0x458085/7` minidump/SIGSEGV.
- Confirm on-track cockpit + working BMW telemetry evidence (locate GTR2 telemetry mapping or use an alternative speed/position proof).

## 2026-12-07 — pilot 193–194 (tail-store NOP guard)

- **Patch (current exe, best so far):** original 458080 bytes + `0x62dcc9` discard (+0x38 Inf removed) + `0x62dce0` tail-store NOPs (12 stores to `esi+0x40..54` and `[eax]+0x40..54` at 0x62de15/1a/29/2c/35/3b/41/47/4d/50/58/5b nopped; preserves +0x18/+0x20/+0x28 computation). Backup: `.bak-pilot194-noptail`.
- **Mem dump (pilot 194):** object 6 arr244 elem0 now finite for all sampled fields (+0x18/20/28 non-zero, +0x38 finite, +0x40/48/50 finite; no NaN/Inf).
- **Runtime result:** `hdvehicle.cp 3509` and minidump/SIGSEGV still reproduce; session still reaches Game::Restart/DynMan::Restart/Driver and process stays running. So NaN/Inf in object 6 tail was necessary to fix but not sufficient; remaining 3509 source is elsewhere (other object/field, or stale/non-normalized +0x40/48/50 causing zero inertia).
- **Screenshots:** `/tmp/gtr2_drive_1.png`, `/tmp/gtr2_drive_2.png`, `/tmp/gtr2_drive_3.png`, `/tmp/gtr2_drive_4.png` (session running; cockpit/on-track visual confirmation needs human review; no telemetry mapping).

## 2026-12-07 — pilot 195 (3509 source identified)

- **3509 breakpoint** (`0x44d424`, hdvehicle inertia-tensor check): condition checks 3 doubles > 0: `[ebx]` (=[ebp_c+0x48]), `[ebp_c+0x50]`, `[ebp_c+0x58]`. Caught values: `[ebx]=-inf`, `[ebp_c+0x50]=1474.81`, `[ebp_c+0x58]=-inf` (ebx=0x12a8440, ebp_c=0x12a83f8). So converted BMW produces -inf inertia tensor components (Ixx/Izz) while Iyy is sane (~1474.81). Warning is from hdvehicle.cp 3509 path at 0x44d453.
- **Implication:** remaining blocker is not arr244 +0x40/48/50 NaN (now fixed) but an inertia-tensor computation yielding -inf for converted BMW. Needs tracing the computation that writes [obj+0x48/0x58] (upstream of 0x44d424) and fixing the converted data/source causing -inf.

## 2026-12-07 — pilot 196 (inertia-tensor clamp)

- **Patch (current exe, best so far):** 458080 original + 0x62dcc9 discard (+0x38 Inf) + 0x62dce0 tail-store NOP (+0x40/48/50 NaN) + 0x44d424 inertia-tensor clamp (restores original Ixx/Iyy/Izz from `[esi+0xf0/100/f8]` when computed value is not strictly positive; catches -inf). Backup: `.bak-pilot196-clamp`.
- **Result:** `hdvehicle.cp 3509` is **gone** from trace. Session reaches `Game::Restart()/DynMan::Restart()/driver.cpp` Race Ability; only `No pit-spot assigned` warning remains. Process stays running. One minidump still created (`GTR2_1.1000-20261207-124334-280-284.dmp`) but no 3509/no 0x458085/7 signature confirmed in this run; cause not yet identified.
- **Evidence:** screenshots `/tmp/gtr2_drive_1.png`..`/tmp/gtr2_drive_5.png` captured during session (cockpit/on-track needs human review). GTR2 40960 shared-memory maps sampled during throttle showed no usable telemetry (empty/garbage values unchanged).

### Remaining
- Identify remaining minidump cause (if any user-visible failure) and confirm on-track cockpit + telemetry/motion evidence for converted BMW.

## 2026-12-07 — pilot 197 (remaining minidump)

- **Caught SIGSEGV under gdb (pilot 197, clamp exe):** `0x585c16` in `TvOverlayMan::CreateOverlays` (`flds 0x4448(%esi)`, `esi=0x10` = null-ish pointer). Minidump written, but in normal runs process continues (SEH-caught). Not the old 0x458085/7 fault.
- Likely downstream of still-bad converted-vehicle physics element data (inertia loop saw element with `edi+0x10 = -inf`, `edi+0x8 ~ 0`, `edi+0x18 = -0.000276`, mass 10; clamp only fixed final tensor, not source element).

## 2026-12-07 — pilot 198 (element guard + clamp encoding fix)

- **Bug fixed:** pilot 196/198 clamp used wrong FPU op encoding (`DC 79 50/58` = `fdivr` instead of `DC 59 50/58` = `fcomp`) causing bad FPU state/SIGSEGV in the inertia check. Corrected to `fcomp`.
- **Guard added (current exe):** at inertia loop 0x44d37e jump to guard (in 0x44d424 block) that skips elements whose `[edi+0x10]` exponent is non-finite (inf/nan), preventing -inf position from poisoning inertia/physics. Clamp retained as safety net. Backup: `.bak-pilot198-guard-fixed`.
- **Result (pilot 198 fixed):** no 3509; trace reaches Restart/DynMan/Driver with only "No pit-spot assigned". Process stays running. One minidump still created (`GTR2_1.1000-20261207-125452-280-284.dmp`); cause not re-confirmed after fix (previously TvOverlayMan::CreateOverlays null-ish esi). Screenshots `/tmp/gtr2_drive_6.png` etc captured.

## 2026-12-07 — pilot 199 (guard reverted, clamp corrected)

- **Pilot 198 guard attempt failed:** loop-entry jump + displaced-bytes guard corrupted the inertia loop (SIGSEGV inside patched block) due to layout/offset errors; reverted.
- **Corrected clamp (current exe, stable):** same clamp at 0x44d424 but with fixed encoding (`fcomp` DC 59 not `fdivr` DC 79) and corrected Iyy `jb` offset (0x09). No loop guard. Backup: `.bak-pilot199-clamp-fixed`.
- **Result:** no 3509; trace reaches Restart/DynMan/Driver (two driver lines), only "No pit-spot assigned". Process stays running. One minidump still created (SEH-caught; prior confirmed cause CreateOverlays null-ish `esi=0x10`, still unresolved). Screenshots `/tmp/gtr2_drive_1.png`..`/tmp/gtr2_drive_6.png` exist (unverified cockpit/on-track).

## 2026-12-07 — upstream data check

- Compared source (`race07_pilot_fix1/Teams/BMW 320si 2008/2008_BMW_320si.hdc`) vs converted sandbox HDC: physics values identical (Mass/Inertia/CGHeight/tracks/spin/brake inertias); only line numbers/line endings differ. HDC is not the cause.
- No `.pm` in team folder; model is GMT-based. Remaining -inf element position (`edi+0x10=-inf` in inertia loop, mass 10) likely comes from converted mesh/physics model data (GMT/PM/CPIT or node/instance data) rather than HDC scalars. Needs converter-side or mesh-data inspection.

## 2026-12-07 — pilot 200 (bad element dump)

- Corrected-clamp exe, inertia-loop watch: 4 consecutive elements (stride 0x248, eax=1..4, edi=0x13b6136c...) all have `+0x10 = -inf` (Y position), `+0x08 ~ 0`, `+0x18 = -0.000276243`, mass `+0xb0=10`, inertias `+0xc0/+0xc8/+0xd0 = 0.8/0.35/0.35`. First bad element dump shows valid-looking other fields and a nearby ASCII fragment around +0x130 (not a clear instance name). Runtime-loaded bad data, not raw -inf bytes in `.gtr`.

## 2026-12-07 — pilot 201 (skip -inf elements, crash gone)

- **Fix:** added guard at inertia loop (0x44d37e -> 0x44d461) to skip elements whose `+0x10` Y-position high dword is `0xFFF00000` (-inf). Also fixed Izz clamp `jb` off-by-one (0x0A->0x09). Combined with corrected clamp at 0x44d424. Backup: `.bak-pilot201-skipinf-fixed`.
- **Result:** no minidump, no 3509, no gdb-caught SIGSEGV in catch run; trace reaches Game::Restart/DynMan::Restart/Driver. Process stays running.
- **Remaining evidence gap:** screenshots before/after throttle identical (MD5 `91cfb0e0f908de5731aa2dc52e8d0cda` / `762099` bytes) — no confirmed on-track cockpit/motion proof; 40960 telemetry mapping unusable for GTR2.

## 2026-12-07 — telemetry/nav probe (session 2)

- **$rFactorShared$ plugin not publishing in this sandbox:** `Plugins/rFactorSharedMemoryMap.dll` is mapped in-process, and a 40960-byte rwxs memfd (`0x8340000`) exists, but it stays all zeros (no `3.0.0.0` version string, no vehicle name/gear/rpm/speed/pos) across session load and throttle. So rF1-style 40960 telemetry is unavailable here (reads garbage when falling back to unrelated 40960 mappings).
- **Nav:** monitor reached via (230.6,319.7) then (733.4,515.9) (800x600 canvas) after Restart/Driver (monitor screenshot hash `91cfb0e0f908de5731aa2dc52e8d0cda`, `/tmp/m1.png`). Clicking (650,560) from monitor changes to a stable different screen (`/tmp/r3.png`, hash `2a1ec1b2c9ad323fde3d6263efbb8297`); not visually confirmed as cockpit (Escape no effect, shared mem still zero).
- **Motion probe:** throttle+gear attempt on candidate screen produced 11 anonymous-RW float toggles (e.g. -2.25->12.5), not monotonic speed/position; screenshots unchanged before/after throttle. No verified on-track/cockpit/motion evidence yet.

## 2026-12-07 — shared memory / image check

- **PLR `Shared Memory` was `"0"`** in `UserData/Shovas/Shovas.PLR` (`Shared Memory="0" // Write game data to shared memory area`). Set to `"1"` for testing; 40960 memfd still all zeros / no BMW name in monitor and non-monitor candidate screens. Not the sole blocker (cockpit/realtime state still unconfirmed).
- **Screenshot pixel stats (objective):** monitor screens (`/tmp/m1.png`, `/tmp/gtr2_drive_1.png`) mean 12.7/std 30.0 (dark). Candidate changed screens (`/tmp/r3.png`, `/tmp/after_race2.png`) mean 44.0/std 84.2, bright middle band (top 16.5 / mid 108.4 / bot 7.1) — different from monitor but not visually certified as cockpit.
- **Visual classification vs acceptance refs:** reference cockpit (`a3_03/a4_05/a5_03/accept2_03_cockpit.png`) mean~59 std~50 mid~65 bot~39 gx~1.2 color~31; reference monitor (`a3_02/a4_04/a5_02_monitor.png`) mean~76 std~64 mid~89 bot~67 gx~2.9. Current candidates: `m1.png/gtr2_drive_1.png` mean 12.7 std 30 (dark, not matching ref monitor stats but is the session-monitor state by trace); `r3/after_race2/cockpit_candidate/c2b/sm1` all identical mean 44 std 84 mid 108 bot 7.1 (bright-mid/dark-top/bottom band) — **do not match cockpit reference**. Cockpit not reached.

## 2026-12-07 — visual certify resolved; DRIVE/guard root-cause (pilot202)

- **Visual certify (no vision needed):** bright-mid screenshots (`/tmp/r3.png` etc., mean44/mid108/bot7.1, top/bottom thirds pixel-identical to monitor) are the **crash dialog** — OCR: "Please submit the File 'UserData\\Log\\Minidump\\GTR2_...dmp' ... to SimBin". Pure monitor = hash `91cfb0e0…` (BMW) / `13eeaead…` (stock); cockpit refs mean~59/mid~65. Cockpit never reached in any run.
- **DRIVE coords (menumap-verified):** `APP_BUTTON_TOREALTIME` centre canvas (760,550.5), size 100x121 @ (710,490) on MONITOR_SINGLE/GARAGEPAGE (agentshare menumap parser, stubbed diag). Earlier clicks at y530-560 x720-760 were inside the hitbox.
- **In-session input:** XTest clicks/keys that work pre-session are inert on the monitor page (pilot199 stock: DRIVE/OPTIONS/Tab/Down/Enter/top-focus/long-hold/relative-walk all zero pixel change, CPU 98% spin, trace frozen). Pilot201 "DRIVE crashes" at +~20s are consistent with spontaneous monitor-idle faults (see below), not proven click-triggered.
- **Monitor-idle spontaneous crashes (~30-60 s after load, SEH->dialog):** original exe stock @0x62c216 fault 0xfac618; pilot201 (guard@0x44d461) @0x44d461 fault edi+0x14; pilot199 BMW @0x458085 right after load. Dec-05 avoided by prompt DRIVE.
- **Pilot201 flaw:** Izz clamp `jb` "fix" (0x0A->0x09) routes normal flow into the guard cave at 0x44d461; fallthrough/jb execute guard with post-loop edi, then re-enter loop body (0x44d386/0x44d407). BMW stability was accidental (bad last element -> je 0x44d407 clean exit); stock faults when edi invalid.
- **Pilot202 built** (`.bak-pilot202-guard2`): pilot199 clamp verbatim (jb->0x44d461 trampoline `jmp 0x44d47f`, NOP-slide removed), guard cave @0x44d466 (24 B: `cmp byte [edi+17],0xFF` -inf-Y check, displaced fld/fsub, back to 0x44d386, bad->0x44d407), loop head jmp cave. Disasm-verified. Result: BMW still crashes @0x458085 (fault 0xd3b7cff3) right after monitor load — accidental pilot201 loop-tail pass was masking downstream corruption; guard alone insufficient.
- **State left:** exe restored to pilot201-current (best BMW monitor stability), PLR BMW/HockenheimNT Shared Memory="0" (Dec-05 config; Shared=1 tested, still zero telemetry — not sole blocker), stock test PLR backup `.bak-1796469172` intact.
- **Next:** pilot202b = pilot201 layout (guard@0x44d461) + widened ±non-finite check (`mov al,[edi+17]; and al,0x7F; cmp al,0x7F; je bad`, 27 B cave fits 461-47e) — or gdb-catch the 0x458085 writer on pilot202. Then prompt DRIVE + certs (spt growth, 40960 telemetry, cockpit stats).

## 2026-12-07 — DRIVE registered (pilot201 crash @0x44d461); helper overflow chain (pilot202/203)

- **Prompt DRIVE on pilot201 (BMW):** within 15 s -> crash dialog + dump `...200007...dmp`, exception @0x44d461 fault 0x13c10140. DRIVE clicks DO register on pilot201 monitor (contrast pilot199 total inertness).
- **Pilot202b** (pilot201 layout + widened `mov al,[edi+17]; and al,7F; cmp al,7F` check @0x44d461): BMW monitor healthy at load (`91cfb0e0…`) but dialog @+45 s idle, crash @0x44d461 fault 0x13b7017b (post-loop fallthrough into cave with invalid edi on replay-cycle recompute).
- **GDB catch pilot202 (trampoline guard) BMW load:** SIGSEGV @0x458085 `fld [edi+80]`; edi valid 0x13b59c0c before `call 0x447c00`, garbage 0x9c9ce6a3 after; ecx still = valid this (0x13b59c0c). Helper 0x447c00 (orig==pilot202 bytes) push/pop-balanced, snapshots vehicle state (rep movsl blocks + per-element loop over count `[ebx+1864]`, src `[ebx+1868]`, dst `[ebx+18e8]`, stride 0x248/0x30, calls 0x445950/0x62e7d0/0x62e930/0x62eae0/0x447b80) — stack corruption inside helper/subcalls on BMW data (pop edi gets double bits).
- **Pilot203** = pilot202 + caller reload patch @0x458085 (`mov edi,ecx; fld [edi+80]; faddl [esp+28]` — exact 12 B, semantics preserved; 2nd call site @0x458150 already reloads). Disasm-verified. Result: past 0x458085, now crash @0x585c16 `fld [esi+4448]` with esi=ecx=0xbf800010 (float bits as `this`), return addr 0x0 — helper per-element dest overflow suspected (count `[ebx+1864]` vs dest allocation mismatch from converted data writes floats over adjacent heap).
- **State left:** exe = pilot203-reload, PLR BMW/HockenheimNT Shared="0". Backups: pilot202-guard2 (trampoline), pilot202b-wide (cave@461 widened), pilot203-reload.
- **Next:** gdb break @0x447cc9 on BMW vs stock — print `[ebx+1864]` count, `[ebx+1868]` src, `[ebx+18e8]` dst, allocation bounds; then cap count in helper loop (patch `mov edi,[ebx+1864]` block) or fix count at converter source (.hdc/.cas mismatch). Then prompt DRIVE + cockpit/motion certs.

## 2026-12-07 — helper stack-smash isolation (pilots 203-207)

- **Counts (gdb @0x447cc9, BMW):** helper 0x447c00 this=0x9465a0, count `[ebx+1864]`=11, src `[ebx+1868]`=0x13b589cc, dst `[ebx+18e8]`=0x139fce80, `[ebx+18a8]`=src base. 0x62e7d0 struct (ecx=0x947e04): f00=11, f04=src, f08=4, f0c=0x1378ced4, f20=40, f28/f2c ptrs, f30!=0 (tail-jmp path via 0x62e810->0x4011d1; 0x62e770 never hit).
- **Canary:** poison at dst+11*0x30 (0xDEADBEEF...) intact after helper return — per-element loop does NOT overflow dst array.
- **Saved-slot trace (pilot202):** after 0x445950 saved-edi=0x9465a0 (clean); after 0x62e7d0 saved-edi=0x9c9ce6a3, saved-esi=0x3ea21eda (smashed, esp balanced) — **0x62e7d0 overwrites caller saved regs upward on BMW data**.
- **Pilot203** (reload edi from ecx @0x458085, exact 12 B): past 458085 -> crash 0x585c16 this=0xbf800010.
- **Pilot204/205/206 NOPs** of 62e7d0/62e930/62eae0/447b80: crash @0x7006b0 (jump into .data, retaddr=0x7006b0) — traced to my own bug: NOPing dual-arg call 0x62eae0 leaked esp by 8 (arg double not cleaned), so helper pops read arg bits (slot0=0x47ae147b etc., esp 12afc20 vs 12afc28).
- **Pilot207** (NOPs + `add esp,8` fix at 0x447da4, disasm-verified): crash advances to @0x4581b5 `fld [edi+920]` fault 0xd3b7d893 (edi from ecx garbage after 0x447dc0 chain in same caller fn 0x4580xx). Saved slots clean through helper in pilot206 trace; remaining corruption is in caller-side subcalls (0x457aa0/0x447dc0) or heap fields.
- **State left:** exe=pilot207-espfix, PLR BMW Shared="0". Backups pilot203-reload, 204-no62e7d0, 205-noreg, 206-noreg2, 207-espfix.
- **Next:** gdb hardware watchpoint on caller saved-edi/esi stack slots (catch exact writing insn in 0x62e7d0 tail path 0x4011d1 / 0x447dc0), or checkpoint trace around 0x457aa0/0x447dc0 in fn 0x4580xx. Then patch writer or cap its index/count from converted data.

## 2026-12-07 — stack-smash writer pinpointed: 0x62c060 loop tail (elem idx2, iter5)

- **Milestone bisect (pilot202):** C470 elem2 (ebx=0x490) entry slot clean; RETs clean through 0x62c54d-return; smashed at 0x62c552-return => **call 0x62c060 @0x62c54d is the writer**. Earlier: callback 0x635a0c (via 0x4011d1 tail) clean; 0x62e700 clean; loop1 iters 0-2 clean, slot=0 from iter3 head in one run (later writes float bits).
- **0x62c060 entry (elem2):** ecx=0x13b5efa4, count [ecx+240]=5, array [ecx+244]=0xf90a9a0, arg1=0x947e04 (62e7d0 struct), slot clean.
- **Loop:** stride 0x58 x5; block1 write @0x62c192/194: edx=tbl[edi]+edi*8, edi=25..29, heap addrs f3fxxx (clean). Block2 @0x62c257 for edi=25..28: eax=tbl[idx]+edi*8 heap (clean). **Iter5 (edi=29) never reaches 0x62c257** — takes cmp/jle outs at 0x62c205/0x62c232: edi>[esi+30] path -> tbl -> jmp 0x5bdf2e -> eax=tbl[edi] -> jmp 0x62c216 (shared tail, also original-exe stock idle crash addr 0x62c216 fault 0xfac618). Slot smash (0x9c9ce6a3/0x3ea21eda doubles) occurs in this tail path.
- **State left:** exe=pilot202-guard2 (trampoline guard), PLR BMW Shared="0".
- **Next (pilot208):** force block2's jle path: replace 5 bytes @0x62c205 (`cmp edi,[esi+30]; jle`) with `jmp 0x62c248` (E9 rel32), skipping 0x5bdf2e/0x62c216 tail; test BMW monitor idle + prompt DRIVE. Alternative: cap index at 0x62c17d/0x62c240 lea sites. Verify with saved-slot trace that slot stays 0x9465a0 through elem2.

## 2026-12-07 — pilot209 cap4: stable BMW monitor + live telemetry; GARAGEPAGE input dead

- **Pilot209** = pilot202 + loop-cap patch @0x62c198 (`cmp esi,0x10000` -> `cmp esi,5`, jae exit): BMW monitor loads and stays stable >=65 s idle, **no dumps, no crash dialog** (screenshot stats mean71.3/top65/mid81/bot67 stable, hash constant). Trace reaches PlayerFile::Restart idle. (Pilot208 jmp248 crashed @0x62c251 elem1; pilot208b jmp21e still smashed slot->0 at elem2 RET 62c552, crash @0x458085.)
- **Telemetry LIVE on pilot209:** 40960 memfd @0x8340000 publishes `BMW 320si E90 2008` name, gear0/rpm0/posNaN in monitor/garage states (previously all zeros on crashing exes). Track string reads Anderstorp (summary-default session track despite PLR HockenheimNT).
- **DRIVE flow:** first DRIVE double-clicks from monitor changed page (4420->5131 hash, OCR GARAGEPAGE). Subsequent DRIVE clicks on GARAGEPAGE are **inert by every method**: nav-tool clicks (short/long hold/grid 4pts), top-focus click, XSendEvent, relative-motion walk, keyboard Tab/Down/Right/Enter — zero pixel change, telemetry stays gear0/NaN, no spt, no dumps. Hover focus frame never appears in-session (pre-session menu clicks work fine). Suspect DI-exclusive mouse on 3D garage page (virtual cursor) or DRIVE disabled (`Warning: No pit-spot assigned` present in all sessions incl Race Weekend).
- **State left:** exe=pilot209-cap4, PLR BMW Shared="0". Backups pilot208-jmp248, pilot208b-jmp21e, pilot209-cap4.
- **Next:** (a) find TOREALTIME activation path via gdb (break on gizmo action handler / xref APP_BUTTON_TOREALTIME) to see if clicks reach handler; (b) try Win32 SendInput via mingw-built helper exe in prefix (agentshare semantics); (c) ESC pause-menu keyboard route from garage; (d) resolve pit-spot assignment (session/grid selection on SUMMARY).

## 2026-12-07 — Dec-05 replication fails today; pilot209 state restored

- **Dec-05 replication (original exe 64a778…, stock Ferrari, Anderstorp, Race Weekend + PRIVATE TEST summaries OCR-identical to Dec-05 `accept_01/a3_01`, reference-corpus PLR, AIW/.gdb/.trk/.cam md5-identical to reference, registry diff vs Dec-05 backup = sound fix only):** still crashes @0x62c216 (fault ~0xfaac78) on prompt DRIVE and on monitor idle (~30-60 s). Restoring Config.ini detail levels (OBJDETAIL=2/SHADERLEVEL=1/TEXDETAIL=1) does not help; full prebasic config (VIDEOMODE=1/RUNBENCHMARKS=1) hangs at setup. Conclusion: latent heap-layout-sensitive bug in the 0x62c470/0x62c060 family (same as BMW smash); Dec-05 success depended on heap layout/state no longer reproducible (DXVK/driver/host drift candidates unchecked).
- **Pilot209 garage input:** inert by all XTest methods (absolute/relative/long-hold/grid/top-focus/XSendEvent/keys/ESC/P) despite monitor->garage transition registering once. Hover focus frame never appears in-session on any exe tested today.
- **State restored:** exe=pilot209-cap4, PLR=BMW/HockenheimNT Shared="0" (`.bak-bmw-shared0-p209`), Config.ini.bak-current-dec7 (OBJDETAIL=0 etc. — the config pilot209 monitor stability was proven under).
- **Next:** gdb-break TOREALTIME gizmo handler on pilot209 (xref string/handler) while clicking DRIVE — distinguishes DI-delivery failure from disabled-button; try Wine mouse warp override / SendInput helper; otherwise accept monitor+telemetry as current ceiling and fix 0x62c060 index at converter source (sub-elem +0x30 field for elem2 iter5).

## 2026-12-07 — in-session input delivery: Win32 cursor never polled (pilot209 garage)

- **Dec-05 replication update:** original exe + stock Ferrari + reference PLR still crashes @0x62c216 on prompt DRIVE and monitor idle (also with Config detail levels restored OBJDETAIL=2/SHADERLEVEL=1/TEXDETAIL=1). Sandbox data files md5-identical to reference; user.reg diff vs Dec-05 backup = sound fix only. Latent heap-layout-sensitive 0x62c060-family bug; Dec-05 success not reproducible by exe/PLR/config alone.
- **Delivery test (gdb, pilot209 GARAGEPAGE):** breakpoints on user32 GetCursorPos@4 (0x7b311b40) and NtUserGetCursorPos@4 (0x7b2a0f2c) — **zero hits** during DRIVE double-clicks. Game does not poll Win32 cursor pos in-session (DirectInput only). No symbols for DI GetDeviceState/XQueryPointer in loaded modules (stripped).
- **All XTest methods inert in-session** (absolute/relative/long-hold/grid/top+client focus/XSendEvent/keys/ESC/P): hover focus frame never appears; pre-session menus respond to same methods. Monitor->garage page change registered once on pilot209 (4420->5131 hash) — possibly automatic session advance, not proven click-driven.
- **State restored:** exe=pilot209-cap4... (see prior entry; Config.ini/detail levels restored variants tested), BMW PLR Shared="0".
- **Next:** locate dinput8 mouse-poll offsets in loaded dinput8.so (no symbols — via vtable pattern or Wine source offsets for this build) and break there during clicks; or fix 0x62c060 sub-elem index at converter source so transition succeeds whenever a click does land. Also try `xdotool` click path and Wine `MouseWarpOverride` registry (absolute vs relative DI mouse emulation) in prefix.

## 2026-12-07 — DRIVE delivery: button hit-tests, handler never fires (pilot209)

- **Button visual:** DRIVE clicks change only the button rect (4857 px, focus frame brighter 130->136 mean) — hit-test runs, activation does not transition. MouseWarpOverride="absolute" added to prefix user.reg (backup `user.reg.bak-prewarp`): no behaviour change (hover still 0, clicks still focus-only).
- **GDB delivery:** GetCursorPos/NtUserGetCursorPos breakpoints — zero hits in-session (DI-only). Pit-spot assign fn @0x423665 (lookup 0x401240 by name strings, assign 0x403620, result->[ebx+4f90], warn if 0): **never called** during load or on DRIVE clicks (short+long) — DRIVE handler either never reached or does not call it.
- **Warning sites:** "Warning: No pit-spot assigned" VA 0x66dcd4, refs @0x4236b2 (assign fn above) and @0x42a218 (load-time driver Restart path — the one that fires in trace).
- **Next:** break @0x42a218 region on load to see assignment condition/fields; locate dinput8 mouse-poll vtable slot in loaded dinput8.so (static PE analysis of the Wine build) and break there during clicks; check whether focus-frame-but-no-activation = disabled DRIVE (pit-spot==0 gate in handler) by forcing spot field non-zero under gdb at handler time.

## 2026-12-07 — DRIVE gate hunt: pit fields patched, still no activation (pilot209)

- **Pit-spot lookup (gdb @0x42a1d0/0x42a1ea):** player (esi=0x93eda0) lookup arg0=0x33 -> assign eax=0 (warn); static driver (esi=0x7006a0) gets real pit ptr. Dynamic force: patched player [esi+0x4f90]=natural pit ptr (per-run) and [esi+0x509c]=0xa0 — DRIVE still inert (focus frame only), telemetry gear0.
- **Handler breaks during DRIVE clicks (short+long):** pit lookup 0x401240, assign 0x403620, Game::Enter 0x433109 — **zero hits**. Enter key on focused button: inert. LEAVE TRACK + RTNAV clicks: inert (hash identical). Only DRIVE button focus-frame redraws (4857 px in its rect) — hit-test/DI absolute pos works, gizmo activation never reaches handler.
- **Pages:** load lands GARAGEPAGE (4420 unfocused / 5131 DRIVE-focused, OCR "GARAGE/PROFILES/REPLAY/LEAVE TRACK"); agentshare DRIVE flow starts from MONITOR_SINGLE. RTNAV page-switch clicks inert on garage page.
- **Next:** find gizmo release dispatch (break UI update loop / TOREALTIME vtable via registration table hash search in .rdata); try NEXT SESSION button (677,338) flow to start session clock; try landing on MONITOR_SINGLE (vary CONTINUE/confirm timing like pilot201 91cf flow) and DRIVE from there.

## 2026-12-07 — DRIVE gate: hit-test/focus works, activation never fires (pilot209)

- **Landing page is GARAGEPAGE** (4420 unfocused / 5131 DRIVE-focused; OCR GARAGE/PROFILES/REPLAY/LEAVE TRACK) via both pilot_drive and RW flows on pilot209. Pilot201's dark 91cf page was the same page in focused/dark-render state — no MONITOR_SINGLE landing reproduced.
- **Click anatomy:** XWarpPointer/nav clicks at DRIVE (760,550) flip focus frame (4420->5131, 4857 px in button rect) but hover alone shows nothing and release never transitions. Enter-on-focused, long-hold (1-2 s), grid points, XSendEvent, relative walk: all inert beyond focus frame.
- **Handler breaks (gdb):** pit lookup 0x401240 / assign 0x403620 / Game::Enter 0x433109 — zero hits on DRIVE clicks. Pit-spot force (dynamic ptr + [esi+509c]=0xa0) — still inert. Gate is before handler entry (gizmo action dispatch or session-state check in UI layer).
- **Next:** break UI gizmo update/release dispatch (find via sbdt UI manager call graph from Game::Enter xref 0x43310a backwards); try NEXT SESSION (677,338) to start session clock then DRIVE; try landing MONITOR_SINGLE via summary circuit/driver selection clicks (409,51 garage-enter inverse?) — RTNAV tabs at y=51 canvas.

## 2026-12-07 — DRIVE gate: cursor delivery proven, gizmo dispatch never reached

- **Virtual cursor works via relative saturation:** saturate (+3000,+3000) then walk back (-63,-79) lands DI virtual cursor on DRIVE — hover focus frame appears on hover alone (5131 hash). Absolute warps (XTest/XWarpPointer) do not reliably position it (DI relative mode; XQueryPointer/GetCursorPos never called in-session).
- **Button press still inert:** saturated-cursor click (1.2 s hold) on focused DRIVE: no transition, telemetry idle. GDB breaks zero-hit during clicks: pit lookup 0x401240, assign 0x403620, Game::Enter 0x433109, session dispatcher call 0x4727b3, gizmo setter shared body 0x41806d, UI setter 0x471fe0 (not per-frame; zero hits in 45 s). Win32 GetCursorPos/NtUserGetCursorPos zero hits.
- **Gate location:** between DI button-state poll and gizmo OnRelease dispatch (mouse motion/hit-test path works; button transition path dead, or gizmo manager suppresses actions in this page/session state). NEXT SESSION (738,357 centre) and RTNAV/GRID tabs also inert.
- **Next:** find per-frame UI/input poll fn (break NtUserPeekMessage/DispatchMessage via export addresses from win32u.dll PE exports + load base from maps); or fix 0x62c060 sub-elem index at converter source and retest DRIVE on less-corrupt data (pilot201 registered DRIVE from monitor page — data-dependent gate?).

## 2026-12-07 — message pump: no Win32 mouse dispatch in-session (DI-exclusive)

- **Export/breakpoint method:** win32u.dll PE exports NtUserPeekMessage RVA 0x11d2c / NtUserDispatchMessage RVA 0x1093c (relay stub); runtime = 0x7b290000+RVA (verified via gdb x/i: NtUserPeekMessage@20 @0x7b2a1d2c, relay entry @0x7b29992c). During saturated-cursor DRIVE clicks: **zero mouse DispatchMessage hits** (0x200/201/202/204/205/207/208), PeekMessage below print threshold — button events never reach Win32 message dispatch in-session (consistent with DI-exclusive grab consuming X button events before the Win32 queue).
- **DI layer:** DirectInput8Create@20 resolvable in-process (0x7b771c20 in one run); dinput8.dll loaded at 0x7b770000. Mouse device vtable/GetDeviceState slot not yet located (stripped; static vtable hunt in dinput8.dll PE is next).
- **Next:** static-analysis of dinput8.dll: find mouse-device vtable in .rdata (pointer-sequence scan), compute GetDeviceState runtime addr (load base from /proc/pid/maps), break there during saturated clicks and dump returned MOUSESTATE (lX/lY/rgbButtons) — distinguishes "button byte never transitions" (delivery) from "game ignores transitions" (logic gate).

## 2026-12-07 — DI poll hunt: hook/GDS breakpoints inconclusive (gdb crash)

- **dinput8.dll symbols:** _mouse_poll RVA 0x1cee0 (NOP sled — poll is no-op; state updated by hook), _dinput_mouse_hook RVA 0xea50 (event switch, counter++ at [dev+38]->+20), _dinput_device_GetDeviceState@12 RVA 0x9500, _mouse_vtbl RVA 0x34620 (entries sparse — true device vtable nearby at RVA ~0x34600, slot9 candidate _mouse_poll+... verified _mouse_poll ref at RVA 0x34624).
- **Runtime test (pilot209 garage, saturated clicks):** hook breakpoint zero hits (XTest classic motion may not feed XI2 rawinput hook, or addr off); one GDS entry hit with garbage cb/buf (misidentified — likely mid-function/other device) → FinishBP at garbage ret addr crashed gdb. No MOUSESTATE dump obtained.
- **Next:** verify runtime bytes at hook/GDS addresses (x/i) before arming; filter GDS entry by cbSize sanity (mouse=20, keyboard=256) and ret-addr in exe range before creating finish breakpoint; print MOUSESTATE (lX/lY/rgbButtons) at finish. Load base deterministic: dinput8 seg0 @0x7b770000.

## 2026-12-07 — DI/RawInput/Win32 all silent in garage; cursor via unknown path

- **Export-verified breakpoints, zero hits during saturated clicks (pilot209 garage):** NtUserPeekMessage (count below print threshold), NtUserDispatchMessage mouse msgs, GetRawInputData, GetRawInputBuffer, _dinput_device_GetDeviceState@12 (wide), _dinput_device_a_GetDeviceState@12 (ANSI), _dinput_mouse_hook. Static: _mouse_poll is NOPs (hook-updated state), _mouse_vtbl @RVA 0x34620 is callback table (poll/acquire/unacquire/enum), generic GDS calls poll via callback slot+0x64.
- **Cursor still tracks** saturate+walk-back relative motion (hover focus frame on DRIVE) through an unidentified path (likely game PeekMessage loop translating WM_MOUSEMOVE itself without DispatchMessage, DI poll only in realtime state).
- **Next:** count NtUserPeekMessage hits explicitly (print first hits + MSG id at return via finish bp); find window proc via SetWindowLongW break and break its WM_LBUTTONDOWN case; or fix 0x62c060 sub-elem index at converter source and retest DRIVE activation on repaired data (pilot201 registered DRIVE from monitor page).

## 2026-12-07 — message pump never called in garage; buffered DI is next suspect

- **NtUserPeekMessage (verified @0x7b2a1d2c): zero hits** in idle+click windows (entry counter + finish prints). Main thread samples mostly @0x5821xx FPU replay-physics math (95% CPU spin) — monitor state simulates AI cars; Win32 message pump not used in this state.
- **Buffered input candidate:** _dinput_device_a_GetDeviceData@20 @VA 0x1000cba0 (dinput8.dll symbols present) — break there during saturated clicks next; dump DIDEVICEOBJECTDATA array (dwOfs buttons=12.., dwData, dwTime).
- **Next:** GDD breakpoint + saturate/click; if buffered data shows button transitions, gate is in gizmo dispatch after poll (break UI update fn found via GDD caller return addr).

## 2026-12-07 — garage input path: PeekMessage never called; keyboard DI poll alive

- **NtUserPeekMessage entry (verified addr): zero hits** idle+clicks (entry counter + finish MSG dumps). Game loop in garage does not call PeekMessageW at all.
- **DI keyboard poll alive:** _dinput_device_GetDeviceState (wide) + _a_ variant hit every frame, cb=256, this=0x644a29c (A->W tail pair), buf on caller stack — but Tab/Down/Enter keys produce no UI effect (focus frame only from DRIVE clicks).
- **Mouse device (cb=20) never polled** in garage (filtered run); buffered GetDeviceData (A/W) zero hits; RawInput poll/buffer/dispatch zero; mouse hook zero during saturated clicks (which DO move the virtual cursor/focus frame).
- **Next:** break user32 PeekMessageW thunk entry (export RVA scan of user32.dll + maps base) to confirm loop bypass; find wndproc via SetWindowLongW/logger earlier in startup (attach at launch); or fix 0x62c060 sub-elem index at converter source and retest DRIVE (pilot201 registered DRIVE from monitor page — data-dependent gate remains plausible).

## 2026-12-07 — PeekMessageW thunk never called in garage; DI keyboard poll alive, mouse poll absent

- **User32 thunk verified:** PeekMessageW RVA 0x47de0 -> runtime 0x7b327de0 (seg0 0x7b2e0000), DispatchMessageW 0x7b2ff290. During idle + saturated clicks: **zero hits** on PeekMessageW entry (counter prints at 100-hit intervals never appeared) and zero mouse DispatchMessageW. Combined with zero NtUserPeekMessage hits: garage loop does not use Win32 message pump at all.
- **What does run:** DI keyboard GetDeviceState (cb=256) every frame (both A/W entries, same device this=0x644a29c, A tail-calls W). Mouse device (cb=20) never polled; buffered GetDeviceData never called; _dinput_mouse_hook never hit during saturated clicks — yet virtual cursor tracks relative motion (hover focus frame). Motion path unidentified (likely wineserver-host-side raw input updating shared device state read directly by sbdt input layer, bypassing in-process DI APIs).
- **Next:** break win32u.so (unix host side, pid of wineserver/unix process) mouse/rawinput functions; or read device struct fields directly under gdb during saturate+click (find mouse device object via DirectInput8Create break + CreateDevice GUID_SYS Mouse) and watch lX/lY/buttons fields change; fix 0x62c060 index at converter source in parallel.

## 2026-12-07 — Xvfb XI2 raw events do not deliver (in-session input dead by server)

- **Local XI2 test (no game):** libXi XISelectEvents(root, all-raw mask) succeeds (ret 0) but XTestFakeRelativeMotionEvent AND XIWarpPointer produce **zero** XI2 events on root selection (XPending=0); core MotionNotify/ButtonPress/Release DO generate (xev, synthetic NO). Xvfb 1.20.11 XTEST-virtual-device XI2 raw emission is broken/absent.
- **Consequence:** Wine DI raw-input thread (XI2) never sees in-session mouse events; game in-session polls (DI keyboard cb=256 alive; mouse/DI/RawInput/PeekMessage all silent) — menus work via core WM_MOUSEMOVE+PeekMessage pre-session only.
- **Hosts:** Xwayland present (/bin/Xwayland) but no weston/sway/cage/mutter found in PATH (checked); Xephyr absent.
- **Next:** (a) manual XI2 GenericEvent injection via XSendEvent to game client window (ctypes/libXi crafted RawMotion/RawButtonPress, selection via libXi on client); (b) Xwayland + available compositor (check mutter/sway packages) as :79 replacement — needs Proton/GPU revalidation; (c) fix 0x62c060 index at converter source so DRIVE transition works if/when a click lands via core events on MONITOR page (pilot201 registered there).

## 2026-12-07 — Xvfb XI2 raw delivery absent; Xwayland route blocked (no compositor/sudo)

- **XI2 local tests (no game):** libXi XISelectEvents(root, all-raw) ret 0, but XTestFakeRelativeMotionEvent, XTestFakeButtonEvent and XIWarpPointer produce **zero** XI2 events (XPending=0); core MotionNotify/ButtonPress/Release generate normally (xev). Xvfb 1.20.11 virtual XTEST pointer does not emit XI2 raw events to selectors — Wine DI raw-input thread therefore never sees in-session mouse events.
- **Focus-frame "registration" reinterpreted:** 4420->5131/8efb transitions occur timed (~70-100 s after load, session phase) with zero clicks — clicks may never have done anything in-session on any exe.
- **Xwayland+kwin_wayland attempt:** kwin_wayland (offscreen/eglfs) dies silently without logind user session (uid 1022 has none; no seatd; sudo requires password; no sway/weston/cage/labwc installed; kwin_x11 by other user matt is their session). Xvfb :79 restored (1280x1024x24 -nolisten tcp, socket X79 back).
- **Manual XI2 injection:** XSendEvent core limit is 32 bytes; XI2 device events are ~84 bytes — cannot be sent via core protocol; XIWarpPointer also emits nothing on this server.
- **Next (needs user/system action or new idea):** install a headless compositor (weston/sway/seatd via dnf — needs sudo) and run Xwayland :79, revalidate Proton launch + XI2 delivery locally, then pilot209 DRIVE flow; or find an sbdt input path that uses core events in-session (none found — PeekMessage/Dispatch/GetCursorPos/DI/RawInput all silent); converter-source fix for 0x62c060 index remains parallel work.

## 2026-12-07 — Full session findings: BMW cockpit blocker chain (pilots 201–209 + input path)

Session objective: get converted BMW 320si 2008 accepted and *driven* in GTR2 client
(cockpit view + telemetry/motion evidence). Prior state entering session: corrected-clamp
exe (`.bak-pilot199-clamp-fixed`) reached `Game::Restart/DynMan::Restart/Driver` on monitor
with no `hdvehicle.cp 3509`, but minidump/SIGSEGV at 0x458085 and no cockpit proof.
This section consolidates all findings; earlier pilot entries above remain the detailed log.

### 1. Crash-chain root cause (monitor load / DRIVE transition)

- Bad physics elements: inertia-loop (stride 0x248, fn @0x44d350) elements 1–4 load with
  `+0x10` (Y position) = **−Inf** (mass 10, inertias 0.8/0.35/0.35, config-like ASCII near
  +0x130; first elem edi=0x13b6136c). No raw ±Inf bytes exist in converted `.gtr`
  (NaN counts comparable to source = packed-data false positives) — non-finite values are
  produced at load/runtime. HDC physics values in converted BMW are byte-identical to source.
- Helper `0x447c00` (vehicle-state snapshot, called from fn @0x4580xx) per-element loop calls
  `0x62c470` for each of 11 elements (count `[ebx+0x1864]`=11, src `[ebx+0x1868]`,
  dst `[ebx+0x18e8]`; gdb @0x447cc9). Canary past dst end (0xDEADBEEF…) survives → dst loop
  does **not** overflow.
- **Saved-slot trace (gdb):** helper saved-edi slot clean after `0x445950`, smashed after
  `0x62e7d0` (value 0x9c9ce6a3; saved-esi 0x3ea21eda). Milestone bisect inside `0x62e7d0`:
  callback `0x635a0c` (via tail 0x4011d1) clean, `0x62e700` clean, per-element `0x62c470`
  clean for elements 0–1, **smashed during element 2** (ebx offset 0x490), specifically in
  final call `0x62c060` (@0x62c54d; clean at 0x62c54d-return, smashed at 0x62c552-return).
- `0x62c060` loop: count `[ecx+0x240]`=5, array `[ecx+0x244]`=0xf90a9a0, stride 0x58.
  Block1 accumulate @0x62c192 via `tbl[edi]+edi*8` (edi=25..29, heap-valid, clean).
  Block2 @0x62c257 for edi=25..28 clean. **Iteration 5 (edi=29) never reaches block2 write**:
  `cmp edi,[esi+0x30]` out-of-range path → `jmp 0x5bdf2e` → `eax=tbl[edi]` → `jmp 0x62c216`
  shared tail writes double bits (0x9c9ce6a3/0x3ea21eda) over caller saved-edi/esi stack slots.
  Same tail address 0x62c216 is the stock-car idle/DRIVE crash on the original exe
  (fault ~0xfaac78) — one latent bug family for both cars; BMW triggers it deterministically
  at load (elem2 iter5 sub-element +0x30 index field corrupt), stock triggers it on
  replay-cycle/DRIVE recompute depending on heap layout.
- Downstream faults by exe variant: 0x458085 `fld [edi+80]` (edi float-garbage after helper
  pop), 0x585c16 (this=float-bits), 0x7006b0 (jump into .data, retaddr=0x7006b0),
  0x4581b5 — all the same stack/heap corruption surfacing at successive sites.

### 2. Patch lineage (all disasm-verified before install; backups in sandbox root)

- **Pilot201** (clamp + guard cave @0x44d461, Izz jb→0x44d461): BMW monitor stable in short
  windows (accidental post-loop guard re-entry exits via loop tail); DRIVE/prompt clicks and
  stock idle crash @0x44d461 (jb into cave with invalid edi). Flaw: normal Izz>0 flow lands
  in cave and re-enters loop body (0x44d386/0x44d407) with wrong context.
- **Pilot202** (trampoline: jb→0x44d461 `jmp 0x44d47f`, guard cave @0x44d466 with
  `cmp byte [edi+17],0xFF` -Inf-Y check, loop-head jmp cave): still crashes @0x458085 at BMW
  load — pilot201's accidental extra loop-tail pass was masking downstream corruption.
- **Pilot202b** (pilot201 layout + widened `mov al,[edi+17]; and al,7F; cmp al,7F` check):
  healthy load, dialog @+45 s idle @0x44d461 (cave fallthrough on replay-cycle recompute).
- **Pilot203** (pilot202 + caller reload `mov edi,ecx` before `fld [edi+80]` @0x458085,
  exact 12-byte semantics-preserving patch): past 0x458085 → crash @0x585c16.
- **Pilot204–206** (NOP helper subcalls 0x62e7d0/0x62e930/0x62eae0/0x447b80): crash moved to
  0x7006b0 — traced to *my own* esp leak (NOPing dual-arg call 0x62eae0 without cleaning its
  8-byte stack arg; helper pops then read arg double bits).
- **Pilot207** (pilot206 + `add esp,8` at NOPed 0x62eae0 site): crash advances to 0x4581b5.
- **Pilot208** (force block2 jle path via `jmp 0x62c248` @0x62c205): crashes @0x62c251
  (`mov (%esi,%eax,4)` tbl[idx] wild read) on element 1 — forcing either branch breaks the other case.
- **Pilot208b** (force `jmp 0x62c21e` @0x62c208): slot zeroed at elem2 RET 0x62c552, crash
  back to @0x458085 fault 0xd3b7cff3.
- **Pilot209** (pilot202 + loop cap: `cmp esi,0x10000` → `cmp esi,5` jae-exit @0x62c198,
  skipping only iteration 5's block2): **BMW monitor stable ≥65 s idle, no dumps, no dialog;
  $rFactorShared$ telemetry LIVE** (see §4). Current installed exe backup name
  `.bak-pilot209-cap4`, md5 b32811fedf5cea1750ad36c50d3a908e.

### 3. Visual certification (resolved)

- I have no vision tool; certification is programmatic (pixel stats vs acceptance references
  + OCR + file hashes + trace/telemetry/spt signals).
- Bright-mid screenshots (mean≈44, mid≈108, bot≈7.1, top/bottom thirds pixel-identical to
  monitor) are the **SimBin crash dialog** — OCR: “Please submit the File
  'UserData\Log\Minidump\GTR2_…dmp' … to SimBin”.
- Pure monitor (BMW): hash 91cfb0e0… (dark render) / 4420ee65… (bright GARAGEPAGE render);
  genuine cockpit refs (`a3_03/a4_05/a5_03_cockpit.png`): mean≈59, mid≈65, bot≈39.
  No run ever produced cockpit-ref stats. DRIVE button centre canvas (760,550.5),
  100×121 @ (710,490), `APP_BUTTON_TOREALTIME` — verified via agentshare `menumap.py`
  parser (stubbed `diag` for Linux; python3.11 required).

### 4. Telemetry / shared memory

- PLR `Shared Memory` was `"0"`; set `"1"` tested (backup `Shovas.PLR.bak-beforeshared`),
  restored `"0"` — flag does not gate the plugin mapping.
- On crashing exes the 40960-byte rwxs memfd ($rFactorShared$, 0x8340000) stayed all zeros.
  On pilot209 (stable load) it publishes: name `BMW 320si E90 2008` @+12, gear/rpm/pos read
  at docs offsets (gear@240, rpm@244, vel@152, pos@140) — idle gear0/rpm0/posNaN in
  monitor/garage, finite 0,0,0 in one gdb-timed run. Sandbox plugin struct
  (`sizeof(rfShared)=21115` from source) does not match the 40960 layout; the live mapping
  is the ISI-core layout documented in `docs/gtr2-runtime-setup.md`.
- `vehicledata.spt` (Dec-05 cockpit-entry signal, grows in-session): absent in all runs
  (stale 110592-byte copy moved aside to `.bak-stale110592`; never recreated → cockpit never entered).

### 5. Dec-05 replication divergence (stock car)

- Original exe (md5 64a778114ac5032fbdab2f31b2ad4e4d = `.bak-20261206-pilot161pre`) + stock
  Ferrari 360 / Anderstorp + reference-corpus PLR: prompt DRIVE and monitor-idle both crash
  @0x62c216 (fault ~0xfaac78). Verified identical to reference: exe, PLR (reference copy),
  AIW/.gdb/.trk/.cam md5, Ferrari .car md5; registry diff vs Dec-05 backup
  (`user.reg.bak-1796468302`) = only the intended ALSA sound fix; Proton untouched (2026-11-18).
- Config.ini drift found (OBJDETAIL/SHADERLEVEL/TEXDETAIL/VIDEOMODE/RUNBENCHMARKS/VIDEORAM
  changed by Dec-06 GTR2Config experiments): restoring detail levels (OBJDETAIL=2 etc.) does
  not fix 0x62c216; full prebasic config hangs at setup (benchmark). Conclusion: latent
  heap-layout-sensitive bug in the 0x62c470/0x62c060 family; Dec-05 success depended on
  heap state no longer reproducible. Pilot209's cap4 also protects this loop for BMW AI cars.

### 6. Input delivery (the remaining blocker)

- **Pre-session menus work** with XTest clicks (navigation to monitor proven many times).
- **In-session (garage) input is completely dead** by every method tried: nav-tool clicks
  (short/long-hold/grid/top+client focus), XWarpPointer, XSendEvent, relative-motion
  saturation+walk-back (cursor focus frame *appears* to respond, but see timed-transition
  correction below), keyboard Tab/Down/Right/Enter/ESC/P, NEXT SESSION (738,357 centre),
  RTNAV/GRID tabs, LEAVE TRACK. Zero hits on every delivery breakpoint.
- **Timed-transition correction:** 4420→5131/8efb screen changes occur with **zero clicks**
  at ~70–100 s after load (session-phase animation of the DRIVE button rect). Earlier
  “DRIVE registered (page change)” inferences were wrong; clicks have likely never done
  anything in-session on any exe tested today. (Pilot201 DRIVE crashes @0x44d461 within
  ~15 s of clicks remain ambiguous vs idle-timer crashes at the same site.)
- **Breakpoint sweep (all verified addresses, zero hits in garage state):**
  user32 GetCursorPos, NtUserGetCursorPos, NtUserPeekMessage (entry counter + finish MSG
  dumps), user32 PeekMessageW thunk (0x7b327de0), DispatchMessageW/NtUserDispatchMessage
  (mouse + WM_INPUT filters), DI GetDeviceState wide (0x7b779500) + ANSI (0x7b77cd10;
  keyboard cb=256 poll *does* fire every frame with these — mouse cb=20 never),
  buffered GetDeviceData A/W (0x7b77cba0/0x7b779200), _dinput_mouse_hook (0x7b77ea50),
  process_rawinput_message (unix 0xf7b3a760), NtUserGetRawInputData (win 0x7b2a146c /
  unix 0xf7b3a470), GetRawInputData/Buffer (user32), pit lookup 0x401240, assign 0x403620,
  Game::Enter 0x433109, session dispatcher call 0x4727b3, gizmo setters 0x41806d/0x471fe0.
- **DI keyboard poll is alive** (cb=256 every frame, A→W tail pair, this=0x644a29c) yet
  Tab/Down/Enter keys produce no UI effect. Main thread samples in FPU replay-physics
  math @0x5821xx (95% CPU spin; monitor simulates AI cars).
- **Xvfb XI2 limitation (locally reproduced, no game):** libXi XISelectEvents(root, raw-mask)
  succeeds but XTestFakeRelativeMotionEvent/Button and XIWarpPointer produce **zero** XI2
  events (XPending=0); core MotionNotify/ButtonPress/Release generate normally (xev,
  synthetic NO). Xvfb 1.20.11 virtual XTEST pointer does not emit XI2 raw events to selectors.
  Wine DI raw-input thread therefore receives nothing; menus work via core messages only.
- **Xwayland route blocked:** /bin/Xwayland exists but no compositor (weston/sway/cage/labwc
  absent, mutter absent); kwin_wayland (offscreen/eglfs) dies silently without logind user
  session (uid 1022 has none, no seatd, sudo requires password). Manual XI2 injection via
  XSendEvent impossible (32-byte core limit vs ~84-byte XI2 events). Xvfb :79 restored.

### 7. Pit-spot investigation (gate ruled in/out)

- Load-time assignment (driver Restart @0x42a1xx): lookup 0x401240 by team-id
  (`[eax+0x581c]`; BMW player id 0x33) → assign 0x403620 → eax stored `[esi+0x4f90]`;
  0 ⇒ “Warning: No pit-spot assigned” (string VA 0x66dcd4, refs @0x4236b2/@0x42a218).
  Player lookup **fails** (eax=0) at Anderstorp (summary-default track despite PLR
  HockenheimNT); static driver gets real pit ptr. Dynamic gdb force (player
  `[+0x4f90]`=natural ptr per-run + `[+0x509c]`=0xa0): DRIVE still inert → spot field
  is not the (only) gate. Warning also fires for stock (Dec-05 accepted despite it).

### 8. Current sandbox state (resume point)

- Exe: **pilot209-cap4** (md5 b32811fedf5cea1750ad36c50d3a908e) installed as GTR2.exe.
  Backups: pilot199-clamp-fixed, pilot201-current/-skipinf/-fixed, pilot202-guard2,
  pilot202b-wide, pilot203-reload, pilot204-no62e7d0, pilot205-noreg, pilot206-noreg2,
  pilot207-espfix, pilot208-jmp248, pilot208b-jmp21e, pilot209-cap4, original pilot161pre.
- PLR: BMW 320si 2008 / HockenheimNT, Shared Memory="0" (backup `.bak-bmw-shared0-p209`);
  stock PLR backups intact (`.bak-1796469172`, `.bak-dec6stock`).
- Config.ini: `.bak-current-dec7` values (OBJDETAIL=0 etc. — the config pilot209 stability
  was proven under); detail-restored variant tested and reverted.
- Prefix user.reg: sound fix (ALSAOutputDevices=null) + `MouseWarpOverride="absolute"`
  added (backup `user.reg.bak-prewarp`; no measured effect).
- Xvfb :79 restored (1280x1024x24, -nolisten tcp). Game not running at session end.
- Repo: local commits only this session (see git log; no push performed).

### 9. Priority next steps

1. **Working XI2-capable display:** install a headless compositor (weston/sway/seatd —
   needs sudo/user action) → Xwayland :79 → revalidate XI2 delivery locally (libXi select +
   XTest pending-events test), then Proton launch pilot209, garage nav, saturated DRIVE
   click, certs (cockpit stats vs refs, spt growth, 3-sample telemetry delta in throttle).
2. **Converter-source fix (parallel):** map elem2 sub-element +0x30 index field (iter5,
   stride 0x58 array @[ecx+0x244] in 0x62c060) to its .cas/.hdc source in converted BMW;
   correct the index/count at source, reconvert, retest on pilot199-clamp (no cap4) —
   removes need for cap4/guard workarounds if DRIVE can be activated by any path.
3. **Input-path identification:** break user32 PeekMessageW thunk at launch (attach early)
   to locate wndproc via SetWindowLongW; or watch DI mouse device struct fields (find via
   DirectInput8Create break + heap vtable scan) during saturated clicks on a working XI2 server.

## 2026-12-07 — Dec-05 driving setup comparison (systematic diff)

Last successful drive: 2026-12-05 acceptance (`drive_v3_1.log`: telem base 0x8640000,
gear0/rpm1926 cockpit spawn, full lap + pit-in; screenshots a3/a4/a5/accept*).
Comparison vs current (pilot209/BMW + stock replication attempts):

| Dimension | Dec-05 (driving) | Today | Verdict |
|---|---|---|---|
| GTR2.exe | original md5 64a778114ac5032f… | same file md5-verified | SAME |
| gtr2_x11_nav.py | commit fff89ab 2026-12-04 | unchanged since | SAME |
| Launch env (docs canonical script) | PROTONPATH/UMU/WINEPREFIX/VK_ICD/LD_LIBRARY_PATH/PRESSURE_VESSEL/WINEDLLOVERRIDES/DXVK_* | identical (DXVK_LOG_PATH dir differs trivially) | SAME |
| Prefix user.reg | pre-sound-fix backup Dec-05 05:58 | diff vs backup = ALSA null fix only (intended) | SAME (intended) |
| Proton/UMU | UMU-Proton-11.0-2e (Nov 18 build) | same path/mtime | SAME |
| PLR input preset | Basic=1/Shift=0/AutoClutch=0/MouseSteer+Throttle=1/NoAI=0 (keyboard preset; survives in Dec-06 backups pilot2/91/99/102/105/162conv) | BMW PLR = same preset; stock tests with pilot2 PLR (Ferrari/HockenheimNT) and reference PLR (Basic=2) **both crash** @0x62c216/0x4581a2 | NOT causal alone |
| Config.ini | bak_prebasic (Dec-04 23:35): OBJDETAIL=2, SHADERLEVEL=1, TEXDETAIL=1, VIDEOMODE=1, RUNBENCHMARKS=1 | dec7: OBJDETAIL=0/SHADER=0/TEX=0/VIDEOMODE=0 — drift from Dec-06 GTR2Config experiments | Tested: detail-restore still crashes; full prebasic hangs (benchmark); prebasic+RUN0 crashes @0x43c659 (different site) — NOT causal alone |
| Stock data files | Anderstorp AIW/.gdb/.trk/.cam, Ferrari .car | md5-identical to reference corpus | SAME |
| BMW team folder in sandbox | absent (added Dec-06) | present; moved aside test: stock still crashes (@0x4581a2) | NOT causal |
| Xvfb :79 | pid since Dec-05, 1280x1024x24 -nolisten tcp | same binary/args; restarted today — crashes occurred on original instance too | NOT causal |
| Host kernel/GPU driver | Dec-05 versions unknown | unchecked (nvidia/kernel package dates) | **OPEN** |
| DXVK shader cache (prefix) | Dec-05 cache | regenerated since; graphics-only by design | unlikely (CPU crash) |
| UserData generated (stats.stc/.gal/.bch/.blt, vehicledata.spt) | fresh then | regenerated every run; stale .spt moved aside | unlikely |

- **Conclusion:** every file/config/input dimension that can be diffed is either identical
  or tested-non-causal, yet stock DRIVE/idle crashes @0x62c216 family today vs full-lap
  success Dec-05. Remaining unchecked environmental diffs: host kernel/NVIDIA driver
  updates Dec-05→07, DXVK cache state, and heap-layout sensitivity of the latent
  0x62c060-family bug (same bug that pilot209 cap4 works around for BMW).
- **State restored:** exe=pilot209-cap4, PLR=BMW Shared="0", Config.ini=bak-current-dec7,
  BMW team folder back in place, Xvfb :79 running.
- **Next:** check host driver/kernel package dates (rpm -q --last kernel-core / nvidia);
  if a Dec-06/07 driver update exists, note as prime suspect (cannot downgrade without
  user action). In parallel: converter-source fix for 0x62c060 elem2 iter5 index, and
  XI2-capable display (compositor install needs sudo) for in-session input.
- **Host check (2026-12-07):** running kernel 5.14.0-741.24.1.el9_9 (installed 2026-11-23,
  i.e. unchanged since before Dec-05); NVIDIA driver 580.196.07 (files 2026-10-07) —
  host kernel/driver ruled out as the Dec-05→today diff. Remaining suspects: DXVK cache
  state (graphics-only, implausible for CPU fault) and heap-layout sensitivity of the
  latent 0x62c060-family bug (data-dependent index corruption present in both eras,
  triggered by allocation layout that no file/config diff reproduces).
- **Full PLR diff (pilot2 Dec-05-lineage vs current BMW PLR):** only 4 keys differ in all
  sections — Driver Name (Bertolini→Priaulx), Vehicle/Reserved Vehicle (Ferrari→BMW), and
  `[Game Options] Race Session "0"→"1"`. Race Session="0" exists **only** in pilot2 backup
  (all other backups + reference = "1"). Flipping current PLR to "0" pre-launch: game
  rewrites it to "1" during load (output field reflecting UI session selection), DRIVE
  remains inert — not the gate (or not reachable via PLR edit).
- **DXVK cache:** no `*.dxvk-cache` files exist in sandbox, prefix, ~/.cache, or /tmp
  (find maxdepth 6) — caching absent/disabled in both eras; nothing to clear, cannot explain diff.
- **Comparison closed:** exe/tool/env/registry/data/config/PLR/kernel/driver/Xvfb all
  identical or tested-non-causal; DXVK cache absent both eras. Remaining explanation for
  Dec-05-vs-today stock divergence is heap-layout sensitivity of the latent 0x62c060-family
  bug (allocation layout shifted by unmeasured state), and for BMW DRIVE inertness the
  Xvfb-XI2 input-delivery limitation (see previous entries).
- **Pilot211/212/213/214/215 bisect (handler gate isolated):** pilot201 prompt DRIVE fires
  handler (transition crash @0x44d461). Pilot211 (pilot201+cap4@0x62c198) inert → **cap4 suppresses
  handler** (truncated accumulation leaves gate field zero). Pilot212 (pilot201+jmp232 redirect
  @0x62c205, no cap): handler fires, transition crashes @0x44d461 (clamp jb->cave, edi=0x13b700b4
  heap-end). Pilot213 (212+trampoline@461/cave@466/jmp386) and pilot214 (jmpback388 leak):
  **load** crashes @0x62c257 fault 0x39172ef8. Pilot215 (212+jb→0x47f only): load also @0x62c257.
  Conclusion: tail-pass/FPU-depth parity from the cave fallthrough is load-critical for the
  downstream helper loop (0x62c060 fxch indices assume stack depth); transition crash needs a
  cave validity check that preserves load-path FPU behaviour exactly (compact edi-range check
  in the 30-byte cave, or restructured Izz check in 0x44d44b-0x47e space).
- **State:** exe restored to pilot212-jmp232 (best: load stable, handler fires, transition
  crashes @0x44d461 fault 0x13b700c8). PLR Shared="1" (pilot201-era value; restored "0" also inert).

## 2026-12-08 — input delivery solved to gizmo level; DRIVE gate isolated (pilots 220–227)

- **Pilot201/212 "load stable / handler fires" reinterpreted:** the pilot201 clamp layout
  (`jb`→cave@0x44d461, fallthrough→cave) has **no exit to 0x44d47f** — post-loop flow traps in
  clamp↔cave↔tail forever (index wraps eventually → idle fault @0x44d461 at +15–60 s). Prompt-DRIVE
  "handler firing" on 201/212/219 was this idle wrap fault, not click-driven. Terminating layouts
  (209 trampoline, 213, 216/218/221/222/224/226 clamp restructures) all load clean; their DRIVE
  inertness is the monitor-page gate below, not clamp semantics (byte-clamp pilots 216–226 inert
  for the same reason as 209).
- **VIDEOMODE=1 (800×600) is the Dec-05 mode** (DXVK swapchain 800×600; `Config.ini` had drifted
  to VIDEOMODE=0/640×480 during Dec-06 GTR2Config experiments). At =1, Wine WM_SIZE=800×600 and
  MSG/NCHITTEST coords are exact canvas coords (760,550). Menus/monitor reachable either way;
  restored =1 in sandbox (backup `Config.ini.bak-p227-premode1`). Coordinate space was **not**
  the DRIVE gate (still inert at exact coords).
- **XI2 delivery corrected (C test, `/tmp/xi2test3.c`):** XTest absolute motion → RawMotion with
  absolute raw values; XTest relative motion → RawMotion `[0, dx]` (x lost, dy in wrong slot —
  Xvfb/XTest relative bug); XIWarpPointer → no raw. Earlier "XI2 raw absent" conclusion was a
  2-byte mask bug in the test client (RawMotion bit 17 overflowed). Wine DI mouse hook/GDS(mouse),
  RawInput hooks, GetCursorPos/ScreenToClient: **all zero hits** on monitor page in every phase
  (menu→monitor); sbdt creates/polls only the DI *keyboard* device (`+dinput` trace: SysKeyboard
  CreateDevice+Acquire at startup, GetDeviceState cb=256 only; mouse never created). Monitor
  gizmo input is Win32 MSG peek only (game peeks WM_LBUTTONDOWN/UP itself; DispatchMessage never
  called; `+msg` trace proves DOWN/UP reach the peek loop with correct coords).
- **Long-press requirement:** nav-tool 50 ms clicks miss monitor gizmo polls (main thread ~90%
  CPU in AI physics; gizmo poll interval ~0.5–2 s). LEAVE TRACK activates with a single 0.5 s
  press (640-mode short clicks only focused it). DRIVE (760,550) long-press (≥0.5 s, reliably
  3 s hold) reliably shows the focus frame (4174 px, rect x1171–1261/root) but release never
  activates: trace line count unchanged, no `vehicledata.spt`, Game::Enter/pit/dispatcher
  breakpoints zero. LEAVE TRACK and TIMING tab (700,550) activate with the same press method —
  delivery/hit-test proven; **TOREALTIME release is gated in code**.
- **Gate negatives (all at 800×600 with long-press):** pit-spot force (player `[0x93eda0+0x4f90]`
  := static `0xfa80adc` via `process_vm_writev` after capturing both at assign `0x42a1ea`; player
  lookup by team-id 0x33 fails → 0, warning in trace), PLR `Race Session="0"` pre-launch (game
  rewrites to "1" during load; in-memory value at load also inert), NEXT SESSION long-press
  (677,338)/(738,357), Enter/Space long-hold on focused DRIVE, Race Weekend flow (lands cea5
  monitor variant, same gate), hover-only/saturation walks.
- **Pilot227 (cap-clamp test):** pilot209 + restore original `cmp esi,[ecx+0x240]` @0x62c198 +
  conditional `edi>28 → edi-=1` trampoline in int3 cave 0x51de40 → B-path trampoline 0x5bdf2e.
  Load clean (no dumps), DRIVE still gated → cap4-skip-cell hypothesis **refuted** (or gate reads
  the exact (29,28) cell; clamp writes (28,28)).
- **Code landmarks:** pending-page global `0x94d12c` (1=GARAGEPAGE, 2=TIMETRIAL_SELECT; consumer
  `0x494270`, writers `0x4bbd86/0x4bbf46`); Game state `[0x944608]=5` at monitor;
  `Game::Restart` @0x433570 (sets state 4; callers 42decf/4727e8/481f2a/481f3a/489efc);
  `Options_ToRealtimeButton@sbdt@@` RTTI name VA 0x6e7114 (vtable not yet located);
  "Realtime In Monitor" caption registered @0x514940. Landing page is **GARAGEPAGE**
  (top tab GARAGE; SAVE GAME/PROFILES/LEAVE TRACK bottom row; TOREALTIME rect (710,490)
  100×121 per `gtr2ui.mnu`).
- **State left:** exe=pilot209-cap4 (md5 b32811fe…, restored), Config VIDEOMODE=1, PLR BMW
  Race Session="1" (game-rewritten). Backups: pilot220–227 in sandbox root. Xvfb :79 unchanged.
- **Next:** (a) catalog GARAGEPAGE buttons by long-press scan (find MONITOR tab / session-start,
  which may ungate TOREALTIME); (b) breakpoint Options_ToRealtimeButton vtable OnRelease (locate
  vtable via TypeDescriptor 0x6e7108 → COL) during long-press DRIVE vs LEAVE TRACK to find the
  gate condition; (c) summary CAR/CIRCUIT tab selection + confirm tick (660,300) before CONTINUE
  (Dec-05 flow) — session-state completeness may be the gate.

## 2026-12-08 — DRIVE gate pinpointed to ToRealtimeButton OnRelease slot37 (pilots 228–229)

- **Vtable located:** `Options_ToRealtimeButton@sbdt@@` RTTI (TD 0x6e7108 → COL 0x6c3854 →
  vtable 0x686d7c). Monitor DRIVE gizmo verified same vtable at runtime (REL break:
  ecx vtbl=0x686d7c). Slot34 = OnRelease (0x4d2190), slot33 = OnPress (0x4d2150),
  slot5 = HitTest (0x4d4170), slot37 = 0x48e2b0 (sets global [0x6ea3c0]=2, notifies parent
  list at parent+0x154 via 0x4e30f0 — children found are beepSoundMiles objects only —
  then returns −1 **unconditionally**).
- **Gate trace (fresh run, DRIVE hold-press 15 s, gdb):** REL enter → GATE1 (parent-enabled
  0x4d1e20) al=1 pass → GATE2 (0x4d2140 capture check) eax=1 pass → GATE3 HitTest eax=1 pass →
  NOTIFY 0x4e30f0 runs → GATE4 slot37 eax=−1 → abort return −1; ACTION (0x4d1ce0, walks
  gizmo+0xfc action list) **never called**; gizmo+0xfc = NULL (TOREALTIME has no `.mnu`
  Actions block — app-button registration missing on GARAGEPAGE). Control LEAVE TRACK
  (GENERIC_BUTTON_NORMAL, same REL base): GATE4 eax=**0** → ACTION called → page change ✓.
- **Pilot228** (209 + slot37 `or eax,-1`→`xor eax,eax` @0x48e2c6): release now reaches ACTION
  but dispatch no-ops (empty list) — still no transition. Gate is registration, not the abort.
- **Manager latch:** after DRIVE abort, subsequent LEAVE/DRIVE presses produce no REL entries
  (even 15 s holds) until restart — first-interaction-per-run discipline required for tests.
- **Stock-original control blocked:** original exe + stock PLR loads with SEH fault @0x4581a2 →
  SimBin crash dialog (modal; Enter doesn't dismiss, OK click exits game code 05) — gizmo poll
  blocked, transition capture impossible on that path today.
- **Summary-tab path:** CAR/CIRCUIT tab clicks + confirm tick (660,300) land a dark night
  session page (2028…, gizmo poll frozen, LEAVE inert) — PLR start-time persisted; restore
  PLR from `Shovas.PLR.bak-p227-prerace0` for bright page. TIMING-page appearance in grid800
  was likely a timed session-phase change, not click-driven (not reproducible).
- **State left:** exe=pilot209-cap4, PLR=BMW (restored), Config VIDEOMODE=1. Backups:
  pilot228-slot37, PLR .bak-p229-bmw.
- **Next:** (a) find app-button registration: who populates gizmo+0xfc / parent+0x154 handler
  list for TOREALTIME (break at gizmo ctor 0x4ce31a from process start — pages pre-built at
  startup, attach before UI init — and trace .mnu parse → factory → registration condition);
  (b) alternatively force transition by calling the realtime-enter path directly (identify via
  ACTION dispatch by gizmo id [obj+0x111] in 0x4d1ce0/0x4e9530 jump table types 1–7);
  (c) check Dec-05 acceptance refs for which page DRIVE worked from (GARAGEPAGE vs
  MONITOR_SINGLE) and reproduce that page entry (RTNAV tab long-press scan, 15 s holds).

## 2026-12-08 — registration hunt: ACTION list never populated for TOREALTIME (pilot230)

- **Ctor/watchpoint result:** early-attach gdb (ctor break 0x4ce31a + hardware watchpoint on
  DRIVE instance `[obj+0xfc]`, python handler, SIGUSR1 pass-through): 19 ToRealtimeButton
  instances constructed at startup (DRIVE-on-landing-page = 0x705ace8, rect 710,490 — the
  MONITOR_SCHOOL instance; Open Practice lands there, not GARAGEPAGE — GARAGEPAGE definition
  in `gtr2ui.mnu` (lines 24513–24887) has **no** TOREALTIME gizmo at all). Watchpoint on
  `[0x705ace8+0xfc]` through summary→CONTINUE→monitor: **zero writes** — list stays NULL.
  AddAction sites (0x4d1c20/0x4d1c50) are only reached from `.mnu` Actions parsing
  (0x4df850 per-block registration) and gizmo cloning (0x4d7a80); TOREALTIME blocks never
  have Actions → app-handler registration must be code-side at page Enter, conditioned on
  something our flows don't satisfy.
- **Parent notification is a dead end:** slot37's 0x4e30f0 walk over parent+0x154 calls
  slot2 on beepSoundMiles objects only (all 19 instances share parent 0x345c448) — sound
  feedback, not the action. `[0x6ea3c0]` state machine (0x4c0f60) is likewise audio/feedback.
- **Race Weekend flow** lands a different instance (REL ecx=0x70bace8, fc=NULL too) — also
  unregistered; **Race Session="0"`** (Dec-05 PLR quirk) with guaranteed 15 s hold: REL fires,
  fc=NULL, no ACTION — ruled out.
- **Leading hypothesis (untested):** summary *selection validity* gates registration at page
  Enter. Default summary class is FIA GT (2003/2004 entries visible on CLASS page); converted
  BMW is `classes="FULL,WTCC_2008"`, ClassID=39 (far down the scrollable class list — wheel/
  Down-key scrolling didn't move the list in tests; entry click coords from OCR didn't hit).
  Dec-05 stock Ferrari is in a default-visible class → valid → handler registered → DRIVE worked.
  Next: scroll/select FULL or WTCC_2008 class (drag scrollbar / PageDown gizmo — locate via
  pixel analysis of list box), MODEL tab → select BMW 320si, CIRCUIT tab → select track,
  CONTINUE → DRIVE hold-press; verify `[gizmo+0xfc] != NULL` via watchpoint as the signal.
- **State left:** exe=pilot209-cap4, PLR=BMW Race Session="1" (backup `.bak-p230-bmw`),
  Config VIDEOMODE=1. Quick tests after docs commits: 227 run, 0 failures, 3 skipped
  (173 s wall — pre-existing slow modules).

## 2026-12-08 — pilot231: selection flows ruled out; dispatcher id lead

- **Explicit selection ruled out:** sandbox `.car` class edit (`classes="FULL, 2004,
  G2_2004, 24H_2004, WTCC_2008"` on 00001 BMW car, backup `.bak-p231`) made BMW 320si E90
  2008 appear first in MODEL list; explicit BMW click + CIRCUIT entry click + CONTINUE →
  DRIVE hold-press: REL fires, fc still NULL, no ACTION, no transition. Race Weekend flow
  (different instance, fc=NULL) and platinum Race Session="0" + 15 s hold also ruled out.
- **Stock on pilot209:** all 19 ToRealtimeButton instances have fc=NULL (memory scan) —
  registration absent globally on patched exe, not BMW-specific. (Stock page renders dark
  and gizmo poll appears frozen there even for LEAVE — separate frame-starvation quirk.)
  Stock on *original* exe: load SEH @0x4581a2 → modal SimBin dialog blocks UI (OK exits).
- **Forced handler call crashes:** jumping to transition handler 0x497870 with gizmo `this`
  segfaults @0x9465a0 (handler expects a string-object `this` from parent vtbl+0x1c(0x3a)).
- **Dispatcher lead:** tiny methods 0x497a30/0x497aa0 (vtable near 0x68eb48) switch on
  `[this+0x114]` id (0x361 → transition handler 0x497870; 0x362–0x364 → session-mgr calls
  0x42c570/0x42c510/0x42c540 on obj 0x6fde50). Transition handler 0x497870: gets string via
  0x4d4b60, parses (0x6282e0), fopen "rb" (0x63cd95 fmt 0x66c4fc), copies name to
  [0x9529b8], calls 0x414eb0, 0x42d830, state-2 dispatch 0x4f35a0, 0x42c9b0, then Restart
  wrapper 0x42dea0 (Game::Restart(1,1) + state=5 + track-name copy). Identifying the
  0x68eb48-vtable class + its instance global (to force-call with correct `this`) is the
  next step; alternatively find where manager sets `[mgr+0x114]` gizmo id on release and
  why DRIVE id never matches 0x361 in our flows.
- **Sandbox restored:** exe=pilot209-cap4, PLR=BMW (`.bak-p230-bmw` lineage), VIDEOMODE=1;
  BMW .car class edit retained in sandbox only (backup `.bak-p231`).

## 2026-12-08 — pilot232: state-2 dispatch traced; spawn-info field NULL

- **Dispatch chain (fresh run, gdb):** DRIVE release → REL (0x4d2190) gates 1–3 pass →
  slot37 (0x48e2b0) sets `[0x6ea3c0]=2`, notifies parent (beeps), returns −1 → manager
  (0x4e6b0b) skips ACTION → next frame state machine (0x4c0f60) sees state 2 → calls
  dispatch 0x4f35a0 → tail calls 0x432900 (Game), 0x591b20 (spawn-ish, reached ✓),
  0x438c70, 0x547120, then `esi=[[0x6fe28c]+0x39fc]`; NULL → skips 0x4f9b00/0x4fe640 spawn
  calls → calls 0x58bfb0([obj]+0x10). No visible transition, trace unchanged.
- **[0x6fe28c] active object = static driver (0x7006a0)** in all our flows (player ≈0x93eda0
  not selected); forcing [0x6fe28c]=player (and player +0x4f90/+0x39fc := static pit ptr)
  still no transition — but that test ran on a *latched* manager (post-abort presses produce
  no REL entries; first-press-per-run discipline required). Retest forced-active-object on a
  fresh run is still open.
- **`obj+0x39fc` readers:** only 0x4f3748 (dispatch) and 0x450f6d (`ecx=[esi+0x24b0]`,
  then floats at +0x300/+0x304/+0x30c — physics sub-object). NULL for player, static, and
  (by scan) all drivers pre-transition — likely a physics-model pointer whose creation
  fails/skips for the converted car (same root family as arr244 −inf elements: elem2
  sub-element index +0x30=29, stride-0x58 array). No direct writers found (struct-copy
  initialization during vehicle setup).
- **Manager latch:** after one DRIVE abort, later presses (even LEAVE, 15 s holds) produce
  no REL entries until restart. Earlier "inert" results on reused runs are unreliable;
  single-press-per-fresh-run is the only valid protocol (also explains some 0.5 s-click
  "misses": gizmo poll interval at monitor is ~0.5–2 s under physics load).
- **State left:** exe=pilot209-cap4, PLR=BMW Race Session="1", VIDEOMODE=1, BMW .car class
  edit retained in sandbox (backup `.bak-p231`).
- **Next:** (a) fresh-run forced-active-object test ([0x6fe28c]:=player *before first* DRIVE
  press, with dispatch breakpoints 0x4f35a0/0x4f3717/0x58bfb0); (b) trace writer of
  `obj+0x39fc` during vehicle setup (watchpoint from process start on player obj
  0x93eda0+0x39fc — allocation address deterministic per flow) stock-vs-converted;
  (c) converter-source fix for elem2 +0x30 index (the original Phase-2 blocker) — likely
  unblocks both physics sub-object creation and DRIVE spawn together.

## 2026-12-08 — pilot232b: forced active-object enters session (spt grows), spawn stuck on safetycar

- **Fresh run, `[0x6fe28c]:=0x93eda0` (player) before first DRIVE press + 15 s hold:**
  REL→DISP 0x4f35a0→0x432900→spawn-call 0x591b20 all fire; screen goes black (transition);
  **`vehicledata.spt` created and grows** (16 KB → 336 KB over ~90 s) — session/physics
  recording is live. This is the first in-session (non-monitor) state reached with the
  converted BMW PLR.
- **Stuck thereafter:** render stays black (mean 0), CPU ~98% spinning at 0x6013xx
  (list loop stride 0x14 over `[esi+0x170]`), telemetry ($rFactorShared$ @0x8340000) reads
  name=`2003 SafetyCar`, gear0/rpm0, pos fixed (0, 0.34, 2.18), vel 0; Escape, Home, F1, W, Up
  inert. Player vehicle physics init evidently fails/falls back to safetycar session —
  same converted-car physics family (arr244 elem2 +0x30 index → −inf elements).
- **Forcing after an abort does nothing** (manager latch: post-abort presses produce no REL
  entries at all, even 15 s holds) — first-press-per-run protocol is strict.
- **NEXTSESSION first** (15 s hold): focus frame only, `[0x6fe28c]` stays static driver,
  `[0x6ea3c0]` stays 0 — it neither sets active object nor ungates DRIVE.
- **State left:** sandbox pilot209 + BMW PLR (Race Session="1"), VIDEOMODE=1, BMW .car
  class edit retained (sandbox only). `vehicledata.spt` from the forced run left in place
  (evidence; delete to reset session signal).
- **Next:** (a) watchpoint player `+0x39fc` writer stock-vs-converted (process-start attach,
  python watchpoint on 0x93eda0+0x39fc — address deterministic per standard flow);
  (b) converter-source elem2 +0x30 fix (map field to .cas/.hdc source in converted BMW vs
  stock Ferrari) — expected to unblock physics sub-object creation, spawn, and DRIVE
  registration together; (c) until then, forced-active-object + DRIVE is a reproducible
  (if stuck) session-entry recipe for further spawn debugging (break at 0x601380 loop
  entry, inspect `[esi+0x170]` list/count). Baseline check: at monitor (pre-transition)
  the same 0x601380 loop runs with count=491 — normal per-frame work, not spawn-specific;
  the black render after forced transition is a render/fence block elsewhere (thread-PC
  sampling at monitor shows most threads in futex waits, one in TvOverlayMan).

## 2026-12-08 — pilot233/234: pit-index clamp works; spawn still stuck after forced entry

- **Pit lookup decoded:** accessor 0x401240 copies 28-byte records by index×28 from array
  `[0x6fbe80+0x160]` (52 records; valid pit spots ≈ first 20, rest zeroed). Player team-id
  `[obj+0x581c]`=51 → empty record → assign 0x403620 returns 0 → pit +0x4f90=0 + warning.
  Stock Ferrari player index <20 → pit assigned ✓ (verified by memory scan).
- **Pilot233** (clamp index at 0x401240 entry via int3 caves 0x51de40/0x51dea0): cave fires
  (edx=51 seen) but pit still 0 — assign also keys on the team-string pointer
  `0x6fbe94+id` (byte offset into name blob) built at 0x42a1aa from the *unclamped* id.
- **Pilot234** (clamp id at both caller sites 0x42a1aa/0x42a1bf via caves
  0x51de40/0x51dea0/0x51e040/0x51e0a0; `cmp id,20; jb ok; xor id,id`): **pit assigned**
  (player +0x4f90 = static's pit object), "No pit-spot assigned" warning gone. DRIVE still
  gated (fc=NULL, slot37 abort) — pit was necessary but not sufficient.
- **Forced-active-object on pilot234** ([0x6fe28c]:=player before first press): session
  entered again (spt grows) but **same stuck state** — black render, telemetry SafetyCar
  stationary (0, 0.34, 2.18), CPU ~98% in physics (0x43d5xx FPU loops + 0x6013xx list loop).
  Player vehicle spawn/physics init for the converted car is the remaining blocker —
  consistent with the arr244 elem2 +0x30=29 index defect (−inf inertia elements) corrupting
  spawn-time physics setup.
- **State left:** exe=pilot209-cap4 (234/233 are sandbox backups `.bak-pilot233-pitclamp`,
  `.bak-pilot234-teamclamp` — 234 is strictly better: pit warning gone, no other effect seen);
  PLR=BMW Race Session="1"; BMW .car has class-token edit (backup `.bak-p231`) and original
  Team string (restored from `.bak-p233team`).
- **Next (converter-source, the known root):** dump 0x62c060 first-call context stock vs
  converted (edi=[elem+0x30] per sub-element, [esi+0x30] per inner iteration, tbl base/size
  at [ecx+0x22c]) to map the +0x30 index field to its .cas/.hdc source; fix at converter
  (or sandbox .car/.hdc/.cas data) so indices ≤20; then retest DRIVE on pilot234 without
  forcing. Watchpoint on `[player+0x39fc]` writer (only 2 readers exist in .text —
  0x450f6d/0x4f3748; writer is struct-copy during setup) stock-vs-converted as the
  spawn-readiness signal.

## 2026-12-08 — pilot234 dumps: tbl[29] valid; forced spawn spins in 491-element loop

- **62c060 dump (both cars, pilot234):** tbl[29]=0xf3fe58 (heap matrix, identical stock vs
  BMW) — dangling-tbl smash theory was pilot202-era; inner indices run 20..39 normally
  (edi=esi30−1 pattern per object group). No index defect visible at entry on current exe.
- **Forced-active-object on pilot234** (pit valid + [0x6fe28c]:=player, fresh run):
  session entered (black transition, spt created/growing ~3.7 KB/s) but stuck: telemetry
  SafetyCar stationary (0, 0.34, 2.18), no camera/throttle response, main thread ~98% CPU
  sampling in FPU physics (0x43d5xx) and a list loop at 0x601380 (stride 0x14,
  count=[esi+0x170]=491, head=[esi+0x174]) — first frame never presents.
- **State left:** sandbox exe=pilot234-teamclamp (pit warning gone; otherwise =209),
  PLR=BMW Race Session="1", VIDEOMODE=1, BMW .car class edit retained (sandbox only).
  `vehicledata.spt` from forced runs may exist (evidence of session entry; delete to reset).
- **Next:** (a) identify 0x601380 loop owner (esi object vtable at break) and why its list
  has 491 entries post-transition vs monitor (break 0x60136c in monitor state for baseline
  count) — likely ghost/replay or particle209spawn-title list fed by converted-car element
  explosion; (b) elem2 +0x30 converter mapping via stock-vs-converted inner dumps
  (edi/esi30 sequences differ per object group — compare group counts: BMW cnt20+cnt5×4
  vs stock cnt20+cnt5×2 pattern observed); (c) +39fc writer via struct-copy watchpoint
  (arm before vehicle setup, attach ≪10 s after launch).

## 2026-12-08 — pilot235: distinct pit (id→1) enters session unforced, stalls at header

- **Pilot235** (pilot234 with clamp target id=1 instead of 0; caves rewritten mov-imm +
  jb displacements fixed): player pit distinct from static (0xf994ddc vs 0xf994c9c),
  warning gone, monitor clean. Cave-fit note: conditional active-set trampoline for
  pilot236 needs 3 caves (direct conditional store doesn't fit any single ≤16 B int3 run;
  cluster 0x4014f1/0x401503/0x401541 works with split layout) — not yet built.
- **Unforced DRIVE on pilot235:** session *starts* (spt created, 49152 B header then frozen;
  telemetry BMW name, pos NaN) — dispatch runs on static active-object, player spawn stalls
  before first frame. Forcing `[0x6fe28c]`=player mid-run after abort does nothing (latch).
- **Active-object writer found:** single writer `mov [0x6fe28c],ecx` at 0x42f030
  (SetActiveDriver(index): ecx = index*0x5860 + 0x7006a0 BSS driver array; then searches
  ptr array [0x6fe290] ≤104 entries to set [0x6fe288]=index). Player (heap 0x93eda0) is
  *not* in the BSS array — SetActiveDriver can only select BSS drivers (static by default).
  Spawn dispatch (0x4f35a0) gates on `[0x6fe28c]+0x39e4 != -1` and `[obj]+0x39fc` spawn-info
  (only readers 0x450f6d-struct-copy / 0x4f3748; no direct writers in .text).
- **402100 is pit-map init** (iterates [ecx+0x138] entries calling 0x581d90 with entry
  floats), called from spawn helper 0x58bfb0 — not an index lookup. Origin-spawn telemetry
  pos (0, 0.34, 2.18) in forced runs matches empty-record (index 51) position fallback.
- **State left:** exe=pilot235-pit1 (sandbox; pilot234 backup kept), PLR=BMW, VIDEOMODE=1.
- **Next:** (a) pilot236 cave-trampoline conditional `[0x6fe28c]:=esi` at assign store
  (only when clamped id≥20 ⇒ player) using cluster caves 0x401411/0x4014f1/0x401503/
  0x401541 split layout, then DRIVE unforced — expect session entry with player as active
  object from the start (no latch, no forcing); (b) if spawn still stalls at spt header,
  trace 0x591b20 arg2=1 activation path (0x584c70 from 0x58bfb0) entry/exit + `[obj+0x39fc]`
  writer via watchpoint armed before first DRIVE press (fresh run).
- **62c060 index comparison (pilot238):** stock INNER sequence (edi 20..39, esi30=edi+1,
  same object-group pattern cnt20+cnt5×4) is *identical* to converted BMW — the +0x30
  indices are global instance indices, not the defect. Remaining root is the −inf physics
  elements in the 44d inertia loop (converted GMT instance transforms), to be dumped at
  0x44d350 loop head (edi, [edi+0x10..0x18], mass +0xb0, name-ish +0x130) stock-vs-BMW.
- **Stuck-state analysis (pilot238):** 584c70 computed fields are sane (0.00035, 280.0);
  thread PCs scatter across physics (0x43d5xx/0x43ce8d), manager loop 0x601150
  (count=491 both monitor and stuck — all-cars broadphase, normal), 0x62b072, 0x633831;
  CreateOverlays entry never hits. Main thread is *running* (not deadlocked) — first frame
  simply never completes/presents, consistent with converted-car physics step explosion
  (−inf elements → broadphase/physics blow-up) rather than a UI/render fence.

## 2026-12-08 — pilot235–237: transition dispatch completes; spawn physics stalls

- **Pilot235** (id→1 clamp): distinct pits, warning gone. Unforced DRIVE: spt created
  (49152 B header, then frozen), telemetry BMW/NaN — dispatch on static object stalls
  before first frame. Forced-active (fresh, first press): session enters (spt grows),
  black + SafetyCar — reproduced twice (pilot209 and pilot234/235 bases).
- **Pilot236** (conditional `[0x6fe28c]:=esi` at assign store via extended caves
  0x51dea0/0x51e0a0 + jb retarget): active-object = player from load, but load crashes
  @0x569e69 (null-this accessor; setup consumers expect BSS-array object). Reverted —
  installed exe restored to pilot235. Early active-set is wrong; set-at-transition
  (runtime forcing) is the viable shape.
- **Watchpoint `[player+0x39fc]`** (armed at menu through setup, and separately armed
  before first DRIVE press on forced run): **zero writes ever** (converted). Stock also
  reads 0 at monitor — field is transition-time/spawn-related (`[obj+0x39e8]` sub-object
  +0x14; destructor-like 0x503f10 frees +0xc/+0x10 sub-ptrs). Only readers in .text:
  0x450f6d (physics step: floats at tire-obj +0x300/+0x304/+0x30c) and 0x4f3748 (dispatch).
- **Transition trace (forced, pilot235):** REL → 591b20(player+0x10,0,0) → 438c70 →
  547120(player) → 591b20 → 584c70(arg=1 activation) → 402100(pitmap, subobj) →
  584c70(arg=0) via 58bfb0 → dispatch tail skips 4f9b00/4fe640 (+0x39fc=0) → session
  live (spt) but black render, SafetyCar telemetry stationary, ~98% CPU in physics
  (0x43d5xx FPU + 0x6013xx list loop; 491-loop is normal monitor work too).
- **State left:** exe=pilot235-pit1, PLR=BMW, VIDEOMODE=1. Backups: pilot233/234/235/236.
- **Next:** (a) trace 584c70 computed fields (watchpoint [player+0x10+0x4684] stores during
  activation; FPU value NaN/Inf check) vs inputs ([esi+0x4024] etc.) to find poisoned
  physics parameter source in converted data; (b) converter elem2 +0x30 mapping via
  stock-vs-converted 62c060 inner dumps (group patterns differ: BMW cnt20+cnt5×4+cnt0×2
  vs stock cnt20+cnt5×2+cnt0×4 observed); (c) check .tyr/.hdc tire-model fields feeding
  [phys+0x39fc] reader at 0x450f6d (tire object floats +0x300..) — TireBrand=
  2008_Yokohama_RWD present in .car/.hdc and .tyr file exists, but manager warns
  `Non-existent tire brand ""` at startup for other cars.
- **62dce0 clean (pilot243):** all 4293 transform entries during load have finite
  pre/post +0x10 (positions like −1.295/0.995); obj+0x10 Y is already NaN at 62c060
  entry, so the −inf writer is in the 62e700 init chain (62da10 temp→object copy,
  stride-0x38 temps) before accumulation — breakpoint there next (watchpoint on
  cnt5 obj+0x10 armed at 62e700 entry via CLI watch created in breakpoint commands
  failed on gdb instability; use two-phase: break 62e700 conditional cnt==5 to learn
  object addr, then watchpoint on next run with identical attach protocol).
  Phase-1 result: 0x62e700 is the struct-level registration entry (ecx=0x947e04 struct,
  5392 calls during load), not per-object — per-object init is inside its loops
  (0x62da10 stride-0x38 temp copy at 0x62e735, 0x62dce0 stride-0x50 at 0x62e755);
  break 0x62da10 entry/ret next to catch the +0x10 Y copy source temp field.
- **Wheel-object identification (pilot239):** bad-Y objects are the 4 cnt5 objects
  (arr244[1..4], edi stride 0x248) = wheel assemblies (stock GMTs BMW_M3GTR_WHEEL_*,
  identical files); their +0x18 sub-vectors are sane, +0x40 pre-init garbage/zero.
  .cas has no instance matrices (placement from GMT nodes + .hdc) and carries stale
  source-game SearchPaths (`WTCC_2007\BMW 320si Teams\`, `drivers\WTCC_2008\`).
  Setup .HDC finder (0x544980, extension table .AUD/.CAS/.HED/.HDC) tries dir-of-.car
  then a second buffer; folder restructure to Teams/WTCC/BMW 320si 2008/ (3-level,
  PLR updated) + .hdc copy in car dir changed nothing (159 startup warnings are benign
  DB-build noise for all cars; no late warnings). Post-transition stall is in spawn
  physics (584c70 fields sane: 0.00035 / 280.0), main thread running physics+491-loop,
  render never presents.
- **Finder detail (pilot242):** 62c060-entry hook zeroing sub-element +0x40/+0x48/+0x50
  (pilot242, chained int3 caves) does *not* fix wheel Y (still −inf at 44d loop) —
  +0x40 garbage is not the Y source; Y is NaN already at 62c060 entry (PRE dump),
  written by registration transform copy (1/0 normalization on zero-length vectors
  from missing setup-time .HDC radii). Setup finder (0x544980, ext table at
  0x69d5e4) tries dir-of-[esi] then a second buffer (esp+0x62c, only use-site found);
  folder restructure + car-dir .hdc copy changed nothing (159 warnings are startup
  DB-build noise, all cars). Graft bisect: LOW-only and LOW+MED complete load with
  BADs remaining; +HIGH (either _B or _D) eliminates BADs but hangs load in solver
  (0x446xxx spins, NaN convergence loops at 0x4470ff/0x44714e/0x447034 back-edges;
  patches pilot237–241 nopping individual edges insufficient — multiple loops).
  Graft reverted; exe restored to pilot235.
- **Solver loop (pilot240):** setup FPU function 0x446c80–0x4472xx iterates 4 corner
  objects (stride 0x500) in an outer convergence loop (0x4470ae↔0x4470ff, `jp` on
  unordered fcom) — with NaN inputs it never exits (samples at 0x4470fa/0x447133/
  0x446caf). Full/partial LOD grafts trigger it via _D/_B registrations feeding NaN
  pickup points; patching the jp alone doesn't exit (second back-edge 0x447103).
  Proper fix is converter-side (valid pickup/transform data), not solver patching.
- **LOD graft test (pilot240, reverted):** replacing converted wheel/spindle instance
  blocks with stock blocks (LOW/MED/HIGH/MAX variants; all members present in .gtr)
  eliminated BAD inertia hits at load (0 vs 4+) — +0x40 initialization *is* tied to
  those mesh registrations — but load then hung in setup code (0x447xxx spins, dark
  loading screen never completes). Graft reverted; .cas back to 2-line SPIN instances.
  Variant to try next: graft only the first LOD pair (LOW) per tire, or register the
  extra meshes as separate instances, watching load completion + BAD count.
- **Wheel +0x40 init (pilot239):** at 62c060 return (0x62c552), BMW wheel sub-elements'
  +0x40 vectors are garbage (uninitialized heap: 8.5e304 etc.) or all-zero (fresh alloc),
  while +0x18 vectors are sane. 62c060 *consumes* +0x40 as inputs — garbage in → Inf tbl
  cells → object Y=−inf. Stock wheel .cas instances carry LOD-variant meshes
  (LOW/MED/HIGH/MAX) that converted .cas lacks (only SPIN wheel+disk); the missing
  registration pass (likely 62dce0 normalization triggered by LOD mesh loads) leaves
  +0x40 uninitialized for converted wheels. Wheel/disk/spindle GMT files themselves are
  stock-identical members of the converted .gtr. Fix candidates: add stock LOD-variant
  mesh lines (files exist in BMW_M3GTR_WHEELS.gtr members already copied) to converted
  .cas wheel instances, or patch 62c060 to normalize +40 first (62dce0 call inlined).
- **Graft bisect (pilot240):** LOW-only graft → load completes, BADs remain (4).
  LOW+MED → completes, BADs remain. +HIGH (either _B or _D-only) → BADs gone (0) but
  load hangs in solver (0x446xxx spins, dark screen, render never presents; CPU ~95%).
  Full graft hangs identically. Solver-exit patches (pilot237 je→jmp @0x44717a;
  pilot239 nop jp @0x4470ff; pilot240 nop jp @0x44714e; pilot241 nop jne @0x44713a/
  @0x447034 from pilot240 base) do not complete load — multiple NaN back-edges in the
  0x446c80–0x4477xx solver (samples 0x446a14/0x446b15/0x446f0e/0x4474d4 after patches).
  Graft reverted (.cas restored from `.cas.bak-p240orig`); exe restored to pilot235.
- **State left:** exe=pilot235-pit1, PLR=BMW (WTCC folder path, Race Session="1"),
  VIDEOMODE=1, .cas = original converted (2-line SPIN wheel instances).
- **Next:** (a) dump solver inputs at first *ordered→unordered* transition (break
  0x446caf with $ah condition was negative at load; break 0x4470fc showed no unordered
  hits in grafted load either — NaN enters via computed state, so watchpoint the first
  NaN store into solver locals [esp+0x110..0x158] during grafted load); (b) converter-side:
  emit LOD-variant wheel instances *and* fix the solver input data they feed (converted
  body GMT pickup points — compare converted BODY_A GMT node transforms vs stock via
  gmt_tool node dump); (c) alternative registration fix: patch 62c060 entry to call
  62dce0 normalization for cnt5 objects before accumulation (exe patch, no .cas change).
- **Pilot243 solver-exit (new):** outer-loop exit at `0x4476fe` (`fucomp` step vs L48,
  exit originally via parity trick `test $0x44; jnp` = equal-only). Patch
  `test $0x44→$0x40` + `jnp→jne` (2 bytes) exits on C3=1 (equal OR unordered/NaN).
  BMW load now completes to GRID (was solver-hang; BAD count at 0x44d37e = 0).
  Stock solver shows identical L48 saturation (0.00125→0.0025→DBL_MAX, locals NaN
  from iter2) and exits via DBL_MAX equality; BMW step goes NaN (DBL_MAX−DBL_MAX)
  before equality → infinite loop. Note pilot235 also hangs in solver now even
  without gdb (sandbox drift since pilot235 era; .sp/.hdc copies ruled out).
- **Transition crash chain (pilot243→251):** DRIVE → PlayerFile::Restart loop calls
  getter `0x585c10` (position lookup `0x402c90` by driver pos `[arg+0x3e64]` /
  ori `[arg+0x4448]`); BMW driver pos/ori are NaN → lookup returns 0 →
  crash #1 @0x55b6f8 (`cmp [esi+0x48]` esi=0), crash #2 @0x58a474 (CreateOverlays
  helper, same getter), crash #3 @0x5355db (`ebp=[edi+0x4444]` cached getter result
  = 0). Fixes layered in pilot249/250/251 (all on pilot235 base):
  (a) null-guard cave at 0x55b6f8 → loop increment 0x55b8e4;
  (b) dummy-object return at 0x585c10 exit (0x585d12): if eax==0 return zeroed
  .data dummy @0x6e9f43 (+0x48=2, +0x130=1) AND store it to `[esi+0x4444]`;
  (c) branchless sanitizer at solver exit (hooked jne @0x4476fe): zero NaN/Inf
  (exponent==0xff) floats in corner groups (esi+0x378..0x1290 stride 0x500,
  +0x23b8/0x23c0/0x21d0) and player driver pos/ori (esi−0x7800+0x3e74/+0x4458).
  Bug found en route: conditional sanitizer (pilot248/249/250) fell through into
  int3 pad when zeroing actually triggered (SIGTRAP @0x40fd7d) — branchless
  mask version (sbb/and) in pilot251 fixes it.
- **Pilot251 state (best so far):** load → GRID → unforced DRIVE enters session:
  `vehicledata.spt` grows (44K→224K+), no minidump, main thread inside
  CreateOverlays helpers. BUT screen stays black (mean 0.0), telemetry =
  "2003 SafetyCar" (static template, gear0, pos NaN unforced / origin finite
  forced-active, rpm 1287 unforced / 0 forced). Player spawn-info
  `[player+0x39fc]` still 0 (only readers 0x450f6d/0x4f3748; written by struct
  copy in setup) → spawn calls skipped, first frame never presents.
  Forced-active (gdb `[0x6fe28c]:=0x93eda0` at slot37 0x48e2b0) same black.
- **State left:** exe=pilot251-combo3 (md5 a3a008f9…), backups pilot243-solverexit
  (82cd3320), pilot244-nullguard (fa5f35eb), pilot247-dummyret2 (51ad9fba),
  pilot248-sansolver, pilot249-combo, pilot250-combo2. PLR=BMW p230 (2-level path;
  engine resolves via scan), VIDEOMODE=1.
- **Next:** (a) in-session render test: ESC/F1/Home taps + screenshot stats to
  distinguish render-stuck vs camera-at-origin; (b) find writer of
  `[player+0x39fc]` struct-copy source (watchpoint in stock run at setup) and
  why converted template field is 0 (solver corner-object pointers
  `[esi+0x428..]` from 62e550 name lookups fl_wheel/fl_spindle/… in .sp list —
  check dummy/zero returns there); (c) converter-side .sp pickup audit vs stock
  (BAR lengths/posbody graphs) for the NaN step source.
- **Pilot252–254 + spawn-info closed (negative results):**
  - Stock dispatch also has `[active+0x39fc]=0` (SI capture @0x4f3748, eax=static
    0x7006a0) — spawn calls 4f9b00/4fe640 are ghost/replay only, NOT the blocker.
    Forcing `[player+0x39fc]`=calloc dummy aborts cleanly to GRID.
  - Stock now also hangs in solver on pilot235 (environmental drift; pilot243
    stock crashes at transition, pilot251 stock = black frame). Patched exes are
    BMW-specific hacks; stock presenting a frame is no longer reachable here.
  - Pilot252 (no sanitize) = same black frame as pilot251 → sanitize innocent.
    Pilot253 (+corner-object double sanitize at solver exit: ptrs
    [esi+0x428..0x1900], fields +0x10/+0x150/+0x158/+0x160) and pilot254
    (+post-accumulation sanitize @0x62c552) also black, telemetry NaN (static).
  - Corner ptrs/doubles identical stock-vs-BMW pattern (ptrs valid, +150 NaN at
    iteration2 in both; stock final values finite -35.3/+4.5/-499 via later
    recompute, BMW step NaNs first). Solver internals exhausted.
  - Session state on pilot251/253/254: main thread cycles physics
    (43xxxx tire, 62xxxx/63xxxx objects, 446xxx solver, 458xxx inertia);
    all other threads futex-wait; DXVK show no Present errors; ESC, F1, Home, Up
    have no effect; `vehicledata.spt` grows slowly (12K→224K over minutes);
    telemetry = single map "2003 SafetyCar" @0x8340000 (no BMW slot exists —
    player vehicle physics never binds; forced-active gives finite origin pos
    (0,0.343,2.183) + rpm 0, unforced gives NaN pos + rpm 1287 idle).
  - Remaining root candidates: (i) converted BODY GMT pickup/node transforms
    feeding 62c060 (offline GMT compare started: converted BODY_A parses,
    3 meshes vs stock CHASSIS_A 11 meshes — node transform dump not yet done);
    (ii) physics step recomputes NaN per frame from .sp BAR geometry
    (43xxxx loop) despite solver-exit sanitizers; (iii) camera bound to static
    template object (NaN) rather than player heap object.
- **State left:** exe=pilot254-combo6 (sandbox), PLR=BMW p230, VIDEOMODE=1,
  .cas original. Backups: pilot243/244/247/248/249/250/251/252/253/254 in
  sandbox dir. No cockpit frame or telemetry motion evidence yet.
- **Pilot254 long-run + template-copy trace (negative):** forced session runs
  ~3 min (spt 32K→192K, black throughout, telemetry frozen SafetyCar origin)
  then crashes (minidump 08:11:18; site not captured). Tire-loop locals
  (43ce40) are NaN at loop entry (stack vectors edx/ebx NaN) — computed
  upstream in the 43xxxx physics function from driver fields. Struct-copy
  `0x43c360` (template corner doubles [ecx+0x240..0x4f0] → physics object)
  never hit in load (early-attach) or transition windows with BP armed —
  template dump still outstanding; call it from a session-restart context.
  Converted BODY_A GMT vertices are finite/plausible (offline bounds check) —
  GMT pickup hypothesis weakened; .sp BAR geometry remains suspect.
- **Sandbox state left:** pilot254 installed, PLR=BMW (p230), no game running,
  dumps/spt cleaned.
- **Pilot255 + resolution/FPDRIVER tests (negative):** pilot255 adds solver-exit
  template-double sanitizer (corner fields +0x140/+0x148/+0x160/+0x188/+0x310…
  from live NaN-offset dump at 0x440860, esi=physics obj 0x946868): still black,
  SafetyCar NaN. Copying all loose BMW files (.cas/.sp/.tyr/.eng/.aud/.cam)
  next to the .car in `1/` changed nothing. Uncommenting FPDRIVER (GMT exists
  in MAS) changed nothing (warning is from SafetyCar template init). Finder at
  0x54497c (true boundary; 0x544980 was mid-instruction) *does* run for all 159
  DB entries incl. BMW #146–159 with correct .car paths — .HDC resolution at DB
  build is not obviously broken; whether the recorded .hdc path is used at load
  remains open. Physics temps at 0x440860 are NaN in both cars (transient);
  stock final values finite, BMW's remain NaN through the step.
- **State left:** exe=pilot255-combo7 (77303068), PLR=BMW p230, .cas restored
  original converted (2480b626), 1/ copies removed, dumps/spt cleaned.
- **Next:** (a) dump mega-function (0x440xxx) entry inputs — driver object
  fields feeding temps ([esi+0x24b0] tire obj +0x300 fields at 0x450f6d);
  (b) capture long-session crash site (pilot254/255 forced, catchpoint,
  ~3 min); (c) converter-side .sp BAR/pickup audit vs stock (posbody graph,
  BAR lengths) — solver inputs from .sp are finite but geometry may be
  singular (zero-length BARs → 1/0 in solver iteration 2).
- **Pilot256–259 + traces (negative):** solver-exit chain *does* run in session
  (PCHAIN hits); template fields mostly zeroed by pass5, but phys+0x298/+0x798
  (solver corner rel +0x1e8) stay NaN — rewritten per frame by mega-function
  (0x440xxx) after sanitize. Pilot256 covered rel 0x1e8; pilot257 sanitizes
  contact temps at 0x440860 (verified: post-call temps finite); pilot258
  initializes uninitialized solver locals [esp+0x2d0/0x2d8]=1.0 at 0x4464ea
  (locals are only written in a conditional block at 0x446df3 that BMW's path
  skips — the Dec-05 drift source); pilot259 also zeroes phys+0x298/+0x798 in
  the 0x440860 cave. All still black/SafetyCar. GMT flags 0x20→0x4000000 on all
  114 MAS GMTs: no change (restored). Tire reader at 0x450f6d, struct-copy
  0x43c360, temp-builder 0x43c870: none ever execute in load/session flows
  (BPs armed, zero hits) — dead paths for this flow. Pilot255 forced survives
  >3 min (spt 408K) where pilot254 crashed ~3 min.
- **State left:** exe=pilot259-combo11 (dc41bb69), PLR=BMW p230, .cas/.gtr
  originals restored, no game running, dumps/spt cleaned.
- **Instancing/open traces (pilots 317/318):** loop at 0x616134 runs per
  stage (converted instances carry record flags 0x20084011; one stock-origin
  0x84011) but esi objects carry no name strings to correlate BODY.
  File-exists helper 0x63fb73 never called with .gmt paths during preview
  generation — GMTs load via MAS reader path, not loose-file checks.
  BODY_A/B/C load failure point still unlocated (loader entry by filename
  needs the MAS-reader function, not yet identified).
- **MeshFile handler trace (pilot328):** loader entry 0x5d68d0 (filename in
  arg2) hits only for non-BODY meshes in SHOWROOM (BACKLIGHT/WINDOWS/driver);
  BODY_A/B/C never attempted in preview *or* session load (filtered trace,
  zero BODY hits). MeshFile key lookup at 0x5db909/skip at 0x5dc21f: skip
  buffer shows instance names (EXTDRIVERBODY/LFTIRE/...), BODY lines never
  reach the handler — generation (vehgen rewrite in-memory) drops BODY
  MeshFile lines before load, regardless of `<MAX>`/`<NOTSPIN>` token,
  stage combo, material rename, or texture files. Remaining suspects:
  SLOT000 instance-level attribute (VisGroups/Render/Actor) in converted
  .cas vs stock, or MeshFile line *content* beyond token (CollTarget=
  False on BODY lines vs stock True on COLLISION... BODY lines have
  CollTarget=False — stock CHASSIS lines also False ✓; ShadowReceiver
  identical). Next: diff SLOT instance block headers converted vs stock.
  SLOT-header diff done: both `Moveable=True` + `Actor=VEHICLE` (stock line
  46 after CHASSIS/EXPO lines, converted line 34 before windows that *do*
  load) — Actor placement exonerated. `<HIGH>` BODY tokens (stock session
  detail level) also negative in SHOWROOM (pilot329: mean 79.7 unchanged,
  fragments only; `<MAX>` session DRIVE test pilot324 also black/SafetyCar).
  Still untried: `<SPIN>` (stock SHOWROOM body token on CHASSIS_A) on the
  BODY_A line, and generation rewrite inspection (vehgen content). Sandbox
  `.cas` currently carries `<HIGH>` BODY tokens (backup `/tmp/cas_backup.cas`
  = original `<NOTSPIN>`).
- **Generator token filter decoded (pilots 330–335):** vehgen rewrite at
  `0x578xxx` comments out (`//`) tokened lines unless generation mode
  matches: NOTSPIN iff mode∈{0,5}, SPIN iff mode≠0, LOW=1, MED=2, HIGH=3,
  MAX=4, EXPO=5 (mode at `[esp+0x10]`). SHOWROOM mode=5 ⇒ `<EXPO>` lines
  live (stock uses `<EXPO>` for showroom body). `<SPIN>`/`<HIGH>`/`<MAX>`
  BODY tokens all negative in SHOWROOM; `<EXPO>` BODY_A is attempted.
  Note: a stale copy of the `.cas` in team subdir `1/` shadowed earlier
  tests (sync both copies). `GenString=108` exonerated (no change).
- **Material tier-range bug — root cause + fix (pilots 336–355):** with
  `<EXPO>` BODY_A live, instancing loop `0x616134` crashes storing through
  accessor `0x5e5260` returning null for `WC_TEAM_BODY` at index 6.
  Accessor is bounds-checked against stage-array count `[mat+0x100]`
  (= t1+t2+t3 tier counts); loop bound = tier start+count. Live BMW
  fields: sel=3, t1=(0,1), t2=(3,1), t3=(4,3), array count=5 ⇒ tier3
  indices 4,5,6 exceed array. Stock `WC_TEAM_BODY1_PA`: t1=(0,3),
  t2=(3,4), t3=(7,3), count=10 — contiguous. File offsets (serializer
  `0x5e7350` order): flags@+0x40, t1@+0x90/+0x94, t2@+0x198/+0x19c,
  t3@+0x2a0/+0x2a4 (parser's stage0/1 "tails"). Entries are textures
  (BODY_D×3, BODY_R, EMAP). Fix: rewrite tier starts contiguously
  (t2:=t1_start+t1_count, t3:=t2_start+t2_count) and set flags bit 0x40
  when tier3 present. Sandbox MAS patch (BODY_A/B `WC_TEAM_BODY`:
  t2=(3,1)→(1,1), t3=(4,3)→(2,3), flags|0x40) ⇒ **SHOWROOM renders the
  full textured BMW body** (pilot354, livery/driver/windows visible;
  wheels absent in EXPO as expected). Implemented in converter as
  `gmt_layout.normalize_material_tiers` (both old→new paths). Exe-side
  accessor/store guards (pilots 342–347) superseded — do not use.
  Stock Ferrari also crashed in SHOWROOM EXPO on pilot259/pristine in
  this sandbox at the same accessor (its `WC_TEAM_BODY1_*` tiers are
  contiguous in file, so stock crash there is a separate sandbox
  generation-mode artifact; BMW fix verified independently).
- **Session still black after BODY fix (pilots 355–362):** forced DRIVE
  enters session (spt grows), frame pure black, telemetry SafetyCar-only
  (gear0/rpm0, pos origin forced / NaN unforced), with `<HIGH>`,
  `<EXPO>` and untokenized BODY lines alike. Memscan absence of BMW
  strings in session is *not* evidence (stock session also scans 0 for
  chassis filenames — buffers freed post-load). `VehGraphics::Init`
  (`0x57cfa0`) fires exactly twice in garage phase (vehgen.scn2/scn3)
  for both stock and BMW, never at DRIVE — graphics are created in
  garage phase and reused; BMW graphics creation succeeds (tier fix).
  Stock baseline (pristine exe, pilot359/361): unforced DRIVE enters
  cockpit view (pit-out frame, dash), telemetry `Ferrari 360 Modena`
  rpm≈1929, pos finite. BMW differs only in physics bind: telemetry
  stays `2003 SafetyCar` template (pos NaN unforced / origin forced),
  i.e. player hdvehicle/physics init falls back before/at solver —
  the documented solver-NaN family (pilots 243–262: solver must
  complete finite; pilot243 alone crashes transition at the
  0x61615c-family null chain, pilot259 combo enters session but
  physics never binds). `.HDC` "Could not find" spam (159×) occurs
  identically in stock trace — benign. Next: solver input tracing
  with correct BODY materials now loading (62c060 entry fields on
  pilot259), or .sp/.hdc semantic audit vs stock M3GTR using the
  Open-rFactor closed-form corner placement as reference.
  Sandbox state: pilot259 exe installed (`dc41bb69…`), BMW PLR p230,
  tier-patched `.gtr` (`1eb6fc87…`, backup `/tmp/bmw_gtr_backup.gtr`
  = pre-patch `0c94cfcc…`), `.cas` BODY lines untokenized (both
  copies synced), no game running, dumps/spt cleaned.
- **62c060 entry comparison (pilots 363–366):** refined traces at
  `0x62c060` (`__thiscall`, this+0x240 count, this+0x244 array,
  stride 0x248) for stock/pristine vs BMW/pilot259 vs BMW/pristine:
  counts pattern identical (20/5/5/0/0/5/5/0/0/0/0 over 11 objects),
  this+0xf0..0x130 inertia-like doubles in-family (BMW wheels
  39.93/38.46/37.25 vs stock 36.40/38.45/40.79), elem doubles finite
  on pristine for both. Differences: (1) stack arg slot reads NaN
  (`0xfff80000`) from cycle 2 on pilot259-BMW vs finite stock/pristine
  — but arg slots are misaligned reads (args via FPU/stack doubles),
  so treat as weak evidence; (2) pilot259-BMW elem0 +0x40/+0x48/+0x50
  read 0 in session phase vs pristine-BMW finite rotation values
  (+0x38=0.295, +0x40=−0.471, +0x48=0.053, +0x50=0.881) in load phase —
  pilot259 sanitizer caves zero fields the real solver needs, while
  pristine hangs (diverges) instead. Solver "entry" `0x446c80` is an
  int3 pad before mid-function code (never hits as entry; loop head
  is `0x4470b0` per earlier pilots). `.sp` text diff vs stock M3GTR:
  structurally parallel (11 bodies, JOINT&HINGE wheels, 7+ BARs per
  corner, ori all-zero both) — no missing/extra constraints; masses
  and BAR endpoints differ as expected per car. Next: trace solver
  conditional-block (`0x446df3`) input fields on pristine BMW during
  load hang, first-divergence vs stock; do not add more sanitizer
  zeroing (it manufactures the NaN feedback).
- **Conditional-block + template-identity traces (pilots 367–372):**
  at `0x446df3` (pristine, first vehicle): BMW loc2d0 peaks 0.121@40
  then decays/oscillates to ~4e-5 by iteration 3000 (limit cycle,
  never crosses exit threshold ⇒ load hang); stock loc2d8 grows
  steadily instead of saturating. `[esi+0x21e8]` = 1/[template+0x750]
  = 1/EngineInertia (copy at `0x457146`: +0x750→+0x21e0,
  reciprocal→+0x21e8, +0x768→+0x21f0, +0x758→+0x21f8, +0x760→+0x2200).
  **Key finding:** in BMW runs the template at that copy site is the
  *SafetyCar* (FuelConsumption 7.23e-05, EngineInertia 0.175, idle
  1200 — all match `SafetyCar.eng`), never the BMW (0.11/1700rpm in
  `2008_BMW_320si.eng`); in stock runs it is the Ferrari. The traced
  solver object (esi=0x9465a0) in BMW load is the SafetyCar vehicle —
  BMW player template creation aborts *before* finalization copy at
  `0x457146`, session falls back to SafetyCar template (explains
  SafetyCar-only telemetry). `.eng` parser (`0x595877` open; keys
  FuelConsumption@+0x740, FuelEstimate@+0x748, EngineInertia@+0x750,
  IdleThrottle@+0x768 clamped [0,1], IdleRPMLogic@+0x758/+0x760)
  opens files fine (6 opens in BMW load) — failure is downstream of
  .eng parse (hdvehicle/.sp build or .car→HDVehicle resolution).
  Next: trace template-build caller return codes (.car HDVehicle= →
  .hdc/.sp creation → finalization) to find abort point; candidates:
  .hdc field conversion, .sp constraint parsing, tire resolution.
- **PLR finder-path fix — BMW template now binds (pilots 373–403):**
  root cause of SafetyCar substitution: PLR `Vehicle File` lacked the
  series segment (`GAMEDATA\TEAMS\BMW 320SI 2008\1\...` vs stock's
  `GAMEDATA\TEAMS\NGT\FERRARI 360 TEAMS\...`), so finder lookup missed
  and slot0 vehicle record fell back to SafetyCar (record 0:
  `SAFETYCAR.HDC` at player-path `.hdc` call `0x5914b9`). Fix:
  `GAMEDATA\TEAMS\WTCC\BMW 320SI 2008\1\00001_08_BMW_TEAM_UK.CAR`
  (backup `Shovas.PLR.bak-p384-wtccfix`). Verified: telemetry name
  becomes `BMW 320si E90 2008`, session monitor (GRID/Open Practice)
  reached unforced on pilot259. Remaining failure is now inside
  template finalization `44b330`: pristine crashes at
  `0x5d0f43` via loop `0x44b710` — wheel-entry ptrs
  `[tmpl+0xb60+0x128*i]` (i=0..3) and vec3 floats are null/zero for
  BMW vs valid for stock (ptrs 0x1628fb10…, positions ±0.86/∓1.3).
  `.sp` named-body lookups in `442960` succeed for BMW (ptrs at
  manager+0x428/0x42c/0x928 non-null; strings body/fl_wheel/…/
  fl_steering all present in converted `.sp`); getters `56a030`/
  `569e60` return identical objects for both cars. Fill of wheel
  entries happens in `44b330` prologue conditional FPU branches on
  arg2 template fields ([arg2+0x602] byte, +0x608/+0x610 doubles)
  and .hdc-struct fields ([edi+0xbc4]/[edi+0xc04] via 569e60) —
  next trace: those branch fields BMW vs stock at `0x44b432`/
  `0x44b4c1`/`0x44b4fe`, then map to .hdc keys (595fe0 parse).
- **Branch-field results (pilots 404–411):** b602=1 both, d608=0
  both; **d610: BMW 1.58 vs stock 0**; edi_bc4/c04/+144: BMW 0/0/0
  vs stock 1/1/2 (ints). bc4/c04 store candidate `0x4352d0`
  (eax=0 when bl=0; bl set iff [esp+0x38] string=="Road Course"
  via getter `5408c0` key "Track Type" on finder `0xb6a2ba`) —
  but breakpoint at `0x43519d` never hits in-window for either
  car (early-attach included), suggesting bc4/c04 for the player
  template come from the `595fe0` .hdc parse itself (or ctor
  defaults), not that store. Track hypothesis tested negative:
  BMW PLR on Anderstorp (stock track) still crashes pristine
  (minidump, pilot411). Watchpoint on edi+0x144 hits once in
  stock (0→0x3ff00000); bc4/c04 watchpoints armed at ctor entry
  never fire in-window (values preset by ctor/parse).
  Next: locate 595fe0 key→offset writes for +0xbc4/+0xc04/+0x144/
  +0x610 by disassembling its parse loop (lea+push-key pattern
  like .eng parser at 5958xx), then diff converted .hdc values
  for those keys vs stock M3GTR.hdc.
- **Key mapping + RearWheelTrack negative (pilots 407–413):**
  arg2+0x610 = RearWheelTrack (key push at `0x597a2a`, [GENERAL];
  +0x608=FrontWheelTrack, +0x618/+0x620=Left/RightWheelBase).
  BMW .hdc had RearWheelTrack=1.580 vs stock 0.0 — but zeroing it
  in sandbox (both .hdc copies) does **not** fix pristine crash
  (identical regs at `0x5d0f43`): exonerated as root cause
  (restored original 1.580 in sandbox). edi+0xbc4 is first dword
  of a 61-entry stride-0x40 table (copy loops at `0x4342d3`/
  `0x434396`, ctor+parse helpers in 434xxx); no direct
  lea/stores to +0xbc4/+0xc04/+0x144 exist in 595fe0 range —
  values arrive via indexed table fills. Watchpoints armed at
  ctor entry (595110) never fire in-window for bc4/c04 (preset
  by ctor at 4342xx init loops / parse fills before DRIVE load);
  +0x144 watchpoint hits once in stock (0→0x3ff00000).
  Next: dump bc4-table first-dwords (61 entries) + c04/144
  region at `0x44b611` BMW vs stock to identify which table
  entries differ, then trace the fill call for the first
  differing entry back to its .hdc key.
- **bc4 table dump (pilot414):** 61 entries × 0x40 at edi+0xbc4
  (edi=.hdc parse struct), first dwords: BMW entries 0,1 = 0,0
  vs stock 1,1 (c04 = entry1); entries 5–9, 12–13, 29–40, 46–49,
  53–60 (0x2c BMW vs 0x63 stock) also differ; entries 2–4,
  10–11, 14–27, 28, 41–45, 50–52 identical. Entry layout:
  +0 int, +4 = 0, +8 flags (0x80000001 entry0 / 0x1 others),
  +0xc name/data ptr (identical heap addrs both cars), rest
  heap garbage identical. Table looks like parsed .hdc
  key-records (first dword = value/count per record);
  entries 0/1 zero for BMW while stock=1 — these feed
  `569e60` getter calls at `0x44b61c`/`0x44b62e`
  (args [edi+0xbc4]/[edi+0xc04]) inside 44b330 fill.
  Next: identify table entry→key mapping (595fe0 record
  append path: which key writes entry0/entry1 first dwords),
  diff those .hdc values BMW vs stock.
- **Entry layout check (pilot415):** entries are NOT .hdc
  key-records: entry+0xc holds code/self pointers (entry0:
  self+0x24 inline; entry1: .text addresses 0x64b0c88 BMW /
  0x6544f88 stock, both point at empty/non-string bytes),
  +0x10.. heap garbage identical between cars (deterministic
  allocator). First dwords (0/1) are small ints fed as
  `569e60` getter indices at `0x44b61c`/`0x44b62e`. The
  edi+0xbc4 region is likely a method/index table inside the
  595110 template struct initialized by ctor loops at
  `0x4342xx`, not parse output — entry0/1 indices may index
  .sp body array (count=11 both cars) or curve tables.
  Next: trace 569e60(idx) semantics (what object/index 0 vs 1
  selects) and where index values for entries 0/1 are set
  (ctor default vs parse overwrite) via watchpoint armed at
  595110 entry on the *player* struct (not SafetyCar).
- **569e60 semantics + watchpoint negative (pilots 416–417):**
  `569e60` is a bounds-checked registry getter
  (`idx<0 || idx>=[this+0x10]` → log+0, else
  `[this+0x14]+idx*0x7d8`; object from `56a030` on global
  `0xf37010`) — idx 0 is valid for BMW, so getter failure is
  not the fill cause. Hardware watchpoints on bc4/c04/+144
  armed at `595110` ctor entry fire only on allocator/memcpy
  traffic (ntdll pcs 0x64xxxx/0x7bfxxxxx, values cycle through
  heap pointers) — the struct is heap-copied during build, so
  watchpoints cannot attribute semantic writes. bc4/c04=0 for
  BMW is already set by the time `44b330` reads them; stock=1.
  Next: dump the `569e60` registry entries 0/1 fields
  (+0x38/+0x228 doubles used at `0x44b649`/`0x44b682`) BMW vs
  stock at `0x44b611` — fill divergence may be in those
  objects' contents (tire/suspension registry) rather than
  indices; map registry to .tyr/.hdc tire data.
- **Registry dump (pilots 418–420):** `569e60` registry
  (from `56a030` on global 0xf37010): stock count=6, BMW
  count=2 (per-car tire compounds from .tyr; BMW
  `2008_Yokohama_RWD.tyr` vs Ferrari set); entries uniform
  d38=d228=0.32 stock vs 0.305 BMW (tire radii), w10=0xe vs
  0xf, w14 flags 0,0,0,1,1,1 stock / 0,1 BMW. Indices are
  valid both. Wheel-entry ptrs at tmpl+0xb60: note
  vehicle+0xb60 also receives FLOAT stores in scene loader
  (`0x589881 fstps (%ebx)`, ebx=ebp+0xb60) — the loop's
  `[ebx-0x94]` "pointer" for stock (0x1628fb10…) may be a
  float field reinterpreted, or filled by a computed-address
  store not yet located; BMW entry remains 0. Next: trace
  writes to tmpl+0xb60 (vehicle slot0 base known at
  `0x44b330` entry) via watchpoint armed at `0x4579e1`
  (442960 call site, template known = [esi+0x24b0] after).
  On pilot259 (solver-exit patch) the same failure is masked:
  session monitor reached, pos NaN, in-session DRIVE inert.
  `.hdc` section/key sets are otherwise identical to stock.
- **Wheel-ptrs watchpoint (pilot421):** armed at `0x4579e1`
  (vals all zero both cars at arm). Stock: first hits are
  per-frame FLOAT writes at `0x575403` (rep movsl 9-dword
  matrix copy) and `0x57548e` (matrix stores) to entries
  1–3 only (7565 hits, none for entry0/+0xb60, no pointer-value
  writes observed before float phase) — so stock "ptrs" read
  by the load loop (`0x1628fb10` etc.) are NOT written via
  observed stores between .sp load and loop; they are likely
  bulk-copied (memcpy/rep movsl from template local) before
  the arm point in a *previous* 44b330 invocation (garage
  phase, edi=0x12aa098 second call in pilot399), i.e. entries
  are filled on first 44b330 call and reused. BMW first-call
  fill is the failure point. Next: arm watchpoints at garage
  phase (before first 44b330) and log first-write PCs per
  entry; compare stock vs BMW first-fill call stack.
- **SLOT index mismatch (pilots 421–431):** watchpoints were
  only on float fields (+0xb60); correct ptr fields are
  +0xc60+i*0x128. Stock fills all 4 at VehGraphics Init
  stores (`0x57d2a9` LFTIRE, `0x57d2dd` RFTIRE, `0x57d30d`
  LRTIRE, `0x57d345` RRTIRE via lookup `0x5d5960`); BMW:
  wheel1–3 fill, **wheel0 (LFTIRE) store never hits**.
  Deeper: session-pass VehGraphics Init crashes in flag
  setter `0x5d5390` (via `0x57d232`, ecx=0) because its
  `SLOT%03d` lookup (index from veh+0x57cc) returns null:
  pass#1 (garage) veh=0x93eda0 idx=104 → SLOT104 found;
  pass#2 (session) veh=slot0 idx=0 → SLOT000 NOT found.
  Generator expands `<ID>` with index arg `[esp+0xa34]`
  at `0x578ab3` (%03d) — scene likely contains SLOT104
  while Init asks SLOT000. veh+0x57cc has no direct stores
  (struct-copy field; all disasm refs are reads in 41xxxx
  session-mgmt code). Sandbox .cas wheel MeshFiles also
  fixed to BMW MAS files + untokenized (backup
  `/tmp/cas_wheel_backup.cas`); crash moved from
  `0x5d0f43` to `0x5d53e1` but persists. Next: trace
  veh+0x57cc assignment for slot0 (watchpoint armed at
  process start <10s, or BP at generator ID arg
  `0x578ab3` printing [esp+0xa34] per pass) and align
  generator index with Init lookup index.
- **Generator/lookup traces (pilots 432–436):** GENID at
  `0x578ab3`: mostly arg=0 hits, one arg=104 (garage SLOT
  generation). Runtime-patching slot0 veh+0x57cc:=104 before
  session lookup does NOT fix crash (same pc `0x5d53e1`) —
  session scene registry contains neither SLOT000 nor
  SLOT104 for BMW (session generation creates no SLOT
  instance at all, unlike garage pass). Stock session
  lookup SLOT000 succeeds. Next: trace session-pass
  generation (vehgen rewrite for slot0: .cas open path,
  token mode, SLOT Instance= line handling) vs stock;
  candidates: session uses `_2DW.cas` fallback path that
  fails for BMW (no 2DW file), or generation mode drops
  SLOT block MeshFiles (BODY untokenized already) / Actor
  attribute handling differs.
- **Wheel material texture corruption (pilots 437–439):**
  trace log: `Error loading global material
  BMW_320SI_WHEEL_STYLE1` repeated ×15+ during BMW load.
  GMT texture field bytes: `BMW_320si_WHEEL_STYLE1\0` +
  `2.DDS` (embedded NUL truncates name to no-extension
  `...STYLE1`); intended name likely
  `BMW_320si_WHEEL_STYLE12.DDS`, which is also absent from
  MAS (only STYLE100–105 DDS for cars 00016/17/60; no
  00001 wheel DDS at all). Session-pass lookups all null
  even with untokenized BMW wheel refs (pass#2 in
  pilot429/433) — instance creation aborted by material
  load failure. Sandbox .cas wheel refs already fixed to
  BMW MAS GMTs (untokenized); remaining blocker is the
  wheel GMT material/texture data itself. Next: compare
  source GTL wheel GMT texture names + MAS contents,
  fix converter texture rename (embedded-NUL bug +
  missing 00001 wheel DDS), rebuild sandbox MAS GMTs.
- **Source wheel data check (pilot440):** Race07 source at
  `Race07Complete/GameData/Teams/BMW 320si 2008/`: `.cas`
  is encrypted/binary (1544 B, not text); car 00001 subdir
  has NO wheel DDS (only BODY/PLATE/WINDOWS) — same gap as
  sandbox MAS (wheel DDS only for 00016/17/60). Shared
  wheel GMTs/DDS live loose in `WTCC_2007/BMW 320si Teams/`
  (via .cas SearchPath `<VEHDIR>WTCC_2007\...`, absent in
  sandbox GTR2 install): loose `BMW_320si_WHEEL_RF_A.gmt`
  is 5208 B non-ISI-crypt format (not skip=4 decryptable).
  Sandbox MAS wheel GMTs (STYLE1) presumably came from
  converter corpus resolution renaming those loose files.
  Embedded-NUL texture name (`STYLE1\0`+`2.DDS`) may be
  faithful to source GMT encoding (name stored as base +
  separate extension field?) rather than converter damage —
  GTR2 material loader reading it as truncated name is the
  failure. Next: inspect source wheel GMT material record
  layout (old-layout parse via gmt_semantic) to see intended
  texture string; fix sandbox GMT texture bytes to
  `BMW_320si_WHEEL_STYLE12.DDS` (or valid MAS member) and
  add a wheel DDS for 00001 (copy 00016 STYLE100 DDS as
  00001_..._STYLE12.DDS?) then retest pristine DRIVE.
- **Wheel texture lookup trace (pilots 441–450):** sandbox
  fixes applied: alias DDS members added (STYLE1.DDS,
  STYLE12.DDS, STYLE100.DDS; `_R.DDS` pre-existing) and
  FRESNEL→ADDGRAYSCALEREFLECT shader rename in 17 wheel
  GMTs (MAS md5 `c92a1828…`→`268df773…`→`f8d39d52…` with
  aliases). Material still fails: finalize `0x5e64e0`
  returns -1 for BMW_320SI_WHEEL_STYLE1 at texture-entry
  idx=2 (entries: STYLE1×3, _R, EMAP; stage54=6,
  stage04=3, stage60=1) via `0x5de430` default path.
  Texture name construction (`0x5dea2d`): basename +
  `%.2d` counter + ".DDS" → `...STYLE100.DDS` (stock
  TEXENT confirms same construction, TEXRET eax=0 for
  arg2=3 is the *success* path at `0x5de7f0` je);
  failure is in subsequent sub-entry load loop
  (`0x5dda60` calls at `0x5deacd`/`0x5deb0b`, -1 return
  sites `0x5de719`/`0x5dea0b` — FAILA0B hits with popped
  esi=0 in BMW run). Stock succeeds with identical
  encoding (`STYLE5\0`+`2.TGA` → STYLE500.DDS in MAS).
  Next: trace `0x5dda60` args/return per sub-entry for
  stock vs BMW (constructed filenames + registry/MAS
  search path); check MAS texture index rebuild after
  `mas_tool add` (runtime index may be cached elsewhere).
- **Wheel material finalize trace (pilots 441–445):** sandbox
  fixes applied: alias DDS members added
  (`BMW_320si_WHEEL_STYLE1.DDS`, `..._STYLE12.DDS`;
  `_R.DDS` already present; MAS md5 `c92a1828…`, backups
  `/tmp/bmw_gtr_preallnorm.gtr`, `/tmp/bmw_gtr_prefresnel.gtr`)
  and wheel-GMT stage2 shader renamed in-place
  `L2CMAPSPECMAPFRESNELT0`→`...ADDGRAYSCALEREFLECTT0`
  (17 GMTs). Material still fails: finalize `0x5e64e0`
  returns -1 immediately for BMW_320SI_WHEEL_STYLE1 at
  stage idx=2 via `0x5de430` default path — stage54=6
  (not 7), stage04=3, stage60=1; at `0x5de7e5` texture
  lookup `0x5e6860` by basename (name field truncated at
  embedded NUL, extension stripped in copy loop
  `0x5de7b2`) returns nonzero → fail at `0x5debbd` unless
  stage flag 0x100 set. Stock wheel GMT has identical
  encoding (`STYLE5\0`+`2.TGA`) and passes — registry
  lookup is by basename in a texture registry populated
  elsewhere (likely MAS texture index at startup; BMW
  MAS index may lack unprefixed STYLE1 entries despite
  added members, or lookup is case/format sensitive).
  Next: trace `0x5e6860` args/return for stock vs BMW
  (name buffer content + registry object), and check
  MAS index rebuild (mas_tool add may not update finder
  texture index used at runtime).
- **44b330 branch-field trace (pilots 404–406):** at `0x44b611`
  (.hdc-struct edi=[ebp+8]): BMW edi_bc4=0, edi_c04=0, edi_144=0
  vs stock 1/1/2 (ints; bc4/c04 stored together at `0x4352d0`
  gated by flag bl, eax=0 path). arg2 fields: b602=1 both,
  d608=0 both, **d610: BMW 1.58 vs stock 0** (arg2+0x610 double;
  writer near `0x597a23` lea in .eng/.hdc parse region).
  Getters 56a030/569e60 return identical objects both cars, so
  fill divergence is downstream of these branch fields.
  Next: map edi+0xbc4/+0xc04/+0x144 and arg2+0x610 to .hdc keys
  (595fe0 key→offset table is large; locate via stores at
  `0x4352d0` bl-gate caller and `0x597a23` lea context), compare
  converted .hdc values for those keys vs stock.
- **Material-name rename (negative):** WC_TEAM_BODY→WC_TEAM_BODY1_PL in
  BODY_A/B (with loose textures + stage patches) — preview still fragments
  only. Site10 nulls after loose files: only `Andy Priaulx_body.bmp` remains
  (space-in-name lookup path `...\1\Andy Priaulx_body.bmp`); 00001_..._body.bmp
  and DRIVER_BODY.TGA resolved by loose copies. BODY draw failure is beyond
  texture registration (template-id combo incl. texture names, or mesh
  draw-culling runtime path). `.gtr` restored to stage-patched (0c94cfcc).
- **GMT record-magic bit29 test (negative):** converted mesh records carry
  raw[1]=0x20004011 (converter hardcode at gmt_layout.py:166) vs stock
  0x4011. Clearing bit29 in all 75 converted MAS GMTs (verified readback
  0x4011; header flags left 0x20) — DRIVE still black/SafetyCar, GRID preview
  unchanged. Converter vertex layout (count lead + 32B verts, rec[4]=vo+4)
  vs stock (rec[4]=vo) remains the open dispatch question; offline vertex
  bounds/normals are sane under our parser's reading.
- **Combined flags test (negative):** header flags 0x04000000 *and* record
  bit29 cleared together (verified readback) — still black/SafetyCar.
  `.gtr` restored original (ef7c98ca). Stock on pilot260 binds (Ferrari
  telemetry, rpm live) but pos NaN/black — present failure on patched exes
  is general (solver-exit family), BMW binding failure is additional.
- **Creation/registration traces identical stock-vs-BMW:** VehGraphics::Init
  called for player with generated `vehgen.scn2` (esi=player, mode=1);
  generation succeeds (scene references BMW GMTs, no material/bad_alloc
  errors; serializer counts [edi+0x4c] sane 2–7 at 0x5e7671; registration
  returns at 0x5e67f0 callers identical pattern). GMT layouts structurally
  identical (rec[4]→verts, rec[6]→UV block, stride 32, sane bounds/normals)
  — vertex-layout dispatch not obviously divergent. GRID preview black for
  BMW vs rendered for stock remains the earliest visible divergence;
  binding failure is between scene generation and slot binding, or in
  preview/session rendering of generated meshes (materials/lighting).
- **State left:** pilot259 installed, PLR=BMW p230, originals restored,
  cleaned. **Next:** (a) preview-scene diff: capture vehgen.scn for stock
  vs BMW at menu generation and diff instance/material registration;
  (b) BP at VehGraphics::Init (0x57cfa0) return-code checks in caller
  0x547c20 region for BMW vs stock (scene load failure point);
  (c) long-session crash capture on pilot259.
- **Next (narrowed):** (a) mega-function entry (~0x43f000 prologue) inputs:
  dump driver-object fields feeding arg temps at first 0x440860 call in
  *stock* vs BMW (same esi=946868 object, offsets beyond 0x800 not yet dumped);
  (b) .sp BAR geometry audit (zero/singular BARs → solver iter2 1/0);
  (c) long-session crash capture on pilot259 (catchpoint + force combined).
- **Pilot260–262 (locals-init experiments, negative):** [esp+0x2d0] is written
  only at 0x446df5 (conditional block BMW/stock paths skip in current env) —
  uninitialized-local read is the Dec-05 drift source. Conditional init to 1.0
  at loop head 0x4470b0 (pilot260) changes iteration (L48 oscillates
  0.00125/0.0025, L2d0 measured -2.4e-06) but frame still black on BMW and
  stock. Init-only (pilot261, no exit patch) still hangs solver on stock.
  Init+exit-patch (pilot262) loads but crashes stock transition (early exit
  leaves NaN fields → getter chain). Conclusion: solver must *complete* with
  finite outputs; early exit + downstream zeroing ≠ completion. Extended
  phys dump (0x800–0x2000) shows NaN clusters per corner (rel +0x1e8/+0x2a8/
  +0x308… solver outputs) in BMW; stock shows same transient pattern.
- **State left:** exe=pilot259-combo11 (dc41bb69), PLR=BMW p230, .cas/.gtr
  originals, no game running, dumps/spt cleaned. Backups pilot260/261/262 too.
- **Next:** (a) find why conditional block at 0x446df3 (writes [esp+0x2d0/0x2d8]
  from [esi+0x21e8] etc) is skipped — branch condition inputs at 0x446d00s;
  correct init values may be computed there, not constants; (b) mega-function
  entry inputs beyond 0x800 (dumped: NaN clusters above — map to .sp BAR
  geometry lengths, audit zero-length BARs offline); (c) long-session crash
  capture on pilot259.
- **Creation trace (pilot292/293):** VehGraphics::Init called from 0x547c5a
  with generated scene `vehgen.scn2` for player (esi=0x93eda0, mode=1) —
  generation succeeds (scene references BMW GMTs, SEARCHPATHs incl.
  `BMW 320SI 2008\1\..\`), no material/bad_alloc errors in trace, serializer
  count field [edi+0x4c] never >0x100000 at 0x5e7671 during load. GRID preview
  still black → scene meshes degenerate/invisible in-session (vertex-layout
  dispatch by GMT flags 0x20 vs stock 0x04000000 tested: MAS update verified
  applied, still black — flags alone insufficient; converter vertex layout
  vs engine expectation is the open format question, cf. Addenda in
  format-findings on serializer count/layout dispatch for rim GMTs).
- **State left:** exe=pilot259 (dc41bb69), .gtr restored original (ef7c98ca),
  PLR=BMW p230, no game running, dumps/spt cleaned.
- **.sp BAR audit (negative):** all 20 BAR lengths sane in both files
  (BMW min 0.262 m, stock min 0.207 m; no zero/tiny links) — singularity, if
  any, is angular (arm configuration), not length. Angular audit also
  negative: min sin(angle) BMW 0.078 vs stock 0.057 (BMW *less* singular).
- **Solver-exit outputs identical stock-vs-BMW (pilot243, BP @0x4477be):**
  fields [esi+0x728/0xc28/0x23b8/0x21d0] are 0-or-NaN at exit in *both* cars;
  corner inputs finite in both. Yet stock binds (Ferrari telemetry + live rpm
  on pilot260) and BMW retains SafetyCar template (no BMW slot, rpm 0 forced).
  Divergence is downstream of solver: vehicle creation/binding (VehGraphics
  only ever inits SafetyCar; no BMW graphics init at load). Pilot261
  (init-only) still hangs solver on stock; pilot262 (init+exit) crashes stock
  transition like pilot243. Conditional block at 0x446df3 *does* run (cl=1,
  0x446c17) — locals written there are computed values (0/tiny/NaN by car).
- **State left:** exe=pilot259-combo11 (dc41bb69), PLR=BMW p230, originals
  restored, no game running, dumps/spt cleaned.
- **Next:** (a) vehicle-creation abort point: trace creation return codes
  after driver creation (Game::Init/DynMan::Restart region) for BMW vs stock
  — find the check that rejects BMW (engine .eng parse? physics body
  validation?); (b) .eng format compare (converted 2008_BMW_320si.eng vs
  stock M3GTR.eng headers); (c) mega-function entry inputs beyond 0x800
  (dumped: per-corner NaN clusters — solver outputs, both cars transient).
- **SHOWROOM preview renders fragments (new):** CAR→SHOWROOM tab (canvas
  481,120 long-press) shows BMW preview: roof panel (A. Priaulx), driver/seat
  (INTERIOR), taillights — but BODY main meshes + wheels missing. Some
  converted GMTs render (INTERIOR flags 0x20 same as BODY) — BODY_A/B/C mesh
  registration/draw is the failure (material template-id path 0x5e53c0 per
  format-findings Addenda, or LOD/material rejection). .eng formats identical
  text structure (RPMTorque) — not the abort cause.
- **Next:** BP at template-id getter 0x5e53c0 during SHOWROOM generation
  (BMW vs stock returns per material); BODY mesh material/stage combo diff
  vs stock CHASSIS (WC_TEAM_BODY vs WC_TEAM_BODY1_PL stage sigs).
- **Registration/instancing traces (pilots 314–316):** at 0x5e67f0 during
  SHOWROOM, materials register in order WINDOW×18, DRIVER_BODY, HANSDEVICE,
  MATERIAL #38, HELMET, VISOR — WC_TEAM_BODY never reaches registration
  (generation skips/fails BODY GMTs earlier; serializer 0x5e7671 never
  called in preview path). Instancing loop 0x616134 runs per material
  (esi0=0x20084011 flags word from converted records vs stock 0x4011-family).
  Site10 texture nulls after loose files: only `Andy Priaulx_body.bmp`
  (space-in-name path) — BODY draw failure is upstream of texture lookup
  (GMT load/instance creation for BODY_A/B/C), not registration returns.
- **State left:** pilot259 installed, .gtr stage-patched (0c94cfcc), loose
  tex copies kept, PLR=BMW p230, cleaned. **Next:** BP at instancing
  0x616134 with material-name correlation (esi4 string) to find which
  instance's BODY creation fails/skips; GMT loader entry for BODY_A
  (file-open/read path) vs WINDOWS_A (works).
- **Texture registration (partial fix, pilot309-312):** site10 template
  lookups resolve by *loose file path* `...\<car dir>\<texname>` (edx shows
  full path; normalization is uppercase-only at 0x63db7c). Converted lookup
  names (`Andy Priaulx_body.bmp`, `00001_BMW_320si_body.bmp`,
  `DRIVER_BODY.TGA`) don't match MAS members (`*_D.DDS`). Placing loose
  copies in `1/` + team root fixed DRIVER_BODY.TGA (driver now textured in
  preview) and 00001_..._body.bmp; `Andy Priaulx_body.bmp` (space in name)
  still nulls. BODY shell still missing in preview even with loose textures
  + stock stage combo patched (mat0 L0CMAPT0(3,1)/L1DIFFUSET0(4,3)/
  L2CMAPSPECMAPADDGRAYSCALEREFLECTT0) — registration beyond texture names
  (combo signature incl. texture names) still misses. Converter fix:
  preserve source texture filenames (don't rename to _D.DDS) and emit stock
  GTR2 stage combos for BODY materials.
- **State left:** exe=pilot259, .gtr = originals + stage patches (0c94cfcc),
  loose tex copies in 1/ + root kept, PLR=BMW p230, cleaned.
- **Template-id entry trace (pilot303):** 0x5e53c0 args are ints/structs (not
  material-name strings); return-site BPs (0x5dd313…/0x5e6504) with eax
  discrimination still needed during SHOWROOM generation. Serializer counts
  and registration returns at load are identical stock-vs-BMW (pilots 293/301).
- **Stage-combo patch (negative):** site10 template lookups return null for
  `Andy Priaulx_body.bmp`, `00001_BMW_320si_body.bmp`, `DRIVER_BODY.TGA`
  (stock returns id 7). Adding the two .bmp MAS members fixed helmet texture
  only. Patching BODY_A/B mat0 stages to stock combo
  (L0CMAPT0(3,1)/L1DIFFUSET0(4,3)/L2CMAPSPECMAPADDGRAYSCALEREFLECTT0) —
  SHOWROOM still fragments only (roof/driver/lights; BODY shell + wheels
  missing). `.gtr` restored original (ef7c98ca). Remaining: BODY mesh
  draw-culling/material-template path at runtime (0x5e53c0 return sites
  during SHOWROOM with eax discrimination), converter stream layout for
  large meshes.
