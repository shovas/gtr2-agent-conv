#!/usr/bin/env python3
"""Report project progress by source game and content category.

The report keeps product scope, source inventory, offline conversion evidence,
and runtime samples separate. It deliberately does not calculate one blended
project-completion percentage.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DEFAULT_CATALOG = ROOT / "progress" / "catalog.json"
DEFAULT_MEASUREMENTS = ROOT / "progress" / "measurements.json"
DEFAULT_LEDGER = ROOT / "progress" / "ledger.json"
DEFAULT_MATURITY = ROOT / "progress" / "conversion_maturity.json"
STATUSES = {"todo", "in_progress", "blocked", "done", "deferred"}
RUNTIME_RESULTS = {"PASS", "FAIL", "BLOCKED", "NOT_RUN", "INCONCLUSIVE"}
NON_AGGREGATE_FIELDS = {
    "inventory_status", "loose_files_complete", "archive_containers_total",
    "archive_containers_scanned", "archive_members_sampled", "source_report",
    "conversion_report", "classification_basis", "unit_note",
    "conversion_status_counts",
}


class ProgressError(ValueError):
    pass


def read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ProgressError(f"cannot read {path}: {exc}") from exc


def load_catalog(path: Path = DEFAULT_CATALOG) -> dict[str, Any]:
    data = read_json(path)
    validate_catalog(data)
    return data


def validate_catalog(data: Any) -> None:
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ProgressError("catalog must be an object with schema_version 1")
    products = data.get("products")
    categories = data.get("category_definitions")
    if not isinstance(products, list) or not isinstance(categories, list):
        raise ProgressError("catalog requires product and category_definitions arrays")
    for label, rows in (("products", products), ("category_definitions", categories)):
        ids: set[str] = set()
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"]:
                raise ProgressError(f"each {label} row needs a non-empty id")
            if row["id"] in ids:
                raise ProgressError(f"duplicate {label} id: {row['id']}")
            ids.add(row["id"])
    if data.get("target", {}).get("id") in {p["id"] for p in products}:
        raise ProgressError("target game must not be counted as a source product")
    for product in products:
        if product.get("product_type") not in {"standalone", "expansion"}:
            raise ProgressError(f"invalid product_type for {product['id']}")
        if product.get("corpus_state") not in {"present_independent", "present_shared", "absent", "unknown"}:
            raise ProgressError(f"invalid corpus_state for {product['id']}")


def load_ledger(path: Path = DEFAULT_LEDGER) -> dict[str, Any]:
    data = read_json(path)
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ProgressError("ledger must be an object with schema_version 1")
    for key in ("updated_at", "items", "runtime_cells"):
        if key not in data:
            raise ProgressError(f"ledger missing {key}")
    for kind in ("items", "runtime_cells"):
        if not isinstance(data[kind], list):
            raise ProgressError(f"ledger {kind} must be an array")
        ids: set[str] = set()
        for row in data[kind]:
            if not isinstance(row, dict) or not isinstance(row.get("id"), str) or row["id"] in ids:
                raise ProgressError(f"ledger {kind} needs unique ids")
            ids.add(row["id"])
    for item in data["items"]:
        if not isinstance(item.get("title"), str) or item.get("status") not in STATUSES:
            raise ProgressError(f"invalid ledger work item {item.get('id')}")
        scope = item.get("scope")
        if scope is not None and (not isinstance(scope, dict) or not isinstance(scope.get("done"), int) or not isinstance(scope.get("total"), int) or scope["total"] <= 0 or not 0 <= scope["done"] <= scope["total"]):
            raise ProgressError(f"invalid scope on ledger work item {item['id']}")
    for cell in data["runtime_cells"]:
        if cell.get("result") not in RUNTIME_RESULTS or not cell.get("simulator") or not cell.get("kind"):
            raise ProgressError(f"invalid runtime cell {cell.get('id')}")
        if cell["result"] in {"PASS", "FAIL", "INCONCLUSIVE"} and not cell.get("evidence"):
            raise ProgressError(f"runtime result needs evidence: {cell['id']}")
    return data


def validate_file_inventory_snapshot(data: dict[str, Any]) -> None:
    snapshot = data.get("file_inventory_snapshot")
    if snapshot is None:
        return
    if not isinstance(snapshot, dict):
        raise ProgressError("file_inventory_snapshot must be an object")
    rows = snapshot.get("rows")
    counts = snapshot.get("primary_category_counts")
    directories = snapshot.get("non_file_directory_entries", 0)
    if not isinstance(rows, int) or isinstance(rows, bool) or rows < 0:
        raise ProgressError("file inventory rows must be a non-negative integer")
    if not isinstance(directories, int) or isinstance(directories, bool) or directories < 0:
        raise ProgressError("file inventory directory-entry count must be a non-negative integer")
    if not isinstance(counts, dict) or any(
        not isinstance(key, str) or not isinstance(value, int)
        or isinstance(value, bool) or value < 0 for key, value in counts.items()
    ):
        raise ProgressError("file inventory category counts must be non-negative integers")
    source_report = snapshot.get("source_report")
    if not isinstance(source_report, dict) or not isinstance(source_report.get("path"), str) or not source_report["path"]:
        raise ProgressError("file inventory snapshot needs a source report path")
    for label, value in (("source report", source_report.get("sha256")),
                         ("classification rules", snapshot.get("rules_sha256"))):
        if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{64}", value) is None:
            raise ProgressError(f"file inventory {label} needs a lowercase SHA-256")
    generated_at = snapshot.get("source_generated_at")
    if not isinstance(generated_at, str):
        raise ProgressError("file inventory snapshot needs source_generated_at")
    try:
        datetime.fromisoformat(generated_at.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ProgressError("file inventory source_generated_at must be ISO-8601") from exc
    status = snapshot.get("status")
    if status not in {"classified", "classified_with_unresolved"}:
        raise ProgressError("file inventory status must be classified or classified_with_unresolved")
    has_unclassified = counts.get("other_unclassified", 0) > 0
    if (status == "classified_with_unresolved") != has_unclassified:
        raise ProgressError("file inventory status disagrees with unclassified-record count")
    count_total = sum(counts.values())
    directory_category_count = counts.get("non_file_directory_entry")
    if directory_category_count is not None and directory_category_count != directories:
        raise ProgressError("file inventory directory-entry counts disagree")
    if directory_category_count is None:
        count_total += directories
    if count_total != rows:
        raise ProgressError(
            f"file inventory count conservation failed: categories/directory entries "
            f"total {count_total}, census rows {rows}"
        )
    for product_id, product in data.get("games", {}).items():
        if not isinstance(product, dict) or not isinstance(product.get("categories", {}), dict):
            raise ProgressError(f"invalid measurement categories for {product_id}")
        for category_id, row in product.get("categories", {}).items():
            if not isinstance(row, dict) or "inventory_file_records" not in row:
                continue
            count = row["inventory_file_records"]
            if not isinstance(count, int) or isinstance(count, bool) or count < 0:
                raise ProgressError(
                    f"inventory file records for {product_id}/{category_id} must be a non-negative integer"
                )
            applicability = row.get("inventory_applicability")
            expected = "applicable" if count > 0 else "unknown"
            if applicability != expected:
                raise ProgressError(
                    f"inventory applicability for {product_id}/{category_id} must be {expected}"
                )
            if expected == "unknown" and not (
                isinstance(row.get("applicability_note"), str)
                and row["applicability_note"].strip()
            ):
                raise ProgressError(
                    f"unknown inventory applicability for {product_id}/{category_id} needs a reason"
                )
            partition = row.get("conversion_status_counts")
            if not isinstance(partition, dict) or any(
                not isinstance(key, str) or not isinstance(value, int)
                or isinstance(value, bool) or value < 0
                for key, value in partition.items()
            ) or sum(partition.values()) != count:
                raise ProgressError(
                    f"conversion status partition for {product_id}/{category_id} must sum to {count}"
                )
            if row.get("conversion_assessment_status") != "not_assessed" or (
                partition != ({"not_assessed": count} if count else {})
            ):
                raise ProgressError(
                    f"not-assessed conversion partition for {product_id}/{category_id} disagrees with denominator"
                )


def physical_category_progress(snapshot: dict[str, Any], catalog: dict[str, Any],
                               category_filter: str | None = None,
                               outcome_scopes: list[dict[str, Any]] | None = None) -> dict[str, dict[str, Any]]:
    """Expose only assessment evidence that exactly covers a root/category census."""
    counts = snapshot.get("primary_category_counts", {})
    root_counts = snapshot.get("source_root_category_counts", {})
    outcome_scopes = outcome_scopes or []
    result: dict[str, dict[str, Any]] = {}
    for definition in catalog["category_definitions"]:
        category_id = definition["id"]
        if definition.get("inventory_view") != "physical_file_records":
            continue
        if category_filter is not None and category_id != category_filter:
            continue
        records = int(counts.get(category_id, 0))
        exact_by_root: dict[str, dict[str, Any]] = {}
        for scope in outcome_scopes:
            root_id = scope.get("root_id")
            summary = scope.get("summary", {})
            if not root_id or int(root_counts.get(root_id, {}).get(category_id, 0)) <= 0:
                continue
            root_records = int(root_counts[root_id][category_id])
            denominator = int(scope.get("scope", {}).get("denominator_records", -1))
            if (scope.get("category") != category_id
                    or int(summary.get("records", -1)) != root_records
                    or denominator != root_records):
                continue
            prior = exact_by_root.get(root_id)
            if prior is not None and prior.get("summary") != summary:
                raise ProgressError(
                    f"conflicting exact outcome scopes for {root_id}/{category_id}"
                )
            exact_by_root[root_id] = scope
        assessed = sum(int(scope["summary"].get("assessed_records", 0))
                       for scope in exact_by_root.values())
        covered_records = sum(int(root_counts[root_id][category_id]) for root_id in exact_by_root)
        result[category_id] = {
            "records": records,
            "assessed_records": assessed,
            "assessment_percent": round(100 * assessed / records, 2) if records else None,
            "exact_scope_roots": sorted(exact_by_root),
            "exact_scope_records": covered_records,
            "verified_complete_records": None,
            "verified_completion_percent": None,
            "conversion_status": "not_measured" if records else "no_records",
        }
    return result


def load_measurements(path: Path = DEFAULT_MEASUREMENTS) -> dict[str, Any]:
    data = read_json(path)
    if not isinstance(data, dict) or data.get("schema_version") != 1 or not isinstance(data.get("games"), dict):
        raise ProgressError("measurement snapshot must have schema_version 1 and games object")
    validate_file_inventory_snapshot(data)
    return data


def load_maturity(path: Path = DEFAULT_MATURITY, catalog: dict[str, Any] | None = None) -> dict[str, Any]:
    data = read_json(path)
    if not isinstance(data, dict) or data.get("schema_version") != 1 or not isinstance(data.get("products"), dict):
        raise ProgressError("conversion maturity must have schema_version 1 and products object")
    policy = data.get("scoring_policy", {})
    if policy.get("categories") != ["tracks", "cars"] or not isinstance(policy.get("level_percent"), dict):
        raise ProgressError("conversion maturity needs the tracks/cars scoring policy")
    if catalog is not None:
        validate_maturity(catalog, data)
    return data


def validate_maturity(catalog: dict[str, Any], data: dict[str, Any]) -> None:
    product_ids = {p["id"] for p in catalog["products"]}
    rows = data["products"]
    if set(rows) != product_ids:
        missing, extra = sorted(product_ids - set(rows)), sorted(set(rows) - product_ids)
        raise ProgressError(f"conversion maturity product mismatch; missing={missing}, extra={extra}")
    for product_id, row in rows.items():
        if not isinstance(row, dict):
            raise ProgressError(f"invalid maturity row for {product_id}")
        if "inherits" in row:
            if row["inherits"] not in product_ids or row["inherits"] == product_id:
                raise ProgressError(f"invalid maturity inheritance for {product_id}")
            continue
        if set(row) != {"tracks", "cars"}:
            raise ProgressError(f"maturity row for {product_id} must define tracks and cars")
        for category, cell in row.items():
            if not isinstance(cell, dict) or cell.get("level") not in range(7) or ("partial" in cell and not isinstance(cell["partial"], bool)):
                raise ProgressError(f"invalid {category} maturity for {product_id}")


def game_conversion_scores(catalog: dict[str, Any], maturity: dict[str, Any]) -> dict[str, dict[str, Any]]:
    levels = {int(level): percent for level, percent in maturity["scoring_policy"]["level_percent"].items()}
    rows = maturity["products"]

    def resolve(product_id: str, seen: set[str] | None = None) -> dict[str, int]:
        seen = set() if seen is None else seen
        if product_id in seen:
            raise ProgressError(f"maturity inheritance cycle at {product_id}")
        row = rows[product_id]
        if "inherits" in row:
            seen.add(product_id)
            return resolve(row["inherits"], seen)
        category_scores: dict[str, int] = {}
        for category in maturity["scoring_policy"]["categories"]:
            cell = row[category]
            level = cell["level"]
            percent = levels.get(min(level, 4), 0)
            if level == 4 and cell.get("partial"):
                percent = maturity["scoring_policy"]["partial_level_4_percent"]
            category_scores[category] = percent
        return category_scores

    result = {}
    for product in catalog["products"]:
        categories = resolve(product["id"])
        total = round(sum(categories.values()) / len(categories), 2)
        result[product["id"]] = {"categories": categories, "percent": total, "complete": total == 100}
    return result


def project_progress_summary(catalog: dict[str, Any], maturity: dict[str, Any]) -> dict[str, Any]:
    scores = game_conversion_scores(catalog, maturity)
    total = len(scores)
    complete = sum(row["complete"] for row in scores.values())
    bins = [("100%", 100, 100), ("75–99%", 75, 99.999), ("50–74%", 50, 74.999),
            ("25–49%", 25, 49.999), ("1–24%", 0.001, 24.999), ("0%", 0, 0)]
    groups = {}
    for label, low, high in bins:
        ids = [game_id for game_id, row in scores.items() if low <= row["percent"] <= high]
        groups[label] = {"count": len(ids), "products": ids}
    return {"complete_products": complete, "total_products": total,
            "complete_percent": round(100 * complete / total, 2) if total else 0,
            "bins": groups, "games": scores}


def category_summary(catalog: dict[str, Any], measurements: dict[str, Any], category: str) -> dict[str, Any]:
    products = catalog["products"]
    found = [(p, measurements.get("games", {}).get(p["id"], {}).get("categories", {}).get(category)) for p in products]
    measured = [(p, m) for p, m in found if isinstance(m, dict)]
    # Only comparable integer fields are aggregated. Different fields retain
    # their explicit units and are never added together.
    fields: dict[str, dict[str, int]] = {}
    for _product, row in measured:
        for key, value in row.items():
            if key not in NON_AGGREGATE_FIELDS and isinstance(value, int) and not isinstance(value, bool):
                fields.setdefault(key, {"games_reported": 0, "total": 0})
                fields[key]["games_reported"] += 1
                fields[key]["total"] += value
    sampled = sum(row.get("inventory_status") == "sampled_archives" for _, row in measured)
    conversion_ratio = None
    if category == "cars":
        # Aggregate only explicitly typed descriptor batches. Specialized
        # F1 2000 reports also use .VEH descriptor counts; a zero conversion
        # count is valid in either descriptor schema. .car-native and unknown
        # schemas never enter the numerator or denominator.
        comp_seen = 0
        comp_conv = 0
        comp_games = 0
        excl_car_native: list[str] = []
        excl_no_denom: list[str] = []
        for product, row in measured:
            seen = row.get("batch_descriptors_seen")
            conv = row.get("converted_descriptors")
            rk = row.get("report_kind")
            if rk == "vehicle_batch_car_native":
                excl_car_native.append(product["id"])
            elif (rk in {"vehicle_batch_veh", "specialized_vehicle_batch"}
                    and isinstance(seen, int) and seen > 0
                    and isinstance(conv, int) and not isinstance(conv, bool)):
                comp_seen += seen
                comp_conv += conv
                comp_games += 1
            elif seen or conv:
                excl_no_denom.append(product["id"])
        excluded = sorted(excl_car_native + excl_no_denom)
        if comp_seen > 0:
            conversion_ratio = {
                "converted": comp_conv,
                "seen": comp_seen,
                "percent": round(comp_conv * 100 / comp_seen, 2),
                "games_reporting": comp_games,
                "excluded_incompatible_schema": excluded,
                "excluded_car_native": sorted(excl_car_native),
                "excluded_no_denominator": sorted(excl_no_denom),
            }
    return {"products_in_scope": len(products), "products_with_measurement": len(measured), "products_unknown": len(products) - len(measured), "sampled_archive_products": sampled, "fields": fields, "batch_conversion_ratio": conversion_ratio}


def runtime_summary(ledger: dict[str, Any]) -> dict[str, int]:
    return dict(Counter(cell["result"] for cell in ledger["runtime_cells"]))


def render_markdown(catalog: dict[str, Any], measurements: dict[str, Any], ledger: dict[str, Any], game_filter: str | None = None, category_filter: str | None = None, maturity: dict[str, Any] | None = None) -> str:
    lines = ["# Project progress report", ""]
    for line in render_text(catalog, measurements, ledger, game_filter, category_filter, maturity).splitlines():
        if line == "BIN DETAILS":
            lines.append("## Completion bins")
        elif line == "CONVERSION PROGRESS BY GAME":
            lines.append("## Conversion progress by game")
        elif line == "CATEGORY COVERAGE":
            lines.append("## Category coverage")
        elif line == "PHYSICAL FILE CENSUS":
            lines.append("## Physical file census")
        elif line == "GAME DETAIL":
            lines.append("## Game detail")
        elif line == "WORK TRACKER":
            lines.append("## Work tracker")
        elif line.startswith("RUNTIME SAMPLE"):
            lines.append("## " + line.title())
        elif re.match(r"^.+ \[[a-z0-9_]+\] — .+$", line):
            lines.append("### " + line)
        else:
            lines.append(line)
    return "\n".join(lines)


def render_text(catalog: dict[str, Any], measurements: dict[str, Any], ledger: dict[str, Any], game_filter: str | None = None, category_filter: str | None = None, maturity: dict[str, Any] | None = None) -> str:
    maturity = maturity or load_maturity(catalog=catalog)
    progress = project_progress_summary(catalog, maturity)
    game_scores = progress["games"]
    products = catalog["products"]
    if game_filter:
        matches = [p for p in products if p["id"] == game_filter or p["title"].casefold() == game_filter.casefold()]
        if not matches:
            raise ProgressError(f"unknown game id/title: {game_filter}")
        products = matches
    all_defs = catalog["category_definitions"]
    defs = [c for c in all_defs if category_filter is None or c["id"] == category_filter]
    if category_filter and not defs:
        raise ProgressError(f"unknown category id: {category_filter}")
    types = Counter(p["product_type"] for p in catalog["products"])
    states = Counter(p["corpus_state"] for p in catalog["products"])
    lines = [
        f"Project progress snapshot: {measurements.get('snapshot_date', 'date unknown')}",
        f"Scope: {len(catalog['products'])} identified source products (GTR2 excluded; scope open-ended): {types['standalone']} standalone, {types['expansion']} expansions.",
        "Corpus availability: " + ", ".join(f"{states[k]} {k.replace('_', ' ')}" for k in ("present_independent", "present_shared", "absent", "unknown") if states[k]) + ".",
        f"Complete-conversion proxy: {progress['complete_products']}/{progress['total_products']} products ({progress['complete_percent']:.2f}%).",
        "Proxy definition: equal-weight tracks and cars; 100% means both categories are Level 4 in the conversion matrix. Runtime playability and minor assets are outside this first score.",
        "Completion bins (product count): " + "; ".join(f"{label}: {group['count']}" for label, group in progress["bins"].items()),
        "",
        "BIN DETAILS",
    ]
    for label, group in progress["bins"].items():
        titles = [next(p["title"] for p in catalog["products"] if p["id"] == game_id) for game_id in group["products"]]
        lines.append(f"- {label}: " + (", ".join(titles) if titles else "none"))
    lines += [
        "",
        "CONVERSION PROGRESS BY GAME",
    ]
    for product in products:
        score = game_scores[product["id"]]
        lines.append(f"- {product['title']} [{product['id']}]: {score['percent']:.2f}% (tracks {score['categories']['tracks']}%, cars {score['categories']['cars']}%).")
    inventory_snapshot = measurements.get("file_inventory_snapshot")
    if inventory_snapshot:
        lines += ["", "PHYSICAL FILE CENSUS"]
        lines.append(
            f"  {inventory_snapshot.get('rows', 0)} census records; status {inventory_snapshot.get('status', 'unknown')}; "
            f"{inventory_snapshot.get('non_file_directory_entries', 0)} archive directory entries are separate from files."
        )
        category_progress = physical_category_progress(
            inventory_snapshot, catalog, category_filter,
            measurements.get("physical_outcome_scopes", []),
        )
        lines += [
            "  | Category | Records | Assessed | Assessment % | Verified completion % |",
            "  |---|---:|---:|---:|---:|",
        ]
        for category_id, progress_row in category_progress.items():
            records = progress_row["records"]
            assessment_percent = progress_row["assessment_percent"]
            lines.append(
                f"  | {category_id} | {records} | {progress_row['assessed_records']} | "
                f"{'—' if assessment_percent is None else f'{assessment_percent:.2f}%'} | "
                f"{'Not measured' if records else '—'} |"
            )
        lines.append(
            "  Assessment % is the share of physical records with a linked conversion outcome. "
            "Verified completion stays not measured until category-specific outcomes are joined; "
            "unassessed records are not counted as conversion failures."
        )
        unclassified = inventory_snapshot.get("primary_category_counts", {}).get("other_unclassified", 0)
        if unclassified:
            lines.append(f"  Inventory debt: {unclassified} physical records remain other/unclassified; inspect the dated census before extending rules.")
        lines.append("  Per-product category rows may reuse shared roots; do not sum them as unique project-wide files.")
    outcome_scopes = [row for row in measurements.get("physical_outcome_scopes", [])
                      if (category_filter is None or row.get("category") == category_filter)
                      and (not game_filter or any(
                          product["id"] in row.get("product_ids", []) for product in products
                      ))]
    if outcome_scopes:
        lines += ["", "SCOPED PHYSICAL OUTCOME EVIDENCE"]
        for row in outcome_scopes:
            summary = row["summary"]
            scope = row["scope"]
            archive_paths = scope.get("archive_relative_paths", [])
            loose_paths = scope.get("loose_relative_paths", [])
            if scope.get("archive_relative_path"):
                scope_label = scope["archive_relative_path"]
            elif len(archive_paths) == 1:
                scope_label = archive_paths[0]
            elif archive_paths:
                scope_label = f"{len(archive_paths)} archives"
            elif loose_paths:
                scope_label = f"{len(loose_paths)} loose files"
            else:
                scope_label = "scope unknown"
            if loose_paths and archive_paths:
                scope_label += f" + {len(loose_paths)} loose files"
            lines.append(
                f"- {row['root_id']} :: {scope_label} "
                f"[{row['category']}, {row['gate']}]: "
                f"assessed {summary['assessed_records']}/{summary['records']} "
                f"({summary['assessment_coverage_percent']}%); complete "
                f"{summary['complete_applicable_records']}/{summary['applicable_assessed_records']} "
                f"({summary['completion_percent']}%). Scope only; excluded from global census totals."
            )
    media_samples = measurements.get("media_gap_samples", {})
    if media_samples:
        selected_samples = {
            product["id"]: media_samples[product["id"]]
            for product in products if product["id"] in media_samples
        }
        if selected_samples:
            lines += ["", "LEGACY SAMPLED MEDIA-GAP EVIDENCE"]
            lines.append(
                f"  Separate extension-only snapshot: {len(selected_samples)} selected product rows; "
                "not added to the exclusive physical census."
            )
            for product in products:
                sample = selected_samples.get(product["id"])
                if not sample:
                    continue
                categories = sample.get("category_counts", {})
                if category_filter:
                    categories = {category_filter: categories[category_filter]} if category_filter in categories else {}
                values = ", ".join(f"{key}={value}" for key, value in categories.items()) or "no matching legacy class"
                lines.append(
                    f"  {product['title']}: {values}; archives "
                    f"{sample.get('archive_containers_scanned', '?')}/"
                    f"{sample.get('archive_containers_total', '?')}, "
                    f"{sample.get('archive_members_sampled', '?')} members sampled."
                )
    lines += ["", "CATEGORY COVERAGE"]
    for definition in defs:
        summary = category_summary(catalog, measurements, definition["id"])
        values = ", ".join(f"{field}={v['total']} ({v['games_reported']}/{summary['products_in_scope']} products report it)" for field, v in summary["fields"].items())
        sample_note = f" Archive-member evidence is sampled for {summary['sampled_archive_products']} products." if summary["sampled_archive_products"] else ""
        lines.append(f"- {definition['label']}: measured for {summary['products_with_measurement']}/{summary['products_in_scope']} products; {values or 'no comparable counts yet'}. Named fields retain their own units.{sample_note}")
        ratio = summary.get("batch_conversion_ratio")
        if ratio:
            parts: list[str] = []
            ecn = ratio.get("excluded_car_native") or []
            end = ratio.get("excluded_no_denominator") or []
            if ecn:
                parts.append(f"{len(ecn)} legacy .car-native: " + ", ".join(ecn))
            if end:
                parts.append(f"{len(end)} missing-denominator: " + ", ".join(end))
            excl_note = f"; excluded {'; '.join(parts)}" if parts else ""
            lines.append(
                f"  Batch descriptor conversion: {ratio['converted']}/{ratio['seen']} "
                f"({ratio['percent']:.2f}%) across {ratio['games_reporting']} comparable .veh reporting products"
                f"{excl_note}; this is the archived batch subset, not whole-project completion."
            )
    lines += ["", "GAME DETAIL"]
    detail_defs = defs if category_filter or game_filter else [c for c in defs if c.get("major")]
    for product in products:
        data = measurements.get("games", {}).get(product["id"], {})
        lines.append(f"\n{product['title']} [{product['id']}] — {product['product_type']}; corpus {product['corpus_state']}")
        score = game_scores[product["id"]]
        lines.append(f"  Conversion progress proxy: {score['percent']:.2f}% (tracks {score['categories']['tracks']}%, cars {score['categories']['cars']}%).")
        cats = data.get("categories", {})
        for definition in detail_defs:
            cid = definition["id"]
            row = cats.get(cid)
            if not row:
                lines.append(f"  {definition['label']}: unknown / not measured")
                continue
            vals = [f"{k.replace('_', ' ')} {v}" for k, v in row.items() if isinstance(v, (int, float)) and not isinstance(v, bool)]
            lines.append(f"  {definition['label']}: " + (", ".join(vals) if vals else "reported; counts unavailable"))
            if cid == "cars" and row.get("batch_descriptors_seen") is not None and row.get("converted_descriptors") is not None and row["batch_descriptors_seen"]:
                pct = 100 * row["converted_descriptors"] / row["batch_descriptors_seen"]
                lines.append(f"    Batch descriptor conversion: {row['converted_descriptors']}/{row['batch_descriptors_seen']} ({pct:.2f}%).")
            if row.get("inventory_status") == "sampled_archives":
                lines.append(f"    Inventory status: {row['inventory_status']} — {row.get('classification_basis', 'see source report')}; archives {row.get('archive_containers_scanned', '?')}/{row.get('archive_containers_total', '?')}, {row.get('archive_members_sampled', '?')} members sampled.")
            elif row.get("inventory_status"):
                basis = row.get("source_inventory_basis")
                detail = f" — {basis}" if basis else ""
                lines.append(f"    Inventory status: {row['inventory_status']}{detail}.")
            if row.get("inventory_file_records") is not None:
                unit = row.get("inventory_unit", "physical file record")
                roots = row.get("source_roots", [])
                shared = row.get("shared_source_roots", [])
                root_detail = f"; source roots {', '.join(roots)}" if roots else ""
                shared_detail = f"; shared roots reused: {', '.join(shared)}" if shared else ""
                lines.append(f"    Inventory unit: {unit}{root_detail}{shared_detail}.")
                applicability = row.get("inventory_applicability")
                if applicability == "unknown":
                    lines.append(f"    Inventory applicability: unknown — {row.get('applicability_note')}.")
                elif applicability == "applicable":
                    lines.append("    Inventory applicability: applicable; source records were observed.")
                partition = row.get("conversion_status_counts", {})
                if partition:
                    lines.append(
                        "    Conversion assessment: " + ", ".join(
                            f"{state} {count}" for state, count in sorted(partition.items())
                        ) + f" ({row.get('conversion_status_unit', 'source records')})."
                    )
            if cid == "tracks":
                lines.append("    Mesh-member totals are conversion workload/results, not counts of successfully converted layouts.")
        if not detail_defs:
            lines.append("  No category definitions selected.")
    run = runtime_summary(ledger)
    lines += ["", f"RUNTIME SAMPLE (ledger updated {ledger['updated_at']})", "  " + (", ".join(f"{k}={run.get(k, 0)}" for k in sorted(RUNTIME_RESULTS) if run.get(k)) or "no runtime cells"), "  Mixed cars, tracks, and pairs; sampled evidence, not corpus-wide acceptance."]
    resolved = sum(run.get(k, 0) for k in ("PASS", "FAIL", "INCONCLUSIVE"))
    if resolved:
        lines.append(f"  PASS share within these mixed sample cells: {run.get('PASS', 0)}/{resolved} ({100 * run.get('PASS', 0) / resolved:.2f}%).")
    if not game_filter:
        lines += ["", "WORK TRACKER"]
        sc = Counter(i["status"] for i in ledger["items"])
        lines.append(f"  {len(ledger['items'])} items: " + ", ".join(f"{k}={sc[k]}" for k in sorted(STATUSES) if sc[k]))
        for item in ledger["items"]:
            scope = item.get("scope")
            units = f"; {scope['done']}/{scope['total']} {scope.get('unit', 'units')}" if scope else ""
            lines.append(f"  [{item['status']}] {item['title']}{units}")
    if measurements.get("warnings"):
        lines += ["", "Snapshot warnings: " + "; ".join(measurements["warnings"])]
    return "\n".join(lines)


def filtered_measurements(measurements: dict[str, Any], catalog: dict[str, Any],
                         game_filter: str | None, category_filter: str | None) -> dict[str, Any]:
    """Return a filtered per-game/category view while retaining census totals."""
    products = catalog["products"]
    if game_filter:
        products = [p for p in products if p["id"] == game_filter
                    or p["title"].casefold() == game_filter.casefold()]
        if not products:
            raise ProgressError(f"unknown game id/title: {game_filter}")
    if category_filter and not any(
        row["id"] == category_filter for row in catalog["category_definitions"]
    ):
        raise ProgressError(f"unknown category id: {category_filter}")
    result = dict(measurements)
    inventory_snapshot = measurements.get("file_inventory_snapshot")
    if inventory_snapshot:
        result["category_progress"] = physical_category_progress(
            inventory_snapshot, catalog, category_filter,
            measurements.get("physical_outcome_scopes", []),
        )
    result["physical_outcome_scopes"] = [
        row for row in measurements.get("physical_outcome_scopes", [])
        if category_filter is None or row.get("category") == category_filter
        if not game_filter or any(product["id"] in row.get("product_ids", []) for product in products)
    ]
    result["games"] = {}
    for product in products:
        row = measurements.get("games", {}).get(product["id"], {})
        game = dict(row)
        categories = row.get("categories", {})
        game["categories"] = (
            {category_filter: categories[category_filter]}
            if category_filter and category_filter in categories
            else {} if category_filter else dict(categories)
        )
        result["games"][product["id"]] = game
    samples = measurements.get("media_gap_samples", {})
    if game_filter:
        product_id = products[0]["id"]
        samples = {product_id: samples[product_id]} if product_id in samples else {}
    if category_filter:
        samples = {
            product_id: {
                **row,
                "category_counts": ({category_filter: row["category_counts"][category_filter]}
                                    if category_filter in row.get("category_counts", {}) else {}),
            }
            for product_id, row in samples.items()
        }
    result["media_gap_samples"] = samples
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--measurements", type=Path, default=DEFAULT_MEASUREMENTS)
    parser.add_argument("--ledger", type=Path, default=DEFAULT_LEDGER)
    parser.add_argument("--maturity", type=Path, default=DEFAULT_MATURITY)
    parser.add_argument("--game", help="filter by canonical game id or exact title")
    parser.add_argument("--category", help="filter by category id")
    parser.add_argument("--format", choices=("text", "markdown", "json"), default="text")
    parser.add_argument("--check", action="store_true", help="validate inputs without rendering")
    args = parser.parse_args(argv)
    try:
        catalog = load_catalog(args.catalog)
        measurements = load_measurements(args.measurements)
        ledger = load_ledger(args.ledger)
        maturity = load_maturity(args.maturity, catalog)
        if args.check:
            print(f"progress inputs valid: {len(catalog['products'])} products, {len(measurements['games'])} game rows, {len(ledger['items'])} work items")
            return 0
        if args.format == "json":
            progress = project_progress_summary(catalog, maturity)
            filtered = filtered_measurements(measurements, catalog, args.game, args.category)
            if args.game:
                progress["games"] = {game_id: progress["games"][game_id]
                                      for game_id in filtered["games"]}
            print(json.dumps({"project_progress": progress, "catalog": catalog,
                              "measurements": filtered, "ledger": ledger,
                              "filters": {"game": args.game, "category": args.category}},
                             indent=2, ensure_ascii=False))
        elif args.format == "markdown":
            print(render_markdown(catalog, measurements, ledger, args.game, args.category, maturity))
        else:
            print(render_text(catalog, measurements, ledger, args.game, args.category, maturity))
    except ProgressError as exc:
        print(f"progress_report: error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
