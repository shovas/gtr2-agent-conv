"""Quick-tier tests for bounded HAT/track metadata decision reporting (N13/N16)."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import track_metadata_decision_report as report  # noqa: E402


def _fake_decompress(path):
    name = Path(path).name.lower()
    payloads = {
        "3alpha.hat": b"good-alpha",
        "4alpha.hat": b"good-alpha",
        "2007_alpha.hat": b"good-alpha",
        "beta.hat": b"good-beta",
        "gamma.hat": b"bad",
        "orphan.hat": b"good-orphan",
    }
    payload = payloads.get(name)
    if payload is None:
        return None
    variant = "gMb1.000f" if name.startswith(("3", "4")) else "ver008"
    return payload, {"variant": variant, "compressed_size": len(payload),
                     "decompressed_size": len(payload) * 2}


def _fake_signature(payload):
    if payload in (b"good-alpha", b"good-beta", b"good-orphan"):
        return b"sig-" + payload[-5:]
    return None


class TrackMetadataDecisionReportTest(unittest.TestCase):
    def test_scan_hat_decisions_classifies_transfer_regen_and_omission(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            stock = base / "HAT_Dedicated"
            stock.mkdir()
            (stock / "3Alpha.hat").write_bytes(b"x")
            (stock / "4Alpha.hat").write_bytes(b"x")
            src = base / "title" / "Locations"
            for rel in ("Alpha/Alpha.aiw", "Beta/Beta.aiw", "Gamma/Gamma.aiw",
                        "Delta/Delta.aiw"):
                p = src / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("x")
            (src / "Alpha/2007_Alpha.hat").write_bytes(b"x")
            (src / "Beta/Beta.hat").write_bytes(b"x")
            (src / "Gamma/Gamma.hat").write_bytes(b"x")
            (src / "HAT_Dedicated").mkdir()
            (src / "HAT_Dedicated/orphan.hat").write_bytes(b"x")
            cache = base / "title" / "UserData" / "LOG" / "HAT"
            cache.mkdir(parents=True)
            (cache / "cached.hat").write_bytes(b"x")

            with mock.patch.object(report.media_tool, "hat_decompress",
                                   side_effect=_fake_decompress), \
                 mock.patch.object(report.media_tool, "validate_hat",
                                   side_effect=lambda p: ["bad"] if p == b"bad" else []), \
                 mock.patch.object(report.media_tool, "hat_layout_signature",
                                   side_effect=_fake_signature), \
                 mock.patch.object(report.media_tool, "hat_declared_counts",
                                   return_value=(1, 1, 1)), \
                 mock.patch.object(report.media_tool, "hat_grid_params",
                                   return_value=(0.0, 1.0, 0.0, 1.0)), \
                 mock.patch.object(report.hat_safety, "leaf_triangle_metrics",
                                   return_value={"leaves": 5, "records": 4,
                                                 "degenerate_leaves": 0,
                                                 "needle_leaves": 1,
                                                 "needle_fraction": 0.2}), \
                 mock.patch.object(report.media_tool, "hat_height_match",
                                   return_value={"matched": 9, "total": 10,
                                                 "match_rate": 0.9,
                                                 "mean_abs_height_diff": 0.001,
                                                 "shuffled_control": 1.5,
                                                 "enrichment": 1500.0}), \
                 mock.patch.object(report.delta_mod, "hat_candidates",
                                   side_effect=lambda name: (
                                       ["3Beta.hat"] if name == "Beta" else [])):
                res = report.scan_hat_decisions(
                    {"title": src}, stock_hats_dir=stock, max_height_pairs=4)

            title = res["titles"]["title"]
            self.assertEqual(title["source_hat_files"], 4)
            self.assertEqual(title["layouts_with_source_hat"], 4)
            self.assertEqual(title["source_side_omission_layouts"], 1)
            self.assertEqual(title["source_side_omission_samples"], ["Delta"])
            self.assertEqual(title["userdata_log_hats"], 1)
            self.assertEqual(title["hat_variants"], {"ver008": 4})
            self.assertEqual(title["template_transfer_layouts"], 1)
            self.assertEqual(title["regeneration_layouts"], 3)
            by_layout = {d["layout"]: d for d in title["decisions"]}
            alpha = by_layout["Alpha"]
            self.assertEqual(alpha["classification"], "template_transfer")
            self.assertEqual(alpha["matched_stock_gtr2_hats"],
                             ["3Alpha.hat", "4Alpha.hat"])
            self.assertEqual(alpha["representative_height_match"]["stock_hat"],
                             "3Alpha.hat")
            self.assertEqual(
                alpha["source_hats"][0]["safety"]["needle_leaves"], 1)
            beta = by_layout["Beta"]
            self.assertEqual(beta["classification"], "regeneration")
            self.assertEqual(beta["matched_stock_gtr2_hats"], [])
            self.assertEqual(beta["stock_name_candidates_unproved"],
                             ["3Beta.hat"])
            gamma = by_layout["Gamma"]
            self.assertEqual(gamma["classification"], "regeneration")
            self.assertEqual(gamma["source_hats"][0]["problems"], ["bad"])
            orphan = by_layout["HAT_Dedicated"]
            self.assertEqual(orphan["layout_kind"],
                             "hat_directory_without_config")
            self.assertEqual(res["summary"]["source_hat_files"], 4)
            self.assertEqual(res["summary"]["valid_source_hats"], 3)
            self.assertEqual(res["summary"]["matched_hats"], 1)
            self.assertEqual(res["summary"]["height_matches_computed"], 1)
            self.assertEqual(res["summary"]["template_transfer_layouts"], 1)
            self.assertEqual(res["summary"]["regeneration_layouts"], 3)
            self.assertEqual(res["summary"]["source_side_omission_layouts"], 1)

    def test_scan_height_budget_zero_skips_height_match(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            stock = base / "stock"; stock.mkdir()
            (stock / "3Alpha.hat").write_bytes(b"x")
            src = base / "src" / "Alpha"; src.mkdir(parents=True)
            (src / "Alpha.aiw").write_text("x")
            (src / "2007_Alpha.hat").write_bytes(b"x")
            with mock.patch.object(report.media_tool, "hat_decompress",
                                   side_effect=_fake_decompress), \
                 mock.patch.object(report.media_tool, "validate_hat",
                                   return_value=[]), \
                 mock.patch.object(report.media_tool, "hat_layout_signature",
                                   side_effect=_fake_signature), \
                 mock.patch.object(report.media_tool, "hat_declared_counts",
                                   return_value=(1, 1, 1)), \
                 mock.patch.object(report.media_tool, "hat_grid_params",
                                   return_value=(0.0, 1.0, 0.0, 1.0)), \
                 mock.patch.object(report.hat_safety, "leaf_triangle_metrics",
                                   return_value={"leaves": 1, "records": 1}), \
                 mock.patch.object(report.delta_mod, "hat_candidates",
                                   return_value=[]):
                res = report.scan_hat_decisions(
                    {"t": base / "src"}, stock_hats_dir=stock,
                    max_height_pairs=0)
            dec = res["titles"]["t"]["decisions"][0]
            self.assertEqual(dec["classification"], "template_transfer")
            self.assertIsNone(dec["representative_height_match"])
            self.assertEqual(res["summary"]["height_matches_computed"], 0)

    def test_summarize_delta_reports_handles_delta_and_harness_shapes(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            clean_case = {
                "family": "gsc", "name": "Velopark", "status": "clean",
                "aiw": {"design_dropped_rfactor_only": ["wp_normal"],
                        "missing_vs_stock_same_layout": []},
                "gdb": {"missing_vs_stock_same_layout": []},
                "trk": {"missing_vs_stock_same_layout": [],
                        "scn_schema_dropped_keys": []},
                "hat": {"source_hat_files": [], "converted_has_hat": False,
                        "stock_hat_candidates": []},
                "unexplained_drops": {"aiw": [], "gdb": [], "trk": []},
            }
            review_case = {
                "family": "race07", "name": "Monza",
                "aiw": {"design_dropped_rfactor_only": []},
                "gdb": {"missing_vs_stock_same_layout": ["unlockgold"]},
                "trk": {"missing_vs_stock_same_layout": []},
                "hat": {"source_hat_files": ["2006_Monza.hat"],
                        "converted_has_hat": False,
                        "stock_hat_candidates": ["3Monza.hat"]},
                "unexplained_drops": {"aiw": [],
                                      "gdb": ["length"],
                                      "trk": []},
            }
            delta_path = base / "delta.json"
            delta_path.write_text(json.dumps({"cases": [clean_case, review_case]}))
            harness_single = base / "harness_single.json"
            harness_single.write_text(json.dumps({
                "family": "f1", "name": "Austria",
                "metadata_delta": {
                    "family": "f1", "name": "Austria", "status": "clean",
                    "aiw": {"design_dropped_rfactor_only": ["wp_vect"]},
                    "gdb": {}, "trk": {"scn_schema_dropped_keys": []},
                    "hat": {"source_hat_files": [], "converted_has_hat": False},
                    "unexplained_drops": {"aiw": [], "gdb": [], "trk": []},
                },
            }))
            aggregate = base / "aggregate.json"
            aggregate.write_text(json.dumps({
                "cases": [{"family": "f1", "name": "Austria",
                           "report": "harness_single.json"}],
                "structured": {"should": "be ignored"},
            }))
            summary = report.summarize_delta_reports(
                [delta_path, harness_single, aggregate, base / "missing.json"])
            self.assertIn({"path": str(base / "missing.json"),
                           "exists": False}, summary["sources"])
            self.assertEqual(summary["summary"]["cases"], 3)
            self.assertEqual(summary["summary"]["clean"], 2)
            self.assertEqual(summary["summary"]["review"], 1)
            self.assertEqual(summary["summary"]["explained_aiw_rfactor_drops"], 2)
            by_name = {(c["family"], c["name"]): c
                       for c in summary["cases"]}
            monza = by_name[("race07", "Monza")]
            self.assertEqual(monza["unexplained_drops"]["gdb"], 1)
            self.assertEqual(monza["source_side_missing_vs_stock"]["gdb"], 1)
            self.assertTrue(monza["source_side_optional_weather_pit_delta"])
            self.assertEqual(monza["hat"]["source_hat_files"],
                             ["2006_Monza.hat"])
            self.assertEqual(
                monza["hat"]["stock_name_candidates_unproved"],
                ["3Monza.hat"])
            self.assertEqual(by_name[("gsc", "Velopark")]["status"], "clean")


if __name__ == "__main__":
    unittest.main()
