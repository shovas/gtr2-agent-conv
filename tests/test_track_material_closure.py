"""Quick-tier tests for G100 track material/texture closure + stage-2 compat."""
import os
import struct
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import gmt_format
import gmt_layout
import gsc_stage_compat
import mas_tool
import track_material_closure as tmc
import track_package_report as reporter
import track_to_gtr2


def _gmt(materials):
    """Build a minimal new-layout GMT with material texture records.

    materials: iterable of (name, stages, texture_names, extra_bytes).
    """
    header = bytearray(0x174)
    struct.pack_into("<I", header, 0, 0x174)
    header[gmt_layout.MAGIC_OFF_NEW:gmt_layout.MAGIC_OFF_NEW + 16] = gmt_format.GMT_MAGIC
    struct.pack_into("<II", header, 0x16C, 0, 0x174)
    tail = bytearray(struct.pack("<HHI", 0, 0, len(materials)))
    for name, stages, textures, extra in materials:
        rec_size = gmt_format.MATERIAL_TEXCOUNT_OFF + 4 + 172 * len(textures) + len(extra)
        rec = bytearray(rec_size)
        raw = name.encode("latin-1")[:63]
        rec[:len(raw)] = raw
        struct.pack_into("<I", rec, gmt_format.MATERIAL_FLAGS_OFF, 0x68900003)
        stages = list(stages) + [""] * 3
        for level in range(3):
            pos = gmt_format.MATERIAL_SHADER_OFF + level * gmt_format.MATERIAL_SHADER_STRIDE
            text = stages[level].encode("ascii")[:63]
            rec[pos:pos + len(text)] = text
        struct.pack_into("<II", rec, gmt_layout.MAT_T1_OFF, 0, 1)
        struct.pack_into("<II", rec, gmt_layout.MAT_T2_OFF, 1, 1)
        struct.pack_into("<II", rec, gmt_layout.MAT_T3_OFF, 2, 1)
        struct.pack_into("<I", rec, gmt_format.MATERIAL_TEXCOUNT_OFF, len(textures))
        for i, tex in enumerate(textures):
            off = gmt_format.MATERIAL_TEXCOUNT_OFF + 4 + 172 * i
            tb = tex.encode("ascii")
            rec[off:off + len(tb)] = tb
            struct.pack_into("<III", rec, off + 64, 0x18, 0xFFFFFFFF, 1)
        if extra:
            rec[rec_size - len(extra):] = extra
        tail += rec
    return bytes(header) + bytes(tail)


def _write_archive(path: Path, members: dict[str, bytes]) -> None:
    mas_tool.write_archive(
        path,
        [mas_tool.Entry(name=n, offset=0, size=len(d), zsize=0, data=d)
         for n, d in sorted(members.items())],
        mas_type=0)


def _package(root: Path, gmt_members: dict[str, bytes], textures: dict[str, bytes]):
    pkg = root / "Track"
    pkg.mkdir(parents=True)
    _write_archive(pkg / "Track.gtr", {**gmt_members, **textures})
    (pkg / "Track.trk").write_text(
        "CUBEASF\r\nMASFile=Track.gtr\r\n"
        + "".join(f"MeshFile={name}\r\n" for name in sorted(gmt_members))
        + "  MeshFile=day.gmt\r\n",
        encoding="latin-1")
    return pkg


class Stage2CompatTest(unittest.TestCase):
    def test_map_catalog_15_and_all_targets_proven(self):
        self.assertEqual(len(gsc_stage_compat.STAGE2_COMPAT_MAP), 15)
        for src, entry in gsc_stage_compat.STAGE2_COMPAT_MAP.items():
            self.assertIn(entry['target'], gsc_stage_compat.PROVEN_STAGE_NAMES)
            self.assertTrue(entry['rationale'])
            self.assertTrue(entry['visual_fidelity'])
        self.assertIn('DIFFUSENOFOG', gsc_stage_compat.STAGE2_COMPAT_MAP)
        self.assertEqual(
            gsc_stage_compat.STAGE2_COMPAT_MAP['DIFFUSENOFOG']['target'],
            'L2DIFFUSET0')

    def test_apply_length_preserving_preserves_mesh_texture_and_is_idempotent(self):
        for src, entry in sorted(gsc_stage_compat.STAGE2_COMPAT_MAP.items()):
            material = ("MAT", ("L0DIFFUSET0", "L1DIFFUSET0", src),
                        ("TEX.DDS",), b"")
            data = _gmt([material])
            out, changes = gsc_stage_compat.apply_stage2_compat(data)
            self.assertEqual(len(out), len(data))
            self.assertEqual(len(changes), 1, src)
            self.assertEqual(changes[0]['from'], src)
            self.assertEqual(changes[0]['to'], entry['target'])
            parsed = gmt_format.parse_gmt("m.gmt", out)
            self.assertEqual(gsc_stage_compat.material_stage_names(
                parsed.materials[0])[2], entry['target'])
            self.assertEqual(
                gmt_format.material_texture_records(parsed.materials[0])[0]['name'],
                'TEX.DDS')
            out2, changes2 = gsc_stage_compat.apply_stage2_compat(out)
            self.assertEqual(changes2, [])
            self.assertEqual(out2, out)
            # _convert_member_bytes also applies the map for new-layout data.
            converted = track_to_gtr2._convert_member_bytes("m.gmt", data)
            self.assertEqual(converted, out)


