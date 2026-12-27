# Plan: hierarchical ISIMotor-to-GTR2 progress report

Status: **BASELINE IMPLEMENTED 2026-12-26; measurement coverage remains partial.**
The catalog, evidence snapshot importer, hierarchical report, category/game
filters, protocol, and focused validation are in place. The initial baseline
deliberately retains known limits: media archive members are sampled (up to five
archives per title in the archived report); unique talent identities and
session-metadata denominators are unknown; no maturity-level distribution is
claimed; and the 35-title catalog remains open-ended. A coarse project
completion proxy has since been added: equal-weight tracks/cars maturity with
Level 4 as the complete category gate, alongside per-product completion bins.
Its deliberate limitations are documented in `docs/progress-reporting.md`.

Implemented files: `progress/catalog.json`, `progress/conversion_maturity.json`,
`progress/measurements.json`, `progress/ledger.json`, `progress_sync.py`, and
`progress_report.py`. `python3 progress_report.py --check` validates the
committed inputs. The maturity proxy is 15/35 products (42.86%) at 100%; 16
products are in the 75–99% bin and four absent-corpus titles are at 0%.

## Implementation record and remaining work

- **Catalog:** 35 named products are represented (31 standalone, 4 expansion
  products), with GTR2 separate, 26 independent corpus roots, 5 shared Race 07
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
  classes are imported. Existing media baseline counts every loose file but
  samples up to five archives per title. The optional `--scan-media` full scan
  path is implemented but was not run for this baseline. Extension classes are
  not yet context-aware and should not be read as installed/converted counts.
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
| Configurations and archives | MAS/GTR/GTL/BMW archives and non-major config formats | containers/members, parsed formats, unsupported members; do not add these counts to cars/tracks |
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

1. **Catalog reconciliation.** Inspect AGENTS/inventory/coverage/SOURCES,
   resolve aliases, grouped entries, known absent titles, and the GTR2 target.
   Add schema and consistency tests before inserting the corrected game count.
2. **Taxonomy and metric contract.** Add machine-readable definitions for major
   and minor categories, unit semantics, applicability, source completeness,
   shared/duplicate policy, level crosswalk, and count invariants.
3. **Structured baseline import.** Read existing report JSON and conduct the
   non-destructive exhaustive extension/member inventory where current
   snapshots are sampled. Reconcile records to game identities and category
   denominators. Keep archive outputs outside git; commit compact snapshots.
4. **Report renderer.** Add default executive text, Markdown detail, JSON API,
   per-game/category selectors, freshness/completeness indicators, and
   category-specific metrics. Keep runtime smoke and pair outcomes separate.
5. **Guards.** Test duplicate game IDs, target excluded from game totals,
   aliases not double-counting, absent-vs-zero, unknown applicability,
   partial denominator labels, category count reconciliation, monotone maturity
   counts, mixed-unit aggregation rejection, and stale/sample evidence flags.
6. **Documentation reconciliation.** Update this plan to implemented status,
   progress-report protocol, `FEATURES.md`, `knowledge/INDEX.md`, current
   mission, and changelog. Ensure old `35/35` wording is either validated as a
   game catalog fact or clearly renamed to declared-entry reconciliation.
7. **Run scoped tests and inspect real reports.** Read `docs/testing-protocol.md`
   first, use quick-first/risk-based tiers, inspect text/Markdown/JSON output,
   and verify it against at least one present corpus, one alias/shared-corpus
   game, one absent-corpus game, one game with mature car+track data, and a
   game with an unresolved asset category. Commit one coherent, verified
   change at a time.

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
