# `../isimotor` new files and folders inventory (2026-12-17, second pass 22:30 -0500)

Read-only inventory of the `../isimotor/` reference corpus root. No source
files were modified, copied into the repo, or executed. This note records all
items in the current 65-entry root that were not fully represented in the
canonical source indexes (`knowledge/SOURCES.md`, `docs/corpus-reference.md`,
`docs/tools-reference.md`): the earlier `ac2gtr2/` pass plus the five additions
present at 22:28 -0500 — `FormulaTruck2013/`, `Formula Truck 2013 -
SteamPristine-261217.zip`, `RaceRoom_The_Game_1.zip`,
`RaceRoom_The_Game_2.zip`, and the `project/` snapshot.

## Root-level snapshot (verified 2026-12-17 22:22–22:28 -0500)

- `../isimotor/` is a read-only reference symlink (shared corpus mount, target
  path not recorded here to avoid personal-path scan false positives) and contains
  **65 top-level entries**: **60 directories** and **5 files** (`dirs.list`,
  `dirs.list~`, the three new ZIP files); there are **no hidden entries** and
  no top-level symlinks.
- Five entries are new relative to the earlier 22:06 -0500 60-entry inventory
  (still 0 old entries removed):
  - `FormulaTruck2013/` — extracted Formula Truck 2013 install tree (4.8 GiB;
    mtime 2026-12-17 21:27:48 -0500).
  - `Formula Truck 2013 - SteamPristine-261217.zip` — 4.59 GiB pristine
    archive matching that tree (mtime 2026-12-17 21:47:32 -0500).
  - `RaceRoom_The_Game_1.zip` — 555 MiB single-installer archive (mtime
    2026-12-05 00:36:28 -0500).
  - `RaceRoom_The_Game_2.zip` — 1.12 GiB single-installer archive (mtime
    2026-12-05 00:36:29 -0500).
  - `project/` — 155 MiB historical git working snapshot of this repository
    at `94c1fb4` (2026-12-01 17:16:36 -0500; directory mtime 2026-12-01
    19:17:22 -0500).
- Two earlier post-`dirs.list` directories remain:
  - `tiw-agent-linux-folder/` — appeared 2026-11-28 16:01; already documented
    in `docs/corpus-reference.md` and `knowledge/SOURCES.md` (GTR2-on-Linux VR
    rig notes).
  - `ac2gtr2/` — appeared 2026-11-29 14:03; covered by
    `knowledge/topics/ac2gtr2.md` and now in the canonical source/tool indexes.
- Root-level helper files:
  - `dirs.list` — 867 bytes, 57 lines, mtime 2026-11-27 22:05:47 (unchanged).
  - `dirs.list~` — 875 bytes, 58 lines, mtime 2026-11-27 22:05:40 (unchanged).
  - Both are stale hand/list snapshots, not authoritative inventory. Relative
    to the current 65-entry root: both omit `ac2gtr2`,
    `tiw-agent-linux-folder`, `dirs.list~`, and the four new Formula Truck /
    RaceRoom entries; `dirs.list` additionally omits `project`, while
    `dirs.list~` retains a stale `project` entry (its only difference from
    `dirs.list`). `dirs.list` lists itself and neither lists `dirs.list~`.
    Use an actual `ls`/scan of `../isimotor/` for coverage denominators.

## New directory: `../isimotor/ac2gtr2/`

- **Identity:** external Assetto Corsa / rFactor 1 / Stock Car Extreme → GTR2
  track converter repository; read-only reference copy.
- **Size:** 1.5 MB.
- **Files:** 32 working files excluding `.git` (including 2 test modules and
  5 documentation/config files); 19,229 lines of Python across 25 Python files
  (production + tests).
- **Git metadata:** branch `master`, HEAD `b5dc671` (2026-11-29 00:17:54
  +0000), 23 commits, tags `v20261124`, `v20261126`, `v20261127`,
  `v20261128`, `v20261129`, remote `origin https://github.com/HelmetPlusOne/ac2gtr2`.
- **License:** GPLv3 (`LICENSE`); reference only — do not copy code, binaries,
  or game data into this repository.
