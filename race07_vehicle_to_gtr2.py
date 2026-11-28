#!/usr/bin/env python3
"""Convert a Race07 car directory into a GTR2 car tree.

Race07 cars ship loose meshes/textures and ``.car`` stubs that ``include`` a
shared ``.inccar``; GTR2 expects a ``.cas`` with ``MASFile=`` archives and
standalone ``.car`` files. This converter decrypts JCA-wrapped configs and
textures, expands the includes, applies the existing GTR2 config adapters,
packages meshes/textures into one type-0 ``.gtr`` archive, and adds the archive
reference to the ``.cas``.

This is structural conversion, not in-game acceptance.
"""
from __future__ import annotations

import argparse
import hashlib
import re
from pathlib import Path

import mas_tool
from gmt_format import parse_gmt

_IMAGE_EXT = (".dds", ".tga", ".bmp", ".jpg")
_JCA_MAGIC = b"\x0f\xb1\xff\xff"


def _decrypt(data: bytes) -> bytes:
    if data[:4] != _JCA_MAGIC:
        return data
    import jca_crypt
    import media_tool
    try:
        out = jca_crypt.decrypt_bytes(data, None)
        if media_tool._looks_like_media(out) or media_tool._looks_like_text_config(out):
            return out
    except Exception:
        pass
    key = media_tool.detect_jca_key(data)
    if key is None:
        return data
    try:
        return jca_crypt.decrypt_bytes(data, jca_crypt.CUSTOM_KEYS.get(key))
    except Exception:
        return data


def _active_mesh_refs(text: str) -> list[str]:
    """MeshFile basenames from active (non-commented) CAS lines only.

    Race07 `.cas` files keep disabled parts behind `//` comments; scanning raw
    text reported them as missing dependencies (19/19 Amazon and 22/22 Mini
    unresolved refs in the whole-game batch). Block comments are handled too.
    """
    refs: list[str] = []
    in_block = False
    for line in text.splitlines():
        stripped = line.strip()
        if in_block:
            if "*/" in stripped:
                in_block = False
            continue
        if stripped.startswith("//"):
            continue
        if stripped.startswith("/*"):
            if "*/" not in stripped:
                in_block = True
            continue
        refs.extend(re.findall(r"MeshFile\s*=\s*([\w\-.<>]+)", line, re.I))
    return refs


def _expand_includes(path: Path, data: bytes,
                     seen: frozenset[Path] = frozenset()) -> bytes:
    """Expand nested `.car`/`.inccar` include chains.

    Nine Race07 `.inccar` files (Caterham, RadicalSR3, RadicalSR4) include
    another `.inccar`; a single-pass expansion left a live `include=` line in
    the converted `.car` and failed structural validation.
    """
    lines = data.decode("latin-1").splitlines(keepends=True)
    out: list[str] = []
    for line in lines:
        match = re.match(r"^\s*include\s*=\s*(.+?)\s*$", line, re.I)
        if match:
            included = (path.parent /
                        match.group(1).replace("\\", "/")).resolve()
            if included.is_file() and included not in seen:
                child = frozenset(seen | {included})
                out.append(_expand_includes(
                    included, _decrypt(included.read_bytes()), child).decode("latin-1"))
            continue
        out.append(line)
    return "".join(out).encode("latin-1")


