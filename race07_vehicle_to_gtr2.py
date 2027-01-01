#!/usr/bin/env python3
"""Convert a Race07 car directory into a GTR2 car tree.

Race07 cars ship loose meshes/textures and ``.car`` stubs that ``include`` a
shared ``.inccar``; GTR2 expects a ``.cas`` with ``MASFile=`` archives and
standalone ``.car`` files. This converter decrypts JCA-wrapped configs and
textures, expands the includes, applies the existing GTR2 config adapters,
packages meshes/textures into one type-0 ``.gtr`` archive, and adds the archive
reference to the ``.cas``.

This is structural conversion, not in-game acceptance.
"""
from __future__ import annotations
from corpus_paths import CORPUS_ROOT

import argparse
import hashlib
import re
import struct
from pathlib import Path

import mas_tool
import gmt_format
from gmt_format import parse_gmt

_IMAGE_EXT = (".dds", ".tga", ".bmp", ".jpg")
_JCA_MAGIC = b"\x0f\xb1\xff\xff"


def _decrypt(data: bytes) -> bytes:
    if data.startswith(b"//[[gM") and data[6:7] != b"a":
        import isi_gm_crypt
        name = isi_gm_crypt.detect_keynum(data)
        if name is not None:
            dec = isi_gm_crypt.decrypt_gm_file(
                data, isi_gm_crypt.GM_KEYNUMS[name])
            if dec is not None and isi_gm_crypt.printability(dec) > 0.9:
                return dec
    if data[:4] != _JCA_MAGIC:
        return data
    import jca_crypt
    import media_tool
    try:
        out = jca_crypt.decrypt_bytes(data, None)
        if media_tool._looks_like_media(out) or media_tool._looks_like_text_config(out):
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


_STAGE_NAME_FIXES = ((b"L0NOLIGHTINGT0", b"L0NOLIGHTING"),
                     (b"L2CMAPSPECMAPFRESNELT0",
                      b"L2CMAPSPECMAPADDGRAYSCALEREFLECTT0"))


def _fix_gmt_stage_names(data: bytes) -> bytes:
    """Rename Race07-only stage names absent from stock GTR2 GMTs.

    Stock GTR2 GMTs use L0NOLIGHTING; Race07-authored materials carry
    L0NOLIGHTINGT0, which the client rejects ("Error loading global
    material"). Stage names live in 64-byte zero-padded fields.
    """
    for old, new in _STAGE_NAME_FIXES:
        out = bytearray(data)
        start = 0
        while True:
            i = out.find(old, start)
            if i < 0:
                break
            if i + 64 <= len(out) and not any(out[i + len(old):i + 64]):
                out[i:i + 64] = new.ljust(64, b"\0")
            start = i + 1
        data = bytes(out)
    return data


_TEXTURE_NAME_RE = re.compile(
    rb"[A-Za-z0-9_]+\.(?:DDS|TGA|BMP)\x00"
    rb"|[A-Za-z0-9_]+\x00[0-9]\.(?:DDS|TGA|BMP)\x00", re.I)

# Texture-name fields split as BASE\0DIGIT.EXT (or BASE.EXT): the client
# loader resolves these by constructing candidate file names (exact
# concatenation, "%02d" counter forms, and "00"/"01"/"02" suffixes).
_TEXTURE_FIELD_RE = re.compile(
    rb"([A-Za-z0-9_]+)(?:\.([A-Za-z0-9]+)|\x00([0-9])\.([A-Za-z0-9]+))\x00",
    re.I)


def _join_split_texture_fields(data: bytes) -> bytes:
    """Join split texture-name fields (``BASE\\0DIGIT.EXT``) in place.

    Race07 GMTs split some texture names across a NUL inside their
    64-byte name fields. Two loader behaviors exist: split fields in
    standard texture records (params signature 0x20014/6, or 0/1) are
    reconstructed by the loader's "%02d" counter construction and load
    as split, while split fields in the alternate record family
    (params signature 24/0xFFFFFFFF at name+64, e.g. LOLA_BACKFIRE's
    BFA3) are read as the bare pre-NUL name and fail the whole material
    ("Error loading global material", client-verified). Only the
    alternate family is joined here. The joined form is
    length-preserving: the inner NUL is removed and the field's zero
    padding absorbs the shift. Only fields whose padding after the
    match (to 64 bytes from the match start) is all zero are joined,
    so mesh-data coincidences are never rewritten.
    """
    out = bytearray(data)
    for m in _TEXTURE_FIELD_RE.finditer(bytes(out)):
        if not m.group(3):
            continue
        i = m.start()
        joined = m.group(1) + m.group(3) + b"." + m.group(4)
        if i + 72 > len(out) or len(joined) + 1 > 64:
            continue
        if struct.unpack_from("<II", out, i + 64) != (24, 0xFFFFFFFF):
            continue
        if any(out[m.end():i + 64]):
            continue
        out[i:i + 64] = joined.ljust(64, b"\0")
    return bytes(out)


def _fix_gmt_texture_params(data: bytes) -> bytes:
    """Normalize texture-record gate word 6 -> 3 (client-verified).

    Texture records carry params[2]=gate/template word and params[3]=
    following-blob count (the loader reads count*4 blob bytes when the
    gate word is > 1). Race07 records use gate 6 where stock GTR2 GMTs
    use 3 (blob present) or 1 (no blob); the material loader rejects
    gate-6 records ("Error loading global material"). Only the gate
    word at name+72 is patched; the blob count at name+76 must stay
    untouched or the stream desyncs and the loader throws bad_alloc
    downstream. Records are located by their 64-byte name fields
    (sometimes split as BASE\\0DIGIT.EXT).

    The alternate record family (params signature 24/0xFFFFFFFF, e.g.
    headlight/brakelight/backfire glow materials) carries gate words
    2 or 16; the loader rejects those records the same way. They are
    normalized to gate 1 (client-verified: HEADLIGHT_BMW_320SI and
    LOLA_BACKFIRE load after the patch, with split names joined per
    :func:`_join_split_texture_fields`).
    """
    out = bytearray(data)
    for m in _TEXTURE_NAME_RE.finditer(bytes(out)):
        i = m.start()
        if i + 80 > len(out):
            continue
        # Require a texture-record signature (params[0]=0x20014,
        # params[1]=6 for the standard family; 24/0xFFFFFFFF for the
        # alternate family) so mesh-data coincidences are never patched.
        sig0, sig1, a, b = struct.unpack_from("<IIII", out, i + 64)
        if sig0 == 0x20014 and sig1 == 6 and a == 6:
            struct.pack_into("<I", out, i + 72, 3)
        elif sig0 == 24 and sig1 == 0xFFFFFFFF and a != 1:
            struct.pack_into("<I", out, i + 72, 1)
    return bytes(out)


def _cas_search_dirs(src: Path, text: str) -> list[Path]:
    """Resolve a `.cas` SearchPath list in declaration order.

    Variant teams (SEAT/Chevrolet 2008, Zonda GT, STCC/WTCC/Extreme series)
    ship configs but many meshes live in shared series folders; their `.cas`
    declares where the engine must find them, e.g.
    ``GAMEDATA\\Teams\\WTCC_2007\\SEAT Leon Teams`` or
    ``<VEHDIR>WTCC_2007\\BMW 320si Teams``. In Race07/SimBin CAS files
    ``<VEHDIR>`` is the GameData/Teams root (not the parent of a nested
    series model root), so locate the real GameData ancestor instead of
    assuming ``src.parent.parent``.
    """
    cur_gd = src
    while cur_gd.parent != cur_gd and cur_gd.name.lower() != "gamedata":
        cur_gd = cur_gd.parent
    game_data = cur_gd if cur_gd.name.lower() == "gamedata" else src.parent.parent
    teams_root = game_data / "Teams"
    if not teams_root.is_dir():
        teams_root = src.parent
    dirs: list[Path] = []
    for raw in re.findall(r"^\s*SearchPath=(.+)$", text, re.I | re.M):
        parts = [p for p in raw.strip().replace("\\", "/").split("/") if p]
        if not parts:
            continue
        first = parts[0]
        upper = first.upper()
        cur = None
        for token, base in (("<TEAMDIR>", src), ("<VEHDIR>", teams_root),
                            ("GAMEDATA", game_data)):
            if upper.startswith(token):
                cur = base
                remainder = first[len(token):].strip("/\\")
                parts = ([remainder] if remainder else []) + parts[1:]
                break
        if cur is None:
            continue
        for part in parts:
            if part in (".", ""):
                continue
            if part == "..":
                cur = cur.parent
                continue
            try:
                matches = [x for x in cur.iterdir()
                           if x.name.lower() == part.lower()]
            except OSError:
                matches = []
            if not matches:
                cur = None
                break
            cur = matches[0]
        if cur is not None and cur.is_dir() and cur not in dirs:
            dirs.append(cur)
    return dirs


def _index_search_dirs(dirs: list[Path]) -> dict[str, Path]:
    """Direct files only: the engine does not recurse into SearchPath dirs."""
    index: dict[str, Path] = {}
    for directory in dirs:
        try:
            for path in directory.iterdir():
                if path.is_file():
                    index.setdefault(path.name.lower(), path)
        except OSError:
            continue
    return index


def _space_texture_search_dirs(cas_dirs: list[list[Path]]) -> list[Path]:
    """Only one CAS can safely supply package-wide space-name lookups."""
    return cas_dirs[0] if len(cas_dirs) == 1 else []


def _active_mesh_refs(text: str) -> list[str]:
    """MeshFile basenames from active (non-commented) CAS lines only.

    Race07 `.cas` files keep disabled parts behind `//` comments; scanning raw
    text reported them as missing dependencies (19/19 Amazon and 22/22 Mini
    unresolved refs in the whole-game batch). Block comments are handled too.
    """
    refs: list[str] = []
    in_block = False
    for line in text.splitlines():
        stripped = line.strip()
        if in_block:
            if "*/" in stripped:
                in_block = False
            continue
        if stripped.startswith("//"):
            continue
        if stripped.startswith("/*"):
            if "*/" not in stripped:
                in_block = True
            continue
        refs.extend(re.findall(r"MeshFile\s*=\s*([^\s]+)", line, re.I))
    return refs


def _archive_suffix_alias(archive_entries: dict[str, tuple[str, bytes]],
                          low: str) -> bytes | None:
    """Data of the unique archived image whose name ends ``_<low>``.

    Car-dir loose images are often prefixed with the car name/number
    (``2002_Windows_D.dds``) while materials reference the bare name
    (``WINDOWS_D.DDS``); the prefixed copy is already archived under
    its own name, so alias it under the bare name. Returns ``None``
    unless exactly one archived entry matches.
    """
    suffix = "_" + low
    matches = [data for key, (_name, data) in archive_entries.items()
               if key.endswith(suffix)]
    return matches[0] if len(matches) == 1 else None


_WHEEL_LOOSE_TOKENS = ("wheel", "center", "lid", "brakedisc", "spindle")


def _emit_loose_wheel_copies(dst: Path,
                             archive_entries: dict[str, tuple[str, bytes]],
                             report: dict) -> None:
    """Write loose copies of wheel-assembly GMTs and their textures.

    The pit-crew loader runs before the car's MAS is registered in
    its file search, so it can only open wheel GMTs/textures that
    exist as loose files beside the .cas; without them its loads
    fail (`Pit-crew mesh error` in trace) and the fuel-controller
    matrix copy later dereferences null when the car reaches its
    pit box (client-verified on the converted BMW 320si: pit-in
    crashes at box approach without loose copies, stops cleanly
    with them; stock cars are unaffected because their MAS files
    are pre-registered). Emit the wheel-family GMTs (post-fix
    archive bytes) plus every texture their materials reference
    (exact, constructed, and archived prefixed forms) into the car
    dir and each subdir holding a .cas (the pit-crew search is
    relative to the resolved .cas; converter output places .cas at
    the root — root-only verified client-side 2026-12-09).
    """
    gmts = [(name, data) for name, data in archive_entries.values()
            if name.lower().endswith(".gmt")
            and any(tok in name.lower() for tok in _WHEEL_LOOSE_TOKENS)]
    if not gmts:
        report["loose_wheel_copies"] = 0
        return
    wanted: dict[str, bytes] = {name: data for name, data in gmts}
    for _name, data in gmts:
        cands: set[str] = set()
        try:
            gmt = parse_gmt(_name, data=data)
        except Exception:
            gmt = None
        if gmt is not None:
            for mat in gmt.materials:
                for tex in mat.strings:
                    if (tex.lower().endswith(_IMAGE_EXT)
                            and len(tex.rsplit(".", 1)[0]) >= 3):
                        cands.add(tex.lower())
        for m in _TEXTURE_FIELD_RE.finditer(data):
            base = m.group(1).decode("latin-1")
            ext = (m.group(2) or m.group(4)).decode("latin-1").lower()
            if "." + ext not in _IMAGE_EXT:
                continue
            forms = [f"{base}.{ext}", f"{base}00.{ext}",
                     f"{base}01.{ext}", f"{base}02.{ext}"]
            if m.group(3):
                frag = m.group(3).decode("latin-1")
                forms += [f"{base}{frag}.{ext}", f"{base}{int(frag):02d}.{ext}"]
            cands.update(f.lower() for f in forms)
        for cand in cands:
            entry = archive_entries.get(cand)
            if entry is not None:
                wanted[entry[0]] = entry[1]
                continue
            suffix = "_" + cand
            hits = [(n, d) for k, (n, d) in archive_entries.items()
                    if k.endswith(suffix)]
            if len(hits) == 1:
                wanted[hits[0][0]] = hits[0][1]
    dirs = [dst]
    try:
        children = sorted(dst.iterdir())
    except OSError:
        children = []
    for child in children:
        if not child.is_dir():
            continue
        try:
            if any(p.is_file() and p.suffix.lower() == ".cas"
                   for p in child.iterdir()):
                dirs.append(child)
        except OSError:
            continue
    written = 0
    for d in dirs:
        for name, data in wanted.items():
            _write(d / name, data)
            written += 1
    report["loose_wheel_copies"] = written


def _archive_image_lookup(archive_entries: dict[str, tuple[str, bytes]],
                          low: str, *, constructed: bool = False
                          ) -> tuple[str, bytes] | None:
    """Find an already-archived image by exact name or unique same-stem ext.

    Images from loose/overlay/embedded SourceVFS entries are already in
    ``archive_entries``; this makes material resolution see them even when a
    material names ``TEX.TGA`` while the VFS supplied ``TEX.DDS``.
    """
    entry = archive_entries.get(low)
    if entry is not None and Path(entry[0]).suffix.lower() in _IMAGE_EXT:
        return entry
    stem = low.rsplit(".", 1)[0]
    if constructed:
        want = re.compile(r"^\d{5}_" + re.escape(low) + r"$")
        for key, entry in archive_entries.items():
            if want.match(key) and Path(entry[0]).suffix.lower() in _IMAGE_EXT:
                return entry
    matches = []
    for key, entry in archive_entries.items():
        name = entry[0]
        if (Path(name).suffix.lower() in _IMAGE_EXT
                and Path(name).stem.lower() == stem):
            matches.append((key, entry))
    if len(matches) == 1:
        return matches[0][1]
    return None


def _resolve_material_textures(src: Path,
                               archive_entries: dict[str, tuple[str, bytes]],
                               search_indexes: list[dict[str, Path]],
                               report: dict, vfs=None,
                               space_search_dirs: list[Path] | None = None) -> None:
    """Add textures referenced by packaged GMT materials but not yet archived.

    Shared meshes resolved from cas SearchPaths (and corpus fallbacks) bring
    materials whose textures live in those shared folders; previously only
    loose car-dir images were packaged, so client loads failed on missing
    global materials. Resolution falls back to same-stem image extensions
    (e.g. a material naming DRIVER_BODY.TGA satisfied by DRIVER_BODY.DDS).
    """
    have = set(archive_entries)
    missing: dict[str, str] = {}
    spaced: dict[str, str] = {}
    for name, data in list(archive_entries.values()):
        if not name.lower().endswith(".gmt"):
            continue
        try:
            gmt = parse_gmt(name, data=data)
        except Exception:
            continue
        for mat in gmt.materials:
            for record in gmt_format.material_texture_records(mat):
                tex = record["name"]
                low = tex.lower()
                if (" " in tex and low.endswith(_IMAGE_EXT)
                        and Path(tex).name == tex and "/" not in tex
                        and "\\" not in tex and low not in have):
                    spaced.setdefault(low, tex)
            for tex in mat.strings:
                low = tex.lower()
                if " " in tex:
                    continue  # handled only through active material records
                if not low.endswith(_IMAGE_EXT):
                    continue
                stem = low.rsplit(".", 1)[0]
                if len(stem) < 3 or stem.isdigit():
                    continue  # fragment of an inherited name field, not a file
                if low not in have:
                    missing.setdefault(low, tex)
    # For space-containing names, accept only an exact, unique candidate
    # in the declared CAS search directories. Never use a corpus fallback or
    # suffix alias: neither proves the selected consumer can access it.
    for low, tex in sorted(spaced.items()):
        candidates = []
        unreadable = False
        for directory in space_search_dirs or []:
            try:
                candidates.extend(p for p in directory.iterdir()
                                  if p.is_file() and p.name.lower() == low)
            except OSError:
                unreadable = True
        candidates = list(dict.fromkeys(p.resolve() for p in candidates))
        if unreadable or len(candidates) != 1:
            report["unresolved_textures"].append(tex)
            continue
        data = _decrypt(candidates[0].read_bytes())
        _add_archive(archive_entries, tex, data, report)
        have.add(low)
        report["resolved_textures"].append({"ref": tex, "source": str(candidates[0])})
    corpus_index = None
    for low in sorted(missing):
        tex = missing[low]
        found_path = None
        data = None
        source = None
        archived = _archive_image_lookup(archive_entries, low)
        if archived is not None:
            data = archived[1]
            source = f"archive-stem:{archived[0]}"
        if data is None:
            for index in search_indexes:
                found_path = index.get(low)
                if found_path is not None:
                    break
        if data is None and found_path is None:
            stem = low.rsplit(".", 1)[0]
            for index in search_indexes:
                for ext in _IMAGE_EXT:
                    found_path = index.get(stem + ext)
                    if found_path is not None:
                        break
                if found_path is not None:
                    break
        if data is None and found_path is not None:
            data = _decrypt(found_path.read_bytes())
            source = str(found_path)
        if data is None and vfs is not None:
            entry, _info = vfs.lookup(low)
            if entry is not None:
                data = _decrypt(entry.read())
                source = (str(entry.path) if entry.path is not None
                          else entry.provenance)
        if data is None:
            if corpus_index is None:
                from corpus_assets import AssetIndex
                try:
                    corpus_index = AssetIndex([src.parent.parent],
                                              suffixes=_IMAGE_EXT,
                                              decrypt=_decrypt)
                except Exception:
                    corpus_index = False
            if corpus_index:
                candidates = [low]
                stem = low.rsplit(".", 1)[0]
                candidates += [stem + ext for ext in _IMAGE_EXT
                               if stem + ext != low]
                for candidate in candidates:
                    resolved = corpus_index.resolve(candidate,
                                                    local_dir=src,
                                                    allow_corpus=True)
                    if resolved.status == "unique":
                        data = resolved.data
                        source = str(resolved.path)
                        break
        if data is None:
            data = _archive_suffix_alias(archive_entries, low)
            if data is not None:
                source = "archive-alias"
        if data is None:
            report["unresolved_textures"].append(tex)
            continue
        _add_archive(archive_entries, tex, data, report)
        have.add(low)
        report["resolved_textures"].append({"ref": tex, "source": source})

    # Constructed texture names: GMT texture fields may carry only a
    # basename plus a one-digit fragment ("MOTEC_LED_RED\0" "1.BMP"),
    # which the parser pass above cannot see (no extension on the
    # basename). The client loader tries the concatenated name, the
    # "%02d" counter form, and "00"/"01"/"02" suffixed forms, and fails
    # the whole material ("Error loading global material") when none
    # exists in the archive. Pack every constructed candidate that
    # resolves from the cas SearchPaths or the corpus; unresolved
    # candidates stay silent (the loader may not need every form).
    constructed: dict[str, str] = {}
    frag_groups: list[list[str]] = []
    for name, data in list(archive_entries.values()):
        if not name.lower().endswith(".gmt"):
            continue
        for m in _TEXTURE_FIELD_RE.finditer(data):
            base = m.group(1).decode("latin-1")
            ext = (m.group(2) or m.group(4)).decode("latin-1").lower()
            if "." + ext not in _IMAGE_EXT:
                continue
            names = [f"{base}.{ext}", f"{base}00.{ext}",
                     f"{base}01.{ext}", f"{base}02.{ext}"]
            if m.group(3):
                frag = m.group(3).decode("latin-1")
                # Loader name forms for a split field: concatenated
                # ("BFA3.DDS"), "%02d" counter ("BFA03.DDS"), and the
                # bare basename ("BFA.DDS"). Corpus files exist under
                # only one of these conventions, so after resolution
                # every unresolved sibling form is aliased to a
                # resolved form's data (client-verified: the sandbox
                # working MAS carried exactly these alias copies).
                frag_groups.append([f"{base}{int(frag):02d}.{ext}",
                                    f"{base}{frag}.{ext}",
                                    f"{base}.{ext}"])
                names.append(f"{base}{frag}.{ext}")
                names.append(f"{base}{int(frag):02d}.{ext}")
            elif (m.group(2) and len(base) >= 3 and base[-1].isdigit()
                    and not base[-2].isdigit()):
                # Joined single-digit name ("BFA3.DDS" after the split
                # join above): corpus files live under the "%02d" form
                # ("BFA03.DDS") or the bare stem ("BFA.DDS"), so treat
                # the three forms as one alias group.
                stem = base[:-1]
                frag_groups.append([f"{stem}{int(base[-1]):02d}.{ext}",
                                    f"{base}.{ext}", f"{stem}.{ext}"])
                names.append(f"{stem}{int(base[-1]):02d}.{ext}")
                names.append(f"{stem}.{ext}")
            for cand in names:
                if cand.lower() not in have:
                    constructed.setdefault(cand.lower(), cand)
    for low in sorted(constructed):
        tex = constructed[low]
        found_path = None
        data = None
        source = None
        archived = _archive_image_lookup(archive_entries, low,
                                         constructed=True)
        if archived is not None:
            data = archived[1]
            source = f"archive-stem:{archived[0]}"
        if data is None:
            for index in search_indexes:
                found_path = index.get(low)
                if found_path is not None:
                    break
                want = re.compile(r"^\d{5}_" + re.escape(low) + r"$")
                for key, path in index.items():
                    if want.match(key):
                        found_path = path
                        break
                if found_path is not None:
                    break
        if data is None and found_path is None:
            stem = low.rsplit(".", 1)[0]
            for index in search_indexes:
                for ext in _IMAGE_EXT:
                    found_path = index.get(stem + ext)
                    if found_path is not None:
                        break
                if found_path is not None:
                    break
        if data is None and found_path is not None:
            data = _decrypt(found_path.read_bytes())
            source = str(found_path)
        if data is None and vfs is not None:
            entry, _info = vfs.lookup(low)
            if entry is not None:
                data = _decrypt(entry.read())
                source = (str(entry.path) if entry.path is not None
                          else entry.provenance)
        if data is None:
            if corpus_index is None:
                from corpus_assets import AssetIndex
                try:
                    corpus_index = AssetIndex([src.parent.parent],
                                              suffixes=_IMAGE_EXT,
                                              decrypt=_decrypt)
                except Exception:
                    corpus_index = False
            if corpus_index:
                candidates = [low]
                stem = low.rsplit(".", 1)[0]
                candidates += [stem + ext for ext in _IMAGE_EXT
                               if stem + ext != low]
                for candidate in candidates:
                    resolved = corpus_index.resolve(candidate,
                                                    local_dir=src,
                                                    allow_corpus=True)
                    if resolved.status == "unique":
                        data = resolved.data
                        source = str(resolved.path)
                        break
        if data is None:
            data = _archive_suffix_alias(archive_entries, low)
            if data is not None:
                source = "archive-alias"
        if data is None:
            continue
        _add_archive(archive_entries, tex, data, report)
        have.add(low)
        report["resolved_textures"].append(
            {"ref": tex, "source": source, "constructed": True})
    for forms in frag_groups:
        source_data = None
        for form in forms:  # %02d form preferred, then concat, then bare
            entry = archive_entries.get(form.lower())
            if entry is not None:
                source_data = entry[1]
                break
        if source_data is None:
            continue
        for form in forms:
            if form.lower() in archive_entries:
                continue
            _add_archive(archive_entries, form, source_data, report)
            report["resolved_textures"].append(
                {"ref": form, "source": "constructed-alias",
                 "constructed": True})
    report["unresolved_textures"] = [
        tex for tex in report.get("unresolved_textures", [])
        if tex.lower() not in archive_entries]


