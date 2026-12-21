# Standalone Wine runtime bootstrap (Rocky Linux 9, user-local)

> **Current end-to-end setup:** start with
> **`docs/gtr2-wine-runtime-quickstart.md`** for prefix safety registry,
> full-copy sandbox/overlay DLL provenance/hashes, GTR2Config/GTR2 commands,
> evidence boundaries and troubleshooting. This file is the reproducible
> Wine 11.22 build and layered-probe workflow; `tools/gtr2_wine_env.py --check`
> verifies an existing environment read-only (no game launch).

This is the reproducible build/runtime recipe for a clean, Vulkan-enabled,
modern-WoW64 Wine installation that does not depend on the preserved UMU-Proton
pressure-vessel environment. It was created on 2026-12-16 to replace the
configuration-specific `UMU-Proton-11.0-2e` failure with an independently
diagnosable runtime.

**Architecture choice:** the host has no system Wine, and prebuilt Proton/GE
builds previously failed on glibc 2.38 (host is 2.34) or 32-bit Linux loader
dependencies. Wine **11.22** source was chosen as the pinned development build
supplying Vulkan and modern WoW64 (`i386,x86_64` PE with 64-bit Unix host
libraries); Wine Staging was not required. Rootless Podman is installed on the
host but was not needed: a direct user-local build avoids container/namespace
debugging and matches the host glibc/GPU driver. No privileged container,
SELinux change or system package installation was used. The old host Wine 11.21
build was retained untouched for comparison.

## Host and pinned inputs

- Host: Rocky Linux 9.9, glibc 2.34, 8 CPUs, 31 GiB RAM.
- GPU/driver: NVIDIA GeForce GTX 1060 6GB (tested path); record the dynamic
  driver version at run time with `nvidia-smi`/`vulkaninfo --summary` rather
  than hard-coding (build-time record was 580.196.07; host audit 2026-12-18
  reported 580.196.11). Vulkan runtime/ICDs present; Mesa llvmpipe is available
  for software Xvfb rendering but is not the current DXVK path.
- Source: `https://dl.winehq.org/wine/source/11.x/wine-11.22.tar.xz`
  - SHA-256: `f172e9c1be73e862057deae1f0e03ce95919986c5df8a18e1c0829c34863c9ee`
- User-local install: `~/wine-11.22-vulkan`
- Extracted build dependencies: `~/wine-deps`
- Source/build tree: `~/src/wine-11.22{,-build}`
- Repeatable script: `tools/bootstrap_wine_runtime.sh` (run as the normal user;
  no root, no system Wine changes, no game data).

### Dependency packages (Rocky 9 / EPEL, extracted without root)

The host already had GCC 11.5, make, flex/bison, pkg-config, X11/OpenGL/font
development files, freetype/fontconfig, GnuTLS and X11 extension headers except
the items below. Required additions were downloaded with `dnf download` and
extracted with `rpm2cpio | cpio -idmu` into `~/wine-deps`:

- `vulkan-headers` (noarch, 1.4.341), `vulkan-loader-devel` (x86_64) — enables
  Vulkan configure detection; `libvulkan.so.1` is the host runtime.
- `mingw32-gcc-c++`, `mingw64-gcc-c++` and their `gcc`, `crt`, `headers`,
  `libgcc`, `winpthreads`, `binutils` dependencies — builds both PE architectures
  plus C++ Wine modules.
- `alsa-lib-devel`, `pulseaudio-libs-devel` — ALSA and PulseAudio sound drivers.
- `libXcomposite-devel`, `libXxf86vm-devel` — Xcomposite/XFree86 Vidmode support.

The script creates local soname symlinks in `~/wine-deps/usr/lib64` to the host
runtime libraries and rewrites the extracted `.pc` files to point at the local
prefix. `CPPFLAGS=-I$DEPS/usr/include`, `LDFLAGS=-L$DEPS/usr/lib64` and
`PKG_CONFIG_PATH=$DEPS/usr/lib64/pkgconfig` are set for configure and build.

## Configure and build

```sh
export PATH="$HOME/wine-deps/usr/bin:$PATH"
export PKG_CONFIG_PATH="$HOME/wine-deps/usr/lib64/pkgconfig"
export CPPFLAGS="-I$HOME/wine-deps/usr/include"
export LDFLAGS="-L$HOME/wine-deps/usr/lib64"
mkdir -p "$HOME/src/wine-11.22-build" && cd "$HOME/src/wine-11.22-build"
../wine-11.22/configure --prefix="$HOME/wine-11.22-vulkan" --enable-archs=i386,x86_64 \
  --without-gstreamer --without-dbus --without-cups --without-udev --without-usb \
  --without-opencl --without-pcap --without-pcsclite --without-sane --without-capi \
  --without-oss --without-coreaudio --without-wayland --without-sdl --without-gssapi \
  --without-krb5 --without-netapi --without-hwloc --without-va --without-gphoto
ulimit -u 400
nice -n 10 ionice -c 3 make -j6
make install
```

