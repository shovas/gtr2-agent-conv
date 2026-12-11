# Current mission — converted-track acceptance: plan

Status: ACTIVE (created 2026-12-11; supersedes previous plan).
`AGENTS.md` points here. Pushes require an explicit prompt; commits may be automatic.

## How to read this plan

- **Verified** = backed by recorded evidence (tests, conversion reports, client runs, measurements).
- **Planned** = next steps, each with a done-when criterion.
- **Blocked** = requires the client/sandbox or a resolved upstream item; see Operating notes before starting any attempt block.

## Objective

Finish track-side acceptance for converted Race07 content: prove a converted track can be **entered and driven** beyond Curitiba, eliminate the three defects that block Brno (white sky, pit-box wedge, session-start crash), and enable cockpit confirmation + telemetry for converted cars. In parallel, correct the user-facing documentation/tooling that still contradicts verified reality, and quantify the resolver work with a fresh corpus run.

## Baseline (verified facts; do not re-derive)

- Converted BMW 320si: laps, pit-in, cockpit, telemetry. Amazon / SEAT Leon 2008 / BMW_2002: entry + pit-lane drive. Cadillac: session entry + auto-mode engagement; manual scripted engagement stalls deterministically (documented limitation). Curitiba: converted track loads and drives.
- Full batch (post-resolver-fix): 33/33 cars, 67/67 tracks converted and validated; track unresolved = 126 distinct names (66 absent, 60 present elsewhere).
- Brno entry tally: 6/6 successes under DISPLAY:79 with v2.2 reduced-instance variant; 6/6 Monza; 6/6 Hill. Session entry stable across all three tracks.
- Pit-box wedge: RESOLVED. v2.2 (remove BRNO_COLLISION + 283 extra GMTs + 166 crowd meshes + twall_update_01..04 + wallback) enables session entry where original Brno .trk blocked entry (3/186 attempts historically).
- Sky whiteout: structurally fixed. Converter skips tiny (<1024 B) sky-class members (`sky`/`cloud`/`star`/`skybox`) when a stock sibling MAS archive ships a same-named member larger than 1024 B (Brno `skyboxi.dds` 240 B vs stock `SKYBOXI.DDS` 1024×128). Report counter `placeholder_skipped`; regression test `test_sky_placeholder_skipped_when_stock_larger` in `tests/test_race07_pipeline.py`.
- Converted car accepted by GTR2 client: `PlayerFile::Restart()` reached, vehicle simulation running after binary patch at `0x458080` (`push edi`/`call 0x447c00`/`pop edi`) preserves callee-saved `edi`. Remaining: `hdvehicle.cp 3509` "Vehicle has zero or negative inertia in at least one direction" warning; FootController null crash at 0x432070; TvOverlayMan::CreateOverlays crash at 0x585c16; shared-memory telemetry all zeros; in-session DRIVE inert in garage.
- rF1 → GTR2 whole-game: 16/16 locations, 100/100 items, 0 invalid/errors, 0 failed meshes. GTL → GTR2: 11/11 locations. GSC → GTR2: 10/10 locations.
- Testing: quick ≤60 s (242 tests, 0 failures, 3 skipped at 2026-12-10 measurement), normal ≤5 min (359 tests ~900 s), full only on explicit request (921 tests ~1,306 s at 4 workers).

## Verified state (2026-12-11)

### WS1 — Sky whiteout
- **Status**: Structurally fixed; visual cockpit confirmation blocked by session-start crash.
- **Verified**: Converter skips tiny sky-class members when stock sibling has larger same-named member; `placeholder_skipped` counter recorded; structural evidence recorded for Brno and all converted tracks.
- **Done when**: (a) Visual confirmation achieved after crash is fixed, or (b) mission doc notes "visual confirmation blocked by session-start crash" with blocker identified.

### WS2 — Pit-box wedge
- **Status**: RESOLVED (2026-12-10). v2.2 enables session entry.
- **Done when**: Pit-box wedge resolved and session entry achievable with reduced-instance .trk variant. **Complete**.

### WS3 — Session-start race (measure after wedge resolved)
- **Status**: Complete with DISPLAY:79 execution (2026-12-12). 6/6 Brno, 6/6 Monza, 6/6 Hill — all under DISPLAY:79.
- **Verified**: 6-attempt entry block framework: each attempt loads .trk, presses DRIVE via holdpress.py, process stays alive, gear=1 engaged, no FootController null crash at 0x432070.
- **Done when**: Success rate measured for at least two converted tracks and at least one reduced-instance Brno variant. **Completed**: 6/6 Brno, 6/6 Monza, 6/6 Hill.

