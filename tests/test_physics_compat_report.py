"""Quick-tier tests for source-vs-GTR2 physics compatibility reporting."""
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import physics_compat_report as compat  # noqa: E402


class PhysicsCompatReportTest(unittest.TestCase):
    def test_classify_source_and_range_compare(self):
        self.assertEqual(
            compat.classify_source(Path("car.ini"),
                                   b"RPMTorque=(0,0,0)\r\n"), "eng")
        self.assertEqual(
            compat.classify_source(Path("gears.ini"),
                                   b"[GEAR_RATIOS]\n[FINAL_DRIVE]\n"), "grb")
        self.assertEqual(
            compat.classify_source(Path("damage.ini"),
                                   b"[PHYSICAL]\n"), "dmg")
        self.assertEqual(
            compat.classify_source(Path("head.ini"),
                                   b"HeadMass=6.0\n"), "hed")
        self.assertIsNone(compat.classify_source(Path("notes.ini"), b"x=1\n"))
        source = compat._stats([
            ("tyr", b"radius=(0.3)\nspringbase=60000\nwetweather=2\n"),
        ])
        target = compat._stats([
            ("tyr", b"radius=(0.35)\nspringbase=50000\n"),
        ])
        report = compat.compare_stats(source, target)
        self.assertEqual(report["tyr"]["shared_keys"], 2)
        keys = {item["key"] for item in
                report["tyr"]["numeric_out_of_target_range"]}
        self.assertEqual(keys, {"radius", "springbase"})
        self.assertEqual(report["tyr"]["source_only_keys"], ["wetweather"])

    def test_decrypt_gmb_source_and_markdown_summary(self):
        from corpus_paths import CORPUS_ROOT
        hdv = (CORPUS_ROOT / "SimuladorTopRace2009" / "GameData" / "Vehicles"
               / "TRV6_2009" / "trv6_09.hdv")
        if not hdv.is_file():
            self.skipTest("Top Race TRV6 source not present")
        decoded = compat._plain(hdv.read_bytes())
        self.assertIn(b"[GENERAL]", decoded)
        self.assertIn(b"mass=", decoded.lower())
        stats = compat._stats([("hdc", decoded)])
        self.assertIn("mass", stats["keys"]["hdc"])
        markdown = compat.format_markdown({
            "categories": compat.compare_stats(stats, stats)})
        self.assertIn("| hdc |", markdown)
        self.assertIn("Physics compatibility summary", markdown)

    def test_real_gtr2_target_stats(self):
        files = compat.collect_target_files()
        if not files:
            self.skipTest("GTR2 target corpus not present")
        stats = compat._stats(files)
        self.assertGreater(stats["counts"].get("hdc", 0), 10)
        self.assertGreater(stats["counts"].get("tyr", 0), 1)


if __name__ == "__main__":
    unittest.main()
