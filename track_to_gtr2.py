#!/usr/bin/env python3
"""Assemble a GSC-family track layout into a GTR2-style track directory.

Covers Automobilista, Game Stock Car, Stock Car Extreme, Copa Petrobras,
Top Race 2009, Superleague F2009, TC 2000 and Lexus - all share the ISI
skip=4 GMT encoding. Automobilista ships mesh/texture MAS archives plus loose
AIW/GDB/CAM/CIN per layout and no SCN/TRK at all (corpus-wide: 2 SCN, 0 TRK);
other titles ship an SCN per layout (used when present). This tool bridges the
gap:

* every MAS archive of the location is converted into a GTR2 MAS (``.gtr``):
  GSC-family GMT members are decoded and rebuilt as GTR2-layout GMTs, other
  members (textures, ...) are carried over unchanged;
* loose ``.gdb/.cam/.cin`` of the layout are copied after JCA decryption, and
  the layout ``.AIW`` is rewritten to SimBin conventions;
* a ``.trk`` is produced from the layout's own SCN when it has one, else
  synthesized from a minimal SCN (SearchPath + MASFile list), via
  ``text_convert.scn_to_trk``.

Also covers GTR (2004): its `.gtr` archives are GMOTORMAS10 and its members
are third-magic GTR1 GMTs (converted through `gtr1_to_gmt`), and its existing
TRKs are reused verbatim. Verified on all 14 GTR1 locations (39,934 files, only
the 3 `GMOTOR_GMT_1.00` members rejected).

This produces an offline-validated GTR2 directory tree, not in-game acceptance.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
import tempfile
from pathlib import Path

import gmt_format
import gmt_layout
import gsc_stage_compat
import mas_tool
import media_tool
import simbin_text_tool as stt
import source_vfs
import text_convert


# GTR1 TRKs reference GTR1-only shared archive names; GTR2 ships different
# names (verified in GTR2Steam/GameData/Locations/*/*.trk and shared/).
_GTR2_SKY_BY_TRACK = {
    "anderstorp": "skies_north.gtr",
    "barcelona": "Skies_central.gtr",
    "brno": "Skies_central.gtr",
    "donington": "skies_north.gtr",
    "enna": "skies_south.gtr",
    "estoril": "skies_north.gtr",
    "magny-cours": "SKIES_CENTRAL.GTR",
    "monza": "skies_central.gtr",
    "oschersleben": "skies_north.gtr",
    "spa": "skies_central.gtr",
}


def _gtr2_sky_archive(location_name: str) -> str:
    low = location_name.lower()
    for key in sorted(_GTR2_SKY_BY_TRACK, key=len, reverse=True):
        if key in low:
            return _GTR2_SKY_BY_TRACK[key]
    return "Skies_central.gtr"


def _rewrite_shared_trk(trk_text: str, location_name: str = "") -> str:
    """Rewrite GTR1-era shared MASFile names to GTR2 conventions.

    Only the MASFile filename token is changed; indentation, line endings and
    trailing comments are preserved.
    """
    sky = _gtr2_sky_archive(location_name)
    out = []
    for line in trk_text.splitlines(keepends=True):
        m = re.match(r"^(\s*MASFile\s*=\s*)(\S+)(.*)$", line, re.I | re.S)
        if m:
            value = m.group(2)
            low = value.lower()
            if low == "teammaps.gtr":
                value = "teammaps2.gtr"
            elif low.startswith("skies") and low.endswith(".gtr"):
                value = sky
            line = m.group(1) + value + m.group(3)
        out.append(line)
    return "".join(out)


def _config_bytes(path: Path) -> bytes:
    data = path.read_bytes()
    if data[:4] == b"\x0f\xb1\xff\xff":
        data = media_tool.decrypt_jca_text(data)
    return data


_TEMPLATE: bytes | None = None


def _gtr2_template() -> bytes | None:
    """A stock GTR2 GMT used as the structural template for GTR1 members."""
    global _TEMPLATE
    if _TEMPLATE is None:
        from corpus_paths import CORPUS_ROOT
        path = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
                / "M-FPDriver2.gmt")
        _TEMPLATE = path.read_bytes() if path.is_file() else b""
    return _TEMPLATE or None


_TRACK_TEMPLATE = None


def _gtr2_track_template() -> bytes | None:
    """Stock GTR2 *track* GMT used as the structural template for VRL meshes.

    The car-driver template carries a cockpit driver-arms material
    (WC_DRIVER_ARMS + DRIVER_ARMS textures); GTR2's track loader throws
    std::bad_alloc on it at session load (runtime-verified 2026-12-21).
    A plain Anderstorp rumble-strip mesh yields a track-shaped material
    chain. Its one stock texture field says RMBLA.TGA, while the only
    available stock image has the name RMBLA.DDS; correct that field before
    the template is copied into converted meshes.
    """
    global _TRACK_TEMPLATE
    if _TRACK_TEMPLATE is None:
        from corpus_paths import CORPUS_ROOT
        archive = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
                   / "Anderstorp" / "Anderstorp.gtr")
        _TRACK_TEMPLATE = b""
        if archive.is_file():
            _mtype, entries = mas_tool.read_archive(archive)
            selected = [entry for entry in entries
                        if entry.name.upper() == "XCORNERL1S.GMT"]
            if len(selected) != 1 or selected[0].data is None:
                raise ValueError("stock Anderstorp XCORN template missing or ambiguous")
            textures = _stock_track_template_textures()
            has_tga = any(name == "RMBLA.TGA" for name, _data in textures)
            if not has_tga and not any(name == "RMBLA.DDS"
                                   for name, _data in textures):
                raise ValueError("stock Anderstorp RMBLA texture missing")
            _TRACK_TEMPLATE = _correct_track_template_rmbla(
                selected[0].data, retarget=not has_tga)
    return _TRACK_TEMPLATE or None


def _correct_track_template_rmbla(data: bytes, *, retarget: bool = True) -> bytes:
    """Validate RMBL8 and change its one texture field only when needed."""
    parsed = gmt_format.parse_gmt("XCORNERL1S.GMT", data=data)
    if len(parsed.materials) != 1:
        raise ValueError("unexpected Anderstorp template material count")
    material = parsed.materials[0]
    if (material.name != "RMBL8" or
            len(material.raw) < gmt_format.MATERIAL_FLAGS_OFF + 4 or
            struct.unpack_from("<I", material.raw,
                               gmt_format.MATERIAL_FLAGS_OFF)[0] != 0x68900003 or
            [stage.name for stage in material.stages] !=
            ["L0NOLIGHTING", "L1USEVERTEXONLY", "L2DIFFUSET0"]):
        raise ValueError("unexpected Anderstorp template material/shader")
    records = gmt_format.material_texture_records(material)
    if (len(records) != 1 or records[0]["name"] != "RMBLA.TGA" or
            records[0]["gate"] != 1 or
            records[0]["record_length"] != 172 or
            records[0]["field_bytes"] != b"RMBLA.TGA" + bytes(55)):
        raise ValueError("unexpected Anderstorp template texture layout")
    field_start = parsed.obj_list_offset + 8 + records[0]["field_offset"]
    field_end = field_start + 64
    if data[field_start:field_end] != records[0]["field_bytes"]:
        raise ValueError("Anderstorp template texture offset mismatch")
    if not retarget:
        return data
    corrected = (data[:field_start] + b"RMBLA.DDS" + bytes(55) +
                 data[field_end:])
    check = gmt_format.parse_gmt("XCORNERL1S.GMT", data=corrected)
    if (len(check.materials) != 1 or
            [r["name"] for r in gmt_format.material_texture_records(
                check.materials[0])] != ["RMBLA.DDS"]):
        raise ValueError("Anderstorp template correction failed readback")
    return corrected


_SCGT_VRL_MATERIAL_TEMPLATE = None


def _gtr2_scgt_vrl_material_template() -> bytes | None:
    """Stock GTR2 GMT carrying a one-texture BMP-capable track material."""
    global _SCGT_VRL_MATERIAL_TEMPLATE
    if _SCGT_VRL_MATERIAL_TEMPLATE is None:
        from corpus_paths import CORPUS_ROOT
        archive = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
                   / "Zhuhai" / "Zhuhai.gtr")
        _SCGT_VRL_MATERIAL_TEMPLATE = b""
        if archive.is_file():
            _mtype, entries = mas_tool.read_archive(archive)
            for entry in entries:
                if entry.name.upper() == "SHED1.GMT" and entry.data is not None:
                    parsed = gmt_format.parse_gmt(entry.name, data=entry.data)
                    if any(material.name.casefold() == "twrfence"
                           for material in parsed.materials):
                        _SCGT_VRL_MATERIAL_TEMPLATE = entry.data
                        break
    return _SCGT_VRL_MATERIAL_TEMPLATE or None


def _strip_scn_groups(trk_text: str) -> tuple[str, dict]:
    """Remove SCN ``Group=`` blocks and ``Link=`` lines from a converted TRK.

    F1-era SCN files carry interlinked movable-object groups; no stock GTR2 TRK
    uses Group=/Link= and leaving the cyclic group links in place made GTR2's
    track load spin at VidMan::Init (runtime-verified 2026-12-23). Instance and
    MeshFile definitions are preserved unchanged.
    """
    lines = trk_text.splitlines(keepends=True)
    out: list[str] = []
    i = 0
    groups_removed = 0
    links_removed = 0
    while i < len(lines):
        line = lines[i]
        if re.match(r"(?i)^\s*Group\s*=", line):
            groups_removed += 1
            depth = line.count("{") - line.count("}")
            i += 1
            while i < len(lines):
                depth += lines[i].count("{") - lines[i].count("}")
                i += 1
                if depth <= 0:
                    break
            continue
        if re.match(r"(?i)^\s*Link\s*=", line):
            links_removed += 1
            i += 1
            continue
        out.append(line)
        i += 1
    return "".join(out), {"groups": groups_removed, "links": links_removed}


def _stock_track_template_textures() -> list[tuple[str, bytes]]:
    """Return readable stock Anderstorp RMBLA texture members once."""
    global _TRACK_TEMPLATE_TEXTURES
    if _TRACK_TEMPLATE_TEXTURES is None:
        from corpus_paths import CORPUS_ROOT
        shipped: list[tuple[str, bytes]] = []
        archive = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
                   / "Anderstorp" / "Anderstorpmap.gtr")
        if archive.is_file():
            _mtype, entries = mas_tool.read_archive(archive)
            dds_entries = [entry for entry in entries
                           if entry.name.upper() == "RMBLA.DDS"]
            tga_entries = [entry for entry in entries
                           if entry.name.upper() == "RMBLA.TGA"]
            if (len(dds_entries) > 1 or len(tga_entries) > 1 or
                    (dds_entries and (dds_entries[0].data is None or
                                      not dds_entries[0].data.startswith(b"DDS "))) or
                    (tga_entries and not tga_entries[0].data) or
                    (not dds_entries and not tga_entries)):
                raise ValueError("stock Anderstorp RMBLA image missing or ambiguous")
            for entry in entries:
                if (entry.name.upper() in ("RMBLA.DDS", "RMBLA.TGA")
                        and entry.data is not None):
                    shipped.append((entry.name.upper(), entry.data))
        _TRACK_TEMPLATE_TEXTURES = shipped
    return _TRACK_TEMPLATE_TEXTURES


def _ship_track_template_textures(target: Path) -> list[str]:
    """Copy stock Anderstorp RMBLA images loose into the converted track."""
    names: list[str] = []
    for name, data in _stock_track_template_textures():
        target.mkdir(parents=True, exist_ok=True)
        (target / name).write_bytes(data)
        names.append(name)
    return names


_TRACK_TEMPLATE_TEXTURES: list[tuple[str, bytes]] | None = None


def _mesh_member_name(name: str) -> str:
    """Return the GTR2 archive member name for a converted mesh member.

    CUBE MTS and VRL payloads are converted to GTR2 GMb data; their archive
    member name must carry the ``.gmt`` extension so TRK MeshFile lookups and
    GTR2's loader find them.
    """
    p = Path(name)
    if p.suffix.lower() in (".mts", ".vrl"):
        return p.stem + ".gmt"
    return name


def _rewrite_trk_meshfiles(trk_text: str) -> str:
    """Rewrite TRK ``MeshFile=`` values ending in ``.mts``/``.vrl`` to ``.gmt``."""
    out = []
    for line in trk_text.splitlines(keepends=True):
        m = re.match(r"^(\s*MeshFile\s*=\s*)(\S+)(.*)$", line, re.I | re.S)
        if m and Path(m.group(2)).suffix.lower() in (".mts", ".vrl"):
            value = Path(m.group(2)).stem + ".gmt"
            line = m.group(1) + value + m.group(3)
        out.append(line)
    return "".join(out)




_X_MARKER_INSTANCES = frozenset(
    ("xfinish", "xpitin", "xpitout", "xsector1", "xsector2"))


def _strip_x_marker_instances(trk_text: str) -> tuple[str, dict]:
    """Drop invisible X-marker TRK instances (XFINISH, XPITIN, XPITOUT,
    XSECTOR1, XSECTOR2).

    These instances are ``Render=False`` timing/collision helpers whose GMTs
    trigger a GTR2 ``"Error loading global material <name>"`` abort when the
    package's ``.gtr`` is large (runtime-verified 2026-12-25, Top Race 2009:
    1407 entries / 66 MB).  Removing them is the only converter change that
    makes such tracks load at Level 5.  Timing is handled by GTR2's built-in
    waypoint system, so no functionality is lost.
    """
    lines = trk_text.splitlines(keepends=True)
    out: list[str] = []
    skip = False
    depth = 0
    stripped: list[str] = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        m = re.match(r"^\s*Instance\s*=\s*(\S+)\s*$", line.rstrip("\r\n"), re.I)
        if m and m.group(1).lower() in _X_MARKER_INSTANCES:
            stripped.append(m.group(1))
            depth = 0
            i += 1
            while i < n and "{" not in lines[i]:
                i += 1
            if i < n:
                depth = 1
                i += 1
            while i < n and depth > 0:
                depth += lines[i].count("{") - lines[i].count("}")
                i += 1
            continue
        out.append(line)
        i += 1
    return "".join(out), {"stripped": stripped}

def _cube_mts_scene(data: bytes) -> dict | None:
    """Return the MTS scene when ``data`` holds a CUBE MTS payload.

    Some archives prefix the payload (F1 2002 `cdb.mas` wheels carry ~3.3 KB
    of material/name data before `CUBE_MTS_4.01`), so a ``startswith`` check
    misses most of them. `parse_cube_scene` locates the header anywhere and
    validates the submesh table, which keeps the test cheap and safe.
    """
    if b"CUBE_MTS" not in data:
        return None
    import mts_format
    try:
        return mts_format.parse_cube_scene(data)
    except Exception:
        return None


def _is_isi_encrypted(data: bytes) -> bool:
    """Return True if ``data`` starts with a known ISI encryption header."""
    if len(data) < 16:
        return False
    try:
        import isi_crypt
        sign, _key = isi_crypt.crypt_info(data)
        return sign in isi_crypt.GAMES
    except Exception:
        return False


def _decrypt_isi_member(name: str, data: bytes) -> bytes | None:
    """Decrypt an ISI-encrypted archive member, or return None.

    GSC-family archives wrap GMTs with the skip=4 cipher but textures/media
    with skip=0.  Leaving media encrypted produced archives whose meshes
    parsed offline yet failed in the client with
    ``Error loading global material <name>`` on the first texture load.
    """
    if not _is_isi_encrypted(data):
        return None
    try:
        import isi_crypt
        skip = 4 if Path(name).suffix.lower() == ".gmt" else 0
        return isi_crypt.decrypt_bytes(data, skip)
    except Exception:
        return None


# GTR2 stock skybox hierarchy (from the target reference's location TRKs):
# `skyboxi` plus day/night/sunrise/sunset/sun/moon and rear-view (dayR..)
# children draw from the shared `skies_*.gtr` archives.  GSC/rFactor SCNs use
# a different `skyboxi Render=False -> CLOUDS -> Sky` hierarchy; leaving it
# unchanged makes the GTR2 client render a black 3D frame while 2D HUD still
# draws (see docs/negative-results-index.md §11 / N35).  Canonical text keeps
# the stock formatting (including trailing spaces) so a converted TRK matches
# the runtime-verified skybox variant byte-for-byte.
GTR2_SKYBOX_BLOCK = (
    "Instance=skyboxi\r\n"
    "{\r\n"
    "  Moveable=True \r\n"
    "  MeshFile=skyboxi.gmt CollTarget=False HATTarget=False \r\n"
    "  Instance=day\r\n"
    "  {\r\n"
    "    Moveable=True \r\n"
    "    MeshFile=day.gmt CollTarget=False HATTarget=False \r\n"
    "  }\r\n"
    "  Instance=night\r\n"
    "  {\r\n"
    "    Moveable=True \r\n"
    "    MeshFile=night.gmt CollTarget=False HATTarget=False \r\n"
    "  }\r\n"
    "  Instance=sunrise\r\n"
    "  {\r\n"
    "    Moveable=True \r\n"
    "    MeshFile=sunrise.gmt CollTarget=False HATTarget=False \r\n"
    "  }\r\n"
    "  Instance=sunset\r\n"
    "  {\r\n"
    "    Moveable=True \r\n"
    "    MeshFile=sunset.gmt CollTarget=False HATTarget=False \r\n"
    "  }\r\n"
    "  Instance=sun\r\n"
    "  {\r\n"
    "    Moveable=True VisGroups=(32)\r\n"
    "    MeshFile=sun.gmt CollTarget=False HATTarget=False \r\n"
    "  }\r\n"
    "  Instance=moon\r\n"
    "  {\r\n"
    "    Moveable=True VisGroups=(32)\r\n"
    "    MeshFile=moon.gmt CollTarget=False HATTarget=False \r\n"
    "  }\r\n"
    "  Instance=dayR\r\n"
    "  {\r\n"
    "    Moveable=True\r\n"
    "    MeshFile=dayR.gmt CollTarget=False HATTarget=False\r\n"
    "  }\r\n"
    "  Instance=nightR\r\n"
    "  {\r\n"
    "    Moveable=True\r\n"
    "    MeshFile=nightR.gmt CollTarget=False HATTarget=False\r\n"
    "  }\r\n"
    "  Instance=sunriseR\r\n"
    "  {\r\n"
    "    Moveable=True\r\n"
    "    MeshFile=sunriseR.gmt CollTarget=False HATTarget=False\r\n"
    "  }\r\n"
    "  Instance=sunsetR\r\n"
    "  {\r\n"
    "    Moveable=True\r\n"
    "    MeshFile=sunsetR.gmt CollTarget=False HATTarget=False\r\n"
    "  }\r\n"
    "}"
)


def _instance_block_span(text: str, name: str) -> tuple[int, int] | None:
    """Return the (start, end) span of the first Instance=<name> block."""
    m = re.search(
        r'(?i)\bInstance\s*=\s*"?' + re.escape(name) + r'"?\s*\{', text)
    if not m:
        return None
    brace = text.find('{', m.start(), m.end())
    if brace < 0:
        return None
    depth = 0
    i = brace
    while i < len(text):
        if text.startswith('//', i):
            nl = text.find('\n', i)
            if nl < 0:
                return None
            i = nl + 1
            continue
        ch = text[i]
        if ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0:
                return m.start(), i + 1
        i += 1
    return None


def _normalize_track_skybox(trk: str) -> tuple[str, bool]:
    """Normalize a GSC/rFactor `skyboxi -> CLOUDS -> Sky` hierarchy to GTR2's.

    Replaces only non-GTR2-style `Instance=skyboxi` blocks (those lacking the
    stock ``Instance=day`` child) with the canonical GTR2 skybox hierarchy and
    adds ``MASFile=skies_north.gtr`` after the last MASFile line if no skies
    archive is referenced.  GTR2-style/stock blocks are left byte-identical.
    Returns ``(trk_text, changed)``.
    """
    span = _instance_block_span(trk, "skyboxi")
    if span is None:
        return trk, False
    start, end = span
    block = trk[start:end]
    if re.search(r'(?i)\bInstance\s*=\s*(?:day|night)\b', block):
        return trk, False
    newline = "\r\n" if "\r\n" in trk else "\n"
    new_block = (GTR2_SKYBOX_BLOCK if newline == "\r\n"
                 else GTR2_SKYBOX_BLOCK.replace("\r\n", "\n"))
    # Preserve the original root skybox mesh name when it differs from the
    # canonical GTR2 skyboxi.gmt. SCGT tracks ship SKBOX.gmt (converted
    # from SKBOX.VRL) but not skyboxi.gmt; replacing the structure is still
    # needed (N35) but the root mesh must exist in the package.
    root_mesh = re.search(
        r'(?im)^\s*MeshFile\s*=\s*([^\s]+)', block)
    if root_mesh:
        root_name = root_mesh.group(1)
        if root_name.lower() != "skyboxi.gmt":
            new_block = new_block.replace("MeshFile=skyboxi.gmt",
                                          f"MeshFile={root_name}", 1)
    out = trk[:start] + new_block + trk[end:]
    if not re.search(r'(?im)^\s*MASFile\s*=\s*[^\r\n]*skies[^\r\n]*$', out):
        mas = list(re.finditer(r'(?im)^[ \t]*MASFile\s*=[^\r\n]*(?:\r?\n|$)', out))
        if mas:
            pos = mas[-1].end()
            if not out[:pos].endswith(('\n', '\r')):
                insert = newline + "MASFile=skies_north.gtr" + newline
                out = out[:pos] + insert + out[pos:]
            else:
                out = out[:pos] + f"MASFile=skies_north.gtr{newline}" + out[pos:]
        else:
            # Minimal synthetic TRKs may have no MASFile line; insert after
            # the CUBEASF header line if present, otherwise at start.
            m = re.match(r'(?im)^CUBEASF[^\r\n]*(?:\r?\n|$)', out)
            pos = m.end() if m else 0
            out = out[:pos] + f"MASFile=skies_north.gtr{newline}" + out[pos:]
    return out, True


def _normalize_trk_view(trk: str) -> tuple[str, dict]:
    """Normalize GTR2 View=mainview/rearview Clear= and ClipPlanes= settings.

    rFactor / Reiza scenes frequently use ``Clear=False`` (leaving previous 2D
    monitor UI pixels visible behind sky/horizon gaps in GTR2's framebuffer) or
    extreme far clip planes like ``ClipPlanes=(0.50,1000000.00)`` (collapsing
    24-bit Z-buffer precision). Stock GTR2 tracks use ``Clear=True`` and
    ``ClipPlanes=(0.50, 1500.00)``.
    """
    clear_fixed = 0
    clip_clamped = 0

    def _fix_clear(m: re.Match) -> str:
        nonlocal clear_fixed
        clear_fixed += 1
        return f"{m.group(1)}True"

    def _fix_clip(m: re.Match) -> str:
        nonlocal clip_clamped
        near = float(m.group(2))
        far = float(m.group(3))
        if far > 5000.0 or near < 0.05:
            clip_clamped += 1
            new_near = max(near, 0.50) if far > 5000.0 else max(near, 0.05)
            new_far = min(far, 1500.0)
            return f"{m.group(1)}({new_near:.2f}, {new_far:.2f})"
        return m.group(0)

    out = re.sub(r'(?im)^(\s*Clear\s*=\s*)False\b', _fix_clear, trk)
    out = re.sub(
        r'(?im)^(\s*ClipPlanes\s*=\s*)\(\s*([0-9.+-]+)\s*,\s*([0-9.+-]+)\s*\)',
        _fix_clip, out)
    return out, {"clear_fixed": clear_fixed, "clip_clamped": clip_clamped}


# Exact 29 surface prefixes from stock GTR2 GameData/Locations/specialfx.tec.
# Binary RE of GTR2.exe 0x45dfd0 -> 0x54e0a0 -> 0x54d780 proved that
# HATManager::Build drops EVERY HATTarget=True triangle whose material name
# does not start with one of these prefixes (case-insensitive prefix match,
# strstr(mat, token) == mat).
STOCK_TDF_PREFIXES = (
    "B1ROAD", "B2ROAD", "B3ROAD", "BRICK", "BSAND", "CEMA", "CMWL", "CONC",
    "CWAL", "DIRT", "DRAIN", "FLDGRASS", "GBER", "GBRM", "GRAS", "GRAV",
    "GRDR", "GRV", "LGROAD", "LOGO", "MARBLES", "RDGRASS", "RDGREEN",
    "RMBBL", "RMBL", "ROAD", "SAND", "SBER", "TWALL",
)

# Animated/signal/non-drivable material tokens that must NEVER be renamed by
# HAT floor prefix normalization.
_NON_FLOOR_MATERIAL_TOKENS = (
    "GLOW", "STLITE", "PTLIT", "PITLTA", "STARTLIGHT", "FLAG", "WINDOW",
    "AWNING", "FENCE", "TREE", "SIGN", "BANNER", "GLASS", "LIGHT",
)


def _is_tdf_valid_material(mat_name: str) -> bool:
    """Return True if *mat_name* matches a stock GTR2 specialfx.tec prefix."""
    upper = (mat_name or "").strip().upper()
    return bool(upper) and any(upper.startswith(p) for p in STOCK_TDF_PREFIXES)


def _suggest_hat_tdf_prefix(mat_name: str) -> str:
    """Choose a stock GTR2 specialfx.tec prefix for a drivable HAT floor material."""
    upper = (mat_name or "").strip().upper()
    if "MARBLE" in upper:
        return "MARBLES_"
    if "GRASS" in upper or "TURF" in upper:
        return "GRAS_"
    if "GRAV" in upper or "GRVL" in upper:
        return "GRAV_"
    if "SAND" in upper:
        return "SAND_"
    if "DIRT" in upper or "MUD" in upper:
        return "DIRT_"
    if "RMBL" in upper or "KERB" in upper or "CURB" in upper:
        return "RMBL_"
    if any(tok in upper for tok in (
            "PBUILD", "CEMENT", "CONC", "CEMA", "CMWL", "CMWALL", "GARAGE", "PAD")):
        return "CONC_"
    return "ROAD_"


def _extract_hat_target_meshes(trk_text: str) -> set[str]:
    """Return lowercase GMT basenames referenced with ``HATTarget=True`` in TRK."""
    hat_meshes: set[str] = set()
    # Direct single-line MeshFile=... HATTarget=True
    for m in re.finditer(
            r"(?im)^\s*MeshFile\s*=\s*([^\s\{]+).*\bHATTarget\s*=\s*True\b",
            trk_text):
        hat_meshes.add(m.group(1).strip().strip('"').lower())
    # Instance={ ... } blocks where HATTarget=True applies to the instance
    i = 0
    n = len(trk_text)
    while i < n:
        m = re.search(r"(?im)^\s*Instance\s*=\s*\S+", trk_text[i:])
        if not m:
            break
        brace = trk_text.find("{", i + m.end())
        if brace < 0:
            break
        depth = 0
        j = brace
        while j < n:
            if trk_text[j] == "{":
                depth += 1
            elif trk_text[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        body = trk_text[brace + 1:j]
        i = j + 1
        if re.search(r"(?i)\bHATTarget\s*=\s*True\b", body):
            for mm in re.finditer(r"(?im)^\s*MeshFile\s*=\s*([^\s\{]+)", body):
                hat_meshes.add(mm.group(1).strip().strip('"').lower())
    return hat_meshes


def _load_hat_meshes(trk_text: str, target_dir: Path,
                     content_dir: Path | None = None) -> tuple[set[str], dict[str, bytes]]:
    """Load HATTarget=True mesh payloads from target_dir (and optional content_dir)."""
    hat_meshes = _extract_hat_target_meshes(trk_text)
    mesh_data: dict[str, bytes] = {}
    if not hat_meshes:
        return hat_meshes, mesh_data
    roots = [Path(target_dir)]
    if content_dir is not None and Path(content_dir).is_dir():
        roots.append(Path(content_dir))
    for root in roots:
        if not root.is_dir():
            continue
        for p in sorted(root.rglob("*")):
            if not p.is_file():
                continue
            suf = p.suffix.lower()
            if suf == ".gmt":
                key = p.name.lower()
                if key in hat_meshes and key not in mesh_data:
                    mesh_data[key] = p.read_bytes()
            elif suf in (".gtr", ".mas"):
                try:
                    _mt, es = mas_tool.read_archive(p)
                except Exception:
                    continue
                for e in es:
                    nm = e.name.replace("\\", "/").rsplit("/", 1)[-1].lower()
                    if nm in hat_meshes and nm not in mesh_data and e.data:
                        mesh_data[nm] = e.data
    return hat_meshes, mesh_data


def _build_hat_floor_grid(hat_mesh_data: dict[str, bytes],
                          cell_size: float = 16.0) -> tuple[dict, int]:
    """Build an XZ spatial grid of upward-facing (fny > 0) HATTarget triangles."""
    import math
    grid: dict[tuple[int, int], list] = {}
    total_tris = 0
    for mf, data in hat_mesh_data.items():
        try:
            g = gmt_format.parse_gmt(mf, data)
        except Exception:
            continue
        for mesh in g.meshes:
            verts = [(v.x, v.y, v.z) for v in mesh.base_vertices]
            if not verts or len(mesh.index_data) < 10:
                continue
            mat_idx = mesh.record.material_index
            mat_name = (g.materials[mat_idx].name
                        if 0 <= mat_idx < len(g.materials) else "")
            tdf_ok = _is_tdf_valid_material(mat_name)
            cnt = (len(mesh.index_data) - 4) // 2
            try:
                idxs = struct.unpack_from(f"<{cnt}H", mesh.index_data, 4)
            except Exception:
                continue
            for k in range(0, (len(idxs) // 3) * 3, 3):
                i0, i1, i2 = idxs[k], idxs[k + 1], idxs[k + 2]
                if i0 >= len(verts) or i1 >= len(verts) or i2 >= len(verts):
                    continue
                v0, v1, v2 = verts[i0], verts[i1], verts[i2]
                # GTR2 upward face normal: cross(v2 - v0, v1 - v0).y > 0
                ux, uz = v2[0] - v0[0], v2[2] - v0[2]
                vx, vz = v1[0] - v0[0], v1[2] - v0[2]
                if (uz * vx - ux * vz) <= 0.0:
                    continue
                minx = min(v0[0], v1[0], v2[0])
                maxx = max(v0[0], v1[0], v2[0])
                minz = min(v0[2], v1[2], v2[2])
                maxz = max(v0[2], v1[2], v2[2])
                tri = (v0, v1, v2, mf, mat_name, tdf_ok)
                total_tris += 1
                for cx in range(math.floor(minx / cell_size),
                                math.floor(maxx / cell_size) + 1):
                    for cz in range(math.floor(minz / cell_size),
                                    math.floor(maxz / cell_size) + 1):
                        grid.setdefault((cx, cz), []).append(tri)
    return grid, total_tris


def _query_hat_floor_hits(
    px: float,
    py: float,
    pz: float,
    grid: dict,
    *,
    cell_size: float = 16.0,
    y_below: float = 2.0,
    y_above: float = 0.5,
) -> list[tuple[float, str, str, bool]]:
    """Return ``(hit_y, mesh_name, mat_name, is_tdf_valid)`` within ``[py-y_below, py+y_above]``."""
    import math
    hits: list[tuple[float, str, str, bool]] = []
    cell = grid.get((math.floor(px / cell_size), math.floor(pz / cell_size)), ())
    for v0, v1, v2, mf, mat_name, tdf_ok in cell:
        x0, y0, z0 = v0
        x1, y1, z1 = v1
        x2, y2, z2 = v2
        denom = (z1 - z2) * (x0 - x2) + (x2 - x1) * (z0 - z2)
        if abs(denom) < 1e-10:
            continue
        a = ((z1 - z2) * (px - x2) + (x2 - x1) * (pz - z2)) / denom
        b = ((z2 - z0) * (px - x2) + (x0 - x2) * (pz - z2)) / denom
        c = 1.0 - a - b
        if a >= -1e-6 and b >= -1e-6 and c >= -1e-6:
            hy = a * y0 + b * y1 + c * y2
            if py - y_below <= hy <= py + y_above:
                hits.append((hy, mf, mat_name, tdf_ok))
    return hits


def _four_wheel_points(
    gx: float, gz: float, yaw: float = 0.0,
    half_track: float = 0.85, half_wheelbase: float = 1.4,
) -> list[tuple[float, float]]:
    import math
    cy, sy = math.cos(yaw), math.sin(yaw)
    return [
        (gx + lx * cy + lz * sy, gz - lx * sy + lz * cy)
        for lx, lz in ((-half_track, -half_wheelbase),
                       (half_track, -half_wheelbase),
                       (-half_track, half_wheelbase),
                       (half_track, half_wheelbase))
    ]


def _has_hat_floor_at(tx: float, tz: float, hat_mesh_data: dict[str, bytes],
                      y_threshold: float | None = None,
                      *, require_tdf: bool = True) -> bool:
    """Check if ``(tx, tz)`` has an upward-facing ``HATTarget=True`` floor."""
    grid, _ = _build_hat_floor_grid(hat_mesh_data)
    if y_threshold is None:
        hits = _query_hat_floor_hits(tx, 0.0, tz, grid, y_below=1e6, y_above=1e6)
    else:
        hits = _query_hat_floor_hits(tx, y_threshold, tz, grid)
    if require_tdf:
        return any(h[3] for h in hits)
    return bool(hits)


def _rename_materials_in_gmt(data: bytes, rename_map: dict[str, str]) -> tuple[bytes, int]:
    """Rewrite 64-byte NUL-padded material names in place (case-insensitive map)."""
    if not data or not rename_map or not gmt_layout.is_new(data):
        return data, 0
    try:
        obj_off = struct.unpack_from("<I", data, 0)[0]
        if obj_off < 8 or obj_off + 8 > len(data):
            return data, 0
        tail = data[obj_off:]
        _h0, _h1, count = struct.unpack_from("<HHI", tail, 0)
        if count <= 0 or count > 4096:
            return data, 0
        starts = gmt_format._find_material_starts(tail, count)
        if len(starts) != count:
            return data, 0
    except Exception:
        return data, 0
    out = bytearray(data)
    changed = 0
    for st in starts:
        off = obj_off + st
        raw_name = out[off:off + 64].split(b"\0", 1)[0].decode("latin-1", "replace").strip()
        new_name = rename_map.get(raw_name.upper())
        if not new_name or new_name == raw_name:
            continue
        encoded = new_name.encode("ascii", errors="replace")[:63]
        out[off:off + 64] = encoded + b"\0" * (64 - len(encoded))
        changed += 1
    return (bytes(out) if changed else data), changed


def _ensure_hat_floor_tdf_prefixes(
    target_dir: Path,
    content_dir: Path | None = None,
) -> dict:
    """Prefix non-TDF floor materials on ``HATTarget=True`` meshes so GTR2 includes them in HAT.

    ``GTR2.exe`` ``0x45dfd0`` -> ``0x54e0a0`` -> ``0x54d780`` drops every
    ``HATTarget=True`` triangle whose material name does not start with a
    ``specialfx.tec`` prefix.  Tracks whose garage/pit/apron floors use names
    like ``PBUILDA``, ``XXXCMWLA``, or ``PBUILD_CEMENT_DARK`` lose their entire
    garage/pit HAT and crash at static ``0x51d61f``.
    """
    target_dir = Path(target_dir)
    trk_path = next((p for p in sorted(target_dir.iterdir())
                     if p.is_file() and p.suffix.lower() == ".trk"), None)
    if trk_path is None:
        return {"renamed_materials": {}, "gmts_patched": 0}
    trk_text = trk_path.read_text(encoding="latin-1", errors="replace")
    hat_meshes, hat_mesh_data = _load_hat_meshes(trk_text, target_dir, content_dir)
    if not hat_mesh_data:
        return {"renamed_materials": {}, "gmts_patched": 0}
    grid, _ = _build_hat_floor_grid(hat_mesh_data)

    # Collect all spawn/pit/grid/teleport positions from AIW to identify floor materials.
    spawn_points: list[tuple[float, float, float]] = []
    aiw_paths = sorted(list(target_dir.glob("*.aiw")) + list(target_dir.glob("*.AIW")))
    if aiw_paths:
        aiw_text = aiw_paths[0].read_text(encoding="latin-1", errors="replace")
        for pat in (
            r"(?m)^\s*GarPos\s*=\s*\(\s*\d+\s*,\s*([^)]+)\)",
            r"(?m)^\s*PitPos\s*=\s*\(([^)]+)\)",
            r"(?m)^\s*GridPos\s*=\s*\(\s*\d+\s*,\s*([^)]+)\)",
            r"(?m)^\s*TeleportPos\s*=\s*\(\s*\d+\s*,\s*([^)]+)\)",
        ):
            for m in re.finditer(pat, aiw_text):
                nums = [float(x) for x in re.findall(
                    r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", m.group(1))]
                if len(nums) >= 3 and not (nums[0] == 0.0 and nums[1] == 0.0 and nums[2] == 0.0):
                    spawn_points.append((nums[0], nums[1], nums[2]))

    offending: set[str] = set()
    for sx, sy, sz in spawn_points:
        hits = _query_hat_floor_hits(sx, sy, sz, grid)
        if any(h[3] for h in hits):
            continue
        for _hy, _mf, mat_name, tdf_ok in hits:
            if not tdf_ok and mat_name:
                up = mat_name.upper()
                if not any(tok in up for tok in _NON_FLOOR_MATERIAL_TOKENS):
                    offending.add(mat_name)

    # Also catch known drivable rF1/Reiza HATTarget=True non-TDF material patterns
    # (e.g., XXXCMWLA pitlane apron, RDTBC*/RDMARBLES*/RDIL*/RDCP*/RGED* road edges).
    drivable_re = re.compile(
        r"^(?:XXXCMWL|CMWALL|PBUILD_CEMENT|RDTBC|RDMARBLES|RDIL|RDCP|RGED)",
        re.I)
    for mf, data in hat_mesh_data.items():
        try:
            g = gmt_format.parse_gmt(mf, data)
        except Exception:
            continue
        for m in g.materials:
            if m.name and not _is_tdf_valid_material(m.name):
                up = m.name.upper()
                if (drivable_re.match(up)
                        and not any(tok in up for tok in _NON_FLOOR_MATERIAL_TOKENS)):
                    offending.add(m.name)

    if not offending:
        return {"renamed_materials": {}, "gmts_patched": 0}

    rename_map: dict[str, str] = {}
    for orig in sorted(offending):
        prefix = _suggest_hat_tdf_prefix(orig)
        renamed = (prefix + orig)[:63]
        rename_map[orig.upper()] = renamed

    # Patch consistently across all GMTs in target_dir (loose and inside .gtr archives)
    # so GTR2's global material table stays consistent.
    gmts_patched = 0
    for p in sorted(target_dir.rglob("*")):
        if not p.is_file():
            continue
        suf = p.suffix.lower()
        if suf == ".gmt":
            raw = p.read_bytes()
            patched, nchg = _rename_materials_in_gmt(raw, rename_map)
            if nchg:
                p.write_bytes(patched)
                gmts_patched += 1
        elif suf == ".gtr":
            try:
                mtype, entries = mas_tool.read_archive(p, read_data=True)
            except Exception:
                continue
            arc_changed = False
            for entry in entries:
                if not entry.name.lower().endswith(".gmt") or not entry.data:
                    continue
                patched, nchg = _rename_materials_in_gmt(entry.data, rename_map)
                if nchg:
                    entry.data = patched
                    arc_changed = True
                    gmts_patched += 1
            if arc_changed:
                mas_tool.write_archive(p, entries, mas_type=mtype)

    return {
        "renamed_materials": dict(sorted(rename_map.items())),
        "gmts_patched": gmts_patched,
    }


def audit_garpos_hat_floors(
    target_dir: str | Path,
    content_dir: str | Path | None = None,
) -> dict:
    """Audit all non-sentinel AIW GarPos0/PitPos entries for TDF-valid HAT floors."""
    target_dir = Path(target_dir)
    trk_path = next((p for p in sorted(target_dir.iterdir())
                     if p.is_file() and p.suffix.lower() == ".trk"), None)
    aiw_paths = sorted(list(target_dir.glob("*.aiw")) + list(target_dir.glob("*.AIW")))
    if trk_path is None or not aiw_paths:
        return {"error": "missing trk or aiw", "clean": False}
    trk_text = trk_path.read_text(encoding="latin-1", errors="replace")
    hat_meshes, hat_mesh_data = _load_hat_meshes(trk_text, target_dir, content_dir)
    grid, total_tris = _build_hat_floor_grid(hat_mesh_data)
    aiw_text = aiw_paths[0].read_text(encoding="latin-1", errors="replace")
    sec = re.search(r"(?ms)^\[PITS\]\s*\r?\n(.*?)(?=^\[|\Z)", aiw_text)
    if not sec:
        return {"error": "missing [PITS] section", "clean": False}
    blocks = list(re.finditer(
        r"(?ms)^TeamIndex\s*=\s*(\d+)[^\r\n]*\r?\n(.*?)(?=^TeamIndex\s*=|\Z)",
        sec.group(1)))

    tdf_floored = 0
    non_tdf_only: list[dict] = []
    geometrically_unfloored: list[dict] = []
    partial_wheel_unfloored: list[dict] = []
    pit_tdf_floored = 0
    pit_unfloored: list[dict] = []

    for block in blocks:
        ti = int(block.group(1))
        if ti == 51:
            continue
        body = block.group(2)
        gar_m = re.search(r"(?m)^\s*GarPos\s*=\s*\(\s*0\s*,\s*([^)]+)\)", body)
        if gar_m:
            nums = [float(x) for x in re.findall(
                r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", gar_m.group(1))]
            if len(nums) >= 3 and not (nums[0] == 0.0 and nums[1] == 0.0 and nums[2] == 0.0):
                gx, gy, gz = nums[0], nums[1], nums[2]
                hits = _query_hat_floor_hits(gx, gy, gz, grid)
                tdf_hits = [h for h in hits if h[3]]
                if not hits:
                    geometrically_unfloored.append({
                        "team": ti, "pos": [round(gx, 3), round(gy, 3), round(gz, 3)]})
                elif not tdf_hits:
                    non_tdf_only.append({
                        "team": ti, "pos": [round(gx, 3), round(gy, 3), round(gz, 3)],
                        "materials": sorted({h[2] for h in hits})})
                else:
                    om = re.search(r"(?m)^\s*GarOri\s*=\s*\(\s*0\s*,\s*([^)]+)\)", body)
                    yaw = 0.0
                    if om:
                        onums = [float(x) for x in re.findall(
                            r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", om.group(1))]
                        if len(onums) >= 2:
                            yaw = onums[1]
                    miss_w = 0
                    for wx, wz in _four_wheel_points(gx, gz, yaw):
                        wh = _query_hat_floor_hits(wx, gy, wz, grid)
                        if not any(h[3] for h in wh):
                            miss_w += 1
                    if miss_w:
                        partial_wheel_unfloored.append({
                            "team": ti, "missing_wheels": miss_w,
                            "pos": [round(gx, 3), round(gy, 3), round(gz, 3)]})
                    else:
                        tdf_floored += 1
        pit_m = re.search(r"(?m)^\s*PitPos\s*=\s*\(([^)]+)\)", body)
        if pit_m:
            pnums = [float(x) for x in re.findall(
                r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", pit_m.group(1))]
            if len(pnums) >= 3:
                ph = _query_hat_floor_hits(pnums[0], pnums[1], pnums[2], grid)
                if any(h[3] for h in ph):
                    pit_tdf_floored += 1
                else:
                    pit_unfloored.append({
                        "team": ti,
                        "pos": [round(pnums[0], 3), round(pnums[1], 3), round(pnums[2], 3)],
                        "non_tdf_materials": sorted({h[2] for h in ph}),
                    })

    return {
        "package": str(target_dir),
        "hat_target_meshes_referenced": len(hat_meshes),
        "hat_target_meshes_loaded": len(hat_mesh_data),
        "upward_hat_triangles": total_tris,
        "garpos0_tdf_floored": tdf_floored,
        "garpos0_non_tdf_only_count": len(non_tdf_only),
        "garpos0_non_tdf_only_samples": non_tdf_only[:10],
        "garpos0_geometrically_unfloored_count": len(geometrically_unfloored),
        "garpos0_geometrically_unfloored_samples": geometrically_unfloored[:10],
        "garpos0_partial_wheel_unfloored_count": len(partial_wheel_unfloored),
        "garpos0_partial_wheel_unfloored_samples": partial_wheel_unfloored[:10],
        "pitpos_tdf_floored": pit_tdf_floored,
        "pitpos_unfloored_count": len(pit_unfloored),
        "pitpos_unfloored_samples": pit_unfloored[:10],
        "clean": (
            len(non_tdf_only) == 0
            and len(geometrically_unfloored) == 0
            and len(partial_wheel_unfloored) == 0
            and len(pit_unfloored) == 0
        ),
    }


def _project_garpos_to_hat_floor_in_package(
    target_dir: Path,
    content_dir: Path | None = None,
) -> dict | None:
    """Ensure TDF-valid HAT floor materials and project genuinely unfloored GarPos0 entries.

    Step 1: prefix any non-TDF floor material on ``HATTarget=True`` meshes so
    GTR2 ``0x45dfd0`` actually includes the garage/pit floor triangles in HAT.
    Step 2: for every non-sentinel team whose ``GarPos=(0,...)`` still lacks a
    TDF-valid 4-wheel ``HATTarget=True`` floor, project incrementally toward
    ``PitPos`` to the nearest floored point (leaving floored garages untouched).
    """
    target_dir = Path(target_dir)
    tdf_fix = _ensure_hat_floor_tdf_prefixes(target_dir, content_dir)

    trk_path = next((p for p in sorted(target_dir.iterdir())
                     if p.is_file() and p.suffix.lower() == ".trk"), None)
    if trk_path is None:
        return {"tdf_prefix_fix": tdf_fix, "modified": 0, "details": []} if tdf_fix["gmts_patched"] else None
    trk_text = trk_path.read_text(encoding="latin-1", errors="replace")
    _hat_meshes, hat_mesh_data = _load_hat_meshes(trk_text, target_dir, content_dir)
    if not hat_mesh_data:
        return {"tdf_prefix_fix": tdf_fix, "modified": 0, "details": []} if tdf_fix["gmts_patched"] else None
    grid, _ = _build_hat_floor_grid(hat_mesh_data)

    aiw_paths = sorted(list(target_dir.glob("*.aiw")) + list(target_dir.glob("*.AIW")))
    if not aiw_paths:
        return {"tdf_prefix_fix": tdf_fix, "modified": 0, "details": []} if tdf_fix["gmts_patched"] else None
    aiw_path = aiw_paths[0]
    text = aiw_path.read_text(encoding="latin-1", errors="replace")
    sec = re.search(r"(?ms)^\[PITS\]\s*\r?\n(.*?)(?=^\[|\Z)", text)
    if not sec:
        return {"tdf_prefix_fix": tdf_fix, "modified": 0, "details": []} if tdf_fix["gmts_patched"] else None

    def _point_and_wheels_floored(px: float, py: float, pz: float, yaw: float) -> float | None:
        center_hits = [h for h in _query_hat_floor_hits(px, py, pz, grid) if h[3]]
        if not center_hits:
            return None
        for wx, wz in _four_wheel_points(px, pz, yaw):
            if not any(h[3] for h in _query_hat_floor_hits(wx, py, wz, grid)):
                return None
        return max(h[0] for h in center_hits)

    body = sec.group(1)
    team_blocks = list(re.finditer(
        r"(?ms)^TeamIndex\s*=\s*(\d+)[^\r\n]*\r?\n(.*?)(?=^TeamIndex\s*=|\Z)",
        body))
    modified = 0
    details: list[dict] = []
    for block in team_blocks:
        team_idx = int(block.group(1))
        if team_idx == 51:
            continue
        block_body = block.group(2)
        garpos_m = re.search(r"(?m)^\s*GarPos\s*=\s*\(\s*0\s*,\s*([^)]+)\)", block_body)
        if not garpos_m:
            continue
        nums = [float(x) for x in re.findall(
            r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", garpos_m.group(1))]
        if len(nums) < 3 or (nums[0] == 0.0 and nums[1] == 0.0 and nums[2] == 0.0):
            continue
        gx, gy, gz = nums[0], nums[1], nums[2]
        om = re.search(r"(?m)^\s*GarOri\s*=\s*\(\s*0\s*,\s*([^)]+)\)", block_body)
        yaw = 0.0
        if om:
            onums = [float(x) for x in re.findall(
                r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", om.group(1))]
            if len(onums) >= 2:
                yaw = onums[1]
        if _point_and_wheels_floored(gx, gy, gz, yaw) is not None:
            continue  # already has a TDF-valid 4-wheel HAT floor; leave untouched

        pitpos_m = re.search(r"(?im)^\s*PitPos\s*=\s*\(([^)]*)\)", block_body)
        if not pitpos_m:
            continue
        pit_nums = [float(x) for x in re.findall(
            r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", pitpos_m.group(1))]
        if len(pit_nums) < 3:
            continue
        px, py, pz = pit_nums[0], pit_nums[1], pit_nums[2]
        chosen = None
        for step in range(1, 11):
            frac = step / 10.0
            nx = gx + (px - gx) * frac
            ny = gy + (py - gy) * frac
            nz = gz + (pz - gz) * frac
            hy = _point_and_wheels_floored(nx, ny, nz, yaw)
            if hy is not None:
                chosen = (nx, hy, nz, frac)
                break
        if chosen is None:
            continue
        new_x, new_y, new_z, frac = chosen
        old_garpos = garpos_m.group(0)
        new_garpos = f"GarPos=(0,{new_x:.3f},{new_y:.3f},{new_z:.3f})"
        text = text.replace(old_garpos, new_garpos, 1)
        modified += 1
        details.append({
            "team": team_idx,
            "from": [round(gx, 3), round(gy, 3), round(gz, 3)],
            "to": [round(new_x, 3), round(new_y, 3), round(new_z, 3)],
            "frac": frac,
        })
    if modified > 0:
        aiw_path.write_text(text, encoding="latin-1")
    if modified > 0 or tdf_fix["gmts_patched"] > 0:
        return {
            "tdf_prefix_fix": tdf_fix,
            "modified": modified,
            "details": details,
        }
    return None


def _normalize_aiw_pit_sentinel(text: str) -> tuple[str, dict | None]:
    """Add GTR2's player pit sentinel (`TeamIndex=51`) to a converted AIW.

    GTR2's local player resolves pit spots by team index 0x33 (51); every
    stock GTR2 AIW PITS section carries a ``TeamIndex=51`` record (34/34),
    while source GSC/AMS/rFactor AIWs list only the regular team entries
    (0/13 GSC, 0/145 AMS).  The sentinel uses the last team's PitPos/PitOri
    (the nearest existing geometry; stock places the sentinel beyond the
    last team along the pit lane) and zero placeholder garages, matching
    stock TeamIndex=51 records.  Only the appended record changes; callers
    keep all other bytes/line endings intact.  No-op when 51 already exists
    or no PITS section exists.  Returns ``(text, details_or_None)``.
    """
    sec = re.search(r"(?ms)^\[PITS\]\s*\r?\n(.*?)(?=^\[|\Z)", text)
    if not sec:
        return text, None
    body = sec.group(1)
    entries = list(re.finditer(
        r"(?ms)^TeamIndex\s*=\s*(\d+)[^\r\n]*\r?\n(.*?)(?=^TeamIndex\s*=|\Z)",
        body))
    indices = [int(m.group(1)) for m in entries]
    if 51 in indices:
        return text, None
    if not entries:
        return text, None
    last = max(entries, key=lambda m: int(m.group(1)))
    last_body = last.group(2)
    pitpos_m = re.search(r"(?im)^\s*PitPos\s*=\s*([^\r\n]+)", last_body)
    pitori_m = re.search(r"(?im)^\s*PitOri\s*=\s*([^\r\n]+)", last_body)
    if not pitpos_m or not pitori_m:
        return text, None
    pitpos = pitpos_m.group(1).split("//", 1)[0].strip()
    pitori = pitori_m.group(1).split("//", 1)[0].strip()
    newline = "\r\n" if "\r\n" in text else "\n"
    lines = [
        "TeamIndex=51",
        f"PitPos={pitpos}",
        f"PitOri={pitori}",
    ]
    # Match stock TeamIndex=51 shape (34/34 stock sentinel records carry
    # 3x GarPos/GarOri and 3x ScrPos/ScrOri zero placeholders).
    for i in range(3):
        lines.append(f"GarPos=({i},0.000,0.000,0.000)")
        lines.append(f"GarOri=({i},0.000,0.000,0.000)")
    for i in range(3):
        lines.append(f"ScrPos=({i},0.000,0.000,0.000)")
        lines.append(f"ScrOri=({i},0.000,0.000,0.000)")
    sentinel = newline.join(lines) + newline
    body_start, body_end = sec.span(1)
    stripped = body.rstrip()
    content_end = body_start + len(stripped)
    trail = body[len(stripped):]
    if trail.startswith("\r\n"):
        trail_rest = trail[2:]
    elif trail.startswith("\n"):
        trail_rest = trail[1:]
    else:
        trail_rest = trail
    out = (text[:content_end] + newline + sentinel + trail_rest
           + text[body_end:])
    return out, {
        "added": True, "team_index": 51,
        "copied_from_team": int(last.group(1)),
        "pitpos": pitpos, "pitori": pitori,
        "garages_zeroed": 3,
    }


def _aiw_pits_team_positions(text: str) -> dict[int, tuple[float, float, float]]:
    """Return {TeamIndex: PitPos} parsed from the AIW [PITS] section."""
    sec = re.search(r"(?ms)^\[PITS\]\s*\r?\n(.*?)(?=^\[|\Z)", text)
    if not sec:
        return {}
    out: dict[int, tuple[float, float, float]] = {}
    for block in re.finditer(
            r"(?ms)^TeamIndex\s*=\s*(\d+)[^\r\n]*\r?\n(.*?)(?=^TeamIndex\s*=|\Z)",
            sec.group(1)):
        idx = int(block.group(1))
        m = re.search(r"(?im)^\s*PitPos\s*=\s*\(([^)]*)\)", block.group(2))
        if not m:
            continue
        nums = [float(x) for x in re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", m.group(1))]
        if len(nums) >= 3:
            out[idx] = (nums[0], nums[1], nums[2])
    return out


def _aiw_waypoint_blocks(text: str) -> list[dict]:
    """Parse waypoint blocks preserving exact byte spans and key lines."""
    starts = [m.start() for m in re.finditer(r"(?m)^wp_pos\s*=", text)]
    blocks = []
    for k, start in enumerate(starts):
        end = starts[k + 1] if k + 1 < len(starts) else len(text)
        raw = text[start:end]
        stripped = raw.rstrip("\r\n \t")
        trail = raw[len(stripped):]
        pos_m = re.search(r"(?m)^wp_pos\s*=\s*\(([^)]*)\)", stripped)
        br_m = re.search(r"(?m)^wp_branchID\s*=\s*\((\d+)\)", stripped)
        ptr_m = re.search(r"(?m)^WP_PTRS\s*=\s*\(([^)]*)\)", stripped, re.I)
        pos = None
        if pos_m:
            nums = [float(x) for x in re.findall(
                r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", pos_m.group(1))]
            if len(nums) >= 3:
                pos = (nums[0], nums[1], nums[2])
        ptrs = None
        if ptr_m:
            vals = [int(float(x)) for x in re.findall(
                r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", ptr_m.group(1))]
            if len(vals) >= 4:
                ptrs = tuple(vals[:4])
        blocks.append({
            "start": start, "end": end, "raw": raw,
            "stripped": stripped, "trail": trail,
            "pos": pos,
            "branch": int(br_m.group(1)) if br_m else None,
            "ptrs": ptrs,
        })
    return blocks


def _normalize_aiw_sentinel_waypoint(text: str) -> tuple[str, dict | None]:
    """Append a GTR2 stock-shaped sentinel waypoint (branch base+51).

    Census of all 34 stock GTR2 AIWs (2026-12-16): 33 carry exactly one
    sentinel waypoint (wp_branchID = base_pitbox_branch+51: 157 in 27 files
    with base 106, 165 in 6 files with base 114); JNMonza is a special
    no-sentinel variant.  The waypoint sits at TeamIndex=51 PitPos x/z with
    y+0.05, has zero wp_perp/wp_width/wp_dwidth, wp_event=(1.000,0,0),
    wp_bitfields=(1), and 4-field WP_PTRS where field 2 is the waypoint's own
    index and field 4 equals wp_branchID; PIT box parent/exit fields reference
    existing branchID=1 pitlane waypoints.  Conversion appends one cloned
    last-pitbox waypoint (highest branch id) re-tagged to the sentinel branch
    and sentinel position; existing waypoints stay byte-identical and
    number_waypoints increments by one.  No-op when sentinel waypoint already
    exists, no PITS TeamIndex=51/regular team waypoints exist, or there is no
    pitbox waypoint to clone.  Returns (text, details|None).
    """
    pits = _aiw_pits_team_positions(text)
    sentinel_pos = pits.get(51)
    if sentinel_pos is None:
        return text, None
    team0_pos = pits.get(0)
    blocks = _aiw_waypoint_blocks(text)
    if not blocks or team0_pos is None:
        return text, None
    # base pitbox branch id from the waypoint nearest TeamIndex=0 PitPos.
    base_candidates = []
    for b in blocks:
        if b["pos"] and b["branch"] is not None and b["branch"] >= 106:
            d2 = ((b["pos"][0] - team0_pos[0]) ** 2
                  + (b["pos"][2] - team0_pos[2]) ** 2)
            if d2 <= 1.0:  # match TeamIndex0 PitPos x/z within 1 m
                base_candidates.append((d2, b["branch"]))
    if not base_candidates:
        return text, None
    base_candidates.sort()
    base_branch = base_candidates[0][1]
    sentinel_branch = base_branch + 51
    if any(b["branch"] == sentinel_branch for b in blocks):
        return text, None
    pitboxes = [b for b in blocks
                if b["branch"] is not None and b["branch"] >= 106]
    if not pitboxes:
        return text, None
    clone = max(pitboxes, key=lambda b: b["branch"])
    if clone["ptrs"] is None or clone["pos"] is None:
        return text, None
    new_index = len(blocks)
    newline = "\r\n" if "\r\n" in text else "\n"
    x, sy, z = sentinel_pos
    pos_line = f"wp_pos=({x:.4f},{sy + 0.05:.4f},{z:.4f})"
    ptrs_line = (f"WP_PTRS=({clone['ptrs'][0]},{new_index},"
                 f"{clone['ptrs'][2]},{sentinel_branch})")
    lines = clone["stripped"].split("\n")
    # Work with stripped line text and restore newline style at join time.
    out_lines = []
    for raw_line in lines:
        line = raw_line.rstrip("\r")
        low = line.lstrip().lower()
        if low.startswith("wp_pos"):
            out_lines.append(pos_line)
        elif low.startswith("wp_perp"):
            out_lines.append("wp_perp=(0.0000,0.0000,0.0000)")
        elif low.startswith("wp_width"):
            out_lines.append("wp_width=(0.000,0.000,0.000,0.000)")
        elif low.startswith("wp_dwidth"):
            out_lines.append("wp_dwidth=(0.000,0.000,0.000,0.000)")
        elif low.startswith("wp_branchid"):
            out_lines.append(f"wp_branchID=({sentinel_branch})")
        elif low.startswith("wp_bitfields"):
            out_lines.append("wp_bitfields=(1)")
        elif low.startswith("wp_ptrs"):
            out_lines.append(ptrs_line)
        else:
            out_lines.append(line)
    new_block = newline.join(out_lines)
    # Insert after the final waypoint block, before the trailing blank line.
    last = blocks[-1]
    trailing = last["trail"]
    if trailing.startswith("\r\n"):
        rest = trailing[2:]
    elif trailing.startswith("\n"):
        rest = trailing[1:]
    else:
        rest = newline + trailing
    before = text[:last["start"]]
    out = (before + last["stripped"] + newline + new_block + newline
           + rest + text[last["end"]:])
    # Update number_waypoints header count (one added waypoint).
    m = re.search(r"(?m)^(\s*number_waypoints\s*=\s*)(\d+)", out)
    if m:
        out = out[:m.start(2)] + str(int(m.group(2)) + 1) + out[m.end(2):]
    return out, {
        "added": True, "branch_id": sentinel_branch,
        "base_branch_id": base_branch, "index": new_index,
        "cloned_from_index": blocks.index(clone),
        "cloned_from_branch": clone["branch"],
        "parent": clone["ptrs"][0], "exit": clone["ptrs"][2],
        "pitpos": [x, sy, z], "wp_pos": [x, round(sy + 0.05, 4), z],
        "number_waypoints": int(m.group(2)) + 1 if m else None,
        "shape": {"perp_zero": True, "width_zero": True, "dwidth_zero": True,
                  "bitfields": 1, "event": "(1.000,0,0)",
                  "self_index": new_index, "branch_field": sentinel_branch},
    }


_GDB_TEMPLATE: str | None = None


def _gtr2_gdb_template() -> str | None:
    """Read a stock GTR2 GDB as a schema/default-value template."""
    global _GDB_TEMPLATE
    if _GDB_TEMPLATE is None:
        from corpus_paths import CORPUS_ROOT
        path = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
                / "Anderstorp" / "3Anderstorp.gdb")
        _GDB_TEMPLATE = (path.read_text(encoding="latin-1")
                         if path.is_file() else "")
    return _GDB_TEMPLATE or None


def _format_gdb_length(lap_length_m: float | None) -> str:
    if not lap_length_m or lap_length_m <= 0:
        return "0.000 mi/0.000 km"
    return (f"{lap_length_m / 1609.344:.3f} mi/"
            f"{lap_length_m / 1000.0:.3f} km")


def _synthesize_gdb(track_name: str,
                    lap_length_m: float | None = None) -> bytes:
    """Build a stock-key-complete GDB when a source layout ships none.

    GTR2 Race Weekend resolves a track only when the GDB top-level block
    matches the installed track folder/TRK stem, and the monitor/session UI
    requires the stock GDB key set (a minimal block caused the static
    ``0x51d61f`` null monitor-slot crash on F1 2002 Hungary, 2026-12-23).
    Reuse a stock GDB template's key/section layout with track identity
    fields replaced; fall back to a minimal block if no template present.
    """
    block = re.sub(r"[^A-Za-z0-9_.-]+", "_", track_name).strip("_") or "Track"
    template = _gtr2_gdb_template()
    if template:
        lines = template.splitlines(keepends=True)
        out: list[str] = []
        replaced_block = False
        for line in lines:
            stripped = line.strip()
            if not replaced_block and stripped and not stripped.startswith("//"):
                ending = line[len(line.rstrip("\r\n")):]
                out.append(block + ending)
                replaced_block = True
                continue
            rep = None
            m = re.match(r"(\s*)([A-Za-z0-9_ ]+?)(\s*=\s*)(.*?)(\r?\n)?$", line)
            if m and m.group(2).strip().lower() in {
                    "ai vehicle filter", "trackname", "eventname",
                    "grandprixname", "venuename", "location", "settingsfolder",
                    "settingscopy", "settingsai", "track record", "length"}:
                key = m.group(2).strip().lower()
                if key == "length":
                    val = _format_gdb_length(lap_length_m)
                elif key == "track record":
                    val = "Unknown"
                elif key == "settingsfolder":
                    val = block
                elif key in ("settingscopy", "settingsai"):
                    val = f"{block}.svm"
                else:
                    val = track_name if key != "ai vehicle filter" else block
                ending = m.group(5) or ""
                # Preserve inline comments only for unchanged numeric values?
                # Identity replacements drop trailing comments safely.
                rep = f"{m.group(1)}{m.group(2)}{m.group(3)}{val}{ending}"
            if rep is not None:
                out.append(rep)
            else:
                out.append(line)
        return "".join(out).encode("latin-1")
    lines = [
        f"// Synthesized GDB for {track_name} (source has no GDB)",
        block,
        "{",
        f"  TrackName = {track_name}",
        f"  EventName = {track_name}",
        f"  GrandPrixName = {track_name}",
        f"  VenueName = {track_name}",
        f"  Location = {track_name}",
        f"  Length = {_format_gdb_length(lap_length_m)}",
        f"  SettingsFolder = {block}",
        "}",
        "",
    ]
    return "\r\n".join(lines).encode("latin-1")


_GDB_RGB_TO_COLOUR = re.compile(
    r"(?im)^(\s*)((?:Sunrise|Sunset|Day|Night|RainDay|RainNight|"
    r"RainSunrise|RainSunset)(?:Ambient|Directional|Fog))RGB(\s*=)"
)


def _complete_gdb_for_gtr2(data: bytes, track_name: str) -> tuple[bytes, dict]:
    """Normalize a foreign GDB to GTR2's stock-key, filter, and naming rules.

    rF1-era GDBs omit most GTR2 session/weather/tire keys and top-level blocks
    (``PitOrder`` / ``NumberSharingPit``), use RGB rather than Colour names,
    and carry rF1 track-property tokens in ``Filter Properties``.  GTR2 can
    load the track far enough to enter a session but then leaves monitor slots
    unpopulated (static ``0x51d61f``) or reports no vehicles satisfy the
    filter.  Rename RGB keys, neutralize non-wildcard filters, and add every
    missing stock template key/block inside the top-level block while
    preserving the source track's own identity and available values.
    """
    import gtl_to_gtr2 as gtl

    text = data.decode("latin-1")
    eol = "\r\n" if "\r\n" in text else "\n"
    info: dict = {}
    text, rgb_count = _GDB_RGB_TO_COLOUR.subn(r"\1\2Colour\3", text)
    if rgb_count:
        info["rgb_colour_renamed"] = rgb_count
    text, north_count = re.subn(
        r"(?im)^(\s*)NorthDirection(\s*=)", r"\1NorthDir\2", text)
    if north_count:
        info["northdir_renamed"] = north_count
    filter_changes = [0]

    def _neutralize_filter(match):
        value = match.group(2).split("//", 1)[0].strip()
        if "*" in value.split():
            return match.group(0)
        filter_changes[0] += 1
        return f"{match.group(1)}*{match.group(3)}"

    text = re.sub(
        r"(?im)^(\s*Filter Properties\s*=\s*)(.*?)(\r?\n|$)",
        _neutralize_filter, text)
    if filter_changes[0]:
        info["filter_rewritten"] = filter_changes[0]
    present = gtl.gdb_key_values(text.encode("latin-1"))
    present_blocks = {
        m.group(1).strip().lower()
        for m in re.finditer(
            r"(?m)^\s*([A-Za-z0-9_ ]+?)\s*\r?\n\s*\{", text)
    }
    template = _gtr2_gdb_template()
    if template:
        tmpl_lines = template.splitlines(keepends=True)
        # Find the top-level opening brace line.
        i = 0
        while i < len(tmpl_lines) and "{" not in tmpl_lines[i]:
            i += 1
        i += 1
        missing: list[str] = []
        identity_fallback = {
            "ai vehicle filter": track_name,
            "settingsfolder": track_name,
            "settingscopy": f"{track_name}.svm",
            "settingsai": f"{track_name}.svm",
            "trackname": track_name,
            "eventname": track_name,
            "grandprixname": track_name,
            "venuename": track_name,
            "location": track_name,
            "track record": "Unknown",
            "length": "Unknown",
        }
        seen_added: set[str] = set()
        added_keys = 0
        while i < len(tmpl_lines):
            line = tmpl_lines[i]
            stripped = line.strip()
            if not stripped or stripped.startswith("//"):
                i += 1
                continue
            code = re.sub(r"//.*", "", line).strip()
            if code in ("{", "}"):
                i += 1
                continue
            # Top-level block: name line (or "{") followed by opening brace.
            nxt = i + 1
            while nxt < len(tmpl_lines) and not tmpl_lines[nxt].strip():
                nxt += 1
            if (re.match(r"^[A-Za-z0-9_ .-]+$", stripped)
                    and nxt < len(tmpl_lines)
                    and tmpl_lines[nxt].strip().startswith("{")):
                name = stripped.lower()
                depth = 0
                started = False
                j = i
                while j < len(tmpl_lines):
                    c = re.sub(r"//.*", "", tmpl_lines[j])
                    opens = c.count("{")
                    if opens:
                        started = True
                    depth += opens - c.count("}")
                    j += 1
                    if started and depth <= 0:
                        break
                if name not in present_blocks and name not in seen_added:
                    missing.append("".join(tmpl_lines[i:j]))
                    seen_added.add(name)
                i = j
                continue
            m = re.match(
                r"(\s*)([A-Za-z0-9_ ]+?)(\s*=\s*)(.*?)(\r?\n)?$", line)
            if m:
                key = m.group(2).strip().lower()
                if key and key not in present and key not in seen_added:
                    val = m.group(4).split("//", 1)[0].strip()
                    if key in identity_fallback:
                        val = identity_fallback[key]
                    missing.append(
                        f"  {m.group(2).strip()}{m.group(3)}{val}{eol}")
                    seen_added.add(key)
                    added_keys += 1
            i += 1
        if missing:
            lines = text.splitlines(keepends=True)
            depth = 0
            insert_at = None
            for idx, line in enumerate(lines):
                c = re.sub(r"//.*", "", line)
                depth += c.count("{") - c.count("}")
                if depth <= 0 and c.count("}") and idx > 0:
                    insert_at = idx
                    break
            if insert_at is None:
                insert_at = len(lines)
                missing.insert(0, eol)
            lines[insert_at:insert_at] = missing
            text = "".join(lines)
            info["keys_added"] = added_keys
            if len(missing) > added_keys:
                info["blocks_added"] = len(missing) - added_keys
    else:
        info["keys_added"] = 0
    text, settings_changed = re.subn(
        r"(?im)^(\s*SettingsFolder\s*=\s*).*?(\r?\n|$)",
        rf"\g<1>{track_name}\g<2>", text)
    if settings_changed:
        info["settingsfolder"] = track_name
    return text.encode("latin-1"), info

def _rewrite_gdb_block_name(data: bytes, track_name: str) -> tuple[bytes, str | None]:
    """Align a GDB top-level block identity with the installed track stem.

    GTR2 resolves a PLR-selected track only when the GDB top-level block key
    matches the installed TRK/folder stem.  Source layouts such as AMS
    ``Velopark/Velopark1.gdb`` name the block after the layout variant
    (``Velopark1``) while the converted TRK is ``Velopark.trk``; without this
    rewrite the circuit resolves as ``CIRCUIT: None`` and the session never
    loads.  Preserve indentation and line endings; leave key-only/minimal GDBs
    (no top-level brace) unchanged.
    """
    text = data.decode("latin-1")
    lines = text.splitlines(keepends=True)
    brace_idx = next((i for i, line in enumerate(lines)
                      if line.lstrip().startswith("{")), None)
    if brace_idx is None:
        return data, None
    name_idx = brace_idx - 1
    while name_idx >= 0 and not lines[name_idx].strip():
        name_idx -= 1
    if name_idx < 0:
        return data, None
    line = lines[name_idx]
    stripped = line.strip()
    if not stripped or stripped.startswith("//") or "=" in stripped:
        return data, None
    leading = line[:len(line) - len(line.lstrip())]
    if line.endswith("\r\n"):
        eol = "\r\n"
    elif line.endswith("\n"):
        eol = "\n"
    elif line.endswith("\r"):
        eol = "\r"
    else:
        eol = ""
    lines[name_idx] = f"{leading}{track_name}{eol}"
    return "".join(lines).encode("latin-1"), stripped


def _synthesize_minimal_gdb(track_name: str) -> bytes:
    """Backward-compatible alias for the stock-key GDB synthesizer."""
    return _synthesize_gdb(track_name)


def _convert_member_bytes(name: str, data: bytes,
                          vrl_template: bytes | None = None,
                          image_stems: set[str] | dict[str, str] | None = None,
                          provenance: dict | None = None) -> bytes | None:
    """Convert one mesh member: GTR2 -> plain old -> ISI skip=4 -> MTS -> GTR1.

    ``vrl_template`` overrides the structural template used for VRL members
    (track callers pass :func:`_gtr2_track_template`).  ``image_stems`` is the
    lower-case set of available image stems or a unique mounted DDS-name map
    used to resolve GTR1 material references.
    """
    try:
        decrypted = _decrypt_isi_member(name, data)
        if decrypted is not None:
            data = decrypted
        mts_provenance: dict | None = {} if provenance is not None else None
        stock_track_template = None
        if _cube_mts_scene(data) is not None:
            # F1-era titles pack CUBE MTS meshes (sometimes behind a prefix).
            # Prefer the clean 1-slot L2DIFFUSET0 template (XCORNERL1S.GMT,
            # 0x20004011, zero empty stages) over M-FPDriver2.gmt, which leaves
            # stale DRIVER_ARMS_*.DDS refs in unused slots (verified 2026-12-26:
            # eliminated ARRBODY / 0x5d53e1 on F1 2001 Arrows -> 0 minidumps,
            # 0 CUBE errors).
            stock_track_template = (
                _gtr2_track_template() if vrl_template is None else None)
            template = vrl_template or stock_track_template or _gtr2_template()
            if template is None:
                return None
            import mts_format
            converted = mts_format.to_gtr2_gmt(
                data, template, provenance=mts_provenance)
        elif gmt_layout.is_new(data):
            converted = data
        elif gmt_layout.is_old(data):
            converted = gmt_layout.old_to_new_semantic(data)
        else:
            converted = gmt_layout.gsc_member_to_gtr2(data)
            template = _gtr2_template() if converted is None else None
            if converted is None and template is not None:
                # GTR (2004) uses the third-magic descriptor layout.
                import gtr1_to_gmt
                try:
                    converted = gtr1_to_gmt.gtr1_to_gmt(
                        data, template, image_stems)
                except Exception:
                    converted = None
            if converted is None and template is not None:
                # Sports Car GT packs VRL meshes.
                vrl = stt.read_vrl(data)
                if vrl and vrl["vertex_count"]:
                    import vrl_to_gmt
                    try:
                        if (vrl.get("face_sizes")
                                and vrl.get("face_material_indices")):
                            material_template = (
                                _gtr2_scgt_vrl_material_template())
                            if material_template is not None:
                                options = {}
                                if not vrl.get("material_names"):
                                    options = {
                                        "fallback_material_name": "SCGT_FALLBACK",
                                        "fallback_texture_name": "RMBLA.DDS",
                                    }
                                converted = vrl_to_gmt.build_material_submesh_gmt(
                                    vrl, vrl_template or template,
                                    material_template,
                                    material_template_name="TWRFENCE",
                                    **options)
                        else:
                            converted = vrl_to_gmt.vrl_to_gmt(
                                vrl, vrl_template or template)
                    except Exception:
                        converted = None
        if converted is not None:
            gmt_format.parse_gmt(name, data=converted)
            converted, _stage_changes = gsc_stage_compat.apply_stage2_compat(
                converted)
            converted = gmt_layout.normalize_material_tiers(converted)
            if (provenance is not None
                    and mts_provenance is not None
                    and mts_provenance.get("material_origin") == "template"
                    and b"RMBLA.DDS" not in data.upper()
                    and stock_track_template is not None
                    and template == stock_track_template):
                template_gmt = gmt_format.parse_gmt(
                    "XCORNERL1S.GMT", data=stock_track_template)
                output_gmt = gmt_format.parse_gmt(name, data=converted)
                if (len(template_gmt.materials) == 1
                        and len(output_gmt.materials) == 1
                        and output_gmt.materials[0].raw ==
                        template_gmt.materials[0].raw
                        and [r["name"] for r in
                             gmt_format.material_texture_records(
                                 output_gmt.materials[0])] == ["RMBLA.DDS"]):
                    provenance.update({
                        "material_origin": "stock_track_template",
                        "template_member": "XCORNERL1S.GMT",
                        "template_sha256": hashlib.sha256(
                            stock_track_template).hexdigest(),
                        "fallback_field": "RMBLA.DDS",
                    })
        return converted
    except Exception:
        return None


def _convert_gmt(task: tuple) -> tuple[bytes | None, dict]:
    """Worker: convert one mesh member and return emit-time provenance."""
    name, data, vrl_template, image_stems, collect_provenance = task
    provenance: dict | None = {} if collect_provenance else None
    converted = _convert_member_bytes(
        name, data, vrl_template, image_stems, provenance=provenance)
    return converted, provenance or {}


# Scene/config members are extracted to the package directory (GTR2 reads
# them as loose files), not kept inside the archive.
_EXTRACT_SUFFIXES = (".scn", ".aiw", ".gdb", ".cam", ".cin")


def _extract_member(package_dir: Path, name: str, data: bytes) -> bool:
    """Write a scene/config member loose into the package; True if handled."""
    suffix = Path(name).suffix.lower()
    if suffix not in _EXTRACT_SUFFIXES:
        return False
    if data[:4] == b"\x0f\xb1\xff\xff":
        data = media_tool.decrypt_jca_text(data)
    if suffix == ".aiw":
        aiw_text = stt.aiw_for_simbin(data.decode("latin-1"))
        aiw_text, _sentinel = _normalize_aiw_pit_sentinel(aiw_text)
        aiw_text, _waypoint = _normalize_aiw_sentinel_waypoint(aiw_text)
        data = aiw_text.encode("latin-1")
    package_dir.mkdir(parents=True, exist_ok=True)
    (package_dir / Path(name).name).write_bytes(data)
    return True


def convert_mas(source: Path, target: Path, limit: int = 0,
                jobs: int = 1, vrl_template: bytes | None = None,
                image_stems: set[str] | dict[str, str] | None = None,
                source_root_id: str | None = None,
                source_archive_relative: str | None = None,
                collect_template_provenance: bool = False) -> dict:
    """Convert one AMS MAS archive into a GTR2 MAS archive.

    ``vrl_template`` is forwarded to VRL mesh conversion (track callers pass
    :func:`_gtr2_track_template`).  ``image_stems`` can be lower-case vehicle
    image stems or an exact mounted DDS-name map for GTR1 track materials.
    """
    _mtype, entries = mas_tool.read_archive(source)
    out_entries = []
    report = {"converted": 0, "copied": 0, "failed": 0, "extracted": 0,
              "decrypted": 0, "skipped_by_limit": 0,
              "member_outcomes": []}
    if collect_template_provenance:
        report["proven_template_fallback_members"] = []

    def record_template_fallback(index: int, entry, target_member: str,
                                 converted: bytes, provenance: dict) -> None:
        if (not collect_template_provenance or
                provenance.get("material_origin") != "stock_track_template"):
            return
        report["proven_template_fallback_members"].append({
            "source_member_index": index,
            "source_member": entry.name,
            "source_sha256": hashlib.sha256(entry.data).hexdigest(),
            "target_member_index": len(out_entries),
            "target_member": target_member,
            "target_sha256": hashlib.sha256(converted).hexdigest(),
            **provenance,
        })

    def record_member(index: int, entry, disposition: str,
                      target_member: str | None = None) -> None:
        row = {"member_index": index, "source_member": entry.name,
               "disposition": disposition, "target_member": target_member}
        if source_root_id is not None and source_archive_relative is not None:
            row["record_id"] = (
                f"{source_root_id}|member|{source_archive_relative}|{index}")
        report["member_outcomes"].append(row)
    if jobs > 1:
        gmt_entries = [e for e in entries
                       if e.data is not None
                       and Path(e.name).suffix.lower() in (".gmt", ".mts", ".vrl")]
        if limit:
            gmt_entries = gmt_entries[:limit]
        import os
        from concurrent.futures import ProcessPoolExecutor
        workers = max(1, min(jobs, os.cpu_count() or 1, 4))
        with ProcessPoolExecutor(max_workers=workers) as pool:
            outcomes = list(pool.map(
                _convert_gmt,
                [(e.name, e.data, vrl_template, image_stems,
                  collect_template_provenance)
                 for e in gmt_entries]))
        by_entry_id = {id(e): out for e, out in zip(gmt_entries, outcomes)}
        converted_count = 0
        for idx, entry in enumerate(entries):
            if entry.data is None:
                continue
            # Same semantics as the serial path: stop once the limit is hit.
            if limit and converted_count >= limit:
                for skipped_idx, skipped in enumerate(entries[idx:], idx):
                    if skipped.data is not None:
                        report["skipped_by_limit"] += 1
                        record_member(skipped_idx, skipped, "skipped_by_limit")
                break
            if _is_isi_encrypted(entry.data):
                report["decrypted"] += 1
            if id(entry) in by_entry_id:
                converted, provenance = by_entry_id[id(entry)]
                if converted is None:
                    report["failed"] += 1
                    record_member(idx, entry, "failed")
                    continue
                target_member = _mesh_member_name(entry.name)
                entry = mas_tool.Entry(
                    name=target_member, offset=0,
                    size=len(converted), zsize=0,
                    type=entry.type, flags=entry.flags, data=converted)
                report["converted"] += 1
                converted_count += 1
                record_member(idx, entries[idx], "converted", target_member)
                record_template_fallback(
                    idx, entries[idx], target_member, converted, provenance)
            else:
                decrypted = _decrypt_isi_member(entry.name, entry.data)
                if decrypted is not None:
                    entry = mas_tool.Entry(
                        name=entry.name, offset=0, size=len(decrypted),
                        zsize=0, type=entry.type, flags=entry.flags,
                        data=decrypted)
                decoded_bmp = _decode_archive_bmp_member(source, entry)
                if decoded_bmp is not entry.data:
                    entry = mas_tool.Entry(
                        name=entry.name, offset=0, size=len(decoded_bmp),
                        zsize=0, type=entry.type, flags=entry.flags,
                        data=decoded_bmp)
                if _extract_member(target.parent, entry.name, entry.data):
                    report["extracted"] += 1
                    record_member(idx, entries[idx], "extracted", entry.name)
                    continue
                report["copied"] += 1
                record_member(idx, entries[idx], "copied", entry.name)
            out_entries.append(entry)
        mas_tool.write_archive(target, out_entries, mas_type=0)
        _mtype, written = mas_tool.read_archive(target)
        report["written"] = len(written)
        return report
    for idx, entry in enumerate(entries):
        if entry.data is None:
            continue
        if limit and report["converted"] >= limit:
            for skipped_idx, skipped in enumerate(entries[idx:], idx):
                if skipped.data is not None:
                    report["skipped_by_limit"] += 1
                    record_member(skipped_idx, skipped, "skipped_by_limit")
            break
        if _is_isi_encrypted(entry.data):
            report["decrypted"] += 1
        if Path(entry.name).suffix.lower() in (".gmt", ".mts", ".vrl"):
            provenance = {} if collect_template_provenance else None
            converted = _convert_member_bytes(entry.name, entry.data,
                                              vrl_template, image_stems,
                                              provenance=provenance)
            if converted is not None:
                target_member = _mesh_member_name(entry.name)
                entry = mas_tool.Entry(
                    name=target_member, offset=0,
                    size=len(converted), zsize=0,
                    type=entry.type, flags=entry.flags, data=converted)
                report["converted"] += 1
                record_member(idx, entries[idx], "converted", target_member)
                record_template_fallback(
                    idx, entries[idx], target_member, converted,
                    provenance or {})
            else:
                report["failed"] += 1
                record_member(idx, entries[idx], "failed")
                continue
        else:
            decrypted = _decrypt_isi_member(entry.name, entry.data)
            if decrypted is not None:
                entry = mas_tool.Entry(
                    name=entry.name, offset=0, size=len(decrypted),
                    zsize=0, type=entry.type, flags=entry.flags,
                    data=decrypted)
            decoded_bmp = _decode_archive_bmp_member(source, entry)
            if decoded_bmp is not entry.data:
                entry = mas_tool.Entry(
                    name=entry.name, offset=0, size=len(decoded_bmp),
                    zsize=0, type=entry.type, flags=entry.flags,
                    data=decoded_bmp)
            if _extract_member(target.parent, entry.name, entry.data):
                report["extracted"] += 1
                record_member(idx, entries[idx], "extracted", entry.name)
                continue
            report["copied"] += 1
            record_member(idx, entries[idx], "copied", entry.name)
        out_entries.append(entry)
    mas_tool.write_archive(target, out_entries, mas_type=0)
    _mtype, written = mas_tool.read_archive(target)
    report["written"] = len(written)
    return report


def _decode_raw_bmp_member(name: str, data: bytes) -> bytes:
    """Decode raw 16-byte-header SCGT/F1 `.bmp` RGB blobs to Windows BMP.

    Try the strict SCGT RGB layout first, then the F1 2001 4-byte-row-aligned
    layout. A payload that matches neither format is preserved unchanged.
    Leaving F1 2001 payloads undecoded makes GTR2 abort with
    ``Error loading global material <NAME>`` (verified on Austria
    ``BKA``/``BKAA`` and Arrows ``CARBONFBR``).
    """
    if name.lower().endswith(".bmp") and len(data) > 16 and data[:2] != b"BM":
        bmp = mas_tool.scgt_raw_texture_to_bmp(data)
        if bmp is None:
            bmp = mas_tool.f12001_texture_to_bmp(data)
        if bmp is not None:
            return bmp
    return data


def _decode_archive_bmp_member(archive: Path, entry: mas_tool.Entry) -> bytes:
    """Decode a raw BMP, reconstructing a short type-2 member if needed.

    SCGT MAS can store the final bytes of a texture in the inter-member gap.
    Retry the raw SCGT/F1 decoders against that reconstructed payload only
    when the archive entry's original bytes did not decode. Preserve the
    original member if reconstruction or decoding fails.
    """
    data = entry.data or b""
    decoded = _decode_raw_bmp_member(entry.name, data)
    if (decoded is not data or not entry.name.lower().endswith(".bmp")
            or data[:2] == b"BM" or entry.type != 2
            or entry.orig_size <= len(data)):
        return decoded
    try:
        reconstructed = mas_tool.reconstruct_type2_member(archive, entry)
    except (OSError, ValueError, struct.error):
        return data
    return _decode_raw_bmp_member(entry.name, reconstructed)


def _trk_top_level_instances(text: str) -> list[tuple[str, str]]:
    """Return ``(name, block_text)`` for top-level TRK Instance blocks.

    Comments are stripped before brace tracking so brace-like text in
    comments cannot disturb nesting. Nested instances (e.g. the skybox
    hierarchy) stay inside their parent block.
    """
    cleaned = re.sub(r"//[^\r\n]*", "", text)
    token_re = re.compile(r"(?i)\bInstance\s*=\s*([^\s{]+)\s*\{|([{}])")
    stack: list[int] = []
    current: list | None = None
    blocks: list[tuple[str, str]] = []
    for match in token_re.finditer(cleaned):
        if match.group(1) is not None:
            if current is None and not stack:
                current = [match.group(1).strip('"'), match.start(), None]
            stack.append(match.start())
        elif match.group(2) == "{":
            stack.append(match.start())
        else:
            if not stack:
                continue
            start = stack.pop()
            if current is not None and not stack:
                current[2] = cleaned[start:match.end()]
                blocks.append((current[0], current[2]))
                current = None
    return blocks


def _trk_instance_groups(text: str) -> tuple[set[str], set[str], set[str]]:
    """Partition TRK MeshFile names into moveable / Change=False / static.

    GTR2 gives ``Moveable=True`` and ``Change=False`` instances different
    material global/local semantics from normal static instances; sharing a
    material name across those groups aborts scene loading with
    ``Material global/local mismatch``. ``skyboxi`` is excluded because its
    hierarchy is engine-managed.
    """
    moveable: set[str] = set()
    nochange: set[str] = set()
    static: set[str] = set()
    mesh_re = re.compile(r"(?i)\bMeshFile\s*=\s*([^\s]+)")
    for name, block in _trk_top_level_instances(text):
        if name.lower() == "skyboxi":
            continue
        meshes = set()
        for raw in mesh_re.findall(block):
            token = raw.strip('"').replace("\\", "/")
            meshes.add(token.rsplit("/", 1)[-1].lower())
        if re.search(r"(?i)\bMoveable\s*=\s*True\b", block):
            moveable |= meshes
        elif re.search(r"(?i)\bChange\s*=\s*False\b", block):
            nochange |= meshes
        else:
            static |= meshes
    return moveable, nochange, static


def _gmt_material_signatures(data: bytes) -> list[tuple[int, str, tuple]]:
    """Return ``(absolute_offset, name, signature)`` for each GMT material.

    The signature mirrors the fields that determine GTR2's global material
    template identity: the material flag word, the three shader-level names,
    and the texture count.
    """
    g = gmt_format.parse_gmt("", data=data)
    tail = data[g.obj_list_offset:]
    if len(tail) < 8:
        return []
    _h0, _h1, count = struct.unpack_from("<HHI", tail, 0)
    if count <= 0 or count > 4096:
        return []
    starts = gmt_format._find_material_starts(tail, count)
    name_size = gmt_format.MATERIAL_NAME_SIZE
    flags_off = gmt_layout.MAT_FLAGS_OFF
    shader_off = gmt_format.MATERIAL_SHADER_OFF
    stage_size = gmt_format.MATERIAL_SHADER_STRIDE
    tiers = gmt_format.MATERIAL_SHADER_LEVELS
    texcount_off = gmt_format.MATERIAL_TEXCOUNT_OFF
    out: list[tuple[int, str, tuple]] = []
    for material, start in zip(g.materials, starts):
        offset = g.obj_list_offset + start
        flags = (struct.unpack_from("<I", data, offset + flags_off)[0]
                 if offset + flags_off + 4 <= len(data) else 0)
        shaders = []
        for level in range(tiers):
            s_off = offset + shader_off + level * stage_size
            if s_off + name_size <= len(data):
                shaders.append(
                    data[s_off:s_off + name_size].split(b"\0", 1)[0]
                    .decode("latin-1", "replace").upper())
            else:
                shaders.append("")
        ntex = (struct.unpack_from("<I", data, offset + texcount_off)[0]
                if offset + texcount_off + 4 <= len(data) else 0)
        out.append((offset, material.name, (flags, tuple(shaders), ntex)))
    return out


def _disambiguate_track_materials(
        trk_text: str, archive_paths: list[Path]) -> dict:
    """Rename conflicting track material names across scene GMT archives.

    Two conflict classes abort GTR2 loading with
    ``Material global/local mismatch``:

    * a material shared between ``Moveable=True`` / ``Change=False`` instances
      and static instances (group suffix ``_m`` / ``_nc``);
    * the same static material name carrying different shader/flag/texture
      signatures in different GMTs (variant suffix ``_v2``, ``_v3``, ...).

    Names are rewritten in place in the fixed 64-byte GMT material name slot;
    mesh material indices and the TRK are untouched.
    """
    moveable_gmts, nochange_gmts, static_gmts = _trk_instance_groups(trk_text)
    records: list[dict] = []
    all_used_names: set[str] = set()
    for path in archive_paths:
        if not path.is_file():
            continue
        try:
            _mtype, entries = mas_tool.read_archive(path)
        except Exception:
            continue
        for entry_index, entry in enumerate(entries):
            if not entry.data or Path(entry.name).suffix.lower() != ".gmt":
                continue
            try:
                mats = _gmt_material_signatures(entry.data)
            except Exception:
                continue
            if not mats:
                continue
            gmt_name = Path(entry.name.replace("\\", "/")).name.lower()
            records.append({
                "path": path, "entry_index": entry_index,
                "gmt_name": gmt_name, "mats": mats,
            })
            for _off, name, _sig in mats:
                all_used_names.add(name.lower())

    static_mat_names: set[str] = set()
    static_sigs: dict[str, dict[tuple, str]] = {}
    for rec in records:
        if rec["gmt_name"] not in static_gmts:
            continue
        for _off, name, sig in rec["mats"]:
            low = name.lower()
            static_mat_names.add(low)
            sigs = static_sigs.setdefault(low, {})
            if sig not in sigs:
                sigs[sig] = name

    name_size = gmt_format.MATERIAL_NAME_SIZE

    def alloc_name(base_name: str, suffix: str) -> str:
        limit = name_size - 1
        cand = base_name[:max(1, limit - len(suffix))] + suffix
        index = 2
        while cand.lower() in all_used_names:
            alt = f"{suffix}{index}"
            cand = base_name[:max(1, limit - len(alt))] + alt
            index += 1
        all_used_names.add(cand.lower())
        return cand

    static_variant_map: dict[tuple[str, tuple], str] = {}
    for low, sigs in static_sigs.items():
        if len(sigs) <= 1:
            continue
        for index, (sig, original) in enumerate(sigs.items()):
            if index == 0:
                continue
            static_variant_map[(low, sig)] = alloc_name(
                original, f"_v{index + 1}")

    moveable_map: dict[str, str] = {}
    nochange_map: dict[str, str] = {}
    group_renamed = 0
    variant_renamed = 0
    changes: dict[Path, dict[int, list[tuple[int, str, str, str]]]] = {}
    for rec in records:
        gmt_low = rec["gmt_name"]
        is_static = gmt_low in static_gmts
        is_move_only = gmt_low in moveable_gmts and not is_static
        is_nc_only = (gmt_low in nochange_gmts and not is_static
                      and gmt_low not in moveable_gmts)
        if not is_static and not is_move_only and not is_nc_only:
            continue
        for offset, name, sig in rec["mats"]:
            low = name.lower()
            new_name = None
            if is_move_only and low in static_mat_names:
                if low not in moveable_map:
                    moveable_map[low] = alloc_name(name, "_m")
                new_name = moveable_map[low]
                group_renamed += 1
            elif is_nc_only and low in static_mat_names:
                if low not in nochange_map:
                    nochange_map[low] = alloc_name(name, "_nc")
                new_name = nochange_map[low]
                group_renamed += 1
            elif is_static and (low, sig) in static_variant_map:
                new_name = static_variant_map[(low, sig)]
                variant_renamed += 1
            if new_name and new_name != name:
                changes.setdefault(rec["path"], {}).setdefault(
                    rec["entry_index"], []).append(
                        (offset, name, new_name, rec["gmt_name"]))

    rewritten: list[str] = []
    sample: list[dict] = []
    for path, per_entry in sorted(changes.items(), key=lambda kv: str(kv[0])):
        try:
            _mtype, entries = mas_tool.read_archive(path)
        except Exception:
            continue
        changed_entries = False
        for entry_index, patches in per_entry.items():
            if entry_index >= len(entries) or entries[entry_index].data is None:
                continue
            data = bytearray(entries[entry_index].data)
            for offset, old_name, new_name, gmt_name in patches:
                encoded = new_name.encode("ascii", "replace")[:name_size - 1]
                if offset + name_size > len(data):
                    continue
                data[offset:offset + name_size] = encoded + b"\0" * (
                    name_size - len(encoded))
                if len(sample) < 40:
                    sample.append({
                        "archive": path.name, "gmt": gmt_name,
                        "old": old_name, "new": new_name})
            if per_entry[entry_index]:
                entries[entry_index].data = bytes(data)
                changed_entries = True
        if changed_entries:
            mas_tool.write_archive(path, entries, mas_type=0)
            rewritten.append(path.name)
    return {
        "group_renamed": group_renamed,
        "variant_renamed": variant_renamed,
        "archives_rewritten": sorted(rewritten),
        "samples": sample,
    }



def build(location: str | Path, layout: str | Path, target: str | Path,
          limit: int = 0, jobs: int = 1,
          content_dir: str | Path | None = None,
          name: str | None = None,
          config_location: str | Path | None = None,
          config_layout: str | Path | None = None,
          referenced_only: bool = False,
          resolve_textures: bool = False,
          exact_source_only: bool = False,
          source_backed_dds: bool = False,
          texture_source_roots: list[str | Path] | None = None,
          source_root_id: str | None = None,
          source_root: str | Path | None = None) -> dict:
    """Assemble one puzzle layout into ``target`` (a GTR2 track directory).

    ``config_location``/``config_layout`` optionally supply SCN/TRK/AIW/GDB/
    CAM/CIN from a separate extracted config overlay while media/archives are
    read from ``location``/``layout`` (for titles whose configs live in a RAR).
    ``referenced_only`` limits archive conversion to SCN-referenced archives.
    Supplying both ``source_root_id`` and ``source_root`` exports exact census
    identities for converted archive members. Reused archives remain unassessed.
    """
    if (source_root_id is None) != (source_root is None):
        raise ValueError("source_root_id and source_root must be supplied together")
    if source_backed_dds and not exact_source_only:
        raise ValueError("source-backed DDS aliases require --exact-source-only")
    if source_backed_dds and content_dir is not None:
        raise ValueError("source-backed DDS aliases do not support --content-dir")
    location = Path(location)
    source_root_path = Path(source_root).resolve() if source_root is not None else None
    layout = Path(layout)
    config_location = (Path(config_location) if config_location is not None
                       else location)
    config_layout = (Path(config_layout) if config_layout is not None
                     else layout)
    target = Path(target)
    target.mkdir(parents=True, exist_ok=True)
    report: dict = {"location": location.name, "layout": layout.name,
                    "config_location": str(config_location),
                    "config_layout": str(config_layout),
                    "mas": {}, "configs": [], "trk": None, "unresolved_mas": []}

    # Read the layout SCN first (if any) so its MASFile list can drive which
    # archives to convert - shared archives such as Commonmaps.MAS live at the
    # Locations root, not inside the track folder.
    source_trks = sorted(p for p in config_layout.iterdir()
                         if p.is_file() and p.suffix.lower() == ".trk")
    wanted_trk_stem = (name or layout.name).lower()
    source_trk = next((p for p in source_trks
                       if p.stem.lower() == wanted_trk_stem),
                      source_trks[0] if source_trks else None)
    source_scn = next((p for p in sorted(config_layout.iterdir())
                       if p.suffix.lower() == ".scn"), None)
    embedded_scene = None
    if source_scn is None and config_layout == layout:
        embedded_scene = source_vfs.embedded_track_scene_for_layout(
            location, layout)
    scn_text = None
    if source_scn is not None:
        scn_text = _config_bytes(source_scn).decode("latin-1")
        report["scn_source"] = source_scn.name
    elif embedded_scene is not None:
        exe, display, data = embedded_scene
        scn_text = data.decode("latin-1")
        report["scn_source"] = f"embedded:{exe.name}:{display}"
    else:
        report["scn_source"] = "synthesized"

    search_dirs = [layout, location, location.parent,
                   location.parent / "shared", location.parent / "Shared",
                   location.parent / "Common",
                   location.parent.parent, location.parent.parent / "Shared",
                   location.parent.parent / "Vehicles"]
    embedded_pending: list[tuple[str, bytes]] = []
    referenced = []
    if scn_text is not None:
        for line in scn_text.splitlines():
            m = re.match(r"^\s*MASFile\s*=\s*(.+?)\s*$", line, re.I)
            if m:
                referenced.append(Path(m.group(1).replace("\\", "/")).stem)

    # A scene can list the primary layout's archives while alternate TRKs
    # name additional variant-specific/shared content. Include those TRK
    # references whenever variants coexist, then deduplicate case-insensitively.
    if source_trks and (not referenced or len(source_trks) > 1):
        for trk_path in source_trks:
            trk_text = _config_bytes(trk_path).decode("latin-1")
            for line in trk_text.splitlines():
                m = re.match(r"^\s*MASFile\s*=\s*(.+?)\s*$", line, re.I)
                if m:
                    value = m.group(1).split("//", 1)[0].strip().strip('"')
                    stem = Path(value.replace("\\", "/")).stem
                    if stem and stem.lower() not in {"teammaps", "skies", "misc"}:
                        referenced.append(stem)
    deduped_references = []
    seen_references = set()
    for stem in referenced:
        if stem.lower() not in seen_references:
            seen_references.add(stem.lower())
            deduped_references.append(stem)
    referenced = deduped_references
    # Always convert all archives inside the location folder (some, such as
    # GTR1 Brno_LowTex.gtr, are not listed in the TRK); additionally resolve
    # SCN/TRK-referenced archives from sibling/shared folders (ReizaCommon,
    # Vehicles, GTR1 Locations/shared IGA_TEXTURES.GTR).
    archives = sorted(p for p in location.rglob("*")
                      if p.is_file()
                      and p.suffix.lower() in (".mas", ".gtr", ".gtl"))
    if referenced_only and referenced:
        ref_set = {stem.lower() for stem in referenced}
        archives = [p for p in archives if p.stem.lower() in ref_set]
    known_archives = {p.stem.lower() for p in archives}
    if referenced:
        for stem in referenced:
            if stem.lower() in known_archives:
                continue
            found = None
            for directory in search_dirs:
                if not directory.is_dir():
                    continue
                for candidate in sorted(directory.rglob("*")):
                    if (candidate.is_file()
                            and candidate.suffix.lower() in (".mas", ".gtr", ".gtl")
                            and candidate.stem.lower() == stem.lower()):
                        found = candidate
                        break
                if found:
                    break
            if found:
                if found.name.lower() not in {p.name.lower() for p in archives}:
                    archives.append(found)
                    known_archives.add(stem.lower())
            else:
                embedded = source_vfs.embedded_location_archive_for_name(
                    location, stem + ".MAS")
                if embedded is not None:
                    exe, display, data = embedded
                    report.setdefault("embedded_archives", []).append(
                        {"archive": display, "exe": exe.name,
                         "bytes": len(data)})
                    embedded_pending.append((display, data))
                else:
                    report["unresolved_mas"].append(stem)

    gtr_names = []
    gtr_paths: list[Path] = []
    seen: dict[str, Path] = {}
    content = Path(content_dir) if content_dir is not None else None
    if content is not None:
        # Shared content: convert each location archive ONCE (resumable by
        # existence) instead of duplicating it in every layout package.
        content.mkdir(parents=True, exist_ok=True)
        report["content_dir"] = str(content)
    reused = 0
    embedded_tmp = None
    if embedded_pending:
        embedded_tmp = tempfile.TemporaryDirectory(
            prefix="gtr2_embedded_archives_")
        for display, data in embedded_pending:
            tmp_path = Path(embedded_tmp.name) / Path(
                display.replace("\\", "/")).name
            tmp_path.write_bytes(data)
            archives.append(tmp_path)
    # GTR1 material tables can name a TGA/BMP while the selected source TRK
    # mounts only a same-stem DDS. Supply exact, uniquely selected DDS member
    # names to the GTR1 converter; unmounted LowTex archives are excluded.
    mounted_dds: dict[str, list[tuple[str, str]]] = {}
    # Multiple sibling TRKs contribute to the archive conversion set, but
    # their MASFile lists do not prove a member is mounted by this layout.
    selected_archive_text = (
        _config_bytes(source_trk).decode("latin-1") if source_trk is not None
        else scn_text or "")
    selected_archives: set[str] = set()
    for line in selected_archive_text.splitlines():
        match = re.match(r"^\s*MASFile\s*=\s*(.+?)\s*$", line, re.I)
        if match:
            value = match.group(1).split("//", 1)[0].strip().strip('"')
            selected_archives.add(Path(value.replace("\\", "/")).stem.lower())
    if selected_archives:
        for source in archives:
            if source.stem.lower() not in selected_archives:
                continue
            try:
                _kind, members = mas_tool.read_archive(source, read_data=False)
            except Exception:
                continue
            for member in members:
                member_name = Path(member.name.replace("\\", "/")).name
                if Path(member_name).suffix.lower() == ".dds":
                    mounted_dds.setdefault(Path(member_name).stem.lower(), []).append(
                        (source.name, member_name))
    unique_dds = {
        stem + ".dds": matches[0][1]
        for stem, matches in mounted_dds.items() if len(matches) == 1
    }
    report["mounted_unique_source_dds"] = len(unique_dds)
    report["mounted_ambiguous_source_dds"] = sum(
        len(matches) != 1 for matches in mounted_dds.values())
    try:
        for source in archives:
            archive_key = source.name.lower()
            if archive_key in seen:
                prior_source = seen[archive_key]
                if (source_backed_dds
                        and source.resolve() != prior_source.resolve()):
                    raise ValueError(
                        "source-backed DDS aliases cannot attribute duplicate "
                        f"archive name {source.name}: {prior_source} and {source}")
                if (source_root_id is not None
                        and source.resolve() != prior_source.resolve()):
                    identity = _census_archive_identity(
                        source, source_root_id, source_root_path)
                    _source_type, source_members = mas_tool.read_archive(
                        source, read_data=False)
                    report.setdefault("archive_aliases", []).append({
                        "source_archive_relative": identity["source_archive_relative"],
                        "canonical_source_archive_relative": (
                            prior_source.resolve().relative_to(source_root_path).as_posix()),
                        "disposition": "same_name_unverified",
                        "member_outcomes_status": "not_assessed",
                        "member_outcomes": [
                            {
                                "member_index": index,
                                "source_member": member.name,
                                "disposition": "same_name_unverified",
                                "target_member": None,
                                "record_id": (
                                    f"{identity['source_root_id']}|member|"
                                    f"{identity['source_archive_relative']}|{index}"),
                            }
                            for index, member in enumerate(source_members)
                        ],
                    })
                continue
            seen[archive_key] = source
            destination = (content / (source.stem + ".gtr")
                           if content is not None else target / (source.stem + ".gtr"))
            if content is not None and destination.is_file() and destination.stat().st_size:
                reused += 1
                try:
                    _mtype, existing = mas_tool.read_archive(destination, read_data=False)
                    members = len(existing)
                except Exception:
                    members = 0
                reused_report = {"reused": True, "written": members}
                if source_root_id is not None:
                    identity = _census_archive_identity(
                        source, source_root_id, source_root_path)
                    _source_type, source_members = mas_tool.read_archive(
                        source, read_data=False)
                    reused_report["member_outcomes"] = [
                        {
                            "member_index": index,
                            "source_member": member.name,
                            "disposition": "reused_unverified",
                            "target_member": None,
                            "record_id": (
                                f"{identity['source_root_id']}|member|"
                                f"{identity['source_archive_relative']}|{index}"),
                        }
                        for index, member in enumerate(source_members)
                    ]
                    reused_report["member_outcomes_status"] = "not_assessed"
                report["mas"][source.name] = reused_report
            else:
                identity = _census_archive_identity(
                    source, source_root_id, source_root_path)
                report["mas"][source.name] = convert_mas(
                    source, destination, limit=limit, jobs=jobs,
                    vrl_template=_gtr2_track_template(),
                    image_stems=unique_dds, **identity)
            gtr_names.append(destination.name)
            gtr_paths.append(destination)
    finally:
        if embedded_tmp is not None:
            embedded_tmp.cleanup()
    if content is not None:
        report["archives_reused"] = reused
    if source_backed_dds and embedded_pending:
        raise ValueError("source-backed DDS aliases require on-disk source archives")

    # Per-layout config files; some titles (NASCAR SimRacing, NT2003/2004)
    # keep one shared AIW/CAM at the location root while layout subdirs carry
    # only SCN/GDB/CIN. Fall back to a unique parent-location file when the
    # layout omits a suffix, without inventing or crossing layout identities.
    fallback_used: list[str] = []
    for suffix in (".gdb", ".cam", ".cin", ".aiw"):
        paths = sorted(p for p in config_layout.iterdir()
                       if p.is_file() and p.suffix.lower() == suffix)
        if not paths:
            parent_paths = sorted(
                p for p in config_location.iterdir()
                if p.is_file() and p.suffix.lower() == suffix)
            if len(parent_paths) == 1:
                paths = parent_paths
                fallback_used.append(parent_paths[0].name)
        for path in paths:
            if suffix in (".gdb", ".cam", ".cin"):
                data = _config_bytes(path)
                out_name = path.name
                if suffix == ".gdb":
                    stem = name or layout.name
                    data, old_block = _rewrite_gdb_block_name(data, stem)
                    if old_block is not None and old_block != stem:
                        report.setdefault("gdb_block_renamed", []).append(
                            {"from": old_block, "to": stem})
                    data, gdb_info = _complete_gdb_for_gtr2(data, stem)
                    if gdb_info:
                        report["gdb_normalized"] = gdb_info
                    if len(paths) == 1 and path.stem != stem:
                        out_name = f"{stem}.gdb"
                        report["gdb_renamed"] = {
                            "from": path.name, "to": out_name}
                (target / out_name).write_bytes(data)
                report["configs"].append(out_name)
            elif suffix == ".aiw":
                text = _config_bytes(path).decode("latin-1")
                text = stt.aiw_for_simbin(text)
                text, pit_sentinel = _normalize_aiw_pit_sentinel(text)
                if pit_sentinel is not None:
                    report["aiw_pit_sentinel"] = pit_sentinel
                text, pit_waypoint = _normalize_aiw_sentinel_waypoint(text)
                if pit_waypoint is not None:
                    report["aiw_sentinel_waypoint"] = pit_waypoint
                (target / path.name).write_bytes(text.encode("latin-1"))
                report["configs"].append(path.name)
    if fallback_used:
        report["parent_config_fallbacks"] = fallback_used
    if not any(p.is_file() and p.suffix.lower() == ".gdb"
               for p in target.iterdir()):
        gdb_name = f"{name or layout.name}.gdb"
        lap_length_m = None
        for aiw in sorted(target.glob("*.[Aa][Ii][Ww]")):
            m = re.search(r"(?m)^\s*lap_length\s*=\s*([0-9.eE+-]+)",
                          aiw.read_bytes().decode("latin-1", "ignore"))
            if m:
                try:
                    lap_length_m = float(m.group(1))
                except ValueError:
                    pass
                break
        (target / gdb_name).write_bytes(
            _synthesize_gdb(name or layout.name, lap_length_m))
        report["configs"].append(gdb_name)
        report["gdb_synthesized"] = gdb_name
        report["gdb_synthesized_lap_length_m"] = lap_length_m

    if source_scn is None and scn_text is None:
        packed = next((p for p in sorted(target.iterdir())
                       if p.suffix.lower() == ".scn"), None)
        if packed is not None:
            scn_text = packed.read_bytes().decode("latin-1")
            report["scn_source"] = f"archive:{packed.name}"
    if source_trk is not None:
        # The title already ships a TRK (e.g. GTR 2004): keep it, rewriting
        # GTR1-only shared archive names to GTR2 conventions.
        report["trk_source"] = source_trk.name
        trk_outputs = []
        for source_path in source_trks:
            trk = _config_bytes(source_path).decode("latin-1")
            rewritten = _rewrite_shared_trk(trk, location.name)
            if rewritten != trk:
                report["trk_shared_rewrites"] = report.get("trk_shared_rewrites", 0) + sum(
                    1 for a, b in zip(trk.splitlines(), rewritten.splitlines())
                    if a != b)
                trk = rewritten
            trk_outputs.append((source_path, trk))
    else:
        if scn_text is None:
            scn_lines = ["CUBEASF", "", "SearchPath=."]
            scn_lines += [f"MASFile={name}" for name in gtr_names]
            scn_lines += ["", "View=mainview", ""]
            scn_text = "\r\n".join(scn_lines)
        trk = text_convert.scn_to_trk(
            scn_text, track_name=name or layout.name)
        report["trk_source"] = (
            "scn" if source_scn is not None
            else "embedded_scn" if embedded_scene is not None
            else "synthesized")
    if source_trk is None:
        trk_outputs = [(None, trk)]
    trk_written = []
    processed_trks = []
    for source_path, trk in trk_outputs:
        trk = _rewrite_trk_meshfiles(trk)
        trk, group_strip = _strip_scn_groups(trk)
        if group_strip["groups"] or group_strip["links"]:
            report.setdefault("trk_groups_stripped", []).append(group_strip)
        trk, skybox_normalized = _normalize_track_skybox(trk)
        if skybox_normalized:
            report["skybox_normalization"] = {
                "normalized": True, "skies_archive": "skies_north.gtr"}
        trk, x_strip = _strip_x_marker_instances(trk)
        if x_strip["stripped"]:
            report.setdefault("x_marker_instances_stripped", []).extend(x_strip["stripped"])
        trk, view_norm = _normalize_trk_view(trk)
        if view_norm["clear_fixed"] or view_norm["clip_clamped"]:
            report["view_normalization"] = view_norm
        trk_name = (source_path.name if source_path is not None and len(source_trks) > 1
                    else f"{name or layout.name}.trk")
        trk_path = target / trk_name
        trk_path.write_text(trk, encoding="latin-1")
        trk_written.append(trk_path.name)
        processed_trks.append(trk)
    report["trk"] = (f"{name or layout.name}.trk" if f"{name or layout.name}.trk" in trk_written
                     else trk_written[0])
    if len(trk_written) > 1:
        report["trk_variants"] = trk_written
    report["material_disambiguation"] = _disambiguate_track_materials(
        "\n".join(processed_trks), gtr_paths)
    # Ensure HATTarget=True floor materials carry valid GTR2 specialfx.tec
    # prefixes (0x45dfd0 drops non-TDF triangles from HAT) and project any
    # genuinely unfloored GarPos0 entries onto the nearest TDF-valid floor.
    try:
        garpos_fix = _project_garpos_to_hat_floor_in_package(
            target, content_dir=content_dir)
        if garpos_fix is not None:
            report["garpos_hat_floor_projection"] = garpos_fix
    except Exception as exc:
        report["garpos_hat_floor_projection_error"] = str(exc)
    report["track_template_textures"] = _ship_track_template_textures(
        Path(target))
    if resolve_textures or exact_source_only:
        import track_material_closure as tmc
        roots = ([Path(p) for p in texture_source_roots]
                 if texture_source_roots else [location.parent])
        report["texture_resolution"] = (
            tmc.resolve_package_active_textures(
                Path(target), roots, exact_source_only=exact_source_only))
        report["stage2_compat"] = gsc_stage_compat.compatibility_report()
    if source_backed_dds:
        # Exact-name source resolution runs first, preserving its precedence.
        # The whole-location postpass then proves exact source/output DDS bytes
        # and intersects every selected TRK mount. The single-layout builder
        # flattens selected archives into target, so supply only external and
        # flattened source archives as explicit mappings: repeating a location
        # root archive would wrongly mark its destination ambiguous.
        import rf1_whole_game
        external_sources = tuple(
            source for source in seen.values()
            if source.parent.resolve() != location.resolve())
        report["texture_resolution_pre_alias"] = report.pop("texture_resolution")
        report["source_backed_dds"] = (
            rf1_whole_game._rf1_texture_extension_postpass(
                location, target, external_sources))
        # Recheck after the field patch. A pre-alias unresolved count is not a
        # final package result; no source search is needed because the pass
        # uses DDS members already present in the selected output archives.
        report["texture_resolution"] = (
            tmc.resolve_package_active_textures(
                Path(target), [], exact_source_only=True))
        # The resolver's no-missing fast path omits its usual closure fields.
        final_resolution = report["texture_resolution"]
        final_resolution.setdefault("active_texture_names_after",
                                    final_resolution["active_texture_names"])
        final_resolution.setdefault("complete",
                                    not final_resolution["unresolved"])
    return report


def _census_archive_identity(source: Path, source_root_id: str | None,
                             source_root: Path | None) -> dict:
    """Return exact per-member identity arguments, or none when disabled."""
    if source_root_id is None:
        return {}
    if source_root is None:
        raise ValueError("source_root is required when source_root_id is set")
    try:
        archive_rel = source.resolve().relative_to(source_root)
    except ValueError as exc:
        raise ValueError(f"source archive is outside census root: {source}") from exc
    return {"source_root_id": source_root_id,
            "source_archive_relative": archive_rel.as_posix()}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("location", help="AMS location directory (read-only)")
    ap.add_argument("layout", help="layout directory with AIW/GDB/CAM")
    ap.add_argument("target", help="writable output directory")
    ap.add_argument("--limit", type=int, default=0,
                    help="max GMT members converted per archive (0 = all)")
    ap.add_argument("--jobs", type=int, default=1,
                    help="parallel GMT workers per archive (1 = serial, max 4)")
    ap.add_argument("--name", default=None,
                    help="TRK base name (default: the layout directory name)")
    ap.add_argument("--config-location", default=None,
                    help="separate overlay directory holding parent AIW/CAM")
    ap.add_argument("--config-layout", default=None,
                    help="separate overlay directory holding layout SCN/configs")
    ap.add_argument("--referenced-only", action="store_true",
                    help="convert only archives referenced by the SCN")
    ap.add_argument("--resolve-textures", action="store_true",
                    help="resolve missing active texture refs from same-title "
                         "source archives / documented same-role fallback map")
    ap.add_argument("--exact-source-only", action="store_true",
                    help="resolve only exact source members (implies "
                         "--resolve-textures; never alias or remap fields)")
    ap.add_argument("--source-backed-dds", action="store_true",
                    help="opt-in same-stem TGA/BMP field aliases to exact "
                         "co-mounted source DDS; requires --exact-source-only "
                         "and no --content-dir")
    ap.add_argument("--texture-source-root", action="append", dest="texture_source_roots",
                    default=None,
                    help="read-only root searched by --resolve-textures "
                         "(repeatable; default: location parent)")
    ap.add_argument("--content-dir", default=None,
                    help="shared archive directory: convert location archives "
                         "once there instead of in every layout package")
    ap.add_argument("--source-root-id", default=None,
                    help="exact census root ID for member-outcome exports; "
                         "requires --source-root")
    ap.add_argument("--source-root", default=None,
                    help="read-only census root containing each converted MAS")
    ap.add_argument("--report", default=None, help="write the JSON report here")
    args = ap.parse_args(argv)
    try:
        report = build(
            args.location, args.layout, args.target, limit=args.limit,
            jobs=args.jobs, content_dir=args.content_dir, name=args.name,
            config_location=args.config_location,
            config_layout=args.config_layout,
            referenced_only=args.referenced_only,
            resolve_textures=args.resolve_textures,
            exact_source_only=args.exact_source_only,
            source_backed_dds=args.source_backed_dds,
            texture_source_roots=args.texture_source_roots,
            source_root_id=args.source_root_id, source_root=args.source_root)
    except (OSError, ValueError) as exc:
        print(f"track_to_gtr2: {exc}", file=sys.stderr)
        return 2
    if args.report:
        Path(args.report).write_text(json.dumps(report, indent=2))
    total = {k: sum(m.get(k, 0) for m in report["mas"].values())
             for k in ("converted", "copied", "failed", "written",
                       "skipped_by_limit")}
    print(f"archives={len(report['mas'])} converted={total['converted']} "
          f"copied={total['copied']} failed={total['failed']} "
          f"written={total['written']} "
          f"skipped_by_limit={total['skipped_by_limit']} "
          f"configs={len(report['configs'])} "
          f"trk={report['trk']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
