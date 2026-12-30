"""Quick-tier tests for F1 2000/F1CS2000 legacy .VEH car conversion."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import f12000_car_to_gtr2 as f1car  # noqa: E402


F1_VEH = (
    'TeamName="Arrows"\r\nFullTeamName="Orange Arrows"\r\n'
    'CarNumber="18"\r\nDriver="Pedro de la Rosa"\r\n'
    'EngineType="Supertec V10"\r\nManufacturer="Arrows A21"\r\n'
    'VehClass=FormulaOne, OpenWheel, 2000\r\n'
    "[GENERAL]\r\nmass=(605.5)\r\ninertia=(2000,2500,1000)\r\n"
    "eyepoint=(0.540,-0.020)\r\n"
    "[AERODYNAMICS]\r\ndownforce_coeff=(1.0)\r\n"
    "[SUSPENSION]\r\ngeometry=BV01\r\n"
    "[CONTROLS]\r\nbraking_ratio=(9600)\r\n"
    "[ENGINE]\r\nengine_inertia=(0.190)\r\nmaximum_rpm=(16000)\r\n"
    "rpm_torque=(0,0,0)\r\nrpm_torque=(500,-4.09,44.77)\r\n"
    "rpm_torque=(10000,-110.2,319.86)\r\n"
    "[DRIVELINE]\r\nfinal_drive_ratio=(5.330)\r\nrear_drive=(1.0)\r\n"
    "[GEARS]\r\ngear_reverse=(-3.37)\r\ngear=(2.79)\r\ngear=(2.19)\r\n"
    "[FRONTLEFT]\r\nradius=(0.320)\r\nfriction=(2.17)\r\n"
    "[FRONTRIGHT]\r\nradius=(0.320)\r\nfriction=(2.17)\r\n"
    "[REARLEFT]\r\nradius=(0.320)\r\nfriction=(2.35)\r\n"
    "[REARRIGHT]\r\nradius=(0.320)\r\nfriction=(2.35)\r\n")


class F12000CarTest(unittest.TestCase):
    def test_parse_validate_and_adapter(self):
        veh = f1car.parse_f12000_vehicle(F1_VEH, "G18GPXA.VEH")
        self.assertEqual(veh.code, "G18G")
        self.assertEqual(veh.metadata["teamname"], "Arrows")
        self.assertEqual(veh.metadata["carnumber"], "18")
        self.assertEqual(veh.metadata["driver"], "Pedro de la Rosa")
        self.assertEqual(veh.values("gears", "gear"), ["(2.79)", "(2.19)"])
        self.assertEqual(len(veh.values("engine", "rpm_torque")), 3)
        self.assertEqual(f1car.validate_f12000_vehicle(veh), [])
        meta = f1car._metadata(veh)
        self.assertEqual(meta["class"], "FormulaOne")
        self.assertEqual(meta["team"], "Arrows")
        self.assertEqual(meta["number"], "18")
        broken = F1_VEH.replace("[REARLEFT]\r\n", "")
        bad = f1car.parse_f12000_vehicle(broken, "BAD.VEH")
        self.assertIn("missing section [rearleft]",
                      f1car.validate_f12000_vehicle(bad))

    def test_representative_real_corpus_conversion(self):
        from corpus_paths import CORPUS_ROOT
        veh = (CORPUS_ROOT / "F12000/SEASON00/VEHICLES/ARROWS"
               / "G18GPXA.VEH")
        if not veh.is_file():
            self.skipTest("F1 2000 Arrows corpus not present")
        templates = f1car.scgt_car._template_paths()
        if not all(p.is_file() for p in templates.values()):
            self.skipTest("GTR2 stock car templates not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            dst = Path(td) / "G18GPXA"
            rep = f1car.convert_vehicle(veh, dst)
            self.assertEqual(rep["status"], "converted", rep["errors"])
            self.assertEqual(rep["code"], "G18G")
            self.assertEqual(len(rep["vrl"]["converted"]), 21)
            self.assertEqual(rep["vrl"]["failed"], [])
            self.assertEqual(rep["validation"]["ok"], True)
            self.assertEqual(rep["audit"]["problems"], 0)
            self.assertEqual(rep["audit"]["cars"], 1)
            self.assertEqual(rep["audit"]["archive_members"], 21)
            self.assertEqual(rep["residuals"]["other_unresolved_texture_names"],
                             [])
            self.assertIn("driver_arms.dds",
                          rep["residuals"]["stock_shared_texture_refs"])
            mapped = [m["target"] for m in
                      rep["mappings"]["applied_mappings"]]
            self.assertIn("Mass", mapped)
            self.assertTrue(any("RPMTorque" in t for t in mapped))
            self.assertTrue(any("GRB" in t for t in mapped))
            self.assertTrue((dst / "G18G.gtr").is_file())
            hdc = (dst / "G18G.hdc").read_text(encoding="latin-1")
            self.assertIn("Mass=605.5", hdc)
            self.assertIn("WheelDrive=REAR", hdc)
            eng = (dst / "G18G.eng").read_text(encoding="latin-1")
            self.assertIn("EngineInertia=0.19", eng)
            self.assertGreaterEqual(eng.count("RPMTorque="), 30)
            car = (dst / "G18G.car").read_text(encoding="latin-1")
            self.assertIn('Driver1="Pedro de la Rosa"', car)
            self.assertIn('classes="FormulaOne"', car)
            self.assertIn("HDVehicle=G18G.hdc", car)

    def test_stock_driver_arm_mount_closes_selected_materials(self):
        from corpus_paths import CORPUS_ROOT
        import vehicle_package_report as vpr

        teams = CORPUS_ROOT / "GTR2Steam/GameData/Teams"
        if not (teams / "TALENT.GTR").is_file():
            self.skipTest("GTR2 stock TALENT archive not present")
        templates = f1car.scgt_car._template_paths()
        if not all(p.is_file() for p in templates.values()):
            self.skipTest("GTR2 stock car templates not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            for title in ("F12000", "F1CS2000"):
                veh = (CORPUS_ROOT / title / "SEASON00/VEHICLES/ARROWS"
                       / "G18GPXA.VEH")
                if not veh.is_file():
                    self.skipTest(f"{title} Arrows corpus not present")
                dst = Path(td) / title
                result = f1car.convert_vehicle(veh, dst)
                self.assertEqual(result["status"], "converted", result["errors"])
                cas = (dst / "G18G.cas").read_text(encoding="latin-1")
                self.assertEqual(cas.count("MASFile=TALENT.GTR"), 1)
                self.assertEqual(cas.count("MASFile=G18G.gtr"), 1)
                audit = vpr.audit_vehicle_package(
                    dst, content_roots=(teams,), full_material_closure=True)
                self.assertEqual(audit["issue_taxonomy"], {})
                closure = audit["material_closure"]
                self.assertTrue(closure["complete"], closure)
                self.assertEqual(closure["referenced_gmt_files_parsed"], 1)
                self.assertEqual(closure["active_texture_refs"], 3)
                self.assertEqual(closure["resolved_shared_texture_refs"], 3)
                self.assertEqual(closure["ambiguous_active_texture_slots"], 0)
                self.assertEqual(closure["missing_archives"], [])
                self.assertEqual(
                    {name.split("::", 1)[1] for name in closure["image_sources"]},
                    {"driver_arms.dds", "driver_arms_mask.dds",
                     "driver_arms_bump2.dds"})


if __name__ == "__main__":
    unittest.main()
