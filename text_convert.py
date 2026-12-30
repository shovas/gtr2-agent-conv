#!/usr/bin/env python3
"""Text-level rFactor -> GTR2 conversions (SCN -> TRK, AIW rules).

Rules sourced from docs/reuse-rfactortools.md (RacerM tutorial + AIW Repair
Utility). These are best-effort text transformations, not complete converters.
"""
from __future__ import annotations
from corpus_paths import CORPUS_ROOT

import re
import struct
import sys
from pathlib import Path

from simbin_text_tool import aiw_for_simbin


# rF1 material shaders absent from stock GTR2. The L0 remap is guarded below:
# stock L0SPECULART0 has one Pass=(0) slot, while some rF1 materials carry two.
_SHADER_REMAPS = (
    (b"L0SPECULARMAPT0\x00", b"L0SPECULART0\x00"),
    # GTL stage at index 1 is byte-identical to stock L1DIFFUSET0XT1T2 apart
    # from the name; GTL already uses the stock name elsewhere with the same
    # tail-field values (3/3 included in the stock distribution).
    (b"L1DIFFUSET0T1XT2\x00", b"L1DIFFUSET0XT1T2\x00"),
    # ac2gtr2 stage maps, verified against on-disk slice counts in our corpora:
    # GSC L2CMAPADDT0 uses a 2-texture L2 slice like stock L2CMAPT0; the
    # L1T0MULT... variant uses a 4-texture L1 slice matching the mapped target.
    (b"L2CMAPADDT0\x00", b"L2CMAPT0\x00"),
    (b"L1T0MULT1LERPT2T3ALPHACUSTOM\x00", b"L1DIFFUSET0T1XT2T3\x00"),
    # GSC's 288 "18-string" cubemap materials were a string-extraction artifact:
    # the real stage2 slice is (first=7, count=6) = base/spec/bump/cube/MATH/MATH,
    # exactly the stock L2BUMPCMAPSPECMAPADDALPHAREFLECTT0 layout.
    (b"L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0\x00",
     b"L2BUMPCMAPSPECMAPADDALPHAREFLECTT0\x00"),
)
_GSC_OLD = b"L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0"
_GSC_NEW = b"L2BUMPCMAPSPECMAPADDALPHAREFLECTT0"


def remap_gtr2_shader_names(data: bytes) -> bytes:
    """Patch exact null-terminated shader fields without changing GMT length."""
    import gmt_format

    old, new = _SHADER_REMAPS[0]
    if data[8:24] == gmt_format.GMT_MAGIC:
        # Only material shader fields count. A raw bytes.replace could rename a
        # two-texture L0 tier to stock L0SpecularT0 (one pass-0 stage), which
        # becomes unsafe if DX9 falls back to this tier (Jacksonville WIRES).
        try:
            obj_off = struct.unpack_from("<I", data, 0)[0]
            if obj_off < 0x174 or obj_off + 8 > len(data):
                raise ValueError("invalid material table offset")
            tail = data[obj_off:]
            count = struct.unpack_from("<I", tail, 4)[0]
            if count > 4096:
                raise ValueError("invalid material count")
            starts = gmt_format._sequential_material_starts(tail, count)
            if starts is None:
                raise ValueError("ambiguous material boundaries")
            out = bytearray(data)
            for start in starts:
                base = obj_off + start
                field = base + gmt_format.MATERIAL_SHADER_OFF
                if data[field:field + len(old)] != old:
                    continue
                t1_start, t1_count = struct.unpack_from("<II", data, base + 0x90)
                texture_count = struct.unpack_from(
                    "<I", data, base + gmt_format.MATERIAL_TEXCOUNT_OFF)[0]
                if t1_count > 1 or (t1_count and t1_start + t1_count > texture_count):
                    continue
                padded = new + b"\x00" * (len(old) - len(new))
                out[field:field + len(old)] = padded
            data = bytes(out)
        except (ValueError, struct.error):
            pass  # malformed GMT: leave this safety-sensitive remap untouched
    else:
        # Keep the historical exact-string helper behavior for non-GMT callers.
        padded = new + b"\x00" * (len(old) - len(new))
        data = data.replace(old, padded)
    for old, new in _SHADER_REMAPS[1:]:
        if old in data:
            padded = new + b"\x00" * (len(old) - len(new))
            data = data.replace(old, padded)
    return data


