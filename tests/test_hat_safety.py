"""Quick-tier tests for HAT terrain-triangle safety metrics (N13)."""
import os
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import gzip_simbin_tool  # noqa: E402
import hat_safety  # noqa: E402
import media_tool  # noqa: E402


class HatSafetyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = (CORPUS_ROOT / "GTR2Steam/GameData/Locations/HAT_Dedicated"
                    / "3ANDERSTORP.hat")
        if not cls.path.is_file():
            raise unittest.SkipTest("GTR2 HAT corpus not present")
        cls.payload = gzip_simbin_tool.decompress(str(cls.path))

    def test_stock_hat_metrics_valid(self):
        metrics = hat_safety.leaf_triangle_metrics(self.payload)
        self.assertIsNotNone(metrics)
        self.assertGreater(metrics["leaves"], 100)
        self.assertEqual(metrics["non_finite_records"], 0)
        self.assertEqual(metrics["repeated_index_leaves"], 0)
        self.assertEqual(metrics["degenerate_leaves"], 0)
        self.assertEqual(
            hat_safety.hat_safety_problems(self.payload), [])
        # Stock HATs contain a small long/needle tail; report it rather than
        # failing default validation (ac2gtr2 notes are converter heuristics).
        self.assertIsInstance(metrics["needle_fraction"], float)
        self.assertGreaterEqual(metrics["edge_p99"], metrics["edge_p50"])

    def test_degenerate_triangle_detected(self):
        payload = bytearray(self.payload)
        marker = payload.find(b"generated\0")
        body = marker + 10
        parsed = media_tool.parse_hat_node_stream(bytes(payload))
        triple = media_tool.hat_leaf_record_indices(parsed)[0]
        a, b = triple[0], triple[1]
        # Copy record a's x,z onto record b -> zero-area/coincident triangle.
        x = struct.unpack_from("<f", payload, body + 48 + 16 * a)[0]
        z = struct.unpack_from("<f", payload, body + 48 + 16 * a + 12)[0]
        struct.pack_into("<f", payload, body + 48 + 16 * b, x)
        struct.pack_into("<f", payload, body + 48 + 16 * b + 12, z)
        metrics = hat_safety.leaf_triangle_metrics(bytes(payload))
        self.assertGreaterEqual(metrics["degenerate_leaves"], 1)
        problems = hat_safety.hat_safety_problems(bytes(payload))
        self.assertTrue(any("degenerate" in p for p in problems), problems)

    def test_adjacent_triangles_reject_collinear_and_degenerate(self):
        # A regular grid has many collinear triples; greedy triangulation must
        # skip them so generated HATs never contain zero-area leaves.
        samples = [(x * 10.0, 0.0, z * 10.0)
                   for z in range(5) for x in range(5)]
        tris = media_tool.hat_adjacent_triangles(
            samples, neighbors=6, edge_ratio=2.0, max_triangles=200)
        self.assertTrue(tris)
        for a, b, c in tris:
            self.assertEqual(len({a, b, c}), 3)
            pa, pb, pc = samples[a], samples[b], samples[c]
            area2 = abs((pb[0] - pa[0]) * (pc[2] - pa[2]) -
                        (pc[0] - pa[0]) * (pb[2] - pa[2]))
            self.assertGreater(area2, 1e-6, (a, b, c))

    def test_terrain_mesh_sampling_and_generation_limits(self):
        # Flat plane: height = 1 + 0.1*x + 0.2*z (two large triangles).
        def y(x, z):
            return 1.0 + 0.1 * x + 0.2 * z
        a, b, c, d = ((-2000, y(-2000, -2000), -2000),
                      (2000, y(2000, -2000), -2000),
                      (2000, y(2000, 2000), 2000),
                      (-2000, y(-2000, 2000), 2000))
        tris = [(a, b, c), (a, c, d)]
        sampler = media_tool.TerrainSampler(tris, cell_size=50.0)
        self.assertAlmostEqual(sampler.sample(10.0, 20.0), 6.0, places=3)
        self.assertAlmostEqual(
            sampler.sample(10.0, 20.0, selection="min"), 6.0, places=3)
        samples, stats = media_tool.hat_mesh_samples(
            self.payload, tris, selection="median", cell_size=50.0,
            max_samples=200)
        self.assertEqual(stats["considered_records"], 200)
        self.assertEqual(stats["hits"], stats["considered_records"])
        self.assertEqual(stats["missing"], 0)
        self.assertEqual(len(samples), stats["considered_records"])
        payload, gen_stats = media_tool.generate_hat_from_mesh_triangles(
            self.payload, tris, cell_size=50.0, max_samples=200,
            max_triangles=200)
        self.assertTrue(gen_stats["generated"])
        self.assertIsNotNone(payload)
        self.assertEqual(media_tool.validate_hat(payload), [])
        self.assertEqual(hat_safety.hat_safety_problems(payload), [])
        # Default mesh sampling density is the denser 4000-record budget
        # (Donington probe: 3604 samples/20,000 polygons, safety-clean).
        import inspect
        default = inspect.signature(
            media_tool.generate_hat_from_mesh_triangles).parameters[
            "max_samples"].default
        self.assertEqual(default, 4000)

    def test_mesh_terrain_validated_against_aiw_waypoints(self):
        def y(x, z):
            return 1.0 + 0.1 * x + 0.2 * z
        a, b, c, d = ((-2000, y(-2000, -2000), -2000),
                      (2000, y(2000, -2000), -2000),
                      (2000, y(2000, 2000), 2000),
                      (-2000, y(-2000, 2000), 2000))
        tris = [(a, b, c), (a, c, d)]
        aiw = (
            "//[[gMa1.000f (c)2004]]\r\n"
            "[Waypoint]\r\nwp_pos=(10,6,20)\r\n\r\n"
            "[Waypoint]\r\nwp_pos=(-10,6,30)\r\n\r\n"
            "[Waypoint]\r\nwp_pos=(50,2,-20)\r\n")
        stats = media_tool.terrain_sampler_aiw_error(
            tris, aiw, cell_size=50.0)
        self.assertEqual(stats["waypoints"], 3)
        self.assertEqual(stats["hits"], 3)
        self.assertEqual(stats["missing"], 0)
        self.assertLess(stats["median_abs_error"], 1e-3)
        self.assertLess(stats["p90_abs_error"], 1e-3)
        self.assertLess(stats["max_abs_error"], 1e-3)
        # A point outside the mesh is reported as missing, not zero-filled.
        outside = aiw + "[Waypoint]\r\nwp_pos=(3000,1,0)\r\n"
        stats = media_tool.terrain_sampler_aiw_error(
            tris, outside, cell_size=50.0)
        self.assertEqual((stats["waypoints"], stats["hits"],
                          stats["missing"]), (4, 3, 1))

    def test_mesh_terrain_matches_donington_aiw(self):
        arc = (CORPUS_ROOT / "GTR2Steam/GameData/Locations/Donington"
               / "Donington.gtr")
        aiw = (CORPUS_ROOT / "GTR2Steam/GameData/Locations/Donington"
               / "4Donington.AIW")
        if not (arc.is_file() and aiw.is_file()):
            self.skipTest("GTR2 Donington corpus not present")
        tris, _stats = media_tool.terrain_triangles_from_archive(arc)
        stats = media_tool.terrain_sampler_aiw_error(tris, aiw)
        self.assertGreater(stats["waypoints"], 900)
        self.assertEqual(stats["missing"], 0)
        self.assertLess(stats["median_abs_error"], 0.2)
        self.assertLess(stats["p90_abs_error"], 0.2)
        self.assertLess(stats["max_abs_error"], 3.0)

    def test_terrain_triangles_from_gmt(self):
        import mas_tool
        arc = (CORPUS_ROOT / "GTR2Steam/GameData/Locations/Donington"
               / "Donington.gtr")
        if not arc.is_file():
            self.skipTest("GTR2 Donington archive not present")
        _mt, entries = mas_tool.read_archive(arc)
        tris = []
        for entry in entries[:10]:
            if not entry.name.lower().endswith(".gmt"):
                continue
            tris = media_tool.terrain_triangles_from_gmt(
                entry.data, entry.name)
            if tris:
                break
        self.assertTrue(tris)
        self.assertEqual(len(tris[0]), 3)
        self.assertEqual(len(tris[0][0]), 3)
        # Prefix filter rejects non-surface materials.
        self.assertEqual(media_tool.terrain_triangles_from_gmt(
            entries[0].data, entries[0].name, surface_prefixes=("ROAD",)), [])

    def test_optional_thresholds_enforced(self):
        # With thresholds sufficiently large, stock data passes; tiny limits
        # trigger the explicit edge/needle checks.
        metrics = hat_safety.leaf_triangle_metrics(self.payload)
        self.assertEqual(
            hat_safety.hat_safety_problems(
                self.payload, max_edge=max(metrics["max_span"] + 1.0, 200.0),
                max_needle_fraction=1.0), [])
        self.assertTrue(hat_safety.hat_safety_problems(
            self.payload, max_edge=0.1))
        self.assertTrue(hat_safety.hat_safety_problems(
            self.payload, max_needle_fraction=-0.1))


if __name__ == "__main__":
    unittest.main()
