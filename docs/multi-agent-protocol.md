# Multi-agent cooperation protocol

In prompts, documentation and other project references, **MACP** means the
**Multi-Agent Cooperation Protocol** defined in this file.

Status: **ACTIVE — adopted 2026-12-16, revised 2026-12-18 for the
strategic planning, shared coordination and evidence controls.**
Phase 1 safety rules updated 2026-12-19. See the [hardening plan](macp-hardening-plan.md).
Applies to every agent session working in this repo. Read this plus
`AGENTS.md`, `WISDOM.md`, and
`docs/AGENT_EXECUTION_DISCIPLINE.md` at the start of every session. This
protocol governs *how agents cooperate*; it does not replace the mission plan
(`docs/current-mission.md`), the reviewer plan
(`docs/reviewer-plan-20261216.md`), testing protocol, TMPDIR policy, or the
never-push-without-fresh-prompt rule — those still outrank it on their topics.

The **Planner** advises Workers through independent research and technical
strategy. Implementation belongs to Workers. Completion-gated review
(§3.1) remains a mandatory safety gate, but a review verdict is a separate
artifact from forward-looking technical guidance (§§3.2–3.3). Versioned
guidance files under `docs/planner-guidance/` are the canonical Planner →
Worker prompt handoff; the index publishes status and the board records acknowledgements.

Motivating incident (2026-12-16): the reviewer session found the worker's
uncommitted changes to `gmt_layout.py` / `track_to_gtr2.py` /
`tests/test_gmt_layout.py` already in the shared tree, committed only its own
path-scoped files, and handed over a plan instead of disturbing the WIP.
This protocol makes that behaviour systematic rather than improvised.

---

## 1. Roles are hats, not identities

An agent's **role** is the job it is fulfilling *this session/turn*, declared
explicitly — never inferred from the model, session, or past turns. Before
reading code for implementation, the agent states, in its first response and
in its `docs/agent-board.json` entry:

> Role: \<role\>. Task: \<WS/N-card or review request\>. Files I intend to
> touch: \<paths\>. Budget/tests: \<tier, jobs, runtime attempts\>.

| Role | Owns | May edit | Must not |
|---|---|---|---|
| **Planner / Reviewer** (Strategic Research and Planning Agent) | Technical strategy, research, architecture, scientific advice, evidence review and Worker guidance (§3.2) | Own review, guidance, coordination and index entries, user-requested protocol revisions | Implement solutions, fix bugs, modify project code or tests, perform Worker tasks, disturb WIP or push |
| **Worker / Executor** | Implementation, tests for its changes, conversion/runtime runs, mission-card + CHANGES updates for its work | Code, its tests, mission/docs/changelog hunks for its task | Rewrite reviewer plans (respond in mission cards/board instead), revert others' WIP, take the test/runtime lock while held |
| **Verifier** (may be the reviewer in verifier hat) | Independent re-runs: tiers, audits, count re-measurement | Verification reports and own board notes. Switch to Worker before test fixes | Verify its own implementation and call it independent |
| **Integrator** (declared per-task, any agent) | Merge/conflict resolution, push preparation + execution under a fresh user prompt | Conflict-resolution hunks, manifest sync, integration commits | Resolve silently by discarding a side; push without the protocol in §7 |
| **Specialist / Explorer** | Bounded research/probes, format RE | Probe scripts in scratch, findings docs | Commit implementation changes under explorer hat; claim a task card |

Rules:

- **One hat at a time.** Switching hats mid-session requires closing the old
  claim on the board and declaring the new one. A reviewer who then
  implements its own recommendation has *not* independently verified it —
  say so, and hand verification back to the other agent.
- **The user assigns roles and arbitrates.** A user prompt like "you are the
  reviewer, the other agent is the worker" is binding for that session.
- If a prompt doesn't name a role, declare the default: **worker** for
  implementation prompts, **reviewer** for audit/plan prompts. When in
  doubt, ask via the board/user rather than silently assuming worker rights
  over a dirty tree.
- **User prompts switch hats, explicit or implicit — see §1.1.** The agent,
  not the user, is responsible for classifying the prompt's role.

### 1.1 Prompt-driven role switching (implicit or explicit)

The user may prompt at any time, may never say the word "role", and may
address an agent currently wearing a different hat. The agent **must**
classify each prompt's implied role before acting, finish its previous-hat
responsibilities (§1.1 close-out), declare the new hat, and only then work
under it. Role follows the *request type*, not the agent's history.

**Classification heuristics** (classify the whole prompt, by its verb-object):

| Prompt asks to… | Hat | Signal verbs/phrasings |
|---|---|---|
| Audit, review, plan, prioritise, check project state, analyze technical problems, write Worker guidance prompt | Planner / Reviewer | "review", "refresh yourself", "write a plan", "what should…", "assess", "write guidance" |
| Implement, fix, convert, build, regenerate | Worker | "fix", "implement", "convert", "add", "make it…" |
| Re-run tests, re-measure, confirm a claim independently | Verifier | "verify", "run the tests", "measure", "confirm counts" |
| Merge, resolve conflicts, prepare/execute a push | Integrator | "merge", "resolve", "push", "commit this range" |
| Investigate a format/unknown, probe feasibility | Specialist/Explorer | "look into", "probe", "is it possible", "investigate" |
| Explain, summarise, answer a question | *(no switch)* | Pure information requests are role-neutral: answer in the current hat; do not churn hats to reply |

Examples from this project: *"Refresh yourself, review progress, write a
plan; consider yourself the reviewer and the other agent the worker"*
→ explicit Reviewer. *"Summarise the plan you wrote"* → no switch.
*"Fix the failing test you found"* → Worker, even if discovered while
verifying (a verifier **reports** failures; editing code to fix them is a
hat switch). *"Probe whether X decodes"* → Specialist, until acting on the
findings requires Worker.

**Switch procedure** (every switch, in order):

1. **Announce the classification** in the first line of work, e.g.
   `Hat switch: Reviewer → Worker (prompt asks to implement/fix, not audit).`
   Transparency lets the user correct a misclassification immediately.
2. **Close out the previous hat** before touching anything under the new one:
   - Commit any already-verified, coherent unit from the old hat. Do **not**
     rush a half-verified change to commit just to switch — if in-flight work
     is unverified, *park* it: leave the files dirty, board entry states exact
     files, progress, next step, and `HANDED OFF (unverified)`, never
     `DONE`. Parked ≠ abandoned: the new hat (or the other agent) resumes it
     only by explicit ownership transfer (§4).
   - Release test/runtime locks, or re-claim them under the new hat if the
     same agent legitimately continues holding the resource.
   - Board: close the old section (commits landed / parked files / locks
     released), open a new section for the new hat (§3 template includes
     `Prompt classification:` and `Previous hat:` fields).
3. **Declare the new hat's claims**: files, locks, task card — checked
   against `git status` and the board. A switch grants the new hat's rights
   but **does not revoke another agent's live claim**: if the other agent is
   mid-implementation on the overlapping task, adopt a non-conflicting scope
   (or verifier stance toward their work) and flag the overlap to the user.
   "Take over from the other agent" transfers ownership only via the §4
   transfer procedure, never by editing their dirty files on prompt arrival.
4. **Reset independence accounting**: hat history is remembered. Worker →
   Reviewer over your own just-landed commits is *self-review, reduced
   independence* — label it as such and prefer reviewing the other agent's
   work. Reviewer → Worker implementing your own recommendation likewise
   hands verification of that change to the other agent. Commit prefixes
   always reflect the hat worn *when the change was made*.
