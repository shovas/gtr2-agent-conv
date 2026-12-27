#!/usr/bin/env python3
"""Offline assembler for converted GTR2 car/track packages into GameData trees.

Validates source packages with the semantic/dependency auditors, detects
destination collisions, copies packages into ``Teams/<name>`` and
``Locations/<name>`` and writes a compact install manifest. This performs
offline layout/dependency assembly only; class/talent/series metadata and
in-game acceptance remain separate tasks.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from track_package_report import audit_package as audit_track_package  # noqa: E402
from vehicle_metadata_report import (  # noqa: E402
    audit_car_metadata,
    audit_talent_tree,
    install_talent_tree,
)
from vehicle_package_report import (  # noqa: E402
    _problem_count as _car_problem_count,
    audit_vehicle_package,
)


def _tree_stats(root: Path) -> tuple[int, int]:
    files = [p for p in root.rglob("*") if p.is_file()]
    return len(files), sum(p.stat().st_size for p in files)


def _track_problem_count(result: dict) -> int:
    return (len(result.get("missing_mas", []))
            + len(result.get("missing_trk_meshes", []))
            + len(result.get("trk_scene_problems", []))
            + len(result.get("aiw_problems", []))
            + len(result.get("gdb_problems", []))
            + len(result.get("gmt_parse_errors", []))
            + len(result.get("hat_problems", [])))


def _compact_car_metadata(meta: dict) -> dict:
    return {
        "car_files": meta.get("car_files", 0),
        "veh_files": meta.get("veh_files", 0),
        "parsed": meta.get("parsed", 0),
        "class_names": sorted((meta.get("classes") or {}).keys()),
        "category_count": len(meta.get("categories") or {}),
        "team_count": len(meta.get("teams") or {}),
        "driver_count": len(meta.get("drivers") or {}),
        "missing_fields": meta.get("missing_fields", {}),
        "missing_classes_count": len(meta.get("missing_classes") or []),
        "duplicate_numbers": meta.get("duplicate_numbers", []),
        "rcd_files_in_tree": meta.get("rcd_files_in_tree", 0),
    }


def _compact_talent_audit(audit: dict) -> dict:
    return {
        "files": audit.get("files", 0),
        "valid": audit.get("valid", 0),
        "invalid": audit.get("invalid", 0),
        "families": audit.get("families", {}),
        "issues": audit.get("issues", [])[:10],
        "parse_errors": audit.get("parse_errors", [])[:10],
        "numeric_issues": audit.get("numeric_issues", [])[:10],
    }


def _exists_ci(base: Path, relative: str) -> bool:
    cur = base
    for part in Path(relative).parts:
        if not cur.is_dir():
            return False
        match = None
        for child in cur.iterdir():
            if child.name.lower() == part.lower():
                match = child
                break
        if match is None:
            return False
        cur = match
    return cur.exists()


def _case_name_collisions(root: Path) -> list[str]:
    collisions = []
    for base in [root, *[p for p in root.rglob("*") if p.is_dir()]]:
        try:
            children = list(base.iterdir())
        except OSError:
            continue
        seen: dict[str, str] = {}
        for child in children:
            low = child.name.lower()
            if low in seen and seen[low] != child.name:
                collisions.append(
                    f"{base.relative_to(root).as_posix()}: {seen[low]} vs {child.name}")
            else:
                seen[low] = child.name
    return sorted(collisions)


def ensure_full_class_tag(root: str | Path) -> dict:
    """Ensure each converted ``.car`` carries GTR2's stock ``FULL`` class tag.

    Observed in stock GTR2: 144/145 cars carry ``FULL`` in ``classes=`` and the
    stock global filters use ``Game Filter = AND: FULL``. This preserves all
    original class tags and only appends ``FULL`` where absent. Files without a
    classes line are counted and left untouched (reported, not fabricated).
    """
    base = Path(root)
    summary = {"cars_scanned": 0, "cars_tagged": [], "cars_already_full": 0,
               "cars_missing_classes": []}
    teams = base / "Teams" if (base / "Teams").is_dir() else base
    if not teams.is_dir():
        return summary
    for car in sorted(p for p in teams.rglob("*")
                      if p.is_file() and p.suffix.lower() == ".car"):
        summary["cars_scanned"] += 1
        text = car.read_bytes().decode("latin-1")
        rel = car.relative_to(base).as_posix()
        declared = False
        changed = False
        already = False
        out = []
        for line in text.splitlines(keepends=True):
            body_line = line.rstrip("\r\n")
            ending = line[len(body_line):]
            match = re.match(r"^(\s*classes\s*=\s*)(.*)$", body_line, re.I)
            if not match:
                out.append(line)
                continue
            declared = True
            prefix, value = match.groups()
            value_part, sep, comment = value.partition("//")
            stripped = value_part.strip()
            quoted = (len(stripped) >= 2 and stripped[0] == '"'
                      and stripped[-1] == '"')
            inner = stripped[1:-1] if quoted else stripped
            tokens = [t.strip() for t in inner.split(",") if t.strip()]
            if any(t.lower() == "full" for t in tokens):
                already = True
                out.append(line)
                continue
            new_inner = inner.rstrip() + (", " if tokens else "") + "FULL"
            lead = value_part[:len(value_part) - len(value_part.lstrip())]
            tail = value_part[len(value_part.rstrip()):]
            new_value = lead + ('"' + new_inner + '"' if quoted else new_inner) + tail
            out.append(prefix + new_value + sep + comment + ending)
            changed = True
        if not declared:
            summary["cars_missing_classes"].append(rel)
            continue
        if changed:
            car.write_bytes("".join(out).encode("latin-1"))
            summary["cars_tagged"].append(rel)
        elif already:
            summary["cars_already_full"] += 1
    return summary


def write_global_class_gdb(target: str | Path, name: str = "Converted",
                           *, add_full_tag: bool = True,
                           overwrite: bool = False) -> dict:
    """Generate a minimal GTR2 global class-filter ``.gdb`` for installed cars.

    Schema follows stock ``SIM_Official.gdb``/``SIM_SingleMakes.gdb``:
    ``Game Name``, ``Game Filter = AND: FULL``, ``SpecialClasses`` mapped from
    installed car class tags, ``DefaultClassIndex``, drafting/scoring defaults.
    With *add_full_tag* car files get the stock ``FULL`` tag where absent.
    Returns a compact report; does not load the game.
    """
    root = Path(target)
    if root.name.lower() != "gamedata" and (root / "GameData").is_dir():
        root = root / "GameData"
    result = {"root": str(root), "name": name, "path": None,
              "status": "error", "classes": [], "classes_in_filter": [],
              "full_class_add": None}
    if not root.is_dir():
        result["error"] = "target GameData directory missing"
        return result
    if add_full_tag:
        result["full_class_add"] = ensure_full_class_tag(root)
    teams = root / "Teams"
    meta = audit_car_metadata(teams) if teams.is_dir() else {}
    classes = sorted(c for c in (meta.get("classes") or {}) if c and c != "FULL")
    gdb_path = root / f"{name}.gdb"
    if gdb_path.exists() and not overwrite:
        existing = gdb_path.read_text("latin-1", errors="replace")
        if "Game Filter" in existing and "SpecialClasses" in existing:
            result["status"] = "exists"
            result["path"] = str(gdb_path)
            result["classes"] = classes
            result["classes_in_filter"] = classes[:]
            return result
    lines = [
        f"Game Name = {name}",
        "Game Filter = AND: FULL",
        "IgnoreTrackFilter",
        "",
        "SpecialClasses",
        "{",
    ]
    for cls in classes:
        lines.append(f"  {cls} = {cls}")
    lines.extend([
        "}",
        "",
        "DefaultClassIndex = 0",
        "",
        "Drafting",
        "{",
        "  BaseDropoff=0.195",
        "  LeadingExponent=2.0",
        "  FollowingExponent=2.0",
        "}",
        "",
        "DefaultScoring",
        "{",
        "  RacePitKPH = 60",
        "  NormalPitKPH = 60",
        "  Practice1Day = Friday",
        "  Practice1Start = 9:00",
        "  Practice1Duration = 60",
        "  Qualify1Day = Saturday",
        "  Qualify1Start = 9:00",
        "  Qualify1Duration = 30",
        "  WarmupDay = Sunday",
        "  WarmupStart = 9:00",
        "  WarmupDuration = 15",
        "  RaceDay = Sunday",
        "  RaceStart = 9:00",
        "  RaceLaps = 999",
        "  RaceTime = 180",
        "  RaceTimeScaled = 180",
        "}",
        "",
        "SeasonScoringInfo",
        "{",
        "  FirstPlace = 10",
        "  SecondPlace = 8",
        "  ThirdPlace = 6",
        "  FourthPlace = 5",
        "  FifthPlace = 4",
        "  SixthPlace = 3",
        "  SeventhPlace = 2",
        "  EighthPlace = 1",
        "}",
        "",
    ])
    gdb_path.write_text("\r\n".join(lines), encoding="latin-1")
    result.update({"status": "written", "path": str(gdb_path),
                   "classes": classes, "classes_in_filter": classes[:],
                   "game_filter": "AND: FULL"})
    return result


def write_championship_gdb(target: str | Path, name: str = "Converted Series",
                           *, classes: list[str] | tuple[str, ...] | None = None,
                           tracks: list[str] | tuple[str, ...] | None = None,
                           destination: str = "championships",
                           overwrite: bool = False) -> dict:
    """Generate a stock-schema championship/series GDB from installed metadata.

    ``classes`` default to installed car class tags (excluding ``FULL``);
    ``tracks`` default to installed TRK stems. ``destination='root'`` writes
    ``<GameData>/<name>.gdb`` (event/series root GDB), otherwise
    ``<GameData>/Championships/Custom/<name>.gdb``. Session/weather values are
    structural stock-style defaults (reported), not source-specific claims.
    """
    root = Path(target)
    if root.name.lower() != "gamedata" and (root / "GameData").is_dir():
        root = root / "GameData"
    result = {"root": str(root), "name": name, "path": None,
              "status": "error", "classes": [], "tracks": [],
              "structural_only": True}
    if not root.is_dir():
        result["error"] = "target GameData directory missing"
        return result
    if classes is None:
        meta = audit_car_metadata(root / "Teams") if (root / "Teams").is_dir() else {}
        classes = sorted(c for c in (meta.get("classes") or {})
                         if c and c != "FULL")
    else:
        classes = sorted({str(c).strip() for c in classes if str(c).strip()})
    if tracks is None:
        tracks = sorted({
            p.stem for p in (root / "Locations").rglob("*")
            if p.is_file() and p.suffix.lower() == ".trk"
        }) if (root / "Locations").is_dir() else []
    else:
        tracks = sorted({str(t).strip() for t in tracks if str(t).strip()})
    if not classes:
        result["error"] = "no installed car classes for championship filter"
        return result
    if destination == "root":
        gdb_path = root / f"{name}.gdb"
    else:
        gdb_path = root / "Championships" / "Custom" / f"{name}.gdb"
    if gdb_path.exists() and not overwrite:
        result.update({"status": "exists", "path": str(gdb_path),
                       "classes": classes, "tracks": tracks})
        return result
    lines = [
        f"// Generated championship/series metadata for {name}",
        f"Game Name = {name}",
        "Game Filter = AND: FULL",
        "IgnoreTrackFilter",
        "",
        "UnlockGold = 0",
        "UnlockPass = 0",
        "",
        "Opponents = 7",
        "AIStrength = 85",
        "AIRealism = 0.70",
        "MinPlacement = 4",
        "Full Course Yellows = 0",
        "Flag Rules = 3",
        "Time Scaled Weather = 0",
        "Time Scale Factor = 1.0",
        "Safetycar Threshold = 2.0",
        "Fuel Multiplier = 1",
        "Tire Multiplier = 1",
        "",
        "SpecialClasses",
        "{",
    ]
    for cls in classes:
        lines.append(f"  {cls}")
    lines.extend([
        "}",
        "",
        "Drafting",
        "{",
        "  BaseDropoff=0.195",
        "  LeadingExponent=2.0",
        "  FollowingExponent=2.0",
        "}",
        "",
        "CategoryLists = 0",
        "",
        "Category",
        "{",
    ])
    for cls in classes:
        lines.append(f"  {cls} = {cls}")
    lines.extend([
        "}",
        "",
        "DefaultScoring",
        "{",
        "  RacePitKPH = 60",
        "  NormalPitKPH = 60",
        "  Practice1Day = Friday",
        "  Practice1Start = 9:00",
        "  Practice1Duration = 60",
        "  Qualify1Day = Saturday",
        "  Qualify1Start = 9:00",
        "  Qualify1Duration = 30",
        "  WarmupDay = Sunday",
        "  WarmupStart = 9:00",
        "  WarmupDuration = 15",
        "  RaceDay = Sunday",
        "  RaceStart = 9:00",
        "  RaceLaps = 3",
        "  RaceTime = 12",
        "  RaceTimeScaled = 12",
        "}",
        "",
        "SeasonScoringInfo",
        "{",
        "  FirstPlace = 10",
        "  SecondPlace = 8",
        "  ThirdPlace = 6",
        "  FourthPlace = 5",
        "  FifthPlace = 4",
        "  SixthPlace = 3",
        "  SeventhPlace = 2",
        "  EighthPlace = 1",
        "}",
    ])
    if tracks:
        lines.extend(["", "SceneOrder", "{"])
        for track in tracks:
            lines.extend([
                f" {track}",
                " {",
                "  RaceStart = 9:00",
                "  RaceLaps = 3",
                "  RaceTime = 12",
                "  Weather = 0",
                "  StartMode = StandingStart",
                " }",
            ])
        lines.append("}")
    lines.append("")
    gdb_path.parent.mkdir(parents=True, exist_ok=True)
    gdb_path.write_text("\r\n".join(lines), encoding="latin-1")
    result.update({"status": "written", "path": str(gdb_path),
                   "classes": classes, "tracks": tracks})
    return result


_SHARED_STOCK_FILES = (
    "Teams/STEX.GTR", "Teams/TALENT.GTR", "Teams/headphysics.hed",
    "Teams/default.aud", "Teams/damage.dmg",
)


def wire_shared_stock_metadata(
        target: str | Path, stock_root: str | Path, *,
        include_locations_shared: bool = False,
        include_ui_data: bool = False,
        include_music: bool = False,
        include_sounds: bool = False,
        overwrite: bool = False,
        manifest_name: str = "shared_metadata_manifest.json") -> dict:
    """Copy stock shared metadata dependencies into a target install tree.

    The target is treated as a scratch/install GameData tree outside the repo;
    stock files are copied read-only-source -> target and hashed in a manifest.
    Small required shared metadata files (Teams/STEX.GTR, TALENT.GTR,
    headphysics.hed, default.aud, damage.dmg) are copied by default; larger
    shared directories require explicit flags (Locations/shared, Sounds,
    parent UIData, parent Music). Missing stock items remain reported rather
    than fabricated. Returns a compact wiring report and writes the manifest.
    """
    root = Path(target)
    if root.name.lower() != "gamedata" and (root / "GameData").is_dir():
        root = root / "GameData"
    stock = Path(stock_root)
    if (stock / "GameData").is_dir() and stock.name.lower() != "gamedata":
        stock_game = stock / "GameData"
        stock_home = stock
    else:
        stock_game = stock
        stock_home = stock.parent
    result = {
        "target": str(root), "stock_game_data": str(stock_game),
        "status": "error", "files": [], "directories": [],
        "missing": [], "skipped": [], "total_files": 0, "total_bytes": 0,
        "manifest": None,
    }
    if not root.is_dir():
        result["error"] = "target GameData directory missing"
        return result
    if not stock_game.is_dir():
        result["error"] = "stock GameData directory missing"
        return result

    def _copy_file(src: Path, dst: Path, kind: str, rel_label: str) -> None:
        if not src.is_file():
            result["missing"].append({"kind": kind, "path": rel_label})
            return
        if dst.exists() and not overwrite:
            result["skipped"].append({"kind": kind, "path": rel_label})
            return
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        data = dst.read_bytes()
        result["files"].append({
            "kind": kind, "path": rel_label, "source": str(src),
            "dest": str(dst), "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        })

    for rel in _SHARED_STOCK_FILES:
        _copy_file(stock_game / rel, root / rel, "shared_metadata", rel)

    def _copy_tree(src_dir: Path, dst_dir: Path, label: str,
                   kind: str) -> None:
        if not src_dir.is_dir():
            result["missing"].append({"kind": kind, "path": label})
            return
        copied = skipped = total_bytes = 0
        for src in sorted(p for p in src_dir.rglob("*") if p.is_file()):
            rel = src.relative_to(src_dir)
            dst = dst_dir / rel
            if dst.exists() and not overwrite:
                skipped += 1
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            data = dst.read_bytes()
            copied += 1
            total_bytes += len(data)
            result["files"].append({
                "kind": kind, "path": f"{label}/{rel.as_posix()}",
                "source": str(src), "dest": str(dst), "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            })
        result["directories"].append({
            "kind": kind, "path": label, "source": str(src_dir),
            "dest": str(dst_dir), "files": copied, "skipped": skipped,
            "bytes": total_bytes,
        })

    if include_locations_shared:
        _copy_tree(stock_game / "Locations" / "shared",
                   root / "Locations" / "shared",
                   "Locations/shared", "locations_shared")
    if include_sounds:
        _copy_tree(stock_game / "Sounds", root / "Sounds",
                   "Sounds", "sounds")
    if include_ui_data:
        _copy_tree(stock_home / "UIData", root.parent / "UIData",
                   "UIData", "ui_data")
    if include_music:
        _copy_tree(stock_home / "Music", root.parent / "Music",
                   "Music", "music")
    result["total_files"] = len(result["files"])
    result["total_bytes"] = sum(f["bytes"] for f in result["files"])
    manifest = root / manifest_name
    result["manifest"] = str(manifest)
    result["status"] = "wired" if not result["missing"] else "partial"
    manifest.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return result


def audit_install_tree(target: str | Path, *, sample_gmt: int = 0) -> dict:
    """Audit a combined GTR2 ``GameData`` install tree.

    Summarizes Teams car metadata/classes, Locations track semantic audits
    (using ``Locations/shared`` as content dir), Talent .rcd validation, global
    class-filter/session dependency presence, and case-insensitive collisions.
    Read-only; does not load the game.
    """
    root = Path(target)
    if root.name.lower() != "gamedata" and (root / "GameData").is_dir():
        root = root / "GameData"
    teams = root / "Teams"
    locations = root / "Locations"
    talent = root / "Talent"
    result = {
        "target": str(root), "exists": root.is_dir(),
        "car_packages": [], "cars": 0, "classes": {},
        "track_packages": [], "trk_total": 0, "trk_mesh_refs": 0,
        "missing_trk_meshes": 0, "trk_scene_problems": 0,
        "hat_files": 0, "hat_valid": 0,
        "track_gmt_sampled": 0, "track_material_warnings": 0,
        "track_material_warning_names": {}, "track_material_warning_samples": [],
        "track_texture_refs_sampled": 0,
        "track_resolved_texture_refs": 0,
        "track_unresolved_texture_names": [],
        "track_problems": [],
        "talent": None,
        "global_files_present": [], "global_files_missing": [],
        "global_gdb_files": [], "classes_matched_global": [],
        "classes_not_in_global_gdb": [],
        "classes_matched_track_gdb": [], "classes_matched_championship_gdb": [],
        "classes_not_in_any_gdb": [], "class_match_sources": {},
        "session_metadata": {},
        "parent_ui_music": {},
        "collisions": [], "problems": [],
    }
    if not root.is_dir():
        result["problems"].append(f"target missing: {root}")
        return result
    # Car packages: first-level Teams directories containing any .car recursively.
    classes: Counter = Counter()
    if teams.is_dir():
        for child in sorted(p for p in teams.iterdir() if p.is_dir()):
            cars = [p for p in child.rglob("*") if p.is_file()
                    and p.suffix.lower() == ".car"]
            if not cars:
                continue
            meta = audit_car_metadata(child)
            compact = _compact_car_metadata(meta)
            result["car_packages"].append({
                "package": child.name, "path": child.relative_to(root).as_posix(),
                "metadata": compact,
            })
            result["cars"] += meta.get("car_files", 0)
            for cls, n in (meta.get("classes") or {}).items():
                classes[cls] += n
    result["classes"] = dict(sorted(classes.items()))
    # Track packages: first-level Locations directories with any .trk/.TRK.
    shared_dir = locations / "shared" if locations.is_dir() else None
    if locations.is_dir():
        for child in sorted(p for p in locations.iterdir() if p.is_dir()):
            if not any(p.is_file() and p.suffix.lower() == ".trk"
                       for p in child.rglob("*")):
                continue
            audit = audit_track_package(
                child, content_dir=shared_dir if shared_dir and shared_dir.is_dir()
                else None, sample_gmt=sample_gmt)
            problems = _track_problem_count(audit)
            entry = {"package": child.name,
                     "path": child.relative_to(root).as_posix(),
                     "trks": audit.get("trks", 0),
                     "trk_refs": audit.get("trk_refs", 0),
                     "trk_searchpaths": audit.get("trk_searchpaths", 0),
                     "trk_mesh_refs": audit.get("trk_mesh_refs", 0),
                     "aiw_files": audit.get("aiw_files", 0),
                     "aiw_total_waypoints": audit.get("aiw_total_waypoints", 0),
                     "gdb_files": audit.get("gdb_files", 0),
                     "gmt_sampled": audit.get("gmt_sampled", 0),
                     "material_warnings": audit.get("material_warnings", 0),
                     "material_warning_names": audit.get(
                         "material_warning_names", {}),
                     "material_warning_samples": audit.get(
                         "material_warning_samples", [])[:10],
                     "texture_refs_sampled": audit.get(
                         "texture_refs_sampled", 0),
                     "resolved_texture_refs": audit.get(
                         "resolved_texture_refs", 0),
                     "unresolved_texture_names": audit.get(
                         "unresolved_texture_names", [])[:50],
                     "hat_files": audit.get("hat_files", 0),
                     "hat_valid": audit.get("hat_valid", 0),
                     "problems": problems,
                     "missing_mas": audit.get("missing_mas", [])[:10],
                     "missing_trk_meshes": audit.get("missing_trk_meshes", [])[:10],
                     "trk_scene_problems": audit.get(
                         "trk_scene_problems", [])[:10],
                     "aiw_problems": audit.get("aiw_problems", [])[:10],
                     "gdb_problems": audit.get("gdb_problems", [])[:10],
                     "gmt_parse_errors": audit.get("gmt_parse_errors", [])[:10],
                     "hat_problems": audit.get("hat_problems", [])[:10]}
            result["track_packages"].append(entry)
            result["trk_total"] += entry["trks"]
            result["trk_mesh_refs"] += entry["trk_mesh_refs"]
            result["missing_trk_meshes"] += len(
                audit.get("missing_trk_meshes", []))
            result["trk_scene_problems"] += len(
                audit.get("trk_scene_problems", []))
            result["hat_files"] += entry["hat_files"]
            result["hat_valid"] += entry["hat_valid"]
            result["track_gmt_sampled"] += entry["gmt_sampled"]
            result["track_material_warnings"] += entry["material_warnings"]
            for name, count in entry["material_warning_names"].items():
                names = result["track_material_warning_names"]
                names[name] = names.get(name, 0) + count
            for sample in entry["material_warning_samples"]:
                if len(result["track_material_warning_samples"]) < 20:
                    result["track_material_warning_samples"].append({
                        "package": child.name, **sample})
            result["track_texture_refs_sampled"] += entry["texture_refs_sampled"]
            result["track_resolved_texture_refs"] += entry["resolved_texture_refs"]
            for name in entry["unresolved_texture_names"]:
                if name not in result["track_unresolved_texture_names"]:
                    result["track_unresolved_texture_names"].append(name)
            if problems:
                result["track_problems"].append(
                    {"package": child.name, "problems": problems})
    # Talent driver tree.
    if talent.is_dir():
        ta = audit_talent_tree(talent)
        result["talent"] = {
            "files": ta.get("files", 0), "valid": ta.get("valid", 0),
            "invalid": ta.get("invalid", 0),
            "families": ta.get("families", {}),
        }
    # Global metadata / shared stock dependency presence.
    expected = (
        "SIM_OFFICIAL.gdb", "SIM_Specials.gdb",
        "Teams/STEX.GTR", "Teams/TALENT.GTR", "Teams/headphysics.hed",
        "Teams/default.aud", "Teams/damage.dmg",
        "Locations/shared", "Talent", "Championships", "UIData",
        "Sounds", "Music",
    )
    for rel in expected:
        (result["global_files_present"] if _exists_ci(root, rel)
         else result["global_files_missing"]).append(rel)
    root_gdbs = sorted(p for p in root.glob("*") if p.is_file() and p.suffix.lower() == ".gdb")
    track_gdbs = sorted(locations.rglob("*.gdb")) if locations.is_dir() else []
    champ_dir = root / "Championships"
    champ_gdbs = sorted(champ_dir.rglob("*.gdb")) if champ_dir.is_dir() else []
    for gdb in root_gdbs:
        result["global_gdb_files"].append(gdb.name)

    def _text_of(paths: list[Path]) -> str:
        chunks = []
        for p in paths:
            try:
                chunks.append(p.read_text("latin-1", errors="replace"))
            except OSError:
                pass
        return "\n".join(chunks)

    source_groups = [
        ("root", _text_of(root_gdbs)),
        ("track_gdb", _text_of(track_gdbs)),
        ("championship_gdb", _text_of(champ_gdbs)),
    ]
    # Case-boundary regex avoids false substring hits (e.g. GT inside GTR2).
    for cls in sorted(classes):
        pattern = re.compile(
            r"(?i)(?<![A-Za-z0-9_])" + re.escape(cls) + r"(?![A-Za-z0-9_])")
        matched = [label for label, text in source_groups
                   if text and pattern.search(text)]
        result["class_match_sources"][cls] = matched
        if "root" in matched:
            result["classes_matched_global"].append(cls)
        else:
            result["classes_not_in_global_gdb"].append(cls)
        if "track_gdb" in matched:
            result["classes_matched_track_gdb"].append(cls)
        if "championship_gdb" in matched:
            result["classes_matched_championship_gdb"].append(cls)
        if not matched:
            result["classes_not_in_any_gdb"].append(cls)
    # Session/championship/UI inventory (files outside GameData parent included
    # separately since GTR2 keeps UIData/Music as game-root siblings).
    track_gdb_with_name = 0
    for p in track_gdbs:
        try:
            if re.search(r"(?im)^\s*TrackName\s*=",
                         p.read_text("latin-1", errors="replace")):
                track_gdb_with_name += 1
        except OSError:
            pass
    parent = root.parent

    def _parent_count(dirname: str) -> int:
        d = parent / dirname
        if not d.is_dir():
            return 0
        return sum(1 for p in d.rglob("*") if p.is_file())

    result["session_metadata"] = {
        "root_gdb_files": len(root_gdbs),
        "root_event_gdb_files": len(
            [p for p in root_gdbs if not p.name.lower().startswith("sim_")]),
        "track_gdb_files": len(track_gdbs),
        "track_gdb_with_trackname": track_gdb_with_name,
        "championship_gdb_files": len(champ_gdbs),
        "championship_files_total": (
            sum(1 for p in champ_dir.rglob("*") if p.is_file())
            if champ_dir.is_dir() else 0),
        "talent_files": (result["talent"] or {}).get("files", 0),
        "talent_valid": (result["talent"] or {}).get("valid", 0),
    }
    result["parent_ui_music"] = {
        "ui_data_present": (parent / "UIData").is_dir(),
        "ui_data_files": _parent_count("UIData"),
        "music_present": (parent / "Music").is_dir(),
        "music_files": _parent_count("Music"),
    }
    collisions = _case_name_collisions(root)
    # Limit collision reporting/cost to top-level package dirs and one level
    # below; converted installs are shallow Teams/<name>, Locations/<name>.
    result["collisions"] = collisions[:100]
    result["problems"].extend(collisions[:100])
    result["problems"].extend(
        f"track:{p['package']}: {p['problems']} problems"
        for p in result["track_problems"])
    result["status"] = "ok" if not result["problems"] else "problems"
    return result


def assemble_install(
    target: str | Path,
    *,
    cars: tuple[str | Path, ...] | list[str | Path] = (),
    tracks: tuple[str | Path, ...] | list[str | Path] = (),
    talent: tuple[str | Path, ...] | list[str | Path] = (),
    dry_run: bool = False,
    replace: bool = False,
    source_compare: bool = False,
    sample_gmt: int = 5,
    manifest_path: str | Path | None = None,
    global_class_gdb: str | None = None,
    championship_gdb: str | None = None,
) -> dict:
    """Validate and assemble car/track/talent metadata into GameData."""
    target = Path(target)
    car_sources = tuple(Path(raw) for raw in cars)
    plan: list[dict] = []
    seen_dests: set[str] = set()
    conflicts: list[str] = []
    failure = False

    for kind, sources, dest_root in (
            ("car", car_sources, "Teams"), ("track", tracks, "Locations")):
        for raw in sources:
            src = Path(raw)
            entry = {"kind": kind, "source": str(src),
                     "dest": f"{dest_root}/{src.name}",
                     "status": "planned", "problems": 0,
                     "files": 0, "bytes": 0}
            if not src.is_dir():
                entry["status"] = "error"
                entry["error"] = "source not a directory"
                failure = True
                plan.append(entry)
                continue
            if kind == "car":
                sibling_roots = tuple(
                    other for other in car_sources
                    if other.resolve() != src.resolve())
                audit = audit_vehicle_package(
                    src, source=src if source_compare else None,
                    sample_gmt=sample_gmt,
                    content_roots=sibling_roots)
                problems = _car_problem_count(audit)
                entry["cars"] = audit.get("cars", 0)
                entry["cas_files"] = audit.get("cas_files", 0)
                entry["local_archives"] = audit.get("local_archives", 0)
                entry["resolved_external_car_refs"] = audit.get(
                    "resolved_external_car_refs", [])
            else:
                audit = audit_track_package(src, sample_gmt=sample_gmt)
                problems = _track_problem_count(audit)
                entry["trks"] = audit.get("trks", 0)
                entry["aiw_files"] = audit.get("aiw_files", 0)
                entry["gdb_files"] = audit.get("gdb_files", 0)
                entry["trk_searchpaths"] = audit.get("trk_searchpaths", 0)
                entry["trk_mesh_refs"] = audit.get("trk_mesh_refs", 0)
                entry["gmt_sampled"] = audit.get("gmt_sampled", 0)
                entry["texture_refs_sampled"] = audit.get(
                    "texture_refs_sampled", 0)
                entry["resolved_texture_refs"] = audit.get(
                    "resolved_texture_refs", 0)
                entry["unresolved_texture_names"] = audit.get(
                    "unresolved_texture_names", [])[:50]
                entry["hat_files"] = audit.get("hat_files", 0)
                entry["hat_valid"] = audit.get("hat_valid", 0)
                entry["missing_trk_meshes"] = len(
                    audit.get("missing_trk_meshes", []))
                entry["trk_scene_problems"] = len(
                    audit.get("trk_scene_problems", []))
                entry["hat_problems"] = len(audit.get("hat_problems", []))
            if kind == "car":
                entry["metadata"] = _compact_car_metadata(
                    audit_car_metadata(src))
            entry["problems"] = problems
            files, nbytes = _tree_stats(src)
            entry["files"], entry["bytes"] = files, nbytes
            dest_key = entry["dest"].lower()
            if dest_key in seen_dests:
                entry["status"] = "conflict"
                entry["error"] = "duplicate destination in plan"
                conflicts.append(entry["dest"])
                failure = True
            else:
                seen_dests.add(dest_key)
                dest = target / dest_root / src.name
                if dest.exists() and not replace:
                    entry["status"] = "conflict"
                    entry["error"] = f"destination exists: {dest}"
                    conflicts.append(entry["dest"])
                    failure = True
                elif problems:
                    entry["status"] = "invalid"
                    failure = True
            plan.append(entry)

    talent_plan = []
    for raw in talent:
        src = Path(raw)
        base_name = ("" if src.name.lower() == "talent" else src.name)
        dest_rel = (Path("Talent") / base_name) if base_name else Path("Talent")
        entry = {
            "kind": "talent", "source": str(src),
            "dest": dest_rel.as_posix(), "status": "planned",
            "problems": 0, "files": 0, "bytes": 0,
        }
        if not src.is_dir():
            entry["status"] = "error"
            entry["error"] = "source not a directory"
            failure = True
            talent_plan.append(entry)
            continue
        audit = audit_talent_tree(src)
        entry["audit"] = _compact_talent_audit(audit)
        if audit.get("files", 0) == 0:
            entry["status"] = "error"
            entry["error"] = "no .rcd files in source"
            failure = True
            talent_plan.append(entry)
            continue
        entry["problems"] = int(audit.get("invalid", 0))
        rcd_paths = [p for p in src.rglob("*") if p.is_file()
                     and p.suffix.lower() == ".rcd"]
        entry["files"] = len(rcd_paths)
        entry["bytes"] = sum(p.stat().st_size for p in rcd_paths)
        dest_key = entry["dest"].lower()
        if dest_key in seen_dests:
            entry["status"] = "conflict"
            entry["error"] = "duplicate destination in plan"
            conflicts.append(entry["dest"])
            failure = True
        else:
            seen_dests.add(dest_key)
            dest = target / dest_rel
            if dest.exists() and not replace:
                entry["status"] = "conflict"
                entry["error"] = f"destination exists: {dest}"
                conflicts.append(entry["dest"])
                failure = True
            elif entry["problems"]:
                entry["status"] = "warning"
        talent_plan.append(entry)

    plan.extend(talent_plan)

    if dry_run or failure:
        return {
            "target": str(target), "dry_run": bool(dry_run),
            "status": "failed" if failure else "planned",
            "conflicts": conflicts, "items": len(plan), "plan": plan,
            "installed": 0, "files": 0, "bytes": 0,
        }

    target.mkdir(parents=True, exist_ok=True)
    installed = []
    total_files = 0
    total_bytes = 0
    for entry in plan:
        src = Path(entry["source"])
        if entry["kind"] == "talent":
            result = install_talent_tree(src, target / "Talent", replace=True)
            entry["copied"] = result["copied"]
            entry["skipped_invalid"] = result["skipped_invalid"]
            entry["status"] = "installed"
            entry["installed_path"] = result["dest"]
            installed.append(entry)
            total_files += result["copied"]
            copied_bytes = 0
            if result["skipped_invalid"] == 0 and Path(result["dest"]).is_dir():
                copied_bytes = sum(
                    p.stat().st_size for p in Path(result["dest"]).rglob("*.rcd")
                    if p.is_file())
            total_bytes += copied_bytes
            continue
        dest_root = "Teams" if entry["kind"] == "car" else "Locations"
        dest = target / dest_root / src.name
        if dest.exists():
            shutil.rmtree(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(src, dest)
        entry["status"] = "installed"
        entry["installed_path"] = str(dest)
        installed.append(entry)
        total_files += entry["files"]
        total_bytes += entry["bytes"]
    result = {
        "target": str(target), "dry_run": False, "status": "installed",
        "conflicts": [], "items": len(plan), "plan": plan,
        "installed": len(installed), "files": total_files,
        "bytes": total_bytes,
    }
    if global_class_gdb:
        result["global_class_gdb"] = write_global_class_gdb(
            target, global_class_gdb, add_full_tag=True, overwrite=True)
    if championship_gdb:
        result["championship_gdb"] = write_championship_gdb(
            target, championship_gdb, overwrite=True)
    if manifest_path is not None:
        mp = Path(manifest_path)
        mp.parent.mkdir(parents=True, exist_ok=True)
        mp.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return result


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("target", help="target GameData directory (outside repo)")
    ap.add_argument("--car", action="append", default=[],
                    help="converted car package directory (repeatable)")
    ap.add_argument("--track", action="append", default=[],
                    help="converted track package directory (repeatable)")
    ap.add_argument("--talent-source", action="append", default=[],
                    help="source Talent/.rcd tree to validate/install (repeatable)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--replace", action="store_true",
                    help="replace existing destination package directories")
    ap.add_argument("--source-compare", action="store_true")
    ap.add_argument("--sample-gmt", type=int, default=5)
    ap.add_argument("--manifest", default=None,
                    help="install manifest JSON path")
    ap.add_argument("--global-class-gdb", default=None,
                    help="generate a root class-filter GDB with this name "
                         "(e.g. Converted) and add the stock FULL class tag")
    ap.add_argument("--championship-gdb", default=None,
                    help="generate a Championships/Custom/<name>.gdb from "
                         "installed classes and track stems")
    ap.add_argument("--audit-existing", action="store_true",
                    help="audit an existing GameData tree instead of installing")
    ap.add_argument("--wire-shared-metadata", action="store_true",
                    help="copy stock shared metadata dependencies into target")
    ap.add_argument("--stock-gamedata", default=None,
                    help="source GTR2 GameData (or game root) for shared wiring")
    ap.add_argument("--wire-locations-shared", action="store_true")
    ap.add_argument("--wire-ui-data", action="store_true")
    ap.add_argument("--wire-music", action="store_true")
    ap.add_argument("--wire-sounds", action="store_true")
    ap.add_argument("--wire-overwrite", action="store_true")
    args = ap.parse_args(argv)
    if args.audit_existing:
        report = audit_install_tree(args.target, sample_gmt=args.sample_gmt)
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report.get("status") == "ok" else 1
    if args.wire_shared_metadata:
        if not args.stock_gamedata:
            ap.error("--wire-shared-metadata requires --stock-gamedata")
        result = wire_shared_stock_metadata(
            args.target, args.stock_gamedata,
            include_locations_shared=args.wire_locations_shared,
            include_ui_data=args.wire_ui_data,
            include_music=args.wire_music,
            include_sounds=args.wire_sounds,
            overwrite=args.wire_overwrite)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result.get("status") in ("wired", "partial") else 1
    if not args.car and not args.track and not args.talent_source:
        ap.error("provide at least one --car, --track or --talent-source")
    result = assemble_install(
        args.target, cars=tuple(args.car), tracks=tuple(args.track),
        talent=tuple(args.talent_source),
        dry_run=args.dry_run, replace=args.replace,
        source_compare=args.source_compare, sample_gmt=args.sample_gmt,
        manifest_path=args.manifest,
        global_class_gdb=args.global_class_gdb,
        championship_gdb=args.championship_gdb)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] in ("installed", "planned") else 1


if __name__ == "__main__":
    raise SystemExit(main())
