# Planner guidance handoff index

Canonical Planner → Worker prompt handoff. Binding rules live in
[`docs/multi-agent-protocol.md`](../multi-agent-protocol.md) §§3.2–3.3. This
index is the single discovery entry; the board header links here, and the
Worker reads this file at the start of every work turn or work-unit boundary.

## Workflow (complete before advertised)

1. **Author complete:** write the full standalone Worker-facing prompt with
   the required metadata (below) and evidence references. Not referenced in
   this index/board while incomplete or uncommitted.
2. **Publish file:** verify truthfulness/links/PII scan, commit the complete
   file path-scoped (`[planner] Publish guidance GNNN: ...`).
3. **Advertise:** update this README table (add `ACTIVE`, mark older guidance
   `SUPERSEDED` + `Superseded by`), update the board header/Planner pointer,
   and commit (`[planner] Advertise guidance GNNN: ...`).
4. **Worker integration:** at every work turn/work-unit boundary, read this
   index and any applicable `ACTIVE` file. Record `Guidance GNNN: ACK` (or
   `DEVIATION: <reason/evidence>`) in the Worker's own board section/work-unit
   evidence; apply with independent judgment; record `Guidance GNNN: APPLIED`
   with evidence when done. No ack-only/empty commits; no per-tick duplicate
   acknowledgements or prompts.
5. **Lifecycle:** Planner reviews acks/deviations/evidence on the next
   meaningful cycle and updates guidance metadata/index status:
   - `ACTIVE` — current applicable Worker prompt; Worker should read it.
   - `CONSUMED` — verified applied; remains available for history.
   - `SUPERSEDED` — replaced by a newer guidance file (record `Superseded by`).
   - `WITHDRAWN` — obsolete/incorrect; do not apply.
   Historical files are never deleted or rewritten away. Workers never edit
   files under `docs/planner-guidance/`; Worker ack/deviation lives in the
   Worker's board section/work-unit fields.

At most one `ACTIVE` guidance file covers the same current mission focus unless
scopes are explicitly disjoint. Routine ticks with no new committed evidence
or already-current active guidance publish nothing and make no commit.

## Required metadata in each guidance file

Write these fields at the top before the body:

- **Guidance ID:** `GNNN` (globally increasing, never reused)
- **Status:** `ACTIVE` | `CONSUMED` | `SUPERSEDED` | `WITHDRAWN`
- **Published:** `YYYY-MM-DD HH:MM:SS ±HHMM`
- **Updated:** timestamp (or same as Published initially)
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** mission workstream/work-unit/phase applicability
- **Source commit:** exact repo HEAD/range/date analyzed
- **Evidence base:** reports/commits/logs/docs/source paths (with what was
  verified vs inferred)
- **Supersedes:** `none` or prior guidance ID/legacy file
- **Superseded by:** `none` or newer guidance ID

Filename convention: `G<NNN>-<YYYYMMDD>-<slug>.md` in this directory.

## Guidance index

| ID | Status | Published | Scope | Source commit | Supersedes | File |
|---|---|---|---|---|---|---|
| G088 | **ACTIVE** | 2026-12-17 23:43:28 -0500 | N41/PLAY-1 playability proof: forensic audit, stock full-lap control under standalone Wine, AI-control test, converted-content isolation, source-fidelity acceptance matrix; defer remaining routine Formula Truck offline batches behind runtime baseline | `5ebae3a` | legacy `docs/worker-guidance-20261217.md`; forward task ordering in Planner review #87 | [G088-20261217-playability-runtime-acceptance.md](G088-20261217-playability-runtime-acceptance.md) |

## Legacy guidance

- [`docs/worker-guidance-20261217.md`](../worker-guidance-20261217.md) —
  broad 2026-12-17 priorities note; **SUPERSEDED by G088** (retained as
  historical reference only). Current Worker-facing guidance is **G088** above.
