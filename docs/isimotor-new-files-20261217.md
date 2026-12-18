# `../isimotor` new files and folders inventory (2026-12-17)

Read-only inventory of the `../isimotor/` reference corpus root. No source
files were modified, copied into the repo, or executed. This note records the
items found there that were not fully represented in the canonical source
indexes (`knowledge/SOURCES.md`, `docs/corpus-reference.md`,
`docs/tools-reference.md`) and completes the per-file inventory for the newly
appeared external converter repository.

## Root-level snapshot

- `../isimotor/` contains **60 top-level entries**: **58 directories** and
  **2 files** (`dirs.list`, `dirs.list~`); there are no hidden top-level
  entries.
- Files/directories newer than 2026-11-29 14:04:00: none beyond the root
  directory mtime itself (a depth-4 mtime scan found no new objects). The
  reference tree is effectively frozen at that snapshot.
- Two top-level directories post-date the `dirs.list` snapshot (2026-11-27):
  - `tiw-agent-linux-folder/` — appeared 2026-11-28 16:01; already documented
    in `docs/corpus-reference.md` and `knowledge/SOURCES.md` (GTR2-on-Linux VR
    rig notes).
  - `ac2gtr2/` — appeared 2026-11-29 14:03; previously covered only by
    `knowledge/topics/ac2gtr2.md` deep dive, absent from the canonical
    `docs/corpus-reference.md` / `knowledge/SOURCES.md` / `docs/tools-reference.md`
    tables until this inventory.
- Root-level helper files:
  - `dirs.list` — 867 bytes, 57 lines, mtime 2026-11-27 22:05:47.
  - `dirs.list~` — 875 bytes, 58 lines, mtime 2026-11-27 22:05:40.
  - Both are stale hand/list snapshots, not authoritative inventory. Relative
    to the current root: `dirs.list` omits `ac2gtr2`, `tiw-agent-linux-folder`,
    and `dirs.list~`, while listing `dirs.list` itself; `dirs.list~` omits the
    same three current entries and additionally carries one stale `project`
    entry (its only difference from `dirs.list`). They are read-only and should
    not be used as a denominator for corpus coverage; use an actual `ls`/scan
    of `../isimotor/`.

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

## Index updates made with this inventory

- `docs/corpus-reference.md` — added `ac2gtr2/` reference-tool row and root
  helper-file note.
- `knowledge/SOURCES.md` — added `ac2gtr2/`, `dirs.list`/`dirs.list~`, and
  missing previously-documented reference folders to the source inventory.
- `docs/tools-reference.md` — added `ac2gtr2/` entry with license/runtime
  caveats and cross-link to `knowledge/topics/ac2gtr2.md`.
- `knowledge/topics/ac2gtr2.md` — completed module inventory (`ac2gtr2.py`,
  `sha256sum.py`, `tests/test_multimap_alpha.py`, config/docs files), git/HEAD
  provenance, and exact test count (31 total: 27 + 4).
- `knowledge/INDEX.md` — added this inventory document row.