def _resolve_shared_gear_files(src: Path, dst: Path,
                               configs: dict[Path, bytes],
                               report: dict, vfs=None,
                               source_paths: dict[Path, Path | None] | None = None) -> None:
    """Copy shared files referenced by relative quoted paths in configs.

    Race07 .hdc files name shared gear tables as e.g.
    GearFile="..\\wtcc_2007\\WTCC_ratios.grb"; GTR2 resolves them relative
    to the series folder under Teams/, so emit the decrypted payload at
    the same relative location in the target tree (Teams is dst.parent).
    Bare basenames fall back to a unique corpus payload at the Teams root.
    SourceVFS entries (overlay/embedded, including relative ``..`` paths) are
    consulted before disk/corpus lookup.
    """
    ref_sources: dict[str, Path] = {}
    for rel, data in configs.items():
        if rel.suffix.lower() not in (".hdc", ".hdv", ".eng", ".car"):
            continue
        text = data.decode("latin-1")
        for raw in re.findall(r'"([^"]+)"', text):
            if "\\" in raw and raw.lower().endswith((".grb", ".tyr", ".eng")):
                ref_sources.setdefault(raw, rel)
        for raw in re.findall(
            r"(?im)^\s*GearFile\s*=\s*([^\s;]+)(?:\s*(?://|;).*)?\s*$",
            text,
        ):
            ref_sources.setdefault(raw.strip('"'), rel)
    if not ref_sources:
        return
    from corpus_assets import AssetIndex
    index = AssetIndex([src.parent.parent], suffixes=(".grb", ".tyr", ".eng"),
                       decrypt=_decrypt)
    teams_root_dst = dst.parent
    teams_root_src = src.parent
    for raw in sorted(ref_sources):
        parts = [p for p in raw.replace("\\", "/").split("/")
                 if p and p != "."]
        # Path relative to the Teams root, starting inside the series folder;
        # ".." pops back towards (and including) the Teams root itself.
        resolved_parts = [src.name]
        for part in parts:
            if part == "..":
                if resolved_parts:
                    resolved_parts.pop()
            else:
                resolved_parts.append(part)
        rel_parts = list(resolved_parts)
        bare = "/" not in raw.replace("\\", "/")
        data = None
        found_path = None
        if vfs is not None:
            entry, info = vfs.lookup(raw, from_rel=ref_sources[raw])
            if entry is not None:
                data = _decrypt(entry.read())
                found_path = (str(entry.path) if entry.path is not None
                              else entry.provenance)
                if info.get("status") == "ambiguous":
                    report.setdefault("ambiguous_shared_refs", []).append(
                        {"ref": raw, "candidates": info.get("candidates", [])})
        if data is None:
            cur = teams_root_src
            ok = True
            for part in resolved_parts:
                try:
                    nxt = next((x for x in cur.iterdir()
                                if x.name.lower() == part.lower()), None)
                except OSError:
                    nxt = None
                if nxt is None:
                    ok = False
                    break
                cur = nxt
            if ok and cur.is_file():
                data = _decrypt(cur.read_bytes())
                found_path = cur
            elif bare:
                # Bare references (e.g. GearFile=WTCC_ratios.grb) may
                # resolve against the series/model folder chain; prefer the
                # source config's real location when known.
                cfg_source = ((source_paths or {}).get(ref_sources[raw]))
                start = (cfg_source.parent
                         if cfg_source is not None else src)
                cur = start
                want = Path(raw).name.lower()
                for _ in range(6):
                    try:
                        nxt = next((x for x in cur.iterdir()
                                    if x.is_file()
                                    and x.name.lower() == want), None)
                    except OSError:
                        nxt = None
                    if nxt is not None:
                        data = _decrypt(nxt.read_bytes())
                        found_path = nxt
                        break
                    if cur.parent == cur or cur.name.lower() == "gamedata":
                        break
                    cur = cur.parent
                if data is None:
                    found = index.resolve(Path(raw).name, allow_corpus=True)
                    if found.status == "unique":
                        data = found.data
                        found_path = found.path
                        rel_parts = [Path(raw).name]
            else:
                found = index.resolve(Path(raw).name, allow_corpus=True)
                if found.status == "unique":
                    data = found.data
                    found_path = found.path
                    rel_parts = [Path(raw).name]
        if data is None:
            report["unresolved_shared_refs"].append(raw)
            continue
        target = (dst / Path(raw).name if bare
                  else teams_root_dst.joinpath(*rel_parts))
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.is_file():
            target.write_bytes(data)
        report["resolved_shared_refs"].append(
            {"ref": raw, "source": str(found_path), "target": str(target)})


def _resolve_shared_tires(src: Path, dst: Path, configs: dict[Path, bytes],
                          report: dict, vfs=None,
                          source_paths: dict[Path, Path | None] | None = None,
                          target_rel_of: dict[Path, Path] | None = None) -> None:
    """Copy a resolvable `.tyr` named by `.hdc`/`.hdv` `TireBrand`.

    Variant teams and several WTCC cars ship no local `.tyr` but name a shared
    tyre file; without it physics checks warn about a missing tire radius.
    A SourceVFS entry (overlay/embedded/relative path) and the source series
    ancestor chain are checked first, then a unique corpus payload by basename.
    In ``convert_car()``, ``configs`` contains source configs only (``.hdv``
    or native ``.hdc``); when both a ``.hdc`` and ``.hdv`` are supplied in the
    same map, ``.hdc`` takes precedence over its paired ``.hdv`` (matched by
    explicit ``target_rel_of`` target key when provided, else same parent/stem).
    """
    brand_sources: dict[str, Path] = {}
    hdc_with_brand: set[tuple[str, str]] = set()
    # Deterministic, pair-local precedence: .hdc (runtime consumer) always
    # beats its paired .hdv (source fallback).
    ordered = sorted(
        ((rel, data) for rel, data in configs.items()
         if rel.suffix.lower() in (".hdc", ".hdv")),
        key=lambda item: (0 if item[0].suffix.lower() == ".hdc" else 1,
                          item[0].as_posix().lower()),
    )
    for rel, data in ordered:
        mapped = (target_rel_of or {}).get(rel, rel)
        pair_key = (mapped.parent.as_posix().lower(), mapped.stem.lower())
        is_hdc = rel.suffix.lower() == ".hdc"
        if not is_hdc and pair_key in hdc_with_brand:
            continue
        text = data.decode("latin-1")
        found_any = False
        for raw in re.findall(r"(?im)^\s*TireBrand\s*=\s*(.+)$", text):
            token = re.match(r"[\w\-.]+", raw.split("//")[0].strip())
            if token:
                brand_sources.setdefault(token.group(), rel)
                found_any = True
        if is_hdc and found_any:
            hdc_with_brand.add(pair_key)
    if not brand_sources:
        return
    from corpus_assets import AssetIndex
    index = AssetIndex([src.parent.parent], suffixes=(".tyr",), decrypt=_decrypt)
    for brand in sorted(brand_sources):
        name = brand if brand.lower().endswith(".tyr") else brand + ".tyr"
        data = None
        found_source = None
        if vfs is not None:
            entry, info = vfs.lookup(name, from_rel=brand_sources[brand])
            if entry is not None:
                data = _decrypt(entry.read())
                found_source = (str(entry.path) if entry.path is not None
                                else entry.provenance)
                if info.get("status") == "ambiguous":
                    report.setdefault("ambiguous_shared_refs", []).append(
                        {"ref": name, "candidates": info.get("candidates", [])})
        if data is None:
            cfg_source = (source_paths or {}).get(brand_sources[brand])
            cur = (cfg_source.parent if cfg_source is not None else src)
            want = Path(name).name.lower()
            for _ in range(6):
                try:
                    nxt = next((x for x in cur.iterdir()
                                if x.is_file()
                                and x.name.lower() == want), None)
                except OSError:
                    nxt = None
                if nxt is not None:
                    data = _decrypt(nxt.read_bytes())
                    found_source = nxt
                    break
                if cur.parent == cur or cur.name.lower() == "gamedata":
                    break
                cur = cur.parent
        if data is None:
            found = index.resolve(name, allow_corpus=True)
            if found.status != "unique":
                continue
            data = found.data
            found_source = found.path
        # GTR2's tire manager searches the Teams root; physics checks look
        # in the series folder. Emit at both locations.
        for target in (dst / Path(name).name, dst.parent / Path(name).name):
            if not target.is_file():
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
        report["resolved_tires"].append(
            {"brand": brand, "ref": name, "source": str(found_source)})


def _clean_ref_value(raw) -> str:
    """Strip GDB inline comments and optional quotes from a file reference."""
    text = raw.decode("latin-1") if isinstance(raw, (bytes, bytearray)) else str(raw)
    text = text.split("//", 1)[0].strip()
    if len(text) >= 2 and text[0] == text[-1] == '"':
        text = text[1:-1].strip()
    return text


def _split_gdb_parts(rest: str) -> tuple[str, str]:
    """Split the part after ``=`` into (value, spacing+comment)."""
    if "//" in rest:
        code, comment = rest.split("//", 1)
        spacing = code[len(code.rstrip()):]
        return code.strip(), spacing + "//" + comment
    return rest.strip(), ""


def _ci_resolve(base: Path, rel: str) -> Path | None:
    """Resolve a Windows-style relative path case-insensitively below base."""
    parts = [p for p in rel.replace("\\", "/").split("/") if p not in ("", ".")]
    cur = base
    for part in parts:
        if part == "..":
            cur = cur.parent
            continue
        if not cur.is_dir():
            return None
        want = part.lower()
        try:
            nxt = next((c for c in cur.iterdir()
                        if c.name.lower() == want), None)
        except OSError:
            return None
        if nxt is None:
            return None
        cur = nxt
    return cur if cur.is_file() else None


_CONFIG_EXT_ROLES = (".dmg", ".eng", ".grb", ".hed", ".tyr", ".aud",
                     ".hdc", ".car", ".cas", ".sp")


def _classify_config(rel: Path, data: bytes) -> str:
    """Return the GTR2 target suffix for one source config file."""
    suffix = rel.suffix.lower()
    direct = {".veh": ".car", ".hdv": ".hdc", ".gen": ".cas",
              ".sfx": ".aud", ".pm": ".sp", ".tbc": ".tyr"}
    if suffix in direct:
        return direct[suffix]
    if suffix == ".ini":
        text = data.decode("latin-1", errors="replace")
        # Match active line-start keys, not SFX= upgrades such as
        # ``SFX=TrannyPower1RPMTorqueInside=(...)`` in *_Upgrades.ini.
        if re.search(r"(?im)^\s*RPMTorque\s*=", text):
            return ".eng"
        if re.search(r"(?im)^\s*\[GEAR_RATIOS\]", text) and \
                re.search(r"(?im)^\s*\[FINAL_DRIVE\]", text):
            return ".grb"
        if re.search(r"(?im)^\s*\[(?:PHYSICAL|VERTEX)\]", text):
            return ".dmg"
        if re.search(r"(?im)^\s*HeadMass\s*=", text):
            return ".hed"
        lower = text.lower()
        if "eyepoint" in lower and "cameratarget" in lower:
            return ".cockpit"
        return ".ini"
    return suffix


def _target_rel_for_role(rel: Path, role: str) -> Path:
    if role in _CONFIG_EXT_ROLES:
        return rel.with_suffix(role)
    return rel


def _clean_rel_ref(raw) -> str:
    """Normalize a source relative reference without destroying ``..``."""
    text = _clean_ref_value(raw).replace("\\", "/")
    if text.startswith("/"):
        text = text.lstrip("/")
    while text.startswith("./"):
        text = text[2:]
    return text


def _alias_source_material_stems(dst: Path, origins: list[dict]) -> list[dict]:
    """Resolve inherited template image fields using proven mounted source BMPs.

    This deliberately declines incomplete provenance. In particular, a stem
    seen somewhere in the source tree is not evidence that a selected CAS can
    load that image, or that it belongs to this source material.
    """
    import mts_format
    import track_to_gtr2
    from gtl_to_gtr2 import gdb_key_values

    template = track_to_gtr2._gtr2_track_template()
    if not template:
        return []
    base = parse_gmt("source-stem-template.gmt", template)
    if not base.materials:
        return []

    # A reference is accepted only when one real package path matches it.
    paths = list(dst.rglob("*"))
    files = [p for p in paths if p.is_file() and not p.is_symlink()]
    # A loose image may win lookup over a mounted archive image. Package-wide
    # veto is intentionally conservative because the client's search order is
    # not established for every CAR/CAS layout.
    loose_image_stems = {
        p.stem.upper() for p in paths
        if p.suffix.lower() in _IMAGE_EXT and (p.is_file() or p.is_symlink())
    }
    by_rel: dict[str, list[Path]] = {}
    for path in files:
        by_rel.setdefault(path.relative_to(dst).as_posix().lower(), []).append(path)

    def resolve(base_dir: Path, value: str, extension: str) -> Path | None:
        rel = _clean_rel_ref(value)
        if (not rel or rel.startswith("/") or ":" in rel or
                any(x in ("", ".", "..") for x in rel.split("/")) or
                Path(rel).suffix.lower() != extension):
            return None
        key = (base_dir.relative_to(dst) / rel).as_posix().lower()
        found = by_rel.get(key, [])
        return found[0] if len(found) == 1 else None

    selected: dict[Path, list[list[Path]]] = {}
    for car in (p for p in files if p.suffix.lower() == ".car"):
        graphics = gdb_key_values(car.read_bytes()).get("graphics")
        cas = resolve(car.parent, graphics or "", ".cas")
        if cas is None:
            return []
        mounts = []
        for match in re.finditer(r"(?im)^[ \t]*MASFile[ \t]*=[ \t]*([^\r\n]+)",
                                 cas.read_text(encoding="latin-1")):
            mounted = resolve(cas.parent, match.group(1), ".gtr")
            if mounted is None:
                return []
            mounts.append(mounted)
        if not mounts:
            return []
        selected.setdefault(cas, []).append(mounts)
    if not selected:
        return []

    archive_cache: dict[Path, list[mas_tool.Entry]] = {}

    def entries(path: Path) -> list[mas_tool.Entry]:
        if path not in archive_cache:
            _kind, archive_cache[path] = mas_tool.read_archive(path)
        return archive_cache[path]

    if len({str(row["target"]).lower() for row in origins}) != len(origins):
        return []

    def source_is_stable(origin: dict) -> bool:
        source = Path(origin["source"])
        expected = origin.get("source_sha256")
        if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
            return False
        try:
            return hashlib.sha256(source.read_bytes()).hexdigest() == expected
        except OSError:
            return False

    # Only byte-identical source BMP members in mapped, mounted archives count.
    source_images: dict[tuple[Path, int], tuple[str, bytes]] = {}
    for origin in origins:
        target = resolve(dst, str(origin["target"]), ".gtr")
        source = Path(origin["source"])
        if (target is None or not source.is_file() or source.is_symlink()
                or not source_is_stable(origin)):
            continue
        try:
            _kind, src_entries = mas_tool.read_archive(source)
            tgt_entries = entries(target)
        except (OSError, ValueError):
            continue
        if not source_is_stable(origin):
            continue
        for outcome in origin["outcomes"]:
            i = outcome.get("member_index")
            name = outcome.get("target_member")
            if (not isinstance(i, int) or i < 0 or i >= len(src_entries) or
                    not name or Path(name).suffix.lower() != ".bmp" or
                    src_entries[i].name != outcome.get("source_member") or
                    src_entries[i].name.lower() != name.lower() or
                    sum(e.name.lower() == src_entries[i].name.lower()
                        for e in src_entries) != 1):
                continue
            matches = [(j, e) for j, e in enumerate(tgt_entries)
                       if e.name.lower() == name.lower()]
            if len(matches) != 1 or src_entries[i].data != matches[0][1].data:
                continue
            data = src_entries[i].data or b""
            if len(data) < 54 or not data.startswith(b"BM"):
                continue
            size, pixel_start, dib = (struct.unpack_from("<I", data, 2)[0],
                                      struct.unpack_from("<I", data, 10)[0],
                                      struct.unpack_from("<I", data, 14)[0])
            width, height, planes, bpp, compression = struct.unpack_from(
                "<iiHHI", data, 18)
            row_bytes = ((width * bpp + 31) // 32) * 4
            if (size != len(data) or dib < 40 or width <= 0 or height == 0 or
                    planes != 1 or bpp not in (8, 24, 32) or compression != 0 or
                    pixel_start < 54 or pixel_start + row_bytes * abs(height) > len(data)):
                continue
            source_images[(target, matches[0][0])] = (name, data)

    changed: list[dict] = []
    for origin in origins:
        target = resolve(dst, str(origin["target"]), ".gtr")
        source = Path(origin["source"])
        if (target is None or not source.is_file() or source.is_symlink()
                or not source_is_stable(origin)):
            continue
        applicable = [mounts for cases in selected.values() for mounts in cases
                      if target in mounts]
        if not applicable:
            continue
        try:
            _kind, src_entries = mas_tool.read_archive(source)
            target_entries = entries(target)
        except (OSError, ValueError):
            continue
        if not source_is_stable(origin):
            continue
        for outcome in origin["outcomes"]:
            i = outcome.get("member_index")
            name = outcome.get("target_member")
            if (outcome.get("disposition") != "converted" or
                    not isinstance(i, int) or i < 0 or i >= len(src_entries) or
                    not name or Path(name).suffix.lower() != ".gmt" or
                    src_entries[i].name != outcome.get("source_member") or
                    sum(e.name.lower() == src_entries[i].name.lower()
                        for e in src_entries) != 1 or
                    Path(src_entries[i].name).suffix.lower() != ".mts"):
                continue
            matches = [(j, e) for j, e in enumerate(target_entries)
                       if e.name.lower() == name.lower()]
            if len(matches) != 1 or matches[0][1].data is None:
                continue
            j, entry = matches[0]
            source_data = src_entries[i].data
            try:
                source_materials = mts_format.read_cube_materials(source_data)
                gmt = parse_gmt(name, entry.data)
            except (TypeError, ValueError, IndexError):
                continue
            if len(source_materials) != len(gmt.materials):
                continue
            expected_tail = mts_format.build_material_tail(base, source_materials)
            if expected_tail is None:
                continue
            stride = len(base.materials[0].raw)
            patches = []
            for mi, material in enumerate(gmt.materials):
                sm = source_materials[mi]
                tokens = sm.get("textures") or []
                if (material.name != sm.get("name") or len(tokens) != 1 or
                        not re.fullmatch(r"[A-Za-z0-9_]+", tokens[0]) or
                        tokens[0].upper() == "RMBLA" or
                        tokens[0].upper() in loose_image_stems or
                        material.raw != expected_tail[8 + mi * stride:
                                                      8 + (mi + 1) * stride]):
                    continue
                refs = [r for r in gmt_format.material_texture_records(material)
                        if r["name"].upper() == "RMBLA.DDS"]
                if len(refs) != 1 or len(refs[0]["field_bytes"]) != 64:
                    continue
                candidates = []
                for mounts in applicable:
                    available = []
                    for mounted in mounts:
                        try:
                            mounted_entries = entries(mounted)
                        except (OSError, ValueError):
                            available = []
                            break
                        for k, image in enumerate(mounted_entries):
                            if (Path(image.name).stem.upper() == tokens[0].upper()
                                    and Path(image.name).suffix.lower() in _IMAGE_EXT):
                                available.append((mounted, k))
                    if len(available) != 1 or available[0] not in source_images:
                        candidates = []
                        break
                    candidates.append(available[0])
                if not candidates or len(set(candidates)) != 1:
                    continue
                image_name, image_data = source_images[candidates[0]]
                try:
                    encoded = image_name.encode("ascii", "strict")
                except UnicodeEncodeError:
                    continue
                if len(encoded) >= 64 or b"/" in encoded or b"\\" in encoded:
                    continue
                field = refs[0]["field_bytes"]
                new_field = encoded + b"\0" * (64 - len(encoded))
                offset = entry.data.find(material.raw)
                if offset < 0 or entry.data.count(material.raw) != 1:
                    continue
                absolute = offset + refs[0]["field_offset"]
                if entry.data[absolute:absolute + 64] != field:
                    continue
                patches.append((absolute, field, new_field, mi, tokens[0],
                                image_name, candidates[0]))
            if not patches:
                continue
            updated = bytearray(entry.data)
            for absolute, old, new, *_rest in patches:
                if bytes(updated[absolute:absolute + 64]) != old:
                    break
                updated[absolute:absolute + 64] = new
            else:
                try:
                    check = parse_gmt(name, bytes(updated))
                    if len(check.materials) != len(gmt.materials):
                        continue
                    if any([r["name"] for r in
                            gmt_format.material_texture_records(check.materials[mi])]
                           != [image_name if r["name"].upper() == "RMBLA.DDS"
                               else r["name"] for r in
                               gmt_format.material_texture_records(gmt.materials[mi])]
                           for _, _, _, mi, _, image_name, _ in patches):
                        continue
                except ValueError:
                    continue
                entry.data = bytes(updated)
                for _, _, _, mi, token, image_name, candidate in patches:
                    changed.append({"archive": target.relative_to(dst).as_posix(),
                                    "source_archive": str(source),
                                    "source_member_index": i,
                                    "source_member": src_entries[i].name,
                                    "target_member_index": j,
                                    "target_member": name,
                                    "material_index": mi,
                                    "source_token": token,
                                    "image": image_name,
                                    "image_sha256": hashlib.sha256(
                                        source_images[candidate][1]).hexdigest()})
    import os
    import tempfile
    verified = []
    for path, arc_entries in archive_cache.items():
        rows = [row for row in changed
                if row["archive"] == path.relative_to(dst).as_posix()]
        if not rows:
            continue
        temporary = None
        try:
            kind, original = mas_tool.read_archive(path)
            touched = {row["target_member_index"] for row in rows}
            if kind != 0 or len(original) != len(arc_entries) or any(
                    a.name != b.name or (k not in touched and a.data != b.data)
                    for k, (a, b) in enumerate(zip(original, arc_entries))):
                continue
            with tempfile.NamedTemporaryFile(
                    dir=path.parent, prefix=".alias-", suffix=".gtr",
                    delete=False) as handle:
                temporary = Path(handle.name)
            mas_tool.write_archive(temporary, arc_entries, mas_type=0)
            _kind, readback = mas_tool.read_archive(temporary)
            if (len(readback) != len(arc_entries) or any(
                    a.name != b.name or a.data != b.data
                    for a, b in zip(readback, arc_entries))):
                continue
            os.replace(temporary, path)
            temporary = None
            verified.extend(rows)
        except (OSError, ValueError):
            continue
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    return verified


def _ancestor_graphics_gen_configs(configs: dict[Path, bytes],
                                   src: Path,
                                   levels: int = 2) -> dict[Path, bytes]:
    """Return shared rFactor ``.gen`` graphics configs found above a model root.

    A family-level ``Vehicles`` folder can hold one shared ``F1CAR.GEN`` that
    many team folders reference via ``Graphics=f1car.gen``. When the batch
    splits the family into per-team model roots, the shared file is outside
    ``configs``; look up to ``levels`` ancestors for each unresolved reference.
    """
    refs: set[str] = set()
    for rel, data in configs.items():
        if rel.suffix.lower() not in (".veh", ".car"):
            continue
        for line in data.decode("latin-1", errors="replace").splitlines():
            m = re.match(r"^\s*Graphics\s*=\s*([^/;\s][^;/]*?)\s*(?://.*)?$",
                         line, re.I)
            if m:
                refs.add(m.group(1).strip().strip('"'))
    found: dict[Path, bytes] = {}
    for ref in sorted(refs):
        clean = ref.replace("\\", "/")
        if not clean.lower().endswith(".gen"):
            continue
        if _find_source_config_ref(configs, clean) is not None:
            continue
        base = clean.rsplit("/", 1)[-1]
        cur = src.parent
        for _ in range(levels):
            hit = next((p for p in cur.iterdir()
                        if p.is_file() and p.name.lower() == base.lower()),
                       None) if cur.is_dir() else None
            if hit is not None:
                found[Path(base)] = hit.read_bytes()
                break
            if cur.parent == cur:
                break
            cur = cur.parent
    return found


def _order_teamdir_searchpaths(text: str) -> str:
    """Put ``<TEAMDIR>`` SearchPath lines before ``<VEHDIR>`` ones.

    Stock GTR2 CAS files list ``SearchPath=<TEAMDIR>..\\``, ``<TEAMDIR>``, then
    ``<VEHDIR>``. A converted F1 2001 CAS that kept the source's leading
    ``<VEHDIR>`` line failed with ``Error opening MAS file CDB.GTR`` while the
    same archives loaded after reordering (runtime evidence 2026-12-25).
    Only the order of existing SearchPath lines changes; the set is kept.
    """
    lines = text.splitlines(keepends=True)
    idx = [i for i, line in enumerate(lines)
           if re.match(r"^\s*SearchPath\s*=", line, re.I)]
    block = [lines[i] for i in idx]
    ordered = ([line for line in block if "<teamdir" in line.lower()]
               + [line for line in block if "<teamdir" not in line.lower()])
    if ordered == block:
        return text
    for i, line in zip(idx, ordered):
        lines[i] = line
    return "".join(lines)


def _normalize_tbc_compounds_for_gtr2(text: str) -> str:
    """Convert F1-era/rF1 ``[Soft Compound]`` headers to GTR2 ``[COMPOUND]``.

    GTR2's ``tire_manager`` only recognises ``[COMPOUND]`` sections carrying a
    ``Name="..."`` key (matching stock ``Michelin_GT.tyr``).  F1 2001's
    ``generic.tbc`` uses ``[Soft Compound]`` / ``[Hard Compound]`` / ... which
    logs ``No compounds found in ...generic.tyr`` when copied verbatim.
    """
    if re.search(r"(?im)^\s*\[COMPOUND\]\s*$", text):
        return text
    out = []
    changed = False
    for line in text.splitlines(keepends=True):
        body = line.rstrip("\r\n")
        nl = line[len(body):]
        m = re.match(r"^\s*\[([^\]]+)\]\s*$", body)
        if m:
            sec = m.group(1).strip()
            if sec.upper() not in ("SLIPCURVE", "COMPOUND"):
                out.append(f'[COMPOUND]{nl}Name="{sec}"{nl}')
                changed = True
                continue
        out.append(line)
    return "".join(out) if changed else text


_STOCK_ANDERSTORP_RMBLA_SHA256 = (
    "4d9a28c97ee9784290809d2a8c1340f9725f168d6487341a31052e137479e52f")


def _revalidate_final_template_members(
        dst: Path, proven_members: list[dict]) -> list[dict]:
    """Keep emit-time material proofs valid after geometry-only postpasses.

    Wheel recentering rewrites GMT vertices, so its final payload hash differs
    from the emit-time hash. Rebind only when the member identity and exact
    stock-template material survive in the final archive.
    """
    if not proven_members:
        return []
    import track_to_gtr2
    try:
        template = track_to_gtr2._gtr2_track_template()
        material = parse_gmt("XCORNERL1S.GMT", template).materials[0].raw
    except (OSError, ValueError, IndexError):
        return []
    template_sha = hashlib.sha256(template).hexdigest()
    archives: dict[str, list] = {}
    checked: list[dict] = []
    for proof in proven_members:
        if (proof.get("material_origin") != "stock_track_template" or
                proof.get("template_member") != "XCORNERL1S.GMT" or
                proof.get("template_sha256") != template_sha or
                proof.get("fallback_field") != "RMBLA.DDS"):
            continue
        rel = Path(proof.get("target_archive", ""))
        if rel.is_absolute() or ".." in rel.parts:
            continue
        key = rel.as_posix()
        if key not in archives:
            try:
                _kind, archives[key] = mas_tool.read_archive(dst / rel)
            except (OSError, ValueError):
                archives[key] = []
        entries = archives[key]
        index = proof.get("target_member_index")
        if not isinstance(index, int) or not 0 <= index < len(entries):
            continue
        entry = entries[index]
        if entry.data is None or entry.name != proof.get("target_member"):
            continue
        try:
            gmt = parse_gmt(entry.name, entry.data)
            if (len(gmt.materials) != 1 or
                    gmt.materials[0].raw != material or
                    [r["name"] for r in gmt_format.material_texture_records(
                        gmt.materials[0])] != ["RMBLA.DDS"]):
                continue
        except (OSError, ValueError, IndexError):
            continue
        checked.append({
            **proof,
            "pre_postprocess_target_sha256": proof["target_sha256"],
            "target_sha256": hashlib.sha256(entry.data).hexdigest(),
        })
    return checked


def _resolve_package_gmt_textures(src: Path, dst: Path, report: dict,
                                  levels: int = 2,
                                  proven_template_members: list[dict] | None = None) -> dict:
    """Resolve missing GMT material textures from ancestor roots / template.

    Package-scoped:
    * Scans converted ``.gtr`` archives in ``dst`` for GMT material image
      references absent from both the package archives and loose files.
    * Copies matching loose source textures from up to ``levels`` ancestor
      directories above ``src`` (e.g. NSR ``GameData/Vehicles/wcdriverhelm.bmp``,
      ``wc_driver_arm.bmp``, ``wccardriver.bmp``).
    * After exact source and package aliases, copies stock ``RMBLA.DDS`` only
      when every final GMT reference has a revalidated stock-template proof;
      an authored or unparsed member vetoes this fallback.
    * Emits ``RMBLA.TGA`` (converted from stock ``Anderstorpmap.gtr::RMBLA.DDS``)
      **only** when a converted GMT in this package references ``RMBLA.TGA``
      (the ``XCORNERL1S.GMT`` template fallback texture).
    """
    exts = (".bmp", ".tga", ".dds", ".png", ".jpg")
    exts_u = tuple(x.upper() for x in exts)
    avail: set[str] = set()
    avail_data: dict[str, tuple[str, bytes]] = {}
    avail_by_stem: dict[str, tuple[str, bytes]] = {}
    refs: set[str] = set()
    rmbla_dds_refs: list[tuple[str, int, str]] = []
    unparsed_gmts = 0
    for p in dst.rglob("*"):
        if not p.is_file():
            continue
        low = p.name.lower()
        if low.endswith(exts):
            up = p.name.upper()
            avail.add(up)
            raw = p.read_bytes()
            avail_data.setdefault(up, (p.name, raw))
            avail_by_stem.setdefault(p.stem.upper(), (p.name, raw))
        elif low.endswith(".gmt"):
            raw = p.read_bytes()
            try:
                g = parse_gmt(p.name, raw)
            except Exception:
                unparsed_gmts += 1
                continue
            if any(r["name"].upper() == "RMBLA.DDS"
                   for m in g.materials
                   for r in gmt_format.material_texture_records(m)):
                # Loose GMTs carry no emit-time archive-member proof.
                rmbla_dds_refs.append((
                    p.relative_to(dst).as_posix().lower(), -1,
                    hashlib.sha256(raw).hexdigest()))
            for m in g.materials:
                for s in m.strings:
                    if s.lower().endswith(exts):
                        refs.add(s.upper())
        elif low.endswith(".gtr"):
            try:
                _mt, entries = mas_tool.read_archive(p)
            except Exception:
                continue
            for member_index, e in enumerate(entries):
                ename = e.name.upper()
                avail.add(ename)
                if ename.endswith(exts_u) and e.data:
                    avail_data.setdefault(ename, (e.name, e.data))
                    avail_by_stem.setdefault(
                        Path(e.name).stem.upper(), (e.name, e.data))
                if ename.endswith(".GMT") and e.data:
                    try:
                        g = parse_gmt(e.name, e.data)
                    except Exception:
                        unparsed_gmts += 1
                        continue
                    if any(r["name"].upper() == "RMBLA.DDS"
                           for m in g.materials
                           for r in gmt_format.material_texture_records(m)):
                        rmbla_dds_refs.append((
                            p.relative_to(dst).as_posix().lower(),
                            member_index, hashlib.sha256(e.data).hexdigest()))
                    for m in g.materials:
                        for s in m.strings:
                            if s.lower().endswith(exts):
                                refs.add(s.upper())
    missing = sorted(refs - avail)
    out = {"ancestor_loose": [], "archive_alias": [], "template_fallback": []}
    if not missing:
        return out
    ancestor_index: dict[str, Path] = {}
    cur = src.parent
    for _ in range(levels):
        if not cur.is_dir():
            break
        for child in cur.iterdir():
            if child.is_file() and child.name.lower().endswith(exts):
                ancestor_index.setdefault(child.name.upper(), child)
        cur = cur.parent
    rmbla_tga_bytes: bytes | None = None
    for name in missing:
        hit = ancestor_index.get(name)
        if hit is not None:
            target = dst / hit.name
            if not target.exists():
                target.write_bytes(hit.read_bytes())
                out["ancestor_loose"].append(
                    {"texture": hit.name, "source": str(hit)})
            continue
        # Animated base name (e.g. RAINGLOW.TGA -> RAINGLOW00.TGA) or
        # extension alias (e.g. INTERIOR GREY.BMP -> INTERIOR GREY.DDS)
        # already present in the package's converted archives.
        stem = Path(name).stem.upper()
        alias_hit = (avail_data.get(f"{stem}00{Path(name).suffix.upper()}")
                     or avail_by_stem.get(f"{stem}00")
                     or avail_by_stem.get(stem))
        if alias_hit is not None:
            src_name, src_bytes = alias_hit
            target = dst / name
            if not target.exists():
                if Path(name).suffix.upper() == Path(src_name).suffix.upper():
                    target.write_bytes(src_bytes)
                else:
                    try:
                        import io
                        from PIL import Image
                        fmt_map = {".BMP": "BMP", ".TGA": "TGA", ".PNG": "PNG"}
                        out_fmt = fmt_map.get(Path(name).suffix.upper())
                        if out_fmt:
                            im = Image.open(io.BytesIO(src_bytes))
                            if out_fmt == "BMP":
                                im = im.convert("RGB")
                            else:
                                im = im.convert("RGBA")
                            buf = io.BytesIO()
                            im.save(buf, format=out_fmt)
                            target.write_bytes(buf.getvalue())
                        else:
                            target.write_bytes(src_bytes)
                    except Exception:
                        target.write_bytes(src_bytes)
                out["archive_alias"].append(
                    {"texture": name, "source": src_name})
            continue
        if name == "RMBLA.DDS":
            # Only the exact converted members whose emitted material tail is
            # proven to be the stock track template may request this target
            # compatibility image.  A source-authored field vetoes packaging.
            import track_to_gtr2
            try:
                stock_template = track_to_gtr2._gtr2_track_template()
            except (OSError, ValueError):
                stock_template = None
            template_sha = (hashlib.sha256(stock_template).hexdigest()
                            if stock_template else None)
            proven = {
                (row["target_archive"].lower(), row["target_member_index"],
                 row["target_sha256"])
                for row in (proven_template_members or [])
                if row.get("material_origin") == "stock_track_template"
                and row.get("template_member") == "XCORNERL1S.GMT"
                and row.get("template_sha256") == template_sha
                and row.get("fallback_field") == "RMBLA.DDS"
            }
            if (template_sha and rmbla_dds_refs and not unparsed_gmts
                    and set(rmbla_dds_refs) <= proven):
                from corpus_paths import CORPUS_ROOT
                arc = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
                       / "Anderstorp" / "Anderstorpmap.gtr")
                try:
                    _mt, entries = mas_tool.read_archive(arc)
                    candidates = [e.data for e in entries
                                  if e.name.upper() == "RMBLA.DDS"]
                except (OSError, ValueError):
                    candidates = []
                if (len(candidates) == 1 and candidates[0] is not None
                        and len(candidates[0]) == 87528
                        and candidates[0].startswith(b"DDS ")
                        and hashlib.sha256(candidates[0]).hexdigest() ==
                        _STOCK_ANDERSTORP_RMBLA_SHA256):
                    target = dst / "RMBLA.DDS"
                    target.write_bytes(candidates[0])
                    if (hashlib.sha256(target.read_bytes()).hexdigest() ==
                            _STOCK_ANDERSTORP_RMBLA_SHA256):
                        out["template_fallback"].append("RMBLA.DDS")
                        report["target_template_fallback"] = {
                            "texture": "RMBLA.DDS",
                            "source": str(arc) + "::RMBLA.DDS",
                            "sha256": _STOCK_ANDERSTORP_RMBLA_SHA256,
                            "template_sha256": template_sha,
                            "proven_members": len(rmbla_dds_refs),
                            "member_provenance": [
                                row for row in (proven_template_members or [])
                                if (row["target_archive"].lower(),
                                    row["target_member_index"],
                                    row["target_sha256"]) in
                                set(rmbla_dds_refs)
                            ],
                            "role": "target compatibility; source fidelity unverified",
                        }
                    else:
                        target.unlink(missing_ok=True)
            continue
        if name == "RMBLA.TGA":
            if rmbla_tga_bytes is None:
                import io
                from corpus_paths import CORPUS_ROOT
                for rel_arc in (
                    "GameData/Locations/Anderstorp/Anderstorpmap.gtr",
                    "GameData/Locations/Estoril/EstorilMAP.gtr",
                ):
                    arc = CORPUS_ROOT / "GTR2Steam" / rel_arc
                    if not arc.is_file():
                        continue
                    try:
                        _mt, aentries = mas_tool.read_archive(arc)
                        dds = next(
                            (e.data for e in aentries
                             if e.name.upper() == "RMBLA.DDS" and e.data),
                            None)
                        if dds:
                            from PIL import Image
                            im = Image.open(io.BytesIO(dds)).convert("RGBA")
                            buf = io.BytesIO()
                            im.save(buf, format="TGA")
                            rmbla_tga_bytes = buf.getvalue()
                            break
                    except Exception:
                        continue
                if rmbla_tga_bytes is None:
                    rmbla_tga_bytes = b""
            if rmbla_tga_bytes:
                target = dst / "RMBLA.TGA"
                if not target.exists():
                    target.write_bytes(rmbla_tga_bytes)
                    out["template_fallback"].append("RMBLA.TGA")
    if out["ancestor_loose"] or out["archive_alias"] or out["template_fallback"]:
        report["resolved_gmt_textures"] = out
    return out


