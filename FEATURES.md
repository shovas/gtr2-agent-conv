# Features

End-user guide to what you can ask an agent to do with this repository. This project is WIP; features marked **partial** have known gaps.

## Report project progress by game and content category (partial)

**What it does**: Counts the currently catalogued isiMotor source products
(excluding GTR2), then summarizes evidence for tracks, cars, talent, and other
asset categories. It reports a coarse project completion proxy: the percentage
of catalogued products whose tracks and cars are both at Level 4 offline
conversion maturity. Per-product scores and 100/75–99/50–74/25–49/1–24/0%
bins make the unfinished titles visible. Runtime evidence and the detailed
asset counts remain separate; the proxy excludes minor assets and runtime
playability. A read-only census now classifies loose files, readable archive
members and listed embedded resources into geometry, texture/material,
animation, audio, UI, video, replay/telemetry, documentation, configuration,
archive, runtime and unclassified categories. It shows shared roots and opaque
package limits, and keeps unresolved records visible as inventory debt.
Observed file records remain explicitly `not_assessed` for conversion until
category-specific evidence is connected; that state does not mean failed.

**How to ask**:
- "Give me a progress report."
- "Show the progress report as Markdown."

**Commands**:
- `python3 progress_report.py`
- `python3 progress_report.py --format markdown`
- `python3 progress_report.py --format json`
- `python3 progress_report.py --game f12001`
- `python3 progress_report.py --category tracks`
- `python3 progress_report.py --category geometry_mesh`
- `python3 progress_report.py --game f12001 --category cars`
- `python3 progress_report.py --game ams --category other_unclassified`
- `python3 progress_report.py --check`
- `python3 progress_sync.py --dry-run` (preview normalized snapshot)
- `python3 progress_sync.py` (refresh from archived reports)
- `python3 file_inventory.py scope` / `scan` / `classify` (explicit census workflow)

The protocol and metric boundaries are documented in
[`docs/progress-reporting.md`](docs/progress-reporting.md).

## Convert ancestral SCGT track meshes to GTR2 GMT (partial)

**What it does**: Converts decoded Sports Car GT `.vrl` meshes into GTR2-layout `.gmt` files. For named SCGT track faces, it preserves per-face texture selection, fan-triangulates mixed polygon sizes, transfers per-corner UVs, and emits matching GTR2 meshes/materials that reference the source BMP maps. ATLN converted 465/465 VRLs offline, with all 1,663 generated map references found in the converted `ATLNMAP.MAS`; all 129 output maps read back as valid BMPs. ATLN4's 422 referenced GMTs have 1,604/1,604 active texture refs resolved offline.

**How to ask**:
- "Convert this `.vrl` to a GTR2 `.gmt` using a real GTR2 GMT as a structural template."

Generic VRL conversion and SCGT selector-specific conversion use real GTR2 structures and reparse their outputs. Material shader fit, in-game BMP archive lookup, rendering fidelity, and complete playable track acceptance remain unverified.

## Convert SCGT track layouts to GTR2-layout packages (partial)

**What it does**: Converts Sports Car GT `Scene.mas` track layouts from SCN geometry + archive VRL/texture data into GTR2-style TRK/GDB/geometry packages. The batch mode converts all 40 layouts at the highest-detail SCN4 scene variant (audit-clean aside from known source-side invalid VEGA `FNCE02.VRL`). An **opt-in experimental** AIW generator (`--generate-aiw`) can emit a syntactically complete AIW with documented fabricated fields (offline structural/semantic checks pass for 27/27 track AIWs); runtime/semantic correctness is unvalidated.

**How to ask**:
- "Convert all Sports Car GT track layouts at highest detail into GTR2-layout track packages."
- "Generate an experimental SCGT AIW for a layout (offline only, not runtime-validated)."

## Convert GTR1 third-magic meshes to GTR2 GMT (partial)

**What it does**: Converts GTR1 third-magic `.gmt` meshes (inside `.gtr` archives) into GTR2-layout GMTs, merging descriptor submeshes into one mesh. Positions and unit normals come from corpus-verified descriptor fields; triangles are rebuilt from the descriptor index lists.

**How to ask**:
- "Convert this GTR1 `.gmt` to a GTR2 `.gmt` using a real GTR2 GMT as a structural template."

Vertex fields 9/10 are decoded as UV pairs and written into the GTR2 UV block; descriptor-less meshes have no UV source and are left unchanged.

For complete GTR1 track folders, the converter keeps stock procedural `MATH` material fields and uses uniquely mounted, same-stem source DDS images for legacy TGA/BMP names. A full offline sweep converted 33,130 source GMTs; at least 6,456 active image references across 14 locations still need source-backed resolution, pending a strict mount audit.

## Transfer engine and gearbox physics values (partial)

**What it does**: Copies a car's engine and gearbox settings from a `.eng` or `.grb` file into a GTR2 template. Torque curves and per-section gear-ratio tables are replaced in full, single settings are value-transferred, and GTR2-only settings stay intact. JCA-encrypted source files are handled automatically.

**How to ask**:
- "Transfer this Race07 `.eng` torque curve into a GTR2 `.eng` template."

**Commands**:
- `python3 text_convert.py <source.eng> --phys-to-template <GTR2.eng> [output.eng]`

## Check converted vehicle physics (partial)

**What it does**: Derives independent physical quantities from a converted car — power from the torque curve, speed by gear from the gearbox ratios, suspension frequency, acceleration and braking — and compares them with the car's declared horsepower and its source configuration. Reports implausible combinations rather than assuming identical key names mean identical physics.

