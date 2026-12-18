"""Tests for the safe read-only-game sandbox builder."""
import sys
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import runtime_sandbox as rs  # noqa: E402


class RuntimeSandboxTest(unittest.TestCase):
    def test_substituted_paths_are_real_and_stock_untouched(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            game = base / "game"
            (game / "GameData/Locations/Hockenheim").mkdir(parents=True)
            (game / "UserData").mkdir()
            (game / "GTR2Dedicated.exe").write_bytes(b"EXE")
            (game / "Config.ini").write_bytes(b"VIDEOMODE=1\r\nVIDEORAM=256\r\n")
            (game / "binkw32.dll").write_bytes(b"BINK")
            (game / "GameData/Locations/Hockenheim/stock.trk").write_bytes(b"STOCK")
            (game / "GameData/Locations/Hockenheim/sibling.gdb").write_bytes(b"GDB")
            (game / "UserData/existing.txt").write_bytes(b"LOG")

            dest = rs.build_sandbox(game, base / "sandbox", {
                "GameData/Locations/Hockenheim/stock.trk": b"REPLACED",
            })
            replaced = dest / "GameData/Locations/Hockenheim/stock.trk"
            self.assertTrue(replaced.is_file())
            self.assertFalse(replaced.is_symlink())
            self.assertEqual(replaced.read_bytes(), b"REPLACED")
            for rel in ("GameData", "GameData/Locations",
                        "GameData/Locations/Hockenheim"):
                self.assertFalse((dest / rel).is_symlink(), rel)
            self.assertTrue((dest / "GameData/Locations/Hockenheim/sibling.gdb").is_symlink())
            self.assertTrue((dest / "GTR2Dedicated.exe").is_symlink())
            # Config.ini is client/GTR2Config-mutable: must be a real copy, never a symlink.
            cfg = dest / "Config.ini"
            self.assertTrue(cfg.is_file())
            self.assertFalse(cfg.is_symlink())
            self.assertEqual(cfg.read_bytes(), b"VIDEOMODE=1\r\nVIDEORAM=256\r\n")
            cfg.write_bytes(b"VIDEOMODE=0\r\nVIDEORAM=256\r\n")
            self.assertEqual((game / "Config.ini").read_bytes(),
                             b"VIDEOMODE=1\r\nVIDEORAM=256\r\n")
            self.assertTrue((dest / "binkw32.dll").is_symlink())
            self.assertFalse((dest / "UserData").is_symlink())
            ini = dest / "UserData/DedicatedServer.ini"
            self.assertTrue(ini.is_file())
            text = ini.read_text("ascii")
            self.assertIn("[SETTINGS]", text)
            self.assertIn("GameDatabase=", text)
            self.assertIn("[TRACKS]", text)
            self.assertEqual(rs.assert_no_mutable_symlinks(
                dest, ["GameData/Locations/Hockenheim/stock.trk"]), [])
            self.assertEqual(
                (game / "GameData/Locations/Hockenheim/stock.trk").read_bytes(), b"STOCK")

    def test_mutable_symlink_assertion_catches_config_and_extra_path(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            game = base / "game"
            (game / "UserData").mkdir(parents=True)
            (game / "Config.ini").write_bytes(b"VIDEOMODE=1\r\n")
            (game / "Event").mkdir()
            (game / "Event/stock.gdb").write_bytes(b"GDB")
            dest = rs.build_sandbox(game, base / "sandbox")
            self.assertEqual(rs.assert_no_mutable_symlinks(dest), [])
            # Untouched sibling dirs are symlinks; passing one as mutable flags it.
            self.assertTrue((dest / "Event").is_symlink())
            bad = rs.assert_no_mutable_symlinks(
                dest, mutable=["Event/stock.gdb"])
            self.assertIn(str(dest / "Event"), bad)
            # Injecting a read-only symlink for Config.ini must be caught.
            cfg = dest / "Config.ini"
            cfg.unlink()
            cfg.symlink_to(game / "Config.ini")
            bad = rs.assert_no_mutable_symlinks(dest)
            self.assertIn(str(cfg), bad)

    def test_session_result_parsing_and_acceptance(self):
        """Session result files reveal which track the engine actually used."""
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            results_dir = Path(td) / "Results"
            results_dir.mkdir()
            payload = (
                '//[[gMa1.000f (c)2004    ]] [[\x00\x00]]\r\n'
                '[Header]\r\nGame=GTR2\r\n\r\n[Race]\r\nRaceMode=5\r\n'
                'Scene=GAMEDATA\\LOCATIONS\\Hockenheim\\NTHockenheim.TRK\r\n'
                'AIDB=GAMEDATA\\LOCATIONS\\Hockenheim\\NTHockenheim.AIW\r\n'
                'Track Length=656.6953\r\n'
            ).encode("latin-1")
            (results_dir / "Probe_Practice1.txt").write_bytes(payload)
            parsed = rs.parse_session_results(results_dir)
            self.assertEqual(len(parsed), 1)
            self.assertAlmostEqual(parsed[0]["track_length"], 656.6953)
            report = rs.acceptance_report(parsed, "NTHockenheim.TRK", 656.7)
            self.assertTrue(report["accepted"])
            self.assertEqual(report["scene_matches"], 1)
            bad = rs.acceptance_report(parsed, "3ANDERSTORP.TRK", 4018.0)
            self.assertFalse(bad["accepted"])

    def test_client_config_patch_preserves_other_keys(self):
        cfg = (b"//[[gMa1.000f]]\r\nVIDEOMODE=12\r\nVIDEORAM=-52\r\n"
               b"SHADERLEVEL=0\r\nRaceName=Probe\r\n")
        patched = rs.patch_client_config(cfg)
        self.assertIn(b"VIDEOMODE=0\r\n", patched)
        self.assertIn(b"VIDEORAM=256\r\n", patched)
        self.assertIn(b"SHADERLEVEL=0\r\n", patched)
        self.assertIn(b"RaceName=Probe\r\n", patched)
        self.assertEqual(patched.count(b"VIDEOMODE="), 1)

    def test_status_cli_runtime_report(self):
        """The dashboard CLI summarises runtime acceptance results."""
        import contextlib
        import io

        import conversion_status

        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            result = Path(td) / "A_Practice1.txt"
            result.write_bytes(
                b"//[[gMa1.000f]]\r\n[Race]\r\n"
                b"Scene=GAMEDATA\\LOCATIONS\\Hockenheim\\NTHockenheim.TRK\r\n"
                b"Track Length=656.6953\r\n")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(conversion_status.main(
                    ["--runtime-results", td, "--expect-scene",
                     "NTHockenheim.TRK", "--expect-length", "656.7"]), 0)
            self.assertIn("Accepted: yes", out.getvalue())
            with contextlib.redirect_stdout(out):
                self.assertEqual(conversion_status.main(
                    ["--runtime-results", td, "--expect-scene", "WRONG.TRK"]), 0)
            self.assertIn("Accepted: no", out.getvalue())

    def test_ini_settings_override(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            path = Path(td) / "DedicatedServer.ini"
            rs.write_ini(path, {"RaceName": '"Override"'})
            text = path.read_text("ascii")
            self.assertIn('RaceName="Override"', text)
            self.assertNotIn('RaceName="Probe"', text)
            self.assertTrue(path.read_bytes().endswith(b"[TRACKS]\r\n"))

    def test_cli_missing_game_root_returns_clear_error(self):
        import subprocess
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            result = subprocess.run(
                [sys.executable, str(ROOT / "runtime_sandbox.py"),
                 "/no/such/game_root", os.path.join(td, "sandbox")],
                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("game root not a directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_bad_substitute_format_returns_clear_error(self):
        import subprocess
        tmp_root = os.environ.get("TMPDIR") or "/tmp"
        result = subprocess.run(
            [sys.executable, str(ROOT / "runtime_sandbox.py"),
             tmp_root, os.path.join(tmp_root, "out"), "--substitute", "NOEQUALS"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("invalid --substitute", result.stderr)
        self.assertIn("expected REL=FILE", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_userdata_tree_real_materialized_and_stock_untouched(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            base = Path(td)
            game = base / "game"
            user = game / "UserData"
            (user / "Log_Dedicated" / "Results").mkdir(parents=True)
            (user / "Log").mkdir()
            (user / "Shovas").mkdir()
            stock_results = user / "Log_Dedicated" / "Results" / "stock.txt"
            stock_results.write_bytes(b"STOCK_RESULT")
            stock_results.chmod(0o444)
            stock_log = user / "Log" / "stock.log"
            stock_log.write_bytes(b"STOCK_LOG")
            stock_log.chmod(0o444)
            stock_profile = user / "Shovas" / "Shovas.PLR"
            stock_profile.write_bytes(b"STOCK_PROFILE")
            stock_profile.chmod(0o444)
            (user / "Shovas" / "Shovas.gal").write_bytes(b"STOCK_GAL")
            (user / "DedicatedServer.ini").write_bytes(b"STOCK_SERVER_INI")
            stock_config = game / "Config.ini"
            stock_config.write_bytes(b"VIDEOMODE=1\r\n")
            stock_config.chmod(0o444)
            (game / "GTR2Dedicated.exe").write_bytes(b"EXE")

            dest = rs.build_sandbox(game, base / "sandbox", {
                "UserData/Log/custom.log": b"CUSTOM",
            })
            # Every entry under dest/UserData is a real dir/file, never a symlink.
            for dirpath, dirnames, filenames in os.walk(dest / "UserData"):
                for name in dirnames + filenames:
                    path = Path(dirpath) / name
                    self.assertFalse(path.is_symlink(), str(path))
            self.assertEqual(
                (dest / "UserData/Shovas/Shovas.PLR").read_bytes(),
                b"STOCK_PROFILE")
            self.assertEqual(
                (dest / "UserData/Log_Dedicated/Results/stock.txt").read_bytes(),
                b"STOCK_RESULT")
            self.assertEqual(
                (dest / "UserData/Log/custom.log").read_bytes(), b"CUSTOM")
            self.assertFalse(
                (dest / "UserData/DedicatedServer.ini").read_bytes().startswith(
                    b"STOCK_SERVER_INI"))
            self.assertEqual(rs.assert_no_mutable_symlinks(dest), [])

            # Writes to the sandbox UserData subtree and Config.ini must not
            # touch stock; copied files from read-only stock are writable.
            self.assertEqual((dest / "Config.ini").read_bytes(),
                             b"VIDEOMODE=1\r\n")
            (dest / "Config.ini").write_bytes(b"VIDEOMODE=0\r\n")
            (dest / "UserData/Log_Dedicated/Results/new.txt").write_bytes(b"NEW")
            (dest / "UserData/Log_Dedicated/Results/stock.txt").write_bytes(
                b"MUTATED_RESULT")
            (dest / "UserData/Log/stock.log").write_bytes(b"MUTATED")
            (dest / "UserData/Shovas/Shovas.PLR").write_bytes(b"MUTATED_PROFILE")
            self.assertEqual(stock_config.read_bytes(), b"VIDEOMODE=1\r\n")
            self.assertEqual(stock_config.stat().st_mode & 0o777, 0o444)
            self.assertEqual(stock_results.read_bytes(), b"STOCK_RESULT")
            self.assertEqual(stock_log.read_bytes(), b"STOCK_LOG")
            self.assertEqual(stock_profile.read_bytes(), b"STOCK_PROFILE")
            self.assertEqual(stock_log.stat().st_mode & 0o777, 0o444)
            self.assertEqual(stock_profile.stat().st_mode & 0o777, 0o444)
            self.assertEqual(stock_results.stat().st_mode & 0o777, 0o444)

            # Injected symlinks anywhere under UserData are detected.
            evil = dest / "UserData/Log_Dedicated/Results/evil.txt"
            evil.symlink_to(stock_results)
            bad = rs.assert_no_mutable_symlinks(dest)
            self.assertIn(str(evil), bad)
            evil.unlink()
            log = dest / "UserData/Log"
            shutil = __import__("shutil")
            shutil.rmtree(log)
            log.symlink_to(user / "Log")
            bad = rs.assert_no_mutable_symlinks(dest)
            self.assertIn(str(log), bad)


if __name__ == "__main__":
    unittest.main()
