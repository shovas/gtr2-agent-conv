# Session handoff — where to resume (2026-11-28)

Snapshot taken at session close so work can resume after a context clear. For
authoritative verified state read `knowledge/SUMMARY.md`; for history read
`CHANGES.md`, `knowledge/CHANGELOG.md` and `docs/open-issues-research.md`.

## Current verified state

- Whole-game Race07 driver (`race07_whole_game.py`) completed a **full
  single-version pass over all 100 discovered items**: 100 converted, 0
  skipped, 0 invalid, 0 errors, 0 failed meshes (3,214 s at `--jobs 2`).
- Coverage: 55,899 meshes / 55,830 valid, 22,055 textures, 4,834 materials,
  643/643 RaceGMT, 88 animations, 919 resolved dependencies. The 99 unresolved
  references span 78 distinct basenames; 7 advisory physics warnings remain
  (template-vs-derived horsepower and one missing source `.tyr`). This is
  **offline structural validation only** — no in-game geometry acceptance.
- `conversion_status.py --whole-game DIR` reports manifest coverage by
  dimension; `conversion-report.json` now accumulates results across bounded
  `--only`/`--limit` runs.
- `--jobs N` (default 1, max 4) converts independent items in a bounded process
  pool. Parent owns manifest, caches and ordering; workers inherit indexes
  copy-on-write. Two-car check: 28.4 s at 2 jobs vs 40.6 s at 1, byte-identical
  trees and equivalent reports.
- Last suite run: normal tier, 323 tests, 0 failures. `pre_push_check.py` PASS.

## Just completed (this session)

- **Bounded parallelization:** implemented the documented design in
  `race07_whole_game.convert_game()` with `--jobs`, atomic manifest writes, one
  cache write per run, and discovery-order results. An early 4-job full run
  OOM'd because each worker rebuilt a ~2.75 GB target-archive index; workers
  now inherit parent-built indexes copy-on-write (regression test added).
- **Full coverage:** a diverse 8-item batch (9 matched) converted 9/9 with 0
  failures, then a complete 100-item pass converted 100/100. Failure clustering
  found no converter defects: absent textures (`stlit.tga`, `ptlit.tga`,
  `cone.dds`, `logored.dds`), template-vs-derived horsepower, and one source
  without a `.tyr`.
- **JCA media fix:** `_looks_like_media()` now recognises BMP (`BM`) and
  colour-mapped TGA plaintexts, fixing the two invalid tracks in the first full
  pass (CrownePlazaRaceway `MARSHAL1.BMP`, Sturup `stretlight.tga`). Both now
  convert with 0 failures; regression test added.
- **HAT generator v2:** AIW waypoints are 3.6-6.8 m (median) from HAT records
  in `(x,z)` and their Y correlates with record height (r 0.63-0.97) up to a
  per-track offset. Added `hat-generate-from-aiw` with densified AIW samples,
  shared-edge triangulation and fitted heights; three matched GTR2 tracks
  validate clean with median perimeter/depth/adjacency close to real HATs.
  Racing-line-only sampling and a missing long-triangle tail remain; no
  semantic or in-game equivalence is claimed.
- All findings recorded newest-first in `CHANGES.md` and
  `docs/open-issues-research.md`.

## Next moves (in priority order)

1. **Material/stage pruning** for `stlit.tga`/`ptlit.tga`: prior sampling showed
   they are active material/stage references absent from both corpora, not
   unused stages — confirm on the full 100-item corpus before changing the
   converter. `metal.dds` has multiple distinct payloads in GTR2 archives and
   is correctly left unresolved unless unique contextual evidence appears.
2. **HAT semantic fidelity**: v2 (`hat-generate-from-aiw`) is implemented and
   distributionally plausible but samples only the racing line and lacks the
   long-triangle tail; extending terrain coverage needs lateral height data
   not present in AIW. Midpoint caches remain endpoint averages (strong
   hypothesis, not an exact decoder).
3. **Runtime acceptance** only when a native-Windows or Vulkan-capable Wine
   host is available. Do not claim in-game geometry acceptance from offline
   validation or dedicated-server runs.

## Blockers / unresolved

- Client runtime: blank `CUBERealtime` UI; host glibc 2.34 vs GE-Proton 11's
  need for 2.38; no `/lib/ld-linux.so.2`; Wine 11.21 built without Vulkan.
- Format fields: GMT `f0`, RaceGMT column 4, replay `small_b`, MTS 4.20
  geometry, HAT remaining leaf fields. See `docs/negative-results-index.md`.
- Material/shader semantics, FXM validation and published-spec physics
  validation not done.

## Key paths

- Canonical scratch: `$TMPDIR/opencode` (`~/tmp/opencode` here;
  `/tmp/opencode` is a compatibility symlink).
- Whole-game outputs/manifest: `~/tmp/opencode/race07_whole/`.
- Read-only sources: `../Race07Complete/GameData`, `../RF1Vanilla/`,
  `../GTLSteam/`, `../GTR2Steam/`; reference API `../rfactortools/`.
- Never copy game data or third-party binaries into the repo.

## Testing reminder

Read `docs/testing-protocol.md` before any test run. Quick ≤60 s, normal
≤5 min, full only on explicit user request — never from hooks, commits,
pre-push or generic test requests.
