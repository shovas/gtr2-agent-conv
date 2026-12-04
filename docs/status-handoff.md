# Session handoff — 2026-12-02

Snapshot for clean-context resumption. Authoritative verified state: `knowledge/SUMMARY.md`; history: `CHANGES.md`, `knowledge/CHANGELOG.md`, `docs/open-issues-research.md`.

## Repository state

- Branch `master` at `31c8db9` (54 commits ahead of `origin/master`, **not pushed**; push only on explicit prompt). `pre_push_check.py` PASS on recent commits.
- Tests green on the nested-layout host: quick **222 tests, 0 failures, 0 errors, 3 skipped** (360.1 s, over 60 s budget under host load); normal **376 tests, 0 failures, 0 errors, 5 skipped** (600.7 s vs 300 s target — competing host CPU load). An earlier normal run exposed two glob-order-sensitive test failures (`test_gtl_to_gtr2`, `test_race07`), fixed and re-verified.
- TMPDIR cleanup completed earlier (2026-12-01): 933 old items staged to `$HOME/tmp/cleanup-20261201-Y3Um.deleteme` (no deletions; user to review/delete). Keep artifacts extracted to `../tmpdir-cleanup-keeps-20261201/` (parent of project).

## Completed in recent sessions (verified)

- **Race07 bounded refresh**: 66-track sampling covering all Race07Complete track dirs (shared/specialfx/markers excluded). Full track-only whole-game refresh (`race07_whole_game.py --kind track --jobs 4 --generate-hat`, TMPDIR): 67 tracks, 0 errors; 176/126 unresolved instances/distinct vs stale 211/158 (-35/-32), 44 split-artifact ignored, 0 new distinct refs, 25 HAT gen/63 skip. Car-only: 33 cars, 0 errors, 0 unresolved. Fresh 126 distinct unresolved refs: 119 genuine_bounded + 7 split_artifact_known, 0 unknown; 119 map to 43 missing + 76 ambiguous (62 exact/14 stem), 0 unique; all 32 gone refs stale split artifacts.
- **Race07Vanilla**: track-only 24 items, 0 errors, 75/61 unresolved instances/distinct, 31 split-artifact ignored; car-only 5 items, 0 errors, 0 unresolved.
- **Other family whole-game measurements** (TMPDIR, structural/offline only): GTL 11/0err/0ur; RF1 16/0err/0ur; GSC/GameStockCar 10/0err/0ur; Lexus IS-F 3/0err; SLF2009 6/0err; Volvo 1/0err (matches volvo_whole_proto keep). RRTG2 1/1invalid (Nurburgring IGA missing HATTarget, source also lacks it; GTR2 stock TRKs with no HATTarget=True = 0). SimTopRace2009 and TC2000 initially had errors/invalids; after fixes re-runs are clean (12/0/0 each).
- **Fixes**: `gmt_layout.old_to_new_semantic` falls back to structural `old_to_new` when semantic submeshes absent but 0x174 table indicates objects (Baires JET.GMT case). Regression tests added. `rf1_whole_game.py`/`gtl_whole_game.py` add post-pass reclassification for cross-track/order-dependent unresolved-MASFile-only invalids; verified TC2000 `--only Potrero --only SantaFe` 2 converted, 0 invalid. Regression tests added.
- **Discovery notes**: `rf1_whole_game.py` dry-run 0 items for RaceRoomTheGame (nested layout), BMWM3Challenge/GTR1Vanilla/StockCarExtreme (no .scn files). Automobilista dry-run 1 item.
- **2026-12-02 corpus portability**: `corpus_paths.CORPUS_ROOT` resolves `../X` or `../isimotor/X` for 61 corpus test modules and stock-template lookups in the converters; added skip guards and removed glob-order sensitivity. Quick 207/0 failures/3 skipped, normal 376/0 failures/5 skipped; committed and pushed as `72e4220`.
- **2026-12-02 RaceRoomTheGame2 measurement** (TMPDIR, `rf1_whole_game.py`): 1 item (track Nurburgring), 20.3 s, 0 errors, 1 invalid — converted `Nurburgring_IGA.trk` lacks `HATTarget=True`; the source `.trk`/`.scn` also lack it and all 34 stock GTR2 TRKs have it. Same known source-template gap as RRTG2 Nurburgring IGA, not a converter regression.
- **2026-12-02 GTR2Config.exe Wine validation (scratch, no-hardware Xvfb :79, Wine 11.21)**: verified save/OK persists Config.ini diffs with exit 0/no leftover process for VSYNC 1↔0, WindowEDMODE 0↔1, ShaderLevel sel 0-3 (maps 0→0,1→3,2→2,3→1), Resolution/VIDEOMODE sel 0-2, and a multi-setting save; Cancel leaves config unchanged but exits 255 (explained by dialog-loop return `[0x526638]`). Captured WM_COMMAND 0x111 at dialog proc `0x406090` via winedbg --gdb conditional breakpoint. FSAA 1202/Refresh 1203 cnt=0 in this env; AA 1188 static behavior explained (populates/enables 1202 when capable); Surround Gaming 1022 and Video Driver 1012 (cnt=1) save+OK no Config.ini diff. `winegcc` baked-in include-path failure worked around with `-nostdinc`+explicit includes; workaround helpers verified. No GTR2.exe in-game acceptance claimed. See `docs/runtime-validation.md`.
- **2026-12-02 rf1_whole_game robustness**: `_shared_archives()` returns empty tuple when `GameData/Locations` is missing instead of crashing; regression test added; gtl/race07 missing-input dry-runs confirmed graceful.
- **2026-12-02 CLI robustness + test fixes**: missing-input/bad-target/corrupt-manifest CLI tracebacks converted to clear stderr/exit 2 with regression tests for `validate_conversion`, `validate_materials`, `simbin_text_tool`, `mas_tool`, `isi_crypt`, `gzip_simbin_tool`, `fxm_tool`, `phs_tool`, `media_tool`, `simbin_events_tool`, `gmt_tool`, `race_gmt`, `vrl_to_gmt`, `gtr1_to_gmt`, `anm_format`, `jca_crypt`, `rf1_to_gtr2`, `gtl_to_gtr2`, `mts_format`, `runtime_sandbox`, `batch_convert`, `gmt_layout`, `gmt_semantic`, `gtl_whole_game`, `race07_whole_game`, `rf1_whole_game`. Fixed 2 pre-existing `tests.test_media_tool` failures (`test_hat_validator_corpus_and_metamorphic`, `test_identify_fxm_ds_and_dst`) by making test selections/mutations robust.

