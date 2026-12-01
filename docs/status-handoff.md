# Session handoff — where to resume (2026-11-29 10:56 -0500)

Snapshot taken at session close so work can resume after a context clear. For
authoritative verified state read `knowledge/SUMMARY.md`; for history read
`CHANGES.md`, `knowledge/CHANGELOG.md` and `docs/open-issues-research.md`.
Research backlog / brainstormed task ideas are in the final section here and in
`docs/open-issues-research.md` under "Research backlog / candidate next tasks".

## Repository state

- At the time this record was written `master` was in sync with
  `origin/master` (last pushed `2fc8c20`, range `35ebfdd..2fc8c20`); all
  2026-11-29 texture-resolution, whole-game-driver, verification, ac2gtr2
  research and documentation commits were pushed. `pre_push_check.py` passed
  before each push.
- A full Race07 refresh after the encrypted-GMT fix verified 100/100 items;
  `garagespots` clamping and `Instance=` shortening are committed with quick
  and normal passes, and their full-tier run is in progress. A further refresh
  will follow only after that full tier passes.
- **2026-11-29:** extension-insensitive texture resolution was implemented in
  `corpus_assets.py` / `race07_to_gtr2.py`; the resulting manifest invalidation
  was resolved by a full `--jobs 2` refresh (100/100, 44 unresolved refs) and a
  dry-run now confirms all entries reusable.

## Session record — 2026-11-29 (detailed)

Chronological record of this session for clean-context resumption. Commands were
run from the repository root; all corpora under `../` stayed read-only.

### 1. Pre-push and push (session start)
- `python3 pre_push_check.py` PASS; `git push origin master` advanced
  `35ebfdd..76838a0` (3 previously pending commits).

### 2. Texture-reference investigation and fix
- Triaged the 99 unresolved refs in the 100-item report: 34 had exact-name
  candidates in the corpora, 55 same-stem candidates with a different
  extension, 10 no filename candidate.
- Decisive corpus evidence: scanned 623 stock GTR2 archives / 17,117 GMT
  members; of 1,327 distinct `.tga` material refs, 1,295 (97.6%) have a
  same-stem `.dds` member and only 20 (1.5%) an exact `.tga` member. Brno GMTs
  reference `grdr.tga`/`trackedge01.tga` shipped as `.dds`, and `stlit.tga`/
  `ptlit.tga` shipped as `.dds` in `Locations/shared/Misc.GTR`.
- A 54/99 local-stem triage (0 ambiguous) led to `basename_stem()`,
  `AssetIndex.resolve_stem()` / `resolve_archived_stem()` and stem fallbacks in
  `race07_to_gtr2.convert_track()` (SearchPath → corpus → target; payloads
  stored under their real image name).
- Self-caught bug: the whole-game target index also contains `.gmt`, so an
  intermediate version matched `AMBULANCE.GMT` for `ambulance.dds`. Fixed with
  an explicit `_IMAGE_EXT` allowlist on both stem methods.
- Verified by re-conversion: Chayka 9→1, Okayama_2010 30→2, Karlskoga_10 27→25
  unresolved refs, all valid, real image payloads, byte-identical on repeat.
- Full refresh: `python3 race07_whole_game.py ../Race07Complete/GameData
  ~/tmp/opencode/race07_whole --no-resume --jobs 2` → 100/100, 0 invalid/errors,
  3,174.8 s; unresolved 99→44 (41 basenames), textures 22,061, resolved 925.
  Log: `~/tmp/opencode/race07-full-stem-refresh.log`.
- Coverage gap: `_coverage()` omitted `resolved_stem`. Fixed, then manifest
  version/coverage recomputed in place from the unchanged reports using
  `context_version(root, _target_game_dir(root))`; `--dry-run` reports 100
  skipped, so no second 55-minute reconversion was needed.

### 3. HAT and physics research
- Segment-projected 1,200 seeded HAT records per track (Brno/Anderstorp/
  Barcelona): median `|lateral|/wp_width` 2.62/1.13/1.15, p90 8.10/11.54/4.09,
  only 14.8%/23.1%/29.2% inside one width. Long leaves sit at modal tree depth
  with p90 perimeter 36–44 m. Branch u32 words are f32-like and match leaf
  counts or bounds only at chance. Conclusion: narrow lateral sampling and
  split-depth changes cannot fix HAT fidelity.
