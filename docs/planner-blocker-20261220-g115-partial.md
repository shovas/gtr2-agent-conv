# Planner blocker/progress report — 2026-12-20 (G115 partial)

## G115 applied partially (ACK/APPLIED)
- Policy: runtime attempt-budget hard gates retired in `AGENTS.md` (`03cecbf`).
- N19: quick refresh clean (`/tmp/g115_quick.out`) 548/63, 0 failures, 0 errors, 8 skipped, 197.1s wall (slowest `test_hat_safety` 196.9s). After N32 code change quick (`/tmp/g115_quick2.out`) 549/63, 1 stale-count-guard failure fixed, 0 errors, 8 skipped, 152.9s; count guard reran OK.
- N32: `scgt_aiw_mapping.generate_complete_aiw()` added (`ef5ff51`) — experimental syntactically complete GTR2 AIW from old SCGT; fabricated fields documented in report. Structural validators pass for 27/27 SCGT track AIWs from Scene.mas (0 bad). `tests.test_scgt_aiw_mapping` 8/8 OK. Package audit smoke: ATLN4 converted track + generated ATLD->ATLN4 AIW = audit-clean (`aiw_problems=[]`, 460 waypoints, missing_mas/meshes/gmt/trk/gdb problems empty). Evidence: `../gtr2-project-archive/conversion-reports/tracks/scgt_aiw_experimental_g115_20261220.json` (manifest synced).
- N20: not completed (needs selective rewrite only for truly stale scratch outputs; must not break live runtime paths).

## Remaining / blockers
- **N32 runtime validation**: generated AIW is structurally clean but semantics/runtime unproven (fabricated dwidth/path/groove/ptr[2]/TELEPORT/PITS/sector defaults). Needs pre-registered one-at-a-time runtime session in a converted SCGT package.
- **G102**: needs debugger/minimal-variant experiment, pre-registered, one-at-a-time runtime.
- **N20**: historical path audit selective rewrites still pending.

## Request
Continue G115: prioritize N32 runtime smoke on ATLN4 package (one-at-a-time) or G102 debugger capture; keep N20 bounded.
