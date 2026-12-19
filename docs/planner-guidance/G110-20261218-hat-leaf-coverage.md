# G110 — Can we reduce long, thin HAT triangles without losing road coverage?

- **Guidance ID:** G110
- **Status:** CONSUMED
- **Published:** 2026-12-18 16:53:30 -0500
- **Updated:** 2026-12-19 12:43:26 -0500
- **Author:** Planner
- **Scope:** N13 offline track generation, shared AIW and experimental mesh triangulation. One bounded Worker unit.
- **Source commit:** 3782f31 (2026-12-18), including 79922c6 and a6723a3
- **Evidence base:** [Mission §13.4.1 N13](../current-mission.md), [HAT findings](../../knowledge/topics/hat.md), [negative results G104–105](../negative-results-index.md), media_tool.py, hat_safety.py, G105 archive and synthetic probe below.
- **Supersedes:** none
- **Superseded by:** none

## Why this work now

Aim for tracks that cars can drive across reliably. The mission's N16 inventory separates 84 regeneration layouts from 24 same-layout transfers and 593 source omissions. Treat 84 as a candidate pool. Count actual callers and eligible layouts before projecting any gain. Check [the matrix](../conversion-matrix.md) for the simulator and content category of each example.

| Recent progress | Consequence for the next decision |
|---|---|
| 79922c6 improved Donington's worst mesh versus AIW height error from 2.730 to 0.133 m. a6723a3 extended validation to six stock layouts and ordered archives. | Freeze extraction. A tolerance that helped Monza hurt Spa and Imola. Heights at sample points do not establish coverage between them. |
| fc62fc2 and 7557c57 hardened offline Wine setup and mutable sandbox paths. | Preserve the [quickstart](../gtr2-wine-runtime-quickstart.md) for a separately authorized acceptance run. G101 exhausted FT-R2 and G102 isolated a post-load fault. There is no evidence here tying that fault to HAT geometry. |
| c098f09 and 3782f31 measured test costs and removed repeated scans. | Use the faster feedback to test converter behavior. Discovery counts are distinct from execution results. |

## A reproducible lead

Read [media_tool.py](../../media_tool.py) at both callers of hat_adjacent_triangles. Each anchor picks k neighbours within radius R. The third edge is at most 2R by the triangle inequality, so the default edge_ratio=2 comparison cannot meaningfully reject a candidate. A different anchor can also reintroduce the same sorted triple. Reproduce from the repository root:

```python
from media_tool import hat_adjacent_triangles
points = [(0, 0, 0), (100, 0, 0), (-100, 0, 1)]
for ratio in (2.0, 1.5):
    print(hat_adjacent_triangles(points, edge_ratio=ratio))
```

Both returned [(0, 1, 2)] at 3782f31. Span is about 200 m and minimum altitude about 0.5 m. This meets the [needle heuristic](../../hat_safety.py), even though projected area is positive. This demonstrates a limitation of the check. It does not establish the cause of the real tail or a client failure. The cap also selects by record index within anchor buckets, which may favour poor shapes when better alternatives exist.

## Run the following experiment

1. Read the [protocol](../multi-agent-protocol.md), [index](README.md), board and current mission. Record ACK, file claims and locks. Consult [testing](../testing-protocol.md), [limits](../resource-limits.md), WISDOM.md and the original rfactortools sources under ../isimotor before changing conversion. Inspect local ac2gtr2 notes via [the topic](../../knowledge/topics/ac2gtr2.md) for prior safety observations. Keep reference trees read-only. Use git grep to trace callers, including whether converted packages actually use this path.
2. Reuse ../gtr2-project-archive/conversion-reports/tracks/hat_mesh_{triangulation_safety_20261217,crosslayout_validation_20261218}.json and [existing fixtures](../../tests/test_hat_safety.py). Reproduce Anderstorp with the recorded TRK, AIW, stock template, ordered archives and filter parameters. Freeze sample order, 4,000 sample limit, 20,000 polygon cap and zero clustering. G105 reported 3,906 hits, 389 needle leaves, 202.73 m max edge and zero degenerates. Explain mismatches before tuning. Hold out Donington. Include generate_hat_from_aiw as a separate control and one eligible non-stock source layout with verified pairing from N16 before generalizing.
3. Measure **serialized leaves** through parse_hat_node_stream and hat_leaf_record_indices. Compare unique candidates before cap, after cap and after serialization. Record needle counts and fractions, edges over 150 m, p90/max span, repeated/degenerate indices, unused samples and shared-edge fraction via hat_triangle_stats. For each valid AIW centre point, check XZ containment in decoded triangles with a spatial grid and barycentric test. Report covered/total, lost and newly covered waypoint IDs, longest contiguous missed run and ambiguous stacked hits. Use identical queries and epsilon on both sides. Check a synthetic gap and an overpass so a triangle spanning empty space cannot earn a fidelity claim. Keep projected coverage separate from vertical accuracy and the known stock-template discrepancy.
4. Compare the unchanged baseline with **one** deterministic variant. Rank alternatives within the existing anchor quota by needle flag, then shorter span, then stable indices. Apply the same ranking to refill slots. Compute shape once per unique triple independent of anchor. Keep the old path selectable and defaults unchanged. If all nearby candidates are thin, record that shortage. Do not force a cutoff that leaves holes. Check empty/collinear input and caps smaller than the bucket count. Avoid a new geometry dependency or a parameter sweep.
5. Stop after the two stock controls and one transfer check. Advance an opt-in change only with fewer needles on the affected control, no increased needle fraction or max span on the holdout, no newly missed road points, no new false bridges on fixtures, no adjacency regression, valid deterministic output twice and clean default safety checks. Report actual counts even for a failed comparison. If ranking fails, retain a useful regression fixture or diagnostic and identify whether sampling, candidate scarcity or serialization dominates. If no converted caller benefits, pivot to tracing one N16 regeneration decision through packaging and validation before further geometry work.

## Verification and handoff

Run quick first under TEST lock, then focused HAT checks and normal for shared changes. Reconcile added cases with python3 run_tests.py --count and both current count tables. Finish tests before generation under CONVERSION lock. Check ulimit -a and df -h first, use nice/ionice, one layout at a time, secure temporary paths and small reports only. Respect existing scratch staging and [TMPDIR policy](../tmpdir-policy.md). No full tier, runtime launch, budget change, push or default promotion.

Archive a compact JSON with commit, commands, input hashes, pairing evidence, settings, elapsed time, before/after rows and residuals. Sync the archive inventory if changed. Update mission N13, HAT topic and negative results as applicable. Report tier durations, skips, failures and untested scope. Commit verified paths, release locks and record APPLIED or evidence-backed DEVIATION on the board. Keep offline geometry, Wine loading, driving and fidelity as separate outcomes.
