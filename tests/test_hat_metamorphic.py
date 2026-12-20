"""Fast metamorphic invariants for HAT generation from AIW waypoints."""
import math
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import gzip_simbin_tool  # noqa: E402
import media_tool  # noqa: E402


def circuit(dx=0.0, dz=0.0, scale=1.0, height_shift=0.0, count=120):
    """A closed synthetic AIW circuit with deterministic waypoints."""
    lines = ["[features]\n"]
    for i in range(count):
        angle = 2 * math.pi * i / count
        # Slightly irregular radius avoids exact distance ties; a perfectly
        # symmetric circuit can flip nearest-neighbour choices on 1e-12 noise.
        radius = 300 + 17 * math.sin(i * 0.37) + 5 * math.cos(i * 1.13)
        x = scale * (radius * math.cos(angle)) + dx
        z = scale * (radius * math.sin(angle)) + dz
        y = 2 * math.sin(i * 0.2) + height_shift
        lines.append(f"[waypoint]\nwp_pos = ({x:.3f}, {y:.3f}, {z:.3f})\n")
    return "".join(lines)


def records(payload):
    """(x, height, z) triples from an uncompressed HAT payload."""
    counts = media_tool.hat_declared_counts(payload)
    body = payload[payload.find(b"generated\0") + 10:]
    return [(struct.unpack_from("<f", body, 48 + 16 * i)[0],
             struct.unpack_from("<f", body, 48 + 16 * i + 8)[0],
             struct.unpack_from("<f", body, 48 + 16 * i + 12)[0])
            for i in range(counts[2])]


def triples(payload):
    return media_tool.hat_leaf_record_indices(
        media_tool.parse_hat_node_stream(payload))


class HatMetamorphicTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = (CORPUS_ROOT / "GTR2Steam/GameData/Locations/HAT_Dedicated"
                / "3ANDERSTORP.hat")
        if not path.is_file():
            raise unittest.SkipTest("GTR2 HAT corpus not present")
        cls.template = gzip_simbin_tool.decompress(str(path))

    def generate(self, aiw, **kwargs):
        payload = media_tool.generate_hat_from_aiw(
            self.template, aiw, subdivisions=2, max_triangles=600, **kwargs)
        self.assertIsNotNone(payload)
        self.assertEqual(media_tool.validate_hat(payload), [])
        return payload

    def test_translation_in_xz_moves_samples_only(self):
        base = self.generate(circuit(), height_offset=0.0, rank="index")
        moved = self.generate(circuit(dx=100.0, dz=-50.0), height_offset=0.0, rank="index")
        a, b = records(base), records(moved)
        self.assertEqual(len(a), len(b))
        for (x, y, z), (x2, y2, z2) in zip(a, b):
            self.assertAlmostEqual(x2, x + 100.0, places=2)
            self.assertAlmostEqual(z2, z - 50.0, places=2)
            self.assertAlmostEqual(y2, y, places=5)
        self.assertEqual(triples(base), triples(moved))

    def test_uniform_scaling_scales_positions_and_keeps_topology(self):
        base = self.generate(circuit(), height_offset=0.0, rank="index")
        scaled = self.generate(circuit(scale=2.0), height_offset=0.0, rank="index")
        a, b = records(base), records(scaled)
        self.assertEqual(len(a), len(b))
        for (x, y, z), (x2, y2, z2) in zip(a, b):
            self.assertAlmostEqual(x2, 2 * x, places=2)
            self.assertAlmostEqual(z2, 2 * z, places=2)
            self.assertAlmostEqual(y2, y, places=5)
        self.assertEqual(triples(base), triples(scaled))

    def test_uniform_height_shift_is_invariant_with_auto_fit(self):
        base = self.generate(circuit(), rank="index")
        shifted = self.generate(circuit(height_shift=7.0), rank="index")
        a, b = records(base), records(shifted)
        self.assertEqual(len(a), len(b))
        for (x, y, z), (x2, y2, z2) in zip(a, b):
            self.assertAlmostEqual(x2, x, places=2)
            self.assertAlmostEqual(z2, z, places=2)
            self.assertAlmostEqual(y2, y, places=3)
        self.assertEqual(triples(base), triples(shifted))


if __name__ == "__main__":
    unittest.main()
