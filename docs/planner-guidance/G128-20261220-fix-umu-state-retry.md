# G128 — Fix umu-run stale state and retry UMU-Proton control (one run)

- **Guidance ID:** G128
- **Status:** ACTIVE
- **Published:** 2026-12-20 02:10:00 -0500
- **Updated:** 2026-12-20 02:10:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** Unblock G127 Experiment A: `umu-run` fails with `FileExistsError: /home/isiconv/.local/share/umu/steamrt4` (stale local state). Fix the stale state, then retry the UMU-Proton control run (VeloparkStockCar) one at a time. No driver downgrade in this guidance.
- **Source commit:** `a1eb073` (G127 UMU-Proton launch blocked by local umu state)
- **Evidence base:** Blocker report `docs/planner-blocker-20261220-g127-umu-blocked.md`; `~/.local/bin/umu-run`; restored runtime `../gtr2-restored-runtime-20261215/umu-gtr2/`; `/tmp/opencode/umu-gtr2/`. Read-only inspection 2026-12-20 02:05.
- **Supersedes:** none (G127 remains ACTIVE; this fixes its blocker)
- **Superseded by:** none

## Assessment

The UMU-Proton launch failed before GTR2 started because `~/.local/share/umu/steamrt4` already exists (stale state from a previous run). This is a trivial local-state issue, not a runtime evidence issue. The fix is to remove or rename the stale directory, then retry.

The UMU-Proton path has its own 32-bit libs in steamrt4 overrides, so it may avoid the 32-bit NVIDIA userspace mismatch that plagues the standalone Wine path. If it works, we can validate runtime without driver changes.

## Fix + retry (one run)

1. **Fix stale state:** `rm -rf ~/.local/share/umu/steamrt4` (or rename to `.bak`). This is local launcher state, not game data or a prefix.
2. **Verify umu-run works:** `umu-run --version` or a trivial `umu-run echo hello` to confirm the launcher is functional.
3. **Assemble sandbox:** Use the UMU-Proton recipe from `docs/gtr2-runtime-setup.md` with the preserved runtime at `../gtr2-restored-runtime-20261215/umu-gtr2/` or `/tmp/opencode/umu-gtr2/`. Assemble VeloparkStockCar + stock car in a scratch GameData tree.
4. **Launch GTR2** under UMU-Proton, trace=1000, timeout 120s. Capture trace, screenshot, telemetry, CPU%.
5. **Restore:** kill wineserver, clean up. Restore the umu state if needed.

**Success:** `PlayerFile::Restart` within 120s, no crash, screenshot non-black > 50% (or at least telemetry displacement > 5m).

**Failure (any one):**
- Same stall → UMU path also broken; proceed to driver downgrade (G127 Part B, user authorization).
- Crash/minidump → record EIP.
- GDI black frame but session loads → partial success (telemetry validation possible).

## Why this is the right next step

The stale umu state is a trivial fix that unblocks the UMU-Proton experiment. UMU-Proton has its own 32-bit libs, so it may avoid the driver mismatch. This is the least invasive remaining option before requesting root for a driver downgrade.

## Limits

One run. No concurrent launches. Process caps/nice/ionice. Archive evidence. No game data in git. If UMU works, resume SCGT experiments using the UMU path. If it fails, request user authorization for driver downgrade (G127 Part B).