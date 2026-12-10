# Current mission — converted-track acceptance: whiteout, wedge, race window

Status: ACTIVE (created 2026-12-10; supersedes the previous
track-side mission, whose blockers are carried forward as concrete
tasks below). `AGENTS.md` points here. Pushes require an explicit
prompt; commits may be automatic.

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
  SEAT Leon 2008 / BMW_2002: entry + pit-lane drive. Curitiba:
  converted track loads and drives.
- Full batch (pre-resolver-fix): 33/33 cars, 67/67 tracks converted
  and validated; track unresolved = 126 distinct names (66 absent,
  60 present elsewhere).
- Brno entry tally: 3 successes / ~186 attempts (0 since the early
  cluster), all later DRIVE presses crash at `0x432070`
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
- Quick tier: 199 tests / 0 failures / ~165 s (measured; the 60 s budget guideline is stale).
  Normal: 422 / 0 / ~900 s (budget 300 s).
- Disk: 329 G free. Scratch: 79 G (`cleanup-20261207.deleteme`
  56 G, `wholegame_full1` 9.3 G, sandbox 3.0 G, one 539 MB dump).

## WS1 — Sky whiteout (root-caused; fix + verify)

Hypothesis (high confidence, not yet visually confirmed): the
converted MAS's 8×8 placeholder `skyboxi.dds` shadows the detailed
stock sky from the declared LowTex MAS. Sandbox A/B attempted
2026-12-10: rebuilt Brno MAS without `skyboxi.dds`, installed
with full stock MASFile set (Brno + LowTex + Brnomap + Skies +
teammaps + Misc); GRID screenshot `p623_grid.png` (mean 88.1)
shows the same sky region as the baseline (no visible change in
the headless capture), and session still crashed at DRIVE
(FootController), so no cockpit confirmation. The 8×8→1024×128
shadowing remains the most plausible cause; verification requires
a successful session entry (blocked by the FootController race)
or a direct shader/material comparison.

1. Sandbox A/B: rebuild converted Brno MAS **without** `skyboxi.dds`
   (and without other sub-1 KiB "sky/cloud/star" members), keep the
   `.trk` MASFile list as-is; capture a sky screenshot at GRID/cockpit
   and compare against the stock-sky look.
2. If confirmed: implement in `race07_to_gtr2.py` — skip packing
   placeholder sky-class textures whose same-name stock counterpart
   exists in a declared target archive; record skips in the report
   (`placeholder_skipped`). Regression test with a synthetic tree
   (small placeholder + large stock member).
3. Reconvert Brno, confirm clean output and unchanged unresolved
   counts, and commit with the screenshot as evidence.

Done when: converted Brno's sky matches stock visually (screenshot
pair) and the converter behaviour is covered by a test.

## WS2 — Pit-box wedge (strong lead; isolate and fix)

Hypothesis: Race07 collision geometry (`BRNO_COLLISION`) and/or extra
`twall*`/`wallback` instances overlap the GTR2 pit box.

1. Sandbox isolation, one variable at a time, each with an entry+
   drive attempt:
   a. comment out `Instance=BRNO_COLLISION` in the `.trk`;
   b. additionally disable `twall_update_01..04`, `twall127`,
      `wallback`;
   c. additionally drop the 20 `2007_3DPEOPLE_*` crowd meshes.
   Record position/velocity deltas for each variant.
2. If a variant frees the car: encode the exclusion in the track
   converter as an evidence-backed rule (e.g. skip `*_COLLISION`
   monolithic meshes whose instance sets `Render=False`, keeping
   per-object collision instances), with a regression test and a
   `docs/format-findings.md` addendum naming the client evidence.
3. If none frees the car: instrument the physics — breakpoint the
   wheel-ground accumulation and log contact normals at the spawn
   point (use the gdb technique proven for the Bonet registry), then
   decide between converter fix and documented limitation.

Done when: the car moves ≥5 m from the Brno spawn under script or
manual throttle with logged position deltas, or the obstruction is
identified precisely enough to document a limitation.

## WS3 — Session-start race (reduce window, or bound the claim)

1. Measure the window: with each WS2 variant (fewer instances, fewer
   meshes), run the standard 6-attempt entry block and record the
   success rate. Hypothesis: fewer instanced objects shorten the
   FootController creation race.
2. Test universality: run the same 6-attempt block on one C8-heavy
   converted track (Hill, 1081 C8 records) and one C8-free track. If
   the race only affects heavy tracks, record the correlation.
3. Bound the claim either way: mission text must state the observed
   rate with attempt counts, never "converted tracks load" unqualified.

Done when: success rate is measured for at least two converted tracks
and at least one reduced-instance Brno variant, with numbers recorded.

