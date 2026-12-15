# Sim Inventory / Driver-Fit Matrix (verified observations)

> **Historical snapshot (2026-12-03).** Early dry-run discovery results are
> superseded by the live per-workstream status and comprehensive next-steps plan
> in `docs/current-mission.md` (§2/§10/§12/§13) and `docs/conversion-matrix.md`.
> Do not use the old "0 items" dry-run rows below as current coverage.

Snapshot: 2026-12-03. Evidence-first; records only verified observations. Sources are read-only corpora under `../isimotor/` (not in repo).

## Verified dry-run observations

| Corpus (../isimotor) | Driver | Command | Items | Errors | Notes |
|---|---:|---|---:|---:|---|
| GTLSteam/GameData | `gtl_whole_game.py --dry-run` | verified 2026-12-03 | 11 | 0 | GTL locations discovered. |
| Automobilista/GameData | `rf1_whole_game.py --dry-run` | verified 2026-12-03 | 1 | 0 | Matches prior handoff (1 item). |
| GTR1Vanilla/GameData | `rf1_whole_game.py --dry-run` | verified 2026-12-03 | 0 | 0 | No .scn-discovered locations; layout/format delta, not driver crash. |
| BMWM3Challenge/GameData | `rf1_whole_game.py --dry-run` | verified 2026-12-03 | 0 | 0 | No .scn-discovered locations; layout/format delta. |
| StockCarExtreme/GameData | `rf1_whole_game.py --dry-run` | verified 2026-12-03 | 0 | 0 | No .scn-discovered locations; layout/format delta. |
| RaceRoomTheGame/GameData | `rf1_whole_game.py --dry-run` | verified 2026-12-03 | 0 | 0 | Nested layout; rf1 driver does not discover items. |
| F1C/GameData | `rf1_whole_game.py --dry-run` | verified 2026-12-03 | 0 | 0 | No .scn-discovered locations; layout/format delta. |

## Prior verified measurements (from handoff/knowledge)

- GTL: 11/0err/0ur (whole-game, TMPDIR).
- RF1 (corpus as recorded): 16/0err/0ur.
- GSC/GameStockCar: 10/0err/0ur.
- Race07Complete: 67 tracks/0err, 33 cars/0err.
- Race07Vanilla: 24 tracks/0err, 5 cars/0err.
- RRTG2: 1 item, 1 invalid known HATTarget gap.
- Automobilista: 1 item, 1 converted, 0 invalid, 0 errors.

## Gaps / next inventory steps

- [ ] Confirm which corpora map to RF1-layout vs other ISIMotor layouts; inspect Location/Vehicle directory structure before assuming driver fit.
- [ ] Add dry-run inventory for Race07Complete/Race07Vanilla/Race_Steam/RaceRoom variants with `race07_whole_game.py`.
- [ ] Add vehicle-side inventory (not just locations) per sim.
- [ ] Identify encryption/format variants (JCA, ISI GM, SCE/GSC opaque GMTs) per corpus.
- [ ] Record unsupported/unknown layouts explicitly; do not force through wrong driver.
