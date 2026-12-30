"""Track-package run verifier (normal tier).

Builds a tiny run directory with one archive and a report, and checks that
written-vs-disk mismatches are detected for both report shapes.
"""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import mas_tool  # noqa: E402
import track_package_report as reporter  # noqa: E402


def _archive(path: Path, members: int) -> None:
    entries = [mas_tool.Entry(name=f"M{i}.GMT", offset=0, size=4, zsize=0,
                              data=b"abcd") for i in range(members)]
    mas_tool.write_archive(path, entries, mas_type=0)


class TrackPackageReportTest(unittest.TestCase):
    def _run(self, run_dir: Path) -> tuple[int, str]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = reporter.main(["track_package_report.py", str(run_dir)])
        return code, buf.getvalue()

    def test_nested_shape_match_and_mismatch(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            run = Path(td)
            pkg = run / "Track_A"
            pkg.mkdir()
            _archive(pkg / "Track.gtr", 2)
            (run / "Track_A.json").write_text(json.dumps(
                {"location": "Track", "layout": "A",
                 "mas": {"Track.MAS": {"converted": 2, "written": 2}}}))
            code, out = self._run(run)
            self.assertEqual(code, 0, out)
            self.assertIn("match archive members", out)
            (run / "Track_A.json").write_text(json.dumps(
                {"location": "Track", "layout": "A",
                 "mas": {"Track.MAS": {"converted": 3, "written": 3}}}))
            code, out = self._run(run)
            self.assertEqual(code, 1, out)
            self.assertIn("MISMATCH", out)

    def test_flat_shape(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            run = Path(td)
            pkg = run / "L"
            pkg.mkdir()
            _archive(pkg / "L.gtr", 1)
            (run / "L.json").write_text(json.dumps(
                {"location": "L", "layout": "L", "gmt_converted": 1,
                 "gmt_failed": 0, "copied": 0}))
            code, out = self._run(run)
            self.assertEqual(code, 0, out)


    def test_audit_package_flags_missing_and_allows_shared_names(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = Path(td) / "Track_A"
            pkg.mkdir()
            _archive(pkg / "Track.GTR", 1)
            (pkg / "Track.trk").write_text(
                "CUBEASF\r\n"
                "MASFile=track.gtr\r\n"
                "MASFile=Track.gtr // comment\r\n"
                "MASFile=Misc.gtr\r\n"
                "MASFile=TeamMaps2.gtr\r\n"
                "MASFile=Skies_central.gtr\r\n"
                "MASFile=Missing.gtr\r\n"
                "  MeshFile=M0.GMT\r\n", encoding="latin-1")
            res = reporter.audit_package(pkg, sample_gmt=1)
            self.assertIn("missing.gtr", res["missing_mas"])
            self.assertNotIn("misc.gtr", res["missing_mas"])
            self.assertNotIn("teammaps2.gtr", res["missing_mas"])
            self.assertNotIn("skies_central.gtr", res["missing_mas"])
            self.assertNotIn("track.gtr", res["missing_mas"])
            self.assertEqual(res["trk_refs"], 6)
            self.assertEqual(res["trk_scene_problems"], [])
            # Adding the missing archive resolves the audit.
            _archive(pkg / "missing.GTR", 1)
            res2 = reporter.audit_package(pkg, sample_gmt=1)
            self.assertEqual(res2["missing_mas"], [])
            code = reporter.main(["track_package_report.py", str(Path(td)),
                                  "--audit"])
            self.assertEqual(code, 0)

    def test_empty_trk_scene_is_reported_as_problem(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = Path(td) / "EmptyScene"
            pkg.mkdir()
            _archive(pkg / "Track.gtr", 1)
            (pkg / "Track.trk").write_text(
                "CUBEASF\r\nSearchPath=.\r\nMASFile=Track.gtr\r\n",
                encoding="latin-1")
            res = reporter.audit_package(pkg, sample_gmt=0)
            self.assertEqual(res["trks"], 1)
            self.assertEqual(res["trk_mesh_refs"], 0)
            self.assertTrue(res["trk_scene_problems"])
            self.assertIn("no MeshFile scene references",
                          res["trk_scene_problems"][0])
            code = reporter.main(["track_package_report.py", str(Path(td)),
                                  "--audit"])
            self.assertEqual(code, 1)

    def test_audit_package_content_dir_resolves_shared_archives(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            content = root / "content"
            pkg = root / "Track_B"
            content.mkdir(); pkg.mkdir()
            _archive(content / "SharedMesh.gtr", 1)
            (pkg / "Track.trk").write_text("MASFile=SharedMesh.gtr\r\n",
                                           encoding="latin-1")
            res = reporter.audit_package(pkg, content_dir=content,
                                         sample_gmt=1)
            self.assertEqual(res["missing_mas"], [])

    def test_strict_mounted_closure_isolates_sibling_trks(self):
        from tests.test_track_material_closure import _gmt, _write_archive

        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = Path(td) / "Track"
            pkg.mkdir()
            mesh = _gmt([("M", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                          ("ONLY_B.DDS",), b"")])
            _write_archive(pkg / "Mesh.gtr", {"M.gmt": mesh})
            _write_archive(pkg / "Textures.gtr", {"ONLY_B.DDS": b"texture"})
            (pkg / "A.trk").write_text(
                "SearchPath=.\nMASFile=Mesh.gtr\nMeshFile=M.gmt\n",
                encoding="latin-1")
            (pkg / "B.trk").write_text(
                "SearchPath=.\nMASFile=Mesh.gtr\nMASFile=Textures.gtr\n"
                "MeshFile=M.gmt\n", encoding="latin-1")
            legacy = reporter.audit_package(
                pkg, sample_gmt=0, full_material_closure=True)
            result = reporter.audit_package(
                pkg, sample_gmt=0, full_material_closure=True,
                strict_mounted_closure=True)
            self.assertEqual(result["material_closure"], legacy["material_closure"])
            strict = result["mounted_material_closure"]
            self.assertEqual(strict["active_texture_refs"], 2)
            self.assertEqual(strict["resolved_active_texture_refs"], 1)
            layouts = {r["trk"]: r for r in strict["layouts"]}
            self.assertEqual(layouts["A.trk"]["unmounted_only_names"],
                             {"only_b.dds": 1})
            self.assertEqual(layouts["B.trk"]["unmounted_only_names"], {})

    def test_strict_mounted_closure_counts_stock_shared_mesh(self):
        import track_material_closure as tmc
        from tests.test_track_material_closure import _gmt, _write_archive

        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = root / "Track"
            pkg.mkdir()
            stock = root / "Shared"
            stock.mkdir()
            mesh = _gmt([("M", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                          ("PRESENT.DDS",), b"")])
            _write_archive(pkg / "Mesh.gtr", {"M.gmt": mesh,
                                                "PRESENT.DDS": b"image"})
            _write_archive(stock / "Skies_Central.gtr", {"DAY.GMT": b"stock"})
            (pkg / "A.trk").write_text(
                "MASFile=Mesh.gtr\nMASFile=skies_central.gtr\n"
                "MeshFile=M.gmt\nMeshFile=day.gmt\n", encoding="latin-1")
            with mock.patch.object(tmc, "_stock_shared_dir", return_value=stock):
                result = reporter.audit_package(
                    pkg, sample_gmt=0, strict_mounted_closure=True)
            mc = result['mounted_material_closure']['layouts'][0]['strict']
            self.assertEqual(mc['shared_stock_meshes'], ['day.gmt'])
            self.assertEqual(mc['missing_referenced_gmts'], [])
            self.assertEqual(mc['resolved_active_texture_refs'], 1)

    def test_strict_duplicate_gmt_requires_identical_converted_bytes(self):
        from tests.test_track_material_closure import _gmt, _write_archive

        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = Path(td) / "Track"
            pkg.mkdir()
            common = ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0")
            same = _gmt([("M", common, ("PRESENT.DDS",), b"")])
            different = _gmt([("M", common, ("ABSENT.DDS",), b"")])
            _write_archive(pkg / "A.gtr", {"M.gmt": same,
                                             "PRESENT.DDS": b"image"})
            _write_archive(pkg / "B.gtr", {"M.gmt": same})
            (pkg / "Track.trk").write_text(
                "MASFile=A.gtr\nMASFile=B.gtr\nMeshFile=M.gmt\n",
                encoding="latin-1")
            equal = reporter.audit_package(
                pkg, sample_gmt=0, strict_mounted_closure=True)
            layout = equal['mounted_material_closure']['layouts'][0]
            self.assertEqual(layout['ambiguous_gmt_members'], [])
            self.assertEqual(layout['strict']['resolved_active_texture_refs'], 1)
            _write_archive(pkg / "B.gtr", {"M.gmt": different})
            divergent = reporter.audit_package(
                pkg, sample_gmt=0, strict_mounted_closure=True)
            layout = divergent['mounted_material_closure']['layouts'][0]
            self.assertEqual(layout['ambiguous_gmt_members'], ['m.gmt'])
            self.assertEqual(layout['strict']['missing_referenced_gmts'],
                             ['m.gmt'])
            self.assertEqual(layout['strict']['active_texture_refs'], 0)
            _write_archive(pkg / "B.gtr", {"M.gmt": b""})
            empty = reporter.audit_package(
                pkg, sample_gmt=0, strict_mounted_closure=True)
            layout = empty['mounted_material_closure']['layouts'][0]
            self.assertEqual(layout['ambiguous_gmt_members'], ['m.gmt'])
            self.assertEqual(layout['strict']['active_texture_refs'], 0)

if __name__ == "__main__":
    unittest.main()
