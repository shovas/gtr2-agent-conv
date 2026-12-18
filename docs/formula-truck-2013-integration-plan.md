# Mission plan — integrate Formula Truck 2013 into the ISIMotor→GTR2 mission

Status: **PLANNED / HANDOFF — written 2026-12-17 23:06 -0500 by Planner/Reviewer.**
This is an executable integration plan for the newly present
`../isimotor/FormulaTruck2013/` corpus. It does **not** declare any conversion,
offline validation, or runtime result; baseline is source inventory **Level 1**
only (`knowledge/topics/formula-truck-2013.md`).
**Scheduling note (2026-12-17 23:43 -0500):** forward execution ordering is
superseded by [`Guidance G088`](planner-guidance/G088-20261217-playability-runtime-acceptance.md)
(N41/PLAY-1 playability/full-lap acceptance foundation); remaining routine
N37–N40 offline batches are deferred behind the runtime baseline. This plan
remains valid technical/source reference.

Precedence: `docs/current-mission.md` §2/§13 remains the authoritative living
plan; `knowledge/topics/formula-truck-2013.md` and
`docs/isimotor-new-files-20261217.md` hold the measured source facts. Proposed
work-package IDs **N36–N40** are unused after N35 was resolved; if IDs are
renumbered during integration, keep the FT-1..FT-5 labels. At writing time the
worker's active no-AIW AMS batch-34 WU-1 has dirty hot files
(`docs/current-mission.md`, `CHANGES.md`, `docs/conversion-matrix.md`,
`docs/simulator-coverage.md`, `docs/negative-results-index.md`,
`knowledge/CHANGELOG.md`); this plan deliberately does not edit them. The
worker/planner should fold the N36–N40 cards and queue entries into
`docs/current-mission.md` and add changelog entries as soon as that WU clears.

## 1. Mission objective

Turn `FormulaTruck2013` from a verified **Level-1 source inventory** into a
measured, reusable part of the conversion-to-GTR2 mission:

- **Tracks:** convert and audit all **26 AIW-bearing layouts** across **18
  track locations** (plus shared `ReizaCommon/`), using the existing GTR2
  package/audit/install tooling, with **embedded scenes from `FTruck.exe`**
  as source scenes and no fabricated/empty TRKs.
- **Vehicles:** convert and audit all **27 `.veh`** (`26 FTruck2013` entries
  across 6 makes / 15 teams + 1 `F_Truck_SC` PaceCar), using the **embedded
  `AXS.GS.0` vehicle configs** where loose `.hdv`/`.gen`/`.tbc` files are
  absent, and validate the **28 `.rcd`** talent files.
- **Mission integration:** add generic, tested support for the Reiza
  Formula Truck 2013 corpus in the existing VFS/EXE-overlay, track-package,
  vehicle-batch, audit, metadata/audio/install-tree and coverage tooling;
  archive reproducible evidence; update truth docs and guards; then hand
  runtime acceptance to the existing N17/N18 lane without overclaiming.
- **Safety:** all source material stays read-only; no game data, binaries,
  third-party code, private state, or extracted configs are committed. All
  generated outputs live in scratch/`../gtr2-project-archive/` per existing
  policy.

### Explicit non-goals / status boundaries

- Do not modify `../isimotor/FormulaTruck2013/` or its pristine ZIP.
- Do not claim Level 5/6/7 playability from offline audits. Wine runtime
  evidence is a separate lane (N17/N18), not part of N36–N39 completion.
- Do not invent missing AIW/HDV/HeadPhysics/Upgrades fields or substitute
  AMS/SCE values in place of Formula Truck source data; classify source gaps
  explicitly.
- Do not reopen closed N1–N35 work or copy game data/binaries into git.
- Do not spend runtime attempts or the reserved full-lap attempt-4 budget from
  this plan; any runtime cells are pre-registered separately under N17/N18.

## 2. Verified baseline (2026-12-17 refresh)

