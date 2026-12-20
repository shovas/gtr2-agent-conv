# G115 — Execute user directives: remove attempt budgets, unblock N32/G102, run N19/N20, runtime one-at-a-time

- **Guidance ID:** G115
- **Status:** ACTIVE
- **Published:** 2026-12-20 00:15:00 -0500
- **Updated:** 2026-12-20 00:15:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** Project-wide policy and queue changes from user directives 2026-12-20: remove attempt budgets; allow runtime launches one at a time; delete staged scratch (done); backup to `$HOME/tmp` with justification; N13 promoted (done `da9a4c8`); N32 unblocked for experimentation (fabrication allowed, use available repos); G102 experiments; N19/N20 proceed. No runtime launch in this guidance.
- **Source commit:** `f9b8009` (N13 promotion documented) + uncommitted WIP none
- **Evidence base:** User directives 2026-12-20; `docs/current-mission.md` §13.4; G102 crash report `crash_triage/crash_report.json`; G111/G112 N32 evidence; `scgt_aiw_mapping.py`; guitarmaen editor source; `docs/tmpdir-policy.md`. Read-only inspection.
- **Supersedes:** none (G114 CONSUMED)
- **Superseded by:** none

## Policy changes (apply immediately)

1. **Remove all attempt budgets.** E1/E5/pit-in/FT-R2/debugger caps are retired. Investigations continue until the agent runs out of ideas or hits a genuine blocker, not an arbitrary count. Update mission/docs to drop budget language where it appears as a hard gate (keep historical records as history).
2. **Runtime launches allowed one at a time.** No concurrent game instances; obey process caps/nice/ionice per `docs/resource-limits.md`. No budget limit, but each run must be pre-registered with success/failure criteria and archived.
3. **Staged scratch deleted** (`/tmp/scratch-staging-oekavceo.deleteme`, ~19 GB) — done 2026-12-20.
4. **Backup to `$HOME/tmp` permitted** when justified: agent must record why the artifact must persist, size, and a reconsideration/deletion condition. `$HOME/tmp` is not subject to 10-day cleanup but still finite; treat as long-term scratch with explicit justification.

## N32 unblock (SCGT AIW)

The user has authorized experimentation including imperfect AIW generation. Do not treat the old-schema gap as a hard blocker. Use available resources (`../isimotor/guitarmaen-aiw-cam-editor-gtr2-qt`, stock target AIWs, F1C/NT2004 AIWs, `scgt_aiw_mapping.py`, `scgt_aiw_target_semantics_20261216.json`) to:
- Reverse-engineer `wp_score`/`wp_dwidth`/PITS semantics from target AIWs (statistical + structural, not guesswork).
- Build a generator that emits syntactically complete GTR2 AIWs from SCGT data, even if some fields are approximate, and validate structurally + in a converted track package.
- Test in-game as soon as a plausible AIW exists; iterate from runtime feedback.
- Fabrication is allowed for experimentation, but every fabricated field must be documented and revisited.

## G102 (post-load crash) experiments

The monitor-slot populator is unknown. Plan experiments:
- Capture a full (non-compact) minidump and disassemble the population path with a debugger (Wine winedbg or x64dbg under Wine) to find the writer of `[driver+0x4010]`.
- Compare a loading (stock Anderstorp) vs crashing (CampoGrande) run to identify which engine-state transition differs.
- Try minimal CampoGrande variants (remove suspected sections) to isolate the trigger.
- Test whether the crash reproduces with a stock AIW/GDB (content vs. state-population hypothesis).
Archive all findings; no budget cap.

## N19 and N20

- N19: proceed with test-tier measurement refresh and skipped-test audit as maintenance; run quick/normal when shared code changes.
- N20: proceed with historical docs/path audit; rewrite stale `${TMPDIR:-/tmp}/opencode` references to archive paths.

## Execution order

1. N19 quick measurement refresh (quick tier).
2. N20 historical path audit (bounded doc pass).
3. N32 experimentation (AIW reverse-engineering + generator prototype + structural validation).
4. G102 experiments (debugger + minimal variants).
5. Runtime sessions one at a time as hypotheses require.

## Done-when

- Budget language removed from mission/AGENTS where it acts as a hard gate.
- N32 has a working (possibly approximate) AIW generator validated structurally on at least one layout, with runtime feedback if authorized.
- G102 has new discriminating evidence (writer located or hypothesis narrowed).
- N19/N20 refreshed.

## Limits

Runtime one at a time. No concurrent game instances. Process caps/nice/ionice per `docs/resource-limits.md`. No game data/binaries/secrets committed. Justify any `$HOME/tmp` backup in the same commit.