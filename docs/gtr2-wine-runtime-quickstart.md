# GTR2 + GTR2Config under Wine — canonical quickstart (current verified setup)

**Status:** current end-to-end recipe verified read-only on 2026-12-18 for the
standalone **Wine 11.22 modern-WoW64 + Vulkan + DXVK v3.2** stack on this host.
This is **Wine runtime** validation, not native-Windows validation. It does not
launch a game and does not spend any runtime/acceptance budget.

Use this file first for a new setup. Historical recipes (`docs/wine-runtime-guide.md`
Wine 11.21/no-Vulkan/Mesa, `docs/gtr2-runtime-setup.md` UMU-Proton/steamrt4,
old exe patches, old no-hardware GTR2Config save notes) are retained for history
and are **not** the current default. See `docs/wine-runtime-bootstrap.md` for the
build/probe details and `knowledge/topics/runtime-wine.md` for the evidence log.

## TL;DR / decision table

| Situation | Current default |
|---|---|
| Run GTR2 client / GTR2Config on this host | Standalone `~/wine-11.22-vulkan/bin/wine` (modern-WoW64 + Vulkan), full-copy scratch sandbox, game-dir native DXVK v3.2 `d3d9.dll` + DirectX June 2010 / VC++ runtime DLLs, prefix safety registry, explicit Xvfb `:79` `1280x1024x24 -nolisten tcp` |
| Reuse an existing prefix | `WINEPREFIX=${TMPDIR:-/tmp}/opencode/gtr2_standalone_prefix` (verify safety registry first with `tools/gtr2_wine_env.py --check`) |
| Fresh compatible host | Build/reuse Wine 11.22 modern-WoW64 with Vulkan, create a fresh prefix + safety registry, full-copy sandbox + overlay DLLs from legal sources, verify hashes/provenance |
| Old `~/wine/bin/wine` 11.21 | **Historical/non-default**; compiled without Vulkan, cannot run DXVK; do not put it on PATH for GTR2 |
| UMU-Proton/steamrt4 recipe, `VK_ICD_FILENAMES`, `LD_LIBRARY_PATH`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `umu-run` | **Historical/not used** by the current standalone path; a common migration trap |
| Old exe patches/VRAM-gate patch (`0x53C0`) | **Not used**; current sandbox `GTR2.exe`/`GTR2Config.exe` match stock unpatched hashes |
| GTR2Config save/cancel mappings | Only historical 2026-12-02 Wine 11.21/no-hardware evidence; current standalone probe verified dialog render only. Back up `Config.ini` and prefer manual edits for unattended runs |
| Converted content playability | Track/car conversion runtime acceptance is tracked separately in `docs/current-mission.md`; Wine-runtime success is not native-Windows validation and converted playability is not generally proven |

Verified stock hashes (2026-12-18 read-only audit):

| File | SHA-256 | Note |
|---|---|---|
| `GTR2.exe` | `0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f` | stock equals sandbox; unpatched |
| `GTR2Config.exe` | `9f1846470720fc13bca35f07a2dba086c6f3c86eb5e8b7fe4daa237997b529ff` | stock equals sandbox; unpatched |
| `GTR2Dedicated.exe` | `ccb8183bd7c1d5ac037f96ace643cdb529d05f4441fad88a28b87cad14f6664e` | stock equals sandbox; server scope note below |
| `GTR2.exe`/`GTR2Config.exe` on disk | same hashes in `../isimotor/GTR2Steam/` and sandbox | no patch applied |

## 1. Prerequisites (host tools and scope)

- Linux host with a working Vulkan loader/ICD and GPU capable of DXVK; tested on
  Rocky Linux 9.9, glibc 2.34, NVIDIA GeForce GTX 1060 6GB. Record the GPU/driver
  at run time instead of hard-coding an old patch number:
  `nvidia-smi --query-gpu=name,driver_version --format=csv,noheader` (host audit
  2026-12-18: `NVIDIA GeForce GTX 1060 6GB, 580.196.11`) and `vulkaninfo --summary`.
- `Xvfb`, `xdpyinfo`, `xwininfo` (required display/evidence tools); ImageMagick
  `import` and `tesseract` are optional for screenshots/OCR; `libX11`/`libXtst`
  are needed only for the optional navigation helper; `objdump` is optional for
  PE import checks; Python 3.9+ and `bash` for helper/scripts. `shellcheck` is
  optional for launcher linting.
- A legal, read-only GTR2 install (for example `../isimotor/GTR2Steam`). Never
  modify game installs/corpora. Never commit game data, DLL binaries, or
  third-party redistributables into this repo.
- **Scratch paths and permissions:** the verified runtime assets live under
  `/tmp/opencode/` and are mode `0700` owned by the current host user. Another
  Unix UID cannot assume access: run as the same user or provision your own
  private prefix/sandbox/overlay from the read-only game + legal DLL sources;
  never chmod/relax shared `/tmp` assets. `/tmp` is disposable and subject to
  `systemd-tmpfiles` cleanup (10 days); keep a durable copy outside `/tmp` when
  long-term preservation matters (see `docs/tmpdir-policy.md` and the preserved
  backup under `../gtr2-restored-runtime-20261215/`).
- **No launch during offline checks:** `tools/gtr2_wine_env.py --check` is
  read-only and never launches `GTR2.exe`, `GTR2Config.exe`, Wine, or Xvfb.

## 2. Wine 11.22 modern-WoW64 + Vulkan

Verified install: `~/wine-11.22-vulkan` (user-local, no root/system Wine; host
has no system `wine`). Pinned source and build provenance:

- Source tarball `wine-11.22.tar.xz` SHA-256
  `f172e9c1be73e862057deae1f0e03ce95919986c5df8a18e1c0829c34863c9ee`
- `~/wine-11.22-vulkan/bin/wine` SHA-256
  `5acd1164cf894ebb780a143f47e179f7e0b8585a5817f13c5f81540db406051f`
- `~/wine-11.22-vulkan/bin/wineserver` SHA-256
  `4b33a815e2ddfe7d863d9d3bfd26419322c8da75c635fe53b5d4134afe937abe`