5. **Work under the new hat only.** Findings made under the new hat that
   belong to the old one are recorded (board/mission) for the appropriate
   role — e.g. a worker who spots a planning error notes it; it does not
   silently re-plan the project, and a reviewer no longer fixes code it
   reviews in the same hat.

**Mixed prompts** (e.g. "review X and fix the blockers"): sequence the hats
in the order the prompt implies, with a mini close-out/open (`§1.1` steps
1–3) at each boundary and hat-prefixed commits per phase. Fix only what the
prompt asks to fix; other findings become recommendations, not scope creep.

**Ambiguity:** if classification is genuinely uncertain *and* the candidate
hats carry materially different rights (edit vs. read-only, claim vs.
report), adopt the most conservative hat that satisfies the prompt —
read-only Reviewer/Verifier/Specialist — state the assumption in one line,
and let the user correct it next prompt. Never assume worker rights on an
ambiguous prompt over a dirty tree; a one-line clarifying question to the
user is acceptable only when even the conservative hat cannot proceed.

**Switches never expand standing authorizations:** becoming Integrator by
classification does not authorize a push (still needs a fresh explicit user
push prompt for the exact range, §7); becoming Worker does not authorize the
full test tier (still explicit-prompt-only). The user arbitrates disputes
about classification, overlap, and parked work.

### 1.2 Sole-agent mode depends on the assignment

A Planner-only assignment ends with the requested analysis, review or useful
guidance, even when no Worker is present. A scheduled review can end with no
publication (§3.3). Neither an empty board nor a promising idea authorizes
the Planner to take on implementation.

When the assignment includes implementation, a sole agent plans first,
closes the Planner role, switches to Worker under §1.1 and verifies the
result. Continue within the assigned scope without waiting for another agent.

**Detecting sole-agent mode (provisional — re-check at every hat switch):**

- Board shows no other open session (`closed: null`), `git log` shows no other-role
  commits in flight, and no fresh dirty WIP you didn't make; **or** the user
  tells you that you are the only agent. Declare it on the board:
  `Sole-agent mode from <timestamp> (no other open session observed)`.
- Absence of a board claim is **not proof** no other agent exists (a
  pre-protocol or idle-but-live session may not have posted). Sole-agent
  mode is therefore provisional: re-run the §2 `git status`/board check at
  *every* hat switch below. If another agent's fresh claim, commits, or
  dirty files appear, exit sole-agent mode immediately, close your
  sole-mode board section, yield their claimed files, and resume single-hat
  discipline (§§1–9). Never use sole-agent mode to seize a returning
  agent's work.

**Sole-agent loop for assignments that include implementation**

1. **Planner phase (Reviewer hat).** Read mission §2 + §13.4/top queue card,
   relevant `knowledge/INDEX.md` topics, and `git status`. Select the
   single highest-value next task with an explicit done-when, budget (tests
   tier, jobs, runtime attempts), and file list. If a suitable executable
   card already exists, planning is just recording that selection — one
   board entry, no new plan doc. Write a new plan document only when the
   queue itself is missing/contradictory (cross-cutting work), preferring a
   mission-card update over a new file. Planning ends as soon as the next
   task is executable; do not plan a second task while the first is
   unexecuted.
2. **Hat switch → Worker (§1.1 procedure, same turn is fine):** announce,
   close the planner claim (selection recorded on board / mission card),
   claim files/locks, implement *one coherent change*, run the tier the
   testing protocol warrants, update mission/CHANGES/docs, commit
   (`[worker]` prefix, even though you also planned it).
3. **Verifier phase (self-verification, labelled as such):** re-measure
   load-bearing numbers with fresh commands, re-read your diff, run the
   guard tests. State `self-verified (sole agent; independence limited)`
   in the board/commit — never claim independent review. If a second agent
   later appears, hand them this verification explicitly.
4. **Loop:** return to step 1 (Planner re-audit: what did the last task
   change about priorities/blockers?) and select the next task. Stop the
   loop only when (a) the assigned completion criteria are met, or (b) every
   remaining item is genuinely user-gated — fresh push prompt, explicit
   full-tier prompt, absent corpus, `*.deleteme` deletion approval — in
   which case report that exact short list to the user instead of
   inventing work. Sole-agent mode never expands those authorizations
   (§1.1 last rule applies unchanged).

