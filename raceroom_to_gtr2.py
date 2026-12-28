#!/usr/bin/env python3
"""Convert RaceRoom (RaceRoomTheGame/2) meshes into GTR2-layout GMTs.

RaceRoom ships loose GMT files with no MAS archives and no vehicle/track
config files. Each GMT is JCA-encrypted; decrypting with the ``volvo`` key
reveals one of two payloads:

* GTR2-layout GMT magic (``c8cfd2d8...``) — already in target format, so the
  decrypted bytes are written as-is (verified parseable via gmt_format).
* ``RaceGMT\\0`` magic — the older SimBin mesh variant. These are converted
  with ``race_gmt.to_gtr2_gmt`` against a real GTR2 template.

The converter is source-agnostic: it auto-detects the JCA key and accepts any
source directory, so VolvoTheGame's 2,026 loose JCA GMTs (same `volvo` key,
GTR2-layout magic) convert with the same code, e.g.
`python3 raceroom_to_gtr2.py --check ../isimotor/VolvoTheGame`.

This is structural/offline conversion, not in-game acceptance. Game data is
never copied into the repository; outputs go to an explicit directory outside
the repo (TMPDIR).
"""
from __future__ import annotations

import argparse
import os
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import gmt_format
import gmt_layout
import jca_crypt
import media_tool
import race_gmt

JCA_MAGIC = b"\x0f\xb1\xff\xff"
GTR2_MAGIC = bytes.fromhex("c8cfd2d8ced8e6c3d6ded8bebba7bf90")
RACE_MAGIC = race_gmt.MAGIC
DEFAULT_TEMPLATE = Path("../isimotor/GTR2Steam/GameData/Teams/M-FPDriver2.gmt")

# RaceRoom (Race07 engine lineage) uses a few stage shader names that GTR2's
# gfx.gtr does not define.  ``L2BUMPSPECMAPT0SHADOW`` differs from stock
# ``L2BUMPSPECMAPT0`` only by the 64-byte stage-name field: its 264-byte stage
# block tail (all parameter bytes) is byte-identical to the stock shader's
# stage-2 block.  Remap the name only when that tail is the expected all-zero
# parameter block; unexpected shapes are left untouched for audit reporting.
STAGE_NAME_REMAPS = {
    "L2BUMPSPECMAPT0SHADOW": {
        "target": "L2BUMPSPECMAPT0",
        "level": 2,
        "zero_tail": True,
        "rationale": "Race07/RaceRoom shadow road stage; exact 264-byte stage "
                     "block equals stock GTR2 L2BUMPSPECMAPT0 except the "
                     "64-byte shader name (target defined in gfx.gtr).",
    },
}


def apply_stage_name_remaps(data: bytes) -> tuple[bytes, list[dict]]:
    """Remap RaceRoom-only stage shader names to GTR2-defined equivalents."""
    if not data or data[8:24] != GTR2_MAGIC:
        return data, []
    try:
        obj_off, _flags, _magic = struct.unpack_from("<II16s", data, 0)
        if obj_off < 8 or obj_off + 8 > len(data):
            return data, []
        tail = data[obj_off:]
        _h0, _h1, count = struct.unpack_from("<HHI", tail, 0)
        if count <= 0 or count > 4096:
            return data, []
        starts = gmt_format._find_material_starts(tail, count)
        if len(starts) != count:
            return data, []
        parsed = gmt_format.parse_gmt("stage_remap.gmt", data)
    except Exception:
        return data, []
    out = bytearray(data)
    changes = []
    for material, start in zip(parsed.materials, starts):
        for stage in material.stages:
            src_upper = stage.name.upper()
            entry = STAGE_NAME_REMAPS.get(src_upper)
            if not entry:
                continue
            if entry.get("level") is not None and stage.index != entry["level"]:
                continue
            raw = bytes(stage.raw)
            if entry.get("zero_tail") and any(raw[64:]):
                continue
            field_off = (obj_off + start + gmt_format.MATERIAL_SHADER_OFF
                         + stage.index * gmt_format.MATERIAL_SHADER_STRIDE)
            if field_off + 64 > len(out):
                continue
            target = entry["target"].encode("ascii")
            if len(target) >= 64:
                continue

            # L2BUMPSPECMAPT0SHADOW -> L2BUMPSPECMAPT0 (stock gfx.gtr Pass=(0)
            # has 5 stages: [Diffuse, Specular, Bump, Math, Math]).  Verify
            # capacity/slot-swap preconditions BEFORE committing the rename so
            # unexpected shapes are refused cleanly instead of creating an
            # over-capacity material that crashes GTR2 at 0x616146.
            clamp_note = ""
            if src_upper == "L2BUMPSPECMAPT0SHADOW":
                t3_off = obj_off + start + gmt_layout.MAT_T3_OFF
                t3_start, t3_count = struct.unpack_from("<II", out, t3_off)
                if t3_count > 6:
                    continue  # refuse unexpected >6-stage shape
                if t3_count == 6:
                    recs = gmt_format.material_texture_records(material)
                    if len(recs) < t3_start + 6:
                        continue  # refuse malformed texture table
                    rec_a = recs[t3_start + 3]
                    rec_b = recs[t3_start + 5]
                    if not rec_b["name"].upper().startswith("MATH"):
                        continue  # refuse when slot 5 is not MATH
                    off_a = obj_off + start + rec_a["field_offset"]
                    off_b = obj_off + start + rec_b["field_offset"]
                    len_a = rec_a["record_length"]
                    len_b = rec_b["record_length"]
                    if not (len_a == len_b
                            and off_a + len_a <= len(out)
                            and off_b + len_b <= len(out)):
                        continue
                    tmp = bytes(out[off_a:off_a + len_a])
                    out[off_a:off_a + len_a] = out[off_b:off_b + len_b]
                    out[off_b:off_b + len_b] = tmp
                    struct.pack_into("<I", out, t3_off + 4, 5)
                    clamp_note = " (clamped t3_count 6->5 + slot 3/5 MATH swap)"

            out[field_off:field_off + 64] = target + b"\0" * (64 - len(target))
            changes.append({
                "material": material.name, "level": stage.index,
                "from": stage.name, "to": entry["target"],
                "rationale": entry["rationale"] + clamp_note,
            })
    return (bytes(out) if changes else data), changes


