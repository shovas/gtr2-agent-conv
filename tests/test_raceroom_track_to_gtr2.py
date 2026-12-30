"""RaceRoom track packaging (normal tier).

Builds a bounded GTR2-style loose-file track tree from a real RaceRoom
location and verifies the decrypted TRK, the SimBin AIW and the converted
GMTs. Skips when the corpus is absent.
"""
import os
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from corpus_paths import CORPUS_ROOT  # noqa: E402
import gmt_format  # noqa: E402
import mas_tool  # noqa: E402
import raceroom_track_to_gtr2  # noqa: E402
import track_material_closure as tmc  # noqa: E402
import simbin_text_tool as stt  # noqa: E402
from tests.test_track_material_closure import _gmt  # noqa: E402

RR = CORPUS_ROOT / "RaceRoomTheGame" / "GameData" / "Locations" / "Hockenheim"


class RaceRoomTrackPackageTest(unittest.TestCase):
    def test_same_stem_dds_bridge_proves_payload_and_mount(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            source = root / "Locations" / "Example"
            textures = source / "Textures"
            textures.mkdir(parents=True)
            (textures / "METALGREY.DDS").write_bytes(b"\x0f\xb1\xff\xffwrapped")
            (textures / "AMBIG.DDS").write_bytes(b"DDS " + b"first")
            other = source / "Other"
            other.mkdir()
            (other / "ambig.dds").write_bytes(b"DDS " + b"second")
            (textures / "WRONG.DDS").write_bytes(b"DDS " + b"source")
            target = root / "out"
            (target / "Textures").mkdir(parents=True)
            (target / "Models").mkdir()
            selected = target / "Selected"
            selected.mkdir()
            (target / "Textures" / "METALGREY.DDS").write_bytes(b"DDS " + b"metal")
            (target / "Textures" / "WRONG.DDS").write_bytes(b"DDS " + b"different")
            gmt = _gmt([("MAT", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                         ("METALGREY.TGA", "AMBIG.TGA", "MISSING.TGA", "WRONG.TGA"), b"")])
            mesh = target / "Models" / "M.gmt"
            mesh.write_bytes(gmt)
            unused = target / "Models" / "UNUSED.gmt"
            unused.write_bytes(gmt)
            (selected / "Selected.trk").write_bytes(
                b"CUBEASF\r\nSearchPath=GAMEDATA\\LOCATIONS\\Example\\Models\r\n"
                b"SearchPath=GAMEDATA\\LOCATIONS\\Example\\Textures\r\n"
                b"MeshFile=M.gmt\r\n")
            with patch("media_tool.decrypt_jca_bytes", return_value=b"DDS metal") as decrypt:
                report = raceroom_track_to_gtr2.bridge_same_stem_dds(
                    source, selected, target)
            decrypt.assert_called_once_with(b"\x0f\xb1\xff\xffwrapped",
                                            key_name="volvo")
            self.assertEqual(report["gmts_changed"], 1)
            self.assertEqual(len(report["remapped_fields"]), 1)
            field = report["remapped_fields"][0]
            self.assertEqual((field["from"], field["to"]),
                             ("METALGREY.TGA", "METALGREY.DDS"))
            self.assertEqual(field["source_decoded_sha256"], field["output_sha256"])
            self.assertEqual(field["output_sha256"],
                             hashlib.sha256(b"DDS metal").hexdigest())
            self.assertEqual({x["reason"] for x in report["refusals"]},
                             {"source_stem_ambiguous", "source_dds_absent",
                              "output_dds_payload_mismatch"})
            names = [r["name"] for m in gmt_format.parse_gmt(mesh.name, mesh.read_bytes()).materials
                     for r in gmt_format.material_texture_records(m)]
            self.assertEqual(names, ["METALGREY.DDS", "AMBIG.TGA", "MISSING.TGA",
                                     "WRONG.TGA"])
            self.assertEqual(unused.read_bytes(), gmt)
            self.assertEqual(raceroom_track_to_gtr2.bridge_same_stem_dds(
                source, selected, target)["gmts_changed"], 0)

    def test_same_stem_dds_bridge_refuses_missing_mount_and_bad_table(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            source = root / "Locations" / "Example"
            (source / "Textures").mkdir(parents=True)
            (source / "Textures" / "METALGREY.DDS").write_bytes(b"DDS x")
            target = root / "out"
            (target / "Textures").mkdir(parents=True)
            (target / "Models").mkdir()
            selected = target / "Selected"
            selected.mkdir()
            (target / "Textures" / "METALGREY.DDS").write_bytes(b"DDS x")
            mesh = target / "Models" / "M.gmt"
            raw = _gmt([("M", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                         ("METALGREY.TGA",), b"")])
            mesh.write_bytes(raw)
            trk = selected / "Selected.trk"
            trk.write_bytes(b"SearchPath=GAMEDATA\\LOCATIONS\\Example\\Models\r\n"
                            b"MeshFile=M.gmt\r\n")
            report = raceroom_track_to_gtr2.bridge_same_stem_dds(
                source, selected, target)
            self.assertEqual(report["remapped_fields"], [])
            self.assertEqual(report["refusals"][0]["reason"],
                             "texture_searchpath_missing")
            trk.write_bytes(trk.read_bytes().replace(
                b"MeshFile=M.gmt", b"SearchPath=GAMEDATA\\LOCATIONS\\Example\\Textures\r\nMeshFile=M.gmt"))
            broken = bytearray(raw)
            import struct
            struct.pack_into("<I", broken, 0x174 + 8 + 0x3C8, 129)
            mesh.write_bytes(broken)
            report = raceroom_track_to_gtr2.bridge_same_stem_dds(
                source, selected, target)
            self.assertEqual(report["remapped_fields"], [])
            self.assertEqual(report["refusals"][0]["reason"],
                             "material_table_ambiguous")

    def test_same_stem_dds_build_flag_requires_exact_source_only_and_rr1(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            with self.assertRaisesRegex(ValueError, "requires exact_source_only"):
                raceroom_track_to_gtr2.build(
                    root / "RaceRoomTheGame/GameData/Locations/X",
                    root / "RaceRoomTheGame/GameData/Locations/X/L",
                    root / "out", same_stem_dds=True)
            with self.assertRaisesRegex(ValueError, "RaceRoom The Game"):
                raceroom_track_to_gtr2.build(
                    root / "RaceRoomTheGame2/GameData/Locations/X",
                    root / "RaceRoomTheGame2/GameData/Locations/X/L",
                    root / "out", same_stem_dds=True, exact_source_only=True)
            self.assertFalse((root / "out").exists())

    def test_bounded_package_has_trk_aiw_and_gmts(self):
        layout = RR / "HockenheimGP"
        if not (layout / "HockenheimGP.trk").is_file():
            self.skipTest("RaceRoom Hockenheim corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            target = Path(td) / "out"
            with patch(
                    "track_material_closure.resolve_package_active_textures"
                    ) as resolver:
                report = raceroom_track_to_gtr2.build(
                    RR, layout, target, limit=5)
            resolver.assert_not_called()
            self.assertFalse(report["exact_source_only"])
            self.assertNotIn("exact_texture_resolution", report)
            self.assertEqual(report["gmt_failed"], 0)
            self.assertGreater(report["gmt_converted"], 0)
            trk = next(target.rglob("*.trk"))
            text = trk.read_text(errors="replace")
            self.assertIn("SEARCHPATH=", text.upper())
            self.assertIn("MASFile=Misc.gtr", text)
            self.assertIn("MASFile=Skies_Central.gtr", text)
            self.assertIn(trk.relative_to(target).as_posix(),
                          report.get("shared_mas_added", []))
            self.assertEqual(report.get("shared_mas_files_added"),
                             ["Misc.gtr", "Skies_Central.gtr"])
            self.assertEqual(report.get("stock_shared_mas"),
                             ["Misc.gtr", "Skies_Central.gtr"])
            gdb = next(target.rglob("*.gdb")).read_text(
                encoding="latin-1", errors="replace")
            self.assertIn("SettingsFolder = HockenheimGP", gdb)
            self.assertIn("Qualify1Day", gdb)
            aiw = next(target.rglob("*.AIW"))
            self.assertGreater(
                len(stt.parse_aiw(aiw.read_text(errors="replace")).waypoints), 100)
            self.assertEqual(report["errors"], [])
            self.assertGreater(report.get("media_decrypted", 0), 0)
            wrapped = [f for f in target.rglob("*") if f.is_file()
                       and f.read_bytes()[:4] == b"\x0f\xb1\xff\xff"]
            self.assertEqual(wrapped, [], "JCA-wrapped media left in the package")
            self.assertEqual(list(target.rglob("*.hat")), [],
                             "source HAT cache must be omitted for regeneration")
            self.assertTrue(any(x.endswith("HockenheimGP.hat")
                                for x in report["source_hats_omitted"]))
            gmts = list(target.rglob("*.gmt")) + list(target.rglob("*.GMT"))
            self.assertTrue(gmts, "no converted GMTs written")
            for g in gmts:
                gmt_format.parse_gmt(g.name, data=g.read_bytes())

    def test_exact_source_only_is_opt_in_and_scoped_to_locations_root(self):
        layout = RR / "HockenheimGP"
        if not (layout / "HockenheimGP.trk").is_file():
            self.skipTest("RaceRoom Hockenheim corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            target = Path(td) / "out"
            expected = {"exact_source_only": True, "resolved": [],
                        "added_members": [], "remapped_fields": [],
                        "unresolved": []}
            with patch(
                    "track_material_closure.resolve_package_active_textures",
                    return_value=expected) as resolver:
                report = raceroom_track_to_gtr2.build(
                    RR, layout, target, limit=1, exact_source_only=True)
            resolver.assert_called_once_with(
                target / "Textures", [RR.parent], content_dir=target,
                mounted_shared_from=target / "HockenheimGP",
                gmt_precedence_from=target / "HockenheimGP",
                trk_refs=tmc._package_trk_refs(target / "HockenheimGP"),
                source_media_key="volvo", exact_source_only=True)
            self.assertTrue(report["exact_source_only"])
            self.assertEqual(report["exact_texture_resolution"], expected)

    def test_exact_source_archive_uses_selected_layout_searchpath(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            locations = root / "Locations"
            source = locations / "Example"
            selected = source / "Selected"
            other = source / "Other"
            selected.mkdir(parents=True)
            other.mkdir(parents=True)
            (locations / "shared").mkdir()
            (locations / "shared" / "MISSING.DDS").write_bytes(b"exact-source")
            (locations / "shared" / "EXTRA.DDS").write_bytes(b"unused-source")
            (source / "Models").mkdir()
            (source / "Textures").mkdir()
            (source / "Textures" / "UNUSED.DDS").write_bytes(b"unreferenced")
            raw = _gmt([("M", ("L0DIFFUSET0", "L1DIFFUSET0",
                               "L2DIFFUSET0"), ("MISSING.DDS",), b"")])
            (selected / "M.gmt").write_bytes(raw)
            unused = _gmt([("U", ("L0DIFFUSET0", "L1DIFFUSET0",
                                   "L2DIFFUSET0"), ("EXTRA.DDS",), b"")])
            (source / "Models" / "M.gmt").write_bytes(unused)
            (source / "Models" / "UNUSED.gmt").write_bytes(unused)
            trk = (b"CUBEASF\r\nSearchPath=GAMEDATA\\LOCATIONS\\Example\r\n"
                   b"SearchPath=GAMEDATA\\LOCATIONS\\Example\\Textures\r\nMeshFile=M.gmt\r\n")
            (selected / "Selected.trk").write_bytes(trk)
            (other / "Other.trk").write_bytes(trk)
            target = root / "out"
            with patch("raceroom_to_gtr2.decrypt_gmt", side_effect=lambda data: data), \
                 patch("raceroom_to_gtr2.convert_bytes",
                       side_effect=lambda data, _template: (data, "converted")):
                report = raceroom_track_to_gtr2.build(
                    source, selected, target, exact_source_only=True)
            resolution = report["exact_texture_resolution"]
            self.assertEqual(report["gmt_failed"], 0)
            self.assertEqual(len(resolution["added_members"]), 1)
            self.assertEqual(resolution["added_members"][0]["name"],
                             "MISSING.DDS")
            self.assertNotIn("EXTRA.DDS",
                             [entry["name"] for entry in resolution["added_members"]])
            archive = target / "Textures" / "ResolvedTextures.gtr"
            self.assertTrue(archive.is_file(), resolution)
            self.assertFalse((target / "Selected" / "ResolvedTextures.gtr").exists())
            self.assertFalse((target / "ResolvedTextures.gtr").exists())
            self.assertIn("MASFile=ResolvedTextures.gtr",
                          (target / "Selected" / "Selected.trk").read_text())
            self.assertEqual(raceroom_track_to_gtr2._selected_texture_archive_dir(
                target, target / "Selected", source.name), archive.parent)
            self.assertNotIn("ResolvedTextures.gtr",
                             (target / "Other" / "Other.trk").read_text())
            _mt, entries = mas_tool.read_archive(archive)
            self.assertEqual([(e.name, e.data) for e in entries],
                             [("MISSING.DDS", b"exact-source")])

            flat = locations / "Flat"
            flat.mkdir()
            (flat / "TEXTURES").mkdir()
            (flat / "TEXTURES" / "UNUSED.DDS").write_bytes(b"unreferenced")
            (flat / "Flat.trk").write_bytes(
                b"CUBEASF\r\nSearchPath=GAMEDATA\\LOCATIONS\\Flat\\TEXTURES\r\n"
                b"MeshFile=M.gmt\r\n")
            (flat / "M.gmt").write_bytes(raw)
            flat_target = root / "flat_out"
            with patch("raceroom_to_gtr2.decrypt_gmt", side_effect=lambda data: data), \
                 patch("raceroom_to_gtr2.convert_bytes",
                       side_effect=lambda data, _template: (data, "converted")):
                flat_report = raceroom_track_to_gtr2.build(
                    flat, flat, flat_target, exact_source_only=True)
            self.assertEqual(len(flat_report["exact_texture_resolution"]["added_members"]), 1)
            self.assertTrue((flat_target / "TEXTURES" / "ResolvedTextures.gtr").is_file())
            self.assertFalse((flat_target / "ResolvedTextures.gtr").exists())
            self.assertIn("MASFile=ResolvedTextures.gtr",
                          (flat_target / "Flat.trk").read_text())
            self.assertEqual(raceroom_track_to_gtr2._selected_texture_archive_dir(
                flat_target, flat_target, flat.name), flat_target / "TEXTURES")

    def test_parallel_jobs_match_serial(self):
        """jobs>1 converts the same GMT outputs as a serial run."""
        layout = RR / "HockenheimGP"
        if not (layout / "HockenheimGP.trk").is_file():
            self.skipTest("RaceRoom Hockenheim corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            serial = Path(td) / "serial"
            parallel = Path(td) / "parallel"
            r1 = raceroom_track_to_gtr2.build(RR, layout, serial, limit=4, jobs=1)
            r2 = raceroom_track_to_gtr2.build(RR, layout, parallel, limit=4, jobs=3)
            self.assertEqual(r1["gmt_converted"], r2["gmt_converted"])
            self.assertEqual(r1["gmt_failed"], r2["gmt_failed"])
            a = {f.relative_to(serial): f.read_bytes()
                 for f in serial.rglob("*.gmt")}
            b = {f.relative_to(parallel): f.read_bytes()
                 for f in parallel.rglob("*.gmt")}
            self.assertEqual(a, b)

    def test_ani_trailing_newline_prevents_animationloader_eof_loop(self):
        """Converted .ani configs must end with \\n so GTR2 0x408207 never loops."""
        raw_no_nl = b"Object=Flagmarshal\r\n{\r\n Pos=(1,2,3)\r\n}"
        fixed = raceroom_track_to_gtr2._ensure_trailing_newline(raw_no_nl)
        self.assertTrue(fixed.endswith(b"\r\n"))
        self.assertEqual(
            raceroom_track_to_gtr2._ensure_trailing_newline(fixed), fixed)
        self.assertIn(".ani", raceroom_track_to_gtr2.CONFIG_SUFFIXES)


if __name__ == "__main__":
    unittest.main()
