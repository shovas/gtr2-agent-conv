# Efficient, Resource-Conscious Testing

**Read this before running any tests.** It governs tier selection, sampling, and
resource use for all development, validation, and commit work in this repo.

## Testing tiers

Maintain three testing tiers with strict execution policies:

- **Quick (549 tests in 63 modules, G115 2026-12-20: 152.9 s, 0 failures/errors, 8 skipped, over 60 s target; +1 SCGT AIW generator structural test. Previous 548/63 G113 2026-12-19: 136.8 s, 0 failures/errors, 8 skipped, over 60 s target; +4 coverage-preserve HAT tests; slowest test_hat_safety 120.9 s due corpus-metric pin. Previous 544/63 MACP Phase 2 WU-38 on 2026-12-19: 61.6 s, 0 failures/errors, 8 skipped, over 60 s target. Previous 542/63 attempt: 65.5 s, one stale-count documentation failure, 0 errors, 8 skipped. Previous 540/63 item 8: 73.7 s, 0 failures/errors, 8 skipped, over target. Previous 527/63 Phase 1 on 2026-12-19, 235.8 s, 0 failures/errors, 8 skipped, over 60 s target, slowest test_simbin_text_tool 235.6 s. Previous 520/63 MACP migration 2026-12-18, 41.5 s, 0 failures/errors, 8 skipped. Previous 508/61 measured 2026-12-18 post-G110: 0 failures, 0 errors, 8 skipped; G109 brought quick to 58.1 s (504/61) before G110 added 4 HAT-safety tests; one full-quick run saw host-load outlier 612.8 s wall but the only failure was the stale-count guard (now corrected), and isolated simbin_text_tool remained 15.6 s; prior 504/61 58.1 s post-G109, 502/61 112.2 s post-G108 outlier, 60.8 s at G108 close; G110 added 4 HAT needle/quality/containment tests; G109 added 2 loader/count-guard tests):** Small, seeded random sample
  plus targeted checks of changed/critical paths. Fast feedback and early error
  detection; do not run the whole quick suite when targeted tests suffice. On
  2026-12-16 the full quick rerun stalled on shared `/sb4tbusb` SMB reads; the
  scoped runtime-probe + docs-consistency + run_tests-modes set ran **23 tests
  OK**.
- **Normal (767 tests in 86 modules, MACP Phase 2 WU-38: 465.6 s, 0 failures/errors, 10 skipped, over 300 s target. Previous WU-38 initial run 762/86: 650.1 s, 0 failures/errors, 10 skipped, over 300 s target. Previous 745/86 Phase 1 on 2026-12-19, 646.6 s, 0 failures/errors, 10 skipped, over 300 s target, slowest test_gmt_layout 502.2 s. Previous 738/86 MACP migration 2026-12-18, 468.1 s, 0 failures/errors, 10 skipped, over 300 s target. Historical baseline measured 2026-12-18 pre-G110: 0 failures, 0 errors, 10 skipped, 774.5 s; exceeded 300 s budget under host load, slowest `test_gmt_layout` 562.9 s + `test_race07_pipeline_normal` 335.7 s + `test_race07` 278.1 s, parallel efficiency 99% at 4 workers; prior 722/84 post-G109, 720/84 post-G108, 712/84 725.0 s post-G106/G107, 705/83 G105 baseline 600.7 s; G110 added 4 quick-tier HAT tests):** Broader but still sampled validation — larger seeded
  sample, stratified and rotating cases, edges and integration. This is the
  regression gate before commit/push.
- **Full (1,380 tests in 115 modules, loader-authoritative `python3 run_tests.py --list --count` on 2026-12-20; +1 G115 SCGT AIW generator structural test; prior +4 G113/+1 HAT string-path in quick tier / `test_hat_safety`; historical measurements: ≈1,306 s / 921 tests at 4 workers on 2026-11-30, and 1,046/110 was a stale doc claim corrected by G109; 1,337/114 was post-G109 before G110 +4 quick tests; full rerun explicit-only).** Linear, complete sweep of everything the suite is designed to cover.
  **Explicit prompt required** —
  never run it automatically, from hooks, commits, pre-push, fallback logic or
  a generic "run the tests" request.

