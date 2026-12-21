import os
"""Tests for the deterministic Quick/Normal/Full test-mode selection."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import run_tests  # noqa: E402


class TestModesTest(unittest.TestCase):
    def test_progressive_coverage(self):
        quick = set(run_tests.select("quick"))
        normal = set(run_tests.select("normal"))
        full = set(run_tests.select("full"))
        self.assertTrue(quick)
        self.assertTrue(quick <= normal <= full)
        self.assertEqual(run_tests.select("normal"), run_tests.QUICK + run_tests.NORMAL_EXTRA)

    def test_deterministic_order(self):
        for mode in ("quick", "normal", "full"):
            self.assertEqual(run_tests.select(mode), run_tests.select(mode))
        self.assertEqual(run_tests.select("full"), tuple(sorted(run_tests.select("full"))))

    def test_all_modules_exist(self):
        for name in run_tests.select("full"):
            self.assertTrue((ROOT / "tests" / f"{name}.py").is_file(), name)

    def test_priority_application(self):
        """Nice/ionice options apply without breaking the runner."""
        import os
        import subprocess

        run_tests.apply_priority(10, 3)
        self.assertGreaterEqual(os.nice(0), 10)
        ionice = subprocess.run(["ionice", "-p", str(os.getpid())],
                                capture_output=True, text=True)
        if ionice.returncode == 0 and ionice.stdout.strip():
            self.assertIn("idle", ionice.stdout.lower())

    def test_parallel_runs_match_serial(self):
        """Module-level parallelism preserves the aggregate test counts."""
        modules = ("test_bc6h_format", "test_bc7_format")
        serial = run_tests.run_suite(modules)
        parallel = run_tests.run_parallel(modules, 2)
        self.assertEqual(serial.testsRun, parallel.testsRun)
        self.assertEqual(len(serial.failures), len(parallel.failures))
        self.assertEqual(len(serial.errors), len(parallel.errors))
        self.assertEqual(len(serial.skipped), len(parallel.skipped))
        self.assertEqual(serial.wasSuccessful(), parallel.wasSuccessful())

    def test_sharding_preserves_counts(self):
        methods = run_tests._module_methods("test_corpus_deep2")
        self.assertGreater(len(methods), run_tests.SHARD_THRESHOLD)
        self.assertEqual(len(methods), len(set(methods)))
        module = run_tests._module_methods("test_bc6h_format")
        self.assertTrue(module)
        first = run_tests._run_shard("test_bc6h_format", module[:1], 0)
        second = run_tests._run_shard("test_bc6h_format", module[1:2], 1)
        merged = run_tests.AggregatedResult([first, second])
        self.assertEqual(merged.testsRun, 2)
        self.assertEqual(len(merged.parts), 1)
        self.assertTrue(merged.wasSuccessful())

    def test_timing_result_records_durations(self):
        import io
        import time as _time

        class _Dummy(unittest.TestCase):
            def test_slow(self):
                _time.sleep(0.01)

        runner = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0,
                                         resultclass=run_tests._TimingResult)
        result = runner.run(unittest.TestSuite([_Dummy("test_slow")]))
        self.assertIn("test_slow", " ".join(result.durations))
        self.assertGreater(sum(result.durations.values()), 0)

    def test_duration_cache_uses_ema(self):
        from unittest import mock

        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            path = Path(td) / "durations.json"
            with mock.patch.object(run_tests, "_TIMING_CACHE", path):
                run_tests._save_durations({"a": 10.0, "b": 2.0})
                self.assertEqual(run_tests._load_durations()["a"], 10.0)
                blended = run_tests._blend_durations(
                    {"a": 10.0}, {"a": 20.0})
                self.assertAlmostEqual(blended["a"], 14.0)

    def test_cost_based_shard_scheduling(self):
        durations = {"tests.big.Class.test_a": 5.0,
                     "tests.big.Class.test_b": 4.0,
                     "tests.big.Class.test_c": 1.0}
        methods = [("Class", "test_a"), ("Class", "test_b"),
                   ("Class", "test_c")]
        self.assertGreater(
            run_tests._task_weight("big", methods, durations),
            run_tests._task_weight("small", [("Class", "test_x")], {}))
        chunks = run_tests._balanced_chunks("big", methods, 2, durations)
        self.assertEqual(sum(len(chunk) for chunk in chunks), 3)
        self.assertLess(max(len(chunk) for chunk in chunks), 3)

    def test_default_jobs_tracks_physical_cores(self):
        jobs = run_tests.default_jobs()
        self.assertGreaterEqual(jobs, 1)
        import os
        logical = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") \
            else (os.cpu_count() or 1)
        self.assertLessEqual(jobs, logical)
        if (Path("/proc/cpuinfo").is_file()
                and hasattr(os, "sched_getaffinity")):
            self.assertEqual(jobs, max(1, run_tests._physical_cores()))

    def test_list_tiers(self):
        import io
        from contextlib import redirect_stdout
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = run_tests.main(["--list"])
        out = buf.getvalue()
        self.assertEqual(rc, 0)
        for mode in ("quick", "normal", "full"):
            self.assertIn(f"{mode}: {len(run_tests.select(mode))} modules", out)
        self.assertIn("full-only:", out)

    def test_list_count_uses_loader(self):
        import io
        from contextlib import redirect_stdout
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = run_tests.main(["--list", "--count"])
        out = buf.getvalue()
        self.assertEqual(rc, 0)
        for mode in ("quick", "normal", "full"):
            mods = run_tests.select(mode)
            cases, errors = run_tests._count_cases(mods)
            self.assertEqual(errors, [], f"{mode} load errors: {errors}")
            self.assertIn(f"{mode}: {len(mods)} modules, {cases} cases", out)
        self.assertIn("loader-authoritative", out)

    def test_tier_counts_match_docs(self):
        """Documented current tier counts must match loader discovery (2026-12-18)."""
        protocol = (ROOT / "docs" / "testing-protocol.md").read_text()
        mission = (ROOT / "docs" / "current-mission.md").read_text()
        quick = run_tests.select("quick")
        normal = run_tests.select("normal")
        full = run_tests.select("full")
        self.assertTrue(set(quick) <= set(normal) <= set(full))
        counts = {}
        for mode, mods in (("quick", quick), ("normal", normal), ("full", full)):
            cases, errors = run_tests._count_cases(mods)
            self.assertEqual(errors, [], f"{mode} load errors: {errors}")
            counts[mode] = (len(mods), cases)
        for mode, doc_text, label in (
            ("quick", protocol, "docs/testing-protocol.md"),
            ("normal", protocol, "docs/testing-protocol.md"),
            ("full", protocol, "docs/testing-protocol.md"),
            ("full", mission, "docs/current-mission.md §2.3"),
        ):
            mods_n, cases = counts[mode]
            needles = [
                f"{cases:,} tests in {mods_n} modules",
                f"{cases} tests in {mods_n} modules",
                f"{cases:,} ({mods_n} modules",
                f"{cases} ({mods_n} modules",
            ]
            self.assertTrue(
                any(n in doc_text for n in needles),
                f"stale {mode} count in {label}: expected one of {needles[:2]!r} "
                f"(loader-authoritative; update the current-count claim)")
        # Full module count also appears as "X modules" in mission table.
        self.assertIn(f"{counts['full'][0]} modules", mission,
            "stale full module count in docs/current-mission.md §2.3")


if __name__ == "__main__":
    unittest.main()
