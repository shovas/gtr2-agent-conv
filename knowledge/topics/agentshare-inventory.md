# `$AGENTSHARE` inventory (reference material)

**Scope:** read-only reference material under the shared agentshare root
(`$AGENTSHARE`; absolute personal path intentionally omitted by the repo PII
guard). No game data, binaries, code, caches, private shell state, or keys were
copied into this repo or executed. Re-check licences before any reuse.

**Refresh:** thoroughly re-inventoried **2026-12-17 22:44–22:47 -0500** with
hidden-file and permission-error tracking. The root is owned by the external
`agentshare` account (uid 1024, gid 1025); this session runs as uid 1022
(groups 1023, 1032), so only world-readable/executable permissions are usable.
Earlier entries (2026-12-04 / 2026-12-13) are superseded by the measured tables
below.

## Snapshot scope, hidden entries, and permission limits

- **Final stable root snapshot (22:46 -0500): 31 top-level entries** = 17
  visible directories + 3 hidden directories + 11 hidden files; no visible
  top-level regular files. `find` without `-a`/hidden handling would miss all 14
  hidden entries.
- **Root was changing during the scan** (external shell/profile activity):
  `.bash_profile.swp` (Vim swap, mode 644, 12,288 B) was observed transiently at
  22:44:35 and disappeared; `.bashrc` changed (492 -> 504 B at 22:46:07) and
  backups `.bashrc_bak_26121`, `.bashrc_bak_261217` (both 600) and `.bashrc~`
  (644) appeared at 22:46:01–03; `.bash_history` and `.viminfo` mtimes/sizes
  advanced. Treat root-level dotfiles as dynamic; re-check live state before
  relying on sizes/timestamps. Nothing here was modified by us.
- **Permission-gated entries (visible names/metadata only; contents NOT
  inspected):** 9 non-world-readable paths at the root; all are owned by uid
  1024 / gid 1025 and denied to this session:

| Path (`$AGENTSHARE/...`) | Type | Mode | Observed size / mtime | Access |
|---|---|---|---|---|
| `.cache/` | dir | `drwx------` (700) | 6 B / 2026-12-02 11:39:44 | **unreadable/unsearchable**; nested contents unknown |
| `.ssh/` | dir | `drwx------` (700) | 114 B / 2026-12-03 15:45:14 | **unreadable/unsearchable**; private material not inspected |
| `.bash_history` | file | `-rw-------` (600) | 15,693 B / 2026-12-17 22:46:21 | **unreadable** |
| `.gitconfig` | file | `-rw-------` (600) | 1,163 B / 2026-12-03 15:36:54 | **unreadable** |
| `.lesshst` | file | `-rw-------` (600) | 95 B / 2026-12-13 01:41:49 | **unreadable** |
| `.wget-hsts` | file | `-rw-------` (600) | 171 B / 2026-12-10 17:16:38 | **unreadable** |
| `.viminfo` | file | `-rw-------` (600) | 4,664 B / 2026-12-17 22:46:07 | **unreadable** |
| `.bashrc_bak_26121` | file | `-rw-------` (600) | 492 B / 2026-12-17 22:46:01 | **unreadable** |
| `.bashrc_bak_261217` | file | `-rw-------` (600) | 492 B / 2026-12-17 22:46:03 | **unreadable** |

  The remaining readable hidden root entries are `.bash_logout` (644, 18 B),
  `.bash_profile` (644, 141 B), `.bashrc` (644, 504 B), `.bashrc~` (644, 492 B),
  and `.mozilla/` (755; only empty `extensions/` and `plugins/` subdirs observed,
  0 files). `.cache` and `.ssh` could hide additional files/folders; they are
  excluded from all counts below. No permission changes or privilege escalation
  were attempted.
