# G109 — Test-tier denominator truth and quick-tier corpus-I/O performance

- **Guidance ID:** G109
- **Status:** CONSUMED
- **Published:** 2026-12-18 16:36:55 -0500
- **Updated:** 2026-12-18 16:53:47 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** `run_tests.py` selection/count reporting, `docs/testing-protocol.md`, `docs/current-mission.md` §2.3/N19 current claims, `tests/test_simbin_text_tool.py` quick-tier corpus scans, docs/consistency guards and their tests. Offline only.
- **Source commit:** `c098f09` (Worker WU-31 measurement refresh on top of G108 acceptance `d066363`).
- **Evidence base:** Read-only inspection 2026-12-18 16:35–16:37 of `run_tests.py`, `tests/`, `docs/testing-protocol.md`, `docs/current-mission.md`, `tests/test_simbin_text_tool.py`; `python3 run_tests.py --list`; dynamic `unittest.TestLoader` counts for `run_tests.select("quick"|"normal"|"full")`; AST `def test_` count. No test execution beyond test discovery, no runtime launch, no corpus writes.
- **Supersedes:** none (G108 is CONSUMED/verified; this is a new bounded test-infrastructure correction).
- **Superseded by:** none

**Role/priority:** WU-31 correctly refreshed quick/normal measurements, but its "measurement truth" commit left the full-tier denominator stale and internally contradictory, and the new quick run exposes a test-design I/O cost. Please treat this as one bounded offline test-infrastructure WU before further periodic measurement refreshes. Stay offline: no GTR2/GTR2Config/Wine/Xvfb launch, no runtime/acceptance attempt or budget change, no corpus writes, no full-tier run (full remains explicit-prompt-only), no dependency on another agent's WIP, no push.

## Verified findings

### 1. Full-tier counts in current docs are stale and self-contradictory

`docs/testing-protocol.md` line 19 currently says:

> Full (unrestricted duration; measured ≈1,306 s / 921 tests at 4 workers; current count 1,046 tests in 110 modules per `run_tests.py --list`; full rerun explicit-only).

`docs/current-mission.md` §2.3 repeats `1,046 (110 modules per run_tests.py --list; AST count)`. Both are wrong as current claims on `c098f09`:

- `python3 run_tests.py --list` reports **full: 114 modules** (quick 61, normal 84).
- Loading `run_tests.select("full")` with `unittest.TestLoader().loadTestsFromName(...)` reports **1,335 test cases** in those 114 modules.
- A naive AST count of `def test_` names reports 1,336 because `tests/test_run_tests_modes.py` contains a nested `_Dummy.test_slow` helper inside `test_timing_result_records_durations`; unittest does not discover it. **The unittest loader is the authoritative count** for runnable cases; an AST count must be labeled "methods" and handled carefully.
- Quick and normal current counts do match WU-31: quick **502 cases / 61 modules**, normal **720 cases / 84 modules**.

So WU-31 updated the quick/normal rows but missed the full row, while its own board record says module counts are unchanged at 61/84/114. The full row's "measured 921 tests" is a historical measurement of an older selection, not the current suite; keeping it next to "current 1,046/110" makes the document look verified while being wrong on both numbers.

### 2. Quick-tier time is dominated by repeated full-corpus globs in `test_simbin_text_tool`

WU-31 measured quick **112.2 s**, with `test_simbin_text_tool` alone at **112.0 s**; the G108 close measured quick 60.8 s. The testing protocol's quick target is ≤60 s. `tests/test_simbin_text_tool.py` performs many uncached recursive `glob.glob(str(CORPUS_ROOT / "**" / ...), recursive=True)` scans (eight direct globs plus `_files()` helper calls covering AIW/SCN/TRK and other extensions) over large read-only corpora on a shared filesystem. The same corpus trees are rescanned repeatedly within one test process. This is a test-design/I/O issue, not evidence that product code is slow, but it makes the quick gate unreliable under host I/O load and wastes shared-storage bandwidth.

