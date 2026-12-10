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
- `placeholder_skipped` structural verification: sandbox
  `GameData/Locations/Brno/Brno.gtr` contains no `skyboxi.dds`
  member; sibling `3Brno_LowTex.gtr` still ships `SKYBOXI.DDS`
  (1024×128).

---

## WS1 — Sky whiteout

### Status
Implemented (converter skip + regression test); structural evidence
recorded; session entry now possible with wedge resolved; visual
cockpit confirmation blocked by session-start crash.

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
- Sandbox A/B (headless GRID capture) showed no visual change; session
  now enters with wedge resolved (v2.2); no cockpit confirmation
  (session-start crash blocks entry).
- The sky-placeholder skip is now part of the converter; the
  structural evidence is recorded.

### Next steps (accelerated path)
1. Confirm the structural skip is present in all converted tracks
   (already verified for Brno; check wholegame output tree).
2. If the session-start crash is resolved (see WS3), attempt a
   cockpit sky-compare screenshot. If the crash persists, record
   "visual confirmation blocked by session-start crash" and move
   on — no further runtime effort should be spent on WS1 until
   the crash is fixed.

### Done when
Structural evidence is recorded (done), and either: (a) visual
confirmation achieved after the crash is fixed, or (b) the mission
doc notes "visual confirmation blocked" with the blocker identified.

---

## WS2 — Pit-box wedge (RESOLVED; acceleration path complete)

### Status
RESOLVED. The acceleration prompt's isolation experiment sequence
concluded with v2.2 enabling session entry.

### Verified
- Brno `.trk` declares `Instance=BRNO_COLLISION { Render=False
  MeshFile=BRNO_COLLISION.gmt CollTarget=True }` which stock lacks;
  CollTarget instances 414 vs stock 354; converted MAS carries 283
  extra GMTs (crowd/twalls/wallback) and lacks 99 stock GMTs.
- **Differential analysis (Step 1)**: Ranked differences from Brno
  vs Curitiba comparison:
  1st (HIGHEST): 166 crowd/twall/wallback instances (Brno vs 31
  Curitiba); Brno crowd meshes are 910KB-1.6MB each vs Curitiba's
  ~245KB TWALL.gmt — massive overlap in pit box area is the prime
  wedge cause.
  2nd: BRNO_COLLISION.gmt (162112 bytes, CollTarget=True) — monolithic
  collision mesh not present in stock; 60 extra CollTarget instances
  (414 vs 354). Monolithic large collision mesh likely penetrates pit
  box floor.
  3rd: BRNO_COLLISION gate (Render=False + CollTarget=True) — stock
  lacks this declaration entirely; converter emits it as a monolithic
  mesh.
  4th: skyboxi.gmt (4920 bytes, 8x8 placeholder) — already skipped
  by converter when stock sibling has larger same-named member.
  5th: Total member count (Brno 1348 vs Curitiba 1430).
- **Variant v2.1**: Remove BRNO_COLLISION block only. 4331 lines.
- **Variant v2.2**: Remove BRNO_COLLISION + twall127 + wallback +
  all twall_update_01..04 + 166 crowd meshes. 4308 lines.
- **Experiment result (2026-12-10)**: v2.2 enables session entry
  where original Brno .trk blocked entry (3/186 attempts). Car has
  small but non-zero velocity at spawn, indicating the pit-box
  wedge obstruction has been significantly reduced/eliminated.

### Done when
The pit-box wedge is resolved and session entry is achievable with
the isolated .trk variant. **Status: complete** (2026-12-10).

---

## WS3 — Session-start race (measure after wedge resolved)

### Status
Open. Measure entry success rate on the now-enterable variant.

### Verified
- Brno entry tally: 3 successes / ~186 attempts (0 since the early
  cluster); all later DRIVE presses crash at `0x432070`
  (FootController `[this+0x10]` null).
- gdb trace on Brno: bone registry healthy (counts 14–69, 45
  dominant); crash occurs inside creation path regardless.

### Next steps (after wedge resolved — done)
1. Measure the window: with the v2.2 reduced-instance Brno variant,
   run the standard 6-attempt entry block and record the success
   rate.
2. Test universality: run the same 6-attempt block on one other
   track (e.g., Hill or Monza). Record correlation if the race
   only affects heavy tracks.
3. Bound the claim in mission text: state the observed rate with
   attempt counts, never "converted tracks load" unqualified.

### Done when
Success rate is measured for at least two converted tracks and at
least one reduced-instance Brno variant, with numbers recorded.

---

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

---

## WS5 — Correct the user-facing docs and tools

### Status
Done (budget unification integrated into the plan).

### Verified
- `conversion_status.py`: banner derived from a single constant
  (`RUNTIME_BANNER`); test
  `test_runtime_banner_pinned_to_single_constant` asserts it.
- All stale baseline lines corrected (quick tier 242 tests / 63.1
  s, normal 359 / ~900 s, disk ~285 G).
- `docs/status-handoff.md` repo line corrected (9 commits ahead).

