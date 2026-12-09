# Current mission — generalize converted-car acceptance beyond the BMW

Status: ACTIVE (created 2026-12-08). `AGENTS.md` points here; update this
file as workstreams complete. Pushes still require an explicit prompt.

## Objective

The Race07 BMW 320si 2008 conversion is proven end-to-end (pristine
client, session entry, pit exit, full lap, `LAP COMPLETE 0->1`;
commit `aabd63a`, pushed). Generalize that acceptance: prove the
converter's client-loadability fixes work for other converted cars,
tracks, and views — not just the car/layout they were decoded from —
and fix any gaps found, in the converter (not by hand-patching
sandbox archives).

## Baseline (evidence)

- BMW lap on pure converter output: `~/tmp/opencode/gtr2_bmw_evidence/`
  (`p508_lap6.png`), `/tmp/bmw_drive_log7.csv` (t=268.5 LAP COMPLETE).
- Converter fixes in `race07_vehicle_to_gtr2.py`: prefixed-DDS
  unprefixed aliases; FRESNEL stage rename; constructed texture names
  (`%02d` counter + sibling aliases); split-field join for
  alternate-family (`24`/`0xFFFFFFFF`) texture records; alternate-family
  gate normalization (→1); tier normalization on the packing path.
  Findings: `docs/format-findings.md` §16.
- Sandbox working config: pristine exe, PLR = GP Hockenheim +
  manual bindings (`Shovas.PLR.bak-p486-gphock`), driver
  `gtr2_drive_linux.py --aiw …/Hockenheim/GPHockenheim.AIW`.
  NT/GP trap: PLR track and `--aiw` must name the same layout.

## Workstreams

### WS1 — Second-car end-to-end verification (Amazon) — DONE 2026-12-08

Converted with zero unresolved refs/textures/cas (136-member MAS);
installed at sandbox `Teams/GT/Amazon`, PLR `Vehicle File` =
`GAMEDATA\TEAMS\GT\AMAZON\52\00052_AMAZON.CAR`. Pristine client:
session entered first try (telemetry `Volvo Amazon`, no minidumps,
no vehgen/SLOT000 errors in trace), cockpit renders (wood dash/tach),
drive script merged onto pit lane at 7 m/s with sustained position
deltas. No converter fixes needed — the BMW-derived rules generalize.
Evidence: `~/tmp/opencode/gtr2_amazon_evidence/` (`p510_amazon.png`,
`p511_amazon_drive.png`, `amazon_drive_log.csv`). PLR backup before
switch: `Shovas.PLR.bak-p509-amazonpre` (BMW p486 config).

Convert the Race07 Amazon (`Race07Complete/GameData/Teams/Amazon`)
with `race07_vehicle_to_gtr2.py` into scratch, inspect the report
(unresolved refs/textures/cas must be empty or explained), install
into the sandbox Teams tree with a matching PLR `Vehicle File`
(series segment included), and verify in the pristine client:

- monitor/garage loads without new minidumps or `SLOT000` failures;
- DRIVE enters session; telemetry binds (`$rFactorShared$` name =
  Amazon, finite pos, gear/rpm live);
- cockpit screenshot from in-session view (mean brightness non-black,
  driver/cockpit geometry visible);
- car moves under `gtr2_drive_linux.py` (pit-lane phase, pos deltas);
- any material/vehgen errors in `trace.txt` root-caused; fixes go in
  the converter + regression tests, never as sandbox-only MAS patches.

Done when: Amazon session entry + movement evidence captured, or a
blocker is root-caused to a converter gap that is then fixed and
re-verified.

### WS2 — SHOWROOM check on the BMW rebuild6 archive — DONE 2026-12-08

SHOWROOM renders the full textured BMW body/livery on pure rebuild6
(`~/tmp/opencode/gtr2_bmw_evidence/p527_showroom_rebuild6.png`); no
material errors. The `tier_normalizations` no-op (BODY flags bit
`0x40` unset vs sandbox bytes) is cosmetic for this archive —
recorded here, no fix pursued unless a future car shows otherwise.

### WS3 — Whole-game batch sanity — DONE 2026-12-08

Limited whole-game run (6 cars: Amazon, BMW 320si 2008, BMW_2002,
BMW_CSL, BMW_M3_GT2, Cadillac): all converted + validated
(`~/tmp/opencode/wholegame_ws3/conversion-report.json`),
`unresolved_refs` empty at summary level, 0 failed meshes. Per-car
unresolved textures found: BMW_2002 `windows_d.dds`/`ows_d.dds`,
BMW_M3_GT2 `WINDOWS_EXT.DDS`. Root causes: `windows_d.dds` exists
only as car-prefixed `2002_Windows_D.dds` (fixed via new
`_archive_suffix_alias` fallback in both resolution passes +
regression tests; reconversion shows it resolved, MAS contains both
names); `ows_d.dds` is a parser fragment artifact (never a loader
name — left unresolved deliberately); `WINDOWS_EXT.DDS` does not
exist anywhere in Race07Complete (genuinely missing source asset —
left unresolved). Full-corpus batch remains available via the same
driver (`--kind car|track|both`, resumable).

### WS4 — Bonus round-trip criteria — DONE 2026-12-08

