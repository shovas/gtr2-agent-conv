# SCGT track runtime (GTR2 client) - ATLN4 findings

Verified 2026-12-21 against the scratch sandbox
`/tmp/opencode/g136_n32rt.ryW6UR` (full GTR2 install copy, lavapipe Vulkan
path, Wine 11.22). Source corpus: `../isimotor/SportsCarGtUsa`
(`dat/Scene.mas` SCNs, `Mas/*.MAS` archives). Conversion:
`scgt_track_to_gtr2.py --scn ATLN4.SCN --generate-aiw auto`.

## Verified facts

1. **GDB block key must equal the GTR2 track identity** (folder and
   `.trk`/`.gdb` stem). With the DescFile-derived key `Road_Atlanta`
   (folder `ATLN4`) the RACE WEEKEND SUMMARY showed `CIRCUIT: None` and
   CONTINUE was disabled; renaming the block to `ATLN4` made the circuit
   resolve (`CIRCUIT: Braselton, GA.` - the GDB `Location`) and enabled
   CONTINUE. Fixed in `scgt_scene.synthesize_gdb_from_scn(scn, block_name)`
   and `scgt_track_to_gtr2` (commit `4ef69cd6`).

2. **MAS member lookup works.** A stock `XPITIN.GMT` placed inside the
   generated `atln.gtr` (uppercase member name, no loose copy) was found and
   processed by the client (its characteristic clean
   `Error loading global material ROAD1` exit, no dump). The loose-path
   `Unable to create file` lines in `+file` logs are fallback probes, NOT
   proof that the archive lookup failed - corrects an earlier reading of
   the same logs. Uppercasing all member names (stock convention is 100%
   uppercase; ours had lowercase `.gmt` extensions) produced no observed
   behavior change, so member-name case is unproven as a factor.

3. **A TRK-referenced mesh that cannot be resolved makes GTR2 crash with
   an uncaught `std::bad_alloc`** (not a clean CUBE error). GTR2 robustness
   bug; the loader dereferences the failed mesh load.

4. **VRL-converted GMTs crash the loader even when present.** Stock-origin
   GMTs process cleanly (e.g. stock `XPITIN.GMT` with missing ROAD
   textures -> clean `Error loading global material ROAD1` exit, no dump),
   while the first VRL-converted GMT in TRK order crashes (XCHK003 with the
   old package, XPITIN after the rebuild). Root cause on the GTR2 side not
   located.

5. **The `bad_alloc` is a single absurd allocation, not address-space
   exhaustion**: the minidump image is 527 MiB total.

6. **VRL conversion used the car driver mesh `M-FPDriver2.gmt` as the
   structural template for every VRL/MTS member**, so all converted track
   meshes inherited the cockpit material `WC_DRIVER_ARMS`
   (`DRIVER_ARMS*.DDS`). Track conversion now passes a stock track mesh
   template (`track_to_gtr2._gtr2_track_template` = Anderstorp
   `XCORNERL1S.GMT`, material `RMBL8`,
   `L0NOLIGHTING/L1USEVERTEXONLY/L2DIFFUSET0`) and ships the template
   texture `RMBLA.DDS` into the package (`vrl_template_textures`). The
   runtime still crashes (fact 4), so this is a correctness improvement,
   not a proven fix. Offline closure of the rebuilt ATLN4 package: 422/422
   referenced GMTs parsed, one active texture name per mesh
   (`RMBLA.TGA`), 0 unproven stage names; the audit's single "unresolved"
   is the TGA-named material against the shipped `RMBLA.DDS` - the same
   stock pattern as Anderstorp (`XCORNERL1S` names `RMBLA.TGA`,
   `Anderstorpmap.gtr` ships `RMBLA.DDS`), so GTR2 resolves the DDS at
   runtime. Before the template fix the package had 1,274 active refs
   across 6 unresolved names.

7. **Minimal single-mesh repro (2026-12-22): a converted VRL GMT alone
   crashes an otherwise stock track.** In stock Barcelona, the
   `NIGHTLIGHT01GLOW.GMT` member of `Barcelona.gtr` was replaced with the
   VRL-converted `XPITIN.GMT` from the rebuilt ATLN4 archive (the only
   change; texture `RMBLA.DDS` copied into the folder). Loading Barcelona
   crashed: the minidump decodes to exception `0xc0000005` (access
   violation, read of NULL) with `ExceptionAddress=0x00609c09` in GTR2.exe
   - note this is a different manifestation from the ATLN4
   `std::bad_alloc` throw (fact 5), same trigger class. The stock
   `Barcelona.gtr` (restored from backup, byte-identical size 20,996,158)
   then loaded to the cockpit in the same game instance/car/profile with
   no new minidump. So the crash is caused by the converted GMT's content,
   not by the ATLN4 package, MAS layout or Track identity. This was with
   the f7 sentinel fix applied (rebuilt archive: 6,943/6,943 sampled
   vertices `f7=0xffffffff`), so **f7 is not the trigger**. The Barcelona
   `CONTINUE` button's clickable hit region is offset below its drawn text
   (works around canvas y=555-572, not at the text centre y=555 alone).

8. **Fault localization and one-field mutation bisection (2026-12-22).**
   The Barcelona crash is a NULL dereference in GTR2.exe at RVA
   ~0x1E9C00 (two dumps: 0x1E9C09 base 0x420000, 0x1E9C03 base 0x8A0000 -
   the exe base varies per run; the PE preferred base is 0x400000, sections
   mapped at run base). Disassembly at the fault (preferred VA 0x5E9C03):
   `mov 0x188(%ebx),%edx; mov 0x26c(%edx),%ecx; testl $0x10000000,(%ecx)`
   right after `call 0x5E6C40` - the loader trusts a pointer chain from a
   resource that failed to initialize (classic "dereference after failed
   load"). Mutation bisection via Barcelona A/B loads (swap one GMT as
   NIGHTLIGHT01GLOW.GMT in Barcelona.gtr, select Barcelona GP 2003, load):
   | mutant | result |
   |---|---|
   | converted VRL XPITIN (baseline) | CRASH 0xC0000005 |
   | stock XCORNERL1S (control, same rewrite path) | loads to cockpit |
   | converted + raw[7]/raw[8] stream ends nonzero | **loads** (ruled out) |
   | converted + stock vertex blob | crash |
   | converted + stock stream2 block | crash |
   | converted + stock 176-byte block A inserted (offsets +176) | crash |
   | stock + one vertex at world coords (34.6, -6.9, -102.9) | **loads** |
   So f7, stream ends, vertex blob, stream2 and block A are each ruled out
   individually; mixed vertex/stream2 pairs crash while the consistent
   stock pair loads, and a single world-scale vertex is harmless. The
   converted mesh keeps world-space coordinates (SCGT VRL geometry) while
   stock meshes are local-space.
   **Continued: index order, stock-content-in-converted-layout and the
   index-prefix fix all still crash** (minidumps 6, 7, 8), so content is
   fully exonerated and the trigger is structural. The decisive lead:
   the GMT header at `0x16C` holds four `(count, offset)` pairs. Stock
   `XCORNERL1S`: `[(1,528),(4,636),(2,780),(0,812)]` = mesh table, Table A
   (36-byte triangle records, 4x36=144 at 636), Table B (16-byte records,
   2x16=32 at 780), vertex base - the 176-byte pre-vertex block is exactly
   Table A + Table B. The VRL-converted file instead carries garbage:
   `[(1,372),(0,0x20007F11),(0,8),(480,0)]` (the last pair looks
   count/offset-swapped). The crash fixup is at `0x5e9ab0` (documented in
   `gtr2-runtime-re.md`), and the fault at `0x5e9c03` is inside it. Mutant
   with stock Table A/B block inserted and pairs corrected to
   `[(1,372),(4,480),(2,624),(0,656)]` changed the failure: no minidump,
   but a clean `CUBE error loading TRK file UserData\Log\tmp.TRK: Material
   global/local mismatch` at `VidMan::Init` (the startup menu preview of
   the last-selected track) then normal exit. So the pairs are consumed
   exactly as modeled, and the copied stock Table A content (describing
   stock triangles) is inconsistent with our vertex/index data - the
   remaining work is to generate Table A/B records for the converted mesh
   (formulas: `gtr2-runtime-re.md`) or teach the writer to emit them.
   Zeroing Table A/B counts (pair `(0,0)`, keeping mesh table and vertex
   base) still crashes (minidump 9), so absent tables are not tolerated
   either - the loader needs records that match the mesh's triangles.
   Stock tables with the documented `+4` data convention (`pair = data-4`)
   also crash (minidump 10), and Table A/B **generated from the converted
   mesh's own triangles** (indices, centroid, `d = n.centroid`,
   radius, deduped planes; 4 records / 2 planes, matching stock's counts)
   still crash (minidump 11). Conversely, the stock mesh with **all 8
   vertices at the converted world-space positions loads to the
   monitor** - vertex coordinate magnitudes are ruled out as a trigger. Materials are byte-identical to stock
   (`RMBL8`, same stages, `RMBLA.TGA`), so the material block is not the
   difference. The disassembly shows the crash is per-MESH-entry, right
   after `call 0x5E6C40(entry+4)`: `[ebx+0x188]` is a manager, `+0x26c`
   a sub-object that is NULL. Next: RE `0x5E6C40` and the `+0x188` object
   to identify which sub-object the entry initializes.
   Further structural finding: the bytes between the four header pairs
   (`0x18C`) and the mesh record are `8 zero bytes + a 32-byte mesh-name
   string ("XCornerL1S") + 92 zeros` (132 bytes total). Converted GMTs omit
   this name table entirely (their record starts at `0x174`), so the mesh
   has no internal name - a candidate for the material global/local
   mismatch and the NULL sub-object. However, zeroing the 32-byte name
   field in the stock file still loads to the monitor, so a missing name
   alone is not the trigger (a stock mesh's name already differs from the
   TRK-referenced mesh name and is tolerated). **Decisive transplant
   (2026-12-22): converted VRL content inside the stock file's exact
   layout loads to the monitor.** The stock `XCORNERL1S` file with our
   converted vertex blob, stream2 block and 12 indices transplanted (stock
   header pairs, stock Table A/B, stock name) loaded cleanly. So the VRL
   mesh content is fully accepted by GTR2; **the crash trigger is the
   converted file's layout/header structure** (garbage pairs 2-4, no name
   table, record at 0x174 instead of 0x210). The fix is in the GMT layout
   writer: emit the four header pairs, the 8-zero + 32-byte-name region and
   the Table A/B data like stock. Next: parameterize that layout for
   arbitrary mesh counts, then re-run the Barcelona/ATLN4 loads.
   **FIXED 2026-12-22 (`56a4c384`):** `relayout_gmt` gained `data_start`,
   and `vrl_to_gmt.build_gmt` now keeps the template's `mesh_first` (0x210)
   and packs blobs from the template vertex base, preserving Table A/B and
   the name table and rewriting pair 4 to `(0, vertex offset)`. The rebuilt
   XPITIN has stock-identical pairs `[(1,528),(4,636),(2,780),(0,812)]` and
   **loaded in stock Barcelona all the way to the cockpit with no minidump**
   - the first converted-layout GMT to load in GTR2. Next: rebuild ATLN4
   with the fixed converter and run its session load.
   **Load verified (`87eb6910`):** the rebuilt XPITIN (stock-identical pairs) loaded in stock Barcelona to the cockpit with no minidump. Note XPITIN is one of only **13/465** ATLN4 GMTs with 8 vertices / 4 triangles matching the XCORNERL1S template; the other 452 have different sizes (distribution top: 60v/30tri x32, 32v/16tri x24, 72v/36tri x19, 12v/6tri x16, 84v/42tri x15, 24v/12tri x14, 48v/24tri x13, 8v/4tri x13), so the template-preserved Table A/B is only valid for those 13 and stays a blocker for the full ATLN4 rebuild (generate per-mesh Table A/B first).
   Note `write_gmt` preserves unmodeled regions from the original file
   (stream bytes are NOT rewritten from the parsed object); byte-patch
   mutants directly when testing those.
   The CONTINUE button's clickable region is offset below its drawn text
   (canvas y~537-572 at 640x480 works, y=555 alone may not).

