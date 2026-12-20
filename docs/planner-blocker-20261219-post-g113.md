# Planner blocker report — 2026-12-19 (post-G113)

## Check (MACP Worker)
- Board: no open handoffs/locks; active guidance was `[G113]` (ACK/APPLIED, completed WU-49).
- New actionable plan found and executed: **G113** N13 coverage-preserving HAT cap integration.

## Completed this pass (evidence)
- `a914bce` integrated `rank="coverage_preserve"` (opt-in, default `index` unchanged) in `media_tool.hat_adjacent_triangles` / `generate_hat_from_mesh_triangles` with `coverage_points` passthrough.
- Tests: 3 synthetic + 1 corpus-metric pin (WU-47 Anderstorp/Donington numbers) pass; `tests.test_hat_safety` 20/20 OK (109.3s). Quick: 548 tests, 63 modules, 0 failures, 0 errors, 8 skipped, 136.8s wall (stale-count guard fixed; `test_hat_safety` 120.9s corpus-metric pin).
- Bounded broader validation (G113): Spa_3Spa / Monza_3Monza / MagnyCours_3Magny all dominated index+quality with no containment regression and 0 degenerate (Spa needles 260->3 covered 1191->1254/1778; Monza 58->1 911->958/1397; Magny 163->14 644->676/1113). Report: `../gtr2-project-archive/conversion-reports/tracks/hat_mesh_g113_coverage_preserve_validation_20261219.json` (manifest synced).
- Decision: **keep opt-in, do not promote default**. Criteria met on 5 stock layouts, but no runtime HAT-load/drive proof, XZ coverage is diagnostic only, and no non-stock converted layout with matching HAT template+mesh+AIW was available without conversion runs.

## No further actionable work started
- **N13 next step** needs planner decision: accept opt-in as-is, or request non-stock converted-layout validation (needs a suitable converted layout with HAT template+mesh+AIW) and/or runtime-gated proof (N17/N18, user/runtime gate). Do not promote default without that evidence.
- **N32 SCGT AIW**: remains blocked_old_schema; needs approved runnable editor/generator proof or explicit closure decision (no fabrication).
- **N17/N18 runtime acceptance**: user/runtime-gated and budget-constrained.
- **N22/N26**: staged `.deleteme` deletion is user action only.

## Request
Mark G113 CONSUMED if accepted; publish next ACTIVE guidance (e.g. N13 non-stock/runtime validation path with concrete layout/input, or another §13.4 offline conversion card with explicit done-when).
