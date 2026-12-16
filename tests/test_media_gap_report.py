"""Quick-tier tests for bounded media extension gap inventory."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import mas_tool  # noqa: E402
import media_gap_report as report  # noqa: E402


class MediaGapReportTest(unittest.TestCase):
    def test_status_notes_reflect_decode_tooling(self):
        note = report.STATUS_NOTES["video"]
        self.assertIn("tooling-only", note)
        self.assertIn("Bink", note)
        self.assertNotIn("no converter", note)

    def test_scan_loose_and_archive_extensions(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            (root / "a.tga").write_bytes(b"TGA")
            (root / "b.wav").write_bytes(b"RIFF")
            entries = [
                mas_tool.Entry(name="body.gmt", offset=0, size=4, zsize=0,
                               data=b"GMT!"),
                mas_tool.Entry(name="sound.hdr", offset=0, size=4, zsize=0,
                               data=b"HDR!"),
                mas_tool.Entry(name="movie.bik", offset=0, size=4, zsize=0,
                               data=b"BIK!"),
            ]
            mas_tool.write_archive(root / "pack.mas", entries, mas_type=0)
            row = report.scan_title(root, max_archives=1)
            self.assertEqual(row["loose_files"], 3)
            self.assertEqual(row["archives_scanned"], 1)
            self.assertEqual(row["archive_members"], 3)
            self.assertEqual(row["categories"]["texture"], 1)
            self.assertEqual(row["categories"]["audio_media"], 1)
            self.assertEqual(row["categories"]["mesh"], 1)
            self.assertEqual(row["categories"]["video"], 1)
            self.assertEqual(row["categories"]["nascar_audio_pair"], 1)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = report.main(["--root", str(root), "--max-archives", "1",
                                    "--json"])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(buf.getvalue())["titles"][0]["title"],
                             root.name)


if __name__ == "__main__":
    unittest.main()
