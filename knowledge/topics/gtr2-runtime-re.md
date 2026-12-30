# GTR2.exe runtime GMT/HAT reverse engineering (2026-12-16)

Verified runtime/debug/disassembly findings from the converted-GSC-track
crash investigation. This is cumulative binary knowledge: keep offsets,
call chains, field maps, evidence and open questions here (or in a linked
topic) rather than only in scratch scripts or chat. Target binary:

- `GTR2.exe` (unpacked PE32, image base `0x400000`, 3,541,504 bytes,
  `GTR2_1.1000` minidump naming, SHA-256
  `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`;
  read-only reference copy in the scratch sandbox, no binary in git).
- Tools/method: Python `capstone` linear/function disassembly, stock GMT
  comparisons (`mas_tool`/`gmt_format`), standalone Wine 11.22 runtime
  traces, and 32-bit minidump parsing (`UserData/Log/Minidump/*.dmp`).
- PE VA = RVA + `0x400000`; loaded address = module base (from minidump
  module list) + RVA = PE VA + (module base - `0x400000`).

## 1. Load-base / ASLR caveat (methodology)

`GTR2.exe` is loaded at a **different base on different runs**. Minidump
module-list `BaseOfImage` observations: `0x650000`, `0x710000`, `0xb50000`,
`0x2e0000` (deltas `+0x250000`, `+0x310000`, `+0x750000`, `-0x120000`).
Earlier analysis that subtracted one assumed delta produced misleading
addresses. Always resolve the module base from the minidump module list (or
`/proc/<pid>/maps` + loaded module base) and report **PE VA/RVA** alongside
loaded addresses. Example: exception `0x76c793` with module base `0x710000`
is PE VA `0x45c793`, not `0x51c793`.

Minidump parsing notes: `MINIDUMP_HEADER` stream directory; exception stream
type 6 contains `ThreadId`, `ExceptionRecord` (152 bytes) and context
descriptor at `+160`; memory list type 9 is a `(NumberRanges, BaseRva)` header
followed by `(start_u64, size_u64)` descriptors with range data concatenated
at ascending addresses. 32-bit `CONTEXT` register offsets: `Edi +0x9c`,
`Esi +0xa0`, `Ebx +0xa4`, `Edx +0xa8`, `Ecx +0xac`, `Eax +0xb0`,
`Ebp +0xb4`, `Eip +0xb8`, `Esp +0xc4`.

## 2. GMT object memory layout and header tables

Loader `0x5d68d0` (`Error reading mesh from GMT file`, string VA `0x6a915c`
xref `0x5d6a72`) reads geometry into an allocated object buffer. Memory base
maps **file offset 4** (magic file `+0x08` appears at object `+0x04`;
header `mesh_count` file `0x16c` appears at object `+0x168`). The 108-byte
mesh-record array is interpreted starting at raw field `[1]` (`raw[0]` is
skipped); engine entry stride is `0x6c` from object `+0x210` (file `0x214`).
Object header file `0x16c..0x18c` is **four `(count, offset)` pairs**;
fixup `0x5e9ab0` relocates the four offsets (`obj+0x16c`, `obj+0x174`,
`obj+0x17c`, `obj+0x184`, i.e. file `0x170/0x178/0x180/0x188`) by adding
the object base:

| File offset | Object offset | Meaning (verified in stock GMTs) |
|---:|---:|---|
| `0x16c` | `+0x168` | `mesh_count` |
| `0x170` | `+0x16c` | mesh-record table offset (`0x210`, relocated -> entries) |
| `0x174` | `+0x170` | triangle count (sum of mesh triangles; Table A count) |
| `0x178` | `+0x174` | Table A offset (engine data starts at offset+4; relocated) |
| `0x17c` | `+0x178` | Table B plane count |
| `0x180` | `+0x17c` | Table B offset (data starts at offset+4; relocated) |
| `0x184` | `+0x180` | Table C count (observed 0 in stock samples) |
| `0x188` | `+0x184` | vertex data base offset (`rec[0].raw[4]` in stock; relocated) |
| `0x190` | `+0x18c` | loader writes resource-manager pointer at runtime |
| `0x194` | `+0x190` | 64-byte object name |

Runtime mesh entry field map (entry base = object `+0x210`; corresponding raw
record index `[k]` is raw `[k+1]` except `+0x68`):

- `+0x00` flags (`raw[1]`; loader/fixup set bits `0x80000` material bound,
  `0x40` single-stream packed path, `0x100` backend mode, etc.)