- **Dependencies/platform:** Windows, Python 3.10+, NumPy; `texconv.exe` for
  textures; AC inputs additionally need Assetto Corsa + Blender 3.6 LTS with
  `io_rf2_gmt_release`; rF1/SCE inputs need `masunpack.exe` (and
  `rfactorcrypt.exe` for encrypted SCE GMTs), auto-detected from an AMS tools
  folder or passed by option.
- **Deep-dive reference:** `knowledge/topics/ac2gtr2.md` records the GMT
  v2.10 format observations, shader/material mappings, AIW sanitization, HAT
  safety heuristics, runtime-safety notes, corpus cross-checks, parallelism
  pattern, and verification tests.

### Complete working-file inventory

| File | Bytes | Lines | Role |
|---|---:|---:|---|
| `.gitignore` | 61 | 6 | Git ignore rules for the reference repo |
| `DIST_README.md` | 14,949 | 167 | Distribution/end-user runtime caveats and known limits |
| `LICENSE` | 35,149 | 674 | GNU GPLv3 license text |
| `NOTES.md` | 11,421 | 187 | GTR2 binary/scene/shader/lighting/shadow measurements |
| `README.md` | 7,789 | 156 | Requirements, CLI options, AC/rF1/SCE conversion workflow |
| `ac2gtr2.ini` | 3,619 | 64 | Default options: texture scale, road smoothness, mesh coarsening, strip unused data, shadows, brightness |
| `ac2gtr2.py` | 8,763 | 261 | Single-executable CLI and drag-and-drop entry point |
| `backdrop.py` | 3,361 | 100 | Cut fully transparent regions from horizon meshes for opaque drawing |
| `bake_layers.py` | 78,954 | 1,667 | Flatten AC multilayer materials into one texture per material |
| `blender_stage.py` | 63,901 | 1,308 | Headless AC `.kn5` → Blender → rF2 GMT geometry stage |
| `build_dist.py` | 21,438 | 554 | Build standalone Windows `dist/` bundle |
| `build_track.py` | 20,189 | 466 | End-to-end single-track conversion entry point |
| `check_setup.py` | 14,473 | 349 | Preflight dependency/input path checker |
| `convert.bat` | 2,273 | 73 | Windows drag-and-drop launcher |
| `convert_multiple_tracks.py` | 3,849 | 113 | Batch list (`<track>;<layout>`) conversion driver |
| `convert_track.py` | 94,700 | 2,269 | AC track → GTR2 conversion stage 1 |
| `finalize_track.py` | 55,280 | 1,507 | Assemble final GTR2 track: HAT/shadow policy, TRK instancing, menu images, DDS fixes |
| `fix_textures.py` | 10,949 | 259 | Convert AC textures to DX9-compatible DDS via `texconv` |
| `gmt_gtr2.py` | 81,650 | 1,950 | rF2 GMT v2.52 → GTR2 v2.10 and rF1 GMT v2.00 → v2.10 converter; shader/material remapping |
| `kn5.py` | 12,741 | 344 | Standalone Assetto Corsa `.kn5` reader |
| `make_aiw.py` | 49,100 | 1,284 | Generate GTR2 `.AIW` with AC grid/pit dummies and fallbacks |
| `make_cam.py` | 5,283 | 153 | Convert AC trackside cameras to GTR2 `.cam` |
| `mesh_coarsen.py` | 21,007 | 573 | Deterministic boundary-preserving Blender mesh coarsening |
| `parallel.py` | 2,945 | 74 | Bounded `ThreadPoolExecutor` job scheduling with per-task scratch |
| `rf1_track.py` | 89,010 | 2,245 | rF1/SCE direct track pipeline: MAS unpack, SCN→TRK, AIW sanitization, shared textures, material disambiguation |
| `road_smooth.py` | 9,465 | 247 | Y-only triweight MLS road surface smoothing for HAT raycasting |
| `sha256sum.py` | 1,030 | 42 | SHA-256 checksum helper |
| `steam_paths.py` | 18,230 | 470 | Discover AC/GTR2/depot tool paths and template data |
| `tests/test_ac2gtr2.py` | 95,931 | 1,823 | 27 regression tests for conversion/format/CLI behavior |
| `tests/test_multimap_alpha.py` | 15,119 | 329 | 4 multimap alpha/material tests |
| `track_zip.py` | 4,403 | 116 | Use an AC track directly from a download zip |
| `verify_install.py` | 30,577 | 726 | Verify installed GTR2 track against produced material/format expectations |

