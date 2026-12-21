# Runtime Acceptance Harness & Definition of Done

This defines the runtime acceptance gate for converted ISIMotor-lineage content in GTR2. It is a checklist/protocol only; no in-game acceptance is claimed until evidence is captured. A working Wine runtime is a valid execution platform; native Windows is an additional reference platform, not a default prerequisite (see `docs/windows-dependency-classification.md`).

**2026-12-18:** canonical current setup for GTR2 + GTR2Config under Wine is
**`docs/gtr2-wine-runtime-quickstart.md`** (standalone Wine 11.22 modern-WoW64 +
Vulkan + DXVK v3.2), with read-only checks via `python3 tools/gtr2_wine_env.py
--check`. Validate new runtimes layer-by-layer with `wine_runtime_probe.py`
before launching GTR2; build instructions are in `docs/wine-runtime-bootstrap.md`.
Record separate statuses: **offline validated**, **Wine runtime validated**,
**native Windows runtime validated**, **source-fidelity validated**. Wine
runtime success is not native-Windows validation.

## Host requirements (blocking gate)

- **Runtime**: native Windows, or Linux with a working Vulkan-capable Wine (standalone modern-WoW64 or a functional Proton configuration) + compatible DXVK/WineD3D and native `d3dx9_*.dll` as needed. Xvfb/llvmpipe software rendering may be sufficient for some checks, but full in-game acceptance requires a readable UI/renderer and evidence of the tested path.
- **Read-only source corpora**: never modify game installs/corpora. For GTR2 client/GTR2Config use a full-copy scratch sandbox (`rsync`/`cp -a`, never symlink tree) per the quickstart; `runtime_sandbox.py` is an offline overlay helper (root `Config.ini` now real copy and mutable symlinks flagged, other untouched files remain symlinks).
- **Evidence capture**: save logs, screenshots/xwininfo/OCR where applicable, Config.ini before/after diffs, command lines, commit hash, and timestamps. Store outside repo (`${TMPDIR:-/tmp}` or named `../` artifact dir).

## Standard smoke test (minimum per converted item)

Run in an isolated sandbox/profile; record pass/fail/blocker with evidence.

1. **Launch**: GTR2 starts to main menu without crash/hang/error dialog. Capture launcher/log output.
2. **Menu presence**: converted track/car appears in expected menu/category. Screenshot.
3. **Track load**: track loads to track/monitor; no missing-critical-file crash. Capture `.log`/trace.
4. **Car load (if applicable)**: car loads in showroom/pit; no missing model/material crash.
5. **Short session**: start practice/race session; run >=30s or one lap where possible; no CTD, severe visual corruption blocking use, or physics/init failure. Capture screenshots/video/log.
6. **Replay (where applicable)**: save/load short replay if feature is in scope; note replay `small_b`/known gaps separately.
7. **Clean exit**: exit without leftover process corruption; note any warnings.

## Per-sim Definition of Done

A sim/title conversion is **offline-complete** only when all apply; **runtime-accepted** only when capable-host smoke evidence also exists.

- [ ] **Inventory/matrix**: supported title/variant/layout/crypto differences documented.
- [ ] **Offline conversion**: repeatable command/driver; manifest/report produced; dry-run supported where applicable.
- [ ] **Validation green**: `validate_conversion.py`, `validate_materials.py`, `validate_runtime_safety.py` (and sim-specific checks where evidence-backed) pass or have classified, documented non-critical warnings.
- [ ] **Critical refs resolved/classified**: no unresolved critical MAS/material/texture refs; unresolved items classified (format-unknown/missing evidence/unsupported encrypted/conversion bug/runtime blocker) with evidence.
- [ ] **Known limitations documented**: `CAPABILITIES.md`, `FEATURES.md`, `docs/status-handoff.md`, `knowledge/*` updated; no silent guesswork.
- [ ] **Regression coverage**: targeted tests for fixed bugs; quick suite green; normal for shared/risky code.
- [ ] **Runtime smoke evidence**: capable-host smoke test passed for representative track and car (or explicit reason if car/track not in scope). Evidence archived outside repo.
- [ ] **Reproducibility**: command lines, commit hash, source/target paths (redacted as needed), and report artifacts recorded.

