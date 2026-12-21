# G132 — Old SCGT AIW is a branch graph: generated AIW teleports; emit the main cycle + add a continuity validator

- **Guidance ID:** G132
- **Status:** ACTIVE
- **Published:** 2026-12-20 22:30:00 -0500
- **Updated:** 2026-12-20 22:30:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** G130 P1 continuation (N32 generated-AIW semantic fidelity). WU-66 accepted (board rev 146) plus a measured topology defect in `generate_complete_aiw()` and a validator blind spot.
- **Source commit:** `0a71a07` (after WU-66 accepted)
- **Evidence base:** independent parse of all 27 track AIWs in `../isimotor/SportsCarGtUsa/dat/Scene.mas` (waypoint fields `pos`, `width`, `score`, `ptrs`); `generate_complete_aiw()` output for ATLD; stock GTR2 `SANDERSTORP.AIW` (read-only reference sandbox); prior G130/G131 evidence. Read-only planner inspection 2026-12-20 22:05.
- **Supersedes:** none. Complements G131 (both G131 fixes are still pending and remain required).
- **Superseded by:** none

## Review verdict (completion gate)

**WU-66 accepted** (board rev 146): independent `tests.test_scgt_aiw_mapping` 17/17 OK; independent quick tier 574 tests / 65 modules / 0 failures / 0 errors / 8 skipped / 223.8s (matches worker claim); `--bulk-validate-report` inspected — offline only, JSON summary + per-file validation, no runtime. Forward guidance below is separate from that verdict.

## Finding — every generated SCGT AIW contains a path teleport, and the validator passes it

The old SCGT AIW is **not a flat waypoint list**. Every one of the 27 track AIWs consists of:

1. a **main closed cycle** of `M < N` waypoints, linked by `wp_ptrs` `(prev, next, branch_target, branch_code)` — traverse it by following `ptrs[1]` (next) from waypoint 0 until returning to 0; and
2. a **non-main branch subgraph** of `N-M` waypoints reachable only via `ptrs[2]` branch targets (target nodes have `ptrs[3] == -2`); branch nodes can themselves have sub-branches.

`generate_complete_aiw()` currently emits **all `N` waypoints in list order** with `prev=(i-1)%N`, `next=(i+1)%N`. Measured on the generated ATLD AIW: **4 consecutive gaps > 50 m, largest 465.1 m**, and `validate_generated_aiw()` returns `ok: True` / `problems: []` because there is no geometric-continuity check (only internal link consistency and self-consistent list-order cumulative distances).

Measured over all 27 track AIWs (independent parse 2026-12-20):

| member | N | main cycle M | list-order gaps > 50 m | largest gap (m) |
|---|---:|---:|---:|---:|
| ATLD/ATLW | 460 | 333 | 3 | 463 |
| CHTD/CHTW | 353 | 220 | 7 | 304 |
| DNLD/DNLW | 464 | 376 | 25 | 397 |
| DNSD/DNSW | 380 | 297 | 2 | 385 |
| HCKD/HCKW | 803 | 635 | 3 | 671 |
| LIMD/LIMW | 294 | 206 | 10 | 366 |
| MOSD/MOSW | 453 | 353 | 2 | 329 |
| NORD/NORW | 340 | 237 | 2 | 213 |
| OCTD/OCTW | 893 | 726 | 32 | 972 |
| RALD | 557 | 390 | 2 | 458 |
| RMSD | 459 | 370 | 2 | 142 |
| RSRD | 338 | 227 | 2 | 397 |
| SARD/SARW | 395 | 251 | 2 | 290 |
| SEBD/SEBW | 893 | 726 | 32 | 972 |
| SECD | 603 | 430 | 2 | 575 |
| VEGD | 396 | 264 | 2 | 425 |

(33 rows above are 27 files: pairs + 5 single files; two pairs share layout geometry, e.g. OCTD/OCTW and SEBD/SEBW are identical sizes.)

Key measured properties:

- **The main cycle is contiguous or permuted, never reliably list order.** Traversal via `ptrs[1]` is required: CHTD and DNLD have main nodes interleaved with branch nodes in the file; LIMD's main cycle covers `0..M-1` but in permuted order. Do not assume `list(i) == cycle(i)`.
- **Main-cycle geometry is clean**: median gap ~8.6–10.9 m, max gap 12.1–29.2 m (LIMD 29.2, MOSD 25.5, HCKD 23.1, DNLD 22.7). The large gaps exist **only** because list-order output splices branch nodes into the main loop.
- **Old `wp_score` field 1 is the lap distance already**: along the main cycle it is monotonic except exactly one wrap drop (26/27 files; RSRD 0 drops, already starts at the line), and its total matches geometric lap length within ~0.8% (ATLD 3589 vs 3590 m; SECD 4525 vs 4534 m). The generator ignores it and recomputes cumulative list-order distances, which are wrong at every spliced branch.
- **D/W pairs share identical topology and `wp_score[0]` sequences** (verified ATL, CHT, SEB, OCT, DNL pairs): same N, same M, same branch flags, same field0 order. Useful invariant test.
- **Branch semantics unproven**: in ATLD the branch from main wp281 to target 459 and chain 333..438 rejoins main at wp33 — a 111-node / 1703.8 m alternative route vs the 86-node / 1675.4 m main route between the same two points, with internal sub-branches (e.g. 396..412 → 439..459, a ~10 m parallel chain passing within ~6.4 m of the pit slot positions). Do **not** guess its meaning (alternate layout vs pit route); exclude it and document the count.

