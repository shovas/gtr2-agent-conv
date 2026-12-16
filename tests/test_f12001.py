"""Observations from the F1 2001 (ISI, 2001) corpus (../F12001).

Introduces MAS type 6 (`CUBEMAS4.00`/`CUBEMAS4.01`) with a 256-byte record
layout of (type, offset, size, zsize, crc, name[236]).
"""
import glob
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import mas_tool  # noqa: E402

F1 = CORPUS_ROOT / "F12001"


def _archives():
    if not F1.is_dir():
        return []
    return [Path(p) for p in glob.glob(str(F1 / "**" / "*"), recursive=True)
            if os.path.isfile(p) and Path(p).suffix.lower() == ".mas"]


class F12001Test(unittest.TestCase):
    def test_type6_archives_read(self):
        arcs = _archives()
        if not arcs:
            self.skipTest("F12001 corpus not present")
        self.assertEqual(len(arcs), 80)
        sigs = {}
        total = 0
        for arc in arcs:
            sig = mas_tool.read_signature(arc)
            mtype, entries = mas_tool.read_archive(arc)
            self.assertEqual(mtype, 6, arc)
            self.assertIn(sig, (mas_tool.MAS_TYPE400, mas_tool.MAS_TYPE401), arc)
            sigs[sig] = sigs.get(sig, 0) + 1
            total += len(entries)
        self.assertEqual(sigs, {mas_tool.MAS_TYPE401: 56, mas_tool.MAS_TYPE400: 24})
        self.assertEqual(total, 16720)

    def test_extract_padded_textures_as_bmp_cli(self):
        """`mas_tool.py extract --as-bmp` handles aligned-scanline textures."""
        import subprocess

        archive = next((p for p in F1.rglob("*")
                        if p.is_file() and p.name.lower() == "font.mas"), None)
        if archive is None:
            self.skipTest("F12001 font archive not present")
        import tempfile
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            result = subprocess.run(
                [sys.executable, str(ROOT / "mas_tool.py"), "extract",
                 str(archive), "-o", td, "--as-bmp"],
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            bmps = [p for p in Path(td).rglob("*.bmp")
                    if p.read_bytes()[:2] == b"BM"]
            self.assertGreater(len(bmps), 5)

    def test_padded_scanline_textures_decode(self):
        """F12001 raw textures use 4-byte-aligned scanlines and decode to BMPs."""
        import struct

        if not F1.is_dir():
            self.skipTest("F12001 corpus not present")
        decoded = padded = 0
        for path in F1.rglob("*"):
            if not path.is_file() or path.suffix.lower() != ".mas":
                continue
            try:
                _mtype, entries = mas_tool.read_archive(path)
            except Exception:
                continue
            for entry in entries:
                data = entry.data or b""
                if len(data) < 16:
                    continue
                width, height, flags, _zero = struct.unpack_from("<4I", data, 0)
                stride = ((width * 3 + 3) // 4) * 4
                if flags != 24 or len(data) != 16 + stride * height:
                    continue
                if stride != width * 3:
                    padded += 1
                bmp = mas_tool.f12001_texture_to_bmp(data)
                self.assertIsNotNone(bmp, entry.name)
                self.assertEqual(struct.unpack_from("<IiiHH", bmp, 14),
                                 (40, width, height, 1, 24))
                decoded += 1
            if decoded >= 4000:
                break
        self.assertGreater(decoded, 3000)
        self.assertGreater(padded, 50)

    def test_extract_as_bmp_cli(self):
        """`mas_tool.py extract --as-bmp` writes real BMPs for raw textures."""
        import subprocess
        import tempfile

        archive = None
        for candidate in F1.rglob("*.mas"):
            if not candidate.is_file():
                continue
            try:
                _mtype, entries = mas_tool.read_archive(candidate)
            except Exception:
                continue
            if any(e.type == 2 for e in entries):
                archive = candidate
                break
        if archive is None:
            self.skipTest("archive with raw textures not present")
        with tempfile.TemporaryDirectory() as td:
            result = subprocess.run(
                [sys.executable, str(ROOT / "mas_tool.py"), "extract",
                 str(archive), "-o", td, "--as-bmp"],
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            bmps = [p for p in Path(td).rglob("*")
                    if p.is_file() and p.read_bytes()[:2] == b"BM"]
            self.assertGreater(len(bmps), 0)
            for path in bmps:
                self.assertEqual(path.suffix.lower(), ".bmp")
    def test_type2_raw_textures_decode_to_bmp(self):
        """All F12001 type-2 members are raw 16-byte-header RGB textures."""
        import struct

        if not F1.is_dir():
            self.skipTest("F12001 corpus not present")
        checked = 0
        for path in F1.rglob("*"):
            if not path.is_file() or path.suffix.lower() != ".mas":
                continue
            try:
                _mtype, entries = mas_tool.read_archive(path)
            except Exception:
                continue
            for entry in entries:
                if entry.type != 2:
                    continue
                data = entry.data or b""
                width, height, flags, zero = struct.unpack_from("<4I", data, 0)
                self.assertEqual((flags, zero), (24, 0), entry.name)
                self.assertEqual(16 + width * height * 3, len(data), entry.name)
                bmp = mas_tool.scgt_raw_texture_to_bmp(data)
                self.assertIsNotNone(bmp, entry.name)
                self.assertEqual(bmp[:2], b"BM")
                self.assertEqual(struct.unpack_from("<IiiHH", bmp, 14),
                                 (40, width, height, 1, 24))
                checked += 1
        self.assertEqual(checked, 279)

    def test_type6_member_roundtrip_preserves_signature(self):
        arcs = _archives()
        if not arcs:
            self.skipTest("F12001 corpus not present")
        arc = sorted(arcs)[0]
        mtype, entries = mas_tool.read_archive(arc)
        sig = mas_tool.read_signature(arc)
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out.mas"
            mas_tool.write_archive(out, entries, mas_type=mtype, signature=sig)
            self.assertEqual(mas_tool.read_signature(out), sig)
            m2, e2 = mas_tool.read_archive(out)
        self.assertEqual(m2, mtype)
        self.assertEqual([e.name for e in e2], [e.name for e in entries])
        for a, b in zip(entries, e2):
            self.assertEqual((a.type, a.size, a.flags, a.data),
                             (b.type, b.size, b.flags, b.data), a.name)


    def test_prefixed_mts_uses_versioned_header(self):
        """Previously rejected prefixed track MTS files now convert cleanly."""
        import gmt_format
        import mts_format
        import track_to_gtr2

        if not F1.is_dir():
            self.skipTest("F12001 corpus not present")
        cases = [
            ("Austria", "Austria.mas", "TYRES09.MTS", 2, [30, 72], "TYRESB"),
            ("Germany", "Germany.mas", "TRESHD11.MTS", 3, [12, 12, 4], "TRESHDD"),
            ("Italy", "Italy.MAS", "PPL122.MTS", 2, [18, 6], "PEOPLEB"),
        ]
        for _, archive_name, member, n_meshes, verts, material in cases:
            archive = next((p for p in F1.rglob(archive_name)
                            if p.is_file()), None)
            if archive is None:
                self.skipTest(f"{archive_name} not present")
            _mtype, entries = mas_tool.read_archive(archive)
            entry = next(e for e in entries if e.name.upper() == member)
            scene = mts_format.parse_cube_scene(entry.data)
            self.assertIsNotNone(scene, member)
            self.assertEqual(scene["version"], "CUBE_MTS_4.01")
            self.assertGreater(scene["header"], 240)
            out = track_to_gtr2._convert_member_bytes(member, entry.data)
            self.assertIsNotNone(out, member)
            parsed = gmt_format.parse_gmt(member, data=out)
            self.assertEqual(len(parsed.meshes), n_meshes, member)
            self.assertEqual([len(m.base_vertices) for m in parsed.meshes],
                             verts, member)
            self.assertEqual(parsed.materials[0].name, material, member)


if __name__ == "__main__":
    unittest.main()
