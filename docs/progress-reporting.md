# Progress reporting protocol

The progress ledger is `progress/ledger.json`; generate a current report with:

```sh
python3 progress_report.py
python3 progress_report.py --format markdown
python3 progress_report.py --format json
python3 progress_report.py --check
```

The ledger is a compact reporting layer for explicitly tracked work and runtime
samples. It does not replace `docs/current-mission.md` (authoritative plan and
verified status), `docs/conversion-matrix.md` (content maturity evidence), or
`docs/simulator-coverage.md` (source corpus reconciliation). Those remain the
source records; ledger entries link to them or to archived runtime evidence.

## Measures and boundaries

- **Work status** is counted by item: `todo`, `in_progress`, `blocked`, `done`,
  or `deferred`. Status counts describe only ledger entries.
- **Scoped completion** is `sum(scope.done) / sum(scope.total)` for entries with
  explicit integer denominators, grouped by identical unit. Different units
  are never combined. The report labels each unit total and number of scoped
  entries. A null scope is unknown, not zero. Never enter a guessed denominator
  to make a percentage available.
- **Runtime cells** are sampled car, track, or car-track pair outcomes. Latest
  result is one of `PASS`, `FAIL`, `BLOCKED`, `NOT_RUN`, or `INCONCLUSIVE`.
  PASS/FAIL/INCONCLUSIVE require a durable evidence path. Runtime counts are
  not a percentage of corpus items and are not automatically maturity levels.
  The optional PASS share divides PASS by resolved PASS/FAIL/INCONCLUSIVE sample
  records; because this snapshot mixes cell types, it is only a quick sample
  summary and not a comparable or corpus-wide success rate.
- **Simulator inventory coverage** may report a complete reconciliation of the
  declared list (including aliases and absent corpora) while conversion
  coverage is still incomplete. It must not be presented as project completion.
- No combined overall project percentage is emitted. Offline package maturity,
  runtime acceptance, source-corpus availability, and playability have different
  denominators and must remain separate.

## Update procedure

1. After a verified, logically coherent change, update the authoritative mission
   or matrix first and preserve its evidence/provenance.
2. Update the ledger in the same change when a tracked item changes status, a
   measured denominator changes, or a runtime cell receives a new result. Keep
   stable IDs; edit the existing runtime cell for a new latest result and retain
   the attempt history in the evidence source.
3. Use repository-relative evidence paths where possible. Evidence can be under
   `../gtr2-project-archive/`; do not copy game data or binaries into this repo.
4. Do not mark work `done` because a converter exists or a test passes. Use the
   task's documented done-when criterion. `blocked` requires a reason and
   reconsider condition in the authoritative mission, linked by the evidence
   field. `deferred` means intentionally not active, not failed.
5. Run `python3 progress_report.py --check` and inspect text/Markdown output
   after ledger edits. The CLI validates identifiers, states, evidence shape,
   and scoped counts; it deliberately does not validate external evidence
   existence because archived evidence may live outside this checkout.
6. Refresh the `updated_at` date on every substantive ledger edit. A report is a
   snapshot; cite its date when copying numbers elsewhere.

## Initial snapshot

The requested hierarchical game/category reporting redesign is planned in
[`progress-reporting-hierarchy-plan.md`](progress-reporting-hierarchy-plan.md).
Until that plan is implemented, read the 35/35 ledger figure only as declared
simulator-entry reconciliation, not as a project conversion rate.

The initial ledger records the 35-entry declared simulator reconciliation and
current open project-wide measurement/runtime work. Its scoped **35/35** figure
means all declared inventory entries have a corpus/alias/absence classification;
it does not mean 100% of content is converted. The runtime list captures the
latest measured Wave 1/Wave 2 samples and the four Kroger car-track pair checks
available on 2026-12-26. Missing source-content denominators remain unreported
until independently measured.

## Schema

Each work item has a stable `id`, title, state, optional `scope` (`done`,
`total`, unit), and evidence links. Runtime cells have stable IDs, simulator,
kind, latest result, and evidence. `progress_report.py` owns validation and
aggregation; the JSON file is the editable data source. Add a new metric only
when it has a clear unit, denominator, evidence source, and update rule.