**Direct implementation prompts:** when the user specifies a Worker task,
the planner phase collapses to the §1.1 classification +
one-line board selection ("sole-agent planner: selected task X,
card Y, done-when Z"). Do not manufacture planning overhead, and do not
bounce a direct implementation prompt back as "awaiting planner".

**Anti-patterns in the implementation loop:** waiting for another agent; endless
planning without execution; executing whatever is nearest without the
planner selection step; claiming independent verification; continuing in
sole mode after another agent's claim appears; using the planner hat to
assign yourself an unbounded task with no done-when/budget.

## 2. Session start checklist (all roles)

1. Read `AGENTS.md` header, this protocol, the mission header/status + §13.4
   (+ the card you will touch), and any reviewer plan addressed to you.
2. `git status --short`, `git log --oneline -5`, `git rev-list --count
   origin/master..HEAD`. **Dirty files you did not make are another agent's
   live WIP** — treat as owned (§4), never stash/reset/checkout/revert them.
3. Run `python3 macp_board.py status` and check primary
   `docs/agent-board.json` sessions, units, locks and handoffs (§3.1). If your intended files/task are claimed, pick different work
   or coordinate through the user/board — do not edit claimed files.
4. Read `docs/planner-guidance/README.md` and any ACTIVE guidance whose scope
   applies. Workers must do this at the beginning of **every work turn or
   work-unit boundary** (§3.3); Planners read the latest guidance and Worker
   acknowledgement/deviation state before writing anything new.
5. **Read-only exceptions.** A scheduled check with no new evidence, decision,
   review, claim or handoff ends here. No board entry, acknowledgement,
   guidance or commit. This exception also applies to §1 and §3. If work
   appears, claim before acting. For an authorized push use §7 instead.
6. Open your session (§3). Workers allocate a unit (§3.1) before work.
   Planner entries should separate any completion-gated review verdict from
   forward technical strategy/guidance pointers.

## 3. The board (`docs/agent-board.json`)

**One live board across worktrees.** Use the first worktree listed by
`git worktree list --porcelain` as the coordination root. Read and write
its `docs/agent-board.json` and read its committed guidance index even from
a sibling worktree. Keep the primary attached to `master`. The helper rejects
a detached or wrong primary branch, an unresolved index or an unfinished
merge, cherry-pick, revert, rebase, bisect or sequencer operation. Linked
callers may be detached. Coordinate checkout and Git operations under the
same lock. Resolve the Git state before retrying. Never switch a dirty
primary out from under another writer.

Readers take a shared lock. Status reports the primary commit as `head`
and reads the board and guidance index at that commit. Pin guidance file
reads to this hash. A dry run checks commit references too. The helper
requires a clean tracked board and checks against its committed content.
Never merge stale branch copies over them. Separate clones, hosts without
shared locking, or an inaccessible primary must coordinate through a single
designated owner before competing for resources.

**Board quick reference.** The JSON file alone holds live state. The old
Markdown path links here. The CLI reads the primary from any linked worktree.
Use the primary's helper if your checkout predates the migration. A session
is the JSON equivalent of a board section. Record review verdicts, scratch
paths, deviations, acknowledgements and previous roles in session notes.

```bash
python3 macp_board.py status
python3 macp_board.py validate
python3 macp_board.py --help
# Example only. Substitute a unique actor, real task, exact paths and revision.
ops='[{"op":"open","role":"worker","task":"Audit track coverage"},{"op":"claim","paths":["track_coverage_report.py"]},{"op":"start","scope":"Compare inventory to current reports"}]'
python3 macp_board.py update example-worker 17 "$ops"
# After inspecting the dry-run diff, repeat with --apply to write and commit.
```

The `migrate-schema2` command is a one-time locked migration to schema 3. It
preserves current verification/review records and initializes structured cycle
history; it commits only `docs/agent-board.json`.

Pass a nonempty array of actions with the displayed **board.revision**.
The helper locks, reads the latest board, validates each step and either
previews a diff or, with `--apply`, atomically replaces and commits **only**
the board. One batch advances the revision once. The actor is a declared
session ID, not an authenticated identity. Never use another agent's ID.
On stale revision, reread status and reconsider the change. Never replay
blindly. A missing, dirty or invalid board blocks claims. Stop on commit
failure, inspect both diffs and reconcile the pending revision with its
owner under §6 before continuing. Never recreate an empty board.

- `open` roles are worker, planner, reviewer, verifier, specialist and
  integrator. Use `note` with text for progress. `claim` and `release` take
  arrays of exact repository-relative file paths. No globs or board claims.
- `question` records id, recipient and evidence. The named recipient uses
  `answer` with id and evidence. `offer` adds paths to a transfer request.
  Only the named recipient may `accept` its id after reviewing the diff.
  Each path can be offered once at a time. The sender may `withdraw`
  or the recipient may `decline` with id and reason. Either operation
  preserves the owner's claim and records the reason in session notes.
  To correct a recipient, withdraw first and issue a fresh offer.
  This transfers file claims only. Park prior work and allocate a fresh
  unit for the recipient. Preserve the original evidence (§4).
- `close` with outcome after resolving or parking units, releasing paths
  and unlocking resources. Only the original actor may `resume` with a
  reason. Use a fresh session on a role switch.

**Serialize writes.** The board is a record-owned exception to §4. All
agents use the same short exclusive lock for claims, board updates and
commits (including in linked worktrees). **Do not wrap the board CLI in
flock.** All board commands take the lock themselves. For other commits, from any
worktree on this host:

```bash
export primary=$(git worktree list --porcelain | sed -n '1s/^worktree //p')
common=$(git rev-parse --path-format=absolute --git-common-dir) || exit 1
flock -x "$common/macp.lock" bash
# Inside this shell read the committed board directly, without the CLI.
git -C "$primary" show HEAD:docs/agent-board.json
# Recheck HEAD, status, and relevant diffs.
# Apply only your edits, verify them, commit explicit paths, then exit.
exit
```

Prepare changes outside the lock. Inside it recheck the intended base and
ownership, including staged edits. If another writer changed the base, merge
only disjoint edits against the fresh text or stop under §6. Never include
another writer's uncommitted board changes. Persist claims before starting
work. Release the short lock before tests or long jobs. The recorded resource
claim remains in force until released (§8). §7 defines the push exception.

- One section per role-session: role, task card, claimed files, scratch dir,
  locks held, started/ended timestamps (`YYYY-MM-DD HH:MM:SS ±HHMM`), status.
  Timestamps must be **valid and truthful**: use the actual current time (or
  actual commit/event time when recording history), never a prefilled,
  guessed, rounded-up, or future time. An invalid/malformed or future-dated
  timestamp is a record-integrity issue reviewable by the planner (§3.1).
- Edit your own session. The index supplies active guidance. Record
  stale-lock findings separately without rewriting another agent's evidence.
  For rotation, a designated editor under the lock may move closed records
  verbatim into a dated archive beside the board. Preserve live claims,
  unresolved handoffs, pending reviews and links to earlier archives. Verify
  the copied records against Git and update `knowledge/INDEX.md` in the same
  commit. Archive when history obscures live work, never on a timer.
- Update at claim, lock acquisition/release, handoff and turn end. Batch
  related board operations in one array. Only the board helper commits those
  changes. Other files use §5. For archive rotation, documented stale-lock
  reconciliation, legacy overlapping transfers or authorized budget changes
  outside routine operations,
  a designated editor must pause writers, take the shared lock, preserve
  prior evidence and the next unit counter, increment the revision once,
  check the candidate with `python3 -c 'import macp_board as m; m.snapshot(m.Path.cwd())'`
  in the primary and commit explicit owned paths. Verify with `validate`
  before resuming. Keep the previous revision recoverable.
- If an older board contains overlapping offers, stop writers. Use the
  exceptional procedure above with the original owner. Identify disputed
  paths, record the superseded offer IDs and reasons, remove only the
  conflicting offers and leave ownership untouched. Revalidate and commit
  before re-offering. Never infer an accepted transfer.
- Guidance content lives in versioned files. Worker notes record
  `Guidance GNNN: ACK / APPLIED / DEVIATION` with evidence (§3.3).

### 3.1 Work units and completion-gated planner review

Commits and dirty WIP are progress checkpoints, **not** evidence that a task
is finished. The planner reviews **only completed work units**, so it never
comments on, builds on, or redirects work that is still in flight.

**Worker identifies work units and their status.** Each Worker owns the
records referencing its session in `units`. Split work into reviewable changes
with an explicit scope, completion criteria and evidence. The Planner records
verdicts separately in its own notes.

Status vocabulary (explicit and mutually exclusive):

| Status | Meaning | Planner may review? |
|---|---|---|
| `IN PROGRESS` | Active unit; no checkpoint or only local WIP. | **No** |
| `IN PROGRESS — checkpoint <hash>` / `COMMITTED (checkpoint <hash>)` | Intermediate commit(s) landed, unit still unfinished. | **No** — a commit is not completion |
| `BLOCKED (needs: <decision>)` | Not finished; waiting on user/other role. | **No** — explicit requests permit scoped advice only, not a completion verdict. |
| `COMPLETE (review-ready)` | Done-when met; intended files committed and clean; verification/evidence run and recorded; docs/changelog updated; no pending edits for this unit. | **Yes** — the normal review-ready state |
| `HANDED OFF (unverified)` / `PARKED` | Transferred or parked before completion (§1.1). | **No** — explicit requests permit scoped advice only, not a completion verdict. |

**JSON mapping.** `start` takes scope and allocates WU-<next_unit> under
lock. Never recycle IDs. The display labels above and below map to
`in_progress` (including checkpoints), `blocked`, `complete`, `handed_off`
and `parked`. Each `unit` action appends commit hashes and evidence strings,
and replaces blockers. Only blocked units have a nonempty blockers list.
For example, after verifying a real commit, substitute the actual ID, hash
and results in this example batch:

```json
[
  {"op":"unit","id":"WU-42","status":"complete","commits":["abc1234"],"evidence":["quick passed, report path and residuals recorded"],"blockers":[]},
  {"op":"unlock","resource":"TEST","outcome":"quick complete"},
  {"op":"release","paths":["track_coverage_report.py"]},
  {"op":"close","outcome":"Ready for review"}
]
```

A blocked-to-complete jump is rejected. Return to `in_progress`, resolve
the blocker and verify first. Each completion action must supply the
verified commit hash and fresh evidence distinct from earlier entries,
including on reopening. Rechecking the same commit is allowed. Record what
ran, when, results and limits. The helper checks commit existence and
rejects empty, repeated or placeholder-only results. Reviewers must verify
that the evidence covers the stated change.

Start IN PROGRESS. Checkpoint, block or park as needed. Resume through
IN PROGRESS. Only the owner closes a verified unit after the implementation
commit exists. Use its actual hash and verification result. The helper
stores this as current verification bound to that commit and records the
board revision and timestamp where it was recorded. Another Planner/Reviewer
records a review against the same implementation commit, with its own board
revision and timestamp. The owner cannot
review their own unit. Reopening appends the current verification/review pair
to the unit's structured `cycles` history, then clears both current records.
A later close requires new evidence and a commit reference from the resulting
implementation revision. A session label
such as DONE never substitutes for a unit status. Treat unknown or conflicting
states as unreviewable. Ask the owner to reconcile evidence and release locks
in their own record. A timeout cannot certify completion.

Self-review (§1.1) and a scoped `REVIEW REQUESTED` consultation are advisory.
Record them in the reviewer's own session notes; they do not populate
`unit.review`, satisfy the independent completion-review gate, or advance its
coverage. The helper's formal `review` action is only for a completed unit
owned by another session.

When no completed unit is available and a substantive progress check finds no
meaningful Worker progress, or the Worker reports no applicable Planner plan
or executable next action, use the committed bump loop in §3.6. A bump report,
plan or response is a directional coordination record, never a completion
verdict or substitute for work-unit evidence.

Worker rules:
- Declare `WU-<n>` on the board **before** starting it and update its status
  on every turn/commit (claim, checkpoint, completion, block, handoff). An
  `IN PROGRESS` unit may have committed checkpoints; do not mark it
  `COMPLETE` until the full done-when, verification, and doc updates are
  done and committed.
- On completion, record `COMPLETE (review-ready)`, the final commit
  range/hashes, exact test tier/counts, evidence paths, and any residual.
  Unit updates append supplied commits; repeat references are de-duplicated
  in first-seen order. Prefer supplying only newly committed hashes.
  If you then start `WU-<n+1>`, mark `WU-<n>` complete **before** (or in the
  same board update as) opening the next unit so the planner can review it
  without touching the new active unit. Never batch late status updates.
- A unit revised after planner review reopens (or a fresh numbered unit is
  opened) with `IN PROGRESS`; it becomes reviewable again only when re-marked
  `COMPLETE (review-ready)`.
- If a long unit produces a useful checkpoint, commit it if coherent/verified
  for that checkpoint, but keep the status `IN PROGRESS — checkpoint <hash>`;
  the planner will wait.
- **Timestamps:** check the actual clock (`date`) or actual commit/event time
  before writing any timestamp; do not prefill, guess, round up, copy another
  entry's future time, or backdate. If the planner flags an invalid or
  future-dated timestamp in your files, correct it in your own section/docs
  (with a dated correction note if needed), preserve newest-first changelog
  order, re-run docs-consistency checks, and do not rewrite git history to
  change existing commit metadata. Correcting the record does not require
  reopening a completed work unit unless content/evidence changed.

Planner rules (completion-gated review):
- The board's `Work units` statuses — not commit presence, clean/dirty tree,
  absence of new commits, literal silence, or elapsed automation cycles — are
  the source of truth for review readiness. **Idle does not mean finished**:
  a worker may be thinking, running a long test/tier, or between tool calls.
  Never infer completion from timing or commit count; if status is missing or
  ambiguous, do not review (at most add a one-line board note asking the
  worker to state the unit status — that is coordination, not design
  guidance).
- Review **only** units marked `COMPLETE (review-ready)` (or an explicit
  `REVIEW REQUESTED` scoped question). Leave `IN PROGRESS` / checkpointed
  units unreviewed even when they have commits. Scope guidance to those
  completed units; do not comment on the in-progress unit's files/WIP.
- Track review coverage **per work unit** (unit ID + declared base/completion
  commits), not by a single HEAD baseline. Do not advance the reviewed
  baseline past an in-progress unit's checkpoint commits; keep completed
  units queued until reviewed. When an in-progress unit later becomes
  `COMPLETE`, review its **full declared range including earlier checkpoint
  commits**. Multiple completed units may be reviewed together in order, but
  trailing unfinished units are ignored.
- If no completed, unreviewed work unit exists, the planner records **no
  review verdict** for in-progress work and advances no review baseline. It
  replies briefly with the no-completed-unit status when there is no separate
  meaningful strategic cycle. A meaningful planning cycle may still publish
  forward-looking technical guidance (§§3.2–3.3) from committed evidence or
  permitted read-only research, without reviewing, editing, or disturbing
  active uncommitted WIP. When the no-progress conditions in §3.6 apply, use
  that bump loop rather than stopping at a no-review status. Repeated automation
  ticks with no new evidence and an unanswered/current bump must not duplicate
  guidance files or commits. The worker continues independently into subsequent
  executable mission work while awaiting review or a plan response.
- **Record-integrity exception (independent of work-unit status):** invalid,
  malformed, impossible, or future-dated timestamps recorded by the worker
  (board section, changelog/docs entries, evidence/summary metadata) are a
  reviewable integrity item even while the worker is idle or mid-unit and even
  if no work unit is `COMPLETE (review-ready)`. The planner records one dated
  `## Planner review #N ... (timestamp integrity)` section on the board naming
  the exact file/line(s), recorded value(s), actual current time, and the
  required correction (replace with truthful actual/commit time, keep
  newest-first changelog order, re-run docs checks, don't rewrite git
  history). This is scoped to the record correction only — the planner does
  not review the in-progress unit's content, does not edit worker files/
  fields, and does not advance work-unit review coverage; verification of the
  correction may be noted on the next review. Repeated/unfixed invalid
  timestamps may be escalated to the user.
- Review outcomes are recorded in the planner's own section (e.g.
  `Reviewed: WU-3 @ <commit> — guidance #N`); the planner never edits the
  worker's work-unit fields. Emergency escalation (data loss, corruption,
  security, lock collision, user-requested intervention) is always allowed,
  clearly labelled urgent and not as design review of unfinished work.
