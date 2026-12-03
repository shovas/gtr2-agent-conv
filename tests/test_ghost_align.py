import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import ghost_align  # noqa: E402


class GhostAlignTest(unittest.TestCase):
    def test_cli_missing_dir_returns_clear_error(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "ghost_align.py"), "/no/such/dir"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("not a directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
