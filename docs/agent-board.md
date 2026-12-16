# Agent board — live claims, locks, handoffs

Protocol: `docs/multi-agent-protocol.md`. Edit **only your own section**.
Timestamps: `YYYY-MM-DD HH:MM:SS ±HHMM`. This board is a claim/lock register,
not a second mission doc — verified state still lives in
`docs/current-mission.md`.

---

## Worker session (other agent, active at protocol adoption)

- Role: Worker / Executor
- Task: reviewer-plan-20261216 §2 — land the material/mesh-table/ISI-media fix
- Claimed (dirty in tree at 2026-12-16 17:00 -0500, do not touch):
  `gmt_layout.py`, `tests/test_gmt_layout.py`, `track_to_gtr2.py`
- Locks held: none recorded
- Started: before 2026-12-16 16:54 -0500 (WIP observed by reviewer session)
- Status: IN PROGRESS — reviewer committed around this WIP (`019ed6f`),
  path-scoped; WIP untouched. Worker: please confirm/adopt this entry.

## Reviewer session 2026-12-16 (this protocol's author)

- Role: Reviewer / Planner (closed at turn end)
- Task: reviewer plan (`019ed6f`) + this multi-agent protocol
- Claimed/released: `docs/reviewer-plan-20261216.md`,
  `docs/multi-agent-protocol.md`, `docs/agent-board.md`,
  `knowledge/INDEX.md` (own rows only), `AGENTS.md` (pointer line),
  `WISDOM.md` (pointer bullet)
- Locks held: none (docs-consistency test run, 8 tests OK, completed)
- Status: DONE — no dirty files left by this session; worker WIP above
  deliberately preserved. Next: worker executes reviewer-plan §§2–4.

---

<!-- New sessions: copy the block below, fill in, keep sections short. -->

## \<Role\> session \<YYYY-MM-DD\>

- Role:
- Prompt classification: \<explicit role / implied by request type / role-neutral (no switch)\> (protocol §1.1)
- Previous hat: \<role closed out how (commits / parked files) — or "none (session start)"\>
- Task:
- Claimed files:
- Locks (TEST/RUNTIME/none):
- Started:
- Status: ACTIVE / DONE (commits: \<hashes\>) / BLOCKED (needs: \<exact decision\>)
