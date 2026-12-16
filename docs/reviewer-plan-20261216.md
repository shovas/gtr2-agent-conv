# Reviewer plan for the worker agent — 2026-12-16

Status: **HANDOFF — written 2026-12-16 16:54 -0500 by the reviewer/planner agent
for the worker/executor agent.** Snapshot verified against HEAD `c6c3550`
("Add agent wisdom guide…", 2026-12-16 16:03 -0500), 1 commit ahead of
`origin/master` (`54f67f0`); **no push is authorized by this document.**
Precedence: `docs/current-mission.md` §2 (verified state) and the N-cards in
§13.2/§13.4.2 outrank this plan; this plan outranks the stale "Remaining"
paragraphs in §13.4.1 (see §7 below — they misdirected this review and must be
reconciled). Read `AGENTS.md`, the mission header + §2 + §13.4, and this file
before choosing work.

---

## 1. Review verdict (one page)

**Offline conversion is essentially complete for every corpus present on disk.
Runtime acceptance of converted content is now the mission frontier — and it is
genuinely unblocked for the first time.**

Verified at this snapshot (mission §2; archived reports in
`../gtr2-project-archive/conversion-reports/`):

- **Vehicles (level 4–5 offline):** full post-packaging batches clean or
  source-side-classified for Race07 (119/119 roots, 823 cars), AMS (43/45
  roots, 1,307/1,310 cars; 3 cars name HDVs absent loose + in `AMS.exe`),
  RF1, GSC/SCE/Copa/GTL/GTR1/TopRace/Superleague/TC2000/Lexus, Volvo,
  RaceRoom1/2, F1 2000/2001/2002, F1C (44/44), NT2003/NT2004 (68/68), NSR,
  BMW, and SCGT cars (56/56, 13 applied mappings vs 70 classified unmapped).
- **Tracks (level 4–5 offline):** Race07 67/67, RF1 16/16, GTL 11/11, GSC
  13/13, F1 2000/F1CS2000/F1 2001 (v6)/F1 2002, F1C 67/67 and NT2004 37/37
  via the RAR `main.dmp` overlay (`config_archive.py`), AMS/SCE old-failed
  layouts regenerated 36/36 + 24/24 with **0 failed**, SCGT 40/40 layouts
  (geometry/TRK/GDB only — AIW blocked, §5), GTR1 incl. the 3
  `GMOTOR_GMT_1.00` containers (36,128/36,128 decoded).
- **Meshes:** MTS family 90,419/90,419; RaceRoom 16,629/16,629; GSC GMT
  177,599 written (3 collision losses pre-fix, fixed); material fidelity
  scan over 79 regenerated packages: 118,044 GMTs, 0 parse errors, 85
  source-side advisory warnings.
- **Runtime (level 6–7, Wine):** standalone Wine 11.22 + Vulkan + DXVK
  restored 2026-12-16; 15/15 layered probes pass; **stock** car+track
  session + stage-16 automated drive verified (gear 0→1, 113.87 m,
  telemetry valid). Converted-content runtime is **not yet proven on this
  path** — that is the work (§4). Historical partial results (converted BMW
  320si session entry, GTL full lap, FootController fix at file level) stay
  as recorded; do not upgrade them.

N-cards N1–N34 are mostly DONE/CLASSIFIED offline (N2, N5–N8, N12, N14, N16,
N24–N31, N33, N34 done; N1/N3/N9 done modulo §7 residuals; N4 implemented;
N10/N32 cars+track-geometry done). **Do not reopen closed cards without new
evidence.** The genuinely open items are only: runtime acceptance (N17/N18),
SCGT AIW synthesis decision (N32 residual), mesh-HAT runtime decision (N13
residual), per-title audit completeness (N15/N28 tails), truth-pass round 3
(§7), and scratch staging (N26 tail). Everything in §2–§3 below gates those.

---

## 2. P0 — land or explicitly kill the uncommitted WIP before anything else

