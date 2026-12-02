import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import gzip_simbin_tool as gst  # noqa: E402


class GzipSimbinToolTest(unittest.TestCase):
    def test_roundtrip_bytes(self):
        payload = b"//[[gMb1.000f]]\nhello\n"
        wrapped = gst.compress_bytes(payload)
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "x.dsi"
            p.write_bytes(wrapped)
            self.assertEqual(gst.decompress(p), payload)

    def test_cli_missing_file_returns_clear_error(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "gzip_simbin_tool.py"), "info", "/no/such/file.dsi"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("No such file or directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
