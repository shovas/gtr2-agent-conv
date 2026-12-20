# AGENTS.md

## Scope
ISIMotor-lineage games (rFactor, Race 07, GSC, BMW M3 Challenge, Automobilista,
etc.) → **GTR2** conversion scripts. Agent-driven research project (`README.md`);
keep tooling lightweight and document additions here.

## Multi-agent protocol (mandatory — read first, every session)
**MACP** means the **Multi-Agent Cooperation Protocol** (`docs/multi-agent-protocol.md`).
**Before any task, read `docs/multi-agent-protocol.md`,
`docs/planner-guidance/README.md` (and any ACTIVE guidance applicable to your
scope), and claim your entry on the primary worktree’s `docs/agent-board.json` via
`python3 macp_board.py status` then `python3 macp_board.py update`
(the helper takes the shared MACP lock, §3).** Read-only scheduled no-ops skip the entry
(§2). Push coordination defers the entry until the window closes (§7). Multiple agents may
work in this tree concurrently. The **Planner** is the Strategic Research and
Planning Agent (§3.2), an independent strategist, researcher, architect and
scientific advisor. Leave implementation to Workers. Publish guidance only
when it can materially improve Worker decisions. Keep completion-gated
review verdicts (§3.1) separate from forward technical guidance (§§3.2–3.3).
Write guidance only as complete versioned files
under `docs/planner-guidance/`. Publish file and index atomically (§3.3).
Board status derives active guidance from the committed index.
Verify Worker acknowledgements/deviations and mark guidance `CONSUMED`/
`SUPERSEDED`/`WITHDRAWN`. **Workers** read the guidance index at every work
turn/work-unit boundary, record `ACK`/`APPLIED`/`DEVIATION` with evidence
in their own board/work-unit record, and retain independent judgment (newer
evidence, user directives, budgets, and locks outrank guidance).
For every user prompt (explicit or implicit) you must classify the implied
role hat — planner/reviewer/worker/verifier/integrator/specialist (§§1.1–1.2
of the protocol; §1.2: the sole-agent execution loop applies only to
assignments that include implementation) — close out the previous hat,
declare the new one, and only then act. One writer per file; dirty files you
did not make are another agent's WIP (never stash/revert/commit them);
commit explicit owned paths under the §3 lock (§5). Runtime attempt budgets
are retired per user directive (2026-12-20, G115): no hard E1/E5/debugger/pit-in/FT-R2 cap; continue until out of ideas or genuinely blocked. Runtime launches remain allowed one at a time only, with process caps/nice/ionice and pre-registered success/failure criteria per run. This section is the standing pointer every agent session receives via this file — the protocol itself is the binding detail.

## Current mission
**`docs/current-mission.md` is the authoritative living plan — read it before starting
any task, choose work from its ordered queues, and update its status/evidence after
every verified change.**
It is the single source for verified state, per-workstream status (WS1–WS15),
blockers with reconsider conditions, documented dead ends (do NOT repeat; see
`docs/negative-results-index.md`), problems to fix, the idea backlog, operating rules,
the historical ordered queue (§10), detailed execution specs/results (§12), and the
**current comprehensive next-steps plan (§13: ordered work-package queue N1–N34,
original detailed cards in §13.2, investigation-adjusted remaining work for N1–N23 in
§13.4.1, supplemental detailed cards N24–N34 in §13.4.2, executable sprints in
§13.4.3, guards/no-go list in §13.4.4, and concrete drift fix list in §6.1). Start a
session by reading the `docs/current-mission.md` header/status, §13.4 (current
remaining work/order) and the relevant card(s) before choosing; never rely on stale
summaries or earlier cards where §13.4 gives updated remaining work.**
Current focus (2026-12-19 17:50:00 -0500): G111 (N32 SCGT AIW authoring feasibility) executed as offline probe: no AIW editor tool available in reference/PATH, so authoring workflow not reproducible here (report archived); awaiting Planner/user decision (provide approved editor path or close old-schema AIW synthesis as blocked). Otherwise pick next bounded unblocked conversion card from `docs/current-mission.md` §13.4 (do not duplicate backlog status here). Mission cards remain authoritative; recently completed/classified examples include N2/N3/N5–N9/N10–N12/N14–N16/N24/N25/N28–N31/N33/N34, while N13 is partial (G110 not promoted), N32 is partial/blocked on AIW semantics, N17/N18 runtime acceptance is user/runtime-gated, and N22/N26 have user-deletion staging residuals. Runtime acceptance (§13 N17–N18) is a Wine-viable user-mode task set, not a proven native-Windows requirement. Use the layered probe-validated runtime path (`docs/windows-dependency-classification.md`, `docs/wine-runtime-bootstrap.md`, `wine_runtime_probe.py`; the older UMU-Proton recipe in `docs/gtr2-runtime-setup.md` is preserved but its GDI fault is configuration-specific). The old prohibition on "plain Wine" applies only to the Vulkan-disabled `~/wine` 11.21 build, not to independently built Wine runtimes. Keep process caps, nice/ionice, no-op debugger and `docs/resource-limits.md` guards.

