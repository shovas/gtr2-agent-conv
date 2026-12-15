"""Quick-tier tests for class/driver/talent metadata audit and install."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import vehicle_metadata_report as meta  # noqa: E402


RCD = (
    "Test Driver\n{\n"
    " Abbreviation=T. Driver\n"
    " Nationality=Test\n"
    " StartsDry=1.0\n StartsWet=1.0\n StartStalls=0.0\n"
    " QualifyingAbility=2.0\n RaceAbility=1.0\n Consistency=1.0\n"
    " RainAbility=1.0\n Passing=80.0\n Crash=1.0\n Recovery=90.0\n"
    " CompletedLaps%=95\n Script=default.scp\n"
    " TrackAggression=0.7\n CorneringAdd=1.5\n CorneringMult=.96\n"
    " TCGripThreshold=0.7\n TCThrottleFract=1.2\n TCResponse=0.0\n"
    " MinRacingSkill=0.95\n Composure=0.5\n"
    " RaceColdBrainMin=0.97\n QualColdBrainMin=0.99\n"
    " RaceColdBrainTime=120\n QualColdBrainTime=200\n}\n")

CAR = (
    "HDVehicle=Car.hdc\nGraphics=Car.cas\nSounds=Car.aud\n"
    "Number=7\nTeam=\"Test Team\"\nDriver=\"Test Driver\"\n"
    "Description=\"Test Car\"\nEngine=\"V8\"\n"
    "Manufacturer=\"Test\"\nclasses=\"FULL, TestClass\"\n")


class VehicleMetadataReportTest(unittest.TestCase):
    def test_car_metadata_counts_missing_and_duplicates(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Car"
            root.mkdir()
            (root / "a.car").write_text(CAR, encoding="latin-1")
            (root / "b.car").write_text(
                CAR.replace("Number=7", "Number=7").replace(
                    'classes="FULL, TestClass"', 'classes=""'),
                encoding="latin-1")
            report = meta.audit_car_metadata(root)
            self.assertEqual(report["car_files"], 2)
            self.assertEqual(report["parsed"], 2)
            self.assertEqual(report["classes"]["FULL"], 1)
            self.assertEqual(len(report["missing_classes"]), 1)
            self.assertEqual(report["duplicate_numbers"], ["7"])
            self.assertEqual(report["teams"]["Test Team"], 2)

    def test_talent_audit_and_install(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            talent = base / "GameData" / "Talent"
            sub = talent / "GT"
            sub.mkdir(parents=True)
            (sub / "Driver.rcd").write_text(RCD, encoding="latin-1")
            report = meta.audit_talent_tree(talent)
            self.assertEqual(report["files"], 1)
            self.assertEqual(report["valid"], 1)
            self.assertEqual(report["invalid"], 0)
            self.assertEqual(report["families"].get("event"), 1)
            target = base / "target" / "Talent"
            result = meta.install_talent_tree(talent, target)
            self.assertEqual(result["copied"], 1)
            self.assertTrue((target / "GT" / "Driver.rcd").is_file())
            self.assertEqual(result["skipped_invalid"], 0)
            # Existing destination is preserved unless replace is requested.
            (target / "GT" / "Driver.rcd").write_text("changed")
            second = meta.install_talent_tree(talent, target)
            self.assertEqual(second["skipped_invalid"], 1)
            self.assertEqual((target / "GT" / "Driver.rcd").read_text(),
                             "changed")
            third = meta.install_talent_tree(talent, target, replace=True)
            self.assertEqual(third["copied"], 1)
            self.assertIn("Test Driver",
                          (target / "GT" / "Driver.rcd").read_text())


if __name__ == "__main__":
    unittest.main()