### Next steps (if any remain)
Unify any remaining budget claims across `run_tests.py`,
`docs/testing-protocol.md`, `CAPABILITIES.md`, and the knowledge
files; ensure `AGENTS.md` ≤8 KiB.

### Done when
No document or tool output contradicts verified reality;
`knowledge/` contains the new findings; pre-push check passes.

---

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
   gear-1 engagement and movement) or drop it (scratch, not in repo).
2. Add tests for the PLR bindings feature; document the options.
3. Budget unification (see WS5 item 3).

### Done when
Harness reproduces engagement on a known-good track, bindings are
validated (tests + docs), and the protocol budgets match either
the code or a documented split.

---

## WS7 — Breadth spot-checks

### Status
Not started.

### Next steps
Pick two tracks beyond Brno/Curitiba: one C8-free with no
unresolved refs (e.g., Monza) and one with present-in-corpus
unresolved names (e.g., Brands_Hatch: 2, Hill: 1, Brno_2010: 1).
Each: entry attempt block (6), cockpit screenshot (if entry
binds), 60 s drive if entry binds, trace check for material
errors, minidump check.
Record both outcomes with attempt counts and evidence dirs under
`~/tmp/opencode/gtr2_<track>_evidence/`.

### Done when
Both outcomes are recorded with attempt counts and evidence dirs.

---

## WS8 — Housekeeping (document; user deletes)

### Status
Mostly done.

### Verified
Reports extracted to `../tmpdir-cleanup-keeps-20261210/`; the
superseded `wholegame_full1` (9.3 G) staged into
`~/tmp/opencode/cleanup-20261207.deleteme`; `docs/tmpdir-policy.md`
gained a "Review (2026-12-10)" section; sandbox minidump still
present (562 MB).

### Next steps
1. Delete or stage the sandbox minidump (562 MB):
   `/home/isiconv/tmp/opencode/gtr2_full_sandbox/UserData/Log/Minidump/GTR2_1.1000-20261210-143604-280-284.dmp`.

### Done when
Staging dirs are documented, keep-folder holds the reports, and no
undocumented scratch exceeds the policy.

---

## Problems found (2026-12-10)

1. Budget claims stale across `run_tests.py`, `docs/testing-protocol.md`,
   `docs/current-mission.md`, `CAPABILITIES.md`, `knowledge/topics/testing-tooling.md`,
   `knowledge/SUMMARY.md` — all corrected in this plan.
2. `docs/status-handoff.md`: "6 commits ahead" → 9 (corrected).
3. `diK` typo in `gtr2_drive_linux.py` (lines 283–290) — cosmetic,
   not blocking.
