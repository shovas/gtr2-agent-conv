# Planner blocker report — 0x51d61f track-content split (2026-12-25)

## Status
The next isolation on BassProShops500 (TRK vs MAS vs HAT) has no clean single-variable test
without a decision. Work is blocked on that decision, not on infrastructure. The control car,
harness, and sandbox are valid (control PASS on Anderstorp; restore/cmp checks pass).

## Evidence so far (all 0x51d61f after restart, cube_err=0, 0 CUBE errors)
- Converted GDB (baseline): crash.
- Stock-Anderstorp GDB with matched names: crash (session keys ruled out).
- Max Vehicles 28->1: crash.
- Team-0 GarPos on a floor: crash. All-team GarPos on a floor: crash.
- Pit-floor HATTarget on extra6/extra7: crash.
- Stock AIW: crash (AIW ruled out).
- Series tyres installed: tyre error removed, crash unchanged.
Spawn-origin GarPos on NT2003: crash.

## Why the TRK/MAS split is blocked
- Stock Anderstorp TRK: names Anderstorp meshes/archives absent from the BassProShops500 folder, so
  the load fails for missing content (inconclusive by construction).
- Stock Anderstorp MAS in place of the converted MAS: the converted TRK names meshes (extra6/extra7,
  Track01-05, pbox*) that the stock archive lacks (inconclusive by construction).
- A TRK-internal single variable exists (e.g. remove all HATTarget flags, or remove the skybox
  instance) but it changes the HAT or scene, so it tests HAT/scene, not the TRK-vs-MAS question.

## Decision needed from the planner
Choose one:
(a) Accept a TRK-internal split (HATTarget removal = HAT path; skybox removal = scene path) as the next
    pair of single variables, accepting that HAT removal changes the HAT and so is a HAT test.
(b) Build a "mesh-compatible" hybrid (converted TRK with its mesh names mapped onto a stock archive
    member set) — a larger converter-side experiment.
(c) Stop the 0x51d61f track-content search and pivot to the minidump-symbolisation route (needs a
    dump kept per run; the harness currently deletes dumps after extraction). Each run yields the
    faulting caller chain, which named HeapFree and the mesh loader on the F1 2001 crash.
Recommendation: (c) first (cheapest decisive information: the monitor-slot writer), then (a).

## Other open items (unchanged)
- F1 2001 Arrows and NSR 2004 CTS menu-stage crashes (owner of freed pointer unidentified).
- Global-material failures: Top Race (ROAD_v2), F1 2000 (WC_DRIVER_ARMS), NT2003 (UNIVERSAL).
- Level 5 not passed for NT2004, NSR, F1 2000, F1 2001.
