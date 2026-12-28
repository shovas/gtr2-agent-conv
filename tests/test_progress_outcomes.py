import copy
import tempfile
import unittest
from pathlib import Path

import progress_outcomes


INVENTORY_HASH = "a" * 64
REPORT_HASH = "b" * 64


def _row(record_id, *, outcome="complete", applicability="applicable", **changes):
    row = {
        "record_id": record_id,
        "root_id": "SportsCarGtUsa",
        "category": "geometry_mesh",
        "outcome": outcome,
        "applicability": applicability,
        "gate": "offline_structural_validation",
        "source_report": "conversion-reports/tracks/atln.json",
        "source_report_sha256": REPORT_HASH,
        "inventory_sha256": INVENTORY_HASH,
        "report_timestamp": "2026-12-27T20:00:00-05:00",
        "contract_version": 1,
        "target_outputs": ["GameData/Locations/ATLN/ATLN.gtr"] if outcome == "complete" else [],
    }
    row.update(changes)
    return row


class ProgressOutcomesTest(unittest.TestCase):
    def setUp(self):
        self.census = [
            {"record_id": "root|member|Mas/atln.mas|0", "root_id": "SportsCarGtUsa",
             "primary_category": "geometry_mesh"},
            {"record_id": "root|member|Mas/atln.mas|1", "root_id": "SportsCarGtUsa",
             "primary_category": "geometry_mesh"},
            {"record_id": "root|member|Mas/atln.mas|2", "root_id": "SportsCarGtUsa",
             "primary_category": "geometry_mesh"},
        ]
        self.outcomes = [
            _row(self.census[0]["record_id"]),
            _row(self.census[1]["record_id"], outcome="partial"),
            _row(self.census[2]["record_id"], outcome="not_assessed", applicability="unknown"),
        ]

    def validate(self, census=None, outcomes=None, outputs=None):
        return progress_outcomes.validate_exact_join(
            self.census if census is None else census,
            self.outcomes if outcomes is None else outcomes,
            expected_root_id="SportsCarGtUsa",
            expected_category="geometry_mesh",
            expected_gate="offline_structural_validation",
            inventory_sha256=INVENTORY_HASH,
            source_report_hashes={"conversion-reports/tracks/atln.json": REPORT_HASH},
            available_target_outputs=(["GameData/Locations/ATLN/ATLN.gtr"]
                                      if outputs is None else outputs),
            validated_target_outputs=(["GameData/Locations/ATLN/ATLN.gtr"]
                                      if outputs is None else outputs),
        )

    def test_exact_join_recomputes_conserved_coverage_and_completion(self):
        summary = self.validate()
        self.assertEqual(summary, {
            "records": 3,
            "assessed_records": 2,
            "assessment_coverage_percent": 66.67,
            "outcome_counts": {"blocked": 0, "complete": 1, "not_assessed": 1,
                               "partial": 1, "source_invalid": 0, "source_missing": 0,
                               "unsupported": 0},
            "applicable_assessed_records": 2,
            "complete_applicable_records": 1,
            "completion_percent": 50.0,
        })

    def test_versioned_scope_snapshot_recomputes_from_rows(self):
        snapshot = {
            "schema_version": 1,
            "root_id": "SportsCarGtUsa",
            "category": "geometry_mesh",
            "gate": "offline_structural_validation",
            "inventory_sha256": INVENTORY_HASH,
            "source_reports": {"conversion-reports/tracks/atln.json": {
                "path": "conversion-reports/tracks/atln.json", "sha256": REPORT_HASH}},
            "outcomes": self.outcomes,
            "available_target_outputs": ["GameData/Locations/ATLN/ATLN.gtr"],
            "validated_target_outputs": ["GameData/Locations/ATLN/ATLN.gtr"],
        }
        result = progress_outcomes.validate_snapshot(
            snapshot, self.census, expected_inventory_sha256=INVENTORY_HASH)
        self.assertEqual(result["records"], 3)
        self.assertEqual(result["completion_percent"], 50.0)

    def test_snapshot_write_and_load_round_trip(self):
        snapshot = {
            "schema_version": 1, "root_id": "SportsCarGtUsa",
            "category": "geometry_mesh", "gate": "offline_structural_validation",
            "inventory_sha256": INVENTORY_HASH,
            "source_reports": {"conversion-reports/tracks/atln.json": {
                "path": "conversion-reports/tracks/atln.json", "sha256": REPORT_HASH}},
            "outcomes": self.outcomes,
            "available_target_outputs": ["GameData/Locations/ATLN/ATLN.gtr"],
            "validated_target_outputs": ["GameData/Locations/ATLN/ATLN.gtr"],
        }
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "outcomes.json"
            written = progress_outcomes.write_snapshot(
                path, snapshot, self.census, expected_inventory_sha256=INVENTORY_HASH)
            loaded, summary = progress_outcomes.load_snapshot(
                path, self.census, expected_inventory_sha256=INVENTORY_HASH)
        self.assertEqual(loaded, snapshot)
        self.assertEqual(written, summary)
        self.assertEqual(summary["records"], 3)

    def test_gzip_snapshot_write_and_load_round_trip(self):
        snapshot = {
            "schema_version": 1, "root_id": "SportsCarGtUsa",
            "category": "geometry_mesh", "gate": "offline_structural_validation",
            "inventory_sha256": INVENTORY_HASH,
            "source_reports": {"conversion-reports/tracks/atln.json": {
                "path": "conversion-reports/tracks/atln.json", "sha256": REPORT_HASH}},
            "outcomes": self.outcomes,
            "available_target_outputs": ["GameData/Locations/ATLN/ATLN.gtr"],
            "validated_target_outputs": ["GameData/Locations/ATLN/ATLN.gtr"],
        }
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "outcomes.json.gz"
            written = progress_outcomes.write_snapshot(
                path, snapshot, self.census, expected_inventory_sha256=INVENTORY_HASH)
            loaded, summary = progress_outcomes.load_snapshot(
                path, self.census, expected_inventory_sha256=INVENTORY_HASH)
        self.assertEqual(loaded, snapshot)
        self.assertEqual(written, summary)
        self.assertEqual(summary["records"], 3)

    def test_duplicate_outcome_is_rejected(self):
        rows = self.outcomes + [copy.deepcopy(self.outcomes[0])]
        with self.assertRaisesRegex(progress_outcomes.OutcomeValidationError, "duplicate outcome"):
            self.validate(outcomes=rows)

    def test_unknown_outcome_identity_is_rejected(self):
        rows = self.outcomes[:2] + [_row("unknown|member|x.mas|8", outcome="partial")]
        with self.assertRaisesRegex(progress_outcomes.OutcomeValidationError, "unknown outcome"):
            self.validate(outcomes=rows)

    def test_root_and_category_mismatches_are_rejected(self):
        for field, value, message in (("root_id", "OtherRoot", "root mismatch"),
                                      ("category", "texture_material", "category mismatch")):
            with self.subTest(field=field):
                rows = copy.deepcopy(self.outcomes)
                rows[0][field] = value
                with self.assertRaisesRegex(progress_outcomes.OutcomeValidationError, message):
                    self.validate(outcomes=rows)

    def test_census_scope_mismatch_is_rejected(self):
        rows = copy.deepcopy(self.census)
        rows[0]["root_id"] = "OtherRoot"
        with self.assertRaisesRegex(progress_outcomes.OutcomeValidationError, "census root mismatch"):
            self.validate(census=rows)

    def test_missing_census_outcome_is_rejected(self):
        with self.assertRaisesRegex(progress_outcomes.OutcomeValidationError, "missing outcomes"):
            self.validate(outcomes=self.outcomes[:2])

    def test_complete_outcome_requires_output_manifest_evidence(self):
        with self.assertRaisesRegex(progress_outcomes.OutcomeValidationError, "target outputs absent"):
            self.validate(outputs=[])

    def test_existing_output_without_gate_validation_is_rejected(self):
        with self.assertRaisesRegex(progress_outcomes.OutcomeValidationError, "gate evidence missing"):
            progress_outcomes.validate_exact_join(
                self.census, self.outcomes,
                expected_root_id="SportsCarGtUsa", expected_category="geometry_mesh",
                expected_gate="offline_structural_validation", inventory_sha256=INVENTORY_HASH,
                source_report_hashes={"conversion-reports/tracks/atln.json": REPORT_HASH},
                available_target_outputs=["GameData/Locations/ATLN/ATLN.gtr"],
                validated_target_outputs=[],
            )

    def test_stale_inventory_hash_is_rejected(self):
        rows = copy.deepcopy(self.outcomes)
        rows[0]["inventory_sha256"] = "c" * 64
        with self.assertRaisesRegex(progress_outcomes.OutcomeValidationError, "stale inventory hash"):
            self.validate(outcomes=rows)

    def test_stale_source_report_hash_is_rejected(self):
        rows = copy.deepcopy(self.outcomes)
        rows[0]["source_report_sha256"] = "c" * 64
        with self.assertRaisesRegex(progress_outcomes.OutcomeValidationError, "stale or unknown source report"):
            self.validate(outcomes=rows)

    def test_mixed_contract_versions_are_rejected(self):
        rows = copy.deepcopy(self.outcomes)
        rows[1]["contract_version"] = 2
        with self.assertRaisesRegex(progress_outcomes.OutcomeValidationError, "mixed contract_version"):
            self.validate(outcomes=rows)


if __name__ == "__main__":
    unittest.main()
