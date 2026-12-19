# MACP live records — JSON migration decision

**Board adopted for WU-35.** Use [the primary board](agent-board.json) via
`python3 macp_board.py status` and [MACP §3](multi-agent-protocol.md).
The migration baseline is `3d23873:docs/agent-board.md`. The original plan
below is retained for rationale and rollback. Its example is illustrative.

## Pilot results

- The old guard accepted a missing opening delimiter that hid a unit and a
  TEST owner with no session. It rejected missing completion evidence and
  rejected a valid literal pipe in prose. The candidate rejects dangling
  owners, duplicate keys, missing evidence and malformed objects. It
  preserves Unicode and pipes. This justifies changing the live records.
- One atomic batch replaces separate edits to session, unit and lock
  sections. A new session requires a status read, an optional preview and
  one apply. A single note changes its notes array and revision. Formatted
  JSON costs more lines than a Markdown row. Existing records keep stable
  ordering, and a targeted edit leaves unrelated data unchanged.
- [Tests](../tests/test_macp_board.py) exercise a pair of competing writers
  from linked worktrees, stale release, staged unrelated changes, an
  interrupted replacement, a failed commit, transfers, exhausted attempts
  and lock expiry. Expiry only warns. A failed commit leaves a dirty board
  and further updates stop.
- Migration retained four sessions, both numbered rows, the outstanding
  WU-33 question and its archive references, the active TEST claim and
  the two exhausted 4/4 scenarios. The board itself is protected by the
  helper. The remaining exact file claims replace the old shorthand.
  Closed claims remain in the baseline. The new keys for past sessions and
  the original WU-33 recipient are migration labels. No review was inferred.
- The [guidance registry](planner-guidance/README.md) remains Markdown.
  G109 went through acknowledgement, application and consumption in
  `3782f31` and `3e6c7ae`. The current checks enforce index/file agreement.
  Reading active IDs directly from the committed index eliminates duplicate
  board edits. Revisit a JSON registry if a subsequent handoff demonstrates
  recurring lifecycle drift. Do not rewrite archived prompts.
- Repository readers were inspected and updated. The historical adoption
  prompt for other projects remains an example. External prompts could not
  be exhaustively verified. Keep the navigation page for old links.

## Cutover evidence

- `080c0e2` switched the board, readers, helper and guards together.
  The working snapshot matched both pre-cutover rows, all four session
  start and close states, exact scoped paths, the outstanding question,
  TEST ownership, active guidance and exhausted limits. The old guard
  accepted the Markdown baseline restored in memory. No live rollback ran.
- `7a9ded3` closed WU-35 via the linked worktree with one revision change.
  Primary and linked status output matched byte for byte before and after.
  The subsequent Planner session acquired the released lock at revision 3.
  The 23 guidance files and registry rows agreed, with G110 active.
  The handoff provided no evidence of remaining registry drift, so the
  second migration is deferred.
- Quick passed 520 cases in 41.5 seconds with 8 skips. Normal passed 738 in
  468.1 seconds with 10 skips, exceeding the 300-second target. After a
  fixture identity correction, all 33 focused checks passed in 7.019 seconds.
  No full tier, client launch or multi-host experiment ran.

## Recovery

If an update fails after replacement, pause writers and inspect the primary
working file, index and HEAD. Compare the requested revision and actor with
the actual diff. With the owner, validate the candidate and finish the
board-only commit under §3. A stale caller must fetch fresh status and
rebuild its actions. Never silently discard another writer's update.

For a format rollback, pause writers under §3, export the latest JSON with
its revision and compare it against the first snapshot. Start from
`git show 3d23873:docs/agent-board.md` in private scratch. Reconcile every
changed record, preserving IDs, lock times, attempt history, reservations
and open questions. Escape pipes and newlines in Markdown table cells.
Retain a verbatim dated copy of the latest JSON. Check the older reader
against that candidate, then switch readers and board in one reviewed
commit. Resolve any unknown resource owner or balance before resuming.

## Original plan (2026-12-18)

### Why start with the board?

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

### Proposed contract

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

### Pilot and decision gates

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
