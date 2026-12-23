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

    def test_pit_merge_low_speed_escape_and_high_speed_cut(self):
        pit_escape = gd.decide_phase_duties(
            'pit', speed=0.4, cap=8.0, cmd=0.98, gear=1, rpm=1850.0)
        self.assertGreaterEqual(pit_escape['thr'], 0.35)
        self.assertGreaterEqual(pit_escape['clu'], 0.35)
        self.assertEqual(pit_escape['brk'], 0.0)
        pit_fast = gd.decide_phase_duties(
            'pit', speed=6.0, cap=8.0, cmd=0.90, gear=1, rpm=2500.0)
        self.assertEqual(pit_fast['thr'], 0.0)
        self.assertGreaterEqual(pit_fast['clu'], 0.55)
        merge_slow = gd.decide_phase_duties(
            'merge', speed=0.5, cap=2.6, cmd=0.90, gear=1, rpm=1800.0)
        self.assertGreaterEqual(merge_slow['thr'], 0.30)
        self.assertGreaterEqual(merge_slow['clu'], 0.30)
        self.assertEqual(merge_slow['brk'], 0.0)
        # Main low-speed escape and high-speed cut remain intact.
        main_slow = gd.decide_phase_duties(
            'main', speed=0.5, cap=31.0, cmd=0.99, gear=1, rpm=1850.0)
        self.assertGreaterEqual(main_slow['thr'], 0.35)
        self.assertGreaterEqual(main_slow['clu'], 0.35)

    def test_corridor_state_velopark_narrow_turn_and_e1_e4_margins(self):
        # Velopark wp253/254-like narrow turn: lat beyond left half-width.
        w253 = gd.corridor_state('pit', 1.811, 1.111, 3.80)
        self.assertTrue(w253['off_lane'])
        self.assertAlmostEqual(w253['excess'], 3.80 - 1.811, places=2)
        failure = gd.off_track_corridor_failure(
            'pit', 253, -1.25, -436.92, 3.80, 1.811, 1.111)
        self.assertIsNotNone(failure)
        self.assertTrue(failure.startswith(
            'FAILURE reason=off_track_corridor'))
        self.assertIn('k=253', failure)
        self.assertTrue(gd.corridor_state(
            'pit', 1.962, 1.013, 4.79)['off_lane'])
        self.assertFalse(gd.corridor_state(
            'pit', 8.524, 4.748, 2.51)['off_lane'])
        # E1/E4 archived max edge-excess rows stay below failure margins:
        # pit right width 1.88 lat -3.20 (excess 1.32 < 1.5), main left width
        # 5.45 lat +7.33 (excess 1.88 < 2.0), box spawn off-centerline ignored.
        self.assertFalse(gd.corridor_state('pit', 3.72, 1.88, -3.20)['off_lane'])
        # 2026-12-18 E1 attempt4 live stock pit transient at wp149: lat -3.51 m,
        # right half-width 1.875 m, excess 1.635 m; wide asymmetric pit lane
        # uses width-aware margin 2.5m so valid stock driving does not false
        # positive as off_track_corridor.
        e1_live = gd.corridor_state('pit', 3.717, 1.875, -3.51)
        self.assertFalse(e1_live['off_lane'])
        self.assertAlmostEqual(e1_live['margin'], 2.5, places=2)
        self.assertAlmostEqual(e1_live['excess'], 3.51 - 1.875, places=2)
        self.assertIsNone(gd.off_track_corridor_failure(
            'pit', 149, -628.4, -1.4, -3.51, 3.717, 1.875))
        # Same pose under the old fixed 1.5m 2026-12-18 margin would have failed;
        # genuine wide excursion beyond the redesigned 2.5m margin still does.
        self.assertTrue(gd.corridor_state(
            'pit', 3.717, 1.875, -3.51, margin=1.5)['off_lane'])
        self.assertTrue(gd.corridor_state(
            'pit', 3.717, 1.875, -4.45)['off_lane'])
        # Mirror narrow-side stock curve also tolerates the equivalent
        # transient on the left edge of a wide pit lane.
        self.assertFalse(gd.corridor_state(
            'pit', 1.875, 3.717, 3.51)['off_lane'])
        # Narrow Velopark turn keeps tight 1.5m margin and still triggers.
        self.assertAlmostEqual(w253['margin'], 1.5, places=2)
        self.assertTrue(w253['off_lane'])
        w254_failure = gd.off_track_corridor_failure(
            'pit', 254, 2.29, -436.91, 4.79, 1.962, 1.013)
        self.assertIsNotNone(w254_failure)
        self.assertTrue(w254_failure.startswith(
            'FAILURE reason=off_track_corridor'))
        self.assertIn('k=254', w254_failure)
        self.assertFalse(gd.corridor_state('main', 5.45, 6.33, 7.33)['off_lane'])
        box = gd.corridor_state('box', 7.58, 2.61, 12.03)
        self.assertFalse(box['enabled'])
        self.assertFalse(box['off_lane'])
        # Counter-steer only when command is neutral/steering AWAY from
        # centerline; sign of return command matches sign of lat
        # (Track.yaw_of/Track.lateral kinematics). Already-correct commands
        # are left untouched.
        self.assertAlmostEqual(
            gd.corridor_steering_command(1.0, 4.79, 1.96, True), 1.0, places=2)
        self.assertAlmostEqual(
            gd.corridor_steering_command(-0.58, 3.80, 1.81, True),
            0.42, places=2)
        self.assertAlmostEqual(
            gd.corridor_steering_command(0.8, 0.1, 4.0, False), 0.8, places=2)

    def test_off_lane_debounce_and_live_rate_corridor_profiles(self):
        # Temporal debounce: one/few off-lane reads or under 0.35s must not
        # abort; 20 Hz sustained off-lane (and >=3 reads) must.
        self.assertAlmostEqual(gd.CORRIDOR_OFF_LANE_DEBOUNCE, 0.35)
        self.assertEqual(gd.CORRIDOR_OFF_LANE_MIN_READS, 3)
        deb = gd.OffLaneDebouncer()
        self.assertFalse(deb.check(True, 0.0))
        self.assertFalse(deb.check(True, 0.05))
        self.assertFalse(deb.check(True, 0.10))
        self.assertTrue(deb.check(True, 0.35))
        deb.reset()
        self.assertFalse(deb.check(True, 1.0))   # single-sample spike
        self.assertFalse(deb.check(False, 1.05))  # on-lane resets state
        self.assertFalse(deb.check(True, 1.10))
        self.assertFalse(deb.check(True, 1.50))  # duration ok, reads 2 < 3
        self.assertTrue(deb.check(True, 1.55))   # reads 3, duration 0.45s
        slow = gd.OffLaneDebouncer()
        self.assertFalse(slow.check(True, 0.0))
        self.assertFalse(slow.check(True, 1.0))  # 2 reads only
        self.assertTrue(slow.check(True, 2.0))   # 3 reads + >=0.35s

        # 20 Hz live-rate synthetic stock Anderstorp pit-exit profile through
        # k147-149 (actual AIW widths) reaching E1-3/E1-4 lateral -3.51 m:
        # width-aware pit margin 2.5m yields zero off-lane failures.
        deb = gd.OffLaneDebouncer()
        max_excess = -99.0
        for i in range(60):
            frac = i / 59.0
            if frac < 0.35:
                k, left, right = 147, 3.04, 2.82
                lat = -0.67 - 1.08 * (frac / 0.35)
            elif frac < 0.70:
                k, left, right = 148, 2.82, 2.35
                lat = -1.75 - 1.40 * ((frac - 0.35) / 0.35)
            else:
                k, left, right = 149, 3.717, 1.875
                lat = -3.15 - 0.36 * ((frac - 0.70) / 0.30)
            st = gd.corridor_state('pit', left, right, lat)
            max_excess = max(max_excess, st['excess'])
            self.assertFalse(st['off_lane'], (k, lat, st))
            self.assertIsNone(gd.off_track_corridor_failure(
                'pit', k, -628.4 - (150 - k) * 2.4, -1.4, lat, left, right))
            self.assertFalse(deb.check(st['off_lane'], i * 0.05))
        self.assertGreaterEqual(max_excess, 1.6)

        # Normal main-curve edge lines (E1-3/E4 archived max excess 1.88 on
        # 5.45/6.33m half-widths) remain inside the 2.0m main margin.
        for left, right, lat in ((5.45, 6.33, 7.33),
                                 (6.33, 5.45, -7.33)):
            st = gd.corridor_state('main', left, right, lat)
            self.assertFalse(st['off_lane'])
            self.assertAlmostEqual(st['margin'], 2.0, places=2)
            self.assertIsNone(gd.off_track_corridor_failure(
                'main', 748, 0.0, 0.0, lat, left, right))

        # E5 Velopark off-lane (wp253/254 narrow turn) still emits the
        # structured failure immediately and after 20 Hz sustained debounce.
        deb = gd.OffLaneDebouncer()
        triggered_at = None
        for i in range(20):
            st = gd.corridor_state('pit', 1.962, 1.013, 4.79)
            self.assertTrue(st['off_lane'])
            self.assertAlmostEqual(st['margin'], 1.5, places=2)
            fail = gd.off_track_corridor_failure(
                'pit', 254, 2.29, -436.91, 4.79, 1.962, 1.013)
            self.assertTrue(fail.startswith(
                'FAILURE reason=off_track_corridor'))
            self.assertIn('k=254', fail)
            if deb.check(st['off_lane'], i * 0.05):
                triggered_at = i * 0.05
                break
        self.assertIsNotNone(triggered_at)
        self.assertGreaterEqual(triggered_at, 0.35)
        self.assertLess(triggered_at, 0.6)

    def test_synthetic_narrow_90deg_corner_lookahead_and_cap(self):
        from types import SimpleNamespace
        pts = [(-11.0, -418.0), (-11.0, -423.0), (-10.0, -428.0),
               (-7.0, -432.0), (-2.0, -435.0), (3.0, -436.0),
               (8.0, -436.0)]
        widths = [(11.0, 6.0), (9.7, 5.4), (8.5, 4.7), (4.0, 3.0),
                  (2.9, 4.0), (1.8, 1.1), (1.9, 1.0)]
        wps = []
        for i, (x, z) in enumerate(pts):
            nx, nz = pts[i + 1] if i + 1 < len(pts) else pts[i - 1]
            if i + 1 >= len(pts):
                nx, nz = pts[i][0] - pts[i - 1][0] + x, pts[i][1] - pts[i - 1][1] + z
            dx, dz = nx - x, nz - z
            dd = math.hypot(dx, dz) or 1.0
            left, right = widths[i]
            wps.append(SimpleNamespace(
                x=x, z=z, hx=dx / dd, hz=dz / dd, left=left, right=right))
        curv = gd.path_curvature_ahead(wps, 2, 14.0)
        self.assertGreater(curv, gd.TIGHT_TURN_CURVATURE)
        mw = gd.path_min_width_ahead(wps, 2, 14.0, 'left')
        self.assertLess(mw, 2.0)
        old_look = 8.0 + 1.2 * 6.65
        look = gd.narrow_path_lookahead('pit', 6.65, curv, mw)
        self.assertLess(look, old_look)
        self.assertGreaterEqual(look, 3.0)
        cap = gd.pit_corner_speed_cap(8.0, curv, mw)
        self.assertLess(cap, 8.0)
        self.assertGreaterEqual(cap, 3.0)
        # E1/E4 archived pit max curvature 0.051 is below tight threshold:
        # lookahead/cap unchanged (no silent global gain/cap tuning).
        self.assertEqual(gd.pit_corner_speed_cap(8.0, 0.051, 1.88), 8.0)
        self.assertAlmostEqual(
            gd.narrow_path_lookahead('pit', 6.2, 0.051, 1.88),
            8.0 + 1.2 * 6.2)
        self.assertEqual(
            gd.narrow_path_lookahead('main', 20.0, 0.2, 1.0),
            8.0 + 1.2 * 20.0)

    def test_unstick_recovery_is_progress_aware_and_bounded(self):
        first = gd.plan_unstick_recovery(0, (123.0, -279.0), None,
                                         146, None, -0.99)
        self.assertFalse(first['abort'])
        self.assertGreaterEqual(first['reverse_seconds'], 3.0)
        self.assertEqual(first['steer'], 0.0)
        # One varied retry is allowed before aborting.
        retry = gd.plan_unstick_recovery(
            1, (123.1, -278.9), (123.0, -279.0), 146, 146, -0.99)
        self.assertFalse(retry['abort'])
        self.assertNotEqual(retry['steer'], 0.0)
        no_progress = gd.plan_unstick_recovery(
            2, (123.1, -278.9), (123.0, -279.0), 146, 146, -0.99)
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
            surface = gd.TelemetrySurfaceValidator()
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
                problems.extend(surface.check(s, t))
                prev = s; prev_t = t
            self.assertEqual(problems, [])
        e4_csv = (Path(__file__).resolve().parents[2] /
                  'gtr2-project-archive/runtime-evidence/'
                  'playability-e4-converted-bmw-stock-anderstorp-20261218/'
                  'attempt1_pass/drive.csv')
        if e4_csv.is_file():
            with open(e4_csv) as fh:
                rows = list(csv.DictReader(fh))
            surface = gd.TelemetrySurfaceValidator()
            problems = []
            for r in rows:
                t = float(r['t'])
                s = _sample(pos=(float(r['x']), 0.0, float(r['z'])),
                            speed=float(r['speed']), gear=int(r['gear']),
                            rpm=float(r['rpm']))
                problems.extend(surface.check(s, t))
            self.assertEqual(problems, [])

    def test_archived_e1_e4_corridor_replay_no_false_offlane_if_present(self):
        import csv
        import tmp_paths
        aiw = (tmp_paths.opencode_dir() / 'gtr2_standalone_sandbox' /
               'GameData/Locations/Anderstorp/3Anderstorp.AIW')
        if not aiw.is_file():
            self.skipTest('sandbox stock Anderstorp AIW not present')
        tr = gd.Track(str(aiw))
        cases = [
            (Path(__file__).resolve().parents[2] / 'gtr2-project-archive' /
             'runtime-evidence/playability-e1-hardened-regression-20261218/'
             'attempt3_pass/drive.csv'),
            (Path(__file__).resolve().parents[2] / 'gtr2-project-archive' /
             'runtime-evidence/playability-e1-stock-regression-attempt4-20261218/'
             'drive.csv'),
            (Path(__file__).resolve().parents[2] / 'gtr2-project-archive' /
             'runtime-evidence/playability-e4-converted-bmw-stock-anderstorp-20261218/'
             'attempt1_pass/drive.csv'),
        ]
        for csv_path in cases:
            if not csv_path.is_file():
                continue
            with open(csv_path) as fh:
                rows = list(csv.DictReader(fh))
            pit_k = tr.nearest(tr.pit, float(rows[0]['x']),
                               float(rows[0]['z']))
            main_k = tr.nearest(tr.main, float(rows[0]['x']),
                                float(rows[0]['z']))
            for r in rows:
                x, z = float(r['x']), float(r['z'])
                phase = r['phase']
                pit_k = tr.nearest(tr.pit, x, z, near=pit_k, window=80)
                main_k = tr.nearest(tr.main, x, z, near=main_k, window=80)
                chain = tr.pit if phase in ('box', 'merge', 'pit') else tr.main
                k = pit_k if phase in ('box', 'merge', 'pit') else main_k
                w = chain[k]
                lat = tr.lateral(w, x, z)
                self.assertIsNone(gd.off_track_corridor_failure(
                    phase, k, x, z, lat, w.left, w.right),
                    f'{csv_path.name} t={r["t"]} phase={phase} k={k}')

    def test_archived_e5_off_lane_replay_still_triggers_after_debounce(self):
        import csv
        import tmp_paths
        aiw = (tmp_paths.opencode_dir() / 'gtr2_standalone_sandbox' /
               'GameData/Locations/VeloparkStockCar/'
               'VeloparkStockCar.AIW')
        csv_path = (Path(__file__).resolve().parents[2] /
                    'gtr2-project-archive/runtime-evidence/'
                    'playability-e5-velopark-attempt4-20261218/drive.csv')
        if not aiw.is_file() or not csv_path.is_file():
            self.skipTest('Velopark AIW or E5 CSV not present')
        tr = gd.Track(str(aiw))
        with open(csv_path) as fh:
            rows = list(csv.DictReader(fh))
        pit_k = tr.nearest(tr.pit, float(rows[0]['x']), float(rows[0]['z']))
        deb = gd.OffLaneDebouncer()
        first_trigger = None
        for r in rows:
            x, z = float(r['x']), float(r['z'])
            phase = r['phase']
            if phase in ('box', 'merge', 'pit'):
                pit_k = tr.nearest(tr.pit, x, z, near=pit_k, window=80)
                w = tr.pit[pit_k]
                lat = tr.lateral(w, x, z)
                st = gd.corridor_state(phase, w.left, w.right, lat)
                if deb.check(st['off_lane'], float(r['t'])):
                    first_trigger = (r['t'], pit_k, round(lat, 2),
                                     round(st['excess'], 2))
                    fail = gd.off_track_corridor_failure(
                        phase, pit_k, x, z, lat, w.left, w.right)
                    self.assertTrue(fail.startswith(
                        'FAILURE reason=off_track_corridor'))
                    break
            else:
                deb.reset()
        self.assertIsNotNone(first_trigger)
        # Archived 2 s CSV rows reach 3 sustained off-lane reads by t=111.13
        # (wp253/254/255); continuous 20 Hz telemetry would abort ~0.35 s
        # after the first off-lane read around t=106.66.
        self.assertIn(first_trigger[1], (253, 254, 255))
        self.assertLessEqual(float(first_trigger[0]), 111.13)

    def test_off_surface_free_fall_detection_and_synthetic_controls(self):
        # Synthetic Velopark-like free-fall: horizontal ~2 m/s, vertical
        # gravity ~-9.8 m/s^2, 3D reported speed rises accordingly.
        vx = 2.0
        validator = gd.TelemetrySurfaceValidator()
        problems = []
        first_detect = None
        first_detect_speed = None
        for i in range(200):
            t = i * 0.05
            x = 2.0 + vx * t
            y = -4.9 * t * t
            vy = -9.8 * t
            s = _sample(pos=(x, y, -437.0),
                        speed=math.hypot(vx, vy),
                        gear=3, rpm=1850.0)
            found = validator.check(s, t)
            if found and first_detect is None:
                first_detect = t
                first_detect_speed = s['speed']
            problems.extend(found)
        self.assertTrue(problems)
        self.assertTrue(all(
            p.startswith('off_surface_free_fall') for p in problems))
        self.assertIsNotNone(first_detect)
        self.assertLess(first_detect, 8.0)  # triggers before speed > 100
        self.assertLess(first_detect_speed, 100.0)
        # Legitimate crest/bump/slope: horizontal travel dominates vertical.
        validator = gd.TelemetrySurfaceValidator()
        problems = []
        for i in range(200):
            t = i * 0.05
            x = 20.0 * t
            y = 0.4 * math.sin(3.0 * t) + 0.08 * x
            s = _sample(pos=(x, y, 0.0), speed=20.0, gear=3, rpm=4000.0)
            problems.extend(validator.check(s, t))
        self.assertEqual(problems, [])
        # Stationary start/pit states and slow pit creep remain valid.
        validator = gd.TelemetrySurfaceValidator()
        problems = []
        for i in range(120):
            t = i * 0.05
            problems.extend(validator.check(
                _sample(pos=(10.0, 0.3, 20.0), speed=0.0), t))
        self.assertEqual(problems, [])
        validator = gd.TelemetrySurfaceValidator()
        for i in range(200):
            t = i * 0.05
            problems.extend(validator.check(
                _sample(pos=(6.0 * t, 0.05 + 0.02 * math.sin(t), 20.0),
                        speed=6.0, gear=1, rpm=2400.0), t))
        self.assertEqual(problems, [])
        # Cell4 stale-map runaway: frozen xz/y with huge reported speed is
        # not vertical free-fall; sanity rejects it via frozen/speed range.
        validator = gd.TelemetrySurfaceValidator()
        problems = []
        for i in range(120):
            t = i * 0.05
            s = _sample(pos=(2.5, 0.0, -431.8),
                        speed=min(197.0, 20.0 + i * 0.5),
                        gear=4, rpm=1863.0)
            problems.extend(validator.check(s, t))
        self.assertEqual(problems, [])
        runaway = _sample(pos=(2.6, 0.0, -414.7), speed=197.44,
                          gear=4, rpm=1863.0)
        self.assertTrue(any(
            p.startswith('speed_out_of_range')
            for p in gd.telemetry_sanity_problems(runaway)))
        # Structured reason support preserves default telemetry_invalid.
        self.assertEqual(
            gd.TelemetryValidationError('x').reason, 'telemetry_invalid')
        self.assertEqual(
            gd.TelemetryValidationError(
                'off_surface_free_fall:x',
                reason='off_surface_free_fall').reason,
            'off_surface_free_fall')

    def test_csv_log_includes_y_and_vy_columns(self):
        import csv
        import io
        s = _sample(pos=(1.25, 0.75, -4.5), speed=7.5, gear=2,
                    rpm=3000.0, yaw=12.3, steer=0.1, thr=0.4,
                    brk=0.0, clutch=0.1, vy=-2.5)
        row = gd.format_telemetry_log_row(2.5, s, 'pit', 0.2, 0.5, 8.0)
        reader = csv.DictReader(io.StringIO(gd.TELEMETRY_CSV_HEADER + row))
        rows = list(reader)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['phase'], 'pit')
        self.assertAlmostEqual(float(rows[0]['y']), 0.75)
        self.assertAlmostEqual(float(rows[0]['vy']), -2.5)
        self.assertEqual(set(rows[0].keys()),
                         {'t', 'phase', 'gear', 'rpm', 'speed', 'x', 'z',
                          'yaw', 'steer', 'thr', 'brk', 'clutch', 'cmd',
                          'lat', 'cap', 'y', 'vy',
                          'it_thr', 'it_brk', 'it_clu'})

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

    def test_preset_confound_is_rejected(self):
        # 2026-12-21: a PLR with Basic Controls=2 / No AI Control=1 must not
        # pass preflight when the historical driving preset is required.
        with tempfile.TemporaryDirectory(
                dir=os.environ.get('TMPDIR') or '/tmp') as td:
            p = Path(td) / 'confound.PLR'
            p.write_text(self.FIXTURE, encoding='latin1')
            problems = gd.validate_plr_profile(
                p, expected_preset=gd.historical_plr_preset())
            self.assertTrue(any(x.startswith('preset:Basic Controls')
                                for x in problems), problems)
            self.assertTrue(any(x.startswith('preset:No AI Control')
                                for x in problems), problems)
            self.assertEqual(
                gd.validate_plr_profile(p, expected_preset=None), [])

    def test_plr_profile_summary_reports_driving_fields(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get('TMPDIR') or '/tmp') as td:
            p = Path(td) / 'confound.PLR'
            p.write_text(self.FIXTURE, encoding='latin1')
            summary = gd.plr_profile_summary(p)
            self.assertEqual(summary['Basic Controls'], '2')
            self.assertEqual(summary['No AI Control'], '1')
            self.assertIn('BMW', summary['Vehicle File'])
            self.assertIn('Velopark', summary['Track File'])
            self.assertIsNone(gd.plr_profile_summary(Path(td) / 'missing.PLR'))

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
