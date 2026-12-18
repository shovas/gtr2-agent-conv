# Guidance G100 — G099 FT-R2 attempt 1 FAIL accepted as converted CampoGrande material/texture-closure defect: offline full-closure remediation + audit hardening before any remaining FT-R2 attempt 2; runtime budgets frozen

- **Guidance ID:** G100
- **Status:** SUPERSEDED
- **Published:** 2026-12-18 04:58:12 -0500
- **Updated:** 2026-12-18 06:14:38 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N41/PLAY-1 + Formula Truck N37/N40 track package material/texture closure and `track_package_report` audit hardening after G099 FT-R2 attempt 1/<=2 FAILED at converted CampoGrande TRK load (`Error loading global material FL_PADDOCKGLOW`, no driving run). Authorizes an **offline-only remediation work unit** (no runtime launch, no FT-R2 attempt 2). FT-R2 attempt accounting stays **1/<=2 consumed/FAIL, remaining 1 attempt frozen/unspent** pending offline fix + preflight closure + fresh Planner review. E1 stock 4/<=4 exhausted/no reset, E5 Velopark 4/4 spent/no retry, pit-in 4/4 closed, E2 2/<=2, E4 1/<=2, and FT-R1/FT-R3 pending/unspent all stay unchanged. Supersedes G099.
- **Source commit:** `0dddf3a` (Worker close G099 FT-R2 attempt 1 FAIL WU-9; TEST lock released); failure record `d0b9990` (failure evidence/docs); WU close `b03913f` (RUNTIME lock released); claim/pre-registration `1a2164f`. Repo tree clean at review; RUNTIME/TEST/CONVERSION locks free.
- **Evidence base:** Verified vs inferred/untested:
  - Worker evidence independently inspected:
    `../gtr2-project-archive/runtime-evidence/formula-truck-runtime-ft-r2-20261218/`
    (`summary.json`, `pre_launch_closure.json`, `trace.txt`, `run.log`,
    `package_build_report.json`, `package_audit.json`,
    `package_files_sha256.json`, `missing_texture_scan.json`, `pre_launch/`).
    Verified: practice selected `CIRCUIT: Campo Grande`; on CONTINUE GTR2
    failed `vidman.cpp 1354: CUBE error loading TRK file UserData\Log\tmp.TRK:
    Error loading global material FL_PADDOCKGLOW`, then `Game::Exit`; no
    `PlayerFile::Restart`, driver/CSV never launched, 0 minidumps, 0 HAT
    rebuild. Preflight hashes/PLR/package provenance were clean; failure is
    converted-package content-load, not telemetry/PLR/HAT/controller/load-path.
  - Independent Planner inspection of the sandbox CampoGrande package
    (`/tmp/opencode/gtr2_standalone_sandbox/GameData/Locations/CampoGrande`)
    confirms: TRK references 1,014 unique `MeshFile` names — 10 are stock
    skybox names from `skies_north.gtr` and 1,004 resolve to package GMTs;
    the 1,004 referenced GMTs carry 2,164 material records. Every referenced
    stage-0 and stage-1 shader name is present in stock GTR2 or the
    runtime-proven Velopark referenced set, but **15 stage-2 shader names (828
    material records) are not** in either proven set:
    `RZTS_FLAGANIMATION` (225, `FLAGA01.GMT`), `TERRAINV2BASIC` (127,
    `GRASS00.GMT`), `TREESHADERBB` (108, `BUSHES01.GMT`),
    `DIFFUSEALPHAMASK` (82, `CROWD_ARMSCROSSEDB_02.GMT`),
    `ADVANCEDNONLINEDROADSHADERV2` (68, `ROAD01.GMT`),
    `ADVANCEDROADSHADERV2` (44), `RZGRASSSPRITES` (31),
    `SIMPLEROADSHADERV2` (30), `L2BUMPCMAPADDALPHAREFLECTT0` (28),
    `RZSHADOWSHADER` (25), `RZRUMBLESTRIP` (20), `TREESHADERALT` (12),
    `DIFFUSENOFOG` (12, the failing `NIGHTLIGHTxxGLOW.GMT` material),
    `L2LIGHTFLAREHEADLIGHTS` (9, `PITGLOWOUT.GMT`), `LINEDROADSHADERV2` (7).
    This is a **risk catalog, not proof all 15 are rejected**: the
    runtime-proven Velopark package loaded 2573 referenced materials including
    15 other non-stock stage-2 names (e.g. `ADVANCEDTREESHADER`,
    `DIFFUSEAOBUMPALPHASPEC`, `DIFFUSEALPHASPEC`) and 1,818 materials with
    gate-1 `(24, 0xffffffff)` texture records.
  - Failing material facts verified: all 12
    `NIGHTLIGHT01GLOW..12GLOW.GMT` are static TRK instances (TRK lines
    162–220) each defining `FL_PADDOCKGLOW` (flags `0x68900823`, tiers
    `(0,1)/(1,1)/(2,1)`, stages `L0DIFFUSET0`/`L1DIFFUSET0`/`DIFFUSENOFOG`,
    3 texture records (172-byte gate-1 alternate family) referencing
    `FLOODLIGHT_GLOW.DDS` twice and `STREETLIGHTGLOW.TGA`). Stock GTR2's
    nearest glow material `GPITGLOWA` (`PITGLOWIN.GMT`) has the same 3-tier
    1/1/1 shape and 3 texture entries but stage-2 `L2DIFFUSET0` (flags
    `0x68900023`, 196-byte records); stock `TGLOW` (`GLOW01.GMT`) shows the
    alternate `24/0xffffffff` family is a recognized GTR2 shape. No stock
    GTR2 material name in the 46,054 scanned starts with `FL_`, though that is
    an observation, not an established rejection rule.
  - Worker `missing_texture_scan.json` active-texture scan verified against
    the package: 12 active missing texture names across TRK-referenced GMTs —
    `FLOODLIGHT_GLOW.DDS` (24 active slots), `BUSHBLADE.DDS` (6),
    `PWALLMETAL2.DDS` (48), `FLAGB/BI/C/CI/D/DI.DDS` (18–94 each),
    `GRLT.BMP` (4), `RDLT.BMP` (12), `YLOLT.BMP` (1). `FLOODLIGHT_GLOW.DDS`
    is absent from source `CampoGrandeTextures.MAS` but byte-identical
    43,848 B in 5 sibling Formula Truck source track MAS archives
    (`Interlagos`, `BuenosAires`, `Velopark`, `Taruma`, `Floripa`);
    `missing_texture_scan.json` records `BUSHBLADE.DDS` and `PWALLMETAL2.DDS`
    as present in Formula Truck source, and the other 9 names as not found in
    the exact-name source scan. `track_package_report.audit_package` sampled
    only 5 GMTs and reported `unresolved_texture_names: []` — a confirmed
    audit blind spot.