## Git tracking
Automatically Git commit each successful, verified, logically coherent change using your best judgment. Use concise, descriptive commit messages. Exclude unrelated changes, temporary artifacts, and secrets. No user approval is required for commits. **End every turn with the working tree committed**: if verification for a change is still running or the change is known-broken, say so explicitly and commit immediately once the result is in - never leave a verified change uncommitted across turns. **Never `git push` automatically. Never `git push` based on an earlier/previous push approval — each push requires a fresh explicit user prompt in the current conversation for the exact current HEAD/range.** A push approval is consumed by a failed check or any later change (fixes, scrubs, rewrites, new commits): after remediation, report readiness and wait for a new prompt. Instructions to fix/scrub/rewrite/commit never authorize a push by themselves. Commits may be automatic; pushes are not. **Git push protocol:** on an explicit user request to push or "run git push protocol" (for that request only, and only while HEAD/range still match that prompt), run `python3 pre_push_check.py` first; only `git push` if it passes. Do not push on check failures, and do not push later fixes under an old prompt. On success, **always report the check result, number of commits pushed** (state `0` explicitly when everything was already up-to-date), **ref range, and remote/branch.**

## Commands
- **Before any test run read `docs/testing-protocol.md`** (tiers, sampling, budgets).
- **Before launching long, parallel or Wine runs, check limits** (`ulimit -a`, `df -h`) - see `docs/resource-limits.md`; bound workers instead of raising limits.
- Tests: `python3 run_tests.py --mode quick|normal|full` (default normal;
  `--list`, `--coverage` optional). Plain suite: `python3 -m unittest discover -s tests -v`.
- Pre-push: `python3 pre_push_check.py` must pass (allowlists `shovas` + noreply email).
- Coordination: `macp_board.py` (status, validate, revision-checked update,
  preview by default, `--apply` commits the primary JSON board only;
  `summary`, `pending`, `doctor` are pinned read-only views).
- Tools: `mas_tool.py`, `isi_crypt.py`, `isi_gm_crypt.py`, `gsc_exe_tool.py`,
  `jca_crypt.py`, `gmt_tool.py`/`gmt_format.py`, `gmt_layout.py`/`gmt_semantic.py`,
  `mts_format.py`, `race_gmt.py`, `phs_tool.py`, `vehicle_to_gtr2.py` (shared facade),
  `source_vfs.py` (loose/overlay/embedded source resolver), `config_archive.py` (RAR config-archive overlay extraction),
  `vehicle_batch.py` (resumable vehicle batch), `vehicle_package_report.py`
  (semantic car-package audit), `audio_ui_inventory.py` (audio/UI source scan),
  `scgt_vehicle.py` (SCGT `VEHICLE.MAS` parser/pairing), `scgt_car_to_gtr2.py` (SCGT `.VEH`/CDB car package), `scgt_scene.py` (SCGT Scene.mas layout configs),
  `install_tree.py` (offline GameData car/track/talent assembler + combined tree audit),
  `vehicle_metadata_report.py` (car class/driver/talent .rcd audit+install),
  `vehicle_source_gap_report.py` (per-family vehicle config source-gap taxonomy),
  `physics_compat_report.py` (source-vs-GTR2 physics compatibility scan),
  `track_reject_triage.py` (bounded failed track mesh class triage),
  `track_coverage_report.py` (archived track report aggregation),
  `track_metadata_delta_report.py` (source-vs-converted track AIW/GDB/TRK/HAT delta),
  `track_source_gap_report.py` (loose track layout config availability audit),
  `media_gap_report.py` (bounded media extension gap inventory),
  `carryover_to_gtr2.py` (byte-preserving archive carryover),
  `rf1_to_gtr2.py`/`gtl_to_gtr2.py`/`raceroom_to_gtr2.py`,
  `track_to_gtr2.py`/`raceroom_track_to_gtr2.py`/`rar_track_to_gtr2.py` (track packages),
  `text_convert.py`, `simbin_text_tool.py`, `simbin_events_tool.py`,
  `ghost_align.py`, `gzip_simbin_tool.py`, `fxm_tool.py`, `media_tool.py`,
  `anm_format.py`, `vrl_to_gmt.py`, `gtr1_to_gmt.py`, `batch_convert.py`,
  `validate_conversion.py`, `corpus_diff.py`, `validate_materials.py`,
  `conversion_status.py`, `runtime_sandbox.py` (offline overlay helper; root
  `Config.ini` and `UserData` tree copied/materialized real and mutable
  symlinks rejected — use full-copy sandbox for client/GTR2Config),
  `tools/gtr2_wine_env.py` (read-only Wine environment check/print-env/
  `--list-required`/dry-run helper; never launches games), `tmp_paths.py` (central scratch
  root/random output helpers), `hat_safety.py` (HAT leaf-triangle safety metrics),
  `archive_manifest_sync.py` (sync archive MANIFEST/README counts). Usage:
  `FEATURES.md`.

