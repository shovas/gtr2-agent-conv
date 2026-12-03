"""Tests for the same-track corpus diff harness."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import corpus_diff as cd  # noqa: E402


class CorpusDiffTest(unittest.TestCase):
    def test_anderstorp_gmt_ground_truth(self):
        base = CORPUS_ROOT
        a = base / "GTLSteam/GameData/Locations/Anderstorp"
        b = base / "GTR2Steam/GameData/Locations/Anderstorp"
        if not a.is_dir() or not b.is_dir():
            self.skipTest("Anderstorp corpora not present")
        report = cd.compare_trees(a, b, {".gmt"}, archives=True)
        gmt = report["stats"].get(".gmt")
        self.assertIsNotNone(gmt)
        self.assertEqual(gmt["common"], 507)
        self.assertEqual(gmt["identical"], 57)

    def test_other_extensions_reported(self):
        base = CORPUS_ROOT
        a = base / "GTLSteam/GameData/Locations/Anderstorp"
        b = base / "GTR2Steam/GameData/Locations/Anderstorp"
        if not a.is_dir() or not b.is_dir():
            self.skipTest("Anderstorp corpora not present")
        report = cd.compare_trees(a, b)
        self.assertGreater(len(report["stats"]), 1)
        self.assertIn(".trk", report["stats"])
        self.assertIn(".gdb", report["stats"])

    def test_cli_missing_dir_returns_clear_error(self):
        import subprocess, sys
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            [sys.executable, str(root / "corpus_diff.py"), "/no/such/a", "/no/such/b"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("not a directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
