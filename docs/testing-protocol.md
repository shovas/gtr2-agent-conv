# Efficient, Resource-Conscious Testing

**Read this before running any tests.** It governs tier selection, sampling, and
resource use for all development, validation, and commit work in this repo.

## Testing tiers

Maintain three testing tiers with strict execution policies:

- **Quick (≤60 seconds, preferably ≤10 seconds):** Small, seeded random sample
  plus targeted checks of changed/critical paths. Fast feedback and early error
  detection; do not run the whole quick suite when targeted tests suffice.
- **Normal (≤5 minutes):** Broader but still sampled validation — larger seeded
  sample, stratified and rotating cases, edges and integration. This is the
  regression gate before commit/push.
- **Full (unrestricted duration):** Linear, complete sweep of everything the
  suite is designed to cover. Under the fix-verification ladder below, run it
  after quick and normal both pass. It is still **never** run from hooks,
  commits, pre-push checks, fallback logic or generic test requests.

## Required tier order

Use the tiers **in order**, never out of order:

1. **Quick first** — narrowly target the feature just changed plus its critical
   invariants. Prefer a single module or a handful of tests over the whole
   quick suite. This is the normal feedback loop during development.
2. **Normal second** — run when quick passes and the change touches shared code,
   several modules, or accumulated modifications. Normal is the broader
   regression gate before any commit/push.
3. **Full last** — after quick *and* normal have passed in that order, run full
   when verifying a fix (standing user authorization for this ladder). It is
   never an automatic fallback or a substitute for the two cheaper tiers, and
   remains barred from hooks, pre-push and generic test requests.

Do not start with full, and do not treat a passing full run as permission to
skip quick/normal on later changes. A failure found in any tier is diagnosed
and fixed before advancing; after fixing it, restart the ladder at quick.

**Tests before refresh/generation/conversion scripts:** tests are the evidence
that those scripts will behave, so finish quick → normal → full first and only
then run any whole-game refresh, bulk generation or corpus conversion. Never
run them concurrently with a test tier; if a refresh was interrupted, restart
it with `--no-resume`. A failing test must never be followed by a script that
rewrites outputs.

### Fix-verification ladder (standing policy)

When verifying that a fix is solid, use the tiers in order — quick, then
normal, then full — and stop to repair a failure before advancing. This order
finds errors fastest: a small random sample catches obvious breakage in
seconds, a broader random sample catches interaction regressions in minutes,
and the exhaustive linear sweep is reserved for the final confidence check.
Report the mode, duration, tests run/skipped and failures for each tier. The
authorization for full applies to this fix-verification ladder only; it does
not make full a hook/pre-push step or a response to a generic "run the tests"
request.

## Full-tier cost and further optimization (2026-11-29)

Measured wall times: pre-sharding ~2,693–2,705 s (45 min); after module
sharding 1,053–1,391 s (17–23 min) for ~910 tests. The dominant module is
`tests/test_corpus_deep2.py`: 285 methods, ~3,400 s of aggregate worker time
per run, with 368 full-tree `glob`/`read_archive` calls. Several tests walk
`../**` across all corpora (Automobilista alone is ~35 GB / 91k GMTs), so the
same directory listing is repeated many times in different worker processes.

Optimization ideas, in priority order (none changes what is asserted):

1. **Memoize corpus inventories per worker.** Add a small shared helper with
   `lru_cache` for `files(root, pattern)` and archive metadata
   (`read_archive(..., read_data=False)` where only names matter), then use it
   in the hot helpers of `test_corpus_deep2.py`. Corpora are read-only, so no
   invalidation is needed within a run; this removes repeated full-tree walks.
2. **Balance shards by measured cost.** Today shards are contiguous method
   slices; a few expensive tests can dominate one worker. Record per-test
   durations in `_run_shard` and distribute the next run's shards by previous
   cost (longest-processing-time-first) instead of source order.
3. **Raise the worker cap for I/O-bound scans.** On this host there are 8
   logical CPUs and ~31 GB RAM; the current cap is 4 workers / 2.5 GB each.
   An explicit `--jobs 8` option (still memory-capped) may cut wall time for
   scan-heavy tests; compare against the 4-worker baseline before adopting.
4. **Split `test_corpus_deep2.py` into thematic modules.** Smaller modules give
   the scheduler finer granularity and limit per-process memory, on top of
   method sharding.
5. Keep full tier explicit-only; quick and normal remain the routine gates.
   Document any claimed speed-up with before/after wall times and identical
   test counts.

## Parallelization of `run_tests.py` (implemented 2026-11-29, verification pending)

Current state: the runner **already** uses `ProcessPoolExecutor` with one module
per worker (`--jobs`, default = physical cores, 4 on this host), keeps
module-local alphabetical order, forces serial execution for coverage, and
runs 66 modules / 903 tests in full mode (~2,693 s in the last verified run).

Bottleneck: `tests/test_corpus_deep2.py` contains **285 test methods in a single
class**, so module-level parallelism cannot split it; `test_media_tool.py` has
92. With 4 workers, the critical path is the largest module, not the total test
count. Statically, the ten largest modules hold ~560 of 903 tests.

Staged plan:
1. **Measure before changing.** Have `_run_module()` return its elapsed time and
   print the slowest modules. Do not estimate the bottleneck from test counts
   alone.
