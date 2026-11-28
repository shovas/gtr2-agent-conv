"""Tests for the content-addressed corpus asset index."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import corpus_assets  # noqa: E402


class AssetIndexTest(unittest.TestCase):
    def test_resolution_confidence_levels(self):
        with tempfile.TemporaryDirectory(dir="/tmp/opencode") as td:
            root = Path(td) / "corpus"
            (root / "a").mkdir(parents=True)
            (root / "b").mkdir()
            (root / "local").mkdir()
            (root / "search").mkdir()
            (root / "a" / "UNIQUE.dds").write_bytes(b"unique payload")
            (root / "a" / "AMBIG.dds").write_bytes(b"one")
            (root / "b" / "AMBIG.dds").write_bytes(b"two")
            (root / "search" / "FOUND.dds").write_bytes(b"search hit")
            (root / "local" / "FOUND.dds").write_bytes(b"local hit")

            index = corpus_assets.AssetIndex([root], suffixes=(".dds",))
            self.assertEqual(index.resolve("UNIQUE.dds").status, "unique")
            self.assertEqual(index.resolve("AMBIG.dds").status, "ambiguous")
            self.assertEqual(index.resolve("ABSENT.dds").status, "missing")
            local = index.resolve("FOUND.dds", local_dir=root / "local")
            self.assertEqual(local.status, "local")
            self.assertEqual(local.data, b"local hit")
            searched = index.resolve("FOUND.dds",
                                     search_dirs=(root / "search",))
            self.assertEqual(searched.status, "search")
            self.assertEqual(searched.data, b"search hit")

    def test_archive_member_resolution(self):
        import mas_tool
        with tempfile.TemporaryDirectory(dir="/tmp/opencode") as td:
            root = Path(td) / "corpus"
            root.mkdir()
            entry = mas_tool.Entry(name="SHARED.dds", offset=0, size=4,
                                   zsize=0, data=b"DDS data")
            mas_tool.write_archive(root / "stock.gtr", [entry], mas_type=0)
            index = corpus_assets.AssetIndex([root], archives=True,
                                             suffixes=(".dds",))
            result = index.resolve_archived("shared.dds")
            self.assertEqual(result.status, "unique")
            self.assertEqual(result.detail, "archive member SHARED.dds")
            self.assertEqual(result.data, b"DDS data")
            self.assertEqual(index.resolve_archived("absent.dds").status,
                             "missing")

    def test_hash_cache_survives_reindex(self):
        with tempfile.TemporaryDirectory(dir="/tmp/opencode") as td:
            root = Path(td) / "corpus"
            root.mkdir()
            (root / "A.dds").write_bytes(b"payload")
            cache = Path(td) / "cache.json"
            first = corpus_assets.AssetIndex([root], cache=cache,
                                             suffixes=(".dds",))
            digest = first.digest(root / "A.dds")
            self.assertEqual(len(digest), 64)
            self.assertEqual(first.save_cache(), 1)
            second = corpus_assets.AssetIndex([root], cache=cache,
                                              suffixes=(".dds",))
            self.assertEqual(second.digest(root / "A.dds"), digest)
            self.assertEqual(second.resolve("A.dds").status, "unique")


if __name__ == "__main__":
    unittest.main()
