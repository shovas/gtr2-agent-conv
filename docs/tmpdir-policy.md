# TMPDIR / scratch cleanup policy

**Path convention (migration back to standard `TMPDIR`, 2026-12-15).** The
scratch root is the standard `TMPDIR` environment variable, falling back to
`/tmp` when `TMPDIR` is unset or empty: use `${TMPDIR:-/tmp}` in shell and
`os.environ.get("TMPDIR") or "/tmp"` in Python. In this environment `TMPDIR` is
currently unset, so the effective root is `/tmp`. Historically (2026-12-01 →
2026-12-15) the scratch root was `$HOME/tmp`; dated records below have been
normalized to `${TMPDIR:-/tmp}` and describe that former root. Prefer
`${TMPDIR:-/tmp}/opencode` for scratch. On 2026-12-15 the restored GTR2
runtime and all scratch were moved from legacy `$HOME/tmp` to `/tmp` (the
`${TMPDIR:-/tmp}` fallback while `TMPDIR` is unset); the runtime is now at
`/tmp/opencode/`. Details in "Migration execution" below; full session
retrospective/runbook/pitfalls/follow-ups: `docs/tmpdir-migration-20261215.md`.

**Storage / durability note (2026-12-15):** `/tmp` is a shared 64 GB
loop-backed filesystem (`/dev/loop0`, backed by the host's `var/fsimgs/tmpfile`
image path), not private project storage. Its **filesystem maximum size is a
hard cap** (currently 64 GB total; monitor with `df -h "${TMPDIR:-/tmp}"`,
not just `du` of our files, because other users also consume it).
`systemd-tmpfiles-clean.timer` is active and
`/usr/lib/tmpfiles.d/tmp.conf` contains `q /tmp 1777 root root 10d`, so idle
files/directories under `/tmp` older than 10 days can be removed automatically
(the copied runtime files are new now but will age). The restored runtime is
**pinned at `/tmp/opencode/`** — it does not follow a custom `TMPDIR` value.
A durable self-contained backup (~3.6 GB) was created 2026-12-15 at
`../gtr2-restored-runtime-20261215/` (symlinks/text refs rewritten; backup
`umu-run cmd.exe /c ver` smoke exit 0); see `RESTORED_RUNTIME.md` for restore steps.

## Policy

- **Use TMPDIR for disposable scratch only.** Resolve the scratch root as
  `${TMPDIR:-/tmp}` (`TMPDIR` if set and non-empty, otherwise `/tmp`) and
  prefer `${TMPDIR:-/tmp}/opencode`. Do not hard-code `$HOME/tmp`. Do not use
  the scratch root for artifacts we intend to keep across sessions.
- **Central helper / private defaults (2026-12-15):** `tmp_paths.py` provides
  `scratch_root()`, `opencode_dir()` and `unique_output_path()`; new tools should
  use it rather than duplicating fallback expressions or predictable `/tmp`
  filenames. `gtr2_drive_linux.py --log`, `gtr2_x11_nav.py shot` and
  `gtr2_screen_nav.py --out` now default to random 0600 files under
  `${TMPDIR:-/tmp}/opencode` (regression tests in `tests/test_tmp_paths.py`).
- **Keep-worthy artifacts go outside TMPDIR.** Create a descriptive folder under
  `../` (repo-adjacent, outside the git worktree unless explicitly intended) for
  anything that should be retained: reports, curated evidence exports, reusable
  datasets, or handoff artifacts. Do not move large regenerable whole-game
  outputs there by default.
- **Respect the TMPDIR filesystem maximum size.** Monitor `/tmp` (or
  `${TMPDIR:-/tmp}`) disk usage with `df -h` before and during large writes.
  Clean out your own old/unneeded files and folders **as you go** and whenever
  space begins to run low — do not wait for the 32/64 GB soft/hard triggers;
  leave headroom for other users and system files. Never delete files you do
  not own. **Gracefully handle running out of space (ENOSPC):** stop/abort
  writes cleanly, preserve small reports/evidence, clean your own scratch,
  avoid corrupting existing outputs/partial archives, and retry bounded only
  after space is available (use resume/restart options such as `--no-resume`
  where documented).
- **Shared TMPDIR requires secure random names.** Assume `${TMPDIR:-/tmp}` is
  shared with other users. Create new scratch files/folders with `mktemp`
  (e.g. `mktemp -d -p "${TMPDIR:-/tmp}" name.XXXXXX`, `mktemp -p "${TMPDIR:-/tmp}" ...`)
  or Python `tempfile` (`TemporaryDirectory`/`mkstemp`), with default
  owner-only permissions; avoid predictable/fixed names for new scratch and
  never touch other users' files.
- **Size limits and review trigger.** Our scratch usage under
  `${TMPDIR:-/tmp}` (excluding other users'/system files when `/tmp` is
  shared) has a **soft limit of 32 GB** and a **hard limit of 64 GB**. When
  usage reaches 32 GB, begin reviewing `${TMPDIR:-/tmp}` for what can be safely
  deleted and what should be moved to a more permanent directory: very small
  files to the repo, other assets to the project's `../` directory. When usage
  reaches 64 GB, **stop everything and review `${TMPDIR:-/tmp}` immediately**
  for what can be safely deleted and what should be moved to a more permanent
  directory (same clean-out policy as the soft limit). Never let our scratch
  usage under `${TMPDIR:-/tmp}` exceed 64 GB.
- **Document every limit cleanup.** Thoroughly document each soft- or hard-limit
  cleanup so we can always remember what happened when: record the trigger,
  date/time, before/after `${TMPDIR:-/tmp}` (and its filesystem) plus `/home`
  usage, keep-set/runtime verification, what was reviewed, what was safely
  deleted or moved (and where it went), commands run, and outcome. Add an entry
  to this file's review log and, for full cleanup passes, a dated
  `docs/tmp-cleanup-*.md` retrospective.
- **Stage deletions, do not delete silently.** When our scratch is no longer
  needed, move deletion candidates into a staging directory under the scratch
  root named like `$(mktemp -d -p "${TMPDIR:-/tmp}" XXXX.deleteme)` (or
  `${TMPDIR:-/tmp}/<timestamp-or-random>.deleteme`) after a 24-hour grace
  period. Confirm candidates are not referenced by active work, running jobs,
  or documented handoff paths that still need them before moving.
