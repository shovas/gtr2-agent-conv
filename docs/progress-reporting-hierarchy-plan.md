# Plan: hierarchical ISIMotor-to-GTR2 progress report

Status: **C1–C3 file categorization complete 2026-12-27; C4 conversion outcome measurement remains separate follow-on work.**
The catalog, evidence snapshot importer, hierarchical report, category/game
filters, protocol, full readable-member census, and focused validation are in
place. Legacy media evidence still samples up to five archives per title; the
separate physical inventory now lists readable member indexes across all
present roots. Unique talent identities and
session-metadata denominators are unknown; no maturity-level distribution is
claimed; and the 35-title catalog remains open-ended. A coarse project
completion proxy has since been added: equal-weight tracks/cars maturity with
Level 4 as the complete category gate, alongside per-product completion bins.
Its deliberate limitations are documented in `docs/progress-reporting.md`.

Implemented files: `progress/catalog.json`, `progress/conversion_maturity.json`,
`progress/measurements.json`, `progress/ledger.json`, `progress_sync.py`, and
`progress_report.py`. `python3 progress_report.py --check` validates the
committed inputs. The maturity proxy is 16/35 products (45.71%) at 100%; 15
products are in the 75–99% bin and four absent-corpus titles are at 0%.

## Implementation record and remaining work

- **Catalog:** 35 named products are represented (31 standalone, 4 expansion
  products), with GTR2 separate, 27 distinct source roots, 5 shared Race 07
  products, 4 absent corpora, an open-scope note, and the F1CS/F1 2000 content
  duplicate explicitly identified. Automated validation checks unique IDs and
  target exclusion; reconciliation to every source inventory row remains a
  manual evidence-backed catalog maintenance responsibility.
- **Major category baseline:** track source layouts/config readiness and
  archived conversion member totals; vehicle descriptor/batch/package fields;
  talent profile file validity. Unique driver identities and session metadata
  remain unknown. Like-unit ratios are limited to archived vehicle batch
  descriptors and are labeled as a subset.
- **Other assets:** audio/UI semantic inventory and extension-based media
  evidence are imported. The legacy media report counts loose files and samples
  up to five archives per title; the separate physical census has walked all 27
  present roots and indexes readable supported archive members. Physical file
  inventory remains distinct from installed/converted counts.
- **Runtime and maturity:** ledger keeps latest mixed runtime sample cells; the
  latest F1 2001 Arrows cell is PASS at Level 5 diagnostic scope. No 0–6/0–8
  maturity crosswalk was invented: the report omits maturity distribution until
  each category has evidence at a common gate.
- **Verification:** nine focused tests pass; `progress_report.py --check`
  passes; the snapshot imported 32 archived reports with zero missing/invalid
  source warnings. This validates the report plumbing, not completeness of the
  source inventory or conversion project.

## Goal

Make a progress report answer the project's real question: **how much of the
known isiMotor simulator scope has been inventoried, converted, validated, and
shown to work in GTR2?** The first screen should give a count of source games
(excluding GTR2), then break each game into meaningful content categories. It
must make missing corpora and unknown denominators visible instead of treating
them as failed or complete.

The current report's `35/35 declared simulator entries` is a scope-reconciliation
measure only. It is not a conversion percentage or yet a proven count of
individually canonical game products. The simulator inventory has bundled
phrases (for example, families/subsequent releases), and the coverage table has
an extra GTR2 target row plus aggregate title rows. The new model must resolve
those identities before presenting a game denominator. The scope is also
explicitly open to additional isiMotor-lineage titles, so the report must say
whether a total means **known named titles currently catalogued**, not claim a
closed count of every game that ever used the engine.

## Decisions and metric rules

### 1. Count game identities, not source folders or table rows

Build a canonical game catalog from `knowledge/topics/simulator-inventory.md`,
`docs/simulator-coverage.md`, and `knowledge/SOURCES.md`.

- Give each actual source game/release one stable `game_id`. Exclude GTR2 from
  the numerator and denominator; retain it in a separate target/reference row.
- Distinguish a game from its family/group, installed corpus, expansion bundle,
  alias, duplicate install, and open-ended umbrella phrase. A corpus folder is
  evidence about a game, not a game count.