- **Supersedes:** `G099` (`docs/planner-guidance/G099-20261218-g098-fix-reviewed-authorize-ft-r2-attempt1.md`)
  — G099 attempt 1 executed and FAILED; G100 makes the post-failure offline
  remediation decision and freezes the remaining attempt. G099 marked
  SUPERSEDED and retained as history.
- **Superseded by:** `G101` (`docs/planner-guidance/G101-20261218-g100-offline-verified-authorize-final-ft-r2-attempt2.md`) — G100 WU-11/WU-12 completed and independently verified (repaired CampoGrande closure-clean, stage2 map proven/shape-matched, tests green); G101 authorizes the single final FT-R2 attempt 2/<=2 under repaired-package preflight gates.

> **Worker instruction:** At the next work-unit boundary record
> `Guidance G100: ACK` (or `DEVIATION: <reason + evidence>`) in your own board
> section/work-unit evidence, then implement the **offline-only** remediation
> below. Do **not** launch GTR2/Wine, stage a runtime cell, or spend the
> remaining FT-R2 attempt 2 under this guidance. After the offline fix and
> evidence are complete and committed, stop for Planner review; a later
> versioned guidance will decide whether to authorize FT-R2 attempt 2/<=2.

---

## 1. Accepted failure classification and exact budget state