## Method: decoding GTR2 minidumps without symbols

GTR2 writes `UserData/Log/Minidump/GTR2_*.dmp` on its crash dialog. The
Python `minidump` package fails on Wine's non-standard stream type
`0xFFF0`; parse the streams directly instead (MDMP header ->
stream directory -> ThreadList(3), ModuleList(4), Exception(6),
MemoryList(5)/Memory64List(9)).

- Exception stream: `ThreadId`, `ExceptionRecord`
  (`ExceptionCode`, `ExceptionAddress`, `NumberParameters`,
  `ExceptionInformation[15]`).
- `0xE06D7363` = MSVC C++ throw; params are
  `(0x19930520, exception_object, ThrowInfo)`.
- `ThrowInfo + 12` = `pCatchableTypeArray`; array = `{n, CatchableType*...}`;
  `CatchableType + 4` = `pType` (TypeDescriptor VA); TypeDescriptor + 8 =
  mangled name (`.?AVbad_alloc@std@@` identifies the thrown type).
- Module list maps VAs to `module+offset` (GTR2.exe base varies per run,
  e.g. `0xfc0000`).

The x86 thread context in the dump belongs to GTR2's crash handler (EBP
chain shows dbghelp), so it does not give the throw stack; the exception
type and the `+file` trace are the reliable evidence.

## Localization method

`WINEDEBUG=+file` and read the log backwards from the `CreateFileW
...GTR2_*.dmp` line: the last track file opened/read is the mesh being
processed when the exception is raised.

## Planner analysis 2026-12-22 (updated): header/Table A-B collision and mutation caveats

- **Crash site [observed]:** the recent minidumps in
  `/tmp/opencode/g136_n32rt.ryW6UR/sandbox/UserData/Log/Minidump/` fault in GTR2.exe at
  RVA `0x1e9c03`/`0x1e9c09` (preferred VA `0x5e9c03`/`0x5e9c09`; fixup `0x5e9ab0`):
  `mov edx,[ebx+0x188]; mov ecx,[edx+0x26c]; test dword [ecx],0x10000000; ... call 0x5e67f0`.
  The 11:52 Barcelona dump has `ecx=0` (NULL read); 12:19/12:25 dumps fault reading
  `[edx+0x26c]` at wild addresses `0x164167e4`/`0x165d67e4`; the 00:02 dump faults at
  `0x1e9c03` reading `0x15a40e84`.
- **Definite layout defect [observed]:** every one of the 465 GMTs in rebuilt
  `rebuild/ATLN4/atln.gtr` writes `mesh_first=0x174` (372). Stock GTR2 (`XCORNERL1S`) and
  the runtime-working GSC Velopark GMTs use `mesh_first=0x210` (528) with four
  `(count, offset)` pairs at `0x16C..0x18B`: `(1,528)` mesh table, `(4,636)` Table A
  (36-byte triangle records), `(2,780)` Table B (16-byte records), `(0,812)` vertex base.
  With `mesh_first=372`, pairs 2-4 overlay the first 6 dwords of mesh record 0: rebuilt
  `XPITIN` reads pairs `(1,372),(0,0x20007F11),(0,8),(480,0)` - Table A count 0 and
  garbage offsets. `vrl_to_gmt.build_gmt` passes `mesh_first=0x174`; `gmt_format.relayout_gmt`
  writes only pair 1 and has no header-pair/Table A model.
- **Mutation caveat [observed]:** the "corrected pairs" mutants kept `mesh_first=372` and
  wrote pairs into `0x174..0x18B`, overwriting record `raw[0..5]`. `mutant_stock_tables.GMT`
  parses as `raw=[4,480,2,624,0,656,912,1168,1168,0,12,1168,0]` (flags 480, material
  index 2, vertex_count 624) instead of a valid record, so its "clean Material
  global/local mismatch" and the follow-up zero/shifted/generated-table crashes are
  confounded by record corruption. `mutant_stream_ends.GMT` is a stock-layout file
  (size 2500, mesh_first 528, vertex offset 812), so it does not rule out the
  single-stream `rec[7]=rec[8]` invariant for converted layouts either.
- **Correct test/fix [inferred]:** use the proven `gmt_layout.old_to_new_semantic`
  layout (`FIRST_RECORD=0x210`; 10-u32 header at `0x16C` with mesh + Table A/B pairs +
  vertex base; Table A 36-byte records generated for the converted triangles; vertex
  base/data after tables). Build one XPITIN mutant with `mesh_first=0x210`, valid pairs
  and Table A/B for its own triangles, then test the Barcelona repro. If it loads, port
  this writer into `vrl_to_gmt.build_gmt` (or extend `gmt_format` with explicit header
  pairs/Table A and stop passing `mesh_first=0x174`), add invariant tests (pairs
  non-overlapping with mesh table, Table A count == sum mesh triangles, offsets in
  bounds, single-stream `rec[7]=rec[8]=0`), rebuild ATLN4, and check other VRL conversions.

### Post-fix review 2026-12-22 (commits `deab9302`, `09b47e4a`, `bbb94694`, `56a4c384`)

- **Accepted:** vertex-coordinate magnitudes ruled out; mesh-name table found
  (`0x18C..0x210` = 8 zero bytes + 32-byte name + 92 zeros; zeroing name still loads);
  transplant of converted vertex/stream/index content into the stock `XCORNERL1S`
  layout loads to the monitor (converted content is valid; layout was the bug); and
  `vrl_to_gmt.build_gmt` now keeps `mesh_first = template.mesh_first` (528),
  `gmt_format.relayout_gmt(..., data_start=template vertex base)` preserves the
  pre-vertex header (pairs/name/Table A/B) and rewrites pair 4 to `(0, first vertex
  offset)`. Targeted suites `test_gmt_relayout`/`test_vrl_to_gmt`/`test_gmt_format`
  = 47 tests OK; layout invariant restored (`pairs [(1,528),(4,636),(2,780),(0,812)]`).
- **Remaining gap (planner, observed):** `relayout_gmt` preserves the **template's**
  Table A/B bytes/counts; it does not regenerate Table A for the converted mesh.
  Synthetic test (120 vertices, 39 triangles, `XCORNERL1S` template) yields header
  `pairs [(1,528),(4,636),(2,780),(0,812)]`, i.e. `Table A count=4` while the mesh
  has 39 triangles and its Table A record still contains the template's stock indices
  (`(0,1,2,...)`), not the converted triangles. Only converted meshes that happen to
  have 4 triangles / 8 vertices (like XPITIN) match the template. For the other 464
  ATLN4 GMTs (e.g. `TRK01`: 344 vertices, 172 triangles) the stale Table A will
  mis-drive HAT/collision or crash the loader.
