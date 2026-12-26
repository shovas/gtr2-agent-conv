"""Automobilista track package assembly (normal tier).

Builds a bounded GTR2-style track directory from a real AMS location and
verifies the synthesized TRK, the SimBin AIW and the converted archives.
Skips when the corpus is absent.
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from corpus_paths import CORPUS_ROOT  # noqa: E402
import track_to_gtr2  # noqa: E402
import mas_tool  # noqa: E402
import gmt_format  # noqa: E402
import simbin_text_tool as stt  # noqa: E402

AMS = CORPUS_ROOT / "Automobilista" / "GameData" / "Locations" / "Ibarra"


class AmsTrackPackageTest(unittest.TestCase):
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

if __name__ == "__main__":
    unittest.main()
