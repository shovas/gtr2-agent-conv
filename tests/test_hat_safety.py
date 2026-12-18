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

    def test_trk_mesh_target_flags_and_layered_sampler(self):
        flags = media_tool.trk_mesh_target_flags(
            "// comment MeshFile=Ignored.gmt HATTarget=True\n"
            "  MeshFile=Sub\\Road.GMT HATTarget=True CollTarget=True // c\n"
            "Instance=\n{\n  MeshFile=road.gmt HATTarget=False CollTarget=True\n"
            "  MeshFile=Background.gmt HATTarget=False CollTarget=False\n"
            "  MeshFile=NoFlags.gmt\n}\n")
        self.assertEqual(flags["road.gmt"]["hat_target"], True)
        self.assertEqual(flags["road.gmt"]["coll_target"], True)
        self.assertEqual(flags["road.gmt"]["instances"], 2)
        self.assertFalse(flags["background.gmt"]["hat_target"])
        self.assertFalse(flags["background.gmt"]["coll_target"])
        self.assertIsNone(flags["noflags.gmt"]["hat_target"])
        self.assertNotIn("ignored.gmt", flags)

        # Overlapping layers: highest priority wins even when background has
        # many more triangles; same-priority layers cluster by tolerance and
        # choose the largest cluster, then the lower near-surface tie.
        def flat(h, size=2.0):
            return ((-size, h, -size), (size, h, -size),
                    (-size, h, size)), ((-size, h, -size),
                                       (size, h, -size), (size, h, size))
        road_a, road_b = flat(5.0)
        bg_a, bg_b = flat(25.0)
        sampler = media_tool.TerrainSampler(
            [road_a, road_b, bg_a, bg_b], priorities=[2, 2, 0, 0],
            cluster_tolerance=2.0)
        self.assertEqual(sampler.hits(0.0, 0.0),
                         [(0, 25.0), (0, 25.0), (2, 5.0), (2, 5.0)])
        self.assertEqual(sampler.sample(0.0, 0.0), 5.0)
        # Equal-priority: 2 hits at 5 m beat 1 at 25 m; single each tie lower.
        s2 = media_tool.TerrainSampler(
            [road_a, road_b, bg_a], priorities=[1, 1, 1],
            cluster_tolerance=2.0)
        self.assertEqual(s2.sample(0.0, 0.0), 5.0)
        s3 = media_tool.TerrainSampler([road_a, bg_a], priorities=[1, 1],
                                       cluster_tolerance=2.0)
        self.assertEqual(s3.sample(0.0, 0.0), 5.0)
        # Tolerance boundary: 6.9 m joins 5 m (cluster median 5.95);
        # 7.1 m is a separate lower-priority-sized tie -> lower 5 m wins.
        near_a, _ = flat(6.9)
        far_a, _ = flat(7.1)
        self.assertAlmostEqual(media_tool.TerrainSampler(
            [road_a, near_a], cluster_tolerance=2.0).sample(0.0, 0.0),
            5.95, places=3)
        self.assertEqual(media_tool.TerrainSampler(
            [road_a, far_a], cluster_tolerance=2.0).sample(0.0, 0.0), 5.0)
        # Steep vertical + tiny projected sliver triangles are ignored.
        wall = ((-1.0, 0.0, -1.0), (-1.0, 20.0, -1.0),
                (1.0, 20.0, 1.0))
        sliver = ((0.0, 9.0, 0.0), (0.0001, 9.0, 0.0),
                  (0.0, 9.0, 0.0001))
        s4 = media_tool.TerrainSampler(
            [road_a, wall, sliver], cluster_tolerance=2.0,
            min_normal_up=0.5, min_projected_area=1e-4)
        self.assertEqual(s4.sample(0.0, 0.0), 5.0)
        # NaN records never leak into hits; priority length is validated.
        bad = ((float("nan"), 1.0, 0.0), (1.0, 1.0, 0.0),
               (0.0, 1.0, 1.0))
        self.assertIsNone(media_tool.TerrainSampler([bad]).sample(0.1, 0.1))
        with self.assertRaises(ValueError):
            media_tool.TerrainSampler([road_a], priorities=[1, 2])

    def test_layered_archive_overlay_donington_improves_aiw_and_generation(self):
        loc = CORPUS_ROOT / "GTR2Steam/GameData/Locations/Donington"
        arc = loc / "Donington.gtr"
        trk = loc / "4Donington.trk"
        aiw = loc / "4Donington.AIW"
        if not (arc.is_file() and trk.is_file() and aiw.is_file()):
            self.skipTest("GTR2 Donington corpus not present")
        tris, priorities, stats = media_tool.terrain_layers_from_archive(
            arc, trk=trk, min_normal_up=0.5, min_projected_area=1e-4)
        self.assertTrue(stats["trk_metadata"])
        self.assertFalse(stats["trk_filter_fallback"])
        self.assertGreater(stats["skipped_unreferenced_gmts"], 0)
        self.assertGreater(stats["skipped_background_gmts"], 0)
        self.assertGreater(stats["priority_counts"]["2"], 0)
        self.assertGreater(stats["priority_counts"]["1"], 0)
        self.assertLess(stats["triangles"], 100000)
        self.assertLess(len(priorities), 100000)
        # All three known overlap waypoints with background at +25 m now use
        # the HATTarget road layer (baseline raw max error can be >2 m).
        err = media_tool.terrain_sampler_aiw_error(
            tris, aiw, priorities=priorities, cluster_tolerance=2.0)
        self.assertEqual(err["hits"], err["waypoints"])
        self.assertLess(err["median_abs_error"], 0.2)
        self.assertLess(err["p90_abs_error"], 0.2)
        self.assertLess(err["max_abs_error"], 0.2)
        # Deterministic extraction order and priority list.
        tris2, priorities2, stats2 = media_tool.terrain_layers_from_archive(
            arc, trk=trk, min_normal_up=0.5, min_projected_area=1e-4)
        self.assertEqual(priorities, priorities2)
        self.assertEqual(tris, tris2)
        self.assertEqual(stats, stats2)
        # Bounded generation on the same-layout Donington template is
        # deterministic/valid/safe with layers + tolerance clustering.
        hat_path = (CORPUS_ROOT / "GTR2Steam/GameData/Locations/HAT_Dedicated"
                    / "4Donington.hat")
        if not hat_path.is_file():
            self.skipTest("GTR2 Donington HAT template not present")
        template = gzip_simbin_tool.decompress(str(hat_path))
        payload, gen = media_tool.generate_hat_from_mesh_triangles(
            template, tris, priorities=priorities, cluster_tolerance=2.0,
            max_samples=1200, max_triangles=2000)
        self.assertIsNotNone(payload)
        self.assertTrue(gen["generated"])
        self.assertTrue(gen["priorities_used"])
        self.assertEqual(media_tool.validate_hat(payload), [])
        self.assertEqual(hat_safety.hat_safety_problems(payload), [])
        payload2, _ = media_tool.generate_hat_from_mesh_triangles(
            template, tris, priorities=priorities, cluster_tolerance=2.0,
            max_samples=1200, max_triangles=2000)
        self.assertEqual(payload, payload2)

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
