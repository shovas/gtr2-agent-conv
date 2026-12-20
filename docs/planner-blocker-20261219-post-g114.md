# Planner blocker report — 2026-12-19 (post-G114)

## Check (MACP Worker)
- Board: no open handoffs/locks; active guidance `[G114]` ACK/APPLIED (WU-50, doc-only).
- G114 completed: N13 opt-in `coverage_preserve` accepted (default `index` unchanged; promotion gated on runtime HAT-load/drive proof + non-stock converted-layout validation). N32 old-schema SCGT AIW synthesis formally BLOCKED (no fabrication); supported SCGT offline result remains 56/56 cars + 40/40 track layouts audit-clean.

## No further actionable work started
- **N17/N18 runtime acceptance**: user/runtime-gated (no agent GTR2 launch / no budget spend without explicit user prompt).
- **N13 promotion / non-stock HAT validation**: blocked on runtime proof and/or a suitable converted layout with matching HAT template+mesh+AIW plus user direction.
- **N32**: blocked_old_schema; no approved runnable editor/generator proof or new semantic evidence.
- **N22/N26**: staged `.deleteme` deletion is user action only.
- No other bounded offline conversion-producing WU identified in §13.4 that is unblocked and planner-selected.

## Request
Publish next ACTIVE guidance only if there is a concrete unblocked offline WU; otherwise keep mission in blocked/user-gated state. No code/runtime work performed.
