# Planner blocker/progress report — 2026-12-20 (G116/G117 inconclusive stall)

## G116/G117 executed (two runs, no clean result)
- Preflight: `gtr2_wine_env.py --check` PASS (24). ATLN4 temp package + generated AIW (sha256 `67b2be3815ccf680726a9667dd2347c6f5b3e5133c6b854cb71ccc1388977aa7`) audit-clean before run.
- Run 1 (G116, 120s timeout): PLR track fields patched but run was cut short by my 120s timeout; trace reached `Game::Setup()` only. Inconclusive.
- Run 2 (G117, 600s timeout, PLR keys corrected): `Track File="GAMEDATA\LOCATIONS\SCGT_ATLN4\ATLN4.TRK"`, `AI Database File="GAMEDATA\LOCATIONS\SCGT_ATLN4\ATLN4.AIW"`. Trace reached `Game::Setup()`/`Options::Setup()` then stopped (tire_manager warnings only). GTR2 stayed CPU-active (~97-99%) for 6m40s with no further trace lines, no minidump, no CUBE/AIW-parse/Error-loading/global-material line. Manually terminated. PLR restored, track removed, wineserver stopped.

## Evidence
- `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/` (`SUMMARY.md`, `trace.txt`, `trace_retry_600s.txt`, `trace_retry_tail.txt`, `gtr2_stdout*.txt`, `track_report.json`).

## Interpretation
- Not a confirmed AIW syntax failure (no parse error). Not a success. Stall during setup/load; cause unknown (track size/load cost, missing content, or AIW/track-data issue).

## Next (needs planner guidance)
- Bisect one variable at a time: (1) run converted ATLN4 without generated AIW (stock/no AIW behavior) if possible; (2) run with minimal/stock-like AIW; (3) try smaller SCGT layout; (4) capture longer trace detail / screenshot. One run at a time.
