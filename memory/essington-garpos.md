# rF1 Essington & CampoGrande `0x51d61f` HAT-floor root cause and closure (2026-12-24)

## Status
- **Tested (runtime PASS — Wine Level 5, 2026-12-24):** rFactor 1 `Essington_Long` **PASSED** controlled NVIDIA `:82` 1280×1024 runtime load/render/telemetry smoke after applying `_ensure_hat_floor_tdf_prefixes()` (commit `1fb6cf91`). Result: `PlayerFile::Restart`, **0 minidumps**, **0 CUBE/material errors**, `99.59%` nonblack 3D drive render, **0 garages moved** (`32/32` GarPos0 + `32/32` PitPos TDF-floored). Evidence: `../gtr2-project-archive/runtime-evidence/rf1-essington-runtime-pass-20261224/`.
- **Exact binary-proven root cause (supersedes earlier "pbuildaa roof blocked ray" / `Team0`/`Team31` projection hypothesis in `21cb64c5`):**
  - Disassembling `GTR2.exe` `HATManager::Build` (`0x45dfd0`) → `TDF::FindSurfaceIndex` (`0x54e0a0`) → `Surface::MatchesMaterial` (`0x54d780`) proved that GTR2 checks `mat_name.upper().startswith(specialfx_token)` (`strstr == mat`) for every `HATTarget=True` triangle and **silently drops any triangle whose material does not start with one of the 29 `specialfx.tec` prefixes** (`0x45e16a: je 0x45e35f`).
  - On rF1 Essington, **32/32 `GarPos0`** sat on `pbuildaa*.gmt` (`PBUILDA`, non-TDF) AND **32/32 `PitPos`** sat on `track131..135.gmt` (`XXXCMWLA`, non-TDF) — so earlier `21cb64c5` projecting `GarPos0` to `PitPos` would still have landed on a non-TDF material dropped from the HAT!
  - On Formula Truck `CampoGrande` (`FT-R2` Attempt 2), **28/28 `GarPos0`** sat on `pbuild_floor.gmt` (`PBUILD_CEMENT_DARK`, non-TDF) — exact same root cause!
  - By contrast, passing tracks (`Anderstorp` `ROADCONC1`, `AMS Velopark` `ROADF`, `SCE Goiania` `CONCRETEFLOORPB`) all had TDF-valid materials under 100% of `GarPos0` and `PitPos`.
- **Universal fix (`track_to_gtr2.py`, commit `1fb6cf91`):**
  - `_ensure_hat_floor_tdf_prefixes()` renames non-TDF `HATTarget=True` floor material names in place (64-byte slot, zero GMT resize) with their matching `specialfx.tec` prefix (`CONC_`, `ROAD_`, `MARBLES_`, etc.).
  - `audit_garpos_hat_floors()` + general `_project_garpos_to_hat_floor_in_package()` check all non-sentinel teams' center + 4-wheel footprint against TDF-valid upward-facing `HATTarget=True` triangles and project only genuinely unfloored garages (no hardcoded team IDs or `y_threshold`).

## Links
- Binary RE: `knowledge/topics/gtr2-runtime-re.md` (`0x45dfd0`/`0x54e0a0`/`0x54d780`)
- Evidence: `../gtr2-project-archive/runtime-evidence/rf1-essington-runtime-pass-20261224/`, `../gtr2-project-archive/conversion-reports/tracks/hat_floor_and_gtr1_wheel_audit_20261224.json`
- Code: `track_to_gtr2.py` (`_ensure_hat_floor_tdf_prefixes`, `audit_garpos_hat_floors`, `_project_garpos_to_hat_floor_in_package`)
