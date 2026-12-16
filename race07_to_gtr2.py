#!/usr/bin/env python3
"""Convert a Race07 track tree into GTR2 layout.

Race07 ships standard GMTs already in the GTR2 (new) layout; only the
``RaceGMT\\0`` DLC meshes need conversion (via ``race_gmt.to_gtr2_gmt``). This
converter builds a real output tree, repacks meshes and textures into a GTR2
``.gtr`` archive, rewrites the TRK search paths/MASFile references, resolves
texture references against the source TRK's SearchPath directories (shared
content is not stored inside the track folder), copies compatible config files,
and omits Race07's own HAT cache (GTR2 regenerates it).

This is structural conversion, not in-game acceptance.
"""
from __future__ import annotations
from corpus_paths import CORPUS_ROOT

import argparse
import hashlib
import re
from pathlib import Path

import mas_tool
import race_gmt
from gmt_format import parse_gmt

_IMAGE_RE = re.compile(r"[\w\\\.\- ]+\.(?:dds|tga|bmp|jpg)", re.I)
_IMAGE_EXT = (".dds", ".tga", ".bmp", ".jpg")
_JCA_MAGIC = b"\x0f\xb1\xff\xff"
_TARGET_INDEX = None


def _decrypt_jca(data: bytes) -> bytes:
    """Decrypt a JCA-wrapped file with the corpus-detected key (unchanged if plain)."""
    if data[:4] != _JCA_MAGIC:
        return data
    import jca_crypt
    import media_tool
    # Fast path: Race07 uses the default key almost universally. Trying it
    # first avoids three extra Blowfish passes per file (~2 s each on big DDS).
    try:
        out = jca_crypt.decrypt_bytes(data, None)
        if (media_tool._looks_like_media(out) or
                media_tool._looks_like_text_config(out)):
            return out
    except Exception:
        pass
    key = media_tool.detect_jca_key(data)
    if key is None:
        return data
    try:
        return jca_crypt.decrypt_bytes(data, jca_crypt.CUSTOM_KEYS.get(key))
    except Exception:
        return data


def _read_config_bytes(data: bytes) -> bytes:
    """Return plaintext for a config file, decrypting JCA-wrapped Race07 files."""
    return _decrypt_jca(data)


