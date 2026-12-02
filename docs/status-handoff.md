# Session handoff — 2026-12-02

Snapshot for clean-context resumption. Authoritative verified state: `knowledge/SUMMARY.md`; history: `CHANGES.md`, `knowledge/CHANGELOG.md`, `docs/open-issues-research.md`.

## Repository state

- Branch `master` was pushed to `origin/master` at `37dc264` (`git fetch origin` PASS over SSH; `pre_push_check.py` PASS; pre-push hook re-ran it). Corpus-portability changes are committed in this snapshot but **not pushed** — push only on explicit prompt.
- Tests green on the nested-layout host: quick **207 tests, 0 failures, 0 errors, 3 skipped**; normal **376 tests, 0 failures, 0 errors, 5 skipped** (600.7 s vs 300 s target — competing host CPU load). An earlier normal run exposed two glob-order-sensitive test failures (`test_gtl_to_gtr2`, `test_race07`), fixed and re-verified.
- TMPDIR cleanup completed earlier (2026-12-01): 933 old items staged to `$HOME/tmp/cleanup-20261201-Y3Um.deleteme` (no deletions; user to review/delete). Keep artifacts extracted to `../tmpdir-cleanup-keeps-20261201/` (parent of project).

## Completed this session (verified)

- **Race07 bounded refresh**: 66-track sampling covering all Race07Complete track dirs (shared/specialfx/markers excluded). Full track-only whole-game refresh (`race07_whole_game.py --kind track --jobs 4 --generate-hat`, TMPDIR): 67 tracks, 0 errors; 176/126 unresolved instances/distinct vs stale 211/158 (-35/-32), 44 split-artifact ignored, 0 new distinct refs, 25 HAT gen/63 skip. Car-only: 33 cars, 0 errors, 0 unresolved. Fresh 126 distinct unresolved refs: 119 genuine_bounded + 7 split_artifact_known, 0 unknown; 119 map to 43 missing + 76 ambiguous (62 exact/14 stem), 0 unique; all 32 gone refs stale split artifacts.
- **Race07Vanilla**: track-only 24 items, 0 errors, 75/61 unresolved instances/distinct, 31 split-artifact ignored; car-only 5 items, 0 errors, 0 unresolved.
- **Other family whole-game measurements** (TMPDIR, structural/offline only): GTL 11/0err/0ur; RF1 16/0err/0ur; GSC/GameStockCar 10/0err/0ur; Lexus IS-F 3/0err; SLF2009 6/0err; Volvo 1/0err (matches volvo_whole_proto keep). RRTG2 1/1invalid (Nurburgring IGA missing HATTarget, source also lacks it; GTR2 stock TRKs with no HATTarget=True = 0). SimTopRace2009 and TC2000 initially had errors/invalids; after fixes re-runs are clean (12/0/0 each).
- **Fixes**: `gmt_layout.old_to_new_semantic` falls back to structural `old_to_new` when semantic submeshes absent but 0x174 table indicates objects (Baires JET.GMT case). Regression tests added. `rf1_whole_game.py`/`gtl_whole_game.py` add post-pass reclassification for cross-track/order-dependent unresolved-MASFile-only invalids; verified TC2000 `--only Potrero --only SantaFe` 2 converted, 0 invalid. Regression tests added.
- **Discovery notes**: `rf1_whole_game.py` dry-run 0 items for RaceRoomTheGame (nested layout), BMWM3Challenge/GTR1Vanilla/StockCarExtreme (no .scn files). Automobilista dry-run 1 item.

## In progress at pause

- None. Automobilista rf1 whole-game refresh (`$HOME/tmp/opencode/ams_whole_refresh_20261201`) completed after pause: **1 item, 1 converted, 0 invalid, 0 errors, 0 unresolved/split-artifact refs, 2010.8s**.

## Blocked / struggling

- **Host/GPU/runtime/symbols**: in-game/runtime acceptance not validated. HAT selector runtime 104-byte entry contents remain static BSS/init-evidence only. Replay `small_b` and RaceGMT column 4 producer-consumer traces unresolved.
- **Evidence-blocked**: safe unresolved-ref auto-resolution (43 missing, 62 ambiguous exact, 14 ambiguous stem, 0 unique). GSC shader remaps blocked without stage-slice/semantic compatibility evidence. HAT lateral coverage needs off-line terrain data; generated HATs structurally clean but not in-game accepted.

## Open / next verifiable tasks

- Check Automobilista background refresh result; record measurement if complete.
- Bounded whole-game refresh measurements for remaining small families with clear driver fit/cost bounds.
- Targeted validation/content-dependency handling only with strong evidence.
- Conservative read-only format evidence audits with new hypotheses; small invariant tests for stable observed schemas.
- Runtime validation on capable host/GPU (no in-game claims until run).