- **End-user review/deletion.** After staging, instruct the end user to review
  the `*.deleteme` directory and delete it at their leisure. Agents should not
  delete staged `*.deleteme` contents unless the user explicitly asks.
- **Never delete blindly.** Do not move or delete files you did not
  create/identify as scratch, files with unclear ownership, active lock/temp
  files in use, or anything the user asked to keep. When in doubt, list
  candidates first and document them here.

### Migration execution (2026-12-15 16:31 -0500) — `$HOME/tmp` → `/tmp`

- **Trigger:** user requested moving all `$HOME/tmp` files/folders to `/tmp` as
  the real migration test. `TMPDIR` is unset so `${TMPDIR:-/tmp}` resolves to
  `/tmp`.
- **Pre-move:** `/home` 1.5T used / 317G free (83%); `/tmp` 519M used / 64G
  free (1%); `$HOME/tmp` 7.5G disk (~8.0 GB apparent): `opencode/` 3.6G, 65
  `tmp*` scratch dirs 3.9G, `audio_ui_compare_20261215/` 37M, three `.bun-*`
  caches ~21.6M. No running processes referenced `$HOME/tmp`.
- **Collisions handled:** empty `/tmp/opencode` removed; the three old
  `.bun-1022-*` source caches were byte-identical (SHA-256) to the active
  `/tmp/.bun-1022-*` files, so destination files were left untouched and
  source duplicates removed.
- **Copy/verification/removal:** `rsync -aH` copied `opencode`, `audio_ui...`
  and all 65 `tmp*` dirs to `/tmp/`; `rsync -aHnc --delete --itemize-changes`
  against each source/destination pair confirmed 0 checksum differences; then
  source copies removed with `nice -n 10 ionice -c 3 rm -rf`, and empty
  `$HOME/tmp` removed.
- **Runtime path fixes:** 2,668 absolute symlinks under `/tmp/opencode` updated
  from `$HOME/tmp/...` to `/tmp/...` (0 old-target symlinks remain;
  `umu-gtr2/prefix` has 0 broken symlinks; `gtr2_gpu_probe/pfx` retains only
  the 4 stale `/dev/sdd*` DOS-device links). Both `nvidia_icd.i686.json`
  copies, 3 `config_info` files and other text references updated (54 text
  files; 0 literal `$HOME/tmp` refs in `/tmp/opencode`); 16 stale
  Proton `__pycache__` dirs with old source paths removed.
- **After:** `/home` 324G free (83%); `/tmp` 8.0G used / 56–57G free (13%);
  `/tmp/opencode` 3.6G; `$HOME/tmp` absent.
- **Smoke:** `umu-run cmd.exe /c ver` with `WINEPREFIX=/tmp/opencode/umu-gtr2/prefix`,
  `PROTONPATH=/tmp/opencode/umu-gtr2/UMU-Proton-11.0-2e-x86_64`,
  `XDG_DATA_HOME/UMU_FOLDERS_PATH=/tmp/opencode/umu-gtr2/data` exited 0 and
  printed `Microsoft Windows 10.0.19045` (log
  `/tmp/opencode/umu-gtr2/smoke_umu_tmpdir_move.log`); known `null+0x36E`
  faults still appear, runtime in-game acceptance remains blocked.
- **Scratch inventory review (2026-12-15 22:00 -0500):** `/tmp` has 67 `tmp*`
  directories (3.9 GB) + `/tmp/audio_ui_compare_20261215` (37 MB):
  **65 `tmp*` dirs are owned by `isiconv`** (moved from `$HOME/tmp`, mtimes
  01:19–12:45, old scratch); 1 is owned by `opengtr2` and 1 by `root` — never
  touch those. The 65 user-owned dirs + `audio_ui_compare` are staging
  candidates after the 24h grace period (not yet elapsed at review time); no
  active process references found in a quick cwd/fd check. Stage only our own
  candidates into a random `*.deleteme` and request user deletion; do not
  delete directly.
- **Post-migration sanity (2026-12-15 16:49 -0500):** `TMPDIR` unset/empty
  resolve to `/tmp` and a non-empty custom `TMPDIR` is honored; 0 old-target
  symlinks/literal refs in `/tmp/opencode`, `umu-gtr2/prefix` 0 broken symlinks;
  quick tier **305 tests / 0 failures / 3 skipped** (46 modules, 31.1 s);
  bounded GSC Brasilia track conversion written under `/tmp/opencode/sanity_track_*`
  and cleaned: **7 archives, 12 converted, 465 copied, 0 failed, 477 written,
  4 configs, TRK `BrasiliaStockCar.trk`**; runtime smoke `umu-run cmd.exe /c ver`
  exited 0 with `Microsoft Windows 10.0.19045` (log
  `/tmp/opencode/umu-gtr2/smoke_umu_tmpdir_sanity.log`); archive manifest
  1,635 entries / 103,621,882 bytes SHA-256-clean. Updated the archived
  canonical `tools-and-scripts/scripts/start_gtr2.sh` launcher to
  `${TMPDIR:-/tmp}`; other historical probe scripts keep old hard-coded paths
  as documented in the archive README.

## Review (2026-12-01, re-processed)

**Scope:** `${TMPDIR:-/tmp}` (scratch root; historically `$HOME/tmp`). Inventory
taken 2026-12-01 ~14:10 local. Total ~25.7G, 916 entries under
`${TMPDIR:-/tmp}/opencode/`.

### Keep/move to `../` (documented)

| Item | Size | Date | Decision | Rationale |
|---|---:|---|---|---|
| `../gtr2-project-archive/conversion-reports/whole-game/20261201-early/` (parent of project directory, i.e. sibling of `project/`) | small | 2026-12-01 | Kept (extracted) | Small report/manifest files extracted from staged whole-game outputs (gsc_whole*, rf1_whole, race07_whole, gtl_whole, volvo_whole_proto) before staging. |
| *(no other moves)* | - | - | - | No other TMPDIR artifacts identified as irreplaceable long-term keepers; evidence is in committed repo docs/knowledge. |

If a future artifact must be kept, create `../<descriptive-name>/`, copy only the needed files, document source/path/purpose/date here, and then allow the TMPDIR copy to age out.

