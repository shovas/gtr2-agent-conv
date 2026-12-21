# HAT track data

- Container: gzip + gMb; variants `gMb1.000f`, `gMb1.002f`, `Ver 0.08`.
- Safety metrics (2026-12-15): `hat_safety.leaf_triangle_metrics()` reports
  per-leaf degenerate/repeated/non-finite/needle/long-edge counts and edge/area
  percentiles; `hat_safety.hat_safety_problems()` enforces hard degeneracy plus
  optional strict `max_edge`/`max_needle_fraction` thresholds (`NEEDLE_SPAN_M=50`,
  `NEEDLE_WIDTH_M=10` from ac2gtr2 notes). Stock GTR2 HATs pass default checks
  while retaining a small long/needle tail; tests in `tests/test_hat_safety.py`.
  Mesh-derived off-line terrain sampling remains open (N13).
- Header: layout signature + grid params + three counts at body+36/40/44
  (polygons, bisection nodes, 16-byte records).
- Node grammar from GTL.exe `0x451080`/`0x4503c0`: `[u32,u32,i8 control]`;
  -1/-2 → 1/2 leaf nodes; 0/1/2 → extra byte + two recursive children.
  129/129 decodable HATs round-trip byte-exactly; 10 StockCarExtreme LOG HATs
  use an alternate layout. Full 34-file GTR2Stock branch-byte scan (2026-12-01,
  1,093,014 branch nodes): 14 distinct extra-byte values; control 0 has 8 values
  (low/high nibbles 0-7, hi+lo==7), control 1 has 6 (low 1-6, high 9-14,
  hi+lo==15), control 2 has 0 occurrences. Left/right subtree leaf counts,
  depths and balance ratios are similar across values; branch first/second u32
  means/ranges, child record-coordinate extents, and child-bounds separation
  axes show no simple axis/side mapping. Record-index ordering shows an observed
  correlation for control 1 (left-mean<right-mean fraction rises 0.372->0.703 as
  extra increases 150->225; normalized lnorm/rnorm shift smoothly, bnorm ~0.505);
  control 0 is right-biased (0.112-0.254). First/second u32 are not record-index
  split thresholds (|r|<=0.05 with lnorm/rnorm; in-range 0.002-0.004%).
   A 2026-12-02 gap-midpoint probe found 0.500 medians in all 14
   (control, extra) groups, while subtree leaf-count medians (~5) and depths
   show no discriminator: the extra byte is not a direct gap/partition
   fraction. Semantics remain unassigned.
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
  triangles; `generate_hat_from_aiw()` fits the height relation and generates a
  validator-clean HAT whose median perimeter (7.8 m), tree depth (13) and
  shared-edge fraction (0.72-0.74) are close to real HATs. It samples only the
  racing line and lacks the long-triangle tail (p90 ~11-13 m vs ~36-44 m real)
  — structurally valid, not semantically equivalent.
- **Height alignment is scale+offset, not a constant:** across 25 same-layout
  Race07 AIWs, least-squares `hat_height = slope * wp_y + intercept` lowered the
  median nearest-record error to 0.01-1.46 m from 0.70-11.99 m. Slopes are
  track-specific (-0.239 to 0.592; Monza 0.016, Oschersleben -0.015,
  Anderstorp 0.592). Uniform AIW shifts remain invariant. Verified Brno 2007:
  0.286 m.
- **Converter sweep (2026-11-30):** all 87 Race07 AIWs with a source HAT were
  inspected; 25 had same-signature GTR2 references and all 25 generated
  `validate_hat()`-clean payloads (20,000 leaves, 2,697-5,705 records, output
  residual 0.000-0.823 m median / <=1.91 m p90). The other 62 were skipped with
  a recorded reason. Offline structural validation only.
- **Race07 converter wiring (opt-in):** `race07_to_gtr2.py --generate-hat`
  matches each converted AIW's same-stem source `.hat` to a same-signature
  GTR2 reference, generates, validates, and writes
  `HAT_Dedicated/<TRK stem>.hat` (34/34 stock TRK/HAT stem pairs). Layouts
  without a same-signature GTR2 reference are skipped with a reason. Not
  in-game accepted.