| Item | Measured source fact |
|---|---|
| Corpus | `../isimotor/FormulaTruck2013/` 4.8 GiB, 975 files / 117 subdirs; `Formula Truck 2013 - SteamPristine-261217.zip` matches all 975 paths+sizes and 4 sampled SHA-256s |
| Layout | `Gamedata/` (capital G) contains `Locations/`, `Vehicles/`, `Talent/`, `Sounds/`, `Shared/`, `Scripts/`; root `FTruck.exe` 2,719,760 B, Reiza `FTruck Steam`, PE32 i386 |
| Locations/layouts | `Locations/` 19 dirs = **18 track locations + `ReizaCommon`**; **26 layouts**, all with `.AIW` + `.gdb` + `.cam` + `.cin` + loading JPG + mini TGA; **0 loose track `.scn` and 0 loose `.trk`** (only non-track `Vehicles/MultiplayerVehicle.SCN`, `Vehicles/Vview.scn`) |
| Layout denominator | Brasilia 2, BuenosAires 4, CampoGrande 1, Caruaru 1, Cascavel 1, Cordoba 1, Curitiba 2, Floripa 1, Goiania 1, Guapore 1, Interlagos 1, Jacarepagua 3, Londrina 1, Salvador 1, SantaCruz 1, Spielberg 2, Taruma 1, Velopark 1 = **26** |
| Vehicles/talent | **27 `.veh`** = 26 `FTruck2013` across 6 makes / 15 teams (FC 2/3, Iveco 3/4, Mannheim 3/5, Skane 3/5, Volvo 3/4, VW 1/5) + 1 PaceCar `PaceCar/F_Truck_SC/F_Truck_SC.veh`; **28 `.rcd`** in `Talent/FTruck2013/`; loose `28 .ini`, `9 .gen`, `2 .sfx`, `1 .pm`, 147 `.dds`, team `.mas` files; **no loose `.hdv`** |
| Archives | **96 MAS** (68 `.MAS` + 28 `.mas`; 4,533,459,279 B): 70 `Locations/` incl. `ReizaCommon/` + `commonmaps.MAS`; 23 `Vehicles/`; 1 each `Scripts/`, `Shared/`, `uiData/UI.MAS`; every sampled header is standard `mas_tool.MAS_TYPE1` (`c8cfd2d8ced8e6c9caddd8bebba6bf90`), matching GSC/SCE/AMS; `mas_tool.py list .../cmaps.mas` reads successfully |
| Embedded EXE resources | `python3 gsc_exe_tool.py list ../isimotor/FormulaTruck2013/FTruck.exe` reports **AXS.GS.0 version 2, 82 resources**, including **26 `.scn` resources matching all 26 layout paths**, 6-make/PaceCar embedded `.hdv/.gen/.sfx/_Susp.pm`, `FTruck2013_Tyres.tbc`, `F_Truck_SC_tires.tbc`, plugins, `rFm/reiza1.rfm`, `.keyMan`/`.index` metadata. **No extraction/decryption has been run yet.** |
| Text/config evidence | Sample AIW is plain `//[[gMa1.002f ...]]` with `[Features]`/`[GRID]`; `.veh` references Reiza fields (`Classes="reiza2"`, `HDVehicle=...hdv`, `Graphics=...gen`, `Sounds=...sfx`, `Category="Formula Truck 2013, FC"`); audio 181 WAV in `Gamedata/Sounds/` (113 `Formula_Truck`) |
| Existing tool entry points | `source_vfs.find_embedded_exe` currently discovers a known-name EXE; `gsc_exe_tool.read_container`/`resource_key_map`/`decode_resources` handle AXS.GS.0 v1/v2; `load_embedded_track_scenes` requires decoded scenes start with `CUBEASF`; `load_embedded_vehicle_resources` loads `/vehicles/` config suffixes via SourceVFS; `track_to_gtr2.build` already has an embedded-scene fallback and shared-archive search; `vehicle_batch.FAMILIES`, `track_audit_harness.CONVERTERS`, `vehicle_source_gap_report`, `audio_ui_inventory`, `physics_compat_report`, `track_source_gap_report` and `install_tree` have family/root registries that need Formula Truck inputs where applicable |

**Currently proven:** source inventory and structural counts above.
**Unknown until FT-1:** whether Formula Truck's AXS.GS.0 payloads decode with the
existing key/LZMA path; whether all 26 embedded scenes pass the `CUBEASF` gate;
whether MAS member payloads use GSC-family encryption and decode via existing
`gsc` logic; which vehicle config references resolve; source warning/source-gap
classes. These are the first decision gates, not assumptions.

## 3. Integration architecture (what will be reused vs adapted)

Reuse first; add only small, generic, tested adapters:

1. **Embedded EXE overlay (`gsc_exe_tool.py` + `source_vfs.py`)**
   - Probe `resource_key_map()`/`decode_resources()` on `FTruck.exe` before
     changing code. If `find_embedded_exe` does not discover `ftruck.exe`, add
     its name to the known embedded-EXE list (case-insensitive) with a test.
   - Confirm `load_embedded_track_scenes` decodes all 26 `.scn` resources to
     `CUBEASF` scenes and `load_embedded_vehicle_resources` decodes all needed
     `.hdv/.gen/.tbc/.pm/.sfx/.ini` files with zero `decode_failed`.
   - Verify source path mapping from `Gamedata\\...` / uppercase `Gamedata`
     to the loose tree; no hardcoded game-specific path should leak into
     generic helpers.