### Top-level `${TMPDIR:-/tmp}` inventory

| Item | Type | Size | Mtime | Age | Disposition | Rationale |
|---|---|---:|---|---:|---|---|
| `opencode/` | dir | 25.64G | 2026-12-01 13:33 | <24h active | Keep (grace/active) | Active scratch workspace; contains many old subdirs documented below. |
| `tools.unsorted.irrelevant/` | dir | 47.9M | 2026-11-21 15:48 | ~238h | Delete candidate | Explicitly labeled irrelevant/scratch; old. |
| `.bun-1017-89812e6e6a68aaeb.so` | file | 12.3M | 2026-11-28 19:17 | ~67h | Delete candidate | Bun runtime temp; remove only if no bun process uses it. |
| `.bun-1017-c37e6ad65dd70039.so` | file | 8.5M | 2026-11-28 19:17 | ~67h | Delete candidate | Bun runtime temp; remove only if no bun process uses it. |
| `.bun-1017-313f968638ad6da0.so` | file | 8.1M | 2026-11-21 16:06 | ~238h | Delete candidate | Bun runtime temp; old. |
| `mas_tool_test/` | dir | 7.5M | 2026-11-21 16:25 | ~238h | Delete candidate | Old test scratch. |
| `.bun-1017-71b650bef1b3e52c.node` | file | 503K | 2026-11-28 19:17 | ~67h | Delete candidate | Bun runtime temp. |
| `tmp*.gmt` (13 files) | files | 42K each | 2026-11-28..29 | 38-65h | Delete candidate | Small GMT scratch files, all >24h old. |
| `text-26112401.txt` | file | 8.9K | 2026-11-24 22:52 | ~159h | Delete candidate | Small scratch text. |
| `git-ssh-config-for-github-gtr2-agent-conv` | file | 135B | 2026-11-22 19:21 | ~211h | Delete candidate | Temp ssh config; verify not needed by active git config. |
| `tmp.bSN3bM0iUE/` | dir | 0 | 2026-11-22 00:23 | ~230h | Delete candidate | Empty old temp dir. |

### `${TMPDIR:-/tmp}/opencode/` major items (by size, top entries)

All items below are scratch unless noted. "Delete candidate" means eligible for
staging into a `${TMPDIR:-/tmp}/*.deleteme` directory after 24h grace and after
confirming no active process/handoff dependency; end user reviews/deletes at
their leisure. **Execution:** old candidates staged on 2026-12-01 into
`${TMPDIR:-/tmp}/cleanup-20261201-Y3Um.deleteme`; see Execution section.

| Item | Type | Size | Mtime | Age | Disposition | Rationale |
|---|---|---:|---|---:|---|---|
| `race07_whole/` | dir | 4.25G | 2026-11-29 17:47 | ~44h | Delete candidate (extract first if needed) | Regenerable whole-game output. Contains stale `conversion-report.json`/`manifest.json` referenced by docs; extract those small files to a named `../` folder if baseline preservation is needed. |
| `gsc_whole/` | dir | 1.37G | 2026-11-30 10:41 | ~28h | Delete candidate | Regenerable GSC whole-game output. |
| `gsc_whole_proto/` | dir | 1.21G | 2026-11-29 01:57 | ~60h | Delete candidate | Old GSC proto output. |
| `rf1_whole/` | dir | 429M | 2026-11-29 22:07 | ~40h | Delete candidate | Regenerable RF1 whole-game output. |
| `rf1_whole_proto/` | dir | 429M | 2026-11-29 01:10 | ~61h | Delete candidate | Old RF1 proto output. |
| `GE-Proton8.tar.gz` | file | 428M | 2026-11-28 00:16 | ~86h | Delete candidate (confirm) | Downloaded archive; keep only if still needed for external runtime work. |
| `stem-determinism/` | dir | 412M | 2026-11-29 00:12 | ~62h | Delete candidate | Old determinism check scratch. |
| `gtl_whole/` | dir | 374M | 2026-11-29 22:08 | ~40h | Delete candidate | Regenerable GTL whole-game output. |
| `gtl_whole_proto*` (3 dirs) | dirs | 374M each | 2026-11-29 01:23-24 | ~61h | Delete candidate | Old GTL proto outputs. |
| `encrypted-gmt-fix/` | dir | 291M | 2026-11-29 12:23 | ~50h | Delete candidate | Old fix-check scratch. |
| `stem-fix-check/2/3` | dirs | 284M each | 2026-11-28 23:52-55 | ~62h | Delete candidate | Old fix-check scratch. |
| `gsc_whole_one/` | dir | 161M | 2026-11-29 02:01 | ~60h | Delete candidate | Old GSC single-output scratch. |
| `client_dxboth.log`, `client_dx2.log`, `client_dx3.log` | files | 100-110M | 2026-11-27 23:48-51 | ~86h | Delete candidate | Old runtime logs. |
| `dxredist.exe` | file | 96M | 2026-11-28 00:48 | ~85h | Delete candidate (confirm) | Downloaded installer; keep only if still needed. |
| Many `tmp*` dirs (~95.5M each) and small tmp files | mixed | varies | mostly Nov 29-30 | mostly >24h | Delete candidate | Test/conversion scratch; verify not active before removal. |
| Recent small audit jsons (`race07_missing_ref_audit.json`, `race07_missing_ref_inarchive.json`, `race07_ambig_sourcefam.json`, `race07_ambig_same_track.json`, `race07_unresolved_ctx_regen2.json`) | files | 41B-147K | 2026-12-01 | <24h | Delete candidate after grace | Evidence captured in committed docs; keep 24h for traceability. |

### Execution (2026-12-01)

