# G116 — N32 runtime smoke: experimental SCGT AIW in a converted ATLN4 package (one run)

- **Guidance ID:** G116
- **Status:** ACTIVE
- **Published:** 2026-12-20 01:00:00 -0500
- **Updated:** 2026-12-20 01:00:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N32 SCGT track runtime validation of the experimental `generate_complete_aiw()` output on one converted layout (ATLN4). One pre-registered Wine run. No concurrent launches. Structural validation already passed; this tests whether fabricated fields break loading/driving.
- **Source commit:** `ef5ff51` (experimental generator) + `2b1412a` (partial progress report)
- **Evidence base:** Partial report `docs/planner-blocker-20261220-g115-partial.md`; `scgt_aiw_mapping.py` `generate_complete_aiw()`; `scgt_track_to_gtr2.py`; `tools/gtr2_wine_env.py`; `docs/gtr2-wine-runtime-quickstart.md`; `docs/wine-runtime-bootstrap.md`; `knowledge/topics/runtime-wine.md`; prior runtime cells (converted Velopark, converted BMW). Read-only inspection 2026-12-20 00:55-01:00.
- **Supersedes:** none (G115 ACTIVE; this is the next concrete step within it)
- **Superseded by:** none

## Pre-registered experiment (one run, one layout)

**Layout:** ATLN4 (converted SCGT track, already audit-clean). Package must include the generated AIW (replace or add the draft AIW member).

**Inputs (record exact hashes before run):**
- Converted track package directory (existing scratch).
- Generated AIW file (from `generate_complete_aiw()` on ATLD.AIW).
- Stock GTR2.exe SHA-256 (must equal `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`).
- Template HAT (if any) unchanged.

**Success criteria (all must hold):**
1. `PlayerFile::Restart` appears in trace; 0 minidumps.
2. Session loads without `CUBE error` / `Error loading` / `global material` lines.
3. AIW parses at load (no AIW parse error in trace).
4. Telemetry vehicle name nonzero; gear 0→1; displacement > 5 m within 60 s.
5. Cockpit/world renders non-black (> 50% non-black pixels in screenshot).

**Failure criteria (any one):**
- Minidump or crash (record EIP, module, stack).
- `CUBE error` / material error at load.
- AIW parse error.
- Black 3D frame (0% non-black, HUD only).
- No motion after 60 s.

**If it fails:** record which fabricated field is implicated (from trace/error), then iterate one field at a time in subsequent runs. Do not bundle fixes.

**Budget:** one run. No retry in this guidance; if it fails, record evidence and request next guidance (or iterate one field per run).

## Method

1. Generate the AIW from ATLD.AIW using `generate_complete_aiw()`; save to the package's AIW slot (or as a new member). Record SHA-256.
2. Assemble the converted SCGT ATLN4 package in a scratch GameData tree with stock shared metadata (729 files). Use `install_tree.py` or existing scratch assembly.
3. Run `tools/gtr2_wine_env.py --check` (read-only) to confirm Wine/DXVK readiness.
4. Launch GTR2 under standalone Wine 11.22 with the scratch PLR (Mouse Steering/Throttle/Brakes=1, keyboard bindings). Capture trace, telemetry CSV, screenshot, minidump check.
5. Archive evidence to `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-<date>/`.
6. Record result in mission N32 row and G115 partial report.

## Why this is the right next step

The experimental generator is structurally clean but unproven. A single runtime smoke will discriminate between "fabricated fields are harmless" and "some field breaks loading/driving," which is the central unknown. This is the highest-information, lowest-cost experiment available (one run, no new code). It also exercises the newly unblocked runtime path.

## Limits

One run only. No concurrent launches. Process caps/nice/ionice per `docs/resource-limits.md`. Archive evidence. No game data/binaries in git. If it crashes, do not retry without recording EIP/stack and a one-field hypothesis.