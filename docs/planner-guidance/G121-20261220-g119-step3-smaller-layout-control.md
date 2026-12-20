# G121 — G119 Step 3 + control: smaller SCGT layout and stock-track control (one run each)

- **Guidance ID:** G121
- **Status:** ACTIVE
- **Published:** 2026-12-20 01:40:00 -0500
- **Updated:** 2026-12-20 01:40:00 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N32 bisect Steps 3 and control: (A) run a smaller SCGT converted layout to test track-size/I/O; (B) run a known-good stock SCGT track (VeloparkStockCar) in the same sandbox to confirm the environment works. One run each, pre-registered. AIW and converted car already ruled out by Steps 4-5.
- **Source commit:** `866260f` (bisect steps 4-5: AIW/car ruled out)
- **Evidence base:** Bisect report `docs/planner-blocker-20261220-g119-bisect.md`; G119 sequence; prior stall evidence. Read-only inspection 2026-12-20 01:35.
- **Supersedes:** none (G119 remains ACTIVE; this is Step 3 + control)
- **Superseded by:** none

## Assessment

Steps 4-5 ruled out AIW content and the converted BMW 320si car. The stall persists with no AIW and a stock 24H car, strongly suggesting the ATLN4 track package or the environment. The `tire_manager 1172: Non-existent tire brand ""` warning appears even with a stock car, suggesting it may be benign/environmental rather than causal.

Two experiments are needed, in order:
1. **Control (stock track):** Run VeloparkStockCar (known-good, previously drove in converted cell 1) in the same sandbox with the same PLR patching procedure. If it loads → environment is fine, ATLN4 is the cause. If it also stalls → environment/setup issue.
2. **Step 3 (smaller layout):** Only if control passes. Convert and run a smaller SCGT layout (fewest instances, e.g., a layout with < 1000 TRK instances) with no AIW and stock car.

## Experiment A — Control (stock VeloparkStockCar)

**Inputs:** Existing converted VeloparkStockCar package (already in scratch from earlier cells) or stock GTR2 VeloparkStockCar. Use stock car (Ferrari 360 or 24H BMW).

**PLR:** `Track File="GAMEDATA\LOCATIONS\VeloparkStockCar\VeloparkStockCar.trk"`, `AI Database File="GAMEDATA\LOCATIONS\VeloparkStockCar\VeloparkStockCar.AIW"` (or no AIW).

**Timeout:** 120s.

**Success:** `PlayerFile::Restart` within 120s, no crash, screenshot non-black.

**Failure:** stall/crash/black frame.

**Interpretation:**
- If loads → environment OK; proceed to Experiment B.
- If stalls → environment issue (Wine/DXVK/Xvfb/config); investigate setup before any track bisect.

## Experiment B — Smaller layout (only if A succeeds)

**Inputs:** Convert one small SCGT layout (choose the one with fewest TRK instances from `scgt_track_all_layouts_20261216.json` or `layout_detail_groups()`). Use no AIW + stock car.

**PLR:** Point at the smaller layout's TRK/AIW.

**Timeout:** 300s.

**Success:** `PlayerFile::Restart` within 300s, no crash, no hang.

**Failure:** stall/crash/black frame.

**Interpretation:**
- If loads → ATLN4-specific issue (package size, a specific GMT/TRK reference, or a particular mesh). Bisect ATLN4's package (remove half the GMTs, etc.).
- If stalls → SCGT track conversion pipeline produces something that breaks loading regardless of size. Inspect TRK format, MAS references, GDB.

## Why this is the right next step

The control experiment is the single most informative test: it distinguishes "environment broken" from "ATLN4 package broken" in one run. If the environment works, the smaller-layout test narrows whether it's size or content. This follows the user's directive (no budget cap; continue until out of ideas).

## Limits

One run per experiment, one at a time. No concurrent launches. Process caps/nice/ionice. Archive evidence. No game data in git. If control fails, do not proceed to Experiment B; investigate environment first. If both fail, the cause is deeper (engine-level) and needs debugger capture (G102-style).