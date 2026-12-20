# G120 — G119 Step 2: minimal/placeholder AIW bisect (one run)

- **Guidance ID:** G120
- **Status:** ACTIVE
- **Published:** 2026-12-20 01:35:00 -0500
- **Updated:** 2026-12-20 01:35:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N32 bisect Step 2: run converted ATLN4 with a minimal valid GTR2 AIW (instead of the generated complete AIW) to test whether AIW content causes the setup stall. One run, pre-registered criteria. Step 1 (tire config check) found tire file syntactically normal but `tire_manager 1172: Non-existent tire brand ""` warning repeated 4x.
- **Source commit:** `ff91fc9` (step 1 tire-config inspection)
- **Evidence base:** Step 1 report `docs/planner-blocker-20261220-g119-step1.md`; G119 bisect sequence; `scgt_aiw_mapping.py` (partial_aiw_draft, generate_complete_aiw); archived PLR evidence. Read-only inspection 2026-12-20 01:30.
- **Supersedes:** none (G119 remains ACTIVE; this is Step 2)
- **Superseded by:** none

## Why Step 2 (minimal AIW) next

The stall occurs at `Game::Setup()`/`Options::Setup()` with `tire_manager 1172: Non-existent tire brand ""` warnings. This is during options/setup, which may precede AIW loading. However, the AIW is referenced in the PLR (`AI Database File=`) and the engine may validate it during setup. Testing with a minimal valid AIW isolates whether AIW content is the trigger. If it still stalls, AIW is ruled out and the cause is tire/track/car.

## Step 2 procedure (one run)

1. **Build a minimal valid GTR2 AIW** using `partial_aiw_draft()` or a hand-written minimal AIW with:
   - `[Features]` with pitlanes=1, startinggrid=1, pitspots=1, garagespots=1
   - `[GRID]` with one GridIndex/Pos/Ori
   - `[TELEPORT]` with one entry
   - `[PITS]` with one TeamIndex/PitPos/PitOri/GarPos/GarOri/ScrPos/ScrOri
   - `[Waypoint]` with number_waypoints=1, one waypoint with all required fields
   - Use a valid `wp_score=(0,0.000)` and minimal fields
   Save as `ATLN4_minimal.aiw`.

2. **Patch PLR:** `AI Database File="GAMEDATA\LOCATIONS\SCGT_ATLN4\ATLN4_minimal.aiw"` (keep Track File pointing at ATLN4.TRK, Vehicle/Reserved pointing at BMW).

3. **Launch:** standalone Wine 11.22, Xvfb :79, trace=1000, timeout 300s. Capture trace, screenshot, telemetry, CPU%.

4. **Restore:** PLR, remove track, kill wineserver.

## Pre-registered criteria

**Success:** `PlayerFile::Restart` within 300s, no crash, no hang, screenshot non-black > 50%.

**Failure (any one):**
- Crash/minidump (record EIP).
- CUBE/AIW/material error.
- Hang (CPU ~97% with no trace progress for > 120s).
- Black frame.

**Interpretation:**
- If it loads → original AIW content caused the stall; iterate AIW fields (start with tire_manager brand "").
- If it still stalls → AIW is not the cause; proceed to Step 5 (stock car / 24H) or Step 4 (no AIW).

## Why this is the right next step

Minimal AIW is the cheapest isolation test: it changes only the AIW content while keeping track/car/PLR identical. The `tire_manager` brand "" warning is suspicious but the tire file looks normal; the AIW might reference a tire brand or the engine might validate AIW during setup.

## Limits

One run. No concurrent launches. Process caps/nice/ionice. Archive evidence. No game data in git. If it fails, record which step discriminated and proceed to next bisect step (Step 4 or 5) in a subsequent guidance. If it succeeds, record success and move to G102 or N19/N20.