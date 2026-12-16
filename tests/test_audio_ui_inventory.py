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
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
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

    def test_source_range_warning_classification(self):
        import simbin_text_tool as stt
        info = stt.parse_aud(b"engineshape=0.75\nengineambient=0.5\n")
        self.assertTrue(stt.validate_aud_map(info))
        self.assertEqual(stt.validate_aud_map(
            info, bounds=stt.AUD_SOURCE_NUMERIC_BOUNDS), [])
        bad = stt.parse_aud(b"engineshape=0.1\n")
        self.assertTrue(stt.validate_aud_map(
            bad, bounds=stt.AUD_SOURCE_NUMERIC_BOUNDS))
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td) / "Car"
            root.mkdir()
            (root / "Car.sfx").write_text(
                "engineshape=0.75\n", encoding="latin-1")
            rep = inv.scan_tree(root)
            self.assertEqual(rep["aud_validation_warnings"], 0)
            self.assertEqual(rep["aud_source_range_warnings"], 1)

    def test_game_level_sound_and_ui_discovery_and_staging(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            td = Path(td)
            src = td / "GameData" / "Vehicles" / "Car"
            src.mkdir(parents=True)
            sound_root = td / "GameData" / "Sounds"
            (sound_root / "GTR").mkdir(parents=True)
            wav = sound_root / "GTR" / "idle.wav"
            wav.write_bytes(b"RIFF-idle")
            ui_root = td / "UIData"
            ui_root.mkdir()
            (ui_root / "screen.uit").write_text("x")
            (src / "Car.aud").write_text(
                "VS_INSIDE_COAST_ENGINE_1=GTR\\idle.wav:V=1.30\n"
                "VS_OUTSIDE_COAST_ENGINE_1=GTR\\missing.wav\n",
                encoding="latin-1")
            rep = inv.scan_tree(src)
            self.assertEqual(rep["aud_game_sound_refs"], 1)
            self.assertEqual(rep["aud_external_refs"], 1)
            self.assertEqual(rep["game_sound_media_files"], 1)
            self.assertEqual(rep["game_ui_assets"], 1)
            target = td / "target" / "GameData"
            staged = inv.stage_audio_assets(
                src, target, max_files=10, max_bytes=1024 * 1024)
            self.assertEqual(staged["summary"]["copied"], 1)
            self.assertEqual(staged["summary"]["missing_source"], 1)
            copied = target / "Sounds" / "GTR" / "idle.wav"
            self.assertEqual(copied.read_bytes(), b"RIFF-idle")
            self.assertEqual(staged["summary"]["copied_files"], 1)
            self.assertEqual(staged["ui_inventory"]["game_ui_assets"], 1)
            again = inv.stage_audio_assets(
                src, target, max_files=10, max_bytes=1024 * 1024)
            self.assertEqual(again["summary"]["copied"], 0)
            self.assertEqual(again["summary"]["already_present"], 1)
            # Bounded staging refuses to copy when max_files=0.
            target2 = td / "target2" / "GameData"
            bounded = inv.stage_audio_assets(
                src, target2, max_files=0, max_bytes=1024 * 1024)
            self.assertEqual(bounded["summary"]["limit_exceeded"], 1)
            self.assertFalse((target2 / "Sounds" / "GTR" / "idle.wav").exists())
            # Existing target with different bytes is a conflict unless overwrite.
            copied.write_bytes(b"different")
            conflict = inv.stage_audio_assets(src, target)
            self.assertEqual(conflict["summary"]["conflict_existing"], 1)
            overwritten = inv.stage_audio_assets(src, target, overwrite=True)
            self.assertEqual(overwritten["summary"]["copied_overwrite"], 1)
            self.assertEqual(copied.read_bytes(), b"RIFF-idle")

    def test_compare_trees_reports_source_converted_delta(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            src = Path(td) / "src"
            dst = Path(td) / "dst"
            src.mkdir()
            dst.mkdir()
            (src / "Car.sfx").write_text(
                "VS_INSIDE_COAST_ENGINE_1=GTR\\a.wav\n", encoding="latin-1")
            (dst / "Car.aud").write_text(
                "VS_INSIDE_COAST_ENGINE_1=GTR\\a.wav\n", encoding="latin-1")
            result = inv.compare_trees(src, dst)
            self.assertEqual(result["source"]["audio_configs"], 1)
            self.assertEqual(result["converted"]["audio_configs"], 1)
            self.assertEqual(result["converted"]["aud_maps"], 1)
            self.assertEqual(result["converted"]["aud_path_refs"], 1)
            self.assertEqual(
                result["delta_converted_minus_source"]["aud_path_refs"], 0)
            self.assertEqual(
                result["delta_converted_minus_source"]["audio_media"], 0)


if __name__ == "__main__":
    unittest.main()
