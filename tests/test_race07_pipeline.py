"""Fast synthetic tests for the Race07 -> GTR2 track-tree pipeline."""
import sys
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import jca_crypt  # noqa: E402
import mas_tool  # noqa: E402
import race07_to_gtr2 as pipeline  # noqa: E402


def _dds_header() -> bytes:
    """Minimal 128-byte DDS header (enough for media detection)."""
    return b"DDS " + (124 - 4).to_bytes(4, "little") + b"\0" * 116


class Race07PipelineTest(unittest.TestCase):
    def test_synthetic_tree_conversion(self):
        template = pipeline._find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "source" / "TinyTrack"
            (src / "Models").mkdir(parents=True)
            (src / "Textures").mkdir()
            (src / "Models" / "mesh.gmt").write_bytes(template)
            (src / "Textures" / "surface.dds").write_bytes(_dds_header())

            trk = b"CUBEASF\r\n\r\nSearchPath=GAMEDATA\\LOCATIONS\\TinyTrack\\\r\n\r\nTrackName=Tiny\r\n"
            (src / "TinyTrack.trk").write_bytes(jca_crypt.encrypt_bytes(trk))
            (src / "TinyTrack.gdb").write_bytes(b"TinyTrack\r\n{\r\n  TrackName=Tiny\r\n}\r\n")

            dst = Path(td) / "converted"
            report = pipeline.convert_track(src, dst, template=template,
                                            target_index=False)
            self.assertEqual(report["meshes"], 1)
            self.assertEqual(report["failed_meshes"], [])
            self.assertEqual(report["archive_members"], 2)

            result = pipeline.validate_output(dst)
            self.assertTrue(result["ok"], result["errors"])
            self.assertEqual(result["gmt_count"], 1)

            # Encrypted config was decrypted and the archive reference inserted.
            out_trk = (dst / "TinyTrack.trk").read_bytes()
            self.assertNotEqual(out_trk[:4], b"\x0f\xb1\xff\xff")
            self.assertIn(b"CUBEASF", out_trk[:16])
            self.assertIn(b"MASFile=TinyTrack.gtr", out_trk)

            names = {e.name for e in mas_tool.read_archive(dst / "TinyTrack.gtr")[1]}
            self.assertEqual(names, {"mesh.gmt", "surface.dds"})

    def test_texture_not_skipped_for_same_stem_gmt(self):
        """A GMT sharing the texture's stem (BLACKWHITE.gmt vs
        BLACKWHITE.TGA) must not satisfy the texture ref."""
        template = pipeline._find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            src = root / "source" / "TinyTrack"
            (src / "Models").mkdir(parents=True)
            (src / "Models" / "BLACKWHITE.gmt").write_bytes(template)
            shared = root / "LOCATIONS" / "Shared"
            shared.mkdir(parents=True)
            (shared / "BLACKWHITE.TGA").write_bytes(_dds_header())
            trk = (b"CUBEASF\r\n\r\nSearchPath=GAMEDATA\\LOCATIONS\\Shared\\\r\n"
                   b"\r\nTrackName=Tiny\r\n")
            (src / "TinyTrack.trk").write_bytes(jca_crypt.encrypt_bytes(trk))
            (src / "TinyTrack.gdb").write_bytes(b"TinyTrack\r\n{\r\n  TrackName=Tiny\r\n}\r\n")
            dst = root / "converted"
            report = pipeline.convert_track(src, dst, template=template,
                                            target_index=False)
            names = {e.name.lower() for e in mas_tool.read_archive(dst / "TinyTrack.gtr")[1]}
            self.assertIn("blackwhite.tga", names)
            self.assertEqual(report["unresolved_refs"], [])

    def test_shared_mesh_ref_resolved_from_searchpath(self):
        """A .scn MeshFile living in a SearchPath variant dir is packed
        (Brno/2007_3DPEOPLE_01.gmt class: missing mesh aborts load)."""
        template = pipeline._find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            src = root / "source" / "TinyTrack"
            (src / "Models").mkdir(parents=True)
            (src / "Models" / "mesh.gmt").write_bytes(template)
            shared = root / "LOCATIONS" / "Shared"
            shared.mkdir(parents=True)
            (shared / "mesh2.gmt").write_bytes(template)
            (shared / "mesh3.gmt").write_bytes(template)
            (shared / "BLACKWHITE.TGA").write_bytes(_dds_header())
            (src / "scene.scn").write_bytes(
                b"Instance=X\r\n{\r\n  MeshFile=mesh.gmt\r\n"
                b"  MeshFile=mesh2.gmt\r\n}\r\n")
            trk = (b"CUBEASF\r\n\r\nSearchPath=GAMEDATA\\LOCATIONS\\Shared\\\r\n"
                   b"\r\nTrackName=Tiny\r\nInstance=Y\r\n{\r\n"
                   b"  MeshFile=mesh3.gmt\r\n}\r\n")
            (src / "TinyTrack.trk").write_bytes(jca_crypt.encrypt_bytes(trk))
            (src / "TinyTrack.gdb").write_bytes(b"TinyTrack\r\n{\r\n  TrackName=Tiny\r\n}\r\n")
            dst = root / "converted"
            report = pipeline.convert_track(src, dst, template=template,
                                            target_index=False)
            names = {e.name.lower() for e in mas_tool.read_archive(dst / "TinyTrack.gtr")[1]}
            self.assertIn("mesh2.gmt", names)
            self.assertIn("mesh3.gmt", names)
            self.assertIn("blackwhite.tga", names)
            self.assertEqual(report["unresolved_mesh_refs"], [])
            self.assertEqual(report["unresolved_refs"], [])

    def test_sibling_texture_beside_shared_gmt(self):
        """Textures beside a shared GMT win over ambiguous global stem
        copies (sky GMTs ship textures in their own folder)."""
        template = pipeline._find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            src = root / "source" / "TinyTrack"
            (src / "Models").mkdir(parents=True)
            (src / "Models" / "mesh.gmt").write_bytes(template)
            sky = root / "LOCATIONS" / "Shared" / "Sky"
            sky.mkdir(parents=True)
            (sky / "day.gmt").write_bytes(template)
            (sky / "BLACKWHITE.DDS").write_bytes(b"sky-a")
            other = root / "LOCATIONS" / "Shared" / "Other"
            other.mkdir(parents=True)
            (other / "BLACKWHITE.DDS").write_bytes(b"other-b")
            (src / "scene.scn").write_bytes(
                b"Instance=X\r\n{\r\n  MeshFile=day.gmt\r\n}\r\n")
            trk = (b"CUBEASF\r\n\r\nSearchPath=GAMEDATA\\LOCATIONS\\Shared\\\r\n"
                   b"\r\nTrackName=Tiny\r\n")
            (src / "TinyTrack.trk").write_bytes(jca_crypt.encrypt_bytes(trk))
            (src / "TinyTrack.gdb").write_bytes(b"TinyTrack\r\n{\r\n  TrackName=Tiny\r\n}\r\n")
            dst = root / "converted"
            report = pipeline.convert_track(src, dst, template=template,
                                            target_index=False)
            entries = {e.name.lower(): e.data
                       for e in mas_tool.read_archive(dst / "TinyTrack.gtr")[1]}
            self.assertEqual(entries.get("blackwhite.dds"), b"sky-a")
            self.assertEqual(report["unresolved_refs"], [])

    def test_counter_suffixed_texture_resolved(self):
        """FLAG_TOT.DDS-style refs ship as <stem>00.<ext> in SearchPath
        folders; pack the counter file under the requested name."""
        template = pipeline._find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            src = root / "source" / "TinyTrack"
            (src / "Models").mkdir(parents=True)
            (src / "Models" / "mesh.gmt").write_bytes(template)
            shared = root / "LOCATIONS" / "Shared"
            shared.mkdir(parents=True)
            (shared / "BLACKWHITE00.TGA").write_bytes(b"counter00")
            trk = (b"CUBEASF\r\n\r\nSearchPath=GAMEDATA\\LOCATIONS\\Shared\\\r\n"
                   b"\r\nTrackName=Tiny\r\n")
            (src / "TinyTrack.trk").write_bytes(jca_crypt.encrypt_bytes(trk))
            (src / "TinyTrack.gdb").write_bytes(b"TinyTrack\r\n{\r\n  TrackName=Tiny\r\n}\r\n")
            dst = root / "converted"
            report = pipeline.convert_track(src, dst, template=template,
                                            target_index=False)
            entries = {e.name.lower(): e.data
                       for e in mas_tool.read_archive(dst / "TinyTrack.gtr")[1]}
            # Packed under the loader-constructed uppercase name.
            self.assertEqual(entries.get("blackwhite00.tga"), b"counter00")
            self.assertEqual(report["unresolved_refs"], [])

    def test_rewrite_trk_declares_stock_sibling_masfiles(self):
        siblings = pipeline._stock_sibling_masfiles("Brno")
        shared = {s.lower() for s in siblings}
        if "skies_central.gtr" not in shared:
            self.skipTest("GTR2 corpus not present")
        out = pipeline._rewrite_trk(b"CUBEASF\r\nMASFile=Old.gtr\r\n", "Brno")
        self.assertIn("MASFile=Brno.gtr", out)
        for mas in siblings:
            self.assertIn(f"MASFile={mas}", out)

    def test_sky_placeholder_skipped_when_stock_larger(self):
        """Tiny sky-class textures are skipped when a stock sibling
        archive ships a larger same-named member."""
        template = pipeline._find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        if not (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations" / "Brno").is_dir():
            self.skipTest("GTR2 corpus not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            src = root / "source" / "Brno"
            (src / "Models").mkdir(parents=True)
            (src / "Models" / "mesh.gmt").write_bytes(template)
            (src / "Textures").mkdir()
            (src / "Textures" / "skyboxi.dds").write_bytes(b"X" * 100)
            trk = (b"CUBEASF\r\n\r\nSearchPath=GAMEDATA\\LOCATIONS\\Brno\\\r\n"
                   b"\r\nTrackName=Brno\r\n")
            (src / "Brno.trk").write_bytes(jca_crypt.encrypt_bytes(trk))
            (src / "Brno.gdb").write_bytes(b"Brno\r\n{\r\n  TrackName=Brno\r\n}\r\n")
            dst = root / "converted"
            report = pipeline.convert_track(src, dst, template=template,
                                            target_index=False)
            entries = {e.name.lower(): e.data
                       for e in mas_tool.read_archive(dst / "Brno.gtr")[1]}
            self.assertNotIn("skyboxi.dds", entries)
            self.assertEqual(report["placeholder_skipped"], 1)

    def test_sky_placeholder_kept_when_no_stock_larger(self):
        """Tiny sky-class textures are kept when no stock sibling
        archive carries a same-named member larger than the placeholder.

        This is the complement to test_sky_placeholder_skipped_when_stock_larger:
        when there is no larger stock member, the placeholder survives the
        converter and appears in the converted .gtr.
        
        Uses "TinyTrack" as the track name, which has no stock sibling
        in the corpus, so the placeholder is always kept.
        """
        template = pipeline._find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        if not (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations" / "Brno").is_dir():
            self.skipTest("GTR2 corpus not present")
        _dds = b"DDS " + (124 - 4).to_bytes(4, "little") + b"\0" * 116
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            src = root / "source" / "TinyTrack"
            (src / "Models").mkdir(parents=True)
            (src / "Models" / "mesh.gmt").write_bytes(template)
            (src / "Textures").mkdir()
            (src / "Textures" / "skyboxi.dds").write_bytes(_dds)
            trk = (b"CUBEASF\r\n\r\nSearchPath=GAMEDATA\\LOCATIONS\\TinyTrack\r\n")
            (src / "TinyTrack.trk").write_bytes(jca_crypt.encrypt_bytes(trk))
            (src / "TinyTrack.gdb").write_bytes(b"TinyTrack\r\n{\r\n  TrackName=TinyTrack\r\n}\r\n")
            dst = root / "converted"
            report = pipeline.convert_track(src, dst, template=template,
                                            target_index=False)
            entries = {e.name.lower(): e.data
                       for e in mas_tool.read_archive(dst / "TinyTrack.gtr")[1]}
            # When no stock sibling has a larger member, the placeholder IS kept.
            self.assertIn("skyboxi.dds", entries)
            self.assertEqual(report["placeholder_skipped"], 0)

    def test_image_ref_allows_spaces_in_filename(self):
        # Track textures may contain spaces ("RACE_GAME BANNER.DDS");
        # truncating at the space loses the ref (Brno SDFSDF material).
        self.assertEqual(pipeline._IMAGE_RE.findall("RACE_GAME BANNER.DDS"),
                         ["RACE_GAME BANNER.DDS"])
        self.assertEqual(pipeline._IMAGE_RE.findall("BLACKWHITE.TGA"),
                         ["BLACKWHITE.TGA"])

    def test_aiw_garagespots_clamped_to_gtr2_slots(self):
        text = ("[Features]\ngaragespots=30\n\n[PITS]\n"
                "TeamIndex=0\nGarPos=(0,0,0)\nTeamIndex=1\nGarPos=(1,0,0)\n"
                "TeamIndex=2\nGarPos=(2,0,0)\n")
        data, declared = pipeline._clamp_aiw_garagespots(text.encode())
        self.assertEqual(declared, 30)
        self.assertIn(b"garagespots=3\n", data)
        plain = b"[Features]\ngaragespots=3\n"
        self.assertEqual(pipeline._clamp_aiw_garagespots(plain), (plain, None))

    def test_trk_instance_names_shortened_deterministically(self):
        import re

        long_a = "A" * 48
        long_b = "A" * 47 + "B"
        text = f"Instance={long_a}\n{{\n  MeshFile=a.gmt\n}}\nInstance={long_b}\n"
        fixed, count = pipeline._shorten_trk_instances(text)
        self.assertEqual(count, 2)
        names = [m.group(1) for m in
                 re.finditer(r"(?m)^Instance=(\S+)", fixed)]
        self.assertEqual(len(set(names)), 2)
        self.assertTrue(all(len(name) <= 31 for name in names))
        self.assertEqual(fixed, pipeline._shorten_trk_instances(fixed)[0])

    def test_encrypted_gmt_texture_refs_are_collected(self):
        """JCA-wrapped GMTs must be decrypted before material-ref collection."""
        import gmt_format
        import jca_crypt
        template = pipeline._find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        refs = [s for m in gmt_format.parse_gmt('x.gmt', data=template).materials
                for s in m.strings
                if s.upper().endswith(('.DDS', '.TGA'))]
        if not refs:
            self.skipTest("no image material reference in template")
        ref = refs[0]
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "source" / "TinyEncrypted"
            (src / "Models").mkdir(parents=True)
            (src / "Models" / "mesh.gmt").write_bytes(
                jca_crypt.encrypt_bytes(template))
            shared = Path(td) / "Shared"
            shared.mkdir()
            (shared / (ref[:-4] + '.dds')).write_bytes(_dds_header())
            (src / "TinyEncrypted.trk").write_bytes(
                b"CUBEASF\r\n\r\nSearchPath=GAMEDATA\\Shared\r\n")
            dst = Path(td) / "converted"
            report = pipeline.convert_track(src, dst, template=template,
                                            target_index=False)
            self.assertEqual(report["unresolved_refs"], [], report)
            names = {e.name.lower() for e in
                     mas_tool.read_archive(dst / "TinyEncrypted.gtr")[1]}
            self.assertIn((ref[:-4] + '.dds').lower(), names)
            self.assertTrue(pipeline.validate_output(dst)["ok"])

    def test_collect_texture_refs_ignores_split_boundary_artifacts(self):
        """A texture name split across a binary field must not emit a suffix ref."""
        from types import SimpleNamespace

        # Simulate GENERAL_S.DDS split as "...GENERAL" | "_S.DDS..." in raw bytes.
        raw = b"\x00\x00GENERAL_S.DDS\x00\x00"
        mat = SimpleNamespace(name="M", strings=["_S.DDS", "GENERAL_S.DDS"],
                              stages=[SimpleNamespace(strings=[])])
        fake_gmt = SimpleNamespace(materials=[mat])
        orig = pipeline.parse_gmt
        pipeline.parse_gmt = lambda name, data=None: fake_gmt
        try:
            out = set()
            pipeline._collect_texture_refs(raw, "X.GMT", out)
        finally:
            pipeline.parse_gmt = orig
        self.assertIn("general_s.dds", out)
        self.assertNotIn("_s.dds", out)

    def test_extension_insensitive_texture_reference(self):
        """A `.tga` material ref ships and resolves as a same-stem `.dds`."""
        import gmt_format
        template = pipeline._find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 GMT template corpus not present")
        refs = [s for m in gmt_format.parse_gmt('x.gmt', data=template).materials
                for s in m.strings
                if s.upper().endswith(('.DDS', '.TGA'))]
        if not refs:
            self.skipTest("no image material reference in template")
        original = refs[0]
        ref = original[:-4] + '.TGA'
        changed = template
        if original.upper() != ref.upper():
            changed = template.replace(original.encode('latin-1'),
                                       ref.encode('latin-1'))
            self.assertNotEqual(changed, template)
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "source" / "TinyStem"
            (src / "Models").mkdir(parents=True)
            (src / "Textures").mkdir()
            (src / "Models" / "mesh.gmt").write_bytes(changed)
            texture_name = ref[:-4] + '.dds'
            shared = Path(td) / "Shared"
            shared.mkdir()
            (shared / texture_name).write_bytes(_dds_header())
            (src / "TinyStem.trk").write_bytes(
                b"CUBEASF\r\n\r\nSearchPath=GAMEDATA\\Shared\r\n")

            dst = Path(td) / "converted"
            report = pipeline.convert_track(src, dst, template=changed,
                                            target_index=False)
            self.assertTrue(any(item['ref'].lower() == ref[:-4].lower() + '.tga'
                                for item in report['resolved_stem']),
                            report['resolved_stem'])
            self.assertEqual(report['unresolved_refs'], [])
            names = {e.name.lower() for e in
                     mas_tool.read_archive(dst / "TinyStem.gtr")[1]}
            self.assertIn(texture_name.lower(), names)
            self.assertTrue(pipeline.validate_output(dst)['ok'])

    def test_template_discovery(self):
        template = pipeline._find_gtr2_gmt_template()
        if template is None:
            self.skipTest("GTR2 corpus not present")
        self.assertGreater(len(template), 0x174)
        self.assertEqual(template[8:24].hex(),
                         "c8cfd2d8ced8e6c3d6ded8bebba7bf90")

    def test_generate_hat_is_opt_in_and_validates(self):
        """``generate_hat`` writes a gzip HAT next to a converted AIW."""
        import gzip
        import math
        import media_tool as mt

        template = pipeline._find_gtr2_gmt_template()
        corpus = pipeline._gtr2_hat_corpus()
        if template is None or corpus is None:
            self.skipTest("GTR2 GMT/HAT corpus not present")
        stock = corpus / "3Brno.hat"
        if not stock.is_file():
            self.skipTest("GTR2 3Brno HAT not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "source" / "TinyTrack"
            (src / "Models").mkdir(parents=True)
            (src / "Textures").mkdir()
            (src / "Models" / "mesh.gmt").write_bytes(template)
            (src / "Textures" / "surface.dds").write_bytes(_dds_header())
            (src / "TinyTrack.trk").write_bytes(jca_crypt.encrypt_bytes(
                b"CUBEASF\r\n\r\nTrackName=Tiny\r\n"))
            (src / "TinyTrack.gdb").write_bytes(
                b"TinyTrack\r\n{\r\n  TrackName=Tiny\r\n}\r\n")
            waypoint_text = "".join(
                f"[waypoint]\nwp_pos = ("
                f"{300 * math.cos(2 * math.pi * i / 40):.3f}, "
                f"{math.sin(i * 0.2):.3f}, "
                f"{300 * math.sin(2 * math.pi * i / 40):.3f})\n"
                for i in range(40))
            (src / "TinyTrack.AIW").write_bytes(
                ("[features]\n" + waypoint_text).encode())
            # A same-stem source HAT supplies the layout signature; the stock
            # GTR2 file itself is found through identify_hat_layout(). Uppercase
            # stem mirrors Anderstorp_2007's 2007_ANDERSTORP.hat vs
            # 2007_Anderstorp.AIW and guards case-insensitive stem matching.
            (src / "TINYTRACK.hat").write_bytes(stock.read_bytes())

            dst = Path(td) / "Locations" / "TinyTrack"
            report = pipeline.convert_track(src, dst, template=template,
                                            target_index=False)
            self.assertNotIn("hat_generated", report)
            self.assertFalse((dst.parent / "HAT_Dedicated").exists())

            report = pipeline.convert_track(src, dst, template=template,
                                            target_index=False,
                                            generate_hat=True)
            entries = report["hat_generated"]
            self.assertEqual(len(entries), 1)
            entry = entries[0]
            self.assertEqual(entry["hat"], "TinyTrack.hat")
            self.assertEqual(entry["validation"], [])
            self.assertNotIn("skipped", entry)
            self.assertNotIn("error", entry)
            out = dst.parent / "HAT_Dedicated" / "TinyTrack.hat"
            self.assertTrue(out.is_file())
            payload = gzip.decompress(out.read_bytes())
            self.assertEqual(mt.validate_hat(payload), [])
            self.assertGreater(entry["records"], 0)
            self.assertEqual(mt.hat_declared_counts(payload)[2],
                             entry["records"])

    def test_generate_hat_rejects_mismatched_explicit_template(self):
        """An explicit template with another layout is skipped, not written."""
        corpus = pipeline._gtr2_hat_corpus()
        if corpus is None:
            self.skipTest("GTR2 HAT corpus not present")
        source = CORPUS_ROOT / "Race07Complete/GameData/Locations/Brno_2007"
        if not source.is_dir():
            self.skipTest("Race07 Brno_2007 not present")
        other = corpus / "3Monza.hat"
        if not other.is_file():
            self.skipTest("GTR2 Monza HAT not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            dst = Path(td) / "Locations" / "Brno_2007"
            dst.mkdir(parents=True)
            for aiw in source.glob("*.AIW"):
                (dst / aiw.name).write_bytes(aiw.read_bytes())
            entries = pipeline._generate_hats(source, dst,
                                              template_path=other)
            self.assertTrue(entries)
            for entry in entries:
                self.assertIn("skipped", entry)
                self.assertNotIn("path", entry)
            self.assertFalse((dst.parent / "HAT_Dedicated").exists())

    def test_generate_hat_dry_run_reports_without_writing(self):
        corpus = pipeline._gtr2_hat_corpus()
        if corpus is None:
            self.skipTest("GTR2 HAT corpus not present")
        source = CORPUS_ROOT / "Race07Complete/GameData/Locations/Brno_2007"
        if not source.is_dir():
            self.skipTest("Race07 Brno_2007 not present")
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            dst = Path(td) / "Locations" / "Brno_2007"
            dst.mkdir(parents=True)
            for aiw in source.glob("*.AIW"):
                (dst / aiw.name).write_bytes(aiw.read_bytes())
            entries = pipeline._generate_hats(source, dst, dry_run=True)
            self.assertTrue(entries)
            generated = [e for e in entries if "path" in e and "skipped" not in e]
            self.assertTrue(generated)
            for e in generated:
                self.assertTrue(e.get("dry_run"))
                self.assertEqual(e.get("validation"), [])
                self.assertFalse(Path(e["path"]).exists())
            self.assertFalse((dst.parent / "HAT_Dedicated").exists())

    def test_convert_track_hat_dry_run_plans_without_writing(self):
        seen = {}

        def fake_generate(src, dst, template_path=None, dry_run=False):
            seen["src"] = str(src)
            seen["dry_run"] = dry_run
            return [{"aiw": "X.AIW", "hat": "X.hat", "dry_run": dry_run,
                     "path": str(Path(dst).parent / "HAT_Dedicated" / "X.hat")}]

        orig = pipeline._generate_hats
        pipeline._generate_hats = fake_generate
        try:
            with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
                src = Path(td) / "src"
                src.mkdir()
                dst = Path(td) / "dst"
                report = pipeline.convert_track(src, dst, template=b"dummy",
                                                target_index=False,
                                                hat_dry_run=True)
        finally:
            pipeline._generate_hats = orig
        self.assertTrue(seen.get("dry_run"))
        self.assertEqual(report["hat_generated"][0]["dry_run"], True)
        self.assertFalse((dst.parent / "HAT_Dedicated").exists())

    def test_image_ref_boundary_property(self):
        """Bounded refs are accepted; mid-token split artifacts are rejected."""
        import random
        from types import SimpleNamespace

        rng = random.Random(0)
        for _ in range(60):
            stem = "TEX_" + "".join(rng.choice("ABCDE0123_") for _ in range(8))
            ext = rng.choice([".dds", ".tga"])
            name = stem + ext
            raw_ok = b"\x00\x00" + name.encode() + b"\x00\x00"
            self.assertTrue(pipeline._image_ref_is_bounded(raw_ok, name.encode()))
            # Mid-token split: prefix word chars make it unbounded.
            prefix = "".join(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(4))
            split = prefix + name
            raw_bad = b"\x00" + split.encode() + b"\x00"
            token = name.encode()  # suffix token
            self.assertFalse(pipeline._image_ref_is_bounded(raw_bad, token))
            # Collector ignores split artifact when raw has no bounded full name.
            mat = SimpleNamespace(name="M", strings=[name, name[-6:]], stages=[])
            fake = SimpleNamespace(materials=[mat])
            orig = pipeline.parse_gmt
            pipeline.parse_gmt = lambda n, data=None: fake
            try:
                out = set()
                ignored = pipeline._collect_texture_refs(raw_bad, "X.GMT", out)
            finally:
                pipeline.parse_gmt = orig
            self.assertNotIn(name[-6:].lower(), out)
            self.assertGreaterEqual(ignored, 1)
            # Bounded raw: collector keeps the full name.
            mat2 = SimpleNamespace(name="M", strings=[name], stages=[])
            fake2 = SimpleNamespace(materials=[mat2])
            pipeline.parse_gmt = lambda n, data=None: fake2
            try:
                out2 = set()
                ignored2 = pipeline._collect_texture_refs(raw_ok, "X.GMT", out2)
            finally:
                pipeline.parse_gmt = orig
            self.assertIn(name.lower(), out2)
            self.assertEqual(ignored2, 0)

    def test_image_ref_split_boundary_fixed_field_cases(self):
        """Realistic fixed-size field splits are rejected; padded real refs kept."""
        from types import SimpleNamespace

        # Concrete audit cases: split tail is preceded by a word char in raw.
        cases = [
            (b"ROAD_S.DDS\x00", b"_S.DDS", b"ROAD_S.DDS"),
            (b"TRUCKGLASS.DDS\x00", b"KGLASS.DDS", b"TRUCKGLASS.DDS"),
            (b"TREE_10.DDS\x00", b"_10.DDS", b"TREE_10.DDS"),
            (b"TREES_FIX_01.DDS\x00", b"X_01.DDS", b"TREES_FIX_01.DDS"),
        ]
        for raw, split_tok, real_tok in cases:
            self.assertFalse(pipeline._image_ref_is_bounded(raw, split_tok))
            self.assertTrue(pipeline._image_ref_is_bounded(raw, real_tok))

        # Simulate 32-byte null-padded GMT string field: real name bounded.
        field = b"BUILDING_WALL_A.DDS".ljust(32, b"\x00")
        raw = b"\x00" * 16 + field + b"\x00" * 16
        tok = b"BUILDING_WALL_A.DDS"
        self.assertTrue(pipeline._image_ref_is_bounded(raw, tok))
        # A split tail from a longer name in the same-sized field is unbounded.
        long_field = b"SOMELONG_BUILDING_WALL_A.DDS".ljust(32, b"\x00")
        raw2 = b"\x00" * 16 + long_field + b"\x00" * 16
        split = b"WALL_A.DDS"
        self.assertFalse(pipeline._image_ref_is_bounded(raw2, split))

        # Collector keeps bounded real refs and ignores split artifacts.
        mat = SimpleNamespace(
            name="M",
            strings=["ROAD_S.DDS", "_S.DDS", "BUILDING_WALL_A.DDS"],
            stages=[])
        fake = SimpleNamespace(materials=[mat])
        orig = pipeline.parse_gmt
        pipeline.parse_gmt = lambda n, data=None: fake
        try:
            out = set()
            raw3 = b"\x00".join([b"ROAD_S.DDS", field, b"OTHER"]) + b"\x00"
            ignored = pipeline._collect_texture_refs(raw3, "X.GMT", out)
        finally:
            pipeline.parse_gmt = orig
        self.assertIn("road_s.dds", out)
        self.assertIn("building_wall_a.dds", out)
        self.assertNotIn("_s.dds", out)
        self.assertGreaterEqual(ignored, 1)


if __name__ == "__main__":
    unittest.main()
