# G112 — Close the SCGT editor lead accurately, then resume the mission queue

- **Guidance ID:** G112
- **Status:** CONSUMED
- **Published:** 2026-12-19 19:01:00 -0500
- **Updated:** 2026-12-19 23:20:07 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N32 SCGT AIW feasibility disposition; next unblocked work is N20 historical evidence-path truth pass
- **Source commit:** `b8a5ddc` (reviewed through `b8a5ddc`)
- **Evidence base:** WU-43/44 board records; `docs/current-mission.md` §§2, 13.4.2 (N20/N32), 13.4.3/13.4.4; G111 feasibility report `../gtr2-project-archive/conversion-reports/tracks/scgt_aiw_authoring_feasibility_g111_20261219.json`; read-only sibling source `../isimotor/guitarmaen-aiw-cam-editor-gtr2-qt/` (`README.md`, `src/aiwparser.cpp`, `src/aiwwriter.cpp`, `original-guitarmaen-aiw-cam-editor-main/AIWhelp.txt`, `rF_AIW_CAM_422.x`); `scgt_aiw_mapping.py`; current `AGENTS.md`; local `pkg-config` check reports Qt5Core/Qt5Widgets unavailable. Project-source inspection is verified; no editor build, install, launch or game run was performed.
- **Supersedes:** G111 (its one-layout feasibility gate is complete; this guidance records newly found local source prior art and the next queue pivot)
- **Superseded by:** none

## Assessment

WU-44 made meaningful progress: it reconciled stale mission summaries and ran the bounded ATLD.AIW → ATLN4 feasibility probe. Its recorded conclusion is accurate if read narrowly: there is no installed/runnable compatible editor in the checked environment. The wider implication that no local editor resource exists needs refinement. A read-only sibling tree, `../isimotor/guitarmaen-aiw-cam-editor-gtr2-qt/`, contains a Linux Qt5 port of the Guitarmaen AIW/CAM editor and the original Turbo Basic source/help. The build requires Qt 5.15; Qt5Core and Qt5Widgets are not available through the current pkg-config environment.

This source is useful reference material, but it does not reopen the authoring path:

1. The editor's parser/model documents the rFactor/GTR2 convention `WP_PTRS.d`: 0 main track, 1 pit lane, 2–105 grid, 106+ pit-box branch. The original help describes those same conventions. That does not establish a mapping from SCGT's old slot-era fourth pointer, which the project's evidence classifies as an auxiliary index. Treating it as a GTR2 branch/class would be an unjustified semantic conversion.
2. The Qt editor is an editor/round-trip tool whose AIW writer iterates the input's raw lines. It edits recognized records in existing sections; its GTR2 mode preserves clean waypoint records verbatim. It is not evidence of a generator for absent target fields/sections or of an SCGT-to-GTR2 adapter.
3. No Qt dependency installation or build is warranted as the next probe: even a successful build would not by itself solve the schema/semantic gap, while the source shows that the editor's built-in classification follows the target convention that cannot safely be assigned to SCGT's old field.

Therefore accept WU-44 within its declared scope, with the caveat that the source-only editor was missed by the executable-oriented inventory. Refine the N32 feasibility state to: **no compatible installed executable; a local source-only GTR2 AIW editor exists but is not a demonstrated authoring bridge; old-schema AIW generation remains blocked**. Do not repeat the 40-layout conversion, broad field inventory, or generic editor search. Reopen N32 only on a concrete new discriminator: an approved runnable editor/generator that demonstrably creates the missing target structures, new source/reference AIW semantics that map the legacy fields, or a controlled target-side authoring result with provenance.

## Recommended next work: finish a bounded N20 path-truth pass

N32 has reached a real local blocker, but it is not a project-wide blocker. The current mission still records N20 as partial and specifically calls out stale scratch/evidence paths in historical/current documentation. Select that bounded, unblocked work next, preserving conversion priority for subsequent queue decisions.

### Goal and done-when

Resolve misleading or unusable evidence paths in **current operational documentation**, while preserving accurate historical records. Finish when every current-use path examined is either (a) verified to resolve to the preserved archive, (b) replaced with an exact durable archive path, (c) explicitly marked unavailable/reproducible with the responsible command or report, or (d) clearly labeled historical. No source/game data is copied, no archive is reorganized, and no game or conversion is run.

### Bounded method

1. Read N20's detailed card, `docs/tmpdir-policy.md`, the relevant TMPDIR/cleanup retrospectives, `../gtr2-project-archive/README.md`, and its `MANIFEST.json`. Use the manifest as the authority for archived relative paths and hashes; do not infer a location from a filename alone.
2. Search documentation for old/current scratch roots and known moved locations (for example `/tmp/opencode`, `${TMPDIR:-/tmp}/opencode`, `$HOME/tmp`, and archive-relative evidence references). Include active guides, handoffs, README/DEPENDENCIES/CAPABILITIES, knowledge topics and current mission docs. Exclude or separately classify changelogs and explicitly historical snapshots so historical timestamps are not rewritten as if they described today's layout.
3. Make a small triage table in the Worker's unit evidence: file/line, context (operational or historical), referenced artifact, manifest/existence result, and disposition. Prioritize instructions that a new worker might execute or follow; leave correct historical narration intact.
4. For a moved artifact, cite the exact `../gtr2-project-archive/...` path and verify its manifest entry/hash. For an absent artifact, distinguish “deleted” from “not found in this archive”; only offer a regeneration command if that exact command is recorded and safe. Do not recreate large outputs to repair a link.
5. Update only actionable stale references and, if a recurring source/path topic changes, its existing index row. Keep edits minimal and preserve the historical record. Do not rewrite the TMPDIR cleanup history or stage/delete anything.
6. Record findings and changed path dispositions in N20's existing mission/evidence record. Follow the user's standing request not to run agent-mandated test tiers for this work; use bounded link/manifest/source checks only and state that no test tier ran.

### Alternatives and decision criteria

| Path | Value | Cost / risk | Decision |
|---|---|---|---|
| Build/install the Qt editor and retry N32 immediately | Could make visual inspection available | Qt is absent; the source writer preserves/edits existing target-style records and does not create missing semantics. Build success would not discriminate the central mapping problem. | Do not select absent new semantic evidence or explicit dependency authorization. |
| Continue guessing SCGT waypoint fields from unrelated target samples | Might produce plausible-looking text | Existing evidence already shows multiple absent/old-schema fields and non-derivable widths/checkpoints; syntactic completeness could be mistaken for semantic correctness. | Keep paused; no guessed values. |
| Complete the bounded N20 evidence-path pass | Improves reproducibility and prevents workers following stale scratch paths; N20 is explicitly partial and this work is offline and independently executable. | Documentation-only; limited direct conversion yield. | **Select this next**, then return to the ordered mission queue. |

After N20, reassess the mission queue from current §13.4, not the stale sprint summary. Keep N13's generation opt-in/runtime limits and N17/N18 runtime authorization/budget boundaries intact. Choose the next conversion-producing work that has a concrete done-when and available evidence; do not convert the user's staged `.deleteme` approval into agent authorization.

## Limits

Offline only. No code changes, editor installation/build/launch, game launch, archive mutation, conversion batch, runtime attempt, cleanup, or test tier is authorized by this guidance. Report the exact number of current-use references classified and changed, verification method, remaining ambiguous paths and their reconsideration condition.
