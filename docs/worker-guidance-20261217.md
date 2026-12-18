# Worker guidance — 2026-12-17

Status: **SUPERSEDED (2026-12-17 23:43 -0500) by versioned guidance
[`G088`](planner-guidance/G088-20261217-playability-runtime-acceptance.md) and
the handoff index [`docs/planner-guidance/README.md`](planner-guidance/README.md).**
Retained as historical context only; Workers must read the current guidance
index and its ACTIVE prompt(s), not this legacy note, for current direction.
Original note follows unchanged for history:

Broad 2026-12-17 planner guidance derived from the project progress review;
read together with `AGENTS.md`, `docs/multi-agent-protocol.md`,
`docs/current-mission.md` (live plan outranks this note where they differ),
and `docs/agent-board.md`. Durable principles live in `WISDOM.md`.

## Mission bar

We have built a strong offline conversion foundation: broad car/track package
coverage, mature format decoders, repeatable audits, and a working standalone
Wine runtime. The project goal is **functional, faithful, playable GTR2 content
across every isiMotor-lineage simulator**, not merely structurally valid
archives. Treat offline level-4 validation as a foundation, not completion.

## 1. Work on the goal bottlenecks, not more of what already works

The main gap is now **playability and fidelity evidence**. Prioritize in this
order unless stronger evidence redirects you:

1. **Reliable stock-content driving/AI acceptance mechanism** — establish a
   verified control/AI strategy on stock GTR2 before spending converted-content
   runtime attempts. Determine whether AI opponents can complete laps
   independently; keep that result distinct from player-controlled laps.
2. **Reusable multi-family runtime acceptance matrix** — representative source
   simulators across engine generations; distinguish menu discovery, session
   entry, rendering, HAT load, telemetry/movement, AI laps, full-lap
   completion, pit functionality, and source fidelity.
3. **SCE/AMS track scene resolution** — source `Locations` lacks `.scn`/`.trk`
   for most layouts, so current packages are empty synthesized TRKs. Investigate
   whether source scene placement exists elsewhere or must be classified as
   missing/generated. Do not call archive conversion playable track conversion.
4. **SCGT old-schema AIW synthesis** — continue from `scgt_aiw_mapping.py`;
   distinguish source-faithful fields from explicitly experimental generated
   metadata and validate generated navigation metadata independently.
5. **Fidelity improvements** — turn physics/unit mappings, AI/pit logic,
   audio/animation, cockpit, and source-vs-fallback provenance into tested
   converter behavior; compare measurable behavior where practical.
6. **Deferred/residual items** — sentinel-waypoint reciprocal parent semantics
   offline; keep full-lap attempt 4 reserved behind a pre-registered,
   evidence-driven strategy with observable control confirmation.

## 2. Work-unit discipline

- Split work into small, reviewable `WU-<n>` units with explicit scope/
  done-when, claimed files, and evidence. Avoid giant multi-deliverable units
  and acknowledgment-only commits.
- Use the board status vocabulary correctly: `IN PROGRESS`,
  `IN PROGRESS — checkpoint <hash>`, `BLOCKED`, `COMPLETE (review-ready)`,
  `HANDED OFF`, `PARKED`.
- Mark a unit `COMPLETE (review-ready)` only when done-when is met,
  verification is recorded, docs/changelogs are updated, and no edits remain
  pending for that unit. Do not mark committed checkpoints complete.
- Use actual timestamps (`date` / commit time). Never prefill, round up, or
  future-date.

## 3. Validation and evidence rules

- **Never let a package pass vacuously.** If a metric can be zero/empty/missing
  and still look "clean", add a non-vacuous guard or report it explicitly (as
  the `trk_scene_problems` guard now does). A package with valid archives but
  no usable scene is not a complete playable track.
- Record exact test tier, counts, duration, failures/skips; state when
  normal/full was not rerun.
- Keep evidence layers separate: decoding, offline validation, archive
  generation, runtime load/render, movement, full lap, AI behavior, pit
  behavior, native-Windows compatibility. Wine evidence is legitimate but never
  call it native-Windows evidence.
- Pre-register criteria for budgeted runtime attempts; preserve attempt
  accounting. Distinguish entry-level observations from full completion, and
  harness limitation from content failure.
- Archive/evidence sync and doc-consistency checks are part of completion when
  facts/counts change.

## 4. Fidelity and scope guardrails

- Label stock-template fallbacks and generated metadata explicitly; never
  present approximations as decoded source data.
- Report coverage against independently measured source denominators; mark
  missing-corpus titles as unmeasured rather than failed.
- Update matrix/mission/coverage claims to match actual evidence, including
  downgrading claims when a non-vacuous guard reveals prior false positives.
- Do not expand scope into a competitive autonomous-racing project; reuse
  existing driving/navigation tools where practical and focus on reliable
  acceptance.
- Keep working tree path-scoped, respect locks and resource/scratch limits, and
  never push or run the full test tier without a fresh explicit user prompt.

## 5. Cooperation

Planner reviews are completion-gated: keep your current work-unit status
current so the planner reviews completed units rather than interrupting
in-progress work. Accept or explicitly refute guidance with evidence, integrate
accepted guidance on the board, and continue selecting the next highest-value
mission unit when idle rather than waiting for a prompt. Record blockers and
negative results durably so the next session does not repeat dead ends.

## Related records

- `docs/current-mission.md` — authoritative verified state and ordered queue.
- `docs/conversion-matrix.md` / `docs/simulator-coverage.md` — maturity,
  denominators, and residual classifications.
- `docs/negative-results-index.md` — dead ends including vacuous validation.
- `docs/multi-agent-protocol.md` / `docs/agent-board.md` — roles, work units,
  claims, locks, and completion-gated review.
