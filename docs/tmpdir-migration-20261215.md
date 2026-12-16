# TMPDIR migration retrospective & runbook (2026-12-15)

Status: **completed and verified**. This records the full 2026-12-15 session
that standardized scratch handling on `TMPDIR` (falling back to `/tmp`),
moved all `$HOME/tmp` contents to `/tmp`, verified project workflows, and
hardened the instructions/policy for a shared, size-limited `/tmp`.

Related records:
- `docs/tmpdir-policy.md` — live policy, migration execution record, sanity
  results, cleanup/staging rules, shared-TMPDIR capacity/ENOSPC/secure-name rules.
- `knowledge/topics/tmp-cleanup-archive.md` — archive/runtime quick reference.
- `docs/gtr2-runtime-setup.md` — runtime setup/runbook.
- `../gtr2-project-archive/RESTORED_RUNTIME.md`, `../gtr2-project-archive/MANIFEST.json`.
- `CHANGES.md`, `knowledge/CHANGELOG.md` — release/knowledge changelogs.

## Session commits (pushed to `origin/master`)

| Commit | Change |
|---|---|
| `c638c6a` | Standardize scratch paths on `TMPDIR` with `/tmp` fallback (52 Python files incl. 48 tests; docs/archive docs/instructions). |
| `e386e44` | Migrate all `$HOME/tmp` scratch + restored runtime to `/tmp`, fix path links/ICDs, update docs/archive. |
| `b2f5c23` | Post-migration `/tmp` sanity checks, archived canonical `start_gtr2.sh` path fix, docs/changelog. |
| `96e1c7b` | Robustness review: `/tmp` durability/systemd-tmpfiles + pinned-runtime caveats, stale archive count fix, remaining literal `/tmp` test paths normalized. |
| `348c5a5` | Record shared-TMPDIR capacity/cleanup/ENOSPC/secure-naming instructions. |
| `6b8f935` | Document full TMPDIR→/tmp migration retrospective and runbook (this file). |
| `440bba5` | Update `docs/handoff-20261215.md` (current handoff + preserved 15:25 appendix), current-mission status/index/changelogs. |
| `a11a0ca` | Clarify git push reporting instructions (`AGENTS.md`/`CHANGES.md`). |

During the migration session itself no push was performed; later on explicit user
prompts `pre_push_check.py` passed and pushed `b172505..440bba5` (7 commits) and
`440bba5..a11a0ca` (1 commit); separate no-op pushes reported 0 commits.
Future pushes require a fresh explicit prompt and `python3 pre_push_check.py`
passing. A later handoff-refresh commit is local/unpushed until explicitly
requested.

## Starting state (before changes)

- `TMPDIR` was **unset**; `~/.bashrc` had a stale commented
  `#export TMPDIR=$HOME/tmp` line. Scratch tools/tests fell back inconsistently
  (many used `os.environ.get("TMPDIR", "/tmp")`, which returns `""` if
  `TMPDIR=""` is exported empty).
- `$HOME/tmp` was on `/home` and totaled **7.5 GB** (8,014,682,738 apparent bytes):
  - `opencode/` **3.6 GB** restored GTR2 Wine/UMU-Proton/DXVK runtime:
    `umu-gtr2/` 2.7G, `gtr2_gpu_probe/` 475M,
    `nvidia-580.196.07-extract/` 393M, `gtr2_runtime_overlay/` 86M,
    `nvidia_icd.i686.json`, `sanity_runtime_smoke.log`.
  - **65 `tmp*` scratch dirs**, 3.9G, 480 files, created 2026-12-15
    01:19–15:23 (leftover track/test conversions: `Macau_2008` x26,
    `HAT_Dedicated` x13, `Brno_2007` x13, `Marrakech` x12, `Chayka` x12,
    plus `SafetyCar`, small GMT diffs, etc.). These were not listed in the
    pause handoff.
  - `audio_ui_compare_20261215/` 37M.
  - Three old `.bun-1022-*` files ~21.6M dated Dec 1.
