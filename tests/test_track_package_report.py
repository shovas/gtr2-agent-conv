"""Track-package run verifier (normal tier).

Builds a tiny run directory with one archive and a report, and checks that
written-vs-disk mismatches are detected for both report shapes.
"""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import mas_tool  # noqa: E402
import track_package_report as reporter  # noqa: E402


def _archive(path: Path, members: int) -> None:
    entries = [mas_tool.Entry(name=f"M{i}.GMT", offset=0, size=4, zsize=0,
                              data=b"abcd") for i in range(members)]
    mas_tool.write_archive(path, entries, mas_type=0)


class TrackPackageReportTest(unittest.TestCase):
    def _run(self, run_dir: Path) -> tuple[int, str]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = reporter.main(["track_package_report.py", str(run_dir)])
        return code, buf.getvalue()

    def test_nested_shape_match_and_mismatch(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR", "/tmp")) as td:
            run = Path(td)
            pkg = run / "Track_A"
            pkg.mkdir()
            _archive(pkg / "Track.gtr", 2)
            (run / "Track_A.json").write_text(json.dumps(
                {"location": "Track", "layout": "A",
                 "mas": {"Track.MAS": {"converted": 2, "written": 2}}}))
            code, out = self._run(run)
            self.assertEqual(code, 0, out)
            self.assertIn("match archive members", out)
            (run / "Track_A.json").write_text(json.dumps(
                {"location": "Track", "layout": "A",
                 "mas": {"Track.MAS": {"converted": 3, "written": 3}}}))
            code, out = self._run(run)
            self.assertEqual(code, 1, out)
            self.assertIn("MISMATCH", out)

    def test_flat_shape(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR", "/tmp")) as td:
            run = Path(td)
            pkg = run / "L"
            pkg.mkdir()
            _archive(pkg / "L.gtr", 1)
            (run / "L.json").write_text(json.dumps(
                {"location": "L", "layout": "L", "gmt_converted": 1,
                 "gmt_failed": 0, "copied": 0}))
            code, out = self._run(run)
            self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
