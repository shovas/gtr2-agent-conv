"""Quick-tier tests for archived track-report aggregation."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import track_coverage_report as report  # noqa: E402


class TrackCoverageReportTest(unittest.TestCase):
    def test_aggregates_mas_and_top_level_schemas(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            gsc = base / "gsc_tracks_v2"
            gsc.mkdir()
            (gsc / "A.json").write_text(json.dumps({
                "location": "A", "layout": "A", "mas": {
                    "Mesh.mas": {"converted": 5, "copied": 0, "failed": 1,
                                 "written": 5},
                    "Tex.mas": {"converted": 0, "copied": 3, "failed": 0,
                                "written": 3},
                }, "configs": ["A.AIW", "A.gdb"], "trk": "A.trk",
                "unresolved_mas": [], "scn_source": "synthesized"}))
            rr = base / "rr2_tracks"
            rr.mkdir()
            (rr / "B.json").write_text(json.dumps({
                "location": "B", "layout": "B", "configs": ["B.AIW"],
                "copied": 2, "errors": 1, "gmt_converted": 4,
                "gmt_failed": 0}))
            out = report.summarize_tree(base)
            by = {r["suite"]: r for r in out["suites"]}
            self.assertEqual(by["gsc_tracks_v2"]["layouts"], 1)
            self.assertEqual(by["gsc_tracks_v2"]["converted"], 5)
            self.assertEqual(by["gsc_tracks_v2"]["failed"], 1)
            self.assertEqual(by["gsc_tracks_v2"]["archives"], 2)
            self.assertEqual(by["gsc_tracks_v2"]["config_extensions"][".aiw"], 1)
            self.assertEqual(by["gsc_tracks_v2"]["layouts_missing_trk"], 0)
            self.assertEqual(by["rr2_tracks"]["converted"], 4)
            self.assertEqual(by["rr2_tracks"]["copied"], 2)
            self.assertEqual(out["totals"]["layouts"], 2)
            self.assertEqual(out["totals"]["written"], 8)


if __name__ == "__main__":
    unittest.main()