- **Next:** generate Table A (36-byte records: three u16 indices, pad/mesh index,
  Table-B plane index, plane constant, centroid xyz, radius; use the verified
  `gmt_layout.old_to_new_semantic` generator + its `+4` data convention) for the
  converted triangles, update header pair 2 (`tri_count`, offset) and place Table A
  at a valid non-overlapping offset after the 108-byte mesh record (e.g. 636..);
  Table B can start at count 0 (as in the working GSC Velopark writer) or be generated
  later; update pair 4 vertex base after the tables. Keep the stock header/name region
  `0x18C..0x210`. Change `test_build_gmt_keeps_stock_layout_header` (it currently pins
  Table A/B untouched) to assert table count == triangle count, indices < vertex_count,
  offsets in bounds/non-overlap; keep single-stream `rec[7]=rec[8]=0` (real UV streams
  currently still get `rec[7]=rec[8]=cursor` from `relayout_gmt`). Rebuild ATLN4,
  verify invariants across all 465 GMTs, then rerun Barcelona minimal repro and the
  ATLN4 session.

### Plan review addenda 2026-12-23 (before full ATLN4 rebuild/session)

- **Table A writer edge cases:** in `gmt_format.relayout_gmt(..., table_a=...)`,
  check `if table_a is not None:` (not `if table_a:`) so an empty `b""` table
  still zeros pairs 2–3 and updates pair 4; emit `rec[7]=rec[8]=0` for
  single-stream UV meshes (`0x20004011` without stream3); and propagate the
  same per-submesh `table_a` fix to `mts_format.cube_scene_to_gtr2_gmt`
  (`mts_format.py:760`, which currently calls bare `relayout_gmt(assembled)`).
- **Non-template-size Barcelona gate:** test a non-8v/4tri converted mesh (e.g.
  `TRK01.gmt`, 344v/172tri) in Barcelona before full ATLN4 launch (`XPITIN`
  8v/4tri matched the template size).
- **Pre-empt 3 ATLN4 downstream blockers:**
  1. **CIRCUIT picker vs PLR:** `ATLN4.gdb` (214 B) quotes values and omits
     `EventName`/`GrandPrixName`/`Filter Properties`, hiding it from the CIRCUIT
     menu (`atln_list_check.png`, whereas unquoted `CampoGrande.gdb` with those
     keys appears). Load ATLN4 directly via `Shovas.PLR` (`Track File` + `AI
     Database File`) for the smoke test, and separately fix
     `scgt_scene.synthesize_gdb_from_scn()`.
  2. **SCGT skybox (N35 risk):** `ATLN4.trk` currently emits `Instance=skyboxi
     { MeshFile=SKBOX.gmt }` without `MASFile=skies_north.gtr` or GTR2
     `day/night/...` children; wire `track_to_gtr2._normalize_track_skybox()`
     into `scgt_track_to_gtr2.py` before testing cockpit render.
  3. **Main-cycle-only AIW:** `ATLN4.aiw` has 333 `branch=0` waypoints, 0
     pit-lane (`branch=1`) waypoints, and no `TeamIndex=51`/`wp_branchID=157`
     sentinel. Expect `No pit-spot assigned` and verify load/HAT/cockpit/0
     minidumps (not pit-chain `gtr2_drive_linux.py`).
- **Launcher hygiene:** prefer the NVIDIA fast path (~10 s load) over lavapipe,
  and fix `/tmp/opencode/g136_n32rt.ryW6UR/launch.sh` to kill only its own
  `game.pid` instead of `pgrep -u ... -x GTR2.exe`.

### Table A generation + ATLN4 first session load (2026-12-23, commits `2aa6f6cf`, `cab3263e`)

- **Writer:** `gmt_layout.triangle_table_a()` (36-byte records verified
  against stock `XCORNERL1S`: header pair 2 points at a 4-byte zero lead,
  records at +4; `<4H2I5f` = indices, 0, mesh index, 0, plane_d, centroid,
  radius; normal = cross(v2-v0, v1-v0)) is shared by
  `old_to_new_semantic` and `vrl_to_gmt.build_gmt`.
  `relayout_gmt(table_a=...)` writes the generated table after the mesh
  record, pair 2 = `(tri_count, offset)`, Table B `(0,0)`, pair 4 =
  first vertex offset; the `mts_format.cube_scene_to_gtr2_gmt` multi-mesh
  writer propagates per-submesh tables the same way (`cab3263e`, incl.
  empty-table pair zeroing). `verify_table_a` checks count/indices/
  centroids/non-overlap in `verify_gmt_geometry`.
- **Offline:** rebuilt ATLN4 (`rebuild4`, `scgt_track_to_gtr2 --scn
  ATLN4.SCN --generate-aiw auto`, status converted, 0 errors, 422
  instances); all **465/465 GMTs** in `atln.gtr`+`ATLNMAP.gtr` pass the
  Table A invariants. Targeted suites OK; quick tier 567 tests (count
  claim updated to full 1,403).
- **Barcelona big-mesh gate (PASS):** rebuild4 `TRK01.gmt` (344v/172tri,
  sha256 `56826412...`, not the template-matching XPITIN) installed as
  `NIGHTLIGHT01GLOW.GMT` in stock Barcelona loaded to the **cockpit**
  (monitor then DRIVE), minidumps 11→11. Evidence archive
  `../gtr2-project-archive/runtime-evidence/vrl-tablea-barcelona-bigmesh-20261223/`.
- **ATLN4 session load (LOADED, rendering anomaly):** with rebuild4
  installed in the sandbox ATLN4 folder, CONTINUE from a PLR-selected
  track (below) reached the monitor with `PlayerFile::Restart` /
  `Game::Restart` in trace and **no new minidump** — the first ATLN4
  session load (all previous attempts crashed `bad_alloc`). Monitor
  frames are garbled (monitor UI + large black cockpit-shaped overlay,
  frozen across shots; single 640×480 window, no occluder), so clean
  rendering/playability is **not** proven. Trace notes `Could not open
  ATLN4.ani` and `No pit-spot assigned` (expected main-cycle-only AIW).
  Skybox normalization (`track_to_gtr2._normalize_track_skybox` not yet
  wired into `scgt_track_to_gtr2`) remains the leading suspect class for
  the visual anomaly — unproven. Evidence archive
  `../gtr2-project-archive/runtime-evidence/vrl-tablea-atln4-session-20261223/`.
- **CIRCUIT picker:** ATLN4 is absent from the CIRCUIT list in the current
  profile (scrolled B→V; a sandbox-only GDB augmentation with
  GrandPrixName/EventName/SettingsFolder did not change the list), while
  a +file trace shows the client enumerates `ATLN4.gdb/.trk/.aiw` — a
  registration/filter matter, not file discovery. The working route is
  PLR selection (`[ TRACK ] Track File/AI Database File` →
  `CIRCUIT: "Braselton, GA."`). `synthesize_gdb_from_scn` now emits
  unquoted stock-like fields plus SettingsFolder/Event/GrandPrix derived
  from explicit SCN metadata (`eb5cc54c`); picker-listing still unproven
  in runtime (and quoted-vs-unquoted remains only a candidate factor).
- **Skybox normalization (2026-12-23, `eb5cc54c`):** `scgt_track_to_gtr2`
  now applies `track_to_gtr2._normalize_track_skybox` (N35 structure) and
  preserves the original root `MeshFile` when it is not `skyboxi.gmt`.
  Reason: SCGT ships `SKBOX.gmt` (converted) but no `skyboxi.gmt`;
  canonical normalization to `skyboxi.gmt` left a missing root mesh.
  Rebuild5 (skybox normalized, SKBOX.gmt preserved, GDB updated) still
  loaded with Restart/no minidump but rendered garbled/near-black
  (atln6 frames mean ~12.9, 58.5% near-black, ~1300 colors vs Barcelona
  cockpit mean 72.3, 6.5% black, 52k colors). So missing skyboxi.gmt root
  was **not** the render cause (negative result).
- **TRK lighting defaults (2026-12-23, `a769985d`):** SCGT-adapted TRKs
  kept old View/Fog style and had no `AmbientColor`/`Light`/`GroupMethod`
  (unlike working converted CampoGrande/Velopark TRKs). Added minimal
  defaults when missing. Rebuild6 loaded (Restart, no minidump) and mean
  brightness improved (~40.1, ~2400 colors) but frame remained ~58%
  near-black — partial improvement, not a render fix.
- **TRK View normalization (2026-12-23, `bff0c7e0`) — render fixed:**
  SCGT `View=mainview` used old keys (`BGClear/ViewFPD/ViewBPD/DepthCueIn`,
  no `ClipPlanes`) and SCGT had many extra old-style view blocks. Replaced
  with GTR2-style mainview+rearview carrying `ClipPlanes`/`FOV` and
  dropped old-style blocks lacking `ClipPlanes`. Rebuild7 loaded to
  monitor/drive with `PlayerFile::Restart`/`Game::Restart`, **no new
  minidump** (12→12). Pixel evidence: atln9 after/drive `mean ~105-106,
  black ~0.092-0.095, uniq ~41k-42k` (vs Barcelona cockpit `mean 72.3,
  black 0.065, uniq 52k`; prior black state mean ~13). This is the first
  ATLN4 session with rendered drive view (not playability/telemetry/lap
  proof). A borrowed Anderstorp `.cam/.ani` caused a null-deref crash
  (0xC0000005 @ 0, minidump 2026-12-23-011915) — do not reuse stock
  cam/ani blindly.
- **Stream-end deviation (observed):** converted single-stream UV meshes
  keep `rec[7]=rec[8]=cursor` from `relayout_gmt` (planner preferred 0);
  TRK01 and the full ATLN4 package load with the cursor values, so no
  change was made without a discriminating failure.

### Planner review 2026-12-23 10:45 (ATLN4 Level 5 verification, inverted VRL normals, GDB filter & harness root causes)

