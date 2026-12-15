"""Shared vehicle conversion facade — regression tests (normal tier).

The facade re-exports the family-agnostic implementation; these tests pin that
it works across multiple ISIMotor families without family-specific code.
"""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from corpus_paths import CORPUS_ROOT  # noqa: E402
import vehicle_to_gtr2 as facade  # noqa: E402


class SharedVehicleConversionTest(unittest.TestCase):
    def test_facade_reexports_shared_implementation(self):
        self.assertTrue(callable(facade.convert_car))
        self.assertTrue(callable(facade.validate_output))
        self.assertTrue(callable(facade._fix_hdc_tire_settings))
        self.assertIn("Race07", facade.FAMILIES)
        self.assertIn("rFactor 1", facade.FAMILIES)
        self.assertIn("BMW M3 Challenge", facade.FAMILIES)
        self.assertIn("Volvo The Game", facade.FAMILIES)

    def test_rf1_and_volvo_family_conversion(self):
        """Two non-Race07 families convert through the same facade, 0 failures."""
        cases = [
            (CORPUS_ROOT / "RF1Vanilla" / "GameData" / "Vehicles" / "rTrainer"),
            (CORPUS_ROOT / "VolvoTheGame" / "GameData" / "Teams" / "Volvo_S40"),
        ]
        for src in cases:
            if not src.is_dir():
                self.skipTest(f"corpus not present: {src}")
            with tempfile.TemporaryDirectory(
                    dir=__import__("os").environ.get("TMPDIR") or "/tmp") as td:
                report = facade.convert_car(src, td)
                self.assertNotIn("error", report, src)
                self.assertEqual(report["failed_meshes"], [], src)
                self.assertGreater(report["archive_members"], 0, src)


if __name__ == "__main__":
    unittest.main()