- Build manifest: `~/wine-11.22-vulkan/share/gtr2-wine-build-manifest.json`
  (accepted schema: `wine_version: 11.22`, `source_sha256` matching the pinned
  tarball hash, `configure_archs` containing `i386` and `x86_64`, and
  `vulkan_configured` as either a non-empty evidence string or boolean `true`
  — `false`/missing/empty fails the helper; full build recipe in
  `tools/bootstrap_wine_runtime.sh` and `docs/wine-runtime-bootstrap.md`).

Reuse the verified install or build a fresh user-local copy with
`tools/bootstrap_wine_runtime.sh` (`WINE_PREFIX_DIR`, `WINE_DEPS_DIR`,
`WINE_SRC_DIR`, `WINE_BUILD_JOBS=1..8`). The script checks the pinned source
SHA-256, refuses missing tools/insufficient disk, lowers process limits, and
never imports game data. Do not substitute the old `~/wine/bin/wine` 11.21
(compiled without Vulkan) or an untested build expecting DXVK to work.

## 3. Fresh/reusable prefix and safety registry

The working verified prefix is `/tmp/opencode/gtr2_standalone_prefix`. A fresh
prefix needs only a display + `wine cmd /c ver`/`wineboot` to initialize, then
the safety registry below. The current minimal standalone path does **not**
require copying `mfc100.dll` into prefix `system32`/`syswow64`, setting
`Graphics=x11`, or using a special prefix layout — those are historical 11.21
advice. The prefix contains Wine **builtin** `d3d9.dll` files (hashes differ
from the game-dir overlay; sizes 2,073,559 B system32 / 1,737,183 B syswow64);
the working game loads the **game-dir native DXVK v3.2 `d3d9.dll`** via
`d3d9=n`. There is no `mfc100.dll` in the verified prefix.

Create/reuse a prefix (these are prefix-management commands, not GTR2 launches;
run only when provisioning your own prefix):

```sh
export WINE_BIN="$HOME/wine-11.22-vulkan/bin/wine"
export WINEPREFIX="${TMPDIR:-/tmp}/opencode/my_gtr2_prefix"   # use your own path
Xvfb :79 -screen 0 1280x1024x24 -nolisten tcp >${TMPDIR:-/tmp}/opencode/xvfb.log 2>&1 &
# Wait until xdpyinfo -display :79 succeeds before continuing.
export DISPLAY=:79
"$WINE_BIN" cmd /c ver        # initializes prefix; expect Microsoft Windows 10.0.19045
```

Apply and verify the safety registry settings (prevents `winedbg`/`conhost`
process storms and the null DirectSound endpoint on DRIVE):

```sh
"$WINE_BIN" reg add 'HKLM\Software\Microsoft\Windows NT\CurrentVersion\AeDebug' \
  /v Debugger /t REG_SZ /d '/bin/true %ld %ld' /f
"$WINE_BIN" reg add 'HKLM\Software\Wow6432Node\Microsoft\Windows NT\CurrentVersion\AeDebug' \
  /v Debugger /t REG_SZ /d '/bin/true %ld %ld' /f
"$WINE_BIN" reg add 'HKCU\Software\Wine\WineDbg' /v AutoDebugger /t REG_DWORD /d 0 /f
"$WINE_BIN" reg add 'HKCU\Software\Wine\WineDbg' /v ShowCrashDialog /t REG_DWORD /d 0 /f
"$WINE_BIN" reg add 'HKCU\Software\Wine\Drivers\winealsa.drv' \
  /v ALSAOutputDevices /t REG_MULTI_SZ /d null /f
# Read-only verification:
grep -a -E 'AeDebug|Debugger|AutoDebugger|ShowCrashDialog|ALSAOutputDevices' \
  "$WINEPREFIX/user.reg" "$WINEPREFIX/system.reg"
```

Expected values: no-op `Debugger=/bin/true %ld %ld` in both native and
Wow6432Node AeDebug hives (`Auto=1`), `AutoDebugger=0`, `ShowCrashDialog=0`,
`ALSAOutputDevices="null"` (Wine may save it as `str(7):"null\0"`). No
`Graphics=x11` key is required on this path. `AeDebug Auto` alone is not enough;
the no-op `Debugger` plus `ulimit -u 400` is the safety boundary.

## 4. Full-copy sandbox + overlay

**Canonical client procedure: copy the whole game tree into scratch; never
assemble a GTR2 client/GTR2Config sandbox from symlinks.** The historical
`runtime_sandbox.py` overlay helper now materializes root `Config.ini` **and the
whole `UserData` tree** (configs, logs, profiles) as real copies, but other
untouched files remain symlinks there; treat it as an offline/dedicated helper,
not the client recipe. The current working sandbox is a full copy with
**0 symlinks**, and the helper rejects symlinked sandboxes/overlays (`FAIL`,
not a warning).

```sh
# Fresh-host placeholders: use your own paths (this host's preserved verified
# assets are /tmp/opencode/gtr2_standalone_{sandbox,prefix} and
# /tmp/opencode/gtr2_runtime_overlay; do not write to those preserved assets).
GAME_ROOT="/path/to/read-only/GTR2Steam"   # this host: ../isimotor/GTR2Steam (read-only)
SANDBOX="${TMPDIR:-/tmp}/opencode/my_gtr2_sandbox"
OVERLAY="${TMPDIR:-/tmp}/opencode/my_gtr2_overlay"
df -h "${TMPDIR:-/tmp}"                    # check free space first

# 1) Assemble a real-files overlay on a fresh host from legal copies (no symlinks).
mkdir -p "$OVERLAY"
# Copy the acquired DLLs/Config.ini/UserData/helpers into "$OVERLAY" (required
# DLLs listed below), then verify the complete set:
python3 tools/gtr2_wine_env.py --list-required > "${TMPDIR:-/tmp}/gtr2-required.sha256"
( cd "$OVERLAY" && sha256sum -c "${TMPDIR:-/tmp}/gtr2-required.sha256" )

# 2) Stock full copy first; back up configs/profiles you may have customized.
mkdir -p "$SANDBOX"
rsync -a --delete "$GAME_ROOT/" "$SANDBOX/"   # or: cp -a "$GAME_ROOT/." "$SANDBOX/"
chmod -R u+w "$SANDBOX"                       # only your scratch copy
cp -a "$SANDBOX/Config.ini" "$SANDBOX/Config.ini.stock.bak"
cp -a "$SANDBOX/UserData/Shovas/Shovas.PLR" "$SANDBOX/UserData/Shovas/Shovas.PLR.stock.bak"

# 3) Overlay LAST: overwrites matching Config.ini/UserData/helper files; verify/restore deliberately.
cp -a "$OVERLAY/." "$SANDBOX/"
sha256sum "$SANDBOX/GTR2.exe" "$SANDBOX/GTR2Config.exe" "$SANDBOX/d3d9.dll" "$SANDBOX/DSETUP.dll"
# If you had custom Config.ini/profile values, compare/restore from *.bak explicitly.
```