## Key locations
All `../` game installs are **read-only references**: never copy game data,
binaries, or third-party code into this repo. Verification uses an isolated
sandbox; for GTR2/GTR2Config under Wine start with the canonical
`docs/gtr2-wine-runtime-quickstart.md` (full-copy scratch sandbox; never symlink
a client tree) and run `python3 tools/gtr2_wine_env.py --check` for read-only
environment checks. Historical guides (`docs/wine-runtime-guide.md`,
`docs/gtr2-runtime-setup.md`) are not current defaults; `runtime_sandbox.py` is
an offline overlay helper whose mutable `Config.ini` and `UserData` tree are
real copies (assertion covers `UserData` recursively) but it still symlinks
other untouched files.
- Reference corpora live as siblings of `project/` or under `../isimotor/`;
  `corpus_paths.CORPUS_ROOT` resolves both. Never symlink or copy game data to
  bridge layouts. Scratch runtime sandboxes: check disk space, copy the whole
  source folder into `${TMPDIR:-/tmp}/named scratch` (never assemble via
  symlinks), keep read-only sources untouched.
- Quick per-folder index: `docs/corpus-reference.md`.
- Per-folder facts, counts, licensing and reuse caveats: `knowledge/SOURCES.md`.
- Read `../rfactortools/` before implementing conversions (reference API);
  `../GTR2Steam/` is the target-format reference; `../RF1Vanilla/`,
  `../GTLSteam/`, `../Race07Complete/` are primary sources.
- `../legacy/` and `../old-tmp-files/` are prior-attempt scratch (dead paths,
  missing imports): reference only; do not copy outputs back into git.
