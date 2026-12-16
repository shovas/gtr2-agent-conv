"""Quick-tier checks for the standalone Wine runtime capability probe."""
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import wine_runtime_probe as wrp  # noqa: E402


class WineRuntimeProbeUnitTest(unittest.TestCase):
    def test_probe_source_and_default_stages(self):
        self.assertTrue(wrp.PROBE_SOURCE.is_file())
        self.assertEqual(
            wrp.DEFAULT_STAGES,
            ["loader", "version", "prefix", "arch", "gdi", "x11", "vk",
             "d3d9", "d3dx9", "dsound", "dinput", "shm", "debug"],
        )
        self.assertEqual(set(wrp.NAMED_STAGES),
                         set(wrp.DEFAULT_STAGES) | set(wrp.GTR2_STAGES))

    def test_parse_kv_is_line_oriented(self):
        text = (
            "arch=64\r\n"
            "window=0000000000010052\n"
            "pci id for fd 19: 10de:1c03, driver (null)\n"
            "gdi_stock=1\n"
            "raw text without equals\n"
            "d3d9_create_hr=0x00000000\n"
        )
        self.assertEqual(wrp._parse_kv(text), {
            "arch": "64",
            "window": "0000000000010052",
            "gdi_stock": "1",
            "d3d9_create_hr": "0x00000000",
        })

    def test_bounded_cmd_uses_timeout_when_available(self):
        cmd = wrp._bounded_cmd(["wine", "cmd"], 7.5)
        if wrp.shutil.which("timeout"):
            self.assertIn("timeout", cmd)
            self.assertIn("-k", cmd)
            self.assertIn("7.5", cmd)
        self.assertEqual(cmd[-2:], ["wine", "cmd"])

    def test_unknown_stage_raises(self):
        class Dummy:
            pass
        probe = wrp.RuntimeProbe.__new__(wrp.RuntimeProbe)
        probe.args = Dummy()
        with self.assertRaises(wrp.ProbeError):
            probe.run_stage("no-such-stage")


if __name__ == "__main__":
    unittest.main()