**How to ask**:
- "Check whether the converted Amazon's physics values are still plausible."

**Commands**:
- `python3 vehicle_physics_checks.py <car-tree> --compare <source-car-dir>`

## Convert a whole Race07 game tree (partial)

**What it does**: Converts every available Race07 location and car into a GTR2 tree in one resumable run. It records what has already been converted, skips unchanged inputs, caches asset hashes, and writes a consolidated report of converted/invalid items and unresolved resource references. Runs can be limited or previewed, and independent items can be converted in parallel to shorten whole-game refreshes. With `--generate-hat` it also writes validator-clean GTR2 HATs for tracks whose layouts match a stock GTR2 reference; enabling the option invalidates resumed track items so they are rebuilt with HATs.

**How to ask**:
- "Convert all Race07 tracks and cars into `/tmp/race07_gtr2`, resuming if interrupted."
- "Refresh the converted cars with two worker processes."
- "Convert the whole Race07 game and generate HATs for the matched tracks."

**Commands**:
- `python3 race07_whole_game.py <Race07GameData> <output> [--kind track|car|both] [--limit N] [--dry-run] [--jobs N] [--generate-hat] [--hat-template HAT] [--hat-dry-run]`

`--jobs` accepts 1 (default, in-process) through 4; results are identical regardless of worker count.

## Convert a whole rFactor game tree (partial)

**What it does**: Converts every rFactor location tree (all 16 vanilla locations, including their layout variants) into a GTR2 tree in one resumable run. It archives and semantically re-lays-out GMTs, converts commonmaps, rewrites SCN to TRK, adapts GDB/AIW keys from GTR2 templates and folds TDF track variables into the GDB. Each result is structurally validated; a manifest skips unchanged locations on later runs.

**How to ask**:
- "Convert all rFactor vanilla tracks to `/tmp/rf1_gtr2` and tell me which failed validation."
- "Resume the rFactor conversion and only refresh Barcelona."

**Commands**:
- `python3 rf1_whole_game.py <RF1GameData> <output> [--only NAME] [--limit N] [--dry-run] [--no-resume] [--templates DIR]`

## Convert a whole GT Legends game tree (partial)

**What it does**: Converts every GTL location tree into a GTR2 tree in one resumable run. Layouts are rewritten, archives repacked as GTR2 `.gtr`, and GDB/AIW/ANI/CAR/RCD/HDC/AUD configs adapted from same-name GTR2 counterparts or 3Anderstorp substitutes. Where selected mounts prove a unique source DDS for a legacy texture name, the converter updates the material reference. An explicit stock TeamMaps2 option resolves truck image filenames using GTR2 stock DDS; those images differ from GTL source bytes. Each result is structurally validated and a manifest skips unchanged locations. A fresh 11-root offline audit resolves 60,368/60,540 broad active texture slots by default, or 60,530/60,540 with the option; runtime and visual fidelity remain open.

**How to ask**:
- "Convert all GT Legends tracks to `/tmp/gtl_gtr2` and report validation problems."
- "Resume the GTL conversion but only refresh Monza."

**Commands**:
- `python3 gtl_whole_game.py <GTLGameData> <output> [--only NAME] [--limit N] [--dry-run] [--no-resume] [--stock-teammaps2-truck-aliases]`

## Convert a Race07 / rFactor-style car tree to GTR2 (partial)

**What it does**: Converts a car directory into GTR2 layout. It decrypts JCA-wrapped configs/textures, expands `.car` include stubs into standalone files, preserves the car's own physics and cockpit values while adding only missing GTR2 keys, packages meshes and textures into `.gtr` archives (including shared source `.mas` archives), and wires them into `.cas`. For `.veh`-based families (rFactor/GSC/AMS/SCE/Copa) it converts `.veh`→`.car`, `.hdv`→`.hdc`, engine/gearbox/damage/head/suspension/tire/audio/graphics configs to `.eng/.grb/.dmg/.hed/.sp/.tyr/.aud/.cas`, and rewrites file references. Validation checks every archive, requires car/graphics/physics files and rejects stale source archive references. For `.veh` trees under SCE/Copa/AMS `GameData/Gamedata` layouts, missing vehicle configs embedded in the shipped EXE are automatically overlaid (AMS `.index` GUID key mapping + LZMA solved 2026-12-15); explicit `--embedded-exe`, `--content-root`, and `--no-auto-embedded` options support relocated/mod layouts. Legacy GTL/GTR1/GSC-family car trees are also handled: gMb-encrypted configs decrypt, loose old-layout `.gmt` members convert, and mid-name `<N>` style tokens resolve numbered variants. In-game acceptance verified for the Race07 BMW 320si 2008: the converted car loads in the pristine GTR2 client and completes a full lap (cockpit + live telemetry evidence); other cars are converted/offline-validated by the same pipeline but not individually driven, and some third-party corpora lack source `.hdv` physics files.

A full offline Race 07 car audit now covers all 119 model roots and 823
cars: 11,828/11,828 selected GMT occurrences parse, and 55,578/55,827
active image references resolve. Eighty-six roots pass strict selected
material closure; remaining image and unsupported-slot gaps are recorded
in the mission. This sweep does not extend the individual runtime result.

**How to ask**:
- "Convert the Race07 Amazon car into `/tmp/gtr2_amazon`."

