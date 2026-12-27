import unittest

import progress_report


class ProgressReportTest(unittest.TestCase):
    def test_ledger_snapshot_is_valid_and_has_expected_scoped_summary(self):
        data = progress_report.load_ledger(progress_report.DEFAULT_LEDGER)
        report = progress_report.summarize(data)
        self.assertEqual(report["scoped_units_done"], 35)
        self.assertEqual(report["scoped_units_total"], 35)
        self.assertEqual(report["scoped_units_percent"], 100.0)
        self.assertEqual(report["runtime_result_counts"]["PASS"], 16)
        self.assertEqual(report["runtime_pass_share_percent"], 64.0)

    def test_unknown_denominators_do_not_contribute_to_percentage(self):
        data = {
            "schema_version": 1,
            "updated_at": "2026-12-26",
            "items": [{"id": "unknown", "title": "Unknown scope", "status": "in_progress", "scope": None, "evidence": []}],
            "runtime_cells": [],
        }
        progress_report.validate_ledger(data)
        self.assertIsNone(progress_report.summarize(data)["scoped_units_percent"])

    def test_different_scope_units_are_not_combined(self):
        data = {
            "schema_version": 1,
            "updated_at": "2026-12-26",
            "items": [
                {"id": "a", "title": "A", "status": "done", "scope": {"done": 1, "total": 2, "unit": "cars"}, "evidence": []},
                {"id": "b", "title": "B", "status": "todo", "scope": {"done": 1, "total": 4, "unit": "tracks"}, "evidence": []},
            ],
            "runtime_cells": [],
        }
        report = progress_report.summarize(data)
        self.assertIsNone(report["scoped_units_percent"])
        self.assertEqual(report["scoped_groups"]["cars"]["percent"], 50.0)
        self.assertEqual(report["scoped_groups"]["tracks"]["percent"], 25.0)

    def test_invalid_scope_and_runtime_pass_without_evidence_are_rejected(self):
        base = {"schema_version": 1, "updated_at": "2026-12-26", "items": [], "runtime_cells": []}
        bad_scope = {**base, "items": [{"id": "x", "title": "x", "status": "todo", "scope": {"done": 2, "total": 1}, "evidence": []}]}
        with self.assertRaises(progress_report.LedgerError):
            progress_report.validate_ledger(bad_scope)
        bad_runtime = {**base, "runtime_cells": [{"id": "r", "simulator": "x", "kind": "car", "result": "PASS", "evidence": []}]}
        with self.assertRaises(progress_report.LedgerError):
            progress_report.validate_ledger(bad_runtime)

    def test_markdown_calls_out_sample_boundary(self):
        data = progress_report.load_ledger(progress_report.DEFAULT_LEDGER)
        rendered = progress_report.render_markdown(data)
        self.assertIn("sampled evidence", rendered)
        self.assertIn("no overall project completion percentage", rendered)


if __name__ == "__main__":
    unittest.main()
