# Knowledge changelog

## 2026-12-20 23:40:00 -0500
- N32 SCGT AIW generator: main-cycle-only emission (source `WP_PTRS[1]`,
  rotated to minimum source distance; 3,408 branch nodes excluded/reported),
  source `wp_score` lap distances, AIWhelp-derived `wp_dwidth=(w2,w3,0,0)` and
  `WP_PTRS=(prev,next,-1,0)`, geometric-continuity + PITS-structure validation.
  Bulk 27/27 track AIWs ok, max consecutive gap 29.2 m. New topic
  `topics/aiw-waypoint-semantics.md` (AIWhelp primary source) indexed.

## 2026-12-19 23:50:00 -05:00
- G113/G114 N13+N32 closeout (offline): integrated opt-in HAT
  `rank="coverage_preserve"` (default `index` unchanged) in `media_tool`
  (`hat_adjacent_triangles`/`generate_hat_from_mesh_triangles`,
  `coverage_points` passthrough, XZ coverage helpers). Evidence: WU-47 follow-up
  + G113 validation report (5 stock layouts: Anderstorp/Donington/Spa/Monza/
  MagnyCours; dominates index/quality on needle/span with no XZ containment
  regression vs index, 0 degenerate). Decision: keep opt-in; promotion gated on
  runtime HAT-load/drive proof + non-stock converted-layout validation.
  N32 SCGT old-schema AIW synthesis formally BLOCKED (no fabrication); supported
  offline result remains 56/56 car packages + 40/40 track layouts audit-clean;
  partial AIW draft/mapping retained as reference only.

## 2026-12-18 16:50:55 -05:00
- G109 offline test-tier denominator truth + quick corpus-I/O (ACK/APPLIED):
  added loader-authoritative `run_tests.py --list --count` (unittest discovery,
  no execution); corrected stale full-tier claim 1,046/110 -> current 1,337/114
  (post-G109 counts: quick 504/61, normal 722/84, full 1,337/114) and marked
  1,046/110 + 921-test historical measurements as historical; added
  `test_run_tests_modes` drift guard (docs counts match loader; quick⊆normal⊆full).
  Cached `test_simbin_text_tool` corpus inventory to one os.walk per root
  (case-sensitive suffix preserved) cutting module 112.0 s -> 14.5 s isolated /
  16.7 s in quick; quick 504/61 0/0/8 58.1 s (under 60 s). No full tier,
  no runtime/budget change.

## 2026-12-18 15:46:04 -05:00
- N19/N33 measurement refresh after G108 (+8 quick tests): quick
  502 tests / 61 modules, 0/0/8, 112.2 s (over 60 s budget warning under host
  load; `test_simbin_text_tool` 112.0 s); normal 720 tests / 84 modules,
  0/0/10, 774.5 s (over 300 s budget warning; `test_gmt_layout` 562.9 s,
  `test_race07_pipeline_normal` 335.7 s, `test_race07` 278.1 s; 99%
  efficiency); `docs/testing-protocol.md` + §2.3 updated; module counts
  unchanged 61/84/114.

## 2026-12-18 13:27:59 -05:00
- G108 Wine/GTR2/GTR2Config setup third-pass corrections (offline only):
  helper/bootstrap manifest schema (`vulkan_configured` string or boolean
  `true`; bootstrap emits shared `configure_flags`/`build_jobs` evidence),
  fail-closed `--expected-manifest` with `gtr2-wine-environment-manifest-v1`
  schema adapter + clean rc=2 errors, symlinked sandbox/overlay FAIL
  (`overlay_symlinks` new), `runtime_sandbox.py` real owner-writable recursive
  `UserData` materialization + recursive assertion, fresh-host quickstart
  overlay assembly/required hash list/`--list-required`/UserData profile/CRT
  provenance/case wording; live host `--check overall=PASS checks=24` (expected
  display WARN only); targeted 33 OK, quick 502/61 0/0/8 60.8 s (over budget
  warning), `pre_push_check.py` PASS; budgets/launches unchanged; no push.

## 2026-12-18 13:19:46 -05:00
- N19 normal-tier measurement: 712 tests / 84 modules, 0/0/10, 725.0 s
  (over 300 s budget warning; docs/testing-protocol.md + §2.3 refreshed;
  quick 494/61 43.5 s).
- N26 remaining staging: 64 aged user-owned `/tmp/tmp*` dirs (3.89 GB / 449
  files) moved into existing `.deleteme` staging (total 303 entries; user
  deletion pending); `/tmp/opencode` keep set and other users untouched;
  archive `cleanup-history/scratch_staging_20261218.json`; archive synced
  2584 entries / 1,035,365,877 bytes; no runtime launch/budget
  change; no push.

## 2026-12-18 11:06:32 -05:00
- G106/G107 offline Wine/GTR2/GTR2Config setup documentation, helper + manifest,
  and runtime_sandbox Config.ini symlink safety fix (no runtime launches/budget;
  G105 WIP committed `a6723a3` first): added canonical
  `docs/gtr2-wine-runtime-quickstart.md` (standalone Wine 11.22 modern-WoW64 +
  Vulkan + DXVK v3.2, full-copy sandbox/overlay, PE direct-vs-transitive DLL
  table/hashes, `DSETUP.dll`/`dsetup.dll` case collision, prefix safety
  registry, GTR2Config current-vs-historical evidence boundary,
  probe/window/provisioning facts, `/tmp` 0700/disposable limits, dynamic GPU
  driver, exact commands/cleanup/troubleshooting); added read-only
  `tools/gtr2_wine_env.py` (`--check`/`--json`/`--print-env`/`--dry-run`,
  never launches games/Wine/Xvfb) + archived manifest
  `../gtr2-project-archive/runtime-evidence/wine-environment-20261218/environment_manifest.json`;
  fixed `runtime_sandbox.py` to copy root `Config.ini` real, reject mutable
  symlinks (`Config.ini`/UserData/substitutions; CLI nonzero), and added
  regression tests (`test_runtime_sandbox` 8, new `test_gtr2_wine_env` 6 in
  QUICK; quick 494/61 0/0/8 43.5 s, targeted 29 OK; normal not rerun).
  Corrected/de-conflicted README/AGENTS/DEPENDENCIES/FEATURES/CAPABILITIES/
  knowledge INDEX/runtime topic and legacy runtime guides/harness/plan/
  validation/bootstrap/setup/guide/fault-debug docs; archive synced
  2583 entries / 1,035,352,797 bytes; budgets unchanged
  (FT-R2 2/<=2 spent 0 remaining; E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged);
  G102 blocker/evidence untouched; no push; stop for Planner review.

## 2026-12-18 10:45:04 -05:00
- G105 offline N13 cross-layout/multi-archive HAT validation/hardening (no
  runtime; G104 layering accepted with limits; G102 crash blocker preserved):
  six stock AIW-control layouts (Donington/Anderstorp/Spa/Imola/Monza/Enna)
  measured current baselines vs priority/filters/tolerance ablations; layered
  priority/filters preserve AIW coverage (Spa 1 persistent missing; Enna
  current 1158/1158, old 583-missing row not reproduced) and reduce max error
  (Donington 2.730->0.133, Spa 6.949->2.253, Imola 10.323->2.337, Monza
  18.856->5.186, Enna 5.987->0.118, Anderstorp 0.143 unchanged); filters
  0 AIW delta but 40-58% fewer triangles; tolerance 0/0.5/2/5 mixed
  (Monza max 5.186->0.120, Spa 2.253->4.410/Imola 2.337->4.573 -> keep 0
  default explicit). Added `trk_archive_references()`/
  `resolve_trk_local_archives()`/`terrain_layers_from_archives()` with
  per-source/duplicate/missing provenance (Spa track36 duplicate first
  SpaP1.GTR; shared skybox missing refs), single-archive wrapper preserved;
  tests `test_hat_safety` 12 (+2 G105; 15 with metamorphic), targeted 20 OK,
  quick 487/60 0/0/8 173.2 s,
  normal 705/83 0/0/10 600.7 s;
  Anderstorp generation 3,906/3,909 hits, 20,000 poly/966,977 B/19.96 s
  deterministic validate/safety clean (edge 8.92/35.01/202.73 m, needle
  0.01945/0 degenerate); probe
  `../gtr2-project-archive/conversion-reports/tracks/hat_mesh_crosslayout_validation_20261218.json`;
  archive synced 2582 entries / 1,035,320,227 bytes. Opt-in/AIW
  default/runtime HAT loading unvalidated; budgets unchanged; no push.

## 2026-12-18 10:37:11 -0500
- G106 user-directed Wine/GTR2/GTR2Config runtime reproducibility review:
  explicit user reported another project aware of this repo still cannot get
  GTR2/GTR2Config running. Read-only audit verified current working stack is
  standalone **Wine 11.22 modern-WoW64 + Vulkan** (`~/wine-11.22-vulkan`; source
  SHA `f172e9...`; old `~/wine` 11.21 lacks Vulkan), prefix
  `/tmp/opencode/gtr2_standalone_prefix` (AeDebug no-op, WineDbg
  AutoDebugger=0/ShowCrashDialog=0, `ALSAOutputDevices=null`), sandbox/overlay
  `/tmp/opencode/gtr2_standalone_sandbox` + `gtr2_runtime_overlay` (DXVK v3.2
  x86 game-dir d3d9 sha `6db168...`, native d3dx9/d3dcompiler/d3dxof/DSETUP/
  mfc/msvcr/msvcp, current `Config.ini` `VIDEOMODE=1`/safe config, stock
  unpatched GTR2.exe), launch contract Xvfb `:79` 1280x1024x24 -nolisten tcp +
  `WINEDEBUG=-all` + `WINEDLLOVERRIDES='d3d9=n;d3dx9_31=n;d3dx9_41=n;d3dx9_42=n;d3dx9_43=n;mfc42=n,b;mscoree=b;mshtml=d'`
  + `ulimit -u 400`/nice/ionice/timeout + `wine ./GTR2.exe +trace=1000`, no old
  UMU-Proton/32-bit NVIDIA-ICD env needed; GTR2Config imports DSETUP/needs
  binkw32, uses same DXVK env, dialog `"GTR2 Configuration"` verified in
  standalone probe, Config save/rewrite and old no-hardware patch caveats
  historical. Found docs fragmented/stale-first: wine-runtime-guide opens 11.21
  no-Vulkan/menu-blank; gtr2-runtime-setup leads old UMU-Proton/steamrt4/
  pressure-vessel recipe + patched-exe blockers; runtime-acceptance-plan/
  harness old 2026-12-03/05 active statuses; bootstrap has no end-to-end
  GTR2/GTR2Config runbook; INDEX quick-nav points old guide; no canonical
  quickstart/env manifest. Published/advertised G106
  `docs/planner-guidance/G106-20261218-wine-runtime-reproducibility-review-canonical-gtr2-gtr2config-runbook.md`
  (G105 SUPERSEDED; README/board/INDEX updated; PII strings sanitized): bounded
  offline doc/specialist WU to preserve/checkpoint G105 WIP, audit live
  artifacts/hashes into manifest, write canonical newcomer GTR2/GTR2Config
  quickstart (prefix/registry/sandbox/overlay/DLL provenance/Config/GTR2Config/
  GTR2 launch env/Xvfb/cleanup/verification/historical-vs-current/troubleshooting),
  recommended tested `--check` helper, banner/link legacy docs/update indexes/
  changelogs/archive, targeted+quick green, no GTR2/GTR2Config/acceptance
  launches/budget changes/no binaries/no push. G102 blocker preserved/paused;
  FT-R2 2/<=2 spent 0 remaining; E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged.
  Verification 23 OK (5.290 s); no Worker WIP touched.

## 2026-12-18 10:18:28 -0500
- G104 WU-19/WU-20 bounded result reviewed/accepted (`79922c6`, close
  `5c35f36`; TEST lock released, tree clean): verified `trk_mesh_target_flags`/
  `terrain_layers_from_archive`/optional priority+tolerance+filter APIs and
  Donington probe `hat_mesh_overlay_tolerance_20261218.json` (manifest 2,581
  entries). Layered extraction 412 GMTs/223,979 triangles -> 277/54,004
  (priority 2=28,392, 1=25,612; 58 unreferenced +225 background skipped);
  AIW max error 2.7302 -> 0.1327 m (median 0.100/0.0999, p90
  0.1047/0.1018); deterministic 20,000-polygon generation 3,598 hits/26
  missing/962,049 B, validate+hat_safety clean, edge p50/p90/max
  10.99/24.97/147.25 m, needle 0.002 unchanged; include_background 3,601/23.
  Quick 485/60 0/0/8 58.2 s; normal 703/83 0/0/10 719.8 s; no runtime/package
  restage/push; generation opt-in/AIW default/runtime HAT load unvalidated.
- Accepted explicit limits: one layout only; probe confounds unreferenced
  exclusion, layer priority, steep/sliver filters and tolerance clustering
  (filter risk vs priority unquantified); tolerance clustering had no
  measured Donington delta (`layer_aiw_without_cluster_tolerance` ==
  `layered_aiw`); single-archive API vs split local/shared archives/partial
  TRK flags untested; generation only Donington; template p90 ~21.26 m remains
  stock-HAT discrepancy. No general/default/runtime claim.
- Published/advertised **G105**
  `docs/planner-guidance/G105-20261218-g104-n13-donington-overlay-accepted-pivot-multilayout-multiarchive-validation.md`
  (G104 SUPERSEDED, README/board/knowledge INDEX updated): pivot to bounded
  offline-only N13 cross-layout validation/hardening across the six stock
  AIW-control layouts (Donington, Anderstorp, Spa, Imola, Monza, Enna) —
  resolve TRK/AIW/local archives/TRK flags; current-code baseline vs layered
  ablations (priority without filters, with filters, tolerance
  0/0.5/2/5 m sensitivity, include_background/unreferenced); record
  mesh/triangle/priority/skip/fallback + AIW hits/missing/median/p90/max and
  regressions/lost coverage; generalize ordered multi-archive/source
  resolution only if required (provenance, duplicate-basename ambiguity,
  missing referenced-mesh reporting, deterministic ordering, synthetic +
  bounded real tests, preserve single-archive API); bounded second-layout
  generation safety/determinism; archive/docs/changelogs/tests/board;
  targeted+quick green (normal if warranted); no runtime/fresh budget, no
  package/G102-evidence edit, no push; if no safe generalization, record
  measured limit and keep Donington-only opt-in behavior. Verification 23 OK
  (10.060 s); G102 blocker preserved/paused; FT-R2 2/<=2 spent 0 remaining;
  E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged.

## 2026-12-18 10:08:18 -05:00
- G104 offline N13 mesh-derived HAT overlay/tolerance follow-up (no runtime;
  no fresh budget; G103 residual accepted/no shape-mismatch mapping; G102
  crash blocker preserved): Donington concrete overlap failure (230/965 AIW
  waypoints with background/road layers +18-28 m; baseline 412 terrain
  GMTs/223,979 tris incl 225 background +58 unreferenced GMTs); added
  `trk_mesh_target_flags()` + `terrain_layers_from_archive()` (priority
  2=HATTarget/1=CollTarget/0=unknown, excludes background/unreferenced,
  steep/sliver filter, deterministic order) and optional priorities/tolerance
  clustering (2 m, largest cluster, tie lower) in `TerrainSampler`/sampling/
  generation (default 0.0 preserves legacy; AIW remains default, opt-in).
  Donington layered extraction 277 GMTs/54,004 tris (priority 2=28,392,
  1=25,612), AIW max error 2.730->0.133 m (median 0.100/p90 0.102),
  deterministic 20,000-poly gen validate/safety clean (3,598 hits/26 missing/
  962,049 B; edge p50 10.99/p90 24.97/max 147.25 m; needle 0.002 unchanged;
  include_background 3,601/23). Tests `test_hat_safety` 8 tests (+2 G104) +
  metamorphic 13 OK; targeted 32 OK; quick 485/60
  0/0/8 58.2 s (earlier 47.9 s); normal 703/83
  0/0/10 719.8 s. Probe
  `../gtr2-project-archive/conversion-reports/tracks/hat_mesh_overlay_tolerance_20261218.json`;
  archive synced 2581 entries / 1,035,197,614 bytes. Runtime HAT
  loading unvalidated (N17/N18); leaf-tail/stock-template p90 caveats remain;
  budgets unchanged; no push.

## 2026-12-18 09:37:52 -0500
- G103 WU-17/WU-18 bounded result reviewed/accepted (`c97db6b`, `52c5ffa`,
  `e276fe1`; locks released, tree clean): 26/26 N37 layouts audited and
  26/26 TRK SHA match; all 32 unique initially missing active texture names
  resolved (164 alias +41 member +89 field-remap actions; final 0
  unresolved); 57-entry shape-checked `gsc-stage-compat-v2-20261218` map
  across levels 0/1/2 + 5 no-fabrication resolver v2 fallbacks; full-closure
  `clean` rejects unproven stage names at any level; tests targeted 94 OK,
  quick 483/60 0/0/8 42.5 s, normal 701/83 0/0/10 795.8 s; archive synced
  2,580 entries / 1,035,188,735 bytes; G100/G102 evidence untouched; no
  runtime/package restage.
- Truthful closure: **2/26 clean** (`CampoGrande`, `Jacarepagua2005`); 24/26
  residual due only to 10 referenced unproven stage names / 2,192 materials
  with no exact target shape in 64-name stock-GTR2+Velopark catalog
  (`L0SPECULARMAPT0` 27 level0, `L2BUMPSPECMAPT0MULT1CUSTOM` 10,
  `L2SPECULART0XT1` 2, `SRPLL25SPECULARMAPT0` 2, `TERRAINV2ALTERNATEMIX` 81,
  `TERRAINV2E` 1,753, `TERRAINV2EUABC` 158, `TERRAINV2MAPPEDVC` 83,
  `TERRAINV2ROADVERGE` 74, `TERRAINV2ROCKROADVERGE` 2). Accepted explicit
  compatibility/fidelity limitation; no unsafe shape-mismatch mapping and no
  26/26 claim; revisit only with new proven-template evidence/authorized
  future runtime validation. G102 crash blocker preserved/paused; FT-R2
  2/<=2 spent 0 remaining; E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged.
- Published/advertised **G104**
  `docs/planner-guidance/G104-20261218-g103-n37-bounded-closure-accepted-pivot-n13-hat-terrain-offline.md`
  (marked G103 SUPERSEDED, updated README/board/INDEX): pivot to bounded
  offline-only N13 mesh-derived HAT terrain/safety WU (review media_tool/
  hat_safety/tests/Donington probe, concrete overlap/background failure case,
  deterministic tolerance/clustering/overlay/layer-priority improvement
  preserving opt-in/API/safety metrics, synthetic/stock tests, measured
  offline probe/comparison vs stock HAT/previous baseline or explicit
  limit/negative result; AIW remains default; no in-game HAT validation claim;
  no runtime/fresh budget, no package/G102-evidence edits, no push).
  Verification 23 OK (4.577 s); PII clean; no runtime by Planner; no Worker
  WIP touched.

## 2026-12-18 09:31:13 -05:00
- G103 offline final N37 26-layout TRK-referenced closure remediation (no
  runtime launch; no fresh budget; G102 crash blocker preserved/paused):
  `gsc_stage_compat.py` `gsc-stage-compat-v2-20261218` = 57 proven-catalog
  entries all shape-checked (level-aware 0/1/2; exact stage tails/record-count/
  gates against 64-name stock-GTR2+E5-Velopark catalog; length-preserving
  fields; 15 G100 entries full-corpus shape-verified with 6 additional
  exact-shape targets) + 14 explicit residual names (71 source-scan names
  classified; 45 baseline referenced names -> 10
  residual names). `track_material_closure.py`
  `track-material-resolver-v2-20261218` adds 5 no-fabrication same-family
  field-remap fallbacks (fencepole_s.dds->FENCEPOLE.DDS, rmbla_s.dds->RMBLA.DDS, pitexit_conc_arrow.dds->CONC_STRIPED.DDS, grass_multe.dds->GRASS_DIFFA.DDS, red-bricks.dds->REDBUILD_BRICKS.DDS); all 32 initially missing texture names
  across 26 layouts resolve. `track_package_report` full-closure clean rejects
  unproven stage names at any level 0/1/2. Final rebuild/audit: 26/26
  audited, 26/26 TRK SHA match N37, 32,342 TRK mesh refs =
  32,082 referenced package GMTs + 260
  shared stock skybox refs, 59,943 materials,
  287,227/287,227 active texture
  refs resolved (0 unresolved/0 parse errors), closure-clean 2/26
  (CampoGrande, Jacarepagua2005); 24 layouts explicit shape-gap residuals
  (10 names/2,192 materials) with no exact proven target
  shape. Tests: `test_track_material_closure` 10 OK, targeted 94 OK, quick
  483/60 0/0/8 42.5 s, normal
  701/83 0/0/10 795.8 s. Evidence
  baseline + `final_closure/` + map/provenance/reconciliation under
  `../gtr2-project-archive/conversion-reports/tracks/formula_truck_track_closure_20261218/`; archive synced 2580 entries /
  1,035,188,735 bytes. Budgets unchanged (FT-R2 2/<=2 spent 0 remaining;
  E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged); playability UNPROVEN; no push.

## 2026-12-18 07:42:57 -0500
- G102 offline crash-triage WU-15/WU-16 independent review (`62bfb30`,
  `e83257e`; TEST lock released 07:34:56, tree clean): verified compact
  `crash_report.json`/`minidump_reader.py`; crash static `0x51d61f` in 4-slot
  monitor update loop `0x51d550` (state-5 `0x4336f0` -> `0x4338d4`), all four
  `[static-driver+0x4010+0xfc*i]` slot pointers null while nearby wheel-state
  fields valid, active count 1, driver Ferrari 360 Modena/JMB Racing, slot0
  update `0x51cfe0` ran, other same-slot readers `0x4665f3/0x527d8a` guard
  null, `0x51d550` lacks guard; no direct `.text` store to disp 0x4010
  (6 raw xrefs reads/lea/copy-source) -> populator/writer/object type open
  blocker; no evidence-backed content/config/harness fix; GDB keys
  correlation only; package closure load-verified not implicated; timing race
  not fully excluded; HAT refuted; no binary null-guard patch.
- Accepted bounded stop preserving open blocker; do not repeat populator RE
  without new evidence (future authorized stock-monitor dump). FT-R2 2/<=2
  spent 0 remaining, no retry/reset; E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged;
  converted playability UNPROVEN.
- Published/advertised **G103**
  `docs/planner-guidance/G103-20261218-g102-blocker-accepted-pivot-n37-full-closure-offline.md`
  (marked G102 SUPERSEDED, updated README/board/INDEX): pause CampoGrande
  runtime/crash work (no runtime/fresh budget), pivot to bounded offline-only
  N37 Formula Truck full TRK-referenced closure across all 26 layouts (gap
  inventory, evidence-backed stage map + resolver/fallback tests, scratch
  rebuild/full-closure audit batches, truthful closure counts/residuals, docs/
  archive/tests, no runtime/sandbox restage). Verification 23 OK (4.369 s);
  PII clean; no runtime by Planner; no Worker WIP touched; no push.

## 2026-12-18 07:34:03 -0500
- G102 offline crash triage (no runtime launch): preserved attempt2 minidump
  read in place -> compact crash_triage/crash_report.json + minidump_reader.py.
  Crash 0xc0000005 read 0x54 at static 0x51d61f (runtime 0x61d61f, GTR2.exe
  base 0x500000/PE 0x400000/rva 0x11d61f), EDI=0x8046b0 ([0x6fe28c]+0x4010),
  EDX=0, EAX=0xa46868; 0x51d550 state-5 monitor 4-slot loop from 0x4338d4;
  all four [driver+0x4010+0xfc*i] slot pointers null; same-slot readers
  0x4665f3/0x527d8a guard null, 0x51d550 lacks guard. No direct store to disp
  0x4010 in GTR2.exe .text (6 raw xrefs all reads/lea) -> populator/writer
  open blocker; content GDB diffs only correlational (E5 Velopark passed with
  Filter Properties=StockV8*); HAT/click/telemetry-false-positive/attempt1
  material closure rejected; no content/config/harness/binary fix, no runtime
  budget; FT-R2 2/<=2 spent 0 remaining; playability UNPROVEN; archive synced
  2,315 entries / 1,024,083,256 bytes; docs/changelogs/topics updated; stop for Planner review; no push.

## 2026-12-18 06:43:22 -0500
- G101 FT-R2 attempt 2/<=2 FAIL independent review (`7da3f5d`/`8279127`/
  `26a8e3c`; locks released, tree clean): preflight clean; G100-repaired
  CampoGrande loaded (`Game::Restart`/`PlayerFile::Restart`, 0 CUBE/material
  errors, valid fresh HAT 1,597,126 B/40,292 leaves) then GTR2.exe crashed
  minidump `0xc0000005` read `0x54` at EIP `0x61d61f` (static `0x51d61f`,
  loaded base 0x500000). Accepted post-load client crash, not attempt-1
  material/texture closure failure or live-game telemetry false positive.
- Planner minidump/static-RE findings: exception-stream WOW64 context
  EDI=0x8046b0/EDX=0/EIP=0x61d61f; `0x51d61d mov edx,[edi]` /
  `0x51d61f mov eax,[edx+0x54]` null-derefs because runtime
  `[0x7fe28c]=0x8006a0` (relocated static `0x7006a0` static-driver object)
  has first 0xfc-stride slot pointer at `+0x4010` = 0; call site
  `0x4338d4 call 0x51d550` (`ecx=0x956960`, gated by `[0x947e48]`) loops four
  slots `obj+0x4010+i*0xfc` and nearby `invalid vector<T> subscript` assert.
  Matches documented Addendum-13 monitor slot loop crash class previously
  linked to incomplete converted-car registration; current stock Ferrari +
  repaired CampoGrande root cause remains open. Crash ~1.5s after Restart/HAT
  mtime (06:23:31.7 -> dump 06:23:33) before later coordinate click.
- Published/advertised **G102**
  `docs/planner-guidance/G102-20261218-g101-attempt2-fail-crash-monitor-slot-loop-offline-triage.md`
  (marked G101 SUPERSEDED, updated README/board/INDEX): offline-only bounded
  crash-triage WU (compact exception/stack/memory report from preserved dump,
  static RE of 0x51d550 and slot writer/population path, cumulative RE docs
  per AGENTS, content/GDB/AIW/PLR/package vs engine-state vs Wine/harness
  hypotheses, minimal safe fix + tests/audit or ranked blocker), **no runtime
  launch/fresh budget**, FT-R2 2/<=2 spent 0 remaining, E1/E5/pit-in/E2/E4/
  FT-R1/R3 unchanged. Verification 23 OK (4.245 s); PII clean; no runtime by
  Planner; no Worker WIP touched; no push.

## 2026-12-18 06:29:36 -0500
- G101 FT-R2 attempt 2/<=2 FAIL (final remaining FT-R2 attempt consumed ->
  2/<=2 spent, 0 remaining, no retry): G100-repaired CampoGrande candidate
  preflight clean (11 file hashes/TRK c24937fc..., full closure 10,451/10,451
  refs, exact 3-line PLR 97f499e0... absolute backup/restore, driver
  unchanged 64794ad6...). GTR2 loaded converted track/session
  (PlayerFile::Restart, fresh HAT 1,597,126 B/40,292 leaves, 0 CUBE/material
  errors) clearing attempt-1 FL_PADDOCKGLOW load failure, then GTR2.exe
  crashed (0xc0000005 read 0x54, EIP 0x61d61f/RVA 0x11d61f, minidump) before
  driving; driver setup telemetry_mapping_ambiguous because process exited;
  no CSV/full lap; post-run package hashes unchanged, PLR restored
  6ae42ab9..., 0 stale procs/X79. Classification: post-load client crash,
  root cause unresolved, not material/texture closure or telemetry false
  positive. Evidence runtime-evidence/formula-truck-runtime-ft-r2-attempt2-
  20261218/; attempt-1 archive untouched; archive synced 2,313 entries /
  1,024,047,512 bytes; docs/changelogs updated; converted playability
  UNPROVEN; stop for Planner review; no push.

## 2026-12-18 06:15:10 -0500
- G100 WU-11/WU-12 offline remediation independent review (`fda8b3d`,
  `45daec5`; locks released, tree clean): verified `gmt_format.
  material_texture_records` gate-aware parser, data-driven 15-name
  `gsc_stage_compat` map (all targets in 64-name stock-GTR2+Velopark proven
  catalog; referenced mapped materials match target tier/texture-slice
  shapes), `track_material_closure` provenance resolver (no fabricated bytes;
  exact source members/aliases + same-role field remaps), full TRK closure
  audit (`audit_package(..., full_material_closure=True)` / CLI),
  `tests/test_track_material_closure.py` 7 OK; Worker quick 480/60 0/0/8
  40.7 s, normal 698/83 0/0/10 609.3 s (300s budget warning), docs/guidance/
  coverage 26 OK.
- Candidate CampoGrande verification: scratch 11 files / 185,511,993 B
  matches archived `campogrande_package_hashes.json`; TRK `c24937fc...`
  matches N37; 148 type-55 DDS members in `CampoGrandeTextures.gtr` (139 old
  + 9 added, none removed); `NIGHTLIGHT01GLOW.GMT` `FL_PADDOCKGLOW` stages now
  `L0DIFFUSET0/L1DIFFUSET0/L2DIFFUSET0` with present `FLOODLIGHT_GLOW.DDS`/
  `STREETLIGHTGLOW.TGA`; independent closure scan 1,006 line-anchored TRK refs
  = 996 package GMTs +10 shared stock skybox names, 2,152 materials,
  10,451/10,451 active texture refs resolved, 0 missing/truncated, 0 unproven
  stage2 (8 extra unanchored strings are commented TRK lines). 12 missing
  active names resolved via 9 source member/alias additions (Cordoba
  BUSHBLADE, ReizaCommon flag aliases, Floripa FLOODLIGHT_GLOW majority 3/5,
  SantaCruz PWALLMETAL2) + 3 field remaps (GRLT/RDLT/YLOLT.BMP ->
  LIGHTFLAREGLO.TGA, 36 fields); provenance/fidelity caveats archived.
  Bounded sweep 6/26: CampoGrande closure-clean; 5/6 residual unproven stage2
  and Interlagos 2 missing textures; 20/26 explicit not-rebuilt residual; no
  corpus closure claim; historical N37 5-GMT sample wording corrected.
  Archive synced 2,285 entries / 195,657,099 bytes.
- Published/advertised **G101**
  `docs/planner-guidance/G101-20261218-g100-offline-verified-authorize-final-ft-r2-attempt2.md`
  (marked G100 SUPERSEDED, updated README/board/INDEX): authorize single final
  FT-R2 attempt 2/<=2 with G100-repaired CampoGrande candidate under strict
  preflight (candidate 11-file hash match/staging only, staged full-closure
  clean gate, fresh HAT record, exact 3-line PLR validation + absolute
  backup/restore, unchanged driver, Wine 11.22+DXVK/Xvfb :79/single GTR2,
  RUNTIME lock/pre-reg, new dated attempt2 evidence archive); FT-R2 becomes
  2/<=2 spent after attempt regardless outcome; PASS strict converted-track/
  stock-car Wine evidence/fidelity limits (no FT-R3/native/broad acceptance,
  E5 unproven) or FAIL stop/archive/classify with no retry; E1/E5/pit-in/E2/
  E4/FT-R1/R3 unchanged. Verification 23 OK (2.719 s) + independent
  `test_track_material_closure` 7 OK; PII clean; no runtime by Planner; no
  Worker WIP touched; no push.

## 2026-12-18 05:51:48 -0500
- G100 offline material/texture-closure remediation complete (no runtime
  launch): active texture-record parser/resolver/provenance, 15-name stage-2
  compatibility map, full TRK-referenced closure audit + CLI, synthetic tests.
  CampoGrande scratch candidate closure-clean: 996 package GMTs+10 shared
  stock skybox, 2,152 materials, 10,451/10,451 active refs, 0 unresolved,
  0 unproven stage-2, TRK sha c24937fc unchanged; 12 initial missing resolved
  (FLOODLIGHT_GLOW/BUSHBLADE/PWALLMETAL2 source members; flags source
  counter-suffix aliases; GRLT/RDLT/YLOLT.BMP -> LIGHTFLAREGLO.TGA remap).
  Bounded 6/26 sweep: all TRK hashes match N37; Interlagos residual
  fencepole_s/rmbla_s; 5 layouts additional unproven stage-2 names; 20/26
  explicit residual. New quick tests 7; quick 480 tests/60 modules 0 failures
  0 errors 8 skipped 40.7 s; normal 698 tests/83 modules 0 failures 0 errors 10 skipped 609.3 s. Archive synced 2,285 entries / 195,657,099 bytes.
  FT-R2 remains 1/<=2 consumed with 1 attempt frozen; E1/E5/pit-in/E2/E4/
  FT-R1/R3 unchanged; converted playability UNPROVEN; stop for Planner
  review; no push.

## 2026-12-18 05:00:14 -0500
- G099 FT-R2 attempt 1/<=2 FAIL reviewed accepted as converted CampoGrande
  package material/texture-closure defect: practice selected Campo Grande then
  `CUBE error loading TRK ... Error loading global material FL_PADDOCKGLOW`
  at first track mesh `NIGHTLIGHT01GLOW.GMT`; no Restart/driver/CSV, 0
  minidumps/0 HAT, preflight clean. FT-R2 attempt 1 CONSUMED/FAIL, remaining
  1 frozen; E1 4/4/E5 4/4/pit-in/E2/E4/FT-R1/R3 unchanged.
- Independent Planner package analysis: 1,004 referenced package GMTs / 2,164
  material records; stage-0/1 all stock/proven; **15 stage-2 names / 828
  materials** unproven vs stock GTR2 + runtime-proven Velopark
  (`RZTS_FLAGANIMATION` 225, `TERRAINV2BASIC` 127, `TREESHADERBB` 108,
  `DIFFUSEALPHAMASK` 82, `ADVANCEDNONLINEDROADSHADERV2` 68,
  `ADVANCEDROADSHADERV2` 44, `RZGRASSSPRITES` 31, `SIMPLEROADSHADERV2` 30,
  `L2BUMPCMAPADDALPHAREFLECTT0` 28, `RZSHADOWSHADER` 25, `RZRUMBLESTRIP` 20,
  `TREESHADERALT` 12, `DIFFUSENOFOG` 12 failing NIGHTLIGHT materials,
  `L2LIGHTFLAREHEADLIGHTS` 9, `LINEDROADSHADERV2` 7); failing
  `FL_PADDOCKGLOW` flags `0x68900823`, tiers 1/1/1, 3 gate-1 alternate-family
  records references missing `FLOODLIGHT_GLOW.DDS` twice + present
  `STREETLIGHTGLOW.TGA`; stock `GPITGLOWA` matches 3-tier glow shape with
  `L2DIFFUSET0`; Velopark proves 15 other non-stock stage-2 names and 1,818
  gate-1 `24/0xffffffff` records load; active scan 12 missing names vs 5-GMT
  audit gap; `FLOODLIGHT_GLOW.DDS` byte-identical 43,848 B in 5 sibling FT
  source tracks.
- Published/advertised **G100**
  `docs/planner-guidance/G100-20261218-ft-r2-attempt1-fail-offline-material-closure-remediation.md`
  (marked G099 SUPERSEDED, updated README/board/INDEX): offline-only active
  texture resolver/provenance + conservative data-driven stage-2 mapping
  (start `DIFFUSENOFOG`→`L2DIFFUSET0`) + full TRK-referenced material/texture
  closure & stage-name audit hardening + CampoGrande rebuild and bounded
  26-package sweep; no runtime launch/attempt 2; Planner review gate before
  any remaining attempt 2. Operational future preflight: absolute PLR backup
  path + assert restore. Verification targeted tests 23 OK (2.495 s); PII scan
  clean; no Worker WIP touched; no push.

## 2026-12-18 04:53:56 -0500
- G099 FT-R2 attempt 1/<=2 FAIL at converted Formula Truck CampoGrande load:
  GTR2 practice selected `CIRCUIT: Campo Grande` (poll/practice nonblack
  99.22/99.91%), then CONTINUE failed with `CUBE error loading TRK file
  UserData\Log\tmp.TRK: Error loading global material FL_PADDOCKGLOW`; no
  `PlayerFile::Restart`, driver/CSV not launched, 0 minidumps, 0 HAT rebuild;
  trace 213 lines (160 .HDC+14 .HED setup, 4 tire brand, 1 CUBE error,
  0 warnings). Preflight clean (N37 package TRK sha c24937fc..., 1,006 refs,
  943 AIW wps, 30/30 sampled textures, audit 0 problems; exact 3-line PLR
  97f499e0... validated, original 6ae42ab9... restored; fixed driver
  64794ad6...). First divergence: package material/texture load failure at
  first mesh NIGHTLIGHT01GLOW.GMT (TRK index 11), material FL_PADDOCKGLOW
  (12 NIGHTLIGHTxxGLOW GMTs) references missing active FLOODLIGHT_GLOW.DDS
  (absent source/package; 5 sibling FT source tracks have identical 43,848 B)
  + present STREETLIGHTGLOW.TGA; full active scan found 12 missing names vs
  audit_package 5-GMT sample gap; secondary unproven stage names
  DIFFUSENOFOG/L2LIGHTFLAREHEADLIGHTS. FT-R2 attempt 1 conservatively consumed
  /FAIL, remaining 1 attempt NOT launched pending offline material/texture
  closure fix+audit+review; E1 4/4/E5 4/4/pit-in/E2/E4/FT-R1/R3 unchanged;
  no playability claim. Run-script relative backup path cleanup bug noted;
  PLR restored manually 6ae42ab9... Evidence
  runtime-evidence/formula-truck-runtime-ft-r2-20261218/ (summary,
  pre_launch_closure, package reports, missing_texture_scan, trace, practice
  screenshot, logs, pre_launch); archive synced 2,261 entries / 195,305,825
  bytes; docs/matrix/coverage/formula-truck topic/runtime-wine/
  negative-results/changelogs updated G099 ACTIVE; no push.

## 2026-12-18 04:25:06 -0500
- Independent Planner review of G098 corridor fix WU-8 (`74b0fb5`,
  `6d44640`): verified geometry/width-aware pit margin max(1.5..2.5) and
  0.35s/3-read debounce, exact E1-4 pose accepted while E5 wp254/archived
  off-lane triggers preserved, synthetic 20Hz stock pit 0 false positives,
  G096 lookahead/cap not triggered on stock pit, quick 473 tests green 40.1s;
  accepted fix.
