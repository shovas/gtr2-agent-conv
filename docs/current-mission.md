# Current mission — track-side acceptance and residual gaps

Status: ACTIVE (created 2026-12-09; supersedes the completed
corpus-generalization mission). `AGENTS.md` points here; update this
file as workstreams complete. Pushes still require an explicit prompt.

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

### WS1 — Brno track spot-check (severity probe)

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

### WS2 — Second-track probe with present-in-corpus unresolveds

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

### WS3 — Track texture resolver fix (conditional on WS1/WS2)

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

### WS4 — Cadillac-class stall-on-engagement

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
