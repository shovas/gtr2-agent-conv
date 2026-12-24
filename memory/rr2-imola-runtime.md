# RaceRoom Imola runtime feedback (2026-12-24)

## Status
- **Tested (offline):** RaceRoom 2 `Imola_2008` package rebuilt clean after fixes: 1592 GMT converted/0 failed, 305 media decrypted, GDB stock-key/block normalized, `Misc.gtr` + region sky MAS mounted, active-texture closure 10077/10077 resolved, 0 unresolved/unproven stages, 0 missing referenced GMTs. Evidence: `../gtr2-project-archive/runtime-evidence/rr2-imola-runtime-fail-20261224/`.
- **Observed (runtime attempt 1, failed):** GTR2 exited before `PlayerFile::Restart` with `CUBE error loading TRK ... Error loading mesh file DAY.GMT to memory`. Cause (tested by fix): converted TRK lacked mounted sky MAS; skybox child meshes (`day.gmt` etc.) were only in stock shared sky archives. Fixed by mounting region sky archive and hardening full closure to count only TRK-mounted shared archives.
- **Observed (runtime attempt 2, failed, unresolved):** after sky MAS fix, 0 CUBE/material/TRK errors; trace reached `Game::Init()`/`VidMan::Init()` then minidump, no `PlayerFile::Restart`; process stayed alive until owned kill. Not a texture/material-name closure failure.

## Plan feedback / next hypothesis (untested)
- Candidate to test before any retry: sky archive selection. RR2 Imola GDB reports `Region = CENTRAL`, so converter mounted `Skies_Central.gtr`; stock GTR2 Imola uses `Region = South` and mounts `skies_south.gtr`. This is only a hypothesis (stock has counterexamples such as Zhuhai region/sky mismatch). A controlled one-change test would swap only the mounted sky MAS to `Skies_South.gtr` (or compare both) with fresh pre-registration.
- Do not retry runtime blindly; keep one pre-registered attempt per diagnosed hypothesis.

## Links
- Mission log: `docs/current-mission.md` (2026-12-24 entry)
- Negative result: `docs/negative-results-index.md`
- Code: `raceroom_track_to_gtr2.py`, `track_material_closure.py`, `track_package_report.py`
