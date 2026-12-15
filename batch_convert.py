#!/usr/bin/env python3
"""Batch-convert ancestral ISIMotor meshes into verified GTR2-layout GMTs.

Walks ``../SportsCarGtUsa`` type-2 MAS archives for ``.vrl`` members,
``../GTR1Vanilla`` archives for third-magic ``.gmt`` members and
``../CopaPetrobrasdeMarcas`` MAS archives for ISI-encrypted GSC GMT members,
converts each with :mod:`vrl_to_gmt` / :mod:`gtr1_to_gmt` /
:mod:`gmt_layout.gsc_member_to_gtr2`, verifies the result by re-parsing and by
material-tail checks, and writes only verified outputs to an explicit output
directory. Game data is never copied into this repository.
"""
from __future__ import annotations
from corpus_paths import CORPUS_ROOT

import argparse
import sys
import os
import struct
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import gmt_format
import gmt_layout
import isi_crypt
import gmt_semantic
import gtr1_to_gmt
import mas_tool
import mts_format
import race_gmt
import simbin_text_tool as stt
import validate_materials
import vrl_to_gmt

ROOT = Path(__file__).resolve().parent
DEFAULT_ROOTS = {
    # F1 2000 and F1CS2000 share the F1 2000 VRL variant (100/100 sampled in
    # F1CS2000 decode with read_vrl's fallback); SCGT is the canonical source.
    "vrl": (CORPUS_ROOT / "SportsCarGtUsa",
            CORPUS_ROOT / "F12000",
            CORPUS_ROOT / "F1CS2000"),
    "gtr1": CORPUS_ROOT / "GTR1Vanilla",
    # Race 07 DLC meshes are loose `RaceGMT\0` files, not archive members.
    "racegmt": CORPUS_ROOT / "Race07Complete",
    # CUBE MTS 4.10/4.20 meshes in F1 2002 / F1 2001 / F1C / NASCAR SimRacing /
    # NASCAR Thunder. F1 2001 payloads are prefixed CUBE MTS (6,032 members,
    # 6,030 valid); the decoder locates the header anywhere and validates the table.
    "mts": (CORPUS_ROOT / "F12002", CORPUS_ROOT / "F12001",
            CORPUS_ROOT / "F1C", CORPUS_ROOT / "NascarSimRacing",
            CORPUS_ROOT / "NT2003", CORPUS_ROOT / "NT2004"),
    # All ISI-encrypted GSC-family corpora use the same member decoder;
    # sampled conversions from each pass geometry/UV validation 20/20.
    # Top Race 2009 joined the family 2026-12-12 (200/200 sampled members
    # decode with the same skip=4 decoder; 18,311 GMT members in 26 MAS).
    # Superleague Formula 2009 joined 2026-12-12 (skip=4 verified; 100/100
    # batch sample written; 3,773 GMT members in 28 MAS).
    # TC 2000 joined 2026-12-12 (skip=4 verified; 100/100 batch sample
    # written; 18,888 GMT members in 34 MAS).
    "gsc": (
        CORPUS_ROOT / "CopaPetrobrasdeMarcas",
        CORPUS_ROOT / "GameStockCar",
        CORPUS_ROOT / "StockCarExtreme",
        CORPUS_ROOT / "Automobilista",
        CORPUS_ROOT / "SimuladorTopRace2009",
        CORPUS_ROOT / "SuperleagueFormula2009",
        CORPUS_ROOT / "TC2000",
    ),
    # Plain (unencrypted) old-layout ISI GMT members, e.g. Lexus IS F Track Time
    # (100/100 sampled members convert via gmt_layout.old_to_new_semantic).
    "oldgmt": CORPUS_ROOT / "LexusIsfTrackTime",
}


def archive_members(root: Path, extension: str, kind: str):
    """Yield (archive_path, entry) for members with the given extension."""
    patterns = ("*.gtr", "*.GTR") if kind == "gtr1" else ("*.mas", "*.MAS")
    paths = []
    for pattern in patterns:
        paths.extend(root.rglob(pattern))
    for arc in sorted(paths):
        try:
            _, entries = mas_tool.read_archive(arc)
        except Exception:
            continue
        for entry in entries:
            if entry.name.lower().endswith(extension) and entry.data:
                yield arc, entry


