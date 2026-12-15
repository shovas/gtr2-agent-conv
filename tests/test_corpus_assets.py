"""Tests for the content-addressed corpus asset index."""
import sys
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import corpus_assets  # noqa: E402


class AssetIndexTest(unittest.TestCase):
    def test_resolution_confidence_levels(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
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
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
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

    def test_extension_insensitive_resolution(self):
        """SimBin matches `.tga` refs to `.dds` payloads by stem, never meshes."""
        import mas_tool
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "corpus"
            (root / "images").mkdir(parents=True)
            (root / "meshes").mkdir()
            (root / "images" / "FOO.dds").write_bytes(b"dds payload")
            (root / "meshes" / "FOO.gmt").write_bytes(b"mesh payload")
            index = corpus_assets.AssetIndex([root],
                                             suffixes=(".dds", ".gmt"))
            hit = index.resolve_stem("FOO.tga", suffixes=(".dds",))
            self.assertEqual(hit.status, "unique-stem")
            self.assertEqual(hit.data, b"dds payload")
            self.assertEqual(hit.path.name, "FOO.dds")
            self.assertEqual(index.resolve_stem("BAR.tga").status, "missing")

            entry_dds = mas_tool.Entry(name="BAR.dds", offset=0, size=4,
                                       zsize=0, data=b"bar dds")
            entry_gmt = mas_tool.Entry(name="BAR.gmt", offset=0, size=4,
                                       zsize=0, data=b"bar mesh")
            mas_tool.write_archive(root / "stock.gtr",
                                   [entry_dds, entry_gmt], mas_type=0)
            arch = corpus_assets.AssetIndex([root], archives=True,
                                            suffixes=(".dds", ".gmt"))
            found = arch.resolve_archived_stem("BAR.tga", suffixes=(".dds",))
            self.assertEqual(found.status, "unique-stem")
            self.assertEqual(found.data, b"bar dds")
            self.assertEqual(found.member, "BAR.dds")

            # Two distinct image payloads sharing a stem stay ambiguous.
            (root / "images" / "MULTI.dds").write_bytes(b"one")
            (root / "images" / "MULTI.tga").write_bytes(b"two")
            dup = corpus_assets.AssetIndex([root], suffixes=(".dds", ".tga"))
            self.assertEqual(dup.resolve_stem("MULTI.bmp").status, "ambiguous")

    def test_hash_cache_survives_reindex(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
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
