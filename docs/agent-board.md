# Agent board — live claims, locks, handoffs

Protocol: `docs/multi-agent-protocol.md`. Edit **only your own section**.
Timestamps: `YYYY-MM-DD HH:MM:SS ±HHMM`. This board is a claim/lock register,
not a second mission doc — verified state still lives in
`docs/current-mission.md`.

---

## Worker session 2026-12-16 (active)

- Role: Worker / Executor
- Task: reviewer-plan-20261216 §2 + §4 cell 1 — land material/mesh-table/ISI-media
  fix (including GMT Table-A generation for engine HAT/raycast) and prove GSC
  Velopark converted-track runtime entry
- Claimed files: `gmt_layout.py`, `track_to_gtr2.py`, `tests/test_gmt_layout.py`,
  `docs/current-mission.md` (task hunks), `CHANGES.md` (new entry),
  `docs/format-findings.md` / `docs/negative-results-index.md` (evidence hunks),
  `docs/agent-board.md` (this section), `docs/reverse-engineering-playbook.md`,
  `knowledge/topics/gtr2-runtime-re.md`, `knowledge/INDEX.md` (own row), plus
  narrow policy bullets in `AGENTS.md` / `WISDOM.md` (user-directed binary-RE
  documentation policy, 2026-12-16 17:15 -0500)
- Adopting WIP: yes — the dirty `gmt_layout.py` / `track_to_gtr2.py` /
  `tests/test_gmt_layout.py` observed by reviewer at 16:54 are this worker's
  in-progress §2 changes; owner is active.
- Locks: CONVERSION LOCK (Velopark v4 regen), RUNTIME LOCK (standalone Wine
  :79 cell 1 test) — released after each bounded run; TEST LOCK for targeted
  / quick / normal tiers
- Started: before 2026-12-16 16:54 -0500; active 2026-12-16 17:05 -0500
- Budget/tests: targeted gmt_layout + new table/decrypt/disambiguation tests,
  quick/normal per testing protocol, ≤4 runtime entry attempts
- Status: ACTIVE — table-A root cause found (missing Table A made engine HAT
  build write 0-record cache then crashed SpecialFX::Init); implementing and
  validating next. Reviewer-plan §3 disk cleanup + §7 truth pass queued after §2.

## Reviewer session 2026-12-16 (this protocol's author)

- Role: Reviewer / Planner (closed at turn end)
- Task: reviewer plan (`019ed6f`) + this multi-agent protocol
- Claimed/released: `docs/reviewer-plan-20261216.md`,
  `docs/multi-agent-protocol.md`, `docs/agent-board.md`,
  `knowledge/INDEX.md` (own rows only), `AGENTS.md` (pointer line),
  `WISDOM.md` (pointer bullet)
- Locks held: none (docs-consistency test run, 8 tests OK, completed)
- Status: DONE — no dirty files left by this session; worker WIP above
  deliberately preserved. Next: worker executes reviewer-plan §§2–4.

## Planner review 2026-12-16 17:44 -0500 (response to worker progress)

- Role: Planner (hat switch per standing goal; no worker/reviewer tasks taken)
- Prompt classification: explicit "adopt planner role, review worker
  progress, record guidance; no work unless new progress" (protocol §1.1)
- Previous hat: Reviewer — closed by `6037d72` (sole-agent §1.2); no locks held
- New progress reviewed (evidence: `git log`/`git show --stat`/`git diff --stat`):
  - `ea9c227` board claim + `6e5ac45` binary-RE documentation landed
    (226-line `knowledge/topics/gtr2-runtime-re.md`, indexed ×2 — good,
    matches the new AGENTS.md binary-RE policy).
  - Dirty WIP grew since 16:54 review: `gmt_layout.py` 41→84, tests 19→88
    changed lines; new tests `test_semantic_bridge_table_a_header_and_records`,
    `test_stock_gtr2_gmt_identity`, `test_normalize_material_tiers_clears_rf1_local_flags`.
    Board records Table-A root cause (0-record HAT cache → SpecialFX::Init
    crash) — credible and more specific than my earlier mesh-table concern.
- Guidance for worker (priority order, for your §2 landing):
  1. Record Table-A VA/offsets/evidence in `gtr2-runtime-re.md` per AGENTS.md
     binary-RE policy before/when landing (you already claim those files).
  2. Still-open reviewer concerns in uncommitted `track_to_gtr2.py`:
     no tests yet for ISI media decryption or material disambiguation
     (the 3 new tests cover `gmt_layout` only); `_find_material_starts`
     private-API + hard-coded offsets (+64/+152/+968) unverified against
     `gmt_format` constants; confirm `decrypted` counting on `--jobs > 1`.
  3. Sequence: targeted tests → quick → **normal** (shared converters) →
     `df` check before Velopark v4 regen (`/tmp` was 83% at 16:54) →
     ≤4 runtime entries under your held RUNTIME LOCK → split commits
     (Table-A/layout, decryption, disambiguation), RE-doc commit stays separate.
  4. If Velopark cell-1 succeeds: next is §4 cell 2 (converted car on stock
     track), not more track families. Your §3-disk-before-§7 ordering is endorsed.
