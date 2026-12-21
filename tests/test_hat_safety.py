"""Quick-tier tests for HAT terrain-triangle safety metrics (N13)."""
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import math

import gzip_simbin_tool  # noqa: E402
import hat_safety  # noqa: E402
import mas_tool  # noqa: E402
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

    def test_adjacent_triangles_g110_needle_reproducer(self):
        # 2026-12-18: the edge-ratio limit cannot reject a candidate whose third edge
        # is within 2R by triangle inequality; this is a documented limitation,
        # not a claim of runtime cause.
        points = [(0, 0, 0), (100, 0, 0), (-100, 0, 1)]
        for ratio in (2.0, 1.5):
            tris = media_tool.hat_adjacent_triangles(points, edge_ratio=ratio)
            self.assertEqual(tris, [(0, 1, 2)])
            pa, pb, pc = [points[i] for i in tris[0]]
            edges = [math.dist((pa[0], pa[2]), (pb[0], pb[2])),
                     math.dist((pb[0], pb[2]), (pc[0], pc[2])),
                     math.dist((pc[0], pc[2]), (pa[0], pa[2]))]
            span = max(edges)
            area2 = abs((pb[0]-pa[0])*(pc[2]-pa[2]) - (pc[0]-pa[0])*(pb[2]-pa[2]))
            width = area2 / span
            self.assertGreater(span, 150.0)
            self.assertLess(width, 10.0)  # needle by hat_safety heuristic

    def test_adjacent_triangles_quality_rank_prefers_non_needle(self):
        # Anchor 0 sees a needle (0,1,2) and non-needles (0,1,3)/(0,2,3).
        # With cap forcing one triangle out of 4, index-order keeps the needle;
        # quality rank keeps the non-needle alternatives instead.
        points = [(0, 0, 0), (100, 0, 0), (-100, 0, 1), (0, 0, 11)]
        # 4 possible triangles, cap floors to 3 so one must be dropped.
        baseline = media_tool.hat_adjacent_triangles(
            points, neighbors=3, edge_ratio=2.0, max_triangles=3, rank="index")
        quality = media_tool.hat_adjacent_triangles(
            points, neighbors=3, edge_ratio=2.0, max_triangles=3, rank="quality")
        self.assertEqual(len(baseline), 3)
        self.assertEqual(len(quality), 3)
        self.assertIn((0, 1, 2), baseline)   # index order retains needle
        self.assertNotIn((0, 1, 2), quality)  # quality drops the needle
        for tri in quality:
            _span, _w, needle = media_tool._hat_triangle_shape(points, tri)
            self.assertFalse(needle, tri)

    def test_adjacent_triangles_quality_rank_keeps_all_thin_shortage(self):
        # 2026-12-18: if all nearby candidates are thin, do not force a cutoff that
        # leaves holes; report/keep the shortage (here: only needle exists).
        points = [(0, 0, 0), (100, 0, 0), (-100, 0, 1)]
        quality = media_tool.hat_adjacent_triangles(
            points, edge_ratio=2.0, rank="quality")
        self.assertEqual(quality, [(0, 1, 2)])

    def test_adjacent_triangles_coverage_preserve_keeps_baseline_covered_point(self):
        # A needle is the only baseline-covering triangle for a coverage point;
        # quality would drop it under cap, coverage_preserve must keep coverage.
        samples = [(0.0, 0.0, 0.0), (100.0, 0.0, 0.2), (50.0, 0.0, 0.4),
                   (20.0, 0.0, 20.0), (40.0, 0.0, 25.0), (60.0, 0.0, 20.0)]
        cov = [(50.0, 0.3)]  # inside the needle only
        # force cap so choices matter: only 2 triangles allowed
        base = media_tool.hat_adjacent_triangles(samples, max_triangles=2, rank="index")
        qual = media_tool.hat_adjacent_triangles(samples, max_triangles=2, rank="quality")
        covp = media_tool.hat_adjacent_triangles(samples, max_triangles=2, rank="coverage_preserve",
                                                 coverage_points=cov)
        def covers(tris):
            return any(media_tool._hat_tri_covers_xz(samples, t, cov[0][0], cov[0][1]) for t in tris)
        self.assertTrue(covers(base))
        # coverage_preserve must keep the baseline-covered point covered
        self.assertTrue(covers(covp))
        # deterministic
        covp2 = media_tool.hat_adjacent_triangles(samples, max_triangles=2, rank="coverage_preserve",
                                                  coverage_points=cov)
        self.assertEqual(covp, covp2)
        # safe
        self.assertTrue(all(not media_tool._hat_triangle_shape(samples, t)[2] or covers([t])
                            for t in covp))  # no assertion about needles except coverage; just shape exists

    def test_adjacent_triangles_coverage_preserve_default_unchanged(self):
        samples = [(float(i), 0.0, float((i * 7) % 11)) for i in range(30)]
        samples += [(float(i) + 0.1, 0.0, float((i * 7) % 11) + 0.1) for i in range(30)]
        idx = media_tool.hat_adjacent_triangles(samples, max_triangles=40, rank="index")
        idx2 = media_tool.hat_adjacent_triangles(samples, max_triangles=40, rank="index")
        cov = media_tool.hat_adjacent_triangles(samples, max_triangles=40, rank="coverage_preserve")
        self.assertEqual(idx, idx2)
        # default call (no rank) is now coverage_preserve (promoted 2026-12-20)
        default = media_tool.hat_adjacent_triangles(samples, max_triangles=40)
        self.assertEqual(default, cov)
        # coverage_preserve returns valid deterministic triangles
        self.assertEqual(cov, sorted(set(cov)))
        self.assertTrue(all(len(t) == 3 for t in cov))

    def test_adjacent_triangles_coverage_preserve_noop_and_small_pool(self):
        samples = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)]
        cov = media_tool.hat_adjacent_triangles(samples, rank="coverage_preserve",
                                                coverage_points=[(0.2, 0.2)])
        self.assertEqual(cov, [(0, 1, 2)])
        # no coverage points falls back to sample XZ points
        cov2 = media_tool.hat_adjacent_triangles(samples, rank="coverage_preserve")
        self.assertEqual(cov2, [(0, 1, 2)])
        self.assertEqual(media_tool.hat_adjacent_triangles([], rank="coverage_preserve"), [])

    def test_mesh_generation_coverage_preserve_matches_g110_metrics(self):
        # 2026-12-19/task: opt-in coverage_preserve should reproduce reported metrics
        # on archived Anderstorp/Donington inputs (no default change).
        cases = [
            {
                "name": "Anderstorp",
                "trk": CORPUS_ROOT / "GTR2Steam/GameData/Locations/Anderstorp/3ANDERSTORP.trk",
                "aiw": CORPUS_ROOT / "GTR2Steam/GameData/Locations/Anderstorp/3Anderstorp.AIW",
                "hat": CORPUS_ROOT / "GTR2Steam/GameData/Locations/HAT_Dedicated/3ANDERSTORP.hat",
                "archives": [CORPUS_ROOT / "GTR2Steam/GameData/Locations/Anderstorp/Anderstorp.gtr",
                             CORPUS_ROOT / "GTR2Steam/GameData/Locations/Anderstorp/Anderstorpmap.gtr"],
                "expect": {"needles": 33, "covered": 652, "total": 1114, "max_span": 152.4172},
                "baseline": {"needles": 389, "covered": 616, "max_span": 202.7293},
            },
            {
                "name": "Donington",
                "trk": CORPUS_ROOT / "GTR2Steam/GameData/Locations/Donington/4Donington.trk",
                "aiw": CORPUS_ROOT / "GTR2Steam/GameData/Locations/Donington/4Donington.AIW",
                "hat": CORPUS_ROOT / "GTR2Steam/GameData/Locations/HAT_Dedicated/4Donington.hat",
                "archives": [CORPUS_ROOT / "GTR2Steam/GameData/Locations/Donington/Donington.gtr",
                             CORPUS_ROOT / "GTR2Steam/GameData/Locations/Donington/DoningtonMAP.GTR"],
                "expect": {"needles": 0, "covered": 654, "total": 965, "max_span": 47.3799},
                "baseline": {"needles": 40, "covered": 596, "max_span": 147.2488},
            },
        ]
        import simbin_text_tool
        for case in cases:
            if not (case["trk"].is_file() and case["aiw"].is_file() and case["hat"].is_file()
                    and all(a.is_file() for a in case["archives"])):
                self.skipTest(f"{case['name']} corpus not present")
            tris_src, priorities, _ = media_tool.terrain_layers_from_archives(
                case["archives"], trk=case["trk"], min_normal_up=0.5, min_projected_area=1e-4)
            template = gzip_simbin_tool.decompress(str(case["hat"]))
            samples, _ = media_tool.hat_mesh_samples(
                template, tris_src, selection="median", cell_size=25.0, max_samples=4000,
                priorities=priorities, cluster_tolerance=0.0, min_normal_up=0.0, min_projected_area=0.0)
            aiw = simbin_text_tool.parse_aiw(case["aiw"].read_text(encoding="latin-1", errors="replace"))
            wps = [(float(wp.pos[0]), float(wp.pos[2])) for wp in aiw.waypoints
                   if wp.pos and all(math.isfinite(v) for v in wp.pos)]
            baseline = media_tool.hat_adjacent_triangles(samples, max_triangles=20000, rank="index")
            cov = media_tool.hat_adjacent_triangles(samples, max_triangles=20000, rank="coverage_preserve",
                                                     coverage_points=wps)
            cov2 = media_tool.hat_adjacent_triangles(samples, max_triangles=20000, rank="coverage_preserve",
                                                      coverage_points=wps)
            self.assertEqual(cov, cov2)
            # default is now coverage_preserve (promoted 2026-12-20); default uses
            # sample XZ positions as coverage points (coverage_points=None)
            default_cov = media_tool.hat_adjacent_triangles(
                samples, max_triangles=20000, rank="coverage_preserve")
            self.assertEqual(default_cov, media_tool.hat_adjacent_triangles(samples, max_triangles=20000))
            payload = media_tool.generate_hat_skeleton(template, samples, triangles=cov)
            self.assertEqual(media_tool.validate_hat(payload), [])
            m = hat_safety.leaf_triangle_metrics(payload)
            self.assertEqual(m["degenerate_leaves"], 0)
            self.assertEqual(m["needle_leaves"], case["expect"]["needles"])
            self.assertAlmostEqual(m["max_span"], case["expect"]["max_span"], places=3)
            # coverage metric (XZ barycentric) must match task
            covered = 0
            grid = {}
            for t in cov:
                xs = [samples[i][0] for i in t]; zs = [samples[i][2] for i in t]
                for ix in range(int(math.floor(min(xs)/50.0)), int(math.floor(max(xs)/50.0))+1):
                    for iz in range(int(math.floor(min(zs)/50.0)), int(math.floor(max(zs)/50.0))+1):
                        grid.setdefault((ix, iz), []).append(t)
            for px, pz in wps:
                ix, iz = int(math.floor(px/50.0)), int(math.floor(pz/50.0))
                hit = False
                seen = set()
                for dx in (-1,0,1):
                    for dz in (-1,0,1):
                        for t in grid.get((ix+dx, iz+dz), []):
                            if t in seen: continue
                            seen.add(t)
                            if media_tool._hat_tri_covers_xz(samples, t, px, pz):
                                hit = True; break
                        if hit: break
                    if hit: break
                if hit: covered += 1
            self.assertEqual(covered, case["expect"]["covered"])
            self.assertEqual(len(wps), case["expect"]["total"])
            # must not regress vs baseline coverage
            base_cov = 0
            gridb = {}
            for t in baseline:
                xs = [samples[i][0] for i in t]; zs = [samples[i][2] for i in t]
                for ix in range(int(math.floor(min(xs)/50.0)), int(math.floor(max(xs)/50.0))+1):
                    for iz in range(int(math.floor(min(zs)/50.0)), int(math.floor(max(zs)/50.0))+1):
                        gridb.setdefault((ix, iz), []).append(t)
            for px, pz in wps:
                ix, iz = int(math.floor(px/50.0)), int(math.floor(pz/50.0))
                hit = False
                seen = set()
                for dx in (-1,0,1):
                    for dz in (-1,0,1):
                        for t in gridb.get((ix+dx, iz+dz), []):
                            if t in seen: continue
                            seen.add(t)
                            if media_tool._hat_tri_covers_xz(samples, t, px, pz):
                                hit = True; break
                        if hit: break
                    if hit: break
                if hit: base_cov += 1
            self.assertEqual(base_cov, case["baseline"]["covered"])
            self.assertGreaterEqual(covered, base_cov)

    def test_xz_containment_gap_and_overpass_limitations(self):
        # 2026-12-18: XZ containment can be fooled by a spanning triangle over an
        # empty gap, and stacked overpass surfaces share XZ. These are
        # diagnostic limitations, not coverage proof.
        def bary(px, pz, a, b, c):
            v0x,v0z=c[0]-a[0],c[1]-a[1]
            v1x,v1z=b[0]-a[0],b[1]-a[1]
            v2x,v2z=px-a[0],pz-a[1]
            d00=v0x*v0x+v0z*v0z; d01=v0x*v1x+v0z*v1z; d02=v0x*v2x+v0z*v2z
            d11=v1x*v1x+v1z*v1z; d12=v1x*v2x+v1z*v2z
            denom=d00*d11-d01*d01
            if abs(denom) <= 1e-18: return None
            inv=1.0/denom
            u=(d11*d02-d01*d12)*inv; v=(d00*d12-d01*d02)*inv
            return (1-u-v, v, u)
        # Gap: point inside XZ of a huge spanning triangle, but physically in a
        # roadless gap between two clusters.
        gap_point=(100.0, 20.0)
        spanning=((0.0,0.0),(240.0,0.0),(0.0,40.0))
        bc=bary(gap_point[0], gap_point[1], *spanning)
        self.assertIsNotNone(bc)
        self.assertTrue(all(v >= -1e-6 for v in bc))
        # Overpass: same XZ projects into both surfaces.
        p=(2.0,2.0)
        tri=((0.0,0.0),(10.0,0.0),(0.0,10.0))
        bc2=bary(p[0],p[1],*tri)
        self.assertTrue(all(v >= -1e-6 for v in bc2))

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

    def test_multiarchive_resolution_split_duplicate_missing_and_fallback(self):
        arc = (CORPUS_ROOT / "GTR2Steam/GameData/Locations/Donington"
               / "Donington.gtr")
        if not arc.is_file():
            self.skipTest("GTR2 Donington archive not present")
        _mt, entries = mas_tool.read_archive(arc)
        gmt_name = gmt_data = None
        for entry in entries:
            if not entry.name.lower().endswith(".gmt") or not entry.data:
                continue
            if media_tool.terrain_triangles_from_gmt(entry.data, entry.name):
                gmt_name, gmt_data = entry.name, entry.data
                break
        self.assertIsNotNone(gmt_data)
        tri_count = len(media_tool.terrain_triangles_from_gmt(
            gmt_data, gmt_name))

        def write_mas(path, members):
            mas_tool.write_archive(
                path,
                [mas_tool.Entry(name=n, offset=0, size=len(d), zsize=0,
                                data=d)
                 for n, d in sorted(members.items())],
                mas_type=0)
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            write_mas(root / "Main.GTR", {
                "ROAD_A.GMT": gmt_data, "DUP.GMT": gmt_data})
            write_mas(root / "Patch.gtr", {
                "PATCH_A.GMT": gmt_data, "dup.gmt": gmt_data})
            trk = root / "Test.trk"
            trk.write_text(
                "MASFile=main.gtr\nMASFile=Patch.GTR\nMASFile=Sky.gtr\n"
                "Instance=\n{\n"
                " MeshFile=road_a.gmt HATTarget=True CollTarget=True\n"
                " MeshFile=patch_a.gmt HATTarget=True CollTarget=False\n"
                " MeshFile=dup.gmt HATTarget=True CollTarget=True\n"
                " MeshFile=missing.gmt HATTarget=True CollTarget=True\n"
                "}\n", encoding="latin-1")
            refs = media_tool.trk_archive_references(trk)
            self.assertEqual(refs, ["main.gtr", "Patch.GTR", "Sky.gtr"])
            res = media_tool.resolve_trk_local_archives(trk, [root])
            names = [Path(x["path"]).name for x in res["resolved"]]
            self.assertEqual(names, ["Main.GTR", "Patch.gtr"])
            self.assertEqual(res["unresolved"], ["Sky.gtr"])
            self.assertEqual(res["ambiguous"], [])
            flags = media_tool.trk_mesh_target_flags(trk)
            self.assertTrue(flags["road_a.gmt"]["hat_target"])
            self.assertNotIn("sky.gtr", flags)
            paths = [Path(x["path"]) for x in res["resolved"]]
            tris, prios, stats = media_tool.terrain_layers_from_archives(
                paths, trk=trk, min_normal_up=0.0,
                min_projected_area=0.0)
            self.assertFalse(stats["trk_filter_fallback"])
            self.assertEqual(stats["priority_counts"],
                             {"0": 0, "1": 0, "2": len(tris)})
            self.assertEqual(len(tris), tri_count * 3)
            self.assertEqual(len(prios), len(tris))
            self.assertEqual(
                [s["path"].split("/")[-1] for s in stats["sources"]],
                ["Main.GTR", "Patch.gtr"])
            self.assertEqual(stats["sources"][0]["selected_gmt_entries"], 2)
            self.assertEqual(stats["sources"][1]["selected_gmt_entries"], 1)
            self.assertEqual(stats["sources"][1]["skipped_duplicate_gmts"], 1)
            dups = {d["basename"]: d for d in stats["duplicate_meshes"]}
            self.assertIn("dup.gmt", dups)
            self.assertTrue(dups["dup.gmt"]["selected_source"].endswith(
                "Main.GTR"))
            self.assertTrue(dups["dup.gmt"]["ignored_sources"][0].endswith(
                "Patch.gtr"))
            self.assertIn("missing.gmt", stats["missing_referenced_meshes"])
            # Single main-archive extraction misses the Patch-only mesh.
            single_tris, _p, _s = media_tool.terrain_layers_from_archive(
                paths[0], trk=trk, min_normal_up=0.0,
                min_projected_area=0.0)
            self.assertEqual(len(single_tris), tri_count * 2)
            # Fallback when TRK flags select no target triangles.
            write_mas(root / "BgOnly.gtr", {"BG.GMT": gmt_data})
            bg_trk = root / "Bg.trk"
            bg_trk.write_text(
                "MASFile=BgOnly.gtr\n"
                "Instance=\n{\n  MeshFile=bg.gmt HATTarget=False "
                "CollTarget=False\n}\n", encoding="latin-1")
            ftris, _fprios, fstats = media_tool.terrain_layers_from_archives(
                [root / "BgOnly.gtr"], trk=bg_trk, min_normal_up=0.0,
                min_projected_area=0.0)
            self.assertTrue(fstats["trk_filter_fallback"])
            self.assertEqual(len(ftris), tri_count)

    def test_real_spa_multiarchive_resolution_and_track36_terrain(self):
        loc = CORPUS_ROOT / "GTR2Steam/GameData/Locations/Spa"
        trk = loc / "4Spa.trk"
        spa_p1 = loc / "SpaP1.GTR"
        if not (trk.is_file() and spa_p1.is_file()):
            self.skipTest("GTR2 Spa corpus not present")
        res = media_tool.resolve_trk_local_archives(trk, [loc])
        names = [Path(x["path"]).name for x in res["resolved"]]
        self.assertEqual(names, ["SpaP1.GTR", "Spa.gtr", "SpaMAP.gtr"])
        self.assertEqual(res["unresolved"],
                         ["skies_central.gtr", "TEAMMAPS2.gtr", "Misc.gtr"])
        self.assertEqual(res["ambiguous"], [])
        flags = media_tool.trk_mesh_target_flags(trk)
        self.assertTrue(flags["track36.gmt"]["hat_target"])
        self.assertTrue(flags["track36.gmt"]["coll_target"])
        _mt, entries = mas_tool.read_archive(spa_p1)
        self.assertTrue(any(e.name.lower() == "track36.gmt" and
                            media_tool.terrain_triangles_from_gmt(
                                e.data, e.name) for e in entries))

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