- Keep separate named products as separate games even when they share one local
  corpus or converter. Record `covered_by`/`shares_corpus_with` links so shared
  evidence is visible without double-counting source content.
- Expand known named entries in grouped rows (e.g. F1 2000/2001/2002,
  NASCAR Thunder 2003/2004, and the individually named Turismo Carretera
  titles). Do not create an invented game row for vague phrases such as “other
  later titles”; preserve those as `unresolved_scope` records until a title is
  identified. Enumerate Race 07/STCC expansion names only when the inventory or
  source evidence names them; do not silently create rows from a bundle label.
- Give each game a corpus state: `present_independent`, `present_shared`,
  `alias_only`, `absent`, or `unknown`. `absent` means independently checked
  and not found; it does not mean conversion failed.
- Show both `known named games` and `scope still open` in the headline. A fixed
  “all games ever” percentage is invalid while open-ended scope remains.

**Done when:** the machine-readable catalog has unique IDs, title/family
relationships, target exclusion, source-root mapping, corpus state, and an
evidence link for every currently declared item. Automated checks reconcile
the canonical IDs against the inventory and coverage table; ambiguous grouped
entries are explicit rather than silently counted.

### 2. Establish a project content taxonomy

Use four major gameplay/content categories for per-game progress:

1. **Tracks and locations** — logical layouts as the primary unit; preserve
   parent location, layout/event identity, and source alias. Track package
   configs (SCN/TRK/AIW/CAM/TDF and per-layout GDB) are support parts of the
   layout and are not counted as extra tracks.
2. **Cars and teams** — individual selectable car/vehicle variants as the
   primary unit; show model roots/teams as a secondary packaging count. Keep
   liveries/skins separate when they are independently selectable content, and
   avoid counting one `.veh` and its converted `.car` as two cars.
3. **Drivers and talent** — unique driver/talent identities as the preferred
   unit, with source `.rcd`/profile file counts beside it. If uniqueness cannot
   be established, report file/profile counts and label unique drivers unknown.
4. **Game/session metadata** — classes, series/global GDBs, championships,
   session definitions and other metadata needed to make content selectable and
   runnable. Keep this distinct from each layout's track configuration.

Then inventory all remaining source assets in non-overlapping primary
categories. Use the existing `media_gap_report.py` taxonomy as the starting
format vocabulary, expanded with path/context-aware categories:

| Asset category | Examples / source clues | Report separately |
|---|---|---|
| Geometry and meshes | `.gmt`, `.mts`, `.vrl`, track/car scene mesh references | source members, decoded/converted/copied, failed, referenced closure |
| Textures and visual materials | DDS/TGA/BMP/JPG/PNG, material records, shader/stage names | files versus active texture references; resolved/unresolved/unproven stage mappings |
| Animation and cameras | `.anm`, `.lma`, `.fxm`, `.fxa`, `.ani`, camera records | assets parsed, mapped, packaged, and referenced |
| Audio configuration | `.aud`, `.sfx` | maps converted, path references, validation warnings |
| Audio media and sound banks | WAV/MP3/OGG/FLAC/WMA, NASCAR `.hdr/.dat`, music/effects/voice | unique files, referenced files, resolved/staged/wired refs, bank decode status |
| UI and menus | UIData/uiData, `.uit`, icons, menu graphics and referenced video | installed/inventoried files and known GTR2 wiring; do not infer UI conversion from file presence |
| Video and presentation | `.bik` and other video/media not already classified as UI | decode/inventory and target integration state |
| Other configuration | `.veh/.hdv/.gen/.scn/.aiw/.gdb/.cam/.plr` and other configs not already counted as major logical entities | files/records parsed, references resolved, converted or passed through |
| Archive containers | MAS/GTR/GTL/BMW/RAR and other wrappers | wrapper count and member count separately; unsupported members visible |
| Runtime dependencies | game executables, DLLs, codecs and exposed embedded-resource tables | identity/format/dependency evidence and decode status; never copied into project outputs |
| Other / unclassified | extensions or members not yet mapped | count and examples; show this as inventory debt, never silently discard it |

