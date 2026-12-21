# GTR2 in-game acceptance plan (historical planning log; current setup in quickstart)

> **2026-12-18 status pointer (updated):** the current working runtime is the
> standalone **Wine 11.22 modern-WoW64 + Vulkan + DXVK v3.2** path in
> **`docs/gtr2-wine-runtime-quickstart.md`**, not the old UMU-Proton/steamrt4/
> 11.21 configurations described in the chronological sections below. Current
> acceptance state (see `docs/current-mission.md` and the archive): standalone
> 15/15 probes, stock E1 full-lap PASS, converted-car/stock-track E4 PASS (1/<=2),
> E5 Velopark converted attempt 4/4 FAIL, FT-R2 Formula Truck 2/<=2 spent 0
> remaining with post-load crash blocker (2026-12-18 paused/open); converted
> playability is not generally proven. GTR2Config standalone probe verified
> dialog render only (save/cancel old 11.21/no-hardware notes are historical).
> Use `python3 tools/gtr2_wine_env.py --check` for read-only environment checks.
> The experiment list/status entries below are retained as historical planning
> records; old exe patches, `VK_ICD_FILENAMES`/`LD_LIBRARY_PATH`/PV FSRO env,
> and old no-hardware GTR2Config behavior are not current requirements.

**Historical goal:** verifiable GTR2 GPU in-game acceptance on this host (NVIDIA GTX 1060, historical driver 580.196.07, Xvfb, UMU/Proton/DXVK32; record current driver dynamically). **No acceptance claim** without evidence: track load, car load, short driving session; growing `GTR2_d3d9.log` (>13KB during load), `xwininfo`, screenshots/frame capture, process/log status.

**Baseline:** DXVK smoke verified (UMU-Proton-11.0-2e, DXVK v2.7.1 x86, GTX 1060, 800x600 D3D9 swapchain, GTR2 1280x1024 IsViewable). Blocker: silent exit/black screen on session-loading transitions; DXVK log stays ~13KB; no seh/page-fault/dump; `d3dx filter 0x4` warnings.

## Experiments (priority order)

1. **DXVK v3.2 x32 game-dir DLL** (gtr2.1 delta). Verify pinned `dxvk-3.2` x32 `d3d9.dll` (SHA-256 per gtr2.1 SETUP), place as `d3d9.dll` next to `GTR2.exe` in fresh sandbox, `WINEDLLOVERRIDES=d3d9=n;mscoree=d;mshtml=d`, keep 32-bit NVIDIA ICD/LD_LIBRARY_PATH/PV FSRO env. Smoke, then deterministic session load.
2. **Clean GE-Proton11-15 prefix**. Fresh prefix, GE-Proton11-15, same 32-bit ICD/DXVK v3.2 env; smoke then session load.
3. **Crash-cause capture** on any failure. `PROTON_LOG=1`, `WINEDEBUG=+seh,+err,+warn` (bounded), inspect steam log, dmesg, prefix dumps, UserData/LOG/trace. Escalate to `+module,+loaddll` or `winedbg --gdb` only if needed.
4. **Deterministic session-load path**. Fix same-session keyd bat; or persistent Win32 input daemon; calibrated pixel/template click; PLR/profile minimal steps; replay via in-game REPLAYS menu. Capture checkpoint screenshots.
5. **Plain Wine 11.21+DXVK32 controlled comparison**. Clean Wine prefix, explicit DXVK v3.2 d3d9.dll native override, same 32-bit NVIDIA ICD env; debug capture if silent exit.

## Evidence bundle per run (${TMPDIR:-/tmp}/gtr2-evidence/<ts>/)
`env.txt`, `GTR2_d3d9.log`+size timeline, `xwininfo.txt`, screenshots, steam/proton/wine logs, `process.txt`, `notes.md` with smoke/track/car/driving pass-fail.

## Rules
Isolated scratch sandbox; read-only GTR2 source; Xvfb; `WINEDEBUG=-all` normal; bounded timeouts; `wineserver -k` between tests; no `csmt=0`; no game data in repo; no git push.

## 2026-12-03 status (historical; superseded)

- **Env:** UMU-Proton-11.0-2e-x86_64 + steamrt4, DXVK v3.2 x32 `d3d9.dll` (native), NVIDIA 580.196.07 32-bit libs, i686 Vulkan ICD, `PV_FS_RO=/sb4tbusb`, Xvfb `:79`, `WINEDLLOVERRIDES=d3d9=n;mscoree=b;mshtml=d`.
- **Progress:** `+skipoptions` path restored (VA `0x4f33c8` jne `0x4f34a0`; `DAT_002ea58c` default 1 => Options_Setup returns 0, Game::Setup proceeds). Trace reaches full race loading: Game/Init/Restart, SafetyCar+Lister CAS, VidMan/Render/OnScreen/CamMan restart, hangs/spins at `PlayerFile::Restart` (98% CPU, EIP progressing, DXVK log init-only 14707 B, no new minidump).
- **Sandbox diagnostic patches (not root cause):** Sector penalty skip `0x56acd9`, `M_PenaltyEntry_GetPenaltyDriverIndex` ret0 `0x432070`, CameraMan null-null guard `0x410e8a`, Animation2 null-this `ret 4` at `0x576510`/`0x576550`. Original `GTR2.exe.bak` kept.
- **Blocker:** no track render/load, no car-in-world, no driving session. Need to get past `PlayerFile::Restart` hang and confirm DXVK log growth/rendering.

