# Agent board — live claims, locks, handoffs

Protocol: `docs/multi-agent-protocol.md`. Edit **only your own section**.
Timestamps: `YYYY-MM-DD HH:MM:SS ±HHMM`. This board is a claim/lock register,
not a second mission doc — verified state still lives in
`docs/current-mission.md`.

---

## Worker session 2026-12-16 (active)

- Role: Worker / Executor
- Task: reviewer-plan-20261216 §2 + §4 cell 1 — land material/mesh-table/ISI-media
  fix (including GMT Table-A generation for engine HAT/raycast) and prove GSC
  Velopark converted-track runtime entry
- Claimed files: `gmt_layout.py`, `track_to_gtr2.py`, `tests/test_gmt_layout.py`,
  `docs/current-mission.md` (task hunks), `CHANGES.md` (new entry),
  `docs/format-findings.md` / `docs/negative-results-index.md` (evidence hunks),
  `docs/agent-board.md` (this section), `docs/reverse-engineering-playbook.md`,
  `knowledge/topics/gtr2-runtime-re.md`, `knowledge/INDEX.md` (own row), plus
  narrow policy bullets in `AGENTS.md` / `WISDOM.md` (user-directed binary-RE
  documentation policy, 2026-12-16 17:15 -0500)
- Adopting WIP: yes — the dirty `gmt_layout.py` / `track_to_gtr2.py` /
  `tests/test_gmt_layout.py` observed by reviewer at 16:54 are this worker's
  in-progress §2 changes; owner is active.
- Locks: CONVERSION LOCK (Velopark v4 regen), RUNTIME LOCK (standalone Wine
  :79 cell 1 test) — released after each bounded run; TEST LOCK for targeted
  / quick / normal tiers
- Started: before 2026-12-16 16:54 -0500; active 2026-12-16 17:05 -0500
- Budget/tests: targeted gmt_layout + new table/decrypt/disambiguation tests,
  quick/normal per testing protocol, ≤4 runtime entry attempts
- Status: ACTIVE — table-A root cause found (missing Table A made engine HAT
  build write 0-record cache then crashed SpecialFX::Init); implementing and
  validating next. Reviewer-plan §3 disk cleanup + §7 truth pass queued after §2.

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
- Sole-agent mode: \<none / ACTIVE from \<timestamp\> per protocol §1.2 — planner→worker→verifier loop in this section's sequence\>
- Task:
- Claimed files:
- Locks (TEST/RUNTIME/none):
- Started:
- Status: ACTIVE / DONE (commits: \<hashes\>) / BLOCKED (needs: \<exact decision\>)