def remap_gsc_cubemap_shaders(data: bytes) -> bytes:
    """Remap GSC cubemap shader only when every such level is well-formed.

    Stock `L2BUMPCMAPSPECMAPADDALPHAREFLECTT0` has 8 stage strings (6 textures
    plus two MATH). Converted GSC materials with exactly 8 match it; 18-string
    materials contain malformed duplicated fragments and are left untouched.
    """
    import re

    import gmt_format

    old = _GSC_OLD.decode("ascii")
    try:
        gmt = gmt_format.parse_gmt("x.gmt", data=data)
    except Exception:
        return data
    counts = []
    for material in gmt.materials:
        strings = [value.upper() for value in material.strings]
        if old not in strings:
            continue
        index = strings.index(old) + 1
        while index < len(strings) and not re.match(r"^L[012]", strings[index]):
            index += 1
        counts.append(index - (strings.index(old) + 1))
    if not counts or any(count != 8 for count in counts):
        return data
    padded = _GSC_NEW + b"\x00" * (len(_GSC_OLD) - len(_GSC_NEW))
    return data.replace(_GSC_OLD + b"\x00", padded + b"\x00")


def _gtr2_gdb_template() -> bytes | None:
    """Any stock GTR2 GDB used as a source of canonical session-key values."""
    root = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
    if not root.is_dir():
        return None
    for path in sorted(root.rglob("*.gdb")):
        if path.is_file() and path.read_bytes():
            return path.read_bytes()
    return None


def _gtr2_ani_template() -> bytes | None:
    """Any stock GTR2 ANI used as a source of required motion blocks."""
    root = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
    if not root.is_dir():
        return None
    for path in sorted(root.rglob("*.ani")):
        if path.is_file() and path.read_bytes():
            return path.read_bytes()
    return None


def ensure_shared_masfiles(text: str) -> tuple[str, int]:
    """Add GTR2's stock shared MASFile declarations when a TRK has none."""
    if re.search(r"(?im)^\s*MASFile\s*=", text):
        return text, 0
    lines = [line for line in text.splitlines(keepends=True)]
    insert = "".join(f"MASFile={name}\r\n" for name in
                     ("Skies_central.gtr", "TeamMaps2.gtr", "Misc.gtr"))
    if lines and lines[0].lstrip().upper().startswith("CUBEASF"):
        lines.insert(1, insert)
    else:
        lines.insert(0, insert)
    return "".join(lines), 3


def ensure_gtr2_session_keys(data: bytes, template: bytes) -> tuple[bytes, int]:
    """Append GTR2 session keys absent from a converted ``.gdb`` payload."""
    import gtl_to_gtr2 as gtl

    present = gtl.gdb_key_values(data)
    from_template = gtl.gdb_key_values(template)
    missing = [key for key in gtl.GTR2_SESSION_KEYS if key not in present]
    if not missing:
        return data, 0
    newline = b"\r\n" if b"\r\n" in data else b"\n"
    suffix = b""
    if data and not data.endswith((b"\n", b"\r")):
        suffix = newline
    additions = newline.join(
        (key + "=" + from_template.get(key, "")).encode("latin-1")
        for key in missing)
    return data + suffix + additions + newline, len(missing)


def patch_archive_shaders(path: str | Path) -> int:
    """Remap shader names in every GMT of one output archive; return changes."""
    import mas_tool

    archive = Path(path)
    mtype, entries = mas_tool.read_archive(archive)
    changed = 0
    for entry in entries:
        if not entry.name.lower().endswith(".gmt") or not entry.data:
            continue
        patched = remap_gtr2_shader_names(entry.data)
        patched = remap_gsc_cubemap_shaders(patched)
        if patched != entry.data:
            entry.data = patched
            changed += 1
    if changed:
        mas_tool.write_archive(archive, entries, mas_type=mtype)
    return changed


