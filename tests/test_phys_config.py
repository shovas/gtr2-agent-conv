"""Tests for generic .eng/.grb physics-config value transfer."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import jca_crypt  # noqa: E402
import text_convert as tc  # noqa: E402


def _blocks(text: str) -> dict:
    section = None
    result = {}
    for line in text.splitlines():
        m = re.match(r"^\s*\[([^\]]+)\]", line)
        if m:
            section = m.group(1).lower()
            continue
        m = re.match(r"^\s*([A-Za-z_]\w*)\s*=\s*(.*)$", line)
        if m:
            result.setdefault((section, m.group(1).lower()), []).append(m.group(2).strip())
    return result


class PhysConfigTest(unittest.TestCase):
    def test_synthetic_curve_and_section_blocks(self):
        template = ("// comment\r\n"
                    "RPMTorque=( 0, 1, 2)\r\n"
                    "RPMTorque=( 250, 3, 4)\r\n"
                    "EngineInertia = 9\r\n"
                    "Gtr2Only = 7\r\n"
                    "[GEAR_RATIOS]\r\n"
                    "ratio=(1,2)\r\n"
                    "ratio=(3,4)\r\n"
                    "[FINAL_DRIVE]\r\n"
                    "ratio=(5,6)\r\n"
                    "bevel=(0,0)\r\n").encode("latin-1")
        source = ("RPMTorque=( 0, 8, 9)\r\n"
                  "RPMTorque=( 250, 10, 11)\r\n"
                  "RPMTorque=( 500, 12, 13)\r\n"
                  "EngineInertia = 42\r\n"
                  "[GEAR_RATIOS]\r\n"
                  "ratio=(7,8)\r\n"
                  "[FINAL_DRIVE]\r\n"
                  "ratio=(9,10)\r\n"
                  "bevel=(1,1)\r\n").encode("latin-1")
        out = tc.convert_phys_config(source, template)
        self.assertIsNotNone(out)
        text = out.decode("latin-1")
        self.assertIn("// comment", text)
        self.assertIn("Gtr2Only = 7", text)
        self.assertIn("EngineInertia=42", text)
        blocks = _blocks(text)
        self.assertEqual(blocks[(None, "rpmtorque")],
                         ["( 0, 8, 9)", "( 250, 10, 11)", "( 500, 12, 13)"])
        self.assertEqual(blocks[("gear_ratios", "ratio")], ["(7,8)"])
        self.assertEqual(blocks[("final_drive", "ratio")], ["(9,10)"])
        self.assertEqual(blocks[("final_drive", "bevel")], ["(1,1)"])

    def test_real_eng_and_grb(self):
        teams = CORPUS_ROOT / "Race07Complete" / "GameData" / "Teams"
        target = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
        if not teams.is_dir() or not target.is_dir():
            self.skipTest("corpus not present")
        for ext in (".eng", ".grb"):
            src = next(teams.rglob("*" + ext), None)
            tpl = next(target.rglob("*" + ext), None)
            if src is None or tpl is None:
                continue
            out = tc.convert_phys_config(src.read_bytes(), tpl.read_bytes())
            self.assertIsNotNone(out, ext)
            src_blocks = _blocks(tc._phys_text(src.read_bytes()))
            tpl_blocks = _blocks(tc._phys_text(tpl.read_bytes()))
            out_blocks = _blocks(out.decode("latin-1"))
            for key in set(src_blocks) & set(tpl_blocks):
                self.assertEqual(out_blocks[key], src_blocks[key], (ext, key))
            for key in set(tpl_blocks) - set(src_blocks):
                self.assertEqual(out_blocks.get(key), tpl_blocks[key], (ext, key))

    def test_jca_source_is_decrypted(self):
        teams = CORPUS_ROOT / "Race07Complete" / "GameData" / "Teams"
        target = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
        if not teams.is_dir() or not target.is_dir():
            self.skipTest("corpus not present")
        src = next((p for p in teams.rglob("*.eng")
                    if p.read_bytes()[:4] == b"\x0f\xb1\xff\xff"), None)
        tpl = next(target.rglob("*.eng"), None)
        if src is None or tpl is None:
            self.skipTest("encrypted .eng not present")
        out = tc.convert_phys_config(src.read_bytes(), tpl.read_bytes())
        self.assertIsNotNone(out)
        self.assertNotEqual(out[:4], b"\x0f\xb1\xff\xff")
        self.assertIn("RPMTorque", out.decode("latin-1"))


if __name__ == "__main__":
    unittest.main()