- **ATLN4 HAT & geometry alignment verified [observed]:** GTR2 built a real
  `ATLN4.hat` (`817,528 B` gzip / `1,178,147 B` decompressed `gMb1.000f` +
  `Ver 0.08`) from the new Table A VRL GMTs. Converted `TRK*` vertex bounds
  `[(-250.99, 769.62), (-13.68, 26.11), (-154.78, 1233.61)]` align 1:1 with
  AIW waypoints `[(-207.16, 734.84), (-13.45, 23.24), (-105.68, 1211.44)]`;
  the telemetry spawn `(12.29, -1.36, -8.03)` sits directly on `TRK10.gmt`
  (`y ∈ [-2.49, 1.88]`). This is verified **Wine Level 5** (load + engine HAT
  + drive-view render + telemetry/movement); full lap & texture fidelity remain
  open.
- **Inverted VRL vertex normals found [observed]:** stock `Barcelona.gtr::TRACK01.GMT`
  has `cross(p1-p0, p2-p0).y`: `0/+ vs 191/-` and `vert.ny`: `211/+ vs 0/-`
  (upward normal = `cross(p2-p0, p1-p0)`). VRL triangles have the same winding
  (`TRK10`: `37/+ vs 176/-`, `TRK01`: `21/+ vs 123/-`, `TRK42`: `11/+ vs 72/-`),
  but `vrl_to_gmt._normals()` computes `cross(p1-p0, p2-p0)`, emitting
  **downward normals** (`TRK42` `vert.ny` `0/+ vs 120/-`; `TRK01` `36/+ vs 239/-`)
  so all VRL surfaces face away from directional sunlight (`dot(N, L) < 0`).
  Flipping `_normals()` to `cross(p2-p0, p1-p0)` (checking `gtr1_to_gmt`/
  `race_gmt` winding first) fixes lighting across VRL meshes.
- **Residual ATLN4 render artifacts [observed]:** in `atln11_drive.png`,
  `View=mainview { Clear=False }` allows the 2D monitor `FINISH 00:01.000
  conditions` bar to bleed into uncovered pixels; test `Clear=True`. Also all
  465 GMTs still share the single placeholder material `RMBL8` (`RMBLA.DDS`)
  while 129 converted BMP textures sit unused in `ATLNMAP.gtr`; probing VRL
  material/group sections for texture mapping is the next fidelity step.
- **CIRCUIT picker & locked tracks [inferred/external]:** `CampoGrande.gdb`
  appears in the CIRCUIT list because it sets `Filter Properties = FTruck *`
  (`*` wildcard). Add `Filter Properties = SCGT *` to `synthesize_gdb_from_scn()`,
  and place an empty `SDNDTG.DYN` in test sandboxes to unlock all circuits.
- **Why `atln4_harness.csv` and 14 Barcelona lavapipe pit runs failed [observed]:**
  `gtr2_drive_linux.apply_steer()` hardcodes `1280×1024` (`x = 640 + cmd * 630`),
  which on `640×480` lavapipe maps `cmd = 0` to `+1.00` FULL LOCK and shifts
  center steering to `cmd = -0.51`, compounded by inverted-sign corridor/pit
  overrides. Fix screen-width scaling and steering signs before any further
  automated driving runs.

## Runtime status

ATLN4 session **loads and renders a drive view** (PlayerFile::Restart +
Game::Restart, no new minidump, atln9 drive-view pixel evidence mean ~106 /
~9% black / ~42k colors) as of 2026-12-23 with generated Table A GMTs
(`2aa6f6cf`), skybox structure normalization, TRK lighting defaults, and
GTR2 View/ClipPlanes normalization (`eb5cc54c`/`a769985d`/`bff0c7e0`).
Cockpit/drive **telemetry and lap completion** remain UNPROVEN; ATLN4 AIW
is experimental main-cycle-only (no pit lane / no TeamIndex=51 sentinel).
Playability/fidelity not established.


## 2026-12-23 rebuild8: VRL normals, GDB filter, Clear=True and smoke PASS

Implemented (`e31fb47c`): `vrl_to_gmt._normals()` now uses GTR2
`cross(r-p, q-p)` winding (matches `triangle_table_a`), `construct SCN GDB`
adds `Filter Properties = SCGT *`, and `_normalize_trk_view()` emits
`Clear=True` for main and rear views. Rebuild8 (`--generate-aiw auto`)
validation: 465 GMTs, 0 Table A problems; vertex normal ny positive/negative
counts 28,074 / 7,248. Runtime smoke on NVIDIA `:82` with `SDNDTG.DYN` and
PLR-selected ATLN4: `PlayerFile::Restart` at 4 s, fresh engine-built
`ATLN4.hat` 817,528 B, 0 minidumps, cockpit/drive view 92.9% nonblack /
10,292 colors; only `No pit-spot assigned` x2 (expected main-cycle-only AIW).
Evidence `../gtr2-project-archive/runtime-evidence/atln4-rebuild8-normals-gdb-clear-20261223/`.
Residual white skybox/floating car visual artifact remains; full-lap,
telemetry-movement and real texture fidelity (VRL material/group -> ATLNMAP
BMP mapping) remain open. All 465 GMTs still use placeholder `RMBL8`/`RMBLA`.

## 2026-12-27 VRL texture-name inventory probe

Read-only probe of `../isimotor/SportsCarGtUsa/Mas/atln.mas` and
`ATLNMAP.MAS` using `mas_tool.read_archive()` and
`simbin_text_tool.read_vrl()` examined all 465 ATLN4 VRLs and all 129 map
BMP members. **Observed:** 451/465 raw VRLs contain one or more ASCII tokens
matching an ATLNMAP BMP stem; `TRK01.VRL` contains `ROADA`, `RSA`, `GRASA`,
`DIRTB`, `ROADPC`, `ROADPA`, `CWALA`, `TIREA`, `SANDA`, `TIREAT`, and `WOODA`.
These names occur near the end of the file (for TRK01, offsets `0x46a0`–
`0x472b`), after the exposed VRL arrays, so the prior statement that the
VRLs have no direct map-name evidence is too broad. This does **not** yet
establish how names map to faces or GTR2 materials.

The exposed `group_ids` array has 23,155 vertex values across the family,
with IDs 0–12; IDs 1–6 are common and 7–12 sparse. In TRK01 the tail contains
11 null-padded map-name strings while the group IDs reach 10. The relation
between the per-vertex IDs, other post-array records, and this string table
is not decoded. Testing every ID as a direct texture index would therefore
be guesswork. The current converter still emits one template material per
mesh and does not use these strings.

Additional table-shape check on `TRK01`, `TRK10`–`TRK12`, `FNCE01`, and
`SIDA08`: table entries 15/16 act as a count/offset pair (91 records for
TRK01, 62 for TRK10, 60 for TRK11/12, 6 for FNCE01, and 131 for SIDA08).
Entries 16–23 delimit eight same-count 32-bit arrays. In TRK01 their observed
value shapes are respectively mostly 3/4, multiples of 4 up to 340, values
0–88, float-like bit patterns, three all-zero arrays, and a constant 52.
This locates structured post-array records but does not identify their field
semantics; no array was treated as a material map. Repeated TRK11/TRK12 table
shapes match, while their float-like array values differ, making that pair a
useful control for later field tracing.

The string check was then restricted to the tail beginning at
`table[23] + table[15] * 4`, after the final examined count-sized array.
It still finds matching ATLNMAP stems in **451/465** VRLs. Across those same
files, the number of distinct matching stems equals the number of distinct
per-vertex group IDs in only **103/465**; e.g. TRK01 has 11 stems and 8 IDs,
FNCE01 has 1 stem and 2 IDs, and SIDA08 has 15 stems and 6 IDs. This rejects
the simplest one-stem-per-used-ID cardinality model, but does not rule out a
table translating group IDs to one or more map names. The tail start is a
structural boundary inferred from table offsets, not a decoded string-table
field.

**Next discriminating probe:** trace the remaining table entries and
post-array record boundaries in several VRLs, then establish whether IDs
index the name table or whether a face/group table supplies a separate map.
Compare repeated mesh families (e.g. `TRK10`, `TRK11`, `TRK12`) and their
table shapes before changing `read_vrl()` or the GMT material writer. No
converter code changed and no tests/runtime runs were performed in this
probe.

## 2026-12-27 post-array record structure (initial inference)

On `TRK01`, `TRK10`–`TRK12`, `FNCE01`, and `SIDA08`, table entries 13/14
form a count/offset pair. Reading `count` records at that offset as `<4f>`
gives finite xyz vectors of unit length and `w=0` for every record in all six
files (counts: 89, 62, 60, 60, 6, 114). This is strong evidence that this
array stores directions/normals, though exact semantic role is still inferred.

Entries 15/16 form another count/offset pair. For the same samples, entry 16
is 3/4 (and also 5/8 in SIDA08); entry 17 is an index offset; entry 18 is an
in-range reference to the direction-vector array (0..count-1). Each
`index_offset + entry16` is within the decoded index buffer in these six
files. This is consistent with per-face records carrying primitive size,
index-buffer offset, and normal reference, but field meanings remain
unverified. Entry 19 decodes as finite floats in all six samples (TRK11
range -31.362..18.135); it could be a geometric scalar such as a coordinate,
but its meaning is unproven. Entries 20–23 do not expose a direct texture
index in these observations. This narrows the next probe to the per-vertex
group block and tail name records rather than assigning textures based on the
direction/group arrays.

## 2026-12-27 face offsets versus per-vertex group IDs

