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

    def test_documented_key_matrix_and_family_classification(self):
        import tempfile
        docs_text_hdv = (
            "// Everything is in SI units (kg, m, kPa, N, etc.), except:\n"
            "// Engine speed is measured in RPM.\n"
            "// Angles are measured in degrees.\n"
            "Mass=602.7 // All mass except fuel\n"
            "CGHeight=0.176 // Height of body mass above reference plane\n"
            "UnknownHDVKey=1 // custom\n")
        docs_text_eng = (
            "RPMTorque=( 0, -32.3, -32.3)\n"
            "FuelConsumption=3.110e-005 // affected by throttle and speed\n"
            "EngineInertia=0.0518 // rotational inertia\n")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            (root / "HDV File.md").write_text(
                docs_text_hdv, encoding="latin-1")
            (root / "Engine File (INI, ENG).md").write_text(
                docs_text_eng, encoding="latin-1")
            docs = compat.load_documented_keys(root)
            self.assertEqual(docs["mass"]["unit_hint"],
                             "kg (all mass except fuel)")
            self.assertIn("back-torque", docs["rpmtorque"]["doc_comment"])
            self.assertIn("litres/radian", docs["fuelconsumption"]["unit_hint"])
        from gtl_to_gtr2 import GTR2_DMG_CONSTANTS
        dmg_key = next(iter(GTR2_DMG_CONSTANTS))
        source = compat._stats([
            ("hdc", b"mass=2000\ncgheight=0.3\nunknownhdvkey=5\n"
                    b"sourceonly=1\n"),
            ("dmg", f"{dmg_key}=1500\n".encode()),
        ])
        target = compat._stats([
            ("hdc", b"mass=1000\ncgheight=0.3\nunknownhdvkey=5\n"
                    b"targetonly=2\n"),
            ("dmg", f"{dmg_key}=1100\n".encode()),
        ])
        matrix = compat.build_key_matrix(
            source, target, docs=compat.load_documented_keys(),
            family_keys={"hdc": {"mass": {"rf1"},
                                 "cgheight": {"rf1"},
                                 "unknownhdvkey": {"ams"}}},
            target_comments={"mass": "all mass except fuel"})
        rows = {(r["category"], r["key"]): r for r in matrix}
        self.assertEqual(rows[("hdc", "mass")]["classification"],
                         "safe_direct_transfer_range_review")
        self.assertEqual(rows[("hdc", "cgheight")]["classification"],
                         "safe_direct_transfer")
        self.assertEqual(rows[("hdc", "unknownhdvkey")]["classification"],
                         "direct_transfer_units_undocumented")
        self.assertEqual(rows[("hdc", "sourceonly")]["classification"],
                         "unsupported_or_unmapped")
        self.assertEqual(rows[("hdc", "targetonly")]["classification"],
                         "template_default")
        self.assertEqual(rows[("dmg", dmg_key)]["classification"],
                         "explicit_constant_mapping")
        self.assertEqual(rows[("hdc", "mass")]["source_families"], ["rf1"])
        counts = compat.classification_counts(matrix)
        self.assertGreaterEqual(
            counts["hdc"]["safe_direct_transfer"], 1)
        report = {
            "categories": compat.compare_stats(source, target),
            "families": {"rf1": {"source_files": 3, "categories": {
                "hdc": {"source_keys": 3, "shared_keys": 2,
                        "numeric_out_of_target_range_count": 1}}}},
            "classification_counts": counts,
            "key_matrix": matrix,
        }
        md = compat.format_markdown(report)
        self.assertIn("## Per-family summary", md)
        self.assertIn("## Explicit evidence-backed mappings", md)
        self.assertIn("## Documented key/unit compatibility matrix", md)
        self.assertIn("safe_direct_transfer_range_review", md)

    def test_real_isi_docs_registry(self):
        from corpus_paths import CORPUS_ROOT
        docs_root = (CORPUS_ROOT / "ISI-Documentation-Archive" / "Physics"
                     / "Vehicle Physics")
        if not docs_root.is_dir():
            self.skipTest("ISI documentation archive not present")
        docs = compat.load_documented_keys()
        self.assertGreater(len(docs), 100)
        self.assertIn("mass", docs)
        self.assertIn("rpmtorque", docs)
        self.assertIn("fuelconsumption", docs)
        self.assertIn("kg", docs["mass"]["unit_hint"])
        self.assertIn("litres/radian", docs["fuelconsumption"]["unit_hint"])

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
