#!/usr/bin/env python3
"""Cross-corpus GTR2 shader-stage capacity and sequence invariant auditor.

Binary RE of stock ``GTR2.exe`` (``0x615ed0..0x6161ce``, 2026-12-24; see
``knowledge/topics/gtr2-runtime-re.md``) proved that ``VidMan::Init()`` crashes
at static PE VA ``0x616146`` (AV read ``0xD8``) whenever a material's selected
shader tier has ``tier_count > gfx_pass0_stages[shader]``:

1. ``0x615ed0..0x6160b9`` selects the active shader by cascading DX9 (L2 / ``t3``)
   -> DX8 (L1 / ``t2``) -> DX7 (L0 / ``t1``) -> built-in fallback
   ``L0DIFFUSET0`` (forcing ``t1=(0, 1)``).  Three built-in sentinel names
   hardcoded in ``GTR2.exe`` (``L2USEVERTEXPIXEL``, ``L1USEVERTEXONLY``,
   ``L0NOLIGHTING``) explicitly skip their level and cascade downward.
2. Any unknown shader name absent from stock GTR2 ``gfx.gtr`` also returns
   ``NULL`` from the shader manager lookup and cascades downward to the next
   defined lower-level shader (or the ``L0DIFFUSET0`` fallback).
3. ``0x616134..0x616146`` loops ``ebx = 0 .. tier_count - 1`` calling
   ``pass0->GetTextureStage(ebx)`` (``0x5f7d10``) and unguardedly dereferencing
   ``[eax + 0xD8]``.  If ``tier_count`` exceeds the selected shader's
   ``Pass=(0)`` stage count in ``gfx.gtr``, ``GetTextureStage`` returns ``NULL``
   and ``GTR2.exe`` faults at ``0x616146``.

This module parses stock GTR2 ``gfx.gtr`` dynamically (115 active
``ShaderName=`` definitions) and audits GMTs/packages/archives, reporting three
strictly separate classes:

* **(a) ``over_capacity_known``** — known ``gfx.gtr`` shader with
  ``tier_count > pass0_stage_count`` (split into ``dx9_active`` vs
  ``lower_level_only``), plus ``tier_bounds_overflow`` (``t_start + t_count >
  tex_count``).
* **(b) ``undefined_target_shaders``** — non-empty, non-sentinel shader names
  absent from ``gfx.gtr``, annotated with their exact DX9 cascade outcome
  (safe cascade to a defined lower-level shader vs fallback).
* **(c) ``stage_sequence_mismatches``** — known shader tiers whose active
  texture-slot sequence disagrees with ``gfx.gtr`` ``Pass=(0)`` ``StageState``
  roles (e.g. an image texture in a ``Math``/``SpecularPowerMap`` slot, or a
  ``MATH`` token in a ``DiffuseMap``/``SpecularMap``/``BumpMap``/``CubeMap``
  slot).

This is an offline structural/semantic safety invariant; passing it does not
claim in-game runtime acceptance.
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gmt_format  # noqa: E402
import gmt_layout  # noqa: E402
import gsc_stage_compat  # noqa: E402
import mas_tool  # noqa: E402

# Hardcoded shader-skip sentinel strings in stock GTR2.exe:
#   0x6a9858 = "L0NOLIGHTING"     (level 0 / DX7)
#   0x6ab270 = "L1USEVERTEXONLY"  (level 1 / DX8)
#   0x6ab254 = "L2USEVERTEXPIXEL" (level 2 / DX9)
BUILTIN_SHADER_SENTINELS = frozenset({
    "L0NOLIGHTING",
    "L1USEVERTEXONLY",
    "L2USEVERTEXPIXEL",
})
_LEVEL_SENTINEL = {
    0: "L0NOLIGHTING",
    1: "L1USEVERTEXONLY",
    2: "L2USEVERTEXPIXEL",
}

_TEXTURE_ROLES = frozenset({
    "DIFFUSEMAP", "SPECULARMAP", "BUMPMAP", "CUBEMAP", "NORMALIZER",
})
_MATH_ROLES = frozenset({
    "MATH", "SPECULARPOWERMAP",
})

_GFX_CACHE: dict[tuple[str, int, int], dict[str, dict]] = {}


def _strip_line_comments(text: str) -> str:
    return "\n".join(line.split("//", 1)[0] for line in text.splitlines())


def _extract_brace_block(text: str, open_pos: int) -> tuple[str, int]:
    """Return ``(body_inside_braces, index_after_closing_brace)``."""
    depth = 0
    n = len(text)
    j = open_pos
    while j < n:
        ch = text[j]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[open_pos + 1:j], j + 1
        j += 1
    return text[open_pos + 1:], n


def parse_gfx_text(text: str, gfx_file: str = "") -> dict[str, dict]:
    """Parse one ``.GFX`` shader definition file into uppercase-keyed entries."""
    cleaned = _strip_line_comments(text)
    shaders: dict[str, dict] = {}
    i = 0
    n = len(cleaned)
    while i < n:
        match = re.search(r"ShaderName\s*=\s*([^\s{]+)", cleaned[i:])
        if not match:
            break
        name = match.group(1).strip()
        brace = cleaned.find("{", i + match.end())
        if brace < 0:
            break
        body, i = _extract_brace_block(cleaned, brace)
        lvl_m = re.search(r"ShaderLevel\s*=\s*\(\s*(\d+)\s*\)", body)
        level = int(lvl_m.group(1)) if lvl_m else None
        p0_m = re.search(r"Pass\s*=\s*\(\s*0\s*\)", body)
        stages: list[tuple[int, str, str]] = []
        if p0_m:
            pb = body.find("{", p0_m.end())
            if pb >= 0:
                p0_body, _ = _extract_brace_block(body, pb)
                for sm in re.finditer(
                        r"StageState\s*=\s*\(\s*(\d+)\s*,\s*([^,\)]+)(?:\s*,\s*([^\)]+))?\s*\)",
                        p0_body):
                    stages.append((
                        int(sm.group(1)),
                        sm.group(2).strip(),
                        (sm.group(3) or "").strip(),
                    ))
        stages.sort(key=lambda item: item[0])
        stage_count = (max(s[0] for s in stages) + 1) if stages else 0
        roles = [""] * stage_count
        for idx, role, _op in stages:
            roles[idx] = role
        shaders[name.upper()] = {
            "name": name,
            "level": level,
            "gfx_file": gfx_file,
            "pass0_stages": stages,
            "pass0_stage_count": stage_count,
            "pass0_roles": roles,
        }
    return shaders


def default_gfx_gtr_path() -> Path | None:
    """Locate stock GTR2 ``gfx.gtr`` via ``corpus_paths.CORPUS_ROOT``."""
    try:
        from corpus_paths import CORPUS_ROOT
    except Exception:
        return None
    candidate = Path(CORPUS_ROOT) / "GTR2Steam" / "gfx.gtr"
    return candidate if candidate.is_file() else None


def parse_gfx_shaders(gfx_gtr: str | Path | None = None) -> dict[str, dict]:
    """Parse all active ``ShaderName`` definitions from stock GTR2 ``gfx.gtr``."""
    path = Path(gfx_gtr) if gfx_gtr is not None else default_gfx_gtr_path()
    if path is None or not path.is_file():
        raise FileNotFoundError(
            f"stock GTR2 gfx.gtr not found: {path}")
    st = path.stat()
    cache_key = (str(path.resolve()), st.st_size, st.st_mtime_ns)
    cached = _GFX_CACHE.get(cache_key)
    if cached is not None:
        return cached
    _mt, entries = mas_tool.read_archive(path)
    shaders: dict[str, dict] = {}
    for entry in entries:
        if not entry.name.upper().endswith(".GFX") or not entry.data:
            continue
        text = entry.data.decode("latin-1", errors="replace")
        shaders.update(parse_gfx_text(text, gfx_file=entry.name))
    _GFX_CACHE[cache_key] = shaders
    return shaders


def material_tiers(material) -> list[tuple[int, int]]:
    """Return ``[(t1_start, t1_count), (t2_start, t2_count), (t3_start, t3_count)]``."""
    raw = bytes(getattr(material, "raw", b""))
    out: list[tuple[int, int]] = []
    for off in (gmt_layout.MAT_T1_OFF, gmt_layout.MAT_T2_OFF, gmt_layout.MAT_T3_OFF):
        if off + 8 <= len(raw):
            out.append(struct.unpack_from("<II", raw, off))
        else:
            out.append((0, 0))
    return out


def resolve_selected_shader(
    stage_names: tuple[str, str, str],
    tiers: list[tuple[int, int]],
    tex_count: int,
    shaders: dict[str, dict],
    *,
    dx_level: int = 2,
) -> dict:
    """Model ``GTR2.exe`` ``0x615ed0..0x6160b9`` shader selection cascade.

    Cascades from ``dx_level`` (2=DX9, 1=DX8, 0=DX7) down to 0, skipping empty
    names, level sentinels, and names absent from ``gfx.gtr``, falling back to
    ``L0DIFFUSET0`` with forced ``t1=(0, 1)`` if nothing matches.
    """
    skipped_unknown: list[dict] = []
    for lvl in range(dx_level, -1, -1):
        name = (stage_names[lvl] or "").strip()
        upper = name.upper()
        if not upper or upper == _LEVEL_SENTINEL[lvl]:
            continue
        info = shaders.get(upper)
        if info is not None:
            t_start, t_count = tiers[lvl]
            cap = info["pass0_stage_count"]
            return {
                "selected_level": lvl,
                "selected_shader": info["name"],
                "selected_shader_upper": upper,
                "tier_start": t_start,
                "tier_count": t_count,
                "pass0_capacity": cap,
                "over_capacity": t_count > cap,
                "bounds_overflow": (t_start + t_count) > tex_count,
                "skipped_unknown": skipped_unknown,
                "fallback": False,
            }
        skipped_unknown.append({"level": lvl, "shader": name})
    return {
        "selected_level": "fallback",
        "selected_shader": "L0DiffuseT0",
        "selected_shader_upper": "L0DIFFUSET0",
        "tier_start": 0,
        "tier_count": 1,
        "pass0_capacity": shaders.get("L0DIFFUSET0", {}).get("pass0_stage_count", 1),
        "over_capacity": False,
        "bounds_overflow": tex_count < 1,
        "skipped_unknown": skipped_unknown,
        "fallback": True,
    }


def check_stage_sequence(
    roles: list[str],
    tier_textures: list[str],
) -> list[dict]:
    """Compare active texture-slot names against ``gfx.gtr`` ``Pass=(0)`` roles.

    Returns a list of slot mismatches where a ``Math``/``SpecularPowerMap``
    stage receives an image texture or a ``DiffuseMap``/``SpecularMap``/
    ``BumpMap``/``CubeMap``/``Normalizer`` stage receives ``MATH``.
    """
    mismatches: list[dict] = []
    for idx, tex in enumerate(tier_textures):
        if idx >= len(roles):
            mismatches.append({
                "slot": idx,
                "expected_role": None,
                "texture": tex,
                "reason": "slot_exceeds_pass0_stage_count",
            })
            continue
        role = roles[idx]
        role_u = role.upper()
        tex_u = (tex or "").strip().upper()
        is_math = tex_u.startswith("MATH")
        if role_u in _MATH_ROLES and tex_u and not is_math:
            mismatches.append({
                "slot": idx,
                "expected_role": role,
                "texture": tex,
                "reason": "non_math_in_math_stage",
            })
        elif role_u in _TEXTURE_ROLES and is_math:
            mismatches.append({
                "slot": idx,
                "expected_role": role,
                "texture": tex,
                "reason": "math_in_texture_stage",
            })
    return mismatches


def material_tex_count(material, fallback: int = 0) -> int:
    """Return the binary header ``tex_count`` u32 at material offset 0x3c8 (968)."""
    raw = bytes(getattr(material, "raw", b""))
    off = gmt_format.MATERIAL_TEXCOUNT_OFF
    if off >= 0 and off + 4 <= len(raw):
        return struct.unpack_from("<I", raw, off)[0]
    return fallback


def audit_gmt_shader_stages(
    data: bytes,
    name: str = "",
    *,
    shaders: dict[str, dict] | None = None,
) -> dict:
    """Audit all materials in one new-layout GMT against stock GTR2 ``gfx.gtr``."""
    if shaders is None:
        shaders = parse_gfx_shaders()
    parsed = gmt_format.parse_gmt(name, data)
    over_capacity_dx9: list[dict] = []
    over_capacity_lower: list[dict] = []
    bounds_overflow: list[dict] = []
    undefined_shaders: list[dict] = []
    sequence_mismatches: list[dict] = []

    for material in parsed.materials:
        snames = gsc_stage_compat.material_stage_names(material)
        tiers = material_tiers(material)
        recs = gmt_format.material_texture_records(material)
        tex_names = [r["name"] for r in recs]
        declared_tex_count = material_tex_count(material, fallback=len(recs))
        selected = resolve_selected_shader(
            snames, tiers, declared_tex_count, shaders, dx_level=2)

        # (a) Over-capacity check across every defined level, distinguishing DX9-active.
        for lvl in range(3):
            sn = (snames[lvl] or "").strip()
            snu = sn.upper()
            t_start, t_count = tiers[lvl]
            if not snu or snu in BUILTIN_SHADER_SENTINELS:
                continue
            info = shaders.get(snu)
            if info is None:
                # (b) Undefined target shader (not in gfx.gtr and not a builtin sentinel).
                undefined_shaders.append({
                    "gmt": name,
                    "material": material.name,
                    "level": lvl,
                    "shader": sn,
                    "tier_start": t_start,
                    "tier_count": t_count,
                    "dx9_selected_level": selected["selected_level"],
                    "dx9_selected_shader": selected["selected_shader"],
                    "dx9_cascade_safe": (not selected["over_capacity"]
                                         and not selected["bounds_overflow"]),
                })
                continue
            cap = info["pass0_stage_count"]
            if (t_start + t_count) > declared_tex_count:
                bounds_overflow.append({
                    "gmt": name,
                    "material": material.name,
                    "level": lvl,
                    "shader": info["name"],
                    "tier_start": t_start,
                    "tier_count": t_count,
                    "tex_count": declared_tex_count,
                })
            if t_count > cap:
                rec_entry = {
                    "gmt": name,
                    "material": material.name,
                    "level": lvl,
                    "shader": info["name"],
                    "tier_start": t_start,
                    "tier_count": t_count,
                    "pass0_capacity": cap,
                    "dx9_active": (selected["selected_level"] == lvl),
                    "tier_textures": tex_names[t_start:t_start + t_count],
                }
                if selected["selected_level"] == lvl:
                    over_capacity_dx9.append(rec_entry)
                else:
                    over_capacity_lower.append(rec_entry)
            # (c) Stage-sequence role check on the DX9-selected known shader.
            if selected["selected_level"] == lvl and len(tex_names) >= t_start + t_count:
                tier_tex = tex_names[t_start:t_start + t_count]
                mismatches = check_stage_sequence(info["pass0_roles"], tier_tex)
                if mismatches:
                    sequence_mismatches.append({
                        "gmt": name,
                        "material": material.name,
                        "level": lvl,
                        "shader": info["name"],
                        "tier_start": t_start,
                        "tier_count": t_count,
                        "pass0_roles": info["pass0_roles"],
                        "tier_textures": tier_tex,
                        "mismatches": mismatches,
                    })

    return {
        "gmt": name,
        "materials": len(parsed.materials),
        "over_capacity_dx9": over_capacity_dx9,
        "over_capacity_lower": over_capacity_lower,
        "bounds_overflow": bounds_overflow,
        "undefined_shaders": undefined_shaders,
        "sequence_mismatches": sequence_mismatches,
        "dx9_safe": (not over_capacity_dx9 and not bounds_overflow),
    }


def _iter_target_gmts(
    target: Path,
    content_dir: Path | None = None,
    *,
    trk_referenced_only: bool = False,
):
    """Yield ``(label, raw_bytes)`` for GMTs in a file, archive, or package dir."""
    target = Path(target)
    if target.is_file():
        suf = target.suffix.lower()
        if suf == ".gmt":
            yield target.name, target.read_bytes()
            return
        if suf in (".gtr", ".mas", ".gtl"):
            _mt, entries = mas_tool.read_archive(target)
            for entry in entries:
                if entry.name.lower().endswith(".gmt") and entry.data:
                    yield f"{target.name}:{entry.name}", entry.data
            return
        return

    if trk_referenced_only:
        import track_material_closure as tmc
        gmts = tmc.collect_package_gmts(target, content_dir)
        refs = tmc._package_trk_refs(target)
        for key in sorted(r for r in refs if r in gmts):
            item = gmts[key]
            yield item["label"], item["data"]
        return

    roots = [target]
    if content_dir is not None and Path(content_dir).is_dir():
        roots.append(Path(content_dir))
    seen: set[str] = set()
    for root in roots:
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            suf = path.suffix.lower()
            if suf == ".gmt":
                rel = path.relative_to(root).as_posix()
                key = f"loose:{rel}".lower()
                if key not in seen:
                    seen.add(key)
                    yield f"loose:{rel}", path.read_bytes()
            elif suf in (".gtr", ".mas", ".gtl"):
                rel = path.relative_to(root).as_posix()
                try:
                    _mt, entries = mas_tool.read_archive(path)
                except Exception:
                    continue
                for entry in entries:
                    if not entry.name.lower().endswith(".gmt") or not entry.data:
                        continue
                    key = f"{rel}:{entry.name}".lower()
                    if key not in seen:
                        seen.add(key)
                        yield f"{rel}:{entry.name}", entry.data


def audit_package_shader_stages(
    target: str | Path,
    *,
    content_dir: str | Path | None = None,
    trk_referenced_only: bool = False,
    shaders: dict[str, dict] | None = None,
    sample_limit: int = 10,
) -> dict:
    """Audit a GMT file, archive, or track/vehicle package directory."""
    if shaders is None:
        shaders = parse_gfx_shaders()
    target_path = Path(target)
    cdir = Path(content_dir) if content_dir is not None else None

    gmts_scanned = 0
    parse_errors: list[str] = []
    materials_scanned = 0

    over_dx9_count = 0
    over_dx9_by_shader: Counter[str] = Counter()
    over_dx9_samples: list[dict] = []

    over_lower_count = 0
    over_lower_by_shader: Counter[str] = Counter()
    over_lower_samples: list[dict] = []

    bounds_overflow_count = 0
    bounds_overflow_samples: list[dict] = []

    undef_count = 0
    undef_by_shader: dict[str, dict] = {}
    undef_safe_cascade = 0
    undef_fallback = 0

    seq_mismatch_count = 0
    seq_mismatch_by_shader: Counter[str] = Counter()
    seq_mismatch_samples: list[dict] = []

    for label, raw in _iter_target_gmts(
            target_path, cdir, trk_referenced_only=trk_referenced_only):
        gmts_scanned += 1
        try:
            res = audit_gmt_shader_stages(raw, label, shaders=shaders)
        except Exception as exc:
            if len(parse_errors) < sample_limit:
                parse_errors.append(f"{label}: {type(exc).__name__}: {exc}")
            continue
        materials_scanned += res["materials"]

        for item in res["over_capacity_dx9"]:
            over_dx9_count += 1
            over_dx9_by_shader[item["shader"]] += 1
            if len(over_dx9_samples) < sample_limit:
                over_dx9_samples.append(item)

        for item in res["over_capacity_lower"]:
            over_lower_count += 1
            over_lower_by_shader[item["shader"]] += 1
            if len(over_lower_samples) < sample_limit:
                over_lower_samples.append(item)

        for item in res["bounds_overflow"]:
            bounds_overflow_count += 1
            if len(bounds_overflow_samples) < sample_limit:
                bounds_overflow_samples.append(item)

        for item in res["undefined_shaders"]:
            undef_count += 1
            if item["dx9_selected_level"] == "fallback":
                undef_fallback += 1
            elif item["dx9_cascade_safe"]:
                undef_safe_cascade += 1
            bucket = undef_by_shader.setdefault(item["shader"], {
                "count": 0,
                "levels": Counter(),
                "dx9_cascade_targets": Counter(),
                "samples": [],
            })
            bucket["count"] += 1
            bucket["levels"][str(item["level"])] += 1
            bucket["dx9_cascade_targets"][
                f"L{item['dx9_selected_level']}:{item['dx9_selected_shader']}"
            ] += 1
            if len(bucket["samples"]) < 3:
                bucket["samples"].append({
                    "gmt": item["gmt"],
                    "material": item["material"],
                    "level": item["level"],
                    "tier_count": item["tier_count"],
                })

        for item in res["sequence_mismatches"]:
            seq_mismatch_count += 1
            seq_mismatch_by_shader[item["shader"]] += 1
            if len(seq_mismatch_samples) < sample_limit:
                seq_mismatch_samples.append(item)

    undef_summary = {
        name: {
            "count": info["count"],
            "levels": dict(sorted(info["levels"].items())),
            "dx9_cascade_targets": dict(sorted(info["dx9_cascade_targets"].items())),
            "samples": info["samples"],
        }
        for name, info in sorted(undef_by_shader.items())
    }

    return {
        "target": str(target_path),
        "gfx_shader_count": len(shaders),
        "gmts_scanned": gmts_scanned,
        "materials_scanned": materials_scanned,
        "parse_errors": parse_errors,
        "over_capacity_known": {
            "dx9_active_count": over_dx9_count,
            "dx9_active_by_shader": dict(sorted(over_dx9_by_shader.items())),
            "dx9_active_samples": over_dx9_samples,
            "lower_level_count": over_lower_count,
            "lower_level_by_shader": dict(sorted(over_lower_by_shader.items())),
            "lower_level_samples": over_lower_samples,
            "bounds_overflow_count": bounds_overflow_count,
            "bounds_overflow_samples": bounds_overflow_samples,
        },
        "undefined_target_shaders": {
            "occurrence_count": undef_count,
            "unique_shader_count": len(undef_summary),
            "dx9_safe_cascade_count": undef_safe_cascade,
            "dx9_fallback_count": undef_fallback,
            "by_shader": undef_summary,
        },
        "stage_sequence_mismatches": {
            "occurrence_count": seq_mismatch_count,
            "by_shader": dict(sorted(seq_mismatch_by_shader.items())),
            "samples": seq_mismatch_samples,
        },
        "capacity_invariant_clean": (
            over_dx9_count == 0
            and over_lower_count == 0
            and bounds_overflow_count == 0
            and not parse_errors
        ),
    }


# Evidence-backed classification of the 14 UNMAPPABLE_STAGE_NAMES plus the 4
# partial-shape residuals measured across the 26-layout Formula Truck corpus
# (2,192 total occurrences in final_closure/aggregate_report.json).
# Stock GTR2 gfx.gtr max Pass=(0) capacity is 6 stages across all 115 shaders;
# 7-stage multi-splat terrain shaders have no compatible higher-capacity shader
# and must NOT be blanket-truncated onto an unrelated 6-stage CubeMap/Math
# shader.  Instead, GTR2.exe 0x615ed0..0x6160b9 safely cascades them to their
# defined L1 diffuse shader (L1DIFFUSET0 cap=1 / L1DIFFUSET0XT1 cap=2).
FORMULA_TRUCK_RESIDUAL_CLASSIFICATION: dict[str, dict] = {
    "TERRAINV2E": {
        "disposition": "unsupported_safe_l1_cascade",
        "observed_ft_count": 1753,
        "source_tier_count": 7,
        "max_gfx_capacity": 6,
        "dx9_cascade_target": "L1DiffuseT0 (cap=1, t2_count=1)",
        "rationale": (
            "7-stage multi-splat terrain shader (no MATH/CubeMap slots); exceeds "
            "stock gfx.gtr max capacity (6). Do not blanket-truncate onto a "
            "6-stage CubeMap/Math shader; GTR2 0x615ed0 safely cascades L2->L1."
        ),
    },
    "TERRAINV2EUABC": {
        "disposition": "unsupported_safe_l1_cascade",
        "observed_ft_count": 158,
        "source_tier_count": 7,
        "max_gfx_capacity": 6,
        "dx9_cascade_target": "L1DiffuseT0 (cap=1, t2_count=1)",
        "rationale": (
            "7-stage multi-splat terrain shader; no 7-stage target in gfx.gtr; "
            "safely cascades to L1DiffuseT0 (t2_count=1 <= cap=1)."
        ),
    },
    "TERRAINV2MAPPEDVC": {
        "disposition": "unsupported_safe_l1_cascade",
        "observed_ft_count": 83,
        "source_tier_count": 7,
        "max_gfx_capacity": 6,
        "dx9_cascade_target": "L1DiffuseT0 / L1DiffuseT0xT1 (cap=1/2, t2_count=1/2)",
        "rationale": (
            "7-stage vertex-color terrain splat shader; no 7-stage target in "
            "gfx.gtr; safely cascades to defined L1 diffuse shader."
        ),
    },
    "TERRAINV2ALTERNATEMIX": {
        "disposition": "unsupported_safe_l1_cascade",
        "observed_ft_count": 81,
        "source_tier_count": 7,
        "max_gfx_capacity": 6,
        "dx9_cascade_target": "L1DiffuseT0 / L1DiffuseT0xT1 (cap=1/2, t2_count=1/2)",
        "rationale": (
            "7-stage alternate terrain mix shader; no 7-stage target in gfx.gtr; "
            "safely cascades to defined L1 diffuse shader."
        ),
    },
    "TERRAINV2ROADVERGE": {
        "disposition": "unsupported_safe_l1_cascade",
        "observed_ft_count": 74,
        "source_tier_count": 7,
        "max_gfx_capacity": 6,
        "dx9_cascade_target": "L1DiffuseT0 (cap=1, t2_count=1)",
        "rationale": (
            "7-stage road-verge terrain blend shader; no 7-stage target in "
            "gfx.gtr; safely cascades to L1DiffuseT0."
        ),
    },
    "TERRAINV2ROCKROADVERGE": {
        "disposition": "unsupported_safe_l1_cascade",
        "observed_ft_count": 2,
        "source_tier_count": 7,
        "max_gfx_capacity": 6,
        "dx9_cascade_target": "L1DiffuseT0 (cap=1, t2_count=1)",
        "rationale": (
            "7-stage rock/road-verge terrain shader; no 7-stage target in "
            "gfx.gtr; safely cascades to L1DiffuseT0."
        ),
    },
    "TERRAINV2MAPPEDVCABC": {
        "disposition": "unsupported_safe_l1_cascade",
        "observed_ft_count": 0,
        "source_tier_count": 7,
        "max_gfx_capacity": 6,
        "dx9_cascade_target": "L1DiffuseT0 (cap=1, t2_count=1)",
        "rationale": (
            "7-stage terrain splat shader (Spielberg source scan); exceeds "
            "gfx.gtr max capacity (6); safely cascades to L1DiffuseT0."
        ),
    },
    "TERRAINV2MAPPEDVCD": {
        "disposition": "unsupported_safe_l1_cascade",
        "observed_ft_count": 0,
        "source_tier_count": 7,
        "max_gfx_capacity": 6,
        "dx9_cascade_target": "L1DiffuseT0 (cap=1, t2_count=1)",
        "rationale": (
            "7-stage terrain splat shader (Taruma source scan); exceeds gfx.gtr "
            "max capacity (6); safely cascades to L1DiffuseT0."
        ),
    },
    "L1T0MULT1LERPT2T3ALPHACUSTOM": {
        "disposition": "unsupported_safe_l0_cascade",
        "observed_ft_count": 0,
        "source_tier_count": 6,
        "max_gfx_capacity": 6,
        "dx9_cascade_target": "L0/L1 lower defined shader",
        "rationale": (
            "Custom 4-layer alpha-lerp shader (Interlagos GRASS00.GMT, tails "
            "2/4, 6/6); no semantic equivalent in stock gfx.gtr."
        ),
    },
    "SRPLDX9MOON01": {
        "disposition": "unsupported_non_trk_sky",
        "observed_ft_count": 0,
        "source_tier_count": None,
        "max_gfx_capacity": 6,
        "dx9_cascade_target": "not referenced by TRK MeshFile",
        "rationale": "ReizaCommon sky-moon shader; not a TRK MeshFile in GTR2.",
    },
    "SRPLDX9MOONGLOW01": {
        "disposition": "unsupported_non_trk_sky",
        "observed_ft_count": 0,
        "source_tier_count": None,
        "max_gfx_capacity": 6,
        "dx9_cascade_target": "not referenced by TRK MeshFile",
        "rationale": "ReizaCommon sky moon-glow shader; not a TRK MeshFile.",
    },
    "SRPLDX9SKY": {
        "disposition": "unsupported_non_trk_sky",
        "observed_ft_count": 0,
        "source_tier_count": None,
        "max_gfx_capacity": 6,
        "dx9_cascade_target": "not referenced by TRK MeshFile",
        "rationale": "ReizaCommon sky dome shader; replaced by stock Skies_*.gtr.",
    },
    "SRPLDX9SKY02": {
        "disposition": "unsupported_non_trk_sky",
        "observed_ft_count": 0,
        "source_tier_count": None,
        "max_gfx_capacity": 6,
        "dx9_cascade_target": "not referenced by TRK MeshFile",
        "rationale": "ReizaCommon sky dome variant; replaced by stock Skies_*.gtr.",
    },
    "SRPLDX9SUN01": {
        "disposition": "unsupported_non_trk_sky",
        "observed_ft_count": 0,
        "source_tier_count": None,
        "max_gfx_capacity": 6,
        "dx9_cascade_target": "not referenced by TRK MeshFile",
        "rationale": "ReizaCommon sky sun shader; not a TRK MeshFile.",
    },
    # Four partial-shape residual names observed in final_closure (41 occurrences):
    "L0SPECULARMAPT0": {
        "disposition": "unsupported_safe_l1_cascade",
        "observed_ft_count": 27,
        "source_tier_count": 2,
        "max_gfx_capacity": 6,
        "dx9_cascade_target": "DX9 uses L2SpecularMapT0/L2BumpCmap... (L0 unused at DX9)",
        "rationale": (
            "Level-0 DX7 shader absent from gfx.gtr; DX9 selects L2, DX8 selects "
            "L1SpecularMapT0 (cap=4, t2_count=4); DX7 falls back safely to L0DiffuseT0."
        ),
    },
    "L2BUMPSPECMAPT0MULT1CUSTOM": {
        "disposition": "unsupported_safe_l1_cascade",
        "observed_ft_count": 10,
        "source_tier_count": 4,
        "max_gfx_capacity": 6,
        "dx9_cascade_target": "L1BumpSpecMapT0 (cap=4, t2_count=4)",
        "rationale": (
            "4-texture AO-multiply bump/spec variant [Diffuse, Spec, Bump, AO] "
            "with no trailing MATH slots (unlike stock L2BumpSpecMapT0 [D,S,B,M,M]). "
            "Leaving unmapped lets GTR2 cascade cleanly to L1BumpSpecMapT0 (cap=4)."
        ),
    },
    "L2SPECULART0XT1": {
        "disposition": "unsupported_safe_l1_cascade",
        "observed_ft_count": 2,
        "source_tier_count": 2,
        "max_gfx_capacity": 6,
        "dx9_cascade_target": "L1SpecularT0xT1 (cap=4, t2_count=4)",
        "rationale": (
            "2-stage specular T0xT1 absent from stock gfx.gtr (only T0xT1T2/T0xT1xT2 "
            "exist); leaving unmapped lets GTR2 cascade cleanly to L1SpecularT0xT1."
        ),
    },
    "SRPLL25SPECULARMAPT0": {
        "disposition": "demonstrated_semantic_remap",
        "observed_ft_count": 2,
        "source_tier_count": 4,
        "max_gfx_capacity": 6,
        "target_shader": "L2SpecularMapT0",
        "dx9_cascade_target": "L1SpecularMapT0 (cap=4, t2_count=4) if unmapped",
        "rationale": (
            "Londrina FENCEE 4-stage t3=[FENCEE.DDS, FENCEE_S.DDS, MATH, MATH] "
            "matches stock L2SpecularMapT0 [DiffuseMap, SpecularMap, Math, Math] "
            "(cap=4) with zero clamping needed; safe even unmapped via L1 cascade."
        ),
    },
}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("targets", nargs="+",
                    help="GMT files, .gtr/.mas archives, or package directories")
    ap.add_argument("--content-dir", default=None,
                    help="Optional shared track content directory")
    ap.add_argument("--trk-only", action="store_true",
                    help="Audit only TRK-referenced GMTs when target is a package dir")
    ap.add_argument("--gfx", default=None,
                    help="Explicit path to stock GTR2 gfx.gtr")
    ap.add_argument("--json", dest="json_out", default=None,
                    help="Write full JSON report to this path")
    args = ap.parse_args(argv)

    shaders = parse_gfx_shaders(args.gfx)
    reports = [
        audit_package_shader_stages(
            t, content_dir=args.content_dir,
            trk_referenced_only=args.trk_only, shaders=shaders)
        for t in args.targets
    ]
    summary = {
        "gfx_shader_count": len(shaders),
        "reports": reports,
        "all_capacity_invariant_clean": all(
            r["capacity_invariant_clean"] for r in reports),
    }
    if args.json_out:
        Path(args.json_out).write_text(
            json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    for rep in reports:
        oc = rep["over_capacity_known"]
        ud = rep["undefined_target_shaders"]
        sq = rep["stage_sequence_mismatches"]
        print(
            f"{rep['target']}: gmts={rep['gmts_scanned']} mats={rep['materials_scanned']} "
            f"over_dx9={oc['dx9_active_count']} over_lower={oc['lower_level_count']} "
            f"bounds={oc['bounds_overflow_count']} undef={ud['occurrence_count']} "
            f"(unique={ud['unique_shader_count']}, safe_cascade={ud['dx9_safe_cascade_count']}) "
            f"seq_mismatch={sq['occurrence_count']} clean={rep['capacity_invariant_clean']}"
        )
    return 0 if summary["all_capacity_invariant_clean"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
