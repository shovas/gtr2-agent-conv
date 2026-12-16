"""Tests for the prototype old->new GMT layout bridge (structural only)."""
import functools
import glob
import os
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import gmt_format  # noqa: E402
import gmt_layout  # noqa: E402
import gmt_semantic  # noqa: E402
import isi_crypt  # noqa: E402
import mas_tool  # noqa: E402


@functools.lru_cache(maxsize=1)
def _all_old_gmts():
    """One cached scan of the encrypted rF1 sample set (fixture caching)."""
    out = []
    for a in glob.glob(str(CORPUS_ROOT / "RF1Vanilla" / "**" / "*"), recursive=True):
        if not os.path.isfile(a) or not a.lower().endswith(".mas"):
            continue
        for e in mas_tool.read_archive(a)[1]:
            if not e.name.lower().endswith(".gmt") or not e.data:
                continue
            sign, key = struct.unpack_from("<QQ", e.data, 0)
            if (sign ^ key) & 0xFFFFFFFFFFFFFFFF not in isi_crypt.GAMES:
                continue
            out.append((a, e.name, isi_crypt.decrypt_bytes(e.data, skip=4)))
            if len(out) >= 30:
                return tuple(out)
    return tuple(out)


def _old_gmts(limit=6):
    return _all_old_gmts()[:limit]

def _synthetic_old_tri_gmt(name: bytes = b"SYNTH"):
    """Old-layout GMT with one triangle in the unaligned-rf1 schema."""
    size = 0x500
    buf = bytearray(size)
    buf[gmt_layout.MAGIC_OFF_OLD:gmt_layout.MAGIC_OFF_OLD + 16] = gmt_layout.OLD_MAGIC
    obj_off = 0x4C0
    struct.pack_into("<II", buf, 0, obj_off, 0x04000020)
    pos, vo, uo, io = 0x1F2, 0x240, 0x300, 0x380
    struct.pack_into("<I", buf, pos, 0x20004011)
    struct.pack_into("<I", buf, pos + 0x04, vo)
    struct.pack_into("<I", buf, pos + 0x08, 0)
    struct.pack_into("<I", buf, pos + 0x0C, uo)
    struct.pack_into("<I", buf, pos + 0x18, 3)
    struct.pack_into("<I", buf, pos + 0x20, 3)
    struct.pack_into("<I", buf, pos + 0x24, io)
    struct.pack_into("<I", buf, vo, 3)
    for i, xyz in enumerate(((0., 0., 0.), (1., 0., 0.), (0., 1., 0.))):
        o = vo + 4 + i * 32
        struct.pack_into("<3f3f", buf, o, *xyz, 0., 0., 1.)
        struct.pack_into("<II", buf, o + 24, 0xFFFFFFFF, 0)
    struct.pack_into("<I", buf, uo, 3)
    for i, uv in enumerate(((0., 0.), (1., 0.), (0., 1.))):
        struct.pack_into("<2f", buf, uo + 4 + i * 32, *uv)
    struct.pack_into("<I", buf, io, 3)
    struct.pack_into("<3H", buf, io + 4, 0, 1, 2)
    struct.pack_into("<HHI", buf, obj_off, 0, 0, 0)
    buf[0x194:0x194 + len(name)] = name
    return bytes(buf)


