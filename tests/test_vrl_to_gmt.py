import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import vrl_to_gmt  # noqa: E402
import os


class VrlToGmtTest(unittest.TestCase):
    def test_cli_missing_file_returns_clear_error(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "vrl_to_gmt.py"),
             "/no/such/file.vrl", "/no/such/template.gmt", os.path.join(os.environ.get("TMPDIR") or "/tmp", "out.gmt")],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("No such file or directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