def _ancestor_tire_brand_configs(configs: dict[Path, bytes],
                                 src: Path,
                                 levels: int = 2) -> dict[Path, bytes]:
    """Return shared ``.tbc`` tire-brand files referenced by ``TireBrand=``.

    NASCAR SimRacing's CTS/NNS/Cup physics reference series tire brands such
    as ``TireBrand=Oval-CTS``; the ``Oval-CTS.tbc`` file sits at the
    ``Vehicles`` root, above the model folder, so the model-local config set
    never sees it and no ``.tyr`` is written (the game then reads an empty
    tire brand and crashes). Look up to ``levels`` ancestors for each
    unresolved brand.
    """
    brands: set[str] = set()
    for rel, data in configs.items():
        if rel.suffix.lower() not in (".hdc", ".hdv"):
            continue
        for line in data.decode("latin-1", errors="replace").splitlines():
            m = re.match(r"^\s*TireBrand\s*=\s*([^/;\s][^;/\s]*)", line, re.I)
            if m:
                brands.add(m.group(1).strip().strip('"'))
    found: dict[Path, bytes] = {}
    for brand in sorted(brands):
        base = f"{brand}.tbc"
        if any(r.name.lower() == base.lower() for r in configs):
            continue
        cur = src.parent
        for _ in range(levels):
            hit = next((p for p in cur.iterdir()
                        if p.is_file() and p.name.lower() == base.lower()),
                       None) if cur.is_dir() else None
            if hit is not None:
                found[Path(base)] = hit.read_bytes()
                break
            if cur.parent == cur:
                break
            cur = cur.parent
    return found


def _find_source_config_ref(configs: dict[Path, bytes], raw: str,
                            from_rel: Path | None = None) -> Path | None:
    """Find the source config file a GDB value refers to (case-insensitive)."""
    ref = _clean_rel_ref(raw)
    if not ref:
        return None
    by_rel = {r.as_posix().lower(): r for r in configs}
    # Source .veh/.gen refs use Windows backslashes (e.g. NASCAR
    # ``Graphics=2004 CTS\PaceCar\pacecar.gen``); normalize before path
    # matching so exact relative configs resolve instead of falling back.
    candidates: list[str] = []
    if from_rel is not None:
        cur = from_rel.parent
        while True:
            candidates.append((cur / ref).as_posix().lower())
            if cur.parent == cur or cur == Path("."):
                break
            cur = cur.parent
    candidates.append(ref.lower())
    for cand in candidates:
        if cand in by_rel:
            return by_rel[cand]
    base = ref.rsplit("/", 1)[-1].lower()
    matches = [r for r in configs if r.name.lower() == base]
    if not matches:
        # Stem fallback is only for extension-less references (e.g. hdc
        # Normal=Trainer_Engine or TireBrand=Trainer_Tires_lvl1). An explicit
        # missing extension must not resolve to another config with the same
        # stem (e.g. Missing.hdv must not match Missing.veh).
        if Path(base).suffix:
            return None
        stem = Path(base).stem.lower()
        ext = (".ini", ".hdv", ".veh", ".gen", ".sfx", ".pm", ".tbc",
               ".aud", ".dmg", ".hed", ".sp", ".tyr", ".eng", ".grb")
        matches = [r for r in configs
                   if r.suffix.lower() in ext and r.stem.lower() == stem]
    if not matches:
        return None
    if len(matches) > 1 and from_rel is not None:
        parent_parts = set(from_rel.parts[:-1])
        matches.sort(key=lambda r: (-len(parent_parts & set(r.parts[:-1])),
                                    r.as_posix().lower()))
    return matches[0]


def _find_hdc_role_ref(configs: dict[Path, bytes], roles: dict[Path, str],
                       targets: dict[Path, Path], raw: str,
                       from_rel: Path, expected_role: str) -> Path | None:
    """Resolve a planned HDC companion without guessing across roles."""
    ref = _clean_rel_ref(raw)
    if not ref:
        return None
    eligible = [p for p in configs if roles.get(p) == expected_role
                and p in targets]
    # Preserve directory precedence, but reject case collisions and other
    # same-role matches at the same location.
    ref_path = Path(ref)
    explicit_ext = bool(ref_path.suffix)
    parents = []
    cur = from_rel.parent
    while True:
        parents.append(cur)
        if cur == Path(".") or cur.parent == cur:
            break
        cur = cur.parent
    for parent in parents:
        desired = parent / ref_path
        candidates = [p for p in eligible if (
            p.as_posix().lower() == desired.as_posix().lower()
            if explicit_ext else
            p.parent.as_posix().lower() == desired.parent.as_posix().lower()
            and p.stem.lower() == desired.name.lower())]
        if candidates:
            return candidates[0] if len(candidates) == 1 else None
    # An explicitly qualified path cannot safely fall back to a namesake in
    # a different directory.
    if len(ref_path.parts) > 1:
        return None
    candidates = [p for p in eligible if (
        p.name.lower() == ref_path.name.lower() if explicit_ext
        else p.stem.lower() == ref_path.name.lower())]
    return candidates[0] if len(candidates) == 1 else None


def _collect_mas_member_names(path: Path) -> set[str]:
    """Lowercase basenames of members converted from one MAS archive."""
    names: set[str] = set()
    try:
        _mtype, entries = mas_tool.read_archive(path, read_data=False)
    except Exception:
        return names
    for entry in entries:
        raw = entry.name.replace("\\", "/").rsplit("/", 1)[-1].lower()
        if raw.endswith((".mts", ".vrl")):
            raw = Path(raw).stem + ".gmt"
        names.add(raw)
    return names


def _hdv_engine_payload(data: bytes) -> bytes | None:
    """Extract an HDV ``[ENGINE]`` block as a flat GTR2 `.eng` source."""
    text = data.decode("latin-1", errors="replace")
    in_engine = False
    lines: list[str] = []
    has_torque = False
    for line in text.splitlines(keepends=True):
        sec = re.match(r"^\s*\[([^\]]+)\]", line)
        if sec:
            in_engine = sec.group(1).strip().lower() == "engine"
            continue
        if not in_engine:
            continue
        body = line.split("//", 1)[0].strip()
        if not body:
            continue
        if re.match(r"^RPMTorque\s*=", body, re.I):
            has_torque = True
        lines.append(line)
    if not has_torque or not lines:
        return None
    return "".join(lines).encode("latin-1")


def _rewrite_hdc_file_refs(data: bytes, source_data: bytes,
                           source_rel: Path, target_rel: Path,
                           configs: dict[Path, bytes],
                           config_roles: dict[Path, str],
                           target_rel_of: dict[Path, Path],
                           report: dict,
                           ref_overrides: dict[Path, Path] | None = None) -> bytes:
    """Point converted `.hdc` file references at converted companions."""
    import gtl_to_gtr2 as gtl
    src_vals = gtl.gdb_key_values(source_data)
    src_clean = {k: _clean_ref_value(v) for k, v in src_vals.items()}
    ref_roles = {
        "damagefile": (".dmg", False),
        "physicalmodelfile": (".sp", False),
        "tirebrand": (".tyr", True),
        "normal": (".eng", True),
        "restrictorplate": (".eng", True),
        "gearfile": (".grb", False),
    }
    text = data.decode("latin-1")
    out: list[str] = []
    emitted_normal = False
    for line in text.splitlines(keepends=True):
        body = line.rstrip("\r\n")
        ending = line[len(body):]
        match = re.match(r"^(\s*)([A-Za-z_]\w*)(\s*=\s*)(.*)$", body)
        if not match or match.group(2).lower() not in ref_roles:
            out.append(line)
            continue
        indent, key, eq, rest = match.groups()
        lk = key.lower()
        expected_role, stem_only = ref_roles[lk]
        _old, trailing = _split_gdb_parts(rest)
        raw = src_clean.get(lk)
        src_match = None
        if raw:
            if raw.lower() in ("none", "null"):
                raw = ""
            else:
                planned = {**target_rel_of, **(ref_overrides or {})}
                src_match = _find_hdc_role_ref(configs, config_roles, planned,
                                               raw, source_rel, expected_role)
        # Older F1 HDVs use a shared text gear table directly (e.g.
        # GearFile=gear_ratios.ini).  Per-car gear INIs have a config match
        # and are converted to .grb below; preserve only the unmatched shared
        # INI reference that the shared-file resolver copies into the package.
        if (lk == "gearfile" and raw and src_match is None
                and Path(raw).suffix.lower() == ".ini"):
            out.append(line)
            continue
        if raw:
            if src_match is not None and config_roles.get(src_match) == expected_role:
                new_target = ((ref_overrides or {}).get(src_match)
                              or target_rel_of.get(src_match))
                if new_target is not None:
                    newval = (new_target.stem if stem_only
                              else new_target.name)
                    out.append(f"{indent}{key}{eq}{newval}{trailing}{ending}")
                    if lk == "normal":
                        emitted_normal = True
                    continue
            # Stock-shared fallback: rFactor/GSC HDVs commonly name the
            # generic ``DamageFile=damage`` (source Vehicles/damage.ini); GTR2
            # ships the shared Teams/damage.dmg and stock cars reference it.
            if (lk == "damagefile" and expected_role == ".dmg"
                    and Path(raw).stem.lower() == "damage"):
                newval = "damage.dmg"
                report.setdefault("stock_shared_hdc_refs", []).append(
                    {"file": target_rel.name, "key": key, "ref": raw,
                     "target": newval})
                out.append(f"{indent}{key}{eq}{newval}{trailing}{ending}")
                continue
            report["unresolved_hdc_refs"].append(
                {"file": target_rel.name, "key": key, "ref": raw})
            out.append(line)
            if lk == "normal":
                emitted_normal = True
            continue
        # The source HDV omitted the file reference; recover it from the
        # same stem or same source directory when unambiguous (e.g. Formula
        # One HDVs embed [ENGINE] blocks and one synthesized .eng accompanies
        # each team HDV), otherwise from a unique converted companion.
        matches = [r for r in configs
                   if config_roles.get(r) == expected_role]
        if len(matches) > 1:
            same_stem = [
                r for r in matches
                if target_rel_of.get(r) is not None
                and target_rel_of[r].stem.lower() == target_rel.stem.lower()
            ]
            if len(same_stem) == 1:
                matches = same_stem
            else:
                same_dir = [r for r in matches
                            if r.parent.as_posix().lower()
                            == source_rel.parent.as_posix().lower()]
                if len(same_dir) == 1:
                    matches = same_dir
        if len(matches) == 1 and target_rel_of.get(matches[0]) is not None:
            new_target = target_rel_of[matches[0]]
            newval = new_target.stem if stem_only else new_target.name
            report["derived_hdc_keys"].append(
                {"file": target_rel.name, "key": key, "ref": new_target.name})
            out.append(f"{indent}{key}{eq}{newval}{trailing}{ending}")
            if lk == "normal":
                emitted_normal = True
        else:
            # Never leave a stock template reference pointing at a file the
            # converted package does not ship.
            report["dropped_hdc_keys"].append(
                {"file": target_rel.name, "key": key})
    # If an HDV embedded [ENGINE] inline without a Normal= line (e.g. F1 2001),
    # link the unambiguous synthesized/companion .eng so GTR2 loads
    # EngineInertia instead of leaving it 0.0 (1/0.0 -> inf -> NaN settle loop).
    if not emitted_normal:
        eng_matches = [r for r in configs if config_roles.get(r) == ".eng"]
        same_stem = [
            r for r in eng_matches
            if target_rel_of.get(r) is not None
            and target_rel_of[r].stem.lower() == target_rel.stem.lower()
        ]
        if len(same_stem) == 1:
            eng_matches = same_stem
        elif len(eng_matches) > 1:
            same_dir = [
                r for r in eng_matches
                if r.parent.as_posix().lower()
                == source_rel.parent.as_posix().lower()
            ]
            if len(same_dir) == 1:
                eng_matches = same_dir
        if len(eng_matches) == 1 and target_rel_of.get(eng_matches[0]) is not None:
            eng_target = target_rel_of[eng_matches[0]]
            for idx, ln in enumerate(out):
                if re.match(r"^\s*\[ENGINE\]\s*$", ln, re.I):
                    ending = "\r\n" if ln.endswith("\r\n") else "\n"
                    out.insert(idx + 1, f"Normal={eng_target.stem}{ending}")
                    report["derived_hdc_keys"].append(
                        {"file": target_rel.name, "key": "Normal",
                         "ref": eng_target.name})
                    break
    return "".join(out).encode("latin-1")


def _convert_veh_to_car(rel: Path, data: bytes,
                        configs: dict[Path, bytes],
                        config_roles: dict[Path, str],
                        target_rel_of: dict[Path, Path],
                        report: dict,
                        cas_target: Path | None = None,
                        hdv_target: Path | None = None) -> bytes:
    """Convert an rFactor/GSC-family `.veh` descriptor into a GTR2 `.car`.

    References to converted companion files are rewritten to their GTR2
    filenames; cockpit-info keys are merged when absent; GTR2-only keys that
    have no source equivalent are emitted with explicit report tracking.
    """
    text = data.decode("latin-1")
    newline = "\r\n" if "\r\n" in text else "\n"
    src_vals: dict[str, str] = {}
    for line in text.splitlines():
        body = line.split("//", 1)[0]
        m = re.match(r"^\s*([A-Za-z_][\w]*)\s*=\s*(.*)$", body)
        if m:
            key = m.group(1).lower()
            value = m.group(2).strip()
            if value or key not in src_vals:
                src_vals[key] = value

    drop_keys = {"cockpit", "cameras", "spinner", "upgrades", "rims"}
    ref_keys = {"hdvehicle": ".hdc", "graphics": ".cas",
                "sounds": ".aud", "headphysics": ".hed"}
    out_lines: list[str] = []
    used_keys: set[str] = set()
    for line in text.splitlines(keepends=True):
        body = line.rstrip("\r\n")
        ending = line[len(body):]
        match = re.match(r"^(\s*)([A-Za-z_][\w]*)(\s*=\s*)(.*)$", body)
        if not match:
            out_lines.append(line)
            continue
        indent, key, eq, rest = match.groups()
        lk = key.lower()
        if lk in drop_keys:
            report["dropped_keys"][lk] = report["dropped_keys"].get(lk, 0) + 1
            prov = report.setdefault("dropped_key_provenance", {})
            pentry = prov.setdefault(lk, {
                "key": lk,
                "count": 0,
                "classification": "dropped_no_gtr2_car_key",
                "reason": _DROPPED_VEH_KEY_REASONS.get(
                    lk, "no GTR2 .car equivalent"),
            })
            pentry["count"] += 1
            continue
        if lk in ref_keys:
            _old, trailing = _split_gdb_parts(rest)
            # Source mods occasionally leave a stray trailing quote on a
            # reference (e.g. Caterham ``HDVehicle=Cat_Academy.hdv"``).
            raw_ref = _clean_ref_value(rest).strip('"')
            src_match = _find_source_config_ref(configs, raw_ref, rel)
            target = (target_rel_of.get(src_match)
                      if src_match is not None else None)
            if lk == "graphics" and cas_target is not None:
                target = cas_target
            if lk == "hdvehicle" and hdv_target is not None:
                target = hdv_target
            if target is not None:
                # Keep package-relative paths for cross-directory refs (e.g.
                # NASCAR NNS pacecar -> CTS PaceCar gen); bare basenames are
                # ambiguous when several classes ship same-named configs.
                car_rel = rel.with_suffix(".car")
                value = (target.name if target.parent == car_rel.parent
                         else target.as_posix())
            else:
                value = Path(raw_ref).with_suffix(ref_keys[lk]).name
                if lk == "headphysics":
                    value = "headphysics.hed"
                    report["fallback_keys"]["HeadPhysics"] = \
                        report["fallback_keys"].get("HeadPhysics", 0) + 1
                else:
                    report["unresolved_veh_refs"].append(
                        {"file": rel.with_suffix(".car").name,
                         "key": key, "ref": raw_ref})
            out_lines.append(
                f"{indent}{key}{eq}{value}{trailing}{ending}")
            used_keys.add(lk)
            continue
        out_lines.append(line)
        used_keys.add(lk)

    # Merge cockpit-info keys (Eyepoint, gauge layout, SteeringWheelAxis...)
    cockpit_ref = src_vals.get("cockpit", "")
    merged_cockpit = 0
    if cockpit_ref:
        cockpit_rel = _find_source_config_ref(configs, cockpit_ref, rel)
        if cockpit_rel is not None:
            for raw_line in configs[cockpit_rel].decode(
                    "latin-1", errors="replace").splitlines():
                body = raw_line.split("//", 1)[0].strip()
                m = re.match(r"^([A-Za-z_][\w]*)\s*=\s*(.*)$", body)
                if not m:
                    continue
                key, value = m.group(1), m.group(2).strip()
                lk = key.lower()
                if lk in used_keys:
                    continue
                src_vals.setdefault(lk, value)
                out_lines.append(f"{key}={value}{newline}")
                used_keys.add(lk)
                merged_cockpit += 1
        else:
            report["unresolved_veh_refs"].append(
                {"file": rel.with_suffix(".car").name,
                 "key": "Cockpit", "ref": cockpit_ref})
    if merged_cockpit:
        report["cockpit_keys_merged"] += merged_cockpit

    def add_key(key: str, value: str, kind: str) -> None:
        nonlocal out_lines
        if out_lines and not out_lines[-1].endswith(("\n", "\r")):
            out_lines.append(newline)
        out_lines.append(f"{key}={value}{newline}")
        used_keys.add(key.lower())
        src_vals.setdefault(key.lower(), value)
        report[kind][key] = report[kind].get(key, 0) + 1

    driver = src_vals.get("driver")
    if "driver" not in used_keys and "driver1" in src_vals:
        add_key("Driver", src_vals["driver1"], "synthesized_keys")
    if "driver1" not in used_keys:
        add_key("Driver1", driver if driver is not None else '""',
                "synthesized_keys" if driver is None else "derived_keys")
    if "driver2" not in used_keys:
        add_key("Driver2", '""', "synthesized_keys")

    def _tuple3(raw: str) -> list[float] | None:
        m = re.search(r"\(([^)]+)\)", raw or "")
        if not m:
            return None
        parts = re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", m.group(1))
        if len(parts) != 3:
            return None
        try:
            return [float(p) for p in parts]
        except ValueError:
            return None

    if "externaldriverposition" not in used_keys:
        eye = _tuple3(src_vals.get("eyepoint", ""))
        if eye:
            # GTR2 stock corpus median offset from Eyepoint to external
            # driver anchor: same lateral X, -0.800 Y, -0.094 Z.
            ext = (eye[0], eye[1] - 0.800, eye[2] - 0.094)
            add_key("ExternalDriverPosition",
                    f"({ext[0]:.3f}, {ext[1]:.3f}, {ext[2]:.3f})",
                    "derived_keys")
        else:
            add_key("ExternalDriverPosition", "(0.000, -0.200, 0.000)",
                    "approximated_keys")
    if "steeringwheelaxis" not in used_keys:
        add_key("SteeringWheelAxis", "(0.0, 0.2, 1.0)",
                "approximated_keys")
    return "".join(out_lines).encode("latin-1")


