# Full Conversion Tooling Plan — ISIMotor Lineage -> GTR2

Planning baseline: 2026-12-03. This plan is evidence-first and tracks verified reality. "Full conversion tooling" means repeatable, validated, documented offline conversion plus runtime-acceptance evidence on a capable host. No in-game acceptance is claimed until runtime evidence exists.

## Cross-cutting prerequisites (all sims)

- [x] **Runtime acceptance harness (blocking gate) — protocol defined**: `docs/runtime-acceptance-harness.md`. Capable Vulkan-capable Wine/DXVK+native-d3dx9 or native Windows host still required for actual runtime evidence; current env is blocked.
- [x] **Definition of Done (DoD) — defined**: see `docs/runtime-acceptance-harness.md` per-sim DoD checklist and failure taxonomy. Runtime smoke evidence remains blocked in this env.
- [ ] **Common validators/gates**: `validate_conversion.py`, `validate_materials.py`, `validate_runtime_safety.py`, `conversion_status.py`; add sim-specific checks only with evidence.
- [ ] **Artifact policy**: outputs to TMPDIR/explicit target dirs; no game data in repo; reproducible manifests/reports; `pre_push_check.py` + quick tests green before commits.
- [ ] **Global blockers to track**: HAT semantics/split criterion, replay `small_b` identity, RaceGMT column 4, GSC opaque GMT/SCE key material, safe unresolved-ref auto-resolution (`docs/status-handoff.md`, `docs/open-issues-research.md`).

## Recommended execution order

1. Cross-cutting runtime harness + DoD (unblocks acceptance claims).
2. rFactor 1 / gMotor1 + GT Legends (most mature, highest reuse).
3. Race 07 family (good tooling base, known format gaps).
4. GSC family (crypto/opaque blockers; evidence-backed slices only).
5. GTR1 / BMW M3 / other ISIMotor offshoots (reuse-first after core pipelines stable).

## 1. rFactor 1 / gMotor1 -> GTR2

**Current state:** `rf1_to_gtr2.py`, `rf1_whole_game.py`, `text_convert.py`, MAS/SCN/AIW/GDB/TRK/GMT/physics bridging; bounded whole-game runs and validation exist.

- [~] Inventory RF1 variants/mod layouts (Locations/Vehicles/Teams, encryption, custom shaders); produce compatibility matrix. **Started:** `docs/sim-inventory.md` has verified dry-run observations (2026-12-03).
- [ ] Tracks/locations: harden `rf1_whole_game.py` for layout variants; complete SCN->TRK, AIW/GDB/TDF normalization, sky/weather/fog/light mapping, HAT/vis handling; evidence-backed unresolved-ref handling; validate tree/material/AIW/track bounds and runtime load on capable host.
- [ ] Vehicles: audit/complete GEN/VEH/HDC/HDV/TBC/TGM/PM/INI/CAS/skins/sounds; map physics with documented fidelity limits (no silent guesswork); GMT/material/shader/cockpit/wheels/LOD/damage; package into GTR2 GameData/Vehicles/Teams/classes.
- [ ] Audio/media/UI: sounds, UI/icons/menu entries, talent/RCD where applicable.
- [ ] Whole-game batch: resumable manifest, per-item status, dry-run, bounded parallelism, failure taxonomy; regression corpus from small representative samples.
- [ ] **DoD:** selected RF1 sample set offline-clean; at least one track and one car load/run in GTR2 on capable host with evidence.

## 2. GT Legends -> GTR2

**Current state:** `gtl_to_gtr2.py`, `gtl_whole_game.py`; close to GTR2-era formats.

- [~] Inventory GTL-specific deltas vs GTR2 (classes, HDC/physics, sounds, shaders, trackside objects). **Started:** GTLSteam dry-run 11 items/0 errors verified (2026-12-03); delta audit pending.
- [ ] Tracks: validate whole-location conversion across all GTL locations; fix edge cases; HAT/AIW/TRK/GDB parity checks; evidence-based material/shader translation.
- [ ] Vehicles: VEH/HDC/skins/talent/sounds/classes; physics mapping with documented approximations; GMT/cockpit/gauges/wheels/damage/LOD checks.
- [ ] Packaging/batch: resumable whole-game driver, manifests, validation reports, class/category mapping.
- [ ] **DoD:** GTL sample track+car load in GTR2 on capable host; offline batch report clean or with classified known limitations.