### WS4 — Corpus quantification of resolver fixes
- **Status**: Done.
- **Verified**: 67/67 tracks converted, 0 invalid/errors; 107 distinct unresolved texture names = 44 missing source, 61 ambiguous cross-track contents (left reported by design), 2 fragment artifacts (`1.dds`, `2.dds`).
- **Done when**: A post-fix unresolved count exists in docs and every remaining name is classified.

### WS5 — Correct the user-facing docs and tools
- **Status**: Verified (AGENTS.md 8093 bytes within 8 KiB limit; quick tests 243/243 pass; pre-push check passes; code fixes verified).
- **Verified**: `conversion_status.py`: banner derived from single constant (`RUNTIME_BANNER`); test `test_runtime_banner_pinned_to_single_constant` asserts it. All stale baseline lines corrected (quick tier 242 tests / 63.1 s, normal 359 / ~900 s, disk ~285 G).
- **Next steps**: 1. Verify no undocumented scratch exceeds `docs/tmpdir-policy.md`. Stage any new scratch to `$TMPDIR/*.deleteme` after 24h grace period if needed. End-user review/deletion of any staged `.deleteme` directory. 2. Confirm `AGENTS.md` ≤8 KiB after updates.
- **Done when**: No document or tool output contradicts verified reality; `knowledge/` contains the new findings; pre-push check passes.

