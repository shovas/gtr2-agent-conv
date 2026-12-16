# Knowledge index

Master discovery index. Start here for any substantive task: find relevant
topics by subject, synonym, or use case, read the linked topic doc, then the
original source listed in `SOURCES.md` for authoritative detail.

## Topics

| Topic | Keywords / aliases | Use for | Details |
|---|---|---|---|
| RaceGMT mesh format | `RaceGMT\0`, 36-byte triangle records, `0x20004051`, `0x2000403d`, column 4 | Decoding/converting Race07 DLC meshes | [topics/racegmt.md](topics/racegmt.md) |
| Race07 track pipeline | `race07_to_gtr2.py`, JCA configs/textures, TRK SearchPaths, `.gtr` archive, `validate_output()` | Converting whole Race07 location trees | `race07_to_gtr2.py`, `docs/format-findings.md` |
| Race07 track acceptance | `FLAG_TOT`, `0x200C8`, multi-MAS, `FootController`, `Bip01`, skyboxi shadow, BRNO_COLLISION, uppercase counter names | Client load/drive evidence for converted tracks (Brno/Curitiba), resolver gaps, sky/wedge/race findings | [topics/race07-track-acceptance.md](topics/race07-track-acceptance.md) |
| Race07 whole-game driver | `race07_whole_game.py`, `corpus_assets.AssetIndex`, manifest/resume, hash cache | Converting all locations and cars; resolving shared assets by content | `race07_whole_game.py`, `corpus_assets.py` |
| HAT track data | gMb container, recursive node grammar, leaf triangulation, height transfer, independent generation, mesh-vs-AIW validation, `terrain_sampler_aiw_error` | Track caches, terrain height, collision | [topics/hat.md](topics/hat.md), archive `hat_mesh_aiw_validation_20261216.json` |
| GMT vertex `f0` | per-mesh marker, halfword pair, mod-256, material family | rF1/GTR2 mesh conversion, preserving markers | [topics/gmt-f0.md](topics/gmt-f0.md) |
| rF1 → GTR2 conversion | SCN→TRK, AIW rules, TDF vars, whole-tree, commonmaps, templates | Converting rFactor tracks | [topics/conversion-rf1.md](topics/conversion-rf1.md) |
| rF1 whole-game driver | `rf1_whole_game.py`, manifest/resume, 16 locations, validation | Converting all vanilla rFactor locations | `rf1_whole_game.py`, `CAPABILITIES.md` |
| GTL whole-game driver | `gtl_whole_game.py`, manifest/resume, 11 locations, template adaptation | Converting all GT Legends locations | `gtl_whole_game.py`, `CAPABILITIES.md` |
| Whole-game driver pattern | manifest/resume, fingerprints, template keys, validation, adding a game | Extending whole-game conversion to another source game | [docs/whole-game-drivers.md](../docs/whole-game-drivers.md) |
| External ac2gtr2 converter | AC/rF1/SCE → GTR2, GMT v2.10 shaders, `specialfx.tec` prefixes, install verifier | Material/shader adaptation, validator ideas, GPLv3 reference | [topics/ac2gtr2.md](topics/ac2gtr2.md) |
| Vehicle physics conversion | `.hdv` → `.hdc`, shared keys, ANI bindings, F1 2000 `.VEH` legacy adapter (`f12000_car_to_gtr2.py`) | Converting car configs/animations | [topics/vehicles.md](topics/vehicles.md) |
| Sports Car GT car conversion | `scgt_car_to_gtr2.py`, `.VEH` sections, CDB VRL→GMT, stock-template mapping/provenance | Converting SCGT `.VEH`/CDB car packages | `scgt_car_to_gtr2.py`, `scgt_vehicle.py`, archive `scgt_g01bmwa_car_20261216.json`, `scgt_all_vehicles_physics_20261216.json`, `scgt_vehicle_physics_mappings_20261216.json` |
| Sports Car GT Scene.mas configs | `scgt_scene.py`, `scgt_track_to_gtr2.py`, `scgt_aiw_mapping.py`, CUBEASF `.scn`, old AIW slots/waypoints, `.prt`, GDB/TRK conversion, old-schema AIW mapping blockers | Parsing/converting/classifying archive-only SCGT track configs | `scgt_scene.py`, `scgt_track_to_gtr2.py`, `scgt_aiw_mapping.py`, archive `scgt_scene_mas_probe_20261216.json`, `scgt_track_conversion_20261216.json`, `scgt_track_all_layouts_20261216.json`, `scgt_aiw_mapping_20261216.json`, `scgt_aiw_expanded_target_evidence_20261216.json` |
| F1C/NT2004 RAR config archives | `config_archive.py`, `vehicle_batch.py`, `rar_track_to_gtr2.py`, `track_to_gtr2.py`, `main.dmp` RAR4, F1C/NT2004 `.veh/.hdv/.ini/.gen/.tbc` + track SCN/AIW/GDB/CAM/CIN overlays | Full F1C 44/44 roots/88 cars and NT2004 68/68 roots/68 cars batches; full F1C 67/67 and NT2004 37/37 track-overlay layout batches | `config_archive.py`, `vehicle_batch.py`, `rar_track_to_gtr2.py`, archive `f1c_all_vehicles_20261216.json`, `nt2004_all_vehicles_20261216.json`, `f1c_track_config_overlay_20261216.json`, `nt2004_track_config_overlay_20261216.json`, `material_warning_triage_f1c_nt2004_20261216.json`, `harness_f1c_sepang_20261216.json`, `harness_nt2004_pocono_20261216.json`, `track_audit_harness_f1c_nt2004_20261216.json`, `install_tree_multititle_f1c_nt2004_20261216.json` |
| Physics compatibility matrix | source vs GTR2 key/range envelopes, `physics_compat_report.py --markdown`, gMb/JCA decrypt | Checking physics ranges/units before rescaling | [physics-compatibility.md](../docs/physics-compatibility.md) |
| Runtime under Wine | VIDEOMODE crash, Xvfb, mfc100, D3DX, DXVK, Vulkan (working: GTX 1060 device created), dedicated server, UI automation, GTR2Config save/cancel/WM_COMMAND, null+0x36E/check_object_access, GdiSharedHandleTable, create_device_manager, standalone WoW64 11.22 | Any runtime validation or game-acceptance work | [topics/runtime-wine.md](topics/runtime-wine.md), [docs/runtime-fault-debugging.md](../docs/runtime-fault-debugging.md), [docs/wine-runtime-bootstrap.md](../docs/wine-runtime-bootstrap.md) |
| Windows-dependency classification | category A-E, Wine-viable N17/N18, native-Windows reference, Wine vs native acceptance, standalone runtime probes | Deciding whether a runtime task actually requires Windows; scoping runtime blockers precisely | [docs/windows-dependency-classification.md](../docs/windows-dependency-classification.md), `wine_runtime_probe.py`, `tools/wine_probes/wine_probe.cpp` |
| gog2portable runtime reference | UMU-Proton, steamrt4, DXVK, Xvfb readiness, frame capture, NVIDIA 32-bit ICD, pitfalls | Reusing proven wine/proton/dxvk/xvfb patterns from agentshare/gog2portable | [topics/gog2portable-runtime-reference.md](topics/gog2portable-runtime-reference.md) |
| gtr2.1 runtime reference | GE-Proton11-15, umu 1.4.0, steamrt4, DXVK v3.2 d3d9.dll, Xvfb :99, timeouts, B2B world | Comparing proven GTR2 Wine/Proton runtime setup from agentshare-gtr2.1 (read-only reference repo) | [topics/gtr2.1-runtime-reference.md](topics/gtr2.1-runtime-reference.md) |
| External Linux rig notes | `tiw-agent-linux-folder`, GE-Proton prefix builder, CCGEP args, DI8 FFB protocol, shared `specialfx.tec` | Reusing external runtime observations; checking for game RE content | [topics/external-linux-runtime-notes.md](topics/external-linux-runtime-notes.md) |
| $AGENTSHARE inventory | ccgep_sample_scripts, gtr2-agent-tools, gtr2-memory-operations-tool-wpf, simwiki-files, gtr2-agent-conv | Finding external reference tools/docs/memory maps before new RE | [topics/agentshare-inventory.md](topics/agentshare-inventory.md) |
| CUBE MTS 4.20 | skinned meshes, bone data, ANM, external resources, prefixed 4.01 embedded `CUBE_MTS` marker header selection | Converting early ISI meshes; F1 2001 `TYRES09/TRESHD11/PPL122.MTS` recovery | [topics/mts.md](topics/mts.md), archive `f12001_prefixed_mts_20261216.json` |
| Replay / GTTF channels | VCR frames, `small_b`, telemetry hypotheses | Replay decoding | [topics/replay.md](topics/replay.md) |
| Negative results | rejected hypotheses, permutation tests, dead ends | Before designing any new experiment | [topics/negative-results.md](topics/negative-results.md), [docs/negative-results-index.md](../docs/negative-results-index.md) |
| Resource limits | ulimit -u, nproc 500/1000, nice, ionice, --jobs caps, winedbg/conhost storm, AeDebug | Bounding any long or parallel run; debugging process explosions | [docs/resource-limits.md](../docs/resource-limits.md) |
| Conversion maturity matrix | per-simulator levels 0-6, tracks vs cars, corpus denominators, coverage | Deciding what to work on next; reporting coverage | [docs/conversion-matrix.md](../docs/conversion-matrix.md) |
| Track packaging | `track_to_gtr2.py`, `raceroom_track_to_gtr2.py`, `track_package_report.py`, `track_audit_harness.py`, content-dir sharing, MAS→GTR2, TRK from SCN or synthesized, fresh audit/delta reports | Assembling/auditing whole track packages from any isiMotor title | `track_to_gtr2.py`, `raceroom_track_to_gtr2.py`, `track_audit_harness.py`, archive `track_audit_harness_remaining_20261216.json`, `toprace_tc2000_baires_jet_20261216.json` (unaligned old-layout Baires `JET.GMT` fix), `failed_track_archive_reaudit_20261216.json` (AMS/SCE/Copa old failed track archive re-audit + representative package regeneration), `ams_failed_layouts_resolved_20261216.json` (all 36 AMS old-failed layouts regenerated, 46/46 failed archives resolved), `sce_failed_layouts_resolved_20261216.json` (all 24 SCE old-failed layouts regenerated, 26/26 failed archive entries resolved), `resolved_packages_material_fidelity_20261216.json` (full material inventory/warning scan over 79 regenerated AMS/SCE/Copa/F1 2001 packages) |
| Simulator inventory | project scope, 35 simulators, isiMotor lineage list, declared target set | Knowing the full project scope; reconciling against corpora | [topics/simulator-inventory.md](topics/simulator-inventory.md) |
| Simulator coverage reconciliation | per-simulator local corpus mapping, aliases, denominators, missing-corpus intake checklist (ARCA, Turismo Carretera, STC 2012, Formula Truck, rFactor 2) | Checking declared-vs-present scope and intake prerequisites | [simulator-coverage.md](../docs/simulator-coverage.md) |
| Workstream status snapshot | historical AGENTS status, 2026-12-12 snapshot | What AGENTS.md used to say; live status is docs/current-mission.md | [topics/workstream-status.md](topics/workstream-status.md) |
| Pause handoff 2026-12-15 | paused session, stop point, TMPDIR migration, `/tmp` runtime/scratch state, tests, commits ahead, next moves | Resuming after the TMPDIR migration session (earlier 15:25 pause snapshot preserved in appendix) | [handoff-20261215.md](../docs/handoff-20261215.md) |
| Formats & containers | `gmt-format.md`, `binary-formats.md`, `file-formats.md` | GMT layout deep dive, binary format inventory, early GTL->GTR2 map | [gmt-format.md](../docs/gmt-format.md), [binary-formats.md](../docs/binary-formats.md), [file-formats.md](../docs/file-formats.md) |
| GTR1 GMOTOR_GMT_1.00 geometry | `gmt_semantic.read_gtr1_gmotor`, `gtr1_to_gmt`, 48-byte vertex records, white-color runs, triangle list/strip, Barcelona HOUSERED/TOWERCONTROL, Spa TRACK | Decoding/converting GTR1 GMOTOR geometry containers and 36,128/36,128 GTR1 track coverage | `gmt_semantic.py`, `gtr1_to_gmt.py`, archive `gtr1_gmotor_geometry_20261216.json` |
| Runtime setup & acceptance | `gtr2-runtime-setup.md`, `runtime-validation.md`, `runtime-acceptance-harness.md`, `runtime-acceptance-plan.md`, `session-recovery-handoff.md` | Reproducing the working Wine/Proton/DXVK sandbox, runtime evidence log, acceptance DoD/harness, session recovery | [gtr2-runtime-setup.md](../docs/gtr2-runtime-setup.md), [runtime-validation.md](../docs/runtime-validation.md), [runtime-acceptance-harness.md](../docs/runtime-acceptance-harness.md), [runtime-acceptance-plan.md](../docs/runtime-acceptance-plan.md), [session-recovery-handoff.md](../docs/session-recovery-handoff.md) |
| RE playbook & research refs | `reverse-engineering-playbook.md`, `phs-research.md`, `prior-art-review-decomp-recomp.md`, `reuse-rfactortools.md` | Techniques behind verified decoders, PHS resolution, prior-art review, rF1 tooling reuse | [reverse-engineering-playbook.md](../docs/reverse-engineering-playbook.md), [phs-research.md](../docs/phs-research.md), [prior-art-review-decomp-recomp.md](../docs/prior-art-review-decomp-recomp.md), [reuse-rfactortools.md](../docs/reuse-rfactortools.md) |
| Corpus & planning docs | `corpus-reference.md`, `sim-inventory.md`, `full-conversion-plan.md`, `task-plan.md` | Per-folder corpus index, simulator inventory, per-sim checklist, prioritised task plan | [corpus-reference.md](../docs/corpus-reference.md), [sim-inventory.md](../docs/sim-inventory.md), [full-conversion-plan.md](../docs/full-conversion-plan.md), [task-plan.md](../docs/task-plan.md) |
| Race07 resolution audits | `race07-missing-ref-audit.md`, `race07-ambiguous-ref-disambiguation-audit.md`, `race07-ambiguous-ref-nonlocal-uniqueness-audit.md`, `race07-unresolved-ref-resolution-pass.md` | Classifying unresolved texture refs | [missing-ref](../docs/race07-missing-ref-audit.md), [disambiguation](../docs/race07-ambiguous-ref-disambiguation-audit.md), [nonlocal](../docs/race07-ambiguous-ref-nonlocal-uniqueness-audit.md), [resolution-pass](../docs/race07-unresolved-ref-resolution-pass.md) |
| Race07 unresolved material context | `race07_unresolved_context.py`, `unresolved_ref_contexts`, `unresolved_ref_context_summary`, shader/stage/material context, whole-GameData source classification | Material-aware unresolved-texture triage/evidence | `race07_unresolved_context.py`, `race07_to_gtr2.py`, archive `race07_unresolved_material_context_20261215.json` |
| GSC shader audit | `gsc-shader-family-compat-audit.md` | Shader-family compatibility for GSC content | [gsc-shader-family-compat-audit.md](../docs/gsc-shader-family-compat-audit.md) |
| Ops: tmpdir & tools | `tmpdir-policy.md`, `tmpdir-migration-20261215.md`, `tmpdir-cleanup-20261207.md`, `tmp-cleanup-20261214.md`, `archive-reorganization-20261215.md`, `next-plan.md`, `tools-reference.md`, `tmp-cleanup-archive.md`, gtr2-project-archive, keep folder, RESTORED_RUNTIME, recovery, next steps, TMPDIR migration, ENOSPC, shared /tmp | Scratch policy/staging, 2026-12-15 TMPDIR→/tmp migration retrospective/runbook/commands/pitfalls/follow-ups, cleanup retrospective, archive reorganization/mapping, historical next-plan redirect (live plan in `docs/current-mission.md` §13), what was kept/deleted and how to reconstruct or verify it, archive layout/finding guide, tool inventory | [tmpdir-policy.md](../docs/tmpdir-policy.md), [tmpdir-migration-20261215.md](../docs/tmpdir-migration-20261215.md), [tmpdir-cleanup-20261207.md](../docs/tmpdir-cleanup-20261207.md), [tmp-cleanup-20261214.md](../docs/tmp-cleanup-20261214.md), [archive-reorganization-20261215.md](../docs/archive-reorganization-20261215.md), [next-plan.md](../docs/next-plan.md), [tmp-cleanup-archive.md](topics/tmp-cleanup-archive.md), [tools-reference.md](../docs/tools-reference.md) |
| Agent discipline | `AGENT_EXECUTION_DISCIPLINE.md` | Metacognition, strategic awareness, execution discipline | [AGENT_EXECUTION_DISCIPLINE.md](../docs/AGENT_EXECUTION_DISCIPLINE.md) |
| Agent wisdom | `WISDOM.md`, principles, preferences, best practices, aspirations, agent-level guidance | Durable agent behavior, judgment, and working style | [WISDOM.md](../WISDOM.md) |
| Root guides | `README.md`, `FEATURES.md`, `CHANGES.md`, `DEPENDENCIES.md` | Entry point, user guide, changelog, dependencies | [README.md](../README.md), [FEATURES.md](../FEATURES.md), [CHANGES.md](../CHANGES.md), [DEPENDENCIES.md](../DEPENDENCIES.md) |
| Testing & tooling | tier policy, run_tests.py, validators, corpus index | Running tests, adding regressions | [topics/testing-tooling.md](topics/testing-tooling.md) |
| Open-rFactor reference | rF1 recreation, GMT/MAS/vehgen, .hdv parsing, suspension formulas, creation refusals, telemetry plugin offsets | Format/physics/layout questions answered from rF1 evidence; converter checklist | [topics/open-rfactor.md](topics/open-rfactor.md), [../docs/open-rfactor-review.md](../docs/open-rfactor-review.md) |
| Prior-art review: decomp/recomp/RE corpus | `decomp-recomp`, `prior-art`, `recompilation`, `MSVC`, `RTTI`, `oracle`, `static recomp`, `vtable` | Applying accumulated community expertise from `<decomp-recomp-root>` to our GTR2/isiMotor RE + conversion work | [topics/prior-art-decomp-recomp.md](topics/prior-art-decomp-recomp.md) |

