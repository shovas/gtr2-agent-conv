#!/usr/bin/env python3
"""Inventory source simulator files and archive members without extraction.

The compact scope and summary are committed under ``progress/``. Detailed
JSONL census evidence is written outside the repository into the sibling
gtr2-project-archive. Source roots are read-only; archive payloads are not
extracted or copied.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import struct
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

import gsc_exe_tool
import mas_tool
from corpus_paths import CORPUS_ROOT

PROJECT = Path(__file__).resolve().parent
CATALOG_PATH = PROJECT / "progress" / "catalog.json"
DEFAULT_SCOPE = PROJECT / "progress" / "file_inventory_scope.json"
DEFAULT_EVIDENCE_DIR = PROJECT.parent / "gtr2-project-archive" / "conversion-reports" / "inventory"
ARCHIVE_SUFFIXES = {".mas", ".gtr", ".gtl", ".bmw", ".gfc"}
ZIP_SUFFIXES = {".zip", ".zipx", ".jar"}
RAR_SUFFIXES = {".rar"}
LIBARCHIVE_SUFFIXES = {".cab", ".msi"}
OPAQUE_PACKAGE_SUFFIXES = {".pak", ".gpk"}
RAR_MAGIC = (b"Rar!\x1a\x07\x00", b"Rar!\x1a\x07\x01\x00")
AXS_MAGIC = gsc_exe_tool.CONTAINER_MAGIC
DEFAULT_RULES = PROJECT / "progress" / "file_category_rules.json"


def _read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object in {path}")
    return value


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def build_scope(catalog: dict[str, Any], corpus_root: Path) -> dict[str, Any]:
    """Build the title/root registry, preserving shared and duplicate roots."""
    root_map: dict[str, dict[str, Any]] = {}
    products: list[dict[str, Any]] = []
    for product in catalog.get("products", []):
        product_roots: list[dict[str, str]] = []
        for role, field in (("primary", "source_roots"), ("alias", "additional_corpus_aliases")):
            for root_name in product.get(field, []):
                record = root_map.setdefault(root_name, {
                    "root_id": root_name,
                    "relative_path": root_name,
                    "product_ids": [],
                    "roles": [],
                })
                if product["id"] not in record["product_ids"]:
                    record["product_ids"].append(product["id"])
                if role not in record["roles"]:
                    record["roles"].append(role)
                product_roots.append({"root_id": root_name, "role": role})
        exists = bool(product_roots) and all(
            (corpus_root / root["root_id"]).is_dir() for root in product_roots
        )
        products.append({
            "id": product["id"],
            "title": product["title"],
            "family": product.get("family"),
            "product_type": product.get("product_type"),
            "corpus_id": product.get("corpus_id"),
            "catalog_corpus_state": product.get("corpus_state", "unknown"),
            "roots": product_roots,
            "same_content_as": product.get("same_content_as"),
            "inventory_scope_state": "present" if exists else (
                "absent" if not product_roots else "root_missing"
            ),
        })

    roots: list[dict[str, Any]] = []
    for root_name, record in sorted(root_map.items(), key=lambda pair: pair[0].casefold()):
        present = (corpus_root / root_name).is_dir()
        roots.append({
            **record,
            "product_ids": sorted(record["product_ids"]),
            "roles": sorted(record["roles"]),
            "observed_state": "present" if present else "missing",
            "scan_status": "not_scanned" if present else "blocked_root_missing",
            "shared_product_root": len(record["product_ids"]) > 1,
            "content_dedupe_group": (
                "f12000-identical-copy" if root_name in {"F12000", "F1CS2000"} else None
            ),
        })

    product_state_counts: dict[str, int] = {}
    for product in products:
        key = product["inventory_scope_state"]
        product_state_counts[key] = product_state_counts.get(key, 0) + 1
    return {
        "schema_version": 1,
        "status": "scope_reconciled_not_scanned",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "scope_open": bool(catalog.get("scope_open", True)),
        "corpus_root_label": "corpus_paths.CORPUS_ROOT (absolute path omitted)",
        "target": {
            "id": catalog.get("target", {}).get("id", "gtr2"),
            "source_game": False,
            "source_roots": catalog.get("target", {}).get("source_roots", []),
        },
        "summary": {
            "products_total": len(products),
            "products_present": product_state_counts.get("present", 0),
            "products_absent": product_state_counts.get("absent", 0),
            "products_root_missing": product_state_counts.get("root_missing", 0),
            "unique_source_roots": len(roots),
            "present_source_roots": sum(r["observed_state"] == "present" for r in roots),
            "missing_source_roots": sum(r["observed_state"] != "present" for r in roots),
            "roots_with_multiple_products": sum(r["shared_product_root"] for r in roots),
            "known_content_duplicate_roots": sum(r["content_dedupe_group"] is not None for r in roots),
            "additional_alias_roots": sum("alias" in r["roles"] for r in roots),
        },
        "products": products,
        "source_roots": roots,
        "unresolved_scope": catalog.get("unresolved_scope", []),
        "source_sha256": {
            rel: hashlib.sha256((PROJECT / rel).read_bytes()).hexdigest()
            for rel in (
                "progress/catalog.json",
                "knowledge/SOURCES.md",
                "knowledge/topics/simulator-inventory.md",
            )
        },
    }


def _hint(header: bytes, suffix: str) -> str:
    if header.startswith(b"MZ"):
        return "pe_executable"
    if header.startswith((b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08")):
        return "zip"
    if header.startswith(RAR_MAGIC):
        return "rar"
    if header.startswith(b"DDS "):
        return "dds"
    if header.startswith(b"BM"):
        return "bmp"
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if header.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if header.startswith((b"GIF87a", b"GIF89a")):
        return "gif"
    if header.startswith(b"RIFF"):
        return "riff"
    if header.startswith(b"OggS"):
        return "ogg"
    if header.startswith(b"fLaC"):
        return "flac"
    if header.startswith(b"\x1f\x8b"):
        return "gzip"
    return f"extension:{suffix.lower()}" if suffix else "extensionless_unknown"


def _candidate_archive(path: Path, header: bytes) -> str | None:
    suffix = path.suffix.lower()
    if header.startswith(b"ISc("):
        return "unsupported_installshield_cab"
    if suffix in ARCHIVE_SUFFIXES:
        return "mas_family"
    if suffix in ZIP_SUFFIXES or header.startswith((b"PK\x03\x04", b"PK\x05\x06")):
        return "zip"
    if suffix in RAR_SUFFIXES or header.startswith(RAR_MAGIC):
        return "rar"
    if suffix in LIBARCHIVE_SUFFIXES:
        return "libarchive"
    if suffix == ".asar":
        return "asar"
    if suffix in OPAQUE_PACKAGE_SUFFIXES:
        return "unsupported_container"
    return None


def _walk_files(root: Path, onerror=None) -> Iterator[Path]:
    """Yield files in stable order without following symlinks."""
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False, onerror=onerror):
        dirnames[:] = sorted(
            name for name in dirnames
            if not (Path(dirpath) / name).is_symlink()
        )
        for name in sorted(filenames):
            yield Path(dirpath) / name


def _archive_members(path: Path, kind: str) -> tuple[list[dict[str, Any]], str | None, dict[str, Any]]:
    if kind == "asar":
        with path.open("rb") as archive:
            archive_size = path.stat().st_size
            prefix = archive.read(8)
            if len(prefix) != 8:
                raise ValueError("truncated ASAR header prefix")
            pickle_payload_size, header_pickle_size = struct.unpack("<II", prefix)
            if pickle_payload_size != 4 or header_pickle_size < 8 or header_pickle_size > 64 * 1024 * 1024:
                raise ValueError("invalid or oversized ASAR header pickle")
            if 8 + header_pickle_size > archive_size:
                raise ValueError("ASAR header extends past archive end")
            pickle = archive.read(header_pickle_size)
            if len(pickle) != header_pickle_size:
                raise ValueError("truncated ASAR header pickle")
        payload_size, json_size = struct.unpack_from("<II", pickle)
        if payload_size != header_pickle_size - 4 or json_size > payload_size - 4:
            raise ValueError("invalid ASAR header pickle string bounds")
        try:
            header = json.loads(pickle[8:8 + json_size].decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"invalid ASAR JSON header: {exc}") from exc
        if not isinstance(header, dict) or not isinstance(header.get("files"), dict):
            raise ValueError("ASAR header root must contain a files object")
        data_start = 8 + header_pickle_size
        rows: list[dict[str, Any]] = []
        unpacked_files = 0
        links = 0

        def visit(entries: dict[str, Any], parent: str = "") -> None:
            nonlocal unpacked_files, links
            for name, entry in entries.items():
                if not isinstance(name, str) or not name or name in {".", ".."} or "/" in name or "\\" in name:
                    raise ValueError(f"unsafe ASAR member name: {name!r}")
                if not isinstance(entry, dict):
                    raise ValueError(f"invalid ASAR entry for {name!r}")
                member_name = f"{parent}/{name}" if parent else name
                children = entry.get("files")
                if isinstance(children, dict):
                    rows.append({"name": member_name + "/", "size_bytes": 0,
                                 "compressed_size_bytes": 0, "is_directory": True})
                    visit(children, member_name)
                    continue
                if isinstance(entry.get("link"), str):
                    links += 1
                    continue
                size = entry.get("size")
                if not isinstance(size, int) or isinstance(size, bool) or size < 0:
                    raise ValueError(f"invalid ASAR file size for {member_name!r}")
                if entry.get("unpacked") is True:
                    unpacked_files += 1
                    continue  # the unpacked sibling is independently inventoried as a loose file
                offset_value = entry.get("offset")
                if not isinstance(offset_value, str) or not offset_value.isdecimal():
                    raise ValueError(f"invalid ASAR file offset for {member_name!r}")
                offset = int(offset_value)
                if data_start + offset + size > archive_size:
                    raise ValueError(f"ASAR file extent exceeds archive for {member_name!r}")
                rows.append({"name": member_name, "size_bytes": size,
                             "compressed_size_bytes": size, "is_directory": False})

        visit(header["files"])
        return rows, None, {"archive_format": "asar", "unpacked_file_refs": unpacked_files,
                            "link_refs": links}
    if kind == "mas_family":
        mas_type, entries = mas_tool.read_archive(path, read_data=False)
        return ([{"name": e.name, "size_bytes": int(e.size), "compressed_size_bytes": int(e.zsize)}
                 for e in entries], None, {"archive_format": f"mas_type_{mas_type}"})
    if kind == "zip":
        with zipfile.ZipFile(path) as archive:
            rows = [{"name": e.filename, "size_bytes": int(e.file_size),
                     "compressed_size_bytes": int(e.compress_size),
                     "is_directory": e.is_dir()} for e in archive.infolist()]
        return rows, None, {"archive_format": "zip"}
    if kind in {"rar", "libarchive"}:
        completed = subprocess.run(
            ["lsar", "-j", "-nr", str(path)],
            check=True, capture_output=True, text=True, timeout=120,
        )
        listing = json.loads(completed.stdout)
        rows = []
        for entry in listing.get("lsarContents", []):
            name = entry.get("XADFileName")
            if not isinstance(name, str):
                continue
            attrs = int(entry.get("RARAttributes", 0) or 0)
            rows.append({
                "name": name,
                "size_bytes": int(entry.get("XADFileSize", 0) or 0),
                "compressed_size_bytes": int(entry.get("XADCompressedSize", 0) or 0),
                "is_directory": bool(attrs & 0x10),
            })
        archive_format = path.suffix.lower().lstrip(".") or "libarchive_detected"
        return rows, None, {"archive_format": archive_format, "lsar_version": "1.10.7"}
    raise ValueError(f"unsupported archive kind: {kind}")


def _contains_stream_magic(path: Path, magic: bytes) -> bool:
    overlap = max(len(magic) - 1, 0)
    tail = b""
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                return False
            block = tail + chunk
            if magic in block:
                return True
            tail = block[-overlap:] if overlap else b""


def _member_row(root_id: str, archive_rel: str, member: dict[str, Any], index: int,
                archive_kind: str) -> dict[str, Any]:
    name = str(member["name"])
    is_dir = bool(member.get("is_directory", False))
    return {
        "record_id": f"{root_id}|member|{archive_rel}|{index}",
        "record_kind": "archive_directory" if is_dir else "archive_member",
        "root_id": root_id,
        "relative_path": f"{archive_rel}::{name}",
        "archive_relative_path": archive_rel,
        "member_name": name,
        "archive_reader": archive_kind,
        "extension": Path(name).suffix.lower(),
        "size_bytes": int(member.get("size_bytes", 0) or 0),
        "compressed_size_bytes": int(member.get("compressed_size_bytes", 0) or 0),
        "parse_status": "listed",
    }


def _record_path(row: dict[str, Any]) -> str:
    return " ".join(str(row.get(key, "")) for key in (
        "root_id", "relative_path", "archive_relative_path", "member_name",
        "resource_name", "resource_section",
    )).replace("\\", "/").lower()


def _domain(row: dict[str, Any], category: str) -> str:
    path = _record_path(row).strip()
    if any(token in path for token in ("locations/", "tracks/", "::track", "track.", "track_")):
        return "track"
    if any(token in path for token in ("vehicles/", "teams/", "::vehicles/", "::teams/", "car_")):
        return "vehicle"
    if "talent/" in path or "::talent/" in path:
        return "talent"
    if any(token in path for token in (
        "championship", "userdata", "/seasondata/", "sim_official", "/classes/",
        "/series/", "/global/", "sim_specials",
    )):
        return "session_global"
    if category == "runtime_dependency":
        return "runtime"
    if category in {"ui_menu", "audio_config", "audio_media_bank"} or any(
        token in path for token in ("/uidata/", "/audio/", "/sounds/", "/music/")
    ):
        return "shared_game"
    return "unknown"


def _source_role(row: dict[str, Any]) -> str:
    path = _record_path(row)
    if any(token in path for token in ("userdata/", "replayfridge/", "/motec/")):
        return "runtime_user_data"
    if any(token in path for token in ("/support/", "/directx/", "setup/", "/eula/", "/manual/")):
        return "installer_or_documentation_support"
    if any(token in path for token in ("/gamedata/", "/season", "/options/", "/audio/", "/sounds/")):
        return "game_content_or_install_data"
    return "unknown"


def classify_record(row: dict[str, Any]) -> dict[str, Any]:
    """Assign one physical-file category and a separate logical content domain."""
    kind = row.get("record_kind")
    if kind == "archive_directory":
        return {
            "primary_category": None,
            "content_domains": [],
            "source_role": _source_role(row),
            "classification_tags": [],
            "classification_status": "non_file_directory_entry",
            "classification_rule_id": "directory.not_a_file",
            "classification_confidence": "high",
        }

    path = _record_path(row).strip()
    ext = str(row.get("extension") or "").lower()
    leaf_path = str(row.get("member_name") or row.get("resource_name")
                    or row.get("relative_path") or "")
    basename = leaf_path.replace("\\", "/").rsplit("::", 1)[-1].rsplit("/", 1)[-1].strip().lower()
    archive_kind = row.get("archive_kind")
    if kind == "loose_file" and archive_kind:
        category, rule, confidence = "archive_container", "archive.wrapper", "high"
    elif "msdia71_dll" in path:
        category, rule, confidence = "runtime_dependency", "runtime.installer_code_payload", "medium"
    elif ".msi::" in path:
        category, rule, confidence = "configuration_other", "installer.msi_internal_stream", "medium"
    elif "java/" in path and basename in {"copyright", "license"}:
        category, rule, confidence = "documentation_localization", "runtime.license_document", "medium"
    elif "java/" in path:
        category, rule, confidence = "runtime_dependency", "runtime.java_distribution_resource", "medium"
    elif basename == ".ds_store":
        category, rule, confidence = "configuration_other", "support.os_metadata", "medium"
    elif basename.startswith(".hide_from_image_selector"):
        category, rule, confidence = "ui_menu", "ui.image_selector_marker", "medium"
    elif (row.get("root_id") == "SportsCarGtUsa" and kind == "loose_file"
          and basename in {"gizmo.frn", "options.frn"}):
        category, rule, confidence = "ui_menu", "ui.scgt_localized_bitmap_resources", "medium"
    elif "userdata/" in path and "_bak" in basename:
        category, rule, confidence = "configuration_other", "configuration.user_backup", "medium"
    elif basename in {"copyright", "license", "readme"}:
        category, rule, confidence = "documentation_localization", "documentation.named_support_file", "medium"
    elif "seasontool/version" in path:
        category, rule, confidence = "configuration_other", "configuration.version_marker", "medium"
    elif ext in {".exe", ".dll", ".ocx", ".sys", ".vxd", ".class", ".ax", ".asi", ".drv", ".xpg", ".icu", ".uc", ".hdi", ".ex_"} or row.get("format_hint") == "pe_executable":
        category, rule, confidence = "runtime_dependency", "runtime.executable_or_code", "high"
    elif ext in {".msm", ".cab", ".msi", ".zip", ".zipx", ".jar", ".rar", ".mas", ".gtr", ".gtl", ".bmw", ".gfc"} and kind != "loose_file":
        category, rule, confidence = "archive_container", "archive.nested_installer_member", "medium"
    elif ext == ".js":
        category, rule, confidence = "runtime_dependency", "runtime.embedded_script", "medium"
    elif ext in {".js", ".map"} and ".asar::" in path:
        category, rule, confidence = "runtime_dependency", "runtime.asar_code_or_source_map", "medium"
    elif ext == ".dat" and ("seasontool/" in path or any(token in path for token in (".jar::", ".zip::"))):
        category, rule, confidence = "runtime_dependency", "runtime.embedded_data", "medium"
    elif ext == ".dat" and ("motec/" in path or "telemetry/" in path):
        category, rule, confidence = "replay_telemetry", "replay.telemetry_path_context", "medium"
    elif ext == ".dat" and any(token in path for token in ("options/", "support/", "uninstall/", "config.dat")):
        category, rule, confidence = "configuration_other", "configuration.data_path_context", "medium"
    elif ext == ".mc" and "dat/matrix.mc" in path:
        category, rule, confidence = "configuration_other", "configuration.compressed_matrix_data", "medium"
    elif (ext == ".mag" and basename == "pmbeltite.mag") or (basename == "sdf" and "map.mas::sdf" in path):
        category, rule, confidence = "texture_material", "visual.asset_signature_probe", "high"
    elif ext == ".mb" and basename == "grassshader.mb":
        category, rule, confidence = "texture_material", "visual.shader_scene_context", "medium"
    elif "motec/interpreter/" in path and ext in {".bi1", ".cf1"}:
        category, rule, confidence = "runtime_dependency", "runtime.motec_interpreter_data", "medium"
    elif ext in {".bik", ".cin", ".smk", ".avi", ".mp4", ".mpeg", ".mpg", ".wmv", ".mov", ".mkv"}:
        category, rule, confidence = "video_presentation", "media.video_extension", "high"
    elif ("uidata" in path or "/ui/" in path or "\\ui\\" in path
          or "/options/screens/" in path or "menu" in path or "icon" in path) and ext:
        category, rule, confidence = "ui_menu", "context.ui_path", "high"
    elif ext in {".uit", ".gfx", ".apt", ".asset", ".ttf", ".fon", ".ico", ".cur", ".osc", ".lay", ".fnt"}:
        category, rule, confidence = "ui_menu", "ui.layout_extension", "high"
    elif ext in {".ffn", ".eot", ".woff", ".woff2"} or (ext == ".svg" and ".asar::" in path):
        category, rule, confidence = "ui_menu", "ui.font_or_vector_asset", "high"
    elif ext in {".gmt", ".mts", ".vrl", ".obj", ".m3d", ".ply", ".cdb", ".x", ".hat", ".max"}:
        category, rule, confidence = "geometry_mesh", "geometry.extension", "high"
    elif ext in {".dds", ".tga", ".bmp", ".jpg", ".jpeg", ".png", ".gif", ".tif", ".tiff", ".psd", ".xcf", ".psh", ".vsh", ".tec", ".pcx", ".fx", ".bss", ".wmf"} or row.get("format_hint") in {"bmp", "dds", "png", "jpeg", "gif"}:
        category, rule, confidence = "texture_material", "visual_asset.extension", "high"
    elif ext in {".anm", ".lma", ".fxm", ".fxa", ".ani", ".cam"} or "driver_anim" in basename:
        category, rule, confidence = "animation_camera", "animation_camera.extension", "high"
    elif ext in {".aud", ".sfx", ".cft", ".fod"}:
        category, rule, confidence = "audio_config", "audio_config.extension", "high"
    elif ext in {".wav", ".mp3", ".ogg", ".flac", ".wma", ".ac3", ".mid", ".dls", ".sbk", ".sfk"}:
        category, rule, confidence = "audio_media_bank", "audio_media.extension", "high"
    elif ext in {".trg", ".spf"}:
        category, rule, confidence = "audio_config", "audio_config.sound_scene", "medium"
    elif ext in {".hdr", ".dat", ".sdt", ".map", ".dbg", ".evt", ".bn", ".nam", ".pk"} and any(token in path for token in ("audio", "sound", "music", "commentary")):
        category, rule, confidence = "audio_media_bank", "audio_bank.context", "medium"
    elif ext in {".vcr", ".lap", ".tvw", ".chl", ".ld", ".vws"}:
        category, rule, confidence = "replay_telemetry", "replay.telemetry_extension", "medium"
    elif ext in {".cpp", ".hpp"}:
        category, rule, confidence = "runtime_dependency", "runtime.source_code", "medium"
    elif ext == ".csi" and ("commentary/" in path or "eventdat/" in path):
        category, rule, confidence = "audio_config", "audio_config.commentary_event_data", "medium"
    elif ext in {".blt", ".stc", ".gar", ".bat", ".url", ".dep", ".cf1"}:
        category, rule, confidence = "configuration_other", "configuration.support_or_user_data", "medium"
    elif ext in {".xls", ".lng", ".fre", ".bmh", ".uni"}:
        category, rule, confidence = "documentation_localization", "documentation.localization_or_reference", "medium"
    elif ext == ".apm" and "autorun" in path:
        category, rule, confidence = "ui_menu", "ui.autorun_resource", "medium"
    elif ext in {".html", ".htm", ".pdf", ".rtf", ".doc", ".docx", ".chm", ".hlp", ".dic", ".css", ".dtd", ".csv"} or basename == "readme":
        category, rule, confidence = "documentation_localization", "documentation.extension", "medium"
    elif ext in {
        ".veh", ".car", ".hdv", ".hdc", ".eng", ".grb", ".dmg", ".hed", ".pm", ".sp",
        ".tbc", ".tyr", ".gen", ".cas", ".aiw", ".gdb", ".scn", ".trk", ".tdf",
        ".rcd", ".svm", ".rcs", ".rfm", ".plr", ".cfg", ".scr", ".clf", ".set",
        ".prl", ".prt", ".ini", ".xml", ".json", ".txt", ".log", ".properties",
        ".phs", ".skin", ".skn", ".flt", ".pit", ".lot", ".djs", ".const", ".tgq",
        ".grd", ".inccar", ".srs", ".vhs", ".ddb", ".ffp", ".ctl", ".tweakhdc",
        ".tweaktyr", ".sci", ".caf", ".ifl", ".vdf", ".spt", ".gal", ".scp",
        ".tod", ".db", ".bin", ".inf", ".cat", ".ger", ".jfc", ".policy",
        ".default", ".plugin", ".mf", ".list", ".h", ".se", ".98", ".bi_ddpatch",
        ".dst", ".dsi", ".cch", ".bch", ".cnt", ".dtd", ".cif", ".gtt", ".dsa",
        ".template", ".nfo", ".w2k", ".cpl", ".csp", ".pf", ".rsa", ".sf",
        ".bak", ".tmp", ".lnk", ".ufo", ".inx", ".sxsuninstallca", ".ac5c47a1_465c_4e14_9b55_91053841ee6c",
    }:
        category, rule, confidence = "configuration_other", "configuration.extension", "medium"
    elif row.get("record_kind") == "embedded_resource" and ext in {".index", ".keyman"}:
        category, rule, confidence = "runtime_dependency", "embedded.resource_index", "medium"
    elif row.get("record_kind") == "embedded_resource":
        category, rule, confidence = "runtime_dependency", "embedded.resource_record", "medium"
    elif ".jar::" in path or ".zip::" in path:
        category, rule, confidence = "runtime_dependency", "runtime.embedded_package_resource", "medium"
    else:
        category, rule, confidence = "other_unclassified", "fallback.unclassified", "low"
    domain = _domain(row, category)
    tags = []
    if archive_kind and "sound" in path:
        tags.append("sound_bank_container")
    if archive_kind and str(archive_kind).startswith("unsupported"):
        tags.append("member_list_unavailable")
    return {
        "primary_category": category,
        "content_domains": [domain],
        "source_role": _source_role(row),
        "classification_tags": tags,
        "classification_status": "unclassified" if category == "other_unclassified" else "classified",
        "classification_rule_id": rule,
        "classification_confidence": confidence,
    }


def classify_census(census_path: Path, output_path: Path, summary_path: Path,
                    rules_path: Path = DEFAULT_RULES) -> dict[str, Any]:
    rules = _read_json(rules_path)
    rule_hash = _sha256(rules_path)
    counts: dict[str, int] = {}
    domains: dict[str, int] = {}
    status_counts: dict[str, int] = {}
    root_counts: dict[str, dict[str, int]] = {}
    row_count = 0
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{output_path.name}.", suffix=".tmp", dir=output_path.parent)
    os.close(fd)
    try:
        with gzip.open(census_path, "rt", encoding="utf-8") as source, open(temporary, "wb") as raw:
            with gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0) as compressed:
                for line in source:
                    row = json.loads(line)
                    result = classify_record(row)
                    row.update(result)
                    compressed.write((json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8"))
                    row_count += 1
                    category = result["primary_category"] or "non_file_directory_entry"
                    counts[category] = counts.get(category, 0) + 1
                    root_id = str(row.get("root_id") or "unknown")
                    per_root = root_counts.setdefault(root_id, {})
                    per_root[category] = per_root.get(category, 0) + 1
                    status_counts[result["classification_status"]] = status_counts.get(result["classification_status"], 0) + 1
                    for domain in result["content_domains"]:
                        domains[domain] = domains.get(domain, 0) + 1
        os.replace(temporary, output_path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    summary = {
        "schema_version": 1,
        "status": "classified_with_unresolved" if counts.get("other_unclassified", 0) else "classified",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "input_path": census_path.name,
        "input_sha256": _sha256(census_path),
        "rules_path": rules_path.name,
        "rules_sha256": rule_hash,
        "output_path": output_path.name,
        "output_sha256": _sha256(output_path),
        "output_bytes": output_path.stat().st_size,
        "rows": row_count,
        "primary_category_counts": dict(sorted(counts.items())),
        "source_root_category_counts": {
            root: dict(sorted(values.items()))
            for root, values in sorted(root_counts.items())
        },
        "content_domain_counts": dict(sorted(domains.items())),
        "classification_status_counts": dict(sorted(status_counts.items())),
        "category_definitions": rules.get("primary_categories", []),
    }
    _atomic_json(summary_path, summary)
    return summary


def scan_scope(scope: dict[str, Any], corpus_root: Path) -> tuple[Iterator[dict[str, Any]], dict[str, Any]]:
    """Return a one-pass census iterator and summary for the scope roots."""
    roots = [r for r in scope.get("source_roots", []) if r.get("observed_state") == "present"]
    summary: dict[str, Any] = {
        "schema_version": 1,
        "scope_status": "complete" if scope.get("summary", {}).get("missing_source_roots", 0) == 0 else "partial",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "scope_sha256": hashlib.sha256(json.dumps(scope, sort_keys=True).encode()).hexdigest(),
        "products_total": scope.get("summary", {}).get("products_total"),
        "source_roots_total": len(roots),
        "source_roots_complete": 0,
        "source_roots_partial": 0,
        "loose_files": 0,
        "archive_containers": 0,
        "archive_members": 0,
        "archive_directories": 0,
        "unsupported_containers": 0,
        "embedded_resource_tables": 0,
        "embedded_resources": 0,
        "archive_errors": [],
        "root_results": [],
        "extension_counts": {},
        "signature_hints": {},
    }

    def iterator() -> Iterator[dict[str, Any]]:
        for root_info in roots:
            root_id = root_info["root_id"]
            root = corpus_root / root_info["relative_path"]
            root_counts = {"root_id": root_id, "loose_files": 0, "archive_containers": 0,
                           "archive_members": 0, "archive_directories": 0,
                           "unsupported_containers": 0,
                           "embedded_resource_tables": 0, "embedded_resources": 0,
                           "errors": []}
            walk_errors: list[dict[str, str]] = []
            for path in _walk_files(root, onerror=lambda exc: walk_errors.append({
                "root_id": root_id,
                "path": str(Path(exc.filename).relative_to(root)) if exc.filename else ".",
                "error": f"{type(exc).__name__}: {exc}",
            })):
                relative = path.relative_to(root).as_posix()
                try:
                    is_link = path.is_symlink()
                    stat = path.lstat()
                    size = int(stat.st_size)
                    header = b""
                    if not is_link:
                        with path.open("rb") as handle:
                            header = handle.read(16)
                    suffix = path.suffix.lower()
                    hint = _hint(header, suffix)
                    archive_kind = None if is_link else _candidate_archive(path, header)
                    loose = {
                        "record_id": f"{root_id}|loose|{relative}",
                        "record_kind": "loose_file",
                        "root_id": root_id,
                        "relative_path": relative,
                        "extension": suffix,
                        "size_bytes": size,
                        "signature_hex": header.hex(),
                        "format_hint": hint,
                        "is_symlink": is_link,
                        "archive_kind": archive_kind,
                    }
                    yield loose
                    root_counts["loose_files"] += 1
                    summary["loose_files"] += 1
                    ext_key = suffix or "<no-extension>"
                    summary["extension_counts"][ext_key] = summary["extension_counts"].get(ext_key, 0) + 1
                    summary["signature_hints"][hint] = summary["signature_hints"].get(hint, 0) + 1

                    if archive_kind:
                        root_counts["archive_containers"] += 1
                        summary["archive_containers"] += 1
                        if archive_kind.startswith("unsupported"):
                            root_counts["unsupported_containers"] += 1
                            summary["unsupported_containers"] += 1
                        else:
                            try:
                                members, _unused, meta = _archive_members(path, archive_kind)
                                # Wrapper is the loose-file row; member rows retain
                                # the reader format separately.
                                for index, member in enumerate(members):
                                    row = _member_row(root_id, relative, member, index, archive_kind)
                                    row["archive_format"] = meta.get("archive_format")
                                    yield row
                                    if row["record_kind"] == "archive_directory":
                                        root_counts["archive_directories"] += 1
                                        summary["archive_directories"] += 1
                                    else:
                                        root_counts["archive_members"] += 1
                                        summary["archive_members"] += 1
                            except Exception as exc:  # preserve unreadable wrappers as evidence
                                err = {"root_id": root_id, "archive": relative,
                                       "archive_kind": archive_kind,
                                       "error": f"{type(exc).__name__}: {exc}"}
                                root_counts["errors"].append(err)
                                summary["archive_errors"].append(err)

                    if not is_link and suffix == ".exe" and _contains_stream_magic(path, AXS_MAGIC):
                        container = gsc_exe_tool.read_container(path)
                        root_counts["embedded_resource_tables"] += 1
                        summary["embedded_resource_tables"] += 1
                        for index, resource in enumerate(container.resources):
                            yield {
                                "record_id": f"{root_id}|embedded|{relative}|{index}",
                                "record_kind": "embedded_resource",
                                "root_id": root_id,
                                "relative_path": f"{relative}::{resource.name}",
                                "container_relative_path": relative,
                                "resource_name": resource.name,
                                "resource_section": resource.section,
                                "extension": Path(resource.name).suffix.lower(),
                                "size_bytes": len(resource.data),
                                "parse_status": "listed",
                                "container_version": container.version,
                            }
                            root_counts["embedded_resources"] += 1
                            summary["embedded_resources"] += 1
                except Exception as exc:
                    err = {"root_id": root_id, "path": relative,
                           "error": f"{type(exc).__name__}: {exc}"}
                    root_counts["errors"].append(err)
            root_counts["errors"].extend(walk_errors)
            root_status = (
                "complete"
                if not root_counts["errors"] and not root_counts["unsupported_containers"]
                else "partial"
            )
            root_counts["scan_status"] = root_status
            summary["root_results"].append(root_counts)
            summary[f"source_roots_{root_status}"] += 1

    return iterator(), summary


def _atomic_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(value, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def write_scope(path: Path) -> dict[str, Any]:
    scope = build_scope(_read_json(CATALOG_PATH), CORPUS_ROOT)
    _atomic_json(path, scope)
    return scope


def write_census(scope_path: Path, output_path: Path, summary_path: Path,
                 corpus_root: Path = CORPUS_ROOT) -> dict[str, Any]:
    scope = _read_json(scope_path)
    rows, summary = scan_scope(scope, corpus_root)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{output_path.name}.", suffix=".tmp", dir=output_path.parent)
    os.close(fd)
    try:
        with open(temporary, "wb") as raw:
            with gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0) as compressed:
                for row in rows:
                    compressed.write((json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8"))
        os.replace(temporary, output_path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    summary["census_path"] = output_path.name
    summary["scope_status"] = "complete" if summary["source_roots_partial"] == 0 else "partial"
    summary["census_sha256"] = _sha256(output_path)
    summary["census_bytes"] = output_path.stat().st_size
    _atomic_json(summary_path, summary)
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    scope_parser = subs.add_parser("scope", help="reconcile products and source roots")
    scope_parser.add_argument("--output", type=Path, default=DEFAULT_SCOPE)
    scan_parser = subs.add_parser("scan", help="census loose files and supported archive members")
    scan_parser.add_argument("--scope", type=Path, default=DEFAULT_SCOPE)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    scan_parser.add_argument("--output", type=Path,
                             default=DEFAULT_EVIDENCE_DIR / f"file_census_{stamp}.jsonl.gz")
    scan_parser.add_argument("--summary", type=Path,
                             default=PROJECT / "progress" / "file_inventory_summary.json")
    classify_parser = subs.add_parser("classify", help="assign exclusive file categories and logical domains")
    classify_parser.add_argument("--census", type=Path,
                                 default=DEFAULT_EVIDENCE_DIR / f"file_census_{stamp}.jsonl.gz")
    classify_parser.add_argument("--rules", type=Path, default=DEFAULT_RULES)
    classify_parser.add_argument("--output", type=Path,
                                 default=DEFAULT_EVIDENCE_DIR / f"classified_file_census_{stamp}.jsonl.gz")
    classify_parser.add_argument("--summary", type=Path,
                                 default=PROJECT / "progress" / "file_inventory_classification.json")
    args = parser.parse_args(argv)
    try:
        if args.command == "scope":
            result = write_scope(args.output)
            print(json.dumps(result["summary"], indent=2))
            return 0 if result["summary"]["products_root_missing"] == 0 else 1
        if args.command == "scan":
            result = write_census(args.scope, args.output, args.summary)
            print(json.dumps({key: result[key] for key in (
                "scope_status", "source_roots_total", "source_roots_complete",
                "source_roots_partial", "loose_files", "archive_containers",
                "archive_members", "archive_directories", "embedded_resource_tables",
                "embedded_resources", "unsupported_containers", "archive_errors",
                "census_path", "census_bytes",
            )}, indent=2))
            return 0 if result["source_roots_partial"] == 0 else 2
        result = classify_census(args.census, args.output, args.summary, args.rules)
        print(json.dumps({key: result[key] for key in (
            "status", "rows", "primary_category_counts", "content_domain_counts",
            "classification_status_counts", "output_path", "output_bytes",
        )}, indent=2))
        return 0
    except (OSError, ValueError, json.JSONDecodeError, subprocess.SubprocessError) as exc:
        print(f"file inventory failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