### Relevance and safety notes

- The repository documents GTR2 GMT v2.10 binary layout, stock shader labels
  and `MATH` stage requirements, `.trk`/skybox/shadow patterns, and rF1/SCE
  material-prefix remapping. These are reference observations only; our
  independent implementations remain in `gmt_format.py`, `gmt_semantic.py`,
  `gmt_layout.py`, `track_to_gtr2.py`, etc.
- The `DIST_README.md`/`NOTES.md` safety limits (e.g. needle triangles, path
  lengths, `garagespots` range, skybox archives) are external claims and were
  corpus-cross-checked in `knowledge/topics/ac2gtr2.md`; do not treat unproven
  limits as universal engine rules.
- Keep `ac2gtr2` read-only and reference-only (GPLv3); do not invoke its
  Windows tooling as part of our Linux conversion pipeline.

## New source corpus: `../isimotor/FormulaTruck2013/`

- **Identity/provenance:** Reiza Studios Formula Truck 2013 extracted install
  tree, 4.8 GiB (5,125,676,286 bytes across **975 files / 117 subdirectories**),
  mtime 2026-12-17 21:27:48 -0500. `uiData/credits.txt` credits Reiza Studios
  Ltda.; `FTruck.exe` manifest description is `FTruck Steam` (manifest version
  1.0.2.0, "Powered by GameShield"). Read-only: nothing executed, extracted, or
  copied into this repo.
- **Top-level layout:** 9 directories (`Gamedata`, `MovieFiles`, `Music`,
  `Plugins`, `ReplayFridge`, `rFm`, `Support`, `uiData`, `UserData`) plus 13
  files — `FTruck.exe` (2,719,760 B), `FTruck Dedicated.exe` (1,949,135 B),
  `FTruck Config.exe` (995,328 B), `FanaLEDsPlugin.dll`, `binkw32.dll`,
  `d3d9.dll`, `dinput8.dll`, `dsetup.dll`, `libmysql.dll`, `mss32.dll`,
  `G27Plugin.ini`, `RealFeelPlugin.ini`, `TrackMapPlugin.ini`.
- **Executable identity:** `FTruck.exe` is PE32 GUI i386, SHA-256
  `6761e54d2da5326e9897aa3859c834a4d3743ff15d895f8f1b4a56a4de8750ac`, PE
  timestamp 2013-03-06 13:51:55 UTC. Read-only `gsc_exe_tool.py list` reports
  an **AXS.GS.0 version-2 container with 82 resources** (details below).
