# Project summary (verified state)

**Goal:** complete, functional, game-accepted ISIMotor → GTR2 conversions.
**Status: not met.** `python3 conversion_status.py` reports:
*Partial runtime acceptance only: converted TRK/AIW ran in a completed
dedicated-server session; no converted track geometry has been loaded.*

## Verified capabilities

- **RaceGMT:** all 643/643 meshes decode and convert to parseable GTR2 GMTs,
  including the `0x2000403d` 88-byte-vertex variant. `--tree` converts whole
  directory trees; column 4 remains unresolved.
- **HAT:** recursive node grammar decoded from GTL.exe; byte-exact round-trip
  on 129/129 decodable files; leaf triples index spatially adjacent height
  samples; validator checks framing, counts, grid, adjacency, index uniqueness;
  height transfer GTL→GTR2 at 98% position match; structural skeleton generation
  from samples. 10 alternate-layout HATs do not parse.
- **rF1 track conversion:** all 16 vanilla location trees convert with 0
  validator problems; archives preserve every member.
- **Race07 track-tree conversion:** `race07_to_gtr2.py` builds a GTR2 tree,
  decrypting JCA-wrapped configs and DDS/TGA textures, converting `RaceGMT\0`
  meshes; shared textures resolve via the source TRK's SearchPaths. Verified on
  Marrakech (1339 meshes, 65 RaceGMT, 0 failures), Macau_2008, Monza and
  Brands_Hatch_2008. Structural only — not in-game accepted.
- **Race07 car-tree conversion:** `race07_vehicle_to_gtr2.py` expands `.car`
  includes, adds only absent GTR2 keys (preserving Race07 values), packs
  meshes/textures into `.gtr`, transfers engine values and wires the archive
  into `.cas`. Verified on Amazon, Charger, F3000 and WTCC_2006; structural only.
- **Whole-game driver:** `race07_whole_game.py` converts all 100 Race07
  locations/teams incrementally with a manifest and a shared content-addressed
  asset index (`corpus_assets.py`). Bounded runs verified: four diverse
  batches total 24 items (6 + 8 + 6 + 4); a single-version refresh finished
  with 0 invalid items and 0 physics warnings (10,772 meshes, 4,935 textures,
  1,403 materials). The only remaining unresolved refs are 24 genuinely
  absent/ambiguous shared track textures. Per-dimension coverage is available
  via `conversion_status.py --whole-game`. Full 100-item run not performed.
- **Vehicle/animation:** 233 shared `.hdv`/`.hdc` keys transferable via CLI;
  `.eng`/`.grb` torque curves and gear tables transfer into GTR2 templates
  (JCA sources decrypted); 7,489 ANI bindings decode and 1,652/1,652 stock
  asset references resolve; conversion preserves the GTL Anderstorp reference
  set.
- **Runtime:** `GTR2Dedicated.exe` runs a full session under Wine and consumed
  converted TRK/AIW (`Track Length=656.6953` vs stock `3685.7964`).
- **Testing:** quick ≤60 s, normal ≤5 min, full only on explicit request.

## Verified limits

- The dedicated server **never** opens track `.gtr` archives, even for stock
  content — it cannot demonstrate geometry acceptance.
- `GTR2.exe` starts with `VIDEOMODE=0`, but the in-game `CUBERealtime` UI is
  blank and no session entry was achieved. Native Win32 dialogs render fine.
- wined3d/llvmpipe, zink, DXVK, GE-Proton 11/8, native D3DX, input automation
  and config sweeps were tried; a native Windows run or a Vulkan-capable Wine
  on a newer glibc is the unblock. A local 32-bit-loader workaround (extracted
  `libc6-i386` + `patchelf`) gets Wine 8 running but GTR2 still fails on DLL
  imports — recorded as a to-do in `docs/wine-runtime-guide.md`. A separate
  working GE-Proton 11 + DXVK + native d3dx9 stack is documented externally in
  `../tiw-agent-linux-folder/linux/` (reviewed, **not reproduced locally**).
- Exact GMT `f0`, RaceGMT column 4, replay `small_b`, MTS 4.20 geometry, and
  HAT non-index leaf fields remain unresolved; rejected hypotheses with
  decisive evidence are in `docs/negative-results-index.md`.

## Evidence policy

Distinguish offline validation, semantic validity, partial runtime acceptance,
and game acceptance. Preserve verified numbers and reproduce them; never infer
game acceptance from structural or statistical success.

Details and exact source locations are in `topics/` and `SOURCES.md`.