## Risk-based tier selection

Do **not** automatically run quick → normal → full for every change. Choose the
smallest tier that gives adequate evidence, and escalate only when risk warrants:

1. **Quick first, always.** Narrowly target the changed module and its critical
   invariants; a single module or a handful of tests is enough for most edits.
2. **Normal when the change is shared or risky** — touches code imported by
   several modules/drivers, alters conversion output consumed downstream, or
   accumulates several edits. Normal is the broader sampled regression gate.
3. **Full only on explicit user request**, or when an unusually broad change
   (format-wide parser/bridge rewrite, corpus-wide convention change) makes the
   exhaustive sweep necessary. Full is not a routine commit or refresh gate.

Use tiers in order when escalating (never start with full), and repair any
failure before advancing; after a fix, restart at quick. Report mode, duration,
tests run/skipped and failures for each tier actually run.

### Skipped-test audit (2026-12-16)

The parallel runner previously counted *modules containing skips* as `skipped`;
`AggregatedResult.skipped` now carries the actual `(test, reason)` pairs and the
runner prints `SKIP:` lines. Exact current skips (all optional samples/external
binaries absent; none are failures):

- **Quick (8):**
  - `tests.test_gmt_tool.GmtToolTest.test_decode_gsc_command` (no GSC GMT sample)
  - `tests.test_gmt_tool.GmtToolTest.test_f0_command` (no GTR2 GMT sample)
  - `tests.test_gmt_tool.GmtToolTest.test_f0_command_warns_on_mesh0` (no GTR2 GMT sample)
  - `tests.test_gmt_tool.GmtToolTest.test_info_reports_byte_pair_and_stream` (no ROADPITADDON sample)
  - `tests.test_gmt_tool.GmtToolTest.test_split_f0_and_info_output` (no GTR2 GMT sample)
  - `tests.test_gmt_tool.GmtToolTest.test_uv_command_reports_block` (no ROADPITADDON sample)
  - `tests.test_isi_crypt.IsiCryptTest.test_matches_rfactordec_if_present` (rfactordec binary not present)
  - `tests.test_text_convert.TextConvertTest.test_remap_gsc_cubemap_shaders_gated` (converted GameStockCar sample not present)
- **Normal adds 2 more (10 total):**
  - `tests.test_mas_tool.MasToolTest.test_member_cache_invalidates_on_update` (no GSC archive)
  - `tests.test_race07.Race07Test.test_jca_decryption_with_external_wtcced_if_present` (wtcced binary or sample not present)

**Tests before refresh/generation/conversion scripts:** run the tier selected
above and let it pass before any whole-game refresh, bulk generation or corpus
conversion that depends on the changed code. Never run them concurrently; if a
refresh was interrupted, restart it with `--no-resume`. A failing test must
never be followed by a script that rewrites outputs.

## Full-tier cost and further optimization (2026-11-29)

Measured wall times: pre-sharding ~2,693–2,705 s (45 min); after module
sharding 1,053–1,391 s (17–23 min) for ~910 tests. The dominant module is
`tests/test_corpus_deep2.py`: 285 methods, ~3,400 s of aggregate worker time
per run, with 368 full-tree `glob`/`read_archive` calls. Several tests walk
`../**` across all corpora (Automobilista alone is ~35 GB / 91k GMTs), so the
same directory listing is repeated many times in different worker processes.

**Feature plan — adaptive full-tier scheduler (revised after review):**
The five slowest modules in the last full run aggregated ~4,511 worker-seconds
(`test_corpus_deep2` 3,437 s, `corpus_deep` 398 s, `media_tool` 368 s,
`fxm_records` 212 s, `gmt_format` 96 s); with the remaining modules the total
is roughly 5,000–5,300 worker-seconds. Divided by the 4 physical workers that
is a ~1,250–1,325 s lower bound, while observed wall time is 1,230–1,391 s.
So the current 4-worker pool is already near its efficiency ceiling: cost-based
shard balancing alone can save at most ~5–15%, and step (a) proved the listing
cache saves ~2%. The meaningful lever is **worker count** (8 logical CPUs are
available) plus modest load balancing.