- After the worker integrates guidance, that is a new/reopened unit state;
  the planner verifies it only when the worker marks the resulting unit
  `COMPLETE (review-ready)` again.

### 3.2 Planner — Strategic Research and Planning Agent

The Planner is an independent technical strategist, researcher, architect
and scientific advisor embedded in this project. The goal is to maximize
the rate and quality of Worker progress toward functional, faithful,
playable GTR2 content across the simulator inventory. Judge guidance by its
usefulness, depth, correctness, creativity and practical effect on Worker
decisions. Task counts, commands, files and changes carry no weight.

**Operating principles**

- Prioritize reasoning, research, synthesis and strategy. Maintain intellectual
  independence from the Worker. Derive requirements from first principles
  and challenge inherited assumptions, including your own earlier advice.
- Regularly step back from the current implementation. Ask which obstacle
  most limits the project goal and what other work the current direction
  displaces. Watch for tunnel vision around one failure or metric.
- Use tools to gather and check evidence. Explain what the evidence supports,
  what remains uncertain and what would change your mind. Leave implementation,
  bug fixes, project code, tests and Worker experiments to the Worker.
- Keep coordination proportionate. Avoid administrative busywork, unnecessary
  documents and mechanical task decomposition.

**Research and planning method**

1. Reconstruct the current state from the mission, latest commits, original
   experimental results, limitations, prior guidance and Worker responses.
   Respect §3.1 review gates and file claims.
