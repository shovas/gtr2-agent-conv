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

    def test_shared_scgt_flga_payload_is_corpus_verified(self):
        from corpus_paths import CORPUS_ROOT
        root = CORPUS_ROOT / "SportsCarGtUsa"
        if not (root / "Mas/ATLNMAP.MAS").is_file():
            self.skipTest("SportsCarGtUsa map archives not present")
        bmp = scgt_track_to_gtr2._verified_shared_scgt_flga_bmp(root)
        self.assertIsNotNone(bmp)
        self.assertEqual(bmp[:2], b"BM")

    def test_ship_shared_scgt_flga_only_to_measured_map_archives(self):
        from corpus_paths import CORPUS_ROOT
        root = CORPUS_ROOT / "SportsCarGtUsa"
        if not (root / "Mas/ATLNMAP.MAS").is_file():
            self.skipTest("SportsCarGtUsa map archives not present")
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "octamap.gtr"
            mas_tool.write_archive(target, [self._e("BASE.GMT", b"mesh")])
            self.assertEqual(
                scgt_track_to_gtr2._ship_verified_shared_scgt_flga(
                    root, root / "Mas/octamap.mas", target),
                ["FLGA.BMP"])
            _kind, entries = mas_tool.read_archive(target)
            bmp = next(e.data for e in entries if e.name == "FLGA.BMP")
            self.assertEqual(bmp[:2], b"BM")
            self.assertEqual(
                scgt_track_to_gtr2._ship_verified_shared_scgt_flga(
                    root, root / "Mas/octamap.mas", target), [])
            self.assertEqual(
                scgt_track_to_gtr2._ship_verified_shared_scgt_flga(
                    root, root / "Mas/ATLNMAP.MAS", target), [])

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

    def test_resolve_aiw_name_auto_descfile_weather_rule(self):
        def e(name):
            return mas_tool.Entry(name=name, offset=0, size=0, zsize=0, data=b"")
        atl = [e("ATLD.AIW"), e("ATLW.AIW")]
        resolve = scgt_track_to_gtr2._resolve_scgt_aiw_name
        self.assertEqual(resolve(atl, "ATLN4.SCN", "auto", "Road Atlanta"), "ATLD.AIW")
        self.assertEqual(resolve(atl, "ATLN4.SCN", "auto", "Road Atlanta Wet Day"), "ATLW.AIW")
        lim = [e("LIMD.AIW"), e("LIMW.AIW")]
        # V variants are wet night: the 4th letter rule would wrongly pick D.
        self.assertEqual(resolve(lim, "LIMV4.SCN", "auto", "Lime Rock Wet Night"), "LIMW.AIW")
        self.assertEqual(resolve(lim, "LIMN4.SCN", "auto", "Lime Rock Night"), "LIMD.AIW")

    def test_resolve_aiw_name_auto_descfile_missing_member_falls_back(self):
        def e(name):
            return mas_tool.Entry(name=name, offset=0, size=0, zsize=0, data=b"")
        # Wet description but no W member present -> unique-prefix fallback.
        self.assertEqual(
            scgt_track_to_gtr2._resolve_scgt_aiw_name(
                [e("ATLD.AIW")], "ATLW4.SCN", "auto", "Road Atlanta Wet Day"),
            "ATLD.AIW")

    def test_real_scene_descfile_auto_resolution_160(self):
        from corpus_paths import CORPUS_ROOT
        import scgt_scene
        scene = CORPUS_ROOT / "SportsCarGtUsa/dat/Scene.mas"
        if not scene.is_file():
            self.skipTest("SportsCarGtUsa Scene.mas not present")
        _mt, entries = mas_tool.read_archive(scene)
        resolved = 0
        groups = set()
        for entry in entries:
            if not entry.name.lower().endswith(".scn") or entry.data is None:
                continue
            meta = scgt_scene.parse_scn(entry.data, entry.name).get("metadata") or {}
            desc = meta.get("descfile") or ""
            name = scgt_track_to_gtr2._resolve_scgt_aiw_name(
                entries, entry.name, "auto", desc)
            self.assertIsNotNone(name, (entry.name, desc))
            stem = Path(entry.name).stem.upper()
            groups.add(stem[:4])
            expected = "W" if "wet" in desc.lower() else "D"
            self.assertTrue(Path(name).stem.upper().endswith(expected),
                            (entry.name, desc, name))
            resolved += 1
        self.assertEqual(resolved, 160)
        self.assertEqual(len(groups), 40)

    def test_normalized_main_view_clears_color_buffer(self):
        old = ("View=mainview\r\n{\r\n  BGClear=True\r\n"
               "  ViewFPD=(0.1,0.2,0.3)\r\n"
               "  ViewFOV=(64.0, 48.0)\r\n"
               "  View=rearview\r\n  {\r\n    ViewBPD=(1,2,3)\r\n  }\r\n"
               "}\r\n")
        out, changed = scgt_track_to_gtr2._normalize_trk_view(old)
        self.assertTrue(changed)
        self.assertIn("Clear=True", out)
        self.assertEqual(out.count("Clear=True"), 2)
        self.assertNotIn("Clear=False", out)
        self.assertIn("ClipPlanes=(0.50, 3000.00)", out)
        self.assertIn("FOV=(64.0, 48.0)", out)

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
