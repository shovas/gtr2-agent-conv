# Project summary (verified state)

> **Historical snapshot (2026-12-07/12; do not use for current status).** The
> live verified state and remaining plan are in `docs/current-mission.md` (§2,
> §12, §13/§13.4, updated 2026-12-15). Figures below predate the 2026-12-13/15
> MTS rewrite/materials, GTR1/BMW/GSC/Copa/SCE/AMS packaging, track audits and
> truth passes; use the mission doc and archived reports for current numbers.

**Goal:** complete, functional, game-accepted ISIMotor → GTR2 conversions.
**Status: partially met.** `python3 conversion_status.py` reports:
*Partial runtime acceptance: converted TRK/AIW ran in a completed
dedicated-server session; converted GTL track geometry loaded and driven a
full lap in the client (2026-12-06). **CONVERTED CAR ACCEPTED (2026-12-07):**
converted BMW 320si loaded and accepted by GTR2 client — `PlayerFile::Restart()`
reached, vehicle simulation running (Race Ability/CorneringAdd values updating).
Binary patch at `GTR2.exe` `0x458080` (`push edi`/`call 0x447c00`/`pop edi`)
preserves callee-saved `edi` through `0x447c00`, fixing crash at `0x458085`.
Remaining: `arr244` element tails `+0x38..+0x57` `+Inf`/NaN → "zero or
negative inertia" warning; `[object+0x1864]` float bits at `0x458087`;
car not yet confirmed on track.
Telemetry offsets are correct for our GTR2 version (`gtr2_drive_linux.py::Telem` reads
lap@4, name@12-76, pos@140, rpm@244); the earlier "all zeros" report came from reading a
wrong 40960-byte map. Remaining telemetry open item: verify the vehicle-name field on a
converted car (Blocker #4).
See `docs/status-handoff.md` (2026-12-07).*
- **Prior-art review (2026-12-06):** `<decomp-recomp-root>`
  surveyed and consolidated in `docs/prior-art-review-decomp-recomp.md`
  (KB by theme, tooling inventory, gap analysis, prioritized roadmap).
  Key transferables: live-vtable slot patch precedent (D3D9 device), recomp-kit
  x86/x87/D3D9 runtime semantics + incremental features, vehicle port-contract
  methodology, oracle/differential-testing doctrine, CMR2Decomp MSVC6 byte-exact
  + FP idioms. GTR2.exe compiler still un-identified.

## Verified capabilities

- **RaceGMT:** all 643/643 meshes decode and convert to parseable GTR2 GMTs,
  including the `0x2000403d` 88-byte-vertex variant. `--tree` converts whole
  directory trees; column 4 remains unresolved.
- **HAT:** recursive node grammar decoded from GTL.exe; byte-exact round-trip
  on 129/129 decodable files; leaf triples index spatially adjacent height
  samples; the 16-bit leaf tail word is a small surface selector (8 values over
  149,799 GTR2 leaves); validator checks framing, counts, grid, adjacency, index
  uniqueness; height transfer GTL→GTR2 at 98% position match; structural
  skeleton generation from samples, plus an AIW-terrain generator v2 that
  produces validator-clean HATs with realistic median perimeter, depth and edge
  adjacency (racing-line only, no long-triangle tail — not semantically
  equivalent). The Race07 converter can now generate HATs opt-in
  (`--generate-hat`) for layouts with a GTR2 reference, using a scale+offset
  AIW height fit (25 layouts: 0.01-1.46 m median vs 0.70-11.99 m constant;
  all 25 matched layouts validator-clean).
  10 alternate-layout HATs do not parse.
- **rF1 track conversion:** all 16 vanilla location trees convert with 0
  validator problems; archives preserve every member. `rf1_whole_game.py`
  converts and validates all 16 in one resumable run (16/16, 111.0 s; 70
  archives, 39 AIWs, 39 SCN→TRK, 78 adaptations, 273 TDF variables).
- **Race07 track-tree conversion:** `race07_to_gtr2.py` builds a GTR2 tree,
  decrypting JCA-wrapped configs and DDS/TGA textures, converting `RaceGMT\0`
  meshes; shared textures resolve via the source TRK's SearchPaths. Verified on
  Marrakech (1339 meshes, 65 RaceGMT, 0 failures), Macau_2008, Monza and
  Brands_Hatch_2008. Structural only — not in-game accepted.
- **Vehicle-tree conversion:** `race07_vehicle_to_gtr2.py` expands `.car`
  includes, adds only absent GTR2 keys (preserving Race07 values), packs
  meshes/textures into `.gtr`, transfers engine values and wires the archive
  into `.cas`; verified on Amazon, Charger, F3000 and WTCC_2006; structural only.
  **2026-12-15 `.veh` packaging**: `.veh→.car`, `.hdv→.hdc`, `.ini`
  (engine/gears/damage/head) → `.eng/.grb/.dmg/.hed`, `.pm→.sp`, `.tbc→.tyr`,
  `.gen→.cas`, `.sfx→.aud` with shared/local MAS conversion and file-ref
  rewrites; multi-archive validator requires `.car/.cas/.hdc/.eng` and rejects
  stale `.mas/.gtl` CAS refs. RF1 `rTrainer` (24 cars/51 meshes/3 archives) and
  GSC `VectraGT_SC` (117 meshes/4 archives, physics 302.4 hp/1,540 kg) validate
  cleanly; incomplete AMS/SCE source trees reject correctly (AMS 1,268/1,310 and
  SCE 502/503 `.veh` refs lack `.hdv`). Visual tokens now resolve upgrade-class
  selections and per-`.veh` `GenString` numeric tokens into per-vehicle `.cas`
  variants (Copa `Marcas` clean, 0 unresolved); `.cam`/Upgrades/HDV upgrade lines
  not translated. Added `source_vfs.py`, `vehicle_batch.py`,
  `vehicle_package_report.py`, `install_tree.py`, `audio_ui_inventory.py`,
  `physics_compat_report.py`, `scgt_vehicle.py`; embedded SCE/Copa EXE configs
  overlay cleanly, AMS encrypted configs remain blocked; real batch audits clean
  for Copa/SCE/RF1 samples.
- **Whole-game driver:** `race07_whole_game.py` converts all 100 Race07
  locations/teams incrementally with a manifest and a shared content-addressed
  asset index (`corpus_assets.py`). A complete single-version pass converted
  **100/100 items** with 0 invalid, 0 errors and 0 failed meshes: 55,899 meshes
  (55,830 valid), 22,055 textures, 4,834 materials, all 643 RaceGMT meshes,
  88 animations and 925 resolved dependencies. A full refresh under the
  stem-tolerant converter fingerprint (2026-11-29, 3,174.8 s at `--jobs 2`)
  again converted **100/100 items** with 0 invalid/errors and 0 failed meshes
  (22,061 textures, 925 resolved dependencies);
  a later refresh after fixing JCA-encrypted GMT parsing (3,402.4 s) still
  converted **100/100** with 0 invalid/errors and revealed previously invisible
  material references: 23,606 textures, 18,728 materials, 2,470 resolved
  dependencies and **211 unresolved refs** in the stale report (158 distinct
  basenames; 28/29 instances split-boundary artifacts, 130/182 genuine bounded
  unresolved refs per 2026-11-30 read-only scan; collector fixed, refresh not
  run). 2026-12-01 tmp re-conversion of all 38 stale-unresolved tracks (current code) gave stale 211 → fresh 176 (−35), 0 added, 44 split-artifact refs ignored across 12 tracks; on-disk report unchanged).
  An end-to-end stem audit of 67 tracks cut dangling material refs from 386 to
  98. 7 advisory physics warnings remain; none blocks structural validity. Per-dimension coverage is available via
  `conversion_status.py --whole-game`. `--jobs N` (1 default, max 4) converts
  independent items in a bounded process pool; parent-owned manifest and
  copy-on-write inherited indexes keep results identical to serial runs
  (two-car check: 28.4 s at 2 jobs vs 40.6 s at 1).
