# AGENTS.md

## Scope
ISIMotor-lineage games (rFactor, Race 07, GSC, BMW M3 Challenge, Automobilista,
etc.) → **GTR2** conversion scripts. Agent-driven research project (`README.md`);
keep tooling lightweight and document additions here.

## Current mission
See `docs/current-mission.md` (the full plan with verified facts,
measured reality, per-workstream status/verified/next steps/done-when,
identified problems, and operating rules; acceleration prompt
sequence: differential analysis → wedge isolation → sky confirmation
→ race measurement → documentation).

## Git tracking
Automatically Git commit each successful, verified, logically coherent change using your best judgment. Use concise, descriptive commit messages. Exclude unrelated changes, temporary artifacts, and secrets. No user approval is required for commits. **Never `git push` automatically. Never `git push` based on an earlier/previous push approval — each push requires a fresh explicit user prompt in the current conversation for the exact current HEAD/range.** A push approval is consumed by a failed check or by any later change (fixes, scrubs, history rewrites, new commits): after remediation, report the new ready state and wait for a new explicit push prompt. Instructions to fix/scrub/rewrite/commit never authorize a push by themselves. Commits may be automatic; pushes are not. **Git push protocol:** on an explicit user request to push or "run git push protocol" (for that request only, and only while HEAD/range still match that prompt), run `python3 pre_push_check.py` first; only `git push` if it passes. Do not push on check failures, and do not push later fixes under an old prompt. On success, report the check result, number of commits pushed, ref range, and remote/branch.

## Commands
- **Before any test run read `docs/testing-protocol.md`** (tiers, sampling, budgets).
- Tests: `python3 run_tests.py --mode quick|normal|full` (default normal; `--list`
  tiers, `--coverage` optional). Plain suite: `python3 -m unittest discover -s tests -v`.
- Pre-push: `python3 pre_push_check.py` must pass (allowlists `shovas` + noreply email).
- Tools: `mas_tool.py`, `isi_crypt.py`, `isi_gm_crypt.py`, `gsc_exe_tool.py`,
  `jca_crypt.py`, `gmt_tool.py`/`gmt_format.py`, `gmt_layout.py`/`gmt_semantic.py`,
  `mts_format.py`, `race_gmt.py`, `phs_tool.py`, `rf1_to_gtr2.py`/`gtl_to_gtr2.py`,
  `text_convert.py`, `simbin_text_tool.py`, `simbin_events_tool.py`,
  `ghost_align.py`, `gzip_simbin_tool.py`, `fxm_tool.py`, `media_tool.py`,
  `anm_format.py`, `vrl_to_gmt.py`, `gtr1_to_gmt.py`, `batch_convert.py`,
  `validate_conversion.py`, `corpus_diff.py`, `validate_materials.py`,
  `conversion_status.py`, `runtime_sandbox.py`. Usage: `FEATURES.md`.

## Key locations
All `../` game installs are **read-only references**: never copy game data,
binaries, or third-party code into this repo. Verification uses an isolated
sandbox (`runtime_sandbox.py`); see `docs/wine-runtime-guide.md`.
- Reference corpora may be siblings of `project/` (`../GTR2Steam`) or gathered
  under `../isimotor/` (`../isimotor/GTR2Steam`); `corpus_paths.CORPUS_ROOT`
  resolves both for tests and stock-template lookups. Never symlink or copy
  game data to bridge layouts.
- Scratch runtime sandboxes: **never assemble from reference folders via
  symlinks**; check disk space, then copy the whole source folder into scratch
  (TMPDIR/named scratch), keep read-only sources untouched.
- Quick per-folder index: `docs/corpus-reference.md`.
- Per-folder facts, counts, licensing and reuse caveats: `knowledge/SOURCES.md`.
- Read `../rfactortools/` before implementing conversions (reference API);
  `../GTR2Steam/` is the target-format reference; `../RF1Vanilla/`,
  `../GTLSteam/`, `../Race07Complete/` are primary sources.
- `../legacy/` and `../old-tmp-files/` are prior-attempt scratch (dead paths,
  missing imports): reference only; do not copy outputs back into git.
