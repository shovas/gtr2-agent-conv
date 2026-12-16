#!/usr/bin/env python3
"""Inventory vehicle audio/UI assets for source families or converted trees.

Reports loose audio config/media counts, UI assets and `.aud`/`.sfx` path-map
coverage (JCA-aware via `gtl_to_gtr2.aud_plain`) plus numeric/path validation
problems. Read-only; no game data is copied or modified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gtl_to_gtr2 as gtl  # noqa: E402
import simbin_text_tool as stt  # noqa: E402
from media_tool import decrypt_jca_text  # noqa: E402

_JCA = b"\x0f\xb1\xff\xff"
_AUDIO_CONFIG_SUFFIXES = {".aud", ".sfx"}
_AUDIO_MEDIA_SUFFIXES = {".wav", ".mp3", ".ogg", ".flac", ".wma"}
_UI_SUFFIXES = {".uit", ".ico", ".bik", ".bmp", ".tga", ".dds", ".jpg", ".gif"}
_ARCHIVE_SUFFIXES = {".mas", ".gtr", ".gtl", ".bmw"}


def _child_ci(base: Path, names: tuple[str, ...]) -> Path | None:
    if not base.is_dir():
        return None
    try:
        children = list(base.iterdir())
    except OSError:
        return None
    for child in children:
        try:
            is_dir = child.is_dir()
        except OSError:
            continue
        if is_dir and child.name.lower() in names:
            return child
    return None


def discover_auxiliary_roots(root: str | Path) -> dict[str, list[Path]]:
    """Find game-level Sounds/Audio and UIData directories around a vehicle root."""
    root = Path(root)
    sound: list[Path] = []
    ui: list[Path] = []
    seen: set[tuple[str, str]] = set()

    def add(kind: str, path: Path | None) -> None:
        if path is None:
            return
        try:
            key = (kind, str(path.resolve()))
        except OSError:
            key = (kind, str(path))
        if key in seen:
            return
        seen.add(key)
        (sound if kind == "sound" else ui).append(path)

    ancestors: list[Path] = []
    cur = root
    for _ in range(4):
        if cur.parent == cur:
            break
        cur = cur.parent
        if cur.parent == cur:  # never scan filesystem root itself
            break
        ancestors.append(cur)
    for base in ancestors:
        # Covers GameData/Sounds, GameRoot/Sounds (F1/NT2003), GameRoot/Audio
        # (NASCAR), and GameRoot/UiData/uiData siblings.
        add("sound", _child_ci(base, ("sounds", "audio")))
        add("ui", _child_ci(base, ("uidata",)))
    return {"sound_roots": sound, "ui_roots": ui}


def _scan_auxiliary(sound_roots: list[Path], ui_roots: list[Path],
                    *, max_sound_archives: int = 200) -> dict:
    """Index game-level sound media/archive members and UI asset counts."""
    import mas_tool
    sound_names: set[str] = set()
    sound_paths: dict[str, list[Path]] = defaultdict(list)
    member_names: set[str] = set()
    media_files = archives = scanned = 0
    archive_members = 0
    archive_errors: list[str] = []
    hdr_dat = 0
    for sr in sound_roots:
        if not sr.is_dir():
            continue
        try:
            files = [p for p in sr.rglob("*") if p.is_file()]
        except OSError:
            continue
        for p in files:
            ext = p.suffix.lower()
            if ext in _AUDIO_MEDIA_SUFFIXES:
                media_files += 1
                base = p.name.lower()
                sound_names.add(base)
                if len(sound_paths[base]) < 8:
                    sound_paths[base].append(p)
            elif ext == ".hdr":
                if p.with_suffix(".dat").is_file():
                    hdr_dat += 1
            elif ext in _ARCHIVE_SUFFIXES:
                archives += 1
                if scanned >= max_sound_archives:
                    continue
                scanned += 1
                try:
                    _mt, entries = mas_tool.read_archive(p, read_data=False)
                except Exception as exc:
                    archive_errors.append(f"{p.name}: {type(exc).__name__}: {exc}")
                    continue
                for entry in entries:
                    raw = entry.name.replace("\\", "/")
                    member_names.add(Path(raw).name.lower())
                    archive_members += 1
    ui_files = 0
    ui_assets = 0
    ui_exts: Counter = Counter()
    for ur in ui_roots:
        if not ur.is_dir():
            continue
        try:
            files = [p for p in ur.rglob("*") if p.is_file()]
        except OSError:
            continue
        for p in files:
            ui_files += 1
            ext = p.suffix.lower()
            if ext in _UI_SUFFIXES:
                ui_exts[ext] += 1
                if ext in (".uit", ".ico", ".bik"):
                    ui_assets += 1
    return {
        "sound_roots": [str(p) for p in sound_roots],
        "ui_roots": [str(p) for p in ui_roots],
        "sound_names": sound_names,
        "sound_paths": sound_paths,
        "member_names": member_names,
        "media_files": media_files,
        "archives": archives,
        "archives_scanned": scanned,
        "archive_members": archive_members,
        "archive_errors": archive_errors,
        "hdr_dat_pairs": hdr_dat,
        "ui_files": ui_files,
        "ui_assets": ui_assets,
        "ui_extensions": dict(sorted(ui_exts.items())),
    }


def _plain(data: bytes, suffix: str) -> bytes:
    if suffix == ".aud":
        try:
            return gtl.aud_plain(data)
        except Exception:
            pass
    if data[:4] == _JCA:
        try:
            return decrypt_jca_text(data)
        except Exception:
            pass
    return data


def _media_ref_value(value: str) -> tuple[str, bool]:
    """Return (clean path, media_like) stripping time and ``:V=`` modifiers."""
    clean = value.rsplit(",", 1)[-1].strip().strip('"')
    media_like = bool(re.search(
        r"\.(?:wav|ogg|mp3|flac|wma)(?::[^/\\]*)?$", clean, re.I))
    match = re.match(
        r"^(.*\.(?:wav|ogg|mp3|flac|wma))(?::[^/\\]*)?$", clean, re.I)
    if match:
        clean = match.group(1)
    return clean, media_like


def _iter_audio_refs(root: Path) -> list[dict]:
    """Return parsed audio path references from .aud/.sfx files under root."""
    entries = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in _AUDIO_CONFIG_SUFFIXES:
            continue
        suffix = p.suffix.lower()
        try:
            data = _plain(p.read_bytes(), suffix)
            info = stt.parse_aud(data)
        except Exception as exc:
            entries.append({"file": p.relative_to(root).as_posix(),
                            "parse_error": f"{type(exc).__name__}: {exc}"})
            continue
        for key, values in info.values.items():
            for value in values:
                clean, media_like = _media_ref_value(value)
                if key not in info.path_keys and "\\" not in clean \
                        and "/" not in clean and not media_like:
                    continue
                entries.append({
                    "file": p.relative_to(root).as_posix(),
                    "key": key,
                    "ref": clean,
                    "base": Path(clean.replace("\\", "/")).name.lower(),
                })
    return entries


def scan_tree(root: str | Path, *, sound_roots: list[Path] | None = None,
              ui_roots: list[Path] | None = None,
              discover_game: bool = True,
              max_sound_archives: int = 200) -> dict:
    """Scan one vehicle source/converted root for audio/UI inventory."""
    root = Path(root)
    result = {
        "root": str(root),
        "exists": root.is_dir(),
        "files_total": 0,
        "extensions": {},
        "audio_configs": 0,
        "audio_media": 0,
        "ui_assets": 0,
        "uidata_files": 0,
        "sounds_dir_files": 0,
        "sound_archives": 0,
        "aud_maps": 0,
        "aud_path_refs": 0,
        "aud_local_refs": 0,
        "aud_game_sound_refs": 0,
        "aud_external_refs": 0,
        "aud_external_samples": [],
        "aud_validation_warnings": 0,
        "aud_validation_samples": [],
        "aud_source_range_warnings": 0,
        "aud_source_range_samples": [],
        "aud_parse_errors": [],
        "game_sound_roots": [],
        "game_ui_roots": [],
        "game_sound_media_files": 0,
        "game_sound_archives": 0,
        "game_sound_archive_members": 0,
        "game_sound_archive_errors": [],
        "game_hdr_dat_pairs": 0,
        "game_ui_files": 0,
        "game_ui_assets": 0,
        "game_ui_extensions": {},
    }
    if not root.is_dir():
        return result
    if sound_roots is None or ui_roots is None:
        if discover_game:
            aux = discover_auxiliary_roots(root)
            if sound_roots is None:
                sound_roots = aux["sound_roots"]
            if ui_roots is None:
                ui_roots = aux["ui_roots"]
        else:
            sound_roots = [] if sound_roots is None else sound_roots
            ui_roots = [] if ui_roots is None else ui_roots
    aux = _scan_auxiliary(list(sound_roots), list(ui_roots),
                          max_sound_archives=max_sound_archives)
    result["game_sound_roots"] = aux["sound_roots"]
    result["game_ui_roots"] = aux["ui_roots"]
    result["game_sound_media_files"] = aux["media_files"]
    result["game_sound_archives"] = aux["archives"]
    result["game_sound_archive_members"] = aux["archive_members"]
    result["game_sound_archive_errors"] = aux["archive_errors"]
    result["game_hdr_dat_pairs"] = aux["hdr_dat_pairs"]
    result["game_ui_files"] = aux["ui_files"]
    result["game_ui_assets"] = aux["ui_assets"]
    result["game_ui_extensions"] = aux["ui_extensions"]
    sound_names = aux["sound_names"] | aux["member_names"]
    all_names: set[str] = set()
    files = [p for p in root.rglob("*") if p.is_file()]
    result["files_total"] = len(files)
    ext_counts: Counter = Counter()
    for p in files:
        all_names.add(p.name.lower())
        ext = p.suffix.lower()
        if ext in _AUDIO_CONFIG_SUFFIXES or ext in _AUDIO_MEDIA_SUFFIXES \
                or ext in _UI_SUFFIXES or ext == ".uit" or ext == ".ico":
            ext_counts[ext] += 1
        parts_low = [part.lower() for part in p.relative_to(root).parts[:-1]]
        in_uidata = "uidata" in parts_low
        if in_uidata:
            result["uidata_files"] += 1
        if ext in (".uit", ".ico", ".bik") or (
                in_uidata and ext in _UI_SUFFIXES):
            result["ui_assets"] += 1
        if "sounds" in parts_low:
            result["sounds_dir_files"] += 1
            if ext == ".mas":
                result["sound_archives"] += 1
    result["extensions"] = dict(sorted(ext_counts.items()))
    result["audio_configs"] = sum(ext_counts.get(s, 0)
                                  for s in _AUDIO_CONFIG_SUFFIXES)
    result["audio_media"] = sum(ext_counts.get(s, 0)
                                for s in _AUDIO_MEDIA_SUFFIXES)
    for p in sorted(files):
        suffix = p.suffix.lower()
        if suffix not in _AUDIO_CONFIG_SUFFIXES:
            continue
        result["aud_maps"] += 1
        try:
            data = _plain(p.read_bytes(), suffix)
            info = stt.parse_aud(data)
        except Exception as exc:
            result["aud_parse_errors"].append(
                f"{p.relative_to(root).as_posix()}: {type(exc).__name__}: {exc}")
            continue
        problems = stt.validate_aud_map(info)
        if problems:
            source_problems = stt.validate_aud_map(
                info, bounds=stt.AUD_SOURCE_NUMERIC_BOUNDS)
            if not source_problems:
                result["aud_source_range_warnings"] += 1
                if len(result["aud_source_range_samples"]) < 10:
                    result["aud_source_range_samples"].append({
                        "file": p.relative_to(root).as_posix(),
                        "problems": problems[:5]})
            else:
                result["aud_validation_warnings"] += 1
                if len(result["aud_validation_samples"]) < 10:
                    result["aud_validation_samples"].append({
                        "file": p.relative_to(root).as_posix(),
                        "problems": source_problems[:5]})
        for key, values in info.values.items():
            for value in values:
                # parse_aud classifies only backslash values as path keys;
                # F1/NASCAR-era .sfx files use bare WAV filenames, so count
                # those media-like values as path refs too.
                clean, media_like = _media_ref_value(value)
                if key not in info.path_keys and "\\" not in clean \
                        and "/" not in clean and not media_like:
                    continue
                result["aud_path_refs"] += 1
                base = Path(clean.replace("\\", "/")).name.lower()
                if base in all_names:
                    result["aud_local_refs"] += 1
                elif base in sound_names:
                    result["aud_game_sound_refs"] += 1
                else:
                    result["aud_external_refs"] += 1
                    if len(result["aud_external_samples"]) < 20:
                        result["aud_external_samples"].append({
                            "file": p.relative_to(root).as_posix(),
                            "key": key, "ref": clean})
    return result


_COMPARE_FIELDS = (
    "files_total", "audio_configs", "audio_media", "ui_assets",
    "uidata_files", "sounds_dir_files", "sound_archives", "aud_maps",
    "aud_path_refs", "aud_local_refs", "aud_game_sound_refs",
    "aud_external_refs", "aud_validation_warnings",
    "aud_source_range_warnings", "aud_parse_errors", "extensions",
    "game_sound_media_files", "game_sound_archives", "game_ui_files",
)


def _ci_resolve_path(base: Path, parts: list[str]) -> Path | None:
    cur = base
    for part in parts:
        if part in ("", "."):
            continue
        if part == "..":
            cur = cur.parent
            continue
        if not cur.is_dir():
            return None
        try:
            nxt = next((c for c in cur.iterdir()
                        if c.name.lower() == part.lower()), None)
        except OSError:
            return None
        if nxt is None:
            return None
        cur = nxt
    return cur if cur.is_file() else None


def _safe_ref_parts(raw: str) -> list[str]:
    clean = raw.replace("\\", "/").strip().strip('"')
    if len(clean) >= 2 and clean[1] == ":":
        clean = clean[2:]
    return [p for p in clean.split("/") if p not in ("", ".", "..")]


def compare_trees(source_root: str | Path,
                  converted_root: str | Path) -> dict:
    """Compare source and converted audio/UI inventory counts/refs."""
    aux = discover_auxiliary_roots(source_root)
    source = scan_tree(source_root, sound_roots=aux["sound_roots"],
                       ui_roots=aux["ui_roots"])
    converted = scan_tree(converted_root, sound_roots=aux["sound_roots"],
                          ui_roots=aux["ui_roots"])
    def _view(scan: dict) -> dict:
        return {key: (len(scan[key]) if key in
                      ("aud_parse_errors", "aud_validation_samples",
                       "aud_source_range_samples") else scan[key])
                for key in _COMPARE_FIELDS if key in scan}
    src_view, dst_view = _view(source), _view(converted)
    deltas = {}
    for key in ("audio_configs", "audio_media", "ui_assets", "uidata_files",
                "sounds_dir_files", "aud_maps", "aud_path_refs",
                "aud_local_refs", "aud_game_sound_refs",
                "aud_external_refs", "aud_validation_warnings",
                "aud_source_range_warnings"):
        deltas[key] = dst_view.get(key, 0) - src_view.get(key, 0)
    return {
        "source_root": str(source_root),
        "converted_root": str(converted_root),
        "source": src_view,
        "converted": dst_view,
        "delta_converted_minus_source": deltas,
        "notes": [
            "Loose media counts; source game-level Sounds/Audio/UIData roots "
            "are indexed for reference resolution.",
            "Converted .aud/.sfx maps replay source path refs; stage selected "
            "referenced WAV media with stage_audio_assets() when needed.",
        ],
    }


def stage_audio_assets(source_root: str | Path,
                       target_gamedata: str | Path,
                       *, sound_roots: list[Path] | None = None,
                       ui_roots: list[Path] | None = None,
                       discover_game: bool = True,
                       max_files: int = 500,
                       max_bytes: int = 100 * 1024 * 1024,
                       overwrite: bool = False,
                       max_sound_archives: int = 200) -> dict:
    """Copy referenced source sound media into ``target/Sounds`` with hashes.

    Only files referenced by source ``.aud/.sfx`` maps are copied; the target
    relative path is the normalized reference path under ``GameData/Sounds``.
    Bounds (``max_files``/``max_bytes``), collisions and missing/ambiguous refs
    are reported rather than silently swallowed. Existing target files with a
    different hash are conflicts unless ``overwrite`` is set.
    """
    source = Path(source_root)
    target = Path(target_gamedata)
    if not source.is_dir():
        return {"error": "source root not a directory",
                "source_root": str(source)}
    if sound_roots is None or ui_roots is None:
        if discover_game:
            aux_roots = discover_auxiliary_roots(source)
            if sound_roots is None:
                sound_roots = aux_roots["sound_roots"]
            if ui_roots is None:
                ui_roots = aux_roots["ui_roots"]
        else:
            sound_roots = [] if sound_roots is None else sound_roots
            ui_roots = [] if ui_roots is None else ui_roots
    sound_roots = [Path(p) for p in sound_roots]
    ui_roots = [Path(p) for p in ui_roots]
    aux = _scan_auxiliary(sound_roots, ui_roots,
                          max_sound_archives=max_sound_archives)
    local_names = {p.name.lower() for p in source.rglob("*") if p.is_file()}
    target_sounds = target / "Sounds"
    entries: list[dict] = []
    counts: Counter = Counter()
    copied_bytes = 0
    target_hashes: dict[str, str] = {}
    refs = _iter_audio_refs(source)
    for ref in refs:
        if "parse_error" in ref:
            counts["parse_errors"] += 1
            continue
        raw = ref["ref"]
        base = ref["base"]
        parts = _safe_ref_parts(raw)
        target_rel = Path(*parts) if parts else Path(base)
        target_path = target_sounds / target_rel
        status = None
        source_path = None
        sha = None
        size = 0
        if base in local_names:
            status = "local_source"
        else:
            for sr in sound_roots:
                found = _ci_resolve_path(sr, parts)
                if found is not None:
                    source_path = found
                    break
            if source_path is None:
                uniq = []
                seen = set()
                for p in aux["sound_paths"].get(base, []):
                    try:
                        key = str(p.resolve())
                    except OSError:
                        key = str(p)
                    if key not in seen:
                        seen.add(key)
                        uniq.append(p)
                if len(uniq) == 1:
                    source_path = uniq[0]
                elif len(uniq) > 1:
                    status = "ambiguous_source"
                elif base in aux["member_names"]:
                    status = "archive_member_not_staged"
                else:
                    status = "missing_source"
        if status is None and source_path is not None:
            try:
                data = source_path.read_bytes()
            except OSError as exc:
                status = f"read_error:{type(exc).__name__}"
            else:
                sha = hashlib.sha256(data).hexdigest()
                size = len(data)
                rel_key = target_rel.as_posix().lower()
                if rel_key in target_hashes:
                    status = ("duplicate_ref"
                              if target_hashes[rel_key] == sha
                              else "conflict_target_path")
                elif target_path.is_file():
                    try:
                        existing_sha = hashlib.sha256(
                            target_path.read_bytes()).hexdigest()
                    except OSError:
                        existing_sha = None
                    if existing_sha == sha:
                        target_hashes[rel_key] = sha
                        status = "already_present"
                    elif not overwrite:
                        status = "conflict_existing"
                    else:
                        target_path.write_bytes(data)
                        target_hashes[rel_key] = sha
                        copied_bytes += size
                        counts["copied_files"] += 1
                        status = "copied_overwrite"
                elif (counts["copied_files"] >= max_files
                      or copied_bytes + size > max_bytes):
                    status = "limit_exceeded"
                else:
                    target_path.parent.mkdir(parents=True, exist_ok=True)
                    target_path.write_bytes(data)
                    target_hashes[rel_key] = sha
                    copied_bytes += size
                    counts["copied_files"] += 1
                    status = "copied"
        counts[status] += 1
        entries.append({
            "config": ref["file"], "key": ref.get("key"), "ref": raw,
            "source": str(source_path) if source_path is not None else None,
            "target_rel": target_rel.as_posix(),
            "attempted_target": str(target_path),
            "sha256": sha, "bytes": size, "status": status,
        })
    summary = {
        "refs_total": len(refs),
        "copied": counts["copied"],
        "copied_overwrite": counts["copied_overwrite"],
        "already_present": counts["already_present"],
        "local_source": counts["local_source"],
        "duplicate_ref": counts["duplicate_ref"],
        "missing_source": counts["missing_source"],
        "ambiguous_source": counts["ambiguous_source"],
        "archive_member_not_staged": counts["archive_member_not_staged"],
        "limit_exceeded": counts["limit_exceeded"],
        "conflict_existing": counts.get("conflict_existing", 0),
        "conflict_target_path": counts["conflict_target_path"],
        "parse_errors": counts["parse_errors"],
        "copied_files": counts["copied_files"],
        "copied_bytes": copied_bytes,
    }
    return {
        "source_root": str(source),
        "target_gamedata": str(target),
        "target_sounds": str(target_sounds),
        "max_files": max_files,
        "max_bytes": max_bytes,
        "overwrite": overwrite,
        "sound_roots": [str(p) for p in sound_roots],
        "ui_roots": [str(p) for p in ui_roots],
        "ui_inventory": {
            "mode": "inventory_only",
            "game_ui_files": aux["ui_files"],
            "game_ui_assets": aux["ui_assets"],
            "game_ui_extensions": aux["ui_extensions"],
        },
        "game_hdr_dat_pairs": aux["hdr_dat_pairs"],
        "summary": summary,
        "entries": entries,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", nargs="?", help="source/converted root directory")
    ap.add_argument("--family", action="append", default=[],
                    help="named corpus family from vehicle_batch.FAMILIES")
    ap.add_argument("--all-families", action="store_true",
                    help="scan all named corpus families (default 24)")
    ap.add_argument("--json", action="store_true", help="emit JSON")
    ap.add_argument("--converted-root", default=None,
                    help="optional converted tree to compare with root")
    ap.add_argument("--sound-root", action="append", default=[],
                    help="explicit game-level sound root (repeatable)")
    ap.add_argument("--ui-root", action="append", default=[],
                    help="explicit game-level UIData root (repeatable)")
    ap.add_argument("--no-game-discovery", action="store_true",
                    help="disable automatic game-level Sounds/Audio/UIData scan")
    ap.add_argument("--stage-audio-to", default=None,
                    help="stage referenced source audio into this target "
                         "GameData directory (under Sounds/)")
    ap.add_argument("--max-audio-files", type=int, default=500)
    ap.add_argument("--max-audio-bytes", type=int,
                    default=100 * 1024 * 1024)
    ap.add_argument("--overwrite-audio", action="store_true")
    ap.add_argument("--report", default=None,
                    help="write JSON result to this path")
    args = ap.parse_args(argv)
    targets: list[tuple[str, Path]] = []
    if args.root:
        targets.append((Path(args.root).name, Path(args.root)))
    families = list(args.family)
    if args.all_families:
        from vehicle_batch import FAMILIES
        families += [name for name in sorted(FAMILIES) if name not in families]
    if families:
        from vehicle_batch import family_root
        for name in families:
            targets.append((name, family_root(name)))
    if not targets:
        ap.error("provide ROOT, --family or --all-families")
    if args.converted_root and (len(targets) != 1 or args.root is None):
        ap.error("--converted-root requires exactly one positional ROOT")
    explicit_sound = [Path(p) for p in args.sound_root] or None
    explicit_ui = [Path(p) for p in args.ui_root] or None
    if args.stage_audio_to:
        if len(targets) != 1:
            ap.error("--stage-audio-to requires exactly one source root")
        result = stage_audio_assets(
            targets[0][1], args.stage_audio_to,
            sound_roots=explicit_sound, ui_roots=explicit_ui,
            discover_game=not args.no_game_discovery,
            max_files=max(0, args.max_audio_files),
            max_bytes=max(0, args.max_audio_bytes),
            overwrite=args.overwrite_audio)
        if args.report:
            out = Path(args.report)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
        if args.json or not args.report:
            print(json.dumps(result, indent=2, sort_keys=True))
        else:
            print(json.dumps(result.get("summary", {}), indent=2,
                             sort_keys=True))
        return 0 if "error" not in result else 1
    reports = []
    for name, path in targets:
        rep = scan_tree(
            path, sound_roots=explicit_sound, ui_roots=explicit_ui,
            discover_game=not args.no_game_discovery) | {"family": name}
        reports.append(rep)
    if args.converted_root:
        reports[0]["comparison"] = compare_trees(
            targets[0][1], args.converted_root)
    out_obj = reports if len(reports) > 1 else reports[0]
    if args.report:
        out = Path(args.report)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(out_obj, indent=2, sort_keys=True) + "\n")
    if args.json:
        print(json.dumps(out_obj, indent=2, sort_keys=True))
    else:
        for rep in reports:
            print(f"{rep['family']:16s} files={rep['files_total']} "
                  f"aud_cfg={rep['audio_configs']} media={rep['audio_media']} "
                  f"ui={rep['ui_assets']} uidata={rep['uidata_files']} "
                  f"sounds_dir={rep['sounds_dir_files']} "
                  f"sound_mas={rep['sound_archives']} "
                  f"refs={rep['aud_path_refs']} "
                  f"local={rep['aud_local_refs']} "
                  f"game_sound={rep.get('aud_game_sound_refs', 0)} "
                  f"external={rep['aud_external_refs']} "
                  f"warn={rep['aud_validation_warnings']} "
                  f"err={len(rep['aud_parse_errors'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