Classification must be exclusive for file totals: use semantic path and
reference context before extension (a UI BMP is UI, a referenced road BMP is a
texture). Keep secondary tags where useful. Report loose files, archive
containers, and archive members as separate units; never add them into one
asset count. Duplicate byte-identical assets and shared stock dependencies
should be reported as deduplicated/shared counts, not copied into every game's
exclusive denominator. Source game executables and third-party binaries are
format/dependency evidence, not assets to copy into the project; classify them
as source containers or runtime prerequisites.

**Done when:** every extension/member counted by an exhaustive inventory lands
in one primary category or the explicit `other/unclassified` bucket, with
classification totals reconciling to source file/member totals. Context rules
have fixtures for ambiguous extensions and archive-vs-loose duplicates.

### 3. Separate inventory size from conversion progress

Different units need different metrics. Do not sum cars, layouts, textures,
audio references, and files into a single denominator or weighted score.

For each game × major category, record:

- applicability: `applicable`, `not_applicable` (with evidence), or `unknown`;
- denominator: count, unit, source roots, measurement method/date, completeness
  (`complete`, `partial`, `unknown`), and evidence report;
- an exclusive per-unit partition: highest verified maturity bucket, plus
  `source_invalid`, `source_missing`, `blocked`, and `not_assessed` buckets as
  needed. These are mutually exclusive and reconcile to the measured source
  denominator. Derive cumulative `at least Level N` counts from that partition
  and validate monotonicity;
- runtime sample cells separately from corpus-wide maturity. A representative
  pass cannot make all cars or all tracks Level 5.

For minor asset categories, show inventories and category-specific outcomes,
not a generic “percent converted” unless there is a true reference denominator.
Examples: active texture references resolved/total; `.aud` path references
resolved/total; mesh members converted/failed/untouched; UI files inventoried
and separately wired; sound media found/staged/installed. Mark sampled reports
as sampled and include scanned/total archive counts.

Before implementation, reconcile maturity scales: the current
`docs/conversion-matrix.md` defines Levels 0–6, while `AGENTS.md` describes
project levels 0–8. The worker must produce an explicit crosswalk and use one
canonical project scale in the new report. Do not equate old package Level 3
with dependency-complete or old Level 5 samples with whole-game runtime
acceptance without matching the evidence. Preserve existing historic labels in
source reports until safely reconciled.

**Done when:** each displayed percentage has one named unit, one source
denominator, a completeness label, and an evidence citation; unknown and
partial measurements cannot be represented as zero/full.

### Proposed data files and ownership

- `progress/catalog.json` owns canonical game identity, family/group links,
  source-corpus relationships, target exclusion, and category definitions / per
  game applicability. It changes when scope or taxonomy changes.
- `progress/measurements.json` owns the latest compact per-game/category
  denominators, counts, completeness, maturity distribution, freshness, and
  source-report provenance. It is generated/refreshed from structured archived
  reports and is not the place to hand-edit narrative notes.
- `progress/ledger.json` remains the small work-package/status and runtime-cell
  ledger. Runtime cases should gain a canonical `game_id`/category ID and
  maturity gate but remain separate from category-wide counts.
- `progress_report.py` combines these three inputs. A normal report only reads
  the committed snapshot. A separately named refresh/import command may do
  expensive corpus/archive reads; it must never be triggered just by asking for
  a report. Any refresh writes a new snapshot only after all selected sources
  finish, and records partial/error status instead of silently publishing
  incomplete totals.

### 4. Seed the first category baseline from existing evidence

Do not hand transcribe prose as if it were an exact data source. Build a
read-only, bounded snapshot importer around existing structured reports, then
cross-check its output against documentation:

- Tracks: `track_coverage_report.py`, track source-gap reports, per-family
  archived package reports, and the denominators in
  `docs/simulator-coverage.md` / `docs/conversion-matrix.md`.
- Cars/teams: `vehicle_batch.py` archived family reports, source-gap reports,
  and vehicle package audit outputs. Preserve roots, vehicles, and selectable
  variants as distinct counters.
- Talent/driver metadata: `vehicle_metadata_report.py` and the archived
  `metadata_talent_audit_20261215.json`; distinguish profile files from unique
  driver names and flag duplicates.
- Audio/UI: `audio_ui_inventory.py`, its archive/member scan counts, `.aud`/
  `.sfx` reference totals, and `media_gap_report.py` category counts.