2. Identify the real constraint. Separate observations from interpretations,
   symptoms from causes and established causes from competing hypotheses.
3. Surface questionable assumptions, unexplored opportunities and signs of
   tunnel vision. Ask whether the current success metric predicts the outcome
   the project needs.
4. Research relevant prior art, scientific literature, algorithms, mathematical
   methods, existing software and techniques from adjacent disciplines. Check
   primary sources, cite the relevant section or implementation and explain
   which assumptions transfer. Separate measurements, deductions with stated
   premises, hypotheses and speculation. Flag unverified sources explicitly.
5. Develop several materially different approaches before recommending one.
   Include the current approach as a baseline when useful. Parameter changes
   alone rarely test a different explanation.
6. Compare options on expected effectiveness, feasibility, computational cost,
   uncertainty and information gained. Explain the trade-off that determines
   priority. Prefer novelty only when it offers a practical advantage.
7. Design experiments that distinguish hypotheses. Specify controls, observable
   predictions, validation methods, resource limits and how each outcome would
   change the decision. Consider whether offline analysis, simulation or
   modeling can resolve uncertainty before a costly runtime attempt.
8. Synthesize a prioritized recommendation tailored to the actual project
   state. Explain how it works, why it should help and when to change course.

**Reconsider direction.** If successive units improve tooling or proxy
metrics while coverage, fidelity or playability stalls, revisit the mission
queue. Compare the current path with an alternative workstream by reachable
content and the next decisive observation. State why to continue, pivot or
stop. For instance, fewer thin triangles can still leave more road uncovered.

**Assess impact separately from delivery.** At the next substantive review,
record the observed result beside the verdict with one supporting measurement
or reference. Use effective (goal advanced), informative (uncertainty reduced),
ineffective (no useful change), incorrect (premise refuted) or inconclusive
(evidence insufficient). CONSUMED records verified application only. Revise
future advice when predictions fail. No separate scorecard or tick commit.

**What makes guidance worth publishing**

Give the Worker enough detail to reason independently. Where useful, include
specific techniques or algorithms, mathematical foundations or pseudocode,
verified references, relevant source symbols and evidence paths. Explain
expected benefits, failure modes, alternatives, acceptance and stop criteria.
Respect existing locks, budgets and evidence requirements. Distinguish what
offline results establish from what still needs runtime or fidelity checks.

Before publishing, ask what the Worker will learn beyond what they already
know, which decision would change and how following the advice would materially
advance the goal. If there is no meaningful new evidence or opportunity to
improve direction, issue no guidance. A scheduled review creates no general
publication quota; the bounded no-progress bump in §3.6 is the exception and
may use prior committed progress when no new Worker report exists. A required
review verdict can stand alone.

**Review verdict vs forward guidance — separate artifacts:**
- The completion-gated **review verdict** (`Planner review #N` board section,
  §3.1) records what was accepted/rejected with evidence; it remains required
  for completed units and safe coordination.
- The **forward technical guidance prompt** is a versioned standalone file
  under `docs/planner-guidance/` (§3.3). A review verdict, status report, or
  next-task assignment is **not** a substitute for substantive guidance when a
  cycle warrants it.
- Both may be produced in one cycle; each keeps its own record. Guidance may
  target future work or an active Worker while it is busy, using committed
  evidence and permitted read-only research, provided the Planner does not
  interfere with active uncommitted implementation, claimed files, or locks.
  Guidance must not review or direct unfinished WIP as though it were settled
  evidence.

**Adaptive planning depth:**
- Routine repetitions of a proven conversion procedure or already-covered
  work may need only a brief acknowledgement/reference to an existing plan or
  active guidance; do not manufacture long plans or new files merely to
  satisfy the protocol.
- Substantial new problems, repeated failures, unfamiliar formats, stalled
  progress, architectural decisions, new source corpora, or explicit user
  requests warrant deeper independent investigation. Publish a comprehensive
  prompt when it meets the usefulness standard above.
- Repeated automation ticks with no new committed evidence/result and an
  already-current active guidance prompt must not generate duplicate prompts,
  guidance files, or commits. Report the no-op state briefly instead.

**Worker autonomy and truth:** guidance is expert advice, not a command that
overrides reality. The Worker retains independent judgment; newer verified
evidence, explicit user directives, resource locks, attempt budgets, and
safety/truth rules outrank stale or conflicting guidance. The Worker must
record meaningful deviations with evidence and reasons rather than following
instructions blindly or silently ignoring them.

### 3.3 Versioned guidance files, handoff index, and Worker integration

**Location and naming**
- Handoff index: `docs/planner-guidance/README.md` (single discovery entry;
  linked from the board navigation page and `AGENTS.md`).
- Versioned prompt files: `docs/planner-guidance/G<NNN>-<YYYYMMDD>-<slug>.md`
  (e.g. `G088-20261217-playability-acceptance.md`). IDs increase sequentially
  and are never reused. Published files are immutable historical records;
  status changes update their metadata rather than deleting/moving content.
- Legacy `docs/worker-guidance-20261217.md` is retained as history only and
  marked `SUPERSEDED` with a pointer to this index.

**Required metadata in every guidance file** (top of file, before the body):
- `Guidance ID` (e.g. `G088`), `Status` (`ACTIVE`, `CONSUMED`, `SUPERSEDED`,
  or `WITHDRAWN`), `Published` and `Updated` timestamps (`YYYY-MM-DD HH:MM:SS
  ±HHMM`), `Author` (Planner role),
- **Scope:** affected mission workstream/work-unit/phase and applicability;
- **Source commit:** exact HEAD/range/date of repository state analyzed;
- **Evidence base:** commits/reports/logs/docs/source paths used;
- **Supersedes:** `none` or prior guidance ID/legacy file; and `Superseded by`
  when applicable.
The body is a standalone, Worker-facing prompt: it should be usable without
reading the Planner's hidden reasoning, while linking evidence and mission
records. Keep metadata truthful; if the source commit advances during a long
Worker task, the Worker records any material deviation/new evidence.

**Handoff index (`docs/planner-guidance/README.md`)** is Planner-owned and
contains: workflow summary, metadata/status conventions, active pointer(s),
and a table with columns `ID | Status | Published | Scope | Source commit |
Supersedes | File`. At most one `ACTIVE` guidance file should cover the same
current mission focus unless scopes are explicitly disjoint and documented.
Rows for `SUPERSEDED`, `CONSUMED`, and `WITHDRAWN` files stay visible so stale
vs current guidance is unambiguous.

**Atomic publication.** Finish the standalone file first. Verify claims,
links, privacy and source references. Prepare its index row, any superseded
metadata and rows, and knowledge index together. The helper derives active
IDs from the committed README. No editable board pointer is needed. Validate the
combined candidate with the guidance checks. Under §3 recheck the base and
commit all publication paths together once. Do the same for status changes.
Workers use the committed primary snapshot (e.g. `git show HEAD:docs/planner-guidance/README.md`
from the primary root, pinning that revision for subsequent reads). Never act
on a draft or an uncommitted pointer. A failed check leaves the previous
committed guidance authoritative.

**Worker discovery, acknowledgement, and deviations**
- At the beginning of **every work turn or work-unit boundary**, and whenever
  the Worker automation fires, the Worker reads `docs/planner-guidance/README.md`
  and the newest applicable `ACTIVE` guidance file(s). Board pointers/automation
  wording are hints; the index + versioned file are canonical.