`cp -a "$OVERLAY/." "$SANDBOX/"` silently overwrites matching sandbox files,
including `Config.ini` (885 B, SHA-256
`5df175e05eb0452d8ad4311695baf53a3bb5983fe9032198e0cb5d9b6c83d4e1`) and
`UserData/Shovas/Shovas.PLR`; always back up custom configs/profiles before
that copy and restore/merge deliberately (see §4.3). On this host the verified
sandbox is `/tmp/opencode/gtr2_standalone_sandbox`; the preserved overlay is
`/tmp/opencode/gtr2_runtime_overlay` with a durable backup described in
`../gtr2-project-archive/RESTORED_RUNTIME.md`. Materialize your own scratch
sandbox rather than writing to the preserved runtime assets.

### 4.1 PE direct-import truth

Verified with read-only `objdump -p` on the unpatched stock EXEs:

| Executable | Direct DLL imports | Key implication |
|---|---|---|
| `GTR2.exe` | `d3d9.dll`, `d3dx9_41.dll`, `binkw32.dll`, `DINPUT8.dll`, `mss32.dll`, `Net.dll`, `dbghelp.dll` + system `RPCRT4/WS2_32/KERNEL32/USER32/GDI32/ADVAPI32/SHELL32` | Directly needs `d3dx9_41`, `d3d9`, `binkw32`; does **not** directly import `d3dx9_31/42/43` or `DSETUP.dll` |
| `GTR2Config.exe` | `binkw32.dll`, `d3d9.dll`, `DSETUP.dll`, `COMCTL32.dll` + system `KERNEL32/USER32/ADVAPI32/SHELL32/GDI32` | Missing `DSETUP.dll`/`binkw32.dll` explains silent loader failure; **no direct D3DX9 or MFC100 import** |
| `GTR2Dedicated.exe` | `d3d9.dll`, `d3dx9_41.dll`, `binkw32.dll`, `DINPUT8.dll`, `mss32.dll`, `Net_dedicated.dll`, `dbghelp.dll` + system | Server scope: reads GameData `.gdb/.trk/.hat`, never opens track mesh archives (also true for stock); not needed for client setup |

`d3dx9_31/42/43`, `d3dcompiler_43`, `d3dxof`, `mfc42`/`mfc100`, `msvcr80/90`,
`msvcp80/90`, and `DSETUP.dll` are runtime-transitive/optional helpers for
different paths/overrides; keep the supplied overlay files and hashes intact.

### 4.2 Required overlay files, hashes, provenance, and case hazard

Do not copy DLL binaries or game data into this repo. On the same host, reuse
the preserved overlay only by copying into your own sandbox; on a fresh host,
obtain legal copies from the redistributables/upstream releases and verify
these SHA-256 values:

| File | Bytes | SHA-256 | Role / provenance |
|---|---|---|---|
| `d3d9.dll` | 8,097,792 | `6db168cd45c664e8143d69936f5f70bbb7e1f51e806537e1b95f21843bf2edfb` | DXVK v3.2 x86 game-dir native D3D9 (same hash as pinned gtr2.1 reference) |
| `DSETUP.dll` | 95,576 | `2a61679eeedabf7d0d0ac14e5447486575622d6b7cfa56f136c1576ff96da21f` | DirectX June 2010 DirectSetup, uppercase overlay file |
| `dsetup.dll` (stock lowercase) | 35,328 | `0fdfff9a5db0bd4b16a9663a6616308c511a21e3bec0bbed60ddfa2597c73acf` | Stock GTR2Steam file; **name-collides case-insensitively** with overlay `DSETUP.dll`; both coexist on this case-sensitive Linux tree — do not let a case-insensitive copy overwrite the overlay file |
| `binkw32.dll` (stock) | 338,944 | `14594525d4416e25eea990b16b9675a4d1db945f8033607800d260dfde3f3649` | Stock game copy; do not strip from a client sandbox |
| `d3dx9_31.dll` | 2,414,360 | `e2065619fe6eb0034833b1dc0369deb4a6edc3110e38a1132eeafcf430c578a5` | DirectX June 2010; old guide's list omitted 31 (20-file set is `d3dx9_24..43`) |
| `d3dx9_41.dll` | 4,178,264 | `6ac4df203af419d3f3b7d9a99e14a3490ea3ad307c474bfe36baea642b1421f6` | Direct import of `GTR2.exe`/`GTR2Dedicated.exe` |
| `d3dx9_43.dll` | 1,998,168 | `0b28546be22c71834501f7d7185ede5d79742457331c7ee09efc14490dd64f5f` | DirectX June 2010 |
| `d3dcompiler_43.dll` | 280,918 | `de80d592dd14c3187d8cc60483f7485e8cd88636d27ba525ec46c97254428f77` | DirectX June 2010 |
| `d3dxof.dll` | 418,994 | `34554736e3640c948be6dceaff5130f3e1d09ea353fcb03c3f2c351317ce66a8` | DirectX June 2010 |
| `mfc42.dll` | 995,383 | `ec63a85030c60716acdcf060abfaa95a6a3528631622fa60e7d17fbea2f751f9` | Legacy VC++ runtime (override `mfc42=n,b`) |
| `mfc100.dll` | 4,342,088 | `bf38dda13b938b49a4df72b6477342373ee6e151be12c25cb0c17662fcb4bcd4` | VC++ 2010 x86 runtime (game-dir, not prefix) |
| `msvcr80.dll` / `msvcr90.dll` | 3,287,091 / 3,282,147 | `1ffb3a4c52d8f65a12f49fc1d2018e0d8d859454b16ea95a5f16f8a0302d29eb` / `d34f6bccd1fd818d6e0ea7f441fe96537e96c548d8956dd1f95e6b1f0f49b236` | VC++ 2005/2008 x86 runtimes |
| `msvcp80.dll` / `msvcp90.dll` | 3,713,966 / 3,718,867 | `479e442a576c1e7e6202cb4d676336c12658e770c90bc4054b240e490e06d1cf` / `bb07ca84a1bc73ec2d5c7489755d063d65cbb99ba10b4ca4d5f13a7174ea88c6` | VC++ 2005/2008 x86 runtimes |

