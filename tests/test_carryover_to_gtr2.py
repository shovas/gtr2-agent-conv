"""Byte-preserving carryover into GTR2 archives (normal tier).

Uses the read-only BMW M3 Challenge corpus as the source and the stock GTR2
tree as the optional same-name reference; skips when corpora are absent.
"""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from corpus_paths import CORPUS_ROOT  # noqa: E402
import mas_tool  # noqa: E402
import carryover_to_gtr2  # noqa: E402

BMW = CORPUS_ROOT / "BMWM3Challenge"
GTR2 = CORPUS_ROOT / "GTR2Steam"


class CarryoverTest(unittest.TestCase):
    def test_bmw_archive_carried_and_validated(self):
        source = BMW / "GameData" / "Teams" / "TrackVehicles" / "Safetycar" / "SAFETYCAR.bmw"
        if not source.is_file():
            self.skipTest("BMW M3 Challenge corpus not present")
        with tempfile.TemporaryDirectory(
                dir=__import__("os").environ.get("TMPDIR") or "/tmp") as td:
            target = Path(td) / "SAFETYCAR.gtr"
            report = carryover_to_gtr2.carryover(source, target)
            self.assertGreater(report["carried"], 0)
            self.assertEqual(report["mismatches"], [])
            self.assertEqual(report["validated"], report["carried"])
            _mtype, entries = mas_tool.read_archive(target)
            self.assertEqual(len(entries), report["carried"])
            self.assertTrue(all(e.data for e in entries))

    def test_reference_classifies_same_name_members(self):
        source = BMW / "GameData" / "Locations" / "shared" / "teammaps.bmw"
        reference = GTR2 / "GameData" / "Locations" / "shared"
        if not source.is_file() or not reference.is_dir():
            self.skipTest("BMW/GTR2 corpora not present")
        with tempfile.TemporaryDirectory(
                dir=__import__("os").environ.get("TMPDIR") or "/tmp") as td:
            report = carryover_to_gtr2.carryover(
                source, Path(td) / "teammaps.gtr", reference=reference)
            self.assertEqual(report["mismatches"], [])
            matched = report["same_name_identical"] + report["same_name_different"]
            self.assertGreater(matched, 0)
            self.assertLessEqual(matched, report["carried"])
            table = report["reference_table"]
            self.assertEqual(len(table), matched)
            for name, info in table.items():
                self.assertIn(info["result"], ("identical", "different"), name)
                self.assertGreater(info["source_size"], 0, name)
                self.assertGreater(info["reference_size"], 0, name)

    def test_non_archive_suffix_file_is_not_counted_invalid(self):
        """A .sp setup text file is classified not_archive, not invalid."""
        source = BMW / "GameData" / "Teams" / "TrackVehicles" / "Safetycar" / "SAFETYCAR.bmw"
        if not source.is_file():
            self.skipTest("BMW M3 Challenge corpus not present")
        with tempfile.TemporaryDirectory(
                dir=__import__("os").environ.get("TMPDIR") or "/tmp") as td:
            tree = Path(td) / "Teams"
            tree.mkdir()
            (tree / "fake.sp").write_bytes(b"//[[gMb1.000f (c)2007]]\n[SETUP]\n")
            (tree / "real.bmw").write_bytes(source.read_bytes())
            report = carryover_to_gtr2.carryover(tree, Path(td) / "out.gtr")
            self.assertEqual(report["not_archive"], 1)
            self.assertEqual(report["invalid"], 0)
            self.assertEqual(report["archives"], 1)


if __name__ == "__main__":
    unittest.main()
