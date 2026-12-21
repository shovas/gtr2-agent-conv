"""Quick-tier tests for owned-process selection in the GTR2 drive harness."""
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import gtr2_drive_linux as drive  # noqa: E402


class OwnedProcessSelectionTest(unittest.TestCase):
    def test_same_uid_accepts_self(self):
        self.assertTrue(drive._same_uid(os.getpid()))

    def test_same_uid_rejects_missing_pid(self):
        self.assertFalse(drive._same_uid(2 ** 22 + 12345))

    def test_scale_speed_profile(self):
        self.assertEqual(drive.scale_speed_profile([10.0, 20.0], 0.5), [5.0, 10.0])
        self.assertEqual(drive.scale_speed_profile([10.0], 10.0), [20.0])  # clamped to 2.0
        self.assertEqual(drive.scale_speed_profile([0.2], 0.1), [1.0])     # crawl floor
        self.assertEqual(drive.scale_speed_profile([10.0], None), [10.0])

    def test_apply_cap_window(self):
        prof = [10.0] * 20
        out = drive.apply_cap_window(prof, 2, 2, 0.5)
        self.assertEqual(out[0], 5.0)   # window wraps: 0..4
        self.assertEqual(out[4], 5.0)
        self.assertEqual(out[5], 10.0)
        self.assertEqual(drive.apply_cap_window(prof, 2, 2, 5.0), prof)  # factor clamped
        self.assertEqual(drive.apply_cap_window(prof, 2, -1, 0.5), prof)

    def test_parse_cap_window(self):
        self.assertEqual(drive.parse_cap_window('98:10:0.55'), (98, 10, 0.55))
        self.assertIsNone(drive.parse_cap_window('98:10'))
        self.assertIsNone(drive.parse_cap_window('x:y:z'))
        self.assertIsNone(drive.parse_cap_window(None))

    def test_corridor_state_merge_main_uses_wide_margin(self):
        st = drive.corridor_state('merge_main', 9.0, 9.0, 11.0)
        self.assertTrue(st['enabled'])
        self.assertEqual(st['margin'], drive.PIT_CORRIDOR_WIDE_MARGIN)
        self.assertFalse(st['off_lane'])  # 2.0 m excess is inside the wide merge margin

    def test_find_gtr2_pid_explicit_passthrough(self):
        self.assertEqual(drive.find_gtr2_pid(os.getpid()), os.getpid())

    def test_find_gtr2_pid_never_selects_other_users(self):
        # With no owned GTR2.exe running, selection must fail rather than
        # pick another user's process.
        owned = []
        for entry in Path('/proc').iterdir():
            if not entry.name.isdigit():
                continue
            try:
                comm = (entry / 'comm').read_text().strip()
            except OSError:
                continue
            if comm == 'GTR2.exe' and drive._same_uid(int(entry.name)):
                owned.append(int(entry.name))
        if owned:
            self.assertIn(drive.find_gtr2_pid(), owned)
        else:
            with self.assertRaises(RuntimeError):
                drive.find_gtr2_pid()


if __name__ == '__main__':
    unittest.main()