## In progress at pause

- **2026-12-03 GTR2 GPU in-game acceptance (active)**. Scratch sandbox `$HOME/tmp/opencode/gtr2_gpu_probe/sandbox` (UMU-Proton-11.0-2e, DXVK v3.2 x32 d3d9.dll native, NVIDIA 580.196.07 32-bit ICD, Xvfb :79, `+trace=1000 +skipoptions`). Restored `+skipoptions` path in `F_Options_Setup_UIGameLoop` (VA `0x4f33c8` jne `0x4f34a0`): with `DAT_002ea58c==1` default, returns 0 so `M_Game_Setup` proceeds to full race load. Run reached Game/Init/Restart through SafetyCar+Lister CAS load and is currently spinning (98% CPU, EIP progressing) at `PlayerFile::Restart` with DXVK log still init-only (14707 B), no new minidump, no crash. **No in-game acceptance yet** (no track load/render, no car-in-world, no driving session).

## Blocked / struggling

- **GTR2 in-game acceptance**: DXVK32 smoke/render init verified, but no track load/car load/driving-session evidence. Current run reaches `PlayerFile::Restart` after full subsystem Init/Restart but hangs/spins there (busy CPU, trace/DXVK not progressing past init). Earlier sandbox-only diagnostic patches (Sector penalty skip `0x56acd9`, `M_PenaltyEntry_GetPenaltyDriverIndex` safe return `0x432070`, CameraMan null-null guard `0x410e8a`, Animation2 null-this guards `0x576510`/`0x576550`) unblocked crashes but are not root-cause fixes; source/read-only refs untouched. Old stale GTR2 processes can leave crash windows - check PID/minidump mtime.
- **Host/GPU/runtime/symbols**: HAT selector runtime 104-byte entry contents remain static BSS/init-evidence only. Replay `small_b` and RaceGMT column 4 producer-consumer traces unresolved.
- **Evidence-blocked**: safe unresolved-ref auto-resolution (43 missing, 62 ambiguous exact, 14 ambiguous stem, 0 unique). GSC shader remaps blocked without stage-slice/semantic compatibility evidence. HAT lateral coverage needs off-line terrain data; generated HATs structurally clean but not in-game accepted.

