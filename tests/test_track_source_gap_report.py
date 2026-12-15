"""Quick-tier tests for loose track layout config availability audit."""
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

import track_source_gap_report as report  # noqa: E402


class TrackSourceGapReportTest(unittest.TestCase):
    def test_classifies_direct_fallback_incomplete_and_archive_only(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR", "/tmp")) as td:
            root = Path(td) / "Tracks"
            # Direct complete layout
            direct = root / "LocA" / "LayoutA"
            direct.mkdir(parents=True)
            for name in ("LayoutA.AIW", "LayoutA.gdb", "LayoutA.SCN",
                         "LayoutA.cam"):
                (direct / name).write_text("x")
            # Parent AIW/CAM shared fallback
            locb = root / "LocB"
            layoutb = locb / "LayoutB"
            layoutb.mkdir(parents=True)
            (locb / "Shared.AIW").write_text("x")
            (locb / "Shared.cam").write_text("x")
            (layoutb / "LayoutB.gdb").write_text("x")
            (layoutb / "LayoutB.SCN").write_text("x")
            # Incomplete layout (no AIW)
            locc = root / "LocC" / "LayoutC"
            locc.mkdir(parents=True)
            (locc / "LayoutC.gdb").write_text("x")
            (locc / "LayoutC.SCN").write_text("x")
            # Archive-only location
            locd = root / "LocD"
            locd.mkdir(parents=True)
            (locd / "Track.mas").write_bytes(b"MAS")
            res = report.scan_root(root)
            self.assertEqual(res["layout_dirs"], 3)
            self.assertEqual(res["convertible_direct"], 1)
            self.assertEqual(res["convertible_via_parent_fallback"], 1)
            self.assertEqual(res["incomplete_no_aiw"], 1)
            self.assertEqual(res["missing_counts"], {"aiw": 1})
            self.assertEqual(res["optional_missing_counts"], {"cam": 1})
            self.assertEqual(res["no_loose_config_dirs"], 1)
            self.assertEqual(res["archives"], 1)
            self.assertTrue(res["incomplete_samples"])


if __name__ == "__main__":
    unittest.main()
