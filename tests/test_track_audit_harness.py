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
            self.assertEqual(res["audit"]["trk_mesh_refs"], 257)
            self.assertEqual(res["audit"]["gmt_sampled"], 2)
            self.assertEqual(res["audit"]["problem_count"], 0)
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