## WS4 — Corpus quantification of resolver fixes

1. Run `race07_whole_game.py --kind track --no-resume` to a fresh
   target (`wholegame_tracks2/`). Record duration, unresolved counts,
   and per-track diff against the 126-name baseline.
2. Triage remaining names into (a) missing source, (b) resolver gap
   worth fixing (e.g. `def_iga_brandsign_8x1.dds` on Brno_2010),
   (c) fragment artifact. Fix (b) items only where evidence exists.
3. Update `CAPABILITIES.md` with the post-fix numbers and keep the
   `conversion-report.json` as the citable artifact.

Done when: a post-fix unresolved count exists in docs and every
remaining name is classified.

Measured (2026-12-10, `wholegame_tracks2`, 2 jobs, 5400.5 s):
67/67 tracks converted, 0 invalid/errors; 107 distinct
unresolved texture names = 44 missing source, 61 ambiguous
cross-track contents (left reported by design), 2 fragment
artifacts (`1.dds`, `2.dds`). Classification recorded in
`knowledge/topics/race07-track-acceptance.md` and `CAPABILITIES.md`.

## WS5 — Correct the user-facing docs and tools

1. `conversion_status.py`: replace the stale "no converted car has
   yet reached client acceptance" block and the "13 cars" coverage
   line with the verified state (BMW laps + pit-in; four cars entry;
   Curitiba drives; Brno partial, itemised blockers). Add a test that
   asserts the banner text is derived from a single constants block so
   it cannot drift again.
2. `docs/runtime-acceptance-plan.md`: append a closing section with
   the current accepted state and point to
   `docs/status-handoff.md`; mark Phase 2 superseded rather than
   leaving "PAUSED … still no cockpit".
3. `docs/status-handoff.md`: refresh the repository-state line (now
   in sync with origin), the sandbox recipe (current PLR/MAS), and
   the "what to do next" list mirroring this mission.
4. `knowledge/`: add `topics/race07-track-acceptance.md` covering
   FLAG_TOT family, multi-MAS registration requirement, counter-name
   case behaviour, FootController/Bip01 dependency, sky shadowing,
   and Brno collision overlay; add an `INDEX.md` row.
5. Consolidate `docs/current-mission.md` history when this mission
   closes (single summary, no per-retry tally lines).

Done when: no document or tool output contradicts verified reality,
`knowledge/` contains the new findings, and pre-push check passes.

## WS6 — Harness correctness and quality

1. Fix `/tmp/brnodrive.py` (promote to repo only if it earns its
   place): replace `XFlush` with `XSync`, add gear retry with
   verification and a fallback to the proven
   `gtr2_drive_linux.py` engagement sequence; retest on Anderstorp
   (must reproduce a gear-1 engagement and movement) before using it
   as Brno evidence.
2. `gtr2_drive_linux.py`: accept `--plr`/bindings introspection so
   key names are not hard-coded; fail loudly if the PLR's Shift Up/
   Down keys differ.
3. Test budgets: either re-baseline quick/normal budgets in
   `docs/testing-protocol.md` to measured reality, or split
   `test_simbin_text_tool` (165 s) into sampled sub-modules. Prefer
   splitting; keep full tier untouched.
4. Address the open nice-level TODO (`docs/open-issues-research.md`,
   2026-12-03): find what sets nice 19 and make tooling self-set 10.

Done when: harness reproduces engagement on a known-good track,
bindings are validated, and the protocol budgets match either the
code or a documented split.

## WS7 — Breadth spot-checks

Two converted tracks beyond Brno/Curitiba: one C8-free with no
unresolved refs (expect clean), one with present-in-corpus unresolved
names (expect cosmetic or a documented defect). Each: entry attempt
block (6), cockpit screenshot, 60 s drive if entry binds, trace check
for material errors, minidump check.

Done when: both outcomes are recorded with attempt counts and
evidence dirs under `~/tmp/opencode/gtr2_<track>_evidence/`.

## WS8 — Housekeeping (document; user deletes)

1. Extract the small JSON reports from `wholegame_full1/` to a named
   `../` keep folder, then stage the 9.3 G tree for deletion.
2. Delete the sandbox minidump (539 MB) and any per-run dumps older
   than a day.
3. Update `docs/tmpdir-policy.md` with today's inventory and the new
   staging dir; instruct the user to review
   `cleanup-20261207.deleteme` (56 G) and the new
   `cleanup-20261209-fNgA.deleteme`.
4. Keep `AGENTS.md` ≤8 KiB: current 7,919 B; any addition must
   replace text, not append.

Done when: staging dirs are documented, keep-folder holds the
reports, and no undocumented scratch exceeds the policy.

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