- TMPDIR (`$HOME/tmp`, prefer `$HOME/tmp/opencode`) is disposable scratch; after
  24h grace, stage our unneeded files into a `$TMPDIR/*.deleteme` dir (e.g.
  `mktemp -d -p "$TMPDIR" XXXX.deleteme`) and instruct the end user to review/delete
  at their leisure. Keep long-term artifacts in named `../` folders, not TMPDIR.
  See `docs/tmpdir-policy.md`.

## Documentation
Maintain accurate, concise, user-oriented Markdown; document verified reality
(implemented / experimental / partial / unsupported / planned), keep claims
consistent across files, preserve history, append changelog entries newest-first
with `YYYY-MM-DD HH:MM:SS ±HHMM`; omit housekeeping from the changelog unless
user-meaningful. Documentation accuracy completes a task.
- `CHANGES.md`: release-note-ready user-visible changes.
- `FEATURES.md`: brief user-facing value; no implementation detail.
- `CAPABILITIES.md`: technical scope, limits, prerequisites.
- `DEPENDENCIES.md`: external tools/versions/install/config, required vs optional.
- `docs/format-findings.md`: verified format/RE findings (check first for similar
  formats). Log: `docs/open-issues-research.md`; techniques:
  `docs/reverse-engineering-playbook.md`; negatives:
  `docs/negative-results-index.md`; runtime: `docs/runtime-validation.md`,
  `docs/wine-runtime-guide.md`; tests: `docs/testing-protocol.md`.

## Reference knowledge
Persistent memory in `knowledge/`: `INDEX.md` (topic/keyword discovery),
`SUMMARY.md` (verified state), `SOURCES.md` (source inventory), `topics/`
(details + exact source locations), `CHANGELOG.md`.
At the start of substantive tasks consult `knowledge/INDEX.md`, identify direct
and adjacent topics, read topic docs, then original sources for authoritative
detail — never rely solely on summaries when originals exist. Use targeted
search/partial reads; record new findings, stale claims, and exact retrieval
context (paths, sections, symbols, offsets). Distinguish source facts from
interpretation and experiments; report actual examination depth. Keep AGENTS.md
≤8 KiB and indexes ≤16 KiB; split detail into `topics/`.

## Research and working method
Own problems autonomously from investigation to verified result. Decompose into
testable parts; form competing hypotheses and discriminating experiments.
Research existing solutions (web, GitHub, docs, open source, papers, Linux
tools). Use scripts/instrumentation; prefer deterministic reusable procedures
and encode successful reasoning as executable logic. Verify with tests,
measurements and independent evidence; distinguish facts, inferences, unknowns.
Persist until verified or genuinely blocked, then report exact blockers. Use
bounded adaptive search (bisection/bracketed optimization, ~1% tolerance),
record bounds and best result. Prefer simple, robust, maintainable solutions.

## Testing
Recurring automation supports `--mode quick|normal|full` (default normal),
independently runnable and nested without duplicate execution:
- Quick (measured 2026-12-10: 242 tests / 63.1 s), Normal (~900 s): see
  `docs/testing-protocol.md` for tiers and budgets.
- Full unrestricted: linear exhaustive sweep/stress; **explicit prompt required**,
  never hooks/commits/pre-push/fallback/generic test requests.
Budgets include setup. Risk-based selection: run **quick first, always** for
scoped changes; escalate to **normal** for shared/risky code; run **full** only
on explicit request or for unusually broad changes. Never auto-escalate. Finish
the selected tier before running any refresh, generation or conversion script —
tests are the evidence those scripts will behave — and never run them
concurrently. Report mode, duration, tests run/skipped, failures and
coverage; distinguish passing from untested. Classify new tests by cost and
importance; periodically rebalance. Use fixed seeds, stratified/rotating samples,
boundaries, metamorphic and differential checks, round-trips and property
invariants; add permanent regressions for sampled failures. Cache unchanged
fixtures/intermediates, batch initialization, bound concurrency by CPU/RAM/IO,
avoid redundant runs. On budget limits report uncertainty instead of escalating.
