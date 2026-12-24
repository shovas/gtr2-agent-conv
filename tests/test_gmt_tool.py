import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import gmt_format  # noqa: E402
import gmt_tool  # noqa: E402
import mas_tool  # noqa: E402


class GmtToolTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def _write_gmt(self, name, v0=1, flags=0x04000000, magic=gmt_tool.GMT_MAGIC_GTR_GTL, tail=b"\x00" * 16):
        p = self.dir / name
        import struct
        p.write_bytes(struct.pack("<II16s", v0, flags, magic) + tail)
        return p

    def test_read_header_known_magic(self):
        p = self._write_gmt("a.gmt", v0=123, flags=0x04000020)
        h = gmt_tool.read_header(p)
        self.assertEqual(h.v0, 123)
        self.assertEqual(h.flags, 0x04000020)
        self.assertTrue(h.known_magic)

    def test_unknown_magic(self):
        p = self._write_gmt("b.gmt", magic=b"X" * 16)
        h = gmt_tool.read_header(p)
        self.assertFalse(h.known_magic)

    def test_material_starts_ignore_l0_in_name_and_binary(self):
        import struct

        def record(name, stage=b"L0DIFFUSET0\x00", extra=b""):
            raw = bytearray(600)
            raw[:len(name)] = name
            raw[100:100 + len(extra)] = extra
            raw[152:152 + len(stage)] = stage
            return bytes(raw)

        tail = (struct.pack("<HHI", 0, 0, 2)
                + record(b"PTBRCKWAL01", extra=b"\x00L0FAKE\x00")
                + record(b"WALL_B", stage=b"L0CMAPT0\x00"))
        mats = gmt_format._parse_materials(tail)
        self.assertEqual([m.name for m in mats],
                         ["PTBRCKWAL01", "WALL_B"])
        self.assertEqual([m.stages[0].name for m in mats],
                         ["L0DIFFUSET0", "L0CMAPT0"])

    def test_material_starts_sequential_variable_records_without_l0(self):
        import struct

        def record(name, stage0, ntex):
            raw = bytearray(gmt_format.MATERIAL_TEXCOUNT_OFF + 4 + ntex * 172)
            raw[:len(name)] = name
            if stage0:
                raw[gmt_format.MATERIAL_SHADER_OFF:
                    gmt_format.MATERIAL_SHADER_OFF + len(stage0)] = stage0
            struct.pack_into("<I", raw, gmt_format.MATERIAL_TEXCOUNT_OFF, ntex)
            pos = gmt_format.MATERIAL_TEXCOUNT_OFF + 4
            for i in range(ntex):
                tex = f"T{i}.DDS".encode()
                raw[pos:pos + len(tex)] = tex
                struct.pack_into("<I", raw, pos + 72, 1)
                pos += 172
            return bytes(raw)

        # First record has no L0 stage token; old heuristic equal-split.
        r0 = record(b"STAIRSA", b"", 4)
        r1 = record(b"CEMZ", b"L0DIFFUSET0\x00", 2)
        tail = struct.pack("<HHI", 0, 0, 2) + r0 + r1
        starts = gmt_format._find_material_starts(tail, 2)
        self.assertEqual(starts, [8, 8 + len(r0)])
        mats = gmt_format._parse_materials(tail)
        self.assertEqual([m.name for m in mats], ["STAIRSA", "CEMZ"])
        self.assertEqual([m.stages[0].name for m in mats],
                         ["", "L0DIFFUSET0"])
        # normalize_material_tiers must not corrupt unrelated bytes when the
        # first material lacks an L0 token.
        import gmt_layout
        data = bytearray(0x20) + tail
        struct.pack_into("<I", data, 0, 0x20)
        self.assertEqual(gmt_layout.normalize_material_tiers(bytes(data)),
                         bytes(data))

    def test_scan_and_diff(self):
        left = self.dir / "left"; right = self.dir / "right"
        left.mkdir(); right.mkdir()
        (left / "same.gmt").write_bytes((self.dir / "a.gmt").write_bytes(b"") or b"")
        # recreate properly
        import struct
        (left / "same.gmt").write_bytes(struct.pack("<II16s", 1, 0, gmt_tool.GMT_MAGIC_GTR_GTL) + b"abc")
        (right / "same.gmt").write_bytes(struct.pack("<II16s", 1, 0, gmt_tool.GMT_MAGIC_GTR_GTL) + b"abc")
        (left / "diff.gmt").write_bytes(struct.pack("<II16s", 1, 0, gmt_tool.GMT_MAGIC_GTR_GTL) + b"left")
        (right / "diff.gmt").write_bytes(struct.pack("<II16s", 1, 0x20, gmt_tool.GMT_MAGIC_GTR_GTL) + b"right")
        (left / "only.gmt").write_bytes(struct.pack("<II16s", 1, 0, gmt_tool.GMT_MAGIC_GTR_GTL))
        rc = gmt_tool.main(["diff", str(left), str(right)])
        self.assertEqual(rc, 0)

    def test_real_gmt_if_present(self):
        p = CORPUS_ROOT / "GTR2Steam/GameData/Teams/M-FPDriver.gmt"
        if not p.exists():
            self.skipTest("GTR2Steam GMT not present")
        h = gmt_tool.read_header(p)
        self.assertTrue(h.known_magic)
        self.assertGreater(h.size, 24)


    def test_split_f0_and_info_output(self):
        """f0 halves are exposed by the helper and the info CLI."""
        import subprocess
        import sys
        import gmt_format
        low, high, delta = gmt_format.split_f0(0x0067006F)
        self.assertEqual((low, high, delta), (0x6F, 0x67, 8))
        sample = None
        for path in CORPUS_ROOT.glob("GTR2Steam/**/*.gtr"):
            try:
                _, entries = mas_tool.read_archive(str(path))
            except Exception:
                continue
            sample = next((e.data for e in entries
                           if e.name.lower().endswith(".gmt") and e.data), None)
            if sample:
                break
        if sample is None:
            self.skipTest("no GTR2 GMT sample")
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "sample.gmt"
            target.write_bytes(sample)
            result = subprocess.run(
                [sys.executable, str(Path(__file__).resolve().parents[1] / "gmt_tool.py"),
                 "info", "--meshes", str(target)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("f0=0x", result.stdout)
        self.assertIn("halves=", result.stdout)


    def test_uv_command_reports_block(self):
        """The uv subcommand exposes UV pairs from a real GTR2 GMT."""
        import subprocess
        import sys
        import tempfile
        sample = None
        for path in CORPUS_ROOT.glob("GTR2Steam/**/*.gtr"):
            try:
                _, entries = mas_tool.read_archive(str(path))
            except Exception:
                continue
            sample = next((e.data for e in entries
                           if e.name.upper() == "ROADPITADDON.GMT"), None)
            if sample:
                break
        if sample is None:
            self.skipTest("no ROADPITADDON sample")
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "sample.gmt"
            target.write_bytes(sample)
            result = subprocess.run(
                [sys.executable, str(Path(__file__).resolve().parents[1] / "gmt_tool.py"),
                 "uv", "--limit", "3", str(target)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("uv_bytes=1600", result.stdout)
        self.assertIn("signature=", result.stdout)
        self.assertIn("tiling=", result.stdout)
        self.assertIn("uv[0]=", result.stdout)

    def test_info_reports_byte_pair_and_stream(self):
        """The info CLI exposes f0 byte pairs and stream column signatures."""
        import subprocess
        import sys
        import tempfile
        sample = None
        for path in CORPUS_ROOT.glob("GTR2Steam/**/*.gtr"):
            try:
                _, entries = mas_tool.read_archive(str(path))
            except Exception:
                continue
            sample = next((e.data for e in entries
                           if e.name.upper() == "ROADPITADDON.GMT"), None)
            if sample:
                break
        if sample is None:
            self.skipTest("no ROADPITADDON sample")
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "sample.gmt"
            target.write_bytes(sample)
            result = subprocess.run(
                [sys.executable, str(Path(__file__).resolve().parents[1] / "gmt_tool.py"),
                 "info", "--meshes", str(target)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("f0_bytes=", result.stdout)
        self.assertIn("consecutive=", result.stdout)
        self.assertIn("stream_cols=", result.stdout)
        self.assertIn("decoded_triples=", result.stdout)

    def test_f0_command(self):
        """The f0 subcommand reports marker halves and summary counts."""
        import subprocess
        import sys
        sample = None
        for path in CORPUS_ROOT.glob("GTR2Steam/**/*.gtr"):
            try:
                _, entries = mas_tool.read_archive(str(path))
            except Exception:
                continue
            sample = next((e.data for e in entries
                           if e.name.lower().endswith(".gmt") and e.data), None)
            if sample:
                break
        if sample is None:
            self.skipTest("no GTR2 GMT sample")
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "sample.gmt"
            target.write_bytes(sample)
            result = subprocess.run(
                [sys.executable, str(Path(__file__).resolve().parents[1] / "gmt_tool.py"),
                 "f0", str(target)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("halves=", result.stdout)
        self.assertIn("near_equal<=1=", result.stdout)


    def test_f0_command_warns_on_mesh0(self):
        """The f0 command flags an unexpected near-equal mesh-0 marker."""
        import struct
        import subprocess
        import sys
        sample = None
        for path in CORPUS_ROOT.glob("GTR2Steam/**/*.gtr"):
            try:
                _, entries = mas_tool.read_archive(str(path))
            except Exception:
                continue
            sample = next((e.data for e in entries
                           if e.name.lower().endswith(".gmt") and e.data), None)
            if sample:
                break
        if sample is None:
            self.skipTest("no GTR2 GMT sample")
        import tempfile
        data = bytearray(sample)
        # Locate mesh records via gmt_format, then patch the first vertex f0.
        parsed = gmt_format.parse_gmt("sample.gmt", bytes(data))
        self.assertTrue(parsed.meshes)
        first_vertex = parsed.meshes[0].record.vertex_offset
        struct.pack_into("<I", data, first_vertex, 0x00AA00A9)
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "patched.gmt"
            target.write_bytes(data)
            result = subprocess.run(
                [sys.executable, str(Path(__file__).resolve().parents[1] / "gmt_tool.py"),
                 "f0", str(target)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("mesh0_normally_has_large_delta", result.stdout)


    def test_decode_gsc_command(self):
        """The decode-gsc CLI converts an encrypted member with validation."""
        import subprocess
        import sys
        sample = None
        for path in CORPUS_ROOT.glob(
                "CopaPetrobrasdeMarcas/**/*.mas"):
            try:
                _, entries = mas_tool.read_archive(str(path))
            except Exception:
                continue
            sample = next((e.data for e in entries
                           if e.name.lower().endswith(".gmt") and len(e.data) > 0x400), None)
            if sample:
                break
        if sample is None:
            self.skipTest("no GSC GMT sample")
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            source = Path(td) / "enc.gmt"
            target = Path(td) / "out.gmt"
            source.write_bytes(sample)
            result = subprocess.run(
                [sys.executable, str(Path(__file__).resolve().parents[1] / "gmt_tool.py"),
                 "decode-gsc", str(source), str(target)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("gsc->gtr2:", result.stdout)
            self.assertGreater(target.stat().st_size, 1000)
            self.assertTrue(gmt_format.parse_gmt(str(target)).meshes)

    def test_cli_missing_file_returns_clear_error(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, str(ROOT / "gmt_tool.py"), "info", "/no/such/file.gmt"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("No such file or directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_invalid_input_returns_clear_error(self):
        import subprocess, tempfile
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.gmt"
            bad.write_bytes(b"garbage")
            result = subprocess.run(
                [sys.executable, str(ROOT / "gmt_tool.py"), "info", str(bad)],
                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("gmt_tool:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