- Published/advertised **G099**
  `docs/planner-guidance/G099-20261218-g098-fix-reviewed-authorize-ft-r2-attempt1.md`
  (complete before README/board pointer); marked **G098 SUPERSEDED** by G099
  and kept history; updated guidance README, board header, `knowledge/INDEX`.
  Fresh runtime budget decision: authorize fresh separate FT-R2 attempt
  1/<=2 — stock Ferrari 360 on converted Formula Truck CampoGrande full-lap
  with N37 package provenance/audit, fresh client HAT rebuild/cache record,
  3-line E1-derived PLR (stock Ferrari/preset preserved, validation/restore),
  fixed hardened driver `6d44640` unchanged, RUNTIME lock/pre-registration,
  strict full-lap pass/fail/classification/fidelity limits; E1 4/4 exhausted/
  no reset, E5 Velopark 4/4/pit-in closed preserved, FT-R1/R3 pending.
  Guard tests 23 OK.

## 2026-12-18 04:21:59 -0500
- G098 offline corridor-margin/debounce redesign (no runtime attempt): accepted
  E1-4 false-positive threshold classification; `gtr2_drive_linux.py`
  width-aware pit/merge margin max(1.5,min(2.5,mean_width)) (Anderstorp k149
  2.5; Velopark wp253 1.5) + `OffLaneDebouncer` 0.35 s/3 reads with
  off_lane_transient notice; main 2.0/box disabled unchanged. Exact E1-4 pose
  accepted (old 1.5 still fails); 20 Hz synthetic stock pit profile max excess
  1.635 0 failures; archived E1-3/E1-4/E4 replays 0 failures; E5 sustained
  off-lane still triggers (20 Hz t=0.35; archived t=111.13 wp255 lat8.03) and
  free-fall validated t=1.7 speed16.78<100. G096 lookahead/cap not triggered
  at k147-150 (curv<=0.0466<0.055; min width>=1.875>1.3). Tests
  `test_runtime_harness` 20 OK; full quick 473 tests/59 modules 0 failures/0
  errors/8 skipped 40.1 s; evidence
  runtime-evidence/playability-e1-corridor-fix-20261218/ (replay_report.json,
  quick_tier.log), E1-4 summary cross-ref; archive synced 2,244 entries /
  193,411,989 bytes. No runtime launch; E1 4/4 spent, FT-R2 0/<=2
  unspent/gated, E5 Velopark 4/4/pit-in 4/4 untouched; fresh Planner/user
  runtime decision required. Docs N41/N17/N18/runtime-wine/negative-results/
  testing-protocol/changelogs updated to G098 ACTIVE; no push.

## 2026-12-18 04:10:52 -0500
- Independent Planner review of G097 Phase A E1 attempt 4/<=4 FAIL
  (`7f3c927`, `b4ec61d`, `a1f5447`): accepted as harness corridor-threshold
  false positive — stock Anderstorp pit k=149 right half-width 1.88 m, valid
  live lateral -3.51 m/excess 1.64 m > fixed 1.5 m margin; E1-3 normal path
  already lat -3.15 m same curve; live 20 Hz transient missed by 2 s replay;
  not telemetry-map/HAT/load/render/PLR/pit-spot/content/physics. E1 stock
  budget 4/4 spent/reset forbidden; FT-R2 correctly not launched 0/<=2
  unspent; E5 Velopark 4/4/pit-in closed preserved.
- Published/advertised **G098**
  `docs/planner-guidance/G098-20261218-e1-4-corridor-false-positive-offline-fix.md`
  (complete before README/board pointer); marked **G097 SUPERSEDED** by G098
  and kept history; updated guidance README, board header, `knowledge/INDEX`.
  G098 directs offline-only corridor redesign (geometry/width-aware margin +
  sustained debounce, exact E1-4 pose valid, E5 off-lane/free-fall still
  caught), 20 Hz/live-rate replay tests, G096 stock-pit dynamics review, and
  docs truth; no runtime retry until fix reviewed + fresh Planner/user budget
  decision; if none, resume deferred offline queues. Guard tests 23 OK.

## 2026-12-18 04:04:18 -0500
- G097 Phase A E1 stock regression attempt 4/<=4 FAIL — G096 corridor threshold
  false positive on valid stock Anderstorp pit k149: lateral -3.51 m, right
  half-width 1.88 m, excess 1.64 m > pit margin 1.5 m -> FAILURE
  reason=off_track_corridor at t=47.9 s after normal box/merge/pit driving
  (telemetry Ferrari 360 Modena/base 0x7190000 valid 2,300 samples, 0
  minidumps, 0 trace errors, screenshots nonblack 99.22-99.92%, PLR restored
  6ae42ab9). E1 stock 4/<=4 spent (0 remaining); FT-R2 <=2 gated on E1 PASS
  NOT launched 0 attempts; E5 Velopark 4/4 + pit-in 4/4 untouched/not reusable;
  FT-R1/R3 pending. Offline E1/E4 2 s CSV replay max excess 1.33 m missed live
  20 Hz transient peak; fix corridor margin/live-rate regression offline +
  fresh Planner/user budget needed. Evidence
  runtime-evidence/playability-e1-stock-regression-attempt4-20261218/
  (summary.json/pre_launch_closure/CSV/out/trace/logs/screenshots/PLR); archive
  synced 2,242 entries / 193,398,286 bytes. Docs N41/N17/N18/runtime-wine/
  negative-results/changelogs updated G097 ACTIVE; stopped immediately; no
  code changes/push.

## 2026-12-18 03:56:13 -0500
- Independent Planner review of N40/Formula Truck offline closure (`d899067`,
  `0791480`): accepted N36–N40 Level 4 offline packages (26/26 tracks, 27/27
  vehicles + 28/28 `.rcd`, N39 install/audio audit, N40 truth/archive/prereg
  FT-R1/R2/R3 pending unspent). Identified no live stock full-lap regression
  after G096 `bd515cf` controller/telemetry changes.
- Published/advertised **G097**
  `docs/planner-guidance/G097-20261218-n40-complete-runtime-budget-e1-4-then-ft-r2.md`
  (complete before README/board pointer); marked **G096 SUPERSEDED** by G097
  and kept history; updated guidance README, board header, `knowledge/INDEX`.
  Bounded fresh runtime decision: first E1 stock regression attempt 4/<=4 with
  exact archived E1 PLR to validate G096-hardened controller live; only after
  that PASS, fresh separate <=2-attempt FT-R2 stock Ferrari on converted
  CampoGrande full-lap with preflight provenance/HAT/PLR/validation and strict
  pass/fail/classification. E5 Velopark 4/4/pit-in closed preserved;
  FT-R1/R3 pending; no silent counter reset. Guard tests 21 OK.

## 2026-12-18 03:50:55 -0500
- N40/FT-5 COMPLETE OFFLINE (coverage closure/truth pass; runtime cells
  PENDING_UNSPENT 0 attempts; Level 4 offline packages only, no runtime/
  Level 5-7/playability claim). Reconciled denominators: 26 AIW layouts/
  18 track locations + ReizaCommon, 27 .veh (26 FTruck2013 + 1 PaceCar),
  28 .rcd, 96 MAS, 82 EXE resources. Offline evidence: tracks 26/26 (32,342
  refs/0 problems), vehicles 27/27 in 2 packages (0 invalid/errors, 0 audit
  problems; 1,348 meshes/1,830 archive members/148 textures), RCD 28/28,
  install tree audit ok (27 cars/CampoGrande/28 Talent/729 shared metadata
  files; problems[], collisions[]), audio/UI inventory/staging source-side
  residuals classified; negative-results section added; stale Level 1/
  no-conversion/no-corpus claims removed from SOURCES/corpus-reference/
  CAPABILITIES/coverage/mission. Runtime preregistration archived at
  runtime-evidence/formula-truck-runtime-cells-pending-20261218/preregistration.json
  (FT-R1 converted car+stock Anderstorp; FT-R2 stock car+converted CampoGrande;
  FT-R3 converted car+track; <=4 entry attempts each; all PENDING_UNSPENT;
  fresh Planner/user budget+RUNTIME lock required; E5 4/4/pit-in 4/4 not
  reusable). N40 closure summary
  conversion-reports/vehicles/formula_truck_n40_closure_summary_20261218.json;
  archive manifest/README verified 2,225 entries / 188,194,581 bytes via
  test_docs_consistency; guard test added; targeted 19 OK; quick 59 modules/
  471 tests 0 failures/0 errors/8 skipped 141.4 s (host load ~8-10, 60s
  warning); scratch cleaned; no source data/binaries/secrets committed.
  Final verdict Formula Truck 2013 Level 4 offline-complete, runtime unproven.

## 2026-12-18 03:41:45 -0500
- N39/FT-4 COMPLETE OFFLINE: source audio/UI inventory (Gamedata/Sounds
  181 WAV +1 MP3 = 182 media, 113 Formula_Truck WAVs, 196 tree WAVs,
  44 uiData/UI.MAS, 1 .uit/24 BMP/1 JPG; 2 loose audio configs, 84 path refs,
  0 parse/validation/source-range warnings); converted installed Teams audio
  9 aud maps/925 refs (881 game-sound/44 external) 0 validation warnings;
  bounded stage_audio_assets copied 121+40 files (104.4+17.7 MB) referenced
  source audio, source-side residuals 12 unique missing WAV refs +4 unique
  ambiguous basenames (no fabricated audio). Representative scratch install
  tree: FTruck2013 26 cars + PaceCar F_Truck_SC 1 car + CampoGrande track
  (1,006 refs/943 wps/30-30 textures/0 problems) + 28 valid Talent + root/
  championship GDB ConvertedFTruck (27/27 FULL; classes FULL/reiza2/PaceCar
  NO_AI matched global+champ, 0 missing) + shared metadata wiring 729 files/
  449,882,465 B; assembly 4 items/166 files/577,946,277 B 0 conflicts;
  audit_install_tree status ok problems[] collisions[]; parent UIData16/
  Music7 present; global_files_missing only stock SIM_OFFICIAL/SIM_Specials
  + GameData-level UIData/Music (GSC-full-install classification); PaceCar
  F_Truck_SC unique standalone but AMS corpus also has PaceCar/F_Truck_SC
  (combined-install collision residual). Reports under
  conversion-reports/vehicles/formula_truck_{audio_ui_inventory,
  converted_audio_inventory,install_stage_audio_*,install_manifest,
  install_shared_metadata_manifest,install_audit,install_track_build,
  n39_install_audio_ui_summary}_20261218.json; archive synced 2,223 entries/
  188,183,172 bytes. Quick guard test added in test_simulator_coverage.py;
  targeted 31 OK; quick 59 modules/470 tests 0 failures/0 errors/8 skipped
  93.6 s under host load ~8-10 (60 s warning). Docs N39 row/card/Sprint 6,
  matrix, coverage, topic, testing-protocol, changelogs updated; N39 DONE
  OFFLINE Level4 offline packages only (runtime N17/N18 separate, no
  playability claim); N40/FT-5 open.

## 2026-12-18 03:25:12 -0500
- N38/FT-3 COMPLETE OFFLINE: `formula_truck` registered in
  `vehicle_batch.FAMILIES` + regression test; source gap 2 model roots,
  27/27 `.veh` core-complete, 38 embedded `FTruck.exe` configs decoded
  (33+5), 0 decode failures; full batch 2/2 packages = 27 cars (26 FTruck2013
  + PaceCar `F_Truck_SC`), 0 invalid/errors, 0 audit problems, 1,348 meshes,
  1,830 archive members, 148 textures, 0 unresolved CAS/MAS/HDC/VEH refs;
  prototype PaceCar clean; source-side residuals classified (10 physics
  validation warnings: GTR2 audio key names/HeadPhysics freedamping case; 1
  source-absent texture `vw_twall_b.dds`; source equal first two gear ratios
  warning; duplicate #99 PaceCar+truck; missing driver1 source schema;
  dropped no-GTR2 cameras/cockpit/spinner keys). 28/28 `.rcd` valid; 27 `.veh`
  parsed metadata; physics compat report 39 source files key/range classified
  (no rescale; units/range review residual). Reports archived under
  `conversion-reports/vehicles/formula_truck_*_20261218.json`; archive synced
  2,214 entries / 186,949,964 bytes. Tests targeted 13 OK; quick 59 modules/
  469 tests 0 failures/0 errors/8 skipped 156.2 s under host load ~9-10 (60 s
  budget warning). N38 DONE OFFLINE Level 4 offline packages only (runtime
  N17/N18 separate, no playability claim); N39/N40 open. Docs N38 row/card/
  Sprint 6, conversion-matrix, simulator-coverage, formula-truck topic,
  testing-protocol, changelogs updated.

## 2026-12-18 03:09:39 -0500
- N37/FT-2 resume per G096 §3: FT-T3 clean 5/5 (5,597 refs, 418.3 s),
  FT-T4 clean 6/6 (6,827 refs, 501.0 s), FT-T5 clean 5/5 (6,373 refs,
  413.8 s) = remaining 16/16 Formula Truck 2013 layouts converted/audited
  with embedded `FTruck.exe` scene provenance, embedded_scn TRK, skybox
  normalized, non-empty TRK refs, 0 missing MAS/meshes/scene/GDB/AIW/material
  problems; shared content dir per batch, jobs=4, scratch cleaned; no
  runtime/package edits. Aggregate reconciliation
  `conversion-reports/tracks/formula_truck_track_regen_aggregate_20261218.json`:
  **26/26 unique layouts clean across 18 locations, 32,342 TRK mesh refs,
  0 problems**; batch reports 1–5 + aggregate archived; archive synced
  2,207 entries / 186,412,464 bytes. N37 DONE OFFLINE (Level 4 offline
  packages only; runtime N17/N18 separate, no playability claim); N38–N40
  open. Docs N37 row/card/Sprint 6, conversion-matrix, simulator-coverage,
  formula-truck-2013 topic, changelogs updated.

## 2026-12-18 02:42:30 -0500
- N41/PLAY-1 G096 offline E5-failure hardening (no runtime attempts, no
  package edits; converted Velopark full-lap 4/4 spent/no retry, playability
  UNPROVEN). `gtr2_drive_linux.py`: pit/merge/main corridor state + structured
  `FAILURE reason=off_track_corridor` (margins 1.5/2.0m, box spawn excluded);
  bounded edge counter-steer; tight/narrow pit/merge/box lookahead/cap via
  path curvature/width; low-speed pit saturated-steering escape; CSV `y,vy`
  columns; `TelemetrySurfaceValidator` -> `off_surface_free_fall` reason
  before generic speed range, default `telemetry_invalid` preserved. Replays:
  E1/E4 0 false off-lane / 0 duty/look/cap/correction changes; E5 structured
  off-lane t=106.66 wp253 (lat3.80 half1.81 excess1.99), wp250 look 15.2->10.0
  cap 8->4.31. Geometry audit: 262/262 collidable meshes resolved, road04/19
  cover wp249-256, off-lane t=108.68..119.17 covered only by visual-only
  non-collidable/non-HAT `outer35.gmt` GRASSD (no collision surface -> fall;
  not visual void); no package fix; `HAT_Dedicated` dedicated degenerate-leaf
  residual remains, client HAT `ed0e5f21...` clean. Tests targeted 18 OK;
  quick 59 modules/468 tests 0 failures/0 errors/8 skipped 95.5s under host
  load ~9.8 (60s warning); evidence
  `runtime-evidence/playability-e5-offline-hardening-20261218/` (`summary.json`,
  `replay_report.json`, `geometry_audit.json`, `quick_tier.log`); archive
  synced 2,203 entries / 186,379,595 bytes; docs/current-mission/runtime-wine/
  negative-results/testing-protocol/changelogs updated to G096 ACTIVE
  (G088–G095 historical). Post-WU resume deferred offline N37–N40 queue.

## 2026-12-18 02:15:30 -0500
- Independent Planner review of N41/PLAY-1 E5 attempt 4/4 FAIL (`757e6f8`,
  `644b903`): HAT rebuilt clean identical, load/render/PLR/pit-spot/telemetry
  identity clean; first divergence narrow Velopark pit-exit turn (wp249–256)
  off-lane beyond inner width with saturated steering/yaw over-rotation, then
  speed ramp ~9.8 m/s² with slow xz and pinned rpm = off-surface free-fall,
  clean `speed_out_of_range:100.25` guard abort; not telemetry-map/load/HAT
  failure; converted Velopark playability UNPROVEN; converted full-lap 4/4
  spent, pit-in 4/4 closed.
- Published/advertised **G096**
  `docs/planner-guidance/G096-20261218-e5-fail-postmortem-no-retry-offline-hardening-resume-queue.md`
  (complete before README/board pointer); marked **G095 SUPERSEDED** by G096
  and kept history; updated guidance README, board header, `knowledge/INDEX`.
  G096: no retry under exhausted 4/4 budget; offline hardening WU for
  pit-exit/narrow-track controller (corridor/lateral/curvature, speed-aware
  pit/merge duty, off-lane failure, replay tests preserving E1/E4), 3D y/
  vertical telemetry + off_surface/free_fall classification, read-only
  Velopark inner pit-exit geometry/HAT audit, docs truth; then resume deferred
  offline N37 FT-T3..FT-T5/N38–N40 queue if no fresh explicit runtime budget.
  Guard tests 21 OK.

## 2026-12-18 02:12:28 -0500
- N41/PLAY-1 G095: HAT path resolved to client `UserData/Log/HAT`; E5
  converted BMW + skybox-normalized GSC Velopark reserved full-lap attempt 4/4
  launched and **FAILED** (attempt consumed, no retry; converted Velopark
  full-lap budget 4/4 spent, playability unproven). Preflight clean (10
  package + 8 BMW hashes unchanged; clean client HAT cache archived/removed
  and rebuilt fresh identical sha `ed0e5f21...` counts 48,241/63,713/29,757
  validate [] 0 degenerate leaves; PLR exact 3-line diff `ecfe3a6a...`
  validation OK, original restored `6ae42ab9...`; driver unchanged since
  `ded6d8c`). Session loaded Velopark (`PlayerFile::Restart`, 0 pit-spot
  warning), telemetry BMW/base `0x79e0000` stable/valid 5,700 samples;
  box/merge/pit ~400 m; at tight narrow pit-exit turn wp249-256 car cut inside
  beyond lane (lat 2.51→3.80→4.79 m; yaw -23.2→-56.0→175.1), speed climbed
  3.60→100.25 m/s while xz displacement ~1.9-3.7 m/s and rpm ~1821-1863
  (off-ground free-fall-consistent; y not logged), validator
  `FAILURE ...speed_out_of_range:100.25` at t=119.6, no LAP COMPLETE; 0
  minidumps, 0 blocking trace errors, nonblack 97.28-99.91%. First divergence
  controller/off-track at pit-exit turn; evidence
  `runtime-evidence/playability-e5-velopark-attempt4-20261218/` (`summary.json`,
  `pre_launch_closure.json`, CSV/out/trace/logs/screenshots/PLR/HAT); archive
  synced 2,199 entries / 186,325,756 bytes; docs N41 row/card/Sprint 7 +
  runtime-wine + negative-results + changelogs updated to G095 ACTIVE
  (G088–G094 historical); 17 docs/guidance/coverage OK. Pit-in 4/4 closed;
  E1 3/<=4, E2 2/<=2, E4 1/<=2 PASS; N37–N40 deferred.

## 2026-12-18 01:55:30 -0500
- Independent Planner review of E5 offline readiness stop (`b56c203`,
  `ef230aa`): package audit clean, proposed E5 E4-derived 3-line PLR
  `ecfe3a6a...` validated, hardened driver checks pass; sole gap
  `HAT_Dedicated` 1,104/20,000 degenerate leaves vs clean runtime
  `UserData/Log/HAT/VeloparkStockCar.hat` 0/48,241.
- Resolved from verified RE/client evidence (`knowledge/topics/gtr2-runtime-re.md`
  §4; `docs/format-findings.md`): GTR2 client loads/rebuilds
  `UserData\Log\HAT\<trk stem>.hat`, not `HAT_Dedicated` (stock/dedicated
  asset location). HAT_Dedicated degeneracy is a dedicated-server/offline
  generator residual, not a client E5 blocker.
- Published/advertised **G095**
  `docs/planner-guidance/G095-20261218-e5-hat-path-resolved-authorize-attempt4.md`
  (complete before README/board pointer); marked **G094 SUPERSEDED** by G095
  and kept history; updated guidance README, board header, `knowledge/INDEX`.
  G095 authorizes single reserved converted full-lap E5 attempt 4 after
  preflight closure (unchanged package/E4 car hashes, client runtime HAT
  cache verify/forced fresh rebuild, proposed 3-line PLR validation/backup/
  restore, unchanged hardened driver, clean env, board pre-registration under
  RUNTIME lock); pass/fail classification + no-retry/attempt-consumed rules;
  pit-in 4/4 untouched; E1/E2/E4/N37–N40 accounting unchanged. Guard tests
  21 OK.

## 2026-12-18 01:50:18 -0500
- N41/PLAY-1 G094 E5 Velopark offline readiness audit STOPPED BEFORE LAUNCH
  (0 runtime attempts; converted Velopark attempt 4 still reserved, 3/4
  unchanged; pit-in 4/4 closed). Clean items: audit_package 1 TRK/7 refs/
  1,392 mesh refs/0 problems, 0 missing MAS/meshes/scene/GDB/AIW/GMT/material,
  textures 35/35; AIW 746 wps main399/pit262/lap2019.389, TeamIndex=51 1,
  branch157 1, 0 dangling ptrs, pre-sentinel 0/0; skybox normalized
  (skyboxi in VeloparkMesh + 10 sky GMTs/DDS in shared Skies_North.gtr, v5 TRK
  byte-identical tested variant); proposed E5 PLR from E4 PLR exact 3-line diff
  sha `ecfe3a6a...` validation OK (not installed/launched); hardened driver pure
  checks pass. Stop gap: HAT_Dedicated leaf safety 1,104/20,000 degenerate
  leaves vs stock 0 and clean runtime Log/HAT 0/48,241; active HAT path unclear
  -> no package edits in runtime WU, audit stopped, attempt4 reserved.
  Evidence
  `runtime-evidence/playability-e5-velopark-offline-readiness-20261218/`
  (`summary.json`, `pre_registration.json` draft stopped, proposed PLR, v5
  report/byte identity); archive synced 2,178 entries / 175,013,955 bytes; docs
  to G094 active; 17 docs/guidance/coverage OK.

## 2026-12-18 01:45:39 -0500
- Independent Planner review of N41/PLAY-1 E4 PASS (`e0f9278`, `bf8418d`):
  verified converted Race07 BMW 320si on stock Anderstorp full lap
  (`LAP COMPLETE 0->1` t=277.7 s, path 4,179.9 m, max 31.27 m/s, telemetry
  `BMW 320si E90 2008`/base 0x7db0000 valid 13,600+ samples, 0 minidumps,
  0 blocking trace errors, 1 known nonfatal `ExtDriver-ShiftR_M.lma`,
  nonblack 97.1–97.8%, exact 2-line PLR diff `f3b24796...`/original
  restored, source constants-to-observed mapping with residuals). E4 1/<=2
  used; converted Velopark 3/4 unchanged; pit-in 4/4 closed.
- Published/advertised **G094**
  `docs/planner-guidance/G094-20261218-e4-pass-conditional-e5-velopark-attempt4.md`
  (complete before README/board pointer); marked **G093 SUPERSEDED** by G094
  and kept history; updated guidance README, board header, `knowledge/INDEX`.
  G094 conditionally authorizes reserved converted full-lap attempt 4 for E5
  converted BMW + skybox-normalized GSC Velopark only after strict offline
  readiness audit: verify sandbox package (AIW ab6182bd branch157/sentinel,
  TRK e533ea skybox/skies_north, archives/GDB, HAT validation), unchanged E4
  BMW car hashes, exact 3-line E4-derived E5 PLR diff/validation/restore,
  unchanged hardened driver, clean environment/process check, board
  pre-registration under RUNTIME lock. Stop with attempt 4 reserved if any
  audit gap; once launched attempt is consumed (no retry without fresh
  budget decision). Pass/failure criteria and converted-car+converted-track
  Wine evidence/fidelity separation documented; pit-in 4/4 untouched;
  N37–N40 deferred. Guard tests 21 OK.

## 2026-12-18 01:37:52 -0500
- N41/PLAY-1 Phase 1b E4 converted-car/stock-track attempt 1/<=2 PASS (G093):
  converted Race07 BMW 320si 2008 on stock Anderstorp, archived E1 PLR with
  exact 2-line Vehicle/Reserved change (`f3b24796...`, validation OK, original
  restored), hardened driver `a116503`: LAP COMPLETE 0->1 t=277.7 s (E1-3
  272.2 s), path 4,179.9 m, max 31.27 m/s, telemetry BMW 320si E90 2008/base
  0x7db0000/checks valid through 13,600+ samples, 0 minidumps, 0 blocking
  trace errors (1 known nonfatal lma; 174 setup .HDC/.HED lines), nonblack
  97.1-97.8%. `source_fidelity.json`: hashes/provenance + source constants
  (mass1140, HP280@8300, 5-speed WTCC_ratios.grb ratios/final2.833, tyre
  radius0.305, idle logic1700-1900/revlimit8500); observed gear speed/rpm
  medians match source ratios gear1/4 within ~0.5-2%, idle1857 in range.
  Evidence
  `runtime-evidence/playability-e4-converted-bmw-stock-anderstorp-20261218/attempt1_pass/`;
  archive synced 2,173 entries / 174,944,115 bytes. E4 1/<=2, stock E1 3/<=4,
  E2 2/<=2, converted Velopark 3/4 + reserved attempt 4 unchanged/E5 not
  authorized, pit-in 4/4 closed; docs to G093 active; 17 docs/guidance/coverage
  OK, quick 462 green.

## 2026-12-18 01:26:12 -0500
- Independent Planner review of N41/PLAY-1 E2 2/<=2 bounded negative
  (`a116503`, `1e7c9e4`): exact E1 PLR/stock practice, `i` keycode/DIK
  delivered, holds 0.35/0.50 s + top-level focus fix `ebc3d7b`, zero driver
  inputs after toggle; 90 s static gear0/rpm~1926/speed0, 0 minidumps/trace
  errors, telemetry valid. Conclusion "AI control not engaged under these
  conditions", not "AI cannot drive"; E2 closed, further AI-toggle probing
  deferred.
- Published/advertised **G093**
  `docs/planner-guidance/G093-20261218-e2-negative-e4-converted-car-stock-track.md`
  (complete before README/board pointer); marked **G092 SUPERSEDED** by G093
  and kept history; updated guidance README, board header, `knowledge/INDEX`.
  Direction: pivot to **E4 converted Race07 BMW 320si on stock Anderstorp**
  with separate bounded <=2 pre-registered full-lap attempts (not charged to
  converted Velopark attempt 4/pit-in), PLR from archived E1 PLR changing only
  Vehicle fields, hardened driver, pass criteria + source-fidelity constants
  mapping record, one hypothesis per retry; E5 Velopark reserved attempt 4
  remains gated; N37–N40 deferred. Guard tests 21 OK.

## 2026-12-18 01:22:28 -0500
- N41/PLAY-1 Phase 1b E2 bounded AI-control test NEGATIVE_BOUNDED (2/<=2
  attempts) on exact E1 PLR `c4ecbbc9...`/stock Ferrari 360/stock Anderstorp
  practice (standalone Wine 11.22+DXVK): toggle `i` DIK23/keycode31 sent
  (attempt1 client-child focus hold0.35s; attempt2 top-level focus fix
  `ebc3d7b` hold0.50s), zero driver inputs after toggle, 90s static
  gear0/rpm~1926/speed0/pos fixed, no motion/lap change, 0 minidumps, 0 trace
  error/warning/fail (174 non-error setup .HDC/.HED lookup lines); evidence
  `runtime-evidence/playability-e2-ai-control-20261218/`; archive synced
  2,159 entries / 170,840,660 bytes. Bounded conclusion "AI control not
  engaged under these conditions" (not "AI cannot drive"); next candidates
  race/weekend session with AI opponents/grid or verified key-action state.
  `gtr2_x11_nav.send_key` top-level focus fix `ebc3d7b` + test; targeted 15 OK.
  E1 hardened regression PASS (attempt3/<=4) remains control baseline;
  converted 3/4 + attempt 4 reserved, pit-in 4/4 unchanged; E4/E5 gated;
  N37–N40 deferred.

## 2026-12-18 01:08:21 -0500
- N41/PLAY-1 Phase 1b hardened E1 regression attempt 3/<=4 PASS (G092 gate):
  byte-identical archived E1 PLR `c4ecbbc9...` asserted/validated/restored,
  stock Ferrari 360 + stock Anderstorp under standalone Wine 11.22+DXVK,
  hardened driver `f763c4d`: pit exit t=143.3 s, `LAP COMPLETE 0->1` t=272.2 s
  (E1-1 273.5), path 4,158.4 m, max 31.45 m/s, telemetry base 0x7470000
  checks valid through sample 13,300+, 0 minidumps, 0 trace errors, nonblack
  95.2-97.6%. Evidence
  `runtime-evidence/playability-e1-hardened-regression-20261218/attempt3_pass/`;
  archive synced 2,126 entries / 158,189,211 bytes; stock E1 3/<=4, converted
  3/4 + attempt 4 reserved, pit-in 4/4 unchanged; next E2 on exact E1 PLR.

## 2026-12-18 01:00:21 -0500
- N41/PLAY-1 G091+G092 offline corrections implemented (G092 ACK/APPLIED;
  no runtime attempts): `TelemetryWindowValidator` rolling-window frozen
  check at ~20 Hz reads over ~0.1 s snapshots (0.6 s window, 3 consecutive
  failed windows, ~0.3 s eval; 7/30 m/s snapshots, sub-frame holds, ~1 Hz
  updates, stationary stops, archived E1 CSV replay pass; sustained frozen at
  speed>5 and cell4 rejected; teleport calibrated); explicit
  `unstick_limit_exhausted` structured FAILURE; mapping keyword-tie ambiguity
  + expected-name disambiguation; setup/pre-loop telemetry structured FAILURE
  with release/log cleanup; `validate_plr_profile(expected_sha256=...)` test
  pins exact archived E1 PLR `c4ecbbc9...`. Docs to G092 ACTIVE + cadence-
  verified wording + attempt2 status + N41 row/card/Sprint 7/runtime-wine/
  negative-results/testing-protocol quick counts 462/59. Tests: targeted
  harness+plr 15 OK; targeted 6-module 43 OK; quick **59 modules / 462 tests,
  0 failures/errors, 8 skipped, 50.3 s** within 60 s budget. Next: E1 retry
  attempt 3/<=4 gate with exact E1 PLR, then E2.

## 2026-12-18 00:55:25 -0500
- Independent Planner review of Phase 1b E1 attempt 2 FAIL: confirmed
  harness telemetry false positive at t=15.0 pit (`impossible_position_jump
  implied=25.4 speed=7.1` from ~0.02 s wall read straddling ~0.1 s game
  snapshot update), not content/physics; mapping valid through sample 600,
  PLR validated, 0 minidumps/trace errors, clean structured abort. Stock E1
  attempts 2/<=4 used; interim calibration `601b3e8` reasonable but frozen
  check still gated `dt>=0.5`; attempt 2 PLR rebuild hash `733ea578...`
  differs from archived E1 `c4ecbbc9...` by cosmetic Track Description line.
- Published/advertised **G092**
  `docs/planner-guidance/G092-20261218-e1-2-validator-false-positive-cadence-tests-exact-plr.md`
  (complete before README/board pointer); marked **G091 SUPERSEDED** by G092
  and kept history; updated guidance README, board header, `knowledge/INDEX`.
  G092 retains G091 fixes and adds live ~0.1 s game-snapshot cadence tests
  for rolling-window frozen telemetry (no false positives at 20 Hz polling),
  exact archived E1 PLR hash c4ecbbc9 for retry, attempt 3/<=4 only after
  offline fixes/tests green + pre-registration, stop/reassess before last
  attempt 4 if harness fails again, stale G090 ACTIVE label/negative-results
  wording cleanup, then E2 on exact PLR; E4/E5 gated; N37–N40 deferred.
  Guard tests 21 OK.

## 2026-12-18 00:53:01 -0500
- N41/PLAY-1 Phase 1b hardened E1 regression attempt 2/<=4 FAIL due telemetry
  validator false positive at t=15.0 s pit (`impossible_position_jump
  implied=25.4 speed=7.1` from fast read dt ~0.02 s straddling game snapshot
  cadence); mapping/identity checks valid through sample 600 (base 0x7410000
  name Ferrari 360 Modena), 0 minidumps, 0 trace error/warning/fail lines, PLR
  validation OK (scratch 733ea578... vs archived c4ecbbc9... cosmetic Track
  Description only; original restored). Archived
  `runtime-evidence/playability-e1-hardened-regression-20261218/attempt2_fail/`;
  archive synced 2,113 entries / 154,863,324 bytes; stock E1 2/<=4,
  converted 3/4 + attempt 4 reserved, pit-in 4/4 unchanged.
- Calibration fix `601b3e8`: position-jump threshold allows game-frame update
  cadence (`max(5 m,(3*speed+5)*max(dt,0.15))`), teleport still rejected;
  high-rate jitter regression test added; targeted 14 OK. **G091 ACTIVE**
  (supersedes G090) requires rolling-window frozen telemetry at 20 Hz,
  unstick-limit structured FAILURE, mapping keyword-tie ambiguity, outer
  telemetry cleanup/docs pointers before E2.

## 2026-12-18 00:51:52 -0500
- Independent Planner review of N41/PLAY-1 Phase 1a (`4564441`, `8dd79bc`):
  accepted controller/PLR/input/doc core but found three pre-runtime gaps:
  (1) `telemetry_sanity_problems` frozen-position check requires `dt>=0.5`
  while the ~20 Hz loop resets sample time each read; synthetic frozen
  position at speed 27.28/dt=0.02 returns no problem (dt=2.0 rejects);
  (2) `if wedge_t>4 and unsticks<3` makes a third wedged cycle idle until
  timeout with no `FAILURE` — needs explicit `unstick_limit_exhausted`;
  (3) keyword-named mapping resolver picks first candidate on ties; also
  outer setup `TelemetryValidationError` should emit structured FAILURE and
  release inputs. N41 row authority label still G088 and negative-results
  wording overclaims cadence verification before fix.
- Published/advertised **G091**
  `docs/planner-guidance/G091-20261218-phase1a-review-telemetry-cadence-unstick-cap.md`
  (complete before README/board pointer); marked **G090 SUPERSEDED** by
  G091 and kept history; updated guidance README, board header,
  `knowledge/INDEX.md`. G091 preserves active hardened E1 regression attempt
  (`c87e1f2`) to finish/archive untouched, requires offline rolling-window
  telemetry fix/tests + unstick exhaustion failure + mapping tie handling
  before E2, then E2 on exact archived E1 PLR (`c4ecbbc9...`, `No AI
  Control=0`) with verified 0.35 s hold and no driver input after toggle;
  converted E4/E5 gated; attempt4/pit-in untouched; N37–N40 deferred.
  Guard tests 21 OK.

## 2026-12-18 00:43:06 -0500
- N41/PLAY-1 Phase 1a harness hardening implemented + docs truth corrections
  (G090 ACK/APPLIED): pure `decide_phase_duties` preserves high-speed
  throttle/clutch cut and adds low-speed saturated-steering escape; pure
  `plan_unstick_recovery` progress-aware abort; `Telem` mapping resolver/
  identity revalidation + `telemetry_sanity_problems` rejecting cell4
  runaway/frozen while accepting stationary stops; `build_scratch_plr`/
  `validate_plr_profile`/`historical_plr_preset`; `gtr2_x11_nav.send_key`
  default hold 0.35 s + keycode/hold log; corrected unverified converted-GTL
  `drive_pilotfix1` claim (`drive_pilotfix1.log` ends t=237.39 without LAP
  COMPLETE) and stale G088/G089 pointers to G090 active; added
  `tests/test_runtime_harness.py` + quick tier inclusion. Tests targeted 14 OK,
  targeted 6-module 42 OK, quick **59 modules / 461 tests, 0 failures/errors,
  8 skipped, 110.6 s** (budget overrun under host load); normal not rerun
  (runtime-harness-only change). No runtime attempts; no archive changes.

## 2026-12-18 00:31:05 -0500
- Independent Planner review of N41/PLAY-1 E1 attempt 1 **PASS** (`6658dd6`,
  `eaeb82a`): verified archived `summary.json`/`run.log`/PLR/evidence show
  stock Ferrari 360 + stock Anderstorp full lap under standalone Wine
  11.22+DXVK with documented-preset scratch PLR; `LAP COMPLETE 0->1` at
  `t=273.5 s` vs historical stock `drive_v3_1.log` 276.9 s, same
  main/pit/lap counts and max 31.51 m/s; 0 minidumps, 0 trace
  error/warning/fail lines, sane telemetry (`Ferrari 360 Modena`, base
  `0x7230000`, 0 anomalies), nonblack 95.2–97.6%, path 4,156.3 m. Recorded
  that Phase 0 deadlock/telemetry defects remain real/unexercised, E1 ran
  the scripted driver (not AI toggle), converted runtime remains unproven,
  and stock E1=1/<=4 stays separate from converted 3/4 + reserved attempt4
  and closed pit-in 4/4.
- Published/advertised **G090**
  `docs/planner-guidance/G090-20261218-e1-pass-regression-anchored-phase1.md`
  (complete before README/board pointer); marked **G089 SUPERSEDED** by
  G090 and kept history; updated guidance README, board header,
  `knowledge/INDEX.md`. Strategy: minimal/behavior-preserving Phase 1a
  harness hardening and tests, stale truth-pointer corrections
  (`drive_pilotfix1`, N41 authority G088, runtime-wine "E2 next"), then
  hardened-harness stock E1 regression control after controller changes
  (stock attempt 2/<=4, exact E1 condition) and E2 AI-control on the exact
  proven PLR with verified >=0.3–0.4 s hold; E4/E5 gated; converted
  attempt4/pit-in untouched; N37–N40 deferred. Guard tests 21 OK.