- **Scratch root = standard `TMPDIR`**: use `${TMPDIR:-/tmp}` (the `TMPDIR`
  environment variable when set and non-empty, otherwise `/tmp`; in Python
  `os.environ.get("TMPDIR") or "/tmp"`). Prefer `${TMPDIR:-/tmp}/opencode` for
  scratch; never hard-code `$HOME/tmp`. This root is disposable scratch with a
  **soft limit of 32 GB** and a **hard limit of 64 GB**. When you reach the
  soft limit, begin reviewing `${TMPDIR:-/tmp}` for what can be safely deleted
  and what should be moved to a more permanent directory (very small files to
  the repo, other assets to the project's `../` directory). When you reach the
  hard limit, **stop everything and review `${TMPDIR:-/tmp}` immediately** for
  what can be safely deleted and what should be moved to a more permanent
  directory (same clean-out policy as the soft limit); never exceed the 64 GB
  hard limit. **Respect the TMPDIR filesystem maximum size** (currently 64 GB):
  monitor free space with `df -h "${TMPDIR:-/tmp}"` before and during large
  writes, and clean up your own unneeded files/folders as you go and when space
  begins to run low (leave headroom for other users/system; never delete files
  you do not own). **Handle running out of space gracefully** (stop writes,
  preserve small reports/evidence, clean your own scratch, retry bounded only
  after space is free; avoid corrupting existing outputs). Assume
  `${TMPDIR:-/tmp}` is **shared with other users**: use secure random names via
  `mktemp` (e.g. `mktemp -d -p "${TMPDIR:-/tmp}" name.XXXXXX`) or Python
  `tempfile` for new scratch files/folders, never predictable names.
  **Thoroughly document every soft/hard-limit cleanup** (trigger,
  date/time, before/after scratch-root and `/home` usage, reviewed/verified
  keeps, what was deleted or moved and where, commands, and outcome) so we can
  always remember what happened when, recording it in `docs/tmpdir-policy.md`
  and, for full cleanup passes, a dated `docs/tmp-cleanup-*.md` retrospective.
  Preserve the restored runtime assets in `${TMPDIR:-/tmp}/opencode/` (moved
  to `/tmp/opencode/` on 2026-12-15 and pinned there; `TMPDIR` currently unset
  so the fallback is `/tmp`; note `/tmp` is subject to systemd-tmpfiles 10-day
  cleanup, so keep a durable backup outside `/tmp` for long-term preservation)
  and the project evidence/tool archive `../gtr2-project-archive/` unless the
  user directs otherwise. After 24h grace stage unneeded files into
  `${TMPDIR:-/tmp}/*.deleteme` for the user to review; keep long-term artifacts
  in named `../` folders. See `docs/tmpdir-policy.md` and
  `docs/tmp-cleanup-20261214.md`.

## Documentation
Maintain accurate, concise, user-oriented Markdown; document verified reality
(implemented / experimental / partial / unsupported / planned), keep claims
consistent across files, preserve history, append changelog entries newest-first
with `YYYY-MM-DD HH:MM:SS ±HHMM`; omit housekeeping from the changelog unless
user-meaningful. Documentation accuracy completes a task.
- `CHANGES.md`: release-note-ready user-visible changes.
- `FEATURES.md`: brief user-facing value; no implementation detail.
- `CAPABILITIES.md`: technical scope, limits, prerequisites.
- `DEPENDENCIES.md`: external tools/versions/install/config, required vs optional.
- `docs/format-findings.md`: verified format/RE findings (check first for similar
  formats). Also: `docs/open-issues-research.md` (log), `docs/reverse-engineering-playbook.md`
  (techniques), `docs/negative-results-index.md` (negatives), `docs/gtr2-wine-runtime-quickstart.md`
  + `docs/wine-runtime-bootstrap.md` + `knowledge/topics/runtime-wine.md` (current
  runtime setup/build/evidence; historical `docs/runtime-validation.md`,
  `docs/wine-runtime-guide.md`, `docs/gtr2-runtime-setup.md`), `docs/testing-protocol.md` (tests).
- **Binary debugging/RE/disassembly must be documented thoroughly and durably.**
  Every EXE/DLL/binary debugging, disassembly, or reverse-engineering finding is
  cumulative project knowledge: record target identity/version/hash, loaded-base
  / ASLR caveat, exact file offsets and PE VA/RVAs, tools/method, function
  addresses, field maps/call chains, experiments and controls, negative results,
  confidence and open questions in an indexed `knowledge/topics/` topic (e.g.
  `knowledge/topics/gtr2-runtime-re.md`) and keep `docs/format-findings.md`,
  `docs/negative-results-index.md`, and `docs/reverse-engineering-playbook.md`
  consistent. Never leave binary knowledge only in scratch scripts, logs, or chat.

## Reference knowledge
Persistent memory in `knowledge/`: `INDEX.md` (topic/keyword discovery),
`SUMMARY.md` (retired pointer; live verified state is `docs/current-mission.md`), `SOURCES.md` (source inventory), `topics/`
(details + exact source locations), `CHANGELOG.md`.
`WISDOM.md` (repo root) holds durable agent-level principles, preferences,
best practices, and aspirations; consult it alongside these instructions and
update it when prompts or verified experience yield durable guidance.
**Multi-agent work** is mandated at the top of this file; the binding detail
is `docs/multi-agent-protocol.md` + `docs/agent-board.json`.
**Every new doc/topic must be indexed or it is effectively invisible.** When you add
a nested document (a new `knowledge/topics/*.md`, or a `docs/*.md` guide that future
work depends on), also update `knowledge/INDEX.md` in the same change: add a topic row
(keywords/aliases, use-for, relative link) and, if it answers a recurring question, a
quick-navigation line. Prefer linking from an existing row over duplicating content,
keep the index ≤16 KiB (soft limit: warn only, never drop detail to hit it), and make
links relative to the index file.
At the start of substantive tasks consult `knowledge/INDEX.md`, identify direct
and adjacent topics, read topic docs, then original sources for authoritative
detail — never rely solely on summaries when originals exist. Use targeted
search/partial reads; record new findings, stale claims, and exact retrieval
context (paths, sections, symbols, offsets). Distinguish source facts from
interpretation and experiments; report actual examination depth. Keep AGENTS.md
≤12 KiB and indexes ≤16 KiB as **soft limits** (warn only — never drop detail to
hit them); split detail into `topics/`.

## Research and working method
Own problems autonomously from investigation to verified result. Decompose into
testable parts; form competing hypotheses and discriminating experiments.
Research existing solutions (web, GitHub, docs, open source, papers, Linux tools)
and use scripts/instrumentation; encode successful reasoning as reusable executable
logic. Verify with tests, measurements and independent evidence; distinguish facts,
inferences, unknowns. Persist until verified or genuinely blocked, then report exact
blockers. Use bounded adaptive search (bisection/bracketed optimization, ~1%
tolerance), record bounds and best result. Prefer simple, robust, maintainable
solutions. Before starting a workstream: establish its project-wide benefit (how many
simulators, how much unsupported content becomes convertible), consider competing
approaches and success criteria, set a bounded budget (quick → normal → full), and
document scope, blockers and done-when criteria.

## Testing
Recurring automation supports `--mode quick|normal|full` (default normal),
independently runnable and nested without duplicate execution:
- Tiers, budgets and current counts: `docs/testing-protocol.md`.
- Full unrestricted: linear exhaustive sweep/stress; **explicit prompt required**,
  never hooks/commits/pre-push/fallback/generic test requests.
Budgets include setup. Risk-based selection: run **quick first, always** for
scoped changes; escalate to **normal** for shared/risky code; run **full** only
on explicit request or for unusually broad changes. Never auto-escalate. Finish
the selected tier before running any refresh, generation or conversion script —
tests are the evidence those scripts will behave — and never run them
concurrently. Report mode, duration, tests run/skipped, failures and coverage;
distinguish passing from untested. Test design rules (sampling, invariants,
regressions, caching, concurrency bounds) are in `docs/testing-protocol.md`; on
budget limits report uncertainty instead of escalating.

## Full Simulator Inventory
Project scope: convert content from **every isiMotor-lineage racing simulator**
into functional GTR2 content. The full declared list lives in
`knowledge/topics/simulator-inventory.md` (indexed); reconcile it against the
corpora under `../isimotor/` and report coverage in `docs/conversion-matrix.md`.

## Workstream Status
Live status and the active detailed task plan are `docs/current-mission.md`
(§2 verified state, §3 workstreams, §10 queue, §12 execution records, §13
comprehensive next-steps plan with §13.4 investigation-adjusted plan/task cards
N24–N34) and `docs/conversion-matrix.md`. The 2026-12-12 snapshot that used to live here
is preserved verbatim in `knowledge/topics/workstream-status.md` (indexed).

## Simulator Conversion Matrix
See `docs/full-conversion-plan.md` for the per-sim conversion task lists, and `knowledge/SOURCES.md` for the complete corpus inventory. The matrix covers every conversion dimension across all known simulators:

0. Uninvestigated.
1. Inventoried and understood.
2. Source assets readable.
3. Target-compatible assets producible.
4. Complete dependency-resolved content generated.
5. Structurally and semantically validated.
6. Successfully loaded in the GTR2 client.
7. Playable and runtime-validated.
8. Fidelity, reliability, and broad corpus coverage verified.

Track maturity separately for cars, tracks, and other applicable content categories.

Report actual coverage against independently discovered source inventory counts, not just the subset currently recognized by a converter.

Never equate format decoding, passing unit tests, successful archive generation, or a successful isolated loading experiment with complete simulator conversion support.

## Working method — Prevent Tunnel Vision
Periodically reconsider when repeated experiments stop improving, a problem
becomes narrow or speculative, work centers on one vehicle/track/file/crash/offset,
tooling grows without conversion gains, or other simulators stay untouched despite
available infrastructure - then consult the knowledge base, reassess, and decide
whether continuing is the most valuable use of resources.

If progress stalls, preserve the findings, record a reproducible experiment and the exact blocker, and pivot to another productive workstream.

A local blocker is not a project-wide blocker.

Do not repeatedly rediscover documented knowledge or repeat failed experiments without materially new evidence.

## Execution roadmap
1. **Tier selection**: quick first, always; normal for shared/risky code; full only on an explicit prompt. Never auto-escalate. Counts and budgets: `docs/testing-protocol.md`.
2. **Prefer shipping a small, verified converter improvement** over another series of failed experiments.
3. **Commit one coherent change at a time** (end every turn committed per protocol, concise messages).
4. **Never `git push` without a fresh explicit prompt** + `python3 pre_push_check.py` passing.

The project is substantially complete only when every identified applicable simulator has been systematically addressed, conversion coverage has been measured against its available corpus, and all remaining limitations are explicitly justified with evidence.

Always maintain awareness of the entire project. Individual investigations serve the mission; they must never replace it.
