"""Quick-tier tests for offline GTR2 GameData package assembly."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import install_tree as installer  # noqa: E402


class InstallTreeTest(unittest.TestCase):
    def _packages(self, td: Path):
        car = td / "src" / "Car"
        (car / "Teams").mkdir(parents=True)
        (car / "Teams" / "Car.car").write_text("x")
        (car / "Car.cas").write_text("y")
        track = td / "src" / "Track"
        track.mkdir(parents=True)
        (track / "Track.trk").write_text("z")
        return car, track

    def _fake_car(self, src, **kwargs):
        return {"cars": 1, "cas_files": 1, "local_archives": 1,
                "missing_car_keys": [], "missing_car_refs": [],
                "missing_mas": [], "stale_mas": [], "invalid_mas": [],
                "unresolved_meshes": [], "gmt_parse_errors": [],
                "physics": {"parse_errors": []}, "source_compare": None}

    def _fake_track(self, src, **kwargs):
        return {"trks": 1, "aiw_files": 0, "gdb_files": 0, "missing_mas": [],
                "aiw_problems": [], "gdb_problems": [],
                "gmt_parse_errors": []}

    def test_dry_run_install_and_conflict(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            car, track = self._packages(base)
            target = base / "GameData"
            manifest = base / "install.json"
            with patch.object(installer, "audit_vehicle_package",
                              side_effect=self._fake_car), \
                    patch.object(installer, "audit_track_package",
                                 side_effect=self._fake_track):
                plan = installer.assemble_install(
                    target, cars=[car], tracks=[track], dry_run=True,
                    manifest_path=manifest)
                self.assertEqual(plan["status"], "planned")
                self.assertFalse(target.exists())
                result = installer.assemble_install(
                    target, cars=[car], tracks=[track],
                    manifest_path=manifest)
                self.assertEqual(result["status"], "installed")
                self.assertEqual(result["installed"], 2)
                self.assertTrue((target / "Teams" / "Car" / "Car.cas").is_file())
                self.assertTrue((target / "Locations" / "Track" / "Track.trk").is_file())
                self.assertTrue(manifest.is_file())
                conflict = installer.assemble_install(
                    target, cars=[car], tracks=[])
                self.assertEqual(conflict["status"], "failed")
                self.assertTrue(conflict["conflicts"])

    def test_talent_install_and_car_metadata(self):
        from tests.test_vehicle_metadata_report import CAR, RCD
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            car, track = self._packages(base)
            (car / "Teams" / "Car.car").write_text(CAR, encoding="latin-1")
            talent = base / "GameData" / "Talent" / "GT"
            talent.mkdir(parents=True)
            (talent / "Driver.rcd").write_text(RCD, encoding="latin-1")
            target = base / "GameData/target"
            manifest = base / "install.json"
            with patch.object(installer, "audit_vehicle_package",
                              side_effect=self._fake_car), \
                    patch.object(installer, "audit_track_package",
                                 side_effect=self._fake_track):
                planned = installer.assemble_install(
                    target, cars=[car], tracks=[track],
                    talent=[base / "GameData" / "Talent"], dry_run=True)
                self.assertEqual(planned["status"], "planned")
                car_entry = next(p for p in planned["plan"]
                                 if p["kind"] == "car")
                self.assertIn("TestClass", car_entry["metadata"]["class_names"])
                talent_entry = next(p for p in planned["plan"]
                                    if p["kind"] == "talent")
                self.assertEqual(talent_entry["audit"]["valid"], 1)
                result = installer.assemble_install(
                    target, cars=[car], tracks=[track],
                    talent=[base / "GameData" / "Talent"],
                    manifest_path=manifest)
                self.assertEqual(result["status"], "installed")
                installed_talent = next(p for p in result["plan"]
                                        if p["kind"] == "talent")
                self.assertEqual(installed_talent["copied"], 1)
                self.assertTrue(
                    (target / "Talent" / "GT" / "Driver.rcd").is_file())
                self.assertTrue(manifest.is_file())

    def test_audit_failure_blocks_copy(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            car, _ = self._packages(base)
            target = base / "GameData"
            bad = {"cars": 1, "cas_files": 1, "local_archives": 1,
                   "missing_car_keys": [], "missing_car_refs": ["missing"],
                   "missing_mas": [], "stale_mas": [], "invalid_mas": [],
                   "unresolved_meshes": [], "gmt_parse_errors": [],
                   "physics": {"parse_errors": []}, "source_compare": None}
            with patch.object(installer, "audit_vehicle_package",
                              return_value=bad):
                result = installer.assemble_install(target, cars=[car])
            self.assertEqual(result["status"], "failed")
            self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
