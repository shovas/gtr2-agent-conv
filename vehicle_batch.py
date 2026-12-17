#!/usr/bin/env python3
"""Resumable batch conversion + semantic audit for vehicle families.

Discovers car model roots under a vehicle root (or a named corpus family),
converts each with the shared `convert_car()` pipeline, validates/audits it,
and records a compact resumable manifest/report. By default converted trees
use temporary scratch directories and are discarded after reporting; pass
``--output-dir`` to retain trees.

This produces offline-validated evidence only; runtime load acceptance remains
a separate capable-host task.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

from corpus_paths import CORPUS_ROOT
from race07_vehicle_to_gtr2 import convert_car, validate_output
from vehicle_package_report import audit_vehicle_package

_MAX_JOBS = 4
_MODEL_CONFIG_SUFFIXES = frozenset({
    ".hdv", ".gen", ".ini", ".sfx", ".pm", ".tbc", ".cas", ".inccar",
})
_GENERIC_ROOT_CONFIGS = frozenset({
    "default.sfx", "headphysics.ini", "doublewishbone.pm", "damage.ini",
})
_PIPELINE_FILES = (
    "vehicle_batch.py", "race07_vehicle_to_gtr2.py", "source_vfs.py",
    "config_archive.py", "gsc_exe_tool.py", "vehicle_package_report.py",
    "vehicle_physics_checks.py", "text_convert.py", "gtl_to_gtr2.py",
)

FAMILIES = {
    "rf1": ("RF1Vanilla", "GameData/Vehicles"),
    "gsc": ("GameStockCar", "GameData/Vehicles"),
    "sce": ("StockCarExtreme", "GameData/Vehicles"),
    "ams": ("Automobilista", "GameData/Vehicles"),
    "copa": ("CopaPetrobrasdeMarcas", "Gamedata/Vehicles"),
    "toprace": ("SimuladorTopRace2009", "GameData/Vehicles"),
    "superleague": ("SuperleagueFormula2009", "GameData/Vehicles"),
    "tc2000": ("TC2000", "GameData/Vehicles"),
    "lexus": ("LexusIsfTrackTime", "GameData/Vehicles"),
    "f12000": ("F12000", "SEASON00/Vehicles"),
    "f1cs2000": ("F1CS2000", "SEASON00/Vehicles"),
    "f12001": ("F12001", "Season01/Vehicles"),
    "f12002": ("F12002", "Season02/Vehicles"),
    "f1c": ("F1C", "SeasonData/Vehicles"),
    "nt2003": ("NT2003", "Vehicles"),
    "nt2004": ("NT2004", "Season04/Vehicles"),
    "nsr": ("NascarSimRacing", "GameData/Vehicles"),
    "gtl": ("GTLSteam", "GameData/Teams"),
    "race07": ("Race07Complete", "GameData/Teams"),
    "volvo": ("VolvoTheGame", "GameData/Teams"),
    "bmw": ("BMWM3Challenge", "GameData/Teams"),
    "raceroom": ("RaceRoomTheGame", "GameData/Teams"),
    "raceroom2": ("RaceRoomTheGame2", "GameData/Teams"),
    "gtr1": ("GTR1Vanilla", "GameData/Teams"),
}


def _ci_path(base: Path, relative: str) -> Path | None:
    cur = base
    for part in Path(relative).parts:
        if not cur.is_dir():
            return None
        match = None
        want = part.lower()
        for child in cur.iterdir():
            if child.name.lower() == want:
                match = child
                break
        if match is None:
            return None
        cur = match
    return cur if cur.exists() else None


def family_root(family: str) -> Path:
    """Resolve a named family to its local read-only corpus root."""
    try:
        title, sub = FAMILIES[family]
    except KeyError:
        raise ValueError(f"unknown family {family!r}; choices: "
                         f"{', '.join(sorted(FAMILIES))}")
    title_path = _ci_path(CORPUS_ROOT, title)
    if title_path is None:
        title_path = CORPUS_ROOT / title
    found = _ci_path(title_path, sub)
    return found if found is not None else title_path / sub


def discover(root: str | Path) -> list[dict]:
    """Discover car model roots containing `.veh` or `.car` descriptors.

    A model root is the highest ancestor (below ``root``) directly containing
    config files such as `.hdv/.gen/.ini/.cas/.inccar` while containing one or
    more descriptor files anywhere in its subtree. This handles both flat
    layouts (`Vehicles/rTrainer/All_Teams/*.veh`) and nested class trees
    (`Vehicles/PaceCar/CamaroSS_SC/*.veh`) without treating intermediate
    container directories as cars.
    """
    root = Path(root)
    if not root.is_dir():
        return []
    descriptors = sorted(
        p for p in root.rglob("*")
        if p.is_file() and p.suffix.lower() in (".veh", ".car"))
    seen: dict[str, dict] = {}
    for desc in descriptors:
        cur = desc.parent
        chosen = None
        while True:
            try:
                direct = any(
                    p.is_file()
                    and p.suffix.lower() in _MODEL_CONFIG_SUFFIXES
                    and p.name.lower() not in _GENERIC_ROOT_CONFIGS
                    for p in cur.iterdir())
            except OSError:
                direct = False
            # Shared root-level configs (.gen/.tbc) must not collapse every
            # nested car under the Vehicles root itself; flat roots still
            # fall back to desc.parent below.
            if cur == root:
                direct = False
            if direct:
                chosen = cur
            if cur == root or cur.parent == cur:
                break
            cur = cur.parent
        if chosen is None:
            chosen = desc.parent
        rel = chosen.relative_to(root).as_posix()
        key = rel if rel != "." else chosen.name
        seen[key] = {
            "key": key,
            "name": chosen.name,
            "path": chosen,
        }
    return [seen[key] for key in sorted(seen)]


def _discover_with_overlay(root: Path, overlay_root: Path | None) -> list[dict]:
    """Merge loose model discovery with an extracted config-overlay tree."""
    items = {it["key"]: it for it in discover(root)}
    if overlay_root is None:
        return [items[key] for key in sorted(items)]
    for overlay_item in discover(overlay_root):
        key = overlay_item["key"]
        if key in items:
            continue
        candidate = root / key
        if candidate.is_dir():
            items[key] = {
                "key": key, "name": candidate.name, "path": candidate}
        else:
            # Overlay-only model directory (e.g. config-only pace car): keep
            # the extracted directory as the source fallback.
            items[key] = overlay_item
    return [items[key] for key in sorted(items)]


def _source_stamp(path: Path, embedded_exe: Path | None = None) -> str:
    digest = hashlib.sha256()
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames.sort()
        for name in sorted(filenames):
            p = Path(dirpath) / name
            try:
                st = p.stat()
            except OSError:
                continue
            digest.update(str(p.relative_to(path)).encode("utf-8", "replace"))
            digest.update(b"\0")
            digest.update(f"{st.st_size}:{st.st_mtime_ns}".encode())
            digest.update(b"\n")
    if embedded_exe is not None and embedded_exe.is_file():
        st = embedded_exe.stat()
        digest.update(f"exe:{embedded_exe.name}:{st.st_size}:{st.st_mtime_ns}".encode())
    return digest.hexdigest()


def _pipeline_version() -> str:
    root = Path(__file__).resolve().parent
    digest = hashlib.sha256()
    for name in _PIPELINE_FILES:
        p = root / name
        if p.is_file():
            digest.update(name.encode())
            digest.update(b"\0")
            digest.update(p.read_bytes())
            digest.update(b"\0")
    return digest.hexdigest()


def _atomic_write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    os.replace(tmp, path)


def _compact_report(report: dict) -> dict:
    physics = report.get("physics") or {}
    return {
        "error": report.get("error"),
        "meshes": report.get("meshes", 0),
        "failed_meshes": len(report.get("failed_meshes") or []),
        "failed_archive_members": (
            report.get("failed_archive_members") or [])[:10],
        "archive_members": report.get("archive_members", 0),
        "car_stubs": report.get("car_stubs", 0),
        "veh_converted": report.get("veh_converted", 0),
        "textures": report.get("textures", 0),
        "converted_formats": report.get("converted_formats", {}),
        "main_archive": report.get("main_archive"),
        "unresolved_cas_refs": len(report.get("unresolved_cas_refs") or []),
        "unresolved_mas_refs": len(report.get("unresolved_mas_refs") or []),
        "unresolved_hdc_refs": len(report.get("unresolved_hdc_refs") or []),
        "unresolved_hdc_refs_sample": (
            report.get("unresolved_hdc_refs") or [])[:5],
        "stock_shared_hdc_refs": len(
            report.get("stock_shared_hdc_refs") or []),
        "stock_shared_hdc_refs_sample": (
            report.get("stock_shared_hdc_refs") or [])[:5],
        "unresolved_veh_refs": len(report.get("unresolved_veh_refs") or []),
        "unresolved_veh_refs_sample": (
            report.get("unresolved_veh_refs") or [])[:5],
        "failed_configs": len(report.get("failed_configs") or []),
        "failed_config_details": (report.get("failed_configs") or [])[:10],
        "physics_warnings": [str(w) for w in (physics.get("warnings") or [])],
        "physics_values": physics.get("values") or {},
        "upgrade_hdv_variant_count": len(
            report.get("upgrade_hdv_variants") or []),
        "upgrade_hdv_variants": (report.get("upgrade_hdv_variants") or [])[:10],
        "upgrade_engine_variant_count": len(
            report.get("upgrade_engine_variants") or []),
        "upgrade_engine_variants": (
            report.get("upgrade_engine_variants") or [])[:10],
        "unresolved_upgrade_hdv_count": len(
            report.get("unresolved_upgrade_hdv") or []),
        "unresolved_upgrade_hdv": (
            report.get("unresolved_upgrade_hdv") or [])[:5],
        "unresolved_upgrade_hdv_by_class": (
            report.get("unresolved_upgrade_hdv_by_class") or {}),
        "unresolved_cas_ref_classes": (
            report.get("unresolved_cas_ref_classes") or {}),
        "unresolved_cas_ref_class_samples": (
            report.get("unresolved_cas_ref_class_samples") or {}),
        "dropped_keys": report.get("dropped_keys") or {},
        "dropped_key_provenance": (
            report.get("dropped_key_provenance") or {}),
        "source_overlays": report.get("source_overlays", {}),
    }


_AUDIT_LIST_FIELDS = (
    "missing_car_keys", "missing_car_refs", "missing_mas", "stale_mas",
    "invalid_mas", "external_mas", "unresolved_meshes", "external_meshes",
    "gmt_parse_errors", "unresolved_texture_names",
)
_AUDIT_PROBLEM_FIELDS = (
    "missing_car_keys", "missing_car_refs", "missing_mas", "stale_mas",
    "invalid_mas", "unresolved_meshes", "gmt_parse_errors",
    "physics_parse_errors", "source_compare_differences",
)


def _audit_counts(audit: dict) -> dict:
    """Exact audit issue counts independent of compact-list truncation."""
    physics = audit.get("physics") or {}
    compare = audit.get("source_compare") or {}
    counts = {key: len(audit.get(key) or []) for key in _AUDIT_LIST_FIELDS}
    counts.update({
        "physics_parse_errors": len(physics.get("parse_errors") or []),
        "physics_validation_warnings": len(
            physics.get("validation_warnings") or []),
        "material_warnings": int(audit.get("material_warnings") or 0),
        "texture_refs_sampled": int(audit.get("texture_refs_sampled") or 0),
        "source_compare_differences": len(compare.get("differences") or []),
    })
    return counts


def _compact_audit(audit: dict) -> dict:
    return {
        "problems": _audit_problems(audit),
        "cars": audit.get("cars", 0),
        "cas_files": audit.get("cas_files", 0),
        "local_archives": audit.get("local_archives", 0),
        "archive_members": audit.get("archive_members", 0),
        "gmt_sampled": audit.get("gmt_sampled", 0),
        "counts": _audit_counts(audit),
        "issue_taxonomy": dict(audit.get("issue_taxonomy") or {}),
        "issue_taxonomy_samples": dict(
            audit.get("issue_taxonomy_samples") or {}),
        "gmt_parse_errors": audit.get("gmt_parse_errors", [])[:10],
        "material_warnings": audit.get("material_warnings", 0),
        "texture_refs_sampled": audit.get("texture_refs_sampled", 0),
        "unresolved_texture_names": audit.get(
            "unresolved_texture_names", [])[:10],
        "missing_car_keys": audit.get("missing_car_keys", [])[:10],
        "missing_car_refs": audit.get("missing_car_refs", [])[:10],
        "missing_mas": audit.get("missing_mas", [])[:10],
        "stale_mas": audit.get("stale_mas", [])[:10],
        "invalid_mas": audit.get("invalid_mas", [])[:10],
        "external_mas": audit.get("external_mas", [])[:10],
        "unresolved_meshes": audit.get("unresolved_meshes", [])[:10],
        "external_meshes": audit.get("external_meshes", [])[:10],
        "physics_parse_errors": audit.get("physics", {}).get("parse_errors", [])[:10],
        "physics_validation_warnings": len(
            audit.get("physics", {}).get("validation_warnings", [])),
        "source_compare": audit.get("source_compare"),
    }


def _audit_problems(audit: dict) -> int:
    counts = _audit_counts(audit)
    return sum(counts.get(key, 0) for key in _AUDIT_PROBLEM_FIELDS)


def summarize_audits(results: list[dict]) -> dict:
    """Aggregate compact/full package audits across a batch result list."""
    totals = {key: 0 for key in (
        "cars", "cas_files", "local_archives", "archive_members",
        "gmt_sampled")}
    counts: Counter = Counter()
    taxonomy: Counter = Counter()
    packages = 0
    packages_with_problems = 0
    problems = 0
    compared = 0
    compare_errors = 0
    for result in results:
        audit = result.get("audit") or {}
        if not audit:
            continue
        packages += 1
        pkg_problems = int(audit.get("problems", 0) or 0)
        problems += pkg_problems
        if pkg_problems:
            packages_with_problems += 1
        for key in totals:
            totals[key] += int(audit.get(key, 0) or 0)
        pkg_counts = audit.get("counts")
        if not isinstance(pkg_counts, dict):
            pkg_counts = _audit_counts(audit)
        for key, value in pkg_counts.items():
            counts[key] += int(value or 0)
        for key, value in (audit.get("issue_taxonomy") or {}).items():
            if isinstance(value, (int, float)):
                taxonomy[key] += int(value)
        compare = audit.get("source_compare")
        if isinstance(compare, dict):
            compared += 1
            if compare.get("error"):
                compare_errors += 1
    return {
        "packages": packages,
        "packages_with_problems": packages_with_problems,
        "problems": problems,
        **totals,
        "counts": dict(sorted(counts.items())),
        "source_compare": {
            "compared": compared,
            "errors": compare_errors,
            "differences": counts.get("source_compare_differences", 0),
        },
        "issue_taxonomy": dict(sorted(taxonomy.items())),
    }


def _convert_item(item: dict, *, content_root: str | None,
                  embedded_exe: str | None, auto_embedded: bool,
                  prefer_embedded: bool, output_dir: str | None,
                  sample_gmt: int, sample_physics: bool = False,
                  overlay_root: str | None = None) -> dict:
    src = Path(item["path"])
    started = time.monotonic()
    source_overlays = None
    if overlay_root is not None:
        import config_archive
        source_overlays = config_archive.build_model_overlay(
            overlay_root, item["key"]) or None
    if output_dir is not None:
        dst = Path(output_dir) / item["key"]
        dst.parent.mkdir(parents=True, exist_ok=True)
        report = convert_car(
            src, dst, content_root=content_root, embedded_exe=embedded_exe,
            auto_embedded=auto_embedded, prefer_embedded=prefer_embedded,
            source_overlays=source_overlays)
        validation = validate_output(dst)
        audit = audit_vehicle_package(
            dst, source=src if sample_physics else None,
            sample_gmt=sample_gmt)
        if "error" in report:
            status = "error"
        elif validation.get("ok") and _audit_problems(audit) == 0:
            status = "converted"
        else:
            status = "invalid"
        return {
            "key": item["key"], "path": str(src), "status": status,
            "elapsed_s": round(time.monotonic() - started, 2),
            "report": _compact_report(report), "validation": validation,
            "audit": _compact_audit(audit),
        }
    with tempfile.TemporaryDirectory(prefix="gtr2_vehicle_batch_") as td:
        dst = Path(td) / item["name"]
        report = convert_car(
            src, dst, content_root=content_root, embedded_exe=embedded_exe,
            auto_embedded=auto_embedded, prefer_embedded=prefer_embedded,
            source_overlays=source_overlays)
        validation = validate_output(dst)
        audit = audit_vehicle_package(
            dst, source=src if sample_physics else None,
            sample_gmt=sample_gmt)
    if "error" in report:
        status = "error"
    elif validation.get("ok") and _audit_problems(audit) == 0:
        status = "converted"
    else:
        status = "invalid"
    return {
        "key": item["key"], "path": str(src), "status": status,
        "elapsed_s": round(time.monotonic() - started, 2),
        "report": _compact_report(report), "validation": validation,
        "audit": _compact_audit(audit),
    }


def run_batch(root: str | Path, *, limit: int | None = None,
              only: tuple[str, ...] = (), dry_run: bool = False,
              resume: bool = True, jobs: int = 1,
              report_path: str | Path | None = None,
              manifest_path: str | Path | None = None,
              output_dir: str | Path | None = None,
              content_root: str | Path | None = None,
              embedded_exe: str | Path | None = None,
              auto_embedded: bool = True,
              prefer_embedded: bool = False,
              sample_gmt: int = 5,
              source_compare: bool = False,
              config_archive: str | Path | None = None,
              auto_config_archive: bool = True) -> dict:
    """Run a batch with optional configs supplied by a nearby RAR archive."""
    root = Path(root)
    archive_path = (Path(config_archive) if config_archive is not None
                    else None)
    if archive_path is None and auto_config_archive:
        import config_archive as archive_mod
        archive_path = archive_mod.find_config_archive(root)
    if archive_path is None:
        return _run_batch_core(
            root, limit=limit, only=only, dry_run=dry_run, resume=resume,
            jobs=jobs, report_path=report_path,
            manifest_path=manifest_path, output_dir=output_dir,
            content_root=content_root, embedded_exe=embedded_exe,
            auto_embedded=auto_embedded, prefer_embedded=prefer_embedded,
            sample_gmt=sample_gmt, source_compare=source_compare,
            overlay_root=None, archive_info=None)
    import config_archive as archive_mod
    if not archive_mod.is_rar_archive(archive_path):
        raise ValueError(f"not a RAR config archive: {archive_path}")
    rel_prefix = archive_mod.relative_prefix_for_root(archive_path, root)
    with tempfile.TemporaryDirectory(
            prefix="gtr2_config_archive_") as td:
        info = archive_mod.extract_subtree(archive_path, rel_prefix, td)
        return _run_batch_core(
            root, limit=limit, only=only, dry_run=dry_run, resume=resume,
            jobs=jobs, report_path=report_path,
            manifest_path=manifest_path, output_dir=output_dir,
            content_root=content_root, embedded_exe=embedded_exe,
            auto_embedded=auto_embedded, prefer_embedded=prefer_embedded,
            sample_gmt=sample_gmt, source_compare=source_compare,
            overlay_root=Path(info["extracted_family_root"]),
            archive_info=info)


def _run_batch_core(root: Path, *, limit: int | None = None,
                    only: tuple[str, ...] = (), dry_run: bool = False,
                    resume: bool = True, jobs: int = 1,
                    report_path: str | Path | None = None,
                    manifest_path: str | Path | None = None,
                    output_dir: str | Path | None = None,
                    content_root: str | Path | None = None,
                    embedded_exe: str | Path | None = None,
                    auto_embedded: bool = True,
                    prefer_embedded: bool = False,
                    sample_gmt: int = 5,
                    source_compare: bool = False,
                    overlay_root: Path | None = None,
                    archive_info: dict | None = None) -> dict:
    root = Path(root)
    started = time.monotonic()
    items = _discover_with_overlay(root, overlay_root)
    if only:
        items = [it for it in items
                 if any(token.lower() in it["key"].lower()
                        or token.lower() in it["name"].lower()
                        for token in only)]
    if limit:
        items = items[:max(0, int(limit))]
    report_path = Path(report_path) if report_path is not None else None
    manifest_path = Path(manifest_path) if manifest_path is not None else None
    if manifest_path is None and output_dir is not None:
        manifest_path = Path(output_dir) / "vehicle-manifest.json"
    if report_path is None and output_dir is not None:
        report_path = Path(output_dir) / "vehicle-report.json"
    manifest = {}
    if manifest_path is not None and manifest_path.is_file():
        try:
            manifest = json.loads(manifest_path.read_text())
        except (OSError, ValueError):
            manifest = {}
    version = _pipeline_version()
    embedded_path = Path(embedded_exe) if embedded_exe else None
    if embedded_path is None and auto_embedded:
        from source_vfs import find_embedded_exe
        embedded_path = find_embedded_exe(root)
    options_key = json.dumps({
        "content_root": str(Path(content_root).resolve()) if content_root else None,
        "embedded_exe": str(embedded_path.resolve()) if embedded_path else None,
        "auto_embedded": bool(auto_embedded),
        "prefer_embedded": bool(prefer_embedded),
        "sample_gmt": sample_gmt,
        "source_compare": bool(source_compare),
        "config_archive": ({
            "archive": archive_info.get("archive"),
            "sha256": archive_info.get("archive_sha256"),
            "rel_prefix": archive_info.get("rel_prefix"),
        } if archive_info else None),
    }, sort_keys=True)
    version = hashlib.sha256((version + options_key).encode()).hexdigest()
    if dry_run:
        return {"source": str(root), "items": len(items),
                "converted": 0, "skipped": 0, "invalid": 0, "errors": 0,
                "dry_run": True, "version": version[:16],
                "config_archive": archive_info,
                "plan": [
                    {"key": it["key"], "path": str(it["path"])} for it in items]}
    jobs = max(1, min(int(jobs or 1), _MAX_JOBS))
    results_by_key: dict[str, dict] = {}
    pending = []
    skipped = 0
    for it in items:
        stamp = _source_stamp(it["path"], embedded_path)
        entry = manifest.get(it["key"])
        has_output = (output_dir is None or
                      (Path(output_dir) / it["key"]).is_dir())
        if (resume and entry and entry.get("stamp") == stamp and
                entry.get("version") == version and entry.get("ok")
                and has_output):
            prev = entry.get("result") or {}
            carried = dict(prev)
            carried["status"] = "skipped"
            results_by_key[it["key"]] = carried
            skipped += 1
            continue
        pending.append(it)
    converted_items = []
    if jobs == 1:
        for it in pending:
            res = _convert_item(
                it, content_root=str(content_root) if content_root else None,
                embedded_exe=str(embedded_path) if embedded_path else None,
                auto_embedded=auto_embedded, prefer_embedded=prefer_embedded,
                output_dir=str(output_dir) if output_dir else None,
                sample_gmt=sample_gmt, sample_physics=source_compare,
                overlay_root=str(overlay_root) if overlay_root else None)
            results_by_key[it["key"]] = res
            stamp = _source_stamp(it["path"], embedded_path)
            manifest[it["key"]] = {
                "stamp": stamp, "version": version,
                "ok": res["status"] == "converted",
                "converted_at": datetime.now(timezone.utc).isoformat(),
                "result": res,
            }
            converted_items.append(it)
    else:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            futures = {
                pool.submit(
                    _convert_item, it,
                    content_root=str(content_root) if content_root else None,
                    embedded_exe=str(embedded_path) if embedded_path else None,
                    auto_embedded=auto_embedded,
                    prefer_embedded=prefer_embedded,
                    output_dir=str(output_dir) if output_dir else None,
                    sample_gmt=sample_gmt, sample_physics=source_compare,
                    overlay_root=str(overlay_root) if overlay_root else None):
                    it
                for it in pending
            }
            for fut in as_completed(futures):
                it = futures[fut]
                try:
                    res = fut.result()
                except Exception as exc:
                    res = {"key": it["key"], "path": str(it["path"]),
                           "status": "error", "error": repr(exc),
                           "report": {}, "validation": {"ok": False,
                                                        "errors": [repr(exc)]},
                           "audit": {}}
                results_by_key[it["key"]] = res
                stamp = _source_stamp(it["path"], embedded_path)
                manifest[it["key"]] = {
                    "stamp": stamp, "version": version,
                    "ok": res["status"] == "converted",
                    "converted_at": datetime.now(timezone.utc).isoformat(),
                    "result": res,
                }
                converted_items.append(it)
    if manifest_path is not None:
        _atomic_write_json(manifest_path, manifest)
    results = [results_by_key[it["key"]] for it in items
               if it["key"] in results_by_key]
    status_counts = Counter(r.get("status") for r in results)
    summary = {
        "source": str(root),
        "items": len(items),
        "converted": status_counts.get("converted", 0),
        "skipped": skipped,
        "invalid": status_counts.get("invalid", 0),
        "errors": status_counts.get("error", 0),
        "duration_s": round(time.monotonic() - started, 2),
        "version": version[:16],
        "config_archive": archive_info,
        "embedded_exe": str(embedded_path) if embedded_path else None,
        "output_dir": str(output_dir) if output_dir else None,
        "report_path": str(report_path) if report_path else None,
        "manifest_path": str(manifest_path) if manifest_path else None,
        "coverage": {
            "meshes": sum(r.get("report", {}).get("meshes", 0) for r in results),
            "failed_meshes": sum(r.get("report", {}).get("failed_meshes", 0)
                                 for r in results),
            "archive_members": sum(r.get("report", {}).get("archive_members", 0)
                                   for r in results),
            "cars": sum(r.get("report", {}).get("car_stubs", 0) for r in results),
            "veh_converted": sum(r.get("report", {}).get("veh_converted", 0)
                                 for r in results),
            "textures": sum(r.get("report", {}).get("textures", 0)
                            for r in results),
            "unresolved_cas_refs": sum(r.get("report", {}).get("unresolved_cas_refs", 0)
                                       for r in results),
            "unresolved_mas_refs": sum(r.get("report", {}).get("unresolved_mas_refs", 0)
                                       for r in results),
            "unresolved_hdc_refs": sum(r.get("report", {}).get("unresolved_hdc_refs", 0)
                                       for r in results),
            "unresolved_veh_refs": sum(r.get("report", {}).get("unresolved_veh_refs", 0)
                                       for r in results),
        },
        "physics_warning_counts": dict(Counter(
            w for r in results
            for w in (r.get("report", {}).get("physics_warnings") or []))),
        "failure_taxonomy": dict(Counter(
            cls for r in results
            for cls in (r.get("validation", {}).get("errors") or []))),
        "audit_summary": summarize_audits(results),
    }
    report = {"summary": summary, "results": results}
    if report_path is not None:
        _atomic_write_json(report_path, report)
    return summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", nargs="?", help="vehicle root directory")
    ap.add_argument("--family", choices=sorted(FAMILIES),
                    help="use a named local corpus family root")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--only", action="append", default=[])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-resume", action="store_true")
    ap.add_argument("--jobs", type=int, default=1,
                    help=f"worker processes (1 default, max {_MAX_JOBS})")
    ap.add_argument("--output-dir", default=None,
                    help="retain converted car trees under this directory")
    ap.add_argument("--report", default=None, help="JSON report output path")
    ap.add_argument("--manifest", default=None,
                    help="resume manifest path")
    ap.add_argument("--content-root", default=None,
                    help="explicit vehicle content root for shared MAS")
    ap.add_argument("--embedded-exe", default=None,
                    help="explicit GSC-family EXE overlay")
    ap.add_argument("--no-auto-embedded", action="store_true")
    ap.add_argument("--prefer-embedded", action="store_true")
    ap.add_argument("--config-archive", default=None,
                    help="RAR archive supplying missing configs (default: "
                         "auto-detect nearby main.dmp/*.rar)")
    ap.add_argument("--no-auto-config-archive", action="store_true",
                    help="disable automatic config RAR archive detection")
    ap.add_argument("--sample-gmt", type=int, default=5)
    ap.add_argument("--source-compare", action="store_true",
                    help="also compare source/converted physics values")
    args = ap.parse_args(argv)
    if args.family:
        root = family_root(args.family)
    elif args.source:
        root = Path(args.source)
    else:
        ap.error("provide SOURCE or --family")
    if not root.is_dir():
        print(f"vehicle_batch: root not found: {root}", file=sys.stderr)
        return 2
    summary = run_batch(
        root, limit=args.limit, only=tuple(args.only),
        dry_run=args.dry_run, resume=not args.no_resume, jobs=args.jobs,
        report_path=args.report, manifest_path=args.manifest,
        output_dir=args.output_dir, content_root=args.content_root,
        embedded_exe=args.embedded_exe,
        auto_embedded=not args.no_auto_embedded,
        prefer_embedded=args.prefer_embedded, sample_gmt=args.sample_gmt,
        source_compare=args.source_compare,
        config_archive=args.config_archive,
        auto_config_archive=not args.no_auto_config_archive)
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if summary.get("errors", 0) == 0 and summary.get("invalid", 0) == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
