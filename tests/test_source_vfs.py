"""Quick-tier tests for the explicit source/VFS resolver."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from source_vfs import SourceVFS, find_embedded_exe  # noqa: E402


class SourceVFSTest(unittest.TestCase):
    def test_find_embedded_exe_discovers_formula_truck_uppercase_gamedata(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            vehicle = root / "Gamedata" / "Vehicles" / "Car"
            vehicle.mkdir(parents=True)
            exe = root / "FTruck.exe"
            exe.write_bytes(b"prefixAXS.GS.0suffix")
            self.assertEqual(find_embedded_exe(vehicle).resolve(), exe.resolve())
            # A non-container EXE with the same name is rejected.
            exe.write_bytes(b"not a container")
            self.assertIsNone(find_embedded_exe(vehicle))

    def test_overlay_precedence_and_collision_reporting(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Car"
            root.mkdir()
            (root / "Car.hdv").write_bytes(b"loose-data")
            (root / "Shared.mas").write_bytes(b"shared")
            vfs = SourceVFS.from_source(
                root, overlays={"car.HDV": b"overlay-data",
                                "Extra.gen": b"overlay-extra"},
                auto_embedded=False)
            self.assertEqual(vfs.get("CAR.HDV").read(), b"loose-data")
            self.assertEqual(vfs.get("extra.gen").read(), b"overlay-extra")
            self.assertTrue(any("loose wins" in c for c in vfs.collisions))
            self.assertIn("car.HDV", vfs.overlay_overridden)
            summary = vfs.provenance_summary()
            self.assertTrue(summary["collisions"])
            self.assertIn("Extra.gen", summary["overlay_added"])
            pref = SourceVFS.from_source(
                root, overlays={"car.HDV": b"overlay-data"},
                auto_embedded=False, prefer_overlay=True)
            self.assertEqual(pref.get("car.hdv").read(), b"overlay-data")
            self.assertTrue(any("overlay wins" in c for c in pref.collisions))

    def test_lookup_relative_root_and_ambiguous_basename(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Car"
            (root / "Sub").mkdir(parents=True)
            (root / "A").mkdir()
            (root / "B").mkdir()
            (root / "Sub" / "Base.inccar").write_bytes(b"base")
            (root / "A" / "Shared.ini").write_bytes(b"a")
            (root / "B" / "Shared.ini").write_bytes(b"b")
            vfs = SourceVFS.from_source(
                root, overlays={"Overlay/Extra.ini": b"overlay"},
                auto_embedded=False)
            # Relative Windows path, case-insensitive.
            entry, info = vfs.lookup(
                r"sub\BASE.INCCAR", from_rel="Sub/Child.car")
            self.assertEqual(entry.read(), b"base")
            self.assertEqual(info["status"], "relative")
            # Root-relative exact path.
            entry, info = vfs.lookup("overlay/extra.ini")
            self.assertEqual(entry.read(), b"overlay")
            self.assertEqual(info["status"], "exact")
            # Ambiguous basename reports candidates and deterministic tie-break.
            entry, info = vfs.lookup("shared.ini", from_rel="Other/Car.car")
            self.assertEqual(entry.read(), b"a")
            self.assertEqual(info["status"], "ambiguous")
            self.assertEqual(info["candidate_count"], 2)
            self.assertEqual(info["chosen"], "A/Shared.ini")
            missing, info = vfs.lookup("nope.ini")
            self.assertIsNone(missing)
            self.assertEqual(info["status"], "missing")

    def test_loose_case_collision_tracked(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Car"
            root.mkdir()
            (root / "A.txt").write_bytes(b"one")
            (root / "a.txt").write_bytes(b"two")
            vfs = SourceVFS.from_source(root, auto_embedded=False)
            self.assertEqual(len(vfs.files()), 1)
            self.assertTrue(any("case collision" in c
                                for c in vfs.collisions), vfs.collisions)


if __name__ == "__main__":
    unittest.main()
