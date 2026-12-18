# Multi-agent cooperation protocol — adoption prompt for another project

Use the prompt below by pasting it into a fresh agent session in the target
repository. Fill the `<...>` placeholders before sending. It asks the agent to
inspect the target project, adapt the protocol we developed here, and plan or
land the setup without importing this project's domain-specific content.

Our reference implementation lives in `docs/multi-agent-protocol.md`,
`docs/agent-board.md`, `WISDOM.md`, and the planner/worker automation prompts
(summarized in the appendix). The prompt is self-contained; the reference
files are listed only for optional comparison.

---

## PROMPT — begin

You are planning the multi-agent cooperation setup for this repository. Several
AI agent sessions (and the human user) may work in this project at the same
time, in the same checkout, with separate chats and no visibility into each
other's context. The goal is a low-ceremony, durable protocol that lets agents
cooperate safely without losing work, duplicating effort, or overwriting each
other's evidence.

### Your task

1. **Inspect this project first.** Read `AGENTS.md` (or equivalent root agent
   instructions), existing planning/status docs, test and lint commands, CI and
   pre-push checks, scratch/temp policy, and `git status`/recent history.
   Identify:
   - which files are "hot" or single-writer (mission/status docs, changelogs,
     indexes, manifests, generated counts, shared configs);
   - shared resources that must not be used twice at once (test suites,
     conversions/regeneration jobs, runtime/game servers, scratch space,
     archive/manifests, databases, ports);
   - how agents are launched and whether scheduled/automation prompts exist;
   - which existing instructions outrank this protocol (testing tiers,
     resource caps, push rules, read-only assets, secrets).
2. **Produce a concrete protocol plan** adapted to this project, then **land
   the setup files** if this repository is ready (or stop at the plan if the
   project has no agents running yet). Do not copy another project's paths or
   business rules; preserve this project's existing rules and commands.
