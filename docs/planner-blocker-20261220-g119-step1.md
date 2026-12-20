# Planner blocker/progress report — 2026-12-20 (G119 step 1 offline)

## G119 Step 1 (tire config check, offline)
- Car used by PLR: `GAMEDATA\TEAMS\BMW 320SI 2008\1\00001_08_BMW_TEAM_UK.CAR` (actual dir `BMW 320si 2008/1/00001_08_BMW_Team_UK.car`).
- Tire file present: `Teams/BMW 320si 2008/2008_Yokohama_RWD.tyr` (WTCC RWD 2008, looks syntactically normal; slip curves present).
- Trace warning: `tire_manager 1172: Non-existent tire brand ""` repeated 4x during `Options::Setup()` (same in both runs). No other tire/brand key obvious in .car grep.
- No .tbc in that car folder.
- Stall symptom remains: CPU-active 6m40s at `Game::Setup()`/`Options::Setup()` with no further trace progress, no minidump, no CUBE/AIW/material/parse error.

## Not done
- Runtime bisect steps 2-5 not executed (would need one-run-each pre-registered sessions; Step 5 limited because sandbox Teams contains only `BMW 320si 2008` and `24H`).

## Request
Pick next bisect step (Step 2 placeholder/minimal AIW, or Step 4 no-AIW, or Step 5 24H car) and confirm pre-registration.
