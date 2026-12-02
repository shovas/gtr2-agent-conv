"""Locate the read-only reference corpora used by corpus-backed tests.

Historically the corpora were siblings of ``project/`` (``../GTR2Steam``,
``../rfactortools``, ...). Some hosts gather the same read-only trees under
``../isimotor/`` instead. Tests use ``CORPUS_ROOT`` so either layout works
without copying game data or editing individual test modules.

When no corpus is present the legacy parent is returned, so per-test skip
guards continue to behave as before.
"""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
_PARENT = PROJECT_ROOT.parent


def _find_corpus_root():
    if (_PARENT / "GTR2Steam").is_dir():
        return _PARENT
    nested = _PARENT / "isimotor"
    if (nested / "GTR2Steam").is_dir():
        return nested
    return _PARENT


CORPUS_ROOT = _find_corpus_root()
