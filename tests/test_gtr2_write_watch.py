"""Pure-logic tests for the GTR2 write-watchpoint tool (no process attach)."""
import sys
import struct
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import gtr2_write_watch as w  # noqa: E402


class WriteWatchMathTest(unittest.TestCase):
    @staticmethod
    def _pe32_fixture(path):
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
        path.write_bytes(data)

    def test_dr7_write_4byte_slot0_matches_x86_encoding(self):
        self.assertEqual(w.dr7_write_watch(0, 4), 0x000D0001)

    def test_dr7_slot1_and_length1(self):
        self.assertEqual(w.dr7_write_watch(1, 4), 0x00D00004)
        self.assertEqual(w.dr7_write_watch(0, 1), 0x00010001)

    def test_dr7_rejects_bad_arguments(self):
        with self.assertRaises(ValueError):
            w.dr7_write_watch(4, 4)
        with self.assertRaises(ValueError):
            w.dr7_write_watch(0, 8)

    def test_dr7_exec_watch_encoding(self):
        self.assertEqual(w.dr7_exec_watch(0), 0x1)
        self.assertEqual(w.dr7_exec_watch(2), 0x10)
        with self.assertRaises(ValueError):
            w.dr7_exec_watch(4)

    def test_guest_address_maps_static_va_onto_image_base(self):
        self.assertEqual(w.guest_address(0xF50000, 0x947E48), 0x1497E48)
        with self.assertRaises(ValueError):
            w.guest_address(0xF50000, 0x100)

    def test_image_base_uses_pe_section_rva_not_file_offset_as_rva(self):
        with tempfile.TemporaryDirectory() as tmp:
            pe = Path(tmp) / "GTR2.exe"
            self._pe32_fixture(pe)
            lines = [
                f"00231000-00232000 r-xp 00001000 08:01 123 {pe}\n",
                f"00233000-00234000 r--p 00003000 08:01 123 {pe}\n",
            ]
            self.assertEqual(w.image_base_from_map_lines(lines, pe), 0x230000)

    def test_image_base_refuses_conflicting_section_candidates(self):
        with tempfile.TemporaryDirectory() as tmp:
            pe = Path(tmp) / "GTR2.exe"
            self._pe32_fixture(pe)
            lines = [
                f"00231000-00232000 r-xp 00001000 08:01 123 {pe}\n",
                f"00433000-00434000 r--p 00003000 08:01 123 {pe}\n",
            ]
            with self.assertRaisesRegex(RuntimeError, "resolve ambiguously"):
                w.image_base_from_map_lines(lines, pe)


if __name__ == "__main__":
    unittest.main()