- **Dangling/inaccessible symlinks (4 of 8 non-`.git` symlinks scanned):**
  - `isimotor/rfactortools/gsc2013/Skys.zip` -> git-annex object under
    `.git/annex/objects/...` (target name size 16,032,836 B): target absent.
  - `isimotor/rfactortools/test/RedBullX1_broken.mas` -> git-annex object
    (target 19,715,335 B): target absent.
  - `isimotor/rfactortools/test/RedBullX1_gsc2013.mas` -> git-annex object
    (target 19,726,447 B): target absent.
  - `decomp-recomp/tools/decompai/decompai_analysis_sessions` ->
    `/tmp/decompai_analysis_sessions`: target absent.
  - Four other symlinks resolve: `decomp-recomp/n64/oot/diff.py`,
    `decomp-recomp/n64/mm/diff.py`, `decomp-recomp/tools/GhydraMCP/CLAUDE.md`,
    `decomp-recomp/decomps/isledecomp/racers/AGENTS.md`.
- **Nested hidden entries:** 80 `.git` directories were found across the share;
  non-`.git` hidden entries by top-level folder (observed) were dominated by
  `decomp-recomp` (483, mostly third-party/build `.gitignore`/editor files),
  `isimotor` (20, repo `.github`/`.gitignore`/`.clang-format` and
  `CrewChiefV4/CrewChiefV4/.qwen`), `gtr2.1` (9: `.opencode`, `.pi`,
  `.clang-format`, `.clangd`, `.editorconfig`, `.gitignore`, `.mcp.json`,
  `.git/COMMIT_EDITMSG.swp`, build `.stray-sweep`), `deleteme` (5),
  `gog2portable` (3), `gtr2-agent-tools` (3), `gtr2-agent-conv` (2),
  `gtr2-memory-operations-tool-wpf` (2), `forzatech` (2), `simwiki-files` (2:
  `.htaccess`, `.htaccess~`), `rennsport` (1). All were readable except the
  permission-gated root paths above.
- **Accessible totals:** `os.walk` saw **336,343 files / 14,197,075,862 apparent
  bytes** (~13.2 GiB) excluding unknown contents of `.cache/`/`.ssh/`; these
  totals include `.git` metadata and the unreadable root dotfiles' lstat sizes.
  Working-tree-only counts excluding `.git` are given per folder below.

## Top-level inventory (31 entries at 22:46 -0500)

