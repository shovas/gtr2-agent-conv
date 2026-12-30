import os
"""Tests for SCN->TRK text conversion and tree-level pipeline."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import text_convert as tc  # noqa: E402
import gtl_to_gtr2 as gt  # noqa: E402

SCN = """CUBEASF

SearchPath=.
SearchPath=JOESVILLE
MASFile=COMMONMAPS.MAS
MASFile=JOESVILLE_SPEEDWAY_MAP.MAS
View=mainview
"""


class TextConvertTest(unittest.TestCase):
    def test_volvo_style_ani_gets_motion_blocks(self):
        if not (CORPUS_ROOT / 'GTR2Steam').is_dir():
            self.skipTest("GTR2Steam corpus not present")
        import gtl_to_gtr2 as gtl
        import os
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "src" / "Chayka"
            src.mkdir(parents=True)
            (src / "Chayka.ani").write_bytes(
                b"Motions=Pos\r\n{\r\n  Pos=(0,0,0)\r\n}\r\n")
            (src / "Chayka.hat").write_bytes(b"source HAT cache")
            out = Path(td) / "out"
            report = tc.convert_tree(src, out)
            self.assertGreaterEqual(report.get("ani_blocks_added", 0), 8)
            self.assertEqual(report.get("hat_skipped"), 1)
            self.assertEqual(list(out.rglob("*.hat")), [])
            self.assertEqual(gtl.validate_ani(
                (out / "Chayka.ani").read_bytes()), [])

    def test_volvo_style_trk_gets_shared_masfiles(self):
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "src" / "Chayka"
            src.mkdir(parents=True)
            (src / "Chayka.trk").write_bytes(
                b"CUBEASF\r\nSearchPath=GAMEDATA\\LOCATIONS\\SHARED\r\n")
            out = Path(td) / "out"
            report = tc.convert_tree(src, out)
            self.assertEqual(report.get("shared_mas_added"), 3)
            text = (out / "Chayka.trk").read_text(encoding="latin-1")
            self.assertIn("MASFile=Misc.gtr", text)

    def test_bmw_style_trk_masfile_extensions(self):
        """BMW M3 .trk MASFile .bmw references become GTR2 .gtr names."""
        trk = ("CUBEASF\r\n"
               "SearchPath=GAMEDATA\\LOCATIONS\\SHARED\r\n"
               "MASFile=teammaps.bmw\r\n"
               "MASFile=Nuerburgring.bmw\r\n")
        out = tc.trk_extensions_to_gtr2(trk)
        self.assertIn("MASFile=teammaps.gtr", out)
        self.assertIn("MASFile=Nuerburgring.gtr", out)
        self.assertNotIn(".bmw", out)
        # convert_trk_bytes then applies the GTR2 teammaps2/Misc conventions.
        data, changes = gt.convert_trk_bytes(out.encode("latin-1"))
        self.assertEqual(changes["teammaps2"], 1)
        self.assertTrue(changes["misc_added"])
        self.assertIn(b"MASFile=teammaps2.gtr", data)
        self.assertIn(b"MASFile=Misc.gtr", data)

    def test_ensure_shared_masfiles_and_session_keys(self):
        trk = "CUBEASF\r\nSearchPath=GAMEDATA\\LOCATIONS\\SHARED\r\n"
        patched, count = tc.ensure_shared_masfiles(trk)
        self.assertEqual(count, 3)
        self.assertIn("MASFile=Misc.gtr", patched)
        self.assertEqual(tc.ensure_shared_masfiles(patched)[1], 0)
        gdb = b"[Features]\r\nPractice1Day=0\r\n"
        template = b"\r\n".join(
            (k + "=7").encode() for k in
            ("practice1day", "practice1start", "practice2day",
             "practice2start", "qualify1day", "qualify1start",
             "qualify2day", "qualify2start", "warmupday", "warmupstart",
             "raceday", "racestart", "racelaps", "racetime",
             "racetimescaled"))
        updated, added = tc.ensure_gtr2_session_keys(gdb, template)
        self.assertEqual(added, 14)
        self.assertIn(b"raceday=7", updated)
        self.assertEqual(tc.ensure_gtr2_session_keys(updated, template)[1], 0)

    def test_remap_gtr2_shader_names(self):
        data = b"xxL0SPECULARMAPT0\x00yy"
        patched = tc.remap_gtr2_shader_names(data)
        self.assertEqual(len(patched), len(data))
        self.assertIn(b"L0SPECULART0\x00", patched)
        self.assertNotIn(b"L0SPECULARMAPT0", patched)
        self.assertEqual(tc.remap_gtr2_shader_names(
            b"L0SPECULART0\x00"), b"L0SPECULART0\x00")
        gtl = b"zzL1DIFFUSET0T1XT2\x00"
        patched_gtl = tc.remap_gtr2_shader_names(gtl)
        self.assertEqual(len(patched_gtl), len(gtl))
        self.assertIn(b"L1DIFFUSET0XT1T2\x00", patched_gtl)

    def test_l0_specular_remap_respects_material_tier_capacity(self):
        import struct
        import gmt_format

        def material(name, t1_count):
            raw = bytearray(0x3CC + t1_count * 172)
            raw[:len(name)] = name.encode('ascii')
            raw[0x98:0x98 + len(b'L0SPECULARMAPT0\0')] = b'L0SPECULARMAPT0\0'
            struct.pack_into('<II', raw, 0x90, 0, t1_count)
            struct.pack_into('<I', raw, 0x3C8, t1_count)
            for i in range(t1_count):
                off = 0x3CC + i * 172
                texture = (b'WIREA.DDS', b'WIREA_S.DDS')[i]
                raw[off:off + len(texture)] = texture
                struct.pack_into('<I', raw, off + 72, 1)
            return raw

        header = bytearray(0x174)
        struct.pack_into('<I', header, 0, len(header))
        header[8:24] = gmt_format.GMT_MAGIC
        struct.pack_into('<II', header, 0x16C, 0, 0x174)
        # A zero-slot safe case precedes a Jacksonville-shaped two-slot case.
        tail = struct.pack('<HHI', 0, 0, 2) + material('SAFE', 0) + material('WIRES', 2)
        original = bytes(header) + tail
        patched = tc.remap_gtr2_shader_names(original)
        self.assertEqual(len(patched), len(original))
        before = gmt_format.parse_gmt('synthetic.gmt', original)
        after = gmt_format.parse_gmt('synthetic.gmt', patched)
        self.assertEqual([m.name for m in after.materials], ['SAFE', 'WIRES'])
        self.assertEqual(before.materials[1].raw, after.materials[1].raw)
        self.assertEqual(after.materials[0].stages[0].name, 'L0SPECULART0')
        self.assertEqual(after.materials[1].stages[0].name, 'L0SPECULARMAPT0')
        self.assertEqual(tc.remap_gtr2_shader_names(patched), patched)

    def test_l0_specular_remap_refuses_ambiguous_gmt_material_table(self):
        import struct
        import gmt_format

        data = bytearray(0x174 + 8 + 0x3CC)
        struct.pack_into('<I', data, 0, 0x174)
        data[8:24] = gmt_format.GMT_MAGIC
        struct.pack_into('<II', data, 0x16C, 0, 0x174)
        struct.pack_into('<HHI', data, 0x174, 0, 0, 1)
        old = b'L0SPECULARMAPT0\0'
        data[0x174 + 8 + 0x98:0x174 + 8 + 0x98 + len(old)] = old
        # A bogus texture count means sequential material boundaries are not proven.
        struct.pack_into('<I', data, 0x174 + 8 + 0x3C8, 129)
        self.assertEqual(tc.remap_gtr2_shader_names(bytes(data)), bytes(data))

    def test_remap_gsc_stage_maps_preserve_slice_counts(self):
        import struct

        import mas_tool

        # Read-only source fixture: converted scratch trees have already had
        # these strings remapped, so scanning one made the test silently
        # vacuous. Bama_SS.mas ships the same old stage-map string with a
        # parseable material table, which is what the slice check needs.
        archive = (CORPUS_ROOT / "RF1Vanilla/GameData/Locations/"
                   "BamaSuperspeedway/Bama_SS.mas")
        if not archive.is_file():
            self.skipTest("rF1 Bama source archive not present")
        _mtype, entries = mas_tool.read_archive(archive)
        checked = 0
        for entry in entries:
            if not entry.name.lower().endswith(".gmt") or not entry.data:
                continue
            old_shader = None
            for candidate, target in ((b"L2CMAPADDT0\x00", b"L2CMAPT0\x00"),
                                      (b"L1T0MULT1LERPT2T3ALPHACUSTOM\x00",
                                       b"L1DIFFUSET0T1XT2T3\x00"),
                                      (b"L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0\x00",
                                       b"L2BUMPCMAPSPECMAPADDALPHAREFLECTT0\x00")):
                if candidate in entry.data:
                    old_shader, new_shader = candidate, target
                    break
            if old_shader is None:
                continue
            import gmt_format
            before = gmt_format.parse_gmt(entry.name, data=entry.data)
            if not before.materials:
                continue
            slices_before = [tuple(struct.unpack_from("<II", m.raw, 144 + 264 * i))
                             for m in before.materials for i in range(3)]
            patched = tc.remap_gtr2_shader_names(entry.data)
            after = gmt_format.parse_gmt(entry.name, data=patched)
            slices_after = [tuple(struct.unpack_from("<II", m.raw, 144 + 264 * i))
                            for m in after.materials for i in range(3)]
            self.assertEqual(slices_before, slices_after)
            self.assertNotIn(old_shader, patched)
            self.assertEqual(len(patched), len(entry.data))
            checked += 1
        self.assertGreater(checked, 0)

    def test_remap_gsc_cubemap_shaders_gated(self):
        import mas_tool

        archive = (Path(os.environ.get("TMPDIR") or "/tmp") /
                   "opencode/gsc_whole/Locations/Brasilia/BrasiliaMesh.gtr")
        if not archive.is_file():
            self.skipTest("converted GameStockCar sample not present (regenerate: rf1_whole_game.py <GameStockCar>/GameData ${TMPDIR:-/tmp}/opencode/gsc_whole)")
        _mtype, entries = mas_tool.read_archive(archive)
        by_name = {entry.name.lower(): entry.data for entry in entries
                   if entry.name.lower().endswith(".gmt")}
        well = by_name.get("ambulance_lod01.gmt")
        malformed = by_name.get("pitstand_amg.gmt")
        if not well or not malformed:
            self.skipTest("sample GMTs not present")
        patched = tc.remap_gsc_cubemap_shaders(well)
        self.assertEqual(len(patched), len(well))
        self.assertIn(b"L2BUMPCMAPSPECMAPADDALPHAREFLECTT0", patched)
        self.assertNotIn(tc._GSC_OLD, patched)
        self.assertEqual(tc.remap_gsc_cubemap_shaders(malformed), malformed)

    def test_scn_to_trk_rules(self):
        out = tc.scn_to_trk(SCN, "JOESVILLE_SPEEDWAY")
        self.assertIn("SearchPath=GameData\\Locations\\Shared", out)
        self.assertIn("SearchPath=GameData\\Locations\\JOESVILLE_SPEEDWAY", out)
        self.assertIn("MASFile=COMMONMAPS.gtr", out)
        self.assertIn("MASFile=JOESVILLE_SPEEDWAY_MAP.gtr", out)
        self.assertNotIn("SearchPath=.", out)

    def test_scn_to_trk_comments_out_includefile(self):
        src = (
            "CUBEASF\r\n"
            "SearchPath=.\r\n"
            "MASFile=IRP.mas\r\n"
            "IncludeFile=GAMEDATA\\TRACKS\\IRP\\RACEDIRECTOR.SCI\r\n"
            "IncludeFile=GAMEDATA\\TRACKS\\PITBOX.SCI\r\n"
        )
        out = tc.scn_to_trk(src, "Kroger_200")
        self.assertIn("//IncludeFile=GAMEDATA\\TRACKS\\IRP\\RACEDIRECTOR.SCI", out)
        self.assertIn("//IncludeFile=GAMEDATA\\TRACKS\\PITBOX.SCI", out)
        self.assertFalse(any(line.lstrip().lower().startswith("includefile=")
                             for line in out.splitlines()))

    def test_gtl_trk_extensions(self):
        src = "MASFile=Anderstorp.gtl\nMASFile=skies_north.gtl\nSearchPath=GameData\\Locations\n"
        out = tc.trk_extensions_to_gtr2(src)
        self.assertIn("MASFile=Anderstorp.gtr", out)
        self.assertIn("MASFile=skies_north.gtr", out)
        self.assertNotIn(".gtl", out)
        self.assertIn("SearchPath=GameData\\Locations", out)

    def test_scn_masfile_unquoted_matches_corpus(self):
        """Converted MASFile lines are bare, as in all 293 GTR2/GTL TRKs."""
        import gtl_to_gtr2 as g2g
        out = tc.scn_to_trk(SCN, "JOESVILLE_SPEEDWAY")
        values = g2g.masfile_values(out.encode("latin-1"))
        self.assertTrue(values)
        self.assertTrue(all(not value.startswith('"') for value in values))
        self.assertTrue(all(value.lower().endswith(".gtr") for value in values))

    def test_crlf_preserved_by_rewrites(self):
        """Rewritten lines keep CRLF endings and inline comments."""
        scn = ("CUBEASF\r\n"
               "SearchPath=.\r\n"
               "MASFile=COMMONMAPS.MAS\r\n")
        out = tc.scn_to_trk(scn, "JOESVILLE")
        self.assertEqual(out.count("\n"), 5)
        self.assertEqual(out.count("\r\n"), 5)
        self.assertEqual(out.count("\n") - out.count("\r\n"), 0)
        trk = ("  MASFile=Anderstorp.gtl // track map\r\n"
               "SearchPath=GameData\\Locations\r\n")
        out = tc.trk_extensions_to_gtr2(trk)
        self.assertIn("MASFile=Anderstorp.gtr // track map\r\n", out)
        self.assertEqual(out.count("\n") - out.count("\r\n"), 0)

    def test_gtl_trk_corpus_keeps_crlf(self):
        """All GTL TRK rewrites preserve uniform CRLF endings."""
        if not (CORPUS_ROOT / 'GTLSteam').is_dir():
            self.skipTest("GTLSteam corpus not present")
        checked = 0
        for path in (CORPUS_ROOT / "GTLSteam").rglob("*"):
            if path.suffix.lower() != ".trk":
                continue
            with path.open(encoding="latin-1", newline="") as handle:
                source = handle.read()
            output = tc.trk_extensions_to_gtr2(source)
            self.assertEqual(output.count("\n"), output.count("\r\n"), path)
            checked += 1
        self.assertGreaterEqual(checked, 20)

    def test_tree_check_on_real_corpus(self):
        src = CORPUS_ROOT / "RF1Vanilla/GameData/Locations/Joesville"
        if not src.is_dir():
            self.skipTest("RF1Vanilla sample track not present")
        report = tc.convert_tree(src, Path(os.environ.get("TMPDIR") or "/tmp")/"unused", check=True)
        self.assertGreater(report["archives"], 0)
        self.assertGreater(report["scn"], 0)
        self.assertGreater(report["copy"], 0)


    def test_tree_conversion_trk_conventions(self):
        """An end-to-end converted tree has corpus-conforming TRK references."""
        import tempfile
        import gtl_to_gtr2 as g2g
        source = CORPUS_ROOT / "RF1Vanilla/GameData/Locations/Joesville"
        if not source.is_dir():
            self.skipTest("RF1Vanilla sample track not present")
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "tree"
            tc.convert_tree(source, target)
            tracks = list(target.rglob("*.trk"))
            self.assertTrue(tracks)
            for path in tracks:
                data = path.read_bytes()
                self.assertEqual(data.count(b"\n"), data.count(b"\r\n"), path)
                values = g2g.masfile_values(data)
                self.assertTrue(values)
                self.assertTrue(all(v.lower().endswith(".gtr") for v in values), path)
                self.assertTrue(any(v.lower() == "misc.gtr" for v in values), path)
            problems = g2g.validate_gtr2_tree(target)
            self.assertFalse([p for p in problems if "non-.gtr MASFile" in p])
            self.assertFalse([p for p in problems if "missing Misc.gtr" in p])

    def test_hdv_to_hdc_transfers_shared_keys(self):
        """rF1 physics values transfer into a GTR2 HDC template."""
        src = b"[GENERAL]\r\nMass=600.0 // car mass\r\nCgHeight=0.17\r\n"
        tpl = (b"[GENERAL]\r\nMass=1000.0 // template mass\r\n"
               b"CgHeight=0.30\r\nGtr2Only=1\r\n")
        out = tc.convert_hdv_to_hdc(src, tpl)
        self.assertIsNotNone(out)
        self.assertIn(b"Mass=600.0 // template mass\r\n", out)
        self.assertIn(b"CgHeight=0.17\r\n", out)
        self.assertIn(b"Gtr2Only=1\r\n", out)
        self.assertIsNone(tc.convert_hdv_to_hdc(b"garbage", tpl))

    def test_hdv_to_hdc_keeps_duplicate_corner_sections(self):
        src = (b"[FRONTLEFT]\r\nSpinInertia=1.1\r\n"
               b"PushrodBody=(0.0,0.3,0.0)\r\n\r\n"
               b"[REARLEFT]\r\nSpinInertia=9.9\r\n"
               b"PushrodBody=(-0.4,2.0,0.0)\r\n")
        tpl = (b"[FRONTLEFT]\r\nSpinInertia=0\r\n"
               b"PushrodBody=(0,0,0)\r\n\r\n"
               b"[REARLEFT]\r\nSpinInertia=0\r\n"
               b"PushrodBody=(0,0,0)\r\n")
        import simbin_text_tool as stt
        out = tc.convert_hdv_to_hdc(src, tpl)
        self.assertIsNotNone(out)
        info = stt.parse_hdv(out)
        self.assertEqual(info.section_values[("frontleft", "spininertia")], "1.1")
        self.assertEqual(info.section_values[("rearleft", "spininertia")], "9.9")
        self.assertEqual(
            info.section_values[("frontleft", "pushrodbody")], "(0.0,0.3,0.0)")
        self.assertEqual(
            info.section_values[("rearleft", "pushrodbody")], "(-0.4,2.0,0.0)")

    def test_hdv_to_hdc_cli(self):
        """The CLI exposes vehicle physics transfer."""
        import contextlib
        import io
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "source.hdv"
            tpl = Path(td) / "template.hdc"
            out = Path(td) / "out.hdc"
            src.write_bytes(b"[GENERAL]\r\nMass=600.0\r\n")
            tpl.write_bytes(b"[GENERAL]\r\nMass=1000.0 // keep\r\n")
            stream = io.StringIO()
            with contextlib.redirect_stdout(stream):
                rc = tc.main([str(src), str(out), "--hdv-to-hdc", str(tpl)])
            self.assertEqual(rc, 0)
            self.assertIn(b"Mass=600.0 // keep", out.read_bytes())

    def test_tdf_track_vars_transfer_to_gdb(self):
        """rF1 per-track .tdf surface variables move into the GTR2 GDB."""
        tdf = (CORPUS_ROOT / "RF1Vanilla/GameData/Locations/Joesville"
               / "Joesville_Speedway.tdf")
        if not tdf.is_file():
            self.skipTest("rF1 Joesville TDF not present")
        variables = tc.tdf_track_vars(tdf.read_bytes())
        self.assertEqual(len(variables), 12)
        self.assertEqual(variables["roaddrygrip"], "1.00")
        gdb = b"[GENERAL]\r\nSomeKey=1\r\n"
        updated, added = tc.add_tdf_vars_to_gdb(gdb, variables)
        self.assertEqual(added, 10)  # two rF1-only grip keys skipped
        self.assertIn(b"RoadWetGrip=0.80\r\n", updated)
        self.assertNotIn(b"RoadMetalGrip", updated)
        self.assertIn(b"SomeKey=1\r\n", updated)

    def test_unified_rf1_tree_converts_and_validates(self):
        """A whole rF1 track converts to a GTR2-valid tree with templates."""
        import tempfile
        import gtl_to_gtr2 as gtl

        src = CORPUS_ROOT / "RF1Vanilla/GameData/Locations/Joesville"
        template_dir = CORPUS_ROOT / "GTR2Steam/GameData/Locations/Anderstorp"
        shared = (CORPUS_ROOT / "RF1Vanilla/GameData/Locations/commonmaps.mas",)
        if not src.is_dir() or not template_dir.is_dir() or not shared[0].is_file():
            self.skipTest("rF1/GTR2 Anderstorp corpora not present")
        templates = {p.name.lower(): p for p in template_dir.iterdir()
                     if p.is_file() and p.suffix.lower() in (".gdb", ".aiw")}
        self.assertTrue(templates)
        gtr_shared = {p.name.lower() for p in (CORPUS_ROOT / "GTR2Steam/GameData").rglob("*")
                      if p.is_file() and p.suffix.lower() == ".gtr"}
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            out = Path(td) / "converted"
            report = tc.convert_tree(src, out, templates=templates,
                                     shared_archives=shared)
            self.assertEqual(report["archives"], 3)
            self.assertEqual(report["adapted"], 2)
            self.assertTrue((out / "commonmaps.gtr").is_file())
            local = {p.name.lower() for p in out.rglob("*")
                     if p.is_file() and p.suffix.lower() == ".gtr"}
            self.assertEqual(gtl.validate_gtr2_tree(out, gtr_shared | local), [])

    def test_jca_encrypted_scn_decryption(self):
        """Race07/Volvo .scn files are JCA-wrapped; tree conversion must decrypt."""
        import glob
        import media_tool
        samples = [p for p in glob.glob(
            str(CORPUS_ROOT / "Race07Complete" / "**" / "*.scn"), recursive=True)
            if open(p, "rb").read(4) == b"\x0f\xb1\xff\xff"]
        if not samples:
            self.skipTest("encrypted SCN corpus not present")
        checked = 0
        for path in samples:
            data = Path(path).read_bytes()
            plain = media_tool.decrypt_jca_text(data)
            self.assertNotEqual(plain[:4], b"\x0f\xb1\xff\xff", path)
            text = tc.decode_config_bytes(data)
            self.assertIn("=", text, path)
            converted = tc.scn_to_trk(text, Path(path).name)
            self.assertTrue(converted, path)
            checked += 1
        self.assertGreaterEqual(checked, 5)

    def test_sfx_to_aud_maps_shared_keys_and_fills_template(self):
        sfx = (b"VS_INSIDE_COAST_ENGINE_1=default\\idle.wav\n"
               b"EngRPMCoastInside=(1000, 2000)\n"
               b"SOME_RF1_ONLY_KEY=1\n")
        aud = (b"VS_INSIDE_COAST_ENGINE_1=GTR\\idle.wav\n"
               b"VS_INSIDE_ENGINE_STARTER=GTR\\start.wav\n")
        out, report = tc.convert_sfx_to_aud(sfx, aud)
        text = out.decode("latin-1")
        self.assertIn("VS_INSIDE_COAST_ENGINE_1=default\\idle.wav", text)
        self.assertNotIn("EngRPMCoastInside", text)
        self.assertNotIn("SOME_RF1_ONLY_KEY", text)
        self.assertIn("VS_INSIDE_ENGINE_STARTER=GTR\\start.wav", text)
        self.assertEqual(report["dropped"], 2)
        self.assertEqual(report["filled_from_template"], 1)
        self.assertEqual(report["missing_template_keys"], [])

    def test_sfx_to_aud_without_template_keeps_vs_keys(self):
        sfx = b"VS_OUTSIDE_SKID_DRY=default\\skid.wav\nBrakePressure=(1, 2)\n"
        out, report = tc.convert_sfx_to_aud(sfx)
        self.assertIn(b"VS_OUTSIDE_SKID_DRY", out)
        self.assertNotIn(b"BrakePressure", out)
        self.assertEqual(report["dropped"], 1)
        self.assertEqual(report["filled_from_template"], 0)

    def test_cli_unwritable_target_returns_clear_error(self):
        import subprocess, tempfile
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "src"
            src.mkdir()
            (src / "test.aiw").write_text("[Waypoint]\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "text_convert.py"),
                 str(src), "/no/such/out"],
                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("text_convert:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_hdv_to_hdc_unwritable_target_returns_clear_error(self):
        import subprocess, tempfile
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "s.hdv"
            tmpl = Path(td) / "t.hdc"
            src.write_text("[GENERAL]\nRules=1\n", encoding="latin-1")
            tmpl.write_text("[GENERAL]\nRules=0\n", encoding="latin-1")
            result = subprocess.run(
                [sys.executable, str(ROOT / "text_convert.py"),
                 str(src), "/no/such/out.hdc", "--hdv-to-hdc", str(tmpl)],
                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("text_convert:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_phys_to_template_unwritable_target_returns_clear_error(self):
        import subprocess, tempfile
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "s.eng"
            tmpl = Path(td) / "t.eng"
            src.write_text("[GENERAL]\nRules=1\n", encoding="latin-1")
            tmpl.write_text("[GENERAL]\nRules=0\n", encoding="latin-1")
            result = subprocess.run(
                [sys.executable, str(ROOT / "text_convert.py"),
                 str(src), "/no/such/out.eng", "--phys-to-template", str(tmpl)],
                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("text_convert:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