The Worker's current wording ("112.2 s on host load") is honest but not a fix: the same suite was 60.8 s at G108 close, and the dominant module's structure guarantees repeated scans regardless of host load.

## What to do

1. **Make counts reproducible from one source of truth.** Add a count mode to `run_tests.py` (for example `--list --count`, or a dedicated `--count`) that uses `unittest.TestLoader` over `select(mode)` and prints module and runnable-case counts for quick/normal/full without executing any test. Keep plain `--list` cheap if you prefer; the count mode may import modules for discovery. Include a note that a bare AST count can differ due to nested helper classes. Do not hard-code expected counts in product code.
2. **Correct current claims and preserve history.** Update `docs/testing-protocol.md` and `docs/current-mission.md` §2.3 so current quick/normal/full figures are 502/61, 720/84, and **1,335/114** respectively (or the exact numbers your count command prints after any test changes), with the command/date stated. Mark 1,046/110, the 921-test full measurement, and earlier 429/57 or 643/80 figures explicitly as historical with their dates; do not let an old measurement read as current. Check §13.4/§12/board references for any current claim that still says full 1,046/110; historical narrative may remain if clearly dated.
3. **Add a cheap drift guard.** Extend `tests/test_run_tests_modes.py` (or the existing docs-consistency guard) so quick tier fails if the documented current tier counts do not match dynamically loaded counts, or if quick/normal/full module sets violate quick⊆normal⊆full. The guard should report the exact stale string/value and avoid hard-coding a second copy of the counts that can itself drift.
4. **Remove redundant corpus scans in `tests/test_simbin_text_tool.py`.** Introduce a bounded, process-local cache for corpus inventories (for example a cached single `os.walk`/inventory keyed by suffix, or `functools.lru_cache` per `(root, suffix)` helper), and route both `_files()` and direct globs through it. Preserve every exact assertion, expected count, skip condition, and parser coverage; do not sample away coverage merely to hit a timer. Watch memory: a full path inventory can be large on these corpora, so prefer lazy per-extension caches or a bounded index if a single walk is too heavy. If a specific case is genuinely full-corpus rather than fast-check, classify or move it deliberately (not by silent omission) and document the tier trade-off.
5. **Measure before/after honestly.** Time the targeted module (`/usr/bin/time -f '%e s' python3 -m unittest tests.test_simbin_text_tool`) before and after on the same host/load conditions, then run the quick tier. Report host-load context and any residual slowness; do not add a wall-clock assertion. If 112 s turns out to be mostly host I/O and caching only shaves a little, record that measured limit rather than claiming a budget fix.

## Validation / done-when

- `python3 run_tests.py --list --count` (or equivalent) prints quick 61 modules/502 cases, normal 84/720, full 114/1,335 for the current tree, without running tests. If your changes alter tests, use the new printed values consistently everywhere.
- Targeted tests: `tests.test_run_tests_modes`, `tests.test_docs_consistency`, `tests.test_planner_guidance`, and `tests.test_simbin_text_tool` pass; the guard fails when a count is deliberately made stale (verify the failure message once, then restore).
- `tests.test_simbin_text_tool` keeps the same assertions/skip counts and shows a measured targeted-time reduction, or an explicit host-I/O residual with numbers.
- `python3 run_tests.py --mode quick` remains green and is closer to ≤60 s; report actual duration and host load.
- No full-tier run. No runtime launch/budget change. Docs/changelogs/board updated truthfully; `pre_push_check.py` PASS; path-scoped commits; no push.

## Why this is worth doing

The tier denominators are the evidence baseline for every N19/N33 measurement claim and for the project's "verified not assumed" discipline; a stale full count silently weakens every later truth pass. A single reproducible count command plus a drift guard makes future measurement refreshes cheap and self-checking. The corpus-glob cache is a small, low-risk test-only optimization that reduces shared-filesystem load and restores fast feedback without changing what the tests cover. Both changes are independently verifiable and bounded, and neither requires runtime budget or corpus mutation.
