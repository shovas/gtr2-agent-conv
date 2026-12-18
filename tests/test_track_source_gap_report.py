"""Quick-tier tests for loose track layout config availability audit."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import track_source_gap_report as report  # noqa: E402
import mas_tool  # noqa: E402


class TrackSourceGapReportTest(unittest.TestCase):
    def test_classifies_direct_fallback_incomplete_and_archive_only(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Tracks"
            # Direct complete layout
            direct = root / "LocA" / "LayoutA"
            direct.mkdir(parents=True)
            for name in ("LayoutA.AIW", "LayoutA.gdb", "LayoutA.SCN",
                         "LayoutA.cam"):
                (direct / name).write_text("x")
            # Parent AIW/CAM shared fallback
            locb = root / "LocB"
            layoutb = locb / "LayoutB"
            layoutb.mkdir(parents=True)
            (locb / "Shared.AIW").write_text("x")
            (locb / "Shared.cam").write_text("x")
            (layoutb / "LayoutB.gdb").write_text("x")
            (layoutb / "LayoutB.SCN").write_text("x")
            # Incomplete layout (no AIW)
            locc = root / "LocC" / "LayoutC"
            locc.mkdir(parents=True)
            (locc / "LayoutC.gdb").write_text("x")
            (locc / "LayoutC.SCN").write_text("x")
            # Archive-only location
            locd = root / "LocD"
            locd.mkdir(parents=True)
            (locd / "Track.mas").write_bytes(b"MAS")
            res = report.scan_root(root)
            self.assertEqual(res["layout_dirs"], 3)
            self.assertEqual(res["convertible_direct"], 1)
            self.assertEqual(res["convertible_via_parent_fallback"], 1)
            self.assertEqual(res["incomplete_no_aiw"], 1)
            self.assertEqual(res["missing_counts"], {"aiw": 1})
            self.assertEqual(res["optional_missing_counts"], {"cam": 1})
            self.assertEqual(res["no_loose_config_dirs"], 1)
            self.assertEqual(res["archives"], 1)
            self.assertTrue(res["incomplete_samples"])

    def test_archive_only_config_probe_and_no_configs(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Tracks"
            loc = root / "SceneOnly"
            loc.mkdir(parents=True)
            entries = [
                mas_tool.Entry(name="TRACK1.SCN", offset=0, size=4, zsize=0,
                               data=b"SCN!"),
                mas_tool.Entry(name="TRACK.AIW", offset=0, size=4, zsize=0,
                               data=b"AIW!"),
                mas_tool.Entry(name="body.mts", offset=0, size=4, zsize=0,
                               data=b"MTS!"),
            ]
            mas_tool.write_archive(loc / "Scene.mas", entries, mas_type=2)
            res = report.scan_root(root)
            self.assertEqual(res["layout_dirs"], 0)
            self.assertEqual(res["archive_config_counts"],
                             {".aiw": 1, ".scn": 1})
            self.assertEqual(res["archive_config_sources"][0]["archive"],
                             "SceneOnly/Scene.mas")
            # Archive without config members reports zero archive configs.
            loc2 = root / "MeshOnly"
            loc2.mkdir()
            mas_tool.write_archive(
                loc2 / "Mesh.mas", [mas_tool.Entry(
                    name="body.mts", offset=0, size=4, zsize=0,
                    data=b"MTS!")], mas_type=2)
            res2 = report.scan_root(loc2)
            self.assertEqual(res2["archive_config_counts"], {})
            self.assertEqual(res2["archive_member_total"], 1)
            self.assertEqual(res2["archive_member_extensions"], {".mts": 1})
            self.assertIn("f1c", report.TRACK_ROOTS)
            self.assertEqual(report.TRACK_ROOTS["f1c"],
                             ("F1C", "SeasonData/Circuits"))
            self.assertIn("formula_truck", report.TRACK_ROOTS)
            self.assertEqual(report.TRACK_ROOTS["formula_truck"],
                             ("FormulaTruck2013", "Gamedata/Locations"))


if __name__ == "__main__":
    unittest.main()
