# MACP hardening plan

Recorded 2026-12-19 from the review at `d3e63ac` (board record `b00b880`).
The [protocol](multi-agent-protocol.md) defines policy. This is the work
plan for [the helper](../macp_board.py) and its [tests](../tests/test_macp_board.py).
See [migration evidence and recovery](macp-json-plan.md) for the baseline.

## Phase 1 — Correctness and recovery

Start here. Protect evidence and prevent agents from consuming the same
resources or certifying work prematurely. Six review probes reproduced
defects despite 20 passing checks. The snapshot race is a design risk.
Use disposable repositories and synthetic reservations, never a live launch.

| ID | Change | Acceptance check |
|---|---|---|
| 1 | Require the primary worktree on the project's authoritative master branch. Refuse detached or wrong primary HEAD and unresolved Git operations. | Reproduce the detached revision 2 disappearing on return to revision 1 in a fixture. Reject before mutation. Detached linked callers still coordinate through the primary. |
| 2 | Make TEST (also conversions) and RUNTIME mutually exclusive. Keep ARCHIVE exclusive to one writer and allow unrelated read-only research. | Both acquisition orders and invalid stored combinations fail. Releasing first permits the next holder. |
| 3 | Reject overlapping transfer offers. Let the sender withdraw and the intended recipient decline. Preserve the record and ownership until acceptance. | Two recipients cannot strand the same file. A mistaken recipient can be corrected without editing JSON. Define recovery for pre-existing overlaps. |
| 4 | Require new verification evidence on every completion. Keep old evidence as history. | A checkpoint or reopened unit cannot close using only earlier evidence. Check real commit references and preserve the review gate. |
| 5 | Persist reservation, launch charge and outcome separately. | A batch cannot hide intermediate states. A crash leaves a visible reservation or charge. Cancellation needs proof of no launch and cannot refund a charged attempt. |
| 6 | Enforce explicit role-exclusive paths on claims and transfers. Reconcile Verifier test ownership, archive coordination and active-session terminology. | A Worker cannot acquire the Planner registry directly or via transfer. Document the remaining trust boundary. |
| 7 | Give readers a consistent primary snapshot under the shared coordination lock. | Board and guidance come from the same pinned commit. Reject dirty board state and avoid recursive locking. |

Use focused quick checks first, then the quick and normal tiers for shared
changes. Recheck linked-worktree contention, failed commits, revision/owner
preservation and the live board. Record results in mission §7. Never consume
real runtime attempts. Retain the Markdown navigation page and historical
records. Existing unresolved handoffs remain unresolved until reconciled.

**Decision gate:** after Phase 1, compare the cost of the next change with
returning to conversion, fidelity and playability. Continue only on evidence
of repeated coordination errors, wasted time or missed research. The later
phases are candidates, not a standing instruction to build more tooling.

## Phase 2 — Operational efficiency

8. **Implemented in WU-37.** `summary`, `pending` and `doctor` read one
   locked, pinned snapshot. Summary shows sessions, compatible availability,
   open units, review-ready candidates and guidance. Pending shows full
   units, handoffs and reservations. Doctor flags old locks, open handoffs
   and sessions without open units with safe actions. It never reassigns.
   Candidate review entries remain provisional until item 10 records verdicts.
9. **Implemented in WU-38.** Diagnostics flag open handoffs, closed/missing
   parties, sessions without open work, and old locks with explicit safe next
   steps. At WU-38 close, WU-33 remained unresolved; the helper did not infer
   a verdict or reassign it. The Planner later reconciled WU-33 from archived
   evidence (item 13). A routine push needs no follow-up board
   commit: board/session evidence is committed before the push, and push alone
   does not alter that evidence. Record any required handoff after the push
   window as §7 says.
10. **Implemented in WU-38.** Completion stores the verified commit, board
    revision, time and evidence; an independent Planner/Reviewer can record a
    verdict against that commit with its own board revision. Reopening archives
    the current verification/review pair in
    structured unit-cycle history and clears current records. Schema-2 board
    migration preserves existing current records and starts empty cycle history.

## Phase 3 — Research effectiveness

11. **Pilot complete in WU-39.** Added one JSON file per experiment with
    question, competing hypotheses/predictions, design/discriminator, resource
    ceiling, observations, confidence, decision, limitations and reconsideration
    conditions, linked to the original report, commit, guidance and historical
    WU. Retrospectively recorded G110: quality ranking reduced needle metrics
    but lost AIW containment, so it was not promoted. Keep detailed research
    and worker instructions in Markdown; no central registry or validator yet.
    At the time of the pilot, the live WU-33 handoff was unresolved; the
    Planner reconciled it later (item 13). The pilot tested retrieval and
    non-duplication against one completed experiment; assess more records only
    when future work demonstrates value.
12. **Implemented as a fielded retrieval catalog.** Added
    [`negative-results-catalog.json`](negative-results-catalog.json) with
    simulator, format, subsystem, symptom, hypothesis, technique,
    reconsideration condition and source heading for 14 reusable investigations.
    The Markdown index remains authoritative for detailed evidence. Lookup was
    exercised against the known strict-Delaunay HAT dead end by format and
    subsystem. New reusable entries update both views; no narrative was copied
    into the catalog.
13. **Delivery/effectiveness distinction recorded.** G109 is the successful
    delivery case: Worker ACK→APPLIED and independent completion evidence are
    in the [historical board archive](agent-board-archive-20261218.md#L5516);
    the guidance's targeted corpus scan fell from 112.0 s to 14.5 s isolated,
    and quick tier from 112.2 s to 58.1 s in the recorded run. G110 is the
    technical-effectiveness contrast: quality metrics improved, but AIW XZ
    containment regressed on both measured layouts, so the variant was not
    promoted. The archived Worker record documents ACK→APPLIED and the
    non-stock pairing deviation. Commit `fe998e3` records normal 726/84 with
    0 failures/errors and 10 skips; the linked report SHA-256 was independently
    checked against the archived report. **Planner reconciled and closed the
    live WU-33 handoff on 2026-12-19** from those sources; this is not a reply
    attributed to `original-worker-33`. G110 is now CONSUMED (applied with
    deviation), while the mixed technical result and no-promotion decision
    remain. The experiment JSON keeps delivery and effectiveness separate.
14. **Assessed; no duplicate summary/generator added.** The authoritative
    [mission status](current-mission.md#2-verified-state-updated-2026-12-15) and
    [conversion matrix](conversion-matrix.md) already separate simulator/source
    coverage, package/dependency resolution, structural validation, client
    loading, playability and fidelity; mission §13.4 and the board's
    `summary`/`pending` views cover priorities and MACP close-out evidence.
    Adding another periodic report would duplicate frequently updated facts and
    introduce drift. Continue updating those canonical sources with dated,
    linked measurements; add a separate summary only if a concrete retrieval
    gap appears.
15. **JSON candidates reassessed; no second migration justified yet.** A
    bounded last-100-commit filename count found: board JSON 24 commits;
    guidance README 28; current mission 46; negative-results Markdown 22;
    protocol 10; each experiment-record file 1. The board, reviews and
    experiment outcomes already use structured JSON. The negative-results
    catalog now supplies the missing fielded filter while retaining detailed
    Markdown. Guidance README is frequently changed, but the edits are mostly
    sequential lifecycle rows and no malformed-row/status divergence was found;
    current mission edits combine substantial human-readable reasoning and
    state. Frequency alone does not establish fewer errors or lower reader
    cost. Keep those Markdown sources for now; reconsider guidance-index JSON
    only if a real parse/consistency failure or measured editing benefit appears.
    Preserve prompts, policy and technical reasoning in Markdown.