def decrypt_gmt(data: bytes) -> bytes | None:
    """Decrypt one JCA-wrapped GMT, returning payload or None on failure.

    Tries the auto-detected key first (including JCA's default key), then
    ``volvo`` (the documented RaceRoom key), then the default key as a fallback
    and every other known key until a recognized GMT magic appears.
    """
    if data[:4] != JCA_MAGIC:
        return None
    detected = media_tool.detect_jca_key(data)
    order = []
    if detected and detected in jca_crypt.CUSTOM_KEYS:
        order.append(detected)
    elif detected == "default":
        order.append(None)
    if "volvo" in jca_crypt.CUSTOM_KEYS:
        if "volvo" not in order:
            order.append("volvo")
    if None not in order:
        order.append(None)
    order += [k for k in jca_crypt.CUSTOM_KEYS if k not in order]
    for name in order:
        try:
            key = jca_crypt.CUSTOM_KEYS[name] if name is not None else None
            dec = jca_crypt.decrypt_bytes(data, key)
        except Exception:
            continue
        if dec[8:24] == GTR2_MAGIC or dec[:8] == RACE_MAGIC:
            return dec
    return None


def convert_bytes(data: bytes, template: bytes) -> tuple[bytes | None, str]:
    """Return (converted_data, action) for one GMT payload (already decrypted)."""
    if data[8:24] == GTR2_MAGIC:
        # Already GTR2 layout — validate it parses with at least one mesh.
        try:
            g = gmt_format.parse_gmt("member.gmt", data=data)
            if g.meshes:
                out, _changes = apply_stage_name_remaps(data)
                out = gmt_layout.normalize_material_tiers(out)
                return out, "gtr2-layout"
        except Exception:
            return None, "invalid-gtr2-layout"
        return None, "empty-gtr2-layout"
    if data[:8] == RACE_MAGIC:
        out = race_gmt.to_gtr2_gmt(data, template)
        if out is None:
            return None, "racegmt-no-submeshes"
        try:
            g = gmt_format.parse_gmt("out.gmt", data=out)
            if not g.meshes:
                return None, "racegmt-empty-output"
        except Exception:
            return None, "racegmt-invalid-output"
        out, _changes = apply_stage_name_remaps(out)
        out = gmt_layout.normalize_material_tiers(out)
        return out, "racegmt-converted"
    return None, "unknown-magic"


_WORKER_TEMPLATE: bytes | None = None


def _init_worker(template: bytes) -> None:
    global _WORKER_TEMPLATE
    _WORKER_TEMPLATE = template


def _convert_one(task: tuple[str, str]) -> tuple[str, bytes | None, str]:
    """Worker: convert one file; returns (relative path, output or None, action)."""
    rel, path = task
    try:
        dec = decrypt_gmt(Path(path).read_bytes())
        if dec is None:
            return rel, None, "decrypt-failed"
        out, action = convert_bytes(dec, _WORKER_TEMPLATE)
        return rel, out, action
    except Exception as exc:  # keep converting other files
        return rel, None, f"{type(exc).__name__}: {exc}"