- Other media: `media_gap_report.py`; run the inventory with all archive
  headers/member names (`--max-archives 0`) for a complete baseline, retaining
  failures and scanned-vs-total counts. Its default five-archive sample must
  never be labelled corpus-complete.
- Runtime: normalize current Level 5 breadth tables and other verified runtime
  evidence into per-cell records with level, package/game identity, setup,
  result, date, and evidence. Keep pair-compatibility cells as a different
  experiment kind from single car or track cells.

Reports in `../gtr2-project-archive/` remain evidence artifacts. The repo should
commit compact normalized summaries/provenance, not copied game data or large
generated output. Importers must be deterministic, read-only against source
corpora, and tolerate a missing archive without silently dropping the game.

**Done when:** every imported total reconciles to the source report, each
denominator has provenance, archive sampling is explicit, duplicate/shared
assets are identified, and all not-yet-measured game/category pairs remain
unknown in the output.

### 5. Replace the flat report with an executive report and drill-downs

Keep `python3 progress_report.py` lightweight and suitable for a quick request.
Recommended default order:

1. **Scope:** `N known named source games` (GTR2 excluded), `A present
   independent corpora`, `B games covered through shared/alias corpora`, `C
   confirmed absent corpora`, `D unknown corpus states`, and an explicit
   `open-ended scope: yes/no` marker.
2. **Conversion reach:** counts of games with all required major categories
   inventoried, with complete Level 4 offline packages, with at least one
   verified runtime cell, and fully playable only when the goal's per-game
   gates prove it. Show `x/N` plus `N measured / N total` where some title
   states are unknown. Never award a game-level gate when a required category
   is inapplicable-unknown or denominator-unknown.
3. **Major categories:** for tracks, cars/teams, talent, and session metadata,
   show independently inventoried totals and counts at each verified maturity
   threshold; state how many games have complete denominators in each row.
4. **Other assets:** by media/config category show source counts, reference
   totals, converted/resolved/validated counts when meaningful, and the
   `other/unclassified` remainder.
5. **Attention list:** biggest measured gaps and blockers with evidence links,
   including Level 5 sample failures without confusing them with whole-game
   counts.
6. **Per-game table:** one row per canonical game with corpus state, tracks,
   cars, talent, metadata, other category summary, highest supported project
   gate, and blocker/link. Add `--game <id>` and `--category <id>` detail modes
   so the default does not become an enormous dump.

Use counts and maturity bands rather than a single weighted project score.
Label an aggregate such as “31 of 35 catalogued games have a present corpus”
as corpus reach, not conversion progress. Group percentages only when the unit
and category scope are identical. A game missing tracks from the source is not
`0/0 = complete`; it is either proven not applicable or unknown, with a reason.

## Implementation sequence for the worker

Deliver this as a sequence of reviewable work packages. Each package writes a
small machine-readable artifact or a converter/report improvement, then updates
the compact progress snapshot and mission evidence. Keep source corpora
read-only; large raw inventories and per-file manifests belong in the sibling
evidence archive, while git tracks schemas, compact summaries, tests and docs.

### Package C1 — Freeze scope and collection roots — DONE 2026-12-27

- Reconcile the 35 canonical products against `simulator-inventory.md`,
  `SOURCES.md`, `corpus_paths.py`, `docs/conversion-matrix.md`, and
  `docs/simulator-coverage.md`. Record each title's canonical ID, physical root
  or roots, shared/alias relationship, corpus presence, and whether it is
  independently countable.
- Enumerate top-level and nested source roots without copying data. Include
  loose files, supported MAS/GTR/GTL/BMW members, RAR configuration overlays,
  EXE-embedded resources when a decoder already exposes them, and unreadable or
  unsupported containers as explicit inventory rows. Treat GTR2 only as the
  target/reference corpus.
- Emit `inventory_status` per root (`complete`, `partial`, `unreadable`,
  `unsupported`, `absent`, or `unknown`) and preserve command, timestamp,
  source path relative to the corpus, scanner version and failure counts.
- **Done when:** every canonical title has an explicit root/state record;
  aliases/shared roots do not duplicate an independent corpus denominator;
  no failed or skipped root disappears from the summary.
