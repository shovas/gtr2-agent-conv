"""Quick-tier tests for bounded track reject triage."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import track_reject_triage as triage  # noqa: E402


class TrackRejectTriageTest(unittest.TestCase):
    def test_classify_non_mesh_payloads(self):
        self.assertEqual(triage.classify_failure("X.GMT", b"not a gmt" * 8),
                         "unknown_signature")
        self.assertEqual(triage.classify_failure("X.MTS", b"nope"),
                         "mts_no_cube_marker")
        self.assertEqual(triage.classify_failure("X.VRL", b"nope"),
                         "vrl_unparsed")

    def test_scan_counts_and_cli_json(self):
        import mas_tool
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Locations" / "Track"
            root.mkdir(parents=True)
            entries = [
                mas_tool.Entry(name="BAD.GMT", offset=0, size=32, zsize=0,
                               type=0, flags=0, data=b"not a gmt" * 4),
            ]
            mas_tool.write_archive(root / "Track.mas", entries, mas_type=0)
            result = triage.scan_root(Path(td) / "Locations",
                                      max_archives=1, sample_per_archive=5)
            self.assertEqual(result["archives_scanned"], 1)
            self.assertEqual(result["members_sampled"], 1)
            self.assertEqual(result["failed"], 1)
            self.assertEqual(result["failure_classes"],
                             {"unknown_signature": 1})
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = triage.main([
                    "--root", str(Path(td) / "Locations"),
                    "--max-archives", "1", "--sample-per-archive", "2",
                    "--json"])
            self.assertEqual(code, 0)
            parsed = json.loads(buf.getvalue())
            self.assertEqual(len(parsed["families"]), 1)


if __name__ == "__main__":
    unittest.main()
