"""Whole-game rFactor -> GTR2 driver (normal tier)."""
import contextlib
import hashlib
import io
import json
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
import gmt_format  # noqa: E402
import gmt_layout  # noqa: E402
import mas_tool  # noqa: E402
import text_convert  # noqa: E402

import rf1_whole_game as driver  # noqa: E402


def _material_gmt(*textures: str) -> bytes:
    """A self-contained, parseable new-layout GMT with active texture fields."""
    header = bytearray(0x174)
    struct.pack_into('<I', header, 0, 0x174)
    header[gmt_layout.MAGIC_OFF_NEW:gmt_layout.MAGIC_OFF_NEW + 16] = gmt_format.GMT_MAGIC
    struct.pack_into('<II', header, 0x16C, 0, 0x174)
    tail = bytearray(struct.pack('<HHI', 0, 0, 1))
    rec = bytearray(gmt_format.MATERIAL_TEXCOUNT_OFF + 4 + 172 * len(textures))
    rec[:4] = b'ROAD'
    struct.pack_into('<I', rec, gmt_format.MATERIAL_FLAGS_OFF, 0x68900003)
    for level, name in enumerate(('L0NOLIGHTING', 'L1USEVERTEXONLY', 'L2DIFFUSET0')):
        offset = gmt_format.MATERIAL_SHADER_OFF + level * gmt_format.MATERIAL_SHADER_STRIDE
        rec[offset:offset + len(name)] = name.encode('ascii')
    struct.pack_into('<I', rec, gmt_format.MATERIAL_TEXCOUNT_OFF, len(textures))
    offset = gmt_format.MATERIAL_TEXCOUNT_OFF + 4
    for texture in textures:
        rec[offset:offset + len(texture)] = texture.encode('ascii')
        struct.pack_into('<III', rec, offset + 64, 0x18, 0xFFFFFFFF, 1)
        offset += 172
    return bytes(header) + bytes(tail) + bytes(rec)


def _archive(path: Path, entries: dict[str, bytes]) -> None:
    mas_tool.write_archive(path, [
        mas_tool.Entry(name=name, offset=0, size=len(data), zsize=0, data=data)
        for name, data in entries.items()], mas_type=0)


def _gmt_textures(path: Path) -> list[str]:
    _mt, entries = mas_tool.read_archive(path)
    gmt = next(e for e in entries if e.name.lower().endswith('.gmt'))
    parsed = gmt_format.parse_gmt(gmt.name, gmt.data)
    return [r['name'] for m in parsed.materials
            for r in gmt_format.material_texture_records(m)]


def _stock_misc(root: Path, members=None) -> Path:
    misc = root / 'GTR2Steam/GameData/Locations/shared/Misc.GTR'
    misc.parent.mkdir(parents=True, exist_ok=True)
    _archive(misc, members or {'STOCK.DDS': b'stock'})
    return misc


def _dds_bytes(marker: bytes) -> bytes:
    header = bytearray(128)
    header[:4] = b'DDS '
    struct.pack_into('<I', header, 4, 124)
    struct.pack_into('<II', header, 12, 4, 4)
    struct.pack_into('<I', header, 76, 32)
    header[84:88] = b'DXT1'
    return bytes(header) + marker.ljust(8, b'\0')[:8]