def convert_track(source: str | Path, target: str | Path,
                  template: bytes | None = None, asset_index=None,
                  target_index=None, generate_hat: bool = False,
                  hat_template: str | Path | None = None,
                  hat_dry_run: bool = False) -> dict:
    """Convert a Race07 location directory into a GTR2 location tree."""
    src = Path(source)
    dst = Path(target)
    if not src.is_dir():
        return {"error": "source not a directory"}
    name = src.name
    dst.mkdir(parents=True, exist_ok=True)
    report = {"track": name, "meshes": 0, "converted_racegmt": 0,
              "failed_meshes": [], "archive_members": 0,
              "resolved_shared": [], "resolved_corpus": [],
              "resolved_target": [], "resolved_stem": [],
              "unresolved_refs": [], "resolved_mesh_refs": [],
              "unresolved_ref_contexts": {},
              "unresolved_ref_context_summary": {},
              "unresolved_mesh_refs": [], "split_artifact_refs_ignored": 0,
              "duplicate_bytes": 0, "adapted": {}, "shortened_instances": 0,
              "clamped_garagespots": 0,
              "textures": 0, "materials": 0, "animations": 0,
              "placeholder_skipped": 0}

    if template is None:
        template = _find_gtr2_gmt_template()
    if template is None:
        return {"error": "no GTR2 GMT template available"}

    # The source TRK declares where the game itself looks for shared textures.
    search_dirs = _search_dirs(src)
    shared_index = _index_image_files(search_dirs)
    shared_stems = _index_image_stems(search_dirs)

    files: dict[str, tuple[str, bytes]] = {}  # lower basename -> (name, data)
    texture_refs: set[str] = set()
    texture_contexts: dict[str, list[dict]] = {}
    materials: set[str] = set()
    # Texture refs attributed to the directory of the GMT referencing
    # them (shared sky GMTs carry their textures beside them; global
    # stem lookup is ambiguous across sky-variant folders).
    gmt_dir_refs: dict[Path, set[str]] = {}

    def add_file(path: Path, data: bytes) -> None:
        data = _decrypt_jca(data)
        key = path.name.lower()
        if key in files:
            # Same basename from another subfolder: keep only if byte-identical.
            if hashlib.sha256(files[key][1]).digest() == hashlib.sha256(data).digest():
                report["duplicate_bytes"] += 1
            return
        files[key] = (path.name, data)

    for path in sorted(src.rglob("*")):
        if not path.is_file():
            continue
        # Race07 wraps most standard GMTs in JCA. Parse/collect from the
        # plaintext: parse_gmt() silently returns zero materials on encrypted
        # bytes, so doing this after add_file() left their texture references
        # unresolved in the converted archive.
        data = _decrypt_jca(path.read_bytes())
        if path.suffix.lower() == ".gmt":
            if data[:8] == race_gmt.MAGIC:
                converted = race_gmt.to_gtr2_gmt(data, template)
                if converted is None:
                    report["failed_meshes"].append(str(path))
                    continue
                data = converted
                report["converted_racegmt"] += 1
            else:
                try:
                    parse_gmt(path.name, data=data)
                except Exception:
                    report["failed_meshes"].append(str(path))
                    continue
            report["meshes"] += 1
            _local: set[str] = set()
            report["split_artifact_refs_ignored"] += _collect_texture_refs(
                data, path.name, _local, materials,
                contexts=texture_contexts, source=str(path))
            texture_refs.update(_local)
            gmt_dir_refs.setdefault(path.parent, set()).update(_local)
            add_file(path, data)
        elif path.suffix.lower() in _IMAGE_EXT:
            # Skip tiny sky-class placeholders when a stock sibling
            # archive ships a detailed same-named texture (else the
            # local placeholder shadows it -> white sky in-client).
            _sky = any(tok in path.name.lower()
                       for tok in _SKY_PLACEHOLDER_TOKENS)
            if (_sky and len(data) < 1024
                    and _stock_sibling_has_larger(name, path.name, 1024)):
                report["placeholder_skipped"] = \
                    report.get("placeholder_skipped", 0) + 1
                continue
            report["textures"] += 1
            add_file(path, data)
    # Resolve .scn MeshFile references against the TRK SearchPath
    # directories (and uniquely in the corpus). Tracks routinely
    # instance shared meshes from sibling variant folders (e.g.
    # Brno's 2007_3DPEOPLE_01.gmt under Brno_2007/MODELS); without
    # packing them the converted track fails to load in GTR2
    # (client-verified: CUBE tmp.TRK generation aborts on the first
    # missing mesh). Selector-tokened refs (<EXPO> etc.) are skipped:
    # the engine substitutes them at generation time.
    mesh_index = _index_gmt_files(search_dirs)
    scn_refs: set[str] = set()
    for path in sorted(src.rglob("*")):
        # Scene instances live in .scn files and in the .trk itself
        # (e.g. Brno's 3DPEOPLE instances are only in the .trk).
        if path.is_file() and path.suffix.lower() in (".scn", ".trk"):
            text = _decrypt_jca(path.read_bytes()).decode("latin-1")
            for raw in re.findall(r"MeshFile\s*=\s*([^\s]+)", text, re.I):
                ref = re.sub(r"^(<[A-Za-z0-9_]+>\s*)+", "", raw)
                if "<" in ref:
                    continue
                scn_refs.add(ref.replace("\\", "/").split("/")[-1])
    mesh_corpus = None
    for ref in sorted(scn_refs):
        key = ref.lower()
        if key in files:
            continue
        hit = mesh_index.get(key)
        origin = "search"
        data = None
        source = str(hit) if hit is not None else ""
        if hit is None:
            if mesh_corpus is None:
                if asset_index is not None:
                    mesh_corpus = asset_index
                else:
                    from corpus_assets import AssetIndex
                    mesh_corpus = AssetIndex([src.parent.parent],
                                             suffixes=(".gmt",),
                                             decrypt=_decrypt_jca)
            resolved = mesh_corpus.resolve(ref, allow_corpus=True)
            if resolved.status == "unique":
                hit, data = resolved.path, resolved.data
                source, origin = str(hit), "corpus"
        if hit is None:
            report["unresolved_mesh_refs"].append(ref)
            continue
        if data is None:
            data = _decrypt_jca(hit.read_bytes())
        if data[:8] == race_gmt.MAGIC:
            converted = race_gmt.to_gtr2_gmt(data, template)
            if converted is None:
                report["failed_meshes"].append(str(hit))
                continue
            data = converted
            report["converted_racegmt"] += 1
        else:
            try:
                parse_gmt(ref, data=data)
            except Exception:
                report["failed_meshes"].append(str(hit))
                continue
        report["meshes"] += 1
        _local = set()
        report["split_artifact_refs_ignored"] += _collect_texture_refs(
            data, ref, _local, materials, contexts=texture_contexts,
            source=source or (str(hit) if hit is not None else ""))
        texture_refs.update(_local)
        if hit is not None:
            gmt_dir_refs.setdefault(Path(hit).parent, set()).update(_local)
        fkey = ref.lower()
        if fkey in files:
            if hashlib.sha256(files[fkey][1]).digest() == hashlib.sha256(data).digest():
                report["duplicate_bytes"] += 1
            continue
        files[fkey] = (ref, data)
        report["resolved_mesh_refs"].append(
            {"ref": ref, "source": source, "origin": origin})
    report["materials"] = len(materials)

    # Resolve texture references that were not shipped inside the track folder
    # against the TRK's SearchPath directories, in declaration order. SimBin
    # matches textures by stem (a `.tga` reference normally ships as `.dds`),
    # so an exact miss is retried with an extension-insensitive lookup. Any
    # stem fallback must still have exactly one distinct payload.
    corpus_index = None
    target_idx = target_index
    # Stem-presence must only consider image files: a GMT sharing the
    # texture's stem (BANNER2857.GMT vs BANNER2857.DDS) does not ship
    # the texture (client-verified: Brno track failed to load on the
    # missing banner texture while its same-stem GMT was packed).
    image_stems = {_stem(name) for name in files
                   if name.lower().endswith(_IMAGE_EXT)}
    for ref in sorted(texture_refs):
        if ref in files or _stem(ref) in image_stems:
            continue
        hit = None
        origin = "shared"
        payload = None
        member_name = ref
        source = ""
        # Sibling textures beside the referencing GMT win first
        # (exact name, else stem-unique within that GMT's directory):
        # shared sky GMTs ship their textures beside them, and global
        # stem lookup is ambiguous across sky-variant folders.
        for _dir, _drefs in gmt_dir_refs.items():
            if ref not in _drefs:
                continue
            try:
                _entries = [p for p in _dir.iterdir() if p.is_file()]
            except OSError:
                continue
            cand = next((p for p in _entries if p.name.lower() == ref), None)
            if cand is None:
                stem_cands = [p for p in _entries
                              if p.suffix.lower() in _IMAGE_EXT
                              and _stem(p.name) == _stem(ref)]
                found_sib = _unique_stem_payload(stem_cands)
                if found_sib is not None:
                    cand, payload = found_sib
            if cand is not None:
                hit = cand
                member_name = cand.name
                source = str(cand)
                break
        if hit is None:
            hit = shared_index.get(ref)
            source = str(hit) if hit is not None else ""
        if hit is None:
            found_local = _unique_stem_payload(shared_stems.get(_stem(ref), []))
            if found_local is not None:
                hit, payload = found_local
                source, origin = str(hit), "shared_stem"
                member_name = hit.name
        if hit is None and payload is None:
            # DLC tracks sometimes reference textures shipped in other tracks'
            # folders. Accept only a basename with one distinct content hash.
            if corpus_index is None:
                if asset_index is not None:
                    corpus_index = asset_index
                else:
                    from corpus_assets import AssetIndex
                    corpus_index = AssetIndex([src.parent.parent],
                                              suffixes=_IMAGE_EXT,
                                              decrypt=_decrypt_jca)
            resolved = corpus_index.resolve(ref, allow_corpus=True)
            if resolved.status == "unique":
                hit, payload = resolved.path, resolved.data
                source, origin = str(hit), "corpus"
            else:
                stem_resolved = corpus_index.resolve_stem(ref, suffixes=_IMAGE_EXT)
                if stem_resolved.status == "unique-stem":
                    hit, payload = stem_resolved.path, stem_resolved.data
                    source, origin = str(hit), "corpus_stem"
                    member_name = hit.name
        if hit is None and payload is None and not _stem(ref)[-1:].isdigit():
            # Counter-constructed names: some refs ship only as
            # "<stem>00.<ext>" in the track's SearchPath folders
            # (FLAG_TOT.DDS as FLAG_TOT00.DDS, HELI.DDS as HELI00.DDS
            # in Brno_2007/TEXTURES; client-verified missing-material
            # failures without them). Try declared dirs first, then a
            # unique corpus basename; pack under the requested name.
            _stem0 = _stem(ref)
            _ext0 = ref.rsplit(".", 1)[-1] if "." in ref else "dds"
            for _suf in ("00", "01", "02"):
                _cand = f"{_stem0}{_suf}.{_ext0}"
                _hit = shared_index.get(_cand)
                if _hit is not None:
                    hit = _hit
                    # Pack under the loader-constructed uppercase name:
                    # CUBE generation counter-lookups are case-sensitive
                    # (client-verified: lowercase flag_tot00.dds member
                    # fails FLAG_TOT registration, FLAG_TOT00.DDS loads).
                    member_name = _cand.upper()
                    source, origin = str(_hit), "counter"
                    break
                if not corpus_index:
                    continue
                _res = corpus_index.resolve(_cand, allow_corpus=True)
                if _res.status == "unique":
                    hit, payload = _res.path, _res.data
                    member_name = _cand.upper()
                    source, origin = str(hit), "counter"
                    break
        if hit is None and payload is None and target_idx is not False:
            # Last resort: an exact basename with one distinct payload in the
            # target game's own archives (a stock shared asset), then by stem.
            if target_idx is None:
                target_idx = _target_index()
                if target_idx is None:
                    report["unresolved_refs"].append(ref)
                    continue
            found = target_idx.resolve_archived(ref)
            if found.status == "unique":
                payload = found.data
                source = f"{found.path}:{found.detail}"
                member_name = found.member or ref
                origin = "target"
            else:
                found = target_idx.resolve_archived_stem(ref, suffixes=_IMAGE_EXT)
                if found.status == "unique-stem":
                    payload = found.data
                    source = f"{found.path}:{found.detail}"
                    member_name = found.member or ref
                    origin = "target_stem"
        if payload is None and hit is not None:
            payload = _decrypt_jca(hit.read_bytes())
        if payload is None:
            report["unresolved_refs"].append(ref)
            continue
        # Skip tiny sky-class placeholders when a stock sibling
        # archive ships a detailed same-named texture (else the
        # local placeholder shadows it -> white sky in-client).
        _sky = any(tok in member_name.lower()
                   for tok in _SKY_PLACEHOLDER_TOKENS)
        if (_sky and len(payload) < 1024
                and _stock_sibling_has_larger(name, member_name, 1024)):
            report["placeholder_skipped"] = \
                report.get("placeholder_skipped", 0) + 1
            continue
        key = member_name.lower()
        if key in files:
            continue
        files[key] = (member_name, payload)
        image_stems.add(_stem(member_name))
        report["textures"] += 1
        report[{"shared": "resolved_shared", "corpus": "resolved_corpus",
                "target": "resolved_target", "shared_stem": "resolved_stem",
                "corpus_stem": "resolved_stem", "target_stem": "resolved_stem",
                "counter": "resolved_stem"
                }[origin]].append({"ref": ref, "source": source,
                                   "member": member_name})

    # Attach material/stage context to unresolved refs so a summary alone
    # never hides which GMT/shader asked for the missing texture.
    unresolved_contexts: dict[str, list[dict]] = {}
    unresolved_summary: dict[str, dict] = {}
    for ref in sorted(set(report["unresolved_refs"])):
        rows = texture_contexts.get(ref, [])
        unresolved_contexts[ref] = rows[:50]
        unresolved_summary[ref] = {
            "context_count": len(rows),
            "gmts": sorted({r["gmt"] for r in rows if r.get("gmt")})[:50],
            "materials": sorted({r["material"] for r in rows
                                 if r.get("material")})[:50],
            "shaders": sorted({r["shader"] for r in rows
                               if r.get("shader")})[:50],
            "matched_strings": sorted({r["string"] for r in rows
                                       if r.get("string")})[:50],
        }
    report["unresolved_ref_contexts"] = unresolved_contexts
    report["unresolved_ref_context_summary"] = unresolved_summary

    entries = [mas_tool.Entry(name=n, offset=0, size=len(d), zsize=0, data=d)
               for n, d in files.values()]
    archive = dst / f"{name}.gtr"
    mas_tool.write_archive(archive, entries, mas_type=0)
    report["archive_members"] = len(entries)

    # Config files: copy everything except HAT and meshes/textures, adding
    # GTR2-only keys/blocks from a same-format target template where known.
    templates = _find_gtr2_templates()
    for path in sorted(src.iterdir()):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        if suffix in _IMAGE_EXT or suffix in (".gmt", ".hat"):
            continue
        data = _read_config_bytes(path.read_bytes())
        if suffix == ".trk":
            text, shortened = _shorten_trk_instances(_rewrite_trk(data, name))
            report["shortened_instances"] += shortened
            data = text.encode("latin-1")
        elif suffix in (".gdb", ".aiw", ".ani") and suffix in templates:
            import gtl_to_gtr2 as gtl
            adapter = {".gdb": gtl.adapt_gdb_from_template,
                       ".aiw": gtl.adapt_aiw_from_template,
                       ".ani": gtl.adapt_ani_from_template}[suffix]
            try:
                data, change = adapter(data, templates[suffix])
                report["adapted"][suffix] = change
            except Exception as exc:
                report["adapted"][suffix] = {"error": str(exc)}
            if suffix == ".aiw":
                data, declared = _clamp_aiw_garagespots(data)
                if declared is not None:
                    report["clamped_garagespots"] += 1
        (dst / path.name).write_bytes(data)
        if suffix == ".ani":
            report["animations"] += 1

    if generate_hat or hat_dry_run:
        report["hat_generated"] = _generate_hats(src, dst, hat_template,
                                                 dry_run=hat_dry_run)

    return report


