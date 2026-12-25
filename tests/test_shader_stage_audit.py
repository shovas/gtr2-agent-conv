"""Regression tests for cross-corpus GTR2 shader-stage capacity & sequence invariant."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from corpus_paths import CORPUS_ROOT  # noqa: E402
import gmt_format  # noqa: E402
import gmt_layout  # noqa: E402
import gsc_stage_compat  # noqa: E402
import raceroom_to_gtr2  # noqa: E402
import shader_stage_audit as ssa  # noqa: E402


class ShaderStageAuditTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        gfx = ssa.default_gfx_gtr_path()
        cls.shaders = ssa.parse_gfx_shaders(gfx) if gfx is not None else None

    def test_parse_gfx_shaders_stock_115(self):
        """Stock GTR2 gfx.gtr defines 115 active ShaderName entries, max cap 6."""
        if self.shaders is None:
            self.skipTest("stock GTR2 gfx.gtr corpus not present")
        self.assertEqual(len(self.shaders), 115)
        self.assertEqual(
            max(s["pass0_stage_count"] for s in self.shaders.values()), 6)
        bump = self.shaders["L2BUMPSPECMAPT0"]
        self.assertEqual(bump["pass0_stage_count"], 5)
        self.assertEqual(
            bump["pass0_roles"],
            ["DiffuseMap", "SpecularMap", "BumpMap", "Math", "Math"])
        spec = self.shaders["L2SPECULARMAPT0"]
        self.assertEqual(spec["pass0_stage_count"], 4)
        self.assertEqual(
            spec["pass0_roles"],
            ["DiffuseMap", "SpecularMap", "Math", "Math"])
        # 2-argument StageState=(0, DiffuseMap) must parse cleanly (not 0!).
        nolight = self.shaders["L1NOLIGHTINGT0"]
        self.assertEqual(nolight["pass0_stage_count"], 1)
        self.assertEqual(nolight["pass0_roles"], ["DiffuseMap"])

    def test_stock_gtr2_controls_zero_over_capacity(self):
        """Stock GTR2 Anderstorp/Barcelona/Monza have 0 over-capacity and 0 undefined shaders."""
        if self.shaders is None:
            self.skipTest("stock GTR2 gfx.gtr corpus not present")
        loc_root = CORPUS_ROOT / "GTR2Steam" / "GameData" / "Locations"
        for rel in ("Anderstorp/Anderstorp.gtr",
                    "Barcelona/Barcelona.gtr",
                    "Monza/Monza.gtr"):
            p = loc_root / rel
            if not p.is_file():
                self.skipTest(f"missing stock archive {rel}")
            rep = ssa.audit_package_shader_stages(p, shaders=self.shaders)
            self.assertGreater(rep["materials_scanned"], 1000, rel)
            self.assertEqual(
                rep["over_capacity_known"]["dx9_active_count"], 0, rel)
            self.assertEqual(
                rep["over_capacity_known"]["lower_level_count"], 0, rel)
            self.assertEqual(
                rep["over_capacity_known"]["bounds_overflow_count"], 0, rel)
            self.assertEqual(
                rep["undefined_target_shaders"]["occurrence_count"], 0, rel)
            self.assertTrue(rep["capacity_invariant_clean"], rel)

    def test_cascade_models_gtr2_dx9_to_dx8_fallback(self):
        """Unknown L2 shader cascades cleanly to defined L1; sentinels skip cleanly."""
        if self.shaders is None:
            self.skipTest("stock GTR2 gfx.gtr corpus not present")
        # TERRAINV2E (unknown L2, t3_count=7) -> cascades to L1DIFFUSET0 (cap=1, t2_count=1).
        sel = ssa.resolve_selected_shader(
            ("L0DIFFUSET0", "L1DIFFUSET0", "TERRAINV2E"),
            [(0, 1), (1, 1), (2, 7)],
            tex_count=9,
            shaders=self.shaders,
            dx_level=2,
        )
        self.assertEqual(sel["selected_level"], 1)
        self.assertEqual(sel["selected_shader_upper"], "L1DIFFUSET0")
        self.assertFalse(sel["over_capacity"])
        self.assertEqual(len(sel["skipped_unknown"]), 1)

        # All unknown/sentinel -> falls back to L0DIFFUSET0 (0, 1).
        sel_fb = ssa.resolve_selected_shader(
            ("L0NOLIGHTING", "L1USEVERTEXONLY", "L2USEVERTEXPIXEL"),
            [(0, 0), (0, 0), (0, 0)],
            tex_count=1,
            shaders=self.shaders,
            dx_level=2,
        )
        self.assertTrue(sel_fb["fallback"])
        self.assertEqual(sel_fb["selected_shader_upper"], "L0DIFFUSET0")
        self.assertFalse(sel_fb["over_capacity"])

        # Known L2 shader with t3_count=6 > cap=5 -> over_capacity=True!
        sel_over = ssa.resolve_selected_shader(
            ("L0DIFFUSET0", "L1BUMPSPECMAPT0", "L2BUMPSPECMAPT0"),
            [(0, 1), (1, 4), (5, 6)],
            tex_count=11,
            shaders=self.shaders,
            dx_level=2,
        )
        self.assertEqual(sel_over["selected_level"], 2)
        self.assertTrue(sel_over["over_capacity"])

    def test_imola_rmbl01_clamp_and_refusal_paths(self):
        """Imola RMBL01.gmt: raw naive rename violates cap+seq; safe clamp passes; bad slot refused."""
        if self.shaders is None:
            self.skipTest("stock GTR2 gfx.gtr corpus not present")
        src = (CORPUS_ROOT / "RaceRoomTheGame2" / "GameData" / "Locations"
               / "Imola_2008" / "Models" / "RMBL01.gmt")
        if not src.is_file():
            self.skipTest("RaceRoom2 Imola RMBL01.gmt corpus not present")
        dec = raceroom_to_gtr2.decrypt_gmt(src.read_bytes())
        self.assertIsNotNone(dec)

        # 1. Raw source (unremapped): L2BUMPSPECMAPT0SHADOW is undefined (not over-cap).
        raw_audit = ssa.audit_gmt_shader_stages(dec, "RMBL01.gmt", shaders=self.shaders)
        self.assertEqual(len(raw_audit["over_capacity_dx9"]), 0)
        self.assertTrue(any(
            u["shader"].upper() == "L2BUMPSPECMAPT0SHADOW"
            for u in raw_audit["undefined_shaders"]))

        # 2. Simulate buggy naive rename without clamp: must trip BOTH over_capacity_dx9 AND sequence mismatch!
        obj_off = struct.unpack_from("<I", dec, 0)[0]
        tail = dec[obj_off:]
        _h0, _h1, count = struct.unpack_from("<HHI", tail, 0)
        starts = gmt_format._find_material_starts(tail, count)
        parsed = gmt_format.parse_gmt("RMBL01.gmt", dec)
        naive = bytearray(dec)
        target_pair = None
        for mat, st in zip(parsed.materials, starts):
            for stage in mat.stages:
                if stage.name.upper() == "L2BUMPSPECMAPT0SHADOW":
                    off = (obj_off + st + gmt_format.MATERIAL_SHADER_OFF
                           + stage.index * gmt_format.MATERIAL_SHADER_STRIDE)
                    b = b"L2BUMPSPECMAPT0"
                    naive[off:off + 64] = b + b"\0" * (64 - len(b))
                    if target_pair is None:
                        target_pair = (mat, st)
        self.assertIsNotNone(target_pair)
        naive_audit = ssa.audit_gmt_shader_stages(
            bytes(naive), "RMBL01_naive.gmt", shaders=self.shaders)
        self.assertGreater(len(naive_audit["over_capacity_dx9"]), 0)
        self.assertGreater(len(naive_audit["sequence_mismatches"]), 0)
        self.assertFalse(naive_audit["dx9_safe"])

        # 3. Proven safe remap + clamp + slot 3/5 swap: 0 over-capacity, 0 sequence mismatches!
        clamped, changes = raceroom_to_gtr2.apply_stage_name_remaps(dec)
        self.assertTrue(changes)
        self.assertTrue(any("6->5" in c["rationale"] for c in changes))
        clamped_audit = ssa.audit_gmt_shader_stages(
            clamped, "RMBL01_clamped.gmt", shaders=self.shaders)
        self.assertEqual(len(clamped_audit["over_capacity_dx9"]), 0)
        self.assertEqual(len(clamped_audit["over_capacity_lower"]), 0)
        self.assertEqual(len(clamped_audit["sequence_mismatches"]), 0)
        self.assertTrue(clamped_audit["dx9_safe"])

        # 4. Refusal path: if trailing slot t3_start+5 is NOT MATH, apply_stage_name_remaps
        #    MUST REFUSE the rename rather than producing an over-capacity material!
        mat0, st0 = target_pair
        t3_off = obj_off + st0 + gmt_layout.MAT_T3_OFF
        t3_start, t3_count = struct.unpack_from("<II", dec, t3_off)
        self.assertEqual(t3_count, 6)
        recs = gmt_format.material_texture_records(mat0)
        rec5 = recs[t3_start + 5]
        mutated = bytearray(dec)
        off5 = obj_off + st0 + rec5["field_offset"]
        fake = b"NOT_MATH.DDS"
        mutated[off5:off5 + 64] = fake + b"\0" * (64 - len(fake))
        refused_out, refused_changes = raceroom_to_gtr2.apply_stage_name_remaps(
            bytes(mutated))
        self.assertFalse(any(c["material"] == mat0.name for c in refused_changes))
        # Must remain DX9-safe (still L2BUMPSPECMAPT0SHADOW, NOT over-cap L2BUMPSPECMAPT0!)
        refused_audit = ssa.audit_gmt_shader_stages(
            refused_out, "RMBL01_refused.gmt", shaders=self.shaders)
        self.assertEqual(len(refused_audit["over_capacity_dx9"]), 0)

    def test_formula_truck_unmappable_classification_complete(self):
        """Every UNMAPPABLE_STAGE_NAMES entry has an explicit disposition in shader_stage_audit."""
        for name in gsc_stage_compat.UNMAPPABLE_STAGE_NAMES:
            self.assertIn(name, ssa.FORMULA_TRUCK_RESIDUAL_CLASSIFICATION)
            entry = ssa.FORMULA_TRUCK_RESIDUAL_CLASSIFICATION[name]
            self.assertIn(entry["disposition"], {
                "demonstrated_semantic_remap",
                "compatible_higher_capacity_shader",
                "unsupported_safe_l1_cascade",
                "unsupported_safe_l0_cascade",
                "unsupported_non_trk_sky",
            })
            self.assertTrue(entry.get("rationale"))


if __name__ == "__main__":
    unittest.main()