| Top-level entry | Accessible files / apparent bytes (incl. `.git`) | Working files excl. `.git` | Identity / status / licence |
|---|---:|---:|---|
| `3dsimed/` | 29 / 57,759 | 1 / 1,270 | **New since 2026-12-13.** One repo `3dsimed3-plugins/` (HEAD `20baa09`, 2026-11-14, branch `main`, 27 commits, clean), README-only working tree; 3DSimED 3 plugins list (3ds Max, AMS2 `.bff`, Blender, F1 25, GP4, Planet Coaster, etc.). No licence file observed; reference only. |
| `blender/` | 58 / 72,450 | 2 / 2,194 | **New since 2026-12-13.** Two README-only repos: `Blender-GrandPrix4-GP4-Importer` (HEAD `8d33f14`, 2026-11-10, 8 commits, clean) and `blender-automobilista2-importer` (HEAD `735702f`, 2026-11-13, 4 commits, clean). GP4/AMS2 import add-ons; non-isiMotor reference only. |
| `ccgep_sample_scripts/` | 30 / 47,181 | 30 / 47,181 | CCGEP launch samples: 9 Windows `.cmd` (`GTR2*.cmd`) + `linux/` 21 files (`sim-start/stop`, `gtr2-run`, `monado-start/stop`, `wayvr-start/stop`, audio/motion/CCD helpers, CrewChief/JoyToKey/SimHub). No LICENSE observed; reference only. |
| `decomp-recomp/` | 164,484 / 7,525,291,603 | 163,107 / 4,825,319,379 | Decompilation/recompilation corpus and tooling; see subtable below. 7.0 GiB. Reference only; mixed third-party licences per subproject. |
| `deleteme/` | 444 / 80,090,701 | 336 / 77,405,089 | Scratch/discard area: `gog2portable.deleteme/` (208 files, 5,386,880 B) + `programming-vehicles-in-games/` (236 files, 74,703,821 B; contains `.git`). Ignore for current work. |
| `forzatech/` | 47 / 439,094 | 19 / 292,171 | **New since 2026-12-13.** `ForzaTech-extraction-tools/` (HEAD `d126767`, 2026-05-15, branch `main`, 35 commits, clean). ImHex patterns + Blender/Python extractors for ForzaTech `.carbin`/`.modelbin` (FM5–FM2023/FH2–FH5). **GPLv3**; not isiMotor; reference only. |
| `gog2portable/` | 152 / 8,446,801 | 111 / 1,568,741 | **Refreshed 2026-12-17 22:42** (HEAD `4d29cce`, 2026-12-16, branch `master`, 1,034 commits, clean). GOG offline-installer→portable ZIP converter; **CC BY-NC 4.0**. See `knowledge/topics/gog2portable-runtime-reference.md`; `CHANGES.md` records Dec15/16 private-evidence/TMPDIR updates. |
| `gtl/` | 3 / 174,344 | 3 / 174,344 | Three GT Legends reference files: `GTL_AI_TEXTBOOK.md` (34,499 B), `GTLReflect.cpp` (102,017 B), `HOW_WE_DID_IT.md` (37,828 B). Reference only. |
| `gtr2/` | 0 / 0 | 0 / 0 | Empty directory; ignore. |
| `gtr2-agent-conv/` | 326 / 16,119,408 | 288 / 7,426,226 | Clone of this conversion project, **HEAD `2ad7c283` (2026-12-17 22:35:16, 2,572 commits, clean)** — matches the pushed `origin/master` state previously pushed; this repo's working tree has newer local commits. Not authoritative over this repo; same lineage/licence. |
| `gtr2-agent-tools/` | 879 / 164,258,640 | 841 / 84,371,080 | Updated **HEAD `9ca43a1` (2026-12-17 21:06:06, branch `main`, 2,473 commits, clean)**; separate GTR2 Windows runtime/launcher/nav/driving agent-tools repo; **CC BY-NC 4.0**. `CHANGES.md` adds Dec16/17 qualitative driving/qualifying/optimum-throttle work; see `knowledge/topics/external-linux-runtime-notes.md` and `docs/runtime-validation.md`. |
| `gtr2-memory-operations-tool-wpf/` | 96 / 966,337 | 68 / 428,857 | SHO GTR2 Memory Operations Tool (C# WPF, .NET 10, process memory read/write; `etc/GTR2.CT`). HEAD `d8107a4` (2026-10-25, 125 commits); **68 pre-existing modified working-tree entries, untouched**. **CC BY-NC 4.0**. |
| `gtr2.1/` | 106,823 / 1,177,656,539 | 104,731 / 886,056,292 | GTR2 B2B decompilation/recompilation repo; branch `w-shovas`, HEAD `252d925b` (2026-12-02, 175 commits, clean). See `knowledge/topics/gtr2.1-runtime-reference.md`. Reference only; no game data copied. |
| `isimotor/` | 62,486 / 4,589,044,669 | 61,915 / 2,204,700,626 | ISI-related reference collection with **21 subdirectories** (see subtable); newest cluster added 2026-12-13. Mixed licences per subproject; reference only. |
| `programming-vehicles-in-games/` | 40 / 9,130,022 | 40 / 9,130,022 | Local copy of `wassimulator.com` vehicle-programming blog/media (40 files: HTML/CSS/JS/fonts/images, 9.1 MB). Reference only. |
| `rennsport/` | 33 / 181,264 | 5 / 109,998 | **New since 2026-12-13.** `Python-Rennsport-Car-Extractor/` (HEAD `57f9300`, 2026-11-10, branch `main`, 11 commits, clean). Two scripts (`rennsport_unpak.py`, `rennsport_blender.py`), README, **MIT** licence. Extracts Rennsport cars to Blender; Windows/Python 3.8+/Blender 4.0/AES key required (no key/game files included); not isiMotor, reference only. |
| `simwiki-files/` | 404 / 625,067,308 | 404 / 625,067,308 | Local sim/modding reference docs/assets: 3 dirs (`3dsimed` 264 files, `ModdingTutorialRictusGrin` 108, `srpl-sstr-shaderpacks` 4) + root files (GTR2 manual/server hosting/engineer's handbook/setup guide, ISIMOTOR2 AI guide, RFE manual/tire/weather PDFs, track-conversion PDF, WetTracks PDF, SHO AI/FFB/weather/HD mirrors/PnG/Specialfx/SimHub ZIPs, etc.). Hidden `.htaccess`/`.htaccess~` present (readable). Mixed third-party licences; do not copy. |
| Hidden root dirs/files | — | — | See permission table above: `.cache/`, `.ssh/` (both 700, unreadable), `.mozilla/` (755, empty extensions/plugins), readable shell dotfiles, and 7 unreadable 600 files (`.bash_history`, `.gitconfig`, `.lesshst`, `.wget-hsts`, `.viminfo`, two `.bashrc_bak_*`); transient `.bash_profile.swp` observed then gone. |

### `isimotor/` subdirectories (21; current git state measured 2026-12-17)

| Subdirectory | Files / bytes (incl. `.git`) | HEAD / branch / commits / dirty | What it is / note |
|---|---:|---|---|
| `Image Space Inc. F1C Technical Documentation/` | 11 / 8,369,288 | — (no git) | Official ISI F1C tech docs (`.txt/.html/.doc/.odt/.rtf` + images): CUBE pipeline, shader plugin, `.gen`/`.veh`, MAS, SFX, `.rcd`, cockpits; confirms `.mts` tri-strip format. Reference only. |
| `ISI-Documentation-Archive/` | 45 / 2,431,336 | `59b58c4` main, 30, clean | Archived ISI/Automobilista/rFactor docs; README credits original authors. |
| `ISIMOTOR2-AI-GUIDE/` | 30 / 2,546,674 | `47827d2` main, 8, clean | Complete guide to ISIMOTOR2 AI tuning. |
| `CrewChiefV4/` | 60,017 / 4,337,106,783 | `2dc88d132` main, 8,724, clean | Crew Chief race-engineer app (MIT per README); huge multi-sim code/binary tree; reference only. |
| `Open-rFactor/` | 1,102 / 129,611,541 | `ec971ca` main, 5, clean | Source recreation of rFactor, updated 2026-12-11 "Open-rFactor 0.8.1". |
| `rfactortools/` | 693 / 43,789,298 | `86fcf4c` master, 376, clean | Python/C rFactor/GSC toolset (GPLv3); 3 git-annex symlinks dangling (`gsc2013/Skys.zip`, `test/RedBullX1_broken.mas`, `test/RedBullX1_gsc2013.mas`) — contents unavailable here. |
| `ac2gtr2/` | 64 / 2,318,641 | `63495cb` master, 71, clean | AC/rF1/SCE→GTR2 converter (newer clone than `../isimotor/ac2gtr2` `b5dc671`); GPLv3; read-only reference. |
| `Blender-F1Challenge-MTS-Importer/` | 29 / 50,364 | `bfacb38` main, 16, clean | Blender F1 Challenge 99-02 MTS importer. |
| `Blender-GTR2-GMT-Importer/` | 29 / 48,721 | `7746438` main, 14, clean | Blender GTR2/rFactor GMT importer. |
| `Blender-rFactor2-GMT-Importer/` | 29 / 36,419 | `f5ef507` main, 6, clean | Blender rFactor 2 GMT importer. |
| `blender-gtlegends-importer/` | 55 / 465,611 | `53e494c` main, 10, clean | Blender GTL importer. |
| `Blender-CM-F1-Spline-Importer/` | 29 / 53,826 | `64828ed` main, 16, clean | Codemasters F1 splines/cameras to Blender importer. |
| `Blender-XModdingtools-rFactor2/` | 32 / 58,234,504 | `77cd259` main, 62, clean | XModdingtools Blender plugin for rFactor 2; large working tree assets. |
| `rf2-gmt-viewer/` | 30 / 395,762 | `13432e6` main, 15, clean | rF2 GMT/VEH/GEN/SCN viewer/editor. |
| `F1c_ConfigEditor/` | 32 / 180,323 | `e029bfa` master, 34, clean | Visual Studio 2017 F1 Challenge config editor source/reference. |
| `GDB-Searcher/` | 30 / 41,723 | `f858bd9` master, 14, clean | Visual Studio 2017 GDB browser/display for F1 Challenge 99-02. |
| `rFactor2_INI_Viewer/` | 31 / 46,129 | `b67202b` master, 11, clean | Visual Studio 2017 rFactor/rF2 INI viewer. |
| `SCN-Viewer/` | 30 / 37,897 | `ddd0fcd` master, 8, clean | Visual Studio 2017 SCN viewer for F1 Challenge/rFactor 1–2. |
| `GTR24h_enduranceTool/` | 57 / 108,628 | `995536e` master, 4, clean | 2013 GTR24h endurance tool (C# solution/server/client snippets). |
| `rF2SharedMemoryMapPlugin/` | 71 / 3,005,396 | `48aa12d` master, 280, clean | rFactor 2 internals shared-memory telemetry plugin source (GPLv3). |
| `rFactorSharedMemoryMap/` | 40 / 165,805 | `afbac1d` master, 15, clean | rFactor 1 shared-memory telemetry plugin source (GPLv2). |

### `decomp-recomp/` subdirectories

- `decomps/` — 45,903 files / 1,857,615,713 B: 18 decompilation subprojects
  (`CMR2Decomp`, `dethrace`, `gta-reversed`, `isle`, `isledecomp`, `nfs5-web`,
  `nfsmw`, `nfsmw-re`, `nfsmw-recomp`, `nfspu-recomp`, `OpenCMR2`, `OpenRCT2`,
  `REDRIVER`, `REDRIVER2`, `scarface_decomp`, `sdw-decomp`, `SpaceCadetPinball`,
  `Thief3-Decomp`).
- `knowledge/` — 1,212 files / 82,720,396 B: `decomp-library`,
  `game-decomp-compendium`, `universal-modder`.
- `meta/` — 861 files / 67,182,786 B: `awesome-rea`,
  `reverse-engineering-atlas`, `reverse-engineering-atlas-2`.
- `n64/` — 92,009 files / 2,310,173,045 B: `jak-project`, `mm`, `N64Recomp`,
  `oot`, `Shipwright`, `sm64`, `tp`, `Zelda64Recomp`.
- `tools/` — 24,499 files / 3,207,599,663 B: 14 tool dirs (`decompai`,
  `decomp.me`, `decomp-permuter`, `decomp-toolkit`, `ghidra-delinker-extension`,
  `GhidraMCP`, `GhydraMCP`, `objdiff`, `pcrecomp`, `prsche-disasm`,
  `prsche-disasm-zip`, `reccmp`, `recomp-kit`, `wibo`); note dangling symlink
  `decompai/decompai_analysis_sessions` -> `/tmp/decompai_analysis_sessions`.

See `knowledge/topics/prior-art-decomp-recomp.md` for the cross-project
prior-art review.

## New top-level items since 2026-12-13

- **`3dsimed/`** — `3dsimed3-plugins` README-only clone; lists 3DSimED 3
  plugins for 3ds Max, Automobilista 2 `.bff`, Blender, F1 25, Fatal Racing,
  Formula E, GP4, Planet Coaster 1/2; no plugin code/binaries in this working
  tree.
- **`blender/`** — two README-only clones: GP4 (`.GP4/.WAD/.DAT`, materials/TV
  cams) and Automobilista 2 `.bff` track/car importer (Blender 3.6+/extensions
  listing); no add-on code in working trees.
- **`forzatech/`** — GPLv3 `ForzaTech-extraction-tools` with ImHex patterns
  (`carbin`, `modelbin`, `container`, `str`, `vfont`, physics definitions) and
  Blender/Python/Node extractors for ForzaTech (FM5+ / FH2+); useful extraction
  pattern reference only, not isiMotor and no game data included.
- **`rennsport/`** — MIT `Python-Rennsport-Car-Extractor` (`rennsport_unpak.py`,
  `rennsport_blender.py`); extracts Rennsport cars to Blender, requires AES key
  + Oodle DLL + game files (none included) and pre-Nov-2025 game version; not
  isiMotor; reference only.
- **`deleteme/`** — now contains stale `gog2portable.deleteme/` plus a stale
  `programming-vehicles-in-games/` tree; ignore/discard.
- **Refreshed/updated existing trees:** `gog2portable/` (2026-12-16),
  `gtr2-agent-conv/` (2026-12-17, clone at `2ad7c283`),
  `gtr2-agent-tools/` (2026-12-17, `9ca43a1`), `isimotor/` (2026-12-13 new
  importer/tool clones; `ac2gtr2` at `63495cb`); `gtr2-memory-operations-tool-wpf`
  has 68 pre-existing dirty entries.

## High-value picks for this project

- **CCGEP/runtime orchestration:** `ccgep_sample_scripts/` (especially
  `linux/`) complements `topics/external-linux-runtime-notes.md` with start/stop
  sequencing.
- **GTR2 runtime/UI/telemetry references:** `gtr2-agent-tools/` (launcher,
  Documents swap, VIDEOMODE, vJoy, navigator, records/driving model),
  `gtr2-memory-operations-tool-wpf/` (+ Cheat Engine table), and
  `gtr2.1/` (Wine/Proton/DXVK B2B runtime). Licences restrict reuse; do not
  copy code/binaries/game data.
- **Modding/domain docs:** `simwiki-files/` (ISIMOTOR2 AI guide, GTR2 manual,
  engineer's handbook, RFE weather/tire docs, setup guides) and `gtl/`.
- **Official ISI tech docs:** `isimotor/Image Space Inc. F1C Technical
  Documentation/` — asset pipeline, CUBE texture/material rules, vehicle/MAS
  layout.
- **Blender/format importers:** `isimotor/Blender-*` (F1C MTS, GTR2/rF1 GMT,
  rF2 GMT, GTL, CM F1 splines, XModdingtools), `rf2-gmt-viewer`,
  `isimotor/ac2gtr2/` — direct semantic references for MTS/GMT/SCN/GDB formats;
  GPLv3/mixed licences; read-only.
- **New non-isiMotor extraction references:** `forzatech/` (GPLv3) and
  `rennsport/` (MIT) document structural extraction/import pipelines; use only
  as design reference, never as isiMotor format authority.

## Not examined deeply / access limits

- Permission-gated root entries `.cache/`, `.ssh/`, `.bash_history`,
  `.gitconfig`, `.lesshst`, `.wget-hsts`, `.viminfo`, `.bashrc_bak_26121`,
  `.bashrc_bak_261217`: names/modes/sizes visible, contents **not read**;
  `.cache`/`.ssh` may contain additional hidden files/folders not counted here.
  To inventory them, the owner must grant traverse/read permission or run a
  scan as that account; we did not alter permissions.
- Dangling git-annex content in `isimotor/rfactortools` and
  `/tmp/decompai_analysis_sessions` target.
- Binary/PDF/ZIP contents inside `simwiki-files/`, `CrewChiefV4/`,
  `decomp-recomp/`, and assets in Blender/3DSimED repos beyond README/patterns
  listing; no code executed and no game data/keys copied.
- Dynamic root shell/profile files may change at any time; fetch/refresh dates
  and git HEADs should be re-measured before relying on them.
