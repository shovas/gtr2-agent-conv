"""RaceRoom track packaging (normal tier).

Builds a bounded GTR2-style loose-file track tree from a real RaceRoom
location and verifies the decrypted TRK, the SimBin AIW and the converted
GMTs. Skips when the corpus is absent.
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from corpus_paths import CORPUS_ROOT  # noqa: E402
import gmt_format  # noqa: E402
import raceroom_track_to_gtr2  # noqa: E402
import simbin_text_tool as stt  # noqa: E402

RR = CORPUS_ROOT / "RaceRoomTheGame" / "GameData" / "Locations" / "Hockenheim"


class RaceRoomTrackPackageTest(unittest.TestCase):
    def test_bounded_package_has_trk_aiw_and_gmts(self):
        layout = RR / "HockenheimGP"
        if not (layout / "HockenheimGP.trk").is_file():
            self.skipTest("RaceRoom Hockenheim corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR", "/tmp")) as td:
            target = Path(td) / "out"
            report = raceroom_track_to_gtr2.build(RR, layout, target, limit=5)
            self.assertEqual(report["gmt_failed"], 0)
            self.assertGreater(report["gmt_converted"], 0)
            trk = next(target.rglob("*.trk"))
            text = trk.read_text(errors="replace")
            self.assertIn("SEARCHPATH=", text.upper())
            aiw = next(target.rglob("*.AIW"))
            self.assertGreater(
                len(stt.parse_aiw(aiw.read_text(errors="replace")).waypoints), 100)
            gmts = list(target.rglob("*.gmt")) + list(target.rglob("*.GMT"))
            self.assertTrue(gmts, "no converted GMTs written")
            for g in gmts:
                gmt_format.parse_gmt(g.name, data=g.read_bytes())


if __name__ == "__main__":
    unittest.main()
