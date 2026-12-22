import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import vrl_to_gmt  # noqa: E402
import os


class VrlToGmtTest(unittest.TestCase):
    def test_vertex_records_use_stock_trailing_sentinel(self):
        # Stock GTR2 vertices end with 0xffffffff (98.7% of 698,570 sampled
        # Anderstorp vertices, rest packed 0xff?????? colours); 0 is not a
        # stock value and was what VRL conversion used to write.
        import struct
        blob = vrl_to_gmt._vertex_blob(
            [(1.0, 2.0, 3.0), (4.0, 5.0, 6.0)],
            [(0.0, 1.0, 0.0), (1.0, 0.0, 0.0)])
        self.assertEqual(len(blob), 64)
        for i in range(2):
            self.assertEqual(struct.unpack_from('<I', blob, i*32)[0], 0)
            self.assertEqual(
                struct.unpack_from('<I', blob, i*32 + 28)[0], 0xFFFFFFFF)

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