Using the inferred face records (`size=table[16]`, `index_offset=table[17]`,
`direction_ref=table[18]`), `size` + `index_offset` spans the decoded index
buffer exactly in the six sampled VRLs: sums of polygon sizes equal the full
index count, with no out-of-bounds slices. This supports the face-record
interpretation (still inferred). Looking up `group_ids` for the indexed
vertices shows a single group value on only 22/91 TRK01 faces, 20/62 TRK10,
24/60 TRK11, 24/60 TRK12, 4/6 FNCE01, and 50/131 SIDA08. Most sampled faces
therefore mix per-vertex group values, so this array cannot be used directly
as a uniform face material selector under this layout interpretation. It may
serve another vertex-level role or require additional conversion semantics.
No material mapping was implemented.

## 2026-12-27 per-face texture selector found in VRL tail

**Verified layout relationship:** after the eight count-sized arrays beginning
at table entries 16–23, the next `face_count` u32 values start at
`table[23] + face_count * 4`. Immediately after that array, null-padded BMP
stems occur in first-seen order. For all 451 ATLN4 VRLs with recognized
ATLNMAP stems, the u32 values are contiguous `0..name_count-1`; every value
is in range for that ordered name list, and the selector count equals the
inferred face-record count. Examples:

- `TRK01`: 91 selectors, IDs 0–10, then 11 names beginning at `0x46a0`
  (`ROADA`, `RSA`, `GRASA`, `DIRTB`, `ROADPC`, `ROADPA`, `CWALA`, `TIREA`,
  `SANDA`, `TIREAT`, `WOODA`). The selector array begins at `0x4534`.
- `TRK10`: 62 selectors, IDs 0–7, then 8 names.
- `FNCE01`: 6 selectors, all zero, then the sole name `FENCEA`.
- `SIDA08`: 131 selectors, IDs 0–14, then 15 names.

This resolves the earlier apparent contradiction: the decoder's
per-vertex `group_ids` are not a uniform face-material selector, but a
separate post-array face-count-sized index array is. **Interpretation:** the
array selects the corresponding ordered texture-name slot per face. This is
strong corpus evidence, but no converter output or GTR2 runtime check has yet
validated the mapping. Fourteen VRLs had no recognized map-stem tail and
remain unclassified. The next implementation should expose these face
selectors and ordered names, split/assemble faces by selector into material
submeshes, preserve per-corner UVs, and validate output structure before any
runtime fidelity claim.

## Implementation boundary after selector discovery

Code-path inspection (2026-12-27) confirms `vrl_to_gmt.build_gmt()` currently
builds exactly one `GmtMesh` and `track_to_gtr2._convert_member_bytes()`
returns one GMT per VRL. `GmtMeshRecord.material_index` is available at
`raw[2]`; `gmt_format.relayout_gmt()` already packs any number of meshes and
preserves a supplied material tail, but it does not serialize an updated
material table. Therefore the selector finding requires more than renaming
the single placeholder material: group/duplicate triangle corners by face
selector, build one mesh record per used selector with rebased indices and
per-corner UVs, and build a valid multi-material tail from a stock GTR2
material template while updating material count/indices. ATLNMAP source BMPs
are already copied in the converted map archive, but whether target material
texture fields should retain `.BMP` or use another supported form needs an
isolated material-resolution/runtime check. Structural tests should first
prove selector parsing, per-selector geometry/UV preservation, material-index
validity, and reparse closure before rebuilding the full ATLN4 package.

## 2026-12-27 stock material-tail construction probe

Read-only inspection of `track_to_gtr2._gtr2_track_template()` shows a
2,500-byte GTR2 track GMT with one `RMBL8` material. Its material tail is
1,152 bytes: 8-byte header `07 00 04 00 01 00 00 00` (material count = 1)
followed by a 1,144-byte material record. The parsed record has shader
`L0NOLIGHTING`, one active texture `RMBLA.TGA`, and a 172-byte texture record;
`gmt_format.material_texture_records()` reports its exact field offset.
This provides a stock record to clone and patch for selector-specific texture
materials; the top-level count and each mesh's `raw[2]` would need to agree.
No writer currently serializes a material list. The template evidence does not
establish that the game resolves `.BMP` from the SCGT converted map archive,
so file-extension/runtime resolution remains a separate acceptance gate.

## 2026-12-27 texture-name slot width and selectorless residuals

For the 451 VRLs with recognized map stems, each name occurrence is aligned
at a 12-byte boundary relative to the first slot in the tail after the
selector array. The 14 files without names split into 13 small X-marker
VRLs (`XPIT*`, `XCHK*`, `XSTFN`; 4/8 vertices) with zero selectors and no
bytes after their selector arrays, and `CONE10.VRL` (239 vertices, 414 face
selectors), whose selectors are all zero and whose file ends exactly after
that array. An implicit single-material/default case is plausible for these
files, but the data does not identify a texture name. X-marker instances are
non-rendered SCN helpers; CONE10's rendered/texture role must be checked in
SCN before choosing fallback behavior. Do not treat missing names as a
parse error without that context. **The CONE10/SCN association in this
paragraph was later disproved by exact-name matching; see the correction
below.**

## 2026-12-27 correction: CONE010 versus CONE10

The preceding CONE10 classification was wrong because a substring search
matched SCN `cone010.vrl` to archive member `CONE10.VRL`. Exact
case-insensitive basename matching shows the SCN instance uses
`CONE010.VRL`; `CONE10.VRL` is a separate, unreferenced archive member.
`CONE010.VRL` has 20 vertices, 16 face selectors (all zero), and one ordered
texture name, `CONEA`, which exists in ATLNMAP.MAS. Its SCN instance is
`cone010` in `~atlndbx` with `SphereTarget=True`, `HatTarget=False`, and
`Response=Vehicle,Cone`. This resolves the referenced cone's single-material
choice to `CONEA`; the unreferenced 239-vertex `CONE10.VRL` remains an
unclassified archive member and does not require a track-instance fallback.
The 13 small X-marker VRLs remain the zero-selector/no-name helpers.

## 2026-12-27 reusable material-tail builder found

Repository search found existing proven template-clone builders that avoid
implementing a new GTR2 material serializer: `gtr1_to_gmt._template_material_info()`
extracts the 8-byte tail header, first raw material record, and active texture
field offsets; `build_gtr1_material_tail()` clones the record per source
material, patches name/texture fields, and updates the count. `mts_format.build_material_tail()` uses a similar record-clone approach. These are implementation precedents, though the GTR1 texture normalizer's DDS/animated-frame conventions should not be copied for SCGT BMPs. A small shared/public builder or SCGT-specific wrapper can clone the stock track material, set one texture field to the selected `<stem>.BMP`, and emit one record per used texture; use `relayout_gmt()` with meshes' `raw[2]` material indices. Remaining acceptance questions are supported `.BMP` lookup and shader/material suitability in GTR2. No code changed in this search.

## 2026-12-27 stock GTR2 BMP references and shader candidates

Bounded scan of all 78 stock GTR2 `GameData/Locations/**/*.gtr` archives
parsed 13,526/13,526 GMT members and inspected their active material texture
records. It found 87 active `.BMP` references, establishing that BMP filenames
are used in stock track material records. Profile by reference occurrence:
53 use one texture with `L0NOLIGHTING / L1DIFFUSET0 / L2USEVERTEXPIXEL`,
4 use one texture with `L0DIFFUSET0 / L1USEVERTEXONLY / L2USEVERTEXPIXEL`,
and 30 occur in a nine-record chain with
`L0CMAPT0 / L1CMAPADDALPHAREFLECTT0 / L2CMAPADDALPHAREFLECTT0` (repeated
slots refer to the same BMP). The current `RMBL8` fallback is
`L0NOLIGHTING / L1USEVERTEXONLY / L2DIFFUSET0`, so it is not the common
single-BMP chain. Candidate closer single-BMP material templates exist in
stock tracks, but source map alpha/shading roles have not been classified;
choose a template from actual image/material semantics and validate texture
closure/runtime before claiming fidelity. Stock BMP-reference evidence does
not by itself prove that converted ATLNMAP archive mounting or every SCGT BMP
resolves.

## 2026-12-27 SCGT raw BMP conversion hook added (untested integration)

`track_to_gtr2._decode_raw_bmp_member()` now tries the existing strict
`mas_tool.scgt_raw_texture_to_bmp()` decoder before the F1 2001 decoder. A
pre-change read-only corpus probe found 128/129 `ATLNMAP.MAS` payloads decode
with the SCGT function; `AMBC.BMP` (32x8, 779 bytes) is the single exception
and remains raw when neither decoder accepts it. Before this change the
track-conversion hook returned all 129 unchanged because it only called the
F1 decoder. The change mirrors the existing `mas_tool extract --as-bmp`
decoder order. No post-change tests or conversion runs were performed, so
integration and the AMBC exception remain unverified. Generated outputs were
not modified.

## 2026-12-27 AMBC inter-member-gap reconstruction wired (untested integration)

Further corpus lookup showed `AMBC.BMP` is referenced by `SIDC554.VRL`,
`SIDC13.VRL`, and `SIDB55.VRL` in ATLN4. Its short payload is repeated
identically across ATLNMAP, CHTAMAP, Hckamap, SEBAMAP, VEGAMAP, and octamap;
SECAMAP has a smaller analogous variant. The raw SCGT decoder rejects the
ATLN payload because it is 779 bytes (32x8 RGB requires 784 including the
16-byte header), and the five missing bytes are not trailing zero padding.
Project knowledge already documents that type-2 MAS stores those five bytes
in the gap before the next member and `mas_tool.reconstruct_type2_member()`
recovers the full payload for the previously studied AMBC samples. The track
conversion path now retries decode on reconstructed archive bytes after a raw
BMP decoder rejects an entry. This is a code-path change only: no post-change
test, conversion, or runtime check was run, so ATLN AMBC integration remains
unverified.

