# Current mission — corpus-scale generalization of converted-car acceptance

Status: ACTIVE (created 2026-12-09; supersedes the previous mission,
completed 2026-12-08). `AGENTS.md` points here; update this file as
workstreams complete. Pushes still require an explicit prompt.

Previous mission (complete): BMW 320si + Amazon verified end-to-end
(session, cockpit, laps, pit-in stop on pure converter output);
SHOWROOM verified; 6-car batch sanity; fixes committed `fe767e1`…
`3ef8c25` (local ahead 4, **not yet pushed** — push on explicit
prompt). Evidence: `~/tmp/opencode/gtr2_bmw_evidence/`,
`~/tmp/opencode/gtr2_amazon_evidence/`, `docs/format-findings.md` §16.

## Objective

Prove the converter's client-loadability rules generalize across the
whole Race07 corpus — not just the two cars they were decoded from —
and remove the known hygiene debt they introduced. Concretely:
convert every Race07 car and track with `race07_whole_game.py`,
triage every unresolved/failed item to either a converter fix
(with regression test) or an explained missing source asset;
spot-check session entry in the pristine client for a structurally
diverse sample (shared-mesh/SearchPath variant cars, a GTL-era car,
one car never used during development of the rules); slim the
loose-copy emission to the minimum proven necessary; and explain or
fix the `tier_normalizations` no-op on Race07 GMT tails.

## Baseline facts

- Corpus: `Race07Complete/GameData` (270 entries under `Teams/`,
  78 under `Locations/`); scratch disk ~400 GB free.
- Converter state: `race07_vehicle_to_gtr2.py` incl. tier
  normalization hook, FRESNEL rename, constructed/suffix texture
  resolution, split-field join (alternate family only), gate
  normalization, loose wheel-copy emission (root + every `.car`
  subdir; ~630 files for the BMW — known bloat, see WS3).
- Sandbox working config: pristine exe (`04652476…`), PLR =
  Anderstorp + GP-independent manual bindings (`Shovas.PLR.bak-p531-anderbmw`
  lineage), BMW installed clean from converter output under
  `Teams/GT/BMW 320si 2008/`, Amazon under `Teams/GT/Amazon/`.
- Driver: `gtr2_drive_linux.py` (AIW must match PLR track layout —
  NT/GP trap documented in `docs/status-handoff.md`).

## Workstreams

### WS1 — Full-corpus batch conversion and triage

Run `race07_whole_game.py` over the full corpus into scratch
(`~/tmp/opencode/wholegame_full1/`), cars first, then tracks,
resumable (`--no-resume` only for the first run), bounded jobs
(≤2; never concurrent with test tiers or drive runs).

Steps:
1. Cars pass: `--kind car` to completion. Record wall time,
   converted/invalid/error counts.
2. Tracks pass: `--kind track` to completion (HAT generation off
   unless separately scoped).
3. Triage every item with unresolved refs/textures/cas, failed
   meshes, or validation errors into: (a) missing source asset
   (evidence: absent from corpus by filename search), (b) converter
   gap (fix under WS5 rules), (c) pre-existing documented limitation
   (cite `docs/format-findings.md`/`CAPABILITIES.md`).
4. Compare against the WS3-of-previous-mission limited baseline
   (6/6 clean except explained items) — any regression vs that
   baseline is a priority fix.

Done when: both passes complete; the conversion report is produced;
every non-clean item is classified (a)/(b)/(c) in a table appended
to this file, and every (b) has a filed fix (WS5) or an explicit
deferral note with reason.

### WS2 — In-game spot-checks on diverse converted cars