def convert_car(source: str | Path, target: str | Path,
                asset_index=None) -> dict:
    """Convert one Race07 car directory into a GTR2 car directory."""
    src = Path(source)
    dst = Path(target)
    if not src.is_dir():
        return {"error": "source not a directory"}
    name = src.name
    dst.mkdir(parents=True, exist_ok=True)
    report = {"car": name, "meshes": 0, "failed_meshes": [],
              "archive_members": 0, "car_stubs": 0, "adapted": {},
              "resolved_corpus": [], "unresolved_cas_refs": [],
              "conflicting_duplicates": [],
              "textures": 0, "materials": 0, "animations": 0}
    materials: set[str] = set()

    archive_entries: dict[str, tuple[str, bytes]] = {}
    configs: dict[Path, bytes] = {}
    for path in sorted(src.rglob("*")):
        if not path.is_file():
            continue
        data = _decrypt(path.read_bytes())
        suffix = path.suffix.lower()
        if suffix == ".gmt":
            try:
                gmt = parse_gmt(path.name, data=data)
            except Exception:
                report["failed_meshes"].append(str(path))
                continue
            materials.update(m.name for m in gmt.materials if m.name)
            report["meshes"] += 1
            _add_archive(archive_entries, path.name, data, report)
        elif suffix in _IMAGE_EXT:
            report["textures"] += 1
            _add_archive(archive_entries, path.name, data, report)
        else:
            configs[path.relative_to(src)] = data
            if suffix == ".ani":
                report["animations"] += 1
    report["materials"] = len(materials)

    # Expand .car includes into standalone files.
    car_files = {}
    for rel, data in configs.items():
        if rel.suffix.lower() != ".car":
            continue
        source_file = (src / rel).resolve()
        car_files[rel] = _expand_includes(
            source_file, data, frozenset({source_file}))
        report["car_stubs"] += 1

    # Copy configs, applying template-free rewrites and adding only keys that
    # are genuinely absent; Race07 files already carry many "GTR2-only" keys
    # with real values that must not be overwritten.
    import gtl_to_gtr2 as gtl
    templates = _find_gtr2_templates()
    for rel, data in configs.items():
        if rel.suffix.lower() == ".car" or rel.suffix.lower() == ".cas":
            continue
        try:
            out, change = _adapt_config(rel.name, data, templates.get(rel.suffix.lower()))
        except Exception as exc:
            out, change = data, {"error": str(exc)}
        report["adapted"][rel.suffix.lower()] = change
        _write(dst / rel, out)

    for rel, data in car_files.items():
        try:
            data, change = _adapt_config(rel.name, data, templates.get(".car"))
        except Exception as exc:
            data, change = data, {"error": str(exc)}
        report["adapted"][".car"] = change
        _write(dst / rel, data)

    # Reference the archive from every .cas, resolving shared meshes if needed.
    archive = dst / f"{name}.gtr"
    corpus_index = None
    for rel, data in configs.items():
        if rel.suffix.lower() != ".cas":
            continue
        text = data.decode("latin-1")
        if f"MASFile={name}.gtr" not in text:
            lines = text.splitlines(keepends=True)
            idx = 0
            for i, line in enumerate(lines):
                if re.match(r"^\s*SearchPath=", line, re.I):
                    idx = i + 1
            lines.insert(idx, f" MASFile={name}.gtr\r\n")
            data = "".join(lines).encode("latin-1")
            text = data.decode("latin-1")
        for ref in _active_mesh_refs(text):
            if ref.lower() in archive_entries:
                continue
            if "<" in ref:
                # Style selector: the engine substitutes <n> from the setup.
                # Accept local numbered variants, otherwise resolve numbered
                # variants from the shared corpus (variant cars such as
                # `Zonda_ R_GT` ship no meshes of their own).
                stem = ref.split("<", 1)[0].lower()
                pattern = re.compile(r"^" + re.escape(stem) + r"\d+\.gmt$")
                if any(pattern.match(name) for name in archive_entries):
                    continue
                if corpus_index is None:
                    if asset_index is not None:
                        corpus_index = asset_index
                    else:
                        from corpus_assets import AssetIndex
                        corpus_index = AssetIndex(
                            [src.parent.parent], suffixes=(".gmt",),
                            decrypt=_decrypt)
                added = False
                for variant in sorted(name for name in corpus_index.by_name
                                      if pattern.match(name))[:8]:
                    found = corpus_index.resolve(variant, allow_corpus=True)
                    if found.status == "unique":
                        _add_archive(archive_entries, variant, found.data, report)
                        report["resolved_corpus"].append(
                            {"ref": variant, "source": str(found.path)})
                        added = True
                if not added:
                    report["unresolved_cas_refs"].append(ref)
                continue
            if corpus_index is None:
                if asset_index is not None:
                    corpus_index = asset_index
                else:
                    from corpus_assets import AssetIndex
                    corpus_index = AssetIndex([src.parent.parent],
                                              suffixes=(".gmt",),
                                              decrypt=_decrypt)
            resolved = corpus_index.resolve(ref, allow_corpus=True)
            if resolved.status == "unique":
                _add_archive(archive_entries, ref, resolved.data, report)
                report["resolved_corpus"].append(
                    {"ref": ref, "source": str(resolved.path)})
            else:
                report["unresolved_cas_refs"].append(ref)
        _write(dst / rel, data)

    # Rewrite the archive after corpus fallbacks were added.
    entries = [mas_tool.Entry(name=n, offset=0, size=len(d), zsize=0, data=d)
               for n, d in archive_entries.values()]
    mas_tool.write_archive(archive, entries, mas_type=0)
    report["archive_members"] = len(entries)
    try:
        from vehicle_physics_checks import analyze
        report["physics"] = analyze(dst)
    except Exception as exc:
        report["physics"] = {"error": repr(exc)}
    return report


