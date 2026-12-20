# Planner blocker/progress report — 2026-12-20 (G127 UMU-Proton blocked)

## G127 Experiment A (UMU-Proton) not executed
- Attempted to launch via `~/.local/bin/umu-run` with UMU-Proton 11.0-2e (restored runtime present at `/tmp/opencode/umu-gtr2/UMU-Proton-11.0-2e-x86_64`, pfx present).
- umu-run failed before GTR2 launch: `FileExistsError: [Errno 17] File exists: '/home/isiconv/.local/share/umu/steamrt4'` (local umu launcher state issue). No GTR2 process started, no sandbox/prefix mutation.

## Status
- G127 A blocked by local umu-run state (not GTR2/runtime evidence).
- G127 B (driver downgrade to 580.196.07) requires explicit user authorization (root/sudo, system impact).
- No other safe actionable env fix identified.

## Evidence
- Command output captured in `/tmp/g127_gtr2.out` (local).