G099 FT-R2 attempt 1/<=2 is **CONSUMED/FAIL**: GTR2 launched, reached the
menu/practice screen with Campo Grande selected, then rejected the converted
track at `Game::Init`/`VidMan::Init` before `PlayerFile::Restart` or any driving
run. The first divergence is the converted CampoGrande package's material
registration/texture closure at the first track mesh `NIGHTLIGHT01GLOW.GMT`,
material `FL_PADDOCKGLOW`. This is a **converted-track package defect exposed
by runtime**, not a driver/corridor/telemetry/PLR/HAT failure and not proof of
any converted-car/FT-R1/FT-R3 issue. Do not claim converted CampoGrande or
Formula Truck playability.

**Frozen budget ledger:** FT-R2 `1/<=2` consumed, **1 remaining NOT authorized**
until offline fix + clean preflight closure + fresh Planner review. No silent
reset/reuse. E1 stock `4/<=4` exhausted/no reset; E5 Velopark `4/4` spent/no
retry; pit-in `4/4` closed; E2 `2/<=2` bounded negative; E4 `1/<=2` PASS;
FT-R1/FT-R3 `0` attempts pending/unspent. No runtime launch is authorized by
G100 anywhere.

## 2. Offline root-cause and remediation WU (no runtime)

The single remaining FT-R2 attempt must not fail in the same material/texture
load class. Two candidate mechanisms remain consistent with the evidence and
must both be eliminated with explicit offline evidence before attempt 2: (a)
unsupported/unproven GSC stage-2 template `DIFFUSENOFOG` causing material
instancing/registration to abort, followed by the global-material name lookup
error (the documented Race07 `L0NOLIGHTINGT0` failure analog); and/or (b)
unresolved active texture references participating in material/template
setup or producing a latent load defect. Do not spend attempt 2 to test one
guess while the other remains open. Work offline in this order:

### 2.1 Resolve all active texture references with verified provenance

- Build a deterministic **active texture-record resolver** for track packages
  that walks each referenced GMT's material records/tier texture slots (not
  arbitrary ASCII strings) and resolves the referenced basename against
  package/content loose files and local/content `.gtr`/`.mas` archives.
- For names absent from the converted package/local source MAS, search the
  **read-only Formula Truck source** (all same-title location MAS archives,
  `ReizaCommon`, `commonmaps.MAS`, shared location archives, and embedded
  `FTruck.exe` resources/VFS overlays) using the project's existing source-VFS
  conventions, including counter-suffix/split-name source conventions where
  applicable. Do not restrict to exact basename if the source stores
  constructed names; record the exact source member/archive/hash used.
  - `FLOODLIGHT_GLOW.DDS`: use the verified byte-identical 43,848-byte sibling
    Formula Truck source asset (5 locations agree; record source path/archive
    and SHA-256). `BUSHBLADE.DDS` and `PWALLMETAL2.DDS`: resolve from verified
    Formula Truck source provenance if exact bytes exist.
  - The other 9 exact-name absences (`FLAGB/BI/C/CI/D/DI.DDS`,
    `GRLT/RDLT/YLOLT.BMP`): first check source aliases/counter-suffix forms,
    nested/shared archives, and `FTruck.exe` embedded/resource overlays. If
    truly absent from the whole read-only source corpus, do **not** fabricate
    image content and do not leave a silent missing ref: choose a deterministic,
    documented package-local fallback mapping to an existing source texture of
    the same role/family (or, only if justified, neutralize an optional
    visual-only effect material while keeping the mesh/material registration
    valid), record source→target provenance and fidelity caveat, and re-audit.
- Propagate the resolver into the Formula Truck/`track_to_gtr2` build path
  (or a narrow documented post-build resolver helper used by N37) so a fresh
  CampoGrande rebuild emits zero unresolved active texture names with a
  machine-readable provenance table. Add unit tests with synthetic archives:
  exact member, nested path/backslash case, shared/content archive, sibling
  source archive, counter-suffix/alias, truly absent name fallback, and
  no-fabrication behavior. Keep read-only corpora untouched.

### 2.2 Triage and conservatively normalize unproven stage-2 shader names