def _adapt_config(name: str, data: bytes, template: bytes | None) -> tuple[bytes, dict]:
    """Apply template-free rewrites, then add only absent GTR2 keys."""
    import gtl_to_gtr2 as gtl
    suffix = Path(name).suffix.lower()
    if suffix in (".eng", ".grb") and template is not None:
        from text_convert import convert_phys_config
        out = convert_phys_config(data, template)
        if out is None:
            out = data
        return out, {"phys_values_transferred": out != data}
    out, change = gtl.convert_config_bytes(name, data, None)
    key_map = {".car": gtl.GTR2_CAR_ONLY_KEYS,
               ".hdc": gtl.GTR2_HDC_ONLY_KEYS,
               ".aud": gtl.GTR2_AUD_ONLY_KEYS}
    added = 0
    if suffix in key_map and template is not None:
        present = gtl.gdb_key_values(out)
        tvals = gtl.gdb_key_values(template)
        for key in key_map[suffix]:
            if key not in present and key in tvals:
                out = gtl._set_gdb_key(out, key, tvals[key])
                added += 1
    elif suffix == ".tyr":
        present = gtl.gdb_key_values(out)
        for key, value in gtl.GTR2_TYR_CONSTANTS.items():
            if key not in present:
                out = gtl._set_gdb_key(out, key, value)
                added += 1
    change = dict(change)
    change["keys_added_only_if_absent"] = added
    return out, change


def _add_archive(entries: dict[str, tuple[str, bytes]], name: str, data: bytes,
                 report: dict | None = None) -> None:
    key = name.lower()
    if key in entries:
        if hashlib.sha256(entries[key][1]).digest() != hashlib.sha256(data).digest():
            if report is not None:
                report["conflicting_duplicates"].append(name)
        return
    entries[key] = (name, data)


def _write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def _index_corpus_gmts(src: Path) -> dict[str, list[Path]]:
    root = src.parent.parent
    index: dict[str, list[Path]] = {}
    for path in root.rglob("*.gmt"):
        if path.is_file():
            index.setdefault(path.name.lower(), []).append(path)
    return index


def _find_gtr2_templates() -> dict[str, bytes]:
    root = Path(__file__).resolve().parent.parent / "GTR2Steam" / "GameData" / "Teams"
    found: dict[str, bytes] = {}
    if not root.is_dir():
        return found
    for suffix in (".car", ".hdc", ".aud", ".eng", ".grb"):
        for path in sorted(root.rglob("*" + suffix)):
            if path.is_file():
                found[suffix] = path.read_bytes()
                break
    return found


def validate_output(target: str | Path) -> dict:
    """Structural validation of a converted GTR2 car tree."""
    import struct
    import gtl_to_gtr2 as gtl
    dst = Path(target)
    result = {"ok": True, "errors": [], "gmt_count": 0, "members": 0}
    archives = list(dst.glob("*.gtr"))
    if len(archives) != 1:
        result["ok"] = False
        result["errors"].append(f"expected one .gtr archive, found {len(archives)}")
        return result
    archive = archives[0]
    result["archive"] = archive.name
    mtype, entries = mas_tool.read_archive(archive)
    if mtype != 0:
        result["ok"] = False
        result["errors"].append(f"archive type {mtype} != 0")
    result["members"] = len(entries)
    isi = bytes.fromhex("c8cfd2d8ced8e6c3d6ded8bebba7bf90")
    for e in entries:
        if e.data and e.data[:4] == _JCA_MAGIC:
            result["ok"] = False
            result["errors"].append(f"encrypted member {e.name}")
        if not e.name.lower().endswith(".gmt") or not e.data:
            continue
        result["gmt_count"] += 1
        if len(e.data) < 0x174 or e.data[8:24] != isi:
            result["ok"] = False
            result["errors"].append(f"bad GMT magic {e.name}")
            continue
        count, first = struct.unpack_from("<II", e.data, 0x16C)
        if not (0 < count <= 256 and first >= 0x174 and first + count * 108 <= len(e.data)):
            result["ok"] = False
            result["errors"].append(f"bad GMT mesh table {e.name}")
    cars = 0
    for p in dst.rglob("*"):
        if not p.is_file():
            continue
        data = p.read_bytes()
        if data[:4] == _JCA_MAGIC and p.suffix.lower() != ".gtr":
            result["ok"] = False
            result["errors"].append(f"encrypted config {p}")
        if p.suffix.lower() == ".car":
            cars += 1
            text = data.decode("latin-1")
            if re.search(r"(?mi)^\s*include\s*=", text):
                result["ok"] = False
                result["errors"].append(f"unexpanded include in {p}")
            missing = [k for k in gtl.GTR2_CAR_ONLY_KEYS
                       if k not in gtl.gdb_key_values(data)]
            if missing:
                result["ok"] = False
                result["errors"].append(f"{p}: missing car keys {missing}")
        elif p.suffix.lower() == ".cas":
            if f"MASFile={archive.name}" not in data.decode("latin-1"):
                result["ok"] = False
                result["errors"].append(f"{p}: missing MASFile reference")
    result["cars"] = cars
    return result


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source")
    ap.add_argument("target")
    args = ap.parse_args(argv)
    print(convert_car(args.source, args.target))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