The reconstruction fallback is now guarded by archive metadata:
`entry.type == 2` and `entry.orig_size > len(entry.data)`. This matches the
observed ATLNMAP/CHTAMAP AMBC entries (`784` declared / `779` loaded) and
SECAMAP's `400` / `395` variant, and avoids rereading other archives for
unsupported but complete BMP payloads. Integration remains untested.

## 2026-12-27 VRL selector fields exposed by parser (untested)

`simbin_text_tool.read_vrl()` now returns `face_material_indices` and
`material_names` for the observed complete tail. The parser reads a
`table[15]`-length u32 array at `table[23] + table[15] * 4`, then requires the
remaining bytes to be exactly `(max(selector)+1) * 12` and decodes each
null-padded ASCII slot. Absent tails (X markers and unreferenced CONE10) keep
the selectors only when there is no trailing name data; malformed/nonmatching
tails return empty fields. The F1 2000 variant returns empty tuples. Existing
conversion behavior does not consume these new values. No post-change test or
corpus run was performed; named, zero-only, and malformed-tail cases need
structural regression coverage before downstream use.

## 2026-12-27 mixed polygon topology in current converter

A corpus-wide comparison of all 465 ATLN4 face-record tables with
`vrl_to_gmt.prepare_geometry_with_uvs()` found **252 VRLs with mixed polygon
sizes**. The source face sizes include 4,652 triangles, 9,928 quads, 66
six-corner faces, two five-corner faces, and one eight-corner face. The
current helper chooses one topology for the entire index buffer from total
index-count divisibility; among the 252 mixed-size files, 121 take its
all-quad branch and 131 its all-triangle branch, so each branch misreads at
least one source face size. This is a geometry correctness issue independent
of the new material selectors. A correct downstream path must use per-face
size/offset records, triangulate each polygon (fan for sizes >3 unless source
winding evidence says otherwise), and retain per-corner UVs and the selector
for that face. Structural tests are required before replacing conversion
behavior; no converter code changed in this finding.

## 2026-12-27 face-record partition validated corpus-wide

Validated all 465 ATLN4 VRLs and 14,649 inferred face records: for every file,
face offset/size slices are in record order, contiguous, in bounds, and cover
every decoded index corner exactly once. There are zero overlapping and zero
uncovered corner slots. The same corner positions index the per-corner UV
stream, so per-face triangulation can preserve UV association by emitting
corners in source order. Polygon-size histogram: 4,652 triangles, 9,928
quads, 66 six-corner, two five-corner, one eight-corner. This confirms the
face-table ranges are a safe partition input for a converter rewrite, while
the actual polygon triangulation/geometry output remains unimplemented and
must pass structural regressions first.

## 2026-12-27 n-gon winding and degenerate fan triangles

For the 69 faces with 5, 6, or 8 corners, compared fan-triangle cross products
to the stored face direction (`table[18]` -> direction table). All
nondegenerate fan triangles align with the stored direction; two SIDA08 faces
have collinear runs and produce zero-area fan triangles (one 8-corner, one
5-corner). Their source corner/UV records are distinct, so the degeneracy is
geometric rather than a repeated index. A future fan path should reject or
skip zero-area output triangles under an explicit structural rule while
keeping selector and UV alignment. This does not establish GTR2 runtime
acceptance; no converter change was made.

## 2026-12-27 ATLN4 selector and texture-use inventory

Read-only aggregation of the exposed selector/name fields across all 465
`atln.mas` VRLs and the BMP stems in `ATLNMAP.MAS` found 451 VRLs with names
and 14 without them (the 13 X-marker helpers plus unreferenced `CONE10.VRL`,
as classified above). The named VRLs use 15 selector IDs (`0..14`) and assign
14,205 face records to named textures. All 102 distinct referenced names have
matching BMP stems in the archive; the remaining 27 of 129 BMP stems are not
referenced by these VRL face selectors.

Named VRL material counts per mesh are: 1 selector/120 files, 2/98, 3/49,
4/35, 5/38, 6/45, 7/21, 8/15, 9/6, 10/8, 11/3, 12/9, 14/2, and 15/2.
There are no named meshes with exactly 13 distinct selectors. The 15 selector
IDs are local to each VRL's ordered name table, so they must be remapped when
packing material-specific output meshes; they are not global material IDs.
The 27 unused map files need not receive generated material records for this
ATLN4 VRL set, though keeping them in the copied archive is harmless and may
serve other content. This is an inventory result, not proof that GTR2 resolves
the converted `.BMP` stages or that a cloned stock shader renders the source
textures faithfully. No converter/output behavior changed.

## 2026-12-27 ATLN4 used-texture payload closure

Cross-referenced the 102 selector-used names above against `ATLNMAP.MAS` and
ran the existing SCGT raw-RGB BMP decoder over the matching source members.
There is exactly one map member per used name. **101/102** payloads decode
directly; `AMBC.BMP` is the sole exception and decodes after the existing
type-2 gap reconstruction restores its declared bytes. No used name is
missing, and no other referenced map needs a new decoder path in this
archive. This is source-payload evidence only: it does not verify converted
archive mounting, GMT material stages, GTR2 BMP resolution, or visual fidelity.
No code or generated output changed in this probe.

## 2026-12-27 VRL face-array decoding and selector-group preparation

`read_vrl()` now exposes the observed face-sized arrays at table entries 15–18
as `face_sizes`, `face_offsets`, and `face_directions`, in addition to the
existing `face_material_indices` and `material_names`. The SCGT parse-path
invariants bound these arrays by the declared face count. A separate
`vrl_to_gmt.prepare_material_submeshes()` helper uses the per-face size and
offset arrays to fan-triangulate in source order, groups by each VRL-local
selector, duplicates each emitted triangle's source corners to retain its
position/UV pairing, and skips zero-area fan wedges. It rejects ranges that do
not form a contiguous partition of the full corner stream. The helper was not
yet called by the GMT writer at this initial test gate; the later integration
below now invokes it for named SCGT VRLs.

Verification on 2026-12-27: parsed all 465 VRLs from
`../isimotor/SportsCarGtUsa/Mas/atln.mas`; every file exposed face metadata,
and every face range partitioned the index/UV corner stream without a
structural failure. All 451 named VRLs prepared successfully, covering 14,205
faces and producing 24,292 nondegenerate fan triangles after skipping four
zero-area wedges. The 14 no-name members were excluded from selector
preparation; integrated conversion keeps their previous one-material fallback.
Five focused
synthetic tests and the complete `tests.test_simbin_text_tool` plus
`tests.test_vrl_to_gmt` modules passed (42 tests total, 14.503 s). This is
structural offline evidence only; selector material-tail construction, BMP
stage resolution, shader suitability, and client rendering remained unverified
at that initial stage.

## 2026-12-27 Selector material writer and full ATLN archive closure

The SCGT named-selector branch in `track_to_gtr2._convert_member_bytes()` now
calls `vrl_to_gmt.build_material_submesh_gmt()`. For each selector used by a
VRL, the writer emits one mesh and one cloned material record, patches mesh
material indices and material/texture names, fans faces while retaining their
corner UVs, builds per-mesh Table A indices, reparses the GMT, and checks
material count/index/texture-stage consistency. SCGT selector IDs are local to
each VRL and are remapped by output material order. VRLs without recognized
names/selectors and the F1 2000 shifted variant remain on the old conversion
path.

The stock structural material clone is `Zhuhai.gtr::SHED1.GMT`, material
`TWRFENCE`: one active `TWRFENCE.BMP` record with stages
`L0DIFFUSET0/L1USEVERTEXONLY/L2USEVERTEXPIXEL`. It is one of four stock
single-BMP records found with the `L0DIFFUSET0` profile; the four occurrences
were `SHED1`, `SHED2`, `SHED3`, and `TOWER01` in `Zhuhai.gtr`. The common
single-BMP profile (`L0NOLIGHTING/L1DIFFUSET0/L2USEVERTEXPIXEL`) appeared in
53 occurrences. This supports stage/table shape and BMP handling, not semantic
fit for every SCGT surface.

All 129 `ATLNMAP.MAS` BMP payloads were checked: 128 decode directly as
24-bit uncompressed RGB with varied dimensions (the observed profile ranges
from 16x16 through 256x256); `AMBC.BMP` decodes after the documented SCGT
type-2 short-member reconstruction. The initial source-name closure check did
not yet inspect converted map bytes; the correction below covers that. Full
scratch conversion of `atln.mas`
completed 465/465 members with zero failures. Its 451 named VRLs produced
1,663 meshes, 1,663 materials, and 1,663 BMP references; every reference
matched an `ATLNMAP.MAS` member. The remaining 14 outputs used the previous
fallback. Persistent corpus regression covers the full archive and closure.

Final affected-module verification at that stage: `tests.test_simbin_text_tool`,
`tests.test_vrl_to_gmt`, and `tests.test_track_to_gtr2` passed 56/56 in
134.312 seconds. This establishes offline conversion and archive-name
closure only. No GTR2 session was run; MAS lookup of BMPs, visual texture
fidelity, shader suitability, and ATLN4 gameplay remain unverified.

## 2026-12-27 Type-0 equal-length compressed BMP correction

The full map-output regression found that reconstructed `AMBC.BMP` becomes an
822-byte Windows BMP whose zlib stream also happens to be 822 bytes. The
type-0 MAS table's `size == zsize` convention means “stored raw”; before the
fix, `mas_tool.write_archive()` wrote the zlib stream with those equal fields,
and readback returned a non-BMP payload beginning `78 9c`. The writer now
stores data raw when the compressed result is not strictly smaller. Rewriting
`ATLNMAP.MAS` through `track_to_gtr2.convert_mas()` and reading it back yields
**129/129** members beginning `BM`, including AMBC. The persistent full-ATLN
test checks all generated mesh texture refs against the converted output map
archive. This verifies archive bytes and names offline, not GTR2's runtime
lookup across the separate mesh and map archives.

