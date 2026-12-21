# G129 — Request user authorization: downgrade NVIDIA driver to 580.196.07

- **Guidance ID:** G129
- **Status:** SUPERSEDED
- **Published:** 2026-12-20 02:20:00 -0500
- **Updated:** 2026-12-21 02:00:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** Runtime environment fix: all standalone Wine paths stall (E1-E5, G126 LD_LIBRARY_PATH, G127 UMU-Proton blocked by local state). The prime suspect is the NVIDIA driver update (580.196.07 → 580.196.11). This guidance requests user authorization for a driver downgrade to 580.196.07, which matches the archived working runtime (15/15 probes, stock Ferrari 360 drove). No code changes, no runtime launch in this guidance.
- **Source commit:** `1013692` (G128 UMU retry blocked by runtime state)
- **Evidence base:** G128 blocker report `docs/planner-blocker-20261220-g128-umu-retry-blocked.md`; G126 report `docs/planner-blocker-20261220-g126-ldpath-icd-fix.md`; G125 comparison `docs/planner-blocker-20261220-g125-archived-runtime-compare.md`; archived working evidence `standalone-wine-20261216/summary.json` (driver 580.196.07); `tools/gtr2_wine_env.py`. Read-only inspection 2026-12-20 02:15.
- **Supersedes:** none (G127/G128 remain ACTIVE; this is the authorization request)
- **Superseded by:** G134 (2026-12-21): archived working Dec 16–18 DXVK logs report NVIDIA 580.196.11, so the 580.196.07→580.196.11 driver-update premise is unsupported; do not pursue driver downgrade as the leading fix. See `G134-20261221-runtime-r2-lavapipe-config-rebind-and-premise-corrections.md`.

## Summary of findings

Every runtime path now stalls identically:
- Standalone Wine 11.22-vulkan: E1 (fresh Xvfb), E2 (fresh sandbox), E3 (no trace), E4 (fresh prefix), E5 (diagnostic capture) — all stall at `Game::Setup()`/`Options::Setup()` with `tire_manager 1172` warnings, CPU ~97-99%, no crash.
- G126 LD_LIBRARY_PATH + ICD fix: still stalls.
- UMU-Proton: blocked by local umu state (stale symlink + missing toolmanifest.vdf).

The only variable that changed between the working runtime (2026-12-16, 15/15 probes, stock Ferrari 360 drove) and now is the **NVIDIA driver: 580.196.07 → 580.196.11**. Wine binary, EXE, and Config.ini hashes are unchanged. The 32-bit userspace extract (580.196.07) is mismatched with the 64-bit/kernel (580.196.11), and correcting the path/LD_LIBRARY_PATH did not help.

## Request: user authorization for driver downgrade

**Action:** Downgrade NVIDIA driver from 580.196.11 to 580.196.07.

**Rationale:** This is the exact driver version used in the archived working runtime (standalone-wine-20261216, 15/15 probe layers passed, stock Ferrari 360 entered session and rendered cockpit). The minor version update (07 → 11) is the only identified environmental change.

**Impact:** Requires root/sudo. May affect other GPU-accelerated applications. The 580.196.07 driver package should be available from NVIDIA's archive or the restored runtime assets (`../gtr2-restored-runtime-20261215/nvidia-580.196.07-extract/`).

**After downgrade:**
1. Re-run `tools/gtr2_wine_env.py --check` (15/15 layers).
2. Run the VeloparkStockCar control (one run, pre-registered).
3. If it loads, resume SCGT experiments (G119-G121) and G102.

## Alternative (no root)

If the user does not want a driver downgrade:
- **Fix the broken 32-bit ICD path** (config bug, not causal but should be fixed): `~/.local/share/vulkan/icd.d/nvidia_icd.i686.json` points to `/tmp/opencode/...` but the extract is at `/tmp/opencode/...`. Update the JSON to point to the correct path.
- **Use the archived Wine build directly** with the 580.196.07 extract for both 32 and 64 bit, bypassing the system driver. This may work if the archived build is self-contained.
- **Accept the runtime blocker** and continue offline-only work (N19/N20 maintenance, N32 AIW reverse-engineering without runtime validation).

## Why this is the right next step

All non-invasive runtime fixes have been exhausted (E1-E5, G126, G127, G128). The driver update is the only identified environmental change. A downgrade to the known-working version is the most reliable fix. The user must authorize it because it requires root and affects the system.

## Limits

No runtime launch in this guidance. Driver downgrade requires explicit user authorization (root/sudo). If authorized, the worker should re-run the probe suite and the VeloparkStockCar control before any SCGT experiment. If not authorized, the project continues in offline-only mode.