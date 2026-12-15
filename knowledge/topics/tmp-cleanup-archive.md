# TMPDIR cleanup and project archive

## What this is

Quick reference for the 2026-12-01 → 2026-12-15 scratch cleanup series (root
was `$HOME/tmp`, migrated to standard `TMPDIR`/`/tmp` on 2026-12-15) and the
resulting permanent sibling archive at **`../gtr2-project-archive/`**. Use this
topic to find preserved evidence/tools/runtime manifests and avoid treating
curated artifacts as disposable scratch.

## Current state (verified 2026-12-15, after migration back to `/tmp`)

- **Scratch root:** use `${TMPDIR:-/tmp}` (standard `TMPDIR`, `/tmp` fallback
  when unset/empty). `$HOME/tmp` was moved to `/tmp` and removed on 2026-12-15
  16:31 -0500: `/tmp/opencode/` holds the restored Wine runtime (3.6 GB), and
  `/tmp/` also has the 65 `tmp*` scratch dirs (3.9 GB), `audio_ui_compare_20261215/`
  (37 MB), and the active `.bun-1022-*` caches (identical old source duplicates
  deduped). `/tmp` is 8.0 GB used / 56–57 GB free (13%); `/home` is 324 GB free
  (83%). The restored runtime's 2,668 absolute symlinks and ICD/config paths
  were updated to `/tmp/...`; smoke `umu-run cmd.exe /c ver` exited 0
  (`Microsoft Windows 10.0.19045`, log
  `/tmp/opencode/umu-gtr2/smoke_umu_tmpdir_move.log`). `${TMPDIR:-/tmp}/deleteme`
  (207 GB) was deleted on 2026-12-15 with explicit user permission; `/home`
  went from 193 GB free (90% used) to ~392–393 GB free (79% used) after that
  cleanup. **Durability caveat:** `/tmp` is a shared 64 GB loop and active
  `systemd-tmpfiles` has `q /tmp 1777 root root 10d` (idle >10 days may be
  cleaned); the restored runtime is pinned at `/tmp/opencode/` and needs a
  durable copy outside `/tmp` for long-term preservation.
- **Three old keep folders** (`../tmpdir-cleanup-keeps-20261201/`,
  `../tmpdir-cleanup-keeps-20261210/`, `../tmpdir-cleanup-keeps-20261214/`)
  no longer exist. Their contents were merged and semantically reorganized on
  2026-12-15 into **`../gtr2-project-archive/`**. Not moved back into `${TMPDIR:-/tmp}`
  because TMPDIR is disposable scratch under the 32/64 GB cleanup policy.
- **Archive inventory:** 1,636 files on disk; updated `MANIFEST.json` lists **1,635
  entries**, **103,621,882 bytes (~103.62 MB)** (incl. 2026-12-15 vehicle/
  batch/audit/physics/coverage reports) with relative path, bytes and
  SHA-256 (self-check: 0 bad/unlisted). Four exact duplicate root scripts were
  consolidated by SHA-256; all other files moved unchanged.
- **Restored runtime:** now at **`/tmp/opencode/`** (standard
  **`${TMPDIR:-/tmp}/opencode/`** with `TMPDIR` unset):
  - `umu-gtr2/` (UMU-Proton-11.0-2e + pinned steamrt4 + `prefix` with
    `AeDebug Debugger=/bin/true` + `WineDbg AutoDebugger=0`)
  - `gtr2_gpu_probe/` (`pfx` with `Graphics=x11`, `ALSAOutputDevices="null"`
    DRIVE sound fix + tools/logs)
  - `nvidia-580.196.07-extract/32/` + `nvidia_icd.i686.json`
  - `gtr2_runtime_overlay/` (DXVK/native DLLs + Config/UserData)
  Smoke `umu-run cmd.exe /c ver` → exit 0, `Microsoft Windows 10.0.19045`;
  known wineserver `\Device`/`null+0x36E` blocker remains (in-game acceptance
  still blocked). Runtime details/rebuild: `../gtr2-project-archive/RESTORED_RUNTIME.md`.

## Archive layout (`../gtr2-project-archive/`)

| Path | Contents / old location |
|---|---|
| `README.md` | Archive guide, provenance, counts, rules |
| `MANIFEST.json` | Master manifest (path/bytes/SHA-256) replacing old `KEEP_MANIFEST.json`; original preserved in `cleanup-history/` |
| `RESTORED_RUNTIME.md` | Restored runtime paths/sizes, smoke evidence, sandbox rebuild command |
| `conversion-reports/` | Reports/manifests/audits/measurements only (no converted outputs): `whole-game/` (incl. old 2026-12-01 extracts at `whole-game/20261201-early/`), `race07/` (incl. old 2026-12-10 `wholegame_tracks2` at `race07/20261210-wholegame-tracks2/`, texture audits), `corpus-runs/` (MTS/GSC/F1/RaceRoom/SCGT), `tracks/` (per-layout reports + `layout-lists/` + `standalone-reports/`), `vehicles/`, `validation/` |
| `runtime-evidence/` | `acceptance/` (cited screenshots/logs), `drive-evidence/<track>/`, `track-files/{Hill,Monza}/`, `fault-debugging/`, `configs/` (`gtr2_full_sandbox` Config/PLR/patch recipe, `gtr2_gpu_probe_user.reg`, `gtr2config-snapshots/`, `nvidia_icd.i686.json`), `diagnostics/` |
| `tools-and-scripts/` | `scripts/` (200 files: probes, GTR2 nav/input, C/GDB/debug helpers, run wrappers, `send_enter.vbs`, `cabextract`, `run_with_keyd.bat`), `tools/` (`win_click.py`, `xdotool`, `python-win32/`), `runtime-debug-tools/` (former `gtr2_gpu_probe/tools/`), `reference-mts-importer/` (former `f1c_mts_importer/`) |
| `cleanup-history/` | `cleanup-manifests/20261207/`, `cleanup-manifests/20261213/`, `original-keep-manifest-20261214.json`, `README-20261214-original.md` |
| `plan-drafts/` | 5 historical `docs/current-mission.md` §12 drafts (2026-12-12 → 2026-12-14) |

