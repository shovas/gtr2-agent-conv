# G133 — Software-Vulkan (lavapipe) DXVK control to unblock runtime + N32 auto-AIW resolution gap (DescFile weather rule)

- **Guidance ID:** G133
- **Status:** SUPERSEDED
- **Published:** 2026-12-21 00:45:00 -0500
- **Updated:** 2026-12-21 02:00:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** (R1) no-root runtime unblock experiment using the already-installed 64-bit Mesa lavapipe Vulkan ICD with DXVK, since wined3d proved the busy-loop hang is in the DXVK/NVIDIA-Vulkan path; (O1) fix `--generate-aiw auto` so all 40 SCGT layouts / 160 SCNs resolve to the correct dry/wet AIW using the SCN `DescFile` metadata already parsed. Review verdicts for WU-67..WU-74 (all accepted, board rev 164) are separate from this forward guidance.
- **Source commit:** `0a71a07` (after WU-67..WU-74 accepted)
- **Evidence base:** `docs/planner-blocker-20261220-g129-local-workaround.md` (wined3d attempt: no hang; DXVK: hang); `docs/planner-guidance/G126/G129`; read-only host inspection 2026-12-21 00:30: `~/wine-11.22-vulkan/lib/wine/` contains only `i386-windows`, `x86_64-unix`, `x86_64-windows` (modern WoW64, 64-bit unix libs), `/usr/share/vulkan/icd.d/lvp_icd.x86_64.json` → `/usr/lib64/libvulkan_lvp.so` (Vulkan 1.4.348), `vulkaninfo` present, `vulkan-loader-1.4.341.0-1.el9.x86_64`; independent parse of `../isimotor/SportsCarGtUsa/dat/Scene.mas` (160 SCN / 40 layout groups, `scgt_scene.parse_scn(...)['metadata']['descfile']`).
- **Supersedes:** none (G129 remains as the root-requiring fallback; G115–G132 stay ACTIVE)
- **Superseded by:** G134 (2026-12-21): O1 delivered (WU-76 accepted); R1 executed as FAIL (WU-75 accepted) with its `.HDC` interpretation corrected (`.HDC` is known nonfatal; real failure is `VidMan::Enter` → `Game::Exit` + auto `GTR2Config.exe`) and next step R2 (lavapipe GTR2Config re-bind).

## Review verdicts (completion gate)

**WU-67 through WU-74 accepted** (board rev 164). Independent checks: `tests.test_scgt_aiw_mapping` 25/25 OK; regenerated bulk report `--bulk-validate-report` → 27/27 ok, 0 bad, 2 skipped, `gap_max` 29.239 m, `gap_over_50_total` 0, 3,408 branch nodes skipped, all `source_wp_score`; `tests.test_docs_consistency` OK; independent quick tier 582 tests / 65 modules / 0 failures / 0 errors / 1 skipped / 257.4 s (matches worker claim); diffs reviewed (main-cycle emission, dwidth/WP_PTRS, N19 test fixes with on-demand `rfactordec` build gated by `cc`/skip, P6 wording, G102 negatives).

## R1 — Runtime unblock: DXVK over software Vulkan (lavapipe). No root, no downloads.

**Reasoning (new evidence):**
- The worker's no-root attempts (commit `17d3902`) showed `d3d9=b` (wined3d, **no DXVK/Vulkan**) **does not hang** — it exits cleanly at video init. The busy-loop stall therefore lives in the **DXVK/NVIDIA-Vulkan path**, not in Wine/GTR2 generally.
- Host already has a software Vulkan ICD: `/usr/share/vulkan/icd.d/lvp_icd.x86_64.json` → `/usr/lib64/libvulkan_lvp.so` (Mesa 26.1.1, Vulkan 1.4.348). `vulkaninfo` is installed.
- The standalone Wine 11.22 build is **modern WoW64**: `~/wine-11.22-vulkan/lib/wine/` has only `x86_64-unix` plus PE dirs (no `i386-unix`), and `bin/wine` is x86-64 ELF. So DXVK's Vulkan goes through the host **64-bit** Vulkan loader. Selecting the 64-bit lavapipe ICD by environment variable avoids the NVIDIA driver entirely and needs no i686 packages, no root, no system change. (There is no need for the i686 download path.)

**Steps (one GTR2 run, pre-registered):**
1. Read-only sanity check, no game: `vulkaninfo --summary` with `VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.x86_64.json` should list **llvmpipe** as the device. Confirm the loader supports `VK_DRIVER_FILES` (vulkan-loader 1.4.341 does; `VK_ICD_FILENAMES` is the fallback if needed).
2. Reuse the exact G116/G125 control setup (full-copy scratch sandbox, VeloparkStockCar + stock car, Xvfb `:79`, prefix `tools/gtr2_wine_env.py --check` clean, game-dir native DXVK `d3d9.dll` and working overrides). Add only the renderer selection to the run environment:
   - `VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.x86_64.json`
   - `LP_NUM_THREADS=$(( $(nproc) > 2 ? $(nproc) - 1 : 1 ))` (llvmpipe threads, respect process caps/nice/ionice)
   - Keep `WINEDEBUG` trace minimal; one game instance; timeout **300 s**; optionally lower the game resolution (GTR2Config/PLR) to reduce software cost if the plan allows a config-only change (record it).
