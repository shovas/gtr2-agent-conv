"""Quick-tier test for shared parent-location AIW/CAM fallback."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import track_to_gtr2  # noqa: E402

AIW = (
    "//[[gMa1.000f (c)2004]]\r\n"
    "[Waypoint]\r\nwp_pos=(0,0,0)\r\nwp_galpha=(0.8000)\r\n"
    "wp_normal=(0,1,0)\r\nWP_PTRS=(1,2,3,0)\r\n")
SCN = "SearchPath=Locations\\Shared\r\nSearchPath=Locations\\Test\r\n"


class TrackToGtr2FallbackTest(unittest.TestCase):
    def test_parent_aiw_cam_fallback(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            loc = base / "Locations" / "TestTrack"
            layout = loc / "LayoutA"
            layout.mkdir(parents=True)
            (loc / "Shared.AIW").write_text(AIW, encoding="latin-1")
            (loc / "Shared.cam").write_text("LocalCam=1\r\n", encoding="latin-1")
            (layout / "LayoutA.gdb").write_text(
                "TrackName=\"LayoutA\"\r\n", encoding="latin-1")
            (layout / "LayoutA.SCN").write_text(SCN, encoding="latin-1")
            target = base / "Target" / "LayoutA"
            report = track_to_gtr2.build(loc, layout, target, jobs=1)
            self.assertEqual(report["configs"],
                             ["LayoutA.gdb", "Shared.cam", "Shared.AIW"])
            self.assertEqual(report["parent_config_fallbacks"],
                             ["Shared.cam", "Shared.AIW"])
            self.assertTrue((target / "Shared.AIW").is_file())
            self.assertIn("wp_galpha=(0.3600)",
                          (target / "Shared.AIW").read_text("latin-1"))
            self.assertTrue((target / "LayoutA.trk").is_file())

    def test_layout_aiw_wins_over_parent(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            loc = base / "Locations" / "TestTrack"
            layout = loc / "LayoutB"
            layout.mkdir(parents=True)
            (loc / "Shared.AIW").write_text(AIW, encoding="latin-1")
            (layout / "LayoutB.AIW").write_text(AIW, encoding="latin-1")
            (layout / "LayoutB.SCN").write_text(SCN, encoding="latin-1")
            target = base / "Target" / "LayoutB"
            report = track_to_gtr2.build(loc, layout, target, jobs=1)
            self.assertIn("LayoutB.AIW", report["configs"])
            self.assertNotIn("Shared.AIW", report["configs"])
            self.assertNotIn("parent_config_fallbacks", report)


if __name__ == "__main__":
    unittest.main()