class GmtLayoutTest(unittest.TestCase):
    def test_semantic_bridge_table_a_header_and_records(self):
        """New-layout headers carry Table A and the name; records have exact geometry."""
        old = _synthetic_old_tri_gmt(b"SYNTH_TRI")
        out = gmt_layout.old_to_new_semantic(old)
        self.assertEqual(out[0x168:0x16C], bytes(4))
        hdr = struct.unpack_from("<10I", out, 0x168)
        # 0x168 pad, mesh_count/first, tri_count/offset, tableB pair, data pair
        self.assertEqual(hdr[1:3], (1, 0x210))
        self.assertEqual(hdr[3], 1)
        self.assertGreater(hdr[4], 0)
        self.assertEqual(hdr[5:7], (0, 0))
        self.assertEqual(hdr[7], 0)
        self.assertEqual(hdr[8], struct.unpack_from("<27I", out, 0x210)[4])
        self.assertEqual(out[0x194:0x194 + 9], b"SYNTH_TRI")
        # Table A: 36-byte record with vertices, mesh index, plane/centroid/radius.
        rec = struct.unpack_from("<4H2I5f", out, hdr[4] + 4)
        self.assertEqual(rec[:5], (0, 1, 2, 0, 0))
        self.assertEqual(rec[5], 0)
        self.assertAlmostEqual(rec[6], 0.0, places=5)  # d = n . centroid (n=0,0,-1)
        self.assertAlmostEqual(rec[7], 1.0 / 3.0, places=5)
        self.assertAlmostEqual(rec[8], 1.0 / 3.0, places=5)
        self.assertAlmostEqual(rec[9], 0.0, places=5)
        self.assertAlmostEqual(rec[10], (5.0 ** 0.5) / 3.0, places=5)
        parsed = gmt_format.parse_gmt("SYNTH.GMT", out)
        self.assertEqual(gmt_format.write_gmt(parsed), out)

    def test_stock_gtr2_gmt_identity(self):
        """Stock GTR2 GMT survives the rF-era normalizer byte-for-byte."""
        stock_path = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
                      / "M-FPDriver2.gmt")
        if not stock_path.is_file():
            self.skipTest("GTR2 stock sample not present")
        stock = stock_path.read_bytes()
        self.assertTrue(gmt_layout.is_new(stock))
        self.assertEqual(gmt_layout.normalize_material_tiers(stock), stock)

    def test_semantic_bridge_preserves_geometry(self):
        import gmt_semantic as gs
        ok = 0
        for _, name, data in _old_gmts(limit=20):
            if not gmt_layout.is_old(data):
                continue
            original = gs.read_gmt(data)
            if not original["submeshes"]:
                continue
            converted = gmt_layout.old_to_new_semantic(data)
            parsed = gmt_format.parse_gmt(name, converted)
            decoded = gs.read_gmt(converted)
            self.assertEqual(parsed.mesh_count, len(original["submeshes"]))
            self.assertEqual(decoded["vertex_count"], original["vertex_count"])
            self.assertEqual(decoded["face_count"], original["face_count"])
            self.assertEqual(gmt_format.write_gmt(parsed), converted)
            ok += 1
        if not ok:
            self.skipTest("no decodable old GMTs")
        self.assertGreaterEqual(ok, 1)

    def test_semantic_bridge_material_tail(self):
        import gmt_semantic as gs
        for _, name, data in _old_gmts(limit=10):
            if not gmt_layout.is_old(data) or not gs.read_gmt(data)["submeshes"]:
                continue
            converted = gmt_layout.old_to_new_semantic(data)
            parsed = gmt_format.parse_gmt(name, converted)
            self.assertTrue(parsed.materials)
            self.assertTrue(any("L0" in s for m in parsed.materials for s in m.strings))
            return
        self.skipTest("no decodable old GMTs with materials")

    def test_normalize_material_tiers_contiguous(self):
        # Synthetic new-layout GMT: header(8) + 1 material record.
        # _find_material_starts wants "L0" at record+152; record starts at 8.
        rec = bytearray(0x300)
        rec[0:12] = b"WC_TEAM_BODY"
        struct.pack_into("<I", rec, gmt_layout.MAT_FLAGS_OFF, 0x68900003)
        struct.pack_into("<II", rec, gmt_layout.MAT_T1_OFF, 0, 1)   # tier1 (0,1)
        rec[152:152 + 8] = b"L0CMAPT0"
        struct.pack_into("<II", rec, gmt_layout.MAT_T2_OFF, 3, 1)   # non-contiguous
        struct.pack_into("<II", rec, gmt_layout.MAT_T3_OFF, 4, 3)   # non-contiguous
        tail = struct.pack("<HHI", 0, 0, 1) + bytes(rec)
        data = struct.pack("<I", 8) + bytes(4) + tail + bytes(64)
        out = gmt_layout.normalize_material_tiers(data)
        base = 8 + 8
        self.assertEqual(struct.unpack_from("<II", out, base + gmt_layout.MAT_T1_OFF), (0, 1))
        self.assertEqual(struct.unpack_from("<II", out, base + gmt_layout.MAT_T2_OFF), (1, 1))
        self.assertEqual(struct.unpack_from("<II", out, base + gmt_layout.MAT_T3_OFF), (2, 3))
        self.assertEqual(struct.unpack_from("<I", out, base + gmt_layout.MAT_FLAGS_OFF)[0], 0x68900043)
        # Idempotent.
        self.assertEqual(gmt_layout.normalize_material_tiers(out), out)

    def test_normalize_material_tiers_clears_rf1_local_flags(self):
        rec = bytearray(0x400)
        rec[0:4] = b"SKY\0"
        struct.pack_into("<I", rec, gmt_layout.MAT_FLAGS_OFF,
                         0x68940103 | gmt_layout.MAT_FLAG_RF2_CARBODY
                         | gmt_layout.MAT_FLAG_UNIQUE_LOCAL)
        struct.pack_into("<II", rec, gmt_layout.MAT_T1_OFF, 0, 1)
        struct.pack_into("<II", rec, gmt_layout.MAT_T2_OFF, 1, 1)
        struct.pack_into("<II", rec, gmt_layout.MAT_T3_OFF, 2, 1)
        rec[152:152 + 11] = b"L0DIFFUSET0"
        tail = struct.pack("<HHI", 0, 0, 1) + bytes(rec)
        data = struct.pack("<I", 8) + bytes(4) + tail + bytes(64)
        out = gmt_layout.normalize_material_tiers(data)
        base = 8 + 8
        flags = struct.unpack_from("<I", out, base + gmt_layout.MAT_FLAGS_OFF)[0]
        self.assertEqual(flags, 0x68900103)
        self.assertFalse(flags & gmt_layout.UNSUPPORTED_MAT_FLAGS)
        self.assertEqual(gmt_layout.normalize_material_tiers(out), out)

    def test_magic_constants(self):
        self.assertEqual(gmt_layout.OLD_MAGIC[13], 0xA8)
        self.assertEqual(gmt_layout.NEW_MAGIC[13], 0xA7)
        self.assertEqual(gmt_layout.OLD_MAGIC[:13], gmt_layout.NEW_MAGIC[:13])
        self.assertEqual(gmt_layout.OLD_MAGIC[14:], gmt_layout.NEW_MAGIC[14:])

    def test_semantic_bridge_falls_back_when_no_submeshes(self):
        import struct as _struct
        import gmt_semantic as gs
        # Old-layout GMT where semantic submesh detection finds nothing but the
        # 0x174 table indicates 1 object (e.g. encrypted 0-mesh-record GMTs like
        # SimTopRace2009/TC2000 Baires JET.GMT). Should fall back to structural bridge.
        size = 0x400
        buf = bytearray(size)
        buf[gmt_layout.MAGIC_OFF_OLD:gmt_layout.MAGIC_OFF_OLD + 16] = gmt_layout.OLD_MAGIC
        _struct.pack_into('<I', buf, 0, 0x300)
        _struct.pack_into('<I', buf, 4, 0)
        _struct.pack_into('<II', buf, 0x16C, 0, 0)
        _struct.pack_into('<8I', buf, 0x174, 1, 0x300, 0, 0x210, 0, 0x210, 0, 0x210)
        data = bytes(buf)
        self.assertTrue(gmt_layout.is_old(data))
        self.assertEqual(gs.find_submeshes(data), [])
        new = gmt_layout.old_to_new_semantic(data)
        self.assertTrue(gmt_layout.is_new(new))
        g = gmt_format.parse_gmt('X.GMT', new)
        self.assertEqual(g.mesh_count, 1)
        self.assertEqual(gmt_format.write_gmt(g), new)

    def test_semantic_bridge_no_submeshes_no_table_objects_raises(self):
        import struct as _struct
        import gmt_semantic as gs
        size = 0x400
        buf = bytearray(size)
        buf[gmt_layout.MAGIC_OFF_OLD:gmt_layout.MAGIC_OFF_OLD + 16] = gmt_layout.OLD_MAGIC
        _struct.pack_into('<I', buf, 0, 0x300)
        _struct.pack_into('<I', buf, 4, 0)
        _struct.pack_into('<II', buf, 0x16C, 0, 0)
        _struct.pack_into('<8I', buf, 0x174, 0, 0x300, 0, 0x210, 0, 0x210, 0, 0x210)
        data = bytes(buf)
        self.assertTrue(gmt_layout.is_old(data))
        self.assertEqual(gs.find_submeshes(data), [])
        with self.assertRaises(ValueError):
            gmt_layout.old_to_new_semantic(data)

    def test_old_gmts_convert_to_parseable_new_layout(self):
        samples = _old_gmts()
        if not samples:
            self.skipTest("RF1Vanilla corpus not present")
        for path, name, old in samples:
            with self.subTest(path=os.path.basename(path), name=name):
                self.assertTrue(gmt_layout.is_old(old))
                new = gmt_layout.old_to_new(old)
                self.assertTrue(gmt_layout.is_new(new))
                self.assertEqual(len(new), len(old))
                self.assertEqual(new[0x194:0x1D4], old[0x194:0x1D4])  # name preserved
                # Optional triangle/aux table pairs are not filled from the old table.
                self.assertEqual(struct.unpack_from("<5I", new, 0x174),
                                 (0, 0, 0, 0, 0))
                obj_count = struct.unpack_from("<I", old, 0x174)[0]
                g = gmt_format.parse_gmt(name, new)
                self.assertEqual(len(g.meshes), obj_count)
                self.assertTrue(any(len(m.base_vertices) > 0 for m in g.meshes))
                self.assertEqual(gmt_format.write_gmt(g), new)

    def test_multi_object_records_are_coherent(self):
        """All N mesh records of a multi-object old GMT must be usable."""
        samples = _old_gmts()
        if not samples:
            self.skipTest("RF1Vanilla corpus not present")
        checked = 0
        for _path, name, old in samples:
            obj_count = struct.unpack_from("<I", old, 0x174)[0]
            if obj_count < 2:
                continue
            new = gmt_layout.old_to_new(old)
            g = gmt_format.parse_gmt(name, new)
            self.assertEqual(g.mesh_count, obj_count)
            # Record 0 must come from submesh 0, not the stale 8-u32 table.
            import gmt_semantic
            subs = gmt_semantic.find_submeshes(old)
            self.assertEqual(g.meshes[0].record.vertex_count, subs[0]["v_count"])
            self.assertEqual(g.meshes[0].record.index_count, subs[0]["i_count"])
            for m in g.meshes:
                r = m.record
                stride = 48 if r.has_extra_vertex_block else 32
                self.assertGreaterEqual(len(m.vertex_data), r.vertex_count * stride)
                self.assertEqual(len(m.index_data), 4 + r.index_count * 2)
            # Coherent records also permit a full relayout.
            self.assertGreater(len(gmt_format.relayout_gmt(g)), 0)
            checked += 1
            if checked >= 12:
                break
        self.assertGreater(checked, 0)

    def test_rejects_new_layout_input(self):
        sample = next(((a, e) for a in glob.glob(str(CORPUS_ROOT / "GTR2Steam" / "**" / "*"), recursive=True)
                       if os.path.isfile(a) and a.lower().endswith(".gtr")
                       for e in mas_tool.read_archive(a)[1] if e.name.lower().endswith(".gmt")), None)
        if sample is None:
            self.skipTest("GTR2 corpus not present")
        with self.assertRaises(ValueError):
            gmt_layout.old_to_new(sample[1].data)


    def test_gsc_conversion_preserves_vertex_attributes(self):
        """Converted GTR2 meshes keep source f0 markers and normals."""
        import struct
        for root, name in (("Automobilista", "ADVERTISEMENT001.GMT"),
                           ("CopaPetrobrasdeMarcas", "PURCHASED.GMT")):
            base = CORPUS_ROOT / root
            if not base.is_dir():
                continue
            raw = None
            for archive in base.glob("**/*.mas"):
                try:
                    _, entries = mas_tool.read_archive(str(archive))
                except Exception:
                    continue
                raw = next((e.data for e in entries
                            if e.name.lower().endswith(name.lower())), None)
                if raw is not None:
                    break
            if raw is None:
                continue
            decoded = gmt_semantic.decode_gsc_member(raw)
            self.assertIsNotNone(decoded)
            out = gmt_layout.gsc_member_to_gtr2(raw)
            parsed = gmt_format.parse_gmt("out.gmt", out)
            for index, mesh in enumerate(parsed.meshes):
                sub = decoded["submeshes"][index]
                original_f0 = struct.unpack_from("<I", decoded["data"],
                                                 sub["v_off"])[0]
                self.assertEqual(mesh.base_vertices[0].f0, original_f0, name)
                self.assertEqual(mesh.base_vertices[0].f7, 0xFFFFFFFF, name)
                normal = (mesh.base_vertices[0].nx, mesh.base_vertices[0].ny,
                          mesh.base_vertices[0].nz)
                self.assertGreater(abs(normal[0]) + abs(normal[1]) + abs(normal[2]),
                                   0.5, name)

    def test_gsc_member_to_gtr2_geometry(self):
        """Encrypted GSC members convert to GTR2 layout with geometry intact."""
        cases = (("Automobilista", "ADVERTISEMENT001.GMT"),
                 ("Automobilista", "AMBULANCE001.GMT"),
                 ("CopaPetrobrasdeMarcas", "PURCHASED.GMT"),
                 ("StockCarExtreme", "ARMCO01.GMT"))
        for root, name in cases:
            base = CORPUS_ROOT / root
            if not base.is_dir():
                continue
            raw = None
            for archive in base.glob("**/*.mas"):
                try:
                    _, entries = mas_tool.read_archive(str(archive))
                except Exception:
                    continue
                raw = next((e.data for e in entries
                            if e.name.lower().endswith(name.lower())), None)
                if raw is not None:
                    break
            if raw is None:
                continue
            decoded = gmt_semantic.decode_gsc_member(raw)
            self.assertIsNotNone(decoded, name)
            out = gmt_layout.gsc_member_to_gtr2(raw)
            self.assertIsNotNone(out, name)
            parsed = gmt_format.parse_gmt("out.gmt", out)
            self.assertEqual(sum(len(m.base_vertices) for m in parsed.meshes),
                             sum(len(s["positions"]) for s in decoded["submeshes"]))
            self.assertEqual(sum(len(m.index_data) // 6 for m in parsed.meshes),
                             decoded["quality"]["face_count"])

    def test_unaligned_old_submesh_header_converts(self):
        """Old descriptors on a 2-byte boundary decode like aligned ones."""
        size = 0x500
        buf = bytearray(size)
        buf[gmt_layout.MAGIC_OFF_OLD:gmt_layout.MAGIC_OFF_OLD + 16] = gmt_layout.OLD_MAGIC
        obj_off = 0x4C0
        struct.pack_into("<II", buf, 0, obj_off, 0x04000020)
        pos, vo, uo, io = 0x1F2, 0x240, 0x300, 0x380
        struct.pack_into("<I", buf, pos, 0x20004011)
        struct.pack_into("<I", buf, pos + 0x04, vo)
        struct.pack_into("<I", buf, pos + 0x08, 0)
        struct.pack_into("<I", buf, pos + 0x0C, uo)
        struct.pack_into("<I", buf, pos + 0x18, 3)
        struct.pack_into("<I", buf, pos + 0x20, 3)
        struct.pack_into("<I", buf, pos + 0x24, io)
        struct.pack_into("<I", buf, vo, 3)
        for i, xyz in enumerate(((0., 0., 0.), (1., 0., 0.), (0., 1., 0.))):
            o = vo + 4 + i * 32
            struct.pack_into("<3f3f", buf, o, *xyz, 0., 0., 1.)
            struct.pack_into("<II", buf, o + 24, 0xFFFFFFFF, 0)
        struct.pack_into("<I", buf, uo, 3)
        for i, uv in enumerate(((0., 0.), (1., 0.), (0., 1.))):
            struct.pack_into("<2f", buf, uo + 4 + i * 32, *uv)
        struct.pack_into("<I", buf, io, 3)
        struct.pack_into("<3H", buf, io + 4, 0, 1, 2)
        struct.pack_into("<HHI", buf, obj_off, 0, 0, 0)
        data = bytes(buf)
        subs = gmt_semantic.find_submeshes(data)
        self.assertEqual(len(subs), 1)
        self.assertEqual((subs[0]["offset"], subs[0]["schema"]), (pos, "rf1"))
        converted = gmt_layout.old_to_new_semantic(data)
        parsed = gmt_format.parse_gmt("SYNTH.GMT", converted)
        self.assertEqual(len(parsed.meshes), 1)
        self.assertEqual(len(parsed.meshes[0].base_vertices), 3)
        decoded = gmt_semantic.read_gmt(converted)["submeshes"][0]
        self.assertEqual(decoded["positions"],
                         [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)])
        self.assertEqual(decoded["uvs"],
                         [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)])
        self.assertEqual(decoded["faces"], [(0, 1, 2)])
        self.assertEqual(gmt_format.write_gmt(parsed), converted)

    def test_toprace_tc2000_baires_jet_converts(self):
        """Baires JET.GMT old descriptor at 0x2EE is converted losslessly."""
        for family in ("SimuladorTopRace2009", "TC2000"):
            archive = (CORPUS_ROOT / family / "GameData" / "Locations" /
                       "Baires" / "Baires.mas")
            if not archive.is_file():
                continue
            _, entries = mas_tool.read_archive(archive)
            raw = next(e.data for e in entries if e.name.upper() == "JET.GMT")
            decoded = gmt_semantic.decode_gsc_member(raw)
            self.assertIsNotNone(decoded, family)
            self.assertEqual(len(decoded["submeshes"]), 1)
            sub = decoded["submeshes"][0]
            self.assertEqual((sub["offset"], sub["v_count"], sub["i_count"]),
                             (750, 180, 612))
            self.assertEqual(decoded["quality"]["face_count"], 204)
            converted = gmt_layout.gsc_member_to_gtr2(raw)
            self.assertIsNotNone(converted, family)
            parsed = gmt_format.parse_gmt("JET.GMT", converted)
            self.assertEqual(len(parsed.meshes), 1)
            self.assertEqual(len(parsed.meshes[0].base_vertices), 180)
            self.assertEqual(parsed.meshes[0].record.index_count, 612)
            self.assertEqual([m.name for m in parsed.materials], ["JET"])

    def test_cli_missing_file_returns_clear_error(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, str(ROOT / "gmt_layout.py"),
             "/no/such/file.gmt", os.path.join(os.environ.get("TMPDIR") or "/tmp", "out.gmt")],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("No such file or directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_invalid_input_returns_clear_error(self):
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.gmt"
            bad.write_bytes(b"garbage")
            out = Path(td) / "out.gmt"
            result = subprocess.run(
                [sys.executable, str(ROOT / "gmt_layout.py"), str(bad), str(out)],
                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("gmt_layout:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
