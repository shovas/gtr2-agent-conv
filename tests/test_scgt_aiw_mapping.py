"""Quick-tier tests for old-schema SCGT AIW parser and mapping plan (N32)."""
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import scgt_aiw_mapping as mapping  # noqa: E402


SYNTHETIC_AIW = (
    "[Slot00]\r\nAVPos=(1,2,3)\r\nAVOrient=(0,90,0)\r\n"
    "AVPitPos=(4,5,6)\r\nAVPitOri=(0,89,0)\r\n\r\n"
    "[Slot01]\r\nAVPos=(7,8,9)\r\nAVOrient=(0,91,0)\r\n\r\n"
    "[Waypoint]\r\nnumber_waypoints=2\r\nlap_length=100.0\r\n"
    "wp_pos=(0,0,0)\r\nwp_ori=(0,0.1)\r\nwp_width=(1,2,3,4)\r\n"
    "wp_score=(-1,10.0,0,5)\r\nwp_opt=(0,-1,0.5)\r\nwp_depth=00\r\n"
    "wp_ins=TRK01\r\nwp_ptrs=(1,1,-1,-2)\r\n"
    "wp_pos=(10,0,0)\r\nwp_ori=(0,0.2)\r\nwp_width=(2,3,4,5)\r\n"
    "wp_score=(0,20.0,0,0)\r\nwp_opt=(0,-1,0.5)\r\nwp_depth=01\r\n"
    "wp_ins=TRK02\r\nwp_ptrs=(0,0,-1,-2)\r\n")