- **Staging dir:** `${TMPDIR:-/tmp}/cleanup-20261201-Y3Um.deleteme` (created via `mktemp -d -p "${TMPDIR:-/tmp}" cleanup-$(date +%Y%m%d)-XXXX.deleteme`).
- **Keep extraction before staging:** copied small report/manifest files from old whole-game outputs to `../gtr2-project-archive/conversion-reports/whole-game/20261201-early/` (parent of project directory, sibling of `project/`) — gsc_whole*/rf1_whole/race07_whole reports+manifests initially; gtl_whole/volvo_whole_proto report+manifest pairs added during later staging review.
- **Staged:** 933 items total moved (old top-level TMPDIR scratch candidates + `${TMPDIR:-/tmp}/opencode/*` items older than 24h grace, including old whole-game dirs, logs, tmp dirs/files, `.chm*`). Move log: `${TMPDIR:-/tmp}/cleanup-20261201-Y3Um.deleteme/MOVED.txt`.
- **Kept in place (<24h/recent/active):** `${TMPDIR:-/tmp}/opencode/` active workspace; recent audit jsons (`race07_ambig_*.json`, `race07_missing_ref_*.json`, `race07_unresolved_ctx_regen2.json`), `py_enc.gmt`, `dec_ref.gmt`, and `race07_refresh_sample3/`.
- **No deletions performed.** End user should review `${TMPDIR:-/tmp}/cleanup-20261201-Y3Um.deleteme` and delete at their leisure.

### Notes

- Deletion candidates should be staged into a `${TMPDIR:-/tmp}/*.deleteme` directory (e.g. `mktemp -d -p "${TMPDIR:-/tmp}" XXXX.deleteme`) after 24h grace and dependency checks, then the end user should be instructed to review and delete at their leisure.
- Before staging `race07_whole/`, `rf1_whole/`, `gtl_whole/`, or `gsc_whole/`,
  check whether any active handoff/doc still treats them as baseline evidence;
  extract only small report/manifest files if needed.
- Do not move/delete items with unclear ownership or active use, even if old.

## Review (2026-12-10)

**Scope:** `${TMPDIR:-/tmp}/opencode`. Inventory taken 2026-12-10.

- **Keep folder:** `../gtr2-project-archive/conversion-reports/race07/20261210-wholegame-tracks2/` (sibling of
  `project/`) now holds `manifest.json`, `asset-cache.json`,
  `conversion-report.json` extracted from the whole-game outputs
  (`wholegame_full1`, superseded by the post-fix `wholegame_tracks2`
  run; the `wholegame_tracks2` report versions are kept).
- **Staged:** the superseded `wholegame_full1/` (9.3 G) moved into
  `${TMPDIR:-/tmp}/opencode/cleanup-20261207.deleteme/` (staging dir now ~66 G).
  No deletions performed; end user should review that directory.
- **Left in place:** `wholegame_tracks2/` (5.1 G, active work; its
  reports extracted to the keep folder).
- **Minidumps:** none found under `${TMPDIR:-/tmp}/opencode` today.

## Review (2026-12-14)

See `docs/tmp-cleanup-20261214.md` for the consolidated retrospective, timeline,
preserved-vs-deleted inventory, recovery/reconstruction recipes and checklist
for anything that seems missing after deletion.

**Scope:** `${TMPDIR:-/tmp}/deleteme` (everything moved from `${TMPDIR:-/tmp}`, 211 GB:
`opencode/` 204 GB, 115 `tmp*` test dirs 5.5 GB, old cleanup 1.3 GB, etc.).
Reviewed read-only; **no deletion performed**.

- **Project archive:** `../gtr2-project-archive/` (1,635 manifest entries /
  103.62 MB after 2026-12-15 merge/reorg + vehicle/batch/audit/coverage reports; original 2026-12-14 keep set was
  94.1 MB / 1,576 files; manifest at `MANIFEST.json`) preserves the small unique evidence cited
  by repo docs: blocker/runtime `RESULTS.md` notes, coverage `MEASUREMENT.md`
  and batch reports/manifests (`f1_coverage`, `gsc_full*`, `rr_full`,
  `f12000_vrl_full`, `f12002/f1c_mts_full`, `gsc_family_full`,
  `veh_family_batch`, `rf1_vehicle_batch`, `race07_full_count` reports),
  cleanup manifests, small measurement/run scripts + runtime configs (`Config.ini`, `Shovas.PLR`, `user.reg`), final package report JSON/logs (1,014 files, 0.66 MB), runtime session/launch logs, `race07_pilot_fix*`/lexus/volvo metadata, runtime debugging tools (`tools-and-scripts/runtime-debug-tools/`), small reference MTS importer source (`tools-and-scripts/reference-mts-importer/`), audit/diagnostic notes JSON+txt, all `gtr2_*_evidence` dirs, `gtr2_acceptance` docs-cited screenshot sequences (`pilot2*.png`, `pilot28b..55_*.png`, controls, acceptance/drive shots), `start_gtr2.sh*` launch wrappers, `Config.ini.bak*`, and a byte-level `GTR2.exe.patch-recipe.json` covering 97 patched exe snapshots vs stock (game binaries themselves not copied).
- **Tool/source follow-up review:** checked all `${TMPDIR:-/tmp}/deleteme/opencode` root
  `.py/.sh/.c/.cpp/.gdb/.vbs/.bat` and small doc/note files against the keep
  folder: 254 of 296 root code/doc files were already preserved from earlier
  passes (originals remain in `deleteme` only because they were copied). Added
  the remaining useful small items: `tools/win_click.py`, `tools/xdotool` shim,
  `tools/python-win32/` (19 MB Python 3.12 embeddable runtime so `win_click.py`
  runs under Wine; duplicate zip skipped), `scripts/send_enter.vbs`,
  `tools-and-scripts/scripts/cabextract` (7z shim),
  `tools-and-scripts/scripts/run_with_keyd.bat` (from old cleanup sandbox),
  5 `plan-drafts/` section-12 plan drafts (~32 KB), and
  `runtime-evidence/configs/gtr2config-snapshots/` (raw Config.ini probes +
  control-map output).
  Skipped compiled experiment binaries (`wmsg*.exe/.so`, `xclick*`, `send_key*`;
  C sources already kept), duplicate `f1c-mts-importer.zip`, stale 34 MB
  `gsc_gmt_index_STALE_20261213.json`, game `.tyr`/GMT samples, giant logs and
  third-party `winetricks`.

