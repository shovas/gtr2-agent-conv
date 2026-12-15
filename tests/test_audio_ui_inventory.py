"""Quick-tier test for audio/UI inventory scanning."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import audio_ui_inventory as inv  # noqa: E402


class AudioUiInventoryTest(unittest.TestCase):
    def test_scan_tree_counts_and_aud_refs(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR", "/tmp")) as td:
            root = Path(td) / "Car"
            (root / "Sounds").mkdir(parents=True)
            (root / "uiData").mkdir()
            (root / "Sounds" / "a.wav").write_bytes(b"RIFF")
            (root / "Sounds" / "sound.mas").write_bytes(b"MAS")
            (root / "uiData" / "screen.uit").write_text("x")
            (root / "uiData" / "icon.dds").write_bytes(b"DDS")
            (root / "Car.aud").write_text(
                "VS_INSIDE_COAST_ENGINE_1=GTR\\a.wav\n", encoding="latin-1")
            (root / "Car.sfx").write_text(
                "VS_INSIDE_COAST_ENGINE_1=GTR\\missing.wav\n", encoding="latin-1")
            rep = inv.scan_tree(root)
            self.assertEqual(rep["audio_configs"], 2)
            self.assertEqual(rep["audio_media"], 1)
            self.assertEqual(rep["ui_assets"], 2)
            self.assertEqual(rep["uidata_files"], 2)
            self.assertEqual(rep["sounds_dir_files"], 2)
            self.assertEqual(rep["sound_archives"], 1)
            self.assertEqual(rep["aud_maps"], 2)
            self.assertEqual(rep["aud_path_refs"], 2)
            self.assertEqual(rep["aud_local_refs"], 1)
            self.assertEqual(rep["aud_external_refs"], 1)
            self.assertEqual(rep["aud_parse_errors"], [])


if __name__ == "__main__":
    unittest.main()