_GEN_MESHFILE_RE = re.compile(r"(\bMeshFile\s*=\s*)([^\s]+)", re.I)


def _parse_upgrade_file(data: bytes) -> dict:
    """Parse rFactor UpgradeClass/AIList/UpgradeType/UpgradeLevel blocks.

    Returns ``{"classes": {class_lower: {"ai": {type_lower: int}}},
    "types": {type_lower: {"name": str, "levels": [{"name", "gen": {},
    "hdv": []}]}}, "defaults": {token_lower: value}}``. GEN tokens feed the
    per-vehicle `.cas` conversion and HDV lines feed per-vehicle `.hdc`
    physics variants (`apply_hdv_upgrade`).
    """
    text = data.decode("latin-1", errors="replace")
    classes: dict[str, dict] = {}
    types: dict[str, dict] = {}
    defaults: dict[str, str] = {}
    stack: list[dict] = []
    pending: tuple[str, str | None] | None = None
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("//") or line.startswith(";"):
            continue
        if line == "{":
            if pending is None:
                stack.append({"kind": "unknown"})
            else:
                kind, name = pending
                pending = None
                if kind == "class":
                    entry = {"kind": "class", "name": name or "", "ai": {}}
                    stack.append(entry)
                    classes[(name or "").lower()] = entry
                elif kind == "ailist":
                    stack.append({"kind": "ailist"})
                elif kind == "type":
                    entry = {"kind": "type", "name": name or "", "levels": []}
                    stack.append(entry)
                    types[(name or "").lower()] = entry
                elif kind == "level":
                    entry = {"kind": "level", "name": name or "", "gen": {},
                             "hdv": []}
                    stack.append(entry)
                    # Attach to the nearest enclosing UpgradeType.
                    for parent in reversed(stack[:-1]):
                        if parent.get("kind") == "type":
                            parent["levels"].append(entry)
                            break
                else:
                    stack.append({"kind": kind})
            continue
        if line == "}":
            if stack:
                stack.pop()
            pending = None
            continue
        m = re.match(r'^(UpgradeClass|UpgradeType|UpgradeLevel)\s*=\s*"([^"]*)"',
                     line, re.I)
        if m:
            kind = {"upgradeclass": "class", "upgradetype": "type",
                    "upgradelevel": "level"}[m.group(1).lower()]
            pending = (kind, m.group(2))
            continue
        if re.match(r'^AIList\s*$', line, re.I):
            pending = ("ailist", None)
            continue
        # Process simple key=value lines inside current context.
        if any(e.get("kind") == "level" for e in stack):
            level = next((e for e in reversed(stack)
                          if e.get("kind") == "level"), None)
            hdm = re.match(r"^HDV\s*=\s*(.*)$", line, re.I)
            if hdm and level is not None:
                hdv_value = hdm.group(1).split("//", 1)[0].strip()
                if hdv_value:
                    level["hdv"].append(hdv_value)
            gm = re.match(r"^GEN\s*=\s*<([^>]+)>\s*=\s*(.*)$", raw_line.strip(),
                          re.I)
            if gm:
                raw_val = gm.group(2).strip()
                if raw_val and raw_val.strip('"') != "//":
                    value = raw_val.split("//", 1)[0].strip().strip('"').strip()
                    if value and value != "//":
                        if level is not None:
                            level["gen"][gm.group(1).lower()] = value
                        defaults.setdefault(gm.group(1).lower(), value)
        if any(e.get("kind") == "ailist" for e in stack):
            km = re.match(r"^(.*?)\s*=\s*([0-9]+)\s*$", line)
            if km:
                cls = next((e for e in reversed(stack)
                            if e.get("kind") == "class"), None)
                if cls is not None:
                    cls["ai"][km.group(1).strip().strip('"').lower()] =                         int(km.group(2))
    # Some files may start type/level with braces on same line; simple parser
    # handles the corpus' multi-line upgraded definitions. Fall back if needed.
    return {"classes": classes, "types": types, "defaults": defaults}


_HDV_NUMBER_RE = re.compile(
    r"^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$")
_HDV_OP_RE = re.compile(
    r"^([A-Za-z_][\w]*)\s*(\*|\+|\-)?\s*=\s*(.*)$", re.S)


def _hdv_format_num(value: float) -> str:
    if abs(value - round(value)) < 1e-9:
        return str(int(round(value)))
    return f"{value:.10g}"


def _hdv_parse_operand(raw: str):
    text = raw.strip().strip('"')
    if _HDV_NUMBER_RE.match(text):
        return float(text)
    if text.startswith("(") and text.endswith(")"):
        parts = [part.strip() for part in text[1:-1].split(",")]
        if parts and all(_HDV_NUMBER_RE.match(p) for p in parts):
            return tuple(float(p) for p in parts)
    return None


def _hdv_apply_op(old_raw: str, op: str, rhs_raw: str) -> str | None:
    old = _hdv_parse_operand(old_raw)
    rhs = _hdv_parse_operand(rhs_raw)
    if old is None or rhs is None:
        return None
    if op == "*":
        if isinstance(old, tuple) and isinstance(rhs, tuple) and \
                len(old) == len(rhs):
            return "(" + ", ".join(_hdv_format_num(a * b)
                                   for a, b in zip(old, rhs)) + ")"
        if isinstance(old, tuple) and isinstance(rhs, float):
            return "(" + ", ".join(_hdv_format_num(a * rhs)
                                   for a in old) + ")"
        if isinstance(old, float) and isinstance(rhs, float):
            return _hdv_format_num(old * rhs)
        return None
    if op in ("+", "-"):
        fn = (lambda a, b: a + b) if op == "+" else (lambda a, b: a - b)
        if isinstance(old, tuple) and isinstance(rhs, tuple) and \
                len(old) == len(rhs):
            return "(" + ", ".join(_hdv_format_num(fn(a, b))
                                   for a, b in zip(old, rhs)) + ")"
        if isinstance(old, float) and isinstance(rhs, float):
            return _hdv_format_num(fn(old, rhs))
        return None
    return None


_VIRTUAL_ENGINE_MODIFIER_KEYS = {
    "generaltorquemult": (
        "rFactor engine-model virtual torque multiplier; no GTR2 .hdc/.eng "
        "key"),
    "generalpowermult": (
        "rFactor engine-model virtual power multiplier; no GTR2 .hdc/.eng "
        "key"),
    "generalenginebrakemult": (
        "rFactor engine-model virtual engine-brake multiplier; no GTR2 "
        ".hdc/.eng key"),
    "torquecurveshift": (
        "rFactor engine-model torque-curve RPM shift multiplier; no GTR2 "
        ".hdc/.eng key"),
}
_DROPPED_VEH_KEY_REASONS = {
    "cockpit": (
        "content merged into GTR2 .car/cockpit keys from the Cockpit= config"),
    "cameras": (
        "GTR2 .car has no Cameras= key; the source .cam file is still copied "
        "as a package config when present"),
    "spinner": (
        "rFactor showroom spinner selector has no GTR2 .car equivalent"),
    "upgrades": (
        "upgrade selections are consumed into per-vehicle .cas variants and "
        ".hdc/.eng physics variants; GTR2 has no .car Upgrades= key"),
    "rims": (
        "rFactor rim selector has no GTR2 .car equivalent"),
}


def _config_key_names(data: bytes) -> set[str]:
    """Lowercased key names present in a text .hdc/.eng config/template."""
    text = data.decode("latin-1", errors="replace")
    return {m.group(1).lower() for m in re.finditer(
        r"(?m)^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=", text)}


def _classify_unresolved_upgrade_lines(
        lines: list[str], target_keys: set[str]) -> dict:
    """Bucket unapplied UpgradeLevel HDV lines by reason and sample them."""
    by_class: dict[str, int] = {}
    samples: dict[str, list[str]] = {}
    for raw in lines:
        line = str(raw).strip()
        sec = re.match(r"^\[([^\]]+)\]$", line)
        if sec:
            cls = "section_header_only"
            key = sec.group(1).strip().lower()
        else:
            m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*(\*|\+|\-)?\s*=",
                         line.split("//", 1)[0].strip())
            key = m.group(1).lower() if m else ""
            op = m.group(2) if m else None
            if key in _VIRTUAL_ENGINE_MODIFIER_KEYS:
                cls = "virtual_engine_modifier"
            elif key and key in target_keys:
                cls = ("operator_on_missing_template_key"
                       if op else "missing_template_key_unapplied")
            elif key:
                cls = "source_only_key_not_in_gtr2_template"
            else:
                cls = "unparsed_upgrade_line"
        by_class[cls] = by_class.get(cls, 0) + 1
        samples.setdefault(cls, []).append(line)
    return {
        "by_class": dict(sorted(by_class.items())),
        "samples": {k: v[:5] for k, v in sorted(samples.items())},
    }


def _classify_unresolved_cas_refs(refs: list[str]) -> dict:
    """Bucket unresolved CAS mesh references into style/token/missing classes."""
    by_class: dict[str, int] = {}
    samples: dict[str, list[str]] = {}
    for ref in refs:
        text = str(ref)
        token = re.search(r"<([^>]+)>", text)
        if token:
            cls = ("unresolved_numeric_gen_token"
                   if token.group(1).isdigit()
                   else "unresolved_style_or_name_token")
        else:
            cls = "missing_mesh_member"
        by_class[cls] = by_class.get(cls, 0) + 1
        if len(samples.setdefault(cls, [])) < 5:
            samples[cls].append(text)
    return {"by_class": dict(sorted(by_class.items())),
            "samples": dict(sorted(samples.items()))}


def apply_hdv_upgrade(base_data: bytes | str,
                      upgrade_lines: list[str], *,
                      only_existing: bool = False,
                      allowed_new_keys: set[str] | None = None) -> tuple[bytes, dict]:
    """Apply rFactor UpgradeLevel ``HDV=`` lines to a base ``.hdv`` text.

    Supports section headers, direct assignments (``Key=value``), and numeric
    arithmetic operators ``*=``/``+=``/``-=`` on scalars and tuples. Returns
    ``(modified_bytes, details)`` where details counts applied/changed keys and
    lists lines that could not be applied (unknown syntax/non-numeric operands).
    ``allowed_new_keys`` permits direct assignments that add absent keys when
    the corresponding GTR2 output template supports those keys (optional aero
    wing/diffuser upgrade blocks); arithmetic operations on absent keys still
    require a base value. If no value changes, the original bytes are returned
    unchanged.
    """
    if isinstance(base_data, str):
        base_bytes = base_data.encode("latin-1")
    else:
        base_bytes = base_data
    text = base_bytes.decode("latin-1", errors="replace")
    lines = text.splitlines(keepends=True)
    section = ""
    values: dict[tuple[str, str], str] = {}
    key_lines: dict[tuple[str, str], list[int]] = {}
    dirty: set[tuple[str, str]] = set()
    section_order: list[str] = []
    has_sections = any(re.match(r"^\s*\[[^\]]+\]", line)
                       for line in lines)
    for idx, raw in enumerate(lines):
        stripped = raw.strip()
        sec = re.match(r"^\[([^\]]+)\]", stripped)
        if sec:
            section = sec.group(1).strip().lower()
            if section not in section_order:
                section_order.append(section)
            continue
        body = stripped.split("//", 1)[0]
        m = re.match(r"^([A-Za-z_][\w]*)\s*=\s*(.*?)\s*$", body)
        if m:
            key = m.group(1).lower()
            target_sec = section if has_sections else ""
            values[(target_sec, key)] = m.group(2).strip()
            key_lines.setdefault((target_sec, key), []).append(idx)
    newline = "\r\n" if "\r\n" in text else "\n"
    changed_keys: list[str] = []
    applied_lines: list[str] = []
    applied = 0
    unapplied: list[str] = []
    pending: list[tuple[str, str, str]] = []  # (section, key, value)
    pending_index: dict[tuple[str, str], int] = {}
    for raw in upgrade_lines:
        line = str(raw).strip().split("//", 1)[0].strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip().lower()
            if has_sections and section not in section_order:
                section_order.append(section)
            continue
        match = _HDV_OP_RE.match(line)
        if not match:
            unapplied.append(line)
            continue
        key_raw, op, rhs = match.groups()
        key = key_raw.lower()
        lookup_section = section if has_sections else ""
        target = (lookup_section, key)
        old_raw = values.get(target)
        if op is None or op == "":
            new_val = rhs.strip()
        else:
            if old_raw is None:
                unapplied.append(line)
                continue
            new_val = _hdv_apply_op(old_raw, op, rhs.strip())
            if new_val is None:
                unapplied.append(line)
                continue
        if old_raw is None:
            if only_existing:
                allow_add = (allowed_new_keys is not None
                             and key in allowed_new_keys
                             and (op is None or op == ""))
                if not allow_add:
                    unapplied.append(line)
                    continue
            if target in pending_index:
                pending[pending_index[target]] = (lookup_section, key_raw,
                                                   new_val)
            else:
                pending_index[target] = len(pending)
                pending.append((lookup_section, key_raw, new_val))
            values[target] = new_val
            applied_lines.append(line)
            applied += 1
            changed_keys.append(f"[{section}]{key_raw}")
            continue
        applied_lines.append(line)
        if old_raw == new_val:
            continue
        values[target] = new_val
        dirty.add(target)
        applied += 1
        changed_keys.append(f"[{section}]{key_raw}")
    if not changed_keys:
        return base_bytes, {"applied": 0, "changed": 0, "changed_keys": [],
                            "unapplied": unapplied,
                            "applied_lines": applied_lines}
    out_lines = list(lines)
    for target in sorted(dirty):
        if target not in key_lines or target not in values:
            continue
        idx = key_lines[target][-1]
        original = out_lines[idx]
        ending = "\r\n" if original.endswith("\r\n") else (
            "\n" if original.endswith("\n") else "")
        body = original.rstrip("\r\n")
        m = re.match(
            r"^(\s*)([A-Za-z_][\w]*)\s*(?:\*|\+|\-)?\s*=\s*(.*?)(\s*(?://[^\r\n]*)?)$",
            body)
        if not m:
            continue
        indent, key_txt, _old, trailing = m.groups()
        val = values[target]
        # Only rewrite lines whose parsed value changed.
        old_clean = _old.strip()
        if old_clean == val:
            continue
        out_lines[idx] = f"{indent}{key_txt}={val}{trailing}{ending}"
    # Insert missing keys into their target sections (or append new sections).
    inserts: dict[str, list[str]] = {}
    for sec_name, key_raw, val in pending:
        inserts.setdefault(sec_name, []).append(f"{key_raw}={val}{newline}")
    for sec_name, new_lines in inserts.items():
        header_idx = None
        end_idx = len(out_lines)
        for idx, raw in enumerate(out_lines):
            m = re.match(r"^\s*\[([^\]]+)\]", raw)
            if m and m.group(1).strip().lower() == sec_name:
                header_idx = idx
                for j in range(idx + 1, len(out_lines)):
                    if re.match(r"^\s*\[([^\]]+)\]", out_lines[j]):
                        end_idx = j
                        break
                break
        if header_idx is None:
            if out_lines and not out_lines[-1].endswith(("\n", "\r")):
                out_lines[-1] += newline
            out_lines.append(f"[{sec_name.upper()}]{newline}")
            out_lines.extend(new_lines)
        else:
            if end_idx > 0 and not out_lines[end_idx - 1].endswith(("\n", "\r")):
                out_lines[end_idx - 1] += newline
            out_lines[end_idx:end_idx] = new_lines
    result = "".join(out_lines).encode("latin-1")
    return result, {"applied": applied, "changed": len(changed_keys),
                    "changed_keys": changed_keys, "unapplied": unapplied,
                    "applied_lines": applied_lines}


def _veh_upgrade_hdv_lines(veh_rel: Path, veh_data: bytes,
                           configs: dict[Path, bytes],
                           upgrade_cache: dict[Path, dict]) -> list[str]:
    """Return selected UpgradeLevel HDV lines for one `.veh` descriptor."""
    src_vals: dict[str, str] = {}
    for line in veh_data.decode("latin-1", errors="replace").splitlines():
        body = line.split("//", 1)[0]
        m = re.match(r"^\s*([A-Za-z_][\w]*)\s*=\s*(.*)$", body)
        if m:
            key = m.group(1).lower()
            value = m.group(2).strip().strip('"')
            if value or key not in src_vals:
                src_vals[key] = value
    upg_ref = src_vals.get("upgrades", "")
    if not upg_ref:
        return []
    upg_rel = _find_source_config_ref(configs, upg_ref, veh_rel)
    if upg_rel is None:
        return []
    if upg_rel not in upgrade_cache:
        upgrade_cache[upg_rel] = _parse_upgrade_file(configs[upg_rel])
    parsed = upgrade_cache[upg_rel]
    ai_class = (src_vals.get("aiupgradeclass")
                or src_vals.get("upgradeclass") or "").strip().lower()
    class_entry = parsed["classes"].get(ai_class) if ai_class else None
    ai_values = class_entry["ai"] if class_entry else {}
    out: list[str] = []
    for type_name, type_info in parsed["types"].items():
        levels = type_info.get("levels") or []
        if not levels:
            continue
        index = ai_values.get(type_name, 0)
        if not isinstance(index, int):
            try:
                index = int(index)
            except (TypeError, ValueError):
                index = 0
        if not (0 <= index < len(levels)):
            index = 0
        out.extend(levels[index].get("hdv") or [])
    return out


def _build_gen_token_map(configs: dict[Path, bytes]) -> dict[str, str]:
    """Collect fallback ``GEN=<TOKEN>=mesh`` defs (first definition order)."""
    ordered = sorted(
        (rel for rel in configs if rel.suffix.lower() == ".ini"),
        key=lambda r: (0 if "upgrade" in r.name.lower() else 1,
                       r.as_posix().lower()))
    defs: dict[str, str] = {}
    for rel in ordered:
        text = configs[rel].decode("latin-1", errors="replace")
        if "GEN=" not in text.upper():
            continue
        parsed = _parse_upgrade_file(configs[rel])
        for token, value in parsed["defaults"].items():
            defs.setdefault(token, value)
        for line in text.splitlines():
            m = re.match(r"^\s*GEN\s*=\s*<([^>]+)>\s*=\s*(.*)$", line, re.I)
            if not m:
                continue
            raw = m.group(2).strip()
            value = raw.split("//", 1)[0].strip().strip('"').strip()
            if not value or value == "//":
                continue
            defs.setdefault(m.group(1).lower(), value)
    return defs


def _veh_token_map(veh_rel: Path, veh_data: bytes,
                   configs: dict[Path, bytes],
                   upgrade_cache: dict[Path, dict],
                   default_map: dict[str, str],
                   gen_text: str | None = None) -> dict[str, str]:
    """Resolve upgrade-selected + GenString GEN tokens for one `.veh`."""
    src_vals: dict[str, str] = {}
    for line in veh_data.decode("latin-1", errors="replace").splitlines():
        body = line.split("//", 1)[0]
        m = re.match(r"^\s*([A-Za-z_][\w]*)\s*=\s*(.*)$", body)
        if m:
            key = m.group(1).lower()
            value = m.group(2).strip().strip('"')
            if value or key not in src_vals:
                src_vals[key] = value
    resolved = dict(default_map)
    gen_string = src_vals.get("genstring", "")
    if gen_text is not None:
        # Numeric tokens like <123>/<456> select GenString characters by
        # 1-based positions (corpus-observed: CRUWHT -> CRU / WHT).  F1-era
        # GEN files have no GenString and use the same token syntax to select
        # 1-based character positions from the vehicle filename stem
        # (Bg03gpxa.veh: <1234> -> Bg03, <12> -> Bg, <34> -> 03).
        fallback_text = gen_string or veh_rel.stem
        for token in _active_gen_tokens(gen_text):
            if not token.isdigit():
                continue
            chars = []
            for digit in token:
                idx = int(digit) - 1
                if 0 <= idx < len(fallback_text):
                    chars.append(fallback_text[idx])
                else:
                    chars = []
                    break
            if chars:
                resolved[token] = "".join(chars)
    upg_ref = src_vals.get("upgrades", "")
    if not upg_ref:
        return resolved
    upg_rel = _find_source_config_ref(configs, upg_ref, veh_rel)
    if upg_rel is None:
        return resolved
    if upg_rel not in upgrade_cache:
        upgrade_cache[upg_rel] = _parse_upgrade_file(configs[upg_rel])
    parsed = upgrade_cache[upg_rel]
    ai_class = (src_vals.get("aiupgradeclass")
                or src_vals.get("upgradeclass") or "").strip().lower()
    class_entry = parsed["classes"].get(ai_class) if ai_class else None
    ai_values = class_entry["ai"] if class_entry else {}
    for type_name, type_info in sorted(parsed["types"].items()):
        levels = type_info.get("levels") or []
        if not levels:
            continue
        index = ai_values.get(type_name, 0)
        if not isinstance(index, int):
            try:
                index = int(index)
            except (TypeError, ValueError):
                index = 0
        if not (0 <= index < len(levels)):
            index = 0
        resolved.update(levels[index].get("gen") or {})
    return resolved


def _active_gen_tokens(text: str) -> set[str]:
    tokens: set[str] = set()
    in_block = False
    for line in text.splitlines():
        stripped = line.strip()
        if in_block:
            if "*/" in stripped:
                in_block = False
            continue
        if stripped.startswith("//"):
            continue
        if stripped.startswith("/*"):
            if "*/" not in stripped:
                in_block = True
            continue
        for m in _GEN_MESHFILE_RE.finditer(line):
            for token in re.findall(r"<([^>]+)>", m.group(2)):
                tokens.add(token.lower())
    return tokens


def _resolve_gen_tokens(text: str, token_map: dict[str, str],
                        report: dict) -> str:
    """Replace active ``MeshFile=<TOKEN>`` references with upgrade defaults."""
    out: list[str] = []
    in_block = False
    for line in text.splitlines(keepends=True):
        stripped = line.strip()
        if in_block:
            out.append(line)
            if "*/" in stripped:
                in_block = False
            continue
        if stripped.startswith("//"):
            out.append(line)
            continue
        if stripped.startswith("/*"):
            out.append(line)
            if "*/" not in stripped:
                in_block = True
            continue

        def replace_ref(match: re.Match) -> str:
            prefix, ref = match.group(1), match.group(2)
            if "<" not in ref:
                return match.group(0)

            def repl_token(tm: re.Match) -> str:
                token = tm.group(1)
                target = token_map.get(token.lower())
                if not target:
                    return tm.group(0)
                used[token.lower()] = target
                counts[token] = counts.get(token, 0) + 1
                return target

            counts: dict[str, int] = {}
            used: dict[str, str] = {}
            new_ref = re.sub(r"<([^>]+)>", repl_token, ref)
            for token, count in counts.items():
                report["resolved_gen_tokens"][token] = \
                    report["resolved_gen_tokens"].get(token, 0) + count
            report["gen_token_choices"].update(used)
            return prefix + new_ref

        out.append(_GEN_MESHFILE_RE.sub(
            replace_ref, line))
    return "".join(out)


def _rewrite_mesh_extensions(text: str) -> str:
    """Rewrite CAS ``MeshFile=`` refs ending .mts/.vrl to converted .gmt."""
    out: list[str] = []
    for line in text.splitlines(keepends=True):
        m = re.match(
            r"^(\s*(?:<[^>]+>\s*)*MeshFile\s*=\s*)(\S+?)\.(?:mts|vrl)"
            r"(?=\s|$|//)", line, re.I)
        if m:
            line = m.group(1) + m.group(2) + ".gmt" + line[m.end():]
        out.append(line)
    return "".join(out)


def _expand_includes(path: Path | None, data: bytes,
                     seen: frozenset = frozenset(), *,
                     vfs=None, rel: Path | None = None) -> bytes:
    """Expand nested `.car`/`.inccar` include chains.

    Nine Race07 `.inccar` files (Caterham, RadicalSR3, RadicalSR4) include
    another `.inccar`; a single-pass expansion left a live `include=` line in
    the converted `.car` and failed structural validation. With a
    :class:`SourceVFS`, includes resolve through loose/overlay/embedded virtual
    entries too (including case-insensitive and parent-relative paths).
    """
    lines = data.decode("latin-1").splitlines(keepends=True)
    out: list[str] = []

    def append_include(expanded: bytes, directive: str,
                       next_line: str | None) -> None:
        child_text = expanded.decode("latin-1")
        out.append(child_text)
        # The include directive occupied a complete parent line. If the
        # included payload has no final terminator, retain that boundary so
        # the next parent line cannot become part of a final comment/value.
        if (next_line is not None and next_line.strip() and child_text and
                not child_text.endswith(("\r", "\n"))):
            if directive.endswith("\r\n"):
                out.append("\r\n")
            elif directive.endswith("\n"):
                out.append("\n")
            elif directive.endswith("\r"):
                out.append("\r")

    for index, line in enumerate(lines):
        match = re.match(r"^\s*include\s*=\s*(.+?)\s*$", line, re.I)
        if match:
            include_ref = match.group(1)
            if vfs is not None and rel is not None:
                entry, _info = vfs.lookup(include_ref, from_rel=rel)
                if entry is not None:
                    key = ("vfs", entry.rel.as_posix().lower())
                    if key not in seen:
                        child = frozenset(seen | {key})
                        append_include(_expand_includes(
                            entry.path, _decrypt(entry.read()), child,
                            vfs=vfs, rel=entry.rel), line,
                            lines[index + 1] if index + 1 < len(lines) else None)
                continue
            if path is not None:
                included = (path.parent /
                            include_ref.replace("\\", "/")).resolve()
                if included.is_file() and included not in seen:
                    child = frozenset(seen | {included})
                    append_include(_expand_includes(
                        included, _decrypt(included.read_bytes()), child,
                        vfs=vfs), line,
                        lines[index + 1] if index + 1 < len(lines) else None)
            continue
        out.append(line)
    return "".join(out).encode("latin-1")


