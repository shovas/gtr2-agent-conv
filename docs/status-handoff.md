# Session handoff — where to resume (2026-11-28)

Snapshot taken at session close so work can resume after a context clear. For
authoritative verified state read `knowledge/SUMMARY.md`; for history read
`CHANGES.md`, `knowledge/CHANGELOG.md` and `docs/open-issues-research.md`.

## Current verified state

- Whole-game Race07 driver (`race07_whole_game.py`) has **24 converted items**
  (11 tracks, 13 cars) in a single-version manifest after a final refresh:
  23 converted, 1 skipped, 0 invalid, 0 errors, 0 physics warnings.
- Coverage: 10,772 meshes / 10,708 valid, 4,935 textures, 1,403 materials,
  175 RaceGMT, 14 animations, 476 resolved dependencies. The 24 unresolved
  refs are genuinely absent/ambiguous shared track textures — no car-mesh
  dependencies remain. This is **offline structural validation only**.
- `conversion_status.py --whole-game DIR` reports manifest coverage by dimension.
- Last suite run: normal tier, 319 tests, 0 failures. `pre_push_check.py` PASS.
  Repo clean at `136af06`; nothing pushed.

## Just completed (this session)

- **Scratch relocation:** all scratch data moved from `/tmp/opencode` to
  `$TMPDIR/opencode` (`~/tmp/opencode` here: 9,235 entries, 6,904,437,979
  bytes, verified identical before deleting the source). Eight loose RE
  artifacts moved to `~/tmp/opencode/legacy-tmp-root/`. `/tmp/opencode` is
  now a **symlink** to the new location, so the ~39 repo files that
  hard-code the old path keep working. `/tmp` usage dropped 95% → 8%.
- **Verification after move:** 20 representative tests pass (isi_crypt,
  jca_crypt, race07_whole_game, cli_smoke); dashboard still reads the moved
  manifest with identical coverage. No repo changes were needed.
- Converter defect fixes and physics/HAT findings are recorded newest-first in
  `CHANGES.md` and `docs/open-issues-research.md` (see entries dated
  2026-11-28).

## Next moves (in priority order)

1. **Implement bounded parallelization** for `race07_whole_game.convert_game()`.
   The design and acceptance criteria are already written in
   `docs/open-issues-research.md` under "Whole-game driver parallelization —
   to-do": parent-owned manifest/cache, `ProcessPoolExecutor --jobs N`
   (default 1, cap 4), each worker writes its own tree and returns
   `(report, validation, hash_updates)`. The disk-resource guard is lifted
   now that scratch lives on `/home` (116 GB free); keep jobs <= 4.
2. **Expand coverage** to the remaining ~76 discovered items in bounded,
   diverse batches; cluster failures by root cause and prefer generalized
   fixes.
3. **Investigate material/stage pruning** for `stlit.tga`/`ptlit.tga`; resolve
   `metal.dds` only when unique contextual evidence exists (it has multiple
   distinct payloads in GTR2 archives — currently correctly left unresolved).
4. **HAT generator v2** using midpoint averages + AIW terrain; compare
   distributions, depth and adjacency. Treat midpoint interpretation as a
   strong hypothesis, not an exact decoder.
5. **Runtime acceptance** only when a native-Windows or Vulkan-capable Wine
   host is available. Do not claim in-game geometry acceptance from offline
   validation or dedicated-server runs.

## Blockers / unresolved

- Client runtime: blank `CUBERealtime` UI; host glibc 2.34 vs GE-Proton 11's
  need for 2.38; no `/lib/ld-linux.so.2`; Wine 11.21 built without Vulkan.
- Format fields: GMT `f0`, RaceGMT column 4, replay `small_b`, MTS 4.20
  geometry, HAT remaining leaf fields. See `docs/negative-results-index.md`.
- Material/shader semantics, FXM validation and published-spec physics
  validation not done.

## Key paths

- Canonical scratch: `$TMPDIR/opencode` (`~/tmp/opencode` here;
  `/tmp/opencode` is a compatibility symlink).
- Whole-game outputs/manifest: `~/tmp/opencode/race07_whole/`.
- Read-only sources: `../Race07Complete/GameData`, `../RF1Vanilla/`,
  `../GTLSteam/`, `../GTR2Steam/`; reference API `../rfactortools/`.
- Never copy game data or third-party binaries into the repo.

## Testing reminder

Read `docs/testing-protocol.md` before any test run. Quick ≤60 s, normal
≤5 min, full only on explicit user request — never from hooks, commits,
pre-push or generic test requests.
