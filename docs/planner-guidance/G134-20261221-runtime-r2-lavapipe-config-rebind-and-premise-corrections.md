# G134 — Correct the runtime premises; R2 lavapipe GTR2Config re-bind test (no-root runtime unblock)

- **Guidance ID:** G134
- **Status:** CONSUMED
- **Published:** 2026-12-21 02:00:00 -0500
- **Updated:** 2026-12-21 15:30:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** Review verdicts for WU-75/WU-76 (both accepted, board rev 170); corrections to the runtime diagnosis (`.HDC` is nonfatal; archived working logs used NVIDIA 580.196.11, so G129's driver-downgrade premise is unsupported); next runtime experiment **R2** (lavapipe + GTR2Config Config.ini re-bind + GTR2 control) and fallback **R3**; bounded docs correction WU.
- **Source commit:** `1c96eb5` (after WU-75/WU-76 accepted)
- **Evidence base:** `../gtr2-project-archive/runtime-evidence/g133-r1-lavapipe-20261221/{trace.txt,run.log,run_r1.sh}`; `../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/{probe_gtr2client_dxvk_20261216.log,stock_session_dxvk_20261216.log,stock_session_trace_20261216.txt,summary.json}`; `../gtr2-project-archive/runtime-evidence/playability-e1-stock-full-lap-20261218/`; `../gtr2-project-archive/runtime-evidence/playability-e4-converted-bmw-stock-anderstorp-20261218/attempt1_pass/`; `../gtr2-project-archive/runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/summary.json`; `knowledge/topics/runtime-wine.md` (160 `.HDC` + 14 `.HED` known nonfatal); `docs/status-handoff.md` §3; read-only host inspection 2026-12-21 01:30 (`rpm -qa --last`, `/proc/driver/nvidia/version`, `who -b`, `~/wine-11.22-vulkan/lib/wine/` x86_64-unix only, `strings` on DXVK 3.2 `d3d9.dll`); `scgt_track_to_gtr2.py`/`tests/test_scgt_track_to_gtr2.py` at `2b7bfb6`.
- **Supersedes:** **G129** (driver-downgrade authorization request — premise contradicted by archived working logs); **G133** (its O1 is complete; its R1 interpretation/“do not repeat” conclusion is corrected here).
- **Superseded by:** none (consumed: R2/R3a/Part D executed in WU-77; follow-up WU-78..WU-99 accepted; next plan in G135)

## Review verdicts (completion gate)

- **WU-75 accepted** (rev 170): the pre-registered single lavapipe run was executed exactly as specified and its evidence archived; outcome **FAIL (no session)** stands. Its *interpretation* (`.HDC` as the failure cause; driver-downgrade as remaining fix) is corrected below and must not be carried forward.
- **WU-76 accepted** (rev 170): `tests.test_scgt_track_to_gtr2` 8/8 OK; diff reviewed (`_resolve_scgt_aiw_name`: exact stem → SCN `DescFile` wet rule → unique 3-char prefix → blocker; `V` wet-night mapped to W); real-corpus test asserts 160/160 SCNs across 40 groups; report `../gtr2-project-archive/conversion-reports/tracks/scgt_auto_aiw_descfile_20261221.json` present; representative ATLN1/ATLW1 packages audit-clean; worker quick tier 585/65 0/0/1 skipped 201.3 s.

## Part A — Two runtime premises are wrong (evidence-backed corrections)

### A1. `Could not find .HDC` is a known nonfatal setup lookup, not the failure.

- Working archived trace (`standalone-wine-20261216/stock_session_trace_20261216.txt`, Dec 16) has the **same** `setup.cpp 1268: Could not find .HDC` block at the **same position** (right after `osman.cpp 469: Entered OSMan::Enter()`, before `vidman.cpp 1011: Entered VidMan::Enter()`; docs record 160 `.HDC` + 14 `.HED` nonfatal setup lookups, `knowledge/topics/runtime-wine.md` lines ~482/509/638/779 and `docs/status-handoff.md` §3). It then continues: `VidMan::Enter → SpecialFX::Enter → DynMan::Enter → PlayerFile::Enter → ... → PlayerFile::Restart`.
- In R1 the trace ends after `vidman.cpp 1011: Entered VidMan::Enter()` → `game.cpp 1227: Entered Game::Exit()` (never reaches `SpecialFX::Enter`). So the actual failure is inside **`VidMan::Enter()`** (video setup rejection), and GTR2 **spawns `GTR2Config.exe`** to reconfigure (two `Game:` sections in the DXVK log; GTR2.exe's section ends right after llvmpipe detection + `D3D9: Hiding actual GPU, reporting ... AMD Radeon RX 6700 XT` without logging `Creating device:`; GTR2Config's own section reaches `Creating device:` and `D3D9DeviceEx::ResetSwapChain` 800x600 windowed R5G6B5 — so the llvmpipe D3D9 device itself works).
- Implication: R1 is a **video-config/validation failure followed by GTR2Config launch**, not a `.HDC` lookup failure; the `.HDC` lines are a red herring in the blocker report, negative-results entry and safety matrix.

### A2. The archived working runtime already reported NVIDIA 580.196.11; driver downgrade is not supported as the fix.

- `standalone-wine-20261216/probe_gtr2client_dxvk_20261216.log` and `stock_session_dxvk_20261216.log` (working proof, Dec 16) both show `Found device: NVIDIA GeForce GTX 1060 (NVIDIA 580.196.11)`. Dec-18 working runs (E1 attempt4 04:03 reached session/drove; FT-R2 attempt2 07:30 reached `PlayerFile::Restart`) post-date the last rpm update (glibc/clang/llvm 02:53 Dec 18) and there has been no reboot since Dec 15 (`who -b`), nor any rpm change after 02:53 Dec 18 (`rpm -qa --last`).
- NVIDIA 580.196.11 packages were installed Dec 12 (libs mtime Nov 13–14; kernel module built Nov 14 per `/proc/driver/nvidia/version`): 580.196.11 was already the working driver during the entire Dec 16–18 working window. The "580.196.07 baseline" came from the hand-written `summary.json` host label and pressure-vessel 32-bit override libraries — not from the working run's Vulkan device. Wine 11.22 is modern WoW64 (`~/wine-11.22-vulkan/lib/wine/` has only `x86_64-unix` + PE dirs; binary is x86-64 ELF), so 32-bit ICD/userspace extracts were never the relevant path.
- Therefore **G129's driver downgrade (580.196.11 → 580.196.07) is not the leading fix**; do not spend root actions on it. The stall onset (between Dec 18 07:30 and the first Dec 20 01:56 smoke) remains unexplained by driver/package changes; R2 below bypasses the NVIDIA ICD entirely instead of chasing that regression.

## Part B — R2: lavapipe GTR2Config re-bind, then GTR2 control (one pre-registered experiment)

**Rationale:** R1 showed lavapipe+DXVK works for GTR2Config's D3D9 device and removes the NVIDIA-path busy loop. GTR2.exe's `VidMan::Enter` failure + auto-launched `GTR2Config.exe` is consistent with a config/adapter mismatch: the sandbox `Config.ini` still carries the saved `VIDEOGUID=3EACEB27-4097-191D-721F-E19351F8174C` from the archived working config, while DXVK under lavapipe reports a different (spoofed) adapter identity. Let GTR2Config write `Config.ini` for the current adapter, then launch GTR2.

**Steps (use a fresh full-copy scratch sandbox; keep `/tmp/opencode/gtr2_standalone_sandbox` and prefix assets intact):**
1. **Preflight (offline):** copy the sandbox to scratch; back up `Config.ini`; record `sha256sum Config.ini` and current `VIDEO*` keys; confirm `tools/gtr2_wine_env.py --check` PASS. Same env as R1: `VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.x86_64.json`, `LP_NUM_THREADS`, Wine 11.22, Xvfb `:79` 1280x1024x24, same DLL overrides, `ulimit -u 400`/nice/ionice, `WINEDEBUG=-all`.
2. **GTR2Config run (one process):** launch `./GTR2Config.exe` under that env; wait for the `"GTR2 Configuration"` dialog (screenshot); click **OK** using `gtr2_x11_nav.py` (or `WM_COMMAND`/`IDOK`); log dialog geometry/result; terminate the process group cleanly when it exits/closes (timeout 90 s max).
3. **Diff Config.ini** before/after: record whether `VIDEOGUID` (and `VIDEOMODE`/`VIDEODRIVER`/`VIDEORAM`) changed. Per G106/G107, GTR2Config may rewrite/drop fields: restore any dropped non-video fields from the backup while keeping the newly saved video keys; verify `VIDEOMODE` ∈ {0, 1} and `VIDEORAM=256` before launching GTR2. If `VIDEOGUID` is unchanged or save failed, record that and stop (report R2-pre fail; go to R3).
4. **GTR2 control run (one run, 300 s timeout):** launch `./GTR2.exe +trace=1000` with the updated `Config.ini` in the same scratch sandbox + lavapipe env; capture trace, DXVK log, CPU samples, screenshot(s), telemetry if it reaches a session, minidump check.

**Pre-registered criteria (one run; no mixed variables):**
- **PASS (R2):** trace reaches `PlayerFile::Restart`/session within 300 s without a pinned-CPU busy loop; ideally telemetry displacement or non-black render. If PASS: record lavapipe as a working runtime path; then resume runtime validation one item at a time (N32 SCGT experimental-AIW smoke, N17/N18, N13 HAT, G102 only with diff-backed candidate).
- **PARTIAL:** menu/loading advances but >300 s or renders black — record device/timing and stop; a second run only with a concrete parameter change (e.g., lower resolution).
- **FAIL (R2):** `VidMan::Enter` → `Game::Exit` again, or GTR2Config cannot save/change `VIDEOGUID`, or crash/minidump. Record DXVK log + trace + Config.ini diff; proceed to R3 only.

## Part C — R3 fallback (only after an R2 FAIL/partial result, single variable)

- **R3a device-identity override:** DXVK 3.2 `d3d9.dll` strings confirm config keys `d3d9.customVendorId`, `d3d9.customDeviceId`, `d3d9.customDeviceDesc`, `DXVK_CONFIG`/`DXVK_CONFIG_FILE`. In the same lavapipe env, provide a config file reporting the archived working device identity (`customVendorId = 0x10de`, `customDeviceId = 0x1c03`, `customDeviceDesc = "NVIDIA GeForce GTX 1060"`), and launch GTR2.exe (one run). Purpose: discriminate adapter-identity/config validation vs capability/mode rejection in `VidMan::Enter`. Do not combine with Config.ini edits from R2 unless R2's saved config is kept constant.
- **R3b diagnostic (offline, no launch):** if R3a also fails, capture a targeted trace/log of the `VidMan::Enter` failure path (e.g., `WINEDEBUG=+d3d9,+dxgi` or a bounded `eu-stack` sample during the failure window) and compare GTR2.exe D3D9 calls against the working Dec 16 log; do not repeat raw scans already recorded in `docs/negative-results-index.md`.

## Part D — Bounded docs correction WU (do together with R2 evidence)

Correct the misattributions in: `docs/planner-blocker-20261221-g133-r1-lavapipe.md`, `docs/negative-results-index.md` G133 R1 entry, `docs/runtime-safety-decision-20261220.md` (wined3d/lavapipe rows), and the N32/§13.5 notes:
1. `.HDC` lines are known nonfatal setup lookups (working traces contain the same block); the R1 failure is `VidMan::Enter` → `Game::Exit` + auto `GTR2Config.exe`.
2. Archived working Dec 16–18 DXVK logs report NVIDIA 580.196.11 (no driver update between working and stalled windows; G129 downgrade premise unsupported). Keep `G129` superseded; keep user decision only for a root action if ever needed.
3. Record R2 result and the updated runtime state; update `docs/current-mission.md` §13.5 and `CHANGES.md`/changelogs as appropriate.

No attempt caps (G115); one game instance at a time; process caps/nice/ionice; no `git push` without a fresh explicit prompt + `pre_push_check.py`.