The Planner catalog above (`15 names / 828 referenced materials`) shows the
package still contains many stage-2 names with no stock-GTR2 or runtime-proven
Velopark precedent. GTR2 material registration is name/template-driven; an
unknown stage template can abort instancing and surface later as
`Error loading global material <material>`. Do not fix only
`FL_PADDOCKGLOW` and assume the rest of the track will load.

- First verify/document the GTR2 material registration/instancing failure path
  against existing RE notes (`0x5fa040`/instancing, `0x5e67f0`,
  `0x5ea6e9`, `docs/format-findings.md` §15–§17,
  `knowledge/topics/gtr2-runtime-re.md`) and classify each of the 15 names:
  **keep** if actually proven in stock GTR2 or a runtime-proven converted
  package (record package/evidence); **map** to the nearest stock GTR2 shader
  template with matching material-tier texture-slice count and semantic role;
  **fallback/disable** only if no safe stock template exists, with explicit
  visual-fidelity note. Build a versioned, data-driven compatibility map (not
  scattered one-off replacements) with source→target rationale and tests.
  - For `DIFFUSENOFOG` (failing 12 NIGHTLIGHT materials, 3 tiers 1/1/1), the
    stock GTR2 `GPITGLOWA` material uses `L2DIFFUSET0` with the same tier
    shape/3 texture entries — a strong first candidate; verify tier/shader-field
    layout first and patch only the exact NUL-terminated shader-name field,
    length-preserving, never mesh data or texture names.
  - For the remaining 14 unproven names, compare tier slice counts/flags to
    stock GTR2 templates (e.g. `L2DIFFUSET0`, `L2USEVERTEXPIXEL`,
    `L2SPECULART0`, `L2BUMPT0`, `L2BUMPSPECMAPT0`, etc.) and runtime-proven
    Velopark equivalents; map only where the structure matches, preserve
    existing `gmt_layout.normalize_material_tiers` flag/tier rules, and record
    every changed material count/sample report.
- Also check `FL_PADDOCKGLOW` material semantics against stock conventions
  (flags/tiers/texture-record family/name prefix); if the loader still requires
  a conservative name normalization or flags adjustment, make it
  provenance-documented and covered by tests, but avoid gratuitous renames.

### 2.3 Full TRK-referenced material/texture closure audit (fix the blind spot)

`track_package_report.audit_package` default `sample_gmt=5` samples the first
5 archive GMTs alphabetically and treats unresolved textures as non-problem
diagnostics; it reported 0 problems/0 unresolved while the referenced
`NIGHTLIGHT01GLOW.GMT` failed client load. Fix this class of false-clean:

- Add a full-closure mode (e.g. `sample_gmt=0`/`all` or explicit
  `--full-material-closure`; default behavior must not regress existing
  reports) that follows **all TRK MeshFile references** (excluding/classifying
  shared stock skybox/std names like `day.gmt` that come from `skies_north.gtr`
  separately from missing package meshes), reads every referenced package GMT,
  extracts every **active** texture-record reference with its material/tier
  family, resolves against package/content/shared stock assets, and reports
  total referenced GMTs/materials/active refs, unresolved names with counts and
  samples, and material stage-name inventory. Emit explicit counts so a clean
  report is non-vacuous.
- Include a machine-readable **unproven-stage-name diagnostic** (compare against
  a documented proven catalog fixture or optional catalog input; list names,
  material/GMT counts, and samples) and make full-closure unresolved active
  textures/stage risks visible in the audit summary/report and CLI. Decide and
  document whether these are hard problems for the runtime preflight gate;
  at minimum expose them so `audit_package` cannot report clean while a
  referenced GMT has active unresolved textures or unclassified stage names.
- Add regression tests (synthetic package): missing active texture hidden past
  the first 5 GMTs must be caught; inactive/other strings not overcounted;
  shared stock skybox names not misreported as package mesh misses; stage-name
  inventory/unproven detection; all-referenced-GMT traversal.

### 2.4 Rebuild/audit CampoGrande and bounded corpus sweep (truth pass)

