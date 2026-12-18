# Planner guidance handoff index

Canonical Planner → Worker prompt handoff. Binding rules live in
[`docs/multi-agent-protocol.md`](../multi-agent-protocol.md) §§3.2–3.3. This
index is the single discovery entry; the board header links here, and the
Worker reads this file at the start of every work turn or work-unit boundary.

## Workflow (complete before advertised)

1. **Author complete:** write the full standalone Worker-facing prompt with
   the required metadata (below) and evidence references. Not referenced in
   this index/board while incomplete or uncommitted.
2. **Publish file:** verify truthfulness/links/PII scan, commit the complete
   file path-scoped (`[planner] Publish guidance GNNN: ...`).
3. **Advertise:** update this README table (add `ACTIVE`, mark older guidance
   `SUPERSEDED` + `Superseded by`), update the board header/Planner pointer,
   and commit (`[planner] Advertise guidance GNNN: ...`).
4. **Worker integration:** at every work turn/work-unit boundary, read this
   index and any applicable `ACTIVE` file. Record `Guidance GNNN: ACK` (or
   `DEVIATION: <reason/evidence>`) in the Worker's own board section/work-unit
   evidence; apply with independent judgment; record `Guidance GNNN: APPLIED`
   with evidence when done. No ack-only/empty commits; no per-tick duplicate
   acknowledgements or prompts.
5. **Lifecycle:** Planner reviews acks/deviations/evidence on the next
   meaningful cycle and updates guidance metadata/index status:
   - `ACTIVE` — current applicable Worker prompt; Worker should read it.
   - `CONSUMED` — verified applied; remains available for history.
   - `SUPERSEDED` — replaced by a newer guidance file (record `Superseded by`).
   - `WITHDRAWN` — obsolete/incorrect; do not apply.
   Historical files are never deleted or rewritten away. Workers never edit
   files under `docs/planner-guidance/`; Worker ack/deviation lives in the
   Worker's board section/work-unit fields.

At most one `ACTIVE` guidance file covers the same current mission focus unless
scopes are explicitly disjoint. Routine ticks with no new committed evidence
or already-current active guidance publish nothing and make no commit.

## Required metadata in each guidance file

Write these fields at the top before the body:

- **Guidance ID:** `GNNN` (globally increasing, never reused)
- **Status:** `ACTIVE` | `CONSUMED` | `SUPERSEDED` | `WITHDRAWN`
- **Published:** `YYYY-MM-DD HH:MM:SS ±HHMM`
- **Updated:** timestamp (or same as Published initially)
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** mission workstream/work-unit/phase applicability
- **Source commit:** exact repo HEAD/range/date analyzed
- **Evidence base:** reports/commits/logs/docs/source paths (with what was
  verified vs inferred)
- **Supersedes:** `none` or prior guidance ID/legacy file
- **Superseded by:** `none` or newer guidance ID

Filename convention: `G<NNN>-<YYYYMMDD>-<slug>.md` in this directory.

## Guidance index