2. **Track conversion (`track_to_gtr2.py`, `track_audit_harness.py`,
   `track_source_gap_report.py`, `track_metadata_decision_report.py`,
   `track_package_report.py`, `install_tree.py`)**
   - `track_to_gtr2.build(location, layout, target, content_dir=..., jobs=4)`
     should resolve the embedded `.scn`, convert location MAS archives
     (`ReizaCommon/`, `commonmaps.MAS`, track `*.MAS`), and use the existing
     skybox/TRK/AIW/GDB normalizers. Preserve scene provenance
     (`scn_source: embedded:FTruck.exe:...`).
   - Add a Formula Truck converter/family selector in `track_audit_harness.py`
     (reuse the `gsc`/generic path if it works unchanged) and include the root
     in source-gap/metadata-decision listings; do not add a separate duplicate
     converter if existing `gsc` code suffices.
   - Require the non-vacuous scene guard: non-empty TRK `MeshFile`/scene
     references and zero `trk_scene_problems`, missing MAS/meshes/GDB/AIW/
     material problems; archive reports per layout/batch.
3. **Vehicle conversion (`vehicle_batch.py`, `source_vfs.py`,
   `race07_vehicle_to_gtr2.py`, `vehicle_package_report.py`,
   `vehicle_source_gap_report.py`, `physics_compat_report.py`,
   `batch_convert.py` if member probe requires)**
   - Register a family (e.g. `formula_truck` →
     `FormulaTruck2013` / `Gamedata/Vehicles`) so
     `vehicle_batch --family`/`family_root`, `vehicle_source_gap_report`,
     `audio_ui_inventory` and `physics_compat_report` can select it.
   - Verify auto embedded detection resolves `FTruck.exe` from
     `Gamedata/Vehicles` and maps embedded `.hdv/.gen/.tbc/...` into the
     virtual `Vehicles/...` tree; convert all `.veh` (including PaceCar,
     documented as separate 26+1 accounting) with `.veh→.car`, `.hdv→.hdc`,
     `.ini→.eng/.grb/.dmg/.hed`, `.pm→.sp`, `.tbc→.tyr`, `.gen→.cas`,
     `.sfx→.aud` per existing pipeline.
   - Keep name-collision auditing active: `F_Truck_SC` PaceCar shares a name
     with an AMS package; destination/package naming and install collision
     checks must record rather than silently overwrite.
   - Use `vehicle_package_report` strict validation/audit; classify embedded
     decode failures, missing HeadPhysics/Upgrades, missing source HDVs, and
     warnings as source-side or converter defects with evidence; no numeric
     rescale without documentation/evidence.
4. **Metadata, audio/UI, install tree**
   - Validate 28 `.rcd` via `simbin_text_tool.parse_rcd`/
     `vehicle_metadata_report.py`; parse all `.veh` class/team/driver/number
     metadata; choose explicit class/filter GDB metadata if required by the
     install audit rather than dropping cars.
   - Run `audio_ui_inventory` for Formula Truck (181 Gamedata WAVs / 196 total
     WAVs, 44 `uiData` files incl. `UI.MAS`); stage only referenced audio if
     needed and bounded; classify UI as inventory/stock-wired (no invented UI
     conversion).
   - Build one representative scratch/install tree (converted FormulaTruck car
     + one converted layout + 28 Talent + class/series GDB + stock shared
     metadata via `install_tree.wire_shared_stock_metadata`) and audit with
     `install_tree.audit_install_tree`.
5. **Coverage, guards, evidence**
   - Add/refresh tests in the relevant quick suites:
     `tests/test_source_vfs.py`, `tests/test_vehicle_batch.py`,
     `tests/test_track_to_gtr2.py`, `tests/test_track_audit_harness.py`,
     `tests/test_vehicle_package_report.py`, `tests/test_install_tree.py`,
     `tests/test_simulator_coverage.py`, `tests/test_docs_consistency.py`.
     Use synthetic fixtures for embedded-container/key-map behavior where
     possible; real-corpus checks stay bounded/read-only.
   - Update `docs/current-mission.md` cards/§2.2/§12, `docs/conversion-matrix.md`
     row, `docs/simulator-coverage.md` denominator/levels,
     `knowledge/topics/formula-truck-2013.md`, `knowledge/SOURCES.md`,
     `docs/corpus-reference.md` if format facts change, `CHANGES.md`,
     `knowledge/CHANGELOG.md`, and archive manifests with each verified batch.

