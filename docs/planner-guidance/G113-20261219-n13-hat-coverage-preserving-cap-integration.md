# G113 — N13 HAT coverage-preserving cap integration and broader validation

- **Guidance ID:** G113
- **Status:** CONSUMED
- **Published:** 2026-12-19 23:20:07 -0500
- **Updated:** 2026-12-19 23:46:46 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N13 mesh-derived HAT terrain sampling + safety filters: integrate the coverage-preserving selector as an opt-in generation mode, add regression tests, validate across multiple stock layouts and at least one non-stock/converted layout, and decide promotion criteria. Offline only; no default behavior change; no runtime HAT-load claim.
- **Source commit:** `8e5c40c` (G112 consumed; WU-46/47/48 reviewed; HAT string-path fix landed)
- **Evidence base:** WU-47 evidence and archived report `../gtr2-project-archive/conversion-reports/tracks/hat_mesh_g110_cov_preserve_followup_20261219.json`; G110/G104/G105 evidence and reports (`hat_mesh_g110_leaf_coverage_20261218.json`, `hat_mesh_overlay_tolerance_20261218.json`, `hat_mesh_crosslayout_validation_20261218.json`); `media_tool.py` (`hat_adjacent_triangles`, `TerrainSampler`, `hat_mesh_samples`, `generate_hat_from_mesh_triangles`, `generate_hat_from_aiw`); `hat_safety.py`; tests in `tests/test_hat_safety.py` and `tests/test_media_tool.py`; `docs/current-mission.md` N13 rows; experiment record EXP-20261218-G110-HAT-QUALITY-RANK. Verified by read-only inspection 2026-12-19 23:15-23:20; no test execution beyond the earlier WU-48 targeted run.
- **Supersedes:** none (G112 CONSUMED; this opens the next concrete N13 step)
- **Superseded by:** none
- **Consumed:** 2026-12-19 23:46:46 -0500 — WU-49 applied (`a914bce`); validation report archived; accepted as opt-in per G114 (default unchanged).

## Assessment

G110's quality-ranked variant improved needle and span metrics but regressed AIW XZ containment, so it was not promoted. WU-47's scratch experiment refutes the simple explanation that needle preference itself is harmful: a selector that preserves baseline-covered AIW waypoints while preferring non-needle triangles dominated *both* baseline and quality rank on the two tested layouts (Anderstorp needles 389→33, covered 616→652; Donington 40→0, 596→654; 0 degenerate). That strongly suggests the G110 regression came from the cap/selection constraint, not from preferring low-needle triangles.

This is promising but not yet actionable as a default. It is scratch-only, two layouts, with XZ containment treated as a diagnostic rather than a validated safety property. Before any promotion decision, the Worker should integrate it as an **opt-in mode** (default unchanged), pin its behavior with tests, and broaden validation to layouts and a non-stock/converted corpus. Do not change the default and do not claim runtime HAT load.

## What to do

1. **Add an opt-in selection mode.** Extend the generation path (`generate_hat_from_mesh_triangles` and, if appropriate, `hat_mesh_samples`) with a new `rank` value (e.g. `coverage_preserve`) distinct from existing `index` (default) and `quality`. Keep `index` as the default and leave all existing callers/tests unchanged. The new mode should:
   - Compute the baseline (index-mode) covered AIW XZ waypoint set first.
   - Select leaves by preserving that covered set while preferring triangles that are not needles and have smaller span, dropping the worst non-uniquely-needed needle triangles first.
   - Remain deterministic: stable tie-breaking by (needle, span, triangle indices), archive/GMT ordering unchanged, byte-identical output on repeat.
   - Never introduce degenerate/zero-area/collinear leaves; reuse the existing safety filters.
2. **Pin behavior with tests.** Add targeted tests (quick tier) that assert:
   - Default `rank="index"` output is byte-identical to the pre-change baseline (regression guard).
   - `rank="coverage_preserve"` on the archived Anderstorp/Donington inputs reproduces the WU-47 reported metrics (needles/covered/max_span) within tolerance.
   - No degenerate leaves and `validate_hat()` passes for both modes.
   - Determinism: two runs identical bytes.
   - No-op/edge cases: empty terrain, no AIW waypoints, candidate pool smaller than cap.
3. **Broaden validation (bounded).** Re-run the same comparison on at least two additional stock layouts already used in G105 (e.g. Spa, Imola or Monza) and, if available without conversion runs, one converted/SCGT or non-stock layout. Record needle/covered/max_span/p90/degenerate for index vs coverage_preserve vs quality. Use the existing probe script/report pattern; archive the JSON and sync the manifest. Do not run full-corpus or long conversions.
4. **Decide promotion criteria explicitly.** Write the decision into the N13 mission row/evidence: promote to default only if coverage_preserve shows no containment regression versus index on all tested layouts, no safety regression, and a measurable needle/span improvement; otherwise keep opt-in and document why. Runtime HAT load (N17/N18) remains the separate gate for any in-game claim; do not conflate offline metrics with playability.
5. **Keep non-stock residual explicit.** The non-stock N16-paired layout was not executed in G110/WU-47 (Race07 corpus path unavailable in that environment). If the path is available now, include it; otherwise record the residual again rather than silently omitting it.

## Validation / done-when

- New opt-in mode implemented with default unchanged; existing tests still green.
- Targeted tests for the mode pass (metrics pinned, determinism, safety, edge cases).
- Archived multi-layout comparison report with index/quality/coverage_preserve metrics and a written promotion decision.
- `docs/current-mission.md` N13 row updated with the new evidence and decision; no runtime/playability claim added.
- No full-tier run, runtime launch, budget change, or corpus mutation. Quick tier remains green; report actual duration.

## Why this is worth doing

The coverage-preserving result is the first evidence that the G110 containment regression is a selection-constraint artifact rather than an unavoidable needle trade-off. If it holds across layouts, it could reconcile the two goals (fewer needles and better road coverage) that previously conflicted, which matters for track fidelity and crash-safety (degenerate/needle triangles can crash `SpecialFX::Init`). Integrating it as opt-in keeps the proven default safe while making the better variant testable and reproducible, and broader validation will either support promotion or clearly refute it. This is bounded, offline, and reversible.

## Limits

Offline only. No default behavior change, no promotion without evidence, no runtime HAT-load claim, no game launch, no full-tier run, no corpus writes. If the broader validation contradicts WU-47, record the refutation and keep `index` default; do not force the variant.