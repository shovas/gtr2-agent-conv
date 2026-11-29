# HAT track data

- Container: gzip + gMb; variants `gMb1.000f`, `gMb1.002f`, `Ver 0.08`.
- Header: layout signature + grid params + three counts at body+36/40/44
  (polygons, bisection nodes, 16-byte records).
- Node grammar from GTL.exe `0x451080`/`0x4503c0`: `[u32,u32,i8 control]`;
  -1/-2 → 1/2 leaf nodes; 0/1/2 → extra byte + two recursive children.
  129/129 decodable HATs round-trip byte-exactly; 10 StockCarExtreme LOG HATs
  use an alternate layout.
- Leaf triples index spatially adjacent `(x,z)` height samples. Non-index
  fields remain unknown (not plane coefficients).
- **Strict Delaunay rejected**: only 27–33% of seeded real leaves have an empty
  circumcircle (vs 2.5% for local-random triples) across three GTR2 HATs, so a
  Delaunay generator cannot reproduce them. The bisection-node grammar is the
  more plausible producer model. Details: `docs/open-issues-research.md`.
- **Leaf odd floats**: offsets 4/12/20 approximate the three edge-midpoint
  heights of the indexed triangle (910/1,000 within 1e-3 vs 6/1,000 control),
  consistent with midpoint bisection; not byte-exact. They are **not** record
  vertices (median nearest record 0.66 m away) and local quadratic surface fits
  do not beat the endpoint average. `generate_hat_skeleton()` now emits endpoint
  averages there. Offsets 0/8/16 remain unassigned and are often zero.
- **Generator v2 (AIW terrain):** AIW waypoints sit 3.6-6.8 m (median) from
  HAT records in `(x,z)` and their `wp_pos.y` correlates with nearest record
  height (r 0.63-0.97) up to a per-track offset. `hat_samples_from_aiw()`
  densifies waypoints 4x; `hat_adjacent_triangles()` builds locally shared
  triangles; `generate_hat_from_aiw()` fits the height offset and generates a
  validator-clean HAT whose median perimeter (7.8 m), tree depth (13) and
  shared-edge fraction (0.72-0.74) are close to real HATs. It samples only the
  racing line and lacks the long-triangle tail (p90 ~11-13 m vs ~36-44 m real)
  — structurally valid, not semantically equivalent.
- API: `parse_hat_node_stream`, `serialize_hat_node_stream`,
  `hat_leaf_record_indices`, `hat_transfer_heights`, `generate_hat_skeleton`,
  `hat_samples_from_aiw`, `hat_adjacent_triangles`, `generate_hat_from_aiw`,
  `hat_triangle_stats`, `nearest_sample_triangles`, `validate_hat`. CLI:
  `media_tool.py hat-generate-from-aiw TEMPLATE.hat TRACK.AIW OUT.hat`.

Sources: `media_tool.py`, `docs/format-findings.md`, `docs/open-issues-research.md`.
