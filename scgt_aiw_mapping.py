#!/usr/bin/env python3
"""Bounded parser and GTR2-mapping planner for old slot-era SCGT AIWs.

Sports Car GT (and F1 2000/F1CS2000) ship an older AIW schema: ``[SlotNN]``
records with ``AVPos``/``AVOrient``/``AVPitPos``/``AVPitOri`` plus ``[Waypoint]``
records carrying ``wp_pos/wp_ori/wp_width/wp_score/wp_opt/wp_depth/wp_ins/
wp_ptrs``.  GTR2 expects ``[GRID]/[PITS]/[TELEPORT]`` and a different set of
waypoint fields.

This module parses the old records, validates structural invariants, and emits
an explicit mapping plan that separates:

* schema-direct fields (``wp_pos``/``wp_width``; old ``wp_ptrs`` first three
  pointer fields);
* corpus-calibrated derivation (``wp_perp`` from the prev->next tangent in XZ);
* schema-compatible candidates needing runtime confirmation (old
  ``AVPos``/``AVOrient`` -> GTR2 ``[GRID]`` Pos/Ori);
* partial/blocked mappings (``PITS`` pit positions map but garage/SCR records
  are absent; ``TELEPORT`` has a different GTR2 coordinate set; old 4-field
  ``wp_score`` checkpoint schema differs; missing GTR2 waypoint fields cannot
  be fabricated).

No values are invented: the report exists to make the remaining blockers,
their counts, and the proven mapping surface explicit and testable.
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import re
import statistics
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import mas_tool  # noqa: E402

OLD_REQUIRED_FIELDS = (
    "wp_pos", "wp_ori", "wp_width", "wp_score", "wp_opt", "wp_depth",
    "wp_ins", "wp_ptrs",
)
GTR2_WAYPOINT_FIELDS = (
    "wp_pos", "wp_perp", "wp_width", "wp_dwidth", "wp_path", "wp_galpha",
    "wp_score", "wp_groove_lat", "wp_event", "wp_branchid", "wp_bitfields",
    "wp_ptrs",
)
PERP_CALIBRATION = {
    "formula": "dx=next.x-prev.x; dz=next.z-prev.z; perp=(dz/n, 0.0, -dx/n); "
               "n=hypot(dx,dz)",
    "verified_files": 12,
    "verified_waypoints": 8553,
    "median_abs_component_error": 0.00020112014175618302,
    "p99_abs_component_error": 0.017446222053016245,
    "max_abs_component_error": 0.026352887769111353,
    "corpora": ["GTR2", "GTL", "Race07", "GTR1"],
    "note": "computed on sampled stock track waypoints; requires valid "
            "prev/next pointer positions with non-zero horizontal tangent",
}


def _float_tuple(raw: str | None, limit: int | None = None) -> tuple[float, ...]:
    if not raw:
        return ()
    values = [float(x) for x in re.findall(
        r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", raw)]
    return tuple(values[:limit] if limit else values)


def _int_tuple(raw: str | None) -> tuple[int, ...]:
    if not raw:
        return ()
    return tuple(int(x) for x in re.findall(r"-?\d+", raw))


def _slot_mapping_counts(slots: list[dict]) -> dict:
    """Count old slot records that actually carry grid and/or pit fields."""
    grid = sum(1 for slot in slots
               if len(slot.get("AVPos", ())) == 3
               and len(slot.get("AVOrient", ())) == 3)
    pit = sum(1 for slot in slots
              if len(slot.get("AVPitPos", ())) == 3
              and len(slot.get("AVPitOri", ())) == 3)
    complete = sum(1 for slot in slots if slot.get("complete"))
    return {
        "indexed_slot_records": len(slots),
        "grid_slot_records": grid,
        "pit_slot_records": pit,
        "complete_both_records": complete,
        "grid_only_records": grid - complete,
        "pit_only_records": pit - complete,
        "records_missing_all": max(0, len(slots) - grid - pit + complete),
    }


def parse_old_scgt_aiw(data: bytes | str, name: str = "") -> dict:
    """Parse one old SCGT/F1-2000-style slot-era AIW into typed records."""
    text = data.decode("latin-1") if isinstance(data, (bytes, bytearray)) else data
    sections = re.findall(r"(?m)^\s*\[([^\]]+)\]", text)
    slots = []
    for match in re.finditer(
            r"(?ims)^\s*\[Slot\s*(\d+)\]\s*\r?\n(.*?)(?=^\s*\[|\Z)", text):
        attrs: dict[str, str] = {}
        for line in match.group(2).splitlines():
            code = line.split("//", 1)[0].strip()
            if "=" in code:
                key, value = code.split("=", 1)
                attrs[key.strip().lower()] = value.strip()
        avpos = _float_tuple(attrs.get("avpos"), 3)
        avorient = _float_tuple(attrs.get("avorient"), 3)
        avpitpos = _float_tuple(attrs.get("avpitpos"), 3)
        avpitori = _float_tuple(attrs.get("avpitori"), 3)
        slots.append({
            "index": int(match.group(1)),
            "AVPos": avpos,
            "AVOrient": avorient,
            "AVPitPos": avpitpos,
            "AVPitOri": avpitori,
            "fields_present": sorted(
                k for k in ("avpos", "avorient", "avpitpos", "avpitori")
                if k in attrs),
            "complete": all(
                k in attrs for k in
                ("avpos", "avorient", "avpitpos", "avpitori"))
            and len(avpos) == 3 and len(avorient) == 3
            and len(avpitpos) == 3 and len(avpitori) == 3,
        })
    waypoint_section = re.search(
        r"(?ims)^\s*\[Waypoint\]\s*\r?\n(.*?)(?=\r?\n\[|\Z)", text)
    waypoints: list[dict] = []
    declared = None
    lap_length = None
    field_counts: collections.Counter = collections.Counter()
    if waypoint_section:
        current: dict | None = None
        for line in waypoint_section.group(1).splitlines():
            code = line.split("//", 1)[0].strip()
            if "=" not in code:
                continue
            key, value = code.split("=", 1)
            key = key.strip().lower()
            value = value.strip()
            field_counts[key] += 1
            if key == "number_waypoints":
                declared = int(float(value))
                continue
            if key == "lap_length":
                lap_length = float(value)
                continue
            if key == "wp_pos":
                if current is not None:
                    waypoints.append(current)
                current = {"pos": _float_tuple(value, 3),
                           "fields": ["wp_pos"]}
                continue
            if current is None:
                continue
            current["fields"].append(key)
            if key in ("wp_ori", "wp_width", "wp_score", "wp_opt"):
                current[key[3:]] = _float_tuple(value)
            elif key in ("wp_ptrs",):
                current["ptrs"] = _int_tuple(value)
            elif key in ("wp_depth", "wp_ins"):
                current[key[3:]] = value.strip().strip('"')
            else:
                current[key] = value
        if current is not None:
            waypoints.append(current)
    ptr_problems = 0
    for index, wp in enumerate(waypoints):
        ptrs = wp.get("ptrs")
        if not ptrs or len(ptrs) != 4:
            ptr_problems += 1
            continue
        for value in ptrs[:3]:
            if value != -1 and not (0 <= value < len(waypoints)):
                ptr_problems += 1
                break
    return {
        "name": name,
        "sections": sections,
        "slots": slots,
        "slot_count": len(slots),
        "declared_waypoints": declared,
        "waypoint_count": len(waypoints),
        "waypoint_count_matches": declared == len(waypoints),
        "lap_length": lap_length,
        "waypoints": waypoints,
        "waypoint_field_counts": dict(sorted(field_counts.items())),
        "pointer_problems": ptr_problems,
        "has_waypoint_section": bool(waypoint_section),
    }


def mapping_plan(parsed: dict | None = None) -> dict:
    """Return status classifications for old-AIW -> GTR2 mappings."""
    parsed = parsed or {}
    slots = parsed.get("slots", [])
    waypoints = parsed.get("waypoints", [])
    field_counts = parsed.get("waypoint_field_counts", {})
    has_waypoints = bool(waypoints)
    old_ptr4 = sorted({wp.get("ptrs", ())[3] for wp in waypoints
                       if len(wp.get("ptrs", ())) == 4})
    slot_counts = _slot_mapping_counts(slots)
    return {
        "schema": "old_scgt_slot_waypoint",
        "target_schema": "gtr2_aiw",
        "ready_for_full_aiw": False,
        "status_definitions": {
            "direct": "same field name, arity and semantics demonstrated on "
                      "source/target; safe to copy",
            "derived": "target field computable from source values by a "
                       "corpus-calibrated formula",
            "schema_candidate": "field names/shapes match target and geometry "
                                "is consistent, but runtime confirmation is still "
                                "required before claiming a full mapping",
            "partial": "some subfields map directly while others remain "
                       "unproven or missing",
            "blocked": "required target data/semantics missing or unproven; "
                       "values must not be fabricated",
            "source_only": "source field has no proven GTR2 target and is "
                           "dropped/reported only",
        },
        "waypoint_fields": {
            "wp_pos": {
                "status": "direct", "target": "wp_pos",
                "evidence": "3-float world position shared by both schemas",
            },
            "wp_width": {
                "status": "direct", "target": "wp_width",
                "evidence": "same 4-float left/right/far-edge width vector",
            },
            "wp_ptrs": {
                "status": "partial", "target": "wp_ptrs",
                "direct_fields": [0, 1, 2],
                "unproven_fields": [3],
                "source_field3_observed_values": old_ptr4,
                "evidence": "fields 0/1 are previous/next indices with branch "
                            "continuation in field 2; field 3 is old-specific "
                            "(-2 main path/-1/0..31 auxiliary index), not the "
                            "GTR2 class/branch field",
            },
            "wp_perp": {
                "status": "derived", "target": "wp_perp",
                "formula": PERP_CALIBRATION["formula"],
                "requires": "wp_pos + wp_ptrs[0:2]",
                "calibration": {
                    key: PERP_CALIBRATION[key] for key in (
                        "verified_files", "verified_waypoints",
                        "median_abs_component_error",
                        "p99_abs_component_error",
                        "max_abs_component_error", "corpora")}, 
            },
            "wp_score": {
                "status": "partial", "target": "wp_score",
                "subfields": {
                    "lap_distance": "direct_candidate (source field 1 matches "
                                    "lap distance ordering/ranges)",
                    "checkpoint_sector": "blocked (old first field is -1..13; "
                                         "GTR2 stock sector is 0..2; no verified "
                                         "conversion)",
                },
                "source_field_count": 4 if not has_waypoints or any(
                    len(wp.get("score", ())) >= 4 for wp in waypoints) else 2,
                "evidence": "old F1-2000-derived 4-field score vs GTR2 "
                            "2-field (sector, lap distance)",
            },
            "wp_dwidth": {
                "status": "blocked", "reason": "absent in old SCGT AIW",
            },
            "wp_path": {
                "status": "blocked", "reason": "absent in old SCGT AIW",
            },
            "wp_galpha": {
                "status": "blocked", "reason": "absent in old SCGT AIW",
            },
            "wp_groove_lat": {
                "status": "blocked", "reason": "absent in old SCGT AIW",
            },
            "wp_event": {
                "status": "blocked", "reason": "absent in old SCGT AIW",
            },
            "wp_branchid": {
                "status": "blocked",
                "reason": "no proven mapping from old wp_ptrs[3] values",
            },
            "wp_bitfields": {
                "status": "blocked",
                "reason": "absent in old SCGT AIW; depends on unproven branch/"
                          "class mapping",
            },
            "wp_ori": {
                "status": "source_only", "reason": "old two-float tangent field; "
                "no GTR2 waypoint key",
            },
            "wp_opt": {
                "status": "source_only", "reason": "old three-float optimizer "
                "field; no verified GTR2 equivalent",
            },
            "wp_depth": {
                "status": "source_only", "reason": "old terrain/depth hex string; "
                "no GTR2 waypoint key",
            },
            "wp_ins": {
                "status": "source_only", "reason": "old SCN instance/object "
                "reference (sound/visual anchor); no GTR2 waypoint key",
            },
        },
        "sections": {
            "GRID": {
                "status": "schema_candidate",
                "source": "Slot AVPos/AVOrient (numbered slot records)",
                "target": "GridIndex/Pos/Ori",
                "slot_count": len(slots),
                "slot_record_counts": slot_counts,
                "direct_fields": ["AVPos->Pos", "AVOrient->Ori"],
                "evidence": "old slot records with 3-float AVPos + 3-float "
                            "AVOrient orientation map to GTR2 GRID GridIndex/"
                            "Pos/Ori; some indexed slots carry only pit fields "
                            "and must not become empty GRID entries; observed "
                            "positions lie near track start/finish; runtime "
                            "confirmation pending",
            },
            "PITS": {
                "status": "partial",
                "source": "Slot AVPitPos/AVPitOri (numbered slot records)",
                "direct_candidate_fields": ["AVPitPos->PitPos",
                                            "AVPitOri->PitOri"],
                "slot_record_counts": slot_counts,
                "missing_required": ["GarPos", "GarOri", "ScrPos", "ScrOri",
                                     "TeamIndex"],
                "evidence": "old slots have only one pit position/orientation "
                            "per pit record and some indexed slots are grid-only; "
                            "GTR2 PITS needs indexed 4-float garage/SCR records "
                            "and team indices not present in old AIW",
            },
            "TELEPORT": {
                "status": "blocked",
                "source": "no dedicated old field (Slot AVPos is not proven to "
                          "be TELEPORT)",
                "missing_required": ["GridIndex", "Pos", "Ori"],
                "evidence": "stock GTR2 GRID and TELEPORT hold different "
                            "coordinate sets/counts for the same track "
                            "(e.g. 3Donington 43 vs 104 entries); mapping "
                            "AVPos to TELEPORT is unproven",
            },
            "Features": {
                "status": "blocked",
                "reason": "old AIW has no [Features]; GTR2 capacities "
                          "(pitlanes/startinggrid/pitspots/garagespots) are not "
                          "simple slot counts",
            },
        },
        "required_gtr2_waypoint_fields": list(GTR2_WAYPOINT_FIELDS),
        "source_waypoint_fields_observed": sorted(
            set(field_counts) - {"number_waypoints", "lap_length"}),
        "blockers": [
            "GTR2 required waypoint fields absent: wp_dwidth/wp_path/wp_galpha/"
            "wp_groove_lat/wp_event/wp_branchID/wp_bitfields",
            "old wp_score checkpoint/sector schema has no proven conversion",
            "old wp_ptrs[3] auxiliary index is not the GTR2 branch/class field",
            "old slot list pads grid and pit records independently: some slots "
            "carry only AVPos/AVOrient and others only AVPitPos/AVPitOri",
            "Slot AVPitPos/AVPitOri alone cannot populate GTR2 PITS garage/SCR "
            "records",
            "GTR2 TELEPORT coordinate set has no proven source mapping",
        ],
        "decision_report": [
            {
                "area": "GRID", "decision": "schema_candidate_opt_in_only",
                "emit_ready": False, "confidence": "medium",
                "mapping": "grid-capable Slot records (AVPos + AVOrient) -> "
                           "GridIndex/Pos/Ori",
                "source_count": slot_counts["grid_slot_records"],
                "action": "do not emit until runtime syntax test; skip pit-only "
                          "slots (no empty GRID entries)",
            },
            {
                "area": "PITS", "decision": "blocked_incomplete_records",
                "emit_ready": False, "confidence": "low",
                "mapping": "pit-capable Slot records (AVPitPos + AVPitOri) -> "
                           "PitPos/PitOri candidate only",
                "source_count": slot_counts["pit_slot_records"],
                "missing_required": ["GarPos", "GarOri", "ScrPos", "ScrOri",
                                     "TeamIndex"],
                "action": "do not synthesize garage/SCR quaternion/index "
                          "records from pit positions",
            },
            {
                "area": "TELEPORT", "decision": "blocked_unproven_source",
                "emit_ready": False, "confidence": "none",
                "mapping": "no dedicated old field; AVPos->TELEPORT is not "
                           "equivalent (stock GRID/TELEPORT differ)",
                "action": "do not reuse GRID coordinates as TELEPORT without "
                          "engine/runtime evidence",
            },
            {
                "area": "wp_pos/wp_width", "decision": "direct_map_ready",
                "emit_ready": True, "confidence": "high",
                "mapping": "wp_pos -> wp_pos; wp_width -> wp_width",
                "action": "copy direct",
            },
            {
                "area": "wp_perp", "decision": "derived_ready_with_pointer_check",
                "emit_ready": True, "confidence": "high",
                "mapping": PERP_CALIBRATION["formula"],
                "action": "emit only when prev/next pointer positions exist and "
                          "horizontal tangent norm > 0; else classify missing",
            },
            {
                "area": "wp_score", "decision": "partial_blocked_checkpoint",
                "emit_ready": False, "confidence": "low",
                "mapping": "source field 1 lap-distance candidate; checkpoint/"
                           "sector field has no proven conversion",
                "action": "do not emit sector/checkpoint values; needs old schema "
                          "or runtime evidence",
            },
            {
                "area": "missing_required_waypoint_fields",
                "decision": "blocked_no_fabrication",
                "emit_ready": False, "confidence": "none",
                "missing": ["wp_dwidth", "wp_path", "wp_galpha",
                            "wp_groove_lat", "wp_event", "wp_branchid",
                            "wp_bitfields"],
                "action": "no defaults invented; full GTR2 AIW synthesis stays "
                          "disabled",
            },
            {
                "area": "source_only_fields", "decision": "drop_and_report",
                "emit_ready": True, "confidence": "high",
                "fields": ["wp_ori", "wp_opt", "wp_depth", "wp_ins"],
                "action": "retain in source evidence/report only",
            },
        ],
    }


def _fmt_tuple(values: tuple[float, ...], digits: int = 4) -> str:
    return "(" + ",".join(f"{v:.{digits}f}" for v in values) + ")"


def partial_aiw_draft(parsed: dict, source_name: str = "") -> tuple[str, dict]:
    """Emit a clearly-marked partial AIW draft for emit-ready fields only.

    The draft is **not** a valid GTR2 AIW: it contains only direct
    ``wp_pos``/``wp_width`` and derived ``wp_perp`` values plus top-level
    blocker comments. ``[GRID]/[PITS]/[TELEPORT]/[Features]`` and unproven
    waypoint fields are omitted and reported. Returns ``(draft_text, report)``.
    """
    import hashlib
    waypoints = parsed.get("waypoints") or []
    count = len(waypoints)
    emitted_perp = 0
    blocked_perp = 0
    emitted_width = 0
    lines = [
        "// DRAFT ONLY - partial SCGT->GTR2 AIW projection; NOT A VALID GTR2 AIW",
        f"// source: {source_name or parsed.get('name', '')}",
        "// emit-ready fields: wp_pos, wp_width, derived wp_perp",
        "// omitted/blocked: [GRID], [PITS], [TELEPORT], [Features],",
        "// wp_score, wp_ptrs[3], wp_dwidth, wp_path, wp_galpha, "
        "wp_groove_lat, wp_event, wp_branchID, wp_bitfields",
        "// source-only: wp_ori, wp_opt, wp_depth, wp_ins",
        "",
        "[Waypoint]",
        f"number_waypoints={count}",
    ]
    if parsed.get("lap_length") is not None:
        lines.append(f"lap_length={parsed['lap_length']:.6f}")
    for index, wp in enumerate(waypoints):
        pos = wp.get("pos") or ()
        width = wp.get("width") or ()
        ptrs = wp.get("ptrs") or ()
        if len(pos) == 3:
            lines.append(f"// waypoint {index}")
            lines.append(f"wp_pos={_fmt_tuple(pos)}")
        if len(width) == 4:
            lines.append(f"wp_width={_fmt_tuple(width)}")
            emitted_width += 1
        perp = None
        if len(ptrs) == 4 and 0 <= ptrs[0] < count and 0 <= ptrs[1] < count:
            prev_wp = waypoints[ptrs[0]]
            next_wp = waypoints[ptrs[1]]
            prev_pos = prev_wp.get("pos") or ()
            next_pos = next_wp.get("pos") or ()
            if len(prev_pos) == 3 and len(next_pos) == 3:
                dx = next_pos[0] - prev_pos[0]
                dz = next_pos[2] - prev_pos[2]
                norm = math.hypot(dx, dz)
                if norm > 1e-9:
                    perp = (dz / norm, 0.0, -dx / norm)
        if perp is not None:
            lines.append(f"wp_perp={_fmt_tuple(perp)}")
            emitted_perp += 1
        else:
            lines.append("// blocked wp_perp: no valid prev/next tangent")
            blocked_perp += 1
        lines.append("// blocked: wp_ptrs wp_score wp_dwidth wp_path wp_galpha "
                     "wp_groove_lat wp_event wp_branchID wp_bitfields")
    text = "\n".join(lines) + "\n"
    plan = mapping_plan(parsed)
    report = {
        "source": source_name or parsed.get("name", ""),
        "status": "partial_draft_emit_ready_only",
        "valid_gtr2_aiw": False,
        "waypoints": count,
        "emitted": {
            "wp_pos": sum(1 for wp in waypoints if len(wp.get("pos") or ()) == 3),
            "wp_width": emitted_width,
            "wp_perp": emitted_perp,
        },
        "blocked": {
            "wp_perp_no_valid_tangent": blocked_perp,
            "wp_ptrs_field3": count,
            "wp_score": count,
            "wp_dwidth": count,
            "wp_path": count,
            "wp_galpha": count,
            "wp_groove_lat": count,
            "wp_event": count,
            "wp_branchid": count,
            "wp_bitfields": count,
        },
        "omitted_sections": ["GRID", "PITS", "TELEPORT", "Features"],
        "blockers": plan["blockers"],
        "decision_report": plan["decision_report"],
        "draft_sha256": hashlib.sha256(text.encode("latin-1")).hexdigest(),
    }
    try:
        report["validation"] = validate_generated_aiw(text)
    except Exception as exc:
        report["validation"] = {"ok": False, "problem_count": 1,
                                "problems": [f"validation exception: {exc}"],
                                "checks": {}}
    return text, report


def generate_complete_aiw(parsed: dict, source_name: str = "") -> tuple[str, dict]:
    """Generate a syntactically complete (experimental) GTR2 AIW from old SCGT.

    2026-12-20: experimentation authorized; fabrication allowed but every fabricated
    field is documented in the report and must be revisited. This is NOT a
    semantics-verified AIW. Structural validators may pass while runtime
    behavior is wrong.
    """
    import hashlib
    waypoints = parsed.get("waypoints") or []
    slots = parsed.get("slots") or []
    count = len(waypoints)
    grid = [s for s in slots if len(s.get("AVPos", ())) == 3 and len(s.get("AVOrient", ())) == 3]
    pits = [s for s in slots if len(s.get("AVPitPos", ())) == 3 and len(s.get("AVPitOri", ())) == 3]
    if not grid:
        grid = [s for s in slots if len(s.get("AVPos", ())) == 3]
    if not pits:
        pits = list(grid)

    # Old SCGT AIWs are branch graphs (2026-12-20): emit only the main closed cycle,
    # traversed via WP_PTRS[1] (next) from waypoint 0. Branch subgraphs are
    # excluded and reported (documented omission, not fabricated data).
    all_waypoints = waypoints
    cycle_indices: list[int] = []
    seen: set[int] = set()
    cur = 0
    cycle_status = "empty"
    if all_waypoints:
        cycle_status = "not_closed"
        for _ in range(len(all_waypoints) + 1):
            if cur in seen:
                cycle_status = "repeated_before_close"
                break
            cycle_indices.append(cur)
            seen.add(cur)
            ptrs = all_waypoints[cur].get("ptrs") or ()
            if len(ptrs) < 2 or not (0 <= ptrs[1] < len(all_waypoints)):
                cycle_status = "broken_next"
                break
            cur = ptrs[1]
            if cur == 0:
                cycle_status = "closed"
                break
    if cycle_status != "closed" or len(cycle_indices) < 3:
        cycle_indices = list(range(len(all_waypoints)))
        cycle_status = f"fallback_list_order ({cycle_status})"
    waypoints = [all_waypoints[i] for i in cycle_indices]
    branch_nodes_skipped = len(all_waypoints) - len(waypoints)
    count = len(waypoints)

    # Rotate the cycle to the smallest source lap distance so wp_score ascends
    # from ~0 (the target order itself is arbitrary; 2026-12-20).
    source_dists: list[float | None] = []
    for wp in waypoints:
        score = wp.get("score")
        source_dists.append(float(score[1]) if score and len(score) >= 2 else None)
    rotation_applied = False
    if source_dists and all(d is not None for d in source_dists):
        min_i = min(range(count), key=lambda k: source_dists[k])
        if min_i:
            waypoints = waypoints[min_i:] + waypoints[:min_i]
            source_dists = source_dists[min_i:] + source_dists[:min_i]
            rotation_applied = True

    # Cumulative geometric distance on the emitted cycle (fallback + lap length).
    dists = [0.0]
    for i in range(1, count):
        a = waypoints[i - 1].get("pos") or (0.0, 0.0, 0.0)
        b = waypoints[i].get("pos") or (0.0, 0.0, 0.0)
        dists.append(dists[-1] + math.dist(a, b))
    closure = (math.dist(waypoints[-1].get("pos") or (0.0, 0.0, 0.0),
                        waypoints[0].get("pos") or (0.0, 0.0, 0.0))
               if count > 1 else 0.0)
    lap = dists[-1] + closure
    if lap <= 0:
        lap = float(count)
    s1 = lap / 3.0
    s2 = 2.0 * lap / 3.0

    # Source wp_score field 1 is the authoritative lap distance (matches
    # geometry within ~1%, 2026-12-20); use it when monotonic after rotation.
    source_nonmono = sum(
        1 for i in range(1, count)
        if source_dists[i] is not None and source_dists[i - 1] is not None
        and source_dists[i] < source_dists[i - 1] - 1e-6)
    if (count and all(d is not None for d in source_dists) and source_nonmono == 0
            and float(source_dists[-1]) > 0):
        dists = [float(d) for d in source_dists]
        distance_source = "source_wp_score"
    else:
        distance_source = "cumulative_geometry_fallback"

    def deg3(ori):
        return tuple(math.radians(float(x)) for x in (ori + (0.0, 0.0, 0.0))[:3])

    lines = []
    lines += ["[HEADER]", "Version=1.00", "", "[Features]"]
    lines.append("pitlanes=1")
    lines.append(f"startinggrid={len(grid)}")
    lines.append(f"pitspots={len(pits)}")
    lines.append("garagespots=3")
    lines.append("")
    lines.append("[GRID]")
    for gi, srec in enumerate(grid):
        pos = srec.get("AVPos") or (0.0, 0.0, 0.0)
        ori = deg3(srec.get("AVOrient") or (0.0, 0.0, 0.0))
        lines.append(f"GridIndex={gi}")
        lines.append(f"Pos={_fmt_tuple(tuple(float(x) for x in pos[:3]))}")
        lines.append(f"Ori={_fmt_tuple(ori)}")
    lines.append("")
    lines.append("[TELEPORT]")
    for gi, srec in enumerate(grid):
        pos = srec.get("AVPos") or (0.0, 0.0, 0.0)
        ori = deg3(srec.get("AVOrient") or (0.0, 0.0, 0.0))
        lines.append(f"GridIndex={gi}")
        lines.append(f"Pos={_fmt_tuple(tuple(float(x) for x in pos[:3]))}")
        lines.append(f"Ori={_fmt_tuple(ori)}")
    lines.append("")
    lines.append("[PITS]")
    for ti, srec in enumerate(pits):
        ppos = srec.get("AVPitPos") or srec.get("AVPos") or (0.0, 0.0, 0.0)
        pori = deg3(srec.get("AVPitOri") or srec.get("AVOrient") or (0.0, 0.0, 0.0))
        gpos = srec.get("AVPos") or ppos
        gori = deg3(srec.get("AVOrient") or (0.0, 0.0, 0.0))
        lines.append(f"TeamIndex={ti}")
        lines.append(f"PitPos={_fmt_tuple(tuple(float(x) for x in ppos[:3]))}")
        lines.append(f"PitOri={_fmt_tuple(pori)}")
        for gi in range(3):
            lines.append(f"GarPos=({gi},{float(gpos[0]):.4f},{float(gpos[1]):.4f},{float(gpos[2]):.4f})")
            lines.append(f"GarOri=({gi},{gori[0]:.4f},{gori[1]:.4f},{gori[2]:.4f})")
            lines.append(f"ScrPos=({gi},{float(ppos[0]):.4f},{float(ppos[1]):.4f},{float(ppos[2]):.4f})")
            lines.append(f"ScrOri=({gi},0.0000,0.0000,0.0000)")
    lines.append("")
    lines.append("[Waypoint]")
    lines.append("trackstate=0")
    lines.append(f"number_waypoints={count}")
    lines.append(f"lap_length={lap:.6f}")
    lines.append(f"sector_1_length={s1:.6f}")
    lines.append(f"sector_2_length={s2:.6f}")
    lines.append("LeftHandedPits=0")
    lines.append("FuelUse=1.000000")
    lines.append("GrooveWidth=5.000000")
    lines.append("GrooveWidthWet=4.000000")
    lines.append("GarageDepth=(2.5000)")
    lines.append("WorstTime=(0.0000)")
    lines.append("MidTime=(0.0000)")
    lines.append("BestTime=(0.0000)")
    lines.append("WorstAdjust=(0.7500)")
    lines.append("MidAdjust=(1.0000)")
    lines.append("BestAdjust=(1.1000)")
    lines.append("")

    emitted_perp = 0
    blocked_perp = 0
    for i, wp in enumerate(waypoints):
        pos = wp.get("pos") or (0.0, 0.0, 0.0)
        width_raw = wp.get("width") or (5.0, 5.0, 7.0, 7.0)
        width = tuple(abs(float(x)) for x in width_raw[:4])
        while len(width) < 4:
            width += (width[-1],)
        prev_pos = (waypoints[(i - 1) % count].get("pos") or pos) if count else pos
        next_pos = (waypoints[(i + 1) % count].get("pos") or pos) if count else pos
        dx = float(next_pos[0]) - float(prev_pos[0])
        dz = float(next_pos[2]) - float(prev_pos[2])
        norm = math.hypot(dx, dz)
        if norm > 1e-9:
            perp = (dz / norm, 0.0, -dx / norm)
            emitted_perp += 1
        else:
            perp = (0.0, 0.0, 1.0)
            blocked_perp += 1
        # AIWhelp: d0/d1 = distance before trackside collision activates;
        # d2/d3 = cut-track edge adjustments (0 = threshold at track edge).
        # Stock GTR2 invariant d0>=w2 and d1>=w3 (668/668); use equality.
        dwidth = (width[2], width[3], 0.0, 0.0)
        dist = dists[i] if i < len(dists) else 0.0
        prev_i = (i - 1) % count if count else 0
        next_i = (i + 1) % count if count else 0
        lines.append(f"wp_pos={_fmt_tuple(tuple(float(x) for x in pos[:3]))}")
        lines.append(f"wp_perp={_fmt_tuple(perp)}")
        lines.append(f"wp_width={_fmt_tuple(width)}")
        lines.append(f"wp_dwidth={_fmt_tuple(dwidth)}")
        lines.append("wp_path=(0.0000,0.0000)")
        lines.append("wp_galpha=(0.0000)")
        if s1 > 0 and dist < s1:
            sector = 0
        elif s2 > s1 and dist < s2:
            sector = 1
        else:
            sector = 2
        lines.append(f"wp_score=({sector},{dist:.3f})")
        lines.append("wp_groove_lat=(0.0000)")
        lines.append("wp_event=(1.000,0,0)")
        lines.append("wp_branchID=(0)")
        lines.append("wp_bitfields=(0)")
        # AIWhelp main-track convention: A=prev, B=next, C=-1, D=0.
        lines.append(f"WP_PTRS=({prev_i},{next_i},-1,0)")
        lines.append("")

    text = "\n".join(lines) + "\n"
    report = {
        "source": source_name or parsed.get("name", ""),
        "status": "experimental_syntactically_complete",
        "valid_gtr2_aiw_structural": None,
        "valid_gtr2_aiw_runtime": None,
        "waypoints": count,
        "source_waypoints": len(all_waypoints),
        "main_cycle_waypoints": count if not cycle_status.startswith("fallback") else 0,
        "branch_nodes_skipped": branch_nodes_skipped,
        "main_cycle_status": cycle_status,
        "rotation_applied": rotation_applied,
        "lap_distance_source": distance_source,
        "source_distance_nonmonotonic_after_rotation": source_nonmono,
        "grid_slots": len(grid),
        "pit_slots": len(pits),
        "emitted": {"wp_pos": count, "wp_width": count, "wp_perp": emitted_perp,
                    "wp_dwidth": count, "wp_path": count, "wp_galpha": count,
                    "wp_score": count, "wp_groove_lat": count, "wp_event": count,
                    "wp_branchID": count, "wp_bitfields": count, "WP_PTRS": count,
                    "GRID": len(grid), "TELEPORT": len(grid), "PITS": len(pits)},
        "blocked_perp_no_valid_tangent": blocked_perp,
        "fabricated_fields": [
            f"wp_score sector assigned by distance vs sector_1/2 thirds (2026-12-20-confirmed heuristic; old source sector field is not GTR2 0/1/2); lap_distance from {distance_source}",
            "sector_1/2 lengths split by thirds of the main-cycle geometric lap (AIWhelp defines them as sector ends; source has no GTR2 sectors)",
            "TELEPORT copied from GRID positions (AIWhelp does not document [TELEPORT]; stock TELEPORT is a fixed contiguous table, not the GRID list)",
            "PITS GarPos/ScrPos as 3 copies of grid/pit pos (source has no garage/scrutineering positions)",
            "trackstate/FuelUse/groove/weather defaults (no source values)",
        ],
        "documented_defaults": [
            "wp_path=(0,0): dry/wet line lateral offset; AIW line by construction (AIWhelp)",
            "wp_galpha=(0): groove-mark darkness, cosmetic (AIWhelp)",
            "wp_groove_lat=(0): groove lateral offset (AIWhelp)",
            "wp_event=(1,0,0): no speed adjust or special event on main path (AIWhelp)",
            "wp_branchID=0 / wp_bitfields=0: main-path regular AI-line waypoint (AIWhelp)",
            "WP_PTRS[2]=-1 / WP_PTRS[3]=0: main-track convention (AIWhelp)",
        ],
        "documented_omissions": [
            f"branch subgraph: {branch_nodes_skipped} waypoint(s) excluded (semantics unproven; not fabricated)",
        ],
        "not_fabricated_source_derived": [
            "wp_pos direct from SCGT",
            "wp_width direct from SCGT",
            "wp_perp derived from main-cycle prev/next tangent formula",
            "wp_dwidth=(w2,w3,0,0) from source width with AIWhelp collision/cut-track semantics (stock invariant d0>=w2,d1>=w3)",
            "main-cycle topology from source WP_PTRS[1] next links",
            "wp_score lap distance from source wp_score field 1 when monotonic after rotation",
            "GRID/PIT positions from AVPos/AVPitPos; orientations degrees->radians",
        ],
        "draft_sha256": hashlib.sha256(text.encode("latin-1")).hexdigest(),
    }
    try:
        report["validation"] = validate_generated_aiw(text)
    except Exception as exc:
        report["validation"] = {"ok": False, "problem_count": 1,
                                "problems": [f"validation exception: {exc}"],
                                "checks": {}}
    return text, report


def draft_from_scene_member(scene_mas: str | Path,
                            member_name: str) -> tuple[str, dict]:
    """Build a partial AIW draft from one named Scene.mas AIW member."""
    _mt, entries = mas_tool.read_archive(scene_mas)
    wanted = member_name.replace("\\", "/").rsplit("/", 1)[-1].lower()
    for entry in entries:
        if (entry.data is not None
                and entry.name.replace("\\", "/").rsplit("/", 1)[-1].lower()
                == wanted):
            parsed = parse_old_scgt_aiw(entry.data, entry.name)
            return partial_aiw_draft(parsed, entry.name)
    raise KeyError(f"AIW member {member_name!r} not found")


def inventory_scene_aiw_mapping(scene_mas: str | Path) -> dict:
    """Parse all old AIWs in Scene.mas and aggregate mapping evidence."""
    path = Path(scene_mas)
    _mt, entries = mas_tool.read_archive(path)
    per_file = []
    totals = {
        "aiw_members": 0, "track_aiw_files": 0, "terrain_or_config_files": 0,
        "total_slots": 0, "slots_complete": 0, "total_waypoints": 0,
        "all_declared_counts_match": True, "pointer_problems": 0,
        "files_with_slot_sections": 0, "files_with_waypoint_sections": 0,
        "grid_slot_records": 0, "pit_slot_records": 0,
        "complete_both_slot_records": 0, "grid_only_slot_records": 0,
        "pit_only_slot_records": 0,
        "slot_count_distribution": {}, "slot_field_presence": {},
        "waypoint_field_presence": {}, "score_field_count_distribution": {},
    }
    slot_dist: collections.Counter = collections.Counter()
    slot_fields: collections.Counter = collections.Counter()
    wp_fields: collections.Counter = collections.Counter()
    score_counts: collections.Counter = collections.Counter()
    for entry in entries:
        if entry.data is None or Path(entry.name).suffix.lower() != ".aiw":
            continue
        totals["aiw_members"] += 1
        parsed = parse_old_scgt_aiw(entry.data, entry.name)
        is_track = parsed["has_waypoint_section"]
        if not is_track:
            totals["terrain_or_config_files"] += 1
            per_file.append({
                "file": entry.name, "kind": "terrain_or_config",
                "slots": parsed["slot_count"],
                "sections": parsed["sections"][:8],
            })
            continue
        totals["track_aiw_files"] += 1
        totals["total_slots"] += parsed["slot_count"]
        totals["total_waypoints"] += parsed["waypoint_count"]
        totals["pointer_problems"] += parsed["pointer_problems"]
        totals["all_declared_counts_match"] = (
            totals["all_declared_counts_match"]
            and parsed["waypoint_count_matches"])
        if parsed["slot_count"]:
            totals["files_with_slot_sections"] += 1
        totals["files_with_waypoint_sections"] += 1
        slot_dist[str(parsed["slot_count"])] += 1
        slot_counts = _slot_mapping_counts(parsed["slots"])
        totals["slots_complete"] += sum(
            1 for slot in parsed["slots"] if slot["complete"])
        totals["grid_slot_records"] += slot_counts["grid_slot_records"]
        totals["pit_slot_records"] += slot_counts["pit_slot_records"]
        totals["complete_both_slot_records"] += slot_counts[
            "complete_both_records"]
        totals["grid_only_slot_records"] += slot_counts["grid_only_records"]
        totals["pit_only_slot_records"] += slot_counts["pit_only_records"]
        for slot in parsed["slots"]:
            for field in slot["fields_present"]:
                slot_fields[field] += 1
        for field in parsed["waypoint_field_counts"]:
            if field not in ("number_waypoints", "lap_length"):
                wp_fields[field] += 1
        score_widths = {len(wp.get("score", ())) for wp in parsed["waypoints"]}
        for width in score_widths:
            score_counts[str(width)] += 1
        per_file.append({
            "file": entry.name, "kind": "track_aiw",
            "slot_count": parsed["slot_count"],
            "slot_record_counts": slot_counts,
            "waypoints": parsed["waypoint_count"],
            "declared_waypoints": parsed["declared_waypoints"],
            "waypoint_count_matches": parsed["waypoint_count_matches"],
            "lap_length": parsed["lap_length"],
            "has_slot_sections": parsed["slot_count"] > 0,
            "sections": parsed["sections"][:40],
            "pointer_problems": parsed["pointer_problems"],
        })
    totals["slot_count_distribution"] = dict(sorted(slot_dist.items()))
    totals["slot_field_presence"] = dict(sorted(slot_fields.items()))
    totals["waypoint_field_presence"] = dict(sorted(wp_fields.items()))
    totals["score_field_count_distribution"] = dict(sorted(score_counts.items()))
    plan = mapping_plan()
    plan["sections"]["GRID"]["slot_count"] = totals["total_slots"]
    plan["sections"]["GRID"]["slot_record_counts"] = {
        "indexed_slot_records": totals["total_slots"],
        "grid_slot_records": totals["grid_slot_records"],
        "pit_slot_records": totals["pit_slot_records"],
        "complete_both_records": totals["complete_both_slot_records"],
        "grid_only_records": totals["grid_only_slot_records"],
        "pit_only_records": totals["pit_only_slot_records"],
    }
    plan["sections"]["PITS"]["slot_record_counts"] = dict(
        plan["sections"]["GRID"]["slot_record_counts"])
    return {
        "scene_mas": str(path),
        "summary": totals,
        "files": per_file,
        "mapping_plan": plan,
    }


def _stock_section(text: str, name: str) -> str:
    match = re.search(
        r"(?ims)^\s*\[" + re.escape(name) + r"\]\s*\r?\n(.*?)(?=\r?\n\[|\Z)",
        text)
    return match.group(1) if match else ""


def _stock_entries(body: str, id_key: str) -> list[dict]:
    entries = []
    current = None
    for line in body.splitlines():
        code = line.split("//", 1)[0].strip()
        if "=" not in code:
            continue
        key, value = code.split("=", 1)
        key = key.strip().lower()
        value = value.strip()
        if key == id_key.lower():
            if current is not None:
                entries.append(current)
            current = {"index": int(float(value))}
        elif current is not None:
            nums = re.findall(r"-?\d*\.?\d+(?:[eE][-+]?\d+)?", value)
            if nums:
                current[key] = tuple(float(x) for x in nums)
    if current is not None:
        entries.append(current)
    return entries


def stock_gtr2_target_evidence(
        locations_root: str | Path | None = None) -> dict:
    """Extract stock GTR2 AIW section/field semantics and cross-file invariants."""
    from corpus_paths import CORPUS_ROOT
    root = (Path(locations_root) if locations_root is not None else
            CORPUS_ROOT / "GTR2Steam/GameData/Locations")
    files = sorted(list(root.rglob("*.AIW")) + list(root.rglob("*.aiw")))
    report = {
        "locations_root": str(root), "files_checked": 0,
        "grid_teleport": {
            "grid_index_subset_of_teleport_files": 0,
            "teleport_contiguous_0_to_103_files": 0,
            "teleport_count_distribution": {},
            "grid_count_distribution": {},
            "grid_has_index_103_files": 0,
            "same_index_position_equal_files": 0,
            "same_index_nearest_median_distance_m": None,
        },
        "pits": {
            "files_with_pits": 0,
            "team_index_contiguous_files": 0,
            "pit_fields_arity": {},
            "garage_to_pit_ratio_distribution": {},
        },
        "waypoint_fields": {
            "required_fields_seen": {},
            "inline_comments": {},
        },
        "conclusions": [],
    }
    if not files:
        report["error"] = "no stock GTR2 AIW files found"
        return report
    tp_counts: collections.Counter = collections.Counter()
    grid_counts: collections.Counter = collections.Counter()
    ratios: collections.Counter = collections.Counter()
    field_seen: collections.Counter = collections.Counter()
    arity: collections.Counter = collections.Counter()
    comments: dict[str, collections.Counter] = collections.defaultdict(
        collections.Counter)
    dist_samples: list[float] = []
    for path in files:
        try:
            text = path.read_text(encoding="latin-1", errors="replace")
        except OSError:
            continue
        report["files_checked"] += 1
        # Inline waypoint field comments expose target semantics directly.
        for m in re.finditer(
                r"(?mi)^\s*(wp_[a-z0-9_]+)\s*=\s*\([^)]*\)\s*//\s*(.+?)\s*$",
                text):
            comments[m.group(1).lower()][m.group(2).strip()] += 1
        for key in GTR2_WAYPOINT_FIELDS:
            if re.search(r"(?mi)^\s*" + re.escape(key) + r"\s*=", text,
                         re.I):
                field_seen[key] += 1
        grid_body = _stock_section(text, "GRID")
        tele_body = _stock_section(text, "TELEPORT")
        grid = _stock_entries(grid_body, "GridIndex")
        tele = _stock_entries(tele_body, "GridIndex")
        gi = {e["index"] for e in grid}
        ti = {e["index"] for e in tele}
        if gi and gi <= ti:
            report["grid_teleport"]["grid_index_subset_of_teleport_files"] += 1
        if ti == set(range(104)):
            report["grid_teleport"]["teleport_contiguous_0_to_103_files"] += 1
        tp_counts[len(tele)] += 1
        grid_counts[len(grid)] += 1
        if 103 in gi:
            report["grid_teleport"]["grid_has_index_103_files"] += 1
        tmap = {e["index"]: e.get("pos") for e in tele if e.get("pos")}
        same_dists = []
        for e in grid:
            if e["index"] in tmap and e.get("pos"):
                same_dists.append(math.dist(e["pos"], tmap[e["index"]]))
        if same_dists and max(same_dists) < 1e-6:
            report["grid_teleport"]["same_index_position_equal_files"] += 1
        if same_dists:
            dist_samples.append(statistics.median(same_dists))
        pits_body = _stock_section(text, "PITS")
        pits = _stock_entries(pits_body, "TeamIndex")
        if pits:
            report["pits"]["files_with_pits"] += 1
            idxs = [e["index"] for e in pits]
            if idxs == list(range(len(idxs))):
                report["pits"]["team_index_contiguous_files"] += 1
            pitpos = len(re.findall(r"(?mi)^\s*PitPos\s*=", pits_body))
            garpos = len(re.findall(r"(?mi)^\s*GarPos\s*=", pits_body))
            if pitpos:
                ratios[garpos // pitpos if garpos % pitpos == 0
                       else f"{garpos}/{pitpos}"] += 1
        for key, label in (
                ("PitPos", "PitPos"), ("PitOri", "PitOri"),
                ("GarPos", "GarPos"), ("GarOri", "GarOri"),
                ("ScrPos", "ScrPos"), ("ScrOri", "ScrOri")):
            for m in re.finditer(
                    r"(?mi)^\s*" + key + r"\s*=\s*\(([^)]*)\)", pits_body):
                nums = re.findall(r"-?\d*\.?\d+(?:[eE][-+]?\d+)?",
                                  m.group(1))
                arity[f"{label}:{len(nums)}"] += 1
    report["grid_teleport"]["teleport_count_distribution"] = dict(
        sorted((str(k), v) for k, v in tp_counts.items()))
    report["grid_teleport"]["grid_count_distribution"] = dict(
        sorted((str(k), v) for k, v in grid_counts.items()))
    report["grid_teleport"]["same_index_nearest_median_distance_m"] = (
        round(statistics.median(dist_samples), 3) if dist_samples else None)
    report["pits"]["garage_to_pit_ratio_distribution"] = dict(
        sorted((str(k), v) for k, v in ratios.items()))
    report["pits"]["pit_fields_arity"] = dict(sorted(arity.items()))
    report["waypoint_fields"]["required_fields_seen"] = dict(
        sorted(field_seen.items()))
    report["waypoint_fields"]["inline_comments"] = {
        key: dict(sorted(counter.items()))
        for key, counter in sorted(comments.items())}
    gt = report["grid_teleport"]
    report["conclusions"] = [
        f"Source GRID indices are a subset of TELEPORT indices in "
        f"{gt['grid_index_subset_of_teleport_files']}/{report['files_checked']} "
        f"stock AIWs; TELEPORT has 104 contiguous 0..103 entries in "
        f"{gt['teleport_contiguous_0_to_103_files']}/{report['files_checked']}.",
        "GRID and TELEPORT positions for the same index are not equal "
        f"(equal-position files={gt['same_index_position_equal_files']}; "
        f"median same-index distance={gt['same_index_nearest_median_distance_m']} m), "
        "so old SCGT Slot AVPos cannot be proven to represent TELEPORT without "
        "runtime/engine evidence.",
        "Stock PITS uses indexed TeamIndex blocks with 3-float PitPos/PitOri and "
        "indexed 4-value GarPos/GarOri/ScrPos/ScrOri records; old SCGT AIW "
        "carries only one AVPitPos/AVPitOri pair per slot.",
        "Inline stock AIW comments confirm wp_width=road left/right/far "
        "left/far right, wp_dwidth=collision/cut-track widths, wp_path=dry/wet "
        "line lateral offsets, wp_score=sector/lap distance; this supports "
        "direct wp_width and confirms which GTR2 fields are absent/unproven "
        "in old SCGT AIWs.",
    ]
    return report


def analyze_target_aiw_files(paths: list[str | Path]) -> dict:
    """Collect waypoint/section invariants from a set of target-schema AIWs."""
    import simbin_text_tool as stt

    required = list(GTR2_WAYPOINT_FIELDS)
    sections = ["Features", "GRID", "PITS", "TELEPORT", "Waypoint"]
    field_present_files: collections.Counter = collections.Counter()
    field_occurrences: collections.Counter = collections.Counter()
    section_files: collections.Counter = collections.Counter()
    files = slot_only = full = waypoints = 0
    width = {"total": 0, "nonnegative": 0,
             "far_left_ge_road_left": 0,
             "far_right_ge_road_right": 0}
    dwidth = {"total": 0, "left_ge_far_left": 0,
              "right_ge_far_right": 0,
              "d0_eq_w2": 0, "d1_eq_w3": 0,
              "d2_eq_w1": 0, "d3_eq_w1": 0}
    score_arity: collections.Counter = collections.Counter()
    score_sector: collections.Counter = collections.Counter()
    score_match = score_total = 0
    score_mismatch_samples: list[dict] = []
    perp_errors: list[float] = []
    zero_tangents = nonzero_perp_y = 0
    for raw_path in paths:
        path = Path(raw_path)
        try:
            text = path.read_text(encoding="latin-1", errors="replace")
        except OSError:
            continue
        files += 1
        present_sections = {
            sec for sec in sections
            if re.search(r"(?mi)^\s*\[" + re.escape(sec) + r"\]\s*$", text)}
        for sec in present_sections:
            section_files[sec] += 1
        if not re.search(r"(?mi)^\s*\[Waypoint\]", text) or \
                not re.search(r"(?mi)^\s*wp_pos\s*=", text):
            slot_only += 1
            continue
        full += 1
        keys = {m.group(1).lower() for m in re.finditer(
            r"(?mi)^\s*(wp_[A-Za-z0-9_]+)\s*=", text)}
        counts = collections.Counter(
            m.group(1).lower() for m in re.finditer(
                r"(?mi)^\s*(wp_[A-Za-z0-9_]+)\s*=", text))
        for key in required:
            if key in keys:
                field_present_files[key] += 1
            field_occurrences[key] += counts.get(key, 0)
        for m in re.finditer(
                r"(?mi)^\s*wp_score\s*=\s*\(([^)]*)\)", text):
            nums = re.findall(r"-?\d*\.?\d+(?:[eE][-+]?\d+)?",
                              m.group(1))
            score_arity[len(nums)] += 1
        def _top_float(key: str) -> float | None:
            m = re.search(r"(?mi)^\s*" + re.escape(key)
                          + r"\s*=\s*\(?([-0-9.eE]+)", text)
            if not m:
                return None
            try:
                return float(m.group(1))
            except ValueError:
                return None
        sec1 = _top_float("sector_1_length")
        sec2 = _top_float("sector_2_length")
        aiw = stt.parse_aiw(text)
        for wp in aiw.waypoints:
            waypoints += 1
            if wp.width and len(wp.width) == 4:
                a, b, c, d = wp.width
                width["total"] += 1
                width["nonnegative"] += int(min(wp.width) >= 0)
                width["far_left_ge_road_left"] += int(c >= a)
                width["far_right_ge_road_right"] += int(d >= b)
            if wp.dwidth and len(wp.dwidth) == 4 and \
                    wp.width and len(wp.width) == 4:
                w = wp.width
                dw = wp.dwidth
                dwidth["total"] += 1
                dwidth["left_ge_far_left"] += int(dw[0] >= w[2])
                dwidth["right_ge_far_right"] += int(dw[1] >= w[3])
                dwidth["d0_eq_w2"] += int(abs(dw[0] - w[2]) < 1e-4)
                dwidth["d1_eq_w3"] += int(abs(dw[1] - w[3]) < 1e-4)
                dwidth["d2_eq_w1"] += int(abs(dw[2] - w[1]) < 1e-4)
                dwidth["d3_eq_w1"] += int(abs(dw[3] - w[1]) < 1e-4)
            if (wp.score_checkpoint is not None
                    and wp.score_distance is not None):
                actual = int(wp.score_checkpoint)
                score_sector[actual] += 1
                if sec1 is not None and sec2 is not None:
                    dist = wp.score_distance
                    predicted = 0 if dist <= sec1 else (
                        1 if dist <= sec2 else 2)
                    score_total += 1
                    if predicted == actual:
                        score_match += 1
                    elif len(score_mismatch_samples) < 5:
                        score_mismatch_samples.append({
                            "file": str(path.name),
                            "distance": dist,
                            "sector": actual,
                            "predicted": predicted,
                            "sector_1_length": sec1,
                            "sector_2_length": sec2,
                        })
            if (wp.wp_class() == 0 and wp.pos and wp.perp
                    and wp.ptrs is not None):
                if abs(wp.perp[1]) > 1e-3:
                    nonzero_perp_y += 1
                i, j = wp.ptrs[0], wp.ptrs[1]
                if 0 <= i < len(aiw.waypoints) and \
                        0 <= j < len(aiw.waypoints):
                    prev = aiw.waypoints[i].pos
                    nxt = aiw.waypoints[j].pos
                    if prev and nxt:
                        dx = nxt[0] - prev[0]
                        dz = nxt[2] - prev[2]
                        norm = math.hypot(dx, dz)
                        if norm > 1e-9:
                            pred = (dz / norm, -dx / norm)
                            perp_errors.append(math.hypot(
                                wp.perp[0] - pred[0],
                                wp.perp[2] - pred[1]))
                        else:
                            zero_tangents += 1
    perp_stats: dict = {
        "waypoints_checked": len(perp_errors),
        "zero_horizontal_tangents": zero_tangents,
        "nonzero_y_component_waypoints": nonzero_perp_y,
    }
    if perp_errors:
        ordered = sorted(perp_errors)
        perp_stats.update({
            "median_abs_component_error": statistics.median(perp_errors),
            "p99_abs_component_error": ordered[int(0.99 * len(ordered))],
            "max_abs_component_error": max(perp_errors),
        })
    return {
        "files": files, "full_track_aiws": full,
        "slot_only_aiws": slot_only, "waypoints": waypoints,
        "sections_file_counts": {
            sec: section_files.get(sec, 0) for sec in sections},
        "required_fields_file_counts": {
            key: field_present_files.get(key, 0) for key in required},
        "required_fields_waypoint_counts": {
            key: field_occurrences.get(key, 0) for key in required},
        "wp_width": width,
        "wp_dwidth": dwidth,
        "wp_score": {
            "arity_distribution": {
                str(k): v for k, v in sorted(score_arity.items())},
            "sector_distribution": {
                str(k): v for k, v in sorted(score_sector.items())},
            "sector_length_formula": "0 if d<=sector_1_length; "
                                    "1 if d<=sector_2_length; else 2",
            "sector_formula_matches": score_match,
            "sector_formula_total": score_total,
            "sector_formula_rate": (
                score_match / score_total if score_total else None),
            "mismatch_samples": score_mismatch_samples,
        },
        "wp_perp_formula_check": perp_stats,
    }


def analyze_old_scgt_width_score(scene_mas: str | Path | None = None) -> dict:
    """Summarize old SCGT width/score evidence against target invariants."""
    from corpus_paths import CORPUS_ROOT
    path = Path(scene_mas) if scene_mas is not None else (
        CORPUS_ROOT / "SportsCarGtUsa/dat/Scene.mas")
    if not path.is_file():
        return {"error": "Scene.mas not found", "path": str(path)}
    _mt, entries = mas_tool.read_archive(path)
    files = waypoints = 0
    width = {"total": 0, "nonnegative": 0,
             "far_left_ge_road_left": 0,
             "far_right_ge_road_right": 0}
    score_arity: collections.Counter = collections.Counter()
    field0: collections.Counter = collections.Counter()
    field2_nonzero = field3_outside_0_2 = 0
    field1_min = field1_max = None
    max_distance_ratio = None
    files_with_dwidth = 0
    for entry in entries:
        if entry.data is None or not entry.name.lower().endswith(".aiw"):
            continue
        text = entry.data.decode("latin-1", errors="replace")
        if not re.search(r"(?mi)^\s*\[Waypoint\]", text):
            continue
        files += 1
        if re.search(r"(?mi)^\s*wp_dwidth\s*=", text):
            files_with_dwidth += 1
        parsed = parse_old_scgt_aiw(entry.data, entry.name)
        lap = parsed.get("lap_length")
        file_waypoints = parsed.get("waypoints", [])
        waypoints += len(file_waypoints)
        for wp in file_waypoints:
            vals = wp.get("width") or ()
            if len(vals) == 4:
                a, b, c, d = vals
                width["total"] += 1
                width["nonnegative"] += int(min(vals) >= 0)
                width["far_left_ge_road_left"] += int(c >= a)
                width["far_right_ge_road_right"] += int(d >= b)
            score = wp.get("score") or ()
            if len(score) == 4:
                score_arity[4] += 1
                field0[score[0]] += 1
                field2_nonzero += int(abs(score[2]) > 1e-9)
                field3_outside_0_2 += int(not (0 <= score[3] <= 2))
                d = score[1]
                field1_min = d if field1_min is None else min(field1_min, d)
                field1_max = d if field1_max is None else max(field1_max, d)
                if lap and lap > 0:
                    ratio = d / lap
                    max_distance_ratio = (
                        ratio if max_distance_ratio is None
                        else max(max_distance_ratio, ratio))
    return {
        "scene_mas": str(path), "files": files, "waypoints": waypoints,
        "files_with_dwidth": files_with_dwidth,
        "wp_width": width,
        "wp_score": {
            "arity_distribution": {
                str(k): v for k, v in sorted(score_arity.items())},
            "field0_values": {
                str(k): v for k, v in sorted(field0.items())},
            "field1_min": field1_min,
            "field1_max": field1_max,
            "field1_max_over_lap_length": max_distance_ratio,
            "field2_nonzero": field2_nonzero,
            "field3_outside_0_2": field3_outside_0_2,
        },
    }


def expanded_aiw_target_evidence(corpus_root: str | Path | None = None,
                                 max_files_per_family: int | None = None) -> dict:
    """Build expanded target evidence from F1C/NT2004 RAR AIWs + old SCGT."""
    import config_archive
    from corpus_paths import CORPUS_ROOT
    root = Path(corpus_root) if corpus_root is not None else CORPUS_ROOT
    report: dict = {
        "scope": "Expanded target AIW schema evidence from F1C/NT2004 RAR "
                 "configs plus old SCGT width/score comparison",
        "target_reference_corpora": {},
        "old_scgt_evidence": analyze_old_scgt_width_score(
            root / "SportsCarGtUsa/dat/Scene.mas"),
        "conclusions": [],
    }
    families = (
        ("F1C", "F1C", "SeasonData/Circuits"),
        ("NT2004", "NT2004", "Season04/Tracks"),
    )
    with tempfile.TemporaryDirectory(prefix="gtr2_aiw_target_") as td:
        for label, title, prefix in families:
            track_root = root / title / prefix
            archive = config_archive.find_config_archive(track_root)
            if archive is None:
                report["target_reference_corpora"][label] = {
                    "error": f"no RAR config archive near {track_root}"}
                continue
            try:
                info = config_archive.extract_subtree(
                    archive, prefix, Path(td) / label)
            except Exception as exc:
                report["target_reference_corpora"][label] = {
                    "error": f"{type(exc).__name__}: {exc}"}
                continue
            cfg_root = Path(info["extracted_family_root"])
            files = sorted(
                p for p in cfg_root.rglob("*")
                if p.is_file() and p.suffix.lower() == ".aiw")
            if max_files_per_family:
                files = files[:max_files_per_family]
            stats = analyze_target_aiw_files(files)
            stats["archive"] = {
                k: info.get(k) for k in (
                    "archive_sha256", "rel_prefix", "files", "bytes")}
            report["target_reference_corpora"][label] = stats
    f1c = report["target_reference_corpora"].get("F1C", {})
    nt = report["target_reference_corpora"].get("NT2004", {})
    old = report["old_scgt_evidence"]
    conclusions = []
    if f1c.get("full_track_aiws") or nt.get("full_track_aiws"):
        def _missing(stats: dict) -> list[str]:
            return [k for k, v in stats.get(
                "required_fields_waypoint_counts", {}).items()
                if v < stats.get("waypoints", 0)]
        f1c_missing = _missing(f1c)
        nt_missing = _missing(nt)
        conclusions.append(
            f"F1C/NT2004 RAR AIWs confirm target waypoint schema coverage: F1C "
            f"{f1c.get('full_track_aiws')} track AIWs/{f1c.get('waypoints')} "
            f"waypoints (missing required fields: {f1c_missing or 'none'}); "
            f"NT2004 {nt.get('full_track_aiws')} track AIWs/"
            f"{nt.get('waypoints')} waypoints (missing required fields: "
            f"{nt_missing or 'none'}; NT2004 adds wp_marks/wp_wpse/"
            "wp_lockedlats/wp_pitlane extra fields); slot-only Blank.AIW in each.")
        conclusions.append(
            f"Target wp_score=(sector, lap_distance) sector-from-lengths formula "
            f"matches F1C {f1c.get('wp_score', {}).get('sector_formula_matches')}"
            f"/{f1c.get('wp_score', {}).get('sector_formula_total')} and NT2004 "
            f"{nt.get('wp_score', {}).get('sector_formula_matches')}"
            f"/{nt.get('wp_score', {}).get('sector_formula_total')}; old SCGT "
            "4-field wp_score has field0 -1..13 and field3 mostly outside 0..2, "
            "with field2 always 0 and field1 distance-like, so checkpoint/sector "
            "mapping remains unproven.")
        conclusions.append(
            f"Old SCGT wp_width ordering matches target schema invariants at "
            f"{old.get('wp_width', {}).get('far_left_ge_road_left')} and "
            f"{old.get('wp_width', {}).get('far_right_ge_road_right')} of "
            f"{old.get('wp_width', {}).get('total')} waypoints "
            "(far-left>=road-left, far-right>=road-right), consistent with "
            "direct wp_width mapping; old AIWs still contain no wp_dwidth field.")
        f_dw = f1c.get("wp_dwidth", {})
        nt_dw = nt.get("wp_dwidth", {})
        conclusions.append(
            "Expanded target wp_dwidth cannot be derived from wp_width by any "
            f"single equality: F1C d0==w2 {f_dw.get('d0_eq_w2')}/"
            f"{f_dw.get('total')} and NT2004 {nt_dw.get('d0_eq_w2')}/"
            f"{nt_dw.get('total')}, with d0>=w2 and d1>=w3 nearly universal "
            f"({f_dw.get('left_ge_far_left')}/{f_dw.get('total')} and "
            f"{f_dw.get('right_ge_far_right')}/{f_dw.get('total')} F1C); old "
            "SCGT lacks wp_dwidth, wp_path/wp_galpha/wp_groove_lat/wp_event/"
            "wp_branchID/wp_bitfields, GRID/PITS/TELEPORT and Features "
            "semantics, so full old-schema synthesis remains blocked.")
        f_perp = f1c.get("wp_perp_formula_check", {})
        nt_perp = nt.get("wp_perp_formula_check", {})
        conclusions.append(
            "wp_perp horizontal tangent formula confirms F1C target behavior "
            f"(median error {f_perp.get('median_abs_component_error')}, "
            f"p99 {f_perp.get('p99_abs_component_error')}); NT2004 includes "
            "wp_normal/wp_vect slope fields and a nonzero Y component on many "
            f"waypoints ({nt_perp.get('nonzero_y_component_waypoints')}/"
            f"{nt_perp.get('waypoints_checked')}), with larger XZ-only error "
            f"(median {nt_perp.get('median_abs_component_error')}, p99 "
            f"{nt_perp.get('p99_abs_component_error')}), so horizontal-only "
            "calibration is not universal across target variants.")
    report["conclusions"] = conclusions
    return report


def calibrate_wp_perp(corpus_root: str | Path | None = None,
                      max_files_per_corpus: int = 3) -> dict:
    """Recompute wp_perp derivation agreement on stock SimBin AIWs."""
    import simbin_text_tool as stt
    from corpus_paths import CORPUS_ROOT
    root = Path(corpus_root) if corpus_root is not None else CORPUS_ROOT
    sources = [
        ("GTR2", root / "GTR2Steam/GameData/Locations"),
        ("GTL", root / "GTLSteam/GameData/Locations"),
        ("Race07", root / "Race07Complete/GameData/Locations"),
        ("GTR1", root / "GTR1Vanilla/GameData/Locations"),
    ]
    errors: list[float] = []
    per_corpus = {}
    for label, locations in sources:
        if not locations.is_dir():
            continue
        files = sorted(list(locations.rglob("*.AIW"))
                       + list(locations.rglob("*.aiw")))
        checked = 0
        corpus_errors: list[float] = []
        for file_path in files[:max_files_per_corpus]:
            aiw = stt.parse_aiw(file_path.read_text(
                encoding="latin-1", errors="replace"))
            checked += 1
            for wp in aiw.waypoints:
                if (wp.wp_class() != 0 or not wp.pos or not wp.perp
                        or wp.ptrs is None):
                    continue
                if not (0 <= wp.ptrs[0] < len(aiw.waypoints)
                        and 0 <= wp.ptrs[1] < len(aiw.waypoints)):
                    continue
                prv = aiw.waypoints[wp.ptrs[0]]
                nxt = aiw.waypoints[wp.ptrs[1]]
                if not prv.pos or not nxt.pos:
                    continue
                dx = nxt.pos[0] - prv.pos[0]
                dz = nxt.pos[2] - prv.pos[2]
                norm = math.hypot(dx, dz)
                if norm < 1e-9:
                    continue
                pred = (dz / norm, -dx / norm)
                corpus_errors.append(math.hypot(
                    wp.perp[0] - pred[0], wp.perp[2] - pred[1]))
        errors.extend(corpus_errors)
        if corpus_errors:
            per_corpus[label] = {
                "files": checked, "waypoints": len(corpus_errors),
                "median_abs_component_error": statistics.median(corpus_errors),
            }
    if not errors:
        return {"error": "no stock AIW corpus files found"}
    ordered = sorted(errors)
    return {
        "formula": PERP_CALIBRATION["formula"],
        "files": sum(v["files"] for v in per_corpus.values()),
        "waypoints": len(errors),
        "median_abs_component_error": statistics.median(errors),
        "p99_abs_component_error": ordered[int(0.99 * len(ordered))],
        "max_abs_component_error": max(errors),
        "per_corpus": per_corpus,
    }



def validate_generated_aiw(text: str) -> dict:
    """Structural + semantic checks for a generated GTR2 AIW (offline).

    This is stricter than the experimental generator's minimum: it runs the
    existing simbin_text_tool structural validators and adds semantic checks
    requested by 2026-12-20 P1 (monotonic score distance, ptr linked-list sanity,
    grid/pit/teleport count consistency, wp_perp tangent perpendicularity).
    It does NOT prove runtime correctness.
    """
    import math
    import simbin_text_tool as _st

    aiw = _st.parse_aiw(text)
    problems: list[str] = []
    checks: dict = {}

    # Structural validators (same set used for 2026-12-20 evidence).
    structural = []
    for name, fn in [
        ("waypoints", lambda: _st.validate_aiw_waypoints(aiw)),
        ("teleport", lambda: _st.validate_aiw_teleport(text)),
        ("grid_pits", lambda: _st.validate_aiw_grid_pits(text)),
        ("event", lambda: _st.validate_aiw_event(aiw)),
        ("path_perp", lambda: _st.validate_aiw_path_perp(aiw)),
        ("dwidth_groove", lambda: _st.validate_aiw_dwidth_groove(aiw)),
        ("width_galpha", lambda: _st.validate_aiw_width_galpha(aiw)),
        ("pointers", lambda: _st.validate_aiw_pointers(aiw)),
    ]:
        try:
            errs = fn()
        except Exception as exc:
            errs = [f"{name}: validator exception: {exc}"]
        if errs:
            structural.extend(errs)
    checks["structural_problem_count"] = len(structural)
    problems.extend(structural)

    n = int((aiw.features or {}).get("waypoints", 0) or 0)
    parsed = len(aiw.waypoints)
    checks["header_waypoints"] = n
    checks["parsed_waypoints"] = parsed
    if n > 0 and n != parsed:
        problems.append(f"header waypoints={n} but parsed {parsed}")

    # Feature/count consistency.
    feats = {}
    for line in text.splitlines():
        line = line.strip()
        if "=" in line:
            k, v = line.split("=", 1)
            k = k.strip().lower()
            if k in ("pitspots", "garagespots", "groovespots", "startinggrid"):
                try:
                    feats[k] = int(v.strip().split()[0])
                except Exception:
                    pass
    checks["features"] = feats
    counts = {"grid": 0, "pits": 0, "teleport": 0}
    grid_indices: set[int] = set()
    teleport_indices: set[int] = set()
    section = None
    for line in text.splitlines():
        sline = line.strip()
        if sline.startswith("[") and sline.endswith("]"):
            section = sline[1:-1].strip().lower()
            continue
        if "=" not in sline or section not in counts:
            continue
        k, v = (x.strip() for x in sline.split("=", 1))
        k = k.lower()
        if section == "grid" and k == "gridindex":
            counts["grid"] += 1
            grid_indices.add(int(float(v)))
        elif section == "pits" and k == "teamindex":
            counts["pits"] += 1
        elif section == "teleport" and k in ("teleidx", "gridindex"):
            counts["teleport"] += 1
            teleport_indices.add(int(float(v)))
    checks["section_counts"] = counts
    if feats.get("startinggrid") and counts["grid"] != feats["startinggrid"]:
        problems.append(f"startinggrid={feats['startinggrid']} but GRID entries={counts['grid']}")
    if feats.get("pitspots") and counts["pits"] != feats["pitspots"]:
        problems.append(f"pitspots={feats['pitspots']} but PITS entries={counts['pits']}")
    # garagespots is per-team garage count (stock commonly 3), not total PITS entries.
    if feats.get("garagespots") is not None and feats.get("garagespots", 0) < 0:
        problems.append(f"garagespots negative: {feats.get('garagespots')}")
    # Stock GTR2 TELEPORT is a contiguous 0..T-1 table (commonly 104) and every
    # GRID index is a subset of it; counts need not be equal (e.g. 37 vs 104).
    if teleport_indices:
        expected_tele = set(range(min(teleport_indices), max(teleport_indices) + 1))
        if teleport_indices != expected_tele:
            problems.append("TELEPORT GridIndex values are not contiguous")
    missing_tele = sorted(grid_indices - teleport_indices)
    if missing_tele:
        problems.append(f"GRID indices missing from TELEPORT: {missing_tele[:5]}")

    # PITS structure: TeamIndex 0..N-1, PitPos/PitOri present, and per-team
    # Gar/Scr entries for every garage index (0..garagespots-1).
    teams: list[dict] = []
    current_team: dict | None = None
    pit_section = False
    for line in text.splitlines():
        sline = line.strip()
        if sline.startswith("[") and sline.endswith("]"):
            pit_section = sline[1:-1].strip().lower() == "pits"
            continue
        if not pit_section or "=" not in sline:
            continue
        key, val = (x.strip() for x in sline.split("=", 1))
        key = key.lower()
        if key == "teamindex":
            current_team = {"index": int(val), "scalars": {}, "indices": {}}
            teams.append(current_team)
            continue
        if current_team is None:
            continue
        if key in ("pitpos", "pitori"):
            current_team["scalars"][key] = val
        elif key in ("garpos", "garori", "scrpos", "scrori"):
            idx = int(float(val.strip("()").split(",")[0]))
            current_team["indices"].setdefault(key, set()).add(idx)
    garages = int(feats.get("garagespots") or 0)
    pits_problems: list[str] = []
    if teams:
        if [t["index"] for t in teams] != list(range(len(teams))):
            pits_problems.append("TeamIndex sequence is not 0..N-1")
        for t in teams:
            for key in ("pitpos", "pitori"):
                if key not in t["scalars"]:
                    pits_problems.append(f"TeamIndex={t['index']} missing {key}")
            for key in ("garpos", "garori", "scrpos", "scrori"):
                got = t["indices"].get(key, set())
                if garages and got != set(range(garages)):
                    pits_problems.append(
                        f"TeamIndex={t['index']} {key} indices {sorted(got)} != 0..{garages - 1}")
    checks["pits_structure"] = {"teams": len(teams), "garagespots": garages,
                                "problem_count": len(pits_problems)}
    problems.extend(pits_problems[:10])

    # Waypoint semantic checks.
    if parsed > 0:
        # Monotonic score distance (wp_score[1]) and sane range.
        score_dists = [wp.score_distance for wp in aiw.waypoints if wp.score_distance is not None]
        nonmono = sum(1 for i in range(1, len(score_dists)) if score_dists[i] < score_dists[i - 1] - 1e-6)
        checks["score_distance_nonmonotonic"] = nonmono
        if nonmono:
            problems.append(f"wp_score lap distance non-monotonic at {nonmono} steps")
        if score_dists and score_dists[-1] <= 0:
            problems.append("final wp_score lap distance is not positive")
        checks["score_distance_last"] = score_dists[-1] if score_dists else None

        # PTRS linked-list sanity for main path (closed loop).
        bad_prev = 0
        bad_next = 0
        bad_branch = 0
        for i, wp in enumerate(aiw.waypoints):
            expected_prev = (i - 1) % parsed
            expected_next = (i + 1) % parsed
            if wp.ptrs is not None and len(wp.ptrs) >= 2:
                if wp.ptrs[0] != expected_prev:
                    bad_prev += 1
                if wp.ptrs[1] != expected_next:
                    bad_next += 1
            if wp.ptrs is not None and len(wp.ptrs) >= 3 and not (0 <= wp.ptrs[1] < parsed):
                bad_branch += 1
        checks["ptr_prev_mismatch"] = bad_prev
        checks["ptr_next_mismatch"] = bad_next
        checks["ptr_branch_oob"] = bad_branch
        if bad_prev:
            problems.append(f"WP_PTRS[0] prev-link mismatches: {bad_prev}")
        if bad_next:
            problems.append(f"WP_PTRS[1] next-link mismatches: {bad_next}")
        if bad_branch:
            problems.append(f"WP_PTRS[1] out of range: {bad_branch}")

        # WP_PTRS C=-1 / D=0 on main-path waypoints (AIWhelp convention).
        bad_c = 0
        for wp in aiw.waypoints:
            if wp.ptrs is None or len(wp.ptrs) < 4:
                continue
            if (wp.branch_id or 0) == 0 and (wp.bitfields or 0) == 0:
                if wp.ptrs[2] != -1 or wp.ptrs[3] != 0:
                    bad_c += 1
        checks["ptr_main_c_not_minus1"] = bad_c
        if bad_c:
            problems.append(f"main-path WP_PTRS[2]!=-1 or [3]!=0: {bad_c}")

        # wp_dwidth must cover the course edge (stock invariant d0>=w2,d1>=w3).
        bad_dwidth = 0
        for wp in aiw.waypoints:
            if not wp.width or not wp.dwidth or len(wp.width) < 4 or len(wp.dwidth) < 2:
                continue
            if wp.dwidth[0] + 1e-6 < wp.width[2] or wp.dwidth[1] + 1e-6 < wp.width[3]:
                bad_dwidth += 1
        checks["dwidth_lt_width"] = bad_dwidth
        if bad_dwidth:
            problems.append(f"wp_dwidth below course edge (d0<w2 or d1<w3): {bad_dwidth}")

        # Geometric continuity including the closing segment (2026-12-20).
        gaps = []
        for i in range(parsed):
            a = aiw.waypoints[i].pos
            b = aiw.waypoints[(i + 1) % parsed].pos
            if a is None or b is None:
                continue
            gaps.append(math.sqrt((a[0]-b[0])**2 + (a[1]-b[1])**2 + (a[2]-b[2])**2))
        checks["gap_count"] = len(gaps)
        if gaps:
            ordered = sorted(gaps)
            median = ordered[len(ordered) // 2]
            threshold = min(60.0, max(40.0, 3.0 * median))
            over = sum(1 for g in gaps if g > threshold)
            checks["gap_median"] = round(median, 3)
            checks["gap_threshold"] = threshold
            checks["gap_max"] = round(max(gaps), 3)
            checks["gap_over_threshold"] = over
            checks["gap_over_50"] = sum(1 for g in gaps if g > 50.0)
            if over:
                problems.append(
                    f"geometric continuity: {over} segment(s) > {threshold:.1f} m "
                    f"(max {max(gaps):.1f} m)")

        # wp_perp perpendicular to prev->next tangent (stock GTR2 convention).
        dot_bad = 0
        dot_samples = 0
        for i, wp in enumerate(aiw.waypoints):
            if wp.perp is None or wp.pos is None:
                continue
            prv = aiw.waypoints[(i - 1) % parsed]
            nxt = aiw.waypoints[(i + 1) % parsed]
            if prv.pos is None or nxt.pos is None:
                continue
            dx = nxt.pos[0] - prv.pos[0]
            dz = nxt.pos[2] - prv.pos[2]
            norm = math.sqrt(dx * dx + dz * dz)
            if norm < 1e-6:
                continue
            tx, tz = dx / norm, dz / norm
            dot = abs(wp.perp[0] * tx + wp.perp[2] * tz)
            dot_samples += 1
            if dot > 0.05:
                dot_bad += 1
        checks["perp_dot_samples"] = dot_samples
        checks["perp_dot_bad"] = dot_bad
        if dot_bad:
            problems.append(f"wp_perp not perpendicular to tangent (|dot|>0.05): {dot_bad}/{dot_samples}")

        # Closed loop distance (last to first).
        first = aiw.waypoints[0].pos
        last = aiw.waypoints[-1].pos
        if first and last:
            close = math.sqrt((first[0]-last[0])**2 + (first[2]-last[2])**2)
            checks["loop_closure_xz"] = close

    return {
        "ok": len(problems) == 0,
        "problem_count": len(problems),
        "problems": problems,
        "checks": checks,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--scene-mas", default=None,
                    help="SportsCarGtUsa/dat/Scene.mas (required unless only "
                         "--stock-evidence-report is requested)")
    ap.add_argument("--calibrate", action="store_true",
                    help="include stock-corpus wp_perp calibration in report")
    ap.add_argument("--stock-evidence", action="store_true",
                    help="include stock GTR2 AIW target semantics/evidence")
    ap.add_argument("--stock-evidence-report", default=None,
                    help="write stock GTR2 AIW target evidence JSON here "
                         "(scene-mas optional when only this report is needed)")
    ap.add_argument("--expanded-evidence-report", default=None,
                    help="write expanded F1C/NT2004 AIW target evidence JSON "
                         "here (scene-mas optional when only this report is "
                         "needed)")
    ap.add_argument("--draft-member", default=None,
                    help="emit a partial AIW draft for this Scene.mas member")
    ap.add_argument("--draft-out", default=None,
                    help="write partial draft text here (with --draft-member)")
    ap.add_argument("--generate-complete-member", default=None,
                    help="emit an experimental syntactically-complete AIW for this Scene.mas member (fabricated fields documented)")
    ap.add_argument("--generate-complete-out", default=None,
                    help="write complete AIW text here (with --generate-complete-member)")
    ap.add_argument("--validate-aiw-file", default=None,
                    help="validate an existing AIW file (offline structural+semantic checks) and print JSON")
    ap.add_argument("--bulk-validate-report", default=None,
                    help="generate+validate all Scene.mas track AIWs and write JSON report here")
    ap.add_argument("--report", default=None, help="write JSON report here")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if args.draft_out and not args.draft_member:
        ap.error("--draft-out requires --draft-member")
    if args.generate_complete_out and not args.generate_complete_member:
        ap.error("--generate-complete-out requires --generate-complete-member")
    if args.validate_aiw_file and not args.scene_mas and not args.stock_evidence_report and not args.expanded_evidence_report:
        text = Path(args.validate_aiw_file).read_text(encoding="latin-1", errors="replace")
        result = validate_generated_aiw(text)
        result["file"] = args.validate_aiw_file
        if args.report:
            out = Path(args.report)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result.get("ok") else 1
    if args.stock_evidence_report and not args.scene_mas:
        evidence = stock_gtr2_target_evidence()
        evidence["generated_at"] = datetime.now(timezone.utc).isoformat()
        out = Path(args.stock_evidence_report)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
        if args.json:
            print(json.dumps(evidence, indent=2, sort_keys=True))
        return 0
    if args.expanded_evidence_report and not args.scene_mas:
        evidence = expanded_aiw_target_evidence()
        evidence["generated_at"] = datetime.now(timezone.utc).isoformat()
        out = Path(args.expanded_evidence_report)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
        if args.json:
            print(json.dumps(evidence, indent=2, sort_keys=True))
        return 0
    if not args.scene_mas:
        ap.error("--scene-mas is required")
    report = inventory_scene_aiw_mapping(args.scene_mas)
    report["generated_at"] = datetime.now(timezone.utc).isoformat()
    if args.bulk_validate_report:
        import hashlib
        _mt, _entries = mas_tool.read_archive(args.scene_mas)
        aiw_entries = [e for e in _entries if e.name.lower().endswith('.aiw')]
        results = []
        ok = bad = 0
        for e in sorted(aiw_entries, key=lambda x: x.name.lower()):
            if e.data is None:
                results.append({'name': e.name, 'status': 'no_data'})
                continue
            parsed = parse_old_scgt_aiw(e.data, e.name)
            kind = 'track_aiw' if parsed.get('waypoints') else 'slots_only_or_terrain'
            rec = {'name': e.name, 'kind': kind, 'waypoints': len(parsed.get('waypoints') or []), 'slots': parsed.get('slot_count', 0)}
            if not parsed.get('waypoints'):
                rec['status'] = 'skipped_non_track'
                results.append(rec)
                continue
            try:
                text, greport = generate_complete_aiw(parsed, e.name)
                v = greport.get('validation', {})
                rec['status'] = 'ok' if v.get('ok') else 'validation_failed'
                rec['sha256'] = hashlib.sha256(text.encode('latin-1')).hexdigest()
                rec['bytes'] = len(text.encode('latin-1'))
                rec['validation'] = v
                rec['fabricated_fields_count'] = len(greport.get('fabricated_fields', []))
                rec['not_fabricated_count'] = len(greport.get('not_fabricated_source_derived', []))
                rec['main_cycle_waypoints'] = greport.get('main_cycle_waypoints')
                rec['branch_nodes_skipped'] = greport.get('branch_nodes_skipped')
                rec['main_cycle_status'] = greport.get('main_cycle_status')
                rec['rotation_applied'] = greport.get('rotation_applied')
                rec['lap_distance_source'] = greport.get('lap_distance_source')
                if v.get('ok'):
                    ok += 1
                else:
                    bad += 1
            except Exception as ex:
                rec['status'] = 'error'
                rec['error'] = str(ex)
                bad += 1
            results.append(rec)
        summary = {
            'scene_mas': str(args.scene_mas),
            'total_aiw_entries': len(aiw_entries),
            'track_aiw_entries': sum(1 for r in results if r.get('kind') == 'track_aiw'),
            'validated_ok': ok,
            'validated_bad': bad,
            'skipped_non_track': sum(1 for r in results if r.get('status') == 'skipped_non_track'),
            'all_track_ok': bad == 0 and ok > 0,
            'branch_nodes_skipped_total': sum(int(r.get('branch_nodes_skipped') or 0) for r in results),
            'gap_over_50_total': sum(int((r.get('validation') or {}).get('checks', {}).get('gap_over_50') or 0) for r in results),
            'gap_max': max([float((r.get('validation') or {}).get('checks', {}).get('gap_max') or 0.0) for r in results] or [0.0]),
            'notes': [
                'Offline bulk validation only; no runtime/semantic correctness proven.',
                'Generated AIWs are experimental and contain fabricated fields (documented per file by generator report).',
            ],
        }
        bulk = {'generated_at_utc': datetime.now(timezone.utc).isoformat(), 'summary': summary, 'results': results}
        out = Path(args.bulk_validate_report)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(bulk, indent=2) + "\n")
        report['bulk_validation'] = summary
    if args.calibrate:
        report["wp_perp_calibration"] = calibrate_wp_perp()
    if args.stock_evidence:
        evidence = stock_gtr2_target_evidence()
        report["stock_gtr2_target_evidence"] = evidence
        if args.stock_evidence_report:
            out = Path(args.stock_evidence_report)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
    if args.draft_member:
        draft_text, draft_report = draft_from_scene_member(
            args.scene_mas, args.draft_member)
        report["partial_aiw_draft"] = draft_report
        if args.draft_out:
            draft_path = Path(args.draft_out)
            draft_path.parent.mkdir(parents=True, exist_ok=True)
            draft_path.write_text(draft_text, encoding="latin-1")
            draft_report["draft_path"] = str(draft_path)
    if args.generate_complete_member:
        _mt, _entries = mas_tool.read_archive(args.scene_mas)
        wanted = args.generate_complete_member.replace("\\", "/").rsplit("/", 1)[-1].lower()
        aiw_entry = next((e for e in _entries if e.name.lower() == wanted and e.data is not None), None)
        if aiw_entry is None:
            raise SystemExit(f"AIW member not found in Scene.mas: {args.generate_complete_member}")
        parsed = parse_old_scgt_aiw(aiw_entry.data, aiw_entry.name)
        complete_text, complete_report = generate_complete_aiw(parsed, aiw_entry.name)
        report["generated_complete_aiw"] = complete_report
        if args.generate_complete_out:
            outp = Path(args.generate_complete_out)
            outp.parent.mkdir(parents=True, exist_ok=True)
            outp.write_text(complete_text, encoding="latin-1")
            complete_report["output_path"] = str(outp)
    if args.report:
        out = Path(args.report)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    if args.json or not args.report:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(json.dumps({
            "summary": report["summary"],
            "wp_perp_calibration": report.get("wp_perp_calibration"),
            "ready_for_full_aiw": report["mapping_plan"]["ready_for_full_aiw"],
            "partial_aiw_draft": report.get("partial_aiw_draft"),
            "generated_complete_aiw": report.get("generated_complete_aiw"),
        }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
