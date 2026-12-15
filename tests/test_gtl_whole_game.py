"""Whole-game GT Legends -> GTR2 driver (normal tier)."""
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
from corpus_paths import CORPUS_ROOT  # noqa: E402

import gtl_whole_game as driver  # noqa: E402


class GtlWholeGameTest(unittest.TestCase):
    def test_discovery_excludes_shared(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Locations"
            (root / "Track").mkdir(parents=True)
            (root / "Track" / "a.trk").write_bytes(b"x")
            (root / "shared").mkdir()
            (root / "shared" / "b.trk").write_bytes(b"y")
            self.assertEqual([p.name for p in driver.discover(root)], ["Track"])

    def test_fingerprint_tracks_modules(self):
        version, modules = driver._fingerprint()
        self.assertNotEqual(version, "e3b0c44298fc1c14" + "0" * 48)
        self.assertIn("gtl_to_gtr2", modules)
        self.assertIn("gtl_whole_game", modules)

    def test_real_corpus_two_tracks_with_resume(self):
        source = CORPUS_ROOT / "GTLSteam" / "GameData"
        if not (Path(source) / "Locations" / "Anderstorp").is_dir():
            self.skipTest("GTLSteam corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            target = Path(td) / "out"
            first = io.StringIO()
            with contextlib.redirect_stdout(first):
                code = driver.main([str(source), str(target), "--only",
                                    "Anderstorp", "--only", "Imola"])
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
                                    "Anderstorp", "--only", "Imola"])
            self.assertEqual(code, 0)
            resumed = json.loads(second.getvalue())
            self.assertEqual((resumed["converted"], resumed["skipped"]), (0, 2))

    def test_cli_bad_target_returns_clear_error(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, str(ROOT / "gtl_whole_game.py"),
             "/no/such/src", "/no/such/dst"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("gtl_whole_game:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_corrupt_manifest_returns_clear_error(self):
        import subprocess
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "src" / "Locations"
            src.mkdir(parents=True)
            out = Path(td) / "out"
            out.mkdir()
            (out / driver._MANIFEST).write_text("not json", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "gtl_whole_game.py"), str(src.parent), str(out)],
                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("gtl_whole_game:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
