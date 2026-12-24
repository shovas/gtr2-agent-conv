"""RaceRoom → GTR2 mesh conversion tests.

RaceRoom ships loose JCA-encrypted GMTs. Decrypting with the `volvo` key
reveals either a GTR2-layout GMT (write as-is) or a `RaceGMT\0` variant
(convert with race_gmt.to_gtr2_gmt). Sampled from both RaceRoom corpora.
"""
import struct
import sys
from pathlib import Path

import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from corpus_paths import CORPUS_ROOT  # noqa: E402
import gmt_format  # noqa: E402
from raceroom_to_gtr2 import (  # noqa: E402
    apply_stage_name_remaps, convert_bytes, decrypt_gmt)


class RaceRoomConversionTest(unittest.TestCase):
    def test_imola_gtr2_layout_normalizes_tiers_and_flags(self):
        """RaceRoom GTR2-layout GMTs get contiguous tiers and non-stock flags cleared."""
        src = (CORPUS_ROOT / "RaceRoomTheGame2" / "GameData" / "Locations"
               / "Imola_2008" / "Models" / "pitwall01.gmt")
        if not src.is_file():
            self.skipTest("RaceRoom2 Imola pitwall01.gmt corpus not present")
        template = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
                    / "M-FPDriver2.gmt").read_bytes()
        import gmt_layout
        dec = decrypt_gmt(src.read_bytes())
        self.assertIsNotNone(dec)
        obj_off = struct.unpack_from("<I", dec, 0)[0]
        tail = dec[obj_off:]
        _h0, _h1, count = struct.unpack_from("<HHI", tail, 0)
        starts = gmt_format._find_material_starts(tail, count)
        parsed = gmt_format.parse_gmt("pitwall01.gmt", data=dec)
        mat, start = next((m, s) for m, s in zip(parsed.materials, starts)
                          if m.name.upper() == "WALLPIT")
        # Source has known-bad non-contiguous tiers.
        self.assertEqual(struct.unpack_from("<II", tail, start + gmt_layout.MAT_T1_OFF), (0, 1))
        self.assertEqual(struct.unpack_from("<II", tail, start + gmt_layout.MAT_T2_OFF), (1, 0))
        self.assertEqual(struct.unpack_from("<II", tail, start + gmt_layout.MAT_T3_OFF), (0, 4))
        out, action = convert_bytes(dec, template)
        self.assertEqual(action, "gtr2-layout")
        self.assertIsNotNone(out)
        obj2 = struct.unpack_from("<I", out, 0)[0]
        tail2 = out[obj2:]
        starts2 = gmt_format._find_material_starts(tail2, count)
        parsed2 = gmt_format.parse_gmt("pitwall01.gmt", data=out)
        for mat2, s2 in zip(parsed2.materials, starts2):
            t1 = struct.unpack_from("<II", tail2, s2 + gmt_layout.MAT_T1_OFF)
            t2 = struct.unpack_from("<II", tail2, s2 + gmt_layout.MAT_T2_OFF)
            t3 = struct.unpack_from("<II", tail2, s2 + gmt_layout.MAT_T3_OFF)
            self.assertEqual(t2[0], t1[0] + t1[1], mat2.name)
            if t3[1]:
                self.assertEqual(t3[0], t2[0] + t2[1], mat2.name)
            flags = struct.unpack_from("<I", tail2, s2 + gmt_layout.MAT_FLAGS_OFF)[0]
            self.assertEqual(flags & 0x20000, 0, (mat2.name, hex(flags)))

    def test_imola_shadow_stage_remaps_only_with_zero_tail(self):
        src = (CORPUS_ROOT / "RaceRoomTheGame2" / "GameData" / "Locations"
               / "Imola_2008" / "Models" / "RMBL01.gmt")
        if not src.is_file():
            self.skipTest("RaceRoom2 Imola RMBL01.gmt corpus not present")
        dec = decrypt_gmt(src.read_bytes())
        self.assertIsNotNone(dec)
        data = dec
        obj_off, _flags, _magic = struct.unpack_from("<II16s", data, 0)
        tail = data[obj_off:]
        _h0, _h1, count = struct.unpack_from("<HHI", tail, 0)
        starts = gmt_format._find_material_starts(tail, count)
        parsed = gmt_format.parse_gmt("RMBL01.gmt", data)
        targets = [(m, s) for m, s in zip(parsed.materials, starts)
                   if any(st.name.upper() == "L2BUMPSPECMAPT0SHADOW"
                          for st in m.stages)]
        self.assertTrue(targets)
        out, changes = apply_stage_name_remaps(data)
        self.assertTrue(changes)
        self.assertEqual(len(out), len(data))
        parsed_out = gmt_format.parse_gmt("out.gmt", out)
        for material in parsed_out.materials:
            self.assertNotIn("L2BUMPSPECMAPT0SHADOW",
                             [st.name.upper() for st in material.stages])
        # A non-zero stage tail must not be remapped.
        material, start = targets[0]
        stage = next(st for st in material.stages
                     if st.name.upper() == "L2BUMPSPECMAPT0SHADOW")
        cur = bytearray(data)
        field = (obj_off + start + gmt_format.MATERIAL_SHADER_OFF
                 + stage.index * gmt_format.MATERIAL_SHADER_STRIDE)
        cur[field + 64] = 1
        out2, changes2 = apply_stage_name_remaps(bytes(cur))
        self.assertFalse(any(c["material"] == material.name
                             for c in changes2))
        parsed_cur = gmt_format.parse_gmt("cur.gmt", bytes(cur))
        parsed_out2 = gmt_format.parse_gmt("out2.gmt", out2)
        for m0, m1 in zip(parsed_cur.materials, parsed_out2.materials):
            if m0.name == material.name:
                self.assertIn("L2BUMPSPECMAPT0SHADOW",
                              [st.name.upper() for st in m1.stages])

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
