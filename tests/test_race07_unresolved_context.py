"""Quick-tier tests for Race07 material-aware unresolved context reports."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import race07_unresolved_context as ruc  # noqa: E402
import race07_to_gtr2 as race07  # noqa: E402


class Race07UnresolvedContextTest(unittest.TestCase):
    def test_contexts_from_gmt_records_material_and_stage(self):
        raw = b"\x00BH_ASPHALT_A.DDS\x00BH_ASPHALT_A_S.DDS\x00"
        mat = SimpleNamespace(
            name="ROAD_001_2", shader="L0DIFFUSET0T1",
            strings=["ROAD_001_2", "L0DIFFUSET0T1", "BH_ASPHALT_A.DDS"],
            stages=[SimpleNamespace(
                name="L0DIFFUSET0T1",
                strings=["BH_ASPHALT_A.DDS", "BH_ASPHALT_A_S.DDS"])])
        gmt = SimpleNamespace(materials=[mat])
        ctx = ruc.contexts_from_gmt(
            gmt, raw, "TRACK06.GMT",
            refs={"bh_asphalt_a.dds", "bh_asphalt_a_s.dds"})
        rows = ctx["bh_asphalt_a.dds"]
        self.assertEqual(len(rows), 2)  # deduped material+stage occurrence
        self.assertEqual({r["gmt"] for r in rows}, {"TRACK06.GMT"})
        self.assertEqual({r["shader"] for r in rows}, {"L0DIFFUSET0T1"})
        self.assertEqual({r["stage"] for r in rows}, {None, "L0DIFFUSET0T1"})
        self.assertIn("bh_asphalt_a_s.dds", ctx)

    def test_split_artifact_is_rejected(self):
        raw = b"\x00SOMEGENERAL_S.DDS\x00"
        mat = SimpleNamespace(
            name="M", shader="L0",
            strings=["_S.DDS", "GENERAL_S.DDS"], stages=[])
        ctx = ruc.contexts_from_gmt(
            SimpleNamespace(materials=[mat]), raw, "X.GMT")
        self.assertNotIn("_s.dds", ctx)

    def test_classify_ref_unique_and_ambiguous(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            (root / "A").mkdir()
            (root / "B").mkdir()
            (root / "A" / "TEX.DDS").write_bytes(b"one")
            (root / "B" / "TEX.DDS").write_bytes(b"two")
            (root / "A" / "SAME.DDS").write_bytes(b"same")
            (root / "B" / "SAME.DDS").write_bytes(b"same")
            idx = ruc.build_image_index(root)
            c1 = ruc.classify_ref("missing.dds", idx)
            self.assertEqual(c1["classification"], "missing_source")
            c2 = ruc.classify_ref("same.dds", idx)
            self.assertEqual(c2["classification"],
                             "source_present_unique_payload")
            self.assertEqual(c2["distinct_payloads"], 1)
            c3 = ruc.classify_ref("tex.dds", idx)
            self.assertEqual(c3["classification"],
                             "ambiguous_source_multiple_payloads")
            self.assertEqual(c3["distinct_payloads"], 2)

    def test_build_report_scans_unhinted_local_gmt(self):
        import gmt_format
        template = race07._find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        g = gmt_format.parse_gmt("x.gmt", data=template)
        refs = [s for m in g.materials for s in m.strings
                if s.upper().endswith((".DDS", ".TGA"))]
        if not refs:
            self.skipTest("no image material reference in template")
        ref = refs[0].replace("\\", "/").split("/")[-1].lower()
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            loc = root / "Locations"
            track = loc / "TinyTrack"
            (track / "MODELS").mkdir(parents=True)
            (track / "MODELS" / "mesh.gmt").write_bytes(template)
            conv = {"results": [{
                "key": "track:TinyTrack",
                "report": {"unresolved_refs": [ref],
                           "resolved_mesh_refs": []}}]}
            conv_path = root / "conversion-report.json"
            conv_path.write_text(json.dumps(conv))
            rep = ruc.build_report(conv_path, loc, scan_unhinted=True)
            row = rep["refs"][ref]
            self.assertEqual(row["instances"], 1)
            self.assertEqual(row["material_context"]["context_count"], 1)
            self.assertEqual(row["material_context"]["gmts"], ["mesh.gmt"])
            self.assertEqual(row["classification"], "missing_source")

    def test_collect_texture_refs_records_contexts(self):
        raw = b"\x00TEX_ONE.DDS\x00"
        mat = SimpleNamespace(
            name="ROAD_001", shader="L0DIFFUSET0",
            strings=["ROAD_001", "TEX_ONE.DDS"],
            stages=[SimpleNamespace(name="Stage0", strings=["TEX_ONE.DDS"])])
        fake = SimpleNamespace(materials=[mat])
        orig = race07.parse_gmt
        race07.parse_gmt = lambda n, data=None: fake
        try:
            out, ctx = set(), {}
            race07._collect_texture_refs(raw, "M.GMT", out, contexts=ctx,
                                         source="/tmp/M.GMT")
        finally:
            race07.parse_gmt = orig
        self.assertIn("tex_one.dds", out)
        self.assertEqual(len(ctx["tex_one.dds"]), 2)
        self.assertEqual(ctx["tex_one.dds"][0]["gmt"], "M.GMT")
        self.assertEqual(ctx["tex_one.dds"][0]["source"], "/tmp/M.GMT")
        self.assertEqual(ctx["tex_one.dds"][0]["shader"], "L0DIFFUSET0")

    def test_convert_track_reports_unresolved_context(self):
        import gmt_format
        import mas_tool
        template = race07._find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        g = gmt_format.parse_gmt("x.gmt", data=template)
        refs = [s for m in g.materials for s in m.strings
                if s.upper().endswith((".DDS", ".TGA"))]
        if not refs:
            self.skipTest("no image material reference in template")
        ref = refs[0].replace("\\", "/").split("/")[-1].lower()
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            src = root / "source" / "TinyMissing"
            (src / "Models").mkdir(parents=True)
            (src / "Models" / "mesh.gmt").write_bytes(template)
            (src / "TinyMissing.trk").write_bytes(
                b"CUBEASF\r\n\r\nSearchPath=GAMEDATA\\LOCATIONS\\TinyMissing\r\n")
            dst = root / "converted"
            report = race07.convert_track(
                src, dst, template=template, target_index=False)
            self.assertIn(ref, report["unresolved_refs"])
            summary = report["unresolved_ref_context_summary"][ref]
            self.assertGreaterEqual(summary["context_count"], 1)
            self.assertIn("mesh.gmt", summary["gmts"])
            self.assertTrue(report["unresolved_ref_contexts"][ref])

    def test_summarize_contexts_compact(self):
        s = ruc.summarize_contexts([
            {"gmt": "A.GMT", "material": "M", "shader": "L0DIFFUSET0",
             "string": "TEX.DDS"},
            {"gmt": "B.GMT", "material": "M2", "shader": "L1USEVERTEXONLY",
             "string": "TEX.DDS"}])
        self.assertEqual(s["context_count"], 2)
        self.assertEqual(s["gmts"], ["A.GMT", "B.GMT"])
        self.assertEqual(s["shaders"], ["L0DIFFUSET0", "L1USEVERTEXONLY"])
        self.assertEqual(s["matched_strings"], ["TEX.DDS"])


if __name__ == "__main__":
    unittest.main()
