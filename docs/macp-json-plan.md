# MACP live records — proposed JSON migration

**Decision requested, 2026-12-18.** Pilot the [live board](agent-board.md)
first. Keep the [MACP](multi-agent-protocol.md) in Markdown. This proposal
does not change any live paths, rules or automation. It is not an active
Worker assignment.

## Why start with the board?

Git history at `515d300` shows the following path appearances. Reproduce with
`git log -100 --name-only --format='' 515d300` and repeat at `515d300~100`,
counting exact paths. Both windows cover a busy period on December 17–18.
These counts show edit frequency, not error rates or distinct authors.

| File | Latest 100 commits | Previous 100 | Recommendation |
|---|---:|---:|---|
| docs/agent-board.md | 71 | 62 | Pilot structured live records |
| docs/planner-guidance/README.md | 15 | 10 | Consider a second phase for the registry only |
| docs/multi-agent-protocol.md | 3 | 0 | Retain readable policy and examples |

The [archived WU-33 entry](agent-board-archive-20261218.md#L5554) used
`DONE` while verification was pending. The current Markdown guard catches
that token in a recognized row. A malformed row can escape detection and a
pipe in evidence can split a column. JSON removes those table ambiguities.
A validator must still reject an unsupported state, and a reviewer must
still assess the evidence.

Keeping Markdown with stricter checks costs least. Use it as the control.
A single JSON board preserves one atomic snapshot of interdependent claims,
locks and handoffs. Separate files per agent reduce overlapping diffs but
make duplicate claims and cross-agent transfers harder to check atomically.
Defer splitting unless measured contention survives the pilot.

## Proposed contract

Use `docs/agent-board.json` as the only editable live board after cutover.
Keep the old path as a short, stable navigation page for existing links.
Leave archives, research, review rationale and individual guidance prompts
in Markdown. Link to long evidence instead of embedding it.

Use keyed objects for sessions, units, locks, handoffs and attempt reservations.
Give each session a unique ID, role, start time and claimed paths. Reference
its ID from other records. Keep a schema version, revision and next unit
number across rotations. Example fragment for a fictional unit:

```json
{
  "units": {
    "WU-42": {
      "owner": "worker-example",
      "scope": "Check a track against its source inventory",
      "status": "in_progress",
      "commits": [],
      "evidence": [],
      "blockers": []
    }
  }
}
```

**Describe the rules agents cannot infer.** Put a short quick reference
beside the MACP board instructions. Show how to read current state, claim,
checkpoint, finish, release and recover from a stale revision. Give one valid
example and one rejected transition. Specify that absent locks are free only
after checking the authoritative snapshot. A missing or unreadable board
blocks acquisition. Document owner-only edits, allowed transitions, timestamp
format and what evidence is required for review. Skip a JSON syntax tutorial.

Use one versioned field definition in a lightweight Python validator with
actionable errors. Generate help from it. Add a formal JSON Schema only if
another consumer needs one. Check identity, permissions and transitions
against the prior snapshot separately from shape validation. For example:

- Map each §3.1 state explicitly. Store checkpoint hashes, blocked reasons
  and scoped review questions in separate fields. Only a verified
  `complete` unit with commits and evidence opens ordinary review. Reject
  `done`, unknown fields, duplicate keys, invalid types and dangling owners.
- Require timezone-aware timestamps. Warn on old locks without releasing
  them. Check exclusive resources, path collisions and authorized transfers.
  Preserve §8 reservations and prior usage. Missing budget evidence blocks
  launch. Never infer unused attempts from an empty map.
- Keep guidance IDs and acknowledgements linked to the committed index.
  Derive active IDs from that index. Do not maintain another editable list.

## Pilot and decision gates

1. **Inventory readers.** Start with AGENTS.md, WISDOM.md, MACP §§2–5 and 8,
   the knowledge index, mission §13.4.4, guidance README and the two tests
   below. Search again for old paths and check scheduled prompts and external
   consumers before cutover. A repository search alone cannot verify them.
2. **Replay in isolated fixtures.** Manually map the small live board to a
   candidate snapshot and compare every owner, path, status, lock, outstanding
   review, deviation and evidence link. Retain WU-33 as unresolved if still
   ambiguous. Preserve completed WU-34 and its evidence. Do not parse or
   rewrite historical prose. Compare the same operations with the existing
   Markdown checks in [test_planner_guidance.py](../tests/test_planner_guidance.py)
   and [test_docs_consistency.py](../tests/test_docs_consistency.py).
3. **Exercise edits through a small helper.** Offer status, validate and
   targeted updates with a dry-run diff. Under the existing Git common-dir
   lock, reread the primary snapshot, reject stale revisions, validate the
   proposed transition, and serialize deterministically with stable ordering.
   Write a secure temporary sibling, flush and atomically replace. Recheck
   and commit only owned paths under MACP §5. On commit failure, stop and
   reconcile the dirty snapshot before another writer acts. JSON alone
   provides no concurrency protection.
4. **Decide using results.** Run targeted quick checks first. Include two
   competing writers, interruption before replacement, a stale release,
   unauthorized edits, duplicate IDs, a missing evidence field, exhausted
   attempts, Unicode and literal pipes. Require zero lost records, one winner
   per contested claim, no silent status promotion, unchanged unrelated
   records and a readable diff. Compare rejected bad edits, steps and changed
   lines with Markdown. Stop if the helper adds effort without preventing
   additional errors. Run normal for shared tooling before adoption.
5. **Cut over only after a separate implementation decision.** Pause writers,
   reconcile active claims, take a fresh snapshot and validate parity. Commit
   data, helper, documentation, reader changes and guards together. Verify
   from the primary and a linked worktree before resuming. Never dual-write.
   To roll back, pause again, reconcile intervening JSON edits into the last
   Markdown snapshot, verify budgets and handoffs, then restore readers and
   records together in a new commit. Never reset shared history.
6. **Reassess the guidance registry after one complete handoff.** If duplicate
   status edits remain a source of errors, move mutable lifecycle data to
   `docs/planner-guidance/index.json` keyed by guidance ID. Keep authored
   prompts immutable and distinguish historical header status from current
   registry status. Derive any Markdown view. Verify links, supersession,
   active scopes and publication in one commit before switching readers.

The [general backlog](current-mission.md#7-improvements--new-ideas-backlog)
tracks the separate question of other frequently edited Markdown files.