## 4. Proposed mission cards (N36–N40 / FT-1..FT-5)

Ordering is dependency-driven: **N36 → (N37 ∥ N38 can be sequenced by worker
capacity; track first for quick coverage) → N39 → N40**. Never run conversions
or tests concurrently with another agent's lock; project-wide `jobs ≤ 4`.

### N36 / FT-1 — Formula Truck 2013 bounded embedded/MAS/format probe (P1, critical gate)

**Depends on:** source inventory only. **Budget:** ≤1 bounded session, read-only
bounded samples, no full conversion; targeted quick tests only if code changes
are needed. **Locks:** quick test lock only if tests added; no runtime.

**Steps**
1. Record `gsc_exe_tool.read_container(FTruck.exe)` version=2 / 82 resources;
   check `resource_key_map(container)` size and `.keyMan` pairs; decode a
   filtered set: all 26 `/Locations/**/*.scn` + vehicle `/Vehicles/**` configs
   using `decode_resources`; report `decoded/failed/unsupported` counts, names,
   text gates and first-line/`CUBEASF` checks (no raw game payloads in repo).
2. Check embedded scene path matching against all 26 layout dirs (case/
   backslash normalization), scene `MASFile=` references vs loose MAS files
   (including `ReizaCommon/` and `Shared/`), and `CUBEASF` validity for every
   scene. Record any unresolved references.
3. Bounded MAS/member probe (`mas_tool.read_archive` read-only on 2–3 small
   representative archives, e.g. `Vehicles/cmaps.mas`, one location mesh MAS):
   identify member signatures, GMT magic/layout (`0x20004031`/old/new), GSC
   encryption/decryption behavior through existing `isi_crypt`/
   `gmt_semantic.decode_gsc_member`/`gsc_survey`; record failure classes,
   no brute force. Verify text parsers on sample `.AIW`, `.gdb`, `.cam`, `.cin`,
   `.tdf`, `.veh`, `.rcd`.
4. Confirm whether existing `find_embedded_exe` discovers `ftruck.exe`; if not,
   add the generic known-name entry + fixture test only if needed for N37/N38
   (otherwise leave code untouched and record the required change).
5. Archive a compact probe report under
   `../gtr2-project-archive/conversion-reports/vehicles/` and/or
   `.../tracks/` (e.g. `formula_truck2013_format_probe_20261217.json`);
   update `knowledge/topics/formula-truck-2013.md` with verified/unknown
   results; sync archive manifest.

**Decision gate / stop conditions**
- If AXS.GS.0 decode fails for scenes or vehicle configs (key schedule,
  unsupported compression), record exact failures and stop conversion work:
  keep Formula Truck at Level 1, open a bounded cipher/decoder task only with
  new evidence; do not synthesize empty TRKs or fake HDVs.
- If MAS member encryption is unsupported, classify as source-side/research
  blocker; do not ship encrypted/raw GMTs as converted packages.
- If a subset of embedded configs fails, report counts and decide whether
  core vehicle packages can proceed with explicit source-gap classification;
  never silently substitute another game's files.

**Done-when:** probe report archived; 26 scene decode/validity counts, 82
resource coverage, representative archive/member classification, parser
samples, and any missing tool adapters documented with exact evidence. No
conversion/runtime claim.

### N37 / FT-2 — Track pipeline + all 26 Formula Truck layouts regenerated/audited (P1)

**Depends on:** N36 gate passing for embedded scenes/member conversion (or
explicitly approved classification path). **Budget:** 2–3 sessions; bounded
staged runs `jobs=4`, shared location content reuse, timeouts/disk checks;
quick tests then normal for shared converter changes; no runtime.

**Steps**
1. Implement only the verified minimal adapters from N36 (e.g. embedded EXE
   name, case/path handling or archive-root registration) with synthetic/
   focused tests; verify no regression to SCE/AMS/other embedded families.
2. Build **one prototype layout** first (recommend a small first layout such as
   `CampoGrande/CampoGrande` or `Brasilia/BrasiliaFTruck`; inspect scene
   refs first) using `track_to_gtr2.build`/`track_audit_harness` with embedded
   scene; confirm:
   - `scn_source` provenance names `FTruck.exe` embedded scene;
   - TRK has non-empty `MeshFile`/scene refs and 0 `trk_scene_problems`;
   - 0 missing MAS/meshes/GDB/AIW/material audit problems;
   - output package archives convert, scratch cleaned, report archived.
