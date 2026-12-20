# G130 — Next mission plan: unblocked offline work while runtime is down

- **Guidance ID:** G130
- **Status:** ACTIVE
- **Published:** 2026-12-20 03:00:00 -0500
- **Updated:** 2026-12-20 03:00:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** Project-wide next-steps plan while the standalone Wine runtime is down (NVIDIA driver regression). All items are offline and executable without runtime. Supersedes the stale "blocked/user-gated" framing for offline work; runtime validation remains user-gated.
- **Source commit:** `1013692` (latest worker commit; runtime blocked on G129)
- **Evidence base:** `docs/current-mission.md` §13.4; G115-G129 guidance chain; WU-49/50/51 evidence; `scgt_aiw_mapping.py`; `media_tool.py`; `hat_safety.py`; `docs/negative-results-index.md`; `docs/reverse-engineering-playbook.md`. Read-only inspection 2026-12-20 02:55.
- **Supersedes:** none (G115-G129 remain ACTIVE; this is the overarching plan)
- **Superseded by:** none

## Assessment

The runtime environment is down (NVIDIA driver 580.196.07→580.196.11 regression; busy Wine IPC loop; G129 requests user authorization for downgrade). The worker has been productively working around it via bisects and experiments, but there is no actionable runtime guidance until the user decides.

Meanwhile, significant offline work remains that can advance the project's goal (functional, faithful GTR2 content across all simulators) without runtime:
1. **N32 AIW semantic reverse-engineering** — the experimental generator fabricates fields; we can derive semantics from the Rosetta-stone corpora.
2. **N13 offline validation** — HAT quality on converted tracks (structural + safety, no runtime).
3. **G102 crash triage** — static RE can be deepened (monitor-slot populator search via cross-references, comparison with working track).
4. **N19/N20 maintenance** — test counts, docs/path audit.
5. **Budget language removal** — user directed; docs still reference budgets as hard gates.

## Plan (ordered, each with done-when)

### P1 — N32 AIW semantic reverse-engineering (highest value, unblocked)

**Goal:** Replace fabricated fields in `generate_complete_aiw()` with derived ones, validated structurally and semantically.

**Method:**
1. **Build an AIW semantic validator** (`scgt_aiw_mapping.py` or a new module) that checks:
   - Waypoint ordering (monotonic cumulative distance, closed loop).
   - `wp_perp` is perpendicular to the tangent (dot product ~0).
   - `WP_PTRS` forms a valid linked list (prev/next consistency, no dangling indices).
   - Grid/pit/teleport counts match `[Features]` counts.
   - `wp_score` lap distance is monotonic and sums to `lap_length`.
   - `wp_width` ordering matches target invariants (from `scgt_aiw_expanded_target_evidence_20261216.json`: old SCGT `wp_width` ordering matches target invariants 13,809/13,809).
2. **Derive `wp_score` sector/checkpoint** from target evidence: F1C/NT2004 show `wp_score=(sector, lap_distance)` with sector from cumulative distance thirds. The old 4-field format's sector assignment can be derived from the same thirds. Implement and validate against the 27 SCGT AIWs (check monotonicity and total).
3. **Derive `wp_dwidth`** from target evidence: F1C shows d0==w2 in 28,818/72,723 (not a simple equality). Investigate whether `wp_dwidth` is a delta from `wp_width` (road edge) to a wider boundary (wall). Use the Guitarmaen editor source (`aiwwriter.cpp`) to understand the writer's convention. If no derivation is found, keep the conservative placeholder but document it.
4. **Derive `WP_PTRS[2]` (branch/teleport pointer):** The target evidence shows 34/34 GTR2 AIWs have GRID⊆TELEPORT with contiguous 0..103. For SCGT, all waypoints are on the main path (branch 0). Setting `WP_PTRS[2]=next` (as currently done) is likely correct for main-path waypoints. Validate by checking that the pointer forms a valid linked list.
5. **Derive PITS structure:** Use the stock target evidence (34/34 GTR2 AIWs have 3x garage/pit with 4-value Gar/Scr records). The current generator copies 3x. Validate counts match `pitspots`/`garagespots`.
6. **Test in-game when runtime is restored** (user-gated). Until then, structural + semantic validation is the gate.

**Done-when:** `generate_complete_aiw()` produces a structurally and semantically valid AIW (all validator checks pass) for all 27 SCGT track AIWs; fabricated fields reduced to those with no derivable source; report updated.

**Budget:** 1-2 sessions. No runtime.

### P2 — N13 offline validation (HAT quality on converted tracks)

**Goal:** Validate the promoted `coverage_preserve` default on converted (non-stock) tracks using structural/safety checks, without runtime.

**Method:**
1. Identify converted tracks with HAT templates + mesh + AIW (from preserved scratch or re-run track_to_gtr2 on a small layout).
2. Generate HATs with both `rank="index"` and default (coverage_preserve) and compare: needle count, covered waypoints, max_span, degenerate count, `validate_hat()` result, `hat_safety` problems.
3. Record in an archived report. If coverage_preserve shows no regression on converted tracks, strengthen the offline case (still not a runtime claim).
4. If no converted track is available offline, document the residual and skip (do not fabricate).

