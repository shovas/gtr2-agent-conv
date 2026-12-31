import sys
import hashlib
import struct
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import gmt_format  # noqa: E402


class GmtFormatTest(unittest.TestCase):
    def test_standard_one_digit_split_counter_shape_gate(self):
        decode = gmt_format._decode_texture_name_field

        def field(first: bytes, suffix: bytes) -> bytes:
            return (first + b"\0" + suffix).ljust(64, b"\0")

        for words in ((0x20014, 6), (0, 1)):
            with self.subTest(words=words):
                raw = field(b"DUNLOP_TREAD", b"2.DDS")
                self.assertEqual(decode(raw, w0=words[0], w1=words[1]),
                                 "DUNLOP_TREAD02.DDS")
                self.assertEqual(raw, field(b"DUNLOP_TREAD", b"2.DDS"))
                self.assertEqual(decode(field(b"STYLE1", b"2.BMP"),
                                        w0=words[0], w1=words[1]),
                                 "STYLE102.BMP")
                self.assertEqual(decode(field(b"STYLE1", b"02.DDS"),
                                        w0=words[0], w1=words[1]),
                                 "STYLE102.DDS")
                self.assertEqual(decode(field(b"STYLE1", b"002.DDS"),
                                        w0=words[0], w1=words[1]),
                                 "STYLE1002.DDS")
                self.assertEqual(decode(field(b"STYLE1", b"2.MP3"),
                                        w0=words[0], w1=words[1]),
                                 "STYLE12.MP3")
                self.assertEqual(decode(field(b"STYLE1", b"2.DDS\0JUNK"),
                                        w0=words[0], w1=words[1]),
                                 "STYLE1")
                self.assertEqual(decode(field(b"STYLE1.DDS", b"2.DDS"),
                                        w0=words[0], w1=words[1]),
                                 "STYLE1.DDS2.DDS")
                no_padding = b"X" * 58 + b"\0" + b"2.DDS"
                self.assertEqual(len(no_padding), 64)
                self.assertEqual(decode(no_padding, w0=words[0], w1=words[1]),
                                 "X" * 58 + "2.DDS")
        self.assertEqual(decode(field(b"STYLE1", b"2.DDS"),
                                w0=24, w1=0xffffffff), "STYLE12.DDS")
        self.assertEqual(decode(field(b"STYLE1", b"2.DDS"),
                                w0=7, w1=8), "STYLE12.DDS")

    def test_texture_name_decoder_respects_alternate_family_complete_name(self):
        def name(field: bytes, w0: int, w1: int, gate: int = 2) -> str:
            raw = bytearray(gmt_format.MATERIAL_TEXCOUNT_OFF + 4 + 184)
            struct.pack_into("<I", raw, gmt_format.MATERIAL_TEXCOUNT_OFF, 1)
            pos = gmt_format.MATERIAL_TEXCOUNT_OFF + 4
            raw[pos:pos + 64] = field.ljust(64, bytes(1))
            struct.pack_into("<III", raw, pos + 64, w0, w1, gate)
            return gmt_format.material_texture_records(
                SimpleNamespace(raw=bytes(raw)))[0]["name"]

        self.assertEqual(name(b"f3_rtec_bar.tga\0" + b"0.TGA", 24,
                              0xffffffff), "f3_rtec_bar.tga")
        self.assertEqual(name(b"F3_RTEC_BAR.DDS\0" + b"1.DDS", 24,
                              0xffffffff), "F3_RTEC_BAR.DDS")
        # Race07 split fields without a complete pre-NUL extension retain
        # their existing joined-name behavior, even for alternate records.
        self.assertEqual(name(b"STYLE1\0" + b"02.DDS", 24,
                              0xffffffff), "STYLE102.DDS")
        self.assertEqual(name(b"STYLE1\0" + b"02.DDS", 0x20014,
                              6), "STYLE102.DDS")
        # Unobserved record words and non-image extensions are unaffected.
        self.assertEqual(name(b"f3_rtec_bar.tga\0" + b"0.TGA", 0,
                              1), "f3_rtec_bar.tga0.TGA")
        self.assertEqual(name(b"movie.avi\0" + b"0.TGA", 24,
                              0xffffffff), "movie.avi0.TGA")

    def test_tc2000_tach_source_texture_field_readback(self):
        import isi_crypt
        import mas_tool

        source = (CORPUS_ROOT / "TC2000" / "GameData" / "Vehicles"
                  / "TC2000_2009" / "autos.mas")
        if not source.is_file():
            self.skipTest("TC 2000 source corpus unavailable")
        source_entries = {e.name.upper(): e.data
                          for e in mas_tool.read_archive(source)[1]}
        field = b"f3_rtec_bar.tga\0" + b"0.TGA\0" + bytes(42)
        cases = (
            ("FIAT_TACH.GMT",
             "219224cd2353f218d2cb9d05ed4ed891fac32450955a9e05c731a03c98a30c2b",
             "d862e03d52b06690ee8b0441e27afb96d642a13b8c4db977c7448743a4012fb3"),
            ("MEGANE_TACH.GMT",
             "a313cc3812d9a0009e0eef7e6a3f998aa8e10ccd1fbcdd9e7b9e06ffa3d3f891",
             "4fc1a7066ad0bef23bda13dcded2915297eaeb4f43d110bf916d20961ab4edc8"),
        )
        for member, source_sha, decrypted_sha in cases:
            with self.subTest(member=member):
                encrypted = source_entries[member]
                decrypted = isi_crypt.decrypt_bytes(encrypted, skip=4)
                self.assertEqual(hashlib.sha256(encrypted).hexdigest(), source_sha)
                self.assertEqual(hashlib.sha256(decrypted).hexdigest(), decrypted_sha)
                self.assertEqual(decrypted[0x72e6:0x72e6 + 64], field)
                self.assertEqual(decrypted.count(field), 99)
        image = source_entries["F3_RTEC_BAR.TGA"]
        self.assertEqual(len(image), 4140)
        self.assertEqual(
            hashlib.sha256(image).hexdigest(),
            "9e04ab7645c1a921ba0d53658972030703c1e626ecde20f1c49ba0e0dc12ed89")

    def test_parse_write_roundtrip_real(self):
        p = CORPUS_ROOT / "GTR2Steam/GameData/Teams/M-FPDriver.gmt"
        if not p.exists():
            self.skipTest("GTR2 GMT not present")
        g = gmt_format.parse_gmt(p)
        out = gmt_format.write_gmt(g)
        self.assertEqual(out, p.read_bytes())
        self.assertTrue(g.mesh_count >= 1)
        self.assertEqual(g.magic, gmt_format.GMT_MAGIC)

    def test_parse_write_roundtrip_gtl(self):
        p = CORPUS_ROOT / "GTLSteam/GameData/Teams/M-FPDriver.gmt"
        if not p.exists():
            self.skipTest("GTL GMT not present")
        g = gmt_format.parse_gmt(p)
        out = gmt_format.write_gmt(g)
        self.assertEqual(out, p.read_bytes())

    def test_mesh_material_index_in_range(self):
        p = CORPUS_ROOT / "GTR2Steam/GameData/Teams/M-FPDriver.gmt"
        if not p.exists():
            self.skipTest("GTR2 GMT not present")
        g = gmt_format.parse_gmt(p)
        # tail header has u32 count at +4
        if len(g.tail) >= 8:
            import struct
            mat_count = struct.unpack_from('<I', g.tail, 4)[0]
            for m in g.meshes:
                self.assertLess(m.record.material_index, mat_count)

    def test_roundtrip_from_archive_sample(self):
        mas_p = CORPUS_ROOT / "GTR2Steam/GameData/Teams/24H/BMW M3GTR Teams/BMW_M3GTR_OBJ.gtr"
        if not mas_p.exists():
            self.skipTest("archive not present")
        import importlib.util
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        for name, data in mas.mas_unpack_to_data(str(mas_p)):
            if name.lower().endswith('.gmt'):
                g = gmt_format.parse_gmt(name, data=data)
                out = gmt_format.write_gmt(g)
                self.assertEqual(out, data)
                break

    def test_vertex_stride_and_material_index(self):
        mas_p = CORPUS_ROOT / "GTR2Steam/GameData/Teams/24H/BMW M3GTR Teams/BMW_M3GTR_OBJ.gtr"
        if not mas_p.exists():
            self.skipTest("archive not present")
        import importlib.util, struct
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        for name, data in mas.mas_unpack_to_data(str(mas_p)):
            if name.lower().endswith('.gmt'):
                g = gmt_format.parse_gmt(name, data=data)
                self.assertIn(g.meshes[0].record.vertex_stride, (32, 48))
                if len(g.tail) >= 8:
                    mat_count = struct.unpack_from('<I', g.tail, 4)[0]
                    for m in g.meshes:
                        self.assertLess(m.record.material_index, mat_count)
                break

    def test_material_l0_heuristic_bumper_a(self):
        mas_p = CORPUS_ROOT / "GTR2Steam/GameData/Teams/24H/BMW M3GTR Teams/BMW_M3GTR_OBJ.gtr"
        if not mas_p.exists():
            self.skipTest("archive not present")
        import importlib.util
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        for name, data in mas.mas_unpack_to_data(str(mas_p)):
            if name == 'BMW_M3GTR_BUMPER_A.GMT':
                g = gmt_format.parse_gmt(name, data=data)
                self.assertEqual([m.name for m in g.materials], ['WC_TEAM_BODY1_PA', 'WC_TEAM_BODY2_FL'])
                self.assertTrue(g.materials[0].strings[1].startswith('L0'))
                self.assertEqual(g.materials[0].stages[0].name, 'L0CMAPT0')
                self.assertEqual(g.materials[1].stages[0].name, 'L0DIFFUSET0')
                break

    def test_48byte_vertex_blocks(self):
        mas_p = CORPUS_ROOT / "GTR2Steam/GameData/Scripts/crew.gtr"
        if not mas_p.exists():
            self.skipTest("crew.gtr not present")
        import importlib.util
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        for name, data in mas.mas_unpack_to_data(str(mas_p)):
            if name == 'FUELHOSE.GMT':
                g = gmt_format.parse_gmt(name, data=data)
                m = g.meshes[0].record
                self.assertEqual(m.vertex_stride, 48)
                self.assertTrue(m.has_extra_vertex_block)
                self.assertEqual(m.vertex_block2_offset, m.vertex_offset + m.vertex_count * 32)
                self.assertEqual(m.vertex_end, m.vertex_offset + m.vertex_count * 48)
                break

    def test_extra_vertex_stream_offsets(self):
        mas_p = CORPUS_ROOT / "GTR2Steam/GameData/Locations/Anderstorp/Anderstorp.gtr"
        if not mas_p.exists():
            self.skipTest("Anderstorp.gtr not present")
        import importlib.util
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        for name, data in mas.mas_unpack_to_data(str(mas_p)):
            if name == 'ANNOUNCERSOUND01.GMT':
                g = gmt_format.parse_gmt(name, data=data)
                r = g.meshes[0].record
                self.assertEqual((r.vertex_count, r.vertex_offset, r.raw[6], r.stream2_end, r.stream3_end), (20, 1164, 1804, 2444, 3084))
                m = g.meshes[0]
                self.assertEqual(len(m.stream2_data), 20 * 32)
                self.assertEqual(len(m.stream3_data), 20 * 32)
                self.assertEqual(gmt_format.write_gmt(g), data)
                break

    def test_decoded_base_vertices_roundtrip(self):
        mas_p = CORPUS_ROOT / "GTR2Steam/GameData/Teams/24H/BMW M3GTR Teams/BMW_M3GTR_OBJ.gtr"
        if not mas_p.exists():
            self.skipTest("archive not present")
        import importlib.util
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        for name, data in mas.mas_unpack_to_data(str(mas_p)):
            if name == 'BMW_M3GTR_BUMPER_A.GMT':
                g = gmt_format.parse_gmt(name, data=data)
                self.assertEqual(gmt_format.write_gmt(g), data)
                v = g.meshes[0].base_vertices[0]
                self.assertAlmostEqual(v.x, 0.6859208345413208, places=4)
                self.assertAlmostEqual(v.nx, 0.23175576329231262, places=4)
                self.assertEqual(v.f7, 0xFFFFFFFF)
                break

    def test_48byte_extra_block_and_driver_style(self):
        import struct, math, importlib.util
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)

        crew = CORPUS_ROOT / "GTR2Steam/GameData/Scripts/crew.gtr"
        if crew.exists():
            for name, data in mas.mas_unpack_to_data(str(crew)):
                if name == 'FUELHOSE.GMT':
                    g = gmt_format.parse_gmt(name, data=data)
                    self.assertEqual(gmt_format.write_gmt(g), data)
                    m = g.meshes[0]
                    self.assertTrue(m.record.has_extra_vertex_block)
                    self.assertEqual(len(m.extra_vertex_data), m.record.vertex_count * 16)
                    self.assertEqual(len(m.extra_vertices), m.record.vertex_count)
                    vals = struct.unpack_from('<4f', m.extra_vertex_data, 0)
                    self.assertEqual(vals[0], 0.0)
                    self.assertTrue(math.isnan(vals[1]))
                    self.assertEqual(vals[2], 0.0)
                    self.assertEqual(vals[3], 0.0)
                    self.assertEqual(m.extra_vertices[0].raw_u32[0], 0)
                    self.assertEqual(m.extra_vertices[0].raw_u32[2], 0)
                    break

        talent = CORPUS_ROOT / "GTR2Steam/GameData/Teams/TALENT.GTR"
        if talent.exists():
            for name, data in mas.mas_unpack_to_data(str(talent)):
                if name == 'EXT_DRIVER_STYLE01.GMT':
                    g = gmt_format.parse_gmt(name, data=data)
                    self.assertEqual(gmt_format.write_gmt(g), data)
                    m = g.meshes[0]
                    self.assertTrue(m.record.has_extra_vertex_block)
                    self.assertEqual(m.record.vertex_stride, 48)
                    self.assertEqual(len(m.extra_vertex_data), m.record.vertex_count * 16)
                    break

    def test_material_stage_strings(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)

        samples = [
            (CORPUS_ROOT / "GTR2Steam/GameData/Teams/24H/BMW M3GTR Teams/BMW_M3GTR_OBJ.gtr", 'BMW_M3GTR_BUMPER_A.GMT',
             lambda g: ('BMW_M3GTR_BODY1.TGA' in g.materials[0].strings and 'EMAP_PAINT.DDS' in g.materials[0].strings and 'L0CMAPT0' in g.materials[0].stages[0].strings)),
            (CORPUS_ROOT / "GTR2Steam/GameData/Scripts/crew.gtr", 'FUELHOSE.GMT',
             lambda g: ('FUELHOSE.DDS' in g.materials[0].strings and g.materials[0].stages[0].name == 'L0DIFFUSET0')),
            (CORPUS_ROOT / "GTR2Steam/GameData/Teams/TALENT.GTR", 'EXT_DRIVER_STYLE01.GMT',
             lambda g: ('BODY_BLACKWHITE.DDS' in g.materials[0].strings)),
            (CORPUS_ROOT / "GTR2Steam/GameData/Locations/Anderstorp/Anderstorp.gtr", 'ANNOUNCERSOUND01.GMT',
             lambda g: ('ROAD_S.TGA' in g.materials[0].strings and 'ROAD_B.TGA' in g.materials[0].strings)),
        ]
        for mas_p, gmt_name, check in samples:
            if not mas_p.exists():
                continue
            for name, data in mas.mas_unpack_to_data(str(mas_p)):
                if name == gmt_name:
                    g = gmt_format.parse_gmt(name, data=data)
                    self.assertEqual(gmt_format.write_gmt(g), data)
                    self.assertTrue(check(g), gmt_name)
                    break

    def test_detomaso_rainscreen_header_repair_roundtrip(self):
        # Known odd case: not ISI 16-byte-header encrypted; header magic/flags are mangled.
        # Repairing to normal GMT magic+flags yields a structurally parseable/lossless-roundtrip GMT.
        import importlib.util, struct
        mas_p = CORPUS_ROOT / "GTLSteam/GameData/Teams/GTC-TC-76/Detomaso Pantera/DETOMASO_PANTERA_CPIT.gtl"
        if not mas_p.exists():
            self.skipTest("GTL DETOMASO CPIT not present")
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        normal = bytes.fromhex('c8cfd2d8ced8e6c3d6ded8bebba7bf90')
        for name, data in mas.mas_unpack_to_data(str(mas_p)):
            if name.upper() == 'DETOMASO_PANTERA_RAINSCREEN.GMT':
                repaired = bytearray(data)
                repaired[4:8] = struct.pack('<I', 0)
                repaired[8:24] = normal
                repaired = bytes(repaired)
                g = gmt_format.parse_gmt(name, data=repaired)
                self.assertEqual(g.mesh_count, 0)
                self.assertTrue(any('RAIN_ANIM' in s for s in g.materials[0].strings))
                self.assertEqual(gmt_format.write_gmt(g), repaired)
                return
        self.skipTest("DETOMASO_PANTERA_RAINSCREEN.GMT not found")

    def test_stage_type_map_new_layout(self):
        import glob
        import mas_tool
        materials = []
        count = 0
        paths = sorted(glob.glob(str(CORPUS_ROOT / "GTR2Steam" / "**" / "*.gtr"), recursive=True))
        paths += sorted(glob.glob(str(CORPUS_ROOT / "GTR2Steam" / "**" / "*.mas"), recursive=True))
        for archive in paths:
            try:
                _, entries = mas_tool.read_archive(archive)
            except Exception:
                continue
            for entry in entries:
                if not entry.name.lower().endswith(".gmt"):
                    continue
                try:
                    g = gmt_format.parse_gmt("x.gmt", entry.data or b"")
                except Exception:
                    continue
                materials.extend(g.materials)
                count += 1
            if count >= 400:
                break
        if not materials:
            self.skipTest("GTR2 archived GMTs not present")
        tmap = gmt_format.build_stage_type_map(materials)
        # Per-format values differ from RaceGMT (see race_gmt tests).
        self.assertEqual(tmap["L0DIFFUSET0"][0], 1)
        self.assertEqual(tmap["L1BUMPSPECMAPT0"][0], 5)
        self.assertEqual(tmap["L1SPECULART0"][0], 4)

    def test_material_header_and_stage_trailing_params_observed(self):
        # Observed (semantics unconfirmed) numeric fields in material header and stage tails.
        import importlib.util, struct
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        mas_p = CORPUS_ROOT / "GTR2Steam/GameData/Teams/24H/BMW M3GTR Teams/BMW_M3GTR_OBJ.gtr"
        if not mas_p.exists():
            self.skipTest("archive not present")
        for name, data in mas.mas_unpack_to_data(str(mas_p)):
            if name == 'BMW_M3GTR_BUMPER_A.GMT':
                g = gmt_format.parse_gmt(name, data=data)
                self.assertEqual(gmt_format.write_gmt(g), data)
                m = g.materials[0]
                self.assertEqual(len(m.header_raw), 152)
                hdr = struct.unpack_from('<38I', m.header_raw)
                self.assertEqual(hdr[32:38], (1065353216, 2, 1, 1109393408, 0, 3))
                self.assertEqual((m.stages[0].tail_u32_64, m.stages[0].tail_u32_65), (3, 4))
                self.assertEqual((m.stages[1].tail_u32_64, m.stages[1].tail_u32_65), (7, 3))
                return
        self.skipTest("sample not found")


    def test_material_header_observed_invariants(self):
        # Observed across large L0-heuristic GMT sample (semantics unconfirmed):
        # hdr_u32[6..15]==0, [20..23]==1.0f, [28]==1.0f, [32]==1.0f, [36]==0.
        import importlib.util, struct, glob, os
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))[:8]
        archives += sorted(glob.glob(str(CORPUS_ROOT / 'GTLSteam/GameData/**/*.gtl'), recursive=True))[:4]
        if not archives:
            self.skipTest("no archives")
        checked = 0
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt'):
                    continue
                g = gmt_format.parse_gmt(name, data=data)
                self.assertEqual(gmt_format.write_gmt(g), data)
                for m in g.materials:
                    if len(m.header_raw) < 152:
                        continue
                    # Only assert on L0-heuristic/confident materials
                    if not m.stages or not m.stages[0].name.startswith('L0'):
                        continue
                    hdr = struct.unpack_from('<38I', m.header_raw)
                    self.assertEqual(hdr[6:16], (0,)*10)
                    self.assertEqual(hdr[20:24], (1065353216,)*4)
                    self.assertEqual(hdr[28], 1065353216)
                    self.assertEqual(hdr[32], 1065353216)
                    self.assertEqual(hdr[36], 0)
                    checked += 1
        self.assertGreater(checked, 0)

    def test_material_texture_strings_in_stage3_observed(self):
        # Observed in large L0-heuristic sample: texture filename strings (.DDS/.TGA/.BMP)
        # appear in stage block 3, not stages 0-2, for nearly all materials.
        import importlib.util, struct, glob, os, re
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))[:6]
        archives += sorted(glob.glob(str(CORPUS_ROOT / 'GTLSteam/GameData/**/*.gtl'), recursive=True))[:3]
        if not archives:
            self.skipTest("no archives")
        tex_re = re.compile(br'\.(DDS|TGA|BMP)', re.I)
        s0=s1=s2=s3=0
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt'): continue
                g = gmt_format.parse_gmt(name, data=data)
                for m in g.materials:
                    if not m.stages or not m.stages[0].name.startswith('L0'): continue
                    for si, st in enumerate(m.stages[:4]):
                        has = bool(tex_re.search(st.raw))
                        if si==0 and has: s0+=1
                        if si==1 and has: s1+=1
                        if si==2 and has: s2+=1
                        if si==3 and has: s3+=1
        self.assertEqual(s0, 0)
        self.assertEqual(s1, 0)
        self.assertEqual(s2, 0)
        self.assertGreater(s3, 0)

    def test_stage3_texture_offsets_observed(self):
        # Observed: stage-3 texture filename strings commonly appear at offsets 28 and/or 200
        # within the 264-byte stage block. Semantics unconfirmed.
        import importlib.util, struct, glob, os, re
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))[:6]
        archives += sorted(glob.glob(str(CORPUS_ROOT / 'GTLSteam/GameData/**/*.gtl'), recursive=True))[:3]
        if not archives:
            self.skipTest("no archives")
        tex_re = re.compile(br'[ -~]{4,}\.(DDS|TGA|BMP)\x00', re.I)
        at28=at200=other=0
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt'): continue
                g = gmt_format.parse_gmt(name, data=data)
                for m in g.materials:
                    if not m.stages or not m.stages[0].name.startswith('L0'): continue
                    if len(m.stages) < 4: continue
                    st3 = m.stages[3].raw
                    for mm in tex_re.finditer(st3):
                        o = mm.start()
                        if o == 28: at28 += 1
                        elif o == 200: at200 += 1
                        else: other += 1
        self.assertGreater(at28, 0)
        self.assertGreater(at200, 0)
        # observed dominant offsets; allow rare others but they should be few
        self.assertGreater(at28 + at200, other * 10)

    def test_stage3_texture_slot_patterns_observed(self):
        # Observed: stage-3 texture slots commonly (28,200) or (28,); semantics unconfirmed.
        import importlib.util, struct, glob, os, re
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))[:6]
        archives += sorted(glob.glob(str(CORPUS_ROOT / 'GTLSteam/GameData/**/*.gtl'), recursive=True))[:3]
        if not archives:
            self.skipTest("no archives")
        tex_re = re.compile(br'[\x20-\x7e]{4,}\.(DDS|TGA|BMP)\x00', re.I)
        both=one=none=other=0
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt'): continue
                g = gmt_format.parse_gmt(name, data=data)
                for m in g.materials:
                    if not m.stages or not m.stages[0].name.startswith('L0'): continue
                    if len(m.stages) < 4: continue
                    offs = tuple(mm.start() for mm in tex_re.finditer(m.stages[3].raw))
                    if offs == (28,200): both+=1
                    elif offs == (28,): one+=1
                    elif offs == (): none+=1
                    else: other+=1
        self.assertGreater(both, 0)
        self.assertGreater(one, 0)
        self.assertGreater(both+one, other)


    def test_common_stage_shader_names_observed(self):
        # Observed common stage 0-2 shader names in L0-heuristic materials (semantics unconfirmed).
        import importlib.util, glob, os
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))[:6]
        archives += sorted(glob.glob(str(CORPUS_ROOT / 'GTLSteam/GameData/**/*.gtl'), recursive=True))[:3]
        if not archives:
            self.skipTest("no archives")
        seen = set()
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt'): continue
                g = gmt_format.parse_gmt(name, data=data)
                for m in g.materials:
                    if not m.stages or not m.stages[0].name.startswith('L0'): continue
                    for st in m.stages[:3]:
                        if st.name: seen.add(st.name)
        for expected in ['L0NOLIGHTING','L0DIFFUSET0','L1DIFFUSET0','L1BUMPSPECMAPT0','L2USEVERTEXPIXEL','L2SPECULART0']:
            self.assertIn(expected, seen)

    def test_material_shader_property(self):
        m = gmt_format.GmtMaterial(index=0, raw=b'', name='MAT', strings=['MAT', 'L2BUMPSPECMAPT0', 'tex.dds'])
        self.assertEqual(m.shader, 'L2BUMPSPECMAPT0')
        self.assertIsNone(gmt_format.GmtMaterial(index=0, raw=b'', name='M', strings=['M', 'tex.dds']).shader)
        self.assertIsNone(gmt_format.GmtMaterial(index=0, raw=b'', name='M', strings=[]).shader)

    def test_stage3_observed_param_fields(self):
        # Observed: stage-3 u32 at offset 24 and 92 have common value distributions; semantics unconfirmed.
        import importlib.util, struct, glob, os, collections
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))[:6]
        archives += sorted(glob.glob(str(CORPUS_ROOT / 'GTLSteam/GameData/**/*.gtl'), recursive=True))[:3]
        if not archives:
            self.skipTest("no archives")
        c24=collections.Counter(); c92=collections.Counter(); total=0
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt'): continue
                g = gmt_format.parse_gmt(name, data=data)
                for m in g.materials:
                    if not m.stages or not m.stages[0].name.startswith('L0'): continue
                    if len(m.stages)<4: continue
                    st3=m.stages[3].raw
                    c24[struct.unpack_from('<I',st3,24)[0]]+=1
                    c92[struct.unpack_from('<I',st3,92)[0]]+=1
                    total+=1
        self.assertGreater(total, 0)
        self.assertIn(131096, c92)
        self.assertIn(24, c92)
        self.assertTrue(set(c24).issubset(set(range(0,256))) or max(c24) < 1000)

    def test_mesh_stream2_stream3_stride_observed(self):
        # Observed: when present, stream2 (rec[6]..rec[7]) and stream3 (rec[7]..rec[8])
        # are 32 bytes per vertex. Semantics unconfirmed.
        import importlib.util, glob, os
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))[:6]
        archives += sorted(glob.glob(str(CORPUS_ROOT / 'GTLSteam/GameData/**/*.gtl'), recursive=True))[:3]
        if not archives:
            self.skipTest("no archives")
        seen_s2=seen_s3=0
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt'): continue
                g = gmt_format.parse_gmt(name, data=data)
                for mesh in g.meshes:
                    vc = mesh.record.vertex_count
                    if vc <= 0: continue
                    if mesh.stream2_data:
                        self.assertEqual(len(mesh.stream2_data), vc * 32)
                        seen_s2 += 1
                    if mesh.stream3_data:
                        self.assertEqual(len(mesh.stream3_data), vc * 32)
                        seen_s3 += 1
        self.assertGreater(seen_s2, 0)
        self.assertGreater(seen_s3, 0)

    def test_mesh_record_observed_invariants(self):
        # Observed in scanned GTR2/GTL GMTs: rec[0]==0, vertex stride 32 or 48 (or 0 for empty).
        import importlib.util, glob, os
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))[:6]
        archives += sorted(glob.glob(str(CORPUS_ROOT / 'GTLSteam/GameData/**/*.gtl'), recursive=True))[:3]
        if not archives:
            self.skipTest("no archives")
        total=0
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt'): continue
                g = gmt_format.parse_gmt(name, data=data)
                for mesh in g.meshes:
                    r = mesh.record.raw
                    self.assertEqual(r[0], 0)
                    vc = r[3]
                    if vc > 0 and r[6] > r[4] and (r[6]-r[4]) % vc == 0:
                        st = (r[6]-r[4]) // vc
                        self.assertIn(st, (32, 48))
                    total += 1
        self.assertGreater(total, 0)

    def test_mesh_flag_bit0x20_correlates_with_stream23(self):
        # Observed: mesh rec[1] bit 0x20 set iff stream2/3 blocks present (scanned sample).
        import importlib.util, glob, os
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))[:6]
        archives += sorted(glob.glob(str(CORPUS_ROOT / 'GTLSteam/GameData/**/*.gtl'), recursive=True))[:3]
        if not archives:
            self.skipTest("no archives")
        total=s23=0
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt'): continue
                g = gmt_format.parse_gmt(name, data=data)
                for mesh in g.meshes:
                    r = mesh.record.raw
                    vc=r[3]; v6,v7,v8=r[6],r[7],r[8]
                    has_s23 = vc>0 and v7>v6 and v8>v7 and v6>0
                    self.assertEqual(bool(r[1] & 0x20), has_s23)
                    if has_s23: s23+=1
                    total+=1
        self.assertGreater(total, 0)
        self.assertGreater(s23, 0)

    def test_mesh_flag_bits_observed(self):
        # Observed in scanned samples: bit 0 always set, bit 14 always set, bit 1 set iff 48-byte extra vertex block.
        import importlib.util, glob, os
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))[:6]
        archives += sorted(glob.glob(str(CORPUS_ROOT / 'GTLSteam/GameData/**/*.gtl'), recursive=True))[:3]
        if not archives:
            self.skipTest("no archives")
        total=extra=0
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt'): continue
                g = gmt_format.parse_gmt(name, data=data)
                for mesh in g.meshes:
                    r = mesh.record.raw
                    f=r[1]
                    self.assertTrue(f & 0x1)
                    self.assertTrue(f & 0x4000)
                    vc,vo,v5,v6=r[3],r[4],r[5],r[6]
                    has_extra = vc>0 and v5==vo+vc*32 and v6==vo+vc*48
                    self.assertEqual(bool(f & 0x2), has_extra)
                    if has_extra: extra+=1
                    total+=1
        self.assertGreater(total, 0)

    def test_vertex_f0_is_first_vertex_marker(self):
        import glob
        import mas_tool
        indices = []
        for archive in glob.glob(str(CORPUS_ROOT / "GTR2Steam" / "**" / "*.gtr"), recursive=True):
            try:
                _, entries = mas_tool.read_archive(archive)
            except Exception:
                continue
            for entry in entries:
                data = entry.data or b""
                if data[8:24] != bytes.fromhex("c8cfd2d8ced8e6c3d6ded8bebba7bf90"):
                    continue
                try:
                    parsed = gmt_format.parse_gmt("x.gmt", data)
                except Exception:
                    continue
                for mesh in parsed.meshes:
                    for i, vertex in enumerate(mesh.base_vertices):
                        if vertex.f0:
                            indices.append(i)
            if len(indices) > 200:
                break
        if not indices:
            self.skipTest("GTR2 archived GMTs not present")
        # Only the first vertex of a mesh ever has a non-zero f0.
        self.assertTrue(all(i == 0 for i in indices))

    def test_vertex_f7_is_argb_color(self):
        import glob
        import mas_tool
        colors = {}
        total = white = 0
        for archive in glob.glob(str(CORPUS_ROOT / "GTR2Steam" / "**" / "*.gtr"), recursive=True):
            try:
                _, entries = mas_tool.read_archive(archive)
            except Exception:
                continue
            for entry in entries:
                data = entry.data or b""
                if data[8:24] != bytes.fromhex("c8cfd2d8ced8e6c3d6ded8bebba7bf90"):
                    continue
                try:
                    parsed = gmt_format.parse_gmt("x.gmt", data)
                except Exception:
                    continue
                for mesh in parsed.meshes:
                    for vertex in mesh.base_vertices:
                        total += 1
                        colors[vertex.f7] = colors.get(vertex.f7, 0) + 1
                        white += vertex.f7 == 0xFFFFFFFF
            if total > 40000:
                break
        if not total:
            self.skipTest("GTR2 archived GMTs not present")
        self.assertGreater(white / total, 0.9)
        other = {k: v for k, v in colors.items() if k != 0xFFFFFFFF}
        self.assertTrue(other)
        # Non-default values are ARGB with alpha 0xFF and near-equal RGB.
        for value in other:
            self.assertEqual(value >> 24, 0xFF)
            r, g, b = (value >> 16) & 0xFF, (value >> 8) & 0xFF, value & 0xFF
            self.assertLess(max(r, g, b) - min(r, g, b), 8)

    def test_vertex_base_f0_mostly_zero_observed(self):
        # Observed: base vertex f0 (u32 at offset 0 of 32-byte vertex) is 0 in vast majority of samples.
        import importlib.util, glob, os
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))[:4]
        archives += sorted(glob.glob(str(CORPUS_ROOT / 'GTLSteam/GameData/**/*.gtl'), recursive=True))[:2]
        if not archives:
            self.skipTest("no archives")
        zero=nonzero=0
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt'): continue
                g = gmt_format.parse_gmt(name, data=data)
                for mesh in g.meshes:
                    for v in mesh.base_vertices[:20]:
                        if v.f0 == 0: zero += 1
                        else: nonzero += 1
        self.assertGreater(zero, nonzero * 10)

    def test_header_flags_observed_mask(self):
        # Observed in normal-magic GMTs: file flags at offset 4 use only bits in 0x06000020.
        import importlib.util, glob, os, struct
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))[:8]
        archives += sorted(glob.glob(str(CORPUS_ROOT / 'GTLSteam/GameData/**/*.gtl'), recursive=True))[:4]
        if not archives:
            self.skipTest("no archives")
        checked=0
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt') or len(data) < 24: continue
                if data[8:24] != bytes.fromhex('c8cfd2d8ced8e6c3d6ded8bebba7bf90'): continue
                flags = struct.unpack_from('<I', data, 4)[0]
                self.assertEqual(flags & ~0x06000020, 0)
                checked += 1
        self.assertGreater(checked, 0)

    def test_mesh_table_first_offset_observed(self):
        # Observed in scanned normal-magic GMTs: mesh table first_record is 528 (0x210).
        import importlib.util, glob, os, struct
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))[:8]
        archives += sorted(glob.glob(str(CORPUS_ROOT / 'GTLSteam/GameData/**/*.gtl'), recursive=True))[:4]
        if not archives:
            self.skipTest("no archives")
        checked=0
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt') or len(data) < 0x174: continue
                if data[8:24] != bytes.fromhex('c8cfd2d8ced8e6c3d6ded8bebba7bf90'): continue
                mc, mf = struct.unpack_from('<II', data, 0x16C)
                self.assertEqual(mf, 528)
                self.assertGreater(mc, 0)
                self.assertLessEqual(mf + mc * 108, len(data))
                checked += 1
        self.assertGreater(checked, 0)

    def test_header_name_field_observed(self):
        # Observed: 0x194..0x1D4 contains 64-byte null-terminated ASCII name (often matches basename; not always).
        import importlib.util, glob, os
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))[:8]
        archives += sorted(glob.glob(str(CORPUS_ROOT / 'GTLSteam/GameData/**/*.gtl'), recursive=True))[:4]
        if not archives:
            self.skipTest("no archives")
        checked=0
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt') or len(data) < 0x1D4: continue
                if data[8:24] != bytes.fromhex('c8cfd2d8ced8e6c3d6ded8bebba7bf90'): continue
                raw = data[0x194:0x1D4]
                self.assertEqual(len(raw), 64)
                name_bytes = raw.split(b'\x00', 1)[0]
                self.assertGreater(len(name_bytes), 0)
                name_bytes.decode('ascii')
                checked += 1
        self.assertGreater(checked, 0)

    def test_mas_gmt_magic_observed(self):
        # Observed: 26930/26931 MAS GMTs have normal magic; 1 known exception is DETOMASO_PANTERA_RAINSCREEN.GMT.
        import importlib.util, glob, os
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        normal = bytes.fromhex('c8cfd2d8ced8e6c3d6ded8bebba7bf90')
        bad_magic = bytes.fromhex('ced8e6c3d6ded8bdbba6bf9000000000')
        archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))
        archives += sorted(glob.glob(str(CORPUS_ROOT / 'GTLSteam/GameData/**/*.gtl'), recursive=True))
        if not archives:
            self.skipTest("no archives")
        bad = []
        total = 0
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt') or len(data) < 24: continue
                total += 1
                mg = data[8:24]
                if mg == normal:
                    continue
                bad.append((os.path.basename(arc), name, mg.hex()))
        self.assertGreater(total, 0)
        self.assertEqual(bad, [('DETOMASO_PANTERA_CPIT.gtl', 'DETOMASO_PANTERA_RAINSCREEN.GMT', bad_magic.hex())])

    def test_stage_texture_strings_stage3_only_observed(self):
        # Observed: texture-like strings (.dds/.tga/.bmp) in material stage blocks appear in stage 3 only in scanned samples.
        import importlib.util, glob, os
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))[:6]
        archives += sorted(glob.glob(str(CORPUS_ROOT / 'GTLSteam/GameData/**/*.gtl'), recursive=True))[:3]
        if not archives:
            self.skipTest("no archives")
        checked=0
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt'): continue
                g = gmt_format.parse_gmt(name, data=data)
                for mat in g.materials:
                    for stg in mat.stages:
                        for s in stg.strings:
                            if '.' in s and s.lower().split('.')[-1] in ('dds','tga','bmp'):
                                self.assertEqual(stg.index, 3)
                                checked += 1
        self.assertGreater(checked, 0)

    def test_extra_vertex_u32_observed(self):
        # Observed in 11 meshes (2918 verts): extra 16-byte vertex raw_u32 == [0, 0xFFFFFFFF, 0, 0].
        import importlib.util, glob, os
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        archives = []
        for pat in ['GTR2Steam/GameData/Scripts/*.gtr', 'GTR2Steam/GameData/Teams/**/*.gtr', 'GTR2Steam/GameData/Vehicles/**/*.gtr',
                    'GTLSteam/GameData/Scripts/*.gtl', 'GTLSteam/GameData/Teams/**/*.gtl', 'GTLSteam/GameData/Vehicles/**/*.gtl']:
            archives += sorted(glob.glob(str(CORPUS_ROOT / pat), recursive=True))
        if not archives:
            archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))[:30]
        meshes=verts=0
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt'): continue
                g = gmt_format.parse_gmt(name, data=data)
                for mesh in g.meshes:
                    if not mesh.extra_vertices: continue
                    meshes += 1
                    for v in mesh.extra_vertices:
                        self.assertEqual(v.raw_u32, [0, 0xFFFFFFFF, 0, 0])
                        verts += 1
            if meshes >= 11:
                break
        self.assertGreater(meshes, 0)

    def test_mesh_index_bounds_observed(self):
        # Observed: mesh index values are within vertex_count in scanned samples; index_count not always multiple of 3.
        import importlib.util, glob, os, struct
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))[:6]
        archives += sorted(glob.glob(str(CORPUS_ROOT / 'GTLSteam/GameData/**/*.gtl'), recursive=True))[:3]
        if not archives:
            self.skipTest("no archives")
        checked=mod3=0
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt'): continue
                g = gmt_format.parse_gmt(name, data=data)
                for mesh in g.meshes:
                    r = mesh.record.raw
                    vc,ic = r[3], r[10]
                    idata = mesh.index_data
                    if ic == 0 or len(idata) < 4 + ic*2: continue
                    idx = struct.unpack_from('<'+str(ic)+'H', idata, 4)
                    if vc > 0:
                        self.assertLess(max(idx), vc)
                    if ic % 3 != 0:
                        mod3 += 1
                    checked += 1
        self.assertGreater(checked, 0)

    def test_mesh_record_field_observations(self):
        # Observed in scanned samples: rec[0,9,12-23]==0; rec[24] in {0,0xFFFFFFFF}; material index in bounds.
        # Rare observed rec[24..26] patterns: (0,0xFFFFFFFF,0) and (0xFFFFFFFF,0,1098907648==18.0f).
        import importlib.util, glob, os
        spec = importlib.util.spec_from_file_location('mas', CORPUS_ROOT / 'rfactortools/rfactortools/mas.py')
        mas = importlib.util.module_from_spec(spec); spec.loader.exec_module(mas)
        archives = sorted(glob.glob(str(CORPUS_ROOT / 'GTR2Steam/GameData/**/*.gtr'), recursive=True))[:6]
        archives += sorted(glob.glob(str(CORPUS_ROOT / 'GTLSteam/GameData/**/*.gtl'), recursive=True))[:3]
        if not archives:
            self.skipTest("no archives")
        checked=0
        for arc in archives:
            for name, data in mas.mas_unpack_to_data(arc):
                if not name.lower().endswith('.gmt'): continue
                g = gmt_format.parse_gmt(name, data=data)
                mcount = len(g.materials)
                for mesh in g.meshes:
                    r = mesh.record.raw
                    self.assertEqual(r[0], 0)
                    self.assertEqual(r[9], 0)
                    for i in range(12, 24):
                        self.assertEqual(r[i], 0)
                    self.assertIn(r[24], (0, 0xFFFFFFFF))
                    if mcount:
                        self.assertLess(r[2], mcount)
                    if (r[24], r[25], r[26]) not in ((0xFFFFFFFF, 0, 0), (0, 0xFFFFFFFF, 0), (0xFFFFFFFF, 0, 1098907648)):
                        self.fail(f"unexpected rec[24..26] pattern {r[24],r[25],r[26]} in {name}")
                    checked += 1
        self.assertGreater(checked, 0)


    def test_f0_offset_pair_depends_on_previous_stream3(self):
        """The (1,4) f0 offset pair is ~5x rarer when the previous mesh has stream3."""
        import collections
        import random

        import mas_tool

        archives = list((CORPUS_ROOT / "GTR2Steam/GameData").rglob("*.gtr"))
        if len(archives) < 40:
            self.skipTest("GTR2 corpus not present")
        random.seed(2026)
        random.shuffle(archives)
        counts = {False: collections.Counter(), True: collections.Counter()}
        for archive in archives[:40]:
            try:
                entries = mas_tool.read_archive(str(archive))[1]
            except Exception:
                continue
            for entry in entries:
                try:
                    gmt = gmt_format.parse_gmt(entry.name, data=entry.data or b"")
                except Exception:
                    continue
                for index in range(1, len(gmt.meshes)):
                    marker = gmt_format.mesh_marker(gmt.meshes[index])
                    if not marker:
                        continue
                    vc = gmt.meshes[index - 1].record.vertex_count
                    pair = gmt_format.f0_vertex_offsets(marker, vc)
                    counts[bool(gmt.meshes[index - 1].stream3_data)][pair] += 1
        without = sum(counts[False].values())
        with_s3 = sum(counts[True].values())
        self.assertGreater(without, 1000)
        self.assertGreater(with_s3, 100)
        rate_without = counts[False][(1, 4)] / without
        rate_with = counts[True][(1, 4)] / with_s3
        self.assertGreater(rate_without, 3 * max(rate_with, 0.001))

    def test_f0_both_bytes_track_previous_vertex_count(self):
        """Both meaningful f0 bytes sit 1..4 below the previous mesh's VC."""
        import collections
        import random

        import mas_tool

        archives = list((CORPUS_ROOT / "GTR2Steam/GameData").rglob("*.gtr"))
        if not archives:
            self.skipTest("GTR2 corpus not present")
        random.seed(2026)
        random.shuffle(archives)
        rows = []
        for archive in archives[:40]:
            try:
                entries = mas_tool.read_archive(str(archive))[1]
            except Exception:
                continue
            for entry in entries:
                try:
                    gmt = gmt_format.parse_gmt(entry.name, data=entry.data or b"")
                except Exception:
                    continue
                meshes = gmt.meshes
                for index in range(1, len(meshes)):
                    marker = gmt_format.mesh_marker(meshes[index])
                    if not marker:
                        continue
                    previous_vc = meshes[index - 1].record.vertex_count
                    low, upper = gmt_format.f0_byte_pair(marker)
                    rows.append((low, upper, previous_vc))
        self.assertGreater(len(rows), 1000)
        offsets = [gmt_format.f0_vertex_offsets(
            (u << 16) | low, vc) for low, u, vc in rows]
        rate = sum(1 for a, b in offsets if a in (1, 2, 3, 4)
                   and b in (1, 2, 3, 4)) / len(offsets)
        self.assertGreater(rate, 0.75)
        pairs = collections.Counter(offsets)
        self.assertGreater(pairs[(2, 1)] + pairs[(1, 4)], len(offsets) // 2)

        # Distribution-preserving control: shuffle the two byte columns.
        rng = random.Random(2027)
        lows = [row[0] for row in rows]
        uppers = [row[1] for row in rows]
        rng.shuffle(lows)
        rng.shuffle(uppers)
        control = sum(1 for low, upper, vc in zip(lows, uppers,
                                                  (r[2] for r in rows))
                      if (vc - low) % 256 in (1, 2, 3, 4)
                      and (vc - upper) % 256 in (1, 2, 3, 4)) / len(rows)
        self.assertLess(control, 0.05)


if __name__ == "__main__":
    unittest.main()
