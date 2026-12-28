# Progress reporting protocol

The hierarchical report organizes evidence by canonical source game and content
category. GTR2 is the target and is excluded from the 35 currently identified
source products. The isiMotor lineage and some bundled expansion scope remain
open ended, so this is a known-title catalog, not a closed count of every game.

## Commands

```sh
python3 progress_report.py
python3 progress_report.py --format markdown
python3 progress_report.py --format json
python3 progress_report.py --format json --game f12001
python3 progress_report.py --game f12001
python3 progress_report.py --category tracks
python3 progress_report.py --category geometry_mesh
python3 progress_report.py --game f12001 --category cars
python3 progress_report.py --game ams --category other_unclassified
python3 progress_report.py --check
python3 file_inventory.py scope
python3 file_inventory.py scan
python3 file_inventory.py classify
python3 progress_sync.py --dry-run
python3 progress_sync.py
```

`progress_report.py` reads the compact snapshot and ledger only; it does not
walk game corpora. `progress_sync.py` refreshes measurements from structured
reports in `../gtr2-project-archive/conversion-reports/`. Its optional
`--scan-media` walks loose files and all archive member names for each distinct
local source corpus; use it as a deliberate, potentially slow inventory job,
not as part of an ordinary report request. Before it, review
`docs/resource-limits.md`, `ulimit -a`, and `df -h "${TMPDIR:-/tmp}"` and run
with low priority on the shared corpus mount. The committed baseline uses
existing media evidence that completely counted loose files but sampled up to
five archives per title (titles with fewer archives are complete). Each sampled
result says `sampled_archives`; it is not a complete archive-member inventory.

### Exhaustive physical-file census

`file_inventory.py` adds a separate physical-file view for every present source
root. It inventories loose files, readable archive member names, embedded
resource records and unsupported package wrappers without extracting source
payloads. `progress/file_category_rules.json` assigns one exclusive category
and separate logical content-domain/source-role annotations. The 2026-12-27
census contains 908,189 records across 27 roots; category counts include 2
records that remain `other_unclassified`: F1C's `PP916976.TGATEST` member and
one zero-byte extensionless Audi R8 file named `audi_r8_hpdriver`.
`PP916976.TGATEST` is in
`F1C/SeasonData/Circuits/Austria/Austriamap.mas` (MAS type 3, member type 20);
its TGA-like header says 124×256×32-bit but the payload has only 6,944 pixel
bytes instead of 126,976. The extension/type signal suggests an image-family
resource, but the truncated/inconsistent payload does not establish a valid
texture or test-file purpose, so the inventory leaves it unclassified. Electron
ASAR member names are
indexed from bounded JSON headers without reading member payloads. The remaining
opaque set is 60 Chromium `.pak`, four Race 07 `.gpk`, two InstallShield `.cab`
and one `.hdr`; these leave Automobilista, Race07Complete and F12002 roots
partial. Its status is
`classified_with_unresolved`: discovered records reconcile, while taxonomy
debt remains visible.

Run a deliberate refresh in this order:

```sh
python3 file_inventory.py scope
python3 file_inventory.py scan
# Review progress/file_inventory_summary.json for all roots, errors, opaque
# wrappers and count conservation before continuing.
python3 file_inventory.py classify
# Review progress/file_inventory_classification.json and the unclassified
# extension/signature examples in the archived classified census.
python3 run_tests.py --mode quick
python3 progress_sync.py
python3 progress_report.py --check
python3 progress_report.py
python3 progress_report.py --game ams --category other_unclassified
python3 progress_report.py --format markdown --category geometry_mesh
python3 progress_report.py --format json --game ams --category other_unclassified
```

Scope, scan and classify accept explicit output paths. Detailed JSONL evidence
is stored under `../gtr2-project-archive/conversion-reports/inventory/`. The
scan reads source roots and archive indexes without extraction. Review partial
roots before interpreting a category as complete. Per-product measurements
reuse shared source roots; those rows are title views and must not be summed as
unique project-wide files. Physical file records are inventory units, not
car/layout denominators or proof of conversion, installation or runtime
acceptance. Until category-specific converter evidence is connected, each
observed file record is placed in an explicit `not_assessed` conversion bucket;
this reports assessment debt, not a failed conversion. A category with no
observed records has unknown applicability and is not rendered as a zero
denominator.

The physical-file census table includes `Records`, `Assessed`, `Assessment %`,
and `Verified completion %` for each physical category. Assessment percentage
counts records that have a linked conversion outcome. Verified completion is
left as `Not measured` until the full category denominator has accepted outcome
evidence; it is not calculated by treating unassessed records as incomplete.
For project-wide assessment, a root contributes only when a validated snapshot
exactly matches that root's category census denominator. Root scopes can name
both `archive_relative_paths` and `loose_relative_paths`; the sync importer
joins archived member IDs and exact `root|loose|relative-path` IDs, preserving
mixed roots without dropping loose-file records. Pure-loose roots are valid
scopes as well and are labeled by their loose-file count. Nested or partial
scopes are shown separately and do not enter the global numerator. Exact root
scopes are deduplicated by root ID even when products reuse the root. JSON
output exposes the assessment and exact-scope roots under `category_progress`,
with null completion values until full denominator coverage exists. A
zero-record category has no assessment denominator and displays a dash.

