#!/usr/bin/env python3
"""Build material-aware unresolved-texture context for Race07 tracks.

The Race07 track converter reports unresolved texture basenames, but the
summary alone cannot distinguish a missing source asset from an ambiguous
cross-track lookup or tell which shader/material stage asked for the texture.
This module collects the GMT/material/stage context for unresolved refs using
bounded source lookups (hinted GMT names or an explicit local scan), indexes
image basenames for source-side classification, and writes a machine-readable
report. It never invents a texture mapping.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import race07_to_gtr2 as race07  # noqa: E402

_IMAGE_EXT = (".dds", ".tga", ".bmp", ".jpg")


def contexts_from_gmt(gmt, raw: bytes, name: str, refs: set[str] | None = None,
                      source: str = "") -> dict[str, list[dict]]:
    """Extract bounded image-reference material contexts from a parsed GMT.

    Returns ``{ref: [context, ...]}`` where each context records the GMT,
    material name, shader, stage index/name, and the matched string. Split
    boundary artifacts are rejected with the same bound rule as the converter.
    """
    out: dict[str, list[dict]] = defaultdict(list)
    seen: dict[str, set[tuple]] = defaultdict(set)
    for mi, mat in enumerate(getattr(gmt, "materials", []) or []):
        mat_name = getattr(mat, "name", "") or ""
        try:
            shader = mat.shader
        except Exception:
            shader = None
        entries: list[tuple[int | None, str | None, str]] = []
        for s in getattr(mat, "strings", []) or []:
            entries.append((None, None, s))
        for si, stage in enumerate(getattr(mat, "stages", []) or []):
            sname = getattr(stage, "name", "") or None
            for s in getattr(stage, "strings", []) or []:
                entries.append((si, sname, s))
        for stage_index, stage_name, text in entries:
            if not isinstance(text, str):
                continue
            for tok in race07._IMAGE_RE.findall(text):
                ref = tok.strip().replace("\\", "/").split("/")[-1].lower()
                if refs is not None and ref not in refs:
                    continue
                if not race07._image_ref_is_bounded(
                        raw, tok.encode("latin-1", "ignore")):
                    continue
                key = (name.lower(), mat_name, shader, stage_index,
                       stage_name, ref)
                if key in seen[ref]:
                    continue
                seen[ref].add(key)
                rec = {
                    "gmt": name,
                    "material": mat_name,
                    "material_index": mi,
                    "shader": shader,
                    "stage_index": stage_index,
                    "stage": stage_name,
                    "string": text,
                }
                if source:
                    rec["source"] = source
                out[ref].append(rec)
    return dict(out)


def summarize_contexts(contexts: list[dict], limit: int = 50) -> dict:
    """Compact summary of material contexts for one unresolved ref."""
    seen = set()
    unique = []
    for c in contexts or []:
        key = (c.get("gmt"), c.get("material"), c.get("shader"),
               c.get("stage_index"), c.get("stage"), c.get("string"),
               c.get("source"))
        if key in seen:
            continue
        seen.add(key)
        unique.append(c)
    contexts = unique
    def uniq(key: str) -> list[str]:
        return sorted({c.get(key) for c in contexts if c.get(key)})
    shaders = uniq("shader")
    return {
        "context_count": len(contexts),
        "gmts": uniq("gmt")[:50],
        "materials": uniq("material")[:50],
        "shaders": shaders,
        "matched_strings": uniq("string")[:50],
        "contexts": contexts[:limit],
    }


def build_image_index(locations_root: str | Path) -> dict[str, list[Path]]:
    """Index Race07 location image basenames without reading file contents."""
    root = Path(locations_root)
    index: dict[str, list[Path]] = defaultdict(list)
    for dirpath, _dirnames, filenames in os.walk(root):
        for fn in filenames:
            if fn.lower().endswith(_IMAGE_EXT):
                index[fn.lower()].append(Path(dirpath) / fn)
    return dict(index)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def classify_ref(ref: str, image_index: dict[str, list[Path]],
                 hash_cache: dict[Path, str] | None = None,
                 root: Path | None = None) -> dict:
    """Classify why the resolver left *ref* unresolved using source filenames.

    Only names/hashes are used; no lookalike texture is substituted.
    """
    exact = image_index.get(ref.lower(), [])
    stem = ref.rsplit(".", 1)[0] if "." in ref else ref
    stem_matches = []
    if not exact:
        for name, paths in image_index.items():
            if name.rsplit(".", 1)[0] == stem.lower():
                stem_matches.extend(paths)
    cache = hash_cache if hash_cache is not None else {}
    matches = exact or stem_matches
    hashes = set()
    for p in matches:
        if p not in cache:
            try:
                cache[p] = _sha256_file(p)
            except OSError:
                continue
        hashes.add(cache[p])
    tracks = sorted({p.parent.name for p in matches})[:30]
    if root is not None:
        try:
            source_paths = [str(p.relative_to(root)) for p in matches[:20]]
        except ValueError:
            source_paths = [str(p) for p in matches[:20]]
    else:
        source_paths = [str(p) for p in matches[:20]]
    if not matches:
        classification = "missing_source"
    elif exact and len(hashes) == 1:
        classification = "source_present_unique_payload"
    elif exact:
        classification = "ambiguous_source_multiple_payloads"
    elif len(hashes) == 1:
        classification = "source_present_unique_stem_payload"
    else:
        classification = "ambiguous_source_stem_multiple_payloads"
    return {
        "classification": classification,
        "exact_matches": len(exact),
        "stem_matches": len(stem_matches),
        "distinct_payloads": len(hashes),
        "source_tracks": tracks,
        "source_paths": source_paths,
    }


def _track_dirs(locations_root: Path) -> dict[str, Path]:
    out = {}
    if not locations_root.is_dir():
        return out
    for p in locations_root.iterdir():
        if p.is_dir():
            out[p.name.lower()] = p
    return out


def _walk_named(root: Path, suffix: str) -> dict[str, Path]:
    """Map lowercase basename -> first path without reading file contents."""
    out: dict[str, Path] = {}
    if not root.is_dir():
        return out
    for dirpath, _dirnames, filenames in os.walk(root):
        for fn in filenames:
            if fn.lower().endswith(suffix):
                out.setdefault(fn.lower(), Path(dirpath) / fn)
    return out


def _read_and_decrypt(path: Path) -> bytes | None:
    try:
        return race07._decrypt_jca(path.read_bytes())
    except OSError:
        return None


def build_report(conversion_report: str | Path,
                 locations_root: str | Path,
                 hints: str | Path | None = None,
                 *,
                 scan_unhinted: bool = False,
                 image_index: dict[str, list[Path]] | None = None,
                 image_root: str | Path | None = None,
                 context_limit: int = 50) -> dict:
    """Build a bounded material-aware unresolved-context report."""
    conv = json.loads(Path(conversion_report).read_text())
    hint_refs: dict = {}
    if hints is not None:
        hint_data = json.loads(Path(hints).read_text())
        hint_refs = hint_data.get("refs", {}) if isinstance(hint_data, dict) else {}
    locations = Path(locations_root)
    track_dirs = _track_dirs(locations)
    # The converter's corpus AssetIndex covers the whole GameData tree (shared
    # Teams/Tracks textures), so classify against the same root by default.
    index_root = Path(image_root) if image_root is not None else locations.parent
    if image_index is None:
        image_index = build_image_index(index_root)
    hash_cache: dict[Path, str] = {}

    per_track: dict[str, list[str]] = {}
    track_reports: dict[str, dict] = {}
    total_instances = 0
    for item in conv.get("results", []):
        key = item.get("key", "")
        track = key.split(":", 1)[1] if ":" in key else key
        rep = item.get("report") or {}
        refs = list(rep.get("unresolved_refs") or [])
        if not refs:
            continue
        per_track[track] = refs
        track_reports[track] = rep
        total_instances += len(refs)

    # Group hinted GMT names per track: parse each hinted GMT once for all
    # unresolved refs it is known to reference.
    ref_contexts: dict[str, list[dict]] = defaultdict(list)
    ref_tracks: dict[str, set[str]] = defaultdict(set)
    ref_instances: dict[str, int] = defaultdict(int)
    # Parse each source GMT at most once per report across tracks; its
    # contexts are filtered per track/ref set.
    source_ctx_cache: dict[Path, dict[str, list[dict]]] = {}
    for track, refs in per_track.items():
        ref_tracks_local = set(refs)
        tdir = track_dirs.get(track.lower())
        gmt_hints: dict[str, set[str]] = defaultdict(set)
        for ref in refs:
            ref_tracks[ref].add(track)
            ref_instances[ref] += 1
            h = hint_refs.get(ref) if isinstance(hint_refs, dict) else None
            if not h:
                continue
            for ctx in h.get("contexts", []) or []:
                if ctx.get("track") == track and ctx.get("gmt"):
                    gmt_hints[ctx["gmt"]].add(ref)
        # Resolve-hinted mesh refs from the conversion report may live in
        # shared/corpus folders outside the track directory.
        mesh_sources: dict[str, Path] = {}
        for m in track_reports[track].get("resolved_mesh_refs") or []:
            src = m.get("source")
            if src:
                mesh_sources[Path(src).name.lower()] = Path(src)
        if tdir is not None and (gmt_hints or scan_unhinted):
            local_gmts = _walk_named(tdir, ".gmt")
        else:
            local_gmts = {}
        source_cache: dict[str, Path | None] = {}

        def locate(gmt_name: str) -> Path | None:
            low = gmt_name.lower()
            if low in source_cache:
                return source_cache[low]
            p = local_gmts.get(low)
            if p is None:
                p = mesh_sources.get(low)
            source_cache[low] = p
            return p

        parsed: set[Path] = set()
        for gmt_name, wanted_refs in gmt_hints.items():
            p = locate(gmt_name)
            if p is None:
                continue
            if p not in parsed:
                parsed.add(p)
                if p not in source_ctx_cache:
                    data = _read_and_decrypt(p)
                    if data is None:
                        source_ctx_cache[p] = {}
                    else:
                        try:
                            import gmt_format
                            g = gmt_format.parse_gmt(gmt_name, data=data)
                            source_ctx_cache[p] = contexts_from_gmt(
                                g, data, gmt_name, source=str(p))
                        except Exception:
                            source_ctx_cache[p] = {}
                for ref in wanted_refs:
                    ref_contexts[ref].extend(
                        source_ctx_cache[p].get(ref, []))

        # Optional bounded scan for refs without historical GMT hints. We
        # inspect local track GMTs (and resolved shared GMTs) and only parse
        # files whose decrypted bytes contain at least one wanted token.
        missing_refs = {ref for ref in refs
                        if not any(c.get("gmt") for c in ref_contexts.get(ref, []))}
        if scan_unhinted and missing_refs:
            candidates = list(local_gmts.values())
            candidates.extend(mesh_sources.values())
            tokens = {r: r.encode("latin-1", "ignore")
                      for r in missing_refs}
            for p in candidates:
                if p in parsed:
                    continue
                parsed.add(p)
                data = _read_and_decrypt(p)
                if data is None:
                    continue
                low = data.lower()
                hit_refs = {r for r, tok in tokens.items() if tok in low}
                if not hit_refs:
                    continue
                try:
                    import gmt_format
                    g = gmt_format.parse_gmt(p.name, data=data)
                except Exception:
                    continue
                ctxs = contexts_from_gmt(g, data, p.name, refs=hit_refs,
                                         source=str(p))
                for ref, rows in ctxs.items():
                    ref_contexts[ref].extend(rows)

    refs_report: dict[str, dict] = {}
    class_counts: dict[str, int] = defaultdict(int)
    shader_prefix_counts: dict[str, int] = defaultdict(int)
    no_context = []
    for ref in sorted(ref_tracks):
        ctx_summary = summarize_contexts(ref_contexts.get(ref, []),
                                         limit=context_limit)
        cls = classify_ref(ref, image_index, hash_cache, root=index_root)
        class_counts[cls["classification"]] += 1
        if not ctx_summary["contexts"]:
            no_context.append(ref)
        for sh in ctx_summary["shaders"]:
            head = re.match(r"[A-Za-z0-9]+", sh or "")
            if head:
                shader_prefix_counts[head.group(0)] += 1
        refs_report[ref] = {
            "instances": ref_instances[ref],
            "tracks": sorted(ref_tracks[ref]),
            **cls,
            "material_context": ctx_summary,
        }
    return {
        "source_report": str(conversion_report),
        "metric_semantics": {
            "instances": "Number of track conversion results reporting the ref "
                         "as unresolved.",
            "material_context": "Bounded GMT/material/stage occurrences found "
                                "in source track or resolved shared GMTs.",
            "classification": "Source-image basename/payload classification; "
                              "no automatic texture substitution.",
        },
        "total_tracks_with_unresolved": len(per_track),
        "distinct_refs": len(refs_report),
        "instances": total_instances,
        "summary": {
            "classifications": dict(sorted(class_counts.items())),
            "shader_prefixes": dict(sorted(shader_prefix_counts.items())),
            "refs_without_material_context": len(no_context),
            "refs_without_material_context_sample": no_context[:20],
        },
        "refs": refs_report,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--conversion-report", required=True,
                    help="Race07 whole-game conversion-report.json")
    ap.add_argument("--locations", required=True,
                    help="Race07Complete/GameData/Locations root")
    ap.add_argument("--image-root", default=None,
                    help="source index root for classification (default: "
                         "parent of --locations, i.e. GameData)")
    ap.add_argument("--hints", default=None,
                    help="historical unresolved context JSON with GMT hints")
    ap.add_argument("--scan-unhinted", action="store_true",
                    help="scan local/shared GMTs for refs without hints")
    ap.add_argument("--out", required=True, help="output JSON report path")
    args = ap.parse_args(argv)
    image_root = (Path(args.image_root) if args.image_root
                  else Path(args.locations).parent)
    rep = build_report(args.conversion_report, args.locations, args.hints,
                       scan_unhinted=args.scan_unhinted,
                       image_index=build_image_index(image_root),
                       image_root=image_root)
    Path(args.out).write_text(json.dumps(rep, indent=1, sort_keys=True))
    print(f"tracks={rep['total_tracks_with_unresolved']} "
          f"refs={rep['distinct_refs']} instances={rep['instances']} "
          f"no_context={rep['summary']['refs_without_material_context']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
