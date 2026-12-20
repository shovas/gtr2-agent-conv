import os
import tempfile
import unittest
from pathlib import Path

import mas_tool
import scgt_track_to_gtr2


class ScgtTrackToGtr2Test(unittest.TestCase):
    def _e(self, name, data):
        return mas_tool.Entry(name=name, offset=0, size=len(data), zsize=len(data), data=data)

    def _make_scene_mas(self, path: Path, aiw_names):
        entries = []
        for name in aiw_names:
            # minimal old-SCGT style AIW: 1 waypoint, 1 grid, 1 pit
            text = (
                "[Features]\n"
                "num_waypoints=1\n"
                "num_slots=1\n"
                "groove_width=1.0\n"
                "groove_depth=1.0\n"
                "[Waypoint]\n"
                "waypoints=1\n"
                "0\twp_pos=(0.0,0.0,0.0)\n"
                "0\twp_width=(5.0,5.0)\n"
                "0\twp_ori=(0.0,0.0,0.0)\n"
                "0\twp_score=(1.0,0.0,1.0,0.0)\n"
                "0\twp_opt=(0.0,0.0,0.0)\n"
                "0\twp_depth=(0.0,0.0,0.0)\n"
                "0\twp_ins=(0,0)\n"
                "0\twp_ptrs=(0,0,0)\n"
                "[Slot]\n"
                "slots=1\n"
                "0\tAVPos=(1.0,2.0,3.0)\n"
                "0\tAVOrient=(0.0,90.0,0.0)\n"
                "0\tAVPitPos=(4.0,2.0,5.0)\n"
                "0\tAVPitOri=(0.0,90.0,0.0)\n"
            )
            entries.append(self._e(name, text.encode("latin-1")))
        # minimal SCN (no DBMASFile, but parseable) - not a full convertible scene
        scn = b"CUBEASF\n"
        entries.append(self._e("ATLN4.SCN", scn))
        mas_tool.write_archive(str(path), entries, mas_type=1)

    def test_resolve_aiw_name_explicit(self):
        entries = [mas_tool.Entry(name="ATLD.AIW", offset=0, size=0, zsize=0, data=b""),
                   mas_tool.Entry(name="ATLW.AIW", offset=0, size=0, zsize=0, data=b"")]
        self.assertEqual(scgt_track_to_gtr2._resolve_scgt_aiw_name(entries, "ATLN4.SCN", "ATLD.AIW"), "ATLD.AIW")

    def test_resolve_aiw_name_auto_ambiguous(self):
        entries = [mas_tool.Entry(name="ATLD.AIW", offset=0, size=0, zsize=0, data=b""),
                   mas_tool.Entry(name="ATLW.AIW", offset=0, size=0, zsize=0, data=b"")]
        # ATL prefix matches both -> ambiguous
        self.assertIsNone(scgt_track_to_gtr2._resolve_scgt_aiw_name(entries, "ATLN4.SCN", "auto"))

    def test_resolve_aiw_name_auto_unique(self):
        entries = [mas_tool.Entry(name="MOSD.AIW", offset=0, size=0, zsize=0, data=b"")]
        self.assertEqual(scgt_track_to_gtr2._resolve_scgt_aiw_name(entries, "MOSN4.SCN", "auto"), "MOSD.AIW")

    def test_convert_layout_generate_aiw_explicit(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            scene = td / "Scene.mas"
            self._make_scene_mas(scene, ["ATLD.AIW", "ATLW.AIW"])
            scgt_root = td / "scgt"
            (scgt_root / "Mas").mkdir(parents=True)
            out = td / "out"
            # Will fail to convert geometry (no DBMAS files) but we only need AIW generation path
            rep = scgt_track_to_gtr2.convert_layout(
                scene, scgt_root, "ATLN4.SCN", out, name="ATLN4",
                generate_aiw="ATLD.AIW")
            self.assertTrue(rep["aiw"]["emitted"])
            self.assertEqual(rep["aiw"]["status"], "experimental_synthetic")
            self.assertEqual(rep["aiw"]["source_aiw"], "ATLD.AIW")
            self.assertTrue((out / "ATLN4.aiw").exists())
            # warning present
            self.assertIn("fabricated", rep["aiw"]["warning"])

    def test_convert_layout_generate_aiw_auto_ambiguous(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            scene = td / "Scene.mas"
            self._make_scene_mas(scene, ["ATLD.AIW", "ATLW.AIW"])
            scgt_root = td / "scgt"
            (scgt_root / "Mas").mkdir(parents=True)
            out = td / "out"
            rep = scgt_track_to_gtr2.convert_layout(
                scene, scgt_root, "ATLN4.SCN", out, name="ATLN4",
                generate_aiw="auto")
            self.assertFalse(rep["aiw"]["emitted"])
            self.assertEqual(rep["aiw"]["status"], "blocked_no_unique_aiw_match")


if __name__ == "__main__":
    unittest.main()