- `+0x04` resolved material pointer (`raw[2]` index in file)
- `+0x08` vertex count (`raw[3]`; **read by uploader `0x6110b0`**)
- `+0x0c` vertex source pointer (`raw[4]`, relocated)
- `+0x10` extra-block pointer (`raw[5]`, relocated when flag bit `0x2`)
- `+0x14` UV stream pointer (`raw[6]`, relocated when bit `0x10`)
- `+0x18` stream2 pointer (`raw[7]`, relocated when bit `0x20`)
- `+0x1c` 24-byte stream pointer (`raw[8]`, relocated when bit `0x4`)
- `+0x20` packed vertex buffer pointer (set after fixup packing)
- `+0x24` index count (`raw[10]`)
- `+0x28` index pointer (`raw[11]`, relocated; points past 4-byte count lead)
- `+0x2c` vertex-buffer cache object (set by renderer upload `0x614cc0`)
- `+0x30` index-buffer cache object (set by renderer upload `0x614e60`)
- `+0x34`/`+0x38` vertex/index offsets into shared buffers
- `+0x4c` face/render mode (2/3/4/5 from material flags)
- `+0x50` 4 for triangle-list mode (set by fixup), 5 for strip path
- `+0x54` triangle count (set by fixup)
- `+0x58` shader/material-resource pointer
- `+0x68` object base pointer (fixup overwrites next record's raw `[0]`)

**Critical fixup pass at `0x5e9ab0`:** `0x5e9af3` loops
`count=[obj+0x170]` and `table=[obj+0x174]` with stride `0x24`, reading field
`+0x08` as a mesh index and rewriting it to `entry_array + index*0x6c`
(`0x5e9b00..0x5e9b1d`). If a converter puts a wrong pair in the header (e.g.
`mesh_count/mesh_first` copied into the Table A pair), this loop treats the
mesh-entry array itself as Table A and overwrites entry fields spaced every
`0x24` bytes (`entry0 +0x08, +0x2c, +0x50, entry1 +0x08, ...`); this was the
root cause of the converted-track mesh-upload crash (minidump
`GTR2_1.1000-20261216-140718-212-216.dmp`: `ROAD01` entry `+0x08` held a
heap pointer `0x8fa0c50` instead of vertex count 612; crash in
`0x6110b0 -> 0x5d0970 -> memcpy` at `0x63c36c` copying `[esi+8]<<6`).

Other verified fixup/upload paths:

- Fixed mesh-record flags in old→new conversion (`0x20004011` = bits `0x10`,
  `0x01` present, bit `0x04`/`0x20` clear) select fixup branch
  `0x5e9e9a` (single 64-byte packed stream: base vertex 32 bytes + UV block
  32 bytes from `+0x0c`/`+0x14`; fixes entry flag `0x40`). Stock records
  with bit `0x04` (e.g. `0x20004035`) take `0x5e9d7d`, pack base 32 +
  stream2 32 + stream3 32 + 24-byte stream = 120 bytes/vertex, and set entry
  flag `0x08`; uploader formats differ (`0x1000` = 64-byte copy in `0x6110b0`;
  `0x8000` = `0x58`-byte copy).
- Upload loop `0x611320` iterates entries, calls renderer vtable slots:
  `+0x178 -> 0x614cc0` (vertex-buffer cache/output `entry+0x2c`/`+0x34`),
  `+0x17c -> 0x614e60` (index-buffer cache/output `entry+0x30`/`+0x38`),
  `+0x184 -> 0x6110b0` (pack/upload stream copy). The crash branch reads
  resource format at `[entry+0x2c]+0x18`; format `0x1000` copies
  `[entry+8] * 64` bytes from `[entry+0x20]`.
- Material resolution happens earlier (`0x5e9c33..0x5e9cc8`) and stores the
  material pointer in entry `+4`; global material lookup masks rF1 bits
  (`0x5e67f0` path) which is why `gmt_layout.normalize_material_tiers`
  clears `0x40000/0x2000/0x200`.
- **Empirical correction 2026-12-25 (supersedes the mask interpretation):**
  setting `0x40000` — on a stock material (`RMBL8` in stock Anderstorp) or
  on non-stock names (`ROAD_v2`, `WC_DRIVER_ARMS`, `UNIVERSAL`) — throws
  "Material global/local mismatch." `0x40000` is therefore NOT a usable
  rF1-local marker for exempting names from the global lookup, despite the
  `0x5e67f0` mask reading. It stays cleared in `UNSUPPORTED_MAT_FLAGS`.
  The only verified Top Race fix is `_strip_x_marker_instances` in
  `track_to_gtr2` (drop invisible X-marker instances from the TRK; earlier
  no-X run passed, a re-test hit empty-HAT `0x45c793`, discrepancy open).
  See `memory/planner-blocker-20261225.md` "Global-material" sections.

## 3. Table A (per-triangle table) and Table B

Decoded from stock `TRACK01.GMT` and `LISTER_STORM_DISK_LF.GMT`, using
accessors `0x5e7fd0` (Table A record -> material/entry lookup),
`0x5e9640` (triangle vertex fetch), `0x5e9740` (vertex-attribute fetch),
`0x5e9820` (Table B lookup), `0x6011f0`/`0x609a10` (ray/collision helpers).

Table A: `tri_count = [obj+0x170]` records at `[obj+0x174]`, **36 bytes
(0x24) per triangle**:

| Offset | Type | Meaning / formula |
|---:|---|---|
| `+0x00` | u16[3] `+0,+2,+4` | triangle vertex indices (mesh-local) |
| `+0x06` | u16 | observed values vary (`2` on TRACK01, `0` on wheel, pairs/values on ANNOUNCERSOUND); accessor falls back to first 3 only; semantics open |
| `+0x08` | u32 | mesh index in file; fixup rewrites to mesh-entry pointer |
| `+0x0c` | u32 | index into Table B plane records (shared by coplanar triangles) |
| `+0x10` | f32 | face plane constant `d = n · centroid`, where `n = normalize(cross(p2-p0, p1-p0))` (opposite of `cross(p1-p0,p2-p0)`; matches stock normals) |
| `+0x14,+0x18,+0x1c` | f32 xyz | triangle centroid |
| `+0x20` | f32 | bounding radius = max distance centroid to the 3 vertices |

Table A data starts at header offset `+4` (e.g. stock header `0x27c` ->
records at file `0x280`; count 2*0x24 ends `0x2c8`; table B header `0x2c4`
points at `0x2c8` because offsets are relative to the engine's 4-byte
shifted base convention). Accessor `0x5e9640` reads vertex positions via
entry `+0x20` packed data: format 64 layout uses `vertex*0x40 + 0x20` for
the attribute pointer and base `+0` for position; format 88/0x58 layouts use
`vertex*0x58`.

Table B: `[obj+0x178]` count records of **16 bytes** at `[obj+0x17c]`:
first 3 floats are the unit face normal; the 4th dword is observed
non-zero/bit-patterned (`0x40000064`, `0x21`, etc.) and is rewritten by
`0x5e9820` with a computed dot product; exact 4th-word semantics remain
open. Table A `+0x0c` indexes this table (TRACK01: 1629 unique plane rows
for 1641 triangles; ANNOUNCERSOUND: 6 rows shared in pairs by 12 triangles).
Table B was **not** emitted by the current converter at the time of the
first fix (count 0; header pair zero); HAT/runtime entry needs Table A, while
ray/collision helpers may exercise Table B later. `obj+0x184` points at the
first mesh vertex block offset (`rec[0].raw[4]`), matching stock.

## 4. Engine HAT cache build and SpecialFX::Init crash

Immediately after fixing header/Table A corruption, converted Velopark
reached `SpecialFX::Init()` and crashed at PE VA `0x45c793` (`fld dword
ptr [edx]`, `edx=0`). Static + runtime tracing resolved it to a **missing
Table A -> empty engine-generated HAT cache**:

- `SpecialFX::Init` logs `Entered SpecialFX::Init()` at string VA `0x69e870`
  (xref `0x551fad`) and calls HAT helper `0x45e6d0` from `0x552ad5` with
  `ecx=0x948b70` (global HAT/height manager) and mode `2`.
- HAT manager fields observed: `+0x1028` layout id `0xfaa07b26` (matches
  generated/stock HAT body header), `+0x00`/`+0x04` record/point arrays,
  `+0x08..+0x24` 8-byte grid/bounds fields, `+0x28..` 0x1000-byte table.
  Reset helper `0x45b170` frees/zeros it; `0x45b1d0` precomputes sin/cos
  tables at `0x948b2c`/`0x948b30`.
- HAT path builder uses global TRK path `[0x94fc0c]`, appends `HAT\` string
  `0x670188` and `.hat` `0x670180` under `UserData\Log\` (`0x6fccf8`):
  **`UserData\Log\HAT\<trk stem>.hat`** (not `GameData/Locations/
  HAT_Dedicated`; stock GTR2 ships HATs there for dedicated use). The client
  rewrites/rebuilds this cache on track load (observed with stock Anderstorp
  and Velopark). It checks file timestamps against TRK and a `.GTR` path
  (`0x670170` = `.GTR`, `0x670178` = `.TRK`); missing `<track>.GTR`/
  timestamp mismatch triggers rebuild.
- Triangle collection `0x45dfd0(ecx=HAT manager, scene/object list [0xf3a444],
  local HAT data)`: iterates scene objects via `0x5d5aa0`/`0x5d5ad0`, checks
  `[eax]` bit `0x400000` (HATTarget instance flag from TRK), reads
  `[eax+0x170]` Table A count, loops `0x5e7fd0`/`0x5e9640` for triangle
  vertices, then `0x574dd0` rejects degenerate triangles and `0x45af90`
  inserts into the HAT tree. With Table A count 0, no triangles are
  collected.
- HAT writer `0x45e3b0` serializes `Ver 0.08 This file is automatically
  generated` (`0x670140`); empty output was 123-byte gzip / 139-byte body
  with counts `(0,0,0)`. A valid 206 KB gzip / 952,113-byte body generated
  offline from AIW had counts `(20000,23615,2977)`; for comparison stock
  `3ANDERSTORP.hat` unzips to 2,693,176 bytes with counts
  `(48427,64085,27357)`. Copying a valid HAT alone did not fix the client
  because the client rebuilt the cache from geometry.
- Grid builder `0x45d8a0` samples a 33x33 grid by calling `0x45c710` with
  `ecx=[manager+4]`. `0x45c710` checks node type at `[edi+8]` and reads the
  16-byte point record at `[edi+0xc]`; for an empty HAT the `malloc(0)`
  arrays are non-null but contain zero records, so `[edi+0xc]` is null and
  the read at `0x45c793` faults. **Fix path:** emit Table A in converted GMTs
  so the engine's own HAT builder produces a non-empty cache.

Runtime evidence from the fixed-pipeline intermediate build (before Table A):
minidumps `GTR2_1.1000-20261216-161816...`/`164304...`/`164918...` showed
173+396 Velopark GMT objects loaded, entries intact after the header-table
fix (`ROAD01` entry `+0x08=0x264=612`, material/vertex/index counts correct),
and trace reached `Game::Init -> VidMan::Init -> AIDatabase::Init ->
Steward::Init -> HWInput::Init -> SpecialFX::Init` before the HAT crash.
The separate converted-track mesh-upload crash (`ROAD01`/`ROAD10` entry `+8`
pointer) disappeared once the header pairs were fixed.

**Verified outcome with Table A generated (Velopark v4, 2026-12-16):**
`gmt_layout.old_to_new_semantic` now emits the four `(count, offset)` header
pairs at `0x16c..0x18c` and 36-byte Table A records (`+0x00` u16 vertex
indices, `+0x08` mesh index, `+0x0c` plane index 0, `+0x10` plane constant,
`+0x14..+0x1c` centroid, `+0x20` bounding radius). With the regenerated
1,467-GMT package the client builds its own non-empty cache at
`UserData/Log/HAT/VeloparkStockCar.hat`: **1,967,796 bytes gzip /
2,721,718 bytes uncompressed**, declared counts **`(48241, 63713, 29757)`**,
grid params `(-158.025670, 0.073042, -567.849747, 0.032567)`,
`media_tool.validate_hat()` clean, **0 minidumps**. The session then entered
(`SpecialFX::Init -> Game::Restart -> PlayerFile::Restart`); automated drive
with the stock Ferrari 360 NGT and converted `VeloparkStockCar.AIW`
(`main=399 pit=262 lap=2019`) shifted gear `0 -> 1`, moved the car from
`(38.5, 0.2, 238.1)` to `(19.8, 0.0, 73.5)` (about 165 m) at up to 8.13 m/s
over 32 s with no crash (telemetry CSV/out and screenshots archived under
`../gtr2-project-archive/runtime-evidence/converted-velopark-20261216/`).
Table B count remains 0.

**Residual rendering finding (same v4 runtime run):** the Wine/DXVK frame is
missing its 3D world/cockpit render. The 2D HUD and `PIT OUT` overlay render,
while the cockpit silhouette is pure black and the world behind it is never
drawn. With the source GSC TRK `View=mainview Clear=False`, the previous GRID
screen pixels remain visible through the windshield silhouette (stale-buffer
evidence); replacing it with `Clear=True` clears the frame to black. On the
GRID screen the monitor preview renders the pit-lane scene, so geometry/texture
loading is at least partly working. Sandbox negative tests (recorded in
`docs/negative-results-index.md` §11) did not restore the 3D frame:
renaming GSC GDB `*RGB` lighting keys to GTR2 `*Colour` (including bright
ambient/directional/fog values), adding `TestDayDay`/`TestDayStart=9:00` and
`NorthDir`, removing the TRK `Light=FDirect01` directional block, and setting
`View=mainview Clear=True` each left the output black (14 KB PNG with only the
PIT OUT overlay). Trace/DXVK log show no material-load errors; `VeloparkStockCar.ani`
is absent (warning only) and `STLITE`/`PTLIT01`/`PTLIT02` light names are
missing (warning only). Cell-1 acceptance is therefore **telemetry-level**
(session entry, gear change, >=5 m movement), not visual level 6.

## 5. Open questions / next verification

- **Closed:** Generating Table A alone lets GTR2 build a valid non-empty HAT
  and enter a converted-track session (verified above, v4 package).
- **Closed/resolved 2026-12-16 (N35, 4/4 discriminator budget):** converted
  track black 3D frame was caused by the GSC/rFactor skybox hierarchy
  (`skyboxi Render=False -> CLOUDS -> Sky`) being invalid in GTR2. Replacing
  it with stock GTR2 `skyboxi` `day/night/sunrise/sunset/sun/moon/dayR/
  nightR/sunriseR/sunsetR` children from shared `skies_north.gtr` fixed
  rendering: converted BMW 320si + skybox-normalized Velopark variant rendered
  cockpit/world/sky at 97.4% non-black / 22,405 colors (vs v4 28.6%/11,903),
  session entered, HAT `48241/63713/29757` valid, gear 0->1, 17.18 m movement,
  max 2.73 m/s, 0 minidumps. Implemented in
  `track_to_gtr2._normalize_track_skybox()` (no-op for stock-style/no-skybox
  TRKs; v5 regen TRK byte-identical to tested variant `e533ea94...`; other
  files identical to v4). Earlier negatives: pixel stats (stock 99.4%
  non-black vs converted 71.4% pure black), renames-off still black (mean
  26.16 vs 25.38; renames not cause), flags-kept fails `Material global/local
  mismatch` before render (flag clearing required). A malformed variant build
  (TRK brace truncation) crashed pre-render at `0x45c793` empty HAT and was
  discarded. Pit-spot `No pit-spot assigned` warning reproduced on Velopark
  cell 3 (track-dependent; absent cell 2 Anderstorp). review offline
  diff: converted AIW PITS byte-identical to GSC source; source lacks
  `TeamIndex=51` player sentinel (present 34/34 stock GTR2 AIW PITS; 0/13 GSC,
  0/145 AMS, 5/39 RF1) and lacks `PitOrder`/`NumberSharingPit` (32/34 stock);
  prior RE player id 0x33 lookup index 51 empty -> assign 0x403620 returns 0
  -> driver.cpp 898 warning. Converter fix 2026-12-16 (review):
  `track_to_gtr2._normalize_aiw_pit_sentinel()` appends stock-shaped
  `TeamIndex=51` (PitPos/PitOri from last team; 3x zero GarPos/GarOri/
  ScrPos/ScrOri matching 34/34 stock sentinel shape; record-only diff;
  idempotent; loose + archive AIW call sites); GDB `PitOrder`/
  `NumberSharingPit` deferred. Velopark regen confirmed `aiw_pit_sentinel`
  fired once (`TeamIndex=51` count 1; AIW sha256 `1ee1b9fd...`; note GSC
  source team blocks lack optional Scr fields so sentinel-only Scr affects
  `validate_aiw_grid_pits` SCR-count check; track audit does not use it).
  Full-lap attempts cell4/cell4b did not reach `LAP COMPLETE` (pit-exit turn;
  main wp146 stop; not a converter claim); 2/4 attempts spent. review
  sentinel-only runtime attempt 1: AIW TeamIndex=51 count 1 (sha
  `1ee1b9fd...`), GDB unchanged (no PitOrder/NumberSharingPit), session loaded
  (0 minidumps, 97.4% non-black) but trace still 1 `No pit-spot assigned` ->
  fallback triggered: next single variable GDB `PitOrder`/`NumberSharingPit`
  alone; evidence `runtime-evidence/velopark-pit-sentinel-cell5-20261216/`.
  Pit-in attempt 2 (paired GDB PitOrder+NumberSharingPit, source-derived 17
  entries, regen keys once/other bytes unchanged) also persisted warning ->
  config synthesis stopped per review; prototype intentionally
  next debugger breakpoint on 0x403620 assignment.

### Pit-spot assignment debugger session (2026-12-16, review)

- **Target/method:** unpatched stock `GTR2.exe` SHA-256
  `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`
  (3,541,504 bytes, PE ImageBase 0x400000) under standalone Wine 11.22
  (new-WoW64) + DXVK, sandbox converted Race07 BMW 320si + GSC Velopark
  sentinel AIW (`TeamIndex=51` sha `1ee1b9fd...`) and source GDB (no PitOrder,
  sha `8efc0222...`). Host `gdb` attach `-p PID -batch -x`; set architecture
  `i386:x64-32`; handle SIGUSR1/SIGUSR2/SIGCHLD/SIGPIPE/SIGWINCH/SIGALRM
  `nostop noprint pass`. **ASLR caveat:** Wine 11.22 new-WoW64 maps PE32
  sections at a randomized lower base (observed deltas `-0x2a0000` cell8,
  `-0x240000` cell9); runtime address = PE VA + delta, delta found per run by
  scanning `/proc/PID/mem` for `.text` signature (file offset 0x400 == PE VA
  0x401000). Never hardcode runtime addresses.
- **Call chain / breakpoints:** `0x42a1bf..0x42a1e5` (driver Restart) calls
  PITS lookup `0x401240` with `ecx=0x6fbe80` (pit manager), index
  `[driver+0x581c]`=0x33 (51); then calls `0x403620` at `0x42a1e5` and stores
  `eax` at `[esi+0x4f90]` at `0x42a1ea`; warning at `0x42a217` if eax==0 and
  global `[0x944608]!=5`. At player hit (`esi` driver, `edi`=51, `team=51`):
  stack args at `0x403620` entry: a1=record ptr (floats `12.165,-0.046,
  -114.202,-0.006` = our Team16-copied sentinel PitPos), a2=0, a3=`0x9d`=157,
  a4=0; return `eax=0`. Static driver team0 hit: a1=TeamIndex0 PitPos
  `(33.714,-0.048,229.294)`, a3=`0x6a`=106, returns nonzero `0x08b41654`.
- **`0x403620`/`0x4031a0` semantics:** when arg2=0, `0x403620` tail-calls
  `0x4031a0(ecx=pit manager, [esp+4]=query pos ptr, [esp+8]=filter id)`.
  `0x4031a0` is a linear nearest-position search over the waypoint array:
  count at `[this+0x138]`, base at `[this+0x13c]`, element stride `0x140`
  (4 unrolled per loop `0x500`), position at element `+0x98/+0x9c/+0xa0`,
  filter/branch id at element `+0x130`; matches `filter_id == [entry+0x130]`
  and minimizes distance. At player hit runtime `this+0x138=745` (count
  non-null; equals converted Velopark AIW waypoint count 745), base non-null;
  first 320 slots scanned positions follow main path, ids 0; converted AIW
  `wp_branchID` max 122, **no 157**. Result: search finds no candidate with
  id 157 -> returns 0.
- **Discriminator (a)/(b)/(c):** (a) tree/array empty or unbuilt = **NO**
  (count 745, non-null base); (c) player-index mismatch = **NO** (PITS lookup
  index 51 resolves sentinel record with PitPos; team id 51 passed); (b)
  built array but query filter/branch id 157 outside candidate set = **YES**
  — missing companion AIW waypoint with `wp_branchID=157` (stock 34/34
  `TeamIndex=51` records correspond to branch157 waypoints at same PitPos).
  Sentinel PITS record alone (and GDB PitOrder) cannot satisfy this.
- **Confidence/open:** high confidence in array extent/filter/id mismatch
  from live tokens; not yet verified how Wine/GTR2 registers branch157
  waypoint (exact pointer fields/order) or whether adding a synthetic branch
  157 waypoint removes warning. Next bounded fix class: companion sentinel
  waypoint branch id 157 (not another GDB key); pending new
  hypothesis. Evidence
  `../gtr2-project-archive/runtime-evidence/velopark-pit-debugger-cell8-20261216/`
  (summary.json, cell8/cell9 gdb logs/scripts/traces/run logs).
  Flaky `test_incremental_car_conversion` timing assertion recorded in
  `docs/testing-protocol.md`.

### Branch-157 sentinel waypoint census and synthesis (2026-12-16, review)

- **Stock census (34 GTR2 AIWs):** 27 files have exactly one waypoint with
  wp_branchID=157 (base pitbox branch 106); 6 have one with branchID=165
  (base 114: Hockenheim x3, Imola, Monza 3/4); 1 special Monza/JNMonza has no
  near-sentinel waypoint (nearest branch1 6.02m away). Formula: sentinel
  branch = nearest TeamIndex=0 pitbox waypoint branch + 51.
- **33 valid sentinel waypoints:** x/z exactly equal TeamIndex=51 PitPos;
  y offset +0.0496..0.0508 (~+0.05); 12-key block shape; wp_perp/wp_width/
  wp_dwidth all zero; wp_event=(1.000,0,0); wp_bitfields=(1);
  wp_galpha/path/groove/score track-derived; WP_PTRS=(P,S,E,branch) where
  field2==own index S (33/33), field4==wp_branchID, parent P is branchID=1
  with WP_PTRS[2]==S (33/33), exit E branchID=1 (33/33) nearest/nearest+1
  pitlane waypoint; P->E offset 3(13),4(16),5(1),8(2),13(1).
- **Implementation:** `track_to_gtr2._normalize_aiw_sentinel_waypoint()`
  derives base branch nearest TeamIndex0 PitPos, sentinel branch=base+51,
  clones highest-branch pitbox waypoint, appends at end with sentinel
  PitPos (y+0.05), zero perp/width/dwidth, branch sentinel, WP_PTRS=(clone
  P, new index, clone E, sentinel branch), bitfields1, increments
  number_waypoints; existing waypoint blocks byte-identical; idempotent/no-op
  when sentinel branch exists/no TeamIndex51/no pitbox waypoint; wired both
  AIW call sites with report field. Velopark regen: both sentinel and
  waypoint fired once, TeamIndex51=1, branch157=1, number_waypoints746,
  745 original blocks byte-identical.
- **Runtime attempt 3:** AIW sentinel+branch157 sha `ab6182bd...` (from
  `1ee1b9fd...` pre-branch), GDB source `8efc0222...`, TRK `e533ea94...`;
  session loaded (`PlayerFile::Restart`1, 0 minidumps, cockpit 97.4%
  non-black/25,700 colors) and trace `No pit-spot assigned` count **0**
  (was 1 in attempts 1-2): warning eliminated entry-level. Pit-in completion
  markers not evaluated in entry-level check; attempt3 spent, attempt4
  reserved; debugger sessions 2/<=4; full-lap 2/4. Evidence
  `runtime-evidence/velopark-pit-branch157-cell10-20261216/` (summary,
  branch157_stock_census.json, regen report, trace/screenshots).
- **review edge case:** base-candidate selection requires branch>=106
  waypoint within 1.0 m x/z of TeamIndex0 PitPos (census basis: 34/34 stock
  nearest TeamIndex0 pitbox waypoint x/z distance = 0.0000 m; 1.0 m gate
  conservative); no candidate -> explicit
  no-op byte-identical AIW (no fallback/invention; test
  `test_noop_when_no_pitbox_candidate_near_team0`). JNMonza special
  (Monza/JNMonza.AIW) has base114 matching at 0.0 m, so synthesis would
  emit branch165 (stock JNMonza special lacks near-sentinel waypoint;
  unvalidated layout class); recorded in census report. Attempt 4 completion
  criteria pre-registered (no warning + telemetry within 6 m horizontal of
  `(12.165,-114.202)` and speed <0.5 m/s >=3 s; `PitAction::Init` not
  completion evidence); attempt 4 reserved/unspent.
  `../gtr2-project-archive/runtime-evidence/converted-bmw-velopark-skybox-cell3-20261216/`,
  `velopark-pit-offline-diff-20261216/`,
  `velopark-full-lap-attempts-20261216/`.
- Table B generation: decode 4th dword and confirm which collision/raycast
  helpers require B records rather than only Table A.
- Table A `+0x06` u16 and `+0x0c` plane-index grouping semantics; stock Table
  A ordering/ordinal rules (coplanar sharing in `d3`).
- HAT `Ver 0.08` body beyond counts/records: engine writer vs offline
  generator compatibility; whether client and dedicated server consume the
  same cache path.
- Worker/verifier split: the worker validated addresses/call chains via
  static disassembly + minidump; reviewer/verifier should independently
  re-measure any runtime acceptance claim.


### 2026-12-18 FT-R2 attempt 2 crash triage — monitor-slot loop 0x51d550/0x51d61f (2026-12-18; offline, no runtime)

> 2026-12-23 reproduction: the same static `0x51d61f` null monitor-slot deref (`0xc0000005` read `0x54`) reproduced on an independently converted **F1 2002 Hungary** MTS track with stock Ferrari 360 after clean material load, `Game::Restart`/`PlayerFile::Restart`, 366,245 B HAT and monitor render (`runtime-evidence/mts-hungary-first-load-20261223/`, RVA `0x11d61f` at GTR2 base `0xbe0000`). This rules out Formula-Truck-specific package content as sole trigger. 2026-12-23 single-variable vehicle discriminator on the same Hungary package: stock Ferrari 360 Modena (NGT) crashes at `0x51d61f` (1 minidump), while stock Ferrari 550 Maranello (GT) reaches rendered cockpit + live telemetry with 0 minidumps (`runtime-evidence/mts-hungary-first-load-pass-20261223/`); adding GDB `PitOrder` JMB360 did not avoid the NGT crash. The crash is vehicle/class-dependent. 2026-12-23 resolution: for F1 2002 Hungary/Ferrari 360 NGT the trigger was the 8-line minimal synthesized GDB; `track_to_gtr2._synthesize_gdb()` now emits a stock-key-complete GDB (stock Anderstorp schema template incl. PitOrder/NumberSharingPit/schedule/lighting/Max Vehicles, Length from AIW lap_length), giving PlayerFile::Restart + cockpit + telemetry + 0 minidumps (`runtime-evidence/mts-hungary-fullgdb-20261223/`). Formula Truck car still emits `hdvehicle.cp 3509 zero/negative inertia` and static 0x51d61f on stock Anderstorp despite full GDB; compact `Inertia` spacing was negative.

- **Target identity:** GTR2.exe sha256 `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f` (3,541,504 bytes; PE imagebase 0x400000, size 0xba9000). This run loaded at base 0x500000 (delta +0x100000). All addresses below are PE static VAs; runtime = static +0x100000 in this dump. Raw unwind/context: minidump exception stream `ThreadContext` at file RVA `0x64c2` (size `0x2cc`); do not confuse with ThreadList thread-0 context at `0x4c2`. Dump: `runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/GTR2_1.1000-20261218-062333-212-216.dmp`; compact report `crash_triage/crash_report.json`.
- **Exception/context:** code `0xc0000005`, read address `0x54`, EIP runtime `0x61d61f` = static `0x51d61f` = RVA `0x11d61f`, module GTR2.exe. Registers: EAX `0xa46868` (runtime static global 0x946868; left from 0x51cfe0 slot-0 return), EBX 0, ECX `0x120fbc0`, EDX 0, ESI `0x120fbf0`, EDI `0x8046b0` (= driver `0x8006a0` + `0x4010`), EBP `0x801340` (= driver+0xca0), ESP `0x120fa2c`, EFLAGS `0x10202`. Stack near ESP: return to `0x4338d9` at `0x120fd50` (call site 0x4338d4), caller's return `0x4727fb` at `0x120fd5c`, stack locals include `Ferrari 360 Modena` at `0x120fa50` and `Campo Grande` at `0x120fa90` (from 0x51d070).
- **Crash site/function 0x51d550:** state-5 session monitor UI update; `0x4336f0` writes state 5 (`[0x944608]`) and at `0x4338a0` checks `475e40(0x94d118)` (state 0 in dump -> false), then `431e90(0x700688)` (byte `[0x6e0cb4]=1`, driver+0x39e4=0 != -1 -> true), then `[0x947e48]!=0` (runtime 0xa47e48 = 0x1e9bad4c) -> calls `0x51d4b0(ecx=0x956960)` and `0x51d550(ecx=0x956960)`. In `0x51d550`: `edi=[0x6fe28c]` (runtime 0x7fe28c = 0x8006a0); calls `0x51d070(ecx=UI, arg1=local+8, arg2=driver)` to fill driver/track fields; calls `0x5764a0(ecx=driver+0xa90, 0, ...)`; `esi=local 0x1c4`, `edi += 0x4010`; 4-iteration loop (`ebx=0..3`, `cmp $4` at 0x51d669): calls `0x51cfe0(ecx=UI, index=ebx, out=esi-0x30, driver)`, reads float `-0x3c(%edi)` (driver+0x3fd4+i*0xfc), `edx=[edi]` (driver+0x4010+i*0xfc), fault at `0x51d61f mov eax,[edx+0x54]`, then uses `ecx=[edx+0x54]`, `[ecx]` char* string (default `0x66bc50` empty), byte `[ecx+0x2c]-0x12`, byte `[edi-0x30]` (driver+0x3fe0+i*0xfc), and byte `[driver+0xca0+i*0x128]==0`; records stride 0x64; finally loops UI vector `[0x956960]` calling `0x51cc80`. Assert helper `0x66e9cc` string "invalid vector<T> subscript" at 0x51d53e/0x51d6ad.
- **Dump memory map/facts:** `[0x7fe28c]=[0x7fe284]=0x8006a0` (static 0x7006a0? runtime relocated; module static global 0x6fe28c -> runtime 0x7fe28c; object at runtime 0x8006a0). Active vehicle count `[0x6e0ca8]=1`; active table at 0x6fe290 first entry 0x8006a0. Driver strings: +0x5538 `Ferrari 360 Modena`, +0x5578 `JMB Racing`; +0x39e4=0; +0x5845=0. Gate `[0x947e48]` (runtime 0xa47e48) = 0x1e9bad4c. UI object `0x956960` runtime 0xa56960: vector [0x328bf18,0x328bf1c) count 1, element 0x3281bf0. Monitor-slot pointer words at `driver+0x4010+i*0xfc`: runtime 0x8046b0, 0x8047ac, 0x8048a8, 0x8049a4 -> all **0**. Adjacent 0xfc-stride wheel/tire state region: 0x5841f0 copies four wheel states (bases driver+0x3f14, +0x4010, +0x410c, +0x4208) via helper 0x57ee80; 0x591250 copies back via 0x57eed0; 0x5812ac/0x58155a loops process same four bases; 0x581980 resolves `fl_spindle`/`fr_spindle`/`rl_spindle`/`rr_spindle`; runtime fields at 0x3fd4/0x40d0/0x41cc/0x42c8=1.0; note the slot pointer addresses coincide with this region's 0xfc boundaries (0x4010=wheel-1 base), so the expected object type/aliasing is unresolved and must be checked in follow-up.
- **Null expected elsewhere:** remaining readers of the same 4-slot pointer array guard null: `0x4665f3/0x46661c` loop 4 slots `0x4010+i*0xfc` with `cmp edi,ecx` null checks before `[ecx+0x54]/[ecx+0x2c]`; `0x527d8a/0x527db5/0x527de0/0x527e0b` read slots 0..3 at 0x4010/0x410c/0x4208/0x4304 with `test ecx,ecx` null checks. `0x51d550` is the only found reader without a null guard. No direct store to displacement 0x4010 exists in GTR2.exe .text (raw scan: 6 occurrences at 0x4665f6/0x46661f/0x51d600/0x527d8c/0x5842c0/0x59135a, all reads/lea/copy-source), so the populator/writer (copy/initializer/indirect path) is an open blocker.
- **Experiments/controls/negative:** 2026-12-18 load validation holds (0 CUBE/TRK/material errors; Game::Restart/PlayerFile::Restart; valid fresh HAT); crash precedes driver click (~1.5s after Restart/HAT; grid screenshot shows crash dialog over frozen monitor); no HAT error; no Wine/DXVK error in gtr2.log; no stale process. Rejected as cause: attempt-1 material/texture closure, HAT validity, script click, driver telemetry false positive (telemetry failed only because process had already exited). Content GDB differences recorded (Filter Properties=FTruck *, PitStopStrategies, Max Vehicles 34 vs stock 28; missing PitOrder/NumberSharingPit/SettingsCopy/SettingsAI/grip keys) but E5 Velopark passed monitor/start-driving with Filter Properties=StockV8 * + converted BMW so that alone is not causal; no GDB parser/link to slot allocation proven. Confidence: high for crash mechanism and null data; root cause/writer open.
- **Status/next:** offline triage bounded stop for review; no binary patch, no package/config edit, no runtime launch. Next discriminating offline test: locate populator/allocator of the four slot objects and verify GDB/session race; future stock-session dump comparison only if a fresh runtime budget is explicitly granted.

### 2026-12-23 FT-R1 root-cause resolution (03c4ce9d; runtime load PASS)

The Formula Truck `hdvehicle.cp 3509` warning and static `0x51d61f` crash were
caused by two converter defects, not Formula-Truck physics values:
1. `text_convert.convert_hdv_to_hdc` used a global last-wins key map, so every
   HDV corner section received `[REARRIGHT]` values for duplicate keys
   (`SpinInertia`, `PushrodSpindle/Body`, `CamberRange`, pressure, spring/damper
   multipliers); fixed with section-aware transfer in `03c4ce9d`.
2. FT wheel/spindle GMTs are modeled around the local origin, while GTR2
   `AlignWheels`/suspension init reads the four wheel GTR2 mesh bounds centres
   as graphical wheel positions and moves physical bodies there. With all four
   centres near zero the suspension solve produced negative inertia
   (`-31617, 8432, -36887` at `0x44d424`) and huge positions. Converter now
   translates each corner's wheel/spindle GMTs by the `.sp` wheel vector
   (`_relocate_centered_wheel_gmt`).

Clean `vehicle_batch --family formula_truck --only FTruck2013` output
(26 cars, 0 errors, 1,303 meshes) installed in sandbox with no manual patches:
`Game::Restart`/`PlayerFile::Restart` 7 s, `VehGraphics::Init(...FC__DFOGACA.CAS)`,
0 inertia/material errors, 0 minidumps, DRIVE 3D render (99.97% nonblack,
48,151 colors), telemetry `F C: Djalma Fogaca #72` rpm 821.2 gear 0. Evidence
`../gtr2-project-archive/runtime-evidence/formula-truck-ft-r1-fixed-20261223/`.
Negative controls: `AlignWheels=0`, `AdjustSuspRates=1`, compact/`*10` HDC
`Inertia`, per-body spring/fuel edits did not fix the broken package; stock
`.sp` only masked the crash while collapsing wheel geometry. This is load/render
acceptance only (no full-lap / `LAP COMPLETE` claim).


## 2026-12-30 stock GTR2 archive-member traversal (static, scoped)

**Identity and method.** Read-only `objdump -h` and `objdump -d -Mintel
--start-address=... --stop-address=...` of
`../isimotor/GTR2Steam/GTR2.exe`, SHA-256
`0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`.
PE32 preferred image base is `0x400000`; `.text` VA `0x401000` maps to file
offset `0x400`, so the offsets below are `VA - 0x400c00`. These are static
preferred VAs, **not Wine live addresses**; rebase by the measured module base
before any runtime breakpoint. The prior archive-handle corruption trace
identified list `0xf3aec0` and compare fault `0x63cfec`; this pass follows
normal control flow without claiming a live duplicate-asset result.

| Function / operation | Preferred VA | RVA | File offset | Static observation |
|---|---:|---:|---:|---|
| Generic archive file-open path | `0x5d9e35` | `0x1d9e35` | `0x1d9235` | Gets first handle from list `0xf3aec0`; `0x5d9e4e` calls member-open on the current handle, `0x5d9e56-58` branches on nonnull to return stream at `0x5d9ca1`, else `0x5d9e5f` advances; after exhaustion tries second list `0xf3aed0` at `0x5d9e74`. |
| List first / next | `0x4bfa20` / `0x48b0b0` | `0x0bfa20` / `0x08b0b0` | `0x0bee20` / `0x08a4b0` | First reads list head `[ecx]`; next follows node `+4`. |
| Per-archive member-open | `0x5eced0` | `0x1eced0` | `0x1ec2d0` | Calls `0x5ecaf0`; on success uses saved member index `[archive+0x120]` to access the payload. |
| Per-archive member-name scan | `0x5ecaf0` | `0x1ecaf0` | `0x1ebef0` | Starts index `ebx=0`; at `0x5ecb70` walks 0x100-byte entries from `[archive+0x124]` up to count `[archive+0x114]`; `0x5ecb84` calls case-insensitive compare wrapper `0x63d0c9`; first equal branches at `0x5ecb8e` to `0x5ecbc6` and saves index at `[archive+0x120]`; no match returns `-2`. |
| Archive-handle insertion / list append | `0x5ed266` / `0x61d110` | `0x1ed266` / `0x21d110` | `0x1ec666` / `0x21c510` | Insertion calls list helper with the chosen list; helper writes new node to old tail at `0x61d159-5f`. |
| Prior name-compare fault | `0x63cfec` | `0x23cfec` | `0x23c3ec` | Case-insensitive comparison path, earlier corrupted-handle crash. |

**Conclusion and boundary.** For this generic file-open path, the first
matching member in the first matching archive *in list order* wins; the
archive list appends handles at its tail. This is high-confidence static
control-flow evidence. It does **not** yet prove that CAS `MASFile=` line order
equals insertion order, which of the two global lists a selected CAS uses,
or that image and mesh loaders both call this path. Thus the F1, Opala and
StockV8 divergent mounted duplicates remain ambiguous in the offline
auditor. Next discriminate CAS parser-to-insert call order and image/mesh
caller reachability, preferably with a controlled Wine A/B image probe; a
successful case must be scoped to the proven loader path and asset class.

**Bounded outward negative (same date).** `r2 -q -A -c 'axt @ 0x5ed1b0;
axt @ 0x5d9e35' -c q GTR2.exe` (19.8 s, read-only, relocs not applied)
returned more than 40 direct callers to the shared archive-insertion
function, including UI and graphics paths. `r2 -q -c 'izz~MASFile' -c q`
found no literal string. This does not identify the CAS parser or target
asset caller; do not promote the generic first-match rule to a CAS/image/
mesh rule on this xref evidence. Reconsider with a discriminating runtime
A/B or a scoped parser/caller trace, not another unfiltered xref expansion.

## 2026-12-23 GTR1 loader crashes localized (multi-stream flags, archive handles, shadow projector)

- **Mesh flags vs stream layout (`0x5e7036`):** `M-FPDriver2.gmt` template mesh flags
  `0x20004035` declare raw[7]/raw[8] extra streams (`0x04`/`0x20`); converted GTR1
  GMTs emitted only base+UV (64-byte packed) but preserved flags. GTR2 fixup read
  UV/index/material-tail as extra streams; model cleanup then dereferenced garbage
  `[esi+0x104]` (`0x3e283a4c` float word) at static `0x5e7036`. Normalizing flags
  to `0x20004011` (single UV stream) and emitting zero UV when absent removes it.
- **Archive handle list corruption (`0x63cfec`):** GTR2 global `0xf3aec0` list
  (24 nodes at crash) held archive handles; node 23 object (`0x176a01e0`) was
  overwritten with 16-byte float vertex rows, so `0x5ecaf0` read `[edi+0x114]`/
  `[edi+0x124]` from float data and `strcasecmp` (`0x63d0c9` tail-jump `0x63cfd0`)
  faulted on `edx=0x3f77526b`. Trigger: converter inflated every CAS with all
  sibling `.gtr` archives; removing redundant MASFile insertion (source CAS refs
  already rewritten) gave a 9-archive CAS and no crash.
- **Shadow projector (`0x5d53e1`):** GTR2 VehGen passes `ShadowObject=TRUE` through
  to `vehgen.scn`; scene load creates a shadow projector (`0x5e2a50 -> 0x601eb0`,
  shader names `L0SHADOWPROJECT` etc at 0x6ab1d0) and aborts with `Error creating
  projector for shadow caster %d` (0x6a9880) when the legacy boolean lacks the
  `(type,mode,w,h,texture)` tuple, leaving no `SLOT000` instance and crashing at
  `0x5d53e1` (`and [ecx],~2` with ecx=0). Rewriting to
  `(TRUE,SOLID,128,128,AmbientShadA.dds)` fixes scene load. Evidence
  `../gtr2-project-archive/runtime-evidence/gtr1-ferrari-550-runtime-load-20261223/`.

## 2026-12-24 Permanent root cause of static `0x51d61f` monitor-slot crash (`wheel[i].current_hat_triangle == NULL`)

- **Target identity / ASLR caveat:** Unpatched stock `GTR2.exe` SHA-256
  `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f` (3,541,504 B,
  PE ImageBase `0x400000`). Under Wine 11.22 new-WoW64, PE sections load at a
  randomized base (`runtime = PE_VA + delta`). All addresses below are static PE
  VAs (with file offsets in `.text`, `file_off = PE_VA - 0x400c00`). Disassembled
  with Capstone (`CS_ARCH_X86`, `CS_MODE_32`).
- **Previously unlocated writer found (`0x57f97e` inside `0x57f930`):** Earlier
  2026-12-18 triage found no direct store to displacement `0x4010` because the
  writer indexes relative to each wheel sub-struct (`base = driver + 0x3f24 +
  i*0xfc`, field `+0xec`, so `0x3f24 + 0xec == 0x4010` for wheel 0, `0x410c` for
  wheel 1, `0x4208` for wheel 2, `0x4304` for wheel 3).
  - Caller loop `0x5812ac` iterates 4 wheels (`stride 0xfc`) calling `0x57f930`.
  - Inside `0x57f930`:
    - `0x57f95a` (`file 0x17ed5a`): `mov ecx, 0x948b70` (global `HATManager`,
      same singleton as §4 HAT builder).
    - `0x57f977` (`file 0x17ed77`): `call 0x45dec0` (`HATManager::Query(pos)`).
    - `0x57f97e` (`file 0x17ed7e`): `mov [esi + 0xec], eax` — **stores returned
      HAT triangle/surface record pointer into `wheel[i].current_hat_triangle`
      (`driver + 0x4010 + i*0xfc`).**
    - `0x57f984..0x57f986`: `test eax, eax; je 0x57faa2` — if `0x45dec0` returns
      `NULL`, the slot remains `0` and terrain feedback is skipped.
    - `0x57f98f`: `mov edi, [eax + 0x54]` — dereferences `hat_tri->tdf_surface_ptr`:
      - `+0x00`: `char*` terrain surface name (read by `0x51d622`)
      - `+0x14`: `f32` bump amplitude (`0x57f9d6`)
      - `+0x18`: `f32` bump wavelength (`0x57f999`)
      - `+0x2c`: `u32` surface type enum (`0x466626`: `sub 0x12; cmp 5`)
      - `+0x5c`: `u8` illegal/off-track surface flag (`0x527d9b`)
- **HAT lookup `0x45dec0` (`file 0x5d2c0`) → `0x45de40` (`file 0x5d240`):**
  - `0x45de4b..0x45de60`: checks cached `[query+0x30]` triangle (`cmp [ecx+0x58],0`,
    point-in-tri helper `0x45c060`).
  - `0x45de62..0x45deab`: clears `[query+0x30]=0`, maps wheel `(x, z)` into the
    32×32 HAT grid (`ix = floor((x - grid_min_x) * inv_dx)`, `iz = floor((z -
    grid_min_z) * inv_dz)`, bucket `((ix << 5) + iz) & 0x3ff` at `[edi + idx*4 +
    0x28]`), and walks the cell's triangle list via `0x45c920` to populate
    `[query+0x30]`. If no `HATTarget=True` triangle lies beneath the wheel,
    `0x45de40`/`0x45dec0` returns `NULL`.
- **Crash mechanism:** Unlike `0x4665f3` and `0x527d8a` (which guard null),
  monitor UI update `0x51d550` reads `edx = [driver + 0x4010 + i*0xfc]` and
  unconditionally dereferences `[edx + 0x54]` at `0x51d61f` (`0xc0000005` read
  `0x54`). Any condition that places any wheel of the watched car off/below all
  `HATTarget=True` triangles leaves `[driver+0x4010+i*0xfc] == 0` and triggers
  `0x51d61f`.
- **Unified explanation of all four observed `0x51d61f` failures (verified offline):**
  1. **Formula Truck `FT-R1` (resolved `03c4ce9d`):** origin-centered wheel GMTs
     + `AlignWheels=1` collapsed wheel centers → negative inertia + displaced
     wheels (`y = -50/+31 m`) off the HAT.
  2. **GTR1 NGT `Ferrari_360` (`052_SIM_NGT_FERRARI_360.CAR` on stock Anderstorp):**
     exact same defect class — `360ngt_Pirelli.hdc` has `AlignWheels=1` and
     `FrontWheelTrack=0.0 / RearWheelTrack=0.0 / LeftWheelBase=0.0 /
     RightWheelBase=0.0` while `Ferrari_360_wheels.gtr` wheel GMTs are
     origin-centered `(-0.005, 0.000, 0.000)`. Passing `022_ARC_GT_F550.car`
     used `Arcade_550.hdc` with explicit non-zero `1.690 / 2.500` (SIM `BMS550.hdc`
     also has `0.0` and shares the risk).
  3. **rFactor 1 `Essington` (`rf1_essington_fixed6`):** exact vertical
     ray-triangle check across all 87,582 `HATTarget=True` triangles shows
     `Team0.GarPos0 (-114.19, -0.52, -20.64)` and `Team31.GarPos0 (285.72, -0.52,
     -20.51)` have **zero** `HATTarget=True` triangles at/below `y = -0.52`
     (`track135.gmt` ends at `z = -19.9`, 0.74 m short; all hits at `Team0` are
     `pbuildaa10.gmt`'s roof/balcony overhead at `y = +2.34..+6.17 m`; 26/32
     other teams do have a floor below `y`). By contrast, both passing AMS
     Velopark and SCE Goiania have a `HATTarget=True` floor beneath `Team0.GarPos0`.
  4. **F1 2002 Hungary minimal GDB (resolved `61d6dfd3`) / FT-R2 CampoGrande:**
     missing/mismatched `PitOrder` assigned `JMB360` to an unfloored garage slot.
- **Confidence / open:** High confidence (exact disassembly + controlled raycast
  evidence across passing vs failing tracks and cars). Open verification:
  confirm runtime PASS on Essington after projecting unfloored `GarPos` onto the
  nearest `HATTarget=True` floor and on GTR1 `052_SIM_NGT_FERRARI_360.CAR` after
  applying centered-wheel relocation / `.sp` track/wheelbase fallback.

## 2026-12-27 Kroger_200 × NSR #105 live query capture (partial discriminator)

- **Target/runtime:** stock `GTR2.exe`, SHA-256
  `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`, PE
  ImageBase `0x400000`; Wine 11.22 standalone full-copy sandbox, NVIDIA `:82`.
  Per-run ASLR bases and rebased addresses are in the archived GDB logs. Query
  capture preregistrations and raw outputs:
  `../gtr2-project-archive/runtime-evidence/kroger-query-capture-20261227/`.
- **Static call-site correction:** the first preregistration instrumented
  `0x57f977`/`0x57f984`, but neither address was hit in either matched run.
  Reinspection of stock `.text` with `objdump -d -Mintel` shows a separate
  call/store sequence at static PE VAs `0x580537` and `0x58053c` (file offsets
  `0x17f937` and `0x17f93c`, using `.text` start VA `0x400c00`):
  `call 0x45dec0` then `mov [esi+0xec],eax`; `0x580542` tests EAX. The query
  and store match the same `HATManager::Query` / per-wheel slot pattern, but
  the observed execution has not yet established which call site feeds the
  faulting reader slot on every update.
- **Matched v2 reader observations:** same Kroger package and session controls;
  the retained Ferrari car run passed Level 5 (`restart=true`, 0 dumps, 29.32%
  nonblack drive view). Its reader breakpoint at `0x51d61f` observed
  `edx=0x95b8298` (non-null). The NSR #105 run reached restart and failed at
  `0x51d61f`; its reader observed `edx=nil`. Both v2 logs show no hit at either
  registered query/store breakpoint. These are reader-state observations, not
  query-return evidence.
- **v3 debugger-perturbed attempt:** rebased query entry breakpoint for
  `0x580537` fired on the Ferrari control and read first query argument
  `(0.0000, 2.7603, 0.0000)`. Automatic debugger resume then raised an access
  violation at the breakpoint address `0xdc0537` before `PlayerFile::Restart`.
  Do not count this as a Ferrari game failure or a query result; the trace is
  inconclusive beyond proving this call site executes.
- **v4 one-shot NSR result:** a one-shot breakpoint at post-call/store
  `0x58053c` captured `esi=0xc82cc4`, `eax=nil`, and `[esi+0xec]=nil`; GDB
  detached immediately. The harness then reached `PlayerFile::Restart` and
  reproduced the normal `0x51d61f` crash, with no CUBE errors. This proves one
  wheel-query call in the NSR-run scene returned NULL and stored NULL. It does
  not prove that the query belonged to the selected NSR player: the caller
  iterates vehicles and four wheel records. Static disassembly at `0x5812ac`
  initializes `edi = [esi+0x3f14]`, calls `0x57f930` four times, and increments
  `edi` by `0xfc`; `0x57f930` uses that wheel record as its `esi`, and stores
  the result at `[wheel+0xec]`. The reader loop at `0x51d5fe..0x51d669` starts
  from `[driver+0x4010]`, advances the slot pointer by `0xfc`, and reads four
  wheel records. For the captured query pointer to identify the crash reader's
  first slot, its parent base (`0xc82cc4 - 0x3f24 = 0xc78da0`) should match the
  reader driver base (`0xa446b0 - 0x4010 = 0xa406a0`); these observed pointers
  differ. Because the capture stopped at the first query in the loop, it may
  belong to another vehicle. The failing player's exact query and coordinates
  remain uncaptured. The Ferrari control was not captured at this corrected
  post-call site.
- **Conclusion / next discriminator:** one null query/store is proven in the
  NSR-run scene, but it may be another vehicle and is not yet tied to the
  faulting player slot. Do not claim a player-wheel miss or a geometric cause
  from this sample. Next capture must establish selected-player identity and
  wheel index, either by a safe trace across all four calls for that driver or
  matching the query parent pointer to the reader driver's structure. Then
  compare the actual world `(x,z)` against Kroger HAT triangles; do not repeat
  static GarPos/HDC swaps. No new converter code or game binary changes were
  made.

### 2026-12-27 next-capture refinement: correlate all query parents in-run

Inspection of the retained `nsr-105-v4/capture.gdb` confirms it sets a
one-shot hardware breakpoint at the post-call store (`0x8c053c` for that
run), prints `esi`, `eax`, and `[esi+0xec]`, then detaches and quits. It was
intentionally safe, but cannot identify which driver/wheel produced the NULL
because it records only the first query. The earlier `nsr-105` script does
not fill this gap: its old `0x57f977/0x57f984` breakpoints did not execute.

For the next registered capture, derive runtime breakpoint addresses from the
loaded module base and use the post-call site to log a bounded sequence of
`esi`, `esi-0x3f24` (query-parent candidate), `eax`, and `[esi+0xec]` on every
query. At the reader breakpoint, log `edi` and `edi-0x4010` (reader-parent
candidate), then detach/quit as soon as the comparison is possible. Compare
the two parent values within that same process; do not reuse absolute pointers
from the earlier run. A parent match identifies the query record associated
with the faulting reader, without assuming the first vehicle or wheel is the
selected player. If a
matching parent is found, a subsequent capture can add the corresponding
query coordinates and compare that wheel against the exact Kroger HAT. This
script design is untested and should remain bounded so debugger overhead does
not turn into a runtime result.

### 2026-12-27 GDB correlation helper rejected after auto-resume fault

The first v5 Ferrari condition used the helper that logged up to 512 query
calls and automatically continued after each hardware breakpoint. `/proc` map
rebasing yielded the 32-bit GTR2 runtime image base `0x600000`; GDB accepted
breakpoints at `0x78053c` (static PE VA `0x58053c`) and `0x71d61f` (static PE
VA `0x51d61f`). On the first query, GDB logged wheel pointer `0xb42cc4`,
candidate parent `0xb3eda0`, and NULL result/store; auto-resume then caused an
access violation at `0x78053c` before `PlayerFile::Restart`. The runner parsed
one minidump and classified the run FAIL, but this is debugger perturbation,
not a game result. Evidence:
`../gtr2-project-archive/runtime-evidence/kroger-query-capture-20261227/
ferrari-control-v5/`.

Retired `tools/kroger_hat_query_capture.gdb` rather than reuse the unsafe
auto-resume loop. The v4 immediate-detach method remains the only demonstrated
safe query capture, but its first-query pointer did not match the faulting
reader parent. A new strategy must identify the selected driver's wheel
before or at a single query breakpoint without auto-resuming through repeated
hardware breakpoints. V5 is closed inconclusive after the Ferrari condition;
the NSR condition was not run and must not be counted as spent. Runtime
question remains open.

### 2026-12-27 distinction between general query and wheel-query call sites

Re-read the same stock binary disassembly (SHA-256
`0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`, PE
ImageBase `0x400000`) after v5. The GTR2 executable has two distinct
`HATManager::Query` call/store paths:

- `0x580537` calls `0x45dec0`; `0x58053c` begins `mov [esi+0xec],eax`.
  The v4 NULL query came from this path, but its reconstructed object parent
  differed from the faulting reader parent.
- The per-vehicle updater at `0x581170` runs a four-wheel loop at
  `0x5812ac..0x5812d3`: it sets `edi=esi+0x3f14`, calls `0x57f930`, and adds
  `0xfc` per record. `0x57f930` copies `ecx` (the wheel-record pointer) to
  `esi`, calls `0x45dec0` at `0x57f977`, stores `eax` at `[esi+0xec]` at
  `0x57f97e`, and tests the result. File offsets are respectively
  `0x17ed77` and `0x17ed7e` (PE `.text` start VA `0x400c00`). The updater is
  called from `0x58c08f` within a count-controlled loop.

This makes `0x57f977/0x57f97e` the stronger static candidate for the four
wheel-record updates; it does not prove this caller executes before the
`0x51d61f` reader in the failing session. The v2 hardware breakpoints at
these addresses were correctly rebased (`0xecf977/0xecf984` and
`0xddf977/0xddf984`) but produced no hits, so do not reinterpret those runs as
evidence that the loop ran. The v5 AV at `0x58053c` was an auto-resume debugger
fault, not evidence about the wheel updater. Next capture should first verify
whether `0x581170`/`0x57f977` executes, using a single-shot immediate-detach
breakpoint or a non-auto-resuming method; correlate its wheel record to the
reader only if both are observed in the same process. Runtime identity and
query outcome remain unresolved.

### 2026-12-27 Kroger v6 one-shot capture and PE map-rebase failure

V6 was preregistered for one Ferrari control and one NSR #105 condition, with
one-shot breakpoints at the wheel store `0x57f97e` and monitor reader
`0x51d61f`; the first hit detached immediately. Both conditions were spent
once and the registration is closed. Raw evidence is under
`../gtr2-project-archive/runtime-evidence/kroger-query-capture-20261227/`.

- **Ferrari control:** Level 5 PASS, 45.3 s, `PlayerFile::Restart`, zero dumps
  and CUBE errors. The reader breakpoint fired with
  `edi=0xbf46b0`, reconstructed parent candidate `0xbf06a0`, and a non-null
  `edx`/slot value `0xf183408`. The wheel-store breakpoint did not fire before
  the reader. This is a valid reader-state observation, not proof the wheel
  updater never ran.
- **NSR #105:** expected Level 5 failure reproduced after restart at static
  `0x51d61f` (one dump; zero CUBE errors). The GDB wrapper reported base
  `0xbe0000`, while the parsed minidump module list reports GTR2 base
  `0x230000` and fault RVA `0x11d61f`. GDB's rebased breakpoints therefore
  missed; this run provides no evidence about wheel-updater reachability or
  slot contents at the breakpoint.
- **Cause of invalid breakpoint addresses:** the temporary wrapper selected
  `min(mapping_start - file_offset)` over every `/proc/<pid>/maps` row whose
  pathname contained `GTR2.exe`. That arithmetic assumes file offsets equal
  PE RVAs, which is false across PE sections. The mismatch identifies a
  capture-address calculation defect; it does not invalidate the independent
  minidump crash RVA or establish why the map rows produced `0xbe0000`.
  Future capture must derive the image base from a verified PE mapping using
  section `PointerToRawData`/`VirtualAddress`, or another source independently
  cross-checked against the minidump module list. No retry is allowed under
  closed v6; a future attempt needs fresh registration and a corrected,
  validated resolver.

V6 does not close the HAT-query hypothesis. The v4 NULL came from the distinct
general query/store at `0x58053c` and its reconstructed parent differed from
the crash reader; v6 did not capture the NSR wheel updater. Preserve the
matched-pass/non-null Ferrari reader observation, but continue the project
breadth queue while this runtime branch awaits a sound rebase method.

## 2026-12-24 Root cause of `VidMan::Init()` static `0x616146` crash (`tier_count > gfx.gtr Pass(0) stages`)

- **Target identity / ASLR caveat:** Unpatched stock `GTR2.exe` SHA-256
  `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f` (3,541,504 B,
  PE ImageBase `0x400000`). In RaceRoom 2 `Imola_2008` Attempt 3 (`a3_crash_report.json`),
  `GTR2.exe` loaded at base `0x110000`; exception `0xC0000005` read `0xD8` occurred at
  runtime `0x326146` = RVA `0x216146` = static PE VA `0x616146` (`file 0x215546`).
- **Exact call chain & disassembly (`0x615ed0..0x6161ce`, Capstone `i386`):**
  - `0x615ed0..0x6160b9` (**DX9 → DX8 → DX7 → fallback shader selection cascade**,
    verified 2026-12-24): tries level 2 (`t3`, skipping hardcoded sentinel
    `0x6ab254` `"L2USEVERTEXPIXEL"`), then level 1 (`t2`, skipping `0x6ab270`
    `"L1USEVERTEXONLY"`), then level 0 (`t1`, skipping `0x6a9858`
    `"L0NOLIGHTING"`). Any shader name absent from `gfx.gtr` returns `NULL`
    from `vtable+0x278` and cascades down to the next lower level; if none
    match, `0x616079..0x6160b3` selects `L0BUMPT0` (`0x6ab1f8`) or
    `L0DIFFUSET0` (`0x6a9f00`) and forces `t1_start = 0, t1_count = 1`,
    `[mat + 0xfc] = 1`. This proves why unknown Reiza L2 shaders (`TERRAINV2*`,
    `GRASSSHADER`, etc.) do not crash GTR2: they cascade safely to their
    defined L1 diffuse shader (`L1DIFFUSET0` cap=1 / `L1DIFFUSET0XT1` cap=2).
  - `0x6160b3`: stores active DX shader level (`1`=DX7/L0, `2`=DX8/L1, `3`=DX9/L2)
    into `[mat + 0xfc]` (`esi` = `MaterialInstance`, `esi+4` = GMT `Material`,
    `esi+0x58` = `Shader/GFX` object).
  - `0x616102`: `0x5fa040(ecx=[esi+0x58], pass=0)` fetches shader `Pass=(0)`.
  - `0x616114` / `0x616120`: calls `0x5e53c0(ecx=[esi+4], arg=0x63)` and
    `0x5e5450(ecx=[esi+4], arg=0x63)`. Both helpers test `cmp eax, 0x63` and, when
    equal, load `eax = [ecx + 0xfc]` (active DX level): for DX9 (`3`), `0x5e53c0`
    returns `[ecx + 0x320]` (`t3_start`) into `edi`, and `0x5e5450` returns
    `[ecx + 0x324]` (`t3_count`) into `eax`.
  - Loop `0x616134..0x6161c0` iterates `ebx = 0 .. tier_count - 1` (`edi = tier_start .. tier_start + tier_count - 1`):
    - `0x61613a`: `eax = pass0 = 0x5fa040([esi+0x58], 0)`
    - `0x616141`: `eax = stage_ebx = 0x5f7d10(pass0, ebx)` (`cmp ebx, 7; ja null; mov eax, [ecx + ebx*4 + 0x158]`)
    - **`0x616146`: `mov eax, [eax + 0xd8]` — UNGUARDED NULL DEREF (`0xC0000005` read `0xD8`) whenever `ebx >= pass0->stage_count` (slot `[pass0 + 0x158 + ebx*4] == NULL`)!**
    - Copies `[stage_ebx + 0xd8/+0xdc/+0xe0]` into `mat->GetTexture(edi)` (`0x5e5260`) at `+0x8c/+0x90/+0x94`.
- **Invariant & stock control (verified offline):** Every GMT material's active
  tier must satisfy **`tier_count <= gfx_pass0_stages[shader_name]`** (and
  `tier_start + tier_count <= tex_count`). Parsing all 115 `ShaderName=` blocks
  in stock GTR2 `gfx.gtr` (`BUMPMAP.GFX`, `DIFFUSE.GFX`, `CUBEMAP.GFX`,
  `SPECULAR.GFX`, `SHADOW.GFX`, `REFLECT.GFX`) and scanning stock GTR2
  `Anderstorp.gtr`, `Barcelona.gtr`, and `Monza.gtr` yields **0** violations
  (`0` over-stage materials).
- **Exact RaceRoom 2 `Imola_2008` trigger (verified offline across all 1,592 GMTs):**
  - Stock GTR2 `BUMPMAP.GFX::L2BumpSpecMapT0` `Pass=(0)` defines **5** stages
    (`0: DiffuseMap`, `1: SpecularMap`, `2: BumpMap`, `3: Math`, `4: Math`).
  - Source RaceRoom 2 `L2BUMPSPECMAPT0SHADOW` (e.g. `RMBL01.gmt` `RMBL01_BAKE`)
    has **`t3 = (7, 6)`** — **6** stages (`7: CURB_01.DDS`, `8: CURB_01S.DDS`,
    `9: CURB_01N.DDS`, `10: BAKE_IMOLA_COMPLETEMAP.DDS`, `11: MATH`, `12: MATH`).
  - `raceroom_to_gtr2.apply_stage_name_remaps()` renamed `L2BUMPSPECMAPT0SHADOW`
    → `L2BUMPSPECMAPT0` on **139 materials** across `rr2_imola_fixed_south`
    without clamping `t3_count` from `6` to `5`. At `ebx = 5`, `0x5f7d10(pass0, 5)`
    returns `NULL` and `0x616146` faults reading `0xD8`. **Zero other materials**
    across all 1,592 Imola GMTs exceed their `gfx.gtr` `Pass=(0)` stage count.
- **Zero-resize converter fix & broader payoff:** When remapping
  `L2BUMPSPECMAPT0SHADOW` (`t3_count == 6`) → `L2BUMPSPECMAPT0` (5 stages), swap
  172-byte texture slot `t3_start + 3` (extra shadow/bake map) with trailing slot
  `t3_start + 5` (`MATH`) so active slots `0..4` match stock `[Diffuse, Specular,
  Bump, MATH, MATH]`, and clamp `t3_count` to `5` (leaving `tex_count` and all
  GMT byte offsets unchanged; `0x616134` reads only `t3_start..t3_start+4`).
  Checking `gsc_stage_compat.STAGE_COMPAT_MAP` confirmed **0** existing over-stage
  entries, and the same in-place `tier_count` clamping unlocks the 14 currently
  `UNMAPPABLE_STAGE_NAMES` (`TERRAINV2E` etc., `t3_count=7`, 2,192 materials
  across 24/26 Formula Truck layouts).
- **Confidence / open:** Very high confidence (exact faulting instruction, exact
  register/offset match `0xD8`, zero-violation stock control, single 139-material
  anomaly class in all 1,592 GMTs). Open: verify runtime PASS on Imola Attempt 4.

## 2026-12-24 `HATManager::Build` (`0x45dfd0`) strict `specialfx.tec` prefix filter (`0x54e0a0` / `0x54d780`)

- **Target identity:** Unpatched stock `GTR2.exe` SHA-256 `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`, PE ImageBase `0x400000`.
- **Exact disassembly (`0x45e0df..0x45e16a`, `0x54e0a0..0x54e102`, `0x54d780..0x54d7f6`):**
  - Inside `HATManager::Build` (`0x45dfd0`), for every triangle of every `HATTarget=True` mesh:
    - `0x45e0df`: `call 0x5e7fd0` gets the triangle's `Material*`; `0x45e0e4`: `edi = [eax+4]` (material name string).
    - `0x45e123..0x45e129`: `TDF::FindSurfaceIndex(0xb6ad08, mat_name)` (`0x54e0a0`) uppercases `mat_name` and loops over all loaded `specialfx.tec` surface entries (`stride 0x68`) calling `Surface::MatchesMaterial` (`0x54d780`).
    - `0x54d7ab..0x54d7cc`: `0x54d780` tokenizes `Materials=` on `", "` (`0x63eed8`), calls `strstr(mat_upper, token)` (`0x63b240`), and checks **`cmp eax, esi; je match`** — a **strict prefix match** (`mat_upper.startswith(token)`). If no token matches, `0x54e0a0` returns `-1` and `TDF::GetSurfacePtr` (`0x54abb0`) returns `NULL`.
    - **`0x45e168..0x45e16a`: `test edi, edi; je 0x45e35f` — SILENTLY DROPS THE ENTIRE TRIANGLE FROM THE `.hat` FILE whenever `TDF::GetSurfacePtr` returns `NULL`!**
- **Impact (100% separation across passing vs failing `0x51d61f` tracks):**
  - Passing tracks (`Anderstorp` `ROADCONC1`, `AMS Velopark` `ROADF`, `SCE Goiania` `CONCRETEFLOORPB`): 100% of `GarPos0` and `PitPos` sit on TDF-valid materials.
  - Failing `rF1 Essington`: 32/32 `GarPos0` sat on `pbuildaa*.gmt` (`PBUILDA`, non-TDF) AND 32/32 `PitPos` sat on `track131..135.gmt` (`XXXCMWLA`, non-TDF) — so earlier `21cb64c5` projecting `GarPos0` to `PitPos` would STILL have had zero HAT triangles beneath the wheels!
  - Failing `Formula Truck CampoGrande` (`FT-R2` Attempt 2): 28/28 `GarPos0` sat on `pbuild_floor.gmt` (`PBUILD_CEMENT_DARK`, non-TDF), dropping all 28 garage floors from `CampoGrande.hat`.
  - **Universal fix:** `_ensure_hat_floor_tdf_prefixes()` in `track_to_gtr2.py` prefixes non-TDF `HATTarget=True` floor material names in place (within the 64-byte slot) with their matching stock `specialfx.tec` prefix (`CONC_`, `ROAD_`, `MARBLES_`, etc.), followed by general TDF-aware 4-wheel `GarPos` floor auditing/projection.

## 2026-12-24 `AnimationLoader::ParseObject` (`0x4080c7..0x408209`) infinite loop on `.ani` without trailing newline (`0x5d9ee0`)

- **Target identity:** Unpatched stock `GTR2.exe` SHA-256 `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`, PE ImageBase `0x400000`.
- **Exact disassembly (`0x5d9ee0..0x5d9f32` and `0x4080c7..0x408209`):**
  - Right after `OnScreen::Init()` (`0x4ed800`), `Game::Init()` calls `AnimationLoader::Load` (`0x408670`), which opens `<track>.ani` (logging `AnimationLoader.cpp 46: Could not open %s` only when absent).
  - `TextFile::NextLine` (`0x5d9ee0`) copies bytes until `0x0a` (`\n`). If `pos >= len` before seeing `0x0a`, `0x5d9f12` sets `[esi] = 3` (EOF), and `0x5d9f21: cmp dword ptr [esi], 3; je 0x5d9f2f` **skips token classification (`0x5d9060`) and returns `3` (EOF) instead of `1` (`}`)** even when the final line contains `}`!
  - Inside `AnimationLoader::ParseObject` (`0x407fe0`), the block loop ends at **`0x408202: call 0x5d9ee0; 0x408207: cmp eax, 1; 0x408209: jne 0x4080e0`** — it **never checks for `eax == 3` (EOF)** (unlike `0x5d9fd0` which checks `cmp eax, 3`).
  - **Trigger in RaceRoom 2 `Imola_2008`:** `2008_Imola.ani` (3,907 B) ends with byte `0x7d` (`}`) and **NO trailing `\n`**, causing `AnimationLoader::ParseObject` to spin forever immediately after `OnScreen::Init()` (explaining why Attempts 4, 6, and 8 all stopped at `OnScreen::Init()` with 0 CUBE errors, 0 minidumps, and no `Could not open 2008_Imola.ani` line!).
  - **Universal fix:** ensure all converted/copied track `.ani` (and `.trk`/`.gdb`/`.aiw`/`.cam`) text files end with `\r\n` (`0x0d 0x0a`).

## 2026-12-26 MTS-family `0x5e7036` / `HeapFree` root cause (`0x20004035` template flags)

- **Identical faulting instruction & value across NT2004 + NSR:** both `nt2004-car-anderstorp-20261226` (base `0xd20000`) and `nsr_cts105_tyr_smoke` (base `0xff0000`) faulted at static PE VA `0x5e7036` (`mov 0xe0(%eax,%edi,1),%ebx` with `edi=0`, `eax=0xbe10fb9e`, AV read `0xbe10fc7e`).
- **Source of `0xbe10fb9e`:** IEEE-754 float `-0.1415848433971405`, located verbatim at offset `0x22e0` inside converted `NASCAR.gmt` (`cdb.gtr` in NT2004, `2004_CTS_Common.gtr` in NSR; also `DODGVD.gmt`, `SHADCAST.gmt`, `CTS.gmt`).
- **Root cause (same class as GTR1 `F550_STEERINGWHEEL_B`, 2026-12-23):** `mts_format.cube_scene_to_gtr2_gmt()` copied `record[1]` verbatim from template `M-FPDriver2.gmt` (`0x20004035`, declaring extra `raw[7]`/`raw[8]` streams) while emitting only a single UV stream. Scanning converted archives confirmed 100% of meshes carried `0x20004035`: NT2004 391/391, NSR 218/218, F1 2001 1,830/1,830.
- **Fix (`24cec377`):** `record[1] = (record[1] & ~0x2F) | 0x11` in `mts_format.cube_scene_to_gtr2_gmt()` (matching `vrl_to_gmt.build_gmt`).
- **Verified runtime effect (NVIDIA `:82`, 2026-12-26):**
  - NT2004 Chevy `Aarons99.car`: `0x5e7036` eliminated → `Error loading global material COLLISION` (`0x6259f0`).
  - NSR 2004 CTS car 105: `0x5e7036` eliminated → `Error loading global material COLLISION` (`0x6259f0`).
  - F1 2001 Arrows `Bo14gpxa.car`: `ntdll HeapFree` (`0x5d68d0`) eliminated → `Error loading global material CARBONFBR` (`0x5d53e1`).
- **Residual discovered:** `NASCAR.gmt`/`SHADCAST.gmt` `COLLISION` material retains leftover template texture `DRIVER_ARMS_BUMP2.DDS` alongside absent `BLACK.BMP`/`SPEC.BMP` because `mts_format.build_material_tail()` only overwrites slots for which source textures exist.

## 2026-12-27 ATLN4 global-material error xref and BMP diagnostic boundary

- **Target / method:** the same unpatched stock `GTR2.exe` identified above
  (SHA-256 `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`,
  PE32 ImageBase `0x400000`). Rechecked with GNU `objdump -x`,
  `objdump -d -Mintel --start-address=0x5ea600 --stop-address=0x5ea730`, and
  `strings -a -t x`. `.text` maps VMA `0x401000` to file `0x400`; `.rdata`
  maps VMA `0x66b000` to file `0x26a400`.
- **Verified static facts:** in the handler near PE VA `0x5ea6d4`, the code
  loads the material object from the current entry at `entry+4`, then its name
  pointer at object `+4`, formats it with `"Error loading global material %s"`,
  and returns `-1`. The string is at PE VA `0x6a9e5c` (RVA `0x2a9e5c`, file
  offset `0x2a925c`). The formatting call operand at `0x5ea6e9` is RVA
  `0x1ea6e9`, file offset `0x1e9ae9`. The adjacent path at `0x5ea692` obtains
  the entry material object and calls getter `0x5e55e0` with selector `0x63`.
  These are static PE addresses; a runtime breakpoint must use the current
  module base plus RVA, never the preferred image base as a loaded address.
- **Runtime relation, limited inference:** ATLN4 package-only condition A
  logged this global-material error for `AMBC`; a fresh condition with the
  reconstructed `AMBC.BMP` loose in the track folder removed that error and
  reached `PlayerFile::Restart`. The intervention ties the AMBC file
  availability to the observed failure. It does **not** prove that this
  particular static handler was reached in the Wine run, that the archive
  member was or was not queried, or that the global-material failure is
  exclusively a bitmap lookup failure. `+file` showed successful opening of
  `ATLNMAP.gtr` and failed loose probes for `AMBC.BMP` in A; it did not expose
  archive-member lookup. The loose-file run's saved frame did not show track
  surface, so BMP rendering/fidelity remains unknown. Evidence:
  `../gtr2-project-archive/runtime-evidence/atln4-bmp-runtime-20261227/`.

## 2026-12-26 Raw F1 2001 `.bmp` payloads & `M-FPDriver2` template slots (`Error loading global material`)

- **Offline audit of MTS car material tails (`NT2004` 359, `NSR` 149, `F1 2001` 925 = 1,433/1,433 mats):** 100% carried an empty 4th stage (`''`) and stale `DRIVER_ARMS_BUMP2.DDS` (plus `DRIVER_ARMS_MASK.DDS` in 1,198 and `DRIVER_ARMS.DDS` in 346) because `race07_vehicle_to_gtr2.py:2165` called `track_to_gtr2._convert_member_bytes()` without `vrl_template`, falling back to `M-FPDriver2.gmt`.
- **Controlling experiment (`F1 2001 Arrows` `cdb.gtr` → `XCORNERL1S.GMT`):** eliminating empty stages and `DRIVER_ARMS_*.DDS` alone did **not** clear `Error loading global material CARBONFBR`.
- **Root cause found:** `CARBFBM.BMP` (12,304 B = `64x64x3+16`) and `BKA.BMP` (98,320 B = `256x128x3+16`) were raw 16-byte-header F1 2001 RGB payloads, **not** Windows `BM` BMPs. `mas_tool.f12001_texture_to_bmp()` existed in the repo but was only wired into `mas_tool.py --as-bmp`, never into `track_to_gtr2.convert_mas()`.
- **Fixes & verified runtime results (NVIDIA `:82`, 2026-12-26):**
  - `506a010d`: `track_to_gtr2._decode_raw_bmp_member()` called in both serial and parallel paths of `convert_mas()`.
  - `81c8c77c`: `track_to_gtr2._convert_member_bytes()` prefers clean 1-slot `L2DIFFUSET0` `XCORNERL1S.GMT` (`0x20004011`, zero empty stages) for CUBE MTS meshes.
  - **F1 2001 `Austria` (266 decoded BMPs):** `BKA` and `BKAA` completely eliminated → `PlayerFile::Restart=True`, 0 CUBE/material errors, fresh `Austria.hat` (280,541 B), then separate `0x51d61f` (both NGT 360 and GT 550).
  - **F1 2001 `Arrows Bo14gpxa.car` (414/414 GMTs on `XCORNERL1S.GMT` + 127 decoded BMPs):** `CARBONFBR` and `ARRBODY` (`0x5d53e1`) completely eliminated → **0 minidumps, 0 CUBE errors**; menu timed out at `Options::Setup()` with `No compounds found in generic.tyr`.

## 2026-12-27 PE-section-aware watchpoint rebasing (offline implementation)

- **Target:** stock GTR2 PE32, preferred image base `0x400000`; known executable
  identity is SHA-256 `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`
  (3,541,504 bytes), as indexed above. The v6 NSR #105 dump independently
  reports loaded base `0x230000` and fault RVA `0x11d61f`.
- **Prior defect:** `tools/gtr2_write_watch.py:image_base_from_maps()` chose the
  first mapping start; the temporary v6 wrapper instead minimized
  `mapping_start-file_offset`. Both ignore PE section RVA/raw-offset
  correspondence; the latter gave `0xbe0000`, so breakpoints at `0xd5f97e` and
  `0xcfd61f` missed.
- **Change:** parse PE32 headers and section raw-pointer/size/virtual-address
  tuples, then derive a candidate base from each matching file-backed map row.
  Header mappings are considered separately. Conflicting or absent page-aligned
  candidates now fail closed instead of arming a guessed address.
- **Verification:** a preserved runtime-sandbox `GTR2.exe` readback is
  3,541,504 bytes, SHA-256
  `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`, PE32
  preferred base `0x400000`, `SizeOfHeaders=0x400`, and five raw-backed
  sections. Generated synthetic map rows from that real section table resolve
  to `0x230000`, matching the v6 dump's module-list base; the two-section
  fixture and conflict-rejection test also pass. `tests.test_gtr2_write_watch`
  passes 7/7. This still does **not** validate the resolver against v6's real
  process mappings, because those `/proc/<pid>/maps` rows were not archived.
  No runtime was launched. Require a fresh registration that archives map rows
  and compares the resolver result with that run's minidump module list before
  breakpoints are armed.

## 2026-12-27 reusable Kroger capture preparation (offline only)

- **Purpose:** make the next registered capture preserve its process-map evidence
  and use the PE-aware base without embedding a guessed address in the GDB file.
- **Implementation:** `tools/prepare_kroger_gdb_capture.py` reads the live
  process's `/proc/<pid>/maps`, requires one readable mapped `GTR2.exe`, checks
  its exact stock hash and byte count, and calls the PE-section resolver above.
  It writes the raw map rows, a GDB script with the derived base, and JSON
  metadata with hashes for both evidence files. It never launches or attaches.
  The script template is `tools/kroger_hat_wheel_oneshot.gdb`; its one
  `@IMAGE_BASE@` token must be replaced during preparation.
- **Verification:** offline fixture tests cover base substitution, executable
  identity rejection, and malformed templates. Together with the resolver
  suite, `python3 -m unittest tests.test_gtr2_write_watch
  tests.test_prepare_kroger_gdb_capture -v` passes **9/9**. No process maps
  were captured and no runtime condition was spent in this verification.
- **Limit:** the next live registration must still record the generated maps
  and independently compare the derived base with that run's minidump module
  list before arming any breakpoint. A synthetic fixture cannot satisfy that
  gate or reopen the unanswered wheel query.

## 2026-12-28 Gothenburg pit-assignment capture prelaunch block

- **Target identity:** the registered, unpatched stock GTR2.exe SHA-256 is
  `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f` (PE32,
  preferred ImageBase `0x400000`). The planned call site is static PE VA
  `0x403620`, RVA `0x3620`, file offset `0x2a20`; its caller return is
  `0x42a1ea`, RVA `0x2a1ea`, file offset `0x295ea`. Both lie in `.text`
  (section RVA `0x1000`, raw offset `0x400`).
- **Prior registration result:** registration 1/1 failed before code-byte
  validation or breakpoint installation. GDB 17.2 read a live PE header
  ImageBase field of `0xb20000`, while the wrapper compared it to the preferred
  disk base `0x400000`. The field value was observed but the mapped base was
  not independently established. The exact failure, trace/HAT hashes and
  wrapper cutoff are recorded in the 2026-12-28 registration-1 result above.
- **Corrected v2 method:** derive the candidate loaded base from the exact
  file-offset-zero `/proc/<pid>/maps` row; require the live PE ImageBase field
  to equal that mapping base; require `.text` to fall in one executable map of
  the exact executable; then validate disk and live call-site bytes at both
  RVAs before setting breakpoints. The wrapper allows 120 seconds after GDB,
  beyond the runner's 90-second cleanup bound. This corrects the known
  preregistration defect; it is not runtime-validated yet.
- **2026-12-28 v2 prelaunch outcome:** the shared one-runtime-slot guard found
  an active GTR2 runtime outside this task's ownership. Private process details
  were inaccessible; no attach, signal, or process action occurred. The
  registration remains unlaunched, zero attempts consumed, and no breakpoint
  or query evidence exists. A privacy-safe blocker record is archived at
  `runtime-evidence/pit-assignment-gothenburg-breakpoint-v2-20261228/prelaunch_blocker.json`.
  Reopen only after the runtime slot is idle and all registered hashes,
  Wine/display, disk-space, and process checks pass again.
- **Confidence / limits:** high confidence that v2 did not launch from the
  wrapper/preflight record; no conclusion about lookup success, TeamIndex 51,
  pit-box behavior, playability, or native Windows follows from this block.

## 2026-12-28 Gothenburg diagnostic registrations v3/v4 — live `.text` mapping remains unresolved

- **Target:** the unchanged stock GTR2.exe PE32, 3,541,504 bytes, timestamp
  `0x509e2615`, preferred ImageBase `0x400000`, SizeOfImage `0xba9000`, SHA-256
  `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`.
  Registered sites remain PE VA `0x403620` / RVA `0x3620` / file offset
  `0x2a20` and caller return PE VA `0x42a1ea` / RVA `0x2a1ea` / file offset
  `0x295ea`; `.text` header says RVA `0x1000`, raw offset `0x400`.
- **Method:** GDB 17.2 attached to the task's Wine process. V3 selected the
  exact-path, file-offset-zero mapping as candidate image base, checked MZ/PE32
  identity and required live ImageBase agreement. It then required `.text` at
  `base + 0x1000` to be in one executable exact-path mapping. V4 kept that base
  method but searched all parsed `/proc/<pid>/maps` rows for the live `.text`
  address, still requiring one executable mapping. Both failed at that lookup
  with an empty mapping list before site bytes or breakpoints. No live base or
  mapping rows were saved, so the discrepancy is not explained.
- **Runtime control:** both one-shot registrations used stock Ferrari #03052
  and the unchanged 854-member Gothenburg package. Both reached
  `PlayerFile::Restart`, rendered a 97.0% nonblack drive frame, emitted Ferrari
  telemetry, had zero minidumps/CUBE errors, and repeated `No pit-spot
  assigned`. Both samples reported speed 0 and gear 0. This is Level 5
  load/render evidence only, not movement, pit-in, full-lap, or lookup evidence.
- **Negative result:** neither GDB run printed `VALIDATED_IMAGE` or installed
  the registered breakpoints. V3 and v4 are spent. The sandbox PLR was briefly
  made owner-writable for each runner and restored to the captured baseline
  bytes/hash `b8d210090f4d79251df32c6baaf440553224e168359ad1c3a3f784ea058a7215`
  and mode `0444`; source and stock game files were not changed. V2 separately
  failed before GTR2 because the PLR was read-only after its shared-slot guard
  cleared.
- **Evidence:**
  `../gtr2-project-archive/runtime-evidence/pit-assignment-gothenburg-breakpoint-v3-20261228/`
  and `.../pit-assignment-gothenburg-breakpoint-v4-20261228/`; each includes
  preregistration, GDB/orchestrator logs, smoke summary and PLR restoration
  guard. The target's preferred-base/ASLR caveat still applies.
- **Confidence/open question:** high confidence that the registered GDB validator
  failed before call-site validation, based on its explicit error and wrapper
  summary. Unknown whether Wine's live PE section mapping uses a different
  address/layout or GDB's process-map view lacks the mapped code. Reopen only
  with a fresh registration that captures the complete live mapping and
  independently reconciles the section's runtime address before site checks;
  do not repeat either exact-path or all-maps RVA lookup unchanged.

## F1 2002 Ferrari menu-stage `0x4bfa20` failure (2026-12-30)

- **Target and method:** unpatched stock `GTR2.exe` SHA-256
  `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`
  under standalone Wine 11.22; preregistered full-copy sandbox with
  converted F1 2002 `Bg01gpxa.car` and converted Hungary. Private runner
  captured trace, minidump and exact input hashes. Its minidump parser read
  the exception context/module list and reduced the 501,475,690-byte dump
  to `run1/crash_report_0.json` before removing the large dump. The source
  game trees and selected sandbox CAR/TRK/EXE/PLR hashes were checked again
  after cleanup.
- **Address and exception:** runtime GTR2 base `0xb30000`, exception EIP
  `0xbefa20`, RVA `0xbfa20`, static PE VA `0x4bfa20`, `.text` file offset
  `0xbee20`. `0xc0000005` read fault, ECX=0, EBX=`0xe6`, EDX=0. The loaded
  base is run-specific; use RVA/PE section mapping on later runs. Static
  `0x4bfa20` is the `LinkedList::Begin` null dereference (`mov eax,[ecx]`)
  documented in the earlier F1 2001 Arrows investigation.
- **Stage:** 168 trace lines end at `Options::Setup` and four empty tire-brand
  warnings; no `Game::Init`, selected CAS init, `PlayerFile::Restart`, Hungary
  HAT, drive frame, telemetry or CUBE/material loader error. The four warnings
  also appeared in successful controls, so they do not isolate the cause.
- **Cross-title hypothesis:** the earlier Arrows analysis linked this site
  to `FindObject("ARMS")->FindMaterial("CATSTEER")`; its diagnostic
  `ARMS→F1_ARMS` rename advanced beyond this crash but was not a production
  fix. Current F1 2002 selected CAS has `Instance=ARMS` and
  `AnimFile=catsteer.ANM`; source `drivers.mas::BG01TCARMSA.MTS` SHA-256
  `a266a561e3d01aefeb94240a2e2a2c174d2f568f9c06d78e7419b43f4fa78213`
  contains one `FERRARI_ARMS` material, and converted
  `drivers.gtr::BG01TCARMSA.gmt` SHA-256
  `9a3a83cd0344cb2eafcd1e47529cff20fdc632d6fbf699bc2ef27b9ba336a38b`
  preserves that name, with no `CATSTEER`. The new dump did not retain the
  caller stack, so the same call chain is **inferred**, not demonstrated.
  The scoped next discriminator changes only the private CAS instance name;
  target-supported source-to-material semantics are required before a
  converter repair.
- **Evidence:** `../gtr2-project-archive/runtime-evidence/
  f12002-ferrari-hungary-20261230.BdNBZC/` and the normal-package reports
  under `../gtr2-project-archive/conversion-reports/install/
  f12002_pair_20261230/`. See the earlier F1 2001 Arrows evidence and
  `docs/current-mission.md` §13.5 for the preceding call-chain analysis.

### Controlled CAS rename and `fuel_tank` lookup (2026-12-30)

- **Control:** a new preregistered private condition changed exactly one CAS
  line, `Instance=ARMS`→`Instance=F1_ARMS` (original CAS SHA-256
  `9ee5585e53ded498352abe4bdd84d102193a23b48943137b491029bf68a4883f`,
  diagnostic SHA-256
  `36d4b580dc5fa9395c852ec6f09181fa78e2951c5d32029e4fe304d3f7462ff8`).
  It entered `Game::Init`, loaded the selected Ferrari CAS and built
  `Hungary.hat` (366,245 bytes), passing the prior menu crash; it then
  minidumped before `PlayerFile::Restart` at static `0x44b748` in
  `DynMan::Restart`. The prior first-stage address `0x4bfa20` did not recur.
  This establishes a causal effect of the rename on this run's progression,
  not that the rename preserves steering/visual semantics.
- **Second fault:** runtime GTR2 base `0x290000`, EIP `0x2db748`, RVA
  `0x4b748`, static PE VA `0x44b748`, `.text` raw offset `0x4ab48`;
  `0xc0000005` write to `0xb0`, EAX=0. Independent `objdump -D -b pei-i386
  -m i386 -M intel` inspection of the same unpatched EXE found
  `0x442ac7 push 0x66f960` (the `fuel_tank` string at `.rdata` raw
  `0x26ed60`), `0x442ad8 call 0x62e550`, `0x442ae8 mov [esi+0x200],eax`,
  `0x44b73f mov eax,[esi+0x200]`, then
  `0x44b748 fst qword ptr [eax+0xb0]`. A neighboring lookup names
  `driver_head` and stores its result at `[ESI+0x218]`.
- **Source/target relationship:** F1 2002 source `f1susp.pm` and emitted
  `f1susp.sp` are byte-identical (SHA-256
  `4242ab4a09a3c90092b51eae0ae0a233e48f4d4de6f60768af10e8cde0fa0be0`),
  nine `[BODY]` sections, neither required name. The existing `validate_sp`
  warned about both. A read-only census of 26 stock GTR2 `.sp` files found
  identical target body records: `fuel_tank` mass 1/inertia (1,1,1),
  `driver_head` mass 5/inertia (.02,.02,.02), both zero pose. Stock comments
  describe the fuel body's behavior from HDC and the head from CAR/HED, and
  say the head does not affect vehicle physics. These are **target defaults**,
  not measured source Ferrari values. Their addition has not yet been
  runtime-tested; do not claim a Level 5 fix from static analysis alone.
- **Evidence:** `../gtr2-project-archive/runtime-evidence/
  f12002-arms-cas-diagnostic-20261230.t0gcj29c/` contains exact diff,
  preregistration, full trace, compact crash report, fresh HAT and cleanup
  review. The original CAS and PLR were restored, the generated sandbox HAT
  removed, and selected source/sandbox hashes rechecked. Loaded-base caveat
  applies to future debugger addresses.

### Sports Car GT G01B pre-Restart access violation (2026-12-30)

A preregistered Wine 11.22 G01BMWA (`G01B`) car on stock Anderstorp
selected `G01B.CAS` and built a fresh 1,896,710-byte stock HAT, then
crashed before `PlayerFile::Restart`. The exact stock GTR2.exe SHA-256 was
`0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f`.
The compact minidump parser in the archived private smoke script reported
module load base `0xe80000`, access violation `0xc0000005` reading `0x8c`
at runtime EIP `0x1050f43`, RVA `0x1d0f43`, static PE VA `0x5d0f43`;
registers included ESI=0, EAX=0. These are coordinates only: no
disassembly, function identity, call chain or causal field mapping has been
established. The trace independently reports unknown tire brand
`G01B_TIRES` and missing `G01B_ENGINE.ENG`. Generated HDC values named
those stems while the package contained `G01B.tyr` and `G01B.eng`.
Other early empty-brand and `.HDC` discovery warnings predate the selected
G01B initialization and are not attributed to it. Correcting the two
filename stems is justified by the file references; whether that clears
the access violation requires a fresh controlled run. The full dump was
reduced to `crash_report_0.json` before deletion. Evidence and exact
registration: `../gtr2-project-archive/runtime-evidence/scgt-g01b-stock-20261230.PzcMgF/`.
The earlier
`scgt-g01b-stock-20261230.ZxC90s/` setup stopped before Wine because a
copied PLR retained read-only mode; it supplies no GTR2 behavior evidence.

The separately preregistered corrected-HDC condition
`../gtr2-project-archive/runtime-evidence/scgt-g01b-hdc-fixed-20261230.VZErE1/`
selected the same G01B CAS and stock Anderstorp, rebuilt a 1,896,710-byte
HAT, and again crashed before `PlayerFile::Restart` with one minidump. The
G01B tire/engine missing-reference warnings were absent (zero matches in the
367-line trace), confirming that the HDC repair affected the intended loader
inputs. The dump reports module base `0x870000`, EIP `0xa40f43`, RVA
`0x1d0f43`, static PE VA `0x5d0f43`, `0xc0000005` reading `0x8c`;
the rebase-independent fault coordinate matches the first run. Exact selected
car/track/EXE input hashes were held except for the corrected HDC. Wine
prefix user/system registry hashes changed during the first run, so this is
not a strict one-variable runtime causal proof. Neither dump has been
disassembled at the fault, and the owning function and null source remain
unknown. The repeated runtime branch is paused pending a distinct
discriminating hypothesis; this car has no Wine Level 5 acceptance.

### Controlled target-body SP insertion (2026-12-30)

The third, separately preregistered private condition held the diagnostic
`F1_ARMS` CAS and all selected car/track/HDC/tyre inputs fixed. It inserted
only two exact stock GTR2 `[BODY]` records into a copy of `f1susp.sp`
(5,412→5,609 bytes; source bytes preserved as prefix/suffix; target SP
SHA-256 `6105f27ce3cefb244fc466f5f13f01071372a1b2f3aba66e9751166ad8d9e96c`).
The run cleared `0x44b748`, initialized the selected Ferrari CAS, built
Hungary HAT (366,245 bytes), reached `PlayerFile::Restart` at 31.1 s and
rendered a 98.92% nonblack monitor. It then minidumped before a drive view
at the separate monitor-slot reader static PE VA `0x51d61f`: loaded base
`0xd40000`, EIP `0xe5d61f`, RVA `0x11d61f`, `0xc0000005` read of `0x54`
through EDX=0. This is the known `0x51d61f` class, not evidence that body
insertion caused it. The one-variable advancement strongly supports the
missing `fuel_tank` body as the immediately preceding crash cause, but does
not prove full pair compatibility or justify the unrelated diagnostic CAS
rename as a production fix. Original CAS/SP/PLR were restored, generated
sandbox HAT removed after archiving, selected source/sandbox hashes and
zero-symlink/process cleanup rechecked. Evidence:
`../gtr2-project-archive/runtime-evidence/
f12002-sp-target-bodies-diagnostic-20261230.qnqgde6h/`.