Proposed feature, to be implemented as one coherent change:
1. Add `_TimingResult` (subclass of `TextTestResult`) recording per-test wall
   time; use it in `_run_module`/`_run_shard` and merge durations into the
   aggregate result.
2. Persist durations to `.cache/test-durations.json` (gitignored) with an
   exponential moving average across runs; add `--timing-reset`.
3. Weight tasks by cached duration, split oversized modules into
   approximately equal-cost shards (greedy longest-processing-time-first), and
   submit longest-first instead of source order.
4. **Worker count policy.** The `--jobs` default is the physical-core count
   (4 here); an explicitly supplied value is honoured as given (still bounded
   by free memory / 2.5 GB per worker). On this host do **not** request more
   than physical cores manually — the 8-worker trial was explicitly declined —
   but the runner does not override an explicit choice. The efficiency line
   reports worker-seconds, wall time and efficiency so gains stay measurable.
5. Acceptance: quick tier (199) and normal tier (359) unchanged; a full run —
   only on explicit prompt — must match test counts/failures and beat the
   1,053–1,391 s baseline without weakening assertions. If it does not, keep
   the efficiency reporting but drop the scheduling changes.

**Result (2026-11-30):** implemented and measured. Quick 199/199, normal
359/359; explicit full run at the default 4 workers took **1,305.9 s** for
**921 tests, 0 failures, 1 skipped**, with `worker_seconds=5,183.6` and
**99% efficiency**. That is inside the 1,053–1,391 s baseline range, so
cost-based scheduling gave **no measurable wall-time gain** — the pool was
already saturated. The per-test timing cache and efficiency report are kept as
diagnostics; further speed-up requires reducing total work or more workers
(declined on this host). The optimization to-do can be closed with that result.

Original optimization ideas, in priority order (none changes what is asserted):

1. **Memoize corpus inventories per worker — attempted, negligible gain.**
   A cached `glob` wrapper and small-archive/read-data cache were trialled in
   `test_corpus_deep2.py` (142 glob hits, 47 archive hits across 24 tests), but
   a 24-test A/B benchmark took 156.7 s cached vs 159.7 s uncached (~2%). The
   change was reverted to avoid global monkeypatching for a marginal win; the
   dominant cost is elsewhere (likely per-test GMT decoding), so profile that
   before revisiting caching.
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

## Reference corpus location

`corpus_paths.CORPUS_ROOT` resolves reference corpora whether they are direct
siblings of `project/` (`../GTR2Steam`) or gathered under `../isimotor/`
(`../isimotor/GTR2Steam`). Tests and stock-template lookups use it; do not
create symlinks or copy game data to bridge layouts. Corpus-backed tests that
assert on sample counts skip with an explicit reason when their corpus is
absent; a missing corpus must not be reported as a zero-count regression.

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

## Test design rules

Classify new tests by cost and importance; periodically rebalance. Use fixed seeds, stratified or rotating samples, boundaries, metamorphic and differential checks, round-trips and property invariants; add permanent regressions for sampled failures. Cache unchanged fixtures and intermediates, batch initialization, bound concurrency by CPU/RAM/IO, and avoid redundant runs.

## Known env-sensitive tests (2026-12-16)

- `tests.test_race07_whole_game.WholeGameTest.test_incremental_car_conversion`
  asserts second-pass duration < first-pass duration; under host/IO load it can
  fail spuriously (2026-12-16 normal run: `22.5 not less than 20.1`, isolated
  rerun OK `38.4 s`; unchanged-code clean baseline `874db42` passed). Treat a
  lone failure of this timing assertion as environment-sensitive, re-run the
  test isolated before investigating converter regressions, and do not chase
  it as a functional regression without other failing invariants. **Fixed
  2026-12-16 (§7 truth pass):** removed the environment-sensitive duration
  assertion; the test now asserts the incremental contract directly (repeat
  skipped count, converted=0, errors=0, manifest unchanged).