From the WS1 output (plus the already-clean Amazon/BMW), install
and session-test at least three structurally different cars in the
pristine sandbox, chosen to cover:
- a SearchPath/shared-mesh variant car (e.g. SEAT Leon 2008 or
  Chevrolet WTCC — configs referencing another team's meshes);
- a GTL-era or otherwise pre-Race07 car (different GMT/texture
  conventions);
- one car with WS1 unresolved items that were classified (a)
  (confirm the failure mode is the documented missing asset, not a
  crash).
Per car: install converter output as-is (no manual MAS patches),
PLR `Vehicle File` with series segment, session entry criteria =
telemetry binds with correct car name, cockpit screenshot,
**0 pit-crew mesh errors in trace**, no new minidumps, and a
60–90 s drive (pit-lane merge + position deltas). Any failure is
root-caused; fixes go to the converter (WS5), never sandbox-only
patches.

Done when: three cars meet the entry criteria (or each failure is
root-caused to a converter fix that is then re-verified), with
screenshots/logs under `~/tmp/opencode/gtr2_<car>_evidence/`.

### WS3 — Loose-copy slimming (clean-install verification)

Current emission writes wheel GMTs+textures into the car root and
every `.car` subdir (~630 files for the BMW). Determine the minimum:
1. Fresh-install test: converter output with loose copies in the
   car root only (delete subdir copies; no manual `.cas` sync into
   subdirs), PLR pointing at a subdir `.car`. Entry test: telemetry
   binds, pit-crew errors = 0, cockpit renders. (Pit-crew search is
   relative to the resolved `.cas` dir; if root-only fails because
   vehgen resolves `.cas` from the `.car` subdir, that itself is the
   finding — then emit only into subdirs that contain `.car` files
   whose `Graphics=` resolves there.)
2. Slim `_emit_loose_wheel_copies` to the proven set (dirs and, if
   evidence supports, file tokens), keeping the sandbox-proven
   behavior for the existing BMW/Amazon installs.
3. Regression: entry test + one `--bonus` pit-in on the slimmed
   output.

Done when: emission is minimal-but-proven, with entry/pit-in
evidence on the slimmed tree and file counts recorded here.

### WS4 — `tier_normalizations` no-op investigation

Rebuild reports show `tier_normalizations: None` (no record changed)
and BODY flags bit `0x40` stays unset vs sandbox-proven bytes, yet
SHOWROOM/laps pass. Investigate:
1. Why `gmt_format._find_material_starts` finds no/partial starts on
   Race07 GMT tails (trace count/start detection on BMW BODY_A vs a
   stock GMT).
2. Decide: fix the finder (with synthetic non-contiguous-tier test)
   or prove with evidence that Race07-source records are already
   contiguous and the hook only matters for the old→new bridge
   path — then document and, if safe, keep the hook with a test
   pinning the no-op.
Done when: root cause recorded here with evidence; either a fix +
tests, or a documented proof of harmlessness.

### WS5 — Fixes, tests, docs, commits (continuous)

Every gap from WS1–WS4 becomes a converter fix with regression
tests in `tests/test_race07_vehicle_pipeline.py` (or the relevant
module test), quick-tier tests before any reconversion, normal
tier before commit (per `docs/testing-protocol.md`), `CHANGES.md`
entries per user-visible fix, `docs/format-findings.md` addenda for
new format facts, and one local commit per coherent change.
Also pending from the previous mission: pushing the 4 local commits
(`fe767e1`…`3ef8c25`) — only on an explicit current-turn push
prompt (protocol in `AGENTS.md`). No push is part of this mission's
automatic flow.

## Risks / operational notes

- Batch duration/disk: full corpus is 270 `Teams` + 78 `Locations`
  entries; output trees with loose copies are bulky — monitor
  scratch space (~400 GB free) and prefer resumable staged runs
  (cars, then tracks) over one giant run.
- Never run test tiers, batch conversions, or drive runs
  concurrently (input-timing and CPU contention); kill the game
  before heavy work.
- Sandbox installs for WS2 must not disturb the proven BMW config:
  use separate `Teams/<Series>/<Car>` dirs, back up the PLR before
  switching vehicles (`Shovas.PLR.bak-*` pattern), and restore the
  BMW/Anderstorp PLR afterwards.
- Boot landing screen varies (MAIN MENU vs SUMMARY); navigation
  must handle both. Never click LOAD LAST SAVED.
- Evidence: batch reports stay in the target tree
  (`conversion-report.json`); per-car evidence under
  `~/tmp/opencode/gtr2_<car>_evidence/`; summarize paths here.