3. Capture: trace tail, process CPU%, any DXVK log, screenshot, telemetry, exit code. Record the outcome in a blocker report and discipline the run: no retries with mixed changes.

**Pre-registered criteria:**
- **PASS:** reaches `PlayerFile::Restart`/session within 300 s **without** a pinned-CPU busy loop at `Game::Setup()`; ideally telemetry displacement or a non-black screenshot. Then runtime validation resumes: proceed one item at a time (N32 SCGT experimental-AIW smoke as in G116; N17/N18 matrix; N13 HAT load; G102 only with a diff-backed candidate).
- **PARTIAL:** menu/loading advances but is very slow (>300 s) or renders black — record device/time and a second run only with a concrete change (e.g., lower resolution, more threads).
- **FAIL:** same at-`Game::Setup()` busy loop, crash/minidump, or DXVK rejects the lavapipe device — record DXVK/Vulkan log and stop; keep G129 driver downgrade as the remaining root-requiring path.
- **No mixed variables:** only the Vulkan ICD selection changes vs the last control run. Do not change prefix, Wine binary, or sandbox layout in the same run.

## O1 — Offline N32: `--generate-aiw auto` resolves only 24/160 SCNs; DescFile wet rule fixes 160/160

**Finding (independent measurement on `Scene.mas`):**
- `Scene.mas` carries **160 SCN** configs across **40 layout groups** (each group = 4 numbered variants, e.g. `ATLN1..4`, `ATLW1..4`). There are **27 track AIWs** (dry/wet pairs + 5 singles).
- `_resolve_scgt_aiw_name(..., 'auto')` uses `stem[:3]` unique-prefix matching. It resolves only **24/160 SCN** (prefixes RAL, RMS, RSR, SEC, VEG); **136/160 are ambiguous** across 11 prefixes (ATL, CHT, DNL, DNS, HCK, LIM, MOS, NOR, OCT, SAR, SEB) because every paired track has `<3>D.AIW` + `<3>W.AIW`. So `--generate-aiw auto` fails for the majority of layouts (the WU-52 smoke used explicit `ATLD.AIW`).
- The SCN comments already provide the discriminator: `scgt_scene.parse_scn(...)['metadata']['descfile']` (e.g. `ATLN4.SCN` → `"Road Atlanta"`; `ATLW4.SCN` → `"Road Atlanta Wet Day"`; `CHTV*` → `"Chatham Wet Night"`; `LIMV*` → `"Lime Rock Wet"`/`"Lime Rock Wet Night"`).
- **Verified rule:** if `"wet"` is in `descfile.lower()` → `<3>W.AIW`, else → `<3>D.AIW`; exists for **40/40 groups / 160/160 SCN** (0 misses). Caution: a 4th-letter rule (`W` only) would be **wrong** for the 6 `V` groups (wet night: CHTV, LIMV, NORV, SARV, SEBV, OCTV → must map to the wet `W` AIW); `E`/`A`/`N`/`P`/`T`/`D` are dry variants (day/night/afternoon/evening/twilight) → `D` AIW; reverse layouts (`RALN` Road Atlanta Reverse → RALD, `RMSP` Mosport Park Reverse → RMSD, `RSRD` → RSRD) map via prefix.

**Steps:**
1. In `scgt_track_to_gtr2.py`, pass the parsed SCN metadata (or its `descfile`) into `_resolve_scgt_aiw_name` and resolve `auto` as: (a) exact stem match; (b) weather rule `wet in descfile.lower()` → `<3>W.AIW` else `<3>D.AIW` when that member exists; (c) unique 3-char prefix fallback; (d) otherwise keep the existing blocker with the explicit `--generate-aiw <name.AIW>` hint (no guessing).
2. Tests in `tests/test_scgt_track_to_gtr2.py`: real-corpus auto resolution covers **160/160 SCN**; wet-day and wet-night (`V`) descriptions select the W AIW; dry/night/afternoon select D; ambiguous/unmapped case still returns a blocker; explicit member unchanged.
3. Bounded end-to-end offline run: convert representative layouts with `--generate-aiw auto` (at least `ATLN1`→ATLD, `ATLW1`→ATLW, `DNLD`-family→DNLD/DNLW, `LIME`/`LIMW`→LIMD/LIMW) and check the resulting package with `track_package_report.audit_package`; if cheap, run all 40 layout groups and archive a compact report under `../gtr2-project-archive/conversion-reports/tracks/` (manifest sync) — note runtime/semantic AIW correctness still unvalidated (R1/G129).
4. Update the N32 card and `CHANGES.md`/mission notes with counts.

**Done-when:** `--generate-aiw auto` resolves all 160 SCNs / 40 groups with tests; representative converted packages with generated AIW audit clean; report archived; docs updated.

## Order

1. **R1** first (single run, may unblock all runtime validation: N32 smoke, N17/N18, N13 HAT, G102).
2. **O1** offline (code + tests + bounded conversion audit), independent of R1.

No attempt caps (G115); stop when out of ideas or genuinely blocked. No `git push` without a fresh explicit prompt + `pre_push_check.py`.
