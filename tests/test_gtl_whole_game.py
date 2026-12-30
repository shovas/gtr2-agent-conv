"""Whole-game GT Legends -> GTR2 driver (normal tier)."""
import contextlib
import io
import json
import hashlib
import struct
import sys
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import gtl_whole_game as driver  # noqa: E402
import gmt_format  # noqa: E402
import gmt_layout  # noqa: E402
import mas_tool  # noqa: E402
import rf1_whole_game  # noqa: E402


def _archive(path: Path, members: dict[str, bytes]) -> None:
    mas_tool.write_archive(path, [
        mas_tool.Entry(name=name, offset=0, size=len(data), zsize=0, data=data)
        for name, data in members.items()], mas_type=0)


def _material_gmt(texture: str) -> bytes:
    header = bytearray(0x174)
    struct.pack_into('<I', header, 0, 0x174)
    header[gmt_layout.MAGIC_OFF_NEW:gmt_layout.MAGIC_OFF_NEW + 16] = gmt_format.GMT_MAGIC
    struct.pack_into('<II', header, 0x16C, 0, 0x174)
    tail = struct.pack('<HHI', 0, 0, 1)
    rec = bytearray(gmt_format.MATERIAL_TEXCOUNT_OFF + 4 + 172)
    rec[:4] = b'ROAD'
    struct.pack_into('<I', rec, gmt_format.MATERIAL_FLAGS_OFF, 0x68900003)
    for level, name in enumerate(('L0NOLIGHTING', 'L1USEVERTEXONLY', 'L2DIFFUSET0')):
        off = gmt_format.MATERIAL_SHADER_OFF + level * gmt_format.MATERIAL_SHADER_STRIDE
        rec[off:off + len(name)] = name.encode('ascii')
    struct.pack_into('<I', rec, gmt_format.MATERIAL_TEXCOUNT_OFF, 1)
    off = gmt_format.MATERIAL_TEXCOUNT_OFF + 4
    rec[off:off + len(texture)] = texture.encode('ascii')
    struct.pack_into('<III', rec, off + 64, 0x18, 0xFFFFFFFF, 1)
    return bytes(header) + tail + bytes(rec)


def _dds_bytes(marker: bytes) -> bytes:
    header = bytearray(128)
    header[:4] = b'DDS '
    struct.pack_into('<I', header, 4, 124)
    struct.pack_into('<II', header, 12, 4, 4)
    struct.pack_into('<I', header, 76, 32)
    header[84:88] = b'DXT1'
    return bytes(header) + marker.ljust(8, b'\0')[:8]


