"""Automobilista track package assembly (normal tier).

Builds a bounded GTR2-style track directory from a real AMS location and
verifies the synthesized TRK, the SimBin AIW and the converted archives.
Skips when the corpus is absent.
"""
import os
import hashlib
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from corpus_paths import CORPUS_ROOT  # noqa: E402
import track_to_gtr2  # noqa: E402
import scgt_track_to_gtr2  # noqa: E402
import mas_tool  # noqa: E402
import gmt_format  # noqa: E402
import gmt_layout  # noqa: E402
import simbin_text_tool as stt  # noqa: E402

AMS = CORPUS_ROOT / "Automobilista" / "GameData" / "Locations" / "Ibarra"


def _alias_fixture_gmt(texture: str) -> bytes:
    """Minimal parseable GMT whose one active field can be extension aliased."""
    header = bytearray(0x174)
    struct.pack_into('<I', header, 0, 0x174)
    header[gmt_layout.MAGIC_OFF_NEW:gmt_layout.MAGIC_OFF_NEW + 16] = gmt_format.GMT_MAGIC
    struct.pack_into('<II', header, 0x16C, 0, 0x174)
    record = bytearray(gmt_format.MATERIAL_TEXCOUNT_OFF + 4 + 172)
    record[:4] = b'ROAD'
    struct.pack_into('<I', record, gmt_format.MATERIAL_FLAGS_OFF, 0x68900003)
    for level, name in enumerate(('L0NOLIGHTING', 'L1USEVERTEXONLY', 'L2DIFFUSET0')):
        offset = gmt_format.MATERIAL_SHADER_OFF + level * gmt_format.MATERIAL_SHADER_STRIDE
        record[offset:offset + len(name)] = name.encode('ascii')
    struct.pack_into('<I', record, gmt_format.MATERIAL_TEXCOUNT_OFF, 1)
    offset = gmt_format.MATERIAL_TEXCOUNT_OFF + 4
    record[offset:offset + len(texture)] = texture.encode('ascii')
    struct.pack_into('<III', record, offset + 64, 0x18, 0xFFFFFFFF, 1)
    return bytes(header) + struct.pack('<HHI', 0, 0, 1) + bytes(record)


