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
python3 progress_report.py --game f12001
python3 progress_report.py --category tracks
python3 progress_report.py --game f12001 --category cars
python3 progress_report.py --check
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

## What the report means

- **Scope and corpus availability** count canonical named products, standalone
  games versus expansions, and independent/shared/absent corpus states. Shared
  Race 07 expansion rows point to the family corpus; absent corpora are not
  conversion failures. F1CS 2000 is a named product whose content is separately
  documented as identical to F1 2000, so its content must not be treated as a
  second unique asset corpus in future aggregate metrics.
- **Tracks** distinguish source layout counts and config readiness from
  generated layout report entries and converted/copied/failed mesh-member
  counts. A failed mesh member is not a failed layout.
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
- No blended overall completion percentage is calculated. Unknown is not zero,
  and scope inventory reconciliation is not conversion progress.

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