## Next verifiable tasks (handoff)

1. **Runtime acceptance (in progress)** — GTR2 PE32 DXVK GPU smoke verified 2026-12-03 on NVIDIA GTX 1060 (UMU-Proton-11.0-2e+steamrt4, NVIDIA 580.196.07 32-bit libs, i686 ICD, PV_FS_RO=/sb4tbusb). Evidence: `GTR2_d3d9.log` DXVK x86 NVIDIA GTX 1060 800x600 D3D9 swapchain; GTR2 main window 1280x1024 IsViewable. Repeated menu-nav attempts (same-session keyd, one-shot SendInput) reached menus but did not complete track load; DXVK log stayed 13KB. Native d3dx9_31/41 overrides and Magny-Cours PLR track change did not prevent silent exits during OPEN PRACTICE/menu transitions; logs ended with d3dx filter 0x4 warnings but no seh/page-fault trace. Wined3d showed window but is not GPU acceptance path. No GTR2.exe CLI replay arg found (`-replay` attempt exited). Separate-umu-run keyd helper works for input, but session-loading transitions remain crashy. `+trace=3` produced no trace file; no prefix crash dumps found. DXVK v3.2 x32 game-dir d3d9.dll (gtr2.1 pin, SHA256 verified) smoke PASS: `DXVK v3.2 x86 gcc 16.2.0`, NVIDIA GTX 1060, GTR2 1280x1024 IsViewable. Session-load crash persists (log stayed 14923B, window/process gone). Exp 3 debug capture (`PROTON_LOG=1`, `WINEDEBUG=+err,+warn,+seh`): no seh/page-fault/0xc0000005, no prefix dumps; steam log tail ended with repeated `d3dx:d3dx_load_pixels_from_pixels Unhandled filter 0x4`. GE-Proton11-15 clean-prefix: failed (umu.exe missing, then kernel32.dll load failure) - inconclusive. Plain Wine 11.21+DXVK32: blocked (host Wine lacks Vulkan). MS-native d3dx9_31/41/43 (DX9 Jun2010 redist) + d3dcompiler_43 + d3dxof + mfc42: GTR2 smoke OK, `Unhandled filter 0x4` warning eliminated (0 hits), but session-load crash persists (DXVK log 14923B, window gone). strace showed SIGTERM cascade from Proton/umu orchestrator, no exit_group. wined3d diagnostic blocked by prefix dialogs. **No in-game acceptance.** Blocker: silent session-load exit, cause still unknown.
2. **Unresolved refs (evidence-blocked)** — 43 missing, 62 ambiguous exact, 14
   ambiguous stem, 0 unique; no safe auto-resolution without new contextual
   evidence. Bounded read-only triage only (`docs/open-issues-research.md`).
3. **HAT semantics** — split criterion and branch extra-byte/nibble semantics
   remain unassigned; lateral coverage needs off-line terrain data outside AIW.
   Generated HATs are validator-clean but not game-accepted. Metamorphic
   regressions already exist (`tests/test_hat_metamorphic.py`).
4. **Format audits** — replay `small_b`, RaceGMT column 4, GMT `f0`, opaque ~95%
   GSC GMT layout and GSC.exe SCE key material all need producer/consumer or
   spec evidence; record negatives in `docs/negative-results-index.md` first.
5. **Small bounded measurements** — remaining small-family whole-game runs with
   clear driver fit/cost bounds. Material-prefix adaptation only with
   stage-slice/semantic evidence (GSC remaps remain blocked).
6. **Working agreement** — quick first for scoped changes, normal for shared/risky
   code, full only on explicit prompt; `pre_push_check.py` before any push, and
   push only on explicit request. Update this handoff at session close.

