"""Quick-tier tests for Sports Car GT VEHICLE.MAS config parser."""
import os
import hashlib
import re
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import mas_tool  # noqa: E402
import scgt_vehicle as scgt  # noqa: E402


class ScgtVehicleTest(unittest.TestCase):
    def test_cmaps_exact_index_rejects_missing_duplicate_and_bad_bmp(self):
        import scgt_car_to_gtr2 as carconv
        def bmp() -> bytes:
            data = bytearray(58)
            data[:2] = b'BM'
            struct.pack_into('<I', data, 2, len(data))
            struct.pack_into('<I', data, 10, 54)
            struct.pack_into('<Iii', data, 14, 40, 1, 1)
            return bytes(data)
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR') or '/tmp') as td:
            archive = Path(td) / 'Cmaps.mas'
            members = [('EXACT.BMP', bmp()), ('BAD.BMP', b'not a bitmap'),
                       ('DUP.BMP', bmp()), ('dup.bmp', bmp())]
            mas_tool.write_archive(archive, [
                mas_tool.Entry(name=name, offset=0, size=len(data), zsize=0, data=data)
                for name, data in members], mas_type=0)
            index = carconv._CmapsIndex(archive)
            self.assertEqual(index.get('exact.bmp'), (bmp(), 'ok'))
            self.assertEqual(index.get('absent.bmp'), (None, 'absent'))
            self.assertEqual(index.get('dup.bmp'), (None, 'duplicate_casefold_member'))
            self.assertEqual(index.get('bad.bmp'), (None, 'invalid_decoded_bmp'))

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
            self.assertEqual(rep["audit"]["archive_members"], 22)
            self.assertEqual(rep["residuals"]["other_unresolved_texture_names"], [])
            self.assertEqual(rep["cmaps"]["requested_names"], 16)
            self.assertEqual(rep["cmaps"]["emitted_names"], 16)
            self.assertEqual(rep["cmaps"]["residuals"], [])
            self.assertTrue(all(p['decoded_bmp_sha256'] == p['output_member_sha256']
                                for p in rep['cmaps']['provenance']))
            self.assertEqual(rep["residuals"]["stock_shared_texture_refs"], [])
            mapped = [m["target"] for m in
                      rep["mappings"]["applied_mappings"]]
            self.assertTrue(any("Mass" in t for t in mapped))
            self.assertTrue(any("RPMTorque" in t for t in mapped))
            self.assertTrue(any("GRB" in t for t in mapped))
            self.assertTrue(any("RearBrakeRange" in t for t in mapped))
            self.assertTrue(any("UpshiftAlgorithm" in t for t in mapped))
            self.assertTrue(any("EngineInertia" in t for t in mapped))
            unmapped_fields = {m["field"] for m in
                               rep["mappings"]["unmapped_source_fields"]}
            for applied in ("body.eyepoint", "engine.maximum_rpm",
                            "driveline.final_drive_ratio",
                            "controls.front_brake_distrib",
                            "engine.auto_shift_rpm"):
                self.assertNotIn(applied, unmapped_fields)
            self.assertTrue((dst / "G01B.gtr").is_file())
            self.assertTrue((dst / "G01B_CMAPS.gtr").is_file())
            self.assertEqual(len(carconv.mas_tool.read_archive(dst / "G01B.gtr")[1]), 6)
            self.assertEqual(len(carconv.mas_tool.read_archive(dst / "G01B_CMAPS.gtr")[1]), 16)
            self.assertIn("MASFile=G01B_CMAPS.gtr",
                          (dst / "G01B.cas").read_text(encoding="latin-1"))
            self.assertTrue((dst / "G01B.car").is_file())
            hdc = (dst / "G01B.hdc").read_text(encoding="latin-1")
            self.assertIn("Mass=1190", hdc)
            self.assertIn("WheelDrive=REAR", hdc)
            self.assertIn("RearBrakeRange=(0.44, 0.005, 1)", hdc)
            self.assertIn("RearBrakeSetting=0", hdc)
            self.assertIn("UpshiftAlgorithm=(0.0, 7400)", hdc)
            for key, extension in (("TireBrand", "tyr"),
                                   ("Normal", "eng"),
                                   ("RestrictorPlate", "eng")):
                refs = re.findall(rf"(?im)^\s*{key}\s*=\s*([^\s/]+)", hdc)
                self.assertEqual(refs, ["G01B"], (key, refs))
                self.assertTrue((dst / f"{refs[0]}.{extension}").is_file(), key)
            self.assertNotIn("G01B_tires", hdc)
            self.assertNotIn("G01B_engine", hdc)
            car = (dst / "G01B.car").read_text(encoding="latin-1")
            self.assertIn("HDVehicle=G01B.hdc", car)
            self.assertIn('Driver1="Bill Auberlen"', car)
            self.assertIn('classes="GT3"', car)

    def test_scgt_car_without_cmaps_keeps_explicit_texture_residual(self):
        from corpus_paths import CORPUS_ROOT
        import scgt_car_to_gtr2 as carconv
        root = CORPUS_ROOT / 'SportsCarGtUsa'
        vm, cdb = root / 'dat/VEHICLE.MAS', root / 'Mas/CDB.MAS'
        if not vm.is_file() or not cdb.is_file():
            self.skipTest('SportsCarGtUsa car corpus not present')
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR') or '/tmp') as td:
            dst = Path(td) / 'car'
            rep = carconv.convert_vehicle(vm, cdb, 'G01BMWA', dst,
                                          cmaps_mas=Path(td) / 'missing.mas')
            self.assertEqual(rep['status'], 'partial')
            self.assertEqual(rep['cmaps']['emitted_names'], 0)
            self.assertEqual(len(rep['cmaps']['residuals']), 16)
            self.assertTrue(all(r['reason'] == 'cmaps_unavailable'
                                for r in rep['cmaps']['residuals']))
            self.assertTrue((dst / 'G01B.gtr').is_file())
            self.assertFalse((dst / 'G01B_CMAPS.gtr').exists())
            self.assertNotIn('MASFile=G01B_CMAPS.gtr',
                             (dst / 'G01B.cas').read_text(encoding='latin-1'))
            complete = Path(td) / 'complete'
            repaired = carconv.convert_vehicle(vm, cdb, 'G01BMWA', complete)
            self.assertEqual(repaired['status'], 'converted')
            self.assertEqual(hashlib.sha256((dst / 'G01B.gtr').read_bytes()).digest(),
                             hashlib.sha256((complete / 'G01B.gtr').read_bytes()).digest())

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
        # The GTR2 track identity (folder/.trk stem) must be the GDB block
        # name; GTR2 refuses to resolve the circuit otherwise (2026-12-21).
        gdb_named = scene.synthesize_gdb_from_scn(scn, "ATLN4").decode("latin-1")
        self.assertIn("\r\nATLN4\r\n{", gdb_named)
        self.assertEqual(stt.parse_gdb(gdb_named).values["trackname"],
                         "Road Atlanta")
        self.assertIn("Filter Properties = SCGT *", gdb_named)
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

    def test_scgt_scn_to_trk_adaptation_provenance(self):
        import scgt_track_to_gtr2 as trackconv
        scn = (
            'CUBEASF\r\nDataBaseDir=foo\\db\r\nDBMASFile=track.mas\r\n'
            'DBMASFile=cdb.mas\r\nIncludeFile=dat\\vehinc.scn\r\n'
            'Instance=skyboxi\r\n{\r\n'
            '  InsStart=(0.0,0.0,0.0) InsOrient=(0.0,0.0,0.0)\r\n'
            '  ObjFile=skbox.vrl CollTarget=False HatTarget=False\r\n}\r\n'
            'Instance=track01\r\n{\r\n'
            '  InsStart=(0.0,0.0,0.0) InsOrient=(0.0,0.0,0.0)\r\n'
            '  ObjFile=trk01.vrl LODIn=(0.0)\r\n'
            '  Response=Vehicle,Terrain\r\n}\r\n'
            'Instance=sharedobj\r\n{\r\n'
            '  InsStart=(0,0,0) InsOrient=(0,0,0)\r\n'
            '  ObjFile=cloud.vrl HatTarget=False\r\n}\r\n'
            'Instance=pitmark\r\n{\r\n'
            '  InsStart=(0,0,0) InsOrient=(0,180,0)\r\n'
            '  ObjFile=pit.vrl HatTarget=False\r\n}\r\n')
        trk, stats = trackconv.adapt_scn_to_trk(
            scn, ["track.gtr"],
            {"skbox": "SKBOX.gmt", "trk01": "TRK01.gmt", "pit": "PIT.gmt"},
            "Track")
        self.assertEqual(trk.count("CUBEASF"), 1)
        self.assertIn("SearchPath=GameData\\Locations\\Track", trk)
        self.assertIn("SearchPath=GameData\\Locations\\Shared", trk)
        self.assertIn("MASFile=track.gtr", trk)
        self.assertNotIn("MASFile=cdb.gtr", trk)
        self.assertNotIn("DataBaseDir", trk)
        self.assertNotIn("IncludeFile", trk)
        self.assertIn(
            "MeshFile=SKBOX.gmt CollTarget=False HATTarget=False", trk)
        self.assertIn(
            "MeshFile=TRK01.gmt CollTarget=True HATTarget=True", trk)
        self.assertIn("Response=Vehicle,Terrain", trk)
        self.assertNotIn("cloud", trk)
        self.assertNotIn("pit.vrl", trk)
        self.assertEqual(stats["instances_emitted"], 2)
        self.assertEqual(stats["instances_omitted_unresolved_objfile"], 1)
        self.assertEqual(stats["instances_skipped_nonzero_transform"], 1)
        self.assertEqual(stats["colltarget_from_terrain_response"], 1)
        self.assertEqual(stats["colltarget_explicit_false"], 1)
        self.assertEqual(stats["hattarget_from_terrain_response"], 1)
        self.assertEqual(stats["hattarget_explicit_false"], 1)
        self.assertEqual(stats["masfile_rewritten"], 1)
        self.assertEqual(stats["masfile_dropped"], 1)

    def test_scgt_layout_detail_groups_real_corpus(self):
        from corpus_paths import CORPUS_ROOT
        import scgt_track_to_gtr2 as trackconv
        root = CORPUS_ROOT / "SportsCarGtUsa"
        scene_mas = root / "dat" / "Scene.mas"
        if not scene_mas.is_file():
            self.skipTest("SportsCarGtUsa Scene.mas not present")
        groups = trackconv.layout_detail_groups(scene_mas, detail_level=4)
        self.assertEqual(groups["group_count"], 40)
        self.assertEqual(groups["variant_count"], 160)
        self.assertEqual(groups["unmatched_scns"], [])
        by_base = {g["base"]: g for g in groups["groups"]}
        self.assertIn("ATLN", by_base)
        atln = by_base["ATLN"]
        self.assertEqual(atln["selected"], "ATLN4.SCN")
        levels = {v["level"]: v for v in atln["variants"]}
        self.assertEqual(sorted(levels), [1, 2, 3, 4])
        self.assertEqual(levels[1]["instances"], 257)
        self.assertEqual(levels[4]["instances"], 422)
        self.assertGreater(levels[4]["view_bpd"], levels[1]["view_bpd"])
        self.assertTrue(all(
            g["selected"] == f"{g['base']}4.SCN"
            for g in groups["groups"]))
        from types import SimpleNamespace
        from unittest import mock
        fake_entries = [
            SimpleNamespace(name=f"TST{n}.SCN", data=(
                b'CUBEASF\r\n//DescFile="Test"\r\nViewBPD=(100.0)\r\n'
                + (b"Instance=x\r\n{\r\nObjFile=x.vrl\r\n}\r\n") * n
            )) for n in (1, 3)]
        with mock.patch.object(trackconv.mas_tool, "read_archive",
                               return_value=(2, fake_entries)):
            fake = trackconv.layout_detail_groups("fake.mas", detail_level=1)
        self.assertEqual(fake["group_count"], 1)
        self.assertEqual(fake["groups"][0]["selected"], "TST1.SCN")
        self.assertEqual(fake["variant_count"], 2)

    def test_convert_all_layouts_batch_reports_and_audits(self):
        import scgt_track_to_gtr2 as trackconv
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            fake_groups = {
                "scene_mas": "fake.mas", "detail_level": 4,
                "group_count": 2, "variant_count": 2,
                "unmatched_scns": [],
                "groups": [
                    {"base": "AAA", "selected": "AAA4.SCN",
                     "selected_level": 4, "metadata": {"descfile": "A"},
                     "variants": [{"level": 4, "scn": "AAA4.SCN"}]},
                    {"base": "BBB", "selected": "BBB4.SCN",
                     "selected_level": 4, "metadata": {"descfile": "B"},
                     "variants": [{"level": 4, "scn": "BBB4.SCN"}]},
                ]}
            from unittest import mock

            def fake_convert(scene, root, scn, target, **kwargs):
                target = Path(target)
                target.mkdir(parents=True, exist_ok=True)
                (target / f"{Path(scn).stem}.trk").write_text("CUBEASF\r\n")
                return {
                    "status": "converted", "errors": [],
                    "unresolved_dbmas": [], "skipped_shared_archives": [],
                    "archives": {"a.mas": {"converted": 3, "copied": 1,
                                           "failed": 1 if scn == "BBB4.SCN" else 0,
                                           "written": 4, "output": "a.gtr"}},
                    "trk_adaptation": {"instances_emitted": 2,
                                       "instances_omitted_unresolved_objfile": 1,
                                       "instances_skipped_nonzero_transform": 0},
                    "gdb": {"file": "x.gdb"}, "trk": "x.trk",
                    "aiw": {"status": "blocked_old_schema"}}

            def fake_audit(package, **kwargs):
                return {"trks": 1, "trk_refs": 1, "trk_mesh_refs": 2,
                        "gdb_files": 1, "gmt_sampled": 1,
                        "material_warnings": 0, "missing_mas": [],
                        "missing_trk_meshes": [], "gdb_problems": [],
                        "gmt_parse_errors": []}

            with mock.patch.object(trackconv, "layout_detail_groups",
                                   return_value=fake_groups), \
                    mock.patch.object(trackconv, "convert_layout",
                                      side_effect=fake_convert), \
                    mock.patch("track_package_report.audit_package",
                               side_effect=fake_audit):
                rep = trackconv.convert_all_layouts(
                    "fake.mas", Path(td), Path(td) / "out")
            self.assertEqual(rep["summary"]["layouts"], 2)
            self.assertEqual(rep["summary"]["converted"], 2)
            self.assertEqual(rep["summary"]["converted_meshes"], 6)
            self.assertEqual(rep["summary"]["failed_members"], 1)
            self.assertEqual(rep["summary"]["audit_clean"], 2)
            self.assertEqual(rep["summary"]["audit_problems"], 0)
            self.assertEqual(
                rep["layouts"][1]["failed_members"], 1)

    def test_scgt_track_conversion_representative(self):
        from corpus_paths import CORPUS_ROOT
        import scgt_track_to_gtr2 as trackconv
        import track_package_report
        root = CORPUS_ROOT / "SportsCarGtUsa"
        scene_mas = root / "dat" / "Scene.mas"
        if not scene_mas.is_file() or not (root / "Mas" / "atln.mas").is_file():
            self.skipTest("SportsCarGtUsa track corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            target = Path(td) / "ATLN1"
            rep = trackconv.convert_layout(
                scene_mas, root, "ATLN1.SCN", target)
            self.assertEqual(rep["status"], "converted", rep["errors"])
            self.assertEqual(rep["errors"], [])
            self.assertEqual(rep["unresolved_dbmas"], [])
            self.assertIn("cdb.mas",
                          [x.lower() for x in rep["skipped_shared_archives"]])
            converted = sum(v["converted"] for v in
                            rep["archives"].values())
            failed = sum(v["failed"] for v in rep["archives"].values())
            self.assertEqual(converted, 465)
            self.assertEqual(failed, 0)
            adapt = rep["trk_adaptation"]
            self.assertEqual(adapt["instances_emitted"], 257)
            self.assertEqual(adapt["instances_omitted_unresolved_objfile"], 0)
            self.assertEqual(adapt["instances_skipped_nonzero_transform"], 0)
            self.assertEqual(adapt["hattarget_from_terrain_response"], 76)
            self.assertFalse(rep["aiw"]["emitted"])
            self.assertEqual(rep["aiw"]["status"], "blocked_old_schema")
            self.assertTrue((target / "ATLN1.trk").is_file())
            self.assertTrue((target / "ATLN1.gdb").is_file())
            self.assertTrue((target / "atln.gtr").is_file())
            self.assertTrue((target / "ATLNMAP.gtr").is_file())
            self.assertEqual(list(target.rglob("*.AIW")), [])
            audit = track_package_report.audit_package(
                target, sample_gmt=2)
            self.assertEqual(audit["trks"], 1)
            # skybox normalization adds skies_north.gtr MAS ref + skybox mesh refs
            self.assertEqual(audit["trk_refs"], 3)
            self.assertEqual(audit["trk_mesh_refs"], 267)
            self.assertEqual(audit["missing_trk_meshes"], [])
            self.assertEqual(audit["missing_mas"], [])
            self.assertEqual(audit["gdb_files"], 1)
            self.assertEqual(audit["gdb_problems"], [])
            self.assertEqual(audit["gmt_parse_errors"], [])
            self.assertEqual(audit["material_warnings"], 0)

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
