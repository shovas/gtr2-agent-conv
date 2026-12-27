import json
import tempfile
import unittest
from pathlib import Path

import progress_report
import progress_sync


def sample_measurements():
    return {
        "schema_version": 1, "snapshot_date": "2026-12-26", "catalog_game_count": 35,
        "games": {
            "scgt": {"categories": {
                "tracks": {"source_layouts": 0, "failed_mesh_members": 0},
                "geometry": {"inventory_status": "sampled_archives", "archive_containers_scanned": 1, "archive_containers_total": 3, "archive_members_sampled": 10, "media_gap_extension_classified_loose_plus_sampled_members": 8},
            }},
            "f12001": {"categories": {"cars": {"batch_descriptors_seen": 22, "converted_descriptors": 22}}},
        },
    }


class ProgressReportTest(unittest.TestCase):
    def test_catalog_excludes_target_and_has_explicit_open_scope(self):
        catalog = progress_report.load_catalog()
        self.assertTrue(catalog["scope_open"])
        self.assertEqual(len(catalog["products"]), 35)
        self.assertNotIn(catalog["target"]["id"], {p["id"] for p in catalog["products"]})
        self.assertEqual(sum(p["product_type"] == "expansion" for p in catalog["products"]), 4)

    def test_current_inputs_load(self):
        catalog = progress_report.load_catalog()
        measurements = progress_report.load_measurements()
        ledger = progress_report.load_ledger()
        self.assertEqual(catalog["scope_open"], True)
        self.assertEqual(measurements["catalog_game_count"], len(catalog["products"]))
        self.assertEqual(len(ledger["runtime_cells"]), 25)

    def test_unknown_categories_do_not_get_invented_as_zero(self):
        catalog = {"products": [{"id": "a"}]}
        measurements = {"games": {}}
        summary = progress_report.category_summary(catalog, measurements, "session_metadata")
        self.assertEqual(summary["products_unknown"], 1)
        self.assertEqual(summary["fields"], {})

    def test_report_explains_separate_units_and_open_ended_scope(self):
        text = progress_report.render_text(
            progress_report.load_catalog(), sample_measurements(), progress_report.load_ledger()
        )
        self.assertIn("GTR2 excluded; scope open-ended", text)
        self.assertIn("There is no combined completion percentage", text)
        self.assertIn("Mesh-member totals are conversion workload/results", text)
        self.assertIn("F1 2001 Arrows", text)
        self.assertIn("PASS share within these mixed sample cells", text)

    def test_game_and_category_filters(self):
        text = progress_report.render_text(
            progress_report.load_catalog(), sample_measurements(), progress_report.load_ledger(),
            game_filter="f12001", category_filter="cars",
        )
        self.assertIn("F1 2001 [f12001]", text)
        self.assertNotIn("F1 2000 [f12000]", text)
        self.assertNotIn("Tracks and locations:", text)
        self.assertIn("Batch descriptor conversion: 22/22 (100.00%)", text)

    def test_sampled_archive_boundary_is_explicit(self):
        text = progress_report.render_text(
            progress_report.load_catalog(), sample_measurements(), progress_report.load_ledger(),
            game_filter="scgt", category_filter="geometry",
        )
        self.assertIn("Archive-member evidence is sampled for 1 products", text)
        self.assertIn("archives 1/3, 10 members sampled", text)

    def test_markdown_output_has_real_section_and_game_headings(self):
        text = progress_report.render_markdown(
            progress_report.load_catalog(), sample_measurements(), progress_report.load_ledger()
        )
        self.assertIn("## Category coverage", text)
        self.assertIn("### F1 2001 [f12001]", text)

    def test_bad_catalog_duplicate_and_target_are_rejected(self):
        row = {"id": "x", "product_type": "standalone", "corpus_state": "absent"}
        base = {"schema_version": 1, "category_definitions": [], "products": [row], "target": {"id": "gtr2"}}
        progress_report.validate_catalog(base)
        with self.assertRaises(progress_report.ProgressError):
            progress_report.validate_catalog({**base, "products": [row, row]})
        with self.assertRaises(progress_report.ProgressError):
            progress_report.validate_catalog({**base, "target": {"id": "x"}})

    def test_batch_adapter_keeps_source_and_converted_descriptor_counts_separate(self):
        row = progress_sync._batch_counts({"summary": {"coverage": {"cars": 8, "veh_converted": 7, "failed_meshes": 2, "unresolved_cas_refs": 1}}})
        self.assertEqual(row["batch_descriptors_seen"], 8)
        self.assertEqual(row["converted_descriptors"], 7)
        self.assertEqual(row["failed_meshes"], 2)
        self.assertEqual(row["unresolved_car_refs"], 1)


if __name__ == "__main__":
    unittest.main()