- `/tmp` was a separate **64 GB loop-backed xfs** (`/dev/loop0`, backed by the
  host's `var/fsimgs/tmpfile` image path; mount options included
  `nosuid,nodev,relatime,seclabel,...`), 519M used / 64G free.
  `/tmp/opencode` existed empty and owned by `isiconv`;
  `/tmp/opencode-pty-1022` and active `/tmp/.bun-1022-*` existed.
- Old docs/handoff claimed `/tmp/opencode` had once been a symlink to another
  user's directory; by this session `/tmp/opencode` was a normal owned
  directory, so the old blocker no longer applied.

## Phase 1 — standardize on `TMPDIR` + `/tmp` fallback (`c638c6a`)

- **Python:** replaced `os.environ.get("TMPDIR", "/tmp")` (and the
  `__import__("os")` variants) with `os.environ.get("TMPDIR") or "/tmp"` so
  both **unset and empty** `TMPDIR` fall back to `/tmp`; 165 fallback
  expressions across 48 Python test/tool files now handle empty strings.
- **Tools:**
  - `text_convert.py` fallback fixed.
  - `gtr2_drive_linux.py`: `--log`/`--aiw`/`--plr` defaults use
    `TMPDIR`/`/tmp`; made X11 display connection **lazy** (`_init_x()`) because
    importing it without X `:79` previously segfaulted in `_find_top()`;
    `--check-bindings` now works headlessly; `_read_plr_bindings` uses a
    context manager (no ResourceWarning).
  - `gtr2_x11_nav.py` / `gtr2_screen_nav.py` default output paths use
    `TMPDIR`/`/tmp`.
- **Tests:** `tests/test_plr_bindings.py` now writes its fixture under
  `TMPDIR`/`/tmp` via `TemporaryDirectory` instead of assuming
  `/tmp/plr_test.PLR`; later (`96e1c7b`) 8 more test modules had remaining
  literal `/tmp/...` CLI paths normalized.
- **Instructions/docs:** `AGENTS.md`, `docs/tmpdir-policy.md`, cleanup/runtime
  docs, `docs/current-mission.md`, `docs/next-plan.md`,
  `docs/handoff-20261215.md`, `knowledge/INDEX.md` and topics updated to
  `${TMPDIR:-/tmp}` (shell) / `os.environ.get("TMPDIR") or "/tmp"` (Python).
  Historical cleanup records were normalized with an explicit note that the
  old root was `$HOME/tmp`.
- **Archive docs:** `../gtr2-project-archive/README.md`,
  `RESTORED_RUNTIME.md`, `runtime-evidence/README.md` updated and
  `MANIFEST.json` recomputed (initial total changed from 103,620,330 bytes as
  docs were edited; final after all later edits is **103,621,882 bytes**,
  1,635 entries, SHA-256 self-check clean).
- **Outside git:** `~/.bashrc` line `#export TMPDIR=$HOME/tmp` was replaced by
  `# TMPDIR is unset by default; scratch tools fall back to /tmp when unset or empty.`
- Verification: compileall, targeted `test_plr_bindings` with unset/empty/custom
  `TMPDIR`, quick tier 305 tests / 0 failures / 3 skipped (46 modules; 30.4 s
  final run after load dropped), `pre_push_check.py` PASS.

## Phase 2 — physical migration to `/tmp` (`e386e44`)

- **Pre-checks:** no process referenced `$HOME/tmp`; `/tmp` had 64G free;
  collisions were only empty `/tmp/opencode` and three `.bun-1022-*` files
  whose **SHA-256 matched** the active `/tmp/.bun-1022-*` files
  (`.node` 514,960 B, two `.so` 12,846,400 B / 8,914,264 B).
