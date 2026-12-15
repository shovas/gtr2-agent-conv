"""Tests for independent vehicle-physics sanity checks."""
import sys
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import vehicle_physics_checks as checks  # noqa: E402


class VehiclePhysicsTest(unittest.TestCase):
    def test_synthetic_derivations(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "car"
            root.mkdir()
            (root / "car.eng").write_text(
                "RPMTorque=( 0, 0, 0)\n"
                "RPMTorque=( 5000, 0, 300)\n"
                "RPMTorque=( 6000, 0, 300)\n")
            (root / "car.grb").write_text(
                "[GEAR_RATIOS]\nratio=(10,40)\n"
                "[FINAL_DRIVE]\nbevel=(1,1)\nratio=(10,30)\n")
            (root / "car.hdc").write_text(
                "mass=1200\nbraketorque=3000\nspringmult=1.0\n")
            (root / "car.tyr").write_text("radius=0.3\nspringbase=60000\n")
            (root / "car.car").write_text("Horsepower=253\n")

            result = checks.analyze(root)
            self.assertEqual(result["warnings"], [], result["warnings"])
            values = result["values"]
            self.assertAlmostEqual(values["peak_power_kw"], 188.5, places=1)
            self.assertAlmostEqual(values["peak_power_hp"], 252.8, places=1)
            self.assertEqual(values["gear_ratios"], [4.0])
            self.assertEqual(values["final_drive_entries"], [3.0])
            self.assertEqual(values["bevel_entries"], [1.0])
            self.assertAlmostEqual(values["theoretical_kmh_by_gear"][0],
                                   56.5, places=1)
            self.assertAlmostEqual(values["suspension_frequency_hz"], 2.25,
                                   places=2)
            self.assertLess(values["power_vs_declared_error"], 0.01)

    def test_selectable_gear_pool_indices(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "car"
            root.mkdir()
            (root / "car.eng").write_text(
                "RPMTorque=( 0, 0, 0)\nRPMTorque=( 6000, 0, 300)\n")
            (root / "car.grb").write_text(
                "[GEAR_RATIOS]\nratio=(10,40)\nratio=(10,30)\n"
                "ratio=(10,25)\nratio=(10,20)\n"
                "[FINAL_DRIVE]\nbevel=(1,1)\nratio=(10,40)\nratio=(10,30)\n")
            (root / "car.hdc").write_text(
                "mass=1000\nforwardgears=2\ngear1setting=0\ngear2setting=3\n"
                "finaldrivesetting=1\n")
            (root / "car.tyr").write_text("radius=0.3\n")
            values = checks.analyze(root)["values"]
            self.assertEqual(values["gear_setting_indices"], [0, 3])
            self.assertEqual(values["gear_ratios"], [4.0, 2.0])
            self.assertTrue(values["final_drive_index_valid"])
            self.assertEqual(len(values["theoretical_kmh_by_gear"]), 2)
            self.assertLess(values["theoretical_kmh_by_gear"][0],
                            values["theoretical_kmh_by_gear"][1])

    def test_nested_physics_files_are_found_recursively(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "car"
            sub = root / "Teams" / "Car"
            sub.mkdir(parents=True)
            (sub / "Car.eng").write_text(
                "RPMTorque=( 0, 0, 0)\n"
                "RPMTorque=( 5000, 0, 300)\n")
            (sub / "Car.grb").write_text(
                "[GEAR_RATIOS]\nratio=(10,40)\n"
                "[FINAL_DRIVE]\nbevel=(1,1)\nratio=(10,30)\n")
            (sub / "Car.hdc").write_text("mass=1200\nspringmult=1.0\n")
            (sub / "Car.tyr").write_text("radius=0.3\nspringbase=60000\n")
            result = checks.analyze(root)
            self.assertNotIn("missing .eng or .hdc", result["warnings"],
                             result["warnings"])
            self.assertEqual(result["values"]["mass_kg"], 1200.0)
            self.assertTrue(result["values"]["gear_ratios"])

    def test_f3000_uses_fitted_gears_not_first_pool_entries(self):
        source = CORPUS_ROOT / "Race07Complete" / "GameData" / "Teams" / "F3000"
        if not source.is_dir():
            self.skipTest("Race07 car corpus not present")
        result = checks.analyze(source)
        values = result["values"]
        self.assertEqual(result["warnings"], [], result["warnings"])
        self.assertEqual(values["gear_setting_indices"], [0, 23, 34, 47, 57, 66])
        self.assertTrue(all(a > b for a, b in zip(values["gear_ratios"],
                                                  values["gear_ratios"][1:])))
        speeds = values["theoretical_kmh_by_gear"]
        self.assertTrue(all(a < b for a, b in zip(speeds, speeds[1:])))
        self.assertGreater(speeds[-1], 250)

    def test_converted_amazon_matches_declared_power(self):
        source = CORPUS_ROOT / "Race07Complete" / "GameData" / "Teams" / "Amazon"
        if not source.is_dir():
            self.skipTest("Race07 car corpus not present")
        import race07_vehicle_to_gtr2 as pipeline
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            converted = Path(td) / "Amazon"
            pipeline.convert_car(source, converted)
            result = checks.analyze(converted)
            self._check_amazon(result, source, converted)

    def _check_amazon(self, result, source, converted):
        self.assertEqual(result["warnings"], [], result["warnings"])
        values = result["values"]
        self.assertAlmostEqual(values["declared_horsepower"], 200.0)
        self.assertLess(values["power_vs_declared_error"], 0.05)
        self.assertTrue(180 <= values["peak_power_hp"] <= 220)
        self.assertGreater(values["theoretical_kmh_by_gear"][-1], 180)
        comparison = checks.compare(source, converted)
        self.assertTrue(comparison["preserved"], comparison["differences"])


if __name__ == "__main__":
    unittest.main()
