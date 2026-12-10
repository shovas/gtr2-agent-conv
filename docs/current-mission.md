# Current mission — converted-track acceptance: plan

Status: ACTIVE (created 2026-12-10; supersedes the previous
track-side mission, whose blockers are carried forward as concrete
tasks below). `AGENTS.md` points here. Pushes require an explicit
prompt; commits may be automatic.

## How to read this plan

- **Verified** = backed by recorded evidence (tests, conversion
  reports, client runs, measurements).
- **Planned** = next steps, each with a done-when criterion.
- **Blocked** = requires the client/sandbox or a resolved upstream
  item; see Operating notes before starting any attempt block.

## Objective

Finish track-side acceptance for converted Race07 content: prove a
converted track can be **entered and driven** beyond Curitiba, and
eliminate the three defects that block Brno — white sky, pit-box
wedge, session-start crash — each of which now has a concrete
root-cause lead or a bounded experiment. In parallel, correct the
user-facing documentation/tooling that still contradicts verified
reality, and quantify the resolver work with a fresh corpus run.

## Baseline (verified facts; do not re-derive)

- Converted BMW 320si: laps, pit-in, cockpit, telemetry. Amazon /
  SEAT Leon 2008 / BMW_2002: entry + pit-lane drive. Cadillac:
  session entry + auto-mode engagement; manual scripted engagement
  stalls deterministically (documented limitation). Curitiba:
  converted track loads and drives.
- Full batch (pre-resolver-fix): 33/33 cars, 67/67 tracks converted
  and validated; track unresolved = 126 distinct names (66 absent,
  60 present elsewhere).
- Brno entry tally: 3 successes / ~186 attempts (0 since the early
  cluster); all later DRIVE presses crash at `0x432070`
  (FootController `[this+0x10]` null).
- gdb trace on Brno: bone registry healthy (counts 14–69, 45
  dominant); crash occurs inside creation path regardless.
- Brno `.trk` declares `BRNO_COLLISION` (`CollTarget=True`) that
  stock lacks; CollTarget instances 414 vs stock 354; converted MAS
  carries 283 extra GMTs (crowd/twalls/wallback) and lacks 99 stock
  GMTs.
- Converted Brno packs `skyboxi.dds` = 240 B 8×8 DXT5 (Race07
  placeholder) while stock ships 1024×128 DXT5 in LowTex; converted
  `.trk` lists `Brno.gtr` before `3Brno_LowTex.gtr`.
- Anderstorp binds first try in the same sandbox/PLR; Curitiba
  drives. Driver GMTs md5-identical to stock.

## Measured reality (2026-12-10)

- Post-fix track corpus (`wholegame_tracks2`, `--kind track
  --no-resume`, 2 jobs, 5400.5 s): 67/67 tracks converted, 0
  invalid/errors; unresolved texture refs = 107 distinct names =
  44 missing source, 61 ambiguous cross-track contents (left
  reported by design), 2 fragment artifacts (`1.dds`, `2.dds`).
  `placeholder_skipped = 1`, only for `track:Brno` (the sky
  placeholder skip).
- Test tiers (measured/recorded): quick 242 tests / 0 failures /
  3 skipped / 63.1 s (29 modules); normal 359 tests / ~900 s
  (recorded 2026-11-30); full 921 tests / ~1,306 s (recorded).
  The ≤60 s / ≤5 min budget guidelines are stale.
- Disk ~285 G free. Scratch: `cleanup-20261207.deleteme` ~66 G
  (56 G + the 9.3 G `wholegame_full1`), `wholegame_tracks2`
  5.1 G (active work), sandbox ~3.1 G, sandbox minidump 562 MB
  (still present; WS8 item 2).

## WS1 — Sky whiteout

### Status
Implemented (converter skip + regression test); visual cockpit
confirmation blocked by the session-start race.

