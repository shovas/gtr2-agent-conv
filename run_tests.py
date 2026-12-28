#!/usr/bin/env python3
"""Run the unittest suite in Quick, Normal, or Full mode.

Modes are progressive (Quick ⊆ Normal ⊆ Full) and use explicit module lists
so selection is deterministic. Default mode is ``normal``.

    python3 run_tests.py                    # normal (≤5 min target)
    python3 run_tests.py --mode quick       # ≤1 min target
    python3 run_tests.py --mode full        # all tests (no budget)
    python3 run_tests.py --list             # show module tiers, run nothing
    python3 run_tests.py --coverage         # optional line-coverage report
    python3 run_tests.py --jobs 4           # limit parallel workers (default: physical core count)

Tests are parallelised per module, with oversized modules (>40 test methods)
split into contiguous shards of methods running in separate processes. Each
worker keeps module-local source order and isolated globals; cross-module order
is not guaranteed (tests do not depend on it). Tasks run longest-first, workers
are capped by physical cores and free memory, and coverage forces serial mode.
"""
from __future__ import annotations

import argparse
import ast
import importlib
import io
import json
import math
import os
import subprocess
import sys
import time
import unittest
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

# Fast, dependency-free unit tests (measured ≤2 s each).
QUICK = (
    "test_aiw_convert", "test_carryover", "test_corpus_diff", "test_isi_crypt",
    "test_isi_crypt_native",
    "test_pre_push_check", "test_text_convert", "test_validate_conversion",
    "test_validate_materials", "test_gmt_tool", "test_gmt_semantic",
    "test_simbin_text_tool", "test_gtr1_vanilla", "test_scgt", "test_gmt_variants",
    "test_fxm_crosscorpus", "test_simbin_tools", "test_run_tests_modes",
    "test_anm_format", "test_bc6h_format", "test_bc7_format",
    "test_runtime_sandbox", "test_race07_pipeline", "test_phys_config",
    "test_race07_vehicle_pipeline", "test_corpus_assets",
    "test_vehicle_physics", "test_conversion_status", "test_hat_metamorphic",
    "test_validate_runtime_safety", "test_vehicle_package_report",
    "test_vehicle_batch", "test_audio_ui_inventory", "test_scgt_vehicle",
    "test_install_tree", "test_physics_compat_report",
    "test_simulator_coverage", "test_track_reject_triage",
    "test_vehicle_metadata_report", "test_media_gap_report",
    "test_vehicle_source_gap_report",
    "test_track_coverage_report", "test_track_audit_extensions",
    "test_track_audit_harness",
    "test_install_tree_audit", "test_track_metadata_delta_report",
    "test_track_metadata_decision_report",
    "test_scgt_aiw_mapping", "test_scgt_track_to_gtr2", "test_f12000_car",
    "test_track_to_gtr2_fallback", "test_track_source_gap_report",
    "test_rar_track_to_gtr2",
    "test_docs_consistency", "test_tmp_paths", "test_hat_safety",
    "test_source_vfs", "test_race07_unresolved_context",
    "test_wine_runtime_probe", "test_runtime_harness", "test_runtime_preflight", "test_plr_bindings",
    "test_gtr2_wine_env", "test_track_material_closure", "test_gtr2_drive_linux",
    "test_shader_stage_audit",
)

# Medium-cost tests (corpora read but bounded); target total ≤5 min.
NORMAL_EXTRA = (
    "test_bmw_m3", "test_f12000", "test_f12001", "test_f12002", "test_f1c",
    "test_nt2003", "test_nt2004", "test_simbin_events_tool",
    "test_race07",
    "test_mas_tool", "test_rf1_pipeline", "test_gmt_layout",
    "test_ams", "test_rf1_vanilla",
    "test_gtr1_coverage",
    "test_gsc_exe", "test_gsc_gmt_xor", "test_gtl_to_gtr2",
    "test_race07_pipeline_normal", "test_race07_whole_game",
    "test_rf1_whole_game", "test_gtl_whole_game", "test_batch_convert_parallel",
)


