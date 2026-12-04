# Source inventory

Authoritative list of local reference material. All `../` folders are
**read-only**: never copy game data, binaries, or third-party code into the
repo. Quick per-folder lookup: `docs/corpus-reference.md`.

## Game / format corpora

- `../rfactortools/`: inspiration reference package (v0.4.0), C extension
  `_crypt`; core modules `aiw, crypt, gdb, gmt, gsc2013, gtr2, img, mas, scn,
  sfx, util, veh`; CLI under `programs/`. Read before implementing conversions.
- `../GTR2Steam/` (1.6G): **target format** — real `GameData` layout,
  `.car/.hdc/.eng/.tyr/.aud/.gdb/.trk`, GMOTORMAS10 `.gtr` archives.
- `../GTLSteam/` (1.8G): GTL source; `.CAR` uppercase, `.gtl` type-0 archives.
- `../RF1Vanilla/` (1.5G): 85 MAS type-1 `.mas`; 9,662 GMTs (9,630 old layout,
  120 ISI-encrypted, `isi_crypt.py` skip=4).
- `../BMWM3Challenge/` (369M): 17 `.bmw` GMOTORMAS10 archives + loose meshes/configs.
- `../CopaPetrobrasdeMarcas/` (2.2G): 50 MAS type-1X (Petrobras signature),
  13,679 GSC-signature encrypted members (`isi_crypt.py` enctype 1).
- `../SportsCarGtUsa/` (338M): 61 signature-less MAS type-2 archives; `.vrl`
  meshes; 16-byte-header+zlib textures. `mas_tool.py` reads/writes them.
- `../Automobilista/` (35G): 470 MAS type-1, 91,974 old-layout GMTs (91,962
  GSC-encrypted); same structural gap as rF1/Copa.
- Ancestral ISI: `../F12002/` (63 MAS type-3 `CUBEMAS4.10`, CUBE MTS),
  `../F1C/` (197 MAS type-3, `.anm`), `../F1CS2000/` (= F12000),
  `../F12001/` (80 MAS type-6, `mas_tool.py` type 6), `../F12000/` (118 MAS
  type-2.5, type 5), `../NT2003/` (179 MAS type-3, `.hdr/.dat`, `.veh/.hdv`),
  `../NT2004/` (136 MAS type-3, `.hdr`, `.skn`, `.djs`).
- `../GameStockCar/`, `../StockCarExtreme/` (16G): Reiza GSC-based; type-1 MAS,
  GSC-signature encryption, old-layout GMTs. StockCarExtreme has 10 HATs with
  an alternate node layout.
- `../NascarSimRacing/` (1.9G): 311 MAS type-3; 26,473 CUBE MTS, including
  `CUBE_MTS_4.20`; 748 `.anm` (345 with `ISIBONE`), no skeleton resources.
- Target siblings: `../GTR1Vanilla/` (430 type-0 `.gtr`; third GMT magic
  `c8cfd2d8…` at 0x04), `../Race07Complete/` (643 `RaceGMT\0` files),
  `../Race07Vanilla/` (21,687 JCA GMTs), `../VolvoTheGame/` (JCA `volvo` key),
  `../RaceRoomTheGame/` + `2/` (JCA v1, volvo key).
- Single-series rF1-era: `../SuperleagueFormula2009/`, `../LexusIsfTrackTime/`,
  `../TC2000/`, `../SimuladorTopRace2009/`.
- Docs/tools: `../hat-files/`, `../rF2_onlineTools/`, `../race07-info/`,
  `../ISI-Documentation-Archive/`, `../rf2-developers-guide/`,
  `../rf2-modding-resources/`, `../mojo66/`, `../quickbms_scripts/`,
  `../aluigi-mirror-261124/`, `../quickbms-mirror/`, `../gtl-tools/`,
  `../MAS2Extract/`, `../gtr2-tools/`, `../legacy/`, `../old-tmp-files/`,
  `../hand_selected/`, `../modding-tools-and-tutorials/`, `~/tmp/tools.unsorted.irrelevant/`.

## Reference converters