- **Move:** removed empty `/tmp/opencode`; copied with `rsync -aH`
  `$HOME/tmp/opencode` -> `/tmp/opencode`,
  `$HOME/tmp/audio_ui_compare_20261215` -> `/tmp/`,
  and all 65 `$HOME/tmp/tmp*` -> `/tmp/`. Verified every pair with
  `rsync -aHnc --delete --itemize-changes` (0 checksum differences), then
  removed source copies with `nice -n 10 ionice -c 3 rm -rf` and removed
  empty `$HOME/tmp`. The three `.bun` source duplicates were removed after
  `cmp -s` confirmed identical to the active `/tmp` copies (destination left
  untouched).
- **Runtime path fixes:** updated **2,668 absolute symlinks** under
  `/tmp/opencode` from `$HOME/tmp/...` to `/tmp/...` (5,810 symlinks
  total in `/tmp/opencode`; 0 old-target symlinks remain); updated both
  `nvidia_icd.i686.json` copies (main + mirrored under
  `umu-gtr2/data/vulkan/icd.d/`), 3 `config_info` files and other text refs
  (54 text files total; 0 literal `$HOME/tmp` refs remain); removed 16
  stale Proton `__pycache__` dirs whose bytecode embedded old paths.
  `umu-gtr2/prefix` has **0 broken symlinks**; `gtr2_gpu_probe/pfx` keeps only
  its 4 pre-existing stale `/dev/sdd*` DOS-device links.
- **After:** `/home` 324G free (83%), `/tmp` 8.0G used / 56–57G free (13%);
  `/tmp/opencode` 3.6G; `$HOME/tmp` absent.
- **Smoke:** `umu-run cmd.exe /c ver` with
  `WINEPREFIX=/tmp/opencode/umu-gtr2/prefix`,
  `PROTONPATH=/tmp/opencode/umu-gtr2/UMU-Proton-11.0-2e-x86_64`,
  `XDG_DATA_HOME`/`UMU_FOLDERS_PATH` under `/tmp/opencode/umu-gtr2/data`,
  `UMU_RUNTIME_UPDATE=0`, `PROTON_USE_XALIA=0`, `VK_ICD_FILENAMES` pointing at
  `/tmp/opencode/nvidia_icd.i686.json` and host x86_64 ICD, `LD_LIBRARY_PATH`
  pointing at `/tmp/opencode/nvidia-580.196.07-extract/32`, `ulimit -u 400`,
  `timeout 120 nice -n 10 ionice -c 3` -> **exit 0**,
  `Microsoft Windows 10.0.19045` (log
  `/tmp/opencode/umu-gtr2/smoke_umu_tmpdir_move.log`). Known `null+0x36E`
  page-fault messages remain; in-game acceptance still blocked.
- Docs/archive/manifest updated; changelog entry added.

## Phase 3 — post-migration sanity checks (`b2f5c23`)

- `TMPDIR` unset/empty resolve `/tmp`; non-empty custom `TMPDIR` honored;
  headless `gtr2_drive_linux.py --plr <temp> --check-bindings` prints
  `PLR bindings: Clutch In=16` and exits 0.
- **Quick tier:** 305 tests / 0 failures / 3 skipped, 46 modules, 31.1 s.
- **Bounded GSC track conversion** (command shape:
  `python3 track_to_gtr2.py ../isimotor/GameStockCar/GameData/Locations/Brasilia
  ../isimotor/GameStockCar/GameData/Locations/Brasilia/BrasiliaStockCar
  <tmp>/BrasiliaStockCar --limit 3 --jobs 1 --report <tmp>/report.json`
  with `<tmp>` a `mktemp -d -p /tmp/opencode sanity_track_XXXXXX` dir):
  **7 archives, 12 converted, 465 copied, 0 failed, 477 written, 4 configs,
  TRK `BrasiliaStockCar.trk`**; files included `AdPackStockcar.gtr`,
  `BrasiliaMesh.gtr`, `BrasiliaOval.gtr`, `BrasiliaStockMesh.gtr`,
  `BrasiliaTextures.gtr`, `commonmaps.gtr`, `patch.gtr`; sanity dir removed
  afterward. (`track_package_report.py` CLI expects a reports source, so it
  was not used for this quick check.)
