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
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            (Path(td) / filename).write_text(
                json.dumps({"track:A": entry}))
            result = status.whole_game_summary(td)
            self.assertEqual((result["items"], result["tracks"], result["valid"]),
                             (1, 1, True))
            return result

    def test_race07_manifest(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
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

    def test_dashboard_reflects_current_workstreams(self):
        """Dashboard includes new families and no longer claims FootController open."""
        import conversion_status as cs
        tools = {f["tool"] for f in cs.FAMILIES}
        self.assertIn("raceroom_to_gtr2.py", tools)
        families = {(f["family"], f["format"]) for f in cs.FAMILIES}
        self.assertIn(("rFactor 1", "vehicle batch conversion"), families)
        self.assertIn("Top Race 2009", {f for f, _ in families})
        self.assertIn("Superleague F2009", {f for f, _ in families})
        self.assertIn("TC 2000", {f for f, _ in families})
        self.assertTrue(all("track packages" in fmt for fam, fmt in families
                            if fam in {"Top Race 2009", "Superleague F2009",
                                       "TC 2000"}))
        # FootController is resolved, never listed as an open blocker claim.
        all_text = cs.RUNTIME_BANNER + " ".join(
            b["detail"] for b in cs.BLOCKERS)
        self.assertNotIn("FootController session-start race", all_text)
        self.assertIn("FootController", all_text)

    def test_dashboard_has_no_stale_mts_or_progress_claims(self):
        """Guard against re-introducing superseded MTS/progress claims."""
        import conversion_status as cs
        all_gaps = " ".join(f.get("gap", "") for f in cs.FAMILIES)
        all_cov = " ".join(f.get("coverage", "") for f in cs.FAMILIES)
        self.assertNotIn("complete artifact set re-run in progress", all_gaps)
        self.assertNotIn("pre-naming-fix", all_cov)
        self.assertNotIn("vehicle-side packaging", all_gaps)
        blockers = " ".join(f"{b['issue']} {b['detail']}" for b in cs.BLOCKERS)
        self.assertNotIn("CUBE MTS 4.20", blockers)
        mts = [f for f in cs.FAMILIES
               if "CUBE MTS" in f.get("format", "")]
        self.assertTrue(mts)
        self.assertIn("90,419/90,419", mts[0]["coverage"])
        self.assertIn("F12001", mts[0]["source"])
        self.assertTrue(any("F1 2000/2001/2002" == f["family"]
                            for f in cs.FAMILIES))

    def test_dashboard_updated_for_vehicle_packaging_and_f1_counts(self):
        """Guard 2026-12-15 truth-pass updates against stale claims."""
        import conversion_status as cs
        races = [f for f in cs.FAMILIES
                 if f["family"] == "Race 07"
                 and f["format"] == "whole-game driver"]
        self.assertTrue(races)
        self.assertNotIn("44 unresolved texture refs", races[0]["gap"])
        self.assertIn("107 distinct unresolved texture names", races[0]["gap"])
        self.assertIn("150 instances", races[0]["gap"])
        f1 = next(f for f in cs.FAMILIES
                  if f["format"] == "track packages")
        self.assertNotIn("predate shared-archive resolver", f1["gap"])
        self.assertNotIn("MTS material mapping pending", f1["gap"])
        self.assertNotIn("malformed .mts", f1["gap"])
        self.assertNotIn("package regeneration pending", f1["gap"])
        self.assertIn("track packages regenerated 2026-12-16", f1["gap"])
        self.assertIn("13,897", f1["coverage"])
        self.assertIn("19,381", f1["coverage"])
        nascar = next(f for f in cs.FAMILIES
                      if f["family"] == "NASCAR family")
        self.assertIn("120,939", nascar["coverage"])
        self.assertIn("14,095", nascar["coverage"])
        vehicle = next(f for f in cs.FAMILIES
                       if f["format"] == "vehicle packaging + audit")
        self.assertNotIn("missing .eng or .hdc", vehicle["gap"])
        self.assertNotIn("multi-archive validate_output note", vehicle["gap"])
        self.assertIn("vehicle_batch", vehicle["tool"])
        self.assertIn("1,307/1,310", vehicle["coverage"])
        self.assertNotIn("GenString tokens pending", vehicle["gap"])
        rf1 = next(f for f in cs.FAMILIES
                   if f["family"] == "rFactor 1"
                   and f["format"] == "vehicle batch conversion")
        self.assertNotIn("missing .eng/.hdc", rf1["gap"])
        self.assertNotIn("12-dir rerun pending", rf1["coverage"])
        self.assertNotIn("GenString/numeric visual tokens", rf1["gap"])
        self.assertIn("13/13", rf1["coverage"])
        self.assertIn("272", rf1["coverage"])
        blockers = " ".join(
            f"{b['issue']} {b['state']} {b['detail']}" for b in cs.BLOCKERS)
        self.assertIn("AMS embedded EXE vehicle configs", blockers)
        self.assertIn("resolved", blockers.lower())
        self.assertIn("1,307/1,310", blockers)
        race = next(f for f in cs.FAMILIES if f["family"] == "RaceRoom")
        self.assertNotIn("38/102/16 car stubs", race["coverage"])
        self.assertIn("track packages", race["coverage"])
        gsc = next(f for f in cs.FAMILIES if f["family"] == "GSC family")
        self.assertIn("GSC 13/13", gsc["coverage"])
        self.assertNotIn("representative vehicle packaging verified", gsc["gap"])

    def test_missing_manifest_reports_error(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            self.assertIn("no whole-game manifest",
                          status.whole_game_summary(td)["error"])


if __name__ == "__main__":
    unittest.main()