- **Leaf tail selector:** the 16-bit tail word at leaf offset 32 indexes the
  global `0xb47ee8` vector via `0x5211c0` in GTL.exe (selected pointer at
  runtime +0x54). Full 34-file GTR2Stock scan (2026-12-01, 1,830,182 leaves):
  10 distinct values — 7 (47.00%), 0 (19.02%), 10 (15.40%), 8 (10.18%),
  1 (6.82%), 2 (0.57%), 3 (0.34%), 5 (0.32%), 11 (0.26%), 4 (0.08%); values 4/5
  appear in 17 files (Magny/Monza/Spa/Dubai/Valencia/Imola/Zhuhai variants).
  GTL.exe writes entries 10/11, supporting a small surface/material selector;
  entry contents remain unidentified. GTL.exe `.data` table VA 0xb47ee8 falls in
  BSS (file rsz does not cover rva 0x747ee8; static bytes zero); runtime init via
  calls to VA 0x521b20, lookup at VA 0x521ae0 uses stride 0x74 (116).
- API: `parse_hat_node_stream`, `serialize_hat_node_stream`,
  `hat_leaf_record_indices`, `hat_transfer_heights`, `generate_hat_skeleton`,
  `hat_samples_from_aiw`, `hat_adjacent_triangles`, `generate_hat_from_aiw`,
  `hat_triangle_stats`, `hat_nearest_height_error`, `nearest_sample_triangles`,
  `validate_hat`. CLI:
  `media_tool.py hat-generate-from-aiw TEMPLATE.hat TRACK.AIW OUT.hat`.

- **Cross-title HAT decisions (2026-12-16):** `track_metadata_decision_report.py`
  scans 25 source track title roots (`TRACK_ROOTS` + RaceRoom1/2/Volvo/BMW) and
  validates 147/147 shipped layout HATs (Race07/RaceRoom/Volvo `ver008`, BMW
  `gMb1.000f`). Matching 32-byte stock layout signatures classifies **24
  template-transfer layouts** (16 Race07 + 8 Race07Vanilla: Anderstorp/Brno/
  Monza/Oschersleben/Valencia; bounded height matches 91-99% positions,
  0.00002-0.0022 m mean diff, 535-9416x shuffled enrichment), **84 regeneration
  layouts** (no same-layout stock signature; Brno 2006, RaceRoom, Volvo, BMW),
  and **593 source-side omission layouts** (no shipped source HAT). Runtime
  `UserData/LOG/HAT` caches are excluded. Report
  `conversion-reports/tracks/hat_track_metadata_decisions_20261216.json` also
  aggregates 23 archived metadata-delta/harness cases (23 clean, 112 explained
  AIW rFactor-only drops). RaceRoom converter now omits copied source `.hat`
  caches (`source_hats_omitted`) for regeneration consistent with other track
  converters; no template is applied automatically without same-layout proof,
  and HAT loading remains runtime-unvalidated.

