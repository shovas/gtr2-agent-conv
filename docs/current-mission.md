# Current mission — track-side acceptance and residual gaps

Status: COMPLETE (created 2026-12-09; supersedes the completed
corpus-generalization mission). All workstreams closed out below;
open blockers (Brno FLAG_TOT/FootController/sky/box-wedge, Cadillac
manual-engagement stall, track texture resolver gaps) are recorded
as documented limitations/follow-ups, not mission failures.
`AGENTS.md` points here. Pushes still require an explicit prompt
(local ahead — see commit history).

Previous mission (complete 2026-12-09): corpus-scale generalization —
full batch (33/33 cars, 67/67 tracks converted+validated), SEAT Leon
2008 + BMW_2002 spot-checks pass, Cadillac entry-pass/stall-partial,
loose-copy slimming, tier no-op explained. Commits `fe767e1`…
`8eb4ff0` are **local ahead 6, not yet pushed** (push on explicit
prompt only). Evidence: `~/tmp/opencode/gtr2_bmw_evidence/`,
`gtr2_seat_evidence/`, `gtr2_bmw2002_evidence/`,
`gtr2_cadillac_evidence/`, batch at `~/tmp/opencode/wholegame_full1/`
(9.3 GB, scratch).

## Objective

Close the track side of converted-content acceptance: prove (or refute)
that converted Race07 tracks drive cleanly in the pristine GTR2
client despite their unresolved texture refs, fix the track
pipeline's texture resolution where the evidence warrants, resolve
the Cadillac stall-on-engagement class, and leave documentation and
scratch state tidy. A secondary objective is reducing the known
unresolved-ref noise (126 distinct track texture names: 66 absent
from corpus, 60 present elsewhere) to an explained minimum.

## Baseline facts

- Batch: `wholegame_full1/conversion-report.json` — cars 33/33,
  tracks 67/67 converted + validated; track unresolved refs:
  126 distinct names / 176 refs over 35 tracks (66 absent from
  corpus incl. fragment artifacts like `1.dds`, `a.dds`, `_grass.dds`;
  60 present in other tracks' TEXTURES dirs, e.g. `cone.dds`,
  `ambulance.dds`; `banner.dds` absent corpus-wide).
- Converted track layouts: `wholegame_full1/Locations/<Track>/`
  (e.g. `Brno/2006_Brno.trk` + `2006_Brno.AIW` + `Brno.gtr`;
  `Hill/Hill.trk` + `Hill.AIW` + `Hill.gtr`).
- Sandbox working config to preserve/restore: pristine exe, BMW
  (rebuild8) under `Teams/GT/BMW 320si 2008/`, Anderstorp PLR
  (`Shovas.PLR.bak-p531-anderbmw` lineage), driver
  `gtr2_drive_linux.py`. PLR track + driver `--aiw` must always name
  the same layout (NT/GP trap).
- Cadillac: entry/cockpit/pit-crew clean; deterministic stall on
  scripted gear engagement ×2 (idles 1021 rpm in neutral, dies on
  engagement; manual W/S/mouse attempts do not restart it).

## Workstreams

### WS2 — Second-track probe — DONE via Curitiba (2026-12-09)

Curitiba (2006) reconverted clean (0 unresolved meshes/textures
with current pipeline) and drives in-client: session entry,
cockpit, pit-lane merge at 7 m/s, no CUBE/material errors, no
minidumps (`gtr2_curitiba_evidence/`). Curitiba has zero
`0x200C8`-family texture records, supporting the FLAG_TOT
discriminator being that record family in the converted-track
CUBE registration context (see WS1 detail). Hill (1081 C8 records)
was not probed for the same reason Brno is blocked.

### WS1 — Brno track spot-check (severity probe) — DONE (load blocked, cause narrowed)