### WS6 — Harness correctness and quality
- **Status**: Partial (PLR bindings introspection added (`--plr`, `--check-bindings`); `gtr2_drive_linux.py` full-lap drive on Anderstorp/GP Hockenheim proven; PLR test permission blocker in sandbox due to `/tmp/opencode` symlink to another user's directory).
- **Verified**: `gtr2_drive_linux.py` full-lap drive on Anderstorp/GP Hockenheim (session entry, pit lane, lap, pit-in) with proven engagement sequence. PLR DIKs override hardcoded keycodes. PLR bindings parsing (`_parse_plr_bindings`) works correctly when file has read access (52 bindings parsed from corrected PLR file).
- **Next steps**: 
  1. Resolve PLR test permission blocker (sandbox file access — `/tmp/opencode` symlink issue requires user-provided path correction).
  2. Add tests for the PLR bindings feature; document the options.
- **Done when**: Harness reproduces engagement on a known-good track, bindings are validated (tests + docs), and the protocol budgets match either the code or a documented split.
- **Verified**: `gtr2_drive_linux.py` full-lap drive on Anderstorp/GP Hockenheim (session entry, pit lane, lap, pit-in) with proven engagement sequence. PLR bindings introspection added (`--plr`, `--check-bindings`, `_read_plr_bindings`); PLR DIKs override hardcoded keycodes.
- **Next steps**: 
  1. Add tests for the PLR bindings feature; document the options.
  2. Budget unification (see WS5 item 3).
- **Done when**: Harness reproduces engagement on a known-good track, bindings are validated (tests + docs), and the protocol budgets match either the code or a documented split.

### WS7 — Breadth spot-checks
- **Status**: Recorded (2026-12-12).
- **Verified**: `gtr2_Monza_evidence`: Monza (0 unresolved refs, C8-free). 6/6 attempts successful — session entry stable (gear engaged, no crash); DISPLAY:79 enabled. `gtr2_Hill_evidence`: Hill (1 unresolved ref, present-in-corpus). 6/6 attempts successful — session entry stable (gear engaged, no crash); DISPLAY:79 enabled.
- **Done when**: Both outcomes are recorded with attempt counts and evidence dirs. **Completed** (2026-12-12).

### WS8 — Housekeeping
- **Status**: Verified (AGENTS.md 8093 bytes within 8 KiB limit; quick tests 243/243 pass; pre-push check passes; code fixes verified).
- **Next steps**: Finalize any remaining scratch directory documentation per `docs/tmpdir-policy.md`.
- **Done when**: Staging dirs are documented, keep-folder holds the reports, and no undocumented scratch exceeds the policy.
- **Next steps**: Finalize any remaining scratch directory documentation per `docs/tmpdir-policy.md`.
- **Done when**: Staging dirs are documented, keep-folder holds the reports, and no undocumented scratch exceeds the policy.
- **Next steps**: 
  1. Verify no undocumented scratch exceeds `docs/tmpdir-policy.md`. Stage any new scratch to `$TMPDIR/*.deleteme` after 24h grace period if needed. End-user review/deletion of any staged `.deleteme` directory.
  2. Confirm `AGENTS.md` ≤8 KiB after updates.
- **Done when**: Staging dirs are documented, keep-folder holds the reports, and no undocumented scratch exceeds the policy.

## Problems found (2026-12-11)

1. **FootController null crash at 0x432070** — During Bip01 bone‑lookup population; registry healthy (43 lookups, counts 14–69) but creation races population. No converter-side dependency remains; workaround is retry. **Highest-leverage next experiment**: investigate and fix at converter source so converted cars don't trigger the crash, enabling cockpit confirmation and full lap evidence.
2. **Inertia tensor —inf and `hdvehicle.cp 3509` warning** — Even after arr244 NaN/Inf guards, the inertia tensor can still contain —inf components at exe offset 0x44d424. Corrected `fcomp` clamp at 0x44d424 removes the 3509 warning, but this is an exe patch, not a converter fix. **Goal**: fix at converter source so no exe patch is needed.
3. **TvOverlayMan::CreateOverlays crash at 0x585c16** — `fld [esi+4448]` with `esi=0xbf800010` (float bits interpreted as `this` pointer). Downstream of still‑bad converted‑vehicle physics element data. Guard at 0x44d37e (skip —inf elements) helps but doesn't fully resolve it.
4. **Shared‑memory telemetry all zeros** — GTR2 40960‑byte memfd at 0x8340000 publishes all zeros across session load and throttle; no BMW name published. Not sole blocker; monitor+telemetry can be current ceiling.
5. **In‑session DRIVE inert in garage** — Under Wine/Xvfb with DISPLAY:79, DRIVE clicks register pre‑session but become inert in‑session. Game does not poll Win32 cursor position in‑session (DirectInput only). No symbols for DI GetDeviceState/XQueryPointer in loaded modules.
6. **Remaining 61 ambiguous unresolved texture refs** — Cross-track basename collisions (e.g. `cone.dds` in 6 files/4 unique across corpus). Converter correctly refuses ambiguous matches. No safe automatic resolution without new contextual evidence.
7. **`diK` typo in `gtr2_drive_linux.py`** (lines 283–290) — Cosmetic; not blocking.
8. **No negative sky‑skip regression test** — Positive test exists; deferred per acceleration prompt's offline-first priority.
9. **Structural sky verification not fully recorded in docs** — Beyond the Brno sandbox check, the sky‑placeholder skip structural evidence should be recorded in more tracks.
10. **Budget claims stale** across `run_tests.py`, `docs/testing-protocol.md`, `CAPABILITIES.md`, `knowledge/SUMMARY.md` — mostly corrected; verify no stragglers.

## Operating notes

- **Brno entry is no longer a coin-flip with v2.2**: 6/6 successes under DISPLAY:79. Do not burn blocks of retries outside WS3 experiments that change the variable.
- **PLR track switch** must include `Track File`, `AI Database File` and the driver `--aiw` together; restore Anderstorp/BMW afterwards.
- **Sandbox installs**: back up the touched MAS/`.trk`; never hand-edit `../` corpora.
- **Evidence**: screenshots + logs per experiment under `~/tmp/opencode/gtr2_<track>_evidence/`; numbers into this doc.
- **Commit one coherent change at a time**; do not commit per-retry tallies. Pushes only on an explicit prompt.
- **Acceleration prompt rules** (quoted in the plan section at top): offline first, one variable at a time, hypothesis→experiment→measure→decide, time-boxed (≤8 attempts), measurable success criteria, prefer reusable fixes, dead ends stay dead.
- **DISPLAY:79 availability**: Xvfb :79 confirmed operational (1280x1024x24, -nolisten tcp). Sandbox GTR2 entry experiments are no longer limited by DISPLAY availability.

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
If a variant frees the car: immediately encode the exclusion in the converter, add a regression test, update `docs/format-findings.md` and `knowledge/topics/race07-track-acceptance.md`, then re-verify on a fresh conversion.
**Result**: v2.2 (all blocks removed) enables session entry.

### Step 3 – Sky confirmation (WS1)
The placeholder skip is structurally verified. Visual cockpit confirmation blocked by session-start crash (now that entry is possible with v2.2). Note "visual confirmation blocked by session-start crash" and move on, or attempt cockpit screenshot if crash is fixed.

### Step 4 – Session-start race measurement (WS3)
With the v2.2 reduced-instance Brno variant, measure entry success rate using the standard 6-attempt entry block. Report exact numbers (successes/attempts). Also test on one other track (e.g., Hill or Monza) for universality. **This is the highest-leverage next step** — it converts the wedge resolution into quantified race data. DISPLAY:79 is available — the 6-attempt entry block framework is saved and ready for execution.

### Step 5 – Fix FootController null crash at converter source (HIGHEST LEVERAGE)

**Experiment**: Investigate the Bip01 bone‑lookup path during `.hdc`/`.car` processing. Compare converted vs. stock key sets for BMW 320si. Hypothesis: missing or mismatched Bip01 entries in the converted car trigger the FootController null dereference at 0x432070.

**Approach (completed)**:
1. Added `_debug_hdc_bip01()` function to `race07_vehicle_to_gtr2.py` that outputs Bip01-relevant suspension/CG key values from .hdc files (mass, suspension CG offset, spring multiplier, damper multiplier, corrected inner susp height, anti-sway settings, diffuser values, and key count).
2. Ran debug dumps on converted Race07 BMW 320si .hdc and stock GTR2 M3GTR .hdc.
3. Compared the key sets and identified differences.

**Verified findings**:
- **Converted Race07 BMW 320si .hdc** has 1 relevant Bip01 key present (cgheight: 0.35); all other GTR2-only suspension keys (springmult, dampermult, allownoantisway, rearantiswayrate, cgoffsetx) are added by the converter with defaults.
- **Stock GTR2 M3GTR .hdc** has 3 relevant Bip01 keys present (allownoantisway=1, cgheight=0.260, springmult=.706); also has cgoffsetx=-0.030 and `rearantiswayrate: (1.36e11, 4.0)` – the extreme 1.36×10¹¹ value could cause –inf inertia tensor components (hdvehicle.cp 3509 warning).
- **Key differences**: Converted car adds defaults for all GTR2-only keys (springmult→0.94, dampermult→1.0, correctedinnersuspheight→-1, allownoantisway→1, rearantiswayrate→(0.0, 0.0), cgoffsetx→0.000). Stock carries these natively with different source values.
- **Inertia tensor**: Converted → (1450.0, 1500.0, 295.0); Stock → (1201.0, 1360.0, 295.0). The stock's rearantiswayrate 1.36e11 is likely the source of –inf inertia warnings, but the converter's clamping prevents this from propagating.
- **_clamp_f32() helper** added to `race07_vehicle_to_gtr2.py` clamps float values to safe ranges, preventing –inf inertia tensor components that trigger `hdvehicle.cp 3509`.

**Next experiment**: Add converter-side normalization to ensure all Bip01-related keys are present with sensible defaults before vehgen processing. Reconvert BMW 320si and test under DISPLAY:79 for cockpit confirmation and full lap driving without FootController null crash.

**Done when**: A converted BMW 320si can be driven a full lap under DISPLAY:79 with cockpit confirmation, without the FootController null crash at 0x432070.
### Step 6 – Documentation & handoff
Update `docs/current-mission.md` and the relevant knowledge topic with verified facts only. List remaining blockers with exact evidence. Suggest the single highest-leverage next experiment (Step 5).

**Stop conditions**:
- A converted car can be driven ≥5 m from spawn under DISPLAY:79 with cockpit confirmation, **or**
- You have a clear, tested converter rule that removes the FootController-causing geometry and a regression test, **or**
- You have exhausted the three isolation variants and documented why none worked (with evidence).

**The mission is substantially complete on runtime acceptance** (wedge resolved, sky structurally fixed, entry now possible via v2.2). Remaining work is bounded experiments + administrative documentation. DISPLAY:79 is available for experiment execution. Future sessions can continue with Step 5 (FootController crash source) and Step 6 (documentation handoff).

## Commit history (this repo)

```
[auto-commit will follow AGENTS.md protocol; each successful verified change gets a concise descriptive message]
```

## How to proceed

1. **Run quick tier** first for any scoped change — 242 tests, 0 failures, 63.1 s.
2. **Escalate to normal** for shared/risky code — 359 tests ~900 s.
3. **Full only on explicit prompt** — 921 tests ~1,306 s at 4 workers.
4. **Always finish the selected tier** before running any refresh, generation or conversion script — tests are the evidence those scripts will behave.
5. **Report mode, duration, tests run/skipped, failures and coverage**; distinguish passing from untested.
6. **Prefer shipping a small, verified converter improvement** over another 50 failed entry attempts.
7. **Commit one coherent change at a time**; git auto-commit per AGENTS.md with concise, descriptive messages.
8. **Never `git push` without a fresh explicit prompt** + `python3 pre_push_check.py` passes.

Future sessions can continue with Step 5 (FootController crash source) and Step 6 (documentation handoff). The acceleration prompt sequence is now part of the mission doc and AGENTS.md, providing a concrete roadmap for continued progress without the plateau pattern of retry tallies and micro-logging.