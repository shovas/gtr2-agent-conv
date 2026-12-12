"""Quick-tier detector tests for XOR-masked opaque GSC GMT headers."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import gmt_semantic  # noqa: E402
import isi_crypt  # noqa: E402
import mas_tool  # noqa: E402


class GscGmtXorTest(unittest.TestCase):
    def test_purchased_gmt_masked_header(self):
        archive = CORPUS_ROOT / "CopaPetrobrasdeMarcas" / "Gamedata" / \
            "Vehicles" / "showroom.mas"
        if not archive.is_file():
            self.skipTest("showroom.mas not present")
        _, entries = mas_tool.read_archive(str(archive))
        entry = next((e for e in entries if e.name.lower() == "purchased.gmt"), None)
        if entry is None:
            self.skipTest("PURCHASED.GMT not present")
        data = isi_crypt.decrypt_bytes(entry.data, 1)
        self.assertIsNotNone(gmt_semantic.opaque_gsc_flags(data))
        self.assertEqual(gmt_semantic.read_gmt(data).get("submeshes"), [])
        self.assertEqual(gmt_semantic.gsc_xor_magic_key(data), 0x0B)
        self.assertEqual(gmt_semantic.gsc_masked_submeshes(data),
                         [(740, 0xFB, 0x20004011)])
        # Region-specific masks restore known old-layout fields.
        mask_table = bytes((i ^ 0x0C) for i in range(256))
        mask_body = bytes((i ^ 0x0B) for i in range(256))
        head = data[:0x194].translate(mask_table) + data[0x194:].translate(mask_body)
        self.assertEqual(head[0x194:0x19D], b"purchased")
        self.assertEqual(head[0x1D4:0x1E4], gmt_semantic.OLD_GMT_MAGIC)


    def test_region_masked_file_remains_unsupported(self):
        """PURCHASED.GMT has region keys but no derivable bulk key."""
        archive = CORPUS_ROOT / "CopaPetrobrasdeMarcas" / "Gamedata" / \
            "Vehicles" / "showroom.mas"
        if not archive.is_file():
            self.skipTest("showroom.mas not present")
        _, entries = mas_tool.read_archive(str(archive))
        entry = next((e for e in entries if e.name.lower() == "purchased.gmt"), None)
        if entry is None:
            self.skipTest("PURCHASED.GMT not present")
        data = isi_crypt.decrypt_bytes(entry.data, 1)
        self.assertEqual(gmt_semantic.gsc_xor_magic_key(data), 0x0B)
        self.assertEqual(gmt_semantic.gsc_masked_submeshes(data),
                         [(740, 0xFB, 0x20004011)])
        self.assertIsNone(gmt_semantic.decode_gsc_xor_gmt(data))

    def test_correct_isl_skip_restores_geometry(self):
        """The region-mask mystery was a wrong ISI skip; skip=4 yields real geometry."""
        import mas_tool
        for root, name in (("CopaPetrobrasdeMarcas", "TRACKWORKERRIGHT.GMT"),
                           ("Automobilista", "AMBULANCE_LOD001.GMT")):
            base = CORPUS_ROOT / root
            if not base.is_dir():
                continue
            found = False
            for archive in base.glob("**/*.mas"):
                try:
                    _, entries = mas_tool.read_archive(str(archive))
                except Exception:
                    continue
                entry = next((e for e in entries
                              if e.name.lower().endswith(name.lower())), None)
                if entry is None:
                    continue
                result = gmt_semantic.decode_gsc_member(entry.data)
                self.assertIsNotNone(result, name)
                self.assertTrue(result["quality"]["plausible_positions"])
                self.assertGreater(result["quality"]["face_count"], 0)
                found = True
                break
            self.assertTrue(found, f"{root}/{name} not found")

    def test_survey_summary_buckets_numeric_fields(self):
        """Per-value face counts collapse into 0 / >0 buckets."""
        import gsc_survey
        cache = {'a': {'decodable': True, 'face_count': 1020},
                 'b': {'decodable': False, 'face_count': 0},
                 'c': {'decodable': True, 'face_count': 12}}
        summary = gsc_survey.summarize(cache)
        self.assertEqual(summary['face_count=0'], 1)
        self.assertEqual(summary['face_count=>0'], 2)
        self.assertEqual(summary['decodable=True'], 2)
        self.assertNotIn('face_count=1020', summary)

    def test_survey_corpora_cover_gsc_family(self):
        """The survey follows the expanded GSC family (7 corpora)."""
        import gsc_survey
        for name in ("Automobilista", "StockCarExtreme", "GameStockCar",
                     "CopaPetrobrasdeMarcas", "SimuladorTopRace2009",
                     "SuperleagueFormula2009", "TC2000"):
            self.assertIn(name, gsc_survey.CORPORA)

    def test_non_isi_member_returns_none_without_crashing(self):
        """Plain (unencrypted) old-layout members are a quality-gate miss, not an error."""
        root = CORPUS_ROOT / "LexusIsfTrackTime"
        if not root.is_dir():
            self.skipTest("Lexus corpus not present")
        import mas_tool
        seen = 0
        for archive in sorted(root.rglob("*.mas")):
            _mtype, entries = mas_tool.read_archive(archive)
            for entry in entries:
                if entry.data and entry.name.lower().endswith(".gmt"):
                    self.assertIsNone(gmt_semantic.decode_gsc_member(entry.data))
                    seen += 1
                    if seen >= 5:
                        return
        self.skipTest("no GMT members found")

    def test_whole_file_xor_decodes_subset(self):
        """Magic-derived masks restore GMT structure in 4 corpora (not geometry)."""
        cases = (
            ("CopaPetrobrasdeMarcas", "TRACKWORKERRIGHT.GMT"),
            ("GameStockCar", "TR_LF_LVL1.GMT"),
            ("StockCarExtreme", "STARTBOX.GMT"),
            ("Automobilista", "AMBULANCE_LOD001.GMT"),
        )
        for root, name in cases:
            base = CORPUS_ROOT / root
            if not base.is_dir():
                continue
            found = False
            for archive in base.glob("**/*.mas"):
                try:
                    _, entries = mas_tool.read_archive(str(archive))
                except Exception:
                    continue
                entry = next((e for e in entries
                              if e.name.lower().endswith(name.lower())), None)
                if entry is None:
                    continue
                data = isi_crypt.decrypt_bytes(entry.data, 1)
                result = gmt_semantic.decode_gsc_xor_gmt(data)
                self.assertIsNotNone(result, f"{root}/{name}")
                decoded, mask = result
                self.assertNotEqual(mask, 0)
                self.assertTrue(gmt_semantic.read_gmt(decoded).get("submeshes"))
                # Structural decode only: bulk vertices are often still masked.
                self.assertIsInstance(gmt_semantic.read_gsc_geometry(decoded), dict)
                found = True
                break
            self.assertTrue(found, f"{root}/{name} not found")


if __name__ == "__main__":
    unittest.main()