def verify_gsc_uvs(decoded: dict, parsed) -> list[str]:
    """Byte-exact UV check between a decoded GSC member and its GTR2 output."""
    def packed(pairs):
        return b"".join(struct.pack("<2f", u, v) for u, v in pairs)

    source = [uv for sub in decoded.get("submeshes", []) for uv in sub.get("uvs", [])]
    output = [uv for mesh in parsed.meshes
              for uv in (gmt_format.read_mesh_uvs(mesh) or [])]
    if not source:
        return []
    if len(source) != len(output):
        return ["uv_count_mismatch"]
    return [] if packed(source) == packed(output) else ["uv_mismatch"]


def convert_member(kind: str, data: bytes, template: bytes, name: str,
                   reasons: dict[str, int] | None = None) -> bytes | None:
    """Convert and verify one member; return GMT bytes or None when skipped."""
    def skip(reason: str) -> None:
        if reasons is not None:
            reasons[reason] = reasons.get(reason, 0) + 1

    if kind == "mts":
        # Some archives prefix the CUBE MTS payload (F1 2002 `cdb.mas` wheels,
        # F1 2001 track meshes), so locate the header instead of requiring it
        # at offset 0; `parse_cube_scene` validates the submesh table.
        if b"CUBE_MTS" not in data or mts_format.parse_cube_scene(data) is None:
            skip("not_cube_mts")
            return None
        try:
            output = mts_format.to_gtr2_gmt(data, template)
        except (ValueError, struct.error) as exc:
            skip(f"mts_build:{type(exc).__name__}:{exc}")
            return None
        if output is None:
            skip("mts_no_plausible_geometry")
            return None
        parsed = gmt_format.parse_gmt("out.gmt", output)
        if not parsed.meshes or parsed.meshes[0].record.vertex_count == 0:
            skip("empty_mts_output")
            return None
        if reasons is not None:
            reasons["ok"] = reasons.get("ok", 0) + 1
        return output
    if kind == "oldgmt":
        if gmt_layout.is_new(data):
            # Already GTR2 layout: pass through after structural verification.
            parsed = gmt_format.parse_gmt("out.gmt", data=data)
            if not parsed.meshes:
                skip("no_oldgmt_meshes")
                return None
            if reasons is not None:
                reasons["ok"] = reasons.get("ok", 0) + 1
            return data
        if not gmt_layout.is_old(data):
            # Mixed corpora (e.g. Lexus) also contain ISI-encrypted members:
            # decrypt with the shared skip=4 scheme before giving up.
            try:
                decrypted = isi_crypt.decrypt_bytes(data, 4)
            except ValueError:
                skip("not_old_layout")
                return None
            if not gmt_layout.is_old(decrypted):
                skip("not_old_layout")
                return None
            data = decrypted
        try:
            output = gmt_layout.old_to_new_semantic(data)
        except (ValueError, struct.error) as exc:
            skip(f"oldgmt_build:{type(exc).__name__}:{exc}")
            return None
        parsed = gmt_format.parse_gmt("out.gmt", output)
        if not parsed.meshes:
            skip("no_oldgmt_meshes")
            return None
        if reasons is not None:
            reasons["ok"] = reasons.get("ok", 0) + 1
        return output
    if kind == "racegmt":
        if data[:8] != race_gmt.MAGIC:
            skip("not_racegmt")
            return None
        try:
            output = race_gmt.to_gtr2_gmt(data, template)
        except (ValueError, struct.error) as exc:
            skip(f"racegmt_build:{type(exc).__name__}:{exc}")
            return None
        if output is None:
            skip("no_racegmt_submeshes")
            return None
        parsed = gmt_format.parse_gmt("out.gmt", output)
        if not parsed.meshes or parsed.meshes[0].record.vertex_count == 0:
            skip("empty_racegmt_output")
            return None
        material_problems = validate_materials.check_gmt(output, name)
        if material_problems:
            skip("material:" + material_problems[0])
            return None
        if reasons is not None:
            reasons["ok"] = reasons.get("ok", 0) + 1
        return output
    if kind == "gsc":
        decoded = gmt_semantic.decode_gsc_member(data)
        if decoded is None:
            skip("no_gsc_geometry")
            return None
        try:
            output = gmt_layout.gsc_member_to_gtr2(data)
        except (ValueError, struct.error) as exc:
            skip(f"gsc_build:{type(exc).__name__}:{exc}")
            return None
        problems = []
        parsed = gmt_format.parse_gmt("out.gmt", output)
        expected = sum(len(s["positions"]) for s in decoded["submeshes"])
        if sum(len(m.base_vertices) for m in parsed.meshes) != expected:
            problems.append("vertex_count_mismatch")
        problems.extend(verify_gsc_uvs(decoded, parsed))
    elif kind == "vrl":
        vrl = stt.read_vrl(data)
        if not vrl or vrl["vertex_count"] == 0:
            skip("no_vrl_geometry")
            return None
        try:
            output = vrl_to_gmt.vrl_to_gmt(vrl, template)
        except (ValueError, struct.error) as exc:
            skip(f"vrl_build:{type(exc).__name__}:{exc}")
            return None
        problems = vrl_to_gmt.verify_gmt(output, vrl)
    else:
        geometry = gtr1_to_gmt.geometry_from_gtr1(data)
        if geometry is None:
            skip("no_gtr1_geometry")
            return None
        positions, normals, triangles = geometry
        try:
            output = gtr1_to_gmt.gtr1_to_gmt(data, template)
        except (ValueError, struct.error) as exc:
            skip(f"gtr1_build:{type(exc).__name__}:{exc}")
            return None
        problems = vrl_to_gmt.verify_gmt_geometry(output, positions, triangles, normals)
    material_problems = validate_materials.check_gmt(output, name)
    problems.extend(material_problems)
    if problems:
        skip(f"verify:{problems[0] if not material_problems else 'material:' + material_problems[0]}")
        return None
    if reasons is not None:
        reasons["ok"] = reasons.get("ok", 0) + 1
    return output


