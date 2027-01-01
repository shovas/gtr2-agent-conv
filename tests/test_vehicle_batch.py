"""Quick-tier tests for the resumable vehicle batch driver."""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import vehicle_batch as batch  # noqa: E402


class VehicleBatchTest(unittest.TestCase):
    def test_compact_car_cas_variant_provenance(self):
        def variant(i):
            return {"vehicle": f"{i}/Driver.car", "source": "Cars/model.cas",
                    "target": f"Cars/model_{i}.cas",
                    "archives": [{"ref": "team.mas", "source": f"{i}/team.mas",
                                  "sha256": "ab" * 32}]}

        for raw in ({}, {"car_cas_variants": []}):
            result = batch._compact_report(raw)
            self.assertEqual(result["car_cas_variant_count"], 0)
            self.assertEqual(result["car_cas_variants"], [])
            self.assertEqual(result["car_cas_variants_omitted"], 0)

        variants = [variant(i) for i in range(7)]
        result = batch._compact_report({"car_cas_variants": variants})
        self.assertEqual(result["car_cas_variant_count"], 7)
        self.assertEqual(result["car_cas_variants"], variants)
        self.assertEqual(result["car_cas_variants_omitted"], 0)
        self.assertEqual(json.loads(json.dumps(result)), result)

        variants = [variant(i) for i in range(13)]
        result = batch._compact_report({"car_cas_variants": variants})
        self.assertEqual(result["car_cas_variant_count"], 13)
        self.assertEqual(result["car_cas_variants"], variants[:10])
        self.assertEqual(result["car_cas_variants_omitted"], 3)

        for unsafe in ("/private/car", "../car", "x/../car", "C:\\private\\car",
                       "\\\\server\\share", "x\nprivate", "x//car"):
            with self.subTest(unsafe=unsafe):
                bad = variant(0)
                bad["archives"][0]["source"] = unsafe
                compact = batch._compact_report({"car_cas_variants": [bad]})
                self.assertEqual(compact["car_cas_variants"], [])
                self.assertEqual(compact["car_cas_variants_omitted"], 1)
                self.assertNotIn(unsafe, json.dumps(compact))

        # Unknown fields cannot leak private metadata into compact reports.
        good = variant(0)
        good["private"] = "/private/path"
        good["archives"][0]["private"] = "/private/path"
        compact = batch._compact_report({"car_cas_variants": [good]})
        self.assertNotIn("/private/path", json.dumps(compact))

    def test_exact_keys_are_casefolded_complete_model_keys(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Vehicles"
            for key in ("GT", "GT3", "Other/GT", "OtherX"):
                model = root / key
                model.mkdir(parents=True, exist_ok=True)
                (model / f"{model.name}.hdv").write_text("x")
                (model / f"{model.name}.veh").write_text("x")

            def keys(**filters):
                result = batch.run_batch(
                    root, dry_run=True, auto_config_archive=False, **filters)
                return [item["key"] for item in result["plan"]]

            self.assertEqual(keys(exact_keys=("gt",)), ["GT"])
            self.assertEqual(keys(exact_keys=("other/gt", "GT")),
                             ["GT", "Other/GT"])
            self.assertEqual(keys(exact_keys=("missing",)), [])
            self.assertEqual(keys(only=("Other",),
                                  exact_keys=("GT", "Other/GT")),
                             ["Other/GT"])
            self.assertEqual(keys(only=("GT",)), ["GT", "GT3", "Other/GT"])

            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = batch.main([
                    str(root), "--dry-run", "--no-auto-config-archive",
                    "--exact-key", "gt", "--exact-key", "OTHER/GT"])
            self.assertEqual(code, 0)
            self.assertEqual([item["key"] for item in json.loads(
                buf.getvalue())["plan"]], ["GT", "Other/GT"])

    def test_discover_flat_and_nested_model_roots(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            flat = root / "ModelA"
            (flat / "Teams").mkdir(parents=True)
            (flat / "ModelA.hdv").write_text("x")
            (flat / "Teams" / "a.veh").write_text("x")
            cls = root / "Class" / "ModelB"
            (cls / "Sub").mkdir(parents=True)
            (cls / "ModelB.gen").write_text("x")
            (cls / "Sub" / "b.veh").write_text("x")
            fallback = root / "ModelC" / "inner"
            fallback.mkdir(parents=True)
            (fallback / "c.veh").write_text("x")
            items = batch.discover(root)
            self.assertEqual([it["key"] for it in items],
                             ["Class/ModelB", "ModelA", "ModelC/inner"])

    def test_batch_resume_skip_and_audit_summary(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Vehicles"
            for name in ("Alpha", "Beta"):
                d = root / name
                d.mkdir(parents=True)
                (d / f"{name}.hdv").write_text("x")
                (d / "Teams").mkdir()
                (d / "Teams" / f"{name}.veh").write_text("x")

            def fake_convert(src, dst, **kwargs):
                dst.mkdir(parents=True, exist_ok=True)
                return {
                    "meshes": 2, "failed_meshes": [], "archive_members": 3,
                    "car_stubs": 1, "veh_converted": 1, "textures": 0,
                    "converted_formats": {".veh->.car": 1},
                    "main_archive": "Alpha.gtr",
                    "unresolved_cas_refs": [], "unresolved_mas_refs": [],
                    "unresolved_hdc_refs": [], "unresolved_veh_refs": [],
                    "failed_configs": [],
                    "physics": {"warnings": [], "values": {"mass_kg": 1000}},
                    "source_overlays": {},
                }

            def fake_validate(dst):
                return {"ok": True, "errors": [], "warnings": []}

            def fake_audit(dst, source=None, sample_gmt=5):
                return {
                    "cars": 1, "cas_files": 1, "local_archives": 1,
                    "archive_members": 3, "gmt_sampled": 1,
                    "gmt_parse_errors": [], "material_warnings": 0,
                    "missing_car_keys": [], "missing_car_refs": [],
                    "missing_mas": [], "stale_mas": [], "invalid_mas": [],
                    "external_mas": [], "unresolved_meshes": [],
                    "external_meshes": [],
                    "physics": {"parse_errors": [],
                                "validation_warnings": []},
                    "source_compare": None,
                }

            report = Path(td) / "report.json"
            manifest = Path(td) / "manifest.json"
            with patch.object(batch, "convert_car", fake_convert), \
                    patch.object(batch, "validate_output", fake_validate), \
                    patch.object(batch, "audit_vehicle_package", fake_audit):
                first = batch.run_batch(
                    root, limit=1, report_path=report,
                    manifest_path=manifest, sample_gmt=1)
                self.assertEqual(first["items"], 1)
                self.assertEqual(first["converted"], 1)
                self.assertEqual(first["coverage"]["cars"], 1)
                self.assertEqual(first["audit_summary"]["packages"], 1)
                self.assertEqual(first["audit_summary"]["cars"], 1)
                self.assertEqual(first["audit_summary"]["problems"], 0)
                data = json.loads(report.read_text())
                self.assertEqual(data["summary"]["items"], 1)
                self.assertEqual(data["summary"]["audit_summary"]["packages"], 1)
                self.assertEqual(data["results"][0]["status"], "converted")
                second = batch.run_batch(
                    root, report_path=report, manifest_path=manifest,
                    sample_gmt=1)
                self.assertEqual(second["items"], 2)
                self.assertEqual(second["skipped"], 1)
                self.assertEqual(second["converted"], 1)
                self.assertEqual(second["coverage"]["veh_converted"], 2)
                self.assertEqual(second["audit_summary"]["packages"], 2)
                self.assertEqual(second["audit_summary"]["cars"], 2)

    def test_compact_audit_preserves_exact_counts_past_sample_truncation(self):
        audit = {
            "cars": 1, "cas_files": 1, "local_archives": 1,
            "archive_members": 3, "gmt_sampled": 2,
            "unresolved_meshes": [f"Car.cas: missing{i}.gmt"
                                  for i in range(12)],
            "external_meshes": [f"Car.cas: shared{i}.gmt" for i in range(11)],
            "gmt_parse_errors": ["x.gmt: boom"],
            "material_warnings": 3,
            "texture_refs_sampled": 7,
            "unresolved_texture_names": [f"t{i}.dds" for i in range(11)],
            "physics": {"parse_errors": ["Car.hdc: bad"],
                        "validation_warnings": [{"file": "Car.aud",
                                                 "problems": ["w"]}]},
            "source_compare": {"differences": ["mass mismatch"]},
            "issue_taxonomy": {"missing_mesh_member": 12,
                               "external_shared_mesh": 11},
            "issue_taxonomy_samples": {"missing_mesh_member": []},
        }
        compact = batch._compact_audit(audit)
        self.assertEqual(len(compact["unresolved_meshes"]), 10)
        self.assertEqual(compact["counts"]["unresolved_meshes"], 12)
        self.assertEqual(compact["counts"]["external_meshes"], 11)
        self.assertEqual(compact["counts"]["unresolved_texture_names"], 11)
        self.assertEqual(compact["counts"]["physics_parse_errors"], 1)
        self.assertEqual(compact["counts"]["physics_validation_warnings"], 1)
        self.assertEqual(compact["counts"]["source_compare_differences"], 1)
        self.assertEqual(compact["problems"], 12 + 1 + 1 + 1)
        self.assertEqual(compact["issue_taxonomy"]["missing_mesh_member"], 12)

    def test_summarize_audits_aggregates_compact_and_legacy_results(self):
        results = [
            {"status": "converted", "audit": {
                "problems": 2, "cars": 2, "cas_files": 2,
                "local_archives": 1, "archive_members": 4, "gmt_sampled": 1,
                "counts": {"unresolved_meshes": 2, "material_warnings": 1,
                           "external_meshes": 3, "source_compare_differences": 0},
                "issue_taxonomy": {"missing_mesh_member": 2},
                "source_compare": {"differences": [],
                                   "mass_preserved": True}}},
            {"status": "invalid", "audit": {
                "problems": 1, "cars": 1, "cas_files": 1,
                "local_archives": 2, "archive_members": 5, "gmt_sampled": 2,
                # legacy compact audit without counts or taxonomy
                "unresolved_meshes": ["Car.cas: missing.gmt"],
                "missing_mas": ["Car.cas: no MASFile reference"],
                "physics": {"parse_errors": [],
                            "validation_warnings": []},
                "source_compare": {"error": "unreadable source"}}},
            {"status": "error", "audit": {}},
        ]
        summary = batch.summarize_audits(results)
        self.assertEqual(summary["packages"], 2)
        self.assertEqual(summary["packages_with_problems"], 2)
        self.assertEqual(summary["problems"], 3)
        self.assertEqual(summary["cars"], 3)
        self.assertEqual(summary["archive_members"], 9)
        self.assertEqual(summary["counts"]["unresolved_meshes"], 3)
        self.assertEqual(summary["counts"]["external_meshes"], 3)
        self.assertEqual(summary["counts"]["material_warnings"], 1)
        self.assertEqual(summary["issue_taxonomy"]["missing_mesh_member"], 2)
        self.assertEqual(summary["source_compare"],
                         {"compared": 2, "errors": 1, "differences": 0})

    def test_discover_ignores_root_shared_gen_and_keeps_nested_models(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Vehicles"
            root.mkdir()
            (root / "Shared.gen").write_text("x")
            car = root / "Team" / "Car"
            car.mkdir(parents=True)
            (car / "Car.veh").write_text("x")
            (car / "Car.hdv").write_text("x")
            self.assertEqual([it["key"] for it in batch.discover(root)],
                             ["Team/Car"])

    def test_config_archive_overlay_and_f1c_auto_batch(self):
        import config_archive as archive
        import shutil
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            family = Path(td) / "Vehicles"
            car = family / "Team" / "Car"
            car.mkdir(parents=True)
            (family / "Shared.gen").write_text("shared")
            (car / "Car.veh").write_text("veh")
            (car / "Car.hdv").write_text("hdv")
            overlay = archive.build_model_overlay(family, "Team/Car")
            self.assertEqual(overlay["Car.veh"], b"veh")
            self.assertEqual(overlay["Shared.gen"], b"shared")
            self.assertEqual(overlay["Car.hdv"], b"hdv")
        from corpus_paths import CORPUS_ROOT
        root = CORPUS_ROOT / "F1C" / "SeasonData" / "Vehicles"
        rar = CORPUS_ROOT / "F1C" / "main.dmp"
        if not rar.is_file() or not shutil.which("unar"):
            self.skipTest("F1C RAR archive or unar not present")
        self.assertTrue(archive.is_rar_archive(rar))
        found = archive.find_config_archive(root)
        self.assertIsNotNone(found)
        self.assertEqual(found.name, "main.dmp")
        self.assertEqual(
            archive.relative_prefix_for_root(found, root),
            "SeasonData/Vehicles")
        dry = batch.run_batch(root, dry_run=True, only=("Arrows/1999_A20",))
        self.assertEqual(dry["items"], 1)
        self.assertEqual(dry["config_archive"]["rel_prefix"],
                         "SeasonData/Vehicles")
        self.assertEqual(dry["plan"][0]["key"], "Arrows/1999_A20")
        captured = {}

        def fake_convert(src, dst, **kwargs):
            captured.update(kwargs)
            dst.mkdir(parents=True, exist_ok=True)
            return {"meshes": 1, "failed_meshes": [], "archive_members": 1,
                    "car_stubs": 1, "veh_converted": 1, "textures": 0,
                    "converted_formats": {}, "unresolved_cas_refs": [],
                    "unresolved_mas_refs": [], "unresolved_hdc_refs": [],
                    "unresolved_veh_refs": [], "failed_configs": [],
                    "physics": {"warnings": []}, "source_overlays": {}}

        def fake_validate(dst):
            return {"ok": True, "errors": [], "warnings": []}

        def fake_audit(dst, source=None, sample_gmt=5):
            return {"cars": 1, "cas_files": 1, "local_archives": 1,
                    "archive_members": 1, "gmt_sampled": 1,
                    "gmt_parse_errors": [], "material_warnings": 0,
                    "missing_car_keys": [], "missing_car_refs": [],
                    "missing_mas": [], "stale_mas": [], "invalid_mas": [],
                    "external_mas": [], "unresolved_meshes": [],
                    "external_meshes": [],
                    "physics": {"parse_errors": [],
                                "validation_warnings": []},
                    "source_compare": None}

        with patch.object(batch, "convert_car", fake_convert), \
                patch.object(batch, "validate_output", fake_validate), \
                patch.object(batch, "audit_vehicle_package", fake_audit):
            summary = batch.run_batch(
                root, only=("Arrows/1999_A20",), limit=1,
                sample_gmt=1, auto_config_archive=True)
        self.assertEqual(summary["converted"], 1)
        self.assertEqual(summary["config_archive"]["files"], 360)
        overlays = captured.get("source_overlays") or {}
        self.assertIn("1999_arrows14.veh", overlays)
        self.assertIn("Generic_F1.gen", overlays)
        self.assertIn("1999_Bridgestone.tbc", overlays)

    def test_formula_truck_family_registered_and_discovers_models(self):
        self.assertIn("formula_truck", batch.FAMILIES)
        self.assertEqual(batch.FAMILIES["formula_truck"],
                         ("FormulaTruck2013", "Gamedata/Vehicles"))
        from corpus_paths import CORPUS_ROOT
        if not CORPUS_ROOT.is_dir():
            self.skipTest("local corpora not present")
        root = batch.family_root("formula_truck")
        self.assertTrue(root.is_dir())
        keys = [it["key"] for it in batch.discover(root)]
        self.assertEqual(keys, ["FTruck2013", "PaceCar/F_Truck_SC"])

    def test_family_roots_resolve_existing_directories(self):
        from corpus_paths import CORPUS_ROOT
        if not CORPUS_ROOT.is_dir():
            self.skipTest("local corpora not present")
        for family in sorted(batch.FAMILIES):
            root = batch.family_root(family)
            self.assertTrue(root.exists(),
                            f"{family}: missing root {root}")
            self.assertTrue(root.is_dir(), f"{family}: not a dir {root}")
        # Legacy F1/2003 roots use season subdirectories, not GameData/Vehicles.
        self.assertGreater(len(batch.discover(batch.family_root("f12001"))), 0)
        self.assertGreater(len(batch.discover(batch.family_root("f12002"))), 0)
        self.assertGreater(len(batch.discover(batch.family_root("nt2003"))), 0)
        self.assertTrue((CORPUS_ROOT / "F12000" / "SEASON00" / "VEHICLES").is_dir()
                        or batch.family_root("f12000").is_dir())

    def test_cli_dry_run_and_bad_family(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Vehicles"
            d = root / "Alpha"
            d.mkdir(parents=True)
            (d / "Alpha.hdv").write_text("x")
            (d / "Alpha.veh").write_text("x")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = batch.main([str(root), "--dry-run"])
            self.assertEqual(code, 0)
            out = json.loads(buf.getvalue())
            self.assertTrue(out["dry_run"])
            self.assertEqual(out["items"], 1)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            with self.assertRaises(SystemExit):
                batch.main(["--family", "not-a-family"])


if __name__ == "__main__":
    unittest.main()
