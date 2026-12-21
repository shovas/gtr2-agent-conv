import json
import os
import tempfile
import unittest
from pathlib import Path

import runtime_harness as rh


class RuntimePreflightTest(unittest.TestCase):
    def test_broken_icd_library_path_is_blocker(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            icd = td / "nvidia_icd.i686.json"
            icd.write_text(json.dumps({
                "file_format_version": "1.0.0",
                "ICD": {"library_path": str(td / "missing.so"), "api_version": "1.4.312"}
            }))
            report = rh.classify_runtime_preflight(vulkan_icd_paths=[td], nvidia_driver_version="580.196.07")
            self.assertEqual(report["status"], "blocked")
            kinds = [b["kind"] for b in report["blockers"]]
            self.assertIn("vulkan_icd_library", kinds)

    def test_valid_icd_library_path_ok(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            lib = td / "libGLX_nvidia.so.0"
            lib.write_text("stub")
            icd = td / "nvidia_icd.json"
            icd.write_text(json.dumps({
                "file_format_version": "1.0.0",
                "ICD": {"library_path": str(lib), "api_version": "1.4.312"}
            }))
            report = rh.classify_runtime_preflight(
                vulkan_icd_paths=[td],
                nvidia_driver_version="580.196.07",
                d3d9_override="d3d9=n",
                display=":79",
            )
            self.assertEqual(report["status"], "ok")
            self.assertEqual(report["blocker_count"], 0)

    def test_nvidia_driver_is_informational(self):
        # 2026-12-21: 580.196.11 was already the working driver; no driver gate.
        for version in ("580.196.11", "580.196.07"):
            report = rh.classify_runtime_preflight(nvidia_driver_version=version)
            self.assertNotEqual(report["status"], "blocked")
            self.assertFalse(any(b["kind"] == "nvidia_driver"
                                 for b in report["blockers"]))

    def test_wined3d_override_blocks(self):
        report = rh.classify_runtime_preflight(
            nvidia_driver_version="580.196.07",
            d3d9_override="d3d9=b",
        )
        self.assertEqual(report["status"], "blocked")
        self.assertTrue(any(b["kind"] == "d3d9_override_wined3d" for b in report["blockers"]))

    def test_symlink_in_sandbox_blocks(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            sandbox = td / "sandbox"
            sandbox.mkdir()
            real = td / "real.txt"
            real.write_text("x")
            (sandbox / "link.txt").symlink_to(real)
            report = rh.classify_runtime_preflight(sandbox_path=sandbox, nvidia_driver_version="580.196.07")
            self.assertEqual(report["status"], "blocked")
            self.assertTrue(any(b["kind"] == "sandbox_symlink" for b in report["blockers"]))

    def test_missing_paths_block(self):
        report = rh.classify_runtime_preflight(
            wine_path=Path("/nope/wine"),
            prefix_path=Path("/nope/prefix"),
            sandbox_path=Path("/nope/sandbox"),
            nvidia_driver_version="580.196.07",
        )
        kinds = {b["kind"] for b in report["blockers"]}
        self.assertIn("wine_binary", kinds)
        self.assertIn("wine_prefix", kinds)
        self.assertIn("sandbox", kinds)

    def test_unknown_driver_is_informational(self):
        report = rh.classify_runtime_preflight(nvidia_driver_version="999.999.999")
        self.assertNotEqual(report["status"], "blocked")
        self.assertEqual(report["blocker_count"], 0)
        self.assertFalse(any(w["kind"] == "nvidia_driver" for w in report["warnings"]))

    def test_check_vulkan_icds_invalid_json(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            (td / "bad.json").write_text("{not json")
            findings = rh.check_vulkan_icds([td])
            self.assertTrue(any(f["kind"] == "vulkan_icd_invalid_json" and f["severity"] == "error" for f in findings))

    def test_umu_steamrt_missing_toolmanifest_blocks(self):
        with tempfile.TemporaryDirectory() as td:
            steamrt = Path(td) / "steamrt4"
            steamrt.mkdir()
            report = rh.classify_runtime_preflight(umu_steamrt_path=steamrt, nvidia_driver_version="580.196.07")
            self.assertEqual(report["status"], "blocked")
            self.assertTrue(any(b["kind"] == "umu_steamrt_toolmanifest" for b in report["blockers"]))

    def test_umu_steamrt_with_toolmanifest_ok(self):
        with tempfile.TemporaryDirectory() as td:
            steamrt = Path(td) / "steamrt4"
            steamrt.mkdir()
            (steamrt / "toolmanifest.vdf").write_text('"manifest" {}')
            report = rh.classify_runtime_preflight(
                umu_steamrt_path=steamrt, nvidia_driver_version="580.196.07", d3d9_override="d3d9=n")
            self.assertEqual(report["status"], "ok")
            self.assertTrue(any(c["kind"] == "umu_steamrt" and c["severity"] == "ok" for c in report["checks"]))

    def test_umu_steamrt_broken_symlink_blocks(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            link = td / "steamrt4"
            link.symlink_to(td / "nope")
            report = rh.classify_runtime_preflight(umu_steamrt_path=link, nvidia_driver_version="580.196.07")
            self.assertEqual(report["status"], "blocked")
            self.assertTrue(any(b["kind"] == "umu_steamrt_symlink_broken" for b in report["blockers"]))


if __name__ == "__main__":
    unittest.main()
