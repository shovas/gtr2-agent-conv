"""Fast synthetic tests for the Race07 -> GTR2 vehicle-tree pipeline."""
import sys
import os
import hashlib
import json
import tempfile
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import mas_tool  # noqa: E402
import race07_vehicle_to_gtr2 as pipeline  # noqa: E402


class Race07VehiclePipelineTest(unittest.TestCase):
    def test_pm_target_bodies_preserve_real_f12002_model(self):
        import simbin_text_tool as physics

        source = (CORPUS_ROOT / "F12002" / "Season02" / "Vehicles"
                  / "f1susp.pm")
        if not source.is_file():
            self.skipTest("F1 2002 reference corpus unavailable")
        original = source.read_bytes()
        converted, added = pipeline._add_gtr2_sp_bodies_from_pm(original)
        self.assertEqual(added, ["fuel_tank", "driver_head"])
        self.assertEqual(converted.count(b"name=fuel_tank "), 1)
        self.assertEqual(converted.count(b"name=driver_head "), 1)
        self.assertEqual(converted.replace(b"\r\n", b"").count(b"\n"), 0)
        self.assertEqual(pipeline._add_gtr2_sp_bodies_from_pm(converted),
                         (converted, []))

        # The output is one insertion: all authored body/constraint bytes
        # remain in order, and only the target helper bodies are new.
        mismatch = next(i for i, (a, b) in enumerate(zip(original, converted))
                        if a != b)
        inserted = len(converted) - len(original)
        self.assertTrue(any(
            converted[:i] + converted[i + inserted:] == original
            for i in range(max(0, mismatch - 2), mismatch + 1)))
        source_info = physics.parse_sp(original)
        target_info = physics.parse_sp(converted)
        self.assertEqual(source_info.bodies, target_info.bodies[:-2])
        self.assertEqual(source_info.bars, target_info.bars)
        self.assertEqual(source_info.joints, target_info.joints)
        self.assertNotIn("missing universal body fuel_tank",
                         physics.validate_sp(target_info))
        self.assertNotIn("missing universal body driver_head",
                         physics.validate_sp(target_info))

    def test_pm_target_bodies_existing_values_and_ambiguity(self):
        source = (b"[BODY]\nname=body mass=(602) inertia=(1,1,1)\n"
                  b"[BODY]\nname=fuel_tank mass=(2.0) inertia=(3,3,3)\n"
                  b"[JOINT]\nposbody=body negbody=fuel_tank\n")
        converted, added = pipeline._add_gtr2_sp_bodies_from_pm(source)
        self.assertEqual(added, ["driver_head"])
        self.assertIn(b"name=fuel_tank mass=(2.0) inertia=(3,3,3)",
                      converted)
        self.assertEqual(pipeline._add_gtr2_sp_bodies_from_pm(converted),
                         (converted, []))
        complete = source.replace(
            b"[JOINT]", b"[BODY]\nname=driver_head mass=(9.0) inertia=(8,8,8)\n[JOINT]")
        self.assertEqual(pipeline._add_gtr2_sp_bodies_from_pm(complete),
                         (complete, []))
        # Legacy copies of partial or interleaved PM layouts stay byte-exact
        # when no target helper can safely be inserted.
        no_body = b"[HEADER]\n// authored alternate PM layout\n"
        self.assertEqual(pipeline._add_gtr2_sp_bodies_from_pm(no_body),
                         (no_body, []))
        interleaved_complete = complete.replace(
            b"[BODY]\nname=driver_head",
            b"[JOINT]\nname=irrelevant\n[BODY]\nname=driver_head")
        self.assertEqual(
            pipeline._add_gtr2_sp_bodies_from_pm(interleaved_complete),
            (interleaved_complete, []))
        with self.assertRaisesRegex(ValueError, "interleaved"):
            pipeline._add_gtr2_sp_bodies_from_pm(
                source.replace(b"[JOINT]", b"[JOINT]\n[BODY]\nname=other\n"))
        with self.assertRaisesRegex(ValueError, "duplicate.*body"):
            pipeline._add_gtr2_sp_bodies_from_pm(
                source.replace(b"[JOINT]", b"[BODY]\nname=body\n[JOINT]"))
        with self.assertRaisesRegex(ValueError, "expected one name"):
            pipeline._add_gtr2_sp_bodies_from_pm(
                b"[BODY]\nname=body mass=(1) name=fuel_tank\n")

    def test_pm_target_body_failure_is_scoped_and_native_sp_is_unchanged(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            source = Path(td) / "source"
            source.mkdir()
            native = (b"[BODY]\r\nname=body mass=(1) inertia=(1,1,1)\r\n"
                      b"pos=(0,0,0) ori=(0,0,0)\r\n")
            (source / "Native.sp").write_bytes(native)
            (source / "Ambiguous.pm").write_bytes(
                b"[BODY]\r\nname=body mass=(1)\r\n"
                b"[BODY]\r\nname=body mass=(2)\r\n")
            target = Path(td) / "target"
            report = pipeline.convert_car(source, target, auto_embedded=False)
            self.assertEqual((target / "Native.sp").read_bytes(), native)
            self.assertFalse((target / "Ambiguous.sp").exists())
            self.assertEqual(len(report["failed_configs"]), 1)
            self.assertIn("duplicate [BODY] name body",
                          report["failed_configs"][0]["reason"])

    def test_flatten_nested_category_layout(self):
        import tempfile
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            dst = Path(td) / "FTruckModel"
            cat = dst / "FC_Teams"
            team = cat / "DF Motorsport"
            team.mkdir(parents=True)
            (dst / "Root.gtr").write_bytes(b"root")
            (cat / "Model_FC.hdc").write_text("Mass=1\r\n", encoding="latin-1")
            (cat / "Model_FC.cas").write_text(
                " SearchPath=<TEAMDIR>..\\\r\n"
                " MASFile=FC_Teams\\Model_FC.gtr\r\n", encoding="latin-1")
            (cat / "Model_FC.gtr").write_bytes(b"gtr")
            (team / "Driver.car").write_text(
                "HDVehicle=FC_Teams/Model_FC.hdc\r\n"
                "Graphics=FC_Teams/Model_FC.cas\r\n"
                "Sounds=FC_Teams/Model_FC.aud\r\n", encoding="latin-1")
            summary = pipeline._flatten_nested_category_layout(dst)
            self.assertEqual(summary["categories"], ["FC_Teams"])
            self.assertEqual(summary["conflicts"], [])
            self.assertFalse(cat.exists())
            self.assertTrue((dst / "Model_FC.hdc").is_file())
            self.assertTrue((dst / "Model_FC.gtr").is_file())
            self.assertTrue((dst / "DF Motorsport" / "Driver.car").is_file())
            car = (dst / "DF Motorsport" / "Driver.car").read_text("latin-1")
            self.assertIn("HDVehicle=Model_FC.hdc", car)
            self.assertIn("Graphics=Model_FC.cas", car)
            self.assertIn("Sounds=Model_FC.aud", car)
            cas = (dst / "Model_FC.cas").read_text("latin-1")
            self.assertIn("MASFile=Model_FC.gtr", cas)
            # Non-nested stock-like layout is left untouched.
            stock = Path(td) / "StockModel"
            (stock / "1").mkdir(parents=True)
            (stock / "Stock.gtr").write_bytes(b"g")
            (stock / "1" / "Driver.car").write_text("HDVehicle=Stock.hdc\r\n",
                                                    encoding="latin-1")
            summary2 = pipeline._flatten_nested_category_layout(stock)
            self.assertEqual(summary2["categories"], [])
            self.assertTrue((stock / "1" / "Driver.car").is_file())

    def test_relocate_origin_centered_wheel_gmt(self):
        import struct
        import gmt_format as gf
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            dst = Path(td) / "TinyTruck"
            dst.mkdir()

            def make_gmt(pts):
                record = [0] * 27
                record[1] = 0x20004011
                record[3] = len(pts)
                record[10] = 3
                vertices = b"".join(
                    struct.pack("<I6fI", i + 1, x, y, z, 0.0, 1.0, 0.0, 0)
                    for i, (x, y, z) in enumerate(pts))
                mesh = gf.GmtMesh(
                    record=gf.GmtMeshRecord(raw=record),
                    vertex_data=vertices,
                    index_data=struct.pack("<I3H", 0, 0, 1, 2))
                return gf.build_synthetic_gmt([mesh])

            wheel = make_gmt([(-0.2, -0.2, 0.0), (0.2, -0.2, 0.0),
                              (0.0, 0.2, 0.0)])
            caliper = make_gmt([(-0.05, 0.0, 0.1), (0.05, 0.0, 0.1),
                                (0.0, 0.05, 0.1)])
            archive = dst / "TinyTruck.gtr"
            mas_tool.write_archive(archive, [
                mas_tool.Entry(name="WHEEL_LF.gmt", offset=0,
                               size=len(wheel), zsize=0, data=wheel),
                mas_tool.Entry(name="CAL_LF.gmt", offset=0,
                               size=len(caliper), zsize=0, data=caliper),
            ], mas_type=0)
            (dst / "TinyTruck.sp").write_text(
                "[BODY]\r\nname=fl_wheel mass=(20) inertia=(1,1,1)\r\n"
                "pos=(1.1, 0.4, -1.4) ori=(0,0,0)\r\n"
                "[BAR]\r\nposbody=body negbody=fl_spindle pos=(0,0,0) "
                "neg=(0,0,0)\r\n", encoding="latin-1")
            (dst / "TinyTruck.hdc").write_text(
                "[SUSPENSION]\r\nPhysicalModelFile=TinyTruck.sp\r\n",
                encoding="latin-1")
            (dst / "TinyTruck.car").write_text(
                "HDVehicle=TinyTruck.hdc\r\nGraphics=TinyTruck.cas\r\n",
                encoding="latin-1")
            (dst / "TinyTruck.cas").write_text(
                "Instance=LFTIRE\r\n{\r\n MeshFile=WHEEL_LF.gmt\r\n}\r\n"
                "Instance=LFSPINDLE\r\n{\r\n MeshFile=CAL_LF.gmt\r\n}\r\n",
                encoding="latin-1")
            pos = pipeline._sp_wheel_positions(
                (dst / "TinyTruck.sp").read_bytes())
            self.assertEqual(pos["fl_wheel"], (1.1, 0.4, -1.4))
            report = pipeline._relocate_centered_wheel_gmt(dst)
            self.assertEqual(report["translated_meshes"], 2)
            self.assertEqual(report["translated_vertices"], 6)
            self.assertEqual(report["corners"], {"TinyTruck.cas": ["lf"]})
            self.assertEqual(report["offsets"]["wheel_lf.gmt"], [1.1, 0.4, -1.4])
            entries = {e.name.lower(): e for e in
                       mas_tool.read_archive(archive)[1]}
            moved = gf.parse_gmt("WHEEL_LF.gmt",
                                 mas_tool.read_member(archive, entries["wheel_lf.gmt"]))
            xs = sorted(v.x for v in moved.meshes[0].base_vertices)
            self.assertAlmostEqual(xs[0], 0.9, places=5)
            self.assertAlmostEqual(xs[1], 1.1, places=5)
            self.assertAlmostEqual(xs[2], 1.3, places=5)
            cal = gf.parse_gmt("CAL_LF.gmt",
                               mas_tool.read_member(archive, entries["cal_lf.gmt"]))
            ys = sorted(v.y for v in cal.meshes[0].base_vertices)
            self.assertAlmostEqual(ys[0], 0.4, places=5)
            # Already car-space meshes are not shifted again.
            report2 = pipeline._relocate_centered_wheel_gmt(dst)
            self.assertEqual(report2.get("translated_meshes", 0), 0)

    def test_external_shared_gtr_masfile_is_resolved_and_copied(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            teams = Path(td) / "GameData" / "Teams"
            src = teams / "GT" / "TinyCar"
            src.mkdir(parents=True)
            (src / "body.gmt").write_bytes(template)
            (src / "TinyCar.cas").write_bytes(
                b"SearchPath=<TEAMDIR>..\\\r\n"
                b"MASFile=24H_extras.GTR\r\n"
                b"MeshFile=body.gmt\r\n")
            (src / "TinyCar.hdc").write_bytes(b"Mass=1000\r\n")
            (src / "TinyCar.car").write_bytes(
                b"HDVehicle=TinyCar.hdc\r\nGraphics=TinyCar.cas\r\n")
            shared = teams / "24H_extras.GTR"
            mas_tool.write_archive(shared, [
                mas_tool.Entry(name="EXTRA.GMT", offset=0,
                               size=len(template), zsize=0, data=template)
            ], mas_type=0)
            dst = Path(td) / "converted" / "GT" / "TinyCar"
            report = pipeline.convert_car(src, dst)
            self.assertTrue(any(
                r.get("ref") == "24H_extras.GTR"
                for r in report.get("resolved_mas_refs", [])))
            cas = (dst / "TinyCar.cas").read_bytes().decode("latin-1")
            self.assertIn("MASFile=24H_extras.gtr", cas)
            self.assertTrue((dst / "24H_extras.gtr").is_file())

    def test_ancestor_graphics_gen_resolved_from_vehicles_root(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            vehicles = Path(td) / "Vehicles"
            team = vehicles / "Arrows"
            team.mkdir(parents=True)
            (vehicles / "F1CAR.GEN").write_bytes(b"// shared gen\r\n")
            veh = b"Graphics=f1car.gen\r\n"
            configs = {Path("Bo14gpxa.veh"): veh}
            found = pipeline._ancestor_graphics_gen_configs(configs, team)
            self.assertEqual(list(found), [Path("f1car.gen")])
            self.assertEqual(found[Path("f1car.gen")], b"// shared gen\r\n")
            local = dict(configs)
            local[Path("f1car.gen")] = b"local"
            self.assertEqual(
                pipeline._ancestor_graphics_gen_configs(local, team), {})
            missing = {Path("x.veh"): b"Graphics=nope.gen\r\n"}
            self.assertEqual(
                pipeline._ancestor_graphics_gen_configs(missing, team), {})

    def test_teamdir_searchpaths_ordered_before_vehdir(self):
        src = ("SearchPath=<VEHDIR>\r\nSearchPath=<TEAMDIR>\r\n"
               "SearchPath=<TEAMDIR>..\\\r\nMASFile=cdb.gtr\r\n")
        out = pipeline._order_teamdir_searchpaths(src)
        sp = [l for l in out.splitlines() if l.startswith("SearchPath")]
        self.assertEqual(sp, ["SearchPath=<TEAMDIR>", "SearchPath=<TEAMDIR>..\\",
                              "SearchPath=<VEHDIR>"])
        self.assertEqual(sorted(out.splitlines()), sorted(src.splitlines()))
        stock = "SearchPath=<TEAMDIR>..\\\r\nSearchPath=<TEAMDIR>\r\nSearchPath=<VEHDIR>\r\n"
        self.assertEqual(pipeline._order_teamdir_searchpaths(stock), stock)

    def test_ancestor_tire_brand_tbc_resolved_from_vehicles_root(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            vehicles = Path(td) / "Vehicles"
            model = vehicles / "2004 CTS"
            model.mkdir(parents=True)
            (vehicles / "Oval-CTS.tbc").write_bytes(b"TIRE BRAND")
            configs = {Path("2004_CTS.hdc"): b"TireBrand=Oval-CTS\r\n"}
            found = pipeline._ancestor_tire_brand_configs(configs, model)
            self.assertEqual(list(found), [Path("Oval-CTS.tbc")])
            self.assertEqual(found[Path("Oval-CTS.tbc")], b"TIRE BRAND")
            local = dict(configs)
            local[Path("Oval-CTS.tbc")] = b"local"
            self.assertEqual(
                pipeline._ancestor_tire_brand_configs(local, model), {})

    def test_cas_projector_texmap_resolved_from_parent_vehicles_root(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            vehicles = Path(td) / "GameData" / "Vehicles"
            src = vehicles / "TinyCar"
            src.mkdir(parents=True)
            (vehicles / "night_lightfield.tga").write_bytes(b"TGA shared projector")
            (src / "body.gmt").write_bytes(template)
            (src / "TinyCar.cas").write_bytes(
                b"SearchPath=<VEHDIR>\r\n"
                b"Projector=Headlight\r\n{\r\n"
                b"  Texmap=night_lightfield.tga\r\n}\r\n"
                b"MeshFile=body.gmt\r\n")
            (src / "TinyCar.hdc").write_bytes(b"Mass=1000\r\n")
            (src / "TinyCar.car").write_bytes(
                b"HDVehicle=TinyCar.hdc\r\nGraphics=TinyCar.cas\r\n")
            dst = Path(td) / "converted"
            report = pipeline.convert_car(src, dst)
            self.assertTrue(any(
                r.get("file") == "night_lightfield.tga"
                for r in report.get("resolved_cas_textures", [])))
            entries = {e.name.lower(): e.data for e in
                       mas_tool.read_archive(dst / "TinyCar.gtr")[1]}
            self.assertIn("night_lightfield.tga", entries)
            self.assertEqual(entries["night_lightfield.tga"],
                             b"TGA shared projector")

    def test_synthetic_car_tree(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        gmt_template = _find_gtr2_gmt_template()
        if gmt_template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "source" / "TinyCar"
            (src / "52").mkdir(parents=True)
            (src / "body.gmt").write_bytes(gmt_template)
            (src / "body.dds").write_bytes(b"DDS " + b"\0" * 124)
            (src / "TinyCar.inccar").write_bytes(
                b"HDVehicle=TinyCar.hdc\r\n"
                b"SteeringWheelAxis=(0.0,0.2,1.0)\r\n"
                b"ExternalDriverPosition=(0.1,0.2,0.3)\r\n")
            (src / "TinyCar.cas").write_bytes(
                b" SearchPath=<TEAMDIR>\r\n"
                b"Instance=SLOT<ID>\r\n{\r\n"
                b"  MeshFile=body.gmt\r\n}\r\n")
            (src / "52" / "00052_TinyCar.car").write_bytes(
                b"include=..\\TinyCar.inccar\r\nNumber=00052\r\n")
            (src / "TinyCar.hdc").write_bytes(b"ReplayQuality=1\r\n")
            (src / "TinyCar.eng").write_bytes(
                b"RPMTorque=(0,0,0)\r\nRPMTorque=(6000,0,300)\r\n")

            dst = Path(td) / "converted"
            report = pipeline.convert_car(src, dst)
            self.assertEqual(report["meshes"], 1)
            self.assertEqual(report["failed_meshes"], [])
            self.assertEqual(report["car_stubs"], 1)

            result = pipeline.validate_output(dst)
            self.assertTrue(result["ok"], result["errors"])
            text = (dst / "52" / "00052_TinyCar.car").read_bytes().decode("latin-1")
            self.assertNotIn("include=", text)
            self.assertIn("SteeringWheelAxis=(0.0,0.2,1.0)", text)
            self.assertIn("ExternalDriverPosition=(0.1,0.2,0.3)", text)
            self.assertIn("MASFile=TinyCar.gtr",
                          (dst / "TinyCar.cas").read_bytes().decode("latin-1"))
            names = {e.name for e in mas_tool.read_archive(dst / "TinyCar.gtr")[1]}
            self.assertIn("body.gmt", names)
            self.assertIn("body.dds", names)

    def test_commented_meshfile_lines_are_not_dependencies(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "source" / "TinyCar"
            src.mkdir(parents=True)
            (src / "body.gmt").write_bytes(template)
            (src / "TinyCar.cas").write_bytes(
                b" SearchPath=<TEAMDIR>\r\n"
                b"// MeshFile=DISABLED_WING.gmt\r\n"
                b"/* MeshFile=DISABLED_OLD.gmt */\r\n"
                b"  MeshFile=body.gmt\r\n")
            report = pipeline.convert_car(src, Path(td) / "converted")
            self.assertEqual(report["unresolved_cas_refs"], [])
            names = {e.name.lower() for e in mas_tool.read_archive(
                Path(td) / "converted" / "TinyCar.gtr")[1]}
            self.assertIn("body.gmt", names)
            self.assertNotIn("disabled_wing.gmt", names)

    def test_nested_includes_are_fully_expanded(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "source" / "TinyCar"
            src.mkdir(parents=True)
            (src / "body.gmt").write_bytes(template)
            (src / "base.inccar").write_bytes(b"HDVehicle=base.hdc\r\n")
            (src / "outer.inccar").write_bytes(
                b"include=base.inccar\r\nSounds=outer.aud\r\n")
            (src / "base.hdc").write_bytes(b"mass=1000\r\n")
            (src / "outer.aud").write_bytes(b"VS_INSIDE_COAST_ENGINE_1=a.wav\r\n")
            (src / "TinyCar.eng").write_bytes(
                b"RPMTorque=(0,0,0)\r\nRPMTorque=(6000,0,300)\r\n")
            (src / "TinyCar.cas").write_bytes(b"  MeshFile=body.gmt\r\n")
            (src / "TinyCar.car").write_bytes(
                b"include=outer.inccar\r\nNumber=1\r\n")
            dst = Path(td) / "converted"
            report = pipeline.convert_car(src, dst)
            text = (dst / "TinyCar.car").read_bytes().decode("latin-1")
            self.assertNotIn("include=", text)
            self.assertIn("HDVehicle=base.hdc", text)
            self.assertIn("Sounds=outer.aud", text)
            self.assertTrue(pipeline.validate_output(dst)["ok"])

    def test_include_without_final_newline_preserves_parent_line_boundary(self):
        from source_vfs import SourceVFS

        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            parent = root / "Driver.car"
            child = root / "Zonda.inccar"
            child.write_bytes(b"// final included comment")
            parent.write_bytes(b"include=Zonda.inccar\r\nGenString=2\r\n")
            expected = b"// final included comment\r\nGenString=2\r\n"
            self.assertEqual(pipeline._expand_includes(parent, parent.read_bytes()),
                             expected)

            for ending in (b"\n", b"\r"):
                parent.write_bytes(b"include=Zonda.inccar" + ending +
                                   b"GenString=2" + ending)
                self.assertEqual(
                    pipeline._expand_includes(parent, parent.read_bytes()),
                    b"// final included comment" + ending +
                    b"GenString=2" + ending)
            parent.write_bytes(b"include=Zonda.inccar\r\n")
            self.assertEqual(pipeline._expand_includes(parent, parent.read_bytes()),
                             b"// final included comment")
            parent.write_bytes(b"include=Zonda.inccar\r\nGenString=2\r\n")

            vfs = SourceVFS.from_source(
                root, overlays={Path("Zonda.inccar"): b"// overlay comment"},
                auto_embedded=False, prefer_overlay=True)
            self.assertEqual(pipeline._expand_includes(
                parent, parent.read_bytes(), vfs=vfs, rel=Path("Driver.car")),
                b"// overlay comment\r\nGenString=2\r\n")
            self.assertEqual(child.read_bytes(), b"// final included comment")

            parent.write_bytes(b"include=Zonda.inccar\r\n\r\nGenString=2\r\n")
            self.assertEqual(pipeline._expand_includes(parent, parent.read_bytes()),
                             b"// final included comment\r\nGenString=2\r\n")
            parent.write_bytes(b"include=Zonda.inccar\r\n  \r\nGenString=2\r\n")
            self.assertEqual(pipeline._expand_includes(parent, parent.read_bytes()),
                             b"// final included comment  \r\nGenString=2\r\n")
            child.write_bytes(b"// already terminated\n")
            parent.write_bytes(b"include=Zonda.inccar\r\n\r\nGenString=2\r\n")
            self.assertEqual(pipeline._expand_includes(parent, parent.read_bytes()),
                             b"// already terminated\n\r\nGenString=2\r\n")

            inner = root / "inner.inccar"
            outer = root / "outer.inccar"
            inner.write_bytes(b"// nested comment")
            outer.write_bytes(b"include=inner.inccar\r\nSounds=car.aud")
            parent.write_bytes(b"include=outer.inccar\r\nGenString=2\r\n")
            self.assertEqual(pipeline._expand_includes(parent, parent.read_bytes()),
                             b"// nested comment\r\nSounds=car.aud\r\n"
                             b"GenString=2\r\n")
            nested_vfs = SourceVFS.from_source(root, auto_embedded=False)
            self.assertEqual(pipeline._expand_includes(
                parent, parent.read_bytes(), vfs=nested_vfs,
                rel=Path("Driver.car")),
                b"// nested comment\r\nSounds=car.aud\r\nGenString=2\r\n")

    def test_style_token_meshref_accepts_numbered_variants(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "source" / "TinyCar"
            src.mkdir(parents=True)
            for n in (1, 2):
                (src / f"WHEEL_STYLE{n}.gmt").write_bytes(template)
            (src / "TinyCar.cas").write_bytes(
                b" SearchPath=<TEAMDIR>\r\n"
                b"  MeshFile=WHEEL_STYLE<1>.gmt\r\n")
            dst = Path(td) / "converted"
            report = pipeline.convert_car(src, dst)
            self.assertEqual(report["unresolved_cas_refs"], [])
            names = {e.name.lower() for e in mas_tool.read_archive(
                dst / "TinyCar.gtr")[1]}
            self.assertTrue({"wheel_style1.gmt", "wheel_style2.gmt"} <= names)

    def test_selected_style_choices_fetch_only_unique_declared_donor(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            teams = Path(td) / "GameData" / "Teams"
            src = teams / "STCC" / "TinyCar"
            donor = teams / "WTCC_2007" / "Shared"
            src.mkdir(parents=True)
            donor.mkdir(parents=True)
            (src / "WHEEL_STYLE2.gmt").write_bytes(template)
            (src / "BODY.gmt").write_bytes(template)
            (donor / "WHEEL_STYLE1.gmt").write_bytes(template)
            (src / "TinyCar.cas").write_bytes(
                b" SearchPath=<VEHDIR>WTCC_2007\\Shared\\\r\n"
                b"  MeshFile=WHEEL_STYLE<1>.gmt\r\n"
                b"  MeshFile=BODY.gmt\r\n")
            for n in (1, 2):
                (src / f"Driver{n}.car").write_bytes(
                    f"Graphics=TinyCar.cas\r\nGenString={n}\r\n".encode("ascii"))

            def build(label):
                dst = Path(td) / label
                result = pipeline.convert_car(src, dst)
                meshes = {e.name.lower(): e.data for e in
                          mas_tool.read_archive(dst / "TinyCar.gtr")[1]
                          if e.name.lower().startswith("wheel_style") or
                          e.name.lower() == "body.gmt"}
                return result, meshes

            source_before = {p: p.read_bytes() for p in
                             (src / "WHEEL_STYLE2.gmt", src / "BODY.gmt",
                              donor / "WHEEL_STYLE1.gmt")}
            good, meshes = build("good")
            self.assertEqual(good["unresolved_cas_refs"], [])
            self.assertEqual(set(meshes), {"wheel_style1.gmt", "wheel_style2.gmt",
                                           "body.gmt"})
            self.assertEqual(meshes["wheel_style2.gmt"], template)
            self.assertEqual(meshes["wheel_style1.gmt"], template)
            self.assertEqual(meshes["body.gmt"], template)
            self.assertEqual({p: p.read_bytes() for p in source_before}, source_before)
            self.assertEqual(
                [Path(r["source"]) for r in good["resolved_search"]
                 if r["ref"].lower() == "wheel_style1.gmt"], [donor / "WHEEL_STYLE1.gmt"])

            (donor / "WHEEL_STYLE1.gmt").unlink()
            absent, meshes = build("absent")
            self.assertIn("WHEEL_STYLE<1>.gmt", absent["unresolved_cas_refs"])
            self.assertEqual(set(meshes), {"wheel_style2.gmt", "body.gmt"})

            (donor / "WHEEL_STYLE1.gmt").write_bytes(template)
            other = teams / "Other"
            other.mkdir()
            (other / "WHEEL_STYLE1.gmt").write_bytes(template)
            (src / "TinyCar.cas").write_bytes(
                b" SearchPath=<VEHDIR>WTCC_2007\\Shared\\\r\n"
                b" SearchPath=<VEHDIR>Other\\\r\n"
                b"  MeshFile=WHEEL_STYLE<1>.gmt\r\n"
                b"  MeshFile=BODY.gmt\r\n")
            ambiguous, meshes = build("ambiguous")
            self.assertIn("WHEEL_STYLE<1>.gmt", ambiguous["unresolved_cas_refs"])
            self.assertEqual(set(meshes), {"wheel_style2.gmt", "body.gmt"})

    def test_selected_multi_position_style_and_unknown_consumers_veto(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            teams = Path(td) / "GameData" / "Teams"
            src = teams / "TinyCar"
            donor = teams / "Donor"
            src.mkdir(parents=True)
            donor.mkdir(parents=True)
            (src / "BODY2.gmt").write_bytes(template)
            (donor / "BODYAB.gmt").write_bytes(template)
            (src / "TinyCar.cas").write_bytes(
                b"SearchPath=<VEHDIR>Donor\\\r\n"
                b"MeshFile=BODY<12>.gmt\r\n")
            car = src / "Driver.car"
            car.write_bytes(b"Graphics=TinyCar.cas\r\nGenString=AB\r\n")

            def run(label):
                dst = Path(td) / label
                result = pipeline.convert_car(src, dst)
                names = {e.name.lower() for e in mas_tool.read_archive(
                    dst / "TinyCar.gtr")[1]}
                return result, names

            good, names = run("good")
            self.assertEqual(good["unresolved_cas_refs"], [])
            self.assertTrue({"body2.gmt", "bodyab.gmt"} <= names)

            (donor / "BODYA_STYLEB.gmt").write_bytes(template)
            (src / "TinyCar.cas").write_bytes(
                b"SearchPath=<VEHDIR>Donor\\\r\n"
                b"MeshFile=BODY<1>_STYLE<2>.gmt\r\n")
            multiple, names = run("multiple-tokens")
            self.assertEqual(multiple["unresolved_cas_refs"], [])
            self.assertIn("bodya_styleb.gmt", names)
            (src / "TinyCar.cas").write_bytes(
                b"SearchPath=<VEHDIR>Donor\\\r\n"
                b"MeshFile=BODY<12>.gmt\r\n")

            car.write_bytes(b"Graphics=TinyCar.cas\r\nGenString=A\r\n")
            short, names = run("short")
            self.assertIn("BODY<12>.gmt", short["unresolved_cas_refs"])
            self.assertIn("body2.gmt", names)
            self.assertNotIn("bodyab.gmt", names)

            car.write_bytes(b"Graphics=TinyCar.cas\r\nGenString=AB\r\n")
            (donor / "BODYAB.gmt").unlink()
            mas_tool.write_archive(src / "unmounted.mas", [mas_tool.Entry(
                name="BODYAB.GMT", offset=0, size=len(template), zsize=0,
                data=template)], mas_type=0)
            unmounted, names = run("unmounted")
            self.assertIn("BODY<12>.gmt", unmounted["unresolved_cas_refs"])
            self.assertNotIn("bodyab.gmt", names)

            (src / "TinyCar.cas").write_bytes(
                b"SearchPath=<VEHDIR>Donor\\\r\n"
                b"MASFile=unmounted.mas\r\n"
                b"MeshFile=BODY<12>.gmt\r\n")
            mounted, names = run("mounted")
            self.assertEqual(mounted["unresolved_cas_refs"], [])
            self.assertNotIn("bodyab.gmt", names)

            (src / "TinyCar.cas").unlink()
            for folder in ("A", "B"):
                cas = src / folder / "TinyCar.cas"
                cas.parent.mkdir()
                cas.write_bytes(b"MeshFile=BODY<12>.gmt\r\n")
            ambiguous, _ = run("ambiguous-consumer")
            self.assertIn("BODY<12>.gmt", ambiguous["unresolved_cas_refs"])

    def test_style_token_midname_accepts_numbered_variants(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "source" / "TinyCar"
            src.mkdir(parents=True)
            for n in (1, 2):
                (src / f"LIGHT_STYLE{n}_LF_A.gmt").write_bytes(template)
            (src / "TinyCar.cas").write_bytes(
                b" SearchPath=<TEAMDIR>\r\n"
                b"  MeshFile=LIGHT_STYLE<1>_LF_A.gmt\r\n")
            dst = Path(td) / "converted"
            report = pipeline.convert_car(src, dst)
            self.assertEqual(report["unresolved_cas_refs"], [])

    def test_style_token_resolves_variants_from_corpus(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Teams"
            src = root / "VariantCar"
            src.mkdir(parents=True)
            (src / "VariantCar.cas").write_bytes(
                b"  MeshFile=SHARED_WHEEL_STYLE<1>.gmt\r\n")
            other = root / "Other"
            other.mkdir()
            for n in (1, 2):
                (other / f"SHARED_WHEEL_STYLE{n}.gmt").write_bytes(template)
            dst = Path(td) / "converted"
            report = pipeline.convert_car(src, dst)
            self.assertEqual(report["unresolved_cas_refs"], [])
            self.assertEqual(
                {item["ref"] for item in report["resolved_corpus"]},
                {"shared_wheel_style1.gmt", "shared_wheel_style2.gmt"})
            names = {e.name.lower() for e in mas_tool.read_archive(
                dst / "VariantCar.gtr")[1]}
            self.assertIn("shared_wheel_style1.gmt", names)

    def test_cas_searchpath_resolves_ambiguous_mesh(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        import hashlib
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Teams"
            src = root / "VariantCar"
            src.mkdir(parents=True)
            (src / "VariantCar.cas").write_bytes(
                b" SearchPath=<VEHDIR>WantedTeam\\\r\n"
                b"  MeshFile=SHARED_BODY.gmt\r\n")
            wanted = root / "WantedTeam"
            wanted.mkdir()
            (wanted / "SHARED_BODY.gmt").write_bytes(template)
            other = root / "OtherTeam"
            other.mkdir()
            (other / "SHARED_BODY.gmt").write_bytes(template + b"other")
            dst = Path(td) / "converted"
            report = pipeline.convert_car(src, dst)
            self.assertEqual(report["unresolved_cas_refs"], [])
            self.assertEqual(report["resolved_search"][0]["ref"].lower(),
                             "shared_body.gmt")
            entries = mas_tool.read_archive(dst / "VariantCar.gtr")[1]
            mesh = next(e for e in entries if e.name.lower() == "shared_body.gmt")
            self.assertEqual(hashlib.sha256(mesh.data).digest(),
                             hashlib.sha256(template).digest())

    def test_shared_tirebrand_restores_tire_radius(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Teams"
            src = root / "TinyCar"
            src.mkdir(parents=True)
            (src / "body.gmt").write_bytes(template)
            (src / "TinyCar.cas").write_bytes(b"  MeshFile=body.gmt\r\n")
            (src / "TinyCar.eng").write_bytes(
                b"RPMTorque=( 0, 0, 0)\nRPMTorque=( 6000, 0, 300)\n")
            (src / "TinyCar.hdc").write_bytes(
                b"mass=1000\nTireBrand=SHARED_TIRE\n")
            other = root / "Other"
            other.mkdir()
            (other / "SHARED_TIRE.tyr").write_bytes(
                b"radius=0.3\nspringbase=60000\n")
            dst = Path(td) / "converted"
            report = pipeline.convert_car(src, dst)
            self.assertEqual(report["resolved_tires"][0]["brand"], "SHARED_TIRE")
            self.assertTrue((dst / "SHARED_TIRE.tyr").is_file())
            self.assertEqual(report["physics"]["values"]["tire_radius_m"], 0.3)
            self.assertNotIn("missing/invalid tire radius",
                             report["physics"]["warnings"])

    def test_shared_tirebrand_prefers_series_ancestor(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            teams = Path(td) / "Teams"
            src = teams / "SeriesA" / "Car"
            src.mkdir(parents=True)
            (src / "body.gmt").write_bytes(template)
            (src / "Car.cas").write_bytes(b"MeshFile=body.gmt\r\n")
            (src / "Car.eng").write_bytes(
                b"RPMTorque=(0,0,0)\r\nRPMTorque=(6000,0,300)\r\n")
            (src / "Car.hdc").write_bytes(
                b"mass=1000\r\nTireBrand=SeriesTire\r\n")
            (teams / "SeriesA" / "SeriesTire.tyr").write_bytes(
                b"radius=0.33\r\nspringbase=70000\r\n")
            other = teams / "SeriesB" / "Other"
            other.mkdir(parents=True)
            (other / "SeriesTire.tyr").write_bytes(
                b"radius=0.41\r\nspringbase=50000\r\n")
            dst = Path(td) / "converted"
            report = pipeline.convert_car(src, dst, auto_embedded=False)
            self.assertEqual(report["physics"]["values"]["tire_radius_m"], 0.33)
            self.assertTrue(any(
                "SeriesA" in str(r.get("source"))
                for r in report["resolved_tires"]))

    def test_corpus_fallback_decrypts_shared_mesh(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        import jca_crypt
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Teams"
            src = root / "TinyCar"
            src.mkdir(parents=True)
            (src / "TinyCar.cas").write_bytes(
                b" SearchPath=<TEAMDIR>\r\n"
                b"Instance=SLOT<ID>\r\n{\r\n  MeshFile=SHARED.gmt\r\n}\r\n")
            other = root / "Other"
            other.mkdir()
            (other / "SHARED.gmt").write_bytes(jca_crypt.encrypt_bytes(template))

            dst = Path(td) / "converted"
            report = pipeline.convert_car(src, dst)
            self.assertEqual(report["resolved_corpus"][0]["ref"], "SHARED.gmt")
            entries = mas_tool.read_archive(dst / "TinyCar.gtr")[1]
            shared = next(e for e in entries if e.name == "SHARED.gmt")
            self.assertNotEqual(shared.data[:4], b"\x0f\xb1\xff\xff")
            self.assertEqual(shared.data[8:24].hex(),
                             "c8cfd2d8ced8e6c3d6ded8bebba7bf90")

    def test_car_keys_driver_pitgroup_engine_and_hdc_tire_settings(self):
        # Client-verified fixes: Driver=/Driver2= keys, placeholder
        # PitGroup/Engine cleanup, per-axle tire compound settings.
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "source" / "TinyCar"
            (src / "52").mkdir(parents=True)
            (src / "body.gmt").write_bytes(template)
            (src / "TinyCar.cas").write_bytes(
                b" SearchPath=<TEAMDIR>\r\n"
                b"MeshFile=body.gmt ShadowObject=(Static, Solid, 16, 16, Null, ZBuffer)\r\n"
                b"MeshFile=body.gmt ShadowObject=TRUE\r\n")
            (src / "TinyCar.hdc").write_bytes(
                b"[SUSPENSION]\r\n"
                b"TireBrand=SHARED_TIRE\r\nTireCompoundSetting=2\r\n"
                b"[DIFFUSER]\r\n"
                b"DiffuserBase=(0.0, 0.0, 0.0)\r\n"
                b"[FRONTLEFT]\r\n//SpringMult=0.94\r\n")
            (src / "52" / "00052_TinyCar.car").write_bytes(
                b'HDVehicle=TinyCar.hdc\r\n'
                b'Driver1="Andy Priaulx"\r\n'
                b'driver2 = "Joerg Mueller"\r\n'
                b'PitGroup="PITGROUP_UPDATE_ME""\r\n'
                b'Engine="ENGINE_UPDATE_ME"\r\n'
                b'Engine=I4_ID\r\n')
            dst = Path(td) / "converted"
            pipeline.convert_car(src, dst)
            car = (dst / "52" / "00052_TinyCar.car") \
                .read_bytes().decode("latin-1")
            self.assertIn('Driver = "Andy Priaulx"', car)
            self.assertIn('Driver2 = "Joerg Mueller"', car)
            self.assertIn('PitGroup = ""', car)
            self.assertNotIn("UPDATE_ME", car)
            self.assertIn("Engine=I4_ID", car)
            hdc = (dst / "TinyCar.hdc").read_bytes().decode("latin-1")
            self.assertIn("FrontTireCompoundSetting=2", hdc)
            self.assertIn("RearTireCompoundSetting=2", hdc)
            self.assertIn("CGOffsetX=0.000", hdc)
            self.assertIn("DamperMult=1.0", hdc)
            self.assertIn("SpringMult=0.94", hdc)
            self.assertIn("CorrectedInnerSuspHeight=-1", hdc)
            self.assertIn("AllowNoAntiSway=1", hdc)
            self.assertIn("RearAntiSwayRate=(0.0, 0.0)", hdc)
            self.assertIn("DiffuserRake=(0.005, -5.0, 150.0)", hdc)
            self.assertIn("DiffuserLimits=(0.010, 0.100, 0.055)", hdc)
            self.assertIn("DiffuserStall=(0.0, 1.0)", hdc)
            cas = (dst / "TinyCar.cas").read_bytes().decode("latin-1")
            self.assertIn("AmbientShadA.dds", cas)
            self.assertNotIn(", Null,", cas)
            self.assertIn(
                "ShadowObject=(TRUE,SOLID,128,128,AmbientShadA.dds)", cas)
            self.assertNotIn("ShadowObject=TRUE", cas)

    def test_shared_gearfile_relative_ref_emitted(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Teams"
            src = root / "TinyCar"
            (src).mkdir(parents=True)
            (root / "wtcc_2007").mkdir()
            (root / "wtcc_2007" / "WTCC_ratios.grb").write_bytes(
                b"[GEAR_RATIOS]\nratio=(10,40)\n")
            (src / "body.gmt").write_bytes(template)
            (src / "TinyCar.cas").write_bytes(b"  MeshFile=body.gmt\r\n")
            (src / "TinyCar.hdc").write_bytes(
                b'mass=1000\nGearFile="..\\wtcc_2007\\WTCC_ratios.grb"\n')
            dst = Path(td) / "converted" / "TinyCar"
            report = pipeline.convert_car(src, dst)
            self.assertEqual(len(report["resolved_shared_refs"]), 1)
            emitted = Path(td) / "converted" / "wtcc_2007" / "WTCC_ratios.grb"
            self.assertTrue(emitted.is_file())
            self.assertIn(b"[GEAR_RATIOS]", emitted.read_bytes())

    def test_texture_param_fix_only_patches_six_pairs(self):
        import struct
        def record(namefield, p2, p3, sig0=0x20014, sig1=6):
            buf = bytearray(160)
            buf[0:len(namefield)] = namefield
            struct.pack_into("<IIII", buf, 64, sig0, sig1, p2, p3)
            return bytes(buf)
        clean = record(b"BMW_320SI_BODY_D.DDS\x00", 1, 1)
        frag = record(b"BMW_320si_WHEEL_STYLE1\x002.DDS\x00", 6, 6)
        bad = record(b"SOME_TEX.DDS\x00", 6, 6, sig0=0x9999)
        # Alternate record family (24/0xFFFFFFFF): gate 2 or 16 -> 1.
        fmtb2 = record(b"BMW_320si_LIGHTS1.DDS\x00", 2, 2,
                       sig0=24, sig1=0xFFFFFFFF)
        fmtb16 = record(b"BFA3.DDS\x00", 16, 16,
                        sig0=24, sig1=0xFFFFFFFF)
        data = clean + frag + bad + fmtb2 + fmtb16
        out = pipeline._fix_gmt_texture_params(data)
        self.assertEqual(struct.unpack_from("<II", out, 72), (1, 1))
        # Gate word normalized; blob count preserved (stream stays in sync).
        self.assertEqual(struct.unpack_from("<II", out, 160 + 72), (3, 6))
        self.assertEqual(struct.unpack_from("<II", out, 320 + 72), (6, 6))
        self.assertEqual(struct.unpack_from("<IIII", out, 480 + 64),
                         (24, 0xFFFFFFFF, 1, 2))
        self.assertEqual(struct.unpack_from("<IIII", out, 640 + 64),
                         (24, 0xFFFFFFFF, 1, 16))

    def test_stage_name_fix_only_in_name_fields(self):
        field = b"L0NOLIGHTINGT0".ljust(64, b"\0")
        data = b"XX" + field + b"YYL0NOLIGHTINGT0ZZ"
        out = pipeline._fix_gmt_stage_names(data)
        self.assertEqual(out[2:66], b"L0NOLIGHTING".ljust(64, b"\0"))
        self.assertTrue(out.endswith(b"YYL0NOLIGHTINGT0ZZ"))

    def test_fresnel_stage_name_fix(self):
        field = b"L2CMAPSPECMAPFRESNELT0".ljust(64, b"\0")
        data = b"XX" + field + b"YY"
        out = pipeline._fix_gmt_stage_names(data)
        self.assertEqual(out[2:66],
                         b"L2CMAPSPECMAPADDGRAYSCALEREFLECTT0".ljust(64, b"\0"))

    def test_join_split_texture_fields(self):
        import struct
        buf = bytearray(160)
        buf[0:9] = b"BFA\x003.DDS\x00"
        struct.pack_into("<II", buf, 64, 24, 0xFFFFFFFF)
        data = b"\x00\x00" + bytes(buf)
        out = pipeline._join_split_texture_fields(data)
        self.assertEqual(len(out), len(data))
        self.assertEqual(out[2:66], b"BFA3.DDS\x00".ljust(64, b"\0"))
        # Standard texture-record signature: loader reconstructs the
        # split name itself, so the field must stay split.
        buf2 = bytearray(buf)
        struct.pack_into("<II", buf2, 64, 0x20014, 6)
        self.assertEqual(pipeline._join_split_texture_fields(bytes(buf2)),
                         bytes(buf2))
        # Non-zero padding after the match: not a name field, untouched.
        bad = bytearray(buf)
        bad[20] = ord("Z")
        self.assertEqual(pipeline._join_split_texture_fields(bytes(bad)),
                         bytes(bad))

    def test_prefixed_dds_registers_unprefixed_alias(self):
        entries = {}
        pipeline._add_archive(entries, "00016_BMW_320si_WHEEL_STYLE100.dds",
                              b"dds-bytes")
        self.assertIn("bmw_320si_wheel_style100.dds", entries)
        self.assertEqual(entries["bmw_320si_wheel_style100.dds"][1],
                         b"dds-bytes")

    def test_constructed_texture_names_resolved(self):
        """basename+fragment fields (incl. car-number-prefixed files)
        resolve to the constructed names the client loader asks for."""
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            shared = root / "shared"
            shared.mkdir()
            (shared / "MOTEC_LED_RED01.BMP").write_bytes(b"red01")
            (shared / "00016_BMW_320si_WHEEL_STYLE102.dds").write_bytes(b"s102")
            index = {p.name.lower(): p for p in shared.iterdir()}
            gmt = (b"\x00\x00MOTEC_LED_RED\x001.BMP\x00\x00\x00"
                   b"BMW_320si_WHEEL_STYLE1\x002.DDS\x00TAIL")
            entries = {"steering.gmt": ("STEERING.gmt", gmt)}
            report = {"unresolved_textures": [], "resolved_textures": []}
            src = root / "GameData" / "Teams" / "Car"
            pipeline._resolve_material_textures(src, entries, [index], report)
            self.assertIn("motec_led_red01.bmp", entries)
            self.assertIn("bmw_320si_wheel_style102.dds", entries)
            self.assertEqual(entries["bmw_320si_wheel_style102.dds"][1],
                             b"s102")
            # Sibling loader forms are aliased to the resolved data.
            self.assertIn("motec_led_red1.bmp", entries)
            self.assertIn("bmw_320si_wheel_style12.dds", entries)
            self.assertIn("bmw_320si_wheel_style1.dds", entries)
            self.assertEqual(entries["bmw_320si_wheel_style12.dds"][1],
                             b"s102")

    def test_spaced_active_texture_requires_unique_declared_exact_file(self):
        from types import SimpleNamespace

        tex = "PI STEERINGDASH_REDLIGHT01.DDS"
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            declared = root / "declared"
            declared.mkdir()
            source = declared / tex
            source.write_bytes(b"source texture")
            material = SimpleNamespace(strings=[])
            fake_gmt = SimpleNamespace(materials=[material])
            entries = {"mesh.gmt": ("mesh.gmt", b"mesh junk OTHER NAME.DDS")}
            report = {"unresolved_textures": [], "resolved_textures": []}
            with mock.patch.object(pipeline, "parse_gmt", return_value=fake_gmt), \
                 mock.patch.object(pipeline.gmt_format, "material_texture_records",
                                   return_value=[{"name": tex}]):
                pipeline._resolve_material_textures(root / "car", entries, [], report,
                                                    space_search_dirs=[declared])
            self.assertEqual(entries[tex.lower()][1], b"source texture")
            self.assertNotIn("other name.dds", entries)

            # Ambiguous or absent declared candidates cannot borrow a corpus
            # file, even when one would otherwise be available by basename.
            duplicate = root / "duplicate"
            duplicate.mkdir()
            (duplicate / tex).write_bytes(b"different")
            self.assertEqual(pipeline._space_texture_search_dirs([[declared]]),
                             [declared])
            cross_cas = pipeline._space_texture_search_dirs([[declared], [duplicate]])
            self.assertEqual(cross_cas, [])
            for dirs in ([declared, duplicate], cross_cas):
                entries = {"mesh.gmt": ("mesh.gmt", b"irrelevant")}
                report = {"unresolved_textures": [], "resolved_textures": []}
                with mock.patch.object(pipeline, "parse_gmt", return_value=fake_gmt), \
                     mock.patch.object(pipeline.gmt_format, "material_texture_records",
                                       return_value=[{"name": tex}]):
                    pipeline._resolve_material_textures(root / "car", entries, [], report,
                                                        space_search_dirs=dirs)
                self.assertNotIn(tex.lower(), entries)
                self.assertIn(tex, report["unresolved_textures"])

    def test_emit_loose_wheel_copies(self):
        """Wheel-family GMTs + their textures are emitted loose beside
        the .cas (root and .car subdirs) for the pit-crew loader."""
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            dst = Path(td) / "Car"
            (dst / "52").mkdir(parents=True)
            (dst / "52" / "Car.cas").write_bytes(b"x")
            entries = {
                "car_wheel_lf.gmt": ("CAR_WHEEL_LF.gmt",
                                     b"\x00CAR_WHEEL_STYLE1\x002.DDS\x00"),
                "car_body.gmt": ("CAR_BODY.gmt", b"body"),
                "car_wheel_style102.dds": ("CAR_WHEEL_STYLE102.dds", b"tex"),
                "emap.dds": ("EMAP.DDS", b"emap"),
            }
            report = {}
            pipeline._emit_loose_wheel_copies(dst, entries, report)
            self.assertTrue((dst / "CAR_WHEEL_LF.gmt").is_file())
            self.assertTrue((dst / "52" / "CAR_WHEEL_LF.gmt").is_file())
            self.assertTrue((dst / "CAR_WHEEL_STYLE102.dds").is_file())
            self.assertFalse((dst / "CAR_BODY.gmt").exists())
            self.assertEqual(report["loose_wheel_copies"], 4)

    def test_archive_suffix_alias(self):
        entries = {"2002_windows_d.dds": ("2002_Windows_D.dds", b"win")}
        self.assertEqual(
            pipeline._archive_suffix_alias(entries, "windows_d.dds"), b"win")
        self.assertIsNone(
            pipeline._archive_suffix_alias(entries, "ows_d.dds"))
        entries["2003_windows_d.dds"] = ("2003_Windows_D.dds", b"win2")
        self.assertIsNone(
            pipeline._archive_suffix_alias(entries, "windows_d.dds"))

    def test_material_texture_resolves_from_vfs_archived_image(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            entries = {
                "mesh.gmt": ("mesh.gmt", b"\x00\x00BODY.TGA\x00TAIL"),
                "body.dds": ("body.dds", b"vfs-image"),
            }
            report = {"unresolved_textures": [], "resolved_textures": []}
            src = Path(td) / "GameData" / "Teams" / "Car"
            pipeline._resolve_material_textures(src, entries, [{}], report)
            self.assertIn("body.tga", entries)
            self.assertEqual(entries["body.tga"][1], b"vfs-image")
            self.assertTrue(any("archive-stem" in str(r.get("source"))
                                for r in report["resolved_textures"]))

    def test_shared_gear_and_tire_resolve_via_vfs_overlay(self):
        from source_vfs import SourceVFS
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            src = base / "Teams" / "Car"
            src.mkdir(parents=True)
            overlay = {
                "../Series/Ratios.grb": b"gear-table",
                "OverlayTires.tyr": b"tire-def",
            }
            vfs = SourceVFS.from_source(
                src, overlays=overlay, auto_embedded=False)
            configs = {Path("Car.hdc"): (
                b"GearFile=..\\Series\\Ratios.grb\r\n"
                b"TireBrand=OverlayTires\r\n")}
            dst = base / "converted" / "Car"
            dst.mkdir(parents=True)
            report = {"resolved_shared_refs": [],
                      "unresolved_shared_refs": [], "resolved_tires": []}
            pipeline._resolve_shared_gear_files(
                src, dst, configs, report, vfs=vfs)
            pipeline._resolve_shared_tires(
                src, dst, configs, report, vfs=vfs)
            self.assertEqual(report["unresolved_shared_refs"], [])
            gear = base / "converted" / "Series" / "Ratios.grb"
            self.assertEqual(gear.read_bytes(), b"gear-table")
            self.assertTrue(any(r["ref"].lower().endswith("ratios.grb")
                                for r in report["resolved_shared_refs"]))
            self.assertEqual((dst / "OverlayTires.tyr").read_bytes(),
                             b"tire-def")
            self.assertEqual(
                (dst.parent / "OverlayTires.tyr").read_bytes(), b"tire-def")
            self.assertEqual(report["resolved_tires"][0]["brand"],
                             "OverlayTires")

    def test_constructed_name_aliases_archived_prefixed_copy(self):
        """Bare texture name satisfied by an archived prefixed copy
        (2002_Windows_D.dds archived, WINDOWS_D.DDS referenced)."""
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            entries = {
                "win.gmt": ("WIN.gmt", b"\x00\x00WINDOWS_D.DDS\x00TAIL"),
                "2002_windows_d.dds": ("2002_Windows_D.dds", b"win-bytes"),
            }
            report = {"unresolved_textures": [], "resolved_textures": []}
            src = Path(td) / "GameData" / "Teams" / "Car"
            pipeline._resolve_material_textures(src, entries, [{}], report)
            self.assertIn("windows_d.dds", entries)
            self.assertEqual(entries["windows_d.dds"][1], b"win-bytes")

    def test_preserves_real_car_values(self):
        """Template keys are added only when absent, never overwrite source."""
        import gtl_to_gtr2 as gtl
        src = CORPUS_ROOT / "Race07Complete" / "GameData" / "Teams" / "Amazon"
        if not src.is_dir():
            self.skipTest("Race07 car corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            dst = Path(td) / "Amazon"
            pipeline.convert_car(src, dst)
            values = gtl.gdb_key_values((dst / "52" / "00052_Amazon.car").read_bytes())
            self.assertEqual(values.get("externaldriverposition"),
                             "(0.322, 0.339, -0.148)")
            self.assertEqual(values.get("steeringwheelaxis"), "(0.0,0.2,1.0)")
            self.assertEqual(values.get("driver1"), '"Michael Heath"')
            result = pipeline.validate_output(dst)
            self.assertTrue(result["ok"], result["errors"])
            # Engine/gearbox values transfer into GTR2 templates.
            import re
            curve = lambda d: re.findall(rb"(?im)^\s*RPMTorque\s*=\s*\(([^)]*)\)", d)
            self.assertEqual(curve((dst / "Amazon.eng").read_bytes()),
                             curve((src / "Amazon.eng").read_bytes()))

    def test_rf1_style_veh_packaging(self):
        """A `.veh`-based car becomes a validated multi-format GTR2 package."""
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "source" / "TinyVeh"
            (src / "Teams").mkdir(parents=True)
            (src / "TinyVeh_cockpitinfo.ini").write_bytes(
                b"Eyepoint=(0.10, 0.70, 0.20)\r\n"
                b"CameraTarget=(0.0, 0.55, 0.35)\r\n"
                b"SteeringWheelAxis=(0.0, 0.2, 1.0)\r\n")
            (src / "TinyVeh.hdv").write_bytes(
                b"[GENERAL]\r\nMass=1000\r\n"
                b"TireBrand=TinyVeh_tyres.tbc\r\n"
                b"DamageFile=TinyVeh_damage.ini\r\n"
                b"PhysicalModelFile=TinyVeh_susp.pm\r\n"
                b"Normal=TinyVeh_engine.ini\r\n"
                b"GearFile=TinyVeh_gears.ini\r\n")
            (src / "TinyVeh_engine.ini").write_bytes(
                b"RPMTorque=(0,0,0)\r\nRPMTorque=(6000,0,300)\r\n"
                b"EngineInertia=0.2\r\n")
            (src / "TinyVeh_gears.ini").write_bytes(
                b"[GEAR_RATIOS]\r\nratio=(10,40)\r\nratio=(10,30)\r\n"
                b"[FINAL_DRIVE]\r\nbevel=(1,1)\r\nratio=(10,30)\r\n")
            (src / "TinyVeh_damage.ini").write_bytes(
                b"[PHYSICAL]\r\nRadiusAdd=0.6\r\n[VERTEX]\r\n")
            (src / "TinyVeh_susp.pm").write_bytes(
                b"[BODY]\r\nname=body mass=(0) inertia=(0,0,0)\r\n"
                b"pos=(0,0,0) ori=(0,0,0)\r\n")
            (src / "TinyVeh_tyres.tbc").write_bytes(
                b"radius=0.3\r\nspringbase=60000\r\n")
            (src / "HeadPhysics.ini").write_bytes(
                b"HeadMass=6.0\r\nHeadInertia=(0.032,0.028,0.029)\r\n")
            (src / "TinyVeh.sfx").write_bytes(
                b"VS_INSIDE_COAST_ENGINE_1=GTR\\idle.wav\r\n")
            (src / "TinyVeh.gen").write_bytes(
                b"SearchPath=<VEHDIR>\r\n"
                b"MasFile=TinyVeh.mas\r\n"
                b"Instance=SLOT<ID>\r\n{\r\n"
                b"  MeshFile=body.gmt\r\n}\r\n")
            (src / "TinyVeh.mas").write_bytes(b"")
            mas_tool.write_archive(
                src / "TinyVeh.mas",
                [mas_tool.Entry(name="body.gmt", offset=0,
                                size=len(template), zsize=0, data=template)],
                mas_type=0)
            (src / "Teams" / "Tiny Driver.veh").write_bytes(
                b'HDVehicle=TinyVeh.hdv\r\nGraphics=TinyVeh.gen\r\n'
                b'Sounds=TinyVeh.sfx\r\nHeadPhysics=HeadPhysics.ini\r\n'
                b'Cockpit=TinyVeh_cockpitinfo.ini\r\n'
                b'Cameras=TinyVeh_cams.cam\r\nUpgrades=TinyVeh_Upgrades.ini\r\n'
                b'Spinner=TinyVeh_spinner.gen\r\n'
                b'Number=7\r\nTeam="Tiny Team"\r\nDriver="Test Driver"\r\n'
                b'Classes="Tinies"\r\n')

            dst = Path(td) / "converted"
            report = pipeline.convert_car(src, dst)
            self.assertEqual(report["failed_meshes"], [])
            self.assertEqual(report["failed_configs"], [])
            self.assertEqual(report["unresolved_veh_refs"], [])
            self.assertEqual(report["unresolved_hdc_refs"], [])
            self.assertEqual(report["unresolved_mas_refs"], [])
            self.assertEqual(report["veh_converted"], 1)
            self.assertEqual(report["car_stubs"], 1)
            self.assertEqual(report["dropped_keys"].get("cameras"), 1)
            self.assertEqual(report["dropped_keys"].get("upgrades"), 1)
            self.assertEqual(report["dropped_keys"].get("spinner"), 1)
            prov = report["dropped_key_provenance"]["cameras"]
            self.assertEqual(prov["classification"], "dropped_no_gtr2_car_key")
            self.assertIn(".cam", prov["reason"])
            car = dst / "Teams" / "Tiny Driver.car"
            self.assertTrue(car.is_file())
            self.assertTrue((dst / "TinyVeh.hdc").is_file())
            self.assertTrue((dst / "TinyVeh_engine.eng").is_file())
            self.assertTrue((dst / "TinyVeh_gears.grb").is_file())
            self.assertTrue((dst / "TinyVeh_tyres.tyr").is_file())
            self.assertTrue((dst / "TinyVeh_damage.dmg").is_file())
            self.assertTrue((dst / "TinyVeh_susp.sp").is_file())
            self.assertTrue((dst / "HeadPhysics.hed").is_file())
            self.assertTrue((dst / "TinyVeh.aud").is_file())
            self.assertTrue((dst / "TinyVeh.cas").is_file())
            values = gtl_key_values(car.read_bytes())
            self.assertEqual(values["driver1"], '"Test Driver"')
            self.assertEqual(values["driver2"], '""')
            self.assertEqual(values["externaldriverposition"],
                             "(0.100, -0.100, 0.106)")
            self.assertEqual(values["steeringwheelaxis"], "(0.0, 0.2, 1.0)")
            hdc = (dst / "TinyVeh.hdc").read_text(encoding="latin-1")
            self.assertIn("DamageFile=TinyVeh_damage.dmg", hdc)
            self.assertIn("PhysicalModelFile=TinyVeh_susp.sp", hdc)
            self.assertIn("TireBrand=TinyVeh_tyres", hdc)
            self.assertIn("Normal=TinyVeh_engine", hdc)
            self.assertIn("GearFile=TinyVeh_gears.grb", hdc)
            cas = (dst / "TinyVeh.cas").read_text(encoding="latin-1")
            self.assertIn("masfile=tinyveh_src.gtr", cas.lower())
            self.assertNotIn(".mas", cas.lower())
            result = pipeline.validate_output(dst)
            self.assertTrue(result["ok"], result["errors"])
            self.assertEqual(report["physics"]["values"]["mass_kg"], 1000.0)

    def test_hdv_engine_block_synthesizes_eng_and_hdc_ref(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        templates = pipeline._find_gtr2_templates()
        if template is None or ".hdc" not in templates \
                or ".eng" not in templates:
            self.skipTest("GTR2 templates not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "Tiny"
            src.mkdir(parents=True)
            (src / "body.gmt").write_bytes(template)
            (src / "Tiny.cas").write_bytes(b"MeshFile=body.gmt\r\n")
            (src / "Tiny.sfx").write_bytes(
                b"VS_INSIDE_COAST_ENGINE_1=GTR\\idle.wav\r\n")
            (src / "Tiny.hdv").write_bytes(
                b"[GENERAL]\r\nMass=1000\r\n"
                b"[ENGINE]\r\nEngineInertia=0.1\r\n"
                b"RPMTorque=(0,0,0)\r\nRPMTorque=(6000,0,300)\r\n")
            (src / "Tiny.veh").write_bytes(
                b"HDVehicle=Tiny.hdv\r\nGraphics=Tiny.cas\r\n"
                b"Sounds=Tiny.sfx\r\nNumber=1\r\nTeam=\"T\"\r\n"
                b"Driver=\"D\"\r\n")
            dst = Path(td) / "converted"
            report = pipeline.convert_car(
                src, dst, auto_embedded=False)
            self.assertEqual(len(report["synthesized_engine_configs"]), 1)
            eng = (dst / "Tiny.eng").read_text(encoding="latin-1")
            self.assertIn("RPMTorque=(6000,0,300)", eng)
            hdc = (dst / "Tiny.hdc").read_text(encoding="latin-1")
            self.assertIn("Normal=Tiny", hdc)
            result = pipeline.validate_output(dst)
            self.assertTrue(result["ok"], result["errors"])

    def test_per_vehicle_gen_masfile_resolves_team_dir(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        templates = pipeline._find_gtr2_templates()
        if template is None or ".hdc" not in templates \
                or ".eng" not in templates:
            self.skipTest("GTR2 templates not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "TinyFuel"
            (src / "A").mkdir(parents=True)
            (src / "B").mkdir(parents=True)
            (src / "Shared.gen").write_bytes(
                b"SearchPath=<TEAMDIR>\r\nMASFile=Team.mas\r\n"
                b"Instance=SLOT<ID>\r\n{\r\n MeshFile=<12>body.gmt\r\n}\r\n")
            (src / "Shared.hdv").write_bytes(
                b"[GENERAL]\r\nMass=1000\r\n"
                b"[ENGINE]\r\nRPMTorque=(0,0,0)\r\n"
                b"RPMTorque=(6000,0,300)\r\n")
            (src / "Shared.sfx").write_bytes(
                b"VS_INSIDE_COAST_ENGINE_1=GTR\\idle.wav\r\n")
            for team, stem in (("A", "A1"), ("B", "B2")):
                (src / team / f"{stem}.veh").write_bytes(
                    b"HDVehicle=..\\Shared.hdv\r\n"
                    b"Graphics=..\\Shared.gen\r\n"
                    b"Sounds=..\\Shared.sfx\r\n"
                    b"Number=1\r\nTeam=\"T\"\r\nDriver=\"D\"\r\n")
                mas_tool.write_archive(
                    src / team / "TEAM.MAS",
                    [mas_tool.Entry(
                        name=f"{stem}body.gmt", offset=0,
                        size=len(template), zsize=0, data=template)],
                    mas_type=0)
            dst = Path(td) / "converted"
            report = pipeline.convert_car(
                src, dst, auto_embedded=False)
            self.assertEqual(report["unresolved_mas_refs"], [])
            cas_a = (dst / "Shared__A1.cas").read_text(encoding="latin-1")
            cas_b = (dst / "Shared__B2.cas").read_text(encoding="latin-1")
            self.assertIn("MASFile=A\\TEAM.gtr", cas_a)
            self.assertIn("MASFile=B\\TEAM.gtr", cas_b)
            result = pipeline.validate_output(dst)
            self.assertTrue(result["ok"], result["errors"])

    def test_veh_hdvehicle_trailing_quote_stripped(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            src = base / "Tiny"
            src.mkdir(parents=True)
            (src / "body.gmt").write_bytes(template)
            (src / "Tiny.cas").write_bytes(b"MeshFile=body.gmt\r\n")
            (src / "Tiny.hdv").write_bytes(
                b"[GENERAL]\r\nMass=1000\r\n")
            (src / "Tiny.eng").write_bytes(
                b"RPMTorque=(0,0,0)\r\nRPMTorque=(6000,0,300)\r\n")
            (src / "Tiny.sfx").write_bytes(
                b"VS_INSIDE_COAST_ENGINE_1=GTR\\idle.wav\r\n")
            (src / "Tiny.veh").write_bytes(
                b'HDVehicle=Tiny.hdv"\r\nGraphics=Tiny.cas\r\n'
                b'Sounds=Tiny.sfx\r\nNumber=1\r\nTeam="T"\r\nDriver="D"\r\n')
            report = pipeline.convert_car(
                src, base / "converted", auto_embedded=False)
            self.assertEqual(report["unresolved_veh_refs"], [])
            car = (base / "converted" / "Tiny.car").read_text(
                encoding="latin-1")
            self.assertIn("HDVehicle=Tiny.hdc", car)

    def test_veh_overlay_and_explicit_content_root(self):
        """Missing configs can come from an overlay and shared MAS from a root."""
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            src = base / "mod" / "TinyOverlay"
            src.mkdir(parents=True)
            shared = base / "shared_root"
            shared.mkdir()
            mas_tool.write_archive(
                shared / "parts.mas",
                [mas_tool.Entry(name="body.gmt", offset=0,
                                size=len(template), zsize=0, data=template)],
                mas_type=0)
            (src / "Tiny_cockpitinfo.ini").write_bytes(
                b"Eyepoint=(0.10, 0.70, 0.20)\r\n"
                b"CameraTarget=(0.0, 0.55, 0.35)\r\n"
                b"SteeringWheelAxis=(0.0, 0.2, 1.0)\r\n")
            (src / "Tiny_engine.ini").write_bytes(
                b"RPMTorque=(0,0,0)\r\nRPMTorque=(6000,0,300)\r\n")
            (src / "Tiny_gears.ini").write_bytes(
                b"[GEAR_RATIOS]\r\nratio=(10,40)\r\nratio=(10,30)\r\n"
                b"[FINAL_DRIVE]\r\nbevel=(1,1)\r\nratio=(10,30)\r\n")
            (src / "Tiny_damage.ini").write_bytes(
                b"[PHYSICAL]\r\nRadiusAdd=0.6\r\n[VERTEX]\r\n")
            (src / "Tiny_susp.pm").write_bytes(
                b"[BODY]\r\nname=body mass=(0) inertia=(0,0,0)\r\n")
            (src / "Tiny_tyres.tbc").write_bytes(
                b"radius=0.3\r\nspringbase=60000\r\n")
            (src / "HeadPhysics.ini").write_bytes(
                b"HeadMass=6.0\r\nHeadInertia=(0.032,0.028,0.029)\r\n")
            (src / "Tiny.veh").write_bytes(
                b'HDVehicle=Tiny.hdv\r\nGraphics=Tiny.gen\r\n'
                b'Sounds=Tiny.sfx\r\nHeadPhysics=HeadPhysics.ini\r\n'
                b'Cockpit=Tiny_cockpitinfo.ini\r\n'
                b'Number=7\r\nTeam="Tiny"\r\nDriver="Test Driver"\r\n')
            overlay = {
                "Tiny.hdv": (
                    b"[GENERAL]\r\nMass=1000\r\n"
                    b"TireBrand=Tiny_tyres.tbc\r\n"
                    b"DamageFile=Tiny_damage.ini\r\n"
                    b"PhysicalModelFile=Tiny_susp.pm\r\n"
                    b"Normal=Tiny_engine.ini\r\n"
                    b"GearFile=Tiny_gears.ini\r\n"),
                "Tiny.gen": (
                    b"SearchPath=<VEHDIR>\r\nMasFile=parts.mas\r\n"
                    b"Instance=SLOT<ID>\r\n{\r\nMeshFile=body.gmt\r\n}\r\n"),
                "Tiny.sfx": b"VS_INSIDE_COAST_ENGINE_1=GTR\\idle.wav\r\n",
            }
            dst = base / "converted"
            report = pipeline.convert_car(
                src, dst, content_root=shared, auto_embedded=False,
                source_overlays=overlay)
            self.assertEqual(report["failed_meshes"], [])
            self.assertEqual(report["failed_configs"], [])
            self.assertEqual(report["unresolved_veh_refs"], [])
            self.assertEqual(report["unresolved_mas_refs"], [])
            self.assertEqual(
                set(report["source_overlays"]["overlay_added"]),
                {"Tiny.hdv", "Tiny.gen", "Tiny.sfx"})
            self.assertTrue((dst / "parts.gtr").is_file())
            car = (dst / "Tiny.car").read_text(encoding="latin-1")
            self.assertIn("HDVehicle=Tiny.hdc", car)
            self.assertIn("Graphics=Tiny.cas", car)
            self.assertIn("Sounds=Tiny.aud", car)
            cas = (dst / "Tiny.cas").read_text(encoding="latin-1")
            self.assertIn("parts.gtr", cas.lower())
            result = pipeline.validate_output(dst)
            self.assertTrue(result["ok"], result["errors"])

    def test_nested_series_cas_searchpaths_resolve_teams_root(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td) / "GameData"
            src = base / "Teams" / "STCC_2010" / "Car Team"
            shared = base / "Teams" / "WTCC_2007" / "Shared Team"
            src.mkdir(parents=True)
            shared.mkdir(parents=True)
            cas = (
                r"SearchPath=GAMEDATA\Teams\WTCC_2007\Shared Team" "\r\n"
                r"SearchPath=<VEHDIR>WTCC_2007\Shared Team" "\r\n"
            )
            dirs = pipeline._cas_search_dirs(src, cas)
            self.assertEqual([d.resolve() for d in dirs],
                             [shared.resolve()])

    def test_active_mesh_refs_preserve_ampersand_names(self):
        refs = pipeline._active_mesh_refs(
            "  MeshFile=FVIN_WH_S&B_LF_A.gmt CollTarget=False\r\n"
            "// MeshFile=COMMENTED.gmt\r\n")
        self.assertEqual(refs, ["FVIN_WH_S&B_LF_A.gmt"])

    def test_car_shared_ref_paths_normalized(self):
        data = (b'Driver1="A"\r\nDriver2="B"\r\n'
                b"HeadPhysics=../headphysics.hed\r\n"
                b"Sounds=..\\default.aud\r\n")
        out = pipeline._fix_car_keys(data).decode("latin-1")
        self.assertIn("headphysics = headphysics.hed", out)
        self.assertIn("sounds = default.aud", out)

    def test_external_series_config_refs_pulled_into_package(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            teams = Path(td) / "GameData" / "Teams"
            src = teams / "SeriesA" / "CarTeam"
            shared_car = teams / "SeriesB" / "Shared Car"
            sound_dir = teams / "SeriesC" / "Sound"
            (src / "Team A").mkdir(parents=True)
            shared_car.mkdir(parents=True)
            sound_dir.mkdir(parents=True)
            (src / "body.gmt").write_bytes(template)
            (src / "Car.cas").write_bytes(b"MeshFile=body.gmt\r\n")
            (src / "Car.inccar").write_bytes(
                b"HDVehicle=..\\..\\SeriesB\\Shared Car\\Shared.hdc\r\n"
                b"Sounds=..\\..\\SeriesC\\Sound\\Shared.aud\r\n"
                b"CameraFile=..\\..\\SeriesB\\Shared Car\\Shared.cam\r\n"
                b"Graphics=Car.cas\r\n")
            (src / "Team A" / "0001_Car.car").write_bytes(
                b"include=..\\Car.inccar\r\nNumber=1\r\n")
            (shared_car / "Shared.hdc").write_bytes(
                b"ReplayQuality=1\r\nNormal=SharedEngine\r\n"
                b"PhysicalModelFile=Shared.sp\r\n"
                b"GearFile=Series_ratios.grb\r\n")
            (shared_car / "SharedEngine.eng").write_bytes(
                b"RPMTorque=(0,0,0)\r\nRPMTorque=(6000,0,300)\r\n")
            (shared_car / "Shared.sp").write_bytes(b"[BODY]\r\nname=body\r\n")
            (shared_car / "Shared.cam").write_bytes(b"")
            (teams / "SeriesB" / "Series_ratios.grb").write_bytes(
                b"[GEAR_RATIOS]\r\nratio=(10,40)\r\n")
            (sound_dir / "Shared.aud").write_bytes(
                b"VS_INSIDE_COAST_ENGINE_1=GTR\\idle.wav\r\n")
            dst = Path(td) / "converted"
            report = pipeline.convert_car(src, dst, auto_embedded=False)
            self.assertEqual(report["unresolved_shared_refs"], [])
            car = (dst / "Team A" / "0001_Car.car").read_text(
                encoding="latin-1")
            self.assertIn("HDVehicle=Shared.hdc", car)
            self.assertIn("Sounds=Shared.aud", car)
            self.assertIn("CameraFile=Shared.cam", car)
            for name in ("Shared.hdc", "SharedEngine.eng", "Shared.sp",
                         "Shared.aud", "Shared.cam", "Series_ratios.grb"):
                self.assertTrue((dst / name).is_file(), name)
            result = pipeline.validate_output(dst)
            self.assertTrue(result["ok"], result["errors"])

    def test_ambiguous_mas_basename_reported_via_vfs(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            src = base / "mod" / "TinyMas"
            for sub in ("A", "B"):
                (src / sub).mkdir(parents=True)
                mas_tool.write_archive(
                    src / sub / "common.mas",
                    [mas_tool.Entry(name=f"{sub}.bin", offset=0, size=2,
                                    zsize=0, data=b"x" * 2)],
                    mas_type=0)
            (src / "Tiny.cas").write_bytes(
                b"SearchPath=<TEAMDIR>\r\nMASFile=common.mas\r\n"
                b"Instance=SLOT<ID>\r\n{\r\n}\r\n")
            report = pipeline.convert_car(
                src, base / "converted", auto_embedded=False)
            amb = report["ambiguous_mas_refs"]
            self.assertTrue(amb)
            self.assertEqual(amb[0]["ref"], "common.mas")
            self.assertEqual(len(amb[0]["candidates"]), 2)
            self.assertEqual(amb[0]["chosen"], "A/common.gtr")
            self.assertTrue(any(
                r["ref"] == "common.mas" for r in report["resolved_mas_refs"]))

    def test_car_consumers_get_isolated_cas_for_divergent_team_archives(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        from collections import defaultdict
        from vehicle_package_report import _full_cas_material_closure
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "Tiny"
            src.mkdir()
            (src / "body.gmt").write_bytes(template)
            (src / "Tiny.cas").write_bytes(
                b"SearchPath=<TEAMDIR>\r\nMASFile=team.mas\r\nMeshFile=body.gmt\r\n")

            (src / "shared.inccar").write_bytes(
                b'Graphics="Tiny.cas" // shared source\r\n')
            # A pre-existing case-insensitive name cannot be overwritten.
            (src / "TINY__DRIVER.CAS").write_bytes(b"// collision guard\r\n")
            for team, value in (("A", b"red"), ("B", b"blue")):
                (src / team).mkdir()
                mas_tool.write_archive(src / team / "team.mas", [
                    mas_tool.Entry(name="colour.bin", offset=0, size=len(value),
                                   zsize=0, data=value)], mas_type=0)
                (src / team / "Driver.car").write_bytes(
                    b"include=..\\shared.inccar\r\nNumber=1\r\n// keep me\r\n")
            dst = Path(td) / "out"
            report = pipeline.convert_car(src, dst, auto_embedded=False)
            variants = report["car_cas_variants"]
            self.assertEqual(len(variants), 2)
            self.assertEqual(len({v["target"].lower() for v in variants}), 2)
            self.assertNotIn("tiny__driver.cas", {v["target"].lower() for v in variants})
            for team in ("A", "B"):
                car = (dst / team / "Driver.car").read_text(encoding="latin-1")
                variant = next(v for v in variants if v["vehicle"].startswith(team + "/"))
                self.assertIn('Graphics="' + Path(variant["target"]).name + '" // shared source', car)
                self.assertIn("// keep me", car)
                cas = (dst / variant["target"]).read_text(encoding="latin-1")
                self.assertIn("MASFile=" + team + "\\team.gtr", cas)
                self.assertNotIn("MASFile=" + ("B" if team == "A" else "A") + "\\team.gtr", cas)
                self.assertEqual(variant["archives"][0]["source"], team + "/team.mas")

            index = defaultdict(list)
            for path in dst.rglob("*"):
                if path.is_file():
                    index[path.name.lower()].append(path)
            for team in ("A", "B"):
                single = _full_cas_material_closure(dst, [dst / team / "Driver.car"], index)
                self.assertEqual(len(single["selected_cas"]), 1)
                self.assertFalse(single["missing_selected_cas"])
                self.assertFalse(single["missing_archives"])
                mounted = {Path(m["path"]).resolve() for m in single["mounted_archives"]}
                self.assertIn((dst / team / "team.gtr").resolve(), mounted)
                self.assertNotIn((dst / ("B" if team == "A" else "A") / "team.gtr").resolve(), mounted)
            both = _full_cas_material_closure(
                dst, [dst / "A" / "Driver.car", dst / "B" / "Driver.car"], index)
            self.assertEqual(len(both["selected_cas"]), 2)
            self.assertFalse(both["missing_archives"])

            # If the later resolver selects a different archive than the
            # planned source entry, reject the package rather than publish it.
            from source_vfs import SourceVFS
            original_lookup = SourceVFS.lookup
            calls = []
            def drifted_lookup(vfs, ref, from_rel=None, **kwargs):
                if str(ref).lower() == "team.mas" and str(from_rel).replace("\\", "/") == "A/Driver.car":
                    calls.append(1)
                    if len(calls) == 2:
                        return original_lookup(vfs, ref, from_rel=Path("B/Driver.car"), **kwargs)
                return original_lookup(vfs, ref, from_rel=from_rel, **kwargs)
            with mock.patch.object(SourceVFS, "lookup", drifted_lookup):
                with self.assertRaisesRegex(ValueError, "CAS mount drift"):
                    pipeline.convert_car(src, Path(td) / "drift", auto_embedded=False)

            # A nested source CAS requires the generated CAR Graphics value
            # to retain the target's package-relative parent directory.
            nested_dir = src / "Configs"
            nested_dir.mkdir()
            cas_bytes = (src / "Tiny.cas").read_bytes()
            (src / "Tiny.cas").unlink()
            (nested_dir / "Tiny.cas").write_bytes(cas_bytes)
            (src / "shared.inccar").write_bytes(
                b'Graphics="Configs\\Tiny.cas" // shared source\r\n')
            nested_dst = Path(td) / "nested"
            nested = pipeline.convert_car(src, nested_dst, auto_embedded=False)
            for v in nested["car_cas_variants"]:
                car = (nested_dst / v["vehicle"]).read_text(encoding="latin-1")
                self.assertIn('Graphics="' + v["target"].replace("/", "\\") + '"', car)
                self.assertTrue((nested_dst / v["target"]).is_file())
            nested_index = defaultdict(list)
            for path in nested_dst.rglob("*"):
                if path.is_file():
                    nested_index[path.name.lower()].append(path)
            nested_audit = _full_cas_material_closure(
                nested_dst, [nested_dst / "A" / "Driver.car", nested_dst / "B" / "Driver.car"],
                nested_index)
            self.assertEqual(len(nested_audit["selected_cas"]), 2)
            self.assertFalse(nested_audit["missing_archives"])
            (nested_dir / "Tiny.cas").unlink()
            nested_dir.rmdir()
            (src / "Tiny.cas").write_bytes(cas_bytes)
            (src / "shared.inccar").write_bytes(
                b'Graphics="Tiny.cas" // shared source\r\n')

            # A consumer with duplicate Graphics lines cannot be proven safe.
            extra = src / "C" / "Uncertain.car"
            extra.parent.mkdir()
            for i, contents in enumerate((b"Graphics=Tiny.cas\r\nGraphics=Tiny.cas\r\n",
                                           b"Number=3\r\n", b"Graphics=Missing.cas\r\n")):
                extra.write_bytes(contents)
                with self.subTest(contents=contents), self.assertRaisesRegex(
                        ValueError, "uncertain CAR Graphics"):
                    pipeline.convert_car(src, Path(td) / f"uncertain-{i}", auto_embedded=False)
            extra.unlink()
            extra.parent.rmdir()

            # A unique shared reference and an explicit per-team path do not
            # justify specializing the source CAS.
            (src / "Tiny.cas").write_bytes(
                b"MASFile=A\\team.mas\r\nMeshFile=body.gmt\r\n")
            explicit = pipeline.convert_car(src, Path(td) / "explicit", auto_embedded=False)
            self.assertFalse(explicit.get("car_cas_variants"))
            (src / "Tiny.cas").write_bytes(
                b"MASFile=common.mas\r\nMeshFile=body.gmt\r\n")
            mas_tool.write_archive(src / "common.mas", [
                mas_tool.Entry(name="shared.bin", offset=0, size=1,
                               zsize=0, data=b"s")], mas_type=0)
            unique = pipeline.convert_car(src, Path(td) / "unique", auto_embedded=False)
            self.assertFalse(unique.get("car_cas_variants"))
            (src / "Tiny.cas").write_bytes(
                b"SearchPath=<TEAMDIR>\r\nMASFile=team.mas\r\nMeshFile=body.gmt\r\n")

            collision = src / "A" / "TEAM.MAS"
            mas_tool.write_archive(collision, [
                mas_tool.Entry(name="collision.bin", offset=0, size=1,
                               zsize=0, data=b"x")], mas_type=0)
            if collision.resolve() != (src / "A" / "team.mas").resolve():
                with self.assertRaisesRegex(ValueError, "case-colliding team archive"):
                    pipeline.convert_car(src, Path(td) / "case-collision", auto_embedded=False)
                collision.unlink()

            # Losing a consumer's local archive must not borrow the other one.
            (src / "B" / "team.mas").unlink()
            (src / "C").mkdir()
            mas_tool.write_archive(src / "C" / "team.mas", [
                mas_tool.Entry(name="colour.bin", offset=0, size=1,
                               zsize=0, data=b"c")], mas_type=0)
            with self.assertRaisesRegex(ValueError, "unresolved per-car archive ambiguity"):
                pipeline.convert_car(src, Path(td) / "unsafe", auto_embedded=False)
            (src / "A" / "team.mas").unlink()
            (src / "D").mkdir()
            mas_tool.write_archive(src / "D" / "team.mas", [
                mas_tool.Entry(name="colour.bin", offset=0, size=1,
                               zsize=0, data=b"d")], mas_type=0)
            with self.assertRaisesRegex(ValueError, "unresolved per-car archive ambiguity"):
                pipeline.convert_car(src, Path(td) / "both-missing", auto_embedded=False)

    def test_external_shared_mas_precedence_and_ambiguity_report(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            mod = base / "mod"
            src = mod / "Car"
            src.mkdir(parents=True)
            shared = base / "shared_root"
            shared.mkdir()
            for path, tag in ((shared / "common.mas", b"shared"),
                              (mod / "common.mas", b"ancestor")):
                mas_tool.write_archive(
                    path,
                    [mas_tool.Entry(name="data.bin", offset=0,
                                    size=len(tag), zsize=0, data=tag)],
                    mas_type=0)
            (src / "Tiny.cas").write_bytes(
                b"SearchPath=<TEAMDIR>\r\nMASFile=common.mas\r\n"
                b"Instance=SLOT<ID>\r\n{\r\n}\r\n")
            report = pipeline.convert_car(
                src, base / "converted", content_root=shared,
                auto_embedded=False)
            amb = report["ambiguous_mas_refs"]
            self.assertTrue(amb)
            self.assertEqual(amb[0]["ref"], "common.mas")
            self.assertEqual(len(amb[0]["candidates"]), 2)
            self.assertIn("content_root", amb[0]["precedence"])
            self.assertTrue(any(
                r["ref"] == "common.mas" for r in report["resolved_mas_refs"]))

    def test_overlay_car_include_chain_expands_via_vfs(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            src = base / "mod" / "TinyInclude"
            src.mkdir(parents=True)
            (src / "Tiny.eng").write_bytes(
                b"RPMTorque=(0,0,0)\r\nRPMTorque=(6000,0,300)\r\n")
            overlay = {
                "Tiny.car": b'include=inc\\Base.INCCAR\r\nNumber=7\r\n',
                "Inc/Base.inccar": (
                    b"HDVehicle=Tiny.hdc\r\n"
                    b"classes=\"GT3, Custom\"\r\n"),
                "Inc/Child.inccar": b"Team=\"Overlay Team\"\r\n",
            }
            dst = base / "converted"
            report = pipeline.convert_car(
                src, dst, source_overlays=overlay, auto_embedded=False)
            car = (dst / "Tiny.car").read_text(encoding="latin-1")
            self.assertEqual(report["car_stubs"], 1)
            self.assertNotIn("include=", car)
            self.assertIn("HDVehicle=Tiny.hdc", car)
            self.assertIn('classes="GT3, Custom"', car)
            self.assertIn("Number=7", car)

    def test_per_vehicle_upgrade_cas_variants(self):
        """UpgradeClass AI selections produce per-vehicle `.cas` files."""
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "source" / "TinyUpgrade"
            (src / "Teams").mkdir(parents=True)
            (src / "Tiny.gen").write_bytes(
                b"SearchPath=<VEHDIR>\r\nInstance=SLOT<ID>\r\n{\r\n"
                b"  MeshFile=<DASH>\r\n}\r\n")
            (src / "Tiny_upgrades.ini").write_bytes(
                b'UpgradeClass="School"\r\n{\r\n  AIList\r\n  {\r\n'
                b"    Dashboard=0\r\n  }\r\n}\r\n"
                b'UpgradeClass="Advanced"\r\n{\r\n  AIList\r\n  {\r\n'
                b"    Dashboard=1\r\n  }\r\n}\r\n"
                b'UpgradeType="Dashboard"\r\n{\r\n'
                b'  UpgradeLevel="Gauge"\r\n  {\r\n'
                b"    GEN=<DASH>=gauge.gmt\r\n  }\r\n"
                b'  UpgradeLevel="LCD"\r\n  {\r\n'
                b"    GEN=<DASH>=lcd.gmt\r\n  }\r\n}\r\n")
            for name, ai_class in (("SchoolCar", "School"),
                                   ("AdvancedCar", "Advanced")):
                (src / "Teams" / f"{name}.veh").write_bytes(
                    f"Graphics=Tiny.gen\r\nUpgrades=Tiny_upgrades.ini\r\n"
                    f"AIUpgradeClass={ai_class}\r\nNumber=1\r\n"
                    f"Team=\"T\"\r\nDriver=\"D\"\r\n".encode())
            dst = Path(td) / "converted"
            report = pipeline.convert_car(src, dst)
            self.assertEqual(len(report["vehicle_cas_variants"]), 1)
            school = (dst / "Teams" / "SchoolCar.car").read_text(
                encoding="latin-1")
            advanced = (dst / "Teams" / "AdvancedCar.car").read_text(
                encoding="latin-1")
            self.assertIn("Graphics=Tiny.cas", school)
            self.assertIn("Graphics=Tiny__AdvancedCar.cas", advanced)
            self.assertTrue((dst / "Tiny.cas").is_file())
            self.assertTrue((dst / "Tiny__AdvancedCar.cas").is_file())
            self.assertIn("gauge.gmt",
                          (dst / "Tiny.cas").read_text(encoding="latin-1"))
            self.assertIn("lcd.gmt",
                          (dst / "Tiny__AdvancedCar.cas").read_text(
                              encoding="latin-1"))

    def test_upgrade_hdv_physics_variants(self):
        templates = pipeline._find_gtr2_templates()
        if not templates.get(".hdc"):
            self.skipTest("GTR2 HDC template corpus not present")
        # Direct arithmetic helper checks (scalar and tuple operators).
        base = (b"[GENERAL]\r\nMass=1000\r\n"
                b"[ENGINE]\r\nRevLimitRange=(8000.0, 100.0, 2)\r\n")
        out, detail = pipeline.apply_hdv_upgrade(
            base, ["[GENERAL]", "Mass*=1.1", "[ENGINE]",
                   "RevLimitRange+=(500.0, 0.0, 0)"])
        self.assertEqual(detail["changed"], 2)
        self.assertEqual(detail["unapplied"], [])
        self.assertIn(b"Mass=1100", out)
        self.assertIn(b"RevLimitRange=(8500, 100, 2)", out)
        # Direct assignment may add a key only when the GTR2 output template
        # supports it; arithmetic on an absent key remains unapplied.
        out_new, detail_new = pipeline.apply_hdv_upgrade(
            base, ["[REARWING]", "RWRange=(0.0, 1.0, 3)",
                   "RWSetting=2", "UnknownKey=4"],
            only_existing=True,
            allowed_new_keys={"rwrange", "rwsetting"})
        self.assertIn(b"RWRange=(0.0, 1.0, 3)", out_new)
        self.assertIn(b"RWSetting=2", out_new)
        self.assertEqual(detail_new["unapplied"], ["UnknownKey=4"])
        _out_op, detail_op = pipeline.apply_hdv_upgrade(
            base, ["RWRange*=1.0"], only_existing=True,
            allowed_new_keys={"rwrange"})
        self.assertEqual(detail_op["unapplied"], ["RWRange*=1.0"])

        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "source" / "TinyHDV"
            (src / "Teams").mkdir(parents=True)
            (src / "Tiny.gen").write_bytes(b"SearchPath=<VEHDIR>\r\n")
            (src / "Car.hdv").write_bytes(
                b"[GENERAL]\r\nMass=1000\r\n"
                b"[ENGINE]\r\nNormal=Car_engine\r\n")
            (src / "Car_engine.ini").write_bytes(
                b"RPMTorque=(0,0,0)\r\nRPMTorque=(6000,0,300)\r\n"
                b"EngineInertia=0.2\r\nRevLimitRange=(6500, 50, 11)\r\n")
            (src / "Car_Upgrades.ini").write_bytes(
                b'UpgradeClass="Stock"\r\n{\r\n  AIList\r\n  {\r\n'
                b"    Engine=0\r\n  }\r\n}\r\n"
                b'UpgradeClass="Built"\r\n{\r\n  AIList\r\n  {\r\n'
                b"    Engine=1\r\n  }\r\n}\r\n"
                b'UpgradeType="Engine"\r\n{\r\n'
                b'  UpgradeLevel="Stock"\r\n  {\r\n'
                b"    HDV=[GENERAL]\r\n    HDV=Mass=1000\r\n  }\r\n"
                b'  UpgradeLevel="Built"\r\n  {\r\n'
                b"    HDV=[GENERAL]\r\n    HDV=Mass*=1.1\r\n"
                b"    HDV=[ENGINE]\r\n    HDV=EngineInertia*=0.5\r\n"
                b"    HDV=RevLimitRange+=(500.0, 0.0, 0)\r\n"
                b"    HDV=GeneralTorqueMult*=1.10\r\n"
                b"    HDV=GeneralPowerMult*=1.05\r\n"
                b"    HDV=[REARWING]\r\n"
                b"    HDV=RWRange=(0.0, 1.0, 3)\r\n"
                b"    HDV=RWSetting=2\r\n"
                b"    HDV=UnknownAero=1\r\n  }\r\n"
                b"}\r\n")
            for name, ai_class in (("StockCar", "Stock"),
                                   ("BuiltCar", "Built")):
                (src / "Teams" / f"{name}.veh").write_bytes(
                    f"HDVehicle=Car.hdv\r\nGraphics=Tiny.gen\r\n"
                    f"Upgrades=Car_Upgrades.ini\r\n"
                    f"AIUpgradeClass={ai_class}\r\nNumber=1\r\n"
                    f"Team=\"T\"\r\nDriver=\"D\"\r\n".encode())
            dst = Path(td) / "converted"
            report = pipeline.convert_car(src, dst)
            self.assertEqual(len(report["upgrade_hdv_variants"]), 1)
            self.assertEqual(len(report["upgrade_engine_variants"]), 1)
            stock = (dst / "Teams" / "StockCar.car").read_text(
                encoding="latin-1")
            built = (dst / "Teams" / "BuiltCar.car").read_text(
                encoding="latin-1")
            self.assertIn("HDVehicle=Car.hdc", stock)
            self.assertIn("HDVehicle=Car__BuiltCar.hdc", built)
            default_hdc = (dst / "Car.hdc").read_text(encoding="latin-1")
            variant_hdc = (dst / "Car__BuiltCar.hdc").read_text(
                encoding="latin-1")
            self.assertIn("Mass=1000", default_hdc)
            self.assertIn("Mass=1100", variant_hdc)
            self.assertIn("Normal=Car_engine__BuiltCar", variant_hdc)
            self.assertTrue((dst / "Car_engine__BuiltCar.eng").is_file())
            variant_eng = (dst / "Car_engine__BuiltCar.eng").read_text(
                encoding="latin-1")
            self.assertIn("EngineInertia=0.1", variant_eng)
            self.assertIn("RevLimitRange=(7000", variant_eng)
            # Duplicate RPMTorque lines must remain distinct (not collapsed).
            self.assertIn("RPMTorque=(0,0,0)", variant_eng)
            self.assertIn("RPMTorque=(6000,0,300)", variant_eng)
            # Optional GTR2-template aero keys are added by direct upgrade
            # assignment even when absent from the base HDV.
            self.assertIn("RWRange=(0.0, 1.0, 3)", variant_hdc)
            self.assertIn("RWSetting=2", variant_hdc)
            self.assertEqual(
                report["unresolved_upgrade_hdv_by_class"].get(
                    "virtual_engine_modifier"), 2)
            self.assertEqual(
                report["unresolved_upgrade_hdv_by_class"].get(
                    "source_only_key_not_in_gtr2_template"), 1)
            entry = report["unresolved_upgrade_hdv"][0]
            self.assertEqual(entry["by_class"]["virtual_engine_modifier"], 2)
            self.assertTrue(entry["samples"]["virtual_engine_modifier"])

    def test_unresolved_cas_ref_classification(self):
        cls = pipeline._classify_unresolved_cas_refs([
            "BODY<STYLE>.gmt", "BODY<12>.gmt", "missing.gmt",
        ])
        self.assertEqual(cls["by_class"], {
            "missing_mesh_member": 1,
            "unresolved_numeric_gen_token": 1,
            "unresolved_style_or_name_token": 1,
        })
        self.assertEqual(cls["samples"]["missing_mesh_member"],
                         ["missing.gmt"])

    def test_genstring_numeric_token_resolution(self):
        from pathlib import Path as _Path
        veh = b"GenString=CRUWHT\r\nGraphics=Car.gen\r\n"
        gen = "MeshFile=<123>_BODY_<456>_A.gmt\r\n"
        resolved = pipeline._veh_token_map(
            _Path("Teams/Car.veh"), veh, {}, {}, {}, gen_text=gen)
        self.assertEqual(resolved.get("123"), "CRU")
        self.assertEqual(resolved.get("456"), "WHT")
        self.assertEqual(
            pipeline._resolve_gen_tokens(gen, resolved, {
                "gen_token_choices": {}, "resolved_gen_tokens": {}}),
            "MeshFile=CRU_BODY_WHT_A.gmt\r\n")

    def test_genstring_numeric_token_ignores_empty_duplicate_line(self):
        from pathlib import Path as _Path
        veh = (b"GenString=0\r\n"
               b"GenString=       // Used to generate GMT names\r\n"
               b"Graphics=Car.gen\r\n")
        gen = "MeshFile=F_VEE_LR_WH_0<1>_LOD_A.gmt\r\n"
        resolved = pipeline._veh_token_map(
            _Path("Teams/Car.veh"), veh, {}, {}, {}, gen_text=gen)
        self.assertEqual(resolved.get("1"), "0")
        self.assertTrue(
            "F_VEE_LR_WH_00_LOD_A.gmt" in pipeline._resolve_gen_tokens(
                gen, resolved,
                {"gen_token_choices": {}, "resolved_gen_tokens": {}}))

    def test_bmw_archive_cas_reference_is_rewritten_to_gtr(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "source" / "BMWPackage"
            src.mkdir(parents=True)
            (src / "BMWCar.cas").write_bytes(
                b" SearchPath=<TEAMDIR>\r\n"
                b" MASFile=BMWCar.bmw\r\n"
                b" MeshFile=body.gmt\r\n")
            entries = [mas_tool.Entry(
                name="body.gmt", offset=0, size=len(template), zsize=0,
                type=0, flags=0, data=template)]
            mas_tool.write_archive(src / "BMWCar.bmw", entries, mas_type=0)
            (src / "BMWCar.hdc").write_bytes(b"ReplayQuality=1\r\n")
            (src / "BMWCar.eng").write_bytes(
                b"RPMTorque=(0,0,0)\r\nRPMTorque=(6000,0,300)\r\n")
            (src / "BMWCar.car").write_bytes(
                b"HDVehicle=BMWCar.hdc\r\nGraphics=BMWCar.cas\r\n"
                b"Sounds=default.aud\r\nHeadPhysics=headphysics.hed\r\n")
            dst = Path(td) / "converted"
            report = pipeline.convert_car(src, dst)
            self.assertEqual(report["unresolved_cas_refs"], [])
            self.assertTrue((dst / "BMWCar.gtr").is_file())
            cas = (dst / "BMWCar.cas").read_bytes().decode("latin-1")
            self.assertIn("MASFile=BMWCar.gtr", cas)
            self.assertNotIn(".bmw", cas.lower())

    def test_sfx_mentioning_rpmtorque_is_not_classified_as_engine(self):
        from pathlib import Path as _Path
        upgrade = (
            b"UpgradeType=\"Engine\"\r\n{\r\n"
            b"  UpgradeLevel=\"Stock\"\r\n  {\r\n"
            b"    SFX=TrannyPower1RPMTorqueInside=(4294, 150.0)\r\n"
            b"  }\r\n}\r\n")
        self.assertNotEqual(
            pipeline._classify_config(_Path("Car_Upgrades.ini"), upgrade),
            ".eng")
        engine = b"RPMTorque=(0,0,0)\r\nRPMTorque=(6000,-20,300)\r\n"
        self.assertEqual(
            pipeline._classify_config(_Path("Car_engine.ini"), engine), ".eng")

    def test_embedded_resource_relative_mapping(self):
        from source_vfs import embedded_resource_relative
        self.assertEqual(
            embedded_resource_relative(
                "GameData\\Vehicles\\PaceCar\\Foo\\a.hdv",
                __import__("pathlib").Path("PaceCar/Foo")),
            __import__("pathlib").Path("a.hdv"))
        self.assertIsNone(
            embedded_resource_relative(
                "GameData\\Vehicles\\Other\\a.hdv",
                __import__("pathlib").Path("PaceCar/Foo")))

    def test_filename_position_tokens_and_mts_extension_rewrite(self):
        gen_text = ("<LOW> MeshFile=<1234>va.MTS\n"
                    "<LOW> MeshFile=<12>suspa.MTS\n"
                    "<LOW> MeshFile=<34>helma.MTS\n")
        token_map = pipeline._veh_token_map(
            Path("MCLAREN/Bg03gpxa.veh"), b"Graphics=f1car.gen\n",
            {}, {}, {}, gen_text=gen_text)
        self.assertEqual(token_map["1234"], "Bg03")
        self.assertEqual(token_map["12"], "Bg")
        self.assertEqual(token_map["34"], "03")
        report = {"resolved_gen_tokens": {}, "gen_token_choices": {}}
        resolved = pipeline._resolve_gen_tokens(gen_text, token_map, report)
        self.assertIn("MeshFile=Bg03va.MTS", resolved)
        self.assertIn("MeshFile=Bgsuspa.MTS", resolved)
        self.assertIn("MeshFile=03helma.MTS", resolved)
        rewritten = pipeline._rewrite_mesh_extensions(resolved)
        self.assertIn("MeshFile=Bg03va.gmt", rewritten)
        self.assertIn("MeshFile=03helma.gmt", rewritten)
        self.assertNotIn(".MTS", rewritten)
        # NASCAR CAS/GEN lines carry multiple mode tokens, with or without
        # spaces between tokens, and sometimes none before MeshFile.
        multi = ("<NOTSPIN>MeshFile=nascar.MTS Render=False\n"
                 "<NOTSPIN><DASHHIGH>    MeshFile=chevcpit.MTS LODOut=(5.0)\n"
                 "<NOTSPIN>   <LOW>      MeshFile=l_arm.MTS LODOut=(6.0)\n"
                 "MeshFile=body.vrl\n")
        out = pipeline._rewrite_mesh_extensions(multi)
        self.assertIn("MeshFile=nascar.gmt Render=False", out)
        self.assertIn("MeshFile=chevcpit.gmt LODOut=(5.0)", out)
        self.assertIn("MeshFile=l_arm.gmt LODOut=(6.0)", out)
        self.assertIn("MeshFile=body.gmt", out)
        self.assertNotIn(".MTS", out)
        self.assertNotIn(".vrl", out)

    def test_windows_backslash_config_ref_resolves_exact_path(self):
        cfg = {
            Path("2004 CTS/PaceCar/pacecar.gen"): b"gen",
            Path("2004 NNS/PaceCar/pacecar.gen"): b"gen",
        }
        found = pipeline._find_source_config_ref(
            cfg, r"2004 CTS\PaceCar\pacecar.gen",
            Path("2004 NNS/PaceCar/pacecar.veh"))
        self.assertEqual(found, Path("2004 CTS/PaceCar/pacecar.gen"))

    def test_hdc_damagefile_stock_shared_fallback(self):
        report = {"unresolved_hdc_refs": [], "derived_hdc_keys": [],
                  "stock_shared_hdc_refs": []}
        out = pipeline._rewrite_hdc_file_refs(
            b"DamageFile=damage\r\n", b"DamageFile=damage\r\n",
            Path("Car.hdv"), Path("Car.hdc"), {}, {}, {}, report)
        self.assertEqual(out, b"DamageFile=damage.dmg\r\n")
        self.assertEqual(report["unresolved_hdc_refs"], [])
        self.assertEqual(report["stock_shared_hdc_refs"], [{
            "file": "Car.hdc", "key": "DamageFile", "ref": "damage",
            "target": "damage.dmg"}])

    def test_veh_cross_directory_graphics_ref_keeps_relative_path(self):
        configs = {
            Path("2004 CTS/PaceCar/pacecar.gen"): b"gen",
            Path("2004 NNS/PaceCar/pacecar.gen"): b"gen",
            Path("2004 NNS/PaceCar/pacecar.veh"): b"Graphics=2004 CTS\\PaceCar\\pacecar.gen\n",
        }
        roles = {p: ".cas" if p.suffix == ".gen" else ".car"
                 for p in configs}
        targets = {p: p.with_suffix(".cas" if p.suffix == ".gen" else ".car")
                   for p in configs}
        report = {"dropped_keys": {}, "fallback_keys": {},
                  "synthesized_keys": {}, "derived_keys": {},
                  "approximated_keys": {},
                  "unresolved_veh_refs": [], "resolved_hdc_keys": []}
        out = pipeline._convert_veh_to_car(
            Path("2004 NNS/PaceCar/pacecar.veh"),
            configs[Path("2004 NNS/PaceCar/pacecar.veh")],
            configs, roles, targets, report)
        text = out.decode("latin-1")
        self.assertIn(
            "Graphics=2004 CTS/PaceCar/pacecar.cas", text)

    def test_loose_mts_member_converts_and_resolves(self):
        """Loose car-tree .MTS files (NASCAR driver heads) become .gmt members."""
        mts = (CORPUS_ROOT / "NascarSimRacing" / "GameData" / "Vehicles"
               / "2004 NEXTEL Cup" / "Chevy" / "01" / "JNhead.MTS")
        if not mts.is_file():
            self.skipTest("NascarSimRacing MTS fixture not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "source" / "TinyCar"
            src.mkdir(parents=True)
            (src / "JNhead.MTS").write_bytes(mts.read_bytes())
            (src / "TinyCar.eng").write_bytes(
                b"RPMTorque=(0,0,0)\r\nRPMTorque=(6000,0,300)\r\n")
            (src / "TinyCar.cas").write_bytes(
                b" SearchPath=<TEAMDIR>\r\n"
                b" <NOTSPIN><DASHHIGH> MeshFile=JNhead.MTS\r\n")
            dst = Path(td) / "converted"
            report = pipeline.convert_car(src, dst)
            self.assertEqual(report["failed_meshes"], [])
            self.assertEqual(report["unresolved_cas_refs"], [])
            self.assertEqual(report["meshes"], 1)
            names = {e.name.lower() for e in mas_tool.read_archive(
                dst / "TinyCar.gtr")[1]}
            self.assertIn("jnhead.gmt", names)
            self.assertNotIn("jnhead.mts", names)
            self.assertIn("MeshFile=JNhead.gmt",
                          (dst / "TinyCar.cas").read_text(encoding="latin-1"))

    def test_gmb_encrypted_vehicle_configs_decrypt(self):
        """Top Race/TC2000/Superleague gMb1.002f configs decrypt in convert_car."""
        from corpus_paths import CORPUS_ROOT
        hdv = (CORPUS_ROOT / "SimuladorTopRace2009" / "GameData" / "Vehicles"
               / "TRV6_2009" / "trv6_09.hdv")
        if not hdv.is_file():
            self.skipTest("Top Race TRV6_2009 source not present")
        data = hdv.read_bytes()
        self.assertTrue(data.startswith(b"//[[gMb1.002f"))
        decoded = pipeline._decrypt(data)
        self.assertTrue(decoded.startswith(b"[GENERAL]"), decoded[:80])
        self.assertIn(b"Mass=", decoded)

    def test_validate_output_multi_archive_and_rejects_incomplete(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            dst = Path(td) / "converted"
            dst.mkdir()
            for name in ("A.gtr", "B.gtr"):
                mas_tool.write_archive(
                    dst / name,
                    [mas_tool.Entry(name=name[:-4] + ".gmt", offset=0,
                                    size=len(template), zsize=0,
                                    data=template)],
                    mas_type=0)
            (dst / "Car.hdc").write_bytes(b"mass=1000\r\n")
            (dst / "Car.eng").write_bytes(
                b"RPMTorque=(0,0,0)\r\nRPMTorque=(6000,0,300)\r\n")
            (dst / "Car.cas").write_bytes(
                b" SearchPath=<TEAMDIR>\r\n"
                b" MASFile=A.gtr\r\n MASFile=B.gtr\r\n")
            (dst / "Car.car").write_bytes(
                b'HDVehicle=Car.hdc\r\nGraphics=Car.cas\r\n'
                b'Sounds=default.aud\r\nHeadPhysics=headphysics.hed\r\n'
                b'Driver="A"\r\nDriver1="A"\r\nDriver2=""\r\n'
                b'ExternalDriverPosition=(0,0,0)\r\n'
                b'SteeringWheelAxis=(0,0,1)\r\n')
            result = pipeline.validate_output(dst)
            self.assertTrue(result["ok"], result["errors"])
            self.assertEqual(result["archives"], ["A.gtr", "B.gtr"])
            self.assertEqual(result["cars"], 1)
            self.assertEqual(result["members"], 2)
            # A stale source-archive reference must fail validation.
            (dst / "Car.cas").write_bytes(
                b" MASFile=Car.mas\r\n")
            self.assertFalse(pipeline.validate_output(dst)["ok"])
            # A tree with no .car files is not an installable car.
            (dst / "Car.cas").write_bytes(
                b" MASFile=A.gtr\r\n MASFile=B.gtr\r\n")
            (dst / "Car.car").unlink()
            bad = pipeline.validate_output(dst)
            self.assertFalse(bad["ok"])
            self.assertIn("no .car files in converted car tree", bad["errors"])

    def test_relocate_centered_wheel_handles_uppercase_cas_car_and_genstring(self):
        """GTR1 uppercase .CAR/.CAS + <N> wheel style tokens relocate to .sp positions."""
        import vrl_to_gmt
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        # Build tiny origin-centered wheel GMT around (0, 0, 0).
        verts = [(-0.1, -0.3, -0.3), (0.1, -0.3, -0.3), (0.1, 0.3, 0.3), (-0.1, 0.3, 0.3)]
        wheel_gmt = vrl_to_gmt.build_gmt(verts, [(0, 1, 2), (0, 2, 3)], template)
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            dst = Path(td) / "Ferrari_360"
            (dst / "JMB").mkdir(parents=True)
            (dst / "360ngt.sp").write_text(
                "[BODY]\nname=fl_wheel\npos=(0.85,0.0,-1.65)\n"
                "[BODY]\nname=fr_wheel\npos=(-0.85,0.0,-1.65)\n"
                "[BODY]\nname=rl_wheel\npos=(0.81,0.0,1.35)\n"
                "[BODY]\nname=rr_wheel\npos=(-0.81,0.0,1.35)\n",
                encoding="latin-1")
            (dst / "360ngt_Pirelli.hdc").write_text(
                "PhysicalModelFile=360NGT.sp\r\nAlignWheels=1\r\n",
                encoding="latin-1")
            (dst / "JMB" / "052_SIM_NGT_FERRARI_360.CAR").write_text(
                "HDVehicle=360ngt_Pirelli.hdc\r\nGraphics=FERRARI_360.CAS\r\n",
                encoding="latin-1")
            (dst / "FERRARI_360.CAS").write_text(
                "Instance=LFTIRE\r\n{\r\n  MeshFile=360_wheel_lf_a_style<4>.gmt\r\n}\r\n"
                "Instance=RFTIRE\r\n{\r\n  MeshFile=360_wheel_rf_a_style<4>.gmt\r\n}\r\n"
                "Instance=LRTIRE\r\n{\r\n  MeshFile=360_wheel_lr_a_style<4>.gmt\r\n}\r\n"
                "Instance=RRTIRE\r\n{\r\n  MeshFile=360_wheel_rr_a_style<4>.gmt\r\n}\r\n",
                encoding="latin-1")
            entries = [
                mas_tool.Entry(name=f"360_WHEEL_{c}_A_STYLE{s}.GMT", offset=0,
                               size=len(wheel_gmt), zsize=0, data=wheel_gmt)
                for c in ("LF", "RF", "LR", "RR") for s in (1, 2)
            ]
            mas_tool.write_archive(dst / "Ferrari_360_wheels.gtr", entries, mas_type=0)
            rep = pipeline._relocate_centered_wheel_gmt(dst)
            self.assertEqual(rep["translated_meshes"], 8)
            _mt, out_es = mas_tool.read_archive(dst / "Ferrari_360_wheels.gtr")
            by_name = {e.name.upper(): e.data for e in out_es}
            lf_c = pipeline._gmt_bounds_center(by_name["360_WHEEL_LF_A_STYLE1.GMT"], "lf")
            rr_c = pipeline._gmt_bounds_center(by_name["360_WHEEL_RR_A_STYLE2.GMT"], "rr")
            self.assertAlmostEqual(lf_c[0], 0.85, places=3)
            self.assertAlmostEqual(lf_c[2], -1.65, places=3)
            self.assertAlmostEqual(rr_c[0], -0.81, places=3)
            self.assertAlmostEqual(rr_c[2], 1.35, places=3)

    def test_normalize_tbc_compounds_for_gtr2(self):
        src = (
            "// comment\r\n"
            "[SLIPCURVE]\r\nName=\"Lateral\"\r\n"
            "[Soft Compound]\r\nFront:\r\nRadius=0.325\r\n"
            "[Hard Compound]\r\nFront:\r\nRadius=0.325\r\n"
        )
        out = pipeline._normalize_tbc_compounds_for_gtr2(src)
        self.assertIn('[COMPOUND]\r\nName="Soft Compound"\r\n', out)
        self.assertIn('[COMPOUND]\r\nName="Hard Compound"\r\n', out)
        self.assertIn("[SLIPCURVE]\r\n", out)
        self.assertNotIn("[Soft Compound]", out)
        # Already GTR2-shaped input is left untouched.
        already = '[COMPOUND]\r\nName="Soft Compound"\r\n'
        self.assertEqual(pipeline._normalize_tbc_compounds_for_gtr2(already), already)

    def test_resolve_package_gmt_textures_ancestor_and_package_scoped_rmbla(self):
        arc = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations" / "Anderstorp" / "Anderstorp.gtr"
        if not arc.is_file():
            self.skipTest("GTR2 Anderstorp.gtr template not present")
        gmt_rmbla = next(
            (e.data for e in mas_tool.read_archive(arc)[1]
             if e.name.upper().endswith("XCORNERL1S.GMT") and e.data),
            None)
        if gmt_rmbla is None:
            self.skipTest("XCORNERL1S.GMT not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            veh_root = Path(td) / "Vehicles"
            src = veh_root / "2004 CTS"
            src.mkdir(parents=True)
            (veh_root / "wcdriverhelm.bmp").write_bytes(b"BMfake")
            dst = Path(td) / "out"
            dst.mkdir()
            mas_tool.write_archive(
                dst / "car.gtr",
                [mas_tool.Entry(name="backfire.gmt", offset=0,
                                size=len(gmt_rmbla), zsize=0, data=gmt_rmbla)],
                mas_type=0)
            rep = {}
            res = pipeline._resolve_package_gmt_textures(src, dst, rep)
            self.assertEqual(res["template_fallback"], ["RMBLA.TGA"])
            self.assertTrue((dst / "RMBLA.TGA").is_file())
            self.assertGreater((dst / "RMBLA.TGA").stat().st_size, 1000)
            # Negative control: a package without RMBLA.TGA refs must NOT receive it.
            dst2 = Path(td) / "out_clean"
            dst2.mkdir()
            res2 = pipeline._resolve_package_gmt_textures(src, dst2, {})
            self.assertEqual(res2["template_fallback"], [])
            self.assertFalse((dst2 / "RMBLA.TGA").exists())

    def test_proven_mts_template_dds_fallback_requires_emit_provenance(self):
        import track_to_gtr2

        source_archive = (CORPUS_ROOT / "NT2004" / "Season04" / "Vehicles"
                          / "cdb.mas")
        stock_map = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
                     / "Anderstorp" / "Anderstorpmap.gtr")
        if not source_archive.is_file() or not stock_map.is_file():
            self.skipTest("NT2004 or stock Anderstorp reference unavailable")
        source_member = next(
            (e for e in mas_tool.read_archive(source_archive)[1]
             if e.name.upper() == "TLFA.MTS" and e.data), None)
        if source_member is None:
            self.skipTest("NT2004 TLFA.MTS reference unavailable")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            src = root / "Vehicles" / "Aarons99"
            src.mkdir(parents=True)
            mini = root / "source.mas"
            mas_tool.write_archive(mini, [source_member], mas_type=0)
            dst = root / "out"
            dst.mkdir()
            archive = dst / "cdb.gtr"
            converted = track_to_gtr2.convert_mas(
                mini, archive, collect_template_provenance=True)
            self.assertEqual(converted["converted"], 1)
            proof = converted["proven_template_fallback_members"]
            self.assertEqual(len(proof), 1)
            self.assertEqual(proof[0]["fallback_field"], "RMBLA.DDS")
            self.assertEqual(proof[0]["target_member_index"], 0)
            parallel_archive = dst / "parallel.gtr"
            parallel = track_to_gtr2.convert_mas(
                mini, parallel_archive, jobs=2,
                collect_template_provenance=True)
            self.assertEqual(
                parallel["proven_template_fallback_members"], proof)
            parallel_archive.unlink()
            proof[0]["target_archive"] = "cdb.gtr"
            _kind, entries = mas_tool.read_archive(archive)
            shifted, moved = pipeline._translate_gmt_data(
                entries[0].data, entries[0].name, (1.0, 0.0, 0.0))
            self.assertGreater(moved, 0)
            self.assertNotEqual(shifted, entries[0].data)
            entries[0].data = shifted
            mas_tool.write_archive(archive, entries, mas_type=0)
            self.assertEqual(
                pipeline._revalidate_final_template_members(
                    dst, [{**proof[0], "target_archive": "missing.gtr"}]),
                [])
            entries[0].name = "wrong.gmt"
            mas_tool.write_archive(archive, entries, mas_type=0)
            self.assertEqual(
                pipeline._revalidate_final_template_members(dst, proof), [])
            entries[0].name = "TLFA.gmt"
            entries[0].data = shifted.replace(b"RMBLA.DDS", b"OTHER.DDS")
            self.assertNotEqual(entries[0].data, shifted)
            mas_tool.write_archive(archive, entries, mas_type=0)
            self.assertEqual(
                pipeline._revalidate_final_template_members(dst, proof), [])
            entries[0].data = shifted
            mas_tool.write_archive(archive, entries, mas_type=0)
            proof = pipeline._revalidate_final_template_members(dst, proof)
            self.assertEqual(len(proof), 1)
            self.assertNotEqual(proof[0]["target_sha256"],
                                proof[0]["pre_postprocess_target_sha256"])
            out = pipeline._resolve_package_gmt_textures(
                src, dst, {}, proven_template_members=proof)
            self.assertEqual(out["template_fallback"], ["RMBLA.DDS"])
            self.assertEqual(
                hashlib.sha256((dst / "RMBLA.DDS").read_bytes()).hexdigest(),
                pipeline._STOCK_ANDERSTORP_RMBLA_SHA256)

            # An exact source ancestor remains authoritative even when the
            # converted GMT also carries a valid stock-template proof.
            (dst / "RMBLA.DDS").unlink()
            ancestor_dds = src.parent / "RMBLA.DDS"
            source_dds = b"DDS " + b"source-authored-image"
            ancestor_dds.write_bytes(source_dds)
            out = pipeline._resolve_package_gmt_textures(
                src, dst, {}, proven_template_members=proof)
            self.assertEqual((dst / "RMBLA.DDS").read_bytes(), source_dds)
            self.assertEqual(
                [row["texture"] for row in out["ancestor_loose"]],
                ["RMBLA.DDS"])
            self.assertEqual(out["template_fallback"], [])
            ancestor_dds.unlink()

            # A field without corresponding emit-time proof cannot borrow a
            # stock target image, even if the GMT bytes happen to match.
            (dst / "RMBLA.DDS").unlink()
            out = pipeline._resolve_package_gmt_textures(src, dst, {})
            self.assertEqual(out["template_fallback"], [])
            self.assertFalse((dst / "RMBLA.DDS").exists())

            bad_proof = [{**proof[0], "template_sha256": "0" * 64}]
            out = pipeline._resolve_package_gmt_textures(
                src, dst, {}, proven_template_members=bad_proof)
            self.assertEqual(out["template_fallback"], [])
            self.assertFalse((dst / "RMBLA.DDS").exists())

            _kind, entries = mas_tool.read_archive(archive)
            (dst / "authored.gmt").write_bytes(entries[0].data)
            out = pipeline._resolve_package_gmt_textures(
                src, dst, {}, proven_template_members=proof)
            self.assertEqual(out["template_fallback"], [])
            self.assertFalse((dst / "RMBLA.DDS").exists())
            (dst / "authored.gmt").unlink()

            # A second, unproven RMBLA.DDS reference vetoes the whole copy.
            authored = mas_tool.Entry(
                name="authored.gmt", offset=0, size=len(entries[0].data),
                zsize=0, data=entries[0].data)
            mas_tool.write_archive(archive, [entries[0], authored], mas_type=0)
            out = pipeline._resolve_package_gmt_textures(
                src, dst, {}, proven_template_members=proof)
            self.assertEqual(out["template_fallback"], [])
            self.assertFalse((dst / "RMBLA.DDS").exists())

            # Even a readable, uniquely named stock member is rejected if its
            # payload no longer matches the registered Anderstorp image.
            mas_tool.write_archive(archive, [entries[0]], mas_type=0)
            stock_dds = next(
                e.data for e in mas_tool.read_archive(stock_map)[1]
                if e.name.upper() == "RMBLA.DDS" and e.data)
            changed = stock_dds[:-1] + bytes([stock_dds[-1] ^ 1])
            fake_root = root / "fake_corpus"
            fake_map = (fake_root / "GTR2Steam" / "GameData" / "Locations"
                        / "Anderstorp" / "Anderstorpmap.gtr")
            fake_map.parent.mkdir(parents=True)
            mas_tool.write_archive(fake_map, [mas_tool.Entry(
                name="RMBLA.DDS", offset=0, size=len(changed), zsize=0,
                data=changed)], mas_type=0)
            with mock.patch("corpus_paths.CORPUS_ROOT", fake_root):
                out = pipeline._resolve_package_gmt_textures(
                    src, dst, {}, proven_template_members=proof)
            self.assertEqual(out["template_fallback"], [])
            self.assertFalse((dst / "RMBLA.DDS").exists())

    def test_nt2004_external_cdb_template_image_closes_selected_slots(self):
        import vehicle_batch
        import vehicle_package_report

        root = CORPUS_ROOT / "NT2004/Season04/Vehicles"
        stock = CORPUS_ROOT / "GTR2Steam/GameData/Locations/Anderstorp/Anderstorpmap.gtr"
        if not (root / "cdb.mas").is_file() or not stock.is_file():
            self.skipTest("NT2004 CDB or stock Anderstorp corpus not present")
        if not (CORPUS_ROOT / "NT2004/main.dmp").is_file():
            self.skipTest("NT2004 config archive not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            summary = vehicle_batch.run_batch(
                root, only=("Chevy/Aarons99",), resume=False, jobs=1,
                content_root=root, output_dir=base / "cars",
                report_path=base / "batch.json",
                manifest_path=base / "manifest.json")
            self.assertEqual(summary["converted"], 1)
            self.assertEqual(summary["invalid"], 0)
            self.assertEqual(summary["coverage"]["meshes"], 141)
            self.assertEqual(summary["coverage"]["archive_members"], 268)
            batch_report = json.loads((base / "batch.json").read_text())
            fallback = batch_report["results"][0]["report"]["target_template_fallback"]
            self.assertEqual(fallback["proven_members"], 16)
            self.assertEqual(fallback["sha256"],
                             pipeline._STOCK_ANDERSTORP_RMBLA_SHA256)
            package = base / "cars/Chevy/Aarons99"
            image = package / "RMBLA.DDS"
            self.assertEqual(hashlib.sha256(image.read_bytes()).hexdigest(),
                             pipeline._STOCK_ANDERSTORP_RMBLA_SHA256)
            audit = vehicle_package_report.audit_vehicle_package(
                package, content_roots=(root,), full_material_closure=True)
            self.assertEqual(vehicle_package_report._problem_count(audit), 0)
            closure = audit["material_closure"]
            self.assertEqual(closure["referenced_gmt_files_parsed"], 53)
            self.assertEqual(closure["active_texture_refs"], 110)
            self.assertEqual(closure["resolved_active_texture_refs"], 110)
            self.assertEqual(closure["unresolved_active_texture_slots"], 0)
            self.assertEqual(len(closure["ambiguous_referenced_gmts"]), 15)

    def test_resolve_package_gmt_textures_animated_00_and_ext_alias(self):
        # Uppercase archive member matching (exts_u) must resolve animated
        # 00-frame base names (RAINGLOW.TGA -> RAINGLOW00.TGA) and extension
        # aliases (INTERIOR GREY.BMP -> INTERIOR GREY.DDS).
        from PIL import Image
        import io
        arc = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations" / "Anderstorp" / "Anderstorp.gtr"
        if not arc.is_file():
            self.skipTest("GTR2 Anderstorp.gtr template not present")
        gmt_rmbla = next(
            (e.data for e in mas_tool.read_archive(arc)[1]
             if e.name.upper().endswith("XCORNERL1S.GMT") and e.data),
            None)
        if gmt_rmbla is None or b"RMBLA.TGA" not in gmt_rmbla:
            self.skipTest("XCORNERL1S.GMT with RMBLA.TGA not present")
        gmt_anim = gmt_rmbla.replace(b"RMBLA.TGA", b"RAING.TGA")
        buf = io.BytesIO()
        Image.new("RGBA", (2, 2), (10, 20, 30, 255)).save(buf, format="TGA")
        frame_bytes = buf.getvalue()
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "Vehicles" / "Chevy"
            src.mkdir(parents=True)
            dst = Path(td) / "out"
            dst.mkdir()
            mas_tool.write_archive(
                dst / "car.gtr",
                [
                    mas_tool.Entry(name="rain.gmt", offset=0,
                                   size=len(gmt_anim), zsize=0, data=gmt_anim),
                    mas_tool.Entry(name="RAING00.TGA", offset=0,
                                   size=len(frame_bytes), zsize=0,
                                   data=frame_bytes),
                ],
                mas_type=0)
            rep = {}
            res = pipeline._resolve_package_gmt_textures(src, dst, rep)
            self.assertEqual(
                res["archive_alias"],
                [{"texture": "RAING.TGA", "source": "RAING00.TGA"}])
            self.assertTrue((dst / "RAING.TGA").is_file())

    def test_gearfile_inline_double_slash_comment_resolved(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            vehicles = Path(td) / "Season01" / "Vehicles"
            src = vehicles / "Arrows"
            dst_root = Path(td) / "out"
            dst = dst_root / "Arrows"
            src.mkdir(parents=True)
            dst.mkdir(parents=True)
            gear_bytes = b"[GEAR_RATIOS]\r\nratio=(10,40)\r\n"
            (vehicles / "gear_ratios.ini").write_bytes(gear_bytes)
            configs = {
                Path("ARROWS.hdc"): (
                    b"GearFile=gear_ratios.ini // Must come before gears\r\n"
                ),
            }
            rep = {"resolved_shared_refs": [], "unresolved_shared_refs": []}
            pipeline._resolve_shared_gear_files(src, dst, configs, rep)
            self.assertEqual((dst / "gear_ratios.ini").read_bytes(), gear_bytes)
            self.assertEqual(len(rep["resolved_shared_refs"]), 1)

    def test_hdc_explicit_companions_resolve_by_role_without_guessing(self):
        hdv = Path("Team/SLF_PC.hdv")
        tyre = Path("Team/SLF_PC.tbc")
        engine = Path("Team/SLF_PC.ini")
        source = (b"[GENERAL]\r\nTireBrand=SLF_PC // tyres\r\n"
                  b"[ENGINE]\r\nNormal=SLF_PC\r\nRestrictorPlate=SLF_PC\r\n")
        configs = {hdv: source, tyre: b"tyres", engine: b"engine"}
        roles = {hdv: ".hdc", tyre: ".tyr", engine: ".eng"}
        targets = {hdv: Path("Team/SLF_PC.hdc"),
                   tyre: Path("Team/SLF_PC.tyr"),
                   engine: Path("Team/SLF_PC.eng")}
        report = {"unresolved_hdc_refs": [], "derived_hdc_keys": [],
                  "dropped_hdc_keys": []}
        out = pipeline._rewrite_hdc_file_refs(
            source, source, hdv, targets[hdv], configs, roles, targets, report)
        self.assertEqual(out, source)
        self.assertEqual(report["unresolved_hdc_refs"], [])

        resolve = pipeline._find_hdc_role_ref
        self.assertEqual(resolve(configs, roles, targets, "SLF_PC", hdv, ".tyr"), tyre)
        self.assertEqual(resolve(configs, roles, targets, "SLF_PC", hdv, ".eng"), engine)
        self.assertEqual(resolve(configs, roles, targets, "Team/SLF_PC.ini", hdv, ".eng"), engine)
        self.assertIsNone(resolve(configs, roles, targets, "SLF_PC.tbc", hdv, ".eng"))
        self.assertIsNone(resolve(configs, roles, targets, "missing.ini", hdv, ".eng"))
        self.assertIsNone(resolve(configs, roles, targets, "Other/SLF_PC.ini", hdv, ".eng"))
        self.assertIsNone(resolve(configs, roles, {hdv: targets[hdv]}, "SLF_PC", hdv, ".tyr"))
        duplicate = Path("Team/slf_pc.INI")
        configs[duplicate] = b"other"
        roles[duplicate] = ".eng"
        targets[duplicate] = Path("Team/other.eng")
        self.assertIsNone(resolve(configs, roles, targets, "SLF_PC", hdv, ".eng"))
        self.assertIsNone(resolve(configs, roles, targets, "SLF_PC.ini", hdv, ".eng"))

    def test_hdc_synthesizes_normal_when_engine_omits_it(self):
        hdc_data = b"[GENERAL]\r\nMass=600.0\r\n[ENGINE]\r\nClutchInertia=0.0143\r\n"
        eng_rel = Path("ARROWS.eng")
        configs = {Path("ARROWS.hdv"): hdc_data, eng_rel: b"EngineInertia=0.109\r\n"}
        config_roles = {Path("ARROWS.hdv"): ".hdc", eng_rel: ".eng"}
        target_rel_of = {Path("ARROWS.hdv"): Path("ARROWS.hdc"), eng_rel: Path("ARROWS.eng")}
        report = {"unresolved_hdc_refs": [], "derived_hdc_keys": [], "dropped_hdc_keys": []}
        out = pipeline._rewrite_hdc_file_refs(
            hdc_data, hdc_data, Path("ARROWS.hdv"), Path("ARROWS.hdc"),
            configs, config_roles, target_rel_of, report,
        ).decode("latin-1")
        self.assertIn("[ENGINE]\r\nNormal=ARROWS\r\n", out)
        self.assertEqual(
            report["derived_hdc_keys"],
            [{"file": "ARROWS.hdc", "key": "Normal", "ref": "ARROWS.eng"}],
        )

    def test_hdc_normal_prefers_same_stem_over_multiple_same_dir_engines(self):
        # Replicates F1 2001 Arrows: stock .hdc template contains Normal=STOCK,
        # source HDV omits Normal=, and two .eng files sit in the same dir.
        tpl_out = b"[GENERAL]\r\nMass=600.0\r\n[ENGINE]\r\nNormal=STOCK_ENG\r\nClutchInertia=0.0143\r\n"
        src_hdv = b"[GENERAL]\r\nMass=600.0\r\n[ENGINE]\r\nClutchInertia=0.0143\r\n"
        e1 = Path("ARROWS.eng")
        e2 = Path("arrowsmon.eng")
        configs = {Path("ARROWS.hdv"): src_hdv, e1: b"EngineInertia=0.109\r\n", e2: b"EngineInertia=0.109\r\n"}
        config_roles = {Path("ARROWS.hdv"): ".hdc", e1: ".eng", e2: ".eng"}
        target_rel_of = {Path("ARROWS.hdv"): Path("ARROWS.hdc"), e1: Path("ARROWS.eng"), e2: Path("arrowsmon.eng")}
        report = {"unresolved_hdc_refs": [], "derived_hdc_keys": [], "dropped_hdc_keys": []}
        out = pipeline._rewrite_hdc_file_refs(
            tpl_out, src_hdv, Path("ARROWS.hdv"), Path("ARROWS.hdc"),
            configs, config_roles, target_rel_of, report,
        ).decode("latin-1")
        self.assertIn("[ENGINE]\r\nNormal=ARROWS\r\n", out)
        self.assertNotIn("STOCK_ENG", out)
        self.assertEqual(report["dropped_hdc_keys"], [])
        self.assertEqual(
            report["derived_hdc_keys"],
            [{"file": "ARROWS.hdc", "key": "Normal", "ref": "ARROWS.eng"}],
        )

    def test_hdc_normal_stays_dropped_when_multiple_engines_lack_same_stem(self):
        # Conservative ambiguity guard: if no .eng shares the HDC stem and
        # multiple .eng files exist in the same dir, do not guess one.
        tpl_out = b"[GENERAL]\r\nMass=600.0\r\n[ENGINE]\r\nNormal=STOCK_ENG\r\nClutchInertia=0.0143\r\n"
        src_hdv = b"[GENERAL]\r\nMass=600.0\r\n[ENGINE]\r\nClutchInertia=0.0143\r\n"
        e1 = Path("eng_a.eng")
        e2 = Path("eng_b.eng")
        configs = {Path("OTHER.hdv"): src_hdv, e1: b"EngineInertia=0.1\r\n", e2: b"EngineInertia=0.2\r\n"}
        config_roles = {Path("OTHER.hdv"): ".hdc", e1: ".eng", e2: ".eng"}
        target_rel_of = {Path("OTHER.hdv"): Path("OTHER.hdc"), e1: Path("eng_a.eng"), e2: Path("eng_b.eng")}
        report = {"unresolved_hdc_refs": [], "derived_hdc_keys": [], "dropped_hdc_keys": []}
        out = pipeline._rewrite_hdc_file_refs(
            tpl_out, src_hdv, Path("OTHER.hdv"), Path("OTHER.hdc"),
            configs, config_roles, target_rel_of, report,
        ).decode("latin-1")
        self.assertNotIn("Normal=", out)
        self.assertEqual(report["derived_hdc_keys"], [])
        self.assertEqual(report["dropped_hdc_keys"], [{"file": "OTHER.hdc", "key": "Normal"}])

    def test_hdc_normal_stays_dropped_when_no_companion_engine_exists(self):
        tpl_out = b"[GENERAL]\r\nMass=600.0\r\n[ENGINE]\r\nNormal=STOCK_ENG\r\nClutchInertia=0.0143\r\n"
        src_hdv = b"[GENERAL]\r\nMass=600.0\r\n[ENGINE]\r\nClutchInertia=0.0143\r\n"
        hdv_rel = Path("ORPHAN.hdv")
        report = {"unresolved_hdc_refs": [], "derived_hdc_keys": [], "dropped_hdc_keys": []}
        out = pipeline._rewrite_hdc_file_refs(
            tpl_out, src_hdv, hdv_rel, Path("ORPHAN.hdc"),
            {hdv_rel: src_hdv}, {hdv_rel: ".hdc"},
            {hdv_rel: Path("ORPHAN.hdc")}, report,
        ).decode("latin-1")
        self.assertNotIn("Normal=", out)
        self.assertEqual(report["derived_hdc_keys"], [])
        self.assertEqual(
            report["dropped_hdc_keys"],
            [{"file": "ORPHAN.hdc", "key": "Normal"}],
        )

    def test_convert_car_f12001_arrows_like_synthetic_integration(self):
        # Mount-independent end-to-end integration test through convert_car()
        # mimicking F1 2001 Arrows: inline [ENGINE] with no Normal=, two .eng
        # companions (ARROWS.eng + arrowsmon.eng), and ancestor gear_ratios.ini
        # referenced with an inline // comment.
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            vehicles = Path(td) / "Season01" / "Vehicles"
            src = vehicles / "Arrows"
            src.mkdir(parents=True)
            gear_bytes = b"[GEAR_RATIOS]\r\nratio=(10,40)\r\n"
            gear_path = vehicles / "gear_ratios.ini"
            gear_path.write_bytes(gear_bytes)
            hdv_bytes = (
                b"[GENERAL]\r\nMass=601.9\r\n"
                b"[ENGINE]\r\nRPMTorque=(0,-12.5,-12.5)\r\n"
                b"RPMTorque=(6000,-49.6,214.6)\r\nEngineInertia=0.109\r\n"
                b"[DRIVELINE]\r\nClutchInertia=0.0143\r\n"
                b"GearFile=gear_ratios.ini // Must come before gears\r\n"
            )
            hdv_path = src / "ARROWS.hdv"
            hdv_path.write_bytes(hdv_bytes)
            (src / "arrowsmon.hdv").write_bytes(hdv_bytes)
            (src / "ARROWS.eng").write_bytes(b"RPMTorque=(0,-12,-12)\r\nEngineInertia=0.109\r\n")
            (src / "arrowsmon.eng").write_bytes(b"RPMTorque=(0,-12,-12)\r\nEngineInertia=0.109\r\n")
            (src / "Bo14.veh").write_bytes(
                b"HDVehicle=ARROWS.hdv\r\nGraphics=f1car.cas\r\n"
                b"Number=14\r\nTeam=Arrows\r\n"
            )
            (src / "f1car.cas").write_bytes(b"SearchPath=<TEAMDIR>\r\n")
            dst = Path(td) / "out" / "Arrows"
            from unittest import mock
            synth_hdc_tpl = (
                b"[GENERAL]\r\nMass=1000.0\r\n"
                b"[ENGINE]\r\nNormal=STOCK_ENG\r\nClutchInertia=0.01\r\n"
                b"[DRIVELINE]\r\nGearFile=stock.grb\r\n"
            )
            with mock.patch.object(
                pipeline, "_find_gtr2_templates",
                return_value={".hdc": synth_hdc_tpl},
            ):
                rep = pipeline.convert_car(src, dst, auto_embedded=False)
            self.assertEqual(hdv_path.read_bytes(), hdv_bytes)
            self.assertEqual(gear_path.read_bytes(), gear_bytes)
            hdc_out = (dst / "ARROWS.hdc").read_text(encoding="latin-1")
            self.assertIn("Normal=ARROWS", hdc_out)
            self.assertNotIn("Normal=arrowsmon", hdc_out)
            self.assertNotIn("STOCK_ENG", hdc_out)
            self.assertTrue((dst / "gear_ratios.ini").is_file())
            self.assertEqual((dst / "gear_ratios.ini").read_bytes(), gear_bytes)
            self.assertIn("ARROWS.hdc", {x["file"] for x in rep.get("derived_hdc_keys", [])})
            self.assertEqual(rep["unresolved_hdc_refs"], [])

    def test_resolve_shared_gear_files_input_shapes_and_isolation(self):
        # Covers (a) same-dir, (b) ancestor/series, (c) case/slash normalization,
        # (d) absent target, (e) duplicate basename in sibling family (no leak),
        # and (f) .hdv + .car callers with exact byte preservation.
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            teams = Path(td) / "Teams"
            src = teams / "SeriesA" / "CarA"
            sibling = teams / "SeriesB" / "CarB"
            src.mkdir(parents=True)
            sibling.mkdir(parents=True)
            local_bytes = b"[GEAR_RATIOS]\r\nlocal=1\r\n"
            series_bytes = b"[GEAR_RATIOS]\r\nseries=1\r\n"
            sib_bytes = b"[GEAR_RATIOS]\r\nsibling=1\r\n"
            local_file = src / "Local.grb"
            series_file = teams / "SeriesA" / "SeriesGear.grb"
            sib_file = sibling / "dup.grb"
            src_dup_file = src / "dup.grb"
            local_file.write_bytes(local_bytes)
            series_file.write_bytes(series_bytes)
            sib_file.write_bytes(sib_bytes)
            src_dup_file.write_bytes(local_bytes)
            configs = {
                Path("car.hdv"): (
                    b"GearFile=local.grb // same-dir case mismatch\r\n"
                    b"GearFile=..\\SERIESGEAR.GRB\r\n"
                    b"GearFile=dup.grb\r\n"
                    b"GearFile=missing_gear.ini\r\n"
                ),
                Path("team.car"): b'GearFile="..\\SeriesA\\SeriesGear.grb"\r\n',
            }
            dst = Path(td) / "out" / "CarA"
            dst.mkdir(parents=True)
            rep = {"resolved_shared_refs": [], "unresolved_shared_refs": []}
            pipeline._resolve_shared_gear_files(src, dst, configs, rep)
            # (a) same-dir case-insensitive
            self.assertEqual((dst / "local.grb").read_bytes(), local_bytes)
            # (b)+(c) ancestor/series relative path + case/slash normalization
            self.assertEqual((Path(td) / "out" / "SERIESGEAR.GRB").read_bytes(), series_bytes)
            # (d) absent target stays unresolved
            self.assertEqual(rep["unresolved_shared_refs"], ["missing_gear.ini"])
            # (e) local dup.grb wins; sibling family bytes never leak
            self.assertEqual((dst / "dup.grb").read_bytes(), local_bytes)
            self.assertNotEqual((dst / "dup.grb").read_bytes(), sib_bytes)
            # Exact source byte preservation
            self.assertEqual(local_file.read_bytes(), local_bytes)
            self.assertEqual(series_file.read_bytes(), series_bytes)
            self.assertEqual(sib_file.read_bytes(), sib_bytes)

    def test_resolve_shared_gear_files_equal_priority_collision_stays_unresolved(self):
        # Two sibling folders at equal depth both define collide.grb with no
        # local copy in src; resolver must leave it unresolved rather than
        # picking arbitrarily by traversal order.
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            teams = Path(td) / "Teams"
            src = teams / "SeriesA" / "CarA"
            sib1 = teams / "SeriesB" / "CarB"
            sib2 = teams / "SeriesC" / "CarC"
            for d in (src, sib1, sib2):
                d.mkdir(parents=True)
            (sib1 / "collide.grb").write_bytes(b"[GEAR_RATIOS]\r\nfrom=B\r\n")
            (sib2 / "collide.grb").write_bytes(b"[GEAR_RATIOS]\r\nfrom=C\r\n")
            dst = Path(td) / "out" / "CarA"
            dst.mkdir(parents=True)
            rep = {"resolved_shared_refs": [], "unresolved_shared_refs": []}
            pipeline._resolve_shared_gear_files(
                src, dst, {Path("car.hdv"): b"GearFile=collide.grb\r\n"}, rep
            )
            self.assertEqual(rep["unresolved_shared_refs"], ["collide.grb"])
            self.assertEqual(rep["resolved_shared_refs"], [])
            self.assertFalse((dst / "collide.grb").exists())

    def test_resolve_shared_gear_files_prefers_nearest_ancestor(self):
        # Same basename present at both SeriesA (distance 1) and Teams root
        # (distance 2) with no local copy in src; nearest ancestor must win.
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            teams = Path(td) / "Teams"
            series = teams / "SeriesA"
            src = series / "CarA"
            src.mkdir(parents=True)
            near_bytes = b"[GEAR_RATIOS]\r\ndist=1\r\n"
            far_bytes = b"[GEAR_RATIOS]\r\ndist=2\r\n"
            (series / "shared.grb").write_bytes(near_bytes)
            (teams / "shared.grb").write_bytes(far_bytes)
            dst = Path(td) / "out" / "CarA"
            dst.mkdir(parents=True)
            rep = {"resolved_shared_refs": [], "unresolved_shared_refs": []}
            pipeline._resolve_shared_gear_files(
                src, dst, {Path("car.hdv"): b"GearFile=shared.grb\r\n"}, rep
            )
            self.assertEqual(rep["unresolved_shared_refs"], [])
            self.assertEqual((dst / "shared.grb").read_bytes(), near_bytes)

    def test_resolve_shared_tires_hdv_and_hdc_semantics_and_ambiguity(self):
        # Paired synthetic test: (a) source .hdv naming a shared .tyr resolves
        # from nearest ancestor and emits at both dst and dst.parent (Teams
        # root); (b) .hdc control behaves identically; (c) equal-depth
        # ambiguous sibling .tyr stays skipped; (d) source bytes preserved.
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            teams = Path(td) / "Teams"
            series = teams / "SeriesA"
            src = series / "CarA"
            sib1 = teams / "SeriesB" / "CarB"
            sib2 = teams / "SeriesC" / "CarC"
            for d in (src, sib1, sib2):
                d.mkdir(parents=True)
            near_tyr = b"[COMPOUND]\r\nName=\"Near\"\r\n"
            far_tyr = b"[COMPOUND]\r\nName=\"Far\"\r\n"
            near_path = series / "SharedTire.tyr"
            near_path.write_bytes(near_tyr)
            (teams / "SharedTire.tyr").write_bytes(far_tyr)
            (sib1 / "Ambig.tyr").write_bytes(b"B")
            (sib2 / "Ambig.tyr").write_bytes(b"C")
            for cfg_name in ("car.hdv", "car.hdc"):
                dst = Path(td) / f"out_{cfg_name}" / "CarA"
                dst.mkdir(parents=True)
                rep = {"resolved_tires": []}
                pipeline._resolve_shared_tires(
                    src, dst,
                    {Path(cfg_name): b"TireBrand=SharedTire // comment\r\nTireBrand=Ambig\r\n"},
                    rep,
                )
                self.assertEqual((dst / "SharedTire.tyr").read_bytes(), near_tyr)
                self.assertEqual((dst.parent / "SharedTire.tyr").read_bytes(), near_tyr)
                self.assertFalse((dst / "Ambig.tyr").exists())
                self.assertEqual(len(rep["resolved_tires"]), 1)
                self.assertEqual(rep["resolved_tires"][0]["brand"], "SharedTire")
            self.assertEqual(near_path.read_bytes(), near_tyr)

    def test_resolve_shared_tires_hdc_precedes_hdv_regardless_of_order(self):
        # Deterministic precedence: when both .hdc and .hdv define the same
        # TireBrand from distinct source directories, .hdc must win in both
        # insertion orders.
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            teams = Path(td) / "Teams"
            series = teams / "SeriesA"
            dir_hdc = series / "SubHDC"
            dir_hdv = series / "SubHDV"
            dir_hdc.mkdir(parents=True)
            dir_hdv.mkdir(parents=True)
            hdc_bytes = b"[COMPOUND]\r\nName=\"FromHDC\"\r\n"
            hdv_bytes = b"[COMPOUND]\r\nName=\"FromHDV\"\r\n"
            (dir_hdc / "SameBrand.tyr").write_bytes(hdc_bytes)
            (dir_hdv / "SameBrand.tyr").write_bytes(hdv_bytes)
            hdc_rel = Path("SubHDC/car.hdc")
            hdv_rel = Path("SubHDV/car.hdv")
            source_paths = {
                hdc_rel: dir_hdc / "car.hdc",
                hdv_rel: dir_hdv / "car.hdv",
            }
            for order in (
                [(hdc_rel, b"TireBrand=SameBrand\r\n"), (hdv_rel, b"TireBrand=SameBrand\r\n")],
                [(hdv_rel, b"TireBrand=SameBrand\r\n"), (hdc_rel, b"TireBrand=SameBrand\r\n")],
            ):
                dst = Path(td) / f"out_{order[0][0].suffix}" / "CarA"
                dst.mkdir(parents=True)
                rep = {"resolved_tires": []}
                pipeline._resolve_shared_tires(
                    series, dst, dict(order), rep, source_paths=source_paths
                )
                self.assertEqual((dst / "SameBrand.tyr").read_bytes(), hdc_bytes)
                self.assertEqual(rep["resolved_tires"][0]["source"], str(dir_hdc / "SameBrand.tyr"))

    def test_resolve_shared_tires_pair_local_fallback_semantics(self):
        # Three single-vehicle cases + unrelated second vehicle pair:
        # 1) HDC=A, HDV=A -> {A}
        # 2) HDC=A, HDV=B -> {A} (paired HDV does NOT leak stale B)
        # 3) HDC omits TireBrand, HDV=B -> {B} (pair-local fallback works even
        #    when an unrelated other.hdc names A)
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            teams = Path(td) / "Teams"
            src = teams / "SeriesA" / "CarA"
            src.mkdir(parents=True)
            (src / "BrandA.tyr").write_bytes(b"[COMPOUND]\r\nName=\"A\"\r\n")
            (src / "BrandB.tyr").write_bytes(b"[COMPOUND]\r\nName=\"B\"\r\n")
            cases = [
                ("same", {Path("car.hdc"): b"TireBrand=BrandA\r\n", Path("car.hdv"): b"TireBrand=BrandA\r\n"}, ["BrandA"]),
                ("conflict", {Path("car.hdc"): b"TireBrand=BrandA\r\n", Path("car.hdv"): b"TireBrand=BrandB\r\n"}, ["BrandA"]),
                ("fallback_with_unrelated", {Path("other.hdc"): b"TireBrand=BrandA\r\n", Path("car.hdc"): b"[GENERAL]\r\n", Path("car.hdv"): b"TireBrand=BrandB\r\n"}, ["BrandA", "BrandB"]),
            ]
            for label, cfg, expected in cases:
                dst = Path(td) / f"out_{label}" / "CarA"
                dst.mkdir(parents=True)
                rep = {"resolved_tires": []}
                pipeline._resolve_shared_tires(src, dst, cfg, rep)
                got = [r["brand"] for r in rep["resolved_tires"]]
                self.assertEqual(got, expected, label)
                self.assertEqual(sorted(p.stem for p in dst.glob("*.tyr")), expected, label)

    def test_resolve_shared_tires_explicit_target_rel_of_pairing_with_rename(self):
        # When source.hdv maps via target_rel_of to renamed.hdc, its paired
        # renamed.hdc must suppress stale source.hdv TireBrand even though
        # their stems differ.
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "Teams" / "SeriesA" / "CarA"
            src.mkdir(parents=True)
            (src / "BrandA.tyr").write_bytes(b"[COMPOUND]\r\nName=\"A\"\r\n")
            (src / "BrandB.tyr").write_bytes(b"[COMPOUND]\r\nName=\"B\"\r\n")
            dst = Path(td) / "out" / "CarA"
            dst.mkdir(parents=True)
            rep = {"resolved_tires": []}
            pipeline._resolve_shared_tires(
                src, dst,
                {
                    Path("renamed.hdc"): b"TireBrand=BrandA\r\n",
                    Path("source.hdv"): b"TireBrand=BrandB\r\n",
                },
                rep,
                target_rel_of={
                    Path("renamed.hdc"): Path("renamed.hdc"),
                    Path("source.hdv"): Path("renamed.hdc"),
                },
            )
            self.assertEqual([r["brand"] for r in rep["resolved_tires"]], ["BrandA"])
            self.assertEqual(sorted(p.stem for p in dst.glob("*.tyr")), ["BrandA"])

    def test_resolve_shared_tires_multi_variant_case_norm_and_missing_mapping(self):
        # Two renamed variants + case-insensitive target key + missing mapping:
        # - src1.hdv -> out1.HDC matches OUT1.hdc (BrandA suppresses stale BrandX)
        # - src2.hdv -> out2.hdc (empty) falls back to src2.hdv BrandB
        # - src3.hdv (no target_rel_of entry) falls back to own stem -> BrandC
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "Teams" / "SeriesA" / "CarA"
            src.mkdir(parents=True)
            for name in ("BrandA", "BrandB", "BrandC", "BrandX"):
                (src / f"{name}.tyr").write_bytes(f"[COMPOUND]\r\nName=\"{name}\"\r\n".encode("latin-1"))
            dst = Path(td) / "out" / "CarA"
            dst.mkdir(parents=True)
            rep = {"resolved_tires": []}
            pipeline._resolve_shared_tires(
                src, dst,
                {
                    Path("OUT1.hdc"): b"TireBrand=BrandA\r\n",
                    Path("src1.hdv"): b"TireBrand=BrandX\r\n",
                    Path("out2.hdc"): b"[GENERAL]\r\n",
                    Path("src2.hdv"): b"TireBrand=BrandB\r\n",
                    Path("src3.hdv"): b"TireBrand=BrandC\r\n",
                },
                rep,
                target_rel_of={
                    Path("OUT1.hdc"): Path("OUT1.hdc"),
                    Path("src1.hdv"): Path("out1.HDC"),
                    Path("out2.hdc"): Path("out2.hdc"),
                    Path("src2.hdv"): Path("out2.hdc"),
                },
            )
            self.assertEqual([r["brand"] for r in rep["resolved_tires"]], ["BrandA", "BrandB", "BrandC"])
            self.assertEqual(sorted(p.stem for p in dst.glob("*.tyr")), ["BrandA", "BrandB", "BrandC"])
            self.assertFalse((dst / "BrandX.tyr").exists())


def gtl_key_values(data: bytes) -> dict:
    import gtl_to_gtr2 as gtl
    return gtl.gdb_key_values(data)


class SourceStemAliasTest(unittest.TestCase):
    def test_source_material_alias_requires_unique_selected_mount(self):
        import gmt_format
        import track_to_gtr2

        root = CORPUS_ROOT / "F1C" / "SeasonData" / "Vehicles"
        if not (root / "cdb.mas").is_file() or not (root / "cmaps.mas").is_file():
            self.skipTest("F1C source corpus unavailable")
        _, cdb = mas_tool.read_archive(root / "cdb.mas")
        _, cmaps = mas_tool.read_archive(root / "cmaps.mas")
        mts = next(e for e in cdb if e.name.upper() == "TLFS.MTS")
        bmp = next(e for e in cmaps if e.name.upper() == "BRIDGESTONE.BMP")
        converted = track_to_gtr2._convert_member_bytes(mts.name, mts.data)
        self.assertIsNotNone(converted)

        def put_archive(path, members):
            mas_tool.write_archive(path, [mas_tool.Entry(
                name=name, offset=0, size=len(data), zsize=0, data=data)
                for name, data in members], mas_type=0)

        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            src, dst = base / "source", base / "package"
            src.mkdir()
            dst.mkdir()
            put_archive(src / "cdb.mas", [(mts.name, mts.data)])
            put_archive(src / "cmaps.mas", [(bmp.name, bmp.data)])
            put_archive(dst / "cdb.gtr", [("TLFS.GMT", converted)])
            put_archive(dst / "cmaps.gtr", [(bmp.name, bmp.data)])
            (dst / "test.car").write_text("Graphics=test.cas\n", encoding="latin-1")
            cas = dst / "test.cas"
            cas.write_text("MASFile=cdb.gtr\nMASFile=cmaps.gtr\n", encoding="latin-1")
            origins = [
                {"source": str(src / "cdb.mas"), "target": "cdb.gtr",
                 "source_sha256": hashlib.sha256(
                     (src / "cdb.mas").read_bytes()).hexdigest(),
                 "outcomes": [{"member_index": 0, "source_member": mts.name,
                               "disposition": "converted", "target_member": "TLFS.GMT"}]},
                {"source": str(src / "cmaps.mas"), "target": "cmaps.gtr",
                 "source_sha256": hashlib.sha256(
                     (src / "cmaps.mas").read_bytes()).hexdigest(),
                 "outcomes": [{"member_index": 0, "source_member": bmp.name,
                               "disposition": "copied", "target_member": bmp.name}]},
            ]
            before = (dst / "cdb.gtr").read_bytes()
            self.assertEqual(pipeline._alias_source_material_stems(dst, []), [])
            self.assertEqual((dst / "cdb.gtr").read_bytes(), before)
            cas.write_text("MASFile=cdb.gtr\n", encoding="latin-1")
            self.assertEqual(pipeline._alias_source_material_stems(dst, origins), [])
            self.assertEqual((dst / "cdb.gtr").read_bytes(), before)
            cas.write_text("MASFile=cdb.gtr\nMASFile=cmaps.gtr\n", encoding="latin-1")
            put_archive(dst / "cmaps.gtr", [(bmp.name, bmp.data),
                                           (bmp.name.lower(), bmp.data)])
            self.assertEqual(pipeline._alias_source_material_stems(dst, origins), [])
            self.assertEqual((dst / "cdb.gtr").read_bytes(), before)
            put_archive(dst / "cmaps.gtr", [(bmp.name, bmp.data)])
            bad = [dict(origins[0]), origins[1]]
            bad[0]["outcomes"] = [{**origins[0]["outcomes"][0],
                                   "source_member": "OTHER.MTS"}]
            self.assertEqual(pipeline._alias_source_material_stems(dst, bad), [])
            self.assertEqual((dst / "cdb.gtr").read_bytes(), before)
            loose = dst / "extra" / "BRIDGESTONE.TGA"
            loose.parent.mkdir()
            loose.write_bytes(b"competing loose image")
            self.assertEqual(pipeline._alias_source_material_stems(dst, origins), [])
            self.assertEqual((dst / "cdb.gtr").read_bytes(), before)
            loose.unlink()
            original_source = (src / "cdb.mas").read_bytes()
            put_archive(src / "cdb.mas", [(mts.name, mts.data),
                                          ("UNRELATED.TXT", b"changed")])
            self.assertEqual(pipeline._alias_source_material_stems(dst, origins), [])
            self.assertEqual((dst / "cdb.gtr").read_bytes(), before)
            (src / "cdb.mas").write_bytes(original_source)
            original_images = (src / "cmaps.mas").read_bytes()
            put_archive(src / "cmaps.mas", [("OTHER.BMP", bmp.data)])
            renamed = [origins[0], dict(origins[1])]
            renamed[1]["source_sha256"] = hashlib.sha256(
                (src / "cmaps.mas").read_bytes()).hexdigest()
            renamed[1]["outcomes"] = [{**origins[1]["outcomes"][0],
                                       "source_member": "OTHER.BMP"}]
            self.assertEqual(pipeline._alias_source_material_stems(dst, renamed), [])
            self.assertEqual((dst / "cdb.gtr").read_bytes(), before)
            (src / "cmaps.mas").write_bytes(original_images)
            changes = pipeline._alias_source_material_stems(dst, origins)
            self.assertEqual(len(changes), 1)
            self.assertEqual(changes[0]["source_token"], "BRIDGESTONE")
            _, final = mas_tool.read_archive(dst / "cdb.gtr")
            refs = [r["name"] for m in gmt_format.parse_gmt(
                "TLFS.GMT", final[0].data).materials
                for r in gmt_format.material_texture_records(m)]
            self.assertEqual(refs, [bmp.name])
            self.assertEqual(pipeline._alias_source_material_stems(dst, origins), [])


if __name__ == "__main__":
    unittest.main()