**Commands**:
- `python3 race07_vehicle_to_gtr2.py <source-car-dir> <output-dir>`
- `python3 vehicle_to_gtr2.py <source-car-dir> <output-dir>`
- `python3 vehicle_batch.py --family <name> [--limit N] [--exact-key MODEL] [--report out.json]` (resumable batch; repeat `--exact-key` for an exact model set)
- `python3 vehicle_package_report.py <converted-car-tree> --source <source-dir> --json`
- `python3 vehicle_package_report.py <converted-car-tree> --full-material-closure --json` (all selected car image references, offline)
- `python3 install_tree.py <target-GameData> --car <car-pkg> --track <track-pkg> [--talent-source <source-Talent>] [--dry-run]`
- `python3 vehicle_metadata_report.py <converted-car-or-talent-tree> [--kind car|talent] --json`
- `python3 install_tree.py <GameData> --audit-existing [--sample-gmt 0]`
- `python3 track_metadata_delta_report.py --case FAMILY,NAME,SOURCE_DIR,CONVERTED_DIR --json`
- `python3 track_source_gap_report.py --json`
- `python3 audio_ui_inventory.py --family <name> --json`
- `python3 audio_ui_inventory.py <converted-car> --converted-root <source-car> --json`
- `python3 physics_compat_report.py --family <name> --json`
- `python3 scgt_vehicle.py <SportsCarGtUsa>/dat/VEHICLE.MAS --cdb <SportsCarGtUsa>/Mas/CDB.MAS`
- `python3 scgt_car_to_gtr2.py --all --vehicle-mas <SportsCarGtUsa>/dat/VEHICLE.MAS --cdb-mas <SportsCarGtUsa>/Mas/CDB.MAS --cmaps-mas <SportsCarGtUsa>/Mas/Cmaps.mas --output-dir <output>`
- `python3 track_reject_triage.py --family ams --max-archives 5 --sample-per-archive 20 --json`
- `python3 track_coverage_report.py --json`
- `python3 media_gap_report.py --max-archives 5 --json`
- `python3 vehicle_source_gap_report.py --family sce --family ams --json`

## Convert a Race07 track tree to GTR2 (partial)

**What it does**: Converts a whole Race07 location directory into a GTR2 location tree. It decrypts the JCA-wrapped Race07 configs and textures, converts DLC `RaceGMT\0` meshes, packages meshes and textures into a GTR2 `.gtr` archive, rewrites the TRK search paths/MASFile references, resolves shared textures listed in the source TRK, and omits the Race07 HAT cache by default (GTR2 regenerates it). With `--generate-hat` it instead writes a new gzip HAT per converted AIW into `HAT_Dedicated`, named after the TRK stem, but only when the source HAT layout has a same-signature GTR2 reference. A structural validator reports archive, GMT, encryption, reference and (when generated) HAT problems. In-game acceptance is not verified.

**How to ask**:
- "Convert the Race07 Marrakech location tree into `/tmp/gtr2_marrakech`."
- "Convert Brno 2007 and generate its HAT from the same-layout GTR2 reference."

**Commands**:
- `python3 race07_to_gtr2.py <source-location-dir> <output-dir>`
- `python3 race07_to_gtr2.py --generate-hat <source-location-dir> <output-dir>`
- `python3 race07_to_gtr2.py --hat-dry-run <source-location-dir> <output-dir>`

## Batch-convert mesh archives

**What it does**: Walks SportsCarGtUsa, GTR1Vanilla, GSC-family and F1 2002/F1 2001/F1C/NascarSimRacing/NASCAR Thunder 2003/2004 CUBE MTS archives plus loose Race 07 DLC `RaceGMT\0` meshes, converts every decoded mesh with the converters above, verifies each output by re-parsing and material checks, and writes only verified GMTs to a directory you choose.

**How to ask**:
- "Batch-convert the SCGT and GTR1 meshes into `/tmp/gtr2_meshes` using this GTR2 GMT as a template."

**Commands**:
```bash
python3 batch_convert.py --template template.gmt --out /tmp/gtr2_meshes --limit 10
```

To measure a single family (e.g. the GSC-family roots), add `--family gsc` (repeatable).

## Carry over already-GTR2 assets into a validated archive

**What it does**: Copies members that are already GTR2-compatible from source archives
(GTR1/BMW/Volvo/GSC) into a new GTR2 MAS archive without re-encoding: GTR2-layout GMTs and
media pass through byte-for-byte; old-layout GMTs are counted as needing conversion and
skipped; duplicates are de-duplicated; the written archive is re-read and every member is
byte-compared.

**How to ask**:
- "Carry SAFETYCAR.bmw over into a GTR2 archive and validate it."

**Commands**:
```bash
python3 carryover_to_gtr2.py <source-archive-or-dir> <target.gtr> [--reference <gtr2-dir>] [--limit N] [--report report.json]
```

## Assemble complete track packages