def decode_config_bytes(data: bytes) -> str:
    """Decode a SimBin/ISI text config, transparently decrypting JCA-wrapped files."""
    from media_tool import decrypt_jca_text
    return decrypt_jca_text(data).decode("latin-1")


KEYVALUE = re.compile(r"^(\s*)([A-Za-z_][\w]*)\s*=\s*(.*?)(\s*)$")


def convert_hdv_to_hdc(source: bytes | str, template: bytes | str) -> bytes | None:
    """Transfer rF1 `.hdv` physics values into a GTR2 `.hdc` template.

    Both formats share 233 keys corpus-wide (396 rF1 keys, 236 GTR2 keys).
    Only lines for shared keys are changed; the template's section headers,
    comments, key order, CRLF endings and GTR2-only values are preserved.
    Returns ``None`` when either input cannot be parsed.
    """
    from simbin_text_tool import parse_hdv

    try:
        src = parse_hdv(source)
        dst = parse_hdv(template)
    except Exception:
        return None
    shared = set(src.values) & set(dst.values)
    if not shared:
        return None
    # HDV/HDC duplicate keys per wheel corner ([FRONTLEFT]..[REARRIGHT]).
    # Match a template key to the same source section first; only fall back
    # to the global last value for keys present in a single source section.
    src_sections_by_key: dict[str, set[str]] = {}
    for sec, key in src.section_values:
        src_sections_by_key.setdefault(key, set()).add(sec)
    text = template.decode("latin-1") if isinstance(template, bytes) else template
    out = []
    replaced = 0
    section = ""
    for line in text.splitlines(keepends=True):
        body = line.rstrip("\r\n")
        sec_match = re.match(r"^\s*\[([^\]]+)\]\s*(?://.*)?$", body)
        if sec_match:
            section = sec_match.group(1).strip().lower()
            out.append(line)
            continue
        match = re.match(r"^(\s*)([A-Za-z_]\w*)\s*=\s*(.*?)(\s*(?://[^\r\n]*)?)$",
                         body)
        if match and match.group(2).lower() in shared:
            key_lower = match.group(2).lower()
            value = src.section_values.get((section, key_lower))
            if value is None and len(src_sections_by_key.get(key_lower, ())) == 1:
                value = src.values[key_lower]
            if value is not None:
                indent, key, _old, trailing = match.groups()
                newline = "\r\n" if line.endswith("\r\n") else ("\n" if line.endswith("\n") else "")
                out.append(f"{indent}{key}={value}{trailing}{newline}")
                replaced += 1
                continue
        out.append(line)
    if not replaced:
        return None
    return "".join(out).encode("latin-1")


_PHYS_LINE_RE = re.compile(r"^(\s*)([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$")


def _phys_text(data: bytes | str) -> str:
    """Decode a physics config, transparently decrypting JCA-wrapped input."""
    if isinstance(data, str):
        return data
    if data[:4] == b"\x0f\xb1\xff\xff":
        from media_tool import decrypt_jca_text
        data = decrypt_jca_text(data)
    return data.decode("latin-1")


