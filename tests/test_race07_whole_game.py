"""Tests for the resumable whole-game conversion driver."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import race07_whole_game as driver  # noqa: E402

GAME_DATA = ROOT.parent / "Race07Complete" / "GameData"


class WholeGameTest(unittest.TestCase):
    def test_discovery_and_dry_run(self):
        if not GAME_DATA.is_dir():
            self.skipTest("Race07 corpus not present")
        items = driver.discover(GAME_DATA, ("track", "car"))
        self.assertGreaterEqual(len(items), 100)
        kinds = {item["kind"] for item in items}
        self.assertEqual(kinds, {"track", "car"})
        with tempfile.TemporaryDirectory(dir="/tmp/opencode") as td:
            summary = driver.convert_game(GAME_DATA, Path(td) / "out",
                                          dry_run=True, limit=3)
            self.assertEqual(summary["items"], 3)
            self.assertEqual(summary["converted"], 0)

    def test_incremental_car_conversion(self):
        if not GAME_DATA.is_dir():
            self.skipTest("Race07 corpus not present")
        with tempfile.TemporaryDirectory(dir="/tmp/opencode") as td:
            out = Path(td) / "out"
            summary = driver.convert_game(GAME_DATA, out, kinds=("car",), limit=1)
            self.assertEqual(summary["converted"], 1)
            self.assertEqual(summary["errors"], 0)
            manifest = json.loads((out / driver._MANIFEST).read_text())
            self.assertIn("car:Amazon", manifest)
            before = summary["duration_s"]
            repeat = driver.convert_game(GAME_DATA, out, kinds=("car",), limit=1)
            self.assertEqual(repeat["skipped"], summary["converted"])
            self.assertEqual(repeat["converted"], 0)
            self.assertLess(repeat["duration_s"], before)
            report = json.loads((out / driver._REPORT).read_text())
            self.assertIn("unresolved_refs", report["summary"])
            self.assertGreater(summary["coverage"]["meshes"], 0)
            self.assertEqual(summary["coverage"]["physics_checked"], 1)
            entry = manifest["car:Amazon"]
            self.assertTrue(entry["version"].startswith(summary["version"]))
            self.assertIn("coverage", entry)

    def test_source_stamp_is_path_sensitive(self):
        with tempfile.TemporaryDirectory(dir="/tmp/opencode") as td:
            first = Path(td) / "a"
            second = Path(td) / "b"
            for folder, name in ((first, "alpha.txt"), (second, "beta.txt")):
                folder.mkdir()
                (folder / name).write_bytes(b"xx")
            # A size/mtime sum collides here; a path-aware digest must not.
            self.assertNotEqual(driver._source_stamp(first),
                                driver._source_stamp(second))
            before = driver._source_stamp(first)
            (first / "alpha.txt").write_bytes(b"yyy")
            self.assertNotEqual(before, driver._source_stamp(first))

    def test_context_version_tracks_code_assets_and_templates(self):
        with tempfile.TemporaryDirectory(dir="/tmp/opencode") as td:
            source = Path(td) / "GameData"
            target = Path(td) / "GTR2Steam" / "GameData"
            (source / "Locations" / "Track").mkdir(parents=True)
            target.mkdir(parents=True)
            (source / "Locations" / "Track" / "a.dds").write_bytes(b"texture")
            (target / "template.car").write_bytes(b"template")
            v1, modules = driver.context_version(source, target)
            self.assertTrue({"race_gmt", "gmt_format", "gtl_to_gtr2",
                             "mas_tool", "corpus_assets"}.issubset(modules))
            (target / "template.car").write_bytes(b"changed template")
            self.assertNotEqual(v1, driver.context_version(source, target)[0])
            (source / "Locations" / "Track" / "a.dds").write_bytes(b"other texture")
            self.assertNotEqual(v1, driver.context_version(source, target)[0])

    def test_coverage_counts_corpus_resolved_meshes(self):
        coverage = driver._coverage(
            {"meshes": 2, "resolved_corpus": [{"ref": "A.GMT"},
                                              {"ref": "TILE.DDS"}]},
            {"gmt_count": 3})
        self.assertEqual(coverage["meshes"], 3)
        self.assertEqual(coverage["resolved_mesh_refs"], 1)
        self.assertEqual(coverage["valid_meshes"], 3)

    def test_coverage_aggregates_manifest_entries(self):
        manifest = {
            "track:A": {"coverage": {"meshes": 10, "materials": 4, "unresolved": 2}},
            "car:B": {"coverage": {"meshes": 20, "materials": 6, "unresolved": 1}},
            "car:C": {"error": "boom"},
        }
        self.assertEqual(driver.coverage_totals(manifest),
                         {"meshes": 30, "materials": 10, "unresolved": 3})


if __name__ == "__main__":
    unittest.main()