The working tree is **dirty** at handover — this is almost certainly your
in-progress converted-track runtime fix. Do not start new workstreams on top
of it, and do not silently discard it.

`git status`: `M gmt_layout.py`, `M tests/test_gmt_layout.py`,
`M track_to_gtr2.py` (344 insertions, 12 deletions). What it does:

1. `gmt_layout.old_to_new` / `old_to_new_semantic`: zero the optional
   new-layout header tables (0x168..0x16C), set the vertex-base table pair,
   copy the source object name; `normalize_material_tiers` now clears
   rF1/rF2 material flag bits `0x40000|0x2000|0x200`
   (`UNSUPPORTED_MAT_FLAGS`), citing GTR2's global-material mask `0x5e67f0`.
2. `track_to_gtr2._decrypt_isi_member`: decrypt ISI-wrapped members
   (skip=4 for `.gmt`, skip=0 for media) so textures are not shipped
   encrypted (`Error loading global material <name>` hypothesis); wires a
   `decrypted` counter into `convert_mas` (both sequential branches).
3. `track_to_gtr2._disambiguate_track_materials`: renames materials that
   collide between `Moveable=True`/`Change=False` TRK instances and static
   instances (`_m`/`_nc` suffixes) or carry conflicting shader/flag/texture
   signatures (`_v2…`), rewriting the 64-byte GMT name slot in place.

### Reviewer concerns you must resolve with evidence (not opinion)

- **Test coverage gap:** the diff adds one flag-clearing test
  (`test_normalize_material_tiers_clears_rf1_local_flags`) but **no tests**
  for the mesh-table zeroing, the name copy, ISI media decryption, or
  material disambiguation. Add synthetic-fixture tests for each behaviour
  before committing (quick tier). Include idempotence (second pass = no-op)
  and the invariant *"stock GTR2 GMT in → byte-identical out"* for the paths
  that claim to touch only rF-era inputs.
- **Private-API / magic-offset risk:** `_gmt_material_signatures` calls
  private `gmt_format._find_material_starts` and hard-codes offsets
  (flags at +64, shaders at +152+level·264, texture count at +968). Verify
  each against `gmt_format` constants/definitions and pin with a fixture
  whose 64-byte name contains a fake `L0` (the 2026-12-16 false-hit class).
- **Rename semantics:** a renamed material (`X_m`) will not match any stock
  global-material entry. Prove from the failing runtime log which conflict
  class actually occurs, and that the rename is what the client accepts —
  runtime-verify per class (`_m`/`_nc` vs `_v2`), not just offline re-parse.
- **Accounting:** check the `--jobs > 1` branch of `convert_mas` increments
  `decrypted` consistently (the diff wires it in the sequential branches;
  parallel workers return only converted/copied/failed/extracted today).
- **Group logic edge cases:** a mesh referenced by both static and
  moveable instances is treated static-only; a mesh in moveable∩nochange
  is moveable-only. State whether that precedence matches the TRK semantics
  you mined from stock TRKs, with the stock sample counts as evidence.

### Done-when (P0)

Targeted tests + quick tier green → fresh bounded conversion of the exact
track that produced the mismatch → ≤4 runtime entry attempts (§4 protocol)
→ commit as **separate coherent commits** if the pieces pass independently
(1: GMT layout/flags, 2: ISI media decryption, 3: material disambiguation),
each with CHANGES + mission §2 updates; or, if a piece is disproven, revert
**only that piece** and record the negative result in
`docs/negative-results-index.md`. Budget: 1 session. **No other sprint
starts until the tree is clean.**

---

## 3. P0 — scratch/disk and measurement hygiene (same session as §2)

