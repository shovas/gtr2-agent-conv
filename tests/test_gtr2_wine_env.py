"""Quick-tier tests for the offline GTR2 Wine environment check/helper."""
import contextlib
import hashlib
import io
import json
import os
import re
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

    def _archived_manifest(self, expected: dict) -> dict:
        return {
            "schema": "gtr2-wine-environment-manifest-v1",
            "wine": {
                "binary": {"sha256": expected["wine_binary_sha256"]},
                "wineserver": {"sha256": expected["wineserver_sha256"]},
                "wine_source_sha256": expected["wine_source_sha256"],
            },
            "overlay": {
                "canonical_dll_sha256": dict(expected["overlay_sha256"]),
            },
            "sandbox": {
                "key_files": {
                    **{name: {"sha256": digest}
                       for name, digest in expected["stock_exe_sha256"].items()},
                    "dsetup.dll_stock_lowercase": {
                        "sha256": expected["dsetup_stock_sha256"]},
                },
            },
        }

    def _fake_imports(self, exe: Path):
        return env.CANONICAL["direct_imports"][exe.name]["required"]

    def test_bootstrap_build_manifest_vulkan_boolean_or_string(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            args, expected, *_ = self._fixture(Path(td))
            manifest = Path(td) / "wine" / "share" / "gtr2-wine-build-manifest.json"
            base = json.loads(manifest.read_text())
            cases = [
                (True, "pass"),
                ("SONAME_LIBVULKAN defined in include/config.h", "pass"),
                (False, "fail"),
                (None, "fail"),
                ("", "fail"),
                ("   ", "fail"),
            ]
            for value, want in cases:
                data = dict(base)
                if value is None:
                    data.pop("vulkan_configured", None)
                else:
                    data["vulkan_configured"] = value
                manifest.write_text(json.dumps(data), encoding="utf-8")
                with self.subTest(value=value):
                    with mock.patch.object(env, "direct_imports",
                                           side_effect=self._fake_imports):
                        report = env.check_environment(args, expected)
                    ids = {c["id"]: c for c in report["checks"]}
                    self.assertEqual(ids["wine_build_manifest"]["status"], want)

    def test_expected_manifest_archived_schema_passes_and_verifies(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            args, expected, sandbox, overlay, _prefix = self._fixture(root)
            archive = root / "archive_manifest.json"
            archive.write_text(json.dumps(self._archived_manifest(expected)),
                               encoding="utf-8")
            adapted = env.load_expected(archive)
            self.assertEqual(adapted["wine_binary_sha256"],
                             expected["wine_binary_sha256"])
            self.assertEqual(adapted["overlay_sha256"],
                             expected["overlay_sha256"])
            self.assertEqual(adapted["stock_exe_sha256"],
                             expected["stock_exe_sha256"])
            self.assertEqual(adapted["dsetup_stock_sha256"],
                             expected["dsetup_stock_sha256"])
            empty = env.check_environment(args, adapted)
            self.assertFalse(empty["ok"])

            args_archive = env.build_parser().parse_args([
                "--wine-bin", str(args.wine_bin), "--prefix", str(args.prefix),
                "--sandbox", str(sandbox), "--overlay", str(overlay),
                "--game-root", str(args.game_root),
                "--expected-manifest", str(archive), "--display", ":79",
            ])
            with mock.patch.object(env, "direct_imports",
                                   side_effect=self._fake_imports):
                report = env.check_environment(args_archive)
            self.assertTrue(report["ok"], [c for c in report["checks"]
                                           if c["status"] == "fail"])

            # Tampering with hashes in the archived manifest must fail checks.
            tampered_cases = [
                ("overlay_files", lambda m: m["overlay"]["canonical_dll_sha256"].__setitem__(
                    "d3dx9_24.dll", "0" * 64)),
                ("dxvk_d3d9", lambda m: m["overlay"]["canonical_dll_sha256"].__setitem__(
                    "d3d9.dll", "1" * 64)),
                ("wine_binary", lambda m: m["wine"]["binary"].__setitem__("sha256", "2" * 64)),
                ("stock_exe_hashes", lambda m: m["sandbox"]["key_files"]["GTR2.exe"].__setitem__(
                    "sha256", "3" * 64)),
                ("dll_case_collision", lambda m: m["sandbox"]["key_files"][
                    "dsetup.dll_stock_lowercase"].__setitem__("sha256", "4" * 64)),
            ]
            for check_id, mutate in tampered_cases:
                data = self._archived_manifest(expected)
                mutate(data)
                archive.write_text(json.dumps(data), encoding="utf-8")
                with self.subTest(check=check_id):
                    with mock.patch.object(env, "direct_imports",
                                           side_effect=self._fake_imports):
                        bad = env.check_environment(args_archive)
                    ids = {c["id"]: c for c in bad["checks"]}
                    self.assertEqual(ids[check_id]["status"], "fail", check_id)
                    self.assertFalse(bad["ok"])

    def test_expected_manifest_fail_closed_and_clean_errors(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            args, expected, *_ = self._fixture(root)
            archives = [
                ("missing_overlay_dll",
                 lambda d: d["overlay"]["canonical_dll_sha256"].pop("d3dx9_31.dll")),
                ("missing_wine_sha",
                 lambda d: d["wine"]["binary"].pop("sha256")),
                ("missing_dsetup_key",
                 lambda d: d["sandbox"]["key_files"].pop("dsetup.dll_stock_lowercase")),
                ("malformed_sha",
                 lambda d: d["overlay"]["canonical_dll_sha256"].__setitem__(
                     "d3d9.dll", "not-a-sha")),
                ("missing_stock_exe",
                 lambda d: d["sandbox"]["key_files"].pop("GTR2.exe")),
            ]
            for label, mutate in archives:
                data = self._archived_manifest(expected)
                mutate(data)
                path = root / f"{label}.json"
                path.write_text(json.dumps(data), encoding="utf-8")
                with self.subTest(label=label):
                    with self.assertRaises(env.ExpectedManifestError):
                        env.load_expected(path)
                    out, err = io.StringIO(), io.StringIO()
                    with contextlib.redirect_stdout(out), \
                            contextlib.redirect_stderr(err):
                        rc = env.main(["--check", "--expected-manifest", str(path)])
                    self.assertEqual(rc, 2)
                    self.assertIn("expected manifest error", err.getvalue())
                    self.assertNotIn("Traceback", err.getvalue())
                    self.assertEqual(out.getvalue(), "")

            # Flat format missing keys / invalid JSON / missing path / non-object.
            path = root / "flat_missing.json"
            path.write_text(json.dumps({"wine_binary_sha256": expected[
                "wine_binary_sha256"]}), encoding="utf-8")
            with self.assertRaises(env.ExpectedManifestError):
                env.load_expected(path)
            bad_json = root / "bad.json"
            bad_json.write_text("{not json", encoding="utf-8")
            with self.assertRaises(env.ExpectedManifestError):
                env.load_expected(bad_json)
            non_obj = root / "array.json"
            non_obj.write_text("[]", encoding="utf-8")
            with self.assertRaises(env.ExpectedManifestError):
                env.load_expected(non_obj)
            for target in (root / "does_not_exist.json", bad_json, non_obj):
                err = io.StringIO()
                with contextlib.redirect_stderr(err):
                    rc = env.main(["--check", "--expected-manifest", str(target)])
                self.assertEqual(rc, 2, target)
                self.assertIn("expected manifest error", err.getvalue())
                self.assertNotIn("Traceback", err.getvalue())

    def test_symlinked_sandbox_fails_overall(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            args, expected, sandbox, overlay, _prefix = self._fixture(root)
            (sandbox / "GameData").mkdir()
            (sandbox / "GameData" / "dummy").write_bytes(b"x")
            link = sandbox / "linked_dir"
            link.symlink_to(sandbox / "GameData")
            with mock.patch.object(env, "direct_imports",
                                   side_effect=self._fake_imports):
                report = env.check_environment(args, expected)
            ids = {c["id"]: c for c in report["checks"]}
            self.assertEqual(ids["sandbox_full_copy"]["status"], "fail")
            self.assertIn("linked_dir", ids["sandbox_full_copy"]["samples"])
            self.assertFalse(report["ok"])
            linked_file = sandbox / "linked_file.bin"
            link.unlink()
            linked_file.symlink_to(sandbox / "GTR2.exe")
            with mock.patch.object(env, "direct_imports",
                                   side_effect=self._fake_imports):
                report = env.check_environment(args, expected)
            ids = {c["id"]: c for c in report["checks"]}
            self.assertEqual(ids["sandbox_full_copy"]["status"], "fail")
            self.assertFalse(report["ok"])

    def test_symlinked_overlay_fails_overall(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            args, expected, sandbox, overlay, _prefix = self._fixture(root)
            extra = overlay / "extra_link.dll"
            extra.symlink_to(overlay / "d3d9.dll")
            with mock.patch.object(env, "direct_imports",
                                   side_effect=self._fake_imports):
                report = env.check_environment(args, expected)
            ids = {c["id"]: c for c in report["checks"]}
            self.assertEqual(ids["overlay_symlinks"]["status"], "fail")
            self.assertIn("extra_link.dll", ids["overlay_symlinks"]["samples"])
            self.assertFalse(report["ok"])
            # Required DLL replaced by an in-overlay symlink with same bytes.
            extra.unlink()
            real = root / "real_d3dx9_24.dll"
            real.write_bytes((overlay / "d3dx9_24.dll").read_bytes())
            (overlay / "d3dx9_24.dll").unlink()
            (overlay / "d3dx9_24.dll").symlink_to(real)
            with mock.patch.object(env, "direct_imports",
                                   side_effect=self._fake_imports):
                report = env.check_environment(args, expected)
            ids = {c["id"]: c for c in report["checks"]}
            self.assertEqual(ids["overlay_symlinks"]["status"], "fail")
            self.assertFalse(report["ok"])

    def test_bootstrap_script_manifest_schema_matches_helper(self):
        script = (ROOT / "tools/bootstrap_wine_runtime.sh").read_text(encoding="utf-8")
        self.assertIn('"build_jobs": $JOBS', script)
        self.assertIn('"configure_flags":', script)
        self.assertIn('"${CONFIGURE_FLAGS[@]}"', script)
        self.assertIn('${CONFIGURE_FLAGS[*]}', script)
        self.assertNotIn('"vulkan_configured": true', script)
        self.assertRegex(
            script, r'"vulkan_configured": "[^"\n]+",')
        # The emitted evidence string/boolean true matches helper acceptance.
        self.assertIn('SONAME_LIBVULKAN', script)

    def test_list_required_overlay_and_no_execution(self):
        out = io.StringIO()
        with mock.patch.object(env.subprocess, "run",
                               side_effect=AssertionError("must not execute")):
            with contextlib.redirect_stdout(out):
                self.assertEqual(env.main(["--list-required"]), 0)
        lines = [ln for ln in out.getvalue().splitlines() if ln.strip()]
        self.assertEqual(len(lines), len(env.CANONICAL["overlay_sha256"]))
        parsed = {}
        for line in lines:
            digest, name = line.split("  ", 1)
            self.assertRegex(digest, r"^[0-9a-f]{64}$")
            parsed[name] = digest
        self.assertEqual(parsed, env.CANONICAL["overlay_sha256"])
        for i in range(24, 44):
            self.assertIn(f"d3dx9_{i}.dll", parsed)
        self.assertIn("DSETUP.dll", parsed)
        self.assertIn("d3dcompiler_43.dll", parsed)


if __name__ == "__main__":
    unittest.main()
