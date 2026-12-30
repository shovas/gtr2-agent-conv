"""Quick-tier track_to_gtr2 tests: parent fallback, GMT Table A, ISI media, material disambiguation."""
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import gmt_format  # noqa: E402
import gmt_layout  # noqa: E402
import isi_crypt  # noqa: E402
import mas_tool  # noqa: E402
import mts_format  # noqa: E402
import track_to_gtr2  # noqa: E402

AIW = (
    "//[[gMa1.000f (c)2004]]\r\n"
    "[Waypoint]\r\nwp_pos=(0,0,0)\r\nwp_galpha=(0.8000)\r\n"
    "wp_normal=(0,1,0)\r\nWP_PTRS=(1,2,3,0)\r\n")
SCN = "SearchPath=Locations\\Shared\r\nSearchPath=Locations\\Test\r\n"


class TrackToGtr2FallbackTest(unittest.TestCase):
    def test_stock_track_template_rmbla_matches_shipped_dds_only_field_changes(self):
        from corpus_paths import CORPUS_ROOT
        archive = (CORPUS_ROOT / 'GTR2Steam/GameData/Locations/Anderstorp'
                   / 'Anderstorp.gtr')
        if not archive.is_file():
            self.skipTest('stock Anderstorp archive not present')
        raw = next(e.data for e in mas_tool.read_archive(archive)[1]
                   if e.name.upper() == 'XCORNERL1S.GMT')
        corrected = track_to_gtr2._correct_track_template_rmbla(raw)
        old = gmt_format.parse_gmt('XCORNERL1S.GMT', data=raw)
        new = gmt_format.parse_gmt('XCORNERL1S.GMT', data=corrected)
        old_record = gmt_format.material_texture_records(old.materials[0])[0]
        new_record = gmt_format.material_texture_records(new.materials[0])[0]
        self.assertEqual(old_record['name'], 'RMBLA.TGA')
        self.assertEqual(new_record['name'], 'RMBLA.DDS')
        field = old.obj_list_offset + 8 + old_record['field_offset']
        self.assertEqual(raw[:field], corrected[:field])
        self.assertEqual(raw[field + 64:], corrected[field + 64:])
        self.assertEqual(old.materials[0].name, new.materials[0].name)
        self.assertEqual([s.raw for s in old.materials[0].stages],
                         [s.raw for s in new.materials[0].stages])
        self.assertEqual(track_to_gtr2._gtr2_track_template(), corrected)
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR') or '/tmp') as td:
            names = track_to_gtr2._ship_track_template_textures(Path(td))
            self.assertIn('RMBLA.DDS', names)
            self.assertEqual((Path(td) / 'RMBLA.DDS').read_bytes()[:4], b'DDS ')

        # Explicit source MTS image names take precedence over the fallback.
        tail = mts_format.build_material_tail(
            new, [{'name': 'SOURCE', 'textures': ['RMBLA.BMP']}])
        self.assertIsNotNone(tail)
        source_material = gmt_format._parse_materials(tail)[0]
        self.assertEqual(gmt_format.material_texture_records(
            source_material)[0]['name'], 'RMBLA.BMP')
        with self.assertRaisesRegex(ValueError, 'texture layout'):
            track_to_gtr2._correct_track_template_rmbla(
                raw.replace(b'RMBLA.TGA', b'RMBLA.BMP', 1))
        with mock.patch.object(track_to_gtr2, '_TRACK_TEMPLATE', None), \
                mock.patch.object(track_to_gtr2, '_TRACK_TEMPLATE_TEXTURES',
                                  [('RMBLA.TGA', b'readable source TGA'),
                                   ('RMBLA.DDS', b'DDS ')]):
            self.assertEqual(track_to_gtr2._gtr2_track_template(), raw)
        with mock.patch.object(track_to_gtr2, '_TRACK_TEMPLATE', None), \
                mock.patch.object(track_to_gtr2, '_TRACK_TEMPLATE_TEXTURES', []):
            with self.assertRaisesRegex(ValueError, 'RMBLA texture missing'):
                track_to_gtr2._gtr2_track_template()

    def test_parent_aiw_cam_fallback(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            loc = base / "Locations" / "TestTrack"
            layout = loc / "LayoutA"
            layout.mkdir(parents=True)
            (loc / "Shared.AIW").write_text(AIW, encoding="latin-1")
            (loc / "Shared.cam").write_text("LocalCam=1\r\n", encoding="latin-1")
            (layout / "LayoutA.gdb").write_text(
                "TrackName=\"LayoutA\"\r\n", encoding="latin-1")
            (layout / "LayoutA.SCN").write_text(SCN, encoding="latin-1")
            target = base / "Target" / "LayoutA"
            report = track_to_gtr2.build(loc, layout, target, jobs=1)
            self.assertEqual(report["configs"],
                             ["LayoutA.gdb", "Shared.cam", "Shared.AIW"])
            self.assertEqual(report["parent_config_fallbacks"],
                             ["Shared.cam", "Shared.AIW"])
            self.assertTrue((target / "Shared.AIW").is_file())
            self.assertIn("wp_galpha=(0.3600)",
                          (target / "Shared.AIW").read_text("latin-1"))
            self.assertTrue((target / "LayoutA.trk").is_file())

    def test_mts_track_member_uses_track_template_and_expands_small_template(self):
        from corpus_paths import CORPUS_ROOT
        arc = CORPUS_ROOT / "F12002/Season02/Tracks/Hungary/Hungary.MAS"
        if not arc.is_file():
            self.skipTest("F12002 Hungary source archive not present")
        tpl = track_to_gtr2._gtr2_track_template()
        if not tpl:
            self.skipTest("stock GTR2 track template not present")
        entries = mas_tool.read_archive(str(arc))[1]
        entry = next((e for e in entries
                      if e.name.upper() == "GARAGEBLDG01.MTS"), None)
        if entry is None:
            self.skipTest("GARAGEBLDG01.MTS not present")
        out = track_to_gtr2._convert_member_bytes(
            "GARAGEBLDG01.gmt", entry.data, tpl)
        self.assertIsNotNone(out)
        parsed = gmt_format.parse_gmt("GARAGEBLDG01.gmt", data=out)
        # 19 source submeshes exceed the small track template's own mesh table.
        self.assertEqual(len(parsed.meshes), 19)
        self.assertEqual(parsed.materials[0].name, "BLDGWHT")
        self.assertEqual([s.name for s in parsed.materials[0].stages][:3],
                         ["L0NOLIGHTING", "L1USEVERTEXONLY", "L2DIFFUSET0"])
        self.assertEqual(struct.unpack_from("<8I", out, 0x16C)[2:6],
                         (sum(m.record.index_count // 3 for m in parsed.meshes),
                          struct.unpack_from("<I", out, 0x16C + 12)[0], 0, 0))

    def test_scn_group_and_link_stripped_preserving_instances(self):
        src = (
            "CUBEASF\r\n"
            "GroupMethod=LinkSingle\r\n"
            "Instance=A\r\n"
            "{\r\n  MeshFile=A.gmt CollTarget=True HATTarget=True\r\n}\r\n"
            "Group=Group04\r\n"
            "{\r\n  Instance=A\r\n  Link=Group05\r\n}\r\n"
            "Group=Group05\r\n"
            "{\r\n  Instance=A\r\n  Link=Group04\r\n}\r\n"
        )
        out, stats = track_to_gtr2._strip_scn_groups(src)
        self.assertEqual(stats, {"groups": 2, "links": 0})
        self.assertIn("MeshFile=A.gmt", out)
        self.assertIn("Instance=A", out)
        self.assertNotIn("Group=", out)
        self.assertNotIn("Link=", out)
        # Links inside a malformed group-less line are also stripped.
        out2, stats2 = track_to_gtr2._strip_scn_groups(
            "Instance=B\r\n  Link=Group04\r\n")
        self.assertEqual(stats2, {"groups": 0, "links": 1})
        self.assertEqual(out2, "Instance=B\r\n")

    def test_gdb_block_and_filename_follow_output_track_stem(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            loc = base / "Locations" / "Velopark"
            layout = loc / "Velopark"
            layout.mkdir(parents=True)
            (layout / "Velopark1.AIW").write_text(AIW, encoding="latin-1")
            (layout / "Velopark1.gdb").write_text(
                "Velopark1\r\n{\r\n  Filter Properties = StockV8 *\r\n"
                "  TrackName = Velopark 2010\r\n}\r\n",
                encoding="latin-1")
            (layout / "Velopark1.SCN").write_text(SCN, encoding="latin-1")
            target = base / "Target" / "Velopark"
            report = track_to_gtr2.build(loc, layout, target, jobs=1)
            self.assertEqual(report["trk"], "Velopark.trk")
            self.assertEqual(report.get("gdb_renamed"),
                             {"from": "Velopark1.gdb", "to": "Velopark.gdb"})
            self.assertIn("Velopark.gdb", report["configs"])
            self.assertNotIn("Velopark1.gdb", report["configs"])
            self.assertFalse((target / "Velopark1.gdb").exists())
            gdb = (target / "Velopark.gdb").read_bytes().decode("latin-1")
            self.assertTrue(gdb.startswith("Velopark\r\n{\r\n"))
            self.assertIn("Filter Properties = StockV8 *\r\n", gdb)
            self.assertEqual(
                report["gdb_block_renamed"],
                [{"from": "Velopark1", "to": "Velopark"}])

    def test_foreign_gdb_completed_with_gtr2_keys_filter_and_colours(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            loc = base / "Locations" / "TestTrack"
            layout = loc / "LayoutX"
            layout.mkdir(parents=True)
            (layout / "LayoutX.AIW").write_text(AIW, encoding="latin-1")
            (layout / "LayoutX.SCN").write_text(SCN, encoding="latin-1")
            (layout / "Source.gdb").write_text(
                "Source\r\n{\r\n"
                "  Filter Properties = 2005 RoadCourse SRGrandPrix\r\n"
                "  TrackName = My Track\r\n"
                "  DayAmbientRGB = (110,110,120)\r\n"
                "  NorthDirection = 245\r\n"
                "  SettingsFolder = My Long Name\r\n"
                "}\r\n", encoding="latin-1")
            target = base / "Target" / "LayoutX"
            report = track_to_gtr2.build(loc, layout, target, jobs=1)
            self.assertEqual(report["trk"], "LayoutX.trk")
            self.assertIn("LayoutX.gdb", report["configs"])
            gdb = (target / "LayoutX.gdb").read_text(encoding="latin-1")
            self.assertIn("Filter Properties = *", gdb)
            self.assertIn("TrackName = My Track", gdb)
            self.assertIn("DayAmbientColour = (110,110,120)", gdb)
            self.assertIn("NorthDir = 245", gdb)
            self.assertIn("SettingsFolder = LayoutX", gdb)
            self.assertNotIn("Anderstorp", gdb)
            self.assertIn("AI Vehicle Filter = LayoutX", gdb)
            if track_to_gtr2._gtr2_gdb_template():
                self.assertEqual(gdb.count("{"), gdb.count("}"))
                self.assertTrue(gdb.rstrip().endswith("}"))
                self.assertIn("Max Vehicles =", gdb)
                self.assertRegex(gdb, r"(?s)PitOrder\s*\{.*?PitGroup=.*?\}")
                self.assertRegex(
                    gdb, r"(?s)NumberSharingPit\s*\{.*?Vehicles=.*?\}")
                self.assertIn("TestDayDay =", gdb)
                self.assertNotIn("DayAmbientRGB", gdb)
                self.assertIn("LayoutX.gdb", report["configs"])
                self.assertTrue(report.get("gdb_normalized", {}).get("keys_added"))

    def test_missing_gdb_synthesized_for_menu_resolution(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            loc = base / "Locations" / "NoGdbTrack"
            loc.mkdir(parents=True)
            (loc / "NoGdbTrack.AIW").write_text(AIW, encoding="latin-1")
            (loc / "NoGdbTrack.SCN").write_text(SCN, encoding="latin-1")
            target = base / "Target" / "NoGdbTrack"
            report = track_to_gtr2.build(loc, loc, target, name="NoGdbTrack",
                                         jobs=1)
            self.assertEqual(report.get("gdb_synthesized"), "NoGdbTrack.gdb")
            self.assertIn("NoGdbTrack.gdb", report["configs"])
            gdb = (target / "NoGdbTrack.gdb").read_text("latin-1")
            self.assertEqual(gdb.splitlines()[0], "NoGdbTrack")
            self.assertIn("SettingsFolder = NoGdbTrack", gdb)
            self.assertIn("AI Vehicle Filter = NoGdbTrack", gdb)
            if track_to_gtr2._gtr2_gdb_template():
                # Stock-key-complete GDB avoids the 0x51d61f monitor crash.
                self.assertIn("PitOrder", gdb)
                self.assertIn("NumberSharingPit", gdb)
                self.assertIn("TestDayDay =", gdb)
                self.assertIn("Max Vehicles =", gdb)
                self.assertNotIn("Filter Properties", gdb)
                self.assertNotIn("3Anderstorp", gdb)

    def test_prefixed_mts_versioned_header_beats_embedded_marker(self):
        """Prefixed 4.01 files may contain an earlier unversioned marker."""
        import struct
        import mts_format

        size = 1700
        buf = bytearray(size)
        buf[240:256] = b"CUBE_MTS" + bytes(8)
        hdr = 356
        buf[hdr:hdr + 16] = b"CUBE_MTS_4.01" + bytes(3)
        base = hdr + 184
        struct.pack_into("<4I", buf, base, 1, 232, 1, 360)
        rec = hdr + 232
        voff, foff = 1000, 1200
        struct.pack_into("<7I", buf, rec, 129, 0, 3, voff, 3, foff, 0)
        struct.pack_into("<3H", buf, hdr + foff, 0, 1, 2)
        scene = mts_format.parse_cube_scene(bytes(buf))
        self.assertIsNotNone(scene)
        self.assertEqual(scene["header"], hdr)
        self.assertEqual(scene["version"], "CUBE_MTS_4.01")
        self.assertEqual(len(scene["submeshes"]), 1)
        self.assertEqual(scene["submeshes"][0]["vertex_count"], 3)
        self.assertEqual(scene["submeshes"][0]["stride"], 48)

    def test_embedded_scene_used_when_layout_lacks_loose_scn(self):
        from unittest import mock
        scn = (
            "CUBEASF\r\nSearchPath=.\r\nMASFile=Test.MAS\r\n\r\n"
            "Instance=road01\r\n{\r\n"
            "  MeshFile=road01.gmt CollTarget=True HATTarget=True\r\n}\r\n")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            loc = base / "Locations" / "TestTrack"
            layout = loc / "LayoutS"
            layout.mkdir(parents=True)
            (layout / "LayoutS.AIW").write_text(AIW, encoding="latin-1")
            (layout / "LayoutS.gdb").write_text(
                'TrackName="LayoutS"\r\n', encoding="latin-1")
            template_mas = base / "template.mas"
            mas_tool.write_archive(
                template_mas,
                [mas_tool.Entry(name="ad.dds", offset=0, size=4,
                                zsize=0, data=b"DDS ")],
                mas_type=0)
            mas_bytes = template_mas.read_bytes()
            target = base / "Target" / "LayoutS"
            with mock.patch.object(
                    track_to_gtr2.source_vfs,
                    "embedded_track_scene_for_layout",
                    return_value=(
                        Path("AMS.exe"),
                        "GameData/Locations/TestTrack/LayoutS/LayoutS.scn",
                        scn.encode("latin-1"))), \
                    mock.patch.object(
                        track_to_gtr2.source_vfs,
                        "embedded_location_archive_for_name",
                        return_value=(
                            Path("AMS.exe"),
                            "GameData/Locations/ReizaCommon/Test.MAS",
                            mas_bytes)):
                report = track_to_gtr2.build(loc, layout, target, jobs=1)
            self.assertEqual(report["trk_source"], "embedded_scn")
            self.assertTrue(report["scn_source"].startswith(
                "embedded:AMS.exe:GameData/Locations/TestTrack/LayoutS/"))
            self.assertEqual(report["unresolved_mas"], [])
            self.assertEqual(report["embedded_archives"][0]["archive"],
                             "GameData/Locations/ReizaCommon/Test.MAS")
            self.assertTrue((target / "Test.gtr").is_file())
            trk = (target / "LayoutS.trk").read_text(encoding="latin-1")
            self.assertIn("MeshFile=road01.gmt", trk)
            self.assertIn("MASFile=Test.gtr", trk)

    def test_layout_aiw_wins_over_parent(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            loc = base / "Locations" / "TestTrack"
            layout = loc / "LayoutB"
            layout.mkdir(parents=True)
            (loc / "Shared.AIW").write_text(AIW, encoding="latin-1")
            (layout / "LayoutB.AIW").write_text(AIW, encoding="latin-1")
            (layout / "LayoutB.SCN").write_text(SCN, encoding="latin-1")
            target = base / "Target" / "LayoutB"
            report = track_to_gtr2.build(loc, layout, target, jobs=1)
            self.assertIn("LayoutB.AIW", report["configs"])
            self.assertNotIn("Shared.AIW", report["configs"])
            self.assertNotIn("parent_config_fallbacks", report)


def _old_tri_gmt(name=b"SYNTH"):
    buf = bytearray(0x500)
    buf[gmt_layout.MAGIC_OFF_OLD:gmt_layout.MAGIC_OFF_OLD + 16] = gmt_layout.OLD_MAGIC
    obj_off = 0x4C0
    struct.pack_into("<II", buf, 0, obj_off, 0x04000020)
    pos, vo, uo, io = 0x1F2, 0x240, 0x300, 0x380
    struct.pack_into("<I", buf, pos, 0x20004011)
    struct.pack_into("<I", buf, pos + 0x04, vo)
    struct.pack_into("<I", buf, pos + 0x08, 0)
    struct.pack_into("<I", buf, pos + 0x0C, uo)
    struct.pack_into("<I", buf, pos + 0x18, 3)
    struct.pack_into("<I", buf, pos + 0x20, 3)
    struct.pack_into("<I", buf, pos + 0x24, io)
    struct.pack_into("<I", buf, vo, 3)
    for i, xyz in enumerate(((0., 0., 0.), (1., 0., 0.), (0., 1., 0.))):
        o = vo + 4 + i * 32
        struct.pack_into("<3f3f", buf, o, *xyz, 0., 0., 1.)
        struct.pack_into("<II", buf, o + 24, 0xFFFFFFFF, 0)
    struct.pack_into("<I", buf, uo, 3)
    for i, uv in enumerate(((0., 0.), (1., 0.), (0., 1.))):
        struct.pack_into("<2f", buf, uo + 4 + i * 32, *uv)
    struct.pack_into("<I", buf, io, 3)
    struct.pack_into("<3H", buf, io + 4, 0, 1, 2)
    struct.pack_into("<HHI", buf, obj_off, 0, 0, 0)
    buf[0x194:0x194 + len(name)] = name
    return bytes(buf)


def _new_gmt(materials):
    header = bytearray(0x174)
    struct.pack_into("<I", header, 0, 0x174)
    header[gmt_layout.MAGIC_OFF_NEW:gmt_layout.MAGIC_OFF_NEW + 16] = gmt_format.GMT_MAGIC
    struct.pack_into("<II", header, 0x16C, 0, 0x174)
    tail = bytearray(struct.pack("<HHI", 0, 0, len(materials)))
    for name, flags, shaders, ntex in materials:
        rec = bytearray(0x400)
        raw = name.encode("ascii")[:63]
        rec[:len(raw)] = raw
        struct.pack_into("<I", rec, gmt_format.MATERIAL_FLAGS_OFF, flags)
        shaders = list(shaders)
        for level in range(gmt_format.MATERIAL_SHADER_LEVELS):
            text = (shaders[level] if level < len(shaders) else "").encode("ascii")[:63]
            pos = gmt_format.MATERIAL_SHADER_OFF + level * gmt_format.MATERIAL_SHADER_STRIDE
            rec[pos:pos + len(text)] = text
        struct.pack_into("<I", rec, gmt_format.MATERIAL_TEXCOUNT_OFF, ntex)
        tail += rec
    return bytes(header) + bytes(tail)


class GmtLayoutTableARegressionTest(unittest.TestCase):
    def test_table_a_header_pairs_name_and_geometry(self):
        out = gmt_layout.old_to_new_semantic(_old_tri_gmt(b"SYNTH_TRI"))
        self.assertEqual(out[0x168:0x16C], bytes(4))
        hdr = struct.unpack_from("<10I", out, 0x168)
        self.assertEqual(hdr[1:3], (1, 0x210))
        self.assertEqual(hdr[3], 1)
        self.assertGreater(hdr[4], 0)
        self.assertEqual(hdr[5:7], (0, 0))
        self.assertEqual(hdr[7], 0)
        self.assertEqual(hdr[8], struct.unpack_from("<27I", out, 0x210)[4])
        self.assertEqual(out[0x194:0x194 + 9], b"SYNTH_TRI")
        rec = struct.unpack_from("<4H2I5f", out, hdr[4] + 4)
        self.assertEqual(rec[:5], (0, 1, 2, 0, 0))
        self.assertEqual(rec[5], 0)
        self.assertAlmostEqual(rec[6], 0.0, places=5)
        for got, want in zip(rec[7:10], (1.0 / 3, 1.0 / 3, 0.0)):
            self.assertAlmostEqual(got, want, places=5)
        self.assertAlmostEqual(rec[10], (5.0 ** 0.5) / 3.0, places=5)
        parsed = gmt_format.parse_gmt("SYNTH.GMT", out)
        self.assertEqual(gmt_format.write_gmt(parsed), out)

    def test_normalize_flags_idempotent_and_stock_identity(self):
        rec = bytearray(0x400)
        rec[0:4] = b"SKY\0"
        struct.pack_into("<I", rec, gmt_layout.MAT_FLAGS_OFF,
                         0x68940103 | gmt_layout.UNSUPPORTED_MAT_FLAGS)
        struct.pack_into("<II", rec, gmt_layout.MAT_T1_OFF, 0, 1)
        struct.pack_into("<II", rec, gmt_layout.MAT_T2_OFF, 1, 1)
        struct.pack_into("<II", rec, gmt_layout.MAT_T3_OFF, 2, 1)
        rec[152:152 + 11] = b"L0DIFFUSET0"
        data = struct.pack("<I", 8) + bytes(4) + struct.pack("<HHI", 0, 0, 1) + bytes(rec) + bytes(64)
        out = gmt_layout.normalize_material_tiers(data)
        flags = struct.unpack_from("<I", out, 8 + 8 + gmt_layout.MAT_FLAGS_OFF)[0]
        self.assertEqual(flags, 0x68900103)
        self.assertEqual(gmt_layout.normalize_material_tiers(out), out)
        from corpus_paths import CORPUS_ROOT
        sample = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams" / "M-FPDriver2.gmt"
        if sample.is_file():
            stock = sample.read_bytes()
            self.assertEqual(gmt_layout.normalize_material_tiers(stock), stock)
            self.assertEqual(track_to_gtr2._convert_member_bytes(sample.name, stock), stock)


class IsiMediaDecryptTest(unittest.TestCase):
    def test_decrypt_skip_rules_and_serial_parallel_accounting(self):
        media = b"DDS " + bytes(range(128))
        enc_media = isi_crypt.encrypt_bytes(media, skip=0)
        self.assertEqual(track_to_gtr2._decrypt_isi_member("TEX.DDS", enc_media), media)
        old = _old_tri_gmt(b"ENC")
        enc_gmt = isi_crypt.encrypt_bytes(old, skip=4)
        self.assertEqual(track_to_gtr2._decrypt_isi_member("ROAD.GMT", enc_gmt), old)
        self.assertIsNone(track_to_gtr2._decrypt_isi_member("TEX.DDS", media))
        self.assertIsNone(track_to_gtr2._decrypt_isi_member("X.GMT", b"short"))
        converted = track_to_gtr2._convert_member_bytes("ROAD.GMT", enc_gmt)
        self.assertEqual(gmt_format.parse_gmt("ROAD.GMT", converted).mesh_count, 1)
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            src = base / "src.mas"
            mas_tool.write_archive(src, [
                mas_tool.Entry(name="TEX.DDS", offset=0, size=len(enc_media), zsize=0, data=enc_media),
                mas_tool.Entry(name="ROAD.GMT", offset=0, size=len(enc_gmt), zsize=0, data=enc_gmt),
                mas_tool.Entry(name="PLAIN.TXT", offset=0, size=4, zsize=0, data=b"data"),
            ], mas_type=0)
            reports, outputs = {}, {}
            for jobs in (1, 2):
                outdir = base / f"out{jobs}"
                outdir.mkdir()
                out = outdir / "out.gtr"
                reports[jobs] = track_to_gtr2.convert_mas(src, out, jobs=jobs)
                _mt, members = mas_tool.read_archive(out)
                outputs[jobs] = {m.name.lower(): m.data for m in members}
            self.assertEqual(reports[1], reports[2])
            self.assertEqual(reports[1]["converted"], 1)
            self.assertEqual(reports[1]["copied"], 2)
            self.assertEqual(reports[1]["failed"], 0)
            self.assertEqual(reports[1]["decrypted"], 2)
            self.assertEqual(outputs[1], outputs[2])
            self.assertEqual(outputs[1]["tex.dds"], media)
            self.assertEqual(outputs[1]["plain.txt"], b"data")
            parsed = gmt_format.parse_gmt("ROAD.gmt", data=outputs[1]["road.gmt"])
            self.assertEqual(parsed.mesh_count, 1)


class MaterialDisambiguationRegressionTest(unittest.TestCase):
    SIG_A = (0x68900103, ("L0DIFFUSET0", "L1BUMPMAPT0", "L2SPECULART0"), 1)
    SIG_B = (0x68900103, ("L0NOLIGHTING", "L1USEVERTEXONLY", "L2BUMPSPECMAPT0"), 2)

    def test_signature_offsets_pinned_with_fake_l0_name(self):
        self.assertEqual(gmt_format.MATERIAL_NAME_SIZE, 64)
        self.assertEqual(gmt_format.MATERIAL_FLAGS_OFF, 0x40)
        self.assertEqual(gmt_format.MATERIAL_SHADER_OFF, 0x98)
        self.assertEqual(gmt_format.MATERIAL_SHADER_STRIDE, 0x108)
        self.assertEqual(gmt_format.MATERIAL_SHADER_LEVELS, 3)
        self.assertEqual(gmt_format.MATERIAL_TEXCOUNT_OFF, 0x3C8)
        data = _new_gmt([("PTL0BODY", *self.SIG_A)])
        parsed = gmt_format.parse_gmt("PTL0.GMT", data)
        self.assertEqual([m.name for m in parsed.materials], ["PTL0BODY"])
        sigs = track_to_gtr2._gmt_material_signatures(data)
        self.assertEqual(len(sigs), 1)
        offset, name, sig = sigs[0]
        self.assertEqual(offset, parsed.obj_list_offset + 8)
        self.assertEqual(name, "PTL0BODY")
        self.assertEqual(sig, self.SIG_A)

    def test_trk_group_parsing_comments_nested_and_precedence(self):
        text = (
            "CUBEASF\r\n"
            "Instance=Static1 { MeshFile=static.gmt CollTarget=True } // }\r\n"
            "Instance=Move1 { Moveable=True MeshFile=move.gmt }\r\n"
            "Instance=Change1 { Change=False MeshFile=nochange.gmt }\r\n"
            "Instance=Overlap { Moveable=True MeshFile=both.gmt }\r\n"
            "Instance=StaticBoth { MeshFile=both.gmt }\r\n"
            "Instance=skyboxi { Moveable=True MeshFile=skyboxi.gmt { Instance=Sky { MeshFile=Sky.gmt } } }\r\n")
        moveable, nochange, static = track_to_gtr2._trk_instance_groups(text)
        self.assertIn("move.gmt", moveable)
        self.assertIn("nochange.gmt", nochange)
        self.assertIn("static.gmt", static)
        self.assertIn("both.gmt", moveable & static)
        self.assertNotIn("skyboxi.gmt", moveable | nochange | static)
        self.assertNotIn("sky.gmt", moveable | nochange | static)

    def test_group_variant_rename_and_idempotence(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            a, b = base / "a.gtr", base / "b.gtr"
            mas_tool.write_archive(a, [
                mas_tool.Entry(name="static.gmt", offset=0, size=0, zsize=0,
                               data=_new_gmt([("SHARED", *self.SIG_A), ("BODY", *self.SIG_A)])),
                mas_tool.Entry(name="move.gmt", offset=0, size=0, zsize=0,
                               data=_new_gmt([("SHARED", *self.SIG_A)])),
                mas_tool.Entry(name="nochange.gmt", offset=0, size=0, zsize=0,
                               data=_new_gmt([("SHARED", *self.SIG_A)])),
            ], mas_type=0)
            mas_tool.write_archive(b, [
                mas_tool.Entry(name="static2.gmt", offset=0, size=0, zsize=0,
                               data=_new_gmt([("BODY", *self.SIG_B), ("UNIQUE", *self.SIG_A)])),
            ], mas_type=0)
            trk = (
                "Instance=S1 { MeshFile=static.gmt CollTarget=True }\r\n"
                "Instance=S2 { MeshFile=static2.gmt CollTarget=True }\r\n"
                "Instance=M1 { Moveable=True MeshFile=move.gmt }\r\n"
                "Instance=N1 { Change=False MeshFile=nochange.gmt }\r\n")
            report = track_to_gtr2._disambiguate_track_materials(trk, [a, b])
            self.assertEqual(report["group_renamed"], 2)
            self.assertEqual(report["variant_renamed"], 1)
            self.assertEqual(set(report["archives_rewritten"]), {"a.gtr", "b.gtr"})

            def names(path, gmt_name):
                _mt, entries = mas_tool.read_archive(path)
                entry_data = next(e.data for e in entries if e.name == gmt_name)
                return [n for _o, n, _s in track_to_gtr2._gmt_material_signatures(entry_data)]

            self.assertEqual(names(a, "static.gmt"), ["SHARED", "BODY"])
            self.assertEqual(names(a, "move.gmt"), ["SHARED_m"])
            self.assertEqual(names(a, "nochange.gmt"), ["SHARED_nc"])
            static2 = names(b, "static2.gmt")
            self.assertIn("UNIQUE", static2)
            self.assertNotIn("BODY", static2)
            self.assertTrue(any(n.startswith("BODY_v") for n in static2))
            before = {p.name: p.read_bytes() for p in (a, b)}
            report2 = track_to_gtr2._disambiguate_track_materials(trk, [a, b])
            self.assertEqual(report2["group_renamed"], 0)
            self.assertEqual(report2["variant_renamed"], 0)
            self.assertEqual(report2["archives_rewritten"], [])
            self.assertEqual({p.name: p.read_bytes() for p in (a, b)}, before)

    def test_no_conflict_archive_is_byte_identical(self):
        raw = _new_gmt([("ONLY", *self.SIG_A)])
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            archive = Path(td) / "only.gtr"
            mas_tool.write_archive(archive, [
                mas_tool.Entry(name="only.gmt", offset=0, size=len(raw), zsize=0, data=raw)],
                mas_type=0)
            before = archive.read_bytes()
            report = track_to_gtr2._disambiguate_track_materials(
                "Instance=O { MeshFile=only.gmt }\r\n", [archive])
            self.assertEqual(report["archives_rewritten"], [])
            self.assertEqual(archive.read_bytes(), before)


class SkyboxNormalizationTest(unittest.TestCase):
    GSC_TRK = (
        "CUBEASF\r\n"
        "\r\n"
        "SearchPath=GameData\\Locations\\Shared\r\n"
        "MASFile=Track.gtr\r\n"
        "MASFile=Misc.gtr\r\n"
        "\r\n"
        "Instance=skyboxi\r\n"
        "{\r\n"
        "  Moveable=True\r\n"
        "  MeshFile=skyboxi.gmt CollTarget=False HATTarget=False Render=False\r\n"
        "  Instance=CLOUDS\r\n"
        "  {\r\n"
        "    Moveable=True\r\n"
        "    MeshFile=skyboxi.gmt CollTarget=False HATTarget=False\r\n"
        "    Instance=Sky\r\n"
        "    {\r\n"
        "      Moveable=True\r\n"
        "      MeshFile=Sky.gmt CollTarget=False HATTarget=False\r\n"
        "    }\r\n"
        "  }\r\n"
        "}\r\n"
        "\r\n"
        "Instance=road01\r\n"
        "{\r\n"
        "  MeshFile=road01.gmt CollTarget=True HATTarget=True\r\n"
        "}\r\n")

    def test_gsc_skybox_normalized_and_idempotent(self):
        out, changed = track_to_gtr2._normalize_track_skybox(self.GSC_TRK)
        self.assertTrue(changed)
        self.assertEqual(out.count("{"), out.count("}"))
        self.assertIn("Instance=skyboxi", out)
        self.assertIn("Instance=day\r\n", out)
        self.assertIn("Instance=night\r\n", out)
        self.assertIn("MeshFile=day.gmt CollTarget=False HATTarget=False", out)
        self.assertIn("Instance=sunsetR\r\n", out)
        self.assertNotIn("Render=False", out)
        self.assertNotIn("Instance=CLOUDS", out)
        self.assertNotIn("MeshFile=Sky.gmt", out)
        self.assertIn("MASFile=Misc.gtr\r\nMASFile=skies_north.gtr\r\n", out)
        self.assertIn("Instance=road01\r\n", out)
        again, changed_again = track_to_gtr2._normalize_track_skybox(out)
        self.assertFalse(changed_again)
        self.assertEqual(again, out)

    def test_gtr2_style_skybox_unchanged(self):
        stockish = (
            "CUBEASF\r\n"
            "MASFile=Track.gtr\r\n"
            "MASFile=skies_north.gtr\r\n"
            "Instance=skyboxi\r\n"
            "{\r\n"
            "  Moveable=True\r\n"
            "  MeshFile=skyboxi.gmt CollTarget=False HATTarget=False\r\n"
            "  Instance=day\r\n"
            "  {\r\n"
            "    Moveable=True\r\n"
            "    MeshFile=day.gmt CollTarget=False HATTarget=False\r\n"
            "  }\r\n"
            "}\r\n")
        out, changed = track_to_gtr2._normalize_track_skybox(stockish)
        self.assertFalse(changed)
        self.assertEqual(out, stockish)

    def test_no_skybox_unchanged_and_lf_supported(self):
        plain = "CUBEASF\nMASFile=Track.gtr\nInstance=road01\n{\n}\n"
        out, changed = track_to_gtr2._normalize_track_skybox(plain)
        self.assertFalse(changed)
        self.assertEqual(out, plain)
        lf = self.GSC_TRK.replace("\r\n", "\n")
        out2, changed2 = track_to_gtr2._normalize_track_skybox(lf)
        self.assertTrue(changed2)
        self.assertIn("Instance=day\n", out2)
        self.assertIn("MASFile=Misc.gtr\nMASFile=skies_north.gtr\n", out2)
        self.assertNotIn("\r", out2)


class PitSentinelSynthesisTest(unittest.TestCase):
    AIW_PITS = (
        "//[[gMa1.000f (c)2004]]\r\n"
        "[Features]\r\n"
        "pitlanes=1\r\n"
        "startinggrid=10\r\n"
        "pitspots=8\r\n"
        "garagespots=3\r\n"
        "\r\n"
        "[PITS]\r\n"
        "TeamIndex=0\r\n"
        "PitPos=(33.714,-0.048,229.294)\r\n"
        "PitOri=(-0.006,0.056,-0.005)\r\n"
        "GarPos=(0,38.364,-0.079,235.686)\r\n"
        "GarOri=(0,-0.007,0.060,-0.006)\r\n"
        "GarPos=(1,37.696,-0.079,225.548)\r\n"
        "GarOri=(1,-0.006,0.065,-0.008)\r\n"
        "GarPos=(2,0.000,0.016,0.000)\r\n"
        "GarOri=(2,0.000,0.000,0.000)\r\n"
        "ScrPos=(0,0.000,0.000,0.000)\r\n"
        "ScrOri=(0,0.000,0.000,0.000)\r\n"
        "ScrPos=(1,0.000,0.000,0.000)\r\n"
        "ScrOri=(1,0.000,0.000,0.000)\r\n"
        "ScrPos=(2,0.000,0.000,0.000)\r\n"
        "ScrOri=(2,0.000,0.000,0.000)\r\n"
        "TeamIndex=1\r\n"
        "PitPos=(32.514,-0.048,209.294)\r\n"
        "PitOri=(-0.006,0.056,-0.005)\r\n"
        "GarPos=(0,36.964,-0.078,215.686)\r\n"
        "GarOri=(0,-0.007,0.060,-0.006)\r\n"
        "GarPos=(1,36.296,-0.077,205.548)\r\n"
        "GarOri=(1,-0.006,0.065,-0.008)\r\n"
        "GarPos=(2,0.000,0.016,0.000)\r\n"
        "GarOri=(2,0.000,0.000,0.000)\r\n"
        "ScrPos=(0,0.000,0.000,0.000)\r\n"
        "ScrOri=(0,0.000,0.000,0.000)\r\n"
        "ScrPos=(1,0.000,0.000,0.000)\r\n"
        "ScrOri=(1,0.000,0.000,0.000)\r\n"
        "ScrPos=(2,0.000,0.000,0.000)\r\n"
        "ScrOri=(2,0.000,0.000,0.000)\r\n"
        "\r\n"
        "[AUX]\r\n"
        "auxspots=0\r\n"
        "\r\n"
        "[Waypoint]\r\n"
        "number_waypoints=1\r\n"
        "wp_pos=(0,0,0)\r\n")

    def test_adds_team_index_51_record_only(self):
        import simbin_text_tool as stt
        out, details = track_to_gtr2._normalize_aiw_pit_sentinel(
            self.AIW_PITS)
        self.assertIsNotNone(details)
        self.assertEqual(details["team_index"], 51)
        self.assertEqual(details["copied_from_team"], 1)
        self.assertEqual(details["pitpos"], "(32.514,-0.048,209.294)")
        self.assertEqual(details["pitori"], "(-0.006,0.056,-0.005)")
        self.assertEqual(details["garages_zeroed"], 3)
        sentinel = (
            "TeamIndex=51\r\n"
            "PitPos=(32.514,-0.048,209.294)\r\n"
            "PitOri=(-0.006,0.056,-0.005)\r\n"
            "GarPos=(0,0.000,0.000,0.000)\r\n"
            "GarOri=(0,0.000,0.000,0.000)\r\n"
            "GarPos=(1,0.000,0.000,0.000)\r\n"
            "GarOri=(1,0.000,0.000,0.000)\r\n"
            "GarPos=(2,0.000,0.000,0.000)\r\n"
            "GarOri=(2,0.000,0.000,0.000)\r\n"
            "ScrPos=(0,0.000,0.000,0.000)\r\n"
            "ScrOri=(0,0.000,0.000,0.000)\r\n"
            "ScrPos=(1,0.000,0.000,0.000)\r\n"
            "ScrOri=(1,0.000,0.000,0.000)\r\n"
            "ScrPos=(2,0.000,0.000,0.000)\r\n"
            "ScrOri=(2,0.000,0.000,0.000)\r\n")
        self.assertIn(sentinel, out)
        # Pinned against all 34 stock GTR2 TeamIndex=51 records:
        # PitPos 1, PitOri 1, GarPos/GarOri 3 each, ScrPos/ScrOri 3 each.
        import re, collections
        block = out.split("TeamIndex=51\r\n", 1)[1].split("\r\n\r\n", 1)[0]
        counts = collections.Counter(
            m.group(1).lower()
            for m in re.finditer(r"(?m)^([A-Za-z_]\w*)=", block))
        self.assertEqual(dict(counts), {
            "pitpos": 1, "pitori": 1,
            "garpos": 3, "garori": 3,
            "scrpos": 3, "scrori": 3})
        # Byte difference is limited to the inserted sentinel record.
        self.assertEqual(out.replace(sentinel, "", 1), self.AIW_PITS)
        self.assertEqual(stt.validate_aiw_grid_pits(out), [])
        self.assertEqual(out.count("TeamIndex=51"), 1)
        self.assertEqual(out.count("[PITS]"), 1)
        again, details2 = track_to_gtr2._normalize_aiw_pit_sentinel(out)
        self.assertFalse(details2)
        self.assertEqual(again, out)

    def test_existing_51_and_no_pits_unchanged(self):
        with51 = self.AIW_PITS.replace(
            "[PITS]\r\n",
            "[PITS]\r\nTeamIndex=51\r\nPitPos=(0,0,0)\r\n"
            "PitOri=(0,0,0)\r\n", 1)
        out, details = track_to_gtr2._normalize_aiw_pit_sentinel(with51)
        self.assertIsNone(details)
        self.assertEqual(out, with51)
        plain = "[Waypoint]\nnumber_waypoints=1\nwp_pos=(0,0,0)\n"
        out2, details2 = track_to_gtr2._normalize_aiw_pit_sentinel(plain)
        self.assertIsNone(details2)
        self.assertEqual(out2, plain)

    def test_lf_line_endings_preserved(self):
        lf = self.AIW_PITS.replace("\r\n", "\n")
        out, details = track_to_gtr2._normalize_aiw_pit_sentinel(lf)
        self.assertIsNotNone(details)
        self.assertNotIn("\r", out)
        self.assertIn("TeamIndex=51\nPitPos=(32.514,-0.048,209.294)\n", out)

    def test_build_reports_synthesized_sentinel(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            loc = base / "Locations" / "PitTrack"
            layout = loc / "Layout"
            layout.mkdir(parents=True)
            (layout / "Layout.AIW").write_text(
                self.AIW_PITS, encoding="latin-1")
            (layout / "Layout.gdb").write_text(
                "TrackName=\"PitTrack\"\r\n", encoding="latin-1")
            (layout / "Layout.SCN").write_text(SCN, encoding="latin-1")
            target = base / "Target" / "Layout"
            report = track_to_gtr2.build(loc, layout, target, jobs=1)
            self.assertTrue(report["aiw_pit_sentinel"]["added"])
            aiw = (target / "Layout.AIW").read_text("latin-1")
            self.assertEqual(aiw.count("TeamIndex=51"), 1)
            # Exercise the archive-extraction AIW call site too.
            extracted = base / "Extracted"
            ok = track_to_gtr2._extract_member(
                extracted, "Layout.AIW", self.AIW_PITS.encode("latin-1"))
            self.assertTrue(ok)
            aiw2 = (extracted / "Layout.AIW").read_text("latin-1")
            self.assertEqual(aiw2.count("TeamIndex=51"), 1)

class SentinelWaypointNormalizationTest(unittest.TestCase):
    AIW = (
        "//[[gMa1.000f (c)2004]]\r\n"
        "[PITS]\r\n"
        "TeamIndex=0\r\n"
        "PitPos=(10.000,1.000,20.000)\r\n"
        "PitOri=(0.000,0.000,0.000)\r\n"
        "TeamIndex=1\r\n"
        "PitPos=(5.000,2.000,10.000)\r\n"
        "PitOri=(0.000,0.000,0.000)\r\n"
        "\r\n"
        "[Waypoint]\r\n"
        "number_waypoints=6\r\n"
        "wp_pos=(10.0000,0.0000,20.0000)\r\n"
        "wp_perp=(0.0000,0.0000,0.0000)\r\n"
        "wp_width=(1.000,1.000,1.000,1.000)\r\n"
        "wp_dwidth=(1.000,1.000,0.000,0.000)\r\n"
        "wp_path=(0.0000,0.0000)\r\n"
        "wp_galpha=(0.0000)\r\n"
        "wp_score=(0,10.000)\r\n"
        "wp_groove_lat=(0.000000)\r\n"
        "wp_event=(1.000,0,0)\r\n"
        "wp_branchID=(1)\r\n"
        "wp_bitfields=(0)\r\n"
        "WP_PTRS=(5,0,3,1)\r\n"
        "wp_pos=(5.0000,0.0000,10.0000)\r\n"
        "wp_perp=(0.0000,0.0000,0.0000)\r\n"
        "wp_width=(1.000,1.000,1.000,1.000)\r\n"
        "wp_dwidth=(1.000,1.000,0.000,0.000)\r\n"
        "wp_path=(0.0000,0.0000)\r\n"
        "wp_galpha=(0.0000)\r\n"
        "wp_score=(0,20.000)\r\n"
        "wp_groove_lat=(0.000000)\r\n"
        "wp_event=(1.000,0,0)\r\n"
        "wp_branchID=(1)\r\n"
        "wp_bitfields=(0)\r\n"
        "WP_PTRS=(0,1,4,1)\r\n"
        "wp_pos=(0.0000,0.0000,0.0000)\r\n"
        "wp_perp=(0.0000,0.0000,0.0000)\r\n"
        "wp_width=(1.000,1.000,1.000,1.000)\r\n"
        "wp_dwidth=(1.000,1.000,0.000,0.000)\r\n"
        "wp_path=(0.0000,0.0000)\r\n"
        "wp_galpha=(0.0000)\r\n"
        "wp_score=(0,30.000)\r\n"
        "wp_groove_lat=(0.000000)\r\n"
        "wp_event=(1.000,0,0)\r\n"
        "wp_branchID=(1)\r\n"
        "wp_bitfields=(0)\r\n"
        "WP_PTRS=(1,2,4,1)\r\n"
        "wp_pos=(10.0000,1.0500,20.0000)\r\n"
        "wp_perp=(-1.0000,0.0000,0.0000)\r\n"
        "wp_width=(2.000,2.000,2.000,2.000)\r\n"
        "wp_dwidth=(2.000,2.000,0.000,0.000)\r\n"
        "wp_path=(-2.0000,0.0000)\r\n"
        "wp_galpha=(0.0000)\r\n"
        "wp_score=(0,40.000)\r\n"
        "wp_groove_lat=(1.000000)\r\n"
        "wp_event=(1.000,0,0)\r\n"
        "wp_branchID=(106)\r\n"
        "wp_bitfields=(1)\r\n"
        "WP_PTRS=(0,3,2,106)\r\n"
        "wp_pos=(-5.0000,0.0000,0.0000)\r\n"
        "wp_perp=(0.0000,0.0000,0.0000)\r\n"
        "wp_width=(1.000,1.000,1.000,1.000)\r\n"
        "wp_dwidth=(1.000,1.000,0.000,0.000)\r\n"
        "wp_path=(0.0000,0.0000)\r\n"
        "wp_galpha=(0.0000)\r\n"
        "wp_score=(0,50.000)\r\n"
        "wp_groove_lat=(0.000000)\r\n"
        "wp_event=(1.000,0,0)\r\n"
        "wp_branchID=(1)\r\n"
        "wp_bitfields=(0)\r\n"
        "WP_PTRS=(2,4,0,1)\r\n"
        "wp_pos=(5.0000,2.0500,10.0000)\r\n"
        "wp_perp=(-1.0000,0.0000,0.0000)\r\n"
        "wp_width=(3.000,3.000,3.000,3.000)\r\n"
        "wp_dwidth=(3.000,3.000,0.000,0.000)\r\n"
        "wp_path=(-3.0000,0.0000)\r\n"
        "wp_galpha=(0.0000)\r\n"
        "wp_score=(0,60.000)\r\n"
        "wp_groove_lat=(0.000000)\r\n"
        "wp_event=(1.000,0,0)\r\n"
        "wp_branchID=(107)\r\n"
        "wp_bitfields=(1)\r\n"
        "WP_PTRS=(1,5,4,107)\r\n"
        "\r\n")

    def _prepared(self):
        return track_to_gtr2._normalize_aiw_pit_sentinel(self.AIW)[0]

    def test_adds_cloned_branch157_waypoint_stock_shape(self):
        import simbin_text_tool as stt
        before = self._prepared()
        out, details = track_to_gtr2._normalize_aiw_sentinel_waypoint(before)
        self.assertIsNotNone(details)
        self.assertEqual(details["branch_id"], 157)
        self.assertEqual(details["base_branch_id"], 106)
        self.assertEqual(details["index"], 6)
        self.assertEqual(details["cloned_from_branch"], 107)
        self.assertEqual(details["wp_pos"], [5.0, 2.05, 10.0])
        self.assertEqual(details["number_waypoints"], 7)
        old_blocks = [b["stripped"] for b in track_to_gtr2._aiw_waypoint_blocks(before)]
        new_blocks = track_to_gtr2._aiw_waypoint_blocks(out)
        self.assertEqual(len(new_blocks), 7)
        self.assertEqual([b["stripped"] for b in new_blocks[:6]], old_blocks)
        b = new_blocks[6]
        self.assertEqual(b["branch"], 157)
        self.assertEqual(b["ptrs"], (1, 6, 4, 157))
        self.assertTrue(0 <= b["ptrs"][0] < 7 and 0 <= b["ptrs"][2] < 7)
        self.assertEqual(new_blocks[1]["branch"], 1)
        self.assertEqual(new_blocks[4]["branch"], 1)
        self.assertIn("wp_pos=(5.0000,2.0500,10.0000)", b["stripped"])
        self.assertIn("wp_perp=(0.0000,0.0000,0.0000)", b["stripped"])
        self.assertIn("wp_width=(0.000,0.000,0.000,0.000)", b["stripped"])
        self.assertIn("wp_dwidth=(0.000,0.000,0.000,0.000)", b["stripped"])
        self.assertIn("wp_bitfields=(1)", b["stripped"])
        keys = [ln.split("=", 1)[0].strip() for ln in b["stripped"].splitlines() if "=" in ln]
        self.assertEqual(keys, [
            "wp_pos", "wp_perp", "wp_width", "wp_dwidth", "wp_path",
            "wp_galpha", "wp_score", "wp_groove_lat", "wp_event",
            "wp_branchID", "wp_bitfields", "WP_PTRS"])
        self.assertIn("number_waypoints=7\r\n", out)
        self.assertEqual(stt.validate_aiw_waypoints(stt.parse_aiw(out)), [])
        again, details2 = track_to_gtr2._normalize_aiw_sentinel_waypoint(out)
        self.assertIsNone(details2)
        self.assertEqual(again, out)

    def test_noop_without_sentinel_pits_or_existing_branch(self):
        out, det = track_to_gtr2._normalize_aiw_sentinel_waypoint(self.AIW)
        self.assertIsNone(det)
        self.assertEqual(out, self.AIW)
        before = self._prepared()
        out2, det2 = track_to_gtr2._normalize_aiw_sentinel_waypoint(before)
        self.assertIsNotNone(det2)
        with157 = out2.replace("wp_branchID=(157)", "wp_branchID=(157)", 1)
        out3, det3 = track_to_gtr2._normalize_aiw_sentinel_waypoint(with157)
        self.assertIsNone(det3)
        self.assertEqual(out3, with157)

    def test_noop_when_no_pitbox_candidate_near_team0(self):
        # historical edge case: if no branch>=106 pitbox waypoint is
        # near TeamIndex0 PitPos, synthesis must leave the AIW byte-identical
        # (explicit no-op, no invented fallback).
        prepared = self._prepared()
        far = prepared.replace(
            "PitPos=(10.000,1.000,20.000)", "PitPos=(999.000,1.000,999.000)",
            1)
        self.assertNotEqual(far, prepared)
        out, det = track_to_gtr2._normalize_aiw_sentinel_waypoint(far)
        self.assertIsNone(det)
        self.assertEqual(out, far)

    def test_build_and_extract_report_waypoint_once(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            loc = base / "Locations" / "SentinelTrack"
            layout = loc / "Layout"
            layout.mkdir(parents=True)
            (layout / "Layout.AIW").write_text(self.AIW, encoding="latin-1")
            (layout / "Layout.gdb").write_text(
                "SentinelTrack\r\n{\r\n  Max Vehicles = 4\r\n}\r\n",
                encoding="latin-1")
            (layout / "Layout.SCN").write_text(SCN, encoding="latin-1")
            target = base / "Target" / "Layout"
            report = track_to_gtr2.build(loc, layout, target, jobs=1)
            self.assertTrue(report["aiw_pit_sentinel"]["added"])
            self.assertTrue(report["aiw_sentinel_waypoint"]["added"])
            aiw = (target / "Layout.AIW").read_bytes().decode("latin-1")
            self.assertEqual(aiw.count("wp_branchID=(157)"), 1)
            self.assertIn("number_waypoints=7\r\n", aiw)
            extracted = base / "Extracted"
            ok = track_to_gtr2._extract_member(
                extracted, "Layout.AIW", self.AIW.encode("latin-1"))
            self.assertTrue(ok)
            aiw2 = (extracted / "Layout.AIW").read_bytes().decode("latin-1")
            self.assertEqual(aiw2.count("wp_branchID=(157)"), 1)
            self.assertIn("number_waypoints=7\r\n", aiw2)


class HatFloorTdfAndProjectionTest(unittest.TestCase):
    def _make_floor_gmt(self, mat_name: str, x0: float, x1: float,
                        z0: float, z1: float, y: float = 0.0) -> bytes:
        import struct
        import gmt_format
        import vrl_to_gmt
        from corpus_paths import CORPUS_ROOT
        tpl = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
               / "M-FPDriver2.gmt").read_bytes()
        verts = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
        # GTR2 upward winding: cross(v2-v0, v1-v0).y > 0 -> (0, 1, 2) and (0, 2, 3)
        tris = [(0, 1, 2), (0, 2, 3)]
        data = vrl_to_gmt.build_gmt(verts, tris, tpl)
        obj_off = struct.unpack_from("<I", data, 0)[0]
        tail = data[obj_off:]
        _h0, _h1, count = struct.unpack_from("<HHI", tail, 0)
        starts = gmt_format._find_material_starts(tail, count)
        out = bytearray(data)
        enc = mat_name.encode("ascii")[:63]
        for st in starts:
            off = obj_off + st
            out[off:off + 64] = enc + b"\0" * (64 - len(enc))
        return bytes(out)

    def test_tdf_prefix_fixes_non_tdf_garage_floor_and_leaves_floored_untouched(self):
        from corpus_paths import CORPUS_ROOT
        if not (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
                / "M-FPDriver2.gmt").is_file():
            self.skipTest("GTR2 template GMT not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = Path(td) / "TrackPkg"
            pkg.mkdir()
            # Team0 sits on PBUILD_CEMENT_DARK (non-TDF floor, z in [-5, 5]);
            # Team1 sits at z=-10 (NO floor at all) with PitPos at z=0 (floored).
            gmt = self._make_floor_gmt("PBUILD_CEMENT_DARK", -10.0, 20.0, -5.0, 5.0, y=0.0)
            (pkg / "floor.gmt").write_bytes(gmt)
            (pkg / "Track.trk").write_text(
                "CUBEASF\r\nInstance=floor\r\n{\r\n"
                "  MeshFile=floor.gmt CollTarget=True HATTarget=True\r\n"
                "}\r\n", encoding="latin-1")
            (pkg / "Track.aiw").write_text(
                "[PITS]\r\n"
                "TeamIndex=0\r\n"
                "PitPos=(1.000,0.000,2.000)\r\n"
                "PitOri=(0.000,0.000,0.000)\r\n"
                "GarPos=(0,1.000,0.000,0.000)\r\n"
                "GarOri=(0,0.000,0.000,0.000)\r\n"
                "TeamIndex=1\r\n"
                "PitPos=(10.000,0.000,2.000)\r\n"
                "PitOri=(0.000,0.000,0.000)\r\n"
                "GarPos=(0,10.000,0.000,-10.000)\r\n"
                "GarOri=(0,0.000,0.000,0.000)\r\n",
                encoding="latin-1")
            before = track_to_gtr2.audit_garpos_hat_floors(pkg)
            self.assertFalse(before["clean"])
            self.assertEqual(before["garpos0_non_tdf_only_count"], 1)
            self.assertEqual(before["garpos0_geometrically_unfloored_count"], 1)

            fix = track_to_gtr2._project_garpos_to_hat_floor_in_package(pkg)
            self.assertIsNotNone(fix)
            self.assertIn("PBUILD_CEMENT_DARK", fix["tdf_prefix_fix"]["renamed_materials"])
            self.assertTrue(
                fix["tdf_prefix_fix"]["renamed_materials"]["PBUILD_CEMENT_DARK"].startswith("CONC_"))
            # Only Team1 (genuinely unfloored) was projected; Team0 stayed in its garage!
            self.assertEqual(fix["modified"], 1)
            self.assertEqual(fix["details"][0]["team"], 1)

            after = track_to_gtr2.audit_garpos_hat_floors(pkg)
            self.assertTrue(after["clean"], after)
            self.assertEqual(after["garpos0_tdf_floored"], 2)

    def test_normalize_trk_view_fixes_clear_and_clipplanes(self):
        trk = (
            "View=mainview\r\n"
            "{\r\n"
            "  Clear=False\r\n"
            "  ClipPlanes=(0.50,1000000.00)\r\n"
            "  View=rearview\r\n"
            "  {\r\n"
            "    Clear=False\r\n"
            "    ClipPlanes=(0.50, 300.00)\r\n"
            "  }\r\n"
            "}\r\n"
        )
        out, info = track_to_gtr2._normalize_trk_view(trk)
        self.assertEqual(info["clear_fixed"], 2)
        self.assertEqual(info["clip_clamped"], 1)
        self.assertNotIn("Clear=False", out)
        self.assertIn("ClipPlanes=(0.50, 1500.00)", out)
        self.assertIn("ClipPlanes=(0.50, 300.00)", out)


if __name__ == "__main__":
    unittest.main()
