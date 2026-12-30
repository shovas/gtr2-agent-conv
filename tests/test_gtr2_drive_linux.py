"""Quick-tier tests for owned-process selection in the GTR2 drive harness."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import gtr2_drive_linux as drive  # noqa: E402


class PlrLayoutValidationTest(unittest.TestCase):
    BINDINGS = (
        'Control - Shift Up="(0, 34)"\n'
        'Control - Shift Down="(0, 36)"\n'
        'Control - First Gear="(0, 33)"\n'
        'Control - Clutch In="(0, 16)"\n'
        'Control - Ignition="(0, 17)"\n'
        'Control - Starter="(0, 31)"\n'
    )

    def test_velo_track_and_aiw_different_stems_are_valid(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR') or '/tmp') as td:
            location = Path(td) / 'GameData' / 'Locations' / 'Velopark'
            location.mkdir(parents=True)
            trk = location / 'Velopark.trk'
            aiw = location / 'Velopark1.AIW'
            trk.write_text('track')
            aiw.write_text('aiw')
            plr = Path(td) / 'Shovas.PLR'
            def write_plr(track_location='VELOPARK', track_name='VELOPARK.TRK',
                          aiw_location='VELOPARK', aiw_name='VELOPARK1.AIW'):
                plr.write_text(
                    f'Track File="GAMEDATA\\LOCATIONS\\{track_location}\\{track_name}"\n'
                    f'AI Database File="GAMEDATA\\LOCATIONS\\{aiw_location}\\{aiw_name}"\n'
                    + self.BINDINGS, encoding='latin1')

            write_plr()
            self.assertEqual(drive.validate_plr_profile(plr, aiw_path=aiw), [])
            retained = Path(td) / 'retained-package'
            retained.mkdir()
            (retained / trk.name).write_text('track')
            retained_aiw = retained / aiw.name
            retained_aiw.write_text('aiw')
            self.assertEqual(drive.validate_plr_profile(plr, aiw_path=retained_aiw), [])
            write_plr(aiw_name='Other.AIW')
            self.assertTrue(any(p.startswith('layout:AI Database File') for p in
                                drive.validate_plr_profile(plr, aiw_path=aiw)))
            write_plr(track_location='OTHER', aiw_location='OTHER')
            self.assertTrue(any(p.startswith('layout:AI Database File') for p in
                                drive.validate_plr_profile(plr, aiw_path=aiw)))
            write_plr(track_location='OTHER')
            self.assertTrue(any(p.startswith('layout:Track File') for p in
                                drive.validate_plr_profile(plr, aiw_path=aiw)))
            write_plr(track_name='MISSING.TRK')
            self.assertTrue(any('missing beside AIW' in p for p in
                                drive.validate_plr_profile(plr, aiw_path=aiw)))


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

    def test_window_validator_tolerates_lag_but_catches_freeze(self):
        v = drive.TelemetryWindowValidator()
        # Position updates only every 1.5 s (slow software rendering): no problem.
        problems = []
        for i in range(12):
            pos = (float(i // 2), 0.0, 0.0)
            problems += v.check({'speed': 6.0, 'pos': pos}, now=i * 0.5)
        self.assertEqual(problems, [])
        # Permanently frozen position at speed: flagged once the window fills.
        v.reset()
        problems = []
        for i in range(12):
            problems += v.check({'speed': 6.0, 'pos': (1.0, 0.0, 1.0)}, now=i * 0.5)
        self.assertTrue(any('frozen_position' in x for x in problems), problems)

    def test_wedge_condition_handles_frozen_at_speed(self):
        self.assertTrue(drive.wedge_condition('main', 1800, 10.0, True))
        self.assertFalse(drive.wedge_condition('main', 1800, 10.0, False))
        self.assertTrue(drive.wedge_condition('pit', 900, 0.2, False))
        self.assertFalse(drive.wedge_condition('main', 400, 0.0, True))
        self.assertFalse(drive.wedge_condition('pitin', 1800, 0.0, True))

    def test_corridor_steering_strength_and_direction(self):
        # Already-correct commands (cmd*lat > 0) are left untouched.
        self.assertEqual(drive.corridor_steering_command(-0.5, -8.0, 6.0, True), -0.5)
        self.assertEqual(drive.corridor_steering_command(0.5, 8.0, 6.0, True), 0.5)
        # Away-from-center commands (cmd*lat <= 0) get a correction toward center.
        self.assertLess(drive.corridor_steering_command(0.5, -8.0, 6.0, True), 0.5)
        self.assertGreater(drive.corridor_steering_command(-0.5, 8.0, 6.0, True), -0.5)
        # No correction when not near an edge.
        self.assertEqual(drive.corridor_steering_command(-0.5, -8.0, 6.0, False), -0.5)

    def test_corridor_steering_sign_matches_kinematics(self):
        # Derive the return-to-center sign from Track.yaw_of/Track.lateral:
        # waypoint at origin moving +x (hx=1,hz=0); a raised/lowered z offset
        # is lateral; lookahead point L=8 m ahead on centerline gives command.
        yaw_wp = drive.Track.yaw_of(1.0, 0.0)
        for lat in (2.0, -2.0):
            want = drive.Track.yaw_of(8.0, -lat)
            herr = drive.Track.wrap(want - yaw_wp)
            pure_cmd = max(-1.0, min(1.0, herr / 25.0))
            self.assertGreater(pure_cmd * lat, 0.0)  # e.g. +lat -> +cmd
            away = -0.2 * (1.0 if lat > 0 else -1.0)
            out = drive.corridor_steering_command(away, lat, 2.0, True)
            self.assertGreater(out * lat, away * lat)
            self.assertGreater(out * lat, 0.0)

    def test_steer_x_for_cmd_screen_widths(self):
        for width in (640, 1280):
            center = width // 2
            self.assertEqual(drive.steer_x_for_cmd(0.0, width), center)
            self.assertEqual(drive.steer_x_for_cmd(-1.0, width), 10)
            self.assertEqual(drive.steer_x_for_cmd(1.0, width), width - 10)
            self.assertEqual(drive.steer_x_for_cmd(2.0, width), width - 10)
            self.assertEqual(drive.steer_x_for_cmd(-2.0, width), 10)
        self.assertEqual(drive.steer_x_for_cmd(0.0, 640), 320)
        self.assertEqual(drive.steer_x_for_cmd(0.0, 1280), 640)

    def test_decide_phase_duties_corridor_forces_no_throttle(self):
        from gtr2_drive_linux import decide_phase_duties
        base = dict(phase='main', speed=14.24, cap=19.4, cmd=-0.2, gear=2, rpm=3000)
        normal = decide_phase_duties(**base)
        self.assertGreater(normal['thr'], 0.0)
        near = decide_phase_duties(**base, near_edge=True, off_lane=False)
        self.assertEqual(near['thr'], 0.0)
        self.assertGreaterEqual(near['brk'], 0.45)
        off = decide_phase_duties(**base, near_edge=False, off_lane=True)
        self.assertEqual(off['thr'], 0.0)
        self.assertGreaterEqual(off['brk'], 0.45)
        # low-rpm anti-stall must not re-add throttle when off lane
        stalled = decide_phase_duties('main', 5.0, 20.0, -0.8, 1, 900,
                                      off_lane=True)
        self.assertEqual(stalled['thr'], 0.0)
        self.assertGreaterEqual(stalled['clu'], 0.9)
        # Below 3 m/s off-line/standstill keeps recovery creep + anti-stall
        # alive (no forced brake that stalls the engine).
        creep = decide_phase_duties('main', 2.0, 20.0, 0.1, 1, 900,
                                    off_lane=True)
        self.assertEqual(creep['brk'], 0.0)
        self.assertGreaterEqual(creep['thr'], 0.6)
        self.assertEqual(creep['clu'], 0.9)
        creep_no_rpm = decide_phase_duties('main', 2.0, 20.0, 0.1, 2, 4000,
                                            near_edge=True)
        self.assertEqual(creep_no_rpm['brk'], 0.0)
        self.assertGreater(creep_no_rpm['thr'], 0.0)
        # At 3.5 m/s corridor cut still brakes instead of accelerating.
        cut = decide_phase_duties('main', 3.5, 20.0, 0.1, 2, 3000,
                                  off_lane=True)
        self.assertEqual(cut['thr'], 0.0)
        self.assertGreaterEqual(cut['brk'], 0.45)

    def test_curvature_aware_lookahead(self):
        straight = drive.curvature_aware_lookahead(10.0, 0.0)
        tight = drive.curvature_aware_lookahead(10.0, 0.2)
        self.assertEqual(straight, 10.0)
        self.assertLess(tight, straight)
        self.assertGreaterEqual(tight, 4.0)
        self.assertEqual(drive.curvature_aware_lookahead(100.0, 0.0), 30.0)
        self.assertEqual(drive.curvature_aware_lookahead(1.0, 5.0), 4.0)

    def test_frozen_event_update(self):
        st = {'events': 0, 'unresolved': 0, 'pose': None}
        st = drive.frozen_event_update(st, True, (10.0, 10.0))
        self.assertEqual((st['events'], st['unresolved']), (1, 1))
        self.assertTrue(st['new_event'])
        # Still frozen at the same place: no duplicate event.
        st = drive.frozen_event_update(st, True, (10.1, 10.0))
        self.assertEqual((st['events'], st['unresolved']), (1, 1))
        self.assertFalse(st['new_event'])
        # Car moved: event resolved.
        st = drive.frozen_event_update(st, False, (20.0, 10.0))
        self.assertEqual(st['unresolved'], 0)
        self.assertIsNone(st['pose'])
        # A later freeze is a new event.
        st = drive.frozen_event_update(st, True, (30.0, 30.0))
        self.assertEqual((st['events'], st['unresolved']), (2, 1))

    def _replay_duties_invariants(self, csv_path):
        """Replay archived telemetry through the pure duties decision.

        Asserts properties that must hold for every input (not just
        range bounds): bounded outputs, throttle/brake mutual exclusion,
        the low-rpm anti-stall override, and determinism.
        """
        import csv
        with csv_path.open(newline='') as fh:
            rows = list(csv.DictReader(fh))
        self.assertGreater(len(rows), 100)
        checked = 0
        for i, row in enumerate(rows):
            if i % 5:
                continue
            phase = row['phase']
            speed = float(row['speed'])
            cap = float(row['cap'])
            cmd = float(row['cmd'])
            gear = int(row['gear'])
            rpm = float(row['rpm'])
            duties = drive.decide_phase_duties(phase, speed, cap, cmd, gear, rpm)
            for key in ('thr', 'brk', 'clu'):
                self.assertGreaterEqual(duties[key], 0.0, (i, key))
                self.assertLessEqual(duties[key], 1.0, (i, key))
            # Throttle and brake never overlap: the anti-stall override
            # zeroes brake after any phase sets it.
            self.assertFalse(duties['thr'] > 0 and duties['brk'] > 0,
                             (i, duties))
            # Low-rpm anti-stall override is unconditional.
            if gear >= 1 and rpm < 1300:
                self.assertEqual(duties['clu'], 0.9, (i, duties))
                self.assertGreaterEqual(duties['thr'], 0.6, (i, duties))
            # Pure function: identical inputs must give identical outputs.
            self.assertEqual(
                duties,
                drive.decide_phase_duties(phase, speed, cap, cmd, gear, rpm),
                i)
            checked += 1
        self.assertGreater(checked, 20)

    def test_log_row_records_intended_duties(self):
        sample = {'gear': 4, 'rpm': 4000, 'speed': 29.0, 'pos': (1.0, 2.0, 3.0),
                  'yaw': 10.0, 'steer': 0.1, 'thr': 0.0, 'brk': 0.0, 'clutch': 0.81}
        row = drive.format_telemetry_log_row(
            1.0, sample, 'main', 0.1, -2.0, 26.0, intended=(0.0, 0.6, 0.0))
        self.assertTrue(row.endswith(',0.00,0.60,0.00\n'), row)
        self.assertEqual(len(row.strip().split(',')), 20)
        # Legacy shape is preserved when intent is not supplied (archived
        # E1/E4 CSVs and their replays keep the 17-column format).
        legacy = drive.format_telemetry_log_row(
            1.0, sample, 'main', 0.1, -2.0, 26.0)
        self.assertEqual(len(legacy.strip().split(',')), 17)
        self.assertTrue(drive.TELEMETRY_CSV_HEADER.rstrip().endswith(
            'it_thr,it_brk,it_clu'))

    def test_e1_archived_telemetry_replays_through_duties(self):
        csv_path = (Path(__file__).resolve().parents[1].parent / 'gtr2-project-archive' /
                    'runtime-evidence/playability-e1-stock-full-lap-20261218/drive.csv')
        if not csv_path.is_file():
            self.skipTest('archived E1 telemetry not present')
        self._replay_duties_invariants(csv_path)

    def test_e4_archived_telemetry_replays_through_duties(self):
        csv_path = (Path(__file__).resolve().parents[1].parent / 'gtr2-project-archive' /
                    'runtime-evidence/playability-e4-converted-bmw-stock-anderstorp-20261218'
                    '/attempt1_pass/drive.csv')
        if not csv_path.is_file():
            self.skipTest('archived E4 telemetry not present')
        self._replay_duties_invariants(csv_path)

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
