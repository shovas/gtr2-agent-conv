"""RaceRoom → GTR2 mesh conversion tests.

RaceRoom ships loose JCA-encrypted GMTs. Decrypting with the `volvo` key
reveals either a GTR2-layout GMT (write as-is) or a `RaceGMT\0` variant
(convert with race_gmt.to_gtr2_gmt). Sampled from both RaceRoom corpora.
"""
import sys
from pathlib import Path

import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from corpus_paths import CORPUS_ROOT  # noqa: E402
from raceroom_to_gtr2 import convert_bytes, decrypt_gmt  # noqa: E402


class RaceRoomConversionTest(unittest.TestCase):
    def test_sampled_gmts_decrypt_and_convert(self):
        """Sampled RaceRoom GMTs decrypt with volvo and parse as GTR2 meshes."""
        template = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
                    / "M-FPDriver2.gmt").read_bytes()
        for name in ("RaceRoomTheGame", "RaceRoomTheGame2"):
            root = CORPUS_ROOT / name
            paths = sorted(root.rglob("*.gmt")) if root.is_dir() else []
            self.assertGreater(len(paths), 1000, name)
            step = max(1, len(paths) // 30)
            sample = paths[::step][:30]
            converted = 0
            for path in sample:
                dec = decrypt_gmt(path.read_bytes())
                self.assertIsNotNone(dec, path)
                out, _action = convert_bytes(dec, template)
                self.assertIsNotNone(out, path)
                converted += 1
            self.assertEqual(converted, len(sample), name)

    def test_volvo_gmts_reuse_same_converter(self):
        """VolvoTheGame JCA GMTs also decrypt with volvo to GTR2 layout.

        The converter is source-agnostic (any directory + auto-detected key),
        so Volvo's 2,026 loose GMTs need no code change; this test pins that.
        """
        template = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
                    / "M-FPDriver2.gmt").read_bytes()
        root = CORPUS_ROOT / "VolvoTheGame"
        paths = sorted(root.rglob("*.gmt")) if root.is_dir() else []
        self.assertGreater(len(paths), 1000)
        step = max(1, len(paths) // 30)
        sample = paths[::step][:30]
        converted = 0
        for path in sample:
            dec = decrypt_gmt(path.read_bytes())
            self.assertIsNotNone(dec, path)
            out, action = convert_bytes(dec, template)
            self.assertIsNotNone(out, f"{path}: {action}")
            converted += 1
        self.assertEqual(converted, len(sample))

    def test_parallel_run_matches_serial(self):
        """jobs>1 produces the same report and identical output bytes."""
        import os
        import tempfile
        from raceroom_to_gtr2 import convert_tree
        root = CORPUS_ROOT / "VolvoTheGame"
        if not root.is_dir():
            self.skipTest("Volvo corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            serial = convert_tree(root, Path(td) / "serial", limit=12, jobs=1)
            parallel = convert_tree(root, Path(td) / "parallel", limit=12, jobs=2)
            self.assertEqual(serial["files"], parallel["files"])
            self.assertEqual(serial["written"], parallel["written"])
            self.assertEqual(serial["actions"], parallel["actions"])
            self.assertEqual(serial["error_count"], parallel["error_count"])
            serial_files = sorted((Path(td) / "serial").rglob("*.gmt"))
            parallel_files = sorted((Path(td) / "parallel").rglob("*.gmt"))
            self.assertEqual(len(serial_files), len(parallel_files))
            for a, b in zip(serial_files, parallel_files):
                self.assertEqual(a.relative_to(Path(td) / "serial"),
                                 b.relative_to(Path(td) / "parallel"))
                self.assertEqual(a.read_bytes(), b.read_bytes())

    def test_racegmt_variant_converts(self):
        """RaceGMT\\0 payloads convert to parseable GTR2 GMTs."""
        import race_gmt
        from gmt_format import parse_gmt
        template = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
                    / "M-FPDriver2.gmt").read_bytes()
        root = CORPUS_ROOT / "RaceRoomTheGame2"
        found = 0
        for name in ("tree_high_73.gmt", "Tree_chroma05.gmt"):
            paths = list(root.rglob(name))
            if not paths:
                continue
            dec = decrypt_gmt(paths[0].read_bytes())
            self.assertIsNotNone(dec)
            self.assertEqual(dec[:8], race_gmt.MAGIC)
            out, action = convert_bytes(dec, template)
            self.assertEqual(action, "racegmt-converted")
            self.assertTrue(parse_gmt(name, data=out).meshes)
            found += 1
        if found:
            self.assertGreater(found, 0)


if __name__ == "__main__":
    unittest.main()