| ID | Status | Published | Scope | Source commit | Supersedes | File |
|---|---|---|---|---|---|---|
| G088 | **SUPERSEDED** | 2026-12-17 23:43:28 -0500 | N41/PLAY-1 Phase 0 playability proof/forensics; superseded by G089 after Phase 0 findings | `5ebae3a` | legacy `docs/worker-guidance-20261217.md`; forward task ordering in Planner review #87 | [G088-20261217-playability-runtime-acceptance.md](G088-20261217-playability-runtime-acceptance.md) |
| G089 | **SUPERSEDED** | 2026-12-18 00:16:21 -0500 | N41/PLAY-1 Phase 1 harness hardening/stock control ordering from Phase 0 evidence; superseded by G090 after E1 attempt 1 PASS | `649e35e` | `G088` (Phase 1 ordering/assumptions updated after Phase 0) | [G089-20261218-phase1-harness-control.md](G089-20261218-phase1-harness-control.md) |
| G090 | **SUPERSEDED** | 2026-12-18 00:30:30 -0500 | N41/PLAY-1 after E1 PASS: Phase 1a hardening/hardened E1 regression gate/E2; superseded by G091 after Phase 1a code review found pre-runtime telemetry-cadence/unstick-limit/mapping-tie gaps | `eaeb82a` | `G089` (E1 PASS baseline and regression-anchored acceptance) | [G090-20261218-e1-pass-regression-anchored-phase1.md](G090-20261218-e1-pass-regression-anchored-phase1.md) |
| G091 | **SUPERSEDED** | 2026-12-18 00:51:30 -0500 | N41/PLAY-1 Phase 1a corrections; superseded by G092 after E1 attempt 2 validator false positive confirmed live ~0.1 s game-snapshot cadence | `8dd79bc` (+ `c87e1f2`) | `G090` (Phase 1a accepted with corrective follow-up; Phase 1b ordering carried forward) | [G091-20261218-phase1a-review-telemetry-cadence-unstick-cap.md](G091-20261218-phase1a-review-telemetry-cadence-unstick-cap.md) |
| G092 | **SUPERSEDED** | 2026-12-18 00:55:30 -0500 | N41/PLAY-1 E1-2 cadence tests/exact PLR/attempt-3 gate; E1 attempt 3 PASS and E2 bounded negative complete; superseded by G093 | `b15e90c` (+ `601b3e8`, `43e545d`) | `G091` (G091 corrective items retained; live cadence tests + exact PLR/attempt-3 gate) | [G092-20261218-e1-2-validator-false-positive-cadence-tests-exact-plr.md](G092-20261218-e1-2-validator-false-positive-cadence-tests-exact-plr.md) |
| G093 | **SUPERSEDED** | 2026-12-18 01:26:30 -0500 | N41/PLAY-1 E2 negative/E4 budget direction; E4 PASS complete, superseded by G094 | `1e7c9e4` (+ `a116503`, `28dd72b`) | `G092` (E2 closed, E4 budget direction, E5 gate retained) | [G093-20261218-e2-negative-e4-converted-car-stock-track.md](G093-20261218-e2-negative-e4-converted-car-stock-track.md) |
| G094 | **SUPERSEDED** | 2026-12-18 01:45:30 -0500 | N41/PLAY-1 E4 PASS accepted/E5 conditional authorization; readiness WU stopped at HAT_Dedicated gap, resolved by G095 | `bf8418d` (+ `e0f9278`, `6373526`) | `G093` (E4 prerequisite fulfilled; E5 conditional authorization and readiness criteria) | [G094-20261218-e4-pass-conditional-e5-velopark-attempt4.md](G094-20261218-e4-pass-conditional-e5-velopark-attempt4.md) |
| G095 | **SUPERSEDED** | 2026-12-18 01:55:30 -0500 | N41/PLAY-1 E5 HAT path resolution/attempt 4 launch; attempted and consumed FAIL, superseded by G096 post-failure guidance | `ef230aa` | `G094` (E4 PASS/E5 authorization retained; HAT path resolution + launch closure) | [G095-20261218-e5-hat-path-resolved-authorize-attempt4.md](G095-20261218-e5-hat-path-resolved-authorize-attempt4.md) |
| G096 | **SUPERSEDED** | 2026-12-18 02:15:30 -0500 | N41/PLAY-1 E5 failure classification/no-retry and offline hardening/N37–N40 resume; offline work completed, superseded by G097 fresh runtime decision | `644b903` (+ `757e6f8`) | `G095` (E5 attempted/consumed; failure post-mortem and offline/no-retry direction) | [G096-20261218-e5-fail-postmortem-no-retry-offline-hardening-resume-queue.md](G096-20261218-e5-fail-postmortem-no-retry-offline-hardening-resume-queue.md) |
| G097 | **SUPERSEDED** | 2026-12-18 03:56:30 -0500 | N40 closure accepted / E1-4 -> FT-R2 runtime decision; E1-4 FAILED on corridor false positive, FT-R2 not launched; superseded by G098 offline fix | `d899067` (+ `0791480`) | `G096` (offline closure complete; fresh runtime budget/sequence decision) | [G097-20261218-n40-complete-runtime-budget-e1-4-then-ft-r2.md](G097-20261218-n40-complete-runtime-budget-e1-4-then-ft-r2.md) |
| G098 | **SUPERSEDED** | 2026-12-18 04:10:30 -0500 | N41 E1-4 corridor false-positive offline margin/debounce + 20Hz regression fix; completed/verified, superseded by G099 FT-R2 runtime budget decision | `a1f5447` (+ `b4ec61d`, `7f3c927`) | `G097` (E1-4 executed FAIL false positive; FT-R2 paused, offline fix gate) | [G098-20261218-e1-4-corridor-false-positive-offline-fix.md](G098-20261218-e1-4-corridor-false-positive-offline-fix.md) |
| G099 | **SUPERSEDED** | 2026-12-18 04:25:30 -0500 | N41/FT runtime FT-R2 attempt 1/<=2 stock Ferrari + converted CampoGrande full-lap; attempt 1 executed FAIL at converted-track load `Error loading global material FL_PADDOCKGLOW` (no driving run), superseded by G100 offline remediation + audit hardening | `6d44640` (+ `74b0fb5`) | `G098` (offline fix complete; fresh runtime budget decision) | [G099-20261218-g098-fix-reviewed-authorize-ft-r2-attempt1.md](G099-20261218-g098-fix-reviewed-authorize-ft-r2-attempt1.md) |
| G100 | **SUPERSEDED** | 2026-12-18 04:58:12 -0500 | N41/N37 Formula Truck after G099 FT-R2 attempt 1 FAIL: offline-only active texture closure/provenance + stage-2 compatibility map + full TRK material/texture audit hardening + CampoGrande rebuild/sweep; completed/verified at `fda8b3d`/`45daec5`, superseded by G101 final FT-R2 attempt 2 decision | `0dddf3a` (+ `d0b9990`, `b03913f`, `1a2164f`) | `G099` (attempt 1 executed FAIL; post-failure offline remediation and remaining-attempt gate) | [G100-20261218-ft-r2-attempt1-fail-offline-material-closure-remediation.md](G100-20261218-ft-r2-attempt1-fail-offline-material-closure-remediation.md) |
| G101 | **SUPERSEDED** | 2026-12-18 06:13:36 -0500 | N41/FT runtime FT-R2 attempt 2/<=2 stock Ferrari + G100-repaired CampoGrande; preflight clean and converted track loaded (`PlayerFile::Restart`, fresh valid HAT, 0 material errors) then GTR2.exe crashed post-load null-pointer at 0x61d61f/static 0x51d61f monitor slot loop before driving; FT-R2 2/<=2 spent 0 remaining; superseded by G102 offline crash triage | `45daec5` (+ `fda8b3d`, `ced6649`) | `G100` (offline remediation complete and independently verified; final remaining attempt decision) | [G101-20261218-g100-offline-verified-authorize-final-ft-r2-attempt2.md](G101-20261218-g100-offline-verified-authorize-final-ft-r2-attempt2.md) |
| G102 | **SUPERSEDED** | 2026-12-18 06:41:48 -0500 | N41/FT runtime after G101 FT-R2 attempt 2/<=2 FAIL: post-load crash accepted; offline-only minidump/static-RE triage completed at `e83257e` with open populator/writer blocker (all four monitor-slot pointers null, same-slot readers guard null, no direct writer, no evidence-backed fix); superseded by G103 pause/pivot decision | `26a8e3c` (+ `7da3f5d`, `8279127`) | `G101` (attempt 2 executed FAIL; post-load crash classification and offline triage direction) | [G102-20261218-g101-attempt2-fail-crash-monitor-slot-loop-offline-triage.md](G102-20261218-g101-attempt2-fail-crash-monitor-slot-loop-offline-triage.md) |
| G103 | **SUPERSEDED** | 2026-12-18 07:41:13 -0500 | N41/N37 after G102 open crash-populator blocker: pause CampoGrande crash investigation/no runtime/fresh budget, pivot to bounded offline N37 26-layout full-closure remediation; completed at `52c5ffa`/`e276fe1` (26/26 audited/TRK-matched, all active textures resolved, 57-entry map, 2/26 closure-clean, 24/26 documented exact-shape-gap residuals), superseded by G104 residual disposition + N13 HAT pivot | `e83257e` (+ `62bfb30`) | `G102` (offline triage completed/blocked; pause and pivot to deferred N37 closure) | [G103-20261218-g102-blocker-accepted-pivot-n37-full-closure-offline.md](G103-20261218-g102-blocker-accepted-pivot-n37-full-closure-offline.md) |
| G104 | **SUPERSEDED** | 2026-12-18 09:35:57 -0500 | N37/N13 after G103 bounded closure result: accept explicit residual limitation (2/26 closure-clean, 24/26 10-name/2,192-material exact-shape-gap residuals; all active textures resolved; do not force unsafe shape-mismatch mappings/no 26/26 claim; G102 crash blocker preserved/paused; FT-R2 2/<=2 spent 0 remaining; E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged) and pivot to bounded offline-only N13 mesh-derived HAT terrain/safety overlay/clustering/tolerance work; completed at `79922c6`/`5c35f36` (Donington layered 277/54,004 vs 412/223,979 triangles, AIW max 2.730->0.133 m, deterministic safety-clean generation, tests green), superseded by G105 cross-layout validation/hardening | `e276fe1` (+ `52c5ffa`, `c97db6b`) | `G103` (bounded offline remediation completed/accepted; residual disposition and next offline priority) | [G104-20261218-g103-n37-bounded-closure-accepted-pivot-n13-hat-terrain-offline.md](G104-20261218-g103-n37-bounded-closure-accepted-pivot-n13-hat-terrain-offline.md) |
| G105 | **SUPERSEDED** | 2026-12-18 10:16:36 -0500 | N13 after G104 Donington overlay/tolerance accepted with limits (one layout; priority vs filters vs tolerance confounded; tolerance no measured Donington delta; single-archive/source split untested; runtime HAT load unvalidated): bounded offline-only cross-layout validation/hardening across the 6 stock AIW-control layouts (Donington/Anderstorp/Spa/Imola/Monza/Enna) — current-code baseline vs layered ablations (priority, steep/sliver filters, tolerance 0/0.5/2/5 m), TRK flag/archive coverage/regression analysis, multi-archive/TRK source resolution generalization with deterministic provenance/ambiguity/missing tests if needed, bounded second-layout generation safety/determinism, docs/changelogs/archive/tests; superseded by G106 user-directed Wine/GTR2/GTR2Config runtime reproducibility priority (G105/G104 results remain valid; preserve in-flight WIP for completion/resumption) | `5c35f36` (+ `79922c6`, `f77b831`) | `G104` (bounded Donington follow-up completed/accepted; limits and cross-layout validation next step) | [G105-20261218-g104-n13-donington-overlay-accepted-pivot-multilayout-multiarchive-validation.md](G105-20261218-g104-n13-donington-overlay-accepted-pivot-multilayout-multiarchive-validation.md) |
| G106 | **SUPERSEDED** | 2026-12-18 10:32:28 -0500 | User-directed Wine/GTR2/GTR2Config runtime reproducibility review after another project could not get GTR2/GTR2Config running despite this repo: current verified standalone Wine 11.22 + DXVK setup is fragmented/contradicted by stale 11.21 and UMU-Proton docs. Worker to preserve/checkpoint G105 WIP, audit live artifacts/evidence into a manifest, write one canonical newcomer-ready GTR2/GTR2Config setup runbook (Wine 11.22 build/existing path, fresh/reusable prefix safety registry, safe sandbox/overlay + required DLL provenance/hashes, Config.ini/GTR2Config behavior, exact Xvfb/env/DLL overrides/launch/cleanup commands, success checks + troubleshooting, historical-vs-current separation), add recommended tested parameterized `--check`/helper script, de-conflict/banner legacy docs and update indexes/topics/changelogs, docs/quick tests green; no GTR2/GTR2Config/acceptance launches or budget changes; no game binaries/data/secrets in repo; G102 blocker preserved/paused; FT-R2 2/<=2 spent 0 remaining; E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged | `be24dd6` (live read-only audit; G105 Worker WIP preserved) | `G105` (superseded by explicit user priority; N13 work preserved) | [G106-20261218-wine-runtime-reproducibility-review-canonical-gtr2-gtr2config-runbook.md](G106-20261218-wine-runtime-reproducibility-review-canonical-gtr2-gtr2config-runbook.md) |
| G107 | **CONSUMED** | 2026-12-18 10:42:31 -0500 | Final second-pass review of Wine/GTR2/GTR2Config setup docs/G106 guidance: read-only PE import audit (`GTR2.exe` direct d3dx9_41/d3d9/binkw32/mss32/Net/etc; `GTR2Config.exe` direct binkw32/d3d9/DSETUP/COMCTL no direct d3dx9/mfc100; stock hashes unpatched), overlay `d3dx9_31` completeness + `DSETUP.dll`/`dsetup.dll` case/hash coexistence, prefix builtin vs game-dir DXVK + fresh-prefix minimal provisioning (no mfc100/Graphics needed), `runtime_sandbox.py` root Config.ini symlink write-through hazard/incomplete assert vs safe-overlay docs (fix or narrow/deprecate + regression tests), GTR2Config current-vs-historical save evidence boundary, probe 1024x768 vs production 1280x1024 window/provisioning facts, /tmp 0700 cross-UID limits, dynamic driver, stale README/DEPENDENCIES/topic/harness/plan/validation/bootstrap/setup/guide/AGENTS cleanup; G106 remains base checklist; no GTR2/GTR2Config/acceptance launches or budget changes; G105 WIP preserved; no push. **Planner verified applied 2026-12-18 11:11:24:** Worker completed `fc62fc2`/`549b81b` (quickstart/helper/manifest/runtime_sandbox fix; helper `--check` 23 PASS/1 display WARN no launches; targeted 37 OK; quick 494/61 0/0/8 43.5 s; pre_push clean; tree clean; no runtime/budget change); no ACTIVE guidance remains pending user/runtime direction | `cd190d3` (+ live read-only env/doc/PE inspection; G105 WIP preserved) | `G106` (same user priority; final second-pass corrections/amendments) | [G107-20261218-wine-setup-docs-final-second-pass-review-corrections-safety-dependency-evidence-bounds.md](G107-20261218-wine-setup-docs-final-second-pass-review-corrections-safety-dependency-evidence-bounds.md) |
| G108 | **ACTIVE** | 2026-12-18 13:13:17 -0500 | Third-pass Wine/GTR2/GTR2Config setup-doc/helper safety review after G107: fix fresh-host bootstrap-manifest `vulkan_configured` bool/string mismatch with `tools/gtr2_wine_env.py`; make `--expected-manifest` fail-closed and support the advertised `gtr2-wine-environment-manifest-v1` archive schema (currently silently skips hashes); make symlinked sandbox/overlay FAIL not WARN; fix `runtime_sandbox.py` mutable `UserData` children symlink write-through + assertion/tests; make quickstart fresh-host self-contained (hardcoded `GAME_ROOT`, explicit overlay assembly/full required-file list, Config/UserData overwrite/profile handling, correct VC++ 2005/2008/2010 provenance and `MSVCR100` dependency, case wording). Preserve active Worker N19/N26 WIP/TEST lock; no runtime/budget/corpus changes; no push | `0e35bba` (+ `0c01d62` G107 acceptance; read-only live environment/archive/PE inspection; temporary scratch removed) | none (G107 remains CONSUMED; new third-pass corrections) | [G108-20261218-wine-setup-docs-third-pass-helper-manifest-bootstrap-runtime-sandbox-userdata-fresh-host.md](G108-20261218-wine-setup-docs-third-pass-helper-manifest-bootstrap-runtime-sandbox-userdata-fresh-host.md) |

## Legacy guidance

- [`docs/worker-guidance-20261217.md`](../worker-guidance-20261217.md) —
  broad 2026-12-17 priorities note; **SUPERSEDED by G088, then G089, then
  G090, then G091, then G092, then G093, then G094, then G095, then G096,
  then G097, then G098, then G099, then G100, then G101, then G102, then
  G103, then G104, then G105, then G106, then G107** (retained as historical reference only). Current
  Worker-facing guidance is **G108** above (third-pass fresh-host/helper/
  runtime_sandbox corrections); **G107 is CONSUMED/verified complete**
  (G088–G107 are retained as historical guidance).
