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

    def test_scgt_car_package_conversion_representative(self):
        from corpus_paths import CORPUS_ROOT
        import scgt_car_to_gtr2 as carconv
        root = CORPUS_ROOT / "SportsCarGtUsa"
        vm = root / "dat" / "VEHICLE.MAS"
        cdb = root / "Mas" / "CDB.MAS"
        if not vm.is_file() or not cdb.is_file():
            self.skipTest("SportsCarGtUsa car corpus not present")
        templates = carconv._template_paths()
        if not all(p.is_file() for p in templates.values()):
            self.skipTest("GTR2 stock car templates not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            dst = Path(td) / "G01BMWA"
            rep = carconv.convert_vehicle(vm, cdb, "G01BMWA", dst)
            self.assertEqual(rep["status"], "converted", rep["errors"])
            self.assertEqual(rep["vehicle"], "G01BMWA.VEH")
            self.assertEqual(rep["code"], "G01B")
            self.assertEqual(len(rep["vrl"]["converted"]), 6)
            self.assertEqual(rep["audit"]["problems"], 0)
            self.assertTrue(rep["validation"]["ok"])
            self.assertEqual(rep["audit"]["archive_members"], 6)
            self.assertEqual(rep["residuals"]["other_unresolved_texture_names"],
                             [])
            self.assertIn("driver_arms.dds",
                          rep["residuals"]["stock_shared_texture_refs"])
            mapped = [m["target"] for m in
                      rep["mappings"]["applied_mappings"]]
            self.assertTrue(any("Mass" in t for t in mapped))
            self.assertTrue(any("RPMTorque" in t for t in mapped))
            self.assertTrue(any("GRB" in t for t in mapped))
            self.assertTrue((dst / "G01B.gtr").is_file())
            self.assertTrue((dst / "G01B.car").is_file())
            hdc = (dst / "G01B.hdc").read_text(encoding="latin-1")
            self.assertIn("Mass=1190", hdc)
            self.assertIn("WheelDrive=REAR", hdc)
            car = (dst / "G01B.car").read_text(encoding="latin-1")
            self.assertIn("HDVehicle=G01B.hdc", car)
            self.assertIn('Driver1="Bill Auberlen"', car)
            self.assertIn('classes="GT3"', car)

    def test_scgt_all_vehicles_bounded_batch(self):
        from corpus_paths import CORPUS_ROOT
        import scgt_car_to_gtr2 as carconv
        root = CORPUS_ROOT / "SportsCarGtUsa"
        vm = root / "dat" / "VEHICLE.MAS"
        cdb = root / "Mas" / "CDB.MAS"
        if not vm.is_file() or not cdb.is_file():
            self.skipTest("SportsCarGtUsa car corpus not present")
        templates = carconv._template_paths()
        if not all(p.is_file() for p in templates.values()):
            self.skipTest("GTR2 stock car templates not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            rep = carconv.convert_all_vehicles(
                vm, cdb, Path(td) / "cars", limit=3)
            self.assertEqual(rep["status"], "converted", rep)
            self.assertEqual(rep["summary"]["vehicles"], 3)
            self.assertEqual(rep["summary"]["clean_audit"], 3)
            self.assertTrue(all(r["vrl_converted"] == 6
                                for r in rep["results"]))

    def test_scgt_scene_parsers_and_gdb_synthesis(self):
        import simbin_text_tool as stt
        import scgt_scene as scene
        scn_data = (
            b'CUBEASF\r\n//DescFile="Road Atlanta"\r\n'
            b'//Location="Braselton, GA."\r\n//Length="2.52 miles"\r\n'
            b'//TrackClass="GT3"\r\nDBMASFile=atln.mas\r\n'
            b'DBMASFile=cdb.mas\r\nInstance=skyboxi\r\n{\r\n'
            b'  InsStart=(0.0, 0.0, 0.0) InsOrient=(0.0, 0.0, 0.0)\r\n'
            b'  ObjFile=skbox.vrl HatTarget=False\r\n'
            b'  Child=clouds\r\n  {\r\n    ObjFile=cloudsa.vrl\r\n  }\r\n'
            b'}\r\n')
        scn = scene.parse_scn(scn_data, "ATLN1.SCN")
        self.assertEqual(scn["metadata"]["descfile"], "Road Atlanta")
        self.assertEqual(scn["metadata"]["trackclass"], "GT3")
        self.assertEqual(scn["dbmas_files"], ["atln.mas", "cdb.mas"])
        self.assertEqual(scn["instance_count"], 1)
        self.assertEqual(scn["objfile_count"], 2)
        gdb = scene.synthesize_gdb_from_scn(scn).decode("latin-1")
        values = stt.parse_gdb(gdb).values
        self.assertEqual(values["trackname"], "Road Atlanta")
        self.assertIn("4.056 km", values["length"])
        aiw_text = (
            "[Slot00]\r\nAVPos=(1,2,3)\r\nAVOrient=(0,90,0)\r\n"
            "AVPitPos=(4,2,5)\r\nAVPitOri=(0,89,0)\r\n"
            "[Waypoint]\r\nnumber_waypoints=2\r\nlap_length=100.5\r\n"
            "wp_pos=(0,-1,0)\r\nwp_ori=(0.0,0.1)\r\n"
            "wp_width=(1,2,3,4)\r\nwp_score=(0,1.0,0,0)\r\n"
            "wp_opt=(0,0,0)\r\nwp_depth=00\r\nwp_ins=SKYBOXI\r\n"
            "wp_ptrs=(0,1,-1,-2)\r\n"
            "wp_pos=(10,-1,0)\r\nwp_width=(1,2,3,4)\r\n"
            "wp_score=(1,11.0,0,0)\r\nwp_ptrs=(1,0,-1,-2)\r\n")
        aiw = scene.parse_scgt_aiw(aiw_text, "TEST.AIW")
        self.assertEqual(aiw["kind"], "track_aiw")
        self.assertEqual(aiw["slot_count"], 1)
        self.assertEqual(aiw["waypoint_count"], 2)
        self.assertTrue(aiw["waypoint_count_matches"])
        self.assertIn("wp_perp", aiw["gtr2_fields_missing"])
        self.assertEqual(aiw["wp_ins_references"], {"SKYBOXI": 1})
        terrain = scene.parse_scgt_aiw(
            b"[Terrain]\r\nTFID=0 TFName=gr1a TFSound=grass\r\n", "TERRAIN.AIW")
        self.assertEqual(terrain["kind"], "terrain_table")
        self.assertEqual(terrain["rows"], 1)
        prt = scene.parse_prt(
            b"Instance=SLOT\r\n{\r\n  ObjFile=VIRVC CollTarget=TRUE\r\n"
            b"  Actor=CVEH\r\n}\r\n", "GENVEH00.PRT")
        self.assertEqual(prt["kind"], "vehicle_visual_template")
        self.assertEqual(prt["actors"], {"CVEH": 1})

    def test_scgt_scene_mas_inventory_real_corpus(self):
        from corpus_paths import CORPUS_ROOT
        import scgt_scene as scene
        root = CORPUS_ROOT / "SportsCarGtUsa"
        mas = root / "dat" / "Scene.mas"
        if not mas.is_file():
            self.skipTest("SportsCarGtUsa Scene.mas not present")
        rep = scene.inventory_scene_mas(mas, scgt_root=root)
        self.assertEqual(rep["counts"]["scn"], 160)
        self.assertEqual(rep["counts"]["aiw"], 29)
        self.assertEqual(rep["counts"]["track_aiw"], 27)
        self.assertEqual(rep["counts"]["terrain_aiw"], 2)
        self.assertEqual(rep["counts"]["prt"], 5)
        self.assertEqual(rep["layouts"]["unique_layouts"], 40)
        self.assertEqual(rep["aiw"]["total_waypoints"], 13809)
        self.assertEqual(rep["aiw"]["wp_ins_unmatched_scn_instance"], [])
        self.assertEqual(rep["scn"]["dbmas_present"].values()
                         and [k for k, v in rep["scn"]["dbmas_present"].items()
                              if not v], [])
        self.assertEqual(rep["gdb_synthesis"]["synthesizable_scn_files"], 160)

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
