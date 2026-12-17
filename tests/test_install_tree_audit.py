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

    def test_empty_trk_scene_marks_track_problems(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = self._target(Path(td))
            (root / "Locations" / "TrackA" / "Track.trk").write_text(
                "CUBEASF\r\nSearchPath=.\r\nMASFile=Track.gtr\r\n",
                encoding="latin-1")
            out = install_tree.audit_install_tree(root, sample_gmt=0)
            self.assertEqual(out["status"], "problems")
            self.assertEqual(out["trk_scene_problems"], 1)
            self.assertEqual(len(out["track_problems"]), 1)
            self.assertEqual(
                out["track_packages"][0]["trk_scene_problems"],
                ["Track.trk: no MeshFile scene references (empty/synthesized TRK)"])

    def test_multi_track_assembly_and_audit(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            packages = []
            for label in ("TrackA", "TrackB"):
                pkg = base / "src" / label
                pkg.mkdir(parents=True)
                entries = [mas_tool.Entry(
                    name="body.gmt", offset=0, size=4, zsize=0,
                    data=b"GMT!")]
                mas_tool.write_archive(pkg / "Track.gtr", entries, mas_type=0)
                (pkg / "Track.trk").write_text(
                    TRK.replace("TRACKA", label.upper()),
                    encoding="latin-1")
                (pkg / "Track.AIW").write_text(AIW, encoding="latin-1")
                (pkg / f"{label}.gdb").write_text(
                    GDB.replace("Track A", f"Track {label[-1]}"),
                    encoding="latin-1")
                packages.append(pkg)
            target = base / "GameData"
            install = install_tree.assemble_install(
                target, tracks=tuple(packages), sample_gmt=0)
            self.assertEqual(install["status"], "installed", install)
            self.assertEqual(install["installed"], 2)
            audit = install_tree.audit_install_tree(target, sample_gmt=0)
            self.assertEqual(audit["status"], "ok", audit["problems"])
            self.assertEqual(audit["trk_total"], 2)
            self.assertEqual(
                sorted(p["package"] for p in audit["track_packages"]),
                ["TrackA", "TrackB"])
            self.assertEqual(audit["track_problems"], [])
            self.assertEqual(audit["collisions"], [])
            self.assertEqual(audit["track_material_warnings"], 0)
            self.assertEqual(audit["track_material_warning_names"], {})
            for pkg in audit["track_packages"]:
                self.assertIn("gmt_sampled", pkg)
                self.assertIn("material_warnings", pkg)
                self.assertIn("material_warning_names", pkg)
                self.assertIn("texture_refs_sampled", pkg)
                self.assertIn("resolved_texture_refs", pkg)
                self.assertIn("unresolved_texture_names", pkg)
            self.assertEqual(audit["track_texture_refs_sampled"], 0)
            self.assertEqual(audit["track_resolved_texture_refs"], 0)
            self.assertEqual(audit["track_unresolved_texture_names"], [])

    def test_install_tree_material_warning_aggregation(self):
        from unittest import mock
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "GameData"
            for name in ("PkgA", "PkgB"):
                d = root / "Locations" / name
                d.mkdir(parents=True)
                (d / f"{name}.trk").write_text("CUBEASF\r\n",
                                               encoding="latin-1")

            def fake_audit(package, **kwargs):
                is_a = Path(package).name == "PkgA"
                return {
                    "trks": 1, "trk_refs": 0, "trk_searchpaths": 1,
                    "trk_mesh_refs": 0, "aiw_files": 0,
                    "aiw_total_waypoints": 0, "gdb_files": 0,
                    "gmt_sampled": 2,
                    "material_warnings": 2 if is_a else 1,
                    "material_warning_names": (
                        {"LIGHT_GRASS_WEED": 2} if is_a
                        else {"BLINN_TEXTURE_GRASS_DIRT_021_BAKE": 1}),
                    "material_warning_samples": [
                        {"gmt": "loose:x.gmt",
                         "warning": "material 'LIGHT_GRASS_WEED' ..."}
                        if is_a else
                        {"gmt": "loose:y.gmt",
                         "warning": "material 'BLINN_TEXTURE_GRASS_DIRT_021_BAKE' ..."}
                    ],
                    "texture_refs_sampled": 10 if is_a else 6,
                    "resolved_texture_refs": 8 if is_a else 6,
                    "unresolved_texture_names": (
                        ["missing_a.dds", "missing_b.dds"] if is_a
                        else ["missing_b.dds"]),
                    "hat_files": 0, "hat_valid": 0,
                    "missing_mas": [], "missing_trk_meshes": [],
                    "aiw_problems": [], "gdb_problems": [],
                    "gmt_parse_errors": [], "hat_problems": [],
                }

            with mock.patch.object(install_tree, "audit_track_package",
                                   side_effect=fake_audit):
                out = install_tree.audit_install_tree(root, sample_gmt=2)
            self.assertEqual(out["status"], "ok")
            self.assertEqual(out["track_gmt_sampled"], 4)
            self.assertEqual(out["track_material_warnings"], 3)
            self.assertEqual(out["track_material_warning_names"], {
                "LIGHT_GRASS_WEED": 2,
                "BLINN_TEXTURE_GRASS_DIRT_021_BAKE": 1,
            })
            self.assertEqual(len(out["track_material_warning_samples"]), 2)
            self.assertEqual(
                {s["package"] for s in out["track_material_warning_samples"]},
                {"PkgA", "PkgB"})
            self.assertEqual(out["track_texture_refs_sampled"], 16)
            self.assertEqual(out["track_resolved_texture_refs"], 14)
            self.assertEqual(out["track_unresolved_texture_names"],
                             ["missing_a.dds", "missing_b.dds"])
            by_pkg = {p["package"]: p for p in out["track_packages"]}
            self.assertEqual(by_pkg["PkgA"]["texture_refs_sampled"], 10)
            self.assertEqual(by_pkg["PkgA"]["resolved_texture_refs"], 8)
            self.assertEqual(by_pkg["PkgB"]["unresolved_texture_names"],
                             ["missing_b.dds"])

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

    def test_wire_shared_stock_metadata_copies_and_reports(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            root = self._target(base)
            stock_home = base / "stock"
            stock = stock_home / "GameData"
            (stock / "Teams").mkdir(parents=True)
            for rel in ("STEX.GTR", "TALENT.GTR", "headphysics.hed",
                        "default.aud", "damage.dmg"):
                (stock / "Teams" / rel).write_bytes(b"stock-" + rel.encode())
            (stock / "Locations" / "shared").mkdir(parents=True)
            (stock / "Locations" / "shared" / "Misc.GTR").write_bytes(b"misc")
            (stock / "Sounds").mkdir()
            (stock / "Sounds" / "s.wav").write_bytes(b"wav")
            (stock_home / "UIData").mkdir()
            (stock_home / "UIData" / "gtr2ui.mnu").write_bytes(b"menu")
            (stock_home / "Music").mkdir()
            (stock_home / "Music" / "theme.mp3").write_bytes(b"mp3")
            res = install_tree.wire_shared_stock_metadata(
                root, stock_home, include_locations_shared=True,
                include_ui_data=True, include_music=True,
                include_sounds=True, overwrite=True)
            self.assertEqual(res["status"], "wired", res)
            self.assertTrue((root / "Teams" / "STEX.GTR").is_file())
            self.assertTrue((root / "Locations" / "shared" / "Misc.GTR").is_file())
            self.assertTrue((root.parent / "UIData" / "gtr2ui.mnu").is_file())
            self.assertTrue((root.parent / "Music" / "theme.mp3").is_file())
            self.assertTrue((root / "Sounds" / "s.wav").is_file())
            self.assertTrue(Path(res["manifest"]).is_file())
            self.assertEqual(res["total_files"], 9)
            audit = install_tree.audit_install_tree(root, sample_gmt=0)
            self.assertIn("Teams/STEX.GTR", audit["global_files_present"])
            self.assertIn("Locations/shared", audit["global_files_present"])
            self.assertTrue(audit["parent_ui_music"]["ui_data_present"])
            self.assertTrue(audit["parent_ui_music"]["music_present"])
            # Re-wiring without overwrite skips existing files cleanly.
            res2 = install_tree.wire_shared_stock_metadata(root, stock_home)
            self.assertTrue(res2["skipped"])
            self.assertEqual(res2["status"], "wired")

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
