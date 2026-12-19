# Multi-Agent Cooperation Protocol (MACP) — adoption prompt

This guide identifies the files to reuse when adopting the **Multi-Agent
Cooperation Protocol (MACP)** in another agent-driven project and provides a
bootstrap prompt for the target repository. MACP references mean this protocol.

## Files to reuse

Copy the protocol and helper as source material, then initialize fresh state:

- [`multi-agent-protocol.md`](multi-agent-protocol.md) — binding roles, review
  and guidance lifecycle, coordination rules, and Worker–Planner bump loop.
- [`../macp_board.py`](../macp_board.py) — validates and commits structured
  board updates. Adapt its hardcoded paths, primary branch name, worktree and
  locking assumptions to the target project before use.
- [`experiment-records/README.md`](experiment-records/README.md) — include if
  adopting MACP's structured experiment-record practice.
- [`agent-board.md`](agent-board.md) — adapt as a pointer to the live JSON
  board and board helper.
- `docs/agent-board.json` — create a **new empty board**; do not copy live
  sessions, work units, locks, budgets, reservations or history. The current
  schema-3 empty shape is:

  ```json
  {
    "schema_version": 3,
    "revision": 1,
    "next_unit": 1,
    "sessions": {},
    "units": {},
    "handoffs": {},
    "locks": {},
    "budgets": {},
    "reservations": {}
  }
  ```

- `docs/planner-guidance/README.md` — create a fresh guidance index. Do not
  copy this project's G088–G110 entries or their project-specific prompts.

Integrate a concise MACP pointer into the target project's `AGENTS.md`; do not
replace that file with this project's instructions. The current protocol also
expects agents to read `WISDOM.md` and `docs/AGENT_EXECUTION_DISCIPLINE.md`.
Copy or adapt those only if their principles fit the target project; otherwise
change the protocol to point to that project's equivalent guidance.

Optional test references to adapt are `tests/test_macp_board.py` and
`tests/test_planner_guidance.py`. `tests/test_docs_consistency.py` is more
project-specific. Do not copy the live board, board archive, historical
`G*.md` prompts, experiment result JSON, or MACP migration/hardening plans as
starter state.

The existing project instructions, testing rules, branch, budgets, resources,
and mission always need target-specific review. The JSON shape is readable,
but the helper and protocol define the supported validation and lifecycle.

## Bootstrap prompt

Paste the prompt below into a fresh agent session in the target repository
after copying the source files. Adapt the file paths in the prompt if you place
the files elsewhere.

```text
Bootstrap the Multi-Agent Cooperation Protocol (MACP) in this project.

The source files have been copied into this repository. Treat these paths as
MACP source material:

- docs/multi-agent-protocol.md
- macp_board.py
- docs/experiment-records/README.md, if present
- docs/agent-board.md
- docs/agent-board.json
- docs/planner-guidance/README.md

MACP means “Multi-Agent Cooperation Protocol.” It is the project's shared
protocol for coordinating agents; references to “MACP” in prompts and project
documentation mean this protocol.

Your task is to inspect the project, adapt MACP to its real constraints, and
bootstrap usable coordination. Do not assume the copied files are already
correct for this project.

First inspect:
- AGENTS.md and any other agent instructions
- the project goal, current plan/status documents, and relevant knowledge index
- git status, recent commit history, default branch, worktree layout, and commit
  conventions
- test, lint, CI, push, scratch, resource, safety, and secret-handling rules
- shared resources and frequently edited or single-writer files

Preserve the project's existing instructions and priorities. Do not import
another project's mission, paths, budgets, branch name, test policy, resource
rules, or domain-specific guidance.

Then review each copied MACP file and produce an adaptation plan. In particular:

1. Check the protocol's references and startup requirements. Replace
   project-specific prerequisites with this project's equivalents, or remove
   them when they do not apply.
2. Inspect macp_board.py for hardcoded paths, branch names, worktree and lock
   assumptions, and dependencies. Adapt it to the project's actual setup.
3. Initialize a valid empty board and a fresh planner-guidance index. Do not
   import another project's sessions, work units, locks, budgets, history, or
   guidance prompts.
4. Keep the board helper and JSON schema consistent. Agents should use the
   helper for board updates; the JSON's self-describing structure does not
   replace the protocol's required lifecycle and validation rules.
5. Integrate a concise pointer into AGENTS.md so agents know when to read the
   protocol, how to claim work, and where the current mission and guidance are.
   Preserve existing AGENTS.md content and precedence.
6. Include the experiment-record README and its practice only if suitable.
   Adapt or omit practices that conflict with project constraints.
7. Consider adapting the MACP tests and documentation checks. Follow this
   project's test rules and budgets; do not run any test tier that its
   instructions prohibit or that requires explicit authorization.
8. Check links, paths, board validity, helper behavior, and protocol
   consistency using permitted checks. Report any validation you could not
   perform; do not claim unperformed checks passed.
9. Make only changes needed for a coherent, practical adoption. Commit only
   your own related files using this project's commit conventions. Do not push
   unless the user explicitly requests it for the current commit range.

MACP's core behavior should preserve these principles:
- Roles are session/turn hats with explicit ownership boundaries.
- Planner strategy and forward Worker guidance are distinct from
  completion-gated work review.
- Guidance is complete and versioned before it is advertised; Workers record
  acknowledgement, application, or evidence-based deviation.
- Shared claims, locks, handoffs, work units, and review status are durable
  and verifiable.
- A blocked Worker commits a blocker report; a Planner with no meaningful new
  progress commits a responsive bump plan; the other role reviews and responds.
  Bump exchanges are separate from formal work-unit completion and review.
- Agents retain independent judgment and follow newer evidence and this
  project's higher-priority instructions.
- No agent edits or commits another agent's unclaimed work.

Finish by reporting:
- the adapted MACP files and any files intentionally omitted
- project-specific assumptions or protocol changes
- checks performed and their results
- remaining adoption work or blockers
- commit hashes, if changes were committed
```