- `../ac2gtr2/` (GPLv3, 1.4 MB, commits 2026-11-28/29): external AC/rF1/SCE →
  GTR2 track converter with GMT v2.00→v2.10 material/shader remapping,
  `specialfx.tec` prefix map, Reiza shared-texture recovery and
  `verify_install.py`. Read-only reference; no code copied. Relevance and
  opportunities: [topics/ac2gtr2.md](topics/ac2gtr2.md).

## Licensing / reuse caveats

- `../gtr2-tools/`, `../Speednuts_mas_extract/`, `../Race07Decryptor/`,
  `../modding-tools-and-tutorials/`: **reference only**, no code/binaries copied.
- `../gtr2-agent-tools/` (CC BY-NC 4.0), `../guitarmaen-aiw-cam-editor-gtr2-qt/`
  (no license), `../ccgepmonitor/` (no license): **reference only**, check
  license before reuse.
- `../rFactorSharedMemoryMap/` (GPLv2), `../rF2SharedMemoryMapPlugin/` (GPLv3),
  `../open-rFactor/` + telemetry plugins (MIT/educational): runtime field
  semantics only; no file-format spec.
- `../tiw-agent-linux-folder/linux/` (no licence): third-party MSIs, patched
  DLLs and a custom kernel driver; **reference only, never copy into this repo
  or a game install**. Details below.
- `../MAS2Extract/` GPLv3: rF2 MAS2 only, not GTR2/GTL.
- `../ac2gtr2/` GPLv3: reference converter; format facts only, do not copy code.
- `../quickbms_scripts/`, `../aluigi-mirror-*/` GPLv2: spec cross-check only;
  prefer native Python.

## $AGENTSHARE (read-only external reference material)

Inventory and per-item notes: `topics/agentshare-inventory.md` (verified 2026-12-04).