3. Register/reuse harness converter + source-gap/metadata roots; run full
   **26 layouts in location-grouped staged batches** (suggested groups below;
   split further if a batch has a defect or time budget tightens). Use one
   shared `--content-dir` per location, `jobs=4`, per-layout audit, compact
   before/after aggregate (`formula_truck_track_regen_batchN_<locations>_<date>.json`),
   and keep old/rerun reports append-only.

| Suggested batch | Locations (layouts) | Layout count |
|---|---|---:|
| FT-T1 | Brasilia (2), BuenosAires (4) | 6 |
| FT-T2 | CampoGrande (1), Caruaru (1), Cascavel (1), Cordoba (1) | 4 |
| FT-T3 | Curitiba (2), Floripa (1), Goiania (1), Guapore (1) | 5 |
| FT-T4 | Interlagos (1), Jacarepagua (3), Londrina (1), Salvador (1) | 6 |
| FT-T5 | SantaCruz (1), Spielberg (2), Taruma (1), Velopark (1) | 5 |

4. Run audit harness/delta checks on representative layouts and reconcile all
   26 layout reports (unique layouts, clean counts, TRK mesh refs, waypoints,
   material warnings, source-side residuals); archive aggregate report and
   manifest sync; update docs row to Level 4 (offline packages audit-clean)
   **only if all 26 pass**, otherwise record exact partial/residual numbers and
   Level accordingly. Update `track_source_gap_report`/metadata-decision
   outputs for Formula Truck.

**Done-when:** 26/26 AIW-bearing layouts converted and audit-clean with
embedded-scene provenance, non-empty scene/TRK refs, 0 missing/problem fields,
archived per-batch + aggregate reports and manifest; no loose-scene
fabrication; quick/normal tests green as applicable; docs/matrix/coverage
updated for measured offline state only.

### N38 / FT-3 — Vehicle pipeline + full 27-`.veh` / 28-`.rcd` batch (P1)

**Depends on:** N36 gate for embedded configs; N37 not required but reuse
scratch/disk policy. **Budget:** 1–2 sessions; `jobs=4`; quick then normal for
shared converter changes; no runtime.

**Steps**
1. Register family (`formula_truck` or chosen stable key) in
   `vehicle_batch.py` referencing `FormulaTruck2013/Gamedata/Vehicles`; wire
   embedded-EXE discovery for `FTruck.exe`; add targeted tests for family
   registration/path case and embedded overlay behavior (synthetic or
   corpus-optional; no binaries committed).
2. Run `vehicle_source_gap_report.py`/bounded `vehicle_batch --dry-run` first:
   resolve all `.veh` core references through loose + embedded VFS; record
   exact `embedded_added`/`decode_failed`/missing refs; separately account
   **26 FTruck2013 + 1 PaceCar** and note `F_Truck_SC` name collision handling.
3. Prototype one vehicle (e.g. an FC truck) through `vehicle_batch`; check
   `.car/.cas/.hdc/.eng/.grb/.dmg/.hed/.tyr/.aud` packaging, team MAS/logo
   resolution, audit clean, source compare/physics warnings reported; fix only
   generic FormulaTruck-family defects.
4. Full batch all 27 `.veh` with resumable driver/report; validate/audit every
   package via `vehicle_package_report`; classify source-side gaps (e.g.
   missing HeadPhysics/Upgrades/embedded `.hdv` failure) with exact counts and
   never fabricate physics. Run `simbin_text_tool.parse_rcd` /
   `vehicle_metadata_report` over 28 `.rcd` + car metadata; report class/team/
   number/driver issues and class-filter GDB needs.
5. Run `physics_compat_report` (or family config scan) on decoded embedded
   configs to classify key/range/unit evidence; archive
   `formula_truck_vehicle_source_gaps_...json`, `formula_truck_full_batch_...json`,
   metadata/talent report; sync manifest; update matrix/coverage car row to
   Level 4 only for validated packages, residuals explicit.

**Done-when:** all 27 `.veh` accounted as strict-valid+audit-clean or
source-side-classified with exact blockers; 28 `.rcd` parsed/validated; embedded
configs used with provenance/no decode failures for required files; reports
archived+synced; tests/docs updated; no runtime claim.

### N39 / FT-4 — Metadata, audio/UI, representative install tree, guards (P2)

**Depends on:** N37/N38 representative packages (can run after first clean
packages; full before N40). **Budget:** 1 session; no runtime; bounded staging
only.

**Steps**
1. Add Formula Truck family to audio/UI inventory; measure 181 Gamedata WAVs
   (196 tree WAVs), 113 `Formula_Truck`, 44 `uiData` files/UI.MAS; stage only
   referenced WAVs if useful under existing `stage_audio_assets` bounds;
   classify UI/stock-wired limits. Archive report.
