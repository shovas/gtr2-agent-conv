#!/usr/bin/env python3
"""Read-only parser for Sports Car GT legacy ``VEHICLE.MAS`` car configs.

SCGT cars are not rFactor ``.veh`` key-value descriptors; they are INI-like
``.VEH``/``.VHS`` text files with ``[SOUNDS]``, ``[BODY]``, ``[AERODYNAMICS]``,
``[SUSPENSION]``, ``[CONTROLS]``, ``[ENGINE]``, ``[DRIVELINE]``, ``[GEARS]``
and wheel sections. Car body VRLs live in ``Mas/CDB.MAS`` keyed by the first
four characters of the vehicle filename (e.g. ``G01BMWA.VEH`` -> ``G01B*``).

This module only inventories/parses the legacy format and maps codes; it does
not invent a GTR2 physics/config mapping (a documented open task).
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mas_tool  # noqa: E402

_REQUIRED_SECTIONS = (
    "sounds", "body", "aerodynamics", "suspension", "controls",
    "engine", "driveline", "gears", "frontwheels", "rearwheels",
)


@dataclass
class ScgtVehicle:
    name: str
    sections: dict[str, dict[str, list[str]]] = field(
        default_factory=lambda: defaultdict(lambda: defaultdict(list)))
    metadata: dict[str, str] = field(default_factory=dict)

    def values(self, section: str, key: str) -> list[str]:
        return self.sections.get(section.lower(), {}).get(key.lower(), [])

    def first(self, section: str, key: str) -> str | None:
        vals = self.values(section, key)
        return vals[0] if vals else None

    @property
    def code(self) -> str:
        return scgt_vehicle_code(self.name)

    def to_dict(self) -> dict:
        return {"name": self.name, "code": self.code,
                "metadata": dict(self.metadata),
                "sections": {s: dict(v) for s, v in self.sections.items()}}


def scgt_vehicle_code(name: str) -> str:
    """Return the four-character CDB car code for a VEH filename."""
    return Path(name).stem[:4].upper()


def parse_scgt_vehicle(data: bytes | str, name: str = "") -> ScgtVehicle:
    """Parse one INI-like SCGT ``.VEH``/``.VHS`` text config."""
    text = data.decode("latin-1") if isinstance(data, (bytes, bytearray)) else data
    vehicle = ScgtVehicle(name=name)
    section: str | None = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("//"):
            # Leading //DescFile=... headers carry metadata in SCGT configs.
            body = line[2:].strip()
            if "=" in body:
                key, value = body.split("=", 1)
                key = key.strip().lower()
                if key in ("descfile", "descclass", "enginetype",
                           "manufacturer", "teamname", "unlockpoints",
                           "vehcost", "driver1", "driver2"):
                    vehicle.metadata.setdefault(key, value.strip())
            continue
        if line.startswith("["):
            end = line.find("]")
            if end > 1:
                section = line[1:end].strip().lower()
                vehicle.sections.setdefault(section, {})
            continue
        if "=" not in line or section is None:
            continue
        key, value = line.split("=", 1)
        key = key.strip().lower()
        if not key:
            continue
        value = value.split("//", 1)[0].strip().strip('"')
        vehicle.sections[section].setdefault(key, []).append(value)
    return vehicle


def validate_scgt_vehicle(vehicle: ScgtVehicle) -> list[str]:
    """Return obvious structural problems for an SCGT car config.

    ``[AIBASIS]`` defaults live in ``DEFAULT.VHS`` and are not required in each
    individual ``.VEH`` file.
    """
    problems = []
    for section in _REQUIRED_SECTIONS:
        if section not in vehicle.sections:
            problems.append(f"missing section [{section}]")
    for section in ("frontwheels", "rearwheels"):
        for key in ("tire_radius", "friction", "spring_coeff", "camber"):
            if not vehicle.values(section, key):
                problems.append(f"{section}: missing {key}")
    return problems


def load_vehicle_mas(path: str | Path) -> dict[str, ScgtVehicle]:
    """Parse every ``.VEH``/``.VHS`` member from an SCGT ``VEHICLE.MAS``."""
    _mtype, entries = mas_tool.read_archive(path)
    result: dict[str, ScgtVehicle] = {}
    for entry in entries:
        if entry.data is None:
            continue
        if entry.name.lower().endswith((".veh", ".vhs")):
            result[entry.name] = parse_scgt_vehicle(entry.data, entry.name)
    return result


def cdb_members(path: str | Path) -> list[str]:
    """List member names in an SCGT ``CDB.MAS`` (or other car archive)."""
    _mtype, entries = mas_tool.read_archive(path, read_data=False)
    return [entry.name for entry in entries]


def car_vrl_members(cdb_names: list[str], vehicle: ScgtVehicle) -> list[str]:
    """Return CDB VRL members associated with a vehicle's four-char code."""
    prefix = vehicle.code
    return sorted(name for name in cdb_names
                  if name.upper().startswith(prefix)
                  and name.lower().endswith(".vrl"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("vehicle_mas", help="path to dat/VEHICLE.MAS")
    ap.add_argument("--cdb", default=None, help="optional Mas/CDB.MAS path")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    vehicles = load_vehicle_mas(args.vehicle_mas)
    cdb = cdb_members(args.cdb) if args.cdb else []
    rows = []
    for name, veh in sorted(vehicles.items()):
        rows.append({
            "name": name, "code": veh.code,
            "sections": len(veh.sections),
            "problems": validate_scgt_vehicle(veh),
            "cdb_vrls": car_vrl_members(cdb, veh) if cdb else [],
        })
    if args.json:
        print(json.dumps(rows, indent=2, sort_keys=True))
    else:
        bad = sum(1 for row in rows if row["problems"])
        print(f"{len(rows)} vehicles, {bad} with structural problems"
              + (f", {sum(len(r['cdb_vrls']) for r in rows)} CDB VRL refs"
                 if cdb else ""))
        for row in rows:
            if row["problems"]:
                print(f"  {row['name']}: {row['problems']}")
    return 1 if any(row["problems"] for row in rows) else 0


if __name__ == "__main__":
    raise SystemExit(main())