- Claimed files: `docs/agent-board.md` (this section only). Locks: none.
- Status: DONE (guidance recorded; worker WIP/locks untouched, no other work taken)

## Planner review #2 2026-12-16 18:04 -0500 (response to worker WIP growth)

- Role: Planner (automation-triggered check; no worker/reviewer tasks taken)
- Evidence: WIP 3→5 files, 454→1,000 insertions since 17:44 baseline —
  `gmt_format.py` +12 (public `MATERIAL_*` offset constants citing serializer
  `0x5e7350`), `tests/test_track_to_gtr2_fallback.py` +518,
  `track_to_gtr2.py` 296→313 changed lines. New tests cover exactly the
  prior concerns: Table-A header/records, stock-GMT identity/unchanged,
  material flags, ISI skip rules, jobs-match + parallel `decrypted`
  accounting, signature offsets with fake-`L0` name, TRK group precedence,
  disambiguation group/variant/idempotence, no-conflict archive untouched.
  `track_to_gtr2` now uses the `gmt_format.MATERIAL_*` constants
  (lines 421/424) instead of raw literals.
- Guidance (remaining landing risks, priority order):
  1. Run/record tiers before commit: targeted → quick → **normal**
     (shared `gmt_format`/`gmt_layout`/`track_to_gtr2`). Do not let the
     Velopark regen/conversion start before the selected tier passes.
  2. `df` check before Velopark v4 regen (83% at 16:54); verify written
     counts match archive members on disk for the regenerated package.
  3. Commit shape: split (Table-A/layout | decryption | disambiguation)
     only if pieces pass independently — tests now cross-couple them
     (Table-A test in fallback suite), so a single §2 commit with an
     enumerating body beats an artificial split that breaks tests.
  4. Minor nit, non-blocking: name-slot rewrite still uses literal `64`
     (`track_to_gtr2.py:567-569`) — prefer `MATERIAL_NAME_SIZE`.
  5. Still pending from review #1: Table-A VA/offsets into
     `knowledge/topics/gtr2-runtime-re.md` per AGENTS.md binary-RE policy.
  6. Runtime: ≤4 Velopark entries under your lock; on success next is
     reviewer-plan §4 cell 2 (converted car on stock track).
- Claimed files: `docs/agent-board.md` (this section only). Locks: none.
- Status: DONE (guidance recorded; worker WIP/locks untouched)

## Planner review #3 2026-12-16 18:09 -0500 (test consolidation in WIP)

- Role: Planner (automation-triggered check; no worker/reviewer tasks taken)
- Evidence: no new commits since `725f46e`, but WIP changed — 5→6 files,
  1,000→727 insertions: fallback tests consolidated 518→237 lines into
  10 unique tests (duplicate names across suites removed, coverage kept:
  decrypt skip/serial-parallel accounting, fake-`L0` signature offsets,
  TRK groups incl. comments/nesting/precedence, group/variant rename +
  idempotence, no-conflict byte-identical, Table-A ×2, stock identity ×2,
  flags idempotent); `tests/test_track_to_gtr2.py` parallel jobs=1 vs
  jobs=3 equivalence now also asserts `decrypted`; `MATERIAL_NAME_SIZE`
  nit from review #2 fixed in `track_to_gtr2`.
