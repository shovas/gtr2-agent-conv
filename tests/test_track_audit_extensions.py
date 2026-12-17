"""Quick-tier tests for extended track AIW/GDB/TRK/HAT semantic audits."""
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from corpus_paths import CORPUS_ROOT  # noqa: E402
import mas_tool  # noqa: E402
import track_package_report as reporter  # noqa: E402

TRK = (
    "CUBEASF\r\n"
    "SearchPath=GAMEDATA\\LOCATIONS\\TESTTRACK\r\n"
    "MASFile=Track.gtr\r\n"
    "  MeshFile=body.gmt HATTarget=True\r\n"
    "  MeshFile=missing.gmt HATTarget=True\r\n")

AIW = (
    "//[[gMa1.000f (c)2004]]\r\n"
    "[Features]\r\n"
    "startinggrid=2\r\n"
    "pitspots=1\r\n"
    "[Waypoint]\r\n"
    "wp_pos=(1.0,2.0,3.0)\r\n"
    "wp_branchID=(0)\r\n"
    "wp_bitfields=(0)\r\n"
    "WP_PTRS=(1,2,3,0)\r\n"
    "[GRID]\r\n"
    "GridIndex=0\r\nPos=(0,0,0)\r\nOri=(0,0,0)\r\n"
    "GridIndex=1\r\nPos=(1,0,0)\r\nOri=(0,0,0)\r\n")

GDB = (
    'TrackName="Test Track"\r\n'
    "Length=1.5\r\n"
    "RaceLaps=10\r\n"
    "EventName=\"Test Event\"\r\n")


