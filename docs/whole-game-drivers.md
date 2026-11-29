# Whole-game conversion drivers

Three resumable drivers convert an entire source-game location tree into a
GTR2 tree. All produce **offline structural validation only** — none establishes
in-game acceptance.

| Driver | Source | Discovery | Template strategy | Manifest / report |
|---|---|---|---|---|
| `race07_whole_game.py` | Race07Complete | locations and teams with `.trk` / `.car` | GTR2 config templates + shared asset index | `manifest.json`, `conversion-report.json` |
| `rf1_whole_game.py` | RF1Vanilla (also usable on other rF1-lineage corpora) | locations containing any `.scn` (rF1 nests layouts in subfolders) | same-location GTR2 `.gdb`/`.aiw` templates where the folder name matches, otherwise generic Anderstorp by suffix; shared `.mas` from the Locations root and sibling folders without `.scn` (case-insensitive) | `rf1-manifest.json`, `rf1-conversion-report.json` |
| `gtl_whole_game.py` | GTLSteam | locations containing a `.trk`, excluding `shared` | same-name GTR2 counterpart configs, otherwise `3Anderstorp` substitutes keyed by source basename | `gtl-manifest.json`, `gtl-conversion-report.json` |

Verified results: Race07 100/100 items, rF1 16/16 locations, GTL 11/11
locations, GameStockCar 10/10 locations (via the rF1 driver).

Not covered yet: VolvoTheGame's single loose-SCN location fails GTR2 validation
because its `.ani` blocks, `.hat` placement and TRK `Misc.gtr` reference follow
different conventions; Automobilista keeps most SCNs inside archives rather
than as loose files, so discovery finds only two locations. Extending either
needs format-specific work, not just a template change.

## Common behaviour

- **Resume:** each item is stamped with a path-sensitive digest of its source
  files plus a fingerprint of the converter module closure. An entry is reused
  only when stamp, version, success flag and output directory all match.
- **Bounded runs:** `--limit N`, `--only NAME` (repeatable), `--no-resume` and
  `--dry-run`. Dry-runs never overwrite a real report. Race07 additionally
  supports `--jobs 1..4` with a parent-owned manifest and copy-on-write workers.
- **Validation:** Race07 uses `validate_output()`; rF1/GTL use
  `gtl.validate_gtr2_tree()` with the stock GTR2 archive names plus locally
  produced archives. Failures are recorded per item and never abort the rest of
  the run.
- **Deltas:** the Race07 report records `run_deltas` per converted item and
  `summary.run_delta` totals (new validation errors, unresolved refs, failed
  meshes, physics warnings, status regressions). Skipped items are ignored;
  brand-new items are flagged separately so bounded runs highlight actual
  regressions without treating first-seen references as failures.
- **Dashboard:** `conversion_status.py --whole-game DIR` detects all three
  manifest names and aggregates their coverage.

## Batch-converter parallelism (implemented 2026-11-29)

`batch_convert.py` currently converts members sequentially per family → root →
member (`batch_convert:178-229`). `convert_member()` (`:80-175`) is effectively
pure apart from a `reasons` counter dict, and the module has no mutable global
state, so worker tasks are feasible. Scale measured by file counts only (no
archive decompression): GSC roots hold 764 archives / ~31.8 GB, Race07 has
66,186 loose `.gmt` files / ~3.7 GB, GTR1 430 archives / 0.6 GB, MTS 571
archives / 1.1 GB, VRL 61 archives / 0.2 GB. Materialising all member bytes in
the parent would be unsafe, so tasks must stay archive-granular.

Plan:
1. Split collection from execution: build task descriptors
   `(kind, source_path, entry_name_or_index, destination)` preserving the
   current family/root order and per-family `--limit` semantics.
2. Worker reads its own archive/loose file and converts a bounded chunk of
   entries with a local `reasons` dict; the parent writes outputs in task order
   and merges `reasons`, so reports and collision "last write wins" behaviour
   stay deterministic.
3. Group by archive so a worker decompresses each archive once; loose RaceGMT
   files become single-file tasks.
4. Add `--jobs N` (1 = current serial behaviour) bounded by physical cores and
   free memory (~2.5 GB per worker, as in `run_tests.py` and `ac2gtr2`).
5. Verify `--jobs 1` vs `--jobs N` on a bounded `--limit` sample: identical
   report counters and byte-identical output trees. Only then consider a full
   run, after the test ladder passes.

Status: implemented — `batch_convert.py` collects task descriptors, groups
consecutive archive members, runs them through a bounded `ProcessPoolExecutor`
(`--jobs`, 1 = serial, max 4) with worker-local reason counters, and writes
results in collection order. A normal-tier regression compares `--jobs 1` and
`--jobs 2` on a 4-member VRL sample: identical reports and four byte-identical
outputs. Full ladder verification pending.

## Adding another game

1. Identify the location discovery rule (SCN/TRK presence, layout nesting) and
   any shared archives that must be converted into every output tree.
2. Choose a template strategy. `gtl_to_gtr2` and `text_convert` match templates
   by **source basename**, not by template basename — keep the source key and
   map a same-name counterpart or a same-suffix generic substitute as the value.
3. Hash the **project** module directory (`Path(__file__).resolve().parent`) for
   the pipeline fingerprint. The sibling corpus root (`..`) is where game data
   lives and must not be used for module paths.
4. Write the manifest atomically after each item; skip report writes on dry-run.
5. Verify with a full bounded run, a resume dry-run that reports all items as
   skipped, and a normal-tier regression test using a two-location sample.
