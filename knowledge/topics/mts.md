# CUBE MTS 4.20

- 4.10: triangle records decoded in 1,715 files; 389 convertible meshes.
- 4.20: streams hold unit normals/UVs with sentinel words; no f32 or int16
  position table. External bone/weight data is absent from the corpus.
- NascarSimRacing archives: 26,473 MTS and 748 ANM (345 with `ISIBONE`), no
  skeleton resources; ANM holds bone TRS keys with generic names.
- Geometry cannot be reconstructed from the MTS alone; do not fabricate it.

Sources: `mts_format.py`, `anm_format.py`, `docs/open-issues-research.md`.
