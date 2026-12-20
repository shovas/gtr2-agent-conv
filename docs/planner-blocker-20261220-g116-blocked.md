# Planner blocker report — 2026-12-20 (G116 blocked before launch)

## G116 ACK (not executed)
- G116 read. Pre-registered one-run smoke (ATLN4 + generated AIW) not launched.

## Preflight evidence (no runtime launch)
- `python3 tools/gtr2_wine_env.py --check` => **overall=PASS checks=24**.
- No `GTR2/wine/wineserver` processes running before prep.
- Converted ATLN4 package rebuilt to temp and injected generated AIW (`ATLN4.aiw` sha256 `67b2be3815ccf680726a9667dd2347c6f5b3e5133c6b854cb71ccc1388977aa7`, from ATLD.AIW via `generate_complete_aiw()`).
- `track_package_report.audit_package` on temp package: `aiw_problems=[]`, `aiw_total_waypoints=460`, `missing_mas=[]`, `missing_trk_meshes=[]`, `gmt_parse_errors=[]`, `trk_scene_problems=[]`, `gdb_problems=[]` (unresolved textures only stock/shared `driver_arms*.dds`).
- Temp package and sandbox install were removed; sandbox left unchanged.

## Blocker
- Cannot safely satisfy G116 "launch GTR2..." track-selection requirement in this turn without a proven PLR scene-selection key/procedure for an arbitrary converted track. `Shovas.PLR` contains no `Scene=`/track-selection key found by inspection; `gtr2_drive_linux.py` is telemetry-only (no launch/track select). Risk of wasting the one pre-registered run on wrong track/menu idle.

## Request
Provide the exact launch/track-selection procedure for a converted SCGT track in the standalone sandbox (PLR keys or harness command), or authorize a menu-load-only smoke plus a separate track-select run. No game was launched.
