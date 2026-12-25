"""Pure-logic tests for the GTR2 write-watchpoint tool (no process attach)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import gtr2_write_watch as w  # noqa: E402


class WriteWatchMathTest(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