Complete required overlay DLL set (30 files; verify with
`python3 tools/gtr2_wine_env.py --list-required > required.sha256 && (cd "$OVERLAY" && sha256sum -c required.sha256)`):

```text
6db168cd45c664e8143d69936f5f70bbb7e1f51e806537e1b95f21843bf2edfb  d3d9.dll
de80d592dd14c3187d8cc60483f7485e8cd88636d27ba525ec46c97254428f77  d3dcompiler_43.dll
94ec67763f67932dd4273ef5cc12889a5cef090ffea3ee78a80c7b530272b1b5  d3dx9_24.dll
4c54df27ce84d21b2924e64ff79b13e7876ce85d8e0c9c1d0abd8da73888187a  d3dx9_25.dll
8ea96fe01c3c86a36fcb3795ae03eb12034003e335ef475571efaeda17c5bc78  d3dx9_26.dll
a70d571cd675c97c9eeb4a234dba1d667ffb54ec3bb14defb36b3e2f605ae257  d3dx9_27.dll
f3e391b5f1c1f9637cabf2b812b6f5d65e4776c89d779f506f6b643cc563176d  d3dx9_28.dll
c5e21c18f8c79bc517da59e3192c39ea73bdcaf85867628187f6b3cca07dd21f  d3dx9_29.dll
5edeed79f2359527a55b8189cfa8b9b121cd608d44eead905a0f3436938ad532  d3dx9_30.dll
e2065619fe6eb0034833b1dc0369deb4a6edc3110e38a1132eeafcf430c578a5  d3dx9_31.dll
e96693794daa05a75a83c11df2e7b42f2de61567c6ad0b69e353b50f6c88119f  d3dx9_32.dll
c6b7b2ad7742dde5dd8d1a35fdc1c185e586e551ad9c74d3fb21759cd8ca4da8  d3dx9_33.dll
b6f77f06518d35345fb61172b6a13159125ed60c469d28b1a2e07970e9ddf81d  d3dx9_34.dll
2198022938156b790e9cfb0f7997494b66a11a1ad49b395be58251d635b66b26  d3dx9_35.dll
c12f0ab0338eb5031d3d04beaf7208ac848f7e037d21ff963d2af90221cbe935  d3dx9_36.dll
c2ccb84c672a9d8966e82a28005a4269886ee304972ac3590c0b8a9c1622a3d8  d3dx9_37.dll
743e77a228e7d75442263ad70051e44534f7972c6326fd34b505a9c2c245894b  d3dx9_38.dll
5d29988cad858f754ecc62c3d30de555f82cc21b5b26c448b890295e9b7bee82  d3dx9_39.dll
16fd909aeb68d0d1aca8529dc7f78880b97d6649d70ce8d03a2c858bc28e216b  d3dx9_40.dll
6ac4df203af419d3f3b7d9a99e14a3490ea3ad307c474bfe36baea642b1421f6  d3dx9_41.dll
f8b9cfab7fffbc8f98e41aa439d72921dc180634a1febca2a9d41a0df35d3472  d3dx9_42.dll
0b28546be22c71834501f7d7185ede5d79742457331c7ee09efc14490dd64f5f  d3dx9_43.dll
34554736e3640c948be6dceaff5130f3e1d09ea353fcb03c3f2c351317ce66a8  d3dxof.dll
2a61679eeedabf7d0d0ac14e5447486575622d6b7cfa56f136c1576ff96da21f  DSETUP.dll
bf38dda13b938b49a4df72b6477342373ee6e151be12c25cb0c17662fcb4bcd4  mfc100.dll
ec63a85030c60716acdcf060abfaa95a6a3528631622fa60e7d17fbea2f751f9  mfc42.dll
479e442a576c1e7e6202cb4d676336c12658e770c90bc4054b240e490e06d1cf  msvcp80.dll
bb07ca84a1bc73ec2d5c7489755d063d65cbb99ba10b4ca4d5f13a7174ea88c6  msvcp90.dll
1ffb3a4c52d8f65a12f49fc1d2018e0d8d859454b16ea95a5f16f8a0302d29eb  msvcr80.dll
d34f6bccd1fd818d6e0ea7f441fe96537e96c548d8956dd1f95e6b1f0f49b236  msvcr90.dll
```