## Failure taxonomy

Classify every failure/blocker; do not collapse unknowns into conversion bugs.

| Class | Meaning | Action |
|---|---|---|
| `format-unknown` | Field/format semantics not established | Bounded audit; record negatives; no speculative fix |
| `missing-evidence` | Needs corpus/runtime/spec evidence | Document gap; block claim |
| `unsupported-encrypted` | Key/material not available/decodable | Mark unsupported; never guess keys |
| `conversion-bug` | Our tool produces wrong output given known spec | Fix with regression test |
| `validation-bug` | Validator false positive/negative | Fix with evidence/regression |
| `runtime-blocker` | Requires a working runtime configuration/manual runtime check | Capture protocol/probe result; block acceptance claim until evidence |

## Evidence report template

Store as JSON/text outside repo alongside artifacts:

```text
date: YYYY-MM-DD
commit: <hash>
host: native-windows|wine-dxvk (details)
gtr2: version/build
source: <sim/title/variant>
input: <track/car id>
command: <exact command>
offline_validation: pass/fail + report path
runtime_smoke: pass/fail/blocked
evidence: logs/screenshots/config-diff paths
issues: [taxonomy + description]
notes: limitations/non-claims
```

## Current env status (updated 2026-12-18)

> **2026-12-18 current status:** the working runtime is standalone **Wine 11.22
> modern-WoW64 + Vulkan + DXVK v3.2** (full recipe/commands/DLL hashes/evidence
> boundaries in `docs/gtr2-wine-runtime-quickstart.md`; build/probe detail in
> `docs/wine-runtime-bootstrap.md`; read-only check `tools/gtr2_wine_env.py
> --check`). The 2026-12-16 standalone probe passed 15/15 stages including
> GTR2Config dialog render (4,083 colors; render-only check, interactive
> save/cancel/clean-exit not verified in current path) and GTR2 main menu
> (51,540 colors). 2026-12-18 runtime state (separate frozen budgets): stock E1
> full-lap PASS; E4 converted Race07 BMW on stock Anderstorp PASS (1/<=2); E5
> converted Velopark attempt 4/4 FAIL; FT-R2 Formula Truck attempt 2/<=2 FAIL
> with post-load crash blocker (2026-12-18 paused/open), 0 remaining; converted
> playability is not generally proven. Host audit driver is dynamic (2026-12-18
> `nvidia-smi`: GTX 1060 6GB, 580.196.11); record at run time. `/tmp/opencode`
> assets are `0700` owner-only and `/tmp` is disposable. This is **Wine runtime
> validated** for documented cells, not native-Windows validation.

## Historical env status (updated 2026-12-03; superseded by current block above)

> **2026-12-16 update — runtime restored locally:** user-local standalone Wine
> 11.22 modern-WoW64 + Vulkan passed all 15 capability probes and stock control
> session monitor/cockpit render (evidence
> `../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/`).
> Stage 16 automated driving was verified on stock control (25 s run: gear 1,
> steer -0.98, 113.87 m, max 7.73 m/s). Later 2026-12-18 E1/E4/E5/FT-R2 results
> and evidence boundaries are in the current block above; the bullets below
> preserve the earlier 2026-12-03 UMU-Proton/Wine 11.21 environment record.

