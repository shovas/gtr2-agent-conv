#!/usr/bin/env python3
"""Bounded Sports Car GT legacy ``.VEH``/CDB car-package converter.

Sports Car GT cars are stored as INI-like ``.VEH``/``.VHS`` records inside
``dat/VEHICLE.MAS`` plus per-code VRL geometry in ``Mas/CDB.MAS``. This module
maps explicitly documented source fields into GTR2 car/config files using stock
GTR2 templates for the GTR2-only keys, converts the car's CDB VRLs to GTR2 GMTs
and emits a structurally auditable car package plus a provenance report.

Only defensible field transfers are applied (mass/inertia, full-throttle torque
curve, gear ratios, tire radius, wheel-drive enum, metadata); unsupported or
unit-ambiguous fields are reported rather than silently guessed. This is offline
structural conversion, not in-game acceptance.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import struct
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import mas_tool  # noqa: E402
import scgt_vehicle as scgt  # noqa: E402
import track_to_gtr2  # noqa: E402
import track_material_closure as tmc  # noqa: E402


def _valid_bmp(data: bytes) -> bool:
    if len(data) < 54 or data[:2] != b'BM':
        return False
    size, offset, dib = (struct.unpack_from('<I', data, pos)[0]
                         for pos in (2, 10, 14))
    width, height = struct.unpack_from('<ii', data, 18)
    return (size == len(data) and 54 <= offset <= size and dib >= 40
            and 0 < width <= 16384 and 0 < abs(height) <= 16384)


class _CmapsIndex:
    """One source archive index and memoized decoded images for a batch."""
    def __init__(self, path: Path):
        self.path = path
        self.archive_sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
        _mt, entries = mas_tool.read_archive(path)
        self.by_name: dict[str, list[mas_tool.Entry]] = {}
        for entry in entries:
            name = Path(entry.name.replace('\\', '/')).name.lower()
            self.by_name.setdefault(name, []).append(entry)
        self.decoded: dict[str, bytes | None] = {}

    def get(self, name: str) -> tuple[bytes | None, str]:
        matches = self.by_name.get(name.lower(), [])
        if len(matches) != 1:
            return None, 'absent' if not matches else 'duplicate_casefold_member'
        if name.lower() not in self.decoded:
            try:
                data = track_to_gtr2._decode_archive_bmp_member(self.path, matches[0])
            except (OSError, ValueError, struct.error):
                data = b''
            self.decoded[name.lower()] = data if _valid_bmp(data) else None
        return (self.decoded[name.lower()], 'ok' if self.decoded[name.lower()]
                is not None else 'invalid_decoded_bmp')


def _cmaps_path(cdb: Path, explicit: str | Path | None) -> Path | None:
    if explicit is not None:
        path = Path(explicit)
        return path if path.is_file() else None
    matches = [p for p in cdb.parent.iterdir()
               if p.is_file() and p.name.lower() == 'cmaps.mas']
    return matches[0] if len(matches) == 1 else None


def _template_paths() -> dict[str, Path]:
    teams = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
    return {
        "hdc": teams / "GT" / "Lister Storm Teams" / "CreationLister.hdc",
        "eng": teams / "GT" / "Lister Storm Teams" / "Listerfactory_V12.eng",
        "car": (teams / "GT" / "Lister Storm Teams"
                / "Creation Autosportif" / "03019_GT_Lister.car"),
        "tyr": teams / "Pirelli_GT.tyr",
        "dmg": teams / "GT" / "Lister Storm Teams" / "Lister_damage.dmg",
        "sp": teams / "GT" / "Lister Storm Teams" / "Listergt.sp",
        "aud": teams / "default.aud",
    }


def _numbers(raw: str | None) -> list[float]:
    if not raw:
        return []
    return [float(x) for x in re.findall(
        r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", raw)]


def _fmt(value: float) -> str:
    return f"{value:.6g}"


def _replace_keys(text: str, values: dict[str, str]) -> str:
    """Replace existing GDB/HDC lines by case-insensitive key, preserving order."""
    lower = {k.lower(): (k, v) for k, v in values.items()}
    seen: set[str] = set()
    out: list[str] = []
    for line in text.splitlines(keepends=True):
        body = line.rstrip("\r\n")
        ending = line[len(body):]
        match = re.match(r"^(\s*)([A-Za-z_][\w]*)(\s*=\s*)(.*)$", body)
        if match:
            lk = match.group(2).lower()
            if lk in lower:
                key, val = lower[lk]
                # Preserve an inline comment when present.
                rest = match.group(4)
                comment = ""
                if "//" in rest:
                    comment = " " + rest[rest.index("//"):]
                out.append(f"{match.group(1)}{key}{match.group(3)}{val}{comment}{ending}")
                seen.add(lk)
                continue
        out.append(line)
    missing = [k for k in lower if k not in seen]
    if missing:
        if out and not out[-1].endswith(("\n", "\r")):
            out.append("\r\n")
        for key in missing:
            original, val = lower[key]
            out.append(f"{original}={val}\r\n")
    return "".join(out)


def _frac_pair(value: Decimal) -> tuple[int, int]:
    """Return GTR2 ``(a, b)`` with effective ratio b/a exactly equal to value."""
    frac = Fraction(value)
    if frac <= 0:
        raise ValueError(f"gear ratio must be positive: {value}")
    return frac.denominator, frac.numerator


def _map_vehicle_metadata(vehicle: scgt.ScgtVehicle) -> dict:
    meta = vehicle.metadata
    driver1 = (meta.get("driver1", "").split("/", 1)[0].strip()
               or "Driver")
    driver2 = meta.get("driver2", "").split("/", 1)[0].strip()
    desc = meta.get("descfile", vehicle.name)
    number_match = re.search(r"#\s*(\d+)", desc)
    number = number_match.group(1) if number_match else ""
    return {
        "number": number,
        "team": meta.get("teamname", ""),
        "description": desc,
        "engine": meta.get("enginetype", ""),
        "manufacturer": meta.get("manufacturer", ""),
        "class": meta.get("descclass", ""),
        "driver1": driver1,
        "driver2": driver2,
    }


def build_configs(vehicle: scgt.ScgtVehicle, templates: dict[str, bytes],
                  code: str) -> tuple[dict[str, bytes], dict]:
    """Build GTR2 config files for one SCGT vehicle from templates.

    Returns ``(files_by_name, mapping_report)``. Every applied transfer and
    template fallback is recorded in mapping_report.
    """
    report = {
        "applied_mappings": [],
        "template_fallbacks": [],
        "unmapped_source_fields": [],
        "unit_conversions": [],
    }
    meta = _map_vehicle_metadata(vehicle)

    # ---- HDC: body mass/inertia + drivetrain/file references -------------
    hdc_values: dict[str, str] = {}
    mass = _numbers(vehicle.first("body", "mass"))
    if mass:
        hdc_values["Mass"] = _fmt(mass[0])
        report["applied_mappings"].append({
            "source": "body.mass", "target": "Mass", "value": _fmt(mass[0]),
            "provenance": "direct (SI kg)"})
    else:
        report["template_fallbacks"].append("hdc.Mass")
    inertia = _numbers(vehicle.first("body", "inertia"))
    if len(inertia) >= 3:
        val = f"({_fmt(inertia[0])},{_fmt(inertia[1])},{_fmt(inertia[2])})"
        hdc_values["Inertia"] = val
        report["applied_mappings"].append({
            "source": "body.inertia", "target": "Inertia", "value": val,
            "provenance": "direct (SI kg*m^2)"})
    else:
        report["template_fallbacks"].append("hdc.Inertia")
    drive = (vehicle.first("driveline", "drive") or "").strip().upper()
    drive_map = {"REAR": "REAR", "RWD": "REAR", "FRONT": "FRONT",
                 "FWD": "FRONT", "FOUR": "FOUR", "4WD": "FOUR",
                 "AWD": "FOUR"}
    if drive in drive_map:
        hdc_values["WheelDrive"] = drive_map[drive]
        report["applied_mappings"].append({
            "source": "driveline.drive", "target": "WheelDrive",
            "value": drive_map[drive], "provenance": "enum mapping"})
    elif drive:
        report["unmapped_source_fields"].append({
            "field": "driveline.drive", "value": drive,
            "reason": "unknown wheel-drive enum"})
    brake_distrib = _numbers(vehicle.first("controls", "front_brake_distrib"))
    if brake_distrib and 0.0 <= brake_distrib[0] <= 1.0:
        rear_fraction = 1.0 - brake_distrib[0]
        hdc_values["RearBrakeRange"] = f"({_fmt(rear_fraction)}, 0.005, 1)"
        hdc_values["RearBrakeSetting"] = "0"
        report["applied_mappings"].append({
            "source": "controls.front_brake_distrib",
            "target": "hdc.RearBrakeRange/RearBrakeSetting",
            "value": _fmt(rear_fraction),
            "provenance": "front fraction -> rear fraction (1 - front); "
                          "single-step GTR2 rear-brake range"})
    auto_shift = _numbers(vehicle.first("engine", "auto_shift_rpm"))
    if auto_shift and auto_shift[0] > 0:
        hdc_values["UpshiftAlgorithm"] = f"(0.0, {_fmt(auto_shift[0])})"
        report["applied_mappings"].append({
            "source": "engine.auto_shift_rpm", "target": "hdc.UpshiftAlgorithm",
            "value": hdc_values["UpshiftAlgorithm"],
            "provenance": "exact shift RPM in GTR2 second-field semantics; "
                          "first ratio field disabled (0.0)"})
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
        vals = _numbers(raw)
        if vals:
            gears.append(vals[0])
    if gears:
        hdc_values["ForwardGears"] = str(len(gears))
        for i in range(len(gears)):
            hdc_values[f"Gear{i + 1}Setting"] = str(i)
        report["applied_mappings"].append({
            "source": "gears.gear", "target": "ForwardGears/GearNSetting",
            "value": f"{len(gears)} forward gears (indices 0..{len(gears) - 1})",
            "provenance": "ordered pool mapping"})
    else:
        report["template_fallbacks"].append("hdc.ForwardGears/gear settings")
    hdc_text = _replace_keys(templates["hdc"].decode("latin-1"), hdc_values)
    hdc = hdc_text.encode("latin-1")

    # Unsupported/unmapped fields are explicitly listed (not silently copied).
    for section, keys in (
            ("body", ("center_height", "weight_distrib", "eyepoint", "fuel",
                      "capacity", "damage", "coll_all", "coll_player",
                      "coll_top")),
            ("aerodynamics", ("airdam_angle", "airdam_func", "airdam_center",
                              "rearwing_angle", "rearwing_func",
                              "rearwing_center", "downforce_coeff",
                              "drag_coeff", "drag_center", "side_skirts")),
            ("suspension", ("geometry", "rollbar_front", "rollbar_rear",
                            "antipitch_susp")),
            ("controls", ("steering_ratio", "braking_ratio",
                          "front_brake_distrib")),
            ("frontwheels", ("friction", "rolling_resistance", "compound",
                             "lateral_coeff", "longitudinal_coeff",
                             "tire_mass", "tire_inertia", "spring_coeff",
                             "shock_bump", "shock_rebound", "bumpstop_limit",
                             "bumpstop_len", "bumpstop_coeff", "ride_height",
                             "ride_height_adj", "camber", "pressure")),
            ("rearwheels", ("friction", "rolling_resistance", "compound",
                            "lateral_coeff", "longitudinal_coeff",
                            "tire_mass", "tire_inertia", "spring_coeff",
                            "shock_bump", "shock_rebound", "bumpstop_limit",
                            "bumpstop_len", "bumpstop_coeff", "ride_height",
                            "ride_height_adj", "camber", "pressure")),
            ("engine", ("hybrid", "auto_shift_rpm", "maximum_rpm",
                        "engine_friction", "throttle_rpm_ratio")),
            ("driveline", ("final_drive_ratio",)),
            ("gears", ("gear_reverse",)),
            ("sounds", tuple(vehicle.sections.get("sounds", {}).keys()))):
        for key in keys:
            vals = vehicle.values(section, key)
            if vals:
                report["unmapped_source_fields"].append({
                    "field": f"{section}.{key}", "value": vals[:3],
                    "reason": "no verified GTR2 semantic/unit mapping; "
                              "template fallback used where applicable"})

    # ---- ENG: full-throttle torque curve + inertia/rev limit -------------
    curve_src = []
    for raw in vehicle.values("engine", "rpm_torque"):
        vals = _numbers(raw)
        if len(vals) >= 2:
            curve_src.append((vals[0], vals[1]))
    if len(curve_src) < 2 or any(a[0] >= b[0]
                                for a, b in zip(curve_src, curve_src[1:])):
        raise ValueError("SCGT engine.rpm_torque needs >=2 increasing RPM points")
    template_eng = templates["eng"].decode("latin-1")
    template_curve = []
    for line in template_eng.splitlines():
        m = re.match(r"\s*RPMTorque\s*=\s*\(([^)]*)\)", line, re.I)
        if m:
            vals = _numbers(m.group(1))
            if len(vals) >= 3:
                template_curve.append((vals[0], vals[1]))

    def back_torque(rpm: float) -> float:
        if not template_curve:
            return -abs(0.01 * rpm)
        if rpm <= template_curve[0][0]:
            return template_curve[0][1]
        for (r0, t0), (r1, t1) in zip(template_curve, template_curve[1:]):
            if rpm <= r1:
                if r1 == r0:
                    return t0
                return t0 + (t1 - t0) * (rpm - r0) / (r1 - r0)
        # Extrapolate gently beyond template end.
        r0, t0 = template_curve[-1]
        r1, t1 = template_curve[-2]
        slope = (t0 - t1) / (r0 - r1) if r0 != r1 else 0.0
        return t0 + slope * (rpm - r0)

    curve_lines = []
    for rpm, torque in curve_src:
        friction = back_torque(rpm)
        curve_lines.append(
            f"RPMTorque=({_fmt(rpm)}, {_fmt(friction)}, {_fmt(torque)})")
    eng_lines = []
    inserted = False
    for line in template_eng.splitlines():
        if re.match(r"\s*RPMTorque\s*=", line, re.I):
            if not inserted:
                eng_lines.extend(curve_lines)
                inserted = True
            continue
        eng_lines.append(line)
    if not inserted:
        eng_lines = curve_lines + eng_lines
    eng_values: dict[str, str] = {}
    report["applied_mappings"].append({
        "source": "engine.rpm_torque", "target": "RPMTorque torque column",
        "value": f"{len(curve_src)} points",
        "provenance": "full-throttle torque Nm direct; closed-throttle "
                      "back-torque column interpolated from stock template"})
    report["template_fallbacks"].append(
        "eng.RPMTorque[1] closed-throttle back-torque column")
    inertia_vals = _numbers(vehicle.first("engine", "engine_inertia"))
    if inertia_vals:
        eng_values["EngineInertia"] = _fmt(inertia_vals[0])
        report["applied_mappings"].append({
            "source": "engine.engine_inertia", "target": "eng.EngineInertia",
            "value": _fmt(inertia_vals[0]),
            "provenance": "direct SI kg*m^2"})
    idle_vals = _numbers(vehicle.first("engine", "idle_throttle"))
    if idle_vals:
        eng_values["IdleThrottle"] = _fmt(idle_vals[0])
        report["applied_mappings"].append({
            "source": "engine.idle_throttle", "target": "eng.IdleThrottle",
            "value": _fmt(idle_vals[0]),
            "provenance": "direct throttle multiplier"})
    max_rpm = _numbers(vehicle.first("engine", "maximum_rpm"))
    if max_rpm:
        eng_values["RevLimitRange"] = f"({_fmt(max_rpm[0])}, 100.0, 1)"
        eng_values["RevLimitSetting"] = "0"
        report["applied_mappings"].append({
            "source": "engine.maximum_rpm", "target": "RevLimitRange/Setting",
            "value": _fmt(max_rpm[0]),
            "provenance": "single-step rev-limit range at source maximum_rpm"})
    eng = _replace_keys("\n".join(eng_lines) + "\n", eng_values).encode("latin-1")

    # ---- GRB: exact decimal gear ratios as tooth pairs -------------------
    grb_lines = [f"// Sports Car GT {vehicle.name} gear ratios converted", "[GEAR_RATIOS]"]
    for raw in vehicle.values("gears", "gear"):
        vals = _numbers(raw)
        if vals:
            pair = _frac_pair(Decimal(str(vals[0])))
            grb_lines.append(
                f"ratio=({pair[0]},{pair[1]}) // {vals[0]:.3f}")
    final_vals = _numbers(vehicle.first("driveline", "final_drive_ratio"))
    if not final_vals:
        raise ValueError("SCGT driveline.final_drive_ratio missing")
    final_pair = _frac_pair(Decimal(str(final_vals[0])))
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
            "reason": "GTR2 .grb parser requires positive tooth pairs; reverse "
                      "ratio left as template/default"})

    # ---- TYR: stock template with source tire radius ---------------------
    tyr_text = templates["tyr"].decode("latin-1")
    front_r = _numbers(vehicle.first("frontwheels", "tire_radius"))
    rear_r = _numbers(vehicle.first("rearwheels", "tire_radius"))
    if front_r or rear_r:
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
                val = front_r[0] if section == "FRONT" and front_r else (
                    rear_r[0] if section == "REAR" and rear_r else None)
                if val is not None:
                    lines[i] = re.sub(
                        r"(^\s*Radius\s*=\s*)[^\s/]+",
                        lambda m: m.group(1) + _fmt(val), line)
                    radius_done[section] = True
                if all(radius_done.values()):
                    break
        tyr_text = "".join(lines)
        report["applied_mappings"].append({
            "source": "frontwheels.tire_radius/rearwheels.tire_radius",
            "target": "TYR first compound FRONT/REAR Radius",
            "value": f"{front_r[:1]} / {rear_r[:1]}",
            "provenance": "direct SI meters; template slip curves retained"})
        report["template_fallbacks"].append(
            "tyr grip/slip curves (source wheel friction/slip coefficients unmapped)")
    tyr = tyr_text.encode("latin-1")

    # ---- CAR: template keys + source metadata ----------------------------
    pre = vehicle.first("body", "eyepoint")
    car_values = {
        "HDVehicle": f"{code}.hdc",
        "Graphics": f"{code}.cas",
        "Sounds": f"{code}.aud",
        "HeadPhysics": "headphysics.hed",
        "Number": meta["number"],
        "Team": f'"{meta["team"]}"',
        "Driver": f'"{meta["driver1"]}"',
        "Driver1": f'"{meta["driver1"]}"',
        "Driver2": f'"{meta["driver2"]}"',
        "Description": f'"{meta["description"]}"',
        "Engine": f'"{meta["engine"]}"',
        "Manufacturer": f'"{meta["manufacturer"]}"',
        "classes": f'"{meta["class"]}"' if meta["class"] else '""',
        "Category": f'"{meta["class"]}"' if meta["class"] else '""',
    }
    if pre:
        vals = _numbers(pre)
        if len(vals) >= 3:
            car_values["Eyepoint"] = (
                f"({_fmt(vals[0])}, {_fmt(vals[1])}, {_fmt(vals[2])})")
            report["applied_mappings"].append({
                "source": "body.eyepoint", "target": "car.Eyepoint",
                "value": car_values["Eyepoint"],
                "provenance": "direct (source/GTR2 driver-eyepoint convention)"})
    car = _replace_keys(templates["car"].decode("latin-1"),
                        car_values).encode("latin-1")
    report["template_fallbacks"].append(
        "car.ExternalDriverPosition/SteeringWheelAxis/gauge/camera keys "
        "from stock template")

    # ---- CAS: one primary VRL mesh; archive contains all converted VRLs --
    cas = (
        f"// Sports Car GT {vehicle.name} converted by scgt_car_to_gtr2.py\r\n"
        f"SearchPath=<TEAMDIR>\r\n"
        f"MASFile={code}.gtr\r\n"
        f"Instance=SLOT<ID>\r\n{{\r\n"
        f"  Moveable=True\r\n"
        f"  MeshFile={code}VA.gmt CollTarget=True HATTarget=False "
        f"LODIn=(0.0) LODOut=(1000.0)\r\n"
        f"  Actor=VEHICLE\r\n}}\r\n").encode("latin-1")

    mapped_source_fields = {
        "body.mass", "body.inertia", "driveline.drive", "gears.gear",
        "engine.rpm_torque", "engine.maximum_rpm", "engine.engine_inertia",
        "engine.idle_throttle", "engine.auto_shift_rpm",
        "driveline.final_drive_ratio", "frontwheels.tire_radius",
        "rearwheels.tire_radius", "body.eyepoint",
        "controls.front_brake_distrib",
    }
    filtered_unmapped = []
    seen_unmapped = set()
    for item in report["unmapped_source_fields"]:
        field = item["field"]
        if field in mapped_source_fields or field in seen_unmapped:
            continue
        seen_unmapped.add(field)
        filtered_unmapped.append(item)
    report["unmapped_source_fields"] = filtered_unmapped

    files = {
        f"{code}.hdc": hdc,
        f"{code}.eng": eng,
        f"{code}.grb": grb,
        f"{code}.tyr": tyr,
        f"{code}.car": car,
        f"{code}.cas": cas,
    }
    return files, report


def convert_vehicle(vehicle_mas: str | Path, cdb_mas: str | Path,
                    selector: str, target: str | Path, *,
                    templates: dict[str, bytes] | None = None,
                    cmaps_mas: str | Path | None = None,
                    _cmaps_index: _CmapsIndex | None = None) -> dict:
    """Convert one SCGT vehicle (name or four-char code) into a GTR2 package."""
    vm = Path(vehicle_mas)
    cm = Path(cdb_mas)
    dst = Path(target)
    result = {
        "selector": selector, "vehicle": None, "code": None,
        "target": str(dst), "status": "failed", "errors": [],
        "mappings": {}, "vrl": {}, "validation": None, "audit": None,
    }
    vehicles = scgt.load_vehicle_mas(vm)
    matches = [(name, v) for name, v in sorted(vehicles.items())
               if name.upper() == selector.upper()
               or v.code.upper() == selector.upper()
               or Path(name).stem.upper() == selector.upper()]
    if not matches:
        result["errors"].append(f"vehicle {selector!r} not found in {vm}")
        return result
    name, vehicle = matches[0]
    result["vehicle"], result["code"] = name, vehicle.code
    problems = scgt.validate_scgt_vehicle(vehicle)
    if problems:
        result["errors"].extend(problems)
        return result
    if templates is None:
        template_paths = _template_paths()
        missing = [k for k, p in template_paths.items() if not p.is_file()]
        if missing:
            result["errors"].append(f"GTR2 stock templates missing: {missing}")
            return result
        templates = {k: p.read_bytes() for k, p in template_paths.items()}

    _mt, entries = mas_tool.read_archive(cm)
    by_name = {e.name.upper(): e for e in entries if e.data is not None}
    cdb_names = list(by_name)
    vrl_names = scgt.car_vrl_members(cdb_names, vehicle)
    if not vrl_names:
        result["errors"].append(
            f"no CDB VRL members for code {vehicle.code} in {cm}")
        return result
    converted_entries = []
    vrl_report = {"source_members": vrl_names, "converted": [],
                  "failed": [], "archive_members": []}
    for vrl_name in vrl_names:
        entry = by_name.get(vrl_name.upper())
        if entry is None:
            continue
        converted = track_to_gtr2._convert_member_bytes(
            vrl_name, entry.data)
        if converted is None:
            vrl_report["failed"].append(vrl_name)
            continue
        member_name = Path(vrl_name).stem + ".gmt"
        converted_entries.append(mas_tool.Entry(
            name=member_name, offset=0, size=len(converted), zsize=0,
            data=converted))
        vrl_report["converted"].append(vrl_name)
        vrl_report["archive_members"].append(member_name)
    result["vrl"] = vrl_report
    if not converted_entries:
        result["errors"].append("no CDB VRL members converted")
        return result

    configs, mapping_report = build_configs(vehicle, templates, vehicle.code)
    result["mappings"] = mapping_report

    cmaps_path = _cmaps_path(cm, cmaps_mas)
    cmaps = _cmaps_index
    if cmaps is None and cmaps_path is not None:
        try:
            cmaps = _CmapsIndex(cmaps_path)
        except (OSError, ValueError, struct.error):
            cmaps = None
    image_names: set[str] = set()
    for entry in converted_entries:
        for ref in tmc.active_texture_refs_in_gmt(entry.name, entry.data):
            name = Path(ref['basename']).name
            if name.lower().endswith('.bmp'):
                image_names.add(name.lower())
    images: list[mas_tool.Entry] = []
    image_provenance: list[dict] = []
    image_residuals: list[dict] = []
    for name in sorted(image_names):
        data, reason = cmaps.get(name) if cmaps is not None else (None, 'cmaps_unavailable')
        if data is None:
            image_residuals.append({'name': name, 'reason': reason})
            continue
        source_entry = cmaps.by_name[name][0]
        images.append(mas_tool.Entry(name=source_entry.name, offset=0,
                                     size=len(data), zsize=0, data=data))
        image_provenance.append({
            'name': source_entry.name, 'source_archive': str(cmaps.path),
            'source_archive_sha256': cmaps.archive_sha256,
            'source_member': source_entry.name,
            'source_member_sha256': hashlib.sha256(source_entry.data or b'').hexdigest(),
            'decoded_bmp_sha256': hashlib.sha256(data).hexdigest(),
        })
    result['cmaps'] = {'source_archive': str(cmaps.path) if cmaps else None,
                       'requested_names': len(image_names),
                       'emitted_names': len(images), 'provenance': image_provenance,
                       'residuals': image_residuals}
    image_archive_name = f'{vehicle.code}_CMAPS.gtr'
    if images:
        configs[f'{vehicle.code}.cas'] = configs[f'{vehicle.code}.cas'].replace(
            f'MASFile={vehicle.code}.gtr\r\n'.encode('latin-1'),
            (f'MASFile={vehicle.code}.gtr\r\n'
             f'MASFile={image_archive_name}\r\n').encode('latin-1'), 1)

    dst.mkdir(parents=True, exist_ok=True)
    for fname, data in configs.items():
        (dst / fname).write_bytes(data)
    # Template fallback companions: damage/suspension/audio, shared headphysics.
    (dst / f"{vehicle.code}.dmg").write_bytes(templates["dmg"])
    (dst / f"{vehicle.code}.sp").write_bytes(templates["sp"])
    (dst / f"{vehicle.code}.aud").write_bytes(templates["aud"])
    mapping_report["template_fallbacks"].extend([
        f"{vehicle.code}.dmg (stock damage constants)",
        f"{vehicle.code}.sp (stock suspension model; source geometry EZ1 unmapped)",
        f"{vehicle.code}.aud (stock default audio map; source sounds unmapped)",
        "HeadPhysics=headphysics.hed (stock shared)"])
    mas_tool.write_archive(dst / f"{vehicle.code}.gtr",
                           converted_entries, mas_type=0)
    if images:
        image_archive = dst / image_archive_name
        mas_tool.write_archive(image_archive, images, mas_type=0)
        _mt, reread = mas_tool.read_archive(image_archive)
        actual = {entry.name.lower(): hashlib.sha256(entry.data or b'').hexdigest()
                  for entry in reread}
        expected = {item['name'].lower(): item['decoded_bmp_sha256']
                    for item in image_provenance}
        for item in image_provenance:
            item['output_member_sha256'] = actual.get(item['name'].lower())
        if actual != expected or len(reread) != len(images):
            result['errors'].append('Cmaps output image archive failed exact readback')
        result['cmaps']['output_archive'] = image_archive_name
        result['cmaps']['output_archive_sha256'] = hashlib.sha256(
            image_archive.read_bytes()).hexdigest()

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
    talent = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
              / "TALENT.GTR")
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
        "notes": "Named SCGT VRL selectors are emitted as <name>.BMP. "
                 "Exact active BMP names are copied from readable source Cmaps "
                 "when unique; residuals remain explicit if Cmaps is absent, "
                 "ambiguous or undecodable. GTR2 template driver-arm textures "
                 "are classified separately as TALENT.GTR shared dependencies.",
    }
    structural_ok = (result["validation"].get("ok")
                     and result["audit"]["problems"] == 0
                     and not result["errors"])
    result["status"] = ("converted" if structural_ok and not image_residuals else
                        "partial" if structural_ok else "invalid")
    return result


def convert_all_vehicles(vehicle_mas: str | Path, cdb_mas: str | Path,
                         target: str | Path, *,
                         limit: int | None = None,
                         cmaps_mas: str | Path | None = None) -> dict:
    """Convert every ``.VEH`` in SCGT ``VEHICLE.MAS`` into its own package."""
    vm, cm, root = Path(vehicle_mas), Path(cdb_mas), Path(target)
    vehicles = scgt.load_vehicle_mas(vm)
    names = [n for n in sorted(vehicles)
             if Path(n).suffix.lower() == ".veh"]
    if limit is not None and limit > 0:
        names = names[:limit]
    template_paths = _template_paths()
    missing = [k for k, p in template_paths.items() if not p.is_file()]
    if missing:
        return {"status": "error", "errors": [
            f"GTR2 stock templates missing: {missing}"], "results": [],
            "summary": {}}
    templates = {k: p.read_bytes() for k, p in template_paths.items()}
    cmaps_path = _cmaps_path(cm, cmaps_mas)
    cmaps_index = None
    if cmaps_path is not None:
        try:
            cmaps_index = _CmapsIndex(cmaps_path)
        except (OSError, ValueError, struct.error):
            pass
    root.mkdir(parents=True, exist_ok=True)
    results = []
    counts: dict[str, int] = {}
    total_vrl = 0
    for name in names:
        stem = Path(name).stem or vehicles[name].code
        dst = root / stem
        rep = convert_vehicle(vm, cm, name, dst, templates=templates,
                              cmaps_mas=cmaps_mas, _cmaps_index=cmaps_index)
        counts[rep["status"]] = counts.get(rep["status"], 0) + 1
        total_vrl += len(rep.get("vrl", {}).get("converted", []))
        audit = rep.get("audit") or {}
        results.append({
            "vehicle": rep.get("vehicle"), "code": rep.get("code"),
            "selector": name, "target": rep.get("target"),
            "status": rep.get("status"), "errors": rep.get("errors", []),
            "vrl_converted": len(rep.get("vrl", {}).get("converted", [])),
            "vrl_failed": rep.get("vrl", {}).get("failed", []),
            "validation_ok": (rep.get("validation") or {}).get("ok"),
            "audit_problems": audit.get("problems"),
            "audit_archive_members": audit.get("archive_members"),
            "audit_material_warnings": audit.get("material_warnings"),
            "residuals": rep.get("residuals", {}),
            "cmaps": rep.get("cmaps", {}),
            "applied_mapping_count": len(
                rep.get("mappings", {}).get("applied_mappings", [])),
            "template_fallback_count": len(
                rep.get("mappings", {}).get("template_fallbacks", [])),
            "unmapped_source_field_count": len(
                rep.get("mappings", {}).get("unmapped_source_fields", [])),
        })
    status = "converted" if names and counts.get("converted") == len(names) else (
        "partial" if counts.get("converted") or counts.get("partial") else "failed")
    return {
        "source_vehicle_mas": str(vm), "source_cdb_mas": str(cm),
        "target": str(root), "status": status, "results": results,
        "summary": {
            "vehicles": len(names), "counts": counts,
            "vrl_converted_total": total_vrl,
            "clean_audit": sum(1 for r in results
                               if r["status"] == "converted"
                               and r["audit_problems"] == 0),
        },
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--vehicle-mas", default=None,
                    help="path to dat/VEHICLE.MAS")
    ap.add_argument("--cdb-mas", default=None,
                    help="path to Mas/CDB.MAS")
    ap.add_argument("--cmaps-mas", default=None,
                    help="explicit relocated source Mas/Cmaps.mas")
    ap.add_argument("--vehicle", default="G01BMWA",
                    help="vehicle filename/stem or four-char code")
    ap.add_argument("--all", action="store_true",
                    help="convert every .VEH into its own package directory")
    ap.add_argument("--limit", type=int, default=None,
                    help="limit vehicles with --all (bounded sample)")
    ap.add_argument("--output-dir", required=True,
                    help="target package directory (outside repo)")
    ap.add_argument("--report", default=None, help="JSON report output path")
    args = ap.parse_args(argv)
    root = CORPUS_ROOT / "SportsCarGtUsa"
    vehicle_mas = Path(args.vehicle_mas) if args.vehicle_mas else (
        root / "dat" / "VEHICLE.MAS")
    cdb_mas = Path(args.cdb_mas) if args.cdb_mas else (root / "Mas" / "CDB.MAS")
    if args.all:
        result = convert_all_vehicles(
            vehicle_mas, cdb_mas, args.output_dir, limit=args.limit,
            cmaps_mas=args.cmaps_mas)
    else:
        result = convert_vehicle(vehicle_mas, cdb_mas, args.vehicle,
                                 args.output_dir, cmaps_mas=args.cmaps_mas)
    if args.report:
        Path(args.report).parent.mkdir(parents=True, exist_ok=True)
        Path(args.report).write_text(json.dumps(result, indent=2, sort_keys=True))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result.get("status") == "converted" else 1


if __name__ == "__main__":
    raise SystemExit(main())
