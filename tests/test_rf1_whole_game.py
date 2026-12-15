"""Whole-game rFactor -> GTR2 driver (normal tier)."""
import contextlib
import io
import json
import sys
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import rf1_whole_game as driver  # noqa: E402


class Rf1WholeGameTest(unittest.TestCase):
    def test_run_deltas_highlight_new_problems(self):
        prior = {"track:Alpha": {"status": "converted",
                                "report": {"unresolved_refs": ["old.dds"]},
                                "validation": {"errors": []}}}
        results = [
            {"key": "track:Alpha", "status": "converted",
             "report": {"unresolved_refs": ["old.dds", "new.dds"],
                        "failed_meshes": ["bad.gmt"]},
             "validation": {"errors": []}},
            {"key": "track:Alpha", "status": "skipped"},
            {"key": "track:Beta", "status": "invalid", "report": {},
             "validation": {"errors": ["bad GMT"]}},
            {"key": "track:Gamma", "status": "converted", "report": {},
             "validation": {"errors": []}},
        ]
        deltas = driver._run_deltas(prior, results)
        self.assertEqual(deltas["track:Alpha"]["unresolved_refs"], ["new.dds"])
        self.assertEqual(deltas["track:Alpha"]["failed_meshes"], ["bad.gmt"])
        self.assertEqual(deltas["track:Beta"]["validation_errors"], ["bad GMT"])
        self.assertEqual(deltas["track:Beta"]["status"], "invalid")
        self.assertTrue(deltas["track:Beta"]["new_item"])
        self.assertEqual(deltas["track:Gamma"], {"new_item": True})
        self.assertNotIn("track:Alpha", [k for k, d in deltas.items()
                                        if d.get("new_item")])

    def test_discovery_and_stamp(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Locations"
            first = root / "One" / "Variant"
            first.mkdir(parents=True)
            (first / "a.SCN").write_bytes(b"x")
            (root / "Empty").mkdir(parents=True)
            found = driver.discover(root)
            self.assertEqual([p.name for p in found], ["One"])
            stamp_a = driver._source_stamp(first)
            (first / "b.txt").write_bytes(b"y")
            self.assertNotEqual(driver._source_stamp(first), stamp_a)

    def test_discovery_accepts_trk_locations(self):
        """GTR2-era locations declare .trk directly (GTL, BMW M3 Challenge)."""
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Locations"
            trk_dir = root / "Nuerburgring"
            trk_dir.mkdir(parents=True)
            (trk_dir / "GPNuerburgring.trk").write_bytes(b"x")
            scn_dir = root / "Joesville"
            scn_dir.mkdir()
            (scn_dir / "Joesville.SCN").write_bytes(b"y")
            self.assertEqual({p.name for p in driver.discover(root)},
                             {"Nuerburgring", "Joesville"})

    def test_shared_archives_include_bmw_archives(self):
        """BMW M3 Challenge stores shared assets as .bmw archives."""
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Locations"
            root.mkdir(parents=True)
            (root / "teammaps.bmw").write_bytes(b"x")
            (root / "commonmaps.mas").write_bytes(b"y")
            trk_dir = root / "Track"
            trk_dir.mkdir()
            (trk_dir / "Track.trk").write_bytes(b"z")
            found = {p.name.lower() for p in driver._shared_archives(root)}
            self.assertEqual(found, {"teammaps.bmw", "commonmaps.mas"})

    def test_shared_archives_include_sibling_folders(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Locations"
            root.mkdir(parents=True)
            (root / "commonmaps.mas").write_bytes(b"x")
            sibling = root / "ReizaCommon"
            sibling.mkdir()
            (sibling / "AdPackStockcar.MAS").write_bytes(b"y")
            track = root / "Track"
            track.mkdir()
            (track / "a.SCN").write_bytes(b"z")
            found = {p.name.lower() for p in driver._shared_archives(root)}
            self.assertEqual(found, {"commonmaps.mas", "adpackstockcar.mas"})

    def test_shared_archives_missing_root_returns_empty(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            missing = Path(td) / "Locations"
            self.assertEqual(driver._shared_archives(missing), ())

    def test_pipeline_fingerprint_is_stable(self):
        first, modules = driver._pipeline_fingerprint()
        self.assertEqual(first, driver._pipeline_fingerprint()[0])
        self.assertIn("rf1_whole_game", modules)
        self.assertIn("text_convert", modules)

    def test_postpass_cross_track_masfiles_reclassifies_resolved(self):
        results = [
            {"key": "track:A", "status": "invalid",
             "validation": {"ok": False, "problem_count": 1,
                            "problems": ["/out/A/A.trk: unresolved MASFile: B.gtr"]}},
            {"key": "track:B", "status": "converted",
             "validation": {"ok": True, "problems": [], "problem_count": 0}},
        ]
        manifest = {
            "track:A": {"stamp": "s", "version": "v", "ok": False,
                        "report": {}, "validation": results[0]["validation"]},
            "track:B": {"stamp": "s", "version": "v", "ok": True,
                        "report": {}, "validation": results[1]["validation"]},
        }
        known = {"b.gtr"}
        invalid, converted = driver._postpass_cross_track_masfiles(
            results, manifest, known, 1, 1)
        self.assertEqual((invalid, converted), (0, 2))
        self.assertEqual(results[0]["status"], "converted")
        self.assertTrue(results[0]["validation"]["ok"])
        self.assertTrue(manifest["track:A"]["ok"])

    def test_postpass_cross_track_masfiles_keeps_unresolved(self):
        results = [{"key": "track:A", "status": "invalid",
                    "validation": {"ok": False, "problem_count": 1,
                                   "problems": ["/out/A/A.trk: unresolved MASFile: missing.gtr"]}}]
        manifest = {"track:A": {"stamp": "s", "version": "v", "ok": False,
                                "report": {}, "validation": results[0]["validation"]}}
        invalid, converted = driver._postpass_cross_track_masfiles(
            results, manifest, set(), 1, 0)
        self.assertEqual((invalid, converted), (1, 0))
        self.assertEqual(results[0]["status"], "invalid")

    def test_real_corpus_two_locations_with_resume(self):
        source = CORPUS_ROOT / "RF1Vanilla" / "GameData"
        if not (Path(source) / "Locations" / "Joesville").is_dir():
            self.skipTest("RF1Vanilla corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            target = Path(td) / "out"
            first = io.StringIO()
            with contextlib.redirect_stdout(first):
                code = driver.main([str(source), str(target), "--only",
                                    "Joesville", "--only", "Barcelona"])
            self.assertEqual(code, 0, first.getvalue())
            summary = json.loads(first.getvalue())
            self.assertEqual((summary["items"], summary["converted"],
                              summary["invalid"], summary["errors"]),
                             (2, 2, 0, 0))
            report = json.loads((target / driver._REPORT).read_text())
            self.assertTrue(all(e["validation"]["ok"] for e in report["results"]))

            second = io.StringIO()
            with contextlib.redirect_stdout(second):
                code = driver.main([str(source), str(target), "--only",
                                    "Joesville", "--only", "Barcelona"])
            self.assertEqual(code, 0)
            resumed = json.loads(second.getvalue())
            self.assertEqual((resumed["converted"], resumed["skipped"]), (0, 2))

    def test_cli_bad_target_returns_clear_error(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, str(ROOT / "rf1_whole_game.py"),
             "/no/such/src", "/no/such/dst"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("rf1_whole_game:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_corrupt_manifest_returns_clear_error(self):
        import subprocess
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "src" / "Locations"
            src.mkdir(parents=True)
            out = Path(td) / "out"
            out.mkdir()
            (out / driver._MANIFEST).write_text("not json", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "rf1_whole_game.py"), str(src.parent), str(out)],
                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("rf1_whole_game:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
