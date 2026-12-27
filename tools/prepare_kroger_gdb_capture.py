#!/usr/bin/env python3
"""Snapshot live GTR2 mappings and prepare a one-shot GDB script, without attach."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

import gtr2_write_watch

EXPECTED_EXE_SHA256 = "0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f"
EXPECTED_EXE_BYTES = 3_541_504
DEFAULT_TEMPLATE = Path(__file__).with_name("kroger_hat_wheel_oneshot.gdb")


def _mapped_executable(lines: list[str], name: str) -> Path:
    paths = set()
    for line in lines:
        fields = line.split(maxsplit=5)
        if len(fields) < 6:
            continue
        path = fields[5].strip().removesuffix(" (deleted)")
        if path.endswith(name):
            paths.add(path)
    if len(paths) != 1:
        raise ValueError(f"expected one mapped {name} path, found {sorted(paths)!r}")
    path = Path(paths.pop())
    if not path.is_file():
        raise ValueError(f"mapped executable is not readable from its path: {path}")
    return path


def build_artifacts(lines: list[str], executable: bytes, exe_path: str,
                    template_text: str, *, page_size: int = 4096,
                    expected_sha256: str = EXPECTED_EXE_SHA256,
                    expected_bytes: int = EXPECTED_EXE_BYTES) -> tuple[int, str, dict]:
    """Pure preparation logic for identity, PE base, template and metadata."""
    digest = hashlib.sha256(executable).hexdigest()
    if len(executable) != expected_bytes or digest != expected_sha256:
        raise ValueError(f"unexpected GTR2.exe identity: {len(executable)} bytes sha256={digest}")
    image_base = gtr2_write_watch.image_base_from_map_lines(
        lines, exe_path, page_size)
    if template_text.count("@IMAGE_BASE@") != 1:
        raise ValueError("GDB template must contain exactly one @IMAGE_BASE@ token")
    generated = template_text.replace("@IMAGE_BASE@", hex(image_base))
    metadata = {
        "mapped_executable": exe_path,
        "executable_bytes": len(executable),
        "executable_sha256": digest,
        "pe_preferred_base": "0x400000",
        "resolved_image_base": hex(image_base),
        "attached_or_launched": False,
    }
    return image_base, generated, metadata


def prepare(pid: int, evidence_dir: Path, template: Path = DEFAULT_TEMPLATE,
            expected_sha256: str = EXPECTED_EXE_SHA256,
            expected_bytes: int = EXPECTED_EXE_BYTES) -> dict:
    """Write maps, verified executable identity, and generated GDB script."""
    if pid <= 0:
        raise ValueError("pid must be positive")
    maps_path = Path(f"/proc/{pid}/maps")
    lines = maps_path.read_text(encoding="utf-8").splitlines(keepends=True)
    exe = _mapped_executable(lines, "GTR2.exe")
    blob = exe.read_bytes()
    template_text = template.read_text(encoding="utf-8")
    image_base, generated, metadata = build_artifacts(
        lines, blob, str(exe), template_text,
        page_size=os.sysconf("SC_PAGE_SIZE"),
        expected_sha256=expected_sha256, expected_bytes=expected_bytes)

    evidence_dir.mkdir(parents=True, exist_ok=True)
    maps_out = evidence_dir / "proc_maps.txt"
    script_out = evidence_dir / "kroger_hat_wheel_oneshot.generated.gdb"
    meta_out = evidence_dir / "capture_preparation.json"
    maps_out.write_text("".join(lines), encoding="utf-8")
    script_out.write_text(generated, encoding="utf-8")
    metadata.update({
        "pid": pid,
        "map_rows_file": maps_out.name,
        "map_rows_sha256": hashlib.sha256(maps_out.read_bytes()).hexdigest(),
        "gdb_script_file": script_out.name,
        "gdb_script_sha256": hashlib.sha256(script_out.read_bytes()).hexdigest(),
        "attached_or_launched": False,
    })
    meta_out.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return metadata


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pid", type=int, required=True)
    parser.add_argument("--evidence-dir", type=Path, required=True)
    parser.add_argument("--template", type=Path, default=DEFAULT_TEMPLATE)
    args = parser.parse_args(argv)
    try:
        result = prepare(args.pid, args.evidence_dir, args.template)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"prepare_kroger_gdb_capture: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
