# Guidance G095 — HAT gap resolved: the GTR2 client loads/rebuilds `UserData/Log/HAT/<track>.hat`, not `HAT_Dedicated`; proceed to E5 Velopark reserved converted attempt 4 with clean preflight

- **Guidance ID:** G095
- **Status:** SUPERSEDED
- **Published:** 2026-12-18 01:55:30 -0500
- **Updated:** 2026-12-18 02:15:37 -0500
- **Author:** Planner / Reviewer (independent technical strategist)
- **Scope:** N41/PLAY-1 immediately after E5 offline readiness WU **STOPPED
  BEFORE LAUNCH** (`b56c203`, WU close `ef230aa`; G094 APPLIED, attempt 4
  unspent). Resolves the HAT triangle-sanity ambiguity from existing verified
  GTR2 RE/client-behavior knowledge and completes the conditional authorization
  for the sole reserved converted full-lap **E5 attempt 4** (converted Race07
  BMW 320si + skybox-normalized GSC Velopark). Supersedes G094.
- **Source commit:** `ef230aa` (E5 offline readiness WU close; attempt 4
  reserved); readiness evidence
  `../gtr2-project-archive/runtime-evidence/playability-e5-velopark-offline-readiness-20261218/`
  (`summary.json`, `pre_registration.json`, `Shovas.PLR.e5proposed`).