def convert_phys_config(source: bytes | str, template: bytes | str) -> bytes | None:
    """Transfer physics values from a source config into a target template.

    Single-occurrence keys shared by both files have their values replaced.
    Repeated keys (``RPMTorque`` torque curves in ``.eng``, ``ratio``/``bevel``
    gear tables in ``.grb``) are block-replaced with the source's complete set
    of lines. Template-only keys, section headers, comments and line endings
    are preserved. Returns ``None`` when there is nothing transferable.
    """
    src_text = _phys_text(source)
    tpl_text = _phys_text(template)

    def parse(text: str):
        """Return (section, key, indent, value, raw_line) for each line."""
        entries = []
        section = None
        for line in text.splitlines(keepends=True):
            body = line.rstrip("\r\n")
            sec = re.match(r"^\s*\[([^\]]+)\]", body)
            if sec:
                section = sec.group(1).strip().lower()
                entries.append((None, None, "", "", line))
                continue
            m = _PHYS_LINE_RE.match(body)
            if m:
                entries.append((section, m.group(2).lower(), m.group(1),
                                m.group(3), line))
            else:
                entries.append((None, None, "", "", line))
        return entries

    src = parse(src_text)
    tpl = parse(tpl_text)
    from collections import Counter
    src_counts = Counter((sec, key) for sec, key, _, _, _ in src if key)
    tpl_counts = Counter((sec, key) for sec, key, _, _, _ in tpl if key)
    single = {k for k, n in src_counts.items() if n == 1 and tpl_counts.get(k) == 1}
    blocks = {k for k in set(src_counts) | set(tpl_counts)
              if src_counts.get(k, 0) > 1 or tpl_counts.get(k, 0) > 1}
    if not single and not blocks:
        return None

    newline = "\r\n" if "\r\n" in tpl_text else "\n"

    def emit(key: str, indent: str, value: str, line: str) -> str:
        if "\r\n" in line:
            nl = "\r\n"
        elif "\n" in line:
            nl = "\n"
        else:
            nl = newline
        return f"{indent}{key}={value}{nl}"

    # Source block lines in source order; template spelling is applied on emit.
    block_lines = {}
    for sec, key, indent, value, line in src:
        if (sec, key) in blocks:
            block_lines.setdefault((sec, key), []).append((indent, value, line))

    src_single = {(sec, key): (ind, val)
                  for sec, key, ind, val, _ in src if (sec, key) in single}
    display = {}
    for sec, _key, _ind, _val, line in tpl:
        m = _PHYS_LINE_RE.match(line.rstrip("\r\n"))
        if m and m.group(2).lower() not in display:
            display[m.group(2).lower()] = m.group(2)
    out = []
    emitted_blocks = set()
    for sec, key, indent, value, line in tpl:
        ident = (sec, key)
        if key and ident in blocks:
            if ident in emitted_blocks:
                continue
            emitted_blocks.add(ident)
            if ident in block_lines:
                for ind, val, src_line in block_lines[ident]:
                    out.append(emit(display.get(key, key), ind, val, src_line))
            else:
                out.append(line)
        elif key and ident in src_single:
            ind, val = src_single[ident]
            out.append(emit(display.get(key, key), ind, val, line))
        else:
            out.append(line)
    # Blocks present only in the source are appended after the template body.
    for ident in sorted(set(block_lines) - emitted_blocks):
        for ind, val, src_line in block_lines[ident]:
            out.append(emit(display.get(ident[1], ident[1]), ind, val, src_line))
    result = "".join(out)
    if result == tpl_text:
        return None
    return result.encode("latin-1")


# RF1 .sfx keys that are engine-model tuning parameters, not sound paths; they
# have no GTR2 .aud counterpart (measured: 131/166 keys are shared, these 35 are
# RF1-only).
_SFX_PARAM_KEYS = frozenset({
    "BrakeBlendSpeeds", "BrakeFadeSpeeds", "BrakePressure", "BrakeRampSpeed",
    "EngRPMCoastInside", "EngRPMCoastOutside",
    "EngRPMPowerInside", "EngRPMPowerOutside",
})