class FullClosureAuditTest(unittest.TestCase):
    def test_full_closure_catches_missing_texture_past_first_five_gmts(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            gmts = {}
            for i in range(5):
                gmts[f"a{i:02d}.gmt"] = _gmt([
                    (f"M{i}", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                     ("PRESENT.DDS",), b"")])
            gmts["z_nightlight01glow.gmt"] = _gmt([
                ("FL_PADDOCKGLOW",
                 ("L0DIFFUSET0", "L1DIFFUSET0", "DIFFUSENOFOG"),
                 ("MISSING_GLOW.DDS",), b"INACTIVE.DDS\x00")])
            pkg = _package(root, gmts, {"PRESENT.DDS": b"present"})
            with mock.patch.object(reporter, "_stock_shared_mesh_names",
                                   return_value={"day.gmt"}):
                sampled = reporter.audit_package(pkg, sample_gmt=5)
                self.assertNotIn("material_closure", sampled)
                full = reporter.audit_package(
                    pkg, sample_gmt=5, full_material_closure=True)
            mc = full["material_closure"]
            self.assertEqual(mc["mode"], "full")
            self.assertEqual(mc["referenced_gmt_files"], 6)
            self.assertEqual(mc["materials_scanned"], 6)
            self.assertEqual(mc["active_texture_refs"], 6)
            self.assertEqual(mc["resolved_active_texture_refs"], 5)
            self.assertIn("missing_glow.dds", mc["unresolved_active_texture_names"])
            self.assertNotIn("inactive.dds", mc["unresolved_active_texture_names"])
            self.assertEqual(mc["shared_stock_meshes"], ["day.gmt"])
            self.assertEqual(mc["missing_referenced_gmts"], [])
            self.assertIn("DIFFUSENOFOG", mc["unproven_stage2_names"])
            self.assertEqual(mc["unproven_stage2_names"]["DIFFUSENOFOG"]["count"], 1)
            self.assertFalse(mc["clean"])
            self.assertEqual(full["full_closure_unresolved_texture_count"], 1)
            self.assertEqual(full["full_closure_unproven_stage2_count"], 1)

    def test_stale_bytes_after_nul_are_not_active_texture_refs(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            left = _gmt([("M", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                             ("MATH\x00and_floor.dds", "flagdi.dds\x00S"), b"")])
            # Both NUL-stale suffixes must not become active texture names;
            # the real first C-string names are MATH (pseudo, ignored) and
            # flagdi.dds (missing image).
            pkg = _package(root, {"stale.gmt": left}, {})
            res = reporter.audit_package(
                pkg, sample_gmt=0, full_material_closure=True)
            mc = res["material_closure"]
            self.assertEqual(mc["active_texture_refs"], 1)
            self.assertIn("flagdi.dds", mc["unresolved_active_texture_names"])
            self.assertNotIn("and_floor.dds", mc["unresolved_active_texture_names"])
            parsed = gmt_format.parse_gmt("stale.gmt", left)
            names = [r["name"] for r in gmt_format.material_texture_records(
                parsed.materials[0])]
            self.assertEqual(names, ["MATH", "flagdi.dds"])

    def test_full_closure_clean_after_texture_resolve_and_stage_mapping(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            gmts = {"night.gmt": _gmt([
                ("FL_PADDOCKGLOW",
                 ("L0DIFFUSET0", "L1DIFFUSET0", "DIFFUSENOFOG"),
                 ("MISSING_GLOW.DDS",), b"")])}
            pkg = _package(root, gmts, {})
            src = root / "source"
            src.mkdir()
            _write_archive(src / "sibling.mas", {
                "Sub/MISSING_GLOW.DDS": b"glow-bytes"})
            # Stage map is applied by the converter; simulate direct mapping.
            _mt, entries = mas_tool.read_archive(pkg / "Track.gtr")
            for e in entries:
                if e.name.lower() == "night.gmt":
                    e.data, _ch = gsc_stage_compat.apply_stage2_compat(e.data)
            mas_tool.write_archive(pkg / "Track.gtr", entries, mas_type=0)
            res = tmc.resolve_package_active_textures(pkg, [src])
            self.assertTrue(res["complete"])
            self.assertEqual(res["resolved"][0]["source_member"],
                             "Sub/MISSING_GLOW.DDS")
            self.assertEqual(res["resolved"][0]["source_sha256"],
                             tmc._sha256(b"glow-bytes"))
            self.assertEqual(res["unresolved"], [])
            with mock.patch.object(reporter, "_stock_shared_mesh_names",
                                   return_value={"day.gmt"}):
                full = reporter.audit_package(
                    pkg, sample_gmt=5, full_material_closure=True)
            mc = full["material_closure"]
            self.assertTrue(mc["clean"])
            self.assertEqual(mc["unresolved_active_texture_names"], {})
            self.assertEqual(mc["unproven_stage2_names"], {})


class TextureResolverTest(unittest.TestCase):
    def test_exact_nested_sibling_alias_content_and_no_fabrication(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = _package(root, {
                "mesh.gmt": _gmt([
                    ("M", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                     ("EXACT.DDS", "ALIAS.DDS", "SHARED.DDS", "UNKNOWN.DDS"),
                     b"")])}, {})
            content = root / "content"
            content.mkdir()
            _write_archive(content / "shared.gtr", {"SHARED.DDS": b"shared"})
            src = root / "source"
            (src / "sibling" / "Sub").mkdir(parents=True)
            _write_archive(src / "sibling" / "Sibling.MAS", {
                "Sub/EXACT.DDS": b"exact-data",
                "ALIAS00.DDS": b"alias-data",
            })
            res = tmc.resolve_package_active_textures(
                pkg, [src], content_dir=content)
            self.assertFalse(res["complete"])
            self.assertEqual(res["unresolved"], ["unknown.dds"])
            actions = {r["missing_name"].upper(): r["action"]
                       for r in res["resolved"]}
            self.assertEqual(actions["EXACT.DDS"], "added_source_member")
            self.assertEqual(actions["ALIAS.DDS"], "added_source_alias")
            self.assertNotIn("UNKNOWN.DDS", actions)
            # Exact bytes landed in the target archive; unknown not invented.
            _mt, entries = mas_tool.read_archive(pkg / "Track.gtr")
            names = {e.name.lower(): e.data for e in entries}
            self.assertEqual(names["exact.dds"], b"exact-data")
            self.assertEqual(names["alias.dds"], b"alias-data")
            self.assertNotIn("unknown.dds", names)
            # Content/shared ref was already resolved and not added.
            self.assertNotIn("shared.dds", names)

    def test_fallback_field_remap_and_absent_no_fabrication(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = _package(root, {
                "flag.gmt": _gmt([
                    ("FLAG", ("L0DIFFUSET0", "L1DIFFUSET0",
                              "DIFFUSENOFOG"),
                     ("flagb.dds", "ABSENT.DDS"), b"")])},
                {"FLAGB00.DDS": b"flag-sheet"})
            res = tmc.resolve_package_active_textures(pkg, [])
            self.assertFalse(res["complete"])
            self.assertEqual(res["unresolved"], ["absent.dds"])
            remaps = [r for r in res["resolved"]
                      if r["missing_name"].lower() == "flagb.dds"]
            self.assertEqual(len(remaps), 1)
            self.assertTrue(remaps[0]["fallback"])
            self.assertEqual(remaps[0]["target"], "FLAGB00.DDS")
            _mt, entries = mas_tool.read_archive(pkg / "Track.gtr")
            gmt_entry = next(e for e in entries if e.name.lower() == "flag.gmt")
            parsed = gmt_format.parse_gmt("flag.gmt", gmt_entry.data)
            recs = gmt_format.material_texture_records(parsed.materials[0])
            self.assertEqual(recs[0]["name"], "FLAGB00.DDS")
            self.assertEqual(recs[1]["name"], "ABSENT.DDS")
            # No fabricated image member for absent.dds.
            self.assertNotIn("absent.dds",
                             {e.name.lower() for e in entries})
            res2 = tmc.resolve_package_active_textures(pkg, [])
            self.assertEqual(res2["resolved"], [])
            self.assertEqual(res2["unresolved"], ["absent.dds"])


if __name__ == "__main__":
    unittest.main()
