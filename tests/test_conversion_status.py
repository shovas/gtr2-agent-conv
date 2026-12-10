"""Status dashboard whole-game manifest aggregation (quick tier)."""
import json
import sys
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import conversion_status as status  # noqa: E402


class WholeGameSummaryTest(unittest.TestCase):
    def _check(self, filename, entry):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR", "/tmp")) as td:
            (Path(td) / filename).write_text(
                json.dumps({"track:A": entry}))
            result = status.whole_game_summary(td)
            self.assertEqual((result["items"], result["tracks"], result["valid"]),
                             (1, 1, True))
            return result

    def test_race07_manifest(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR", "/tmp")) as td:
            (Path(td) / "manifest.json").write_text(json.dumps({
                "track:A": {"ok": True, "version": "abcdef0123456789",
                            "coverage": {"meshes": 3, "unresolved": 1,
                                         "split_artifact_refs_ignored": 4}}}))
            (Path(td) / "conversion-report.json").write_text(json.dumps({
                "summary": {"run_delta": {"items_with_new_problems": 1,
                                          "new_items": 0,
                                          "new_unresolved_refs": 2}}}))
            result = status.whole_game_summary(td)
            self.assertEqual(result["coverage"],
                             {"meshes": 3, "split_artifact_refs_ignored": 4,
                              "unresolved": 1})
            self.assertEqual(result["split_artifact_refs_ignored"], 4)
            self.assertEqual(result["run_delta"]["new_unresolved_refs"], 2)

    def test_rf1_manifest_uses_report_counters(self):
        result = self._check("rf1-manifest.json", {
            "ok": True, "version": "abcdef0123456789",
            "report": {"archives": 2, "scn": 1, "adapted": 4}})
        self.assertEqual(result["coverage"],
                         {"archives": 2, "scn": 1, "adapted": 4})

    def test_gtl_manifest_uses_report_counters(self):
        result = self._check("gtl-manifest.json", {
            "ok": True, "version": "abcdef0123456789",
            "report": {"trk": 2, "config": 3}})
        self.assertEqual(result["coverage"], {"trk": 2, "config": 3})

    def test_runtime_banner_pinned_to_single_constant(self):
        import conversion_status as cs
        self.assertTrue(hasattr(cs, "RUNTIME_BANNER"))
        self.assertIn("BMW 320si 2008", cs.RUNTIME_BANNER)
        self.assertIn("Curitiba", cs.RUNTIME_BANNER)
        self.assertIn("Brno", cs.RUNTIME_BANNER)
        self.assertEqual(cs.runtime_banner(), cs.RUNTIME_BANNER)

    def test_missing_manifest_reports_error(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR", "/tmp")) as td:
            self.assertIn("no whole-game manifest",
                          status.whole_game_summary(td)["error"])


if __name__ == "__main__":
    unittest.main()
