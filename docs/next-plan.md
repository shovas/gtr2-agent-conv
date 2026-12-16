# Next plan — resuming real conversion work after TMPDIR cleanup (2026-12-15)

> **Historical transition note (superseded).** The authoritative living plan and
> detailed comprehensive next-steps queue are in `docs/current-mission.md` —
> particularly §10 (queue/status), §12 (execution records) and **§13 (N1–N34
> ordered work-package queue + detailed task cards; §13.4 investigation-adjusted
> remaining work and §13.4.3 sprint order are current)**.
> Do not choose new work or treat the stale recommendations/starting-state claims
> below as current; this file is retained only as the 2026-12-15 cleanup-to-conversion
> transition record. In particular, Lane 1 (GSC `.ini` mapping) was implemented on
> 2026-12-15 and the next active work is §13 N1/N2.

This is the near-term execution plan for returning from the 2026-12-14/15
TMPDIR cleanup detour to the conversion mission. `docs/current-mission.md`
remains the authoritative full plan; this document turns its remaining open
items into an ordered, bounded work queue with concrete first steps.

## Progress 2026-12-15 (first active lane implemented)

- **Vehicle packaging + validation (was Lane 1 / task #24): IMPLEMENTED/PARTIAL.**
  `convert_car()` now converts `.veh/.hdv/.ini/.pm/.tbc/.gen/.sfx` into GTR2
  `.car/.hdc/.eng/.grb/.dmg/.hed/.sp/.tyr/.aud/.cas` with converted/shared `.gtr`
  archives and rewritten refs; multi-archive validator requires car/graphics/
  physics and rejects stale source MAS refs. Verified clean on RF1 `rTrainer`
  (24 cars/51 meshes/3 archives) and GSC `VectraGT_SC` (117 meshes/4 archives,
  physics 302.4 hp/1,540 kg); AMS `ARC_Camaro` correctly rejected as incomplete
  (missing `.hdv/.gen/.sfx`). Source gaps measured: AMS 1,268/1,310 and SCE
  502/503 `.veh` lack `.hdv`. Details `docs/current-mission.md` §12.15.
- **Next active lane:** full AMS/SCE/Copa vehicle rerun where sources are
  complete + per-vehicle `.cas` visual variants (upgrade tokens currently use
  first-defined default) + audio/UI packaging inventory. Runtime remains blocked.
- Test counts: quick 257/0/3 (125.6 s, 29 modules); normal 464/0/5 (734.1 s,
  52 modules).

## Starting state (verified)

- **Repo:** historical note written when HEAD was `51e67c7`; current pushed
  baseline at the time this file was superseded was `2b9f1b9` (with later
  vehicle/VFS/batch/audit/SCGT work in `docs/current-mission.md` §13).
- **Durable evidence/tools:** `../gtr2-project-archive/` — 1,636 files on disk,
  1,635 manifest entries / 103,621,882 bytes (~103.62 MB), SHA-256-verified;
  includes 2026-12-15 `conversion-reports/vehicles/veh_packaging_20261215.json`.
  Old `../tmpdir-cleanup-keeps-*` folders gone. See
  `knowledge/topics/tmp-cleanup-archive.md`, `docs/archive-reorganization-20261215.md`,
  `docs/tmp-cleanup-20261214.md`.
- **Scratch:** `${TMPDIR:-/tmp}` = 3.6 GB (restored Wine runtime under `${TMPDIR:-/tmp}/opencode/`
  + three old `.bun-*` caches); `/home` ~392 GB free (79% used). Old converted
  output trees were deleted as planned; reports/manifests live in the archive,
  and outputs are regenerable from read-only `../isimotor/` with repo tools.
- **Post-cleanup sanity (2026-12-15):** quick tier then 255 tests / 0 failures /
  3 skipped (171 s); later packaging quick 257/0/3 (125.6 s), normal 464/0/5
  (734.1 s); bounded F12002 MTS conversion 1→1 written+parsed; bounded
  GSC Brasilia track regen audit 0 problems; `umu-run cmd.exe /c ver` smoke
  exit 0 (`Microsoft Windows 10.0.19045`) with the known pre-existing
  `null+0x36E` page-fault blocker unchanged.
- **No conversion work is in flight.** Read-only corpora (including
  `isimotor` symlink) intact.

## Ground rules for every work session

1. Read `docs/current-mission.md` §10/§12 and `knowledge/INDEX.md`; consult
   relevant `knowledge/topics/` docs and original sources before coding.
2. Before any test run, follow `docs/testing-protocol.md`: **quick first**;
   normal for shared/risky changes; **full only on explicit prompt**. Report
   mode/duration/tests/failures.
3. Finish the selected test tier before any conversion/generation script; never
   run tests and bulk conversions concurrently. Bound workers (`--jobs ≤ 4`),
   nice/ionice long runs, and check `df -h`/`ulimit`.
4. TMPDIR limits: keep `${TMPDIR:-/tmp}` below 32 GB soft / never above 64 GB hard; keep
   long-term reports/evidence in `../gtr2-project-archive/` (update
   `MANIFEST.json`/README if adding files) and very small docs in the repo.
   Never copy game data/binaries/third-party code into git.
5. Keep archived runtime protected (`${TMPDIR:-/tmp}/opencode/`, at
   `/tmp/opencode/` with `TMPDIR` unset, moved there 2026-12-15) and archive
   protected; runtime experiments use a probe-validated runtime
   (`docs/wine-runtime-bootstrap.md` / `docs/windows-dependency-classification.md`);
   the old "never plain Wine" rule applies only to the Vulkan-disabled host Wine 11.21 build.
6. Commit coherent verified changes automatically; update
   `docs/current-mission.md` status + relevant docs/topics/changelogs. Push only
   on a fresh explicit prompt after `python3 pre_push_check.py`.

## Priority order

| Order | Lane | Why / status |
|---:|---|---|
| 0 | **Runtime acceptance** (external unblock) | P0 mission gate but **BLOCKED** on environment; cannot progress locally without new runtime/debug capability. Do not repeat dead-end attempts. |
| 1 | **GSC-family `.ini` vehicle physics mapping** (task #24 / WS4/WS5) | Highest-value non-blocked fidelity gap affecting GSC/AMS/SCE converted cars; bounded investigation first. |
| 2 | **Audio/UI packaging inventory + low-risk wiring** (task #24) | Cross-family completeness gap; inventory first, wire only proven mappings. |
| 3 | **Full AMS/SCE/Copa vehicle-side batches** (task #22 follow-up) | Coverage/completeness measurement; optional/background after code changes. |
| 4 | **Optional measurements / residuals** (task #25) | Optional corrected `gsc_survey` (~3.6 h on explicit request); MTS visual oracle blocked on Blender; classified residuals stay closed. |

---

## Lane 0 — Runtime acceptance (P0, blocked; pivot ready)

**Blocker:** wineserver `check_object_access` denies `\Device` creation →
`winex11` never loads → `[PEB+0xF8]=0` → 64-bit gdi32 `GetStockObject` faults at
`null+0x36E`. Preserved runtime assets smoke-test (`cmd.exe /c ver` exit 0) but
do not clear this blocker. Details: `knowledge/topics/runtime-wine.md`,
`docs/runtime-fault-debugging.md`, `docs/current-mission.md` §12.12.

**Needs from user/environment:** in-container debugger, Vulkan-enabled host
Wine, or newer Proton matching runtime. Do not retry rejected hypotheses
(`docs/negative-results-index.md`).

**When unblocked, execute in order:**
1. Get a page-fault-free GTR2 menu/session entry using exact
   `docs/gtr2-runtime-setup.md` env; capture smoke evidence.
2. Verify FootController fix + telemetry on a converted car (task #2): nonzero
   vehicle name, gear changes, ≥5 m movement.
3. Trace inertia `arr244` writer (task #10) and fix or document exact blocker.
4. Pit-spot breakpoint `0x42a218` / warning classification (task #11/#5);
   global-material rejection (#13).
Guard: runtime smoke already added `${TMPDIR:-/tmp}/opencode/sanity_runtime_smoke.log`;
new evidence belongs in `../gtr2-project-archive/runtime-evidence/` (update
manifest) or docs as appropriate.

---

## Lane 1 — GSC-family `.ini` vehicle physics mapping (recommended first active task)

**Objective:** improve GSC-family car conversion fidelity beyond the current
documented warning `physics_warning=missing .eng or .hdc` by determining
whether source `_engine.ini`/`_damage.ini`/`.veh` data can be truthfully mapped
to GTR2 `.eng`/`.grb`/`.hdc` templates.

**Known measurements (2026-12-14):**
- GSC family uses `.veh` + `_engine.ini`/`_damage.ini` style configs:
  `GameStockCar` 2 engine `.ini`, `Automobilista` 82, `StockCarExtreme` 24
  (corpus counts include variants/case patterns), and **0 source `.eng`/`.grb`**
  in those corpora; only 17 source `.hdv` (GSC 2, AMS 15).
- Existing `text_convert` physics map covers Race07/GTL/RF1 `.hdv/.eng/.grb`
  (`.hdv→.hdc`, `.eng/.grb` template transfer via `convert_phys_config()`); it
  does not cover this `.ini` engine model. `convert_car()` currently reports
  `missing .eng or .hdc` for these cars (bounded AMS/SCE/Copa samples: 460 and
  434 meshes, 0 failed meshes, documented physics warning class).

**Bounded steps (budget: 1–2 sessions; stop and document if no safe mapping):**
1. **Inventory/parser probe (read-only source, no speculative mapping):**
   - Inspect real samples: e.g.
     `../isimotor/GameStockCar/GameData/Vehicles/StockV8/StockV8_engine.ini`
     (+ Damage), `../isimotor/Automobilista/GameData/Vehicles/ARC_Camaro/ARC_Camaro_engine.ini`,
     and SCE equivalents; record section/key vocabulary, units/ranges, whether
     torque curves / gear ratios / engine limits exist in source.
   - Compare with GTR2 `.eng` (`parse_eng`/`validate_eng`), `.grb`
     (`parse_grb`/`validate_grb`), `.hdc` keys and existing
     `vehicle_physics_checks.py` expectations. Reuse `simbin_text_tool` +
     `text_convert` helpers rather than new ad-hoc parsers where possible.
   - Save probe notes/report under `${TMPDIR:-/tmp}/opencode/gsc_physics_probe/` while
     active; if long-term useful, copy concise report to
     `../gtr2-project-archive/conversion-reports/vehicles/` and update
     `MANIFEST.json`.
2. **Decide mapping boundary:**
   - If source has only scalar engine/gearbox values, implement only verified
     value transfers into GTR2 template(s) via a new documented helper (e.g. in
     `text_convert.py`/`vehicle_to_gtr2` path), preserving existing Race07/GTL/RF1
     behavior; if source lacks the data required for a valid GTR2 `.eng/.grb`
     or semantics are ambiguous/unit-unsafe, **do not fabricate curves** —
     record exact negative result + blocker and keep warning class.
   - Prefer explicit compatibility table (source key → GTR2 key / unsupported)
     in `knowledge/topics/vehicles.md` and `docs/current-mission.md` §12.10.
3. **Tests:** add synthetic + real-fixture unit tests (likely
   `tests/test_text_convert.py`, `tests/test_vehicle_to_gtr2.py` or
   `tests/test_vehicle_physics.py`); run targeted tests then quick tier; if
   shared converter paths changed, run normal tier (never full without prompt).
4. **Bounded sample verification:** run `convert_car()` on representative
   GSC/AMS/SCE samples (can use `run_vehicle_samples.py` pattern with
   `TemporaryDirectory` under `${TMPDIR:-/tmp}/opencode`), compare report warnings and
   `vehicle_physics_checks`; no mass full-corpus run until tests pass and disk
   check done.
5. **Record:** update `docs/current-mission.md` §12.10/§12.0, matrix if
   warranted, `knowledge/topics/vehicles.md`, `CHANGES.md`/`knowledge/CHANGELOG.md`.

**Done-when:** compatibility table + evidence; either corpus-confirmed safe
mapping implemented with tests and sample-warning improvement, or a documented
negative/blocker with no speculative code; quick tests pass.

---

## Lane 2 — Audio/UI packaging gap inventory + low-risk wiring

**Objective:** turn the documented partial audio/UI state into a concrete
per-family gap table and wire only mappings proven by corpus evidence.

**Known:** RF1 `.sfx→.aud` implemented/wired (`convert_sfx_to_aud`, verified
91 kept/73 filled/0 missing keys); Race07/GTL/Volvo/BMW/RaceRoom/GSC-family
sound/UI packaging remains incomplete; no in-game audio validation (runtime
blocked). Existing tools: `text_convert.convert_sfx_to_aud`, `gtl_to_gtr2.aud_plain`,
`simbin_text_tool.parse_aud` (inspect before use).

**Steps (budget 1–2 sessions):**
1. Bounded inventory per family: count source `.sfx`/`.aud`, sound banks/files,
   `Sounds/`, `UIData/`, `.uit`, `.cam`/UI assets vs what `convert_car()` emits;
   classify missing-source vs unconverted-mappable vs unknown.
2. For families with proven shared keys/semantics, wire low-risk conversion
   (start RF1 existing path; candidates Race07/GTL `.aud` plain/JCA, BMW/Volvo
   shared configs) with tests; for unverified formats document open.
3. Update `docs/current-mission.md` §12.10 and a concise compatibility table in
   `knowledge/topics/vehicles.md` (or new indexed topic if large).
**Done-when:** per-family inventory/report; proven low-risk wiring tests pass;
all remaining gaps classified without speculation.

---

## Lane 3 — Full AMS/SCE/Copa vehicle-side batches (optional coverage)

**Current:** bounded `veh_family_batch/ams_sce_copa_20261214.json` — Copa full
920 meshes/1,358 members/53 textures; SCE sample (F_Classic/PaceCar/SuperV8)
434/977/127; AMS sample (PaceCar/F_Vee/ARC_Camaro) 460/1,010/210; 0 failed
meshes / 0 unresolved refs. Corpus denominators: AMS 1,310 `.veh`, SCE 503
`.veh`, Copa 18 `.veh` (see `docs/current-mission.md` §12.8).

**Steps (after Lanes 1/2 code changes or if user requests broad coverage):**
- Ensure quick tier passes first; run full per-family `convert_car` batches with
  per-car `TemporaryDirectory` cleanup (or scratch output under
  `${TMPDIR:-/tmp}/opencode/veh_family_batch_full...`, monitor disk/limits; delete
  temporary outputs after extracting reports) and record:
  car dirs/stubs, archive members, meshes, textures, failed meshes, unresolved
  refs, warning taxonomy.
- Preserve reports under `../gtr2-project-archive/conversion-reports/vehicles/`
  (update `MANIFEST.json`) and update `veh_family_batch` summary entry +
  `docs/current-mission.md` §12.8/matrix.
**Done-when:** numeric full-corpus report per family; failure taxonomy
classified; no disk/limit violation. Budget: background/bounded; not blocking
Lane 1.

---

## Lane 4 — Optional measurements / residuals (do not start unsolicited)

- **Corrected full `gsc_survey --mode full`** (~3.6 h): optional only; skip=4
  fix verified 150/150; full batch runs are verified truth. Require explicit
  user request or idle-time approval; document if run.
- **MTS visual oracle:** blocked on Blender not installed; do not chase until
  available.
- **Classified residuals:** keep 3 F1 2001 malformed (GTR1 `GMOTOR_GMT_1.00` resolved 2026-12-16)
  `.mts`, SCGT `VEGA/FNCE02.VRL` and legacy `.VHS/.VEH` documented
  unsupported; no speculative decoders without new evidence.
- **Dead ends:** GMT `f0`, RaceGMT column 4, replay `small_b`, HAT lateral
  criteria, GSC dominant road shader substitution, runtime UI paths/old
  hypotheses — do not repeat (`docs/negative-results-index.md`).

---

## Pre-flight cleanup reconciliation (small, before/with first coding change)

The last docs truth pass left a few stale status lines that could confuse the
next session; fix them in the first docs/code change (do not spend a whole
session):
- `docs/current-mission.md` §12.14 queue row #12 still says `F12001 batch root
  OPEN (§12.4)` despite #18 DONE (90,416/90,419 written).
- `docs/current-mission.md` §6 #10 / §12.3 historical test counts mention
  quick 254/normal 459 while §2.3 records quick 255/normal 462; reconcile
  wording/counts; `AGENTS.md` soft-size line is stale (warn-only; do not drop
  detail).
- Any `${TMPDIR:-/tmp}/opencode/...` evidence paths in old sections refer to deleted
  scratch; use archive reports for old evidence and regenerate outputs fresh
  when needed (do not report old output paths as on-disk evidence).

## Immediate recommendation (superseded)

Use `docs/current-mission.md` §13.4.3. The next work packages are N24/N25
(documentation/dashboard truth pass + consistency automation), N34 (bounded AMS
embedded-config cipher probe/reconciliation), N2 (explicit source/VFS resolver),
then N3/N9/N30 legacy vehicle batches/RaceRoom profiling and N4 audit integration;
N6/N5/N7/N8 and N28/N15/N16 follow per §13.4.3. If a capable runtime host becomes
available, use §13 N17/N18 because runtime acceptance gates Levels 5–6. This file
remains a historical transition note.
