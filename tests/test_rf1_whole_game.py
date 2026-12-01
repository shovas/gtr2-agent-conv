"""Whole-game rFactor -> GTR2 driver (normal tier)."""
import contextlib
import io
import json
import sys
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import rf1_whole_game as driver  # noqa: E402


class Rf1WholeGameTest(unittest.TestCase):
    def test_discovery_and_stamp(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR", "/tmp")) as td:
            root = Path(td) / "Locations"
            first = root / "One" / "Variant"
            first.mkdir(parents=True)
            (first / "a.SCN").write_bytes(b"x")
            (root / "Empty").mkdir(parents=True)
            found = driver.discover(root)
            self.assertEqual([p.name for p in found], ["One"])
            stamp_a = driver._source_stamp(first)
            (first / "b.txt").write_bytes(b"y")
            self.assertNotEqual(driver._source_stamp(first), stamp_a)

    def test_shared_archives_include_sibling_folders(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR", "/tmp")) as td:
            root = Path(td) / "Locations"
            root.mkdir(parents=True)
            (root / "commonmaps.mas").write_bytes(b"x")
            sibling = root / "ReizaCommon"
            sibling.mkdir()
            (sibling / "AdPackStockcar.MAS").write_bytes(b"y")
            track = root / "Track"
            track.mkdir()
            (track / "a.SCN").write_bytes(b"z")
            found = {p.name.lower() for p in driver._shared_archives(root)}
            self.assertEqual(found, {"commonmaps.mas", "adpackstockcar.mas"})

    def test_pipeline_fingerprint_is_stable(self):
        first, modules = driver._pipeline_fingerprint()
        self.assertEqual(first, driver._pipeline_fingerprint()[0])
        self.assertIn("rf1_whole_game", modules)
        self.assertIn("text_convert", modules)

    def test_real_corpus_two_locations_with_resume(self):
        source = ROOT.parent / "RF1Vanilla" / "GameData"
        if not (Path(source) / "Locations" / "Joesville").is_dir():
            self.skipTest("RF1Vanilla corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR", "/tmp")) as td:
            target = Path(td) / "out"
            first = io.StringIO()
            with contextlib.redirect_stdout(first):
                code = driver.main([str(source), str(target), "--only",
                                    "Joesville", "--only", "Barcelona"])
            self.assertEqual(code, 0, first.getvalue())
            summary = json.loads(first.getvalue())
            self.assertEqual((summary["items"], summary["converted"],
                              summary["invalid"], summary["errors"]),
                             (2, 2, 0, 0))
            report = json.loads((target / driver._REPORT).read_text())
            self.assertTrue(all(e["validation"]["ok"] for e in report["results"]))

            second = io.StringIO()
            with contextlib.redirect_stdout(second):
                code = driver.main([str(source), str(target), "--only",
                                    "Joesville", "--only", "Barcelona"])
            self.assertEqual(code, 0)
            resumed = json.loads(second.getvalue())
            self.assertEqual((resumed["converted"], resumed["skipped"]), (0, 2))


if __name__ == "__main__":
    unittest.main()