- `ccgep_sample_scripts/`: CCGEP Windows+Linux launch/start/stop samples (inspiration; X11 Debian/pulseaudio per readme). No licence observed.
- `gtr2-agent-conv/`: snapshot/clone of this project (not authoritative).
- `gtr2-agent-tools/`: separate GTR2 runtime/nav/analog-driving agent tools repo; **CC BY-NC 4.0** (`LICENSE.md`) — reference only.
- `gtr2-memory-operations-tool-wpf/`: SHO GTR2 memory operations tool (C# WPF, .NET 10, Cheat Engine table); check its `LICENSE.md` before reuse.
- `simwiki-files/`: local simwiki/modding docs/assets (GTR2/ISI/RFE/SHO packs etc.); mixed third-party licences, reference only.
- `gog2portable/`, `gtr2.1/`: already documented in dedicated topics.

## `../rfactortools` notes

- Tests: `tests/test_*.py` (unittest). `SConstruct`: `scons` runs flake8,
  `scons test` runs unittest, `scons all` adds pylint. `flake.nix` targets
  nixos-22.05/python310, `doCheck=false`.
- Dependencies in docs/nix: Python 3 + Pillow, tkinter; README cites Python3.4 —
  verify against the current environment.
- Legacy scripts in `../legacy/` hardcode dead absolute paths and import
  symbols absent from current `../rfactortools` (`rFactorToGTR2`,
  `Race07ToGTR2`, `gtr2verify`, `convert`, `gmtconvert`): treat as API evidence,
  not runnable code. Large sample binaries there are reference only.
- Useful AIW/CAM semantics from `../guitarmaen-aiw-cam-editor-gtr2-qt/`:
  CRLF+ASCII; `WP_PTRS.d` class 0=track, 1=pit, 2..105=grid, ≥106=pitbox;
  `ptrs_a/b` = prev/next; 4 paths (fast/wet/left/right) measured from Path0;
  CAM positions negated vs AIW coords. Turbo Basic source
  `rF_AIW_CAM_422.x` is authoritative for defaults.

## External documentation consulted (2026-11-28)

- `https://docs.studio-397.com/display/DG/GMT+Converter` — "Max List Verts"
  should be 65535 with extra vertex lists beyond that; corroborates the
  16-bit list-size interpretation in `docs/format-findings.md`. No field-level
  f0 documentation.
- `https://docs.studio-397.com/display/DG/3ds+Max+GMT+file+UVW+Export` —
  exactly four UV sets (A–D) are exported, corroborating our four UV pairs in
  64-byte GTR2 vertices. No per-triangle column documentation.
- `https://www.sim-garage.co.uk/files/TrkMakerHelp.pdf` — track meshes carry
  per-face materials that determine grip/collision; consistent with material
  prefix findings. No f0/column-4 bit layout.
- `https://bugs.winehq.org/show_bug.cgi?id=56326` — GTR2 Wine shader
  (`HLSL_IR_LOOP`) failure and native d3dx9 workaround; evaluated locally.

These are authoritative for exporter behavior and compatibility context but
contain **no** field-level spec for GMT `f0` or RaceGMT column 4.

## Runtime setup reference (reviewed 2026-11-28)

`../tiw-agent-linux-folder/linux/` (66M / 138 files) is an **external** note set
from an independently working GTR2-on-Linux VR rig. It is read-only reference
material: no game data, and no licence for its bundled third-party binaries.

- `gtr2-linux.md`: end-to-end working stack on a *different* host (Linux Mint
  22.1, custom 7.0.14 kernel, RTX 4090, Pimax 5K XR): GE-Proton11-1 (Wine 11.0
  Staging) via `umu-run`, D3D9 → DXVK → Vulkan → ReShade, Monado OpenXR.
- `prefix-wine-gtr2-next.md`: a fresh GE-Proton prefix with a clean
  `winetricks dotnet48` fixes 64-bit .NET and stock speech recognition. The
  decisive runtime finding is that **GTR2 needs native Microsoft d3dx9** —
  Wine's builtin stubs crash it; `winetricks -q d3dx9` fixed a fresh-prefix
  crash (diagnosed by diffing `WINEDEBUG=+loaddll` against a working prefix).
- `prepare-gtr2-prefix.sh`: reproducible 13-stage prefix builder with
  `SKIP_VR`/`SKIP_OXRMC`/`SKIP_SPEECH`/`SKIP_MOTION` flags. Paths are hardcoded
  for that rig; only the *pattern* is reusable here.
- Bundled `sre-patched/` (MSIs, Cecil-patched DLL), `dinput8-patched/`,
  `wineopexr-patched/` and registry snapshots are third-party artifacts:
  **reference only**, do not copy or execute against reference corpora.
- Full inventory, per-file findings, the few runtime-protocol observations
  (DI8 FFB effect semantics, CCGEP arguments, shared target assets) and the
  explicit "no GTR2.exe RE / no format specs" negative are in
  `topics/external-linux-runtime-notes.md`.
- **Not reproduced locally and not acceptance evidence.** Our host has glibc
  2.34 (GE-Proton 11 needs 2.38), no system 32-bit loader, and Wine 11.21 built
  without Vulkan. The notes do not change the status of converted-geometry
  acceptance. See `docs/wine-runtime-guide.md`.

## gtr2.1 runtime/setup reference (reviewed 2026-12-03)

`agentshare-gtr2.1 (read-only reference repo)` is an external GTR2 decompilation/recompilation (B2B)
repo, read-only reference. It contains proven Linux runtime setup docs/scripts
for running GTR2 under Wine/Proton/umu/DXVK.

- `SETUP.md`: GE-Proton11-15, umu-launcher 1.4.0 zipapp, steamrt4, isolated
  XDG/umu data, dedicated prefixes, Xvfb `:99` required, timeout-bounded Wine
  invocations, DXVK v3.2 x32 `d3d9.dll` pinned by hash and installed as
  game-dir DLL, host glibc.i686/libgcc.i686 pressure-vessel notes.
- `scripts/umu_run_gtr2.sh`: wrapper sets `XDG_DATA_HOME`, `PROTONPATH`,
  `PROTON_VERB=run`, preserves Z:\ paths, runs via Python>=3.10 + umu-run.
- `knowledge/LIVE-LANES.md`: game runs as 32-bit Wine under umu-run ->
  GE-Proton -> Wine, rendered through DXVK; /proc mem sampling and gdb hbreak
  proven; uprobes/perf impossible on anonymous mappings.
- `AGENTS.md`: one GTR2 session at a time, bound Wine with timeout, Xvfb :99
  never :0.

Not game acceptance evidence for this repo. No game data/binaries copied.
See `topics/gtr2.1-runtime-reference.md`.
