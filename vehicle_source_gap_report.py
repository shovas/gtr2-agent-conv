#!/usr/bin/env python3
"""Read-only source-gap taxonomy for vehicle families (including EXE overlays).

Discovers model roots, builds each model's ``SourceVFS`` (loose files plus any
decoded GSC-family EXE embedded config overlays) and reports per-`.veh`
reference resolution for HDVehicle/Graphics/Sounds/Cameras/Upgrades/Cockpit/
HeadPhysics. No geometry conversion is performed; this quantifies missing
source config denominators and overlay recovery quickly.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from source_vfs import SourceVFS  # noqa: E402
from vehicle_batch import (  # noqa: E402
    FAMILIES, _ci_path, discover, family_root,
)
from corpus_paths import CORPUS_ROOT  # noqa: E402
import race07_vehicle_to_gtr2 as r07  # noqa: E402

_CONFIG_EXTS = frozenset({
    ".hdv", ".gen", ".sfx", ".pm", ".tbc", ".ini", ".txt", ".cam", ".rcd",
    ".veh", ".car", ".cas", ".aud", ".dmg", ".hed", ".sp", ".eng", ".grb",
})
_REF_FIELDS = (
    ("hdvehicle", ".hdv"),
    ("graphics", ".gen"),
    ("sounds", ".sfx"),
    ("cameras", ".cam"),
    ("upgrades", ".ini"),
    ("cockpit", ".ini"),
    ("headphysics", ".ini"),
)


def _parse_fields(data: bytes) -> dict[str, str]:
    vals: dict[str, str] = {}
    for line in data.decode("latin-1", errors="replace").splitlines():
        body = line.split("//", 1)[0]
        m = re.match(r"^\s*([A-Za-z_][\w]*)\s*=\s*(.*)$", body)
        if m:
            vals[m.group(1).lower()] = m.group(2).strip().strip('"')
    return vals


def scan_model(model_root: str | Path) -> dict:
    root = Path(model_root)
    try:
        vfs = SourceVFS.from_source(root, auto_embedded=True)
    except Exception as exc:
        return {"model": root.name, "root": str(root), "error": repr(exc)}
    configs: dict[Path, bytes] = {}
    for entry in vfs.files():
        if entry.rel.suffix.lower() in _CONFIG_EXTS:
            try:
                configs[entry.rel] = entry.read()
            except Exception:
                pass
    result = {
        "model": root.name, "root": str(root),
        "embedded_exe": str(vfs.embedded_exe) if vfs.embedded_exe else None,
        "embedded_added": len(vfs.embedded_added),
        "embedded_overridden": len(vfs.embedded_overridden),
        "embedded_decode_failed": len(vfs.embedded_decode_failed),
        "veh_files": 0, "refs": {k: Counter() for k, _ in _REF_FIELDS},
        "gaps": {k: 0 for k, _ in _REF_FIELDS},
        "gap_samples": defaultdict(list),
        "models_complete_core": 0,
        "models_incomplete_core": 0,
        "vehicles_missing_core": [],
    }
    for rel, data in sorted(configs.items()):
        if rel.suffix.lower() != ".veh":
            continue
        result["veh_files"] += 1
        vals = _parse_fields(data)
        missing_core = False
        for key, _ext in _REF_FIELDS:
            raw = vals.get(key, "")
            if not raw:
                result["gaps"][key] += 1
                if len(result["gap_samples"][key]) < 10:
                    result["gap_samples"][key].append(
                        f"{rel.as_posix()}: <empty>")
                if key in ("hdvehicle", "graphics", "sounds"):
                    missing_core = True
                continue
            resolved = r07._find_source_config_ref(configs, raw, rel)
            if resolved is None:
                result["refs"][key]["missing"] += 1
                result["gaps"][key] += 1
                if len(result["gap_samples"][key]) < 10:
                    result["gap_samples"][key].append(
                        f"{rel.as_posix()}: {raw}")
                if key in ("hdvehicle", "graphics", "sounds"):
                    missing_core = True
                continue
            entry = vfs.get(resolved)
            provenance = entry.provenance if entry is not None else "unknown"
            kind = provenance.split(":", 1)[0]
            result["refs"][key][kind] += 1
        if missing_core:
            result["models_incomplete_core"] += 1
            if len(result["vehicles_missing_core"]) < 10:
                result["vehicles_missing_core"].append(rel.as_posix())
        else:
            result["models_complete_core"] += 1
    for key in ("refs",):
        result[key] = {k: dict(sorted(v.items()))
                       for k, v in result[key].items()}
    result["gap_samples"] = {
        k: v for k, v in sorted(result["gap_samples"].items())}
    return result


def scan_root(root: str | Path, *, models: list[str] | None = None) -> dict:
    root = Path(root)
    discovered = discover(root)
    if models:
        wanted = {m.lower() for m in models}
        discovered = [d for d in discovered if d["key"].lower() in wanted
                      or d["name"].lower() in wanted]
    rows = [scan_model(d["path"]) | {"key": d["key"]} for d in discovered]
    gaps = Counter()
    refs = defaultdict(Counter)
    exe_decode_failed: dict[str, int] = {}
    for row in rows:
        if "error" in row:
            continue
        for key, val in row["gaps"].items():
            gaps[key] += val
        for key, counts in row["refs"].items():
            for kind, n in counts.items():
                refs[key][kind] += n
        exe = row.get("embedded_exe")
        if exe:
            exe_decode_failed[exe] = max(
                exe_decode_failed.get(exe, 0),
                int(row.get("embedded_decode_failed", 0)))
    return {
        "root": str(root),
        "models": rows,
        "summary": {
            "models": len(rows),
            "veh_files": sum(r.get("veh_files", 0) for r in rows),
            "gaps": dict(sorted(gaps.items())),
            "refs": {k: dict(sorted(v.items())) for k, v in sorted(refs.items())},
            "models_complete_core": sum(
                r.get("models_complete_core", 0) for r in rows),
            "models_incomplete_core": sum(
                r.get("models_incomplete_core", 0) for r in rows),
            "embedded_exe_models": sum(
                1 for r in rows if r.get("embedded_exe")),
            "embedded_exes": len(exe_decode_failed),
            "embedded_added_total": sum(
                r.get("embedded_added", 0) for r in rows),
            # Count each unique EXE's failed-resource list once (the same EXE
            # is loaded/cached for every model root under its GameData tree).
            "embedded_decode_failed_total": sum(exe_decode_failed.values()),
        },
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--family", action="append", default=[],
                    choices=sorted(FAMILIES))
    ap.add_argument("--root", action="append", default=[])
    ap.add_argument("--model", action="append", default=[],
                    help="optional model key/name filter")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    targets: list[tuple[str, Path]] = []
    for fam in args.family:
        targets.append((fam, family_root(fam)))
    for raw in args.root:
        p = Path(raw)
        targets.append((p.name, p))
    if not targets:
        targets = [(f, family_root(f)) for f in ("sce", "ams")]
    rows = []
    for name, root in targets:
        if not root.is_dir():
            rows.append({"family": name, "root": str(root),
                         "error": "root missing", "summary": {}})
            continue
        row = scan_root(root, models=args.model or None)
        row["family"] = name
        rows.append(row)
    report = {"families": rows}
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        for row in rows:
            if "error" in row:
                print(f"{row['family']}: {row['error']}")
                continue
            s = row["summary"]
            print(f"{row['family']}: models={s['models']} veh={s['veh_files']} "
                  f"complete_core={s['models_complete_core']} "
                  f"incomplete_core={s['models_incomplete_core']} gaps={s['gaps']} "
                  f"refs={s['refs']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
