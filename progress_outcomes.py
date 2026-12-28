#!/usr/bin/env python3
"""Validate identity-linked physical-file conversion outcome snapshots."""
from __future__ import annotations

from datetime import datetime
import gzip
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any, Iterable


OUTCOMES = {
    "complete", "partial", "source_invalid", "source_missing", "unsupported",
    "blocked", "not_assessed",
}
APPLICABILITY = {"applicable", "not_applicable", "unknown"}
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


class OutcomeValidationError(ValueError):
    """Outcome evidence does not conserve the declared census scope."""


def load_snapshot(
    path: Path,
    census_rows: Iterable[dict[str, Any]],
    *,
    expected_inventory_sha256: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Read and validate a persisted snapshot against the current census hash."""
    try:
        if path.suffix == ".gz":
            with gzip.open(path, "rt", encoding="utf-8") as handle:
                snapshot = json.load(handle)
        else:
            snapshot = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise OutcomeValidationError(f"cannot read outcome snapshot {path}: {exc}") from exc
    summary = validate_snapshot(snapshot, census_rows,
                                expected_inventory_sha256=expected_inventory_sha256)
    return snapshot, summary


def write_snapshot(
    path: Path,
    snapshot: dict[str, Any],
    census_rows: Iterable[dict[str, Any]],
    *,
    expected_inventory_sha256: str,
) -> dict[str, Any]:
    """Validate before atomically persisting a versioned outcome snapshot."""
    summary = validate_snapshot(snapshot, census_rows,
                                expected_inventory_sha256=expected_inventory_sha256)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb", dir=path.parent,
            prefix=f".{path.name}.", suffix=".tmp", delete=False,
        ) as handle:
            temp_path = Path(handle.name)
            payload = (json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
            if path.suffix == ".gz":
                handle.write(gzip.compress(payload, mtime=0))
            else:
                handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, path)
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()
    return summary


def validate_snapshot(
    snapshot: dict[str, Any],
    census_rows: Iterable[dict[str, Any]],
    *,
    expected_inventory_sha256: str,
) -> dict[str, Any]:
    """Validate a versioned, self-describing scope snapshot against its census."""
    if not isinstance(snapshot, dict) or snapshot.get("schema_version") != 1:
        raise OutcomeValidationError("outcome snapshot must be an object with schema_version 1")
    for key in ("root_id", "category", "gate"):
        if not isinstance(snapshot.get(key), str) or not snapshot[key]:
            raise OutcomeValidationError(f"outcome snapshot needs {key}")
    reports = snapshot.get("source_reports")
    if not isinstance(reports, dict):
        raise OutcomeValidationError("outcome snapshot needs source_reports mapping")
    hashes: dict[str, str] = {}
    for path, report in reports.items():
        if not isinstance(report, dict) or report.get("path") != path:
            raise OutcomeValidationError(f"invalid source report entry: {path!r}")
        hashes[path] = report.get("sha256")
    if snapshot.get("inventory_sha256") != expected_inventory_sha256:
        raise OutcomeValidationError("outcome snapshot inventory hash mismatch")
    summary = validate_exact_join(
        census_rows, snapshot.get("outcomes", []),
        expected_root_id=snapshot["root_id"], expected_category=snapshot["category"],
        expected_gate=snapshot["gate"], inventory_sha256=expected_inventory_sha256,
        source_report_hashes=hashes,
        available_target_outputs=snapshot.get("available_target_outputs", []),
        validated_target_outputs=snapshot.get("validated_target_outputs", []),
    )
    scope = snapshot.get("scope")
    if isinstance(scope, dict) and "denominator_records" in scope:
        if scope["denominator_records"] != summary["records"]:
            raise OutcomeValidationError("snapshot scope denominator disagrees with census join")
    return summary


def _required_text(row: dict[str, Any], key: str, label: str) -> str:
    value = row.get(key)
    if not isinstance(value, str) or not value.strip():
        raise OutcomeValidationError(f"{label} needs non-empty {key}")
    return value


def validate_exact_join(
    census_rows: Iterable[dict[str, Any]],
    outcome_rows: Iterable[dict[str, Any]],
    *,
    expected_root_id: str,
    expected_category: str,
    expected_gate: str,
    inventory_sha256: str,
    source_report_hashes: dict[str, str],
    available_target_outputs: Iterable[str] = (),
    validated_target_outputs: Iterable[str] = (),
) -> dict[str, Any]:
    """Validate a complete one-outcome-per-record snapshot and recompute metrics.

    Missing identities are errors: callers must emit an explicit ``not_assessed``
    row to conserve the census denominator. The supplied output sets are the
    independent manifest/readback and category-gate evidence for ``complete``.
    """
    for key, value in (("root", expected_root_id), ("category", expected_category),
                       ("gate", expected_gate)):
        if not isinstance(value, str) or not value.strip():
            raise OutcomeValidationError(f"expected {key} must be non-empty")
    if not isinstance(inventory_sha256, str) or not _SHA256.fullmatch(inventory_sha256):
        raise OutcomeValidationError("inventory_sha256 must be a lowercase SHA-256")
    if not isinstance(source_report_hashes, dict) or any(
        not isinstance(path, str) or not path
        or not isinstance(digest, str) or not _SHA256.fullmatch(digest)
        for path, digest in source_report_hashes.items()
    ):
        raise OutcomeValidationError("source_report_hashes must map paths to lowercase SHA-256 values")

    census_by_id: dict[str, dict[str, Any]] = {}
    for row in census_rows:
        if not isinstance(row, dict):
            raise OutcomeValidationError("census rows must be objects")
        record_id = _required_text(row, "record_id", "census row")
        if record_id in census_by_id:
            raise OutcomeValidationError(f"duplicate census record_id: {record_id}")
        if row.get("root_id") != expected_root_id:
            raise OutcomeValidationError(f"census root mismatch for {record_id}")
        # `file_inventory.py` emits `primary_category`; normalized consumers
        # may already have projected that field to `category`.
        census_category = row.get("category", row.get("primary_category"))
        if census_category != expected_category:
            raise OutcomeValidationError(f"census category mismatch for {record_id}")
        census_by_id[record_id] = row

    def output_set(values: Iterable[str], label: str) -> set[str]:
        rows = list(values)
        if any(not isinstance(value, str) or not value for value in rows):
            raise OutcomeValidationError(f"{label} must contain non-empty strings")
        return set(rows)

    outputs = output_set(available_target_outputs, "available_target_outputs")
    validated_outputs = output_set(validated_target_outputs, "validated_target_outputs")
    joined: dict[str, dict[str, Any]] = {}
    contract_versions: set[int] = set()
    for row in outcome_rows:
        if not isinstance(row, dict):
            raise OutcomeValidationError("outcome rows must be objects")
        record_id = _required_text(row, "record_id", "outcome row")
        if record_id in joined:
            raise OutcomeValidationError(f"duplicate outcome record_id: {record_id}")
        if record_id not in census_by_id:
            raise OutcomeValidationError(f"unknown outcome record_id: {record_id}")
        if row.get("root_id") != expected_root_id:
            raise OutcomeValidationError(f"outcome root mismatch for {record_id}")
        if row.get("category") != expected_category:
            raise OutcomeValidationError(f"outcome category mismatch for {record_id}")
        if row.get("gate") != expected_gate:
            raise OutcomeValidationError(f"outcome gate mismatch for {record_id}")
        if row.get("inventory_sha256") != inventory_sha256:
            raise OutcomeValidationError(f"stale inventory hash for {record_id}")
        outcome = row.get("outcome")
        applicability = row.get("applicability")
        if not isinstance(outcome, str) or outcome not in OUTCOMES:
            raise OutcomeValidationError(f"invalid outcome for {record_id}: {outcome!r}")
        if not isinstance(applicability, str) or applicability not in APPLICABILITY:
            raise OutcomeValidationError(f"invalid applicability for {record_id}: {applicability!r}")
        source_report = _required_text(row, "source_report", f"outcome {record_id}")
        source_parts = source_report.replace("\\", "/").split("/")
        if (source_report.startswith(("/", "\\"))
                or re.match(r"^[A-Za-z]:", source_report)
                or any(part == ".." for part in source_parts)):
            raise OutcomeValidationError(f"source_report must be repository-relative for {record_id}")
        source_hash = row.get("source_report_sha256")
        if not isinstance(source_hash, str) or not _SHA256.fullmatch(source_hash):
            raise OutcomeValidationError(f"invalid source report hash for {record_id}")
        if source_report_hashes.get(source_report) != source_hash:
            raise OutcomeValidationError(f"stale or unknown source report hash for {record_id}")
        timestamp = _required_text(row, "report_timestamp", f"outcome {record_id}")
        try:
            parsed_timestamp = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        except ValueError as exc:
            raise OutcomeValidationError(f"invalid report timestamp for {record_id}") from exc
        if parsed_timestamp.tzinfo is None:
            raise OutcomeValidationError(f"report timestamp needs timezone for {record_id}")
        version = row.get("contract_version")
        if not isinstance(version, int) or isinstance(version, bool) or version < 1:
            raise OutcomeValidationError(f"invalid contract_version for {record_id}")
        contract_versions.add(version)
        target_outputs = row.get("target_outputs", [])
        if not isinstance(target_outputs, list) or any(
            not isinstance(item, str) or not item for item in target_outputs
        ):
            raise OutcomeValidationError(f"invalid target_outputs for {record_id}")
        if len(target_outputs) != len(set(target_outputs)):
            raise OutcomeValidationError(f"duplicate target output for {record_id}")
        if outcome == "complete":
            if applicability != "applicable":
                raise OutcomeValidationError(f"complete outcome is not applicable for {record_id}")
            if not target_outputs:
                raise OutcomeValidationError(f"complete outcome lacks target output for {record_id}")
            missing = set(target_outputs) - outputs
            if missing:
                raise OutcomeValidationError(
                    f"target outputs absent from manifest for {record_id}: {sorted(missing)}")
            unvalidated = set(target_outputs) - validated_outputs
            if unvalidated:
                raise OutcomeValidationError(
                    f"target output gate evidence missing for {record_id}: {sorted(unvalidated)}")
        joined[record_id] = row

    missing_ids = set(census_by_id) - set(joined)
    if missing_ids:
        raise OutcomeValidationError(f"missing outcomes for census records: {sorted(missing_ids)}")
    if len(contract_versions) > 1:
        raise OutcomeValidationError("mixed contract_version values in one snapshot")

    counts = {state: 0 for state in sorted(OUTCOMES)}
    applicable_assessed = 0
    complete_applicable = 0
    for row in joined.values():
        counts[row["outcome"]] += 1
        if row["applicability"] == "applicable" and row["outcome"] != "not_assessed":
            applicable_assessed += 1
            if row["outcome"] == "complete":
                complete_applicable += 1
    total = len(census_by_id)
    assessed = total - counts["not_assessed"]
    return {
        "records": total,
        "assessed_records": assessed,
        "assessment_coverage_percent": round(100 * assessed / total, 2) if total else None,
        "outcome_counts": counts,
        "applicable_assessed_records": applicable_assessed,
        "complete_applicable_records": complete_applicable,
        "completion_percent": (round(100 * complete_applicable / applicable_assessed, 2)
                               if applicable_assessed else None),
    }