- **Evidence:** `file_inventory.py scope` wrote
  `progress/file_inventory_scope.json`: 35 products (31 present/4 absent),
  27/27 expected source roots present, one root shared by six products,
  one additional Race07Vanilla alias root, and the F12000/F1CS2000 known
  identical-content pair preserved as two roots in one deduplication group.
  The two open-ended scope records remain explicit and outside the 35-row
  product denominator. Root paths are relative IDs; no absolute user path is
  stored.

### Package C2 — Exhaustive physical-file and archive-member census — DONE 2026-12-27

- Build one deterministic read-only census over all loose files and every
  member of every supported archive. Do not use the default five-archive media
  sample for this package. Record archive container and member counts
  separately; retain archive/member identity, relative path, extension (or no
  extension), size, signature/format probe, and extraction/parse status.
- Include extensionless files and embedded resource tables. Where payload
  decoding is unsupported or unsafe, count the container/member and record the
  reason instead of guessing its contents.
- Compute hashes only where needed to identify byte-identical duplicates and
  shared assets; report both per-title occurrences and deduplicated corpus
  payloads. Never treat archive wrappers and their members as the same unit.
- **Done when:** for each completed root, loose-file counts reconcile to the
  filesystem walk and archive-member counts reconcile to archive readers;
  unknown/failed containers remain visible; repeated runs are byte-stable
  except for declared timestamps.
- **Evidence:** `file_inventory.py scan` physically enumerated all 27 present
  roots: **24 complete / 3 partial / 0 archive-reader errors**. The census has
  242,361 loose file records, 4,364 recognized archive/package wrappers,
  663,273 readable archive file members, 576 archive directory entries, 10
  AXS.GS.0 resource tables and 1,979 embedded-resource records. The 67 opaque
  containers are explicit: Automobilista 60 `.pak`, F12002 2
  InstallShield `.cab` + 1 `.hdr`, and Race07Complete 4 `.gpk`. Independent
  decompression counted **908,189 rows**, exactly matching the unit totals;
  the streamed JSONL.GZ hash matches `progress/file_inventory_summary.json`.
  Evidence:
  `../gtr2-project-archive/conversion-reports/inventory/file_census_20261227.jsonl.gz`
  (15,974,776 bytes compressed). The census lists names/metadata and does not
  extract/read archive payloads. Byte-identical payload hashing is not yet
  performed; the catalog's known F12000/F1CS2000 duplicate relationship
  remains recorded, and other duplicates are not claimed.

### Package C3 — Context-aware exclusive classification

Status: **complete and reconciled (2026-12-27)**. `file_inventory.py
classify` assigns every row in the 908,189-record census one exclusive physical
category or the separate `non_file_directory_entry` unit. The rule set and
compact snapshot live in `progress/file_category_rules.json` and
`progress/file_inventory_classification.json`; the detailed classified census
is archived at
`../gtr2-project-archive/conversion-reports/inventory/classified_file_census_20261227.jsonl.gz`.
The JSONL has 908,189 rows, the category counts sum to 908,189, and its output
SHA-256 is `b5c4bba278a377f98115a483cc3c2e0734aac6d038ce2e7d57eb6b25cfa0418c`.

The resulting counts are: 570,541 geometry/mesh; 206,337 texture/material;
4,707 animation/camera; 585 audio configuration; 19,729 audio media/banks;
15,699 UI/menu; 1,021 video/presentation; 1,120 documentation/localization;
233 replay/telemetry; 44,846 other configuration; 4,410 archive/container
records; 38,383 runtime dependencies; 2 other/unclassified; and 576 archive
directory entries (tracked separately from files). Source roles and logical
content domains remain independent fields. The two unresolved rows are the
proprietary `.tgatest` member and an empty extensionless Audi driver placeholder;
the `.frn` records and context-confirmed visual/runtime/configuration files are
now assigned. The focused
inventory module passed **4/4** tests, including signature-detected BMP, HAT,
replay/user-data, UI, nested archive, Java runtime member, and ASAR header/path
safety cases. Real Automobilista ASAR headers expose 94 file-member rows and 16
directory rows; their payload bytes were not read.