### Verified
- Root cause: converted MAS packs Race07's 8×8 DXT5 `skyboxi.dds`
  (240 B placeholder) which shadows stock's 1024×128 DXT5 in the
  declared LowTex MAS; MASFile order (Brno.gtr before
  3Brno_LowTex.gtr) makes the local placeholder win.
- Fix landed (commit `0977b76`): tiny sky-class members (<1024 B,
  names containing `sky`, `cloud`, `star`, `skybox`) are skipped
  when a stock sibling MAS archive declared alongside the converted
  track carries a same-named member larger than 1024 B. Report
  counter `placeholder_skipped`; regression test
  `test_sky_placeholder_skipped_when_stock_larger` in
  `tests/test_race07_pipeline.py`.
- Structural verification: sandbox `GameData/Locations/Brno/Brno.gtr`
  contains no `skyboxi.dds` member; sibling `3Brno_LowTex.gtr`
  still ships `SKYBOXI.DDS` (1024×128).
- Sandbox A/B (headless GRID capture) showed no visual change; no
  cockpit confirmation (session still crashed at DRIVE due to the
  FootController race).
- Open question: the wholegame output tree contains none of the
  sibling MAS files declared by the Brno `.trk`
  (`3Brno_LowTex.gtr`, `4Brno_LowTex.gtr`, `Skies_Central.gtr`,
  `Misc.gtr`, `TeamMaps2.GTR`, `Brnomap.gtr`); confirm the stock
  sky is reachable via those declared sibling MAS files in an
  installed tree.

### Next steps
1. Verify the declared sibling MAS files are present in an
   installed Brno tree; confirm `SKYBOXI.DDS` (1024×128) is present
   in `3Brno_LowTex.gtr` and that no other 8×8 sky-class
   placeholder shadows it.
2. Visual cockpit confirmation remains blocked by the session-start
   race (WS3); record that blocker explicitly instead of
   re-attempting the A/B.

### Done when
Converted Brno's sky matches stock visually (screenshot pair), or
the structural evidence is recorded as the accepted state with an
explicit "visual confirmation blocked" note.

## WS2 — Pit-box wedge

### Status
Open (strong lead).

### Verified
- Brno `.trk` declares `Instance=BRNO_COLLISION { Render=False
  MeshFile=BRNO_COLLISION.gmt CollTarget=True }` which stock lacks;
  CollTarget instances 414 vs stock 354; converted MAS carries 283
  extra GMTs (crowd, twall, wallback) and lacks 99 stock GMTs.
- Hypothesis: Race07 collision geometry (`BRNO_COLLISION`) and/or
  extra `twall*`/`wallback` instances overlap the GTR2 pit box.

### Next steps
1. Sandbox isolation, one variable at a time, each with an
   entry+drive attempt; record position/velocity deltas:
   a. comment out `Instance=BRNO_COLLISION` in the `.trk`;
   b. additionally disable `twall_update_01..04`, `twall127`,
      `wallback`;
   c. additionally drop the 20 `2007_3DPEOPLE_*` crowd meshes.
2. If a variant frees the car: encode the exclusion in the track
   converter as an evidence-backed rule (e.g., skip `*_COLLISION`
   monolithic meshes whose instance sets `Render=False`, keeping
   per-object collision instances), with a regression test and a
   `docs/format-findings.md` addendum naming the client evidence.
3. If none frees the car: instrument the physics — breakpoint the
   wheel-ground accumulation and log contact normals at the spawn
   point (use the gdb technique proven for the Bonet registry),
   then decide between converter fix and documented limitation.

### Done when
The car moves ≥5 m from the Brno spawn under script or manual
throttle with logged position deltas, or the obstruction is
identified precisely enough to document a limitation.

## WS3 — Session-start race

### Status
Open (only the tally is known).

### Verified
- Brno entry tally: 3 successes / ~186 attempts (0 since the early
  cluster); all later DRIVE presses crash at `0x432070`
  (FootController `[this+0x10]` null).
