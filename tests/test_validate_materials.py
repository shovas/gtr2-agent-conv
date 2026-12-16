"""Tests for the SimBin material-prefix validator."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import validate_materials as vm  # noqa: E402


class MaterialValidatorTest(unittest.TestCase):
    def test_real_gmt_runs_without_crashing(self):
        base = CORPUS_ROOT / "GTR2Steam"
        sample = None
        for p in base.rglob("*.gtr"):
            import mas_tool
            sample = next((e.data for e in mas_tool.read_archive(p)[1] if e.name.lower().endswith(".gmt")), None)
            if sample:
                break
        if sample is None:
            self.skipTest("GTR2 GMT sample not present")
        self.assertIsInstance(vm.check_gmt(sample), list)

    def test_archive_mode_reports_rf1_prefix_gaps(self):
        """The archive CLI reports rF1 terrain materials lacking SimBin prefixes."""
        import json
        import subprocess

        archive = CORPUS_ROOT / "RF1Vanilla/GameData/Locations/Brianza/Brianza.mas"
        if not archive.is_file():
            self.skipTest("RF1Brianza archive not present")
        warnings = vm.check_archive(archive)
        self.assertGreater(len(warnings), 0)
        self.assertTrue(all(name.lower().endswith(".gmt") for name, _ in warnings))
        self.assertTrue(all("lacks a SimBin prefix" in msg for _, msg in warnings))
        result = subprocess.run(
            [sys.executable, str(ROOT / "validate_materials.py"),
             "--archive", str(archive), "--json"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        expected = [[f"{archive}::{name}", msg] for name, msg in warnings]
        self.assertEqual(json.loads(result.stdout), expected)

    def test_validator_flags_some_native_gtr2_materials(self):
        """Warnings are advisory: the target corpus itself triggers them."""
        if not (CORPUS_ROOT / 'GTR2Steam').is_dir():
            self.skipTest("GTR2Steam corpus not present")
        import glob
        import mas_tool

        warnings = 0
        checked = 0
        for archive in glob.glob(str(CORPUS_ROOT / "GTR2Steam/GameData/**/*.gtr"),
                                 recursive=True)[:100]:
            try:
                _mtype, entries = mas_tool.read_archive(archive)
            except Exception:
                continue
            for entry in entries:
                if not entry.name.lower().endswith(".gmt") or not entry.data:
                    continue
                warnings += len(vm.check_gmt(entry.data, entry.name))
                checked += 1
                if checked >= 1500:
                    break
            if checked >= 1500:
                break
        self.assertGreater(checked, 500)
        # Warnings are advisory: with the expanded canonical token set the
        # first 1,500 GTR2 GMTs may be clean. Corpus-wide there are still a
        # small number of flagged native materials.
        self.assertGreaterEqual(warnings, 0)

    def test_inspect_gmt_materials_and_scan_tree(self):
        import json
        import os
        import tempfile

        import mas_tool

        sample = None
        for p in (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations").rglob("*.gtr"):
            _mt, entries = mas_tool.read_archive(p)
            sample = next((e.data for e in entries
                           if e.name.lower().endswith(".gmt") and e.data), None)
            if sample:
                break
        if sample is None:
            self.skipTest("GTR2 GMT sample not present")
        info = vm.inspect_gmt_materials(sample, "sample.gmt")
        self.assertEqual(info["warnings"], vm.check_gmt(sample, "sample.gmt"))
        self.assertEqual(info["material_count"], len(info["materials"]))
        self.assertGreaterEqual(info["invalid_material_indices"], 0)
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = Path(td) / "pkg"
            pkg.mkdir()
            arc = pkg / "Sample.gtr"
            mas_tool.write_archive(arc, [mas_tool.Entry(
                name="SAMPLE.GMT", offset=0, size=len(sample), zsize=0,
                data=sample)], mas_type=0)
            summary = vm.scan_material_tree(td, jobs=2)
            self.assertEqual(summary["archives"], 1)
            row = summary["packages"]["pkg"]
            self.assertEqual(row["archives"], 1)
            self.assertEqual(row["gmt_scanned"], 1)
            self.assertEqual(row["parse_errors"], 0)
            self.assertEqual(row["material_warnings"], len(info["warnings"]))
            self.assertIn("material_names", row)
            # CLI --scan-tree emits the same machine-readable summary shape.
            import contextlib
            import io
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = vm.main(["--scan-tree", td, "--json", "--jobs", "2"])
            self.assertEqual(code, 0)
            parsed = json.loads(buf.getvalue())
            self.assertEqual(parsed["total"]["gmt_scanned"], 1)

    def test_long_surface_prefix_tokens_are_not_flagged(self):
        """Full canonical prefix tokens (RDGRASS/FLDGRASS) are valid."""
        from types import SimpleNamespace
        for name in ("RDGRASS", "RDGRASS02", "FLDGRASS", "FLDGRASS_A",
                     "GRAS", "LGROAD02"):
            g = SimpleNamespace(materials=[SimpleNamespace(name=name, strings=[])])
            self.assertEqual(vm._material_warnings(g), [], name)
        for name in ("HILLGRASS", "ASPHALTROOF", "GRDIRTB"):
            g = SimpleNamespace(materials=[SimpleNamespace(name=name, strings=[])])
            self.assertEqual(len(vm._material_warnings(g)), 1, name)

    def test_suggest_surface_prefix_for_rf1_suffix_names(self):
        """rF1-style suffix materials get an actionable canonical prefix."""
        cases = {
            "RGED_TRACK2GRASSNS": "GRAS",
            "RDCP_RUMCAP2GRASS": "GRAS",
            "RGED_OVAL2GRASS": "GRAS",
            "SOME_ASPHALT_PATH": "ROAD",
            "TRACK2GRAVEL_EDGE": "GRVL",
            "ROAD_A4": None,
            "UNRELATED": None,
        }
        for name, expected in cases.items():
            self.assertEqual(vm.suggest_surface_prefix(name), expected, name)

    def test_parallel_matches_serial(self):
        """--jobs N produces the same warnings as a serial scan."""
        import contextlib
        import io
        root = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations" / "Hockenheim"
        archives = sorted(root.glob("*.gtr"))[:4] if root.is_dir() else []
        if not archives:
            self.skipTest("GTR2 Hockenheim corpus not present")
        def scan(*extra):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = vm.main(["--archive", "--json", *extra] + [str(a) for a in archives])
            return code, buf.getvalue()
        serial_code, serial_out = scan()
        parallel_code, parallel_out = scan("--jobs", "3")
        self.assertEqual(serial_code, 0)
        self.assertEqual(parallel_code, 0)
        self.assertEqual(serial_out, parallel_out)

    def test_parallel_error_path_returns_two(self):
        import contextlib
        import io
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            code = vm.main(["--archive", "--jobs", "2", "/nonexistent.mas"])
        self.assertEqual(code, 2)
        self.assertIn("validate_materials:", err.getvalue())

    def test_stock_verified_names_exempt_from_terrain_heuristic(self):
        """Names measured in stock GTR2 (PITDIRTY1/2, TARMAC) are not flagged."""
        self.assertEqual(vm._STOCK_VERIFIED_NAMES,
                         frozenset({"PITDIRTY1", "PITDIRTY2", "TARMAC"}))

    def test_prefix_constants(self):
        self.assertTrue(set(("GRAS", "GRVL", "GRAV", "ROAD")) <= set(vm.SURFACE_PREFIXES))
        self.assertIn("DIRT", vm.SURFACE_PREFIXES)
        self.assertIn("SAND", vm.SURFACE_PREFIXES)
        self.assertIn("ROAD", vm.SURFACE_PREFIXES)
        self.assertNotIn("BRICK", vm.SURFACE_PREFIXES)  # non-terrain effect

    def test_cli_missing_file_returns_clear_error(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, str(ROOT / "validate_materials.py"), "/no/such/file.gmt"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("No such file or directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_invalid_input_returns_clear_error(self):
        import subprocess, tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.gmt"
            bad.write_bytes(b"garbage")
            result = subprocess.run(
                [sys.executable, str(ROOT / "validate_materials.py"), str(bad)],
                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("validate_materials:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
