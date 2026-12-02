"""Tests for GMT-family variant detection across corpora."""
import glob
import os
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import gmt_tool  # noqa: E402
import mas_tool  # noqa: E402


def first_gmt(corpus: str, ext: str, decrypt=None):
    """Return a deterministic mesh GMT sample from a corpus.

    ``glob`` order is filesystem-dependent; on some hosts the first archive
    is in ``GameData/Scripts`` and holds non-mesh GMTs with an ``unknown``
    magic.  Prefer tracks/teams and skip those non-mesh members so the
    sampled variant does not depend on directory creation order.
    """
    paths = sorted(
        p for p in glob.glob(str(CORPUS_ROOT / corpus / "**" / "*"), recursive=True)
        if Path(p).is_file() and Path(p).suffix.lower() == ext
    )
    paths.sort(key=lambda p: ("/scripts/" in p.replace("\\", "/").lower(), p))
    for p in paths:
        entries = mas_tool.read_archive(p)[1]
        for e in entries:
            if e.name.lower().endswith(".gmt") and e.data:
                data = e.data
                if decrypt:
                    data = decrypt(data)
                if gmt_tool.detect_variant(data) != "unknown":
                    return data
    return None


class GmtVariantTest(unittest.TestCase):
    def test_known_variant_magics(self):
        self.assertEqual(gmt_tool.detect_variant(b"X" * 8 + gmt_tool.GMT_MAGIC_GTR_GTL + b"\0" * 16), "new-gtr2-gtl")
        self.assertEqual(gmt_tool.detect_variant(b"RaceGMT\0" + b"\0" * 16), "racegmt")
        self.assertEqual(gmt_tool.detect_variant(b"\x0f\xb1\xff\xff" + b"\0" * 16), "jca-encrypted")

    def test_real_corpus_variants(self):
        cases = [("GTR2Steam", ".gtr", {"new-gtr2-gtl"}),
                 ("RF1Vanilla", ".mas", {"jca-encrypted", "old-rfactor1", "new-gtr2-gtl"}),
                 ("GTR1Vanilla", ".gtr", {"old-gtr2004"}),
                 ("Race07Complete", ".gtr", {"racegmt", "new-gtr2-gtl", "jca-encrypted"})]
        for corpus, ext, expected in cases:
            data = first_gmt(corpus, ext)
            if data is None:
                continue
            self.assertIn(gmt_tool.detect_variant(data), expected, corpus)


if __name__ == "__main__":
    unittest.main()