def convert_sfx_to_aud(data: bytes | str, template: bytes | str | None = None
                       ) -> tuple[bytes, dict]:
    """Map an rFactor ``.sfx`` sound config onto a GTR2 ``.aud`` file.

    RF1 and GTR2 share 131 of 166 sound keys (same ``KEY=path\\file.wav``
    syntax). This keeps every shared ``VS_*`` sound key, drops RF1-only
    engine-model parameters (``_SFX_PARAM_KEYS`` plus any other non-``VS_``
    RF1-only key), and, when a GTR2 template ``.aud`` is given, appends the
    template's keys that are still missing.

    Returns ``(output_bytes, report)`` where report has ``kept``, ``dropped``,
    ``filled_from_template`` and ``missing_template_keys`` counts/lists.
    """
    text = data.decode("latin-1") if isinstance(data, (bytes, bytearray)) else data
    template_text = (template.decode("latin-1")
                     if isinstance(template, (bytes, bytearray)) else template)
    template_keys = set()
    if template_text:
        for line in template_text.splitlines():
            line = line.strip()
            if "=" in line and not line.startswith("//"):
                template_keys.add(line.split("=", 1)[0].strip())

    kept, dropped = [], []
    seen = set()
    for line in text.splitlines():
        stripped = line.strip()
        if "=" not in stripped or stripped.startswith("//"):
            continue
        key = stripped.split("=", 1)[0].strip()
        if key in _SFX_PARAM_KEYS or (key not in template_keys and not key.startswith("VS_")):
            dropped.append(key)
            continue
        kept.append(stripped)
        seen.add(key)

    filled = []
    if template_text:
        for line in template_text.splitlines():
            stripped = line.strip()
            if "=" not in stripped or stripped.startswith("//"):
                continue
            key = stripped.split("=", 1)[0].strip()
            if key not in seen:
                kept.append(stripped)
                seen.add(key)
                filled.append(key)

    output = ("\n".join(kept) + "\n").encode("latin-1") if kept else b""
    report = {"kept": len(kept) - len(filled), "dropped": len(dropped),
              "dropped_keys": dropped, "filled_from_template": len(filled),
              "missing_template_keys": sorted(template_keys - seen)}
    return output, report


def scn_to_trk(data: str, track_name: str = "") -> str:
    """Rewrite an rFactor .scn as a SimBin .trk (text level)."""
    out = []
    searchpath_written = False
    for line in data.splitlines(keepends=True):
        body = line.rstrip("\r\n")
        m = KEYVALUE.match(body)
        newline = line[len(body):]
        if not m:
            out.append(line)
            continue
        indent, key, value, trailing = m.groups()
        key_l = key.lower()
        if key_l == "searchpath":
            if searchpath_written:
                continue  # SimBin uses a fixed pair of search paths
            searchpath_written = True
            parts = value.replace("/", "\\").strip("\\").split("\\")
            if track_name:
                out.append(f"{indent}SearchPath=GameData\\Locations\\Shared{newline}")
                out.append(f"{indent}SearchPath=GameData\\Locations\\{track_name}{newline}")
            else:
                out.append(f"{indent}SearchPath=GameData\\Locations\\{parts[-1] if parts else value}{newline}")
            continue
        if key_l == "masfile":
            name = value.replace("/", "\\").strip('"')
            base = Path(name).stem
            ext = ".gtr"  # GTR2 ships 16/16 map archives with this extension
            out.append(f"{indent}MASFile={base}{ext}{newline}")
            continue
        if key_l == "includefile":
            # Source scene fragments (e.g. NSR GAMEDATA\TRACKS\*.SCI) do not
            # exist under GTR2's GameData\Locations layout and abort TRK load
            # with "Error opening scene file name ...".  Comment them out so
            # provenance stays visible in the emitted TRK.
            out.append(f"//{line}")
            continue
        out.append(line)
    # All 34 local GTR2 TRKs reference Misc.gtr; insert it after the last
    # MASFile line when the source SCN has no equivalent.
    if not any(re.match(r"^\s*MASFile\s*=\s*Misc\.gtr\s*$", line, re.I)
               for line in out):
        insertion = None
        for index in range(len(out) - 1, -1, -1):
            if out[index].lstrip().lower().startswith("masfile="):
                insertion = index + 1
                break
        if insertion is None:
            insertion = len(out)  # e.g. all source MASFiles were dropped
        ending = ("\r\n" if out and out[-1].endswith("\r\n") else "\n")
        out.insert(insertion, f"MASFile=Misc.gtr{ending}")
    return "".join(out)


def trk_extensions_to_gtr2(data: str) -> str:
    """Rewrite GTL/BMW MASFile references to GTR2 `.gtr` (data-driven rule).

    ``.gtl`` is GT Legends' archive suffix; ``.bmw`` is BMW M3 Challenge's
    (GMOTORMAS10, already GTR2 layout). Both are converted to ``.gtr`` by the
    whole-game driver, so the TRK must name the converted archive.
    """
    out = []
    for line in data.splitlines(keepends=True):
        body = line.rstrip("\r\n")
        newline = line[len(body):]
        stripped = body.strip()
        code, separator, comment = stripped.partition("//")
        code = code.strip()
        lowered = code.lower()
        if (lowered.startswith("masfile=")
                and (lowered.endswith(".gtl") or lowered.endswith(".bmw"))):
            prefix = body[:len(body) - len(body.lstrip())]
            name = code.split("=", 1)[1].strip().strip('"')
            suffix = f" //{comment}" if separator else ""
            out.append(f'{prefix}MASFile={name[:-4]}.gtr{suffix}{newline}')
        else:
            out.append(line)
    return "".join(out)