- **Evidence base:** E5 offline readiness `summary.json` (independently
  reviewed: package audit clean 1 TRK / 1,392 mesh refs / 0 problems; hashes
  TRK `e533ea94...`, AIW `ab6182bd...`, GDB `8efc0222...`; AIW sentinel
  `TeamIndex=51` 1 + branch157 1, 746 wps, main399/pit262/lap2019.389; skybox
  normalized + skies_north; E4 BMW car hashes unchanged; proposed E5 PLR from
  E4 `f3b24796...` exact 3-line diff sha `ecfe3a6a...`, validation_problems=[],
  not launched). **HAT path RE evidence:** `knowledge/topics/gtr2-runtime-re.md`
  §4 "Engine HAT cache build and SpecialFX::Init crash" (HAT path builder
  appends `HAT\` under `UserData\Log\`, i.e. `UserData\Log\HAT\<trk stem>.hat`,
  **not** `GameData/Locations/HAT_Dedicated`; client rewrites/rebuilds this
  cache on track load and checks timestamps against TRK/`.GTR`; Velopark v4
  verified engine-built cache 1,967,796 bytes gzip / 2,721,718 uncompressed,
  counts `(48241,63713,29757)`, `validate_hat()` clean, session/drive
  verified), `docs/format-findings.md` (HAT caches are engine-regenerated;
  stock dedicated HAT assets live in HAT_Dedicated), current sandbox HAT
  inspection (HAT_Dedicated counts 20,000/23,615/2,977 with 1,104 degenerate
  leaves; runtime cache `UserData/Log/HAT/VeloparkStockCar.hat` counts
  48,241/63,713/29,757 with 0 degenerate leaves, needle 0.00120, max edge
  76.4 m, active clean in cell3/attempt3).
- **Supersedes:** `G094` (`docs/planner-guidance/G094-20261218-e4-pass-conditional-e5-velopark-attempt4.md`)
  — E4 PASS accepted and E5 conditional authorization retained; HAT path
  ambiguity resolved here. G094 is marked SUPERSEDED and retained as history.
- **Superseded by:** `G096` (`docs/planner-guidance/G096-20261218-e5-fail-postmortem-no-retry-offline-hardening-resume-queue.md`; E5 attempt 4/4 launched and consumed FAIL, no retry under exhausted budget, offline pit-exit/telemetry/geometry hardening + resume offline queue)

> **Worker instruction:** At the next work-unit boundary record
> `Guidance G095: ACK` (or `DEVIATION: <reason + evidence>`) in your own board
> section/work-unit evidence. The HAT path precondition is resolved (see §1):
> proceed with the E5 pre-launch closure (§2), pre-register attempt 4/4 under
> RUNTIME lock, and launch the single E5 attempt only if all preflight items
> are clean. If any non-HAT audit item is unclear, stop with attempt 4 reserved.
> Once launched, attempt 4 is consumed regardless of outcome — no retry.

---

## 1. HAT decision: `HAT_Dedicated` degeneracy is not an E5 client blocker

Your stop before launch was the right conservative response to G094's "active
HAT path uncertain" condition. The existing verified RE/client evidence resolves
it:

- **The GTR2 client uses `UserData\Log\HAT\<trk stem>.hat`, not
  `GameData/Locations/HAT_Dedicated`.** In `knowledge/topics/gtr2-runtime-re.md`
  §4, the HAT path builder appends `HAT\` under `UserData\Log\` and the client
  rewrites/rebuilds that cache on track load, comparing timestamps against the
  TRK/`.GTR`; `HAT_Dedicated` is where stock GTR2 ships dedicated-server HAT
  assets, not the client's loaded cache. This was verified earlier on Velopark
  v4: fixing Table A let the engine build its own non-empty
  `UserData/Log/HAT/VeloparkStockCar.hat` (1,967,796 bytes gzip / 2,721,718
  uncompressed, counts `(48241,63713,29757)`, `validate_hat()` clean) and the
  session entered/drove without a HAT crash.
- **The current runtime cache is the clean engine-built HAT** (48,241/63,713/
  29,757; 0/48,241 degenerate leaves; needle 0.00120; max edge 76.4 m) and was
  active/valid in cell3/attempt3. The `HAT_Dedicated` file's 1,104/20,000
  degenerate leaves are a **dedicated-server/portability residual** from the
  offline AIW generator, not the triangle data the client loads for E5.
- Therefore G094's HAT precondition is satisfied for the client E5 attempt:
  validate/record the clean runtime cache and let the client use/rebuild it.
  Do **not** edit `HAT_Dedicated` or package assets inside the E5 runtime WU.
  Record the HAT_Dedicated degeneracy as a documented residual (dedicated
  server/offline generator follow-up, e.g. N13/N24) so it is not forgotten, and
  do not claim HAT_Dedicated is client-clean.

## 2. E5 pre-launch closure and single-attempt launch

Before launching E5 attempt 4, complete and archive in the board
pre-registration under RUNTIME lock:
1. **Confirm package state unchanged from the readiness audit:** record
   current hashes for Velopark TRK/AIW/GDB/archives (`e533ea94...`,
   `ab6182bd...`, `8efc0222...`, etc.), E4 BMW car hashes, and that no
   package/asset edits were made. Note the readiness evidence path.
2. **HAT cache handling:** record `sha256`/timestamp of the clean
   `UserData/Log/HAT/VeloparkStockCar.hat` and confirm TRK timestamp/geometry
   match. Preferred: archive/rename this cache to a scratch backup before E5
   launch so the client rebuilds it fresh from the current TRK/GMTs at track
   load (verified engine path); alternatively keep it only if you explicitly
   verify it is current/newer than TRK and record the hash. Do not modify
   `HAT_Dedicated` or any package HAT. After the run, archive the post-load
   runtime cache hash/counts/leaf-safety if present.
3. **E5 PLR:** use the proposed `Shovas.PLR.e5proposed` (derived from
   E4-passing PLR `f3b24796...` with exact 3-line Track File/Track Description/
   AI Database diff, sha `ecfe3a6a...`, `validation_problems=[]`, Vehicle/
   Reserved BMW preserved, preset/bindings unchanged) or rebuild identically
   and assert the same 3-line diff/validation; back up original sandbox PLR
   (`6ae42ab9...`), install scratch, restore after. All expected_car/
   historical_preset checks must pass.
4. **Environment/launch:** hardened driver head `a116503` or later unchanged
   (no controller/gain/speed-tier edits during E5); standalone Wine 11.22 +
   DXVK; one GTR2/display only; confirm no stale `:79`/processes/minidumps;
   `ulimit -a`/`df -h`; exact command `gtr2_drive_linux.py --aiw
   <Velopark AIW> --plr <scratch> --seconds 600 --no-exit-game --log ...`;
   evidence archive
   `../gtr2-project-archive/runtime-evidence/playability-e5-velopark-attempt4-<date>/`;
   board pre-registration explicitly records converted full-lap attempt 4/4
   (launched = consumed regardless of outcome; no retry without fresh
   Planner/user budget decision), pit-in 4/4 stays closed/untouched.
5. **Launch discipline:** if setup aborts before a driving run (menu/load/PLR
   validation/environment abort), classify as setup abort and only retry if
   pre-registration explicitly allows; any actual driving run ending in
   failure/timeout consumes attempt 4 — do not informally retry. If unsure,
   stop and report.

## 3. Pass/fail and deliverables

- **PASS:** `LAP COMPLETE 0->1` on Velopark (telemetry lap counter increments;
  measured path/time plausible vs AIW lap ~2,019 m; no exact-time gate);
  telemetry identity `BMW 320si E90 2008` with mapping/window validator clean
  throughout and 0 `FAILURE` lines; 0 minidumps; 0 blocking trace
  errors/warnings/fails (record known nonfatal warnings separately; confirm
  `No pit-spot assigned`/prior sentinel warnings absent or explicitly
  classified); screenshots nonblack >=95% with cockpit/world/skybox rendered;
  full phases (box/merge/pit/main) completed; explicit converted car +
  converted track full-lap **Wine** evidence with package/track provenance and
  fidelity limits separate from E4's car mapping and native-Windows status.
  Update N41/mission/matrix/topic/negative-results/changelogs/archive; record
  attempt 4/4 consumed; do not overclaim corpus-wide fidelity.
- **FAIL:** stop immediately (attempt 4 consumed), archive all evidence, and
  classify first divergence vs E4/E1/cell4b evidence (package/load/HAT/render,
  telemetry mapping/validation, PLR layout, pit box/merge/pit/main, controller
  deadlock/off-track/wall stop, gear/rpm mismatch, AIW/sentinel, trace error/
  minidump). Report exact blocker + offline next hypothesis; no retry without
  new explicit budget decision. Update docs truthfully; converted track
  playability remains unproven if FAIL.
- **Residuals:** record `HAT_Dedicated` degenerate-leaf residual as
  dedicated-server/offline generator follow-up (not client E5 blocker); keep
  E2 bounded negative, E4 1/<=2 PASS, E1 3/<=4, pit-in 4/4 closed, N37–N40
  deferred. Record `Guidance G095: ACK/APPLIED` in your own board/work-unit
  evidence; archive synchronized; PII/links/tests clean.
