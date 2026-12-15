"""Quick-tier tests for Sports Car GT VEHICLE.MAS config parser."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import mas_tool  # noqa: E402
import scgt_vehicle as scgt  # noqa: E402


class ScgtVehicleTest(unittest.TestCase):
    def test_parse_ini_repeated_keys_and_code(self):
        data = (
            b"//DescFile=GT3 #1 BMW M3\r\n//DescClass=GT3\r\n"
            b"//Manufacturer=BMW\r\n//Driver1=A/0.7/0.5/0.8\r\n"
            b"[SOUNDS]\r\nCSINSIDE_ENGINE_IDLE=IDLE.WAV\r\n"
            b"[ENGINE]\r\nrpm_torque=(0, 0)\r\nrpm_torque=(1000, 300)\r\n"
            b"[BODY]\r\nmass=(1190.0)\r\n"
            b"[AERODYNAMICS]\r\n"
            b"[SUSPENSION]\r\n"
            b"[CONTROLS]\r\n"
            b"[DRIVELINE]\r\n"
            b"[GEARS]\r\n"
            b"[FRONTWHEELS]\r\ntire_radius=(0.32)\r\nfriction=(2.4)\r\n"
            b"spring_coeff=(17500)\r\ncamber=(-0.04)\r\n"
            b"[REARWHEELS]\r\ntire_radius=(0.32)\r\nfriction=(2.4)\r\n"
            b"spring_coeff=(23000)\r\ncamber=(-0.04)\r\n"
            b"[AIBASIS]\r\n")
        veh = scgt.parse_scgt_vehicle(data, "G01BMWA.VEH")
        self.assertEqual(veh.code, "G01B")
        self.assertEqual(veh.metadata["descfile"], "GT3 #1 BMW M3")
        self.assertEqual(veh.metadata["manufacturer"], "BMW")
        self.assertEqual(veh.values("engine", "rpm_torque"),
                         ["(0, 0)", "(1000, 300)"])
        self.assertEqual(scgt.validate_scgt_vehicle(veh), [])
        self.assertEqual(
            scgt.car_vrl_members(["G01BVA.VRL", "G01BVB.VRL", "GBMWBLA.VRL"],
                                 veh),
            ["G01BVA.VRL", "G01BVB.VRL"])
        veh.sections.pop("engine")
        self.assertIn("missing section [engine]",
                      scgt.validate_scgt_vehicle(veh))

    def test_vehicle_mas_roundtrip_fixture(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            arc = Path(td) / "VEHICLE.MAS"
            mas_tool.write_archive(arc, [
                mas_tool.Entry(name="DEFAULT.VHS", offset=0,
                               size=10, zsize=0, data=b"[SOUNDS]\r\n"),
                mas_tool.Entry(name="G02ESPA.VEH", offset=0,
                               size=10, zsize=0,
                               data=b"[BODY]\r\nmass=(1)\r\n"),
            ], mas_type=2)
            vehicles = scgt.load_vehicle_mas(arc)
            self.assertEqual(set(vehicles), {"DEFAULT.VHS", "G02ESPA.VEH"})
            self.assertEqual(vehicles["G02ESPA.VEH"].code, "G02E")


if __name__ == "__main__":
    unittest.main()