def _convert_parallel(files: list[Path], src: Path, dst: Path | None,
                      template: bytes, check: bool, jobs: int) -> dict:
    """Convert ``files`` in a bounded process pool; the parent writes outputs."""
    reports: dict[str, int] = {}
    errors: list[tuple[str, str]] = []
    written = 0
    tasks = [(str(path.relative_to(src)), str(path)) for path in files]
    workers = max(1, min(jobs, os.cpu_count() or 2, 4))
    with ProcessPoolExecutor(max_workers=workers,
                             initializer=_init_worker,
                             initargs=(template,)) as pool:
        # imap preserves order while letting the parent write each result as it
        # arrives, so a killed run keeps its completed outputs.
        for rel, out, action in pool.map(_convert_one, tasks):
            reports[action] = reports.get(action, 0) + 1
            if out is None:
                errors.append((rel, action))
                continue
            if not check and dst is not None:
                destination = dst / Path(rel).with_suffix(".gmt")
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(out)
                written += 1
    return {"files": len(files), "written": written, "actions": reports,
            "errors": errors[:10], "error_count": len(errors)}


def convert_tree(source: str | Path, target: str | Path,
                 template: bytes | None = None, check: bool = False,
                 limit: int = 0, jobs: int = 1) -> dict:
    """Walk a RaceRoom source tree, decrypt and convert every GMT.

    ``check=True`` runs validation without writing output. ``limit`` caps the
    number of files processed (0 = all). ``jobs > 1`` converts in a bounded
    process pool (parent writes results in collection order, so output is
    identical to a serial run).
    """
    src = Path(source)
    dst = Path(target) if not check else None
    if not src.is_dir():
        raise ValueError(f"source not a directory: {src}")
    if template is None:
        template = DEFAULT_TEMPLATE.read_bytes()
    gmt_format.parse_gmt("template.gmt", data=template)  # fail early on bad template

    files = sorted(src.rglob("*.gmt")) + sorted(src.rglob("*.GMT"))
    if limit:
        files = files[:limit]
    if jobs > 1 and len(files) > 1:
        return _convert_parallel(files, src, dst, template, check, jobs)

    reports: dict[str, int] = {}
    errors: list[tuple[str, str]] = []
    written = 0

    for path in files:
        rel = path.relative_to(src)
        try:
            data = path.read_bytes()
            dec = decrypt_gmt(data)
            if dec is None:
                reports["decrypt-failed"] = reports.get("decrypt-failed", 0) + 1
                errors.append((str(rel), "decrypt-failed"))
                continue
            out, action = convert_bytes(dec, template)
            if out is None:
                reports[action] = reports.get(action, 0) + 1
                errors.append((str(rel), action))
                continue
            reports[action] = reports.get(action, 0) + 1
            if not check and dst is not None:
                destination = dst / rel.with_suffix(".gmt")
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(out)
                written += 1
        except Exception as exc:
            reason = f"{type(exc).__name__}: {exc}"
            reports[reason] = reports.get(reason, 0) + 1
            errors.append((str(rel), reason[:120]))

    return {
        "files": len(files),
        "written": written,
        "actions": reports,
        "errors": errors[:10],
        "error_count": len(errors),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", help="RaceRoom source directory")
    ap.add_argument("target", nargs="?", help="output directory (omit with --check)")
    ap.add_argument("--template", default=str(DEFAULT_TEMPLATE),
                    help="real GTR2 .gmt template for RaceGMT\\0 conversion")
    ap.add_argument("--check", action="store_true",
                    help="validate without writing output")
    ap.add_argument("--limit", type=int, default=0,
                    help="max GMT files to process (0 = all)")
    ap.add_argument("--jobs", type=int, default=1,
                    help="parallel workers (1 = serial, default; max 4)")
    args = ap.parse_args(argv)

    if args.check and args.target:
        ap.error("--check does not write output; omit the target")
    if not args.check and not args.target:
        ap.error("target directory required unless --check is used")

    try:
        report = convert_tree(args.source, args.target or "",
                              template=Path(args.template).read_bytes(),
                              check=args.check, limit=args.limit, jobs=args.jobs)
    except (OSError, ValueError) as exc:
        print(f"raceroom_to_gtr2: {exc}", file=sys.stderr)
        return 2

    print(f"files={report['files']} written={report['written']} "
          f"errors={report['error_count']}")
    for action, count in sorted(report["actions"].items(), key=lambda kv: -kv[1]):
        print(f"action[{action}]={count}")
    for name, message in report["errors"]:
        print(f"error: {name}: {message}")
    return 1 if report["error_count"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
