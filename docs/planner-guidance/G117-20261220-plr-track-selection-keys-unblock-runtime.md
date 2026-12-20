# G117 — PLR track-selection keys unblock runtime smoke (Track File / AI Database File)

- **Guidance ID:** G117
- **Status:** ACTIVE
- **Published:** 2026-12-20 01:10:00 -0500
- **Updated:** 2026-12-20 01:10:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** Unblock G116 runtime smoke by documenting the exact PLR keys that select track/AIW. No code changes, no runtime launch in this guidance.
- **Source commit:** `654aec3` (G116 preflight blocker)
- **Evidence base:** Archived PLR `/tmp/opencode/gtr2_standalone_sandbox/UserData/Shovas/Shovas.PLR` (`strings` inspection: `Track File="GAMEDATA\LOCATIONS\VeloparkStockCar\VeloparkStockCar.trk"`, `AI Database File="GAMEDATA\LOCATIONS\VeloparkStockCar\VeloparkStockCar.AIW"`, `Vehicle File=...`, `Reserved Vehicle File=...`); `runtime_sandbox.py` `parse_session_results` reads `Scene=`/`Track Length=` from the *Results* output, not the PLR. Read-only inspection 2026-12-20 01:05.
- **Supersedes:** none (G116 remains ACTIVE; this removes its blocker)
- **Superseded by:** none

## Finding

The worker's preflight search for `Scene=` in the PLR was the wrong key. GTR2 selects the track via the PLR's:

- `Track File="GAMEDATA\LOCATIONS\<Layout>\<Layout>.trk"`
- `AI Database File="GAMEDATA\LOCATIONS\<Layout>\<Layout>.AIW"`

These are present in the archived `Shovas.PLR` (VeloparkStockCar example) and are the keys the engine reads at session start. `Scene=`/`Track Length=` appear only in the *Results* log output, which `runtime_sandbox.parse_session_results` and `acceptance_report` consume for verification.

## Exact procedure for a converted SCGT layout (e.g. ATLN4)

1. Copy the scratch PLR to a working copy (never edit the archived one).
2. Patch (in place, preserving all other keys):
   - `Track File="GAMEDATA\LOCATIONS\ATLN4\ATLN4.trk"` (or the converted layout's TRK path)
   - `AI Database File="GAMEDATA\LOCATIONS\ATLN4\ATLN4.aiw"` (the generated AIW member name)
   - `Vehicle File="GAMEDATA\TEAMS\...\*.car"` (a car present in the sandbox)
   - `Reserved Vehicle File=` same as Vehicle File.
3. Ensure the scratch GameData tree contains the converted track package (TRK/AIW/GMTs) and the car, plus stock shared metadata.
4. Launch GTR2 under standalone Wine 11.22 with that PLR; capture trace, telemetry, screenshot, minidump check.
5. Verify via `runtime_sandbox.parse_session_results` / `conversion_status.py --runtime-results` that `Scene=` matches the converted TRK and `Track Length` matches.

## Why the worker missed it

The PLR is a binary-ish INI with quoted paths; `grep` for `Scene=` returns nothing because the key is `Track File=`. The Results log uses `Scene=`. Searching the wrong artifact produced a false blocker.

## Limits

Runtime one run at a time. Pre-register success/failure criteria (G116 already does). Archive evidence. No game data in git.