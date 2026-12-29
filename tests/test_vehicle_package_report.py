"""Quick-tier tests for the semantic/dependency car-package auditor."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import mas_tool  # noqa: E402
import vehicle_package_report as report  # noqa: E402


class VehiclePackageReportTest(unittest.TestCase):
    def _make_package(self, td: Path, *, missing_mesh: bool = False) -> Path:
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        pkg = td / "Car"
        pkg.mkdir()
        members = [mas_tool.Entry(name="body.gmt", offset=0,
                                  size=len(template), zsize=0, data=template)]
        mas_tool.write_archive(pkg / "Car.gtr", members, mas_type=0)
        cas = " SearchPath=<TEAMDIR>\r\n MASFile=Car.gtr\r\n"
        cas += (" MeshFile=missing.gmt\r\n" if missing_mesh
                else " MeshFile=body.gmt\r\n")
        (pkg / "Car.cas").write_text(cas, encoding="latin-1")
        (pkg / "Car.hdc").write_text("mass=1000\r\n", encoding="latin-1")
        (pkg / "Car.eng").write_text(
            "RPMTorque=(0,0,0)\r\nRPMTorque=(6000,0,300)\r\n",
            encoding="latin-1")
        (pkg / "Car.grb").write_text(
            "[GEAR_RATIOS]\r\nratio=(10,40)\r\n"
            "[FINAL_DRIVE]\r\nbevel=(1,1)\r\nratio=(10,30)\r\n",
            encoding="latin-1")
        (pkg / "Car.car").write_text(
            'HDVehicle=Car.hdc\r\nGraphics=Car.cas\r\n'
            'Sounds=default.aud\r\nHeadPhysics=headphysics.hed\r\n'
            'Driver="A"\r\nDriver1="A"\r\nDriver2=""\r\n'
            'ExternalDriverPosition=(0,0,0)\r\n'
            'SteeringWheelAxis=(0,0,1)\r\n', encoding="latin-1")
        return pkg

    def test_clean_package_and_source_compare(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            pkg = self._make_package(base)
            src = base / "source"
            src.mkdir()
            (src / "Car_engine.ini").write_text(
                "RPMTorque=(0,0,0)\r\nRPMTorque=(6000,0,300)\r\n",
                encoding="latin-1")
            (src / "Car_gears.ini").write_text(
                "[GEAR_RATIOS]\r\nratio=(10,40)\r\n"
                "[FINAL_DRIVE]\r\nbevel=(1,1)\r\nratio=(10,30)\r\n",
                encoding="latin-1")
            (src / "Car.hdv").write_text(
                "[GENERAL]\r\nMass=1000\r\n", encoding="latin-1")
            res = report.audit_vehicle_package(pkg, source=src, sample_gmt=1)
            self.assertEqual(report._problem_count(res), 0, res)
            self.assertEqual(res["cars"], 1)
            self.assertEqual(res["cas_files"], 1)
            self.assertEqual(res["local_archives"], 1)
            self.assertEqual(res["gmt_sampled"], 1)
            self.assertEqual(res["missing_car_refs"], [])
            self.assertEqual(res["unresolved_meshes"], [])
            self.assertTrue(res["source_compare"]["torque_curves_preserved"])
            self.assertTrue(res["source_compare"]["gear_pools_preserved"])
            self.assertTrue(res["source_compare"]["mass_preserved"])

    def test_source_compare_includes_upgrade_modified_mass(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "source"
            (src / "Teams").mkdir(parents=True)
            (src / "Car.hdv").write_bytes(
                b"[GENERAL]\r\nMass=1000\r\n")
            (src / "Car_Upgrades.ini").write_bytes(
                b'UpgradeClass="Stock"\r\n{\r\n AIList\r\n {\r\n'
                b"  Engine=0\r\n }\r\n}\r\n"
                b'UpgradeClass="Built"\r\n{\r\n AIList\r\n {\r\n'
                b"  Engine=1\r\n }\r\n}\r\n"
                b'UpgradeType="Engine"\r\n{\r\n'
                b' UpgradeLevel="Stock"\r\n {\r\n'
                b"  HDV=[GENERAL]\r\n  HDV=Mass=1000\r\n }\r\n"
                b' UpgradeLevel="Built"\r\n {\r\n'
                b"  HDV=[GENERAL]\r\n  HDV=Mass*=1.1\r\n }\r\n"
                b"}\r\n")
            for name, cls in (("Stock", "Stock"), ("Built", "Built")):
                (src / "Teams" / f"{name}.veh").write_bytes(
                    f"HDVehicle=Car.hdv\r\nUpgrades=Car_Upgrades.ini\r\n"
                    f"AIUpgradeClass={cls}\r\n".encode())
            physics = {"values": {"eng_curves": [], "grb_pools": [],
                                  "hdc_masses": [1000.0, 1100.0]}}
            result = report._source_compare(src, physics)
            self.assertTrue(result["mass_preserved"], result)
            self.assertEqual(result["differences"], [])

    def test_local_shared_archive_resolves_meshes(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            pkg = self._make_package(base)
            # Add a local TALENT.gtr and reference one of its meshes from the
            # .cas; it must be counted/resolved instead of treated unresolved.
            members = [mas_tool.Entry(name="driver.gmt", offset=0,
                                      size=len(template), zsize=0,
                                      data=template)]
            mas_tool.write_archive(pkg / "TALENT.gtr", members, mas_type=0)
            cas = (pkg / "Car.cas").read_text(encoding="latin-1")
            (pkg / "Car.cas").write_text(
                cas + " MASFile=TALENT.gtr\r\n MeshFile=driver.gmt\r\n",
                encoding="latin-1")
            res = report.audit_vehicle_package(pkg, sample_gmt=1)
            self.assertEqual(res["unresolved_meshes"], [])
            self.assertEqual(res["local_archives"], 2)
            self.assertEqual(report._problem_count(res), 0, res)

    def test_issue_taxonomy_classifies_mts_and_style_refs(self):
        res = {
            "unresolved_meshes": [
                "Car.cas: body.MTS", "Car.cas: LIGHT_STYLE<1>_A.gmt",
                "Car.cas: missing.gmt"],
            "external_meshes": ["Car.cas: stockmesh.gmt"],
            "stale_mas": ["Car.cas: old.mas"],
            "physics": {"parse_errors": ["Car.hdc: boom"],
                        "validation_warnings": [{"file": "Car.aud",
                                                 "problems": ["x"]}]},
        }
        buckets = report.classify_issues(res)
        self.assertEqual(len(buckets["unconverted_mesh_extension"]), 1)
        self.assertEqual(len(buckets["unresolved_style_or_gen_token"]), 1)
        self.assertEqual(len(buckets["missing_mesh_member"]), 1)
        self.assertEqual(len(buckets["external_shared_mesh"]), 1)
        self.assertEqual(len(buckets["archive_reference:stale_mas"]), 1)
        self.assertEqual(len(buckets["physics_parse_error"]), 1)
        self.assertEqual(len(buckets["physics_validation_warning"]), 1)

    def test_midname_style_token_variants_resolve(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            pkg = self._make_package(base)
            members = [mas_tool.Entry(name=f"LIGHT_STYLE{n}_LF_A.GMT",
                                      offset=0, size=len(template), zsize=0,
                                      data=template)
                       for n in (1, 2)]
            mas_tool.write_archive(pkg / "Car.gtr", members, mas_type=0)
            (pkg / "Car.cas").write_text(
                " SearchPath=<TEAMDIR>\r\n MASFile=Car.gtr\r\n"
                " MeshFile=LIGHT_STYLE<1>_LF_A.gmt\r\n", encoding="latin-1")
            res = report.audit_vehicle_package(pkg, sample_gmt=1)
            self.assertEqual(res["unresolved_meshes"], [])
            self.assertEqual(report._problem_count(res), 0, res)

    def test_letter_genstring_selector_resolves_exact_package_member(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            pkg = self._make_package(base)
            (pkg / "Car.car").write_text(
                (pkg / "Car.car").read_text(encoding="latin-1")
                + "GenString=CR0061\r\n", encoding="latin-1")
            members = [mas_tool.Entry(
                name="CR_LISTER_CHASSIS_A.GMT", offset=0,
                size=len(template), zsize=0, data=template)]
            mas_tool.write_archive(pkg / "Car.gtr", members, mas_type=0)
            (pkg / "Car.cas").write_text(
                " SearchPath=<TEAMDIR>\r\n MASFile=Car.gtr\r\n"
                " MeshFile=<12>_LISTER_CHASSIS_A.gmt\r\n"
                " MeshFile=<12>_LISTER_CHASSIS_B.gmt\r\n"
                " MeshFile=<89>_LISTER_CHASSIS_A.gmt\r\n",
                encoding="latin-1")
            res = report.audit_vehicle_package(pkg, sample_gmt=1)
            self.assertEqual(
                res["unresolved_meshes"], [
                    "Car.cas: <12>_LISTER_CHASSIS_B.gmt",
                    "Car.cas: <89>_LISTER_CHASSIS_A.gmt"], res)

    def test_letter_genstring_selector_resolves_package_local_loose_file(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = self._make_package(Path(td))
            car = pkg / "Car.car"
            car.write_text(
                car.read_text(encoding="latin-1")
                + "GenString=CR0061\r\n", encoding="latin-1")
            (pkg / "CR_LISTER_CHASSIS_A.GMT").write_bytes(template)
            (pkg / "Car.cas").write_text(
                " SearchPath=<TEAMDIR>\r\n MASFile=Car.gtr\r\n"
                " MeshFile=<12>_LISTER_CHASSIS_A.gmt\r\n",
                encoding="latin-1")
            res = report.audit_vehicle_package(pkg, sample_gmt=1)
            self.assertEqual(res["unresolved_meshes"], [], res)

    def test_letter_genstring_selector_is_scoped_to_referencing_car(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            pkg = self._make_package(base)
            car = pkg / "Car.car"
            car.write_text(
                car.read_text(encoding="latin-1")
                + "GenString=CR0061\r\n", encoding="latin-1")
            members = [mas_tool.Entry(
                name="LI_LISTER_CHASSIS_A.GMT", offset=0,
                size=len(template), zsize=0, data=template)]
            mas_tool.write_archive(pkg / "Car.gtr", members, mas_type=0)
            (pkg / "Car.cas").write_text(
                " SearchPath=<TEAMDIR>\r\n MASFile=Car.gtr\r\n"
                " MeshFile=<12>_LISTER_CHASSIS_A.gmt\r\n",
                encoding="latin-1")
            res = report.audit_vehicle_package(pkg, sample_gmt=1)
            self.assertIn(
                "Car.cas: <12>_LISTER_CHASSIS_A.gmt",
                res["unresolved_meshes"], res)

    def test_shared_cas_requires_each_consuming_car_variant(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = self._make_package(Path(td))
            original = (pkg / "Car.car").read_text(encoding="latin-1")
            (pkg / "Car.car").write_text(
                original + "GenString=CR0061\r\n", encoding="latin-1")
            (pkg / "Other.car").write_text(
                original + "GenString=LI0061\r\n", encoding="latin-1")
            (pkg / "Car.cas").write_text(
                " SearchPath=<TEAMDIR>\r\n MASFile=Car.gtr\r\n"
                " MeshFile=<12>_LISTER_CHASSIS_A.gmt\r\n",
                encoding="latin-1")

            members = [mas_tool.Entry(
                name=name, offset=0, size=len(template), zsize=0,
                data=template) for name in (
                    "CR_LISTER_CHASSIS_A.GMT", "LI_LISTER_CHASSIS_A.GMT")]
            mas_tool.write_archive(pkg / "Car.gtr", members, mas_type=0)
            complete = report.audit_vehicle_package(pkg, sample_gmt=1)
            self.assertEqual(complete["unresolved_meshes"], [], complete)

            mas_tool.write_archive(pkg / "Car.gtr", members[:1], mas_type=0)
            incomplete = report.audit_vehicle_package(pkg, sample_gmt=1)
            self.assertIn(
                "Car.cas: <12>_LISTER_CHASSIS_A.gmt",
                incomplete["unresolved_meshes"], incomplete)

    def test_genstring_selector_does_not_use_unrelated_archive(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = self._make_package(Path(td))
            car = pkg / "Car.car"
            car.write_text(
                car.read_text(encoding="latin-1")
                + "GenString=CR0061\r\n", encoding="latin-1")
            unrelated = [mas_tool.Entry(
                name="CR_LISTER_CHASSIS_A.GMT", offset=0,
                size=len(template), zsize=0, data=template)]
            mas_tool.write_archive(pkg / "Unrelated.gtr", unrelated,
                                   mas_type=0)
            (pkg / "Car.cas").write_text(
                " SearchPath=<TEAMDIR>\r\n MASFile=Car.gtr\r\n"
                " MeshFile=<12>_LISTER_CHASSIS_A.gmt\r\n",
                encoding="latin-1")
            res = report.audit_vehicle_package(pkg, sample_gmt=1)
            self.assertIn(
                "Car.cas: <12>_LISTER_CHASSIS_A.gmt",
                res["unresolved_meshes"], res)

    def test_shared_cas_with_unknown_genstring_stays_unresolved(self):
        from race07_to_gtr2 import _find_gtr2_gmt_template
        template = _find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = self._make_package(Path(td))
            original = (pkg / "Car.car").read_text(encoding="latin-1")
            (pkg / "Car.car").write_text(
                original + "GenString=CR0061\r\n", encoding="latin-1")
            (pkg / "Other.car").write_text(original, encoding="latin-1")
            member = mas_tool.Entry(
                name="CR_LISTER_CHASSIS_A.GMT", offset=0,
                size=len(template), zsize=0, data=template)
            mas_tool.write_archive(pkg / "Car.gtr", [member], mas_type=0)
            (pkg / "Car.cas").write_text(
                " SearchPath=<TEAMDIR>\r\n MASFile=Car.gtr\r\n"
                " MeshFile=<12>_LISTER_CHASSIS_A.gmt\r\n",
                encoding="latin-1")
            res = report.audit_vehicle_package(pkg, sample_gmt=1)
            self.assertIn(
                "Car.cas: <12>_LISTER_CHASSIS_A.gmt",
                res["unresolved_meshes"], res)

    def test_unselected_cas_mesh_is_advisory_until_car_selects_it(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = self._make_package(Path(td))
            (pkg / "Alternate.cas").write_text(
                "MASFile=Car.gtr\r\n"
                "MeshFile=<12>_ALT_WHEEL.gmt\r\n", encoding="latin-1")
            car = pkg / "Car.car"
            original = car.read_text(encoding="latin-1")
            car.write_text(original + "GenString=CR0061\r\n",
                           encoding="latin-1")

            advisory = report.audit_vehicle_package(pkg, sample_gmt=1)
            ref = "Alternate.cas: <12>_ALT_WHEEL.gmt"
            self.assertEqual(advisory["unresolved_meshes"], [], advisory)
            self.assertEqual(advisory["unreferenced_cas_meshes"], [ref])
            self.assertEqual(report._problem_count(advisory), 0)
            compact = report.compact_audit(advisory)
            self.assertEqual(compact["counts"]["unreferenced_cas_meshes"], 1)
            self.assertEqual(compact["unreferenced_cas_meshes"], [ref])
            aggregate = report.summarize_audits([{"audit": compact}])
            self.assertEqual(aggregate["counts"]["unreferenced_cas_meshes"], 1)
            self.assertEqual(aggregate["problems"], 0)

            car.write_text(original.replace("Graphics=Car.cas",
                                            "Graphics=Alternate.cas")
                           + "GenString=CR0061\r\n", encoding="latin-1")
            selected = report.audit_vehicle_package(pkg, sample_gmt=1)
            self.assertEqual(selected["unresolved_meshes"], [ref], selected)
            self.assertEqual(selected["unreferenced_cas_meshes"], [])
            self.assertGreater(report._problem_count(selected), 0)

    def test_missing_mesh_and_stale_cas_ref_are_flagged(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            pkg = self._make_package(base, missing_mesh=True)
            res = report.audit_vehicle_package(pkg, sample_gmt=1)
            self.assertIn("Car.cas: missing.gmt", res["unresolved_meshes"])
            self.assertEqual(res["issue_taxonomy"].get("missing_mesh_member"), 1)
            self.assertGreater(report._problem_count(res), 0)
            (pkg / "Car.cas").write_text(
                " MASFile=Car.mas\r\n", encoding="latin-1")
            res2 = report.audit_vehicle_package(pkg, sample_gmt=1)
            self.assertIn("Car.cas: Car.mas", res2["stale_mas"])
            self.assertEqual(
                res2["issue_taxonomy"].get("archive_reference:stale_mas"), 1)
            self.assertGreater(report._problem_count(res2), 0)

    def test_corrupt_archive_and_missing_cas_refs_are_flagged(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = self._make_package(Path(td))
            (pkg / "Car.gtr").write_bytes(b"not a MAS archive")
            res = report.audit_vehicle_package(pkg, sample_gmt=1)
            self.assertTrue(any("archive error" in entry
                                for entry in res["gmt_parse_errors"]), res)
            self.assertIn("Car.cas: body.gmt", res["unresolved_meshes"])
            self.assertGreater(report._problem_count(res), 0)
            self.assertGreaterEqual(
                res["issue_taxonomy"].get("gmt_parse_error", 0), 1)
            self.assertEqual(
                res["issue_taxonomy"].get("missing_mesh_member"), 1)

            (pkg / "Car.cas").write_text(
                " SearchPath=<TEAMDIR>\r\n", encoding="latin-1")
            no_mas = report.audit_vehicle_package(pkg, sample_gmt=1)
            self.assertIn("Car.cas: no MASFile reference",
                          no_mas["missing_mas"])
            self.assertEqual(
                no_mas["issue_taxonomy"].get("archive_reference:missing_mas"),
                1)

            (pkg / "Car.cas").write_text(
                " MASFile=External.gtr\r\n MeshFile=body.gmt\r\n",
                encoding="latin-1")
            external = report.audit_vehicle_package(pkg, sample_gmt=1)
            self.assertIn("Car.cas: External.gtr", external["external_mas"])
            self.assertIn("Car.cas: body.gmt", external["external_meshes"])
            self.assertEqual(external["unresolved_meshes"], [])
            self.assertEqual(
                external["issue_taxonomy"].get("external_shared_mesh"), 1)
            self.assertNotIn(
                "missing_mesh_member", external["issue_taxonomy"])

    def test_broken_and_binary_hdc_classification(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = self._make_package(Path(td))
            car_text = (pkg / "Car.car").read_text(encoding="latin-1")
            (pkg / "Car.car").write_text(
                car_text.replace("Car.hdc", "Missing.hdc"), encoding="latin-1")
            missing = report.audit_vehicle_package(pkg, sample_gmt=1)
            self.assertIn("Car.car: hdvehicle=Missing.hdc",
                          missing["missing_car_refs"])
            self.assertEqual(
                missing["issue_taxonomy"].get("missing_car_refs"), 1)

            (pkg / "Car.car").write_text(car_text, encoding="latin-1")
            (pkg / "Car.hdc").write_bytes(b"malformed hdc line without equals\n")
            broken = report.audit_vehicle_package(pkg, sample_gmt=1)
            hdc_warnings = [w for w in broken["physics"]["validation_warnings"]
                            if w.get("file") == "Car.hdc"]
            self.assertTrue(hdc_warnings, broken)
            self.assertGreaterEqual(
                broken["issue_taxonomy"].get("physics_validation_warning", 0), 1)
            self.assertEqual(broken["physics"]["binary_hdc_files"], [])

            (pkg / "Car.hdc").write_bytes(b"\x00\x01binary-hdc" + b"\x00" * 16)
            binary = report.audit_vehicle_package(pkg, sample_gmt=1)
            self.assertEqual(binary["physics"]["binary_hdc_files"],
                             ["Car.hdc"])
            self.assertEqual(
                [w for w in binary["physics"]["validation_warnings"]
                 if w.get("file") == "Car.hdc"], [])
            compact = report.compact_audit(binary)
            self.assertEqual(
                compact["counts"]["physics_binary_hdc_files"], 1)
            self.assertEqual(report.audit_problem_count(binary), 0)
            self.assertEqual(
                report.audit_counts(binary)["physics_binary_hdc_files"], 1)


if __name__ == "__main__":
    unittest.main()