def _alias_fixture_archive(path: Path, members: dict[str, bytes]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    mas_tool.write_archive(path, [
        mas_tool.Entry(name=name, offset=0, size=len(data), zsize=0,
                       type=0, flags=0, data=data)
        for name, data in members.items()], mas_type=0)


def _alias_fixture_convert(source: Path, destination: Path, **_kwargs) -> dict:
    destination.write_bytes(source.read_bytes())
    return {'converted': 0, 'copied': 1, 'failed': 0, 'written': 1,
            'skipped_by_limit': 0}


class AmsTrackPackageTest(unittest.TestCase):
    def test_source_backed_dds_cli_requires_exact_only_and_flat_output(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            location = root / 'Locations' / 'One'
            layout = location / 'A'
            layout.mkdir(parents=True)
            target = root / 'out'
            with mock.patch('sys.stderr'):
                self.assertEqual(track_to_gtr2.main([
                    str(location), str(layout), str(target),
                    '--source-backed-dds']), 2)
                self.assertEqual(track_to_gtr2.main([
                    str(location), str(layout), str(target),
                    '--source-backed-dds', '--exact-source-only',
                    '--content-dir', str(root / 'shared')]), 2)
            self.assertFalse(target.exists())

    def test_source_backed_dds_cli_uses_location_and_external_archive_provenance(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            location = root / 'Locations' / 'One'
            layout = location / 'A'
            layout.mkdir(parents=True)
            (layout / 'A.scn').write_text(
                'CUBEASF\nMASFile=Geo.mas\nMASFile=Map.mas\n'
                'MeshFile=Road.GMT\n', encoding='latin-1')
            _alias_fixture_archive(location / 'Geo.mas', {
                'Road.GMT': _alias_fixture_gmt('ROAD.TGA')})
            _alias_fixture_archive(location.parent / 'Map.mas', {
                'ROAD.DDS': b'road-dds'})
            stock = root / 'stock'
            _alias_fixture_archive(
                stock / 'GTR2Steam/GameData/Locations/shared/Misc.GTR',
                {'STOCK.DDS': b'stock'})
            out = root / 'out'
            report_path = root / 'report.json'
            with (mock.patch('track_to_gtr2.convert_mas',
                             side_effect=_alias_fixture_convert),
                  mock.patch('track_to_gtr2._gtr2_track_template', return_value=None),
                  mock.patch('track_to_gtr2._ship_track_template_textures', return_value=[]),
                  mock.patch('rf1_whole_game.CORPUS_ROOT', stock),
                  mock.patch('sys.stdout')):
                self.assertEqual(track_to_gtr2.main([
                    str(location), str(layout), str(out),
                    '--exact-source-only', '--source-backed-dds',
                    '--report', str(report_path)]), 0)
            report = json.loads(report_path.read_text())
            self.assertEqual(report['source_backed_dds']['fields_remapped'], 1,
                             report['source_backed_dds'])
            alias = report['source_backed_dds']['aliases'][0]
            self.assertEqual(alias['to'].lower(), 'road.dds')
            self.assertEqual(Path(alias['source_archive']), location.parent / 'Map.mas')
            self.assertEqual(alias['source_sha256'], hashlib.sha256(b'road-dds').hexdigest())
            self.assertEqual(alias['target_sha256'], alias['source_sha256'])
            _mt, entries = mas_tool.read_archive(out / 'Geo.gtr')
            gmt = next(entry for entry in entries if entry.name == 'Road.GMT')
            parsed = gmt_format.parse_gmt(gmt.name, gmt.data)
            self.assertEqual(
                [r['name'] for material in parsed.materials
                 for r in gmt_format.material_texture_records(material)],
                ['ROAD.DDS'])
            self.assertIn('complete', report['texture_resolution'],
                          report['texture_resolution'])
            self.assertTrue(report['texture_resolution']['complete'])

    def test_source_backed_dds_respects_exact_name_in_stock_sky_mount(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            location = root / 'Locations' / 'One'
            layout = location / 'A'
            layout.mkdir(parents=True)
            (layout / 'A.scn').write_text(
                'CUBEASF\nMASFile=Geo.mas\nMASFile=Map.mas\n'
                'MASFile=Skies_central.gtr\nMeshFile=Road.GMT\n',
                encoding='latin-1')
            _alias_fixture_archive(location / 'Geo.mas', {
                'Road.GMT': _alias_fixture_gmt('ROAD.TGA')})
            _alias_fixture_archive(location.parent / 'Map.mas', {
                'ROAD.DDS': b'road-dds'})
            stock = root / 'stock'
            _alias_fixture_archive(
                stock / 'GTR2Steam/GameData/Locations/shared/Skies_central.gtr',
                {'ROAD.TGA': b'stock-road'})
            out = root / 'out'
            with (mock.patch('track_to_gtr2.convert_mas',
                             side_effect=_alias_fixture_convert),
                  mock.patch('track_to_gtr2._gtr2_track_template', return_value=None),
                  mock.patch('track_to_gtr2._ship_track_template_textures', return_value=[]),
                  mock.patch('rf1_whole_game.CORPUS_ROOT', stock)):
                report = track_to_gtr2.build(
                    location, layout, out, exact_source_only=True,
                    source_backed_dds=True)
            self.assertEqual(report['source_backed_dds']['fields_remapped'], 0)
            _mt, entries = mas_tool.read_archive(out / 'Geo.gtr')
            gmt = next(entry for entry in entries if entry.name == 'Road.GMT')
            parsed = gmt_format.parse_gmt(gmt.name, gmt.data)
            self.assertEqual(
                [r['name'] for material in parsed.materials
                 for r in gmt_format.material_texture_records(material)],
                ['ROAD.TGA'])

    def test_source_backed_dds_duplicate_archive_name_fails_closed(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            location = root / 'Locations' / 'One'
            layout = location / 'A'
            layout.mkdir(parents=True)
            (layout / 'A.trk').write_text('CUBEASF\n', encoding='latin-1')
            _alias_fixture_archive(location / 'Geo.mas', {'ONE.DDS': b'one'})
            _alias_fixture_archive(layout / 'Geo.mas', {'TWO.DDS': b'two'})
            with mock.patch('track_to_gtr2.convert_mas',
                            side_effect=_alias_fixture_convert):
                with self.assertRaisesRegex(ValueError, 'duplicate archive name'):
                    track_to_gtr2.build(
                        location, layout, root / 'out',
                        exact_source_only=True, source_backed_dds=True)

    def test_exact_source_only_build_option_forwards_and_enables_resolution(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td).resolve()
            location = root / "GameData" / "Locations" / "Pilot"
            layout = location / "Pilot"
            layout.mkdir(parents=True)
            with mock.patch(
                    "track_material_closure.resolve_package_active_textures",
                    return_value={"exact_source_only": True}) as resolver:
                report = track_to_gtr2.build(
                    location, layout, root / "out", exact_source_only=True)
            resolver.assert_called_once()
            self.assertTrue(resolver.call_args.kwargs["exact_source_only"])
            self.assertTrue(report["texture_resolution"]["exact_source_only"])

    def test_census_archive_identity_is_exact_and_root_guarded(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td).resolve()
            archive = root / "GameData" / "Locations" / "Pilot" / "Mesh.mas"
            archive.parent.mkdir(parents=True)
            archive.write_bytes(b"fixture")
            identity = track_to_gtr2._census_archive_identity(
                archive, "PilotRoot", root)
            self.assertEqual(identity, {
                "source_root_id": "PilotRoot",
                "source_archive_relative": "GameData/Locations/Pilot/Mesh.mas",
            })
            self.assertEqual(track_to_gtr2._census_archive_identity(
                archive, None, None), {})
            with self.assertRaisesRegex(ValueError, "outside census root"):
                track_to_gtr2._census_archive_identity(
                    archive, "DifferentRoot", root / "Elsewhere")

    def test_build_forwards_exact_census_identity_to_member_outcomes(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td).resolve()
            location = root / "GameData" / "Locations" / "Pilot"
            layout = location / "Pilot"
            layout.mkdir(parents=True)
            (layout / "Pilot.trk").write_text(
                "CUBEASF\nMASFile=Mesh.mas\n", encoding="latin-1")
            mas_tool.write_archive(location / "Mesh.mas", [
                mas_tool.Entry(name="TEX.BMP", offset=0, size=6, zsize=0,
                               type=0, flags=0, data=b"BMdata")], mas_type=0)
            report = track_to_gtr2.build(
                location, layout, root / "out", source_root_id="PilotRoot",
                source_root=root)
            member = report["mas"]["Mesh.mas"]["member_outcomes"][0]
            self.assertEqual(member["record_id"],
                             "PilotRoot|member|GameData/Locations/Pilot/Mesh.mas|0")
            self.assertEqual(member["disposition"], "copied")

    def test_reused_archive_exports_exact_but_unassessed_member_outcomes(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td).resolve()
            location = root / "GameData" / "Locations" / "Pilot"
            layout = location / "Pilot"
            layout.mkdir(parents=True)
            (layout / "Pilot.trk").write_text(
                "CUBEASF\nMASFile=Mesh.mas\n", encoding="latin-1")
            mas_tool.write_archive(location / "Mesh.mas", [
                mas_tool.Entry(name="TEX.BMP", offset=0, size=6, zsize=0,
                               type=0, flags=0, data=b"BMdata")], mas_type=0)
            content_dir = root / "shared"
            first = track_to_gtr2.build(
                location, layout, root / "first", content_dir=content_dir,
                source_root_id="PilotRoot", source_root=root)
            self.assertFalse(first["mas"]["Mesh.mas"].get("reused", False))

            second = track_to_gtr2.build(
                location, layout, root / "second", content_dir=content_dir,
                source_root_id="PilotRoot", source_root=root)
            reused = second["mas"]["Mesh.mas"]
            self.assertTrue(reused["reused"])
            self.assertEqual(reused["member_outcomes_status"], "not_assessed")
            self.assertEqual(reused["member_outcomes"], [{
                "member_index": 0, "source_member": "TEX.BMP",
                "disposition": "reused_unverified", "target_member": None,
                "record_id": "PilotRoot|member|GameData/Locations/Pilot/Mesh.mas|0",
            }])

    def test_same_name_archive_alias_exports_unassessed_member_identities(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td).resolve()
            location = root / "GameData" / "Locations" / "Pilot"
            layout = location / "Pilot"
            layout.mkdir(parents=True)
            (layout / "Pilot.trk").write_text("CUBEASF\n", encoding="latin-1")
            for archive, member_name in (
                    (location / "Mesh.mas", "ROOT.BMP"),
                    (layout / "Mesh.mas", "LAYOUT.BMP")):
                mas_tool.write_archive(archive, [mas_tool.Entry(
                    name=member_name, offset=0, size=6, zsize=0,
                    type=0, flags=0, data=b"BMdata")], mas_type=0)

            report = track_to_gtr2.build(
                location, layout, root / "out", source_root_id="PilotRoot",
                source_root=root)
            aliases = report["archive_aliases"]
            self.assertEqual(len(aliases), 1)
            self.assertEqual(aliases[0]["disposition"], "same_name_unverified")
            self.assertEqual(aliases[0]["member_outcomes_status"], "not_assessed")
            self.assertEqual(aliases[0]["member_outcomes"][0]["record_id"],
                             "PilotRoot|member|GameData/Locations/Pilot/Pilot/Mesh.mas|0")

    def test_bounded_package_has_trk_aiw_and_archives(self):
        if not (AMS / "Ibarra" / "Ibarra.AIW").is_file():
            self.skipTest("Automobilista Ibarra corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            target = Path(td) / "out"
            report = track_to_gtr2.build(
                AMS, AMS / "Ibarra", target, limit=3)
            self.assertEqual(report["trk"], "Ibarra.trk")
            trk = (target / "Ibarra.trk").read_text(encoding="latin-1")
            self.assertIn("SearchPath=GameData\\Locations\\Ibarra", trk)
            self.assertIn("MASFile=", trk)
            aiw = stt.parse_aiw((target / "Ibarra.AIW").read_text(errors="replace"))
            self.assertGreater(len(aiw.waypoints), 100)
            archives = sorted(target.glob("*.gtr"))
            self.assertTrue(archives, "no .gtr archive written")
            for archive in archives:
                mtype, entries = mas_tool.read_archive(archive)
                self.assertEqual(mtype, 0, archive)
                self.assertGreater(len(entries), 0, archive)
            converted = sum(m["converted"] for m in report["mas"].values())
            self.assertGreater(converted, 0)
            self.assertEqual(sum(m["failed"] for m in report["mas"].values()), 0)

    def test_tc2000_uses_its_own_scn(self):
        """TC 2000 layouts ship an SCN, which must drive the TRK instead of synthesis."""
        loc = CORPUS_ROOT / "TC2000" / "GameData" / "Locations" / "Viedma"
        if not (loc / "Viedma" / "Viedma.SCN").is_file():
            self.skipTest("TC 2000 Viedma corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            target = Path(td) / "out"
            report = track_to_gtr2.build(loc, loc / "Viedma", target, limit=2)
            self.assertEqual(report["scn_source"], "Viedma.SCN")
            trk = (target / "Viedma.trk").read_text(encoding="latin-1")
            self.assertIn("MASFile=Viedma.gtr", trk)
            self.assertIn("SearchPath=GameData\\Locations\\Viedma", trk)

    def test_parallel_jobs_match_serial(self):
        """jobs>1 produces the same report and GMT bytes as a serial run."""
        loc = CORPUS_ROOT / "SimuladorTopRace2009" / "GameData" / "Locations" / "Concordia"
        if not (loc / "Concordia" / "Concordia.SCN").is_file():
            self.skipTest("Top Race Concordia corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            a, b = Path(td) / "a", Path(td) / "b"
            r1 = track_to_gtr2.build(loc, loc / "Concordia", a, limit=4, jobs=1)
            r2 = track_to_gtr2.build(loc, loc / "Concordia", b, limit=4, jobs=3)
            t1 = {k: (v["converted"], v["copied"], v["failed"], v["written"],
                      v.get("decrypted", 0))
                  for k, v in r1["mas"].items()}
            t2 = {k: (v["converted"], v["copied"], v["failed"], v["written"],
                      v.get("decrypted", 0))
                  for k, v in r2["mas"].items()}
            self.assertEqual(t1, t2)
            self.assertEqual(
                {f.relative_to(a): f.read_bytes() for f in a.rglob("*.gmt")},
                {f.relative_to(b): f.read_bytes() for f in b.rglob("*.gmt")})

    def test_shared_content_dir_converts_once(self):
        """A second layout reuses the archives converted for the first."""
        loc = (CORPUS_ROOT / "Automobilista" / "GameData" / "Locations"
               / "InterlagosHistoric")
        first = loc / "Interlagos76"
        second = loc / "InterlagosOuter"
        if not (first / "Interlagos76.AIW").is_file() or not (second / "InterlagosOuter.AIW").is_file():
            self.skipTest("Automobilista InterlagosHistoric corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            content = Path(td) / "content"
            a, b = Path(td) / "a", Path(td) / "b"
            r1 = track_to_gtr2.build(loc, first, a, limit=2, content_dir=content)
            r2 = track_to_gtr2.build(loc, second, b, limit=2, content_dir=content)
            self.assertGreater(r1["mas"][next(iter(r1["mas"]))].get("written", 0), 0)
            self.assertEqual(r2["archives_reused"], len(r2["mas"]))
            self.assertEqual(list(b.glob("*.gtr")), [])
            self.assertTrue(list(content.glob("*.gtr")))


    def test_prefixed_cube_mts_members_convert(self):
        """F1 2002 wheels carry ~3.3 KB before `CUBE_MTS`; detection must not need a prefix."""
        cdb = CORPUS_ROOT / "F12002" / "Season02" / "Vehicles" / "cdb.mas"
        if not cdb.is_file():
            self.skipTest("F1 2002 cdb.mas not present")
        _mt, entries = mas_tool.read_archive(cdb)
        prefixed = [e for e in entries if e.data
                    and Path(e.name).suffix.lower() == ".mts"
                    and not e.data.startswith(b"CUBE_MTS")]
        self.assertTrue(prefixed, "corpus no longer has prefixed MTS members")
        entry = prefixed[0]
        self.assertIsNotNone(track_to_gtr2._cube_mts_scene(entry.data))
        converted = track_to_gtr2._convert_member_bytes(entry.name, entry.data)
        self.assertIsNotNone(converted, entry.name)
        gmt = gmt_format.parse_gmt(entry.name, data=converted)
        self.assertTrue(gmt.meshes)

    def test_mesh_member_names_and_trk_meshfile_extensions(self):
        """Converted MTS/VRL members become .gmt and TRK MeshFile matches."""
        self.assertEqual(track_to_gtr2._mesh_member_name("PLANE53.MTS"),
                         "PLANE53.gmt")
        self.assertEqual(track_to_gtr2._mesh_member_name("TRACK.VRL"),
                         "TRACK.gmt")
        self.assertEqual(track_to_gtr2._mesh_member_name("ROAD.GMT"),
                         "ROAD.GMT")
        text = ("CUBEASF\r\n"
                "  MeshFile=backdrop1.MTS CollTarget=True HATTarget=True \r\n"
                "  MeshFile=road.VRL CollTarget=True HATTarget=True\r\n"
                "  MeshFile=skyboxi.gmt CollTarget=False HATTarget=False\r\n")
        out = track_to_gtr2._rewrite_trk_meshfiles(text)
        self.assertIn("MeshFile=backdrop1.gmt CollTarget=True HATTarget=True ", out)
        self.assertIn("MeshFile=road.gmt CollTarget=True HATTarget=True", out)
        self.assertIn("MeshFile=skyboxi.gmt CollTarget=False", out)
        self.assertNotIn(".MTS", out)
        self.assertNotIn(".VRL", out)

    def test_convert_mas_renames_mts_member_to_gmt_and_rewrites_trk(self):
        """End-to-end: an archive with MTS becomes .gmt members + MeshFile .gmt."""
        import gmt_format
        malaysia = CORPUS_ROOT / "F12002" / "Season02" / "Tracks" / "Malaysia" / "Malaysia.mas"
        if not malaysia.is_file():
            self.skipTest("F1 2002 Malaysia.mas corpus not present")
        import tempfile
        entries = mas_tool.read_archive(malaysia)[1]
        sample = next(e for e in entries if e.name.upper() == "PLANE53.MTS" and e.data)
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "small.mas"
            mas_tool.write_archive(src, [sample], mas_type=0)
            for jobs in (1, 2):
                out = Path(td) / f"out{jobs}.gtr"
                rep = track_to_gtr2.convert_mas(src, out, jobs=jobs)
                self.assertEqual(rep["converted"], 1)
                _mtype, members = mas_tool.read_archive(out)
                self.assertEqual([m.name for m in members], ["PLANE53.gmt"])
                parsed = gmt_format.parse_gmt(members[0].name, members[0].data)
                self.assertTrue(parsed.meshes)
                self.assertEqual(parsed.materials[0].name, "TREEC")

    def test_convert_mas_limit_reports_skipped_by_limit(self):
        """A bounded --limit run must account for omitted members.

        Members past the limit were previously dropped silently, so a
        limited archive looked like a complete package in audits.
        """
        malaysia = CORPUS_ROOT / "F12002" / "Season02" / "Tracks" / "Malaysia" / "Malaysia.mas"
        if not malaysia.is_file():
            self.skipTest("F1 2002 Malaysia.mas corpus not present")
        import mas_tool as _mas_tool
        entries = mas_tool.read_archive(malaysia)[1]
        sample = next(e for e in entries if e.name.upper() == "PLANE53.MTS" and e.data)
        import tempfile
        triple = [_mas_tool.Entry(name=f"P{i}.mts", offset=0,
                                  size=len(sample.data), zsize=0,
                                  type=sample.type, flags=sample.flags,
                                  data=sample.data) for i in range(3)]
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "triple.mas"
            mas_tool.write_archive(src, triple, mas_type=0)
            for jobs in (1, 2):
                out = Path(td) / f"lim{jobs}.gtr"
                rep = track_to_gtr2.convert_mas(src, out, limit=1, jobs=jobs)
                self.assertEqual(rep["converted"], 1)
                self.assertEqual(rep["skipped_by_limit"], 2)
                self.assertEqual(rep["written"], 1)
            out = Path(td) / "full.gtr"
            rep = track_to_gtr2.convert_mas(src, out, jobs=1)
            self.assertEqual(rep["converted"], 3)
            self.assertEqual(rep["skipped_by_limit"], 0)

    def test_convert_mas_exports_exact_member_outcomes_serial_and_parallel(self):
        """Member dispositions and census IDs are stable across worker modes."""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            src = root / "Mas" / "Pilot.mas"
            src.parent.mkdir()
            entries = [
                mas_tool.Entry(name="BAD.VRL", offset=0, size=1, zsize=0,
                               type=0, flags=0, data=b"x"),
                mas_tool.Entry(name="KEEP.BMP", offset=0, size=6, zsize=0,
                               type=0, flags=0, data=b"BMdata"),
                mas_tool.Entry(name="TRACK.SCN", offset=0, size=10, zsize=0,
                               type=0, flags=0, data=b"CUBEASF\n{}"),
            ]
            mas_tool.write_archive(src, entries, mas_type=2)
            reports = []
            for jobs in (1, 2):
                out = root / f"out{jobs}.gtr"
                reports.append(track_to_gtr2.convert_mas(
                    src, out, jobs=jobs, source_root_id="SportsCarGtUsa",
                    source_archive_relative="Mas/Pilot.mas"))
            expected = [
                {"member_index": 0, "source_member": "BAD.VRL",
                 "disposition": "failed", "target_member": None,
                 "record_id": "SportsCarGtUsa|member|Mas/Pilot.mas|0"},
                {"member_index": 1, "source_member": "KEEP.BMP",
                 "disposition": "copied", "target_member": "KEEP.BMP",
                 "record_id": "SportsCarGtUsa|member|Mas/Pilot.mas|1"},
                {"member_index": 2, "source_member": "TRACK.SCN",
                 "disposition": "extracted", "target_member": "TRACK.SCN",
                 "record_id": "SportsCarGtUsa|member|Mas/Pilot.mas|2"},
            ]
            for report in reports:
                self.assertEqual(report["member_outcomes"], expected)
                self.assertEqual((report["converted"], report["failed"],
                                  report["copied"], report["extracted"]),
                                 (0, 1, 1, 1))
            self.assertEqual((root / "TRACK.SCN").read_bytes(), b"CUBEASF\n{}")

    def test_gtr1_shared_trk_names_rewritten(self):
        """GTR1 Skies/TeamMaps shared names become GTR2 conventions."""
        src = ("CUBEASF\r\n"
               "MASFile=Brno.gtr\r\n"
               "MASFile=teammaps.gtr\r\n"
               "MASFile=Misc.gtr\r\n"
               "MASFile=Skies.gtr\r\n"
               "MASFile=IGA_BRNO.gtr // <DM> from Track folder\r\n")
        out = track_to_gtr2._rewrite_shared_trk(src, "Brno")
        self.assertIn("MASFile=teammaps2.gtr\r\n", out)
        self.assertIn("MASFile=Skies_central.gtr\r\n", out)
        self.assertIn("MASFile=IGA_BRNO.gtr // <DM> from Track folder\r\n", out)
        self.assertNotIn("Skies.gtr\r\n", out)
        self.assertNotIn("teammaps.gtr", out)
        # Track-specific sky (Enna = south) and weather variants fall back.
        self.assertIn("skies_south.gtr",
                      track_to_gtr2._rewrite_shared_trk("MASFile=Skies.gtr\n",
                                                        "Enna"))
        self.assertIn("skies_central.gtr",
                      track_to_gtr2._rewrite_shared_trk(
                          "MASFile=Skies_night.gtr\n", "Night_Spa").lower())

    def test_build_preserves_multiple_track_variants(self):
        """Distinct source TRKs remain selectable output layouts."""
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            location = root / "Spa"
            layout = location / "Spa"
            layout.mkdir(parents=True)
            source_trks = {
                "Spa.trk": "CUBEASF\nMASFile=Spa.gtr\nMASFile=teammaps.gtr\n",
                "24Spa.trk": "CUBEASF\nMASFile=24Spa.gtr\nMASFile=teammaps.gtr\n",
                "Dawn_Spa.trk": "CUBEASF\nMASFile=Dawn.gtr\nMASFile=teammaps.gtr\n",
            }
            for filename, contents in source_trks.items():
                (layout / filename).write_text(contents, encoding="latin-1")
            (layout / "Spa.SCN").write_text(
                "CUBEASF\nMASFile=Spa.gtr\n", encoding="latin-1")
            mas_tool.write_archive(location / "Spa.gtr", [], mas_type=0)

            target = root / "out"
            report = track_to_gtr2.build(location, layout, target)

            self.assertEqual(report["trk"], "Spa.trk")
            self.assertEqual(report["trk_source"], "Spa.trk")
            self.assertEqual(report["trk_variants"], sorted(source_trks))
            self.assertEqual(report["unresolved_mas"], ["24Spa", "Dawn"])
            self.assertEqual(
                {path.name for path in target.glob("*.trk")},
                set(source_trks))
            for filename in source_trks:
                text = (target / filename).read_text(encoding="latin-1")
                self.assertIn("MASFile=", text)
                self.assertIn("MASFile=teammaps2.gtr", text)

    def test_convert_mas_decodes_raw_f12001_bmp(self):
        """Raw 16-byte-header F1 2001 .bmp payloads must become Windows BM."""
        import struct
        import tempfile
        # 4x2 24-bit raw RGB texture (row stride 12, already 4-byte aligned)
        raw_bmp = struct.pack("<IIII", 4, 2, 24, 1) + (b"\x11\x22\x33" * 8)
        entry = mas_tool.Entry(name="BKA.BMP", offset=0, size=len(raw_bmp),
                               zsize=0, type=0, flags=0, data=raw_bmp)
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "raw.mas"
            mas_tool.write_archive(src, [entry], mas_type=0)
            for jobs in (1, 2):
                out = Path(td) / f"out{jobs}.gtr"
                rep = track_to_gtr2.convert_mas(src, out, jobs=jobs)
                self.assertEqual(rep["copied"], 1)
                _mtype, members = mas_tool.read_archive(out)
                self.assertEqual(members[0].name, "BKA.BMP")
                self.assertTrue(members[0].data.startswith(b"BM"))


class ScgtTrackVrlConversionTest(unittest.TestCase):
    def test_named_atln_vrl_routes_to_selector_material_writer(self):
        root = CORPUS_ROOT / "SportsCarGtUsa" / "Mas"
        archive = root / "atln.mas"
        map_archive = root / "ATLNMAP.MAS"
        if not archive.is_file() or not map_archive.is_file():
            self.skipTest("SCGT ATLN archives not present")
        _kind, entries = mas_tool.read_archive(archive)
        source = next((entry.data for entry in entries
                       if entry.name.upper() == "TRK01.VRL" and entry.data), None)
        if source is None:
            self.skipTest("ATLN TRK01.VRL not present")
        converted = track_to_gtr2._convert_member_bytes(
            "TRK01.VRL", source, track_to_gtr2._gtr2_track_template())
        self.assertIsNotNone(converted)
        parsed = gmt_format.parse_gmt("TRK01.GMT", data=converted)
        self.assertEqual(len(parsed.meshes), 11)
        self.assertEqual(len(parsed.materials), 11)
        refs = [record["name"].upper() for material in parsed.materials
                for record in gmt_format.material_texture_records(material)]
        _kind, map_entries = mas_tool.read_archive(map_archive)
        map_names = {entry.name.upper() for entry in map_entries}
        self.assertEqual(len(refs), 11)
        self.assertTrue(all(name in map_names for name in refs), refs)

    def test_atln_archive_converts_all_named_vrls_with_closed_bmp_refs(self):
        root = CORPUS_ROOT / "SportsCarGtUsa" / "Mas"
        archive = root / "atln.mas"
        map_archive = root / "ATLNMAP.MAS"
        if not archive.is_file() or not map_archive.is_file():
            self.skipTest("SCGT ATLN archives not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            output_path = Path(td) / "atln.gtr"
            output_map_path = Path(td) / "atlnmap.gtr"
            report = track_to_gtr2.convert_mas(archive, output_path, jobs=1)
            _kind, outputs = mas_tool.read_archive(output_path)
            map_report = track_to_gtr2.convert_mas(
                map_archive, output_map_path, jobs=1)
            _kind, converted_maps = mas_tool.read_archive(output_map_path)
        self.assertEqual(report["converted"], 465)
        self.assertEqual(report["failed"], 0)
        self.assertEqual(map_report["copied"], 129)
        self.assertTrue(all(entry.data and entry.data.startswith(b"BM")
                            for entry in converted_maps))
        map_names = {entry.name.upper() for entry in converted_maps}
        grouped = []
        fallback = []
        for entry in outputs:
            if not entry.name.lower().endswith(".gmt") or entry.data is None:
                continue
            parsed = gmt_format.parse_gmt(entry.name, data=entry.data)
            refs = [record["name"].upper() for material in parsed.materials
                    for record in gmt_format.material_texture_records(material)]
            if refs and all(name.endswith(".BMP") for name in refs):
                grouped.append((parsed, refs))
            elif refs:
                fallback.append((parsed, refs))
        self.assertEqual(len(grouped), 451)
        self.assertEqual(len(fallback), 14)
        self.assertTrue(all(
            refs == ["RMBLA.DDS"] for _parsed, refs in fallback))
        self.assertEqual(sum(len(parsed.meshes) for parsed, _refs in grouped), 1663)
        self.assertEqual(sum(len(parsed.materials)
                             for parsed, _refs in grouped), 1663)
        self.assertEqual(sum(len(refs) for _parsed, refs in grouped), 1663)
        missing = [name for _parsed, refs in grouped for name in refs
                   if name not in map_names]
        self.assertEqual(missing, [])

    def test_atln4_package_has_full_material_texture_closure(self):
        import track_package_report
        source_root = CORPUS_ROOT / "SportsCarGtUsa"
        scene = source_root / "dat" / "Scene.mas"
        if not scene.is_file():
            self.skipTest("SCGT Scene.mas not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            package = Path(td) / "ATLN4"
            conversion = scgt_track_to_gtr2.convert_layout(
                scene, source_root, "ATLN4.scn", package, name="ATLN4")
            audit = track_package_report.audit_package(
                package, sample_gmt=0, full_material_closure=True)
        self.assertEqual(conversion["status"], "converted")
        self.assertEqual(conversion["errors"], [])
        self.assertEqual(conversion["unresolved_dbmas"], [])
        self.assertEqual(audit["missing_mas"], [])
        self.assertEqual(audit["missing_trk_meshes"], [])
        closure = audit["material_closure"]
        self.assertEqual(closure["referenced_gmt_files"], 422)
        self.assertEqual(closure["referenced_gmt_files_parsed"], 422)
        self.assertEqual(closure["active_texture_refs"], 1604)
        self.assertEqual(closure["resolved_active_texture_refs"], 1604)
        self.assertEqual(closure["unresolved_active_texture_count"], 0)
        self.assertEqual(closure["unproven_stage_count"], 0)
        self.assertTrue(closure["clean"])

if __name__ == "__main__":
    unittest.main()