- **Runtime smoke** repeated with fresh log
  `/tmp/opencode/umu-gtr2/smoke_umu_tmpdir_sanity.log` -> exit 0,
  `Microsoft Windows 10.0.19045`; no lingering Wine/GTR2 processes.
- **Archived canonical launcher fix:** `../gtr2-project-archive/tools-and-scripts/scripts/start_gtr2.sh`
  still hard-coded `$HOME/tmp/opencode`; repointed to
  `${TMPDIR:-/tmp}/opencode` and `$HOME/.local/bin/umu-run` (bash syntax
  checked). This changed archive manifest; total after this step was
  103,621,252 bytes. Other **139 historical archive scripts** still contain
  old hard-coded paths (121 under `tools-and-scripts/scripts/`, 18 under
  `tools-and-scripts/runtime-debug-tools/` — see follow-ups); archive README
  documents this. 9 archive markdown evidence/plan/cleanup files also keep old
  path text as historical records.

## Phase 4 — robustness review, durability & shared-TMPDIR rules (`96e1c7b`, `348c5a5`)

- **Archive README count drift fixed:** provenance line had stale
  `103,620,330` bytes; corrected to `103,621,252` then final
  **103,621,882** after adding durability/launcher notes (1,635 entries,
  SHA-256 self-check clean).
- **Durability finding:** `/usr/lib/tmpfiles.d/tmp.conf` contains
  `q /tmp 1777 root root 10d` and `systemd-tmpfiles-clean.timer` is active
  (daily; observed last run 16:05, next 16:05 next day). `tmpfiles.d` default
  age-by is `abcmABM` (atime/birth/ctime/mtime; directories ignore ctime), so
  the freshly copied runtime files are protected now by new birth/ctime but
  can be purged if idle >10 days. The restored runtime is **pinned at
  `/tmp/opencode/`** and does **not** follow a custom `TMPDIR` value. Notes
  added to `AGENTS.md`, `docs/tmpdir-policy.md`, `docs/gtr2-runtime-setup.md`,
  cleanup-archive topic, and archive runtime docs; recommendation: durable
  backup outside `/tmp` or root tmpfiles exclusion for long-term preservation.
- **Shared filesystem facts:** `/tmp` is shared; at 17:02 `df -h /tmp` showed
  **20G used / 44G free (32%)** while `du -sh /tmp` showed **7.6G** (other
  users/open-deleted files account for the gap). Policy now says monitor
  `df -h "${TMPDIR:-/tmp}"`, not just `du` of our files; limits count our
  scratch usage (soft 32 GB / hard 64 GB; respect the 64 GB filesystem max and
  keep headroom).
- **Shared TMPDIR instructions recorded** in `AGENTS.md`,
  `docs/tmpdir-policy.md`, `docs/resource-limits.md`, and the cleanup-archive
  topic: respect filesystem maximum size; monitor `df -h`; clean our own old
  unneeded files/folders **as we go** and when space runs low; never touch
  other users' files; gracefully handle ENOSPC (stop writes cleanly, preserve
  small reports/evidence, clean own scratch, verify space, retry bounded);
  use secure random names via `mktemp` (`mktemp -d -p "${TMPDIR:-/tmp}"
  name.XXXXXX`) or Python `tempfile`, never predictable names.
- **Tests:** remaining literal `/tmp/...` CLI paths in 8 test modules
  (`test_gmt_layout`, `test_gtl_to_gtr2`, `test_gtr1_to_gmt`, `test_isi_crypt`,
  `test_jca_crypt`, `test_rf1_to_gtr2`, `test_runtime_sandbox`,
  `test_vrl_to_gmt`) switched to `os.environ.get("TMPDIR") or "/tmp"`.
  Code-wide scan: 0 old `environ.get("TMPDIR", "/tmp")` patterns, 0 literal
  `/tmp` path strings outside the fallback expression, 0 absolute
  personal-home-path strings in tracked docs.
