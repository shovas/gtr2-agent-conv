import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import gtr1_to_gmt  # noqa: E402
import os


class Gtr1ToGmtTest(unittest.TestCase):
    def test_cli_missing_file_returns_clear_error(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "gtr1_to_gmt.py"),
             "/no/such/file.gmt", "/no/such/template.gmt", os.path.join(os.environ.get("TMPDIR") or "/tmp", "out.gmt")],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("No such file or directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


    def test_degenerate_descriptor_falls_back_to_object_mesh(self):
        """Placeholder descriptors (all-zero indices) use the object mesh."""
        corpus = ROOT.parent / "isimotor" / "GTR1Vanilla"
        if not corpus.is_dir():
            self.skipTest("GTR1 corpus not present")
        import mas_tool
        import gmt_semantic

        checked = 0
        for archive in sorted(p for p in corpus.rglob("*")
                              if p.suffix.lower() == ".gtr"):
            try:
                _mtype, entries = mas_tool.read_archive(archive)
            except Exception:
                continue
            for entry in entries:
                if not (getattr(entry, "data", None)
                        and Path(entry.name).suffix.lower() == ".gmt"):
                    continue
                descriptors = gmt_semantic.read_gtr1_geometry(entry.data)
                if not descriptors:
                    continue
                indices = [i for item in descriptors for i in item["indices"]]
                if not indices or set(indices) != {0}:
                    continue
                geometry = gtr1_to_gmt.geometry_from_gtr1(entry.data)
                self.assertIsNotNone(geometry, entry.name)
                self.assertGreater(len(geometry[2]), 0, entry.name)
                checked += 1
                break
            if checked >= 3:
                break
        if checked == 0:
            self.skipTest("no degenerate-descriptor GTR1 mesh found")


if __name__ == "__main__":
    unittest.main()
