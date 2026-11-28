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
- API: `parse_hat_node_stream`, `serialize_hat_node_stream`,
  `hat_leaf_record_indices`, `hat_transfer_heights`, `generate_hat_skeleton`,
  `nearest_sample_triangles`, `validate_hat`.

Sources: `media_tool.py`, `docs/format-findings.md`, `docs/open-issues-research.md`.
