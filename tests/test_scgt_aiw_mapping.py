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

    def test_generate_complete_aiw_experimental_structural(self):
        aiw = (
            "[Slot1]\nAVPos=(10.0, 1.0, -5.0)\nAVOrient=(0.0, 90.0, 0.0)\n"
            "AVPitPos=(20.0, 1.0, -10.0)\nAVPitOri=(0.0, 90.0, 0.0)\n\n"
            "[Slot2]\nAVPos=(12.0, 1.0, -5.0)\nAVOrient=(0.0, 90.0, 0.0)\n"
            "AVPitPos=(22.0, 1.0, -10.0)\nAVPitOri=(0.0, 90.0, 0.0)\n\n"
            "[Waypoint]\nnumber_waypoints=3\nlap_length=20.0\n"
            "wp_pos=(0,0,0)\nwp_ori=(0,0)\nwp_width=(1,2,3,4)\nwp_score=(-1,0,0,0)\n"
            "wp_opt=(0,0,0)\nwp_depth=x\nwp_ins=TRK1\nwp_ptrs=(2,1,-1,-2)\n"
            "wp_pos=(10,0,0)\nwp_ori=(0,0)\nwp_width=(1,2,3,4)\nwp_score=(-1,10,0,0)\n"
            "wp_opt=(0,0,0)\nwp_depth=x\nwp_ins=TRK1\nwp_ptrs=(0,2,-1,-2)\n"
            "wp_pos=(20,0,5)\nwp_ori=(0,0)\nwp_width=(1,2,3,4)\nwp_score=(-1,20,0,0)\n"
            "wp_opt=(0,0,0)\nwp_depth=x\nwp_ins=TRK1\nwp_ptrs=(1,0,-1,-2)\n")
        parsed = mapping.parse_old_scgt_aiw(aiw, "GEN.AIW")
        text, report = mapping.generate_complete_aiw(parsed, "GEN.AIW")
        self.assertEqual(report["status"], "experimental_syntactically_complete")
        self.assertIsNone(report["valid_gtr2_aiw_structural"])
        self.assertEqual(report["waypoints"], 3)
        self.assertEqual(report["grid_slots"], 2)
        self.assertEqual(report["pit_slots"], 2)
        self.assertIn("fabricated_fields", report)
        self.assertIn("not_fabricated_source_derived", report)
        self.assertIn("[Features]", text)
        self.assertIn("[GRID]", text)
        self.assertIn("[PITS]", text)
        self.assertIn("[TELEPORT]", text)
        self.assertIn("[Waypoint]", text)
        import simbin_text_tool as st
        aw = st.parse_aiw(text)
        self.assertEqual(len(aw.waypoints), 3)
        self.assertEqual(st.validate_aiw_waypoints(aw), [])
        self.assertEqual(st.validate_aiw_teleport(text), [])
        self.assertEqual(st.validate_aiw_grid_pits(text), [])
        self.assertEqual(st.validate_aiw_event(aw), [])
        self.assertEqual(st.validate_aiw_path_perp(aw), [])
        self.assertEqual(st.validate_aiw_pointers(aw), [])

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

    def test_expanded_target_aiw_helper_synthetic(self):
        from corpus_paths import CORPUS_ROOT
        aiw = (
            "[Features]\r\nstartinggrid=2\r\n"
            "[GRID]\r\nGridIndex=0\r\nPos=(0,0,0)\r\nOri=(0,0,0)\r\n"
            "[PITS]\r\nTeamIndex=0\r\nPitPos=(0,0,0)\r\nPitOri=(0,0,0)\r\n"
            "[Waypoint]\r\nnumber_waypoints=2\r\n"
            "sector_1_length=10.0\r\nsector_2_length=20.0\r\n"
            "wp_pos=(0,0,0)\r\nwp_perp=(0,0,-1)\r\n"
            "wp_width=(2,3,4,5)\r\nwp_dwidth=(4,5,3,3)\r\n"
            "wp_path=(0,0)\r\nwp_galpha=(0)\r\nwp_score=(0,5)\r\n"
            "wp_groove_lat=(0)\r\nwp_event=(1,0,0)\r\n"
            "wp_branchid=(0)\r\nwp_bitfields=(0)\r\nWP_PTRS=(0,1,0,0)\r\n"
            "wp_pos=(10,0,0)\r\nwp_perp=(0,0,1)\r\n"
            "wp_width=(2,3,4,5)\r\nwp_dwidth=(4,5,3,3)\r\n"
            "wp_path=(0,0)\r\nwp_galpha=(0)\r\nwp_score=(2,25)\r\n"
            "wp_groove_lat=(0)\r\nwp_event=(1,0,0)\r\n"
            "wp_branchid=(0)\r\nwp_bitfields=(0)\r\nWP_PTRS=(1,0,0,0)\r\n")
        import tempfile
        from pathlib import Path as _Path
        with tempfile.TemporaryDirectory(
                dir=__import__("os").environ.get("TMPDIR") or "/tmp") as td:
            p = _Path(td) / "TEST.AIW"
            p.write_text(aiw, encoding="latin-1")
            stats = mapping.analyze_target_aiw_files([p])
        self.assertEqual(stats["full_track_aiws"], 1)
        self.assertEqual(stats["waypoints"], 2)
        self.assertEqual(stats["required_fields_waypoint_counts"]["wp_event"], 2)
        self.assertEqual(stats["wp_width"]["far_left_ge_road_left"], 2)
        self.assertEqual(stats["wp_dwidth"]["d0_eq_w2"], 2)
        self.assertEqual(stats["wp_score"]["sector_formula_matches"], 2)
        self.assertEqual(stats["wp_score"]["sector_formula_total"], 2)
        self.assertEqual(stats["wp_perp_formula_check"]["waypoints_checked"], 2)
        scene = CORPUS_ROOT / "SportsCarGtUsa/dat/Scene.mas"
        if scene.is_file():
            old = mapping.analyze_old_scgt_width_score(scene)
            self.assertEqual(old["wp_width"]["total"], 13809)
            self.assertEqual(old["wp_width"]["far_left_ge_road_left"], 13809)
            self.assertEqual(old["wp_score"]["arity_distribution"], {"4": 13809})
            self.assertEqual(old["wp_score"]["field2_nonzero"], 0)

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



    def _make_old_aiw(self, n=6):
        # Simple straight-ish loop in XZ with width/slots.
        lines = ["[Waypoint]"]
        lines.append(f"number_waypoints={n}")
        lines.append("lap_length=100.0")
        coords = [(0.0,0.0,0.0),(10.0,0.0,0.0),(20.0,0.0,10.0),(10.0,0.0,20.0),(0.0,0.0,10.0),(-5.0,0.0,5.0)]
        coords = coords[:n]
        for i,(x,y,z) in enumerate(coords):
            nxt=(i+1)%n; prv=(i-1)%n
            lines.append(f"wp_pos=({x},{y},{z})")
            lines.append("wp_width=(5.0,5.0,6.0,6.0)")
            lines.append("wp_score=(0,0,0,0)")
            lines.append(f"wp_ptrs=({nxt},{nxt},{prv},{prv})")
        # slots
        for i in range(2):
            lines.append(f"[Slot{i:02d}]")
            lines.append(f"AVPos=({i*2.0},0.0,0.0)")
            lines.append(f"AVOrient=(0.0,90.0,0.0)")
            lines.append(f"AVPitPos=({i*2.0},0.0,5.0)")
            lines.append(f"AVPitOri=(0.0,90.0,0.0)")
        return "\n".join(lines) + "\n"

    def test_generate_complete_aiw_includes_validation(self):
        parsed = mapping.parse_old_scgt_aiw(self._make_old_aiw(), "TEST.AIW")
        text, report = mapping.generate_complete_aiw(parsed, "TEST.AIW")
        self.assertEqual(report["status"], "experimental_syntactically_complete")
        self.assertIn("validation", report)
        v = report["validation"]
        self.assertIn("ok", v)
        self.assertIn("problems", v)
        self.assertIn("checks", v)
        # structural validators should be clean for a simple generated AIW
        self.assertEqual(v["checks"].get("structural_problem_count"), 0, v["problems"])
        self.assertEqual(v["checks"].get("ptr_prev_mismatch"), 0)
        self.assertEqual(v["checks"].get("ptr_branch_oob"), 0)
        self.assertEqual(v["checks"].get("score_distance_nonmonotonic"), 0)
        self.assertEqual(v["checks"].get("perp_dot_bad"), 0)

    def test_validate_generated_aiw_detects_broken_ptrs_and_score(self):
        parsed = mapping.parse_old_scgt_aiw(self._make_old_aiw(), "TEST.AIW")
        text, _ = mapping.generate_complete_aiw(parsed, "TEST.AIW")
        # break prev pointer (wp0 should point prev to last index 5)
        self.assertIn("WP_PTRS=(5,1,-1,0)", text)
        bad = text.replace("WP_PTRS=(5,1,-1,0)", "WP_PTRS=(4,1,-1,0)", 1)
        v = mapping.validate_generated_aiw(bad)
        self.assertFalse(v["ok"])
        self.assertTrue(any("prev-link" in p for p in v["problems"]))
        # break score monotonicity by making a later distance smaller
        self.assertIn("wp_score=(1,24.142)", text)
        bad2 = text.replace("wp_score=(1,24.142)", "wp_score=(1,1.000)", 1)
        v2 = mapping.validate_generated_aiw(bad2)
        self.assertFalse(v2["ok"])
        self.assertTrue(any("non-monotonic" in p for p in v2["problems"]))

    def test_validate_generated_aiw_grid_pit_teleport_consistency(self):
        parsed = mapping.parse_old_scgt_aiw(self._make_old_aiw(), "TEST.AIW")
        text, _ = mapping.generate_complete_aiw(parsed, "TEST.AIW")
        # remove one TELEPORT entry to create mismatch (GRID stays intact)
        tele = text.split("[TELEPORT]\n", 1)[1].split("\n[PITS]", 1)[0]
        # remove the second GridIndex block
        blocks = tele.strip().split("GridIndex=")
        # blocks[0] is empty, blocks[1]= "0...", blocks[2]="1..."
        self.assertGreaterEqual(len(blocks), 3)
        bad_tele = "GridIndex=" + "GridIndex=".join([blocks[1]])  # keep only first
        bad = text.split("[TELEPORT]\n", 1)[0] + "[TELEPORT]\n" + bad_tele + "\n[PITS]" + text.split("\n[PITS]", 1)[1]
        v = mapping.validate_generated_aiw(bad)
        self.assertFalse(v["ok"])
        self.assertTrue(any("TELEPORT" in p or "GRID entries" in p for p in v["problems"]))

    def test_validate_generated_aiw_accepts_missing_waypoints_feature(self):
        parsed = mapping.parse_old_scgt_aiw(self._make_old_aiw(), "TEST.AIW")
        text, _ = mapping.generate_complete_aiw(parsed, "TEST.AIW")
        # generator does not emit Features waypoints=; validator must not fail on that
        self.assertNotIn("\nwaypoints=", text.lower())
        v = mapping.validate_generated_aiw(text)
        self.assertEqual(v["checks"].get("header_waypoints"), 0)
        self.assertTrue(v["ok"], v["problems"])

    def _make_branch_graph_aiw(self):
        # Main cycle 0 -> 1 -> 2 -> 0; branch 3 -> 4 hangs off wp1 via ptrs[2].
        # Source scores start at a non-minimum waypoint to exercise rotation.
        lines = ["[Waypoint]", "number_waypoints=5", "lap_length=100.0"]
        pos = [(0.0, 0.0, 0.0), (20.0, 0.0, 0.0), (20.0, 0.0, 20.0),
               (36.0, 0.0, 36.0), (44.0, 0.0, 44.0)]
        score = [100.0, 10.0, 50.0, 40.0, 50.0]
        ptrs = [(2, 1, -1, -2), (0, 2, 3, -2), (1, 0, -1, -2),
                (1, 4, -1, -2), (3, -1, -1, -2)]
        for i in range(5):
            x, y, z = pos[i]
            lines.append(f"wp_pos=({x},{y},{z})")
            lines.append("wp_width=(5.0,5.0,6.0,6.0)")
            lines.append(f"wp_score=(0,{score[i]},0,0)")
            a, b, c, d = ptrs[i]
            lines.append(f"wp_ptrs=({a},{b},{c},{d})")
        for i in range(2):
            lines.append(f"[Slot{i:02d}]")
            lines.append(f"AVPos=({i * 2.0},0.0,0.0)")
            lines.append("AVOrient=(0.0,90.0,0.0)")
            lines.append(f"AVPitPos=({i * 2.0},0.0,5.0)")
            lines.append("AVPitOri=(0.0,90.0,0.0)")
        return "\n".join(lines) + "\n"

    def test_main_cycle_only_and_source_lap_distance(self):
        parsed = mapping.parse_old_scgt_aiw(self._make_branch_graph_aiw(), "TEST.AIW")
        text, report = mapping.generate_complete_aiw(parsed, "TEST.AIW")
        self.assertEqual(report["main_cycle_status"], "closed")
        self.assertEqual(report["source_waypoints"], 5)
        self.assertEqual(report["main_cycle_waypoints"], 3)
        self.assertEqual(report["branch_nodes_skipped"], 2)
        self.assertTrue(report["rotation_applied"])
        self.assertEqual(report["lap_distance_source"], "source_wp_score")
        # Rotation starts at the smallest source distance (wp1 = 10.0).
        positions = [line for line in text.splitlines() if line.startswith("wp_pos=")]
        self.assertEqual(positions[0], "wp_pos=(20.0000,0.0000,0.0000)")
        scores = [line for line in text.splitlines() if line.startswith("wp_score=")]
        dists = [float(line.split(",")[1].rstrip(")")) for line in scores]
        self.assertEqual(dists, [10.0, 50.0, 100.0])
        # Branch nodes 3/4 are excluded.
        self.assertNotIn("wp_pos=(36.0000,0.0000,36.0000)", text)
        self.assertNotIn("wp_pos=(44.0000,0.0000,44.0000)", text)
        self.assertTrue(report["validation"]["ok"], report["validation"]["problems"])

    def test_validate_rejects_teleport(self):
        parsed = mapping.parse_old_scgt_aiw(self._make_old_aiw(), "TEST.AIW")
        text, _ = mapping.generate_complete_aiw(parsed, "TEST.AIW")
        bad = text.replace("wp_pos=(10.0000,0.0000,0.0000)",
                           "wp_pos=(500.0000,0.0000,0.0000)", 1)
        self.assertNotEqual(bad, text)
        v = mapping.validate_generated_aiw(bad)
        self.assertFalse(v["ok"])
        self.assertTrue(any("geometric continuity" in p for p in v["problems"]),
                        v["problems"])

    def test_validate_rejects_bad_dwidth_and_ptrs_c(self):
        parsed = mapping.parse_old_scgt_aiw(self._make_old_aiw(), "TEST.AIW")
        text, _ = mapping.generate_complete_aiw(parsed, "TEST.AIW")
        bad_dw = text.replace("wp_dwidth=(6.0000,6.0000,0.0000,0.0000)",
                              "wp_dwidth=(5.0000,5.0000,0.0000,0.0000)", 1)
        v = mapping.validate_generated_aiw(bad_dw)
        self.assertFalse(v["ok"])
        self.assertTrue(any("wp_dwidth" in p for p in v["problems"]), v["problems"])
        bad_c = text.replace("WP_PTRS=(5,1,-1,0)", "WP_PTRS=(5,1,1,0)", 1)
        v2 = mapping.validate_generated_aiw(bad_c)
        self.assertFalse(v2["ok"])
        self.assertTrue(any("WP_PTRS[2]" in p for p in v2["problems"]),
                        v2["problems"])

    def test_validate_rejects_bad_pits_garage_index(self):
        parsed = mapping.parse_old_scgt_aiw(self._make_old_aiw(), "TEST.AIW")
        text, _ = mapping.generate_complete_aiw(parsed, "TEST.AIW")
        bad = text.replace("GarPos=(2,", "GarPos=(9,", 1)
        self.assertNotEqual(bad, text)
        v = mapping.validate_generated_aiw(bad)
        self.assertFalse(v["ok"])
        self.assertTrue(any("garpos" in p.lower() for p in v["problems"]),
                        v["problems"])

    def test_real_scene_main_cycle_bulk_no_teleports(self):
        from corpus_paths import CORPUS_ROOT
        import mas_tool
        scene = CORPUS_ROOT / "SportsCarGtUsa/dat/Scene.mas"
        if not scene.is_file():
            self.skipTest("SportsCarGtUsa Scene.mas not present")
        _mt, entries = mas_tool.read_archive(scene)
        by_name = {e.name.lower(): e for e in entries}
        cycles = {}
        checked = 0
        for name, entry in sorted(by_name.items()):
            if not name.endswith(".aiw") or entry.data is None:
                continue
            parsed = mapping.parse_old_scgt_aiw(entry.data, entry.name)
            if not parsed.get("waypoints"):
                continue
            _text, report = mapping.generate_complete_aiw(parsed, entry.name)
            self.assertEqual(report["main_cycle_status"], "closed", name)
            self.assertGreater(report["main_cycle_waypoints"], 0, name)
            v = report["validation"]
            self.assertTrue(v["ok"], (name, v["problems"]))
            self.assertEqual(v["checks"].get("gap_over_50"), 0, name)
            self.assertEqual(v["checks"].get("dwidth_lt_width"), 0, name)
            self.assertEqual(v["checks"].get("ptr_main_c_not_minus1"), 0, name)
            cycles[name] = report["main_cycle_waypoints"]
            checked += 1
        self.assertGreaterEqual(checked, 27)
        # D/W pairs share topology and wp_score field0 sequences (2026-12-20).
        for a, b in [("atld.aiw", "atlw.aiw"), ("chtd.aiw", "chtw.aiw"),
                     ("sebd.aiw", "sebw.aiw"), ("octd.aiw", "octw.aiw"),
                     ("dnld.aiw", "dnlw.aiw")]:
            if a not in by_name or b not in by_name:
                continue
            pa = mapping.parse_old_scgt_aiw(by_name[a].data, a)
            pb = mapping.parse_old_scgt_aiw(by_name[b].data, b)
            self.assertEqual(len(pa["waypoints"]), len(pb["waypoints"]), (a, b))
            self.assertEqual(cycles[a], cycles[b], (a, b))
            self.assertEqual([w["score"][0] for w in pa["waypoints"]],
                             [w["score"][0] for w in pb["waypoints"]], (a, b))
            self.assertEqual([w["ptrs"][3] for w in pa["waypoints"]],
                             [w["ptrs"][3] for w in pb["waypoints"]], (a, b))

    def test_report_separates_documented_defaults_from_fabricated(self):
        parsed = mapping.parse_old_scgt_aiw(self._make_old_aiw(), "TEST.AIW")
        _text, report = mapping.generate_complete_aiw(parsed, "TEST.AIW")
        fabricated = report["fabricated_fields"]
        self.assertFalse(any(x.startswith("wp_dwidth") for x in fabricated), fabricated)
        self.assertFalse(any(x.startswith("WP_PTRS") for x in fabricated), fabricated)
        defaults = report["documented_defaults"]
        self.assertTrue(any(x.startswith("wp_event") for x in defaults), defaults)
        self.assertTrue(any(x.startswith("wp_path") for x in defaults), defaults)
        derived = report["not_fabricated_source_derived"]
        self.assertTrue(any("wp_dwidth" in x for x in derived), derived)
        self.assertTrue(any("main-cycle" in x for x in derived), derived)
        self.assertTrue(any("source wp_score" in x for x in derived), derived)

    def test_validate_accepts_teleport_superset_of_grid(self):
        parsed = mapping.parse_old_scgt_aiw(self._make_old_aiw(), "TEST.AIW")
        text, _ = mapping.generate_complete_aiw(parsed, "TEST.AIW")
        extra = ("GridIndex=2\nPos=(4.0000,0.0000,0.0000)\nOri=(0.0000,1.5708,0.0000)\n"
                 "GridIndex=3\nPos=(6.0000,0.0000,0.0000)\nOri=(0.0000,1.5708,0.0000)\n")
        bad = text.replace("\n[PITS]", "\n" + extra + "\n[PITS]", 1)
        self.assertNotEqual(bad, text)
        v = mapping.validate_generated_aiw(bad)
        # Stock GTR2 has GRID as a subset of a larger contiguous TELEPORT table.
        self.assertTrue(v["ok"], v["problems"])

    def test_validate_rejects_teleport_index_gap(self):
        parsed = mapping.parse_old_scgt_aiw(self._make_old_aiw(), "TEST.AIW")
        text, _ = mapping.generate_complete_aiw(parsed, "TEST.AIW")
        bad = text.replace("GridIndex=1\nPos=(2.0000,0.0000,0.0000)",
                           "GridIndex=5\nPos=(2.0000,0.0000,0.0000)", 1)
        self.assertNotEqual(bad, text)
        v = mapping.validate_generated_aiw(bad)
        self.assertFalse(v["ok"])
        self.assertTrue(any("TELEPORT" in p for p in v["problems"]), v["problems"])

    def test_validate_generated_aiw_garagespots_is_per_team(self):
        parsed = mapping.parse_old_scgt_aiw(self._make_old_aiw(), "TEST.AIW")
        text, _ = mapping.generate_complete_aiw(parsed, "TEST.AIW")
        # GarageSpots=3 is per-team count; PITS entries are per team (2 here)
        self.assertIn("garagespots=3", text.lower())
        v = mapping.validate_generated_aiw(text)
        self.assertTrue(v["ok"], v["problems"])
        self.assertEqual(v["checks"]["features"].get("garagespots"), 3)
        self.assertEqual(v["checks"]["section_counts"].get("pits"), 2)

    def test_cli_generate_complete_member_writes_aiw(self):
        import json, tempfile, os, io, contextlib
        import mas_tool
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            aiw_text = self._make_old_aiw()
            scene = td / "Scene.mas"
            mas_tool.write_archive(str(scene), [
                mas_tool.Entry(name="TEST.AIW", offset=0, size=len(aiw_text.encode('latin-1')),
                               zsize=len(aiw_text.encode('latin-1')), data=aiw_text.encode('latin-1'))
            ], mas_type=1)
            out = td / "out.aiw"
            report = td / "report.json"
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = mapping.main(["--scene-mas", str(scene), "--generate-complete-member", "TEST.AIW",
                                   "--generate-complete-out", str(out), "--report", str(report)])
            self.assertEqual(rc, 0)
            self.assertTrue(out.exists())
            text = out.read_text(encoding="latin-1")
            self.assertIn("[Waypoint]", text)
            rep = json.loads(report.read_text())
            gen = rep.get("generated_complete_aiw", {})
            self.assertEqual(gen.get("status"), "experimental_syntactically_complete")
            self.assertTrue(gen.get("validation", {}).get("ok"), gen.get("validation"))

    def test_cli_validate_aiw_file(self):
        import json, tempfile, io, contextlib
        from pathlib import Path
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            parsed = mapping.parse_old_scgt_aiw(self._make_old_aiw(), "TEST.AIW")
            text, _ = mapping.generate_complete_aiw(parsed, "TEST.AIW")
            good = td / "good.aiw"
            good.write_text(text, encoding="latin-1")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = mapping.main(["--validate-aiw-file", str(good)])
            self.assertEqual(rc, 0)
            result = json.loads(buf.getvalue())
            self.assertTrue(result["ok"])
            self.assertEqual(result["problem_count"], 0)

            bad = td / "bad.aiw"
            bad.write_text(text.replace("WP_PTRS=(5,1,-1,0)", "WP_PTRS=(4,1,-1,0)", 1), encoding="latin-1")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = mapping.main(["--validate-aiw-file", str(bad)])
            self.assertEqual(rc, 1)
            result = json.loads(buf.getvalue())
            self.assertFalse(result["ok"])
            self.assertTrue(any("prev-link" in p for p in result["problems"]))

    def test_generate_complete_aiw_sector_assignment_by_distance(self):
        parsed = mapping.parse_old_scgt_aiw(self._make_old_aiw(), "TEST.AIW")
        text, report = mapping.generate_complete_aiw(parsed, "TEST.AIW")
        # sector_1/2 are thirds of lap length; waypoint scores should follow distance.
        s1 = None
        s2 = None
        scores = []
        for line in text.splitlines():
            if line.startswith("sector_1_length="):
                s1 = float(line.split("=",1)[1])
            elif line.startswith("sector_2_length="):
                s2 = float(line.split("=",1)[1])
            elif line.startswith("wp_score="):
                inside = line[line.find("(")+1:line.find(")")]
                sec, dist = inside.split(",")
                scores.append((int(sec.strip()), float(dist.strip())))
        self.assertIsNotNone(s1)
        self.assertIsNotNone(s2)
        self.assertGreater(len(scores), 0)
        for sec, dist in scores:
            if dist < s1:
                self.assertEqual(sec, 0, (sec, dist, s1, s2))
            elif dist < s2:
                self.assertEqual(sec, 1, (sec, dist, s1, s2))
            else:
                self.assertEqual(sec, 2, (sec, dist, s1, s2))
        # ensure we actually get more than one sector in this sample
        self.assertGreaterEqual(len({sec for sec,_ in scores}), 2)

    def test_cli_bulk_validate_report(self):
        import json, tempfile, io, contextlib
        import mas_tool
        from pathlib import Path
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            aiw_text = self._make_old_aiw()
            terrain = "[TerrainData]\n"  # no waypoints
            scene = td / "Scene.mas"
            mas_tool.write_archive(str(scene), [
                mas_tool.Entry(name="TEST.AIW", offset=0, size=len(aiw_text.encode('latin-1')),
                               zsize=len(aiw_text.encode('latin-1')), data=aiw_text.encode('latin-1')),
                mas_tool.Entry(name="TERRAIND.AIW", offset=0, size=len(terrain.encode('latin-1')),
                               zsize=len(terrain.encode('latin-1')), data=terrain.encode('latin-1')),
            ], mas_type=1)
            out = td / "bulk.json"
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = mapping.main(["--scene-mas", str(scene), "--bulk-validate-report", str(out)])
            self.assertEqual(rc, 0)
            bulk = json.loads(out.read_text())
            self.assertEqual(bulk["summary"]["track_aiw_entries"], 1)
            self.assertEqual(bulk["summary"]["validated_ok"], 1)
            self.assertEqual(bulk["summary"]["validated_bad"], 0)
            self.assertEqual(bulk["summary"]["skipped_non_track"], 1)


if __name__ == "__main__":
    unittest.main()
