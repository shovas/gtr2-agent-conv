"""Quick-tier tests for N41/PLAY-1 Phase 1a runtime harness hardening."""
import inspect
import math
import os
import tempfile
import unittest
from pathlib import Path

import gtr2_drive_linux as gd
import gtr2_x11_nav as nav


def _sample(**overrides):
    sample = {
        'lap': 0, 'pos': (0.0, 0.0, 0.0), 'speed': 0.0, 'yaw': 0.0,
        'gear': 0, 'rpm': 1850.0, 'thr': 0.0, 'brk': 0.0,
        'steer': 0.0, 'clutch': 0.0,
    }
    sample.update(overrides)
    return sample


class ControllerHardenTest(unittest.TestCase):
    def test_cell4b_low_speed_saturated_steering_does_not_deadlock(self):
        d = gd.decide_phase_duties('main', speed=0.28, cap=31.19,
                                   cmd=-0.99, gear=1, rpm=1859.0)
        self.assertGreaterEqual(d['thr'], 0.30)
        self.assertGreaterEqual(d['clu'], 0.25)
        self.assertLess(d['clu'], 0.5)
        self.assertEqual(d['brk'], 0.0)

    def test_high_speed_saturated_steering_protection_preserved(self):
        d = gd.decide_phase_duties('main', speed=22.23, cap=31.2,
                                   cmd=-1.00, gear=4, rpm=2925.0)
        self.assertEqual(d['thr'], 0.0)
        self.assertGreaterEqual(d['clu'], 0.5)
        self.assertEqual(d['brk'], 0.0)

    def test_phase_duties_pit_box_main_existing_behavior(self):
        box = gd.decide_phase_duties('box', speed=0.9, cap=1.8,
                                     cmd=0.84, gear=1, rpm=1774.0)
        self.assertAlmostEqual(box['thr'], 0.30)
        self.assertGreaterEqual(box['clu'], 0.30)
        pit = gd.decide_phase_duties('pit', speed=6.0, cap=8.0,
                                     cmd=0.10, gear=1, rpm=2500.0)
        self.assertAlmostEqual(pit['thr'], 0.6)
        main = gd.decide_phase_duties('main', speed=20.0, cap=32.0,
                                      cmd=0.10, gear=4, rpm=4000.0)
        self.assertAlmostEqual(main['thr'], 0.85)
        braking = gd.decide_phase_duties('main', speed=33.0, cap=31.0,
                                         cmd=0.0, gear=5, rpm=5000.0)
        self.assertAlmostEqual(braking['brk'], 0.6)

    def test_anti_stall_behavior_preserved(self):
        d = gd.decide_phase_duties('main', speed=2.0, cap=31.0,
                                   cmd=0.1, gear=1, rpm=900.0)
        self.assertEqual(d['clu'], 0.9)
        self.assertGreaterEqual(d['thr'], 0.6)
        self.assertEqual(d['brk'], 0.0)

    def test_unstick_recovery_is_progress_aware_and_bounded(self):
        first = gd.plan_unstick_recovery(0, (123.0, -279.0), None,
                                         146, None, -0.99)
        self.assertFalse(first['abort'])
        self.assertGreaterEqual(first['reverse_seconds'], 2.0)
        self.assertEqual(first['steer'], 0.0)
        no_progress = gd.plan_unstick_recovery(
            1, (123.1, -278.9), (123.0, -279.0), 146, 146, -0.99)
        self.assertTrue(no_progress['abort'])
        self.assertEqual(no_progress['reason'],
                         'no_progress_after_unstick')
        progressed = gd.plan_unstick_recovery(
            1, (110.0, -285.0), (123.0, -279.0), 141, 146, -0.99)
        self.assertFalse(progressed['abort'])
        self.assertGreater(progressed['reverse_seconds'], 2.0)
        self.assertNotEqual(progressed['steer'], 0.0)
        self.assertFalse(gd.unstick_limit_exhausted(4.1, 2))
        self.assertFalse(gd.unstick_limit_exhausted(3.9, 3))
        self.assertTrue(gd.unstick_limit_exhausted(4.1, 3))


