"""Tests for the single-bone ISI ANM decoder."""
import glob
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import anm_format  # noqa: E402
import mas_tool  # noqa: E402


def _anm_samples(root, limit=None):
    for p in glob.glob(str(CORPUS_ROOT / root / "**" / "*"), recursive=True):
        if not p.lower().endswith((".mas", ".exe", ".gtr", ".gtl", ".bmw")):
            continue
        try:
            _, entries = mas_tool.read_archive(p)
        except Exception:
            continue
        for e in entries:
            if e.name.lower().endswith(".anm") and e.data:
                yield e.name, e.data
                if limit is not None:
                    limit -= 1
                    if limit <= 0:
                        return


class AnmFormatTest(unittest.TestCase):
    def test_single_bone_corpus(self):
        if not (CORPUS_ROOT / 'F1C').is_dir():
            self.skipTest("F1C corpus not present")
        checked = 0
        for name, data in _anm_samples("F1C", 200):
            if struct.unpack_from("<I", data, 28)[0] != 1:
                continue
            with self.subTest(name=name):
                anm = anm_format.read_anm(data)
                self.assertEqual(anm.version, 1)
                self.assertGreater(len(anm.keys), 0)
                times = [k.time for k in anm.keys]
                self.assertEqual(times, sorted(times))
                for k in anm.keys:
                    self.assertAlmostEqual(
                        sum(x * x for x in k.quaternion) ** 0.5, 1.0, places=1)
                checked += 1
                if checked >= 8:
                    break
        self.assertGreater(checked, 0)

    def test_multi_bone_corpus(self):
        if not (CORPUS_ROOT / 'NT2003').is_dir():
            self.skipTest("NT2003 corpus not present")
        checked = 0
        for name, data in _anm_samples("NT2003", 200):
            if struct.unpack_from("<I", data, 28)[0] <= 1:
                continue
            with self.subTest(name=name):
                anm = anm_format.read_anm(data)
                self.assertGreater(len(anm.bones), 1)
                self.assertGreater(sum(len(b.keys) for b in anm.bones), 0)
                for b in anm.bones:
                    self.assertTrue(b.name)
                    self.assertTrue(all(b.keys[i].time < b.keys[i+1].time
                                        for i in range(len(b.keys)-1)))
                checked += 1
                if checked >= 5:
                    break
        self.assertGreater(checked, 0)

    def test_cli(self):
        sample = next(((n, d) for n, d in _anm_samples("F1C", 200)
                       if struct.unpack_from("<I", d, 28)[0] == 1), None)
        if sample is None:
            self.skipTest("single-bone ANM not present")
        import io
        import tempfile
        from contextlib import redirect_stdout
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "sample.ANM"
            p.write_bytes(sample[1])
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = anm_format.main([str(p)])
            self.assertEqual(rc, 0)
            self.assertIn("keys=", buf.getvalue())

    def test_cli_missing_file_returns_clear_error(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, str(ROOT / "anm_format.py"), "/no/such/file.anm"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("No such file or directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


class AnmF1EraLayoutTest(unittest.TestCase):
    """F1-era ANMs use [time, pos, quat] with the first header at +32."""

    def test_f1_2002_anm_names_and_times(self):
        from corpus_paths import CORPUS_ROOT
        import mas_tool
        root = CORPUS_ROOT / "F12002"
        if not root.is_dir():
            self.skipTest("F1 2002 corpus not present")
        data = None
        for archive in sorted(root.rglob("*")):
            if not (archive.is_file() and archive.suffix.lower() == ".mas"):
                continue
            _mtype, entries = mas_tool.read_archive(archive)
            for entry in entries:
                if (getattr(entry, "data", None)
                        and entry.name.upper() == "F0PRRJZCAA.ANM"):
                    data = entry.data
                    break
            if data:
                break
        if data is None:
            self.skipTest("sample ANM not found")
        anm = anm_format.read_anm(data)
        self.assertEqual(len(anm.bones), anm.bone_count)
        self.assertIn("RSHOULDER", [b.name for b in anm.bones])
        self.assertNotIn("", [b.name for b in anm.bones][:8])
        last = anm.bones[0].keys[-1].time
        self.assertGreater(last, 0.0)
        self.assertLess(last, anm.duration + 1.0)
        self.assertEqual(anm_format.validate_anm(anm), [])


if __name__ == "__main__":
    unittest.main()
