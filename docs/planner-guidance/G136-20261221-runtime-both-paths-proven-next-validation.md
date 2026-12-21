# G136 — Both runtime paths proven; finish T1 full-lap baseline with matching PLR/AIW; run T2 conversion validation now; Step 3 guards

- **Guidance ID:** G136
- **Status:** ACTIVE
- **Published:** 2026-12-21 17:00:00 -0500
- **Updated:** 2026-12-21 17:00:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** Review verdicts for WU-100..WU-102 (all accepted, board rev 226); Step 1 complete; T1 NVIDIA path proven alive under menu automation (T1a session reached, T1b startup variance); next: finish the matched full-lap baseline, then run the conversion-validation items now unblocked (N32 SCGT experimental-AIW smoke, G102 CampoGrande crash repro/discrimination, N13 mesh-derived HAT load, N17/N18 items) and the still-pending Step 3 harness evidence-integrity guards.
- **Source commit:** `1b74eec7` (after WU-100..WU-102 accepted)
- **Evidence base:** `docs/planner-blocker-20261221-g135-t1-nvidia.md`; `../gtr2-project-archive/runtime-evidence/g135-t1-nvidia-menu-20261221/`; `docs/gtr2-wine-runtime-quickstart.md` §9; `docs/runtime-safety-decision-20261220.md`; `runtime_harness.py`/`tests/test_runtime_preflight.py`; `docs/planner-blocker-20261221-g134-r2-lavapipe-config.md` (lavapipe path); archived E1/E4 pass evidence (`../gtr2-project-archive/runtime-evidence/playability-e1-stock-full-lap-20261218/`, `playability-e4-converted-bmw-stock-anderstorp-20261218/attempt1_pass/`). Independent planner run 2026-12-21: `tests.test_runtime_preflight + test_gtr2_drive_linux + test_planner_guidance + test_docs_consistency` 34 tests OK.
- **Supersedes:** none (G135 remains ACTIVE: Step 1 done, T1 partially done, T2/Step 3 pending).
- **Superseded by:** none

## Review verdicts (completion gate)

- **WU-100 accepted** (rev 226): `runtime_harness.py` driver matrix neutralized (driver informational; no known-bad driver), `tests.test_runtime_preflight` updated; `docs/runtime-safety-decision-20261220.md` decision/rows corrected to menu-idle reclassification; `docs/negative-results-index.md` resolved-root-cause note keeps genuine negatives. Minor tidy: the two historical matrix rows for ICD-only/extract fixes still say "BAD (stall)" — optional reword to "not causal (menu idle)".
- **WU-101 accepted** (rev 226): quickstart §9 documents the verified lavapipe path and owned-PID rule; planner grep confirmed no repo `.py/.sh` scripts kill/attach by process name.
- **WU-102 accepted** (rev 226): T1a NVIDIA 580.196.11 (no `VK_DRIVER_FILES`, archived E1 procedure, Xvfb `:79` 1280x1024) reached a session (`PlayerFile::Restart`, engine running, telemetry `BMW 320si E90 2008`) with no busy-loop symptoms; drive aborted only on PLR/AIW mismatch (`VeloparkStockCar` PLR vs `3Anderstorp.AIW`); T1b (matched AIW) got `LOADED=0` — startup/menu variance; evidence archived.

## Current state (short)

- Runtime is unblocked on **two** proven paths: **lavapipe** (menu → `PlayerFile::Restart` → cockpit → DRIVE → telemetry → 159 s driving; no completed lap due to controller under slow rendering) and **NVIDIA 580.196.11** (T1a session + telemetry with menu automation; fast rendering as in Dec 16–18). The Dec 20–21 "environment regression" is fully explained (menu-idle + buffered trace).
- Remaining work is conversion/acceptance validation, not runtime bring-up: N32 SCGT experimental-AIW smoke, G102 CampoGrande crash, N13 mesh-derived HAT runtime load, N17/N18 residual acceptance items, plus Step 3 harness evidence guards.

## 1. T1-complete — matched NVIDIA full-lap baseline (do first, bounded retry pre-registered)