**What it does**: Turns a whole track location into a GTR2-style track directory.
For the GSC family (`track_to_gtr2.py`) it converts the MAS archives (GSC GMTs
decoded, textures carried), decrypts and copies the GDB/CAM/CIN configs, rewrites the
AIW to SimBin conventions and produces the TRK from the layout's own SCN (or synthesizes
one). Old-layout GMT descriptors on 2-byte boundaries (e.g. Top Race / TC 2000 Baires
`JET.GMT`) are decoded too. For RaceRoom (`raceroom_track_to_gtr2.py`) it converts the loose GMT tree,
carries media, decrypts the TRK/GDB/CAM/AIW/GRD/HAT/CIN configs and keeps the TRK's
SearchPath structure. The opt-in `--exact-source-only` flag adds only
unambiguous, byte-verified exact-name textures from the same RaceRoom product's
Locations tree; it does not guess aliases or rewrite material fields.
For `track_to_gtr2.py`, `--exact-source-only --source-backed-dds` also lets a
selected rFactor-family layout use a uniquely mounted, byte-verified source
DDS when its material names a same-stem TGA/BMP that is absent by exact name.
The three Lexus IS F layouts pass full offline material closure with this option.

**How to ask**:
- "Build a GTR2 track package for Top Race's Interlagos layout."
- "Package RaceRoom's Hockenheim GP layout as a GTR2 track."

**Commands**:
```bash
python3 track_to_gtr2.py <location-dir> <layout-dir> <output-dir> [--limit N] [--exact-source-only --source-backed-dds] [--report report.json]
python3 raceroom_track_to_gtr2.py <location-dir> <layout-dir> <output-dir> [--limit N] [--exact-source-only] [--report report.json]
```
A runner for whole titles lives in scratch: `run_track_packages.sh <CorpusName> <output-name>`.

Verify a run directory (both report shapes, shared-content aware):

```bash
python3 track_package_report.py <run-dir> [--content-dir DIR]
```
It prints per-layout converted/failed/written and flags any written count that
does not match the archive members on disk.

## 1. Inspect MAS archives (`.gtr`, `.gtl`, `.mas`)

**What it does**: Lists, extracts, creates, and modifies GMOTORMAS10 MAS archives used by GTR2/GT Legends.

**How to ask**:
- "List the contents of `path/to/file.gtr`."
- "Extract `file.gtr` to `/tmp/out`."
- "Create a MAS archive from these files..."
- "Add/replace/delete `foo.gmt` in this archive."

**Commands**:
```bash
python3 mas_tool.py list <archive>
python3 mas_tool.py extract <archive> <outdir> [--as-bmp]
python3 mas_tool.py create <archive> <files...>
python3 mas_tool.py add <archive> <files...>
python3 mas_tool.py update <archive> <files...>
python3 mas_tool.py delete <archive> <name...>
```

## 2. Decrypt/encrypt ISI files (partial)

**What it does**: Decrypts/encrypts ISI/rFactor 16-byte-header files (GMT/MAS-style), with GMT skip=4 handling. Encrypted `//[[gM` text configs (rFactor `.svm` and GTR-family gMb files) are decoded by `isi_gm_crypt.py` using the documented game keynums.

**How to ask**:
- "Decrypt this GMT/MAS file."
- "Encrypt this file with a GSC/rFactor signature."
- "Check if this GMT is ISI-encrypted."

**Command**:
```bash
python3 isi_crypt.py <input> <output>             # decrypt
python3 isi_crypt.py -e -s 4b1dca9f960524e8 <in> <out>  # encrypt
python3 -c "import isi_gm_crypt as g; d=open('setup.svm','rb').read(); print(g.decrypt_gm_file(d, g.GM_KEYNUMS['rf1']).decode('latin-1'))"
python3 gsc_exe_tool.py list "../CopaPetrobrasdeMarcas/Marcas.exe"
python3 gsc_exe_tool.py extract "../CopaPetrobrasdeMarcas/Marcas.exe" out/
```

**Limitations**: Only known ISI sign/key 16-byte-header variants. Unknown-signature files (e.g. DETOMASO_PANTERA_RAINSCREEN.GMT) remain unresolved.

## 3. Inspect GMT files (partial)

**GSC → GTR2 conversion**: `python3 gmt_layout.py encrypted_member.gmt output.gmt --gsc` rebuilds a GTR2-layout mesh from an encrypted GSC-family member (150/150 sampled members preserve geometry).

**What it does**: Parses GMT headers, mesh table records, material/stage string evidence, and observed vertex/stream layouts; diffs GMTs; performs structural lossless round-trip, and can rebuild all offsets after mesh data grows (`gmt_tool.py relayout ...`). Previously opaque GSC GMTs now decode to real geometry with `gmt_semantic.decode_gsc_member()` (correct ISI skip=4); 150/150 sampled members produce plausible vertices and faces. GTR1 and VRL conversions now carry UVs in the real GTR2 UV block.

**How to ask**:
- "Inspect this GMT and tell me what we know about its structure."
- "Scan this GameData directory for GMT files and summarize them."
- "Diff these two GMT files."
- "Round-trip this GMT through the parser and confirm it's byte-identical."

**Commands**:
```bash
python3 gmt_tool.py info <file.gmt>
python3 gmt_tool.py scan <dir>
python3 gmt_tool.py diff <a.gmt> <b.gmt>
python3 gmt_tool.py f0-compare <a.gmt> <b.gmt>   # compare per-mesh f0 markers
python3 gmt_tool.py relayout <input.gmt> <output.gmt>   # rebuild offsets after mesh data grows
```

**Limitations**: Stage type (+256) and texture channel (+260) are decoded, but UV/LOD/shader/flag meanings and in-game geometry correctness remain unresolved. GSC GMT conversion correctness in-game remains unvalidated; the earlier region-mask blocker was an ISI-parameter artifact.

## 4. Inspect/round-trip DSI/HAT/GTT/VCR gzip containers