def convert_car(source: str | Path, target: str | Path,
                asset_index=None, *, content_root=None,
                source_overlays=None, embedded_exe=None,
                auto_embedded: bool = True,
                prefer_embedded: bool = False,
                prefer_overlay: bool = False) -> dict:
    """Convert one ISIMotor car directory into a GTR2 car directory.

    ``content_root`` optionally names an explicit vehicle-content root (for
    example ``GameData/Vehicles``) used when resolving shared MAS archives in
    relocated/mod layouts. ``embedded_exe``/``source_overlays`` supply missing
    config payloads from a GSC-family EXE or caller overlay; embedded EXE
    discovery is automatic for standard ``GameData/Vehicles`` source trees.
    """
    src = Path(source)
    dst = Path(target)
    if not src.is_dir():
        return {"error": "source not a directory"}
    name = src.name
    dst.mkdir(parents=True, exist_ok=True)
    from source_vfs import SourceVFS
    try:
        vfs = SourceVFS.from_source(
            src, overlays=source_overlays, embedded_exe=embedded_exe,
            auto_embedded=auto_embedded, prefer_embedded=prefer_embedded,
            prefer_overlay=prefer_overlay)
    except (OSError, ValueError) as exc:
        return {"error": str(exc)}
    report = {"car": name, "meshes": 0, "failed_meshes": [],
              "archive_members": 0, "car_stubs": 0, "adapted": {},
              "resolved_corpus": [], "resolved_search": [],
              "resolved_tires": [], "resolved_shared_refs": [],
              "ambiguous_shared_refs": [],
              "resolved_textures": [], "unresolved_shared_refs": [],
              "unresolved_textures": [], "unresolved_cas_refs": [],
              "conflicting_duplicates": [], "stage_name_fixes": 0,
              "texture_param_fixes": 0,
              "textures": 0, "materials": 0, "animations": 0,
              "converted_formats": {}, "configs_copied": 0,
              "veh_converted": 0, "cockpit_keys_merged": 0,
              "synthesized_keys": {}, "derived_keys": {},
              "approximated_keys": {}, "fallback_keys": {},
              "dropped_keys": {}, "unresolved_hdc_refs": [],
              "derived_hdc_keys": [], "dropped_hdc_keys": [],
              "stock_shared_hdc_refs": [],
              "unresolved_veh_refs": [], "unresolved_mas_refs": [],
              "ambiguous_mas_refs": [],
              "resolved_external_mas": [], "resolved_mas_refs": [],
              "failed_configs": [], "resolved_gen_tokens": {},
              "gen_token_choices": {}, "skipped_unreferenced_gen": 0,
              "vehicle_cas_variants": [],
              "upgrade_hdv_variants": [], "upgrade_engine_variants": [],
              "unresolved_upgrade_hdv": [],
              "unresolved_upgrade_hdv_by_class": {},
              "unresolved_cas_ref_classes": {},
              "dropped_key_provenance": {},
              "synthesized_engine_configs": [],
              "source_overlays": vfs.provenance_summary()}
    materials: set[str] = set()

    archive_entries: dict[str, tuple[str, bytes]] = {}
    configs: dict[Path, bytes] = {}
    source_paths: dict[Path, Path | None] = {}
    source_archives: list[str] = []
    mas_by_rel: dict[str, Path] = {}
    mas_by_name: dict[str, list[Path]] = {}
    mas_member_names: set[str] = set()
    proven_template_members: list[dict] = []
    source_stem_origins: list[dict] = []
    available_image_stems: set[str] = set()

    def _collect_archive_image_stems(archive_path: Path) -> None:
        try:
            _mt, arc_entries = mas_tool.read_archive(
                archive_path, read_data=False)
        except Exception:
            return
        for arc_entry in arc_entries:
            if Path(arc_entry.name).suffix.lower() in _IMAGE_EXT:
                available_image_stems.add(
                    Path(arc_entry.name).stem.lower())

    for src_entry in vfs.files():
        rel = src_entry.rel
        suffix = rel.suffix.lower()
        if suffix in _IMAGE_EXT:
            available_image_stems.add(rel.stem.lower())
        elif suffix in (".mas", ".gtr", ".gtl", ".bmw"):
            src_path = src_entry.path
            if src_path is not None and Path(src_path).is_file():
                _collect_archive_image_stems(Path(src_path))
    # Shared archives resolved from Teams-root ancestors (e.g. GTR1
    # stex.gtr / TALENT.GTR) are outside the car tree; include their image
    # stems so GTR1 animated texture bases resolve to an existing frame.
    _scan_cur = src
    for _depth in range(7):
        if _scan_cur.name.lower() == "gamedata":
            break
        if _scan_cur.parent == _scan_cur:
            break
        _scan_cur = _scan_cur.parent
        if _scan_cur.name.lower() in ("teams", "vehicles"):
            try:
                _children = list(_scan_cur.iterdir())
            except OSError:
                _children = []
            for _child in _children:
                try:
                    is_archive = (_child.is_file()
                                  and _child.suffix.lower() in (
                                      ".mas", ".gtr", ".gtl", ".bmw"))
                except OSError:
                    is_archive = False
                if is_archive:
                    _collect_archive_image_stems(_child)
        if _scan_cur.name.lower() == "gamedata":
            break

    for entry in vfs.files():
        path = entry.path
        rel = entry.rel
        data = _decrypt(entry.read())
        suffix = rel.suffix.lower()
        if suffix in (".mas", ".gtr", ".gtl", ".bmw"):
            # Car content is often packed in MAS archives: convert their mesh
            # members (MTS/GMT/VRL) and keep each as a separate .gtr that the
            # .cas references.
            import track_to_gtr2
            import tempfile
            rel_dir = rel.parent
            archive_target = dst / rel_dir / (rel.stem + ".gtr")
            if archive_target.parent == dst and \
                    archive_target.name.lower() == f"{name}.gtr".lower():
                archive_target = dst / (rel.stem + "_src.gtr")
            archive_target.parent.mkdir(parents=True, exist_ok=True)
            if path is not None:
                source_archive_sha256 = hashlib.sha256(
                    Path(path).read_bytes()).hexdigest()
                arc_report = track_to_gtr2.convert_mas(
                    path, archive_target, image_stems=available_image_stems,
                    collect_template_provenance=True)
                member_names = _collect_mas_member_names(path)
            else:
                with tempfile.TemporaryDirectory(prefix="gtr2_embedded_") as td:
                    temp_path = Path(td) / (rel.name or "embedded.mas")
                    temp_path.write_bytes(entry.read())
                    arc_report = track_to_gtr2.convert_mas(
                        temp_path, archive_target,
                        image_stems=available_image_stems,
                        collect_template_provenance=True)
                    member_names = _collect_mas_member_names(temp_path)
            source_rel = rel
            target_rel = archive_target.relative_to(dst)
            if (path is not None and hashlib.sha256(
                    Path(path).read_bytes()).hexdigest() == source_archive_sha256):
                source_stem_origins.append({
                    "source": str(path), "target": target_rel.as_posix(),
                    "source_sha256": source_archive_sha256,
                    "outcomes": arc_report.get("member_outcomes", [])})
            for proof in arc_report.get("proven_template_fallback_members", []):
                proven_template_members.append({
                    **proof, "target_archive": target_rel.as_posix()})
            report.setdefault("source_archives", {})[rel.name] = {
                "converted": arc_report["converted"],
                "failed": arc_report["failed"],
                "written": arc_report["written"]}
            if arc_report.get("failed"):
                report["failed_meshes"].append(
                    f"{rel.as_posix()}: {arc_report['failed']} failed member(s)")
                report.setdefault("failed_archive_members", []).append({
                    "archive": rel.as_posix(),
                    "failed": arc_report["failed"],
                })
            report["meshes"] += arc_report["converted"]
            report["archive_members"] += arc_report["written"]
            source_archives.append(
                target_rel.as_posix().replace("/", "\\"))
            mas_by_rel[source_rel.as_posix().lower()] = target_rel
            mas_by_name.setdefault(rel.name.lower(), []).append(target_rel)
            mas_member_names |= member_names
        elif suffix in (".gmt", ".mts", ".vrl"):
            import gmt_layout
            if suffix != ".gmt" or not gmt_layout.is_new(data):
                import track_to_gtr2
                converted = track_to_gtr2._convert_member_bytes(
                    rel.name, data, image_stems=available_image_stems)
                if converted is None:
                    report["failed_meshes"].append(str(src / rel))
                    continue
                data = converted
            try:
                gmt = parse_gmt(rel.name, data=data)
            except Exception:
                report["failed_meshes"].append(str(src / rel))
                continue
            materials.update(m.name for m in gmt.materials if m.name)
            report["meshes"] += 1
            member_name = (Path(rel.name).stem + ".gmt"
                           if suffix != ".gmt" else rel.name)
            _add_archive(archive_entries, member_name, data, report)
        elif suffix in _IMAGE_EXT:
            report["textures"] += 1
            _add_archive(archive_entries, rel.name, data, report)
        else:
            configs[rel] = data
            source_paths[rel] = path
            if suffix == ".ani":
                report["animations"] += 1
    report["materials"] = len(materials)

    for _gen_rel, _gen_data in _ancestor_graphics_gen_configs(configs, src).items():
        configs.setdefault(_gen_rel, _gen_data)
        report.setdefault("ancestor_graphics_gen", []).append(_gen_rel.as_posix())
    for _tbc_rel, _tbc_data in _ancestor_tire_brand_configs(configs, src).items():
        configs.setdefault(_tbc_rel, _tbc_data)
        report.setdefault("ancestor_tire_brand", []).append(_tbc_rel.as_posix())

    # Pull config files referenced outside the model root (e.g. STCC/WTCC
    # variant teams whose .inccar points at a shared series .hdc/.aud/.cam,
    # or an external .hdc that needs its companion .eng/.sp). Copy them to
    # the converted car root and remember the source refs so expanded .car
    # files point at the package-local copies.
    external_ref_targets: dict[str, Path] = {}
    external_source_targets: dict[str, Path] = {}
    resolved_external_configs: list[dict] = []
    report["resolved_external_configs"] = resolved_external_configs
    report.setdefault("resolved_external_car_refs", [])
    _CAR_REF_KEYS = {
        "hdvehicle": (".hdc",),
        "sounds": (".aud",),
        "camerafile": (".cam",),
        "headphysics": (".hed",),
    }
    _HDC_COMPANION_KEYS = {
        "normal": (".eng", ".ini", ".hdv"),
        "restrictorplate": (".eng", ".ini", ".hdv"),
        "physicalmodelfile": (".sp", ".pm"),
    }
    initial_config_rels = set(configs)
    external_rels: set[Path] = set()

    def _ref_bases(from_rel: Path) -> list[Path]:
        bases: list[Path] = []
        srcfile = source_paths.get(from_rel)
        if srcfile is not None:
            bases.append(srcfile.parent)
        bases.append(src / from_rel.parent)
        bases.append(src)
        uniq: list[Path] = []
        for base in bases:
            if base not in uniq:
                uniq.append(base)
        return uniq

    def _find_external_file(raw: str, from_rel: Path,
                            exts: tuple[str, ...]) -> Path | None:
        clean = _clean_ref_value(raw).replace("\\", "/")
        if not clean or clean.lower() in ("none", "null"):
            return None
        base_name = clean.rsplit("/", 1)[-1].lower()
        if base_name in _GTR2_SHARED_CAR_FILES:
            return None
        candidates = [clean]
        if not Path(clean).suffix:
            candidates = [clean + ext for ext in exts]
        elif exts and Path(clean).suffix.lower() not in exts:
            candidates.extend(clean + ext for ext in exts)
        for base in _ref_bases(from_rel):
            for cand in candidates:
                try:
                    found = _ci_resolve(base, cand)
                except OSError:
                    found = None
                if found is not None and found.is_file():
                    return found
        if "/" in clean:
            return None
        # Bare filenames (e.g. GearFile=WTCC_ratios.grb) may live in the
        # series folder above a model root; search ancestors up to GameData.
        want_names = {Path(clean).name.lower()}
        if not Path(clean).suffix:
            want_names |= {w + ext for w in list(want_names) for ext in exts}
        cur = _ref_bases(from_rel)[0]
        for _ in range(6):
            try:
                matches = [x for x in cur.iterdir()
                           if x.is_file() and x.name.lower() in want_names]
            except OSError:
                matches = []
            if matches:
                return sorted(matches)[0]
            if cur.parent == cur or cur.name.lower() == "gamedata":
                break
            cur = cur.parent
        return None

    def _register_external(found: Path, data: bytes) -> tuple[Path, bool]:
        base_rel = Path(found.name)
        existing_rel = None
        for rel in configs:
            if rel.as_posix().lower() == base_rel.as_posix().lower():
                existing_rel = rel
                break
        if existing_rel is not None and configs[existing_rel] == data:
            return existing_rel, False
        target_rel = base_rel
        n = 2
        used = {r.as_posix().lower() for r in configs}
        while target_rel.as_posix().lower() in used:
            target_rel = Path(
                f"{base_rel.stem}__shared{n}{base_rel.suffix}")
            n += 1
        configs[target_rel] = data
        source_paths[target_rel] = found
        used.add(target_rel.as_posix().lower())
        return target_rel, True

    scan_suffixes = {".car", ".inccar", ".veh", ".hdc", ".hdv"}
    external_queue = [r for r in list(configs)
                      if r.suffix.lower() in scan_suffixes]
    processed_configs: set[Path] = set()
    while external_queue:
        from_rel = external_queue.pop(0)
        if from_rel in processed_configs:
            continue
        processed_configs.add(from_rel)
        suffix = from_rel.suffix.lower()
        keys = (_CAR_REF_KEYS if suffix in (".car", ".inccar", ".veh")
                else _HDC_COMPANION_KEYS)
        text = configs[from_rel].decode("latin-1", errors="replace")
        for line in text.splitlines():
            body = line.split("//", 1)[0]
            m = re.match(r"^\s*([A-Za-z_]\w*)\s*=\s*(.*)$", body)
            if not m:
                continue
            key = m.group(1).lower()
            if key not in keys:
                continue
            raw = _clean_ref_value(m.group(2))
            if not raw or raw.lower() in ("none", "null"):
                continue
            if from_rel not in external_rels:
                local_match = _find_source_config_ref(
                    configs, raw, from_rel)
                if local_match is not None and local_match in initial_config_rels:
                    continue
            exts = keys[key]
            found = _find_external_file(raw, from_rel, exts)
            if found is None:
                continue
            resolved_key = found.resolve().as_posix().lower()
            target_rel = external_source_targets.get(resolved_key)
            if target_rel is None:
                ext_data = _decrypt(found.read_bytes())
                target_rel, added = _register_external(found, ext_data)
                external_source_targets[resolved_key] = target_rel
                if added:
                    external_rels.add(target_rel)
                    resolved_external_configs.append({
                        "from": from_rel.as_posix(),
                        "key": key,
                        "ref": raw,
                        "source": str(found),
                        "target": target_rel.as_posix(),
                    })
                    if target_rel.suffix.lower() in scan_suffixes:
                        external_queue.append(target_rel)
            norm = raw.replace("\\", "/").lstrip("./").lower()
            external_ref_targets.setdefault(norm, target_rel)

    def _lookup_external_target(raw: str, rel: Path) -> Path | None:
        clean = _clean_ref_value(raw)
        if not clean:
            return None
        norm = clean.replace("\\", "/").lstrip("./").lower()
        mapped = external_ref_targets.get(norm)
        if mapped is not None:
            return mapped
        for base in _ref_bases(rel):
            try:
                found = _ci_resolve(base, clean.replace("\\", "/"))
            except OSError:
                found = None
            if found is not None and found.is_file():
                return external_source_targets.get(
                    found.resolve().as_posix().lower())
        return None

    def _rewrite_car_external_refs(text: str,
                                   rel: Path) -> tuple[str, int]:
        out: list[str] = []
        changed = 0
        for line in text.splitlines(keepends=True):
            body = line.rstrip("\r\n")
            ending = line[len(body):]
            m = re.match(
                r"^(\s*)([A-Za-z_]\w*)(\s*=\s*)(.*)$", body)
            if not m or m.group(2).lower() not in _CAR_REF_KEYS:
                out.append(line)
                continue
            indent, key, eq, rest = m.groups()
            _val, trailing = _split_gdb_parts(rest)
            raw = _clean_ref_value(rest)
            target = _lookup_external_target(raw, rel)
            if target is None:
                out.append(line)
                continue
            out.append(
                f"{indent}{key}{eq}{target.name}{trailing}{ending}")
            changed += 1
        return "".join(out), changed

    # Older rFactor-lineage cars (F1 2001/F1 2002) embed the engine torque
    # curve in each vehicle's [ENGINE] HDV block and ship no standalone .eng.
    # Extract each block as a synthetic engine source (the normal .eng adapter
    # fills the remaining GTR2 keys from the stock template).
    if not any(_classify_config(rel, data) == ".eng"
               for rel, data in configs.items()):
        used_rels = {r.as_posix().lower() for r in configs}
        for rel in sorted(list(configs), key=lambda r: r.as_posix().lower()):
            if rel.suffix.lower() != ".hdv":
                continue
            payload = _hdv_engine_payload(configs[rel])
            if payload is None:
                continue
            target_rel = rel.with_suffix(".eng")
            if target_rel.as_posix().lower() in used_rels:
                continue
            configs[target_rel] = payload
            source_paths[target_rel] = None
            used_rels.add(target_rel.as_posix().lower())
            report["synthesized_engine_configs"].append({
                "source": rel.as_posix(),
                "target": target_rel.as_posix(),
                "rpm_torque_points":
                    payload.lower().count(b"rpmtorque="),
            })

    config_roles: dict[Path, str] = {}
    target_rel_of: dict[Path, Path] = {}
    for rel, data in configs.items():
        role = _classify_config(rel, data)
        config_roles[rel] = role
        target_rel_of[rel] = _target_rel_for_role(rel, role)

    # Plan per-vehicle `.cas` variants for upgrade-selected GEN tokens.
    default_gen_token_map = _build_gen_token_map(configs)
    upgrade_cache: dict[Path, dict] = {}
    veh_cas_targets: dict[Path, Path] = {}
    gen_cas_jobs: dict[Path, dict[Path, tuple[dict[str, str], Path | None]]] = {}
    used_cas_paths: set[str] = set()
    variant_cache: dict[Path, dict[tuple, Path]] = {}
    for rel, data in configs.items():
        if rel.suffix.lower() != ".veh":
            continue
        veh_vals: dict[str, str] = {}
        for line in data.decode("latin-1", errors="replace").splitlines():
            body = line.split("//", 1)[0]
            m = re.match(r"^\s*([A-Za-z_][\w]*)\s*=\s*(.*)$", body)
            if m:
                key = m.group(1).lower()
                value = m.group(2).strip()
                if value or key not in veh_vals:
                    veh_vals[key] = value
        graphics_ref = veh_vals.get("graphics")
        if not graphics_ref:
            continue
        gen_rel = _find_source_config_ref(configs, graphics_ref, rel)
        if gen_rel is None or gen_rel.suffix.lower() != ".gen":
            continue
        gen_text = configs[gen_rel].decode("latin-1", errors="replace")
        resolved = _veh_token_map(
            rel, data, configs, upgrade_cache, default_gen_token_map,
            gen_text=gen_text)
        active = _active_gen_tokens(gen_text)
        differs = any(
            token in active and resolved.get(token) != default_gen_token_map.get(token)
            for token in resolved) or any(
            token in active and token not in default_gen_token_map
            for token in resolved)
        default_target = target_rel_of[gen_rel]
        if not differs:
            target_rel = default_target
            veh_cas_targets[rel] = target_rel
            used_cas_paths.add(target_rel.as_posix().lower())
            gen_cas_jobs.setdefault(gen_rel, {}).setdefault(
                target_rel, (default_gen_token_map, None))
            continue
        sig = tuple(sorted(resolved.items()))
        cache = variant_cache.setdefault(gen_rel, {})
        if sig in cache:
            target_rel = cache[sig]
        else:
            base_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", rel.stem) or "veh"
            candidate = default_target.with_name(
                f"{default_target.stem}__{base_name}.cas")
            n = 1
            while candidate.as_posix().lower() in used_cas_paths:
                n += 1
                candidate = default_target.with_name(
                    f"{default_target.stem}__{base_name}_{n}.cas")
            target_rel = candidate
            cache[sig] = target_rel
            used_cas_paths.add(target_rel.as_posix().lower())
            gen_cas_jobs.setdefault(gen_rel, {})[target_rel] = (resolved, rel)
        veh_cas_targets[rel] = target_rel

    # Plan per-vehicle `.hdc`/`.eng` physics variants for upgrade-selected HDV
    # lines. Upgrade HDV blocks can touch base HDV sections and the referenced
    # engine .ini keys (e.g. [ENGINE] EngineInertia/GeneralTorqueMult).
    veh_hdc_targets: dict[Path, Path] = {}
    hdv_variant_jobs: dict[
        Path, dict[Path, tuple[bytes, dict, Path, dict[Path, Path]]]] = {}
    eng_variant_jobs: dict[Path, dict[Path, tuple[bytes, dict, Path]]] = {}
    used_hdc_paths = {
        target_rel_of[r].as_posix().lower()
        for r in configs if config_roles.get(r) == ".hdc"
    }
    used_eng_paths = {
        target_rel_of[r].as_posix().lower()
        for r in configs if config_roles.get(r) == ".eng"
    }
    hdv_variant_cache: dict[Path, dict[str, Path]] = {}
    eng_variant_cache: dict[Path, dict[str, Path]] = {}

    def _engine_configs_for_hdv(hdv_rel: Path, hdv_data: bytes) -> list[Path]:
        vals: dict[str, str] = {}
        for line in hdv_data.decode("latin-1", errors="replace").splitlines():
            body = line.split("//", 1)[0]
            m = re.match(r"^\s*([A-Za-z_][\w]*)\s*=\s*(.*)$", body)
            if m:
                vals[m.group(1).lower()] = m.group(2).strip().strip('"')
        out: list[Path] = []
        for key in ("normal", "restrictorplate"):
            raw = vals.get(key)
            if not raw or raw.lower() in ("none", "null"):
                continue
            found = _find_source_config_ref(configs, raw, hdv_rel)
            if found is not None and config_roles.get(found) == ".eng" \
                    and found not in out:
                out.append(found)
        if not out:
            engines = [r for r in configs if config_roles.get(r) == ".eng"]
            if len(engines) == 1:
                out.append(engines[0])
        return out

    def _variant_target(default_target: Path, veh_rel: Path,
                        suffix: str, used: set[str]) -> Path:
        base_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", veh_rel.stem) or "veh"
        candidate = default_target.with_name(
            f"{default_target.stem}__{base_name}{suffix}")
        n = 1
        while candidate.as_posix().lower() in used:
            n += 1
            candidate = default_target.with_name(
                f"{default_target.stem}__{base_name}_{n}{suffix}")
        return candidate

    templates = _find_gtr2_templates()
    template_key_sets = {suffix: _config_key_names(data)
                         for suffix, data in templates.items()}
    allowed_hdc_keys = template_key_sets.get(".hdc", set())
    allowed_eng_keys = template_key_sets.get(".eng", set())

    for rel, data in configs.items():
        if rel.suffix.lower() != ".veh":
            continue
        veh_vals: dict[str, str] = {}
        for line in data.decode("latin-1", errors="replace").splitlines():
            body = line.split("//", 1)[0]
            m = re.match(r"^\s*([A-Za-z_][\w]*)\s*=\s*(.*)$", body)
            if m:
                key = m.group(1).lower()
                value = m.group(2).strip()
                if value or key not in veh_vals:
                    veh_vals[key] = value
        hdv_ref = veh_vals.get("hdvehicle")
        if not hdv_ref:
            continue
        hdv_rel = _find_source_config_ref(configs, hdv_ref, rel)
        if hdv_rel is None or hdv_rel.suffix.lower() != ".hdv":
            continue
        default_target = target_rel_of[hdv_rel]
        hdv_lines = _veh_upgrade_hdv_lines(
            rel, data, configs, upgrade_cache)
        if not hdv_lines:
            veh_hdc_targets[rel] = default_target
            continue
        new_hdv, hdv_detail = apply_hdv_upgrade(
            configs[hdv_rel], hdv_lines, only_existing=True,
            allowed_new_keys=allowed_hdc_keys)
        handled_lines = set(hdv_detail.get("applied_lines") or [])
        eng_changes: dict[Path, Path] = {}
        for eng_rel in _engine_configs_for_hdv(hdv_rel, configs[hdv_rel]):
            new_eng, eng_detail = apply_hdv_upgrade(
                configs[eng_rel], hdv_lines, only_existing=True,
                allowed_new_keys=allowed_eng_keys)
            handled_lines.update(eng_detail.get("applied_lines") or [])
            if new_eng == configs[eng_rel] or not eng_detail.get("changed"):
                continue
            esig = hashlib.sha256(new_eng).hexdigest()
            ecache = eng_variant_cache.setdefault(eng_rel, {})
            if esig in ecache:
                eng_target = ecache[esig]
            else:
                eng_target = _variant_target(
                    target_rel_of[eng_rel], rel, ".eng", used_eng_paths)
                ecache[esig] = eng_target
                used_eng_paths.add(eng_target.as_posix().lower())
                eng_variant_jobs.setdefault(eng_rel, {})[eng_target] = (
                    new_eng, eng_detail, rel)
            eng_changes[eng_rel] = eng_target
        unhandled = [line for line in hdv_detail.get("unapplied", [])
                     if line not in handled_lines]
        if unhandled:
            classified = _classify_unresolved_upgrade_lines(
                unhandled, allowed_hdc_keys | allowed_eng_keys)
            report["unresolved_upgrade_hdv"].append({
                "vehicle": rel.as_posix(),
                "line_count": len(unhandled),
                "lines": unhandled[:10],
                "by_class": classified["by_class"],
                "samples": classified["samples"],
            })
            for cls_name, count in classified["by_class"].items():
                agg = report["unresolved_upgrade_hdv_by_class"]
                agg[cls_name] = agg.get(cls_name, 0) + count
        hdv_changed = (new_hdv != configs[hdv_rel]
                       and hdv_detail.get("changed"))
        if not hdv_changed and not eng_changes:
            veh_hdc_targets[rel] = default_target
            continue
        sig_parts = [hashlib.sha256(new_hdv).hexdigest()]
        for eng_rel, eng_target in sorted(
                eng_changes.items(), key=lambda item: item[0].as_posix().lower()):
            sig_parts.append(f"{eng_rel.as_posix().lower()}={eng_target.as_posix().lower()}")
        sig = "|".join(sig_parts)
        cache = hdv_variant_cache.setdefault(hdv_rel, {})
        if sig in cache:
            target_rel = cache[sig]
        else:
            target_rel = _variant_target(
                default_target, rel, ".hdc", used_hdc_paths)
            cache[sig] = target_rel
            used_hdc_paths.add(target_rel.as_posix().lower())
            hdv_variant_jobs.setdefault(hdv_rel, {})[target_rel] = (
                new_hdv, hdv_detail, rel, eng_changes)
        veh_hdc_targets[rel] = target_rel

    # Expand .car includes into standalone files.
    car_files = {}    # Expand .car includes into standalone files.
    car_files = {}
    for rel, data in configs.items():
        if rel.suffix.lower() != ".car":
            continue
        source_file = source_paths.get(rel)
        if source_file is not None and source_file.is_file():
            source_file = source_file.resolve()
            car_files[rel] = _expand_includes(
                source_file, data, frozenset({("disk", source_file)}),
                vfs=vfs, rel=rel)
        else:
            car_files[rel] = _expand_includes(
                None, data, frozenset({("vfs", rel.as_posix().lower())}),
                vfs=vfs, rel=rel)
        report["car_stubs"] += 1

    # A shared source CAS may refer to different same-named archives in the
    # consuming CARs' team directories.  Specialize only when each consumer
    # has an exact local candidate and the source archive bytes differ.
    car_cas_variants: dict[Path, list[tuple[Path, Path]]] = {}
    car_cas_targets: dict[Path, Path] = {}
    car_cas_expected_mounts: dict[Path, dict[str, Path]] = {}
    consumers_by_cas: dict[Path, list[Path]] = {}
    uncertain_car_refs: list[Path] = []
    for car_rel, payload in car_files.items():
        refs = re.findall(r"(?im)^[^\S\r\n]*Graphics[^\S\r\n]*=[^\S\r\n]*([^\r\n]+)",
                          payload.decode("latin-1"))
        if len(refs) != 1:
            uncertain_car_refs.append(car_rel)
            continue
        raw = _clean_ref_value(refs[0])
        target = _find_source_config_ref(configs, raw, car_rel)
        if target is not None and target.suffix.lower() == ".cas":
            # A basename-only fallback cannot identify one of several CASes.
            same_name = [p for p in configs if p.name.lower() == target.name.lower()
                         and p.suffix.lower() == ".cas"]
            if len(same_name) == 1:
                consumers_by_cas.setdefault(target, []).append(car_rel)
            else:
                uncertain_car_refs.append(car_rel)
        else:
            uncertain_car_refs.append(car_rel)

    reserved_cas = {p.as_posix().lower() for p in configs}
    reserved_cas.update(p.as_posix().lower() for p in target_rel_of.values())
    reserved_cas_names = {p.name.lower() for p in configs if p.suffix.lower() in (".cas", ".gen")}
    for cas_rel, consumers in consumers_by_cas.items():
        if len(consumers) < 2:
            continue
        text = configs[cas_rel].decode("latin-1")
        refs = []
        for raw in re.findall(r"(?im)^[^\S\r\n]*MASFile[^\S\r\n]*=[^\S\r\n]*([^\r\n]+)", text):
            ref = _clean_ref_value(raw).replace("\\", "/")
            if "/" not in ref and len(mas_by_name.get(ref.lower(), [])) > 1:
                refs.append(ref)
        if not refs:
            continue
        selections: dict[Path, list[tuple[str, Path, str]]] = {}
        for car_rel in consumers:
            chosen = []
            for ref in refs:
                entry, info = vfs.lookup(ref, from_rel=car_rel,
                                         allow_basename_fallback=False)
                # Require direct team ownership, rather than an ancestor or
                # lexical basename fallback whose winner is not proven.
                if entry is None or entry.rel.parent.as_posix().lower() != car_rel.parent.as_posix().lower():
                    continue
                if any(note.lower().startswith(entry.rel.as_posix().lower() + ":")
                       for note in vfs.collisions):
                    raise ValueError(f"ambiguous case-colliding team archive: {entry.rel}")
                chosen.append((ref, entry.rel, hashlib.sha256(entry.read()).hexdigest()))
            selections[car_rel] = chosen
        if any(len(selections[c]) != len(refs) for c in consumers):
            raise ValueError(f"unresolved per-car archive ambiguity in {cas_rel}")
        if not any(len({dict((ref.lower(), digest) for ref, _path, digest in selections[c])[ref.lower()]
                        for c in consumers}) > 1 for ref in refs):
            continue
        if uncertain_car_refs:
            raise ValueError(f"uncertain CAR Graphics consumers: {uncertain_car_refs}")
        jobs = []
        for car_rel in sorted(consumers, key=lambda p: p.as_posix().lower()):
            basename = re.sub(r"[^A-Za-z0-9_.-]+", "_", car_rel.stem) or "car"
            target = cas_rel.with_name(f"{cas_rel.stem}__{basename}.cas")
            n = 1
            while (target.as_posix().lower() in reserved_cas or
                   target.name.lower() in reserved_cas_names):
                n += 1
                target = cas_rel.with_name(f"{cas_rel.stem}__{basename}_{n}.cas")
            reserved_cas.add(target.as_posix().lower())
            reserved_cas_names.add(target.name.lower())
            car_cas_targets[car_rel] = target
            expected = {}
            for ref, source_rel, _digest in selections[car_rel]:
                mapped = mas_by_rel.get(source_rel.as_posix().lower())
                if mapped is None:
                    raise ValueError(f"missing converted team archive for {source_rel}")
                expected[ref.lower()] = mapped
            car_cas_expected_mounts[target] = expected
            jobs.append((target, car_rel))
            report.setdefault("car_cas_variants", []).append({
                "vehicle": car_rel.as_posix(), "source": cas_rel.as_posix(),
                "target": target.as_posix(),
                "archives": [{"ref": ref, "source": path.as_posix(), "sha256": digest}
                             for ref, path, digest in selections[car_rel]],
            })
        car_cas_variants[cas_rel] = jobs

    # External shared MAS references (e.g. vehicle_commonmaps.mas) are
    # converted once per target tree and mapped to a local .gtr.
    used_archive_rel = {p.as_posix().lower() for p in mas_by_rel.values()}
    used_archive_rel.add(f"{name}.gtr".lower())
    external_mas_cache: dict[str, Path] = {}
    ancestors: list[Path] = [src]
    cur = src
    while cur.name.lower() != "gamedata" and cur.parent != cur \
            and len(ancestors) < 7:
        cur = cur.parent
        ancestors.append(cur)
        if cur.name.lower() == "gamedata":
            break
    search_roots: list[Path] = []
    if content_root is not None:
        search_roots.append(Path(content_root))
    for base_dir in ancestors:
        if base_dir not in search_roots:
            search_roots.append(base_dir)

    def _convert_external_mas(path: Path) -> Path:
        key = path.resolve().as_posix().lower()
        if key in external_mas_cache:
            return external_mas_cache[key]
        import track_to_gtr2
        stem = path.stem
        target_rel = Path(stem + ".gtr")
        n = 1
        while target_rel.as_posix().lower() in used_archive_rel:
            n += 1
            target_rel = Path(f"{stem}_shared{n if n > 2 else ''}.gtr")
        archive_target = dst / target_rel
        archive_target.parent.mkdir(parents=True, exist_ok=True)
        source_archive_sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
        arc_report = track_to_gtr2.convert_mas(
            path, archive_target, image_stems=available_image_stems,
            collect_template_provenance=True)
        for proof in arc_report.get("proven_template_fallback_members", []):
            proven_template_members.append({
                **proof, "target_archive": target_rel.as_posix()})
        if hashlib.sha256(path.read_bytes()).hexdigest() == source_archive_sha256:
            source_stem_origins.append({
                "source": str(path), "target": target_rel.as_posix(),
                "source_sha256": source_archive_sha256,
                "outcomes": arc_report.get("member_outcomes", [])})
        used_archive_rel.add(target_rel.as_posix().lower())
        external_mas_cache[key] = target_rel
        mas_member_names.update(_collect_mas_member_names(path))
        report["resolved_external_mas"].append(
            {"source": str(path), "target": target_rel.as_posix(),
             "converted": arc_report["converted"],
             "failed": arc_report["failed"],
             "written": arc_report["written"]})
        report["meshes"] += arc_report["converted"]
        report["archive_members"] += arc_report["written"]
        report.setdefault("source_archives", {})[
            f"shared:{path.name}"] = {
                "converted": arc_report["converted"],
                "failed": arc_report["failed"],
                "written": arc_report["written"]}
        return target_rel

    def _find_local_mas(ref: str, from_rel: Path | None) -> Path | None:
        clean = _clean_rel_ref(ref)
        if not clean:
            return None
        # Route through SourceVFS first so loose/overlay/embedded archives use
        # one deterministic virtual lookup and expose basename ambiguity.
        entry, info = vfs.lookup(clean, from_rel=from_rel)
        if entry is not None:
            target = mas_by_rel.get(entry.rel.as_posix().lower())
            if target is not None:
                if info.get("status") == "ambiguous":
                    report["ambiguous_mas_refs"].append({
                        "file": from_rel.as_posix() if from_rel else None,
                        "ref": ref,
                        "candidates": info.get("candidates", []),
                        "chosen": target.as_posix(),
                    })
                return target
        # Compatibility fallback for caller-supplied maps not in the VFS.
        low = clean.lower()
        if low in mas_by_rel:
            return mas_by_rel[low]
        if from_rel is not None:
            joined = (from_rel.parent / clean).as_posix().lower()
            if joined in mas_by_rel:
                return mas_by_rel[joined]
        base = low.rsplit("/", 1)[-1]
        matches = sorted(mas_by_name.get(base, []),
                         key=lambda p: p.as_posix().lower())
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            suffix_matches = [m for m in matches
                              if m.as_posix().lower().endswith(low)]
            chosen = (suffix_matches[0] if len(suffix_matches) == 1
                      else matches[0])
            report["ambiguous_mas_refs"].append({
                "file": from_rel.as_posix() if from_rel else None,
                "ref": ref,
                "candidates": [m.as_posix() for m in matches[:10]],
                "chosen": chosen.as_posix(),
            })
            return chosen
        return None

    def _resolve_mas_ref(ref: str, from_rel: Path | None,
                         search_dirs: list[Path] | None = None):
        local = _find_local_mas(ref, from_rel)
        if local is not None:
            return local, None
        clean = _clean_ref_value(ref).replace("\\", "/")
        # A vehicle CAS can name shared source archives through the same
        # SearchPath directories used for its meshes. Resolve those exact
        # paths first, preserving declared SearchPath order; otherwise valid
        # sibling archives are left as stale .mas refs even though their
        # contents are available to the package.
        for search_dir in search_dirs or ():
            found = _ci_resolve(search_dir, clean)
            if found is not None and found.is_file() and found.suffix.lower() in (
                    ".mas", ".gtr", ".gtl", ".bmw"):
                resolved = found.resolve()
                if resolved == src.resolve() or src.resolve() in resolved.parents:
                    return None, resolved
                return _convert_external_mas(resolved), resolved
        matches = []
        seen_paths = set()
        for base_dir in search_roots:
            found = _ci_resolve(base_dir, clean)
            if found is None or found.suffix.lower() not in (
                    ".mas", ".gtr", ".gtl", ".bmw"):
                continue
            resolved = found.resolve()
            if resolved in seen_paths:
                continue
            seen_paths.add(resolved)
            matches.append((base_dir, found))
        if matches:
            if len(matches) > 1:
                report["ambiguous_mas_refs"].append({
                    "file": from_rel.as_posix() if from_rel else None,
                    "ref": ref,
                    "candidates": [str(found) for _base, found in matches[:10]],
                    "chosen": str(matches[0][1]),
                    "precedence": "content_root then nearest ancestor",
                })
            base_dir, found = matches[0]
            if base_dir == src or src in found.parents:
                return None, found
            return _convert_external_mas(found), found
        return None, None

    # Convert loose configs (except .cas/.gen which need MAS/ref handling).
    for rel, data in configs.items():
        suffix = rel.suffix.lower()
        if suffix in (".car", ".cas", ".gen"):
            continue
        role = config_roles[rel]
        target_rel = target_rel_of[rel]
        if suffix == ".veh":
            converted = _convert_veh_to_car(
                rel, data, configs, config_roles, target_rel_of, report,
                cas_target=veh_cas_targets.get(rel),
                hdv_target=veh_hdc_targets.get(rel))
            try:
                converted, change = _adapt_config(
                    target_rel.name, converted, templates.get(".car"))
            except Exception as exc:
                change = {"error": str(exc)}
            report["adapted"][".veh->.car"] = change
            _write(dst / target_rel, converted)
            report["veh_converted"] += 1
            report["car_stubs"] += 1
            report["converted_formats"][".veh->.car"] = \
                report["converted_formats"].get(".veh->.car", 0) + 1
            continue
        if suffix == ".hdv":
            from text_convert import convert_hdv_to_hdc
            tpl = templates.get(".hdc")
            out = convert_hdv_to_hdc(data, tpl) if tpl is not None else None
            if out is None:
                report["failed_configs"].append(
                    {"file": rel.as_posix(), "target": target_rel.name,
                     "reason": "hdv->hdc transfer failed"})
                continue
            out = _rewrite_hdc_file_refs(
                out, data, rel, target_rel, configs, config_roles,
                target_rel_of, report)
            try:
                out, change = _adapt_config(
                    target_rel.name, out, tpl)
            except Exception as exc:
                change = {"error": str(exc)}
            report["adapted"][".hdv->.hdc"] = change
            _write(dst / target_rel, out)
            report["converted_formats"][".hdv->.hdc"] = \
                report["converted_formats"].get(".hdv->.hdc", 0) + 1
            for var_target, (var_hdv, var_detail, veh_rel,
                             eng_overrides) in sorted(
                    hdv_variant_jobs.get(rel, {}).items(),
                    key=lambda item: item[0].as_posix().lower()):
                var_out = convert_hdv_to_hdc(var_hdv, tpl)
                if var_out is None:
                    report["failed_configs"].append(
                        {"file": rel.as_posix(),
                         "target": var_target.name,
                         "reason": "upgrade hdv->hdc variant failed"})
                    continue
                var_out = _rewrite_hdc_file_refs(
                    var_out, var_hdv, rel, var_target, configs,
                    config_roles, target_rel_of, report,
                    ref_overrides=eng_overrides)
                try:
                    var_out, _var_change = _adapt_config(
                        var_target.name, var_out, tpl)
                except Exception as exc:
                    report["failed_configs"].append(
                        {"file": rel.as_posix(), "target": var_target.name,
                         "reason": f"upgrade hdc adapt failed: {exc}"})
                    continue
                _write(dst / var_target, var_out)
                report["converted_formats"][".hdv->.hdc"] = \
                    report["converted_formats"].get(".hdv->.hdc", 0) + 1
                report["upgrade_hdv_variants"].append({
                    "source": rel.as_posix(),
                    "vehicle": veh_rel.as_posix(),
                    "target": var_target.as_posix(),
                    "changed": var_detail.get("changed", 0),
                    "changed_keys": var_detail.get("changed_keys", [])[:20],
                    "engine_targets": {
                        k.as_posix(): v.as_posix()
                        for k, v in sorted(
                            eng_overrides.items(),
                            key=lambda item: item[0].as_posix().lower())},
                })
            continue
        if suffix == ".sfx":
            import text_convert
            out, change = text_convert.convert_sfx_to_aud(data)
            report["adapted"][".sfx->.aud"] = {
                "kept": change["kept"], "dropped": change["dropped"]}
            _write(dst / target_rel, out)
            report["converted_formats"][".sfx->.aud"] = \
                report["converted_formats"].get(".sfx->.aud", 0) + 1
            continue
        if suffix == ".tbc":
            text = data.decode("latin-1", errors="replace")
            norm = _normalize_tbc_compounds_for_gtr2(text)
            if norm != text:
                data = norm.encode("latin-1", errors="replace")
        sp_bodies_added: list[str] = []
        if suffix == ".pm" and role == ".sp":
            try:
                data, sp_bodies_added = _add_gtr2_sp_bodies_from_pm(data)
            except ValueError as exc:
                report["failed_configs"].append({
                    "file": rel.as_posix(), "target": target_rel.as_posix(),
                    "reason": f"pm->sp target body adaptation refused: {exc}"})
                continue
        try:
            out, change = _adapt_config(
                target_rel.name, data, templates.get(target_rel.suffix.lower()))
        except Exception as exc:
            out, change = data, {"error": str(exc)}
        if suffix == ".pm" and role == ".sp":
            change = dict(change)
            change["target_standard_bodies_added"] = sp_bodies_added
            report.setdefault("sp_target_bodies", []).append({
                "source": rel.as_posix(), "target": target_rel.as_posix(),
                "added": sp_bodies_added,
                "provenance": "stock GTR2 .sp target defaults; not source physics"})
        report["adapted"][target_rel.suffix.lower()] = change
        if role in (".eng", ".grb") and suffix != target_rel.suffix.lower() \
                and not change.get("phys_values_transferred", True):
            report["failed_configs"].append(
                {"file": rel.as_posix(), "target": target_rel.name,
                 "reason": f"{suffix}->{role} transfer failed"})
        _write(dst / target_rel, out)
        if suffix != target_rel.suffix.lower():
            key = f"{suffix}->{target_rel.suffix.lower()}"
            report["converted_formats"][key] = \
                report["converted_formats"].get(key, 0) + 1
        else:
            report["configs_copied"] += 1
        if role == ".eng":
            for var_target, (var_data, var_detail, veh_rel) in sorted(
                    eng_variant_jobs.get(rel, {}).items(),
                    key=lambda item: item[0].as_posix().lower()):
                try:
                    var_out, var_change = _adapt_config(
                        var_target.name, var_data, templates.get(".eng"))
                except Exception as exc:
                    report["failed_configs"].append(
                        {"file": rel.as_posix(), "target": var_target.name,
                         "reason": f"upgrade engine adapt failed: {exc}"})
                    continue
                if not var_change.get("phys_values_transferred", True):
                    report["failed_configs"].append(
                        {"file": rel.as_posix(), "target": var_target.name,
                         "reason": "upgrade engine transfer failed"})
                    continue
                _write(dst / var_target, var_out)
                report["upgrade_engine_variants"].append({
                    "source": rel.as_posix(),
                    "vehicle": veh_rel.as_posix(),
                    "target": var_target.as_posix(),
                    "changed": var_detail.get("changed", 0),
                    "changed_keys": var_detail.get("changed_keys", [])[:20],
                })

    for rel, data in car_files.items():
        text_car = data.decode("latin-1", errors="replace")
        text_car, ext_rewrites = _rewrite_car_external_refs(text_car, rel)
        if rel in car_cas_targets:
            target = car_cas_targets[rel].as_posix().replace("/", "\\")
            def replace_graphics(match):
                value, trailing = _split_gdb_parts(match.group(3))
                quote = '"' if value.strip().startswith('"') and value.strip().endswith('"') else ''
                return match.group(1) + match.group(2) + quote + target + quote + trailing
            text_car, changed = re.subn(r"(?im)^([^\S\r\n]*Graphics)([^\S\r\n]*=[^\S\r\n]*)([^\r\n]*)", replace_graphics, text_car)
            if changed != 1:
                raise ValueError(f"unsafe Graphics mapping in {rel}")
            data = text_car.encode("latin-1")
        if ext_rewrites:
            report["resolved_external_car_refs"].append({
                "file": rel.as_posix(), "rewritten": ext_rewrites})
            data = text_car.encode("latin-1")
        try:
            data, change = _adapt_config(rel.name, data, templates.get(".car"))
        except Exception as exc:
            data, change = data, {"error": str(exc)}
        report["adapted"][".car"] = change
        _write(dst / rel, data)

    def _ensure_searchpaths(text: str) -> str:
        line_ending = "\r\n" if "\r\n" in text else "\n"
        lines = text.splitlines(keepends=True)
        existing = set()
        last_sp = -1
        for i, line in enumerate(lines):
            m = re.match(r"^\s*SearchPath\s*=\s*(.*?)\s*$", line,
                         re.I)
            if m:
                existing.add(m.group(1).strip().lower())
                last_sp = i
        # Support deeply nested vehicle trees (e.g. Superleague
        # 2009/Teams/<Team>/*.car, TopRace EQUIPOS/<Make>/*.car) whose shared
        # .gtr archives sit 2 or 3 directories above <TEAMDIR>.
        max_depth = 1
        for car_f in dst.rglob("*"):
            if car_f.is_file() and car_f.suffix.lower() == ".car":
                rel_d = len(car_f.relative_to(dst).parts) - 1
                if rel_d > max_depth:
                    max_depth = rel_d
        tokens = ["<TEAMDIR>..\\", "<TEAMDIR>", "<VEHDIR>"]
        for d in range(2, min(max_depth, 4) + 1):
            tokens.insert(0, "<TEAMDIR>" + ("..\\" * d))
        additions = []
        for token in tokens:
            if token.lower() not in existing:
                additions.append(f" SearchPath={token}{line_ending}")
        if not additions:
            return text
        at = last_sp + 1 if last_sp >= 0 else 0
        lines[at:at] = additions
        return _order_teamdir_searchpaths("".join(lines))

    def _insert_masfile(text: str, value: str) -> str:
        if re.search(r"(?im)^\s*MASFile\s*=\s*" +
                     re.escape(value) + r"\s*$", text):
            return text
        line_ending = "\r\n" if "\r\n" in text else "\n"
        lines = text.splitlines(keepends=True)
        idx = 0
        for i, line in enumerate(lines):
            if re.match(r"^\s*SearchPath=", line, re.I):
                idx = i + 1
        lines.insert(idx, f" MASFile={value}{line_ending}")
        return "".join(lines)

    def _rewrite_masfile_refs(text: str, from_rel: Path,
                              search_dirs: list[Path] | None = None) -> str:
        out: list[str] = []
        for line in text.splitlines(keepends=True):
            body = line.rstrip("\r\n")
            ending = line[len(body):]
            match = re.match(r"^(\s*)(MASFile)(\s*=\s*)(.*)$", body, re.I)
            if not match:
                out.append(line)
                continue
            indent, key, eq, rest = match.groups()
            value, trailing = _split_gdb_parts(rest)
            value = value.strip().strip('"')
            if not value:
                out.append(line)
                continue
            suffix = Path(value.replace("\\", "/")).suffix.lower()
            if suffix in (".mas", ".gtl", ".bmw", ".gtr"):
                target_rel, resolved_path = _resolve_mas_ref(
                    value, from_rel, search_dirs)
                if target_rel is not None:
                    newval = target_rel.as_posix().replace("/", "\\")
                    report["resolved_mas_refs"].append(
                        {"file": from_rel.as_posix(), "ref": value,
                         "target": newval})
                    out.append(
                        f"{indent}{key}{eq}{newval}{trailing}{ending}")
                    continue
                if suffix in (".gtl", ".bmw"):
                    newval = re.sub(r"\.(gtl|bmw)$", ".gtr", value,
                                    flags=re.I)
                    report["resolved_mas_refs"].append(
                        {"file": from_rel.as_posix(), "ref": value,
                         "target": newval, "source": "extension-only"})
                    out.append(
                        f"{indent}{key}{eq}{newval}{trailing}{ending}")
                    continue
                report["unresolved_mas_refs"].append(
                    {"file": from_rel.as_posix(), "ref": value})
                out.append(line)
                continue
            out.append(line)
        return "".join(out)

    def _collect_cas_texture_refs(text: str) -> None:
        """Copy loose CAS ``Texmap=`` textures from ancestor content roots.

        Reiza/AMS/SCE cars share projector textures such as
        ``night_lightfield.tga`` from ``GameData/Vehicles`` (parent of the
        model root), not from any per-car MAS or CAS SearchPath directory.
        Missing these produced ``Error creating projector HEADLIGHT`` at
        vehicle scene load. Copy them into the model's main archive under
        their referenced basename so the CAS can resolve them.
        """
        for match in re.finditer(r"(?i)\bTexmap\s*=\s*\"?([^\s\"}]+)",
                                 text):
            raw = match.group(1).strip().strip('"')
            if not raw:
                continue
            ref = raw.replace("\\", "/")
            basename = ref.rsplit("/", 1)[-1]
            low = basename.lower()
            if low in archive_entries or low in mas_member_names:
                continue
            found = None
            for base_dir in [src.parent, src, *search_roots]:
                if base_dir is None or not base_dir.is_dir():
                    continue
                for cand in (ref, basename):
                    found = _ci_resolve(base_dir, cand)
                    if found is not None and found.is_file():
                        break
                if found is not None and found.is_file():
                    break
            if found is None:
                report.setdefault("unresolved_cas_textures", []).append(
                    {"ref": raw, "file": basename})
                continue
            data = _decrypt(found.read_bytes())
            _add_archive(archive_entries, basename, data, report)
            report.setdefault("resolved_cas_textures", []).append({
                "ref": raw, "file": basename, "source": str(found)})

    # Convert source .cas stubs and rFactor .gen files into GTR2 .cas files.
    # `.gen` files referenced only as rFactor showroom `Spinner=` are skipped:
    # GTR2 has no Spinner key and the converted spinner .cas would be unused.
    archive = dst / f"{name}.gtr"
    corpus_index = None
    search_indexes: list[dict[str, Path]] = []
    space_texture_cas_dirs: list[list[Path]] = []
    has_veh = any(rel.suffix.lower() == ".veh" for rel in configs)
    referenced_gens: set[Path] = set()
    if has_veh:
        for rel, data in configs.items():
            if rel.suffix.lower() != ".veh":
                continue
            text = data.decode("latin-1", errors="replace")
            for line in text.splitlines():
                body = line.split("//", 1)[0]
                m = re.match(r"^\s*([A-Za-z_]\w*)\s*=\s*(.*)$", body)
                if not m or m.group(1).lower() == "spinner":
                    continue
                value = _clean_ref_value(m.group(2))
                if value.lower().endswith(".gen"):
                    gen_rel = _find_source_config_ref(configs, value, rel)
                    if gen_rel is not None:
                        referenced_gens.add(gen_rel)
    gen_token_map = default_gen_token_map
    cas_sources: list[tuple[Path, Path, bytes, bool, dict[str, str], Path | None]] = []
    for rel, data in configs.items():
        suffix = rel.suffix.lower()
        if suffix == ".cas":
            cas_sources.append((rel, rel, data, False, {}, None))
            for target_rel, car_rel in car_cas_variants.get(rel, []):
                cas_sources.append((rel, target_rel, data, False, {}, car_rel))
        elif suffix == ".gen":
            if has_veh and referenced_gens and rel not in referenced_gens:
                report["skipped_unreferenced_gen"] += 1
                continue
            jobs = gen_cas_jobs.get(rel)
            if not jobs:
                jobs = {target_rel_of[rel]: (default_gen_token_map, None)}
            for target_rel, (token_map, veh_rel) in sorted(
                    jobs.items(), key=lambda item: item[0].as_posix().lower()):
                cas_sources.append(
                    (rel, target_rel, data, True, token_map, veh_rel))
    # Read the already emitted CARs: a tokened CAS can serve several selected
    # GenStrings, and a local numbered mesh proves only one of those choices.
    from gtl_to_gtr2 import gdb_key_values
    cas_by_name: dict[str, list[Path]] = {}
    cas_by_rel: dict[str, list[Path]] = {}
    for _source_rel, cas_rel, _data, _from_gen, _map, _veh in cas_sources:
        cas_by_name.setdefault(cas_rel.name.lower(), []).append(cas_rel)
        cas_by_rel.setdefault(cas_rel.as_posix().lower(), []).append(cas_rel)
    selected_genstrings: dict[Path, list[str]] = {}
    uncertain_consumers: set[Path] = set()
    for car in dst.rglob("*"):
        if not car.is_file() or car.suffix.lower() != ".car":
            continue
        values = gdb_key_values(car.read_bytes())
        graphics = _clean_ref_value(values.get("graphics", ""))
        graphics = graphics.replace("\\", "/")
        local_key = (car.parent.relative_to(dst) / graphics).as_posix().lower()
        targets = (cas_by_rel.get(local_key) or
                   cas_by_rel.get(graphics.lower()) or
                   cas_by_name.get(Path(graphics).name.lower(), []))
        if len(targets) == 1:
            selected_genstrings.setdefault(targets[0], []).append(
                _clean_ref_value(values.get("genstring", "")))
        elif targets:
            uncertain_consumers.update(targets)

    def selected_mesh_expansions(ref: str, consumers: list[str]) -> set[str] | None:
        tokens = re.findall(r"<([^<>]+)>", ref)
        if not tokens or not consumers:
            return None
        expanded_names = set()
        for genstring in consumers:
            expanded = ref
            for token in tokens:
                if not token.isdigit() or "0" in token:
                    return None
                indexes = [int(char) - 1 for char in token]
                if any(index >= len(genstring) or
                       not genstring[index].isascii() or
                       not genstring[index].isalnum() for index in indexes):
                    return None
                expanded = expanded.replace(
                    f"<{token}>", "".join(genstring[index] for index in indexes))
            if "<" in expanded or ">" in expanded:
                return None
            expanded_names.add(expanded)
        return expanded_names

    for src_rel, target_rel, data, from_gen, token_map, veh_rel in cas_sources:
        text = data.decode("latin-1")
        if from_gen:
            text = _resolve_gen_tokens(text, token_map, report)
            if veh_rel is not None:
                report["vehicle_cas_variants"].append({
                    "source": src_rel.as_posix(),
                    "vehicle": veh_rel.as_posix(),
                    "target": target_rel.as_posix(),
                    "tokens": {k: v for k, v in sorted(token_map.items())
                               if v != default_gen_token_map.get(k)},
                })
        # Per-vehicle generated CAS files must resolve shared MAS references
        # relative to the vehicle/team directory (e.g. F1 ``Team.mas`` in
        # each team folder), not the common GEN file at the model root.
        mas_context = veh_rel if veh_rel is not None else src_rel
        text = _rewrite_masfile_refs(
            text, mas_context, _cas_search_dirs(src, text))
        if target_rel in car_cas_expected_mounts:
            original_refs = [_clean_ref_value(v).replace("\\", "/").lower()
                             for v in re.findall(r"(?im)^[^\S\r\n]*MASFile[^\S\r\n]*=[^\S\r\n]*([^\r\n]+)",
                                                 data.decode("latin-1"))]
            rewritten_refs = [_clean_ref_value(v).replace("\\", "/").lower()
                              for v in re.findall(r"(?im)^[^\S\r\n]*MASFile[^\S\r\n]*=[^\S\r\n]*([^\r\n]+)", text)]
            if len(original_refs) != len(rewritten_refs):
                raise ValueError(f"CAS mount count changed for {target_rel}")
            for before, after in zip(original_refs, rewritten_refs):
                expected = car_cas_expected_mounts[target_rel].get(before)
                if expected is not None and after != expected.as_posix().lower():
                    raise ValueError(f"CAS mount drift for {target_rel}: {before} -> {after}")
        text = _rewrite_mesh_extensions(text)
        declared_search_text = text
        space_texture_cas_dirs.append(_cas_search_dirs(src, declared_search_text))
        _collect_cas_texture_refs(text)
        text = _ensure_searchpaths(text)
        search_index = _index_search_dirs(_cas_search_dirs(src, text))
        if from_gen:
            report["converted_formats"][".gen->.cas"] = \
                report["converted_formats"].get(".gen->.cas", 0) + 1
        if f"MASFile={name}.gtr" not in text:
            text = _insert_masfile(text, f"{name}.gtr")
        else:
            # Keep old single-archive insertion semantics for source .cas.
            pass
        # GTR2 showroom generation aborts on a literal Null shadow texture;
        # stock cars reference the shared AmbientShadA.dds instead.  GTR1-era
        # CAS files use the legacy boolean ShadowObject=TRUE; GTR2's vehgen
        # expects a (type, mode, width, height, texture) tuple and fails with
        # "Error creating projector for shadow caster" on the bare boolean.
        text = re.sub(r"(?i)\bShadowObject\s*=\s*TRUE\b",
                      "ShadowObject=(TRUE,SOLID,128,128,AmbientShadA.dds)",
                      text)
        text = re.sub(r"(ShadowObject=\([^)]*?),\s*Null\s*,",
                      r"\1, AmbientShadA.dds,", text, flags=re.I)
        # GTR2 vehgen drops tokened MeshFile lines unless the generation
        # mode matches (NOTSPIN kept only in modes 0/5, SPIN only when
        # mode != 0; token filter at 0x578xxx). Converted cars cite each
        # mesh once (stock duplicates lines per mode), so strip spin
        # tokens from MeshFile lines to keep them in every mode.
        text = re.sub(r"(?im)^(\s*)<(?:NOTSPIN|SPIN)>\s*(MeshFile=)",
                      r"\1\2", text)
        search_indexes.append(search_index)
        # Only archives named by this CAS can prove a selected mesh is already
        # present. The package-wide mas_member_names union includes unmounted
        # source archives and must never satisfy an exact GenString choice.
        scoped_mesh_names: list[str] = []
        scoped_mount_uncertain = False
        archive_paths = [p for p in dst.rglob("*")
                         if p.is_file() and p.suffix.lower() == ".gtr"]
        for raw_mount in re.findall(r"(?im)^[ \t]*MASFile[ \t]*=[ \t]*([^\r\n]+)", text):
            mount_ref = _clean_rel_ref(raw_mount)
            if mount_ref.lower() == f"{name}.gtr".lower():
                continue  # Main archive is still being built in archive_entries.
            relative_mount = (target_rel.parent / mount_ref).as_posix().lower()
            matches = [p for p in archive_paths if
                       p.relative_to(dst).as_posix().lower() in
                       (relative_mount, mount_ref.lower())]
            if len(matches) != 1:
                scoped_mount_uncertain = True
                continue
            try:
                _kind, mounted_entries = mas_tool.read_archive(
                    matches[0], read_data=False)
            except (OSError, ValueError):
                scoped_mount_uncertain = True
                continue
            scoped_mesh_names.extend(
                Path(e.name.replace("\\", "/")).name.lower()
                for e in mounted_entries if e.name.lower().endswith(".gmt"))
        for ref in _active_mesh_refs(text):
            low_ref = ref.lower()
            if low_ref in archive_entries or low_ref in mas_member_names:
                continue
            if "<" in ref:
                consumers = selected_genstrings.get(target_rel, [])
                if consumers or target_rel in uncertain_consumers:
                    expanded_names = (selected_mesh_expansions(ref, consumers)
                                      if target_rel not in uncertain_consumers
                                      else None)
                    if expanded_names is None:
                        report["unresolved_cas_refs"].append(ref)
                        continue
                    declared_dirs = _cas_search_dirs(src, declared_search_text)
                    missing = False
                    for expanded in sorted(expanded_names):
                        mounted_count = scoped_mesh_names.count(expanded.lower())
                        in_main = expanded.lower() in archive_entries
                        if (scoped_mount_uncertain or mounted_count > 1 or
                                (mounted_count and in_main)):
                            missing = True
                            continue
                        if in_main or mounted_count == 1:
                            continue
                        # The package-wide MAS member union includes archives
                        # this CAS never mounts, so it cannot prove a choice.
                        donors = []
                        for directory in declared_dirs:
                            try:
                                donors.extend(p for p in directory.iterdir()
                                              if p.is_file() and
                                              p.name.lower() == expanded.lower())
                            except OSError:
                                pass
                        if len(donors) != 1:
                            missing = True
                            continue
                        try:
                            donor_data = _decrypt(donors[0].read_bytes())
                            if expanded.lower().endswith(".gmt"):
                                parsed = parse_gmt(expanded, donor_data)
                                if not parsed.meshes:
                                    raise ValueError("empty GMT mesh")
                        except (OSError, ValueError):
                            missing = True
                            continue
                        _add_archive(archive_entries, expanded, donor_data, report)
                        report["resolved_search"].append(
                            {"ref": expanded, "source": str(donors[0])})
                    if missing:
                        report["unresolved_cas_refs"].append(ref)
                    continue
                # Style selector: the engine substitutes <n> from the setup.
                # Accept local numbered variants (token may occur anywhere in
                # the name, e.g. `..._STYLE<1>_LF_A.gmt` in GTL), otherwise
                # resolve numbered variants from the shared corpus (variant
                # cars such as `Zonda_ R_GT` ship no meshes of their own).
                before, _, rest = ref.partition("<")
                after = rest.split(">", 1)[1] if ">" in rest else ""
                pattern = re.compile(
                    r"^" + re.escape(before.lower()) + r"\d+"
                    + re.escape(after.lower()) + r"$")
                if any(pattern.match(name) for name in archive_entries) \
                        or any(pattern.match(name) for name in mas_member_names):
                    continue
                if corpus_index is None:
                    if asset_index is not None:
                        corpus_index = asset_index
                    else:
                        from corpus_assets import AssetIndex
                        corpus_index = AssetIndex(
                            [src.parent.parent], suffixes=(".gmt",),
                            decrypt=_decrypt)
                added = False
                for variant in sorted(name for name in search_index
                                      if pattern.match(name))[:8]:
                    path = search_index[variant]
                    _add_archive(archive_entries, variant,
                                 _decrypt(path.read_bytes()), report)
                    report["resolved_search"].append(
                        {"ref": variant, "source": str(path)})
                    added = True
                corpus_variants = (sorted(name for name in corpus_index.by_name
                                          if pattern.match(name))[:8]
                                   if not added else [])
                for variant in corpus_variants:
                    found = corpus_index.resolve(variant, allow_corpus=True)
                    if found.status == "unique":
                        _add_archive(archive_entries, variant, found.data, report)
                        report["resolved_corpus"].append(
                            {"ref": variant, "source": str(found.path)})
                        added = True
                if not added:
                    report["unresolved_cas_refs"].append(ref)
                continue
            search_path = search_index.get(ref.lower())
            if search_path is not None:
                _add_archive(archive_entries, ref,
                             _decrypt(search_path.read_bytes()), report)
                report["resolved_search"].append(
                    {"ref": ref, "source": str(search_path)})
                continue
            if corpus_index is None:
                if asset_index is not None:
                    corpus_index = asset_index
                else:
                    from corpus_assets import AssetIndex
                    corpus_index = AssetIndex([src.parent.parent],
                                              suffixes=(".gmt",),
                                              decrypt=_decrypt)
            resolved = corpus_index.resolve(ref, allow_corpus=True)
            if resolved.status == "unique":
                _add_archive(archive_entries, ref, resolved.data, report)
                report["resolved_corpus"].append(
                    {"ref": ref, "source": str(resolved.path)})
            else:
                report["unresolved_cas_refs"].append(ref)
        _write(dst / target_rel, text.encode("latin-1"))

    _resolve_material_textures(src, archive_entries, search_indexes, report,
                                vfs=vfs,
                                space_search_dirs=_space_texture_search_dirs(
                                    space_texture_cas_dirs))

    # Rewrite the archive after corpus fallbacks were added. If the car's
    # meshes live entirely in converted source MAS archives, do not write an
    # empty main archive or leave a dangling reference to it.
    entries = [mas_tool.Entry(name=n, offset=0, size=len(d), zsize=0, data=d)
               for n, d in archive_entries.values()]
    other_archives = [p for p in dst.rglob("*.gtr") if p.is_file()]
    write_main = bool(entries) or not other_archives
    if write_main:
        mas_tool.write_archive(archive, entries, mas_type=0)
        report["archive_members"] += len(entries)
        report["main_archive"] = archive.name
    else:
        main_ref = re.compile(
            r"(?im)^[ \t]*MASFile\s*=\s*" + re.escape(archive.name) +
            r"[ \t]*(?://[^\r\n]*)?\r?\n?")
        for cas_path in dst.rglob("*.cas"):
            old = cas_path.read_text(encoding="latin-1", errors="replace")
            new = main_ref.sub("", old)
            if new != old:
                cas_path.write_text(new, encoding="latin-1")
        report["main_archive"] = None
    _emit_loose_wheel_copies(dst, archive_entries, report)
    _resolve_shared_tires(src, dst, configs, report, vfs=vfs,
                          source_paths=source_paths,
                          target_rel_of=target_rel_of)
    _resolve_shared_gear_files(src, dst, configs, report, vfs=vfs,
                               source_paths=source_paths)
    flattened = _flatten_nested_category_layout(dst)
    if flattened["categories"]:
        report["nested_layout_flattened"] = flattened
    wheel_recenter = _relocate_centered_wheel_gmt(dst)
    if wheel_recenter.get("translated_meshes"):
        report["wheel_mesh_recenter"] = wheel_recenter
    source_stem_aliases = _alias_source_material_stems(dst, source_stem_origins)
    if source_stem_aliases:
        report["source_stem_aliases"] = source_stem_aliases
    proven_template_members = _revalidate_final_template_members(
        dst, proven_template_members)
    _resolve_package_gmt_textures(
        src, dst, report, proven_template_members=proven_template_members)
    cas_classes = _classify_unresolved_cas_refs(report["unresolved_cas_refs"])
    report["unresolved_cas_ref_classes"] = cas_classes["by_class"]
    report["unresolved_cas_ref_class_samples"] = cas_classes["samples"]
    try:
        from vehicle_physics_checks import analyze
        report["physics"] = analyze(dst)
    except Exception as exc:
        report["physics"] = {"error": repr(exc)}
    return report


