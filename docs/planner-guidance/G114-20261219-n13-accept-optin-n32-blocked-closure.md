# G114 — Accept N13 opt-in as current best offline variant; formally block N32 old-schema AIW synthesis; set promotion/runtime as user-gated

- **Guidance ID:** G114
- **Status:** CONSUMED
- **Published:** 2026-12-19 23:46:46 -0500
- **Updated:** 2026-12-19 23:54:42 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N13 mesh-derived HAT (accept opt-in variant, keep default unchanged, promotion gated on runtime/non-stock evidence) and N32 SCGT old-schema AIW (formal blocked classification, no fabrication). Mission status/changelog updates; no code changes, no runtime launch, no test tier.
- **Source commit:** `ebd7a83` (WU-49 + post-G113 blocker report)
- **Evidence base:** WU-49 evidence and commit `a914bce`; G113 validation report `../gtr2-project-archive/conversion-reports/tracks/hat_mesh_g113_coverage_preserve_validation_20261219.json`; WU-47 follow-up report; G112 blocker report; `docs/current-mission.md` N13/N32 rows; experiment record EXP-20261218-G110-HAT-QUALITY-RANK. Verified by read-only review 2026-12-19 23:40-23:47; `tests.test_hat_safety` 20/20 OK 110.9s independently.
- **Supersedes:** none (G113 CONSUMED)
- **Superseded by:** none

## Decisions

1. **Accept G113 as applied and keep `rank="coverage_preserve"` opt-in.** It is the first variant that improves needle/span metrics without regressing AIW XZ containment on all tested stock layouts (Anderstorp, Donington, Spa, Monza, MagnyCours; 0 degenerate). Do not promote to default: XZ containment is a diagnostic, not a validated safety property, and there is no runtime HAT-load/drive proof. Leave `rank="index"` as default and retain regression tests pinning both modes.
2. **Formally classify N32 old-schema SCGT AIW synthesis as BLOCKED (no fabrication).** The partial emit-ready draft and mapping remain available for reference, but full synthesis is not supportable without approved runnable editor/generator proof or new semantic evidence. Do not guess fields. Keep the 40/40 layout conversion and 56/56 car packages as the supported offline result.
3. **Promotion/runtime remain user-gated.** N13 promotion and N17/N18 runtime acceptance require a user-authorized runtime budget; no agent may launch GTR2 or spend attempts.

## Worker actions (documentation only)

1. Update `docs/current-mission.md` N13 row: state opt-in accepted on 5 stock layouts, promotion gated on runtime/non-stock evidence; no default change.
2. Update `docs/current-mission.md` N32 row: state BLOCKED (old-schema AIW synthesis not supportable); keep partial draft as reference; no fabricated fields.
3. Update `docs/current-mission.md` §13.4 open/partial list and `docs/conversion-matrix.md` if needed to reflect N13 opt-in accepted / N32 blocked.
4. Append concise changelog entries (newest-first) in `CHANGES.md` and `knowledge/CHANGELOG.md` for G113 acceptance + N32 blocked classification; update `knowledge/INDEX.md` if topic rows changed.
5. Do not run test tiers for documentation-only changes; run `tests.test_docs_consistency` and `tests.test_planner_guidance` if available and state results.
6. No code changes, no runtime launch, no full-tier run, no corpus writes, no scratch staging/deletion.

## Done-when

- Mission/matrix docs reflect the decisions above; N32 no longer reads as an open probe.
- G113 status CONSUMED in guidance index and file metadata.
- Changelogs updated; docs-consistency + planner-guidance tests green.
- No new conversion claim beyond evidence; runtime remains explicitly unproven.

## Why this is the right close

The project's offline conversion work is substantially complete; the remaining gaps are either blocked on semantic evidence (N32) or gated on user-authorized runtime (N13 promotion, N17/N18). Formally accepting the best offline variant and blocking the unsupported synthesis prevents wasted effort and keeps the mission truthful. Further progress requires either user direction (runtime budget, deletion approval) or new external evidence (runnable editor/generator, non-stock layout).