- **GTL track conversion:** `gtl_whole_game.py` converts and validates all 11
  GT Legends locations in one resumable run (11/11, 30.8 s; 53 archives, 25
  TRKs, 75 config adaptations). The same rF1 driver also converts 10/10
  GameStockCar locations (1,543.7 s; 55 archives, 13 TRKs). Structural/offline
  only.
- **Vehicle/animation:** 233 shared `.hdv`/`.hdc` keys transferable via CLI;
  `.eng`/`.grb` torque curves and gear tables transfer into GTR2 templates
  (JCA sources decrypted); 7,489 ANI bindings decode and 1,652/1,652 stock
  asset references resolve; conversion preserves the GTL Anderstorp reference
  set. `.veh`-based GSC/AMS/SCE/RF1 packaging added 2026-12-15 (see vehicle-tree
  conversion above).
- **Runtime:** `GTR2Dedicated.exe` runs a full session under Wine and consumed
  converted TRK/AIW (`Track Length=656.6953` vs stock `3685.7964`).
  Standalone `GTR2Config.exe` (Wine 11.21, Xvfb, no-hardware scratch) save/OK
  persists verified Config.ini diffs with exit 0 (VSYNC/WindowedMode/ShaderLevel/
  VIDEOMODE mappings, multi-setting); Cancel unchanged exit 255 (explained).
  WM_COMMAND captured at dialog proc `0x406090` via winedbg --gdb. FSAA/Refresh
  `cnt=0` and AA persistence unverified in no-hardware env; no GTR2.exe in-game
  acceptance claimed. **Later (2026-12-05):** the UMU-Proton+DXVK sandbox now
  loads menus/monitor, enters the cockpit (DRIVE sound-endpoint crash fixed
  via prefix registry `ALSAOutputDevices="null"`), and drives a full
  lap plus pit-in bonus (telemetry-verified lap increment; mouse
  steering/throttle are the reliable channels). See `docs/gtr2-runtime-setup.md`.
  **2026-12-06:** the mas_tool MAS file-type fix (`docs/format-findings.md` §14)
  unblocked converted content — reconverted GTL NTHockenheim loads and laps
  in the client with a stock car.
