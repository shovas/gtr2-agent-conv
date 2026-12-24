# rF1 Essington GarPos floor projection (2026-12-24)

## Status
- **Tested (offline):** Implemented `_has_hat_floor_at()` and `_project_garpos_to_hat_floor_in_package()` in `track_to_gtr2.py`. Essington Team0 and Team31 GarPos0 (which had no HATTarget=True floor below them — pbuildaa* roof blocked the ray) are projected to their PitPos (which has a floor). Verified: both now have HATTarget=True floor. Evidence: commit `21cb64c5`.
- **Root cause (from planner RE):** `0x51d61f` crash is caused by NULL `wheel[i].current_hat_triangle` (written at `0x57f97e` from `HATManager::Query`). When any wheel has no HATTarget=True triangle below it, the pointer stays NULL and monitor UI update `0x51d550` dereferences `[edx+0x54]` unguarded. Essington Team0/Team31 GarPos0 sit 0.74m behind track135.gmt with pbuildaa10.gmt's overhead roof (y=+2.34..+6.17) blocking the ray.
- **Fix:** Project unfloored GarPos0 entries onto nearest HATTarget=True apron surface toward PitPos. Verified offline that both positions now have floor triangles.

## Links
- Mission: `docs/current-mission.md` (Step 2A)
- Code: `track_to_gtr2.py` (`_has_hat_floor_at`, `_project_garpos_to_hat_floor_in_package`)
- Tests: `tests.test_track_to_gtr2_fallback` (27 OK)
