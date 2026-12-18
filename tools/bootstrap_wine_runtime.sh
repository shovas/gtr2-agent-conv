#!/usr/bin/env bash
# Reproducible user-local Wine 11.22 WoW64 + Vulkan build for Rocky Linux 9.
# Does not modify system Wine, does not use root, and never imports game data.
#
# Usage:
#   tools/bootstrap_wine_runtime.sh
# Overrides:
#   WINE_VERSION=11.22 WINE_PREFIX_DIR=$HOME/wine-11.22-vulkan
#   WINE_DEPS_DIR=$HOME/wine-deps WINE_SRC_DIR=$HOME/src/wine-runtime
#   WINE_BUILD_JOBS=6 WINE_SKIP_DEPS=1
set -euo pipefail

WINE_VERSION="${WINE_VERSION:-11.22}"
WINE_SHA256="${WINE_SHA256:-f172e9c1be73e862057deae1f0e03ce95919986c5df8a18e1c0829c34863c9ee}"
PREFIX="${WINE_PREFIX_DIR:-$HOME/wine-${WINE_VERSION}-vulkan}"
DEPS="${WINE_DEPS_DIR:-$HOME/wine-deps}"
SRC_ROOT="${WINE_SRC_DIR:-$HOME/src/wine-runtime}"
RPM_DIR="${WINE_RPM_DIR:-$HOME/wine-rpms}"
JOBS="${WINE_BUILD_JOBS:-6}"
if ! [[ "$JOBS" =~ ^[1-8]$ ]]; then
    echo "WINE_BUILD_JOBS must be 1..8 (got $JOBS)" >&2
    exit 2
fi

for tool in curl tar xz make gcc g++ flex bison pkg-config rpm2cpio cpio; do
    command -v "$tool" >/dev/null || { echo "missing build tool: $tool" >&2; exit 2; }
done

# Bounded build priority/process count; only lower the process limit.
ulimit -u 400 2>/dev/null || true
NICE=(nice -n 10)
command -v ionice >/dev/null && NICE+=(ionice -c 3)
CONFIGURE_FLAGS=(
    --enable-archs=i386,x86_64
    --without-gstreamer --without-dbus --without-cups --without-udev --without-usb
    --without-opencl --without-pcap --without-pcsclite --without-sane --without-capi
    --without-oss --without-coreaudio --without-wayland --without-sdl --without-gssapi
    --without-krb5 --without-netapi --without-hwloc --without-va --without-gphoto
)

# Preflight disk space on the target filesystem (~4-6 GB temporary/build use).
if [[ "${WINE_SKIP_DEPS:-0}" != "1" ]]; then
    avail_kb=$(df -Pk "$HOME" | awk 'NR==2 {print $4}')
    if (( avail_kb < 6291456 )); then
        echo "less than 6 GiB free on $HOME (${avail_kb} KiB); aborting" >&2
        exit 2
    fi
fi