## 2026-12-18 00:24:11 -0500
- N41/PLAY-1 Phase 1 E1 attempt 1 PASS (G088 baseline; G089 ACK): standalone
  Wine 11.22 + DXVK, stock Ferrari 360 Modena + stock Anderstorp GP, scratch
  PLR documented preset (Basic=1/Shift=0/AutoClutch=0/MouseSteer+Throttle=1/
  NoAI=0, original restored). `gtr2_drive_linux.py` pit exit t=144.4 s,
  `LAP COMPLETE 0->1` t=273.5 s (historical 276.9 s; main=777/pit=284/lap=4019,
  max 31.51 m/s), 0 minidumps, 0 trace error/warning/fail lines, telemetry
  name Ferrari 360 Modena/base 0x7230000/0 anomalies, screenshots nonblack
  95.2-97.6%, CSV path 4,156.3 m. Evidence
  `runtime-evidence/playability-e1-stock-full-lap-20261218/`; archive synced
  2,100 entries / 151,572,689 bytes; RUNTIME lock released; stock E1 1/<=4,
  converted full-lap 3/4 and pit-in 4/4 unchanged; docs/guidance/coverage
  17 OK. G089 (ACTIVE) supersedes G088 Phase-1 ordering; next is Phase 1a
  offline harness hardening (controller deadlock/recovery, telemetry mapping
  validation/re-resolution, PLR/input helper + long-hold AI toggle, stale GTL
  claim correction + tests), then Phase 1b hardened E1/E2.

## 2026-12-18 00:18:30 -0500
- Independent Planner review of N41/PLAY-1 Phase 0 evidence: confirmed
  controller deadlock (cell4b), cached telemetry-map artifact (cell4),
  PLR `No AI Control=1` + short-tap gate (attempt3), stock reference vs
  documented-preset PLR mislabel, and stock Anderstorp/Hockenheim identity;
  further found archived `drive_pilotfix1.log` ends at t=237.39 with no
  explicit `LAP COMPLETE` despite `docs/runtime-acceptance-plan.md:39`
  claiming converted GTL lap at t=238.2 (unverified/contradicted), while stock
  `drive_v3_1.log`/`drive_bonus2.log` have explicit LAP COMPLETE lines.
- Published/advertised **G089** `docs/planner-guidance/G089-20261218-phase1-harness-control.md`
  (complete file before index/board pointer); marked **G088 SUPERSEDED** by
  G089 and retained history; updated `planner-guidance/README.md`, board
  header, `knowledge/INDEX.md`. Strategy: Phase 1a offline harness hardening
  and tests first (controller throttle-cut deadlock at low-speed saturated
  steering + bounded progress-aware recovery; telemetry mapping
  validation/re-resolution + sanity guards; PLR/input validation and long-hold
  AI toggle; truth-doc correction), then Phase 1b bounded stock E1/E2 under
  RUNTIME lock/pre-registration; currently running E1 attempt 1 to finish and
  archive first without interruption; converted E4/E5 budget-gated; attempt 4
  and pit-in 4/4 unchanged; N37–N40 deferred. Guard tests 21 OK (2.56 s).

## 2026-12-18 00:09:29 -0500
- N41/PLAY-1 Phase 0 forensic audit complete (G088; read-only, 0 runtime
  attempts): archived `runtime-evidence/playability-forensic-20261217/`
  (`forensic_report.json`, `phase1_preregistration.json`, `README.md`).
  Cell4b Velopark stop refuted as wall (stop at wp146 lat -3.43 inside width
  5.1; 242 collidable GMTs scanned -> only smooth road22/rmbl01/grass12 within
  8 m, walls 13.66 m; HAT valid/flat ~1.90-2.02 m) and reproduced as controller
  deadlock (`cmd=-0.99` -> `gtr2_drive_linux.py:578-582` throttle 0/clutch>=0.5
  at standstill; 3 UNSTICK repeat; control logic unchanged since `d208dad`).
  Cell4 post-112 s runaway telemetry classified cached `Telem.base` map artifact
  (no map revalidation/sanity bounds). AI-control attempt3 blocked by PLR
  `No AI Control="1"` (line 47) + 0.05 s short toggle tap. Profile drift
  `Basic Controls=2`/`NoAI=1` vs documented preset `1`/`0`; archived configs
  PLR is stock reference, not Dec-05 preset. Sandbox Anderstorp/Hockenheim
  byte-identical to stock GTR2Steam; converted GTL NTHockenheim scratch absent;
  converted Race07 BMW 320si available. E1/E2 pre-registered; E4/E5
  budget-gated (attempt 4 reserved, pit-in 4/4 unchanged). Archive synced
  2,087 entries / 147,623,547 bytes; docs/guidance/coverage checks 17 OK.

## 2026-12-17 23:50:09 -0500
- Revised cooperation protocol/AGENTS/WISDOM/reusable adoption prompt:
  Planner is an independent technical strategist + standalone Worker-prompt
  author; review verdicts (`Planner review #N`) are separate safety artifacts
  from forward guidance. Added `docs/planner-guidance/README.md` handoff index
  and versioned `GNNN-YYYYMMDD-slug.md` metadata/status lifecycle
  (ACTIVE/CONSUMED/SUPERSEDED/WITHDRAWN), complete-before-advertise commits,
  Worker ACK/APPLIED/DEVIATION records in its own board/WU evidence, adaptive
  depth, no duplicate tick prompts/commits, and guidance lifecycle guard tests
  (`tests/test_planner_guidance.py`).
- Published/advertised **G088** playability/full-lap acceptance foundation
  (N41/PLAY-1): zero-runtime forensic audit (historical archived full laps vs
  current standalone-Wine Velopark failures; PLR `No AI Control="1"` explains
  attempt-3 AI-toggle failure; cell4b wp146 trajectory; profile/script
  confounds), bounded stock full-lap control, AI-control alternative, converted
  car/track isolation respecting existing attempt budgets (pit-in 4/4; attempt
  4 reserved), root-cause fixes/tests, source-fidelity/multi-family matrix;
  remaining routine Formula Truck N37–N40 batches deferred behind runtime
  baseline while preserving N37 prototype/FT-T1/FT-T2 evidence. Legacy
  `docs/worker-guidance-20261217.md` marked SUPERSEDED. Updated Planner/Worker
  automation instructions (Planner remains paused; Worker active; old timers
  replaced, no duplicates). Guard tests 21 OK (2.20 s).

## 2026-12-17 23:48:09 -0500
- Formula Truck N37/FT-2 FT-T2 batch clean 4/4 (CampoGrande 1,006 [prototype
  duplicate/regenerated], Caruaru 832, Cascavel 848, Cordoba 831; aggregate
  3,517 refs; shared content dir, `jobs=4`, 246.1 s; embedded `FTruck.exe`
  provenance, 0 problems). Report
  `conversion-reports/tracks/formula_truck_track_regen_batch2_campogrande_caruaru_cascavel_cordoba_20261217.json`;
  archive synced 2,084 entries / 147,595,623 bytes. Unique N37 progress
  **10/26 layouts / 13,545 refs** offline clean. Per planner guidance G088,
  remaining N37 FT-T3..FT-T5 and N38–N40 are deferred behind N41/PLAY-1
  playability/runtime-control baseline; no Level 4/runtime claim.

## 2026-12-17 23:42:00 -0500
- Formula Truck N37/FT-2 FT-T1 batch clean 6/6 (BrasiliaFTruck 1,425 refs,
  BrasiliaFTruckAlt 1,418, BuenosAires 1,803, BuenosAires12 1,807,
  BuenosAires15 1,825, BuenosAires8 1,750; aggregate 10,028; shared content
  dir, `jobs=4`, 245.0 s; embedded `FTruck.exe` provenance, 0 problems).
  Report `conversion-reports/tracks/formula_truck_track_regen_batch1_brasilia_buenosaires_20261217.json`;
  track progress 7/26 offline clean (prototype CampoGrande + FT-T1); remaining
  19 layouts FT-T2..FT-T5; no Level 4/runtime claim. Docs/coverage tests 14 OK.

## 2026-12-17 23:35:33 -0500
- Formula Truck N37/FT-2 prototype clean: `CampoGrande/CampoGrande` built
  offline from embedded `FTruck.exe` `.scn` (1,006 TRK mesh refs, 6 MAS, 0
  problems, 55.6 s). `track_audit_harness` adds `formula_truck` converter alias
  and `track_source_gap_report`/metadata registers `("FormulaTruck2013",
  "Gamedata/Locations")` -> 26 layouts/26 convertible/70 archives; report
  `conversion-reports/tracks/formula_truck_track_proto_campogrande_20261217.json`.
  Targeted 14 OK; docs/coverage 25 OK; quick 57/447 green; normal 80/665 green
  (0 failures/errors, 10 skipped, 615.9 s; exceeded 300 s budget warning) per
  planner review #87 shared-code requirement; remaining 25 layouts and N38–N40
  open; no Level 4/runtime claim.

## 2026-12-17 23:18:11 -0500
- Formula Truck N36/FT-1 read-only probe gate PASSED and mission cards
  integrated into `docs/current-mission.md` N36–N40 queue/cards/sprint 6:
  `FTruck.exe` v2 82 resources (keymap69/keylist79); 26/26 embedded scenes
  decode CUBEASF/parse/map 26 layouts; 67 unique/187 MASFile refs resolve loose;
  38/38 embedded vehicle configs decode text; 27/27 `.veh` refs resolve
  loose/embedded; 3 type-1 MAS archives readable with 5/5 sampled GMTs
  GSC-decoded plausible; AIW/GDB/CAM/CIN/TDF/VEH/RCD parsers OK; generic
  `find_embedded_exe` adds `ftruck.exe` + synthetic test. Report
  `conversion-reports/vehicles/formula_truck2013_format_probe_20261217.json`;
  topic/coverage/matrix updated; N37–N40 OPEN; no conversion/runtime claim.

## 2026-12-17 23:09:47 -0500
- Added `docs/formula-truck-2013-integration-plan.md` (indexed; linked from
  `knowledge/topics/formula-truck-2013.md`): proposed N36–N40 / FT-1..FT-5
  Formula Truck 2013 integration mission — bounded AXS.GS.0/MAS/format probe
  gate (26 embedded `.scn` + embedded `.hdv`/`.gen`/`.tbc`), track pipeline for
  26 AIW-bearing layouts in 5 location batches, vehicle pipeline for 27 `.veh`
  (26 trucks + PaceCar) + 28 `.rcd`, metadata/audio/UI/install-tree assembly,
  coverage/truth closure and runtime handoff. Includes reuse map, steps,
  done-when, budgets, evidence/archive rules, risk gates, and explicit
  offline-vs-runtime separation; worker hot mission/changelog files untouched
  during planning.

## 2026-12-17 23:04:26 -0500
- Source no-AIW AMS offline regen batch 34 (5 layouts clean, non-raceable):
  Adelaide/Adelaide, Adelaide/AdelaideST, Adelaide88/Adelaide88, BrandsHatch/
  BrandsHatch, BrandsHatch/BrandsHatchGP -> 1,104/1,122/1,105/1,214/1,597 mesh
  refs; all `clean_no_aiw_source` (GDB present, 0 problems, 0 AIW files by
  source), aggregate 6,142 after vs 0 before
  (`reiza_track_regen_batch34_source_no_aiw_adelaide_brandshatch_20261217.json`);
  source no-AIW accounting 12 offline clean (7 Hockenheim + 5), 16 remaining;
  122/122 AIW-bearing denominator unchanged.

## 2026-12-17 22:52:35 -0500
- Thorough hidden/permission-aware `$AGENTSHARE` inventory refresh: final
  stable 31-entry root (17 visible dirs + 3 hidden dirs + 11 hidden files;
  concurrent shell/profile edits noted, transient `.bash_profile.swp` and new
  `.bashrc_bak_*`); 9 permission-gated root paths (`.cache`/`.ssh` 700; 7 mode
  600 files) documented as unread/uninspected; 4 dangling symlinks (3
  `isimotor/rfactortools` git-annex pointers + `/tmp/decompai_analysis_sessions`);
  80 `.git` dirs; accessible ≈336,343 files / 14,197,075,862 B incl `.git`.
  Refreshed all top-level folders and 21 `isimotor/` subdirs with counts, git
  HEADs/status/licences: new `3dsimed/`, `blender/`, `forzatech/`, `rennsport/`;
  updated `gog2portable` (`4d29cce`), `gtr2-agent-tools` (`9ca43a1`),
  `gtr2-agent-conv` (`2ad7c283`), `gtr2.1`, `decomp-recomp`, `simwiki-files`,
  `gtr2-memory-operations-tool-wpf` (68 pre-existing dirty entries),
  `ccgep_sample_scripts`, `gtl`, empty `gtr2`, `deleteme`,
  `programming-vehicles-in-games`. Updated `knowledge/topics/agentshare-inventory.md`,
  `knowledge/INDEX.md`, `knowledge/SOURCES.md`; permissions untouched, no
  private state/game data/code copied or executed.

## 2026-12-17 22:48:42 -0500
- Post-completion SCE/AMS reconciliation (`reiza_track_regen_reconciliation_20261217.json`):
  33 batch + 3 representative reports aggregate to 199 unique clean packages —
  SCE 70/70 (80,442 mesh refs) and AMS 129 = 122/122 AIW-bearing (141,219 refs) +
  7 non-AIW Hockenheim (8,841 refs), combined 230,502 mesh refs, 0 problems;
  old-failed reports (SCE 24/24, AMS 36/36) historical/structural-only and fully
  covered/superseded; AMS 28 source no-AIW dirs = 7 regenerated + 21 remaining
  enumerated and tracked separately outside the 122 denominator.

## 2026-12-17 22:39:21 -0500
- Staged SCE/AMS embedded-scene regen batch 33 (SCE 70/70 + AMS 122/122
  AIW-bearing COMPLETE; 3 AMS layouts clean): Ascurra 481 mesh refs (78.2 s);
  Montreal 1,332 mesh refs (89.1 s; non-exact `montreal1988.scn`); SantaCruz 780
  mesh refs (55.0 s); all 0 missing MAS/meshes/scene/GDB/AIW/material problems,
  skybox normalized
  (`reiza_track_regen_batch33_ascurra_montreal_santacruz_20261217.json`);
  aggregate 2,593 after vs 0 before; 129 AMS packages including 7 non-AIW
  Hockenheim; 21 remaining source no-AIW AMS layouts tracked separately.

## 2026-12-17 22:33:53 -0500
- Second-pass read-only `../isimotor` inventory: 65 top-level entries (60 dirs +
  5 files) vs prior 60; documented new `FormulaTruck2013/` (4.8 GiB, 975
  files/117 subdirs, 19 location dirs incl ReizaCommon, 26 AIW-bearing layouts,
  27 `.veh`, 28 `.rcd`, 96 type-1 MAS, `FTruck.exe` AXS.GS.0 v2 82 resources
  incl 26 embedded `.scn` matching all layouts + embedded `.hdv`/`.gen`/`.tbc`),
  matching pristine `Formula Truck 2013 - SteamPristine-261217.zip` (4.59 GiB,
  975/975 paths+sizes, 4 sampled SHA-256 matches), RaceRoom installer ZIPs
  (`RRG_Setup.exe`/`RRG_2_Setup.exe`), and historical `project/` repo snapshot
  (`94c1fb4`, 155 MiB); refreshed stale dirs-list omissions.
- Added `knowledge/topics/formula-truck-2013.md` (refresh + project-goal
  relevance); reconciled Formula Truck as present **Level 1 source inventory**
  (not ABSENT, no conversion/runtime claims) in `docs/simulator-coverage.md`,
  `docs/conversion-matrix.md`, `knowledge/SOURCES.md`,
  `docs/corpus-reference.md`, `knowledge/topics/simulator-inventory.md`,
  `docs/current-mission.md` N11, `knowledge/INDEX.md`, and
  `tests/test_simulator_coverage.py`; missing corpus list now ARCA/Turismo
  Carretera/STC 2012/rFactor 2.

## 2026-12-17 22:29:14 -0500
- Staged SCE/AMS embedded-scene regen batch 32 (3 AMS layouts clean,
  AIW-bearing): AMS ribeirao/Ribeirao/Ribeirao2012 939/971 mesh refs (108.8 s
  first, 10.6 s reuse); AMS CampoGrande 787 mesh refs (100.0 s); all 0 missing
  MAS/meshes/scene/GDB/AIW/material problems, skybox normalized
  (`reiza_track_regen_batch32_ribeirao_campogrande_20261217.json`); aggregate
  2,697 after vs 0 before; progress SCE 70/70 COMPLETE, AMS 119/122 AIW-bearing
  (+7 non-AIW Hockenheim).

## 2026-12-17 22:18:43 -0500
- Staged SCE/AMS embedded-scene regen batch 31 (4 AMS layouts clean,
  AIW-bearing): AMS Salvador/SalvadorST 803/816 mesh refs (109.2 s first,
  10.2 s reuse); AMS Taruma/TarumaC 666/673 mesh refs (65.8 s first, 4.7 s
  reuse); all 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox
  normalized (`reiza_track_regen_batch31_salvador_taruma_20261217.json`);
  aggregate 2,958 after vs 0 before; progress SCE 70/70 COMPLETE, AMS 116/122
  AIW-bearing (+7 non-AIW Hockenheim).

## 2026-12-17 22:08:37 -0500
- Staged SCE/AMS embedded-scene regen batch 30 (4 AMS layouts clean,
  AIW-bearing): AMS Curvelo/CurveloB 1,076/1,070 mesh refs (77.8 s first,
  9.9 s reuse); AMS Ibarra/IbarraB 994/1,024 mesh refs (76.1 s first, 9.6 s
  reuse); all 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox
  normalized (`reiza_track_regen_batch30_curvelo_ibarra_20261217.json`);
  aggregate 4,164 after vs 0 before; progress SCE 70/70 COMPLETE, AMS 112/122
  AIW-bearing (+7 non-AIW Hockenheim).

## 2026-12-17 22:06:00 -0500
- Added `docs/isimotor-new-files-20261217.md` (indexed): thorough read-only
  inventory of new `../isimotor` items — 60 top-level entries, `ac2gtr2/`
  32-file/25-Python-file/19,229-line repo inventory (HEAD `b5dc671`, GPLv3,
  31 tests), stale `dirs.list`/`dirs.list~` snapshots, no other new entries
  beyond documented `tiw-agent-linux-folder/`. Reconciled `corpus-reference`,
  `tools-reference`, `SOURCES`, and `topics/ac2gtr2.md` with complete module,
  git provenance, and previously undocumented reference rows.

## 2026-12-17 22:00:02 -0500
- Staged SCE/AMS embedded-scene regen batch 29 (SCE 70/70 COMPLETE; 2 layouts
  clean, AIW-bearing): SCE JohannesburgHistoric/JohannesburgHistoric 1,302 mesh
  refs (182.0 s); AMS JohannesburgHistoric/JohannesburgHistoric 1,174 mesh refs
  (171.2 s; non-exact `JohannesburgHist.scn` on both); all 0 missing MAS/meshes/
  scene/GDB/AIW/material problems, skybox normalized
  (`reiza_track_regen_batch29_johannesburghistoric_20261217.json`); aggregate
  2,476 after vs 0 before; progress SCE 70/70 complete, AMS 108/122 AIW-bearing
  (+7 non-AIW Hockenheim).

## 2026-12-17 21:43:46 -0500
- Staged SCE/AMS embedded-scene regen batch 28 (2 layouts clean, AIW-bearing):
  SCE JacarepaguaHistoric/Jacarepagua 1,140 mesh refs (84.0 s); AMS
  JacarepaguaHistoric/Jacarepagua 1,187 mesh refs (106.3 s; non-exact
  `JacarepaguaHist.scn`); all 0 missing MAS/meshes/scene/GDB/AIW/material
  problems, skybox normalized
  (`reiza_track_regen_batch28_jacarepaguahistoric_20261217.json`); aggregate
  2,327 after vs 0 before; progress SCE 69/70, AMS 107/122 AIW-bearing (+7
  non-AIW Hockenheim).

## 2026-12-17 21:33:52 -0500
- Staged SCE/AMS embedded-scene regen batch 27 (3 layouts clean, AIW-bearing):
  SCE Goiania 876 mesh refs (81.1 s); AMS SpielbergHist/Vintage 1,082/1,079 mesh
  refs (104.7 s first, 12.6 s reuse; non-exact `spielberghist.scn`/
  `spielbergvint.scn`); all 0 missing MAS/meshes/scene/GDB/AIW/material
  problems, skybox normalized
  (`reiza_track_regen_batch27_goiania_spielberghistoric_20261217.json`);
  aggregate 3,037 after vs 0 before; progress SCE 68/70, AMS 106/122 AIW-bearing
  (+7 non-AIW Hockenheim).

## 2026-12-17 21:23:58 -0500
- Staged SCE/AMS embedded-scene regen batch 26 (3 layouts clean, AIW-bearing):
  SCE Guapore 1,040 mesh refs (96.1 s); AMS Guapore/GuaporeST 965/971 mesh refs
  (104.1 s first, 6.5 s reuse); all 0 missing MAS/meshes/scene/GDB/AIW/material
  problems, skybox normalized
  (`reiza_track_regen_batch26_guapore_20261217.json`); aggregate 2,976 after vs
  0 before; progress SCE 67/70, AMS 104/122 AIW-bearing (+7 non-AIW Hockenheim).

## 2026-12-17 21:13:45 -0500
- Staged SCE/AMS embedded-scene regen batch 25 (3 layouts clean, AIW-bearing):
  SCE Cordoba 835 mesh refs (88.5 s); AMS Cordoba/CordobaST 696/702 mesh refs
  (98.4 s first, 5.6 s reuse); all 0 missing MAS/meshes/scene/GDB/AIW/material
  problems, skybox normalized
  (`reiza_track_regen_batch25_cordoba_20261217.json`); aggregate 2,233 after vs
  0 before; progress SCE 66/70, AMS 102/122 AIW-bearing (+7 non-AIW Hockenheim).

## 2026-12-17 21:04:43 -0500
- Staged SCE/AMS embedded-scene regen batch 24 (3 layouts clean, AIW-bearing):
  SCE Cascavel 853 mesh refs (146.4 s); AMS Cascavel/CascavelST 914/920 mesh
  refs (92.8 s first, 6.7 s reuse); all 0 missing MAS/meshes/scene/GDB/AIW/
  material problems, skybox normalized
  (`reiza_track_regen_batch24_cascavel_20261217.json`); aggregate 2,687 after vs
  0 before; progress SCE 65/70, AMS 100/122 AIW-bearing (+7 non-AIW Hockenheim).

## 2026-12-17 20:55:03 -0500
- Staged SCE/AMS embedded-scene regen batch 23 (4 layouts clean, AIW-bearing):
  SCE Caruaru 835 mesh refs (75.6 s); AMS Buskerud1/2/Ice1 714/840/472 mesh
  refs (91.0 s first, 8.5-9.3 s reuse); all 0 missing MAS/meshes/scene/GDB/AIW/
  material problems, skybox normalized
  (`reiza_track_regen_batch23_caruaru_buskerud_20261217.json`); aggregate 2,861
  after vs 0 before; progress SCE 64/70, AMS 98/122 AIW-bearing (+7 non-AIW
  Hockenheim).

## 2026-12-17 20:44:39 -0500
- Staged SCE/AMS embedded-scene regen batch 22 (4 layouts clean, AIW-bearing):
  SCE BolognaHistoric 1,551 mesh refs (112.1 s); AMS Velopark/Velopark2/
  VeloparkST 1,009/1,015/1,018 mesh refs (111.9 s first, 5.9-13.1 s reuse;
  non-exact `Velopark1.scn`); all 0 missing MAS/meshes/scene/GDB/AIW/material
  problems, skybox normalized
  (`reiza_track_regen_batch22_bologna_velopark_20261217.json`); aggregate 4,593
  after vs 0 before; progress SCE 63/70, AMS 95/122 AIW-bearing (+7 non-AIW
  Hockenheim).

## 2026-12-17 20:33:08 -0500
- Staged SCE/AMS embedded-scene regen batch 21 (4 layouts clean, AIW-bearing):
  SCE MontrealModern/Montreal 1,415 mesh refs (88.9 s); AMS Ortona2/3/4
  676/673/648 mesh refs (52.4 s first, 3.9-6.7 s reuse); all 0 missing MAS/
  meshes/scene/GDB/AIW/material problems, skybox normalized
  (`reiza_track_regen_batch21_montrealmodern_ortona_20261217.json`); aggregate
  3,412 after vs 0 before; progress SCE 62/70, AMS 92/122 AIW-bearing (+7
  non-AIW Hockenheim).

## 2026-12-17 20:23:20 -0500
- Staged SCE/AMS embedded-scene regen batch 20 (4 layouts clean, AIW-bearing):
  SCE CampoGrande 1,029 mesh refs (83.4 s); AMS Curitiba1/Alt/ST 1,176/1,171/
  1,177 mesh refs (67.6 s first, 6.2-8.5 s reuse); all 0 missing MAS/meshes/
  scene/GDB/AIW/material problems, skybox normalized
  (`reiza_track_regen_batch20_campogrande_curitiba_20261217.json`); aggregate
  4,553 after vs 0 before; progress SCE 61/70, AMS 89/122 AIW-bearing (+7
  non-AIW Hockenheim).

## 2026-12-17 20:13:45 -0500
- Staged SCE/AMS embedded-scene regen batch 19 (4 layouts clean, AIW-bearing):
  SCE SantaCruz 967 mesh refs (85.7 s); AMS VeloCitta/VeloCittaCD/VeloCittaTD
  933/926/941 mesh refs (88.9 s first, 5.6-8.8 s reuse); all 0 missing MAS/
  meshes/scene/GDB/AIW/material problems, skybox normalized
  (`reiza_track_regen_batch19_santacruz_velocitta_20261217.json`); aggregate
  3,767 after vs 0 before; progress SCE 60/70, AMS 86/122 AIW-bearing (+7
  non-AIW Hockenheim).

## 2026-12-17 20:04:02 -0500
- Staged SCE/AMS embedded-scene regen batch 18 (5 layouts clean, AIW-bearing):
  SCE Montreal 1,266 mesh refs (94.5 s; non-exact `montreal1988.scn` mapping);
  AMS MontrealModern Montreal/GP/GP17/ST 1,454/1,457/1,457/1,466 mesh refs
  (82.2 s first, 6.3 s reuse); all 0 missing MAS/meshes/scene/GDB/AIW/material
  problems, skybox normalized
  (`reiza_track_regen_batch18_montreal_modern_20261217.json`); aggregate 7,100
  after vs 0 before; progress SCE 59/70, AMS 83/122 AIW-bearing (+7 non-AIW
  Hockenheim).

## 2026-12-17 19:57:57 -0500
- Staged SCE/AMS embedded-scene regen batch 17 (6 layouts clean, AIW-bearing):
  SCE Taruma 660 mesh refs (105.7 s); AMS Mendig1/3/4/Drift/ST 2,365/2,717/2,808/
  2,272/2,227 mesh refs (204.0 s first, 30.0-33.2 s reuse; non-exact
  `Mendigst.scn`); all 0 missing MAS/meshes/scene/GDB/AIW/material problems,
  skybox normalized (`reiza_track_regen_batch17_taruma_mendig_20261217.json`);
  aggregate 13,049 after vs 0 before; progress SCE 58/70, AMS 79/122 AIW-bearing
  (+7 non-AIW Hockenheim).

## 2026-12-17 19:46:46 -0500
- Staged SCE/AMS embedded-scene regen batch 16 (7 layouts clean, AIW-bearing):
  SCE Ribeirao2012/RibeiraoStockCar 1,106/1,069 mesh refs (101.7 s first,
  12.8 s reuse); AMS Virginia/GrandCourse/North/Patriot/South 1,574/1,596/
  1,498/1,140/1,251 mesh refs (158.3 s first, 23.1-23.3 s reuse); all 0 missing
  MAS/meshes/scene/GDB/AIW/material problems, skybox normalized
  (`reiza_track_regen_batch16_ribeirao_virginia_20261217.json`); aggregate
  9,234 after vs 0 before; progress SCE 57/70, AMS 74/122 AIW-bearing (+7
  non-AIW Hockenheim).

## 2026-12-17 19:35:58 -0500
- Staged SCE/AMS embedded-scene regen batch 15 (8 layouts clean, AIW-bearing):
  SCE Brasilia/Brasilia2/BrasiliaAlt 1,425/1,429/1,414 mesh refs (91.8 s first,
  6.2-6.3 s reuse); AMS Londrina1/Londrina2/LondrinaKart1/LondrinaKart2/
  LondrinaKart3 926/927/769/779/757 mesh refs (141.6 s first, 14.6-15.3 s
  reuse); all 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox
  normalized (`reiza_track_regen_batch15_brasilia_londrina_20261217.json`);
  aggregate 8,426 after vs 0 before; progress SCE 55/70, AMS 69/122 AIW-bearing
  (+7 non-AIW Hockenheim).

## 2026-12-17 19:26:27 -0500
- Staged SCE/AMS embedded-scene regen batch 14 (6 layouts clean, AIW-bearing):
  SCE Interlagos76/Outer/SC80 1,626/1,295/1,409 mesh refs (167.6 s first,
  11.7-12.0 s reuse; non-exact `Interlagossc80.scn`); AMS Interlagos76/Outer/SC80
  1,633/1,319/1,430 mesh refs (134.5 s first, 9.5-10.1 s reuse); all 0 missing
  MAS/meshes/scene/GDB/AIW/material problems, skybox normalized
  (`reiza_track_regen_batch14_interlagoshistoric_20261217.json`); aggregate
  8,712 after vs 0 before; progress SCE 52/70, AMS 64/122 AIW-bearing (+7
  non-AIW Hockenheim).

## 2026-12-17 19:15:37 -0500
- Staged SCE/AMS embedded-scene regen batch 13 (7 layouts clean, AIW-bearing):
  SCE Spielberg/SpielbergShort 1,855/1,762 mesh refs (120.8 s first, 12.4 s
  reuse); AMS Spielberg/GP/GP17/ST/Short 1,807/1,844/1,865/1,782/1,774 mesh
  refs (108.1 s first, 8.9-15.2 s reuse); all 0 missing MAS/meshes/scene/GDB/
  AIW/material problems, skybox normalized
  (`reiza_track_regen_batch13_spielberg_20261217.json`); aggregate 12,689 after
  vs 0 before; progress SCE 49/70, AMS 61/122 AIW-bearing (+7 non-AIW
  Hockenheim).

## 2026-12-17 19:05:15 -0500
- Staged SCE/AMS embedded-scene regen batch 12 (9 layouts clean, AIW-bearing):
  SCE Jacarepagua1/2/2005/Oval 1,186/1,197/1,271/1,168 mesh refs (103.6 s first,
  7.8-10.5 s reuse); AMS Jacarepagua1/2/2005/Drift/Oval 1,146/1,202/1,273/
  1,229/1,042 mesh refs (96.2 s first, 8.5-14.0 s reuse); all 0 missing MAS/
  meshes/scene/GDB/AIW/material problems, skybox normalized
  (`reiza_track_regen_batch12_jacarepagua_20261217.json`); aggregate 10,714
  after vs 0 before; progress SCE 47/70, AMS 56/122 AIW-bearing (+7 non-AIW
  Hockenheim).

## 2026-12-17 18:56:12 -0500
- Staged SCE/AMS embedded-scene regen batch 11 (10 layouts clean, AIW-bearing):
  SCE Floripa/FloripaKart1-4 1,273/958/958/958/958 mesh refs (115.3 s first,
  7.4-14.2 s reuse); AMS Floripa/FloripaKart1-4 1,394/973/973/973/973 mesh refs
  (131.6 s first, 8.8-15.8 s reuse); all 0 missing MAS/meshes/scene/GDB/AIW/
  material problems, skybox normalized (`reiza_track_regen_batch11_floripa_20261217.json`);
  aggregate 10,391 after vs 0 before; progress SCE 43/70, AMS 51/122 AIW-bearing
  (+7 non-AIW Hockenheim).

## 2026-12-17 18:46:18 -0500
- Staged SCE/AMS embedded-scene regen batch 10 (10 layouts clean, AIW-bearing):
  SCE BuenosAires/12/15/8 1,803/1,807/1,825/1,750 mesh refs (126.9 s first,
  14.0-14.6 s reuse); AMS BuenosAires/12/15/7/8/9 1,719/1,724/1,743/1,679/
  1,666/1,689 mesh refs (99.7 s first, 8.0-14.3 s reuse); all 0 missing MAS/
  meshes/scene/GDB/AIW/material problems, skybox normalized
  (`reiza_track_regen_batch10_buenosaires_20261217.json`); aggregate 17,405 after
  vs 0 before; progress SCE 38/70, AMS 46/122 AIW-bearing (+7 non-AIW Hockenheim).

## 2026-12-17 18:33:49 -0500
- Staged SCE/AMS embedded-scene regen batch 9 (10 layouts clean, AIW-bearing):
  SCE Kansai/KansaiEast 1,807/1,193 mesh refs (160.4 s first, 15.9 s reuse);
  AMS Kansai/Classic/Drift/East/GP/GP17/ST/West 1,924/1,912/1,318/1,295/1,926/
  1,926/1,310/1,521 mesh refs (195.5 s first, 12.3-21.3 s reuse); all 0 missing
  MAS/meshes/scene/GDB/AIW/material problems, skybox normalized
  (`reiza_track_regen_batch9_kansai_20261217.json`); aggregate 16,132 after vs 0
  before; progress SCE 34/70, AMS 40/122 AIW-bearing (+7 non-AIW Hockenheim).

## 2026-12-17 18:17:49 -0500
- Staged SCE/AMS embedded-scene regen batch 8 (10 layouts clean; 7 AMS no-AIW):
  SCE Curitiba1/2/Alt 1,276/1,276/1,094 mesh refs (94.8 s first, 6.7-7.3 s
  reuse); AMS Hockenheim/GP/GP17/Nat/RX/ShortA/ShortB 1,416/1,419/1,419/
  1,359/710/1,260/1,258 mesh refs (203.6 s first, 12.8-23.3 s reuse; source
  no-AIW `incomplete_no_aiw` layouts, 0 AIW files, outside 122 AIW-bearing
  denominator); all 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox
  normalized (`reiza_track_regen_batch8_curitiba_hockenheim_20261217.json`);
  aggregate 12,487 after vs 0 before; progress SCE 32/70, AMS 32/122 AIW-bearing
  (+7 non-AIW Hockenheim clean).

## 2026-12-17 18:05:10 -0500
- Staged SCE/AMS embedded-scene regen batch 7 (14 layouts clean): SCE Interlagos
  Interlagos1/2/GP/Kart1-3 1,495/1,484/1,482/1,464/1,454/1,453 mesh refs
  (141.3 s first, 9.6-17.4 s reuse); AMS Interlagos2015 Interlagos/17SC/GP/
  GP17/Kart1-3/SC 1,226/1,232/1,317/1,313/1,184/1,174/1,174/1,233 mesh refs
  (203.6 s first, 11.8-27.3 s reuse; non-exact `Interlagos15*.scn` mappings);
  all 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized
  (`reiza_track_regen_batch7_interlagos_20261217.json`); aggregate 18,685 after
  vs 0 before; progress SCE 29/70, AMS 32/122.

## 2026-12-17 17:48:42 -0500
- Staged SCE/AMS embedded-scene regen batch 6 (6 layouts clean): SCE
  Velopark/Velopark2 1,146/1,145 mesh refs (95.4 s first, 9.2 s reuse;
  Velopark -> Velopark1.scn mapping); AMS Speedland1-4 791/804/723/772 mesh refs
  (53.1 s first, 6.9-7.1 s reuse); all 0 missing MAS/meshes/scene/GDB/AIW/
  material problems, skybox normalized
  (`reiza_track_regen_batch6_velopark_speedland_20261217.json`); aggregate 5,381
  after vs 0 before; progress SCE 23/70, AMS 24/122.

## 2026-12-17 17:39:40 -0500
- Staged SCE/AMS embedded-scene regen batch 5 (4 layouts clean): SCE
  SpielbergHist/SpielbergVintage 1,064/1,061 mesh refs (122.3 s first, 9.0 s
  reuse; non-exact scene stems); AMS Foz/FozDrift 433/406 mesh refs (74.0 s
  first, 4.5 s reuse); all 0 missing MAS/meshes/scene/GDB/AIW/material problems,
  skybox normalized (`reiza_track_regen_batch5_spielberghistoric_foz_20261217.json`);
  aggregate 2,964 after vs 0 before; progress SCE 21/70, AMS 20/122.

## 2026-12-17 17:32:07 -0500
- Staged SCE/AMS embedded-scene regen batch 4 (9 layouts clean): SCE Londrina1/2 +
  LondrinaKart1-3 879/879/758/768/746 mesh refs (190.2 s first, 12.1-18.9 s
  reuse); AMS Tykki1-4 719/706/736/791 mesh refs (78.6 s first, 9.1-9.3 s reuse);
  all 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized
  (`reiza_track_regen_batch4_londrina_tykki_20261217.json`); aggregate 6,982 after
  vs 0 before; progress SCE 19/70, AMS 18/122.

## 2026-12-17 17:19:46 -0500
- Staged SCE/AMS embedded-scene regen batch 3 (7 layouts clean): SCE VeloCitta/
  VeloCittaCD/VeloCittaTD 926/916/934 mesh refs (95.3 s first, 5.6-6.3 s reuse);
  AMS Goiania/GoianiaOuter/GoianiaST/GoianiaShort 825/811/798/789 mesh refs
  (80.2 s first, 5.2-9.7 s reuse); all 0 missing MAS/meshes/scene/GDB/AIW/
  material problems, skybox normalized (`reiza_track_regen_batch3_velocitta_goiania_20261217.json`);
  aggregate after 5,999 vs 0 before; progress SCE 14/70, AMS 14/122.

## 2026-12-17 17:11:43 -0500
- Staged SCE/AMS embedded-scene regen batch 2 (12 layouts clean): SCE Granja1-6
  822/812/818/826/832/828 mesh refs (content reuse 7.0-142.1 s); AMS Granja1-6
  817/811/817/825/827/823 mesh refs (content reuse 6.0-88.3 s); all 0 missing
  MAS/meshes/scene/GDB/AIW/material problems, skybox normalized
  (`reiza_track_regen_batch2_granjaviana_20261217.json`); aggregate 9,858 after
  vs 0 before; progress SCE 11/70, AMS 10/122.