After this correction, the affected modules (`tests.test_mas_tool`,
`tests.test_simbin_text_tool`, `tests.test_vrl_to_gmt`,
`tests.test_track_to_gtr2`) passed **72 tests, 1 skipped, 144.048 s**. The
single skip is the optional GSC archive cache test, whose corpus is absent.

## 2026-12-27 ATLN4 full package fallback texture closure

The first full package audit resolved all named BMP refs but found 12 active
`RMBLA.TGA` refs from no-name helper VRLs. The source track template's
Anderstorp location archive ships `RMBLA.DDS`, not `RMBLA.TGA`, and the SCGT
package already copied that DDS loose. The SCGT writer now processes complete
face arrays even when their name table is absent, emitting a single
`SCGT_FALLBACK` material using `RMBLA.DDS`. Named VRLs continue to emit their
selector-derived BMP materials. After this change, a scratch ATLN4 package
full closure audit reported 422/422 referenced GMTs parsed, 1,604/1,604
active texture refs resolved, zero unresolved texture names, zero unproven
shader stages, and zero missing MAS/TRK mesh refs. This is offline package
closure only; runtime archive lookup and visual fidelity remain open.

## 2026-12-27 ATLN4 BMP runtime condition A — global AMBC lookup failure

Fresh preregistration and evidence are in
`../../gtr2-project-archive/runtime-evidence/atln4-bmp-runtime-20261227/`.
The current selector-material package was regenerated from the read-only SCGT
`ATLN4.SCN`; all six installed package files and the converter report are
hashed in `pre_registration.json`. A 2.8 GB full-copy sandbox had zero
symlinks. The read-only Wine environment check passed 24/24. The one NVIDIA
`:82` condition used the installed Ferrari 550 control and a 90-second load
deadline; it exited after 31.1 seconds with **FAIL**, before
`PlayerFile::Restart`, without a minidump or render/telemetry evidence.

The captured `+file` log (45 MB) confirms GTR2 opened the copied
`ATLN4.trk`, `atln.gtr`, and `ATLNMAP.gtr` paths. The engine trace then reports
`CUBE error loading TRK file UserData\\Log\\tmp.TRK: Error loading global
material AMBC`. Wine's file trace shows repeated `AMBC.BMP` loose-path probes
ending with `STATUS_OBJECT_NAME_NOT_FOUND` (`c0000034`). This proves the map
archive file itself was found and opened, while the observed texture path
failed; Wine's file trace does not show whether GTR2 queried the archive member
before its loose-file fallback. It therefore does **not** establish that
archive-internal BMP lookup is generally unsupported.

The attempted condition is closed and will not be repeated. Its separately
registered one-variable follow-up added the exact `AMBC.BMP` payload as a loose
file under the copied ATLN4 location. That control reached `PlayerFile::Restart`
and removed the AMBC error; the short movement probe and limits are detailed
below. This diagnostic is not a production packaging change and must not
upgrade runtime acceptance or project maturity by itself.

## 2026-12-27 ATLN4 loose-BMP and short-input controls

The one-file follow-up is archived at
`../../gtr2-project-archive/runtime-evidence/atln4-bmp-runtime-20261227/loose-ambc-control/`.
With the exact 822-byte `AMBC.BMP` extracted from the converted map archive and
copied loose under the ATLN4 location, the prior global AMBC error disappears.
Wine `+file` records a successful loose open (`ret 0`); the game reaches
`PlayerFile::Restart`, builds a 445,224-byte HAT, produces a nonblack drive
frame and live Ferrari 550 telemetry, with no minidump. The raw smoke runner
says FAIL because its `cube_errors` collector includes an unrelated
`SteeringAnim Error loading ExtDriver-ShiftR_M.lma` warning. Review of the
registered criteria therefore records `PASS_DIAGNOSTIC`, not a general Level 5
or production-package promotion. The archived frame shows cockpit and sky but
no track surface, so it does not prove visible BMP fidelity. The successful
loose-file open demonstrates the treatment was used; it does not prove that
all BMP members inside `ATLNMAP.gtr` are unresolvable.

A separately registered input probe at
`../../gtr2-project-archive/runtime-evidence/atln4-bmp-runtime-20261227/short-drive-control/`
held clutch Q, selected first gear F, and applied 2.0 s mouse throttle. XZ
position changed by **0.602 m** and gear changed 0→1; final speed and RPM were
zero. This passes the preregistered short movement threshold only. No lap or
sustained-driving claim. Same non-material steering-animation warning remains;
no minidump or global AMBC error was observed. Current next question is the
GTR2 global-material/texture lookup path: distinguish archive-member handling
from the loose fallback using stock archive controls, then resume project-wide
breadth. All three runtime conditions are closed and must not be retried.

## 2026-12-27 stock BMP payload control review

The structural stock candidate `Zhuhai.gtr::SHED1.GMT` contains material
`TWRFENCE` with a `TWRFENCE.BMP` texture record, but the selected
`Zhuhai.gtr` archive (type 0, 787 members) contains no `TWRFENCE.BMP`, and a
case-insensitive filename scan of the entire read-only GTR2Steam tree found
no loose or archived file with that stem. Thus this is a shape/material-table
example only, not a controlled runtime BMP payload or proof that a stock
bitmap reference resolves. Keep the 87 stock active-BMP-reference inventory
separate from texture-payload existence and runtime resolution. Next useful
control must pair a stock BMP reference with an actual payload and document
which archive or loose search path supplies it, or pursue the consumer lookup
path directly.


## 2026-12-27 selector-material regeneration across SCGT layouts

A serial fresh conversion via `track_audit_harness.run_case` covered all 40
SCN4 highest-detail layouts with five GMTs sampled per package audit. All 40
package audits reported zero structural problems. Summed per-layout counts are
26,796 VRL conversions, 5,113 copied-member placements, and 21,195 emitted TRK instances.
This package-level check applies the selector-material writer beyond ATLN4.

The counters are not a complete closure result: per-layout archive summaries
sum 267 failed-member counts and 166 omitted unresolved OBJ instances across
repeated conversions, without deduplicating member identities. Sampled texture
checks covered 1,078 refs and found `cloudb.bmp` unresolved in LIMV4, LIMW4,
MOSP4, MOSW4 and RMSP4. Full texture closure outside ATLN4 remains unproven.
The report is `../../gtr2-project-archive/conversion-reports/tracks/
scgt_track_selector_sweep_20261227.json`.


## SCGT `cloudb.bmp` source-asset check (2026-12-27)

Searched loose SCGT filenames and archive member names across the 61 local
SCGT MAS files. No exact `CLOUDB.BMP` member appears in the map archives used
by the five sampled cases: LIMV/LIMW maps contain only `CLOUDB00.BMP` and
`CLOUDB01.BMP`, MOSP has no cloudb member, MOSW has the numbered pair, and
RMSP plus shared Mospmap has no cloudb member. Exact `CLOUDB.BMP` exists in
unrelated ATLNMAP and CHTAMAP archives, with different payload hashes. Those
are not evidence for cross-layout substitution, and the numbered files are
not proven equivalent to the base name. Keep the five sampled references
classified as source-asset gaps unless a material/animation mapping establishes
a valid source payload. Details are embedded in the all-layout sweep report.


## Track audit harness status correction (2026-12-27)

The 40-layout sweep showed the harness could label a converted case `clean`
while the converter summary carried nonzero `failed_members`.
`track_audit_harness.run_case()` now reports `conversion_failure_count` and
uses `review` when explicit failed-member/mesh counters are nonzero, even if
the structural package audit has no problems. Regression: two failed members
plus a zero-problem audit must yield review; `tests.test_track_audit_harness`
passed 10/10. Re-running the sweep gave 28 clean and 12 review cases, with
40/40 structural audits clean. The statuses describe separate evidence layers.


## 2026-12-27 two-corner SCGT face records and source residual

The all-layout selector sweep exposed 78 unique failing archive/member pairs
when the 40 selected scenes' 53 referenced MAS archives were deduplicated.
Seventy-seven members parsed as SCGT VRLs but included contiguous two-corner
face records. Those records consume valid corner/UV ranges and cannot form a
triangle; the selector preparer now accepts them and counts/skips them. The
remaining `VEGA.MAS::FNCE02.VRL` returns no VRL parse. After the fix, a fresh
40-layout run reported 38 clean and 2 review cases (one failed source member
used by two layouts), zero structural audit problems, and the previous 27,061
per-layout VRL conversion total. The 2-corner change has a synthetic regression
and the combined affected modules passed 22/22.


## 2026-12-27 VEGA fence VRL auxiliary-map bound correction

The remaining selected-layout conversion failure `VEGA.MAS::FNCE02.VRL` was
not another face-topology issue. In the local read-only archive, the member is
3,344 bytes and its 24-u32 table at +60 describes 24 vertices, 48 corner
indices, and 12 face records. Vertex indices are within 0..23, the two UV
arrays are finite, and face sizes/offsets form twelve contiguous quads covering
all 48 corners. The per-vertex auxiliary map begins with zero but reaches 57;
nearby `FNCE01/03/04` fence VRLs pass the previous `max(map) <= index_count`
check. No code consumes this map in geometry conversion, so the comparison to
the distinct corner count was removed while the zero-origin invariant remains.