def _clamp_aiw_garagespots(data: bytes) -> tuple[bytes, int | None]:
    """Clamp ``garagespots`` to GTR2's per-team garage slots (1..3).

    GTR2/GTL/rF1/GSC/SCE/AMS AIWs in the local corpora all report 3, with
    ``GarPos`` indices 0..2. Race07 sources sometimes write the number of teams
    (6..40) instead; GTR2 may abort on load. The actual slot count is derived
    from the highest ``GarPos`` index when present, capped at 3.
    """
    text = data.decode("latin-1")
    match = re.search(r"(?im)^(\s*garagespots\s*=\s*)(\d+)", text)
    if match is None:
        return data, None
    declared = int(match.group(2))
    positions = [int(value) for value in
                 re.findall(r"(?i)GarPos\s*=\s*\(\s*(\d+)\s*,", text)]
    actual = min(3, max(1, max(positions) + 1 if positions else 3))
    if declared == actual:
        return data, None
    text = (text[:match.start(2)] + str(actual) +
            text[match.end(2):])
    return text.encode("latin-1"), declared


def _shorten_trk_instances(text: str) -> tuple[str, int]:
    """Keep ``Instance=`` names within GTR2's 31-character buffer.

    All 26,944 GTR2 stock instance names are ≤25 chars; Race07 sources reach
    48. Overlong names are shortened deterministically to 23 chars + '_' + a
    7-char digest, preserving uniqueness without changing short names.
    """
    changed = 0

    def replace(match: re.Match) -> str:
        nonlocal changed
        name = match.group(2)
        if len(name) <= 31:
            return match.group(0)
        digest = hashlib.sha1(name.encode("latin-1")).hexdigest()[:7]
        changed += 1
        return match.group(1) + name[:23] + "_" + digest

    return re.sub(r"(?im)^(\s*Instance\s*=\s*)(\S+)", replace, text), changed