def tdf_track_vars(data: str) -> dict[str, str]:
    """Extract ``[TRACKVARS]`` overrides from an rF1 per-track `.tdf`.

    The rF1 `.tdf` and GTR2 `specialfx.tec` share the same section/key grammar;
    GTR2 has no per-track `.tdf` files and instead reads these variable names
    from the track's `.gdb`. Only the rF1-specific `RoadMetalGrip`/
    `RoadDustGrip` keys have no GTR2 counterpart and are skipped.
    """
    text = data if isinstance(data, str) else data.decode("latin-1")
    match = re.search(r"(?ms)^\[TRACKVARS\]\s*\r?\n(.*?)(?=^\[|\Z)", text)
    if not match:
        return {}
    out = {}
    for line in match.group(1).splitlines():
        m = KEYVALUE.match(line.rstrip("\r\n"))
        if m:
            out[m.group(2).strip().lower()] = m.group(3).strip()
    return out


def add_tdf_vars_to_gdb(gdb: bytes, variables: dict[str, str]) -> tuple[bytes, int]:
    """Append missing TRACKVARS keys to a GTR2 GDB, preserving CRLF and comments."""
    text = gdb.decode("latin-1")
    existing = set(re.findall(r"(?mi)^\s*([A-Za-z_]\w*)\s*=", text))
    # Canonical GTR2 spelling from GameData/Locations/specialfx.tec.
    GTR2_VAR_NAMES = {
        "roaddrygrip": "RoadDryGrip", "roadwetgrip": "RoadWetGrip",
        "roadbumpamp": "RoadBumpAmp", "roadbumplen": "RoadBumpLen",
        "rumbledrygrip": "RumbleDryGrip", "rumblewetgrip": "RumbleWetGrip",
        "rumblebumpamp": "RumbleBumpAmp", "rumblebumplen": "RumbleBumpLen",
    }
    additions = [(GTR2_VAR_NAMES.get(key, key), value)
                 for key, value in variables.items()
                 if key not in existing and key not in ("roadmetalgrip", "roaddustgrip")]
    if not additions:
        return gdb, 0
    ending = "\r\n" if "\r\n" in text else "\n"
    return (text + ending + "".join(f"{k}={value}{ending}" for k, value in additions)
            ).encode("latin-1"), len(additions)


