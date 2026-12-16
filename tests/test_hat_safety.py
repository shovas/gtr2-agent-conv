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