2. Assemble a representative scratch/install tree using `install_tree.py`
   (converted FormulaTruck car + one converted layout + 28 valid Talent +
   class-filter/championship GDB as required + shared stock metadata) and
   audit with `audit_install_tree`; report 0 install problems (or exact
   residuals) and collision status (including PaceCar `F_Truck_SC`).
3. Add/update quick-tier guards: Formula Truck coverage denominators/row
   level, plan link presence, source-read-only/no fabricated data expectations,
   changelog ordering; run targeted + quick tier; archive install/audio
   reports and sync manifest.

**Done-when:** representative install audit report archived and clean/
classified; audio/UI report archived; guards added/updated; docs updated;
no runtime claim.

### N40 / FT-5 — Coverage closure, truth pass, runtime handoff (P1/P2, bounded)

**Depends on:** N37–N39. **Budget:** ≤1 session + optional bounded runtime
cells handed to N17/N18; archive sync; docs/tests green.

**Steps**
1. Reconcile exact final denominators and levels across
   `docs/current-mission.md` §2.2/§12/§13, `docs/conversion-matrix.md`,
   `docs/simulator-coverage.md`, `knowledge/topics/formula-truck-2013.md`,
   `knowledge/SOURCES.md`, `docs/corpus-reference.md`, `CHANGES.md`,
   `knowledge/CHANGELOG.md`; add `docs/negative-results-index.md` entries for
   any disproven/unsupported path; update `tests/test_simulator_coverage.py` /
   `tests/test_docs_consistency.py` guards as needed.
2. Verify archive manifest/README counts and SHA-256; verify no source data,
   binaries, secrets or scratch artifacts committed; check TMPDIR/scratch
   cleanup.
3. **Runtime handoff (separate from offline closure):** identify one
   representative converted FormulaTruck car on stock track and one converted
   FormulaTruck track with stock/converted car as candidate cells appended to
   the N17/N18 runtime matrix; pre-register one-variable cells and attempt
   budgets (≤4 entry attempts/cell) under standalone Wine 11.22 + DXVK and
   `docs/resource-limits.md`; keep Wine vs native vs offline vs source-fidelity
   statuses separate. Do not consume the reserved full-lap attempt-4 budget for
   existing Velopark cells without fresh planner/user direction. If runtime is
   not run, mark cells explicitly pending/unspent rather than implied.
4. Record final queue/plan status and any residual blockers/reconsider
   conditions; report coverage vs independently measured source denominators
   (26 AIW layouts / 18 track locations + ReizaCommon; 26 truck + 1 PaceCar
   `.veh`; 28 `.rcd`; 96 MAS; 82 EXE resources).

**Done-when:** Formula Truck row and verified state are fully reconciled;
offline results (or exact residuals) are reproducible from archived reports;
guards/tests green; runtime acceptance status explicitly separate and
honestly stated; archive and tree clean; no push unless explicitly requested.

## 5. Cross-cutting execution rules, budgets, and evidence

- **Resource locks:** claim TEST/CONVERSION/RUNTIME locks on board per
  `docs/multi-agent-protocol.md`/`docs/resource-limits.md`; never run tests and
  conversions concurrently; `--jobs ≤4` project-wide; finish-before-conversions
  applies across agents. Check `ulimit -a` and `df -h "${TMPDIR:-/tmp}"` before
  large runs; use secure random scratch names, clean scratch per policy.
- **Testing tiers:** quick first for every code/test/docs change; escalate to
  normal for shared/risky converter/VFS changes before committing; full only
  on explicit user prompt. Report module/test counts, failures/skips, duration,
  and state what was not rerun.
- **Evidence/archive:** write compact JSON reports with measured counts,
  parameters, provenance and residuals; archive under
  `../gtr2-project-archive/` with manifest/README sync in the same batch;
  never store game data/binaries/raw extracted configs in git.
- **Docs/changelogs:** update current-mission cards/§2/§12, matrix, coverage,
  topic, SOURCES/corpus indexes, `CHANGES.md` newest-first, and
  `knowledge/CHANGELOG.md` newest-first with actual timestamps; keep
  `knowledge/INDEX.md` rows current. Add new docs to the index in the same
  change.
- **Role/claims:** one writer per file; worker owns implementation WUs and
  updates board work-unit status; planner reviews only `COMPLETE
  (review-ready)` units; do not edit another agent's dirty WIP. Existing
  worker dirty hot files at plan-writing time are untouched; integrate these
  N-cards when their WU clears.
- **Dead ends/guards:** no fabricated AIW/TRK/HDV values; no raw encrypted GMT
  packages; no repeated cipher brute force or documentable dead ends without
  new evidence; no runtime acceptance claimed from offline validation.

