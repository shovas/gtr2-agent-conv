# AGENTS.md

## Scope
ISIMotor-lineage games (rFactor, Race 07, GSC, BMW M3 Challenge, Automobilista,
etc.) → **GTR2** conversion scripts. Agent-driven research project (`README.md`);
keep tooling lightweight and document additions here.

## Current mission
**`docs/current-mission.md` is the authoritative plan — read it before starting any task,
and re-read §12 before choosing what to do next.**
It contains: verified state across all simulator families; detailed per-workstream
status/next steps/done-when/budgets (WS1–WS15); the blocker table with reconsider
conditions; documented dead ends (do NOT repeat — see also
`docs/negative-results-index.md`); problems to fix (stale docs); improvement/new-idea
backlog; operating rules; the acceleration prompt sequence (Step 1→5); the
**ordered task execution queue (§10, work top-down, per-task status)**; and the
**detailed next-steps plan (§12, updated 2026-12-13)** — the execution plan for every
remaining task, starting with correctness/data-integrity work, then the blocked runtime
critical path, offline completion and tooling/docs, with objective, commands, done-when,
budget and evidence locations. Runtime experiments
must use the UMU-Proton+DXVK path in `docs/gtr2-runtime-setup.md` (guarded per
`docs/resource-limits.md`: process cap, nice/ionice, no-op debugger), NOT plain Wine.

## Git tracking
Automatically Git commit each successful, verified, logically coherent change using your best judgment. Use concise, descriptive commit messages. Exclude unrelated changes, temporary artifacts, and secrets. No user approval is required for commits. **Never `git push` automatically. Never `git push` based on an earlier/previous push approval — each push requires a fresh explicit user prompt in the current conversation for the exact current HEAD/range.** A push approval is consumed by a failed check or by any later change (fixes, scrubs, history rewrites, new commits): after remediation, report the new ready state and wait for a new explicit push prompt. Instructions to fix/scrub/rewrite/commit never authorize a push by themselves. Commits may be automatic; pushes are not. **Git push protocol:** on an explicit user request to push or "run git push protocol" (for that request only, and only while HEAD/range still match that prompt), run `python3 pre_push_check.py` first; only `git push` if it passes. Do not push on check failures, and do not push later fixes under an old prompt. On success, report the check result, number of commits pushed, ref range, and remote/branch.

## Commands
- **Before any test run read `docs/testing-protocol.md`** (tiers, sampling, budgets).
- Tests: `python3 run_tests.py --mode quick|normal|full` (default normal; `--list`
  tiers, `--coverage` optional). Plain suite: `python3 -m unittest discover -s tests -v`.
- Pre-push: `python3 pre_push_check.py` must pass (allowlists `shovas` + noreply email).
- Tools: `mas_tool.py`, `isi_crypt.py`, `isi_gm_crypt.py`, `gsc_exe_tool.py`,
  `jca_crypt.py`, `gmt_tool.py`/`gmt_format.py`, `gmt_layout.py`/`gmt_semantic.py`,
  `mts_format.py`, `race_gmt.py`, `phs_tool.py`, `vehicle_to_gtr2.py` (shared facade),
  `carryover_to_gtr2.py` (byte-preserving archive carryover),
  `rf1_to_gtr2.py`/`gtl_to_gtr2.py`/`raceroom_to_gtr2.py`,
  `track_to_gtr2.py`/`raceroom_track_to_gtr2.py` (track packages),
  `text_convert.py`, `simbin_text_tool.py`, `simbin_events_tool.py`,
  `ghost_align.py`, `gzip_simbin_tool.py`, `fxm_tool.py`, `media_tool.py`,
  `anm_format.py`, `vrl_to_gmt.py`, `gtr1_to_gmt.py`, `batch_convert.py`,
  `validate_conversion.py`, `corpus_diff.py`, `validate_materials.py`,
  `conversion_status.py`, `runtime_sandbox.py`. Usage: `FEATURES.md`.

## Key locations
All `../` game installs are **read-only references**: never copy game data,
binaries, or third-party code into this repo. Verification uses an isolated
sandbox (`runtime_sandbox.py`); see `docs/wine-runtime-guide.md`.
- Reference corpora may be siblings of `project/` (`../GTR2Steam`) or gathered
  under `../isimotor/` (`../isimotor/GTR2Steam`); `corpus_paths.CORPUS_ROOT`
  resolves both for tests and stock-template lookups. Never symlink or copy
  game data to bridge layouts.
- Scratch runtime sandboxes: **never assemble from reference folders via
  symlinks**; check disk space, then copy the whole source folder into scratch
  (TMPDIR/named scratch), keep read-only sources untouched.
