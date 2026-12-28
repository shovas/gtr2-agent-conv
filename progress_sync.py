#!/usr/bin/env python3
"""Build a compact progress measurement snapshot from archived reports.

The optional --scan-media operation reads source corpora and archive member
names without extraction or writes. Normal progress reports never scan corpora.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from corpus_paths import CORPUS_ROOT
import progress_outcomes

PROJECT = Path(__file__).resolve().parent
DEFAULT_ARCHIVE = PROJECT.parent / "gtr2-project-archive"
DEFAULT_OUTPUT = PROJECT / "progress" / "measurements.json"
VEHICLE_REPORTS = {
    "scgt": "vehicles/scgt_all_vehicles_20261216.json",
    "f12000": "vehicles/f12000_all_vehicles_20261216.json",
    "f1cs2000": "vehicles/f1cs2000_all_vehicles_20261216.json",
    "f12001": "vehicles/f12001_post_hdc_fix_20261227.json",
    "f12002": "vehicles/f12002_post_hdc_fix_20261227.json",
    "f1c": "vehicles/f1c_post_hdc_fix_20261227.json",
    "nt2003": "vehicles/nt2003_post_hdc_fix_20261227.json",
    "nt2004": "vehicles/nt2004_post_hdc_fix_20261227.json",
    "nsr": "vehicles/nsr_full_shared_mas_20261227.json",
    "gtr1": "vehicles/gtr1_full_batch_20261215.json",
    "gtl": "vehicles/gtl_full_batch_20261215.json",
    "race07": "vehicles/race07_full_batch_20261216.json",
    "bmw_m3": "vehicles/bmw_full_batch_20261215.json",
    "volvo": "vehicles/volvo_full_batch_20261216.json",
    "raceroom1": "vehicles/raceroom1_full_batch_20261216.json",
    "raceroom2": "vehicles/raceroom2_full_batch_20261216.json",
    "rf1": "vehicles/rf1_post_damage_fallback_20261215.json",
    "gsc": "vehicles/gsc_full_batch_20261215.json",
    "sce": "vehicles/sce_full_batch_20261215.json",
    "copa": "vehicles/copa_full_batch_20261215.json",
    "ams": "vehicles/ams_full_batch_20261216.json",
    "lexus": "vehicles/lexus_full_batch_20261215.json",
    "superleague": "vehicles/superleague_full_batch_20261215.json",
    "toprace": "vehicles/toprace_full_batch_20261215.json",
    "tc2000": "vehicles/tc2000_full_batch_20261215.json",
    "formula_truck": "vehicles/formula_truck_vehicle_full_batch_20261218.json",
}
# Archived vehicle_batch JSONs predate an explicit schema marker. Classify
# their source descriptor kind from the verified report/product pairing instead
# of treating every veh_converted=0 as evidence of a legacy .car input.
CAR_NATIVE_VEHICLE_REPORTS = frozenset({
    "gtr1", "gtl", "race07", "bmw_m3", "volvo", "raceroom1", "raceroom2",
})
VEHICLE_REPORT_SCHEMAS = {
    game_id: "vehicle_batch_car_native" if game_id in CAR_NATIVE_VEHICLE_REPORTS
    else "vehicle_batch_veh"
    for game_id in VEHICLE_REPORTS
    if game_id not in {"scgt", "f12000", "f1cs2000"}
}
FAMILY_TO_GAME = {
    "scgt": "scgt", "f12000": "f12000", "f1cs2000": "f1cs2000",
    "f12001": "f12001", "f12002": "f12002", "f1c": "f1c",
    "nt2003": "nt2003", "nt2004": "nt2004", "nsr": "nsr",
    "gtr1": "gtr1", "gtl": "gtl", "race07": "race07",
    "bmw": "bmw_m3", "volvo": "volvo", "raceroom": "raceroom1",
    "raceroom2": "raceroom2", "rf1": "rf1", "gsc": "gsc",
    "sce": "sce", "copa": "copa", "ams": "ams", "lexus": "lexus",
    "superleague": "superleague", "toprace": "toprace", "tc2000": "tc2000",
    "formula_truck": "formula_truck",
}
TRACK_TITLE_TO_GAME = {
    "sports car gt": "scgt", "f1 2000": "f12000",
    "f1 championship season 2000": "f1cs2000", "f1 2001": "f12001",
    "f1 2002": "f12002", "f1 challenge 99-02": "f1c",
    "nascar thunder 2003": "nt2003", "nascar thunder 2004": "nt2004",
    "nascar simracing": "nsr", "gtr (2004)": "gtr1", "gt legends": "gtl",
    "race 07 and all expansions": "race07", "race 07": "race07",
    "bmw m3 challenge": "bmw_m3", "volvo – the game": "volvo",
    "volvo - the game": "volvo", "raceroom the game": "raceroom1",
    "raceroom the game 2": "raceroom2", "rf1": "rf1", "rf1vanilla": "rf1",
    "rfactor": "rf1", "gtr": "gtr1", "game stock car": "gsc",
    "gamestockcar": "gsc", "stock car extreme": "sce",
    "copa petrobras de marcas": "copa", "automobilista": "ams",
    "formula truck": "formula_truck", "formula truck 2013": "formula_truck",
    "lexus is f track time": "lexus", "superleague formula 2009": "superleague",
    "top race 2009": "toprace", "tc 2000": "tc2000",
}
ARCHIVE_NATIVE_TRACK_REPORTS = {
    "scgt": ("tracks/scgt_track_all_layouts_20261216.json", "SCN4 source layouts"),
    "nt2004": ("tracks/nt2004_track_config_overlay_20261216.json", "RAR-overlay event layouts"),
}
SCGT_SELECTOR_TRACK_REPORT = "tracks/scgt_track_selector_sweep_20261227.json"
AMS_TRACK_RECONCILIATION_REPORT = "tracks/reiza_track_regen_reconciliation_20261227.json"


def _json(path: Path) -> Any:
    if path.suffix == ".gz":
        with gzip.open(path, "rt", encoding="utf-8") as handle:
            return json.load(handle)
    return json.loads(path.read_text(encoding="utf-8"))


def _provenance(path: Path, archive_root: Path) -> dict[str, str]:
    return {
        "path": path.relative_to(archive_root).as_posix(),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def _batch_counts(data: dict[str, Any], *, schema_hint: str | None = None) -> dict[str, Any]:
    summary = data.get("summary", {})
    coverage = summary.get("coverage", {})
    if coverage:
        cars = coverage.get("cars")
        veh_conv = coverage.get("veh_converted")
        # Do not infer source kind from a zero: a valid .veh batch can convert
        # zero descriptors. The archived reports lack schema metadata, so the
        # importer supplies a verified product/report mapping; unknown schemas
        # stay unreported instead of being assigned a numeric zero.
        kind = schema_hint or summary.get("report_kind") or "vehicle_batch_unknown"
        if kind not in {"vehicle_batch_veh", "vehicle_batch_car_native"}:
            kind = "vehicle_batch_unknown"
        converted = veh_conv if kind == "vehicle_batch_veh" and isinstance(veh_conv, int) else None
        return {
            "batch_descriptors_seen": cars,
            "converted_descriptors": converted,
            "invalid_model_packages": summary.get("invalid"),
            "failed_meshes": coverage.get("failed_meshes"),
            "unresolved_car_refs": sum(int(coverage.get(key, 0) or 0) for key in (
                "unresolved_cas_refs", "unresolved_hdc_refs",
                "unresolved_mas_refs", "unresolved_veh_refs")),
            "report_kind": kind,
        }
    counts = summary.get("counts", {})
    return {
        "batch_descriptors_seen": summary.get("vehicles"),
        "converted_descriptors": counts.get("converted"),
        "invalid_model_packages": None,
        "failed_meshes": None,
        "unresolved_car_refs": None,
        "report_kind": "specialized_vehicle_batch",
    }


def _attach_file_inventory(games: dict[str, Any], catalog: dict[str, Any]) -> dict[str, Any] | None:
    """Attach the committed exhaustive physical-file snapshot to title rows."""
    inventory_path = PROJECT / "progress" / "file_inventory_classification.json"
    scope_path = PROJECT / "progress" / "file_inventory_scope.json"
    if not inventory_path.is_file() or not scope_path.is_file():
        return None
    inventory = _json(inventory_path)
    scope = _json(scope_path)
    scan_summary_path = PROJECT / "progress" / "file_inventory_summary.json"
    scan_status = {}
    scan_roots = {}
    if scan_summary_path.is_file():
        scan_summary = _json(scan_summary_path)
        for row in scan_summary.get("root_results", []):
            root_id = row.get("root_id")
            if not isinstance(root_id, str) or not root_id:
                raise ValueError("inventory scan result needs a root ID")
            if root_id in scan_roots:
                raise ValueError(f"duplicate inventory scan root: {root_id}")
            scan_roots[root_id] = row
        scan_status = {root_id: row.get("scan_status")
                       for root_id, row in scan_roots.items()}
    for root_id, row in scan_roots.items():
        if row.get("scan_status") != "complete":
            continue
        discovered = sum(row.get(key, 0) for key in (
            "loose_files", "archive_members", "archive_directories", "embedded_resources"
        ))
        classified = sum(inventory.get("source_root_category_counts", {}).get(root_id, {}).values())
        if discovered != classified:
            raise ValueError(
                f"complete inventory root count mismatch for {root_id}: "
                f"scan={discovered}, classified={classified}"
            )
    roots = {}
    for row in scope.get("source_roots", []):
        root_id = row.get("root_id")
        if not isinstance(root_id, str) or not root_id:
            raise ValueError("inventory scope root needs a root ID")
        if root_id in roots:
            raise ValueError(f"duplicate inventory scope root: {root_id}")
        roots[root_id] = row
    unknown_scan_roots = sorted(set(scan_roots) - set(roots))
    if unknown_scan_roots:
        raise ValueError(f"unknown inventory scan roots: {unknown_scan_roots}")
    unknown_count_roots = sorted(
        set(inventory.get("source_root_category_counts", {})) - set(roots)
    )
    if unknown_count_roots:
        raise ValueError(f"unknown classified inventory roots: {unknown_count_roots}")
    product_roots = {}
    for product in scope.get("products", []):
        product_id = product["id"]
        root_ids = [ref["root_id"] for ref in product.get("roots", [])]
        if len(root_ids) != len(set(root_ids)):
            raise ValueError(f"duplicate inventory source root for {product_id}")
        unknown_roots = sorted(set(root_ids) - set(roots))
        if unknown_roots:
            raise ValueError(f"unknown inventory source roots for {product_id}: {unknown_roots}")
        product_roots[product_id] = root_ids
    category_ids = [row["id"] for row in catalog.get("category_definitions", [])
                    if row.get("inventory_view") == "physical_file_records"]
    for product_id, root_ids in product_roots.items():
        if product_id not in games:
            continue
        if not root_ids or not any(
            root_id in scan_status
            or root_id in inventory.get("source_root_category_counts", {})
            for root_id in root_ids
        ):
            continue
        categories = games[product_id]["categories"]
        for category_id in category_ids:
            count = sum(inventory["source_root_category_counts"].get(root_id, {}).get(category_id, 0)
                        for root_id in root_ids)
            previous = categories.get(category_id, {})
            categories[category_id] = {
                **previous,
                "inventory_file_records": count,
                "inventory_applicability": "applicable" if count else "unknown",
                "applicability_note": None if count else (
                    "No category records found; this does not establish non-applicability."
                ),
                "conversion_assessment_status": "not_assessed",
                "conversion_status_counts": {"not_assessed": count} if count else {},
                "conversion_status_unit": "physical file or readable archive-member record",
                "inventory_status": "complete" if all(
                    scan_status.get(root_id) == "complete" for root_id in root_ids
                ) else "partial_nested_opaque",
                "inventory_unit": "loose file, readable archive member, or listed embedded resource",
                "source_roots": root_ids,
                "shared_source_roots": [root_id for root_id in root_ids
                                         if roots.get(root_id, {}).get("shared_product_root")],
                "inventory_source_report": {
                    "path": "conversion-reports/inventory/classified_file_census_20261227.jsonl.gz",
                    "sha256": inventory["output_sha256"],
                    "classification_rules_sha256": inventory["rules_sha256"],
                },
            }
    return {
        "status": inventory["status"],
        "source_generated_at": inventory.get("generated_at"),
        "rows": inventory["rows"],
        "primary_category_counts": inventory["primary_category_counts"],
        "non_file_directory_entries": inventory["primary_category_counts"].get("non_file_directory_entry", 0),
        "source_root_category_counts": inventory["source_root_category_counts"],
        "source_report": {
            "path": "conversion-reports/inventory/classified_file_census_20261227.jsonl.gz",
            "sha256": inventory["output_sha256"],
        },
        "rules_sha256": inventory["rules_sha256"],
        "shared_roots_are_reused_for_product_views": True,
    }


def _load_outcome_scopes(archive_root: Path) -> list[dict[str, Any]]:
    """Load persisted outcome scopes without aggregating them into root totals."""
    inventory_path = PROJECT / "progress" / "file_inventory_classification.json"
    if not inventory_path.is_file():
        return []
    inventory = _json(inventory_path)
    census_path = archive_root / "conversion-reports" / "inventory" / inventory["output_path"]
    if not census_path.is_file():
        # A test or partial archive root may not mount the retained census;
        # do not import scopes whose denominator cannot be verified.
        return []
    snapshot_dir = PROJECT / "progress" / "outcomes"
    scope_path = PROJECT / "progress" / "file_inventory_scope.json"
    product_ids_by_root: dict[str, list[str]] = {}
    if scope_path.is_file():
        catalog_scope = _json(scope_path)
        for product in catalog_scope.get("products", []):
            for root in product.get("roots", []):
                product_ids_by_root.setdefault(root["root_id"], []).append(product["id"])
    scopes = []
    for path in sorted((*snapshot_dir.glob("*.json"), *snapshot_dir.glob("*.json.gz"))):
        raw = _json(path)
        scope = raw.get("scope", {})
        root_id = raw.get("root_id")
        archive_paths = (scope.get("archive_relative_paths") if isinstance(scope, dict) else None)
        if archive_paths is None and isinstance(scope, dict):
            archive_path = scope.get("archive_relative_path")
            archive_paths = [archive_path] if archive_path else []
        loose_paths = scope.get("loose_relative_paths", []) if isinstance(scope, dict) else []
        if (not isinstance(root_id, str) or not isinstance(archive_paths, list)
                or not isinstance(loose_paths, list)
                or not archive_paths and not loose_paths
                or any(not isinstance(value, str) or not value
                       for value in (*archive_paths, *loose_paths))
                or len(archive_paths) != len(set(archive_paths))
                or len(loose_paths) != len(set(loose_paths))):
            raise ValueError(f"outcome snapshot lacks root/source scope: {path.name}")
        prefixes = tuple(f"{root_id}|member|{archive_rel}|" for archive_rel in archive_paths)
        loose_ids = {f"{root_id}|loose|{relative_path}" for relative_path in loose_paths}
        census_rows = []
        with gzip.open(census_path, "rt", encoding="utf-8") as handle:
            for line in handle:
                row = json.loads(line)
                record_id = row.get("record_id")
                if (isinstance(record_id, str)
                        and (record_id.startswith(prefixes) or record_id in loose_ids)
                        and row.get("primary_category") == raw.get("category")):
                    census_rows.append(row)
        report_hashes = {}
        for report_path, report in raw.get("source_reports", {}).items():
            actual_path = PROJECT / report_path
            if not actual_path.resolve().is_relative_to(PROJECT.resolve()):
                raise ValueError(f"outcome source report path escapes project: {report_path}")
            if not actual_path.is_file():
                raise ValueError(f"outcome source report is missing: {report_path}")
            actual_hash = hashlib.sha256(actual_path.read_bytes()).hexdigest()
            if actual_hash != report.get("sha256"):
                raise ValueError(f"outcome source report hash mismatch: {report_path}")
            report_hashes[report_path] = actual_hash
        # validate_snapshot checks schema, exact membership, and inventory hash;
        # source report hashes were read from the current project files above.
        snapshot, summary = progress_outcomes.load_snapshot(
            path, census_rows, expected_inventory_sha256=inventory["output_sha256"])
        if scope.get("denominator_records") != summary["records"]:
            raise ValueError(f"outcome scope denominator mismatch: {path.name}")
        scopes.append({
            "snapshot_id": snapshot.get("snapshot_id", path.stem),
            "root_id": root_id, "category": snapshot["category"],
            "product_ids": sorted(set(product_ids_by_root.get(root_id, []))),
            "gate": snapshot["gate"], "scope": scope,
            "summary": summary, "inventory_sha256": inventory["output_sha256"],
            "source_reports": report_hashes,
        })
    return scopes


def build_snapshot(archive_root: Path, *, scan_media: bool = False) -> dict[str, Any]:
    archive_root = archive_root.resolve()
    catalog = _json(PROJECT / "progress" / "catalog.json")
    games = {game["id"]: {"corpus_id": game.get("corpus_id"), "categories": {}}
             for game in catalog["products"]}
    sources: dict[str, dict[str, str]] = {}
    warnings: list[str] = []

    def read(rel: str) -> Any | None:
        path = archive_root / "conversion-reports" / rel
        if not path.is_file():
            warnings.append(f"missing source report: conversion-reports/{rel}")
            return None
        sources[f"conversion-reports/{rel}"] = _provenance(path, archive_root)
        try:
            return _json(path)
        except (OSError, json.JSONDecodeError) as exc:
            warnings.append(f"invalid source report {rel}: {exc}")
            return None

    track_gap = read("tracks/track_source_gap_20261215.json") or {}
    track_rows = {row.get("family"): row for row in track_gap.get("titles", [])}
    track_cov = read("coverage/track_coverage_archived_20261216.json") or {}
    track_cov_rows: dict[str, dict[str, Any]] = {}
    for row in track_cov.get("suites", []):
        game_id = TRACK_TITLE_TO_GAME.get(str(row.get("title", "")).lower())
        if game_id:
            track_cov_rows[game_id] = row
    for family, game_id in FAMILY_TO_GAME.items():
        source = track_rows.get(family)
        converted = track_cov_rows.get(game_id)
        if source or converted:
            games[game_id]["categories"]["tracks"] = {
                "source_layouts": source.get("layout_dirs") if source else None,
                "inventory_status": "measured" if source else "unknown",
                "layout_configs_directly_convertible": source.get("convertible_direct") if source else None,
                "layout_configs_parent_fallback": source.get("convertible_via_parent_fallback") if source else None,
                "layouts_missing_aiw": source.get("incomplete_no_aiw") if source else None,
                "generated_layout_report_entries": converted.get("layouts") if converted else None,
                "converted_mesh_members": converted.get("converted") if converted else None,
                "copied_members": converted.get("copied") if converted else None,
                "failed_mesh_members": converted.get("failed") if converted else None,
                "source_report": sources.get("conversion-reports/tracks/track_source_gap_20261215.json") if source else None,
                "conversion_report": sources.get("conversion-reports/coverage/track_coverage_archived_20261216.json") if converted else None,
            }
        # Newer N28 harness aggregates are authoritative for their family
        # package totals. Keep the broad source inventory and other title
        # baselines above, but don't let the older suite report overwrite a
        # newer package regeneration.
        harness_dir = archive_root / "conversion-reports" / "tracks"
        harness_reports = sorted(harness_dir.glob(
            f"{family}_track_harness_aggregate_*.json"))
        if harness_reports:
            harness_path = harness_reports[-1]
            rel = harness_path.relative_to(
                archive_root / "conversion-reports").as_posix()
            harness = read(rel)
            if harness:
                layouts = harness.get("layouts")
                converted_meshes = harness.get("meshes_converted")
                failed_meshes = harness.get("failed_members")
                written_members = harness.get("written_members")
                required_counts = (layouts, converted_meshes, failed_meshes,
                                   written_members)
                valid_counts = all(
                    isinstance(value, int) and not isinstance(value, bool)
                    and value >= 0 for value in required_counts)
                if (harness.get("family") == family and valid_counts
                        and written_members >= converted_meshes):
                    track = games[game_id]["categories"].setdefault(
                        "tracks", {})
                    track.update({
                        "generated_layout_report_entries": layouts,
                        "converted_mesh_members": converted_meshes,
                        "copied_members": written_members - converted_meshes,
                        "failed_mesh_members": failed_meshes,
                        "written_members": written_members,
                        "conversion_report": sources.get(
                            f"conversion-reports/{rel}"),
                        "conversion_report_status": {
                            "clean": harness.get("clean"),
                            "review": harness.get("review"),
                            "problems": harness.get("problems"),
                            "errors": harness.get("errors"),
                            "audit_problem_count": harness.get(
                                "audit_problem_count"),
                        },
                    })
                else:
                    warnings.append(
                        f"invalid track harness report in conversion-reports/{rel}")
    # The broad source-gap sweep counts loose config directories only. SCGT
    # stores scene configs in Scene.mas and NT2004 stores them in RAR overlays,
    # so those measured loose counts (zero) are not full source denominators.
    for game_id, (rel, basis) in ARCHIVE_NATIVE_TRACK_REPORTS.items():
        data = read(rel)
        if not data:
            continue
        report_summary = data.get("summary", {})
        layout_count = report_summary.get("layouts", data.get("layout_count"))
        if not isinstance(layout_count, int) or isinstance(layout_count, bool) or layout_count < 0:
            warnings.append(f"invalid archive-native layout count in conversion-reports/{rel}")
            continue
        track = games[game_id]["categories"].setdefault("tracks", {})
        track.update({
            "source_layouts": layout_count,
            "inventory_status": "verified_reported",
            "source_inventory_basis": basis,
            "layout_configs_directly_convertible": None,
            "layout_configs_parent_fallback": None,
            "layouts_missing_aiw": None,
            "source_report": sources.get(f"conversion-reports/{rel}"),
        })
    # The current SCGT per-layout selector sweep has newer conversion totals
    # than the earlier all-layout report. Its schema is intentionally separate
    # from N28 aggregates, so adapt its summary explicitly and preserve the
    # clean/review split instead of treating the review cases as audit failures.
    scgt_data = read(SCGT_SELECTOR_TRACK_REPORT)
    if scgt_data:
        summary = scgt_data.get("summary", {})
        count_fields = (
            "layouts", "meshes_converted", "copied_members", "failed_members",
            "clean_statuses", "review_statuses", "errors", "audit_problems",
        )
        counts = [summary.get(field) for field in count_fields]
        if all(isinstance(value, int) and not isinstance(value, bool) and value >= 0
               for value in counts):
            track = games["scgt"]["categories"].setdefault("tracks", {})
            track.update({
                "generated_layout_report_entries": summary["layouts"],
                "converted_mesh_members": summary["meshes_converted"],
                "copied_members": summary["copied_members"],
                "failed_mesh_members": summary["failed_members"],
                "written_members": summary["meshes_converted"] + summary["copied_members"],
                "conversion_report": sources.get(
                    f"conversion-reports/{SCGT_SELECTOR_TRACK_REPORT}"),
                "conversion_report_status": {
                    "clean": summary["clean_statuses"],
                    "review": summary["review_statuses"],
                    "problems": summary["audit_problems"],
                    "errors": summary["errors"],
                    "audit_problem_count": summary["audit_problems"],
                },
            })
        else:
            warnings.append(
                "invalid SCGT selector track report in "
                f"conversion-reports/{SCGT_SELECTOR_TRACK_REPORT}")
    # The AMS/SCE original aggregates predate embedded-scene recovery and
    # complete package regeneration. The reconciliation report has authoritative
    # package/layout counts, but not comparable mesh-member conversion counters;
    # clear those stale counters instead of relabeling TRK mesh-reference counts
    # as converted GMTs.
    ams_data = read(AMS_TRACK_RECONCILIATION_REPORT)
    if ams_data:
        by_title = ams_data.get("summary", {}).get("by_title", {})
        for game_id, title in (("ams", "Automobilista"),
                               ("sce", "StockCarExtreme")):
            row = by_title.get(title, {})
            count_fields = (
                "source_layout_dirs", "regenerated_layouts", "clean_layouts",
                "no_aiw_regenerated_layouts", "no_aiw_remaining",
            )
            counts = [row.get(field) for field in count_fields]
            if all(isinstance(value, int) and not isinstance(value, bool) and value >= 0
                   for value in counts):
                track = games[game_id]["categories"].setdefault("tracks", {})
                track.update({
                    "source_layouts": row["source_layout_dirs"],
                    "generated_layout_report_entries": row["regenerated_layouts"],
                    "converted_mesh_members": None,
                    "copied_members": None,
                    "written_members": None,
                    "failed_mesh_members": None,
                    "conversion_report": sources.get(
                        f"conversion-reports/{AMS_TRACK_RECONCILIATION_REPORT}"),
                    "conversion_report_status": {
                        "clean": row["clean_layouts"],
                        "review": row.get("review_layouts", 0),
                        "source_layouts_without_aiw_remaining": row["no_aiw_remaining"],
                        "no_aiw_layouts_regenerated": row["no_aiw_regenerated_layouts"],
                        "source_no_aiw_clean": row.get("no_aiw_clean_layouts"),
                        "source_no_aiw_review": row.get("no_aiw_review_layouts"),
                    },
                })
            else:
                warnings.append(
                    f"invalid {game_id.upper()} track reconciliation row in "
                    f"conversion-reports/{AMS_TRACK_RECONCILIATION_REPORT}")
    # Formula Truck's post-inventory track closure is newer than the broad source-gap sweep.
    ft_track_rel = "tracks/formula_truck_track_regen_aggregate_20261218.json"
    ft_track = read(ft_track_rel)
    if ft_track:
        report = ft_track.get("summary", ft_track)
        games["formula_truck"]["categories"]["tracks"] = {
            "source_layouts": report.get("layouts", report.get("unique_layouts", 26)),
            "inventory_status": "verified_reported",
            "generated_layout_report_entries": report.get("layouts", report.get("unique_layouts", 26)),
            "converted_mesh_members": report.get("converted", report.get("converted_meshes")),
            "failed_mesh_members": report.get("failed", report.get("failed_meshes", 0)),
            "source_report": sources.get(f"conversion-reports/{ft_track_rel}"),
        }

    vehicle_gaps = read("vehicles/vehicle_source_gaps_post_ams_overlay_20261215.json") or {}
    vehicle_gap_rows = {row.get("family"): row for row in vehicle_gaps.get("families", [])}
    talent_data = read("vehicles/metadata_talent_audit_20261215.json") or {}
    talent_rows = {row.get("family"): row for row in talent_data.get("families", [])}
    vehicle_batch_data: dict[str, dict[str, Any]] = {}
    for game_id, rel in VEHICLE_REPORTS.items():
        data = read(rel)
        if data:
            vehicle_batch_data[game_id] = data
    for family, game_id in FAMILY_TO_GAME.items():
        gap = vehicle_gap_rows.get(family)
        talent = talent_rows.get(family)
        batch = vehicle_batch_data.get(game_id)
        categories = games[game_id]["categories"]
        if gap or batch:
            gs = gap.get("summary", {}) if gap else {}
            schema_hint = VEHICLE_REPORT_SCHEMAS.get(game_id, "vehicle_batch_unknown")
            bc = _batch_counts(batch, schema_hint=schema_hint) if batch else {}
            categories["cars"] = {
                "source_veh_files": gs.get("veh_files") if gap else None,
                "source_core_complete": gs.get("models_complete_core") if gap else None,
                "source_core_incomplete": gs.get("models_incomplete_core") if gap else None,
                **bc,
                "source_report": sources.get("conversion-reports/vehicles/vehicle_source_gaps_post_ams_overlay_20261215.json") if gap else None,
                "conversion_report": sources.get(f"conversion-reports/{VEHICLE_REPORTS[game_id]}") if batch else None,
            }
        if talent:
            t = talent.get("talent", {})
            categories["talent"] = {
                "profile_files": t.get("files"),
                "valid_profile_files": t.get("valid"),
                "invalid_profile_files": t.get("invalid"),
                "unique_people": None,
                "unit_note": "profile-file count; unique driver identities not deduplicated",
                "source_report": sources.get("conversion-reports/vehicles/metadata_talent_audit_20261215.json"),
            }
    # The archive-only SCGT descriptor source and the specialized FT report need explicit adapters.
    scgt_batch = vehicle_batch_data.get("scgt", {})
    if scgt_batch:
        summary = scgt_batch.get("summary", {})
        games["scgt"]["categories"]["cars"] = {
            "source_veh_files": summary.get("vehicles"),
            "converted_descriptors": summary.get("counts", {}).get("converted"),
            "clean_packages": summary.get("clean_audit"),
            "failed_mesh_members": summary.get("counts", {}).get("failed"),
            "conversion_report": sources.get(f"conversion-reports/vehicles/{VEHICLE_REPORTS['scgt']}"),
        }

    audio_data = read("vehicles/audio_ui_inventory_20261216.json")
    if audio_data is None:
        audio_data = read("vehicles/audio_ui_inventory_20261215.json") or {}
    audio_rows = audio_data if isinstance(audio_data, list) else audio_data.get("families", [])
    for row in audio_rows:
        game_id = FAMILY_TO_GAME.get(row.get("family"))
        if not game_id:
            continue
        games[game_id]["categories"]["audio_config"] = {
            "maps": row.get("aud_maps"), "path_references": row.get("aud_path_refs"),
            "external_references": row.get("aud_external_refs"),
            "validation_warnings": row.get("aud_validation_warnings"),
            "parse_errors": len(row.get("aud_parse_errors", [])),
            "source_report": sources.get("conversion-reports/vehicles/audio_ui_inventory_20261216.json") or sources.get("conversion-reports/vehicles/audio_ui_inventory_20261215.json"),
        }
        games[game_id]["categories"]["audio_media_bank"] = {
            "loose_media_files": row.get("audio_media"),
            "game_sound_media_files": row.get("game_sound_media_files"),
            "sound_archives": row.get("game_sound_archives"),
            "sound_archive_members_scanned": row.get("game_sound_archive_members"),
            "source_report": sources.get("conversion-reports/vehicles/audio_ui_inventory_20261216.json") or sources.get("conversion-reports/vehicles/audio_ui_inventory_20261215.json"),
        }
        games[game_id]["categories"]["ui_menu"] = {
            "ui_files": row.get("game_ui_files", row.get("uidata_files")),
            "recognized_ui_assets": row.get("game_ui_assets"),
            "extension_counts": row.get("game_ui_extensions", {}),
            "source_report": sources.get("conversion-reports/vehicles/audio_ui_inventory_20261216.json") or sources.get("conversion-reports/vehicles/audio_ui_inventory_20261215.json"),
        }

    # The archived media baseline is a complete loose-file walk plus a five
    # archive sample per title. Keep that limitation visible in every row.
    media_data = read("media_gap_20261216.json") or {}
    root_to_game = {root.casefold(): game["id"] for game in catalog["products"]
                    for root in game.get("source_roots", [])}
    root_to_game["race07vanilla"] = "race07"
    media_category_map = {
        "geometry_mesh": ("mesh",),
        "texture_material": ("texture", "shader"),
        "animation_camera": ("animation",),
        "audio_media_bank": ("audio_media", "nascar_audio_pair"),
        "ui_menu": ("ui",),
        "video_presentation": ("video",),
        "configuration_other": ("shape_config", "track_config"),
        "archive_container": ("archive",),
        "other_unclassified": ("other",),
    }
    media_gap_samples: dict[str, dict[str, Any]] = {}
    for row in media_data.get("titles", []):
        root_name = str(row.get("title", ""))
        if root_name.casefold() == "race07vanilla":
            continue  # subset alias; Race07Complete is the family denominator
        game_id = root_to_game.get(root_name.casefold())
        if not game_id:
            continue
        common = {
            "inventory_status": "sampled_archives" if row.get("archives_scanned", 0) < row.get("archives_total", 0) else "complete",
            "loose_files_complete": row.get("loose_files"),
            "archive_containers_total": row.get("archives_total"),
            "archive_containers_scanned": row.get("archives_scanned"),
            "archive_members_sampled": row.get("archive_members"),
            "classification_basis": "file extension only; loose files complete, archive members sampled",
            "source_report": sources.get("conversion-reports/media_gap_20261216.json"),
        }
        counts = row.get("categories", {})
        media_gap_samples[game_id] = {
            **common,
            "category_counts": {
                category: sum(int(counts.get(key, 0) or 0) for key in source_categories)
                for category, source_categories in media_category_map.items()
            },
            "unit_note": "Legacy extension-only aggregate; loose files complete, archive members sampled. Kept separate from the exhaustive exclusive file census.",
        }

    corpora: dict[str, dict[str, Any]] = {}
    if scan_media:
        import media_gap_report
        unique_roots: dict[str, tuple[str, Path]] = {}
        for game in catalog["products"]:
            if game.get("corpus_state") != "present_independent":
                continue
            roots = game.get("source_roots", [])
            if not roots or not game.get("corpus_id"):
                continue
            corpus_key = game.get("content_dedupe_group") or game["corpus_id"]
            unique_roots.setdefault(corpus_key, (game["id"], CORPUS_ROOT / roots[0]))
        for corpus_id, (game_id, root) in sorted(unique_roots.items()):
            if not root.is_dir():
                corpora[corpus_id] = {"owner_game_id": game_id, "root_name": root.name, "inventory_status": "missing_at_scan", "categories": {}, "extensions": {}}
                warnings.append(f"catalogued corpus missing during media scan: {root.name}")
                continue
            row = media_gap_report.scan_title(root, max_archives=None)
            archives_total = int(row.get("archives_total", 0))
            scanned = int(row.get("archives_scanned", 0))
            errors = row.get("archive_errors", [])
            complete = scanned == archives_total and not errors
            corpora[corpus_id] = {
                "owner_game_id": game_id,
                "root_name": root.name,
                "inventory_status": "complete" if complete else "partial",
                "loose_files": row.get("loose_files"),
                "archive_containers_total": archives_total,
                "archive_containers_scanned": scanned,
                "archive_members_scanned": row.get("archive_members"),
                "archive_errors": errors,
                "categories": row.get("categories", {}),
                "extensions": row.get("total_extensions", {}),
            }

    file_inventory = _attach_file_inventory(games, catalog)
    outcome_scopes = _load_outcome_scopes(archive_root)
    return {
        "schema_version": 1,
        "snapshot_date": datetime.now(timezone.utc).date().isoformat(),
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "catalog_game_count": len(catalog.get("products", [])),
        "archive_root_name": archive_root.name,
        "source_reports": sources,
        "games": games,
        "corpora": corpora,
        "warnings": warnings,
        "media_scan_requested": scan_media,
        "media_gap_samples": media_gap_samples,
        **({"file_inventory_snapshot": file_inventory} if file_inventory else {}),
        "physical_outcome_scopes": outcome_scopes,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-root", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--scan-media", action="store_true", help="read all loose files and all archive member names in each independent local corpus")
    parser.add_argument("--dry-run", action="store_true", help="build and summarize without writing the snapshot")
    args = parser.parse_args(argv)
    try:
        snapshot = build_snapshot(args.archive_root, scan_media=args.scan_media)
    except (OSError, ValueError, KeyError) as exc:
        print(f"progress_sync: error: {exc}", file=sys.stderr)
        return 2
    if args.dry_run:
        print(f"snapshot built: {len(snapshot['games'])} games, {len(snapshot['corpora'])} corpora, {len(snapshot['source_reports'])} source reports, {len(snapshot['warnings'])} warnings")
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        tmp = args.output.with_suffix(args.output.suffix + ".tmp")
        tmp.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        tmp.replace(args.output)
        print(f"wrote {args.output}: {len(snapshot['games'])} games, {len(snapshot['corpora'])} corpora, {len(snapshot['source_reports'])} source reports, {len(snapshot['warnings'])} warnings")
    for warning in snapshot["warnings"]:
        print(f"warning: {warning}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