def _flatten_nested_category_layout(dst: Path) -> dict:
    """Flatten Reiza-style nested category folders into GTR2 model layout.

    Some source trees (Formula Truck 2013) place shared physics/config files
    and livery team folders under category subdirectories such as
    ``FC_Teams/``; stock GTR2 expects shared files at the model root and team
    livery folders directly below it.  Detect immediate child directories that
    contain direct shared config/archive files plus nested livery dirs with
    ``.car`` files, move them into the root, and strip the category prefix from
    ``.car``/``.cas`` path references.
    """
    summary = {"categories": [], "files_moved": 0, "dirs_moved": 0,
               "configs_rewritten": 0, "conflicts": []}
    shared_exts = {".hdc", ".cas", ".gtr", ".mas", ".sp", ".eng", ".grb",
                   ".aud", ".ini"}
    cats: list[Path] = []
    for child in sorted(p for p in dst.iterdir() if p.is_dir()):
        direct_files = [p for p in child.iterdir() if p.is_file()]
        has_shared = any(p.suffix.lower() in shared_exts for p in direct_files)
        nested_cars = [p for p in child.rglob("*.car")
                       if p.is_file() and p.parent != child]
        if has_shared and nested_cars:
            cats.append(child)
    if not cats:
        return summary
    cat_names: list[str] = []
    for child in cats:
        cat_names.append(child.name)
        summary["categories"].append(child.name)
        for p in sorted([p for p in child.iterdir() if p.is_file()]):
            dest = dst / p.name
            if dest.exists():
                if dest.read_bytes() != p.read_bytes():
                    summary["conflicts"].append(
                        f"file:{p.name} from {child.name}")
                else:
                    p.unlink()
                continue
            p.rename(dest)
            summary["files_moved"] += 1
        for sub in sorted([p for p in child.iterdir() if p.is_dir()]):
            dest = dst / sub.name
            if dest.exists():
                summary["conflicts"].append(
                    f"dir:{sub.name} from {child.name}")
                continue
            sub.rename(dest)
            summary["dirs_moved"] += 1
        try:
            child.rmdir()
        except OSError:
            pass
    patterns = [
        (cat, re.compile(
            r"(?i)(?<![A-Za-z0-9_.-])" + re.escape(cat) + r"[\\/]"))
        for cat in cat_names
    ]
    for p in sorted(dst.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in (".car", ".cas"):
            continue
        text = p.read_bytes().decode("latin-1")
        new = text
        for _cat, pat in patterns:
            new = pat.sub("", new)
        if new != text:
            p.write_bytes(new.encode("latin-1"))
            summary["configs_rewritten"] += 1
    return summary


_WHEEL_CORNERS = ("lf", "rf", "lr", "rr")
_WHEEL_BODY_NAMES = {
    "lf": "fl_wheel", "rf": "fr_wheel",
    "lr": "rl_wheel", "rr": "rr_wheel",
}


def _sp_wheel_positions(data: bytes) -> dict[str, tuple[float, float, float]]:
    """Parse wheel-body reference positions from an ISI ``.sp``/``.pm`` file."""
    text = data.decode("latin-1", errors="replace")
    out: dict[str, tuple[float, float, float]] = {}
    section = ""
    name: str | None = None
    pos: tuple[float, float, float] | None = None

    def flush() -> None:
        if section == "body" and name and pos and name.endswith("_wheel"):
            out[name] = pos

    for line in text.splitlines():
        code = line.split("//", 1)[0].strip()
        if not code:
            continue
        if code.startswith("[") and code.endswith("]"):
            flush()
            section = code[1:-1].strip().lower()
            name = None
            pos = None
            continue
        nm = re.search(r"(?:^|\s)name\s*=\s*([A-Za-z0-9_]+)", code, re.I)
        if nm:
            name = nm.group(1).lower()
        pm = re.search(r"(?:^|\s)pos\s*=\s*\(([^)]*)\)", code, re.I)
        if pm:
            try:
                vals = [float(x.strip()) for x in pm.group(1).split(",")]
                if len(vals) == 3:
                    pos = (vals[0], vals[1], vals[2])
            except ValueError:
                pass
    flush()
    return out


def _cas_corner_meshes(text: str) -> dict[str, dict[str, list[str]]]:
    """Collect ``<corner>TIRE``/``<corner>SPINDLE`` mesh names from a CAS."""
    groups = {c: {"tire": [], "spindle": []} for c in _WHEEL_CORNERS}
    current: tuple[str, str] | None = None
    in_comment = False
    for raw in text.splitlines():
        line = raw
        if in_comment:
            end = line.find("*/")
            if end < 0:
                continue
            line = line[end + 2:]
            in_comment = False
        while "/*" in line:
            start = line.find("/*")
            end = line.find("*/", start + 2)
            if end < 0:
                line = line[:start]
                in_comment = True
                break
            line = line[:start] + line[end + 2:]
        line = line.split("//", 1)[0]
        inst = re.search(r"\bInstance\s*=\s*([A-Za-z0-9_<>]+)", line, re.I)
        if inst:
            token = inst.group(1).upper()
            current = None
            for c in _WHEEL_CORNERS:
                up = c.upper()
                if token.startswith(up + "TIRE"):
                    current = (c, "tire")
                    break
                if (token.startswith(up + "SPINDLE")
                        or token.startswith(up + "DISC")
                        or token.startswith(up + "DISK")):
                    current = (c, "spindle")
                    break
        mf = re.search(r"\bMeshFile\s*=\s*\"?([^\s\"]+)\"?", line, re.I)
        if mf and current is not None:
            name = mf.group(1).replace("\\", "/").rsplit("/", 1)[-1].lower()
            bucket = groups[current[0]][current[1]]
            if name not in bucket:
                bucket.append(name)
    return groups


def _gmt_bounds_center(data: bytes, name: str = "mesh.gmt"):
    """Return the bounding-box centre of a GMT's base vertices, or None."""
    import struct
    try:
        gmt = parse_gmt(name, data)
    except Exception:
        return None
    xs: list[float] = []
    ys: list[float] = []
    zs: list[float] = []
    for mesh in gmt.meshes:
        for v in mesh.base_vertices:
            xs.append(v.x)
            ys.append(v.y)
            zs.append(v.z)
    if not xs:
        return None
    return ((min(xs) + max(xs)) / 2.0,
            (min(ys) + max(ys)) / 2.0,
            (min(zs) + max(zs)) / 2.0)


def _translate_gmt_data(data: bytes, name: str,
                        shift: tuple[float, float, float]) -> tuple[bytes, int]:
    """Translate every base vertex of a GMT by ``shift``; preserve layout."""
    import struct

    from gmt_format import write_gmt
    gmt = parse_gmt(name, data)
    moved = 0
    sx, sy, sz = shift
    for mesh in gmt.meshes:
        vd = bytearray(mesh.vertex_data)
        count = mesh.record.vertex_count
        for i in range(count):
            off = i * 32 + 4
            if off + 12 > len(vd):
                break
            x, y, z = struct.unpack_from("<3f", vd, off)
            struct.pack_into("<3f", vd, off, x + sx, y + sy, z + sz)
            moved += 1
        mesh.vertex_data = bytes(vd)
    out = write_gmt(gmt)
    return out, moved


def _expand_genstring_mesh_names(
    pattern_name: str,
    available_names: set[str],
) -> list[str]:
    """Expand CAS GenString placeholders (e.g. ``style<4>.gmt``) against *available_names*."""
    if "<" not in pattern_name or ">" not in pattern_name:
        return [pattern_name] if pattern_name in available_names else []
    parts = re.split(r"<[^>]+>", pattern_name)
    rx = re.compile("^" + r"[^/\\]+".join(re.escape(p) for p in parts) + "$", re.I)
    return sorted(n for n in available_names if rx.match(n))


def _relocate_centered_wheel_gmt(dst: Path) -> dict:
    """Translate origin-centred wheel/spindle GMTs into car coordinates.

    GTR2's ``AlignWheels`` and suspension init use the four wheel-instance mesh
    centres as the graphical wheel locations. Reiza/Formula Truck and GTR1
    wheel GMTs are modelled around the local origin (their ``.sp`` wheel
    positions live only in physics), so GTR2 collapses all four corners to the
    origin and the suspension geometry/inertia solve explodes (or triggers
    ``0x51d61f`` when HDC track/wheelbase are ``0.0``). Shift each corner's
    wheel and spindle GMT vertices by that corner's ``.sp`` wheel position when
    the mesh is still origin-centred; already car-space meshes are left
    untouched.
    """
    all_files = sorted(p for p in dst.rglob("*") if p.is_file())
    sp_positions: dict[str, dict[str, tuple[float, float, float]]] = {}
    for sp_path in all_files:
        if sp_path.suffix.lower() == ".sp":
            sp_positions[sp_path.name.lower()] = _sp_wheel_positions(
                sp_path.read_bytes())
    if not sp_positions:
        return {}

    hdc_sp: dict[str, dict[str, tuple[float, float, float]]] = {}
    for hdc_path in all_files:
        if hdc_path.suffix.lower() != ".hdc":
            continue
        try:
            text = hdc_path.read_bytes().decode("latin-1", errors="replace")
        except OSError:
            continue
        m = re.search(r"(?im)^\s*PhysicalModelFile\s*=\s*\"?([^\s\"]+)",
                      text)
        if not m:
            continue
        base = m.group(1).replace("\\", "/").rsplit("/", 1)[-1].lower()
        stem = Path(base).stem
        for sp_name, pos in sp_positions.items():
            if sp_name == base or Path(sp_name).stem == stem:
                if pos:
                    hdc_sp[hdc_path.name.lower()] = pos
                break

    cas_positions: dict[str, dict[str, tuple[float, float, float]]] = {}
    for car_path in all_files:
        if car_path.suffix.lower() != ".car":
            continue
        try:
            text = car_path.read_bytes().decode("latin-1", errors="replace")
        except OSError:
            continue
        graphics = hdvehicle = None
        for line in text.splitlines():
            body = line.split("//", 1)[0]
            m = re.match(r"^\s*([A-Za-z_][\w]*)\s*=\s*(.*)$", body)
            if not m:
                continue
            key, val = m.group(1).lower(), m.group(2).strip().strip('"')
            base = val.replace("\\", "/").rsplit("/", 1)[-1].lower()
            if key == "graphics":
                graphics = base
            elif key == "hdvehicle":
                hdvehicle = base
        if graphics and hdvehicle and hdvehicle in hdc_sp:
            cas_positions[graphics] = hdc_sp[hdvehicle]

    cas_files = [p for p in all_files if p.suffix.lower() == ".cas"]
    if not cas_positions:
        if len(sp_positions) == 1:
            sole = next(iter(sp_positions.values()))
            for cas_path in cas_files:
                cas_positions[cas_path.name.lower()] = sole
        else:
            return {}

    archive_index: dict[str, list[tuple[Path, object]]] = {}
    archive_paths = [p for p in all_files if p.suffix.lower() == ".gtr"]
    for arc in archive_paths:
        try:
            _mtype, entries = mas_tool.read_archive(arc, read_data=False)
        except Exception:
            continue
        for entry in entries:
            base = entry.name.replace("\\", "/").rsplit("/", 1)[-1].lower()
            archive_index.setdefault(base, []).append((arc, entry))
    loose_index: dict[str, Path] = {}
    for p in all_files:
        if p.suffix.lower() == ".gmt":
            loose_index.setdefault(p.name.lower(), p)
    available_names = set(archive_index.keys()) | set(loose_index.keys())

    def read_mesh(name: str) -> bytes | None:
        if name in loose_index:
            try:
                return loose_index[name].read_bytes()
            except OSError:
                pass
        for arc, entry in archive_index.get(name, ())[:1]:
            try:
                return mas_tool.read_member(arc, entry)
            except Exception:
                continue
        return None

    updates: dict[str, tuple[float, float, float]] = {}
    conflicts: set[str] = set()
    planned_corners: dict[str, list[str]] = {}
    for cas_path in cas_files:
        pos = cas_positions.get(cas_path.name.lower())
        if not pos:
            continue
        try:
            text = cas_path.read_bytes().decode("latin-1", errors="replace")
        except OSError:
            continue
        groups = _cas_corner_meshes(text)
        for corner in _WHEEL_CORNERS:
            target = pos.get(_WHEEL_BODY_NAMES[corner])
            if not target or max(abs(v) for v in target) < 0.25:
                continue
            tire_meshes: list[str] = []
            for raw_name in groups[corner]["tire"]:
                for exp in _expand_genstring_mesh_names(raw_name, available_names):
                    if exp not in tire_meshes:
                        tire_meshes.append(exp)
            spindle_meshes: list[str] = []
            for raw_name in groups[corner]["spindle"]:
                for exp in _expand_genstring_mesh_names(raw_name, available_names):
                    if exp not in spindle_meshes:
                        spindle_meshes.append(exp)
            center = None
            for name in tire_meshes:
                data = read_mesh(name)
                if data is not None:
                    center = _gmt_bounds_center(data, name)
                    if center is not None:
                        break
            if center is None or max(abs(v) for v in center) >= 0.25:
                continue
            corner_meshes = tire_meshes + spindle_meshes
            planned_corners.setdefault(cas_path.name, []).append(corner)
            for name in corner_meshes:
                if name not in available_names:
                    continue
                prev = updates.get(name)
                if prev is not None and any(abs(a - b) > 1e-4
                                             for a, b in zip(prev, target)):
                    conflicts.add(name)
                    continue
                updates[name] = target
    for name in conflicts:
        updates.pop(name, None)

    report = {
        "translated_meshes": 0,
        "translated_vertices": 0,
        "offsets": {},
        "conflicts": sorted(conflicts),
        "corners": planned_corners,
    }
    if not updates:
        return report

    translated_entries = 0
    for arc in archive_paths:
        try:
            mtype, entries = mas_tool.read_archive(arc, read_data=True)
        except Exception:
            continue
        changed = 0
        for entry in entries:
            base = entry.name.replace("\\", "/").rsplit("/", 1)[-1].lower()
            shift = updates.get(base)
            if shift is None or entry.data is None:
                continue
            try:
                patched, moved = _translate_gmt_data(entry.data, entry.name,
                                                     shift)
            except Exception:
                continue
            if patched != entry.data and moved:
                entry.data = patched
                changed += 1
                translated_entries += 1
                report["translated_vertices"] += moved
        if changed:
            mas_tool.write_archive(arc, entries, mas_type=mtype)
    translated_loose = 0
    for name, shift in updates.items():
        path = loose_index.get(name)
        if path is None:
            continue
        try:
            data = path.read_bytes()
            patched, moved = _translate_gmt_data(data, path.name, shift)
        except Exception:
            continue
        if patched != data and moved:
            path.write_bytes(patched)
            translated_loose += 1
            report["translated_vertices"] += moved
    report["translated_meshes"] = translated_entries + translated_loose
    report["offsets"] = {name: list(shift) for name, shift in sorted(updates.items())
                         if translated_entries or translated_loose}
    return report


_SP_SECTION_RE = re.compile(
    rb"(?im)^[ \t]*\[([A-Z][A-Z0-9_&]*)\][ \t]*(?://[^\r\n]*)?(?:\r?\n|$)")
_SP_BODY_NAME_RE = re.compile(
    rb"(?i)(?<![A-Z0-9_])name[ \t]*=[ \t]*\"?([A-Z_][A-Z0-9_]*)\"?")
_GTR2_SP_BODY_DEFAULTS = {
    "fuel_tank": ("1.0", "1.0,1.0,1.0"),
    "driver_head": ("5.0", "0.02,0.02,0.02"),
}


def _add_gtr2_sp_bodies_from_pm(data: bytes) -> tuple[bytes, list[str]]:
    """Add only missing GTR2 helper bodies to a source .pm physical model.

    These target-standard bodies are present with identical values in the
    sampled stock GTR2 .sp corpus. All source bytes remain in order. Reject
    ambiguous source body names rather than guessing which body to bind.
    """
    sections = list(_SP_SECTION_RE.finditer(data))
    body_indices = [i for i, section in enumerate(sections)
                    if section.group(1).lower() == b"body"]
    if not body_indices:
        return data, []
    names: set[str] = set()
    for i in body_indices:
        start = sections[i].end()
        end = sections[i + 1].start() if i + 1 < len(sections) else len(data)
        found: list[str] = []
        for line in data[start:end].splitlines():
            code = line.split(b"//", 1)[0]
            found.extend(match.group(1).decode("ascii").lower()
                         for match in _SP_BODY_NAME_RE.finditer(code))
        if len(found) != 1:
            raise ValueError(f"[BODY] section {i}: expected one name, found {len(found)}")
        if found[0] in names:
            raise ValueError(f"duplicate [BODY] name {found[0]}")
        names.add(found[0])
    missing = [name for name in _GTR2_SP_BODY_DEFAULTS if name not in names]
    if not missing:
        return data, []
    if body_indices != list(range(body_indices[0], body_indices[-1] + 1)):
        raise ValueError("[BODY] sections are interleaved with other sections")
    if b"\r\n" in data:
        if b"\n" in data.replace(b"\r\n", b""):
            raise ValueError("mixed source .pm line endings")
        newline = b"\r\n"
    elif b"\n" in data:
        newline = b"\n"
    else:
        raise ValueError("source .pm has no line endings")
    insertion = (sections[body_indices[-1] + 1].start()
                 if body_indices[-1] + 1 < len(sections) else len(data))
    prefix = data[:insertion]
    added = bytearray(newline if not prefix.endswith(newline) else b"")
    for name in missing:
        mass, inertia = _GTR2_SP_BODY_DEFAULTS[name]
        added.extend(newline.join((
            b"[BODY]",
            f"name={name} mass=({mass}) inertia=({inertia})".encode("ascii"),
            b"pos=(0.0,0.0,0.0) ori=(0.0,0.0,0.0)",
            b"", b"")))
    return prefix + added + data[insertion:], missing


def _adapt_config(name: str, data: bytes, template: bytes | None) -> tuple[bytes, dict]:
    """Apply template-free rewrites, then add only absent GTR2 keys."""
    import gtl_to_gtr2 as gtl
    suffix = Path(name).suffix.lower()
    if suffix in (".eng", ".grb") and template is not None:
        from text_convert import convert_phys_config
        out = convert_phys_config(data, template)
        if out is None:
            out = data
        return out, {"phys_values_transferred": out != data}
    out, change = gtl.convert_config_bytes(name, data, None)
    key_map = {".car": gtl.GTR2_CAR_ONLY_KEYS,
               ".hdc": gtl.GTR2_HDC_ONLY_KEYS,
               ".aud": gtl.GTR2_AUD_ONLY_KEYS}
    added = 0
    if suffix in key_map and template is not None:
        present = gtl.gdb_key_values(out)
        tvals = gtl.gdb_key_values(template)
        for key in key_map[suffix]:
            if key not in present and key in tvals:
                out = gtl._set_gdb_key(out, key, tvals[key])
                added += 1
    elif suffix == ".tyr":
        present = gtl.gdb_key_values(out)
        for key, value in gtl.GTR2_TYR_CONSTANTS.items():
            if key not in present:
                out = gtl._set_gdb_key(out, key, value)
                added += 1
    if suffix == ".car":
        out = _fix_car_keys(out)
    elif suffix == ".hdc":
        out = _fix_hdc_tire_settings(out)
    change = dict(change)
    change["keys_added_only_if_absent"] = added
    return out, change


def _fix_car_keys(data: bytes) -> bytes:
    """Add Driver=/Driver2= and clear Race07 placeholders (client-verified).

    Race07 cars carry Driver1=/driver2=; GTR2 setup looks up Driver= and
    dereferences a null driver object without it. Placeholder
    PitGroup/Engine values (e.g. PITGROUP_UPDATE_ME) break pit-spot
    assignment; stock cars use PitGroup="".
    """
    import gtl_to_gtr2 as gtl
    present = gtl.gdb_key_values(data)
    if "driver" not in present and "driver1" in present:
        data = gtl._set_gdb_key(data, "Driver", present["driver1"])
    if not re.search(rb"(?m)^[ \t]*Driver2[ \t]*=", data) \
            and "driver2" in present:
        data = gtl._set_gdb_key(data, "Driver2", present["driver2"])
    if "UPDATE_ME" in present.get("pitgroup", ""):
        data = gtl._set_gdb_key(data, "PitGroup", '""')
    # Source stubs may reference parent-directory stock shared files
    # (e.g. RaceRoom2 RadicalSR3 ``HeadPhysics=../headphysics.hed``); GTR2
    # resolves these shared files by basename in the Teams root.
    for key, value in list(present.items()):
        if key not in ("headphysics", "sounds"):
            continue
        clean = value.split("//", 1)[0].strip().strip('"')
        base = clean.replace("\\", "/").rsplit("/", 1)[-1]
        if base.lower() in _GTR2_SHARED_CAR_FILES and clean != base:
            data = gtl._set_gdb_key(data, key, base)
    text = data.decode("latin-1")
    lines = text.splitlines(keepends=True)
    engines = [ln for ln in lines if re.match(r"\s*Engine\s*=", ln, re.I)]
    if len(engines) > 1:
        kept = [ln for ln in lines
                if not (re.match(r"\s*Engine\s*=", ln, re.I)
                        and "UPDATE_ME" in ln)]
        if len(kept) != len(lines):
            data = "".join(kept).encode("latin-1")
    return data



def _clamp_f32(value: str, lo: float, hi: float) -> str:
    import math
    try:
        v = float(value)
        if not math.isfinite(v):
            return str(lo if lo == hi else (lo + hi) / 2)
        return str(max(lo, min(hi, v)))
    except (ValueError, TypeError):
        return str(lo)


def _debug_hdc_bip01(data: bytes) -> None:
    """Debug: dump Bip01-relevant suspension/CG keys from .hdc data.

    Outputs the key values that affect Bip01 bone lookup during vehgen,
    so we can compare converted vs. stock .hdc entries (mass, suspension CG,
    entry count) to diagnose the FootController null crash at 0x432070.
    """
    import gtl_to_gtr2 as gtl
    import re
    
    present = gtl.gdb_key_values(data)
    lines = data.decode("latin-1").splitlines(keepends=True)
    
    print("=== Bip01 Debug Dump ===")
    print(f"Source: {len(lines)} lines, {len(present)} present keys")
    print()
    
    # Extract suspension/CG keys
    keys_of_interest = [
        'mass', 'inertia', 'cgoffsetx', 'cgheight',
        'springmult', 'dampermult', 'correctedinnersuspheight',
        'allownoantisway', 'rearantiswayrate'
    ]
    
    print("Present suspension/CG keys (raw):")
    for k, v in sorted(present.items()):
        kl = k.lower()
        if any(kl == prefix or kl.startswith(prefix + '_') 
               for prefix in ['mass', 'inertia', 'cgoffset', 'cgheight',
                              'springmult', 'damper', 'correctedinner',
                              'allownoantisway', 'rearantisway', 'diffuser']):
            # Strip // comments for display
            clean = re.sub(r'//.*$', '', v).strip()
            print(f"  {k}: {clean!r}")
    
    print()
    print("Key counts:")
    relevant_count = sum(1 for k in present.keys() 
                       if any(k.lower() == prefix or k.lower().startswith(prefix + '_')
                              for prefix in ['cgoffset', 'cgheight', 'springmult',
                                             'damper', 'allownoantisway', 
                                             'rearantisway', 'diffuser']))
    print(f"  Relevant Bip01 keys present: {relevant_count}")
    print(f"  Total keys present: {len(present)}")
    
    # Check for extreme values
    print()
    print("Extreme value check:")
    for key in ['springmult', 'cgoffsetx', 'dampermult', 'rearantiswayrate']:
        if key in present:
            raw_v = present[key]
            clean = re.sub(r'//.*$', '', raw_v).strip().strip('()')
            try:
                if key in ['diffuserrake', 'diffuserlimits', 'diffuserstall']:
                    parts = clean.split(',')
                    fvals = [float(p.strip()) for p in parts]
                    extremes = [v for v in fvals if not (-50.0 <= v <= 200.0 if key == 'diffuserrake' 
                                                          else 0.0 <= v <= 1.0 if key == 'diffuserlimits'
                                                          else -10.0 <= v <= 10.0)]
                    if extremes:
                        print(f"  EXTREME {key}: {clean!r} -> values={fvals}, extremes={extremes}")
                    else:
                        print(f"  OK {key}: {clean!r} -> values={fvals}")
                elif key == 'rearantiswayrate':
                    parts = clean.split(',')
                    fvals = [float(p.strip()) for p in parts]
                    extremes = [v for v in fvals if not (-10.0 <= v <= 10.0)]
                    if extremes:
                        print(f"  EXTREME {key}: {clean!r} -> values={fvals}, extremes={extremes}")
                    else:
                        print(f"  OK {key}: {clean!r} -> values={fvals}")
                else:
                    fval = float(clean)
                    if key == 'springmult':
                        in_range = 0.1 <= fval <= 10.0
                    elif key == 'cgoffsetx':
                        in_range = -1.0 <= fval <= 1.0
                    elif key == 'dampermult':
                        in_range = 0.1 <= fval <= 10.0
                    else:
                        in_range = True
                    if in_range:
                        print(f"  OK {key}: {clean!r} = {fval:.6g}")
                    else:
                        print(f"  EXTREME {key}: {clean!r} = {fval:.6g} (outside safe range)")
            except (ValueError, TypeError) as e:
                print(f"  PARSE ERROR {key}: {raw_v!r} ({e})")
    
    print()
    print("=== End Bip01 Debug Dump ===")
def _fix_hdc_tire_settings(data: bytes) -> bytes:
    """Emit GTR2 per-axle tire settings and stock-only suspension keys.

    GTR2 tire setup indexes compounds per axle; without the per-axle keys
    the tire objects stay null and setup crashes after inertia checks.
    Corner keys CGOffsetX/DamperMult/SpringMult and
    CorrectedInnerSuspHeight are GTR2-only: when absent, hdvehicle's
    inertia computation reads zeroed fields and crashes at 0x4432b6
    (client-verified with the BMW 320si; SpringMult alone is not
    sufficient). Defaults are neutral (multipliers 1.0, offsets 0,
    CorrectedInnerSuspHeight -1 = original behavior per stock comment),
    except SpringMult which preserves a commented-out source value.
    Suspension anti-sway keys (AllowNoAntiSway, RearAntiSwayRate) and
    diffuser keys (DiffuserRake/Limits/Stall) are likewise absent in
    Race07 files; stock GTR2 cars carry all of them (client setup
    reads them unconditionally — inventory diff vs stock M3 GTR,
    2026-12-06). Defaults: AllowNoAntiSway=1, rates (0.0, 0.0)
    (springs-based anti-sway: rates not applicable), diffuser values
    copied from the stock M3 GTR.
    """
    import gtl_to_gtr2 as gtl
    present = gtl.gdb_key_values(data)
    lines = data.decode("latin-1").splitlines(keepends=True)
    out = []
    in_suspension = False
    spring_mult = present.get("springmult")
    if spring_mult is None:
        text = "".join(lines)
        m = re.search(r"(?im)^\s*//\s*SpringMult\s*=\s*([0-9.]+)", text)
        spring_mult = m.group(1) if m else "1.0"
    for ln in lines:
        out.append(ln)
        stripped = ln.strip().upper()
        ending = "\r\n" if ln.endswith("\r\n") else "\n"
        if re.match(r"\s*TireBrand\s*=", ln, re.I) \
                and "fronttirecompoundsetting" not in present:
            value = present.get("tirecompoundsetting", "0").strip().strip('"')
            out.append(f"FrontTireCompoundSetting={value}{ending}")
            out.append(f"RearTireCompoundSetting={value}{ending}")
        if stripped in ("[FRONTLEFT]", "[FRONTRIGHT]", "[REARLEFT]",
                        "[REARRIGHT]"):
            if "cgoffsetx" not in present:
                out.append(f"CGOffsetX=0.000{ending}")
            if "dampermult" not in present:
                out.append(f"DamperMult=1.0{ending}")
            if "springmult" not in present:
                out.append(f"SpringMult={spring_mult}{ending}")
        if stripped == "[SUSPENSION]":
            in_suspension = True
            if "correctedinnersuspheight" not in present:
                out.append(f"CorrectedInnerSuspHeight=-1{ending}")
            if "allownoantisway" not in present:
                out.append(f"AllowNoAntiSway=1{ending}")
            if "rearantiswayrate" not in present:
                out.append(f"RearAntiSwayRate=(0.0, 0.0){ending}")
        elif stripped == "[DIFFUSER]":
            if "diffuserrake" not in present:
                out.append(f"DiffuserRake=(0.005, -5.0, 150.0){ending}")
            if "diffuserlimits" not in present:
                out.append(f"DiffuserLimits=(0.010, 0.100, 0.055){ending}")
            if "diffuserstall" not in present:
                out.append(f"DiffuserStall=(0.0, 1.0){ending}")
        elif stripped.startswith("["):
            in_suspension = False
    result = "".join(out).encode("latin-1")

    # Handle binary .hdc files (Race07 format): the above logic relies on
    # block markers like [FRONTLEFT]/[SUSPENSION] which are absent in binary
    # .hdc files. For such files, gdb_key_values() returns 0 keys, so no
    # suspension/inertia keys are added. Append the critical GTR2-only keys
    # that FootController crash diagnosis identified as essential for Bip01
    # bone lookup and suspension geometry.
    result_keys = gtl.gdb_key_values(result)
    critical_keys = {
        "springmult": "1.0",
        "cgoffsetx": "0.000",
        "dampermult": "1.0",
        "correctedinnersuspheight": "-1",
        "allownoantisway": "1",
        "rearantiswayrate": "(0.0, 0.0)",
    }
    added = []
    for key, default in critical_keys.items():
        if key not in result_keys:
            # Append key with newline endings; the original data may not end
            # with \n (binary .hdc typically doesn't), so prepend \n to ensure
            # gdb_key_values parses it as a separate key=value line.
            if not data.endswith(b"\n"):
                result += b"\n" + key.encode() + b" = " + default.encode() + b"\n"
            else:
                result += key.encode() + b" = " + default.encode() + b"\n"
            added.append(key)

    if added:
        import sys
        # Print a warning only in debug mode to avoid flooding normal output
        print(f"_fix_hdc_tire_settings: added binary .hdc keys {added}", file=sys.stderr)

    return result


def _add_archive(entries: dict[str, tuple[str, bytes]], name: str, data: bytes,
                 report: dict | None = None) -> None:
    # Wheel/body DDS files in source trees are car-number prefixed
    # (00016_BMW_320si_WHEEL_STYLE100.dds); GTR2 material texture
    # lookup constructs unprefixed names (STYLE1 + "00" + ".DDS"),
    # so also register the unprefixed alias for numeric-prefixed DDS.
    if name.lower().endswith(".dds"):
        m = re.match(r"^\d{5}_(.+)$", name)
        if m and m.group(1).lower() not in entries:
            entries[m.group(1).lower()] = (m.group(1), data)
    if name.lower().endswith(".gmt"):
        fixed = _fix_gmt_stage_names(data)
        if report is not None and fixed != data:
            report["stage_name_fixes"] = report.get("stage_name_fixes", 0) + 1
        data = fixed
        fixed = _join_split_texture_fields(data)
        if report is not None and fixed != data:
            report["split_texture_joins"] = \
                report.get("split_texture_joins", 0) + 1
        data = fixed
        fixed = _fix_gmt_texture_params(data)
        if report is not None and fixed != data:
            report["texture_param_fixes"] = \
                report.get("texture_param_fixes", 0) + 1
        data = fixed
        from gmt_layout import normalize_material_tiers
        fixed = normalize_material_tiers(data)
        if report is not None and fixed != data:
            report["tier_normalizations"] = \
                report.get("tier_normalizations", 0) + 1
        data = fixed
    key = name.lower()
    if key in entries:
        if hashlib.sha256(entries[key][1]).digest() != hashlib.sha256(data).digest():
            if report is not None:
                report["conflicting_duplicates"].append(name)
        return
    entries[key] = (name, data)


def _write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def _index_corpus_gmts(src: Path) -> dict[str, list[Path]]:
    root = src.parent.parent
    index: dict[str, list[Path]] = {}
    for path in root.rglob("*.gmt"):
        if path.is_file():
            index.setdefault(path.name.lower(), []).append(path)
    return index


def _find_gtr2_templates() -> dict[str, bytes]:
    root = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
    found: dict[str, bytes] = {}
    if not root.is_dir():
        return found
    # Case-insensitive: stock GTR2 ships uppercase extensions too (e.g. .CAR).
    for path in sorted(root.rglob("*"), key=lambda p: str(p)):
        suffix = path.suffix.lower()
        if suffix in (".car", ".hdc", ".aud", ".eng", ".grb") \
                and suffix not in found and path.is_file():
            found[suffix] = path.read_bytes()
    return found


_GTR2_SHARED_CAR_FILES = frozenset({
    "headphysics.hed", "default.aud", "stex.gtr", "talent.gtr",
})


def validate_output(target: str | Path) -> dict:
    """Structural validation of a converted GTR2 car tree.

    Multi-archive car packages are valid (e.g. one ``.gtr`` per converted
    source MAS plus a loose-file archive); every archive is validated. A car
    tree with no ``.car`` files is rejected: generated meshes/archives alone
    are not an installable car. ``.cas`` MASFile references must be GTR2
    ``.gtr`` archives. Missing referenced car files are reported as warnings
    because GTR2 cars may legally reference stock shared files outside the
    converted tree.
    """
    import struct
    import gtl_to_gtr2 as gtl
    dst = Path(target)
    result = {"ok": True, "errors": [], "warnings": [], "gmt_count": 0,
              "members": 0, "archives": []}
    # Archives may sit in subdirectories for flattened or per-team trees.
    archives = sorted(p for p in dst.rglob("*.gtr") if p.is_file())
    if not archives:
        result["ok"] = False
        result["errors"].append("expected at least one .gtr archive, found 0")
        return result
    result["archives"] = [p.relative_to(dst).as_posix() for p in archives]
    if len(archives) == 1:
        result["archive"] = archives[0].name
    isi = bytes.fromhex("c8cfd2d8ced8e6c3d6ded8bebba7bf90")
    for archive in archives:
        try:
            mtype, entries = mas_tool.read_archive(archive)
        except Exception as exc:
            result["ok"] = False
            result["errors"].append(
                f"{archive.relative_to(dst)}: unreadable archive ({exc})")
            continue
        if mtype != 0:
            result["ok"] = False
            result["errors"].append(
                f"{archive.relative_to(dst)}: archive type {mtype} != 0")
        result["members"] += len(entries)
        for e in entries:
            if e.data and e.data[:4] == _JCA_MAGIC:
                result["ok"] = False
                result["errors"].append(
                    f"{archive.relative_to(dst)}:{e.name}: encrypted member")
            if not e.name.lower().endswith(".gmt") or not e.data:
                continue
            result["gmt_count"] += 1
            if len(e.data) < 0x174 or e.data[8:24] != isi:
                result["ok"] = False
                result["errors"].append(
                    f"{archive.relative_to(dst)}:{e.name}: bad GMT magic")
                continue
            count, first = struct.unpack_from("<II", e.data, 0x16C)
            if not (0 < count <= 256 and first >= 0x174
                    and first + count * 108 <= len(e.data)):
                result["ok"] = False
                result["errors"].append(
                    f"{archive.relative_to(dst)}:{e.name}: bad GMT mesh table")
    archive_names = {p.relative_to(dst).as_posix().lower() for p in archives}
    archive_names |= {p.name.lower() for p in archives}
    all_files = {p.name.lower() for p in dst.rglob("*") if p.is_file()}

    def _ref_name(raw: str) -> str:
        value = raw.split("//", 1)[0].strip()
        if len(value) >= 2 and value[0] == value[-1] == '"':
            value = value[1:-1].strip()
        return value.replace("\\", "/")

    def _ref_exists(raw: str, car_dir: Path) -> bool:
        ref = _ref_name(raw)
        if not ref:
            return True
        for base in (car_dir, dst):
            if (base / ref).is_file():
                return True
        return ref.rsplit("/", 1)[-1].lower() in all_files

    cars = 0
    cas_files = 0
    car_refs_missing: list[str] = []
    for p in sorted(dst.rglob("*")):
        if not p.is_file():
            continue
        data = p.read_bytes()
        suffix = p.suffix.lower()
        if data[:4] == _JCA_MAGIC and suffix != ".gtr":
            result["ok"] = False
            result["errors"].append(f"encrypted config {p}")
        if suffix == ".car":
            cars += 1
            text = data.decode("latin-1", errors="replace")
            if re.search(r"(?mi)^\s*include\s*=", text):
                result["ok"] = False
                result["errors"].append(f"unexpanded include in {p}")
            values = gtl.gdb_key_values(data)
            missing = [k for k in gtl.GTR2_CAR_ONLY_KEYS
                       if k not in values]
            if missing:
                result["ok"] = False
                result["errors"].append(f"{p}: missing car keys {missing}")
            for key in ("hdvehicle", "graphics", "sounds", "headphysics"):
                raw = values.get(key)
                if not raw:
                    continue
                ref_name = _ref_name(raw)
                if ref_name.lower() in _GTR2_SHARED_CAR_FILES:
                    continue
                if not _ref_exists(raw, p.parent):
                    car_refs_missing.append(f"{p}: {key}={ref_name}")
        elif suffix == ".cas":
            cas_files += 1
            text = data.decode("latin-1", errors="replace")
            refs = [m.group(1) for m in re.finditer(
                r"(?im)^\s*MASFile\s*=\s*([^\r\n]+)", text)]
            if not refs:
                result["ok"] = False
                result["errors"].append(f"{p}: missing MASFile reference")
            local_refs = set()
            for raw in refs:
                value = _ref_name(raw)
                if not value:
                    continue
                low = value.lower()
                if low.endswith((".gtl", ".mas", ".bmw")):
                    result["ok"] = False
                    result["errors"].append(
                        f"{p}: stale non-GTR2 MASFile reference: {value}")
                    continue
                if not low.endswith(".gtr"):
                    result["ok"] = False
                    result["errors"].append(
                        f"{p}: non-.gtr MASFile reference: {value}")
                    continue
                base = low.rsplit("/", 1)[-1]
                local_refs.add(base)
                if base not in archive_names:
                    result["warnings"].append(
                        f"{p}: external MASFile reference: {value}")
            if len(archives) == 1:
                only = archives[0].name.lower()
                if only not in local_refs:
                    result["ok"] = False
                    result["errors"].append(
                        f"{p}: missing MASFile reference to "
                        f"{archives[0].name}")
    if cars == 0:
        result["ok"] = False
        result["errors"].append("no .car files in converted car tree")
    if cas_files == 0:
        result["ok"] = False
        result["errors"].append("no .cas files in converted car tree")
    if car_refs_missing:
        result["ok"] = False
        result["errors"].extend(car_refs_missing)
    if not list(dst.rglob("*.hdc")):
        result["ok"] = False
        result["errors"].append("no .hdc physics file in converted car tree")
    if not list(dst.rglob("*.eng")):
        result["ok"] = False
        result["errors"].append("no .eng engine file in converted car tree")
    if not list(dst.rglob("*.tyr")):
        result["warnings"].append("no .tyr tire file in converted car tree")
    result["cars"] = cars
    result["cas_files"] = cas_files
    return result


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source")
    ap.add_argument("target")
    ap.add_argument("--content-root", default=None,
                    help="explicit vehicle-content root for shared MAS search")
    ap.add_argument("--embedded-exe", default=None,
                    help="explicit GSC-family EXE containing embedded configs")
    ap.add_argument("--no-auto-embedded", action="store_true",
                    help="disable automatic GSC-family embedded EXE discovery")
    ap.add_argument("--prefer-embedded", action="store_true",
                    help="use embedded configs when loose files also exist")
    args = ap.parse_args(argv)
    print(convert_car(
        args.source, args.target, content_root=args.content_root,
        embedded_exe=args.embedded_exe,
        auto_embedded=not args.no_auto_embedded,
        prefer_embedded=args.prefer_embedded))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