## 2026-12-05 status (supersedes 2026-12-03)

- **Env:** UMU-Proton-11.0-2e + steamrt4, DXVK v3.2 x32, native d3dx9 overrides, NVIDIA 580.196.07 32-bit libs, Xvfb :79 (historical recipe: `docs/gtr2-runtime-setup.md`; canonical current recipe: `docs/gtr2-wine-runtime-quickstart.md`).
- **PlayerFile::Restart "hang" resolved:** trace stopping there is the idle monitor waiting for input. Pressing DRIVE crashed at `0x548FB1` (null DirectSound endpoint — no usable ALSA device in-container); fixed via prefix registry `winealsa.drv ALSAOutputDevices="null"`.
- **Verified:** menus, GTR2Config, monitor, cockpit entry, and `gtr2_drive_linux.py` end-to-end drives (garage exit → pit lane → merge → complete lap → pit-in bonus → Return to Garage) on stock Anderstorp GP content. Driver exits the game gracefully via menus by default.
- **Next:** converted-content client acceptance (pilot: converted NTHockenheim, already proven on the dedicated server), then a converted car.

## 2026-12-06 status (Phase 1 pilot achieved)

- **Root cause of converted-track client failure:** `mas_tool` wrote 0 in the MAS type-0 directory file-type field (and discarded it on read). The client aborts at the first GMT with `Wrong GMT version (...) for file SKYBOXI.GMT`; A/B patching the field to 17 on a recreated stock archive loads (see `docs/format-findings.md` §14).
- **Fix:** type-0/3 read/write now preserve the field (`Entry.type`), fresh entries infer GMT=17/BMP=18/TGA=20/DDS=55. Regression tests in `tests/test_mas_tool.py`; normal tier 410 tests, 0 failures (649 s — over the 300 s budget, driven by pre-existing corpus-walk modules).
- **Verified (load/render; lap claim qualified 2026-12-18):** reconverted GTL NTHockenheim (`${TMPDIR:-/tmp}/gtl_pilot_fix2`, stock Ferrari 360; scratch now absent) loaded in the client with no CUBE error and cockpit rendered converted pit building/skybox (`pilot_fix_monitor.png`, `pilot_fix_cockpit.png`). **The earlier claim that `drive_pilotfix1.log` records `LAP COMPLETE 0->1` at t=238.2 s is unverified/contradicted by the archived evidence:** the archived log ends at t=237.39 s in `main` phase with **no explicit `LAP COMPLETE` line**; do not cite it as a verified converted-track lap. Separate verified stock records are `drive_v3_1.log` (stock Anderstorp, `LAP COMPLETE 0->1` t=276.9 s) and `drive_bonus2.log` (`1->2` t=273.5 s); current-standalone-Wine stock E1 control PASS is `../gtr2-project-archive/runtime-evidence/playability-e1-stock-full-lap-20261218/` (t=273.5 s).
- **Next:** Phase 2 — converted Race07 car selected and driven in the client (physics checked against the converted `.hdc`); then breadth across families and the Phase 3 format gaps.

## 2026-12-06 status (Phase 2 partial: car graphics load, physics crashes)

- **Done:** reconverted Race07 BMW 320si 2008 (`race07_whole_game.py --kind car --only 320si`, `${TMPDIR:-/tmp}/race07_pilot_fix1`) installed in the sandbox; after supplying shared driver/gear/tire assets and bypassing rejected material instances in the sandbox `.cas` (tires, lights, helmet, steering wheel), the car passes `tmpvehicle.scn` and showroom `vehgen` generation with no CUBE errors (evidence: `pilot2s_monitor.png` sequence in `${TMPDIR:-/tmp}/gtr2_acceptance`).
- **Blocker:** physics setup crashes after `hdvehicle.cp 3509: Vehicle has zero or negative inertia in at least one direction` (`0xc0000005` at `0x4432b6`); persists with a stock tire brand swapped in, so converted `.hdc` mass/inertia data is at fault. A sandbox-only exe null-guard (`0x5d50c0`) was needed even to reach inertia validation.
- **Converter fixes implemented** (`race07_vehicle_to_gtr2.py`, tests in `tests/test_race07_vehicle_pipeline.py`): shared `.tyr`/`.grb` emission at GTR2 locations, GMT material-texture resolution into the archive (23 resolved, 0 unresolved on the pilot car), `.car` Driver/PitGroup/Engine fixes, `.hdc` per-axle tire settings, cas shadow texture, stage-name fix. Reconversion verified (`${TMPDIR:-/tmp}/race07_pilot_fix3`).
- **Remaining blockers:** texture-record params (6,6)→(3,3) normalization fixed rim-material loading in the converter, but tire-instance GMTs then throw a C++ exception during graphics setup (isolated to rim GMTs), and the `.hdc` inertia crash persists. Both are Phase 3 converter-fidelity research (race_gmt material records, Race07 physics conversion), not sandbox workarounds. See §15 for tested/rejected hypotheses.
- **Next:** Phase 3 material/physics fidelity work, then retry the converted-car drive.

