"""Tests for PLR bindings introspection."""

import re, os, sys, tempfile
from pathlib import Path
import unittest

_PLR_SAMPLE = 'Control - Clutch In="(0, 16)"\n'


def _write_plr_tempdir(td):
    plr_path = Path(td) / "plr_test.PLR"
    plr_path.write_text(_PLR_SAMPLE, encoding="latin-1")
    return str(plr_path)


def _parse_plr_bindings(plr_path):
    """Parse PLR control bindings."""
    with open(plr_path, 'rb') as f:
        data = f.read()
    text = data.decode('latin-1', errors='replace')
    out = {}
    for line in text.splitlines():
        m = re.search(r'Control - ([A-Za-z ]+?)\s*=\s*"\(0,\s*(\d+)\)"', line)
        if m:
            out[m.group(1).strip()] = int(m.group(2))
    return out

class TestPLRBindings(unittest.TestCase):
    """Test PLR bindings introspection."""
    
    def test_plr_bindings_parsing(self):
        """Test that PLR bindings are parsed correctly."""
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            plr_path = _write_plr_tempdir(td)
            out = _parse_plr_bindings(plr_path)

            key_bindings = {
                'Clutch In': 16,
            }

            for label, expected_dik in key_bindings.items():
                actual = out.get(label)
                self.assertEqual(actual, expected_dik, f"{label}: got {actual}, expected {expected_dik}")

    def test_read_plr_bindings_function(self):
        """Test the _read_plr_bindings function from gtr2_drive_linux."""
        from gtr2_drive_linux import _read_plr_bindings

        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            plr_path = _write_plr_tempdir(td)
            parsed = _read_plr_bindings(plr_path)

            key_bindings = {
                'Clutch In': 16,
            }

            for label, expected_dik in key_bindings.items():
                actual = parsed.get(label)
                self.assertEqual(actual, expected_dik, f"{label}: got {actual}, expected {expected_dik}")

    def test_plr_dik_to_x_keycode(self):
        """DIK scan codes must be converted to X keycodes for XTest."""
        from gtr2_drive_linux import _plr_dik_to_x_keycode
        # Standard US-Xvfb evdev mapping: Q=24, G=42, J=44, F=41, W=25, S=39
        self.assertEqual(_plr_dik_to_x_keycode(16), 24)
        self.assertEqual(_plr_dik_to_x_keycode(34), 42)
        self.assertEqual(_plr_dik_to_x_keycode(36), 44)
        self.assertEqual(_plr_dik_to_x_keycode(33), 41)
        self.assertEqual(_plr_dik_to_x_keycode(17), 25)
        self.assertEqual(_plr_dik_to_x_keycode(31), 39)
        self.assertIsNone(_plr_dik_to_x_keycode(89))
        self.assertIsNone(_plr_dik_to_x_keycode(0))