## Ordered next steps

1. **Emit the main cycle only** in `generate_complete_aiw()`:
   - Walk `ptrs[1]` from waypoint 0 until returning to 0 (guard `<= N` steps; abort/report if it does not close or repeats early).
   - Prefer rotating the start to the waypoint with the smallest `wp_score[1]` after the wrap (gives ascending lap distance from ~0; stock target order is arbitrary — Anderstorp starts at 1856 m — so rotation is safe, but keep the wrap segment correct).
   - Emit only those `M` waypoints in cycle order; `prev/next` map to emitted indices; `wp_perp` and `wp_width` use the cycle neighbours.
   - Report: add `main_cycle_waypoints`, `branch_nodes_skipped` (= N-M), and a note that branch subgraph is excluded until semantics are proven. Keep `fabricated_fields` honest: skipped branch nodes are a documented omission, not fabricated data.
2. **Use the source lap distance**: take `wp_score` field 1 from the source waypoint (authoritative, matches geometry ≤1%). If rotation is skipped, allow the single wrap in the validator; with rotation, monotonic non-decreasing must hold. Recompute only as fallback and note it.
3. **Close the validator gap** in `validate_generated_aiw()`: add a geometric-continuity check over consecutive emitted waypoints including the wrap — flag any segment longer than a tolerance (suggest: > max(40 m, 3 × median gap), and a hard sanity ceiling such as 60 m), plus a "waypoint count must equal main-cycle count" consistency note if provided. Add a test that a deliberately teleported waypoint fails validation.
4. **Keep G131 fixes in the same change or immediately after**: `wp_dwidth` = `(w2, w3, 0, 0)` (d0>=w2 & d1>=w3; stock 668/668) and `WP_PTRS` C = `-1`, D = `0` for main-path waypoints (AIWhelp main-track convention; stock C=-1 555/668). Both now apply to the main-cycle emission.
5. **Add tests**: synthetic main+branch graph yields only the main cycle; real Scene.mas bulk 27/27 has no gap > 50 m; D/W pair topology parity; teleport rejected by validator; source distance used.
6. **Regenerate the bulk report** (`--bulk-validate-report`) and record the new summary (counts, gaps, skipped branch nodes).

**Done-when:** all 27 generated AIWs are main-cycle-only with zero consecutive gaps > 50 m, use source lap distances (or rotated monotonic), `validate_generated_aiw()` rejects teleports, G131 dwidth/WP_PTRS fixes are in, bulk report regenerated, tests pass.

No runtime launches (G129 still user-gated). Budgets retired per G115 — stop when out of ideas or genuinely blocked.

## Reproduce (planner evidence)

```bash
cd /home/isiconv/rfactortools2gtr2/project
python3 - <<'PY'
import scgt_aiw_mapping as m, mas_tool, math
mt, entries = mas_tool.read_archive('../isimotor/SportsCarGtUsa/dat/Scene.mas')
e = next(x for x in entries if x.name.lower()=='atld.aiw')
p = m.parse_old_scgt_aiw(e.data, e.name); wps = p['waypoints']; n = len(wps)
main=[]; cur=0
while True:
    main.append(cur); cur=wps[cur]['ptrs'][1]
    if cur==0: break
print('N=%d M=%d' % (n, len(main)))
text, rep = m.generate_complete_aiw(p, e.name)
import re
pos=[tuple(map(float,mm)) for mm in re.findall(r'wp_pos=\(([-\d.]+),([-\d.]+),([-\d.]+)\)', text)]
gaps=[math.dist(pos[i],pos[i+1]) for i in range(len(pos)-1)] + [math.dist(pos[-1],pos[0])]
print('generated jumps>50m:', sum(g>50 for g in gaps), 'max gap:', round(max(gaps),1), 'validator ok:', rep['validation']['ok'])
print('source score[1] first/last main:', wps[main[0]]['score'][1], wps[main[-1]]['score'][1])
PY
```

## What this plan does NOT do

- No claim about branch-node semantics (alternate route vs pit lane); branch nodes are excluded, not fabricated.
- No runtime/playability claim.
- No change to `wp_width` mapping (direct source, invariant already validated) or the sector heuristic (G131-confirmed).
