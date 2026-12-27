"""Basic media format identification and limited semantic read/write.

Supported semantic R/W: WAV (PCM via stdlib wave; lossless copy for unsupported formats like MP3-in-WAV).
Supported identification/header parsing: WAV, DDS, TGA, BMP, JPG, MP3, BIK.
Lossless byte copy is always possible for supported identified files.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import struct
import sys
import wave
from dataclasses import dataclass, asdict, field
from pathlib import Path


@dataclass
class MediaInfo:
    path: str
    size: int
    format: str
    details: dict


JCA_MAGIC = b"\x0f\xb1\xff\xff"


GMT_MAGIC_ISI = bytes.fromhex("c8cfd2d8ced8e6c3d6ded8bebba7bf90")
GMT_MAGIC_GTR1 = bytes.fromhex("c8cfd2d8ced8e6c3d6ded8bdbba6bf90")


def _looks_like_media(data: bytes) -> bool:
    if data[:4] in (b"DDS ", b"RIFF"):
        return True
    # BMP files start with "BM" (identify() already parses this signature).
    if len(data) >= 26 and data[:2] == b"BM":
        return True
    if len(data) >= 18:
        # True-colour/greyscale TGA (the long-standing fast path).
        if data[1] == 0 and data[2] in (2, 3, 10):
            return True
        # Colour-mapped TGA (image types 1/9): require a plausible header so
        # wrong JCA keys cannot produce a false positive.
        if data[1] == 1 and data[2] in (1, 9):
            width, height = struct.unpack_from("<HH", data, 12)
            if width and height and data[16] in (8, 15, 16, 24, 32):
                return True
    return (len(data) >= 24 and (data[8:24] == GMT_MAGIC_ISI or
                                 data[4:20] == GMT_MAGIC_GTR1))


def _looks_like_text_config(data: bytes) -> bool:
    """ISIMotor key=value / section text: >90% printable plus '=' or braces.

    Shared by ``decrypt_jca_text`` and ``detect_jca_key`` so the auto-detecting
    CLI accepts the same payloads as the decryption API.
    """
    sample = data[:4096]
    if not sample:
        return False
    config_syntax = b"=" in sample or (b"{" in sample and b"}" in sample)
    return (config_syntax and
            sum(32 <= c < 127 or c in (9, 10, 13) for c in sample)
            > 0.9 * len(sample))


def _looks_like_shader(data: bytes) -> bool:
    """HLSL/PS1.1 or gMotor2 shader-description source (no '=' keys)."""
    flat = b" ".join(data[:4096].split())
    return (b"ps.1.1" in flat or b"register (c" in flat or
            b"gMotor2 Shader" in flat or b"PS_OUTPUT ps2" in flat)


def detect_jca_key(data: bytes) -> str | None:
    """Try each known JCA key and return the name that yields a valid payload.

    Corpus-verified: Race07/GTL/Volvo default vs Volvo's custom key, and
    RaceRoomTheGame/RaceRoomTheGame2 JCA GMTs (v1, volvo key) whose decrypted
    ISI GMT magic sits at offset 8. Also recognises text configs and shaders,
    so the ``jca-decrypt --key auto`` CLI accepts everything the dedicated
    ``decrypt_jca_text`` / ``decrypt_jca_shader`` APIs do. Media is tried
    across all keys first so a text-like false positive cannot win over the
    correct media key. Returns ``None`` if no key produces a recognisable
    payload.
    """
    import jca_crypt
    keys = [None] + sorted(jca_crypt.CUSTOM_KEYS)
    candidates = []
    for name in keys:
        try:
            candidates.append((name, jca_crypt.decrypt_bytes(
                data, jca_crypt.CUSTOM_KEYS.get(name))))
        except Exception:
            continue
    for name, out in candidates:
        if _looks_like_media(out):
            return name or "default"
    for name, out in candidates:
        if _looks_like_text_config(out):
            return name or "default"
    for name, out in candidates:
        if _looks_like_shader(out):
            return name or "default"
    return None


def decrypt_jca_bytes(data: bytes, key_name: str | None = None) -> bytes:
    """Decrypt a JCA-wrapped payload (WAV, DDS, TGA) with the given JCA key."""
    import jca_crypt
    if data[:4] != JCA_MAGIC:
        raise ValueError("not a JCA-encrypted file")
    custom = jca_crypt.CUSTOM_KEYS.get(key_name) if key_name else None
    return jca_crypt.decrypt_bytes(data, custom)


def decrypt_jca_text(data: bytes) -> bytes:
    """Decrypt a JCA-wrapped text config (.aud/.car/.gdb/.scn/...) to plain text.

    Unlike media payloads, text has no recognisable magic, so each known key
    is tried and the >90%-printable candidate with config syntax is chosen:
    either a '=' (key/value) or both '{' and '}' (a section with no keys).
    Non-JCA input is returned unchanged; undecryptable input is preserved.
    Corpus-verified on 153 JCA-wrapped .aud files (Race07/Volvo) and on
    section-only configs such as Volvo's `DefTweak.gdb`.
    """
    if data[:4] != JCA_MAGIC:
        return data
    import jca_crypt
    for name in [None] + sorted(jca_crypt.CUSTOM_KEYS):
        try:
            out = jca_crypt.decrypt_bytes(data, jca_crypt.CUSTOM_KEYS.get(name))
        except Exception:
            continue
        if _looks_like_text_config(out):
            return out
    return data


def decrypt_jca_shader(data: bytes) -> bytes | None:
    """Decrypt a JCA-wrapped ISI shader source (.vsh/.psh/.gfx).

    Corpus-verified on 226 RaceRoom shader files (v1, volvo key): decrypted
    payloads are HLSL/PS1.1 or gMotor2 shader-description text, which contain
    no '=' and therefore are not accepted by ``decrypt_jca_text``.
    """
    if data[:4] != JCA_MAGIC:
        return None
    import jca_crypt
    for name in [None] + sorted(jca_crypt.CUSTOM_KEYS):
        try:
            out = jca_crypt.decrypt_bytes(data, jca_crypt.CUSTOM_KEYS.get(name))
        except Exception:
            continue
        if _looks_like_shader(out):
            return out
    return None


def decrypt_jca_wav(data: bytes, key_name: str | None = None) -> bytes:
    """Decrypt a JCA-wrapped WAV to plain RIFF/WAVE bytes.

    ``key_name`` selects a non-default JCA key (e.g. ``volvo``); ``None`` uses
    the game default. Raises on bad magic or wrong key.
    """
    import jca_crypt
    if data[:4] != JCA_MAGIC:
        raise ValueError("not a JCA-encrypted file")
    custom = jca_crypt.CUSTOM_KEYS.get(key_name) if key_name else None
    out = jca_crypt.decrypt_bytes(data, custom)
    if out[:4] != b"RIFF" or out[8:12] != b"WAVE":
        raise ValueError("JCA payload is not a WAVE file")
    return out


def identify(path: str | Path) -> MediaInfo:
    p = Path(path)
    b = p.read_bytes()
    size = len(b)
    head = b[:64]
    ext = p.suffix.lower()
    # JCA-encrypted files (SimBin audio and texture archives)
    if head.startswith(JCA_MAGIC):
        details = {"jca_encrypted": True}
        try:
            key = detect_jca_key(b)
            plain = decrypt_jca_bytes(b, key)
            details["jca_key"] = key
            details["decrypted_size"] = len(plain)
            if len(plain) >= 24 and plain[8:24] == GMT_MAGIC_ISI:
                details["gmt_magic_at"] = 8
                return MediaInfo(str(p), size, "gmt-jca", details)
            if len(plain) >= 20 and plain[4:20] == GMT_MAGIC_GTR1:
                details["gmt_magic_at"] = 4
                return MediaInfo(str(p), size, "gmt-gtr1-jca", details)
            if plain[:4] == b"DDS " and len(plain) >= 128:
                w, h = struct.unpack_from("<II", plain, 12)
                details.update({"width": w, "height": h,
                                "fourcc": plain[84:88].decode("latin1", "replace")})
                return MediaInfo(str(p), size, "dds-jca", details)
            if plain[:4] == b"RIFF" and plain[8:12] == b"WAVE":
                off = 12
                while off + 8 <= len(plain):
                    cid = plain[off:off+4]; csz = struct.unpack_from('<I', plain, off+4)[0]
                    if cid == b'fmt ' and csz >= 16:
                        af, ch, sr, br, ba, bits = struct.unpack_from('<HHIIHH', plain, off+8)
                        details.update({"audio_format": af, "channels": ch, "framerate": sr,
                                        "bits_per_sample": bits, "byte_rate": br, "block_align": ba})
                        break
                    off += 8 + csz + (csz & 1)
                return MediaInfo(str(p), size, "wav-jca", details)
            if len(plain) >= 18 and plain[1] == 0 and plain[2] in (2, 3, 10):
                w, h, bpp = struct.unpack_from("<HHB", plain, 12)
                details.update({"image_type": plain[2], "width": w, "height": h, "bpp": bpp})
                return MediaInfo(str(p), size, "tga-jca", details)
            # RaceRoom .vsh/.psh/.gfx are JCA-encrypted ISI shader sources;
            # identify them by decrypted source signatures.
            head = plain[:4096]
            if ext in (".vsh", ".psh", ".gfx"):
                flat0 = b" ".join(head.split())
                if (b"register (c" in flat0 or b"ps.1.1" in flat0 or
                        b"gMotor2 Shader" in flat0 or b"PS_OUTPUT ps2" in flat0):
                    details["shader_source"] = True
                    return MediaInfo(str(p), size, "shader-jca", details)
        except Exception as e:
            details["error"] = str(e)
        # JCA-wrapped text config / shader source: detect_jca_key only recognises
        # media magic, so try the text-aware decoder here.
        try:
            text = decrypt_jca_text(b)
            if ext in (".vsh", ".psh", ".gfx") and decrypt_jca_shader(b):
                details["shader_source"] = True
                return MediaInfo(str(p), size, "shader-jca", details)
            if text != b and b"=" in text[:4096]:
                lines = text[:4096].count(b"\n") + 1
                details.update({"jca_text": True, "lines": lines,
                                "extension": ext})
                return MediaInfo(str(p), size, "text-jca", details)
        except Exception as e:
            details["error"] = str(e)
        return MediaInfo(str(p), size, "jca", details)
    # WAV
    if head.startswith(b"RIFF") and b[8:12] == b"WAVE":
        fmt = "wav"
        details = {}
        try:
            with wave.open(str(p), "rb") as w:
                details = {
                    "channels": w.getnchannels(),
                    "sampwidth": w.getsampwidth(),
                    "framerate": w.getframerate(),
                    "nframes": w.getnframes(),
                    "comptype": w.getcomptype(),
                }
        except Exception as e:
            # Fallback: parse fmt chunk manually (e.g. WAVE_FORMAT_MP3=0x55)
            details = {"error": str(e)}
            try:
                off = 12
                while off + 8 <= len(b):
                    cid = b[off:off+4]; csz = struct.unpack_from('<I', b, off+4)[0]
                    if cid == b'fmt ' and csz >= 16:
                        audio_fmt, ch, sr, br, ba, bits = struct.unpack_from('<HHIIHH', b, off+8)
                        details.update({"audio_format": audio_fmt, "channels": ch, "framerate": sr, "bits_per_sample": bits, "byte_rate": br, "block_align": ba})
                        break
                    off += 8 + csz + (csz & 1)
            except Exception:
                pass
        return MediaInfo(str(p), size, fmt, details)
    # DDS
    if head.startswith(b"DDS "):
        details = {}
        if size >= 128:
            hdr_size, flags, height, width, pitch, depth, mipmaps = struct.unpack_from("<7I", b, 4)
            pf_size, pf_flags, fourcc, rgb_bits, rmask, gmask, bmask, amask = struct.unpack_from("<2I4s5I", b, 76)
            caps1, caps2 = struct.unpack_from("<2I", b, 108)
            details = {
                "header_size": hdr_size, "flags": flags, "height": height, "width": width,
                "pitch_or_linear_size": pitch, "depth": depth, "mipmaps": mipmaps,
                "pf_size": pf_size, "pf_flags": pf_flags,
                "pf_fourcc": fourcc.decode("latin1", "replace").strip("\x00"),
                "rgb_bit_count": rgb_bits, "r_mask": rmask, "g_mask": gmask, "b_mask": bmask, "a_mask": amask,
                "caps1": caps1, "caps2": caps2,
            }
        return MediaInfo(str(p), size, "dds", details)
    # BMP (may be TGA with .bmp extension in GTL/GTR2)
    if head.startswith(b"BM"):
        details = {}
        if size >= 54:
            fsize, _, _, off = struct.unpack_from("<IHHI", b, 2)
            dib = struct.unpack_from("<I", b, 14)[0]
            details = {"file_size_field": fsize, "pixel_offset": off, "dib_size": dib}
        return MediaInfo(str(p), size, "bmp", details)
    # JPG
    if head.startswith(b"\xff\xd8\xff"):
        details = {}
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF:
                i += 1; continue
            marker = b[i+1]
            if marker in (0xC0, 0xC1, 0xC2):
                ln = struct.unpack_from('>H', b, i+2)[0]
                bits, h, w = struct.unpack_from('>BHH', b, i+4)
                details = {'sof': marker, 'width': w, 'height': h, 'bits': bits}
                break
            if marker == 0xD9 or marker == 0xDA:
                break
            if i+4 <= len(b):
                ln = struct.unpack_from('>H', b, i+2)[0]
                i += 2 + max(ln,2)
            else:
                break
        return MediaInfo(str(p), size, "jpg", details)
    # MAS archive headers (content-based, regardless of file extension)
    if b.startswith(b"GMOTORMAS10"):
        return MediaInfo(str(p), size, "mas", {"variant": "type0"})
    if b.startswith(b"CUBEMAS4.10"):
        return MediaInfo(str(p), size, "mas", {"variant": "type3"})
    if b.startswith((b"CUBEMAS4.00", b"CUBEMAS4.01")):
        return MediaInfo(str(p), size, "mas", {"variant": "type6"})
    if b.startswith(b"CUBEMAS2.50"):
        return MediaInfo(str(p), size, "mas", {"variant": "type5"})
    if b.startswith(bytes.fromhex("c8cfd2d8ced8e6c9caddd8bebba6bf90")):
        return MediaInfo(str(p), size, "mas", {"variant": "type1"})
    if b.startswith(bytes.fromhex("cec3d5c7c0d9e6c9caddd8bebba6bf90")):
        return MediaInfo(str(p), size, "mas", {"variant": "type1x"})
    # GMT mesh variants: ISI magic at +8, GTR1 third magic at +4, Race 07 DLC
    if len(b) >= 24 and b[8:24] == bytes.fromhex(
            "c8cfd2d8ced8e6c3d6ded8bebba7bf90"):
        return MediaInfo(str(p), size, "gmt", {"version": "isi-magic@8"})
    if len(b) >= 20 and b[4:20] == bytes.fromhex(
            "c8cfd2d8ced8e6c3d6ded8bdbba6bf90"):
        return MediaInfo(str(p), size, "gmt-gtr1", {"version": "gtr1-magic@4"})
    if b.startswith(b"RaceGMT\0"):
        return MediaInfo(str(p), size, "racegmt", {"version": "RaceGMT\\0"})
    # GIF87a/GIF89a (little-endian width/height at +6)
    if b[:6] in (b"GIF87a", b"GIF89a") and len(b) >= 10:
        w, h = struct.unpack_from("<HH", b, 6)
        return MediaInfo(str(p), size, "gif", {"width": w, "height": h,
                                               "version": b[:6].decode("latin-1")})
    # PNG (IHDR: width, height, bit depth, colour type)
    if b.startswith(b"\x89PNG\r\n\x1a\n") and len(b) >= 33:
        w, h, depth, ctype = struct.unpack_from(">IIBB", b, 16)
        return MediaInfo(str(p), size, "png", {"width": w, "height": h,
                                               "bit_depth": depth,
                                               "color_type": ctype})
    # rF1 .rfm mod descriptor: "Mod Name" / "Track Filter" keys
    if ext == ".rfm" and b"Mod Name" in b[:4096]:
        return MediaInfo(str(p), size, "rfactor-rfm", {"extension": ext})
    # UTF-16LE text starts with ff fe, which also matches an MP3 frame sync.
    if b[:2] == b"\xff\xfe" and ext in (".dic", ".txt", ".ini"):
        return MediaInfo(str(p), size, "utf16-text", {"bom": "ff-fe"})
    # MP3
    if head.startswith(b"ID3") or (len(head) >= 2 and head[0] == 0xFF and (head[1] & 0xE0) == 0xE0):
        details = {"id3": head.startswith(b"ID3")}
        off = 0
        if head.startswith(b"ID3") and len(b) > 10:
            tag_size = ((b[6]&0x7f)<<21)|((b[7]&0x7f)<<14)|((b[8]&0x7f)<<7)|(b[9]&0x7f)
            off = 10 + tag_size
        # find frame sync
        for j in range(off, min(len(b)-4, off+4096)):
            if b[j] == 0xFF and (b[j+1] & 0xE0) == 0xE0:
                ver = (b[j+1] >> 3) & 3
                layer = (b[j+1] >> 1) & 3
                br_idx = (b[j+2] >> 4) & 0xF
                sr_idx = (b[j+2] >> 2) & 3
                details.update({'mpeg_version_bits': ver, 'layer_bits': layer, 'bitrate_index': br_idx, 'samplerate_index': sr_idx})
                break
        return MediaInfo(str(p), size, "mp3", details)
    # TGQ (Electronic Arts TQI video + SCHl/ADPCM audio, e.g. F1 2000 ANIM)
    if head.startswith(b"SCHl") or (ext == ".tgq" and head[:4] == b"SCHl"):
        return MediaInfo(str(p), size, "tgq", {"container": "EA SCHl", "codecs": "tqi + adpcm_ea"})
    # BIK
    if head.startswith(b"BIKi") or head.startswith(b"KB2i"):
        details = {}
        if size >= 24:
            sig, fsize, frames, max_frame, w, h = struct.unpack_from("<4sIIIII", b, 4)
            details = {"file_size_field": fsize, "frames": frames, "max_frame_size": max_frame, "width": w, "height": h}
        return MediaInfo(str(p), size, "bik", details)
    # TGA (no strong magic; use extension + heuristic)
    if ext == ".tga" and size >= 18:
        idlen, cmap, imgtype = struct.unpack_from("<BBB", b, 0)
        w, h = struct.unpack_from("<HH", b, 12)
        bpp = b[16]
        return MediaInfo(str(p), size, "tga", {"image_type": imgtype, "width": w, "height": h, "bpp": bpp})
    # GTL/GTR2 quirk: .bmp files with TGA header (idlen=0,cmap=0,imgtype=2, 32bpp) 
    if ext == ".bmp" and size >= 18:
        idlen, cmap, imgtype = struct.unpack_from("<BBB", b, 0)
        w, h = struct.unpack_from("<HH", b, 12)
        bpp = b[16]
        if idlen == 0 and cmap == 0 and imgtype in (2, 10) and bpp in (24, 32) and w > 0 and h > 0:
            return MediaInfo(str(p), size, "tga-in-bmp", {"image_type": imgtype, "width": w, "height": h, "bpp": bpp})
    # rFactor CUBEASF scene family (.scn/.clf/.set/.trk/.bak), parsed by
    # simbin_text_tool.parse_scn; JCA-wrapped variants are reported above.
    if b.startswith(b"CUBEASF"):
        return MediaInfo(str(p), size, "cubeasf", {"family": "rFactor scene",
                                                   "extension": ext})
    # SimBin/ISI text configs (plain variants; JCA ones reported as text-jca)
    _CFG_SIGNS = {
        ".rcd": (b"Abbreviation=", b"Nationality="),
        ".gdb": (b"RaceStart", b"RaceLaps"),
        ".car": (b"HDVehicle=", b"Graphics="),
        ".aiw": (b"wp_pos=", b"WP_PTRS="),
        ".cam": (b"Position=", b"Orientation="),
        ".hed": (b"Spring", b"SpringBody"),
        ".dmg": (b"RestrictionSphere", b"RadiusAdd"),
        ".grb": (b"ratio=", b"bevel="),
    }
    if ext in _CFG_SIGNS:
        head16 = b[:65536]
        if any(sig in head16 for sig in _CFG_SIGNS[ext]):
            return MediaInfo(str(p), size, "config-" + ext[1:], {"extension": ext})
    # rF1 terrain-definition files (.tdf) carry [TRACKVARS]/[FEEDBACK]/[LOOSE]
    if ext == ".tdf" and b"[TRACKVARS]" in b[:8192]:
        return MediaInfo(str(p), size, "rfactor-tdf", {"extension": ext})
    # rFactor text-config families (plain variants; JCA ones reported above)
    if ext == ".cas" and (b"MeshFile=" in b[:8192] or b"SearchPath=" in b[:8192]):
        return MediaInfo(str(p), size, "rfactor-cas", {"extension": ext})
    if ext == ".sp" and b"[BODY]" in b[:8192]:
        return MediaInfo(str(p), size, "rfactor-sp", {"extension": ext})
    if ext == ".inccar" and (b"Graphics=" in b[:8192] or b"Eyepoint=" in b[:8192]):
        return MediaInfo(str(p), size, "rfactor-inccar", {"extension": ext})
    # rFactor .veh vehicle descriptor (key=value with Graphics=/HDVehicle=)
    if ext == ".veh" and (b"Graphics=" in b[:8192] or b"HDVehicle=" in b[:8192]):
        return MediaInfo(str(p), size, "rfactor-veh", {"extension": ext})
    # Further ISIMotor text formats found by content-based corpus scans.
    prefix16 = b[:16384]
    if ext == ".tec" and (b"RoadDryGrip" in prefix16 or b"Materials=" in prefix16):
        return MediaInfo(str(p), size, "specialfx", {"extension": ext})
    if ext == ".dic" and prefix16.count(b'"') >= 6:
        return MediaInfo(str(p), size, "language-dic", {"extension": ext})
    if ext in (".sci", ".prt") and b"Instance=" in prefix16 \
            and (b"MeshFile=" in prefix16 or b"ObjFile=" in prefix16):
        return MediaInfo(str(p), size, "scene-fragment", {"extension": ext})
    if ext == ".tod" and b"SearchPath=" in prefix16:
        return MediaInfo(str(p), size, "time-of-day", {"extension": ext})
    # ISI physics/audio/animation text configs with distinctive key signatures.
    # These were previously "unknown" even though simbin_text_tool parses them.
    prefix = b[:16384]
    if ext == ".hdv" and (b"[GENERAL]" in prefix or b"high-detail vehicle" in prefix):
        return MediaInfo(str(p), size, "hdv", {"extension": ext})
    if ext == ".eng" and b"RPMTorque=" in prefix:
        return MediaInfo(str(p), size, "eng", {"extension": ext})
    if ext == ".aud" and (b"_ENGINE_" in prefix or b"ENGINE_" in prefix):
        return MediaInfo(str(p), size, "aud", {"extension": ext})
    if ext == ".ani" and (b"Motions=" in prefix or b".lma" in prefix.lower()):
        return MediaInfo(str(p), size, "ani", {"extension": ext})
    # rFactor scene scripts: .scr (Actor/Mesh blocks), .cin (CinematicEvent)
    if ext == ".scr" and b"Actor" in b[:8192]:
        return MediaInfo(str(p), size, "rfactor-scr", {"extension": ext})
    if ext == ".cin" and b"CinematicEvent" in b[:16384]:
        return MediaInfo(str(p), size, "rfactor-cin", {"extension": ext})
    # rFactor .gen vehicle-graphics descriptor (same key family as .scn)
    if ext == ".gen" and (b"MeshFile=" in b[:8192] or b"MASFile=" in b[:8192]):
        return MediaInfo(str(p), size, "rfactor-gen", {"extension": ext})
    # ISI animation containers: `FXM `/`LMA ` magics (fxm_tool.py decodes them).
    if head[:4] in (b"FXM ", b"LMA "):
        version, flags = struct.unpack_from("<HH", b, 4) if size >= 8 else (0, 0)
        return MediaInfo(str(p), size, "fxm" if head[:3] == b"FXM" else "lma",
                         {"version": version, "flags": flags})
    # Driving School scripts are plain text with a gMa1.000f marker, not an
    # encrypted gMb config; the marker was previously only recognised on .svm.
    if b.startswith(b"DrivingSchool"):
        return MediaInfo(str(p), size, "driving-school", {"plain_text": True})
    # .svm car setups: rF1 uses a gMa header, GTR2 plain [GENERAL]/[CONTROLS]
    # sections, and a few shipped files have an encrypted gMb payload.
    if b.startswith(b"//[[gMa1."):
        return MediaInfo(str(p), size,
                         "svm-rf1" if ext == ".svm" else "rf1-config",
                         {"plain_text": True,
                          "header": b[:14].decode("latin1", "replace")})
    if ext == ".svm":
        if b.startswith(b"//[[gMb1.000f") or b.startswith(b"//[[gMb1.002f"):
            payload = b[b.find(b"\n") + 1:]
            return MediaInfo(str(p), size, "svm-encrypted",
                             {"header": b[:14].decode("latin-1", "replace"),
                              "payload_magic": payload[:8].hex(" ")})
        prefix = b[:4096]
        if (b.lstrip().startswith((b"[GENERAL]", b"[CONTROLS]", b"[BODYAERO]",
                                   b"VehicleClassSetting"))
                or b"VehicleClassSetting=" in prefix
                or b"[GENERAL]" in prefix):
            return MediaInfo(str(p), size, "svm-gtr2", {"plain_text": True})
        if b[:2] == b"\x1f\x8b":
            return MediaInfo(str(p), size, "svm-gzip", {})
    # gzip-wrapped .hat track data (GTR2/GTL gMb header, Race07 ver008)
    if ext == ".hat" and b[:2] == b"\x1f\x8b":
        hat = hat_decompress(p)
        if hat is not None:
            payload, info = hat
            counts = hat_declared_counts(payload)
            grid = hat_grid_params(payload)
            if counts is not None:
                info["polygons"] = counts[0]
                info["bisection_nodes"] = counts[1]
                info["records"] = counts[2]
            if grid is not None:
                info["grid_origin_x"] = grid[0]
                info["grid_inv_cell_x"] = grid[1]
                info["grid_origin_z"] = grid[2]
                info["grid_inv_cell_z"] = grid[3]
            return MediaInfo(str(p), size, "hat-gzip", info)
    # Other gzip-wrapped SimBin containers (Driving School scripts, time trials,
    # replays). Their payloads begin with a `//[[gM` header or a binary stream.
    if ext in (".dsi", ".gtt", ".vcr") and b[:2] == b"\x1f\x8b":
        try:
            import gzip_simbin_tool as gz
            payload = gz.decompress(p)
            details = {"compressed_size": size, "decompressed_size": len(payload)}
            if payload.startswith(b"//[[gM"):
                details["variant"] = payload[:14].decode("latin1", "replace").strip()
            return MediaInfo(str(p), size, "simbin-gzip", details)
        except Exception as exc:
            return MediaInfo(str(p), size, "simbin-gzip", {"error": str(exc)[:80]})
    # NASCAR-era .hdr/.dat audio pair: the .hdr is an index and the companion
    # .dat is a plain MP3 stream. Content-based so it cannot collide with
    # unrelated .hdr files that lack an MP3 companion.
    if ext == ".hdr":
        pair = hdr_dat_mp3(p)
        if pair is not None:
            _payload, info = pair
            return MediaInfo(str(p), size, "hdr-dat",
                             {"companion": info["dat_path"],
                              "block_count": info["block_count"],
                              "dat_blocks": info["dat_blocks"],
                              "codec": "mp3"})
    return MediaInfo(str(p), size, "unknown", {"ext": ext})


@dataclass
class WavHeader:
    audio_format: int
    channels: int
    sample_rate: int
    byte_rate: int
    block_align: int
    bits_per_sample: int


def wav_header(data: bytes, key_name: str | None = None) -> WavHeader | None:
    """Parse RIFF/WAVE fmt data, decrypting JCA-wrapped audio if needed.

    Corpus-verified on sampled GTR2/GTL/Race07/Volvo WAVs. Volvo requires
    ``key_name="volvo"``; other corpora use the default JCA key.
    """
    if data[:4] == JCA_MAGIC:
        try:
            data = decrypt_jca_wav(data, key_name)
        except Exception:
            return None
    if data[:4] != b"RIFF" or len(data) < 36 or data[8:12] != b"WAVE":
        return None
    pos = 12
    while pos + 8 <= len(data):
        chunk_id = data[pos:pos + 4]
        size = struct.unpack_from("<I", data, pos + 4)[0]
        if chunk_id == b"fmt " and pos + 8 + 16 <= len(data):
            af, ch, sr, br, ba, bps = struct.unpack_from("<HHIIHH", data, pos + 8)
            return WavHeader(af, ch, sr, br, ba, bps)
        pos += 8 + size + (size & 1)
    return None


WAV_KNOWN_CHUNKS = {"fmt ", "data", "PAD ", "LIST", "fact", "bext",
                    "LGWV", "_PMX", "DISP", "cue "}


def wav_chunks(data: bytes, key_name: str | None = None) -> list[tuple[str, int]] | None:
    """Walk RIFF chunks of a (possibly JCA-wrapped) WAV file."""
    if data[:4] == JCA_MAGIC:
        try:
            data = decrypt_jca_wav(data, key_name)
        except Exception:
            return None
    if data[:4] != b"RIFF" or len(data) < 12 or data[8:12] != b"WAVE":
        return None
    chunks: list[tuple[str, int]] = []
    pos = 12
    while pos + 8 <= len(data):
        chunk_id = data[pos:pos + 4]
        if not all(32 <= c < 127 for c in chunk_id):
            return None
        size = struct.unpack_from("<I", data, pos + 4)[0]
        if pos + 8 + size > len(data):
            return None
        chunks.append((chunk_id.decode("latin-1"), size))
        pos += 8 + size + (size & 1)
    # Final odd-sized chunks sometimes omit the word-alignment pad byte.
    return chunks if pos in (len(data), len(data) + 1) else None


def validate_wav_chunks(chunks: list[tuple[str, int]]) -> list[str]:
    """Check corpus-verified WAV chunk structure.

    Verified on 100 sampled GTR2/GTL/Race07/Volvo WAVs: fmt is always first,
    data appears exactly once, and all chunks use a closed known-ID set.
    """
    problems: list[str] = []
    if not chunks:
        return ["no chunks"]
    if chunks[0][0] != "fmt ":
        problems.append("fmt is not the first chunk")
    if sum(1 for cid, _ in chunks if cid == "data") != 1:
        problems.append("data chunk count != 1")
    for cid, _size in chunks:
        if cid not in WAV_KNOWN_CHUNKS:
            problems.append(f"unknown chunk {cid!r}")
    return problems


def validate_wav_header(header: WavHeader) -> list[str]:
    """Check corpus-verified PCM WAV invariants; non-PCM is left opaque."""
    if header.audio_format != 1:
        return []  # e.g. WAVE_FORMAT_MPEGLAYER3 (0x55); not covered
    problems: list[str] = []
    if header.channels not in (1, 2):
        problems.append(f"channels {header.channels}")
    if header.bits_per_sample not in (8, 16):
        problems.append(f"bits per sample {header.bits_per_sample}")
    if header.sample_rate not in (8000, 11025, 22000, 22050, 44100, 48000):
        problems.append(f"sample rate {header.sample_rate}")
    if header.block_align != header.channels * header.bits_per_sample // 8:
        problems.append(f"block align {header.block_align}")
    if header.byte_rate != header.sample_rate * header.channels * header.bits_per_sample // 8:
        problems.append(f"byte rate {header.byte_rate}")
    return problems


def wav_decode(src: str | Path, dst: str | Path,
               ffmpeg_exe: str | None = None) -> bool:
    """Decode a compressed WAV (ADPCM, MP3-in-WAV) to PCM WAV via ffmpeg.

    Returns True on success, False when ffmpeg is unavailable or decoding
    fails.  The caller's source is never modified.
    """
    import shutil
    import subprocess
    exe = ffmpeg_exe or shutil.which("ffmpeg")
    if exe is None:
        return False
    cmd = [exe, "-y", "-loglevel", "error", "-i", str(src),
           "-c:a", "pcm_s16le", str(dst)]
    result = subprocess.run(cmd, capture_output=True)
    if result.returncode != 0 or not Path(dst).is_file():
        return False
    try:
        with wave.open(str(dst), "rb") as w:
            return w.getcomptype() == "NONE" and w.getnframes() > 0
    except Exception:
        return False


def jpg_decode(src: str | Path, dst: str | Path) -> tuple[int, int] | None:
    """Decode JPG to PNG via Pillow. Returns (width, height) or None."""
    try:
        from PIL import Image
        with Image.open(src) as im:
            im.load()
            size = im.size
            im.convert("RGB").save(dst, format="PNG")
            return size
    except Exception:
        return None


def jpg_encode(src: str | Path, dst: str | Path, quality: int = 90) -> bool:
    """Encode an image (PNG/JPG/etc.) to baseline JPG via Pillow."""
    try:
        from PIL import Image
        with Image.open(src) as im:
            im.convert("RGB").save(dst, format="JPEG", quality=quality)
        return Path(dst).read_bytes()[:2] == b"\xff\xd8"
    except Exception:
        return False


def mp3_decode(src: str | Path, dst: str | Path,
               ffmpeg_exe: str | None = None) -> bool:
    """Decode MP3 to PCM WAV via ffmpeg."""
    import shutil
    import subprocess
    exe = ffmpeg_exe or shutil.which("ffmpeg")
    if exe is None:
        return False
    r = subprocess.run([exe, "-y", "-loglevel", "error", "-i", str(src),
                        "-c:a", "pcm_s16le", str(dst)], capture_output=True)
    if r.returncode != 0 or not Path(dst).is_file():
        return False
    try:
        with wave.open(str(dst), "rb") as w:
            return w.getcomptype() == "NONE" and w.getnframes() > 0
    except Exception:
        return False


def hat_decompress(path: str | Path) -> tuple[bytes, dict] | None:
    """Decompress a gzip-wrapped ``.hat`` track-data file and classify its header.

    Corpus-verified on all 188 local `.hat` files (9 corpora): every one is a
    valid gzip stream. Two header variants occur — GTR2/GTL use the 45-byte
    ``//[[gMb1.000f ...]]`` prefix (10 files use `gMb1.002f`), while Race07
    starts directly with ``Ver 0.08 This file is automatically generated``.
    """
    p = Path(path)
    if p.suffix.lower() != ".hat" or not p.is_file():
        return None
    raw = p.read_bytes()
    if raw[:2] != b"\x1f\x8b":
        return None
    import gzip
    try:
        data = gzip.decompress(raw)
    except OSError:
        return None
    if data.startswith(b"//[[gMb1.002f"):
        variant = "gMb1.002f"
    elif data.startswith(b"//[[gMb1.000f"):
        variant = "gMb1.000f"
    elif data.startswith(b"Ver 0.08"):
        variant = "ver008"
    else:
        variant = "unknown"
    return data, {"variant": variant, "compressed_size": len(raw),
                  "decompressed_size": len(data)}


def hat_layout_signature(payload: bytes) -> bytes | None:
    """Return the 32-byte per-layout identifier from a decompressed `.hat`.

    This is the byte image of ``hat_grid_params()`` (four f64 grid parameters),
    not an opaque hash. Verified on all 34 GTR2 `.hat` files: after the ``generated\\x00`` marker,
    ``body[4:36]`` is constant for every variant of a physical layout and
    identical between GTL and GTR2 for the same layout. Returns ``None`` for
    header variants that do not carry the marker.
    """
    marker = payload.find(b"generated\x00")
    if marker < 0 or len(payload) < marker + 50:
        return None
    return payload[marker + 14:marker + 46]


def hat_grid_params(payload: bytes) -> tuple[float, float, float, float] | None:
    """Return the four f64 parameters of a `.hat` spatial hash grid.

    ``GTR2.exe``'s height-tree query (RVA 0x45de40) computes
    ``ix = int((x - origin_x) * inv_cell_x)``,
    ``iz = int((z - origin_z) * inv_cell_z)`` and
    ``bucket = ((ix << 5) + iz) & 0x3ff`` -- a 32x32 = 1024-bucket hash -- then
    evaluates a quadratic height surface from the bucket's cell. The 32-byte
    "signature" at body offset 4 is exactly the four doubles
    ``(origin_x, inv_cell_x, origin_z, inv_cell_z)`` used here. Generation
    differences exist: rF1/StockCarExtreme layouts use 64x64 grids (larger
    inverse cell sizes) and a correspondingly wider hash mask.

    Verified on all 178 local `.hat` files: inverse cell sizes are positive,
    and 97.9% of sampled table records map into the grid's integer range
    (the remainder are boundary samples just outside the nominal extent).
    """
    signature = hat_layout_signature(payload)
    if signature is None:
        return None
    values = struct.unpack("<4d", signature)
    if not (0 < values[1] < 1 and 0 < values[3] < 1):
        return None
    return values


def hat_grid_bucket(payload: bytes, x: float, z: float,
                    mask: int = 0x3ff) -> int | None:
    """Return the hash-bucket index for a track-space ``(x, z)`` point.

    ``mask`` defaults to ``0x3ff`` (the GTR2/GTL/Race07 32x32 grid); pass
    ``0xfff`` for rF1/StockCarExtreme 64x64 grids.
    """
    params = hat_grid_params(payload)
    if params is None:
        return None
    origin_x, inv_x, origin_z, inv_z = params
    ix = int((x - origin_x) * inv_x)
    iz = int((z - origin_z) * inv_z)
    return ((ix << 5) + iz) & mask


def hat_declared_counts(payload: bytes) -> tuple[int, int, int] | None:
    """Return the three u32 counts declared in a `.hat` body header.

    The producer (`htree.cpp` in `GTR2.exe`) writes three counts at body
    offsets 36, 40 and 44: the input polygon count, its bisection-tree node
    count (``hat_bisection_count()``), and the authoritative number of 16-byte
    records in the table at offset 48. All three are layout-specific.
    Returns ``None`` when the ``generated\\x00`` header marker is absent.
    """
    marker = payload.find(b"generated\x00")
    if marker < 0 or marker + 10 + 48 > len(payload):
        return None
    body = payload[marker + 10:]
    return struct.unpack_from("<3I", body, 36)


def parse_hat_node_stream(payload: bytes,
                          max_depth: int = 256) -> dict | None:
    """Parse the variable-length HAT node stream into its 34-byte leaf records.

    The producer/consumer grammar was recovered from GTL.exe ``0x451080`` and
    ``0x4503c0``. Each group starts with ``[u32, u32, i8 control]``:

    * control ``-1`` / ``-2`` — a leaf holding one / two 34-byte node records
      (written into 92-byte destination slots);
    * control ``0`` / ``1`` / ``2`` — one extra byte (split into two nibbles),
      then **two recursively encoded child groups**.

    The control is rejected outside ``[-2, 2]``, and each leaf's three u32
    index fields must be below the declared 16-byte record count. Verified on
    **129/129** local HAT files: the walk consumes the body *exactly* to EOF,
    and the leaf count equals the declared polygon count (34/34 GTR2 files).
    A seeded byte-shuffled control fails immediately.

    Returns a dict with ``counts``, ``nodes`` (list of 34-byte records),
    ``groups``, ``offset`` (first stream byte) and ``end``; ``None`` when the
    framing breaks.
    """
    counts = hat_declared_counts(payload)
    if counts is None:
        return None
    marker = payload.find(b"generated\x00")
    body = payload[marker + 10:]
    offset = 48 + 16 * counts[2]
    if offset + 10 > len(body):
        return None
    nodes: list[bytes] = []
    groups = 0

    def walk(pos: int, depth: int) -> tuple[int, tuple] | None:
        nonlocal groups
        if depth > max_depth or pos + 10 > len(body):
            return None
        first, second, control = struct.unpack_from("<IIb", body, pos)
        if not -2 <= control <= 2:
            return None
        pos += 9
        groups += 1
        if control < 0:
            count = 1 if control == -1 else 2
            if pos + 34 * count > len(body):
                return None
            leaves = []
            for j in range(count):
                node = body[pos + 34 * j:pos + 34 * (j + 1)]
                u24, u28 = struct.unpack_from("<II", node, 24)
                if max(u24 & 0x1FFFFF,
                       ((u28 & 0x3FF) << 11) | (u24 >> 21),
                       u28 >> 10) >= counts[2]:
                    return None
                nodes.append(node)
                leaves.append(node)
            return pos + 34 * count, ("leaf", first, second, control,
                                      tuple(leaves))
        extra = body[pos]
        pos += 1  # two nibble fields consumed by the 0/1/2 branch
        children = []
        for _ in range(2):
            child = walk(pos, depth + 1)
            if child is None:
                return None
            pos, node = child
            children.append(node)
        return pos, ("branch", first, second, control, extra,
                     tuple(children))

    parsed = walk(offset, 0)
    if parsed is None:
        return None
    end, tree = parsed
    if end != len(body) or len(nodes) != counts[0]:
        return None
    return {"counts": counts, "nodes": nodes, "groups": groups,
            "offset": offset, "end": end, "tree": tree}


def nearest_sample_triangles(samples: list[tuple[float, float, float]],
                             neighbors: int = 12) -> list[tuple[int, int, int]]:
    """Build one locally-faithful triangle per sample.

    For each sample, choose the pair of nearby samples with the smallest
    perimeter that forms a non-degenerate triangle in the (x,z) plane. This
    produces spatially local, non-repeated triples suitable for HAT leaves.
    Complexity is O(n * neighbors^2) after a linear nearest-neighbour scan.
    """
    n = len(samples)
    if n < 3:
        return []
    out = []
    for i in range(n):
        x0, _, z0 = samples[i]
        candidates = sorted(
            ((math.dist((x0, z0), (samples[j][0], samples[j][2])), j)
             for j in range(n) if j != i))[:min(neighbors, n - 1)]
        best = None
        for a in range(len(candidates)):
            for b in range(a + 1, len(candidates)):
                j, k = candidates[a][1], candidates[b][1]
                x1, z1 = samples[j][0], samples[j][2]
                x2, z2 = samples[k][0], samples[k][2]
                area = abs((x1 - x0) * (z2 - z0) - (x2 - x0) * (z1 - z0))
                if area < 1e-9:
                    continue
                perimeter = (math.dist((x0, z0), (x1, z1))
                             + math.dist((x1, z1), (x2, z2))
                             + math.dist((x2, z2), (x0, z0)))
                if best is None or perimeter < best[0]:
                    best = (perimeter, (i, j, k))
        out.append(best[1] if best else (i, (i + 1) % n, (i + 2) % n))
    return out


def generate_hat_skeleton(template: bytes,
                          samples: list[tuple[float, float, float]],
                          polygon_field: int = 0,
                          triangles: list[tuple[int, int, int]] | None = None
                          ) -> bytes | None:
    """Generate a structurally valid HAT from ``(x, height, z)`` samples.

    Uses a template only for the opaque header/signature/grid and the
    unassigned leaf fields (offsets 0/8/16). The 16-byte records, the leaf
    index triples, the cached edge-midpoint heights at leaf offsets 4/12/20
    and the entire recursive control stream are built from scratch: polygon
    indices are bisected until segments of 1-2 remain (exactly the
    ``hat_bisection_count()`` recursion). Callers should supply a real
    triangulation; the default one is spatially local but not a copy of any
    producer topology. Polygon and record counts are independent, matching
    real HATs where leaves outnumber samples.

    Returns an uncompressed HAT payload with ``validate_hat()``-clean framing,
    or ``None`` when the template is not a decodable HAT.
    """
    counts = hat_declared_counts(template)
    if counts is None or not samples:
        return None
    marker = template.find(b"generated\x00")
    prefix = template[:marker + 10]
    body = template[marker + 10:]
    n = len(samples)
    if n < 2 or 48 + 16 * n > len(body):
        return None
    parsed = parse_hat_node_stream(template)
    if parsed is None:
        return None
    leaf_prefix = parsed["nodes"][0][:24]
    leaf_tail = parsed["nodes"][0][32:]

    triples = triangles if triangles is not None else nearest_sample_triangles(samples)
    polygons = len(triples)
    if polygons < 3:
        return None
    # Header counts are independent: real HATs have ~1.8 leaves per record,
    # so polygon count need not equal the sample-table length.
    bisection = hat_bisection_count(polygons)
    header = bytearray(body[:48])
    struct.pack_into("<3I", header, 36, polygons, bisection, n)

    records = bytearray()
    for x, height, z in samples:
        records.extend(struct.pack("<fIff", x, polygon_field, height, z))

    def node(index: int) -> bytes:
        a, b, c = triples[index]
        u24 = (a & 0x1FFFFF) | ((b & 0x7FF) << 21)
        u28 = ((b >> 11) & 0x3FF) | ((c & 0x3FFFFF) << 10)
        # Corpus-verified association (3ANDERSTORP, 3Brno): the floats at leaf
        # offsets 4/12/20 approximate the three pairwise endpoint-height
        # averages (92-94% of leaves within 1e-3, ~2% within 1e-5). Generating
        # them keeps newly triangulated leaves consistent with producer caches.
        leaf = bytearray(leaf_prefix)
        heights = [samples[i][1] for i in (a, b, c)]
        for offset, (first, second) in zip((4, 12, 20), ((0, 1), (1, 2), (2, 0))):
            struct.pack_into("<f", leaf, offset,
                             (heights[first] + heights[second]) / 2.0)
        return bytes(leaf) + struct.pack("<II", u24, u28) + leaf_tail

    def build(indices: list[int]) -> bytes:
        if len(indices) == 1:
            return struct.pack("<IIb", 0, 0, -1) + node(indices[0])
        if len(indices) == 2:
            return (struct.pack("<IIb", 0, 0, -2) + node(indices[0])
                    + node(indices[1]))
        mid = len(indices) // 2
        return (struct.pack("<IIb", 0, 0, 0) + b"\x00"
                + build(indices[:mid]) + build(indices[mid:]))

    stream = build(list(range(polygons)))
    return prefix + bytes(header) + bytes(records) + stream


def hat_samples_from_aiw(data: str | Path, subdivisions: int = 4,
                         height_offset: float = 0.0,
                         height_scale: float = 1.0
                         ) -> list[tuple[float, float, float]]:
    """Turn AIW waypoints into ``(x, height, z)`` HAT samples.

    Waypoints are densified by linear interpolation along consecutive pairs so
    the resulting triangle scale is closer to a real HAT record table (raw
    waypoints are ~10 m apart; real HAT leaves have median edges of 1-2 m).
    Heights are transformed as ``y * height_scale + height_offset``. AIW
    ``wp_pos.y`` is not a direct terrain height: across 25 same-layout Race07
    AIWs a least-squares scale+offset fit reduces the median residual against
    the HAT record table from 0.70-11.99 m (constant offset only) to 0.01-1.46 m,
    so ``generate_hat_from_aiw`` fits both terms by default.

    ``data`` may be raw AIW text/content, a filesystem path (``str``/``Path``),
    or path-like object. A ``str`` is treated as a path only when it contains no
    line breaks and names an existing file; otherwise it is parsed as content.
    """
    import simbin_text_tool

    if isinstance(data, Path):
        text = data.read_bytes().decode("latin-1")
    elif isinstance(data, str):
        if "\n" not in data and "\r" not in data and Path(data).is_file():
            text = Path(data).read_bytes().decode("latin-1")
        else:
            text = data
    else:
        text = Path(data).read_bytes().decode("latin-1")
    aiw = simbin_text_tool.parse_aiw(text)
    points = [w.pos for w in aiw.waypoints
              if w.pos and all(math.isfinite(v) for v in w.pos)]
    dedup: list[tuple[float, float, float]] = []
    seen = set()
    for point in points:
        key = (round(point[0], 3), round(point[2], 3))
        if key not in seen:
            seen.add(key)
            dedup.append(point)
    if len(dedup) < 3:
        return []
    steps = max(1, int(subdivisions))

    def aligned(height: float) -> float:
        return height * height_scale + height_offset

    samples: list[tuple[float, float, float]] = []
    for i, point in enumerate(dedup[:-1]):
        nxt = dedup[i + 1]
        samples.append((point[0], aligned(point[1]), point[2]))
        for step in range(1, steps):
            t = step / steps
            samples.append((point[0] + (nxt[0] - point[0]) * t,
                            aligned(point[1] + (nxt[1] - point[1]) * t),
                            point[2] + (nxt[2] - point[2]) * t))
    last = dedup[-1]
    samples.append((last[0], aligned(last[1]), last[2]))
    return samples


def trk_mesh_target_flags(trk: str | Path | bytes | dict) -> dict[str, dict]:
    """Parse TRK ``MeshFile=`` HATTarget/CollTarget flags (N13 overlay).

    Returns lowercase basename -> ``{'hat_target': bool|None,
    'coll_target': bool|None, 'instances': int}``.  Multiple instances of the
    same mesh merge with any-True winning; flags absent from a line stay None.
    Accepts a TRK path, raw text/bytes, or an already-parsed mapping.
    """
    if isinstance(trk, dict):
        return trk
    if isinstance(trk, (str, Path)) and Path(trk).is_file():
        text = Path(trk).read_text(encoding="latin-1", errors="replace")
    elif isinstance(trk, bytes):
        text = trk.decode("latin-1", errors="replace")
    else:
        text = str(trk)
    out: dict[str, dict] = {}
    for raw_line in text.splitlines():
        line = raw_line.split("//", 1)[0]
        m = re.match(r"\s*MeshFile\s*=\s*(\S+)(.*)$", line, re.I)
        if not m:
            continue
        base = Path(m.group(1).replace("\\", "/")).name.lower()
        tail = m.group(2)

        def flag(word: str):
            fm = re.search(rf"{word}\s*=\s*(True|False)", tail, re.I)
            return (fm.group(1).lower() == "true") if fm else None

        item = out.setdefault(base, {
            "hat_target": None, "coll_target": None, "instances": 0})
        item["instances"] += 1
        for key, value in (("hat_target", flag("HATTarget")),
                           ("coll_target", flag("CollTarget"))):
            if value is None:
                continue
            if item[key] is None:
                item[key] = value
            elif value:
                item[key] = True
    return out


def terrain_triangles_from_gmt(data: bytes, name: str = "",
                               *, surface_prefixes: tuple[str, ...] | None = None,
                               min_normal_up: float = 0.0,
                               min_projected_area: float = 0.0) -> list:
    """Extract world-space triangles from terrain-material GMT meshes.

    Each triangle is a 3-tuple of ``(x, y, z)`` vertex positions. Material
    selection uses the surface prefixes from ``validate_materials`` unless
    *surface_prefixes* is supplied (an empty tuple disables filtering, useful
    for synthetic tests). ``min_normal_up`` optionally rejects steep/side
    triangles (normal |ny|/|n| >= threshold). ``min_projected_area`` rejects
    sliver/vertical triangles by their (x,z) projected area (m^2; 0 keeps the
    historical behavior).
    """
    import gmt_format
    if surface_prefixes is None:
        from validate_materials import SURFACE_PREFIXES
        prefixes = tuple(p.upper() for p in SURFACE_PREFIXES)
    else:
        prefixes = tuple(p.upper() for p in surface_prefixes)
    g = gmt_format.parse_gmt(name or "terrain.gmt", data=data)
    triangles = []
    for mesh in g.meshes:
        mi = mesh.record.material_index
        mat_name = (g.materials[mi].name.upper()
                    if 0 <= mi < len(g.materials) else "")
        if prefixes and not any(mat_name.startswith(p) for p in prefixes):
            continue
        verts = [(v.x, v.y, v.z) for v in mesh.base_vertices]
        if len(verts) < 3 or len(mesh.index_data) < 10:
            continue
        count = (len(mesh.index_data) - 4) // 2
        indices = struct.unpack_from(f"<{count}H", mesh.index_data, 4)
        for i in range(0, count - 2, 3):
            a, b, c = indices[i], indices[i + 1], indices[i + 2]
            if a >= len(verts) or b >= len(verts) or c >= len(verts):
                continue
            pa, pb, pc = verts[a], verts[b], verts[c]
            ux, uy, uz = pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2]
            vx, vy, vz = pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2]
            nx, ny, nz = (uy * vz - uz * vy, uz * vx - ux * vz,
                          ux * vy - uy * vx)
            length = math.sqrt(nx * nx + ny * ny + nz * nz)
            if length < 1e-9:
                continue
            if min_normal_up > 0.0 and abs(ny) / length < min_normal_up:
                continue
            if min_projected_area > 0.0:
                projected = abs(
                    (pb[0] - pa[0]) * (pc[2] - pa[2])
                    - (pc[0] - pa[0]) * (pb[2] - pa[2])) * 0.5
                if projected <= min_projected_area:
                    continue
            triangles.append((pa, pb, pc))
    return triangles


def terrain_triangles_from_archive(path: str | Path, *,
                                   surface_prefixes: tuple[str, ...] | None = None,
                                   min_normal_up: float = 0.0,
                                   min_projected_area: float = 0.0
                                   ) -> tuple[list, dict]:
    """Extract terrain triangles from every ``.gmt`` in a MAS/GTR archive."""
    import mas_tool
    _mtype, entries = mas_tool.read_archive(path)
    triangles: list = []
    stats = {"gmts": 0, "gmts_with_terrain": 0, "parse_errors": 0,
             "triangles": 0}
    for entry in entries:
        if not entry.name.lower().endswith(".gmt"):
            continue
        stats["gmts"] += 1
        try:
            found = terrain_triangles_from_gmt(
                entry.data, entry.name, surface_prefixes=surface_prefixes,
                min_normal_up=min_normal_up,
                min_projected_area=min_projected_area)
        except Exception:
            stats["parse_errors"] += 1
            continue
        if found:
            stats["gmts_with_terrain"] += 1
            triangles.extend(found)
    stats["triangles"] = len(triangles)
    return triangles, stats


def trk_archive_references(trk: str | Path | bytes) -> list[str]:
    """Return ordered unique TRK ``MASFile=`` archive basenames."""
    if isinstance(trk, (str, Path)) and Path(trk).is_file():
        text = Path(trk).read_text(encoding="latin-1", errors="replace")
    elif isinstance(trk, bytes):
        text = trk.decode("latin-1", errors="replace")
    else:
        text = str(trk)
    refs: list[str] = []
    seen: set[str] = set()
    for raw_line in text.splitlines():
        line = raw_line.split("//", 1)[0]
        m = re.match(r"\s*MASFile\s*=\s*(.+?)\s*$", line, re.I)
        if not m:
            continue
        name = Path(m.group(1).strip().strip('"').replace("\\", "/")).name
        if name and name.lower() not in seen:
            seen.add(name.lower())
            refs.append(name)
    return refs


def resolve_trk_local_archives(trk: str | Path | bytes,
                               search_dirs) -> dict:
    """Resolve TRK ``MASFile=`` references against ordered local dirs.

    Direct-child ``.gtr``/``.mas``/``.gtl`` files are matched case-insensitively;
    candidate matches are sorted deterministically, the first directory/match
    wins, and ambiguous/missing references are reported explicitly.
    """
    refs = trk_archive_references(trk)
    dirs = [Path(d) for d in search_dirs]
    resolved = []
    unresolved = []
    ambiguous = []
    for ref in refs:
        low = ref.lower()
        cands = []
        for directory in dirs:
            if not directory.is_dir():
                continue
            matches = sorted(
                (p for p in directory.iterdir()
                 if p.is_file() and p.suffix.lower() in (".gtr", ".mas", ".gtl")
                 and p.name.lower() == low),
                key=lambda p: str(p))
            for path in matches:
                if path not in cands:
                    cands.append(path)
        if not cands:
            unresolved.append(ref)
            continue
        resolved.append({"reference": ref, "path": str(cands[0])})
        if len(cands) > 1:
            ambiguous.append({
                "reference": ref,
                "candidates": [str(p) for p in cands],
                "selected": str(cands[0]),
            })
    return {
        "references": refs,
        "resolved": resolved,
        "unresolved": unresolved,
        "ambiguous": ambiguous,
    }


def terrain_layers_from_archives(sources, *,
                                 trk=None,
                                 surface_prefixes: tuple[str, ...] | None = None,
                                 min_normal_up: float = 0.5,
                                 min_projected_area: float = 1e-4,
                                 include_unreferenced: bool = False,
                                 include_background: bool = False
                                 ) -> tuple[list, list[int], dict]:
    """Extract layer-prioritized terrain triangles across ordered archives.

    Generalizes :func:`terrain_layers_from_archive` for layouts whose meshes
    are split across several TRK-referenced local archives (e.g. main + patch
    archive). Archive order is authoritative for duplicate ``.gmt`` basenames:
    the first archive wins and later duplicates are recorded in
    ``stats['duplicate_meshes']``. When *trk* is supplied, unreferenced GMTs
    and explicit false/false background GMTs are excluded by default
    (*include_unreferenced* / *include_background* opt in), priorities are
    2=HATTarget, 1=CollTarget, 0=unknown referenced, steep/sliver triangles
    are rejected by *min_normal_up* / *min_projected_area*, and missing TRK
    mesh basenames are reported in ``stats['missing_referenced_meshes']``
    (including shared skyboxes not present in local archives). Per-source
    counts are in ``stats['sources']``; ordering and output are deterministic.
    """
    import mas_tool
    paths = [Path(p) for p in sources]
    if not paths:
        raise ValueError("at least one archive source is required")
    flags_map = trk_mesh_target_flags(trk) if trk is not None else None
    triangles: list = []
    priorities: list[int] = []
    stats = {
        "gmts": 0, "gmts_with_terrain": 0, "parse_errors": 0,
        "triangles": 0, "trk_metadata": flags_map is not None,
        "skipped_unreferenced_gmts": 0, "skipped_background_gmts": 0,
        "priority_counts": {"0": 0, "1": 0, "2": 0},
        "min_normal_up": min_normal_up,
        "min_projected_area": min_projected_area,
        "trk_filter_fallback": False,
        "sources": [],
        "duplicate_meshes": [],
        "missing_referenced_meshes": [],
    }
    seen_gmt_sources: dict[str, str] = {}
    duplicate_ignored: dict[str, list[str]] = {}
    all_member_basenames: set[str] = set()
    for path in paths:
        src_stats = {
            "path": str(path), "entries": 0, "gmt_entries": 0,
            "selected_gmt_entries": 0, "terrain_gmts": 0, "triangles": 0,
            "skipped_duplicate_gmts": 0, "parse_errors": 0,
        }
        _mtype, entries = mas_tool.read_archive(path)
        src_stats["entries"] = len(entries)
        for entry in entries:
            all_member_basenames.add(
                Path(entry.name.replace("\\", "/")).name.lower())
        gmt_entries = sorted(
            (e for e in entries if e.name.lower().endswith(".gmt")),
            key=lambda e: (Path(e.name.replace("\\", "/")).name.lower(),
                           e.name))
        src_stats["gmt_entries"] = len(gmt_entries)
        for entry in gmt_entries:
            stats["gmts"] += 1
            base = Path(entry.name.replace("\\", "/")).name.lower()
            if base in seen_gmt_sources:
                src_stats["skipped_duplicate_gmts"] += 1
                duplicate_ignored.setdefault(base, []).append(str(path))
                continue
            seen_gmt_sources[base] = str(path)
            priority = 0
            if flags_map is not None:
                flags = flags_map.get(base)
                if flags is None:
                    if not include_unreferenced:
                        stats["skipped_unreferenced_gmts"] += 1
                        continue
                else:
                    hat = flags.get("hat_target")
                    coll = flags.get("coll_target")
                    if hat is True:
                        priority = 2
                    elif coll is True:
                        priority = 1
                    elif hat is False and coll is False:
                        if not include_background:
                            stats["skipped_background_gmts"] += 1
                            continue
                        priority = 0
                    else:
                        priority = 0
            src_stats["selected_gmt_entries"] += 1
            try:
                found = terrain_triangles_from_gmt(
                    entry.data, entry.name, surface_prefixes=surface_prefixes,
                    min_normal_up=min_normal_up,
                    min_projected_area=min_projected_area)
            except Exception:
                stats["parse_errors"] += 1
                src_stats["parse_errors"] += 1
                continue
            if found:
                stats["gmts_with_terrain"] += 1
                src_stats["terrain_gmts"] += 1
                src_stats["triangles"] += len(found)
                triangles.extend(found)
                priorities.extend([priority] * len(found))
        stats["sources"].append(src_stats)
    stats["triangles"] = len(triangles)
    for value in priorities:
        stats["priority_counts"][str(value)] += 1
    stats["duplicate_meshes"] = [
        {"basename": base, "selected_source": seen_gmt_sources[base],
         "ignored_sources": ignored}
        for base, ignored in sorted(duplicate_ignored.items())]
    if flags_map is not None:
        stats["missing_referenced_meshes"] = sorted(
            name for name in flags_map if name not in all_member_basenames)
    if not triangles and flags_map is not None and not include_unreferenced:
        fallback = terrain_layers_from_archives(
            paths, trk=None, surface_prefixes=surface_prefixes,
            min_normal_up=min_normal_up,
            min_projected_area=min_projected_area,
            include_unreferenced=True, include_background=True)
        fallback[2]["trk_filter_fallback"] = True
        return fallback
    return triangles, priorities, stats


def terrain_layers_from_archive(path: str | Path, *,
                                trk=None,
                                surface_prefixes: tuple[str, ...] | None = None,
                                min_normal_up: float = 0.5,
                                min_projected_area: float = 1e-4,
                                include_unreferenced: bool = False,
                                include_background: bool = False
                                ) -> tuple[list, list[int], dict]:
    """Single-archive wrapper preserving :func:`terrain_layers_from_archives`."""
    return terrain_layers_from_archives(
        [path], trk=trk, surface_prefixes=surface_prefixes,
        min_normal_up=min_normal_up,
        min_projected_area=min_projected_area,
        include_unreferenced=include_unreferenced,
        include_background=include_background)

class TerrainSampler:
    """Spatial grid for vertical height sampling over layered terrain triangles.

    ``priorities`` optionally maps each triangle to a layer priority (higher
    wins; e.g. 2=HATTarget, 1=CollTarget, 0=other). At a query point the
    highest available priority layer is used, then heights are grouped into
    deterministic tolerance clusters (gap > ``cluster_tolerance`` starts a new
    cluster); the largest cluster wins, with ties preferring the lower
    near-surface cluster. Only transparently documented, finite heights are
    returned. ``cluster_tolerance=0`` and default priorities preserve raw
    multi-hit behavior except for the corrected even-count median.
    """

    def __init__(self, triangles, cell_size: float = 25.0, priorities=None,
                 cluster_tolerance: float = 0.0,
                 min_normal_up: float = 0.0,
                 min_projected_area: float = 0.0):
        self.triangles = list(triangles)
        if priorities is None:
            self.priorities = [0] * len(self.triangles)
        else:
            self.priorities = [int(value) for value in priorities]
            if len(self.priorities) != len(self.triangles):
                raise ValueError("priorities length must match triangles")
        self.cell_size = max(1e-3, float(cell_size))
        self.cluster_tolerance = max(0.0, float(cluster_tolerance))
        self.min_normal_up = max(0.0, float(min_normal_up))
        self.min_projected_area = max(0.0, float(min_projected_area))
        self.grid: dict[tuple[int, int], list[int]] = {}
        cell = self.cell_size
        for ti, (a, b, c) in enumerate(self.triangles):
            minx = min(a[0], b[0], c[0])
            maxx = max(a[0], b[0], c[0])
            minz = min(a[2], b[2], c[2])
            maxz = max(a[2], b[2], c[2])
            if not all(math.isfinite(v) for v in
                       (minx, maxx, minz, maxz, a[1], b[1], c[1])):
                continue
            if self.min_normal_up > 0.0 or self.min_projected_area > 0.0:
                ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
                vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
                nx, ny, nz = (uy * vz - uz * vy, uz * vx - ux * vz,
                              ux * vy - uy * vx)
                length = math.sqrt(nx * nx + ny * ny + nz * nz)
                if length < 1e-12:
                    continue
                if (self.min_normal_up > 0.0
                        and abs(ny) / length < self.min_normal_up):
                    continue
                projected = abs((b[0] - a[0]) * (c[2] - a[2])
                                - (c[0] - a[0]) * (b[2] - a[2])) * 0.5
                if (self.min_projected_area > 0.0
                        and projected <= self.min_projected_area):
                    continue
            for gx in range(int(math.floor(minx / cell)),
                            int(math.floor(maxx / cell)) + 1):
                for gz in range(int(math.floor(minz / cell)),
                                int(math.floor(maxz / cell)) + 1):
                    self.grid.setdefault((gx, gz), []).append(ti)

    def hits(self, x: float, z: float) -> list[tuple[int, float]]:
        """Return deterministic ``(priority, height)`` vertical hits."""
        if not (math.isfinite(x) and math.isfinite(z)):
            return []
        cell = self.cell_size
        hits: list[tuple[int, float]] = []
        min_det = max(1e-12, 2.0 * self.min_projected_area)
        for ti in self.grid.get((int(math.floor(x / cell)),
                                 int(math.floor(z / cell))), ()):
            a, b, c = self.triangles[ti]
            x1, z1 = a[0], a[2]
            x2, z2 = b[0], b[2]
            x3, z3 = c[0], c[2]
            det = (z2 - z3) * (x1 - x3) + (x3 - x2) * (z1 - z3)
            if abs(det) < min_det:
                continue
            l1 = ((z2 - z3) * (x - x3) + (x3 - x2) * (z - z3)) / det
            l2 = ((z3 - z1) * (x - x3) + (x1 - x3) * (z - z3)) / det
            l3 = 1.0 - l1 - l2
            if l1 >= -1e-6 and l2 >= -1e-6 and l3 >= -1e-6:
                height = l1 * a[1] + l2 * b[1] + l3 * c[1]
                if math.isfinite(height):
                    hits.append((self.priorities[ti], height))
        hits.sort(key=lambda item: (item[0], item[1]))
        return hits

    def heights(self, x: float, z: float) -> list[float]:
        return [height for _priority, height in self.hits(x, z)]

    def sample(self, x: float, z: float, selection: str = "median"):
        hits = self.hits(x, z)
        if not hits:
            return None
        max_priority = max(priority for priority, _height in hits)
        heights = sorted(height for priority, height in hits
                         if priority == max_priority)
        if not heights:
            return None
        if self.cluster_tolerance > 0.0 and len(heights) > 1:
            clusters: list[list[float]] = []
            for height in heights:
                if (not clusters
                        or height - clusters[-1][-1] > self.cluster_tolerance):
                    clusters.append([height])
                else:
                    clusters[-1].append(height)
            heights = max(clusters, key=lambda c: (len(c), -c[0]))
        if selection == "median":
            n = len(heights)
            if n % 2:
                return heights[n // 2]
            return 0.5 * (heights[n // 2 - 1] + heights[n // 2])
        if selection == "min":
            return heights[0]
        if selection == "max":
            return heights[-1]
        raise ValueError(f"unknown selection {selection!r}")

def hat_mesh_samples(template: bytes, triangles, *,
                     selection: str = "median",
                     cell_size: float = 25.0,
                     max_samples: int | None = None,
                     priorities=None,
                     cluster_tolerance: float = 0.0,
                     min_normal_up: float = 0.0,
                     min_projected_area: float = 0.0) -> tuple[list, dict]:
    """Resample a template HAT's record grid from terrain mesh triangles.

    Returns ``(samples, stats)`` where samples are ``(x, height, z)`` for each
    template record covered by a mesh triangle and stats include hit/miss
    counts and the error envelope against the template record heights. When
    *max_samples* is set, records are decimated evenly (keeps triangulation
    bounded; stats reports the count considered).
    """
    counts = hat_declared_counts(template)
    marker = template.find(b"generated\x00")
    if counts is None or marker < 0:
        return [], {"error": "template is not a decodable HAT"}
    body = template[marker + 10:]
    total = counts[2]
    if 48 + 16 * total > len(body):
        return [], {"error": "template record table is truncated"}
    sampler = TerrainSampler(
        triangles, cell_size=cell_size, priorities=priorities,
        cluster_tolerance=cluster_tolerance,
        min_normal_up=min_normal_up,
        min_projected_area=min_projected_area)
    samples = []
    errors = []
    missing = 0
    step = 1
    if max_samples and max_samples > 0 and total > max_samples:
        step = int(math.ceil(total / float(max_samples)))
    considered = 0
    for i in range(0, total, step):
        considered += 1
        x = struct.unpack_from("<f", body, 48 + 16 * i)[0]
        template_h = struct.unpack_from("<f", body, 48 + 16 * i + 8)[0]
        z = struct.unpack_from("<f", body, 48 + 16 * i + 12)[0]
        height = sampler.sample(x, z, selection=selection)
        if height is None:
            missing += 1
            continue
        samples.append((x, height, z))
        errors.append(abs(height - template_h))
    errors.sort()
    def pct(q: float) -> float | None:
        if not errors:
            return None
        return round(errors[min(len(errors) - 1, int(len(errors) * q))], 4)
    return samples, {
        "records": total,
        "considered_records": considered,
        "record_step": step,
        "hits": len(samples),
        "missing": missing,
        "selection": selection,
        "priorities_used": priorities is not None,
        "cluster_tolerance": cluster_tolerance,
        "min_normal_up": min_normal_up,
        "min_projected_area": min_projected_area,
        "median_abs_error_vs_template": pct(0.5),
        "p90_abs_error_vs_template": pct(0.9),
        "max_abs_error_vs_template": (
            round(errors[-1], 4) if errors else None),
    }


def terrain_sampler_aiw_error(triangles, aiw, *, selection: str = "median",
                              cell_size: float = 25.0,
                              priorities=None,
                              cluster_tolerance: float = 0.0,
                              min_normal_up: float = 0.0,
                              min_projected_area: float = 0.0) -> dict:
    """Compare sampled mesh terrain heights with AIW waypoint elevations.

    The template HAT's height field is not a reliable independent ground truth
    for every track (e.g. stock Donington HAT records flatten the -28 m dip),
    while the source AIW waypoints and track mesh share the same coordinate
    system. ``aiw`` may be a path or AIW text. Returns independent error stats
    at the waypoint ``(x, z)`` positions; missing waypoints are counted but do
    not abort the report.
    """
    import statistics
    import simbin_text_tool

    text = (Path(aiw).read_text(encoding="latin-1", errors="replace")
            if isinstance(aiw, Path) else
            Path(aiw).read_bytes().decode("latin-1", errors="replace")
            if isinstance(aiw, str) and "\n" not in aiw and Path(aiw).is_file()
            else str(aiw))
    parsed = simbin_text_tool.parse_aiw(text)
    sampler = TerrainSampler(
        triangles, cell_size=cell_size, priorities=priorities,
        cluster_tolerance=cluster_tolerance,
        min_normal_up=min_normal_up,
        min_projected_area=min_projected_area)
    waypoints = hits = missing = 0
    errors: list[float] = []
    deltas: list[float] = []
    for wp in parsed.waypoints:
        if not wp.pos or not all(math.isfinite(v) for v in wp.pos):
            continue
        waypoints += 1
        x, y, z = wp.pos
        height = sampler.sample(x, z, selection=selection)
        if height is None:
            missing += 1
            continue
        hits += 1
        delta = height - y
        deltas.append(delta)
        errors.append(abs(delta))
    errors.sort()
    deltas.sort()

    def pct(values: list[float], q: float) -> float | None:
        if not values:
            return None
        return round(values[min(len(values) - 1, int(len(values) * q))], 4)

    return {
        "waypoints": waypoints,
        "hits": hits,
        "missing": missing,
        "selection": selection,
        "cell_size": cell_size,
        "priorities_used": priorities is not None,
        "cluster_tolerance": cluster_tolerance,
        "min_normal_up": min_normal_up,
        "min_projected_area": min_projected_area,
        "median_abs_error": pct(errors, 0.5),
        "p90_abs_error": pct(errors, 0.9),
        "max_abs_error": round(errors[-1], 4) if errors else None,
        "median_signed_delta": (
            round(statistics.median(deltas), 4) if deltas else None),
    }


def generate_hat_from_mesh_triangles(template: bytes, triangles, *,
                                     selection: str = "median",
                                     cell_size: float = 25.0,
                                     max_samples: int | None = 4000,
                                     max_triangles: int = 20000,
                                     priorities=None,
                                     cluster_tolerance: float = 0.0,
                                     min_normal_up: float = 0.0,
                                     min_projected_area: float = 0.0,
                                     rank: str = "coverage_preserve",
                                     coverage_points: list[tuple[float, float]] | None = None,
                                     ) -> tuple[bytes | None, dict]:
    """Opt-in HAT generation from terrain mesh triangles at template records.

    Experimental: the mesh-height envelope vs a stock same-layout HAT is
    reported in stats; callers should keep AIW generation default unless the
    measured coverage/error is acceptable for their layout.

    rank="coverage_preserve" preserves baseline-covered XZ coverage_points
    (typically AIW waypoint XZ) while preferring non-needle triangles (2026-12-19).
    """
    samples, stats = hat_mesh_samples(
        template, triangles, selection=selection, cell_size=cell_size,
        max_samples=max_samples, priorities=priorities,
        cluster_tolerance=cluster_tolerance,
        min_normal_up=min_normal_up,
        min_projected_area=min_projected_area)
    if len(samples) < 3:
        stats["generated"] = False
        return None, stats
    tris = hat_adjacent_triangles(
        samples, max_triangles=max_triangles, rank=rank,
        coverage_points=coverage_points)
    payload = generate_hat_skeleton(
        template, samples, triangles=tris)
    stats.update({"generated": payload is not None,
                  "polygons": len(tris),
                  "sample_count": len(samples),
                  "payload_bytes": len(payload) if payload else 0})
    return payload, stats


def _hat_triangle_shape(samples: list[tuple[float, float, float]],
                        triple: tuple[int, int, int]) -> tuple[float, float, bool]:
    """Return (max_edge_span, min_width, is_needle) for a sample triple.

    Needle thresholds mirror hat_safety.NEEDLE_SPAN_M/WIDTH_M (50 m / 10 m);
    kept local to avoid a media_tool<->hat_safety import cycle.
    """
    pts = [(samples[i][0], samples[i][2]) for i in triple]
    edges = [math.dist(pts[a], pts[(a + 1) % 3]) for a in range(3)]
    span = max(edges)
    area2 = abs((pts[1][0] - pts[0][0]) * (pts[2][1] - pts[0][1]) -
                (pts[2][0] - pts[0][0]) * (pts[1][1] - pts[0][1]))
    width = (area2 / span) if span > 0 else 0.0
    return span, width, (span >= 50.0 and width < 10.0)


def _hat_tri_covers_xz(samples: list[tuple[float, float, float]],
                       tri: tuple[int, int, int], px: float, pz: float,
                       eps: float = 1e-6) -> bool:
    """Barycentric XZ containment test (diagnostic; not a 3D surface test)."""
    ax, az = samples[tri[0]][0], samples[tri[0]][2]
    bx, bz = samples[tri[1]][0], samples[tri[1]][2]
    cx, cz = samples[tri[2]][0], samples[tri[2]][2]
    v0x, v0z = cx - ax, cz - az
    v1x, v1z = bx - ax, bz - az
    v2x, v2z = px - ax, pz - az
    dot00 = v0x * v0x + v0z * v0z
    dot01 = v0x * v1x + v0z * v1z
    dot02 = v0x * v2x + v0z * v2z
    dot11 = v1x * v1x + v1z * v1z
    dot12 = v1x * v2x + v1z * v2z
    denom = dot00 * dot11 - dot01 * dot01
    if abs(denom) <= 1e-18:
        return False
    inv = 1.0 / denom
    u = (dot11 * dot02 - dot01 * dot12) * inv
    v = (dot00 * dot12 - dot01 * dot02) * inv
    w = 1.0 - u - v
    return w >= -eps and v >= -eps and u >= -eps


def _hat_coverage_preserve_selection(
        found: list[tuple[int, int, int]],
        samples: list[tuple[float, float, float]],
        max_triangles: int,
        coverage_points: list[tuple[float, float]] | None = None,
) -> list[tuple[int, int, int]]:
    """Select triangles preserving baseline-covered XZ points (2026-12-19 opt-in).

    Starts from the quality-ranked selection, then restores any triangle needed
    to keep baseline (index-mode) covered coverage points covered, then drops
    excess preferring worst non-uniquely-needed needles first. Deterministic.
    """
    import collections

    cap = max(3, int(max_triangles))
    shapes = {t: _hat_triangle_shape(samples, t) for t in found}
    def qk(t):
        span, _w, needle = shapes[t]
        return (1 if needle else 0, span, t)

    # Baseline (index-mode) selection.
    buckets = collections.defaultdict(list)
    for triple in found:
        buckets[min(triple)].append(triple)
    per_anchor = max(1, cap // max(1, len(buckets)))
    base = []
    for anchor in sorted(buckets):
        base.extend(buckets[anchor][:per_anchor])
        if len(base) >= cap:
            break
    selected_base = set(base)
    for triple in found:
        if len(base) >= cap:
            break
        if triple not in selected_base:
            selected_base.add(triple)
            base.append(triple)
    base = base[:cap]
    base_set = set(base)

    # Quality-ranked selection.
    q_buckets = collections.defaultdict(list)
    for triple in found:
        q_buckets[min(triple)].append(triple)
    for anchor in q_buckets:
        q_buckets[anchor].sort(key=qk)
    qual = []
    for anchor in sorted(q_buckets):
        qual.extend(q_buckets[anchor][:per_anchor])
        if len(qual) >= cap:
            break
    selected_qual = set(qual)
    for triple in sorted(found, key=qk):
        if len(qual) >= cap:
            break
        if triple not in selected_qual:
            selected_qual.add(triple)
            qual.append(triple)
    selected = set(qual[:cap])

    if not coverage_points:
        return sorted(selected)

    # Build coarse XZ grid for candidate lookup.
    grid = {}
    cell = 50.0
    for t in found:
        xs = [samples[i][0] for i in t]
        zs = [samples[i][2] for i in t]
        for ix in range(int(math.floor(min(xs) / cell)), int(math.floor(max(xs) / cell)) + 1):
            for iz in range(int(math.floor(min(zs) / cell)), int(math.floor(max(zs) / cell)) + 1):
                grid.setdefault((ix, iz), []).append(t)

    # For each coverage point, find covering candidates (bounded by grid).
    wp_cover = []
    base_cov_indices = []
    for wi, (px, pz) in enumerate(coverage_points):
        ix, iz = int(math.floor(px / cell)), int(math.floor(pz / cell))
        covers = []
        seen = set()
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for t in grid.get((ix + dx, iz + dz), []):
                    if t in seen:
                        continue
                    seen.add(t)
                    if _hat_tri_covers_xz(samples, t, px, pz):
                        covers.append(t)
        covers_set = set(covers)
        wp_cover.append(covers_set)
        if covers_set & base_set:
            base_cov_indices.append(wi)

    # Restore coverage for baseline-covered points missing from quality selection.
    for wi in base_cov_indices:
        covers = wp_cover[wi]
        if covers & selected:
            continue
        options = sorted(covers, key=qk)
        if options:
            selected.add(options[0])

    def unique_needed(tsel):
        need = set()
        for wi in base_cov_indices:
            c = wp_cover[wi] & tsel
            if len(c) == 1:
                need.update(c)
        return need

    # Drop excess, preferring worst non-uniquely-needed needles first.
    while len(selected) > cap:
        uniq = unique_needed(selected)
        droppable = [t for t in selected if t not in uniq]
        if not droppable:
            droppable = list(selected)
        droppable.sort(key=qk, reverse=True)
        selected.remove(droppable[0])

    # Fill if under cap (should be rare).
    if len(selected) < cap:
        for t in sorted(found, key=qk):
            if len(selected) >= cap:
                break
            selected.add(t)
    return sorted(selected)


def hat_adjacent_triangles(samples: list[tuple[float, float, float]],
                           neighbors: int = 6, edge_ratio: float = 2.0,
                           max_triangles: int = 20000,
                           rank: str = "coverage_preserve",
                           coverage_points: list[tuple[float, float]] | None = None,
                           ) -> list[tuple[int, int, int]]:
    """Greedy local triangulation favouring shared edges between neighbours.

    For each sample, candidate triangles use two of its k nearest samples when
    the third edge is also short. Unlike picking one minimum-perimeter triangle
    per sample, this lets neighbouring samples choose overlapping triangles,
    so the leaf set has substantial edge adjacency (real HATs share 68-83% of
    their edges). Deterministic, with an even-spaced cap for large corpora.

    rank="coverage_preserve" (default) preserves baseline-covered XZ coverage while preferring non-needle/smaller-span triangles (promoted 2026-12-20 per user directive).
    rank="quality" ranks candidates by (needle, span, stable indices) within
    each anchor bucket and for refill slots (2026-12-18 opt-in experiment).
    rank="coverage_preserve" preserves baseline-covered XZ coverage_points
    while preferring non-needle/smaller-span triangles (2026-12-19 opt-in). When
    coverage_points is None, sample XZ positions are used as coverage points.
    """
    count = len(samples)
    if count < 3:
        return []
    k = max(2, min(neighbors, count - 1))
    nearest = []
    for i, (x, _, z) in enumerate(samples):
        nearest.append(sorted((math.dist((x, z), (samples[j][0], samples[j][2])), j)
                              for j in range(count) if j != i)[:k])
    found: set[tuple[int, int, int]] = set()
    for i, candidates in enumerate(nearest):
        limit = candidates[-1][0] * edge_ratio
        xi, zi = samples[i][0], samples[i][2]
        for a in range(len(candidates)):
            for b in range(a + 1, len(candidates)):
                j, m = candidates[a][1], candidates[b][1]
                xj, zj = samples[j][0], samples[j][2]
                xm, zm = samples[m][0], samples[m][2]
                if math.dist((xj, zj), (xm, zm)) > limit:
                    continue
                # Regular template grids produce collinear sample triples;
                # zero-area leaves are rejected by hat_safety and can break
                # GTR2's HTree/SpecialFX setup.
                area2 = abs((xj - xi) * (zm - zi) -
                            (xm - xi) * (zj - zi))
                if area2 <= 1e-6:
                    continue
                found.add(tuple(sorted((i, j, m))))
    cap = max(3, int(max_triangles))
    found_sorted = sorted(found)
    if len(found_sorted) <= cap:
        return [tuple(t) for t in found_sorted]
    # Even-spaced subsampling breaks the shared edges between neighbouring
    # triangles. Cap per anchor instead so local adjacency survives while the
    # selected triangles still span the whole sample sequence.
    if rank == "coverage_preserve":
        cov = coverage_points
        if cov is None:
            cov = [(x, z) for x, _y, z in samples]
        return _hat_coverage_preserve_selection(found_sorted, samples, cap, cov)

    import collections

    buckets = collections.defaultdict(list)
    for triple in found_sorted:
        buckets[min(triple)].append(triple)

    quality_key = None
    if rank == "quality":
        shape = {t: _hat_triangle_shape(samples, t) for t in found}
        def quality_key(triple):
            span, _width, needle = shape[triple]
            return (1 if needle else 0, span, triple)
        for anchor in buckets:
            buckets[anchor].sort(key=quality_key)

    per_anchor = max(1, cap // max(1, len(buckets)))
    triples = []
    for anchor in sorted(buckets):
        triples.extend(buckets[anchor][:per_anchor])
        if len(triples) >= cap:
            break
    selected = set(triples)
    refill = found_sorted if quality_key is None else sorted(found, key=quality_key)
    for triple in refill:
        if len(triples) >= cap:
            break
        if triple not in selected:
            selected.add(triple)
            triples.append(triple)
    return triples[:cap]


def generate_hat_from_aiw(template: bytes, aiw: str | Path,
                          subdivisions: int = 4, neighbors: int = 6,
                          edge_ratio: float = 2.0,
                          height_offset: float | None = None,
                          max_triangles: int = 20000,
                          rank: str = "coverage_preserve") -> bytes | None:
    """Generate a structurally valid HAT from a target track's AIW waypoints.

    Heights come from AIW terrain elevations. When ``height_offset`` is
    omitted, a least-squares scale+offset fit against the template HAT's
    record heights is applied, so a uniform shift of AIW elevations leaves the
    aligned output unchanged. AIW ``wp_pos.y`` is not a direct elevation:
    across 25 same-layout Race07 AIWs the fit reduced the median nearest-record
    residual from 0.70-11.99 m (constant offset only) to 0.01-1.46 m. Triangle
    positions use the adjacency-oriented local triangulation; cached leaf
    heights remain the pairwise endpoint averages verified on real leaves.
    """
    from statistics import median

    height_scale = 1.0
    if height_offset is None:
        counts = hat_declared_counts(template)
        if counts is None:
            return None
        body = template[template.find(b"generated\0") + 10:]
        records = [(struct.unpack_from("<f", body, 48 + 16 * i)[0],
                    struct.unpack_from("<f", body, 48 + 16 * i + 8)[0],
                    struct.unpack_from("<f", body, 48 + 16 * i + 12)[0])
                   for i in range(counts[2])]
        waypoints = hat_samples_from_aiw(aiw, subdivisions=1)
        step = max(1, len(waypoints) // 200)
        pairs = []
        for point in waypoints[::step]:
            _distance, height = min(
                (math.dist((point[0], point[2]), (r[0], r[2])), r[1])
                for r in records)
            pairs.append((point[1], height))
        if pairs:
            mean_aiw = sum(pair[0] for pair in pairs) / len(pairs)
            mean_hat = sum(pair[1] for pair in pairs) / len(pairs)
            variance = sum((pair[0] - mean_aiw) ** 2 for pair in pairs)
            covariance = sum((pair[0] - mean_aiw) * (pair[1] - mean_hat)
                             for pair in pairs)
            slope = covariance / variance if variance > 1e-9 else 0.0
            if (math.isfinite(slope) and 1e-6 < abs(slope) < 1e6):
                # ``deltas`` were (AIW elevation - reference HAT height). To
                # align the generated samples with the reference, translate by
                # the *negative* median delta. Adding it instead doubled any
                # uniform shift of the AIW elevations (verified: +10 m in the
                # source produced +20 m in output). The linear form retains
                # that invariance because a uniform shift moves only the
                # intercept.
                height_scale = slope
                height_offset = mean_hat - slope * mean_aiw
                deltas = None
            else:
                deltas = [pair[0] - pair[1] for pair in pairs]
        else:
            deltas = []
        if deltas is not None:
            height_offset = -median(deltas) if deltas else 0.0
    samples = hat_samples_from_aiw(aiw, subdivisions=subdivisions,
                                   height_offset=height_offset,
                                   height_scale=height_scale)
    triangles = hat_adjacent_triangles(samples, neighbors=neighbors,
                                       edge_ratio=edge_ratio,
                                       max_triangles=max_triangles,
                                       rank=rank)
    return generate_hat_skeleton(template, samples, triangles=triangles)


def hat_triangle_stats(payload: bytes) -> dict | None:
    """Comparable distribution/depth/adjacency metrics for a decodable HAT."""
    import collections
    import statistics

    parsed = parse_hat_node_stream(payload)
    if parsed is None:
        return None
    triples = hat_leaf_record_indices(parsed)
    body = payload[payload.find(b"generated\0") + 10:]
    positions = [(struct.unpack_from("<f", body, 48 + 16 * i)[0],
                  struct.unpack_from("<f", body, 48 + 16 * i + 12)[0])
                 for i in range(parsed["counts"][2])]
    edges: collections.Counter = collections.Counter()
    perimeters = []
    for a, b, c in triples:
        for edge in ((min(a, b), max(a, b)), (min(b, c), max(b, c)),
                     (min(c, a), max(c, a))):
            edges[edge] += 1
        points = [positions[i] for i in (a, b, c)]
        perimeters.append(sum(math.dist(points[i], points[(i + 1) % 3])
                              for i in range(3)))

    def depths(tree, depth=0):
        if tree[0] == "leaf":
            return [depth]
        result = [depth]
        for child in tree[5]:
            result.extend(depths(child, depth + 1))
        return result

    levels = depths(parsed["tree"])
    ordered = sorted(perimeters)

    def percentile(fraction):
        return round(ordered[min(len(ordered) - 1,
                                 int(len(ordered) * fraction))], 2)

    return {"leaves": len(triples), "records": len(positions),
            "edges": len(edges),
            "shared_edge_fraction": round(
                sum(1 for value in edges.values() if value > 1) / len(edges), 3)
            if edges else 0.0,
            "depth_median": statistics.median(levels), "depth_max": max(levels),
            "perimeter_p10": percentile(0.1), "perimeter_p50": percentile(0.5),
            "perimeter_p90": percentile(0.9)}


def hat_leaf_record_indices(result: dict) -> list[tuple[int, int, int]]:
    """Return the three 16-byte-record indices held by each 34-byte HAT leaf.

    Corpus-verified semantics: the triples address **spatially adjacent**
    height samples in true (x,z) space (record words 0 and 3; medians 8.9-12.7
    m perimeter on two GTR2 HATs vs 1364-2091 m for seeded random triples;
    97.7-98.5% of real triples span <100 m vs 0-0.1% random). The leaves
    therefore form a local triangulation of the height field.
    """
    out = []
    for node in result["nodes"]:
        u24, u28 = struct.unpack_from("<II", node, 24)
        out.append((u24 & 0x1FFFFF,
                    ((u28 & 0x3FF) << 11) | (u24 >> 21),
                    u28 >> 10))
    return out


def serialize_hat_node_stream(result: dict) -> bytes:
    """Re-emit the byte-exact node stream produced by `parse_hat_node_stream`.

    Returns only the stream bytes starting at the parsed ``offset``; the
    caller can splice them back into the body to reconstruct the original HAT.
    """
    out = bytearray()

    def emit(node: tuple) -> None:
        if node[0] == "leaf":
            _kind, first, second, control, leaves = node
            out.extend(struct.pack("<IIb", first, second, control))
            for leaf in leaves:
                out.extend(leaf)
        else:
            _kind, first, second, control, extra, children = node
            out.extend(struct.pack("<IIb", first, second, control))
            out.append(extra)
            for child in children:
                emit(child)

    emit(result["tree"])
    return bytes(out)


def hat_bisection_count(polygons: int) -> int:
    """Return ``T(n)``, the node count of GTR2.exe's HAT bisection tree.

    Function ``0x45b1d0`` in ``GTR2.exe``/``GTR2Dedicated.exe`` is a pure
    recursion: ``T(0)=0, T(1)=T(2)=1`` and, for ``n >= 3``,
    ``T(n) = 1 + T(n // 2) + T(n - n // 2)`` (recursive halving of a polygon
    until at most two remain). The HAT header stores this at body offset 40,
    with the polygon count at offset 36. Verified on all 178 local HAT files.
    """
    if polygons <= 0:
        return 0
    total = 0
    stack = [polygons]
    while stack:
        value = stack.pop()
        if value < 3:
            total += 1
            continue
        half = value // 2
        total += 1
        stack.append(half)
        stack.append(value - half)
    return total


def validate_hat(payload: bytes) -> list[str]:
    """Check a decompressed HAT payload's corpus-verified structural invariants.

    Does *not* decode the trailing typed-node tree; it only verifies the parts
    that are understood (version marker, bisection count, record table extent
    and spatial-grid parameters). Returns a list of problem strings, empty for
    a structurally coherent file. Verified clean on all 197 local HAT files.
    """
    problems = []
    marker = payload.find(b"generated\x00")
    if marker < 0:
        return ["missing 'generated\\0' marker"]
    body = payload[marker + 10:]
    if len(body) < 48:
        return [f"body too short: {len(body)} bytes"]
    counts = hat_declared_counts(payload)
    if counts is None:
        return ["missing declared counts"]
    polygons, bisection, records = counts
    if polygons <= 0 or bisection <= 0 or records <= 0:
        problems.append(f"non-positive counts: {counts}")
    if m_bisection := hat_bisection_count(polygons):
        if m_bisection != bisection:
            problems.append(f"bisection count {bisection} != T({polygons})={m_bisection}")
    if 48 + 16 * records > len(body):
        problems.append(f"record table {records}*16 exceeds body {len(body)}")
    else:
        # Every shipped HAT has at least one 34-byte node per bisection node:
        # tail / (bisection * 34) is 1.029..1.278 over 197 local files. A HAT
        # with only a header and sample table would pass the weaker checks but
        # be unusable, so require the node stream to be present.
        tail = len(body) - (48 + 16 * records)
        minimum = bisection * 34
        if tail < minimum:
            problems.append(f"tail {tail} < bisection {bisection} * 34 = {minimum}")
    grid = hat_grid_params(payload)
    if grid is None or not all(math.isfinite(value) for value in grid):
        problems.append("grid parameters missing or non-finite")
    elif grid[1] <= 0 or grid[3] <= 0:
        problems.append("grid inverse cell sizes must be positive")

    # Where the node stream is decodable, also check the verified leaf
    # semantics: index triples must address spatially adjacent records.
    # Some families (e.g. StockCarExtreme LOG HATs) use a different node
    # layout, so an undecodable stream is not itself treated as a problem.
    parsed = parse_hat_node_stream(payload)
    if parsed is not None:
        body = payload[marker + 10:]
        positions = [(struct.unpack_from("<f", body, 48 + 16 * i)[0],
                      struct.unpack_from("<f", body, 48 + 16 * i + 12)[0])
                     for i in range(parsed["counts"][2])]
        triples = hat_leaf_record_indices(parsed)
        if triples and positions:
            import random
            import statistics

            # Corpus-verified on 1,830,182 leaves: no repeated indices and
            # no degenerate (coincident) triangles.
            bad_triples = sum(1 for t in triples if len(set(t)) != 3)
            if bad_triples:
                problems.append(f"{bad_triples} leaf triples repeat an index")
            rng = random.Random(2026)
            sample = rng.sample(triples, min(200, len(triples)))

            def perimeter(indices):
                pts = [positions[i] for i in indices]
                return sum(math.dist(pts[i], pts[(i + 1) % 3])
                           for i in range(3))

            real = statistics.median(perimeter(t) for t in sample)
            control = statistics.median(
                perimeter(tuple(rng.randrange(len(positions)) for _ in range(3)))
                for _ in sample)
            if not math.isfinite(real) or real * 5 >= max(control, 1.0):
                problems.append(
                    f"leaf triples not spatially adjacent: median {real:.2f} "
                    f"vs random {control:.2f}")
    return problems


def hat_height_match(payload: bytes, reference: bytes,
                     precision: int = 2, seed: int = 2026) -> dict | None:
    """Compare two HAT record tables by spatial position, not record order.

    Same-layout HATs from different games carry the same ``(x,z)`` samples in
    different order. This builds a lookup from ``reference`` keyed by rounded
    position, matches ``payload``'s records, and reports the height agreement
    with a distribution-preserving shuffled control. Verified on GTR2 3Brno
    vs Race07 2007_Brno: 91.3% matched, mean |diff| 0.00026 vs 2.41 shuffled.
    Returns ``None`` when either payload lacks a record table.
    """
    import collections
    import random

    def table(data: bytes) -> list[tuple[float, int, float, float]]:
        counts = hat_declared_counts(data)
        if counts is None:
            return []
        marker = data.find(b"generated\x00")
        if marker < 0:
            return []
        body = data[marker + 10:]
        count = counts[2]
        if count <= 0 or 48 + 16 * count > len(body):
            return []
        return [struct.unpack_from("<fIff", body, 48 + 16 * k)
                for k in range(count)]

    source, target = table(payload), table(reference)
    if not source or not target:
        return None
    lookup = collections.defaultdict(list)
    for x, _unknown, height, z in target:
        lookup[(round(x, precision), round(z, precision))].append(height)
    pairs = []
    for x, _unknown, height, z in source:
        key = (round(x, precision), round(z, precision))
        if key in lookup:
            pairs.append((height, lookup[key][0]))
    if not pairs:
        return None
    measured = sum(abs(a - b) for a, b in pairs) / len(pairs)
    heights = [b for _a, b in pairs]
    random.seed(seed)
    random.shuffle(heights)
    shuffled = sum(abs(a - b) for (a, _b), b in zip(pairs, heights)) / len(pairs)
    return {"matched": len(pairs), "total": len(source),
            "match_rate": len(pairs) / len(source),
            "mean_abs_height_diff": measured,
            "shuffled_control": shuffled,
            "enrichment": shuffled / measured if measured else float("inf")}


def hat_nearest_height_error(payload: bytes, reference: bytes,
                             sample: int = 200) -> dict | None:
    """Measure height agreement against the nearest reference record in ``(x,z)``.

    Unlike :func:`hat_height_match`, this does not require identical sample
    positions, so it works for AIW-derived HATs whose records sit on the racing
    line rather than on the reference's sample grid. Up to ``sample`` records
    spread evenly across ``payload`` are compared with their nearest neighbour
    in ``reference`` by 2-D distance. Returns ``None`` when either record table
    is unusable.

    A small median is meaningful only when both HATs describe the same physical
    layout; a different layout produces large distances/heights and is not a
    converted HAT.
    """
    import statistics

    def table(data: bytes) -> list[tuple[float, float, float]]:
        counts = hat_declared_counts(data)
        marker = data.find(b"generated\x00")
        if counts is None or marker < 0:
            return []
        body = data[marker + 10:]
        count = counts[2]
        if count <= 0 or 48 + 16 * count > len(body):
            return []
        return [(struct.unpack_from("<f", body, 48 + 16 * k)[0],
                 struct.unpack_from("<f", body, 48 + 16 * k + 8)[0],
                 struct.unpack_from("<f", body, 48 + 16 * k + 12)[0])
                for k in range(count)]

    source, target = table(payload), table(reference)
    if not source or not target:
        return None
    step = max(1, len(source) // max(1, int(sample)))
    errors = []
    for x, height, z in source[::step]:
        errors.append(abs(height - min(target,
                                       key=lambda r: (x - r[0]) ** 2
                                       + (z - r[2]) ** 2)[1]))
    if not errors:
        return None
    ordered = sorted(errors)
    return {"sampled": len(errors),
            "mean_abs_height_diff": sum(errors) / len(errors),
            "median_abs_height_diff": statistics.median(errors),
            "p90_abs_height_diff": ordered[min(len(ordered) - 1,
                                               int(len(ordered) * 0.9))]}


def hat_transfer_heights(source: bytes, target: bytes,
                         precision: int = 2) -> tuple[bytes, dict] | None:
    """Write GTL height samples into a GTR2 HAT for the same physical layout.

    Same-layout HATs share ``(x,z)`` sample positions but store records in a
    different order, so a positional lookup transfers terrain heights while
    preserving the target's header, opaque identifiers and trailing node tree.
    Requires matching layout signatures. Verified GTL NANDERSTORP ->
    GTR2 3ANDERSTORP: 98.0% of positions matched, mean height difference
    0.0006. A mismatched layout matches ~0% and is rejected.

    Returns ``(new_payload, report)`` or ``None`` when either side is invalid.
    """
    import collections

    if hat_layout_signature(source) != hat_layout_signature(target):
        return None

    def records(data: bytes) -> tuple[bytes, int, int]:
        marker = data.find(b"generated\x00")
        counts = hat_declared_counts(data)
        if marker < 0 or counts is None:
            return b"", marker, 0
        body_at = marker + 10
        return data[body_at:], body_at, counts[2]

    source_body, _source_at, source_count = records(source)
    target_body, target_at, target_count = records(target)
    if source_count <= 0 or target_count <= 0:
        return None
    if 48 + 16 * source_count > len(source_body) or 48 + 16 * target_count > len(target_body):
        return None

    lookup = collections.defaultdict(list)
    for k in range(source_count):
        x, _unknown, height, z = struct.unpack_from("<fIff", source_body, 48 + 16 * k)
        lookup[(round(x, precision), round(z, precision))].append(height)

    output = bytearray(target)
    matched = 0
    differences = []
    for k in range(target_count):
        offset = target_at + 48 + 16 * k
        x, _unknown, height, z = struct.unpack_from("<fIff", output, offset)
        key = (round(x, precision), round(z, precision))
        if key in lookup and lookup[key]:
            replacement = lookup[key][0]
            differences.append(abs(height - replacement))
            struct.pack_into("<f", output, offset + 8, replacement)
            matched += 1
    report = {"matched": matched, "total": target_count,
              "match_rate": matched / target_count,
              "mean_abs_height_diff": (sum(differences) / len(differences)
                                       if differences else 0.0)}
    return bytes(output), report


def hat_record_count(payload: bytes) -> int:
    """Return the number of 16-byte `[f32, u32, f32, f32]` records.

    Uses the header's authoritative count at body offset 44. Previously this
    scanned records until an implausible one, which undercounted 6/34 GTR2
    files because valid records can carry ``B = 0.0`` and ``U = 0`` (e.g.
    Enna's record 7558). Falls back to the bounded scan only when the declared
    count does not fit the body or its boundary records are implausible.
    """
    marker = payload.find(b"generated\x00")
    if marker < 0:
        return 0
    body = payload[marker + 10:]
    declared = hat_declared_counts(payload)
    if declared is not None:
        count = declared[2]
        if 0 < count and 48 + 16 * count + 8 <= len(body):
            def plausible(offset: int) -> bool:
                first, _unknown, second, third = struct.unpack_from("<fIff", body, offset)
                return (-1e6 < first < 1e6 and first == first
                        and second == second and abs(second) < 100
                        and -1e6 < third < 1e6 and third == third)

            if plausible(48) and plausible(48 + 16 * (count - 1)):
                return count
    count = 0
    for offset in range(48, len(body) - 16, 16):
        first, _unknown, second, third = struct.unpack_from("<fIff", body, offset)
        if not (-1e6 < first < 1e6 and first == first
                and second == second and 0.01 < abs(second) < 20
                and -1e6 < third < 1e6 and third == third):
            break
        count += 1
    return count


def identify_hat_layout(path: str | Path, corpus: str | Path) -> dict:
    """Identify a `.hat` layout by matching its 32-byte signature in a corpus.

    ``corpus`` is scanned recursively (read-only). Matching is on the full
    32-byte signature, so different layouts sharing a track name are told
    apart. Only header identification is claimed — the body is not converted.
    """
    result = hat_decompress(path)
    if result is None:
        return {"path": str(path), "error": "not a gzip .hat file"}
    payload, info = result
    signature = hat_layout_signature(payload)
    if signature is None:
        return {"path": str(path), "variant": info["variant"],
                "error": "no layout signature"}
    matches = []
    for candidate in sorted(Path(corpus).rglob("*.hat")):
        other = hat_decompress(candidate)
        if other is None:
            continue
        if hat_layout_signature(other[0]) == signature:
            matches.append(str(candidate))
    return {"path": str(path), "variant": info["variant"],
            "body_size": len(payload) - payload.find(b"generated\x00") - 10,
            "signature": signature.hex(),
            "record_count": hat_record_count(payload),
            "declared_counts": hat_declared_counts(payload),
            "grid_params": hat_grid_params(payload), "matches": matches}


def hdr_dat_mp3(hdr_path: str | Path) -> tuple[bytes, dict] | None:
    """Return the raw MP3 payload of a NASCAR-era ``.hdr``/``.dat`` audio pair.

    Verified on 1,982 pairs in `../NT2003` and `../NascarSimRacing`: the small
    ``.hdr`` file is an index (its +8 u32 is a 256-byte-block count, exact for
    all 476 NT2003 pairs) and the companion ``.dat`` is a plain concatenated
    MP3 stream (``ff f3`` frame sync, LAME tag). The index is not needed to
    extract the audio, so this helper validates the pair and returns the MP3
    bytes plus header metadata; use ``mp3_decode`` on a temporary file (or the
    ``.dat`` itself) to obtain PCM WAV. Returns ``None`` when the companion is
    missing or is not MP3.
    """
    h = Path(hdr_path)
    dat = h.with_suffix(".dat")
    if h.suffix.lower() != ".hdr" or not dat.is_file() or not h.is_file():
        return None
    header = h.read_bytes()
    payload = dat.read_bytes()
    if len(header) < 12 or len(payload) < 4:
        return None
    if not (payload[0] == 0xFF and (payload[1] & 0xE0) == 0xE0):
        return None
    info = {
        "hdr_size": len(header),
        "dat_size": len(payload),
        "block_count": struct.unpack_from("<I", header, 8)[0],
        "dat_blocks": len(payload) // 256,
        "dat_path": str(dat),
    }
    return payload, info


def gmb_encrypted_config(data: bytes) -> dict | None:
    """Identify a SimBin ``gMb1.00xx`` encrypted-config payload.

    Corpus-verified on 19 files carrying the ``gMb1.002f`` header across
    `../TC2000`, `../SimuladorTopRace2009` and `../SuperleagueFormula2009`
    (18 encrypted configs plus one IRSR replay that only mentions the tag).
    The 12-byte bracket field is **not** an ISI signature and no decoder is
    known; this helper only exposes the structure for further research.
    """
    if not data.startswith(b"//[[gMb1."):
        return None
    nl = data.find(b"\n")
    if nl < 0 or nl > 512:
        return None
    head = data[:nl]
    first_end = head.find(b"]]")
    field_start = head.find(b"[[", first_end + 2) if first_end >= 0 else -1
    field_end = head.find(b"]]", field_start + 2) if field_start >= 0 else -1
    if field_start < 0 or field_end < 0:
        return None
    version = head[head.find(b"gMb1."):head.find(b"gMb1.") + 9].decode("latin-1")
    field = head[field_start + 2:field_end]
    payload = data[nl + 1:]
    sample = payload[:256]
    printable = (sum(32 <= c < 127 or c in (9, 10, 13) for c in sample)
                 / len(sample)) if sample else 0.0
    return {"version": version, "field": field, "payload": payload,
            "encrypted": printable < 0.6, "printable": round(printable, 3)}


def validate_hdr_dat_pair(hdr_path: str | Path) -> list[str]:
    """Check corpus-verified bounds of a NASCAR-era ``.hdr``/``.dat`` pair.

    Verified on all 1,982 pairs in `../NT2003` and `../NascarSimRacing`:
    the header is at least 16 bytes and 4-byte aligned, the block count at +8
    is nonzero and fits inside the companion .dat, and that .dat starts with
    an MP3 frame sync. Other header u32 fields do **not** encode data offsets
    (tested against MP3 sync at every field position).
    """
    pair = hdr_dat_mp3(hdr_path)
    if pair is None:
        return ["missing or non-MP3 .hdr/.dat pair"]
    _payload, info = pair
    problems: list[str] = []
    if info["hdr_size"] < 16:
        problems.append("header shorter than 16 bytes")
    if info["hdr_size"] % 4:
        problems.append("header length not 4-byte aligned")
    blocks = info["block_count"]
    if blocks <= 0 or blocks * 256 > info["dat_size"]:
        problems.append(f"block count {blocks} exceeds .dat payload")
    if info["dat_blocks"] < blocks:
        problems.append("block count exceeds computed .dat blocks")
    return problems


def mp3_encode(src: str | Path, dst: str | Path, bitrate: int = 192000,
               ffmpeg_exe: str | None = None) -> bool:
    """Encode PCM WAV (or any ffmpeg-decodable audio) to MP3 via ffmpeg."""
    import shutil
    import subprocess
    exe = ffmpeg_exe or shutil.which("ffmpeg")
    if exe is None:
        return False
    r = subprocess.run([exe, "-y", "-loglevel", "error", "-i", str(src),
                        "-c:a", "libmp3lame", "-b:a", str(bitrate), str(dst)],
                       capture_output=True)
    if r.returncode != 0 or not Path(dst).is_file():
        return False
    with open(dst, "rb") as f:
        return f.read(3) in (b"ID3", b"\xff\xfb", b"\xff\xf3", b"\xff\xf2")


def wav_encode_compressed(src: str | Path, dst: str | Path,
                          codec: str = "adpcm_ima_wav",
                          ffmpeg_exe: str | None = None) -> bool:
    """Encode a PCM WAV to a compressed WAV via ffmpeg.

    ``codec`` is an ffmpeg ADPCM/MP3 encoder name (default ``adpcm_ima_wav``;
    ``libmp3lame`` produces MP3-in-WAV). Returns True on success.
    """
    import shutil
    import subprocess
    exe = ffmpeg_exe or shutil.which("ffmpeg")
    if exe is None or codec not in ("adpcm_ima_wav", "libmp3lame"):
        return False
    cmd = [exe, "-y", "-loglevel", "error", "-i", str(src),
           "-c:a", codec, str(dst)]
    result = subprocess.run(cmd, capture_output=True)
    if result.returncode != 0 or not Path(dst).is_file():
        return False
    with open(dst, "rb") as f:
        head = f.read(12)
    return head[:4] == b"RIFF" and head[8:12] == b"WAVE"


def wav_roundtrip(src: str | Path, dst: str | Path) -> MediaInfo:
    # stdlib wave drops non-audio RIFF chunks (LIST, PAD, fact, ...) and
    # rewrites WAVEFORMATEX headers, silently losing metadata on 24/30 sampled
    # corpus files. No audio editing is performed here, so a byte copy is both
    # lossless and semantically exact for every WAV variant.
    Path(dst).write_bytes(Path(src).read_bytes())
    return identify(dst)


@dataclass
class TgaImage:
    id_len: int
    cmap_type: int
    image_type: int
    cmap_spec: bytes  # 5 bytes
    x_origin: int
    y_origin: int
    width: int
    height: int
    bpp: int
    descriptor: int
    image_id: bytes
    cmap_data: bytes
    pixels: bytes  # raw uncompressed pixel bytes in file order
    footer: bytes = b""  # optional 26-byte TGA v2.0 footer

    def header_bytes(self) -> bytes:
        return struct.pack('<BBB5sHHHHBB', self.id_len, self.cmap_type, self.image_type,
                           self.cmap_spec, self.x_origin, self.y_origin, self.width, self.height,
                           self.bpp, self.descriptor)


def read_tga(path: str | Path) -> TgaImage:
    p = Path(path)
    b = p.read_bytes()
    if len(b) < 18:
        raise ValueError('TGA too small')
    footer = b""
    if len(b) >= 26 + 18 and b[-18:-1] == b'TRUEVISION-XFILE.' and b[-1] == 0:
        footer = b[-26:]
    id_len, cmap_type, image_type = struct.unpack_from('<BBB', b, 0)
    cmap_spec = b[3:8]
    x_origin, y_origin, width, height = struct.unpack_from('<HHHH', b, 8)
    bpp = b[16]
    descriptor = b[17]
    pos = 18
    image_id = b[pos:pos+id_len]; pos += id_len
    cmap_len = 0
    if cmap_type != 0:
        cmap_entry_count = struct.unpack_from('<H', cmap_spec, 2)[0]
        cmap_entry_bits = cmap_spec[4]
        cmap_len = cmap_entry_count * ((cmap_entry_bits + 7) // 8)
    cmap_data = b[pos:pos+cmap_len]; pos += cmap_len
    bytespp = (bpp + 7) // 8
    pixel_count = width * height
    total = pixel_count * bytespp
    if image_type in (2, 3):  # uncompressed truecolor/grayscale
        pixels = b[pos:pos+total]
    elif image_type == 10:  # RLE truecolor
        pixels = _decode_tga_rle(b[pos:], pixel_count, bytespp)
    else:
        raise ValueError(f'Unsupported TGA image type {image_type}')
    if len(pixels) != total:
        raise ValueError(
            f'TGA pixel data is truncated: expected {total} bytes, got {len(pixels)}')
    return TgaImage(id_len, cmap_type, image_type, cmap_spec, x_origin, y_origin, width, height, bpp, descriptor, image_id, cmap_data, pixels, footer)


def _decode_tga_rle(data: bytes, pixel_count: int, bytespp: int) -> bytes:
    out = bytearray()
    i = 0
    while len(out) < pixel_count * bytespp and i < len(data):
        header = data[i]; i += 1
        count = (header & 0x7F) + 1
        if header & 0x80:
            px = data[i:i+bytespp]; i += bytespp
            out.extend(px * count)
        else:
            n = count * bytespp
            out.extend(data[i:i+n]); i += n
    return bytes(out[:pixel_count * bytespp])


def _encode_tga_rle(pixels: bytes, pixel_count: int, bytespp: int) -> bytes:
    """Encode pixels as TGA run-length packets (RLE + raw)."""
    out = bytearray()
    i = 0
    while i < pixel_count:
        run = 1
        px = pixels[i*bytespp:(i+1)*bytespp]
        while (run < 128 and i + run < pixel_count and
               pixels[(i+run)*bytespp:(i+run+1)*bytespp] == px):
            run += 1
        if run >= 2:
            out.append(0x80 | (run - 1))
            out.extend(px)
            i += run
            continue
        # raw packet: gather up to 128 pixels until the next repeat run
        raw_end = i + 1
        while raw_end < pixel_count and raw_end - i < 128:
            nxt = pixels[raw_end*bytespp:(raw_end+1)*bytespp]
            nrun = 1
            while (nrun < 2 and raw_end + nrun < pixel_count and
                   pixels[(raw_end+nrun)*bytespp:(raw_end+nrun+1)*bytespp] == nxt):
                nrun += 1
            if nrun >= 2:
                break
            raw_end += 1
        count = raw_end - i
        out.append(count - 1)
        out.extend(pixels[i*bytespp:raw_end*bytespp])
        i = raw_end
    return bytes(out)


def write_tga(img: TgaImage) -> bytes:
    out = bytearray(img.header_bytes())
    out.extend(img.image_id)
    out.extend(img.cmap_data)
    if img.image_type in (2, 3):
        out.extend(img.pixels)
    elif img.image_type == 10:
        out.extend(_encode_tga_rle(img.pixels, img.width * img.height, (img.bpp + 7) // 8))
    else:
        raise ValueError(f'Unsupported TGA image type {img.image_type}')
    out.extend(img.footer)
    return bytes(out)


def tga_roundtrip(src: str | Path, dst: str | Path) -> MediaInfo:
    img = read_tga(src)
    Path(dst).write_bytes(write_tga(img))
    return identify(dst)


@dataclass
class BmpImage:
    width: int
    height: int
    bpp: int
    compression: int
    pixels_bgra: bytes  # top-down, no row padding, bpp/8 bytes per pixel
    palette: bytes = b""  # raw palette entries (BGRA) for <=8 bpp
    indices: bytes = b""  # raw top-down index rows (unpadded) for <=8 bpp
    trailer: bytes = b""  # bytes after the pixel array in the source file
    source_header: bytes = b""  # original 54-byte header, reused for lossless round-trip
    row_padding: bytes = b""  # original per-row padding bytes, concatenated

    def to_bytes(self) -> bytes:
        if self.palette:
            bytespp = 1
            row_raw = self.width
            row_padded = (row_raw + 3) & ~3
            pad_len = row_padded - row_raw
            pixel_data = bytearray()
            for y in range(self.height - 1, -1, -1):
                off = y * row_raw
                pixel_data.extend(self.indices[off:off + row_raw])
                pixel_data.extend(self.row_padding[y*pad_len:(y+1)*pad_len]
                                  if self.row_padding else b"\x00" * pad_len)
            pixel_offset = 14 + 40 + len(self.palette)
            file_size = pixel_offset + len(pixel_data) + len(self.trailer)
            if self.source_header and len(self.source_header) >= 54:
                hdr = bytearray(self.source_header[:54])
                struct.pack_into('<I', hdr, 2, file_size)
                return bytes(hdr + self.palette + pixel_data + self.trailer)
            hdr = struct.pack('<2sIHHI', b'BM', file_size, 0, 0, pixel_offset)
            dib = struct.pack('<IiiHHIIiiII', 40, self.width, self.height, 1, self.bpp, 0,
                              len(pixel_data), 2835, 2835, 0, 0)
            return bytes(hdr + dib + self.palette + pixel_data + self.trailer)
        bytespp = self.bpp // 8
        row_raw = self.width * bytespp
        row_padded = (row_raw + 3) & ~3
        pad_len = row_padded - row_raw
        pixel_data = bytearray()
        # BMP stores bottom-up
        for y in range(self.height - 1, -1, -1):
            off = y * row_raw
            pixel_data.extend(self.pixels_bgra[off:off+row_raw])
            pixel_data.extend(self.row_padding[y*pad_len:(y+1)*pad_len]
                              if self.row_padding else b'\x00' * pad_len)
        pixel_offset = 14 + 40
        file_size = pixel_offset + len(pixel_data) + len(self.trailer)
        if self.source_header and len(self.source_header) >= 54:
            hdr = bytearray(self.source_header[:54])
            struct.pack_into('<I', hdr, 2, file_size)
            return bytes(hdr + pixel_data + self.trailer)
        hdr = struct.pack('<2sIHHI', b'BM', file_size, 0, 0, pixel_offset)
        dib = struct.pack('<IiiHHIIiiII', 40, self.width, self.height, 1, self.bpp, 0,
                          len(pixel_data), 2835, 2835, 0, 0)
        return bytes(hdr + dib + pixel_data + self.trailer)


def read_bmp(path: str | Path) -> BmpImage:
    p = Path(path)
    b = p.read_bytes()
    if not b.startswith(b'BM') or len(b) < 54:
        raise ValueError('Not a BMP')
    pixel_offset = struct.unpack_from('<I', b, 10)[0]
    dib = struct.unpack_from('<I', b, 14)[0]
    if dib < 40:
        raise ValueError(f'Unsupported BMP DIB size {dib}')
    w, h, planes, bpp, comp = struct.unpack_from('<iiHHI', b, 18)
    if comp != 0 or bpp not in (8, 24, 32):
        raise ValueError(f'Unsupported BMP compression/bpp {comp}/{bpp}')
    if bpp == 8:
        colors = struct.unpack_from('<I', b, 46)[0] or 256
        pal_off = 54
        pal_size = colors * 4
        palette = b[pal_off:pal_off + pal_size]
        bytespp = 1
        row_raw = w
        row_padded = (row_raw + 3) & ~3
        height8 = abs(h)
        top_down8 = h < 0
        indices = bytearray(w * height8)
        expanded = bytearray(w * height8 * 4)
        row_padding = bytearray()
        for row in range(height8):
            src_y = row if top_down8 else (height8 - 1 - row)
            src_off = pixel_offset + src_y * row_padded
            indices[row * w:(row + 1) * w] = b[src_off:src_off + w]
            row_padding.extend(b[src_off + w:src_off + row_padded])
            for x in range(w):
                idx = indices[row * w + x]
                expanded[(row * w + x) * 4:(row * w + x + 1) * 4] = palette[idx*4:idx*4+4]
        used = pixel_offset + height8 * row_padded
        return BmpImage(width=w, height=height8, bpp=8, compression=0,
                        pixels_bgra=bytes(expanded), palette=palette,
                        indices=bytes(indices), trailer=b[used:],
                        source_header=b[:54], row_padding=bytes(row_padding))
    height = abs(h)
    top_down = h < 0
    bytespp = bpp // 8
    row_raw = w * bytespp
    row_padded = (row_raw + 3) & ~3
    pixels = bytearray(w * height * bytespp)
    row_padding = bytearray()
    for row in range(height):
        src_y = row if top_down else (height - 1 - row)
        src_off = pixel_offset + src_y * row_padded
        dst_off = row * row_raw
        pixels[dst_off:dst_off+row_raw] = b[src_off:src_off+row_raw]
        row_padding.extend(b[src_off + row_raw:src_off + row_padded])
    # store top-down in memory
    # wait - I looped row from 0..height-1 as destination top-down, reading from src_y. ok.
    # but src_y for bottom-up: height-1-row gives bottom row first. I want dst row 0 = top row.
    # so for bottom-up (top_down False): src_y = height-1-row => dst_off=row*row_raw gives top-down. yes.
    used = pixel_offset + height * row_padded
    return BmpImage(width=w, height=height, bpp=bpp, compression=comp,
                    pixels_bgra=bytes(pixels), trailer=b[used:], source_header=b[:54],
                    row_padding=bytes(row_padding))


def bmp_roundtrip(src: str | Path, dst: str | Path) -> MediaInfo:
    img = read_bmp(src)
    Path(dst).write_bytes(img.to_bytes())
    return identify(dst)


# --- DDS DXT1 (BC1) / DXT5 (BC3) support ---

def _rgb565_to_rgba(c):
    r = ((c >> 11) & 0x1F) * 255 // 31
    g = ((c >> 5) & 0x3F) * 255 // 63
    b = (c & 0x1F) * 255 // 31
    return (r, g, b, 255)


def _decode_dxt1_block(block: bytes) -> list[tuple[int,int,int,int]]:
    c0, c1 = struct.unpack_from('<HH', block, 0)
    bits = struct.unpack_from('<I', block, 4)[0]
    p = [_rgb565_to_rgba(c0), _rgb565_to_rgba(c1)]
    if c0 > c1:
        p.append(tuple((2*p[0][i]+p[1][i])//3 for i in range(3)) + (255,))
        p.append(tuple((p[0][i]+2*p[1][i])//3 for i in range(3)) + (255,))
    else:
        p.append(tuple((p[0][i]+p[1][i])//2 for i in range(3)) + (255,))
        p.append((0,0,0,0))
    out = []
    for i in range(16):
        out.append(p[(bits >> (2*i)) & 3])
    return out


def decode_dxt1(data: bytes, width: int, height: int) -> bytes:
    out = bytearray(width * height * 4)
    blocks_x = (width + 3) // 4
    blocks_y = (height + 3) // 4
    off = 0
    for by in range(blocks_y):
        for bx in range(blocks_x):
            block = data[off:off+8]; off += 8
            if len(block) < 8:
                block = block.ljust(8, b'\x00')
            px = _decode_dxt1_block(block)
            for py in range(4):
                for px_i in range(4):
                    x = bx*4 + px_i
                    y = by*4 + py
                    if x < width and y < height:
                        di = (y*width + x) * 4
                        out[di:di+4] = bytes(px[py*4+px_i])
    return bytes(out)


def _rgba_to_rgb565(r,g,b,a=255):
    return ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)


def _color_dist2(a,b):
    return sum((a[i]-b[i])**2 for i in range(3))


def _encode_dxt1_block(pixels: list[tuple[int,int,int,int]]) -> bytes:
    # Simple encoder: pick min/max luminance as endpoints, no alpha punchthrough.
    opaque = [p[:3] for p in pixels]
    lum = [0.299*c[0]+0.587*c[1]+0.114*c[2] for c in opaque]
    i0 = max(range(16), key=lambda i: lum[i])
    i1 = min(range(16), key=lambda i: lum[i])
    c0 = _rgba_to_rgb565(*opaque[i0])
    c1 = _rgba_to_rgb565(*opaque[i1])
    if c0 == c1:
        c1 = c0 ^ 1
    if c0 <= c1:
        c0, c1 = c1, c0
        i0, i1 = i1, i0
    p = [_rgb565_to_rgba(c0), _rgb565_to_rgba(c1),
         tuple((2*p0+p1)//3 for p0,p1 in zip(_rgb565_to_rgba(c0)[:3], _rgb565_to_rgba(c1)[:3])) + (255,),
         tuple((p0+2*p1)//3 for p0,p1 in zip(_rgb565_to_rgba(c0)[:3], _rgb565_to_rgba(c1)[:3])) + (255,)]
    bits = 0
    for i, px in enumerate(opaque):
        # choose closest of 4 colors
        best = min(range(4), key=lambda j: _color_dist2(px, p[j][:3]))
        bits |= (best << (2*i))
    return struct.pack('<HHI', c0, c1, bits)


def encode_dxt1(rgba: bytes, width: int, height: int) -> bytes:
    blocks_x = (width + 3) // 4
    blocks_y = (height + 3) // 4
    out = bytearray()
    for by in range(blocks_y):
        for bx in range(blocks_x):
            px = []
            for py in range(4):
                for px_i in range(4):
                    x = min(bx*4 + px_i, width-1)
                    y = min(by*4 + py, height-1)
                    di = (y*width + x) * 4
                    px.append(tuple(rgba[di:di+4]))
            out.extend(_encode_dxt1_block(px))
    return bytes(out)


def _decode_dxt5_alpha(block: bytes) -> list[int]:
    a0, a1 = block[0], block[1]
    bits = int.from_bytes(block[2:8], 'little')
    table = [0]*8
    table[0], table[1] = a0, a1
    if a0 > a1:
        for i in range(2,8):
            table[i] = ((8-i)*a0 + (i-1)*a1) // 7
    else:
        for i in range(2,6):
            table[i] = ((6-i)*a0 + (i-1)*a1) // 5
        table[6], table[7] = 0, 255
    out = []
    for i in range(16):
        idx = (bits >> (3*i)) & 7
        out.append(table[idx])
    return out


def _encode_dxt5_alpha(alphas: list[int]) -> bytes:
    # Simple encoder: use a0=max, a1=min, 8-value mode when possible.
    a0 = max(alphas)
    a1 = min(alphas)
    if a0 == a1:
        a1 = max(0, a0-1) if a0 > 0 else 1
    table = [0]*8
    table[0], table[1] = a0, a1
    if a0 > a1:
        for i in range(2,8):
            table[i] = ((8-i)*a0 + (i-1)*a1) // 7
    else:
        for i in range(2,6):
            table[i] = ((6-i)*a0 + (i-1)*a1) // 5
        table[6], table[7] = 0, 255
    bits = 0
    for i,a in enumerate(alphas):
        best = min(range(8), key=lambda j: abs(a-table[j]))
        bits |= (best << (3*i))
    return bytes([a0,a1]) + bits.to_bytes(6,'little')


def _decode_dxt5_block(block: bytes) -> list[tuple[int,int,int,int]]:
    alphas = _decode_dxt5_alpha(block[:8])
    colors = _decode_dxt1_block(block[8:16])  # color part same layout as DXT1, but always 4-color mode
    # DXT5 color is always 4-color interpolation (no 1-bit alpha punchthrough)
    c0,c1 = struct.unpack_from('<HH', block, 8)
    bits = struct.unpack_from('<I', block, 12)[0]
    p = [_rgb565_to_rgba(c0)[:3], _rgb565_to_rgba(c1)[:3]]
    p.append(tuple((2*p[0][i]+p[1][i])//3 for i in range(3)))
    p.append(tuple((p[0][i]+2*p[1][i])//3 for i in range(3)))
    out=[]
    for i in range(16):
        idx = (bits >> (2*i)) & 3
        out.append(p[idx] + (alphas[i],))
    return out


def _encode_dxt5_block(pixels: list[tuple[int,int,int,int]]) -> bytes:
    alphas = [p[3] for p in pixels]
    alpha_block = _encode_dxt5_alpha(alphas)
    # encode color like DXT1 but always 4-color mode
    opaque = [p[:3] for p in pixels]
    lum = [0.299*c[0]+0.587*c[1]+0.114*c[2] for c in opaque]
    i0 = max(range(16), key=lambda i: lum[i])
    i1 = min(range(16), key=lambda i: lum[i])
    c0 = _rgba_to_rgb565(*opaque[i0])
    c1 = _rgba_to_rgb565(*opaque[i1])
    if c0 == c1:
        c1 = c0 ^ 1
    if c0 <= c1:
        c0, c1 = c1, c0
    p0 = _rgb565_to_rgba(c0)[:3]
    p1 = _rgb565_to_rgba(c1)[:3]
    p = [p0, p1,
         tuple((2*p0[i]+p1[i])//3 for i in range(3)),
         tuple((p0[i]+2*p1[i])//3 for i in range(3))]
    bits = 0
    for i, px in enumerate(opaque):
        best = min(range(4), key=lambda j: _color_dist2(px, p[j]))
        bits |= (best << (2*i))
    return alpha_block + struct.pack('<HHI', c0, c1, bits)


def decode_dxt5(data: bytes, width: int, height: int) -> bytes:
    out = bytearray(width * height * 4)
    blocks_x = (width + 3) // 4
    blocks_y = (height + 3) // 4
    off = 0
    for by in range(blocks_y):
        for bx in range(blocks_x):
            block = data[off:off+16]; off += 16
            if len(block) < 16:
                block = block.ljust(16, b'\x00')
            px = _decode_dxt5_block(block)
            for py in range(4):
                for px_i in range(4):
                    x = bx*4 + px_i
                    y = by*4 + py
                    if x < width and y < height:
                        di = (y*width + x) * 4
                        out[di:di+4] = bytes(px[py*4+px_i])
    return bytes(out)


def encode_dxt5(rgba: bytes, width: int, height: int) -> bytes:
    blocks_x = (width + 3) // 4
    blocks_y = (height + 3) // 4
    out = bytearray()
    for by in range(blocks_y):
        for bx in range(blocks_x):
            px = []
            for py in range(4):
                for px_i in range(4):
                    x = min(bx*4 + px_i, width-1)
                    y = min(by*4 + py, height-1)
                    di = (y*width + x) * 4
                    px.append(tuple(rgba[di:di+4]))
            out.extend(_encode_dxt5_block(px))
    return bytes(out)


def _decode_dxt3_block(block: bytes) -> list[tuple[int,int,int,int]]:
    alpha_bits = int.from_bytes(block[:8], 'little')
    c0,c1 = struct.unpack_from('<HH', block, 8)
    bits = struct.unpack_from('<I', block, 12)[0]
    p = [_rgb565_to_rgba(c0)[:3], _rgb565_to_rgba(c1)[:3]]
    p.append(tuple((2*p[0][i]+p[1][i])//3 for i in range(3)))
    p.append(tuple((p[0][i]+2*p[1][i])//3 for i in range(3)))
    out=[]
    for i in range(16):
        a4 = (alpha_bits >> (4*i)) & 0xF
        a = (a4 * 255) // 15
        idx = (bits >> (2*i)) & 3
        out.append(p[idx] + (a,))
    return out


def _encode_dxt3_block(pixels: list[tuple[int,int,int,int]]) -> bytes:
    alpha_bits = 0
    for i,p in enumerate(pixels):
        a4 = (p[3] * 15 + 127) // 255
        alpha_bits |= (a4 << (4*i))
    opaque = [p[:3] for p in pixels]
    lum = [0.299*c[0]+0.587*c[1]+0.114*c[2] for c in opaque]
    i0 = max(range(16), key=lambda i: lum[i])
    i1 = min(range(16), key=lambda i: lum[i])
    c0 = _rgba_to_rgb565(*opaque[i0])
    c1 = _rgba_to_rgb565(*opaque[i1])
    if c0 == c1:
        c1 = c0 ^ 1
    if c0 <= c1:
        c0, c1 = c1, c0
    p0 = _rgb565_to_rgba(c0)[:3]; p1 = _rgb565_to_rgba(c1)[:3]
    pal = [p0,p1,tuple((2*p0[i]+p1[i])//3 for i in range(3)),tuple((p0[i]+2*p1[i])//3 for i in range(3))]
    bits = 0
    for i, px in enumerate(opaque):
        best = min(range(4), key=lambda j: _color_dist2(px, pal[j]))
        bits |= (best << (2*i))
    return alpha_bits.to_bytes(8,'little') + struct.pack('<HHI', c0, c1, bits)


def decode_dxt3(data: bytes, width: int, height: int) -> bytes:
    out = bytearray(width * height * 4)
    blocks_x = (width + 3) // 4
    blocks_y = (height + 3) // 4
    off = 0
    for by in range(blocks_y):
        for bx in range(blocks_x):
            block = data[off:off+16]; off += 16
            if len(block) < 16: block = block.ljust(16, b'\x00')
            px = _decode_dxt3_block(block)
            for py in range(4):
                for px_i in range(4):
                    x = bx*4 + px_i; y = by*4 + py
                    if x < width and y < height:
                        di = (y*width + x) * 4
                        out[di:di+4] = bytes(px[py*4+px_i])
    return bytes(out)


def encode_dxt3(rgba: bytes, width: int, height: int) -> bytes:
    blocks_x = (width + 3) // 4
    blocks_y = (height + 3) // 4
    out = bytearray()
    for by in range(blocks_y):
        for bx in range(blocks_x):
            px = []
            for py in range(4):
                for px_i in range(4):
                    x = min(bx*4 + px_i, width-1); y = min(by*4 + py, height-1)
                    di = (y*width + x) * 4
                    px.append(tuple(rgba[di:di+4]))
            out.extend(_encode_dxt3_block(px))
    return bytes(out)


def _mask_shift_size(mask):
    if mask == 0: return 0, 0
    shift = 0
    while (mask & 1) == 0:
        mask >>= 1; shift += 1
    size = 0
    while (mask & 1) == 1:
        mask >>= 1; size += 1
    return shift, size


def _mask_get(val, mask):
    shift, size = _mask_shift_size(mask)
    if size == 0: return 0
    v = (val & ((1<< (shift+size)) - 1)) >> shift
    return (v * 255) // ((1<<size)-1) if size < 8 else v & 0xFF


def decode_uncompressed_dds(data: bytes, width: int, height: int, rgb_bits: int, rmask, gmask, bmask, amask) -> bytes:
    bytespp = (rgb_bits + 7) // 8
    out = bytearray(width*height*4)
    for y in range(height):
        for x in range(width):
            off = (y*width+x)*bytespp
            px = int.from_bytes(data[off:off+bytespp], 'little') if off+bytespp <= len(data) else 0
            r = _mask_get(px, rmask)
            g = _mask_get(px, gmask)
            b = _mask_get(px, bmask)
            a = _mask_get(px, amask) if amask else 255
            di = (y*width+x)*4
            out[di:di+4] = bytes([r,g,b,a])
    return bytes(out)


def encode_uncompressed_dds(rgba: bytes, width: int, height: int, rgb_bits=32, rmask=0x00ff0000, gmask=0x0000ff00, bmask=0x000000ff, amask=0xff000000) -> bytes:
    bytespp = (rgb_bits + 7) // 8
    out = bytearray(width*height*bytespp)
    def put(val, mask):
        shift, size = _mask_shift_size(mask)
        if size == 0: return 0
        v = (val * ((1<<size)-1) + 127) // 255
        return (v << shift) & mask
    for y in range(height):
        for x in range(width):
            di = (y*width+x)*4
            r,g,b,a = rgba[di:di+4]
            px = put(r,rmask)|put(g,gmask)|put(b,bmask)|put(a,amask)
            off = (y*width+x)*bytespp
            out[off:off+bytespp] = px.to_bytes(bytespp,'little')
    return bytes(out)


def _dds_top_level_size(width: int, height: int, fourcc: str,
                        rgb_bits: int = 32) -> int:
    """Byte size of DDS level 0 (mip chains follow it in the payload)."""
    if fourcc in ("DXT1", "DXT3", "DXT5", "DXT4", "BC4U", "ATI1", "BC5U", "ATI2",
                  "BC6H_UF16", "BC6H_SF16", "BC7_UNORM"):
        blocks = max(1, (width + 3) // 4) * max(1, (height + 3) // 4)
        if fourcc in ("DXT1", "BC4U", "ATI1"):
            return blocks * 8
        return blocks * 16
    return width * height * max(1, rgb_bits // 8)


def _dds_face_payload_size(width: int, height: int, fourcc: str, levels: int,
                           rgb_bits: int = 32) -> int:
    """Total byte size of one cube face including its mip chain."""
    return sum(_dds_top_level_size(max(1, width >> i), max(1, height >> i),
                                   fourcc, rgb_bits) for i in range(levels))


def _decode_dds_payload(payload: bytes, fourcc_s: str, width: int, height: int,
                        pf_flags: int, masks: tuple[int, int, int, int, int]) -> bytes:
    """Decode one DDS payload (level 0 of an image or cube face) to RGBA."""
    rgb_bits, rmask, gmask, bmask, amask = masks
    if fourcc_s == 'DXT1':
        return decode_dxt1(payload, width, height)
    if fourcc_s == 'DXT3':
        return decode_dxt3(payload, width, height)
    if fourcc_s in ('DXT5', 'DXT4'):
        return decode_dxt5(payload, width, height)
    if fourcc_s in ('BC4U', 'ATI1'):
        return decode_bc4(payload, width, height)
    if fourcc_s in ('BC5U', 'ATI2'):
        return decode_bc5(payload, width, height)
    if fourcc_s in ('BC6H_UF16', 'BC6H_SF16'):
        import bc6h_format
        rgba = bc6h_format.decode_bc6h(payload, width, height,
                                       signed=(fourcc_s == 'BC6H_SF16'))
        if rgba is None:
            raise ValueError('Unsupported BC6H block mode in DX10 DDS')
        return rgba
    if fourcc_s == 'BC7_UNORM':
        import bc7_format
        rgba = bc7_format.decode_bc7(payload, width, height)
        if rgba is None:
            raise ValueError('Truncated BC7 DDS payload')
        return rgba
    if fourcc_s == 'UNCOMPRESSED':
        return decode_uncompressed_dds(payload, width, height, rgb_bits,
                                       rmask, gmask, bmask, amask)
    raise ValueError(f'Unsupported DDS fourcc for decode: {fourcc_s}')


def _bc4_interpolate(a0: int, a1: int) -> list[int]:
    if a0 > a1:
        return [(a0 * (7 - i) + a1 * i + 3) // 7 for i in range(8)]
    vals = [(a0 * (5 - i) + a1 * i + 2) // 5 for i in range(6)]
    return vals + [0, 255]


def decode_bc4_block(block: bytes) -> list[int]:
    """Decode one 8-byte BC4 block to 16 unsigned byte values."""
    a0, a1 = block[0], block[1]
    palette = _bc4_interpolate(a0, a1)
    bits = int.from_bytes(block[2:8], "little")
    return [palette[(bits >> (3 * i)) & 7] for i in range(16)]


def decode_bc4(data: bytes, width: int, height: int) -> bytes:
    """Decode a BC4U/ATI1 DDS payload to greyscale RGBA."""
    out = bytearray()
    bw, bh = max(1, (width + 3) // 4), max(1, (height + 3) // 4)
    for by in range(bh):
        for bx in range(bw):
            vals = decode_bc4_block(data[(by * bw + bx) * 8:(by * bw + bx + 1) * 8])
            for y in range(4):
                for x in range(4):
                    v = vals[y * 4 + x]
                    out.extend((v, v, v, 255))
    return bytes(out[:width * height * 4])


def decode_bc5(data: bytes, width: int, height: int) -> bytes:
    """Decode a BC5U/ATI2 DDS payload (two BC4 channels) to RGBA."""
    out = bytearray()
    bw, bh = max(1, (width + 3) // 4), max(1, (height + 3) // 4)
    for by in range(bh):
        for bx in range(bw):
            base = (by * bw + bx) * 16
            r = decode_bc4_block(data[base:base + 8])
            g = decode_bc4_block(data[base + 8:base + 16])
            for y in range(4):
                for x in range(4):
                    i = y * 4 + x
                    out.extend((r[i], g[i], 0, 255))
    return bytes(out[:width * height * 4])


def decode_dxt_bytes(payload: bytes, fourcc: str, width: int, height: int) -> bytes:
    if fourcc == 'DXT1':
        return decode_dxt1(payload, width, height)
    if fourcc == 'DXT3':
        return decode_dxt3(payload, width, height)
    return decode_dxt5(payload, width, height)


def _decode_bc_level0(img: "DdsImage") -> bytes:
    """Re-decode original block payload to verify RGBA was not edited."""
    payload = img.level0_payload
    if img.fourcc in ("BC4U", "ATI1"):
        return decode_bc4(payload, img.width, img.height)
    if img.fourcc in ("BC5U", "ATI2"):
        return decode_bc5(payload, img.width, img.height)
    if img.fourcc in ("BC6H_UF16", "BC6H_SF16"):
        import bc6h_format
        out = bc6h_format.decode_bc6h(payload, img.width, img.height,
                                      signed=(img.fourcc == "BC6H_SF16"))
    else:
        import bc7_format
        out = bc7_format.decode_bc7(payload, img.width, img.height)
    return out or b""


@dataclass
class DdsImage:
    width: int
    height: int
    mipmaps: int
    fourcc: str
    rgba: bytes  # decoded top-level RGBA
    header: bytes  # original 128-byte header for lossless metadata where possible
    mip_payload: bytes = b""  # raw bytes of all mip levels below level 0, preserved verbatim
    level0_payload: bytes = b""  # original level-0 bytes; reused when RGBA is unchanged
    payload_start: int = 128  # 128 for legacy DDS, 148 for DX10
    cube_face_rgba: list[bytes] = field(default_factory=list)  # decoded RGBA per cube face
    cube_face_level0: list[bytes] = field(default_factory=list)  # original level-0 bytes per face
    cube_face_mips: list[bytes] = field(default_factory=list)  # raw mip bytes per face
    dx10_header: bytes = b""  # original 20-byte DX10 header, preserved losslessly

    def to_bytes(self) -> bytes:
        if self.cube_face_rgba:
            chunks = []
            for rgba, level0, mips in zip(self.cube_face_rgba,
                                          self.cube_face_level0,
                                          self.cube_face_mips):
                face = DdsImage(width=self.width, height=self.height, mipmaps=self.mipmaps,
                                fourcc=self.fourcc, rgba=rgba, header=self.header,
                                mip_payload=mips, level0_payload=level0,
                                payload_start=self.payload_start,
                                dx10_header=self.dx10_header)
                chunks.append(face.to_bytes()[self.payload_start:])
            return bytes(self.header) + self.dx10_header + b"".join(chunks)
        if self.fourcc in ('DXT1', 'DXT3', 'DXT5'):
            # Reuse the original compressed level-0 bytes whenever RGBA has not
            # been edited. This keeps mipmapped DXT round-trips byte-lossless;
            # only edited images pay the lossy DXT re-encode.
            if self.level0_payload and self.header and decode_dxt_bytes(
                    self.level0_payload, self.fourcc, self.width, self.height) == self.rgba:
                # Preserve the original header verbatim too (some files leave
                # the linear-size field at 0; rebuilding it costs 1 byte).
                return bytes(self.header) + self.level0_payload + self.mip_payload
            elif self.fourcc == 'DXT1': payload = encode_dxt1(self.rgba, self.width, self.height)
            elif self.fourcc == 'DXT3': payload = encode_dxt3(self.rgba, self.width, self.height)
            else: payload = encode_dxt5(self.rgba, self.width, self.height)
            hdr = bytearray(self.header)
            linear = len(payload)
            struct.pack_into('<I', hdr, 0, 0x20534444)  # DDS 
            struct.pack_into('<I', hdr, 4, 124)
            struct.pack_into('<I', hdr, 12, self.height)
            struct.pack_into('<I', hdr, 16, self.width)
            struct.pack_into('<I', hdr, 20, linear)
            struct.pack_into('<I', hdr, 28, max(1, self.mipmaps))
            struct.pack_into('<I', hdr, 76, 32)
            struct.pack_into('<I', hdr, 80, 0x4)
            hdr[84:88] = self.fourcc.encode('ascii')
            return bytes(hdr) + payload + self.mip_payload
        if self.fourcc == 'UNCOMPRESSED':
            hdr = bytearray(self.header)
            rgb_bits, rmask, gmask, bmask, amask = struct.unpack_from('<5I', hdr, 88)
            pf_flags = struct.unpack_from('<I', hdr, 80)[0] or 0x41
            if rgb_bits == 0 or (rmask == 0 and gmask == 0 and bmask == 0):
                rgb_bits, rmask, gmask, bmask, amask = 32, 0x00ff0000, 0x0000ff00, 0x000000ff, 0xff000000
                pf_flags |= 0x41
            payload = encode_uncompressed_dds(self.rgba, self.width, self.height, rgb_bits, rmask, gmask, bmask, amask)
            linear = len(payload)
            struct.pack_into('<I', hdr, 0, 0x20534444)
            struct.pack_into('<I', hdr, 4, 124)
            struct.pack_into('<I', hdr, 12, self.height)
            struct.pack_into('<I', hdr, 16, self.width)
            struct.pack_into('<I', hdr, 20, linear)
            struct.pack_into('<I', hdr, 28, max(1, self.mipmaps))
            struct.pack_into('<I', hdr, 76, 32)
            struct.pack_into('<I', hdr, 80, pf_flags)
            hdr[84:88] = b'\x00\x00\x00\x00'
            struct.pack_into('<5I', hdr, 88, rgb_bits, rmask, gmask, bmask, amask)
            return bytes(hdr) + payload + self.mip_payload
        if self.fourcc in ('BC4U', 'ATI1', 'BC5U', 'ATI2',
                           'BC6H_UF16', 'BC6H_SF16', 'BC7_UNORM'):
            if self.level0_payload and self.header:
                if _decode_bc_level0(self) == self.rgba:
                    return (bytes(self.header) + self.dx10_header +
                            self.level0_payload + self.mip_payload)
            raise ValueError(f'DDS write of edited {self.fourcc} needs an encoder '
                             '(not implemented)')
        raise ValueError(f'Unsupported DDS fourcc for write: {self.fourcc}')


def read_dds(path: str | Path) -> DdsImage:
    p = Path(path)
    b = p.read_bytes()
    if not b.startswith(b'DDS ') or len(b) < 128:
        raise ValueError('Not a DDS')
    hdr_size, flags, height, width, pitch, depth, mipmaps = struct.unpack_from('<7I', b, 4)
    pf_flags, fourcc = struct.unpack_from('<I4s', b, 80)
    fourcc_s = fourcc.decode('latin1','replace').strip('\x00')
    masks = struct.unpack_from('<5I', b, 88)
    rgb_bits = masks[0]
    payload_start = 128
    dx10_header = b""
    if fourcc_s == 'DX10':
        # DDS_DX10 extended header (20 bytes) follows the legacy 128-byte header.
        if len(b) < 148:
            raise ValueError('Truncated DDS DX10 header')
        dxgi, dimension, misc_flag, array_size, misc_flags2 = struct.unpack_from('<5I', b, 128)
        dx10_header = b[128:148]
        payload_start = 148
        if dxgi == 95:  # DXGI_FORMAT_BC6H_UF16
            fourcc_s = 'BC6H_UF16'
        elif dxgi == 96:  # DXGI_FORMAT_BC6H_SF16
            fourcc_s = 'BC6H_SF16'
        elif dxgi in (97, 98, 99):  # BC7_TYPELESS / UNORM / UNORM_SRGB
            fourcc_s = 'BC7_UNORM'
        else:
            raise ValueError(f'Unsupported DX10 DDS DXGI format: {dxgi}')
    elif fourcc_s == '' and (pf_flags & 0x40):  # DDPF_RGB (optional alpha)
        fourcc_s = 'UNCOMPRESSED'

    levels = mipmaps or 1
    top = _dds_top_level_size(width, height, fourcc_s, rgb_bits)
    caps2 = struct.unpack_from('<I', b, 112)[0]
    face_rgba: list[bytes] = []
    face_l0: list[bytes] = []
    face_mips: list[bytes] = []
    if caps2 & 0xFE00:  # DDSCAPS2_CUBEMAP (all six faces in the local corpus)
        face_stride = _dds_face_payload_size(width, height, fourcc_s, levels, rgb_bits)
        for i in range(6):
            off = payload_start + i * face_stride
            level0 = b[off:off + top]
            if len(level0) < top:
                raise ValueError(f'Truncated DDS cube face {i}')
            face_rgba.append(_decode_dds_payload(level0, fourcc_s, width, height,
                                                 pf_flags, masks))
            face_l0.append(level0)
            face_mips.append(b[off + top:off + face_stride] if levels > 1 else b'')
        rgba = face_rgba[0]
        mip_payload = b''
        level0_payload = face_l0[0]
    else:
        payload = b[payload_start:]
        rgba = _decode_dds_payload(payload[:top], fourcc_s, width, height, pf_flags, masks)
        mip_payload = payload[top:] if levels > 1 else b''
        level0_payload = payload[:top]
    return DdsImage(width=width, height=height, mipmaps=levels, fourcc=fourcc_s,
                    rgba=rgba, header=b[:128], mip_payload=mip_payload,
                    level0_payload=level0_payload, payload_start=payload_start,
                    cube_face_rgba=face_rgba, cube_face_level0=face_l0,
                    cube_face_mips=face_mips, dx10_header=dx10_header)


def dds_roundtrip(src: str | Path, dst: str | Path) -> MediaInfo:
    img = read_dds(src)
    Path(dst).write_bytes(img.to_bytes())
    return identify(dst)


def bink_decode(src: str | Path, out_dir: str | Path, frames: int = 0) -> list[Path]:
    """Decode a Bink video to PNG frames using an external ffmpeg binary.

    ffmpeg's `binkvideo` decoder handles GTR2/GTL BIK files (verified on real
    local assets). Decode-only: no open-source Bink encoder is available.
    Returns the written frame paths (empty if ffmpeg is unavailable).
    """
    import shutil
    import subprocess
    exe = shutil.which("ffmpeg")
    if exe is None:
        return []
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    cmd = [exe, "-v", "error", "-i", str(src), "-vsync", "0"]
    if frames > 0:
        cmd += ["-frames:v", str(frames)]
    cmd += [str(out / "frame_%04d.png")]
    subprocess.run(cmd, check=True, capture_output=True)
    return sorted(out.glob("frame_*.png"))


def tgq_decode(src: str | Path, out_dir: str | Path, frames: int = 0) -> list[Path]:
    """Decode an EA TGQ (SCHl/TQI) video to PNG frames using ffmpeg.

    All 22 local F1 2000 `.TGQ` files probe as TQI video (320x480, 25 fps)
    plus `adpcm_ea` audio. Returns written frame paths (empty without ffmpeg).
    """
    import shutil
    import subprocess
    exe = shutil.which("ffmpeg")
    if exe is None:
        return []
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    cmd = [exe, "-v", "error", "-i", str(src), "-vsync", "0"]
    if frames > 0:
        cmd += ["-frames:v", str(frames)]
    cmd += [str(out / "frame_%04d.png")]
    subprocess.run(cmd, check=True, capture_output=True)
    return sorted(out.glob("frame_*.png"))


def bink_encode(frames_dir: str | Path, dst: str | Path, fps: int = 25,
                verify: bool = True, exe: str | None = None) -> Path | None:
    """Encode PNG/BMP frames into a Bink-1 BIKi video via external `bink_build`.

    `bink_build` comes from the LGPL-2.1 `raynorpat/libbink` project and is
    invoked as a separate executable (its code is not copied into this repo).
    The output BIKi header layout matches GTR2/GTL Bink-1 videos.  Returns the
    output path, or None when the external tool is unavailable.
    """
    import os
    import shutil
    import subprocess
    tool = exe or os.environ.get("BINKBUILD") or shutil.which("bink_build")
    if tool is None:
        return None
    out = Path(dst)
    cmd = [tool, str(frames_dir), "-o", str(out), "--fps", str(fps)]
    if verify:
        cmd.append("--verify")
    subprocess.run(cmd, check=True, capture_output=True)
    return out if out.is_file() else None


def _hat_cmd(src: str | Path, dst: str | Path) -> str:
    result = hat_decompress(src)
    if result is None:
        return "failed"
    data, info = result
    Path(dst).write_bytes(data)
    return f"ok variant={info['variant']} bytes={len(data)}"


def _cmd_hdr_dat_decode(hdr: str | Path, dst: str | Path) -> bool:
    pair = hdr_dat_mp3(hdr)
    if pair is None:
        return False
    payload, _info = pair
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as fh:
        fh.write(payload)
        tmp = fh.name
    try:
        return mp3_decode(tmp, dst)
    finally:
        Path(tmp).unlink(missing_ok=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("info")
    p.add_argument("file")
    p.set_defaults(func=lambda a: print(asdict(identify(a.file))) or 0)
    p = sub.add_parser("bink-decode", help="decode BIK to PNG frames via ffmpeg")
    p.add_argument("src")
    p.add_argument("out_dir")
    p.add_argument("--frames", type=int, default=0)
    p.set_defaults(func=lambda a: print(len(bink_decode(a.src, a.out_dir, a.frames))))
    p = sub.add_parser("tgq-decode", help="decode EA TGQ (SCHl/TQI) video to PNG frames")
    p.add_argument("src")
    p.add_argument("out_dir")
    p.add_argument("--frames", type=int, default=0)
    p.set_defaults(func=lambda a: print(len(tgq_decode(a.src, a.out_dir, a.frames))))
    p = sub.add_parser("bink-encode", help="encode PNG frames to BIKi via bink_build")
    p.add_argument("frames_dir")
    p.add_argument("dst")
    p.add_argument("--fps", type=int, default=25)
    p.add_argument("--exe", default=None)
    p.set_defaults(func=lambda a: print(bink_encode(a.frames_dir, a.dst, a.fps,
                                                   exe=a.exe) or "bink_build unavailable"))
    p = sub.add_parser("hat-decompress",
                       help="decompress a gzip-wrapped .hat track-data file")
    p.add_argument("src")
    p.add_argument("dst")
    p.set_defaults(func=lambda a: print(
        _hat_cmd(a.src, a.dst)) or 0)
    p = sub.add_parser("hat-transfer-heights",
                       help="transfer GTL heights into a same-layout GTR2 HAT")
    p.add_argument("src")
    p.add_argument("target")
    p.add_argument("dst")
    def _hat_transfer_cmd(a):
        import gzip
        source = hat_decompress(a.src)
        target = hat_decompress(a.target)
        if source is None or target is None:
            print("both inputs must be gzip HAT files")
            return 1
        result = hat_transfer_heights(source[0], target[0])
        if result is None:
            print("layout signatures differ; no transfer performed")
            return 1
        payload, report = result
        Path(a.dst).write_bytes(gzip.compress(payload))
        print(json.dumps(report, indent=2))
        return 0
    p.set_defaults(func=_hat_transfer_cmd)
    p = sub.add_parser("hat-generate-from-aiw",
                       help="generate a structurally valid HAT from AIW terrain")
    p.add_argument("template", help="reference gzip .hat supplying the layout")
    p.add_argument("aiw", help="track AIW with wp_pos waypoints")
    p.add_argument("dst", help="output gzip .hat path")
    p.add_argument("--subdivisions", type=int, default=4)
    p.add_argument("--neighbors", type=int, default=6)
    p.add_argument("--edge-ratio", type=float, default=2.0)
    p.add_argument("--height-offset", type=float,
                   help="AIW.y offset (default: fit against template heights)")
    p.add_argument("--max-triangles", type=int, default=20000)
    def _hat_generate_cmd(a):
        import gzip
        template = hat_decompress(a.template)
        if template is None:
            print("template must be a gzip HAT file")
            return 1
        payload = generate_hat_from_aiw(
            template[0], Path(a.aiw), subdivisions=a.subdivisions,
            neighbors=a.neighbors, edge_ratio=a.edge_ratio,
            height_offset=a.height_offset, max_triangles=a.max_triangles)
        if payload is None:
            print("HAT generation failed")
            return 1
        problems = validate_hat(payload)
        Path(a.dst).write_bytes(gzip.compress(payload))
        print(json.dumps({"stats": hat_triangle_stats(payload),
                          "problems": problems}, indent=2))
        return 1 if problems else 0
    p.set_defaults(func=_hat_generate_cmd)
    p = sub.add_parser("hat-match",
                       help="compare two HAT record tables by (x,z) position")
    p.add_argument("src")
    p.add_argument("reference")
    p.set_defaults(func=lambda a: print(json.dumps(
        hat_height_match(hat_decompress(a.src)[0],
                         hat_decompress(a.reference)[0]), indent=2)) or 0)
    p = sub.add_parser("hat-validate",
                       help="check a .hat file's structural invariants")
    p.add_argument("src")
    def _hat_validate_cmd(a):
        result = hat_decompress(a.src)
        if result is None:
            print("hat: not a gzip HAT file")
            return 1
        problems = validate_hat(result[0])
        print("hat: " + (", ".join(problems) if problems else "ok"))
        return 1 if problems else 0
    p.set_defaults(func=_hat_validate_cmd)
    p = sub.add_parser("hat-layout",
                       help="identify a .hat layout from a reference corpus")
    p.add_argument("src")
    p.add_argument("corpus", help="directory of reference .hat files (read-only)")
    p.set_defaults(func=lambda a: print(
        json.dumps(identify_hat_layout(a.src, a.corpus), indent=2)) or 0)
    p = sub.add_parser("hdr-dat-decode",
                       help="decode a NASCAR-era .hdr/.dat MP3 audio pair to WAV")
    p.add_argument("hdr")
    p.add_argument("dst")
    p.set_defaults(func=lambda a: print(
        "ok" if _cmd_hdr_dat_decode(a.hdr, a.dst) else "failed") or 0)
    p = sub.add_parser("wav-roundtrip")
    p.add_argument("src")
    p.add_argument("dst")
    p.set_defaults(func=lambda a: print(asdict(wav_roundtrip(a.src, a.dst))) or 0)
    p = sub.add_parser("jpg-decode", help="decode JPG to PNG via Pillow")
    p.add_argument("src"); p.add_argument("dst")
    p.set_defaults(func=lambda a: print(jpg_decode(a.src, a.dst) or "failed") or 0)
    p = sub.add_parser("jpg-encode", help="encode image to JPG via Pillow")
    p.add_argument("src"); p.add_argument("dst")
    p.set_defaults(func=lambda a: print("ok" if jpg_encode(a.src, a.dst) else "failed") or 0)
    p = sub.add_parser("mp3-decode", help="decode MP3 to PCM WAV via ffmpeg")
    p.add_argument("src"); p.add_argument("dst")
    p.set_defaults(func=lambda a: print("ok" if mp3_decode(a.src, a.dst) else "failed") or 0)
    p = sub.add_parser("mp3-encode", help="encode audio to MP3 via ffmpeg")
    p.add_argument("src"); p.add_argument("dst")
    p.set_defaults(func=lambda a: print("ok" if mp3_encode(a.src, a.dst) else "failed") or 0)
    p = sub.add_parser("wav-encode", help="encode PCM WAV to compressed WAV via ffmpeg")
    p.add_argument("src")
    p.add_argument("dst")
    p.add_argument("--codec", choices=("adpcm_ima_wav", "libmp3lame"), default="adpcm_ima_wav")
    p.set_defaults(func=lambda a: print("ok" if wav_encode_compressed(a.src, a.dst, a.codec)
                                        else "ffmpeg unavailable or encode failed") or 0)
    p = sub.add_parser("jca-decrypt", help="decrypt any JCA-wrapped payload (WAV/DDS/TGA)")
    p.add_argument("src")
    p.add_argument("dst")
    p.add_argument("--key", choices=["auto", "default"] + sorted(__import__("jca_crypt").CUSTOM_KEYS),
                   default="auto")
    def _jca_cli(a):
        import jca_crypt
        raw = Path(a.src).read_bytes()
        if a.key in (None, "auto"):
            name = detect_jca_key(raw)
            if name is None:
                print("no known JCA key matched")
                return 1
        else:
            name = a.key
        Path(a.dst).write_bytes(decrypt_jca_bytes(raw, name))
        print(f"{a.dst} (key={name})")
        return 0
    p.set_defaults(func=_jca_cli)
    p = sub.add_parser("wav-decrypt", help="decrypt a JCA-wrapped WAV to plain RIFF/WAVE")
    p.add_argument("src")
    p.add_argument("dst")
    p.add_argument("--key", choices=sorted(__import__("jca_crypt").CUSTOM_KEYS), default=None)
    p.set_defaults(func=lambda a: (Path(a.dst).write_bytes(
        decrypt_jca_wav(Path(a.src).read_bytes(), a.key)), print(a.dst))[1] or 0)
    p = sub.add_parser("wav-decode", help="decode compressed WAV (ADPCM/MP3) to PCM via ffmpeg")
    p.add_argument("src")
    p.add_argument("dst")
    p.set_defaults(func=lambda a: print("ok" if wav_decode(a.src, a.dst)
                                        else "ffmpeg unavailable or decode failed") or 0)
    p = sub.add_parser("tga-roundtrip")
    p.add_argument("src")
    p.add_argument("dst")
    p.set_defaults(func=lambda a: print(asdict(tga_roundtrip(a.src, a.dst))) or 0)
    p = sub.add_parser("bmp-roundtrip")
    p.add_argument("src")
    p.add_argument("dst")
    p.set_defaults(func=lambda a: print(asdict(bmp_roundtrip(a.src, a.dst))) or 0)
    p = sub.add_parser("dds-roundtrip")
    p.add_argument("src")
    p.add_argument("dst")
    p.set_defaults(func=lambda a: print(asdict(dds_roundtrip(a.src, a.dst))) or 0)
    args = ap.parse_args(argv)
    try:
        return args.func(args)
    except (OSError, ValueError) as exc:
        print(f"media_tool: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