- Quick per-folder index: `docs/corpus-reference.md`.
- Per-folder facts, counts, licensing and reuse caveats: `knowledge/SOURCES.md`.
- Read `../rfactortools/` before implementing conversions (reference API);
  `../GTR2Steam/` is the target-format reference; `../RF1Vanilla/`,
  `../GTLSteam/`, `../Race07Complete/` are primary sources.
- `../legacy/` and `../old-tmp-files/` are prior-attempt scratch (dead paths,
  missing imports): reference only; do not copy outputs back into git.
- TMPDIR (`$HOME/tmp`, prefer `$HOME/tmp/opencode`) is disposable scratch; after
  24h grace, stage our unneeded files into a `$TMPDIR/*.deleteme` dir (e.g.
  `mktemp -d -p "$TMPDIR" XXXX.deleteme`) and instruct the end user to review/delete
  at their leisure. Keep long-term artifacts in named `../` folders, not TMPDIR.
  See `docs/tmpdir-policy.md`.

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
  formats). Log: `docs/open-issues-research.md`; techniques:
  `docs/reverse-engineering-playbook.md`; negatives:
  `docs/negative-results-index.md`; runtime: `docs/runtime-validation.md`,
  `docs/wine-runtime-guide.md`; tests: `docs/testing-protocol.md`.

## Reference knowledge
Persistent memory in `knowledge/`: `INDEX.md` (topic/keyword discovery),
`SUMMARY.md` (verified state), `SOURCES.md` (source inventory), `topics/`
(details + exact source locations), `CHANGELOG.md`.
**Every new doc/topic must be indexed or it is effectively invisible.** When you add
a nested document (a new `knowledge/topics/*.md`, or a `docs/*.md` guide that future
work depends on), also update `knowledge/INDEX.md` in the same change: add a topic row
(keywords/aliases, use-for, relative link) and, if it answers a recurring question, a
quick-navigation line. Prefer linking from an existing row over duplicating content,
keep the index ≤16 KiB, and make links relative to the index file.
At the start of substantive tasks consult `knowledge/INDEX.md`, identify direct
and adjacent topics, read topic docs, then original sources for authoritative
detail — never rely solely on summaries when originals exist. Use targeted
search/partial reads; record new findings, stale claims, and exact retrieval
context (paths, sections, symbols, offsets). Distinguish source facts from
interpretation and experiments; report actual examination depth. Keep AGENTS.md
≤8 KiB and indexes ≤16 KiB; split detail into `topics/`.

## Research and working method
Own problems autonomously from investigation to verified result. Decompose into
testable parts; form competing hypotheses and discriminating experiments.
Research existing solutions (web, GitHub, docs, open source, papers, Linux
tools). Use scripts/instrumentation; prefer deterministic reusable procedures
and encode successful reasoning as executable logic. Verify with tests,
measurements and independent evidence; distinguish facts, inferences, unknowns.
Persist until verified or genuinely blocked, then report exact blockers. Use
bounded adaptive search (bisection/bracketed optimization, ~1% tolerance),
record bounds and best result. Prefer simple, robust, maintainable solutions.

## Testing
Recurring automation supports `--mode quick|normal|full` (default normal),
independently runnable and nested without duplicate execution:
- Quick (measured 2026-12-10: 242 tests / 63.1 s), Normal (~900 s): see
  `docs/testing-protocol.md` for tiers and budgets.
- Full unrestricted: linear exhaustive sweep/stress; **explicit prompt required**,
  never hooks/commits/pre-push/fallback/generic test requests.
Budgets include setup. Risk-based selection: run **quick first, always** for
scoped changes; escalate to **normal** for shared/risky code; run **full** only
on explicit request or for unusually broad changes. Never auto-escalate. Finish
the selected tier before running any refresh, generation or conversion script —
tests are the evidence those scripts will behave — and never run them
concurrently. Report mode, duration, tests run/skipped, failures and
coverage; distinguish passing from untested. Classify new tests by cost and
importance; periodically rebalance. Use fixed seeds, stratified/rotating samples,
boundaries, metamorphic and differential checks, round-trips and property
invariants; add permanent regressions for sampled failures. Cache unchanged
fixtures/intermediates, batch initialization, bound concurrency by CPU/RAM/IO,
avoid redundant runs. On budget limits report uncertainty instead of escalating.

## Full Simulator Inventory
The project aims to convert content from **every isiMotor-lineage racing simulator** into functional GTR2 content. Known simulators include:

**Ancestral engine generations:**
- Sports Car GT
- F1 2000, F1 Championship Season 2000, F1 2001, F1 2002
- F1 Challenge 99–02
- NASCAR Thunder 2003 and 2004
- NASCAR SimRacing
- GTR (2004)

**SimBin family:**
- GT Legends
- Race – The WTCC Game
- Race 07 and all expansions
- GTR Evolution
- STCC titles
- Race On
- BMW M3 Challenge
- Volvo – The Game
- RaceRoom The Game
- RaceRoom The Game 2