# Modules above this many test methods are split into shards so one large
# module (e.g. test_corpus_deep2 with 285 methods) cannot dominate the critical
# path of a process pool. Shards keep their methods in source order.
SHARD_THRESHOLD = 40
GB_PER_WORKER = 2.5
# Modules whose tests share process-global state and must stay together.
NO_SHARD: frozenset[str] = frozenset()


def all_modules() -> tuple[str, ...]:
    return tuple(sorted(p.stem for p in (ROOT / "tests").glob("test_*.py")))


def select(mode: str) -> tuple[str, ...]:
    if mode == "quick":
        return QUICK
    if mode == "normal":
        return QUICK + NORMAL_EXTRA
    return all_modules()


def run_suite(modules: tuple[str, ...]):
    suite = unittest.TestSuite()
    loader = unittest.TestLoader()
    for name in modules:
        suite.addTests(loader.loadTestsFromName(f"tests.{name}"))
    return unittest.TextTestRunner(verbosity=1).run(suite)


class _TimingResult(unittest.TextTestResult):
    """TextTestResult that records per-test wall time for cost-based scheduling."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.durations: dict[str, float] = {}
        self._started = 0.0

    def startTest(self, test) -> None:
        self._started = time.monotonic()
        super().startTest(test)

    def stopTest(self, test) -> None:
        super().stopTest(test)
        self.durations[test.id()] = time.monotonic() - self._started


_TIMING_CACHE = ROOT / ".cache" / "test-durations.json"
_EMA_ALPHA = 0.4  # weight of the newest measurement


def _load_durations() -> dict[str, float]:
    try:
        data = json.loads(_TIMING_CACHE.read_text())
        return {key: float(value) for key, value in data.items()
                if isinstance(value, (int, float))}
    except (OSError, ValueError, TypeError):
        return {}


def _save_durations(durations: dict[str, float]) -> None:
    try:
        _TIMING_CACHE.parent.mkdir(parents=True, exist_ok=True)
        _TIMING_CACHE.write_text(json.dumps(
            {key: round(value, 3) for key, value in sorted(durations.items())},
            indent=2, sort_keys=True))
    except OSError:
        pass


def _blend_durations(prior: dict[str, float],
                     observed: dict[str, float]) -> dict[str, float]:
    merged = dict(prior)
    for key, value in observed.items():
        merged[key] = (_EMA_ALPHA * value +
                       (1 - _EMA_ALPHA) * prior[key]) if key in prior else value
    return merged


def _record(name: str, result, elapsed: float, shard: int = 0) -> dict:
    return {"module": name, "shard": shard, "elapsed": round(elapsed, 2),
            "tests_run": result.testsRun,
            "failures": [(str(test), traceback) for test, traceback in result.failures],
            "errors": [(str(test), traceback) for test, traceback in result.errors],
            "skipped": len(result.skipped),
            "skip_details": [
                (str(test), str(reason)) for test, reason in result.skipped],
            "durations": getattr(result, "durations", {})}


def _time_runner(stream: io.StringIO):
    return unittest.TextTestRunner(stream=stream, verbosity=1,
                                   resultclass=_TimingResult)


def _run_module(name: str) -> dict:
    """Run one test module in a worker process, returning serialisable results."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    suite = unittest.TestSuite()
    suite.addTests(unittest.TestLoader().loadTestsFromName(f"tests.{name}"))
    stream = io.StringIO()
    start = time.monotonic()
    result = _time_runner(stream).run(suite)
    return _record(name, result, time.monotonic() - start)


def _module_methods(name: str) -> list[tuple[str, str]]:
    """Return ``(class, method)`` pairs in source order, without importing."""
    path = ROOT / "tests" / f"{name}.py"
    if not path.is_file():
        return []
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except SyntaxError:
        return []
    pairs = []
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            for child in node.body:
                if (isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef))
                        and child.name.startswith("test_")):
                    pairs.append((node.name, child.name))
    return pairs


