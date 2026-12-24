# RaceRoom Imola runtime feedback (2026-12-24)

## Status
- **Tested (offline):** RaceRoom 2 `Imola_2008` package rebuilt clean after fixes: 1592 GMT converted/0 failed, 305 media decrypted, GDB stock-key/block normalized, `Misc.gtr` + region sky MAS mounted, active-texture closure 10077/10077 resolved, 0 unresolved/unproven stages, 0 missing referenced GMTs. Evidence: `../gtr2-project-archive/runtime-evidence/rr2-imola-runtime-fail-20261224/`.
- **Observed (runtime attempt 1, failed):** GTR2 exited before `PlayerFile::Restart` with `CUBE error loading TRK ... Error loading mesh file DAY.GMT to memory`. Cause (tested by fix): converted TRK lacked mounted sky MAS; skybox child meshes (`day.gmt` etc.) were only in stock shared sky archives. Fixed by mounting region sky archive and hardening full closure to count only TRK-mounted shared archives.
- **Observed (runtime attempt 2, failed, unresolved):** after sky MAS fix, 0 CUBE/material/TRK errors; trace reached `Game::Init()`/`VidMan::Init()` then minidump, no `PlayerFile::Restart`; process stayed alive until owned kill. Not a texture/material-name closure failure.

## Plan feedback / diagnosed static defects (2026-12-24 planner audit)
- **Skies_Central vs Skies_South refuted as missing-member cause (tested offline):** both stock GTR2 shared archives (`Skies_Central.gtr` and `Skies_South.gtr`) contain the exact same 30 entries and the exact same 10 GMTs (`DAY`, `DAYR`, `MOON`, `NIGHT`, `NIGHTR`, `SUN`, `SUNRISE`, `SUNRISER`, `SUNSET`, `SUNSETR`). Swapping sky archives alone is low-probability unless a runtime crash EIP implicates sky loading.
- **Process trap found (observed):** Attempt 2's 563 MB minidump was hashed and deleted without extracting its crash EIP / exception address / stack frames, leaving `VidMan::Init()` blind. Always extract a compact `crash_report.json` (exception code, fault address, static PE VA = `EIP - module_base`, registers, top stack frames) before deleting any minidump.
- **Ranked static defects in `rr2_imola_fixed` (tested offline against stock GTR2 tracks):**
  1. **Unsupported material flag bit `0x20000` (101 materials, e.g. `GRASS_INSIDE01..*.gmt` `GRASSBLEND_BAKE` `0x68920023`) + `0x68900123` (4):** 0 occurrences in stock GTR2 tracks (Anderstorp/Barcelona/Monza). `raceroom_to_gtr2.convert_bytes()` does not call `gmt_layout.normalize_material_tiers()` or clear unsupported Race07/RR2 material flag bits.
  2. **Non-contiguous overlapping texture tiers (2 GMTs):** `Models/pitwall01.gmt` and `Models/pitwall02.gmt` (`WALLPIT`) have `t1=(0,1), t2=(1,0), t3=(0,4)` (`t3_start=0` overlaps `t1`), matching the documented `0x5e5260 -> 0x616134` null texture-stage crash class fixed by `gmt_layout.normalize_material_tiers()`.
  3. **15 `SearchPath=` lines + 1,592 loose GMTs + 305 loose textures:** stock GTR2 TRKs have max 2 `SearchPath=` lines and pack GMTs/textures into `.gtr` archives (cf. GTR1 `0x63cfec` fixed handle-table overflow). Trimming dead/duplicate `SearchPath=` entries and packing loose track assets into `.gtr` removes both risks.
  4. **Secondary hygiene:** 1 same-name material stage conflict (`IMOLA_STRUCTURE_GENERIC_WALL_03`: `L2USEVERTEXPIXEL` vs `L2DIFFUSET0`), `2008_BANNER15.gmt` carrying material name `WC_DRIVER_ARMS`, and 0 `Light=` blocks in `2008_Imola.trk`.
- **Next step:** fix `raceroom_to_gtr2.py` (`normalize_material_tiers()` + unsupported flag clearing) and trim/pack `2008_Imola.trk` SearchPaths, then run one pre-registered Attempt 3 with mandatory minidump EIP extraction if it still faults. Do not retry blindly.

## Links
- Mission log: `docs/current-mission.md` (2026-12-24 entry)
- Negative result: `docs/negative-results-index.md`
- Code: `raceroom_track_to_gtr2.py`, `track_material_closure.py`, `track_package_report.py`
