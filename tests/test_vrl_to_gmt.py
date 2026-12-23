import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import vrl_to_gmt  # noqa: E402
import os


def _stock_template():
    from corpus_paths import CORPUS_ROOT
    import mas_tool
    root = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations" / "Anderstorp"
    for arc in sorted(root.glob("*.gtr")):
        try:
            _, entries = mas_tool.read_archive(arc)
        except Exception:
            continue
        for e in entries:
            if e.name.upper().endswith(".GMT") and e.data:
                try:
                    if vrl_to_gmt.gmt_format.parse_gmt(e.name, data=e.data).meshes:
                        return e.data
                except Exception:
                    continue
    return None


class VrlToGmtTest(unittest.TestCase):
    def test_build_gmt_keeps_stock_layout_header(self):
        # The old compact layout (mesh_first=0x174) overwrote header pairs 2-4
        # with the mesh record; the loader requires the stock layout base.
        import struct
        template = _stock_template()
        if not template:
            self.skipTest("GTR2 GMT archives not present")
        base = vrl_to_gmt.gmt_format.parse_gmt("t.gmt", data=template)
        positions = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (1.0, 1.0, 0.0)]
        triangles = [(0, 1, 2), (1, 3, 2)]
        out = vrl_to_gmt.build_gmt(positions, triangles, template)
        op = struct.unpack_from("<8I", out, 0x16C)
        self.assertEqual(op[0:2], (1, base.mesh_first))
        if base.mesh_first >= 0x18C:
            # Generated Table A: count == triangles, records at offset+4
            # right after the mesh record; Table B count 0; vertex block
            # follows the table (pair 4 = first vertex offset).
            self.assertEqual(op[2], len(triangles))
            self.assertEqual(op[3], base.mesh_first + 108)
            self.assertEqual(op[4:6], (0, 0))
            self.assertEqual(op[6], 0)                    # vertex-base count
            self.assertEqual(op[7], op[3] + 4 + len(triangles) * 36)
            self.assertEqual(vrl_to_gmt.verify_table_a(out, positions, triangles), [])
            self.assertEqual(out[8:0x174], template[8:0x174])
            self.assertEqual(out[0x18C:base.mesh_first],
                             template[0x18C:base.mesh_first])
        else:
            tp = struct.unpack_from("<8I", template, 0x16C)
            self.assertEqual(op[2:6], tp[2:6])          # Table A/B untouched
            self.assertEqual(op[6], 0)                    # vertex-base count
            self.assertEqual(op[7], base.meshes[0].record.raw[4])
            self.assertEqual(out[8:0x184], template[8:0x184])
            self.assertEqual(out[0x18C:base.mesh_first],
                             template[0x18C:base.mesh_first])
        g2 = vrl_to_gmt.gmt_format.parse_gmt("o.gmt", data=out)
        self.assertEqual(len(g2.meshes), 1)
        self.assertEqual(len(g2.meshes[0].vertex_data), 4 * 32)
        self.assertEqual(g2.meshes[0].record.raw[10], 6)
        self.assertEqual(g2.tail, base.tail)

    def test_build_gmt_generates_table_a_for_large_mesh(self):
        # Regression: template Table A (4 records) used to be preserved
        # verbatim, so meshes unlike the 8v/4tri template carried stale
        # counts/indices. A 120-vertex/39-triangle mesh must get its own
        # Table A (planner synthetic probe, 2026-12-22).
        import struct
        template = _stock_template()
        if not template:
            self.skipTest("GTR2 GMT archives not present")
        base = vrl_to_gmt.gmt_format.parse_gmt("t.gmt", data=template)
        if base.mesh_first < 0x18C:
            self.skipTest("template mesh_first too small for header pairs")
        positions = [(float(i % 12), float(i // 12), float(i)) for i in range(120)]
        triangles = [(i, i + 1, i + 2) for i in range(0, 117, 3)]
        self.assertEqual(len(triangles), 39)
        out = vrl_to_gmt.build_gmt(positions, triangles, template)
        op = struct.unpack_from("<8I", out, 0x16C)
        self.assertEqual(op[2], 39)
        self.assertEqual(op[3], base.mesh_first + 108)
        self.assertEqual(op[7], op[3] + 4 + 39 * 36)
        self.assertEqual(vrl_to_gmt.verify_table_a(out, positions, triangles), [])
        self.assertEqual(vrl_to_gmt.verify_gmt_geometry(
            out, positions, triangles,
            vrl_to_gmt._normals(positions, triangles)), [])

    def test_normals_match_gtr2_upward_table_a_winding(self):
        # GTR2 Table A uses cross(v2-v0, v1-v0); vertex normals must agree
        # with that winding or surfaces face away from the sun.
        positions = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)]
        normals = vrl_to_gmt._normals(positions, [(0, 1, 2)])
        self.assertAlmostEqual(normals[0][0], 0.0)
        self.assertAlmostEqual(normals[0][1], 0.0)
        self.assertAlmostEqual(normals[0][2], -1.0)
        # Reversing the winding flips the normal.
        flipped = vrl_to_gmt._normals(positions, [(0, 2, 1)])
        self.assertAlmostEqual(flipped[0][2], 1.0)

    def test_vertex_records_use_stock_trailing_sentinel(self):
        # Stock GTR2 vertices end with 0xffffffff (98.7% of 698,570 sampled
        # Anderstorp vertices, rest packed 0xff?????? colours); 0 is not a
        # stock value and was what VRL conversion used to write.
        import struct
        blob = vrl_to_gmt._vertex_blob(
            [(1.0, 2.0, 3.0), (4.0, 5.0, 6.0)],
            [(0.0, 1.0, 0.0), (1.0, 0.0, 0.0)])
        self.assertEqual(len(blob), 64)
        for i in range(2):
            self.assertEqual(struct.unpack_from('<I', blob, i*32)[0], 0)
            self.assertEqual(
                struct.unpack_from('<I', blob, i*32 + 28)[0], 0xFFFFFFFF)

    def test_cli_missing_file_returns_clear_error(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "vrl_to_gmt.py"),
             "/no/such/file.vrl", "/no/such/template.gmt", os.path.join(os.environ.get("TMPDIR") or "/tmp", "out.gmt")],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("No such file or directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