if [[ "${WINE_SKIP_DEPS:-0}" != "1" ]]; then
    if ! command -v dnf >/dev/null; then
        echo "dnf is required unless WINE_SKIP_DEPS=1 (deps must already be in $DEPS)" >&2
        exit 2
    fi
    mkdir -p "$RPM_DIR" "$DEPS"
    download_rpm() {
        local pkg="$1"
        if [[ "$pkg" == "vulkan-headers" ]]; then
            timeout 300 dnf download --resolve --destdir="$RPM_DIR" "$pkg"
        else
            timeout 300 dnf download --arch=x86_64 --resolve --destdir="$RPM_DIR" "$pkg"
        fi
    }
    for pkg in \
        vulkan-headers \
        vulkan-loader-devel \
        libXcomposite-devel \
        libXxf86vm-devel \
        alsa-lib-devel \
        pulseaudio-libs-devel \
        mingw32-gcc-c++ \
        mingw64-gcc-c++; do
        download_rpm "$pkg"
    done
    for rpm in "$RPM_DIR"/*.rpm; do
        rpm2cpio "$rpm" | (cd "$DEPS" && cpio -idmu --quiet)
    done
    # Runtime libraries are already on the host; expose their sonames in the
    # local devel prefix so -L$DEPS/usr/lib64 resolves without root.
    ln -sf /usr/lib64/libvulkan.so.1 "$DEPS/usr/lib64/libvulkan.so.1"
    ln -sf /usr/lib64/libasound.so.2.0.0 "$DEPS/usr/lib64/libasound.so.2.0.0"
    ln -sf /usr/lib64/libpulse.so.0 "$DEPS/usr/lib64/libpulse.so.0"
    ln -sf /usr/lib64/libXcomposite.so.1.0.0 "$DEPS/usr/lib64/libXcomposite.so.1.0.0"
    ln -sf /usr/lib64/libXxf86vm.so.1.0.0 "$DEPS/usr/lib64/libXxf86vm.so.1.0.0"
    # Make pkg-config files point at the extracted prefix, not host /usr.
    for pc in "$DEPS/usr/lib64/pkgconfig"/*.pc; do
        sed -i "s|/usr/lib64|$DEPS/usr/lib64|g; s|/usr/include|$DEPS/usr/include|g; s|^prefix=/usr\$|prefix=$DEPS/usr|; s|^exec_prefix=/usr\$|exec_prefix=$DEPS/usr|" "$pc"
    done
fi

mkdir -p "$SRC_ROOT"
TARBALL="$SRC_ROOT/wine-${WINE_VERSION}.tar.xz"
if [[ ! -f "$TARBALL" ]]; then
    curl -fL --retry 2 -o "$TARBALL" "https://dl.winehq.org/wine/source/${WINE_VERSION%.*}.x/wine-${WINE_VERSION}.tar.xz" \
        || curl -fL --retry 2 -o "$TARBALL" "https://dl.winehq.org/wine/source/${WINE_VERSION%.*}.0/wine-${WINE_VERSION}.tar.xz"
fi
echo "${WINE_SHA256}  ${TARBALL}" | sha256sum -c -
rm -rf "$SRC_ROOT/wine-${WINE_VERSION}" "$SRC_ROOT/wine-${WINE_VERSION}-build"
tar -xf "$TARBALL" -C "$SRC_ROOT"
mkdir -p "$SRC_ROOT/wine-${WINE_VERSION}-build"
cd "$SRC_ROOT/wine-${WINE_VERSION}-build"

export PATH="$DEPS/usr/bin:$PATH"
export PKG_CONFIG_PATH="$DEPS/usr/lib64/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
export CPPFLAGS="-I$DEPS/usr/include${CPPFLAGS:+ $CPPFLAGS}"
export LDFLAGS="-L$DEPS/usr/lib64${LDFLAGS:+ $LDFLAGS}"

"${NICE[@]}" "../wine-${WINE_VERSION}/configure" \
    --prefix="$PREFIX" "${CONFIGURE_FLAGS[@]}" \
    2>&1 | tee "$SRC_ROOT/wine-configure.log"

if ! grep -q '^#define SONAME_LIBVULKAN' include/config.h; then
    echo "ERROR: Vulkan was not detected by configure; see $SRC_ROOT/wine-configure.log" >&2
    exit 3
fi
if grep -q 'Vulkan won.t be supported' "$SRC_ROOT/wine-configure.log"; then
    echo "ERROR: configure reports Vulkan unsupported" >&2
    exit 3
fi

(ulimit -u 400 2>/dev/null || true; "${NICE[@]}" make -j"$JOBS") \
    2>&1 | tee "$SRC_ROOT/wine-build.log"
"${NICE[@]}" make install 2>&1 | tee "$SRC_ROOT/wine-install.log"

# Record exact build provenance in a small text/JSON manifest (no binaries).
BUILD_ID=$(strings "$PREFIX/lib/wine/x86_64-unix/winevulkan.so" | grep -m1 'libvulkan' || true)
cat > "$PREFIX/share/gtr2-wine-build-manifest.json" <<EOF
{
  "wine_version": "$WINE_VERSION",
  "source_tarball": "$TARBALL",
  "source_sha256": "$WINE_SHA256",
  "prefix": "$PREFIX",
  "deps_dir": "$DEPS",
  "configure_archs": "i386,x86_64",
  "configure_flags": "--prefix=$PREFIX ${CONFIGURE_FLAGS[*]}",
  "vulkan_configured": "SONAME_LIBVULKAN defined in include/config.h; configure did not report Vulkan unsupported",
  "vulkan_unix_lib": "$PREFIX/lib/wine/x86_64-unix/winevulkan.so",
  "vulkan_unix_needed": "$BUILD_ID",
  "build_jobs": $JOBS,
  "built_at": "$(date -Iseconds)"
}
EOF

"$PREFIX/bin/wine" --version
ldd "$PREFIX/bin/wine" | grep 'not found' && { echo "missing wine loader libs" >&2; exit 4; } || true
ldd "$PREFIX/bin/wineserver" | grep 'not found' && { echo "missing wineserver libs" >&2; exit 4; } || true
echo "Installed standalone Wine to $PREFIX"
echo "Capability probe: python3 wine_runtime_probe.py --wine-bin $PREFIX/bin/wine --json report.json"