## Finding something

```bash
ARCHIVE=$HOME/rfactortools2gtr2/gtr2-project-archive
grep -i '<name>' "$ARCHIVE/MANIFEST.json"
# Verify manifest integrity
python3 - "$ARCHIVE" <<'PY'
import json, sys
from pathlib import Path
a = Path(sys.argv[1]); m = json.loads((a / 'MANIFEST.json').read_text())
bad = [f['path'] for f in m['files']
       if not (a / f['path']).is_file()
       or (a / f['path']).stat().st_size != f['bytes']]
print(len(m['files']), 'entries; bad:', bad)
PY
```

- Reports/expected conversion counts: `conversion-reports/...` + `docs/current-mission.md` §12 / `docs/conversion-matrix.md`.
- Runtime helper scripts/tools: `tools-and-scripts/scripts/`, `tools-and-scripts/tools/`, `tools-and-scripts/runtime-debug-tools/`.
- Runtime evidence: `runtime-evidence/acceptance/`, `drive-evidence/`,
  `fault-debugging/`, `diagnostics/`; patch recipe at
  `runtime-evidence/configs/gtr2_full_sandbox/GTR2.exe.patch-recipe.json`.
- Full old→new mapping, dedupe hashes and verification commands:
  `docs/archive-reorganization-20261215.md` (repo).

## Rules going forward

- **Do not move `../gtr2-project-archive/` back into `${TMPDIR:-/tmp}`.** TMPDIR is
  disposable scratch; keep-worthy evidence/tools live outside TMPDIR (`../`).
- Archive is **outside git** intentionally (game-derived screenshots/configs/
  patch diffs, read-only reference MTS importer source, third-party Python 3.12
  embeddable runtime with license). Do not copy those into the repo.
- Preserve restored runtime (`/tmp/opencode/`, i.e. `${TMPDIR:-/tmp}/opencode/`
  with `TMPDIR` unset; 3.6 GB) unless user directs otherwise; it is protected in
  `AGENTS.md`.
- Shared-TMPDIR rules (2026-12-15): respect the filesystem maximum size, monitor
  `df -h "${TMPDIR:-/tmp}"`, clean our own old/unneeded scratch as we go and
  when space runs low, handle ENOSPC gracefully (stop writes, preserve reports,
  clean own scratch, retry bounded), and use secure random names with `mktemp`
  / Python `tempfile` because `/tmp` is shared with other users.
- If archive is reorganized again, update `MANIFEST.json`, archive README,
  `docs/archive-reorganization-20261215.md`, this topic and repo references in
  the same change.
- Keep the 2026-12-15 post-cleanup sanity record in mind: quick tests
  **255 tests / 0 failures / 3 skipped (171 s)**; bounded F12002 MTS conversion
  **1 scanned → 1 written/parsed**; bounded GSC Brasilia track package
  regeneration **7 archives, 5 converted, 358 copied, 0 failed, audit 0
  problems**; runtime `cmd.exe /c ver` smoke exit 0.
- Post-migration `/tmp` sanity (2026-12-15 16:49 -0500): `TMPDIR` unset/empty
  → `/tmp`, custom value honored; no old-path symlinks/refs; quick tests
  **305/0/3 (46 modules, 31.1 s)**; bounded GSC Brasilia track conversion
  **7 archives, 12 converted, 465 copied, 0 failed, 477 written, 4 configs**,
  scratch cleaned; runtime smoke exit 0 with `Microsoft Windows 10.0.19045`;
  archive manifest 1,635 entries / 103,621,882 bytes clean; archived canonical
  `start_gtr2.sh` repointed to `${TMPDIR:-/tmp}` (historical probe scripts keep
  old hard-coded paths per archive README).

## Source records

- `docs/tmpdir-migration-20261215.md` — full 2026-12-15 TMPDIR→`/tmp` migration retrospective/runbook: timeline, commits, inventory, commands, verification, pitfalls, outside-git changes, follow-ups.
- `docs/tmp-cleanup-20261214.md` — cleanup retrospective, timeline, recovery guide.
- `docs/archive-reorganization-20261215.md` — reorganization process, mapping, dedupe, verification.
- `docs/tmpdir-policy.md` — scratch policy, 32/64 GB limits, per-date reviews/executions.
- `docs/gtr2-runtime-setup.md` — working runtime/sandbox recipe.
- `../gtr2-project-archive/README.md`, `MANIFEST.json`, `RESTORED_RUNTIME.md`.