def _convert_task(task: tuple[str, str, tuple[str, ...], tuple[str, ...], bytes]):
    """Convert one archive group; worker-local reasons avoid shared state."""
    kind, source, entries, destinations, template = task
    local: dict[str, int] = {}
    outputs = []
    if kind == "racegmt":
        data = Path(source).read_bytes()
        output = convert_member(kind, data, template, Path(source).name, local)
        if output is not None:
            outputs.append((destinations[0], output))
    else:
        _mtype, members = mas_tool.read_archive(Path(source))
        by_name = {member.name: member for member in members}
        for name, destination in zip(entries, destinations):
            member = by_name.get(name)
            if member is None or not member.data:
                continue
            output = convert_member(kind, member.data, template, name, local)
            if output is not None:
                outputs.append((destination, output))
    return outputs, local


def batch_convert(template: bytes, out_dir: Path, limit: int = 0,
                  roots: dict[str, Path] | None = None,
                  reasons: dict[str, int] | None = None,
                  jobs: int = 1) -> dict:
    """Convert up to ``limit`` members per family; return a report.

    ``jobs=1`` (default) keeps the original serial behaviour. With ``jobs>1``
    consecutive members of the same archive are grouped into one task so each
    worker decompresses an archive at most once; the parent writes results in
    collection order and merges reason counters.
    """
    roots = roots or DEFAULT_ROOTS
    out_dir.mkdir(parents=True, exist_ok=True)
    report: dict[str, int] = {}
    reasons = reasons if reasons is not None else {}
    tasks: list[tuple[str, str, tuple[str, ...], tuple[str, ...]]] = []
    scanned_by_kind: dict[str, int] = {}

    used_destinations: set[tuple[str, str]] = set()
    for kind, ext in (("vrl", ".vrl"), ("gtr1", ".gmt"), ("gsc", ".gmt"),
                      ("oldgmt", ".gmt"), ("racegmt", ".gmt"), ("mts", ".mts")):
        # ``roots`` may select a family subset; skip kinds not requested.
        if roots is not None and kind not in roots:
            continue
        (out_dir / kind).mkdir(exist_ok=True)
        scanned = 0
        selected = roots.get(kind, DEFAULT_ROOTS[kind])
        if not isinstance(selected, (list, tuple)):
            selected = (selected,)
        for root in selected:
            if kind == "racegmt":
                source_root = Path(root)
                def _is_racegmt(path: Path) -> bool:
                    # Read only the 8-byte magic: full reads dominated the
                    # scan over 100k-file Race07 trees.
                    if not path.is_file():
                        return False
                    with path.open("rb") as handle:
                        return handle.read(8) == race_gmt.MAGIC
                # Case-insensitive: Race07 ships both .gmt and .GMT.
                candidates = sorted((p for p in source_root.rglob("*")
                                     if p.suffix.lower() == ".gmt" and _is_racegmt(p)),
                                    key=lambda p: str(p))
                for path in candidates:
                    safe = path.relative_to(source_root).with_suffix(".gmt")
                    tasks.append((kind, str(path), (), (str(safe),)))
                    scanned += 1
                    if limit and scanned >= limit:
                        break
            else:
                for arc, entry in archive_members(Path(root), ext, kind):
                    if kind == "mts" and b"CUBE_MTS" not in (entry.data or b""):
                        continue
                    safe = arc.stem + "_" + Path(entry.name).stem + ".gmt"
                    # Archives with the same stem in different folders would
                    # otherwise overwrite each other's outputs; a natural
                    # ``X_2.gmt`` member must not be overwritten either, so bump
                    # the suffix until the final name is unused.
                    candidate = safe
                    bump = 2
                    while (kind, candidate) in used_destinations:
                        candidate = f"{Path(safe).stem}_{bump}.gmt"
                        bump += 1
                    safe = candidate
                    used_destinations.add((kind, safe))
                    tasks.append((kind, str(arc), (entry.name,), (safe,)))
                    scanned += 1
                    if limit and scanned >= limit:
                        break
            if limit and scanned >= limit:
                break
        scanned_by_kind[kind] = scanned

    # Merge consecutive members of the same archive into one worker task.
    groups: list[tuple[str, str, tuple[str, ...], tuple[str, ...]]] = []
    for kind, source, names, destinations in tasks:
        if (kind == "racegmt" or not groups or
                groups[-1][0] != kind or groups[-1][1] != source):
            groups.append((kind, source, names, destinations))
        else:
            previous = groups[-1]
            groups[-1] = (kind, source, previous[2] + names,
                          previous[3] + destinations)

    written: dict[str, int] = {kind: 0 for kind in scanned_by_kind}
    full_tasks = [group + (template,) for group in groups]
    workers = max(1, min(jobs, len(full_tasks), max(1, (os.cpu_count() or 2) // 2), 4))
    if workers == 1:
        results = iter([_convert_task(task) for task in full_tasks])
        pool = None
    else:
        pool = ProcessPoolExecutor(max_workers=workers)
        # Consume the ordered iterator so completed outputs are written as they
        # arrive: a killed run keeps its finished work.
        results = pool.map(_convert_task, full_tasks)

    lost_to_collisions = 0
    written_names: set[tuple[str, str]] = set()
    for (kind, _source, _names, _destinations), (outputs, local) in zip(
            groups, results):
        for reason, count in local.items():
            reasons[reason] = reasons.get(reason, 0) + count
        for name, data in outputs:
            if (kind, name) in written_names:
                # Invariant: destinations are unique by construction; a repeat
                # would silently overwrite an earlier output.
                lost_to_collisions += 1
                continue
            written_names.add((kind, name))
            destination = out_dir / kind / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            # Atomic write: a killed run must never leave a half-written GMT.
            tmp = destination.with_name(destination.name + ".tmp")
            tmp.write_bytes(data)
            tmp.replace(destination)
            written[kind] += 1
    if pool is not None:
        pool.shutdown()

    for kind, scanned in scanned_by_kind.items():
        report[f"{kind}_scanned"] = scanned
        report[f"{kind}_written"] = written[kind]
    if lost_to_collisions:
        report["lost_to_collisions"] = lost_to_collisions
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--template", required=True, help="real GTR2 .gmt template")
    ap.add_argument("--out", required=True, help="output directory (outside the repo)")
    ap.add_argument("--limit", type=int, default=0, help="max members per family (0 = all)")
    ap.add_argument("--jobs", type=int, default=1,
                    help="parallel workers (1 = serial, default; max 4)")
    ap.add_argument("--family", action="append", default=[],
                    choices=sorted(DEFAULT_ROOTS),
                    help="only convert this family (repeatable; default: all)")
    args = ap.parse_args(argv)
    try:
        template = Path(args.template).read_bytes()
        gmt_format.parse_gmt("template.gmt", data=template)  # fail early on bad template
        reasons: dict[str, int] = {}
        roots = ({k: v for k, v in DEFAULT_ROOTS.items() if k in args.family}
                 if args.family else None)
        report = batch_convert(template, Path(args.out), args.limit,
                               roots=roots, reasons=reasons, jobs=args.jobs)
    except OSError as exc:
        print(f"batch_convert: {exc}", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"batch_convert: {exc}", file=sys.stderr)
        return 2
    for key, value in report.items():
        print(f"{key}={value}")
    for reason, count in sorted(reasons.items(), key=lambda kv: -kv[1]):
        print(f"reason[{reason}]={count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
