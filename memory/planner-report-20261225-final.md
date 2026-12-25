# Planner report — 2026-12-25 (breadth-sweep Level 5 status)

Status: offline Wave 2 diagnosis complete; Level 5 runtime breadth blocked at one crash class.
Facts are dated and evidence-linked; interpretation is marked.

## Commits this cycle (verified)
- 69a68e0f  F1 2001 family: ancestor `Graphics=*.gen` resolved (14/14 roots, 29 cars, 0 missing refs).
- 5fe4698e  Wave 2 diagnosis (f1c/nt2004 were my invocation errors; NSR PaceCar = sibling-series source dependency).
- 6b0076ca  Shared `TireBrand=*.tbc` above series root → `.tyr` emitted (NSR 2004 CTS). Runtime effect: none observed.
- 1e1e49bf  Lexus correction: Lexus car+track already Level 5 PASS in Wave 1.
- 457598b7  CAS SearchPath order: `<TEAMDIR>` before `<VEHDIR>` (stock order). Fixed `CUBE error ... CDB.GTR` on F1 2001.
- Quick/normal tiers: normal run 818 tests, failures only the docs-count guard (fixed). Quick green on targeted modules (68 OK).

## Level 5 status (Wave 1–3 breadth)
- PASS (Wave 1, `runtime-evidence/l5-breadth-20261224/breadth_results.json`): Volvo, Copa, TC2000, Lexus, Superleague (cars); Volvo, Copa, Superleague, TC2000, Lexus (tracks).
- FAIL: Top Race track (`ROAD_v2` global-material, X-marker trigger) and car (minidump); F1 2000 (`WC_DRIVER_ARMS`); NT2003 track (0x51d61f after restart; spawn HAT and GarPos hypotheses rejected); NT2003 car (`UNIVERSAL` global material).
- FAIL (new): NSR 2004 CTS car 105 — menu-stage ntdll crash (0x4a6f6/0x59042/0x5e7036 across three packages).
- FAIL (new): F1 2001 Arrows Bo14 — CDB error FIXED; menu-stage ntdll crash (0x59eb3 / 0x75481).
- NOT RUN: NT2004 track (converts; BassProShops500 0 problems without --limit).

## The one open crash (decision needed)
- Control (stock GTR1 Ferrari 360, same harness/PLR path, Anderstorp): PASS, restart=1, 0 minidumps.
- NSR 105 and F1 2001 Arrows: crash inside `ntdll.dll` after `Options::Setup` and four `tire_manager Non-existent tire brand ""` lines, before `PlayerFile::Restart`. The control has the same four lines and does not crash.
- Hypotheses tested and REJECTED: missing HDC beside car (2026-12-25); missing `.tyr` for TireBrand (2026-12-25); CDB SearchPath order (fixed a different error, crash remained); nesting depth (CDB error only).
- Next single variable options (planner to choose):
  (a) symbolise the minidumps (`crash_report_*.json` plus module base) and locate the faulting caller;
  (b) swap only the PLR car line to the GTR1 control car with the F1 2001 package on disk (isolates PLR vs package);
  (c) move the F1 2001 car into the GTR1 control's exact folder structure (isolates folder layout).
- Each is one runtime attempt; the harness is valid (control PASS).

## Remaining work list
1. Resolve the menu-stage ntdll crash (decision: option a, b or c above).
2. Global-material lookup rule (UNIVERSAL / ROAD_v2 / WC_DRIVER_ARMS) — binary RE or stock comparison.
3. NT2003 0x51d61f root cause — spawn HAT and GarPos ruled out; candidates engine-state/car content.
4. NT2004 track Level 5 smoke (not yet run).
5. Refresh `docs/conversion-matrix.md` / `docs/simulator-coverage.md` with Wave 1 results (worker plan item 1/5; not yet done).

## Process notes for the planner
- Repeated normal-tier failures were only the docs-count guard after each added test; counts now 599 / 818 / 1443 (loader-authoritative).
- Two invocation mistakes (`--limit` truncates archive conversion silently; wrong `--only` key) cost time; the silent truncation is a converter defect (members past `limit` are not counted as copied/failed).
