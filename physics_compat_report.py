#!/usr/bin/env python3
"""Report source-vs-GTR2 physics config key and numeric-range compatibility.

Read-only analyzer over local vehicle corpora (loose configs plus decoded
vehicle configs embedded in GSC-family EXEs) compared with stock GTR2
`.hdc/.tyr/.dmg/.hed/.sp/.eng/.grb` ranges. It exposes shared key names and
numeric values outside target-corpus envelopes; it does not claim unit
equivalence or rescale values automatically.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from corpus_paths import CORPUS_ROOT  # noqa: E402

_KV_RE = re.compile(r"(?m)^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^\r\n]*)")
_NUM_RE = re.compile(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?")
_SOURCE_EXT_ROLES = {
    ".hdv": "hdc", ".tbc": "tyr", ".tyr": "tyr", ".pm": "sp",
    ".sp": "sp", ".dmg": "dmg", ".hed": "hed", ".eng": "eng", ".grb": "grb",
}
_TARGET_EXT_ROLES = {
    ".hdc": "hdc", ".tyr": "tyr", ".dmg": "dmg", ".hed": "hed",
    ".sp": "sp", ".eng": "eng", ".grb": "grb",
}

_DOC_DEFAULT_UNITS = {
    "HDV File.md": "SI units (kg, m, kPa, N); angles degrees; engine RPM",
    "Engine File (INI, ENG).md": "RPM/Nm/litres (see doc comment)",
}
_DOC_UNIT_HINTS = {
    "rpmtorque": "rpm, Nm closed-throttle back-torque, Nm full-throttle torque",
    "fuelconsumption": "litres/radian (throttle * rad/s -> litres/s)",
    "fuelestimate": "dimensionless lap-estimate factor",
    "engineinertia": "kg*m^2 rotational inertia",
    "idlethrottle": "throttle multiplier",
    "idlerpmlogic": "rpm range",
    "launchefficiency": "0..1 efficiency",
    "launchrpmlogic": "rpm range",
    "revlimitrange": "rpm range/step",
    "revlimitsetting": "rpm step index",
    "mass": "kg (all mass except fuel)",
    "inertia": "kg*m^2 (pitch, yaw, roll)",
    "fueltankpos": "m (relative to rear axle reference plane)",
    "fueltankmotion": "spring rate per kg, critical damping ratio",
    "cgheight": "m above reference plane",
    "cgrightrange": "fraction/step range of weight on left tires",
    "cgrearrange": "fraction/step range of weight on rear tires",
    "fuelrange": "litres/step range",
    "fuelsetting": "litre step index",
    "pitstop1range": "litres/step range",
    "pitstop2range": "litres/step range",
    "pitstop3range": "litres/step range",
    "pressurerange": "kPa/step range",
    "pressuresetting": "pressure step index",
    "brakeoptimumtemp": "degrees C",
    "brakefaderange": "degrees C",
    "brakeglow": "degrees C pair",
    "brakewearrate": "meters/second at optimum temperature",
    "airrotationthreshold": "rads/sec",
    "frictiontorque": "Nm",
    "undertrayparams": "spring rate, damper rate, friction coefficient",
    "aiaimspeedsperwp": "speeds (simulation units) for waypoint spacing (~5m)",
    "tyrebrand": "tyre file stem (*.tbc/*.tyr)",
    "damagefile": "damage config file name",
    "springbase": "N/m base spring rate",
    "radius": "m tyre radius",
}
_CATEGORY_CONVERTER_PATH = {
    "hdc": "text_convert.convert_hdv_to_hdc() / .hdv->.hdc",
    "eng": "text_convert.convert_phys_config() / .eng template",
    "grb": "text_convert.convert_phys_config() / .grb template",
    "tyr": "gtl_to_gtr2.add_tyr_gtr2_defaults() + template",
    "dmg": "gtl_to_gtr2.rewrite_dmg_constants() + template",
    "hed": "gtl_to_gtr2.convert_config_bytes() + template",
    "sp": "config copy (.pm->.sp) / template",
}
# Populated only when a documented numeric conversion is proved; currently
# none: same-named SI/RPM/degree keys are direct transfers, and source/target
# envelope differences are car-class ranges (reported for review).
_SAFE_RESCALE_RULES: dict[tuple[str, str], dict] = {}


def _doc_clean(text: str) -> str:
    text = re.sub(r"[\*_`>#]+", "", text).strip()
    return re.sub(r"\s+", " ", text)[:300]


def load_documented_keys(docs_root: str | Path | None = None) -> dict[str, dict]:
    """Parse ISI HDV/Engine documentation into per-key unit/comment metadata."""
    root = (Path(docs_root) if docs_root is not None else
            CORPUS_ROOT / "ISI-Documentation-Archive" / "Physics"
            / "Vehicle Physics")
    out: dict[str, dict] = {}
    for filename, kind in (
            ("HDV File.md", "hdv"),
            ("Engine File (INI, ENG).md", "engine")):
        path = root / filename
        if not path.is_file():
            continue
        lines = path.read_text(encoding="latin-1",
                               errors="replace").splitlines()
        for i, line in enumerate(lines):
            m = re.match(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=", line)
            if not m:
                continue
            key = m.group(1).lower()
            if key in out and out[key]["doc_file"] == filename:
                continue
            comment = ""
            if "//" in line:
                comment = _doc_clean(line.split("//", 1)[1])
            if not comment:
                for nxt in lines[i + 1:i + 8]:
                    stripped = nxt.strip()
                    if not stripped:
                        continue
                    if re.match(r"^\s*[A-Za-z_][A-Za-z0-9_]*\s*=",
                                stripped) or stripped.startswith("#"):
                        break
                    cleaned = _doc_clean(stripped)
                    if len(cleaned) > 3:
                        comment = cleaned
                        break
            unit = _DOC_UNIT_HINTS.get(key,
                                       _DOC_DEFAULT_UNITS.get(filename, ""))
            if key not in out:
                out[key] = {
                    "doc_file": filename,
                    "doc_kind": kind,
                    "doc_line": i + 1,
                    "doc_comment": comment,
                    "unit_hint": unit,
                }
    if "rpmtorque" in out and not out["rpmtorque"]["doc_comment"]:
        out["rpmtorque"]["doc_comment"] = (
            "rpm, closed-throttle back-torque (Nm), full-throttle torque (Nm)")
    return out


def collect_target_comments(
        files: list[tuple[str, bytes]]) -> dict[str, str]:
    """Collect first stock-GTR2 inline comment per lowercased physics key."""
    out: dict[str, str] = {}
    for _cat, data in files:
        text = _plain(data).decode("latin-1", errors="replace")
        for line in text.splitlines():
            m = re.match(
                r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=.*?//(.*)$", line)
            if not m:
                continue
            key = m.group(1).lower()
            comment = _doc_clean(m.group(2))
            if comment and key not in out:
                out[key] = comment[:240]
    return out


def build_key_matrix(source_stats: dict, target_stats: dict,
                     docs: dict[str, dict] | None = None,
                     family_keys: dict[str, dict[str, set[str]]] | None = None,
                     target_comments: dict[str, str] | None = None) -> list[dict]:
    """Build a per-key classification matrix from corpus envelopes and docs."""
    docs = docs or {}
    family_keys = family_keys or {}
    target_comments = target_comments or {}
    explicit = {}
    try:
        from gtl_to_gtr2 import GTR2_DMG_CONSTANTS
        explicit = dict(GTR2_DMG_CONSTANTS)
    except Exception:
        explicit = {}
    rows: list[dict] = []
    for cat in sorted(set(source_stats["keys"]) | set(target_stats["keys"])):
        skeys = set(source_stats["keys"].get(cat, []))
        tkeys = set(target_stats["keys"].get(cat, []))
        sranges = source_stats["ranges"].get(cat, {})
        tranges = target_stats["ranges"].get(cat, {})
        for key in sorted(skeys | tkeys):
            in_s, in_t = key in skeys, key in tkeys
            srange = sranges.get(key)
            trange = tranges.get(key)
            oor = False
            if in_s and in_t and srange and trange:
                oor = (srange[0] < trange[0] - 1e-9
                       or srange[1] > trange[1] + 1e-9)
            doc = docs.get(key)
            mapping_detail = None
            if (cat == "dmg" and key in explicit):
                classification = "explicit_constant_mapping"
                rationale = ("corpus-confirmed GTL->GTR2 constant substitution "
                             "(gtl_to_gtr2.GTR2_DMG_CONSTANTS)")
                mapping_detail = {"old": explicit[key][0],
                                  "new": explicit[key][1]}
            elif (cat, key) in _SAFE_RESCALE_RULES:
                classification = "explicit_rescale_formula"
                rationale = "documented unit conversion rule"
                mapping_detail = _SAFE_RESCALE_RULES[(cat, key)]
            elif in_s and in_t:
                if oor:
                    classification = "safe_direct_transfer_range_review"
                    rationale = ("shared key; unit-compatible direct transfer "
                                 "but source envelope exceeds stock target "
                                 "range (review, not auto-rescaled)")
                elif doc:
                    classification = "safe_direct_transfer"
                    rationale = ("shared key documented in ISI docs with "
                                 "compatible SI/RPM/degree convention")
                else:
                    classification = "direct_transfer_units_undocumented"
                    rationale = ("shared key transferred by converter; no "
                                 "ISI doc unit entry in registry")
            elif in_t and not in_s:
                classification = "template_default"
                rationale = ("target-only key supplied by GTR2 template or "
                             "default adapter")
            else:
                classification = "unsupported_or_unmapped"
                rationale = ("source-only key not emitted by GTR2 template "
                             "or converter")
            rows.append({
                "category": cat,
                "key": key,
                "in_source": in_s,
                "in_target": in_t,
                "source_families": sorted(
                    family_keys.get(cat, {}).get(key, set())),
                "source_range": srange,
                "target_range": trange,
                "out_of_target_range": oor,
                "documented": bool(doc),
                "doc_file": doc.get("doc_file") if doc else None,
                "doc_line": doc.get("doc_line") if doc else None,
                "doc_comment": doc.get("doc_comment") if doc else None,
                "unit_hint": doc.get("unit_hint") if doc else None,
                "target_comment": target_comments.get(key),
                "classification": classification,
                "rationale": rationale,
                "mapping_detail": mapping_detail,
                "converter_path": _CATEGORY_CONVERTER_PATH.get(cat),
            })
    return rows


def classification_counts(matrix: list[dict]) -> dict[str, dict[str, int]]:
    out: dict[str, Counter] = defaultdict(Counter)
    for row in matrix:
        out[row["category"]][row["classification"]] += 1
    return {cat: dict(sorted(counts.items()))
            for cat, counts in sorted(out.items())}


def _plain(data: bytes) -> bytes:
    """Decrypt JCA/gMb-wrapped physics configs before parsing values."""
    if data[:4] == b"\x0f\xb1\xff\xff":
        try:
            from media_tool import decrypt_jca_text
            return decrypt_jca_text(data)
        except Exception:
            return data
    if data.startswith(b"//[[gM") and data[6:7] != b"a":
        try:
            import isi_gm_crypt as gm
            name = gm.detect_keynum(data)
            if name is not None:
                dec = gm.decrypt_gm_file(data, gm.GM_KEYNUMS[name])
                if dec is not None and gm.printability(dec) > 0.9:
                    return dec
        except Exception:
            pass
    return data


def classify_source(rel: Path, data: bytes) -> str | None:
    """Classify a source physics/config file into a target category."""
    suffix = rel.suffix.lower()
    if suffix in _SOURCE_EXT_ROLES:
        return _SOURCE_EXT_ROLES[suffix]
    if suffix != ".ini":
        return None
    text = data.decode("latin-1", errors="replace").lower()
    if "rpmtorque" in text:
        return "eng"
    if "[gear_ratios]" in text and "[final_drive]" in text:
        return "grb"
    if "[physical]" in text or "[vertex]" in text:
        return "dmg"
    if "headmass" in text:
        return "hed"
    return None


def _parse_values(data: bytes) -> dict[str, list[str]]:
    text = _plain(data).decode("latin-1", errors="replace")
    out: dict[str, list[str]] = defaultdict(list)
    for m in _KV_RE.finditer(text):
        value = m.group(2).split("//", 1)[0].strip().strip('"')
        out[m.group(1).lower()].append(value)
    return out


def _numeric_values(values: list[str]) -> list[float]:
    result = []
    for raw in values:
        text = raw.strip()
        if not text:
            continue
        # Scalar or tuple values made only of numbers, commas, parentheses.
        if not re.fullmatch(r"[\d\s.,+\-eE()]+", text):
            continue
        nums = _NUM_RE.findall(text)
        try:
            result.extend(float(n) for n in nums)
        except ValueError:
            pass
    return result


def _stats(files: list[tuple[str, bytes]]) -> dict[str, dict]:
    keys: dict[str, set[str]] = defaultdict(set)
    ranges: dict[str, dict[str, list[float]]] = defaultdict(dict)
    counts: Counter = Counter()
    for cat, data in files:
        counts[cat] += 1
        vals = _parse_values(data)
        for key, values in vals.items():
            keys[cat].add(key)
            nums = _numeric_values(values)
            if nums:
                import math
                cur = ranges[cat].setdefault(key, [min(nums), max(nums)])
                cur[0] = min(cur[0], min(nums))
                cur[1] = max(cur[1], max(nums))
    return {"counts": dict(counts), "keys": {k: sorted(v) for k, v in keys.items()},
            "ranges": {k: {kk: vv for kk, vv in v.items()}
                       for k, v in ranges.items()}}


def collect_target_files(root: Path | None = None) -> list[tuple[str, bytes]]:
    root = root or (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams")
    files = []
    if not root.is_dir():
        return files
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        cat = _TARGET_EXT_ROLES.get(p.suffix.lower())
        if cat:
            files.append((cat, p.read_bytes()))
    return files


def collect_source_files(roots: list[Path]) -> tuple[list[tuple[str, bytes]], dict]:
    files: list[tuple[str, bytes]] = []
    origins = Counter()
    for root in roots:
        if not root.is_dir():
            continue
        for p in sorted(root.rglob("*")):
            if not p.is_file():
                continue
            suffix = p.suffix.lower()
            if suffix not in _SOURCE_EXT_ROLES and suffix != ".ini":
                continue
            try:
                data = _plain(p.read_bytes())
            except OSError:
                continue
            cat = classify_source(p, data)
            if cat:
                files.append((cat, data))
                origins[f"loose:{suffix}"] += 1
        # Decode embedded vehicle configs from a game EXE if present.
        try:
            from source_vfs import find_embedded_exe, load_embedded_vehicle_resources
            exe = find_embedded_exe(root)
            if exe is not None:
                embedded = load_embedded_vehicle_resources(exe)
                for _virt, (display, data) in embedded.resources.items():
                    cat = classify_source(Path(display), data)
                    if cat:
                        files.append((cat, data))
                        origins[f"embedded:{display.rsplit('.', 1)[-1].lower()}"] += 1
        except Exception:
            pass
    return files, dict(origins)


def compare_stats(source: dict, target: dict) -> dict:
    report = {}
    for cat in sorted(set(source["keys"]) | set(target["keys"])):
        skeys = set(source["keys"].get(cat, []))
        tkeys = set(target["keys"].get(cat, []))
        shared = sorted(skeys & tkeys)
        out_of_range = []
        sranges = source["ranges"].get(cat, {})
        tranges = target["ranges"].get(cat, {})
        for key in shared:
            if key not in sranges or key not in tranges:
                continue
            smin, smax = sranges[key]
            tmin, tmax = tranges[key]
            if smin < tmin - 1e-9 or smax > tmax + 1e-9:
                out_of_range.append({
                    "key": key, "source_range": [smin, smax],
                    "target_range": [tmin, tmax]})
        report[cat] = {
            "source_files": source["counts"].get(cat, 0),
            "target_files": target["counts"].get(cat, 0),
            "source_keys": len(skeys),
            "target_keys": len(tkeys),
            "shared_keys": len(shared),
            "source_only_keys": sorted(skeys - tkeys)[:30],
            "source_only_count": len(skeys - tkeys),
            "target_only_count": len(tkeys - skeys),
            "numeric_out_of_target_range": out_of_range[:30],
            "numeric_out_of_target_range_count": len(out_of_range),
            "compatibility_status": (
                "shared key names only; direct copy requires unit/range review"
                if out_of_range else
                "shared key names; no out-of-range scalar values observed"),
        }
    return report


def format_markdown(report: dict) -> str:
    """Render the compatibility summary, per-family and documented key tables."""
    lines = [
        "# Physics compatibility summary (source vs stock GTR2)",
        "",
        "Generated from local corpus envelopes and ISI HDV/Engine docs; values "
        "require unit/range review before rescaling (no silent equivalence is "
        "assumed).",
        "",
        "| Category | Source files | Target files | Shared/Source keys | "
        "Out-of-range keys | Status |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for cat, row in sorted(report.get("categories", {}).items()):
        lines.append(
            f"| {cat} | {row.get('source_files', 0)} | "
            f"{row.get('target_files', 0)} | "
            f"{row.get('shared_keys', 0)}/{row.get('source_keys', 0)} | "
            f"{row.get('numeric_out_of_target_range_count', 0)} | "
            f"{row.get('compatibility_status', '')} |")
    cls_counts = report.get("classification_counts") or {}
    if cls_counts:
        classes = ("safe_direct_transfer", "safe_direct_transfer_range_review",
                   "direct_transfer_units_undocumented",
                   "explicit_constant_mapping", "template_default",
                   "unsupported_or_unmapped")
        lines += ["", "## Mapping classifications", "",
                  "| Category | " + " | ".join(classes) + " |",
                  "|---|" + "---:|" * len(classes)]
        for cat, counts in sorted(cls_counts.items()):
            lines.append(
                f"| {cat} | " + " | ".join(
                    str(counts.get(name, 0)) for name in classes) + " |")
    families = report.get("families") or {}
    if families:
        lines += ["", "## Per-family summary", "",
                  "| Family | Source files | Category: shared/out-of-range |",
                  "|---|---:|---|"]
        for fam, info in sorted(families.items()):
            cats = info.get("categories", {})
            parts = []
            for cat in sorted(cats):
                c = cats[cat]
                parts.append(
                    f"{cat} {c.get('shared_keys', 0)}/"
                    f"{c.get('source_keys', 0)} "
                    f"(out {c.get('numeric_out_of_target_range_count', 0)})")
            lines.append(
                f"| {fam} | {info.get('source_files', 0)} | "
                + ("; ".join(parts) if parts else "-") + " |")
    matrix = report.get("key_matrix") or []
    explicit = [r for r in matrix
                if r.get("classification") == "explicit_constant_mapping"]
    if explicit:
        lines += ["", "## Explicit evidence-backed mappings", "",
                  "| Category | Key | Conversion |", "|---|---|---|"]
        for row in explicit:
            detail = row.get("mapping_detail") or {}
            lines.append(
                f"| {row['category']} | {row['key']} | "
                f"`{detail.get('old')}` → `{detail.get('new')}` "
                f"(`gtl_to_gtr2.GTR2_DMG_CONSTANTS`) |")
    documented = [r for r in matrix if r.get("documented")]
    if documented:
        lines += ["", "## Documented key/unit compatibility matrix", "",
                  "| Category | Key | Unit / meaning | Doc | Source range | "
                  "Target range | Classification |",
                  "|---|---|---|---|---|---|---|"]
        for row in documented:
            unit = row.get("unit_hint") or ""
            comment = row.get("doc_comment") or ""
            note = unit + (f"; {comment}" if comment else "")
            doc_ref = (f"{row.get('doc_file')}:{row.get('doc_line')}"
                       if row.get("doc_file") else "")
            sr = row.get("source_range")
            tr = row.get("target_range")
            lines.append(
                f"| {row['category']} | {row['key']} | "
                f"{note[:160].replace('|', '/')} | {doc_ref} | "
                f"{sr if sr else '-'} | {tr if tr else '-'} | "
                f"{row['classification']} |")
    lines.append("")
    lines.append("Out-of-envelope keys are reported as warnings, not as proven "
                 "unit conversions; see `physics_compat_report.py --json` for "
                 "per-key source/target ranges, source families, source-only "
                 "keys and the complete key matrix.")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--family", action="append", default=[],
                    help="named family from vehicle_batch.FAMILIES")
    ap.add_argument("--root", action="append", default=[],
                    help="explicit source vehicle root")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--markdown", action="store_true",
                    help="print a Markdown compatibility summary table")
    args = ap.parse_args(argv)
    from vehicle_batch import FAMILIES, family_root
    targets: list[tuple[str, Path]] = []
    for fam in args.family:
        targets.append((fam, family_root(fam)))
    for raw in args.root:
        p = Path(raw)
        targets.append((p.name, p))
    if not targets:
        targets = [(fam, family_root(fam)) for fam in sorted(FAMILIES)]
    target_files = collect_target_files()
    target_stats = _stats(target_files)
    target_comments = collect_target_comments(target_files)
    all_files: list[tuple[str, bytes]] = []
    origins: Counter = Counter()
    families_report = {}
    family_keys: dict[str, dict[str, set[str]]] = defaultdict(
        lambda: defaultdict(set))
    roots: list[str] = []
    for label, root in targets:
        files, root_origins = collect_source_files([root])
        all_files.extend(files)
        origins.update(root_origins)
        roots.append(str(root))
        fstats = _stats(files)
        fcomp = compare_stats(fstats, target_stats)
        families_report[label] = {
            "root": str(root),
            "source_files": sum(fstats["counts"].values()),
            "source_origins": root_origins,
            "categories": {
                cat: {
                    "source_files": row["source_files"],
                    "source_keys": row["source_keys"],
                    "shared_keys": row["shared_keys"],
                    "source_only_count": row["source_only_count"],
                    "numeric_out_of_target_range_count":
                        row["numeric_out_of_target_range_count"],
                    "numeric_out_of_target_range_keys": [
                        item["key"] for item in
                        row["numeric_out_of_target_range"]],
                    "compatibility_status": row["compatibility_status"],
                }
                for cat, row in fcomp.items()
            },
        }
        for cat, keys in fstats["keys"].items():
            for key in keys:
                family_keys[cat][key].add(label)
    source_stats = _stats(all_files)
    docs = load_documented_keys()
    matrix = build_key_matrix(
        source_stats, target_stats, docs=docs,
        family_keys=family_keys, target_comments=target_comments)
    report = {
        "source_roots": roots,
        "source_origins": dict(origins),
        "source_counts": source_stats["counts"],
        "target_counts": target_stats["counts"],
        "categories": compare_stats(source_stats, target_stats),
        "families": families_report,
        "documented_keys": len(docs),
        "documents": {
            filename: sum(1 for d in docs.values()
                          if d.get("doc_file") == filename)
            for filename in sorted(_DOC_DEFAULT_UNITS)
        },
        "classification_counts": classification_counts(matrix),
        "key_matrix": matrix,
    }
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    elif args.markdown:
        print(format_markdown(report), end="")
    else:
        print(f"source files: {sum(source_stats['counts'].values())} "
              f"target files: {sum(target_stats['counts'].values())}")
        for cat, row in report["categories"].items():
            print(f"{cat:4s} src={row['source_files']:5d} tgt={row['target_files']:3d} "
                  f"keys={row['shared_keys']}/{row['source_keys']} "
                  f"out_of_range={row['numeric_out_of_target_range_count']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
