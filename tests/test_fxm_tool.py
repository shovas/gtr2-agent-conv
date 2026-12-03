import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import fxm_tool  # noqa: E402


class FxmToolTest(unittest.TestCase):
    def test_read_header_rejects_short(self):
        with self.assertRaises(Exception):
            fxm_tool.read_header(b"short")

    def test_cli_missing_file_returns_clear_error(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "fxm_tool.py"), "info", "/no/such/file.fxm"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("No such file or directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_invalid_input_returns_clear_error(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.fxm"
            bad.write_bytes(b"garbage")
            result = subprocess.run(
                [sys.executable, str(ROOT / "fxm_tool.py"), "info", str(bad)],
                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("fxm_tool:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
