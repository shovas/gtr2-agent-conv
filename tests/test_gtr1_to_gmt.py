import os
import struct
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import gtr1_to_gmt  # noqa: E402
import gmt_format  # noqa: E402
import shader_stage_audit  # noqa: E402


class Gtr1ToGmtTest(unittest.TestCase):
    def test_exact_mounted_dds_name_changes_legacy_extension(self):
        self.assertEqual(
            gtr1_to_gmt._normalize_gtr1_texture(
                "wall.tga", {"wall.dds": "WALL.DDS"}), "WALL.DDS")
        # Vehicle callers still pass extensionless stems; that older context
        # alone does not prove the image format changed.
        self.assertEqual(
            gtr1_to_gmt._normalize_gtr1_texture(
                "Wall.TGA", {"wall"}), "Wall.TGA")
        self.assertEqual(
            gtr1_to_gmt._normalize_gtr1_texture(
                "Wall.TGA", set()), "Wall.TGA")

    def test_material_tail_preserves_math_sentinels_and_passes_stage_sequence(self):
        """Keep procedural template slots while replacing its image slots."""
        from corpus_paths import CORPUS_ROOT

        template_path = (CORPUS_ROOT / "GTR2Steam" / "GameData" / "Teams"
                         / "M-FPDriver2.gmt")
        if not template_path.is_file():
            self.skipTest("stock GTR2 M-FPDriver2 template not present")
        template = template_path.read_bytes()
        template_material = gmt_format.parse_gmt(
            str(template_path), data=template).materials[0]
        math_slots = [record for record in
                      gmt_format.material_texture_records(template_material)
                      if record["name"].strip().upper() == "MATH"]
        self.assertEqual(len(math_slots), 2)

        # One synthetic GTR1 material with a single primary image. The stock
        # WC_DRIVER_ARMS template has three image slots followed by two MATH
        # pseudo-texture slots in its L2 bump/specular material record.
        material = bytearray(112 + 32)
        material[:4] = b"BODY"
        material[0x22:0x24] = b"\x90\x68"
        struct.pack_into("<I", material, 0x6C, 1)
        image = b"PRIMARY.TGA"
        material[112:112 + len(image)] = image
        source = (struct.pack("<I", 16) + bytes(12)
                  + struct.pack("<HHI", 0, 0, 1) + material)

        tail = gtr1_to_gmt.build_gtr1_material_tail(source, template)
        self.assertIsNotNone(tail)
        parsed = gmt_format._parse_materials(tail)
        self.assertEqual(len(parsed), 1)
        texture_names = [record["name"] for record in
                         gmt_format.material_texture_records(parsed[0])]
        self.assertEqual(texture_names, [
            "PRIMARY.TGA", "PRIMARY.TGA", "PRIMARY.TGA", "MATH", "MATH",
        ])
        for record in math_slots:
            start = record["field_offset"]
            self.assertEqual(
                parsed[0].raw[start:start + 64],
                template_material.raw[start:start + 64],
            )

        roles = ["DiffuseMap", "SpecularMap", "BumpMap", "Math", "Math"]
        self.assertEqual(
            shader_stage_audit.check_stage_sequence(roles, texture_names), [])

    def test_cli_missing_file_returns_clear_error(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "gtr1_to_gmt.py"),
             "/no/such/file.gmt", "/no/such/template.gmt", os.path.join(os.environ.get("TMPDIR") or "/tmp", "out.gmt")],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("No such file or directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


    def test_degenerate_descriptor_falls_back_to_object_mesh(self):
        """Placeholder descriptors (all-zero indices) use the object mesh."""
        corpus = ROOT.parent / "isimotor" / "GTR1Vanilla"
        if not corpus.is_dir():
            self.skipTest("GTR1 corpus not present")
        import mas_tool
        import gmt_semantic

        checked = 0
        for archive in sorted(p for p in corpus.rglob("*")
                              if p.suffix.lower() == ".gtr"):
            try:
                _mtype, entries = mas_tool.read_archive(archive)
            except Exception:
                continue
            for entry in entries:
                if not (getattr(entry, "data", None)
                        and Path(entry.name).suffix.lower() == ".gmt"):
                    continue
                descriptors = gmt_semantic.read_gtr1_geometry(entry.data)
                if not descriptors:
                    continue
                indices = [i for item in descriptors for i in item["indices"]]
                if not indices or set(indices) != {0}:
                    continue
                geometry = gtr1_to_gmt.geometry_from_gtr1(entry.data)
                self.assertIsNotNone(geometry, entry.name)
                self.assertGreater(len(geometry[2]), 0, entry.name)
                checked += 1
                break
            if checked >= 3:
                break
        if checked == 0:
            self.skipTest("no degenerate-descriptor GTR1 mesh found")


if __name__ == "__main__":
    unittest.main()