- Quick tier after these changes: **305 tests / 0 failures / 3 skipped
  (46 modules, 32.3 s and 31.7 s)**; `pre_push_check.py` PASS.

## Current verified state (end of session)

- Scratch root resolves via standard `TMPDIR`, `/tmp` fallback (`TMPDIR`
  currently unset). `$HOME/tmp` is **absent**.
- `/tmp/opencode/` (3.6 GB restored runtime) pinned; runtime smoke logs:
  - `/tmp/opencode/umu-gtr2/smoke_umu_restore.log` (2026-12-14 restore)
  - `/tmp/opencode/umu-gtr2/smoke_umu_tmpdir_move.log` (move)
  - `/tmp/opencode/umu-gtr2/smoke_umu_tmpdir_sanity.log` (post-migration check)
- `/tmp/` also contains the moved 65 `tmp*` scratch dirs (3.9 GB; still
  cleanup candidates) + `audio_ui_compare_20261215/` (37 MB) + active
  owner-only `.bun-1022-*` caches + `/tmp/opencode-pty-1022`.
- `/tmp/opencode`: 5,810 symlinks; 0 old-target; 436 pre-existing broken
  symlinks across the extracted SteamRT platform trees (unchanged); prefix 0
  broken; GPU-probe prefix 4 stale `/dev/sdd*` links.
- Archive `../gtr2-project-archive/MANIFEST.json`: 1,635 entries /
  **103,621,882 bytes**, SHA-256 self-check clean.
- `/home` ~336G free (82% used) currently; `/tmp` shared usage fluctuates
  (20G/44G free at 17:02); project scratch ~7.6G disk (`du`).

## Pitfalls encountered (for future sessions)

1. **PII check false positives:** literal absolute home-directory paths in
   tracked docs trigger `pre_push_check.py` / `test_pre_push_check`; use
   `$HOME/...` in docs. A literal host image path with `home/var` components also
   triggered a false positive; describe host paths relative
   (`var/fsimgs/tmpfile`).
2. **Blind path replacements:** bulk replace of `$HOME/tmp` turned
   “never hard-code `$HOME/tmp`” and historical “was `$HOME/tmp`” notes into
   nonsense; always review output of bulk doc replacements.
3. **Archive manifest drift:** every archive doc/script edit requires
   `MANIFEST.json` bytes/SHA-256 + `counts.bytes` update and repo count
   references; the archive README total drifted once and was caught in review.
   Consider an automated consistency check.
4. **Cross-filesystem move:** verify with checksum dry-run
   (`rsync -aHnc --delete`) before deleting source; check name collisions
   (hidden `.bun` files) and don't overwrite active destination files.
5. **Absolute symlinks in Wine prefixes:** 2,668 symlinks + mirrored ICD JSON
   must be updated when relocating; check broken links and avoid stale
   `__pycache__` paths.
6. **Shared `/tmp`:** `df` and `du` differ because of other users/deleted-open
   files; monitor `df`, keep headroom, use random names (not predictable
   `/tmp/...` defaults).
7. **X11 import side effect:** `gtr2_drive_linux.py` originally opened X `:79`
   and called `_find_top()` at import, segfaulting headless tests; lazy
   `_init_x()` fixed it.

## Reproduction / verification commands

