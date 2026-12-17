"""Real-corpus Race07 -> GTR2 track-tree conversion (normal tier)."""
import sys
import os
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import mas_tool  # noqa: E402
import race07_to_gtr2 as pipeline  # noqa: E402

SOURCE_ROOT = CORPUS_ROOT / "Race07Complete" / "GameData" / "Locations"


class Race07PipelineNormalTest(unittest.TestCase):
    def _temp_parent(self):
        parent = Path(tempfile.mkdtemp(dir=os.environ.get("TMPDIR") or "/tmp"))
        self.addCleanup(shutil.rmtree, parent, ignore_errors=True)
        return parent

    def _convert(self, name):
        source = SOURCE_ROOT / name
        if not source.is_dir():
            self.skipTest(f"Race07 track {name} not present")
        outdir = self._temp_parent() / name
        report = pipeline.convert_track(source, outdir)
        self.assertNotIn("error", report, report)
        return outdir, report

    def test_macau2008_encrypted_content(self):
        """JCA-wrapped TRK/GDB/CAM and DDS textures become plaintext."""
        outdir, report = self._convert("Macau_2008")
        # 39 in-tree meshes + shared .scn/.trk refs now resolved from
        # SearchPath folders (previously dropped, breaking track load).
        self.assertEqual(report["meshes"], 1081)
        self.assertEqual(report["failed_meshes"], [])
        result = pipeline.validate_output(outdir)
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual(result["gmt_count"], 1081)
        mtype, entries = mas_tool.read_archive(outdir / "Macau_2008.gtr")
        self.assertEqual(mtype, 0)
        dds = [e for e in entries if e.name.lower().endswith(".dds")]
        self.assertGreater(len(dds), 0)
        for e in dds:
            self.assertEqual(e.data[:4], b"DDS ", e.name)
        for ext in (".trk", ".gdb", ".cam"):
            p = next(outdir.glob("*"+ext))
            self.assertNotEqual(p.read_bytes()[:4], b"\x0f\xb1\xff\xff", p.name)

    def test_gtr2_semantic_adaptation(self):
        """GTR2-only AIW/GDB keys and ANI blocks are added from templates."""
        outdir, report = self._convert("Macau_2008")
        self.assertIn(".aiw", report["adapted"])
        self.assertIn(".gdb", report["adapted"])
        self.assertEqual(report["adapted"][".aiw"]["keys_applied"], 2)
        self.assertEqual(report["adapted"][".gdb"]["keys_applied"], 15)

        import gtl_to_gtr2 as gtl
        known = {p.name.lower() for p in outdir.rglob("*")
                 if p.is_file() and p.suffix.lower() == ".gtr"}
        for p in (CORPUS_ROOT / "GTR2Steam" / "GameData").rglob("*"):
            if p.is_file() and p.suffix.lower() == ".gtr":
                known.add(p.name.lower())
        problems = gtl.validate_gtr2_tree(outdir, known_archives=known)
        self.assertEqual(problems, [], problems)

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
        self.assertEqual(report["meshes"], 1349)
        self.assertEqual(report["converted_racegmt"], 65)
        self.assertEqual(report["failed_meshes"], [])
        self.assertGreater(len(report["resolved_shared"]), 0)
        result = pipeline.validate_output(outdir)
        self.assertTrue(result["ok"], result["errors"])

    def test_stock_gtr2_tga_refs_use_dds_members(self):
        """Sampled stock GMTs name `.tga` textures shipped as `.dds`."""
        import gmt_format
        root = CORPUS_ROOT / "GTR2Steam" / "GameData"
        # Case-insensitive: GTR2 ships `Misc.GTR` with uppercase extension.
        archives = sorted(p for p in root.rglob("*")
                          if p.is_file() and p.suffix.lower() == ".gtr")
        if not archives:
            self.skipTest("GTR2 corpus not present")
        refs: set[str] = set()
        members: set[str] = set()
        # Members may live in a shared archive outside the sampled GMT archives,
        # so collect every member name first (cheap: no mesh parsing).
        for archive in archives:
            try:
                _mtype, entries = mas_tool.read_archive(archive)
            except Exception:
                continue
            members.update(e.name.lower() for e in entries)
        for archive in archives[::max(1, len(archives) // 30)][:30]:
            _mtype, entries = mas_tool.read_archive(archive)
            for entry in entries:
                if not entry.name.lower().endswith(".gmt"):
                    continue
                gmt = gmt_format.parse_gmt(entry.name, data=entry.data)
                for material in gmt.materials:
                    for string in material.strings:
                        name = string.replace("\\", "/").split("/")[-1].lower()
                        if name.endswith((".tga", ".dds")):
                            refs.add(name)
        tga = sorted(r for r in refs if r.endswith(".tga"))
        self.assertGreater(len(tga), 20)
        with_dds = sum(1 for r in tga if r[:-4] + ".dds" in members)
        with_exact = sum(1 for r in tga if r in members)
        self.assertGreaterEqual(with_dds / len(tga), 0.90,
                                f"only {with_dds}/{len(tga)} stem matches")
        self.assertLess(with_exact / len(tga), 0.10,
                        f"unexpectedly many exact .tga members: {with_exact}")

    def test_generated_hat_tracks_reference_heights(self):
        """Real Brno AIW -> GTR2 HAT: valid framing, close heights, paired name."""
        import gzip
        import media_tool as mt

        source = SOURCE_ROOT / "Brno_2007"
        if not source.is_dir():
            self.skipTest("Race07 Brno_2007 not present")
        if pipeline._gtr2_hat_corpus() is None:
            self.skipTest("GTR2 HAT corpus not present")
        outdir = self._temp_parent() / "Brno_2007"
        outdir.mkdir(parents=True)
        for aiw in source.glob("*.AIW"):
            (outdir / aiw.name).write_bytes(aiw.read_bytes())
        entries = pipeline._generate_hats(source, outdir)
        self.assertEqual(len(entries), 1, entries)
        entry = entries[0]
        self.assertEqual(entry["hat"], "2007_Brno.hat")
        self.assertEqual(entry["validation"], [])
        self.assertNotIn("skipped", entry)
        self.assertNotIn("error", entry)
        self.assertGreater(entry["records"], 1000)
        self.assertEqual(entry["leaves"], 20000)
        # The scale+offset fit replaces the old constant offset: measured
        # median residual 0.29 m (was 4.22 m) against 3Brno's records.
        residual = entry["nearest_height_error"]
        self.assertLess(residual["median_abs_height_diff"], 1.0)
        self.assertLess(residual["p90_abs_height_diff"], 3.0)
        path = Path(entry["path"])
        self.assertEqual(path.name, "2007_Brno.hat")
        payload = gzip.decompress(path.read_bytes())
        self.assertEqual(mt.validate_hat(payload), [])

    def test_generated_hat_fit_handles_case_and_negative_slope(self):
        """Anderstorp's uppercase source stem and Oschersleben's negative slope."""
        import gzip
        import media_tool as mt

        if pipeline._gtr2_hat_corpus() is None:
            self.skipTest("GTR2 HAT corpus not present")
        cases = (("Anderstorp_2007", "2007_Anderstorp.AIW", 1.0),
                 ("Oschersleben_2007", "2007_Oschersleben.AIW", 2.0))
        for folder, aiw_name, median_limit in cases:
            with self.subTest(folder=folder):
                source = SOURCE_ROOT / folder
                if not source.is_dir():
                    self.skipTest(f"Race07 {folder} not present")
                aiw = source / aiw_name
                if not aiw.is_file():
                    self.skipTest(f"Race07 {aiw_name} not present")
                with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
                    dst = Path(td) / folder
                    dst.mkdir(parents=True)
                    (dst / aiw.name).write_bytes(aiw.read_bytes())
                    entries = pipeline._generate_hats(source, dst)
                    self.assertEqual(len(entries), 1, entries)
                    entry = entries[0]
                    self.assertEqual(entry["aiw"], aiw_name)
                    self.assertEqual(entry["hat"], aiw.stem + ".hat")
                    self.assertEqual(entry["validation"], [])
                    self.assertNotIn("skipped", entry)
                    self.assertNotIn("error", entry)
                    self.assertGreater(entry["records"], 1000)
                    self.assertEqual(entry["leaves"], 20000)
                    residual = entry["nearest_height_error"]
                    self.assertLess(residual["median_abs_height_diff"],
                                    median_limit)
                    out = Path(entry["path"])
                    self.assertEqual(out.parent.name, "HAT_Dedicated")
                    self.assertEqual(out.name, aiw.stem + ".hat")
                    self.assertEqual(mt.validate_hat(gzip.decompress(
                        out.read_bytes())), [])


if __name__ == "__main__":
    unittest.main()