- gdb trace on Brno: bone registry healthy (counts 14–69, 45
  dominant); crash occurs inside creation path regardless.

### Next steps
1. Measure the window: with each WS2 variant (fewer instances,
   fewer meshes), run the standard 6-attempt entry block and
   record the success rate.
2. Test universality: run the same 6-attempt block on one
   C8-heavy converted track (Hill, 1081 C8 records) and one
   C8-free track (e.g., Monza). If the race only affects heavy
   tracks, record the correlation.
3. Bound the claim in mission text: state the observed rate with
   attempt counts, never "converted tracks load" unqualified.

### Done when
Success rate is measured for at least two converted tracks and at
least one reduced-instance Brno variant, with numbers recorded.

## WS4 — Corpus quantification of resolver fixes

### Status
Done.

### Verified
67/67 tracks converted, 0 invalid/errors; 107 distinct unresolved
texture names = 44 missing source, 61 ambiguous cross-track
contents (left reported by design), 2 fragment artifacts
(`1.dds`, `2.dds`). Classification recorded in
`knowledge/topics/race07-track-acceptance.md` and `CAPABILITIES.md`.

### Next steps
None (keep the `wholegame_tracks2` report as the citable artifact;
its JSON copies are kept in `../tmpdir-cleanup-keeps-20261210/`).

### Done when
A post-fix unresolved count exists in docs and every remaining
name is classified.

## WS5 — Correct the user-facing docs and tools

### Status
Mostly done; several stale claims remain (see Problems below).

### Verified
- `conversion_status.py`: banner derived from a single constant
  (`RUNTIME_BANNER`); test
  `test_runtime_banner_pinned_to_single_constant` asserts it.
- `docs/runtime-acceptance-plan.md`: "Superseded — 2026-12-10
  update (Phase 2 complete; see `docs/status-handoff.md`)".
- `knowledge/topics/race07-track-acceptance.md` added; `INDEX.md`
  row present.

### Next steps
1. Unify the test-budget claims (they contradict measured reality):
   - `run_tests.py`: `budget = {"quick": 60, "normal": 300}` →
     measured (quick 63.1 s, normal ~900 s), or make budgets
     advisory.
   - `docs/testing-protocol.md` (~line 80): "quick tier (199)"
     → 242.
   - `docs/current-mission.md` baseline: "Normal: 422 / 0 /
     ~900 s (budget 300 s)" → 359 / ~900 s, no "(budget 300 s)".
   - `CAPABILITIES.md` line 384 (budget warnings ≤60 s / ≤300 s)
     and its "Measured" line (old quick/normal/full numbers).
   - `knowledge/topics/testing-tooling.md` and `knowledge/SUMMARY.md`
     ("quick ≤60 s, normal ≤5 min").
2. `docs/status-handoff.md` repo line: "6 commits ahead" → 8.
3. `docs/current-mission.md` baseline "Disk: 329 G free" → ~285 G.
4. Fix the `diK` typo in `gtr2_drive_linux.py` (lines 283–290).
5. Add tests for `_read_plr_bindings` / `--check-bindings`; document
   the `--plr`/`--check-bindings` options (no docs mention them).
6. Add the negative regression for the sky-skip rule (tiny
   sky-class placeholder kept when no stock sibling member is
   larger).
7. Record the structural sky verification (sandbox Brno.gtr without
   `skyboxi.dds`; sibling still ships `SKYBOXI.DDS`) in
   `knowledge/topics/race07-track-acceptance.md` and `CAPABILITIES.md`.
8. Consolidate `docs/current-mission.md` history when this mission
   closes (single summary, no per-retry tally lines) — deferred
   until all workstreams close.

### Done when
No document or tool output contradicts verified reality;
`knowledge/` contains the new findings; pre-push check passes.

## WS6 — Harness correctness and quality

### Status
Partial.