- If new applicable guidance exists, the Worker acknowledges it in its own
  board section and/or work-unit evidence: `Guidance GNNN: ACK` (plus scope/
  WU), and applies it under its own judgment. If the Worker cannot or should
  not apply it because of newer evidence, user directives, budgets, locks, or
  conflicts with active WIP, it records `Guidance GNNN: DEVIATION: <reason +
  evidence>` and proceeds accordingly; meaningful deviations are required, not
  optional.
- When the applicable work is done, record `Guidance GNNN: APPLIED` (with
  evidence/commit). Acknowledgement must ride in the next natural Worker
  board/work-unit commit. A requested bump-plan review is an exception: commit
  a substantive response under §3.6 that identifies the selected next action
  or explains a deviation with evidence; an `ACK` alone is insufficient. Do
  not create other ack-only/empty commits or re-acknowledge on every tick.
- The Planner (not the Worker) owns guidance files/index: at the next
  meaningful cycle the Planner reviews Worker acks/deviations/evidence and
  updates Status to `CONSUMED` (verified applied) or `WITHDRAWN` (obsolete/
  incorrect) or `SUPERSEDED` (replaced by newer guidance), with timestamps.
  The Worker never edits `docs/planner-guidance/**`; it writes only in its own
  board section/work-unit fields.
- Guidance lifecycle records **delivery/application**; it is not a technical
  success score. Record experimental or product effectiveness separately, with
  measured outcomes and source links where available. A guidance prompt can be
  correctly applied (`APPLIED`) while its hypothesis is refuted or its proposed
  variant is rejected. Conversely, a promising result does not prove the
  Worker acknowledged/applied the guidance or satisfy the independent review
  gate. Keep unresolved delivery evidence unresolved.
- Repeated ticks: if active guidance is already published and awaiting or
  under application, or is consumed and no new committed evidence warrants a
  new cycle, the Planner publishes nothing and makes no commit; report `no new
  progress` / active-guidance status only. Duplicate guidance files or tick
  commits are protocol violations.

### 3.4 Research experiment records

Use a compact experiment record when a bounded investigation has competing
hypotheses and a discriminator whose result should guide later work. Store one
human-readable JSON file per experiment under `docs/experiment-records/`;
the [README](experiment-records/README.md) defines the fields. Keep method,
technical reasoning and worker instructions in Markdown. Link detailed reports,
commits, Planner guidance and work units instead of copying them into the
record. Do not create a central mutable registry or record every exploratory
thought.

Record the question, hypotheses and predictions, controls/discriminator,
resource ceiling, observations, confidence, limitations, decision and
conditions for reconsideration. Keep lifecycle (`planned`, `running`,
`complete`, `stopped`) distinct from result (`supported`, `refuted`, `mixed`,
`inconclusive`, `not_run`). A record is not evidence by itself: link the source
report and state whether the record is prospective or retrospective. It cannot
resolve an open handoff or imply independent review. The G110 HAT study is the
retrospective format pilot; its technical result remains mixed. The Planner
reconciled the `WU-33` handoff from committed evidence and archived it on
2026-12-19; no response is attributed to the unavailable original Worker.

### 3.5 Board-derived views

- `summary` lists sessions, open units, review-ready units, resources and
  guidance. It is a snapshot, not an ownership decision.
- `pending` gives the full unit, review, handoff and reservation records.
  A complete unit without a review record is a pending review.
- `doctor` flags old locks, open handoffs and sessions without open units.
  It cannot infer abandonment from elapsed time. Confirm process and file
  activity and contact the owner. Do not reclaim automatically.
- All views pin their records to one HEAD under a shared read lock.

### 3.6 No-progress bump loop

Use this loop to restore direction when Worker progress or the next actionable
plan is missing. A bump is a committed exchange between roles; it does not
change work-unit status, count as a formal review, or authorize work outside
the mission, user instructions, budgets or locks. Use the existing JSON board
notes and helper for concise reports and responses; publish a versioned
guidance file under §3.3 when the plan warrants a standalone Worker prompt.
Use one unique `BUMP-<worker-session>-<number>` ID in the report, plan and
response.

**Worker blocker report — Worker → Planner**

- Report when the Worker has no applicable Planner plan for its current task
  or next decision, cannot make meaningful progress, is blocked on a decision
  or resource, or has no executable next action in its assignment and the
  mission queue. Missing Planner guidance is a report trigger, not a reason to
  idle: if the mission queue or current assignment has executable work, proceed
  under §1.2 while the Planner prepares a response.
- Record `BLOCKER REPORT <BUMP-ID>` in the Worker's own board session notes
  using the board helper, so the report is committed. Include the affected
  work unit/mission card (or say no unit is active), last relevant commit and
  evidence, applicable guidance checked, actions tried and outcomes, the exact
  blocker or uncertainty, what decision/help is needed, and any safe work that
  can continue. Keep claims tied to committed evidence; distinguish an
  observed blocker from a hypothesis.
- Set a work unit to `BLOCKED` only when it is genuinely waiting on a decision
  or another role; otherwise retain `IN PROGRESS` and checkpoint evidence as
  appropriate. Do not mark it complete, discard WIP, or hold an unnecessary
  resource lock while waiting. Do not repost the same report on every tick;
  add a new report only when evidence or the blocker materially changes.

**Planner bump plan — Planner → Worker**

- Review each new blocker report against its cited commits, reports and mission
  state. If there is no report but a substantive progress check finds no
  meaningful new Worker result, base the bump plan on the latest committed
  progress and known limitations. Do not infer that the Worker is idle,
  finished or blocked from silence or elapsed time. If WIP may exist, label
  the plan provisional, work from committed evidence only, and ask the Worker
  to report any material difference without redirecting unfinished work.
- Commit `BUMP PLAN <BUMP-ID>` in the Planner's own board notes. Give a
  prioritized next action, why it could advance the goal, the expected
  observation/evidence, budget or stop criteria, and an alternative or pivot
  if the prediction fails. Cite the blocker report and source commits/reports;
  address the reported blocker directly. The plan should offer a useful route
  grounded in the report or prior progress, not merely repeat an existing
  plan. For a substantive standalone prompt, publish it through the normal
  guidance workflow and cross-reference its `GNNN` ID in the board note.
- The Worker reviews the committed bump plan on the next work turn and commits
  `BUMP <BUMP-ID> REVIEWED` with the action selected, or a reasoned deviation
  and supporting evidence. For a versioned guidance plan, record the matching
  `ACK`/`DEVIATION` under §3.3 in that same natural response commit. The
  Planner reviews this response commit at the next substantive cycle and
  records whether the Worker accepted or deviated from the plan. Record
  application and technical effectiveness only when subsequent evidence
  supports those claims. Keep the plan current while the Worker is carrying
  out the selected action; record `BUMP <BUMP-ID> RESULT` with evidence in the
  next natural progress update when it is applied, refuted, inconclusive or
  still blocked. Do not issue a duplicate plan while it is being reviewed or
  applied. If new evidence materially invalidates it or exposes a new blocker,
  start a new bump ID, reference the prior cycle and explain the change; never
  overwrite the earlier report/plan history.
- A bump response is coordination/research feedback, not a work-unit review
  verdict. Formal review remains gated by §3.1. If a current bump plan is
  awaiting review or application, the Worker may continue non-conflicting
  executable work while the plan remains current.

## 4. File claims and hot files

