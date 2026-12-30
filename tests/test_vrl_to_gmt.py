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


def _stock_bmp_material_template():
    from corpus_paths import CORPUS_ROOT
    import mas_tool
    archive = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
               / "Zhuhai" / "Zhuhai.gtr")
    if not archive.is_file():
        return None
    _kind, entries = mas_tool.read_archive(archive)
    for entry in entries:
        if entry.name.upper() == "SHED1.GMT" and entry.data:
            parsed = vrl_to_gmt.gmt_format.parse_gmt(entry.name, data=entry.data)
            if parsed.materials:
                return entry.data
    return None


class VrlToGmtTest(unittest.TestCase):
    def test_build_scgt_selector_gmt_reparses_materials_and_table_a(self):
        import struct
        geometry_template = _stock_template()
        material_template = _stock_bmp_material_template()
        if not geometry_template or not material_template:
            self.skipTest("stock GTR2 geometry/BMP material templates not present")
        vrl = {
            "vertices": [(0.0, 0.0, 0.0, 0.0), (1.0, 0.0, 0.0, 0.0),
                         (0.0, 1.0, 0.0, 0.0), (1.0, 1.0, 0.0, 0.0)],
            "indices": (0, 1, 2, 1, 3, 2),
            "coords": ((0.0, 0.0), (1.0, 0.0), (0.0, 1.0),
                       (0.0, 0.0), (1.0, 1.0), (0.0, 1.0)),
            "face_sizes": (3, 3), "face_offsets": (0, 3),
            "face_material_indices": (0, 1),
            "material_names": ("ROAD", "GRASS"),
        }
        output = vrl_to_gmt.build_material_submesh_gmt(
            vrl, geometry_template, material_template,
            material_template_name="TWRFENCE")
        parsed = vrl_to_gmt.gmt_format.parse_gmt("converted.gmt", data=output)
        self.assertEqual([mesh.record.material_index for mesh in parsed.meshes],
                         [0, 1])
        self.assertEqual([material.name for material in parsed.materials],
                         ["ROAD", "GRASS"])
        self.assertEqual([
            vrl_to_gmt.gmt_format.material_texture_records(material)[0]["name"]
            for material in parsed.materials],
                         ["ROAD.BMP", "GRASS.BMP"])
        self.assertEqual([mesh.record.index_count for mesh in parsed.meshes],
                         [3, 3])
        table_count, table_off = struct.unpack_from("<II", output, 0x174)
        self.assertEqual(table_count, 2)
        mesh_indices = [struct.unpack_from(
            "<I", output, table_off + 4 + i * 36 + 8)[0]
            for i in range(table_count)]
        self.assertEqual(mesh_indices, [0, 1])

    def test_build_scgt_atln_trk01_selector_gmt_has_closed_bmp_refs(self):
        import mas_tool
        import simbin_text_tool
        from corpus_paths import CORPUS_ROOT
        root = CORPUS_ROOT / "SportsCarGtUsa" / "Mas"
        if not all((root / name).is_file()
                   for name in ("atln.mas", "ATLNMAP.MAS")):
            self.skipTest("SCGT ATLN geometry or map archive not present")
        _kind, mesh_entries = mas_tool.read_archive(root / "atln.mas")
        _kind, map_entries = mas_tool.read_archive(root / "ATLNMAP.MAS")
        source = next((entry.data for entry in mesh_entries
                       if entry.name.upper() == "TRK01.VRL" and entry.data), None)
        if source is None:
            self.skipTest("ATLN TRK01.VRL not present")
        geometry_template = _stock_template()
        material_template = _stock_bmp_material_template()
        if not geometry_template or not material_template:
            self.skipTest("stock GTR2 geometry/BMP material templates not present")
        vrl = simbin_text_tool.read_vrl(source)
        output = vrl_to_gmt.build_material_submesh_gmt(
            vrl, geometry_template, material_template,
            material_template_name="TWRFENCE")
        parsed = vrl_to_gmt.gmt_format.parse_gmt("TRK01.GMT", data=output)
        refs = [record["name"].upper() for material in parsed.materials
                for record in vrl_to_gmt.gmt_format.material_texture_records(
                    material)]
        map_names = {entry.name.upper() for entry in map_entries}
        self.assertEqual(len(parsed.meshes), len(vrl["material_names"]))
        self.assertEqual(len(parsed.materials), len(vrl["material_names"]))
        self.assertEqual(len(refs), len(vrl["material_names"]))
        self.assertTrue(all(name in map_names for name in refs), refs)

    def test_scgt_mixed_faces_group_by_selector_preserving_corner_uvs(self):
        # 3+4+5 corners totals 12, which the old whole-buffer modulo heuristic
        # misread as three quads. Per-face metadata must retain the actual
        # polygons and selector grouping. The final pentagon's last fan wedge
        # is collinear and must be skipped without shifting earlier UVs.
        positions = [
            (0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0),
            (1.0, 1.0, 0.0), (2.0, 2.0, 0.0), (2.0, 0.0, 0.0),
            (3.0, 0.0, 0.0), (3.0, 1.0, 0.0),
        ]
        corner_ids = [0, 1, 2, 0, 1, 3, 2, 0, 1, 2, 3, 4]
        corner_uvs = [(float(i), float(i + 100)) for i in range(12)]
        vrl = {
            "vertices": [(*point, 0.0) for point in positions],
            "indices": corner_ids,
            "coords": corner_uvs,
            "face_sizes": (3, 4, 5),
            "face_offsets": (0, 3, 7),
            "face_material_indices": (1, 0, 1),
            "material_names": ("ROAD", "GRASS"),
        }
        groups = vrl_to_gmt.prepare_material_submeshes(vrl)
        self.assertEqual(set(groups), {0, 1})
        self.assertEqual(groups[0]["name"], "ROAD")
        self.assertEqual(groups[1]["name"], "GRASS")
        self.assertEqual(len(groups[0]["triangles"]), 2)
        self.assertEqual(len(groups[1]["triangles"]), 3)
        self.assertEqual(groups[1]["skipped_degenerate"], 1)
        self.assertEqual(
            groups[0]["uvs"],
            [corner_uvs[i] for i in (3, 4, 5, 3, 5, 6)])
        self.assertEqual(
            groups[1]["uvs"],
            [corner_uvs[i] for i in (0, 1, 2, 7, 8, 9, 7, 9, 10)])
        self.assertEqual(
            groups[1]["positions"][:3],
            [positions[i] for i in corner_ids[:3]])

    def test_scgt_two_corner_face_is_skipped_without_breaking_partition(self):
        vrl = {
            "vertices": [(0.0, 0.0, 0.0, 0.0),
                         (1.0, 0.0, 0.0, 0.0),
                         (0.0, 1.0, 0.0, 0.0)],
            "indices": (0, 1, 0, 1, 2),
            "coords": ((0.0, 0.0), (1.0, 0.0), (0.0, 0.0),
                       (1.0, 0.0), (0.0, 1.0)),
            "face_sizes": (2, 3), "face_offsets": (0, 2),
            "face_material_indices": (0, 0),
            "material_names": ("FENCEA",),
        }
        groups = vrl_to_gmt.prepare_material_submeshes(vrl)
        self.assertEqual(groups[0]["source_faces"], 2)
        self.assertEqual(groups[0]["skipped_degenerate"], 1)
        self.assertEqual(len(groups[0]["triangles"]), 1)

    def test_scgt_face_group_rejects_non_partitioning_offsets(self):
        with self.assertRaisesRegex(ValueError, "partition"):
            vrl_to_gmt.prepare_material_submeshes({
                "vertices": [(0.0, 0.0, 0.0, 0.0)] * 3,
                "indices": (0, 1, 2), "coords": ((0, 0),) * 3,
                "face_sizes": (3,), "face_offsets": (1,),
                "face_material_indices": (0,), "material_names": ("ROAD",),
            })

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

    def test_build_gmt_clears_template_multistream_flags(self):
        # Stock driver template M-FPDriver2 has flags 0x20004035 (raw[7]/raw[8]
        # extra streams), but build_gmt writes only base + one UV block.
        # Preserving 0x24 made GTR2 parse UV/index bytes as streams and crash
        # during model cleanup (GTR1 F550_STEERINGWHEEL_B at 0x5e7036).
        import struct
        from corpus_paths import CORPUS_ROOT
        template_path = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
                         / "M-FPDriver2.gmt")
        if not template_path.is_file():
            self.skipTest("stock GTR2 M-FPDriver2 template not present")
        template = template_path.read_bytes()
        base = vrl_to_gmt.gmt_format.parse_gmt("t.gmt", data=template)
        self.assertTrue(base.meshes[0].record.raw[1] & 0x24)
        positions = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)]
        triangles = [(0, 1, 2)]
        for uvs in ([(0.25, 0.75)] * 3, None):
            out = vrl_to_gmt.build_gmt(
                positions, triangles, template, uvs=uvs)
            g = vrl_to_gmt.gmt_format.parse_gmt("o.gmt", data=out)
            rec = g.meshes[0].record
            self.assertEqual(rec.raw[1] & 0x3F, 0x11)
            self.assertFalse(rec.raw[1] & 0x24)
            self.assertEqual(len(g.meshes[0].stream2_data), 3 * 32)
        self.assertEqual(struct.unpack_from("<8I", out, 0x16C)[2], 1)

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

    def test_gtr1_material_tail_converts_source_names_and_textures(self):
        # GTR1 source materials use a different record layout; the converter
        # must emit GTR2 material records with source material names and
        # resolvable source texture refs (no leaked template-only textures).
        import struct
        from corpus_paths import CORPUS_ROOT
        template_path = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
                         / "M-FPDriver2.gmt")
        if not template_path.is_file():
            self.skipTest("stock GTR2 M-FPDriver2 template not present")
        template = template_path.read_bytes()

        def rec(name, texture):
            record = bytearray(112 + 32)
            encoded_name = name.encode("latin-1")
            record[:len(encoded_name)] = encoded_name
            record[0x22:0x24] = b"\x90\x68"       # GTR1 header signature
            struct.pack_into("<I", record, 0x6c, 1)
            encoded_tex = texture.encode("latin-1")
            record[112:112 + len(encoded_tex)] = encoded_tex
            return bytes(record)

        tail = (struct.pack("<HHI", 0, 0, 3)
                + rec("BODY_PA", "GENERIC_BODY.TGA")
                + rec("CAST", "COCKPIT_BEAM")
                + rec("RAIN_ANIM", "RAIN_ANIM.TGA"))
        source = struct.pack("<I", 16) + bytes(12) + tail

        import gtr1_to_gmt
        materials = gtr1_to_gmt.read_gtr1_materials(source)
        self.assertEqual([m["name"] for m in materials],
                         ["BODY_PA", "CAST", "RAIN_ANIM"])
        self.assertEqual([m["textures"] for m in materials],
                         [["GENERIC_BODY.TGA"], ["COCKPIT_BEAM"],
                          ["RAIN_ANIM.TGA"]])
        available = {"generic_body", "cockpit_beam00", "rain_anim00",
                     "black"}
        out = gtr1_to_gmt.build_gtr1_material_tail(
            source, template, available_textures=available)
        self.assertIsNotNone(out)
        self.assertNotIn(b"DRIVER_ARMS", out)
        parsed = vrl_to_gmt.gmt_format._parse_materials(out)
        self.assertEqual([m.name for m in parsed],
                         ["BODY_PA", "CAST", "RAIN_ANIM"])
        expected = ["GENERIC_BODY.TGA", "COCKPIT_BEAM00.DDS",
                    "RAIN_ANIM00.DDS"]
        for material, texture in zip(parsed, expected):
            records = vrl_to_gmt.gmt_format.material_texture_records(material)
            self.assertTrue(records)
            self.assertEqual([r["name"] for r in records],
                             [texture, texture, texture, "MATH", "MATH"])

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