**Required vs optional overlay files:** the 30 DLLs listed above are required
and hash-verified by the helper; `Config.ini` and the `UserData/` profile/server
files (`UserData/Shovas/Shovas.PLR`, `Shovas.gal`, `DedicatedServer.ini`) are
required for the working client/config behavior described in §§4.3/5 (their
hashes are recorded in the archive manifest and they overwrite matching sandbox
files — see the copy order above). Optional helper/probe executables
(`asyncstate.exe`, `sendinput_helper.exe`, `sendinput_helper2.exe`) are **not**
required for client/GTR2Config rendering or hash-checked by `--list-required`;
copy them only if you use that automation helper. The complete set with exact
hashes is recorded in
`../gtr2-project-archive/runtime-evidence/wine-environment-20261218/environment_manifest.json`.
Legal fresh-host sources: Microsoft DirectX End-User Runtimes (June 2010)
redistributable for `d3dx9_24..43`, `d3dcompiler_43`, `d3dxof`, `DSETUP.dll`;
Visual C++ 2005 x86 redistributable for `msvcr80`/`msvcp80`; Visual C++ 2008
x86 redistributable for `msvcr90`/`msvcp90`; Visual C++ 2010 x86 redistributable
for `mfc100` (note: `mfc100.dll` directly imports `MSVCR100.dll`, which is not
in the overlay; the working prefix provides Wine builtin
`msvcr100.dll`/`msvcp100.dll`, so a fresh host without those builtins needs the
VC++ 2010 x86 runtime); legacy `mfc42` from the matching VC++ runtime
redistributable; DXVK **v3.2** x86 release for `d3d9.dll`. Verify the hashes
above after acquisition; do not bundle these files in git.

**Case-collision copy hazard:** stock lowercase `dsetup.dll` (35,328 B,
`0fdfff...`) and overlay uppercase `DSETUP.dll` (95,576 B, `2a61...`) name-collide
case-insensitively; both coexist on this case-sensitive Linux tree. Do not let a
case-insensitive or case-normalizing copy of stock overwrite the overlay file.
Copy the overlay last or verify both names/hashes after any copy and keep
provenance explicit. Do not replace overlay `DSETUP.dll` with the stock file.

### 4.3 Config.ini / UserData

The working sandbox `Config.ini` (885 B, real file, not a symlink) has safe
values:

```ini
VIDEOMODE=1
VIDEORAM=256
SHADERLEVEL=0
FSAA=0
VSYNC=0
WINDOWEDMODE=0
RUNBENCHMARKS=0
```

`VIDEOMODE=0` and `VIDEOMODE=1` are documented safe on this stack;
`VIDEOMODE>=2` crashed at `0x59D46C` in the historical 11.21/llvmpipe
configuration (`TvOverlayMan::CreateOverlays` unchecked index), so keep `0`/`1`
unless you explicitly test another value.

**UserData / profile handling:** the working overlay carries
`UserData/Shovas/Shovas.PLR` — 50,903 B, SHA-256
`22d699bda6880bbb5f3cf22959f42f7935fab7069a174955f35eaa362d2cb214` — whereas
read-only stock `GTR2Steam/UserData/Shovas/Shovas.PLR` is 50,891 B, SHA-256
`b8d210090f4d79251df32c6baaf440553224e168359ad3a3f784ea058a7215` (verified
read-only 2026-12-18). Use the working overlay profile when automation/mouse
steering settings or its track/AI pairing are needed for consistent unattended
runs (`Track File` and `AI Database File` in the PLR must refer to the same
track); for a clean stock/fresh profile start from the stock copy or let GTR2
create one, then select the track manually and verify `Config.ini`. Before any
overlay copy, back up custom `UserData/Shovas/Shovas.PLR`, `Shovas.gal`,
`DedicatedServer.ini` and root `Config.ini` (see §4 copy order); restore your
profile deliberately afterwards, because `cp -a "$OVERLAY/." "$SANDBOX/"`
overwrites those files. `UserData/DedicatedServer.ini` is the dedicated-server
config written by `runtime_sandbox.py`; `Shovas.gal` stores gallery metadata.

`runtime_sandbox.patch_client_config()` forces `VIDEOMODE=0`/`VIDEORAM=256` for
old llvmpipe cases; it is not required for the current standalone config values
above. The current sandbox was verified as a full copy with 0 symlinks;
`runtime_sandbox.py` now copies root `Config.ini` and materializes the whole
`UserData` tree as real files/directories, and `assert_no_mutable_symlinks()`
covers `Config.ini`, `UserData` recursively, substitution ancestors and extra
mutable paths, but the full-copy client procedure above remains canonical.

## 5. Run GTR2Config.exe

Start a display and verify it first (use a private display number in your own
run if `:79` is busy; terminate only displays you started):

```sh
export WINE_BIN="$HOME/wine-11.22-vulkan/bin/wine"
export WINEPREFIX="${TMPDIR:-/tmp}/opencode/gtr2_standalone_prefix"  # or your prefix
export WINEDEBUG=-all
export WINEDLLOVERRIDES='d3d9=n;d3dx9_31=n;d3dx9_41=n;d3dx9_42=n;d3dx9_43=n;mfc42=n,b;mscoree=b;mshtml=d'
export DISPLAY=:79
Xvfb "$DISPLAY" -screen 0 1280x1024x24 -nolisten tcp >${TMPDIR:-/tmp}/opencode/xvfb.log 2>&1 &
# Wait for ready: xdpyinfo -display "$DISPLAY" >/dev/null && xwininfo -display "$DISPLAY" -root >/dev/null
cd "${TMPDIR:-/tmp}/opencode/gtr2_standalone_sandbox"
(ulimit -u 400; nice -n 5 ionice -c 2 -n 6 timeout -k 5 120 \
  "$WINE_BIN" ./GTR2Config.exe)
```

`tools/gtr2_wine_env.py --print-env` emits the same environment block
parameterized for your paths; `--dry-run --stage gtr2config` prints a shellcheck-
able plan without executing anything.

Expected/observed behavior and **evidence boundaries**:

- **Current verified (standalone 2026-12-16, Wine 11.22 + DXVK v3.2/native
  overrides):** `GTR2Config.exe` opened and rendered the `"GTR2 Configuration"`
  dialog (window `467x375+278+209`, 4,083-color screenshot under the probe's
  private Xvfb `1024x768x24`), then the bounded probe terminated the process
  group. This was a **window/render check only**.
- **Not verified in the current standalone path:** interactive OK-save field
  mappings, Cancel exit code 255, or clean exit without external termination.
  Those details come from the historical 2026-12-02 Wine 11.21/no-hardware probe
  (`docs/runtime-validation.md`): OK/save persisted tested settings, Cancel left
  config unchanged but exited 255, `GTR2Config` rewrote
  `VIDEORAM/VIDEODRIVER/VIDEOMODE` to `0/0/2`, `WM_COMMAND`/`IDOK`/`IDCANCEL`
  dialog proc `0x406090`, optional `0x53C0` VRAM-gate patch. Do not present
  them as freshly verified standalone behavior or hook them into automation
  without a new authorized run.