def convert_tree(source: str | Path, target: str | Path, check: bool = False,
                 templates: dict[str, Path] | None = None,
                 shared_archives: tuple[str | Path, ...] = ()) -> dict:
    """Convert an rFactor GameData tree: archives, AIW, SCN -> TRK, copy rest.

    ``templates`` optionally maps lowercase GTR2 basenames to template files;
    matching ``.gdb``/``.aiw`` outputs receive the GTR2-only session/AIW keys
    from those templates (values come from the template and are unverified for
    tracks without a real GTR2 counterpart). ``shared_archives`` are converted
    into the target root — rF1 keeps shared assets such as ``commonmaps.mas``
    in the parent ``Locations`` folder, outside a single track's directory,
    and the converted TRK still references them as ``.gtr``.
    """
    import mas_tool
    from rf1_to_gtr2 import convert_archive
    from gtl_to_gtr2 import adapt_aiw_from_template, adapt_gdb_from_template

    src, dst = Path(source), Path(target)
    templates = templates or {}
    fallbacks = {}
    for path in templates.values():
        fallbacks.setdefault(path.suffix.lower(), path)
    report = {"archives": 0, "aiw": 0, "scn": 0, "copy": 0, "adapted": 0}
    for shared in shared_archives:
        shared = Path(shared)
        if not shared.is_file():
            continue
        # GTR2's TRK refers to teammaps2.gtr (GTL/BMW ship teammaps.gtl/.bmw).
        stem = "teammaps2" if shared.stem.lower() == "teammaps" else shared.stem
        out = dst / (stem + ".gtr")
        if not check:
            out.parent.mkdir(parents=True, exist_ok=True)
            convert_archive(shared, out, relayout=True)
        report["archives"] += 1
    for path in src.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(src)
        ext = path.suffix.lower()
        if ext in (".mas", ".gtr", ".gtl", ".bmw"):
            out = rel.with_suffix(".gtr")
            if not check:
                (dst / out).parent.mkdir(parents=True, exist_ok=True)
                # Semantic bridge preserves all submeshes; the structural default
                # rebuilds only the first mesh record of multi-object GMTs.
                convert_archive(path, dst / out, relayout=True)
                report["shaders_remapped"] = (
                    report.get("shaders_remapped", 0)
                    + patch_archive_shaders(dst / out))
            report["archives"] += 1
        elif ext == ".aiw":
            if not check:
                out = dst / rel
                out.parent.mkdir(parents=True, exist_ok=True)
                data = aiw_for_simbin(decode_config_bytes(path.read_bytes())).encode("latin-1")
                template = templates.get(path.name.lower(), fallbacks.get(".aiw"))
                if template is not None:
                    data = adapt_aiw_from_template(data, template.read_bytes())[0]
                    report["adapted"] += 1
                out.write_bytes(data)
            report["aiw"] += 1
        elif ext == ".hat":
            # GTR2 regenerates HAT caches; source-game bodies are not portable.
            report["hat_skipped"] = report.get("hat_skipped", 0) + 1
            continue
        elif ext == ".ani":
            if not check:
                out = dst / rel
                out.parent.mkdir(parents=True, exist_ok=True)
                data = decode_config_bytes(path.read_bytes()).encode("latin-1")
                template = templates.get(path.name.lower(), fallbacks.get(".ani"))
                template_data = (template.read_bytes() if template is not None
                                 else _gtr2_ani_template())
                if template_data is not None:
                    import gtl_to_gtr2 as gtl
                    data, change = gtl.adapt_ani_from_template(data,
                                                               template_data)
                    report["ani_blocks_added"] = (
                        report.get("ani_blocks_added", 0)
                        + change["blocks_added"])
                out.write_bytes(data)
            report["ani"] = report.get("ani", 0) + 1
        elif ext == ".gdb":
            if not check:
                out = dst / rel
                out.parent.mkdir(parents=True, exist_ok=True)
                data = path.read_bytes()
                template = templates.get(path.name.lower(), fallbacks.get(".gdb"))
                if template is not None:
                    data = adapt_gdb_from_template(data, template.read_bytes())[0]
                    report["adapted"] += 1
                # rF1 keeps surface feedback in a per-track .tdf; GTR2 reads
                # the same TRACKVARS names from the track's .gdb instead.
                tdf = src / (path.stem + ".tdf")
                if not tdf.is_file():
                    tdf = next(src.glob("*.tdf"), None)
                if tdf is not None:
                    variables = tdf_track_vars(tdf.read_bytes())
                    data, added = add_tdf_vars_to_gdb(data, variables)
                    report["tdf_vars"] = report.get("tdf_vars", 0) + added
                template_data = _gtr2_gdb_template()
                if template_data is not None:
                    data, added = ensure_gtr2_session_keys(data, template_data)
                    report["session_keys_added"] = (
                        report.get("session_keys_added", 0) + added)
                out.write_bytes(data)
            report["copy"] += 1
        elif ext == ".scn":
            if not check:
                out = (dst / rel).with_suffix(".trk")
                out.parent.mkdir(parents=True, exist_ok=True)
                text, added = ensure_shared_masfiles(
                    scn_to_trk(decode_config_bytes(path.read_bytes()), src.name))
                report["shared_mas_added"] = (
                    report.get("shared_mas_added", 0) + added)
                out.write_bytes(text.encode("latin-1"))
            report["scn"] += 1
        elif ext == ".trk":
            # VolvoTheGame/GTL/BMW ship .trk directly (no .scn). Apply the
            # GTR2 MASFile conventions: .gtl/.bmw -> .gtr, teammaps2 rename
            # and Misc.gtr declaration, then the shared-MAS fallback.
            if not check:
                out = dst / rel
                out.parent.mkdir(parents=True, exist_ok=True)
                from gtl_to_gtr2 import convert_trk_bytes
                rewritten = trk_extensions_to_gtr2(
                    decode_config_bytes(path.read_bytes()))
                data, trk_changes = convert_trk_bytes(rewritten.encode("latin-1"))
                report["trk_converted"] = (
                    report.get("trk_converted", 0) + 1)
                report["teammaps2_renames"] = (
                    report.get("teammaps2_renames", 0)
                    + trk_changes.get("teammaps2", 0))
                text, added = ensure_shared_masfiles(
                    decode_config_bytes(data))
                report["shared_mas_added"] = (
                    report.get("shared_mas_added", 0) + added)
                out.write_bytes(text.encode("latin-1"))
            report["trk"] = report.get("trk", 0) + 1
        else:
            if not check:
                out = dst / rel
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(path.read_bytes())
            report["copy"] += 1
    return report