- Implement an ordered classifier using path, archive, references and content
  signatures before extension. Assign every census row exactly one
  `primary_category`, with optional secondary tags. Resolve ambiguous cases
  with fixtures (for example UI BMP versus track texture, sound-bank payload
  versus generic data, embedded config versus archive container).
- Use these top-level physical-file categories: `geometry_mesh`,
  `texture_material`, `animation_camera`, `audio_config`, `audio_media_bank`,
  `ui_menu`, `video_presentation`, `configuration_other`, `archive_container`,
  `runtime_dependency`, `replay_telemetry`, `documentation_localization`, and
  `other_unclassified`. Keep archive members in their semantic category;
  `archive_container` is for wrappers and nested package records.
- Record logical `content_domains` separately (`track`, `vehicle`, `talent`,
  `session_global`, `shared_game`, `runtime`, `unknown`). A referenced GMT may
  be a geometry file associated with a track; it must not become both a
  geometry-file count and a second physical track-file count. Logical layout,
  selectable vehicle, talent-profile and session-metadata denominators remain
  separately counted entities with links to their supporting files.
- Add subtype/format tags without turning every extension into a separate
  progress category. Preserve unknown formats as `other_unclassified` with
  extension, signature, examples and count so new rules can be prioritized.
- **Done when:** category totals sum exactly to census rows for each unit and
  scope; content-domain tags do not inflate physical-file totals; no row is
  double-counted or dropped; classifier fixtures cover
  extensionless, ambiguous, archived, embedded, duplicate and unsupported
  examples.

Verified: totals reconcile exactly and focused fixtures cover the principal
precedence decisions. Duplicate physical payload hashing remains deferred; the
census retains archive-member identity and does not claim payload deduplication.

### Package C4 — Category contracts, denominators and conversion evidence

Progress 2026-12-27: `progress_sync.py` now imports the exclusive physical-file
classification into separate per-product inventory views keyed by source-root
membership. It carries each view's source-root IDs, shared-root annotations,
classification/rule hashes and completeness status (`complete` or
`partial_nested_opaque`). Every observed physical record is partitioned into
`not_assessed` for conversion until category-specific converter evidence is
connected. A zero-record category has `unknown` applicability with an
explanation, not an assumed not-applicable state. Shared source roots are reused
in product views and must not be summed as unique project assets. The top-level
`file_inventory_snapshot` retains whole-census totals separately from logical
track/car/talent metrics. Archive members, embedded resources and linked logical
entities remain distinct units; normalization of other conversion evidence is
still open.

**Separate C4 follow-on work:** physical inventory and category
denominators are present, but conversion outcomes remain entirely
`not_assessed`. The current source reports use package-, layout-, vehicle-,
reference-, and runtime-specific units; they do not provide a common
`(source_root, relative_path) → outcome` record that can safely join every
physical file row. Do not infer file conversion from package counts or runtime
samples. C4 can proceed when converters or audited reports export stable source
record identities and exclusive outcome states; begin with one measurable
category (geometry or active texture references), validate its join and
conservation, then extend adapters by category. This is a separate reporting
integration gap; it does not block C1–C3 file categorization or per-category
inventory reporting, and it is not evidence that source assets failed conversion.

The detailed execution plan for C4 outcome tracking is now maintained in
[Category completion tracking](category-completion-tracking-plan.md). It defines
assessment coverage separately from conversion completion and starts with an
exact-identity geometry pilot before widening the adapters.

- For each category, define the progress unit and applicable title/root scope.
  Examples: selectable vehicle descriptor, layout, talent profile, session
  record, mesh member, active texture reference, animation asset, audio map,
  resolved audio reference, UI file, video file, config record, archive member.
  Do not substitute physical file counts for logical content counts.
- Keep two views linked but separate: physical-file inventory by exclusive
  `primary_category`, and logical conversion work by entity/category
  (tracks/layouts, selectable vehicles, talent profiles, session/global
  metadata). Report cross-domain asset references as dependencies, not as
  extra converted entities.
- Normalize existing vehicle, track, talent, metadata, audio/UI, media and
  runtime reports into per-title/category measurements with provenance. Reuse
  audited family reports; do not rerun conversions just to rebuild counts.
  Run all-archive media inventory where the current evidence is sampled, and
  full dependency closure only where the metric is reference-based.