- `GTR2Config.exe` is a Win32 dialog with no auto-exit and writes the
  **game-folder `Config.ini`** used by `GTR2.exe`; it may rewrite/drop keys
  (`[AUTOLAUNCH]`, casing, `VIDEO*`, detail keys) on save. Recommended unattended
  workflow: **back up `Config.ini`, prefer manual Config.ini edits, diff after
  any GTR2Config save, and re-check `VIDEOMODE` before launching GTR2**. Use
  explicit process cleanup (`kill` the exact owned `GTR2Config.exe`/wine
  process group or `wineserver -k` on your own prefix) and stop only your Xvfb.
- Capture evidence if needed:
  `import -display "$DISPLAY" -window root /tmp/opencode/gtr2config.png`;
  inspect with `xwininfo -display "$DISPLAY" -root -tree` and
  `WINEDEBUG=+loaddll,+err` only for bounded troubleshooting.
- Wrong rendering path (`d3d9=b` forcing builtin WineD3D) caused silent exit in
  older tests; use the native DXVK game-dir path (`d3d9=n`).

### 5.1 `wine_runtime_probe.py` (optional layered probe, no GTR2 provisioning)

`wine_runtime_probe.py` is a separate capability probe; it does not provision a
prefix/overlay/sandbox/Config.ini for you. Details that matter:

- `--overlay-dir DIR` copies only `d3dx9_43.dll` and `d3dx9_42.dll` into the
  probe work dir; `--dxvk-dll FILE` copies that `d3d9.dll` into the probe work
  dir.
- Optional stages `gtr2config` and `gtr2client` require a pre-prepared
  `--gtr2-sandbox DIR` and matching `--gtr2-overrides`; the sandbox itself must
  already contain the native DLLs/overlay/Config/UserData.
- Default stages: `loader,version,prefix,arch,gdi,x11,vk,d3d9,d3dx9,dsound,dinput,shm,debug`;
  `--stages` selects/reorders a subset; default stops on first failure
  (`--continue-on-fail` continues); `--keep` keeps scratch; `--prefix` reuses an
  existing prefix; `--evidence-dir` copies screenshots/logs; `--display` uses an
  existing display, otherwise the probe starts a private Xvfb
  `1024x768x24` via `-displayfd`.
- The probe's fresh-prefix safety setup configures AeDebug/WineDbg/ALSA-null
  but not `Graphics=x11`. Its DXVK probe may use `d3d9=n,b` (native-first with
  fallback), whereas the working game script uses `d3d9=n` (native-only); both
  are native-first, differing for probe fallback vs production native-only.
- Current probe evidence: 15/15 stages passed on fresh prefix (2026-12-16);
  `gtr2config` stage rendered the dialog (4,083 colors), `gtr2client` rendered
  the menu (51,540 colors). Probe client window was `GTR2` **1024x768** on the
  probe's private `1024x768x24` Xvfb; production E1/E4 runs use Xvfb `:79`
  **1280x1024x24** with a 1280x1024 window / 1280x960 render (32-px bars).
  Window size depends on Xvfb/`Config.ini`; detect by window title
  `"GTR2"`/process/DXVK log/OCR rather than hard-coding one pixel size. UI
  coordinate mapping in `gtr2_x11_nav.py` scales from client geometry and the
  800x600 canvas (e.g. 32-px client offset at 1280x960), not a universal fixed
  pixel pair.

Example invocation (stages are bounded; no game launch is needed for offline
checks, and optional game stages are outside this documentation WU):

```sh
python3 wine_runtime_probe.py \
  --wine-bin "$HOME/wine-11.22-vulkan/bin/wine" \
  --overlay-dir "${TMPDIR:-/tmp}/opencode/gtr2_runtime_overlay" \
  --dxvk-dll "${TMPDIR:-/tmp}/opencode/gtr2_runtime_overlay/d3d9.dll" \
  --stages loader,version,prefix,arch,gdi,x11,vk,d3d9,d3dx9,dsound,dinput,shm,debug \
  --json /tmp/opencode/standalone_probe_check.json
```

## 6. Run GTR2.exe (stock/current standalone path)

Same environment block as above; start/verify a display, choose a **full-copy**
sandbox, and bound the run:

```sh
export WINE_BIN="$HOME/wine-11.22-vulkan/bin/wine"
export WINEPREFIX="${TMPDIR:-/tmp}/opencode/gtr2_standalone_prefix"
export WINEDEBUG=-all
export WINEDLLOVERRIDES='d3d9=n;d3dx9_31=n;d3dx9_41=n;d3dx9_42=n;d3dx9_43=n;mfc42=n,b;mscoree=b;mshtml=d'
export DISPLAY=:79
cd "${TMPDIR:-/tmp}/opencode/gtr2_standalone_sandbox"
(ulimit -u 400; nice -n 5 ionice -c 2 -n 6 timeout -k 5 7200 \
  "$WINE_BIN" ./GTR2.exe +trace=1000)
```

Expected healthy signs:

- `xwininfo`/`xwininfo -root -tree` shows a viewable top-level `"GTR2"` window
  (size depends on display/config; production E1/E4: 1280x1024 on Xvfb :79);
  `GTR2Config` dialog title is `"GTR2 Configuration"`.
- DXVK log (in sandbox or `DXVK_LOG_PATH` if set) reports `DXVK: v3.2`,
  `File: GTR2.exe`, Vulkan via `winevulkan.dll`, and an NVIDIA GTX 1060 device;
  rendering produces non-black screenshots.
- `UserData/Log/trace.txt` reaches `Game::Restart`/`PlayerFile::Restart` (note
  that trace stopping at `PlayerFile::Restart` on the monitor is the normal
  idle state waiting for input, not a hang); stock E1 full-lap evidence shows
  `LAP COMPLETE 0->1`, valid telemetry, screenshots, and 0 minidumps.
