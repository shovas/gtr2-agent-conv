#!/usr/bin/env python3
"""Independent physical checks for Race07/GTR2 vehicle configurations.

Derives quantities from the *values* rather than trusting key names: peak
power from the torque curve, theoretical speed by gear, first-gear wheel
torque and traction-limited acceleration, suspension natural frequency and
brake deceleration. Used to detect configurations that are individually
plausible but physically inconsistent after conversion.

These are offline sanity checks, not a claim about in-game physics behaviour.
"""
from __future__ import annotations

import argparse
import math
import re
from pathlib import Path

import gtl_to_gtr2 as gtl
import media_tool


def text(path: Path) -> str:
    data = path.read_bytes()
    return (media_tool.decrypt_jca_text(data) if data[:4] == b"\x0f\xb1\xff\xff"
            else data).decode("latin-1")


def values(path: Path) -> dict[str, str]:
    return gtl.gdb_key_values(text(path).encode("latin-1"))


def _number(raw: str | None) -> float | None:
    if raw is None:
        return None
    match = re.search(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", raw)
    return float(match.group()) if match else None


def torque_curve(path: Path) -> list[tuple[float, float]]:
    """Return ``(rpm, torque_nm)`` pairs from an ``.eng`` file."""
    out = []
    for match in re.finditer(r"(?im)^\s*RPMTORQUE\s*=\s*\(([^)]*)\)", text(path)):
        parts = [p.strip() for p in match.group(1).split(",")]
        if len(parts) >= 3:
            rpm, torque = _number(parts[0]), _number(parts[2])
            if rpm is not None and torque is not None:
                out.append((rpm, torque))
    return out


def gear_ratios(path: Path) -> dict[str, list[float]]:
    """Return tooth-count ratios grouped by section from a ``.grb`` file."""
    out: dict[str, list[float]] = {}
    section = None
    for line in text(path).splitlines():
        head = re.match(r"^\s*\[([^\]]+)\]", line)
        if head:
            section = head.group(1).strip().lower()
            continue
        match = re.match(r"^\s*(ratio|bevel)\s*=\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)",
                         line, re.I)
        if match and int(match.group(3)):
            # Tooth counts are driving/driven: 40/10 = 4.000 for a first gear.
            key = section or "none"
            if match.group(1).lower() == "bevel":
                key = "bevel"
            # Many .grb files are selectable ratio tables; keep options
            # separate and consume only the first final-drive ratio.
            out.setdefault(key, []).append(
                int(match.group(3)) / int(match.group(2)))
    return out


def active_gear_ratios(hv: dict[str, str],
                       ratios: dict[str, list[float]]) -> tuple[list[float], list[int]]:
    """Select the fitted gears using `.hdc` `GearNSetting` indices.

    `.grb` holds a pool of selectable ratios; `Gear1Setting=0`,
    `Gear2Setting=23`, ... index into the flat `[GEAR_RATIOS]` list. Verified
    on all 44 Race07 cars with gear files: every index is in range and every
    selected set is strictly decreasing. Taking the first N pool entries
    instead produced six nearly identical F3000 "gears".
    """
    pool = ratios.get("gear_ratios", [])
    if not pool:
        return [], []
    forward = int(_number(hv.get("forwardgears")) or 0)
    if forward <= 0:
        forward = 1
    indices: list[int] = []
    for gear in range(1, forward + 1):
        raw = hv.get(f"gear{gear}setting")
        index = int(_number(raw)) if raw is not None else gear - 1
        if not 0 <= index < len(pool):
            index = min(gear - 1, len(pool) - 1)
        indices.append(index)
    return [pool[index] for index in indices], indices


def active_final_drive(hv: dict[str, str],
                       ratios: dict[str, list[float]]) -> tuple[float, bool]:
    """Return the fitted final-drive ratio and whether its index was valid.

    Some source `.hdc` files carry a `FinalDriveSetting` from a template while
    their `.grb` has a single entry; fall back to that entry rather than
    dropping the drivetrain.
    """
    pool = ratios.get("final_drive", [])
    index = int(_number(hv.get("finaldrivesetting")) or 0)
    valid = bool(pool) and 0 <= index < len(pool)
    ratio = pool[index] if valid else (pool[0] if pool else 1.0)
    bevel = ratios.get("bevel", [1.0])[0]
    return bevel * ratio, valid


def _first(path: Path, names: tuple[str, ...]) -> Path | None:
    for name in names:
        candidate = path / name
        if candidate.is_file():
            return candidate
    return None


def _find_physics(root: Path, suffix: str,
                  preferred: tuple[str, ...] = ()) -> Path | None:
    found = _first(root, preferred)
    if found is not None:
        return found
    direct = sorted(root.glob(f"*{suffix}"))
    if direct:
        return direct[0]
    nested = sorted(root.rglob(f"*{suffix}"))
    return nested[0] if nested else None


def analyze(tree: str | Path) -> dict:
    """Derive physical quantities and plausibility warnings for a car tree."""
    root = Path(tree)
    result: dict = {"tree": str(root), "warnings": [], "values": {}}
    eng = _find_physics(root, ".eng", ("car.eng",))
    grb = _find_physics(root, ".grb")
    hdc = _find_physics(root, ".hdc")
    tyr = _find_physics(root, ".tyr")
    if not eng or not hdc:
        result["warnings"].append("missing .eng or .hdc")
        return result

    curve = torque_curve(eng)
    if curve:
        rpm, torque = max(curve, key=lambda pair: pair[1] * pair[0])
        power_kw = torque * rpm * 2 * math.pi / 60 / 1000
        result["values"].update({
            "peak_power_rpm": rpm, "peak_power_torque_nm": torque,
            "peak_power_kw": round(power_kw, 1),
            "peak_power_hp": round(power_kw * 1.341, 1),
            "peak_torque_nm": max(t for _, t in curve),
        })
        if power_kw * 1.341 > 1500:
            result["warnings"].append("peak power >1500 hp")

    hv = values(hdc)
    mass = _number(hv.get("mass"))
    if mass is None or mass <= 0:
        result["warnings"].append("missing/invalid .hdc mass")
        return result
    result["values"]["mass_kg"] = mass
    springmult = _number(hv.get("springmult")) or 1.0
    brake_torque = _number(hv.get("braketorque"))

    radius = None
    springbase = None
    if tyr:
        tv = values(tyr)
        radius = _number(tv.get("radius"))
        springbase = _number(tv.get("springbase"))
    if radius is None or radius <= 0:
        result["warnings"].append("missing/invalid tire radius")
        radius = None
    else:
        result["values"]["tire_radius_m"] = radius
    if springbase:
        frequency = math.sqrt(springbase * springmult / (mass / 4)) / (2 * math.pi)
        result["values"]["suspension_frequency_hz"] = round(frequency, 2)
        if not 0.8 <= frequency <= 4.0:
            result["warnings"].append(
                f"suspension frequency {frequency:.2f} Hz outside 0.8-4 Hz")

    if grb:
        ratios = gear_ratios(grb)
        gears, gear_indices = active_gear_ratios(hv, ratios)
        final_ratio, final_valid = active_final_drive(hv, ratios)
        result["values"]["gear_ratios"] = [round(r, 3) for r in gears]
        result["values"]["gear_setting_indices"] = gear_indices
        result["values"]["final_drive_entries"] = ratios.get("final_drive", [])
        result["values"]["final_drive_index_valid"] = final_valid
        result["values"]["bevel_entries"] = ratios.get("bevel", [])
        if len(gears) > 1 and any(a <= b for a, b in zip(gears, gears[1:])):
            result["warnings"].append("selected gear ratios not decreasing")
        if gears and radius and curve:
            peak = max(curve, key=lambda pair: pair[1] * pair[0])[0]
            speeds = [round(peak * 2 * math.pi * radius /
                            (ratio * final_ratio) * 60 / 1000, 1)
                      for ratio in gears if ratio > 0]
            result["values"]["theoretical_kmh_by_gear"] = speeds
            if speeds and max(speeds) > 500:
                result["warnings"].append("theoretical top speed >500 km/h")
            if gears[0] > 0 and final_ratio != 1.0:
                wheel_torque = max(t for _, t in curve) * gears[0] * final_ratio * 0.9
                accel_g = wheel_torque / radius / mass / 9.81
                result["values"]["first_gear_accel_g_ideal"] = round(accel_g, 2)
                if accel_g > 4.0:
                    result["warnings"].append(
                        f"first-gear ideal acceleration {accel_g:.2f} g >4 g")

    if brake_torque and radius and mass:
        decel_g = brake_torque / radius / mass / 9.81
        result["values"]["brake_decel_g_ideal"] = round(decel_g, 2)
        if decel_g > 5.0:
            result["warnings"].append(f"brake deceleration {decel_g:.2f} g >5 g")
    if result["values"].get("peak_power_hp"):
        hp = result["values"]["peak_power_hp"]
        result["values"]["kg_per_hp"] = round(mass / hp, 2)
        declared = None
        for config in root.rglob("*.car") if root.is_dir() else ():
            candidate = _number(values(config).get("horsepower"))
            if candidate:
                declared = candidate
                break
        if declared:
            result["values"]["declared_horsepower"] = declared
            error = abs(hp - declared) / declared
            result["values"]["power_vs_declared_error"] = round(error, 3)
            if error > 0.2:
                result["warnings"].append(
                    f"derived {hp:.0f} hp differs from declared {declared:.0f} hp")
    return result


def compare(source: str | Path, converted: str | Path) -> dict:
    """Verify that the conversion preserved source-specific physics values."""
    src, dst = Path(source), Path(converted)
    report: dict = {"preserved": True, "differences": []}

    def curve_of(root: Path):
        path = _find_physics(root, ".eng")
        return torque_curve(path) if path else []

    a, b = curve_of(src), curve_of(dst)
    report["source_torque_points"] = len(a)
    report["converted_torque_points"] = len(b)
    if a != b:
        report["preserved"] = False
        report["differences"].append("torque curve changed")

    def ratios_of(root: Path):
        path = _find_physics(root, ".grb")
        return gear_ratios(path) if path else {}

    a, b = ratios_of(src), ratios_of(dst)
    if a != b:
        report["preserved"] = False
        report["differences"].append("gear ratio pools changed")

    def selected_of(root: Path):
        hdc = _find_physics(root, ".hdc")
        grb = _find_physics(root, ".grb")
        if not hdc or not grb:
            return None
        return active_gear_ratios(values(hdc), gear_ratios(grb))[0]

    selected_a, selected_b = selected_of(src), selected_of(dst)
    report["source_selected_gears"] = selected_a
    report["converted_selected_gears"] = selected_b
    if selected_a != selected_b:
        report["preserved"] = False
        report["differences"].append("selected gear ratios changed")
    return report


def main(argv=None) -> int:
    import json
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("tree", help="converted car tree")
    ap.add_argument("--compare", metavar="SOURCE",
                    help="also compare against the source car tree")
    args = ap.parse_args(argv)
    report = analyze(args.tree)
    if args.compare:
        report["comparison"] = compare(args.compare, args.tree)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
