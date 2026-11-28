"""Tests for the resumable whole-game conversion driver."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import race07_whole_game as driver  # noqa: E402

GAME_DATA = ROOT.parent / "Race07Complete" / "GameData"


class WholeGameTest(unittest.TestCase):
    def test_discovery_and_dry_run(self):
        if not GAME_DATA.is_dir():
            self.skipTest("Race07 corpus not present")
        items = driver.discover(GAME_DATA, ("track", "car"))
        self.assertGreaterEqual(len(items), 100)
        kinds = {item["kind"] for item in items}
        self.assertEqual(kinds, {"track", "car"})
        with tempfile.TemporaryDirectory(dir="/tmp/opencode") as td:
            summary = driver.convert_game(GAME_DATA, Path(td) / "out",
                                          dry_run=True, limit=3)
            self.assertEqual(summary["items"], 3)
            self.assertEqual(summary["converted"], 0)

    def test_incremental_car_conversion(self):
        if not GAME_DATA.is_dir():
            self.skipTest("Race07 corpus not present")
        with tempfile.TemporaryDirectory(dir="/tmp/opencode") as td:
            out = Path(td) / "out"
            summary = driver.convert_game(GAME_DATA, out, kinds=("car",), limit=1)
            self.assertEqual(summary["converted"], 1)
            self.assertEqual(summary["errors"], 0)
            manifest = json.loads((out / driver._MANIFEST).read_text())
            self.assertIn("car:Amazon", manifest)
            before = summary["duration_s"]
            repeat = driver.convert_game(GAME_DATA, out, kinds=("car",), limit=1)
            self.assertEqual(repeat["skipped"], summary["converted"])
            self.assertEqual(repeat["converted"], 0)
            self.assertLess(repeat["duration_s"], before)
            report = json.loads((out / driver._REPORT).read_text())
            self.assertIn("unresolved_refs", report["summary"])


if __name__ == "__main__":
    unittest.main()