- Stock/current probe evidence: standalone probe 15/15 including
  `GTR2` main menu (51,540 colors); E1 stock Ferrari 360 + Anderstorp full lap
  PASS (`playability-e1-stock-full-lap-20261218`, t=273.5 s); E4 converted
  Race07 BMW 320si on stock Anderstorp PASS (1/<=2); E5 Velopark converted
  attempt 4/4 FAIL; FT-R2 Formula Truck 2/<=2 spent 0 remaining with a post-load
  crash blocker (2026-12-18 paused/open). Converted-content matrix/playability beyond
  those documented cells remains unproven; this is Wine runtime, not native
  Windows validation.
- Optional automation (`gtr2_x11_nav.py`/`gtr2_drive_linux.py`) is separate
  from basic launch; see `docs/runtime-acceptance-harness.md` and
  `knowledge/topics/runtime-wine.md`. It needs `libX11`/`libXtst` and focuses the
  top-level `GTR2` window; do not assume fixed pixel coordinates across display
  sizes.

Cleanup: kill only exact owned game/PID processes - record the `GTR2.exe` PID you launched (or filter by same UID + your sandbox path via `/proc/<pid>/status` and `/proc/<pid>/cwd`); **never** `pgrep/pkill -x GTR2.exe` by name, which can hit another workspace's game. Use `wine`/`wineserver -k` only for your own prefix, terminate the Xvfb you started, and leave read-only corpora/preserved assets untouched.

## 7. Machine-readable manifest and check helper

- Environment manifest (read-only audit 2026-12-18, hashes/provenance/evidence
  boundaries/permissions/dynamic GPU): `../gtr2-project-archive/runtime-evidence/wine-environment-20261218/environment_manifest.json`.
- Helper: `tools/gtr2_wine_env.py` (no game/Wine/Xvfb launches; read-only):

```sh
python3 tools/gtr2_wine_env.py --check            # human PASS/WARN/FAIL report
python3 tools/gtr2_wine_env.py --check --json     # machine-readable report
python3 tools/gtr2_wine_env.py --print-env        # parameterized export block
python3 tools/gtr2_wine_env.py --dry-run --stage gtr2config  # plan only
python3 tools/gtr2_wine_env.py --dry-run --stage gtr2
```

It verifies Wine binary/wineserver/build-manifest hashes (build manifest
accepts `vulkan_configured` as a non-empty evidence string or boolean `true`),
prefix safety registry, overlay/sandbox required DLL hashes, `Config.ini`
real-file/safe-value checks, **any symlink in the canonical sandbox or overlay
FAILS overall** (no warning-only canonical PASS), `DSETUP.dll`/`dsetup.dll` case
collision, stock/sandbox EXE hashes, PE direct imports, prefix-builtin vs
game-dir DXVK distinction, host tools/GPU, and `/tmp/opencode` 0700/owner
permissions. Current host on 2026-12-18: `overall=PASS checks=24` (the extra
check is `overlay_symlinks`; display `:79` is WARN when no Xvfb is running).

All paths are parameterized (`--wine-bin`, `--prefix`, `--sandbox`, `--overlay`,
`--game-root`). `--list-required` prints the complete 30-DLL overlay set as
`<sha256>  <name>` lines for `sha256sum -c`. `--expected-manifest` is
**fail-closed**: it accepts either the archived
`gtr2-wine-environment-manifest-v1` schema (e.g.
`../gtr2-project-archive/runtime-evidence/wine-environment-20261218/environment_manifest.json`)
or a flat/`expected` hash object with all required keys, verifies every hash
it supplies, and exits non-zero with a clean error (no traceback) when the file
is missing/unreadable, malformed, or lacks required keys/DLLs/EXEs. Unit tests
use temporary fixtures and never launch Wine/games.

## 8. Troubleshooting / known failure table

| Symptom | Cause / fix |
|---|---|
| Loader fails/missing libs or `wine: built without Vulkan` | Wrong Wine binary/PATH (`~/wine/bin/wine` 11.21 has no Vulkan). Use `~/wine-11.22-vulkan/bin/wine` + build manifest. |
| Silent GTR2Config/GTR2 exit before window | Missing direct import such as `DSETUP.dll`/`binkw32.dll` (or runtime DLL); run `objdump -p` / helper `--check`, inspect bounded `WINEDEBUG=+loaddll,+err`. |
| Old UMU-Proton/steamrt4/NVIDIA ICD env errors | Remove `umu-run`, `PROTONPATH`, `PRESSURE_VESSEL_FILESYSTEMS_RO`, `VK_ICD_FILENAMES`, `LD_LIBRARY_PATH`; current standalone path needs none. |
| `nodrv_CreateWindow` / no display / `xvfb-run` flakiness | Start explicit Xvfb (`1280x1024x24 -nolisten tcp`), verify `xdpyinfo`/`xwininfo`, `DISPLAY` set. Do not set `LIBGL_ALWAYS_SOFTWARE`/`Graphics=x11` as current requirements (historical llvmpipe advice). |
| DXVK not loaded / builtin d3d9 used / no render | Ensure game-dir `d3d9.dll` hash is DXVK v3.2 `6db168...` and overrides use `d3d9=n`; prefix builtin d3d9 is a different hash and is expected to be overridden. Check DXVK log device/driver; use `nvidia-smi`/`vulkaninfo`. |
| Missing native `d3dx9_*.dll` / builtin fallback | Put full `d3dx9_24..43` set (including `d3dx9_31`), `d3dcompiler_43`, `d3dxof`, `DSETUP.dll` in the sandbox root from legal DirectX June 2010 sources; verify hashes. |
| DRIVE/monitor transition crashes with null DirectSound | Set `winealsa.drv ALSAOutputDevices=null` in prefix registry and verify `user.reg`; keep `ALSAOutputDevices` safety even though ALSA errors may appear. |
| winedbg/conhost process storm or crash dialog loop | Ensure both AeDebug hives have no-op `Debugger=/bin/true %ld %ld`, `WineDbg AutoDebugger=0`/`ShowCrashDialog=0`, and `ulimit -u 400`; never raise process limits blindly. |
| Stale `wineserver`/Xvfb/processes or stale display | Clean only owned processes/display: kill exact game PIDs, `wineserver -k` on your prefix, stop your Xvfb; remove stale `/tmp/.X11-unix/X79` only if owned and no process uses it. |
| Client crashes at `0x59D46C` / after config changes | `VIDEOMODE` >= 2 in historical llvmpipe path; use `VIDEOMODE=0` or `1` (`VIDEORAM=256`) in a backed-up `Config.ini`; re-check after any GTR2Config save/sweep. |
| GTR2Config rewrites/drops Config fields on save | Known historical/current caveat; back up/diff `Config.ini`, prefer manual edits, verify `VIDEOMODE`, and do not automate save/cancel expecting old 11.21 exit behavior without new authorized evidence. |
| VRAM gate dialog / old `0x53C0` patch mention | Historical 11.21/no-hardware probe; current standalone path did not require patching and stock EXE is unpatched. Use safe manual/Config workflow rather than patching binaries. |
| Blank/missing menu text, focus or input issues | Traffic UI/text diagnosis is historical; current standalone renders menus. Ensure latest Wine/DXVK/native DLLs, top-level `GTR2` focus, and geometry-scaled navigation (`gtr2_x11_nav.py`), not fixed pixel coordinates. |
| Write-through/symlink damage to stock install | Never build a client sandbox from symlinks; full-copy scratch only. `runtime_sandbox.py` now copies root `Config.ini` and the whole `UserData` tree as real files/dirs and flags mutable symlinks (recursively under `UserData`), but other untouched files remain symlinks there; it is an offline overlay helper. Helper `--check` FAILS on any sandbox/overlay symlink. Never chmod/relax shared `/tmp` assets. |
| `/tmp/opencode` inaccessible for another project/UID | Directories are `0700` owned by current user. Run as same user or provision a new private prefix/sandbox/overlay; `/tmp` is disposable/tmpfiles 10 days. |
| Windows-version/driver mismatch or stutter | Record actual GPU/driver via `nvidia-smi` and `vulkaninfo`; install Vulkan ICD/loader prerequisites. Do not rely on old fixed `580.196.07` claims. |
| `nvidia-smi`/Vulkan missing on fresh host | Install host Vulkan loader/ICD for the GPU; modern-WoW64 standalone avoids old 32-bit Linux loader extraction recipes when built as documented. |

