"""Explicit optional native accelerator for :mod:`isi_crypt` block transforms.

The pure-Python implementation remains the default and oracle. This module
loads a small POSIX C implementation on first explicit use, compiling it in a
private temporary directory. No compiler or native library is required to use
the normal converter paths.
"""
from __future__ import annotations

import ctypes
import os
import shutil
import subprocess
import tempfile
import threading
from pathlib import Path


class NativeCipherUnavailable(RuntimeError):
    """The optional native cipher could not be built or loaded."""


_lock = threading.Lock()
_transform = None


def _load_transform():
    global _transform
    if _transform is not None:
        return _transform
    with _lock:
        if _transform is not None:
            return _transform
        if os.name != "posix":
            raise NativeCipherUnavailable("native ISI cipher currently requires POSIX")
        compiler = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
        if compiler is None:
            raise NativeCipherUnavailable("no C compiler found (tried cc, gcc, clang)")

        source = Path(__file__).with_name("isi_crypt_native.c")
        if not source.is_file():
            raise NativeCipherUnavailable(f"native cipher source missing: {source.name}")
        try:
            with tempfile.TemporaryDirectory(prefix="isi-crypt-native-") as build_dir:
                library = Path(build_dir) / "libisi_crypt_native.so"
                subprocess.run(
                    [compiler, "-O3", "-std=c99", "-Wall", "-Wextra", "-Werror",
                     "-shared", "-fPIC", str(source), "-o", str(library)],
                    check=True, capture_output=True, text=True, timeout=30,
                )
                loaded = ctypes.CDLL(str(library))
                function = loaded.isi_crypt_transform
                function.argtypes = [ctypes.POINTER(ctypes.c_uint8), ctypes.c_size_t,
                                     ctypes.c_int, ctypes.c_uint64, ctypes.c_int,
                                     ctypes.c_size_t]
                function.restype = ctypes.c_int
        except (OSError, subprocess.SubprocessError) as exc:
            detail = getattr(exc, "stderr", None) or str(exc)
            raise NativeCipherUnavailable(f"could not build/load native ISI cipher: {detail}") from exc

        # Keep the CDLL alive with the function object; on POSIX the loaded
        # mapping remains valid after the private temporary build dir is gone.
        _transform = (function, loaded)
        return _transform


def isi_crypt(enctype: int, data: bytes | bytearray, key: int,
              encrypt: bool = False, skip: int = 0) -> bytes:
    """Apply the native ISI block transform, matching ``isi_crypt.isi_crypt``.

    This is opt-in. It raises :class:`NativeCipherUnavailable` when native
    compilation/loading is unsupported; callers can then choose the Python
    oracle/fallback. ``skip`` must be within the input buffer.
    """
    if enctype not in (0, 1):
        raise ValueError(f"unsupported enctype {enctype}")
    if not isinstance(skip, int) or skip < 0:
        raise ValueError("skip must be a non-negative integer")
    if skip > len(data):
        raise ValueError("skip cannot exceed input length")
    if not isinstance(key, int) or not 0 <= key <= 0xFFFFFFFFFFFFFFFF:
        raise ValueError("key must be an unsigned 64-bit integer")
    raw = bytearray(data)
    if len(raw) == skip:
        return bytes(raw)
    function, _library = _load_transform()
    view = (ctypes.c_uint8 * len(raw)).from_buffer(raw)
    result = function(view, len(raw), enctype, key,
                      int(bool(encrypt)), skip)
    if result != 0:
        raise NativeCipherUnavailable(f"native ISI transform rejected input ({result})")
    return bytes(raw)


def decrypt_bytes(data: bytes, skip: int = 0,
                  force_enctype: int | None = None) -> bytes:
    """Decrypt an ISI 16-byte-header buffer with the native block transform.

    This mirrors :func:`isi_crypt.decrypt_bytes` but remains an explicit opt-in
    call. Unknown signatures and nested recognized headers follow the same
    rules as the Python implementation.
    """
    import isi_crypt as python_isi

    if len(data) < 16:
        return data
    sign, key = python_isi.crypt_info(data)
    if sign not in python_isi.GAMES and force_enctype is None:
        raise ValueError(f"unknown ISI signature 0x{sign:016x}")
    enctype = python_isi.GAMES[sign][1] if sign in python_isi.GAMES else force_enctype
    dec_key = python_isi.isi_key(enctype, key)
    decrypted = isi_crypt(enctype, data[16:], dec_key, skip=skip)
    nested_sign, _ = python_isi.crypt_info(decrypted)
    if nested_sign in python_isi.GAMES:
        return decrypt_bytes(decrypted, skip, force_enctype)
    return decrypted
