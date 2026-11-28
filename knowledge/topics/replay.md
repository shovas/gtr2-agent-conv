# Replay / driver-state channels

- VCR frames parsed by `simbin_events_tool.parse_vcr_frames`; 53-byte driver
  state carries position, `angle_like`, `small_a`, `small_b`.
- `small_b` is unresolved: no fixed-point quantization, steering filter,
  curvature, wheel-speed or lagged-channel relationship.

Sources: `simbin_events_tool.py`, `docs/open-issues-research.md`.
