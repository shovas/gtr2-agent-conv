# Vehicle conversion and animation

- `.hdv` → `.hdc`: 233 shared keys; `convert_hdv_to_hdc()` preserves template
  comments, CRLF and GTR2-only keys. CLI: `--hdv-to-hdc`.
- ANI: 7,489 Object blocks and 1,576 Motions groups decoded; `validate_ani`
  checks bindings; `validate_ani_assets` resolves 1,652/1,652 stock references;
  conversion preserves the GTL Anderstorp reference set.
- FXM TRS keyframes decode; in-game playback untested.

Sources: `text_convert.py`, `simbin_text_tool.py`, `anm_format.py`.