3. **Deliverables** (adapt names to local conventions; create what is missing):
   - `docs/multi-agent-protocol.md` (or the project's docs location): the
     binding protocol, with a status line, scope, "read at session start"
     instruction, and the sections specified below.
   - `docs/agent-board.md`: append-mostly live claim/lock register, initially
     containing the header, one empty template section, and no fake claims.
   - A short pointer in `AGENTS.md` (and `WISDOM.md` / index if present) that
     every session must read the protocol and claim its board entry **before
     any task**, and that the protocol is binding detail while `AGENTS.md`
     stays within its soft size limit.
   - Index entries for any new docs in the project's knowledge index or doc
     map.
   - If the project supports scheduled prompts/automations, configure a
     planner progress check and a worker planner-guidance check (see
     "Automation contract" below), with no duplicate or conflicting timers.
   - A validation step: run the project's doc-consistency/tests where
     available, check links and formatting, and commit only your own files.
4. **Plan content — cover all of the following.** Keep it concise and
   operational: rules an agent can follow under pressure, not an essay.

   **a. Roles are hats, not identities.**
   Each session/turn explicitly declares its role before working, on the board
   and in its first response:
   `Role: <role>. Task: <card/review request>. Files I intend to touch: <paths>. Budget/tests: <tier, jobs, runtime attempts>.`
   Define these hats and their own/may-edit/must-not boundaries:
   - **Planner / Reviewer (independent technical strategist)** — independent
     technical analysis, strategy, evidence review, plans, priorities, and
     standalone Worker guidance prompts; edits plan/review/guidance docs and
     indexes; must not implement features, run conversions "to fix", touch
     another role's WIP, or push. Keep completion-gated review verdicts
     separate from forward technical guidance; publish guidance as complete
     versioned files under a planner-guidance directory + README handoff index
     before advertising them (ACTIVE/CONSUMED/SUPERSEDED/WITHDRAWN), with
     Worker ACK/APPLIED/DEVIATION recorded in the Worker's own board record;
     no duplicate prompts/commits on repeated automation ticks.
   - **Worker / Executor** — implementation, tests for its changes, runs,
     status/changelog updates for its work; edits code/tests/mission hunks;
     must not rewrite reviewer plans (respond on board/in cards), revert
     others' WIP, or take held locks.
   - **Verifier** — independent re-runs, audits, re-measurement; reports
     rather than fixes unless explicitly declared; never verifies its own
     implementation as independent.
   - **Integrator** — declared per task; merge/conflict resolution, manifest
     sync, push preparation/execution only under a fresh explicit user prompt.
   - **Specialist / Explorer** — bounded research/probes/RE; scratch scripts
     and findings docs; no implementation commits under this hat.
   Rules: one hat at a time; the user assigns roles and arbitrates; if a
   prompt names no role, default implementation prompts to Worker and
   audit/plan prompts to Reviewer; **every prompt is classified by implied
   role before acting** (see next bullet).

   **b. Prompt-driven role switching (explicit or implicit).**
   Classify the whole prompt by what it asks for, using a table such as:
   audit/review/plan/assess → Reviewer; implement/fix/convert/build/regenerate
   → Worker; verify/re-measure/confirm independently → Verifier; merge/resolve/
   push → Integrator; probe/investigate feasibility → Specialist; pure
   explanation/summary/question → no switch (answer in current hat; do not
   churn hats). Switch procedure, in order:
   1. Announce the classification in the first line:
      `Hat switch: <old> → <new> (<reason>).`
   2. Close out the previous hat: commit already-verified coherent work; park
      genuinely in-flight work dirty with exact files/progress/next step and
      `HANDED OFF (unverified)` (never `DONE`); release or re-claim locks;
      close the old board section and open a new one with
      `Prompt classification:` and `Previous hat:` fields.
   3. Declare new claims after checking `git status` and the board. A switch
      never revokes another agent's live claim; scope overlap is flagged or
      adopted only through the board adoption path.
   4. Reset independence accounting: Reviewer→Worker implementing its own
      recommendation hands verification back to the other agent; Worker→
      Reviewer over its own commits is self-review, labelled as reduced
      independence. Commit prefixes always reflect the hat worn when the
      change was made.
   5. Work only under the new hat; findings for other roles are recorded, not
      silently acted on.
   Mixed prompts: sequence the hats in the order implied, close/open at each
   boundary, and fix only what was asked — other findings become
   recommendations, not scope creep. Ambiguous prompts with materially
   different rights: adopt the most conservative hat that satisfies the
   prompt (read-only Reviewer/Verifier/Specialist), state the assumption in
   one line, and let the user correct it; ask one short question only if even
   the conservative hat cannot proceed. Switches never expand standing
   authorizations (fresh explicit push prompt, full-test-tier prompt,
   deletion approval, etc.).

   **c. Sole-agent mode.**
   An agent that finds no other active agent must not idle waiting for a
   planner or instructions. Declare provisional sole-agent mode on the board
   (`Sole-agent mode from <timestamp> (no other ACTIVE claim observed)`), then
   loop: Planner phase (select the single highest-value next task with explicit
   done-when, budget, files; one board entry; avoid manufacturing new plan
   docs) → announce switch to Worker → implement one coherent change, test the
   warranted tier, update docs/changelog, commit with worker prefix → labelled
   self-verification ("self-verified; sole agent; independence limited") →
   return to planner re-audit and select next task. Stop only when objectives
   are met or all remaining items are genuinely user-gated (fresh push prompt,
   explicit full-tier prompt, missing corpus, deletion approval), and report
   that short list. Re-check `git status`/board at every hat switch; if another
   agent's fresh claim, commits, or dirty WIP appear, exit sole-agent mode
   immediately, close the sole-mode section, yield claimed files, and resume
   normal single-hat discipline. For trivial/direct prompted tasks, collapse
   the planner phase to a one-line board selection; never bounce a direct
   implementation prompt back as "awaiting planner". Anti-patterns: waiting
   for another agent, endless planning without execution, executing without
   selection, claiming independent verification, continuing in sole mode after
   another claim appears, assigning yourself an unbounded task with no
   done-when/budget.

   **d. Session start checklist.**
   Read `AGENTS.md`, the protocol, the living plan/header + current queue/card,
   any reviewer plan addressed to you, and the knowledge index. Run
   `git status --short`, `git log --oneline -5`, and check commits not yet
   pushed. Read the board. If intended files/task are claimed, pick other work
   or coordinate via user/board. Post your board entry before working.

   **e. The board (`docs/agent-board.md`).**
   Agents cannot see each other's chats, so durable files are shared memory.
   The board is one deliberately append-mostly coordination file:
   - One section per role-session: role, task card, claimed files, scratch
     dir, locks held, started/ended timestamps (`YYYY-MM-DD HH:MM:SS ±HHMM`),
     status, budget/test/runtime summaries, latest integrated guidance.
   - Edit **only your own section**; editing another's only to mark a stale
     claim after checking git status/file mtimes, with a dated note.
   - Update at claim, lock acquire/release, handoff, and turn end. Board
     commits are path-scoped like any other and may be batched with the
     turn's main commit, but never include others' board edits.
   - A 30-second accurate entry beats a stale elaborate one.

   **e2. Work units and completion-gated planner review.**
   Commits and dirty WIP are progress checkpoints, not proof a task is done.
   The worker maintains a `Work units` block at the top of its board section:
   small reviewable `WU-<n>` items with scope/done-when, claimed files, status,
   commit range/checkpoints, evidence, doc updates, residual. Status vocabulary:
   `IN PROGRESS`; `IN PROGRESS — checkpoint <hash>` / `COMMITTED (checkpoint
   <hash>)` (committed but NOT complete); `BLOCKED (needs: ...)`; `COMPLETE
   (review-ready)` (done-when met, files committed and clean, verification and
   docs complete, nothing pending for the unit); `HANDED OFF (unverified)` /
   `PARKED` (not complete). Worker updates status on every turn/commit, splits
   work into multiple small units rather than one giant unit, marks finished
   units `COMPLETE` before opening the next, and reopens (or creates a fix
   unit) if revised after review. Planner rules: the worker-owned `Work units`
   statuses are the sole source of truth for review readiness — never infer
   completion from commit presence, clean/dirty tree, silence, elapsed time,
   or automation cycles (idle does not mean finished). Review only
   `COMPLETE (review-ready)` units (or an explicit scoped `REVIEW REQUESTED`
   question); leave in-progress/checkpoint commits unreviewed and do not
   advance a single HEAD baseline past them; track coverage per work-unit ID
   and declared range so earlier checkpoint commits are included when the unit
   completes. If no completed unreviewed unit exists, take no action (no
   guidance/commit/baseline advance; brief "no completed unreviewed work
   unit" reply). Scope guidance to completed units, never edit worker
   work-unit fields, and allow only labelled urgent safety/collision/user
   escalation for in-flight work. **Timestamp integrity exception:** workers
   must use valid actual current/commit times (never prefilled, guessed,
   rounded, or future); invalid/malformed/future-dated timestamps in worker
   records are reviewable even when idle or mid-unit. The planner records
   dated guidance naming exact file/line, recorded value, actual time, and
   required correction (fix record, keep changelog order, re-run docs checks,
   don't rewrite git history) without reviewing unfinished unit content.

   **f. File claims, hot files, dirty WIP.**
   One writer per file at a time; claim before editing and release by commit +
   board update. Claims are advisory — the dirty-tree check is the real
   signal. List the project's hot files explicitly (plans/status, changelogs,
   indexes, agent instructions, wisdom, status generators + guarded figures,
   external manifests). Rules: changelogs newest-first with both entries kept
   on conflict; smallest possible hunk for status docs, never rewrite with
   `write`; never copy counts between docs — re-measure or cite dated report,
   integrator re-measures at merge. If you find a dirty file you did not
   create: work elsewhere first; if you must touch it, read the diff,
   classify it as another's WIP, and either leave it and escalate via
   board/user, or (owner's claim absent/released) explicitly adopt it on the
   board with a diff summary — adoption means you own finishing or reverting
   it with recorded reasons. Never silently overwrite. Mention **worktree
   mode** as preferred with ≥3 agents or parallel same-subsystem work: sibling
   worktree at the same directory depth so relative `../` assets resolve,
   branch per role/task, integrator merges after warranted tests, delete
   branch after merge.

   **g. Committing in a shared tree.**
   Path-scoped staging only (`git add -- <your paths>`, then inspect
   `git diff --cached --stat`); never `git add -A`/`git add .` when others'
   changes exist. One coherent change per commit, concise message prefixed by
   hat for log-scanning (`[worker]`, `[reviewer]`, `[integrator]`,
   `[verifier]`). Non-trivial body states task card, tests run
   (tier/counts/duration/failures/skips), and evidence/report paths. End every
   turn with your own verified changes committed; others' dirty WIP may
   remain — say so explicitly. Forbidden without explicit user instruction:
   `git reset --hard`, `git checkout -- <file>` on others' edits, `git stash`
   of a shared tree, amending/rewording another's commit, force-push, history
   rewrites. If HEAD moved while you worked, check what landed (`git log -3`,
   `git diff HEAD -- <your files>`); untouched files → commit on top; same
   files → conflict procedure; never rebase shared `master` mid-task.

   **h. Conflict resolution procedure.**
   Types: dirty-tree collision, textual merge conflict, semantic conflict
   (each side passes alone), generated-count/manifest conflict, resource
   conflict, claim conflict. Steps:
   1. Stop and snapshot: git status, both sides' hashes, exact conflicting
      hunks. Never wholesale "ours/theirs".
   2. Attribute each hunk: commit/blame/diff, backing evidence (tests,
      reports, timestamps), board entries.
   3. Resolve semantically with role split: Integrator owns merge; Worker
      validates code-logic hunks; Reviewer/Verifier validates no evidence,
      count, or negative result was dropped. Single-agent Integrator still
      gets the other role's check where available.
   4. Canonical resolutions: code — merge compatible behaviours, prefer stronger
      current evidence (fresh tests > older report > assertion) and record the
      discarded alternative + why; docs/counts — re-measure, never average or
      copy stale numbers, keep both dated evidence entries, newest status wins
      while older text stays history; changelogs — keep both newest-first;
      generated files/manifests — regenerate from sources, never hand-merge.
   5. Re-verify the merged whole end-to-end (not just conflict markers): run
      targeted tests, then the warranted tier (quick minimum; shared/risky
      code normal), plus doc-consistency checks when docs moved. Pre-merge
      passes on each side prove nothing about the merge.
   6. Commit resolution separately:
      `[integrator] Merge <hashA> (<role>) + <hashB> (<role>): <what conflicted, how decided, tests>`.
   7. Escalate via board + final message with exact hunks when intent is
      unknowable, evidence contradicts both sides with no discriminator, or
      resolution would delete another agent's verified work. Guessing loses
      evidence.

   **i. Push protocol (multi-agent appendix).**
   Only the Integrator hat pushes. A fresh explicit user push prompt authorizes
   one exact HEAD/range; any new commit by either agent consumes the approval
   (later fixes/scrubs/rewrites/commits require a new prompt). Before pushing:
   confirm range matches the authorized prompt (`git rev-list origin/..HEAD`),
   working tree state, run the project's pre-push check (e.g.
   `python3 pre_push_check.py`), then push. Report check result, commits pushed
   (state `0` explicitly if up to date), ref range, remote/branch. No commits
   between final check and push. Never reuse an earlier push approval.

   **j. Shared-resource locks (board-claimed, one holder project-wide).**
   Table with the project's actual resources. Typical rows: test tiers
   (finish-before-runs and never-concurrent across agents; claim
   `TEST LOCK <tier>`; others do read-only/docs work); conversions/regeneration
   runs (same lock, project-wide `--jobs` cap total not per-agent); runtime
   clients/servers (one instance project-wide; `RUNTIME LOCK`; per-agent
   attempt budget still applies); scratch/temp (per-role subdirs with random
   names, space check before writes, stage don't delete others' stale scratch
   without policy grace + board note); external manifest/archive (single writer
   at a time, integrator syncs after a batch, dated filenames with task).
   A lock with no board update for >2h and no corresponding process may be
   declared stale by another agent with a dated note.

   **k. Handoffs.**
   Reviewer→Worker: dated plan doc + board entry; plans are evidence-graded —
   worker executes, but assumptions refuted by worker evidence go back into the
   living plan/board, not silent deviation. Worker→Reviewer: commits + status
   updates + changelog, then board note asking verification of specific claims
   (counts, runtimes, classifications); reviewer verifies by re-measurement,
   not by reading the worker's summary back. Anyone→User: blockers, role
   disputes, unknowable merge intent, push/full-tier/deletion approvals,
   phrased with exact decision needed (hunks, hashes, options). Session end:
   board section closed with what landed (hashes), what remains dirty and whose
   it is, locks released, next suggested step.

   **l. Anti-patterns (explicitly forbidden).**
   No editing/committing/reverting another agent's dirty files because "the
   tree should be clean"; no `git add -A` in a shared tree; no wholesale
   ours/theirs conflict resolution; no copying counts between docs instead of
   measuring; no two agents running tests/conversions/runtime simultaneously
   or raising per-agent job caps; no waiting when sole or planning endlessly
   instead of executing; no unilateral continuation in sole mode after another
   claim/WIP appears; no silently switching hats, implementing and
   self-approving, or treating a stale plan paragraph as permission to ignore
   newer evidence; no pushing on an approval consumed by another agent's
   commit; no leaving verified work uncommitted because the tree is dirty with
   others' changes (path-scope instead), and no committing others' changes as
   your own.

   **m. Evidence, truth, and change discipline (lessons learned).**
   Record verified reality and label experimental/partial/unsupported/planned
   distinctly. Never equate format decoding, unit tests, archive generation,
   or an isolated runtime load with broad acceptance. Commit/landing wording
   must match evidence exactly — disclose known flaky failures with their
   isolated-rerun and baseline status rather than calling a run "clean"; file
   load-sensitive timing thresholds as test-design fixes instead of chasing
   them as regressions. Pre-register success/completion criteria for expensive
   or budgeted attempts before spending the last attempt, including observable
   markers and fallback readings; distinguish entry-level observations from the
   actual completion claim. State the measured basis for thresholds. Record
   negative results and dead ends so they are not repeated. Sync indexes,
   changelogs, manifests, and archive counts after verified changes; run the
   project's doc-consistency tests.

   **n. Automation contract (two-agent planner/worker loop).**
   If scheduled prompts are available, define exactly two responsibilities,
   each targeting its own session and role:
   - **Planner strategy check** (periodic, e.g. every 300 s): "Adopt the
     planner role as an independent technical strategist and prompt author.
     Read the latest committed state, reports, completed work units, active
     mission, previous guidance/index, and worker acknowledgements/deviations.
     Completion-gated review: if a COMPLETE (review-ready) work unit exists
     and is unreviewed, record a separate `Planner review #N` verdict on the
     board with evidence; never review in-progress/checkpoint units or infer
     completion from idle/commits. Separately, when a meaningful planning
     cycle has new committed evidence, a stall, failure, architectural
     question, new corpus/format, or user request, independently analyze and
     publish a complete standalone Worker guidance prompt under
     `docs/planner-guidance/GNNN-...md` + README index pointer (file fully
     written/committed before advertising; ACTIVE/CONSUMED/SUPERSEDED/
     WITHDRAWN lifecycle; ack/deviation review); adapt depth to value and do
     not duplicate prompts/files/commits on routine ticks. Never touch active
     worker WIP or exceed budgets/locks." The planner commits path-scoped
     guidance/board/index files only; no worker WIP edits, no baseline
     advance past in-progress units; timestamp integrity exception applies.
   - **Worker guidance check** (same or slower cadence): "Adopt the worker
     role. Read `docs/planner-guidance/README.md` and the newest applicable
     ACTIVE guidance file (plus the board's Planner review/guidance pointers)
     at every work turn/work-unit boundary. If new applicable guidance exists,
     record `Guidance GNNN: ACK` (or `DEVIATION: <reason/evidence>`) in your
     own board/work-unit record, apply it with independent judgment, and
     record `APPLIED` with evidence when done; newer evidence/user directives/
     budgets/locks outrank guidance. Keep Work units statuses current. If no
     new guidance, fall back to the current mission; no ack-only or duplicate
     tick commits." Worker integrates with a `[worker]` commit/board note and
     marks units `COMPLETE (review-ready)` only when done-when/evidence/docs
     are complete.
   Provide create/list/pause/resume/delete management instructions; when
   changing cadence or prompt text, replace old timer(s) with new one(s) (no
   duplicate overlapping checks) and preserve the user-requested active/paused
   state; verify current automations via list rather than assuming. Keep
   automations bounded: no new work on unchanged state, no overlapping runtime
   attempts, and respect all budgets/locks.

5. **Plan output and acceptance.**
   Before landing, output a short plan covering: project-specific adaptation
   choices (paths, commands, hot files, locks, automation availability);
   files to create/edit; what existing rules outrank the protocol; validation
   (links, doc tests, quick tier); and how the protocol will be maintained
   (review cadence, promoting durable lessons into wisdom, updating hot-file
   lists and locks as the repo evolves). Done-when criteria: a new session can
   read `AGENTS.md` → protocol → board and know its role, claims, locks,
   commit/conflict/push rules without asking; no board claims are fictional;
   existing project authorizations and safety rules are unchanged; docs are
   indexed and consistent; only your own files are committed; push is not
   performed unless the user gave a fresh explicit push prompt for the exact
   range.

### Guardrails

- Do not do domain implementation work as part of this planning/setup task
  unless the user separately asked for it.
- Preserve this project's existing tests/tier policy, resource limits,
  read-only asset rules, secret/PII rules, and push authorization rules.
- Keep the protocol document concise and pointer-driven; keep `AGENTS.md`
  within its soft size limit by storing binding detail in the protocol doc.
- Use timestamps `YYYY-MM-DD HH:MM:SS ±HHMM`, dated evidence, and exact file
  paths/hashes in board and commit messages.
- If multiple agents are already active, post a board claim before editing
  shared docs and edit only your own section.

## PROMPT — end

---

## Appendix — ready-to-adapt snippets from the reference setup

### Board section template

```markdown
## <Role> session <YYYY-MM-DD>

- Role:
- Prompt classification: <explicit role / implied by request type / role-neutral (no switch)> (protocol §1.1)
- Previous hat: <role closed out how (commits / parked files) — or "none (session start)">
- Sole-agent mode: <none / ACTIVE from <timestamp> per protocol §1.2>
- Task:
- Claimed files:
- Locks (TEST/RUNTIME/none):
- Started:
- Work units (source of truth for planner review readiness; worker-owned, update every turn/commit):
  | Unit | Scope / done-when | Status | Commits | Evidence / notes |
  |---|---|---|---|---|
  | WU-1 | <what, done-when> | IN PROGRESS / IN PROGRESS — checkpoint <hash> / BLOCKED (needs: ...) / COMPLETE (review-ready) / HANDED OFF (unverified) / PARKED | <hashes> | <tests/evidence/residual> |
- Guidance: <GNNN ACK / APPLIED / DEVIATION: reason+evidence> (Worker reads planner-guidance index at every work turn/WU boundary)
- Status: ACTIVE / DONE (commits: <hashes>) / BLOCKED (needs: <exact decision>)
```

### Planner review section template

```markdown
## Planner review #<N> <YYYY-MM-DD HH:MM> <±HHMM> (<short topic>)

- Role: Planner (automation-triggered check; no worker/reviewer tasks taken)
- Evidence (<commit/board change>): <facts, counts, test results>
- Review verdict: <accepted/rejected + evidence> (separate from forward guidance)
- Forward guidance prompt: <GNNN ACTIVE file + index pointer, or `none/current GNNN still active`>
- Claimed files: `docs/agent-board.md` (this section only). Locks: none.
- Status: DONE (verdict/guidance recorded; worker WIP untouched)
```

### Commit message shapes

- `[worker] <task>: <what changed>`
- `[reviewer] <plan/review>: <decision>`
- `[planner] Publish guidance G<NNN>: <complete standalone prompt file first>`
- `[planner] Advertise guidance G<NNN>: <README index + board pointer; mark superseded>`
- `[planner] Planner review #<N>: <short verdict>` (separate from guidance prompt)
- `[integrator] Merge <hashA> (<role>) + <hashB> (<role>): <conflict, decision, tests>`

### Reference files in this project (optional comparison)

- `docs/multi-agent-protocol.md` — full binding protocol (§§1–10 + appendix).
- `docs/agent-board.md` — live board with worker/planner entries.
- `WISDOM.md` — durable agent principles, including cooperation rules.
- `docs/AGENT_EXECUTION_DISCIPLINE.md` — metacognition and strategic review.
