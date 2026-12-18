"""Quick-tier tests for the offline GTR2 Wine environment check/helper."""
import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import gtr2_wine_env as env  # noqa: E402


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


class Gtr2WineEnvTest(unittest.TestCase):
    def _fixture(self, root: Path):
        wine = root / "wine" / "bin" / "wine"
        wineserver = root / "wine" / "bin" / "wineserver"
        _write(wine, b"wine-binary-fixture")
        _write(wineserver, b"wineserver-fixture")
        manifest = root / "wine" / "share" / "gtr2-wine-build-manifest.json"
        _write(manifest, json.dumps({
            "wine_version": "11.22",
            "source_sha256": "a" * 64,
            "configure_archs": "i386,x86_64",
            "vulkan_configured": "SONAME_LIBVULKAN",
        }).encode())
        prefix = root / "prefix"
        _write(prefix / "user.reg", (
            "[Software\\\\Wine\\\\WineDbg] 1\n"
            '"AutoDebugger"=dword:00000000\n'
            '"ShowCrashDialog"=dword:00000000\n\n'
            "[Software\\\\Wine\\\\Drivers\\\\winealsa.drv] 1\n"
            '"ALSAOutputDevices"=str(7):"null\\0"\n\n'
            "[Software\\\\Wine\\\\Drivers] 1\n"
        ).encode())
        _write(prefix / "system.reg", (
            "[Software\\\\Microsoft\\\\Windows NT\\\\CurrentVersion\\\\AeDebug] 1\n"
            '"Auto"="1"\n'
            '"Debugger"="/bin/true %ld %ld"\n\n'
            "[Software\\\\Wow6432Node\\\\Microsoft\\\\Windows NT\\\\CurrentVersion\\\\AeDebug] 1\n"
            '"Auto"="1"\n'
            '"Debugger"="/bin/true %ld %ld"\n'
        ).encode())
        _write(prefix / "drive_c/windows/system32/d3d9.dll", b"prefix-builtin-d3d9")
        _write(prefix / "drive_c/windows/syswow64/d3d9.dll", b"prefix-builtin-d3d9-32")

        overlay = root / "overlay"
        overlay_hashes = {}
        for name in env.CANONICAL["overlay_sha256"]:
            data = f"overlay:{name}".encode()
            _write(overlay / name, data)
            overlay_hashes[name] = _sha(data)
        _write(overlay / "Config.ini", b"VIDEOMODE=1\r\nVIDEORAM=256\r\n")

        sandbox = root / "sandbox"
        for name in env.CANONICAL["overlay_sha256"]:
            _write(sandbox / name, (overlay / name).read_bytes())
        _write(sandbox / "Config.ini", (
            "VIDEOMODE=1\nVIDEORAM=256\nSHADERLEVEL=0\nFSAA=0\nVSYNC=0\n"
            "WINDOWEDMODE=0\nRUNBENCHMARKS=0\n"
        ).encode())
        exe_hashes = {}
        for name in ("GTR2.exe", "GTR2Config.exe", "GTR2Dedicated.exe"):
            data = f"exe:{name}".encode()
            _write(sandbox / name, data)
            exe_hashes[name] = _sha(data)
        _write(sandbox / "binkw32.dll", b"stock-bink")
        _write(sandbox / "dsetup.dll", b"stock-dsetup")
        (sandbox / "UserData").mkdir(parents=True, exist_ok=True)
        game_root = root / "game"
        for name in ("GTR2.exe", "GTR2Config.exe", "GTR2Dedicated.exe"):
            _write(game_root / name, (sandbox / name).read_bytes())
        expected = {
            "wine_binary_sha256": _sha(wine.read_bytes()),
            "wineserver_sha256": _sha(wineserver.read_bytes()),
            "wine_source_sha256": "a" * 64,
            "overlay_sha256": overlay_hashes,
            "stock_exe_sha256": exe_hashes,
            "dsetup_stock_sha256": _sha(b"stock-dsetup"),
        }
        expected_path = root / "expected.json"
        expected_path.write_text(json.dumps(expected), encoding="utf-8")
        args = env.build_parser().parse_args([
            "--wine-bin", str(wine), "--prefix", str(prefix),
            "--sandbox", str(sandbox), "--overlay", str(overlay),
            "--game-root", str(game_root),
            "--expected-manifest", str(expected_path),
            "--display", ":79",
        ])
        return args, expected, sandbox, overlay, prefix

    def test_parse_client_config_and_registry(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            cfg = Path(td) / "Config.ini"
            cfg.write_bytes(b"//[[gMa]]\r\nVIDEOMODE=1\r\nvideoram=256\r\n[SEC]\r\nSHADERLEVEL=3\r\n")
            self.assertEqual(env.parse_client_config(cfg), {
                "VIDEOMODE": "1", "VIDEORAM": "256", "SHADERLEVEL": "3"})
            args, _exp, _sandbox, _overlay, prefix = self._fixture(Path(td))
            reg = env.check_registry(prefix)
            self.assertTrue(reg["aedebug_native_noop"])
            self.assertTrue(reg["aedebug_wow6432_noop"])
            self.assertTrue(reg["winedbg_autodebugger_zero"])
            self.assertTrue(reg["winedbg_showcrashdialog_zero"])
            self.assertTrue(reg["alsa_output_devices_null"])
            self.assertFalse(reg["graphics_key_present"])

    def test_fixture_check_passes_with_mocked_direct_imports(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            args, expected, sandbox, overlay, _prefix = self._fixture(Path(td))

            def fake_imports(exe: Path):
                return env.CANONICAL["direct_imports"][exe.name]["required"] + [
                    "KERNEL32.dll", "USER32.dll"]
            with mock.patch.object(env, "direct_imports", side_effect=fake_imports):
                report = env.check_environment(args, expected)
            self.assertTrue(report["ok"], [c for c in report["checks"]
                                           if c["status"] == "fail"])
            by_id = {c["id"]: c for c in report["checks"]}
            for cid in ("prefix_registry", "overlay_files", "dxvk_d3d9",
                        "sandbox_config_real", "sandbox_full_copy",
                        "config_safe_values", "sandbox_runtime_dlls",
                        "stock_exe_hashes", "dll_case_collision",
                        "pe_direct_imports"):
                self.assertEqual(by_id[cid]["status"], "pass", cid)

            # Unsafe Config.ini symlink fails; injected symlink is caught.
            (sandbox / "Config.ini").unlink()
            (sandbox / "Config.ini").symlink_to(sandbox / "Config.ini.real")
            with mock.patch.object(env, "direct_imports", side_effect=fake_imports):
                report = env.check_environment(args, expected)
            ids = {c["id"]: c for c in report["checks"]}
            self.assertEqual(ids["sandbox_config_real"]["status"], "fail")
            self.assertFalse(report["ok"])

    def test_unsafe_config_visibility_and_mismatch_failures(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            args, expected, sandbox, overlay, prefix = self._fixture(Path(td))
            (sandbox / "Config.ini").write_bytes(b"VIDEOMODE=2\r\nVIDEORAM=256\r\n")
            _write(overlay / "d3d9.dll", b"wrong-dxvk")
            (prefix / "user.reg").write_text("[Software\\\\Wine\\\\WineDbg] 1\n", encoding="latin-1")

            def fake_imports(exe: Path):
                return env.CANONICAL["direct_imports"][exe.name]["required"]
            with mock.patch.object(env, "direct_imports", side_effect=fake_imports):
                report = env.check_environment(args, expected)
            ids = {c["id"]: c for c in report["checks"]}
            self.assertEqual(ids["config_safe_values"]["status"], "fail")
            self.assertEqual(ids["dxvk_d3d9"]["status"], "fail")
            self.assertEqual(ids["prefix_registry"]["status"], "fail")
            self.assertFalse(report["ok"])

    def test_dsetup_case_collision_fails_if_overlay_overwritten(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            args, expected, sandbox, overlay, _prefix = self._fixture(Path(td))
            _write(sandbox / "DSETUP.dll", b"stock-dsetup")
            (sandbox / "dsetup.dll").write_bytes(b"stock-dsetup")

            def fake_imports(exe: Path):
                return env.CANONICAL["direct_imports"][exe.name]["required"]
            with mock.patch.object(env, "direct_imports", side_effect=fake_imports):
                report = env.check_environment(args, expected)
            ids = {c["id"]: c for c in report["checks"]}
            self.assertEqual(ids["dll_case_collision"]["status"], "fail")
            self.assertIn("dsetup.dll", ids["dll_case_collision"]["detail"])

    def test_print_env_and_dry_run_do_not_execute_anything(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(env.main(["--print-env"]), 0)
        text = out.getvalue()
        self.assertIn('export WINEPREFIX="${TMPDIR:-/tmp}/opencode/gtr2_standalone_prefix"', text)
        self.assertIn("WINEDLLOVERRIDES", text)
        self.assertIn("d3d9=n;d3dx9_31=n", text)
        out = io.StringIO()
        with mock.patch.object(env.subprocess, "run", side_effect=AssertionError("must not execute")):
            with contextlib.redirect_stdout(out):
                self.assertEqual(env.main(["--dry-run", "--stage", "gtr2config"]), 0)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(env.main(["--dry-run", "--stage", "gtr2"]), 0)
        plan = out.getvalue()
        self.assertIn("GTR2Config.exe", plan)
        self.assertIn("ulimit -u 400", plan)
        self.assertIn("nice -n 5 ionice -c 2 -n 6", plan)
        self.assertIn("timeout -k 5", plan)
        self.assertNotIn("Traceback", plan)

    def test_cli_help_and_json_parseable(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            with self.assertRaises(SystemExit) as cm:
                env.main(["--help"])
        self.assertEqual(cm.exception.code, 0)
        self.assertIn("--check", out.getvalue())
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            args, expected, *_ = self._fixture(Path(td))
            argv = [
                "--check", "--json",
                "--wine-bin", str(args.wine_bin),
                "--prefix", str(args.prefix),
                "--sandbox", str(args.sandbox),
                "--overlay", str(args.overlay),
                "--game-root", str(args.game_root),
                "--expected-manifest", str(args.expected_manifest),
                "--display", ":79",
            ]

            def fake_imports(exe: Path):
                return env.CANONICAL["direct_imports"][exe.name]["required"]
            out = io.StringIO()
            with mock.patch.object(env, "direct_imports", side_effect=fake_imports):
                with contextlib.redirect_stdout(out):
                    rc = env.main(argv)
            self.assertEqual(rc, 0, out.getvalue())
            report = json.loads(out.getvalue())
            self.assertTrue(report["ok"])
            self.assertEqual(report["tool"], "gtr2_wine_env")
            self.assertTrue(any(c["id"] == "display" for c in report["checks"]))


if __name__ == "__main__":
    unittest.main()