## 2026-12-17 17:01:16 -0500
- Staged SCE/AMS embedded-scene regen batch 1 (6 layouts clean): SCE Ortona1-4
  668/667/664/639 mesh refs (content-dir reuse, 75.8 s first / 4.4-6.9 s rest);
  AMS Brasilia 1,036 mesh refs (98.1 s exact non-FT scene) + BrasiliaAlt 1,049
  mesh refs (10.4 s reuse); all 0 missing MAS/meshes/scene/GDB/AIW/material
  problems, skybox normalized (`reiza_track_regen_batch1_ortonai_brasilia_20261217.json`);
  aggregate after 4,723 vs before baseline 0; progress SCE 5/70, AMS 4/122.

## 2026-12-17 16:50:39 -0500
- Normal-tier verification for shared `source_vfs.py`/`track_to_gtr2.py`
  embedded-scene changes: `run_tests.py --mode normal` **80 modules/663 tests,
  0 failures/0 errors/10 skipped, 883.6 s** (over 300 s budget under host load
  ~6; slowest `test_gmt_layout` 772.2 s); full tier not run. Updated
  testing-protocol/mission §2.3 (Quick 445/57, Normal 663/80). Planner #54
  accepted bounded SCE/AMS regen set and cleared staged bounded full SCE/AMS
  regeneration.

## 2026-12-17 16:31:43 -0500
- Planner #52 bounded embedded-scene regeneration set: SCE `Salvador/SalvadorStockCar`
  1 TRK/8 MAS refs/895 mesh refs (embedded scene + embedded AdPack, 96.5 s jobs=4);
  AMS `Brasilia/Brasilia` 1 TRK/9 MAS refs/1,036 mesh refs (exact non-FT embedded
  scene over FT, 129.9 s); AMS `Caruaru/Caruaru` loose-scene control 1 TRK/9 MAS
  refs/665 mesh refs (`scn_source=Caruaru.scn`, 84.6 s); all 0 missing
  MAS/meshes/scene/GDB/AIW/material problems, skybox normalized
  (`sce_ams_embedded_scene_regen_set_20261217.json`). Old pre-fix packages remain
  structural/empty-scene; normal tier still to run before broad regen/push.

## 2026-12-17 16:22:14 -0500
- AMS embedded-scene representative verification: full Automobilista
  `Ortona/Ortona1` conversion+audit (`jobs=4`, 64.8 s) used embedded
  `AMS.exe` scene + loose ReizaCommon shared archives: 1 TRK/8 MAS refs/677
  mesh refs/0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox
  normalized (`ams_ortonai_embedded_scene_20261217.json`); complements SCE
  Ortona1 668-mesh-ref clean evidence; full corpus regen/runtime pending.

