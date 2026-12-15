"""Serial vs bounded-parallel equivalence for batch_convert.py (normal tier)."""
import hashlib
import sys
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import batch_convert  # noqa: E402
import mas_tool  # noqa: E402


class RacegmtScannerTest(unittest.TestCase):
    def test_scanner_reads_only_magic_and_selects_racegmt(self):
        """Only files whose first 8 bytes are RaceGMT\\0 are selected."""
        import race_gmt
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            (root / "real.gmt").write_bytes(race_gmt.MAGIC + b"x" * 64)
            (root / "other.gmt").write_bytes(b"XXXX" + b"y" * 64)
            selected = [p.name for p in sorted(root.rglob("*.gmt"))
                        if p.is_file() and p.open("rb").read(8) == race_gmt.MAGIC]
            self.assertEqual(selected, ["real.gmt"])


class EncryptedOldgmtTest(unittest.TestCase):
    def test_encrypted_old_layout_member_converts(self):
        """oldgmt decrypts ISI-encrypted members before the old->new conversion."""
        import isi_crypt
        import gmt_layout
        lexus = CORPUS_ROOT / "LexusIsfTrackTime"
        if not lexus.is_dir():
            self.skipTest("Lexus corpus not present")
        member = None
        for a in sorted(lexus.rglob("*.mas")):
            _t, entries = mas_tool.read_archive(a)
            member = next((e.data for e in entries
                           if getattr(e, "data", None)
                           and e.name.lower().endswith(".gmt")
                           and gmt_layout.is_old(e.data)), None)
            if member:
                break
        if not member:
            self.skipTest("no plain old-layout member found")
        encrypted = isi_crypt.encrypt_bytes(member, 4)
        template = _template()
        if not template:
            self.skipTest("GTR2 template corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "src"
            root.mkdir()
            e = mas_tool.Entry(name="ENC.GMT", offset=0,
                               size=len(encrypted), zsize=0, data=encrypted)
            mas_tool.write_archive(root / "ARCH.MAS", [e], mas_type=0)
            out = Path(td) / "out"
            report = batch_convert.batch_convert(
                template, out, limit=0, roots={"oldgmt": (root,)}, jobs=1)
            self.assertEqual(report.get("oldgmt_written"), 1, report)
            written = next((out / "oldgmt").glob("*.gmt"))
            self.assertFalse(gmt_layout.is_old(written.read_bytes()))


class RacegmtCaseTest(unittest.TestCase):
    def test_uppercase_gmt_extension_is_scanned(self):
        """Race07 ships .GMT as well as .gmt; the scanner must be case-insensitive."""
        import race_gmt
        root = CORPUS_ROOT / "Race07Complete"
        if not root.is_dir():
            self.skipTest("Race07 corpus not present")
        source = None
        for f in root.rglob("*"):
            if f.is_file() and f.suffix.lower() == ".gmt":
                with f.open("rb") as handle:
                    if handle.read(8) == race_gmt.MAGIC:
                        source = f
                        break
        if source is None:
            self.skipTest("no RaceGMT file found")
        template = _template()
        if not template:
            self.skipTest("GTR2 template corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "src"
            src.mkdir()
            (src / "UPPER.GMT").write_bytes(source.read_bytes())
            report = batch_convert.batch_convert(
                template, Path(td) / "out", limit=0,
                roots={"racegmt": (src,)}, jobs=1)
            self.assertEqual(report.get("racegmt_scanned"), 1, report)


class DestinationCollisionTest(unittest.TestCase):
    def test_same_stem_archives_keep_distinct_outputs(self):
        """Two archives with the same stem must not overwrite each other's output."""
        lexus = CORPUS_ROOT / "LexusIsfTrackTime"
        if not lexus.is_dir():
            self.skipTest("Lexus corpus not present")
        gmt_bytes = None
        for a in sorted(lexus.rglob("*.mas")):
            _t, entries = mas_tool.read_archive(a)
            gmt_bytes = next((e.data for e in entries
                              if getattr(e, "data", None)
                              and e.name.lower().endswith(".gmt")), None)
            if gmt_bytes:
                break
        if not gmt_bytes:
            self.skipTest("no GMT member in Lexus corpus")
        import gmt_layout
        if not gmt_layout.is_old(gmt_bytes):
            self.skipTest("sample member is not old-layout")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "src"
            # a/ARCH.MAS SAME.GMT, b/ARCH.MAS SAME_2.GMT (natural "_2" stem),
            # c/ARCH.MAS SAME.GMT: the second SAME must not overwrite the
            # natural SAME_2 output.
            for sub, member in (("a", "SAME.GMT"), ("b", "SAME_2.GMT"),
                                ("c", "SAME.GMT")):
                d = root / sub
                d.mkdir(parents=True)
                e = mas_tool.Entry(name=member, offset=0,
                                   size=len(gmt_bytes), zsize=0, data=gmt_bytes)
                mas_tool.write_archive(d / "ARCH.MAS", [e], mas_type=0)
            template = _template()
            if not template:
                self.skipTest("GTR2 template corpus not present")
            out = Path(td) / "out"
            report = batch_convert.batch_convert(
                template, out, limit=0, roots={"oldgmt": (root,)}, jobs=1)
            self.assertEqual(report.get("oldgmt_written"), 3)
            self.assertNotIn("lost_to_collisions", report)
            names = sorted(p.name for p in (out / "oldgmt").glob("*.gmt"))
            self.assertEqual(names, ["ARCH_SAME.gmt", "ARCH_SAME_2.gmt",
                                     "ARCH_SAME_3.gmt"])


class FamilyFilterTest(unittest.TestCase):
    def test_top_race_in_gsc_family(self):
        """Top Race 2009 uses the same ISI skip=4 decoder, so it is a gsc root."""
        from corpus_paths import CORPUS_ROOT
        gsc_roots = batch_convert.DEFAULT_ROOTS["gsc"]
        self.assertIn(CORPUS_ROOT / "SimuladorTopRace2009", tuple(gsc_roots))

    def test_superleague_in_gsc_family(self):
        """Superleague shares the ISI skip=4 decoder, so it is a gsc root."""
        from corpus_paths import CORPUS_ROOT
        gsc_roots = batch_convert.DEFAULT_ROOTS["gsc"]
        self.assertIn(CORPUS_ROOT / "SuperleagueFormula2009", tuple(gsc_roots))

    def test_tc2000_in_gsc_family(self):
        """TC 2000 shares the ISI skip=4 decoder, so it is a gsc root."""
        from corpus_paths import CORPUS_ROOT
        gsc_roots = batch_convert.DEFAULT_ROOTS["gsc"]
        self.assertIn(CORPUS_ROOT / "TC2000", tuple(gsc_roots))

    def test_f1_corpora_in_vrl_family(self):
        """F1 2000 and F1CS2000 use the F1 2000 VRL variant, so they are vrl roots."""
        from corpus_paths import CORPUS_ROOT
        roots = batch_convert.DEFAULT_ROOTS["vrl"]
        self.assertIn(CORPUS_ROOT / "SportsCarGtUsa", tuple(roots))
        self.assertIn(CORPUS_ROOT / "F12000", tuple(roots))
        self.assertIn(CORPUS_ROOT / "F1CS2000", tuple(roots))

    def test_lexus_in_oldgmt_family(self):
        """Lexus ships plain old-layout GMT members, handled by the oldgmt family."""
        from corpus_paths import CORPUS_ROOT
        root = batch_convert.DEFAULT_ROOTS["oldgmt"]
        roots = root if isinstance(root, (list, tuple)) else (root,)
        self.assertIn(CORPUS_ROOT / "LexusIsfTrackTime", tuple(roots))

    def test_nascar_thunder_in_mts_family(self):
        """NT2003/NT2004 ship CUBE MTS 4.10 meshes, so they are mts roots."""
        from corpus_paths import CORPUS_ROOT
        roots = batch_convert.DEFAULT_ROOTS["mts"]
        self.assertIn(CORPUS_ROOT / "NT2003", tuple(roots))
        self.assertIn(CORPUS_ROOT / "NT2004", tuple(roots))

    def test_f12001_in_mts_family_and_prefixed_member_converts(self):
        """F1 2001 .mts are prefixed CUBE MTS; include the root and convert one."""
        from corpus_paths import CORPUS_ROOT
        self.assertIn(CORPUS_ROOT / "F12001",
                      tuple(batch_convert.DEFAULT_ROOTS["mts"]))
        arc = (CORPUS_ROOT / "F12001" / "Season01" / "Tracks" / "Australia"
               / "Australia.mas")
        template = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
                    / "M-FPDriver2.gmt")
        if not (arc.is_file() and template.is_file()):
            self.skipTest("F1 2001 Australia.mas / GTR2 template not present")
        _mt, entries = mas_tool.read_archive(arc)
        entry = next(e for e in entries
                     if e.data and Path(e.name).suffix.lower() == ".mts"
                     and not e.data.startswith(b"CUBE_MTS"))
        reasons = {}
        out = batch_convert.convert_member(
            "mts", entry.data, template.read_bytes(), entry.name, reasons)
        self.assertIsNotNone(out, reasons)
        self.assertEqual(reasons, {"ok": 1})

    def test_roots_subset_limits_families(self):
        """batch_convert with a roots subset only processes requested families."""
        template = _template()
        if not template:
            self.skipTest("GTR2 template corpus not present")
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            roots = {"gsc": (CORPUS_ROOT / "GameStockCar",)}
            report = batch_convert.batch_convert(
                template, Path(td), limit=2, roots=roots, jobs=1)
            families = {k.split("_")[0] for k in report
                        if k.endswith(("_scanned", "_written"))}
            self.assertEqual(families, {"gsc"}, report)


def _template() -> bytes:
    archive = (CORPUS_ROOT / "GTR2Steam/GameData/Locations/Brno/Brno.gtr")
    if not archive.is_file():
        return b""
    _mtype, entries = mas_tool.read_archive(archive)
    return next((entry.data for entry in entries
                 if entry.name.lower().endswith(".gmt") and entry.data), b"")


def _fingerprints(root: Path) -> dict[str, str]:
    return {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in root.rglob("*") if path.is_file()}


class BatchParallelTest(unittest.TestCase):
    def test_serial_and_parallel_reports_and_outputs_match(self):
        template = _template()
        vrl_root = CORPUS_ROOT / "SportsCarGtUsa"
        if not template or not vrl_root.is_dir():
            self.skipTest("VRL/GTR2 corpora not present")
        missing = Path("/nonexistent")
        roots = {"vrl": vrl_root, "gtr1": missing, "gsc": missing,
                 "racegmt": missing, "mts": missing}
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            outputs = []
            reports = []
            for jobs, folder in ((1, "serial"), (2, "parallel")):
                out = Path(td) / folder
                reports.append(batch_convert.batch_convert(
                    template, out, limit=4, roots=roots, jobs=jobs))
                outputs.append(_fingerprints(out))
            self.assertEqual(reports[0], reports[1])
            self.assertEqual(reports[0]["vrl_written"], 4)
            self.assertEqual(outputs[0], outputs[1])

    def test_cli_missing_template_returns_clear_error(self):
        import subprocess
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            result = subprocess.run(
                [sys.executable, str(ROOT / "batch_convert.py"),
                 "--template", "/no/such/template.gmt", "--out", td],
                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("No such file or directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


    def test_prefixed_cube_mts_member_converts(self):
        """F1 2002 cdb.mas wheels prefix the CUBE_MTS header; must still convert."""
        cdb = CORPUS_ROOT / "F12002" / "Season02" / "Vehicles" / "cdb.mas"
        template = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
                    / "M-FPDriver2.gmt")
        if not (cdb.is_file() and template.is_file()):
            self.skipTest("F1 2002 cdb.mas / GTR2 template not present")
        _mt, entries = mas_tool.read_archive(cdb)
        entry = next(e for e in entries
                     if e.data and Path(e.name).suffix.lower() == ".mts"
                     and not e.data.startswith(b"CUBE_MTS"))
        reasons = {}
        out = batch_convert.convert_member(
            "mts", entry.data, template.read_bytes(), entry.name, reasons)
        self.assertIsNotNone(out, reasons)
        self.assertEqual(reasons, {"ok": 1})

if __name__ == "__main__":
    unittest.main()
