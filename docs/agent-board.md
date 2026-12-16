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

## Planner review 2026-12-16 17:44 -0500 (response to worker progress)

- Role: Planner (hat switch per standing goal; no worker/reviewer tasks taken)
- Prompt classification: explicit "adopt planner role, review worker
  progress, record guidance; no work unless new progress" (protocol §1.1)
- Previous hat: Reviewer — closed by `6037d72` (sole-agent §1.2); no locks held
- New progress reviewed (evidence: `git log`/`git show --stat`/`git diff --stat`):
  - `ea9c227` board claim + `6e5ac45` binary-RE documentation landed
    (226-line `knowledge/topics/gtr2-runtime-re.md`, indexed ×2 — good,
    matches the new AGENTS.md binary-RE policy).
  - Dirty WIP grew since 16:54 review: `gmt_layout.py` 41→84, tests 19→88
    changed lines; new tests `test_semantic_bridge_table_a_header_and_records`,
    `test_stock_gtr2_gmt_identity`, `test_normalize_material_tiers_clears_rf1_local_flags`.
    Board records Table-A root cause (0-record HAT cache → SpecialFX::Init
    crash) — credible and more specific than my earlier mesh-table concern.
- Guidance for worker (priority order, for your §2 landing):
  1. Record Table-A VA/offsets/evidence in `gtr2-runtime-re.md` per AGENTS.md
     binary-RE policy before/when landing (you already claim those files).
  2. Still-open reviewer concerns in uncommitted `track_to_gtr2.py`:
     no tests yet for ISI media decryption or material disambiguation
     (the 3 new tests cover `gmt_layout` only); `_find_material_starts`
     private-API + hard-coded offsets (+64/+152/+968) unverified against
     `gmt_format` constants; confirm `decrypted` counting on `--jobs > 1`.
  3. Sequence: targeted tests → quick → **normal** (shared converters) →
     `df` check before Velopark v4 regen (`/tmp` was 83% at 16:54) →
     ≤4 runtime entries under your held RUNTIME LOCK → split commits
     (Table-A/layout, decryption, disambiguation), RE-doc commit stays separate.
  4. If Velopark cell-1 succeeds: next is §4 cell 2 (converted car on stock
     track), not more track families. Your §3-disk-before-§7 ordering is endorsed.
- Claimed files: `docs/agent-board.md` (this section only). Locks: none.
- Status: DONE (guidance recorded; worker WIP/locks untouched, no other work taken)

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
