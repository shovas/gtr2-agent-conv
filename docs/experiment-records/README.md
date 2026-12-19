# Research experiment records

Use one JSON file per bounded experiment: `EXP-<date>-<short-topic>.json`.
The file is the compact index of the question, competing explanations,
discriminating design, resource ceiling, measured observations, confidence,
decision and conditions for reconsideration. Link detailed reports, guidance,
commits and work units instead of copying their full contents.

Keep the research method and worker-facing instructions in Markdown. Use the
JSON record for evolving experiment state and measured outcomes. Do not create
a record for every exploratory thought: use one when competing explanations
and a planned discriminator can prevent repeated or inconclusive work. Keep
one writer per experiment file; Git history preserves edits. There is no
separate central registry to update.

List records with `rg --files docs/experiment-records | sort`.

## Record fields

- `schema_version`, `id`, `title`, `status`, and `outcome` identify the record
  and distinguish its lifecycle from what the evidence supports.
- `question`, `hypotheses`, `predictions`, and `discriminator` state what is
  uncertain and how the alternatives can be told apart.
- `resource_ceiling` bounds layouts/cases, variants, time or attempts, and
  runtime use before work starts.
- `observations`, `confidence`, `limitations`, and `decision` record results
  and their practical interpretation, including negative or mixed results.
- `reconsider_if` says what new evidence would justify another attempt.
- `links` points to exact reports, commits, guidance and work units. Preserve
  the evidence source's actual status; a new record cannot resolve an open
  handoff or imply that an experiment was independently reviewed.

Use `planned`, `running`, `complete`, or `stopped` for `status`; use
`supported`, `refuted`, `mixed`, `inconclusive`, or `not_run` for `outcome`.
For retrospective records, say when an original time/attempt ceiling was not
recorded instead of inventing one after the fact.

The G110 record is a retrospective pilot. It organizes an already completed
experiment and does not claim new measurements. Its test is whether the
fields capture the real trade-off and make the result easier to find without
duplicating its report or worker prompt.
