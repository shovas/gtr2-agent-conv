#!/usr/bin/env python3
"""HAT terrain-triangle safety metrics and validation (N13).

External notes (`../isimotor/ac2gtr2` / `knowledge/topics/ac2gtr2.md`) report
that GTR2's HTree/SpecialFX::Init can explode on degenerate, needle-sliver or
oversized terrain triangles.  Real stock HATs also contain some long/needle
leaves, so these are converter-safety heuristics, not universal engine rules.
This module measures leaf triangle geometry without modifying payloads and
offers opt-in strict validation for generated HATs.
"""
from __future__ import annotations

import math
import struct

import media_tool

NEEDLE_SPAN_M = 50.0
NEEDLE_WIDTH_M = 10.0


def leaf_triangle_metrics(payload: bytes) -> dict | None:
    """Return leaf-triangle geometry metrics for one decompressed HAT payload."""
    parsed = media_tool.parse_hat_node_stream(payload)
    if parsed is None:
        return None
    marker = payload.find(b"generated\0")
    if marker < 0:
        return None
    body = payload[marker + 10:]
    count = parsed["counts"][2]
    if 48 + 16 * count > len(body):
        return None
    positions = []
    non_finite_records = 0
    for i in range(count):
        x = struct.unpack_from("<f", body, 48 + 16 * i)[0]
        z = struct.unpack_from("<f", body, 48 + 16 * i + 12)[0]
        if not (math.isfinite(x) and math.isfinite(z)):
            non_finite_records += 1
        positions.append((x, z))
    triples = media_tool.hat_leaf_record_indices(parsed)
    repeated = degenerate = non_finite = needle = long50 = long150 = 0
    max_edge = max_span = max_area = 0.0
    spans: list[float] = []
    areas: list[float] = []
    for triple in triples:
        if len(set(triple)) != 3:
            repeated += 1
            continue
        if any(idx < 0 or idx >= len(positions) for idx in triple):
            non_finite += 1
            continue
        pts = [positions[idx] for idx in triple]
        if any(not (math.isfinite(x) and math.isfinite(z))
               for x, z in pts):
            non_finite += 1
            continue
        edges = [math.dist(pts[i], pts[(i + 1) % 3]) for i in range(3)]
        span = max(edges)
        x1, z1 = pts[0]
        x2, z2 = pts[1]
        x3, z3 = pts[2]
        area = abs((x2 - x1) * (z3 - z1) - (x3 - x1) * (z2 - z1)) * 0.5
        width = (2.0 * area / span) if span > 0 else 0.0
        if area <= 1e-9 or span <= 1e-9:
            degenerate += 1
        if span >= NEEDLE_SPAN_M and width < NEEDLE_WIDTH_M:
            needle += 1
        if span > NEEDLE_SPAN_M:
            long50 += 1
        if span > 150.0:
            long150 += 1
        max_edge = max(max_edge, span)
        max_span = max(max_span, span)
        max_area = max(max_area, area)
        spans.append(span)
        areas.append(area)
    total = len(triples)
    spans.sort()
    areas.sort()

    def pct(values: list[float], q: float) -> float:
        if not values:
            return 0.0
        return round(values[min(len(values) - 1, int(len(values) * q))], 4)

    return {
        "leaves": total,
        "records": count,
        "non_finite_records": non_finite_records,
        "repeated_index_leaves": repeated,
        "degenerate_leaves": degenerate,
        "non_finite_leaves": non_finite,
        "needle_leaves": needle,
        "needle_fraction": round(needle / total, 6) if total else 0.0,
        "long_edge_gt50": long50,
        "long_edge_gt150": long150,
        "max_edge": round(max_edge, 4),
        "max_span": round(max_span, 4),
        "max_area": round(max_area, 4),
        "edge_p50": pct(spans, 0.5),
        "edge_p90": pct(spans, 0.9),
        "edge_p99": pct(spans, 0.99),
        "area_p50": pct(areas, 0.5),
        "area_p90": pct(areas, 0.9),
    }


def hat_safety_problems(payload: bytes, *, max_edge: float | None = None,
                        max_needle_fraction: float | None = None) -> list[str]:
    """Return hard safety problems; optional thresholds enable strict checks."""
    metrics = leaf_triangle_metrics(payload)
    if metrics is None:
        return ["HAT node stream or record table not decodable"]
    problems: list[str] = []
    if metrics["non_finite_records"]:
        problems.append(
            f"{metrics['non_finite_records']} non-finite HAT records")
    if metrics["repeated_index_leaves"]:
        problems.append(
            f"{metrics['repeated_index_leaves']} leaf triples repeat an index")
    if metrics["degenerate_leaves"]:
        problems.append(
            f"{metrics['degenerate_leaves']} degenerate leaf triangles")
    if metrics["non_finite_leaves"]:
        problems.append(
            f"{metrics['non_finite_leaves']} non-finite leaf triangles")
    if max_edge is not None and metrics["max_span"] > max_edge:
        problems.append(
            f"longest leaf edge {metrics['max_span']:.2f} m > {max_edge:g} m")
    if (max_needle_fraction is not None
            and metrics["needle_fraction"] > max_needle_fraction):
        problems.append(
            f"needle leaf fraction {metrics['needle_fraction']:.4f} > "
            f"{max_needle_fraction:g}")
    return problems