def main(argv=None) -> int:
    import argparse
    import os
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source")
    ap.add_argument("target", nargs="?")
    ap.add_argument("--check", action="store_true", help="count conversions without writing")
    ap.add_argument("--templates", metavar="DIR",
                    help="directory of GTR2 .gdb/.aiw templates for key addition")
    ap.add_argument("--shared", nargs="*", default=(),
                    help="extra rF1 archive(s) to convert into the target root, "
                         "e.g. GameData/Locations/commonmaps.mas")
    ap.add_argument("--hdv-to-hdc", metavar="GTR2_HDC",
                    help="transfer rF1 .hdv physics values into a GTR2 .hdc template")
    ap.add_argument("--phys-to-template", metavar="GTR2_CONFIG",
                    help="transfer .eng/.grb values (JCA-aware) into a GTR2 template")
    args = ap.parse_args(argv)
    if args.phys_to_template:
        source = Path(args.source)
        template = Path(args.phys_to_template)
        if not source.is_file() or not template.is_file():
            ap.error("--phys-to-template requires a source config and a GTR2 template")
        try:
            out = convert_phys_config(source.read_bytes(), template.read_bytes())
            if out is None:
                print("conversion failed: no shared keys or unparsable input")
                return 1
            target = Path(args.target) if args.target else Path("converted" + template.suffix)
            target.write_bytes(out)
        except OSError as exc:
            print(f"text_convert: {exc}", file=sys.stderr)
            return 2
        print(f"wrote {target} ({len(out)} bytes)")
        return 0
    if args.hdv_to_hdc:
        source = Path(args.source)
        template = Path(args.hdv_to_hdc)
        if not source.is_file() or not template.is_file():
            ap.error("--hdv-to-hdc requires an rF1 .hdv file and a GTR2 .hdc template")
        try:
            out = convert_hdv_to_hdc(source.read_bytes(), template.read_bytes())
            if out is None:
                print("conversion failed: no shared keys or unparsable input")
                return 1
            target = Path(args.target) if args.target else Path("converted.hdc")
            target.write_bytes(out)
        except OSError as exc:
            print(f"text_convert: {exc}", file=sys.stderr)
            return 2
        print(f"wrote {target} ({len(out)} bytes)")
        return 0
    try:
        templates = {}
        if args.templates:
            root = Path(args.templates)
            if not root.is_dir():
                ap.error("--templates requires a directory")
            templates = {p.name.lower(): p for p in root.rglob("*")
                         if p.is_file() and p.suffix.lower() in (".gdb", ".aiw")}
        report = convert_tree(args.source, args.target or os.path.join(os.environ.get("TMPDIR") or "/tmp", "unused"),
                              args.check, templates=templates,
                              shared_archives=tuple(args.shared))
    except OSError as exc:
        print(f"text_convert: {exc}", file=sys.stderr)
        return 2
    print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