class GtlWholeGameTest(unittest.TestCase):
    def test_opt_in_gtl_stock_truck_alias_reports_distinct_provenance(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR') or '/tmp') as td:
            base = Path(td)
            source = base / 'source' / 'Locations' / 'One'
            source.mkdir(parents=True)
            (source / 'One.trk').write_text(
                'MASFile=Geo.gtl\nMASFile=teammaps.gtl\n'
                'Instance=Road\n{\n  MeshFile=Road.GMT\n  HATTarget=True\n}\n',
                encoding='latin-1')
            _archive(source / 'Geo.gtl', {
                'Road.GMT': _material_gmt('OBJ_TRUCKA.TGA')})
            shared = source.parent / 'shared'
            shared.mkdir()
            source_dds = _dds_bytes(b'gtl-source')
            _archive(shared / 'teammaps.gtl', {'OBJ_TRUCKA.DDS': source_dds})
            originals = {p: p.read_bytes() for p in (source / 'Geo.gtl',
                                                       shared / 'teammaps.gtl')}
            stock = base / 'stock' / 'GTR2Steam/GameData/Locations/shared'
            stock.mkdir(parents=True)
            stock_dds = _dds_bytes(b'gtr2-stock')
            _archive(stock / 'TeamMaps2.GTR', {'OBJ_TRUCKA.DDS': stock_dds})
            _archive(stock / 'Misc.GTR', {'MISC.DDS': b'stock'})
            out = base / 'out'
            with mock.patch.object(rf1_whole_game, 'CORPUS_ROOT', base / 'stock'):
                report, validation = driver.convert_one(
                    source, out, {}, {'teammaps2.gtr', 'misc.gtr'},
                    stock_teammaps2_truck_aliases=True)
            self.assertTrue(validation['ok'], validation)
            post = report['texture_extension_postpass']
            self.assertFalse(post['source_backed'])
            self.assertEqual((post['fields_remapped'], post['stock_fields_remapped']),
                             (1, 1))
            self.assertEqual(post['aliases'], [])
            self.assertEqual(len(post['stock_aliases']), 1)
            alias = post['stock_aliases'][0]
            self.assertEqual(alias['stock_sha256'], hashlib.sha256(stock_dds).hexdigest())
            self.assertEqual(alias['source_sha256'], hashlib.sha256(source_dds).hexdigest())
            self.assertNotEqual(alias['stock_sha256'], alias['source_sha256'])
            _mt, entries = mas_tool.read_archive(out / 'Geo.gtr')
            parsed = gmt_format.parse_gmt('Road.GMT', entries[0].data)
            self.assertEqual([r['name'] for mat in parsed.materials
                              for r in gmt_format.material_texture_records(mat)],
                             ['OBJ_TRUCKA.DDS'])
            for path, data in originals.items():
                self.assertEqual(path.read_bytes(), data)

    def test_discovery_excludes_shared(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Locations"
            (root / "Track").mkdir(parents=True)
            (root / "Track" / "a.trk").write_bytes(b"x")
            (root / "shared").mkdir()
            (root / "shared" / "b.trk").write_bytes(b"y")
            self.assertEqual([p.name for p in driver.discover(root)], ["Track"])

    def test_fingerprint_tracks_modules(self):
        version, modules = driver._fingerprint()
        self.assertNotEqual(version, "e3b0c44298fc1c14" + "0" * 48)
        self.assertIn("gtl_to_gtr2", modules)
        self.assertIn("gtl_whole_game", modules)
        self.assertIn("rf1_whole_game", modules)

    def test_convert_one_reports_source_backed_dds_without_mutating_gtl(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR') or '/tmp') as td:
            base = Path(td)
            source = base / 'source' / 'One'
            source.mkdir(parents=True)
            (source / 'One.trk').write_text(
                'MASFile=Geo.gtl\nMASFile=Map.gtl\nMASFile=teammaps.gtl\n'
                'Instance=Road\n{\n  MeshFile=Road.GMT\n  HATTarget=True\n}\n',
                encoding='latin-1')
            _archive(source / 'Geo.gtl', {'Road.GMT': _material_gmt('ROAD.TGA')})
            _archive(source / 'Map.gtl', {'ROAD.DDS': b'gtl-road-dds'})
            original = {p.name: p.read_bytes() for p in source.iterdir() if p.is_file()}

            stock = base / 'stock' / 'GTR2Steam/GameData/Locations/shared'
            stock.mkdir(parents=True)
            _archive(stock / 'TeamMaps2.GTR', {'OTHER.DDS': b'stock'})
            _archive(stock / 'Misc.GTR', {'MISC.DDS': b'stock'})
            out = base / 'out' / 'Locations' / 'One'
            with mock.patch.object(rf1_whole_game, 'CORPUS_ROOT', base / 'stock'):
                report, validation = driver.convert_one(
                    source, out, {}, {'teammaps2.gtr', 'misc.gtr'})

            self.assertTrue(validation['ok'], validation)
            post = report['source_backed_texture_extension_postpass']
            self.assertEqual((post['archives_changed'], post['fields_remapped']), (1, 1))
            alias = post['aliases'][0]
            self.assertEqual((alias['from'], alias['to'].lower()),
                             ('road.tga', 'road.dds'))
            self.assertEqual(alias['source_sha256'],
                             hashlib.sha256(b'gtl-road-dds').hexdigest())
            self.assertEqual(alias['source_sha256'], alias['target_sha256'])
            _mt, geo_entries = mas_tool.read_archive(out / 'Geo.gtr')
            converted = gmt_format.parse_gmt('Road.GMT', geo_entries[0].data)
            textures = [r['name'] for m in converted.materials
                        for r in gmt_format.material_texture_records(m)]
            self.assertEqual(textures, ['ROAD.DDS'])
            _mt, map_entries = mas_tool.read_archive(out / 'Map.gtr')
            self.assertEqual(map_entries[0].data, b'gtl-road-dds')
            for name, content in original.items():
                self.assertEqual((source / name).read_bytes(), content)

    def test_real_corpus_two_tracks_with_resume(self):
        source = CORPUS_ROOT / "GTLSteam" / "GameData"
        if not (Path(source) / "Locations" / "Anderstorp").is_dir():
            self.skipTest("GTLSteam corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            target = Path(td) / "out"
            first = io.StringIO()
            with contextlib.redirect_stdout(first):
                code = driver.main([str(source), str(target), "--only",
                                    "Anderstorp", "--only", "Imola"])
            self.assertEqual(code, 0, first.getvalue())
            summary = json.loads(first.getvalue())
            self.assertEqual((summary["items"], summary["converted"],
                              summary["invalid"], summary["errors"]),
                             (2, 2, 0, 0))
            report = json.loads((target / driver._REPORT).read_text())
            self.assertTrue(all(e["validation"]["ok"] for e in report["results"]))

            second = io.StringIO()
            with contextlib.redirect_stdout(second):
                code = driver.main([str(source), str(target), "--only",
                                    "Anderstorp", "--only", "Imola"])
            self.assertEqual(code, 0)
            resumed = json.loads(second.getvalue())
            self.assertEqual((resumed["converted"], resumed["skipped"]), (0, 2))

    def test_cli_bad_target_returns_clear_error(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, str(ROOT / "gtl_whole_game.py"),
             "/no/such/src", "/no/such/dst"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("gtl_whole_game:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_corrupt_manifest_returns_clear_error(self):
        import subprocess
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "src" / "Locations"
            src.mkdir(parents=True)
            out = Path(td) / "out"
            out.mkdir()
            (out / driver._MANIFEST).write_text("not json", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "gtl_whole_game.py"), str(src.parent), str(out)],
                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("gtl_whole_game:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
