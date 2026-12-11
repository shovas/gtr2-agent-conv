"""Tests for PLR bindings introspection."""

import re, os, sys
import unittest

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
        plr_path = '/home/isiconv/tmp/opencode/gtr2_full_sandbox/UserData/Shovas/Shovas.PLR'
        out = _parse_plr_bindings(plr_path)
        
        key_bindings = {
            'Shift Up': 34,
            'Shift Down': 36,
            'First Gear': 33,
            'Clutch In': 16,
            'Ignition': 17,
            'Starter': 31,
        }
        
        for label, expected_dik in key_bindings.items():
            actual = out.get(label)
            self.assertEqual(actual, expected_dik, f"{label}: got {actual}, expected {expected_dik}")

    def test_read_plr_bindings_function(self):
        """Test the _read_plr_bindings function from gtr2_drive_linux."""
        from gtr2_drive_linux import _read_plr_bindings
        
        plr_path = '/home/isiconv/tmp/opencode/gtr2_full_sandbox/UserData/Shovas/Shovas.PLR'
        parsed = _read_plr_bindings(plr_path)
        
        key_bindings = {
            'Shift Up': 34,
            'Shift Down': 36,
            'First Gear': 33,
            'Clutch In': 16,
            'Ignition': 17,
            'Starter': 31,
        }
        
        for label, expected_dik in key_bindings.items():
            actual = parsed.get(label)
            self.assertEqual(actual, expected_dik, f"{label}: got {actual}, expected {expected_dik}")
