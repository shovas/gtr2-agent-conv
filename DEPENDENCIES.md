# Dependencies

## Runtime

- **Python 3.9+** - required to run tools and tests. Development/testing has used Python 3 on Linux.
- **Python standard library only** - current tools/tests use stdlib modules such as `argparse`, `dataclasses`, `gzip`, `pathlib`, `re`, `struct`, `unittest`, `wave` (where applicable).

## Optional / external (not bundled)

- **`../rfactortools`** - reference Python package and C sources; useful for comparison and for `rfactordec.c` / `_crypt` experiments. Not required by current project tests.
- **`../aluigi-mirror-261124/` and `../quickbms-mirror/`** - offline mirrors of Luigi Auriemma's GPLv2 tool sources (`rfactordec`, `rfactorgmdec`, `wtcced`) and QuickBMS scripts. Used as format/algorithm references only; no code or binaries copied. Inventory in `docs/tools-reference.md`.
- **`../gtl-tools/gtl_files.py`** - reference utility for GTL-specific `.gtl` MAS and gMb 'Encryptomatic' crypt; documents a cipher distinct from `rfactorgmdec`. Read-only reference; no code copied.
- **Game corpora under `../`** - many local game installs used as format oracles/reference data; the full list is in `AGENTS.md`. They may be direct siblings of `project/` or gathered under `../isimotor/` (resolved by `corpus_paths.py`). Not required; corpus-backed tests skip when absent.
- **`monodis` / .NET tooling** - used once to cross-check the JCA implementation against a third-party decryptor; not required for normal use.
- **POSIX C compiler (`cc`, `gcc`, or `clang`)** - optional, used by `isi_crypt_native.py` to build its explicit native ISI block-transform adapter in a private temporary directory. The normal `isi_crypt.py` path remains pure Python and does not require a compiler. GCC 11.5.0 was used for Formula Truck sample parity/performance measurements. Python headers are not required.
- **Pillow or other image libraries** - not currently required. Would be needed for semantic DDS/TGA/BMP/JPG read/write/edit beyond lossless copy/identification.
- **ffmpeg** (optional) - `media_tool.py bink-decode` / `tgq-decode` call the `ffmpeg` binary for BIK and EA TGQ video decode. Tests skip if absent.
- **`bink_build` from `raynorpat/libbink`** (optional, LGPL-2.1) - external encoder used by `media_tool.py bink-encode`; invoked as a separate executable (set `BINKBUILD` or put it on `PATH`), its code is not copied into this repo. Test skips if absent.
- **`unar` / `lsar`** (The Unarchiver; optional for most tools, required for F1C/NT2004 RAR config archives) - `config_archive.py` invokes `unar` to extract missing `.veh/.hdv/.ini/.gen/.tbc` payloads from RAR4 archives misnamed `main.dmp` into disposable scratch; no game data is copied into the repo. Tests skip RAR extraction when `unar` is absent.
- **Bink SDK/licensed tools** - not required: decode uses ffmpeg and BIKi encoding uses the external LGPL `libbink` (validated round-trip on real GTR2 BIK).

Canonical current setup for Wine 11.22 modern-WoW64 + Vulkan + DXVK v3.2, full-copy sandbox/overlay, prefix safety registry, GTR2Config/GTR2 commands and troubleshooting: `docs/gtr2-wine-runtime-quickstart.md`. Historical guides (`docs/wine-runtime-guide.md` 11.21/llvmpipe, `docs/gtr2-runtime-setup.md` UMU-Proton) are retained for history only.

Read-only environment check/manifest helper: `python3 tools/gtr2_wine_env.py --check` (no game/Wine launch; manifest under `../gtr2-project-archive/runtime-evidence/wine-environment-20261218/environment_manifest.json`).

## GTR2 runtime prerequisites (Windows / Wine)

Known prerequisites for running GTR2/GTR2Config on modern Windows (and equivalent Wine prefix):

- **DirectX End-User Runtimes (June 2010)** - provides legacy DirectX 9-era runtime components: the full `d3dx9_24..43` set (20 files, including `d3dx9_31`), `d3dcompiler_43`, `d3dxof`, and `DSETUP.dll`. Direct imports: `GTR2.exe`/`GTR2Dedicated.exe` directly import `d3d9.dll`, `d3dx9_41.dll` and `binkw32.dll`; `GTR2Config.exe` directly imports `binkw32.dll`, `d3d9.dll`, `DSETUP.dll` and `COMCTL32.dll` (no direct D3DX9 or MFC100 import). Missing `DSETUP.dll`/`binkw32.dll` causes silent loader failure (`STATUS_DLL_NOT_FOUND`; use bounded `WINEDEBUG=+loaddll,+err`).
- **Visual Studio 2010 (VC++ 10.0) SP1 x86 / Visual C++ 2010 Redistributable (x86)** - supplies game-dir runtime `mfc100.dll`/`msvcr`/`msvcp` components used by the tested Wine path and Windows 10/11+.
- **Native runtime DLLs in the game sandbox** - `mfc100.dll`, `mfc42.dll`, `msvcr80/90.dll`, `msvcp80/90.dll`, `d3dx9_24..43`, `d3dcompiler_43`, `d3dxof`, `DSETUP.dll` and DXVK v3.2 x86 `d3d9.dll` are placed in the game sandbox root; the current standalone path does not require copying `mfc100.dll` into prefix `system32`/`syswow64`. Do not bundle proprietary Microsoft DLLs or DXVK binaries in this repo; obtain legal copies and verify hashes/provenance in the quickstart/manifest.