- Physics warnings classified: source `.hdc` files contain no `Horsepower`
  key (0/42 across 59 team folders); 5 warnings are template-vs-derived
  horsepower and one is Volvo_C30's missing `.tyr`. `vehicle_physics_checks.
  compare()` on decrypted source mirrors verified 33/33 cars preserve torque
  curves, gear pools and selected ratios with zero differences. No code change
  justified for the warnings.

### 4. Whole-game drivers and verification
- Added `rf1_whole_game.py` (16/16 rF1 locations, 112.1 s); fixed repo-vs-source
  template path and dry-run report clobbering; improved templates to prefer
  same-location GTR2 counterparts; generalized shared `.mas` discovery to
  sibling no-SCN folders so GameStockCar converted 10/10 (1,543.7 s) instead of
  10/10 invalid. Outputs: `~/tmp/opencode/rf1_whole/`, `~/tmp/opencode/gsc_whole/`.
- Added `gtl_whole_game.py` (11/11 GTL locations, 30.8 s); fixed template-key
  mapping (source basenames are the keys) and an empty pipeline fingerprint
  caused by hashing the sibling corpus root. Output: `~/tmp/opencode/gtl_whole/`.
- Extended `conversion_status.py --whole-game` to all three manifest names and
  added quick-tier tests; family table now lists 16/16, 11/11 and GSC 10/10.
- Independent audit: 32,410 GMTs across rF1/GTL/GSC outputs parsed with zero
  failures; 263/89/5 advisory material-prefix naming issues, no structural
  errors. VolvoTheGame and Automobilista were investigated and documented as
  needing format-specific work.

### 5. Tests, pushes and decisions
- Quick 182/182, normal 338/338; full tier not run (explicit request only).
  `pre_push_check.py` PASS before every push. Final pushed range
  `35ebfdd..64e6ca7`; working tree clean.
- Decisions: patch manifest version/coverage instead of a second full refresh;
  keep physics warnings advisory rather than overwrite authored template values
  with estimates; remove a 4-car permanent test that exceeded the normal-tier
  budget and keep the exhaustive one-off verification; leave ambiguous textures
  unresolved rather than guess a payload.

## Original plan

From the previous handoff, in priority order:

1. Bounded parallelization of `race07_whole_game.convert_game()` (`--jobs`,
   parent-owned manifest/cache, process pool).
2. Expand coverage to the remaining ~76 discovered items in bounded, diverse
   batches, clustering failures by root cause.
3. Investigate material/stage pruning for `stlit.tga`/`ptlit.tga` and
   contextual resolution of `metal.dds`.
4. HAT generator v2 using midpoint averages + AIW terrain; compare
   distributions, depth and adjacency. Treat midpoint interpretation as a
   strong hypothesis, not an exact decoder.
5. Runtime acceptance only on a native-Windows or Vulkan-capable Wine host.

Outcome: 1, 2 and 4 completed and verified; 3 effectively resolved by evidence
(no safe change); 5 blocked by the environment.

## Current verified state

- Whole-game Race07 driver (`race07_whole_game.py`) completed a **full
  single-version pass over all 100 discovered items** under the final
  stem-tolerant texture fingerprint: 100 converted, 0 skipped, 0 invalid, 0
  errors, 0 failed meshes (3,402.4 s at `--jobs 2` after the encrypted-GMT fix).
  Manifest and report both
  contain 100 items; `--dry-run` reports all 100 reusable.
- Coverage after the encrypted-GMT fix refresh (3,402.4 s): 55,899 meshes /
  55,830 valid, 23,606 textures, 18,728 materials, 643/643 RaceGMT, 88
  animations, 2,470 resolved dependencies, **211 unresolved refs** (158 distinct)
  in the stale report; read-only scan classifies 28 distinct/29 instances as
  split-boundary artifacts and 130 distinct/182 instances as genuine bounded
  unresolved refs (collector fixed, no refresh). All 38 stale-unresolved tracks
  individually fresh-converted (tmp, 2026-12-01): **stale 211 → fresh 176,
  removed 35, added 0, split_artifact_refs_ignored 44** across 12 changed tracks;
  aggregate on-disk stale report/output not refreshed. Earlier 44 was an undercount
  because encrypted GMTs contributed no material refs. An end-to-end stem audit
  reduced dangling material refs from 386 to 98. 7 advisory
  physics warnings remain (template-vs-derived horsepower and one missing
  source `.tyr`). This is **offline structural validation only** — no in-game
  geometry acceptance.
- `conversion_status.py --whole-game DIR` now reports `validated 100/100 items
  converted, 0 failures`; `conversion-report.json` accumulates results across
  bounded `--only`/`--limit` runs.
- `--jobs N` (default 1, max 4) converts independent items in a bounded process
  pool. Parent owns manifest, caches and ordering; workers inherit indexes
  copy-on-write. Two-car check: 28.4 s at 2 jobs vs 40.6 s at 1, byte-identical
  trees and equivalent reports.
- HAT v2: `media_tool.py hat-generate-from-aiw TEMPLATE.hat TRACK.AIW OUT.hat`
  produces validator-clean HATs with median perimeter ~7.8 m, depth 13 and
  shared-edge fraction 0.72–0.74 on three real tracks.
- Race07 HAT wiring (2026-11-30, opt-in): `race07_to_gtr2.py --generate-hat`
  writes `HAT_Dedicated/<TRK stem>.hat` for layouts with a same-signature GTR2
  reference. AIW heights use a scale+offset fit; 25 same-layout AIWs improved
  from 0.70-11.99 m to 0.01-1.46 m median nearest-record error, and all 25
  generated payloads validate clean (output residual 0.000-0.823 m median).
  Real Brno 2007 validates at 0.29 m. New regressions cover uppercase source
  HAT stems (Anderstorp) and negative AIW-height slope (Oschersleben). The
  whole-game driver also exposes `--generate-hat`/`--hat-template`; enabling
  either invalidates resumed track items. Tests: quick **202/202**, normal
  **366/366**. Structural validation only — no in-game geometry acceptance.
- rF1 whole-game driver (`rf1_whole_game.py`): full vanilla run converted and
  validated 16/16 locations (111.0 s; 70 archives, 39 AIW, 39 TRK, 78
  adaptations, 273 TDF vars); resume dry-run skips all 16.
- GTL whole-game driver (`gtl_whole_game.py`): full vanilla run converted and
  validated 11/11 locations (30.8 s; 53 archives, 25 TRK, 75 adaptations);
  resume dry-run skips all 11.
- GameStockCar via `rf1_whole_game.py`: 10/10 locations converted and validated
  (1,543.7 s; 55 archives, 13 TRK, 26 adaptations, 195 TDF vars); resume skips
  all 10 after shared `.mas` discovery was generalized to sibling folders.
- Tests: latest ladder quick **192/192**, normal **351/351**, sharded full
  **913/913** (0 failures, 1 skipped, 1,119.9 s; pre-sharding baseline
  2,705.2 s, ~2.4× faster). `pre_push_check.py` PASS. The Race07 refresh for the
  AIW/Instance fixes was verified separately: 100/100 items, 8 AIWs clamped,
  127 instance names shortened. The shader-remap refresh also completed: rF1
  16/16 (121.3 s), GTL 11/11 (31.2 s), GSC 10/10 (1,543.9 s), all 0
  invalid/errors. Scans found 0 old `L0SPECULARMAPT0` strings in any output and
  1,799 rF1 / 5 GTL GMTs carrying the target shader. A later gated GSC remap
  refresh (10/10, 1,667.4 s) left exactly the predicted 288 malformed GMTs with
  the old cubemap shader and remapped 1,843 others. Runtime-safety validator
  reports 0 errors on all three trees. A GTL shader remap refresh (11/11,
  53.4 s) then removed the last non-stock GTL shader labels; final seeded
  shader audit: rF1 0, GTL 0, GSC 256 non-stock strings after the stage-compatible
  remaps (from 38/34/942); zero old cubemap shaders remain. A
  Volvo-style TRK/GDB adaptation refresh then completed: rF1 16/16, GTL 11/11,
  GSC 10/10 (0 invalid/errors) with no shader or safety regressions. No refresh
  is pending; local commits are not pushed (explicit prompt required).

## What worked

- **Bounded parallelization:** implemented the documented design with
  `--jobs`, atomic manifest writes, one cache write per run, and deterministic
  discovery-order results. An early 4-job full run OOM'd because each worker
  rebuilt a ~2.75 GB target-archive index; workers now inherit parent-built
  indexes copy-on-write (regression test added).
- **Full coverage:** a diverse 8-item batch (9 matched) converted 9/9 with 0
  failures, then a complete 100-item pass converted 100/100. Failure clustering
  found no converter defects: absent textures (`stlit.tga`, `ptlit.tga`,
  `cone.dds`, `logored.dds`), template-vs-derived horsepower, and one source
  without a `.tyr`.
- **JCA media fix:** `_looks_like_media()` now recognises BMP (`BM`) and
  colour-mapped TGA plaintexts, fixing the two invalid tracks in the first full
  pass (CrownePlazaRaceway `MARSHAL1.BMP`, Sturup `stretlight.tga`).
- **HAT generator v2:** AIW waypoints are 3.6–6.8 m (median) from HAT records
  in `(x,z)` and their Y correlates with record height (r 0.63–0.97) up to a
  per-track offset. Added 4× densified AIW samples, a shared-edge local
  triangulation, fitted heights, `hat_triangle_stats()` and a CLI. Real-vs-
  generated comparison: median perimeter 7.8 vs 8.5–11.7 m, depth 13 vs
  14–15, shared edges 0.72–0.74 vs 0.68–0.83 across three tracks.
- **Extension-insensitive texture lookup (2026-11-29):** stock GTR2 evidence
  (1,295/1,327 `.tga` refs have same-stem `.dds` members) drove a stem-tolerant,
  image-only, content-unique fallback in the track converter. Targeted re-runs:
  Chayka 9→1, Okayama_2010 30→2, Karlskoga_10 27→25 unresolved refs, all valid.
  Quick tests pass; normal tier 338/338. An intermediate attempt that matched
  `AMBULANCE.GMT` for `ambulance.dds` was fixed by an explicit image-suffix
  allowlist. The subsequent full refresh confirmed 100/100 with 44 unresolved
  refs (down from 99); `_coverage()` was corrected to count `resolved_stem` and
  the manifest version/coverage were recomputed in place from unchanged
  reports, so no second reconversion was needed.
- **Per-run deltas (2026-11-29):** the report now records newly added validation
  errors, unresolved refs, failed meshes and physics warnings per converted
  item, separated from first-seen items. A bounded `--no-resume` check reset the
  accumulated manifest/report; a full refresh restored 100/100 entries in
  3,212.7 s, and a resume-only `--only Chayka` run kept all 100 results with an
  empty delta. Dashboard prints the last delta counts.
- All findings recorded newest-first in `CHANGES.md` and
  `docs/open-issues-research.md`.

## What didn't work (corrected or recorded)

- Naive 4-job parallelization rebuilt the target archive index per worker and
  was OOM-killed during a 100-item run. Fixed via fork inheritance.
- Even-spaced subsampling of generated HAT triangles to enforce the leaf cap
  dropped shared-edge fraction from 0.656 to 0.202. Fixed with per-anchor
  capping plus remainder fill.
- A short synthetic AIW line failed the HAT validator's spatial-adjacency
  check; fixed by using a closed circuit with many waypoints.
- Previously rejected and **not retried**: strict Delaunay HAT triangulation
  (27–33% empty circumcircles vs 2.5% random), cached midpoint heights as
  inserted record vertices (nearest record 0.66 m away, 3–8% chance matches),
  and local quadratic surface fits beating endpoint averages.
- The first full run had two invalid tracks from the JCA media heuristic;
  fixed as above.

## Blocked / struggling

- Client runtime: blank `CUBERealtime` UI; host glibc 2.34 vs GE-Proton 11's
  need for 2.38; no `/lib/ld-linux.so.2`; Wine 11.21 built without Vulkan. The
  dedicated server never opens `.gtr` archives, so it cannot demonstrate
  geometry acceptance.
- HAT semantic fidelity: racing-line-only samples, leaf cap 20,000, no
  long-triangle tail (p90 11–13 m vs 36–44 m real); midpoint caches are a
  hypothesis implemented as endpoint averages, not an exact decoder.
- 7 advisory physics warnings remain genuine source-data gaps, not crashes:
  Race07 `.hdc` files have no `Horsepower` key (0/42), so the declared values
  are GTR2 template placeholders and the derived values are torque-curve
  estimates; overwriting one with the other is unsafe. Of the 99 previously
  unresolved texture references, 54
  now resolve by stem to unique local/SearchPath payloads and 2 more to stock
  target archives; the remaining 44 are ambiguous or absent (see
  `docs/open-issues-research.md`).
- Format fields: GMT `f0`, RaceGMT column 4, replay `small_b`, MTS 4.20
  geometry, HAT remaining leaf fields. See `docs/negative-results-index.md`.
- Material/shader semantics, FXM semantic validation and published-spec
  physics validation not done.

## Still open

1. **Material/stage pruning:** `stlit.tga`/`ptlit.tga` are resolved — the old
   "absent from both corpora" claim was wrong (they ship as `.dds`); they are
   active references, not dead stages. `metal.dds` still has multiple distinct
   GTR2 payloads and stays unresolved unless unique contextual evidence appears.
2. **HAT semantic fidelity:** extend beyond the racing line; needs off-line
   terrain heights at 4–11× waypoint width, not present in AIW.
3. **Runtime acceptance** on a native-Windows or Vulkan-capable Wine host.
4. ~~Decide whether to push the two commits to `origin/master`.~~ Resolved:
   pushed 2026-11-29 (`35ebfdd..76838a0`).
5. ~~Refresh the invalidated manifest under the new fingerprint.~~ Resolved:
   full refresh completed 2026-11-29 (100/100, 44 unresolved refs, dry-run
   confirms all entries reusable). Remaining work is only the 44 ambiguous or
   absent references, not a pending refresh.

## Research backlog / candidate next tasks (brainstormed)

1. ~~Wire HAT v2 into the Race07 converter.~~ Resolved 2026-11-30:
   `race07_to_gtr2.py --generate-hat` (or `convert_track(..., generate_hat=True)`)
   matches each source HAT to a same-signature GTR2 reference with
   `identify_hat_layout()`, generates from the converted AIW, validates with
   `validate_hat()`, and writes `HAT_Dedicated/<TRK stem>.hat`. AIW heights now
   use a least-squares scale+offset fit (median nearest-record error 0.01-1.46 m
   on 25 layouts vs 0.70-11.99 m constant). All 25 matched layouts generate
   validator-clean HATs (output residual 0.000-0.823 m median); 62 unmatched
   AIWs are skipped with a reason. Real Brno 2007: 5,213 records, 0.29 m median.
   Off by default; structural validation only.
2. Lateral terrain sampling — **narrowed by a 2026-11-29 negative**: real HAT
   records reach 4–11× `wp_width` from the AIW line at p90 (only 15–29% are
   inside one width), so ±`wp_width` samples alone cannot reproduce the height
   field. Needs off-line terrain heights at much wider extent.
3. HAT split criteria — **partly answered**: long leaves are not a shallow-tree
   artifact (modal-depth leaves already have p90 perimeter 36–44 m), so the
   tail needs distant sample positions rather than a different split depth.
4. Run `vehicle_physics_checks.compare(source, converted)` across all 33 cars
   and classify systematic template-key gaps.
5. Triage the remaining unresolved refs from the stale 211-ref report (158
   distinct basenames). Regenerated 2026-12-01 from stale report + converted GTR
   GMT scans (validated 158 distinct / 211 instances): 119 genuine-or-mixed refs
   (169 bounded instances), 39 pure split-artifact refs (40 instances), 2 mixed
   (`2.dds`, `d.dds`). Basename/stem SHA256-deduped classification of the 119
   genuine-or-mixed refs (after GTR2/GTL/RF1 in-archive scan, 1,195 archives):
   43 missing, 62 ambiguous exact, 14 ambiguous stem, 0 uniquely resolvable.
   Context file: `docs/race07-unresolved-ref-context.json`.
6. Reuse the parent-owned / fork-inherited pool pattern in `batch_convert.py`
   or corpus-wide validators with the same jobs cap.
7. Metamorphic HAT tests: perturb AIW heights/positions, assert midpoint
   fields, adjacency and validator invariants; seeded rotating samples.
8. ~~Add per-run deltas to `conversion-report.json`.~~ Resolved: `run_deltas`
   and `summary.run_delta` are written and shown in the dashboard.
9. ~~Reuse the whole-game driver pattern for GTLSteam.~~ Resolved:
   `gtl_whole_game.py` converts and validates 11/11 locations.
10. ~~Evaluate an independently-written material/shader adapter.~~ Mostly done:
    rF1, GTL and gated GSC remaps are implemented; 360 sampled GSC strings have
    no stock name analogue and need stage synthesis. See
    `knowledge/topics/ac2gtr2.md` and `docs/open-issues-research.md`.
11. ~~Corpus-backed `garagespots`/`Instance=` fixes.~~ Resolved and refreshed.
    HAT needle thresholds and `pitspots ≤60` remain heuristics, not engine rules.
12. ~~Adaptive full-tier scheduler — implemented and measured.~~ Full run at
    4 workers: 1,305.9 s, 921 tests, 0 failures, 99% efficiency — within the
    1,053–1,391 s baseline, so no wall-time gain; timing/efficiency reporting
    retained as diagnostics. To-do closed; see `docs/testing-protocol.md`.
    Review
    found the 4-worker pool is already near its efficiency ceiling (~5,000–
    5,300 worker-seconds total vs 1,230–1,391 s wall, ~90–100% efficiency), so
    cost balancing alone saves little. Feature spec in `docs/testing-protocol.md`:
    per-test timing + cached durations, equal-cost shards and efficiency
    reporting; default workers = physical cores (4), explicit `--jobs` honoured — an 8-worker trial is
    explicitly declined on this host. Acceptance: quick 199 / normal 359 unchanged;
    explicit-prompt full run keeps counts/failures and beats 1,053–1,391 s.
    Earlier step list (superseded):
    (a) ~~add per-worker `lru_cache` helpers for listings/archive metadata.~~
    Attempted and reverted: 24-test A/B gave 156.7 s cached vs 159.7 s
    uncached (~2%), not worth global monkeypatching; profile GMT decoding next;
    (b) record per-test durations in `_run_shard` and schedule shards by prior
    cost instead of source order; (c) trial `--jobs 8` with the existing memory
    cap against the 4-worker baseline; (d) only if still needed, split the
    module into thematic modules. Acceptance: quick/normal/full pass with
    identical counts (currently 196/356/918+), no weakened assertions, and a
    documented before/after wall time. Plan details in `docs/testing-protocol.md`.
13. Runtime acceptance on the external GE-Proton 11 + DXVK + native d3dx9 rig
   described in `docs/wine-runtime-guide.md` and `topics/external-linux-runtime-notes.md`
   if a host becomes available.

## Key paths

- Canonical scratch: `$TMPDIR/opencode` (`~/tmp/opencode` here;
  `/tmp/opencode` is a compatibility symlink).
- Whole-game outputs/manifests: `~/tmp/opencode/race07_whole/`,
  `~/tmp/opencode/rf1_whole/`, `~/tmp/opencode/gtl_whole/`,
  `~/tmp/opencode/gsc_whole/`.
- HAT v2 sample output: `~/tmp/opencode/hat-v2-anderstorp.hat`.
- Full-run logs: `~/tmp/opencode/race07-full100-final*.log` and the 2026-11-29
  stem-resolver refresh at `~/tmp/opencode/race07-full-stem-refresh.log`.
- Read-only sources: `../Race07Complete/GameData`, `../RF1Vanilla/`,
  `../GTLSteam/`, `../GTR2Steam/`; reference API `../rfactortools/`.
- Never copy game data or third-party binaries into the repo.

## Testing reminder

Read `docs/testing-protocol.md` before any test run. Use risk-based tiers:
quick (≤60 s, small seeded sample) first for scoped changes; normal (≤5 min,
broader sampled regressions) for shared/risky code; full (unrestricted,
exhaustive sweep) only on explicit prompt or for unusually broad changes.
Never auto-escalate or start with full; repair failures before advancing.
Never run tests from hooks, commits, pre-push or generic test requests. Finish
the selected tier before any refresh, generation or conversion script — the
tests are the evidence those scripts will behave — and never run them
concurrently.