T1a only failed because the sandbox PLR selects VeloparkStockCar while the script passed `3Anderstorp.AIW`. Fix the pairing, not the runtime:
- Option A (archived E1 baseline): install archived E1 scratch PLR `../gtr2-project-archive/runtime-evidence/playability-e1-stock-full-lap-20261218/Shovas.PLR.e1` (sha `c4ecbbc9...`; stock Ferrari 360 + `3Anderstorp.AIW`) after backup/validation, and pass `3Anderstorp.AIW`. Option B: keep the current sandbox PLR and pass `VeloparkStockCar.AIW` matching it. One variable: matching PLR/AIW only; restore original PLR `6ae42ab9...` after.
- Pre-register startup variance handling: up to 3 launches max with the same env/setup; detect menu by screenshot/OCR (never `trace.txt` tail), each attempt logged (screenshots, `LOADED` status, timeout ~700 s for the lap). Stop early on `LAP COMPLETE 0->1` (`PlayerFile::Restart` + valid telemetry + 0 minidumps + no trace error/warning/fail beyond known nonfatal setup lines).
- Note: `gtr2_drive_linux.py` has changed since Dec 18 (stronger counter-steer 0.6/0.8, near-edge 70% cap, curvature-aware lookahead, unstick rework). If the matched run fails at a corner that archived E1/E4 handled cleanly, that is a harness-regression signal: check archived E1/E4 CSV replay tests and, if needed, run the archived E1-era driver revision for the baseline control (do not tune the runtime for a controller change).
- PASS: fast NVIDIA path re-confirmed for full-lap acceptance; use it for driving-heavy validation; lavapipe stays fallback.

## 2. T2 — conversion-validation items now (on the NVIDIA fast path; lavapipe fallback)

Each item: one pre-registered run (scratch sandbox, owned-PID cleanup, archive trace/log/screenshots/minidump check under `../gtr2-project-archive/runtime-evidence/`), update the card honestly (PASS/FAIL/partial; do not equate session load with playability).

1. **N32 SCGT experimental-AIW smoke (highest value):** install converted SCGT `ATLN4` package + generated `ATLD.AIW` (`--generate-aiw auto`, hash in evidence) into a scratch sandbox; navigate via menu automation to the session; verify `PlayerFile::Restart`, 0 `CUBE error`/AIW parse/material errors, cockpit render; drive a few metres if possible and record telemetry. This closes the G116/G117 smoke that was blocked by the misdiagnosed stall. If an AIW parse/semantic error appears, capture the trace line and update `scgt_aiw_mapping.generate_complete_aiw()`/report with the evidence.
2. **G102 CampoGrande crash repro/discrimination:** reproduce the FT-R2 attempt-2 crash (null monitor-slot at `0x51d61f` after `PlayerFile::Restart`, before driving; archived `crash_triage/crash_report.json`) on the now-working runtime with the same staged package/PLR hashes where possible. If it reproduces deterministically, run one minimal discriminator per run (e.g., stock car vs converted FTruck car on CampoGrande; convert track vs stock Anderstorp with same car; `No AI Control` differences) to determine whether the null slot population gap is content/GDB-driven or engine-state/timing-driven. If it does not reproduce, record that plainly (the earlier crash may have been tied to the pre-session environment) and note the residual.
3. **N13 mesh-derived HAT runtime load:** load a converted layout with mesh-derived/`coverage_preserve` HAT (or the Velopark v5 candidate) and verify session load/render/no crash, HAT hash/provenance recorded. Do not claim all-layout safety from one run.
4. **N17/N18 residual items:** converted Velopark full-lap residual (now feasible on fast path; historical 4/4 was a pre-G135 count, no hard cap per G115), pit-in completion, Brno/HAT, inertia/global-material claims — schedule when the above items are recorded.

## 3. Step 3 (still pending from G135) — harness evidence-integrity guards (offline code + tests)

- Frozen-position windows routed to unstick must increment/log a frozen-event record (CSV/out/summary) and print it; a lap/acceptance PASS must report zero unresolved frozen/off-track/telemetry-invalid events; add a pure test.
- Record window size, `--speed-scale`/`--cap-window` values in run evidence.
- Keep archived E1/E4 telemetry replay checks green after controller tuning changes.

## Order

1. T1-complete (matched PLR/AIW NVIDIA full-lap baseline; bounded 3-launch startup retry).
2. T2 items in order: N32 SCGT AIW smoke → G102 CampoGrande crash → N13 mesh HAT → N17/N18 residuals.
3. Step 3 guards alongside/after T1 (offline, does not need a game launch).
4. Optional tidy of the two historical runtime-safety matrix rows.

No attempt caps (G115); one game instance at a time; process caps/nice/ionice; owned PIDs only (never `pgrep/pkill -x GTR2.exe` by name); no `git push` without a fresh explicit prompt + `pre_push_check.py`.
