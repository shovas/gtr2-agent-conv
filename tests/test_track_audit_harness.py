"""Quick-tier tests for the bounded track audit/delta harness."""
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import mas_tool  # noqa: E402
import track_audit_harness as harness  # noqa: E402

TRK = (
    "CUBEASF\r\n"
    "SearchPath=GAMEDATA\\LOCATIONS\\TESTTRACK\r\n"
    "MASFile=Track.gtr\r\n"
    "  MeshFile=body.gmt HATTarget=False\r\n")
AIW = (
    "//[[gMa1.000f (c)2004]]\r\n"
    "[Features]\r\n"
    "startinggrid=1\r\n"
    "pitspots=1\r\n"
    "[Waypoint]\r\n"
    "wp_pos=(1.0,2.0,3.0)\r\n"
    "wp_branchID=(0)\r\n"
    "wp_bitfields=(0)\r\n"
    "WP_PTRS=(1,2,3,0)\r\n"
    "[GRID]\r\n"
    "GridIndex=0\r\nPos=(0,0,0)\r\nOri=(0,0,0)\r\n")
GDB = (
    'TrackName="Test Track"\r\n'
    "Length=1.5\r\n"
    "RaceLaps=10\r\n"
    'EventName="Test Event"\r\n')


class TrackAuditHarnessTest(unittest.TestCase):
    def test_rf1_harness_uses_current_flat_package_with_texture_resolution(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            td = Path(td)
            location = td / "GameData" / "Locations" / "Essington"
            layout = location / "Essington_Long"
            layout.mkdir(parents=True)
            (layout / "ESSINGTON_LONG.AIW").write_text(AIW, encoding="latin-1")

            def build(location_arg, layout_arg, target_arg, **kwargs):
                self.assertEqual(location_arg, location)
                self.assertEqual(layout_arg, layout)
                self.assertTrue(kwargs["resolve_textures"])
                self.assertEqual(kwargs["texture_source_roots"],
                                 [location.parent, td / "GameData" / "Vehicles"])
                (target_arg / "ESSINGTON_LONG.trk").write_text(TRK,
                                                               encoding="latin-1")
                return {"mas": {"Essington_Long.mas": {
                    "converted": 2, "copied": 1, "failed": 0, "written": 3}}}

            with (mock.patch("track_to_gtr2.build", side_effect=build) as builder,
                  mock.patch.object(harness.package_report, "audit_package",
                                    return_value={"trks": 1, "problem_count": 0}) as audit,
                  mock.patch.object(harness.delta_report, "analyze_pair",
                                    return_value={"status": "clean"}) as delta):
                result = harness.run_case(
                    "rf1", "Essington_Long", converter="rf1", source=layout,
                    layout=layout, scratch_root=td / "scratch",
                    full_material_closure=True)
            self.assertEqual(result["status"], "clean")
            self.assertEqual(result["conversion"]["meshes_converted"], 2)
            self.assertEqual(result["conversion"]["failed_members"], 0)
            self.assertEqual(builder.call_count, 1)
            self.assertEqual(audit.call_args.args[0], Path(result["output_root"]))
            self.assertIsNone(audit.call_args.kwargs["content_dir"])
            self.assertTrue(audit.call_args.kwargs["full_material_closure"])
            self.assertEqual(delta.call_args.args[2], layout)

    def _fixture(self, td: Path):
        src = td / "source"
        src.mkdir()
        (src / "Track.trk").write_text(TRK, encoding="latin-1")
        (src / "Track.AIW").write_text(AIW, encoding="latin-1")
        (src / "Track.gdb").write_text(GDB, encoding="latin-1")
        pkg = td / "Track"
        pkg.mkdir()
        mas_tool.write_archive(
            pkg / "Track.gtr",
            [mas_tool.Entry(name="body.gmt", offset=0, size=4,
                            zsize=0, data=b"GMT!")],
            mas_type=0)
        for name in ("Track.trk", "Track.AIW", "Track.gdb"):
            shutil.copyfile(src / name, pkg / name)
        return src, pkg

    def test_existing_case_reports_clean_and_cli_writes_json(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            td = Path(td)
            src, pkg = self._fixture(td)
            res = harness.run_case(
                "rf1", "TestTrack", converter="existing",
                source=src, package=pkg, sample_gmt=0)
            self.assertEqual(res["status"], "clean")
            self.assertEqual(res["audit"]["problem_count"], 0)
            self.assertEqual(res["audit"]["trks"], 1)
            self.assertEqual(res["metadata_delta"]["status"], "clean")
            self.assertIsNone(res["scratch_kept"])
            report_path = td / "report.json"
            rc = harness.main([
                "--family", "rf1", "--converter", "existing",
                "--name", "TestTrack", "--source", str(src),
                "--package", str(pkg), "--sample-gmt", "0",
                "--report", str(report_path)])
            self.assertEqual(rc, 0)
            saved = json.loads(report_path.read_text())
            self.assertEqual(saved["status"], "clean")
            self.assertEqual(saved["audit"]["trk_refs"], 1)

    def test_full_material_closure_option_reaches_package_audit(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            td = Path(td)
            src, pkg = self._fixture(td)
            with mock.patch.object(
                    harness.package_report, "audit_package",
                    wraps=harness.package_report.audit_package) as audit:
                result = harness.run_case(
                    "rf1", "TestTrack", converter="existing",
                    source=src, package=pkg, sample_gmt=0,
                    full_material_closure=True)
            self.assertTrue(audit.call_args.kwargs["full_material_closure"])
            self.assertEqual(result["audit"]["material_closure"]["mode"], "full")

    def test_incomplete_full_material_closure_sets_review_status(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            td = Path(td)
            _, pkg = self._fixture(td)
            with mock.patch.object(
                    harness.package_report, "audit_package",
                    return_value={"material_closure": {"clean": False}}):
                result = harness.run_case(
                    "rf1", "TestTrack", converter="existing", package=pkg,
                    full_material_closure=True)
            self.assertEqual(result["status"], "review")

    def test_empty_trk_scene_marks_case_problems(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            td = Path(td)
            src, pkg = self._fixture(td)
            (pkg / "Track.trk").write_text(
                "CUBEASF\r\nSearchPath=.\r\nMASFile=Track.gtr\r\n",
                encoding="latin-1")
            res = harness.run_case(
                "gsc", "EmptyScene", converter="existing",
                source=src, package=pkg, sample_gmt=0)
            self.assertEqual(res["status"], "problems")
            self.assertEqual(res["audit"]["problem_count"], 1)
            self.assertEqual(res["audit"]["problems"]["trk_scene_problems"], 1)
            self.assertTrue(res["audit"]["trk_scene_problems"])

    def test_conversion_member_failures_require_review(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            td = Path(td)
            src, _pkg = self._fixture(td)
            clean_audit = {
                "trks": 1, "trk_refs": 1, "trk_searchpaths": 1,
                "trk_mesh_refs": 0, "missing_mas": [],
                "missing_trk_meshes": [], "trk_scene_problems": [],
                "aiw_files": 0, "aiw_problems": [],
                "aiw_total_waypoints": 0, "aiw_grid_entries": 0,
                "gdb_files": 0, "gdb_problems": [], "gdb_metadata": [],
                "gmt_sampled": 0, "gmt_parse_errors": [],
                "material_warnings": 0, "hat_problems": [],
                "texture_refs_sampled": 0, "resolved_texture_refs": 0,
                "unresolved_texture_names": [],
            }
            with mock.patch.object(
                    harness, "_run_converter", return_value={
                        "mas": {"Track.mas": {"converted": 1,
                                                "failed": 2,
                                                "written": 1}},
                        "unresolved_mas": [],
                    }), \
                 mock.patch.object(
                     harness.package_report, "audit_package",
                     return_value=clean_audit), \
                 mock.patch.object(
                     harness.delta_report, "analyze_pair",
                     return_value={"status": "clean"}):
                result = harness.run_case(
                    "gsc", "FailedMembers", converter="gsc",
                    source=src, layout=src, sample_gmt=0)
            self.assertEqual(result["conversion_failure_count"], 2)
            self.assertEqual(result["audit"]["problem_count"], 0)
            self.assertEqual(result["status"], "review")

    def test_formula_truck_converter_alias_uses_gsc_build(self):
        self.assertIn("formula_truck", harness.CONVERTERS)
        src = Path("/tmp/source")
        layout = src / "CampoGrande"
        target = Path("/tmp/target")
        with mock.patch("track_to_gtr2.build", return_value={
                "mas": {"A.mas": {"converted": 2, "copied": 1,
                                    "failed": 0, "written": 3}},
                "unresolved_mas": [], "trk": "Track.trk",
                "trk_variants": ["Track.trk", "TrackNight.trk"],
                "trk_source": "embedded_scn",
                "scn_source": "embedded:FTruck.exe:Track.scn"}) as build:
            result = harness._run_converter(
                "formula_truck", src, layout, target, limit=2, jobs=4,
                content_dir=Path("/tmp/content"), name="Track")
        build.assert_called_once_with(
            src, layout, target, limit=2, jobs=4,
            content_dir=Path("/tmp/content"), name="Track")
        summary = harness._conversion_summary("formula_truck", result)
        self.assertEqual(summary["meshes_converted"], 2)
        self.assertEqual(summary["copied_members"], 1)
        self.assertEqual(summary["trk_source"], "embedded_scn")
        self.assertEqual(summary["trk_variants"],
                         ["Track.trk", "TrackNight.trk"])

    def test_conversion_summary_bmw_and_scgt(self):
        scgt = harness._conversion_summary("scgt", {
            "archives": {"A.mas": {"converted": 2, "copied": 1, "failed": 0}},
            "trk_adaptation": {"instances_emitted": 3,
                               "instances_omitted_unresolved_objfile": 1,
                               "instances_skipped_nonzero_transform": 0},
            "skipped_shared_archives": ["cdb.mas"],
            "trk": "T.trk", "gdb": {"file": "T.gdb"}, "errors": [],
            "aiw": {"status": "blocked_old_schema"},
        })
        self.assertEqual(scgt["meshes_converted"], 2)
        self.assertEqual(scgt["copied"], 1)
        self.assertEqual(scgt["instances_emitted"], 3)
        self.assertEqual(scgt["instances_omitted_unresolved_objfile"], 1)
        self.assertEqual(scgt["aiw_status"], "blocked_old_schema")
        bmw = harness._conversion_summary("bmw", {
            "archives": 7, "trk": 2, "trk_converted": 2, "copy": 16,
            "validation": {"ok": True, "problem_count": 0, "problems": []},
        })
        self.assertEqual(bmw["trk_converted"], 2)
        self.assertTrue(bmw["validation_ok"])

    def test_conversion_summary_rar_f1c_nt2004(self):
        rep = harness._conversion_summary("f1c", {
            "mas": {"A.mas": {"converted": 2, "failed": 0, "written": 3}},
            "unresolved_mas": [], "trk_source": "scn",
            "scn_source": "A.SCN", "trk": "A.trk",
            "configs": ["A.gdb", "A.AIW"],
            "parent_config_fallbacks": [],
            "config_archive": {"files": 10, "bytes": 100},
        })
        self.assertEqual(rep["mas_archives"], 1)
        self.assertEqual(rep["meshes_converted"], 2)
        self.assertEqual(rep["written_members"], 3)
        self.assertEqual(rep["scn_source"], "A.SCN")
        self.assertEqual(rep["config_archive"]["files"], 10)

    def test_rar_converter_uses_archive_overlay_and_delta_source(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            td = Path(td)
            scratch = td / "scratch"
            scratch.mkdir()
            media = td / "Tracks"
            (media / "Loc" / "RunA").mkdir(parents=True)
            cfg = td / "cfg_src"
            (cfg / "Loc" / "RunA").mkdir(parents=True)
            (cfg / "Loc" / "RunA" / "RunA.SCN").write_text(
                "CUBEASF\r\n", encoding="latin-1")
            info = {"archive": str(td / "main.dmp"),
                    "archive_sha256": "abc", "rel_prefix": "Tracks",
                    "pattern": "Tracks/*", "files": 3, "bytes": 30,
                    "extracted_family_root": str(cfg)}

            def fake_extract(archive, prefix, dest):
                shutil.copytree(cfg, Path(dest) / "Tracks")
                out = dict(info)
                out["extracted_family_root"] = str(Path(dest) / "Tracks")
                return out

            captured = {}

            def fake_build(loc, layout, target, **kwargs):
                captured.update({"loc": loc, "layout": layout,
                                 "target": target, **kwargs})
                (target / "RunA.trk").write_text(
                    "CUBEASF\r\n", encoding="latin-1")
                return {
                    "trk": "RunA.trk", "trk_source": "scn",
                    "scn_source": "RunA.SCN",
                    "configs": ["RunA.gdb"],
                    "parent_config_fallbacks": [],
                    "unresolved_mas": [],
                    "mas": {"A.mas": {"converted": 1, "failed": 0,
                                      "written": 1}}}

            def fake_audit(package, **kwargs):
                return {
                    "trks": 1, "trk_refs": 1, "trk_searchpaths": 2,
                    "trk_mesh_refs": 1, "missing_mas": [],
                    "missing_trk_meshes": [], "aiw_files": 1,
                    "aiw_problems": [], "aiw_total_waypoints": 1,
                    "aiw_grid_entries": 1, "gdb_files": 1,
                    "gdb_problems": [], "gdb_metadata": [],
                    "gmt_sampled": 1, "gmt_parse_errors": [],
                    "material_warnings": 0, "hat_problems": [],
                    "texture_refs_sampled": 4,
                    "resolved_texture_refs": 3,
                    "unresolved_texture_names": ["missing.dds"]}

            delta_calls = []

            def fake_delta(family, name, source_dir, converted_dir):
                delta_calls.append((family, name, str(source_dir),
                                    str(converted_dir)))
                return {"status": "clean", "unexplained_drops": {
                    "aiw": [], "gdb": [], "trk": []}}

            with mock.patch.object(
                    harness, "_run_converter", return_value={
                        "trk": "RunA.trk", "trk_source": "scn",
                        "scn_source": "RunA.SCN",
                        "configs": ["RunA.gdb"],
                        "parent_config_fallbacks": [],
                        "unresolved_mas": [],
                        "mas": {"A.mas": {"converted": 1, "failed": 0,
                                          "written": 1}},
                        "config_archive": info,
                        "_config_source_layout": str(cfg / "Loc" / "RunA"),
                    }), \
                 mock.patch.object(
                     harness.package_report, "audit_package",
                     side_effect=fake_audit), \
                 mock.patch.object(
                     harness.delta_report, "analyze_pair",
                     side_effect=fake_delta):
                res = harness.run_case(
                    "f1c", "RunA", converter="f1c",
                    source=media, layout="Loc/RunA", sample_gmt=1,
                    scratch_root=scratch)
            self.assertEqual(res["status"], "clean", res["error"])
            self.assertEqual(len(delta_calls), 1)
            self.assertEqual(delta_calls[0][2], str(cfg / "Loc" / "RunA"))
            self.assertEqual(res["audit"]["texture_refs_sampled"], 4)
            self.assertEqual(res["audit"]["resolved_texture_refs"], 3)
            self.assertEqual(res["audit"]["unresolved_texture_names"],
                             ["missing.dds"])

    def test_scgt_converter_case_real_corpus(self):
        from corpus_paths import CORPUS_ROOT
        root = CORPUS_ROOT / "SportsCarGtUsa"
        if not (root / "dat/Scene.mas").is_file():
            self.skipTest("SportsCarGtUsa track corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            scratch = Path(td) / "scratch"
            scratch.mkdir()
            res = harness.run_case(
                "scgt", "ATLN1", converter="scgt", source=root,
                layout="ATLN1.SCN", sample_gmt=2, scratch_root=scratch)
            self.assertEqual(res["status"], "clean", res["error"])
            self.assertEqual(res["conversion"]["meshes_converted"], 465)
            self.assertEqual(res["conversion"]["instances_emitted"], 257)
            self.assertEqual(res["conversion"]["aiw_status"],
                             "blocked_old_schema")
            # skybox normalization adds skybox mesh refs
            self.assertEqual(res["audit"]["trk_mesh_refs"], 267)
            self.assertEqual(res["audit"]["gmt_sampled"], 2)
            self.assertEqual(res["audit"]["problem_count"], 0)
            self.assertIn("texture_refs_sampled", res["audit"])
            self.assertIn("resolved_texture_refs", res["audit"])
            self.assertIn("unresolved_texture_names", res["audit"])
            self.assertIsNone(res["metadata_delta"])
            self.assertIsNone(res["scratch_kept"])
            self.assertFalse(Path(res["package"]).exists())

    def test_loose_nested_mesh_file_resolves(self):
        import track_package_report as reporter
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = Path(td) / "LooseTrack"
            (pkg / "Models").mkdir(parents=True)
            (pkg / "Models" / "body.gmt").write_bytes(b"GMT!")
            (pkg / "Track.trk").write_text(
                "CUBEASF\r\nSearchPath=.\r\n MeshFile=body.gmt\r\n",
                encoding="latin-1")
            res = reporter.audit_package(pkg, sample_gmt=0)
            self.assertEqual(res["trk_mesh_refs"], 1)
            self.assertEqual(res["missing_trk_meshes"], [])
            res2 = reporter.audit_package(
                Path(td), content_dir=pkg, sample_gmt=0)
            self.assertEqual(res2["trks"], 0)

    def test_converter_scratch_cleanup_and_keep(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            td = Path(td)
            src, pkg = self._fixture(td)
            layout = td / "layout"
            layout.mkdir()
            for name in ("Track.trk", "Track.AIW", "Track.gdb"):
                shutil.copyfile(src / name, layout / name)
            scratch = td / "scratch"
            scratch.mkdir()

            def fake_convert(converter, source, layout_arg, target, **kw):
                shutil.copytree(pkg, target, dirs_exist_ok=True)
                return {
                    "mas": {"Track.gtr": {
                        "converted": 1, "failed": 0, "written": 1}},
                    "unresolved_mas": [], "trk_source": "scn",
                    "trk": "Track.trk",
                }

            with mock.patch.object(
                    harness, "_run_converter", side_effect=fake_convert):
                res = harness.run_case(
                    "gsc", "Track", converter="gsc",
                    source=src, layout=layout, sample_gmt=0,
                    scratch_root=scratch)
            self.assertEqual(res["status"], "clean")
            self.assertEqual(res["conversion"]["meshes_converted"], 1)
            self.assertFalse(Path(res["package"]).exists())
            self.assertIsNone(res["scratch_kept"])

            with mock.patch.object(
                    harness, "_run_converter", side_effect=fake_convert):
                kept = harness.run_case(
                    "gsc", "Track", converter="gsc",
                    source=src, layout=layout, sample_gmt=0,
                    scratch_root=scratch, keep=True)
            self.assertTrue(Path(kept["package"]).is_dir())
            self.assertEqual(kept["scratch_kept"],
                             str(Path(kept["package"]).parent))


if __name__ == "__main__":
    unittest.main()