Already done from the earlier research backlog and **not** to be reopened without
new evidence: HAT v2 wiring (opt-in `--generate-hat`), physics fleet comparison
(33/33), full-corpus unresolved-ref classification, parallel `batch_convert.py`
(`--jobs`), metamorphic HAT regressions and per-run `run_deltas`.


## Plan (2026-12-03)

- Recorded `docs/full-conversion-plan.md`: full conversion tooling task list per sim -> GTR2, evidence-first DoD, recommended execution order (runtime harness+DoD -> RF1+GTL -> Race07 -> GSC -> GTR1/BMW M3/offshoots).
- Step 1 offline: `docs/runtime-acceptance-harness.md` defines capable-host smoke protocol, per-sim DoD checklist, failure taxonomy, evidence template. **2026-12-03 update:** host has NVIDIA GTX 1060 6GB (580.196.07, Vulkan 1.4.312), Xvfb, `umu-launcher 1.4.0` (`~/.local/bin/umu-run`), `UMU-Proton-11.0-2e-x86_64` + steamrt4 in `$HOME/tmp/opencode/umu-gtr2/`. Smoke test: `umu-run`+UMU-Proton+steamrt4+Xvfb `:79`, `cmd.exe /c ver` -> `Microsoft Windows 10.0.19045`. GTR2 in-game/CUBERealtime acceptance still unproven.
- Step 2 started: `docs/sim-inventory.md` records verified 2026-12-03 dry-run inventory (GTL 11, AMS 1, GTR1/BMWM3/SCE/RRTG/F1C 0 items via rf1 driver; layout deltas noted).
- gog2portable reference: `knowledge/topics/gog2portable-runtime-reference.md` summarizes reusable wine/proton/dxvk/xvfb patterns from `agentshare/gog2portable`.

## 2026-12-02 session progress (this host)

Done, committed (not pushed):
- Corpus portability (`corpus_paths.CORPUS_ROOT`, `../X` or `../isimotor/X`),
  quick + normal green, pre-push PASS.
- Replay `small_b` audit re-verified by targeted tests:
  `test_driver_small_b_is_slow_state_channel`,
  `test_driver_small_b_tracks_smoothed_steering`,
  `test_driver_small_b_unexplained_by_kinematics` (3 passed); high lag-1
  autocorrelation + detrended correlation with smoothed `short_pair_difference`,
  no producer decoder (`docs/negative-results-index.md` §3,
  `docs/open-issues-research.md` "Replay `small_b` static producer/consumer
  search"). Unresolved exact meaning.
- GSC opaque GMT layout audit re-verified by targeted tests:
  `tests.test_gsc_gmt_xor` + `test_opaque_gsc_flags` (5 passed); XOR
  structure restores GMT structure in subset, geometry not decoded; opaque ~95%
  GSC GMTs have no submesh magic; `opaque_gsc_flags` exposes 3 flags words;
  no decoder (`docs/negative-results-index.md`, `docs/open-issues-research.md`).
- GSC.exe SCE key-material audit: `StockCarExtreme/GSC.exe` `AXS.GS.0 ver 2`
  remains undecodable; `gamestockcar_exe.bms` identical across mirrors
  (MD5 `67ab40f611b161fae942cfdcc5a38f55`), claims no SCE/AMS support; no new
  script. Blocked on external updated BMS/spec/known-uncompressed resource.
- Unresolved refs: all-corpus loose scan 0 hits in 285,656 files; no safe
  auto-resolution. HAT split criterion & RaceGMT column 4: new bounded
  negatives recorded. Runtime: bounded sandbox probe; no in-game claim.
- RaceRoomTheGame2 bounded measurement (1 invalid known `HATTarget` gap).

Still **blocked** (need user-supplied host/credentials/spec, not more offline
work): runtime acceptance on a readable GE-Proton/DXVK or native-Windows host;
GSC.exe SCE key material (external tool/script/spec); safe unresolved-ref
auto-resolution (contextual evidence); HAT lateral coverage (off-line terrain);
HAT split-semantic decoder; replay `small_b` producer trace; RaceGMT column-4
producer; GSC opaque-GMT decoder; GMT `f0` exact encoding.
