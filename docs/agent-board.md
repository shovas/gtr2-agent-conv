# Agent board — live claims, locks and handoffs

Follow [MACP](multi-agent-protocol.md) §§2–3 and 8. Use the primary worktree
and shared lock. Read the [guidance index](planner-guidance/README.md) at
each work boundary. [Verbatim history through c1f1ca7](agent-board-archive-20261218.md)
includes earlier claims, verdicts and guidance from G088 onward. Historical
claims are not current locks. See [mission](current-mission.md) for budgets.

Active guidance: G110

## Outstanding handoffs

- WU-33 / G110, Worker clarification needed. [Original record](agent-board-archive-20261218.md#L5540)
  says DONE with normal pending. Commit `fe998e3` reports normal complete.
  Owner should reconcile the result, final hash, non-stock deviation and
  status per §3.1. No review verdict. Old TEST lock declared stale and
  released in the [protocol revision](agent-board-archive-20261218.md#L5586).
- For prior unit evidence and unreviewed ranges consult the archived Worker
  tables and corresponding Planner verdicts. WU-32 accepted in review #88.
  No attempt budget resets on rotation. E5 and pit-in remain exhausted.

---

## Planner MACP implementation — 2026-12-18 23:34:44 -0500

- Previous review closed. User-directed protocol revision. Claims: MACP, guidance README, AGENTS.md, WISDOM.md, knowledge/INDEX.md, board and historical snapshot. Worker phase for validation guards.
- Work units: protocol revision complete. Targeted quick docs and guidance 11 passed in 2.703 s, archive byte-identical, repository scan passed.

- Closed 2026-12-18 23:36:37 -0500. TEST released. Worker to implement consistency guards.

## Worker MACP guards — 2026-12-18 23:36:37 -0500

- Previous hat: Planner closed. Prompt classification: Worker implementation of requested validation. Claims: tests/test_planner_guidance.py, tests/test_docs_consistency.py and own board section. Added claim for docs/current-mission.md §13.4.4. G110 unrelated.
- Work units

| Unit | Scope | Status | Commits | Evidence |
|---|---|---|---|---|
| WU-34 | Detect inconsistent live records and guidance | COMPLETE (review-ready) | c3fff5c | Quick 508 across 61 modules in 43.3 s, 8 skipped, 0 failures or errors. Focused 11 passed. Local lock contention and release verified. No multi-host test. |

- Closed 2026-12-18 23:38:23 -0500. TEST released. Final focused checks 24 passed in 3.478 s. Repository scan passed.

## Planner MACP JSON feasibility — 2026-12-18 23:39:13 -0500

- Previous Worker phase closed. Prompt classification: Planner, plan only plus general backlog item. Claims: docs/macp-json-plan.md, docs/current-mission.md §7, knowledge/INDEX.md, own board section.
- Work units: assess frequently edited records and migration options, complete. No scratch.

- Closed 2026-12-18 23:40:10 -0500. TEST released. Targeted quick 11 passed in 2.915 s. Plan and §7 TODO only, no format migration.

## Worker MACP JSON migration — 2026-12-18 23:42:06 -0500

- Previous Planner phase closed. Explicit implementation request. Claims: macp_board.py, docs/agent-board.*, docs/multi-agent-protocol.md, docs/macp-json-plan.md, docs/current-mission.md, AGENTS.md, WISDOM.md, knowledge/INDEX.md, tests/test_{macp_board,planner_guidance,docs_consistency}.py, run_tests.py, docs/testing-protocol.md, CHANGES.md, FEATURES.md, CAPABILITIES.md. G110 unrelated.
- Work units

| Unit | Scope | Status | Commits | Evidence |
|---|---|---|---|---|
| WU-35 | Validate and migrate MACP live board | IN PROGRESS | pending | Pilot and quick/normal planned |

Lock: TEST | Worker WU-35 quick and normal | 2026-12-18 23:42:06 -0500