- **`Gamedata/`:** 704 files / 90 directories (~4.7 GiB):
  - `Locations/`: **19 directories** — 18 track locations (`Brasilia`,
    `BuenosAires`, `CampoGrande`, `Caruaru`, `Cascavel`, `Cordoba`, `Curitiba`,
    `Floripa`, `Goiania`, `Guapore`, `Interlagos`, `Jacarepagua`, `Londrina`,
    `Salvador`, `SantaCruz`, `Spielberg`, `Taruma`, `Velopark`) plus shared
    `ReizaCommon/` (13 sky/ad MAS archives). **26 layouts** total, each with
    `.AIW` + `.gdb` + `.cam` + `.cin` + loading JPG + mini TGA:
    Brasilia 2 (`BrasiliaFTruck`, `BrasiliaFTruckAlt`), BuenosAires 4
    (`BuenosAires`, `BuenosAires12`, `BuenosAires15`, `BuenosAires8`),
    CampoGrande 1, Caruaru 1, Cascavel 1, Cordoba 1, Curitiba 2
    (`CuritibaFTruck`, `CuritibaFTruckAlt`), Floripa 1, Goiania 1, Guapore 1,
    Interlagos 1 (`InterlagosFTruck`), Jacarepagua 3 (`Jacarepagua2005`,
    `JacarepaguaFTruck`, `JacarepaguaOval`), Londrina 1 (`LondrinaFTruck`),
    Salvador 1, SantaCruz 1, Spielberg 2 (`Spielberg`, `SpielbergShort`),
    Taruma 1, Velopark 1 (`VeloparkFTruck`). **No loose track `.scn` or `.trk`
    files** exist; the only loose `.scn` files are `Vehicles/MultiplayerVehicle.SCN`
    and `Vehicles/Vview.scn`.
  - `Vehicles/`: **27 `.veh` cars** — 26 in `FTruck2013/` across 6 makes / 15
    teams (FC 2 teams/3 veh; Iveco 3/4; Mannheim 3/5; Skane 3/5; Volvo 3/4;
    VW 1/5), plus 1 PaceCar (`PaceCar/F_Truck_SC/F_Truck_SC.veh`). Loose
    configs include 9 `.gen` spinner/car pieces, 28 `.ini` (engine/gears/
    cockpit/damage/headphysics/upgrades), 2 `.sfx`, 1 `.pm`, team `.mas`
    archives; `.veh` files reference `.hdv`/`.gen`/`.sfx` names whose `.hdv`
    physics files are not loose (available in the EXE container below).
  - `Talent/FTruck2013/`: **28 `.rcd` driver files**.
  - `Sounds/`: 9 Ambient, 32 CRASH, 10 Default, 113 `Formula_Truck`, 1 Pit, 17
    TireSurface WAV files; `Scripts/` 3; `Shared/coreshaders.mas`; `Locations/`
    has 19 `.tdf` (incl. `terrain.tdf`), `commonmaps.MAS`, smoke TGA.
  - **Archives:** **96 MAS files** (68 `.MAS` + 28 `.mas`; 70 under
    `Locations/` incl. ReizaCommon, 23 under `Vehicles/`, 1 each `Scripts/`,
    `Shared/`, `uiData/UI.MAS`) totalling 4,533,459,279 bytes. All 96 have the
    same 16-byte signature `c8cfd2d8ced8e6c9caddd8bebba6bf90` = standard
    type-1 (`mas_tool.MAS_TYPE1`), identical to sampled GSC/SCE/AMS archives
    and distinct from Copa's type-1X first-6-byte variant; read-only
    `mas_tool.py list` reads `Vehicles/cmaps.mas` successfully. Member-level
    encryption/decoding was not probed here.
- **EXE-embedded resources (read-only `gsc_exe_tool.py list`):** AXS.GS.0
  version 2 exposes 82 resources, including **26 `.scn` track resources whose
  paths match all 26 layout directories** (`Gamedata\Locations\...\<layout>.scn`),
  plus embedded vehicle configs not loose on disk — `.hdv`/`.gen`/`.sfx`/
  `_Susp.pm` for the 6 truck makes, `FTruck2013_Tyres.tbc`, PaceCar `.gen`/
  `.hdv`/`.sfx`/`_susp.pm`/`_tires.tbc`, `Plugins\FTruck.dll`,
  `Plugins\ReizaFTruck.dll`, `rFm\reiza1.rfm`, `steam_api.dll` and runtime
  DLLs, `.keyMan`, `.globalSettings`, `.index`/metadata records. No resource
  extraction/decryption was performed.
- **Format/relevance summary:** see `knowledge/topics/formula-truck-2013.md`
  for the refreshed facts and project relevance (Reiza GSC-family MAS/AIW
  evidence, 26 embedded scenes, vehicle config gaps, coverage implications).

## Pristine archive: `Formula Truck 2013 - SteamPristine-261217.zip`

- File size **4,925,494,927 bytes** (4.59 GiB), mtime 2026-12-17 21:47:32
  -0500; single ZIP top-level directory `Formula Truck 2013/` containing
  **1,093 entries = 118 directories + 975 files** (the 117 tree subdirs plus
  the archive root entry), total uncompressed **5,125,676,286 bytes**, compressed
  payload 4,925,214,059 bytes; 972 entries deflated, 121 stored (including
  directories); no encryption, no archive comment.
- **Directory match verified:** all 975 member paths (after stripping the
  `Formula Truck 2013/` prefix) exactly equal the 975 files under
  `FormulaTruck2013/`, with 0 size mismatches; 4 sampled member SHA-256s
  (`FTruck.exe`, `RealFeelPlugin.ini`, `Gamedata/Vehicles/cmaps.mas`,
  `BrasiliaFTruck.AIW`) equal their directory counterparts. Zip root timestamp
  2026-12-17 21:27:48 matches the directory mtime. Treat as the immutable
  pristine source archive alongside the extracted read-only tree.

## Installer archives: `RaceRoom_The_Game_1.zip` and `RaceRoom_The_Game_2.zip`