Pit-in completed on pure converter output (rebuild7): lap →
pit-lane → `PIT-IN STOPPED at box area pit_k=93` (t=463.4,
`/tmp/bmw_bonus_reb7_log.csv`, screenshot `p545_pitin7.png`, no
minidump). Root cause of the original crash and fix: the pit-crew
loader runs before the car MAS is registered in its file search, so
it can only open wheel-assembly GMTs/textures that exist as loose
files beside the `.cas`; without them its loads fail
(`Pit-crew mesh error`, trace) and `FuelController`'s matrix copy
(`0x4fa40d`) dereferences null at box approach. Stock cars are
unaffected (boot-registered MAS). Converter fix:
`_emit_loose_wheel_copies` writes wheel-family GMTs (WHEEL / CENTER
/ LID / BRAKEDISC / SPINDLE tokens) plus their referenced textures
(exact, constructed, and archived-prefixed forms) loose into the
car dir and each `.car` subdir, with regression tests. Earlier
detail record follows.

### WS4 detail record (pit-in investigation)

- Second layout: **DONE 2026-12-08.** PLR switched to Anderstorp
  (`3Anderstorp.TRK` + `3Anderstorp.AIW`, backup
  `Shovas.PLR.bak-p528-gphock`); converted BMW completed a full lap
  (`LAP COMPLETE 0->1`, t=279.9 s, `/tmp/bmw_anderstorp_log.csv`,
  screenshot `p529_ander_lap.png`).
- Pit-in: **BLOCKED (root-caused to pit-crew loader rejection).**
  `--bonus` run completed the lap (t=279.4) and the pit-in entry
  switch (main dist 3339), drove the pit lane cleanly to pit_k=82
  (lat ≤2.6), then the client crashed with a null-deref access
  violation shortly before the box-stop zone (pit_k≥88); telemetry
  froze for the remaining script time (minidump
  `GTR2_1.1000-20261208-222340-280-284.dmp` in sandbox Log/Minidump,
  536 MB, not copied). Investigation (2026-12-08):
  - Exception EIP `0x4fa40d` = `rep movs` (64-byte matrix copy) in
    function `0x4fa390`, RTTI-identified as a `FuelController`
    vtable slot (`..\Source\pitcrew.cpp` strings adjacent in
    `.rdata`); destination `[target+0x88]+0x4c` is null.
  - Precursor in every converted-car session trace: `pitcrew.cpp:699
    Pit-crew mesh error: Error loading mesh file … to memory` ×8 at
    `PitAction::Init`, **before** player `VehGraphics::Init`.
    Stock Ferrari control on the same layout: **0 errors**.
  - Call chain traced: pit-crew loader `0x4fa460` → open helper
    `0x5d6da0` → `0x5d6d60` → GMT parser `0x5d68d0` returns error
    for converted wheel GMTs. With WHEEL_SHADOW `.cas` lines
    commented, the same 8 errors recur naming CENTER_* wheel GMTs —
    rejection is generic to converted wheel GMTs in the pit-crew
    loader context, not shadow-specific and not `.cas`-driven.
  - Exonerated by experiment: packing `AmbientShadA.dds` (errors
    persist), clearing record bit29 on shadow GMTs (persist),
    GMT header flags (stock also `0x20`), texture contents/names,
    material equivalence vs sandbox archive, scripted lat/speed.
  - Working hypothesis: pit-crew loader (pre-vehgen MAS registration
    context and/or direct-parser layout expectations) rejects
    verbatim Race07-layout wheel GMTs that the vehgen serializer
    path accepts; the resulting incomplete crew object leaves
    FuelController's matrix-copy destination null at box approach.
  - Next experiments when resumed: (a) breakpoint-trace parser
    `0x5d68d0` rejection field for one failing (converted) vs one
    passing (stock) shadow GMT in the pit-crew call context;
    (b) if a single header/record field discriminates, encode the
    fix in the converter with tests and re-run `--bonus`.

### WS5 — Fixes, tests, docs (as needed by WS1–WS4)

Any gap found becomes a converter fix in `race07_vehicle_to_gtr2.py`
(or `gmt_layout.py`) with a regression test in
`tests/test_race07_vehicle_pipeline.py`, quick-tier tests before any
reconversion (per `docs/testing-protocol.md`), normal tier before
commit, `CHANGES.md` entry, and a local commit per coherent change.
No push without an explicit current-turn prompt.

## Risks / operational notes

- Boot landing screen varies (MAIN MENU vs SUMMARY); navigation must
  handle both (original click protocol from MAIN MENU; CONTINUE
  long-press from SUMMARY). Never click LOAD LAST SAVED.
- No test suites or conversions while a drive run is in progress
  (input timing contention); kill the game before heavy CPU work.
- Sandbox installs: back up the previous MAS/.cas first (pattern:
  `~/tmp/opencode/bmw_sandbox_backup_p488/`); sync root and `1/` `.cas`
  copies (the `1/` copy shadows root edits).
- Evidence goes to `~/tmp/opencode/gtr2_bmw_evidence/` (or a sibling
  per-car dir) and `/tmp/*_drive_log*.csv`; summarize paths here.
