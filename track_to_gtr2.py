#!/usr/bin/env python3
"""Assemble a GSC-family track layout into a GTR2-style track directory.

Covers Automobilista, Game Stock Car, Stock Car Extreme, Copa Petrobras,
Top Race 2009, Superleague F2009, TC 2000 and Lexus - all share the ISI
skip=4 GMT encoding. Automobilista ships mesh/texture MAS archives plus loose
AIW/GDB/CAM/CIN per layout and no SCN/TRK at all (corpus-wide: 2 SCN, 0 TRK);
other titles ship an SCN per layout (used when present). This tool bridges the
gap:

* every MAS archive of the location is converted into a GTR2 MAS (``.gtr``):
  GSC-family GMT members are decoded and rebuilt as GTR2-layout GMTs, other
  members (textures, ...) are carried over unchanged;
* loose ``.gdb/.cam/.cin`` of the layout are copied after JCA decryption, and
  the layout ``.AIW`` is rewritten to SimBin conventions;
* a ``.trk`` is produced from the layout's own SCN when it has one, else
  synthesized from a minimal SCN (SearchPath + MASFile list), via
  ``text_convert.scn_to_trk``.

Also covers GTR (2004): its `.gtr` archives are GMOTORMAS10 and its members
are third-magic GTR1 GMTs (converted through `gtr1_to_gmt`), and its existing
TRKs are reused verbatim. Verified on all 14 GTR1 locations (39,934 files, only
the 3 `GMOTOR_GMT_1.00` members rejected).

This produces an offline-validated GTR2 directory tree, not in-game acceptance.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import gmt_format
import gmt_layout
import mas_tool
import media_tool
import simbin_text_tool as stt
import text_convert


# GTR1 TRKs reference GTR1-only shared archive names; GTR2 ships different
# names (verified in GTR2Steam/GameData/Locations/*/*.trk and shared/).
_GTR2_SKY_BY_TRACK = {
    "anderstorp": "skies_north.gtr",
    "barcelona": "Skies_central.gtr",
    "brno": "Skies_central.gtr",
    "donington": "skies_north.gtr",
    "enna": "skies_south.gtr",
    "estoril": "skies_north.gtr",
    "magny-cours": "SKIES_CENTRAL.GTR",
    "monza": "skies_central.gtr",
    "oschersleben": "skies_north.gtr",
    "spa": "skies_central.gtr",
}


def _gtr2_sky_archive(location_name: str) -> str:
    low = location_name.lower()
    for key in sorted(_GTR2_SKY_BY_TRACK, key=len, reverse=True):
        if key in low:
            return _GTR2_SKY_BY_TRACK[key]
    return "Skies_central.gtr"


def _rewrite_shared_trk(trk_text: str, location_name: str = "") -> str:
    """Rewrite GTR1-era shared MASFile names to GTR2 conventions.

    Only the MASFile filename token is changed; indentation, line endings and
    trailing comments are preserved.
    """
    sky = _gtr2_sky_archive(location_name)
    out = []
    for line in trk_text.splitlines(keepends=True):
        m = re.match(r"^(\s*MASFile\s*=\s*)(\S+)(.*)$", line, re.I | re.S)
        if m:
            value = m.group(2)
            low = value.lower()
            if low == "teammaps.gtr":
                value = "teammaps2.gtr"
            elif low.startswith("skies") and low.endswith(".gtr"):
                value = sky
            line = m.group(1) + value + m.group(3)
        out.append(line)
    return "".join(out)


def _config_bytes(path: Path) -> bytes:
    data = path.read_bytes()
    if data[:4] == b"\x0f\xb1\xff\xff":
        data = media_tool.decrypt_jca_text(data)
    return data


_TEMPLATE: bytes | None = None


def _gtr2_template() -> bytes | None:
    """A stock GTR2 GMT used as the structural template for GTR1 members."""
    global _TEMPLATE
    if _TEMPLATE is None:
        from corpus_paths import CORPUS_ROOT
        path = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
                / "M-FPDriver2.gmt")
        _TEMPLATE = path.read_bytes() if path.is_file() else b""
    return _TEMPLATE or None


def _mesh_member_name(name: str) -> str:
    """Return the GTR2 archive member name for a converted mesh member.

    CUBE MTS and VRL payloads are converted to GTR2 GMb data; their archive
    member name must carry the ``.gmt`` extension so TRK MeshFile lookups and
    GTR2's loader find them.
    """
    p = Path(name)
    if p.suffix.lower() in (".mts", ".vrl"):
        return p.stem + ".gmt"
    return name


def _rewrite_trk_meshfiles(trk_text: str) -> str:
    """Rewrite TRK ``MeshFile=`` values ending in ``.mts``/``.vrl`` to ``.gmt``."""
    out = []
    for line in trk_text.splitlines(keepends=True):
        m = re.match(r"^(\s*MeshFile\s*=\s*)(\S+)(.*)$", line, re.I | re.S)
        if m and Path(m.group(2)).suffix.lower() in (".mts", ".vrl"):
            value = Path(m.group(2)).stem + ".gmt"
            line = m.group(1) + value + m.group(3)
        out.append(line)
    return "".join(out)


def _cube_mts_scene(data: bytes) -> dict | None:
    """Return the MTS scene when ``data`` holds a CUBE MTS payload.

    Some archives prefix the payload (F1 2002 `cdb.mas` wheels carry ~3.3 KB
    of material/name data before `CUBE_MTS_4.01`), so a ``startswith`` check
    misses most of them. `parse_cube_scene` locates the header anywhere and
    validates the submesh table, which keeps the test cheap and safe.
    """
    if b"CUBE_MTS" not in data:
        return None
    import mts_format
    try:
        return mts_format.parse_cube_scene(data)
    except Exception:
        return None


def _convert_member_bytes(name: str, data: bytes) -> bytes | None:
    """Convert one mesh member: GTR2 -> plain old -> ISI skip=4 -> MTS -> GTR1."""
    try:
        if _cube_mts_scene(data) is not None:
            # F1-era titles pack CUBE MTS meshes (sometimes behind a prefix).
            template = _gtr2_template()
            if template is None:
                return None
            import mts_format
            converted = mts_format.to_gtr2_gmt(data, template)
            if converted is not None:
                gmt_format.parse_gmt(name, data=converted)
            return converted
        if gmt_layout.is_new(data):
            converted = data
        elif gmt_layout.is_old(data):
            converted = gmt_layout.old_to_new_semantic(data)
        else:
            converted = gmt_layout.gsc_member_to_gtr2(data)
            template = _gtr2_template() if converted is None else None
            if converted is None and template is not None:
                # GTR (2004) uses the third-magic descriptor layout.
                import gtr1_to_gmt
                try:
                    converted = gtr1_to_gmt.gtr1_to_gmt(data, template)
                except Exception:
                    converted = None
            if converted is None and template is not None:
                # Sports Car GT packs VRL meshes.
                vrl = stt.read_vrl(data)
                if vrl and vrl["vertex_count"]:
                    import vrl_to_gmt
                    try:
                        converted = vrl_to_gmt.vrl_to_gmt(vrl, template)
                    except Exception:
                        converted = None
        if converted is not None:
            gmt_format.parse_gmt(name, data=converted)
        return converted
    except Exception:
        return None


def _convert_gmt(task: tuple[str, bytes]) -> bytes | None:
    """Worker: convert one GMT member, or None."""
    return _convert_member_bytes(*task)


# Scene/config members are extracted to the package directory (GTR2 reads
# them as loose files), not kept inside the archive.
_EXTRACT_SUFFIXES = (".scn", ".aiw", ".gdb", ".cam", ".cin")


def _extract_member(package_dir: Path, name: str, data: bytes) -> bool:
    """Write a scene/config member loose into the package; True if handled."""
    suffix = Path(name).suffix.lower()
    if suffix not in _EXTRACT_SUFFIXES:
        return False
    if data[:4] == b"\x0f\xb1\xff\xff":
        data = media_tool.decrypt_jca_text(data)
    if suffix == ".aiw":
        data = stt.aiw_for_simbin(data.decode("latin-1")).encode("latin-1")
    package_dir.mkdir(parents=True, exist_ok=True)
    (package_dir / Path(name).name).write_bytes(data)
    return True


def convert_mas(source: Path, target: Path, limit: int = 0,
                jobs: int = 1) -> dict:
    """Convert one AMS MAS archive into a GTR2 MAS archive."""
    _mtype, entries = mas_tool.read_archive(source)
    out_entries = []
    report = {"converted": 0, "copied": 0, "failed": 0, "extracted": 0}
    if jobs > 1:
        gmt_entries = [e for e in entries
                       if e.data is not None
                       and Path(e.name).suffix.lower() in (".gmt", ".mts", ".vrl")]
        if limit:
            gmt_entries = gmt_entries[:limit]
        import os
        from concurrent.futures import ProcessPoolExecutor
        workers = max(1, min(jobs, os.cpu_count() or 1, 4))
        with ProcessPoolExecutor(max_workers=workers) as pool:
            outcomes = list(pool.map(
                _convert_gmt, [(e.name, e.data) for e in gmt_entries]))
        by_name = {e.name: out for e, out in zip(gmt_entries, outcomes)}
        converted_count = 0
        for entry in entries:
            if entry.data is None:
                continue
            # Same semantics as the serial path: stop once the limit is hit.
            if limit and converted_count >= limit:
                break
            if entry.name in by_name:
                converted = by_name[entry.name]
                if converted is None:
                    report["failed"] += 1
                    continue
                entry = mas_tool.Entry(
                    name=_mesh_member_name(entry.name), offset=0,
                    size=len(converted), zsize=0,
                    type=entry.type, flags=entry.flags, data=converted)
                report["converted"] += 1
                converted_count += 1
            elif _extract_member(target.parent, entry.name, entry.data):
                report["extracted"] += 1
                continue
            else:
                report["copied"] += 1
            out_entries.append(entry)
        mas_tool.write_archive(target, out_entries, mas_type=0)
        _mtype, written = mas_tool.read_archive(target)
        report["written"] = len(written)
        return report
    for entry in entries:
        if entry.data is None:
            continue
        if limit and report["converted"] >= limit:
            break
        if Path(entry.name).suffix.lower() in (".gmt", ".mts", ".vrl"):
            converted = _convert_member_bytes(entry.name, entry.data)
            if converted is not None:
                entry = mas_tool.Entry(
                    name=_mesh_member_name(entry.name), offset=0,
                    size=len(converted), zsize=0,
                    type=entry.type, flags=entry.flags, data=converted)
                report["converted"] += 1
            else:
                report["failed"] += 1
                continue
        elif _extract_member(target.parent, entry.name, entry.data):
            report["extracted"] += 1
            continue
        else:
            report["copied"] += 1
        out_entries.append(entry)
    mas_tool.write_archive(target, out_entries, mas_type=0)
    _mtype, written = mas_tool.read_archive(target)
    report["written"] = len(written)
    return report


def build(location: str | Path, layout: str | Path, target: str | Path,
          limit: int = 0, jobs: int = 1,
          content_dir: str | Path | None = None,
          name: str | None = None,
          config_location: str | Path | None = None,
          config_layout: str | Path | None = None,
          referenced_only: bool = False) -> dict:
    """Assemble one puzzle layout into ``target`` (a GTR2 track directory).

    ``config_location``/``config_layout`` optionally supply SCN/TRK/AIW/GDB/
    CAM/CIN from a separate extracted config overlay while media/archives are
    read from ``location``/``layout`` (for titles whose configs live in a RAR).
    ``referenced_only`` limits archive conversion to SCN-referenced archives.
    """
    location = Path(location)
    layout = Path(layout)
    config_location = (Path(config_location) if config_location is not None
                       else location)
    config_layout = (Path(config_layout) if config_layout is not None
                     else layout)
    target = Path(target)
    target.mkdir(parents=True, exist_ok=True)
    report: dict = {"location": location.name, "layout": layout.name,
                    "config_location": str(config_location),
                    "config_layout": str(config_layout),
                    "mas": {}, "configs": [], "trk": None, "unresolved_mas": []}

    # Read the layout SCN first (if any) so its MASFile list can drive which
    # archives to convert - shared archives such as Commonmaps.MAS live at the
    # Locations root, not inside the track folder.
    source_trk = next((p for p in sorted(config_layout.iterdir())
                       if p.suffix.lower() == ".trk"), None)
    source_scn = next((p for p in sorted(config_layout.iterdir())
                       if p.suffix.lower() == ".scn"), None)
    scn_text = (_config_bytes(source_scn).decode("latin-1")
                if source_scn is not None else None)
    report["scn_source"] = source_scn.name if source_scn is not None else "synthesized"

    search_dirs = [layout, location, location.parent,
                   location.parent / "shared", location.parent / "Shared",
                   location.parent / "Common",
                   location.parent.parent, location.parent.parent / "Shared",
                   location.parent.parent / "Vehicles"]
    referenced = []
    if scn_text is not None:
        for line in scn_text.splitlines():
            m = re.match(r"^\s*MASFile\s*=\s*(.+?)\s*$", line, re.I)
            if m:
                referenced.append(Path(m.group(1).replace("\\", "/")).stem)

    if not referenced and source_trk is not None:
        trk_text = _config_bytes(source_trk).decode("latin-1")
        for line in trk_text.splitlines():
            m = re.match(r"^\s*MASFile\s*=\s*(.+?)\s*$", line, re.I)
            if m:
                value = m.group(1).split("//", 1)[0].strip().strip('"')
                stem = Path(value.replace("\\", "/")).stem
                if stem and stem.lower() not in {"teammaps", "skies", "misc"}:
                    referenced.append(stem)
    # Always convert all archives inside the location folder (some, such as
    # GTR1 Brno_LowTex.gtr, are not listed in the TRK); additionally resolve
    # SCN/TRK-referenced archives from sibling/shared folders (ReizaCommon,
    # Vehicles, GTR1 Locations/shared IGA_TEXTURES.GTR).
    archives = sorted(p for p in location.rglob("*")
                      if p.is_file()
                      and p.suffix.lower() in (".mas", ".gtr", ".gtl"))
    if referenced_only and referenced:
        ref_set = {stem.lower() for stem in referenced}
        archives = [p for p in archives if p.stem.lower() in ref_set]
    known_archives = {p.stem.lower() for p in archives}
    if referenced:
        for stem in referenced:
            if stem.lower() in known_archives:
                continue
            found = None
            for directory in search_dirs:
                if not directory.is_dir():
                    continue
                for candidate in sorted(directory.rglob("*")):
                    if (candidate.is_file()
                            and candidate.suffix.lower() in (".mas", ".gtr", ".gtl")
                            and candidate.stem.lower() == stem.lower()):
                        found = candidate
                        break
                if found:
                    break
            if found:
                if found.name.lower() not in {p.name.lower() for p in archives}:
                    archives.append(found)
                    known_archives.add(stem.lower())
            else:
                report["unresolved_mas"].append(stem)

    gtr_names = []
    seen = set()
    content = Path(content_dir) if content_dir is not None else None
    if content is not None:
        # Shared content: convert each location archive ONCE (resumable by
        # existence) instead of duplicating it in every layout package.
        content.mkdir(parents=True, exist_ok=True)
        report["content_dir"] = str(content)
    reused = 0
    for source in archives:
        if source.name.lower() in seen:
            continue
        seen.add(source.name.lower())
        destination = (content / (source.stem + ".gtr")
                       if content is not None else target / (source.stem + ".gtr"))
        if content is not None and destination.is_file() and destination.stat().st_size:
            reused += 1
            try:
                _mtype, existing = mas_tool.read_archive(destination, read_data=False)
                members = len(existing)
            except Exception:
                members = 0
            report["mas"][source.name] = {"reused": True, "written": members}
        else:
            report["mas"][source.name] = convert_mas(source, destination,
                                                     limit=limit, jobs=jobs)
        gtr_names.append(destination.name)
    if content is not None:
        report["archives_reused"] = reused

    # Per-layout config files; some titles (NASCAR SimRacing, NT2003/2004)
    # keep one shared AIW/CAM at the location root while layout subdirs carry
    # only SCN/GDB/CIN. Fall back to a unique parent-location file when the
    # layout omits a suffix, without inventing or crossing layout identities.
    fallback_used: list[str] = []
    for suffix in (".gdb", ".cam", ".cin", ".aiw"):
        paths = sorted(p for p in config_layout.iterdir()
                       if p.is_file() and p.suffix.lower() == suffix)
        if not paths:
            parent_paths = sorted(
                p for p in config_location.iterdir()
                if p.is_file() and p.suffix.lower() == suffix)
            if len(parent_paths) == 1:
                paths = parent_paths
                fallback_used.append(parent_paths[0].name)
        for path in paths:
            if suffix in (".gdb", ".cam", ".cin"):
                (target / path.name).write_bytes(_config_bytes(path))
                report["configs"].append(path.name)
            elif suffix == ".aiw":
                text = _config_bytes(path).decode("latin-1")
                (target / path.name).write_bytes(
                    stt.aiw_for_simbin(text).encode("latin-1"))
                report["configs"].append(path.name)
    if fallback_used:
        report["parent_config_fallbacks"] = fallback_used

    if source_scn is None and scn_text is None:
        packed = next((p for p in sorted(target.iterdir())
                       if p.suffix.lower() == ".scn"), None)
        if packed is not None:
            scn_text = packed.read_bytes().decode("latin-1")
            report["scn_source"] = f"archive:{packed.name}"
    if source_trk is not None:
        # The title already ships a TRK (e.g. GTR 2004): keep it, rewriting
        # GTR1-only shared archive names to GTR2 conventions.
        trk = _config_bytes(source_trk).decode("latin-1")
        rewritten = _rewrite_shared_trk(trk, location.name)
        if rewritten != trk:
            report["trk_shared_rewrites"] = sum(
                1 for a, b in zip(trk.splitlines(), rewritten.splitlines())
                if a != b)
            trk = rewritten
        report["trk_source"] = source_trk.name
    else:
        if scn_text is None:
            scn_lines = ["CUBEASF", "", "SearchPath=."]
            scn_lines += [f"MASFile={name}" for name in gtr_names]
            scn_lines += ["", "View=mainview", ""]
            scn_text = "\r\n".join(scn_lines)
        trk = text_convert.scn_to_trk(
            scn_text, track_name=name or layout.name)
        report["trk_source"] = "scn" if source_scn is not None else "synthesized"
    trk = _rewrite_trk_meshfiles(trk)
    trk_path = target / f"{name or layout.name}.trk"
    trk_path.write_text(trk, encoding="latin-1")
    report["trk"] = trk_path.name
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("location", help="AMS location directory (read-only)")
    ap.add_argument("layout", help="layout directory with AIW/GDB/CAM")
    ap.add_argument("target", help="writable output directory")
    ap.add_argument("--limit", type=int, default=0,
                    help="max GMT members converted per archive (0 = all)")
    ap.add_argument("--jobs", type=int, default=1,
                    help="parallel GMT workers per archive (1 = serial, max 4)")
    ap.add_argument("--name", default=None,
                    help="TRK base name (default: the layout directory name)")
    ap.add_argument("--config-location", default=None,
                    help="separate overlay directory holding parent AIW/CAM")
    ap.add_argument("--config-layout", default=None,
                    help="separate overlay directory holding layout SCN/configs")
    ap.add_argument("--referenced-only", action="store_true",
                    help="convert only archives referenced by the SCN")
    ap.add_argument("--content-dir", default=None,
                    help="shared archive directory: convert location archives "
                         "once there instead of in every layout package")
    ap.add_argument("--report", default=None, help="write the JSON report here")
    args = ap.parse_args(argv)
    try:
        report = build(
            args.location, args.layout, args.target, limit=args.limit,
            jobs=args.jobs, content_dir=args.content_dir, name=args.name,
            config_location=args.config_location,
            config_layout=args.config_layout,
            referenced_only=args.referenced_only)
    except OSError as exc:
        print(f"gsc_track_to_gtr2: {exc}", file=sys.stderr)
        return 2
    if args.report:
        Path(args.report).write_text(json.dumps(report, indent=2))
    total = {k: sum(m.get(k, 0) for m in report["mas"].values())
             for k in ("converted", "copied", "failed", "written")}
    print(f"archives={len(report['mas'])} converted={total['converted']} "
          f"copied={total['copied']} failed={total['failed']} "
          f"written={total['written']} configs={len(report['configs'])} "
          f"trk={report['trk']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
