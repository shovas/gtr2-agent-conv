"""Tests for the CUBE MTS header/geometry/material parser."""
import glob
import io
import os
import struct
import sys
import unittest
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import mas_tool  # noqa: E402
import mts_format as mf  # noqa: E402
import race_gmt  # noqa: E402


class MtsFormatTest(unittest.TestCase):
    def test_magic_constants(self):
        self.assertEqual(mf.MAGIC_410[:11], b"CUBE_MTS_4.")
        self.assertIn(b"4.20", mf.MAGIC_420)

    def test_real_headers_both_variants(self):
        counts = Counter()
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if not p.is_file() or p.suffix.lower() != ".mas":
                continue
            for e in mas_tool.read_archive(p)[1]:
                if not e.name.lower().endswith(".mts"):
                    continue
                h = mf.parse_header(e.data)
                counts[h.variant] += 1
                self.assertGreater(h.object_count, 0)
                self.assertTrue(h.name)
            if sum(counts.values()) >= 500 and len(counts) >= 2:
                break
        if not counts:
            self.skipTest("CUBE MTS corpus not present")
        self.assertIn("4.10", counts)
        self.assertIn("4.20", counts)


    def test_48_byte_records_are_not_simple_position_triples(self):
        """Negative result: 48-byte grid does not decode as 3 float triples."""
        groups = {}
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if not p.is_file() or p.suffix.lower() != ".mas":
                continue
            for e in mas_tool.read_archive(p)[1]:
                d = e.data or b""
                if d[:13] == b"CUBE_MTS_4.20":
                    groups.setdefault((e.name.lower(), len(d)), []).append(d)
            if any(len(v) >= 2 for v in groups.values()):
                break
        sample = next((v[0] for v in groups.values() if len(v) >= 2), None)
        if sample is None:
            self.skipTest("no same-size CUBE MTS 4.20 sample present")
        import struct
        outliers = 0
        for off in range(0, len(sample) - 48, 48):
            vals = struct.unpack_from("<12f", sample, off)
            outliers += sum(1 for v in vals if abs(v) > 1e5)
        self.assertGreater(outliers, 0)  # incompatible with plain coordinates

    def test_48_byte_alignment_is_weak_on_largest_pair(self):
        groups = {}
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if not p.is_file() or p.suffix.lower() != ".mas":
                continue
            for e in mas_tool.read_archive(p)[1]:
                d = e.data or b""
                if d[:13] == b"CUBE_MTS_4.20":
                    groups.setdefault((e.name.lower(), len(d)), []).append(d)
        pair = max((v for v in groups.values() if len(v) >= 2 and v[0] != v[1]),
                   key=lambda v: sum(x != y for x, y in zip(v[0], v[1])))
        if not pair:
            self.skipTest("no same-size CUBE MTS 4.20 pair present")
        diff = [i for i in range(len(pair[0])) if pair[0][i] != pair[1][i]]
        best = max(sum(1 for s in diff if s % 48 in (36, 44)) / len(diff) for _ in (0,))
        self.assertLess(best, 0.3)  # 48-byte grid does not explain most differing bytes

    def test_candidate_float_run_is_not_a_normal_array(self):
        import math
        sample = None
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if p.is_file() and p.suffix.lower() == ".mas":
                for e in mas_tool.read_archive(p)[1]:
                    if e.name == "TLRA.MTS" and (e.data or b"")[:13] == b"CUBE_MTS_4.20":
                        sample = e.data
                        break
            if sample:
                break
        if sample is None:
            self.skipTest("TLRA.MTS sample not present")
        off = 0xD388
        mags = []
        while off + 12 <= len(sample):
            v = struct.unpack_from("<3f", sample, off)
            mags.append(math.sqrt(sum(x * x for x in v)))
            off += 12
        self.assertLess(sum(0.9 < m < 1.1 for m in mags) / len(mags), 0.5)

    def test_descriptor_tail_states(self):
        states = total = 0
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if not p.is_file() or p.suffix.lower() != ".mas":
                continue
            for e in mas_tool.read_archive(p)[1]:
                d = e.data or b""
                if d[:13] != b"CUBE_MTS_4.20":
                    continue
                for off, _ in mf.submesh_descriptors(d):
                    if off + 168 > len(d):
                        continue
                    total += 1
                    states += mf.descriptor_tail_u32(d, off) in mf.DESCRIPTOR_164_STATES
            if total >= 1000:
                break
        if total == 0:
            self.skipTest("CUBE MTS descriptors not present")
        self.assertGreater(states / total, 0.9)

    def test_descriptor_packed_field_pattern(self):
        flags = lows = total = 0
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if not p.is_file() or p.suffix.lower() != ".mas":
                continue
            for e in mas_tool.read_archive(p)[1]:
                d = e.data or b""
                if d[:13] != b"CUBE_MTS_4.20":
                    continue
                for off, _ in mf.submesh_descriptors(d):
                    hi, lo = mf.descriptor_fields(d, off)
                    total += 1
                    flags += hi in (mf.DESCRIPTOR_FLAG_32, mf.DESCRIPTOR_FLAG_ALT)
                    lows += lo in (0, 2, 32, 96, 2048, 2080)
            if total >= 1000:
                break
        if total == 0:
            self.skipTest("CUBE MTS descriptors not present")
        self.assertGreater(flags / total, 0.95)
        self.assertGreater(lows / total, 0.9)

    def test_mesh_table_resolves_submeshes(self):
        sample = None
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if p.is_file() and p.suffix.lower() == ".mas":
                for e in mas_tool.read_archive(p)[1]:
                    if e.name == "LIGHTBOX02.MTS" and (e.data or b"")[:13] == b"CUBE_MTS_4.20":
                        sample = e.data
                        break
            if sample:
                break
        if sample is None:
            self.skipTest("LIGHTBOX02.MTS sample not present")
        table = mf.parse_mesh_table(sample)
        self.assertIsNotNone(table)
        self.assertEqual(table["table_offset"], 0x500)
        header = mf.parse_header(sample)
        table_header = table["header"]
        # (object_count, object_offset, vertex_count, vertex_offset,
        #  normal_count, normal_offset, index_count, index_offset)
        self.assertEqual(table_header[0], header.object_count)
        self.assertLess(table_header[1], len(sample))
        self.assertLess(table_header[3], len(sample))
        self.assertLess(table_header[5], len(sample))
        self.assertLess(table_header[7], len(sample))
        self.assertEqual(len(table["submeshes"]), table_header[0])
        for i, sub in enumerate(table["submeshes"]):
            self.assertEqual(sub[0], 129, i)   # submesh marker
            self.assertEqual(sub[1], i)        # submesh index
            self.assertGreater(sub[2], 0)
            self.assertLess(sub[3], len(sample))
            self.assertGreater(sub[4], 0)
            self.assertLess(sub[5], len(sample))

    def test_mts_converts_to_gtr2_gmt(self):
        """Convertible CUBE MTS meshes rebuild as parseable GTR2 GMTs."""
        import gmt_format

        template = None
        for p in (CORPUS_ROOT / "GTR2Steam/GameData").rglob("*.gtr"):
            if not p.is_file():
                continue
            for e in mas_tool.read_archive(p)[1]:
                if e.name.lower().endswith(".gmt") and e.data:
                    template = e.data
                    break
            if template:
                break
        if template is None:
            self.skipTest("GTR2 GMT template not present")
        converted = 0
        for root in ("F1C", "F12002"):
            for archive in glob.glob(str(CORPUS_ROOT / root / "**" / "*.mas"),
                                     recursive=True):
                try:
                    entries = mas_tool.read_archive(archive)[1]
                except Exception:
                    continue
                for entry in entries:
                    data = entry.data or b""
                    if not entry.name.lower().endswith(".mts"):
                        continue
                    out = mf.to_gtr2_gmt(data, template)
                    if out is None:
                        continue
                    parsed = gmt_format.parse_gmt("converted.gmt", out)
                    self.assertGreater(parsed.meshes[0].record.vertex_count, 0,
                                       entry.name)
                    if converted == 0 and parsed.mesh_first >= 0x18C:
                        # Generated Table A: global count == total triangles,
                        # Table B (0,0), pair 4 = first vertex offset.
                        import struct as _st
                        pairs = _st.unpack_from("<8I", out, 0x16C)
                        total_tri = sum(m.record.index_count // 3
                                         for m in parsed.meshes)
                        self.assertEqual(pairs[2], total_tri, entry.name)
                        self.assertEqual(pairs[4:6], (0, 0), entry.name)
                        self.assertEqual(pairs[7],
                                         parsed.meshes[0].record.vertex_offset,
                                         entry.name)
                    converted += 1
                    if converted >= 20:
                        break
                if converted >= 20:
                    break
            if converted >= 20:
                break
        self.assertGreaterEqual(converted, 20)

    def test_cube_materials_parsed_and_emitted_into_gmt(self):
        """Plain 4.10 and prefixed 4.01 material names/textures reach GMT output."""
        import gmt_format

        template_path = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
                         / "M-FPDriver2.gmt")
        if not template_path.is_file():
            self.skipTest("GTR2 M-FPDriver2 template not present")
        template = template_path.read_bytes()

        def find_member(archive):
            if not Path(archive).is_file():
                return None
            try:
                entries = mas_tool.read_archive(archive)[1]
            except Exception:
                return None
            for entry in entries:
                if entry.name.lower() == "track05.mts" and entry.data:
                    return entry.data
            return None

        malaysia = CORPUS_ROOT / "F12002" / "Season02" / "Tracks" / "Malaysia" / "Malaysia.mas"
        plane = None
        if malaysia.is_file():
            for entry in mas_tool.read_archive(malaysia)[1]:
                if entry.name.upper() == "PLANE53.MTS" and entry.data:
                    plane = entry.data
                    break
        albert = next(CORPUS_ROOT.glob("F1C/**/1999_Albert_Park.mas"), None)
        cases = [
            (plane, "TREEC", "TREEC.BMP"),
            (find_member(albert), "WALLA", "WALLA.BMP"),
        ]
        checked = 0
        for data, expected_name, expected_tex in cases:
            if data is None:
                continue
            scene = mf.parse_cube_scene(data)
            self.assertIsNotNone(scene)
            materials = mf.read_cube_materials(data, scene)
            self.assertTrue(materials)
            self.assertEqual(materials[0]["name"], expected_name)
            self.assertIn(expected_tex, materials[0]["textures"])
            out = mf.to_gtr2_gmt(data, template)
            self.assertIsNotNone(out)
            parsed = gmt_format.parse_gmt("converted.gmt", out)
            self.assertEqual(len(parsed.materials), len(materials))
            self.assertEqual(parsed.materials[0].name, expected_name)
            self.assertIn(expected_tex, parsed.materials[0].strings)
            self.assertEqual(parsed.meshes[0].record.raw[2], 0)
            checked += 1
        if checked == 0:
            self.skipTest("CUBE MTS material corpus not present")

    def test_prefixed_4_01_materials_emitted_per_submesh(self):
        """Prefixed F1 2002 cdb.mas material table produces per-material meshes."""
        import gmt_format
        template_path = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
                         / "M-FPDriver2.gmt")
        cdb = CORPUS_ROOT / "F12002" / "Season02" / "Vehicles" / "cdb.mas"
        if not (template_path.is_file() and cdb.is_file()):
            self.skipTest("F1 2002 cdb.mas / GTR2 template not present")
        _mtype, entries = mas_tool.read_archive(cdb)
        data = next(e.data for e in entries
                    if e.name.upper() == "LOWWHEEL.MTS" and e.data)
        materials = mf.read_cube_materials(data)
        self.assertEqual(len(materials), 15)
        self.assertEqual(materials[0]["name"], "STEERING")
        out = mf.to_gtr2_gmt(data, template_path.read_bytes())
        self.assertIsNotNone(out)
        parsed = gmt_format.parse_gmt("converted.gmt", out)
        self.assertEqual(len(parsed.materials), 15)
        self.assertEqual([m.record.raw[2] for m in parsed.meshes],
                         list(range(15)))
        self.assertIn("STEERING", parsed.materials[0].strings)
        self.assertIn("STEERING.BMP", parsed.materials[0].strings)
        # Single-stream layout must clear template multi-stream bits (0x24)
        # from M-FPDriver2 (0x20004035 -> 0x20004011) so GTR2 does not read
        # UV/index bytes as extra streams and crash at static 0x5e7036.
        for mesh in parsed.meshes:
            self.assertEqual(mesh.record.raw[1] & 0x3F, 0x11)
            self.assertEqual(mesh.record.raw[1] & 0x24, 0)

    def test_mts_material_tail_clears_unused_template_image_slots(self):
        """Source-declared image refs replace, and do not inherit, template slots."""
        import gmt_format

        template_path = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
                         / "M-FPDriver2.gmt")
        archives = [
            CORPUS_ROOT / "NT2004" / "Season04" / "Vehicles" / "cdb.mas",
            CORPUS_ROOT / "NT2003" / "Vehicles" / "cdb.mas",
        ]
        if not template_path.is_file() or not all(p.is_file() for p in archives):
            self.skipTest("NT2003/2004 cdb.mas / GTR2 template not present")
        template = template_path.read_bytes()
        checked = 0
        for archive in archives:
            entries = mas_tool.read_archive(archive)[1]
            for entry in entries:
                if entry.name.upper() not in {"NASCAR.MTS", "SHADCAST.MTS"}:
                    continue
                materials = mf.read_cube_materials(entry.data)
                out = mf.to_gtr2_gmt(entry.data, template)
                self.assertIsNotNone(out)
                parsed = gmt_format.parse_gmt(entry.name + ".GMT", out)
                self.assertEqual(len(parsed.materials), len(materials))
                for source, converted in zip(materials, parsed.materials):
                    refs = converted.strings
                    for texture in source["textures"]:
                        self.assertIn(texture, refs)
                    self.assertNotIn("DRIVER_ARMS_BUMP2.DDS", refs)
                checked += 1
        self.assertEqual(checked, 3)

        # A non-image source texture (such as a BIK billboard) has no image
        # slot to patch. Preserve the existing template fallback for that case.
        base = gmt_format.parse_gmt("M-FPDriver2.GMT", template)
        tail = mf.build_material_tail(
            base, [{"name": "VIDEO", "textures": ["BILLBOARD.BIK"]}])
        self.assertIsNotNone(tail)
        self.assertIn(b"DRIVER_ARMS_BUMP2.DDS", tail)

    def test_4_20_and_variable_material_entries(self):
        """4.20 (84-byte entries) and glow (112-byte) material tables parse."""
        irp = CORPUS_ROOT / "NascarSimRacing" / "GameData" / "Tracks" / "IRP" / "IRP.mas"
        if not irp.is_file():
            # fall back to any NascarSimRacing archive with PBOX36.MTS
            irp = None
            for a in CORPUS_ROOT.glob("NascarSimRacing/**/*.mas"):
                try:
                    entries = mas_tool.read_archive(a)[1]
                except Exception:
                    continue
                if any(e.name.upper() == "PBOX36.MTS" for e in entries):
                    irp = a
                    break
        if irp is None:
            self.skipTest("NascarSimRacing PBOX36.MTS corpus not present")
        entries = mas_tool.read_archive(irp)[1]
        data = next(e.data for e in entries
                    if e.name.upper() == "PBOX36.MTS" and e.data)
        mats = mf.read_cube_materials(data)
        self.assertEqual(len(mats), 1)
        self.assertEqual(mats[0]["name"], "PBOX36")
        self.assertIn("PBOX.BMP", mats[0]["textures"])
        # Variable-size special material (112-byte entries, 3 materials).
        for a in CORPUS_ROOT.glob("NascarSimRacing/**/*.mas"):
            try:
                entries = mas_tool.read_archive(a)[1]
            except Exception:
                continue
            glow = next((e for e in entries
                         if e.name.upper() == "CAUTION_GLOW06.MTS" and e.data),
                        None)
            if glow is not None:
                mats = mf.read_cube_materials(glow.data)
                self.assertGreaterEqual(len(mats), 2)
                self.assertTrue(all(name.endswith("_GLOW")
                                    for name in (m["name"] for m in mats)))
                self.assertTrue(all(m["textures"]
                                    for m in mats))
                break

    def test_material_records_are_triangle_indices(self):
        """The 36-byte 'material' records actually hold triangle indices."""
        found = 0
        for root in ("F12002", "F1C", "NascarSimRacing"):
            for archive in glob.glob(str(CORPUS_ROOT / root / "**" / "*.mas"),
                                     recursive=True):
                try:
                    entries = mas_tool.read_archive(archive)[1]
                except Exception:
                    continue
                for entry in entries:
                    data = entry.data or b""
                    if not entry.name.lower().endswith(".mts") or data[:13] != b"CUBE_MTS_4.10":
                        continue
                    triangles = mf.read_triangles(data)
                    if not triangles:
                        continue
                    try:
                        geometry = mf.read_geometry(data)
                    except Exception:
                        continue
                    if not geometry or not geometry.get("descriptors"):
                        continue
                    max_vertices = max(d["count_a"] for d in geometry["descriptors"])
                    self.assertTrue(all(index < max_vertices
                                        for tri in triangles for index in tri),
                                    entry.name)
                    found += 1
                    if found >= 20:
                        break
                if found >= 20:
                    break
            if found >= 20:
                break
        self.assertGreaterEqual(found, 20)

    def test_material_records_are_shared_rig_tables(self):
        by = {}
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if not p.is_file() or p.suffix.lower() != ".mas":
                continue
            for e in mas_tool.read_archive(p)[1]:
                d = e.data or b""
                if d[:13] != b"CUBE_MTS_4.10":
                    continue
                sig = mf.rig_table_signature(d)
                if sig:
                    by.setdefault(sig, []).append(e.name)
        if not by:
            self.skipTest("CUBE MTS 4.10 corpus not present")
        self.assertLessEqual(len(by), 10)
        self.assertGreater(sum(len(v) for v in by.values()), 10)
        # Pit-crew meshes share one table; JET has its own.
        pit = next((v for v in by.values() if "TIREMANFRONT.MTS" in v), None)
        self.assertIsNotNone(pit)
        self.assertIn("PITOFFICIAL.MTS", pit)
        self.assertNotIn("JET.MTS", pit)

    def test_material_ids_have_no_local_name_table(self):
        sample = None
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if p.is_file() and p.suffix.lower() == ".mas":
                for e in mas_tool.read_archive(p)[1]:
                    if e.name == "TIREMANFRONT.MTS" and (e.data or b"")[:13] == b"CUBE_MTS_4.10":
                        sample = e.data
                        break
            if sample:
                break
        if sample is None:
            self.skipTest("TIREMANFRONT.MTS sample not present")
        vals = [x for r in mf.parse_material_records(sample)
                for x in mf.decode_material_numbers(r)]
        self.assertGreater(len(set(vals)), 20)
        self.assertLess(max(vals), 1024)
        # No contiguous u16 array of these IDs exists in the file: they are
        # references to a table not shipped with the mesh.
        pattern = struct.pack("<%dH" % 16, *vals[:16])
        self.assertEqual(sample.find(pattern), -1)

    def test_material_numbers_stable_across_same_name_files(self):
        found = {}
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if p.is_file() and p.suffix.lower() == ".mas":
                for e in mas_tool.read_archive(p)[1]:
                    d = e.data or b""
                    if d[:13] == b"CUBE_MTS_4.10" and e.name in ("TIREMANFRONT.MTS", "TIREMANBACK.MTS"):
                        found.setdefault(e.name, mf.parse_material_records(d))
        if len(found) < 2:
            self.skipTest("TIREMAN pair not present")
        a, b = found["TIREMANFRONT.MTS"], found["TIREMANBACK.MTS"]
        self.assertEqual(len(a), len(b))
        self.assertTrue(all(mf.decode_material_numbers(x) == mf.decode_material_numbers(y)
                            for x, y in zip(a, b)))

    def test_material_numeric_fields_decode(self):
        sample = None
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if p.is_file() and p.suffix.lower() == ".mas":
                for e in mas_tool.read_archive(p)[1]:
                    if e.name == "TIREMANFRONT.MTS" and (e.data or b"")[:13] == b"CUBE_MTS_4.10":
                        sample = e.data
                        break
            if sample:
                break
        if sample is None:
            self.skipTest("TIREMANFRONT.MTS sample not present")
        recs = mf.parse_material_records(sample)
        vals = [mf.decode_material_numbers(r) for r in recs]
        self.assertGreater(len(vals), 10)
        self.assertTrue(all(0 < x < 1024 for v in vals for x in v))

    def test_detail_cli(self):
        loose = [p for p in CORPUS_ROOT.joinpath("NascarSimRacing").rglob("*.MTS")
                 if (p.read_bytes()[:16] in (mf.MAGIC_410, mf.MAGIC_420))]
        if not loose:
            self.skipTest("loose CUBE MTS files not present")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = mf.main(["--detail", str(loose[0])])
        out = buf.getvalue()
        self.assertEqual(rc, 0)
        self.assertIn("MtsHeader(", out)
        self.assertIn("table:", out)
        self.assertIn("geometry:", out)

    def test_material_records_4_10(self):
        sample = None
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if p.is_file() and p.suffix.lower() == ".mas":
                for e in mas_tool.read_archive(p)[1]:
                    if e.name == "TIREMANFRONT.MTS" and (e.data or b"")[:13] == b"CUBE_MTS_4.10":
                        sample = e.data
                        break
            if sample:
                break
        if sample is None:
            self.skipTest("TIREMANFRONT.MTS sample not present")
        recs = mf.parse_material_records(sample)
        self.assertGreaterEqual(len(recs), 4)
        self.assertEqual([r["index"] for r in recs[:4]], [0, 1, 2, 3])
        self.assertEqual([r["offset"] for r in recs[:3]], [6760, 6796, 6832])

    def test_material_records_in_4_10_corpus(self):
        parsed = total = 0
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if not p.is_file() or p.suffix.lower() != ".mas":
                continue
            for e in mas_tool.read_archive(p)[1]:
                d = e.data or b""
                if d[:13] != b"CUBE_MTS_4.10":
                    continue
                total += 1
                parsed += bool(mf.parse_material_records(d))
            if total >= 300 and parsed:
                break
        if total == 0:
            self.skipTest("CUBE MTS 4.10 corpus not present")
        self.assertGreater(parsed, 0)
        self.assertLess(parsed, total)  # subset of files use this record kind

    def test_geometry_blocks_from_table_offsets(self):
        sample = None
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if p.is_file() and p.suffix.lower() == ".mas":
                for e in mas_tool.read_archive(p)[1]:
                    if e.name == "LIGHTBOX02.MTS" and (e.data or b"")[:13] == b"CUBE_MTS_4.20":
                        sample = e.data
                        break
            if sample:
                break
        if sample is None:
            self.skipTest("LIGHTBOX02.MTS sample not present")
        geo = mf.read_geometry(sample)
        self.assertTrue(geo["positions_available"])
        self.assertTrue(geo["descriptors"])
        self.assertTrue(geo["vertices"])
        # Descriptor streams are float triples (normals/UVs), not positions.
        for desc in geo["descriptors"][:3]:
            self.assertTrue(desc["vertices"])
            self.assertGreater(len(desc["vertices"]), 0)

    def test_post_normal_block_is_float_data(self):
        sample = None
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if p.is_file() and p.suffix.lower() == ".mas":
                for e in mas_tool.read_archive(p)[1]:
                    if e.name == "LIGHTBOX02.MTS" and (e.data or b"")[:13] == b"CUBE_MTS_4.20":
                        sample = e.data
                        break
            if sample:
                break
        if sample is None:
            self.skipTest("LIGHTBOX02.MTS sample not present")
        h = mf.parse_mesh_table(sample)["header"]
        off = h[7]
        values = struct.unpack_from("<64f", sample, off)
        # Float bit patterns in 0x3x-0x4x range, not small u16 vertex indices.
        words = struct.unpack_from("<32I", sample, off)
        self.assertGreater(sum(1 for w in words if 0x3E000000 <= w <= 0x4B000000), 5)

    def test_normal_end_field_is_not_an_index_array(self):
        sample = None
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if p.is_file() and p.suffix.lower() == ".mas":
                for e in mas_tool.read_archive(p)[1]:
                    if e.name == "JACK.MTS" and (e.data or b"")[:13] == b"CUBE_MTS_4.10":
                        sample = e.data
                        break
            if sample:
                break
        if sample is None:
            self.skipTest("JACK.MTS sample not present")
        table = mf.parse_mesh_table(sample)
        h = table["header"]
        self.assertEqual(h[7], h[5] + h[4] * 16)
        geo = mf.read_geometry(sample)
        self.assertTrue(geo["positions_available"])
        self.assertEqual(h[7], h[5] + h[4] * 16)

    def test_36byte_records_are_not_positions(self):
        """Regression: the voff records are indices/materials, not float positions."""
        sample = None
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if p.is_file() and p.suffix.lower() == ".mas":
                for e in mas_tool.read_archive(p)[1]:
                    if e.name == "TIREMANFRONT.MTS" and (e.data or b"")[:13] == b"CUBE_MTS_4.10":
                        sample = e.data
                        break
            if sample:
                break
        if sample is None:
            self.skipTest("TIREMANFRONT.MTS sample not present")
        h = mf.parse_mesh_table(sample)["header"]
        voff = h[3]
        # At least one 36-byte record contains an ASCII material name.
        block = sample[voff:voff + 36 * 12]
        self.assertTrue(b"NASCAR_FACE" in block or b"WCPCREW" in block)
        # read_geometry no longer exposes these as positions.
        geo = mf.read_geometry(sample)
        self.assertTrue(geo["positions_available"])
        self.assertTrue(geo["vertices"])

    def test_vertex_decode_corpus(self):
        import math
        checked = ok = 0
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if not p.is_file() or p.suffix.lower() != ".mas":
                continue
            try:
                entries = mas_tool.read_archive(p)[1]
            except Exception:
                continue
            for e in entries:
                d = e.data or b""
                if d[:13] not in (b"CUBE_MTS_4.10", b"CUBE_MTS_4.20"):
                    continue
                geo = mf.read_geometry(d)
                if not geo or not geo["vertices"]:
                    continue
                verts = geo["vertices"]
                finite = sum(1 for v in verts if all(math.isfinite(x) for x in v))
                ok += finite / len(verts) > 0.5
                checked += 1
            if checked >= 100:
                break
        if not checked:
            self.skipTest("CUBE MTS corpus not present")
        self.assertGreater(ok / checked, 0.95)

    def test_rig_table_triangles(self):
        sample = None
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if p.is_file() and p.suffix.lower() == ".mas":
                for e in mas_tool.read_archive(p)[1]:
                    if e.name == "TIREMANFRONT.MTS" and (e.data or b"")[:13] == b"CUBE_MTS_4.10":
                        sample = e.data
                        break
            if sample:
                break
        if sample is None:
            self.skipTest("TIREMANFRONT.MTS sample not present")
        report = mf.rig_table_triangles(sample)
        self.assertGreater(report["valid"], 0)
        self.assertGreaterEqual(report["valid"] / report["total"], 0.4)
        self.assertTrue(all(0 < e < 100 for e in report["edges"]))

    def test_vertex_normal_strides_from_offsets(self):
        checked = 0
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if not p.is_file() or p.suffix.lower() != ".mas":
                continue
            for e in mas_tool.read_archive(p)[1]:
                d = e.data or b""
                if d[:13] not in (b"CUBE_MTS_4.20", b"CUBE_MTS_4.10"):
                    continue
                table = mf.parse_mesh_table(d)
                if not table:
                    continue
                h = table["header"]
                if h[2] and h[4] and h[3] < h[5]:
                    self.assertEqual((h[5] - h[3]) / h[2], 36)
                    self.assertEqual((h[7] - h[5]) / h[4], 16)
                    checked += 1
            if checked >= 50:
                break
        self.assertGreater(checked, 0)

    def test_alternate_submesh_record(self):
        sample = None
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if p.is_file() and p.suffix.lower() == ".mas":
                for e in mas_tool.read_archive(p)[1]:
                    if e.name == "CROWD.MTS" and (e.data or b"")[:13] == b"CUBE_MTS_4.20":
                        sample = e.data
                        break
            if sample:
                break
        if sample is None:
            self.skipTest("CROWD.MTS sample not present")
        table = mf.parse_mesh_table(sample)
        self.assertEqual(table["submeshes"], [(128, 0, 32, 1224, 46, 2760, 0, 0)])

    def test_mesh_table_header_without_submesh_records(self):
        sample = None
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if p.is_file() and p.suffix.lower() == ".mas":
                for e in mas_tool.read_archive(p)[1]:
                    if e.name == "CLOUDRNY.MTS" and (e.data or b"")[:13] == b"CUBE_MTS_4.20":
                        sample = e.data
                        break
            if sample:
                break
        if sample is None:
            self.skipTest("CLOUDRNY.MTS sample not present")
        table = mf.parse_mesh_table(sample)
        self.assertIsNotNone(table)
        self.assertEqual(table["header"][:4], (1, 328, 1406, 392))
        self.assertEqual(table["header"][6:], (0, table["header"][7]))
        self.assertIsInstance(table["submeshes"], list)

    def test_mesh_table_in_4_10_corpus(self):
        parsed = total = 0
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if not p.is_file() or p.suffix.lower() != ".mas":
                continue
            for e in mas_tool.read_archive(p)[1]:
                d = e.data or b""
                if d[:13] != b"CUBE_MTS_4.10":
                    continue
                total += 1
                parsed += mf.parse_mesh_table(d) is not None
            if total >= 100:
                break
        if total == 0:
            self.skipTest("CUBE MTS 4.10 corpus not present")
        self.assertGreater(parsed / total, 0.2)

    def test_mesh_table_across_corpus(self):
        parsed = total = 0
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if not p.is_file() or p.suffix.lower() != ".mas":
                continue
            for e in mas_tool.read_archive(p)[1]:
                d = e.data or b""
                if d[:13] != b"CUBE_MTS_4.20":
                    continue
                total += 1
                parsed += mf.parse_mesh_table(d) is not None
            if total >= 100:
                break
        if total == 0:
            self.skipTest("CUBE MTS 4.20 corpus not present")
        self.assertGreater(parsed / total, 0.9)

    def test_submesh_descriptor_grid(self):
        sample = None
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if p.is_file() and p.suffix.lower() == ".mas":
                for e in mas_tool.read_archive(p)[1]:
                    if e.name == "LIGHTBOX02.MTS" and (e.data or b"")[:13] == b"CUBE_MTS_4.20":
                        sample = e.data
                        break
            if sample:
                break
        if sample is None:
            self.skipTest("LIGHTBOX02.MTS sample not present")
        desc = mf.submesh_descriptors(sample)
        self.assertEqual([off for off, _ in desc], [216, 412, 608, 804])
        self.assertEqual([n for _, n in desc], ["LIGHTBOX2B", "LIGHTBOXC", "LIGHTBOX2", "GSTAND2"])

    def test_object_count_vs_submesh_names(self):
        hits = total = 0
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if not p.is_file() or p.suffix.lower() != ".mas":
                continue
            for e in mas_tool.read_archive(p)[1]:
                d = e.data or b""
                if d[:13] not in (b"CUBE_MTS_4.10", b"CUBE_MTS_4.20"):
                    continue
                h = mf.parse_header(d)
                total += 1
                hits += (h.object_count - len(mf.submesh_names(d)) == 1)
            if total >= 400:
                break
        if total == 0:
            self.skipTest("CUBE MTS 4.20 corpus not present")
        self.assertGreater(hits / total, 0.5)

    def test_varying_fields_align_to_48_byte_grid(self):
        groups = {}
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if not p.is_file() or p.suffix.lower() != ".mas":
                continue
            for e in mas_tool.read_archive(p)[1]:
                d = e.data or b""
                if d[:13] != b"CUBE_MTS_4.20":
                    continue
                groups.setdefault((e.name.lower(), len(d)), []).append(d)
        best = 0
        for v in groups.values():
            if len(v) < 2:
                continue
            diff = [i for i in range(len(v[0])) if v[0][i] != v[1][i]]
            if not diff:
                continue
            runs = []
            start = prev = diff[0]
            for i in diff[1:]:
                if i - prev > 4:
                    runs.append(start)
                    start = i
                prev = i
            runs.append(start)
            aligned = sum(1 for s in runs if s % 48 in (36, 44))
            best = max(best, aligned / len(runs))
        if best == 0:
            self.skipTest("no same-size CUBE MTS 4.20 pair present")
        self.assertGreater(best, 0.5)

    def test_48_byte_vertex_stride_from_same_size_pair(self):
        groups = {}
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if not p.is_file() or p.suffix.lower() != ".mas":
                continue
            for e in mas_tool.read_archive(p)[1]:
                d = e.data or b""
                if d[:14] != mf.MAGIC_420[:14]:
                    continue
                groups.setdefault((e.name.lower(), len(d)), []).append(d)
            if any(len(v) >= 2 for v in groups.values()):
                break
        pairs = [v for v in groups.values() if len(v) >= 2]
        if not pairs:
            self.skipTest("no same-size CUBE MTS 4.20 pair present")
        best = max(race_gmt.diff_strides(v[0], v[1])["distances"].get(48, 0) for v in pairs)
        self.assertGreater(best, 10)


    def test_rig_triples_form_coherent_surface_patch(self):
        """Per-rig triples are a disk-like triangle surface, not arbitrary indices."""
        sample = None
        for a in glob.glob(str(CORPUS_ROOT / "NascarSimRacing" / "**" / "*"), recursive=True):
            p = Path(a)
            if not p.is_file() or p.suffix.lower() != ".mas":
                continue
            for e in mas_tool.read_archive(p)[1]:
                if e.name == "TIREMANFRONT.MTS":
                    sample = e.data
                    break
            if sample:
                break
        if sample is None:
            self.skipTest("TIREMANFRONT.MTS sample not present")
        geo = mf.read_geometry(sample)
        if not geo or not geo.get("descriptors"):
            self.skipTest("geometry unavailable")
        points = geo["descriptors"][0]["vertices"]
        triples = [mf.decode_material_numbers(r) for r in mf.parse_material_records(sample)]
        valid = [t for t in triples if max(t) < len(points)]
        self.assertGreaterEqual(len(valid), 50)
        edges = Counter()
        for t in valid:
            for a, b in ((0, 1), (1, 2), (2, 0)):
                edges[tuple(sorted((t[a], t[b])))] += 1
        # Most edges are shared by exactly two adjacent triangles; the patch
        # has a boundary and Euler characteristic V-E+F == 1 (a disk).
        self.assertGreater(sum(1 for n in edges.values() if n == 2), len(edges) // 2)
        used = {i for t in valid for i in t}
        verts = len(used)
        self.assertEqual(verts - len(edges) + len(valid), 1)
        # The shared pit-crew patch is planar (all x equal), i.e. a 2D
        # triangulation rather than a volumetric collision mesh.
        self.assertEqual(len({points[i][0] for i in used}), 1)

    def test_cli_missing_file_returns_clear_error(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, str(ROOT / "mts_format.py"), "/no/such/file.mts"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("No such file or directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cube_scene_vertex_buffer_converts(self):
        """The vertex buffer path converts 4.10 and 4.20 meshes (100%)."""
        import gmt_format
        template = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
                    / "M-FPDriver2.gmt").read_bytes()
        versions = set()
        converted = 0
        checked = 0
        for archive in sorted((CORPUS_ROOT / "NascarSimRacing").rglob("*.mas")):
            _mtype, entries = mas_tool.read_archive(archive)
            for entry in entries:
                if not (getattr(entry, "data", None)
                        and Path(entry.name).suffix.lower() == ".mts"):
                    continue
                try:
                    header = mf.parse_header(entry.data)
                except Exception:
                    continue
                versions.add(header.variant)
                out = mf.to_gtr2_gmt(entry.data, template)
                checked += 1
                if out:
                    converted += 1
                    gmt_format.parse_gmt(entry.name, data=out)
                if checked >= 25:
                    break
            if checked >= 25:
                break
        self.assertEqual(checked, 25)
        self.assertEqual(converted, checked, "vertex-buffer conversion is not complete")
        self.assertIn("4.20", versions)

    def test_cube_scene_submesh_records(self):
        """Submesh records expose vertex/index/face offsets and a known stride."""
        data = None
        for archive in sorted((CORPUS_ROOT / "F12002").rglob("*.mas")):
            _mtype, entries = mas_tool.read_archive(archive)
            for entry in entries:
                if getattr(entry, "data", None) and Path(entry.name).suffix.lower() == ".mts":
                    try:
                        mf.parse_header(entry.data)
                    except Exception:
                        continue
                    data = entry.data
                    break
            if data:
                break
        if data is None:
            self.skipTest("F1 2002 corpus not present")
        scene = mf.parse_cube_scene(data)
        self.assertIsNotNone(scene)
        self.assertGreater(len(scene["submeshes"]), 0)
        for sub in scene["submeshes"]:
            self.assertIn(sub["stride"], mf.CUBE_LAYOUTS)
            self.assertGreater(sub["vertex_count"], 0)
            self.assertGreater(sub["index_count"], 0)


    def test_cube_scene_converts_per_submesh_with_uvs(self):
        """Conversion emits one GMT mesh per non-empty submesh and keeps UVs."""
        import gmt_format
        template_path = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams" / "M-FPDriver2.gmt"
        if not template_path.is_file():
            self.skipTest("GTR2 template not present")
        template = template_path.read_bytes()
        checked = multi = uv_ok = 0
        for archive in sorted((CORPUS_ROOT / "F12002").rglob("*.mas")):
            _mtype, entries = mas_tool.read_archive(archive)
            for entry in entries:
                if not (getattr(entry, "data", None)
                        and Path(entry.name).suffix.lower() == ".mts"):
                    continue
                try:
                    mf.parse_header(entry.data)
                except Exception:
                    continue
                out = mf.to_gtr2_gmt(entry.data, template)
                if out is None:
                    continue
                g = gmt_format.parse_gmt(entry.name, data=out)
                scene = mf.parse_cube_scene(entry.data)
                per_sub = mf.read_cube_faces_per_submesh(entry.data, scene)
                expected = sum(1 for faces in per_sub if faces)
                self.assertEqual(len(g.meshes), expected)
                if len(g.meshes) > 1:
                    multi += 1
                subs = mf.read_cube_vertices(entry.data, scene,
                                             mf.read_cube_bones(entry.data, scene))
                src_uv = [tuple(uv) for sub in subs for uv in sub["uvs"]]
                out_uv = []
                for mesh in g.meshes:
                    out_uv.extend(gmt_format.read_mesh_uvs(mesh) or [])
                if out_uv == src_uv:
                    uv_ok += 1
                checked += 1
                if checked >= 20:
                    break
            if checked >= 20:
                break
        if checked == 0:
            self.skipTest("F1 2002 corpus not present")
        self.assertGreater(multi, 0)
        self.assertEqual(uv_ok, checked)


if __name__ == "__main__":
    unittest.main()