class TrackAuditExtensionsTest(unittest.TestCase):
    def _package(self, td: Path):
        pkg = td / "TrackPkg"
        pkg.mkdir()
        entries = [mas_tool.Entry(name="body.gmt", offset=0, size=4,
                                  zsize=0, data=b"GMT!")]
        mas_tool.write_archive(pkg / "Track.gtr", entries, mas_type=0)
        (pkg / "Track.trk").write_text(TRK, encoding="latin-1")
        (pkg / "Track.AIW").write_text(AIW, encoding="latin-1")
        (pkg / "Track.gdb").write_text(GDB, encoding="latin-1")
        (pkg / "Track.hat").write_bytes(b"not a valid hat")
        return pkg

    def test_extended_track_audit_fields_and_problems(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = self._package(Path(td))
            res = reporter.audit_package(pkg, sample_gmt=0)
            self.assertEqual(res["trk_searchpaths"], 1)
            self.assertEqual(res["trk_refs"], 1)
            self.assertEqual(res["trk_mesh_refs"], 2)
            self.assertEqual(res["missing_trk_meshes"], ["missing.gmt"])
            self.assertEqual(res["trk_hat_target_meshes"], 2)
            self.assertEqual(res["aiw_files"], 1)
            self.assertEqual(res["aiw_total_waypoints"], 1)
            self.assertEqual(res["aiw_grid_entries"], 2)
            self.assertTrue(res["aiw_features"])
            self.assertEqual(res["gdb_files"], 1)
            self.assertEqual(res["gdb_problems"], [])
            meta = res["gdb_metadata"][0]["values"]
            self.assertEqual(meta["trackname"], "Test Track")
            self.assertEqual(meta["length"], "1.5")
            self.assertEqual(meta["racelaps"], "10")
            self.assertEqual(res["hat_files"], 1)
            self.assertTrue(res["hat_problems"])
            # Adding an archive that supplies the missing mesh resolves it.
            extra = [mas_tool.Entry(name="missing.gmt", offset=0, size=4,
                                    zsize=0, data=b"GMT!")]
            mas_tool.write_archive(pkg / "Extra.gtr", extra, mas_type=0)
            res2 = reporter.audit_package(pkg, sample_gmt=0)
            self.assertEqual(res2["missing_trk_meshes"], [])

    def test_empty_synthesized_trk_scene_is_flagged(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = Path(td) / "EmptyScenePkg"
            pkg.mkdir()
            entries = [mas_tool.Entry(name="body.gmt", offset=0, size=4,
                                      zsize=0, data=b"GMT!")]
            mas_tool.write_archive(pkg / "Track.gtr", entries, mas_type=0)
            (pkg / "Track.trk").write_text(
                "CUBEASF\r\nSearchPath=.\r\nMASFile=Track.gtr\r\n",
                encoding="latin-1")
            res = reporter.audit_package(pkg, sample_gmt=0)
            self.assertEqual(res["trks"], 1)
            self.assertEqual(res["trk_mesh_refs"], 0)
            self.assertEqual(len(res["trk_scene_problems"]), 1)
            self.assertIn("Track.trk", res["trk_scene_problems"][0])

    def test_loose_gmt_files_are_sampled(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = Path(td) / "LoosePkg"
            (pkg / "Models").mkdir(parents=True)
            (pkg / "Models" / "body.gmt").write_bytes(b"GMT!")
            (pkg / "Loose.trk").write_text(
                "CUBEASF\r\nSearchPath=.\r\n  MeshFile=body.gmt\r\n",
                encoding="latin-1")
            skipped = reporter.audit_package(pkg, sample_gmt=0)
            self.assertEqual(skipped["gmt_sampled"], 0)
            sampled = reporter.audit_package(pkg, sample_gmt=1)
            self.assertEqual(sampled["gmt_sampled"], 1)
            self.assertEqual(len(sampled["gmt_parse_errors"]), 1)
            self.assertIn("loose:Models/body.gmt",
                          sampled["gmt_parse_errors"][0])

    def test_material_warning_samples_and_names_captured(self):
        import types
        from unittest import mock
        import gmt_format
        import validate_materials
        warning = ("material 'LIGHT_GRASS_WEED' looks like terrain but lacks "
                   "a SimBin prefix; suggest prefix GRAS")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = Path(td) / "WarnPkg"
            pkg.mkdir()
            (pkg / "weed.gmt").write_bytes(b"fake")
            with mock.patch.object(gmt_format, "parse_gmt",
                                   return_value=types.SimpleNamespace(
                                       meshes=[object()])), \
                 mock.patch.object(validate_materials, "check_gmt",
                                   return_value=[warning]):
                res = reporter.audit_package(pkg, sample_gmt=1)
            self.assertEqual(res["material_warnings"], 1)
            self.assertEqual(res["material_warning_names"],
                             {"LIGHT_GRASS_WEED": 1})
            self.assertEqual(res["material_warning_samples"][0]["gmt"],
                             "loose:weed.gmt")
            self.assertIn("warning", res["material_warning_samples"][0])
            self.assertIn("lacks a SimBin prefix",
                          res["material_warning_samples"][0]["warning"])

    def test_sampled_texture_refs_resolve_archive_loose_content_and_missing(self):
        import types
        from unittest import mock
        import gmt_format
        import validate_materials
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = root / "TexPkg"
            content = root / "content"
            pkg.mkdir()
            content.mkdir()
            entries = [
                mas_tool.Entry(name="body.gmt", offset=0, size=4,
                               zsize=0, data=b"fake"),
                mas_tool.Entry(name="body.dds", offset=0, size=4,
                               zsize=0, data=b"DDS "),
            ]
            mas_tool.write_archive(pkg / "Track.gtr", entries, mas_type=0)
            (pkg / "loose.tga").write_bytes(b"TGA")
            (content / "content.dds").write_bytes(b"DDS ")
            parsed = types.SimpleNamespace(
                meshes=[object()],
                materials=[types.SimpleNamespace(strings=[
                    "Textures\\Body.DDS", "loose.tga", "content.dds",
                    "missing.tga", "missing.tga"])])
            with mock.patch.object(gmt_format, "parse_gmt",
                                   return_value=parsed), \
                 mock.patch.object(validate_materials, "check_gmt",
                                   return_value=[]):
                res = reporter.audit_package(
                    pkg, content_dir=content, sample_gmt=1)
                self.assertEqual(res["gmt_sampled"], 1)
                self.assertEqual(res["texture_refs_sampled"], 5)
                self.assertEqual(res["resolved_texture_refs"], 3)
                self.assertEqual(res["unresolved_texture_names"],
                                 ["missing.tga"])
                (pkg / "missing.tga").write_bytes(b"TGA")
                res2 = reporter.audit_package(
                    pkg, content_dir=content, sample_gmt=1)
                self.assertEqual(res2["texture_refs_sampled"], 5)
                self.assertEqual(res2["resolved_texture_refs"], 5)
                self.assertEqual(res2["unresolved_texture_names"], [])
                self.assertEqual(res2["gmt_parse_errors"], [])

    def test_stock_hat_validates_when_corpus_present(self):
        hdir = CORPUS_ROOT / "GTR2Steam/GameData/Locations/HAT_Dedicated"
        hats = sorted(hdir.glob("*.hat")) if hdir.is_dir() else []
        if not hats:
            self.skipTest("stock GTR2 HAT corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = Path(td) / "HatPkg"
            pkg.mkdir()
            shutil.copyfile(hats[0], pkg / "Test.hat")
            res = reporter.audit_package(pkg, sample_gmt=0)
            self.assertEqual(res["hat_files"], 1)
            self.assertEqual(res["hat_gzip"], 1)
            self.assertEqual(res["hat_valid"], 1)
            self.assertEqual(res["hat_problems"], [])


if __name__ == "__main__":
    unittest.main()