## Runtime validation (optional, experimental)

Not required for tests or conversions. Used only for runtime checks documented
in `docs/runtime-validation.md` and `docs/wine-runtime-bootstrap.md`:

- **Standalone Wine 11.22 modern-WoW64 + Vulkan** (user-local build, no root):
  `tools/bootstrap_wine_runtime.sh` builds it from the pinned source tarball
  with MinGW-w64, Vulkan, X11, ALSA/PulseAudio and Xcomposite/XF86VidMode
  (`~/wine-11.22-vulkan`; source/binary hashes in the quickstart). The older
  user-local Wine 11.21 (`~/wine/bin/wine`) was built without Vulkan and cannot
  run DXVK; it is historical/non-default. `wine_runtime_probe.py` +
  `tools/wine_probes/wine_probe.cpp` run layered capability probes (they do not
  provision a sandbox/overlay/Config.ini; see quickstart for scope/provisioning).
- **Host runtime tools**: `Xvfb`, `xdpyinfo`, `xwininfo` (required for
  display/evidence); Vulkan loader/ICD and a DXVK-capable GPU/driver (record
  actual GPU/driver with `nvidia-smi`/`vulkaninfo`; tested GTX 1060 path);
  ImageMagick `import`/`tesseract` optional; `libX11`/`libXtst` only for the
  optional navigation helper. Use an explicit Xvfb display (e.g.
  `Xvfb :79 -screen 0 1280x1024x24 -nolisten tcp`); `xvfb-run -a` did not
  reliably propagate `DISPLAY` to Wine. `LIBGL_ALWAYS_SOFTWARE`/Mesa llvmpipe
  and `Graphics=x11` are historical 11.21 advice, not current requirements.
- **Native DirectX/VC++ DLLs**: full `d3dx9_24..43`, `d3dcompiler_43`,
  `d3dxof`, `DSETUP.dll`, `mfc42`/`mfc100`, `msvcr80/90`, `msvcp80/90` and
  DXVK v3.2 x86 `d3d9.dll` in the game-dir sandbox root. Not bundled; keep
  provenance/hashes and do not commit DLLs. Watch the `DSETUP.dll`/stock
  lowercase `dsetup.dll` case-collision copy hazard (see quickstart).
- **`runtime_sandbox.py`** is an offline overlay helper for substituted
  track/dedicated-server files: every written path is a real directory, root
  `Config.ini` is materialized as a real copy, the whole `UserData` tree is
  materialized as real files/directories (never symlinked children), and
  `assert_no_mutable_symlinks()` checks Config.ini/UserData recursively/
  substitutions/extra mutable paths (CLI exits nonzero on mutable symlinks).
  For client/GTR2Config runs use the
  canonical **full-copy** scratch sandbox (`rsync`/`cp -a`, never symlink tree);
  never write through a symlinked game-install path. Known `/tmp/opencode`
  runtime assets are mode `0700` owner-only and `/tmp` is disposable
  (`systemd-tmpfiles` 10 days); another Unix UID must provision its own paths.
- Runtime dependency/status classification, including why Wine is sufficient
  for user-mode debugging/instrumentation and when native Windows is still a
  separate reference platform: `docs/windows-dependency-classification.md`.

## Development

- **git** - repository history/change tracking.
- **unittest** - built into Python; used for tests.
- **`coverage`** (optional) - enables `run_tests.py --coverage`; without it the runner still works and prints an "unavailable" notice.

## Notes

- Keep external reference repos/data outside this repository unless explicitly decided otherwise.
- Do not add heavyweight dependencies without documenting them here and in `README.md`.
- `jca_crypt.py` / `jca_tables.py` are GPLv2 (derived from the published `wtcced` algorithm/tables); all other modules are unaffected.
- `libbink` (external encoder) and the GPLv3 Blender GMT importer (format-reference only) are LGPL/GPLv3 projects consulted as references; no third-party code was copied into this repo.
