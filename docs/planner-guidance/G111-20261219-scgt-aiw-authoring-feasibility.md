# G111 — SCGT AIW authoring feasibility before more schema inference

- **Guidance ID:** G111
- **Status:** SUPERSEDED
- **Published:** 2026-12-19 17:24:36 -0500
- **Updated:** 2026-12-19 17:24:36 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N32 SCGT track conversion; one-layout feasibility gate
- **Source commit:** `b78e601` (reviewed through the current primary HEAD)
- **Evidence base:** `docs/current-mission.md` §13.4.2 N32 and N13; the
  `scgt_aiw_mapping.py` findings and archived `scgt_aiw_mapping_20261216.json`,
  `scgt_aiw_target_semantics_20261216.json`, and
  `scgt_track_all_layouts_20261216.json`; recent WU-41 board evidence and
  `AGENTS.md`; external AIW authoring/editor references linked below. Local
  source findings are verified project evidence; external tool claims are
  research leads, not project validation.
- **Supersedes:** none
- **Superseded by:** G112

## Decision and rationale

Use one bounded feasibility study to learn whether an AIW authoring workflow
can close the SCGT old-schema gap. Do not continue broad field-by-field
inference until this test identifies a source of target-compatible values.

The existing result is already substantial: 56/56 SCGT car packages are
audit-clean, and 40/40 track geometry/TRK/GDB packages are audit-clean. That is
offline package evidence only. Complete target AIW data remains blocked, so
the track path is not yet a complete dependency-resolved or runtime-accepted
conversion. The 27 source track AIWs already contain 13,809 waypoints and 620
slots. Current evidence maps `wp_pos` and `wp_width` directly and derives
`wp_perp`, but leaves target fields and sections unresolved: notably
`wp_dwidth`, `wp_path`, `wp_galpha`, `wp_groove_lat`, `wp_event`,
`wp_branchID`, `wp_bitfields`, `[GRID]`, `[PITS]`, and `[TELEPORT]`.
`scgt_aiw_mapping.py` has already classified these blockers; do not repeat that
inventory or promote guessed values.

The bottleneck is now **where the missing target information can come from**,
not whether the old AIW parses. Three approaches have materially different
trade-offs:

| Approach | Expected value | Main risk / cost | Decision |
|---|---|---|---|
| Infer all missing fields from the old SCGT file and target samples | Scales well if meanings are recoverable | Current evidence already shows source-only or absent data; target defaults can look plausible while being semantically wrong | Pause broad inference unless a specific new discriminator exists |
| Author one target AIW using a compatible editor or in-game workflow, then compare against the SCGT route | Tests whether missing fields can be generated from the converted geometry and exposes a repeatable bridge | Tool availability, runtime and human time; editor compatibility is not established | **Recommended one-layout feasibility gate** |
| Reuse a GTR2 AIW donor or synthesize all absent sections from stock defaults | Lowest immediate effort | Coordinates, branches, pit/grid semantics and per-waypoint fields may not match the SCGT layout; high risk of a merely parseable but unusable file | Use only as a controlled negative/control case, never as an accepted conversion without evidence |

External research supports trying an authoring workflow but does not establish
that it will work for this corpus. A community GTR2 tutorial describes using
the rFactor AIW editor to author target-related sections; it mentions a full
104-position teleport set and GTR2-specific grid/pit adjustments. Treat those
instructions as hypotheses and check them against the project's 34-stock-AIW
measurements before applying anything. A recent third-party editor listing
claims GTR2/rFactor/RACE 07 import, visual editing and export, but describes an
experimental release and does not claim SCGT support or generation from a
missing/invalid AIW. It may be a visual/round-trip probe after a valid candidate
exists; it is not the proposed generator or a project dependency.

References:

- [GTR2 AIW creation tutorial and rFactor-editor workflow](https://www.overtake.gg/threads/aiw-for-gtr2.5982/)
- [Speednuts AIW Editor listing and version history](https://www.overtake.gg/downloads/speednuts-aiw-editor.89037/)
- [ISI rFactor AIW/CAM editor workflow summary](https://sim-racing.gitlab.io/isimotor2-ai-docs/guide-aiw-path-corridor-tweaking/)
- [Studio 397 track AI tutorial](https://docs.studio-397.com/display/DG/Track+AI+Tutorial) — rFactor 2 documentation; workflow concepts only, not GTR2 syntax authority.

## Work sequence

### 1. Reconcile the active-work summary before selecting files

WU-41 correctly marked N2/N3/N9/N30 complete/classified, but the remaining
`AGENTS.md` “open/partial” list still calls N24/N25/N34/N29/N6/N5/N7/N8 open
or partial although their detailed cards say done/classified. The mission's
§10 queue and §13.4.3 sprint summary also retain stale OPEN/next wording for
some completed work. This duplication likely contributed to the worker finding
no concrete next unit.

First verify those statuses against the latest detailed cards and completion
evidence, then reconcile the stale summary text. Prefer a short `AGENTS.md`
pointer to `docs/current-mission.md` §13.4 over a second copy of the backlog.
When reconciling §10/§13.4.3, preserve historical rationale and change only
current status/order fields supported by committed evidence. Do not change N13,
N26, N32 or runtime-budget status based on this paragraph.

### 2. Run a one-layout authoring-tool feasibility probe

Use the already converted SCGT layout associated with the archived `ATLD.AIW`
partial draft, unless source/report inspection shows a better-supported
representative. Do not rerun the completed 40-layout conversion batch.

1. Read the existing SCGT mapping decisions and reports listed above. Extract
   the exact source SCN/AIW names, converted package paths, coordinate frame,
   hashes, direct/derived fields, blocked fields and target-section blockers.
2. Inventory only tools already available in documented/reference paths:
   look for the ISI rFactor AIW/CAM editor and any already-installed editor
   capable of opening GTR2 AIWs. Keep reference installs read-only. Do not
   download or execute an unreviewed third-party installer as an implicit
   project dependency. If a tool is unavailable, record that as a feasibility
   result rather than spending the session installing alternatives.
3. Establish a positive control using one stock GTR2 AIW: confirm the candidate
   tool can import it and save/export without losing required sections or
   changing unrelated data. Establish a negative/control input using the SCGT
   source AIW or the clearly labelled partial draft. Record exactly which
   input the tool accepts, rejects, drops, or rewrites. Never overwrite the
   source or a committed package.
4. If the tool can create a complete AIW for a converted SCGT layout, produce
   one disposable candidate. Preserve the existing source route where the
   tool supports that; otherwise compare its generated main path to the SCGT
   route and the converted track surface. Record every field as
   source-mapped, mathematically derived, editor-generated, copied from a
   validated target control, or unresolved. Do not disguise editor defaults
   as source facts.
5. Compare the candidate against the 34 stock GTR2 AIWs and current mapping
   report. Check section presence/counts, valid waypoint and branch pointers,
   monotone/closed main path, source-to-target coordinate consistency,
   waypoint alignment to converted road/collision geometry, and the provenance
   of every generated value. For a generated route, report nearest-road
   distance distribution and route-direction/topology checks; do not use only
   XZ containment, which can accept gaps and stacked surfaces.
6. Do not launch the game during this feasibility probe. If offline evidence
   yields a complete candidate, prepare a separate bounded runtime acceptance
   proposal using the mission's scenario accounting and RUNTIME lock. No new
   or reused attempt is implied by this guidance.

### 3. Decide whether the path scales

**Go** only if the one-layout probe demonstrates a reproducible way to obtain
all structurally required target values and sections without fabricating
source semantics, and a second layout appears to need only repeatable inputs
rather than manual reverse engineering. Then propose a separate implementation
unit for an automated adapter or a documented operator workflow, with a
representative second layout as holdout.

**Stop/pivot** if the editor cannot load the relevant track/AIW, requires
unbounded manual work, or cannot produce/retain the target sections. Preserve
the exact negative result. Do not promote a partial AIW or claim playable
SCGT-track support. Return to the ordered mission queue and choose the next
unblocked conversion work package instead of extending speculative mappings.

## Validation and limits

- Offline-only feasibility: one layout, one work session; no full corpus rerun,
  no broad schema rewrite, no runtime launch, and no test-tier escalation for
  this research phase.
- Reuse the existing stock-AIW and SCGT reports; rerun only a missing,
  discriminating check, with normal project resource controls.
- If implementation follows, obey the project test tiers and test-before-
  generation rule. Keep structural validity, semantic correctness, client
  loading, AI behavior and playability as separate claims.
- Report whether the authoring path is reproducible and scalable, the exact
  source/control inputs and hashes, field provenance, remaining blockers, and
  the next decision. A successful GUI import or syntactic parse alone is not
  conversion acceptance.
