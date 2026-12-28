import json
import gzip
import hashlib
import shutil
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import progress_report
import progress_outcomes
import progress_sync


def sample_measurements():
    return {
        "schema_version": 1, "snapshot_date": "2026-12-26", "catalog_game_count": 35,
        "games": {
            "scgt": {"categories": {
                "tracks": {"source_layouts": 0, "failed_mesh_members": 0},
            }},
            "f12001": {"categories": {"cars": {"batch_descriptors_seen": 22, "converted_descriptors": 22}}},
        },
        "media_gap_samples": {"scgt": {
            "archive_containers_scanned": 1, "archive_containers_total": 3,
            "archive_members_sampled": 10,
            "category_counts": {"geometry_mesh": 8},
            "unit_note": "legacy extension-only sample",
        }},
    }


class ProgressReportTest(unittest.TestCase):
    def test_progress_sync_loads_validated_scope_outcome_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            archive = Path(tmp) / "archive"
            outcomes_dir = project / "progress" / "outcomes"
            reports_dir = outcomes_dir / "source_reports"
            inventory_dir = archive / "conversion-reports" / "inventory"
            for directory in (reports_dir, inventory_dir):
                directory.mkdir(parents=True)
            census_rows = [
                {"record_id": "Root|member|Mas/a.mas|0", "root_id": "Root",
                 "primary_category": "geometry_mesh"},
                {"record_id": "Root|member|Mas/a.mas|1", "root_id": "Root",
                 "primary_category": "texture_image"},
                {"record_id": "Root|loose|Meshes/loose.mts", "root_id": "Root",
                 "primary_category": "geometry_mesh"},
                {"record_id": "LooseRoot|loose|Meshes/only.mts", "root_id": "LooseRoot",
                 "primary_category": "geometry_mesh"},
            ]
            census_path = inventory_dir / "census.jsonl.gz"
            with gzip.open(census_path, "wt", encoding="utf-8") as handle:
                handle.write(json.dumps(census_rows[0]) + "\n")
                handle.write(json.dumps(census_rows[2]) + "\n")
                handle.write(json.dumps(census_rows[3]) + "\n")
            inventory_hash = hashlib.sha256(census_path.read_bytes()).hexdigest()
            (project / "progress" / "file_inventory_classification.json").write_text(
                json.dumps({"output_path": "census.jsonl.gz", "output_sha256": inventory_hash}),
                encoding="utf-8")
            (project / "progress" / "file_inventory_scope.json").write_text(json.dumps({
                "products": [{"id": "scgt", "roots": [{"root_id": "Root"}]},
                             {"id": "loose", "roots": [{"root_id": "LooseRoot"}]},
                             {"id": "other", "roots": [{"root_id": "OtherRoot"}]}]}),
                encoding="utf-8")
            report_path = reports_dir / "run.json"
            report_path.write_text("{}\n", encoding="utf-8")
            report_rel = report_path.relative_to(project).as_posix()
            report_hash = hashlib.sha256(report_path.read_bytes()).hexdigest()
            snapshot = {"schema_version": 1, "snapshot_id": "root-a", "root_id": "Root",
                "category": "geometry_mesh", "gate": "offline_structural_validation",
                "inventory_sha256": inventory_hash,
                "scope": {"kind": "archive_and_loose_set", "archive_relative_paths": ["Mas/a.mas"],
                          "loose_relative_paths": ["Meshes/loose.mts"], "denominator_records": 2},
                "source_reports": {report_rel: {"path": report_rel, "sha256": report_hash}},
                "outcomes": [{"record_id": census_rows[0]["record_id"], "root_id": "Root",
                    "category": "geometry_mesh", "outcome": "complete", "applicability": "applicable",
                    "gate": "offline_structural_validation", "source_report": report_rel,
                    "source_report_sha256": report_hash, "inventory_sha256": inventory_hash,
                    "report_timestamp": "2026-12-27T22:00:00Z", "contract_version": 1,
                    "target_outputs": ["target.gtr::mesh.gmt"]},
                    {"record_id": census_rows[2]["record_id"], "root_id": "Root",
                     "category": "geometry_mesh", "outcome": "complete", "applicability": "applicable",
                     "gate": "offline_structural_validation", "source_report": report_rel,
                     "source_report_sha256": report_hash, "inventory_sha256": inventory_hash,
                     "report_timestamp": "2026-12-27T22:00:00Z", "contract_version": 1,
                     "target_outputs": ["loose.gtr::loose.gmt"]}],
                "available_target_outputs": ["target.gtr::mesh.gmt", "loose.gtr::loose.gmt"],
                "validated_target_outputs": ["target.gtr::mesh.gmt", "loose.gtr::loose.gmt"]}
            progress_outcomes.write_snapshot(outcomes_dir / "root_a.json", snapshot,
                                              [census_rows[0], census_rows[2]],
                                              expected_inventory_sha256=inventory_hash)
            pure_loose = {"schema_version": 1, "snapshot_id": "root-loose", "root_id": "LooseRoot",
                "category": "geometry_mesh", "gate": "offline_structural_validation",
                "inventory_sha256": inventory_hash,
                "scope": {"kind": "loose_set", "loose_relative_paths": ["Meshes/only.mts"],
                          "denominator_records": 1},
                "source_reports": {report_rel: {"path": report_rel, "sha256": report_hash}},
                "outcomes": [{"record_id": census_rows[3]["record_id"], "root_id": "LooseRoot",
                    "category": "geometry_mesh", "outcome": "complete", "applicability": "applicable",
                    "gate": "offline_structural_validation", "source_report": report_rel,
                    "source_report_sha256": report_hash, "inventory_sha256": inventory_hash,
                    "report_timestamp": "2026-12-27T22:00:00Z", "contract_version": 1,
                    "target_outputs": ["only.gtr::only.gmt"]}],
                "available_target_outputs": ["only.gtr::only.gmt"],
                "validated_target_outputs": ["only.gtr::only.gmt"]}
            progress_outcomes.write_snapshot(outcomes_dir / "root_loose.json", pure_loose,
                                              [census_rows[3]], expected_inventory_sha256=inventory_hash)
            with patch.object(progress_sync, "PROJECT", project):
                scopes = progress_sync._load_outcome_scopes(archive)
            self.assertEqual(len(scopes), 2)
            mixed = next(row for row in scopes if row["root_id"] == "Root")
            loose = next(row for row in scopes if row["root_id"] == "LooseRoot")
            self.assertEqual(mixed["summary"]["completion_percent"], 100.0)
            self.assertEqual(mixed["scope"]["archive_relative_paths"], ["Mas/a.mas"])
            self.assertEqual(mixed["summary"]["records"], 2)
            self.assertEqual(mixed["product_ids"], ["scgt"])
            self.assertEqual(loose["scope"]["loose_relative_paths"], ["Meshes/only.mts"])
            measurements = sample_measurements()
            measurements["physical_outcome_scopes"] = scopes
            text = progress_report.render_text(
                progress_report.load_catalog(), measurements,
                progress_report.load_ledger(), category_filter="geometry_mesh")
            self.assertIn("SCOPED PHYSICAL OUTCOME EVIDENCE", text)
            self.assertIn("1 loose files", text)
            self.assertIn("Scope only; excluded from global census totals.", text)
            json_view = progress_report.filtered_measurements(
                measurements, progress_report.load_catalog(), None, "geometry_mesh")
            self.assertEqual(len(json_view["physical_outcome_scopes"]), 2)
            without_scope = progress_report.filtered_measurements(
                measurements, {"products": [{"id": "other", "title": "Other"}],
                               "category_definitions": [{"id": "geometry_mesh"}]},
                "other", "geometry_mesh")
            self.assertEqual(without_scope["physical_outcome_scopes"], [])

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
        category_ids = {row["id"] for row in catalog["category_definitions"]}
        measured_category_ids = {
            category_id for game in measurements["games"].values()
            for category_id in game.get("categories", {})
        }
        self.assertFalse(measured_category_ids - category_ids)
        self.assertEqual(len(measurements["media_gap_samples"]), 24)
        self.assertNotIn(
            "media_gap_extension_classified_loose_plus_sampled_members",
            measurements["games"]["scgt"]["categories"].get("geometry_mesh", {}),
        )

    def test_global_assessment_uses_exact_root_coverage_once(self):
        catalog = {"category_definitions": [{
            "id": "geometry_mesh", "inventory_view": "physical_file_records",
        }]}
        inventory = {
            "primary_category_counts": {"geometry_mesh": 100},
            "source_root_category_counts": {
                "RootA": {"geometry_mesh": 20},
                "RootB": {"geometry_mesh": 30},
            },
        }
        full_scope = {
            "root_id": "RootA", "category": "geometry_mesh", "product_ids": ["a"],
            "scope": {"denominator_records": 20},
            "summary": {"records": 20, "assessed_records": 20, "completion_percent": 100.0},
        }
        nested_scope = {
            "root_id": "RootA", "category": "geometry_mesh", "product_ids": ["b"],
            "scope": {"denominator_records": 5},
            "summary": {"records": 5, "assessed_records": 5, "completion_percent": 100.0},
        }
        result = progress_report.physical_category_progress(
            inventory, catalog, outcome_scopes=[full_scope, nested_scope, dict(full_scope)]
        )["geometry_mesh"]
        self.assertEqual(result["records"], 100)
        self.assertEqual(result["assessed_records"], 20)
        self.assertEqual(result["assessment_percent"], 20.0)
        self.assertEqual(result["exact_scope_roots"], ["RootA"])
        self.assertEqual(result["exact_scope_records"], 20)
        self.assertIsNone(result["verified_complete_records"])
        self.assertIsNone(result["verified_completion_percent"])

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
        self.assertIn("Complete-conversion proxy:", text)
        self.assertIn("Completion bins (product count):", text)
        self.assertIn("CONVERSION PROGRESS BY GAME", text)
        self.assertIn("Mesh-member totals are conversion workload/results", text)
        self.assertIn("F1 2001 Arrows", text)
        self.assertIn("PASS share within these mixed sample cells", text)

    def test_conversion_proxy_uses_two_major_categories_and_shared_products(self):
        catalog = progress_report.load_catalog()
        maturity = progress_report.load_maturity(catalog=catalog)
        summary = progress_report.project_progress_summary(catalog, maturity)
        self.assertEqual(summary["total_products"], 35)
        self.assertEqual(summary["games"]["race07"]["percent"], 100)
        self.assertEqual(summary["games"]["gtr_evolution"], summary["games"]["race07"])
        self.assertEqual(summary["games"]["volvo"]["percent"], 87.5)
        self.assertEqual(summary["games"]["arca"]["percent"], 0)
        self.assertEqual(sum(group["count"] for group in summary["bins"].values()), 35)
        self.assertEqual(summary["complete_percent"], round(100 * summary["complete_products"] / 35, 2))
        maturity["products"]["volvo"]["tracks"]["level"] = 5
        self.assertEqual(progress_report.game_conversion_scores(catalog, maturity)["volvo"]["categories"]["tracks"], 100)

    def test_game_and_category_filters(self):
        text = progress_report.render_text(
            progress_report.load_catalog(), sample_measurements(), progress_report.load_ledger(),
            game_filter="f12001", category_filter="cars",
        )
        self.assertIn("F1 2001 [f12001]", text)
        self.assertNotIn("F1 2000 [f12000]", text)
        self.assertNotIn("Tracks and locations:", text)
        self.assertIn("Batch descriptor conversion: 22/22 (100.00%)", text)

    def test_json_measurement_details_apply_game_and_category_filters(self):
        catalog = progress_report.load_catalog()
        measurements = sample_measurements()
        measurements["games"]["f12001"]["categories"]["cars"]["inventory_status"] = "partial"
        measurements["games"]["f12001"]["categories"]["tracks"] = {"source_layouts": 5}
        measurements["file_inventory_snapshot"] = {"rows": 123, "status": "partial"}
        filtered = progress_report.filtered_measurements(measurements, catalog, "f12001", "cars")
        self.assertEqual(set(filtered["games"]), {"f12001"})
        self.assertEqual(set(filtered["games"]["f12001"]["categories"]), {"cars"})
        self.assertEqual(filtered["games"]["f12001"]["categories"]["cars"]["inventory_status"], "partial")
        self.assertIn("file_inventory_snapshot", filtered)

    def test_physical_inventory_categories_have_reconciled_census_view(self):
        catalog = progress_report.load_catalog()
        self.assertIn("geometry_mesh", {row["id"] for row in catalog["category_definitions"]})
        measurements = sample_measurements()
        measurements["file_inventory_snapshot"] = {
            "status": "classified_with_unresolved", "rows": 100,
            "non_file_directory_entries": 2,
            "primary_category_counts": {"geometry_mesh": 70, "other_unclassified": 28},
        }
        text = progress_report.render_text(
            catalog, measurements, progress_report.load_ledger(), category_filter="geometry_mesh"
        )
        self.assertIn("PHYSICAL FILE CENSUS", text)
        self.assertIn("| Category | Records | Assessed | Assessment % | Verified completion % |", text)
        self.assertIn("| geometry_mesh | 70 | 0 | 0.00% | Not measured |", text)
        self.assertIn("100 census records", text)
        self.assertIn("unassessed records are not counted as conversion failures", text)
        self.assertIn("shared roots", text)
        self.assertIn("Inventory debt: 28 physical records remain other/unclassified", text)
        markdown = progress_report.render_markdown(
            catalog, measurements, progress_report.load_ledger(), category_filter="geometry_mesh"
        )
        self.assertIn("## Physical file census", markdown)
        self.assertIn("| geometry_mesh | 70 | 0 | 0.00% | Not measured |", markdown)
        json_view = progress_report.filtered_measurements(measurements, catalog, None, "geometry_mesh")
        self.assertEqual(json_view["file_inventory_snapshot"]["primary_category_counts"]["geometry_mesh"], 70)
        self.assertEqual(json_view["category_progress"]["geometry_mesh"], {
            "records": 70,
            "assessed_records": 0,
            "assessment_percent": 0.0,
            "exact_scope_roots": [],
            "exact_scope_records": 0,
            "verified_complete_records": None,
            "verified_completion_percent": None,
            "conversion_status": "not_measured",
        })
        measurements["games"]["f12001"]["categories"]["geometry_mesh"] = {
            "inventory_file_records": 70,
            "inventory_applicability": "applicable",
            "inventory_status": "partial_nested_opaque",
            "inventory_unit": "loose file or archive member",
            "source_roots": ["f12001", "shared_base"],
            "shared_source_roots": ["shared_base"],
            "conversion_assessment_status": "not_assessed",
            "conversion_status_counts": {"not_assessed": 70},
            "conversion_status_unit": "physical file or readable archive-member record",
        }
        detail = progress_report.render_text(
            catalog, measurements, progress_report.load_ledger(),
            game_filter="f12001", category_filter="geometry_mesh",
        )
        self.assertIn("Inventory status: partial_nested_opaque", detail)
        self.assertIn("Inventory unit: loose file or archive member", detail)
        self.assertIn("source roots f12001, shared_base", detail)
        self.assertIn("shared roots reused: shared_base", detail)
        self.assertIn("Inventory applicability: applicable; source records were observed.", detail)
        self.assertIn("Conversion assessment: not_assessed 70", detail)

    def test_progress_sync_preserves_physical_inventory_and_shared_root_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            progress = project / "progress"
            progress.mkdir()
            (progress / "file_inventory_classification.json").write_text(json.dumps({
                "status": "classified_with_unresolved", "rows": 11,
                "primary_category_counts": {"geometry_mesh": 8, "other_unclassified": 3},
                "source_root_category_counts": {"Shared": {"geometry_mesh": 8}},
                "output_sha256": "abc", "rules_sha256": "def",
            }), encoding="utf-8")
            (progress / "file_inventory_scope.json").write_text(json.dumps({
                "source_roots": [{"root_id": "Shared", "shared_product_root": True}],
                "products": [{"id": "one", "roots": [{"root_id": "Shared"}]}],
            }), encoding="utf-8")
            (progress / "file_inventory_summary.json").write_text(json.dumps({
                "root_results": [{"root_id": "Shared", "scan_status": "partial"}],
            }), encoding="utf-8")
            catalog = {"category_definitions": [
                {"id": "geometry_mesh", "inventory_view": "physical_file_records"},
                {"id": "texture_material", "inventory_view": "physical_file_records"},
            ]}
            games = {"one": {"categories": {}}}
            with patch.object(progress_sync, "PROJECT", project):
                snapshot = progress_sync._attach_file_inventory(games, catalog)
            self.assertEqual(snapshot["rows"], 11)
            self.assertEqual(games["one"]["categories"]["geometry_mesh"]["inventory_file_records"], 8)
            self.assertEqual(games["one"]["categories"]["geometry_mesh"]["inventory_status"], "partial_nested_opaque")
            self.assertEqual(games["one"]["categories"]["geometry_mesh"]["shared_source_roots"], ["Shared"])
            self.assertEqual(
                games["one"]["categories"]["geometry_mesh"]["conversion_status_counts"],
                {"not_assessed": 8},
            )
            self.assertEqual(games["one"]["categories"]["geometry_mesh"]["inventory_applicability"], "applicable")
            self.assertEqual(games["one"]["categories"]["texture_material"]["inventory_file_records"], 0)
            self.assertEqual(games["one"]["categories"]["texture_material"]["inventory_applicability"], "unknown")
            self.assertEqual(games["one"]["categories"]["texture_material"]["inventory_status"],
                             "partial_nested_opaque")
            (project / "progress" / "file_inventory_summary.json").write_text(json.dumps({
                "root_results": [{"root_id": "Shared", "scan_status": "complete",
                                  "loose_files": 8}],
            }), encoding="utf-8")
            games = {"one": {"categories": {}}}
            with patch.object(progress_sync, "PROJECT", project):
                progress_sync._attach_file_inventory(games, catalog)
            self.assertEqual(games["one"]["categories"]["texture_material"]["inventory_file_records"], 0)
            self.assertEqual(games["one"]["categories"]["texture_material"]["inventory_applicability"], "unknown")
            self.assertEqual(games["one"]["categories"]["texture_material"]["inventory_status"], "complete")
            (project / "progress" / "file_inventory_summary.json").write_text(json.dumps({
                "root_results": [{"root_id": "Shared", "scan_status": "complete",
                                  "loose_files": 7}],
            }), encoding="utf-8")
            with patch.object(progress_sync, "PROJECT", project):
                with self.assertRaisesRegex(ValueError, "complete inventory root count mismatch"):
                    progress_sync._attach_file_inventory({"one": {"categories": {}}}, catalog)
            (project / "progress" / "file_inventory_summary.json").write_text(json.dumps({
                "root_results": [
                    {"root_id": "Shared", "scan_status": "partial"},
                    {"root_id": "Shared", "scan_status": "complete", "loose_files": 8},
                ],
            }), encoding="utf-8")
            with patch.object(progress_sync, "PROJECT", project):
                with self.assertRaisesRegex(ValueError, "duplicate inventory scan root"):
                    progress_sync._attach_file_inventory({"one": {"categories": {}}}, catalog)
            (project / "progress" / "file_inventory_summary.json").write_text(json.dumps({
                "root_results": [{"root_id": "Ghost", "scan_status": "partial"}],
            }), encoding="utf-8")
            with patch.object(progress_sync, "PROJECT", project):
                with self.assertRaisesRegex(ValueError, "unknown inventory scan roots"):
                    progress_sync._attach_file_inventory({"one": {"categories": {}}}, catalog)
            (project / "progress" / "file_inventory_summary.json").write_text(json.dumps({
                "root_results": [],
            }), encoding="utf-8")
            (project / "progress" / "file_inventory_classification.json").write_text(json.dumps({
                "status": "classified_with_unresolved", "rows": 11,
                "primary_category_counts": {"geometry_mesh": 8, "other_unclassified": 3},
                "source_root_category_counts": {"Ghost": {"geometry_mesh": 8}},
                "output_sha256": "abc", "rules_sha256": "def",
            }), encoding="utf-8")
            with patch.object(progress_sync, "PROJECT", project):
                with self.assertRaisesRegex(ValueError, "unknown classified inventory roots"):
                    progress_sync._attach_file_inventory({"one": {"categories": {}}}, catalog)
            (project / "progress" / "file_inventory_classification.json").write_text(json.dumps({
                "status": "classified_with_unresolved", "rows": 11,
                "primary_category_counts": {"geometry_mesh": 8, "other_unclassified": 3},
                "source_root_category_counts": {"Shared": {"geometry_mesh": 8}},
                "output_sha256": "abc", "rules_sha256": "def",
            }), encoding="utf-8")
            (project / "progress" / "file_inventory_scope.json").write_text(json.dumps({
                "source_roots": [{"root_id": "Shared", "shared_product_root": True}],
                "products": [{"id": "one", "roots": [
                    {"root_id": "Shared"}, {"root_id": "Shared"},
                ]}],
            }), encoding="utf-8")
            with patch.object(progress_sync, "PROJECT", project):
                with self.assertRaisesRegex(ValueError, "duplicate inventory source root"):
                    progress_sync._attach_file_inventory({"one": {"categories": {}}}, catalog)
            (project / "progress" / "file_inventory_scope.json").write_text(json.dumps({
                "source_roots": [{"root_id": "Shared", "shared_product_root": True}],
                "products": [{"id": "one", "roots": [{"root_id": "Shared"}]}],
            }), encoding="utf-8")
            (project / "progress" / "file_inventory_summary.json").write_text(json.dumps({
                "root_results": [],
            }), encoding="utf-8")
            games = {"one": {"categories": {}}}
            with patch.object(progress_sync, "PROJECT", project):
                progress_sync._attach_file_inventory(games, catalog)
            self.assertEqual(games["one"]["categories"]["geometry_mesh"]["inventory_status"],
                         "partial_nested_opaque")

    def test_progress_sync_merges_audio_ui_and_separates_legacy_media_sample(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            progress = project / "progress"
            progress.mkdir(parents=True)
            for name in ("catalog.json", "file_inventory_classification.json",
                         "file_inventory_scope.json", "file_inventory_summary.json"):
                shutil.copyfile(progress_report.ROOT / "progress" / name, progress / name)
            archive = Path(tmp) / "gtr2-project-archive"
            vehicles = archive / "conversion-reports" / "vehicles"
            vehicles.mkdir(parents=True)
            (archive / "conversion-reports").mkdir(exist_ok=True)
            (archive / "conversion-reports" / "media_gap_20261216.json").write_text(json.dumps({
                "titles": [{"title": "SportsCarGtUsa", "archives_total": 3,
                            "archives_scanned": 1, "archive_members": 10,
                            "loose_files": 100,
                            "categories": {"mesh": 8, "texture": 4, "shader": 2,
                                           "audio_media": 3, "ui": 5, "video": 1,
                                           "archive": 2, "shape_config": 6,
                                           "track_config": 7, "other": 9}}],
            }), encoding="utf-8")
            (vehicles / "audio_ui_inventory_20261216.json").write_text(json.dumps({
                "families": [{"family": "scgt", "aud_maps": 2,
                              "aud_path_refs": 7, "aud_external_refs": 1,
                              "aud_validation_warnings": 3, "aud_parse_errors": [],
                              "audio_media": 11, "game_sound_media_files": 9,
                              "game_sound_archives": 2, "game_sound_archive_members": 20,
                              "game_ui_files": 13, "game_ui_assets": 4,
                              "game_ui_extensions": {"bmp": 3}}],
            }), encoding="utf-8")
            with patch.object(progress_sync, "PROJECT", project):
                snapshot = progress_sync.build_snapshot(archive)
            expected_root_counts = progress_sync._json(
                progress / "file_inventory_classification.json"
            )["source_root_category_counts"]["SportsCarGtUsa"]
        categories = snapshot["games"]["scgt"]["categories"]
        self.assertNotIn("geometry", categories)
        self.assertEqual(categories["geometry_mesh"]["inventory_file_records"],
                         expected_root_counts.get("geometry_mesh", 0))
        self.assertEqual(categories["audio_config"]["maps"], 2, categories["audio_config"])
        self.assertEqual(categories["audio_config"]["inventory_file_records"],
                         expected_root_counts.get("audio_config", 0))
        self.assertEqual(categories["audio_media_bank"]["loose_media_files"], 11)
        self.assertEqual(categories["audio_media_bank"]["inventory_file_records"],
                         expected_root_counts.get("audio_media_bank", 0))
        self.assertEqual(categories["ui_menu"]["ui_files"], 13)
        self.assertEqual(categories["ui_menu"]["inventory_file_records"],
                         expected_root_counts.get("ui_menu", 0))
        self.assertEqual(snapshot["media_gap_samples"]["scgt"]["category_counts"]["geometry_mesh"], 8)

    def test_sampled_archive_boundary_is_explicit(self):
        text = progress_report.render_text(
            progress_report.load_catalog(), sample_measurements(), progress_report.load_ledger(),
            game_filter="scgt", category_filter="geometry_mesh",
        )
        self.assertIn("LEGACY SAMPLED MEDIA-GAP EVIDENCE", text)
        self.assertIn("geometry_mesh=8; archives 1/3, 10 members sampled", text)
        self.assertIn("not added to the exclusive physical census", text)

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
        row = progress_sync._batch_counts(
            {"summary": {"coverage": {"cars": 8, "veh_converted": 7, "failed_meshes": 2, "unresolved_cas_refs": 1}}},
            schema_hint="vehicle_batch_veh",
        )
        self.assertEqual(row["batch_descriptors_seen"], 8)
        self.assertEqual(row["converted_descriptors"], 7)
        self.assertEqual(row["failed_meshes"], 2)
        self.assertEqual(row["unresolved_car_refs"], 1)
        self.assertEqual(row["report_kind"], "vehicle_batch_veh")

    def test_zero_success_veh_batch_is_not_misclassified_as_car_native(self):
        row = progress_sync._batch_counts(
            {"summary": {"coverage": {"cars": 4, "veh_converted": 0}}},
            schema_hint="vehicle_batch_veh",
        )
        self.assertEqual(row["batch_descriptors_seen"], 4)
        self.assertEqual(row["converted_descriptors"], 0)
        self.assertEqual(row["report_kind"], "vehicle_batch_veh")

    def test_legacy_car_native_batch_and_ratio_guard_exclude_mixed_schemas(self):
        # Legacy .car-native batch: cars=823, veh_converted=0 must NOT be typed
        # as 0 converted cars.
        row = progress_sync._batch_counts(
            {"summary": {"coverage": {"cars": 823, "veh_converted": 0}}},
            schema_hint="vehicle_batch_car_native",
        )
        self.assertEqual(row["batch_descriptors_seen"], 823)
        self.assertIsNone(row["converted_descriptors"])
        self.assertEqual(row["report_kind"], "vehicle_batch_car_native")

        # category_summary must exclude both .car-native rows and rows without
        # a denominator (like scgt converted_descriptors=56, seen=None).
        catalog = {"products": [{"id": "veh_ok"}, {"id": "car_native"}, {"id": "no_denom"}]}
        measurements = {
            "games": {
                "veh_ok": {"categories": {"cars": {"report_kind": "vehicle_batch_veh", "batch_descriptors_seen": 10, "converted_descriptors": 10}}},
                "car_native": {"categories": {"cars": {"report_kind": "vehicle_batch_car_native", "batch_descriptors_seen": 100, "converted_descriptors": None}}},
                "no_denom": {"categories": {"cars": {"converted_descriptors": 56}}},
            }
        }
        summary = progress_report.category_summary(catalog, measurements, "cars")
        ratio = summary["batch_conversion_ratio"]
        self.assertEqual(ratio["converted"], 10)
        self.assertEqual(ratio["seen"], 10)
        self.assertEqual(ratio["percent"], 100.0)
        self.assertEqual(ratio["excluded_incompatible_schema"], ["car_native", "no_denom"])
        self.assertEqual(ratio["excluded_car_native"], ["car_native"])
        self.assertEqual(ratio["excluded_no_denominator"], ["no_denom"])

    def test_vehicle_report_schema_map_covers_legacy_products(self):
        self.assertEqual(
            progress_sync.CAR_NATIVE_VEHICLE_REPORTS,
            {"gtr1", "gtl", "race07", "bmw_m3", "volvo", "raceroom1", "raceroom2"},
        )
        self.assertTrue(progress_sync.CAR_NATIVE_VEHICLE_REPORTS <= set(progress_sync.VEHICLE_REPORTS))
        self.assertEqual(
            set(progress_sync.VEHICLE_REPORT_SCHEMAS),
            set(progress_sync.VEHICLE_REPORTS) - {"scgt", "f12000", "f1cs2000"},
        )
        self.assertTrue(all(
            schema == "vehicle_batch_car_native"
            for game_id, schema in progress_sync.VEHICLE_REPORT_SCHEMAS.items()
            if game_id in progress_sync.CAR_NATIVE_VEHICLE_REPORTS
        ))
        self.assertEqual(
            {game_id: progress_sync.VEHICLE_REPORTS[game_id] for game_id in (
                "gtr1", "f12001", "f12002", "f1c", "nt2003", "nt2004", "nsr",
            )},
            {
                "gtr1": "vehicles/gtr1_full_batch_20261215.json",
                "f12001": "vehicles/f12001_post_hdc_fix_20261227.json",
                "f12002": "vehicles/f12002_post_hdc_fix_20261227.json",
                "f1c": "vehicles/f1c_post_hdc_fix_20261227.json",
                "nt2003": "vehicles/nt2003_post_hdc_fix_20261227.json",
                "nt2004": "vehicles/nt2004_post_hdc_fix_20261227.json",
                "nsr": "vehicles/nsr_full_shared_mas_20261227.json",
            },
        )

    def test_archive_native_track_reports_override_loose_config_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scgt = root / "conversion-reports/tracks/scgt_track_all_layouts_20261216.json"
            nt2004 = root / "conversion-reports/tracks/nt2004_track_config_overlay_20261216.json"
            scgt.parent.mkdir(parents=True)
            scgt.write_text(json.dumps({"summary": {"layouts": 40}}), encoding="utf-8")
            nt2004.write_text(json.dumps({"layout_count": 37}), encoding="utf-8")

            snapshot = progress_sync.build_snapshot(root)
            scgt_tracks = snapshot["games"]["scgt"]["categories"]["tracks"]
            nt2004_tracks = snapshot["games"]["nt2004"]["categories"]["tracks"]

        self.assertEqual(scgt_tracks["source_layouts"], 40)
        self.assertEqual(scgt_tracks["inventory_status"], "verified_reported")
        self.assertEqual(scgt_tracks["source_inventory_basis"], "SCN4 source layouts")
        self.assertIsNone(scgt_tracks["layout_configs_directly_convertible"])
        self.assertEqual(scgt_tracks["source_report"]["path"], "conversion-reports/tracks/scgt_track_all_layouts_20261216.json")
        self.assertEqual(nt2004_tracks["source_layouts"], 37)
        self.assertEqual(nt2004_tracks["inventory_status"], "verified_reported")
        self.assertEqual(nt2004_tracks["source_inventory_basis"], "RAR-overlay event layouts")
        self.assertIsNone(nt2004_tracks["layout_configs_parent_fallback"])
        self.assertEqual(nt2004_tracks["source_report"]["path"], "conversion-reports/tracks/nt2004_track_config_overlay_20261216.json")

    def test_scgt_selector_sweep_overrides_older_conversion_totals(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            reports = root / "conversion-reports" / "tracks"
            reports.mkdir(parents=True)
            (reports / "scgt_track_all_layouts_20261216.json").write_text(
                json.dumps({"summary": {"layouts": 40}}), encoding="utf-8")
            (reports / "scgt_track_selector_sweep_20261227.json").write_text(
                json.dumps({"summary": {
                    "layouts": 40, "meshes_converted": 27061,
                    "copied_members": 5113, "failed_members": 2,
                    "clean_statuses": 38, "review_statuses": 2,
                    "errors": 0, "audit_problems": 0,
                }}), encoding="utf-8")

            snapshot = progress_sync.build_snapshot(root)
            tracks = snapshot["games"]["scgt"]["categories"]["tracks"]

        self.assertEqual(tracks["source_layouts"], 40)
        self.assertEqual(tracks["generated_layout_report_entries"], 40)
        self.assertEqual(tracks["converted_mesh_members"], 27061)
        self.assertEqual(tracks["copied_members"], 5113)
        self.assertEqual(tracks["failed_mesh_members"], 2)
        self.assertEqual(tracks["written_members"], 32174)
        self.assertEqual(tracks["conversion_report_status"]["clean"], 38)
        self.assertEqual(tracks["conversion_report_status"]["review"], 2)
        self.assertEqual(tracks["conversion_report_status"]["audit_problem_count"], 0)
        self.assertEqual(
            tracks["conversion_report"]["path"],
            "conversion-reports/tracks/scgt_track_selector_sweep_20261227.json")

    def test_ams_reconciliation_replaces_stale_pre_embedded_scene_totals(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            reports = root / "conversion-reports" / "tracks"
            reports.mkdir(parents=True)
            old = root / "conversion-reports" / "coverage" / "track_coverage_archived_20261216.json"
            old.parent.mkdir(exist_ok=True)
            old.write_text(json.dumps({"suites": [{
                "title": "Automobilista", "layouts": 122,
                "converted": 50873, "copied": 8551, "failed": 2445,
            }, {
                "title": "Stock Car Extreme", "layouts": 70,
                "converted": 140126, "copied": 17157, "failed": 1485,
            }]}), encoding="utf-8")
            (reports / "reiza_track_regen_reconciliation_20261227.json").write_text(
                json.dumps({"summary": {"by_title": {
                    "Automobilista": {
                        "source_layout_dirs": 150, "regenerated_layouts": 150,
                        "clean_layouts": 146, "review_layouts": 4,
                        "no_aiw_regenerated_layouts": 28,
                        "no_aiw_clean_layouts": 24, "no_aiw_review_layouts": 4,
                        "no_aiw_remaining": 0, "mesh_refs_total": 176674,
                    },
                    "StockCarExtreme": {
                        "source_layout_dirs": 70, "regenerated_layouts": 70,
                        "clean_layouts": 70, "no_aiw_regenerated_layouts": 0,
                        "no_aiw_remaining": 0, "mesh_refs_total": 80442,
                    },
                }}}), encoding="utf-8")

            snapshot = progress_sync.build_snapshot(root)
            tracks = snapshot["games"]["ams"]["categories"]["tracks"]
            sce_tracks = snapshot["games"]["sce"]["categories"]["tracks"]

        self.assertEqual(tracks["source_layouts"], 150)
        self.assertEqual(tracks["generated_layout_report_entries"], 150)
        self.assertIsNone(tracks["converted_mesh_members"])
        self.assertIsNone(tracks["failed_mesh_members"])
        self.assertEqual(tracks["conversion_report_status"]["clean"], 146)
        self.assertEqual(tracks["conversion_report_status"]["review"], 4)
        self.assertEqual(
            tracks["conversion_report_status"]["source_layouts_without_aiw_remaining"],
            0)
        self.assertEqual(
            tracks["conversion_report_status"]["no_aiw_layouts_regenerated"], 28)
        self.assertEqual(tracks["conversion_report_status"]["source_no_aiw_clean"], 24)
        self.assertEqual(tracks["conversion_report_status"]["source_no_aiw_review"], 4)
        self.assertEqual(
            tracks["conversion_report"]["path"],
            "conversion-reports/tracks/reiza_track_regen_reconciliation_20261227.json")
        self.assertEqual(sce_tracks["source_layouts"], 70)
        self.assertEqual(sce_tracks["generated_layout_report_entries"], 70)
        self.assertIsNone(sce_tracks["converted_mesh_members"])
        self.assertIsNone(sce_tracks["failed_mesh_members"])
        self.assertEqual(sce_tracks["conversion_report_status"]["clean"], 70)
        self.assertEqual(
            sce_tracks["conversion_report_status"]["source_layouts_without_aiw_remaining"],
            0)

    def test_newest_track_harness_aggregate_overrides_historical_suite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            reports = root / "conversion-reports" / "tracks"
            reports.mkdir(parents=True)
            (reports / "track_source_gap_20261215.json").write_text(
                json.dumps({"titles": [{"family": "toprace",
                                         "layout_dirs": 24}]}),
                encoding="utf-8")
            for date, converted, failed in (
                    ("20261226", 100, 2), ("20261227", 124, 0)):
                (reports / f"toprace_track_harness_aggregate_{date}.json").write_text(
                    json.dumps({
                        "family": "toprace", "run_date": date,
                        "layouts": 24, "clean": 24, "review": 0,
                        "problems": 0, "errors": 0,
                        "meshes_converted": converted,
                        "failed_members": failed,
                        "written_members": converted + 50,
                        "audit_problem_count": 0,
                    }), encoding="utf-8")

            snapshot = progress_sync.build_snapshot(root)
            tracks = snapshot["games"]["toprace"]["categories"]["tracks"]

        self.assertEqual(tracks["source_layouts"], 24)
        self.assertEqual(tracks["generated_layout_report_entries"], 24)
        self.assertEqual(tracks["converted_mesh_members"], 124)
        self.assertEqual(tracks["copied_members"], 50)
        self.assertEqual(tracks["failed_mesh_members"], 0)
        self.assertEqual(tracks["written_members"], 174)
        self.assertEqual(tracks["conversion_report_status"]["clean"], 24)
        self.assertEqual(
            tracks["conversion_report"]["path"],
            "conversion-reports/tracks/toprace_track_harness_aggregate_20261227.json")

    def test_file_inventory_snapshot_count_conservation(self):
        base = {"schema_version": 1, "games": {}, "file_inventory_snapshot": {
            "source_generated_at": "2026-12-27T17:00:00+00:00",
            "source_report": {"path": "inventory.jsonl.gz", "sha256": "a" * 64},
            "rules_sha256": "b" * 64,
            "status": "classified_with_unresolved",
            "rows": 10, "non_file_directory_entries": 2,
            "primary_category_counts": {"geometry_mesh": 5,
                                         "other_unclassified": 3,
                                         "non_file_directory_entry": 2},
        }}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "measurements.json"
            path.write_text(json.dumps(base), encoding="utf-8")
            self.assertEqual(progress_report.load_measurements(path)["file_inventory_snapshot"]["rows"], 10)
            base["games"] = {"sample": {"categories": {"geometry_mesh": {
                "inventory_file_records": 3,
                "inventory_applicability": "applicable",
                "conversion_assessment_status": "not_assessed",
                "conversion_status_counts": {"not_assessed": 3},
            }}}}
            path.write_text(json.dumps(base), encoding="utf-8")
            progress_report.load_measurements(path)
            del base["games"]["sample"]["categories"]["geometry_mesh"]["conversion_assessment_status"]
            path.write_text(json.dumps(base), encoding="utf-8")
            with self.assertRaisesRegex(progress_report.ProgressError, "not-assessed conversion partition"):
                progress_report.load_measurements(path)
            base["games"]["sample"]["categories"]["geometry_mesh"]["conversion_assessment_status"] = "not_assessed"
            base["games"]["sample"]["categories"]["geometry_mesh"]["conversion_status_counts"] = {
                "not_assessed": 2,
            }
            path.write_text(json.dumps(base), encoding="utf-8")
            with self.assertRaisesRegex(progress_report.ProgressError, "conversion status partition"):
                progress_report.load_measurements(path)
            base["games"]["sample"]["categories"]["geometry_mesh"]["conversion_status_counts"] = {
                "not_assessed": 3,
            }
            base["file_inventory_snapshot"]["primary_category_counts"]["geometry_mesh"] = 4
            path.write_text(json.dumps(base), encoding="utf-8")
            with self.assertRaisesRegex(progress_report.ProgressError, "count conservation failed"):
                progress_report.load_measurements(path)
            base["file_inventory_snapshot"]["primary_category_counts"]["geometry_mesh"] = 5
            base["file_inventory_snapshot"]["rules_sha256"] = "invalid"
            path.write_text(json.dumps(base), encoding="utf-8")
            with self.assertRaisesRegex(progress_report.ProgressError, "lowercase SHA-256"):
                progress_report.load_measurements(path)
            base["file_inventory_snapshot"]["rules_sha256"] = "b" * 64
            base["file_inventory_snapshot"]["status"] = "classified"
            path.write_text(json.dumps(base), encoding="utf-8")
            with self.assertRaisesRegex(progress_report.ProgressError, "status disagrees"):
                progress_report.load_measurements(path)
            base["file_inventory_snapshot"]["status"] = "classified_with_unresolved"
            base["games"] = {"f12000": {"categories": {"texture_material": {
                "inventory_file_records": 0,
                "inventory_applicability": "unknown",
                "applicability_note": "No records; applicability is not established.",
                "conversion_assessment_status": "not_assessed",
                "conversion_status_counts": {},
            }}}}
            path.write_text(json.dumps(base), encoding="utf-8")
            self.assertEqual(progress_report.load_measurements(path)["games"]["f12000"]
                             ["categories"]["texture_material"]["inventory_applicability"], "unknown")
            del base["games"]["f12000"]["categories"]["texture_material"]["applicability_note"]
            path.write_text(json.dumps(base), encoding="utf-8")
            with self.assertRaisesRegex(progress_report.ProgressError, "needs a reason"):
                progress_report.load_measurements(path)
            base["games"]["f12000"]["categories"]["texture_material"]["applicability_note"] = "No records."
            base["games"]["f12000"]["categories"]["texture_material"]["inventory_applicability"] = "applicable"
            path.write_text(json.dumps(base), encoding="utf-8")
            with self.assertRaisesRegex(progress_report.ProgressError, "must be unknown"):
                progress_report.load_measurements(path)
            base["games"]["f12000"]["categories"]["texture_material"]["inventory_file_records"] = -1
            base["games"]["f12000"]["categories"]["texture_material"]["inventory_applicability"] = "unknown"
            path.write_text(json.dumps(base), encoding="utf-8")
            with self.assertRaisesRegex(progress_report.ProgressError, "non-negative integer"):
                progress_report.load_measurements(path)
            base["games"]["f12000"]["categories"]["texture_material"]["inventory_file_records"] = 0
            base["games"]["f12000"]["categories"]["texture_material"]["applicability_note"] = "   "
            path.write_text(json.dumps(base), encoding="utf-8")
            with self.assertRaisesRegex(progress_report.ProgressError, "needs a reason"):
                progress_report.load_measurements(path)

    def test_checked_in_measurements_cars_ratio_has_no_mixed_schema(self):
        catalog = progress_report.load_catalog()
        measurements = progress_report.load_measurements()
        gtr1_cars = measurements["games"]["gtr1"]["categories"]["cars"]
        self.assertEqual(gtr1_cars["batch_descriptors_seen"], 232)
        self.assertIsNone(gtr1_cars["converted_descriptors"])
        self.assertEqual(gtr1_cars["unresolved_car_refs"], 214)
        self.assertEqual(
            gtr1_cars["conversion_report"]["path"],
            "conversion-reports/vehicles/gtr1_full_batch_20261215.json")
        summary = progress_report.category_summary(catalog, measurements, "cars")
        ratio = summary["batch_conversion_ratio"]
        self.assertIsNotNone(ratio)
        self.assertEqual(ratio["converted"], 2786)
        self.assertEqual(ratio["seen"], 2786)
        self.assertEqual(ratio["games_reporting"], 18)
        self.assertEqual(
            ratio["excluded_car_native"],
            ["bmw_m3", "gtl", "gtr1", "race07", "raceroom1", "raceroom2", "volvo"],
        )
        self.assertEqual(ratio["excluded_no_denominator"], ["scgt"])
        self.assertEqual(ratio["seen"], 2786)
        self.assertEqual(ratio["percent"], 100.0)
        self.assertEqual(ratio["games_reporting"], 18)
        self.assertEqual(
            ratio["excluded_car_native"],
            ["bmw_m3", "gtl", "gtr1", "race07", "raceroom1", "raceroom2", "volvo"],
        )
        self.assertEqual(ratio["excluded_no_denominator"], ["scgt"])
        for car_native in ("bmw_m3", "gtr1", "gtl", "race07", "raceroom1", "raceroom2", "volvo", "scgt"):
            self.assertIn(car_native, ratio["excluded_incompatible_schema"])
        rendered = progress_report.render_text(catalog, measurements, progress_report.load_ledger(), category_filter="cars")
        self.assertIn("7 legacy .car-native: bmw_m3, gtl, gtr1, race07, raceroom1, raceroom2, volvo", rendered)
        self.assertIn("1 missing-denominator: scgt", rendered)


if __name__ == "__main__":
    unittest.main()
