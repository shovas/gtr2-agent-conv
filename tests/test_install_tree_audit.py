"""Quick-tier tests for combined GameData install-tree semantic audit."""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import install_tree  # noqa: E402
import mas_tool  # noqa: E402
from tests.test_vehicle_metadata_report import CAR, RCD  # noqa: E402

TRK = (
    "CUBEASF\r\n"
    "SearchPath=GAMEDATA\\LOCATIONS\\TRACKA\r\n"
    "MASFile=Track.gtr\r\n"
    "  MeshFile=body.gmt HATTarget=True\r\n")
AIW = (
    "//[[gMa1.000f (c)2004]]\r\n"
    "[Features]\r\nstartinggrid=1\r\n[Waypoint]\r\n"
    "wp_pos=(0,0,0)\r\nwp_branchID=(0)\r\nwp_bitfields=(0)\r\n"
    "WP_PTRS=(1,2,3,0)\r\n[GRID]\r\nGridIndex=0\r\nPos=(0,0,0)\r\nOri=(0,0,0)\r\n")
GDB = 'TrackName="Track A"\r\nLength=1.2\r\nRaceLaps=12\r\n'


class InstallTreeAuditTest(unittest.TestCase):
    def _target(self, td: Path) -> Path:
        root = td / "GameData"
        (root / "Teams" / "TestCar" / "Cars").mkdir(parents=True)
        (root / "Teams" / "TestCar" / "Cars" / "Car.car").write_text(
            CAR, encoding="latin-1")
        for name in ("STEX.GTR", "TALENT.GTR", "headphysics.hed",
                     "default.aud", "damage.dmg"):
            (root / "Teams" / name).write_bytes(b"x")
        (root / "SIM_OFFICIAL.gdb").write_text(
            "Game Name = TEST\r\nSpecialClasses\r\n{\r\n TestClass = Test\r\n}\r\n",
            encoding="latin-1")
        track = root / "Locations" / "TrackA"
        track.mkdir(parents=True)
        entries = [mas_tool.Entry(name="body.gmt", offset=0, size=4,
                                  zsize=0, data=b"GMT!")]
        mas_tool.write_archive(track / "Track.gtr", entries, mas_type=0)
        (track / "Track.trk").write_text(TRK, encoding="latin-1")
        (track / "Track.AIW").write_text(AIW, encoding="latin-1")
        (track / "Track.gdb").write_text(GDB, encoding="latin-1")
        talent = root / "Talent" / "GT"
        talent.mkdir(parents=True)
        (talent / "Driver.rcd").write_text(RCD, encoding="latin-1")
        return root

    def test_audit_combined_tree_clean_and_gaps(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = self._target(Path(td))
            out = install_tree.audit_install_tree(root, sample_gmt=0)
            self.assertEqual(out["status"], "ok", out["problems"])
            self.assertEqual(out["cars"], 1)
            self.assertEqual(out["car_packages"][0]["metadata"]["class_names"],
                             ["FULL", "TestClass"])
            self.assertEqual(out["track_packages"][0]["problems"], 0)
            self.assertEqual(out["trk_total"], 1)
            self.assertEqual(out["talent"]["valid"], 1)
            self.assertIn("SIM_OFFICIAL.gdb", out["global_files_present"])
            self.assertIn("TestClass", out["classes_matched_global"])
            self.assertNotIn("TestClass", out["classes_not_in_global_gdb"])
            self.assertIn("UIData", out["global_files_missing"])
            self.assertIn("Championships", out["global_files_missing"])
            # Add a missing mesh reference and corrupt HAT -> problems reported.
            (root / "Locations" / "TrackA" / "Track.trk").write_text(
                TRK + "  MeshFile=missing.gmt HATTarget=True\r\n",
                encoding="latin-1")
            (root / "Locations" / "TrackA" / "Track.hat").write_bytes(
                b"bad hat")
            out2 = install_tree.audit_install_tree(root, sample_gmt=0)
            self.assertEqual(out2["status"], "problems")
            self.assertTrue(out2["track_problems"])
            self.assertEqual(out2["missing_trk_meshes"], 1)
            self.assertEqual(out2["hat_files"], 1)
            # CLI audit-existing path returns nonzero on problems, zero when fixed.
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = install_tree.main([
                    str(root), "--audit-existing", "--sample-gmt", "0"])
            self.assertEqual(code, 1)
            self.assertEqual(json.loads(buf.getvalue())["status"], "problems")
            (root / "Locations" / "TrackA" / "Track.hat").unlink()
            (root / "Locations" / "TrackA" / "Track.trk").write_text(
                TRK, encoding="latin-1")
            out3 = install_tree.audit_install_tree(root, sample_gmt=0)
            self.assertEqual(out3["status"], "ok", out3["problems"])

    def test_global_class_gdb_and_full_tag_normalization(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = self._target(Path(td))
            # Second car lacks FULL; add a third without any classes field.
            other = root / "Teams" / "TestCar" / "Cars" / "Car2.car"
            other.write_text(
                CAR.replace('classes="FULL, TestClass"',
                            'classes="GT3, Custom" // keep'),
                encoding="latin-1")
            no_cls = root / "Teams" / "TestCar" / "Cars" / "Car3.car"
            no_cls.write_text(
                "HDVehicle=Car.hdc\nGraphics=Car.cas\nNumber=8\n",
                encoding="latin-1")
            res = install_tree.write_global_class_gdb(
                root, "Converted", add_full_tag=True)
            self.assertEqual(res["status"], "written")
            self.assertIn("Teams/TestCar/Cars/Car2.car",
                          res["full_class_add"]["cars_tagged"])
            self.assertEqual(res["full_class_add"]["cars_already_full"], 1)
            self.assertEqual(res["full_class_add"]["cars_missing_classes"],
                             ["Teams/TestCar/Cars/Car3.car"])
            car2 = other.read_text(encoding="latin-1")
            self.assertIn('classes="GT3, Custom, FULL" // keep', car2)
            gdb = (root / "Converted.gdb").read_text(encoding="latin-1")
            self.assertIn("Game Filter = AND: FULL", gdb)
            self.assertIn("GT3 = GT3", gdb)
            self.assertIn("Custom = Custom", gdb)
            self.assertIn("TestClass = TestClass", gdb)
            # Idempotent: rerun keeps existing GDB and does not double-add FULL.
            res2 = install_tree.write_global_class_gdb(
                root, "Converted", add_full_tag=True)
            self.assertEqual(res2["status"], "exists")
            self.assertEqual(res2["full_class_add"]["cars_tagged"], [])
            audit = install_tree.audit_install_tree(root, sample_gmt=0)
            self.assertIn("Custom", audit["classes_matched_global"])
            self.assertIn("GT3", audit["classes_matched_global"])

    def test_championship_gdb_generation_and_audit_matching(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = self._target(Path(td))
            res = install_tree.write_championship_gdb(
                root, "Test Series", overwrite=True)
            self.assertEqual(res["status"], "written", res)
            self.assertEqual(res["classes"], ["TestClass"])
            self.assertEqual(res["tracks"], ["Track"])
            path = root / "Championships" / "Custom" / "Test Series.gdb"
            self.assertEqual(Path(res["path"]), path)
            text = path.read_text(encoding="latin-1")
            self.assertIn("Game Name = Test Series", text)
            self.assertIn("Game Filter = AND: FULL", text)
            self.assertIn("TestClass", text)
            self.assertIn("SceneOrder", text)
            self.assertIn("Track", text)
            # Root event placement works with explicit classes/tracks.
            root_res = install_tree.write_championship_gdb(
                root, "TinyEvent", classes=["GT3"], tracks=["Track"],
                destination="root", overwrite=True)
            self.assertTrue((root / "TinyEvent.gdb").is_file())
            self.assertIn("GT3", (root / "TinyEvent.gdb").read_text(
                encoding="latin-1"))
            audit = install_tree.audit_install_tree(root, sample_gmt=0)
            self.assertIn("TestClass",
                          audit["classes_matched_championship_gdb"])
            self.assertGreaterEqual(audit["session_metadata"]
                                    ["championship_gdb_files"], 1)
            # Idempotent when overwrite is false.
            res2 = install_tree.write_championship_gdb(root, "Test Series")
            self.assertEqual(res2["status"], "exists")

    def test_class_matching_by_track_championship_and_session_inventory(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = self._target(Path(td))
            car = root / "Teams" / "TestCar" / "Cars" / "Car.car"
            car.write_text(
                CAR.replace('classes="FULL, TestClass"',
                            'classes="FULL, TrackOnlyClass, SeriesClass, AbsentClass"'),
                encoding="latin-1")
            # Remove TestClass from root global and place classes in track/champ.
            (root / "SIM_OFFICIAL.gdb").write_text(
                "Game Name = TEST\r\nSpecialClasses\r\n{\r\n FULL = Full\r\n}\r\n",
                encoding="latin-1")
            (root / "Locations" / "TrackA" / "Track.gdb").write_text(
                GDB + "Classes=TrackOnlyClass\r\n", encoding="latin-1")
            champ = root / "Championships" / "Series"
            champ.mkdir(parents=True)
            (champ / "Series.gdb").write_text(
                "TrackName=\"Series\"\r\nSeriesClass=1\r\n",
                encoding="latin-1")
            ui = root.parent / "UIData"
            ui.mkdir()
            (ui / "screen.uit").write_text("x")
            out = install_tree.audit_install_tree(root, sample_gmt=0)
            self.assertIn("TrackOnlyClass", out["classes_matched_track_gdb"])
            self.assertIn("SeriesClass",
                          out["classes_matched_championship_gdb"])
            self.assertNotIn("TrackOnlyClass", out["classes_matched_global"])
            self.assertIn("AbsentClass", out["classes_not_in_any_gdb"])
            self.assertEqual(out["class_match_sources"]["TrackOnlyClass"],
                             ["track_gdb"])
            sm = out["session_metadata"]
            self.assertEqual(sm["track_gdb_files"], 1)
            self.assertEqual(sm["championship_gdb_files"], 1)
            self.assertEqual(sm["championship_files_total"], 1)
            self.assertEqual(out["parent_ui_music"]["ui_data_files"], 1)

    def test_case_collision_detection(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = self._target(Path(td))
            dup = root / "Teams" / "testcar"
            dup.mkdir()
            out = install_tree.audit_install_tree(root, sample_gmt=0)
            self.assertTrue(any("TestCar" in c and "testcar" in c
                                for c in out["collisions"]), out["collisions"])
            self.assertEqual(out["status"], "problems")


if __name__ == "__main__":
    unittest.main()
