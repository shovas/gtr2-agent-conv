#!/usr/bin/env python3
"""Read/extract missing vehicle config payloads from corpus RAR archives.

Some legacy ISI installs (F1C, NASCAR Thunder 2004) keep the loose asset tree
but ship the missing ``.veh/.hdv/.gen/.ini/.sfx/.tbc`` configs and track
metadata inside a RAR4 archive that was misnamed ``main.dmp``.  This helper
recognises such archives, extracts a selected subtree to disposable scratch
with the system ``unar`` executable, and builds per-model in-memory overlays
for :class:`source_vfs.SourceVFS` without copying game data into the repo.
"""
from __future__ import annotations

import hashlib
import shutil
import subprocess
from pathlib import Path

RAR4_MAGIC = b"Rar!\x1a\x07\x00"
RAR5_MAGIC = b"Rar!\x1a\x07\x01\x00"


def is_rar_archive(path: str | Path) -> bool:
    """Return True when *path* is a readable RAR archive magic header."""
    p = Path(path)
    try:
        with p.open("rb") as fh:
            head = fh.read(8)
    except OSError:
        return False
    return head.startswith(RAR4_MAGIC) or head.startswith(RAR5_MAGIC)


def find_config_archive(source_root: str | Path) -> Path | None:
    """Locate a nearby ``main.dmp``/``*.rar`` archive with a RAR header."""
    import os
    root = Path(os.path.abspath(str(source_root)))
    for parent in [root, *root.parents]:
        if not parent.is_dir():
            continue
        candidates = [parent / "main.dmp"]
        candidates.extend(sorted(parent.glob("*.rar")))
        for candidate in candidates:
            if candidate.is_file() and is_rar_archive(candidate):
                return candidate
    return None


def relative_prefix_for_root(archive: str | Path,
                             source_root: str | Path) -> str:
    """Return *source_root* relative to the archive's containing directory."""
    archive_dir = Path(archive).resolve().parent
    root = Path(source_root).resolve()
    try:
        rel = root.relative_to(archive_dir)
    except ValueError as exc:
        raise ValueError(
            f"source root {root} is not below archive directory {archive_dir}"
        ) from exc
    if not rel.parts:
        raise ValueError("source root cannot be the archive directory itself")
    return rel.as_posix()


def _unar_executable() -> str:
    exe = shutil.which("unar")
    if not exe:
        raise RuntimeError(
            "the 'unar' executable is required to extract RAR config archives "
            "(install unar/lsar or pass an already-extracted source tree)")
    return exe


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def extract_subtree(archive: str | Path, rel_prefix: str,
                    dest_root: str | Path, *, timeout: int = 300) -> dict:
    """Extract ``rel_prefix/*`` from a RAR archive into *dest_root*.

    ``unar -D`` writes members directly below *dest_root* without an extra
    archive-basename directory.  The caller owns/cleans *dest_root*.
    """
    archive = Path(archive)
    prefix = rel_prefix.replace("\\", "/").strip("/")
    if not prefix:
        raise ValueError("rel_prefix must name a non-empty subtree")
    dest = Path(dest_root)
    dest.mkdir(parents=True, exist_ok=True)
    pattern = prefix + "/*"
    cmd = [_unar_executable(), "-D", "-nr", "-f", "-o", str(dest),
           str(archive), pattern]
    result = subprocess.run(cmd, capture_output=True, text=True,
                            timeout=timeout)
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "").strip()[-400:]
        raise RuntimeError(
            f"unar failed for {archive} pattern {pattern!r}: {detail}")
    extracted = dest / prefix
    if not extracted.is_dir():
        raise RuntimeError(
            f"unar did not extract subtree {prefix!r} from {archive}")
    files = [p for p in extracted.rglob("*") if p.is_file()]
    if not files:
        raise RuntimeError(
            f"unar extracted no files for subtree {prefix!r} from {archive}")
    return {
        "archive": str(archive),
        "archive_sha256": sha256_file(archive),
        "rel_prefix": prefix,
        "pattern": pattern,
        "extracted_family_root": str(extracted),
        "files": len(files),
        "bytes": sum(p.stat().st_size for p in files),
    }


def build_model_overlay(extracted_family_root: str | Path,
                        model_key: str | Path) -> dict[str, bytes]:
    """Build a SourceVFS overlay mapping for one model below an extracted root.

    Includes all files in the model subtree plus direct shared config files
    from ancestor directories up to the extracted family root, mapped to the
    model-root basename when no local file already provides that name.
    """
    family_root = Path(extracted_family_root).resolve()
    model_dir = family_root / Path(model_key)
    if not model_dir.is_dir():
        return {}
    overlay: dict[str, bytes] = {}
    seen_lower: set[str] = set()
    for path in sorted(model_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(model_dir).as_posix()
        overlay[rel] = path.read_bytes()
        seen_lower.add(rel.lower())
    cur = model_dir.parent
    while True:
        try:
            entries = sorted(cur.iterdir()) if cur.is_dir() else []
        except OSError:
            entries = []
        for path in entries:
            if not path.is_file():
                continue
            key = path.name
            if key.lower() in seen_lower:
                continue
            overlay[key] = path.read_bytes()
            seen_lower.add(key.lower())
        if cur == family_root or cur.parent == cur:
            break
        try:
            cur.relative_to(family_root)
        except ValueError:
            break
        cur = cur.parent
    return overlay
