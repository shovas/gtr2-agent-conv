# rF1 → GTR2 conversion

- `text_convert.convert_tree()`: SCN→TRK, AIW rules (scale `wp_galpha` 0.45,
  drop 12 rF1-only tags, `wp_cheat` → `wp_event=(1.000,0,0)`), TDF
  `[TRACKVARS]` → GDB, templates, shared `commonmaps.mas`.
- All 16 RF1Vanilla location trees convert with 0 validator problems.
- Semantic GMT bridge validated 253/253 archived meshes; structural bridge
  remains opt-in (`--structural`).
- GTL→GTR2 omits HAT caches — GTR2 is expected to regenerate them.

Sources: `text_convert.py`, `gtl_to_gtr2.py`, `docs/corpus-reference.md`.
