"""Tests for the resumable whole-game conversion driver."""
import hashlib
import json
import multiprocessing
import sys
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import corpus_assets  # noqa: E402
import race07_whole_game as driver  # noqa: E402

GAME_DATA = CORPUS_ROOT / "Race07Complete" / "GameData"


def _clean_audit(*args, **kwargs):
    return {
        "cars": 1, "cas_files": 1, "local_archives": 1,
        "archive_members": 1, "gmt_sampled": 0,
        "physics": {"parse_errors": [], "validation_warnings": [],
                    "binary_hdc_files": []},
        "source_compare": None, "issue_taxonomy": {},
    }


class WholeGameTest(unittest.TestCase):
    def test_discovery_and_dry_run(self):
        if not GAME_DATA.is_dir():
            self.skipTest("Race07 corpus not present")
        items = driver.discover(GAME_DATA, ("track", "car"))
        self.assertGreaterEqual(len(items), 100)
        kinds = {item["kind"] for item in items}
        self.assertEqual(kinds, {"track", "car"})
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            summary = driver.convert_game(GAME_DATA, Path(td) / "out",
                                          dry_run=True, limit=3)
            self.assertEqual(summary["items"], 3)
            self.assertEqual(summary["converted"], 0)

    def test_incremental_car_conversion(self):
        if not GAME_DATA.is_dir():
            self.skipTest("Race07 corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            out = Path(td) / "out"
            summary = driver.convert_game(GAME_DATA, out, kinds=("car",), limit=1)
            self.assertEqual(summary["converted"], 1)
            self.assertEqual(summary["errors"], 0)
            manifest = json.loads((out / driver._MANIFEST).read_text())
            self.assertIn("car:Amazon", manifest)
            # Do not assert wall-clock speedup here: duration is environment-
            # sensitive under host/IO load (prior measurement review).  The incremental
            # contract is the skip/resume accounting and preserved manifest.
            repeat = driver.convert_game(GAME_DATA, out, kinds=("car",), limit=1)
            self.assertEqual(repeat["skipped"], summary["converted"])
            self.assertEqual(repeat["converted"], 0)
            self.assertEqual(repeat["errors"], 0)
            self.assertEqual(json.loads((out / driver._MANIFEST).read_text()),
                             manifest)
            report = json.loads((out / driver._REPORT).read_text())
            self.assertIn("unresolved_refs", report["summary"])
            self.assertGreater(summary["coverage"]["meshes"], 0)
            self.assertEqual(summary["coverage"]["physics_checked"], 1)
            entry = manifest["car:Amazon"]
            self.assertTrue(entry["version"].startswith(summary["version"]))
            self.assertIn("coverage", entry)
            self.assertEqual(summary["audit_summary"]["packages"], 1)
            self.assertEqual(summary["audit_summary"]["problems"], 0)
            self.assertEqual(repeat["audit_summary"]["packages"], 1)
            self.assertEqual(entry["audit_problems"], 0)
            self.assertEqual(entry["audit"]["counts"]["unresolved_meshes"], 0)
            self.assertEqual(
                report["results"][0]["audit"]["counts"]["missing_car_refs"], 0)

    def test_source_stamp_is_path_sensitive(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            first = Path(td) / "a"
            second = Path(td) / "b"
            for folder, name in ((first, "alpha.txt"), (second, "beta.txt")):
                folder.mkdir()
                (folder / name).write_bytes(b"xx")
            # A size/mtime sum collides here; a path-aware digest must not.
            self.assertNotEqual(driver._source_stamp(first),
                                driver._source_stamp(second))
            before = driver._source_stamp(first)
            (first / "alpha.txt").write_bytes(b"yyy")
            self.assertNotEqual(before, driver._source_stamp(first))

    def test_context_version_tracks_code_assets_and_templates(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            source = Path(td) / "GameData"
            target = Path(td) / "GTR2Steam" / "GameData"
            (source / "Locations" / "Track").mkdir(parents=True)
            target.mkdir(parents=True)
            (source / "Locations" / "Track" / "a.dds").write_bytes(b"texture")
            (target / "template.car").write_bytes(b"template")
            v1, modules = driver.context_version(source, target)
            self.assertTrue({"race_gmt", "gmt_format", "gtl_to_gtr2",
                             "mas_tool", "corpus_assets"}.issubset(modules))
            (target / "template.car").write_bytes(b"changed template")
            self.assertNotEqual(v1, driver.context_version(source, target)[0])
            (source / "Locations" / "Track" / "a.dds").write_bytes(b"other texture")
            self.assertNotEqual(v1, driver.context_version(source, target)[0])

    def test_coverage_counts_corpus_resolved_meshes(self):
        coverage = driver._coverage(
            {"meshes": 2, "resolved_corpus": [{"ref": "A.GMT"},
                                              {"ref": "TILE.DDS"}]},
            {"gmt_count": 3})
        self.assertEqual(coverage["meshes"], 3)
        self.assertEqual(coverage["resolved_mesh_refs"], 1)
        self.assertEqual(coverage["valid_meshes"], 3)

    def test_coverage_counts_stem_resolved_images(self):
        coverage = driver._coverage(
            {"resolved_shared": [{"ref": "a.dds"}],
             "resolved_stem": [{"ref": "b.tga", "member": "B.DDS"}],
             "resolved_target": [{"ref": "c.dds"}]}, {})
        self.assertEqual(coverage["resolved"], 3)

    def test_coverage_aggregates_manifest_entries(self):
        manifest = {
            "track:A": {"coverage": {"meshes": 10, "materials": 4, "unresolved": 2}},
            "car:B": {"coverage": {"meshes": 20, "materials": 6, "unresolved": 1}},
            "car:C": {"error": "boom"},
        }
        self.assertEqual(driver.coverage_totals(manifest),
                         {"meshes": 30, "materials": 10, "unresolved": 3})

    def test_cli_bad_target_returns_clear_error(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, str(ROOT / "race07_whole_game.py"),
             "/no/such/src", "/no/such/dst"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("race07_whole_game:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


class ParallelDriverTest(unittest.TestCase):
    """Fast, synthetic checks for bounded process-pool conversion."""

    def test_clamp_jobs(self):
        self.assertEqual(driver._clamp_jobs(0), 1)
        self.assertEqual(driver._clamp_jobs(-3), 1)
        self.assertEqual(driver._clamp_jobs(99), driver._MAX_JOBS)
        self.assertEqual(driver._clamp_jobs(None), 1)
        self.assertEqual(driver._clamp_jobs("2"), 2)

    def test_report_accumulates_across_bounded_runs(self):
        def fake_car(src, out, asset_index=None):
            out.mkdir(parents=True, exist_ok=True)
            return {"meshes": 1, "unresolved_refs": [f"{src.name}.dds"]}

        def fake_valid(out):
            return {"ok": True, "gmt_count": 1}

        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "GameData"
            for name in ("Alpha", "Beta", "Gamma"):
                folder = root / "Teams" / name
                folder.mkdir(parents=True)
                (folder / f"{name}.car").write_text("fake")
            target = Path(td) / "GTR2Steam" / "GameData"
            target.mkdir(parents=True)
            out = Path(td) / "out"
            with patch.object(driver.cars, "convert_car", fake_car), \
                    patch.object(driver.cars, "validate_output", fake_valid), \
                    patch.object(driver, "audit_vehicle_package", _clean_audit):
                driver.convert_game(root, out, kinds=("car",), only=("Alpha",))
                summary = driver.convert_game(root, out, kinds=("car",), only=("Beta",))
            report = json.loads((out / driver._REPORT).read_text())
            keys = {res["key"] for res in report["results"]}
            self.assertEqual(keys, {"car:Alpha", "car:Beta"})
            self.assertEqual(summary["report_items"], 2)
            self.assertEqual(summary["audit_summary"]["packages"], 2)
            self.assertEqual(summary["audit_summary"]["problems"], 0)
            self.assertEqual(set(report["summary"]["unresolved_refs"]),
                             {"Alpha.dds", "Beta.dds"})
            self.assertIn("run_deltas", report)
            self.assertEqual(report["summary"]["run_delta"]
                             ["items_with_new_problems"], 0)
            self.assertEqual(report["summary"]["run_delta"]["new_items"], 1)

    def test_run_deltas_highlight_new_problems(self):
        prior = {"car:Alpha": {"status": "converted",
                               "report": {"unresolved_refs": ["old.dds"]},
                               "validation": {"errors": []}}}
        results = [
            {"key": "car:Alpha", "status": "converted",
             "report": {"unresolved_refs": ["old.dds", "new.dds"],
                        "failed_meshes": ["bad.gmt"]},
             "validation": {"errors": []}},
            {"key": "car:Alpha", "status": "skipped"},
            {"key": "car:Beta", "status": "invalid", "report": {},
             "validation": {"errors": ["bad GMT"]}},
            {"key": "car:Gamma", "status": "converted", "report": {},
             "validation": {"errors": []}},
        ]
        deltas = driver._run_deltas(prior, results)
        self.assertEqual(deltas["car:Alpha"]["unresolved_refs"], ["new.dds"])
        self.assertEqual(deltas["car:Alpha"]["failed_meshes"], ["bad.gmt"])
        self.assertEqual(deltas["car:Beta"]["validation_errors"], ["bad GMT"])
        self.assertEqual(deltas["car:Beta"]["status"], "invalid")
        self.assertTrue(deltas["car:Beta"]["new_item"])
        self.assertEqual(deltas["car:Gamma"], {"new_item": True})
        self.assertNotIn("car:Alpha", [k for k, d in deltas.items()
                                       if d.get("new_item")])

    def test_bounded_rerun_flags_injected_regression(self):
        calls = []

        def fake_car(src, out, asset_index=None):
            out.mkdir(parents=True, exist_ok=True)
            refs = ["same.dds"]
            if len(calls) >= 1:
                refs.append("new.dds")
            calls.append(src.name)
            return {"meshes": 1, "unresolved_refs": refs}

        def fake_valid(out):
            return {"ok": True, "gmt_count": 1}

        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "GameData"
            folder = root / "Teams" / "Alpha"
            folder.mkdir(parents=True)
            (folder / "Alpha.car").write_text("fake")
            (root.parent / "GTR2Steam" / "GameData").mkdir(parents=True)
            out = Path(td) / "out"
            with patch.object(driver.cars, "convert_car", fake_car), \
                    patch.object(driver.cars, "validate_output", fake_valid), \
                    patch.object(driver, "audit_vehicle_package", _clean_audit):
                first = driver.convert_game(root, out, kinds=("car",),
                                            only=("Alpha",))
                self.assertEqual(first["run_delta"]["items_with_new_problems"], 0)
                # A changed source stamp forces reconversion while the prior
                # report remains available for comparison.
                (folder / "extra.txt").write_text("changed")
                second = driver.convert_game(root, out, kinds=("car",),
                                             only=("Alpha",))
            self.assertEqual(len(calls), 2)
            self.assertEqual(second["run_delta"]["items_with_new_problems"], 1)
            self.assertEqual(second["run_delta"]["new_unresolved_refs"], 1)
            report = json.loads((out / driver._REPORT).read_text())
            self.assertEqual(report["run_deltas"]["car:Alpha"]
                             ["unresolved_refs"], ["new.dds"])

    def test_convert_one_reuses_inherited_indexes(self):
        # A forked worker must not rebuild the parent's multi-GB archive index.
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "GameData"
            folder = root / "Teams" / "Alpha"
            folder.mkdir(parents=True)
            (folder / "Alpha.car").write_text("fake")
            dst = Path(td) / "out"
            dst.mkdir()
            index, target_index, _ = driver._build_indexes(root, dst)
            previous = driver._WORKER_INDEXES
            driver._WORKER_INDEXES = (index, target_index)
            try:
                def fake_car(src, out, asset_index=None):
                    out.mkdir(parents=True, exist_ok=True)
                    return {"meshes": 0}

                with patch.object(driver, "_build_indexes",
                                  side_effect=AssertionError("indexes rebuilt")), \
                        patch.object(driver.cars, "convert_car", fake_car), \
                        patch.object(driver.cars, "validate_output",
                                     lambda out: {"ok": True}), \
                        patch.object(driver, "audit_vehicle_package",
                                     _clean_audit):
                    result = driver._convert_one(
                        {"kind": "car", "name": "Alpha", "path": folder},
                        str(root), str(dst), "v", 0)
                self.assertEqual(result["status"], "converted")
                self.assertEqual(result["audit"]["problems"], 0)
                self.assertEqual(result["entry"]["audit_problems"], 0)
            finally:
                driver._WORKER_INDEXES = previous

    def test_audit_problems_mark_car_invalid(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "GameData"
            folder = root / "Teams" / "Alpha"
            folder.mkdir(parents=True)
            (folder / "Alpha.car").write_text("fake")
            dst = Path(td) / "out"
            dst.mkdir()
            previous = driver._WORKER_INDEXES

            class _Index:
                _hashes = {}

            driver._WORKER_INDEXES = (_Index(), None)

            def fake_car(src, out, asset_index=None):
                out.mkdir(parents=True, exist_ok=True)
                return {"meshes": 1}

            bad_audit = {
                "cars": 1, "cas_files": 1, "local_archives": 1,
                "archive_members": 1, "gmt_sampled": 0,
                "missing_car_refs": ["Alpha.car: HDVehicle=missing.hdc"],
                "physics": {"parse_errors": [], "validation_warnings": [],
                            "binary_hdc_files": []},
                "source_compare": None,
                "issue_taxonomy": {"missing_car_refs": 1},
            }
            try:
                with patch.object(driver, "_build_indexes",
                                  side_effect=AssertionError("indexes rebuilt")), \
                        patch.object(driver.cars, "convert_car", fake_car), \
                        patch.object(driver.cars, "validate_output",
                                     lambda out: {"ok": True}), \
                        patch.object(driver, "audit_vehicle_package",
                                     lambda *a, **k: bad_audit):
                    result = driver._convert_one(
                        {"kind": "car", "name": "Alpha", "path": folder},
                        str(root), str(dst), "v", 0)
                self.assertEqual(result["status"], "invalid")
                self.assertFalse(result["entry"]["ok"])
                self.assertEqual(result["entry"]["audit_problems"], 1)
                self.assertEqual(result["audit"]["problems"], 1)
                self.assertEqual(
                    result["audit"]["counts"]["missing_car_refs"], 1)
                self.assertEqual(
                    result["audit"]["issue_taxonomy"]["missing_car_refs"], 1)
            finally:
                driver._WORKER_INDEXES = previous

    def test_convert_one_threads_hat_options(self):
        """Whole-game tracks pass opt-in HAT settings to the track converter."""
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "GameData"
            folder = root / "Locations" / "Alpha"
            folder.mkdir(parents=True)
            dst = Path(td) / "out"
            dst.mkdir()
            index, target_index, _ = driver._build_indexes(root, dst)
            previous = driver._WORKER_INDEXES
            driver._WORKER_INDEXES = (index, target_index)
            captured = {}

            def fake_track(src, out, asset_index=None, target_index=None,
                           generate_hat=False, hat_template=None):
                captured.update(generate_hat=generate_hat,
                                hat_template=hat_template)
                out.mkdir(parents=True, exist_ok=True)
                return {"meshes": 0}

            try:
                with patch.object(driver, "_build_indexes",
                                  side_effect=AssertionError("indexes rebuilt")), \
                        patch.object(driver.tracks, "convert_track", fake_track), \
                        patch.object(driver.tracks, "validate_output",
                                     lambda out: {"ok": True}):
                    result = driver._convert_one(
                        {"kind": "track", "name": "Alpha", "path": folder},
                        str(root), str(dst), "v", 0,
                        generate_hat=True, hat_template="same-layout.hat")
                self.assertEqual(result["status"], "converted")
                self.assertIs(captured["generate_hat"], True)
                self.assertEqual(captured["hat_template"], "same-layout.hat")
            finally:
                driver._WORKER_INDEXES = previous

    def test_hat_options_change_resume_version(self):
        """Enabling HATs or changing templates invalidates resumed items."""
        off = driver._hat_option_version(False, None)
        on = driver._hat_option_version(True, None)
        explicit = driver._hat_option_version(True, "same-layout.hat")
        self.assertNotEqual(off, on)
        self.assertNotEqual(on, explicit)
        self.assertIn("hat=1", on)
        self.assertIn("same-layout.hat", explicit)

    @unittest.skipUnless(multiprocessing.get_start_method() == "fork",
                         "worker patches require the fork start method")
    def test_parallel_matches_sequential(self):
        def fake_car(src, out, asset_index=None):
            out.mkdir(parents=True, exist_ok=True)
            (out / "result.txt").write_text(src.name)
            return {"meshes": 1, "materials": 2, "unresolved_refs": []}

        def fake_valid(out):
            return {"ok": True, "gmt_count": 1, "cars": 1}

        def tree_digest(out):
            return {str(p.relative_to(out)): hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in out.rglob("*") if p.is_file()}

        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            root = base / "GameData"
            for name in ("Alpha", "Beta"):
                folder = root / "Teams" / name
                folder.mkdir(parents=True)
                (folder / f"{name}.car").write_text("fake car")
            target = base / "GTR2Steam" / "GameData"
            target.mkdir(parents=True)
            (target / "template.car").write_text("template")

            original_save = corpus_assets.AssetIndex.save_cache
            saves = []

            def counting_save(self):
                saves.append(self)
                return original_save(self)

            with patch.object(driver.cars, "convert_car", fake_car), \
                    patch.object(driver.cars, "validate_output", fake_valid), \
                    patch.object(driver, "audit_vehicle_package", _clean_audit), \
                    patch.object(corpus_assets.AssetIndex, "save_cache", counting_save):
                seq = driver.convert_game(root, base / "seq", kinds=("car",), jobs=1)
                par = driver.convert_game(root, base / "par", kinds=("car",), jobs=2)
            self.assertEqual(len(saves), 2)  # exactly one cache write per run
            for summary in (seq, par):
                self.assertEqual((summary["converted"], summary["invalid"],
                                  summary["errors"]), (2, 0, 0))
                self.assertEqual(summary["audit_summary"]["packages"], 2)

            seq_out, par_out = base / "seq", base / "par"
            self.assertEqual(tree_digest(seq_out / "Teams"),
                             tree_digest(par_out / "Teams"))
            seq_report = json.loads((seq_out / driver._REPORT).read_text())
            par_report = json.loads((par_out / driver._REPORT).read_text())
            self.assertEqual(seq_report["results"], par_report["results"])
            for key in ("converted", "skipped", "invalid", "errors", "coverage",
                        "unresolved_refs", "physics_warnings", "failure_groups",
                        "audit_summary"):
                self.assertEqual(seq_report["summary"][key],
                                 par_report["summary"][key], key)
            seq_manifest = json.loads((seq_out / driver._MANIFEST).read_text())
            par_manifest = json.loads((par_out / driver._MANIFEST).read_text())
            for manifest in (seq_manifest, par_manifest):
                for entry in manifest.values():
                    entry.pop("converted_at", None)
            self.assertEqual(seq_manifest, par_manifest)

    def test_hat_dry_run_plans_without_writing(self):
        def fake_generate(src, dst, template_path=None, dry_run=False):
            return [{"aiw": "A.AIW", "hat": "A.hat", "dry_run": dry_run,
                     "path": str(Path(dst).parent / "HAT_Dedicated" / "A.hat"),
                     "validation": []}]

        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            root = base / "GameData"
            loc = root / "Locations" / "A"
            loc.mkdir(parents=True)
            (loc / "A.trk").write_text("fake")
            target = base / "out"
            converted = target / "Locations" / "A"
            converted.mkdir(parents=True)
            (converted / "A.aiw").write_text("fake")

            with patch.object(driver.tracks, "_generate_hats", fake_generate):
                plan = driver.convert_game(root, target, kinds=("track",),
                                           hat_dry_run=True)
            self.assertTrue(plan["hat_dry_run"])
            self.assertEqual(plan["items"], 1)
            self.assertEqual(plan["generate"], 1)
            self.assertFalse((target / driver._MANIFEST).exists())
            self.assertFalse((target / "HAT_Dedicated").exists())
            self.assertTrue(plan["plan"][0]["hat_generated"][0]["dry_run"])


if __name__ == "__main__":
    unittest.main()
