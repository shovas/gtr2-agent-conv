import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import rf1_to_gtr2  # noqa: E402
import os


class Rf1ToGtr2Test(unittest.TestCase):
    def test_cli_missing_file_returns_clear_error(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "rf1_to_gtr2.py"),
             "/no/such/file.mas", os.path.join(os.environ.get("TMPDIR") or "/tmp", "out.gtr")],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("No such file or directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_invalid_input_returns_clear_error(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.mas"
            bad.write_bytes(b"garbage")
            out = Path(td) / "out.gtr"
            result = subprocess.run(
                [sys.executable, str(ROOT / "rf1_to_gtr2.py"), str(bad), str(out)],
                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("rf1_to_gtr2:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
