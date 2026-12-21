# G131 — AIW field semantics recovered from AIWhelp.txt; two generated-AIW defects to fix

- **Guidance ID:** G131
- **Status:** ACTIVE
- **Published:** 2026-12-20 21:30:00 -0500
- **Updated:** 2026-12-20 21:30:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** G130 P1 continuation (N32 generated-AIW semantic fidelity). Review verdicts for the WU-52..WU-65 batch (all accepted, board rev 141) plus primary-source field semantics and two concrete defects in `generate_complete_aiw()`.
- **Source commit:** `7aa20dd` (after WU-52..WU-65 accepted)
- **Evidence base:** `../isimotor/guitarmaen-aiw-cam-editor-gtr2-qt/original-guitarmaen-aiw-cam-editor-main/AIWhelp.txt` (original Guitarmaen AIW/CAM editor help — field-by-field semantics); stock GTR2 `SANDERSTORP.AIW` in the read-only reference sandbox; `scgt_aiw_expanded_target_evidence_20261216.json`; WU-65 sector evidence; independent quick tier 573/65/0/0/8 208.3s. Read-only planner inspection 2026-12-20 21:15.
- **Supersedes:** G130 P1.3's "`aiwwriter.cpp` to understand the writer's convention" lead — the writer only round-trips `WP_DWIDTH` verbatim (aiwwriter.cpp:198); **the help text is the semantic source**, not the writer.
- **Superseded by:** none

## Review verdicts (completion gate)

WU-52 through WU-65 (14 units, G130 execution batch) are **accepted** (board rev 141) after independent verification: quick tier 573 tests / 65 modules / 0 failures / 0 errors / 8 skipped / 208.3s (matches worker claim), targeted 40/40 across `test_scgt_aiw_mapping`, `test_runtime_preflight`, `test_scgt_track_to_gtr2`, `test_docs_consistency`, plus evidence spot-checks (bulk report archive path, `runtime_harness.py` read-only source, sector triple-check). Forward guidance below is separate from those verdicts.

## Finding 1 — `AIWhelp.txt` documents every remaining fabricated field

Path: `../isimotor/guitarmaen-aiw-cam-editor-gtr2-qt/original-guitarmaen-aiw-cam-editor-main/AIWhelp.txt`

| Field | Documented semantics | Generated value today | Verdict |
|---|---|---|---|
| `wp_dwidth=(d0,d1,d2,d3)` | d0/d1 = distance car may go left/right of AIW line **before trackside collision detection activates**; d2/d3 = adjustments to left/right edge-of-track positions for **cut-track detection** (0,0 = cut threshold == track edge) | `(w0, w1, 0, 0)` | **DEFECT — see Finding 2** |
| `WP_PTRS=(A,B,C,D)` | Main-track waypoint: A=prev, B=next, **C=-1**, D=0. C is a branch target only at transitions (grid/pit/box) | `(prev, next, next, 0)` | **DEFECT — see Finding 3** |
| `wp_score=(sector, dist)` | Sector of waypoint + distance from start of lap; `sector_1_length`/`sector_2_length` = "length from the start to the end of the first and second sector" | distance heuristic vs s1/s2 | **CONFIRMED correct (WU-65)** |
| `wp_event=(a,b,c)` | a = per-waypoint speed adjust (1.000 = none); b,c = special events — only used form is `1,18` = slow-to-pit-lane speed, placed just before the `xpitin` instance | `(1.000,0,0)` | correct for main path; if pit-entry waypoints are ever emitted, the waypoint before pit entry must be `(1.000,1,18)` |
| `wp_branchID` | 0=main, 1=pit, 2-105=grid spot, 106+=pit box (one per team) | `0` all | correct for main-path-only AIW |
| `wp_bitfields` | 0 = regular AI-line waypoint, 1 = grid spot or pit box waypoint | `0` | correct for main-path-only AIW |
| `wp_path=(dry,wet)` | Distance along `wp_perp` to the dry line and the wet line (dry line ≈ AIW line by construction) | `(0,0)` | correct default, now semantically documented |
| `wp_galpha` | Darkness of groove marks (cosmetic) | `0` | safe |
| `wp_groove_lat` | Lateral distance of groove marks from the AI line | `0` | safe |

## Finding 2 — `wp_dwidth` violates a target invariant stock GTR2 satisfies 668/668

Planner measurement on stock GTR2 `Anderstorp/SANDERSTORP.AIW` (668 waypoints): `d0>=w2 and d1>=w3` holds **668/668**; `d2=d3=0` throughout; both-equal at the boundary occurs 125/668. This matches the F1C/NT2004 evidence (`d0>=w2` and `d1>=w3` at 72,723/72,723).

