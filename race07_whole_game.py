#!/usr/bin/env python3
"""Resumable whole-game Race07 -> GTR2 conversion driver.

Discovers every location and team under a Race07 GameData directory, converts
each with the dedicated pipeline, and records a manifest so interrupted or
incremental runs resume without reconverting unchanged inputs. Hashes from the
shared asset index are cached on disk.

This produces offline-validated trees; it does not establish in-game
acceptance.
"""
from __future__ import annotations

import argparse
import json
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import corpus_assets
import race07_to_gtr2 as tracks
import race07_vehicle_to_gtr2 as cars

_MANIFEST = "manifest.json"
_CACHE = "asset-cache.json"
_REPORT = "conversion-report.json"


def discover(game_data: str | Path, kinds: tuple[str, ...]) -> list[dict]:
    """Enumerate convertible locations and teams in deterministic order."""
    root = Path(game_data)
    items = []
    if "track" in kinds:
        base = root / "Locations"
        for path in sorted(base.iterdir()) if base.is_dir() else []:
            if path.is_dir() and any(path.glob("*.trk")):
                items.append({"kind": "track", "name": path.name, "path": path})
    if "car" in kinds:
        base = root / "Teams"
        for path in sorted(base.iterdir()) if base.is_dir() else []:
            if path.is_dir() and (any(path.glob("*.inccar")) or
                                  any(path.glob("*.car"))):
                items.append({"kind": "car", "name": path.name, "path": path})
    return items


def _source_stamp(path: Path) -> str:
    files = [p for p in path.rglob("*") if p.is_file()]
    return str(sum((p.stat().st_size + p.stat().st_mtime_ns) for p in files))


def convert_game(game_data: str | Path, target: str | Path,
                 kinds: tuple[str, ...] = ("track", "car"),
                 limit: int | None = None, resume: bool = True,
                 dry_run: bool = False, only: tuple[str, ...] = ()) -> dict:
    """Convert all discovered items, skipping unchanged completed ones."""
    start = time.monotonic()
    root = Path(game_data)
    dst = Path(target)
    dst.mkdir(parents=True, exist_ok=True)
    manifest_path = dst / _MANIFEST
    manifest = {}
    if resume and manifest_path.is_file():
        try:
            manifest = json.loads(manifest_path.read_text())
        except (OSError, ValueError):
            manifest = {}
    suffixes = (".gmt", ".dds", ".tga", ".bmp", ".jpg")
    index = corpus_assets.AssetIndex(
        [root], cache=dst / _CACHE, suffixes=suffixes,
        decrypt=lambda data: _decrypt_cached(data))
    target_index = None
    target_game = root.parent.parent / "GTR2Steam" / "GameData"
    if target_game.is_dir():
        target_index = corpus_assets.AssetIndex(
            [target_game], cache=dst / "target-asset-cache.json",
            suffixes=suffixes, archives=True,
            decrypt=lambda data: _decrypt_cached(data))
    items = discover(root, kinds)
    if only:
        wanted = tuple(name.lower() for name in only)
        items = [item for item in items
                 if any(word in item["name"].lower() for word in wanted)]
    if limit is not None:
        items = items[:limit]
    results = []
    skipped = 0
    for item in items:
        key = f"{item['kind']}:{item['name']}"
        out = dst / ("Locations" if item["kind"] == "track" else "Teams") / item["name"]
        stamp = _source_stamp(item["path"])
        entry = manifest.get(key)
        if (resume and entry and entry.get("stamp") == stamp and
                entry.get("ok") and out.is_dir()):
            skipped += 1
            results.append({"key": key, "status": "skipped"})
            continue
        if dry_run:
            results.append({"key": key, "status": "planned"})
            continue
        try:
            if item["kind"] == "track":
                report = tracks.convert_track(item["path"], out,
                                              asset_index=index,
                                              target_index=target_index)
                valid = tracks.validate_output(out)
            else:
                report = cars.convert_car(item["path"], out, asset_index=index)
                valid = cars.validate_output(out)
            ok = "error" not in report and valid["ok"]
            manifest[key] = {"stamp": stamp, "ok": ok,
                             "converted_at": datetime.now(timezone.utc).isoformat(),
                             "archive_members": report.get("archive_members", 0)}
            results.append({"key": key, "status": "converted" if ok else "invalid",
                            "report": report, "validation": valid})
        except Exception as exc:
            manifest[key] = {"stamp": stamp, "ok": False, "error": repr(exc)}
            results.append({"key": key, "status": "error", "error": repr(exc)})
        if not dry_run:
            manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True))
    index.save_cache()
    summary = {
        "source": str(root), "target": str(dst),
        "items": len(items), "converted": sum(r["status"] == "converted" for r in results),
        "skipped": skipped, "invalid": sum(r["status"] == "invalid" for r in results),
        "errors": sum(r["status"] == "error" for r in results),
        "duration_s": round(time.monotonic() - start, 1),
        "asset_index": index.report(),
    }
    unresolved = Counter()
    for result in results:
        report = result.get("report", {})
        for ref in report.get("unresolved_refs", []) or report.get("unresolved_cas_refs", []):
            unresolved[ref] += 1
    summary["unresolved_refs"] = dict(unresolved.most_common())
    physics_warnings = Counter()
    for result in results:
        for warning in result.get("report", {}).get("physics", {}).get("warnings", []):
            physics_warnings[warning] += 1
    summary["physics_warnings"] = dict(physics_warnings.most_common())
    failures = defaultdict(list)
    for result in results:
        for message in result.get("validation", {}).get("errors", []):
            cause = message.split(":", 1)[-1].strip().split()[0] if ":" in message else message[:40]
            failures[cause].append(result["key"])
    summary["failure_groups"] = {k: len(v) for k, v in failures.items()}
    if not dry_run:
        (dst / _REPORT).write_text(json.dumps(
            {"summary": summary, "results": results}, indent=2))
    return summary


def _decrypt_cached(data: bytes) -> bytes:
    """Use the track converter's JCA logic without duplicating it."""
    return tracks._decrypt_jca(data)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("game_data", help="Race07 GameData directory (read-only)")
    ap.add_argument("target", help="writable output tree")
    ap.add_argument("--kind", choices=("track", "car", "both"), default="both")
    ap.add_argument("--limit", type=int, help="convert at most N items")
    ap.add_argument("--no-resume", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", action="append", default=[],
                    help="only convert names containing this text (repeatable)")
    args = ap.parse_args(argv)
    kinds = ("track", "car") if args.kind == "both" else (args.kind,)
    print(json.dumps(convert_game(args.game_data, args.target, kinds,
                                  limit=args.limit, resume=not args.no_resume,
                                  dry_run=args.dry_run,
                                  only=tuple(args.only)), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
