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
- **GCC / Python headers** - only needed if experimenting with building ISI decrypt/encrypt C code (`rfactordec.c` / `_crypt` extension). Not required for normal tool use.
- **Pillow or other image libraries** - not currently required. Would be needed for semantic DDS/TGA/BMP/JPG read/write/edit beyond lossless copy/identification.
- **ffmpeg** (optional) - `media_tool.py bink-decode` / `tgq-decode` call the `ffmpeg` binary for BIK and EA TGQ video decode. Tests skip if absent.
- **`bink_build` from `raynorpat/libbink`** (optional, LGPL-2.1) - external encoder used by `media_tool.py bink-encode`; invoked as a separate executable (set `BINKBUILD` or put it on `PATH`), its code is not copied into this repo. Test skips if absent.
- **`unar` / `lsar`** (The Unarchiver; optional for most tools, required for F1C/NT2004 RAR config archives) - `config_archive.py` invokes `unar` to extract missing `.veh/.hdv/.ini/.gen/.tbc` payloads from RAR4 archives misnamed `main.dmp` into disposable scratch; no game data is copied into the repo. Tests skip RAR extraction when `unar` is absent.
- **Bink SDK/licensed tools** - not required: decode uses ffmpeg and BIKi encoding uses the external LGPL `libbink` (validated round-trip on real GTR2 BIK).

Step-by-step setup for Wine, Xvfb, the `mfc100.dll` and `VIDEOMODE` fixes, the dedicated-server wizard and troubleshooting: `docs/wine-runtime-guide.md`.

## GTR2 runtime prerequisites (Windows / Wine)

Known prerequisites for running GTR2/GTR2Config on modern Windows (and equivalent Wine prefix):

- **DirectX End-User Runtimes (June 2010)** - provides legacy DirectX 9-era runtime components (D3DX9_31/41/42/43, etc.). `GTR2Config.exe` also imports `DSETUP.dll` (DirectSetup; part of DirectX runtime/redist). If missing, GTR2Config fails to load (`STATUS_DLL_NOT_FOUND`).
- **Visual Studio 2010 (VC++ 10.0) SP1 x86 / Visual C++ 2010 Redistributable (x86)** - provides MSVC runtime components used by GTR2 on Windows 10/11+.
- **`mfc100.dll`** (and matching VC++ 10 runtime set) - needed by `GTR2Dedicated.exe` under Wine (see runtime guide).

For Wine validation we used native `d3dx9_31/41/42/43.dll` and `mfc42`/`mfc100` as needed; document exact DLL provenance when adding new ones. Do not bundle proprietary Microsoft DLLs in this repo.

## Runtime validation (optional, experimental)

Not required for tests or conversions. Used only for runtime checks documented
in `docs/runtime-validation.md` and `docs/wine-runtime-bootstrap.md`:

- **Standalone Wine 11.22 modern-WoW64 + Vulkan** (user-local build, no root):
  `tools/bootstrap_wine_runtime.sh` builds it from the pinned source tarball
  with MinGW-w64, Vulkan, X11, ALSA/PulseAudio and Xcomposite/XF86VidMode.
  `wine_runtime_probe.py` + `tools/wine_probes/wine_probe.cpp` run layered
  capability probes. The older user-local Wine 11.21 (`~/wine/bin/wine`) was
  built without Vulkan and cannot run DXVK.
- **Xvfb** with a private/persistent display (e.g. `Xvfb :77 ... &` and
  `DISPLAY=:77`). `xvfb-run -a` did not reliably propagate `DISPLAY` to Wine.
  Mesa llvmpipe (`LIBGL_ALWAYS_SOFTWARE=1`) or zink/lavapipe provides a GL
  context; a Vulkan-enabled Wine enables the DXVK path.
- **Native DirectX/VC++ DLLs** as needed: `mfc100.dll` (VC++ 2010 x86) for
  `GTR2Dedicated.exe`/GTR2, native `d3dx9_*.dll`, and DXVK `d3d9.dll` for the
  DXVK path. Not bundled; keep provenance and do not commit DLLs.
- **`runtime_sandbox.py`** builds a safe overlay for substituted track files:
  every written path is a real directory; untouched stock files stay symlinks.
  Never write through a symlinked game-install path.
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