The generator currently emits `dwidth = (abs(w0), abs(w1), 0, 0)` (`scgt_aiw_mapping.py:644`) — the **racing-surface** edges. Since `w2>=w0` and `w3>=w1` (far-edge >= road-edge, invariant already validated 13,809/13,809), the emitted `d1=w1 < w3` typical, i.e. **collision detection would activate inside the course boundary**, the opposite of every stock/target AIW.

**Fix:** `d0 = w2`, `d1 = w3`, `d2 = d3 = 0` — the conservative minimum satisfying the invariant (equality occurs in stock at 125/668, so it is a real stock configuration), meaning trackside collision detection activates exactly when the car crosses the course edge, and cut-track threshold equals the track edge (AIWhelp default). Update the fabricated-field report note accordingly.

**Reproduce:**
```bash
python3 - <<'PY'
import re
t=open('/tmp/opencode/gtr2_standalone_sandbox/GameData/Locations/Anderstorp/SANDERSTORP.AIW',encoding='latin-1').read()
dw=re.findall(r'wp_dwidth=\(([-\d.]+),([-\d.]+),',t); wd=re.findall(r'wp_width=\(([-\d.]+),([-\d.]+),([-\d.]+),([-\d.]+)\)',t)
print(sum(1 for d,w in zip(dw,wd) if float(d[0])>=float(w[2]) and float(d[1])>=float(w[3])), '/', len(dw))
PY
```

## Finding 3 — `WP_PTRS` C field must be `-1` on the main path

The generator emits `WP_PTRS=({prev_i},{next_i},{next_i},0)` (`scgt_aiw_mapping.py:669`), i.e. C = next. AIWhelp.txt: main-track waypoint C = **-1**; C is only a branch target at grid/pit/box transitions. Planner measurement on stock `SANDERSTORP.AIW`: C=-1 at **555/668**; every non-`-1` C is a distinct branch-transition index (grid/pit/box), never a plain next.

G130's guess "WP_PTRS[2]=next is likely correct" is **refuted** by primary documentation plus stock measurement.

**Fix:** emit `WP_PTRS=(prev,next,-1,0)` for main-path waypoints. Extend `validate_generated_aiw()` with a check: C==-1 whenever `wp_branchID==0` and `wp_bitfields==0` (and D==0 on the main loop).

## Confirmed-correct (no action)

- **Sector heuristic (WU-65)**: now triple-verified — AIWhelp sector_1/2 definition, F1C 72,605/72,656 + NT2004 23,440/23,548, and planner's independent stock GTR2 check: sector-from-lengths matches **667/668** on `SANDERSTORP.AIW` (single boundary waypoint). Keep as is.
- `wp_event=(1.000,0,0)`, `wp_branchID=0`, `wp_bitfields=0`, `wp_path=(0,0)`, `wp_galpha=0`, `wp_groove_lat=0`: all valid main-path defaults per AIWhelp; stock Anderstorp uses exactly two `wp_event` forms (`1.000,0,0` and `1.000,1,18`).

## Ordered next steps (G130 P1 completion)

1. **Fix `wp_dwidth`** (Finding 2): `d0=w2, d1=w3, d2=d3=0`; add validator check `d0>=w2 and d1>=w3`; update fabricated-field note; regenerate bulk report (27/27 must stay ok, invariant now checked).
2. **Fix `WP_PTRS` C field** (Finding 3): `-1` on main path; extend validator; regenerate bulk report.
3. **Document semantics in the report**: replace "unknown/placeholder" wording for `wp_path`, `wp_galpha`, `wp_groove_lat`, `wp_event` with the AIWhelp meanings above (values stay, labels become "documented default").
4. **Cite AIWhelp.txt** in `docs/format-findings.md` (AIW field semantics section) and `knowledge/topics/` as the primary source — this file answers recurring AIW-semantics questions.
5. PITS/grid emission and pit-entry `wp_event=(1.000,1,18)` remain future work (only if SCGT pit-lane waypoints are synthesized; not required for main-path validation).

**Done-when:** both defects fixed with tests; validator enforces both invariants; bulk 27/27 report regenerated; fabricated-field report carries AIWhelp-derived semantics; `format-findings.md` cites the source.

**Budget:** retired per G115 — stop when out of ideas or genuinely blocked. No runtime launches (G129 still user-gated).

## What this plan does NOT do

- No runtime/semantic playability claim (structural + evidence-backed semantics only).
- No pit-lane/grid waypoint synthesis in this pass.
- No changes to accepted WU-52..WU-65 behavior beyond the two defect fixes.