class Rf1WholeGameTest(unittest.TestCase):
    def test_opt_in_stock_teammaps2_truck_alias_is_separate_and_fail_closed(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR') or '/tmp') as td:
            base = Path(td)
            source = base / 'source' / 'Locations' / 'One'
            source.mkdir(parents=True)
            shared = source.parent / 'shared'
            shared.mkdir()
            source_dds = _dds_bytes(b'gtl-source')
            stock_dds = _dds_bytes(b'gtr2-stock')
            _archive(source / 'Geo.mas', {'Road.GMT': _material_gmt(
                'OBJ_TRUCKA.TGA', 'NOTTRUCK.TGA')})
            _archive(shared / 'teammaps.gtl', {'OBJ_TRUCKA.DDS': source_dds})
            stock = base / 'stock'
            team = stock / 'GTR2Steam/GameData/Locations/shared/TeamMaps2.GTR'
            team.parent.mkdir(parents=True)
            _archive(team, {'OBJ_TRUCKA.DDS': stock_dds,
                            'NOTTRUCK.DDS': _dds_bytes(b'nontruck')})

            def make_output(name: str, *, competing: bool = False) -> Path:
                out = base / name
                out.mkdir()
                (out / 'One.trk').write_text(
                    'MASFile=Geo.gtr\nMASFile=teammaps2.gtr\n'
                    + ('MASFile=Map.gtr\n' if competing else ''), encoding='latin-1')
                _archive(out / 'Geo.gtr', {'Road.GMT': _material_gmt(
                    'OBJ_TRUCKA.TGA', 'NOTTRUCK.TGA')})
                if competing:
                    _archive(source / 'Map.mas', {'OBJ_TRUCKA.DDS': _dds_bytes(b'local-source')})
                    _archive(out / 'Map.gtr', {'OBJ_TRUCKA.DDS': _dds_bytes(b'changed-output')})
                return out

            def apply(out: Path) -> dict:
                with mock.patch.object(driver, 'CORPUS_ROOT', stock):
                    return driver._rf1_texture_extension_postpass(
                        source, out, (), stock_teammaps2_truck_aliases=True)

            off = make_output('off')
            with mock.patch.object(driver, 'CORPUS_ROOT', stock):
                default = driver._rf1_texture_extension_postpass(source, off, ())
            self.assertEqual(_gmt_textures(off / 'Geo.gtr'),
                             ['OBJ_TRUCKA.TGA', 'NOTTRUCK.TGA'])
            self.assertNotIn('stock_aliases', default)

            positive = make_output('positive')
            report = apply(positive)
            self.assertEqual(_gmt_textures(positive / 'Geo.gtr'),
                             ['OBJ_TRUCKA.DDS', 'NOTTRUCK.TGA'])
            self.assertEqual((report['stock_fields_remapped'], len(report['stock_aliases'])),
                             (1, 1))
            self.assertFalse(report['source_backed'])
            self.assertEqual(report['aliases'], [])
            alias = report['stock_aliases'][0]
            self.assertEqual(alias['stock_sha256'], hashlib.sha256(stock_dds).hexdigest())
            self.assertEqual(alias['source_sha256'], hashlib.sha256(source_dds).hexdigest())
            self.assertNotEqual(alias['stock_sha256'], alias['source_sha256'])
            self.assertFalse(alias['source_equals_stock'])
            self.assertIn('fidelity', alias['fidelity_caveat'])

            for label, members in (
                    ('exact', {'OBJ_TRUCKA.DDS': stock_dds,
                               'OBJ_TRUCKA.TGA': b'exact-stock'}),
                    ('unreadable', None), ('absent', None),
                    ('duplicate', {'OBJ_TRUCKA.DDS': stock_dds})):
                if label == 'unreadable':
                    team.write_bytes(b'broken archive')
                elif label == 'absent':
                    team.unlink(missing_ok=True)
                else:
                    _archive(team, members)
                duplicate = team.with_name('teammaps2.gtr')
                if label == 'duplicate':
                    _archive(duplicate, {'OBJ_TRUCKA.DDS': stock_dds})
                out = make_output(label)
                result = apply(out)
                self.assertEqual(_gmt_textures(out / 'Geo.gtr')[0], 'OBJ_TRUCKA.TGA', label)
                self.assertEqual(result['stock_fields_remapped'], 0, label)
                duplicate.unlink(missing_ok=True)

            _archive(team, {'OBJ_TRUCKA.DDS': stock_dds})
            competing = make_output('competing', competing=True)
            result = apply(competing)
            self.assertEqual(_gmt_textures(competing / 'Geo.gtr')[0], 'OBJ_TRUCKA.TGA')
            self.assertEqual(result['stock_fields_remapped'], 0)
            self.assertEqual(result['aliases'], [])
    def test_source_backed_texture_aliases_preserve_nested_layout(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR') or '/tmp') as td:
            source = Path(td) / 'source' / 'Locations' / 'One'
            layout = source / 'Variant'
            layout.mkdir(parents=True)
            (layout / 'Variant.SCN').write_text(
                'MASFile=Geo.mas\nMASFile=Map.mas\nMASFile=Other.mas\n'
                'MeshFile=Road.GMT\n', encoding='latin-1')
            _archive(source / 'Geo.mas', {'Road.GMT': _material_gmt(
                'ROAD.TGA', 'ABSENT.BMP', 'AMBIG.TGA', 'KEEP.TGA')})
            _archive(source / 'Map.mas', {'ROAD.DDS': b'road-dds',
                                          'AMBIG.DDS': b'ambig-one',
                                          'KEEP.TGA': b'keep-old',
                                          'KEEP.DDS': b'keep-new'})
            _archive(source / 'Other.mas', {'AMBIG.DDS': b'ambig-two'})
            source_hashes = {p.name: p.read_bytes() for p in source.glob('*.mas')}
            out = Path(td) / 'out' / 'Locations' / 'One'
            stock = Path(td) / 'stock'
            _stock_misc(stock)
            with mock.patch.object(driver, 'CORPUS_ROOT', stock):
                report, validation = driver.convert_one(source, out, {}, (), set())
            self.assertIn('problem_count', validation)
            self.assertTrue((out / 'Variant' / 'Variant.trk').is_file())
            self.assertEqual(_gmt_textures(out / 'Geo.gtr'),
                             ['ROAD.DDS', 'ABSENT.BMP', 'AMBIG.TGA', 'KEEP.TGA'])
            post = report['rf1_texture_extension_postpass']
            self.assertEqual((post['archives_changed'], post['fields_remapped']), (1, 1))
            alias = next(a for a in post['aliases'] if a['from'] == 'road.tga')
            self.assertEqual((alias['to'].lower(), alias['source_member'].lower()),
                             ('road.dds', 'road.dds'))
            self.assertEqual(len(post['changed_members']), 1)
            self.assertEqual(post['changed_members'][0]['field_count'], 1)
            self.assertNotEqual(post['changed_members'][0]['before_sha256'],
                                post['changed_members'][0]['after_sha256'])
            self.assertTrue(any(s.get('texture') == 'ambig.tga' for s in post['skipped']))
            for p in source.glob('*.mas'):
                self.assertEqual(p.read_bytes(), source_hashes[p.name])
            # The same original name in a proven stock Misc mount must prevent
            # a DDS substitution, even when the source map has that DDS.
            _stock_misc(stock, {'ROAD.TGA': b'stock-road'})
            out_stock = Path(td) / 'stock_case' / 'Locations' / 'One'
            with mock.patch.object(driver, 'CORPUS_ROOT', stock):
                stock_report, _ = driver.convert_one(source, out_stock, {}, (), set())
            self.assertEqual(_gmt_textures(out_stock / 'Geo.gtr')[0], 'ROAD.TGA')
            self.assertEqual(stock_report['rf1_texture_extension_postpass']['fields_remapped'], 0)

    def test_alias_must_be_mounted_in_every_layout_using_geometry(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR') or '/tmp') as td:
            source = Path(td) / 'source' / 'Locations' / 'One'
            a = source / 'A'
            b = source / 'B'
            a.mkdir(parents=True)
            b.mkdir()
            (a / 'A.SCN').write_text('MASFile=Geo.mas\nMASFile=Map.mas\n'
                                      'MeshFile=Road.GMT\n', encoding='latin-1')
            (b / 'B.SCN').write_text('MASFile=Geo.mas\nMeshFile=Road.GMT\n',
                                    encoding='latin-1')
            _archive(source / 'Geo.mas', {'Road.GMT': _material_gmt('ROAD.TGA')})
            _archive(source / 'Map.mas', {'ROAD.DDS': b'road-dds'})
            out = Path(td) / 'out' / 'Locations' / 'One'
            stock = Path(td) / 'stock'
            _stock_misc(stock)
            with mock.patch.object(driver, 'CORPUS_ROOT', stock):
                report, _validation = driver.convert_one(source, out, {}, (), set())
            self.assertEqual(_gmt_textures(out / 'Geo.gtr'), ['ROAD.TGA'])
            self.assertEqual(report['rf1_texture_extension_postpass']['fields_remapped'], 0)

    def test_readable_stock_sky_mount_allows_alias_but_exact_stock_name_blocks(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR') or '/tmp') as td:
            source = Path(td) / 'source' / 'Locations' / 'One'
            layout = source / 'A'
            layout.mkdir(parents=True)
            (layout / 'A.SCN').write_text(
                'MASFile=Geo.mas\nMASFile=Map.mas\n'
                'MASFile=Skies_North.gtr\nMeshFile=Road.GMT\n',
                encoding='latin-1')
            _archive(source / 'Geo.mas', {'Road.GMT': _material_gmt('ROAD.TGA')})
            _archive(source / 'Map.mas', {'ROAD.DDS': b'road-dds'})
            stock = Path(td) / 'stock'
            _stock_misc(stock)
            sky = stock / 'GTR2Steam/GameData/Locations/shared/Skies_North.gtr'
            _archive(sky, {'DAY.GMT': b'stock-day'})
            out = Path(td) / 'out'
            text_convert.convert_tree(source, out)
            with mock.patch.object(driver, 'CORPUS_ROOT', stock):
                positive = driver._rf1_texture_extension_postpass(source, out, ())
            self.assertEqual(_gmt_textures(out / 'Geo.gtr'), ['ROAD.DDS'])
            self.assertEqual(positive['fields_remapped'], 1)
            self.assertEqual(positive['aliases'][0]['source_member'], 'ROAD.DDS')

            _archive(sky, {'ROAD.TGA': b'stock-road'})
            blocked = Path(td) / 'blocked'
            text_convert.convert_tree(source, blocked)
            with mock.patch.object(driver, 'CORPUS_ROOT', stock):
                negative = driver._rf1_texture_extension_postpass(source, blocked, ())
            self.assertEqual(_gmt_textures(blocked / 'Geo.gtr'), ['ROAD.TGA'])
            self.assertEqual(negative['fields_remapped'], 0)

            sky.unlink()
            unreadable = Path(td) / 'unreadable'
            text_convert.convert_tree(source, unreadable)
            with mock.patch.object(driver, 'CORPUS_ROOT', stock):
                refused = driver._rf1_texture_extension_postpass(source, unreadable, ())
            self.assertEqual(_gmt_textures(unreadable / 'Geo.gtr'), ['ROAD.TGA'])
            self.assertTrue(any(row['reason'] == 'co_mounted_archive_unattributed_or_unreadable'
                                for row in refused['skipped']))

    def test_stock_teammaps2_mount_is_required_and_vetoes_exact_name(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR') or '/tmp') as td:
            base = Path(td)
            source = base / 'source'
            source.mkdir()
            _archive(source / 'Geo.mas', {'Road.GMT': _material_gmt('ROAD.TGA')})
            _archive(source / 'Map.mas', {'ROAD.DDS': b'source-road-dds'})
            stock = base / 'stock'
            _stock_misc(stock)
            team = stock / 'GTR2Steam/GameData/Locations/shared/TeamMaps2.GTR'

            def make_output(name: str) -> Path:
                out = base / name
                out.mkdir()
                (out / 'One.trk').write_text(
                    'MASFile=Geo.gtr\nMASFile=Map.gtr\n'
                    'MASFile=teammaps2.gtr\n', encoding='latin-1')
                _archive(out / 'Geo.gtr', {'Road.GMT': _material_gmt('ROAD.TGA')})
                _archive(out / 'Map.gtr', {'ROAD.DDS': b'source-road-dds'})
                return out

            _archive(team, {'OTHER.DDS': b'stock'})
            positive = make_output('positive')
            with mock.patch.object(driver, 'CORPUS_ROOT', stock):
                allowed = driver._rf1_texture_extension_postpass(source, positive, ())
            self.assertEqual(_gmt_textures(positive / 'Geo.gtr'), ['ROAD.DDS'])
            self.assertEqual(allowed['fields_remapped'], 1)
            self.assertEqual(allowed['aliases'][0]['source_sha256'],
                             allowed['aliases'][0]['target_sha256'])

            _archive(team, {'ROAD.TGA': b'exact-stock-road'})
            vetoed = make_output('vetoed')
            with mock.patch.object(driver, 'CORPUS_ROOT', stock):
                blocked = driver._rf1_texture_extension_postpass(source, vetoed, ())
            self.assertEqual(_gmt_textures(vetoed / 'Geo.gtr'), ['ROAD.TGA'])
            self.assertEqual(blocked['fields_remapped'], 0)

            team.unlink()
            absent = make_output('absent')
            with mock.patch.object(driver, 'CORPUS_ROOT', stock):
                refused = driver._rf1_texture_extension_postpass(source, absent, ())
            self.assertEqual(_gmt_textures(absent / 'Geo.gtr'), ['ROAD.TGA'])
            self.assertEqual(refused['fields_remapped'], 0)
            self.assertTrue(any(row['reason'] == 'co_mounted_archive_unattributed_or_unreadable'
                                for row in refused['skipped']))

    def test_unreadable_co_mounted_archive_blocks_alias(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR') or '/tmp') as td:
            source = Path(td) / 'source' / 'Locations' / 'One'
            layout = source / 'A'
            layout.mkdir(parents=True)
            (layout / 'A.SCN').write_text('MASFile=Geo.mas\nMASFile=Map.mas\n'
                                          'MASFile=Other.mas\nMeshFile=Road.GMT\n',
                                          encoding='latin-1')
            _archive(source / 'Geo.mas', {'Road.GMT': _material_gmt('ROAD.TGA')})
            _archive(source / 'Map.mas', {'ROAD.DDS': b'road-dds'})
            _archive(source / 'Other.mas', {'OTHER.DDS': b'other'})
            out = Path(td) / 'out'
            text_convert.convert_tree(source, out)
            (out / 'Other.gtr').write_bytes(b'broken archive')
            stock = Path(td) / 'stock'
            _stock_misc(stock)
            with mock.patch.object(driver, 'CORPUS_ROOT', stock):
                report = driver._rf1_texture_extension_postpass(source, out, ())
            self.assertEqual(_gmt_textures(out / 'Geo.gtr'), ['ROAD.TGA'])
            self.assertEqual(report['fields_remapped'], 0)
            self.assertTrue(any(s['reason'] == 'co_mounted_archive_unattributed_or_unreadable'
                                for s in report['skipped']))

    def test_changed_dds_payload_lacks_exact_source_provenance(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR') or '/tmp') as td:
            source = Path(td) / 'source' / 'Locations' / 'One'
            layout = source / 'A'
            layout.mkdir(parents=True)
            (layout / 'A.SCN').write_text('MASFile=Geo.mas\nMASFile=Map.mas\n'
                                          'MeshFile=Road.GMT\n', encoding='latin-1')
            _archive(source / 'Geo.mas', {'Road.GMT': _material_gmt('ROAD.TGA')})
            _archive(source / 'Map.mas', {'ROAD.DDS': b'road-source'})
            out = Path(td) / 'out'
            text_convert.convert_tree(source, out)
            _archive(out / 'Map.gtr', {'ROAD.DDS': b'changed-output'})
            stock = Path(td) / 'stock'
            _stock_misc(stock)
            with mock.patch.object(driver, 'CORPUS_ROOT', stock):
                report = driver._rf1_texture_extension_postpass(source, out, ())
            self.assertEqual(_gmt_textures(out / 'Geo.gtr'), ['ROAD.TGA'])
            self.assertEqual(report['fields_remapped'], 0)
            self.assertFalse(report['aliases'])

    def test_run_deltas_highlight_new_problems(self):
        prior = {"track:Alpha": {"status": "converted",
                                "report": {"unresolved_refs": ["old.dds"]},
                                "validation": {"errors": []}}}
        results = [
            {"key": "track:Alpha", "status": "converted",
             "report": {"unresolved_refs": ["old.dds", "new.dds"],
                        "failed_meshes": ["bad.gmt"]},
             "validation": {"errors": []}},
            {"key": "track:Alpha", "status": "skipped"},
            {"key": "track:Beta", "status": "invalid", "report": {},
             "validation": {"errors": ["bad GMT"]}},
            {"key": "track:Gamma", "status": "converted", "report": {},
             "validation": {"errors": []}},
        ]
        deltas = driver._run_deltas(prior, results)
        self.assertEqual(deltas["track:Alpha"]["unresolved_refs"], ["new.dds"])
        self.assertEqual(deltas["track:Alpha"]["failed_meshes"], ["bad.gmt"])
        self.assertEqual(deltas["track:Beta"]["validation_errors"], ["bad GMT"])
        self.assertEqual(deltas["track:Beta"]["status"], "invalid")
        self.assertTrue(deltas["track:Beta"]["new_item"])
        self.assertEqual(deltas["track:Gamma"], {"new_item": True})
        self.assertNotIn("track:Alpha", [k for k, d in deltas.items()
                                        if d.get("new_item")])

    def test_discovery_and_stamp(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Locations"
            first = root / "One" / "Variant"
            first.mkdir(parents=True)
            (first / "a.SCN").write_bytes(b"x")
            (root / "Empty").mkdir(parents=True)
            found = driver.discover(root)
            self.assertEqual([p.name for p in found], ["One"])
            stamp_a = driver._source_stamp(first)
            (first / "b.txt").write_bytes(b"y")
            self.assertNotEqual(driver._source_stamp(first), stamp_a)

    def test_discovery_accepts_trk_locations(self):
        """GTR2-era locations declare .trk directly (GTL, BMW M3 Challenge)."""
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Locations"
            trk_dir = root / "Nuerburgring"
            trk_dir.mkdir(parents=True)
            (trk_dir / "GPNuerburgring.trk").write_bytes(b"x")
            scn_dir = root / "Joesville"
            scn_dir.mkdir()
            (scn_dir / "Joesville.SCN").write_bytes(b"y")
            self.assertEqual({p.name for p in driver.discover(root)},
                             {"Nuerburgring", "Joesville"})

    def test_shared_archives_include_bmw_archives(self):
        """BMW M3 Challenge stores shared assets as .bmw archives."""
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Locations"
            root.mkdir(parents=True)
            (root / "teammaps.bmw").write_bytes(b"x")
            (root / "commonmaps.mas").write_bytes(b"y")
            trk_dir = root / "Track"
            trk_dir.mkdir()
            (trk_dir / "Track.trk").write_bytes(b"z")
            found = {p.name.lower() for p in driver._shared_archives(root)}
            self.assertEqual(found, {"teammaps.bmw", "commonmaps.mas"})

    def test_shared_archives_include_sibling_folders(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Locations"
            root.mkdir(parents=True)
            (root / "commonmaps.mas").write_bytes(b"x")
            sibling = root / "ReizaCommon"
            sibling.mkdir()
            (sibling / "AdPackStockcar.MAS").write_bytes(b"y")
            track = root / "Track"
            track.mkdir()
            (track / "a.SCN").write_bytes(b"z")
            found = {p.name.lower() for p in driver._shared_archives(root)}
            self.assertEqual(found, {"commonmaps.mas", "adpackstockcar.mas"})

    def test_shared_archives_missing_root_returns_empty(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            missing = Path(td) / "Locations"
            self.assertEqual(driver._shared_archives(missing), ())

    def test_pipeline_fingerprint_is_stable(self):
        first, modules = driver._pipeline_fingerprint()
        self.assertEqual(first, driver._pipeline_fingerprint()[0])
        self.assertIn("rf1_whole_game", modules)
        self.assertIn("text_convert", modules)

    def test_postpass_cross_track_masfiles_reclassifies_resolved(self):
        results = [
            {"key": "track:A", "status": "invalid",
             "validation": {"ok": False, "problem_count": 1,
                            "problems": ["/out/A/A.trk: unresolved MASFile: B.gtr"]}},
            {"key": "track:B", "status": "converted",
             "validation": {"ok": True, "problems": [], "problem_count": 0}},
        ]
        manifest = {
            "track:A": {"stamp": "s", "version": "v", "ok": False,
                        "report": {}, "validation": results[0]["validation"]},
            "track:B": {"stamp": "s", "version": "v", "ok": True,
                        "report": {}, "validation": results[1]["validation"]},
        }
        known = {"b.gtr"}
        invalid, converted = driver._postpass_cross_track_masfiles(
            results, manifest, known, 1, 1)
        self.assertEqual((invalid, converted), (0, 2))
        self.assertEqual(results[0]["status"], "converted")
        self.assertTrue(results[0]["validation"]["ok"])
        self.assertTrue(manifest["track:A"]["ok"])

    def test_postpass_cross_track_masfiles_keeps_unresolved(self):
        results = [{"key": "track:A", "status": "invalid",
                    "validation": {"ok": False, "problem_count": 1,
                                   "problems": ["/out/A/A.trk: unresolved MASFile: missing.gtr"]}}]
        manifest = {"track:A": {"stamp": "s", "version": "v", "ok": False,
                                "report": {}, "validation": results[0]["validation"]}}
        invalid, converted = driver._postpass_cross_track_masfiles(
            results, manifest, set(), 1, 0)
        self.assertEqual((invalid, converted), (1, 0))
        self.assertEqual(results[0]["status"], "invalid")

    def test_real_corpus_two_locations_with_resume(self):
        source = CORPUS_ROOT / "RF1Vanilla" / "GameData"
        if not (Path(source) / "Locations" / "Joesville").is_dir():
            self.skipTest("RF1Vanilla corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            target = Path(td) / "out"
            first = io.StringIO()
            with contextlib.redirect_stdout(first):
                code = driver.main([str(source), str(target), "--only",
                                    "Joesville", "--only", "Barcelona"])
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
                                    "Joesville", "--only", "Barcelona"])
            self.assertEqual(code, 0)
            resumed = json.loads(second.getvalue())
            self.assertEqual((resumed["converted"], resumed["skipped"]), (0, 2))

    def test_cli_bad_target_returns_clear_error(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, str(ROOT / "rf1_whole_game.py"),
             "/no/such/src", "/no/such/dst"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("rf1_whole_game:", result.stderr)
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
                [sys.executable, str(ROOT / "rf1_whole_game.py"), str(src.parent), str(out)],
                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("rf1_whole_game:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