class ScgtAiwMappingTest(unittest.TestCase):
    def test_parse_old_aiw_and_mapping_plan(self):
        parsed = mapping.parse_old_scgt_aiw(SYNTHETIC_AIW, "TEST.AIW")
        self.assertTrue(parsed["has_waypoint_section"])
        self.assertEqual(parsed["slot_count"], 2)
        self.assertEqual(parsed["declared_waypoints"], 2)
        self.assertEqual(parsed["waypoint_count"], 2)
        self.assertTrue(parsed["waypoint_count_matches"])
        self.assertEqual(parsed["pointer_problems"], 0)
        self.assertEqual(parsed["slots"][0]["AVPos"], (1.0, 2.0, 3.0))
        self.assertEqual(parsed["slots"][0]["AVPitOri"], (0.0, 89.0, 0.0))
        self.assertTrue(parsed["slots"][0]["complete"])
        self.assertFalse(parsed["slots"][1]["complete"])
        self.assertEqual(parsed["waypoints"][0]["score"],
                         (-1.0, 10.0, 0.0, 5.0))
        self.assertEqual(parsed["waypoints"][0]["ptrs"], (1, 1, -1, -2))
        self.assertEqual(parsed["waypoints"][0]["ins"], "TRK01")
        plan = mapping.mapping_plan(parsed)
        self.assertFalse(plan["ready_for_full_aiw"])
        self.assertEqual(plan["waypoint_fields"]["wp_pos"]["status"],
                         "direct")
        self.assertEqual(plan["waypoint_fields"]["wp_width"]["status"],
                         "direct")
        self.assertEqual(plan["waypoint_fields"]["wp_perp"]["status"],
                         "derived")
        self.assertIn("wp_ptrs[0:2]", plan["waypoint_fields"]["wp_perp"]["requires"])
        self.assertEqual(plan["waypoint_fields"]["wp_ptrs"]["status"],
                         "partial")
        self.assertEqual(plan["waypoint_fields"]["wp_score"]["status"],
                         "partial")
        self.assertEqual(plan["waypoint_fields"]["wp_dwidth"]["status"],
                         "blocked")
        self.assertEqual(plan["waypoint_fields"]["wp_ori"]["status"],
                         "source_only")
        grid = plan["sections"]["GRID"]
        self.assertEqual(grid["status"], "schema_candidate")
        self.assertEqual(grid["slot_record_counts"]["indexed_slot_records"], 2)
        self.assertEqual(grid["slot_record_counts"]["grid_slot_records"], 2)
        self.assertEqual(grid["slot_record_counts"]["pit_slot_records"], 1)
        self.assertEqual(grid["slot_record_counts"]["complete_both_records"], 1)
        self.assertEqual(grid["slot_record_counts"]["grid_only_records"], 1)
        pits = plan["sections"]["PITS"]
        self.assertEqual(pits["status"], "partial")
        self.assertIn("GarPos", pits["missing_required"])
        self.assertEqual(plan["sections"]["TELEPORT"]["status"], "blocked")
        self.assertEqual(plan["sections"]["Features"]["status"], "blocked")
        self.assertTrue(plan["blockers"])
        decisions = {d["area"]: d for d in plan["decision_report"]}
        self.assertEqual(decisions["GRID"]["decision"],
                         "schema_candidate_opt_in_only")
        self.assertFalse(decisions["GRID"]["emit_ready"])
        self.assertEqual(decisions["GRID"]["source_count"], 2)
        self.assertEqual(decisions["PITS"]["decision"],
                         "blocked_incomplete_records")
        self.assertIn("GarPos", decisions["PITS"]["missing_required"])
        self.assertEqual(decisions["TELEPORT"]["decision"],
                         "blocked_unproven_source")
        self.assertEqual(decisions["wp_pos/wp_width"]["decision"],
                         "direct_map_ready")
        self.assertTrue(decisions["wp_pos/wp_width"]["emit_ready"])
        self.assertEqual(decisions["wp_perp"]["decision"],
                         "derived_ready_with_pointer_check")
        self.assertEqual(decisions["wp_score"]["decision"],
                         "partial_blocked_checkpoint")
        self.assertEqual(
            decisions["missing_required_waypoint_fields"]["decision"],
            "blocked_no_fabrication")

    def test_partial_aiw_draft_emit_ready_and_blockers(self):
        aiw = (
            "[Waypoint]\r\nnumber_waypoints=3\r\nlap_length=20.0\r\n"
            "wp_pos=(0,0,0)\r\nwp_width=(1,2,3,4)\r\nwp_score=(0,0,0,0)\r\n"
            "wp_ptrs=(2,1,-1,-2)\r\n"
            "wp_pos=(10,0,0)\r\nwp_width=(1,2,3,4)\r\nwp_score=(0,10,0,0)\r\n"
            "wp_ptrs=(0,2,-1,-2)\r\n"
            "wp_pos=(20,0,0)\r\nwp_width=(1,2,3,4)\r\nwp_score=(0,20,0,0)\r\n"
            "wp_ptrs=(1,0,-1,-2)\r\n")
        parsed = mapping.parse_old_scgt_aiw(aiw, "DRAFT.AIW")
        text, report = mapping.partial_aiw_draft(parsed, "DRAFT.AIW")
        self.assertIn("DRAFT ONLY", text)
        self.assertIn("NOT A VALID GTR2 AIW", text)
        self.assertEqual(report["status"], "partial_draft_emit_ready_only")
        self.assertFalse(report["valid_gtr2_aiw"])
        self.assertEqual(report["emitted"]["wp_pos"], 3)
        self.assertEqual(report["emitted"]["wp_width"], 3)
        self.assertEqual(report["emitted"]["wp_perp"], 3)
        self.assertEqual(report["blocked"]["wp_perp_no_valid_tangent"], 0)
        self.assertEqual(report["blocked"]["wp_score"], 3)
        self.assertEqual(report["blocked"]["wp_dwidth"], 3)
        self.assertEqual(report["omitted_sections"],
                         ["GRID", "PITS", "TELEPORT", "Features"])
        self.assertIn("wp_perp=(0.0000,0.0000,-1.0000)", text)
        self.assertNotIn("\nwp_score=", text)
        self.assertTrue(report["blockers"])
        decisions = {d["area"]: d for d in report["decision_report"]}
        self.assertFalse(decisions["PITS"]["emit_ready"])
        # Zero-tangent pointers yield blocked wp_perp lines, never fabricated perps.
        bad = aiw.replace("wp_ptrs=(2,1,-1,-2)", "wp_ptrs=(0,0,-1,-2)")
        parsed_bad = mapping.parse_old_scgt_aiw(bad, "BAD.AIW")
        text_bad, report_bad = mapping.partial_aiw_draft(parsed_bad)
        self.assertGreaterEqual(
            report_bad["blocked"]["wp_perp_no_valid_tangent"], 1)
        self.assertIn("blocked wp_perp", text_bad)

    def test_pointer_and_declared_mismatch_reported(self):
        bad = SYNTHETIC_AIW.replace(
            "number_waypoints=2", "number_waypoints=3").replace(
            "wp_ptrs=(0,0,-1,-2)", "wp_ptrs=(99,0,-1,-2)")
        parsed = mapping.parse_old_scgt_aiw(bad, "BAD.AIW")
        self.assertFalse(parsed["waypoint_count_matches"])
        self.assertGreaterEqual(parsed["pointer_problems"], 1)
        self.assertGreaterEqual(mapping._slot_mapping_counts(
            parsed["slots"])["grid_only_records"], 1)
        plan = mapping.mapping_plan()
        self.assertFalse(plan["ready_for_full_aiw"])
        self.assertEqual(plan["sections"]["GRID"]["status"],
                         "schema_candidate")

    def test_real_scene_mas_aiw_inventory(self):
        from corpus_paths import CORPUS_ROOT
        scene_mas = CORPUS_ROOT / "SportsCarGtUsa/dat/Scene.mas"
        if not scene_mas.is_file():
            self.skipTest("SportsCarGtUsa Scene.mas not present")
        rep = mapping.inventory_scene_aiw_mapping(scene_mas)
        summary = rep["summary"]
        self.assertEqual(summary["aiw_members"], 29)
        self.assertEqual(summary["track_aiw_files"], 27)
        self.assertEqual(summary["terrain_or_config_files"], 2)
        self.assertEqual(summary["total_slots"], 620)
        self.assertEqual(summary["total_waypoints"], 13809)
        self.assertTrue(summary["all_declared_counts_match"])
        self.assertEqual(summary["pointer_problems"], 0)
        self.assertEqual(summary["slot_count_distribution"],
                         {"16": 12, "18": 2, "26": 4, "32": 9})
        self.assertEqual(summary["grid_slot_records"], 576)
        self.assertEqual(summary["pit_slot_records"], 599)
        self.assertEqual(summary["complete_both_slot_records"], 555)
        self.assertEqual(summary["grid_only_slot_records"], 21)
        self.assertEqual(summary["pit_only_slot_records"], 44)
        self.assertEqual(summary["files_with_slot_sections"], 27)
        self.assertEqual(summary["score_field_count_distribution"], {"4": 27})
        for field in ("wp_pos", "wp_width", "wp_score", "wp_ptrs",
                      "wp_ori", "wp_opt", "wp_depth", "wp_ins"):
            self.assertEqual(summary["waypoint_field_presence"].get(field), 27)
        plan = rep["mapping_plan"]
        self.assertFalse(plan["ready_for_full_aiw"])
        self.assertEqual(plan["sections"]["GRID"]["slot_record_counts"]
                         ["grid_slot_records"], 576)
        self.assertEqual(plan["sections"]["PITS"]["slot_record_counts"]
                         ["pit_slot_records"], 599)
        self.assertEqual(plan["sections"]["TELEPORT"]["status"], "blocked")

    def test_stock_gtr2_target_evidence_real_corpus(self):
        from corpus_paths import CORPUS_ROOT
        root = CORPUS_ROOT / "GTR2Steam/GameData/Locations"
        files = list(root.rglob("*.AIW")) + list(root.rglob("*.aiw"))
        if not files:
            self.skipTest("GTR2 AIW corpus not present")
        ev = mapping.stock_gtr2_target_evidence(root)
        self.assertGreaterEqual(ev["files_checked"], 30)
        gt = ev["grid_teleport"]
        self.assertEqual(gt["grid_index_subset_of_teleport_files"],
                         ev["files_checked"])
        self.assertEqual(gt["teleport_contiguous_0_to_103_files"],
                         ev["files_checked"])
        self.assertGreater(gt["grid_has_index_103_files"], 0)
        self.assertEqual(gt["same_index_position_equal_files"], 0)
        self.assertGreater(gt["same_index_nearest_median_distance_m"], 10)
        self.assertGreater(ev["pits"]["files_with_pits"], 30)
        self.assertIn("GarPos:4", ev["pits"]["pit_fields_arity"])
        self.assertIn("PitPos:3", ev["pits"]["pit_fields_arity"])
        self.assertGreater(
            ev["pits"]["garage_to_pit_ratio_distribution"].get("3", 0), 0)
        comments = ev["waypoint_fields"]["inline_comments"]
        self.assertTrue(any("road left" in s for s in
                            comments.get("wp_width", {})))
        self.assertTrue(any("collision left" in s for s in
                            comments.get("wp_dwidth", {})))
        self.assertTrue(any("dry line" in s for s in
                            comments.get("wp_path", {})))
        self.assertTrue(any("sector" in s for s in
                            comments.get("wp_score", {})))
        self.assertTrue(ev["conclusions"])

    def test_perp_formula_matches_stock_gtr2_aiw(self):
        from corpus_paths import CORPUS_ROOT
        import simbin_text_tool as stt
        root = CORPUS_ROOT / "GTR2Steam/GameData/Locations"
        files = sorted(list(root.rglob("*.AIW")) + list(root.rglob("*.aiw")))
        if not files:
            self.skipTest("GTR2 AIW corpus not present")
        errors = []
        for file_path in files[:1]:
            aiw = stt.parse_aiw(file_path.read_text(
                encoding="latin-1", errors="replace"))
            for wp in aiw.waypoints:
                if (wp.wp_class() != 0 or not wp.pos or not wp.perp
                        or wp.ptrs is None):
                    continue
                if not (0 <= wp.ptrs[0] < len(aiw.waypoints)
                        and 0 <= wp.ptrs[1] < len(aiw.waypoints)):
                    continue
                prv = aiw.waypoints[wp.ptrs[0]]
                nxt = aiw.waypoints[wp.ptrs[1]]
                if not prv.pos or not nxt.pos:
                    continue
                dx = nxt.pos[0] - prv.pos[0]
                dz = nxt.pos[2] - prv.pos[2]
                norm = math.hypot(dx, dz)
                if norm < 1e-9:
                    continue
                errors.append(math.hypot(
                    wp.perp[0] - dz / norm, wp.perp[2] + dx / norm))
                if len(errors) >= 400:
                    break
        self.assertGreater(len(errors), 100)
        errors.sort()
        self.assertLess(errors[len(errors) // 2], 0.002)
        self.assertLess(errors[int(0.99 * len(errors))], 0.02)


if __name__ == "__main__":
    unittest.main()