`hat_safety.py` additionally reports HAT leaf-triangle safety metrics (degenerate, repeated, non-finite, needle-sliver and long-edge counts plus percentiles) and optional strict threshold checks for generated HATs.

**What it does**: Reads gzip-wrapped SimBin `.dsi`/`.hat`/`.gtt`/`.vcr` files, reports metadata, and round-trips content byte-for-byte (verified on all 197 shipped GTR2 containers). `.hat` payload bodies are partly decoded: the header holds a spatial-grid origin/scale (the former "signature"), the declared polygon count, its bisection-tree size and the record count, and a table of track-space height samples; `media_tool.py hat-layout FILE CORPUS_DIR` reports all of these and matches layouts across GTL/GTR2/Race07. The opaque per-record identifier has no decoder in either shipped executable; the trailing stream is known from code to be a tree of typed 34-byte nodes, but its framing transform and field semantics remain undecoded. **What you can do with it now:** `hat-validate` checks structural invariants (including that the node stream is present), `hat-match` compares height samples by `(x,z)` position rather than record order, and `hat-transfer-heights` copies GTL heights into a same-layout GTR2 HAT — applicable to 1/2 GTL and 5/18 Race07Vanilla layouts that have a GTR2 reference. `hat-generate-from-aiw` can also build a structurally valid HAT from a track's AIW waypoints using a reference HAT for layout: the generated median perimeter, tree depth and edge adjacency are close to real HATs, but it samples only the racing line and is not in-game validated. `race07_to_gtr2.py --generate-hat` wires that generator into Race07 track conversion for layouts with a same-signature GTR2 reference, naming each HAT after its converted TRK; heights use a scale+offset AIW fit (verified median residual 0.01-1.46 m on 25 layouts; all 25 matched layouts validate clean). Generation is opt-in and not in-game validated.

**How to ask**:
- "Inspect this HAT/DSI file."
- "Decompress and recompress this HAT while preserving content."

**Command**:
```bash
python3 gzip_simbin_tool.py info <file.hat|file.dsi>
python3 media_tool.py hat-validate <file.hat>   # structural invariants
python3 media_tool.py hat-match <file.hat> <reference.hat>   # height agreement by (x,z)
python3 media_tool.py hat-transfer-heights <gtl.hat> <gtr2.hat> <out.hat>
python3 media_tool.py hat-generate-from-aiw <template.hat> <track.AIW> <out.hat>
```

## 5. Inspect/round-trip FXM/FXA/LMA files (partial)

**What it does**: Identifies FXM/FXA/LMA headers, extracts heuristic node/bone names, and performs lossless round-trip.

**How to ask**:
- "What kind of FX file is this?"
- "Lossless round-trip this FXA/FXM/LMA."
- "List node/bone names from this LMA."

**Commands**:
```bash
python3 media_tool.py bink-decode <file.bik> <out_dir> [--frames N]
python3 media_tool.py tgq-decode <file.tgq> <out_dir> [--frames N]

python3 fxm_tool.py info <file.fxm|file.fxa|file.lma>
python3 fxm_tool.py nodes <file.fxm>            # heuristic name extraction
python3 fxm_tool.py keys <file.fxm>             # decoded skeleton node TRS keyframes
```

**Decoded**: contiguous skeleton-node table, per-node 2 TRS keys (position/quaternion/scale), a name-stable bone ID (`size_hint == 84 + id`), and `key_count` (3 components for TRS nodes, 1 for rotation tracks — corpus-verified on 56,838 nodes). **Limitations**: animation playback semantics in-game are unconfirmed.

## 6. Identify media formats / WAV, TGA, BMP round-trip (partial)

**What it does**: Identifies common GTL/GTR2 media files (WAV/DDS/TGA/BMP/JPG/MP3/BIK), parses basic headers, detects BMP-as-TGA quirk, and performs semantic round-trip for WAV PCM, TGA type 2/3/10, and uncompressed BI_RGB 24/32-bit BMP.

**How to ask**:
- "Identify this DDS/BMP/BIK file."
- "Round-trip this WAV/TGA/BMP file and verify it."

**Commands**:
```bash
python3 media_tool.py info <file>
python3 media_tool.py wav-roundtrip <src.wav> <dst.wav>
python3 media_tool.py tga-roundtrip <src.tga> <dst.tga>
python3 media_tool.py bmp-roundtrip <src.bmp> <dst.bmp>
```

**Limitations**: DDS reads cover DXT1/DXT3/DXT5, BC4/BC5, all 14 BC6H UF16/SF16 modes and all 8 BC7 modes, plus uncompressed RGB(A); writes cover DXT1/DXT3/DXT5, BC4/BC5/BC6H/BC7 (byte-exact when unedited) and uncompressed RGB(A); cube maps round-trip byte-identically but faces are not exposed to other tools; TGA limited to type 2/3/10; BMP limited to uncompressed BI_RGB 8/24/32; all WAV round-trips are byte-lossless (compressed payloads included); JPG/MP3 metadata parsed but full semantic decode/encode/edit not implemented; BIK decode via ffmpeg (`media_tool.py bink-decode`) and BIKi encode via external LGPL `bink_build` (`media_tool.py bink-encode`).

## 7. Decrypt SimBin JCA files (Race 07, Volvo, etc.)

**What it does**: Decrypts/encrypts SimBin JCA files (GMT, `.gdb`, `.trk`, `.scn`, `.cam`) with all 8 versions and known game keys. GPLv2 implementation.
**How to ask**:
- "Decrypt this Race 07 GMT and check its magic."
- "Decrypt this Volvo `.trk` with the volvo key."

