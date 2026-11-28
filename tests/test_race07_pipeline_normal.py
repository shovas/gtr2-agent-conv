"""Real-corpus Race07 -> GTR2 track-tree conversion (normal tier)."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import mas_tool  # noqa: E402
import race07_to_gtr2 as pipeline  # noqa: E402

SOURCE_ROOT = ROOT.parent / "Race07Complete" / "GameData" / "Locations"


class Race07PipelineNormalTest(unittest.TestCase):
    def _convert(self, name):
        source = SOURCE_ROOT / name
        if not source.is_dir():
            self.skipTest(f"Race07 track {name} not present")
        outdir = Path(tempfile.mkdtemp(dir="/tmp/opencode")) / name
        report = pipeline.convert_track(source, outdir)
        self.assertNotIn("error", report, report)
        return outdir, report

    def test_macau2008_encrypted_content(self):
        """JCA-wrapped TRK/GDB/CAM and DDS textures become plaintext."""
        outdir, report = self._convert("Macau_2008")
        self.assertEqual(report["meshes"], 39)
        self.assertEqual(report["failed_meshes"], [])
        result = pipeline.validate_output(outdir)
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual(result["gmt_count"], 39)
        mtype, entries = mas_tool.read_archive(outdir / "Macau_2008.gtr")
        self.assertEqual(mtype, 0)
        dds = [e for e in entries if e.name.lower().endswith(".dds")]
        self.assertGreater(len(dds), 0)
        for e in dds:
            self.assertEqual(e.data[:4], b"DDS ", e.name)
        for ext in (".trk", ".gdb", ".cam"):
            p = next(outdir.glob("*"+ext))
            self.assertNotEqual(p.read_bytes()[:4], b"\x0f\xb1\xff\xff", p.name)

    def test_shared_corpus_fallback(self):
        """Uniquely-identifiable textures from other DLC tracks are recovered."""
        outdir, report = self._convert("Chayka")
        sources = {item["ref"] for item in report["resolved_corpus"]}
        self.assertIn("build_05_wall.dds", sources)
        self.assertNotIn("01.dds", sources)  # ambiguous basename stays unresolved
        result = pipeline.validate_output(outdir)
        self.assertTrue(result["ok"], result["errors"])

    def test_marrakech_racegmt_conversion(self):
        """DLC RaceGMT meshes are converted and shared refs resolved."""
        outdir, report = self._convert("Marrakech")
        self.assertEqual(report["meshes"], 1339)
        self.assertEqual(report["converted_racegmt"], 65)
        self.assertEqual(report["failed_meshes"], [])
        self.assertGreater(len(report["resolved_shared"]), 0)
        result = pipeline.validate_output(outdir)
        self.assertTrue(result["ok"], result["errors"])


if __name__ == "__main__":
    unittest.main()
