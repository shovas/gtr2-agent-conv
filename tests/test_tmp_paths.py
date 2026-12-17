"""Quick-tier tests for central TMPDIR scratch helpers."""
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import tmp_paths  # noqa: E402


class TmpPathsTest(unittest.TestCase):
    def test_scratch_root_fallback_and_custom(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("TMPDIR", None)
            self.assertEqual(tmp_paths.scratch_root(), Path("/tmp"))
        with mock.patch.dict(os.environ, {"TMPDIR": ""}, clear=False):
            self.assertEqual(tmp_paths.scratch_root(), Path("/tmp"))
        with mock.patch.dict(os.environ, {"TMPDIR": "/custom/tmp"}, clear=False):
            self.assertEqual(tmp_paths.scratch_root(), Path("/custom/tmp"))
            self.assertEqual(tmp_paths.opencode_dir(), Path("/custom/tmp/opencode"))

    def test_unique_output_path_private_random_under_opencode(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            with mock.patch.dict(os.environ, {"TMPDIR": td}, clear=False):
                p1 = tmp_paths.unique_output_path("drive_log_", ".csv")
                p2 = tmp_paths.unique_output_path("drive_log_", ".csv")
                self.assertEqual(p1.parent, Path(td) / "opencode")
                self.assertEqual(p2.parent, Path(td) / "opencode")
                self.assertTrue(p1.name.startswith("drive_log_"))
                self.assertTrue(p1.name.endswith(".csv"))
                self.assertNotEqual(p1, p2)
                self.assertEqual(stat.S_IMODE(p1.stat().st_mode), 0o600)
                self.assertEqual(stat.S_IMODE(p2.stat().st_mode), 0o600)

    def test_race07_normal_test_temp_parents_cleanup(self):
        from tests.test_race07_pipeline_normal import Race07PipelineNormalTest

        class _Case(Race07PipelineNormalTest):
            def runTest(self):
                pass

        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            case = _Case()
            with mock.patch.dict(os.environ, {"TMPDIR": td}, clear=False):
                parent = case._temp_parent()
                (parent / "track").mkdir()
                self.assertTrue(parent.exists())
                self.assertEqual(parent.parent, Path(td))
            case.doCleanups()
            self.assertFalse(parent.exists())


if __name__ == "__main__":
    unittest.main()
