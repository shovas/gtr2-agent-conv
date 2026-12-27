"""Offline preparation tests; never attach to or launch GTR2."""
import hashlib
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import prepare_kroger_gdb_capture as capture  # noqa: E402


def pe_fixture() -> bytes:
    data = bytearray(0x4000)
    data[:2] = b"MZ"
    struct.pack_into("<I", data, 0x3C, 0x80)
    data[0x80:0x84] = b"PE\0\0"
    struct.pack_into("<HHIIIHH", data, 0x84, 0x14C, 2, 0, 0, 0, 224, 0)
    optional = 0x98
    struct.pack_into("<H", data, optional, 0x10B)
    struct.pack_into("<I", data, optional + 28, 0x400000)
    struct.pack_into("<I", data, optional + 36, 0x200)
    struct.pack_into("<I", data, optional + 60, 0x400)
    table = optional + 224
    struct.pack_into("<IIII", data, table + 8, 0x1000, 0x1000, 0x1000, 0x1000)
    struct.pack_into("<IIII", data, table + 48, 0x1000, 0x3000, 0x1000, 0x3000)
    return bytes(data)


class PrepareCaptureTest(unittest.TestCase):
    def test_resolves_base_and_embeds_it_in_script(self):
        blob = pe_fixture()
        sha = hashlib.sha256(blob).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "GTR2.exe")
            Path(path).write_bytes(blob)
            lines = [
                f"00231000-00232000 r-xp 00001000 08:01 123 {path}\n",
                f"00233000-00234000 r--p 00003000 08:01 123 {path}\n",
            ]
            base, script, meta = capture.build_artifacts(
                lines, blob, path, "set $imagebase = @IMAGE_BASE@\n",
                expected_sha256=sha, expected_bytes=len(blob))
        self.assertEqual(base, 0x230000)
        self.assertEqual(script, "set $imagebase = 0x230000\n")
        self.assertEqual(meta["resolved_image_base"], "0x230000")
        self.assertFalse(meta["attached_or_launched"])

    def test_rejects_mismatched_executable_and_bad_template(self):
        blob = pe_fixture()
        sha = hashlib.sha256(blob).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "GTR2.exe")
            Path(path).write_bytes(blob)
            lines = [
                f"00231000-00232000 r-xp 00001000 08:01 123 {path}\n",
                f"00233000-00234000 r--p 00003000 08:01 123 {path}\n",
            ]
            with self.assertRaisesRegex(ValueError, "unexpected GTR2.exe identity"):
                capture.build_artifacts(lines, blob, path, "@IMAGE_BASE@",
                                        expected_sha256="0" * 64, expected_bytes=len(blob))
            with self.assertRaisesRegex(ValueError, "exactly one"):
                capture.build_artifacts(lines, blob, path, "no token",
                                        expected_sha256=sha, expected_bytes=len(blob))


if __name__ == "__main__":
    unittest.main()