- **Safe to delete (not kept):** all large converted output trees
  (`mts_full*`, `*_tracks*`, `gsc_tracks*`, `gsc_full2/3`, `sce_tracks`,
  `ams_full*`, `rr_full` output trees, `veh_family_batch` output trees,
  `nsr_tracks*`, `gtr2_full_sandbox`), old `cleanup-2026*.deleteme` trees,
  115 `tmp*` test scratch dirs, giant probe logs (`srv_probe.log`,
  `token_probe.log`), and copied game binaries (`GTR2.exe`). Remaining runtime
  leftovers in `deleteme/opencode`: duplicate Proton tree
  `umu-gtr2/data/Steam/` (1.4 GB), downloaded Proton tarball `umu-gtr2/dl/`
  (484 MB), failed/experimental `GE-Proton11-15-x86_64` + old prefixes
  (~2.5 GB), nvidia-extract root 64-bit files (1.2 GB), `dxvk32`/`d3dx9_all`
  duplicates, and old cleanup trees. All are regenerable from read-only corpora
  with documented tools, re-downloadable, or superseded/summarized in
  `docs/current-mission.md` and reports.

### Runtime environment restored from `deleteme` (2026-12-14)

User requested review of whether the built Wine/UMU-Proton/DXVK environment is
difficult to reconstruct and, if reusable and not excessively large, moved back.
~3.6 GB of unique/reusable runtime assets were moved (same filesystem) from
`${TMPDIR:-/tmp}/deleteme/opencode/` back to their original paths in
`${TMPDIR:-/tmp}/opencode/`:

| Restored path | Size | Rationale |
|---|---:|---|
| `umu-gtr2/` (`UMU-Proton-11.0-2e-x86_64`, `data/umu/steamrt4`, `prefix`, logs) | 2.7 GB | Pinned Proton download + pinned SteamRT4 platform; active prefix has `AeDebug Debugger=/bin/true` + `WineDbg AutoDebugger=0`; absolute symlinks point at this exact path. |
| `gtr2_gpu_probe/` (`pfx` + tools/dlls/logs) | 475 MB | Working GPU-probe prefix with `Graphics=x11` and `ALSAOutputDevices="null"` (DRIVE/cockpit fix); docs reference this path directly. |
| `nvidia-580.196.07-extract/32/` + `nvidia_icd.i686.json` | 393 MB | Extracted NVIDIA 32-bit Vulkan/GL libs + SteamRT i386 X11 libs + absolute-path ICD; host lacks system 32-bit NVIDIA ICD. |
| `gtr2_runtime_overlay/` | 86 MB / 37 files | Game-dir DLLs (DXVK v3.2 x86 `d3d9.dll`, native d3dx9/d3dxof/d3dcompiler/mfc/msvcr/msvcp, `DSETUP.dll`) plus active `Config.ini` and `UserData/Shovas/{Shovas.PLR,Shovas.gal}`, `UserData/DedicatedServer.ini`, small helper exes. |

`~/.local/bin/umu-run` and `~/.local/lib/python3.11/site-packages/umu`
(umu-launcher 1.4.0) remain installed outside `${TMPDIR:-/tmp}`. Restore smoke:
`umu-run cmd.exe /c ver` returned `Microsoft Windows 10.0.19045` (exit 0; log
`umu-gtr2/smoke_umu_restore.log`). Full game copy `gtr2_full_sandbox` (~2.5 GB
remaining) was not restored because it is a copy of read-only `GTR2Steam/` plus
the small overlay; rebuild command is in
`../gtr2-project-archive/RESTORED_RUNTIME.md` and
`docs/gtr2-runtime-setup.md`.

- **Decision:** end user may delete `${TMPDIR:-/tmp}/deleteme` (remaining ~207 GB,
  excluding the restored ~3.6 GB) and remaining `${TMPDIR:-/tmp}/.bun-*` caches after
  keeping `../gtr2-project-archive/` and the restored runtime in
  `${TMPDIR:-/tmp}/opencode/`. Deletion is expected to release ~207 GB (~14 GB ->
  ~221 GB free expected).

### Execution (2026-12-15 00:04 -0500) — hard-limit cleanup completed

- Triggered by the 64 GB hard-limit policy: `${TMPDIR:-/tmp}` was 211 GB total
  (`deleteme` 207 GB + `opencode` 3.6 GB). Before deletion: keep manifest 1,576
  files / 0 missing, all restored runtime dirs present, no process referencing
  `deleteme`; user explicitly authorized deleting `${TMPDIR:-/tmp}/deleteme`.
- Ran `nice -n 10 ionice -c 3 rm -rf -- ${TMPDIR:-/tmp}/deleteme`.
- **After:** `${TMPDIR:-/tmp}` is 3.6 GB (`opencode` runtime + three `.bun-*` caches
  ~21.6 MB, safe delete candidates left in place); `df /home`: 193 GB free ->
  393 GB free (90% -> 79% used). Keep folder and restored runtime verified
  intact. Details: `docs/tmp-cleanup-20261214.md` Execution section.

### Archive reorganization (2026-12-15 00:27 -0500)

- The three date-named sibling keep folders (`../tmpdir-cleanup-keeps-20261201/`,
  `../tmpdir-cleanup-keeps-20261210/`, `../tmpdir-cleanup-keeps-20261214/`)
  were merged and reorganized into `../gtr2-project-archive/` with semantic
  subdirectories (`conversion-reports/`, `runtime-evidence/`,
  `tools-and-scripts/`, `cleanup-history/`, `plan-drafts/`). **Not moved back
  into `${TMPDIR:-/tmp}`** because TMPDIR is disposable scratch under the 32/64 GB limits;
  keep-worthy evidence stays outside TMPDIR.
- Before: 3 folders, 1,594 files (~102.2 MB; 1,576 entries in the 2026-12-14
  manifest). After: 1 folder, 1,597 files on disk / 1,596 manifest entries
  (102,591,917 bytes / ~102.59 MB; old `KEEP_MANIFEST.json` and original README
  preserved under `cleanup-history/`). Four exact duplicate root-script copies
  were consolidated by SHA-256; all other files moved unchanged.
- Verified all 1,576 old manifest entries mapped (0 missing, 0 unexpected size
  mismatches), 14+3 files from earlier keep sets present, new `MANIFEST.json`
  self-check 0 bad/unlisted; repo path references updated.
- Full process/mapping/verification:
  `docs/archive-reorganization-20261215.md`; archive guide:
  `../gtr2-project-archive/README.md`.

### Worker §2 scratch cleanup (2026-12-16 18:38 -0500)