## 6. Risks / open questions to resolve in FT-1

| Risk | Discriminating probe / fallback |
|---|---|
| AXS.GS.0 v2 key/compression path differs for `FTruck.exe` | `read_container` → `resource_key_map` → `decode_resources` filtered on 26 `.scn` and vehicle configs; record `decode_failed`/unsupported; stop/classify if fail |
| Scene payload not `CUBEASF` or missing shared MAS references | Check all 26 decoded scene heads + `MASFile=`/archive closure against loose + embedded; report unresolved names rather than synthesize |
| MAS member payload encryption/key differs | Bounded read-only member decode on representative archives; classify signatures/magic; only add converter if decode succeeds; no brute force |
| `.hdv`/vehicle configs missing or partially embedded | Source-gap report + SHA/text gates; classify missing configs as source-side; do not substitute AMS/SCE physics |
| Uppercase `Gamedata` / case-sensitive path assumptions | Explicit case-insensitive lookup tests and source fixture; verify `find_embedded_exe` climbs `Gamedata` and finds `FTruck.exe` |
| PaceCar/name collision (`F_Truck_SC`) | Explicit 26+1 denominator, package naming collision audit, install-tree collision test/report |
| Material/audio/UI warnings misclassified | Run existing `validate_materials`/audit material diagnostics; classify source-side advisory warnings; no silent renames |
| Runtime overclaim / budget consumption | N40 handoff only; N17/N18 separate pre-registered cells and budgets; offline Level 4 does not imply Level 5/6/7 |

## 7. Immediate next action

1. When the active worker WU-1 clears its dirty hot files, integrate the
   N36–N40 cards into `docs/current-mission.md` §13.1/§13.2/§13.4.2/§13.4.3,
   add the queue rows/status `OPEN`, and add changelog/index entries.
2. Claim the next worker WU for **N36/FT-1** (bounded read-only probe),
   produce/archive the probe report and update the Formula Truck topic before
   any full conversion batch. Do not start N37/N38 conversion until the N36
   decision gate passes.
3. Keep the runtime lane separate until N40; any Formula Truck runtime cell is
   proposed through the existing N17/N18 protocol with fresh pre-registration
   and budgets.

## Related records

- `knowledge/topics/formula-truck-2013.md` — source facts and project relevance.
- `docs/isimotor-new-files-20261217.md` — root inventory including Formula Truck
  and pristine ZIP.
- `docs/current-mission.md` — authoritative plan/state (to be updated with
  N36–N40 when worker hot-file WU clears).
- `docs/conversion-matrix.md`, `docs/simulator-coverage.md` — current Level-1
  reconciliation rows.
- `docs/simulator-coverage.md` — missing-corpus checklist now excludes Formula
  Truck (present), remaining ARCA/Turismo Carretera/STC 2012/rFactor 2.
- `docs/worker-guidance-20261217.md` — validation/fidelity/guardrails.

## G100 offline material/texture closure addendum (2026-12-18; no runtime launch)

Post-N40 runtime attempt FT-R2 1/<=2 failed at converted CampoGrande load
(`Error loading global material FL_PADDOCKGLOW`). G100 offline remediation
added active texture-record resolver/provenance, a versioned 15-name stage-2
compatibility map, and full TRK-referenced closure auditing; rebuilt
CampoGrande candidate is closure-clean (996 referenced package GMTs+10 shared
stock skybox refs, 2,152 materials, 10,451/10,451 active texture refs, 0
unresolved, 0 unproven stage-2, TRK `c24937fc...` unchanged); bounded sweep
audited 6/26 layouts (Interlagos residual missing textures; additional
unproven stage-2 names in 5 layouts; 20/26 explicit residual). Historical N37
"0 problems/30-of-30 textures" is retained as a 5-GMT sample result only; no
full corpus closure/playability claim. FT-R2 budget remains 1/<=2 consumed
with 1 attempt frozen pending fresh Planner review/authorization; evidence
`../gtr2-project-archive/conversion-reports/tracks/g100_formula_truck_20261218/`.

## G101 FT-R2 attempt 2/<=2 outcome addendum (2026-12-18; final remaining FT-R2 attempt consumed; no retry)