def _run_shard(name: str, methods: list[tuple[str, str]], shard: int) -> dict:
    """Run a contiguous subset of a module's test methods in its own process."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    module = importlib.import_module(f"tests.{name}")
    suite = unittest.TestSuite()
    for class_name, method_name in methods:
        suite.addTest(getattr(module, class_name)(method_name))
    stream = io.StringIO()
    start = time.monotonic()
    result = _time_runner(stream).run(suite)
    return _record(name, result, time.monotonic() - start, shard)


class AggregatedResult:
    """Minimal unittest-compatible result for the aggregate report."""

    def __init__(self, parts: list[dict]):
        # Several shards can belong to one module; merge them so the report
        # contract (one record per module, identical counts) is unchanged.
        merged: dict[str, dict] = {}
        for part in parts:
            name = part["module"]
            if name not in merged:
                merged[name] = {"module": name, "shard": 0,
                                "elapsed": 0.0, "tests_run": 0,
                                "failures": [], "errors": [], "skipped": 0,
                                "skip_details": []}
            target = merged[name]
            target["elapsed"] += part.get("elapsed", 0.0)
            target["tests_run"] += part["tests_run"]
            target["failures"].extend(part["failures"])
            target["errors"].extend(part["errors"])
            target["skipped"] += part["skipped"]
            target["skip_details"].extend(part.get("skip_details", []))
        self.durations: dict[str, float] = {}
        for part in parts:
            self.durations.update(part.get("durations") or {})
        self.worker_seconds = sum(part.get("elapsed", 0.0) for part in parts)
        self.parts = sorted(merged.values(), key=lambda item: item["module"])
        self.testsRun = sum(part["tests_run"] for part in self.parts)
        self.failures = [(test, tb)
                         for part in self.parts for test, tb in part["failures"]]
        self.errors = [(test, tb)
                       for part in self.parts for test, tb in part["errors"]]
        self.skip_details = [
            (test, reason) for part in self.parts
            for test, reason in part.get("skip_details", [])]
        # Match unittest's result.skipped shape (test, reason) pairs.
        self.skipped = list(self.skip_details)

    def wasSuccessful(self) -> bool:
        return not self.failures and not self.errors


def _physical_cores() -> int:
    """Count physical cores available to this process (excluding hyperthreads).

    Linux exposes ``processor``/``physical id``/``core id`` in /proc/cpuinfo;
    unique (physical id, core id) pairs are physical cores. The affinity mask
    is applied first so container CPU limits are respected. Returns 0 when
    the information is unavailable.
    """
    try:
        allowed = os.sched_getaffinity(0)
    except AttributeError:
        allowed = None
    try:
        text = (Path("/proc/cpuinfo").read_text())
    except OSError:
        return 0
    pairs = set()
    for block in text.split("\n\n"):
        fields = {}
        for line in block.splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                fields[key.strip()] = value.strip()
        try:
            processor = int(fields.get("processor", "-1"))
        except ValueError:
            continue
        if allowed is not None and processor not in allowed:
            continue
        if "physical id" in fields and "core id" in fields:
            pairs.add((fields["physical id"], fields["core id"]))
    return len(pairs)


def apply_priority(nice: int, ionice_class: int) -> None:
    """Lower this process's CPU and I/O priority; worker processes inherit both.

    ``nice`` only ever increases niceness (positive values); failures such as
    missing ``ionice`` are ignored so the runner stays portable.
    """
    if nice > 0:
        try:
            current = os.nice(0)
            if current < nice:
                os.nice(nice - current)
        except (OSError, AttributeError):
            pass
    if ionice_class is not None:
        try:
            subprocess.run(["ionice", "-c", str(ionice_class), "-p",
                            str(os.getpid())], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, check=False)
        except OSError:
            pass


def default_jobs() -> int:
    """One worker per available **physical** core, not per hyperthread."""
    cores = _physical_cores()
    if not cores:
        # macOS reports logical CPUs; hw.physicalcpu is the physical count.
        try:
            import subprocess
            cores = int(subprocess.check_output(
                ["sysctl", "-n", "hw.physicalcpu"], text=True).strip())
        except Exception:
            try:
                allowed = len(os.sched_getaffinity(0))
            except AttributeError:
                allowed = os.cpu_count() or 1
            cores = max(1, allowed // 2)
    return max(1, cores)


def _free_memory_gb() -> float | None:
    """Available physical memory on Linux, or None when unknown."""
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) / 1024.0 ** 2
    except (OSError, ValueError, IndexError):
        pass
    return None


def _test_id(name: str, class_name: str, method_name: str) -> str:
    return f"tests.{name}.{class_name}.{method_name}"


def _task_weight(name: str, methods, durations: dict[str, float]) -> float:
    """Use measured per-test cost when available, otherwise test count."""
    if methods:
        ids = [_test_id(name, cls, method) for cls, method in methods]
        measured = sum(durations.get(key, 0.0) for key in ids)
        return measured if measured > 0 else float(len(ids))
    prefix = f"tests.{name}."
    measured = sum(value for key, value in durations.items()
                   if key.startswith(prefix))
    return measured if measured > 0 else 1.0


def _balanced_chunks(name: str, methods, shards: int,
                     durations: dict[str, float]) -> list[list[tuple[str, str]]]:
    """Assign methods to the currently cheapest shard, preserving local order."""
    buckets: list[list[tuple[str, str]]] = [[] for _ in range(shards)]
    costs = [0.0] * shards
    for class_name, method_name in methods:
        index = min(range(shards), key=lambda slot: costs[slot])
        buckets[index].append((class_name, method_name))
        costs[index] += durations.get(
            _test_id(name, class_name, method_name), 0.0) or 0.1
    return [bucket for bucket in buckets if bucket]


def run_parallel(modules: tuple[str, ...], jobs: int) -> AggregatedResult:
    """Run modules and cost-balanced shards in a bounded process pool."""
    parts = []
    workers = max(1, min(jobs, len(modules)))
    durations = _load_durations()
    tasks: list[tuple[float, tuple]] = []
    for name in modules:
        methods = _module_methods(name)
        if name in NO_SHARD or len(methods) <= SHARD_THRESHOLD:
            tasks.append((_task_weight(name, methods, durations),
                          (name, None, 0)))
            continue
        shards = min(workers, max(1, math.ceil(len(methods) / SHARD_THRESHOLD)))
        for index, chunk in enumerate(_balanced_chunks(name, methods, shards,
                                                       durations)):
            tasks.append((_task_weight(name, chunk, durations),
                          (name, chunk, index)))
    tasks.sort(key=lambda item: -item[0])
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = {}
        for _weight, (name, methods, shard) in tasks:
            if methods is None:
                future = pool.submit(_run_module, name)
            else:
                future = pool.submit(_run_shard, name, methods, shard)
            futures[future] = (name, shard)
        for future in as_completed(futures):
            parts.append(future.result())
    return AggregatedResult(parts)


def _count_cases(modules: tuple[str, ...]) -> tuple[int, list[str]]:
    """Return (runnable case count, load errors) using unittest discovery.

    This is loader-authoritative (what the runner will execute). A naive AST
    ``def test_`` count can differ because nested helper classes are not
    discovered by unittest.
    """
    loader = unittest.TestLoader()
    total = 0
    errors: list[str] = []
    for name in modules:
        suite = loader.loadTestsFromName(f"tests.{name}")
        # Surface import/load failures (unittest wraps them as _FailedTest).
        for test in _iter_tests(suite):
            if test.__class__.__name__ == "_FailedTest":
                errors.append(f"{name}: {test}")
            else:
                total += 1
    return total, errors


def _iter_tests(suite):
    """Yield individual tests from a possibly nested unittest suite."""
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from _iter_tests(item)
        else:
            yield item


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--mode", choices=("quick", "normal", "full"), default="normal")
    ap.add_argument("--jobs", type=int, default=default_jobs(),
                    help=f"parallel worker processes (default: {default_jobs()} physical; "
                         "explicit values are honoured, 1 = serial)")
    ap.add_argument("--timing-reset", action="store_true",
                    help="discard cached per-test durations before scheduling")
    ap.add_argument("--nice", type=int, default=10,
                    help="CPU niceness for the runner and its workers (default: 10)")
    ap.add_argument("--ionice", type=int, choices=(0, 1, 2, 3), default=3,
                    help="I/O class: 0 none, 1 realtime, 2 best-effort, 3 idle (default: 3)")
    ap.add_argument("--list", action="store_true", help="list tier membership and exit")
    ap.add_argument("--count", action="store_true",
                    help="with --list, print loader-authoritative runnable case counts "
                         "(imports test modules; no test execution)")
    ap.add_argument("--coverage", action="store_true",
                    help="report line coverage (needs optional 'coverage' package)")
    args = ap.parse_args(argv)

    if args.list:
        for mode in ("quick", "normal", "full"):
            mods = select(mode)
            if args.count:
                cases, errors = _count_cases(mods)
                print(f"{mode}: {len(mods)} modules, {cases} cases")
                for err in errors:
                    print(f"  LOAD ERROR: {err}")
            else:
                print(f"{mode}: {len(mods)} modules")
        if args.count:
            print("note: counts are loader-authoritative (unittest discovery); naive AST def test_ counts may differ")
        print("quick-only:", ", ".join(QUICK))
        print("normal-extra:", ", ".join(NORMAL_EXTRA))
        print("full-only:", ", ".join(sorted(set(all_modules()) - set(QUICK) - set(NORMAL_EXTRA))))
        return 0
    if args.count:
        # Standalone --count (no --list): show counts only.
        for mode in ("quick", "normal", "full"):
            mods = select(mode)
            cases, errors = _count_cases(mods)
            print(f"{mode}: {len(mods)} modules, {cases} cases")
            for err in errors:
                print(f"  LOAD ERROR: {err}")
        print("note: counts are loader-authoritative (unittest discovery); naive AST def test_ counts may differ")
        return 0

    if args.timing_reset and _TIMING_CACHE.is_file():
        _TIMING_CACHE.unlink()
    apply_priority(args.nice, args.ionice)
    modules = select(args.mode)
    cov = None
    if args.coverage:
        try:
            import coverage  # optional dependency
            cov = coverage.Coverage(source=[str(ROOT)], omit=[str(ROOT / "tests" / "*")])
            cov.start()
        except ImportError:
            print("coverage unavailable (optional: pip install coverage)")

    jobs = args.jobs  # explicit CLI values are honoured; the default is physical cores
    if cov is not None and jobs != 1:
        print("coverage requested: forcing serial execution")
        jobs = 1
    if jobs > 1:
        free = _free_memory_gb()
        if free is not None:
            capped = max(1, min(jobs, int(free / GB_PER_WORKER)))
            if capped < jobs:
                print(f"memory limit: reducing workers {jobs} -> {capped}")
                jobs = capped
    start = time.monotonic()
    result = run_suite(modules) if jobs == 1 else run_parallel(modules, jobs)
    elapsed = time.monotonic() - start
    for test, traceback in result.failures + result.errors:
        print(f"FAIL: {test}\n{traceback}")
    for test, reason in result.skipped:
        print(f"SKIP: {test} ({reason})")
    if jobs > 1 and result.parts:
        slowest = sorted(result.parts, key=lambda part: -part["elapsed"])[:5]
        print("slowest modules: " + ", ".join(
            f"{part['module']}={part['elapsed']:.1f}s" for part in slowest))
        worker_seconds = getattr(result, "worker_seconds", 0.0)
        if worker_seconds:
            efficiency = 100 * worker_seconds / (jobs * elapsed)
            print(f"parallel: worker_seconds={worker_seconds:.1f}s "
                  f"wall={elapsed:.1f}s efficiency={efficiency:.0f}%")
    if getattr(result, "durations", None):
        _save_durations(_blend_durations(_load_durations(), result.durations))

    if cov is not None:
        cov.stop()
        cov.save()
        print("--- coverage (project modules only) ---")
        cov.report()

    print(f"mode={args.mode} modules={len(modules)} duration={elapsed:.1f}s "
          f"tests={result.testsRun} failures={len(result.failures)} "
          f"errors={len(result.errors)} skipped={len(result.skipped)}")
    budget = {"quick": 60, "normal": 300}.get(args.mode)
    if budget and elapsed > budget:
        print(f"WARNING: {args.mode} mode exceeded {budget}s budget")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