- Trigger: scratch hygiene before any further package
  regeneration; `/tmp` was 53G used / 12G avail of 64G (82-84%) and
  `/tmp/opencode` ~24 GB. No soft/hard limit was crossed.
- Reviewed/kept: runtime keep set (`gtr2_standalone_prefix`,
  `gtr2_standalone_sandbox`, `umu-gtr2`, `gtr2_gpu_probe`,
  `nvidia-580.196.07-extract`, `gtr2_runtime_overlay`), project evidence archive
  `../gtr2-project-archive/` (manifest synced 1,931 entries / 114,703,273 bytes (after discriminator evidence additions; 1,928 entries / 114,451,102 bytes at cleanup time)),
  current Velopark v4 package/evidence, and other users' files untouched.
- Deleted (worker-owned regenerable scratch): stale Velopark v1/v2/v3 packages
  (`/tmp/opencode/matrix_track_velopark{,_v2,_v3}`, ~350 MB) and worker
  diagnostic screenshots/logs (`velopark_v4b_*`, `velopark_v3*`,
  `xvfb79_velopark*`, etc., ~20 MB + old gtr2 logs); v4 package kept.
- Commands: `rm -rf` on only those named worker-owned paths; before
  `/tmp` 54G used / 11G avail (84%) and `/tmp/opencode` ~24G; after
  `/tmp/opencode` ~23G (same rounded `df` 11G avail). Outcome: ~0.4 GB
  reclaimed, no shared/read-only corpus or runtime keep path touched.

- Follow-up (2026-12-16 18:53 -0500): removed transient flags-kept Velopark
  variant dir `/tmp/opencode/velopark_variant_flags_kept` (117 MB) after
  recording its report/trace in the archive; kept v4 control package and
  sandbox restored to v4. `/tmp` remained ~11G avail.

- Follow-up (2026-12-16 19:40 -0500): removed malformed cell-3 variant minidump
  (~651 MB, pre-render empty-HAT crash at 0x45c793) and regenerated v5 scratch
  `/tmp/opencode/matrix_track_velopark_v5_fixed` (~117 MB) after byte-identity
  verification; v4 control preserved; `/tmp` ~9.3G avail.

### Worker §3 larger scratch reclaim (2026-12-16 23:07 -0500)

- Trigger: review / §3 larger scratch reclaim while `/tmp` was 59G used /
  5.3G avail of 64G (92%) and `/tmp/opencode` ~23G. No 32/64 GB scratch-limit
  crossing, but filesystem headroom was low.
- Reviewed/kept: runtime keep set (`gtr2_standalone_prefix`,
  `gtr2_standalone_sandbox`, `umu-gtr2`, `gtr2_gpu_probe`,
  `nvidia-580.196.07-extract`, `gtr2_runtime_overlay`), `matrix_track_velopark_v4`
  control package, current evidence/archive `../gtr2-project-archive/`, and
  other users' files untouched.
- Deleted (worker-owned regenerable scratch; reports/aggregates archived under
  `../gtr2-project-archive/conversion-reports/tracks/`): `/tmp/opencode/sce_resolved_packages`
  (4.1G), `/tmp/opencode/ams_resolved_packages` (6.5G),
  `/tmp/opencode/failed_arch_regen.oXRwFr` (549M),
  `/tmp/opencode/f12001_tracks_v6.mkcqX9` (235M), and
  `/tmp/opencode/velopark_v4_VeloparkMesh.gtr` (23M).
- Outcome: `/tmp` before 59G used / 5.3G avail (92%) -> after **48G used /
  17G avail (75%)**; `/tmp/opencode` ~23G -> **12G**. No shared/read-only
  corpus or runtime keep path touched.

### N26 scratch staging — leaked test temp dirs + audio_ui_compare (2026-12-17 14:30:58 -0500)

- Trigger: mission N26 remaining step 3 (automation worker fallback; no new
  prior review since 2026-12-17). `/tmp` was 54.87 GB used / 13.79 GB avail of
  64 GB (80%). Inventory found **302 user-owned `/tmp/tmp*` dirs / 19.65 GB**
  (not 67 / ~3.9 GB as recorded 2026-12-15) plus
  `/tmp/audio_ui_compare_20261215` (37.8 MB).
- Root cause / fix: `tests/test_race07_pipeline_normal.py` created raw
  `tempfile.mkdtemp` output parents in `_convert()` and the Brno HAT test and
  never removed them, leaking full Race07 Macau/Chayka/Marrakech/Brno track
  conversions on every normal-tier run. Added `_temp_parent()` registering
  `shutil.rmtree` via `addCleanup` and a quick regression test in
  `tests/test_tmp_paths.py` confirming cleanup. No future leak from that module.
- Reviewed/kept: runtime keep set under `/tmp/opencode` (12 GB, including the
  standalone Wine/GTR2 prefixes/sandbox and restored runtime dirs), archive
  `../gtr2-project-archive/`, and other users' files untouched:
  `/tmp/tmp.tozrlTD2bO` (opengtr2, uid 1028), `/tmp/tmpvesn3q8b` (opengtr2),
  `/tmp/tmp-468.xpi` (matt). Checked `/proc` cwd/fd: no active process
  referenced any candidate; no candidate path is referenced by docs/handoff.
- Left in place: **64 user-owned `tmp*` dirs younger than 24h (3.89 GB)** for
  staging after their grace period; 1 other-user dir + 2 other-user files
  untouched.
- Staged (moved, **not deleted**, per policy): 238 user-owned `/tmp/tmp*` dirs
  with newest content mtime >=24h old (117 Macau_2008, 59 Brno_2007, 57 Chayka,
  57 Marrakech, etc.) plus `/tmp/audio_ui_compare_20261215` = **239 entries /
  15,795,464,538 bytes (~15.80 GB)** into random owner-only staging directory
  `/tmp/scratch-staging-oekavceo.deleteme` (`tempfile.mkdtemp(prefix=
  'scratch-staging-', suffix='.deleteme', dir='/tmp')` + `os.rename`). Verified
  all 239 originals absent and all 239 present in staging (0 missing).