Preflight on the G100-repaired CampoGrande candidate was clean (11 hashes/185,511,993 B, TRK `c24937fc...`, full closure 10,451/10,451 refs, 0 unresolved/unproven2, exact 3-line PLR `97f499e0...` with absolute original `6ae42ab9...` backup/restore, unchanged driver `64794ad6...`) and GTR2 loaded the converted session to `Game::Restart`/`PlayerFile::Restart` with 0 CUBE/TRK/material errors and a fresh `CampoGrande.hat` (1,597,126 B, 40,292 leaves, 0 default safety problems), clearing the G099 `FL_PADDOCKGLOW` material/texture load failure at load. GTR2.exe then crashed with minidump (exception `0xc0000005` read 0x54 at EIP 0x61d61f/GTR2.exe RVA 0x11d61f, null-pointer dereference) before driving; driver setup failed `telemetry_mapping_ambiguous` because game had exited; no drive CSV or full lap. Classification: post-load client crash (root cause unresolved), not material/texture closure or telemetry false positive. **FT-R2 2/<=2 spent, 0 remaining, no retry**; E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged; converted CampoGrande/Formula Truck playability UNPROVEN; stage-2/alias/field-remap fidelity approximations remain. Evidence `../gtr2-project-archive/runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/`; archive synced 2,313 entries / 1,024,047,512 bytes.


## G102 offline crash triage addendum (2026-12-18; no runtime launch; root cause OPEN)

Guidance G102 accepted the G101 attempt2 post-load crash and directed offline-only triage. Report `../gtr2-project-archive/runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/crash_triage/crash_report.json` (minidump read in place): exception `0xc0000005` read 0x54 at static 0x51d61f (runtime 0x61d61f) in state-5 monitor update `0x51d550` from `0x4338d4`; all four monitor-slot pointers `[static-driver+0x4010+0xfc*i]` null (EDI=0x8046b0/EDX=0); same-slot readers 0x4665f3/0x527d8a guard null, 0x51d550 lacks guard; no direct store to displacement 0x4010 in GTR2.exe .text (only 6 raw xrefs all reads/lea) -> populator/writer and expected object/overlap type unresolved. Load/closure fix remains valid (0 material/CUBE errors, valid fresh HAT); HAT/click/telemetry false positive refuted; content GDB differences only correlational (E5 Velopark passed with Filter Properties=StockV8*). Ranked hypotheses and open questions documented in `knowledge/topics/gtr2-runtime-re.md`; no binary patch/package/config/harness change and no runtime/fresh budget; FT-R2 remains 2/<=2 spent 0 remaining; converted playability UNPROVEN; archive synced 2,315 entries / 1,024,083,256 bytes.

## G103 offline final N37 full TRK-referenced closure remediation addendum (2026-12-18; no runtime launch)

Guidance G103 paused CampoGrande runtime/crash work with no fresh runtime budget (G102 open monitor-slot/populator blocker preserved; FT-R2 2/<=2 spent 0 remaining; E1/E5/pit-in/E2/E4/FT-R1/R3 unchanged) and directed bounded offline N37 closure remediation. Code: `gsc_stage_compat.py` v2 57-entry level-aware shape-checked map (every target in 64-name proven catalog; 14 explicit residual names; 71 source-scan provenance classified), `track_material_closure.py` v2 5 new no-fabrication same-family field-remap fallbacks (`fencepole_s.dds`->`FENCEPOLE.DDS`, `rmbla_s.dds`->`RMBLA.DDS`, `pitexit_conc_arrow.dds`->`CONC_STRIPED.DDS`, `grass_multe.dds`->`GRASS_DIFFA.DDS`, `red-bricks.dds`->`REDBUILD_BRICKS.DDS`), `track_package_report` full-closure clean requires no unproven name at any stage level, and `tests/test_track_material_closure.py` 10 tests. Final bounded 4-worker scratch rebuild/audit of all 26 N37 layouts: 26/26 TRK SHA-256 match N37; 32,342 TRK mesh refs = 32,082 referenced package GMTs + 260 shared stock skybox refs; 59,943 materials; 287,227/287,227 active texture refs resolved (0 unresolved, 0 parse errors); closure-clean 2/26 (CampoGrande, Jacarepagua2005); 24 layouts retain explicit shape-gap residuals (TERRAINV2* 9/11-rec shapes, partial L0SPECULARMAPT0/L2BUMPSPECMAPT0MULT1CUSTOM/L2SPECULART0XT1/SRPLL25SPECULARMAPT0 shapes; no fabricated targets/assets). Evidence `../gtr2-project-archive/conversion-reports/tracks/formula_truck_track_closure_20261218/` (baseline inventory + `final_closure/`); archive synced **2580 entries / 1,035,188,735 bytes**; no runtime launch, no sandbox/package restage, no G102 crash-evidence mutation; converted Formula Truck playability UNPROVEN; stage/shape/fallback fidelity caveats remain; stop for Planner review; no push.