```bash
# TMPDIR fallback
unset TMPDIR; echo "${TMPDIR:-/tmp}"
TMPDIR=; echo "${TMPDIR:-/tmp}"
python3 -c 'import os; print(os.environ.get("TMPDIR") or "/tmp")'

# Path / manifest checks
find /tmp/opencode /tmp/audio_ui_compare_20261215 /tmp/tmp* -type l -lname "$HOME/tmp/*" | wc -l   # 0
grep -ral "$HOME/tmp" /tmp/opencode | wc -l                                                         # 0
find /tmp/opencode/umu-gtr2/prefix -xtype l | wc -l                                                  # 0

ARCHIVE=$HOME/rfactortools2gtr2/gtr2-project-archive
python3 - "$ARCHIVE" <<'PY'
import json, sys, hashlib
from pathlib import Path
a = Path(sys.argv[1]); m = json.loads((a / 'MANIFEST.json').read_text())
bad = [f['path'] for f in m['files']
       if not (a / f['path']).is_file()
       or (a / f['path']).stat().st_size != f['bytes']
       or hashlib.sha256((a / f['path']).read_bytes()).hexdigest() != f['sha256']]
print(len(m['files']), 'entries;', sum(f['bytes'] for f in m['files']), 'bytes; bad:', bad)
PY

# Runtime smoke (headless cmd.exe ver)
(
  export PATH="$HOME/.local/bin:$PATH"
  export WINEPREFIX=/tmp/opencode/umu-gtr2/prefix
  export PROTONPATH=/tmp/opencode/umu-gtr2/UMU-Proton-11.0-2e-x86_64
  export UMU_RUNTIME_UPDATE=0
  export XDG_DATA_HOME=/tmp/opencode/umu-gtr2/data
  export XDG_CACHE_HOME=/tmp/opencode/umu-gtr2/cache
  export UMU_FOLDERS_PATH=/tmp/opencode/umu-gtr2/data
  export GAMEID=gtr2-smoke
  export VK_ICD_FILENAMES=/tmp/opencode/nvidia_icd.i686.json:/usr/share/vulkan/icd.d/nvidia_icd.x86_64.json
  export LD_LIBRARY_PATH=/tmp/opencode/nvidia-580.196.07-extract/32
  export PROTON_USE_XALIA=0
  ulimit -u 400 2>/dev/null || true
  cd /tmp/opencode
  timeout 120 nice -n 10 ionice -c 3 "$HOME/.local/bin/umu-run" cmd.exe /c ver
)
# Expected: Microsoft Windows 10.0.19045, exit 0 (known null+0x36E warnings remain).
```

## Follow-ups / ideas not yet implemented

- **Predictable default output names:** `gtr2_drive_linux.py --log` defaults to
  `${TMPDIR:-/tmp}/drive_log.csv`; `gtr2_x11_nav.py` defaults to
  `${TMPDIR:-/tmp}/gtr2.png` and `gtr2_screen_nav.py` to
  `${TMPDIR:-/tmp}/gtr2_screen.png`. These are predictable names directly in
  shared `/tmp`; consider `mktemp`/randomized defaults or defaulting under the
  private `${TMPDIR:-/tmp}/opencode/` subdir.
- **Historical archive scripts:** 139 scripts still hard-code old scratch
  paths (`$HOME/tmp/opencode` etc.); canonical `start_gtr2.sh` is fixed.
  Update on demand or add wrapper/env substitution when reusing.
- **Durable runtime backup:** runtime is pinned at `/tmp/opencode/` and subject
  to systemd-tmpfiles 10-day idle cleanup; decide on a durable copy outside
  `/tmp`, or a root tmpfiles exclusion, and consider periodic access/touch if
  it must remain there.
- **Cleanup candidates:** 65 old `tmp*` dirs (3.9 GB) and
  `audio_ui_compare_20261215/` (37 MB) are moved scratch in `/tmp`; stage/clean
  after review per policy (they are old scratch from earlier work, not needed
  for current tests).
- **Central helper/test:** 165 inline `TMPDIR` fallback expressions are
  duplicated across Python files; a small shared helper plus a regression test
  for unset/empty/custom `TMPDIR` would prevent future drift.
- **Automated archive consistency check:** verify `MANIFEST.json` counts/bytes
  against archive README/repo docs to avoid stale counts after edits.
- **Custom `TMPDIR` vs pinned runtime:** if a non-empty custom `TMPDIR` is set
  later, tools default to `${TMPDIR}/opencode` while the runtime stays at
  `/tmp/opencode`; document/decide whether to move runtime, pin tools, or
  fallback to `/tmp/opencode` when `${TMPDIR}/opencode` is absent.
- **Clean status note:** commits in this session are local/unpushed; follow
  the push protocol only on a fresh explicit user prompt.
