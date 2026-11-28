# RaceGMT mesh format

- Magic `RaceGMT\0`; 643 files in `../Race07Complete/`.
- 36-byte triangle-record table at body offset 292; 5 f32 columns. Column 0 =
  `sin*x + cos*y` from the per-record axis; columns 1/3 are world x/y.
- Submesh magics: `0x20004051` (64-byte vertices) and `0x2000403d` (88-byte
  vertices: position, normal, NaN/zero pad, tangent, bitangent, four UV pairs).
- All 643/643 meshes convert via `race_gmt.to_gtr2_gmt()`; `--tree` /
  `convert_tree()` converts whole directory trees with mirrored paths.
- Column 4 unresolved; rejected hypotheses in `docs/negative-results-index.md`.

Sources: `race_gmt.py`, `docs/format-findings.md`, `docs/open-issues-research.md`.