The parser now returns the valid mesh fields; this does not establish the
auxiliary map's meaning or endorse its values as corner indices. A corpus
regression pins the measured counts and confirms the map maximum is 57. Quick
tier passed 625/625 (one optional skip; 156.1 s) and normal passed 844/844
(three optional skips; 722.3 s). The fresh serial 40-layout package sweep then
reported 40 clean / 0 review, 27,063 VRLs converted, 5,113 copied-member
placements, 21,361 instances, 0 failed members, 0 omitted OBJ instances, and
0 structural audit problems in 230.68 s. Five-GMT samples remain 1,078 active
texture refs with `cloudb.bmp` unresolved in five layouts; the source-asset
check above still rejects unsupported cross-layout substitutions. Runtime
acceptance and full texture closure remain separate.


## 2026-12-27 SCGT full material-closure sweep

A fresh serial conversion plus `track_package_report.audit_package(...,
full_material_closure=True)` covered all 40 SCN4 layout packages. All
**21,338/21,338 unique TRK-referenced GMTs** parsed; **73,029/73,097 active
texture refs resolved**, with 32/40 layouts fully closed. The residual 68
occurrences are `FLGA.BMP` (52) and `FLGB.BMP` (16) in OCTA/OCTN/OCTV/OCTW
and SEBA/SEBN/SEBV/SEBW. The source `octamap.mas` and `SEBAMAP.MAS` member
tables contain neither exact name. `FLGA.BMP` also occurs in unrelated SCGT map archives, but those package
contexts do not prove compatible content; no substitution was made. `FLGB.BMP`
was absent from all 61 recursively scanned SCGT MAS member tables.

The previous five-GMT sample's `cloudb.bmp` misses in LIMV4/LIMW4/MOSP4/MOSW4/
RMSP4 do not reproduce with full package context: those five layouts resolve
all active texture refs. This is a sample limitation, not evidence that their
source map assets are absent. All packages had zero structural audit problems
and zero unproven-stage or stage-sequence findings. Full closure evidence:
`../gtr2-project-archive/conversion-reports/tracks/
scgt_full_texture_closure_20261227.json`. This is offline material closure
only; runtime lookup/rendering is a separate question.


## 2026-12-27 verified shared FLGA carryover

The 52 missing `FLGA.BMP` occurrences across OCTA/OCTN/OCTV/OCTW and
SEBA/SEBN/SEBV/SEBW were traced to an exact-name asset carried by eight other
SCGT map archives. The eight raw entries are byte-identical (1,552 bytes,
SHA-256 `bcc184452a6e9c0c93630fa6ef6860106d90da2df0d0cdbd03e9c17931916cbe`).
A recursive scan parsed all 61 SCGT MAS archives without errors and found no
`FLGB.BMP`. `scgt_track_to_gtr2.py` now verifies every measured FLGA source
against the digest and adds the decoded BMP only to OCT/SEB map outputs. A
fresh 40-layout full-closure run parsed 21,338/21,338 unique referenced GMTs;
73,081/73,097 active texture refs resolved, leaving 16 FLGB refs. The 32/40
fully closed layout count is unchanged because FLGB is referenced in each of
the same eight packages. All 40 outputs had zero conversion failures and
structural problems. Offline closure does not prove rendering; the prior ATLN4
runtime remains the only SCGT runtime evidence, with visible BMP fidelity open.
Evidence: `../gtr2-project-archive/conversion-reports/tracks/
scgt_full_texture_closure_20261227.json`.
## 2026-12-29 ATLN4 compressed-member discriminator

The previously failing archive-only ATLN4 package stored reconstructed
`AMBC.BMP` as the sole raw member of `ATLNMAP.gtr` (`size=zsize=822`);
the other 128 members were compressed. A scan of 255 stock GTR2 archived BMP
members found none with equal size fields. A stock Ferrari 360 cockpit GMT
references `MIRROR.BMP` through `STEX.GTR`, confirming a valid car archive BMP
control, but a scan of 13,528 stock track GMTs found no matching archived
BMP payload for their 87 active BMP slots. The car control does not establish
the track loader behavior.

An alternate zlib stream with level 3, window bits 15 and memory level 2
encodes the exact AMBC payload in 798 bytes. The canonical type-0 repack kept
all 129 member names, order, types and decoded SHA values unchanged, while
AMBC's `zsize` became 798. A single preregistered full-copy Wine run with
that archive and no loose AMBC reached Restart in 35.1 s, built a 445,224-byte
HAT, had zero minidumps or AMBC/CUBE material errors, and showed a 94.67%
nonblack drive frame with Ferrari 550 telemetry. Loose AMBC probes still
failed. The runner's raw FAIL classified the known unrelated
`ExtDriver-ShiftR_M.lma` warning as a CUBE error; reviewed registered
load/render/telemetry criteria passed. This implicates raw type-0 member
handling under this Wine path, without proving internal archive lookup,
texture fidelity, sustained driving or native-Windows acceptance.

The production `mas_tool.write_archive` fallback now tries the smaller
alternate encoding only when default compression does not shrink a type-0
member. A synthetic roundtrip test and 863-test normal regression passed.
Writing the original 129 decoded members with this code produced the exact
Wine-tested archive SHA-256 `13512bd09c9a45fee257f37d3e9d0ba41565db64d144d95b6a8a929a83e56189`.
Registered inputs, full package hashes, trace, Wine file log, images, raw and
reviewed verdicts are in
`../gtr2-project-archive/runtime-evidence/atln4-ambc-compressed-member-20261229/`.

A fresh ordinary `scgt_track_to_gtr2.py --scn ATLN4.SCN --generate-aiw auto`
run then emitted six files with zero converter errors. Five files exactly
match the earlier Wine package, and generated `ATLNMAP.gtr` exactly matches
the successful compressed-member variant. Independent closure found 422/422
local GMT names, ten additional stock `Skies_North.gtr` sky names, and
1,604/1,604 active local texture refs resolved. This establishes converter
integration with the tested archive bytes; it is not a new runtime or surface
appearance test. Detailed report:
`../gtr2-project-archive/conversion-reports/tracks/scgt_atln4_type0_integration_20261229.json`.

## 2026-12-29 ATLN4 camera-view ground diagnostic

A registered, fresh full-copy Wine 11.22/NVIDIA `:82` run used the exact six-file
converter package above and stock GTR2 EXE. Three successful 0.35 s
`Shift_L` taps of the PLR `(0,42)` Change View binding produced visibly
different cockpit, nose and chase views. The nose views' lower center region
was 100% near-black, and the chase view showed the Ferrari against black
ground; no identifiable road appeared. `PlayerFile::Restart` occurred at
34.1 s, Ferrari telemetry stayed at `(12.22,-1.74,-8.58)`, a 445,224-byte HAT
was built, and no minidump or AMBC/CUBE material error occurred. The runner's
raw FAIL again counted the unrelated `ExtDriver-ShiftR_M.lma` warning.
Evidence: `../gtr2-project-archive/runtime-evidence/atln4-camera-view-20261229/`.
This confirms a surface-render concern across camera positions, not its cause.

Offline, the spawn is 0.340 m above `TRK10.gmt` mesh 0 triangle 4 (`ROADA`),
whose stored normals point upward. Converted TRK10 has 85 source shared
vertices/242 corners/62 faces split into eight selector submeshes; output
positions, indices and UVs match source `atln.mas::TRK10.VRL` (float tolerance
`1e-5`, indices exact). `ROADA.BMP` decodes as nonblack 128×128 RGB (mean
107.4/102.6/108.1), all vertex colors are white, and TRK marks TRK10
CollTarget/HATTarget true. Stock Donington road triangle winding is likewise
inverted relative to upward normals, so index reversal is unsupported.

The ROADA material uses stock `Zhuhai.gtr::SHED1.GMT` fence profile
`TWRFENCE`, flags `0x68900803`, stages
`L0DIFFUSET0/L1USEVERTEXONLY/L2USEVERTEXPIXEL`; its suitability for an
asphalt road is unproven. Stock Donington road uses `0x68900003`/
`L0NOLIGHTING` plus DDS bump/spec stages; 53 sampled stock single-BMP
materials use a simpler unlit profile. A one-material private variant is
registered in `docs/current-mission.md` to distinguish this profile from
broader scene/lookup causes. No surface fidelity, sustained driving, lap or
native-Windows claim follows from these observations.

The preregistered one-material diagnostic variant used stock GTR2
`Hockenheim/GPHockenheim.gtr::BIGSTAND02.GMT` material 8
(`L0NOLIGHTING/L1DIFFUSET0/L2USEVERTEXPIXEL`, flags `0x68900003`), renamed
only its material and texture slots to `ROADA`/`ROADA.BMP`, and replaced the
1,144-byte first material record of TRK10. Independent archive readback found
only `TRK10.gmt` changed among 465 members and no change outside its
material span `[29052,30196)`; geometry, other seven materials, and AIW were
unchanged. In the single matched Wine run, Restart, HAT, car telemetry and
three changed views all reproduced without minidumps or material errors, but
the nose views still had 100% near-black lower-center ground. This weakens
that particular stock unlit BMP profile as a fix. It does not settle BMP
lookup, scene draw visibility, lighting or other material profiles. No
production material change was made. Variant audit and matched runtime:
`../gtr2-project-archive/runtime-evidence/atln4-road-material-variant-20261229/`.

A separate TRK-only diagnostic removed the ten source `Group=~atlndb*`
wrappers (each name/open/close line) while preserving all 432 ordered
`MeshFile` refs, `Instance` blocks, archive mounts and every other line. The
stock GTR2 Locations TRK name scan found no `Group=` declarations, making
this a plausible control, but the matched Wine camera run again showed black
ground with stable Ferrari telemetry, the same 445,224-byte HAT, no minidumps
or material errors. This weakens group rendering as the cause; no converter
change was made. Audit/diff, registration and screenshots:
`../gtr2-project-archive/runtime-evidence/atln4-group-unwrapped-20261229/`.