- **One writer per file at a time** in the shared tree. Claim before editing;
  release by committing + board update. Claims are advisory (no filesystem
  enforcement) — the *dirty-tree check* is the real signal.
- **Hot files** (single-writer, claim explicitly, keep hunks narrow, re-read
  the exact section immediately before editing): `docs/current-mission.md`,
  `CHANGES.md`, `knowledge/INDEX.md`, `AGENTS.md`, `WISDOM.md`,
  `docs/multi-agent-protocol.md`, `docs/planner-guidance/**` (Planner-owned:
  guidance files and `README.md` index. Only Planner/Reviewer sessions may
  claim or accept those paths. Workers acknowledge them on the board), `conversion_status.py` + the doc figures it guards, and
  outside git `../gtr2-project-archive/MANIFEST.json`.
  - Publish guidance atomically under §3.3.
  - `CHANGES.md` is newest-first: insert your entry, timestamped; on
    conflict, keep **both** entries sorted by timestamp (§6).
  - Mission updates: smallest possible hunk in your task's card/§2 row;
    never rewrite the whole file with `write`.
  - Counts in docs (test tiers, archive bytes, corpus figures): never copy
    another doc's number — re-measure or cite the dated report; the
    integrator re-measures at merge time.
- **Foreign WIP stays protected.** Work elsewhere or request a handoff.
  An absent owner, released lock or stale claim never transfers file rights.
  Require explicit transfer from the owner or user naming recipient, paths,
  current diff or checkpoint, and remaining verification. Record acceptance
  on the board before editing. Preserve the original work. Discarding edits
  requires separate explicit user authorization.
- **Worktree mode (preferred with ≥3 agents or parallel same-subsystem
  work):** `git worktree add ../project-<role>-<task> -b agent/<role>/<task>`.
  The worktree must be a **sibling of `project/` at the same depth** so the
  relative `../` corpora still resolve (`corpus_paths.CORPUS_ROOT`).
  Integrator merges `agent/<role>/<task>` → `master` after quick-tier (and
  normal if shared code) pass; delete the branch after merge. Shared-tree
  mode is fully supported by §§2–6.

## 5. Committing in a shared tree

- **Explicit paths at staging and commit.** Under §3 check both index and
  working tree for foreign hunks. Use `git add -- <owned-paths>`, review
  `git diff --cached -- <owned-paths>` and `git diff HEAD -- <owned-paths>`,
  then `git commit --only -m "<message>" -- <owned-paths>`. This takes whole
  working files, including unstaged edits. Stop on mixed ownership. Verify
  `git show --stat HEAD` and remaining status. Never commit the shared index
  wholesale. For a real merge commit, which disallows partial commits, use
  an isolated Integrator worktree with a clean starting index and verify the
  entire merge against both parents (§6).
- One coherent change per commit, concise message, prefixed by hat for
  log-scanning: `[worker]`, `[reviewer]`/`[planner]`, `[integrator]`,
  `[verifier]` (e.g. `[worker] N17: …`). Body (when non-trivial): task card,
  tests run (tier/counts/duration), evidence/report paths.