**Commands**:
```bash
python3 jca_crypt.py decrypt <file.gmt> <out.gmt>
python3 jca_crypt.py encrypt <file> <out.jca> --version 3
```
**Limitations**: Only known JCA keys/versions; JCA is unrelated to ISI 16-byte-header encryption.

## 8. Read AIW / SCN / TRK semantics (partial)

**What it does**: Extracts waypoints/features from `.aiw` and SearchPath/MASFile/SkyBoxI from `.scn`/`.trk`.
**How to ask**: "What MAS files does this TRK reference?" / "How many waypoints does this AIW have?"

```bash
python3 simbin_text_tool.py aiw <file.aiw>
python3 simbin_text_tool.py scn <file.trk>
python3 simbin_text_tool.py aiw-convert <rfactor.aiw>   # prints SimBin-style AIW
```
The `aiw-convert` mode applies the rFactor→GTR2/GTL rules from the AIW Repair Utility: scale `wp_galpha` by 0.45, drop 12 rFactor-only waypoint tags, and replace `wp_cheat` with `wp_event=(1.000,0,0)`. CRLF line endings, indentation and inline comments are preserved; inputs already in SimBin style are left unchanged (detected by the absence of rFactor-only tags).

## 9. Prototype conversion tools (unvalidated geometry)

**What it does**: Structural and semantic old→new GMT bridges (`gmt_semantic.py` decodes positions/UVs/indices) and an archive-level rF1→GTR2 pipeline (unpack → decrypt → convert → repack → validate) with optional offset relayout after mesh edits.
**How to ask**: "Try converting this rFactor archive to GTR2 and tell me what was validated."