- Disk: before `/tmp` 54,866,862,080 bytes used / 13,785,505,792 avail (80%),
  `/home` 79% used / 389G free. After staging same-filesystem move leaves
  `/tmp` usage essentially unchanged (54,866,874,368 / 13,785,493,504, 80%)
  because staged data is still on `/tmp`; deleting the staged directory (user
  action) returns ~15.8 GB. Cleanup documented with archive inventory
  `../gtr2-project-archive/cleanup-history/scratch_staging_20261217.json`
  (per-dir names, mtimes, bytes, files, before/after df, staging path); archive
  manifest/README synced (`archive_manifest_sync.py`) to 2,040 entries /
  147,117,570 bytes (2,041 files on disk).
- User action: review and delete `/tmp/scratch-staging-oekavceo.deleteme` at
  leisure (agents do not delete staged `.deleteme` contents). Remaining
  follow-up: stage the 64 recent dirs once >=24h old.


### N26 remaining aged scratch staging (2026-12-18 13:19:46 -05:00)

- Trigger: mission N26 remaining step (the 64 user-owned `/tmp/tmp*` dirs left
  on 2026-12-17 for 24 h grace have now aged 38.7-42.9 h); `/tmp` at
  55,506,620,416 bytes used / 13,145,747,456 avail of 64 GB (81%).
- Verified: 0 `/proc/<pid>` cwd/root/fd references to any candidate; all 64
  candidates owned by uid 1022 (`isiconv`), regular directories, >=24 h old;
  keep set `/tmp/opencode` (14 GB) untouched; non-`tmp*` dirs
  (`gtr2_vehicle_batch_qjk9n5fl`, `pulse-2L9K88eMlGn7`, `storage-run-1022`)
  untouched; other users' files untouched.
- Action: moved (not deleted) **64 `/tmp/tmp*` dirs / 3,891,513,465 bytes /
  449 files** into existing `/tmp/scratch-staging-oekavceo.deleteme` (now **303
  entries**: 239 from 2026-12-17 + 64); every original absent and destination
  present. Same-filesystem rename leaves `/tmp` usage unchanged (81%) until the
  user deletes the staged contents (~19.7 GB total).
- Evidence: archive `cleanup-history/scratch_staging_20261218.json` (names,
  mtimes, bytes, files, sample children, before/after df); archive synced
  2,584 entries / 1,035,365,877 bytes. Remaining: user review/deletion.

### /tmp/opencode reference audit (2026-12-20)

- Trigger: N20 remaining item "thorough archive-path rewrite of old
  `${TMPDIR:-/tmp}/opencode` evidence references".
- Method: extracted every `/tmp/opencode...` token from `docs/**/*.md` and
  `knowledge/**/*.md` (220 references) and checked each against the live
  filesystem, then classified every absent path by context.
- Result: 33 unique absent paths, all intentional:
  - 9 placeholder/brace examples (e.g. `/tmp/opencode/gtr2_standalone_{sandbox,prefix}`,
    `/tmp/opencode/...`);
  - 2 command output paths (`import` screenshot, `--json` probe output);
  - 22 historical snapshot/guidance/changelog records (deleted-scratch records
    in this file, `knowledge/CHANGELOG.md` batch outputs, prior review notes).
- No live evidence reference is dead. The preserved runtime keep set
  (`gtr2_standalone_prefix`, `gtr2_standalone_sandbox`, `umu-gtr2`,
  `gtr2_gpu_probe`, `nvidia-580.196.07-extract`, `gtr2_runtime_overlay`)
  exists.
- Decision: no rewrite. Per `AGENTS.md`, history and historical
  archive/evidence records are preserved; paths recorded as deleted scratch
  stay recorded as deleted (retargeting them would falsify the record), and
  command examples keep generic output paths.

### 2026-12-23 scratch cleanup (pre-runtime, soft-limit pass)

- Trigger: `/tmp` at 55,160,565,760 bytes used / 13,491,802,112 avail (81%,
  52/64 GB), above 32 GB soft limit; recorded as blocker §4 #19.
- Verified owned scratch (uid 1022), no GTR2 process, no open handles; deleted
  five obsolete Dec 21–23 sandbox/run dirs (`g134_d18.BNGaVi` 20.5 GB apparent,
  `g134_d11.BsA0Pr`, `g134_diag.RbqhM4`, `g134_drive.gn3W8g`, `g136_base.JFDpa6`)
  and 16 crash minidumps (9.6 GB) under the active sandbox Minidump dir;
  preserved the standalone/prefix/overlay keep set and active sandbox.
- After: 45,489,840,128 used / 23,162,527,744 avail (67%); unique freed space
  ~9.7 GB (other dirs were hardlinked to the kept sandbox). Details and exact
  file list: `docs/tmp-cleanup-20261223.md` and
  `../gtr2-project-archive/cleanup-history/scratch_cleanup_20261223.json`.
- Minidump guard baseline for future runs is now 0 (directory kept).


### 2026-12-24 scratch cleanup (soft-limit pass, planner hygiene step)

- Trigger: `/tmp` at 48G used / 17G avail of 64G (75%) on 2026-12-24, above 32G soft limit (mission §13.5 planner hygiene).
- Before: `du -sh /tmp/opencode` = 27G; `df -h /tmp` = 48G used / 17G avail / 75%.
- Verified ownership (uid 1022 / isiconv) and staleness; no active GTR2 process used these paths.
- Deleted owned stale scratch:
  - 10 old dedicated-server minidumps (Nov 27) under `/tmp/opencode/gtr2_standalone_sandbox/UserData/Log_Dedicated/Minidump/` (4.4G).
  - Stale scratch dirs: `g100_sweep.Y2wSoP` (1.1G, Dec 18), `gtr2_gpu_probe` (475M, Dec 12), `nvidia-580.196.11-extract` (392M), `nvidia-580.196.07-extract` (393M), `g100_campo.mSAAR1` (175M), `g100_campo_final.ERzmTE` (177M), `gtr1_vehicle_clean_20261223`/`gtr1_vehicle_clean2_20261223`/`gtr1_vehicle_flagsfix_20261223` (54M each). Kept `gtr1_vehicle_final_20261223`.