- **Testing (historical):** quick/normal tiers current counts are recorded in `docs/testing-protocol.md`; full only on explicit request.

### Full-corpus coverage (2026-12-12, selected results)

| Corpus | Run | Result |
|---|---|---|
| RaceRoomTheGame/2 + VolvoTheGame | `raceroom_to_gtr2.py` | 16,629/16,629 written, 0 errors |
| Top Race 2009 | `batch_convert --family gsc` | 18,311 -> 18,190 written |
| Superleague F2009 | `batch_convert --family gsc` | 3,773 -> 3,734 written |
| TC 2000 | `batch_convert --family gsc` | 18,888 -> 18,574 written |
| F1 2000 VRL | `batch_convert --family vrl` | 25,392/25,392 written |
| Sports Car GT VRL | `batch_convert --family vrl` | 13,292/13,293 |
| Lexus IS F Track Time | `--family oldgmt` + carryover | 1,712/1,712 written; 1,573 carried |
| MTS family (2026-12-16; current) | `batch_convert --family mts` | 90,419/90,419 converted, 0 skipped (prefixed F1 2001 embedded-marker header fix; F12001 11,365/11,365; see mission §2) |
| F1 2000/2001/2002 MAS | `mas_tool` | 261/261 archives readable |

## Verified limits

- The dedicated server **never** opens track `.gtr` archives, even for stock
  content — it cannot demonstrate geometry acceptance.
- `GTR2.exe` starts with `VIDEOMODE=0`, but the in-game `CUBERealtime` UI is
  blank and no session entry was achieved on the older Wine 11.21 path. Native
  Win32 dialogs render fine. (Exception: the 2026-12-05 UMU-Proton+DXVK sandbox
  enters the cockpit; sustained driving pending — see Runtime above.)
- wined3d/llvmpipe, zink, DXVK, GE-Proton 11/8, native D3DX, input automation
  and config sweeps were tried; a native Windows run or a Vulkan-capable Wine
  on a newer glibc is the unblock. A local 32-bit-loader workaround (extracted
  `libc6-i386` + `patchelf`) gets Wine 8 running but GTR2 still fails on DLL
  imports — recorded as a to-do in `docs/wine-runtime-guide.md`. A separate
  working GE-Proton 11 + DXVK + native d3dx9 stack is documented externally in
  `../tiw-agent-linux-folder/linux/` (reviewed, **not reproduced locally**).
- Exact GMT `f0`, RaceGMT column 4, replay `small_b`, and HAT non-index leaf
  fields remain unresolved; **CUBE MTS 4.20/skinned geometry was solved
  2026-12-13** (vertex buffer + bind-matrix bone table; full MTS family
  90,419/90,419 converted — see `docs/current-mission.md` §2). Rejected hypotheses
  with decisive evidence are in `docs/negative-results-index.md`.

## External reference inventory
- `$AGENTSHARE` inventoried (2026-12-04): `ccgep_sample_scripts` (CCGEP launch/start/stop, linux+windows), `gtr2-agent-tools` (Windows GTR2 runtime/nav tools, CC BY-NC 4.0, own knowledge base), `gtr2-memory-operations-tool-wpf` (SHO memory tool/Cheat Engine table), `simwiki-files` (GTR2/ISI/RFE/SHO reference docs), plus `gog2portable`/`gtr2.1` already documented. See `topics/agentshare-inventory.md`.

## Evidence policy

Distinguish offline validation, semantic validity, partial runtime acceptance,
and game acceptance. Preserve verified numbers and reproduce them; never infer
game acceptance from structural or statistical success.

Details and exact source locations are in `topics/` and `SOURCES.md`.