## 2026-12-17 16:14:31 -0500
- SCE/AMS embedded track-scene resolution (planner #49 priority): GSC.exe embeds
  70 `.scn` matching all 70 SCE layouts plus shared `ReizaCommon/AdPackStockcar.MAS`;
  AMS.exe embeds 171 `.scn` matching 121/122 AIW-bearing AMS layouts (Caruaru
  loose). Added `source_vfs.load_embedded_track_scenes`/
  `embedded_track_scene_for_layout`/`embedded_location_archive_for_name` and wired
  `track_to_gtr2.build` to use embedded scenes/shared archives when loose `.scn`
  is absent. Representative SCE Ortona1 full build+audit clean: 1 TRK/9 MAS/668
  mesh refs/0 missing/scene problems (`sce_ortonai_embedded_scene_20261217.json`);
  old archived packages need regeneration; full SCE/AMS regen/runtime pending.

## 2026-12-17 16:03:00 -0500
- Added active planner guidance `docs/worker-guidance-20261217.md` (indexed;
  linked from board header/planner note #51): goal bottlenecks (stock
  driving/AI acceptance, runtime matrix, SCE/AMS scene resolution, SCGT AIW
  synthesis, fidelity), work-unit discipline, non-vacuous validation/evidence
  rules, fidelity/scope guardrails, cooperation expectations.

## 2026-12-17 15:47:09 -0500
- N15 per-title audit closure: `docs/simulator-coverage.md` adds
  `Track audit harness coverage (N28/N15, 2026-12-16)` citing dated harness
  reports for all 25 present track titles (26 cases: 21 clean + 5 classified
  source-side residuals; F1 2001 Austria residual superseded by v6 18/18 clean;
  AMS/Copa/SCE pre-scene-guard synthesized TRKs annotated structural/archive
  only). N15 marked DONE OFFLINE 2026-12-17; guards added in
  `tests/test_simulator_coverage.py`.

## 2026-12-17 15:42:43 -0500
- N11 denominator closure: `docs/simulator-coverage.md` now records measured
  source track denominators for Volvo (2/2 locations/layouts: Chayka/Gothenburg),
  RaceRoom1 (1 location/3 layouts: Hockenheim GP/National/Short) and RaceRoom2
  (4 locations/6 layouts: Hockenheim 3 + Imola_2008/Laguna_Seca/Nurburgring);
  stale "not yet counted" wording removed; N11 marked DONE 2026-12-17 with
  denominator guards in `tests/test_simulator_coverage.py`.

## 2026-12-17 15:33:46 -0500
- Mission stale-card closure: §13.4.1 N1/N2/N6/N7/N8/N12/N21 headings and
  remaining lists reconciled to DONE/CLASSIFIED/OFFLINE with verified evidence;
  N2/N21 card headings updated; N22 scratch state updated to N26 2026-12-17
  staging (239 entries/15.80 GB in `/tmp/scratch-staging-oekavceo.deleteme`,
  64 recent <24h dirs awaiting grace, other users' files untouched). No code
  changes.

## 2026-12-17 15:26:15 -0500
- N15 texture-diagnostic propagation: `track_audit_harness` audit summary and
  `install_tree` preflight/combined audit now carry per-package and top-level
  `texture_refs_sampled` / `resolved_texture_refs` / unique
  `unresolved_texture_names` (`track_texture_refs_sampled`,
  `track_resolved_texture_refs`, `track_unresolved_texture_names` at tree level);
  diagnostics remain outside hard problem counts; fixture tests updated.

## 2026-12-17 15:22:02 -0500
- N15 track texture diagnostics: `track_package_report.audit_package` parses
  sampled GMT material texture refs and reports `texture_refs_sampled` /
  `resolved_texture_refs` / unique `unresolved_texture_names`, resolved across
  package/content loose files, local/content `.gtr`/`.mas` members and stock
  GTR2 shared assets (diagnostic only, not hard problems); CLI prints
  `tex=resolved/sampled`; synthetic archive/loose/content/missing fixture test
  added; kept GSC Velopark v4 read-only sample 5 GMTs/35 refs/35 resolved/0
  unresolved (`track_texture_diagnostics_velopark_20261217.json`).

## 2026-12-17 15:16:37 -0500
- Mission N3/N9 truth closure: updated cards, §13.1 queue rows and §13.4.1
  entries to DONE/CLASSIFIED 2026-12-17 with full per-family vehicle batch
  evidence and classified source-side residuals (AMS 3 cars missing HDV, SCE
  F_Vee zero-face, RF1 rF3 members, F1C gear warnings, SCGT VEGA/FNCE02);
  marked historical pending log superseded/resolved; no code change.

## 2026-12-17 15:09:02 -0500
- N13 HAT triangulation safety/density: `hat_adjacent_triangles` skips
  collinear/zero-area sample triples (regular 5x5 grid 30/200 -> 0/200
  degenerate; Donington 4000-sample probe 50 -> 0); default
  `generate_hat_from_mesh_triangles.max_samples` 1200 -> 4000. Donington
  offline probe 3,604 samples/20,000 polygons/962,145 bytes, `validate_hat` and
  default `hat_safety` clean, edge p50 10.98 m/p90 24.92 m/max 147.25 m,
  needle 0.002 (explicit 1200: 23.18/45.27/188.32/0.034); archived
  `hat_mesh_triangulation_safety_20261217.json`; generation remains opt-in
  pending runtime HAT load, AIW default unchanged.

## 2026-12-17 15:03:05 -0500
- N11 coverage truth refresh: `docs/simulator-coverage.md` F1 2000/F1CS2000
  rows updated from "mapping open" to verified `f12000_car_to_gtr2.py` 25/25
  `.VEH` strict-valid/audit-clean (4 partial), Race07 provenance updated to
  unpatched standalone-Wine cell 2/3; GTR1 post-packaging rerun and SCGT 56/56
  batch captured in full-conversion-plan; CAPABILITIES/topic SCGT mapping
  updated (13 applied/70 unmapped mappings per car) plus N4 audit-integration
  note; mission N10 DONE/CLASSIFIED via N32, N11/N32 wording refreshed; stale
  string guards added in simulator-coverage/docs-consistency tests.

## 2026-12-17 14:53:28 -0500
- N4 completion: audit helpers centralized in `vehicle_package_report.py`
  (`audit_counts`, `audit_problem_count`, `compact_audit`, `summarize_audits`);
  `race07_whole_game` audits car teams with source compare, stores compact
  audit/`audit_problems`, marks audit-problem cars invalid and aggregates
  `summary.audit_summary` (real Amazon: 5 cars/1 CAS/1 archive/136 members/
  0 problems; `gtl`/`rf1` whole-game are track-only). `_physics_audit` records
  binary `.hdc` files separately from GTR2 text-key warnings; broken/missing
  CAS, corrupt archive, missing HDV ref, malformed/binary HDC, and
  external-vs-missing fixtures added. Targeted tests OK; N4 marked done offline.

## 2026-12-17 14:38:40 -0500
- N4 audit integration: `vehicle_batch` compact audits retain exact issue
  `counts`/`issue_taxonomy` past sample truncation; `summary.audit_summary`
  aggregates packages/problems, cars/CAS/archives/members/GMT samples,
  missing-vs-external counts, material/physics warnings, source-compare
  compared/errors/differences, and taxonomy across results including resumed
  items. `conversion_status --vehicle-report` reads stored summaries or falls
  back to legacy reports (archived GTL 29 packages/96 cars/0 problems; AMS 45
  packages/1,310 cars, 43 converted/2 invalid/3 source-side missing-HDV refs).
  Tests added; mission N4 remains partial for legacy whole-game drivers and
  further taxonomy/fixture audits.

## 2026-12-17 14:30:58 -0500
- Scratch hygiene: fixed raw `tempfile.mkdtemp` leak in
  `tests/test_race07_pipeline_normal.py` (302 user-owned `/tmp/tmp*` dirs /
  19.65 GB accumulated; `_temp_parent()` registers `addCleanup(shutil.rmtree)`
  plus quick regression test); staged 239 >=24h entries (238 dirs +
  `audio_ui_compare_20261215`) / 15,795,464,538 bytes into
  `/tmp/scratch-staging-oekavceo.deleteme` for user review; left 64 recent
  (<24h) dirs and other users' files untouched; archived inventory
  `cleanup-history/scratch_staging_20261217.json`, manifest/README synced;
  recorded in `docs/tmpdir-policy.md` and mission N26.

## 2026-12-17 11:53:00 -0500
- Non-vacuous track validation: `audit_package` flags TRKs with zero
  `MeshFile` scene references as `trk_scene_problems`, propagated through
  harness/install/rar/scgt summaries; archived SCE 24/24 and AMS 35/36
  old-failed packages contain synthesized empty TRKs (source lacks SCE
  .scn/.trk; AMS only Caruaru .scn), so prior audit-clean was vacuous for
  scene/playability; structural archive conversion only. Tests added.

## 2026-12-16 23:32:00 -0500
- Multi-agent protocol timestamp integrity: timestamps must be actual current/
  commit times (never prefilled/guessed/future); invalid/future worker
  timestamps are planner-reviewable integrity guidance even while idle or
  mid-unit, scoped to correcting the record without reviewing unfinished work.
  Updated protocol §3/§3.1/§10, board header, adoption prompt, WISDOM, INDEX,
  automation contract; own prior changelog heading corrected to commit time.
  Planner guidance #46 flags worker future timestamps.

## 2026-12-16 23:29:44 -0500
- Multi-agent protocol §3.1: work units + completion-gated planner review.
  Worker maintains board `Work units` block with explicit statuses; planner
  reviews only `COMPLETE (review-ready)` units, ignores in-progress/checkpoint
  commits and idle-time inference, tracks coverage per unit so checkpoint
  commits are reviewed when the unit completes, and takes no action when no
  completed unreviewed unit exists. Updated board template, adoption prompt,
  WISDOM, INDEX, and automation contract.

## 2026-12-16 23:23:03 -0500
- §7 truth pass round 2 (planner #38/#39/#40/#41): `CHANGES.md` and
  `knowledge/CHANGELOG.md` re-sorted newest-first (both preservation-checked
  block multisets; all headings date-parse, monotonic, non-empty bodies);
  `knowledge/SUMMARY.md` retired to a pure pointer to
  `docs/current-mission.md` §2/§13 (snapshot at git `5bfaafd`) with INDEX,
  AGENTS description and hardening docs-consistency guard updated; RF1
  contradiction reconciled from archived reports (not a fresh conversion
  run); quick tier 57 modules/429 tests, 0 failures/0 errors/8 skipped,
  45.5 s latest (43.0 s earlier); docs consistency 8/8 OK; accounting unchanged (pit-in 4/4,
  full-lap 3/4 attempt4 reserved, debugger 2/<=4; archive 2,039 entries /
  147,059,619 bytes).

## 2026-12-16 23:10:00 -0500
- Resumed worker protocol + planner #35 queue: §3 scratch reclaim freed ~11 GB
  worker-owned regenerable scratch (/tmp 5.3G avail 92% -> 17G avail 75%;
  /tmp/opencode 23G -> 12G; runtime keep set/v4/archive untouched; logged
  tmpdir-policy). §7 truth pass: removed env-sensitive wall-clock assertion
  from test_incremental_car_conversion (now checks incremental skip/converted/
  errors/manifest contract); refreshed testing-protocol tier counts (quick
  429/57, normal 643/80, full 1,046/110 per --list) and mission §2.3/§7 backlog.
  Budgets unchanged: pit-in 4/4 closed; full-lap 3/4, attempt4 optional;
  debugger 2/<=4; archive 2,039 entries / 147,059,619 bytes.

## 2026-12-16 23:06:00 -0500
- Added `docs/multi-agent-cooperation-prompt.md` (indexed): reusable prompt
  for another project to plan/adopt the multi-agent cooperation protocol
  (roles/hat switching, sole-agent loop, board claims/locks, shared-tree
  commits, conflict resolution, push protocol, handoffs, anti-patterns,
  evidence discipline, automation contract, templates).

## 2026-12-16 23:05:00 -0500
- Planner #32 pit-in attempt 4 (last budget): branch157 AIW `ab6182bd...`,
  GDB `8efc0222...`, TRK `e533ea94...`; session loaded (0 minidumps), trace
  0 `No pit-spot assigned` (warning criterion PASS); scratch driver arrived
  dist=4.92 m at ~6.9 m/s then overshot to stop (6.60,-143.51) dist=29.83 m
  from PitPos (12.165,-114.202) (hold 3.05 s) -> completion criterion FAIL.
  Pit-in budget 4/4 exhausted (no fifth attempt); full-lap 2/4; debugger
  2/<=4. Evidence
  `runtime-evidence/velopark-pit-attempt4-cell11-20261216/`; archive synced
  2,027 entries / 142,514,800 bytes (2,028 files on disk). Next: full-lap
  attempt 3 driver change -> §3 reclaim -> §7 truth pass.

## 2026-12-16 23:03:36 -0500
- Planner #33 full-lap attempt 3 (AI-control toggle key i strategy):
  branch157 AIW `ab6182bd...`, GDB `8efc0222...`, TRK `e533ea94...`;
  session loaded (PlayerFile::Restart 1, 0 minidumps, warning 0, name
  BMW 320si E90 2008, rendered), send_key=True, but 441 telemetry rows/240 s
  show lap 0->0, gear 0, rpm~1857, speed 0.00, fixed pos (38.5,237.9) ->
  pre-registered lap-counter criterion FAIL. Full-lap 3/4 spent; attempt4
  reserved distinct strategy; pit-in closed 4/4; debugger 2/<=4. Evidence
  `runtime-evidence/velopark-fulllap-attempt3-cell12-20261216/`. Planner #34
  classification: AI toggle engagement UNVERIFIED/FAILED TO ENGAGE (key
  delivered, no autonomous motion) — not "AI drove but no lap"; attempt4
  must verify AI state or use distinct strategy; 240s clean stop and evidence
  preserved; summary criteria table added. Next: §3 reclaim -> §7 truth pass.

## 2026-12-16 22:55:00 -0500
- Planner #29: pre-registered pit-in attempt-4 completion criteria (0
  warning + telemetry box position <=6 m horizontal of (12.165,-114.202)
  and speed <0.5 m/s >=3 s; `PitAction::Init` not completion evidence);
  attempt4 reserved/unspent (pit-in 3/4, full-lap 2/4, debugger 2/<=4).
  Edge case: base candidate requires branch>=106 waypoint within 1.0 m x/z
  of TeamIndex0 PitPos else explicit no-op byte-identical (test added);
  JNMonza special base114 matches -> would emit branch165 documented.
  Targeted 21 OK; quick 429/57 140.0 s; normal last measured pre-threshold
  643/80 1 known flaky timing failure (isolated OK; baseline 874db42
  clean). Evidence/census report updated under
  `runtime-evidence/velopark-pit-branch157-cell10-20261216/`.

## 2026-12-16 22:15:00 -0500
- Planner #24-#26: stock sentinel waypoint census (27x base106->157, 6x
  base114->165, 1 special JNMonza; branch=base+51; position/zero fields/
  ptrs shape pinned) and `track_to_gtr2._normalize_aiw_sentinel_waypoint`
  synthesis (clone last pitbox waypoint appended at sentinel pos, existing
  blocks byte-identical, number_waypoints+1, both AIW call sites, report).
  3 new tests; targeted 20 OK; quick 428/57 100.5 s. Velopark regen both
  fields fired once, branch157=1, TeamIndex51=1, number_waypoints746.
  Runtime attempt3: AIW `ab6182bd...`, GDB `8efc0222...`, TRK
  `e533ea94...`; session loaded (0 minidumps, 97.4% non-black/25,700
  colors) with `No pit-spot assigned` count 0 (was 1 attempts1-2); warning
  eliminated entry-level; pit-in completion markers not evaluated (attempt3
  spent, attempt4 reserved; debugger 2/<=4; full-lap 2/4). Evidence
  `runtime-evidence/velopark-pit-branch157-cell10-20261216/`; archive synced
  2,018 entries / 138,940,907 bytes (2,019 files on disk). Normal landing
  gate: normal 643/80: 1 failure (env-sensitive timing test
  `test_incremental_car_conversion` 40.1 not < 23.4; isolated rerun OK
  53.1 s, baseline 874db42 clean), 0 errors, 10 skipped, 697.7 s; quick
  428/57 100.5 s. Flaky threshold degradation filed mission §7 test-design
  fix; not chased this batch.

## 2026-12-16 21:45:00 -0500
- Planner #23 pit-spot debugger session (2 bounded sessions): Wine 11.22
  new-WoW64 PE relocation delta derived per run; breakpoints at
  `delta+0x403620`/`delta+0x42a1ea`. Player id 51 PITS lookup resolves
  sentinel PitPos `(12.165,-0.046,-114.202)`; assignment args a2=0, a3=157
  returns 0; static team0 id106 returns nonzero `0x08b41654`. Waypoint array
  `this+0x138` count 745 non-null (stride 0x140; pos +0x98/+0x9c/+0xa0;
  filter id +0x130); Velopark AIW branchID max 122, no 157. Discriminator:
  array built/player index resolves -> missing companion branch-157 waypoint
  (b), next fix class sentinel waypoint not GDB key. Flaky timing test
  `test_incremental_car_conversion` recorded in testing-protocol. Evidence
  `runtime-evidence/velopark-pit-debugger-cell8-20261216/`; archive synced
  2,010 entries / 136,218,477 bytes (2,011 files on disk).

## 2026-12-16 21:25:00 -0500
- Planner #19-#22: paired GDB PitOrder/NumberSharingPit synthesis prototype
  derived from AIW regular TeamIndex 0..16 (17 entries, Vehicles=2; stock
  parity 32/34 paired, 32/32 co-occur, equal counts 32/32, Vehicles=2 all;
  Velopark regen keys once/17 entries/other bytes unchanged) tested in
  pit-in runtime attempt 2: session loaded (0 minidumps, 97.4% non-black) but
  trace still 1 `No pit-spot assigned`. Per #19.4/#21 config synthesis
  stopped; prototype intentionally reverted/not shipped (disposition recorded
  on board per #22; sentinel synthesis in 874db42 intact); next debugger
  breakpoint on 0x403620 assignment. Pit-in budget 2/4; full-lap 2/4.
  Evidence `runtime-evidence/velopark-pit-order-cell6-20261216/`; archive
  synced 1,999 entries / 135,824,895 bytes (2,000 files on disk). Post-revert
  targeted 17 OK; quick 425/57 43.0 s; normal 640/80 1 flaky timing failure
  (isolated OK 38.4 s; unchanged-code clean baseline 874db42 489.3 s).

## 2026-12-16 21:05:00 -0500
- Planner #18 pre-registered sentinel-only pit-in runtime attempt 1: sandbox
  AIW `TeamIndex=51` count 1 (sha `1ee1b9fd...`), GDB unchanged (no
  PitOrder/NumberSharingPit), session loaded (`PlayerFile::Restart`, 0
  minidumps, cockpit 97.4% non-black / 22,418 colors) but trace still 1
  `No pit-spot assigned` -> success criteria not met; fallback triggered,
  next single variable GDB `PitOrder`/`NumberSharingPit` alone. Pit-in/sentinel
  budget 1 attempt spent; full-lap stays 2/4. Evidence archived
  `runtime-evidence/velopark-pit-sentinel-cell5-20261216/`; archive synced
  1,989 entries / 131,394,739 bytes (1,990 files on disk).

## 2026-12-16 20:45:00 -0500
- Planner #14-#17: `track_to_gtr2._normalize_aiw_pit_sentinel()` synthesizes
  stock-shaped AIW `TeamIndex=51` player pit sentinel (last-team PitPos/PitOri
  + 3x zero GarPos/GarOri/ScrPos/ScrOri matching 34/34 stock sentinel shape;
  record-only diff; idempotent; loose+archive AIW call sites; report field
  `aiw_pit_sentinel`); GDB PitOrder/NumberSharingPit deferred. 4 regression
  tests pin stock shape and exactly-once append; targeted 17 OK; quick 425/57
  0 fail 8 skip 72.5 s; normal 640/80 0 fail 10 skip 489.3 s. Velopark regen
  new scratch dir confirmed `aiw_pit_sentinel` fired once (`TeamIndex=51`
  count 1; AIW sha256 `1ee1b9fd...`; skybox normalization retained; scratch
  removed). Evidence under `runtime-evidence/velopark-pit-offline-diff-
  20261216/`; archive synced 1,981 entries / 127,069,101 bytes (1,982 files
  on disk). Pit-in runtime test next in own budget; full-lap attempt 3 separate.

## 2026-12-16 20:15:00 -0500
- Planner #13 integration: skybox generator scope check (GTL/Race07/RaceRoom
  source TRKs already stock `Instance=day`; track_to_gtr2 normalized; SCGT
  old-SCN adapter candidate follow-up), zero-attempt Velopark pit offline diff
  (converted AIW PITS/GRID/TELEPORT/AUX byte-identical to GSC source; zero
  converter pit loss; warning attributable to source-side absence of
  TeamIndex=51 sentinel present 34/34 stock AIW and PitOrder/NumberSharingPit
  32/34 stock vs absent GSC), and two full-lap attempts (both entered session,
  0 minidumps, 97.4% non-black render; no lap completion; default driver stuck
  at pit-exit turn, tuned driver stopped at main wp146 ~123,-279). Full lap
  not claimed; 2/4 attempts spent; pit-in runtime pending. Evidence archived
  under `runtime-evidence/velopark-pit-offline-diff-20261216/` and
  `runtime-evidence/velopark-full-lap-attempts-20261216/`; archive synced
  1,966 entries / 123,396,450 bytes (1,967 files on disk).

## 2026-12-16 19:40:00 -0500
- N35 resolved (4/4 final skybox discriminator): converted Race07 BMW 320si +
  skybox-normalized GSC Velopark variant rendered cockpit/world/sky normally
  (97.4% non-black / 22,405 colors vs v4 black 28.6%/11,903) and drove (name
  `BMW 320si E90 2008`, gear 0->1, 17.18 m, max 2.73 m/s, 0 minidumps; HAT
  valid). Root cause: GSC/rFactor `skyboxi Render=False -> CLOUDS -> Sky`
  hierarchy invalid in GTR2; permanent fix
  `track_to_gtr2._normalize_track_skybox` (stock GTR2 skybox hierarchy +
  `MASFile=skies_north.gtr`, no-op for stock/no-skybox). v5 regen
  `skybox_normalization` fired; TRK byte-identical to tested variant
  `e533ea94...`, other files = v4. Tests: targeted 13 OK, quick 421/57 0 fail
  8 skip 39.2 s, normal 636/80 0 fail 10 skip 581.7 s. Pit-spot warning
  reproduced on Velopark cell 3 (track-dependent). Evidence
  `runtime-evidence/converted-bmw-velopark-skybox-cell3-20261216/`; archive
  synced 1,952 entries / 120,646,238 bytes (1,953 files on disk).

## 2026-12-16 19:10:00 -0500
- Runtime cell 2 verified on standalone Wine 11.22 + DXVK: converted Race07
  BMW 320si 2008 on stock GTR2 Anderstorp entered session, telemetry name
  `BMW 320si E90 2008`, gear 0->1, 22.77 m displacement (25.33 m path), max
  6.85 m/s, 0 minidumps; cockpit rendered normally (43,677 colors, 97.4%
  non-black). FootController 6-key fix runtime-confirmed (no error); GTR2.exe
  SHA-256 `0d355d...` equals stock reference, historical `0x458080` patch not
  used/needed. Outcome (planner #8 a): black 3D frame is converted-track-specific
  (N35 narrowed); cell 2 gate/telemetry criteria met. Evidence
  `runtime-evidence/converted-bmw-anderstorp-20261216/`; archive synced 1,940
  entries / 117,636,035 bytes (1,941 files on disk).

## 2026-12-16 18:32:00 -0500
- GSC Velopark converted-track runtime cell 1: GMT new-layout header pairs +
  Table A generation (36-byte triangle records) fixed GTR2 HAT/entry crash;
  client rebuilt HAT `1,967,796` gzip / `2,721,718` bytes with counts
  `(48241,63713,29757)` and valid framing; trace reached `PlayerFile::Restart`;
  automated drive on converted AIW shifted gear 0->1, moved ~165 m, max
  8.13 m/s, 0 minidumps. Residual Wine 3D frame renders black (HUD/PIT OUT
  visible); `Clear=True`, GDB `*RGB`->`*Colour`/TestDay/`NorthDir`, and
  `FDirect01` removal tested negative (`docs/negative-results-index.md` §11).
  Discriminators (3/4): renames-off still black (mean 26.16, 12,036 colors, 0
  minidumps); flag-clearing-off fails at `Material global/local mismatch`
  before render; pixel stats confirm missing 3D pass. Cell 1 closed
  telemetry-only with residual N35. Evidence
  `runtime-evidence/converted-velopark-20261216/`; archive synced 1,931
  entries / 114,703,273 bytes (1,932 files on disk); details in
  `knowledge/topics/gtr2-runtime-re.md`.

## 2026-12-16 18:00:00 -0500
- N8/N28: F1C/NT2004 track packages installed into combined GTR2 tree with
  shared metadata: 4 track packages (F1C 1999_Albert_Park/Malaysia 2002_Sepang,
  NT2004 BassProShops500/Pennsylvania500), 43 package files/86.8 MB + 729 shared
  files/449.9 MB, 4 TRKs/2,085 mesh refs/0 missing/0 collisions, audit ok/0
  problems (2 known source-side warnings); report
  `install_tree_multititle_f1c_nt2004_20261216.json`; quick integration test.
## 2026-12-16 17:30:00 -0500
- GTR1 GMOTOR_GMT_1.00 geometry decoded via `gmt_semantic.read_gtr1_gmotor()` +
  `gtr1_to_gmt` fallback: Barcelona HOUSERED 240v/80t/5 submeshes,
  TOWERCONTROL 684v/350t/10, Spa TRACK 2997v/3337t/8; UV/geometry verified.
  Full GTR1 archive coverage now 36,128/36,128 decoded (0 failures); Barcelona/Spa
  packages 0 failed/0 audit problems; report `gtr1_gmotor_geometry_20261216.json`;
  quick tests updated.
## 2026-12-16 17:00:00 -0500
- N32: expanded target AIW evidence (`scgt_aiw_expanded_target_evidence_20261216.json`):
  F1C 67 track AIWs/72,723 wps (all 12 fields), NT2004 25 track AIWs/23,548
  wps (11/12; wp_event absent); target wp_score sector formula 72,605/72,656 &
  23,440/23,548; wp_perp F1C median 4.54e-5, NT2004 normal-aware larger error;
  old SCGT wp_width ordering 13,809/13,809 matches target invariants; target
  wp_dwidth not reducible to single width equality; old 4-field wp_score
  checkpoint/sector remains unproven (field0 -1..13, field2 always 0, field3
  outside 0..2 10,743/13,809); full old-schema synthesis still blocked.
## 2026-12-16 16:30:00 -0500
- N28/N16: extended `track_audit_harness.py` with `f1c`/`nt2004` RAR-overlay
  converters and scoped metadata-delta source view (layout configs + unique
  parent AIW/CAM). F1C Sepang + NT2004 Pocono harness cases clean (AIW/GDB drops
  0 unexplained; NT2004 10 source-only AIW tags design-dropped as rFactor-only;
  TRK schema drops 0); reports `harness_f1c_sepang_20261216.json`,
  `harness_nt2004_pocono_20261216.json`, aggregate
  `track_audit_harness_f1c_nt2004_20261216.json` (cumulative 26 cases: 21 clean
  + 5 classified); quick tests updated.
## 2026-12-16 16:00:00 -0500
- N15: triaged all 3 F1C/NT2004 RAR-overlay track material warnings
  (`material_warning_triage_f1c_nt2004_20261216.json`): F1C BLUE GRAVEL
  (ALPHDT06.gmt, Malaysia/2002_Sepang, suggest GRVL) and NT2004 GREENTARMAC
  (BLDG11.gmt, Pocono Pennsylvania500/Pocono500, suggest ROAD), all source-side
  advisory no-rename, audit problem_count 0. `rar_track_to_gtr2.py` retains
  material warning names/samples and supports `--only`; quick assertions added.
## 2026-12-16 15:30:00 -0500
- N9/N16: added `rar_track_to_gtr2.py` + `track_to_gtr2.build` config overlay/
  referenced-only/SearchPath-name support; full RAR-overlay track batches:
  F1C 67/67 layouts (17 locations), 431 archives/43,129 converted/44,778 copied/
  87,907 written, 72,723 AIW waypoints/37,630 TRK mesh refs, 0 audit problems
  (417.45 s; 1 advisory material warning Malaysia/2002_Sepang;
  `f1c_track_config_overlay_20261216.json`); NT2004 37/37 event layouts
  (24 locations), 172 archives/19,079/10,146/29,225, 34,322 AIW waypoints/
  17,701 mesh refs, 0 audit problems (80.75 s; 2 advisory material warnings
  Pocono events; shared parent AIW/CAM fallback; `nt2004_track_config_overlay_20261216.json`).
  Quick tests `tests/test_rar_track_to_gtr2.py`; docs corrected.
## 2026-12-16 15:00:00 -0500
- N9: added `config_archive.py` + `vehicle_batch.py` auto RAR4 config-archive
  overlays (`main.dmp`, `unar` extraction to scratch, per-model SourceVFS
  overlay, root shared `.gen` discovery fix). Full clean batches: F1C 44/44
  model roots/88 cars/5,154 meshes/18,174 members/352 textures (33.36 s;
  21 non-fatal gear-ratio warnings; `f1c_all_vehicles_20261216.json`) and
  NT2004 68/68 roots/68 cars/9,540 meshes/18,279 members/1,058 textures
  (42.84 s; `nt2004_all_vehicles_20261216.json`), both 0 invalid/audit problems.
  Corrected earlier MAS-only gap record: RARs carry F1C 68 AIW/71 GDB/68 SCN
  and NT2004 26 AIW/42 GDB/38 SCN configs for pending track overlay conversion;
  quick tests added.
## 2026-12-16 14:30:00 -0500
- N32: added SCGT all-layout batch conversion (`layout_detail_groups`,
  `convert_all_layouts`, CLI `--all-layouts`): 40 groups/160 SCN1..4 detail
  variants (SCN4 highest detail; ATLN 257→422 instances, ViewBPD 200→350);
  40/40 SCN4 layouts converted in 127.66 s, 27,061 VRL→GMT (per self-contained
  package), 5,113 copied members, 21,359 TRK instances, 40/40 audit-clean/0
  problems; 2 source-side `VEGA.MAS/FNCE02.VRL` failed/omitted in VEGA4/VEGN4
  and 1 RMSP4 `xpitin` nonzero transform skipped; report
  `scgt_track_all_layouts_20261216.json`; quick tests updated. Old-schema AIW
  synthesis still blocked; runtime unvalidated.
## 2026-12-16 14:00:00 -0500
- N32: added stock GTR2 target-semantics evidence
  (`scgt_aiw_target_semantics_20261216.json`) over 34 stock AIWs: GRID⊆TELEPORT
  34/34, TELEPORT 104 contiguous, same-index positions differ median 129.266 m;
  PITS 3× garage/pit with 4-value Gar/Scr records; inline comments map wp_width/
  wp_dwidth/wp_path/wp_galpha/wp_groove_lat/wp_event/wp_score/wp_branchid;
  full old-schema AIW synthesis remains blocked; quick test added.
## 2026-12-16 13:30:00 -0500
- N9/N32: `track_source_gap_report.py` adds F1C root + archive member/extension
  totals; fresh report confirms F1C 19 locations/143 archives/17,299 members and
  NT2004 26/119/19,126 with 0 config members (media-only, no-configs-in-loose-or-
  archives, 0 read errors); SCGT contrast 61/16,070 with 160 SCN/29 AIW/5 PRT/
  56 VEH/1 VHS; report `track_source_gap_f1c_nt2004_20261216.json`; layout
  conversion blocked source-side, no fabrication; test updated.
## 2026-12-16 13:05:00 -0500
- Stage 16 input fix: `gtr2_drive_linux.py` converts PLR DIK scan codes to X11
  keycodes (DIK+8), focuses top-level GTR2 window, and scratch PLR enables Mouse
  Steering/Throttle/Brakes=1 + keyboard bindings; 25 s automated stock run
  verified gear 1, steer -0.98, 113.87 m movement, max 7.73 m/s with valid
  telemetry; evidence `stock_stage16_drive_success_20261216.*` archived,
  archive synced 1,919 entries/113,120,849 bytes; `tests/test_plr_bindings.py`
  regression added; full-lap and converted matrix remain.
## 2026-12-16 13:00:00 -0500
- N9: added `f12000_car_to_gtr2.py` + quick tests converting F1 2000/F1CS2000
  legacy `.VEH` cars and team VRLs; full batches 25/25 clean in each corpus
  (531 VRLs/corpus, 21/car, 0 audit problems, 136 unmapped/fallback fields/car
  classified, residual stock TALENT driver_arms textures); reports
  `f12000_all_vehicles_20261216.json`, `f1cs2000_all_vehicles_20261216.json`;
  F1C/NT2004 archive-only gaps remain.
## 2026-12-16 12:50:00 -0500
- Restored local runtime via standalone user-local Wine 11.22 modern-WoW64 +
  Vulkan (`docs/wine-runtime-bootstrap.md`, `tools/bootstrap_wine_runtime.sh`);
  added `wine_runtime_probe.py` + `tools/wine_probes/wine_probe.cpp` layered
  capability probes; fresh-prefix 15/15 stages pass (32/64 PE, GDI/X11, Vulkan
  GTX 1060 logical device, builtin+DXVK D3D9, D3DX9, DirectSound8, DirectInput8,
  shm, debug API, GTR2Config dialog, GTR2 menu). Stock Ferrari 360 + Anderstorp
  FREE PRACTICE session monitor/cockpit rendered via DXVK; telemetry map present
  (Ferrari 360 Modena/gear 0); evidence archived under
  `runtime-evidence/standalone-wine-20261216/`; archive 1,916 entries/112,317,525
  bytes. Added `docs/windows-dependency-classification.md` A-E audit, corrected
  UMU-Proton device-manager access-check claim, rescoped negative-results/runtime
  docs and AGENTS plain-Wine rule to the old Vulkan-disabled 11.21 build only;
  initial stage-16 25 s drive attempt left rpm 1926/gear 0/steer 0.00 (archived
  input-delivery/focus investigation, not a converter defect); stage 16 motion
  telemetry + converted matrix remain next.
## 2026-12-16 12:30:00 -0500
- N15/N8: audit_install_tree aggregates per-track material warning counts/names/
  samples; full scan of 2,938 GMTs in fresh combined RR2 Imola + BMW
  Nuerburgring + SCGT ATLN1 tree found 0 parse errors and 91 advisory warnings
  (Imola LIGHT_GRASS_WEED 85 + BLINN_TEXTURE_GRASS_DIRT_021_BAKE 5;
  Nuerburgring ÌÌÌÌGRASS1B 1; ATLN1 0), all source-side no-rename suggest GRAS;
  report `combined_material_fidelity_20261216.json`; quick aggregation test added.
## 2026-12-16 12:00:00 -0500
- N32: `scgt_aiw_mapping.py` adds `partial_aiw_draft`/CLI draft adapter emitting
  emit-ready-only wp_pos/wp_width/derived wp_perp (explicit non-valid GTR2 draft,
  blocked zero-tangent comments, omitted sections/fields/blocker report/SHA-256);
  ATLD.AIW draft 460 waypoints 460/460/460 emitted, 0 blocked tangents archived
  (`scgt_aiw_partial_draft_ATLD_20261216.txt`); mapping report refreshed/tested.
## 2026-12-16 11:30:00 -0500
- N8/N15: assembled fresh multi-title combined track install tree from RaceRoom2
  Imola_2008 + BMW Nuerburgring + SCGT ATLN1 plus 729 shared metadata files:
  3 packages/1,936 files/315.5 MB, 4 TRKs/2,643 mesh refs/0 missing/0 collisions,
  audit ok/0 problems; expected track-only global gaps recorded
  (`install_tree_multititle_20261216.json`); quick multi-track test added.
- N32: `scgt_aiw_mapping.py` decision_report (8 items) classifies GRID opt-in
  only, PITS blocked incomplete, TELEPORT blocked, wp_pos/wp_width direct,
  wp_perp derived+pointer-check, wp_score blocked checkpoint, missing fields
  blocked/no-fabrication, source-only drop/report; report refreshed/tested.
## 2026-12-16 11:20:00 -0500
- SCGT `.VEH` physics mappings: front_brake_distrib→RearBrakeRange/Setting,
  auto_shift_rpm→UpshiftAlgorithm exact RPM, explicit EngineInertia/IdleThrottle
  provenance, mapped fields removed from unmapped list; 56/56 clean batch with
  13 applied/70 unmapped per car (was 9/76); reports
  `scgt_all_vehicles_physics_20261216.json`,
  `scgt_vehicle_physics_mappings_20261216.json`; archive 1,901 entries/
  110,203,747 bytes.
## 2026-12-16 11:05:00 -0500
- Fixed GMT material-start heuristic (`PITWAL01.GMT` `PTBRCKWAL01` false L0 hit):
  empty material names 143 -> 0, unique names 5,223 -> 5,211, 85 advisory
  warnings unchanged; quick `test_gmt_tool` synthetic regression; refreshed
  report `resolved_packages_material_fidelity_20261216.json`; archive 1,899
  entries/110,130,714 bytes.
## 2026-12-16 11:00:00 -0500
- N15: added `validate_materials.inspect_gmt_materials/scan_material_tree` +
  CLI `--scan-tree` + quick tests; fixed full canonical prefix matching
  (`RDGRASS`/`FLDGRASS` false positives removed, -232 warnings); full scan of
  79 regenerated AMS/SCE/Copa/F1 2001 packages: 345 archives/118,044 GMTs/
  228,074 meshes/5,223 materials, 0 parse errors/invalid indices, 85 advisory
  warnings (ASPHALTROOF 38, GRDIRTB 40, HILLGRASS 5, RDGRAVELC 2), 143 empty
  material-name records; report `resolved_packages_material_fidelity_20261216.json`.
## 2026-12-16 11:00:00 -0500
- N15/N28: audit_package captures material warning samples/names; triaged Imola
  5 warnings as source-side `LIGHT_GRASS_WEED` advisory prefix naming (suggest
  GRAS, no rename, problems 0; `material_warning_triage_rr2_imola_20261216.json`).
  Added 10 fresh harness cases (AMS/Copa/SCE/Lexus/Superleague/TopRace/TC2000/
  F1 2002 clean; F1 2000/F1CS2000 MONTREAL source-side old-AIW wp_score warnings),
  aggregate remaining report now 14 new cases (12 clean/2 classified); cumulative
  24 cases (19 clean/5 classified) + NT2004 classified source gap.
## 2026-12-16 10:50:00 -0500
- N13: added `media_tool.terrain_sampler_aiw_error()` + synthetic/Donington
  tests; 6-track GTR2 validation mesh-vs-AIW median 0.10 m, 5/6 p90 0.102-0.110 m
  (Enna 583 off-mesh missing); stock HAT_Dedicated p90 >10 m on 4/6 tracks
  (Donington 16.82, Spa 42.14, Imola 24.99, Monza 25.16), correcting prior
  overlapping-geometry interpretation; report `hat_mesh_aiw_validation_20261216.json`.
## 2026-12-16 10:30:00 -0500
- N15/N28: harness adds `bmw`/`scgt` converters and loose `.gmt` audit
  sampling; fresh RaceRoom2 Imola_2008/Laguna_Seca, BMW Nuerburgring and SCGT
  ATLN1 cases all status clean (4/4, 0 audit problems; Imola 5 advisory material
  warnings; delta clean where applicable), fresh NT2004 source-gap confirms
  no-configs-in-loose-or-archives; aggregate
  `track_audit_harness_remaining_20261216.json`; cumulative 14 harness cases
  (11 clean + 3 classified residuals).
## 2026-12-16 10:20:00 -0500
- All 24 old-failed SCE track layouts regenerated/audited: 48,269 converted/
  6,355 copied/0 failed/54,624 written (old 46,784/6,355/1,485/53,139); 24/24
  audit-clean/0 problems (24 TRKs/24,162 AIW waypoints/24 GDB/120 sampled GMTs);
  26/26 failed archive entries resolved across 14/14 unique location-archives;
  report `sce_failed_layouts_resolved_20261216.json` + `sce_failed_layouts_resolved_v6_20261216/`.
## 2026-12-16 10:00:00 -0500
- All 36 old-failed AMS track layouts regenerated/audited: 53,309 converted/
  8,549 copied/0 failed/61,858 written (old 50,864/8,531/2,445/59,395);
  36/36 audit-clean/0 problems (36 TRKs/657 mesh refs/44,751 AIW waypoints/47 GDB/
  180 sampled GMTs); all 46/46 old AMS failed archive entries resolved; report
  `ams_failed_layouts_resolved_20261216.json` + `ams_failed_layouts_resolved_v6_20261216/`.
## 2026-12-16 10:00:00 -0500
- N32: added `scgt_aiw_mapping.py` + quick tests; parsed 27 track AIWs
  (13,809 waypoints/620 slot records: 576 grid-capable, 599 pit-capable, 555
  both, 21 grid-only, 44 pit-only; 0 pointer/count problems) with mapping plan
  (GRID candidate; PITS partial; TELEPORT blocked; `wp_pos`/`wp_width` direct;
  `wp_perp` derived calibrated 12 AIWs/8,553 points median 2.01e-4; `wp_score`
  partial; 7 GTR2 required fields blocked); report
  `scgt_aiw_mapping_20261216.json`; full AIW synthesis remains blocked.
## 2026-12-16 09:30:00 -0500
- Re-audited archived AMS/SCE/Copa failed track archives with current decoder:
  21 archives/24,069 members all converted 0 failed (all 14 SCE 12,845; Copa
  TarumaPatch 261; 6 AMS representative 10,963; + prior CaruaruMesh 722);
  representative v6 packages Caruaru 776/0/1,238, BolognaHistoric 1,663/0/1,923,
  Taruma 2,569/0/2,817 all audit-clean 0 problems; 40 other AMS old failed archives
  bounded-unscanned; reports `failed_track_archive_reaudit_20261216.json` +
  `failed_track_reaudit_v6_20261216/`.
## 2026-12-16 09:30:00 -0500
- N32: added `scgt_track_to_gtr2.py` + quick tests converting SCGT archive-only
  track geometry/TRK/GDB; probe 160 SCN/68,773 instances -> 4 non-rendered
  nonzero transforms, 0 missing/only-shared ObjFile refs (53 archives);
  representative ATLN1 465 VRL→GMT/129 BMP, 257 TRK instances, audit 0
  problems, report `scgt_track_conversion_20261216.json`; old-schema AIW
  synthesis remains blocked/classified.
## 2026-12-16 09:15:00 -0500
- F1 2001 v6 track packages regenerated with fixed MTS decoder: 18 packages
  (17 race + Pits) 13,897 converted/5,484 copied/0 failed/19,381 written;
  18/18 audit-clean/0 problems (18 TRKs/10,245 mesh refs/17,822 AIW waypoints/
  90 sampled GMTs); recovered TYRES09/TRESHD11/PPL122 gmt members present;
  reports `f12001_tracks_v6/`, `f12001_track_packages_v6_20261216.json`;
  refreshed coverage `track_coverage_archived_20261216.json`.
## 2026-12-16 09:05:00 -0500
- F1 2001 prefixed CUBE MTS 4.01 embedded-marker fix: `parse_cube_scene()` keeps
  plain-file material-magic skip and prefers versioned header for prefixed
  payloads; `TYRES09.MTS`/`TRESHD11.MTS`/`PPL122.MTS` now decode (2/3/2 meshes,
  source materials/UVs); F12001 full scan 11,365/11,365 converted, 0 failed;
  cumulative MTS family 90,419/90,419; report
  `f12001_prefixed_mts_20261216.json`; quick 402/normal 614 tests pass.
## 2026-12-16 09:00:00 -0500
- N13/N16: added `track_metadata_decision_report.py` + quick tests; 25 track
  title roots scanned, 147 valid source HATs -> 24 stock template-transfer
  layouts/84 regeneration/593 source-side omission; aggregated 23 archived
  metadata-delta/harness cases (23 clean, 112 explained AIW drops); report
  `hat_track_metadata_decisions_20261216.json`; RaceRoom converter omits
  source `.hat` caches for regeneration.
## 2026-12-16 08:40:00 -0500
- N12: resolved Top Race 2009 / TC 2000 Baires `JET.GMT` `no_gsc_geometry`
  skip (old-layout rf1 descriptor at 0x2EE, 2 mod 4) by scanning all byte
  offsets in `gmt_semantic.find_submeshes()` with existing validation retained;
  decodes 180 vertices/612 indices/204 faces/material JET; Baires archive rerun
  2,142/2,142 per title, 0 failed; report
  `toprace_tc2000_baires_jet_20261216.json`; synthetic + corpus tests added;
  normal 612 tests / quick 401 tests pass.
## 2026-12-16 08:30:00 -0500
- N7/N21: audio_ui_inventory now scans game-level Sounds/Audio/UIData roots and
  resolves 26,337/27,881 `.aud/.sfx` refs against 9,663 game sound files;
  added bounded referenced-WAV staging into target `GameData/Sounds` with
  hashes/limits/conflict reporting and real Race07 Amazon/GSC Vectra probes;
  reports `audio_ui_inventory_20261216.json`, `audio_ui_stage_*_20261216.json`.
## 2026-12-16 08:00:00 -0500
- N5: optional GTR2-template aero/diffuser upgrade keys applied to per-vehicle
  HDC variants (25 RF1 variants; 0 invalid); virtual engine modifiers (708) and
  target-absent keys (283) classified; unresolved CAS style/token/missing-mesh
  classes and dropped `.veh` key provenance surfaced with tests; report
  `rf1_n5_upgrade_classification_20261216.json`.
## 2026-12-16 07:45:00 -0500
- N6 documented physics compatibility matrix: parsed 385 ISI HDV/Engine doc
  keys; 24-family + 887-key matrix with explicit classifications/mappings;
  `docs/physics-compatibility.md` and `physics_compat_matrix_20261216.json`;
  tests added; no unproved rescale.
## 2026-12-16 07:30:00 -0500
- Added NT2003 Homestead400 fresh harness audit/delta (clean: 498 meshes/960
  members/497 mesh refs); aggregate now 10 cases (7 clean/3 classified).
## 2026-12-16 07:15:00 -0500
- Added Volvo Gothenburg fresh harness audit/delta (clean: 406 meshes/891
  members/485 textures, 0 problems); aggregate now 9 cases (6 clean/3 classified).
## 2026-12-16 07:00:00 -0500
- N12 correction: previous GSC-family track mesh reject negative was resolved by
  adding `0x20004031` to `gmt_semantic.MAGIC_LO`; fresh 9-family triage
  `track_reject_triage_20261216.json` 746/746 converted, 0 failed.
## 2026-12-16 06:30:00 -0500
- N31: refreshed 25-title media gap report `media_gap_20261216.json` with
  accurate Bink/ANM/NASCAR hdr-dat/UI status notes; stale “no Bink converter”
  report replaced; unsupported packaging integration classified.
## 2026-12-16 06:00:00 -0500
- N28 repeatable track audit/delta harness (`track_audit_harness.py`, tests);
  `track_package_report.audit_package` resolves loose nested mesh files.
  8 fresh dated cases: 5 clean (GSC/GTL/GTR1/NASCAR/RF1), 3 classified
  residuals (F1 Austria, Race07 Monza stock-GTR2 archives, RaceRoom Hockenheim);
  aggregate report `track_audit_harness_fresh_20261216.json`.
## 2026-12-16 05:30:00 -0500
- N8 representative end-to-end install tree: GSC VectraGT_SC + Velopark +
  StockV8 Talent (34/34) + root global class GDB + championship GDB + full
  shared metadata wiring (729 files/4 dirs/449.9 MB, 0 missing); combined
  GameData audit status ok / 0 problems; report `install_tree_gsc_full_20261216.json`.
## 2026-12-16 05:00:00 -0500
- F1 2001/F1 2002 vehicle batches clean (29 cars each): per-vehicle CAS
  `Team.mas` resolves to team `TEAM.gtr`; HDV `[ENGINE]` blocks synthesize
  per-team `.eng` and HDC `Normal`/`RestrictorPlate` references; reports
  `f12001_full_batch_20261216.json`, `f12002_full_batch_20261216.json`.
## 2026-12-16 04:30:00 -0500
- Full AMS vehicle batch: 43/45 model roots and 1,307/1,310 cars clean
  (12,026 meshes/27,469 members/6,529 textures; 2 roots/3 cars source-side
  missing HDV absent loose+AMS.exe) after adding `0x20004031` to
  `gmt_semantic.MAGIC_LO`, preserving `&` in MeshFile names, and stripping
  stray trailing HDVehicle quotes; Race07 rerun clean 119/119 with tire
  warnings cleared via series-ancestor `.tyr` resolution.
## 2026-12-16 04:00:00 -0500
- Race07 full batch clean 119/119 model roots / 823 cars / 7,577 meshes /
  19,713 members / 5,547 textures (168.77 s); nested CAS search paths, external
  shared series config bundling, and bare GearFile resolution fixed.
## 2026-12-16 03:45:00 -0500
- Completed N30: RaceRoom1 3/3 models/38 cars/192 meshes/512 members/240 textures
  (35.29 s) and RaceRoom2 6/6/102/459/1,239/593 (73.62 s) clean after shared
  HeadPhysics/Sounds stub normalization; Volvo clean; reports archived.
## 2026-12-16 03:30:00 -0500
- NumPy-vectorized JCA Blowfish + schedule cache + fast XOR (281 KB 0.597→0.020 s);
  full Volvo vehicle batch clean 8/8 models/16 cars/444 meshes/962 members/210
  textures in 50.23 s (`volvo_full_batch_20261216.json`).
## 2026-12-16 03:15:00 -0500
- AMS diverse vehicle sample (BoxerCup/F_Vee/Puma P052/StockV8_2015): 102 cars,
  3/4 clean; StockV8_2015 source-side 4 failed encrypted GMT members causing 120
  unresolved CAS refs; report archived.
## 2026-12-16 03:05:00 -0500
- SCGT full car batch (`--all`): 56/56 `.VEH` strict-valid/audit-clean, 336/336
  CDB VRLs, 7.6 s; report `scgt_all_vehicles_20261216.json`; quick batch test.
## 2026-12-16 02:50:00 -0500
- Fresh normal tier: 562 tests / 74 modules / 0 failures / 10 skipped / 550.2 s;
  quick 353 / 51 / 0 / 8 / 63.7 s host load.
## 2026-12-16 02:35:00 -0500
- Added `install_tree.wire_shared_stock_metadata()` / CLI shared metadata wiring
  (hash manifest, default shared Team files + optional Locations/shared, Sounds,
  parent UIData/Music), quick test, real probe report (5 files/12.49 MB, 0 missing).
## 2026-12-16 02:20:00 -0500
- Fresh normal tier after N8 championship GDB: 561 tests / 74 modules / 0
  failures / 10 skipped / 586.1 s; quick 352 / 51 / 0 / 8 / 38.8 s.
## 2026-12-16 02:10:00 -0500
- Added `install_tree.write_championship_gdb()` / `--championship-gdb` for
  stock-schema championship/root event GDBs from installed classes/TRK stems
  with SceneOrder, idempotence and audit matching; quick test added (N8).
## 2026-12-16 01:55:00 -0500
- Fresh normal tier green after SCGT/N2: 560 tests / 74 modules / 0 failures /
  10 skipped / 584.0 s; quick 351 / 51 / 0 / 8 (91.6 s host load).
## 2026-12-16 01:40:00 -0500
- Finished N2: local/shared MAS refs use SourceVFS lookup + explicit
  `ambiguous_mas_refs` precedence/candidates; tests added; relative `..`
  normalization fixed; N2 closed.
## 2026-12-16 01:25:00 -0500
- Added `scgt_scene.py` Scene.mas parser/classifier (160 SCN/27 track AIWs with
  13,809 waypoints/2 terrain/5 PRT), GDB metadata synthesis, quick tests and
  archived report; corrected earlier slot-only AIW finding; documented TRK/AIW
  blockers.
## 2026-12-16 01:10:00 -0500
- Added SCGT `.VEH`/CDB car-package converter `scgt_car_to_gtr2.py` with explicit
  mapping provenance/units, VRL→GMT archive, representative G01BMWA strict-valid/
  audit-clean package, archived report and quick test; track SCN/AIW/PRT adapter
  remains open.
## 2026-12-16 00:55:00 -0500
- Routed shared gear/tire helpers through SourceVFS.lookup (overlay/embedded
  precedence, ambiguity reporting, CRLF GearFile fix) and material texture
  resolution through VFS-archived image entries (same-stem/constructed aliases);
  tests added.
## 2026-12-16 00:45:00 -0500
- Added `SourceVFS.lookup()` deterministic relative/exact/basename lookup with
  ambiguity reporting and routed `.car/.inccar` include expansion through VFS
  (overlay-only/case-insensitive paths supported); tests added.
## 2026-12-16 00:45:00 -0500
- Track source-gap report probes archive member configs: NT2004 none across
  119 archives; SCGT Scene.mas old SCN/AIW/PRT + VEHICLE.MAS evidenced as
  archive-only custom-mapping task; test added; docs/report refreshed.
## 2026-12-16 00:35:00 -0500
- Fixed run_tests skip accounting (actual skip events/details; SKIP lines) and
  audited exact skips: 8 quick / 10 normal optional sample/binary skips;
  normal 551/0/10 (74 modules, 552.7 s), quick 342/0/8 (51 modules, 40.1 s);
  N33 closed; full skip list in docs/testing-protocol.md.
## 2026-12-16 00:15:00 -0500
- Added `track_source_gap_report.py` + test; archived 21-title/662-layout loose
  track config availability report (NT2004/SCGT archive-only; Race07/NASCAR/
  NT2003/F1/AMS gaps classified); §13 N15/N16 docs.
## 2026-12-16 00:10:00 -0500
- Added experimental mesh-derived HAT terrain extraction/sampling/generation
  functions + quick tests; Donington probe archived (412 terrain GMTs/223,979
  triangles; median 1.27 m, p90 21.29 m vs stock HAT) -> documented limit, AIW
  default kept.
## 2026-12-16 00:00:00 -0500
- Mapped RF1 `DamageFile=damage` to stock-shared `damage.dmg` (27x) with
  report samples; unresolved hdc 29→2 (parent-shared `doublewishbone.pm`);
  rF3.mas 30 source-side members classified; RF1 rerun archived; quick 340/0/3.
## 2026-12-15 23:50:00 -0500
- Added `install_tree.ensure_full_class_tag()` + `write_global_class_gdb()` /
  `--global-class-gdb` (stock `FULL` tag 144/145 evidence, `SpecialClasses`
  root filter GDB, idempotent, audit/test); quick 339/0/3 (67.8 s host load).
## 2026-12-15 23:40:00 -0500
- Fixed NASCAR CAS multi-token/no-space `.mts` rewrite, loose `.mts` conversion,
  and cross-dir `.car` refs; NSR clean 181/594/3,328/1,533 (0 unresolved from
  5,457), NT2003 clean 69/391/1,365/760 (0 unresolved from 69). Normal tier
  recorded 544/0/5 in 74 modules (606.2 s); quick 338/0/3 (35.4 s).
## 2026-12-15 23:20:00 -0500
- Completed Race07 N14 material-aware unresolved-context pass:
  `race07_to_gtr2` emits unresolved contexts; new `race07_unresolved_context.py`
  + 7 quick tests; archived `race07_unresolved_material_context_20261215.json`
  (107 refs/150 instances, 98 with contexts, 32 missing/61+14 ambiguous, 0 unique
  resolver misses); quick 335/0/3 in 51 modules (33.5 s).
## 2026-12-15 23:15:00 -0500
- Added `track_to_gtr2.py` shared parent-location AIW/CAM/GDB/CIN fallback + tests;
  audited NASCAR SimRacing Nazareth and NT2003 Homestead_Miami (both clean);
  combined 15-package track audit/delta reports archived.
## 2026-12-15 22:50:00 -0500
- Recorded SCGT N32 probe findings: CDB VRL sample converts via existing path;
  `.VEH` 66 keys only mass/inertia name-share `.hdc`; Scene.mas old AIW has
  slot/terrain only (no waypoint path), 160 old SCN, 5 PRT ObjFile refs.
## 2026-12-15 22:45:00 -0500
- Created durable 3.6 GB restored-runtime backup at `../gtr2-restored-runtime-20261215/`
  (symlinks/text refs rewritten; backup `umu-run cmd.exe /c ver` exit 0 Windows
  10.0.19045); updated runtime/tmpdir docs, current-mission N27, archive
  RESTORED_RUNTIME + manifest (1,649 entries / 104,119,067 bytes).
## 2026-12-15 22:45:00 -0500
- Install-tree audit: root/track/championship GDB boundary-safe class matching,
  session/championship metadata inventory and parent UIData/Music counts; test
  added; stock GTR2 control refreshed; §13 N8/N15 docs.
## 2026-12-15 22:40:00 -0500
- Added vehicle package `issue_taxonomy` buckets + tests (N29 partial) and
  `AUD_SOURCE_NUMERIC_BOUNDS`/`aud_source_range_warnings` classification in
  `audio_ui_inventory.py` with test (N7 partial); quick 328/0/3 in 50 modules
  (31.0 s).
## 2026-12-15 22:32:00 -0500
- Generated/indexed `docs/physics-compatibility.md` + refreshed archived
  `physics_compat_post_decrypt_20261215.json`; documented audio/UI per-family gap
  table in vehicles topic; archive synced to 1,649 entries / 104,118,006 bytes;
  quick 326/0/3 in 50 modules (31.1 s).
## 2026-12-15 22:30:00 -0500
- F1 filename position tokens (`<1234>/<12>/<34>`) + CAS `.mts/.vrl`→`.gmt` rewrite
  implemented and tested; preliminary F1/NASCAR vehicle batch reports archived
  (F12001 unresolved 371→141, F12002 372→117, NSR 11,545→5,457, NT2003 571→69;
  F12000 legacy VHS 25 cars invalid, F1C/NT2004 0 models). Archive synced to
  1,648 entries / 104,082,541 bytes; quick 326/0/3 (50 modules, 30.9 s).
## 2026-12-15 22:20:00 -0500
- Added `hat_safety.py` metrics/validator + tests (N13 partial); `SourceVFS` collision
  precedence/provenance reporting + `test_source_vfs.py` (N2 partial);
  `physics_compat_report` JCA/gMb decrypt + `--markdown` table + test (N6 partial);
  `archive_manifest_sync.py` reusable archive manifest/README sync helper (archive
  now 1,643 entries / 104,020,371 bytes); corrected Bink status note + test.
  Quick 325/0/3 in 50 modules (37.1 s).
## 2026-12-15 22:15:00 -0500
- Fixed legacy car conversion: loose old-layout/GSC GMTs convert in `convert_car`;
  gMb1.002f encrypted configs decrypt in `convert_car`/package auditor; mid-name
  `<N>` style tokens resolve numbered variants in converter/auditor. Full batches
  archived: GTL 29/29 (96 cars/3,607 meshes/13,903 members/201 textures, 0 invalid),
  GTR1 19/19 (232/2,855/5,113/960, 0 invalid; 152 external refs), Top Race 2/2
  (41/154/592/241), Superleague 2/2 (19/128/445/91), TC2000 1/1 (36/277/685/185,
  14/14 hdv), Lexus 1/1 (11/94/217/11). Quick 317/0/3 in 48 modules (35.9 s).
## 2026-12-15 22:05:00 -0500
- Added `tmp_paths.py` central TMPDIR helpers + `tests/test_tmp_paths.py`; switched
  predictable output defaults in `gtr2_drive_linux.py`/`gtr2_x11_nav.py`/
  `gtr2_screen_nav.py` to random 0600 files under `${TMPDIR:-/tmp}/opencode`.
  Documented scratch audit/staging grace in `docs/tmpdir-policy.md` (65 user-owned
  candidates; other-user dirs untouched; 0 active proc refs). Quick 314/0/3 in 48
  modules (36.1 s).
## 2026-12-15 21:55:00 -0500
- Truth-pass round 2: refreshed conversion dashboard + stale docs/matrix/coverage/
  full-plan/CAPABILITIES/corpus/SUMMARY/README/FEATURES/current-mission references,
  tracked `AGENT_EXECUTION_DISCIPLINE.md`, fixed Bink status note, synced archive
  manifest/README (1,637 entries / 103,758,862 bytes). Added quick-tier
  `tests/test_docs_consistency.py` (7 tests) guarding docs + archive hash/bytes/counts.
  Quick tier now 312/0/3 in 47 modules (34.3 s).
## 2026-12-15 21:50:00 -0500
- Solved AMS embedded EXE configs: `.index` path→GUID + `.keyMan` GUID→key mapping
  plus `lzma86head` decoding resolves all 365 AMS vehicle-config resources; removed
  old AMS no-decompression special case. `resource_key_map()` added; tests updated
  (`test_gsc_exe.py`, 10 tests). Source-gap AMS 42→1,307/1,310 core-complete (364
  embedded entries, 0 decode failures; report
  `vehicle_source_gaps_post_ams_overlay_20261215.json`); `ARC_Camaro` batch clean
  (20 cars/124 meshes/385 members/101 textures). Updated capabilities/features/
  format-findings/tools-reference/vehicles topic/current-mission N1/N34.
## 2026-12-15 21:45:00 -0500
- Extended converted track audit/delta to 13 families (Copa/TC2000/Top Race/AMS
  added; 4/4 clean); combined 11/13 clean audit, 13/13 clean delta; source-side
  AMS geometry rejects/F1 residuals classified; archived reports.
## 2026-12-15 21:30:00 -0500
- Expanded `docs/current-mission.md` into the investigation-adjusted detailed plan:
  §6.1 drift/hygiene findings, §7 new ideas, §10 queue updates, §13.1 N1–N34 queue,
  §13.4.1 remaining work for N1–N23, supplemental cards N24–N34 (truth pass,
  consistency automation, TMPDIR/runtime ops, track audit harness, warning taxonomy,
  RaceRoom profiling, media/animation wiring, SCGT integration, test reconciliation,
  AMS cipher probe), §13.4.3 sprints and §13.4.4 guards. Updated `AGENTS.md` mission
  instructions and `knowledge/INDEX.md`/`README.md`/`docs/next-plan.md` pointers.
## 2026-12-15 21:15:00 -0500
- Refreshed handoff for 21:15 stop point: HEAD/origin `a11a0ca`, push history
  (`b172505..440bba5` 7 commits; `440bba5..a11a0ca` 1 commit; no-op push 0),
  git-push reporting clarification, current TMPDIR/test state, next moves;
  updated current-mission status, migration doc pushed-commit table. Quick
  305/0/3 (46 modules, 56.1 s).
## 2026-12-15 21:15:00 -0500
- Broadened converted track package audit/delta to 9 families (F1 2000/2001/
  2002, Superleague, Lexus added): 7/9 packages clean, source-side F1 AIW
  wp_score and missing tyres09 classified; delta 9/9 clean; archived extended
  reports; §13 N15/N16 docs.
## 2026-12-15 20:45:00 -0500
- Added `track_metadata_delta_report.py` + tests; archived 4-family converted
  track AIW/GDB/TRK/HAT delta report (all clean, only known design drops and
  source-side optional stock gaps); §13 N15/N16 docs; quick 300/0/3 (44 modules,
  33.7 s).
## 2026-12-15 20:15:00 -0500
- Audited bounded converted track packages across GSC/GTR/GTL/RF1 (4 packages,
  6 TRKs, 3,248 mesh refs, 0 problems/material warnings) and archived report;
  residual HAT absence/RF1 parent-content layout classified; §13 N15/N16 docs.
## 2026-12-15 19:45:00 -0500
- Added combined GameData install-tree audit (`install_tree.py
  --audit-existing`) + quick tests; archived stock GTR2 control audit; §13
  N8/N15 and capabilities/features updated.
## 2026-12-15 19:15:00 -0500
- Track semantic audit extended: HAT validation, TRK SearchPath/HATTarget/mesh
  closure, AIW/GDB metadata; install_tree diagnostics; quick tests; stock GTR2
  15-location control 0 problems; §13 N15/N16 updated.
## 2026-12-15 18:45:00 -0500
- Bounded AMS core-complete subset batch (42 cars, 4 roots): 2 clean
  (CamaroSS_SC/F_Truck_SC), 2 source-side invalid from 15
  `encrypted_no_submeshes` glass/body members; archived batch + failure triage
  reports; matrix/§13 updated.
## 2026-12-15 18:15:00 -0500
- Fixed duplicate empty GenString placeholder parsing (+ test, 66 F_Vee refs);
  source archive failure reporting; full SCE batch 21 roots/503 cars/3,617
  meshes/8,584 members (20/21 clean, F_Vee residual zero-face source GMT
  member); §13 N1/N3/N9/matrix updated.
## 2026-12-15 17:45:00 -0500
- Added `vehicle_source_gap_report.py` + test; archived SCE/AMS/GSC/Copa/RF1
  source taxonomy (SCE 503/503 core-complete via embedded overlay; AMS 42/1310;
  365 AMS embedded decode failures); fixed explicit-extension ref resolution;
  SCE F_Extreme batch clean via overlay; N1/N3/matrix updated.
## 2026-12-15 17:30:00 -0500
- Recorded current TMPDIR-migration session handoff in
  `docs/handoff-20261215.md` (preserved 15:25 pause handoff as appendix):
  repo/HEAD/origin state, clean `/tmp` runtime+scratch state, shared-TMPDIR
  caveats, test status, completed work, blocked gaps, next moves, key files;
  updated `docs/current-mission.md` status, INDEX handoff entries, and
  migration doc commit table. Quick 305/0/3 (46 modules, 33.9 s).
## 2026-12-15 17:23:00 -0500
- Added indexed `docs/tmpdir-migration-20261215.md` documenting the complete
  2026-12-15 TMPDIR/`/tmp` session: commits, before/after inventory, migration
  commands/verification, runtime symlink/ICD fixes, sanity checks, outside-git
  `.bashrc`/archive changes, pitfalls, reproduce commands, current state and
  follow-ups; linked from policy and cleanup-archive topic. Quick 305/0/3
  (46 modules, 33.0 s).
## 2026-12-15 17:03:00 -0500
- Recorded shared-TMPDIR operational instructions in `AGENTS.md`,
  `docs/tmpdir-policy.md`, `docs/resource-limits.md`, and this archive topic:
  respect filesystem maximum size, monitor `df -h "${TMPDIR:-/tmp}"`, clean our
  own unneeded scratch as we go/when space runs low, handle ENOSPC gracefully,
  and use secure random names via `mktemp`/Python `tempfile`. Quick 305/0/3
  (46 modules, 31.7 s).
## 2026-12-15 17:00:00 -0500
- Implemented per-vehicle upgrade `HDV=` physics variants (hdv + engine .ini
  arithmetic, dedup `.hdc`/`.eng` outputs, ref rewrites, unresolved virtual key
  reporting, duplicate-line preservation) + upgrade-aware source-compare mass;
  tests added; RF1 full 13/13 and GSC full 2/2 clean; §13 N5/N3/N9 updated.
## 2026-12-15 16:55:00 -0500
- TMPDIR migration robustness review: documented `/tmp` shared-loop +
  active `systemd-tmpfiles` 10-day cleanup risk and pinned `/tmp/opencode`
  runtime location in repo/archive docs; fixed stale archive README byte total
  (manifest now 1,635 entries / 103,621,882 bytes SHA-256-clean); normalized
  remaining 8 literal `/tmp` test CLI paths to TMPDIR/`/tmp` fallback. Quick
  305/0/3 (46 modules, 32.3 s).
## 2026-12-15 16:50:00 -0500
- Post-migration `/tmp` sanity verified: TMPDIR unset/empty fallback and custom
  value, 0 old-target symlinks/refs, quick 305/0/3 (46 modules, 31.1 s),
  bounded GSC Brasilia track conversion (7 archives/12 converted/465 copied/
  0 failed/477 written/4 configs; scratch cleaned), runtime smoke exit 0 with
  Windows 10.0.19045 (`smoke_umu_tmpdir_sanity.log`), archive manifest clean.
  Repointed archived canonical `start_gtr2.sh` to `${TMPDIR:-/tmp}/opencode`
  and `$HOME/.local/bin/umu-run`; archive manifest total 103,621,252 bytes.
  Historical archived probe scripts keep old hard-coded paths per README.
## 2026-12-15 16:35:00 -0500
- Executed real migration back to `/tmp` (`${TMPDIR:-/tmp}`, `TMPDIR` unset):
  moved `$HOME/tmp` (`opencode/` runtime 3.6 GB, 65 `tmp*` dirs 3.9 GB,
  `audio_ui_compare_20261215/` 37 MB) to `/tmp`, removed `$HOME/tmp`, deduped
  three identical `.bun-1022-*` caches against active `/tmp` copies. Verified
  checksum-identical before source removal; updated 2,668 symlinks + ICD/config
  paths (0 old-path refs); smoke `umu-run cmd.exe /c ver` exit 0 with Windows
  10.0.19045 (log `/tmp/opencode/umu-gtr2/smoke_umu_tmpdir_move.log`).
  Updated docs, `docs/tmpdir-policy.md` migration record, archive manifest
  (1,635 entries / 103,621,424 bytes), and repo archive docs. Quick 305/0/3
  (46 modules, 31.6 s).
## 2026-12-15 16:20:00 -0500
- Standardized scratch paths on standard `TMPDIR` with `/tmp` fallback when
  unset/empty: updated `AGENTS.md`, policy/cleanup/runtime docs, knowledge
  topics, archive guide/RESTORED_RUNTIME/README + `MANIFEST.json` bytes
  (103,621,263), and all Python test/tool TMPDIR expressions to
  `os.environ.get("TMPDIR") or "/tmp"`. Restored runtime remains physically
  under legacy `$HOME/tmp/opencode/` pending move to `${TMPDIR:-/tmp}/opencode/`.
  Also made `gtr2_drive_linux.py` X11 init lazy (headless PLR/`--check-bindings`
  no longer segfault; self-contained PLR test). Quick 305/0/3 (46 modules,
  30.4 s final run); targeted PLR tests pass for unset/empty/custom TMPDIR.
## 2026-12-15 16:15:00 -0500
- Added `media_gap_report.py` + test and archived bounded 25-title media gap
  report; §13 N21 partial (video/sound-bank/UI formats classified).
## 2026-12-15 16:00:00 -0500
- Fixed upgrade `.ini` SFX RPMTorque misclassification (test added); full RF1
  (13/13), GSC (2/2), Copa (2/2) vehicle batches clean with source compare;
  archived reports; §13 N3/N9 and conversion-matrix updated.
## 2026-12-15 15:30:00 -0500
- Legacy `.bmw` archive conversion/MASFile rewrite fix + local shared archive
  mesh audit fix (tests added); BMW M3 full batch `--source-compare` clean
  (2/2 dirs, 17 cars, 57 meshes, 305 members); §13 N9 progress.
## 2026-12-15 15:25:00 -0500
- User-requested pause: added `docs/handoff-20261215.md` (exact HEAD/tests/
  blocked state/resume steps); marked current-mission PAUSED; indexed handoff;
  interrupted normal-tier run terminated with no result claimed.
## 2026-12-15 15:00:00 -0500
- Added `vehicle_metadata_report.py` (car metadata + `.rcd` talent audit/install)
  and `install_tree.py` car metadata/`--talent-source`; archived 24-family audit
  and real GSC `VectraGT_SC`+`Velopark`+`StockV8` install report; quick 286/0/3
  (39 modules, 30.6 s); §13 N8 progress.
## 2026-12-15 14:30:00 -0500
- Audio/UI inventory: added source-vs-converted compare + bare `.sfx` media refs
  fix + test; refreshed 24-family report and archived real RF1/GSC comparison
  reports; §13 N7 progress.
## 2026-12-15 14:00:00 -0500
- Fixed legacy `vehicle_batch.FAMILIES` F1/NASCAR roots + quick test; added
  `track_reject_triage.py` and `track_coverage_report.py` with tests and
  archived coverage/triage summaries; triage sampled 50 rejects all
  `encrypted_no_submeshes` (closed sampled negative); added
  `simulator-coverage.md` + consistency test + archived report; closed nice-level
  TODO; §13 N9/N11/N12/N15 updated. Tests: quick 282/0/3 (38 modules, 33.9 s),
  normal 483/0/5 (58 modules, 567.7 s).
## 2026-12-15 13:45:00 -0500
- Added `docs/simulator-coverage.md` + `tests/test_simulator_coverage.py`:
  every declared simulator mapped to local corpus folder(s)/alias/absent status
  with denominators/provenance and missing-corpus intake checklists; §13 N11
  progress; archived reconciliation JSON. Also completed pending docs truth-pass
  updates and archive manifest counts (1,604 entries).
## 2026-12-15 13:30:00 -0500
- Truth-pass reconciliation: CAPABILITIES `.veh`/overlay/fidelity counts,
  full-conversion-plan GSC/SCGT rows, conversion-matrix F1 counts,
  open-issues SCE superseded marker, historical banners/redirects; §13 N20
  progress updated.
## 2026-12-15 13:15:00 -0500
- Added `physics_compat_report.py` + quick test and archive
  `physics_compat_20261215.json` (source key/range vs stock GTR2 envelopes;
  shared-key and out-of-envelope counts; flags unverified direct-copy fields);
  §13 N6 partial.
## 2026-12-15 13:00:00 -0500
- Added `install_tree.py` offline GameData assembler (audit-gated car/track
  copy, conflict/dry-run/replace, manifest) + quick tests; §13 N8 partial.
## 2026-12-15 12:45:00 -0500
- Implemented per-.veh GenString numeric token resolution for `.gen` MeshFile
  (`<123>/<456>`), making Copa `Marcas` 17 cars/781 meshes/1,003 members clean
  with 0 unresolved refs; fixed recursive nested physics discovery in
  `vehicle_physics_checks.py`; added tests. Real vehicle_batch/source-compare
  reports archived for Copa `CamaroSS_SC`/`Marcas`, SCE `F_Classic`, RF1
  `rTrainer`; all clean. Quick 271/0/3 (30.2 s); §13 N3/N4/N5 updated.
## 2026-12-15 12:20:00 -0500
- Added `scgt_vehicle.py` parser/CDB pairing for SCGT `.VEH/.VHS` configs;
  probe: 57 configs/0 structural problems, 56 cars each pair with 6 CDB VRLs
  (336 refs); archive report written; §13 N10 partial.
## 2026-12-15 12:05:00 -0500
- Added `audio_ui_inventory.py` (source audio/UI scan + `.aud` validation) and
  archive inventory report; §13 N7 partial. Quick test added.
## 2026-12-15 11:50:00 -0500
- Refreshed `conversion_status.py` stale dashboard claims
  (Race07/F1/NASCAR/GSC/RF1/vehicle packaging + AMS blocker) and added test
  guards; §13 N20 marked partial.
## 2026-12-15 11:35:00 -0500
- Added per-vehicle `.cas` upgrade-token resolution (UpgradeClass/AIList/
  UpgradeLevel `GEN=` selections) in `race07_vehicle_to_gtr2.py`; RF1 rTrainer
  emits 6 `rtAdvanced` variant `.cas` files while `rtSchool` shares defaults.
  Synthetic variant test added; §13 N5 partial; docs/changelog updated.
## 2026-12-15 11:20:00 -0500
- Added `vehicle_batch.py` (resumable vehicle batch driver/JSON report) and
  `vehicle_package_report.py` (semantic car-package audit: car/CAS/archive/
  mesh/material/physics closure + optional source torque/gear/mass comparison),
  with quick tests; §13 N3/N4 marked implemented/partial. Quick 264/0/3 (33.2 s).
## 2026-12-15 11:05:00 -0500
- Added `source_vfs.py` + `gsc_exe_tool.decode_resources()` and wired overlay/
  `content_root`/`embedded_exe` options into `convert_car()` and vehicle CLIs.
  SCE (`F_Classic`, `CamaroSS_SC`) and Copa (`CamaroSS_SC`) embedded text configs
  now resolve missing `.hdv/.gen/.sfx/.pm/.tbc`; AMS.exe embedded configs are
  encrypted/unsupported and rejected by sanity gate. Added synthetic tests; quick
  259/0/3 (85.5 s). Docs/capabilities/changelog updated; §13 N1/N2 marked partial.

## 2026-12-15 10:53:00 -0500
- Added `docs/current-mission.md` §13 comprehensive next-steps plan (ordered
  N1–N23 work-package queue + detailed task cards with evidence/steps/done-when/
  budget/guards/evidence; §13.3 immediate order). Recorded read-only EXE probe:
  AMS.exe covers 89/92 missing `.hdv` names (+84/84 `.gen`, 68/68 `.sfx`),
  SCE GSC.exe 26/27 `.hdv`, Copa Marcas.exe 5/5 `.hdv`; N1 integrates this.
- Updated `AGENTS.md` current-mission instructions to make §13 authoritative;
  refreshed README / `knowledge/INDEX.md` navigation; marked `docs/next-plan.md`
  as historical redirect to §13; synced CHANGES/knowledge changelog.

## 2026-12-15 01:33:00 -0500
- Implemented `.veh`-family GTR2 vehicle packaging in `race07_vehicle_to_gtr2.py`
  (`.veh→.car`, `.hdv→.hdc`, `.ini→.eng/.grb/.dmg/.hed`, `.pm→.sp`, `.tbc→.tyr`,
  `.gen→.cas`, `.sfx→.aud`, local/shared MAS conversion + file-ref rewrites,
  upgrade token default resolution, unreferenced spinner skip) and strict
  multi-archive validation (requires `.car/.cas/.hdc/.eng` and valid car refs,
  rejects stale `.mas/.gtl` CAS refs, audits every `.gtr`). Verified RF1 `rTrainer`
  (24 cars/51 meshes/167 members/3 archives) and GSC `VectraGT_SC` (117 meshes/243
  members/4 archives) clean; AMS `ARC_Camaro` correctly fails as incomplete
  (missing `.hdv/.gen/.sfx`, 61 validation errors); AMS 1,268/1,310 and SCE
  502/503 `.veh` refs lack `.hdv` in corpus. Quick 257/0/3 (125.6 s), normal
  464/0/5 (734.1 s). Added tests; docs updated across current-mission §12.15,
  matrix, features/capabilities, full-conversion-plan, vehicles topic, SUMMARY,
  next-plan, protocol counts, and archive report/manifest (1,597 entries/102.61 MB).
- Clarified `AGENTS.md` and `knowledge/INDEX.md` file-size guidance as soft limits
  (warn only, never drop detail to hit them).

## 2026-12-15 00:44:53 -0500
- Added `docs/next-plan.md` (linked from `current-mission.md` and indexed in
  `knowledge/INDEX.md` with quick-navigation question): verified post-cleanup
  state, session ground rules, prioritized lanes, bounded steps/Done-when/
  evidence, and immediate recommendation (GSC-family `.ini` physics mapping
  first; runtime lane blocked). Includes small stale-status reconciliation
  checklist for first coding change.

## 2026-12-15 00:38:17 -0500
- Added `knowledge/topics/tmp-cleanup-archive.md` and indexed it in
  `knowledge/INDEX.md` (Ops row + quick-navigation questions): quick reference
  for the `~/tmp` cleanup series, `../gtr2-project-archive/` layout/finding
  guide, runtime state, manifest verification, rules and post-cleanup sanity
  evidence. Cross-linked from `docs/archive-reorganization-20261215.md`.

## 2026-12-15 00:30:00 -0500
- Reorganized the three `../tmpdir-cleanup-keeps-*` folders into
  `../gtr2-project-archive/` (semantic subdirs `conversion-reports/`,
  `runtime-evidence/`, `tools-and-scripts/`, `cleanup-history/`,
  `plan-drafts/`; `MANIFEST.json` 1,596 entries / 102.59 MB; old folders
  removed). Kept outside `~/tmp` because TMPDIR is disposable scratch under the
  32/64 GB policy. Full mapping/process: `docs/archive-reorganization-20261215.md`;
  all repo path references updated; keep archive protected in `AGENTS.md`.

## 2026-12-15 00:11:02 -0500
- Final session/instruction audit: recorded explicit preservation of restored
  runtime in `$HOME/tmp/opencode/` + keep folder in `AGENTS.md`, and added the
  deletion execution timestamp (`2026-12-15 00:04 -0500`) to cleanup records.

## 2026-12-15 00:06:29 -0500
- Added TMPDIR policy + agent instruction requirement: thoroughly document every
  soft/hard-limit cleanup (trigger, date/time, before/after usage, keep/runtime
  verification, deleted/moved items and destinations, commands, outcome) in
  `docs/tmpdir-policy.md` and dated `docs/tmp-cleanup-*.md` retrospective.

## 2026-12-15 00:05:33 -0500
- Executed the TMPDIR hard-limit policy with explicit user permission: verified
  keep folder (1,576 files / 0 missing) + restored runtime, deleted
  `~/tmp/deleteme` (207 GB). `~/tmp` now 3.6 GB; `/home` 393 GB free (79% used).
  Recorded in `docs/tmp-cleanup-20261214.md`, `docs/tmpdir-policy.md`,
  `docs/current-mission.md` §12.2 and CHANGES.

## 2026-12-14 23:49:12 -0500
- Clarified TMPDIR hard limit in `AGENTS.md` + `docs/tmpdir-policy.md`: at
  64 GB stop everything and review `$HOME/tmp` immediately for safe deletion
  or relocation (same clean-out policy as the 32 GB soft-limit review).

## 2026-12-14 23:44:18 -0500
- Recorded TMPDIR limits in `AGENTS.md` + `docs/tmpdir-policy.md`: soft limit
  32 GB, hard limit 64 GB in `$HOME/tmp`; on reaching 32 GB review for safe
  deletion or relocation (very small files to repo, other assets to `../`).

## 2026-12-14 23:43:30 -0500
- Added `docs/tmp-cleanup-20261214.md` (indexed in `knowledge/INDEX.md`):
  retrospective + recovery guide for the whole `~/tmp` cleanup series through
  2026-12-14 — timeline/commits, preserved keep folder + restored runtime paths,
  intentional omissions and rebuild recipes, and a checklist if something is
  missing after deletion.

## 2026-12-14 23:39:51 -0500
- Follow-up tool/source sweep of `~/tmp/deleteme/opencode`: most root scripts and
  source files were already in `../gtr2-project-archive/tools-and-scripts/scripts/`; added
  `tools/win_click.py`, `tools/xdotool`, `tools/python-win32/`,
  `scripts/send_enter.vbs`, `scripts/cabextract`, `scripts/run_with_keyd.bat`,
  section-12 drafts and GTR2Config snapshots (keep set 1,576 files / 94.1 MB).
  Compiled experiment binaries and duplicate/giant artifacts skipped; see
  `docs/tmpdir-policy.md` and `docs/gtr2-runtime-setup.md`.

## 2026-12-14 23:32:10 -0500
- Restored reusable GTR2 Wine/UMU-Proton/DXVK runtime environment (~3.6 GB) from
  `~/tmp/deleteme/opencode` back to `~/tmp/opencode/` per user request: `umu-gtr2/`
  (UMU-Proton-11.0-2e + steamrt4 + prefix), `gtr2_gpu_probe/` (working pfx with
  `ALSAOutputDevices=null` + tools), `nvidia-580.196.07-extract/32` +
  `nvidia_icd.i686.json`, and `gtr2_runtime_overlay/` (DLLs + Config/UserData).
  Smoke `umu-run cmd.exe /c ver` -> `Microsoft Windows 10.0.19045` (exit 0).
  Full `gtr2_full_sandbox` game copy and failed GE-Proton/old prefixes/duplicate
  caches remain regenerable. Recorded in `docs/tmpdir-policy.md`,
  `docs/gtr2-runtime-setup.md`, `docs/current-mission.md` §12.2, and
  `../gtr2-project-archive/RESTORED_RUNTIME.md`.

## 2026-12-14
- Vehicle manifest cleaned (`manifest.json` 22 summaries; raw 29 entries in
  `manifest_all_raw_20261214.json`). GSC-family physics source model (`.veh`/`_engine.ini`,
  17 `.hdv`, zero `.eng/.grb`) documented as not covered by GTR2 key transfer. F1 2001
  malformed track `.mts` (`TYRES09`, `TRESHD11`, `PPL122`) classified unsupported.
- Track-package `.mts`/`.vrl` members and TRK `MeshFile` renamed `.gmt` in
  `track_to_gtr2` (serial + parallel); shared/local archive union fixed (IGA_TEXTURES,
  LowTex, AdPackStockcar, CDB/CMAPS). All affected packages regenerated and audited
  (`--audit`, 0 unresolved refs; source-side AIW warnings classified).
- Vehicle samples AMS/SCE/Copa recorded (`veh_family_batch/ams_sce_copa_20261214.json`);
  SCGT legacy VHS/VEH car data documented unsupported.
- F12001 added to `batch_convert` `mts` roots: full MTS family 90,419 scanned ->
  90,416 written (3 not_cube_mts). Embedded MTS material tables parsed and emitted
  to GTR2 material records (`read_cube_materials`/`build_material_tail`; 4.10/4.20
  variable entries + prefixed 4.01; template fallback). GTR1 shared TRK names
  rewritten (teammaps2/Skies_*). `track_package_report.py --audit` added.
  Docs/dashboard truth pass applied.
- Mission plan refreshed (§12 rewritten with detailed tasks #16–#25): disk hygiene
  (28 GB free), docs/dashboard truth pass, F1 2001 MTS batch root, MTS material/texture
  mapping, stale track-package regeneration + GTR1 TRK conventions, track-package audit,
  AMS/SCE/Copa vehicle coverage, GTL residual parity, physics/audio + manifest hygiene,
  optional residual cases. AGENTS.md Current mission updated to match.
- CUBE MTS payloads with a material/name prefix now convert (detection via
  `parse_cube_scene` instead of `startswith(b"CUBE_MTS")`) in `track_to_gtr2.py`
  and `batch_convert.py`. This corrects the 2026-12-12 "nested MAS" misreading.
  Full MTS family: 79,054/79,054 written; F1 2001 tracks 13,803 converted / 3
  failed, F1 2002 tracks 16,180 converted / 0 failed.
- `convert_car` converts car MAS archive members (mesh conversion via
  `track_to_gtr2.convert_mas`), references the produced `.gtr` files from the `.cas`,
  and reports additive `archive_members` plus per-archive `source_archives` counts.

## 2026-12-13
- Full MTS corpus recorded: 77,338/77,338 members converted (100%) across the five MTS
  titles, EXIT=0. The 4.20/skinned geometry blocker is formally closed.

## 2026-12-13
- CUBE MTS geometry SOLVED: vertex buffer at `vo` (stride 48/64) with positions at +0,
  weights/bone indices for skinned records, and a bind-matrix bone table. 200/200 sampled
  MTS convert in every corpus; the 4.20 and skinned "hard blockers" are resolved. The
  earlier "positions missing" conclusion was based on descriptor streams, not vertices.

## 2026-12-13
- anm_format: F1-era ANM layout decoded - header at +32, keys `[time, pos, quat]`; the
  layout is auto-detected by scoring candidate parses. F1 2002: 35/35 bones with real
  names, times 0..9.97 (previously truncated names and 8.6e11 times).

## 2026-12-13
- raceroom_track_to_gtr2 decrypts JCA-wrapped media with the `volvo` key (DDS payloads
  decrypt to their DDS magic); no wrapped media left in packages, regression-tested.

## 2026-12-13
- track_to_gtr2 gained `--jobs` (bounded pool, max 4); serial/parallel reports and
  GMT bytes are identical (regression test).

## 2026-12-13
- raceroom_to_gtr2 parallel mode writes incrementally (ordered map iterator), so a killed
  run keeps completed outputs; outputs remain byte-identical to serial.

## 2026-12-13
- raceroom_track_to_gtr2 gained `--jobs` (bounded pool, max 4); serial and parallel GMT
  outputs are byte-identical (regression test).

## 2026-12-13
- `track_to_gtr2.py` (renamed from ams_track_to_gtr2): uses a layout's own SCN when
  present, else synthesizes the TRK. Full Ibarra package: 1,176 converted / 297 copied /
  114 quality-gate rejects / 1,473 written; TC 2000 Viedma verified with its SCN.

## 2026-12-13
- GSC survey vs batch discrepancy RECONCILED: the survey cache was stale (built by older
  decoder versions) - 100/100 cached-False members now decode with the current code. The
  "3.1% decodable" figure is withdrawn; the verified truth is the batch runs
  (177,599/182,709 = 97.2%, UV-verified per written mesh). Stale cache moved out of the
  repo.

## 2026-12-13
- race07_vehicle_to_gtr2._find_gtr2_templates() is case-insensitive (stock GTR2 has
  uppercase .CAR files).

## 2026-12-13
- batch_convert writes outputs atomically (tmp + rename) so a killed run cannot leave a
  half-written GMT.

## 2026-12-13
- Case-sensitivity audit complete: fixed globs for .HDV (F12001), .GMT (racegmt),
  .MAS (gsc_survey) and .GTR (ANI asset lookup); verified .gdb/.ani/.trk/.car/.inccar/.hat
  have no uppercase variants in the source corpora, so remaining globs are safe.

## 2026-12-13
- Case-sensitivity sweep: `gsc_survey` now matches `.mas` archives case-insensitively
  (GSC corpora: 852 archives, only ~356 lowercase; full survey restarted) and
  `simbin_text_tool.validate_ani_assets` matches `.gtr` case-insensitively (GTR1Vanilla
  has 84 uppercase .GTR). Regression test added.

## 2026-12-13
- batch_convert racegmt scan is case-insensitive (Race07 has 11,429 uppercase .GMT files);
  regression test added.

## 2026-12-13
- Corrected .hdv->.hdc batch count: F1 2001 has 17 .hdv (15 uppercase .HDV); total now
  117 converted, 5 failed (binary gMb1.002f variant). Case-sensitive globs were the cause.

## 2026-12-13
- carryover_to_gtr2: `.sp`/`.gfx` non-archives are counted `not_archive` (signature-checked)
  instead of `invalid`; corrupt MAS still invalid. Regression test added.

## 2026-12-13
- `validate_materials.py --jobs N` (bounded pool, max 4); serial/parallel outputs identical;
  error path preserved (exit 2). Regression tests added.

## 2026-12-13
- `carryover_to_gtr2 --reference` report now includes `reference_table`
  ({name: {result, source_size, reference_size}}); test asserts its shape.

## 2026-12-13
- batch_convert de-duplication now guarantees unique final names (suffix bumped until
  unused) and reports `lost_to_collisions`; fixes the 3-file loss in the GSC artifact-set
  re-run. Regression test extended.

## 2026-12-12
- RaceRoom config compatibility (WS6) key-level: .aiw 51/53 shared, .cam 20/21 shared,
  .gdb 86 shared with 63 RaceRoom-only and 13 GTR2-only keys.

## 2026-12-12
- Cross-family .hdv->.hdc batch: 102 converted, 5 failed (all one binary `gMb1.002f`
  variant, not JCA). Recorded in `knowledge/topics/vehicles.md`.

## 2026-12-12
- NT2003 physics configs (WS15): 70/70 `.hdv` convert to GTR2 `.hdc`; NT2004 has none.

## 2026-12-12
- `.sfx`->`.aud` mapping wired into `convert_car()` (report key `.sfx->.aud`; RF1 Hammer
  produces `Hammer.aud`). Quick tier 250/0.

## 2026-12-12
- batch_convert racegmt scanner now reads only the 8-byte magic (was a full read per file
  over 100k-file trees); bounded run still 5/5; regression test added.

## 2026-12-12
- NT2003/NT2004 added to the `mts` family; bounded samples 1 written (NT2003) / 0
  (NT2004), consistent with the triangle-limited CUBE-MTS blocker. WS15.

## 2026-12-12
- negative-results-index §6 extended with the 2026-12-12 runtime rejections (prefix
  corruption, X access, userns mismatch, /dev/shm, GE-Proton and host Wine as workaround
  runtimes), each with its discriminating measurement.

## 2026-12-12
- Regression test for the encrypted oldgmt path (ISI skip=4 encrypted member converts).

## 2026-12-12
- GTL vehicle-side (WS3): Teams 1,307 files -> 96 car stubs, 201 archive members/201
  textures, 2 meshes, 0 failed.

## 2026-12-12
- F1C (42 archive members/132 textures) and F1CS2000 (50/50) vehicle-side conversion,
  0 failed meshes; the whole F1 family is vehicle-side measured. WS11.

## 2026-12-12
- c0000022 hypotheses ruled out: wineserver/Wine processes share one user namespace;
  /dev/shm is a writable 16 GB tmpfs inside the container. Cause unidentified (WS1).

## 2026-12-12
- BMW M3 vehicle-side (WS8): 109 files -> 16 car stubs, 35 archive members, 33 textures,
  0 failed meshes, 0 unresolved refs, no physics warnings.

## 2026-12-12
- X is reachable inside the UMU container (DISPLAY=:79, X79 socket visible through the
  process root) but winex11 is never opened -> win32u fails before driver load,
  consistent with c0000022 section/device creation failures. Recorded in WS1.

## 2026-12-12
- x11drv never attempted under UMU-Proton (+x11drv gives no output; no Drivers Graphics
  registry key); container X-visibility check inconclusive due to startup faults.
  Recorded in WS1.

## 2026-12-12
- PEB differential (notepad): host Wine [PEB+0xF8]=0xd50000 vs UMU-Proton 0; UMU process
  loaded ntdll/win32u/gdi32/user32 but not winex11.so. Recorded in WS1.

## 2026-12-12
- Per-PID fault attribution: 110/112 winedbg parented to pv-adverb; each fault on a unique
  thread (~135 in 35 s); no process-creation lines -> thread-spawn loop inside the runtime
  container. Recorded in WS1.

## 2026-12-12
- GE lib-path injection ineffective (still kernel32 c0000135). Reinterpretation: the
  decoded fault was 64-bit gdi32 in prefix services, so the null+0x36E storm may be a
  64-bit service crash-loop separate from the 32-bit GTR2 process. Recorded in WS1.

## 2026-12-12
- GE-Proton loader failure pinpointed (openat trace): the 32-bit wine loader reads the
  host /etc/ld.so.cache and loads host 64-bit libc, exiting 53; steamrt4's 32-bit libs
  are not in its search path. Recorded in WS1.

## 2026-12-12
- GE-Proton ntdll.so resolves fully against steamrt4 (offline --list) -> GE failure is in
  the umu launch path, not glibc. Both runtime options are documented blockers now.
  Recorded in WS1.

## 2026-12-12
- F1 Challenge MTS full run: 13,769 scanned -> 470 written (13,299 no plausible
  geometry), EXIT=0, outputs in `$HOME/tmp/opencode/f1c_mts_full/`. WS11.

## 2026-12-12
- GDI trace under UMU-Proton: device creation fails c0000022 (MountMgr/winebus/nsi) and a
  null+0x18 fault variant appears (0x6FFFFEA4DCF6) besides null+0x36E. Recorded in WS1.

## 2026-12-12
- GDI under UMU-Proton unreliable even with X: notepad.exe gets a 10x10 window and 140
  faults. GE-Proton comparison: identical WINEDLLPATH logic and same wine binary arch.
  Recorded in WS1.

## 2026-12-12
- GE-Proton +loaddll probe: no channel output before kernel32 c0000135 -> failure is in
  the earliest loader stage despite kernel32.dll being present. Recorded in WS1.

## 2026-12-12
- GE-Proton failure narrowed: direct run needs GLIBC_2.38 (host 2.34), but steamrt4 has
  up to 2.41 -> the umu-run kernel32 c0000135 is a DLL-path/pairing issue, not glibc.
  Recorded in WS1.

## 2026-12-12
- Runtime pairings characterized: UMU-Proton reaches the menu but faults in gdi32;
  host Wine 11.21 is fault-free but built without Vulkan (DXVK impossible) and wined3d
  exits early; GE-Proton 11-15 fails to init (`kernel32.dll c0000135`, it only has
  steamrt4). Recorded in WS1.

## 2026-12-12
- Host Wine GTR2 with wined3d+llvmpipe: reaches d3d init (llvmpipe guessed), exits EXIT=0
  before writing a trace (0 page faults). Host-Wine setup incomplete; 32-bit Vulkan ICD
  for DXVK missing. Recorded in WS1.

## 2026-12-12
- Host Wine GTR2 launch: 0 page faults (vs UMU-Proton storm); DXVK Vulkan init fails in
  this env; wined3d+software GL exits cleanly without a window (unconfigured fresh
  prefix). Next: configure a host-Wine prefix for GTR2. Recorded in WS1.

## 2026-12-12
- GDI-init failure isolated to UMU-Proton: notepad.exe faults in gdi32 under UMU-Proton
  11.0-2e (147 faults without X, 16+ with Xvfb :79) but runs 30 s with 0 faults under host
  Wine 11.21. Live PEB: [PEB+0xF8]=0 (GdiSharedHandleTable). Recorded in WS1.

## 2026-12-12
- null+0x36E decoded: 64-bit gdi32 GetStockObject at RVA 0x2661E reads
  PEB->GdiSharedHandleTable (PEB+0xF8) and dereferences +0xE; the table is null, so GDI
  handle lookups fault. Root-cause class: GDI/win32u init incomplete under the UMU-Proton
  runtime. Corrects the earlier 32-bit GetTextExtentExPointW reading. Recorded in WS1.

## 2026-12-12
- Runtime probes: host Wine 11.21 clean for 64-bit and syswow64 reg.exe (0 faults);
  Proton ignores WINEARCH=win32, so the wow64 hypothesis for the bogus PEB is untested.
  Recorded in `docs/current-mission.md` WS1.

## 2026-12-12
- null+0x36E fault localized (+module): inside gdi32.dll GetTextExtentExPointW, RVA
  0x2661B; [TEB+0x30] (PEB) = 0x356 -> read at 0x36E faults. Bogus PEB pointer in 32-bit
  threads under UMU-Proton 11.0-2e (wow64); GE-Proton 11-15 failed to initialize.
  Recorded in `docs/current-mission.md` WS1.

## 2026-12-12
- Prefix-hygiene probes (WS1): `null+0x36E` faults in the current prefix, in
  `gtr2_gpu_probe/pfx` (144) and in a fresh prefix (144), but host Wine 11.21 is clean
  (0 faults, EXIT=0); GE-Proton inconclusive (kernel32 load failure) -> the fault is
  runtime-level (UMU-Proton 11.0-2e), not prefix corruption.

## 2026-12-12
- Mission plan re-planned: `docs/current-mission.md` §12 rewritten (runtime critical path,
  offline completion, tooling/docs, dead ends, queue status) and §10 queue statuses updated;
  `AGENTS.md` Current mission points at §12 and `docs/resource-limits.md`.

## 2026-12-12
- Resource-limits review: `ulimit -u` must only be lowered (1500 silently failed vs hard
  1000); `AeDebug Auto` removal alone insufficient, `Debugger=/bin/true` gave 0 winedbg in
  a probe; `reg.exe` faults at null+0x36E too (prefix-wide fault); verify kills by cwd/env
  and exclude defunct/self-matches.

## 2026-12-12
- Process-storm incident documented in new `docs/resource-limits.md`: a GTR2 crash storm
  (null+0x36E) multiplied by Wine's auto-debugger reached ~1,500 tasks per launch. Mitigations:
  process cap, nice/ionice, AeDebug Auto removal (partial). Tooling defaults reviewed
  (run_tests nice 10 / ionice idle / physical-core jobs; converters --jobs 1, cap 4).

## 2026-12-12
- `no_gsc_geometry` classified: 916 sampled members across 764 archives, 12 failing ->
  no_submeshes 10, unknown_signature 2. Recorded in `docs/current-mission.md` WS5.

## 2026-12-12
- GSC main full run complete: 182,709 scanned -> 177,599 written (EXIT=0); 4,826
  no_gsc_geometry + small material-prefix classes. Pre-collision-fix run -> 115,527 unique
  files; re-run launched with the fix.
- RaceRoom vehicle-side batch complete: 202/469/454 meshes, 840/1,385/856 archive members,
  680/1,034/440 textures, 38/102/16 car stubs (RR1/RR2/Volvo), all 0 failed meshes.

## 2026-12-12
- Pit-spot warning static analysis (GTR2.exe via objdump): both driver.cpp sites log when
  the assignment returns 0 and [0x944608] != 5; spot stored at driver+0x4f90; assignment
  (0x403620) is a nearest-position query over a pit-spot tree -> runtime lookup miss, not
  a config failure. Recorded in `docs/current-mission.md` WS1.

## 2026-12-12
- `gsc_survey.summarize()` buckets numeric mesh fields (face_count/faces/verts/subs) into
  =0 / >0; classification fields stay exact. Regression test added.

## 2026-12-12
- `oldgmt` family extended: ISI-encrypted members (skip=4) and already-GTR2-layout
  passthrough. Lexus full run now 1,712/1,712 (was 1,614; the 98 were encrypted pits.mas
  assets).

## 2026-12-12
- `gsc_survey` incremental run: +200 members in 45.1 s, cache 29,233 (354 archives),
  now covering the 7-corpus family (200 Top Race members classified).

## 2026-12-12
- `gsc_survey.CORPORA` extended to all seven GSC-family corpora (adds Top Race 2009,
  Superleague F2009, TC 2000); regression test added.

## 2026-12-12
- F1 2002 MTS full run: 12,640 scanned -> 355 written (12,285 no plausible geometry),
  EXIT=0; outputs in `$HOME/tmp/opencode/f12002_mts_full/`.

## 2026-12-12
- RaceRoom full-run outputs independently validated: 16,629/16,629 re-parse,
  28,755 meshes / 28,756 materials, 0 hard material problems (advisory notes only).

## 2026-12-12
- GTL material-name parity (WS3): converted Hockenheim 397 distinct names, 384 in the
  stock GTR2 index (4,080); 13 GTL-only names (glass/fence/crowd/DMSB). Recorded in
  `docs/current-mission.md` WS3.

## 2026-12-12
- `batch_convert` output names are now collision-safe across same-stem archives
  (`ARCH_SAME.gmt`, `ARCH_SAME_2.gmt`); regression test
  `DestinationCollisionTest.test_same_stem_archives_keep_distinct_outputs`.

## 2026-12-12
- `raceroom_to_gtr2.convert_tree` gained `jobs` (bounded process pool, parent writes in
  order); CLI `--jobs`. Serial vs parallel outputs are byte-identical (regression test).

## 2026-12-12
- Per-run deltas extended: `_run_deltas()` in `rf1_whole_game.py`, reused by
  `gtl_whole_game.py`; both reports now include `run_delta` + per-item `run_deltas`.
  Regression test in `tests/test_rf1_whole_game.py`.

## 2026-12-12
- GSC main full run: first attempt aborted after ~78 min (`unknown ISI signature
  0x3fb527af3ffd5c10`, EXIT=2, 0 outputs; pre-fix code). `decode_gsc_member` hardening
  (9767995) covers it; relaunched 2026-12-12 on the four original roots.

## 2026-12-12
- NT2003/NT2004 vehicle-side (WS15): NT2003 760 archive members/760 textures (70 .veh);
  NT2004 236/239; 0 failed meshes.

## 2026-12-12
- `docs/corpus-reference.md` updated with this session's verified measurements for
  RaceRoomTheGame/2, Lexus, TC 2000, Top Race 2009, Superleague, F1CS2000, NT2003/04 and
  GTR1Vanilla.

## 2026-12-12
- GTR1 skipped members classified: 430 .gtr archives; probe 367/355 convertible; 12
  failures are descriptor-bearing meshes with no valid triangles (IGA track meshes,
  Viper brake lights) -> degenerate index data.

## 2026-12-12
- F1CS2000 surveyed (WS11): 118 type-5 MAS all OK, 25,392 .vrl + 5,517 .bmp (same as
  F12000); 100/100 sampled VRLs decode with the f1_2000 variant. F12000 + F1CS2000 added
  to `batch_convert` vrl roots.

## 2026-12-12
- NT2003/NT2004 first coverage (WS15): all MAS readable (179 + 136 type-3); MTS sample
  300 each -> NT2003 296 v4.10/296 geometry/20 triangles/8 GMTs; NT2004 300 v4.10/299
  geometry/0 triangles/0 GMTs. Recorded in `docs/current-mission.md` WS15.

## 2026-12-12
- `knowledge/SUMMARY.md` gained a "Full-corpus coverage (2026-12-12)" table consolidating
  the RaceRoom/Volvo, Top Race, Superleague, TC 2000, F1 2000 VRL, SCGT, Lexus and MTS/MAS
  results.

## 2026-12-12
- F1 vehicle-side (WS11): F12000 50/50, F12001 29/29, F12002 115 archive members/129
  textures; 0 failed meshes.
- RaceRoom HAT path (WS6) assessed: only 11 source .hat files (Race07: 93) and no
  RaceRoom track pipeline -> blocked on track-level conversion, not HAT tooling.

## 2026-12-12
- F1 Challenge MTS coverage (WS11): 14,834 members (13,769 v4.10 + 1,065 nested-MAS),
  13,766 geometry-decoded, 955 with triangles, 470 converted to GTR2 GMT (F12002: 355;
  F1-family total 825).

## 2026-12-12
- GSC source-aided texture resolution (WS5): 764 archives / 55,032 names indexed; 86
  distinct referenced textures in the 500 sample outputs, 85 resolved, 1 missing
  (DUFRY.DDS). Recorded in `docs/current-mission.md` WS5.

## 2026-12-12
- F12001 `.mts` nested-MAS structure quantified (WS11): 50/50 payloads read as nested MAS
  type-2, 169 inner entries (143 extension-less, 25 .bmp).

## 2026-12-12
- Cross-family physics key map (WS2/WS4): RF1 .hdv 396 keys, GSC .hdv 314, GTR2 .hdc 236,
  GTL .hdc 255, Race07 .hdc 247 (35/127 non-empty, binary). RF1+GSC .hdv vs GTR2 .hdc:
  234 shared, 165 .hdv-only, 2 .hdc-only (bbodyleft, undertray11). In
  `knowledge/topics/vehicles.md`.

## 2026-12-12
- `conversion_status.py` dashboard refreshed: RaceRoom full corpus complete (16,629/16,629),
  Top Race/Superleague/TC 2000 full results, SCGT invalid member classified, BMW track path
  done, RF1 manifest, MTS measured numbers, Race07 unresolved textures 107 distinct.

## 2026-12-12
- Material-prefix heuristic review: stock GTR2 index (78 archives, 13,526 GMTs, 4,080
  names) contains PITDIRTY1/PITDIRTY2/TARMAC (now exempt) but not BLACKDIRT, RGED_*/RDCP_*
  grass variants, JUPILER_GRASS, TORRE WALL DIRT, BARANDAS WHITE DIRT, BRICKSBLUE_DIRT.
  Recorded in `docs/current-mission.md` WS5.

## 2026-12-12
- `.sfx`->`.aud` mapping (WS2): `text_convert.convert_sfx_to_aud()` keeps shared VS_* keys,
  drops RF1-only engine-model parameters, fills GTR2 template keys. 131/166 keys shared;
  default.sfx -> 91 kept / 73 filled / 0 missing. Tests in tests/test_text_convert.py.

## 2026-12-12
- FNCE02.VRL (SCGT, WS13) classified as internally inconsistent: vertex map references up
  to 57 while header declares 24 vertices (15/24 out of bounds) -> corrupt/truncated, not
  a variant. Left unsupported. Recorded in `docs/current-mission.md` WS13.

## 2026-12-12
- TC 2000 full corpus (WS10): 18,888 scanned -> 18,574 written; 1 no_gsc_geometry; 313
  material-prefix notes (BLACKDIRT 310 + 3 unique names).
- `decode_gsc_member` hardened: unknown ISI signature returns None instead of raising
  (running gsc over Lexus plain members previously killed the pool); 592 Lexus samples
  return None, 0 crashes; regression test in tests/test_gsc_gmt_xor.py.

## 2026-12-12
- Lexus carryover review (WS14): carryover_to_gtr2.py carried 1,573 members
  (validated), counted 1,590 old-layout GMTs for conversion, 377 duplicates, 0
  mismatches. Recorded in `docs/current-mission.md` WS14.

## 2026-12-12
- SCGT full VRL corpus run (WS13): 13,292 written + 1 no_vrl_geometry (EXIT=0). The
  invalid member is Mas/VEGA.MAS/FNCE02.VRL, failing 'vertex map out of bounds'.
  Recorded in `docs/current-mission.md` WS13.

## 2026-12-12
- RaceRoom config compatibility (WS6): 532 config files across the three games; all
  .aiw/.aud/.cam/.car/.eng/.fxm/.gdb/.lma/.rcs/.trk parse with existing tools (0 failures).
  Recorded in `docs/current-mission.md` WS6.

## 2026-12-12
- GSC sample outputs validated at scale (WS5): 500/500 parse, 775 meshes/775 materials,
  0 material-validation problems. Recorded in `docs/current-mission.md` WS5.

## 2026-12-12
- Lexus full oldgmt run (WS14): 1,712 scanned -> 1,614 written; 98 not_old_layout
  (already GTR2-layout). Recorded in `docs/current-mission.md` WS14.

## 2026-12-12
- F1 2000 VRL full corpus run (WS11): 25,392 scanned -> 25,392 written, all ok, EXIT=0
  (25,368 files on disk; 24 output-name collisions overwrite). Report in
  `$HOME/tmp/opencode/f12000_vrl_full/`.

## 2026-12-12
- `oldgmt` batch family (WS14): converts plain old-layout ISI GMT members via
  `old_to_new_semantic`; rooted at Lexus IS F Track Time. Bounded sample 100/100 written.
  Regression test added; recorded in `docs/current-mission.md` WS14.

## 2026-12-12
- F1 2000 VRL variant decoded (WS11): measured 200/200 sampled members with per-vertex
  sections 32/16/16/4/4, M count at table[8], index block at table[9], M-float coord arrays
  at table[10]/[11]. `read_vrl()` strict fallback added (SCGT path untouched); F12000 vrl
  batch sample 0/100 -> 100/100 written. Regression tests in tests/test_simbin_text_tool.py.

## 2026-12-12
- Superleague F2009 full corpus coverage (WS9): 3,773 scanned -> 3,734 written; 39 skips
  of one class (terrain materials lacking SimBin prefix: GRASS/DIRT/ROAD suggestions).
  Report in `$HOME/tmp/opencode/gsc_family_full/`.

## 2026-12-12
- GTL parity classification (WS3): AIW deltas vs stock GTR2 are source-side (GTL source =
  converted: grid 61, pitpos 18, garpos 54; stock 141/19/57). GDB keys missing from
  converted output are mostly optional in stock (Practice1Day/Start 34/34, PitOrder/
  NumberSharingPit 32/34, AIWetGrip 29/34, FrontTireHeatMult 29/34, PlayerTireWear 28/34).
  Recorded in `docs/current-mission.md` WS3.

## 2026-12-12
- F1 2000 VRL path (WS11): `batch_convert --family vrl` on F12000 gives 100/100
  no_vrl_geometry (0 written) vs SCGT 20/20 written -> F1 2000 .vrl is a different
  variant (or non-geometry); needs separate investigation. Recorded in
  `docs/current-mission.md` WS11.

## 2026-12-12
- GameStockCar vehicle-side (WS4): `convert_car()` on GameData/Vehicles (281 files,
  35 .veh) -> 206 archive members/206 textures, 0 failed meshes, 0 unresolved refs,
  single documented warning. Recorded in `docs/current-mission.md` WS4.

## 2026-12-12
- Top Race 2009 full corpus coverage (WS7): 18,311 scanned -> 18,190 written; 1
  no_gsc_geometry; 120 material-verification notes (BLACKDIRT lacks a SimBin prefix,
  suggest DIRT). Report in `$HOME/tmp/opencode/gsc_family_full/`.

## 2026-12-12
- NASCAR SimRacing full MTS corpus coverage (WS12): 26,541 MTS members (loose + 311 MAS),
  25,757 version 4.20 (hard-blocked) + 784 version 4.10; mesh table/geometry decode on
  26,458; triangles on only 22; 0 GTR2 GMTs written with the M-FPDriver2 template.
  Recorded in `docs/current-mission.md` WS12.

## 2026-12-12
- GTL->GTR2 Hockenheim parity check (WS3): converted GTL vs stock GTR2 across GP/NT/SH.
  AIW waypoints near-equal (1,173 vs 1,175; 998 vs 1,000; 748 vs 750), pitpos 18 vs 19,
  garpos 54 vs 57, grid 61 vs 141. GDB keys 63 vs 88; converted output lacks the stock
  pit sections (PitOrder/PitGroup/NumberSharingPit, absent from GTL source too) plus
  AIWetGrip, FrontTireHeatMult, PlayerTireWear, Practice1Day/Start; adds weather/fog keys.
  Recorded in `docs/current-mission.md` WS3; runtime effect unverified.

## 2026-12-12
- Vehicle-side conversion for the newly counted families (2026-12-12): Top Race 2009
  118 meshes/359 archive members/241 textures; Superleague 91/91; TC 2000 156 archive
  members/186 textures; Lexus 11/11. All 0 failed meshes (single documented warning
  `missing .eng or .hdc`). Manifest `$HOME/tmp/opencode/veh_family_batch/manifest.json`;
  recorded in `docs/current-mission.md` WS7/WS9/WS10/WS14.

## 2026-12-12
- Pit-spot warning offline classification (task #11): no track-data anomaly found.
  Converted Brno AIW: 19 pitpos/57 garpos; stock Donington: 16/48; pit spots map
  monotonically to the pit-lane tail of waypoints in both; GDB PitOrder/sharing counts
  comparable to stock (no strict equality convention); car PitGroup placeholder already
  cleared. Remaining discriminator requires a runtime breakpoint at GTR2.exe 0x42a218
  (assign fn 0x4236b2; warning VA 0x66dcd4), blocked by Blocker #3. NOT resolved.

## 2026-12-12
- `carryover_to_gtr2.py` added (task #6 remainder): byte-preserving carryover of GTR2-layout
  GMTs + media from GTR1/BMW/Volvo/GSC archives into a validated GTR2 MAS archive
  (duplicates de-duplicated, archive re-read and byte-compared, optional `--reference`
  same-name classification). Verified on BMW SAFETYCAR.bmw (6/6) and teammaps.bmw
  (18 carried; 2 identical / 16 different vs GTR2). Tests: `tests/test_carryover_to_gtr2.py`.

## 2026-12-12
- `docs/full-conversion-plan.md` reconciled with verified state (was 2/37 checked):
  `[x]`/`[~]`/`[ ]` per item, runtime DoD items kept open; `docs/current-mission.md`
  remains authoritative.

## 2026-12-12
- TC 2000 (WS10): 34/34 MAS archives read OK; 18,888 GMT members; GMTs are ISI-encrypted
  with skip=4 (old-layout after decryption, 20/20 sampled); 100/100 batch sample converted
  through the GSC family; added as a `gsc` family root (regression test). Recorded in
  `docs/current-mission.md` WS10.

## 2026-12-12
- Superleague Formula 2009 (WS9): 28/28 MAS archives read OK; 3,773 GMT members; GMTs are
  ISI-encrypted with skip=4 (old-layout after decryption, `is_old=True`); 100/100 batch
  sample converted through the GSC family; added as a `gsc` family root (regression test).
  Recorded in `docs/current-mission.md` WS9.

## 2026-12-12
- Lexus IS F Track Time dry-run (WS14): 21/21 MAS archives read OK; 1,712 GMT members
  (+897 dds, 651 tga, 143 bmp, 64 psh, 39 vsh, 25 jpg, 8 gfx, 1 bik); 200/200 sampled
  GMTs parse; 100/100 sampled old-layout GMTs convert to GTR2 layout and re-parse.
  Recorded in `docs/current-mission.md` WS14.

## 2026-12-12
- Top Race 2009 (task #13): full MAS inventory is 18,311 `.gmt` members (24,807 total
  members in 26 MAS; earlier 118 figure was a subset). 200/200 sampled GMTs decode with
  the shared GSC skip=4 decoder; added as a `gsc` family root in `batch_convert.py`
  (regression test) and 100/100 batch sample written (`reason[ok]=100`). Recorded in
  `docs/current-mission.md` WS7.

## 2026-12-12
- RaceRoom/Volvo full corpus run complete (task #8): 16,629/16,629 GMTs written, 0 errors
  (RaceRoomTheGame 4,226 all gtr2-layout; RaceRoomTheGame2 10,377 = 9,405 gtr2-layout +
  972 racegmt-converted; VolvoTheGame 2,026 all gtr2-layout). Manifest
  `$HOME/tmp/opencode/rr_full/MEASUREMENT.md`; recorded in `docs/current-mission.md` WS6/§2.2.

## 2026-12-11 23:20:00 -0500
- F1 2000/01/02 full MAS corpus coverage (task #12, 2026-12-11): 261/261 archives read OK,
  0 failures. F12001's `.mts` payloads are nested MAS type-2 archives (not CUBE MTS);
  F12002 has 12,640 true CUBE MTS 4.10 + 460 nested MAS. F12002 MTS: mesh table/geometry
  12,632, triangles 745, GTR2 GMTs 355. Evidence in `$HOME/tmp/opencode/f1_coverage/`;
  recorded in `docs/current-mission.md` WS11/§2.2/queue.

## 2026-12-11 23:05:00 -0500
- RaceRoomTheGame full-corpus result (2026-12-11): 4,226/4,226 written, 0 errors,
  all gtr2-layout (report `$HOME/tmp/opencode/rr_full/RaceRoomTheGame_report.txt`); the
  background full run is still processing RaceRoomTheGame2 (10,377) and VolvoTheGame
  (2,026).

## 2026-12-11 22:40:00 -0500
- RF1 vehicle batch manifest (task #9, 2026-12-11): manifest at
  `$HOME/tmp/opencode/rf1_vehicle_batch/manifest.json` (12 dirs: FormulaIS, Hammer,
  Howston, NationalStockCar, PaceCar, Panoz, Rayzor, RebeZ, Venom, ZR, rF3, rTrainer;
  0 failed meshes each; each with the single documented warning `missing .eng or
  .hdc`). Physics fidelity: 23/23 source .hdv files match converted .hdc outputs
  with identical key sets (0 dropped, 0 added). Recorded in
  `docs/current-mission.md` WS2 and `knowledge/topics/vehicles.md`.

## 2026-12-11 22:32:56 -0500
- RF1 .hdv vs .hdc decision (2026-12-11): the 6 critical HDC keys (SpringMult, CGOffsetX,
  DamperMult, CorrectedInnerSuspHeight, AllowNoAntiSway, RearAntiSwayRate) are present in
  22/23 RF1 .hdv files; only rF3.hdv lacks CorrectedInnerSuspHeight -> no explicit .hdv
  emission needed; Race07 .hdc binary fix was Race07-specific. Recorded in
  knowledge/topics/vehicles.md; docs/current-mission.md WS2 next step 1 marked DECISION.
- §6 problems list updated: items 1/2/3/6 struck through DONE (dashboard refresh, CHANGES
  entries, SUMMARY telemetry claim, runtime path note); items 4 OPEN, 5 PARTIAL, 7/8 OPEN.
- knowledge/SUMMARY.md telemetry claim corrected (Telem reads correct offsets; Blocker #4
  remains: verify vehicle-name field on a converted car).

## 2026-12-11 22:28:58 -0500
- Mission doc expanded with §12 "Next steps plan (detailed execution plan)": per-task
  detail (objective/commands/done-when/budget/evidence) for every remaining task, condensed
  workstream open next steps, blocker next steps, and prioritized new ideas; task queue
  table gains a Status column (DONE/PARTIAL/IN FLIGHT/OPEN/DEAD END); RaceRoom GMT count
  corrected 14,525 -> 14,603; AGENTS.md "Current mission" updated to point at §12.

## 2026-12-11 22:12:00 -0500
- Task #6 (shared vehicle conversion): `vehicle_to_gtr2.py` facade re-exports the family-agnostic `convert_car()`/`validate_output()`/`_fix_hdc_tire_settings()` from `race07_vehicle_to_gtr2.py` (no new conversion logic); verified the implementation was already generic across 4 families — Race07 33/33 cars, RF1 12/12 vehicle dirs, BMW M3 Challenge (Safetycar + BMW M3, 0 failed meshes; BMW M3 35 archives/33 textures), Volvo The Game (S40 + SafetyCar, 0 failed meshes; 78/41 meshes) — with facade CLI + 2 regression tests (`tests/test_vehicle_to_gtr2.py`).
- Task #7 (batch_convert family filter): `batch_convert.py` gained repeatable `--family` CLI option and `batch_convert(roots=...)` subset filtering, enabling per-family measurements (e.g. `--family gsc`); regression test `FamilyFilterTest`. Bounded stratified samples recorded: GSC 500/500 written (0 failures); RaceRoom/Volvo 500/500 files each check mode (0 errors, all gtr2-layout) and 150/150 written each write mode. Recorded in `docs/current-mission.md` (§2.2, WS5/WS6), `CHANGES.md`; evidence in `$HOME/tmp/opencode/gsc_full/MEASUREMENT.md` and `$HOME/tmp/opencode/rr_full/MEASUREMENT.md`.

## 2026-12-10 16:30:00 -0500
- Current mission plan (2026-12-10): `docs/current-mission.md` restructured into a plan (verified facts, measured reality, per-workstream status/verified/next steps/done-when, problems list, operating notes); `AGENTS.md` current-mission line now refers to the full plan and its stale testing budget bullets were replaced with a pointer to `docs/testing-protocol.md`; `docs/status-handoff.md` "What to do next" points to the plan and the repo-count line corrected (8 commits ahead).

## 2026-12-10 14:59:36 -0500
- Track resolver quantization (2026-12-10): full track pass (`wholegame_tracks2`, `--kind track --no-resume`, 2 jobs, 5400.5 s) converted 67/67 tracks with 0 invalid/errors; unresolved texture refs = 107 distinct names = 44 missing source, 61 ambiguous cross-track contents (left reported by design), 2 fragment artifacts (`1.dds`, `2.dds`). Sky-placeholder skip: tiny (<1024 B) sky-class members (`sky`/`cloud`/`star`/`skybox`) are dropped when a stock sibling MAS archive ships a same-named member larger than 1024 B (Brno `skyboxi.dds` 240 B vs stock `SKYBOXI.DDS` 1024x128); report counter `placeholder_skipped`, regression test in `tests/test_race07_pipeline.py`. Recorded in `CAPABILITIES.md`, `knowledge/topics/race07-track-acceptance.md`, `docs/current-mission.md` WS4; tier budget claims re-baselined in `docs/testing-protocol.md`.

## 2026-12-07 00:30:00 -0500
- **BREAKTHROUGH: converted BMW 320si accepted by GTR2 client.** `PlayerFile::Restart()` reached, vehicle simulation running (Race Ability/CorneringAdd values updating each frame). Binary patch at `0x458080` in `GTR2.exe` (`push edi` / `call 0x447c00` / `pop edi`) preserves callee-saved `edi` through `0x447c00` copy routine which was corrupting it via `rep movsd` + `mov edi,[ebx+0x1864]`. Crash at `0x458085` fixed (now `0x458087` with `edi=0x3f547ae1` float bits instead of 0). Backup: `GTR2.exe.bak-pilot172-edi-preserve`. Added `TireBrand=2008_Yokohama_RWD` to converted .car file. Remaining: `arr244` element tails `+0x38..+0x57` contain `+Inf`/NaN → "Vehicle has zero or negative inertia" warning; `[object+0x1864]` contains float instead of pointer at `0x458087`; car not yet confirmed on track; telemetry offsets wrong for our GTR2 version. Full state in `docs/status-handoff.md` (2026-12-07), `docs/gtr2-runtime-setup.md` guard table.

## 2026-12-06 23:19:46 -0500
- Prior-art review of `<decomp-recomp-root>` completed and consolidated into `docs/prior-art-review-decomp-recomp.md`: method/scope notes; consolidated KB by prioritized theme (x86 PE/MSVC identification + FP; RTTI/vtables incl. proven live-vtable slot patch for D3D9 device; cross-game function ID; static recomp + incremental replacement incl. recomp-kit x87/CRT/D3D9 runtime semantics, import-command stream, incremental bindings/HUD reloads; differential testing + oracle doctrine; FP/physics semantics incl. vehicle port traps; asset formats; agent orchestration; failed approaches); tooling inventory; gap analysis; prioritized roadmap; experiments with pass/fail criteria.

## 2026-12-06 22:37:05 -0500
- Thorough pause record for pilots 119–168 (Phase 2 converted-BMW effort; still no cockpit/telemetry). NaN Setup440 corner objects traced to unregistered instances; stock wheel/spindle/steering GMTs register once *all* referenced textures are archive members (full WHEELS+STEX copy); DEBRIS0–4/BACKFIRE texture records use non-GTR2 sig `(0x18,-1,2,2)` and MOTEC GMT was never packaged. Repaired pilot123 cave clobber at `0x557b1e`; VAL upgraded to v4 (stack-buffer `VirtualQuery` + `Protect & 0xCC`, `0x66af68` 32B, clobbers `ecx/edx` — cave `0x5dcf8d` fixed to save `ecx`, site cave rejects stack-range dests). Gdb localization: manager `0x947e04` idx1 processing inside `0x62e7d0→0x62c060` corrupts saved `ebp` via garbage-destination stores; stock-vs-converted dumps show identical manager/parent/element indices — divergence confined to `arr244` tails `+0x38..+0x57` (converted `+Inf`/NaN). Sandbox `.hdc` zero-value suspects patched to stock values without fixing the `0x458085` crash. Full state (exe md5/backups, PLR, cas instance table, gdb scripts/logs, pitfalls, resume checklist) in `docs/status-handoff.md` (2026-12-06 late), `docs/format-findings.md` §15 Addenda 22–26, `docs/runtime-acceptance-plan.md`, `docs/gtr2-runtime-setup.md` guard table. Paused at repo `35799ac`+docs; push still requires fresh prompt + pre-push check.

## 2026-12-06 11:14:58 -0500
- Push completed: `9ccbca7..904d819` (20 commits, pre-push PASS). Pilots 56–65 recorded in `docs/format-findings.md` §15 Addendum 14 + runtime-setup guard table: shared-tail guard bypasses (`0x58a783`→`0x58a7cd`) require site guards at common tails; inner `+0x110` list walk at `0x4021a4` cycles on self-referencing `0x402c90` objects — capped via global counter `0x6fbff0` (stack-slot attempt corrupted the return address → `EIP=0x1`; all frame locals are temps); monitor load then spins in the `0x440xxx`/`0x43cb90` setup loop (next target). Cave space exhausted — in-place cave upgrades only.

## 2026-12-06 11:14:58 -0500
- Phase 2 converted-BMW debugging session recorded (`docs/format-findings.md` §15 Addenda 10–13, `docs/negative-results-index.md` §9, `docs/runtime-acceptance-plan.md`, `docs/gtr2-runtime-setup.md` guard inventory): sequential GMT material parse resyncs all records (RPMLIGHT desync refuted); passing/failing material headers word-identical where it matters; sandbox A/B exonerations for vehgen `RPMLIGHT1`/`WHEEL_STYLE1` rejection (header transplant, gate=1 rebuild, mesh bit29, GMT flags, texture additions — texture audit: 5/32 refs missing incl. `MOTEC_LED_RED`, `STYLE1` 00001 variants); registration/query/include-lib mechanics corrected (`0x5e67f0` duplicate-search, `0x5e6210` 4-char ID, `0x5e7f60` include wrapper, instancing fetch abort `0x616109`); `.sp`/`.car` inventories identical to stock, `.hdc` gaps (`SpringMult` commented, `RearAntiSwayRate`, `AllowNoAntiSway`, diffuser keys) sandbox-patched pending converter port; DRIVE-transition guard chain (11 sandbox exe sites + shared validator v2 range `<0x40000000`) reaches monitor reliably, latest crash `0x55b711` garbage-`esi` anomaly (dump lost after regs-only scan). No converted-car cockpit/telemetry yet; Phase 3 gaps unchanged.

## 2026-12-05 17:35:00 -0500
- Graceful driver exit: `gtr2_drive_linux.py` exits GTR2 via in-game menus by default (ESC pause -> Return to Garage -> LEAVE TRACK (82,572) -> tick (660,300) -> EXIT (81,555) -> tick), verified by process exit; `--no-exit-game` opts out. Fixed two ctypes crashes en route (XDefaultRootWindow argtypes truncation; XGetGeometry segfault — click mapping now fixed 1.6x/+32). Launch timeout is a safety net only.

## 2026-12-05 17:20:00 -0500
- Driving objective met: `gtr2_drive_linux.py` (new repo tool) completes garage exit -> pit lane -> merge -> lap (~277 s, lap increment) -> pit-in bonus (box stop, pit clipboard/crew, Return to Garage). Mouse steering (positional warp) + mouse-button throttle proved reliable under Wine/Xvfb; keyboard analog holds flicker (~0.1) while pulses give partial pedals and single-press shifts work with `Shift Mode="0"`/`Auto Clutch="0"`. Telemetry via `$rFactorShared$` through `/proc/<pid>/mem`. Updated setup doc, handoff, SUMMARY, CHANGES, runtime-wine topic.

## 2026-12-05 12:10:00 -0500
- Verified short driving session in the GTR2 DXVK sandbox: `Shift Mode="0"`/`Auto Clutch="0"` required for manual shifting; pulsed-key delivery (20 Hz) sustains clutch (→1.0) and weak throttle (~0.2) where steady XTest holds flicker to zero; single-edge shift presses engage gears (pulse trains overshoot). Telemetry read live from the `$rFactorShared$` memfd mapping via `/proc/<pid>/mem` (gear@240, rpm@244): neutral→1st, 0→5.73 m/s, 13.4 m garage exit to pit apron, ×2. W/S stall restart and pulsed steering did not register. Updated setup doc evidence/input notes, handoff, SUMMARY, CHANGES.

## 2026-12-05 11:26:30 -0500
- Verified DRIVE/cockpit entry in the UMU-Proton+DXVK GTR2 sandbox and documented the canonical Wine environment (`docs/gtr2-runtime-setup.md` 2026-12-05 update; handoff rewritten). Root cause of the `0x548FB1` DRIVE crash: null DirectSound endpoint because `winealsa` had no usable ALSA device in-container; fix = prefix registry `ALSAOutputDevices="null"` (REG_MULTI_SZ). In-game Controls review (Main Menu > CONTROLS): stock Ignition/Starter unbound `--`; sandbox binds Ignition=W, Starter=S, First=F, Shift Up=G, Shift Down=J, Clutch=Q, arrows drive. Home/PgUp cycle cameras under this Wine mapping; on-track arrows are direction indicators only. Sustained driving pending.

## 2026-12-04 09:55:00 -0700
- Inventoried `$AGENTSHARE` reference material and documented in `topics/agentshare-inventory.md`; updated `INDEX.md`, `SOURCES.md`, `SUMMARY.md`. Key items: `ccgep_sample_scripts`, `gtr2-agent-tools` (CC BY-NC 4.0), `gtr2-memory-operations-tool-wpf`, `simwiki-files`, plus existing `gog2portable`/`gtr2.1`.

- 2026-12-03 00:00:00 -0500: Documented `agentshare-gtr2.1 (read-only reference repo)` runtime reference (read-only). Key findings: GE-Proton11-15+umu 1.4.0+steamrt4, Xvfb :99, timeout-bounded Wine, DXVK v3.2 x32 `d3d9.dll` pinned/hash-validated as game-dir DLL, dedicated prefixes, PROTON_VERB=run, Z:\ path preservation, host glibc.i686/libgcc.i686 PV note. LIVE-LANES states GTR2 runs as 32-bit Wine under umu-run->GE-Proton->Wine rendered through DXVK. Comparison recorded against our UMU-Proton+DXVK2.7.1 smoke setup; actionable delta: test DXVK v3.2 game-dir DLL and clean GE-Proton prefix for session-load crash. Added `knowledge/topics/gtr2.1-runtime-reference.md`, INDEX/SOURCES entries. No in-game acceptance claim.

- 2026-12-02 17:30:00 -0500: Recorded GTR2Config.exe Wine no-hardware scratch validation (Wine 11.21, Xvfb): save/OK persisted Config.ini diffs with exit 0 for VSYNC/WindowedMode/ShaderLevel/VIDEOMODE mappings and multi-setting; Cancel unchanged exit 255 explained by dialog-loop return. WM_COMMAND 0x111 captured at dialog proc `0x406090` via winedbg --gdb; static control map and FSAA/AA behavior documented. `winegcc` baked-in include-path failure worked around with `-nostdinc`+explicit includes (verified by Resolution helper). FSAA 1202/Refresh 1203 cnt=0, AA persistence unverified, and GTR2.exe in-game acceptance remain env-blocked. Updated `docs/runtime-validation.md`, `docs/wine-runtime-guide.md`, `knowledge/topics/runtime-wine.md`, `knowledge/SUMMARY.md`, `knowledge/INDEX.md`.

- 2026-12-02 01:15:00 -0500: Bounded RaceRoomTheGame2 `rf1_whole_game.py` run (TMPDIR, structural/offline): 1 location, 20.3 s, 0 errors, 1 invalid — Nurburgring IGA TRK lacks `HATTarget=True`, absent in source too while all 34 stock GTR2 TRKs have it (same known source-template gap as RRTG2). Read-only all-corpus filename scan for 48 previously unresolved Race07 refs: 0 loose hits in 285,656 files; HAT extra-byte gap-midpoint probe: 0.500 median across all 14 branch groups, no decoder. Recorded in `CHANGES.md`, `docs/status-handoff.md`, `docs/race07-missing-ref-audit.md`, `docs/open-issues-research.md`, `knowledge/topics/hat.md`.

- 2026-12-02 00:51:07 -0500: Added `corpus_paths.CORPUS_ROOT` so tests and stock-template lookups resolve reference corpora at `../X` or `../isimotor/X` without symlinks/copies. All 61 corpus-backed test modules and the template-using converters were redirected; corpus-count assertions skip with a reason when absent; GMT variant sampling and two normal-tier tests no longer depend on glob order. Quick green (207 tests, 0 failures, 3 skipped); normal green (376 tests, 0 failures, 5 skipped; 600.7 s under competing host CPU load), after two order-sensitive test failures were fixed. Recorded in `CHANGES.md`, `AGENTS.md`, `README.md`, `docs/testing-protocol.md`, `knowledge/topics/testing-tooling.md`.

- 2026-12-01 00:00:00 -0500: Aggregate fresh-conversion measurement (tmp, all 38 stale-unresolved Race07 tracks, current code): stale 211 → fresh 176 unresolved refs, removed 35, added 0, split_artifact_refs_ignored 44, 12 changed tracks. Stale on-disk report not refreshed. Recorded in `docs/open-issues-research.md`, `docs/status-handoff.md`, `knowledge/SUMMARY.md`.

- 2026-11-30 12:45:00 -0500: Read-only GSC converted shader-def audit: 4 shader names / 499 instances undefined in `GTR2Steam/gfx.gtr` (143 defs) by material-string heuristic - dominant `L2BUMPSPECMAPT0MULT1MULT2CUSTOM` 486, plus 3 minor custom variants (13 total). Methodology narrower than earlier seeded-count metric. Recorded in `docs/open-issues-research.md`.

- 2026-11-30 12:12:00 -0500: Read-only audit of stale Race07 whole-game unresolved refs: 28/158 distinct basenames (29/211 instances) are split-boundary extraction artifacts (unbounded-only GMT occurrences), 130/158 (182/211 instances) are genuine bounded unresolved refs, 0 not found. All 130 genuine refs have bounded GMT context; top missing refs are real assets (banner/line/cone/ambulance/etc.), not collector artifacts. `L1DIFFUSET0T1XT2T3` absent from local GTR2Steam/Race07Complete GameData materials but defined in `GTR2Steam/gfx.gtr::DIFFUSE.GFX` (and other coreshader packs) - corrected scope. Collector fix committed; stale report not regenerated. Recorded in `docs/open-issues-research.md`.

- 2026-11-30 12:00:13 -0500: Rejected name-only remaps for the dominant GSC `L2BUMPSPECMAPT0MULT1MULT2CUSTOM` shader. Converted stage slices are `(0,1)/(1,1)/(2,6)/(0,0)` with six road slots (base/detail/racing-line/line-detail/spec/bump); across 623 stock GTR2 archives the only slice-compatible L0/L1 material expects base/spec/bump/cube/MATH/MATH, and stock `L2BUMPSPECMAPT0` uses five slots. Recorded in `docs/open-issues-research.md` and `docs/negative-results-index.md`; no code change.

- 2026-11-30 11:57:03 -0500: Exposed opt-in HAT generation in `race07_whole_game.py` (`--generate-hat`, `--hat-template`). HAT options are part of the manifest version so resumed tracks rebuild when the flag/template changes. Bounded Brno 2007 CLI run produced a clean 5,213-record HAT paired with its TRK. Whole-game regressions cover option threading and version invalidation. Quick 202/202, normal 366/366.

- 2026-11-30 11:43:24 -0500: Added HAT converter regressions for uppercase source-stem matching (Anderstorp `2007_ANDERSTORP.hat`) and negative AIW-height slope (Oschersleben). Quick 202/202, normal 364/364.

- 2026-11-30 11:38:25 -0500: Extended HAT verification to every Race07 AIW with a source HAT: 87 inspected, 25 same-signature GTR2 references, 25/25 generated `validate_hat()`-clean payloads (output residual 0.000-0.823 m median), 62 skipped with reasons. Corrected the fit claim from 24 to 25 layouts (including Anderstorp, found by case-insensitive stem matching) and the fit range to 0.01-1.46 m vs 0.70-11.99 m constant. Docs-only plus docstring corrections.

- 2026-11-30 11:25:24 -0500: Race07 HAT generation wired opt-in (`--generate-hat`): each converted AIW matched to a same-signature GTR2 HAT via `identify_hat_layout()`, generated, `validate_hat()`-checked, and written as `HAT_Dedicated/<TRK stem>.hat` (34/34 stock TRK-HAT stem pairs). AIW height auto-alignment upgraded from constant offset to least-squares scale+offset: 24 same-layout Race07 AIWs improved from 0.70-11.99 m to 0.00-1.41 m median nearest-record error (Brno 11.99 -> 0.37; Monza 2.44 -> 0.01). Brno 2007 end-to-end validates at 0.286 m. Also replaced a scratch-tree quick test with read-only rF1 Bama source. Quick 202/202, normal 363/363.

- 2026-11-30: static RE search for replay `small_b` producer/consumer in GTR2.exe/GTR2Dedicated.exe was negative (no 53-byte stride arithmetic, no float access at record+0x31, `.Vcr` xrefs only build paths); runtime tracing or symbols needed. Recorded in `docs/open-issues-research.md`.

- 2026-11-30: f0 cross-mesh hypothesis rejected on 6,155 stock GTR2 meshes (mixed previous/current byte pairs 5.6% vs 39.3% when both bytes reference the previous mesh). Recorded in `docs/negative-results-index.md` and `docs/open-issues-research.md`; no code changed.

- 2026-11-30: RaceGMT column 4 geometric-proxy negatives recorded (perimeter/max/min edge/XZ area: 0/1206 exact; median errors 8.99/1.99/2.69/1.52) plus no Race_Steam.exe xrefs for RaceGMT magic or submesh constants. Simple-scalar hypothesis family closed. `docs/negative-results-index.md`, `docs/open-issues-research.md` updated.

- 2026-11-30: HAT leaf tail word identified as a small surface-type selector: only 8 values across 149,799 GTR2 leaves (7/0/10/8/1/3/2/11), same pattern in Race07; GTL.exe writes vector entries 10 and 11 of the indexed table. Other leaf words are index-like (2,048/628 distinct). Exact table entry names remain unknown. Recorded in `docs/open-issues-research.md`.

- 2026-11-30: traced the HAT runtime consumer at GTL.exe `0x44fee0`: the leaf tail 16-bit word indexes a global 0x68-byte-entry vector at `0xb47ee8` (selected pointer at runtime +0x54), byte +0x18 goes to +0x58; the consumer builds a height plane and a six-entry quadratic surface matrix with QWORD 0.5 at `0x6c6af0`. Cached midpoint floats are recomputed, not read here. Recorded in `docs/open-issues-research.md`.

- 2026-11-30: re-traced GTL.exe `0x4503c0` with objdump/r2 for HAT non-index leaf fields: 34-byte read, tail 16-bit word copied to runtime node, three u32 pairs copied to runtime `+0x10`/`+0x14`, packed indices decoded and three 16-byte records copied into the node. Fields are carried into runtime, not inert; consumer use still unknown. Partial evidence recorded in `docs/open-issues-research.md`.

- 2026-11-30: verified GSC cubemap remap at scale: refresh 10/10 in 1,618.6 s, zero old cubemap shaders remain, sampled non-stock shaders 310 → 256, safety validator 0 errors. Updated `docs/open-issues-research.md`, `CHANGES.md`, `docs/status-handoff.md`.

- 2026-11-30: resolved the 288 GSC "malformed" materials as a string-extraction artifact — actual stage2 slice is (7,6) with the stock cubemap layout; added stage-compatible remap to `L2BUMPCMAPSPECMAPADDALPHAREFLECTT0`. Quick 200/200, normal 360/360; GSC refresh pending. `CHANGES.md` updated.

- 2026-11-30: f0 current-mesh hypothesis rejected on 6,705 stock GTR2 meshes (3.0% top pair vs 31.9% for the previous mesh on the same sample); recorded in `docs/negative-results-index.md` and `docs/open-issues-research.md`. No code changed.

- 2026-11-30: read-only scan of decrypted Race07 source GMT material strings found zero path-qualified references and zero spelling variants for the 158 unresolved texture basenames — no contextual evidence exists beyond the already-classified ambiguous/absent corpus candidates. Recorded in `docs/open-issues-research.md`.

- 2026-11-30: verified the stage-compatible GSC remaps at scale: refresh 10/10 in 1,548.5 s, sampled non-stock shader strings 360 → 310 (`L2CMAPADDT0` fully resolved; 81 mapped to `L1DIFFUSET0T1XT2T3`), safety validator 0 errors. Updated `docs/open-issues-research.md`, `CHANGES.md`, `docs/status-handoff.md`.

- 2026-11-30: added two stage-compatible ac2gtr2 shader remaps for GSC (`L2CMAPADDT0 → L2CMAPT0`, `L1T0MULT1LERPT2T3ALPHACUSTOM → L1DIFFUSET0T1XT2T3`) after verifying on-disk slice counts (2 and 4 textures). Real-corpus regression confirms stage prefixes unchanged. Quick 200/200, normal 360/360; GSC refresh pending. `CHANGES.md` updated.

- 2026-11-30: prototyped ac2gtr2 stage-map substitutions for remaining GSC shaders: name-field patches parse 129/129 (`L2CMAPADDT0`) and 62/62 (`L1T0...`) GMTs, but stage counts are 4–5 vs stock `L2CMAPT0`'s 9 and no stock `L1DIFFUSET0T1XT2T3` reference exists. Name-only remap unsafe; full per-level texture-slice rewriting required. Recorded in `docs/open-issues-research.md`; no code changed.

- 2026-11-30: raw stage-slice analysis of the 360 remaining non-stock GSC shader labels produced a decisive negative: zeroed stage-block signatures collapse to 52 stock templates (not discriminative), but texture-string sequences differ fundamentally (10+ textures vs stock 4–5 + MATH; some embed nested shader names). No safe name-only remap exists; stage-index slicing or producer evidence required. Recorded in `docs/open-issues-research.md`.

- 2026-11-30: measured the adaptive full-tier scheduler at 4 workers: 1,305.9 s, 921 tests, 0 failures, 5,183.6 worker-seconds (99% efficiency) — within the prior 1,053–1,391 s range, so no wall-time gain. Timing/efficiency reporting kept as diagnostics; optimization to-do closed. Updated `docs/testing-protocol.md`, `docs/status-handoff.md`, `CHANGES.md`.

- 2026-11-29: corrected worker policy — `run_tests.py --jobs` defaults to physical cores (4 here) but explicit values are honoured (memory guard only). The user declines >4 workers on this host as a usage decision; the 8-worker trial was removed from the plan. Updated `run_tests.py`, `docs/testing-protocol.md`, `docs/status-handoff.md`, `CHANGES.md`.

- 2026-11-29: implemented the adaptive full-tier scheduler in `run_tests.py`: per-test timing, EMA duration cache in gitignored `.cache/`, cost-weighted balanced shards, `--jobs` up to logical CPUs, and efficiency reporting. Runner tests 11/11, quick 199/199 (97% efficiency), normal 359/359 (79%). Full-tier wall-time comparison pending.

- 2026-11-29: reviewed the full-tier optimization to-do and replaced the step list with a concrete adaptive-scheduler feature plan. Timing evidence: ~5,000–5,300 worker-seconds total vs 1,230–1,391 s wall at 4 workers (~90–100% efficiency), so worker count is the main lever; plan adds per-test duration caching, equal-cost shards, optional `--jobs 8`, and efficiency reporting. Updated `docs/testing-protocol.md`, `docs/status-handoff.md`. No code changed.

- 2026-11-29: trialled step (a) of the full-tier optimization to-do (cached corpus listings and small-archive reads in `test_corpus_deep2.py`): 142 glob hits / 47 archive hits over 24 tests, but A/B wall time 156.7 s vs 159.7 s (~2%) — reverted as not worth the complexity. Quick tier 196/196 after revert. `docs/testing-protocol.md` and `docs/status-handoff.md` updated.

- 2026-11-29: testing policy revised to risk-based tier selection: quick for scoped changes, normal for shared/risky code, full only on explicit prompt or unusually broad changes; no automatic quick→normal→full ladder. Updated `AGENTS.md`, `docs/testing-protocol.md`, `docs/status-handoff.md`, `CHANGES.md`.

- 2026-11-29: recorded an explicit to-do for full-tier optimization in `docs/status-handoff.md` (#12), with ordered steps (per-worker corpus caching, cost-based shard scheduling, `--jobs 8` trial, module split if needed) and acceptance criteria (unchanged test counts, no weakened assertions, before/after timings). Detailed rationale in `docs/testing-protocol.md`. No code changed.

- 2026-11-29: extended `text_convert` with GTR2 ANI motion-block adaptation and HAT-cache skipping. Volvo Chayka now converts with 0 validator problems (was 11 ANI + HAT + MASFile issues). Quick 196/196, normal 356/356; full and driver refreshes pending. `CHANGES.md` updated.

- 2026-11-29: verified post-adaptation refreshes: rF1 16/16 (157.6 s), GTL 11/11 (50.8 s), GSC 10/10 (1,902.4 s), all 0 invalid/errors; no shader regressions (GSC still 288 malformed) and 0 runtime-safety errors. `CHANGES.md`, `docs/status-handoff.md` updated. Not pushed per policy.

- 2026-11-29: full ladder passed for the Volvo-style TRK/GDB adaptation: quick 195/195, normal 355/355, full 917/917 (0 failures, 1 skipped, 1,391.4 s). Refreshes of rF1/GTL/GSC whole-game outputs in progress. `CHANGES.md` updated.

- 2026-11-29: implemented bounded Volvo-style adaptation in `text_convert`: shared MASFile declarations for TRKs without them and missing GTR2 session keys for GDBs. Chayka one-off: 3 MASFiles, GDB clean; 11 ANI mismatches remain. Quick 195/195, normal 355/355; full and driver refresh pending. `CHANGES.md` updated.

- 2026-11-29: read-only VolvoTheGame review: Chayka TRK lacks MASFile lines, GDB lacks GTR2 session keys, ANI uses `Pos` blocks and HAT is a loose cache; AIW limits are already GTR2-safe. Documented in `docs/open-issues-research.md` as a bounded per-game adaptation candidate (1 location). Also recorded that remaining GSC shader labels have no stock name analogue.

- 2026-11-29: policy update — automatic commits remain allowed, but `git push` now requires an explicit user prompt each time; `pre_push_check.py` can run locally without a push request. Updated `AGENTS.md` and `CHANGES.md`.

- 2026-11-29: verified the GTL shader remap at full scale: refresh 11/11 in 53.4 s, 0 old labels, 971 stock-label GMTs. Final seeded shader audit: rF1 0, GTL 0, GSC 360 non-stock strings (from 38/34/942). Updated `docs/open-issues-research.md`, `CHANGES.md`, `docs/status-handoff.md`.

- 2026-11-29: full ladder passed for the GTL shader remap: quick 193/193, normal 353/353, full 915/915 (0 failures, 1 skipped, 1,220.7 s). GTL driver refresh in progress. `CHANGES.md` updated.

- 2026-11-29: raw stage-slice comparison justified a GTL name-only shader remap (`L1DIFFUSET0T1XT2` → `L1DIFFUSET0XT1T2`); implemented via decompressed archive members because raw `.gtr` bytes are zlib-compressed. Dijon one-off: 29 remapped, 0 old left. Quick 193/193, normal 353/353; full and GTL refresh pending. `CHANGES.md` updated.

- 2026-11-29: verified the gated GSC cubemap remap at full scale: refresh 10/10 in 1,667.4 s, 1,843 GMTs carry the target shader and exactly 288 malformed ones retain the old name (matching prediction). Safety validator 0 errors. Updated `docs/status-handoff.md`, `CHANGES.md`.

- 2026-11-29: full ladder passed for the gated GSC cubemap remap: quick 193/193, normal 352/352 (1 skipped), full 914/914 (0 failures, 1 skipped, 1,290.5 s). GameStockCar refresh in progress; predicted 1,750 remapped and 288 malformed leftovers. `CHANGES.md` updated.

- 2026-11-29: implemented the gated GSC cubemap shader remap (only stock-compatible 8-string material levels; malformed 18-string ones untouched). Brasilia one-off: 221 GMTs remapped, 36 malformed left. Quick 193/193, normal 352/352 (one scratch-dependent skip), full and GSC refresh pending. `CHANGES.md` updated.

- 2026-11-29: verified the shader-remap refreshes: rF1 16/16, GTL 11/11, GSC 10/10 (0 invalid/errors). No output retains `L0SPECULARMAPT0`; 1,799 rF1 and 5 GTL GMTs carry `L0SPECULART0`, while 2,038 GSC cubemap strings await the deferred remap. Runtime-safety validator: 0 errors on all three trees. Updated `docs/status-handoff.md`, `CHANGES.md`.

- 2026-11-29: full ladder passed after the stage-compatible shader remap: quick 192/192, normal 351/351, full 913/913 (0 failures, 1 skipped, 1,119.9 s). Refreshes of rF1/GTL/GSC whole-game outputs are in progress. Updated `docs/status-handoff.md`, `CHANGES.md`.

- 2026-11-29: implemented the first stage-compatible shader remap in `text_convert` (`L0SPECULARMAPT0` → `L0SPECULART0`, null-padded same-length fields), justified by 0 L0 texture strings in both stock and converted materials. Barcelona one-off: 47 GMTs remapped, 0 old strings left. Quick 192/192, normal 351/351; full and driver refreshes pending. Recorded in `CHANGES.md`, `CAPABILITIES.md`, `docs/open-issues-research.md`.

- 2026-11-29: final ladder after batch-convert parallelism: quick 191/191, normal 350/350, full 912/912 (0 failures, 1 skipped, 1,053.7 s). Serial/parallel reports and outputs match. Updated `docs/status-handoff.md`, `CHANGES.md`. No refresh pending; runtime acceptance still blocked.

- 2026-11-29: full ladder verified the runtime-safety validator: quick 191/191, normal 349/349, full 911/911 (0 failures, 1 skipped, 1,053.0 s); 0 errors and 88 advisories on current Race07 output. `CHANGES.md` updated; batch-convert ladder in progress.

- 2026-11-29: implemented bounded `--jobs` parallelism in `batch_convert.py` (archive-grouped tasks, worker-local reason counters, ordered parent writes, max 4 workers). Normal-tier regression confirms serial and parallel reports plus four output files are identical on a real VRL sample. Updated `docs/whole-game-drivers.md`, `CHANGES.md`; full ladder pending.

- 2026-11-29: added standalone `validate_runtime_safety.py` with corpus-backed GTR2-target errors (garagespots ≤3, Instance ≤31, folder ≤32) and heuristic advisories; applied to the current Race07 output: 0 errors, 88 advisories (missing stock shared MASFiles), 88 AIWs / 88 TRKs / 88,918 instance names checked. Quick tests added; ladder pending. Recorded in `CHANGES.md`, `README.md`.

- 2026-11-29: final verification ladder passed after the HAT metamorphic fixture fix: quick 189/189, normal 347/347, full 909/909 (0 failures, 1 skipped, 1,128.8 s). The limits-fix Race07 refresh was already verified (100/100, 8 clamped AIWs, 127 shortened instance names). Updated `docs/status-handoff.md`, `CHANGES.md`.

- 2026-11-29: quick tier caught 2 failures in new HAT metamorphic tests caused by a tie-prone symmetric synthetic circuit (float noise flipped nearest-neighbour choices under translation/scaling); fixture made irregular, all three invariants pass. Ladder restarted: quick 189/189, normal 347/347, full pending. `CHANGES.md` updated.

- 2026-11-29: measured material-shader adapter targets read-only: 56 stock GTR2 shader labels from 623 archives; seeded 10-archive samples of converted outputs found 38 non-stock rF1 strings (`L0SPECULARMAPT0`), 34 GTL (`L1DIFFUSET0T1XT2`) and 942 GSC across 9 labels (top 636). Added tables to `docs/open-issues-research.md`, `knowledge/topics/ac2gtr2.md`, `docs/status-handoff.md`, `CHANGES.md`. No code changed.

- 2026-11-29: added quick-tier metamorphic HAT positional tests (`tests/test_hat_metamorphic.py`): x/z translation, uniform scaling and height-shift invariance with auto fitting. Registered in QUICK; compile and tier listing pass. Execution deferred until the in-flight Race07 refresh completes, per the test-before-refresh policy.

- 2026-11-29: verified the sharded test runner: quick 186/186, normal 344/344, full 906/906 (0 failures, 1 skipped) in 1,081.9 s vs 2,705.2 s pre-sharding (~2.5× faster). No assertions weakened; per-module timings confirm `test_corpus_deep2` was the critical path. Updated `docs/testing-protocol.md`, `docs/status-handoff.md`, `CHANGES.md`.

- 2026-11-29: implemented the test-runner parallelization plan in `run_tests.py`: per-module timings, contiguous method shards for modules >40 tests, longest-first scheduling and free-memory worker cap; shard results merge into one per-module record so counts stay comparable. Targeted runner tests 8/8 pass. Full ladder and wall-time comparison pending; recorded in `CHANGES.md` and `docs/testing-protocol.md`.

- 2026-11-29: implemented two corpus-backed GTR2-target conversions in `race07_to_gtr2.py`: `garagespots` clamped to actual `GarPos` slots (1..3), and `Instance=` names >31 shortened deterministically. Verified with quick helper tests (185/185), normal tier (343/343) and one-off real-corpus checks (Zandvoort_2007 AIWs 6→3, 17 long source TRK names shortened to ≤31). Full tier and refresh pending; recorded in `CHANGES.md`, `CAPABILITIES.md`, `docs/format-findings.md`.

- 2026-11-29: verified the encrypted-GMT fix at full scale: the post-test refresh converted 100/100 items in 3,402.4 s with 0 invalid/errors; textures 22,061→23,606, materials 4,834→18,728, resolved 925→2,470, unresolved refs 44→211 (the old count omitted refs from encrypted GMTs). End-to-end stem audit of 67 tracks reduced dangling material refs 386→98. Updated `CHANGES.md`, `CAPABILITIES.md`, `knowledge/SUMMARY.md`, `docs/status-handoff.md`, `docs/open-issues-research.md`.

- 2026-11-29: completed the quick → normal → full ladder for the encrypted-GMT fix after correcting a stale f0 threshold found by the first full run: quick 183/183, normal 341/341, full 903/903 (0 failures, 1 skipped, 2,693.1 s). Per the new policy the Race07 full refresh was launched only after the full tier passed. Updated `docs/status-handoff.md`, `CHANGES.md`.

- 2026-11-29: cross-checked `../ac2gtr2` safety rules against local game corpora instead of assuming engine rules: GTR2/GTL/rF1/GSC/SCE/AMS AIWs cap `garagespots` at 3 (Race07 8 files at 6–40, also in converted output), GTR2/GTL TRK `Instance=` names max 25 (Race07 up to 48; 127 converted names >31), stock GTR2 HATs contain needle triangles, location folders max 20 chars, pitspots max 52. Added `docs/format-findings.md` §0b and updated `knowledge/topics/ac2gtr2.md`, `docs/negative-results-index.md`, `docs/open-issues-research.md`, `docs/status-handoff.md`, `CHANGES.md`. No code changed.

- 2026-11-29: deep-dived `../ac2gtr2` beyond the initial inventory: source-level shader/prefix tables and line references, rF1 AIW/TRK sanitation rules, `parallel.py` ordered-map memory cap, and runtime crash causes (HAT needle/distant triangles in `SpecialFX::Init()`, AIW pit/grid limits, path/Instance limits, coincident-face flicker). Expanded `knowledge/topics/ac2gtr2.md`; cross-referenced in `docs/format-findings.md`, `docs/negative-results-index.md`, `docs/open-issues-research.md`, `docs/status-handoff.md`, `CHANGES.md`. GPLv3 reference only, no code copied.

- 2026-11-29: inventoried the GPLv3 `../ac2gtr2` reference converter read-only and created `knowledge/topics/ac2gtr2.md` with its GMT v2.10, shader, `specialfx.tec` prefix and validator facts plus concrete opportunities (material/shader adapter, stronger validators, placeholder tradeoff, multi-layout support). Added source/index entries and cross-references in `docs/format-findings.md`, `docs/open-issues-research.md`, `docs/status-handoff.md`, `CHANGES.md`. No code or game data copied.

- 2026-11-29: full tier exposed a stale guard in `test_f0_halves_family_stable` (>2,000 groups vs 1,966 actually present in the 25,001-mesh sample, order-independent). Threshold corrected to ≥1,900; targeted test passes and the verification ladder restarted at quick (183/183) then normal (341/341). Full re-run in progress; no refresh started.

- 2026-11-29: added the rule that tests are the evidence that refresh/generation/conversion scripts will behave: finish quick → normal → full before running any such script, never concurrently; restart interrupted refreshes with `--no-resume`. Updated `AGENTS.md`, `docs/testing-protocol.md`, `docs/status-handoff.md`, `CHANGES.md`.

- 2026-11-29: updated the verification policy: when checking a fix, run quick → normal → full in order, repairing failures before advancing. Quick is a small seeded random sample, normal a broader stratified/rotating sample, full an exhaustive linear sweep. Full is authorized for this ladder but still barred from hooks, pre-push and generic test requests. Updated `AGENTS.md`, `docs/testing-protocol.md`, `README.md`, `docs/status-handoff.md`.

- 2026-11-29: found that JCA-encrypted standard GMTs were parsed before decryption, so their material texture refs were silently skipped (386 distinct refs had no same-stem member in converted tracks). Fixed by decrypting source GMT bytes before parsing/collection; quick regression added, normal tier 341/341. Targeted re-runs resolve the new refs; full refresh in progress. Recorded in `CHANGES.md`, `docs/open-issues-research.md`, `CAPABILITIES.md`.

- 2026-11-29: added per-run deltas to `race07_whole_game.py`'s report (`run_deltas` map plus `summary.run_delta` counts), distinguishing new items from regressions on previously reported items. `conversion_status.py --whole-game` now displays the last delta counts. Quick, unit and end-to-end injected-regression checks pass, normal tier 340/340. A bounded `--no-resume` test had replaced the accumulated 100-item manifest/report; a full refresh restored 100/100 entries (3,212.7 s, 0 invalid/errors) and a resume-only bounded run left all 100 results intact with an empty delta. No output trees were affected.

- 2026-11-29: found and fixed a sign error in HAT v2 auto height alignment (a +10 m AIW shift previously produced +20 m). Negating the fitted median delta makes output invariant to uniform elevation shifts and closer to the template height scale; metamorphic regressions added to `tests/test_media_tool.py`. Restamped all four whole-game manifest versions in place; dry-runs skip 100/16/10/11. Recorded in `CHANGES.md` and `docs/open-issues-research.md`; normal tier 338/338.

- 2026-11-29: expanded `docs/status-handoff.md` with a detailed session record (commands, corpus evidence, self-caught bugs, refresh/manifest decisions, test counts, push range, scratch paths and remaining next steps) so the session can be resumed after a context clear. No code changed.

- 2026-11-29: completed the GameStockCar whole-game run with `rf1_whole_game.py` after generalizing shared-archive discovery: 10/10 locations converted and validated in 1,543.7 s (55 archives, 13 AIW, 13 TRK, 26 adaptations, 195 TDF vars); resume skips all 10. Recorded in `CAPABILITIES.md`, `CHANGES.md`, `docs/whole-game-drivers.md`, `docs/status-handoff.md`.

- 2026-11-29: generalized `rf1_whole_game` shared-archive discovery to case-insensitive `.mas` files at the Locations root and in sibling no-SCN folders (GameStockCar's `ReizaCommon/AdPackStockcar.MAS`); a single GSC track now validates. Added quick regression; normal tier 338/338. Full GSC run still in progress.

- 2026-11-29: independently parsed all 15,626 GMT members in the converted rF1/GTL whole-game trees with zero failures; `validate_materials` reports 263/89 advisory terrain-prefix naming issues inherited from source strings. Recorded in `docs/open-issues-research.md` and `CHANGES.md`.

- 2026-11-29: improved `rf1_whole_game` template selection to match the enclosing rF1 location folder against GTR2's same-named folder (source basename stays the lookup key), falling back to generic Anderstorp configs. Full re-run still 16/16 valid (112.1 s). Updated `CAPABILITIES.md`, `docs/whole-game-drivers.md`, `CHANGES.md`; normal tier 337/337.

- 2026-11-29: extended `conversion_status.py --whole-game` to read `rf1-manifest.json` and `gtl-manifest.json` in addition to Race07's `manifest.json`, falling back to raw per-item report counters and using a driver-neutral heading; family table now shows 16/16 rF1 and 11/11 GTL locations. Quick-tier tests added; normal tier 337/337.

- 2026-12-01: VCR replay corpus characterization (read-only): 115 files across 14 roots; size 729..12,837,603; first4 bytes show gzip magic in 85 files plus small-int headers. Format semantics unconfirmed.

- 2026-12-01: GSC small-count unresolved shader stage signatures (staged gsc_whole): L2SPECULART0XT1 7 matches (in stock GTR2 GMT, not gfx def), L2BUMPSPECMAPT0MULT1CUSTOM 5, L2BUMPSPECMAPT0CUSTOM 1, L0SCREENT0 1 (not in gfx def or stock GTR2 GMT). No safe remap.

- 2026-12-01: GSC stage-signature evidence for `L1USEVERTEXONLY`/`L2USEVERTEXPIXEL` (staged gsc_whole scan): 421/144 matches with common TREESHADER/vertex-pixel stage combinations; both present in stock GTR2 GMT materials (engine/stage tokens, not gfx ShaderName defs).

- 2026-12-01: Race07Vanilla car-only whole-game refresh measurement (TMPDIR, `--kind car --jobs 4`): 5 items, 0 errors, 0 unresolved/split-artifact refs, 455 meshes. Not in-game validated.

- 2026-12-01: Race07Vanilla track-only whole-game refresh measurement (TMPDIR, `--kind track --jobs 4 --generate-hat`): 24 items, 0 errors, 75/61 unresolved instances/distinct, 31 split-artifact ignored, 969 resolved, 19437 meshes. No stale keep; not in-game validated.

- 2026-12-01: SimTopRace2009 whole-game re-run after Baires fix (TMPDIR): 12 items, 12 converted, 0 invalid, 0 errors (986.8s).

- 2026-12-01: TC2000 whole-game re-run after Baires/post-pass fixes (TMPDIR): 12 items, 12 converted, 0 invalid, 0 errors (585.8s). Baires converts cleanly; Potrero revalidated by post-pass.

- 2026-12-01: `rf1_whole_game.py`/`gtl_whole_game.py` post-pass reclassifies cross-track/order-dependent unresolved-MASFile-only invalids when refs become known after validation. Verified TC2000 `--only Potrero --only SantaFe` 2 converted, 0 invalid, Potrero revalidated. Regression tests added.

- 2026-12-01: Fixed `gmt_layout.old_to_new_semantic` no-submesh edge case: fallback to structural `old_to_new` when 0x174 table indicates objects. Verified on SimTopRace2009/TC2000 Baires JET.GMT (ISI-encrypted old-layout, mesh_count=0, obj_count=1). SimTop Baires converts+validates ok; TC2000 Baires converts but has unrelated unresolved `logos.gtr` TRK validation issues. Regression test added.

- 2026-12-01: Bounded rF1-lineage whole-game refresh measurements (`rf1_whole_game.py`, TMPDIR): Lexus 3/0err, RRTG2 1/1invalid, SimTopRace2009 12/1err (Baires no decodable submeshes), SLF2009 6/0err, TC2000 12/1err+1invalid (Baires/Potrero), Volvo 1/0err. Structural/offline only.

- 2026-12-01: Full GSC whole-game refresh measurement (`rf1_whole_game.py` on GameStockCar, TMPDIR, locations-only): 10 items, 0 errors, 0 unresolved/split-artifact refs, same as stale keep (10, 0). No regressions. Not in-game validated.

- 2026-12-01: Full RF1 whole-game refresh measurement (`rf1_whole_game.py`, TMPDIR, locations-only): 16 items, 0 errors, 0 unresolved/split-artifact refs, same as stale keep (16, 0). No regressions. Not in-game validated.

- 2026-12-01: Full GTL whole-game refresh measurement (`gtl_whole_game.py`, TMPDIR, locations-only): 11 items, 0 errors, 0 unresolved/split-artifact refs, same as stale keep (11, 0). No regressions. Not in-game validated.

- 2026-12-01: Full Race07 car-only whole-game refresh measurement (`race07_whole_game.py --kind car --jobs 4`, TMPDIR): 33 cars, 0 errors, 0 unresolved/split-artifact refs, same as stale car-only keep report (33, 0). No regressions. Not in-game validated.

- 2026-12-01: Full Race07 track-only whole-game refresh measurement (`race07_whole_game.py --kind track --jobs 4 --generate-hat`, TMPDIR): 67 tracks, 0 errors; vs stale track-only keep report 176/126 unresolved instances/distinct vs 211/158 (-35/-32), 44 split-artifact refs ignored vs 0 recorded, 0 new distinct unresolved refs. 25 HAT gen / 63 skip. Not in-game validated.

- 2026-12-01: Bounded Race07 66-track refresh sample: added Valencia_2008/2010/Valerbanen/Vara/Zandvoort_2007/Zolder09 (6 not in stale keep report). Observed ur/split: 0/0,0/0,3/0,2/4,1/0,6/0. Zolder09 last track dir; shared/specialfx/markers excluded. Sample only.

- 2026-12-01: Bounded Race07 65-track refresh sample: added Valencia_2008/Valencia_2010/Valerbanen/Vara/Zandvoort_2007 (5 not in stale keep report). Observed ur/split: 0/0,0/0,3/0,2/4,1/0; HAT dry-run gen on Valencia_2008/2010. Sample only.

- 2026-12-01: Bounded Race07 60-track refresh sample: added Ring_Knutstorp_10/Road_America/Sturup/Valencia/Valencia_2007 (5 not in stale keep report). Observed ur/split: 0/0,0/0,1/0,1/0,5/6; HAT dry-run gen on Valencia/Valencia_2007(4). Sample only.

- 2026-12-01: Bounded Race07 55-track refresh sample: added Porto/Poznan/Puebla/Puebla_2008/Ring_Knutstorp (5 not in stale keep report). Observed ur/split: 3/1,2/0,5/0,0/0,0/0. Sample only.

- 2026-12-01: Bounded Race07 50-track refresh sample: added Oschersleben_2008/Oschersleben_2010/Pau/Pau_2008/Portimao09 (5 not in stale keep report). Observed ur/split: 0/0,0/0,1/0,0/0,0/0; HAT dry-run gen on Oschersleben_2008/2010. Sample only.

- 2026-12-01: Bounded Race07 45-track refresh sample: added Nurburg/Okayama/Okayama_2010/Oschersleben/Oschersleben_2007 (5 not in stale keep report). Observed ur/split: 2/5,2/0,2/0,0/0,3/0; HAT dry-run gen on Oschersleben(3)/Oschersleben_2007(3). Sample only.

- 2026-12-01: Bounded Race07 40-track refresh sample: added MidOhio/Monza/Monza_2007/Monza_2008/Monza_2010 (5 not in stale keep report). Observed ur/split: 2/0,0/0,2/0,0/0,0/0; HAT dry-run gen on Monza/Monza_2007(3)/Monza_2008/Monza_2010. Sample only.

- 2026-12-01: Bounded Race07 35-track refresh sample: added Macau_2010/Magny-Cours/Mantorp/Mantorp_10/Marrakech (5 not in stale keep report). Observed ur/split: 0/0,5/0,0/1,0/1,1/3. Cumulative stale deltas unchanged. Sample only.

- 2026-12-01: Bounded Race07 30-track refresh sample: added Karlskoga_10/Laguna_Seca/Macau/Macau_2007/Macau_2008 (5 not in stale keep report). Observed ur/split: 25/0,2/0,0/0,5/12,0/0. Cumulative stale deltas unchanged. Sample only.

- 2026-12-01: Bounded Race07 25-track refresh sample: added Gothenburg_10/Hill/Hockenheim/Imola_2007/Imola_2008 (5 not in stale keep report). Observed ur/split: 0/0,1/0,16/2,19/7,5/0. Cumulative 20-track deltas unchanged. Sample only.

- 2026-12-01: Bounded Race07 20-track refresh sample (current code, hat dry-run) vs stale keep report: 16 unchanged; 4 stale unresolved became split-artifact-ignored (Chayka `01.dds`, CrownePlazaRaceway `ll04.dds`, Estoril_2007 `wall01.dds`, Estoril_2008 `avilha_add.dds`). HAT dry-run: 4 generated, 16 skip/no-ref-HAT. Sample only.

- 2026-12-01: Bounded Race07 15-track refresh sample (current code, hat dry-run) vs stale keep report: 13 tracks unchanged; Chayka `01.dds` and CrownePlazaRaceway `ll04.dds` became split-artifact-ignored. HAT dry-run: 4 generated, 11 skip/no-ref-HAT. Sample only.

- 2026-12-01: Bounded Race07 10-track refresh sample (current code, hat dry-run) vs stale keep report: 9 tracks unchanged unresolved; Chayka stale `01.dds` now 0 unresolved/1 split-artifact-ignored. HAT dry-run: 4 generated, 6 skip/no-ref-HAT. Sample only; whole-game impact unmeasured.

- 2026-12-01: Bounded Race07 refresh sample (3 tracks, current code, hat dry-run): Anderstorp_2007 0 unresolved/0 split-artifact/HAT generated; Chayka 0 unresolved/1 split-artifact/no GTR2 ref HAT; Brno 1 unresolved (`banner.dds`)/0 split-artifact/no GTR2 ref HAT. Sample only.

- 2026-12-01: CUBE MTS corpus characterization (read-only): 68/68 files (all NascarSimRacing) parse as 4.20, 68/68 parse_mesh_table succeeds, descriptor counts 2(66)/1(2); no 4.10 files in scanned tree.

- 2026-12-01: RaceGMT column 4 texture-axis/record-float negative (590 PEOPLE_STAND records): no match within 1e-5 against axis cos/sin, vertex texture U values, u0+u1+u2, or direct floats[0]-[3]/f0*f1. Semantics remain unknown.

- 2026-12-01: GSC `L2BUMPSPECMAPT0MULT1MULT2CUSTOM` stage-signature evidence (gsc_whole scratch, 237 materials): two signatures with stage2 type 0/no tex and stage3 empty/2 tex refs; no exact shader def found in scanned GTR2/GTL/RF1/Race07/GSC archives/loose defs. No safe remap.

- 2026-12-01: RaceGMT column 4 plane/normal negative (read-only, 590 PEOPLE_STAND records, 48 files): no match within 1e-5 against area, 2*area, normal components, dot(n,p0), dot(n,centroid), -dot(n,p0), unit-normal plane distance. Semantics remain unknown.

- 2026-12-01: GTL.exe HAT selector table evidence (read-only PE/static): VA 0xb47ee8 is in `.data` BSS (rva 0x747ee8 beyond file rsz); init calls VA 0x4025b0/0x4025bc -> 0x521b20; lookup VA 0x521ae0 scans stride 0x74 (116) by index at dword +4. Entry contents remain runtime-initialized/unidentified.

- 2026-12-01: GMT f0 confirming sample (GTR2Steam locations, seed 7, 1185 markers/827 with prev): both offsets 1..4 90.8%, top pairs (2,1)/(1,4)/(1,2); byte-sized 65.1%, even-low up==lo+1 57.4%. Semantics remain unresolved.

- 2026-12-01: Added conservative `GmtMaterial.shader` property (first `L0/L1/L2` string) and unit test; improves shader extraction convenience without changing GMT parsing.

- 2026-12-01: HAT branch extra-byte correlation audit extended: control 0 hi+lo==7, control 1 hi+lo==15; no simple leaf-count/depth/balance, first/second-u32, child record-extent, or axis/side-separation discriminator. Control 1 record-index ordering/partition bias correlates with extra (lnorm 0.555->0.420, rnorm 0.456->0.592, bnorm ~0.505 as extra 150->225); control 0 right-biased. First/second u32 are not record-index split thresholds (|r|<=0.05, in-range 0.002-0.004%). Semantics remain unassigned.

- 2026-12-01: HAT branch extra-byte correlation audit (same 34-file/1,093,014-node scan): control 0 values satisfy hi+lo==7, control 1 hi+lo==15; left/right subtree leaf counts, depths and balance ratios similar across values (no simple discriminator). Semantics remain unassigned.

- 2026-12-01: HAT branch extra-byte full-stock scan (34 GTR2Stock files, 1,093,014 branch nodes): 14 distinct values; control 0 gives 8 values (low/high nibbles 0-7), control 1 gives 6 (low 1-6, high 9-14), control 2 has 0 occurrences. Semantics still unassigned; recorded in `knowledge/topics/hat.md` and `docs/open-issues-research.md`.

- 2026-12-01: small format-audit evidence: Race07 GMT f0 preservation sample 20 GMTs/0 mesh f0 mismatches (sample only); GTR2Stock HAT tail-selector full scan 34 files/1,830,182 leaves gives 10 distinct values (adds 4/5 to prior 8-value report). Updated `knowledge/topics/hat.md` and `docs/open-issues-research.md`.

- 2026-12-01: read-only GSC shader family compatibility audit (`docs/gsc-shader-family-compat-audit.md`): 8 requested absent shader names have 0 local def hits (archives/loose files/converted outputs); closest GTR2 gfx defs differ by shadow/custom/mult/texture-role variants with no safe remap evidence. Validated 14 small-count gsc_whole byte-scan occurrences (L2SPECULART0XT1/L2BUMPSPECMAPT0MULT1CUSTOM/L2BUMPSPECMAPT0CUSTOM/L0SCREENT0) as real null-padded GMT material shader strings present in `GmtMaterial.strings` (`GmtMaterial` has no dedicated `shader` field).

- 2026-12-01: read-only ambiguous-ref non-track-local uniqueness audit (`docs/race07-ambiguous-ref-nonlocal-uniqueness-audit.md`): 71 loose-walk ambiguous refs all have Race07Complete-only multi-hash candidates (0 cross-corpus uniqueness), 70/71 have differing dims/fourcc/bytes; 5 archive-only GTR2 ambiguous refs also lack uniqueness. No safe automatic resolver.

- 2026-12-01: read-only ambiguous-ref disambiguation audit (`docs/race07-ambiguous-ref-disambiguation-audit.md`): top ambiguous refs (cone, ambulance, asphalt_tem, border01) have multiple distinct candidate SHA256s with no reporting-track-local match and no strong material/dimension evidence; full same-track candidate scan found 0/76 ambiguous refs with a same-reporting-track candidate. No safe automatic resolver.

- 2026-12-01: read-only source-presence audit for 48 loose-walk-missing genuine-or-mixed Race07 unresolved refs (`docs/race07-missing-ref-audit.md`): 0 exact/stem image matches in reporting Race07 source tracks. GTR2/GTL/RF1 in-archive scan (1,195 archives, 0 errors) found 5 refs in GTR2 archives but all ambiguous by SHA256 (`barfence2.dds`, `image5.dds`, `sandedge1.dds`, `skid_brake7.dds`, `weed_02b.dds`); 43 remain missing. Full Race07Complete tree scan found 0 exact hits for those 43. Evidence-blocked for safe automatic resolution.

- 2026-12-01: regenerated `docs/race07-unresolved-ref-context.json` from stale whole-game report + converted GTR GMT scans; validated 158 distinct / 211 instances exact match. Corrected classification: 119 genuine-or-mixed (169 bounded instances), 39 pure split-artifact (40 instances), 2 mixed (`2.dds`, `d.dds`). Basename/stem SHA256 classification over 119 genuine-or-mixed refs: 43 missing, 62 ambiguous exact, 14 ambiguous stem, 0 unique (after GTR2/GTL/RF1 in-archive scan). Read-only loose-file scan (4,216 files, .fx/.fxh/.hlsl/.shader/.txt/.def) found 0 hits for 8 previously absent GSC shader names; archive scan (4,941) already recorded only `L2BUMPSPECMAPT0MULT1MULT2CUSTOM` usages. Updated resolution-pass/open-issues/status-handoff docs. No code/converter behavior changed.

- 2026-11-29: added `gtl_whole_game.py`, a resumable whole-game GT Legends driver. Full vanilla run: 11/11 locations converted and structurally validated in 30.8 s (53 archives, 25 TRKs, 75 config adaptations, 153 files); resume skips all 11. Fixed template-key mapping and an empty fingerprint caused by using the corpus root instead of the project directory. Recorded in `README.md`, `FEATURES.md`, `CAPABILITIES.md`, `CHANGES.md`, `tests/test_gtl_whole_game.py`; normal tier 333/333.

- 2026-11-29: added `rf1_whole_game.py`, a resumable whole-game rFactor driver. Full vanilla run: 16/16 locations converted and structurally validated in 111.0 s (70 archives, 39 AIW, 39 SCN→TRK, 78 template adaptations, 273 TDF variables); resume skips all 16. Fixed two self-caught bugs (repo-vs-source template path and dry-run clobbering the report). Recorded in `README.md`, `FEATURES.md`, `CAPABILITIES.md`, `CHANGES.md`, `tests/test_rf1_whole_game.py`; normal tier 330/330.

- 2026-11-29: verified differential physics preservation for all 33 converted Race07 cars (torque curves, gear pools, selected ratios all unchanged) using decrypted in-memory source mirrors; recorded in `docs/open-issues-research.md` and `CHANGES.md`. In-game physics acceptance remains untested.

- 2026-11-29: completed the full 100-item Race07 refresh under the stem-tolerant texture resolver (3,174.8 s at `--jobs 2`): 100/100 converted, 0 invalid/errors, unresolved refs 99→44 (78→41 basenames), textures 22,055→22,061, resolved 919→925. Corrected `_coverage()` to count `resolved_stem`, then recomputed manifest version/coverage in place from the unchanged reports; dry-run confirms all 100 entries reusable. Normal tier 327/327. Recorded in `CHANGES.md`, `CAPABILITIES.md`, `knowledge/SUMMARY.md`, `docs/open-issues-research.md`, `docs/status-handoff.md`.

- 2026-11-29: measured HAT record offsets from AIW waypoint segments on three GTR2 tracks; 15–29% lie within one `wp_width`, p90 reaches 4–11× width, so narrow lateral sampling is insufficient. Also showed long HAT triangles occur at the modal tree depth (p90 perimeter 36–44 m), not shallow splits. Recorded in `docs/open-issues-research.md`, `docs/negative-results-index.md`, `docs/status-handoff.md`, `CHANGES.md`; no code changed.

- 2026-11-29: verified that SimBin material texture lookup is extension-insensitive (1,295/1,327 stock GTR2 `.tga` refs have same-stem `.dds` members; 20 have exact `.tga` members). Added `corpus_assets.resolve_stem()`/`resolve_archived_stem()` and stem-tolerant fallback in `race07_to_gtr2.convert_track()` with explicit image-suffix allowlists and unique-payload checks; targeted re-conversion cut unresolved refs 9→1 (Chayka), 30→2 (Okayama_2010) and 27→25 (Karlskoga_10) with valid output. Recorded the `.gmt`-as-texture negative, quick-tier regressions, and full-corpus evidence in `docs/format-findings.md` §0, `docs/open-issues-research.md`, `CHANGES.md`. Full manifest refresh pending after converter fingerprint change.

- 2026-11-28: expanded `docs/status-handoff.md` into a full session resume record (original plan, verified state, what worked/didn't, blockers, still open, commit/push state, brainstormed task ideas) and added a matching "Research backlog / candidate next tasks" section to `docs/open-issues-research.md`; indexed both in `knowledge/INDEX.md` for clean-context restart. No code changed.

- 2026-11-28: implemented HAT generator v2 from AIW terrain. Established that AIW waypoints sit 3.6-6.8 m (median) from HAT records in (x,z) and their Y correlates with nearest-record height (r 0.63-0.97) up to a per-track offset. Added `hat_samples_from_aiw`, `hat_adjacent_triangles`, `generate_hat_from_aiw`, `hat_triangle_stats` and the `hat-generate-from-aiw` CLI; generalized `generate_hat_skeleton` to independent polygon/record counts. On 3ANDERSTORP/3Brno/3Barcelona generated files validate clean and match real depth (13 vs 14-15), median perimeter (~7.8 vs 8.5-11.7 m) and shared-edge fraction (0.72-0.74 vs 0.68-0.83), but sample only the racing line with no long-triangle tail. Recorded in `docs/open-issues-research.md`, `topics/hat.md`, `CAPABILITIES.md`, `FEATURES.md`, `CHANGES.md`; full-tier regressions added.
- 2026-11-28: first complete 100-item whole-game pass (98 converted, 0 exceptions, 55,899 meshes, 643 RaceGMT, 22,055 textures) found exactly two invalid tracks: CrownePlazaRaceway `MARSHAL1.BMP` and Sturup `stretlight.tga`. Both decrypt with the default JCA key but were rejected by `_looks_like_media()` because the heuristic lacked BMP `BM` and colour-mapped TGA (types 1/9) signatures. Broadened the heuristic with strict header checks to avoid wrong-key false positives; targeted re-conversion yields 2/2 valid tracks. Recorded in `docs/open-issues-research.md`, `CAPABILITIES.md` and a `tests/test_media_tool.py` regression; final full refresh under the new fingerprint then converted 100/100 items with 0 invalid, 0 errors, 0 failed meshes, 55,899 meshes (55,830 valid), 22,055 textures, 4,834 materials and 643/643 RaceGMT; 99 unresolved refs and 7 advisory physics warnings remain.
- 2026-11-28: implemented bounded `--jobs` parallelism in `race07_whole_game.py` (default 1, cap 4). Parent owns discovery/resume/manifest/caches; forked workers inherit the asset indexes copy-on-write and write only their own trees. Verified on a two-car real-corpus run (jobs 1 vs 2 vs 4: 40.6/28.4/28.8 s, 0 invalid, identical trees and reports modulo path/timing) and a synthetic equivalence regression that counts cache writes. An early 4-job full-game run OOM'd because each worker rebuilt the ~2.75 GB target-archive index; fixed by fork inheritance. Recorded in `docs/open-issues-research.md`, `docs/status-handoff.md`, `CHANGES.md`, `FEATURES.md`, `CAPABILITIES.md` and `SUMMARY.md`.
- 2026-11-28: created `INDEX.md`, `SUMMARY.md`, `SOURCES.md` and topic docs from
  verified project findings. Condensed `AGENTS.md` from ~33 KiB to ~5.5 KiB,
  moving detailed corpus notes, licensing caveats and `../rfactortools` facts
  into `SOURCES.md`.
- 2026-11-28: refreshed SUMMARY with RaceGMT tree conversion, ANI audits, Wine/Proton limits and the 32-bit-loader to-do; topic docs stay authoritative.
- 2026-11-28: reviewed new `../tiw-agent-linux-folder/linux/` reference (external working GTR2/VR stack; native d3dx9 requirement, GE-Proton prefix builder). Documented in `SOURCES.md`, `docs/corpus-reference.md`, `docs/wine-runtime-guide.md`, `topics/runtime-wine.md` and `SUMMARY.md` with explicit "not reproduced locally" caveat; no third-party files copied.
- 2026-11-28: HAT midpoint caches shown **not** to be record-table subdivision vertices (nearest record ~0.66 m; 3-8% matching), and local quadratic surface fits do not beat endpoint averages. Consolidated in `docs/open-issues-research.md`, `docs/negative-results-index.md`, `docs/format-findings.md` and `topics/hat.md`; `generate_hat_skeleton()` now generates midpoint fields.
- 2026-11-28: bounded six-item whole-game batch (3 tracks, 3 cars) converted 6/6 with 0 failures; 4,348 meshes, 1,501 textures, 1,215 materials, 175 RaceGMT meshes, 0 physics warnings. Cluster analysis: 41/50 car unresolved mesh refs were commented-out CAS lines (converter defect, fixed) and 8 were `<n>` style tokens (now handled); remaining F3000 `DRIVER_HELMET_FPVISOR.gmt` is genuinely ambiguous in the source corpus. Track refs `stlit.tga`/`ptlit.tga` were called absent from both corpora — **corrected 2026-11-29**: they are active material/stage references shipped as `STLIT.DDS`/`PTLIT.DDS` in `Locations/shared` (Race07) and `Locations/shared/Misc.GTR` (GTR2); the exact-name lookup was the bug. They remain active references, not unused stages.
- 2026-11-28: second eight-item batch (4 tracks, 4 cars) converted 7/8; diagnosed two systemic defects: nested `.inccar` includes (9 files in 3 teams) and style-token meshes for variant cars with no local meshes (e.g. `Zonda_ R_GT`), both fixed. Physics checker now honours `.hdc` gear-setting indices (44/44 cars have in-range, strictly descending selections); Lada has no `.tyr` and correctly warns.
- 2026-11-28: full deep-dive of `../tiw-agent-linux-folder/linux/` (16 Markdown notes plus scripts, patches and configs). Added `topics/external-linux-runtime-notes.md` with a per-file inventory, the few runtime-protocol findings (DI8 FFB effect shape, CCGEP arguments, shared `specialfx.tec`/`LENS_FLARE_SUN.dds`/wiper assets, telemetry shared memory, cubic volume mapping), reusable techniques, and the explicit negative that it contains **no** GTR2.exe static RE or file-format semantics. Indexed in `INDEX.md`, `SOURCES.md`, `docs/corpus-reference.md`, `docs/wine-runtime-guide.md`, `docs/negative-results-index.md` and `topics/runtime-wine.md`; no third-party files copied.
- 2026-11-28: final single-version refresh of all 24 converted items (23 converted, 1 skipped, 0 invalid/errors, 0 physics warnings) cleared every car-mesh dependency; the 24 remaining unresolved refs are all genuinely absent/ambiguous shared track textures. Coverage: 10,772 meshes, 4,935 textures, 1,403 materials, 175 RaceGMT, 14 animations, 476 resolved dependencies.
- 2026-11-28: recorded a to-do for bounded parallelization of the whole-game driver (`--jobs`, process pool, parent-owned manifest/cache) in `docs/open-issues-research.md`, with acceptance criteria and a disk-resource guard; deferred until the current 24-item refresh finishes.
- 2026-11-28: third eight-item batch (2 tracks, 6 cars) converted 6/6; variant WTCC cars revealed that `.cas` SearchPath declarations and `.hdc` TireBrand names were being ignored. Both are now resolved, recovering 83/73 shared meshes and clearing all CAS unresolved refs for Chevrolet Lacetti/SEAT Leon 2008. A fourth four-item batch added BMW 320si/Honda Accord 2008 and two tracks; joined `<VEHDIR>` search tokens recovered 75 more meshes. Whole-game coverage now 24 diverse items, all structurally valid with 0 unresolved refs after fixes. `conversion_status.py --whole-game DIR` exposes manifest coverage by dimension.