```bash
python3 gmt_layout.py <old.gmt> <new.gmt>
python3 -c "import gmt_layout,pathlib; pathlib.Path('new.gmt').write_bytes(gmt_layout.old_to_new_semantic(pathlib.Path('old.gmt').read_bytes()))"  # semantic
python3 rf1_to_gtr2.py <archive.mas> <out.gtr>
python3 rf1_to_gtr2.py <archive.mas> --check
python3 rf1_to_gtr2.py <archive.mas> <out.gtr>   # semantic bridge preserves all submeshes (default)
python3 rf1_to_gtr2.py <directory> --tree        # check every archive in a tree
python3 rf1_to_gtr2.py <directory> <target-dir> --tree   # write .gtr archives
python3 rf1_to_gtr2.py <directory> <target-dir> --tree   # write .gtr archives
python3 rf1_to_gtr2.py <archive.mas> <out.gtr> --structural   # legacy single-submesh bridge
python3 raceroom_to_gtr2.py <source-dir> <target-dir>          # convert loose RaceRoom JCA GMTs
python3 raceroom_to_gtr2.py <source-dir> <target-dir> --jobs 4 # parallel (bounded, identical output)
python3 raceroom_to_gtr2.py <source-dir> --check --limit 50   # validate without writing
python3 raceroom_track_to_gtr2.py <RaceRoom1-location> <layout> <target-dir> --exact-source-only --same-stem-dds  # source-checked TGA-to-DDS refs
```
**Complete rF1 track tree (offline-validated):** `text_convert.py <rF1-location-dir> <out-dir> --templates <GTR2-dir> --shared <parent>/commonmaps.mas` converts every archive to `.gtr` (including rF1's shared parent-folder archive), SCN to TRK, AIW to SimBin rules, and copies the rest; with GTR2 `.gdb`/`.aiw` templates it also adds the SimBin-only session/AIW keys. The Joesville track converts to a tree with **0 GTR2 validator problems** (with shared GTR2 archives known). Values copied from templates for a different track are unverified, and in-game behaviour is NOT validated.

## 10. Read GTTF / IRSR headers (partial)

**What it does**: Reads time-trial/replay magic, version, track/scene filenames, embedded strings, and decoded metadata (driver/co-driver/team/car) from gzip payloads.
**How to ask**: "Which track and driver does this replay reference?"

```bash
python3 simbin_events_tool.py <file.gtt|file.vcr>
```
**Decoded**: GTTF metadata, GTL-IRSR, GTR2-IRSR and rF1-IRSR framing; the 63-byte GTTF frame grid (`--frames`); and the full replay frame stream for both GTR2 v1.05 and GTL v1.01 (participant names, car/skin files, activity windows, frame counts, sub-records and absolute session times). `--replay` reports all of this, including the decoded first-driver world position and heading-like value. All 9 GTR2 and 4 GTL replays, plus 142 Driving School `.dsi` files, parse to exact EOF; `.dsi` ghost polylines are the decoded frame positions. `shift_replay_times()` can shift replay timestamps consistently. Decoded driver-state channels include a steering-like pair difference (`shorts[0]-shorts[1]`, 8/8 replays) and a vertical-motion channel (`small_a`, 8/8 replays); `--channels` exports both as CSV for cross-recording analysis; `python3 simbin_events_tool.py <replay_dir> --summary` prints a per-file table of steering/elevation channel correlations. The SimBin text CLI (`simbin_text_tool.py scn|cam|aiw|aiw-convert`) now transparently decrypts JCA-wrapped Race07/Volvo/RaceRoom configs. **Limitations**: `small_b` and the u16 units/wheel assignment remain uninterpreted, as do the HAT per-record identifier and trailing stream; game acceptance of edited replays is untested.

## 11. Inspect setups, descriptors and legacy audio/config containers

**What it does**: Parses rFactor `.veh` vehicle descriptors and `.svm` car setups, identifies gzip `.hat` track data and NASCAR-era `.hdr`/`.dat` MP3 audio pairs, and recognises CUBEASF scene files.

**How to ask**: "Parse this .veh descriptor" / "Identify this .svm setup" / "Decompress this .hat file" / "Decode this .hdr/.dat audio pair."

```bash
python3 media_tool.py hat-decompress <file.hat> <out.bin>
python3 media_tool.py hdr-dat-decode <file.hdr> <out.wav>
python3 media_tool.py info <file.svm|file.hat|file.hdr|file.veh|file.scn>
python3 -c "import simbin_text_tool as s; print(s.parse_veh(open('car.veh','rb').read()))"
```

**Decoded**: `parse_veh()` (2,763 files, 57 keys; also handles 42 `.inccar` configs with 100 keys), `parse_hdv()` (156 files, 17 sections/496 keys), `parse_svm()` (21,141 setups classified), `parse_set()` (22 CUBEASF camera files), `parse_sp()` (172 suspension files with body-reference validation), `parse_hed()` (88 head-physics files, fixed 5-spring order), `parse_skn()` (262 skin descriptors with nested Layer/Word validation), `parse_rcd()` (5,047 race configs in 4 families), `parse_grb()` (248 gearbox files, b/a ratio semantics), `parse_eng()` (333 engine files, rising RPMTorque curves), `parse_cin()`/`parse_scr()` (409 cinematic + 123 scene scripts), `parse_gdb()`/`parse_car()` (4,672 race/vehicle configs, structural validation), `parse_aud()` (364 sound maps), `parse_dmg()` (200 damage configs, 43 universal keys), `parse_scn()` (also handles 417 `.cas` and 294 `.gen` descriptors), `hat_decompress()` (188 gzip files) and `hdr_dat_mp3()` (1,982 pairs). **Limitations**: 10 encrypted `.svm` payloads, the `.hdr` index table, and the GTTF/PHYSICS opaque fields remain undecoded.

## 12. Consult format documentation

**What it does**: Provides evidence-based notes for GTL/GTR2 binary formats.

**How to ask**:
- "What do we know about the GMT format?"
- "Which GTR2/GTL binary formats can we read/write?"
- "What are the blockers for full format support?"

**Files**:
- `docs/gmt-format.md`
- `docs/binary-formats.md`
- `docs/file-formats.md`
- `docs/reuse-rfactortools.md`
- `docs/task-plan.md`
- `CAPABILITIES.md`
- `CHANGES.md`

## 13. Corpus comparison and diagnostics

**What it does**: Compare same-name files in two corpora (optionally inside MAS archives) to find safe carry-over candidates; check GMT material prefixes against SimBin conventions.
**How to ask**: "Which GTL/GTR2 files are byte-identical?" / "Does this GMT have SimBin-safe surface names?"

```bash
python3 corpus_diff.py <dirA> <dirB> --ext gmt --archives
python3 validate_materials.py <file.gmt>
python3 validate_materials.py --archive <file.mas> [--json] [--jobs N]
```

Reproducing GTR2 + GTR2Config under Wine (current standalone Wine 11.22 + Vulkan + DXVK v3.2, full-copy sandbox/overlay, prefix safety registry, exact commands, evidence boundaries and known limits) is documented in `docs/gtr2-wine-runtime-quickstart.md`; check an existing host environment read-only with `python3 tools/gtr2_wine_env.py --check` (no game/Wine launch). The old `docs/wine-runtime-guide.md` 11.21/llvmpipe guide is historical.

Vehicle physics can be transferred from an rF1 `.hdv` into a GTR2 `.hdc` template with `text_convert.convert_hdv_to_hdc()` (or `convert_tree` vehicle paths). It copies values for the 233 shared keys while preserving the template's comments, key order, CRLF endings and GTR2-only keys; it does not translate keys unique to either format.

```sh
python3 text_convert.py source.hdv out.hdc --hdv-to-hdc template.hdc
```

`python3 race_gmt.py INPUT.gmt --to-gtr2 OUT.gmt --template TEMPLATE.gmt`
converts one mesh; `--tree OUT_DIR` converts every RaceGMT mesh under an input
directory, mirroring paths and ignoring non-mesh files.

## 14. Review conversion status

`python3 conversion_status.py [--json]` prints a compact per-family report of
what converts to GTR2, how each path is validated, its measured coverage, and
the remaining gaps — plus an explicit list of open blockers. This is a status
dashboard, not a converter; all numbers come from the project's full-tier
regression evidence. It currently reports **partial runtime acceptance**:
converted rF1 TRK/AIW files ran in a completed GTR2 dedicated-server session,
but converted track meshes have not been loaded or accepted in game.

`runtime_sandbox.parse_session_results()` and `acceptance_report()` read the
dedicated server's result files and report whether a session actually loaded
the expected track (scene path and computed length) — distinguishing engine
acceptance from structural validity.

`python3 runtime_sandbox.py GAME_DIR TARGET --substitute REL=FILE` builds an
offline overlay for substituted-file experiments: substituted files, root
`Config.ini` and `UserData` are real files/directories while other untouched
stock files are symlinks, and mutable symlinks are rejected (CLI nonzero). For
GTR2 client/GTR2Config runs use a full-copy scratch sandbox per
`docs/gtr2-wine-runtime-quickstart.md` (never symlink a client tree).

## 15. Run pre-push safety/privacy checks

**What it does**: Scans tracked files and commit metadata for secrets, personal home paths/emails, credentials in remote URLs, oversized/game-data files, untracked files, and commit identity mismatches.
**How to ask**: "Check whether this repo is safe to push to GitHub."

```bash
python3 pre_push_check.py
```
**Notes**: The username `shovas` and its GitHub noreply email are explicitly allowlisted. Editor swap files (`*.swp`) and `__pycache__` are ignored by `.gitignore`.

## 16. Run tests

**What it does**: Runs the unittest suite covering MAS, GMT, DSI/HAT/GTT/VCR, and FXM tools.

**How to ask**:
- "Run the tests."
- "Verify the GMT round-trip tests pass."

**Command**:
```bash
python3 run_tests.py --mode quick|normal|full [--jobs N] [--nice N] [--ionice CLASS]
```

## 17. Inspect CUBE MTS meshes (Nascar SimRacing / F1C lineage)

**What it does**: Parses 4.10/4.20 mesh headers, geometry tables, submesh records, vertex/normal blocks and material records.

**How to ask**: "Show the decoded geometry of this CUBE MTS mesh."

```bash
python3 mts_format.py <file.mts>
python3 mts_format.py --detail <file.mts>
```

**Decoded**: CUBE MTS 4.10/4.20 vertex buffer (stride 48/64, positions at +0, normals/UVs, skinned weights + bone indices + bind-matrix bone table), per-submesh records, triangle/index buffers and embedded material/name tables (including prefixed payloads). `mts_format.to_gtr2_gmt()` emits one GTR2 mesh per CUBE submesh with source normals/UVs; the full MTS batch family converts 90,419/90,419 members (0 skipped; prefixed 4.01 files with earlier embedded `CUBE_MTS` markers are aligned to their versioned geometry header). Embedded material names/texture references are mapped to GTR2 material records (template fallback for unparseable tables). **Limitations**: in-game acceptance untested.

## 18. Inspect `RaceGMT` material/stage blocks (Race 07 DLC)

**What it does**: Decodes 264-byte stage blocks into material groups with stage types and texture channels.

**How to ask**: "List the materials and texture channels in this Race 07 mesh."

```bash
python3 race_gmt.py --materials <file.gmt>
python3 race_gmt.py --triangles <file.gmt>
python3 race_gmt.py <file.gmt> --to-gtr2 <out.gmt> --template <gtr2-template.gmt>
```

**Decoded**: stage-type enum at +256, per-material texture-channel index at +260, and the 36-byte triangle records (indices/group/ordinal/world position/texture U via stored axes) plus five submeshes with UV arrays and index buffers that resolve every triangle. **Conversion**: `--to-gtr2` rebuilds a one-submesh GTR2 GMT with world positions, UVs, computed normals and the decoded triangles (PEOPLE_STAND_01 → 144 vertices/144 indices; 643/643 corpus meshes convert successfully). **Limitations**: triangle column 4 is unassigned; in-game correctness untested.

## GTL -> GTR2 conversion (building block)

**What it does**: Converts the GTL container layer to GTR2 conventions — rewrites `.trk` `MASFile=` entries (`.gtl`→`.gtr`, teammaps2, `Misc.gtr`) and repacks `.gtl` archives as `.gtr`, and can copy GTR2 session keys into GTL `.gdb`/`.car` files from a same-track/same-vehicle GTR2 template.

**Commands**:
```bash
python3 gtl_to_gtr2.py <source.gtl> <target.gtr>
python3 gtl_to_gtr2.py <source.gtl> --check
python3 gtl_to_gtr2.py <source-dir> <target-dir> --tree [--templates <GTR2-dir>] [--check] [--json]
python3 gtl_to_gtr2.py --validate <GameData-dir> [--json]
```

`--tree` converts a whole GTL subtree (archives and loose configs); `--templates` supplies GTR2 files keyed by filename so the same-track session/key rules are applied. `--check` writes nothing in either mode.

**Limitations**: geometry, physics, vehicle/track config and in-game correctness are not converted or validated.

## FXM semantic decoding

`fxm_tool.py semantic <file>` decodes and validates FXM skeleton nodes from both file variants. **Limitations**: animation-to-mesh binding and in-game playback remain unresolved.

## JCA-encrypted audio

`media_tool.py jca-decrypt <src> <dst> [--key NAME]` decrypts any JCA-wrapped payload (WAV/DDS/TGA, plus text configs and shaders); `wav-decrypt` is an alias for WAV. It decrypts SimBin JCA-wrapped WAV files to plain RIFF/WAVE; `media_tool.py wav-decode <src.wav> <dst.wav>` converts ADPCM/MP3-in-WAV payloads to PCM and `wav-encode` encodes back; JCA keys auto-detected. **Limitations**: compressed (MP3/ADPCM) WAV payloads still round-trip losslessly rather than being transcoded.

## JPG / MP3 semantic conversion

`media_tool.py jpg-decode|jpg-encode` (Pillow) and `mp3-decode|mp3-encode` (ffmpeg) convert between compressed media and uncompressed PNG/PCM WAV. **Limitations**: lossy; metadata/tags are not preserved.

## Animation files

`anm_format.py <file.anm>` decodes ISIMotor animations (single- and multi-bone) to TRS keyframes. **Limitations**: keyframe semantics in-game are unvalidated.
