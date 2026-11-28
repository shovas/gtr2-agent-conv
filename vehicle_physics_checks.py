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


def _first(path: Path, names: tuple[str, ...]) -> Path | None:
    for name in names:
        candidate = path / name
        if candidate.is_file():
            return candidate
    return None


def analyze(tree: str | Path) -> dict:
    """Derive physical quantities and plausibility warnings for a car tree."""
    root = Path(tree)
    result: dict = {"tree": str(root), "warnings": [], "values": {}}
    eng = _first(root, ("car.eng",)) or next(iter(root.glob("*.eng")), None)
    grb = next(iter(root.glob("*.grb")), None)
    hdc = next(iter(root.glob("*.hdc")), None)
    tyr = next(iter(root.glob("*.tyr")), None)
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
        gears = ratios.get("gear_ratios", [])
        final = ratios.get("final_drive", [None])
        forward = _number(hv.get("forwardgears"))
        if forward and 0 < forward < len(gears):
            gears = gears[:int(forward)]
        result["values"]["gear_ratios"] = [round(r, 3) for r in gears]
        result["values"]["final_drive_entries"] = final
        result["values"]["bevel_entries"] = ratios.get("bevel", [])
        if gears and radius and curve:
            peak = max(curve, key=lambda pair: pair[1] * pair[0])[0]
            # [FINAL_DRIVE] may hold a bevel ratio plus selectable final
            # ratios; the fitted setup uses the first ratio, not all options.
            bevel = ratios.get("bevel", [1.0])[0]
            final_ratio = (bevel * (final[0] if final and final[0] else 1.0))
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
        path = next(iter(root.glob("*.eng")), None)
        return torque_curve(path) if path else []

    a, b = curve_of(src), curve_of(dst)
    report["source_torque_points"] = len(a)
    report["converted_torque_points"] = len(b)
    if a != b:
        report["preserved"] = False
        report["differences"].append("torque curve changed")

    def ratios_of(root: Path):
        path = next(iter(root.glob("*.grb")), None)
        return gear_ratios(path) if path else {}

    a, b = ratios_of(src), ratios_of(dst)
    if a != b:
        report["preserved"] = False
        report["differences"].append("gear ratios changed")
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