| File | Zip size | Single member | Member size (uncompressed) | Member CRC32 | Member date | Existing extracted corpus |
|---|---:|---|---:|---|---|---|
| `RaceRoom_The_Game_1.zip` | 581,567,692 B (555 MiB) | `RRG_Setup.exe` (deflated PE `MZ`) | 604,369,079 B | `0x6673d6f8` | 2010-12-01 13:24:38 | `RaceRoomTheGame/` 497 MiB / 6,756 files |
| `RaceRoom_The_Game_2.zip` | 1,205,636,574 B (1.12 GiB) | `RRG_2_Setup.exe` (deflated PE `MZ`) | 1,232,306,884 B | `0x3682d7dd` | 2011-11-11 10:01:44 | `RaceRoomTheGame2/` 1.1 GiB / 15,163 files |

- Both ZIPs contain exactly one deflated executable installer each, no
  directories, no encryption, no comment; mtimes 2026-12-05 00:36:28/29
  -0500. They are original installer archives accompanying the already
  inventoried/extracted RaceRoom corpora (likely installers for those two
  trees; not executed, extracted, or cross-verified beyond name/size/PE magic
  here). They add no new simulator content beyond the documented RaceRoom
  conversion scope.

## Historical repository snapshot: `../isimotor/project/`

- **Identity:** read-only historical git working snapshot of this repository
  (`https://github.com/shovas/gtr2-agent-conv`, SSH remote), not a game corpus and
  not a converter input. Total 155 MiB, of which **`.git` is 108 MiB**; **284
  working files** excluding `.git` = **166 tracked** + **118 ignored**, with 0
  non-ignored untracked files. Ignored files: 113 `.pyc`, 2 `.cache/*.json`
  (`gsc_gmt_index.json` 4.5 MB, `test-durations.json` 80 KB), `AGENTS.md~`, and
  2 ignored `session-*.md` transcripts (20,835,511 + 18,028,619 B; ignored by
  `.gitignore:13`, not inspected).
- **Git state:** branch `master` tracking `origin/master` **ahead 5**, HEAD
  `94c1fb49fae0df79c6274128fa6880f1ea5018f4` (2026-12-01 17:16:36 -0500,
  "Add 66-track Race07 refresh sample totals"), 1,416 commits; that commit
  object also exists in the current repo's history. Top-level dirs: `.cache`,
  `.github`, `docs`, `hooks`, `knowledge`, `tests`, `tools`, plus `__pycache__`.
  The snapshot working tree is clean except pre-existing mode-only
  modification `hooks/pre-push` (100755 -> 100644); untouched.
- **Use:** reference-only historical snapshot; never treat as current
  instructions/evidence or copy its caches/session logs; current repo docs and
  `../gtr2-project-archive` remain authoritative.

## Index updates made with this inventory

- `docs/corpus-reference.md` — added `FormulaTruck2013/` source row; new
  section for Formula Truck zip, RaceRoom installer archives, and `project/`
  snapshot; corrected `dirs.list`/`dirs.list~` omission notes.
- `knowledge/SOURCES.md` — added `FormulaTruck2013/` and the four new
  files/directory to the source inventory; updated stale dirs-list notes.
- `docs/tools-reference.md` — added `ac2gtr2/` entry (earlier pass); no new
  tool mirrors in this pass (installer ZIPs are game setup archives, and
  `project/` is a historical repo snapshot).
- `knowledge/topics/ac2gtr2.md` — earlier-pass per-file module/git/test
  completion.
- `knowledge/topics/formula-truck-2013.md` — new refreshed facts, format
  evidence, blockers/unknowns, and project-goal relevance for Formula Truck.
- `docs/simulator-coverage.md`, `docs/conversion-matrix.md`,
  `knowledge/topics/simulator-inventory.md`, `tests/test_simulator_coverage.py`
  — Formula Truck reconciled as present (Level 1 source inventory) instead of
  `ABSENT`; missing-corpus list now ARCA/Turismo Carretera/STC 2012/rFactor 2.
- `knowledge/INDEX.md` — added `formula-truck-2013` topic row and refreshed
  the inventory row keywords.
- `docs/current-mission.md` (N11 coverage card), `CHANGES.md`, and
  `knowledge/CHANGELOG.md` — recorded corpus intake/coverage update.