def _image_ref_is_bounded(raw: bytes, token: bytes) -> bool:
    """True when *token* appears in *raw* as a whole filename, not mid-token.

    ``gmt_format`` extracts printable runs from fixed-size binary fields; when a
    material/stage boundary splits a texture name, the suffix can be extracted as
    a separate string (e.g. ``GENERAL_S.DDS`` split into ``GENERAL`` +
    ``_S.DDS``). Accept a ref only if some raw occurrence is not preceded or
    followed by a filename character.
    """
    word = set(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_.-\\")
    haystack = raw.lower()
    needle = token.lower()
    start = 0
    while True:
        i = haystack.find(needle, start)
        if i < 0:
            return False
        before_ok = i == 0 or raw[i - 1] not in word
        end = i + len(token)
        after_ok = end >= len(raw) or raw[end] not in word
        if before_ok and after_ok:
            return True
        start = i + 1


def _collect_texture_refs(data: bytes, name: str, out: set[str],
                          materials: set[str] | None = None,
                          contexts: dict[str, list[dict]] | None = None,
                          source: str = "") -> int:
    """Collect image refs from GMT material/stage strings.

    Returns the number of split-boundary artifacts ignored (mid-token filename
    fragments produced by fixed-size field extraction). When *contexts* is
    given, records the GMT/material/shader/stage provenance for every accepted
    ref (deduplicated per material+stage+string).
    """
    try:
        g = parse_gmt(name, data=data)
    except Exception:
        return 0
    ignored = 0
    seen_ctx: dict[str, set[tuple]] = {}
    for mat in g.materials:
        if materials is not None and mat.name:
            materials.add(mat.name)
        try:
            shader = mat.shader
        except Exception:
            shader = None
        entries: list[tuple[int | None, str | None, str]] = []
        for s in mat.strings:
            entries.append((None, None, s))
        for si, stage in enumerate(mat.stages):
            sname = getattr(stage, "name", "") or None
            for s in getattr(stage, "strings", []) or []:
                entries.append((si, sname, s))
        for si, sname, s in entries:
            for tok in _IMAGE_RE.findall(s):
                ref = tok.strip().replace("\\", "/").split("/")[-1].lower()
                if not _image_ref_is_bounded(data, tok.encode("latin-1", "ignore")):
                    ignored += 1
                    continue
                out.add(ref)
                if contexts is not None:
                    key = (name.lower(), mat.name, shader, si, sname, ref)
                    seen = seen_ctx.setdefault(ref, set())
                    if key in seen:
                        continue
                    seen.add(key)
                    rec = {
                        "gmt": name, "material": mat.name,
                        "shader": shader, "stage_index": si,
                        "stage": sname, "string": s,
                    }
                    if source:
                        rec["source"] = source
                    contexts.setdefault(ref, []).append(rec)
    return ignored


def _search_dirs(src: Path) -> list[Path]:
    """Resolve a Race07 TRK's SearchPath entries to real directories."""
    trks = sorted(src.glob("*.trk"))
    if not trks:
        return []
    text = _read_config_bytes(trks[0].read_bytes()).decode("latin-1")
    raw = re.findall(r"^SearchPath=(.+)$", text, re.I | re.M)
    game_data = src.parent.parent  # .../GameData
    dirs = []
    for entry in raw:
        parts = [p for p in Path(entry.strip().replace("\\", "/")).parts
                 if p and p.upper() != "GAMEDATA"]
        cur = game_data
        for part in parts:
            try:
                matches = [x for x in cur.iterdir() if x.name.lower() == part.lower()]
            except OSError:
                matches = []
            if not matches:
                cur = None
                break
            cur = matches[0]
        if cur is not None and cur.is_dir() and cur not in dirs:
            dirs.append(cur)
    return dirs


def _stem(name: str) -> str:
    """Extension-insensitive key matching SimBin's texture lookup."""
    key = str(name).replace("\\", "/").split("/")[-1].lower()
    return key.rsplit(".", 1)[0] if "." in key else key


def _index_gmt_files(dirs: list[Path]) -> dict[str, Path]:
    """Basename -> first .gmt under the given directories (declaration order)."""
    index: dict[str, Path] = {}
    for d in dirs:
        for path in d.rglob("*"):
            if path.is_file() and path.suffix.lower() == ".gmt":
                index.setdefault(path.name.lower(), path)
    return index


def _index_image_files(dirs: list[Path]) -> dict[str, Path]:
    index: dict[str, Path] = {}
    for d in dirs:
        for path in d.rglob("*"):
            if path.is_file() and path.suffix.lower() in _IMAGE_EXT:
                index.setdefault(path.name.lower(), path)
    return index


def _index_image_stems(dirs: list[Path]) -> dict[str, list[Path]]:
    """Stem -> candidate files within the track's own SearchPath directories."""
    index: dict[str, list[Path]] = {}
    for d in dirs:
        for path in d.rglob("*"):
            if path.is_file() and path.suffix.lower() in _IMAGE_EXT:
                index.setdefault(_stem(path.name), []).append(path)
    return index


def _unique_stem_payload(paths: list[Path]) -> tuple[Path, bytes] | None:
    """Return the sole payload among candidates, or None if absent/ambiguous."""
    by_digest: dict[str, tuple[Path, bytes]] = {}
    for path in paths:
        try:
            payload = _decrypt_jca(path.read_bytes())
        except OSError:
            continue
        by_digest.setdefault(hashlib.sha256(payload).hexdigest(), (path, payload))
    if len(by_digest) != 1:
        return None
    return next(iter(by_digest.values()))


def _find_gtr2_templates() -> dict[str, bytes]:
    """Find one GTR2 config of each adapted suffix for key/block addition."""
    root = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
    found: dict[str, bytes] = {}
    if not root.is_dir():
        return found
    for suffix in (".gdb", ".aiw", ".ani"):
        for path in sorted(root.rglob("*" + suffix)):
            if path.is_file():
                found[suffix] = path.read_bytes()
                break
    return found


def _index_corpus_images(src: Path) -> dict[str, list[Path]]:
    """Index image basenames across all Race07 locations (fallback resolver)."""
    root = src.parent.parent
    index: dict[str, list[Path]] = {}
    for path in root.rglob("*"):
        if path.is_file() and path.suffix.lower() in _IMAGE_EXT:
            index.setdefault(path.name.lower(), []).append(path)
    return index


def _target_index():
    """Lazily build (and reuse) an index of the target game's archives."""
    global _TARGET_INDEX
    if _TARGET_INDEX is None:
        from corpus_assets import AssetIndex
        root = CORPUS_ROOT / "GTR2Steam" / "GameData"
        if not root.is_dir():
            return None
        _TARGET_INDEX = AssetIndex([root], archives=True,
                                   suffixes=_IMAGE_EXT,
                                   decrypt=_decrypt_jca)
    return _TARGET_INDEX


def _find_gtr2_gmt_template() -> bytes | None:
    """Return any GTR2 GMT from a target-format archive, for material fields."""
    root = CORPUS_ROOT / "GTR2Steam" / "GameData"
    if not root.is_dir():
        return None
    for archive in sorted(root.rglob("*.gtr")):
        try:
            _mtype, entries = mas_tool.read_archive(archive)
        except Exception:
            continue
        for entry in entries:
            if entry.name.lower().endswith(".gmt") and entry.data:
                return entry.data
    return None


def _gtr2_hat_corpus() -> Path | None:
    """Return GTR2's stock HAT directory, the only target-legitimate HAT source."""
    dedicated = (CORPUS_ROOT / "GTR2Steam"
                 / "GameData" / "Locations" / "HAT_Dedicated")
    return dedicated if dedicated.is_dir() else None


def _generate_hats(src: str | Path, dst: str | Path,
                   template_path: str | Path | None = None,
                   dry_run: bool = False) -> list[dict]:
    """Generate GTR2 HATs for converted AIWs from same-layout stock templates.

    Opt-in (``convert_track(..., generate_hat=True)``). For every converted
    ``.aiw`` whose source folder has a same-stem ``.hat``, identify the source
    layout against GTR2's stock HATs (or use an explicit template), generate a
    new payload from the converted AIW waypoints, validate it, and write it to
    ``<target parent>/HAT_Dedicated/<aiw stem>.hat``. Stock GTR2 names every HAT
    after its TRK stem (34/34), so the converted TRK and HAT stay paired.

    Heights are fitted to the template's record table by
    :func:`media_tool.generate_hat_from_aiw`; the AIW samples cover only the
    racing line, so this is structurally valid but not a full terrain model.
    Nothing is written for layouts without a same-signature GTR2 reference.
    """
    import gzip

    import media_tool as mt

    source = Path(src)
    target = Path(dst)
    source_hats = {p.stem.lower(): p for p in source.rglob("*.hat") if p.is_file()}
    aiws = sorted(p for p in target.iterdir()
                  if p.is_file() and p.suffix.lower() == ".aiw")
    corpus = _gtr2_hat_corpus()
    explicit = Path(template_path) if template_path is not None else None
    results: list[dict] = []
    for aiw in aiws:
        entry: dict = {"aiw": aiw.name, "hat": aiw.stem + ".hat"}
        source_hat = source_hats.get(aiw.stem.lower())
        if source_hat is None:
            entry["skipped"] = "no same-stem source .hat"
            results.append(entry)
            continue
        source_payload = mt.hat_decompress(source_hat)
        if source_payload is None:
            entry["skipped"] = "source .hat is not a gzip container"
            results.append(entry)
            continue
        candidates = [explicit] if explicit is not None else None
        if candidates is None:
            if corpus is None:
                entry["skipped"] = "GTR2 HAT corpus not present"
                results.append(entry)
                continue
            identified = mt.identify_hat_layout(source_hat, corpus)
            candidates = [Path(match) for match in identified.get("matches", [])]
        if not candidates:
            entry["skipped"] = "layout has no GTR2 reference HAT"
            results.append(entry)
            continue
        template = None
        template_used = None
        for candidate in candidates:
            loaded = mt.hat_decompress(candidate)
            if loaded is None:
                continue
            if (mt.hat_layout_signature(loaded[0])
                    != mt.hat_layout_signature(source_payload[0])):
                continue
            template, template_used = loaded[0], candidate
            break
        if template is None:
            entry["skipped"] = ("template layout differs from the source .hat"
                                if explicit is not None else
                                "no readable same-layout GTR2 HAT")
            results.append(entry)
            continue
        payload = mt.generate_hat_from_aiw(template, aiw)
        if payload is None:
            entry["error"] = "generator returned no payload"
            results.append(entry)
            continue
        problems = mt.validate_hat(payload)
        stats = mt.hat_triangle_stats(payload)
        overlap = mt.hat_height_match(payload, template)
        residual = mt.hat_nearest_height_error(payload, template)
        entry.update({
            "template": str(template_used),
            "records": mt.hat_declared_counts(payload)[2] if mt.hat_declared_counts(payload) else 0,
            "leaves": stats["leaves"] if stats else 0,
            "validation": problems,
            "positional_match_rate": overlap["match_rate"] if overlap else 0.0,
            "nearest_height_error": residual,
        })
        if problems:
            entry["error"] = "generated HAT failed validation"
            results.append(entry)
            continue
        out_dir = target.parent / "HAT_Dedicated"
        out_path = out_dir / (aiw.stem + ".hat")
        entry["path"] = str(out_path)
        if not dry_run:
            out_dir.mkdir(exist_ok=True)
            out_path.write_bytes(gzip.compress(payload, mtime=0))
        else:
            entry["dry_run"] = True
        results.append(entry)
    return results


_SKY_PLACEHOLDER_TOKENS = ("sky", "cloud", "star", "skybox")


def _stock_sibling_has_larger(name: str, basename: str,
                              min_size: int) -> bool:
    """True if a stock sibling MAS carries a same-basename member
    larger than ``min_size`` (the placeholder-shadowing case).

    Stock tracks ship detailed sky textures (e.g. 1024x128 DXT5,
    174,992 B) under the same member name as a tiny Race07
    placeholder (e.g. 8x8 DXT5, 240 B). The converted MAS is
    declared first in the .trk, so its member shadows the stock
    one -> white sky in-client. Skipping the placeholder lets the
    stock member win. Client-verified empirically on Brno
    (docs/current-mission.md WS1).
    """
    import mas_tool
    for mas in _stock_sibling_masfiles(name):
        # Resolve the stock archive path under the target corpus.
        loc_root = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
        cand_dirs = [d for d in loc_root.iterdir()
                     if d.is_dir() and d.name.lower() == name.lower()]
        # Shared stock archives (Skies_Central etc.) live under shared/.
        cand_dirs.append(loc_root / "shared")
        for d in cand_dirs:
            p = d / mas
            if not p.is_file():
                continue
            try:
                _mtype, entries = mas_tool.read_archive(p)
            except Exception:
                continue
            for e in entries:
                if e.name.lower() == basename.lower() and len(e.data) > min_size:
                    return True
    return False


def _stock_sibling_masfiles(name: str) -> list[str]:
    """Stock MAS archives to declare alongside the converted archive.

    Stock tracks declare several MAS archives (shared skies/teammaps
    plus per-location LowTex/map variants); the client's CUBE
    generation registers materials/textures from every declared MAS,
    and converted tracks omitting them can fail registration for
    materials whose textures live in those stock archives
    (client-verified on converted Brno: FLAG_TOT). Declare the
    shared stock archives (always present in a GTR2 install) and
    same-named stock location archives found in the target corpus,
    excluding the converted archive's own name (declared separately).
    """
    out: list[str] = []
    shared = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations" / "shared"
    try:
        shared_names = {p.name.lower(): p.name for p in shared.iterdir()
                        if p.is_file()}
    except OSError:
        shared_names = {}
    for cand in ("Skies_Central.gtr", "TeamMaps2.GTR"):
        if cand.lower() in shared_names:
            out.append(shared_names[cand.lower()])
    loc_root = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
    try:
        loc_dirs = [p for p in loc_root.iterdir()
                    if p.is_dir() and p.name.lower() == name.lower()]
    except OSError:
        loc_dirs = []
    for d in loc_dirs:
        try:
            files = sorted(d.iterdir())
        except OSError:
            continue
        for p in files:
            if (p.is_file() and p.suffix.lower() == ".gtr"
                    and p.name.lower() != f"{name}.gtr".lower()
                    and p.name not in out):
                out.append(p.name)
    return out


def _rewrite_trk(data: bytes, name: str) -> str:
    """Replace search paths with the converted track's archive locations."""
    text = data.decode("latin-1")
    lines = []
    for line in text.splitlines(keepends=True):
        stripped = line.strip().upper()
        if stripped.startswith("SEARCHPATH=") or stripped.startswith("MASFILE="):
            continue
        lines.append(line)
    siblings = "".join(f"MASFile={m}\r\n" for m in _stock_sibling_masfiles(name))
    insert = (f"SearchPath=GAMEDATA\\LOCATIONS\\Shared\r\n"
              f"SearchPath=GAMEDATA\\LOCATIONS\\{name}\r\n"
              f"MASFile={name}.gtr\r\n"
              f"MASFile=Misc.gtr\r\n"
              f"{siblings}")
    if lines and lines[0].strip().upper() == "CUBEASF":
        lines.insert(1, insert)
    else:
        lines.insert(0, "CUBEASF\r\n" + insert)
    return "".join(lines)


def validate_output(target: str | Path) -> dict:
    """Structural validation of a converted tree (not runtime acceptance)."""
    import struct
    dst = Path(target)
    result = {"ok": True, "errors": [], "gmt_count": 0, "members": 0}
    archives = list(dst.glob("*.gtr"))
    if len(archives) != 1:
        result["ok"] = False
        result["errors"].append(f"expected one .gtr archive, found {len(archives)}")
        return result
    archive = archives[0]
    result["archive"] = archive.name
    mtype, entries = mas_tool.read_archive(archive)
    if mtype != 0:
        result["ok"] = False
        result["errors"].append(f"archive type {mtype} != 0")
    result["members"] = len(entries)
    isi = bytes.fromhex("c8cfd2d8ced8e6c3d6ded8bebba7bf90")
    for e in entries:
        if e.data and e.data[:4] == _JCA_MAGIC:
            result["ok"] = False
            result["errors"].append(f"encrypted member {e.name}")
        if not e.name.lower().endswith(".gmt") or not e.data:
            continue
        result["gmt_count"] += 1
        if len(e.data) < 0x174 or e.data[8:24] != isi:
            result["ok"] = False
            result["errors"].append(f"bad GMT magic {e.name}")
            continue
        count, first = struct.unpack_from("<II", e.data, 0x16C)
        if not (0 < count <= 256 and first >= 0x174 and first + count * 108 <= len(e.data)):
            result["ok"] = False
            result["errors"].append(f"bad GMT mesh table {e.name}")
    for p in dst.iterdir():
        if p.is_file() and p.suffix.lower() != ".gtr" and p.read_bytes()[:4] == _JCA_MAGIC:
            result["ok"] = False
            result["errors"].append(f"encrypted config {p.name}")
    trks = list(dst.glob("*.trk"))
    if trks:
        text = trks[0].read_bytes().decode("latin-1")
        if f"MASFile={archive.name}" not in text:
            result["ok"] = False
            result["errors"].append(f"TRK does not reference {archive.name}")
    return result


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source")
    ap.add_argument("target")
    ap.add_argument("--generate-hat", action="store_true",
                    help="generate GTR2 HATs from converted AIWs using a "
                         "same-layout stock HAT (opt-in)")
    ap.add_argument("--hat-template", metavar="HAT",
                    help="explicit same-layout GTR2 .hat instead of matching "
                         "the source layout against GTR2's HAT_Dedicated")
    ap.add_argument("--hat-dry-run", action="store_true",
                    help="plan HAT generation (report generate/skip reasons) "
                         "without writing HAT files")
    args = ap.parse_args(argv)
    print(convert_track(args.source, args.target,
                        generate_hat=args.generate_hat,
                        hat_template=args.hat_template,
                        hat_dry_run=args.hat_dry_run))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