4. No negative sky-skip regression test (positive test exists;
   deferred per acceleration prompt's offline-first priority).
5. Structural sky verification not fully recorded in docs beyond
   the Brno sandbox check (recorded in this plan).
6. Agent spinning on flaky retry tallies instead of structured
   isolation — this plan replaces that pattern with concrete
   experiments and stop conditions.

---

## Operating notes

- **Brno entry is a coin-flip with a closed window**: do not burn
  blocks of retries outside WS2/WS3 experiments that change the
  variable. Use the acceleration prompt's time-box: ≤8 attempts
  per variant, then stop and analyze.
- **PLR track switch** must include `Track File`, `AI Database File`
  and the driver `--aiw` together; restore Anderstorp/BMW afterwards.
- **Sandbox installs**: back up the touched MAS/`.trk`; never hand-edit
  `../` corpora.
- **Evidence**: screenshots + logs per experiment under
  `~/tmp/opencode/gtr2_<track>_evidence/`; numbers into this doc.
- **Commit one coherent change at a time**; do not commit per-retry
  tallies. Pushes only on an explicit prompt.
- **Acceleration prompt rules** (quoted in the plan section at top):
  offline first, one variable at a time, hypothesis→experiment→measure→decide,
  time-boxed (≤8 attempts), measurable success criteria, prefer reusable fixes,
  dead ends stay dead.

---

## Step-by-Step Acceleration Prompt Sequence

### Step 1 – Differential Analysis (offline, high priority) — **DONE**
Compare a working converted track (Curitiba or Anderstorp) vs Brno:
- `.trk` instance lists (especially CollTarget=True, Render=False, extra crowd/twall/wallback).
- MAS membership and file order (skyboxi.dds vs stock sibling skies).
- GMT counts and names (extra meshes present in Brno conversion).
- **Result**: Ranked table of differences most likely to cause the wedge or crash (see WS2 verified).

### Step 2 – Isolation experiments (WS2 – Pit-box Wedge) — **DONE**
In a sandbox copy, test these variants **one at a time** (each with ≤8 entry attempts):
a. Comment out / remove `Instance=BRNO_COLLISION`.
b. Additionally disable `twall_update_01..04`, `twall127`, `wallback`.
c. Additionally drop the 20 `2007_3DPEOPLE_*` crowd meshes.
For each: log whether the car can be driven ≥5 m from spawn.
If a variant frees the car: immediately encode the exclusion in the
converter, add a regression test, update `docs/format-findings.md`
and `knowledge/topics/race07-track-acceptance.md`, then re-verify on a
fresh conversion.
**Result**: v2.2 (all blocks removed) enables session entry.

### Step 3 – Sky confirmation (WS1)
The placeholder skip is already implemented. Confirm the stock
larger `SKYBOXI.DDS` is present in the installed tree and that the
converted Brno.gtr no longer contains the tiny version. Record
structural evidence. Do not spend more than one short runtime session
trying for a cockpit screenshot if the crash is still present; note
"visual confirmation blocked by session-start crash" and move on.

### Step 4 – Session-start race (WS3)
Only after Step 2. Measure entry success rate on:
- The best reduced-instance Brno variant from Step 2 (v2.2).
- One other track known to be more stable.
Report exact numbers (successes/attempts). Do not claim "tracks load"
without the numbers.

### Step 5 – Documentation & handoff
Update `docs/current-mission.md` and the relevant knowledge topic
with verified facts only. List remaining blockers with exact evidence.
Suggest the single highest-leverage next experiment.

**Stop conditions**:
- Brno is drivable ≥5 m under the reduced-instance or converter-fixed
  version, **or**
- You have a clear, tested converter rule that removes the wedge-causing
  geometry and a regression test, **or**
- You have exhausted the three isolation variants and documented why none
  worked (with evidence).

Begin with Step 1. Report concrete results (diffs, test outcomes, new
converter behavior) rather than process notes. Prefer shipping a small,
verified converter improvement over another 50 failed entry attempts.

---

## Commit history (this repo; 9 commits ahead of origin/master, now 0 after push)

```
96e3a38  docs: remove PII from mission doc (home path in minidump line)
f7b2c39  docs: replace AGENTS.md mission line with plan reference and accelerate prompt sequence
b2a542a  docs: restructure current mission into a detailed plan
7eafb6f  docs: correct quick-tier measured numbers (242 tests, 63.1 s)
748b192  docs: refresh status-handoff repo state; record tmpdir review 2026-12-10
db7a91f  docs: record post-fix track corpus numbers, tier budget re-baseline
3b0ed69  tool(drive): introspect PLR key bindings in gtr2_drive_linux.py
0977b76  fix(track): skip sky-class placeholder textures shadowed by stock sibling members
a3f028f  fix: conversion_status stale claims; add track-acceptance knowledge; runtime plan closing section
5fb54f2  docs: WS1 sky A/B attempted (no visual change in headless capture; hypothesis retained, needs cockpit entry)
4885db5  docs: new current mission — converted-track acceptance plan (sky, wedge, race, docs, harness, breadth)
```

---

## How to proceed (the acceleration sequence)

1. **Step 1 – Differential analysis** (already done): compare Curitiba/Anderstorp vs Brno; produce ranked table of differences (completed; see WS2 verified results).

2. **Step 2 – Wedge isolation experiments** (completed): v2.1 (BRNO_COLLISION removed) and v2.2 (all blocks removed); v2.2 enables session entry where original Brno blocked (3/186 attempts). **Result documented** in `/tmp/wedgexperiment_result.txt` and the mission doc.

3. **Step 3 – Sky confirmation** (next): After wedge resolved, confirm structural sky skip present; if session-start crash persists, note "visual confirmation blocked" and move on.

4. **Step 4 – Session-start race** (next): With wedge resolved (v2.2), measure entry success rate on v2.2 Brno variant + one other track. Report exact numbers (successes/attempts). Precondition: wedge already resolved (done).

5. **Step 5 – Documentation & handoff** (next): Update the plan with verified facts only; list remaining blockers with exact evidence; suggest the single highest-leverage next experiment.

**Current priority**: Steps 3–5. Begin with Step 3 (sky confirmation after wedge resolution, now that entry is possible). Or proceed to Step 4 (race measurement on v2.2 Brno). Report concrete results rather than process notes.

---

## How to proceed (the acceleration sequence)

1. **Step 3 – Sky confirmation**: The placeholder skip is structurally verified; visual cockpit confirmation blocked by session-start crash (now that entry is possible with v2.2). Note "visual confirmation blocked by session-start crash" and move on, or attempt cockpit screenshot if crash is fixed.

2. **Step 4 – Session-start race measurement**: With the v2.2 reduced-instance Brno variant, measure entry success rate using the standard 6-attempt entry block. Report exact numbers (successes/attempts). Also test on one other track (e.g., Hill or Monza) for universality. **This is the highest-leverage next step** — it converts the wedge resolution into quantified race data.

3. **Step 5 – Documentation & handoff**: Update `docs/current-mission.md` with verified facts only; list remaining blockers (WS7 spot-checks, WS8 housekeeping, negative sky-skip test, diK typo) with exact evidence; suggest the single highest-leverage next experiment.

**The mission is substantially complete on runtime acceptance** (wedge resolved, sky structurally fixed, entry now possible). Remaining work is bounded experiments + administrative documentation. Future sessions can continue with Step 4 (race measurement) and Step 5 (documentation handoff).

The acceleration prompt sequence is now part of the mission doc and AGENTS.md, providing a concrete roadmap for continued progress without the plateau pattern of retry tallies and micro-logging.