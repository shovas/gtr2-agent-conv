# RaceRoom Imola runtime feedback (2026-12-24)

## Status
- **Tested (runtime PASS — Wine Level 5, 2026-12-24):** RaceRoom 2 `Imola_2008` **PASSED** controlled NVIDIA `:82` 1280×1024 runtime load/render/telemetry smoke after adding the 2-byte trailing `\r\n` to `2008_Imola.ani` (commit `1fb6cf91`, `raceroom_track_to_gtr2._ensure_trailing_newline()`). Result: `PlayerFile::Restart` reached in 47.1 s, **0 minidumps**, **0 CUBE/material errors**, fresh engine-built `2008_Imola.hat` (1,170,381 B), monitor render `99.02%` nonblack (45,143 colors), full 3D pit-lane/grandstand/sky drive render `99.97%` nonblack (50,375 colors). Evidence: `../gtr2-project-archive/runtime-evidence/rr2-imola-2008-runtime-pass-20261224/`.
- **Exact root cause of Attempts 4/6/8 `OnScreen::Init()` hang (100% binary-proven via `GTR2.exe` disassembly, `knowledge/topics/gtr2-runtime-re.md`):**
  - Right after `OnScreen::Init()`, `Game::Init()` invokes `AnimationLoader::Load` (`0x408670`), which opened `2008_Imola.ani` (3,907 B, ending with `}` at EOF with **no trailing `\n`**).
  - `TextFile::NextLine` (`0x5d9ee0`) sets `[esi] = 3` (EOF) and skips token classification (`0x5d9060`) whenever the final line lacks `0x0a` (`\n`), returning `3` (EOF) instead of `1` (`}`).
  - `AnimationLoader::ParseObject` (`0x408202..0x408209`) loops `cmp eax, 1; jne 0x4080e0` **without checking `eax == 3` (EOF)**, causing an infinite loop on any `.ani` file ending in `}` without a trailing newline!
  - Fix shipped in `raceroom_track_to_gtr2.py`: `.ani` added to `CONFIG_SUFFIXES` and `_ensure_trailing_newline()` appends `\r\n` whenever a config lacks a trailing `\n`.
- **Historical attempts (all resolved):**
  - Attempt 1 (missing `DAY.GMT`): fixed by mounting `Skies_Central.gtr` + `Misc.gtr` in TRK.
  - Attempts 2–3 (`0x616146` AV read `0xD8` in `VidMan::Init()`): solved via binary RE (`L2BUMPSPECMAPT0SHADOW` -> `L2BUMPSPECMAPT0` needed `t3_count` clamped `6->5` + slot 3/5 MATH swap, commits `0c8da094` + `d737519b` + `shader_stage_audit.py`).
  - Attempts 4/6/8 (hang at `OnScreen::Init()`): solved via binary RE (`2008_Imola.ani` missing trailing `\n`, commit `1fb6cf91`).
- **Remaining scope:** Level 5 load/render/telemetry is verified; Level 6 full-lap playability remains separate.

## Links
- Binary RE: `knowledge/topics/gtr2-runtime-re.md` (sections `0x616146` and `0x408207`/`0x5d9ee0`)
- Evidence: `../gtr2-project-archive/runtime-evidence/rr2-imola-2008-runtime-pass-20261224/`
- Code: `raceroom_track_to_gtr2.py`, `raceroom_to_gtr2.py`, `shader_stage_audit.py`