## Cross-cutting concepts

- **Structural validity ≠ semantic validity ≠ in-game acceptance.** The dashboard
  reports `Partial runtime acceptance only`; never upgrade a claim beyond evidence.
- **Correlation ≠ decoder.** Multiple r≈1 signals were collinearity or shared
  ancestry; see `negative-results.md`.
- **Producer/consumer tracing beats statistics** — it resolved the `VIDEOMODE`
  crash and the HAT grammar.
- **Corpus integrity is strict.** Never write into `../` game installs; use
  `runtime_sandbox.py` for overlays.

## Quick navigation by question

- "Can this format be converted?" → `conversion-rf1.md`, `racegmt.md`, `hat.md`, `mts.md`
- "Why does the client crash/not start a session?" → `runtime-wine.md` + `docs/runtime-fault-debugging.md` (null+0x36E chain)
- "What is left to convert / how complete is each sim?" → `docs/conversion-matrix.md`, `docs/simulator-coverage.md`, `docs/current-mission.md` §2/§12/§13
- "How do I bound a long or parallel run?" → `docs/resource-limits.md`
- "How do I reproduce the runtime sandbox?" → `docs/gtr2-runtime-setup.md`
- "What should I work on next / how do we resume after cleanup?" → `docs/current-mission.md` §13 (comprehensive N1–N34 plan; §13.4.1 remaining N1–N23 work, §13.4.2 N24–N34 cards, §13.4.3 sprint order), §10 queue, §12 records (historical `docs/next-plan.md` redirects there)
- "What happened to scratch / was a deleted file kept, and how do I rebuild it?" → `tmp-cleanup-archive.md`, `docs/tmp-cleanup-20261214.md`, `docs/tmpdir-policy.md`
- "How did the 2026-12-15 TMPDIR→/tmp migration work / what changed outside git / what remains?" → `tmpdir-migration-20261215.md`, `tmpdir-policy.md`
- "Where did the cleanup keep folders go / how is `../gtr2-project-archive` organized?" → `tmp-cleanup-archive.md`, `docs/archive-reorganization-20261215.md`, `../gtr2-project-archive/README.md`
- "How should I approach a hard problem strategically?" → `docs/AGENT_EXECUTION_DISCIPLINE.md`
- "What principles guide agent behavior, judgment, and work style?" → `WISDOM.md`, `docs/AGENT_EXECUTION_DISCIPLINE.md`
- "Has this hypothesis already failed?" → `negative-results.md`
- "What does the dashboard actually claim?" → `conversion_status.py`, `SUMMARY.md`
- "How do I reproduce runtime validation?" → `docs/wine-runtime-guide.md`, `runtime-wine.md`, `docs/wine-runtime-bootstrap.md`
- "Does this runtime task really need native Windows?" → `docs/windows-dependency-classification.md`, `wine_runtime_probe.py`
- "How do I run tests safely?" → `testing-tooling.md`, `docs/testing-protocol.md`
- "Where did we leave off?" → `docs/handoff-20261215.md` (current handoff: TMPDIR `/tmp` migration state, stop point, test state, commits ahead, next moves; earlier 15:25 pause snapshot in appendix); older history in `docs/status-handoff.md`
- "What research task next?" → `docs/open-issues-research.md` (final section: research backlog / candidate next tasks)

## Maintenance

Update the affected topic doc, `SUMMARY.md`, `SOURCES.md`, and `CHANGELOG.md`
whenever a verified finding, capability, or limitation changes. Keep this index
short (≤16 KiB is a soft guideline — warn only, never drop detail to hit it);
put detail in `topics/`. See `AGENTS.md` for authoritative rules.
