import os
import random
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import mas_tool  # noqa: E402


def make_entries():
    return [
        mas_tool.Entry(name="a.txt", offset=0, size=0, zsize=0, data=b"hello"),
        mas_tool.Entry(name="b.bin", offset=0, size=0, zsize=0, data=b"\x00\x01\x02\x03" * 50),
        mas_tool.Entry(name="c.bmp", offset=0, size=0, zsize=0, data=b"BM" + b"Z" * 200),
    ]


class MasToolTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp")
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_roundtrip_type0(self):
        arc = self.dir / "t.gtr"
        mas_tool.write_archive(arc, make_entries(), mas_type=0)
        mtype, entries = mas_tool.read_archive(arc)
        self.assertEqual(mtype, 0)
        self.assertEqual([e.name for e in entries], ["a.txt", "b.bin", "c.bmp"])
        self.assertEqual(entries[0].data, b"hello")
        self.assertEqual(entries[1].data, b"\x00\x01\x02\x03" * 50)

    def test_type0_tries_smaller_stream_before_storing_raw(self):
        # Synthetic near-incompressible bytes: default zlib expands them,
        # while the bounded alternate encoding is one byte below raw size.
        data = bytearray(random.Random(29).randbytes(512))
        data[29:58] = b"\0" * 29
        data = bytes(data)
        self.assertGreaterEqual(len(zlib.compress(data)), len(data))
        arc = self.dir / "alternate.gtr"
        mas_tool.write_archive(arc, [mas_tool.Entry(
            name="alternate.bmp", offset=0, size=0, zsize=0, data=data)],
            mas_type=0)
        mtype, entries = mas_tool.read_archive(arc)
        self.assertEqual(mtype, 0)
        self.assertEqual(entries[0].data, data)
        self.assertEqual(entries[0].size, 512)
        self.assertLess(entries[0].zsize, entries[0].size)

    def _raw_type0_types(self, arc):
        import struct
        data = Path(arc).read_bytes()
        count, = struct.unpack_from("<l", data, 16)
        return [struct.unpack_from("<I", data, 24 + i * 256)[0] for i in range(count)]

    def test_type0_file_type_preserved(self):
        # The type-0 record's leading u32 is a file-type field the game
        # dispatches on; rewriting an archive must not zero it.
        arc = self.dir / "types.gtr"
        entries = [
            mas_tool.Entry(name="mesh.gmt", offset=0, size=0, zsize=0, data=b"g", type=17),
            mas_tool.Entry(name="tex.dds", offset=0, size=0, zsize=0, data=b"d", type=567),
            mas_tool.Entry(name="pic.tga", offset=0, size=0, zsize=0, data=b"t", type=20),
        ]
        mas_tool.write_archive(arc, entries, mas_type=0)
        self.assertEqual(self._raw_type0_types(arc), [17, 567, 20])
        _, read_back = mas_tool.read_archive(arc)
        self.assertEqual([e.type for e in read_back], [17, 567, 20])

    def test_type0_remaps_invalid_source_texture_kind(self):
        arc = self.dir / "mixed.gtr"
        entries = [
            mas_tool.Entry(name="src52.dds", offset=0, size=0, zsize=0,
                           data=b"d", type=52),
            mas_tool.Entry(name="src50.dds", offset=0, size=0, zsize=0,
                           data=b"d", type=50),
            mas_tool.Entry(name="valid23.dds", offset=0, size=0, zsize=0,
                           data=b"d", type=23),
            mas_tool.Entry(name="flag55.dds", offset=0, size=0, zsize=0,
                           data=b"d", type=2103),
            mas_tool.Entry(name="mesh.gmt", offset=0, size=0, zsize=0,
                           data=b"g", type=17),
        ]
        mas_tool.write_archive(arc, entries, mas_type=0)
        _, read_back = mas_tool.read_archive(arc)
        by_name = {e.name: e.type for e in read_back}
        self.assertEqual(by_name["src52.dds"], 55)
        self.assertEqual(by_name["src50.dds"], 55)
        self.assertEqual(by_name["valid23.dds"], 23)
        self.assertEqual(by_name["flag55.dds"], 2103)
        self.assertEqual(by_name["mesh.gmt"], 17)

    def test_type0_file_type_inferred_for_fresh_entries(self):
        arc = self.dir / "infer.gtr"
        entries = [
            mas_tool.Entry(name="m.gmt", offset=0, size=0, zsize=0, data=b"g"),
            mas_tool.Entry(name="t.dds", offset=0, size=0, zsize=0, data=b"d"),
            mas_tool.Entry(name="p.tga", offset=0, size=0, zsize=0, data=b"t"),
            mas_tool.Entry(name="b.bmp", offset=0, size=0, zsize=0, data=b"b"),
            mas_tool.Entry(name="n.txt", offset=0, size=0, zsize=0, data=b"n"),
        ]
        mas_tool.write_archive(arc, entries, mas_type=0)
        self.assertEqual(self._raw_type0_types(arc), [17, 55, 20, 18, 0])

    def test_type0_file_types_survive_real_archive_roundtrip(self):
        src = CORPUS_ROOT / "GTLSteam/GameData/Locations/Anderstorp/Anderstorp.gtl"
        if not src.exists():
            self.skipTest("GTLSteam sample not present")
        mtype, entries = mas_tool.read_archive(src)
        if mtype != 0:
            self.skipTest("sample is not a type-0 archive")
        out = self.dir / "anderstorp.gtr"
        mas_tool.write_archive(out, entries, mas_type=mtype)
        self.assertEqual(self._raw_type0_types(out), self._raw_type0_types(src))
        _, e2 = mas_tool.read_archive(out)
        self.assertEqual([e.type for e in e2], [e.type for e in entries])

    def test_create_list_extract_cli(self):
        src = self.dir / "src"
        src.mkdir()
        (src / "one.txt").write_bytes(b"one")
        (src / "two.bin").write_bytes(b"two")
        arc = self.dir / "arc.gtr"
        self.assertEqual(mas_tool.main(["create", str(arc), str(src / "one.txt"), str(src / "two.bin")]), 0)
        mtype, entries = mas_tool.read_archive(arc)
        self.assertEqual(mtype, 0)
        self.assertEqual([e.name for e in entries], ["one.txt", "two.bin"])
        out = self.dir / "out"
        self.assertEqual(mas_tool.main(["extract", str(arc), "-o", str(out)]), 0)
        self.assertEqual((out / "one.txt").read_bytes(), b"one")
        self.assertEqual((out / "two.bin").read_bytes(), b"two")

    def test_add_update_delete(self):
        src = self.dir / "src"
        src.mkdir()
        (src / "a.txt").write_bytes(b"a1")
        (src / "b.txt").write_bytes(b"b1")
        (src / "a2.txt").write_text("ignored", encoding="utf-8")
        arc = self.dir / "arc.gtr"
        mas_tool.write_archive(arc, [mas_tool.Entry(name="a.txt", offset=0, size=0, zsize=0, data=b"old")], mas_type=0)

        self.assertEqual(mas_tool.main(["add", str(arc), str(src / "b.txt")]), 0)
        _, entries = mas_tool.read_archive(arc)
        self.assertEqual([e.name for e in entries], ["a.txt", "b.txt"])

        (src / "a.txt").write_bytes(b"new")
        self.assertEqual(mas_tool.main(["update", str(arc), str(src / "a.txt")]), 0)
        _, entries = mas_tool.read_archive(arc)
        self.assertEqual(entries[0].data, b"new")

        self.assertEqual(mas_tool.main(["delete", str(arc), "b.txt"]), 0)
        _, entries = mas_tool.read_archive(arc)
        self.assertEqual([e.name for e in entries], ["a.txt"])

    def test_add_rejects_duplicate_update_requires_existing(self):
        arc = self.dir / "arc.gtr"
        f = self.dir / "x.txt"
        f.write_bytes(b"x")
        mas_tool.write_archive(arc, [mas_tool.Entry(name="x.txt", offset=0, size=0, zsize=0, data=b"1")], mas_type=0)
        # main() reports operational errors as exit code 2, not exceptions.
        self.assertEqual(mas_tool.main(["add", str(arc), str(f)]), 2)
        f2 = self.dir / "y.txt"
        f2.write_bytes(b"y")
        self.assertEqual(mas_tool.main(["update", str(arc), str(f2)]), 2)

    def test_delete_missing_returns_nonzero(self):
        arc = self.dir / "arc.gtr"
        mas_tool.write_archive(arc, make_entries(), mas_type=0)
        rc = mas_tool.main(["delete", str(arc), "nope.bin"])
        self.assertEqual(rc, 1)

    def test_type1x_petrobras_signature_preserved(self):
        # Observed: Petrobras de Marcas MAS archives use the documented MAS_TYPE1X
        # signature (same type-1 layout, different first 6 bytes); rewriting must
        # preserve the original signature.
        src = CORPUS_ROOT / "CopaPetrobrasdeMarcas/Gamedata/Scripts/pits.mas"
        if not src.exists():
            self.skipTest("CopaPetrobrasdeMarcas corpus not present")
        sig = mas_tool.read_signature(src)
        self.assertEqual(sig, mas_tool.MAS_TYPE1X)
        mtype, entries = mas_tool.read_archive(src)
        self.assertEqual(mtype, 1)
        out = self.dir / "pits_type1x.mas"
        mas_tool.write_archive(out, entries, mas_type=mtype, signature=sig)
        self.assertEqual(mas_tool.read_signature(out), sig)
        m2, e2 = mas_tool.read_archive(out)
        self.assertEqual(m2, mtype)
        self.assertEqual([e.name for e in e2], [e.name for e in entries])
        for a, b in zip(entries, e2):
            self.assertEqual(a.data, b.data, a.name)

    def test_type1x_archives_in_copa_corpus(self):
        import glob
        corpus = CORPUS_ROOT / "CopaPetrobrasdeMarcas"
        arcs = [Path(p) for p in glob.glob(str(corpus / "**" / "*"), recursive=True)
                if os.path.isfile(p) and Path(p).suffix.lower() == ".mas"]
        if not arcs:
            self.skipTest("CopaPetrobrasdeMarcas corpus not present")
        self.assertEqual(len(arcs), 50)
        for arc in arcs:
            sig = mas_tool.read_signature(arc)
            self.assertEqual(sig, mas_tool.MAS_TYPE1X, arc)
            mtype, entries = mas_tool.read_archive(arc)
            self.assertEqual(mtype, 1, arc)
            self.assertGreater(len(entries), 0, arc)

    def test_real_gtr_gtl_roundtrip_if_present(self):
        candidates = [
            CORPUS_ROOT / "GTR2Steam/GameData/Teams/24H/BMW M3GTR Teams/BMW_M3GTR_CPIT.gtr",
            CORPUS_ROOT / "GTLSteam/GameData/Locations/Anderstorp/Anderstorp.gtl",
        ]
        present = [p for p in candidates if p.exists()]
        if not present:
            self.skipTest("GTR2Steam/GTLSteam sample files not present")
        for src in present:
            mtype, entries = mas_tool.read_archive(src)
            out = self.dir / src.name
            mas_tool.write_archive(out, entries, mas_type=mtype)
            m2, e2 = mas_tool.read_archive(out)
            self.assertEqual(mtype, m2)
            self.assertEqual(len(entries), len(e2))
            for a, b in zip(entries, e2):
                self.assertEqual(a.name, b.name)
                self.assertEqual(a.data, b.data)


    def test_member_cache_invalidates_on_update(self):
        """The bounded decompressed-member cache follows mtime changes."""
        source = None
        for path in Path(__file__).resolve().parents[1].parent.glob(
                "CopaPetrobrasdeMarcas/**/*.mas"):
            source = path
            break
        if source is None:
            self.skipTest("no GSC archive")
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "cache.mas"
            target.write_bytes(source.read_bytes())
            first = mas_tool.read_archive(target)[1][0].data
            self.assertEqual(mas_tool.read_archive(target)[1][0].data, first)
            target.write_bytes(source.read_bytes())
            # Force a distinct mtime so the cache key changes.
            import os
            import time
            newer = time.time() + 2
            os.utime(target, (newer, newer))
            self.assertEqual(mas_tool.read_archive(target)[1][0].data, first)

    def test_cli_missing_file_returns_clear_error(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, str(ROOT / "mas_tool.py"), "list", "/no/such/file.mas"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("No such file or directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_invalid_archive_returns_clear_error(self):
        import subprocess
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.mas"
            bad.write_bytes(b"not an exe")
            result = subprocess.run(
                [sys.executable, str(ROOT / "mas_tool.py"), "list", str(bad)],
                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("unsupported MAS signature", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