### Verified
- `gtr2_drive_linux.py` full-lap drive on Anderstorp/GP Hockenheim
  (session entry, pit lane, lap, pit-in) with the proven
  engagement sequence.
- PLR bindings introspection added (`--plr`, `--check-bindings`,
  `_read_plr_bindings`); PLR DIKs override the hardcoded keycodes
  (Shift Up=34, Shift Down=36, First Gear=33, Clutch In=16,
  Ignition=17, Starter=31).

### Next steps
1. `/tmp/brnodrive.py`: verify on Anderstorp (must reproduce a
   gear-1 engagement and movement) or drop it (it is scratch, not
   in the repo).
2. Add tests for the PLR bindings feature; document the options.
3. Budget unification (see WS5 item 1).
4. Nice-level TODO (`docs/open-issues-research.md:4244): find what
   sets nice 19 and make tooling self-set 10.

### Done when
Harness reproduces engagement on a known-good track, bindings are
validated (tests + docs), and the protocol budgets match either
the code or a documented split.

## WS7 — Breadth spot-checks

### Status
Not started.

### Next steps
Pick two tracks beyond Brno/Curitiba: one C8-free with no
unresolved refs (e.g., Monza) and one with present-in-corpus
unresolved names (e.g., Brands_Hatch: 2, Hill: 1, Brno_2010: 1).
Each: entry attempt block (6), cockpit screenshot, 60 s drive if
entry binds, trace check for material errors, minidump check.
Record both outcomes with attempt counts and evidence dirs under
`~/tmp/opencode/gtr2_<track>_evidence/`.

### Done when
Both outcomes are recorded with attempt counts and evidence dirs.

## WS8 — Housekeeping (document; user deletes)

### Status
Mostly done.

### Verified
Reports extracted to `../tmpdir-cleanup-keeps-20261210/`; the
superseded `wholegame_full1` (9.3 G) staged into
`~/tmp/opencode/cleanup-20261207.deleteme`; `docs/tmpdir-policy.md`
gained a "Review (2026-12-10)" section; no minidumps found under
`$HOME/tmp/opencode` except the sandbox one.

### Next steps
1. Delete or stage the sandbox minidump (562 MB): the
   `UserData/Log/Minidump/GTR2_1.1000-20261210-143604-280-284.dmp`
   under the disposable sandbox.

### Done when
Staging dirs are documented, keep-folder holds the reports, and no
undocumented scratch exceeds the policy.

## Problems found (2026-12-10)

1. Budget claims stale: `run_tests.py` (`{"quick": 60, "normal": 300}`),
   `docs/testing-protocol.md` (~line 80 "quick tier (199)"),
   `docs/current-mission.md` ("Normal: 422 … (budget 300 s)"),
   `CAPABILITIES.md` (line 384 budget warnings; "Measured" line),
   `knowledge/topics/testing-tooling.md`, `knowledge/SUMMARY.md`.
2. `docs/status-handoff.md`: "6 commits ahead" (actual 8).
3. `docs/current-mission.md` baseline "Disk: 329 G free" (actual ~285 G).
4. `diK` typo in `gtr2_drive_linux.py` (lines 283–290).
5. No tests/docs for `gtr2_drive_linux.py --plr`/`--check-bindings`.
6. No negative sky-skip regression test.
7. Structural sky verification not recorded in docs.

## Operating notes

- Brno entry is a coin-flip with a closed window: do not burn blocks
  of retries outside WS2/WS3 experiments that change the variable.
- PLR track switch must include `Track File`, `AI Database File`
  and the driver `--aiw` together; restore Anderstorp/BMW afterwards.
- Sandbox installs: back up the touched MAS/`.trk`; never hand-edit
  `../` corpora.
- Evidence: screenshots + logs per experiment under
  `~/tmp/opencode/gtr2_<track>_evidence/`; numbers into this doc.
- Commit one coherent change at a time; do not commit per-retry
  tallies. Pushes only on an explicit prompt.
