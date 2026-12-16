"""Observations for the GTR 2004 (GTR1) corpus."""
import glob
import os
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import mas_tool  # noqa: E402

GTR1 = CORPUS_ROOT / "GTR1Vanilla"
MAGIC = bytes.fromhex("c8cfd2d8ced8e6c3d6ded8bdbba6bf90")


def _archives():
    return [p for p in (Path(x) for x in glob.glob(str(GTR1 / "**" / "*"), recursive=True))
            if p.is_file() and p.suffix.lower() == ".gtr"]


class Gtr1VanillaTest(unittest.TestCase):
    def test_gmotor_gmt_geometry_variant_decodes(self):
        """The 3 GMOTOR_GMT_1.00 members decode via 48-byte vertex records."""
        base = GTR1 / "GameData" / "Locations"
        if not base.is_dir():
            self.skipTest("GTR1Vanilla corpus not present")
        import gmt_semantic
        import gtr1_to_gmt
        expected = {
            ("Barcelona", "HOUSERED.GMT"): (240, 80, 5, "triangle_list"),
            ("Barcelona", "TOWERCONTROL.GMT"): (684, 350, 10, "triangle_strip"),
            ("Spa", "TRACK.GMT"): (2997, 3337, 8, "triangle_strip"),
        }
        template_path = (CORPUS_ROOT / "GTR2Steam/GameData/Teams"
                         / "M-FPDriver2.gmt")
        template = template_path.read_bytes() if template_path.is_file() else None
        checked = 0
        for (loc, name), (verts, tris, subs, primitive) in expected.items():
            arc = base / loc / (loc + ".gtr")
            if not arc.is_file():
                continue
            entries = mas_tool.read_archive(arc)[1]
            entry = next((e for e in entries if e.name.upper() == name), None)
            if entry is None or not entry.data:
                continue
            obj = gmt_semantic.read_gtr1_gmotor(entry.data)
            self.assertIsNotNone(obj, name)
            self.assertEqual(len(obj["positions"]), verts, name)
            self.assertEqual(len(obj["triangles"]), tris, name)
            self.assertEqual(len(obj["normals"]), verts, name)
            self.assertEqual(len(obj["uvs"]), verts, name)
            self.assertEqual(len(obj["submeshes"]), subs, name)
            self.assertIn(primitive, {s["primitive"] for s in obj["submeshes"]})
            geometry = gtr1_to_gmt.geometry_from_gtr1(entry.data)
            self.assertIsNotNone(geometry, name)
            self.assertEqual(len(geometry[2]), tris, name)
            self.assertEqual(len(gtr1_to_gmt.uvs_from_gtr1(entry.data)), verts)
            if template is not None:
                out = gtr1_to_gmt.gtr1_to_gmt(entry.data, template)
                self.assertEqual(gtr1_to_gmt.vrl_to_gmt.verify_gmt_geometry(
                    out, geometry[0], geometry[2], geometry[1]), [])
                self.assertEqual(gtr1_to_gmt.vrl_to_gmt.verify_gmt_uvs(
                    out, gtr1_to_gmt.uvs_from_gtr1(entry.data)), [])
            checked += 1
        if checked == 0:
            self.skipTest("GMOTOR GTR1 members not present")
        self.assertEqual(checked, 3)

    def test_archives_and_gmt_magic(self):
        arcs = _archives()
        if not arcs:
            self.skipTest("GTR1Vanilla corpus not present")
        self.assertEqual(len(arcs), 430)
        found = 0
        for arc in arcs[:20]:
            mtype, entries = mas_tool.read_archive(arc)
            self.assertEqual(mtype, 0, arc)
            for e in entries:
                if e.name.lower().endswith(".gmt"):
                    header = (e.data or b"")[4:20]
                    self.assertTrue(header == MAGIC or header.startswith(b"OR_GMT_1.00"), (arc, e.name))
                    found += 1
        self.assertGreater(found, 0)


if __name__ == "__main__":
    unittest.main()
