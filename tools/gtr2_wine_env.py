#!/usr/bin/env python3
"""Offline checks/print helpers for GTR2 under standalone Wine 11.22 + DXVK.

This helper **never launches GTR2, GTR2Config, Wine, Xvfb, or a game process**
and never writes to the prefix, sandbox, overlay, or corpora. It performs
read-only environment/artifact checks for the canonical setup documented in
``docs/gtr2-wine-runtime-quickstart.md``:

* Wine 11.22 modern-WoW64 + Vulkan binary/wineserver/build manifest
  (``vulkan_configured`` may be a non-empty string or boolean ``true``)
* prefix safety registry (AeDebug no-op both hives, WineDbg
  AutoDebugger/ShowCrashDialog=0, winealsa.drv ALSAOutputDevices=null)
* full-copy sandbox/overlay files/hashes; **any symlink in the canonical
  sandbox or overlay FAILS** the check, and Config.ini/UserData must be real
* Config.ini safe values, stock/overlay ``DSETUP.dll``/``dsetup.dll`` case
  coexistence, PE direct imports, prefix-builtin vs game-dir DXVK distinction
* host tools/GPU/runtime permissions and dynamic driver identity

``--expected-manifest`` is fail-closed: it accepts the archived
``gtr2-wine-environment-manifest-v1`` schema or a flat/``expected`` hash object
and exits non-zero with a clean error when required keys are missing or
malformed. ``--list-required`` prints the complete required overlay DLL set as
``<sha256>  <name>`` lines suitable for ``sha256sum -c``.

Usage:
  python3 tools/gtr2_wine_env.py --check
  python3 tools/gtr2_wine_env.py --check --json
  python3 tools/gtr2_wine_env.py --print-env
  python3 tools/gtr2_wine_env.py --list-required
  python3 tools/gtr2_wine_env.py --dry-run --stage gtr2config

Paths are parameterized (``--wine-bin``/``--prefix``/``--sandbox``/``--overlay``/
``--game-root``) and default to the verified paths on this host; nothing is
tied to a particular user name.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TMP_OPENCODE = Path(os.environ.get("TMPDIR") or "/tmp") / "opencode"
DEFAULT_WINE = Path.home() / "wine-11.22-vulkan" / "bin" / "wine"
DEFAULT_PREFIX = TMP_OPENCODE / "gtr2_standalone_prefix"
DEFAULT_SANDBOX = TMP_OPENCODE / "gtr2_standalone_sandbox"
DEFAULT_OVERLAY = TMP_OPENCODE / "gtr2_runtime_overlay"
DEFAULT_GAME_ROOT = ROOT.parent / "isimotor" / "GTR2Steam"
DEFAULT_DISPLAY = os.environ.get("DISPLAY") or ":79"
DEFAULT_SCREEN = "1280x1024x24"
DEFAULT_OVERRIDES = (
    "d3d9=n;d3dx9_31=n;d3dx9_41=n;d3dx9_42=n;d3dx9_43=n;"
    "mfc42=n,b;mscoree=b;mshtml=d"
)
DEFAULT_PROBE_OVERRIDES = DEFAULT_OVERRIDES.replace("d3d9=n", "d3d9=n,b")

# Canonical verified hashes/import facts for the current standalone stack.
CANONICAL = {
    "wine_version": "11.22",
    "wine_source_sha256": "f172e9c1be73e862057deae1f0e03ce95919986c5df8a18e1c0829c34863c9ee",
    "wine_binary_sha256": "5acd1164cf894ebb780a143f47e179f7e0b8585a5817f13c5f81540db406051f",
    "wineserver_sha256": "4b33a815e2ddfe7d863d9d3bfd26419322c8da75c635fe53b5d4134afe937abe",
    "overlay_sha256": {
        "d3d9.dll": "6db168cd45c664e8143d69936f5f70bbb7e1f51e806537e1b95f21843bf2edfb",
        "d3dcompiler_43.dll": "de80d592dd14c3187d8cc60483f7485e8cd88636d27ba525ec46c97254428f77",
        "d3dx9_24.dll": "94ec67763f67932dd4273ef5cc12889a5cef090ffea3ee78a80c7b530272b1b5",
        "d3dx9_25.dll": "4c54df27ce84d21b2924e64ff79b13e7876ce85d8e0c9c1d0abd8da73888187a",
        "d3dx9_26.dll": "8ea96fe01c3c86a36fcb3795ae03eb12034003e335ef475571efaeda17c5bc78",
        "d3dx9_27.dll": "a70d571cd675c97c9eeb4a234dba1d667ffb54ec3bb14defb36b3e2f605ae257",
        "d3dx9_28.dll": "f3e391b5f1c1f9637cabf2b812b6f5d65e4776c89d779f506f6b643cc563176d",
        "d3dx9_29.dll": "c5e21c18f8c79bc517da59e3192c39ea73bdcaf85867628187f6b3cca07dd21f",
        "d3dx9_30.dll": "5edeed79f2359527a55b8189cfa8b9b121cd608d44eead905a0f3436938ad532",
        "d3dx9_31.dll": "e2065619fe6eb0034833b1dc0369deb4a6edc3110e38a1132eeafcf430c578a5",
        "d3dx9_32.dll": "e96693794daa05a75a83c11df2e7b42f2de61567c6ad0b69e353b50f6c88119f",
        "d3dx9_33.dll": "c6b7b2ad7742dde5dd8d1a35fdc1c185e586e551ad9c74d3fb21759cd8ca4da8",
        "d3dx9_34.dll": "b6f77f06518d35345fb61172b6a13159125ed60c469d28b1a2e07970e9ddf81d",
        "d3dx9_35.dll": "2198022938156b790e9cfb0f7997494b66a11a1ad49b395be58251d635b66b26",
        "d3dx9_36.dll": "c12f0ab0338eb5031d3d04beaf7208ac848f7e037d21ff963d2af90221cbe935",
        "d3dx9_37.dll": "c2ccb84c672a9d8966e82a28005a4269886ee304972ac3590c0b8a9c1622a3d8",
        "d3dx9_38.dll": "743e77a228e7d75442263ad70051e44534f7972c6326fd34b505a9c2c245894b",
        "d3dx9_39.dll": "5d29988cad858f754ecc62c3d30de555f82cc21b5b26c448b890295e9b7bee82",
        "d3dx9_40.dll": "16fd909aeb68d0d1aca8529dc7f78880b97d6649d70ce8d03a2c858bc28e216b",
        "d3dx9_41.dll": "6ac4df203af419d3f3b7d9a99e14a3490ea3ad307c474bfe36baea642b1421f6",
        "d3dx9_42.dll": "f8b9cfab7fffbc8f98e41aa439d72921dc180634a1febca2a9d41a0df35d3472",
        "d3dx9_43.dll": "0b28546be22c71834501f7d7185ede5d79742457331c7ee09efc14490dd64f5f",
        "d3dxof.dll": "34554736e3640c948be6dceaff5130f3e1d09ea353fcb03c3f2c351317ce66a8",
        "DSETUP.dll": "2a61679eeedabf7d0d0ac14e5447486575622d6b7cfa56f136c1576ff96da21f",
        "mfc100.dll": "bf38dda13b938b49a4df72b6477342373ee6e151be12c25cb0c17662fcb4bcd4",
        "mfc42.dll": "ec63a85030c60716acdcf060abfaa95a6a3528631622fa60e7d17fbea2f751f9",
        "msvcp80.dll": "479e442a576c1e7e6202cb4d676336c12658e770c90bc4054b240e490e06d1cf",
        "msvcp90.dll": "bb07ca84a1bc73ec2d5c7489755d063d65cbb99ba10b4ca4d5f13a7174ea88c6",
        "msvcr80.dll": "1ffb3a4c52d8f65a12f49fc1d2018e0d8d859454b16ea95a5f16f8a0302d29eb",
        "msvcr90.dll": "d34f6bccd1fd818d6e0ea7f441fe96537e96c548d8956dd1f95e6b1f0f49b236",
    },
    "stock_exe_sha256": {
        "GTR2.exe": "0d355d96975d1748bdab216c340a7277d69f8faa92f677fbafea0a832f26550f",
        "GTR2Config.exe": "9f1846470720fc13bca35f07a2dba086c6f3c86eb5e8b7fe4daa237997b529ff",
        "GTR2Dedicated.exe": "ccb8183bd7c1d5ac037f96ace643cdb529d05f4441fad88a28b87cad14f6664e",
    },
    "dsetup_stock_sha256": "0fdfff9a5db0bd4b16a9663a6616308c511a21e3bec0bbed60ddfa2597c73acf",
    "direct_imports": {
        "GTR2.exe": {
            "required": [
                "d3d9.dll", "d3dx9_41.dll", "binkw32.dll", "DINPUT8.dll",
                "mss32.dll", "Net.dll", "dbghelp.dll",
            ],
            "forbidden_direct": [
                "d3dx9_31.dll", "d3dx9_42.dll", "d3dx9_43.dll", "DSETUP.dll",
            ],
        },
        "GTR2Config.exe": {
            "required": [
                "binkw32.dll", "d3d9.dll", "DSETUP.dll", "COMCTL32.dll",
            ],
            "forbidden_direct": [
                "d3dx9_31.dll", "d3dx9_41.dll", "d3dx9_42.dll",
                "d3dx9_43.dll", "mfc100.dll",
            ],
        },
        "GTR2Dedicated.exe": {
            "required": [
                "d3d9.dll", "d3dx9_41.dll", "binkw32.dll", "DINPUT8.dll",
                "mss32.dll", "Net_dedicated.dll", "dbghelp.dll",
            ],
            "forbidden_direct": [
                "d3dx9_31.dll", "d3dx9_42.dll", "d3dx9_43.dll",
            ],
        },
    },
}

REQUIRED_HOST_TOOLS = ("Xvfb", "xdpyinfo", "xwininfo")
OPTIONAL_HOST_TOOLS = ("import", "tesseract", "nvidia-smi", "vulkaninfo", "objdump")


def display_path(path: str | Path) -> str:
    """Return a stable path with the current home directory abbreviated."""
    p = Path(path).expanduser()
    try:
        home = Path.home().resolve()
        resolved = p.resolve() if p.exists() else p
        return "~/" + resolved.relative_to(home).as_posix()
    except Exception:
        return str(p)


def sha256_file(path: str | Path) -> str | None:
    p = Path(path)
    if not p.is_file():
        return None
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_client_config(path: str | Path) -> dict[str, str]:
    p = Path(path)
    if not p.is_file():
        return {}
    text = p.read_bytes().decode("latin-1", errors="replace")
    values: dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("//") or line.startswith("[") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        values[key.strip().upper()] = value.strip()
    return values


def _reg_section(text: str, section: str) -> str:
    pattern = re.compile(r"(?m)^\[" + re.escape(section) + r"\](?:[^\n]*)\n(.*?)(?=^\[|\Z)",
                         re.S)
    m = pattern.search(text)
    return m.group(1) if m else ""


def _reg_value(block: str, name: str) -> str | None:
    m = re.search(r'(?m)^"' + re.escape(name) + r'"=(.*)$', block)
    return m.group(1).strip() if m else None


def check_registry(prefix: Path) -> dict:
    user_path = prefix / "user.reg"
    system_path = prefix / "system.reg"
    result = {
        "user_reg_present": user_path.is_file(),
        "system_reg_present": system_path.is_file(),
        "aedebug_native_noop": False,
        "aedebug_wow6432_noop": False,
        "winedbg_autodebugger_zero": False,
        "winedbg_showcrashdialog_zero": False,
        "alsa_output_devices_null": False,
        "graphics_key_present": False,
        "raw_values": {},
    }
    if system_path.is_file():
        text = system_path.read_text(encoding="latin-1", errors="replace")
        for label, section in (
            ("aedebug_native", r"Software\\Microsoft\\Windows NT\\CurrentVersion\\AeDebug"),
            ("aedebug_wow6432", r"Software\\Wow6432Node\\Microsoft\\Windows NT\\CurrentVersion\\AeDebug"),
        ):
            block = _reg_section(text, section)
            value = _reg_value(block, "Debugger") or ""
            result["raw_values"][label] = value
            noop = "/bin/true %ld %ld" in value
            result[("aedebug_native_noop" if label == "aedebug_native"
                    else "aedebug_wow6432_noop")] = noop
    if user_path.is_file():
        text = user_path.read_text(encoding="latin-1", errors="replace")
        dbg = _reg_section(text, r"Software\\Wine\\WineDbg")
        auto = (_reg_value(dbg, "AutoDebugger") or "").lower()
        show = (_reg_value(dbg, "ShowCrashDialog") or "").lower()
        result["raw_values"]["winedbg_autodebugger"] = auto
        result["raw_values"]["winedbg_showcrashdialog"] = show
        result["winedbg_autodebugger_zero"] = auto in {"dword:00000000", "dword:0"}
        result["winedbg_showcrashdialog_zero"] = show in {"dword:00000000", "dword:0"}
        alsa = _reg_section(text, r"Software\\Wine\\Drivers\\winealsa.drv")
        value = _reg_value(alsa, "ALSAOutputDevices") or ""
        result["raw_values"]["alsa_output_devices"] = value
        result["alsa_output_devices_null"] = (
            "null" in value.lower() or "6e,00,75,00,6c,00,6c,00" in value.lower())
        graphics = _reg_section(text, r"Software\\Wine\\Drivers")
        result["graphics_key_present"] = bool(_reg_value(graphics, "Graphics"))
    return result


def direct_imports(exe: Path) -> list[str] | None:
    if not exe.is_file() or not shutil.which("objdump"):
        return None
    try:
        proc = subprocess.run(["objdump", "-p", str(exe)], capture_output=True,
                              text=True, timeout=20)
    except Exception:
        return None
    if proc.returncode != 0:
        return None
    names = []
    for line in proc.stdout.splitlines():
        m = re.search(r"DLL Name:\s*(\S+)", line)
        if m and m.group(1) not in names:
            names.append(m.group(1))
    return names


def case_collisions(directory: Path) -> dict:
    groups: dict[str, list[dict]] = {}
    if directory.is_dir():
        for entry in sorted(directory.iterdir()):
            if not entry.is_file():
                continue
            groups.setdefault(entry.name.lower(), []).append({
                "name": entry.name,
                "size": entry.stat().st_size,
                "sha256": sha256_file(entry),
            })
    return {k: v for k, v in groups.items() if len(v) > 1}


class ExpectedManifestError(ValueError):
    """Raised when an expected-hash manifest is unreadable or malformed."""


_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_STOCK_EXES = ("GTR2.exe", "GTR2Config.exe", "GTR2Dedicated.exe")


def _require_sha(value, label: str) -> str:
    if not isinstance(value, str) or not _SHA256_RE.match(value):
        raise ExpectedManifestError(f"{label}: expected 64-hex sha256, got {value!r}")
    return value


def _adapt_archived_manifest(data: dict) -> dict:
    try:
        wine = data["wine"]
        overlay = data["overlay"]
        key_files = data["sandbox"]["key_files"]
        return {
            "wine_binary_sha256": wine["binary"]["sha256"],
            "wineserver_sha256": wine["wineserver"]["sha256"],
            "wine_source_sha256": wine["wine_source_sha256"],
            "overlay_sha256": overlay["canonical_dll_sha256"],
            "stock_exe_sha256": {name: key_files[name]["sha256"] for name in _STOCK_EXES},
            "dsetup_stock_sha256": key_files["dsetup.dll_stock_lowercase"]["sha256"],
        }
    except (KeyError, TypeError) as exc:
        raise ExpectedManifestError(
            f"archived manifest (gtr2-wine-environment-manifest-v1) missing field: {exc}"
        ) from exc


def _validate_expected(expected) -> dict:
    if not isinstance(expected, dict):
        raise ExpectedManifestError("expected manifest must be a JSON object")
    out: dict = {}
    for key in ("wine_binary_sha256", "wineserver_sha256",
                "wine_source_sha256", "dsetup_stock_sha256"):
        if key not in expected:
            raise ExpectedManifestError(f"missing required key: {key}")
        out[key] = _require_sha(expected[key], key)
    for key in ("overlay_sha256", "stock_exe_sha256"):
        value = expected.get(key)
        if not isinstance(value, dict) or not value:
            raise ExpectedManifestError(
                f"missing or malformed required object: {key}")
        out[key] = dict(value)
    for name in CANONICAL["overlay_sha256"]:
        if name not in out["overlay_sha256"]:
            raise ExpectedManifestError(
                f"overlay_sha256 missing required DLL: {name}")
    for name in _STOCK_EXES:
        if name not in out["stock_exe_sha256"]:
            raise ExpectedManifestError(
                f"stock_exe_sha256 missing required EXE: {name}")
    for name, value in out["overlay_sha256"].items():
        out["overlay_sha256"][name] = _require_sha(
            value, f"overlay_sha256[{name}]")
    for name, value in out["stock_exe_sha256"].items():
        out["stock_exe_sha256"][name] = _require_sha(
            value, f"stock_exe_sha256[{name}]")
    return out


def load_expected(path: str | Path | None) -> dict:
    """Load expected hashes; fail closed on unreadable/missing/malformed data."""
    if not path:
        return {
            "wine_binary_sha256": CANONICAL["wine_binary_sha256"],
            "wineserver_sha256": CANONICAL["wineserver_sha256"],
            "wine_source_sha256": CANONICAL["wine_source_sha256"],
            "overlay_sha256": dict(CANONICAL["overlay_sha256"]),
            "stock_exe_sha256": dict(CANONICAL["stock_exe_sha256"]),
            "dsetup_stock_sha256": CANONICAL["dsetup_stock_sha256"],
        }
    p = Path(path).expanduser()
    try:
        raw = p.read_text(encoding="utf-8")
    except OSError as exc:
        raise ExpectedManifestError(
            f"cannot read {path}: {exc.strerror or exc}") from exc
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ExpectedManifestError(f"invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ExpectedManifestError(f"{path}: expected a JSON object")
    if isinstance(data.get("expected"), dict):
        return _validate_expected(data["expected"])
    if data.get("schema") == "gtr2-wine-environment-manifest-v1":
        return _validate_expected(_adapt_archived_manifest(data))
    return _validate_expected(data)


def _result(tool: str, checks: list[dict], env: dict) -> dict:
    return {
        "tool": tool,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "ok": not any(c["status"] == "fail" for c in checks),
        "checks": checks,
        "env": env,
    }


def check_environment(args, expected: dict | None = None) -> dict:
    if expected is None:
        expected = load_expected(getattr(args, "expected_manifest", None))
    else:
        expected = _validate_expected(expected)  # never fail open
    wine = Path(args.wine_bin).expanduser()
    wineserver = Path(args.wineserver_bin).expanduser() if getattr(
        args, "wineserver_bin", None) else wine.parent / "wineserver"
    prefix = Path(args.prefix).expanduser()
    sandbox = Path(args.sandbox).expanduser()
    overlay = Path(args.overlay).expanduser()
    game_root = Path(args.game_root).expanduser()
    checks: list[dict] = []

    def add(check_id: str, status: str, detail: str, **extra) -> None:
        item = {"id": check_id, "status": status, "detail": detail}
        item.update(extra)
        checks.append(item)

    # Host tools / GPU / display helpers.
    missing_required = [t for t in REQUIRED_HOST_TOOLS if not shutil.which(t)]
    optional = {t: bool(shutil.which(t)) for t in OPTIONAL_HOST_TOOLS}
    add("host_tools", "fail" if missing_required else "pass",
        f"missing required={missing_required}; optional={optional}")
    gpu = None
    if shutil.which("nvidia-smi"):
        try:
            proc = subprocess.run(
                ["nvidia-smi", "--query-gpu=name,driver_version",
                 "--format=csv,noheader"], capture_output=True, text=True,
                timeout=20)
            if proc.returncode == 0 and proc.stdout.strip():
                gpu = proc.stdout.strip().splitlines()[0].strip()
                add("gpu_driver", "pass", f"detected: {gpu}")
            else:
                add("gpu_driver", "warn", "nvidia-smi returned no GPU row")
        except Exception as exc:
            add("gpu_driver", "warn", f"nvidia-smi failed: {exc}")
    else:
        add("gpu_driver", "warn", "nvidia-smi not found")
    if shutil.which("xdpyinfo"):
        try:
            dproc = subprocess.run(
                ["xdpyinfo", "-display", args.display],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                timeout=10)
            if dproc.returncode == 0:
                add("display", "pass", f"{args.display} is reachable via xdpyinfo")
            else:
                add("display", "warn",
                    f"{args.display} not currently reachable; start a private "
                    "Xvfb before launching GTR2/GTR2Config")
        except Exception as exc:
            add("display", "warn", f"xdpyinfo check failed: {exc}")
    else:
        add("display", "warn", "xdpyinfo not found; cannot check display")

    # Wine binary/wineserver/build manifest.
    wine_hash = sha256_file(wine)
    expected_wine = expected.get("wine_binary_sha256")
    if wine_hash is None:
        add("wine_binary", "fail", f"missing: {display_path(wine)}")
    elif expected_wine and wine_hash != expected_wine:
        add("wine_binary", "fail",
            f"sha256 mismatch {display_path(wine)}: {wine_hash} != {expected_wine}")
    else:
        add("wine_binary", "pass", f"{display_path(wine)} sha256={wine_hash}")
    wineserver_hash = sha256_file(wineserver)
    expected_ws = expected.get("wineserver_sha256")
    if wineserver_hash is None:
        add("wineserver", "fail", f"missing: {display_path(wineserver)}")
    elif expected_ws and wineserver_hash != expected_ws:
        add("wineserver", "fail",
            f"sha256 mismatch {display_path(wineserver)}: {wineserver_hash} != {expected_ws}")
    else:
        add("wineserver", "pass", f"{display_path(wineserver)} sha256={wineserver_hash}")
    manifest_path = wine.parent.parent / "share" / "gtr2-wine-build-manifest.json"
    if manifest_path.is_file():
        try:
            wm = json.loads(manifest_path.read_text(encoding="utf-8"))
            source_ok = (not expected.get("wine_source_sha256")
                         or wm.get("source_sha256") == expected.get("wine_source_sha256"))
            archs = str(wm.get("configure_archs", ""))
            vulkan = wm.get("vulkan_configured")
            vulkan_ok = (vulkan is True
                         or (isinstance(vulkan, str) and bool(vulkan.strip())))
            ok = (wm.get("wine_version") == CANONICAL["wine_version"]
                  and source_ok and "i386" in archs and "x86_64" in archs
                  and vulkan_ok)
            add("wine_build_manifest", "pass" if ok else "fail",
                f"version={wm.get('wine_version')} archs={archs} "
                f"vulkan_configured={vulkan!r} (non-empty string or true) "
                f"source_sha_ok={source_ok}")
        except Exception as exc:
            add("wine_build_manifest", "warn", f"unreadable manifest: {exc}")
    else:
        add("wine_build_manifest", "warn",
            f"missing build manifest: {display_path(manifest_path)}")
    old_wine = Path.home() / "wine" / "bin" / "wine"
    if old_wine.exists():
        add("historical_wine_11_21", "pass",
            f"{display_path(old_wine)} present; historical non-default (no Vulkan), "
            "do not select it")

    # Prefix safety/registry + permissions + prefix-vs-game DXVK facts.
    if not prefix.is_dir():
        add("prefix", "fail", f"prefix missing: {display_path(prefix)}")
        reg = {}
    else:
        add("prefix", "pass", f"prefix present: {display_path(prefix)}")
        reg = check_registry(prefix)
        reg_ok = (reg["aedebug_native_noop"] and reg["aedebug_wow6432_noop"]
                  and reg["winedbg_autodebugger_zero"]
                  and reg["winedbg_showcrashdialog_zero"]
                  and reg["alsa_output_devices_null"])
        add("prefix_registry", "pass" if reg_ok else "fail",
            "AeDebug no-op both hives, WineDbg AutoDebugger/ShowCrashDialog=0, "
            "ALSAOutputDevices=null required",
            values=reg["raw_values"])
        add("prefix_graphics_key", "pass",
            "Graphics=x11 not required on current standalone path; key "
            f"{'present' if reg['graphics_key_present'] else 'absent'}")
    if any(p.exists() for p in (prefix, sandbox, overlay, TMP_OPENCODE)):
        perms = {}
        bad = []
        for label, path in (("opencode", TMP_OPENCODE), ("prefix", prefix),
                            ("sandbox", sandbox), ("overlay", overlay)):
            if not path.exists():
                continue
            st = path.stat()
            mode = stat.S_IMODE(st.st_mode)
            entry = {"mode": oct(mode), "uid": st.st_uid,
                     "current_uid": os.getuid(), "owned": st.st_uid == os.getuid(),
                     "private_0700": mode == 0o700}
            perms[label] = entry
            if not (entry["owned"] and entry["private_0700"]):
                bad.append(label)
        add("permissions", "warn" if bad else "pass",
            f"dirs={perms}; warn if other Unix UID cannot read (0700 owner-only) "
            "or paths are missing", not_private_or_unowned=bad)

    # Overlay required files/hashes.
    expected_overlay = expected.get("overlay_sha256") or {}
    missing_overlay = []
    mismatched = {}
    overlay_hashes = {}
    for name in CANONICAL["overlay_sha256"]:
        path = overlay / name
        digest = sha256_file(path)
        overlay_hashes[name] = digest
        if digest is None:
            missing_overlay.append(name)
        elif name in expected_overlay and digest != expected_overlay[name]:
            mismatched[name] = {"actual": digest, "expected": expected_overlay[name]}
    if not overlay.is_dir():
        add("overlay_files", "fail", f"overlay missing: {display_path(overlay)}")
    elif missing_overlay or mismatched:
        add("overlay_files", "fail",
            f"missing={missing_overlay} mismatched={sorted(mismatched)}")
    else:
        add("overlay_files", "pass",
            f"{len(CANONICAL['overlay_sha256'])} required runtime DLLs present "
            "with canonical hashes")
    overlay_symlinks = []
    if overlay.is_dir():
        for root, dirs, files in os.walk(overlay):
            for name in dirs + files:
                p = Path(root) / name
                if p.is_symlink():
                    overlay_symlinks.append(str(p.relative_to(overlay)))
                    if len(overlay_symlinks) >= 50:
                        break
            if len(overlay_symlinks) >= 50:
                break
        if overlay_symlinks:
            add("overlay_symlinks", "fail",
                f"{len(overlay_symlinks)} symlink(s) present in overlay; "
                "overlay must be real files (copied into full-copy sandbox)",
                samples=overlay_symlinks[:10])
        else:
            add("overlay_symlinks", "pass", "overlay: 0 symlinks")
    else:
        add("overlay_symlinks", "fail",
            f"overlay missing: {display_path(overlay)}")
    dxvk_hash = overlay_hashes.get("d3d9.dll")
    dxvk_ok = (dxvk_hash is not None and
               dxvk_hash == (expected_overlay.get("d3d9.dll")
                             or CANONICAL["overlay_sha256"]["d3d9.dll"]))
    add("dxvk_d3d9", "pass" if dxvk_ok else "fail",
        f"overlay d3d9.dll sha256={dxvk_hash} (DXVK v3.2 expected)")

    # Sandbox: full copy/symlink safety, Config.ini, required DLLs/exes, DXVK,
    # case collision and PE imports.
    if not sandbox.is_dir():
        add("sandbox", "fail", f"sandbox missing: {display_path(sandbox)}")
        sandbox_symlinks = []
        sandbox_config = {}
    else:
        sandbox_symlinks = []
        for root, dirs, files in os.walk(sandbox):
            for name in dirs + files:
                p = Path(root) / name
                if p.is_symlink():
                    sandbox_symlinks.append(str(p.relative_to(sandbox)))
                    if len(sandbox_symlinks) >= 50:
                        break
            if len(sandbox_symlinks) >= 50:
                break
        cfg_path = sandbox / "Config.ini"
        cfg_real = cfg_path.is_file() and not cfg_path.is_symlink()
        sandbox_config = parse_client_config(cfg_path)
        mutable_bad = []
        if (sandbox / "Config.ini").is_symlink():
            mutable_bad.append("Config.ini")
        if (sandbox / "UserData").is_symlink():
            mutable_bad.append("UserData")
        if not cfg_real:
            add("sandbox_config_real", "fail",
                "Config.ini missing or symlink in sandbox "
                "(GTR2Config writes it; use full-copy sandbox)")
        elif mutable_bad:
            add("sandbox_config_real", "fail",
                f"mutable symlinks reported: {mutable_bad}")
        else:
            add("sandbox_config_real", "pass",
                "Config.ini is a real file; UserData not a symlink")
        if sandbox_symlinks:
            add("sandbox_full_copy", "fail",
                f"{len(sandbox_symlinks)} symlink(s) present; canonical client "
                "procedure requires a full-copy sandbox (0 symlinks); a "
                "symlinked tree is an offline overlay only, not PASS",
                samples=sandbox_symlinks[:10])
        else:
            add("sandbox_full_copy", "pass", "full-copy sandbox: 0 symlinks")
        cfg_mode = sandbox_config.get("VIDEOMODE", "")
        cfg_vram = sandbox_config.get("VIDEORAM", "")
        try:
            vram_ok = int(cfg_vram) >= 32
        except ValueError:
            vram_ok = False
        cfg_ok = cfg_mode in {"0", "1"} and vram_ok
        add("config_safe_values", "pass" if cfg_ok else "fail",
            f"VIDEOMODE={cfg_mode!r} (safe 0/1), VIDEORAM={cfg_vram!r} (>=32), "
            f"SHADERLEVEL={sandbox_config.get('SHADERLEVEL')!r}, "
            f"FSAA={sandbox_config.get('FSAA')!r}, VSYNC={sandbox_config.get('VSYNC')!r}, "
            f"WINDOWEDMODE={sandbox_config.get('WINDOWEDMODE')!r}, "
            f"RUNBENCHMARKS={sandbox_config.get('RUNBENCHMARKS')!r}")

        # Overlay files copied to sandbox and stock exe hashes.
        sandbox_missing = []
        sandbox_bad = {}
        for name in CANONICAL["overlay_sha256"]:
            digest = sha256_file(sandbox / name)
            if digest is None:
                sandbox_missing.append(name)
                continue
            want = overlay_hashes.get(name) or expected_overlay.get(name)
            if want and digest != want:
                sandbox_bad[name] = {"actual": digest, "expected": want}
        add("sandbox_runtime_dlls", "pass" if not (sandbox_missing or sandbox_bad)
            else "fail",
            f"missing={sandbox_missing} mismatched={sorted(sandbox_bad)}")
        sandbox_dxvk = sha256_file(sandbox / "d3d9.dll")
        add("sandbox_game_dxvk", "pass" if dxvk_ok and sandbox_dxvk == dxvk_hash
            else "fail",
            f"sandbox d3d9.dll sha256={sandbox_dxvk}; game-dir native DXVK "
            "takes precedence over prefix builtin via d3d9=n")
        expected_exes = expected.get("stock_exe_sha256") or {}
        exe_results = {}
        exe_ok = True
        for name in ("GTR2.exe", "GTR2Config.exe", "GTR2Dedicated.exe"):
            digest = sha256_file(sandbox / name)
            want = expected_exes.get(name)
            stock = sha256_file(game_root / name) if game_root.is_dir() else None
            if digest is None:
                exe_results[name] = {"sandbox": None, "expected": want}
                exe_ok = False
            else:
                match = (want is None or digest == want) and (stock is None or digest == stock)
                exe_results[name] = {"sandbox": digest, "expected": want,
                                     "stock": stock, "match": match}
                if not match:
                    exe_ok = False
        add("stock_exe_hashes", "pass" if exe_ok else "fail",
            "GTR2.exe/GTR2Config.exe/GTR2Dedicated.exe stock hashes match "
            "sandbox (unpatched)", exes=exe_results)

        # Prefix builtin d3d9 vs game-dir DXVK.
        prefix_d3d9 = {}
        for label, rel in (("system32", "drive_c/windows/system32/d3d9.dll"),
                           ("syswow64", "drive_c/windows/syswow64/d3d9.dll")):
            p = prefix / rel
            if p.is_file():
                st = p.stat()
                prefix_d3d9[label] = {"size": st.st_size,
                                      "sha256": sha256_file(p)}
        differs = all(v["sha256"] != dxvk_hash for v in prefix_d3d9.values()) \
            if prefix_d3d9 else False
        add("prefix_builtin_d3d9", "pass" if differs else "warn",
            f"prefix d3d9 files={prefix_d3d9}; expected Wine builtin differs "
            "from game-dir DXVK (native game-dir selected with d3d9=n)")
        prefix_mfc = sorted(str(p.relative_to(prefix)) for p in prefix.rglob("mfc100.dll")) \
            if prefix.is_dir() else []
        add("prefix_mfc100", "pass",
            f"prefix mfc100.dll={prefix_mfc}; not required in prefix on current "
            "standalone path (game-dir native DLLs)")

        # DSETUP/dsetup case collision and binkw32 copy.
        collisions = case_collisions(sandbox)
        overlay_collisions = case_collisions(overlay)
        dsetup_overlay_ok = overlay_hashes.get("DSETUP.dll") == (
            expected_overlay.get("DSETUP.dll")
            or CANONICAL["overlay_sha256"]["DSETUP.dll"])
        dsetup_sandbox_ok = sha256_file(sandbox / "DSETUP.dll") == overlay_hashes.get("DSETUP.dll")
        dsetup_stock = sha256_file(sandbox / "dsetup.dll")
        expected_stock_dsetup = expected.get("dsetup_stock_sha256")
        dsetup_stock_ok = (not expected_stock_dsetup
                           or dsetup_stock == expected_stock_dsetup)
        bink_present = (sandbox / "binkw32.dll").is_file()
        collision_ok = (dsetup_overlay_ok and dsetup_sandbox_ok
                        and dsetup_stock_ok and bink_present
                        and not overlay_collisions)
        add("dll_case_collision", "pass" if collision_ok else "fail",
            "DSETUP.dll (overlay DirectX, uppercase) must not be overwritten "
            "by stock dsetup.dll on a case-insensitive copy; "
            f"sandbox_collisions={collisions} overlay_collisions={overlay_collisions} "
            f"stock_dsetup_sha={dsetup_stock} binkw32_present={bink_present}",
            expected_stock_dsetup=expected.get("dsetup_stock_sha256"))

        # Direct PE imports (read-only objdump -p).
        import_report = {}
        imports_ok = True
        objdump_present = bool(shutil.which("objdump"))
        if not objdump_present:
            add("pe_direct_imports", "warn", "objdump not found; import check skipped")
        else:
            for name, spec in CANONICAL["direct_imports"].items():
                exe = sandbox / name
                if not exe.is_file() and (game_root / name).is_file():
                    exe = game_root / name
                found = direct_imports(exe) if exe.is_file() else None
                if found is None:
                    import_report[name] = {"available": False}
                    imports_ok = False
                    continue
                lowered = {n.lower(): n for n in found}
                missing = [r for r in spec["required"] if r.lower() not in lowered]
                forbidden = [r for r in spec["forbidden_direct"] if r.lower() in lowered]
                ok = not missing and not forbidden
                if not ok:
                    imports_ok = False
                import_report[name] = {
                    "available": True, "direct_imports": found,
                    "missing_required": missing,
                    "unexpected_direct": forbidden, "ok": ok,
                }
            add("pe_direct_imports", "pass" if imports_ok else "fail",
                "GTR2Config direct-imports binkw32/d3d9/DSETUP/COMCTL (no direct "
                "d3dx9/mfc100); GTR2 direct d3dx9_41/d3d9/binkw32/mss32/Net; "
                "GTR2Dedicated direct Net_dedicated", imports=import_report)
    env = {
        "wine_bin": display_path(wine),
        "wineserver_bin": display_path(wineserver),
        "prefix": display_path(prefix),
        "sandbox": display_path(sandbox),
        "overlay": display_path(overlay),
        "game_root": display_path(game_root),
        "display": args.display,
        "screen": args.screen,
        "winedebug": "-all",
        "overrides": DEFAULT_OVERRIDES,
        "probe_overrides": DEFAULT_PROBE_OVERRIDES,
        "wine_version": "11.22",
        "dxvk_version": "3.2",
        "gpu": gpu,
        "tmp_opencode_mode": "0700 owner-only; /tmp is disposable (tmpfiles)",
    }
    return _result("gtr2_wine_env", checks, env)


def print_report(report: dict, as_json: bool) -> None:
    if as_json:
        print(json.dumps(report, indent=2))
        return
    for item in report["checks"]:
        status = item["status"].upper()
        print(f"{status} {item['id']}: {item['detail']}")
    print(f"overall={'PASS' if report['ok'] else 'FAIL'} checks={len(report['checks'])}")


def print_env_block(args) -> None:
    home_wine = Path(args.wine_bin).expanduser()
    default_wine = DEFAULT_WINE
    if home_wine == default_wine:
        wine_expr = "$HOME/wine-11.22-vulkan/bin/wine"
    else:
        wine_expr = str(home_wine)
    def q(value: str) -> str:
        return '"' + value.replace('"', '\\"') + '"'
    tmp_root = os.environ.get("TMPDIR") or "/tmp"
    prefix_expr = f"${{TMPDIR:-/tmp}}/opencode/gtr2_standalone_prefix"
    sandbox_expr = f"${{TMPDIR:-/tmp}}/opencode/gtr2_standalone_sandbox"
    if str(Path(args.prefix).expanduser()) != str(DEFAULT_PREFIX):
        prefix_expr = str(Path(args.prefix).expanduser())
    if str(Path(args.sandbox).expanduser()) != str(DEFAULT_SANDBOX):
        sandbox_expr = str(Path(args.sandbox).expanduser())
    lines = [
        f"export WINE_BIN={q(wine_expr)}",
        'export WINE="$WINE_BIN"',
        f"export WINEPREFIX={q(prefix_expr)}",
        f"export GTR2_SANDBOX={q(sandbox_expr)}",
        f"export DISPLAY={q(args.display)}",
        'export WINEDEBUG="-all"',
        f"export WINEDLLOVERRIDES={q(DEFAULT_OVERRIDES)}",
        f"# Xvfb: Xvfb {args.display} -screen 0 {args.screen} -nolisten tcp &",
        f"# tmp_root={tmp_root}; scratch dirs are disposable and /tmp/opencode is 0700 owner-only",
    ]
    print("\n".join(lines))


def print_dry_run(args) -> None:
    """Print bounded shell plans without starting Xvfb or launching anything."""
    stage = args.stage
    tmp = "${TMPDIR:-/tmp}"
    prefix = ("${TMPDIR:-/tmp}/opencode/gtr2_standalone_prefix"
              if str(Path(args.prefix).expanduser()) == str(DEFAULT_PREFIX)
              else str(Path(args.prefix).expanduser()))
    sandbox = ("${TMPDIR:-/tmp}/opencode/gtr2_standalone_sandbox"
               if str(Path(args.sandbox).expanduser()) == str(DEFAULT_SANDBOX)
               else str(Path(args.sandbox).expanduser()))
    wine = ("$HOME/wine-11.22-vulkan/bin/wine"
            if Path(args.wine_bin).expanduser() == DEFAULT_WINE
            else str(Path(args.wine_bin).expanduser()))
    print(f"# DRY RUN only (nothing executed): stage={stage}, display={args.display}")
    print_env_block(args)
    print(f'# Start a private/persistent display once: Xvfb {args.display} -screen 0 {args.screen} -nolisten tcp &')
    print(f'# Confirm readiness: xdpyinfo -display {args.display} >/dev/null && xwininfo -display {args.display} -root >/dev/null')
    if stage in {"gtr2config", "both"}:
        print("# GTR2Config (Win32 dialog; no auto-exit; back up Config.ini first):")
        print(f'(ulimit -u 400; cd "{sandbox}" && exec nice -n 5 ionice -c 2 -n 6 timeout -k 5 120 "${{WINE_BIN:-{wine}}}" ./GTR2Config.exe)')
    if stage in {"gtr2", "both"}:
        print("# GTR2 client (bounded run; full-copy sandbox; inspect UserData/Log/trace.txt + DXVK log):")
        print(f'(ulimit -u 400; cd "{sandbox}" && exec nice -n 5 ionice -c 2 -n 6 timeout -k 5 7200 "${{WINE_BIN:-{wine}}}" ./GTR2.exe +trace=1000)')
    print("# Cleanup (only owned processes/display): kill exact GTR2 pid; wineserver -k; stop owned Xvfb")
    print(f"# tmp paths: TMPDIR={tmp}; never symlink a read-only game tree into a client sandbox")


def print_required_overlay() -> None:
    """Print the complete required overlay DLL set as ``sha256sum -c`` lines."""
    for name, digest in CANONICAL["overlay_sha256"].items():
        print(f"{digest}  {name}")


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true",
                    help="run read-only environment checks (default action)")
    ap.add_argument("--json", action="store_true", help="JSON check output")
    ap.add_argument("--print-env", action="store_true",
                    help="print parameterized shell environment block")
    ap.add_argument("--list-required", action="store_true",
                    help="print required overlay DLL names + sha256 "
                         "(sha256sum -c format)")
    ap.add_argument("--dry-run", action="store_true",
                    help="print bounded GTR2Config/GTR2 command plan (no execution)")
    ap.add_argument("--stage", choices=("gtr2config", "gtr2", "both"),
                    default="both", help="stage for --dry-run")
    ap.add_argument("--wine-bin",
                    default=os.environ.get("WINE_BIN", str(DEFAULT_WINE)))
    ap.add_argument("--wineserver-bin", default=None)
    ap.add_argument("--prefix",
                    default=os.environ.get("GTR2_WINE_PREFIX", str(DEFAULT_PREFIX)))
    ap.add_argument("--sandbox",
                    default=os.environ.get("GTR2_SANDBOX", str(DEFAULT_SANDBOX)))
    ap.add_argument("--overlay",
                    default=os.environ.get("GTR2_RUNTIME_OVERLAY", str(DEFAULT_OVERLAY)))
    ap.add_argument("--game-root",
                    default=os.environ.get("GTR2_GAME_ROOT", str(DEFAULT_GAME_ROOT)))
    ap.add_argument("--display", default=DEFAULT_DISPLAY)
    ap.add_argument("--screen", default=DEFAULT_SCREEN)
    ap.add_argument("--expected-manifest", default=None,
                    help="expected-hash JSON (archived "
                         "gtr2-wine-environment-manifest-v1 schema or flat/"
                         "expected object); fail-closed on missing/malformed "
                         "keys or unreadable file")
    return ap


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.print_env:
        print_env_block(args)
        return 0
    if args.dry_run:
        print_dry_run(args)
        return 0
    if args.list_required:
        print_required_overlay()
        return 0
    # --check or default
    try:
        report = check_environment(args)
    except ExpectedManifestError as exc:
        print(f"gtr2_wine_env: expected manifest error: {exc}", file=sys.stderr)
        return 2
    print_report(report, args.json)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