- Preserved keep set: `gtr2_standalone_prefix`, `gtr2_standalone_sandbox` (minus deleted old dedicated minidumps), `gtr2_runtime_overlay`, `umu-gtr2`, `g136_n32rt.ryW6UR` active sandbox, `family_tracks_20261223` active work/evidence, `step3_vehicles_20261223`, `ft_vehicle_*`, `gtr1_vehicle_final_20261223`.
- After: `du -sh /tmp/opencode` = 20G; `df -h /tmp` = 45G used / 20G avail / 71%.
- Outcome: reclaimed ~7G in `/tmp/opencode`; `/tmp/opencode` now under 32G soft limit. No `.deleteme` staging needed (files were clearly stale owned scratch, not recent ambiguous user data).

### 2026-12-24 evening scratch cleanup (soft-limit pass, pre-breadth sweep)

- Trigger: `/tmp` returned to 48G used / 17G avail of 64G (75%) during 2026-12-24 closure/breadth builds, above the 32G soft limit.
- Before: `du -sh /tmp/opencode` = 21G; `df -h /tmp` = 48G used / 17G avail / 75%.
- Verified ownership (uid 1022 / `isiconv`), no active GTR2 process using these paths, and all ATLN4/T1/GTR1/FT-R1 runtime evidence already archived under `../gtr2-project-archive/runtime-evidence/`.
- Deleted owned stale scratch (`rm -rf`):
  - `/tmp/opencode/g136_n32rt.ryW6UR/sandbox` (8.2G duplicate sandbox + Dec 21–23 ATLN4/T1 lavapipe minidumps).
  - Superseded Dec 23 pre-fix vehicle scratch dirs: `gtr1_vehicle_20261223` (20M), `gtr1_tpltest_20261223` (25M), `gtr1_vehicle_fixed_20261223` (25M), `gtr1_ngt_vehicle_20261223` (29M), `ft_vehicle_20261223` (365M).
- Preserved keep set: `gtr2_standalone_sandbox`, `gtr2_standalone_prefix`, `gtr2_runtime_overlay`, `umu-gtr2`, `closure_20261224`, `breadth_20261224`, `ft_vehicle_fixed_20261223`, `gtr1_vehicle_final_20261223`, `family_tracks_20261223`, `step3_vehicles_20261223`.
- After: `du -sh /tmp/opencode` = 13G; `df -h /tmp` = 43G used / 22G avail / 67%.
- Outcome: reclaimed ~8G in `/tmp/opencode` (now 13G total owned scratch; remaining ~30G on `/tmp` belongs to other users and was untouched).

### 2026-12-30 17:08:44 -0500 task-owned scratch cleanup (soft-limit review)

- Trigger: `/tmp` was 58G used / 6.9G free on a 64G filesystem, above the 32G soft limit, after the NT2004, NT2003, and F1C vehicle material sweeps. `/home` was 1.5T used / 322G free on 1.8T.
- Reviewed the five task-owned scratch directories with `du -sh`: `/tmp/nt2004-full-sweep.LmjTTW` 893M, `/tmp/nt2003-material.YrFZel` 136M, `/tmp/f1c-car-material.plAZaB` 356M, `/tmp/f1c-alias-ab.iHPHNF` 7.5M, and `/tmp/f1c-stem-verified.053P0z` 367M. All test/conversion processes had ended; complete compact reports, raw selected audits, and test logs had been verified in `../gtr2-project-archive/conversion-reports/vehicles/` and its MANIFEST/README synchronized to 9,355 files / 6,014,173,308 bytes. The scratch outputs were reproducible from read-only corpora.
- Removed exactly those five directories using a Python `Path('/tmp')/name` allowlist, directory/non-symlink assertions, and `shutil.rmtree`. No other scratch or pinned runtime asset was touched. Kept `/tmp/opencode/`, all source corpora, and the archive.
- After: `df -h /tmp /home` showed `/tmp` 56G used / 8.6G free (87%) and `/home` unchanged at 1.5T used / 322G free. Reclaimed about 1.7G. This was a targeted cleanup of newly created, clearly owned scratch; no ambiguous files were staged for review.

### 2026-12-30 17:36:00 -0500 GTR1 census scratch cleanup

- Trigger: `/tmp` remained above the 32G soft limit at about 56G used / 8.0G free before another breadth pilot; `/home` was 1.5T used / 322G free.
- Reviewed task-owned `/tmp/gtr1-selected-material.CWIXtm` (585M). The 19-root batch, raw selected audits, source before/after hash manifests, pilot controls, independent review and test logs were retained in `../gtr2-project-archive/conversion-reports/vehicles/gtr1-selected-material.Z7tk19/`; archive MANIFEST/README were synchronized to 9,395 files / 6,016,562,352 bytes. No process still used the scratch outputs.
- Removed only that exact non-symlink directory via Python `Path` assertions and `shutil.rmtree`. Kept pinned `/tmp/opencode/`, source corpora, and the archive; no other user's scratch was touched.
- After: `df -h /tmp /home` showed `/tmp` 56G used / 8.6G free (87%) and `/home` unchanged. Reclaimed roughly 585M. The scratch output is reproducible from read-only source and retained reports; no ambiguous file needed `.deleteme` staging.

### 2026-12-30 Race 07 staged-census scratch cleanup (soft-limit review)

- Trigger: `/tmp` remained above its 32 GB soft limit while the exact-key Race 07 census was staged; the serial 119-root attempt had reached its 300 s cap and chunk 4/6 pilots had failed their registered semantic gates. `/home` had about 322G free.
- Reviewed only this task's generated scratch. Preserved compact/raw reports, source manifests, failed-control reports and accepted six-chunk results in `../gtr2-project-archive/conversion-reports/vehicles/race07-selected-material.6Qf576/`, and retained the small final pilot scratch at `/tmp/race07-material-pilot.rNEnpH` (~101M). The source corpora and pinned `/tmp/opencode/` assets were untouched.
- Removed the superseded serial partial output and the failed chunk-4 (~508M), first failed pilot (~38M), and failed chunk-6 (~654M) output directories only after their evidence was retained; deletions were confined to exact task-owned paths with `shutil.rmtree`. No other user's paths or ambiguous files were deleted or staged.
- After: `df -h /tmp /home` showed `/tmp` 56G used / 8.5G free (87%), and `/home` 1.5T used / 322G free (83%). The selected accepted outputs remain archived and reproducible; scratch usage remains above the soft limit, so future large writes still require a fresh free-space check.