- Record applicability and inventory completeness separately from conversion
  state. Per-unit states must partition the denominator into verified maturity
  or explicit `source_invalid`, `source_missing`, `blocked`, and
  `not_assessed` outcomes. If evidence is unavailable, record `unknown` and
  its reconsideration condition rather than zero.
- Keep non-convertible but important categories (for example UI/video/runtime
  dependencies) reportable with inventory, parser/decoder, packaging/wiring,
  and target-integration outcomes; do not force them into track/car levels.
- **Done when:** every reported number has a unit, scope, completeness state,
  source evidence and timestamp; category-specific totals reconcile; runtime
  samples stay separate from corpus-wide maturity.

### Package C5 — Progress snapshot and report drill-downs

Status: **implemented for the exhaustive physical inventory baseline**. The
default report shows category coverage and the unique-root census separately;
`--game`/`--category` filters share the same committed measurements in text,
Markdown and JSON. Product rows carry units, roots, hashes and complete/partial
state. The two unresolved records remain visible in the default report. Existing
logical conversion outcomes still have their earlier, category-specific
coverage and denominator limits; this package does not claim those gaps closed.

Progress 2026-12-27: text/Markdown per-game inventory detail prints the
inventory unit, source-root IDs and reused shared-root IDs alongside its
completeness status. JSON now applies `--game` and `--category` to detailed
measurement rows while retaining aggregate census totals and records its filters.
The focused progress-report test checks partial/shared-root text detail and JSON
filter preservation; report input validation and live filtered text/JSON output
were checked. The default text report also labels the two `other_unclassified`
records as inventory debt and points to the dated census for review. Broader C5
coverage/JSON agreement remains open.

- Extend `progress/catalog.json` with canonical category definitions and
  per-title applicability. Extend `progress/measurements.json` with inventory
  totals, classified totals, unresolved counts, category-specific conversion
  outcomes, completeness and provenance. Keep `progress/ledger.json` for work
  and runtime cases.
- Add `--category` detail for all defined categories and `--game` detail for
  all category rows. The default report should show measured/total title
  coverage per category, the major conversion gates, sampled/unknown warnings,
  and the highest-value unresolved inventory debt without dumping every file.
  Provide machine-readable JSON/Markdown details for audits.
- The report command must read committed snapshots only. A separately invoked
  refresh command may scan corpora; it must write atomically only after selected
  scans complete and preserve partial failure states.
- **Done when:** text, JSON and Markdown views agree; category filters expose
  the same underlying measurements; a sampled or partial report can never
  appear complete; refresh failure cannot replace the last good snapshot.

### Package C6 — Reconciliation guards and corpus acceptance

Progress 2026-12-27: `load_measurements()` rejects malformed physical inventory
snapshots, enforces census count conservation across category counts and
separately identified archive-directory entries, and validates source report/rule
SHA-256 values plus source generation timestamp. A focused regression accepts a
reconciled provenance fixture and rejects count, digest, and status mismatches. It also requires
`classified_with_unresolved` exactly when the `other_unclassified` count is
nonzero. The importer rejects duplicate or unknown product-root references and
marks a per-product view complete only when every root is explicitly complete;
missing scan status is partial. It also emits explicit zero-count rows for all
physical inventory categories whenever a product has root scan evidence: zero
on a complete root means measured zero, while zero on a partial or status-missing
root remains partial rather than implying absence. Focused fixtures cover
duplicate roots, missing root status, and complete/partial zero rows. Per-title
applicability is separate: observed category records establish `applicable`,
while a zero count stays `unknown` with a reason because absence does not prove
non-applicability. The measurement loader guards this relationship and text
detail prints it. Per-product record counts must be nonnegative integers, and
unknown applicability requires a nonblank reason. Broader C6 reconciliation
guards remain open. Physical-file conversion assessments now explicitly assign
every counted record to `not_assessed`; `load_measurements()` verifies the
state-count partition sums to the physical denominator, and text detail shows
the partition and its unit. This states that inventory is not conversion
evidence; it does not promote any physical record to a conversion result.
The importer now also reconciles each complete source root: physical census
records are `loose_files + archive_members + archive_directories +
embedded_resources`. Archive-container and unsupported-container counts are
subsets/annotations of loose files and are not added again. All 24 complete
roots reconcile; Automobilista, F12002 and Race07Complete remain partial because
opaque nested packages prevent complete member enumeration.
The scan-summary importer also rejects empty or duplicate root IDs so one row
cannot silently replace another root's status or counts. Scope roots are also
unique, and scan/classification root IDs outside the declared scope are rejected
instead of silently ignored or detached from the census.