- **2026-12-18 mesh overlay/tolerance (2026-12-18, offline):** `trk_mesh_target_flags()` parses TRK inline `MeshFile=` `HATTarget`/`CollTarget` flags (any-True merge); `terrain_layers_from_archive()` selects referenced meshes, excludes explicit background/unreferenced GMTs by default (options to include), assigns priority 2=HATTarget/1=CollTarget/0=unknown, rejects steep/vertical and xz-sliver triangles, deterministic entry order, with unfiltered fallback if no targets. `TerrainSampler`/`terrain_sampler_aiw_error`/`hat_mesh_samples`/`generate_hat_from_mesh_triangles` accept optional priorities + tolerance clustering (highest layer; 2 m gap clusters; largest cluster, tie lower; default `cluster_tolerance=0.0` preserves raw behavior; proper median/deterministic finite hits). Donington failure case: 230/965 AIW waypoints had background layers (+18-28 m, e.g. ANNOUNCERSOUND03/CROWDSOUND03 GRASSO with HATTarget=False/CollTarget=False over road HATTarget=True) and baseline extraction included 412 terrain GMTs/223,979 triangles vs layered 277/54,004 (58 unreferenced +225 background GMTs skipped; priorities 2=28,392, 1=25,612); AIW max error 2.730->0.133 m, 20,000-polygon generation deterministic byte-identical/validate+safety clean at 3,598 hits/26 missing/962,049 B, edge p50 10.99/p90 24.97/max 147.25 m, needle 0.002/0 degenerate (unchanged; stock-template p90 ~21 m remains; include_background recovers 3 hits). Probe `../gtr2-project-archive/conversion-reports/tracks/hat_mesh_overlay_tolerance_20261218.json`; generation remains opt-in, AIW default, runtime HAT loading unvalidated.
- **2026-12-18 cross-layout/multi-archive validation (2026-12-18, offline):** `trk_archive_references()`/`resolve_trk_local_archives()`/`terrain_layers_from_archives()` resolve ordered TRK local `MASFile=` archives (case-insensitive, missing/ambiguous reported), extract across split archives with first-source duplicate `.gmt` precedence and per-source/duplicate/missing provenance (single-archive wrapper preserved). Six stock AIW-control layouts: layered no-filter vs filtered preserve AIW hits/missing on all (Spa 1 persistent missing; Enna current baseline 1158/1158, old 583-missing row not reproduced); max error raw->layered: Donington 2.730->0.133 m, Anderstorp 0.143->0.143, Spa 6.949->2.253, Imola 10.323->2.337, Monza 18.856->5.186, Enna 5.987->0.118. Raw/nofilter/filtered triangles: 223,979/103,137/54,004; 244,108/80,625/43,483; 142,951/131,083/62,830; 50,605/34,428/30,607; 87,300/78,315/35,080; 80,726/66,603/28,859; filters gave 0 AIW delta while cutting 40-58% geometry. Tolerance 0/0.5/2/5 m was a no-op on Donington/Anderstorp/Enna, helped Monza max 5.186->0.120 m, but worsened Spa 2.253->4.410 m and Imola 2.337->4.573 m -> keep `cluster_tolerance=0.0` default/explicit. TRK flags present with no fallback; map archives contain 0 GMTs; Spa `track36.gmt` duplicate selected from first TRK archive `SpaP1.GTR` with `Spa.gtr` ignored; missing refs are 9-10 shared skybox GMTs. Anderstorp generation 20,000 poly: 3,906/3,909 hits/3 missing, 966,977 B, 19.96 s, deterministic byte-identical validate/safety clean, edge p50 8.92/p90 35.01/max 202.73 m, needle 0.01945/389 leaves/0 degenerate (layout-dependent tail). Probe `../gtr2-project-archive/conversion-reports/tracks/hat_mesh_crosslayout_validation_20261218.json`; opt-in/AIW default/runtime HAT loading unvalidated.
- **2026-12-18 leaf-quality/coverage experiment (2026-12-18, offline):** confirmed edge_ratio<=2R needle-limitation reproducer (`[(0,1,2)]` for 200 m span/~0.5 m width at ratio 2.0/1.5). Added opt-in `hat_adjacent_triangles(..., rank="quality")` (default `index` unchanged) ranking unique candidates once by `(needle, span, stable indices)` in anchor buckets and refill. Anderstorp tol0 baseline reproduced 2026-12-18 metrics (3906 hits, 389 needles, max_span 202.7293, 0 degenerate, 20000 leaves); tol2 identical. Quality improved needles/max span but regressed AIW XZ containment (acceptance fail "no newly missed road points"): Anderstorp 389->104 needles / 202.73->154.60 max / p90 35.01->25.43 but covered 616/1114->515/1114 (lost 131/gained 30); Donington 40->13 / 147.25 unchanged / p90 24.97->20.19 but 596/965->588/965 (lost 62/gained 54). Candidate pool 36,383 unique (541 needles, 1.487%); fixed-cap index selected 389 needles (1.945%) vs quality 104 (0.52%) at coverage cost. AIW control 21 needles, 632/1114 covered. Synthetic gap/overpass confirm XZ containment is diagnostic only. **Not promoted**; default unchanged; tests retained. Non-stock N16-paired layout not executed (Race07 corpus path unavailable). Report `../gtr2-project-archive/conversion-reports/tracks/hat_mesh_g110_leaf_coverage_20261218.json`. No runtime HAT load/driving claim.

Sources: `media_tool.py`, `track_metadata_decision_report.py`, `docs/format-findings.md`, `docs/open-issues-research.md`.