## 9. Remaining limits / uncertainties

- The current standalone GTR2Config probe did **not** verify OK-save field
  mappings, Cancel exit code, or clean exit; those remain historical 11.21
  no-hardware observations until an explicitly authorized future run checks
  them. Do not hook them into automation.
- Fresh-host reproduction depends on legally obtaining the proprietary Microsoft
  DLLs/DXVK overlay and a compatible Vulkan GPU/driver; hashes/provenance are
  documented, binaries are not bundled in the repo. `/tmp` assets are
  disposable and owner-only.
- Window sizes/screenshots depend on Xvfb/config (`1024x768` probe vs
  `1280x1024` production; 1280x960 render with 32-px bars); detect by
  title/process/log/OCR and scale UI coordinates.
- Runtime evidence is Wine-runtime validation, not native-Windows validation;
  converted-content playability and Formula Truck FT-R2 budgets/blockers remain
  as recorded in `docs/current-mission.md` (E1 PASS, E4 PASS, E5 FAIL, FT-R2
  2/<=2 spent 0 remaining, 2026-12-18 crash blocker paused/open; converted playability
  UNPROVEN). No runtime/acceptance budget was spent by this documentation WU.

## 10. Historical documents (not the default)

- `docs/wine-runtime-guide.md` — historical Wine 11.21/llvmpipe setup, old
  `mfc100` prefix copies, `Graphics=x11`, old blank-UI/menu claims; §5 now
  corrected for Config.ini mutable safety. Use this canonical quickstart first.
- `docs/gtr2-runtime-setup.md` — preserved UMU-Proton + steamrt4 recipe and old
  exe patches/GDI fault context; its old DLL list omitted `d3dx9_31` and its
  sandbox/save notes are historical.
- `docs/wine-runtime-bootstrap.md` — reproducible Wine 11.22 build and probe
  workflow (linked from §2/§5 above).
- `docs/runtime-validation.md`, `docs/runtime-fault-debugging.md`,
  `docs/runtime-acceptance-plan.md`, `docs/runtime-acceptance-harness.md` —
  chronological experiment logs/acceptance protocols; distinguish historical
  entries from current status. `docs/windows-dependency-classification.md` —
  N17/N18 A–E classification. `knowledge/topics/runtime-wine.md` — topic detail
  and evidence log. `../gtr2-project-archive/runtime-evidence/` — raw archived
  evidence.

## 9. Verified software-Vulkan (lavapipe) path (2026-12-21)

Use when the NVIDIA/DXVK path stalls or no GPU path is available:

```sh
export VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.x86_64.json  # Mesa lavapipe
export LP_NUM_THREADS=$(( $(nproc) > 2 ? $(nproc) - 1 : 1 ))        # llvmpipe workers
# same Wine 11.22, prefix, full-copy sandbox, DLL overrides and Xvfb as §6
```

- `vulkaninfo --summary` with that ICD must list `llvmpipe` before launching.
- `VIDEOGUID` must match the current adapter: back up `Config.ini`, run
  `GTR2Config.exe`, click OK, keep only the new `VIDEOGUID`, and restore safe
  `VIDEOMODE` in {0,1}, `VIDEORAM=256` and any dropped fields (2026-12-18).
- Menu navigation works by hover/click (canvas 800x600 mapped to the client);
  the monitor DRIVE button is canvas (752,550). Startup state is intermittent
  across launches (occasional box stall or engine-off spawn) - retry DRIVE.
- `UserData/Log/trace.txt` is **buffered**: never use its tail as a liveness or
  hang indicator. Use the window screenshot/OCR instead.
- Verified so far under lavapipe: session load (`PlayerFile::Restart`), cockpit,
  DRIVE spawn, telemetry attach and movement. A completed lap under software
  rendering is **not** proven.