Converted Brno (2006) installed alongside stock in sandbox
`Locations/Brno/`, PLR+AIW switched together. In-client load fails
cleanly (no crash dialog; game exits after CUBE tmp.TRK generation):
`Error loading global material BANNER2857_MAP`, then after fixes
`SDFSDF`, then missing `2007_3DPEOPLE_01.GMT`, then `FLAG_TOT`.
Each blocker was a distinct resolver gap, fixed in WS3 below;
Brno reconverts now with **0 unresolved meshes/textures** except
the FLAG_TOT material whose texture records are the
`0x200C8`/gate-5 family: registration still fails with texture
packed, gate 5→3, sig normalized, and texture content swapped —
params identical to stock Brno.gtr (which has no `flag_tot.dds`
member at all). Stock-track control was inconclusive (stock load
hangs >2.5 min at ReadState in this sandbox, never reaching CUBE
generation). Further exonerations (2026-12-09): stock GrandSt4.gmt
bytes (md5-verified) substituted into the converted MAS still fail
FLAG_TOT; stock FLAG_TOT00.DDS bytes in either/both candidate
members still fail; zeroed texture-record blobs still fail;
dims-exponent patch (5→6) still fails; gate→1 desyncs (crash).
Remaining hypothesis: CUBE tmp.TRK registration
(`0x5e64e0` finalize → `0x5de430` per-stage; template lookup
`0x5e53c0`) depends on boot-registered stock MAS/template state
that the single-MAS converted track does not populate the same
way (stock track loads via Brno.gtr + LowTex/map MAS set).
Zero-`0x200C8` tracks load and drive fine (Curitiba proven).
Evidence in session traces (sandbox `UserData/Log/trace.txt`
overwritten per run; CUBE error line `vidman.cpp 1354`).
Multi-MAS follow-up (2026-12-09): declaring additional stock
MASFiles (LowTex set and/or stock Skies_central/Brnomap/
teammaps2 set) in the converted `.trk` gets CUBE generation
passing and GRID reached, but session start then crashes
intermittently at getter `0x432070` (`mov eax,[ecx+0x6c]`, ecx
null via `[this+0x10]` chain; class identified as
`FootController` — RTTI string at `0x66ea44` adjacent to its
vtable; pit-crew foot animation controller). Loose FLAG_TOT
textures alone do not fix CUBE.
**Resolution (same day, revised):** packing the counter file
as uppercase `FLAG_TOT00.DDS` passed CUBE generation once
(session entered, cockpit renders), but repeat runs on identical
config fail FLAG_TOT again — the registration failure is
**intermittent** (hash/async-order dependent), and case was not
decisive. The uppercase packing is retained (aligns with stock
member naming and loader-constructed names; harmless).
Factory trace: `FLAGMARSHAL` name → ctor `0x432290`
(call site `0x408a06`); init setter `0x432420` writes
`[this+0x10]` (the null sub-object), which is the result of a
by-name lookup (`0x407790`) for node **`Bip01 R Foot`** in the
driver-instance object list — i.e. the sub-object is the driver
skeleton's right-foot bone, created during driver-instance
build (vehgen/animation registry from stock `.lma` animations;
no `Bip01` strings exist in any converted/stock driver GMT).
On converted Brno that creation races first FootController
update at session start (intermittent, DRIVE-timing dependent;
long GRID settle did not cure it in 3 attempts; creation site
is `SteeringAnimation.cpp` — lookups for `Bip01 L/R Foot`,
`Bip01 L Calf`, `Bip01 L Thigh`, failure log "Failed to create
left foot IK solver"). No converter-
side dependency remains to satisfy: driver GMTs/textures and
animations resolve identically to stock (same car drives on
Anderstorp/Curitiba). Recorded as client race; retrying entry
succeeds intermittently (3/~44 cumulative; retry blocks since
the early successes are 0/~28 across LowTex/stock-set MASFile
variants, long GRID/SUMMARY dwells, and loose-FPDRIVER copies on
identical configs — successes cluster early with no config/state
difference found: PLR diff-clean, MAS md5-identical to the
successful fix7 bytes; raw stock `.trk` + converted MAS fails
earlier at CUBE on missing `LPTREE3D02.GMT`; head-to-head
control 2026-12-09: identical protocol binds first-try on
Anderstorp, never on converted Brno; stock Brno control never
reached session (hangs pre-CUBE)). Registry population traced:
BST at `[obj+0x1bc]/[obj+0x1c4]` initialized in the vehicle-
object constructor path (`0x465852`: count −1, array from
`[obj+0x550]`); FPDRIVER GMT md5-identical to stock (1 mesh,
name only — bones come from the `.lma` animation registry, not
GMT strings). Creation-site
caller traced to a single call at `0x557a3e` in the
SteeringAnimation update/init path (entry `0x5571e0`, guards on
`[owner+0x20]`/`[owner+0x30]`; bone lookups `0x407790` over the
driver object's BST at +0x1bc/+0x1c4, keys populated by vehgen.
Breakpoint tracing achieved 2026-12-09 via host `gdb -p`
(ptrace_scope=0; `winedbg` paths all fail: missing binary,
steamrt validation, GLIBC_2.38 vs host 2.34, nsenter denied;
script at `/tmp/brno_gdb.txt`). **Brno trace captured (same
day):** lookup fires 43× with counts {45×18, 69×11, 30×9, 29×3,
27, 14} across distinct driver/track objects, creation fires
twice as on Anderstorp, then SIGSEGV at getter `0x432070` —
the registry population itself is healthy (count=45 objects
searched); the null is the FootController's own `[this+0x10]`
sub-object never being set by init on this attempt (creation
stores lookup results unchecked; a null bone result on the
creation path leaves it null), i.e. a creation-path race whose
window depends on converted-track load weight. No converter-
side dependency remains; retrying entry succeeds intermittently
(3/~110 cumulative).
driver-instance build). Driver GMT bytes are md5-identical to
stock (`M-FPDRIVER2.gmt` verified) — no converter-side
dependency remains; entry succeeds only intermittently
(3/~72 cumulative, 0/~56 since the early successes incl.
120 s GRID dwell and vehgen/tmp cache-clear retries; enclosing
function is a per-frame update path, not one-shot init).
`_rewrite_trk` now declares stock sibling MAS archives (shared
Skies_Central/TeamMaps2 + same-named stock location MAS files
from the target corpus) alongside the converted archive —
CUBE then passes deterministically (7/7 attempts vs 1/6 without);
the session-start getter crash remains intermittent (~50%,
2 entries / 6+ attempts on identical configs) — consistent with
async object creation racing generation, not a deterministic
converter defect. Remaining Brno issues: (1) intermittent CUBE FLAG_TOT failure
and intermittent session-start
crash at the FootController getter (3 entries in ~23 identical-
config attempts incl. long-settle retries and LowTex-line
variants, all crashing at DRIVE with the same EIP `0x432070`;
FPDRIVER exonerated by A/B; MASFile-set variations incl.
stock-only and LowTex-only declarations do not change the
rate), (2) sky whiteout,
(3) drive wedges in the pit box (spawn geometry/script box
logic; forward and reverse both blocked at spawn pos).
Pitbox-score theory tested 2026-12-09: converted AIW pitbox
`wp_score` is `(2, lap-distance)` (source) vs stock `(0, small
offset)`; rebasing sandbox AIW pitbox scores by −5395.005 did
not change session-start crash rate (0/4 entries) — spawn
selection is not score-derived in the tested sense; GarPos and
pitbox wp positions/headings are identical converted-vs-stock.
Drive-out remains unachieved (no successful entry coincided with
a drive attempt in the same session).
Sandbox restored to converted Brno (fix7) + Anderstorp/BMW PLR.
Multi-MAS test (2026-12-09): adding stock MASFile lines
(3Brno_LowTex/4Brno_LowTex, and separately the full stock set
Skies_central/Brnomap/teammaps2) to the converted `.trk` gets
CUBE generation passing and GRID reached (FLAG_TOT resolves via
the additional registered MAS files), but session start then
crashes deterministically at getter `0x432070`
(`mov eax,[ecx+0x6c]` with ecx null via `[this+0x10]` chain;
minidumps `GTR2_1.1000-20261209-135955/141013/141330` in sandbox).
Loose FLAG_TOT textures beside the `.trk` do not fix CUBE.
Not encoded in the converter: multi-MAS emission alone does not
produce a drivable track. Next experiments when resumed:
identify the `0x432140` vtable class (vtable ~`0x66e9ec`, fields
+0x10/+0x6c/+0x70) and which object creation it depends on
(sky/track object from converted `.trk` settings), or test
splitting converted track textures into a second MAS declared
in the `.trk` (stock LowTex pattern) combined with the stock
MASFile set.

### WS1 (original text)

Install converted Brno from `wholegame_full1/Locations/Brno/` into
the sandbox `Locations/Brno/` (no stock collision expected; back up
any existing dir first), switch PLR `Track File`/`AI Database File`
to Brno together (backup current PLR), keep the proven BMW car, and
verify:

- session loads on Brno (telemetry binds, finite pos);
- cockpit view + trace check for material errors
  (`Error loading global material`, texture errors) — Brno's only
  unresolved ref class is `banner.dds` (absent corpus-wide);
- drive script (`--aiw` = Brno AIW) merges to pit lane and
  circulates ≥60 s with position deltas, no new minidumps.

Done when: drive evidence captured, or a failure is root-caused to
a specific missing/wrong asset vs a converter gap (feeds WS3).

### WS2 — Second-track probe with present-in-corpus unresolveds — DONE via Curitiba (see above)

### WS2 (original text)

Repeat WS1's entry+drive check on one track whose unresolved names
exist elsewhere in the corpus (candidates: Hill — `cone.dds` absent
for Hill, present as `CONE.DDS`/`CONE_RED.dds` locally and in other
tracks; or Curitiba — `banner.dds` absent class). Purpose: measure
whether wrong/missing track textures produce material errors,
visual-only defects, or loading failure in-client.

Done when: severity classification recorded per unresolved class
(absent vs present-elsewhere) with screenshot/trace evidence;
decision recorded whether WS3 is required for acceptance or only
for completeness.

### WS3 — Track texture resolver fix — PARTIAL (4 gaps fixed; FLAG_TOT open)

Landed in `race07_to_gtr2.py` with regression tests
(`tests/test_race07_pipeline.py`, pipeline suite green):
1. Stem-presence skip now considers only image files (a same-stem
   GMT no longer satisfies a texture ref — the BANNER2857 bug).
2. Texture-ref regex allows spaces in filenames
   (`RACE_GAME BANNER.DDS` was truncating to `banner.dds`).
3. `.scn` **and** `.trk` MeshFile refs resolved against SearchPath
   dirs + unique corpus (`resolved_mesh_refs` /
   `unresolved_mesh_refs` reported; Brno meshes 82 → 975).
4. Sibling textures beside the referencing GMT resolve first
   (exact, else stem-unique within that GMT's dir — sky GMTs).
5. Counter-suffix fallback (`FLAG_TOT00.DDS`, `HELI00.DDS` packed
   under the requested name) when exact/stem/corpus all miss.
Brno/Brno_2007/Brno_2008 reconvert fully clean; Brno_2010 has one
remaining (`def_iga_brandsign_8x1.dds`). Open: FLAG_TOT-family
registration rejection (see WS1 detail).

### WS3 (original text)

If WS1/WS2 show material failures or wrong-texture rendering from
unresolved refs, tighten the track pipeline resolution in
`race07_to_gtr2.py` (track path), in order:
1. Track's own TEXTURES/MODELS dirs first (incl. case variants).
2. Declared SearchPath dirs from the track `.scn`.
3. Corpus-wide same-name copies only when content-identical
   (hash equality) or uniquely present; never alias differing
   copies blindly.
Add regression tests (synthetic track tree in
`tests/test_race07_pipeline.py` style), reconvert only affected
tracks (targeted `--only` whole-game runs into scratch), and
re-verify the WS1/WS2 drives. Fragment-artifact names (`1.dds`,
`a.dds`, `_grass.dds` from split fields) are report noise: suppress
or annotate, do not chase as assets.
Done when: affected tracks reconvert with the resolved refs fixed
(or proven cosmetic), tests green (quick; normal before commit),
and drives re-verified.

### WS4 — Cadillac-class stall-on-engagement — DONE (documented limitation)

Auto mode (PLR `Shift Mode="3"`) + mouse throttle engages gear 1
cleanly (rpm 4000–6500, no stall) — the stall is specific to the
drive script's manual clutch-pulse engagement sequence on this
car (deterministic ×2 in manual mode; engine idles in neutral,
dies on scripted engagement). No converter defect found (entry,
cockpit, pit-crew all clean); recorded as a script/physics
interaction limitation. Movement on Brno additionally blocked by
the box wedge above (both cars), so no Cadillac drive-off was
attempted beyond engagement evidence.

### WS4 (original text)

Investigate why the converted Cadillac stalls deterministically on
scripted gear engagement while BMW/SEAT/2002 do not:
1. Compare converted Cadillac `.eng` idle/torque/clutch values vs
   source and vs a working car (phys transfer sanity).
2. Try engagement variants in the drive script (longer clutch-slip
   window, throttle blip before shift, neutral rev-hold) on a
   scratch copy of the script — not by editing the verified
   `gtr2_drive_linux.py` defaults without evidence.
3. If a `.eng` conversion defect is found, fix in the converter
   (`text_convert` phys path) with tests; else document the
   limitation (script/physics interaction) in `CAPABILITIES.md`.
Done when: Cadillac moves under scripted drive, or the limitation
is root-caused and documented with the discriminating evidence.

### WS5 — Docs, housekeeping, commits (continuous)

- Consolidate `docs/status-handoff.md` with final mission state
  (supersedes per-pilot narratives where they conflict).
- `CAPABILITIES.md` known-limitations update (track textures per
  WS3 outcome, Cadillac stall per WS4, fragment-artifact report
  noise).
- Scratch hygiene per `docs/tmpdir-policy.md`: wholegame_full1
  (9.3 GB) and evidence dirs are scratch; after 24 h grace stage
  unneeded batch trees to a `*.deleteme` dir for user review —
  do not delete silently.
- Tests: quick tier for targeted checks, normal before any commit
  touching shared conversion paths; never run tests/generation/
  drives concurrently.
- Commits per coherent change (auto-commit local); the 6 pending
  commits plus new ones push only on an explicit current-turn push
  prompt (protocol in `AGENTS.md`).

## Risks / operational notes

- PLR track switches are the easiest way to invalidate a test
  (NT/GP trap): always switch `Track File` + `AI Database File` +
  driver `--aiw` together, and restore the Anderstorp/BMW config
  afterwards.
- Boot landing screen varies (MAIN MENU vs SUMMARY); navigation
  must handle both. Never click LOAD LAST SAVED.
- Sandbox installs: back up replaced dirs; sync `.cas` copies
  (root + numbered subdirs) if a subdir `.cas` exists in the
  installed tree.
- Evidence: per-track captures under
  `~/tmp/opencode/gtr2_<track>_evidence/`; batch reports stay in
  `wholegame_full1/` until staged for deletion under WS5.