class TelemetryValidationTest(unittest.TestCase):
    def test_stationary_pit_and_normal_motion_are_valid(self):
        stationary_prev = _sample(pos=(10.0, 0.0, 20.0), speed=0.0)
        stationary = _sample(pos=(10.0, 0.0, 20.0), speed=0.0)
        self.assertEqual(
            gd.telemetry_sanity_problems(stationary, prev=stationary_prev,
                                         dt=2.0), [])
        prev = _sample(pos=(0.0, 0.0, 0.0), speed=10.0, gear=2, rpm=3500.0)
        cur = _sample(pos=(20.0, 0.0, 0.0), speed=10.0, gear=2, rpm=3500.0)
        self.assertEqual(
            gd.telemetry_sanity_problems(cur, prev=prev, dt=2.0), [])
        # High-rate polling can straddle a ~0.1 s game telemetry update:
        # a small position advance in 0.02 s wall dt is legitimate (E1-2
        # validator false-positive regression: implied=25.4 at speed 7.1).
        jitter_prev = _sample(pos=(-396.6, 0.0, -22.0), speed=7.1)
        jitter = _sample(pos=(-396.1, 0.0, -22.0), speed=7.1)
        self.assertEqual(
            gd.telemetry_sanity_problems(jitter, prev=jitter_prev, dt=0.02),
            [])
        # A true multi-metre teleport at low speed is still rejected.
        teleport = _sample(pos=(20.0, 0.0, 20.0), speed=7.1)
        self.assertTrue(
            gd.telemetry_sanity_problems(teleport, prev=jitter_prev,
                                         dt=0.02))

    def test_rolling_window_frozen_detection_at_20hz_and_normal_cases(self):
        import csv
        # 20 Hz frozen position at speed ~27 -> reject after consecutive windows
        validator = gd.TelemetryWindowValidator()
        problems = []
        for i in range(100):
            t = i * 0.05
            s = _sample(pos=(123.0, 0.0, -278.0), speed=27.28,
                        gear=3, rpm=3920.0)
            problems.extend(validator.check(s, t))
        self.assertTrue(any('frozen_position_while_moving_window' in p
                            for p in problems), problems)
        # Normal 20 Hz motion passes
        validator = gd.TelemetryWindowValidator()
        problems = []
        for i in range(100):
            t = i * 0.05
            s = _sample(pos=(i * 0.05 * 12.0, 0.0, 0.0), speed=12.0,
                        gear=3, rpm=4000.0)
            problems.extend(validator.check(s, t))
        self.assertEqual(problems, [])
        # 20 Hz wall reads over ~0.1 s game snapshots (7 m/s pit and 30 m/s
        # main) must pass; brief identical-position holds shorter than one
        # game-frame interval must not be flagged.
        for speed in (7.1, 30.0):
            validator = gd.TelemetryWindowValidator()
            problems = []
            for i in range(120):
                t = i * 0.05
                snapshot_t = int(t / 0.1) * 0.1
                pos_x = snapshot_t * speed
                # simulate a single 0.09 s hold inside normal motion
                if 2.0 <= t < 2.09:
                    pos_x = 1.9 * speed
                s = _sample(pos=(pos_x, 0.0, 0.0), speed=speed,
                            gear=3, rpm=3500.0)
                problems.extend(validator.check(s, t))
            self.assertEqual(problems, [], speed)
        # Slower (~1 Hz) position-update cadence still passes (no false freeze)
        validator = gd.TelemetryWindowValidator()
        problems = []
        for i in range(120):
            t = i * 0.05
            step = int(t)  # position updates only once per second
            s = _sample(pos=(step * 8.0, 0.0, 0.0), speed=8.0,
                        gear=2, rpm=3000.0)
            problems.extend(validator.check(s, t))
        self.assertEqual(problems, [])
        # Legitimate stationary stop (frozen position, speed 0) passes
        validator = gd.TelemetryWindowValidator()
        problems = []
        for i in range(100):
            t = i * 0.05
            s = _sample(pos=(10.0, 0.0, 20.0), speed=0.0)
            problems.extend(validator.check(s, t))
        self.assertEqual(problems, [])
        # Replay archived E1 lap telemetry rows: no false positives
        e1_csv = (Path(__file__).resolve().parents[2] /
                  'gtr2-project-archive/runtime-evidence/'
                  'playability-e1-stock-full-lap-20261218/drive.csv')
        if e1_csv.is_file():
            with open(e1_csv) as fh:
                rows = list(csv.DictReader(fh))
            validator = gd.TelemetryWindowValidator()
            problems = []
            prev = None; prev_t = None
            for r in rows:
                t = float(r['t'])
                s = _sample(pos=(float(r['x']), 0.0, float(r['z'])),
                            speed=float(r['speed']), gear=int(r['gear']),
                            rpm=float(r['rpm']), thr=float(r['thr']),
                            brk=float(r['brk']), steer=float(r['steer']),
                            clutch=float(r['clutch']))
                problems.extend(gd.telemetry_sanity_problems(
                    s, prev=prev, dt=(t - prev_t) if prev_t is not None else None))
                problems.extend(validator.check(s, t))
                prev = s; prev_t = t
            self.assertEqual(problems, [])

    def test_cell4_runaway_sequence_is_rejected(self):
        prev = _sample(pos=(2.4, 0.0, -436.7), speed=6.84,
                       gear=1, rpm=1840.0)
        frozen_fast = _sample(pos=(2.5, 0.0, -431.8), speed=27.28,
                              gear=3, rpm=1862.0)
        problems = gd.telemetry_sanity_problems(
            frozen_fast, prev=prev, dt=2.0)
        self.assertTrue(any(p.startswith('frozen_position_while_moving')
                            for p in problems), problems)
        runaway = _sample(pos=(2.6, 0.0, -414.7), speed=197.44,
                          gear=4, rpm=1863.0)
        problems = gd.telemetry_sanity_problems(runaway)
        self.assertTrue(any(p.startswith('speed_out_of_range')
                            for p in problems), problems)
        nan_sample = _sample(pos=(float('nan'), 0.0, 0.0), speed=10.0)
        self.assertIn('non_finite_values',
                      gd.telemetry_sanity_problems(nan_sample))

    def test_telemetry_mapping_resolver_named_ambiguous_and_unique(self):
        data = bytearray(40960)
        data[12:12 + len(b'Ferrari 360 Modena')] = b'Ferrari 360 Modena'
        maps = (
            '00400000-0040a000 rw-p 00000000 00:00 0\n'
            '007230000-00723a000 rw-s 00000000 00:01 123 memfd:gtr2\n'
        )
        def read_fn(base, size):
            return bytes(data) if base == 0x7230000 else bytes(40960)
        res = gd.resolve_telemetry_mapping(None, maps, read_fn=read_fn)
        self.assertEqual(res['selection'], 'keyword_name')
        self.assertEqual(res['base'], 0x7230000)
        self.assertEqual(res['name'], 'Ferrari 360 Modena')
        # Two unnamed/printable candidates with no keywords -> ambiguous.
        unknown_data = bytearray(40960)
        unknown_data[12:17] = b'other'
        maps2 = (
            '01000000-0100a000 rw-s 00000000 00:01 1 a\n'
            '02000000-0200a000 rw-s 00000000 00:01 2 b\n'
        )
        res2 = gd.resolve_telemetry_mapping(
            None, maps2, read_fn=lambda base, size: bytes(unknown_data),
            keywords=(b'Ferrari',))
        self.assertIsNone(res2['base'])
        self.assertEqual(res2['selection'], 'ambiguous')
        # Two same-keyword mappings must be ambiguous; expected_name can
        # disambiguate the exact one on re-resolution.
        maps3 = (
            '01000000-0100a000 rw-s 00000000 00:01 1 a\n'
            '02000000-0200a000 rw-s 00000000 00:01 2 b\n'
        )
        def read_two(base, size):
            d = bytearray(40960)
            name = (b'Ferrari 360 Modena' if base == 0x01000000
                    else b'Ferrari F430')
            d[12:12 + len(name)] = name
            return bytes(d)
        res3 = gd.resolve_telemetry_mapping(None, maps3, read_fn=read_two)
        self.assertIsNone(res3['base'])
        self.assertEqual(res3['selection'], 'ambiguous')
        res4 = gd.resolve_telemetry_mapping(
            None, maps3, read_fn=read_two,
            expected_name='Ferrari 360 Modena')
        self.assertIsNotNone(res4['base'])
        self.assertEqual(res4['selection'], 'expected_name')
        self.assertEqual(res4['base'], 0x01000000)