**Done-when:** Archived comparison report on ≥1 converted layout, or documented residual if unavailable.

**Budget:** bounded, 1 session. No runtime.

### P3 — G102 crash triage (static RE, deepen)

**Goal:** Locate the monitor-slot populator or narrow the hypothesis further.

**Method:**
1. **Cross-reference analysis:** Search all xrefs to `[driver+0x4010]` and `[driver+0x4010+0xfc*i]` in the disassembly. The worker found only 6 xrefs (all reads/lea). Check if any are in dynamically loaded DLLs or in code reached via vtables/indirect calls.
2. **Compare working vs crashing:** Diff the engine state (registry, track files, GDB) between a loading stock track (Anderstorp) and the crashing CampoGrande. Identify which state differs.
3. **Minimal CampoGrande variants:** Create track packages with subsets of the original (remove half the GMTs, remove specific sections) and test if they still crash. But this requires runtime — gated.
4. **Alternative RE:** Use `objdump` + `readelf` to check if the population code is in a separate DLL loaded at runtime (not in GTR2.exe). Search all DLLs in the install for the slot pattern.

**Done-when:** New discriminating evidence (populator located, or hypothesis narrowed to a specific subsystem/file). No runtime unless authorized.

**Budget:** 1 session. No runtime (static only).

### P4 — N19 test-tier measurement reconciliation (maintenance)

**Goal:** Keep test counts and measurements current.

**Method:**
1. Run quick tier (already done: 548 tests, 63 modules, 187.7s). Update `docs/testing-protocol.md` if needed.
2. Run normal tier if shared code changed (none since last normal run).
3. Audit skipped tests (8 quick skips): verify each is still valid and document reasons.
4. Update `docs/current-mission.md` §2.3 counts.

**Done-when:** Counts and measurements current; skipped tests audited; docs consistent.

**Budget:** quick tier only (normal if needed). No full tier.

### P5 — N20 historical docs/path audit (bounded)

**Goal:** Rewrite stale `${TMPDIR:-/tmp}/opencode` evidence references to archive paths or mark historical.

**Method:**
1. Search docs for `/tmp/opencode`, `$HOME/tmp`, and archive-relative evidence references.
2. Classify each as operational (current) or historical.
3. Update operational references to `../gtr2-project-archive/...` paths (verify manifest entry/hash).
4. Mark historical references as historical (do not rewrite timestamps).
5. Update `docs/tmpdir-policy.md` if needed.

**Done-when:** All current-use evidence paths resolve; historical references clearly labeled.

**Budget:** 1 session. No test tier (bounded link/manifest checks).

### P6 — Budget language removal (user directed)

**Goal:** Remove attempt-budget hard-gate language from docs where it acts as a constraint.

**Method:**
1. Update `AGENTS.md` (done: budget retirement note added).
2. Update `docs/current-mission.md` to remove budget caps from N-card acceptance criteria where they appear as hard gates (keep historical records).
3. Update `docs/testing-protocol.md` to remove "budget" language from tier descriptions (keep duration targets as measurements, not gates).
4. Update any guidance files that reference budgets.

**Done-when:** No doc presents an attempt budget as a hard gate; durations are measurements, not constraints.

**Budget:** bounded doc pass. No test tier (docs_consistency only).

### P7 — N32 AIW experimentation (offline, user-authorized fabrication)

**Goal:** Continue the experimental AIW generator and reduce fabricated fields.

**Method:**
1. Implement the semantic validator from P1.
2. Derive `wp_score` sector/checkpoint from target evidence.
3. Derive `wp_dwidth` from target evidence or Guitarmaen editor source.
4. Validate all 27 SCGT AIWs structurally + semantically.
5. Record in an archived report + manifest sync.

**Done-when:** Reduced fabricated fields; all 27 AIWs pass semantic validation.

**Budget:** 1-2 sessions. No runtime (runtime validation gated on user authorization).

## Execution order (updated)

1. P6 (budget language removal) — quick doc pass, unblocks conceptual clarity.
2. P1 (N32 AIW semantic reverse-engineering) — highest-value offline work.
3. P4 (N19 test-tier refresh) — maintenance.
4. P5 (N20 historical path audit) — bounded doc pass.
5. P2 (N13 offline validation) — strengthen offline case.
6. P3 (G102 static RE) — deepen crash triage.
7. P7 (N32 AIW experimentation) — reduce fabricated fields.

Runtime-dependent work (N17/N18, N13 promotion runtime proof, N32 runtime validation, G102 minimal-variant tests) remains user-gated.

## What this plan does NOT do

- Does not launch GTR2 or spend runtime attempts (user-gated).
- Does not claim runtime validation or playability.
- Does not fabricate AIW fields without documentation.
- Does not delete staged scratch (user action only).

## Why this plan helps

The runtime is down, but the offline conversion project is substantially complete. The remaining offline work (AIW semantics, HAT validation, crash triage, docs) can be done without runtime and will make the eventual runtime validation more productive. The plan prioritizes the highest-value unblocked work (AIW semantics) and keeps everything bounded and reversible.