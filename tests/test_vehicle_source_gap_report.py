"""Quick-tier tests for vehicle source-gap taxonomy reporting."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import vehicle_source_gap_report as report  # noqa: E402


class VehicleSourceGapReportTest(unittest.TestCase):
    def test_scans_model_refs_and_gaps(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Vehicles"
            model = root / "CarClass" / "ModelA"
            (model / "Teams").mkdir(parents=True)
            (model / "Car.hdv").write_text("[GENERAL]\r\nMass=1000\r\n")
            (model / "Car.gen").write_text("MeshFile=body.gmt\r\n")
            (model / "Car.sfx").write_text("VS_INSIDE_ENGINE_1=a.wav\r\n")
            (model / "Car.cam").write_text("LocalCam=1\r\n")
            (model / "Car_Upgrades.ini").write_text("UpgradeType=\"X\"\r\n")
            (model / "Cockpit.ini").write_text("Eyepoint=(0,1,0)\r\n")
            (model / "Teams" / "Good.veh").write_text(
                "HDVehicle=Car.hdv\r\nGraphics=Car.gen\r\n"
                "Sounds=Car.sfx\r\nCameras=Car.cam\r\n"
                "Upgrades=Car_Upgrades.ini\r\nCockpit=Cockpit.ini\r\n"
                "HeadPhysics=Cockpit.ini\r\n")
            (model / "Teams" / "Missing.veh").write_text(
                "HDVehicle=Missing.hdv\r\nGraphics=Car.gen\r\n"
                "Sounds=Missing.sfx\r\n")
            row = report.scan_root(root)
            self.assertEqual(row["summary"]["models"], 1)
            self.assertEqual(row["summary"]["veh_files"], 2)
            self.assertEqual(row["summary"]["gaps"]["hdvehicle"], 1)
            self.assertEqual(row["summary"]["gaps"]["sounds"], 1)
            self.assertEqual(row["summary"]["gaps"]["cameras"], 1)
            self.assertEqual(row["summary"]["gaps"]["upgrades"], 1)
            self.assertEqual(row["summary"]["models_complete_core"], 1)
            self.assertEqual(row["summary"]["models_incomplete_core"], 1)
            self.assertEqual(
                row["models"][0]["refs"]["hdvehicle"].get("loose"), 1)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = report.main(["--root", str(root), "--json"])
            self.assertEqual(code, 0)
            parsed = json.loads(buf.getvalue())
            self.assertEqual(parsed["families"][0]["summary"]["veh_files"], 2)


if __name__ == "__main__":
    unittest.main()