- Add quick-tier guards for: unique canonical title IDs; target exclusion;
  shared-root de-duplication; every physical census row classified once;
  archive wrapper/member unit separation; count conservation; no-extension and
  unsupported rows retained; applicability versus zero; unknown versus absent;
  partial/sampled evidence labels; per-category state partition and monotone
  maturity counts; mixed-unit aggregate rejection; provenance/freshness.
- Inspect rendered reports for at least one independently present corpus,
  shared/alias title, absent corpus, title with mature cars and tracks, and
  title with a known unresolved asset category. Include one archive-heavy
  legacy title and one title with EXE-embedded resources in the census/classifier
  validation set.
  2026-12-27 report review covered Sports Car GT (present independent, complete
  root with 68 archive containers/16,155 members), Race 07 (shared source-root
  provenance), ARCA Sim Racing (absent; category unknown/not measured), F1 2001
  (100% tracks/cars proxy and complete geometry inventory), and Automobilista
  (83 unclassified records, 1,274 embedded resources, partial due opaque nested
  packages). The census root summary and filtered detail agreed on these states.
  The planned monotone per-entity maturity-count guard is not implementable from
  the current `progress/conversion_maturity.json`: it stores only one level and
  an optional partial flag per product/category (or inheritance), not entity
  counts by state. Do not derive a distribution from those aggregate levels;
  add the guard when source-denominated maturity distributions are normalized.
- **Done when:** every complete corpus reconciles end-to-end from source roots
  through census, classification, normalized measurement and report; known
  incomplete corpora clearly state why and what remains.

### Package C7 — Publish the workflow and maintain it

Progress 2026-12-27: `docs/progress-reporting.md` now gives the repeatable
scope → census → classification → quick-test → measurement-refresh → report
review sequence and documents opaque packages, shared roots, classification
debt and unit boundaries. `FEATURES.md`, this plan and `knowledge/INDEX.md`
describe the new file categories and user-facing filters; `CHANGES.md` records
the verified inventory result. The protocol retains the prior sampled media
report as historical conversion evidence and makes the exhaustive census a
separate current inventory.

- Update `progress-reporting.md`, this plan, `knowledge/INDEX.md`,
  `docs/current-mission.md`, `FEATURES.md`, and changelog when behavior lands.
  Keep `SOURCES.md` as the source-root and licensing inventory, not a dump of
  every file. Archive detailed scan manifests and link compact summaries.
- Add a repeatable refresh/review procedure: run inventory, inspect failed
  roots and unclassified rows, review rule changes, refresh measurements,
  inspect report output, and record new evidence. Keep report scope open-ended
  as new simulators or source trees are discovered.
- **Done when:** a later contributor can regenerate, audit and extend the
  inventory without re-deriving category semantics; all category claims link
  to a dated source/evidence report.

Continue autonomously through every independent phase and useful fallback.
If one category's denominator cannot be measured, keep that category explicitly
unknown while finishing the game catalog, other categories, report layout,
tests, and docs. Do not stop after the first obstacle or ask the user to choose
routine schema details; use the evidence and rules above and record decisions.

## Final acceptance

- GTR2 is absent from all source-game totals and remains clearly identified as
  the target reference.
- The top-level game count is backed by unique canonical title IDs and
  explicitly distinguishes known named games from open-ended lineage scope.
- Every major category reports a meaningful unit, source denominator or
  unknown, applicability, measurement completeness, stage counts, and evidence.
- Minor file/media categories reconcile to the exhaustive classified inventory;
  unclassified members stay visible.
- Shared aliases, duplicated installs, shared assets, absent corpora, invalid
  source assets, and representative runtime samples cannot inflate progress.
- The output answers “what is covered, how many, at what maturity, what remains,
  and what evidence supports it?” without manufacturing a global percentage.