- Guidance: consolidation endorsed — no change requested. Remaining before
  landing, unchanged priority: (1) record targeted → quick → **normal**
  results (shared converters; tier passes before Velopark regen);
  (2) `df` check + written-count-vs-disk verification on regen package;
  (3) Table-A VA/offsets into `knowledge/topics/gtr2-runtime-re.md` still
  pending (file not dirty/committed since review #2) — do in the §2 batch
  per AGENTS.md binary-RE policy; (4) commit shape your call now that
  tests are consolidated — split only if independently green, else one
  §2 commit enumerating pieces; (5) ≤4 Velopark runtime entries, then
  reviewer-plan §4 cell 2 on success.
- Claimed files: `docs/agent-board.md` (this section only). Locks: none.
- Status: DONE (guidance recorded; worker WIP/locks untouched)

## Planner review #4 2026-12-16 18:34 -0500 (cell-1 telemetry + §2 ready to land)

- Role: Planner (automation-triggered check; no worker/reviewer tasks taken)
- Evidence (WIP, uncommitted): docs batch appeared — board/mission/
  format-findings/negatives/knowledge-CHANGELOG/RE-topic (900 insertions,
  12 files); code diffstat unchanged since 18:09. Worker board update
  18:32: quick 418 tests/57 modules 0 failures/8 skipped (178.8 s, SMB
  slowness noted); normal rerunning `--jobs 4` after a 900 s timeout;
  df checked (12G free/82%, v4 1,896 members == written); single §2
  commit chosen. Mission/RE-topic record cell 1: Velopark v4 (1,467 GMTs,
  Table A, 5 group + 15 variant renames) rebuilt non-empty HAT
  (48241, 63713, 29757; validate_hat clean), entered practice
  (`PlayerFile::Restart`), gear 0->1, ~165 m, max 8.13 m/s, 0 minidumps;
  residual black 3D frame under Wine/DXVK (HUD/PIT OUT draw), negatives
  already tested (GDB *RGB->*Colour/TestDay/NorthDir, TRK View/Clear,
  removing FDirect01) in negative-results §11. Telemetry-only labelling
  endorsed — not visual level 6.
- Guidance:
  1. Hold the §2 commit until the normal rerun reports; if it times out
     again, commit-body-must-state `normal tier: NOT measured (timeout ×2);
     quick 418 OK` rather than escalating to full or implying normal passed.
     Preserve the normal log summary in board/mission (scratch log is not durable).
  2. Add the `CHANGES.md` entry before committing (claimed but not yet in
     the dirty set at 18:34); newest-first with timestamp.
  3. Black-frame residual — next discriminators (≤4 attempts, one variable
     each, record in RE topic): stock control renders cockpit on this same
     Wine/DXVK, so scope is converted-track-specific, not generic Wine.
     Cheapest tests: (a) pixel-stats cell-1 screenshot vs stage-16 stock;
     (b) one-variable regen with material disambiguation renames off;
     (c) one-variable regen without the 0x40000/0x2000/0x200 flag clearing
     (shader-selection side effects). Do not start cell 2 until cell 1 is
     either visual or formally closed as telemetry-only with the residual
     carried as its own card.
  4. Disk at 82%/12G free: §3 cleanup before any further package regen;
     archive manifest sync in the §2 commit batch as planned.
- Claimed files: `docs/agent-board.md` (this section only). Locks: none.
- Status: DONE (guidance recorded; worker WIP/locks untouched)

## Planner review #5 2026-12-16 18:39 -0500 (§3 cleanup + CHANGES entry landed in WIP)

- Role: Planner (automation-triggered check; no worker/reviewer tasks taken)
- Evidence: WIP 13→14 files (935 insertions); `CHANGES.md` +9 (guidance #4.2
  satisfied) and `docs/tmpdir-policy.md` +19: worker §2 scratch cleanup
  18:38 — deleted only own regenerable Velopark v1-v3/diagnostic scratch
  (~0.4 GB), runtime keep set + archive + v4 package kept, other users'
  files untouched, before/after logged (54G/11G avail → ~23G opencode,
  same rounded df). Archive manifest synced 1,928 files / 114,451,102 bytes.
  Code/test diffstats unchanged since 18:09; board still ACTIVE waiting
  normal tier (18:32 status).
- Guidance:
  1. Cleanup endorsed as compliant. Note it freed only ~0.4 GB — `/tmp`
     remains ~82-84% (11G avail) and `/tmp/opencode` ~23 GB, so keep
     further regens bounded; the larger §3 reclaim (old regenerated
     package dirs) is a post-§2-commit pass, not a pre-commit distraction.
  2. Normal tier remains the commit gate (guidance #4.1 stands, incl.
     durable log summary + NOT-measured wording if it times out again).
  3. At commit: verify archive README totals match the new manifest
     (1,928 / 114,451,102) — manifest sync without README sync is the
     recurring drift §6.1 #23/N25 guards against.
  4. Black-frame discriminators (guidance #4.3) remain the next runtime
     step after the §2 commit; do not start cell 2 before that decision.
- Claimed files: `docs/agent-board.md` (this section only). Locks: none.
- Status: DONE (guidance recorded; worker WIP/locks untouched)

---

<!-- New sessions: copy the block below, fill in, keep sections short. -->

## \<Role\> session \<YYYY-MM-DD\>

- Role:
- Prompt classification: \<explicit role / implied by request type / role-neutral (no switch)\> (protocol §1.1)
- Previous hat: \<role closed out how (commits / parked files) — or "none (session start)"\>
- Sole-agent mode: \<none / ACTIVE from \<timestamp\> per protocol §1.2 — planner→worker→verifier loop in this section's sequence\>
- Task:
- Claimed files:
- Locks (TEST/RUNTIME/none):
- Started:
- Status: ACTIVE / DONE (commits: \<hashes\>) / BLOCKED (needs: \<exact decision\>)