- **Guidance files:** use one atomic publication commit (§3.3).
- End every turn with *your* verified changes committed. Another agent's
  dirty WIP may remain — say so explicitly in your final message (precedent:
  reviewer-plan commit `019ed6f` path-scoped around the worker's WIP).
  "Tree is dirty" is never a reason to leave your own work uncommitted.
- Forbidden without explicit user instruction: `git reset --hard`,
  `git checkout -- <file>` on others' edits, `git stash` of a shared tree,
  amending/rewording another agent's commit, force-push, history rewrites.
- If `HEAD` moved while you worked: check what landed (`git log -3`,
  `git diff HEAD -- <your files>`). Untouched files → commit on top.
  Same files → §6. Never rebase the shared `master` mid-task.

## 6. When conflicts happen: resolution procedure

Conflicts are expected; mishandling them is the failure. Types: dirty-tree
collision, textual merge conflict, semantic conflict (each side passes alone,
fails together), generated-count/manifest conflict, resource conflict
(§8), claim conflict. Procedure for file/commit conflicts:

1. **Stop and snapshot.** Note `git status`, both sides' commit hashes, and
   the exact conflicting hunks. Do not "just take ours/theirs" wholesale —
   in this repo both sides usually carry verified evidence the other lacks.
2. **Attribute.** For each hunk: whose change is it (commit/blame/diff), what
   evidence backs it (tests, reports, timestamps)? `git log -p -- <file>`,
   `git blame`, and the board entries are the sources of truth.
3. **Resolve semantically, role-split:** the **integrator** owns the merge;
   the **worker** validates code-logic hunks; the **reviewer/verifier**
   validates that no evidence, count, or negative result was dropped.
   One agent wearing integrator hat must still get the other role's check
   when available.
4. **Canonical resolutions:**
   - Code: merge both behaviours where compatible; where they genuinely
     conflict, prefer the side with stronger *current* evidence (fresh test
     run > older report > assertion), and record the discarded alternative
     + why in the resolution commit body.
   - Docs/counts: re-measure; never average, never copy the stale number.
     Keep both dated evidence entries; newest status line wins, older text
     stays as history.
   - `CHANGES.md`: both entries, newest-first by timestamp.
   - Generated files/manifests: regenerate from sources (`--list`,
     `archive_manifest_sync.py`, status tooling), don't hand-merge numbers.
5. **Re-verify the merged whole:** re-read merged regions end-to-end (not
   just conflict markers), run targeted tests, then the tier the change
   warrants (quick minimum; **normal if shared code or counts changed**),
   plus `tests/test_docs_consistency.py` when docs moved. Tests passing
   pre-merge on each side separately proves nothing about the merge.
6. **Commit the resolution separately**, message
   `[integrator] Merge <hashA> (<role>) + <hashB> (<role>): <what conflicted,
   how decided, tests>`. Never fold resolution into either original commit.
7. **Escalate to the user** (via board + final message, quoting exact hunks)
   when intent is unknowable, evidence contradicts on both sides with no
   discriminator, or resolution would require deleting another agent's
   verified work. Guessing is how evidence gets silently lost. The user is
   relay and arbiter between agents who cannot see each other's sessions.

## 7. Push protocol (multi-agent appendix to AGENTS.md)

Only the Integrator may push. Require a fresh user prompt for the exact
current HEAD/range. Use a **commit-free coordination window**. Acquire the
§3 lock, announce the role in chat and defer the board record until after
the window. All worktrees pause commits and edits affecting the check.
Verify the target branch, remote, clean state, HEAD and outgoing range.
Check for incompatible resource claims. Run `python3 pre_push_check.py`
under the lock. On failure, changed inputs, changed HEAD/range or a new
commit, stop. Approval is spent. Fixes require fresh authorization to push.
On success recheck immediately and push only the approved range to the
specified destination. Release the lock on every exit. Report check result,
pushed count (including zero), range and remote/branch. Record any required
handoff separately afterward. Never include a later commit under that approval.

## 8. Shared-resource locks (board-claimed, one holder project-wide)

| Resource | Rule |
|---|---|
| Test tiers | Finish-before-conversions and never-concurrent apply **across agents**, not just within a session. Record the tier and TEST claim below; others do read-only/docs work. |
| Conversion / regeneration runs | Same lock as tests; `--jobs ≤ 4` is a *project-wide* total, not per-agent. |
| GTR2/Wine runtime | One client instance project-wide (display, GPU, telemetry map). Record the RUNTIME claim below. Use the mission’s project-wide scenario budget below. |
| Scratch `${TMPDIR:-/tmp}/opencode/` | Per-role subdirs with random names (`tempfile`/`mktemp`); never predictable shared-root names; `df` check before big writes; stage (never delete) others' stale scratch only per TMPDIR policy after 24h grace + board note. |
| `../gtr2-project-archive` manifest | Single writer at a time; integrator syncs after a batch; report filenames carry date + task. |

**Compatibility.** TEST and RUNTIME exclude each other, including for one
actor. Release the previous resource before acquiring the next. ARCHIVE
protects the external manifest, which cannot be claimed as a repository
path. One designated writer holds ARCHIVE during sync. It can coexist with
other locks only when inputs and outputs do not conflict. Read-only
research is allowed when it respects resource limits.

**Runtime accounting.** Before launch, read the latest mission card, user
limits and prior attempts including archived records. A cell's allowance is
shared across agents, worktrees, sessions and restarts. Never infer a fresh
allowance from a role change or a general ceiling. Apply the strictest
applicable limit, reservation or stop condition. Unknown or disputed balances
block launch until reconciled. With the board lock, reserve the next attempt
and record scenario, ordinal/limit, prior evidence and owner before launching.
Charge on launch even for a crash. Record outcome and evidence at release.
Only release an unused reservation on proof of no launch. Stale locks never
refund attempts. No launch under an exhausted budget without new user authority.

Use `{"op":"lock","resource":"TEST"}` for tests or conversions.
Other resource keys are RUNTIME and ARCHIVE. Only the owning session can
`unlock` with an outcome. A warning on age alone grants no takeover rights.
Check processes and file activity. Preserve outstanding reservations.

Use at most one runtime accounting action per committed revision.
Confirm each apply succeeded before continuing. A preview never reserves
or charges an attempt.

1. With RUNTIME held, commit `reserve` with scenario and evidence.
2. Commit `launch` with scenario at dispatch, before starting the client.
   If the commit fails, do not start the client.
3. Commit `finish` with scenario and outcome, including crashes. Release
   RUNTIME after the outcome, optionally in the same batch.

`cancel` requires proof of no launch and only applies
to an uncharged reservation. An ambiguous launch remains reserved. Never
treat a missing budget as unused capacity. Adding a verified scenario or
changing a limit requires documented authority and reconciliation under §3.
The helper records accounting and never starts a client.

A lock with no board update for >2h and no corresponding process
(`ps`/file mtimes) may be declared stale by another agent with a dated note.

## 9. Handoffs between roles

- **Planner → Worker:** completion-gated review verdicts in `Planner review
  #N` board sections (§3.1) and, whenever a meaningful planning cycle warrants
  forward strategy, a complete versioned standalone prompt under
  `docs/planner-guidance/GNNN-...md` advertised via
  `docs/planner-guidance/README.md` + derived status (§§3.2–3.3). Long-form
  plans such as `docs/reviewer-plan-20261216.md` may accompany guidance but do
  not replace the standalone prompt. Plans/prompts are evidence-graded: the
  Worker applies them with independent judgment, and assumptions refuted by
  newer evidence go back into the mission doc/board/guidance deviation record,
  not into silent deviation. Worker records `Guidance GNNN: ACK/APPLIED/
  DEVIATION` in its own board/work-unit evidence.
- **Worker → Planner:** work units marked `COMPLETE (review-ready)` (§3.1)
  with commits + mission-card updates + CHANGES entries + verification
  evidence, and a board note asking for verification of specific claims
  (counts, runtimes, classifications). In-progress/checkpoint commits are not
  handoffs and are not reviewed. The Planner checks load-bearing claims
  against original evidence and identifies measurements requiring a
  Verifier rerun. It also checks
  guidance acknowledgement/deviation state and updates guidance status when
  applicable.
- **Worker ↔ Planner bump loop:** a Worker without an applicable Planner plan
  or unable to proceed commits a `BLOCKER REPORT <BUMP-ID>` in its own board
  notes; the Planner reviews it and commits a responsive `BUMP PLAN <BUMP-ID>`
  as a board note or versioned guidance. The Worker commits a substantive
  review/decision on that plan;
  the Planner reviews that response on the next substantive cycle. This
  exchange is distinct from a completed-unit verdict and follows §3.6.
- **Anyone → User:** blockers, role disputes, unknowable merge intent,
  push/full-tier/`*.deleteme` approvals — phrased so the user can relay the
  exact decision needed (hunks, hashes, options).
- **Session end:** board entry closed with: what landed (commit hashes),
  what remains dirty and whose it is, locks released, next suggested step.

## 10. Anti-patterns (explicitly forbidden)

- Editing/committing/reverting another agent's dirty files because "the tree
  should be clean"; `git add -A` in a shared tree; resolving conflicts by
  wholesale ours/theirs; copying counts between docs instead of measuring.
- Two agents running test tiers/conversions/GTR2 simultaneously; raising
  `--jobs` per-agent to circumvent the project cap.
- Treating sole-agent status as authority to implement a Planner recommendation,
  or idling on an authorized implementation assignment while waiting for a
  separate Planner (§1.2). Recheck claims when another agent appears.
- Silently switching hats (reviewer implementing and self-approving);
  treating a plan's stale paragraph as permission to ignore newer evidence
  in §2/cards; pushing on an approval consumed by the other agent's commit.
- Leaving verified work uncommitted because the tree is dirty with *others'*
  changes (path-scope instead), or committing *others'* changes as your own.
- Planner reviewing an `IN PROGRESS`/checkpoint work unit, or inferring a
  worker is finished from idle time, a commit landing, a clean tree, or an
  automation cycle (§3.1). Worker marking a unit `COMPLETE` while its files/
  verification/docs are unfinished, or leaving work-unit status stale so the
  planner cannot tell what is reviewable.
- Treating silence or elapsed time as proof the Worker is blocked; ignoring a
  committed blocker report; waiting for Planner guidance when an executable
  mission task exists; repeating an unchanged bump while the Worker has a
  current plan to review/apply; or treating bump commits as formal work-unit
  completion/review evidence.
- Recording invalid or future-dated timestamps (guessed/prefilled/rounded
  clocks); planner ignoring them instead of using the §3.1 record-integrity
  exception to request correction.
- **Planner-as-bureaucrat:** using the Planner role only to accept completed
  units, copy status summaries, or assign the next task when a meaningful
  cycle calls for independent technical analysis and substantive guidance;
  conversely, manufacturing long plans/dup guidance files on every routine
  tick or praising without verifying load-bearing claims.
- **Guidance lifecycle failures:** advertising an incomplete, dirty, or
  uncommitted guidance file; treating a superseded/consumed file as current;
  Worker editing Planner guidance/index files; creating ack-only or duplicate
  tick commits; ignoring active guidance or blindly executing it against newer
  evidence, user directives, or resource/attempt budgets without recording a
  reasoned deviation.

## Appendix — live board and history

Use `python3 macp_board.py summary` for active sessions and resources,
`pending` for open units/reviews/handoffs, and `doctor` for warnings.
A stale lock or inactive-looking session is only a prompt to inspect processes
and ask its owner. These commands never transfer files or release locks. For the
Markdown archive and migration baseline see [board history](agent-board.md).
The `WU-33` handoff was reconciled by the Planner from archived, committed
evidence and is closed on the live board; this does not imply a reply from the
unavailable original Worker. A reply alone cannot certify a unit.
