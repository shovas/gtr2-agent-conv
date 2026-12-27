"""Quick-tier tests for source-vs-converted track metadata delta reporting."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import track_metadata_delta_report as report  # noqa: E402

AIW_SRC = (
    "[Waypoint]\nwp_pos=(0,0,0)\nwp_galpha=(0.8)\n"
    "wp_normal=(0,1,0)\nwp_cheat=(10.0)\nWP_PTRS=(1,2,3,0)\n")
AIW_DST = (
    "[Waypoint]\nwp_pos=(0,0,0)\nwp_galpha=(0.36)\n"
    "wp_event=(1.000,0,0)\nWP_PTRS=(1,2,3,0)\n")
GDB = "TrackName=\"T\"\nLength=1.0\nRaceLaps=5\n"
TRK = "SearchPath=GameData\\Locations\\T\nMASFile=T.gtr\nMeshFile=a.gmt\n"


class TrackMetadataDeltaReportTest(unittest.TestCase):
    def test_clean_and_unexplained_drops(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            src = base / "src"
            dst = base / "dst"
            src.mkdir(); dst.mkdir()
            (src / "Track.AIW").write_text(AIW_SRC)
            (src / "Track.gdb").write_text(GDB)
            (src / "Track.trk").write_text(TRK)
            (dst / "Track.AIW").write_text(AIW_DST)
            (dst / "Track.gdb").write_text(GDB)
            (dst / "Track.trk").write_text(TRK)
            res = report.analyze_pair("test", "Track", src, dst)
            self.assertEqual(res["status"], "clean", res["unexplained_drops"])
            self.assertIn("wp_normal",
                          res["aiw"]["design_dropped_rfactor_only"])
            self.assertIn("wp_cheat",
                          res["aiw"]["design_dropped_rfactor_only"])
            self.assertEqual(res["aiw"]["unexplained_dropped"], [])
            self.assertEqual(res["gdb"]["unexplained_dropped"], [])
            self.assertEqual(res["trk"]["unexplained_dropped"], [])
            self.assertFalse(res["hat"]["converted_has_hat"])
            # Dropping a GDB key becomes an unexplained/review delta.
            (dst / "Track.gdb").write_text(
                "TrackName=\"T\"\nLength=1.0\n")
            res2 = report.analyze_pair("test", "Track", src, dst)
            self.assertEqual(res2["status"], "review")
            self.assertIn("racelaps", res2["gdb"]["unexplained_dropped"])

    def test_scn_schema_source_reports_transition(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            src = base / "src"; dst = base / "dst"
            src.mkdir(); dst.mkdir()
            (src / "Track.scn").write_text(
                "SearchPath=Locations\\Track\nMASFile=T.mas\n"
                "Instance=skyboxi\n")
            (dst / "Track.trk").write_text(TRK)
            res = report.analyze_pair("test", "Track", src, dst)
            self.assertIn("scn_schema_dropped_keys", res["trk"])
            self.assertEqual(res["trk"]["dropped"], [])
            self.assertEqual(res["status"], "clean")

    def test_gdb_converter_key_renames_are_classified(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            src = base / "src"; dst = base / "dst"
            src.mkdir(); dst.mkdir()
            (src / "Track.gdb").write_text(
                "DayAmbientRGB=(1,2,3)\n"
                "NorthDirection=90\n"
                "RaceLaps=5\n")
            (dst / "Track.gdb").write_text(
                "DayAmbientColour=(1,2,3)\n"
                "NorthDir=90\n"
                "RaceLaps=5\n")
            res = report.analyze_pair("test", "Track", src, dst)
            self.assertEqual(res["status"], "clean", res["unexplained_drops"])
            self.assertEqual(
                res["gdb"]["renamed_keys"],
                {"dayambientrgb": "dayambientcolour",
                 "northdirection": "northdir"})
            self.assertEqual(res["gdb"]["unexplained_dropped"], [])


if __name__ == "__main__":
    unittest.main()
