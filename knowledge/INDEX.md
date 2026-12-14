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
| HAT track data | gMb container, recursive node grammar, leaf triangulation, height transfer, independent generation | Track caches, terrain height, collision | [topics/hat.md](topics/hat.md) |
| GMT vertex `f0` | per-mesh marker, halfword pair, mod-256, material family | rF1/GTR2 mesh conversion, preserving markers | [topics/gmt-f0.md](topics/gmt-f0.md) |
| rF1 → GTR2 conversion | SCN→TRK, AIW rules, TDF vars, whole-tree, commonmaps, templates | Converting rFactor tracks | [topics/conversion-rf1.md](topics/conversion-rf1.md) |
| rF1 whole-game driver | `rf1_whole_game.py`, manifest/resume, 16 locations, validation | Converting all vanilla rFactor locations | `rf1_whole_game.py`, `CAPABILITIES.md` |
| GTL whole-game driver | `gtl_whole_game.py`, manifest/resume, 11 locations, template adaptation | Converting all GT Legends locations | `gtl_whole_game.py`, `CAPABILITIES.md` |
| Whole-game driver pattern | manifest/resume, fingerprints, template keys, validation, adding a game | Extending whole-game conversion to another source game | [docs/whole-game-drivers.md](../docs/whole-game-drivers.md) |
| External ac2gtr2 converter | AC/rF1/SCE → GTR2, GMT v2.10 shaders, `specialfx.tec` prefixes, install verifier | Material/shader adaptation, validator ideas, GPLv3 reference | [topics/ac2gtr2.md](topics/ac2gtr2.md) |
| Vehicle physics conversion | `.hdv` → `.hdc`, shared keys, ANI bindings | Converting car configs/animations | [topics/vehicles.md](topics/vehicles.md) |
| Runtime under Wine | VIDEOMODE crash, Xvfb, mfc100, D3DX, DXVK, Vulkan (working: GTX 1060 device created), dedicated server, UI automation, GTR2Config save/cancel/WM_COMMAND, null+0x36E/check_object_access, GdiSharedHandleTable, create_device_manager | Any runtime validation or game-acceptance work | [topics/runtime-wine.md](topics/runtime-wine.md), [docs/runtime-fault-debugging.md](../docs/runtime-fault-debugging.md) |
| gog2portable runtime reference | UMU-Proton, steamrt4, DXVK, Xvfb readiness, frame capture, NVIDIA 32-bit ICD, pitfalls | Reusing proven wine/proton/dxvk/xvfb patterns from agentshare/gog2portable | [topics/gog2portable-runtime-reference.md](topics/gog2portable-runtime-reference.md) |
| gtr2.1 runtime reference | GE-Proton11-15, umu 1.4.0, steamrt4, DXVK v3.2 d3d9.dll, Xvfb :99, timeouts, B2B world | Comparing proven GTR2 Wine/Proton runtime setup from agentshare-gtr2.1 (read-only reference repo) | [topics/gtr2.1-runtime-reference.md](topics/gtr2.1-runtime-reference.md) |
| External Linux rig notes | `tiw-agent-linux-folder`, GE-Proton prefix builder, CCGEP args, DI8 FFB protocol, shared `specialfx.tec` | Reusing external runtime observations; checking for game RE content | [topics/external-linux-runtime-notes.md](topics/external-linux-runtime-notes.md) |
| $AGENTSHARE inventory | ccgep_sample_scripts, gtr2-agent-tools, gtr2-memory-operations-tool-wpf, simwiki-files, gtr2-agent-conv | Finding external reference tools/docs/memory maps before new RE | [topics/agentshare-inventory.md](topics/agentshare-inventory.md) |
| CUBE MTS 4.20 | skinned meshes, bone data, ANM, external resources | Converting early ISI meshes | [topics/mts.md](topics/mts.md) |
| Replay / GTTF channels | VCR frames, `small_b`, telemetry hypotheses | Replay decoding | [topics/replay.md](topics/replay.md) |
| Negative results | rejected hypotheses, permutation tests, dead ends | Before designing any new experiment | [topics/negative-results.md](topics/negative-results.md) |
| Resource limits | ulimit -u, nproc 500/1000, nice, ionice, --jobs caps, winedbg/conhost storm, AeDebug | Bounding any long or parallel run; debugging process explosions | [docs/resource-limits.md](../docs/resource-limits.md) |
| Conversion maturity matrix | per-simulator levels 0-6, tracks vs cars, corpus denominators, coverage | Deciding what to work on next; reporting coverage | [docs/conversion-matrix.md](../docs/conversion-matrix.md) |
| Track packaging | `track_to_gtr2.py`, `raceroom_track_to_gtr2.py`, `track_package_report.py`, content-dir sharing, MAS→GTR2, TRK from SCN or synthesized | Assembling whole track packages from any isiMotor title | `track_to_gtr2.py`, `raceroom_track_to_gtr2.py` |
| Simulator inventory | project scope, 35 simulators, isiMotor lineage list, declared target set | Knowing the full project scope; reconciling against corpora | [topics/simulator-inventory.md](topics/simulator-inventory.md) |
| Workstream status snapshot | historical AGENTS status, 2026-12-12 snapshot | What AGENTS.md used to say; live status is docs/current-mission.md | [topics/workstream-status.md](topics/workstream-status.md) |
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
- "What is left to convert / how complete is each sim?" → `docs/conversion-matrix.md`, `docs/current-mission.md` §12
- "How do I bound a long or parallel run?" → `docs/resource-limits.md`
- "Has this hypothesis already failed?" → `negative-results.md`
- "What does the dashboard actually claim?" → `conversion_status.py`, `SUMMARY.md`
- "How do I reproduce runtime validation?" → `docs/wine-runtime-guide.md`, `runtime-wine.md`
- "How do I run tests safely?" → `testing-tooling.md`, `docs/testing-protocol.md`
- "Where did we leave off?" → `docs/status-handoff.md` (plan vs results, what worked/failed, blockers, open items, brainstormed task ideas, scratch paths)
- "What research task next?" → `docs/open-issues-research.md` (final section: research backlog / candidate next tasks)

## Maintenance

Update the affected topic doc, `SUMMARY.md`, `SOURCES.md`, and `CHANGELOG.md`
whenever a verified finding, capability, or limitation changes. Keep this index
short; put detail in `topics/`. See `AGENTS.md` for authoritative rules.
