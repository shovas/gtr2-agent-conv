# AIW waypoint field semantics (AIWhelp.txt)

Primary source: `../isimotor/guitarmaen-aiw-cam-editor-gtr2-qt/original-guitarmaen-aiw-cam-editor-main/AIWhelp.txt`
(original Guitarmaen AIW/CAM editor help). Detailed notes also in
`docs/format-findings.md` ("AIW waypoint field semantics").

## Field meanings

- `wp_width=(w0,w1,w2,w3)`: road left/right edges (w0/w1) and far/course
  left/right edges (w2/w3); `w2>=w0`, `w3>=w1`.
- `wp_dwidth=(d0,d1,d2,d3)`: d0/d1 = lateral travel allowed before trackside
  collision detection; d2/d3 = cut-track edge adjustments (0 = threshold at
  track edge). Stock GTR2 has `d0>=w2` and `d1>=w3` 668/668.
- `WP_PTRS=(A,B,C,D)`: main path A=prev, B=next, C=-1, D=0; C is a branch
  target only at grid/pit/box transitions; D is the waypoint class
  (0 track, 1 pit, 2..105 grid, >=106 pit box) and equals `wp_branchID`.
- `wp_score=(sector,distance)`: sector and distance from lap start;
  `sector_1_length`/`sector_2_length` end the first/second sector.
- `wp_event=(a,b,c)`: a = speed adjustment (1.000 none); `1,18` =
  slow-to-pit, just before pit entry.
- `wp_path=(dry,wet)`: lateral offset to dry/wet line; `wp_galpha` groove
  darkness; `wp_groove_lat` groove lateral offset.
- `wp_bitfields`: 0 regular AI line, 1 grid spot / pit box.

## Old SCGT AIW topology

Old SCGT track AIWs are branch graphs: a main closed cycle (M<N, follow
`WP_PTRS[1]`) plus a branch subgraph reached via `WP_PTRS[2]` (branch nodes
have `WP_PTRS[3]==-2`). Source `wp_score` field 1 is the lap distance and is
monotonic along the main cycle except one wrap. Old source fields `wp_opt`, `wp_depth`, `wp_ins` have no proven GTR2
mapping. `[TELEPORT]` is undocumented in AIWhelp; stock GTR2 uses a
contiguous fixed table (commonly 104) with GRID indices as a subset.
Branch semantics are unproven;
do not guess them. `scgt_aiw_mapping.generate_complete_aiw()` emits the main
cycle only and reports excluded branch nodes.
