# GMT vertex f0

- Per-mesh marker on vertex 0; 71,547 GTR2/GTL meshes verified; nonzero only there.
- Packed u16 halves near-equal; byte pair 1–4 below the previous mesh's vertex
  count mod 256 (84.6% train / 82.6% holdout); dominant pairs `(2,1)`, `(1,4)`.
- `(1,4)` is 5–6× more common without stream3, but stream3 is not a
  deterministic selector.
- Cross-game preservation for mesh index ≥1; mesh 0 is game-specific.
- Exact encoding unresolved; generic hashes, cumulative offsets and index-count
  signals rejected.

Sources: `gmt_format.py`, `docs/format-findings.md`, `docs/negative-results-index.md`.
