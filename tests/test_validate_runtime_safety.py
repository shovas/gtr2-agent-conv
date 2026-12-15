"""Quick checks for the corpus-backed runtime-safety validator."""
import sys
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import validate_runtime_safety as vrs  # noqa: E402


class RuntimeSafetyTest(unittest.TestCase):
    def test_detects_corpus_backed_errors(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            loc = root / "Locations" / ("A" * 33)
            loc.mkdir(parents=True)
            (loc / "layout.AIW").write_text(
                "[Features]\ngaragespots=30\n\n[GRID]\nGridIndex=0\n\n"
                "[TELEPORT]\nTeleportIndex=0\n")
            (loc / "layout.trk").write_text(
                "CUBEASF\nInstance=" + "B" * 40 + "\nMASFile=Misc.gtr\n")
            report = vrs.validate_tree(root)
            self.assertFalse(report["ok"])
            joined = " ".join(report["errors"])
            self.assertIn("garagespots=30", joined)
            self.assertIn(">32 characters", joined)
            self.assertIn("Instance names", joined)

    def test_clean_tree_has_no_errors(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            loc = root / "Locations" / "Short"
            loc.mkdir(parents=True)
            (loc / "layout.AIW").write_text(
                "[Features]\ngaragespots=3\npitspots=2\n\n"
                "[GRID]\nGridIndex=0\n\n[TELEPORT]\nTeleportIndex=0\n")
            (loc / "layout.trk").write_text(
                "CUBEASF\nInstance=short_name\nMASFile=Misc.gtr\n")
            report = vrs.validate_tree(root)
            self.assertTrue(report["ok"], report["errors"])
            self.assertEqual(report["counts"]["instance_names"], 1)

    def test_cli_missing_dir_returns_clear_error(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, str(ROOT / "validate_runtime_safety.py"), "/no/such/dir"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("not a directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