## 2026-12-06 status (Phase 2: DRIVE guard chain; vehgen context narrowed)

- **Inventory diffs (offline):** `.sp`/`.car` key sets identical to stock M3 GTR. `.hdc` gaps: `SpringMult` present only as a Race07 comment in all corners, missing `AllowNoAntiSway`/`RearAntiSwayRate` and diffuser `Rake/Limits/Stall` keys — sandbox `.hdc` patched (uncommented `SpringMult=0.94`, stock-neutral values); converter port pending. `GEAR6SETTING` absence is correct (`ForwardGears=5`). Details: `docs/format-findings.md` §15 Addendum 12.
- **Vehgen rejection narrowed:** sequential material parse resyncs all records (RPMLIGHT stride-desync suspect refuted); passing `WC_TEAM_BODY` and failing `HUBS_SPINDLES` headers are word-identical. Sandbox A/B exonerations (header transplant, gate=1 rebuild, mesh bit29, GMT flags, texture-member additions) recorded in §15 Addendum 10 and `docs/negative-results-index.md` §9. Remaining suspect: instancing template fetch context (`0x61615c`/`0x5fa040`) and the GMT include-lib path (`0x5e7f60`) — §15 Addendum 11.
- **DRIVE transition:** with bypassed `.cas` + patched `.hdc`, monitor loads reliably; DRIVE crashes sequential null/garbage derefs, each sandbox-exe guard moving the fault forward (`0x51d61d`, `0x5a0600`, `0x405610`/`0x591055`, `0x42a55d`, sub-object `+0x110/+0x114` consumers `0x58a460`/`0x5359e6`/`0x58a7bd`/`0x55b705`, `0x5097f3`, `0x450281`/`0x450424`/`0x45045c`). Latest: pilot55 reached monitor, crashed at `0x55b711` with garbage `esi` despite intact guard (rel8 entry suspect; dump deleted after regs-only scan — next run preserve full dump). Still no cockpit/telemetry for the converted car. Guard inventory + pilot pitfalls: `docs/gtr2-runtime-setup.md`.
- **Update (pilots 56–65):** shared-tail bypasses found (`0x58a783` `jle` → `0x58a7cd`; site guards at common tails `0x55b711`/`0x58a7cd`/`0x45046d` added); inner `+0x110` list walk at `0x4021a4` cycles on the `0x402c90` object — capped via global counter (`0x6fbff0`, init `0x402196`), after a stack-counter attempt crashed at `EIP=0x1` (counter slot was the return address). Monitor load now passes the walk, then spins ~99% CPU in the `0x440xxx` setup function calling `0x43cb90` (no dump, trace frozen). Cave space exhausted; later guards reuse slots in place. Also noted: `0x585c10` returns cached `[vehicle+0x4444]`, which the `0x591055` substitution poisons with a vec pointer — replace with a zeroed scratch object (open). Details: §15 Addenda 13–14.
- **Next:** find the `0x440xxx` loop count source and cap/guard it the same way; then continue toward cockpit entry + telemetry validation. Preserve full dumps (Memory64 stack scan) on every crash.
- **Update (pilots 66–85):** spin traced to the `0x62c2xx` accumulation loop (garbage `ecx` object): head/tail counts capped in place (`0x62c198`, `0x62c260` — tail back-edge skips the head check), index clamped (`0x62c221`), value/store guarded (`0x62c22a` VAL, `0x62c25d` VirtualQuery probe; `edx`-clobber and MBI/counter collision at `0x6fbff0` noted). VAL v3: nonzero, `>=0x10000`, `<0x20000000`. Monitor loads; DRIVE spins ~99% CPU across `0x62xxxx`/`0x43xxxx` setup math (no dump, trace frozen) — suspect outer loops over garbage counts. Details: §15 Addenda 14–15.
- **Next:** gdb-breakpoint the `0x62c260` tail / `0x43cb90` callers to find the outer count source; cap it; then cockpit entry + telemetry validation.
- **Update (pilots 86–88):** breakpoint sampling confirmed `0x43cb90` is not the hot loop (1 hit/14 s; EIP roams `0x43xxxx`/`0x62xxxx`/`0x402xxx` setup math). Root fix landed: cache store at `0x591061` now stores a zeroed scratch object (`0x6fc400`) instead of the substituted vec pointer that poisoned `[vehicle+0x4444]` consumers — verified live. Also found/fixed a logic bug in the `0x58a460` cave (missing lower-bound check; rewritten via VAL calls). Monitor loads; DRIVE still spins in setup math (outer garbage counts). Details: §15 Addenda 15–16.
- **Next:** breakpoint-sample the roaming setup loops (return-address histograms at helper entries) to find the remaining outer count(s); cap in place; then cockpit + telemetry.
- **Update (pilots 89–143):** Setup440 corner objects are quiet-NaN-filled because bypassed instances never register transforms. Stock wheel/spindle/steering GMTs with *complete* texture sets (full WHEELS+STEX members copied in) register cleanly in vehgen (pilots 131–134); DEBRIS5–8 also register, DEBRIS0–4/BACKFIRE do not (non-GTR2 texture-record sig). Repaired a self-inflicted cave clobber (pilot123 template cave overwrote the `0x62c259` probe cave) and upgraded VAL to v4 (VirtualQuery Protect writable check). With tires/spindles/steering/hood/bumper/mirrors active, monitor load now crashes in the DynMan manager loop (object #11, corrupted `ebp`) instead of spinning at DRIVE. Still no cockpit/telemetry. Details: §15 Addenda 16–24.
- **Next:** trace why manager-object arrays (`[obj+0x22c/+0x244]`) stay garbage for converted instances (watchpoint a NaN/garbage dword during DynMan::Restart), or complete instance registration (lights/backfire texture-record rebuild in the converter); then cockpit + telemetry.
- **Update (pilots 144–161):** watchpoint/breakpoint localization: manager `0x947e04` count=11; `ebp` corruption occurs during object idx1 inside `0x62e7d0`→`0x62c060` loop stores whose destinations come from unpopulated parent arrays (`[obj+0x22c]` entries garbage). Fixed VAL-v4 `ecx`-clobber regression in cave `0x5dcf8d` and added stack-range destination rejection at site `0x62c259`; single-store skips are insufficient (multiple garbage-destination stores in the tree). Still no cockpit/telemetry. Details: §15 Addendum 25.
- **Next:** trace population of `[manager+0x22c]` transform arrays during registration (stock vs converted diff of array entries at `0x62e835` hits), fix the registration gap at source; then cockpit + telemetry.
- **Update (pilots 162–168, PAUSED):** stock-vs-converted dumps at `0x62e835`: manager counts/fields and parent arrays identical; difference confined to `arr244` element tails `+0x38..+0x57` (converted `+Inf`/NaN vs stock floats). Sandbox `.hdc` zero-value suspects (anti-sway, wing ranges/settings, radiator/brake ducts, RWPeakYaw) patched to stock values — still crashes at `0x458085`, Restart 0. Sandbox state at pause: exe = VAL v4 + cave fixes (md5 `64a778114ac5032f…`, backup `GTR2.exe.bak-20261206-pilot161pre` = pre-skip-store), PLR = converted BMW/Hockenheim NT (backup `Shovas.PLR.bak-20261206-pilot162conv`), `.hdc` patched (backup `/tmp/bmw_hdc_pre167.hdc`), `.cas` = stock tires/spindles/steering + DEBRIS5–8 on, DEBRIS0–4/BACKFIRE/MOTEC/FPDRIVER off. Details: §15 Addendum 26.
- **Resume:** trace writer of `arr244` elem tail fields during registration (`0x62e700` chain) stock-vs-converted; Inf at `+0x38` implies a computed zero divisor not in `.hdc` key diffs. Then cockpit + telemetry. Phase 3 untouched.

## Superseded — 2026-12-10 update (Phase 2 complete; see `docs/status-handoff.md`)

The "PAUSED … still no cockpit/telemetry" framing above (pilots 162–168) is
stale: the converted BMW 320si 2008 now loads, enters sessions, exits pits and
completes full laps in the pristine GTR2 client (Anderstorp and GP
Hockenheim), and completes the `--bonus` pit-in round-trip; a second car
(Volvo Amazon) and a second track (Curitiba) are also verified. Remaining
open items are itemised in `docs/current-mission.md` (Brno `FLAG_TOT`/
`FootController` race, sky whiteout, pit-box wedge; Cadillac manual
engagement; track texture resolver gaps). Do not treat the Phase 2 pilot
notes as the current state.
