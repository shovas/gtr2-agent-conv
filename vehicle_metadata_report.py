#!/usr/bin/env python3
"""Audit and install GTR2 vehicle class/driver/talent metadata.

Reads converted/source car descriptors (.car/.veh) for class/team/driver/number
metadata and source driver/talent ``.rcd`` files (JCA-aware; parse/validate via
``simbin_text_tool``). Can install validated ``.rcd`` trees into a target
``Talent`` directory preserving relative subdirectories. Read-only for source
trees; no game data is stored in the repository.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import simbin_text_tool as stt  # noqa: E402
from media_tool import decrypt_jca_text  # noqa: E402

_JCA = b"\x0f\xb1\xff\xff"
_CAR_META_FIELDS = (
    "classes", "category", "team", "driver", "driver1", "number",
    "manufacturer", "engine", "description",
)
_RCD_KEY_RE = re.compile(
    r"(?mi)^\s*([A-Za-z_][\w]*)\s*=\s*([^\r\n]*)")


def _plain_text(data: bytes) -> bytes:
    if data[:4] == _JCA:
        try:
            return decrypt_jca_text(data)
        except Exception:
            return data
    return data


def _parse_car_meta(data: bytes) -> dict[str, str]:
    text = _plain_text(data).decode("latin-1", errors="replace")
    values: dict[str, str] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("//") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip().lower()
        if key in values:
            continue
        values[key] = value.split("//", 1)[0].strip().strip('"')
    return values


def _clean_classes(raw: str) -> list[str]:
    return [part.strip() for part in raw.split(",") if part.strip()]


def audit_car_metadata(root: str | Path) -> dict:
    """Summarize class/team/driver metadata from .car/.veh descriptors."""
    root = Path(root)
    result = {
        "root": str(root), "exists": root.is_dir(),
        "car_files": 0, "veh_files": 0, "parsed": 0,
        "classes": {}, "categories": {}, "teams": {},
        "drivers": {}, "numbers": {},
        "missing_fields": {}, "missing_classes": [],
        "duplicate_numbers": [],
        "rcd_files_in_tree": 0,
    }
    if not root.is_dir():
        return result
    files = sorted(p for p in root.rglob("*") if p.is_file()
                   and p.suffix.lower() in (".car", ".veh"))
    rcds = [p for p in root.rglob("*") if p.is_file()
            and p.suffix.lower() == ".rcd"]
    result["rcd_files_in_tree"] = len(rcds)
    classes: Counter = Counter()
    categories: Counter = Counter()
    teams: Counter = Counter()
    drivers: Counter = Counter()
    numbers: Counter = Counter()
    missing: Counter = Counter()
    missing_class_files = []
    for p in files:
        suffix = p.suffix.lower()
        if suffix == ".car":
            result["car_files"] += 1
        else:
            result["veh_files"] += 1
        try:
            meta = _parse_car_meta(p.read_bytes())
        except Exception:
            continue
        result["parsed"] += 1
        for field in _CAR_META_FIELDS:
            value = meta.get(field, "")
            if not value:
                missing[field] += 1
        cls = _clean_classes(meta.get("classes", ""))
        if cls:
            classes.update(cls)
        else:
            if len(missing_class_files) < 20:
                missing_class_files.append(p.relative_to(root).as_posix())
        cat = meta.get("category", "")
        if cat:
            categories[cat] += 1
        team = meta.get("team", "")
        if team:
            teams[team] += 1
        driver = meta.get("driver") or meta.get("driver1") or ""
        if driver:
            drivers[driver] += 1
        number = meta.get("number", "")
        if number:
            numbers[number] += 1
    result["classes"] = dict(sorted(classes.items()))
    result["categories"] = dict(sorted(categories.items()))
    result["teams"] = dict(sorted(teams.items()))
    result["drivers"] = dict(sorted(drivers.items()))
    result["numbers"] = dict(sorted(numbers.items()))
    result["missing_fields"] = dict(sorted(missing.items()))
    result["missing_classes"] = missing_class_files
    result["duplicate_numbers"] = sorted(
        num for num, count in numbers.items() if count > 1)
    return result


def _rcd_files(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*") if p.is_file()
                  and p.suffix.lower() == ".rcd")


def audit_talent_tree(root: str | Path) -> dict:
    """Parse/validate all .rcd driver/talent files under one source tree."""
    root = Path(root)
    result = {
        "root": str(root), "exists": root.is_dir(),
        "files": 0, "valid": 0, "invalid": 0, "families": {},
        "key_counts": {}, "issues": [], "parse_errors": [],
        "numeric_issues": [],
    }
    if not root.is_dir():
        return result
    families: Counter = Counter()
    keys: Counter = Counter()
    for path in _rcd_files(root):
        result["files"] += 1
        rel = path.relative_to(root).as_posix()
        try:
            data = _plain_text(path.read_bytes())
            info = stt.parse_rcd(data)
        except Exception as exc:
            result["parse_errors"].append(
                {"file": rel, "error": f"{type(exc).__name__}: {exc}"})
            result["invalid"] += 1
            continue
        families[info.family] += 1
        for key in info.values:
            keys[key] += 1
        issues = stt.validate_rcd(info)
        if issues:
            result["invalid"] += 1
            if len(result["issues"]) < 30:
                result["issues"].append({"file": rel, "issues": issues[:5]})
        num_issues = stt.validate_rcd_numeric(data)
        if num_issues:
            if len(result["numeric_issues"]) < 30:
                result["numeric_issues"].append(
                    {"file": rel, "issues": num_issues[:5]})
        if not issues and not num_issues:
            result["valid"] += 1
    result["families"] = dict(sorted(families.items()))
    result["key_counts"] = dict(sorted(keys.items()))
    return result


def install_talent_tree(source_root: str | Path, talent_target: str | Path,
                        *, replace: bool = False) -> dict:
    """Validate and copy a source Talent tree into target ``GameData/Talent``.

    Preserves relative paths. If ``source_root`` itself is named ``Talent``
    (case-insensitive), files are copied directly under ``talent_target``;
    otherwise ``source_root.name`` becomes a subdirectory. Only files that pass
    parse/validation/numeric checks are copied; invalid files are reported and
    skipped rather than guessed.
    """
    source_root = Path(source_root)
    talent_target = Path(talent_target)
    details = audit_talent_tree(source_root)
    if not source_root.is_dir():
        return {"source": str(source_root), "status": "error",
                "error": "source not a directory", "copied": 0,
                "skipped_invalid": 0, "audit": details}
    base = (talent_target if source_root.name.lower() == "talent"
            else talent_target / source_root.name)
    copied = 0
    skipped = []
    for path in _rcd_files(source_root):
        rel = path.relative_to(source_root)
        data = _plain_text(path.read_bytes())
        info = stt.parse_rcd(data)
        problems = stt.validate_rcd(info) + stt.validate_rcd_numeric(data)
        if problems:
            skipped.append({"file": rel.as_posix(), "problems": problems[:5]})
            continue
        dest = base / rel
        if dest.exists() and not replace:
            skipped.append({"file": rel.as_posix(),
                            "problems": ["destination exists"]})
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        copied += 1
    return {
        "source": str(source_root),
        "dest": str(base),
        "status": "installed" if copied or not skipped else "failed",
        "copied": copied,
        "skipped_invalid": len(skipped),
        "skipped": skipped[:20],
        "audit": details,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", nargs="?", help="car package/tree or talent root")
    ap.add_argument("--kind", choices=("auto", "car", "talent"),
                    default="auto")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if not args.root:
        ap.error("provide ROOT")
    root = Path(args.root)
    kind = args.kind
    if kind == "auto":
        kind = ("talent" if any(
            p.suffix.lower() == ".rcd" for p in root.rglob("*")
            if p.is_file()) else "car")
    report = (audit_talent_tree(root) if kind == "talent"
              else audit_car_metadata(root))
    report["kind"] = kind
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        if kind == "talent":
            print(f"talent files={report['files']} valid={report['valid']} "
                  f"invalid={report['invalid']} families={report['families']}")
        else:
            print(f"car files={report['car_files']}/veh={report['veh_files']} "
                  f"classes={len(report['classes'])} "
                  f"drivers={len(report['drivers'])} "
                  f"duplicates={report['duplicate_numbers']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
