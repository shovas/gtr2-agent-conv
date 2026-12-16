#!/usr/bin/env python3
"""Layered capability probes for a standalone Wine runtime.

This is deliberately independent of GTR2: it identifies the first failing
runtime layer (loader, prefix, 32/64-bit PE, GDI/X11, Vulkan, D3D9, D3DX9,
audio, DirectInput, shared memory, debug API) with bounded runs and a JSON
report. The Windows probe sources live in ``tools/wine_probes/`` and are built
with MinGW-w64 into scratch; binaries are never committed.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROBE_SOURCE = ROOT / "tools" / "wine_probes" / "wine_probe.cpp"
DEFAULT_WINE = str(Path.home() / "wine-11.22-vulkan" / "bin" / "wine")
ARCHES = ("32", "64")
DEFAULT_STAGES = [
    "loader", "version", "prefix", "arch", "gdi", "x11", "vk",
    "d3d9", "d3dx9", "dsound", "dinput", "shm", "debug",
]
# Optional GTR2 stages are only run when requested with --gtr2-sandbox.
GTR2_STAGES = ("gtr2config", "gtr2client")
# Map probe executable arguments to the stages that execute them.
NAMED_STAGES = {"loader", "version", "prefix", "arch", "gdi", "x11", "vk",
                "d3d9", "d3dx9", "dsound", "dinput", "shm", "debug"} | set(GTR2_STAGES)


class ProbeError(RuntimeError):
    pass


def _tmp_root() -> Path:
    return Path(os.environ.get("TMPDIR") or "/tmp") / "opencode"


def _find_compiler(arch: str) -> str | None:
    env_key = f"WINE_PROBE_MINGW{arch}"
    if os.environ.get(env_key):
        return os.environ[env_key]
    prefix = "i686-w64-mingw32" if arch == "32" else "x86_64-w64-mingw32"
    name = f"{prefix}-g++"
    found = shutil.which(name)
    if found:
        return found
    for candidate in (Path.home() / "wine-deps" / "usr" / "bin" / name,
                      Path("/usr/bin") / name):
        if candidate.exists():
            return str(candidate)
    return None


def _process_limit_preexec():
    try:
        import resource
        soft, hard = resource.getrlimit(resource.RLIMIT_NPROC)
        if soft == resource.RLIM_INFINITY or soft > 400:
            resource.setrlimit(resource.RLIMIT_NPROC, (min(400, hard), hard))
    except Exception:
        pass


def _nice_prefix() -> list[str]:
    cmd: list[str] = []
    if shutil.which("nice"):
        cmd += ["nice", "-n", "10"]
    if shutil.which("ionice"):
        cmd += ["ionice", "-c", "3"]
    return cmd


def _bounded_cmd(cmd: list[str], timeout: float) -> list[str]:
    prefix = _nice_prefix()
    if shutil.which("timeout"):
        prefix += ["timeout", "-k", "5", f"{timeout:g}"]
    return prefix + cmd


def _parse_kv(text: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in text.splitlines():
        m = re.match(r"^([A-Za-z0-9_]+)=(.*)$", line.strip())
        if m:
            values[m.group(1)] = m.group(2)
    return values


def _start_xvfb(log_path: Path) -> tuple[subprocess.Popen, str]:
    if not shutil.which("Xvfb"):
        raise ProbeError("Xvfb not found")
    rfd, wfd = os.pipe()
    log = log_path.open("wb")
    proc = subprocess.Popen(
        ["Xvfb", "-displayfd", str(wfd), "-screen", "0", "1024x768x24", "-nolisten", "tcp"],
        pass_fds=(wfd,), stdout=log, stderr=subprocess.STDOUT,
    )
    os.close(wfd)
    try:
        import select
        ready, _, _ = select.select([rfd], [], [], 8)
        if not ready:
            raise ProbeError("Xvfb did not report a display within 8 s")
        raw = os.read(rfd, 64).decode("ascii", "replace").strip()
        if not raw.isdigit():
            raise ProbeError(f"Xvfb displayfd returned {raw!r}")
        display = f":{raw}"
    except Exception:
        proc.kill()
        proc.wait(timeout=5)
        raise
    finally:
        os.close(rfd)
    # Wait for the socket to become usable.
    deadline = time.time() + 5
    while time.time() < deadline:
        check = subprocess.run(["xdpyinfo", "-display", display],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if check.returncode == 0:
            return proc, display
        time.sleep(0.1)
    proc.terminate()
    raise ProbeError(f"Xvfb {display} did not accept xdpyinfo")


class RuntimeProbe:
    def __init__(self, args):
        self.args = args
        self.wine = Path(args.wine_bin).expanduser()
        if not self.wine.exists() and shutil.which(args.wine_bin):
            self.wine = Path(shutil.which(args.wine_bin))
        self.wineserver = Path(args.wineserver_bin).expanduser() if args.wineserver_bin else self.wine.parent / "wineserver"
        self._root_is_temp = args.work_dir is None
        self.root = Path(args.work_dir).expanduser().resolve() if args.work_dir else Path(
            tempfile.mkdtemp(prefix="wine-probe-", dir=str(_tmp_root() if _tmp_root().exists() else None))
        )
        self.root.mkdir(parents=True, exist_ok=True)
        self.prefix = Path(args.prefix).expanduser().resolve() if args.prefix else self.root / "prefix"
        self.evidence = Path(args.evidence_dir).expanduser().resolve() if args.evidence_dir else None
        if self.evidence:
            self.evidence.mkdir(parents=True, exist_ok=True)
        self.probes: dict[str, Path] = {}
        self.xvfb: subprocess.Popen | None = None
        self.display: str | None = args.display
        self.results: list[dict] = []
        self.env_base = os.environ.copy()
        self.env_base.update({
            "WINEPREFIX": str(self.prefix),
            "WINEDEBUG": args.winedebug,
            "WINEDLLOVERRIDES": "mscoree,mshtml=",
            "WINEARCH": "",
        })
        self.env_base.pop("WINEARCH", None)
        self.overlay = Path(args.overlay_dir).expanduser().resolve() if args.overlay_dir else None
        self.dxvk_dll = Path(args.dxvk_dll).expanduser().resolve() if args.dxvk_dll else None
        self.gtr2_sandbox = Path(args.gtr2_sandbox).expanduser().resolve() if args.gtr2_sandbox else None
        self.gtr2_overrides = args.gtr2_overrides

    # -- lifecycle -----------------------------------------------------
    def start_display(self):
        if self.display:
            return
        self.xvfb, self.display = _start_xvfb(self.root / "xvfb.log")
        if self.evidence:
            shutil.copyfile(self.root / "xvfb.log", self.evidence / "xvfb.log")

    def close(self):
        self._kill_wineserver()
        if self.xvfb is not None:
            self.xvfb.terminate()
            try:
                self.xvfb.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.xvfb.kill()
        if not self.args.keep and self._root_is_temp:
            shutil.rmtree(self.root, ignore_errors=True)

    def _kill_wineserver(self):
        if not self.wineserver.exists():
            return
        env = self.env_base.copy()
        try:
            subprocess.run(
                _nice_prefix() + [str(self.wineserver), "-k"],
                env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                timeout=10, preexec_fn=_process_limit_preexec,
            )
        except Exception:
            pass

    # -- build / run helpers ------------------------------------------
    def build_probes(self):
        if not PROBE_SOURCE.exists():
            raise ProbeError(f"probe source missing: {PROBE_SOURCE}")
        for arch in ARCHES:
            compiler = _find_compiler(arch)
            if not compiler:
                continue
            exe = self.root / f"wine_probe{arch}.exe"
            cmd = [compiler, "-O2", "-Wall", "-static", "-o", str(exe), str(PROBE_SOURCE),
                   "-lole32", "-luuid", "-ldxguid", "-ldinput8", "-luser32", "-lgdi32"]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            if proc.returncode != 0:
                raise ProbeError(f"probe build failed for {arch}: {proc.stderr[-1500:]}")
            self.probes[arch] = exe
        if not self.probes:
            raise ProbeError("no MinGW-w64 C++ compiler found")
        if self.overlay:
            for name in ("d3dx9_43.dll", "d3dx9_42.dll"):
                src = self.overlay / name
                if src.exists() and not (self.root / name).exists():
                    shutil.copy2(src, self.root / name)
        if self.dxvk_dll:
            if not self.dxvk_dll.exists():
                raise ProbeError(f"DXVK d3d9 DLL missing: {self.dxvk_dll}")
            shutil.copy2(self.dxvk_dll, self.root / "d3d9.dll")

    def _env(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        env = self.env_base.copy()
        if self.display:
            env["DISPLAY"] = self.display
        if extra:
            env.update(extra)
        return env

    def _run_command(self, cmd: list[str], timeout: float, env: dict[str, str] | None = None):
        started = time.time()
        proc = subprocess.run(
            _bounded_cmd(cmd, timeout), env=env or self._env(),
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            errors="replace", preexec_fn=_process_limit_preexec,
        )
        return proc, time.time() - started

    def run_probe(self, arch: str, *probe_args: str, timeout: float | None = None,
                  extra_env: dict[str, str] | None = None):
        exe = self.probes.get(arch)
        if not exe:
            return {"passed": False, "error": f"no {arch}-bit probe binary", "raw": "", "kv": {}}
        wine_args = [str(self.wine), str(exe), *probe_args]
        proc, dur = self._run_command(wine_args, timeout or self.args.timeout, self._env(extra_env))
        kv = _parse_kv(proc.stdout)
        return {
            "passed": proc.returncode == 0,
            "returncode": proc.returncode,
            "duration_s": round(dur, 3),
            "raw": proc.stdout[-4000:],
            "kv": kv,
        }

    def configure_prefix_safety(self):
        """Disable auto-debugger storms and choose a null ALSA sink for probes."""
        reg_adds = [
            (r"HKLM\Software\Microsoft\Windows NT\CurrentVersion\AeDebug", "Debugger", "REG_SZ", "/bin/true %ld %ld"),
            (r"HKLM\Software\Wow6432Node\Microsoft\Windows NT\CurrentVersion\AeDebug", "Debugger", "REG_SZ", "/bin/true %ld %ld"),
            (r"HKCU\Software\Wine\WineDbg", "AutoDebugger", "REG_DWORD", "0"),
            (r"HKCU\Software\Wine\WineDbg", "ShowCrashDialog", "REG_DWORD", "0"),
            (r"HKCU\Software\Wine\Drivers\winealsa.drv", "ALSAOutputDevices", "REG_MULTI_SZ", "null"),
        ]
        for key, value, typ, data in reg_adds:
            try:
                self._run_command(
                    [str(self.wine), "reg", "add", key, "/v", value, "/t", typ, "/d", data, "/f"],
                    timeout=20,
                )
            except Exception:
                pass

    # -- stages --------------------------------------------------------
    def stage_loader(self):
        if not self.wine.exists():
            return {"passed": False, "error": f"wine binary not found: {self.wine}"}
        findings = {}
        for label, path in (("wine", self.wine), ("wineserver", self.wineserver)):
            if not path.exists():
                findings[label] = {"exists": False}
                continue
            ldd = subprocess.run(["ldd", str(path)], capture_output=True, text=True, timeout=20)
            missing = [ln.strip() for ln in ldd.stdout.splitlines() if "not found" in ln]
            findings[label] = {"exists": True, "missing_libs": missing}
        # Vulkan support is proven by the runtime `vk` stage; winevulkan.so may
        # load the Vulkan loader dynamically, so ELF NEEDED entries are not a
        # reliable build-config check on their own.
        vk_unix = self.wine.parent.parent / "lib" / "wine" / "x86_64-unix" / "winevulkan.so"
        ok = findings["wine"].get("exists") and findings["wineserver"].get("exists") \
            and not findings["wine"].get("missing_libs") and not findings["wineserver"].get("missing_libs")
        return {"passed": bool(ok), "details": findings,
                "winevulkan_unix_present": vk_unix.exists()}

    def stage_version(self):
        if not self.wine.exists():
            return {"passed": False, "error": f"wine binary not found: {self.wine}"}
        proc = subprocess.run([str(self.wine), "--version"], capture_output=True, text=True,
                              timeout=20, env=self._env())
        out = (proc.stdout + proc.stderr).strip()
        version = out.splitlines()[0] if out else ""
        return {"passed": proc.returncode == 0 and version.lower().startswith("wine"),
                "version": version, "returncode": proc.returncode}

    def stage_prefix(self):
        # First run creates the prefix. Keep display available for wineboot.
        proc, dur = self._run_command(
            [str(self.wine), "cmd", "/c", "ver"], timeout=self.args.prefix_timeout,
        )
        out = proc.stdout
        windows = [ln.strip() for ln in out.splitlines() if "Microsoft Windows" in ln]
        if proc.returncode != 0 or not windows:
            return {"passed": False, "returncode": proc.returncode, "duration_s": round(dur, 3),
                    "raw": out[-4000:]}
        self.configure_prefix_safety()
        # Verify prefix files and that the registry writes took effect.
        user_reg = self.prefix / "user.reg"
        system_reg = self.prefix / "system.reg"
        has_noop = False
        has_alsa = False
        if system_reg.exists():
            has_noop = "/bin/true %ld %ld" in system_reg.read_text(errors="replace")
        if user_reg.exists():
            text = user_reg.read_text(errors="replace")
            has_alsa = "ALSAOutputDevices" in text
        return {"passed": True, "returncode": proc.returncode,
                "duration_s": round(dur, 3), "windows_version": windows[0],
                "prefix": str(self.prefix), "aedebug_noop": has_noop,
                "alsa_null_configured": has_alsa, "raw": out[-2000:]}

    def _stage_arches(self, mode: str, args: tuple[str, ...], check,
                      extra_env: dict[str, str] | None = None):
        if not self.probes:
            return {"passed": False, "error": "no probe binaries built"}
        per_arch = {}
        ok = True
        for arch in ARCHES:
            res = self.run_probe(arch, mode, *args, extra_env=extra_env)
            passed = bool(res.get("passed")) and bool(check(res))
            res["passed"] = passed
            per_arch[arch] = res
            ok = ok and passed
        return {"passed": ok, "arches": per_arch}

    def stage_arch(self):
        if not self.probes:
            return {"passed": False, "error": "no probe binaries built"}
        by_arch = {}
        ok = True
        for arch in ARCHES:
            res = self.run_probe(arch, "arch")
            passed = bool(res.get("passed")) and res["kv"].get("arch") == arch
            res["passed"] = passed
            by_arch[arch] = res
            ok = ok and passed
        return {"passed": ok, "arches": by_arch}

    def stage_gdi(self):
        def check(r):
            kv = r["kv"]
            return kv.get("gdi_ok") == "1" and kv.get("gdi_stock") == "1"
        return self._stage_arches("gdi", (str(self.args.hold_ms),), check)

    def stage_x11(self):
        # Run one longer-lived GDI window asynchronously, locate it with xwininfo,
        # and capture a real screenshot to prove the present/display path.
        if not self.probes.get("64") and not self.probes.get("32"):
            return {"passed": False, "error": "no probe binaries built"}
        arch = "64" if self.probes.get("64") else "32"
        exe = self.probes[arch]
        env = self._env()
        shot = self.root / "x11-probe.png"
        log_path = self.root / "x11-probe.log"
        with log_path.open("w") as log:
            proc = subprocess.Popen(
                _bounded_cmd([str(self.wine), str(exe), "gdi", "3000"], self.args.timeout),
                env=env, stdout=log, stderr=subprocess.STDOUT, text=True,
                preexec_fn=_process_limit_preexec,
            )
            tree = ""
            deadline = time.time() + 12
            found = False
            while time.time() < deadline:
                if proc.poll() is not None:
                    break
                q = subprocess.run(["xwininfo", "-display", self.display or ":0", "-root", "-tree"],
                                   capture_output=True, text=True, timeout=10)
                tree = q.stdout
                if "WineCapabilityProbe" in tree:
                    found = True
                    break
                time.sleep(0.15)
            captured = False
            colors = 0
            if found:
                cap = subprocess.run(["import", "-display", self.display or ":0", "-window", "root", str(shot)],
                                     capture_output=True, text=True, timeout=20)
                captured = cap.returncode == 0 and shot.exists() and shot.stat().st_size > 0
                if captured and shutil.which("identify"):
                    ident = subprocess.run(["identify", "-format", "%k", str(shot)],
                                           capture_output=True, text=True, timeout=20)
                    try:
                        colors = int(ident.stdout.strip())
                    except ValueError:
                        colors = 0
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)
            raw = log_path.read_text(errors="replace")[-2000:]
        if self.evidence and shot.exists():
            shutil.copy2(shot, self.evidence / "x11-probe.png")
        passed = found and captured and colors > 2 and proc.returncode == 0
        return {"passed": passed, "arch": arch, "window_found": found,
                "screenshot_captured": captured, "screenshot_colors": colors,
                "window_returncode": proc.returncode, "tree_excerpt": tree[-1500:], "raw": raw}

    def stage_vk(self):
        extra = {}
        if self.args.vk_icd:
            extra["VK_ICD_FILENAMES"] = self.args.vk_icd
        elif os.environ.get("VK_ICD_FILENAMES"):
            extra["VK_ICD_FILENAMES"] = os.environ["VK_ICD_FILENAMES"]
        def check(r):
            return r["kv"].get("vk_ok") == "1" and int(r["kv"].get("vk_physical_devices", "0") or 0) > 0
        return self._stage_arches("vk", (), check, extra_env=extra)

    def stage_d3d9(self):
        extra = {}
        if self.dxvk_dll:
            extra["WINEDLLOVERRIDES"] = "mscoree,mshtml=;d3d9=n,b"
            extra["DXVK_LOG_PATH"] = str(self.root / "dxvk_logs")
            extra["DXVK_LOG_LEVEL"] = "info"
            Path(extra["DXVK_LOG_PATH"]).mkdir(parents=True, exist_ok=True)
        def check(r):
            return r["kv"].get("d3d9_ok") == "1"
        # run_probe accepts extra_env through _stage_arches? Extend inline here.
        per_arch = {}
        ok = True
        by_arch = {}
        for arch in ARCHES:
            res = self.run_probe(arch, "d3d9", extra_env=extra)
            passed = bool(res.get("passed")) and check(res)
            res["passed"] = passed
            by_arch[arch] = res
            ok = ok and passed
        result = {"passed": ok, "arches": by_arch, "mode": "dxvk" if self.dxvk_dll else "builtin"}
        if self.dxvk_dll:
            logs = list((self.root / "dxvk_logs").glob("*.log")) if (self.root / "dxvk_logs").exists() else []
            result["dxvk_logs"] = [str(p) for p in logs]
            if self.evidence:
                for p in logs:
                    shutil.copy2(p, self.evidence / p.name)
        return result

    def stage_d3dx9(self):
        def check(r):
            return r["kv"].get("d3dx9_ok") == "1"
        extra = {"WINEDLLOVERRIDES": "mscoree,mshtml=;d3dx9_43=n,b"} if (self.overlay and (self.root / "d3dx9_43.dll").exists()) else None
        by_arch = {}
        ok = True
        for arch in ARCHES:
            res = self.run_probe(arch, "d3dx9", "d3dx9_43.dll", extra_env=extra)
            passed = bool(res.get("passed")) and check(res)
            res["passed"] = passed
            by_arch[arch] = res
            ok = ok and passed
        return {"passed": ok, "arches": by_arch,
                "native_dll_present": bool(self.overlay and (self.root / "d3dx9_43.dll").exists())}

    def stage_dsound(self):
        def check(r):
            return r["kv"].get("dsound_ok") == "1"
        return self._stage_arches("dsound", (), check)

    def stage_dinput(self):
        def check(r):
            return r["kv"].get("dinput_ok") == "1"
        return self._stage_arches("dinput", (), check)

    def stage_shm(self):
        def check(r):
            return r["kv"].get("shm_ok") == "1"
        return self._stage_arches("shm", (), check)

    def stage_debug(self):
        def check(r):
            return r["kv"].get("debug_ok") == "1"
        return self._stage_arches("debug", (), check)

    # -- optional GTR2 stages -----------------------------------------
    def _window_stage(self, game_exe: Path, title_pattern: str, extra_args: list[str],
                      timeout: float, screenshot_name: str, settle_seconds: float = 2.0):
        if not self.gtr2_sandbox:
            return {"passed": False, "error": "gtr2 stage requires --gtr2-sandbox DIR"}
        exe = self.gtr2_sandbox / game_exe
        if not exe.exists():
            return {"passed": False, "error": f"{exe} not found"}
        shot = self.root / screenshot_name
        log_path = self.root / f"{screenshot_name}.log"
        extra_env = {"WINEDLLOVERRIDES": self.gtr2_overrides} if self.gtr2_overrides else None
        env = self._env(extra_env)
        with log_path.open("w") as log:
            proc = subprocess.Popen(
                _bounded_cmd([str(self.wine), str(exe), *extra_args], timeout),
                env=env, stdout=log, stderr=subprocess.STDOUT, text=True,
                preexec_fn=_process_limit_preexec, start_new_session=True,
                cwd=str(self.gtr2_sandbox),
            )
            found = False
            tree = ""
            deadline = time.time() + min(timeout, 25.0)
            while time.time() < deadline:
                if proc.poll() is not None:
                    break
                q = subprocess.run(["xwininfo", "-display", self.display or ":0", "-root", "-tree"],
                                   capture_output=True, text=True, timeout=10)
                tree = q.stdout
                if re.search(title_pattern, tree):
                    found = True
                    break
                time.sleep(0.25)
            # Let the client paint/initialize briefly after the window appears.
            if found:
                time.sleep(min(settle_seconds, max(0.0, timeout - 2.0)))
            captured = False
            colors = 0
            if found:
                cap = subprocess.run(["import", "-display", self.display or ":0", "-window", "root", str(shot)],
                                     capture_output=True, text=True, timeout=20)
                captured = cap.returncode == 0 and shot.exists() and shot.stat().st_size > 0
                if captured and shutil.which("identify"):
                    ident = subprocess.run(["identify", "-format", "%k", str(shot)],
                                           capture_output=True, text=True, timeout=20)
                    try:
                        colors = int(ident.stdout.strip())
                    except ValueError:
                        colors = 0
            alive = proc.poll() is None
            if self.evidence and shot.exists():
                shutil.copy2(shot, self.evidence / shot.name)
            if self.evidence and log_path.exists():
                shutil.copy2(log_path, self.evidence / log_path.name)
            # Stop the whole timeout/wine process group so no helper survives.
            try:
                os.killpg(proc.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                proc.wait(timeout=5)
            raw = log_path.read_text(errors="replace")[-2500:]
        return {"passed": found and captured and colors > 1, "window_found": found,
                "screenshot_captured": captured, "screenshot_colors": colors,
                "process_alive_at_check": alive, "tree_excerpt": tree[-1500:],
                "raw": raw, "sandbox": str(self.gtr2_sandbox)}

    def stage_gtr2config(self):
        res = self._window_stage(
            Path("GTR2Config.exe"), r'"GTR2 Configuration"|"GTR2Config"',
            [], min(self.args.timeout, 25.0), "gtr2config-probe.png", settle_seconds=1.5,
        )
        res["passed"] = bool(res.get("window_found") and res.get("screenshot_captured")
                             and res.get("screenshot_colors", 0) > 1)
        return res

    def stage_gtr2client(self):
        # Stock client execution/window check only; session entry/driving are
        # separate bounded acceptance steps using gtr2_x11_nav/gtr2_drive_linux.
        res = self._window_stage(
            Path("GTR2.exe"), r'"GTR2"',
            [], max(self.args.timeout, 45.0), "gtr2client-probe.png", settle_seconds=9.0,
        )
        res["passed"] = bool(res.get("window_found") and res.get("screenshot_captured")
                             and res.get("screenshot_colors", 0) > 1)
        return res

    # -- orchestration -------------------------------------------------
    def run_stage(self, name: str):
        if name not in NAMED_STAGES:
            raise ProbeError(f"unknown stage: {name}")
        fn = getattr(self, f"stage_{name}")
        started = time.time()
        try:
            result = fn()
        except Exception as exc:  # keep report useful if a stage crashes
            result = {"passed": False, "error": f"{type(exc).__name__}: {exc}"}
        result["stage"] = name
        result["stage_duration_s"] = round(time.time() - started, 3)
        return result

    def run(self):
        if self.args.keep or self.args.work_dir or self.args.prefix:
            # work dir may be user-supplied; ensure it exists
            self.root.mkdir(parents=True, exist_ok=True)
        self.start_display()
        # Build probes once; failure is reported as a skip/fail only for stages that need them.
        build_error = None
        try:
            self.build_probes()
        except Exception as exc:
            build_error = str(exc)
        stages = self.args.stages.split(",") if self.args.stages else DEFAULT_STAGES
        stop = not self.args.continue_on_fail
        overall_ok = True
        for name in stages:
            name = name.strip()
            if not name:
                continue
            if build_error and name not in {"loader", "version", "prefix"}:
                result = {"stage": name, "passed": False, "error": f"probe build unavailable: {build_error}"}
            else:
                result = self.run_stage(name)
            if name in {"prefix", "arch"} and result.get("passed"):
                # Safety registry/display setup is already done in prefix stage.
                pass
            self.results.append(result)
            if not result.get("passed", False):
                overall_ok = False
                if stop:
                    break
        return overall_ok

    def report(self, overall_ok: bool) -> dict:
        return {
            "tool": "wine_runtime_probe",
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "wine_bin": str(self.wine),
            "wine_version": next((r.get("version") for r in self.results if r.get("stage") == "version"), None),
            "prefix": str(self.prefix),
            "display": self.display,
            "overall_ok": overall_ok,
            "stopped_early": not overall_ok and not self.args.continue_on_fail,
            "stages": self.results,
        }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--wine-bin", default=os.environ.get("WINE_BIN", DEFAULT_WINE))
    ap.add_argument("--wineserver-bin", default=None)
    ap.add_argument("--prefix", default=None, help="existing or new WINEPREFIX (default random scratch)")
    ap.add_argument("--work-dir", default=None, help="scratch directory for probes/report")
    ap.add_argument("--display", default=None, help="use an existing X display instead of private Xvfb")
    ap.add_argument("--stages", default="",
                    help="comma-separated subset of: " + ",".join(DEFAULT_STAGES + list(GTR2_STAGES)))
    ap.add_argument("--gtr2-sandbox", default=None,
                    help="isolated GTR2 sandbox dir for optional gtr2config/gtr2client stages")
    ap.add_argument("--gtr2-overrides", default=None,
                    help="WINEDLLOVERRIDES for optional GTR2 stages (e.g. native d3d9/d3dx9/mfc42)")
    ap.add_argument("--timeout", type=float, default=20.0, help="per-probe timeout seconds")
    ap.add_argument("--prefix-timeout", type=float, default=60.0)
    ap.add_argument("--hold-ms", type=int, default=1000)
    ap.add_argument("--keep", action="store_true", help="keep scratch work dir/prefix")
    ap.add_argument("--continue-on-fail", action="store_true")
    ap.add_argument("--overlay-dir", default=os.environ.get("GTR2_RUNTIME_OVERLAY"),
                    help="optional dir with native d3dx9_*.dll (e.g. restored runtime overlay)")
    ap.add_argument("--dxvk-dll", default=None, help="optional native DXVK d3d9.dll for D3D9 stage")
    ap.add_argument("--vk-icd", default=None, help="VK_ICD_FILENAMES value")
    ap.add_argument("--winedebug", default="-all")
    ap.add_argument("--json", default=None, help="write JSON report to this path")
    ap.add_argument("--evidence-dir", default=None, help="copy screenshots/logs here")
    args = ap.parse_args(argv)
    probe = RuntimeProbe(args)
    started = time.time()
    try:
        ok = probe.run()
    finally:
        report = probe.report(locals().get("ok", False))
        report["total_duration_s"] = round(time.time() - started, 3)
        probe.close()
    text = json.dumps(report, indent=2)
    if args.json:
        Path(args.json).write_text(text + "\n", encoding="utf-8")
    for st in report["stages"]:
        status = "PASS" if st.get("passed") else "FAIL"
        print(f"{status} {st.get('stage')} ({st.get('stage_duration_s', 0)}s)")
        if not st.get("passed"):
            detail = st.get("error") or st.get("raw") or ""
            if "arches" in st:
                for arch, res in st["arches"].items():
                    if not res.get("passed"):
                        print(f"  arch{arch}: rc={res.get('returncode')} {res.get('kv')}")
                        print("  " + (res.get("raw", "")[-500:].replace("\n", "\n  ")))
            elif detail:
                print("  " + str(detail)[-1000:].replace("\n", "\n  "))
    print(f"overall={'PASS' if report['overall_ok'] else 'FAIL'} stages={len(report['stages'])}")
    if not args.json:
        print(text)
    return 0 if report["overall_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
