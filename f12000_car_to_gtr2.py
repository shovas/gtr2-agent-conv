#!/usr/bin/env python3
"""Bounded F1 2000 / F1CS2000 legacy ``.VEH`` car-package converter.

F1 2000 and F1CS2000 store cars as INI-like ``.VEH`` configs (with a shared
``DEFAULT.VHS``) plus per-car VRL geometry in each team's ``TEAM.MAS``.  This
module maps explicit source fields into GTR2 car/config templates, converts the
car's team-members VRLs to GTR2 GMTs, and emits an auditable car package plus
provenance/residual report.

Mapped transfers are limited to defensible fields: mass/inertia, rear-drive
enum, full 3-column source ``rpm_torque`` (rpm, friction/back-torque, drive
torque) into GTR2 ``RPMTorque``, engine inertia/rev limit, exact gear/final
ratios, tire radii, metadata and wheel geometry.  Other fields remain explicit
unmapped/template fallbacks rather than invented values. Offline structural
conversion only, not in-game acceptance.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import mas_tool  # noqa: E402
import scgt_car_to_gtr2 as scgt_car  # noqa: E402
import track_to_gtr2  # noqa: E402

_REQUIRED_SECTIONS = (
    "general", "aerodynamics", "suspension", "controls", "engine",
    "driveline", "gears", "frontleft", "frontright", "rearleft", "rearright",
)


@dataclass
class F12000Vehicle:
    name: str
    metadata: dict[str, str] = field(default_factory=dict)
    sections: dict[str, dict[str, list[str]]] = field(
        default_factory=lambda: defaultdict(lambda: defaultdict(list)))

    def values(self, section: str, key: str) -> list[str]:
        return self.sections.get(section.lower(), {}).get(key.lower(), [])

    def first(self, section: str, key: str) -> str | None:
        vals = self.values(section, key)
        return vals[0] if vals else None

    @property
    def code(self) -> str:
        return Path(self.name).stem[:4].upper()

    def to_dict(self) -> dict:
        return {"name": self.name, "code": self.code,
                "metadata": dict(self.metadata),
                "sections": {s: dict(v) for s, v in self.sections.items()}}


def parse_f12000_vehicle(data: bytes | str,
                         name: str = "") -> F12000Vehicle:
    """Parse one F1 2000/F1CS2000 ``.VEH`` text config."""
    text = data.decode("latin-1") if isinstance(data, (bytes, bytearray)) else data
    vehicle = F12000Vehicle(name=name)
    section: str | None = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("//"):
            continue
        if line.startswith("["):
            end = line.find("]")
            if end > 1:
                section = line[1:end].strip().lower()
                vehicle.sections.setdefault(section, {})
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip().lower()
        if not key:
            continue
        value = value.split("//", 1)[0].strip().strip('"')
        if section is None:
            vehicle.metadata.setdefault(key, value)
        else:
            vehicle.sections[section].setdefault(key, []).append(value)
    return vehicle


def validate_f12000_vehicle(vehicle: F12000Vehicle) -> list[str]:
    problems = []
    for section in _REQUIRED_SECTIONS:
        if section not in vehicle.sections:
            problems.append(f"missing section [{section}]")
    for key in ("mass", "inertia", "eyepoint"):
        if not vehicle.values("general", key):
            problems.append(f"general: missing {key}")
    for key in ("engine_inertia", "maximum_rpm", "rpm_torque"):
        if not vehicle.values("engine", key):
            problems.append(f"engine: missing {key}")
    if len(vehicle.values("engine", "rpm_torque")) < 2:
        problems.append("engine: need >=2 rpm_torque rows")
    for key in ("final_drive_ratio", "rear_drive"):
        if not vehicle.values("driveline", key):
            problems.append(f"driveline: missing {key}")
    if not vehicle.values("gears", "gear"):
        problems.append("gears: missing gear")
    for section in ("frontleft", "frontright", "rearleft", "rearright"):
        if not vehicle.values(section, "radius"):
            problems.append(f"{section}: missing radius")
    return problems


def _fmt(value: float) -> str:
    return f"{value:.6g}"


def _metadata(vehicle: F12000Vehicle) -> dict:
    meta = vehicle.metadata
    veh_class = (meta.get("vehclass") or "").split(",", 1)[0].strip()
    return {
        "team": meta.get("teamname", ""),
        "full_team": meta.get("fullteamname", ""),
        "number": meta.get("carnumber", ""),
        "driver1": meta.get("driver", ""),
        "engine": meta.get("enginetype", ""),
        "manufacturer": meta.get("manufacturer", ""),
        "description": meta.get("manufacturer", vehicle.name),
        "class": veh_class or "FormulaOne",
    }


def build_configs(vehicle: F12000Vehicle, templates: dict[str, bytes],
                  code: str) -> tuple[dict[str, bytes], dict]:
    """Build GTR2 config files from an F1 2000 vehicle and stock templates."""
    report = {
        "applied_mappings": [], "template_fallbacks": [],
        "unmapped_source_fields": [], "unit_conversions": [],
    }
    meta = _metadata(vehicle)

    # ---- HDC: mass/inertia/rear-drive/gear slots -------------------------
    hdc_values: dict[str, str] = {}
    mass = scgt_car._numbers(vehicle.first("general", "mass"))
    if mass:
        hdc_values["Mass"] = _fmt(mass[0])
        report["applied_mappings"].append({
            "source": "general.mass", "target": "Mass",
            "value": _fmt(mass[0]), "provenance": "direct (SI kg)"})
    else:
        report["template_fallbacks"].append("hdc.Mass")
    inertia = scgt_car._numbers(vehicle.first("general", "inertia"))
    if len(inertia) >= 3:
        val = f"({_fmt(inertia[0])},{_fmt(inertia[1])},{_fmt(inertia[2])})"
        hdc_values["Inertia"] = val
        report["applied_mappings"].append({
            "source": "general.inertia", "target": "Inertia",
            "value": val, "provenance": "direct (SI kg*m^2)"})
    else:
        report["template_fallbacks"].append("hdc.Inertia")
    rear = scgt_car._numbers(vehicle.first("driveline", "rear_drive"))
    if rear and rear[0] != 0:
        hdc_values["WheelDrive"] = "REAR"
        report["applied_mappings"].append({
            "source": "driveline.rear_drive", "target": "WheelDrive",
            "value": "REAR", "provenance": "nonzero rear_drive -> REAR"})
    else:
        report["template_fallbacks"].append("hdc.WheelDrive")
    hdc_values.update({
        "TireBrand": f"{code}_tires",
        "DamageFile": f"{code}.dmg",
        "PhysicalModelFile": f"{code}.sp",
        "Normal": f"{code}_engine",
        "RestrictorPlate": f"{code}_engine",
        "GearFile": f"{code}.grb",
        "FrontTireCompoundSetting": "0",
        "RearTireCompoundSetting": "0",
        "FinalDriveSetting": "0",
        "ReverseSetting": "0",
    })
    gears = []
    for raw in vehicle.values("gears", "gear"):
        vals = scgt_car._numbers(raw)
        if vals:
            gears.append(vals[0])
    if gears:
        hdc_values["ForwardGears"] = str(len(gears))
        for i in range(len(gears)):
            hdc_values[f"Gear{i + 1}Setting"] = str(i)
        report["applied_mappings"].append({
            "source": "gears.gear", "target": "ForwardGears/GearNSetting",
            "value": f"{len(gears)} forward gears",
            "provenance": "ordered gear pool"})
    else:
        report["template_fallbacks"].append("hdc.ForwardGears/gear settings")
    hdc = scgt_car._replace_keys(
        templates["hdc"].decode("latin-1"), hdc_values).encode("latin-1")

    # ---- ENG: source 3-column RPMTorque copied into GTR2 .eng ------------
    curve = []
    for raw in vehicle.values("engine", "rpm_torque"):
        vals = scgt_car._numbers(raw)
        if len(vals) >= 3:
            curve.append((vals[0], vals[1], vals[2]))
    if len(curve) < 2 or any(a[0] >= b[0]
                             for a, b in zip(curve, curve[1:])):
        raise ValueError("F1 engine.rpm_torque needs >=2 increasing 3-column rows")
    eng_lines = []
    inserted = False
    for line in templates["eng"].decode("latin-1").splitlines():
        if re.match(r"\s*RPMTorque\s*=", line, re.I):
            if not inserted:
                for rpm, friction, torque in curve:
                    eng_lines.append(
                        f"RPMTorque=(\t{_fmt(rpm)}\t,\t{_fmt(friction)}\t,\t{_fmt(torque)}\t)")
                inserted = True
            continue
        eng_lines.append(line)
    if not inserted:
        for rpm, friction, torque in curve:
            eng_lines.append(
                f"RPMTorque=(\t{_fmt(rpm)}\t,\t{_fmt(friction)}\t,\t{_fmt(torque)}\t)")
    report["applied_mappings"].append({
        "source": "engine.rpm_torque",
        "target": "RPMTorque (rpm, friction/back-torque, drive torque)",
        "value": f"{len(curve)} points",
        "provenance": "source 3-column engine curve copied directly into "
                      "matching GTR2 3-column RPMTorque schema"})
    eng_values: dict[str, str] = {}
    ei = scgt_car._numbers(vehicle.first("engine", "engine_inertia"))
    if ei:
        eng_values["EngineInertia"] = _fmt(ei[0])
        report["applied_mappings"].append({
            "source": "engine.engine_inertia", "target": "EngineInertia",
            "value": _fmt(ei[0]), "provenance": "direct (source/GTR2 inertia)"})
    max_rpm = scgt_car._numbers(vehicle.first("engine", "maximum_rpm"))
    if max_rpm:
        eng_values["RevLimitRange"] = f"({_fmt(max_rpm[0])}, 100.0, 1)"
        eng_values["RevLimitSetting"] = "0"
        report["applied_mappings"].append({
            "source": "engine.maximum_rpm",
            "target": "RevLimitRange/RevLimitSetting",
            "value": _fmt(max_rpm[0]),
            "provenance": "single-step rev-limit range at source maximum_rpm"})
    eng = scgt_car._replace_keys(
        "\n".join(eng_lines) + "\n", eng_values).encode("latin-1")

    # ---- GRB: exact ratios ------------------------------------------------
    grb_lines = [f"// F1 2000 {vehicle.name} gear ratios converted", "[GEAR_RATIOS]"]
    for raw in vehicle.values("gears", "gear"):
        vals = scgt_car._numbers(raw)
        if vals:
            pair = scgt_car._frac_pair(Decimal(str(vals[0])))
            grb_lines.append(f"ratio=({pair[0]},{pair[1]}) // {vals[0]:.3f}")
    final_vals = scgt_car._numbers(vehicle.first("driveline", "final_drive_ratio"))
    if not final_vals:
        raise ValueError("F1 driveline.final_drive_ratio missing")
    final_pair = scgt_car._frac_pair(Decimal(str(final_vals[0])))
    grb_lines += ["", "[FINAL_DRIVE]", "bevel=(1,1)",
                  f"ratio=({final_pair[0]},{final_pair[1]}) // {final_vals[0]:.3f}"]
    grb = ("\r\n".join(grb_lines) + "\r\n").encode("latin-1")
    report["applied_mappings"].append({
        "source": "gears.gear+driveline.final_drive_ratio", "target": "GRB",
        "value": f"{len(gears)} ratios + final {final_vals[0]:.3f}",
        "provenance": "exact decimal fractions as GTR2 (a,b) tooth pairs"})
    if vehicle.first("gears", "gear_reverse"):
        report["unmapped_source_fields"].append({
            "field": "gears.gear_reverse",
            "value": vehicle.first("gears", "gear_reverse"),
            "reason": "GTR2 .grb requires positive tooth pairs; reverse ratio "
                      "left as template/default"})

    # ---- TYR: tire radii --------------------------------------------------
    tyr_text = templates["tyr"].decode("latin-1")
    fl_r = scgt_car._numbers(vehicle.first("frontleft", "radius"))
    fr_r = scgt_car._numbers(vehicle.first("frontright", "radius"))
    rl_r = scgt_car._numbers(vehicle.first("rearleft", "radius"))
    rr_r = scgt_car._numbers(vehicle.first("rearright", "radius"))
    if fl_r or rl_r:
        lines = tyr_text.splitlines(keepends=True)
        section = None
        radius_done = {"FRONT": False, "REAR": False}
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith("FRONT:"):
                section = "FRONT"
            elif stripped.startswith("REAR:"):
                section = "REAR"
            elif section and re.match(r"^Radius\s*=", stripped) and not radius_done[section]:
                val = fl_r[0] if section == "FRONT" and fl_r else (
                    rl_r[0] if section == "REAR" and rl_r else None)
                if val is not None:
                    lines[i] = re.sub(
                        r"(^\s*Radius\s*=\s*)[^\s/]+",
                        lambda m: m.group(1) + _fmt(val), line)
                    radius_done[section] = True
                if all(radius_done.values()):
                    break
        tyr_text = "".join(lines)
        report["applied_mappings"].append({
            "source": "front/rear wheel radius",
            "target": "TYR first compound FRONT/REAR Radius",
            "value": f"{fl_r[:1]} / {rl_r[:1]}",
            "provenance": "direct SI meters; template grip/slip curves retained"})
        report["template_fallbacks"].append(
            "tyr grip/slip curves (source wheel friction/stiffness unmapped)")
    tyr = tyr_text.encode("latin-1")

    # ---- CAR: metadata + references --------------------------------------
    car_values = {
        "HDVehicle": f"{code}.hdc",
        "Graphics": f"{code}.cas",
        "Sounds": f"{code}.aud",
        "HeadPhysics": "headphysics.hed",
        "Number": meta["number"],
        "Team": f'"{meta["team"]}"',
        "Driver": f'"{meta["driver1"]}"',
        "Driver1": f'"{meta["driver1"]}"',
        "Driver2": '""',
        "Description": f'"{meta["description"]}"',
        "Engine": f'"{meta["engine"]}"',
        "Manufacturer": f'"{meta["manufacturer"]}"',
        "classes": f'"{meta["class"]}"',
        "Category": f'"{meta["class"]}"',
    }
    car = scgt_car._replace_keys(
        templates["car"].decode("latin-1"), car_values).encode("latin-1")
    report["template_fallbacks"].extend([
        "car.ExternalDriverPosition/SteeringWheelAxis/gauge/camera keys "
        "from stock template",
        "general.eyepoint (source has 2 values; GTR2 template Eyepoint kept)",
    ])

    # ---- CAS --------------------------------------------------------------
    cas = (
        f"// F1 2000 {vehicle.name} converted by f12000_car_to_gtr2.py\r\n"
        f"SearchPath=<TEAMDIR>\r\n"
        f"MASFile={code}.gtr\r\n"
        f"MASFile=TALENT.GTR\r\n"
        f"Instance=SLOT<ID>\r\n{{\r\n"
        f"  Moveable=True\r\n"
        f"  MeshFile={code}VA.gmt CollTarget=True HATTarget=False "
        f"LODIn=(0.0) LODOut=(1000.0)\r\n"
        f"  Actor=VEHICLE\r\n}}\r\n").encode("latin-1")

    # ---- systematic unmapped-source inventory ----------------------------
    mapped = {
        ("general", "mass"), ("general", "inertia"),
        ("driveline", "rear_drive"), ("driveline", "final_drive_ratio"),
        ("engine", "rpm_torque"), ("engine", "engine_inertia"),
        ("engine", "maximum_rpm"), ("gears", "gear"),
        ("gears", "gear_reverse"),
        ("frontleft", "radius"), ("frontright", "radius"),
        ("rearleft", "radius"), ("rearright", "radius"),
    }
    for section, keys in vehicle.sections.items():
        for key, vals in keys.items():
            if (section, key) in mapped:
                continue
            reason = (
                "unit/curve semantics not verified for direct GTR2 transfer; "
                "stock template/fallback used where applicable")
            if section in ("sounds", "failures"):
                reason = "legacy audio/failure tuning field; not mapped"
            elif section in ("frontleft", "frontright", "rearleft", "rearright"):
                reason = ("per-wheel suspension/tire field; no verified GTR2 "
                          "template mapping; template fallback")
            elif section == "aerodynamics":
                reason = "legacy aero coefficients not copied to GTR2 setup keys"
            report["unmapped_source_fields"].append({
                "field": f"{section}.{key}", "value": vals[:3],
                "reason": reason,
            })

    files = {
        f"{code}.hdc": hdc, f"{code}.eng": eng, f"{code}.grb": grb,
        f"{code}.tyr": tyr, f"{code}.car": car, f"{code}.cas": cas,
    }
    return files, report


def _find_team_archive(veh_path: Path) -> Path | None:
    for name in ("TEAM.MAS", "team.mas", "Team.Mas"):
        candidate = veh_path.parent / name
        if candidate.is_file():
            return candidate
    for candidate in sorted(veh_path.parent.iterdir()):
        if candidate.is_file() and candidate.name.lower() == "team.mas":
            return candidate
    return None


def convert_vehicle(veh_path: str | Path, target: str | Path, *,
                    templates: dict[str, bytes] | None = None) -> dict:
    """Convert one F1 2000/F1CS2000 ``.VEH`` into a GTR2 car package."""
    veh_path = Path(veh_path)
    dst = Path(target)
    result = {
        "vehicle": veh_path.name, "code": veh_path.stem[:4].upper(),
        "source": str(veh_path), "target": str(dst), "status": "failed",
        "errors": [], "mappings": {}, "vrl": {}, "validation": None,
        "audit": None, "residuals": {},
    }
    vehicle = parse_f12000_vehicle(veh_path.read_text(
        encoding="latin-1", errors="replace"), veh_path.name)
    result["code"] = code = vehicle.code
    problems = validate_f12000_vehicle(vehicle)
    if problems:
        result["errors"].extend(problems)
        return result
    if templates is None:
        template_paths = scgt_car._template_paths()
        missing = [k for k, p in template_paths.items() if not p.is_file()]
        if missing:
            result["errors"].append(f"GTR2 stock templates missing: {missing}")
            return result
        templates = {k: p.read_bytes() for k, p in template_paths.items()}
    team_mas = _find_team_archive(veh_path)
    if team_mas is None:
        result["errors"].append(f"TEAM.MAS not found beside {veh_path}")
        return result
    _mt, entries = mas_tool.read_archive(team_mas)
    selected = []
    for entry in entries:
        if entry.data is None:
            continue
        stem = entry.name.replace("\\", "/").rsplit("/", 1)[-1]
        if (stem.upper().startswith(code) and stem.lower().endswith(".vrl")):
            selected.append(entry)
    if not selected:
        result["errors"].append(
            f"no {code}* VRL members in {team_mas}")
        return result
    primary = f"{code}VA.VRL"
    if not any(e.name.replace("\\", "/").rsplit("/", 1)[-1].upper() == primary
               for e in selected):
        result["errors"].append(f"primary VRL {primary} missing from {team_mas}")
        return result
    converted_entries = []
    vrl_report = {"source_members": [], "converted": [], "failed": [],
                  "archive_members": []}
    for entry in sorted(selected, key=lambda e: e.name):
        stem = entry.name.replace("\\", "/").rsplit("/", 1)[-1]
        vrl_report["source_members"].append(stem)
        converted = track_to_gtr2._convert_member_bytes(stem, entry.data)
        if converted is None:
            vrl_report["failed"].append(stem)
            continue
        member = Path(stem).stem + ".gmt"
        converted_entries.append(mas_tool.Entry(
            name=member, offset=0, size=len(converted), zsize=0, data=converted))
        vrl_report["converted"].append(stem)
        vrl_report["archive_members"].append(member)
    result["vrl"] = vrl_report
    if not converted_entries:
        result["errors"].append("no team VRL members converted")
        return result

    configs, mapping_report = build_configs(vehicle, templates, code)
    result["mappings"] = mapping_report
    dst.mkdir(parents=True, exist_ok=True)
    for fname, data in configs.items():
        (dst / fname).write_bytes(data)
    for ext, key in (("dmg", "dmg"), ("sp", "sp"), ("aud", "aud")):
        (dst / f"{code}.{ext}").write_bytes(templates[key])
    mapping_report["template_fallbacks"].extend([
        f"{code}.dmg (stock damage constants)",
        f"{code}.sp (stock suspension model; legacy suspension fields unmapped)",
        f"{code}.aud (stock default audio map; source sounds unmapped)",
        "HeadPhysics=headphysics.hed (stock shared)"])
    mas_tool.write_archive(dst / f"{code}.gtr", converted_entries, mas_type=0)

    import race07_vehicle_to_gtr2 as r07
    import vehicle_package_report as vpr
    result["validation"] = r07.validate_output(dst)
    audit = vpr.audit_vehicle_package(dst)
    result["audit"] = {
        "problems": vpr._problem_count(audit),
        "cars": audit.get("cars", 0),
        "cas_files": audit.get("cas_files", 0),
        "local_archives": audit.get("local_archives", 0),
        "archive_members": audit.get("archive_members", 0),
        "unresolved_meshes": audit.get("unresolved_meshes", []),
        "missing_car_keys": audit.get("missing_car_keys", []),
        "missing_car_refs": audit.get("missing_car_refs", []),
        "missing_mas": audit.get("missing_mas", []),
        "stale_mas": audit.get("stale_mas", []),
        "gmt_parse_errors": audit.get("gmt_parse_errors", []),
        "material_warnings": audit.get("material_warnings", 0),
        "unresolved_texture_names": audit.get("unresolved_texture_names", []),
        "physics_parse_errors": audit.get("physics", {}).get("parse_errors", []),
        "physics_validation_warnings": audit.get("physics", {}).get(
            "validation_warnings", []),
        "issue_taxonomy": audit.get("issue_taxonomy", {}),
    }
    unresolved_tex = result["audit"].get("unresolved_texture_names", [])
    stock_members: set[str] = set()
    talent = (CORPUS_ROOT / "GTR2Steam/GameData/Teams/TALENT.GTR")
    if talent.is_file() and unresolved_tex:
        try:
            _tm, te = mas_tool.read_archive(talent, read_data=False)
            stock_members = {Path(e.name).name.lower() for e in te}
        except Exception:
            stock_members = set()
    result["residuals"] = {
        "unresolved_texture_names": unresolved_tex,
        "stock_shared_texture_refs": [
            n for n in unresolved_tex if n.lower() in stock_members],
        "other_unresolved_texture_names": [
            n for n in unresolved_tex if n.lower() not in stock_members],
        "notes": "F1 2000 VRL source meshes carry no material/texture names; "
                 "GTR2 template material references stock TALENT.GTR driver "
                 "arm textures (shared stock dependency).",
    }
    ok = (result["validation"].get("ok")
          and result["audit"]["problems"] == 0 and not result["errors"])
    result["status"] = "converted" if ok else "invalid"
    return result


def discover_vehicles(root: str | Path) -> list[Path]:
    base = Path(root)
    if not base.is_dir():
        return []
    return sorted(p for p in base.rglob("*")
                  if p.is_file() and p.suffix.lower() == ".veh")


def convert_all(root: str | Path, target: str | Path, *,
                limit: int | None = None) -> dict:
    """Convert every discovered F1 2000/F1CS2000 ``.VEH`` into a package."""
    base, dst_root = Path(root), Path(target)
    paths = discover_vehicles(base)
    if limit is not None and limit > 0:
        paths = paths[:limit]
    template_paths = scgt_car._template_paths()
    missing = [k for k, p in template_paths.items() if not p.is_file()]
    if missing:
        return {"status": "error", "errors": [
            f"GTR2 stock templates missing: {missing}"], "results": [],
            "summary": {}}
    templates = {k: p.read_bytes() for k, p in template_paths.items()}
    dst_root.mkdir(parents=True, exist_ok=True)
    results = []
    counts: dict[str, int] = {}
    for path in paths:
        stem = path.stem
        dst = dst_root / stem
        rep = convert_vehicle(path, dst, templates=templates)
        counts[rep["status"]] = counts.get(rep["status"], 0) + 1
        audit = rep.get("audit") or {}
        mappings = rep.get("mappings") or {}
        results.append({
            "vehicle": rep.get("vehicle"), "code": rep.get("code"),
            "source": rep.get("source"), "target": rep.get("target"),
            "status": rep.get("status"), "errors": rep.get("errors", []),
            "vrl_converted": len(rep.get("vrl", {}).get("converted", [])),
            "vrl_failed": rep.get("vrl", {}).get("failed", []),
            "validation_ok": (rep.get("validation") or {}).get("ok"),
            "audit_problems": audit.get("problems"),
            "audit_archive_members": audit.get("archive_members"),
            "audit_material_warnings": audit.get("material_warnings"),
            "residuals": rep.get("residuals", {}),
            "applied_mapping_count": len(mappings.get("applied_mappings", [])),
            "applied_mappings": mappings.get("applied_mappings", []),
            "template_fallback_count": len(mappings.get("template_fallbacks", [])),
            "unmapped_source_field_count": len(
                mappings.get("unmapped_source_fields", [])),
        })
    status = "converted" if paths and counts.get("converted") == len(paths) else (
        "partial" if counts.get("converted") else "failed")
    return {
        "source_root": str(base), "target": str(dst_root),
        "status": status, "results": results,
        "summary": {
            "vehicles": len(paths), "counts": counts,
            "vrl_converted_total": sum(
                r["vrl_converted"] for r in results),
            "clean_audit": sum(
                1 for r in results if r["status"] == "converted"
                and r["audit_problems"] == 0),
        },
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=None,
                    help="F1 2000/VEHICLES or F1CS2000 VEHICLES root")
    ap.add_argument("--veh", default=None, help="single .VEH file")
    ap.add_argument("--target", required=True, help="output package root")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--report", default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if args.veh:
        rep = convert_vehicle(args.veh, args.target)
    elif args.root:
        rep = convert_all(args.root, args.target,
                          limit=args.limit if args.limit > 0 else None)
    else:
        ap.error("provide --root or --veh")
    if args.report:
        out = Path(args.report)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(rep, indent=2, sort_keys=True) + "\n")
    if args.json or not args.report:
        print(json.dumps(rep, indent=2, sort_keys=True))
    else:
        summary = rep.get("summary") or {
            "status": rep.get("status"), "errors": rep.get("errors"),
            "audit": rep.get("audit")}
        print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if rep.get("status") == "converted" else 1


if __name__ == "__main__":
    raise SystemExit(main())