- Rebuild CampoGrande from read-only N37 source into a **new dated scratch
  directory** using the fixed converter/resolver (do not mutate the archived
  failed runtime evidence or silently edit the old sandbox package). Record
  pre/post package file hashes, build report, source provenance (including
  every added/mapped texture), stage mapping report, full-closure audit report
  with 0 unresolved active textures, 0 unclassified/unmapped unproven stage
  names (or explicit classified mappings), TRK hash/provenance vs N37 aggregate,
  and tests. This rebuilt package is a candidate for future attempt 2 only;
  do not launch or restage into runtime sandbox until attempt 2 is authorized.
- Run the new full-closure audit read-only across all **26 Formula Truck N37
  track packages** (bounded; if time-budgeted, scan all referenced GMTs or
  record an explicit per-package priority/residual rather than claiming full
  closure). Produce an aggregate report showing which packages share active
  missing textures/unproven stage names; update N37/N40 wording to say the
  historical "0 problems/30-of-30 textures" was a 5-GMT sample result and now
  state full-closure findings truthfully. Do not launch runtime for other
  packages or claim corpus closure from sampling. A follow-up may later rebuild
  other packages; at minimum CampoGrande must be fully closure-clean.

## 3. Acceptance criteria for this offline WU

- **Code/data:** converter/build resolver and/or `track_package_report` audit
  changes are coherent, tested, and path-scoped; no raw game data/binaries added
  to git (runtime/scratch assets stay outside tracked source; source corpora
  remain read-only). Source→target texture/stage provenance is recorded with
  SHA-256/archive/member where a source asset is used; no fabricated assets.
- **CampoGrande candidate package:** fresh rebuild has 0 unresolved active
  textures, 0 unclassified unproven stage-2 names (either proven, explicitly
  mapped via compatibility table, or documented fallback), full-closure audit
  report non-vacuous with counts/samples, package hashes/TRK provenance recorded.
  `validate_materials` / package tests green; targeted tests + quick tier
  (escalate to normal if shared/risky converter/track-audit changes warrant per
  protocol; never auto-full) all green.
- **Evidence/docs:** archive the rebuild/audit/mapping/corpus-sweep reports under
  `../gtr2-project-archive/` (dated conversion/track evidence; sync
  manifest/README and verify hashes), update mission N37/N40/N41 + negative-
  results + formula-truck/runtime-wine topics + matrix/coverage + CHANGES/
  knowledge changelog to G100 ACTIVE (G088–G099 historical); record
  `Guidance G100: ACK/APPLIED` in own board/work-unit evidence. State clearly
  that no runtime launch occurred, FT-R2 remains 1/<=2 consumed with 1 attempt
  frozen, and converted CampoGrande/Formula Truck playability is still UNPROVEN.
- **Stop point:** once offline fix/evidence/docs are committed, release locks
  and stop for Planner review. Do **not** launch FT-R2 attempt 2 in this WU;
  do not touch E1/E5/pit-in/E2/E4/FT-R1/FT-R3 budgets; do not push.

## 4. Operational note for future attempt 2 preflight (not this WU)

Worker recorded that the FT-R2 attempt-1 wrapper used a relative PLR backup
path after `cd`, so its cleanup trap missed the game-saved PLR and the original
had to be restored manually (`6ae42ab9...` verified). Future runtime wrappers
must use an **absolute** backup path and assert original-file restoration after
exit; include that in the attempt-2 preflight checklist. No package/runtime
edits are authorized now.

## 5. Why this approach / next Planner gate

The failure is a high-value early catch: we spent one attempted load and
learned that the N37 "audit clean" result was sample-based and that the
CampoGrande package has both active texture gaps and many unproven GSC shader
templates. Fixing the audit and building a provenance-backed full-closure
campaign is more valuable than a one-material blind patch and directly reduces
future runtime waste across all Formula Truck tracks (and other GSC/Race07
converted tracks with the same audit path). Because only one FT-R2 attempt
remains, the next runtime launch should happen only after Planner independently
reviews the offline diff, regenerated package hashes, full-closure report,
provenance/mapping table, and tests, then publishes the authorization for
attempt 2/<=2 with the full preflight gate (package hashes, fresh HAT cache,
3-line PLR + absolute backup/restore, fixed driver unchanged, RUNTIME lock,
pre-registration, strict pass/fail/classification).
