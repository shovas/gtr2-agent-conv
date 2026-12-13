"""Automobilista track package assembly (normal tier).

Builds a bounded GTR2-style track directory from a real AMS location and
verifies the synthesized TRK, the SimBin AIW and the converted archives.
Skips when the corpus is absent.
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from corpus_paths import CORPUS_ROOT  # noqa: E402
import gsc_track_to_gtr2  # noqa: E402
import mas_tool  # noqa: E402
import simbin_text_tool as stt  # noqa: E402

AMS = CORPUS_ROOT / "Automobilista" / "GameData" / "Locations" / "Ibarra"


class AmsTrackPackageTest(unittest.TestCase):
    def test_bounded_package_has_trk_aiw_and_archives(self):
        if not (AMS / "Ibarra" / "Ibarra.AIW").is_file():
            self.skipTest("Automobilista Ibarra corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR", "/tmp")) as td:
            target = Path(td) / "out"
            report = gsc_track_to_gtr2.build(
                AMS, AMS / "Ibarra", target, limit=3)
            self.assertEqual(report["trk"], "Ibarra.trk")
            trk = (target / "Ibarra.trk").read_text(encoding="latin-1")
            self.assertIn("SearchPath=GameData\\Locations\\Ibarra", trk)
            self.assertIn("MASFile=", trk)
            aiw = stt.parse_aiw((target / "Ibarra.AIW").read_text(errors="replace"))
            self.assertGreater(len(aiw.waypoints), 100)
            archives = sorted(target.glob("*.gtr"))
            self.assertTrue(archives, "no .gtr archive written")
            for archive in archives:
                mtype, entries = mas_tool.read_archive(archive)
                self.assertEqual(mtype, 0, archive)
                self.assertGreater(len(entries), 0, archive)
            converted = sum(m["converted"] for m in report["mas"].values())
            self.assertGreater(converted, 0)
            self.assertEqual(sum(m["failed"] for m in report["mas"].values()), 0)

    def test_tc2000_uses_its_own_scn(self):
        """TC 2000 layouts ship an SCN, which must drive the TRK instead of synthesis."""
        loc = CORPUS_ROOT / "TC2000" / "GameData" / "Locations" / "Viedma"
        if not (loc / "Viedma" / "Viedma.SCN").is_file():
            self.skipTest("TC 2000 Viedma corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR", "/tmp")) as td:
            target = Path(td) / "out"
            report = gsc_track_to_gtr2.build(loc, loc / "Viedma", target, limit=2)
            self.assertEqual(report["scn_source"], "Viedma.SCN")
            trk = (target / "Viedma.trk").read_text(encoding="latin-1")
            self.assertIn("MASFile=Viedma.gtr", trk)
            self.assertIn("SearchPath=GameData\\Locations\\Viedma", trk)


if __name__ == "__main__":
    unittest.main()