**ISI and derivative family:**
- rFactor
- ARCA Sim Racing
- Game Stock Car and subsequent releases
- Stock Car Extreme
- Copa Petrobras de Marcas
- Automobilista
- Lexus IS F Track Time
- Superleague Formula 2009
- Top Race 2009
- TC 2000
- Turismo Carretera titles
- rFactor 2 and other later isiMotor-derived titles

This is a starting inventory, not exhaustive. Each simulator has its own conversion workstream with independent status.

## Workstream Status
The project maintains multiple concurrent workstreams, each converting content from a different simulator family. Current workstreams:
- **Race07** (converted-track acceptance): wedge resolved, sky structurally fixed, session entry possible via v2.2; car acceptance achieved with binary patches; FootController crash fixed (6 critical HDC keys added); remaining: on-track driving, telemetry
- **rFactor 1**: 16/16 locations converted, whole-game driver verified; vehicle-side inventory complete (272 .veh, 23 .hdv, 18 .pm, 47 .gen, 42 .scn); all 12 critical Bip01/suspension/inertia HDV keys present in 96-100% of files
- **GTL**: 11/11 locations converted; whole-game driver verified; HAT generation operational
- **GameStockCar**: 10/10 locations converted; whole-game driver verified
- **Automobilista**: GSC-family converter verified; 91,962 old-layout GMTs addressed via batch conversion
- **RaceRoom**: converter `raceroom_to_gtr2.py` verified — loose JCA GMTs decrypt with `volvo` key to GTR2-layout (write as-is) or `RaceGMT\0` variant (via `race_gmt.to_gtr2_gmt`); 60/60 sampled across both games convert cleanly
- **BMW M3 Challenge**: format delta investigation needed
- **Top Race 2009**: GMT decoding complete — 118/118 decodable via read_gsc_geometry() with skip=4
- **Superleague Formula 2009**: full corpus coverage — 6 locations, 19 .veh (27 keys), 18 .rcd (talent, 15 values), 3 .cam, 6 .scn all parse successfully
- **TC 2000**: RCD/talent family parser implemented
- **F1 2000/2001/2002**: MAS archive readers implemented
- **NASCAR SimRacing**: MTS 4.10/4.20 readers implemented
- **VRL (SCGT)**: VRL→GTR2 GMT converter implemented

No single simulator needs to reach perfection before progressing on others. The shared conversion infrastructure (MAS, GMT, JCA decryption, HAT, physics key maps) is generalized across engine families where possible.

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
Before beginning any workstream:
1. Establish its expected project-wide benefit (how many simulators benefit, how much previously unsupported content becomes convertible).
2. Consider competing approaches and success criteria.
3. Set a bounded investigation budget (quick → normal → full tier progression).
4. Document the workstream's scope, blockers, and done-when criteria.

Periodically reconsider the current approach when:
- Repeated experiments produce no meaningful improvement.
- A problem becomes increasingly narrow or speculative.
- Work revolves around one vehicle, track, file, crash, or executable offset.
- Documentation and diagnostic tooling grow without corresponding conversion improvements.
- Other simulators remain untouched despite available conversion infrastructure.

At these checkpoints, consult the knowledge base, reassess alternative workstreams, and determine whether continuing is still the most valuable use of resources.

If progress stalls, preserve the findings, record a reproducible experiment and the exact blocker, and pivot to another productive workstream.

A local blocker is not a project-wide blocker.

Do not repeatedly rediscover documented knowledge or repeat failed experiments without materially new evidence.

## Execution roadmap
1. **Quick first, always**: run the quick test tier (≤60 s, 243 tests) for any scoped change.
2. **Normal for shared/risky code**: escalate to normal tier (∼900 s, 450 tests) when the change touches multiple modules or conversion output.
3. **Full only on explicit prompt**: the full tier (1,041 tests, ∼1,306 s at 4 workers) is never run automatically, from hooks, commits, pre-push, or generic requests.
4. **Always finish the selected tier** before running any refresh, generation or conversion script — tests are the evidence those scripts will behave.
5. **Report mode, duration, tests run/skipped, failures and coverage** — distinguish passing from untested.
6. **Prefer shipping a small, verified converter improvement** over another series of failed experiments.
7. **Commit one coherent change at a time** — git auto-commit per protocol with concise, descriptive messages.
8. **Never `git push` without a fresh explicit prompt** + `python3 pre_push_check.py` passes.

The project is substantially complete only when every identified applicable simulator has been systematically addressed, conversion coverage has been measured against its available corpus, and all remaining limitations are explicitly justified with evidence.

Always maintain awareness of the entire project. Individual investigations serve the mission; they must never replace it.