## 3. Race 07 / GTR Evo / STCC / WTCC / RaceRoom family -> GTR2

**Current state:** `race07_to_gtr2.py`, `race07_whole_game.py`, `race07_vehicle_to_gtr2.py`, RaceGMT/MTS work, texture/media tooling.

- [ ] Inventory variant matrix (Race07Complete, GTR Evo, STCC, WTCC, RaceRoom): encryption, PSSG/MTS/RaceGMT variants, audio, classes.
- [ ] Tracks: harden all track layouts; evidence-backed unresolved refs; RaceGMT/MTS/GMT bridge coverage; document unsupported geometry/material cases; AIW/TRK/GDB/weather/lighting/HAT handling.
- [ ] Vehicles: body/cockpit/wheels/LODs/damage, skins/templates, teams/classes; physics mapping with fidelity limits; sounds/UI assets.
- [ ] Known blockers: RaceGMT column 4 / unknown fields only with discriminating evidence; FXM/animation binding runtime validation where needed.
- [ ] Batch/reporting: resumable whole-game conversion, per-item manifests, failure categories.
- [ ] **DoD:** representative Race07-family track+car offline-validated and runtime smoke-tested on capable host.

## 4. GSC / Stock Car Extreme / Copa Petrobras de Marcas / Automobilista family -> GTR2

**Current state:** GSC GMT decode/re-encrypt paths, JCA/ISI crypto tools, some corpus measurements; encrypted/opaque content is a major blocker.

- [ ] Inventory per-title crypto/keys/container variants (JCA, ISI GM, SCE/GSC opaque GMTs).
- [ ] Crypto/material access: complete supported decrypt/encrypt/repack paths with tests; explicitly mark unsupported/unknown keys; never ship or guess key material.
- [ ] Tracks: SCN/TRK/AIW/GDB/GMT/MAS/textures; GSC-specific shaders/material naming and sky/weather conventions.
- [ ] Vehicles: encrypted configs, physics, sounds, skins; GMT/material/cockpit/wheel/damage handling.
- [ ] Validation: offline structural validation + differential checks on decrypted/decoded assets.
- [ ] **DoD:** at least one supported GSC-family title has representative track+car offline-validated; runtime smoke test on capable host where assets are legally/technically accessible.

## 5. GTR1 / Power & Glory / BMW M3 Challenge / other ISIMotor offshoots -> GTR2

**Current state:** `gtr1_to_gmt.py` and format analysis exist; other offshoots need explicit inventory. Reuse-first.

- [ ] Inventory supported variants and file layout/encryption deltas vs RF1/GTL/GTR2.
- [ ] Tracks: MAS/GTR/GMT/SCN/TRK/AIW/GDB conversion; older GMT/texture/shader quirks -> GTR2-compatible outputs.
- [ ] Vehicles: older HDV/TBC/TGM conventions, cockpit/gauges/damage/skins.
- [ ] Validation: differential checks against known GTR2 equivalents where available; manifests/reports.
- [ ] **DoD:** representative track+car offline-validated and runtime smoke-tested on capable host.

## Cross-sim QA and release readiness

- [ ] Test matrix: quick/normal/full per `docs/testing-protocol.md`; sim-specific smoke fixtures; no auto-escalation to full.
- [ ] Golden samples: small, legally shareable/non-copyrighted synthetic or generated fixtures only; no game data committed.
- [ ] Failure taxonomy: format-unknown, missing evidence, unsupported encrypted content, conversion bug, validation bug, runtime blocker.
- [ ] Docs: keep `CAPABILITIES.md`, `FEATURES.md`, `CHANGES.md`, `DEPENDENCIES.md`, `docs/status-handoff.md`, `knowledge/*` accurate; distinguish implemented/partial/experimental/blocked.
- [ ] Performance: bounded parallelism, caching, resumable manifests, dry-run modes.
- [ ] Release gate per sim: offline validation green, known limitations documented, runtime smoke evidence captured, reproducible command/report archived outside repo.