2. **Shard oversized modules.** Add a `_run_shard(module, method_names)` worker
   and split modules above a threshold (start with >40 tests or >60 s) into
   balanced shards of test methods, preserving alphabetical order inside each
   shard. Each shard runs in its own process, so module-level globals stay
   isolated; aggregate shard results back into one per-module record so the
   report format and test counts stay unchanged.
3. **Schedule longest-first.** Submit shards/modules by measured duration
   (longest-processing-time first) instead of the current alphabetical order to
   shorten the tail. Keep `--jobs 1` as the deterministic fallback.
4. **Memory-aware cap.** Bound workers by free memory (~2.5 GB per worker, as
   measured by the external `ac2gtr2/parallel.py`) as well as physical cores.
5. **Verify with the ladder.** Run quick → normal → full and require identical
   test counts (currently 183 / 343 / 903), failures and skips; only then claim
   a wall-time improvement. If a module's shards introduce failures, disable
   sharding for that module rather than weakening assertions.

Status: steps 1–4 are implemented and verified. Quick (186), normal (344) and
full (906, 0 failures, 1 skipped) pass with the sharded runner. Full-tier wall
time fell from **2,705.2 s to 1,081.9 s (~2.5×)** on this host; the slowest
aggregate module remains `test_corpus_deep2` (2,685.2 s across its shards), now
spread across workers instead of blocking one. No assertions were weakened.

## Efficient testing techniques

Combine appropriate techniques to maximize confidence per second of execution:

- **Change-based testing:** Test modified code, affected dependencies, callers, and downstream functionality rather than unrelated components.
- **Risk-based testing:** Prioritize critical functionality, complex logic, historically problematic code, and high-impact failure modes.
- **Regression testing:** Prioritize previously failing cases and known edge cases.
- **Random sampling:** Test reproducible, seeded random subsets of large datasets and corpora.
- **Rotating sampling:** Vary samples between runs to progressively increase cumulative coverage without repeating identical work.
- **Stratified sampling:** Sample across file formats, versions, sizes, engine generations, data types, and other meaningful categories.
- **Statistical sampling:** Select sample sizes based on desired confidence, acceptable failure rates, population characteristics, and execution cost.
- **Positional sampling:** Test beginning, middle, end, evenly spaced intervals, and structural transition points.
- **Boundary-value testing:** Test minimums, maximums, zero, empty inputs, limits, and values immediately surrounding boundaries.
- **Equivalence partitioning:** Select representative cases from groups expected to behave identically.
- **Pairwise and combinatorial testing:** Cover meaningful parameter interactions without exhaustively testing every combination.
- **Property-based testing:** Verify general invariants across generated inputs using tier-appropriate iteration limits.
- **Metamorphic testing:** Verify predictable relationships between transformed inputs and outputs when exact ground truth is unavailable.
- **Differential testing:** Compare selected outputs against trusted implementations, reference tools, previous versions, or known-good results.
- **Round-trip testing:** Verify representative decode–encode, import–export, or conversion–reconversion operations where applicable.
- **Smoke testing:** Quickly verify essential functionality before performing deeper validation.
- **Progressive testing:** Start with inexpensive checks and small samples; increase coverage only when uncertainty, complexity, or regression risk justifies it.
- **Fail-fast testing:** Stop expensive validation when foundational assumptions or prerequisites fail, except when collecting additional failures is useful for diagnosis.

## Resource optimization

- Cache expensive, unchanged fixtures, corpus inventories, extracted data, intermediate results, and reference outputs. Invalidate caches when relevant inputs, code, dependencies, or configuration change.
- Deduplicate equivalent inputs and redundant tests while retaining meaningful behavioral variation.
- Prefer small representative fixtures for unit tests and sampled real-world data for integration tests.
- Avoid repeated process initialization, archive extraction, filesystem traversal, executable loading, and other expensive setup operations.
- Batch related operations and reuse initialized resources where safe.
- Use bounded concurrency appropriate to available CPU, memory, and storage bandwidth. Do not maximize parallelism indiscriminately.
- Profile test execution periodically and optimize disproportionate bottlenecks without weakening assertions.
- Avoid rerunning unchanged, previously validated functionality without a specific reason.

## Coverage and confidence

Maintain a small, deterministic core of critical tests in every applicable tier, supplemented by rotating or randomized samples. Record seeds, selected samples, and reproduction commands for failures.

When sampling discovers a failure, expand testing around the affected category, investigate the root cause, and add a permanent regression test.

Track cumulative sample coverage where practical, including underrepresented categories. Distinguish code coverage, input coverage, behavioral coverage, and statistical confidence. Never represent sampled success as exhaustive validation.

Preserve exhaustive validation in the full tier rather than deleting valuable tests to improve routine execution times.

## Execution discipline

Always select the smallest sufficient test scope. Do not automatically escalate through every tier. Run tests when they provide meaningful new information, not merely because a development step or commit has occurred.

Respect wall-clock budgets and avoid silently escalating computational costs. If adequate validation requires exceeding the normal-tier budget, report the remaining uncertainty and continue other productive work rather than automatically launching the full suite.

Optimize for verified progress, regression prevention, reproducibility, and confidence per unit of time and computational resources.
