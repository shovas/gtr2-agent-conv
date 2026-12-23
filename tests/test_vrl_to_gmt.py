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
        tp = struct.unpack_from("<8I", template, 0x16C)
        op = struct.unpack_from("<8I", out, 0x16C)
        self.assertEqual(op[0:2], (1, base.mesh_first))
        self.assertEqual(op[2:6], tp[2:6])          # Table A/B untouched
        self.assertEqual(op[6], 0)                    # vertex-base count
        self.assertEqual(op[7], base.meshes[0].record.raw[4])
        # Preserved region: everything before the mesh table except the
        # obj-list offset (offset 0) and pair 4 (0x184), which are rewritten.
        self.assertEqual(out[8:0x184], template[8:0x184])
        self.assertEqual(out[0x18C:base.mesh_first],
                         template[0x18C:base.mesh_first])
        g2 = vrl_to_gmt.gmt_format.parse_gmt("o.gmt", data=out)
        self.assertEqual(len(g2.meshes), 1)
        self.assertEqual(len(g2.meshes[0].vertex_data), 4 * 32)
        self.assertEqual(g2.meshes[0].record.raw[10], 6)
        self.assertEqual(g2.tail, base.tail)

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
