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
                data = json.loads(report.read_text())
                self.assertEqual(data["summary"]["items"], 1)
                self.assertEqual(data["results"][0]["status"], "converted")
                second = batch.run_batch(
                    root, report_path=report, manifest_path=manifest,
                    sample_gmt=1)
                self.assertEqual(second["items"], 2)
                self.assertEqual(second["skipped"], 1)
                self.assertEqual(second["converted"], 1)
                self.assertEqual(second["coverage"]["veh_converted"], 2)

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
