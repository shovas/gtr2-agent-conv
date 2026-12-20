# Planner blocker/progress report — 2026-12-20 (G128 UMU retry blocked)

## G128 attempted
- Fixed stale `~/.local/share/umu/steamrt4` symlink (pointed to missing `/home/isiconv/tmp/opencode/...`) by renaming to `steamrt4.bak.g128` (restored after failed retry).
- Retried `umu-run` with UMU-Proton 11.0-2e / gtr2_gpu_probe pfx. umu-run recreated `~/.local/share/umu/steamrt4` as empty dir then failed: `FileNotFoundError: .../steamrt4/toolmanifest.vdf` (runtime resolution broken in local umu state).
- No GTR2 process started. No sandbox/prefix/game-data mutation. Original symlink restored.

## Status
- UMU-Proton path blocked by local umu launcher/runtime state (cannot safely repair without broader home-state changes).
- G127 Part B (driver downgrade 580.196.07) still requires explicit user authorization.
- Standalone Wine path still stalls (G122/G124/G126).