class PlrProfileHelperTest(unittest.TestCase):
    FIXTURE = (
        'Track File="GAMEDATA\\LOCATIONS\\VeloparkStockCar\\VeloparkStockCar.trk"\n'
        'Track Description="Velopark"\n'
        'AI Database File="GAMEDATA\\LOCATIONS\\VeloparkStockCar\\VeloparkStockCar.AIW"\n'
        'Vehicle File="GAMEDATA\\TEAMS\\BMW 320SI 2008\\1\\00001_08_BMW_TEAM_UK.CAR"\n'
        'Reserved Vehicle File="GAMEDATA\\TEAMS\\BMW 320SI 2008\\1\\00001_08_BMW_TEAM_UK.CAR"\n'
        'No AI Control="1"\n'
        'Auto Clutch="0"\n'
        'Shift Mode="0"\n'
        'Basic Controls="2"\n'
        'Mouse Steering="1"\n'
        'Mouse Throttle="1"\n'
        'Control - Shift Up="(0, 34)"\n'
        'Control - Shift Down="(0, 36)"\n'
        'Control - First Gear="(0, 33)"\n'
        'Control - Clutch In="(0, 16)"\n'
        'Control - Ignition="(0, 17)"\n'
        'Control - Starter="(0, 31)"\n'
        'Control - Toggle AI Control="(0, 23)"\n'
    )

    def test_build_scratch_plr_backup_diff_and_validation(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get('TMPDIR') or '/tmp') as td:
            src = Path(td) / 'orig.PLR'
            src.write_text(self.FIXTURE, encoding='latin1')
            dst = Path(td) / 'scratch.PLR'
            backup = Path(td) / 'orig.PLR.bak'
            car = ('GAMEDATA\\TEAMS\\NGT\\FERRARI 360 TEAMS\\JMB RACING\\'
                   '03052_NGT_FERRARI_360.CAR')
            info = gd.build_scratch_plr(
                src, dst,
                track='GAMEDATA\\LOCATIONS\\Anderstorp\\3ANDERSTORP.trk',
                aiw='GAMEDATA\\LOCATIONS\\Anderstorp\\3Anderstorp.AIW',
                car=car,
                preset=gd.historical_plr_preset(),
                backup_path=backup)
            self.assertEqual(src.read_text(encoding='latin1'), self.FIXTURE)
            self.assertEqual(backup.read_text(encoding='latin1'), self.FIXTURE)
            self.assertEqual(info['changed_lines'], 6)
            self.assertEqual(
                gd.validate_plr_profile(
                    dst,
                    aiw_path='Anderstorp/3Anderstorp.AIW',
                    expected_car=car,
                    expected_preset=gd.historical_plr_preset()), [])
            # Wrong layout vs --aiw must be reported with layout: prefix.
            wrong = gd.validate_plr_profile(
                src, aiw_path='Anderstorp/3Anderstorp.AIW',
                expected_preset=gd.historical_plr_preset())
            self.assertTrue(any(p.startswith('layout:') for p in wrong))
            self.assertTrue(any(p.startswith('preset:') for p in wrong))

    def test_archived_e1_plr_fixture_if_present(self):
        e1 = (Path(__file__).resolve().parents[2] / 'gtr2-project-archive' /
              'runtime-evidence/playability-e1-stock-full-lap-20261218/'
              'Shovas.PLR.e1')
        if not e1.is_file():
            self.skipTest('archived E1 PLR fixture not present')
        problems = gd.validate_plr_profile(
            e1,
            aiw_path='Anderstorp/3Anderstorp.AIW',
            expected_car=('GAMEDATA\\TEAMS\\NGT\\FERRARI 360 TEAMS\\JMB RACING\\'
                          '03052_NGT_FERRARI_360.CAR'),
            expected_preset=gd.historical_plr_preset(),
            expected_sha256='c4ecbbc975e3d4581c7b6c052d5d3650840b7cfe8b63f21a2ed35d963425ce44')
        self.assertEqual(problems, [])
        wrong_hash = gd.validate_plr_profile(
            e1, expected_sha256='0' * 64)
        self.assertTrue(any(p.startswith('hash:') for p in wrong_hash))


class InputHoldTest(unittest.TestCase):
    def test_send_key_supports_long_hold_and_logs_keycode(self):
        sig = inspect.signature(nav.send_key)
        self.assertIn('hold', sig.parameters)
        self.assertGreaterEqual(sig.parameters['hold'].default, 0.3)
        self.assertGreaterEqual(nav.KEY_HOLD, 0.3)
        src = inspect.getsource(nav.send_key)
        self.assertIn('keycode=', src)
        self.assertIn('hold=', src)
        self.assertIn('XSetInputFocus(d,top', src)
        self.assertIn('focus=top:', src)


if __name__ == '__main__':
    unittest.main()