Verified configure summary / generated `include/config.h`:

- `SONAME_LIBVULKAN "libvulkan.so.1"` (Vulkan enabled; no "built without Vulkan
  support" message).
- OpenGL (`libGL.so.1`), X11, XRandR, XFixes, XRender, XInput, Xcursor, Xext,
  Xcomposite, Xxf86vm, freetype, fontconfig detected.
- ALSA and PulseAudio configured; `dlls/winealsa.drv/winealsa.so` links
  `libasound`.
- `i386-windows` and `x86_64-windows` PE modules built with modern WoW64; no
  host 32-bit Linux userspace is required.
- Optional components intentionally not built: GStreamer, DBus, CUPS, udev,
  libusb, OpenCL, PCAP, SANE, CAPI, OSS, CoreAudio, Wayland, SDL, GSSAPI/Kerberos,
  netapi, hwloc, VA-API, gphoto, FFmpeg, v4l2. None is needed for basic GTR2
  client/rendering validation; document any feature that later requires one
  rather than assuming it is absent from Wine generally.

Build provenance is written to
`$HOME/wine-11.22-vulkan/share/gtr2-wine-build-manifest.json` with
`wine_version`, `source_sha256`, `configure_archs: i386,x86_64`,
`configure_flags`, `vulkan_configured` (non-empty evidence string; boolean
`true` from older manifests is also accepted by `tools/gtr2_wine_env.py`,
while `false`/missing/empty fails), `vulkan_unix_lib`/`vulkan_unix_needed`,
`build_jobs`, and `built_at`.

## Capability probes

The layered probe runner is independent of GTR2 so a failure is attributed to a
runtime layer before testing game content:

```sh
python3 wine_runtime_probe.py \
  --wine-bin "$HOME/wine-11.22-vulkan/bin/wine" \
  --overlay-dir "${TMPDIR:-/tmp}/opencode/gtr2_runtime_overlay" \
  --json "$HOME/standalone_wine_probe.json"
```

Stages: `loader`, `version`, `prefix`, `arch` (32/64), `gdi` (GDI + window +
painted DIB), `x11` (private Xvfb window discovery + screenshot color proof),
`vk` (Vulkan instance + physical device + logical device creation), `d3d9`
(D3D9 device + clear/present), `d3dx9` (native or builtin d3dx9 load/symbols),
`dsound` (DirectSound8 + buffer/play with null ALSA sink), `dinput` (DirectInput8
keyboard device), `shm` (named shared-memory cross-process exchange), `debug`
(CreateProcess debug events + ReadProcessMemory). Run `--stages` to stop at or
select a subset; default stops on the first failing layer.

Optional GTR2 stages are explicitly requested with an isolated sandbox:
`--gtr2-sandbox DIR --stages ...,gtr2config,gtr2client` check
`GTR2Config.exe` and stock `GTR2.exe` window/screenshot execution (stages
13–14); session entry and driving remain bounded acceptance steps using the
existing `gtr2_x11_nav.py` / `gtr2_drive_linux.py` scripts with stock control
and telemetry evidence (stages 15–16).

The runner uses a fresh private prefix under
`${TMPDIR:-/tmp}/opencode/wine-probe-*` (or `--prefix`), lowers the process cap
to 400 with nice/ionice, disables the auto-debugger in that prefix, and uses a
private Xvfb display. No game binaries are copied into the repository.

## Runtime invocation and evidence

The standalone runtime is a normal user-local Wine prefix; the known-broken
UMU-Proton configuration is not required. The exact current launch environment,
prefix safety registry, full-copy sandbox/overlay construction and DLL hashes
are in **`docs/gtr2-wine-runtime-quickstart.md`**; the minimal smoke check
below only confirms a prefix:

```sh
export WINE_BIN="$HOME/wine-11.22-vulkan/bin/wine"
export WINEPREFIX="${TMPDIR:-/tmp}/opencode/gtr2_standalone_prefix"
export WINEDLLOVERRIDES="mscoree,mshtml="
DISPLAY=:79 "$WINE_BIN" cmd /c ver
```

For DXVK, use a **full-copy** isolated game sandbox with game-dir pinned native
`d3d9.dll` (DXVK v3.2 x86) and the working game overrides
`d3d9=n;d3dx9_31=n;d3dx9_41=n;d3dx9_42=n;d3dx9_43=n;mfc42=n,b;mscoree=b;mshtml=d`.
`wine_runtime_probe.py --overlay-dir` copies only `d3dx9_43.dll`/`d3dx9_42.dll`
into its probe work dir and `--dxvk-dll` copies `d3d9.dll`; the probe does **not**
provision prefix native DLLs, sandbox overlay, or `Config.ini`. Its DXVK probe
may use `d3d9=n,b` (native-first with fallback) while the production game script
uses `d3d9=n` (native-only). Keep rendering evidence under
`${TMPDIR:-/tmp}/opencode` (owner-only `0700`, disposable `/tmp`) and archive
small reports/logs under `../gtr2-project-archive/` after syncing the manifest.

## Verified results (2026-12-16)

All 15 layered stages passed on a fresh prefix (`standalone_wine_11_22_probe_20261216.json`,
22 KB, archived under `../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/`):

- **Loader/version/prefix:** `wine-11.22`, no missing loader libs, fresh prefix ->
  `Microsoft Windows 10.0.19045`; auto-debugger no-op and ALSA null sink configured.
- **32/64-bit PE:** both `arch=32` and `arch=64` pass under modern WoW64.
- **GDI/X11:** both architectures paint a DIB window (`gdi_ok=1`); private Xvfb
  window discovery and screenshot capture pass (3 colors).
- **Vulkan:** 32-bit and 64-bit `vkCreateInstance` + `vkEnumeratePhysicalDevices` +
  `vkCreateDevice` pass; 2 physical devices, `NVIDIA GeForce GTX 1060`, Vulkan 1.4,
  5 queue families, `vk_device_result=0`.
- **D3D9:** built-in WineD3D device+clear+present passes on both arches; native DXVK
  `d3d9.dll` probe also passes (`d3d9_ok=1`, `d3d9_present_hr=0x00000000`, DXVK log
  14 KB; separate `standalone_wine_dxvk_probe_20261216.json`).
- **D3DX9:** `d3dx9_43.dll` loads with expected symbols on both arches.
- **DirectSound8:** device + cooperative level + buffer + play succeeds on both arches
  with the ALSA null sink.
- **DirectInput8:** device creation/format/cooperative level succeeds on both arches.
- **Shared memory:** parent/child named mapping exchange passes on both arches.
- **Debug API:** `CreateProcess(DEBUG_ONLY_THIS_PROCESS)` + `WaitForDebugEvent` +
  `ReadProcessMemory` + debug-string events pass on both arches.
- **GTR2Config.exe:** dialog `"GTR2 Configuration"` rendered and screenshotted
  (4,083 colors) under DXVK/native overrides.
- **GTR2.exe:** full stock main menu rendered/screenshotted (51,540 colors) with
  DXVK/Vulkan and `GTR2` 1024x768 window alive.
- **Manual stock control session:** `GTR2.exe` + stock Ferrari 360 Modena +
  Anderstorp (`FREE PRACTICE -> CONTINUE -> confirm tick -> monitor -> DRIVE`)
  reached `Game::Restart`/`VehGraphics::Init`/`PlayerFile::Restart`, rendered the
  session monitor (cockpit/garage preview) and cockpit with DXVK/Vulkan, and
  exposed the 40,960-byte telemetry map (`Ferrari 360 Modena`, gear 0). Stock
  screenshots, trace, and DXVK log are in the archive `standalone-wine-20261216/`
  evidence directory.

## Current limitations (updated 2026-12-18)

- **Stage 16 verified 2026-12-16 (stock control):** automated 25 s
  `gtr2_drive_linux.py` run shifted 0->1, steered to -0.98, moved 113.87 m along
  the pit lane at up to 7.73 m/s (box->merge->pit phases, valid telemetry).
  Fixes: PLR DIK scan codes converted to X keycodes (`DIK+8`; G 34->42, Q 16->24),
  focus the top-level GTR2 window for keyboard/DirectInput, and enable
  `Mouse Steering/Throttle/Brakes=1` in the scratch PLR with keyboard shift
  bindings. Evidence: `stock_stage16_drive_success_20261216.{out,csv,png}`.
- **Later 2026-12-18 runtime state (separate acceptance budgets, not spent by
  this docs WU):** standalone Wine 11.22 + DXVK stock E1 full-lap PASS
  (`playability-e1-stock-full-lap-20261218`), E4 converted Race07 BMW on stock
  Anderstorp PASS (1/<=2), E5 Velopark converted track attempt 4/4 FAIL, FT-R2
  Formula Truck attempt 2/<=2 FAIL with post-load crash blocker (2026-12-18 paused/open).
  Converted playability is not generally proven; Wine runtime is not native
  Windows validation. GTR2Config probe verified dialog rendering only, not
  interactive save/cancel/clean-exit behavior.
- Manual stock-session PLR in the scratch sandbox had Track/AI patched to
  Anderstorp while its stale `Track Description` label still printed `3Barcelona`;
  the loaded HAT was `UserData/Log/HAT/3ANDERSTORP.hat`. This is a scratch PLR
  cosmetic mismatch, not a runtime failure.
- `/tmp/opencode` and runtime assets are `0700` owner-only; another Unix UID
  must provision its own private prefix/sandbox/overlay, and `/tmp` is subject
  to systemd-tmpfiles cleanup (keep durable backups outside `/tmp`).
- The build omits optional media/network backends listed above; add only the
  dependency required by a concrete failing feature.
- Native Windows acceptance/certification remains a separate reference status
  (see `docs/windows-dependency-classification.md`); Wine-runtime success is not
  relabelled as native-Windows validation.
