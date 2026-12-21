#!/usr/bin/env python3
"""Offline preflight blocker classifier for GTR2 runtime launch paths.

This module NEVER launches GTR2, Wine, Xvfb, umu-run, or any game process.
It classifies known blocker conditions from read-only environment facts so
agents do not repeat 2026-12-20-2026-12-20/2026-12-18-class runtime failures blindly.

Usage:
  python3 runtime_harness.py --classify
  python3 runtime_harness.py --classify --json
"""
from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path

# Driver version is informational only (2026-12-21): the Dec 20-21 "environment
# regression" was menu-idle plus buffered trace, and the archived working
# Dec 16-18 logs already report 580.196.11. No driver is known-bad.
KNOWN_BAD_NVIDIA_DRIVERS = {}
KNOWN_GOOD_NVIDIA_DRIVERS = {}


def _read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def _iter_icd_jsons(icd_paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for p in icd_paths:
        if p.is_file() and p.suffix.lower() == ".json":
            files.append(p)
        elif p.is_dir():
            for child in sorted(p.iterdir()):
                if child.is_file() and child.suffix.lower() == ".json":
                    files.append(child)
    # de-dupe preserving order
    seen = set()
    out = []
    for f in files:
        key = str(f)
        if key not in seen:
            seen.add(key)
            out.append(f)
    return out


def check_vulkan_icds(icd_paths: list[Path]) -> list[dict]:
    """Read-only Vulkan ICD JSON checks."""
    findings = []
    files = _iter_icd_jsons(icd_paths)
    if not files:
        findings.append({
            "kind": "vulkan_icd_missing",
            "severity": "warn",
            "message": "no Vulkan ICD JSON files found in provided paths",
            "paths": [str(p) for p in icd_paths],
        })
        return findings
    for f in files:
        text = _read_text(f)
        if text is None:
            findings.append({"kind": "vulkan_icd_unreadable", "severity": "error",
                             "file": str(f), "message": "ICD JSON unreadable"})
            continue
        try:
            data = json.loads(text)
        except Exception as exc:
            findings.append({"kind": "vulkan_icd_invalid_json", "severity": "error",
                             "file": str(f), "message": f"invalid JSON: {exc}"})
            continue
        icd = data.get("ICD") if isinstance(data, dict) else None
        lib = icd.get("library_path") if isinstance(icd, dict) else None
        if not isinstance(lib, str) or not lib.strip():
            findings.append({"kind": "vulkan_icd_missing_library_path", "severity": "error",
                             "file": str(f), "message": "ICD.library_path missing/empty"})
            continue
        lib_path = Path(lib)
        exists = lib_path.exists()
        findings.append({
            "kind": "vulkan_icd_library",
            "severity": "error" if not exists else "ok",
            "file": str(f),
            "library_path": lib,
            "exists": exists,
            "message": ("ICD library_path does not exist" if not exists else "ICD library_path exists"),
        })
    return findings


def _detect_nvidia_driver_version() -> str | None:
    # Read-only: /sys/module/nvidia/version or proc driver version.
    for p in [Path("/sys/module/nvidia/version"), Path("/proc/driver/nvidia/version")]:
        text = _read_text(p)
        if not text:
            continue
        m = re.search(r"\b(\d+\.\d+\.\d+)\b", text)
        if m:
            return m.group(1)
    # modinfo is read-only but executes a binary; avoid. Return None.
    return None


def _path_is_safe_dir(path: Path) -> tuple[bool, str]:
    if not path.exists():
        return False, "missing"
    if path.is_symlink():
        return False, "symlink"
    if not path.is_dir():
        return False, "not-a-directory"
    return True, "ok"


def _has_symlink_under(path: Path, max_entries: int = 2000) -> str | None:
    """Return first symlink path found, else None. Read-only, bounded."""
    if not path.exists():
        return None
    count = 0
    for root, dirs, files in os.walk(path, followlinks=False):
        for name in list(dirs) + list(files):
            count += 1
            p = Path(root) / name
            if p.is_symlink():
                return str(p)
            if count >= max_entries:
                return None
    return None


def classify_runtime_preflight(
    *,
    wine_path: Path | None = None,
    prefix_path: Path | None = None,
    sandbox_path: Path | None = None,
    display: str | None = None,
    d3d9_override: str | None = None,
    vulkan_icd_paths: list[Path] | None = None,
    nvidia_driver_version: str | None = None,
    known_bad_drivers: dict[str, str] | None = None,
    known_good_drivers: dict[str, str] | None = None,
    umu_steamrt_path: Path | None = None,
) -> dict:
    """Classify known blockers. No launches, no writes."""
    blockers: list[dict] = []
    warnings: list[dict] = []
    checks: list[dict] = []

    def add(kind: str, severity: str, message: str, **extra):
        rec = {"kind": kind, "severity": severity, "message": message, **extra}
        checks.append(rec)
        if severity == "error":
            blockers.append(rec)
        elif severity == "warn":
            warnings.append(rec)

    if wine_path is not None:
        if wine_path.exists() and not wine_path.is_symlink():
            add("wine_binary", "ok", "wine binary exists", path=str(wine_path))
        else:
            add("wine_binary", "error", "wine binary missing or symlink", path=str(wine_path))
    if prefix_path is not None:
        ok, why = _path_is_safe_dir(prefix_path)
        add("wine_prefix", "ok" if ok else "error",
            f"wine prefix {why}", path=str(prefix_path))
    if sandbox_path is not None:
        ok, why = _path_is_safe_dir(sandbox_path)
        if not ok:
            add("sandbox", "error", f"sandbox {why}", path=str(sandbox_path))
        else:
            sym = _has_symlink_under(sandbox_path)
            if sym:
                add("sandbox_symlink", "error", "sandbox contains symlink (unsafe for Wine runtime)",
                    path=str(sandbox_path), symlink=sym)
            else:
                add("sandbox", "ok", "sandbox exists and has no symlinks (bounded scan)",
                    path=str(sandbox_path))

    # DXVK / d3d9 override
    ov = (d3d9_override or "").strip().lower()
    if d3d9_override is None:
        add("d3d9_override", "warn", "d3d9 override not provided; standalone path expects d3d9=n", value=None)
    elif ov == "n" or ov.startswith("n;") or ov == "n,b" or "d3d9=n" in ov:
        # accept common forms; exact "n" or contains d3d9=n
        add("d3d9_override", "ok", "d3d9 override indicates native DXVK", value=d3d9_override)
    elif ov in ("b", "builtin") or "d3d9=b" in ov:
        add("d3d9_override_wined3d", "error",
            "d3d9=b/wined3d selected; known 2026-12-20 no-render under Xvfb (video init failure)",
            value=d3d9_override)
    else:
        add("d3d9_override", "warn", "unrecognized d3d9 override", value=d3d9_override)

    # Vulkan ICDs
    if vulkan_icd_paths:
        for finding in check_vulkan_icds(vulkan_icd_paths):
            severity = finding.get("severity", "warn")
            add(finding["kind"], severity, finding.get("message", ""), 
                **{k: v for k, v in finding.items() if k not in ("kind", "severity", "message")})

    # NVIDIA driver
    bad = known_bad_drivers if known_bad_drivers is not None else KNOWN_BAD_NVIDIA_DRIVERS
    good = known_good_drivers if known_good_drivers is not None else KNOWN_GOOD_NVIDIA_DRIVERS
    if nvidia_driver_version:
        if nvidia_driver_version in bad:
            add("nvidia_driver", "error",
                f"NVIDIA driver {nvidia_driver_version} is {bad[nvidia_driver_version]}",
                version=nvidia_driver_version)
        elif nvidia_driver_version in good:
            add("nvidia_driver", "ok",
                f"NVIDIA driver {nvidia_driver_version} is {good[nvidia_driver_version]}",
                version=nvidia_driver_version)
        else:
            add("nvidia_driver", "ok",
                f"NVIDIA driver {nvidia_driver_version} recorded (informational; no known-bad matrix)",
                version=nvidia_driver_version)

    # Display
    if display is not None:
        if display.strip():
            add("display", "ok", "display value provided", value=display)
        else:
            add("display", "error", "display is empty", value=display)

    # UMU/Proton steamrt (2026-12-20 local-state blocker)
    if umu_steamrt_path is not None:
        p = umu_steamrt_path
        if p.is_symlink() and not p.exists():
            add("umu_steamrt_symlink_broken", "error",
                "UMU steamrt symlink target missing (2026-12-20 stale-symlink class)",
                path=str(p), target=os.readlink(p))
        elif not p.exists():
            add("umu_steamrt", "error", "UMU steamrt path missing", path=str(p))
        else:
            manifest = p / "toolmanifest.vdf"
            if not manifest.exists():
                add("umu_steamrt_toolmanifest", "error",
                    "UMU steamrt missing toolmanifest.vdf (2026-12-20 blocker)",
                    path=str(p), manifest=str(manifest))
            else:
                add("umu_steamrt", "ok", "UMU steamrt path has toolmanifest.vdf", path=str(p))

    status = "blocked" if blockers else ("warn" if warnings else "ok")
    return {
        "status": status,
        "ok": status == "ok",
        "blocker_count": len(blockers),
        "warning_count": len(warnings),
        "blockers": blockers,
        "warnings": warnings,
        "checks": checks,
    }


def collect_local_preflight(
    *,
    wine_path: Path | None = None,
    prefix_path: Path | None = None,
    sandbox_path: Path | None = None,
    display: str | None = None,
    d3d9_override: str | None = None,
    vulkan_icd_paths: list[Path] | None = None,
    umu_steamrt_path: Path | None = None,
) -> dict:
    """Collect local read-only facts then classify. Never launches anything."""
    version = _detect_nvidia_driver_version()
    icd_paths = vulkan_icd_paths
    if icd_paths is None:
        icd_paths = [
            Path("/usr/share/vulkan/icd.d"),
            Path.home() / ".local/share/vulkan/icd.d",
            Path("/etc/vulkan/icd.d"),
        ]
    report = classify_runtime_preflight(
        wine_path=wine_path,
        prefix_path=prefix_path,
        sandbox_path=sandbox_path,
        display=display,
        d3d9_override=d3d9_override,
        vulkan_icd_paths=icd_paths,
        nvidia_driver_version=version,
        umu_steamrt_path=umu_steamrt_path,
    )
    report["detected_nvidia_driver_version"] = version
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--classify", action="store_true", help="run read-only local preflight classifier")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--wine-path", default=None)
    ap.add_argument("--prefix-path", default=None)
    ap.add_argument("--sandbox-path", default=None)
    ap.add_argument("--display", default=os.environ.get("DISPLAY"))
    ap.add_argument("--d3d9-override", default=None, help="e.g. d3d9=n or d3d9=b")
    ap.add_argument("--icd-path", action="append", default=[], help="ICD json file or dir (repeatable)")
    ap.add_argument("--umu-steamrt-path", default=None, help="UMU steamrt dir to check for toolmanifest.vdf (2026-12-20)")
    args = ap.parse_args(argv)

    if not args.classify:
        ap.print_help()
        return 0

    icd_paths = [Path(p) for p in args.icd_path] if args.icd_path else None
    report = collect_local_preflight(
        wine_path=Path(args.wine_path) if args.wine_path else None,
        prefix_path=Path(args.prefix_path) if args.prefix_path else None,
        sandbox_path=Path(args.sandbox_path) if args.sandbox_path else None,
        display=args.display,
        d3d9_override=args.d3d9_override,
        vulkan_icd_paths=icd_paths,
        umu_steamrt_path=Path(args.umu_steamrt_path) if args.umu_steamrt_path else None,
    )
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(f"status={report['status']} blockers={report['blocker_count']} warnings={report['warning_count']}")
        for b in report["blockers"]:
            print(f"BLOCKER [{b['kind']}] {b['message']}")
        for w in report["warnings"]:
            print(f"WARN [{w['kind']}] {w['message']}")
        if report.get("detected_nvidia_driver_version"):
            print(f"nvidia_driver={report['detected_nvidia_driver_version']}")
    return 1 if report["blockers"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