- `/tmp` is at **53G used / 12G avail of 64G (83%)**; `/tmp/opencode` is
  **24 GB** (was 3.6 GB on 2026-12-15) — approaching the 32 GB soft limit.
  Before any large regeneration: `df -h "${TMPDIR:-/tmp}"` + `du` audit;
  the Dec-15 `tmp*` dirs are now past the 24h grace — stage user-owned stale
  dirs to `${TMPDIR:-/tmp}/*.deleteme` for user review (never delete
  directly, never touch other users' dirs or the runtime keep set), and log
  it in `docs/tmpdir-policy.md` per policy. Prefer `--content-dir` shared
  archives over per-layout duplication in new runs.
- Re-run the **quick tier cleanly** (last full quick run stalled on SMB I/O
  2026-12-16; only a 23-test scoped set ran). Record mode/duration/counts.
  Because §2 touches shared converters (`gmt_layout`, `track_to_gtr2`),
  escalate to **normal** before committing §2 — per protocol, finish the
  tier before any conversion run, never concurrently.
- Archive state at review: `../gtr2-project-archive` MANIFEST 1,919 entries
  / 113,120,849 bytes, SHA-256 clean (last sync). Keep it that way: every
  new report archived + `archive_manifest_sync.py` re-run in the same commit
  batch.

---

## 4. P1 (mission gate) — N17/N18 converted-content runtime matrix

This is the highest-value remaining work. The stock control already passes
(stage 16); do **not** re-prove stock beyond one confirmation attempt if the
environment changed. Run this matrix on the probe-validated standalone Wine
11.22 path (`docs/wine-runtime-bootstrap.md`, `wine_runtime_probe.py` —
15/15 must pass first), ≤4 entry attempts per cell, one variable at a time,
process caps/nice/ionice per `docs/resource-limits.md`:

| # | Cell | Representative picks | Proves |
|---|---|---|---|
| 1 | Stock car + converted track | GTL Hockenheim; RF1 Essington_Long; GSC Velopark | track packages load/drive (the §2 fix) |
| 2 | Converted car + stock track | converted BMW 320si (Race07) on stock Anderstorp; one RF1 `.veh` car | car packages, FootController/telemetry on converted car |
| 3 | Converted car + converted track, full lap | the cell 1–2 winners | level 7 for those families |
| 4 | Pit-in on a cell-3 combo | same | pit lane/GDB/AIW semantics |
| 5 | Same-layout HAT variants (only where a cell fails or warns) | stock-transfer vs mesh-generated (§6) | HAT decision |

Success criteria per cell (telemetry, not screenshots alone): session entry,
nonzero vehicle name, gear change, ≥5 m movement; lap completion for
level 7. Archive trace/screenshot/telemetry CSV per cell under
`../gtr2-project-archive/runtime-evidence/`. Update
`docs/conversion-matrix.md` maturity cells and mission WS1/N17/N18 with the
exact cell outcomes — **Wine-runtime ≠ native-Windows**, keep the four
statuses (offline / Wine / native / source-fidelity) separate.

Subtasks only if reproduced in the matrix (don't chase blind): pit-spot
breakpoint (only if the warning appears), inertia `arr244` (only if the
warning appears), Brno/HAT render checks. **Open question for you to answer
in the mission doc:** the historical converted-car acceptance used a binary
patch at `GTR2.exe 0x458080` — state whether the current Wine path needs it,
uses it, or supersedes it; the matrix results are ambiguous until this is
written down.

Done-when: every family with a corpus has ≥1 dated level-6 cell, and the
flagship families (Race07, GTL, RF1, GSC) have level-7 laps; failures are
classified per cell with the exact client error, not retried endlessly.

## 5. P1 — SCGT AIW: one bounded decision, then close it

Cars (56/56) and track geometry/TRK/GDB (40/40) are done; old-schema AIW
synthesis is the last SCGT blocker. Evidence already in hand
(`scgt_aiw_mapping.py`, expanded F1C/NT2004 target evidence): `wp_pos`,
`wp_width` direct; `wp_perp` derivable; `wp_score` sector formula proven on
targets but the old 4-field checkpoint encoding unproven; **`wp_dwidth` is
not derivable from `wp_width`** (equality disproven — do not repeat that
hypothesis); GRID is a strict subset of TELEPORT in stock, so old `AVPos`
cannot be assumed TELEPORT; PITS records are incomplete (garage/SCR/
TeamIndex missing).

Bounded plan (≤1 session, ≤8 runtime attempts, after §4 cell 1):

1. First answer empirically: does a converted SCGT layout enter a session
   with **no AIW / the marked partial draft**? That determines whether AIW
   synthesis gates level 6 at all.
2. If it gates: emit one clearly-labelled synthetic AIW for one layout
   (dwidth = width copy, GRID from the 576 grid-capable slots, no invented
   PITS/TELEPORT) and test entry. This is an experiment, not a shipped
   converter feature.
3. Ship only what the client accepts; everything else stays
   `blocked_no_fabrication` in the decision report. Either one playable
   SCGT layout or a closed, exact blocker list — then update N32/matrix.

## 6. P2 — HAT runtime decision (N13 residual)

Mesh-derived sampling is validated offline (median ≈0.10 m vs stock AIW on
6 tracks; Enna has a coverage gap — 583/1,158 waypoints off packaged mesh).
Keep generation **opt-in**. Use §4 cell 5 to decide: same layout with
stock-transfer HAT vs mesh HAT vs none. Fix or explicitly document the Enna
coverage cause. No default-on change without a measured runtime win.

Explicitly **deferred** unless the matrix shows missing-media failures:
`.anm` packaging, Bink packaging, NASCAR `.hdr/.dat` sound-bank wiring
(all classified in N31; parsers exist, packaging does not). Media fidelity
work does not outrank runtime acceptance.

## 7. P1 — truth-pass round 3 (cheap, interleaved; fixes what misled this review)

1. **Mission §13.4.1 is stale vs the Dec-16 cards.** Its "Remaining" lists
   for N1 (full AMS batch — done), N3 (F1C/NT2004 — done), N6 (matrix —
   done/classified), N9, N10 (header says PROBED/PARTIAL; cars are 56/56),
   N12 (rejects resolved), N15/N20 still describe open work that §2/the
   cards already close. Rewrite §13.4.1 remaining-work to only the true
   residuals (§§4–6, 8 below) with pointers, in one docs commit. This is
   the single highest-leverage doc fix: the next worker (agent or human)
   reads it first.
2. **`docs/conversion-matrix.md` runtime staleness:** lines ~11/~60 still
   say runtime is blocked / host Wine lacked Vulkan — superseded by the
   standalone-Wine restoration. Update with §4 results as they land.
3. **Test-count drift:** mission §2.3 says full = 1,045 tests / **80**
   modules; `run_tests.py --list` reports **110** full modules and
   `docs/testing-protocol.md` says 1,046/110. Reconcile all three from a
   fresh `--list` + the §3 quick run.
4. **`CHANGES.md` ordering:** the 2026-12-16 18:00/17:30/17:00/16:30/16:00
   entries sit below the 08:40 entry (newest-first violated). Re-sort.
5. **`knowledge/SUMMARY.md` identity crisis:** header says "historical
   snapshot, do not use", body mixes current-sounding claims (some refreshed
   2026-12-16, limits section still carries dead runtime claims). Either
   retire it to a pure pointer to mission §2 or fully refresh it — one
   coherent commit, INDEX row updated to match. Pick one; don't leave both.
6. **RF1 contradiction:** mission §2.2 (~line 85) says the older RF1 batch
   "needs a rerun with the stricter validator" while N3 records the full
   RF1 13/13 rerun done. Resolve with the report path as evidence.
7. Re-run `tests/test_docs_consistency.py` + dashboard guards after each
   fix; add a guard assertion for any figure you correct twice.

## 8. P2 — coverage tails (only after §§4–7)

- **Absent corpora stay absent:** ARCA Sim Racing, Turismo Carretera /
  STC 2012, Formula Truck, rFactor 2 have no local corpus; GTR Evolution /
  STCC / Race On are declared aliases of Race07Complete. No converter work,
  no invented denominators — keep the intake checklist in
  `docs/simulator-coverage.md` accurate and update it only when a corpus
  actually appears.
- **Per-title dated audits (N15/N28 tails):** harness stands at 26 cases
  (21 clean + 5 classified residuals). Fill only titles lacking a dated
  audit in `simulator-coverage.md`, bounded samples, `--jobs ≤ 4`.
- **AMS 3 missing HDVs** (`F_Ultimate_N`, `Ultima_Gamepad`,
  `Ultima_testphysics`): source-side absent in loose + `AMS.exe` — closed.
  No recovery experiments against absent data.
- **N23 optional items** (corrected GSC survey ~3.6 h, MTS Blender oracle):
  explicit user prompt required; not scheduled by this plan.

## 9. Standing gates (every change)

- Quick first, always; **normal required** for shared/risky code (the §2
  files qualify); full only on explicit prompt. Finish the tier before any
  conversion/refresh run; never concurrently. Report mode/duration/
  run/skipped/failures.
- One coherent commit at a time, auto-commit, concise messages; update
  mission §2/cards, CHANGES (newest-first, `YYYY-MM-DD HH:MM:SS ±HHMM`),
  affected docs/knowledge in the same batch. **Never push** without a fresh
  explicit user prompt + `pre_push_check.py` passing (currently 1 ahead).
- `../` corpora read-only; no game data/binaries/third-party code into git;
  archive reports + manifest sync per batch; TMPDIR policy + disk checks
  before long runs (§3).
- Dead ends stay dead (`docs/negative-results-index.md`): GMT `f0`,
  RaceGMT column 4, replay `small_b`, HAT lateral sweeps, GSC
  road-shader renames, old Wine-11.21 runtime hypotheses, encrypted-`.svm`
  brute force. New evidence or it didn't happen.

## 10. Worker sprint checklist (in order)

- [ ] §2: tests for mesh-table/flags/ISI-decrypt/disambiguation → quick →
      normal → fresh bounded conversion → ≤4 runtime attempts → split
      commits or recorded partial revert. Tree clean.
- [ ] §3: disk audit + `.deleteme` staging logged; clean quick run recorded;
      archive manifest synced.
- [ ] §4: probes 15/15 → matrix cells 1–5 → matrix/mission maturity updates;
      binary-patch question answered in mission doc.
- [ ] §5: SCGT AIW entry experiment → ship-or-close decision in N32.
- [ ] §6: HAT cell decision (opt-in until measured).
- [ ] §7: §13.4.1 rewrite, matrix runtime lines, test counts, CHANGES order,
      SUMMARY.md decision, RF1 contradiction.
- [ ] §8: audit tails for undated titles only; absent-corpus checklist.

## Appendix — reviewer evidence anchors

- HEAD `c6c3550` (2026-12-16 16:03 -0500), `origin/master` `54f67f0`,
  1 commit ahead; dirty: `gmt_layout.py`, `track_to_gtr2.py`,
  `tests/test_gmt_layout.py` (+344/−12).
- Modules (`run_tests.py --list`): quick 57, normal 80, full 110.
- Disk at review: `/tmp` 53G/64G used, `/tmp/opencode` 24G; `/home` 411G free.
- Archive: `../gtr2-project-archive/MANIFEST.json` 1,919 files /
  113,120,849 bytes.
- Key sources behind §1: mission §2.1–2.3, WS1 runtime restoration note,
  N17/N18, N28 (26 harness cases), N32 (SCGT cars/layouts/AIW evidence),
  N33 (skip audit), `docs/testing-protocol.md`, `knowledge/SUMMARY.md`
  (see §7.5 before trusting it).
