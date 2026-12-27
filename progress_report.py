#!/usr/bin/env python3
"""Validate and summarize the project progress ledger.

Percentages are computed only from explicitly scoped ledger items. This tool
does not infer project completion from prose, runtime samples, or unknown
denominators.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

DEFAULT_LEDGER = Path(__file__).resolve().parent / "progress" / "ledger.json"
STATUSES = {"todo", "in_progress", "blocked", "done", "deferred"}
RUNTIME_RESULTS = {"PASS", "FAIL", "BLOCKED", "NOT_RUN", "INCONCLUSIVE"}


class LedgerError(ValueError):
    pass


def load_ledger(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise LedgerError(f"cannot read ledger {path}: {exc}") from exc
    validate_ledger(data)
    return data


def validate_ledger(data: Any) -> None:
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise LedgerError("ledger must be an object with schema_version 1")
    for key in ("updated_at", "items", "runtime_cells"):
        if key not in data:
            raise LedgerError(f"missing required field: {key}")
    if not isinstance(data["items"], list) or not isinstance(data["runtime_cells"], list):
        raise LedgerError("items and runtime_cells must be arrays")
    _unique_records(data["items"], "items")
    _unique_records(data["runtime_cells"], "runtime_cells")
    for i, item in enumerate(data["items"]):
        where = f"items[{i}]"
        if not isinstance(item.get("title"), str) or not item["title"].strip():
            raise LedgerError(f"{where}.title must be non-empty")
        if item.get("status") not in STATUSES:
            raise LedgerError(f"{where}.status must be one of {sorted(STATUSES)}")
        scope = item.get("scope")
        if scope is not None:
            if not isinstance(scope, dict) or not isinstance(scope.get("done"), int) or isinstance(scope.get("done"), bool) or not isinstance(scope.get("total"), int) or isinstance(scope.get("total"), bool):
                raise LedgerError(f"{where}.scope requires integer done and total")
            if scope["total"] <= 0 or scope["done"] < 0 or scope["done"] > scope["total"]:
                raise LedgerError(f"{where}.scope requires 0 <= done <= total and total > 0")
        _validate_evidence(item.get("evidence", []), where)
    for i, cell in enumerate(data["runtime_cells"]):
        where = f"runtime_cells[{i}]"
        for key in ("simulator", "kind"):
            if not isinstance(cell.get(key), str) or not cell[key].strip():
                raise LedgerError(f"{where}.{key} must be non-empty")
        if cell.get("result") not in RUNTIME_RESULTS:
            raise LedgerError(f"{where}.result must be one of {sorted(RUNTIME_RESULTS)}")
        if cell["result"] in {"PASS", "FAIL", "INCONCLUSIVE"} and not cell.get("evidence"):
            raise LedgerError(f"{where}: {cell['result']} requires evidence")
        _validate_evidence(cell.get("evidence", []), where)


def _unique_records(records: list[Any], name: str) -> None:
    seen: set[str] = set()
    for i, record in enumerate(records):
        if not isinstance(record, dict) or not isinstance(record.get("id"), str) or not record["id"].strip():
            raise LedgerError(f"{name}[{i}] requires a non-empty string id")
        if record["id"] in seen:
            raise LedgerError(f"duplicate {name} id: {record['id']}")
        seen.add(record["id"])


def _validate_evidence(evidence: Any, where: str) -> None:
    if not isinstance(evidence, list) or any(not isinstance(x, str) or not x.strip() for x in evidence):
        raise LedgerError(f"{where}.evidence must be an array of non-empty strings")


def summarize(data: dict[str, Any]) -> dict[str, Any]:
    status_counts = Counter(item["status"] for item in data["items"])
    scoped = [item for item in data["items"] if item.get("scope")]
    grouped_scopes: dict[str, dict[str, int]] = {}
    for item in scoped:
        unit = item["scope"].get("unit", "units")
        group = grouped_scopes.setdefault(unit, {"done": 0, "total": 0, "items": 0})
        group["done"] += item["scope"]["done"]
        group["total"] += item["scope"]["total"]
        group["items"] += 1
    for group in grouped_scopes.values():
        group["percent"] = round(100 * group["done"] / group["total"], 2)
    scope_done = sum(item["scope"]["done"] for item in scoped) if len(grouped_scopes) == 1 else None
    scope_total = sum(item["scope"]["total"] for item in scoped) if len(grouped_scopes) == 1 else None
    comparable_percent = next(iter(grouped_scopes.values()))["percent"] if len(grouped_scopes) == 1 else None
    result_counts = Counter(cell["result"] for cell in data["runtime_cells"])
    resolved_runtime_count = sum(result_counts[s] for s in ("PASS", "FAIL", "INCONCLUSIVE"))
    return {
        "updated_at": data["updated_at"],
        "item_count": len(data["items"]),
        "item_status_counts": {s: status_counts[s] for s in sorted(STATUSES)},
        "scoped_item_count": len(scoped),
        "scoped_units_done": scope_done,
        "scoped_units_total": scope_total,
        "scoped_units_percent": comparable_percent,
        "scoped_groups": grouped_scopes,
        "runtime_cell_count": len(data["runtime_cells"]),
        "runtime_result_counts": {s: result_counts[s] for s in sorted(RUNTIME_RESULTS)},
        "runtime_resolved_count": resolved_runtime_count,
        "runtime_pass_share_percent": round(100 * result_counts["PASS"] / resolved_runtime_count, 2) if resolved_runtime_count else None,
    }


def render_markdown(data: dict[str, Any]) -> str:
    summary = summarize(data)
    lines = [
        "# Project progress report",
        "",
        f"Ledger updated: **{summary['updated_at']}**",
        "",
        "## Tracked work",
        "",
        f"{summary['item_count']} items: " + ", ".join(
            f"{n} {status.replace('_', ' ')}" for status, n in summary["item_status_counts"].items() if n
        ),
        "Scoped completion by unit: " + "; ".join(
            f"**{group['done']}/{group['total']} {unit} ({group['percent']:.2f}%)** across {group['items']} items"
            for unit, group in summary["scoped_groups"].items()
        ) + "."
        if summary["scoped_groups"] else "Scoped completion: **not measurable** (no explicit item denominators).",
        "",
        "| ID | Work item | Status | Scoped units | Evidence |",
        "|---|---|---|---:|---|",
    ]
    for item in data["items"]:
        scope = item.get("scope")
        units = f"{scope['done']}/{scope['total']} {scope.get('unit', 'units')}" if scope else "unknown"
        evidence = ", ".join(f"`{e}`" for e in item.get("evidence", [])) or "—"
        lines.append(f"| {item['id']} | {item['title']} | {item['status']} | {units} | {evidence} |")
    counts = summary["runtime_result_counts"]
    lines.extend([
        "",
        "## Runtime cells",
        "",
        f"{summary['runtime_cell_count']} tracked cells: " + ", ".join(
            f"{counts[result]} {result}" for result in sorted(RUNTIME_RESULTS) if counts[result]
        ) + ".",
        f"PASS share: **{counts['PASS']}/{summary['runtime_resolved_count']} resolved cells ({summary['runtime_pass_share_percent']:.2f}%)**; mixed car, track, and pair samples, not a corpus-wide rate."
        if summary["runtime_pass_share_percent"] is not None else "PASS share: not measurable (no resolved runtime cells).",
        "Runtime cells are sampled evidence and do not measure corpus-wide acceptance.",
        "",
        "| ID | Simulator | Kind | Latest result | Evidence |",
        "|---|---|---|---|---|",
    ])
    for cell in data["runtime_cells"]:
        evidence = ", ".join(f"`{e}`" for e in cell.get("evidence", [])) or "—"
        lines.append(f"| {cell['id']} | {cell['simulator']} | {cell['kind']} | {cell['result']} | {evidence} |")
    lines.extend(["", "Percentages cover only explicitly scoped ledger units. Missing or uncounted corpus denominators remain unknown; no overall project completion percentage is calculated."])
    return "\n".join(lines)


def render_text(data: dict[str, Any]) -> str:
    report = summarize(data)
    lines = [f"Project progress (ledger {report['updated_at']})", ""]
    lines.append("Work items: " + ", ".join(f"{s}={n}" for s, n in report["item_status_counts"].items()))
    lines.append("Tracked work:")
    for item in data["items"]:
        scope = item.get("scope")
        if scope:
            units = f"{scope['done']}/{scope['total']} {scope.get('unit', 'units')} ({100 * scope['done'] / scope['total']:.2f}%)"
        else:
            units = "scope unknown"
        lines.append(f"  [{item['status']}] {item['id']}: {item['title']} — {units}")
    if not report["scoped_groups"]:
        lines.append("Scoped-unit aggregate: unknown (no explicit denominators); no overall project percentage")
    else:
        lines.append("Scoped progress by unit (not overall project completion):")
        for unit, group in report["scoped_groups"].items():
            lines.append(f"  {group['done']}/{group['total']} {unit} across {group['items']} item(s) ({group['percent']:.2f}%)")
    lines.append("Runtime cells: " + ", ".join(f"{s}={n}" for s, n in report["runtime_result_counts"].items()))
    if report["runtime_pass_share_percent"] is not None:
        lines.append(f"Runtime PASS share: {report['runtime_result_counts']['PASS']}/{report['runtime_resolved_count']} resolved sample cells ({report['runtime_pass_share_percent']:.2f}%); mixed cell types, not corpus-wide")
    lines.append("Runtime smoke sample; not a corpus-wide acceptance percentage.")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=DEFAULT_LEDGER)
    parser.add_argument("--format", choices=("text", "markdown", "json"), default="text")
    parser.add_argument("--check", action="store_true", help="validate ledger and exit without report")
    args = parser.parse_args(argv)
    try:
        data = load_ledger(args.ledger)
    except LedgerError as exc:
        print(f"progress_report: error: {exc}", file=sys.stderr)
        return 2
    if args.check:
        print(f"progress ledger valid: {args.ledger}")
        return 0
    if args.format == "json":
        print(json.dumps({"summary": summarize(data), "items": data["items"], "runtime_cells": data["runtime_cells"]}, indent=2, ensure_ascii=False))
    elif args.format == "markdown":
        print(render_markdown(data))
    else:
        print(render_text(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
