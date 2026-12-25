"""Quick tests for F1C/NT2004 RAR-overlay track package conversion."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import mas_tool  # noqa: E402
import rar_track_to_gtr2 as rartrack  # noqa: E402
import track_to_gtr2  # noqa: E402


class RarTrackToGtr2Test(unittest.TestCase):
    def test_build_uses_config_overlay_and_referenced_only(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            media_loc = base / "media" / "Loc"
            media_layout = media_loc / "LayoutA"
            media_layout.mkdir(parents=True)
            for name in ("TRACK.MAS", "EXTRA.MAS"):
                entries = [mas_tool.Entry(
                    name="data.txt", offset=0, size=5, zsize=0,
                    type=0, data=b"hello")]
                mas_tool.write_archive(media_layout / name, entries,
                                       mas_type=0)
            cfg_root = base / "cfg" / "Loc"
            cfg_layout = cfg_root / "LayoutA"
            cfg_layout.mkdir(parents=True)
            (cfg_layout / "TEST.SCN").write_text(
                "CUBEASF\r\nSearchPath=OLD\r\nMASFile=TRACK.MAS\r\n",
                encoding="latin-1")
            (cfg_layout / "TEST.gdb").write_text(
                'Test { TrackName = "Test Track" }\r\n', encoding="latin-1")
            (cfg_layout / "TEST.cin").write_text("cin\r\n", encoding="latin-1")
            (cfg_root / "TEST.AIW").write_text(
                "[Features]\r\nstartinggrid=1\r\n[Waypoint]\r\n"
                "wp_pos=(0,0,0)\r\n", encoding="latin-1")
            (cfg_root / "TEST.cam").write_text("cam\r\n", encoding="latin-1")
            target = base / "out" / "LayoutA"
            report = track_to_gtr2.build(
                media_loc, media_layout, target,
                name="LayoutA", config_location=cfg_root,
                config_layout=cfg_layout, referenced_only=True)
            self.assertEqual(report["scn_source"], "TEST.SCN")
            self.assertEqual(report["trk"], "LayoutA.trk")
            self.assertIn("LayoutA.gdb", report["configs"])
            self.assertEqual(report["gdb_renamed"],
                             {"from": "TEST.gdb", "to": "LayoutA.gdb"})
            self.assertEqual(report["unresolved_mas"], [])
            trk = (target / "LayoutA.trk").read_text(encoding="latin-1")
            self.assertIn("SearchPath=GameData\\Locations\\LayoutA", trk)
            self.assertIn("MASFile=TRACK.gtr", trk)
            self.assertNotIn("EXTRA.gtr", trk)
            self.assertTrue((target / "TRACK.gtr").is_file())
            self.assertFalse((target / "EXTRA.gtr").exists())
            self.assertTrue((target / "TEST.AIW").is_file())
            self.assertTrue((target / "LayoutA.gdb").is_file())
            self.assertFalse((target / "TEST.gdb").exists())
            self.assertTrue((target / "TEST.cam").is_file())
            self.assertTrue((target / "TEST.cin").is_file())
            self.assertEqual(report["parent_config_fallbacks"],
                             ["TEST.cam", "TEST.AIW"])

    def test_discover_layouts_and_convert_all_summary(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            media = base / "media"
            for loc, lay in (("Loc", "RunA"), ("Loc", "RunB")):
                (media / loc / lay).mkdir(parents=True)
            cfg = base / "cfg"
            for lay in ("RunA", "RunB"):
                d = cfg / "Loc" / lay
                d.mkdir(parents=True)
                (d / f"{lay}.SCN").write_text(
                    "CUBEASF\r\nMASFile=T.MAS\r\n", encoding="latin-1")
                (d / f"{lay}.gdb").write_text("x", encoding="latin-1")
                (d / f"{lay}.cin").write_text("x", encoding="latin-1")
            (cfg / "Loc" / "Loc.AIW").write_text("aiw", encoding="latin-1")
            (cfg / "Loc" / "Loc.cam").write_text("cam", encoding="latin-1")
            rows = rartrack.discover_layouts(cfg)
            self.assertEqual([r["key"] for r in rows],
                             ["Loc/RunA", "Loc/RunB"])
            self.assertEqual(rows[0]["parent_config_files"][".aiw"],
                             ["Loc.AIW"])
            info = {"archive": "fake.dmp", "archive_sha256": "abc",
                    "rel_prefix": "Tracks", "files": 10, "bytes": 100,
                    "extracted_family_root": str(cfg)}

            def fake_build(loc, layout, target, **kwargs):
                target.mkdir(parents=True, exist_ok=True)
                (target / f"{target.name}.trk").write_text(
                    "CUBEASF\r\n", encoding="latin-1")
                return {
                    "trk": f"{target.name}.trk", "trk_source": "scn",
                    "scn_source": "fake.SCN", "configs": ["fake.gdb"],
                    "parent_config_fallbacks": [],
                    "unresolved_mas": [],
                    "mas": {"T.MAS": {"converted": 2, "copied": 1,
                                      "failed": 0, "written": 3}}}

            def fake_audit(package, **kwargs):
                return {
                    "trks": 1, "trk_refs": 1, "trk_searchpaths": 2,
                    "trk_mesh_refs": 2,
                    "missing_mas": [], "missing_trk_meshes": [],
                    "aiw_files": 1, "aiw_problems": [],
                    "aiw_total_waypoints": 10, "aiw_grid_entries": 2,
                    "gdb_files": 1, "gdb_problems": [],
                    "gdb_metadata": [],
                    "gmt_sampled": 1, "gmt_parse_errors": [],
                    "material_warnings": 1,
                    "material_warning_names": {"TESTMAT": 1},
                    "material_warning_samples": [{"gmt": "x.gmt"}],
                    "hat_problems": []}

            with mock.patch.object(
                    rartrack.config_archive, "find_config_archive",
                    return_value=Path("fake.dmp")), \
                 mock.patch.object(rartrack.config_archive,
                                   "is_rar_archive", return_value=True), \
                 mock.patch.object(rartrack.config_archive,
                                   "relative_prefix_for_root",
                                   return_value="Tracks"), \
                 mock.patch.object(rartrack.config_archive,
                                   "extract_subtree", return_value=info), \
                 mock.patch.object(rartrack.track_to_gtr2, "build",
                                   side_effect=fake_build), \
                 mock.patch.object(rartrack.track_package_report,
                                   "audit_package", side_effect=fake_audit):
                report = rartrack.convert_all(
                    "f1c", base / "out", media_root=media)
            summary = report["summary"]
            self.assertEqual(summary["layouts"], 2)
            self.assertEqual(summary["converted"], 2)
            self.assertEqual(summary["audit_clean"], 2)
            self.assertEqual(summary["audit_problems"], 0)
            self.assertEqual(summary["converted_members"], 4)
            self.assertEqual(summary["aiw_waypoints"], 20)
            self.assertEqual(summary["trks"], 2)
            self.assertEqual(summary["material_warnings"], 2)
            self.assertEqual(summary["material_warning_names"], {"TESTMAT": 2})
            self.assertEqual(report["layouts"][0]["audit"]
                             ["material_warning_samples"][0]["gmt"], "x.gmt")
            self.assertEqual(report["config_archive"]["files"], 10)
            with mock.patch.object(
                    rartrack.config_archive, "find_config_archive",
                    return_value=Path("fake.dmp")), \
                 mock.patch.object(rartrack.config_archive,
                                   "is_rar_archive", return_value=True), \
                 mock.patch.object(rartrack.config_archive,
                                   "relative_prefix_for_root",
                                   return_value="Tracks"), \
                 mock.patch.object(rartrack.config_archive,
                                   "extract_subtree", return_value=info), \
                 mock.patch.object(rartrack.track_to_gtr2, "build",
                                   side_effect=fake_build), \
                 mock.patch.object(rartrack.track_package_report,
                                   "audit_package", side_effect=fake_audit):
                filtered = rartrack.convert_all(
                    "f1c", base / "out2", media_root=media,
                    only=("RunB",))
            self.assertEqual(filtered["layout_count"], 1)
            self.assertEqual(filtered["layouts"][0]["layout"], "RunB")


    def test_nt2004_rar_track_package_installs_into_tree(self):
        from corpus_paths import CORPUS_ROOT
        import install_tree
        root = CORPUS_ROOT / "NT2004"
        if not (root / "main.dmp").is_file():
            self.skipTest("NT2004 RAR corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            td = Path(td)
            packages = td / "packages"
            report = rartrack.convert_all(
                "nt2004", packages, only=("Atlanta/BassProShops500",),
                jobs=1, sample_gmt=1)
            self.assertEqual(report["summary"]["converted"], 1)
            self.assertEqual(report["summary"]["audit_problems"], 0)
            pkg = packages / "BassProShops500"
            self.assertTrue((pkg / "BassProShops500.trk").is_file())
            tree = td / "GameData"
            install = install_tree.assemble_install(
                tree, tracks=[pkg], sample_gmt=1)
            self.assertEqual(install["status"], "installed")
            self.assertEqual(install["installed"], 1)
            self.assertEqual(install["conflicts"], [])
            audit = install_tree.audit_install_tree(tree, sample_gmt=0)
            self.assertEqual(audit["status"], "ok", audit["problems"])
            self.assertEqual(audit["trk_total"], 1)
            self.assertEqual(audit["track_packages"][0]["problems"], 0)


class SeriesTyreTest(unittest.TestCase):
    def test_series_tbc_converted_to_tyr_and_not_overwritten(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            cfg = Path(td) / "Season04" / "Vehicles"
            cfg.mkdir(parents=True)
            (cfg / "Speedway_G3.tbc").write_bytes(
                b"// Speedway G3 tire brand\r\nTireBrand=Speedway_G3\r\n")
            out = Path(td) / "series_tyres"
            first = rartrack.convert_series_tyres(cfg, out)
            self.assertEqual(first["written"], ["Speedway_G3.tyr"])
            text = (out / "Speedway_G3.tyr").read_bytes().decode("latin-1")
            self.assertIn("Speedway_G3", text)
            second = rartrack.convert_series_tyres(cfg, out)
            self.assertEqual(second["written"], [])
            self.assertEqual(second["skipped_existing"], ["Speedway_G3.tyr"])


if __name__ == "__main__":
    unittest.main()