- **Historical host GPU/Vulkan:** NVIDIA GeForce GTX 1060 6GB, driver 580.196.07, Vulkan 1.4.312 (`vulkaninfo`), `/dev/dri` present. Capable for DXVK rendering (per gog2portable evidence on same host).
- **Xvfb:** available (`/bin/Xvfb`); existing displays observed.
- **Wine:** `~/wine/bin/wine` (11.21) present; gog2portable-style Wine 11.17 not installed in this repo, but not required if using Proton.
- **UMU/Proton:** `umu-launcher 1.4.0` installed at `~/.local/bin/umu-run` (Python 3.11). Preserved runtime environment (~3.6 GB, restored 2026-12-14 to `${TMPDIR:-/tmp}/opencode/`): `umu-gtr2/` (`UMU-Proton-11.0-2e-x86_64`, pinned `data/umu/steamrt4/` platform `4.0.20261110.268882`, active `prefix`), `gtr2_gpu_probe/` (`pfx` with `ALSAOutputDevices=null`), `nvidia-580.196.07-extract/32/`, `nvidia_icd.i686.json`, and `gtr2_runtime_overlay/` (game-dir DLLs + Config/UserData). `GE-Proton11-15-x86_64` was a failed/experimental alternative and was not retained; full `gtr2_full_sandbox` is rebuilt from read-only `GTR2Steam/` plus the overlay (see `docs/gtr2-runtime-setup.md` and `../gtr2-project-archive/RESTORED_RUNTIME.md`).
- **Smoke evidence:** 2026-12-03 `umu-run` + UMU-Proton-11.0-2e + steamrt4 + Xvfb `:79` ran `C:\windows\system32\cmd.exe /c ver` and returned `Microsoft Windows 10.0.19045` (exit success). Logs include expected non-fatal warnings (amdxcffx64.dll copy, dbus-launch/session bus, game-drive path).
- **GTR2 baseline (plain Wine 11.21, Xvfb `:79`, `LIBGL_ALWAYS_SOFTWARE=1`):** GTR2.exe produced viewable window `"GTR2"` 1280x1024+0+0, IsViewable, TrueColor depth 24 (xwininfo). Confirms sandbox/display/runtime baseline.
- **GTR2 Proton/DXVK 32-bit GPU smoke (2026-12-03, verified):** GTR2.exe is PE32. Host lacks 32-bit NVIDIA Vulkan ICD/libs by default; resolved by extracting matching NVIDIA 580.196.07 32-bit libs from official `.run` (`--extract-only`), copying required SteamRT i386 X11 libs into that 32 dir, creating i686 ICD JSON with absolute `library_path`, and running with `VK_ICD_FILENAMES=<i686.json>:/usr/share/vulkan/icd.d/nvidia_icd.x86_64.json`, `LD_LIBRARY_PATH=<extract>/32` (only 32 dir), `PRESSURE_VESSEL_FILESYSTEMS_RO=/sb4tbusb` (sandbox symlinks target /sb4tbusb). UMU-Proton-11.0-2e + steamrt4 + Xvfb `:79`.
  - Evidence: `GTR2_d3d9.log` reports `DXVK v2.7.1`, `Game: GTR2.exe`, `Build: x86 gcc`, NVIDIA GeForce GTX 1060 (580.196.7), D3D9 swapchain 800x600 `VK_FORMAT_B8G8R8A8_UNORM` `VK_PRESENT_MODE_IMMEDIATE_KHR`. `GTR2Config_d3d9.log` also shows NVIDIA device.
  - Window evidence: `xwininfo` showed `"GTR2"` 1280x1024+0+0, Depth 24 TrueColor, IsViewable, with 1280x960 child render surface; config dialog auto-dismissed via XTest Return. Root screenshot captured (1280x1024, 927KB PNG) in scratch.
  - **Menu automation note:** XTest/DirectInput unreliable for GTR2; Win32 `SendInput` works when run in the same Proton session. Running extra `umu-run` helper processes in the same prefix destabilized GTR2 in tests; a persistent key sender launched in the same `umu-run` batch (e.g. `.bat` starting helper + GTR2) is more stable.
  - **Still not proven:** full in-game acceptance - track load, car load, short driving session, converted-geometry validation. Main window/menu reached on GPU path; automated menu navigation did not complete a track session in this pass. No in-game acceptance claim.
