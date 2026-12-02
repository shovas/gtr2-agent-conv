# GMT vertex f0

- Per-mesh marker on vertex 0; 71,547 GTR2/GTL meshes verified; nonzero only there.
- Packed u16 halves near-equal; byte pair 1–4 below the previous mesh's vertex
  count mod 256 (84.6% train / 82.6% holdout); dominant pairs `(2,1)`, `(1,4)`.
- `(1,4)` is 5–6× more common without stream3, but stream3 is not a
  deterministic selector.
- Cross-game preservation for mesh index ≥1; mesh 0 is game-specific.
- Exact encoding unresolved; generic hashes, cumulative offsets and index-count
  signals rejected. In the 2026-12-02 no-wrap slice (previous `vertex_count <
  256`, 20,726 markers) the 1..4 offset rate rises to 89.7% and the offset pair
  varies with `prev_vertex_count mod 16` (`(1,4)` 37.4% at 0 mod 16 vs 1.7-11%
  in most other classes), hinting at vertex-buffer alignment; no exact rule.

Sources: `gmt_format.py`, `docs/format-findings.md`, `docs/negative-results-index.md`.
