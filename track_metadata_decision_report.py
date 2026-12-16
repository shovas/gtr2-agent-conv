#!/usr/bin/env python3
"""Bounded HAT + track metadata decisions across source track corpora.

Read-only scan of source track titles: classifies shipped layout `.hat` files as
same-layout stock-GTR2 template transfers, AIW/client regeneration cases, or
source-side omission where the source ships no layout HAT. Optionally aggregates
existing track metadata-delta / audit-harness reports into one AIW/GDB/TRK
decision summary.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from corpus_paths import CORPUS_ROOT  # noqa: E402
import hat_safety  # noqa: E402
import media_tool  # noqa: E402
import track_metadata_delta_report as delta_mod  # noqa: E402
from track_source_gap_report import TRACK_ROOTS, _ci_child  # noqa: E402

_LAYOUT_CONFIG_SUFFIXES = (".aiw", ".scn", ".trk")

# Additional converted track titles that are not in track_source_gap_report's
# loose-layout roster but ship HAT/config trees in the reference corpora.
EXTRA_TRACK_ROOTS = {
    "raceroom": ("RaceRoomTheGame", "GameData/Locations"),
    "raceroom2": ("RaceRoomTheGame2", "GameData/Locations"),
    "volvo": ("VolvoTheGame", "GameData/Locations"),
    "bmw": ("BMWM3Challenge", "GameData/Locations"),
}

ALL_TRACK_ROOTS = dict(TRACK_ROOTS)
ALL_TRACK_ROOTS.update(EXTRA_TRACK_ROOTS)


def _resolve_roots(families: list[str]) -> dict[str, Path]:
    roots: dict[str, Path] = {}
    for fam in families:
        title, rel = ALL_TRACK_ROOTS[fam]
        base = CORPUS_ROOT / title
        root = _ci_child(base, rel) if rel else (base if base.is_dir() else None)
        if root is not None:
            roots[fam] = root
    return roots


def _stock_hats(stock_dir: Path) -> dict:
    """Index stock GTR2 HATs by layout signature and name."""
    by_sig: dict[str, list[dict]] = {}
    files = []
    if not stock_dir.is_dir():
        return {"dir": str(stock_dir), "files": [], "by_sig": by_sig,
                "unique_signatures": 0}
    for p in sorted(stock_dir.rglob("*.hat")):
        if not p.is_file():
            continue
        dec = media_tool.hat_decompress(p)
        if dec is None:
            files.append({"name": p.name, "path": str(p),
                          "variant": None, "problems": ["not gzip/decodable"]})
            continue
        payload, info = dec
        sig = media_tool.hat_layout_signature(payload)
        sig_hex = sig.hex() if sig is not None else None
        entry = {
            "name": p.name, "path": str(p), "variant": info["variant"],
            "signature": sig_hex,
            "validate_problems": media_tool.validate_hat(payload),
            "declared_counts": list(media_tool.hat_declared_counts(payload) or []),
            "grid_params": list(media_tool.hat_grid_params(payload) or []),
        }
        files.append(entry)
        if sig is not None and not entry["validate_problems"]:
            by_sig.setdefault(sig_hex, []).append({
                "name": p.name, "path": str(p), "payload": payload})
    return {"dir": str(stock_dir), "files": files, "by_sig": by_sig,
            "unique_signatures": len(by_sig)}


def _layout_dirs(root: Path) -> tuple[set[Path], set[Path]]:
    """Return (config layout dirs, HAT-parent dirs) under a track root."""
    config_dirs: set[Path] = set()
    hat_dirs: set[Path] = set()
    if not root.is_dir():
        return config_dirs, hat_dirs
    for p in root.rglob("*"):
        try:
            is_file = p.is_file()
        except OSError:
            continue
        if not is_file:
            continue
        suffix = p.suffix.lower()
        if suffix in _LAYOUT_CONFIG_SUFFIXES:
            config_dirs.add(p.parent)
        elif suffix == ".hat":
            hat_dirs.add(p.parent)
    return config_dirs, hat_dirs


def scan_hat_decisions(roots: dict[str, Path] | None = None, *,
                       stock_hats_dir: str | Path | None = None,
                       max_height_pairs: int = 12) -> dict:
    """Classify source layout HATs as template-transfer/regeneration/omission."""
    if roots is None:
        roots = _resolve_roots(sorted(ALL_TRACK_ROOTS))
    stock_dir = (Path(stock_hats_dir) if stock_hats_dir is not None else
                 CORPUS_ROOT / "GTR2Steam/GameData/Locations/HAT_Dedicated")
    stock = _stock_hats(stock_dir)
    stock_by_sig = stock["by_sig"]
    height_budget = max(0, int(max_height_pairs))
    height_cache: dict[tuple[str, str], dict | None] = {}
    titles: dict[str, dict] = {}
    total = {"source_hat_files": 0, "valid_source_hats": 0,
             "matched_hats": 0,
             "template_transfer_layouts": 0, "regeneration_layouts": 0,
             "source_side_omission_layouts": 0, "layouts_with_source_hat": 0,
             "height_matches_computed": 0}
    for family, root in roots.items():
        root = Path(root)
        title_entry = {
            "root": str(root), "exists": root.is_dir(),
            "source_hat_files": 0, "layouts_with_source_hat": 0,
            "layouts_total": 0, "source_side_omission_layouts": 0,
            "template_transfer_layouts": 0, "regeneration_layouts": 0,
            "userdata_log_hats": 0, "decisions": [],
            "source_side_omission_samples": [], "hat_variants": {},
        }
        if not root.is_dir():
            titles[family] = title_entry
            continue
        # Runtime caches under UserData/LOG/HAT are not shipped layout data.
        for p in (root, *root.parents):
            cache_dir = p / "UserData" / "LOG" / "HAT"
            if cache_dir.is_dir():
                title_entry["userdata_log_hats"] = sum(
                    1 for h in cache_dir.rglob("*.hat") if h.is_file())
                break
        hats = sorted(p for p in root.rglob("*.hat") if p.is_file())
        config_dirs, hat_dirs = _layout_dirs(root)
        layouts = config_dirs | hat_dirs
        title_entry["layouts_total"] = len(layouts)
        by_layout: dict[Path, list[Path]] = {}
        for hat in hats:
            by_layout.setdefault(hat.parent, []).append(hat)
        title_entry["source_hat_files"] = len(hats)
        title_entry["layouts_with_source_hat"] = len(by_layout)
        total["source_hat_files"] += len(hats)
        total["layouts_with_source_hat"] += len(by_layout)
        omission_dirs = sorted(d for d in config_dirs if d not in by_layout)
        title_entry["source_side_omission_layouts"] = len(omission_dirs)
        title_entry["source_side_omission_samples"] = [
            d.relative_to(root).as_posix() for d in omission_dirs][:20]
        for layout_dir in sorted(by_layout):
            rel_layout = layout_dir.relative_to(root).as_posix()
            hat_entries = []
            matched_stock_names: set[str] = set()
            representative = None
            any_valid = False
            for hp in by_layout[layout_dir]:
                dec = media_tool.hat_decompress(hp)
                if dec is None:
                    hat_entries.append({
                        "file": hp.relative_to(root).as_posix(),
                        "variant": None, "problems": ["not gzip/decodable .hat"],
                        "stock_signature_matches": [],
                    })
                    continue
                payload, info = dec
                title_entry["hat_variants"][info["variant"]] = (
                    title_entry["hat_variants"].get(info["variant"], 0) + 1)
                problems = media_tool.validate_hat(payload)
                sig = media_tool.hat_layout_signature(payload)
                sig_hex = sig.hex() if sig is not None else None
                matches = sorted(m["name"] for m in stock_by_sig.get(sig_hex, []))
                safety = None
                if not problems:
                    any_valid = True
                    metrics = hat_safety.leaf_triangle_metrics(payload)
                    if metrics is not None:
                        safety = {
                            k: metrics[k] for k in (
                                "leaves", "records", "degenerate_leaves",
                                "non_finite_leaves", "needle_leaves",
                                "needle_fraction", "long_edge_gt50",
                                "edge_p50", "edge_p90",
                            ) if k in metrics}
                entry = {
                    "file": hp.relative_to(root).as_posix(),
                    "variant": info["variant"],
                    "compressed_size": info["compressed_size"],
                    "decompressed_size": info["decompressed_size"],
                    "problems": problems,
                    "signature": sig_hex,
                    "declared_counts": list(
                        media_tool.hat_declared_counts(payload) or []),
                    "stock_signature_matches": matches,
                    "safety": safety,
                }
                hat_entries.append(entry)
                if matches and not problems:
                    matched_stock_names.update(matches)
                    total["matched_hats"] += 1
                    if representative is None:
                        representative = (hp, payload, sig_hex, matches)
                if not problems:
                    total["valid_source_hats"] += 1
            height_match = None
            if representative is not None:
                hp, payload, sig_hex, _matches = representative
                stock_choice = stock_by_sig[sig_hex][0]
                cache_key = (str(hp.resolve()), stock_choice["name"])
                if cache_key in height_cache:
                    height_match = height_cache[cache_key]
                elif height_budget > 0:
                    height_budget -= 1
                    total["height_matches_computed"] += 1
                    m = media_tool.hat_height_match(
                        payload, stock_choice["payload"])
                    if m is not None:
                        height_match = {
                            "stock_hat": stock_choice["name"],
                            "match_rate": round(float(m.get("match_rate", 0.0)), 4),
                            "matched": m.get("matched"),
                            "total": m.get("total"),
                            "mean_abs_height_diff": round(
                                float(m.get("mean_abs_height_diff", 0.0)), 5),
                            "shuffled_mean_abs_diff": round(
                                float(m.get("shuffled_control", 0.0)), 5)
                                if isinstance(m.get("shuffled_control"), (int, float))
                                else m.get("shuffled_control"),
                            "enrichment": m.get("enrichment"),
                        }
                    height_cache[cache_key] = height_match
            name_candidates = delta_mod.hat_candidates(layout_dir.name)
            if matched_stock_names:
                classification = "template_transfer"
                reason = ("source HAT layout signature matches stock GTR2 "
                          "same-layout HAT(s)")
                action = ("use the matched stock GTR2 HAT wrapper/template; "
                          "optionally transfer source heights with "
                          "hat_transfer_heights")
                target_stock = sorted(matched_stock_names)
                title_entry["template_transfer_layouts"] += 1
                total["template_transfer_layouts"] += 1
            elif any_valid:
                classification = "regeneration"
                reason = ("source HAT decodes/validates but has no same-layout "
                          "stock GTR2 signature match")
                action = ("omit the source-game HAT cache and regenerate via "
                          "GTR2/AIW; no template transfer without a "
                          "same-layout signature")
                target_stock = []
                title_entry["regeneration_layouts"] += 1
                total["regeneration_layouts"] += 1
            else:
                classification = "regeneration"
                reason = "source HAT is present but undecodable/invalid"
                action = "omit and regenerate; source HAT cannot be transferred"
                target_stock = []
                title_entry["regeneration_layouts"] += 1
                total["regeneration_layouts"] += 1
            title_entry["decisions"].append({
                "layout": rel_layout,
                "layout_kind": ("layout_with_config"
                                if layout_dir in config_dirs else
                                "hat_directory_without_config"),
                "classification": classification,
                "reason": reason,
                "suggested_action": action,
                "source_hats": hat_entries,
                "matched_stock_gtr2_hats": target_stock,
                "stock_name_candidates_unproved": name_candidates,
                "representative_height_match": height_match,
            })
        total["source_side_omission_layouts"] += title_entry[
            "source_side_omission_layouts"]
        titles[family] = title_entry
    return {
        "stock_hat_database": {
            "dir": stock["dir"], "files": len(stock["files"]),
            "unique_signatures": stock["unique_signatures"],
            "names": sorted(f["name"] for f in stock["files"]),
        },
        "titles": titles,
        "summary": total,
    }


def _delta_record(delta: dict, fallback_family: str = "",
                  fallback_name: str = "") -> dict | None:
    if not isinstance(delta, dict):
        return None
    family = delta.get("family") or fallback_family
    name = delta.get("name") or fallback_name
    if not name:
        return None
    unexplained = delta.get("unexplained_drops") or {}
    if not unexplained:
        unexplained = {
            sec: (delta.get(sec) or {}).get("unexplained_dropped", [])
            for sec in ("aiw", "gdb", "trk")
        }

    def _count(value) -> int:
        if isinstance(value, (list, tuple, set, dict)):
            return len(value)
        try:
            return int(value or 0)
        except (TypeError, ValueError):
            return 1

    unexplained_counts = {sec: _count(unexplained.get(sec, []))
                          for sec in ("aiw", "gdb", "trk")}
    aiw = delta.get("aiw") or {}
    gdb = delta.get("gdb") or {}
    trk = delta.get("trk") or {}
    hat = delta.get("hat") or {}
    computed_status = "clean" if not any(unexplained_counts.values()) else "review"
    status = delta.get("status")
    if status not in ("clean", "review"):
        status = computed_status
    return {
        "family": str(family),
        "name": str(name),
        "status": status,
        "unexplained_drops": unexplained_counts,
        "aiw_design_dropped_rfactor_only": _count(
            aiw.get("design_dropped_rfactor_only", [])),
        "source_side_missing_vs_stock": {
            sec: _count((delta.get(sec) or {}).get(
                "missing_vs_stock_same_layout", []))
            for sec in ("aiw", "gdb", "trk")
        },
        "source_side_optional_weather_pit_delta": bool(
            trk.get("scn_schema_dropped_keys")
            or gdb.get("missing_vs_stock_same_layout")),
        "hat": {
            "source_hat_files": hat.get("source_hat_files", []),
            "converted_has_hat": hat.get("converted_has_hat", False),
            "stock_name_candidates_unproved": hat.get(
                "stock_hat_candidates", []),
            "note": hat.get("note"),
        },
    }


def _extract_report_records(path: Path, data, seen: set[str]) -> list[dict]:
    """Extract metadata-delta records from delta or harness report shapes."""
    cases = data.get("cases") if isinstance(data, dict) else None
    if isinstance(cases, list):
        records: list[dict] = []
        for case in cases:
            if not isinstance(case, dict):
                continue
            delta = case.get("metadata_delta")
            if isinstance(delta, dict):
                rec = _delta_record(delta, case.get("family", ""),
                                    case.get("name", ""))
                if rec:
                    records.append(rec)
                continue
            if any(k in case for k in ("aiw", "gdb", "trk")):
                rec = _delta_record(case, case.get("family", ""),
                                    case.get("name", ""))
                if rec:
                    records.append(rec)
                continue
            # Fresh harness aggregate: follow its sibling per-case report.
            report_name = case.get("report")
            if isinstance(report_name, str) and report_name:
                sibling = path.parent / report_name
                if sibling.is_file() and str(sibling.resolve()) not in seen:
                    try:
                        child = json.loads(sibling.read_text())
                    except Exception:
                        continue
                    records.extend(_extract_report_records(
                        sibling, child, seen | {str(sibling.resolve())}))
        return records
    if isinstance(data, dict) and (
            isinstance(data.get("metadata_delta"), dict)
            or any(k in data for k in ("aiw", "gdb", "trk"))):
        delta = data.get("metadata_delta") if isinstance(
            data.get("metadata_delta"), dict) else data
        rec = _delta_record(delta, data.get("family", ""), data.get("name", ""))
        return [rec] if rec else []
    return []


def summarize_delta_reports(paths: list[str | Path]) -> dict:
    """Aggregate cases from archived metadata-delta and harness reports."""
    cases: dict[tuple[str, str], dict] = {}
    sources = []
    for raw in paths:
        path = Path(raw)
        if not path.is_file():
            sources.append({"path": str(path), "exists": False})
            continue
        try:
            data = json.loads(path.read_text())
        except Exception as exc:
            sources.append({"path": str(path), "exists": True,
                            "error": f"{type(exc).__name__}: {exc}"})
            continue
        records = _extract_report_records(
            path, data, {str(path.resolve())})
        sources.append({"path": str(path), "exists": True,
                        "cases": len(records)})
        for rec in records:
            cases[(rec["family"].lower(), rec["name"].lower())] = rec
    values = sorted(cases.values(), key=lambda c: (c["family"], c["name"]))
    return {
        "sources": sources,
        "cases": values,
        "summary": {
            "cases": len(values),
            "clean": sum(1 for c in values if c["status"] == "clean"),
            "review": sum(1 for c in values if c["status"] == "review"),
            "explained_aiw_rfactor_drops": sum(
                c["aiw_design_dropped_rfactor_only"] for c in values),
        },
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--family", action="append", default=[],
                    help="track family from TRACK_ROOTS/EXTRA_TRACK_ROOTS")
    ap.add_argument("--stock-hats", default=None,
                    help="stock GTR2 HAT_Dedicated directory")
    ap.add_argument("--max-height-pairs", type=int, default=12)
    ap.add_argument("--delta-report", action="append", default=[],
                    help="metadata-delta JSON report to aggregate")
    ap.add_argument("--harness-report", action="append", default=[],
                    help="track_audit_harness aggregate/report JSON to aggregate")
    ap.add_argument("--report", default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    families = args.family or sorted(ALL_TRACK_ROOTS)
    for fam in families:
        if fam not in ALL_TRACK_ROOTS:
            ap.error(f"unknown family {fam!r}")
    roots = _resolve_roots(families)
    hats = scan_hat_decisions(
        roots, stock_hats_dir=args.stock_hats,
        max_height_pairs=args.max_height_pairs)
    delta_paths = list(args.delta_report) + list(args.harness_report)
    metadata = summarize_delta_reports(delta_paths) if delta_paths else None
    transfer_layouts = []
    regeneration_layouts = 0
    omission_layouts = 0
    for family, title in hats["titles"].items():
        omission_layouts += title["source_side_omission_layouts"]
        for dec in title["decisions"]:
            if dec["classification"] == "template_transfer":
                transfer_layouts.append({
                    "family": family, "layout": dec["layout"],
                    "stock_gtr2_hats": dec["matched_stock_gtr2_hats"],
                    "height_match": dec.get("representative_height_match"),
                })
            elif dec["classification"] == "regeneration":
                regeneration_layouts += 1
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "scope": ("bounded source HAT decisions + archived track "
                  "metadata-delta aggregation"),
        "hat_decisions": hats,
        "hat_decision_summary": {
            "template_transfer_layouts": len(transfer_layouts),
            "regeneration_layouts": regeneration_layouts,
            "source_side_omission_layouts": omission_layouts,
            "template_transfer_examples": transfer_layouts[:40],
        },
        "metadata_delta": metadata,
    }
    if args.report:
        out = Path(args.report)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    if args.json or not args.report:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(json.dumps({
            "hat_summary": hats["summary"],
            "metadata_delta_summary": (metadata or {}).get("summary"),
        }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
