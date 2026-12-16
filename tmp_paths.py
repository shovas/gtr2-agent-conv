#!/usr/bin/env python3
"""Central scratch/TMPDIR path helpers.

Policy: docs/tmpdir-policy.md. Scratch root is the standard ``TMPDIR``
environment variable, falling back to ``/tmp`` only when unset/empty; prefer
``${TMPDIR:-/tmp}/opencode``. New output files use owner-only random names to
avoid predictable paths in a shared scratch root.
"""
from __future__ import annotations

import os
import tempfile
from pathlib import Path


def scratch_root() -> Path:
    """Return the effective scratch root (``TMPDIR`` or ``/tmp`` fallback)."""
    return Path(os.environ.get("TMPDIR") or "/tmp")


def opencode_dir() -> Path:
    """Return the preferred private scratch directory under the scratch root."""
    return scratch_root() / "opencode"


def unique_output_path(prefix: str = "gtr2_", suffix: str = "") -> Path:
    """Create an owner-only random file under ``<scratch>/opencode``.

    The file is created with ``tempfile.mkstemp`` (0600 permissions) and closed;
    callers may overwrite it. The parent directory is created if necessary.
    """
    base = opencode_dir()
    base.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, path = tempfile.mkstemp(prefix=prefix, suffix=suffix, dir=str(base))
    os.close(fd)
    return Path(path)