The implementation plan for adding identity-linked outcomes and category
completion gates is [Category completion tracking](category-completion-tracking-plan.md).
`progress_outcomes.py` provides validated exact joins plus atomic versioned
snapshot write/load helpers. `progress_sync.py` verifies persisted scopes
against the retained census and report hashes. Text/Markdown/JSON show the
available evidence as a bounded scope row. Global assessment includes only
exactly covered root/category denominators, while category completion remains
unmeasured until the project-wide denominator is covered.

## What the report means

### Project completion proxy

The first high-level score intentionally uses broad conversion-maturity buckets
to answer “how far along are we?” It counts a source product as fully converted
when both **tracks** and **cars** are Level 4 (offline package validation) in
`docs/conversion-matrix.md`. The project percentage is that count divided by the
35 currently named products, with GTR2 excluded. Runtime Level 5/6 does not add
points. Absent-corpus titles score 0 until the corpus and conversion are
measured.

For category scores, matrix Levels 0–4 map to 0%, 25%, 50%, 75%, and 100%.
Categories explicitly marked “partial” at Level 4 are scored 75%. Each product
score is the equal-weight mean of tracks and cars. The report groups products
into 100%, 75–99%, 50–74%, 25–49%, 1–24%, and 0% bins and names each product in
the detailed section. Race 07 shared products inherit the Race 07 family score;
the aggregate still counts each named product because the user-facing question
is how many games/products are complete.

This is a coarse progress proxy, not a claim that every asset in a game has been
converted. It currently omits talent, session metadata, minor asset categories,
full corpus breadth, and runtime playability from the score. Their detailed
measurements remain visible below and in the existing report sections. The
machine-readable scoring snapshot is `progress/conversion_maturity.json`; it is
manually reconciled to the current conversion matrix and must be updated when
matrix maturity changes.

- **Scope and corpus availability** count canonical named products, standalone
  games versus expansions, and independent/shared/absent corpus states. Shared
  Race 07 expansion rows point to the family corpus; absent corpora are not
  conversion failures. F1CS 2000 is a named product whose content is separately
  documented as identical to F1 2000, so its content must not be treated as a
  second unique asset corpus in future aggregate metrics.
- **Tracks** distinguish source layout counts and config readiness from
  generated layout report entries and converted/copied/failed mesh-member
  counts. Archive-native source configs are counted from their title-specific
  conversion inventories when the broad loose-config scan cannot see them:
  SCGT uses SCN4 layouts and NT2004 uses RAR-overlay event layouts. Their
  direct/fallback config-readiness fields remain unknown because the loose
  source-gap report does not measure those archive-backed paths. A failed mesh
  member is not a failed layout.
- **Cars** retain source `.veh` counts, batch-seen and converted descriptors,
  package/mesh failures, and unresolved references as separately named fields.
  The report computes converted/seen only within matching archived batch
  descriptors and labels that subset. Different fields have different units;
  do not combine them into a percentage.
- **Talent** counts profile files and validity. Unique people remain unknown
  until identities are deduplicated.
- **Session metadata** is explicitly unknown until a stable, independently
  measured denominator is available.
- **Other assets** include geometry, textures/materials, animation, audio
  configuration and media, UI/menus, video, configs/archives, and unclassified
  extensions. Media-gap classes are based on extensions, not semantic usage.
  Their loose-file counts and archive-member samples are labeled separately.
- **Runtime cells** remain sampled PASS/FAIL/BLOCKED/etc. evidence from the
  ledger. They mix cars, tracks, and pairs and do not measure whole-game
  acceptance or playability. The displayed PASS share describes those mixed
  sample cells only.
- Detailed category inventories retain their distinct units and uncertainty;
  they do not feed the coarse top-line proxy until comparable category maturity
  is recorded in `progress/conversion_maturity.json`.
- Physical-file completion tracking follows category-specific units and gates;
  see [Category completion tracking](category-completion-tracking-plan.md).

## Data ownership and refresh

- `progress/catalog.json`: stable game/product IDs, known scope, shared or
  duplicate corpus relationships, source roots, target exclusion, and category
  definitions. Update it only with source evidence and preserve open-ended scope.
- `progress/measurements.json`: generated normalized snapshot. Do not hand-edit
  values; rerun `progress_sync.py` after source reports or catalog mapping
  changes. The snapshot records SHA-256 provenance for each imported report.
- `progress/ledger.json`: concise work statuses and latest runtime sample cells.
  Update a stable runtime cell to its latest result and retain attempt history in
  its durable evidence report. Keep evidence links relative where possible.
- `docs/current-mission.md`, `docs/conversion-matrix.md`, and
  `docs/simulator-coverage.md` remain authoritative for work order, verified
  conversion maturity, and corpus reconciliation respectively. The report
  summarizes their structured evidence; it does not replace them.

After changing a catalog mapping, report adapter, or ledger schema, run the
targeted progress tests and `python3 progress_report.py --check`. Inspect a
default report and at least one filtered report. Refresh only after tests pass.
If a source report is absent or malformed, preserve an explicit warning/unknown
instead of silently inserting zero. Refresh the ledger date after substantive
ledger edits.
