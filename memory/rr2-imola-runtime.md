# RaceRoom Imola runtime feedback (2026-12-24)

## Status
- **Tested (offline):** RaceRoom 2 `Imola_2008` package rebuilt clean after fixes: 1592 GMT converted/0 failed, 305 media decrypted, GDB stock-key/block normalized, `Misc.gtr` + region sky MAS mounted, active-texture closure 10077/10077 resolved, 0 unresolved/unproven stages, 0 missing referenced GMTs. Evidence: `../gtr2-project-archive/runtime-evidence/rr2-imola-runtime-fail-20261224/`.
- **Observed (runtime attempt 1, failed):** GTR2 exited before `PlayerFile::Restart` with `CUBE error loading TRK ... Error loading mesh file DAY.GMT to memory`. Cause (tested by fix): converted TRK lacked mounted sky MAS; skybox child meshes (`day.gmt` etc.) were only in stock shared sky archives. Fixed by mounting region sky archive and hardening full closure to count only TRK-mounted shared archives.
- **Observed (runtime attempt 2, failed, unresolved):** after sky MAS fix, 0 CUBE/material/TRK errors; trace reached `Game::Init()`/`VidMan::Init()` then minidump, no `PlayerFile::Restart`; process stayed alive until owned kill. Not a texture/material-name closure failure.
- **Observed (runtime attempt 3, failed, unresolved):** rebuilt with `Skies_South.gtr` (matches stock Imola) plus converter fixes (material tier normalization + non-stock `0x20000` flag clear). Same symptom: 0 CUBE/material/TRK errors, trace stopped at `VidMan::Init()`, minidump produced, no `PlayerFile::Restart`. Crash report extracted before dump deletion: access violation read `0xd8` at `GTR2.exe+0x216146` (module base `0x110000`, static VA estimate `0x616146`; handler-frame EIP was `ntdll.dll`). Evidence: `attempt3_failure.json`, `a3_crash_report.json`.

## Plan feedback / hypotheses
- **Disproven planner claim (tested):** `Skies_Central.gtr` and `Skies_South.gtr` are NOT identical (different GMT bytes/content; names/order also differ). Sky swap was therefore a valid controlled hypothesis, but it did **not** change the outcome.
- **Confirmed converter defects (fixed):** RaceRoom GTR2-layout GMTs had non-contiguous material tiers (e.g. `pitwall01/02` `t1=(0,1) t2=(1,0) t3=(0,4)`) and 101 materials carried non-stock `0x20000` flag; `raceroom_to_gtr2.convert_bytes()` now normalizes tiers/clears unsupported flags. These fixes did not resolve attempt 3.
- **Untested next hypotheses:** remaining planner-identified static defects (15 SearchPaths + 1592 loose GMTs/305 loose textures vs stock max 2; same-name material stage conflict `IMOLA_STRUCTURE_GENERIC_WALL_03`; `2008_BANNER15.gmt` naming material `WC_DRIVER_ARMS`; 0 `Light=` blocks) and other VidMan::Init-time content issues. Next step should use the extracted crash offset (`GTR2.exe+0x216146`) for RE/minidump-backed diagnosis before another runtime attempt.

## Links
- Mission log: `docs/current-mission.md` (2026-12-24 entries)
- Negative result: `docs/negative-results-index.md`
- Code: `raceroom_track_to_gtr2.py`, `track_material_closure.py`, `track_package_report.py`, `gmt_layout.py`
