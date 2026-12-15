# TMPDIR cleanup retrospective and recovery guide (2026-12-01 → 2026-12-14)

> **Path convention note (2026-12-15 migration):** during this cleanup series
> the scratch root was `$HOME/tmp`. Records below use the current standard
> scratch-root expression `${TMPDIR:-/tmp}` (`TMPDIR` if non-empty, else `/tmp`)
> for that same scratch root. The restored runtime currently still lives under
> `$HOME/tmp/opencode/` pending relocation to `${TMPDIR:-/tmp}/opencode/`.

This is the memory aid for the scratch cleanup series. It records what was
retained where, what was deliberately left for deletion, how to check whether
something still exists, and how to rebuild anything that is gone. It was written
on 2026-12-14 before `${TMPDIR:-/tmp}/deleteme` was removed; the deletion was carried out
on 2026-12-15 (see Execution below).

> **Status update (2026-12-15 00:04 -0500):** the hard-limit policy was invoked while
> `${TMPDIR:-/tmp}/deleteme` was ~207 GB (far above the 64 GB hard limit). After
> re-verifying the keep folder (1,576 manifest files, 0 missing) and restored
> runtime dirs (~3.6 GB), the user explicitly authorized deleting `deleteme`
> and it was removed. `/home` went from 193 GB free (90% used) to 393 GB free
> (79% used); `${TMPDIR:-/tmp}` is now 3.6 GB (`opencode/` runtime + three `.bun-*`
> caches, well under the 32 GB soft limit). See "Execution 2026-12-15" below.
> The original pre-deletion snapshot follows as historical context.
>
> **Archive reorganization update (2026-12-15 00:27 -0500):** the three
> date-named sibling folders (`../tmpdir-cleanup-keeps-20261201/`,
> `-20261210/`, `-20261214/`) were merged and semantically reorganized into
> `../gtr2-project-archive/` (1,597 files on disk; 1,596 manifest entries,
> ~102.59 MB). The old folders were removed. Paths below use the new archive
> layout; full mapping/process in `docs/archive-reorganization-20261215.md`.

Related records:
- `docs/tmpdir-policy.md` — scratch policy and detailed per-date inventory/review.
- `docs/archive-reorganization-20261215.md` — 2026-12-15 merge/reorganization process and mapping.
- `docs/tmpdir-cleanup-20261207.md` — earlier staging manifest.
- `../gtr2-project-archive/README.md` — curated contents guide.
- `../gtr2-project-archive/MANIFEST.json` — every archived file + bytes + SHA-256.
- `../gtr2-project-archive/cleanup-history/original-keep-manifest-20261214.json` — original 2026-12-14 keep manifest (pre-reorg paths).
- `../gtr2-project-archive/RESTORED_RUNTIME.md` — restored runtime manifest.
- `docs/gtr2-runtime-setup.md` — working runtime/sandbox recipe.
- `docs/current-mission.md` §12 — conversion rerun commands and expected counts.

## TL;DR — where to look first

| If you are missing… | Look here / recovery |
|---|---|
| A script, probe, report, screenshot, config or note from `${TMPDIR:-/tmp}` | Project archive `../gtr2-project-archive/`; search `MANIFEST.json` |
| The Wine/UMU-Proton/DXVK environment | Restored under `${TMPDIR:-/tmp}/opencode/`; see `RESTORED_RUNTIME.md` below |
| A converted track/car/MTS output tree | Intentionally deleted; regenerate from read-only `../isimotor/` with repo tools; reports in archive/docs give expected counts |
| The full playable `gtr2_full_sandbox` | Rebuild from read-only `../isimotor/GTR2Steam/` + `${TMPDIR:-/tmp}/opencode/gtr2_runtime_overlay/` |
| A patched `GTR2.exe` experiment binary | Recreate from stock exe using `../gtr2-project-archive/runtime-evidence/configs/gtr2_full_sandbox/GTR2.exe.patch-recipe.json` |
| GE-Proton / duplicate caches / installers | Intentionally not kept; re-download or reconstruct from documented versions |
| An uncited probe screenshot or giant log | Intentionally omitted; conclusions are in committed docs and kept cited screenshots/logs |

## What happened — timeline

### Earlier staged cleanups (pre-2026-12-14)

- **2026-12-01** (`dc66490`, `4ca5731`, `b94a749`, `261b8b1`, `40bbad6`):
  `/home` was full; ~25.7 GB TMPDIR inventory taken. 933 old items staged into
  `${TMPDIR:-/tmp}/cleanup-20261201-Y3Um.deleteme/` (move log `MOVED.txt`). Small
  whole-game reports/manifests extracted to `../gtr2-project-archive/conversion-reports/whole-game/20261201-early/`
  (~896 KB). No deletions by agent.
- **2026-12-07** (`b48678f`): `cleanup-20261207.deleteme/` staged (~56 GB, later
  ~66 GB): old full sandbox copy (~30 GB), old Wine/Proton prefixes (~8 GB),
  refresh/whole-game scratch outputs (~14 GB), NVIDIA `.run` installer, loose
  probe files. Documented in `docs/tmpdir-cleanup-20261207.md`. Active runtime
  (`gtr2_full_sandbox`, `gtr2_gpu_probe/pfx`, `umu-gtr2`, NVIDIA 32-bit extract)
  kept at that time.
- **2026-12-10** (`748b192`): review recorded; `wholegame_full1/` (9.3 GB)
  superseded and folded into `cleanup-20261207.deleteme/` (~66 GB);
  `wholegame_tracks2/` (5.1 GB) left active; reports extracted to
  `../gtr2-project-archive/conversion-reports/race07/20261210-wholegame-tracks2/` (~7.2 MB).
- **2026-12-13**: `cleanup-20261213.deleteme/` (~15 GB) staged for old
  `wholegame_tracks2`/refresh scratch (see `docs/tmpdir-policy.md` review notes).

### 2026-12-14: user moved `${TMPDIR:-/tmp}` to `${TMPDIR:-/tmp}/deleteme`

The user moved the whole scratch tree to `${TMPDIR:-/tmp}/deleteme` (211 GB total:
`opencode/` ~204 GB, 115 `tmp*` test dirs ~5.5 GB, old cleanup ~1.3 GB, etc.).
`${TMPDIR:-/tmp}/opencode` was empty initially. The agent reviewed `deleteme` read-only and
built a compact keep folder:

1. `e5252d3` — record review + first evidence keep set.
2. `2ac0d5c` — refined keep set to 43.6 MB / 299 files.
3. `636eba2` — 46.7 MB / 1,346 files (reports, evidence dirs, configs, logs).
4. `897913a` — scripts/tools/reference MTS importer/notes added.
5. `1a54796` — non-regenerable additions: patched-exe byte-diff recipe
   (`runtime-evidence/configs/gtr2_full_sandbox/GTR2.exe.patch-recipe.json`, 97 exe snapshots vs stock),
   docs-cited `pilot2*.png` + `pilot28b..55_*.png` screenshots,
   `start_gtr2.sh*` wrappers, `Config.ini.bak*`; total 75.1 MB / 1,505 files.
6. **User asked about the Wine environment** (`07dd715`): ~3.6 GB of reusable
   runtime assets moved back (same filesystem) to `${TMPDIR:-/tmp}/opencode/`:
   `umu-gtr2/`, `gtr2_gpu_probe/`, `nvidia-580.196.07-extract/32`,
   `nvidia_icd.i686.json`, `gtr2_runtime_overlay/`. Restore smoke test passed.
7. **User asked about scripts/source** (`628bde8`): 254/296 root code/doc files
   were already in the keep folder; added remaining useful small files
   (70 files, +19 MB): `tools/win_click.py`, `tools/xdotool`,
   `tools/python-win32/`, `scripts/send_enter.vbs`, `scripts/cabextract`,
   `scripts/run_with_keyd.bat`, 5 `drafts/`, `notes/gtr2config_snapshots/`.
   Keep set final: **94.1 MB / 1,576 manifest files** (plus manifest = 1,577
   directory files; 95 MB disk usage).

### Execution 2026-12-15 00:04 -0500 (deletion)

- **Trigger:** user asked to run the `${TMPDIR:-/tmp}` hard-limit policy and explicitly
  authorized deleting `${TMPDIR:-/tmp}/deleteme`. Pre-deletion check: `/home` 1.6T used /
  193G free (90%), `${TMPDIR:-/tmp}/deleteme` 207G, `${TMPDIR:-/tmp}/opencode` 3.6G; keep manifest
  1,576 files / 0 missing; all five restored runtime paths present; no process
  referencing `deleteme`; 286 top-level entries in `deleteme` (previously
  reviewed).
- **Command:** `nice -n 10 ionice -c 3 rm -rf -- ${TMPDIR:-/tmp}/deleteme`.
- **Result:** `deleteme` removed. `/home` is now 1.4T used / 393G free (79%);
  `${TMPDIR:-/tmp}` is 3.6G (under 32 GB soft limit): `opencode/` runtime plus the three
  `.bun-*` caches (~21.6 MB, left in place, still safe delete candidates).
- **Post-check:** keep folder manifest still 1,576 files / 0 missing; restored
  runtime dirs `umu-gtr2`, `gtr2_gpu_probe`, `nvidia-580.196.07-extract/32`,
  `nvidia_icd.i686.json`, `gtr2_runtime_overlay` all present. No tests needed
  (cleanup + docs only).

## Preserved artifacts (do not delete when cleaning TMPDIR)

### 1. Curated project archive — outside the repo

Path: `../gtr2-project-archive/` (sibling of `project/`).

This directory is **not in git** (it contains game-derived screenshots/configs/
diffs, reference MTS importer source and a third-party Python runtime, kept
outside the repo per no-game-data rules). It is on the same `/home` filesystem;
if you want a safer backup, copy it elsewhere.

The original 2026-12-14 keep set was 94.1 MB / 1,576 manifest files. On
2026-12-15 it was merged with the two earlier keep sets and reorganized into
the archive now described by **1,596 manifest entries / 102.59 MB**:

- `conversion-reports/` — reports/manifests/audits/measurements only (no output
  archives): `whole-game/` (incl. 2026-12-01 early report extracts and 2026-12-10
  `wholegame_tracks2` under `race07/`), `race07/` (incl. texture audits),
  `corpus-runs/` (MTS/GSC/F1/RaceRoom/SCGT coverage reports), `tracks/`
  (per-layout reports, layout lists, standalone test reports),
  `vehicles/`, `validation/`.
- `runtime-evidence/` — `acceptance/` (cited screenshots/logs),
  `drive-evidence/` (per-track/car screenshots+logs), `track-files/`
  (`Hill`/`Monza` TRK evidence), `fault-debugging/` (captures/backtraces/
  results), `configs/` (`gtr2_full_sandbox` Config/PLR/patch recipe,
  `gtr2_gpu_probe_user.reg`, `gtr2config-snapshots`, `nvidia_icd.i686.json`),
  `diagnostics/` (traces/bisects/xwininfo/session logs).
- `tools-and-scripts/` — `scripts/` (200 files: `.sh`, `.py`, `.c`, `.vbs`,
  `.bat`, gdb commands, run wrappers), `tools/` (`win_click.py`, `xdotool`
  shim, `python-win32/` 19 MB embeddable runtime), `runtime-debug-tools/`
  (former `gtr2_gpu_probe/tools/`), `reference-mts-importer/` (reference MTS
  importer source, formerly `f1c_mts_importer/`).
- `cleanup-history/` — earlier cleanup manifests (2026-12-07/13), original
  2026-12-14 keep manifest and README preserved verbatim.
- `plan-drafts/` — 5 historical §12 plan drafts (~32 KB).
- Root `README.md`, `MANIFEST.json` (paths/bytes/SHA-256), `RESTORED_RUNTIME.md`.

Uncited ~360 runtime probe PNGs (~175 MB) and giant probe logs were omitted.

Quick check that the archive is intact:

```bash
ARCHIVE=$HOME/rfactortools2gtr2/gtr2-project-archive
python3 - "$ARCHIVE" <<'PY'
import json, sys
from pathlib import Path
a = Path(sys.argv[1])
m = json.loads((a / 'MANIFEST.json').read_text())
missing = [f['path'] for f in m['files'] if not (a / f['path']).is_file()]
print(len(m['files']), 'manifest files; missing:', missing)
PY
```

### 2. Restored runtime environment — inside `${TMPDIR:-/tmp}/opencode/` (3.6 GB)

Moved back from `deleteme` at the user's request because pins, registry tweaks
and absolute symlinks are hard to reconstruct. Full details and rebuild
commands are in `../gtr2-project-archive/RESTORED_RUNTIME.md`.

| Path | Size | Why kept |
|---|---:|---|
| `${TMPDIR:-/tmp}/opencode/umu-gtr2/` | 2.7 GB | `UMU-Proton-11.0-2e-x86_64` (pinned), `data/umu/steamrt4` platform `4.0.20261110.268882`, active `prefix` with `WineDbg AutoDebugger=0` + `AeDebug Debugger=/bin/true %ld %ld`, logs. Prefix symlinks are absolute to this exact path. |
| `${TMPDIR:-/tmp}/opencode/gtr2_gpu_probe/` | 475 MB | Working prefix `pfx` (444 MB) with `Graphics=x11` and `winealsa.drv ALSAOutputDevices=null` (DRIVE/cockpit sound fix), tools/dlls/logs. |
| `${TMPDIR:-/tmp}/opencode/nvidia-580.196.07-extract/32/` | 393 MB | Extracted NVIDIA 580.196.07 32-bit Vulkan/GL libs + SteamRT i386 X11 libs; host lacks system 32-bit NVIDIA ICD. |
| `${TMPDIR:-/tmp}/opencode/nvidia_icd.i686.json` | 234 B | Absolute-path i686 ICD pointing at `.../32/libGLX_nvidia.so.0`. |
| `${TMPDIR:-/tmp}/opencode/gtr2_runtime_overlay/` | 86 MB / 37 files | Game-dir overlay: DXVK v3.2 x86 `d3d9.dll`, native d3dx9/d3dxof/d3dcompiler/mfc/msvcr/msvcp + `DSETUP.dll`, `Config.ini`, `UserData/DedicatedServer.ini`, `UserData/Shovas/{Shovas.PLR,Shovas.gal}`, small helper exes. |

Outside `${TMPDIR:-/tmp}` (still installed): `~/.local/bin/umu-run` and
`~/.local/lib/python3.11/site-packages/umu` (umu-launcher 1.4.0).

Verification performed during restore:

```text
umu-run cmd.exe /c ver -> Microsoft Windows 10.0.19045 (exit 0)
```

Log: `${TMPDIR:-/tmp}/opencode/umu-gtr2/smoke_umu_restore.log`. Known runtime blocker
(wineserver `\Device` denial → `winex11` never loads → `null+0x36E` faults)
remains; in-game acceptance is still blocked. `umu-gtr2/prefix` has 0 broken
symlinks; `gtr2_gpu_probe/pfx` has only stale `/dev/sdd*` DOS-link targets.

Full sandbox `gtr2_full_sandbox` was **not** restored (game copy is regenerable):

```bash
SRC=$HOME/rfactortools2gtr2/isimotor/GTR2Steam
DST=${TMPDIR:-/tmp}/opencode/gtr2_full_sandbox
mkdir -p "$DST"
rsync -a --delete "$SRC/" "$DST/"
chmod -R u+w "$DST"
cp -a "$DST/GTR2.exe" "$DST/GTR2.exe.bak"
cp -a "${TMPDIR:-/tmp}/opencode/gtr2_runtime_overlay/." "$DST/"
```

Note: this restore destination is now standardized as `${TMPDIR:-/tmp}/opencode/`
(the restored runtime is still physically at legacy `$HOME/tmp/opencode/` pending
relocation). Future cleanup rules say the scratch root is disposable, so treat
these protected paths specially and update this doc if moved.

### 3. Data never in `${TMPDIR:-/tmp}` (safe from this cleanup)

- Read-only reference corpora: `../isimotor/` (e.g. `GTR2Steam`, `F12001`,
  `F12002`, `GameStockCar`, `Automobilista`, `Race07Complete`, `GTLSteam`, …)
  and sibling `../rfactortools/`. **Never modified by cleanup.**
- Repo code/tools/tests/docs under the repo root (`project/`)
  (Git history retains converter code at every commit). Do not expect scratch
  outputs in Git.
- Earlier keep extracts are now merged into the archive:
  `../gtr2-project-archive/conversion-reports/whole-game/20261201-early/`
  (~896 KB, 14 files) and
  `../gtr2-project-archive/conversion-reports/race07/20261210-wholegame-tracks2/`
  (~7.2 MB, 3 files); they were not modified by the 2026-12-14 review.

## Intentionally left in `${TMPDIR:-/tmp}/deleteme` (safe to delete)

At time of writing (pre-deletion), ~207 GB remained after moving the 3.6 GB runtime back.
Categories and recovery notes:

| Category / examples | Approx. scale | Why omitted / how to reconstruct |
|---|---|---|
| Old staged cleanup trees: `cleanup-20261207.deleteme/` (old full sandbox ~30 GB, old Wine prefixes ~8 GB, refresh/whole-game outputs ~14 GB, NVIDIA `.run` installer, loose probes), `cleanup-20261213.deleteme/` (~15 GB), plus any surviving `cleanup-20261201-Y3Um.deleteme/` | Tens of GB | Explicitly staged earlier as regenerable; see `docs/tmpdir-cleanup-20261207.md` and `docs/tmpdir-policy.md`. Recreate with whole-game/batch drivers or ignore. Reports kept in 20261201/20261210 folders. |
| Converted output trees: `mts_full*`, `gsc_full2/3`, `sce_tracks`, `ams_full*`, `rr_full` output trees, `veh_family_batch` outputs, `nsr_tracks*`, `rf1_vehicle_batch`, final track package dirs (`gtr1_tracks_v4`, `f12000_tracks_v4`, `f12001_tracks_v5`, `f12002_tracks_v5`, `gsc_tracks_v2`, etc.), older versioned dirs | Most of remaining | Game-derived/regenerable from read-only corpora using repo tools; per-run reports + audits preserved in archive and docs. Rerun commands in `docs/current-mission.md` §12.4–§12.8 and archived `tools-and-scripts/scripts/run_*.sh` / `run_vehicle_samples.py`. Outputs may differ across code commits; use reported counts in current-mission/matrix. |
| Full game sandbox `gtr2_full_sandbox/` (remaining ~2.5 GB) and all patched `GTR2.exe.bak-*` / `.patched_full` binaries | ~2.5 GB + ~350 MB | Copy of read-only `GTR2Steam`; rebuild with command above. Old exe experiment diffs are captured in `runtime-evidence/configs/gtr2_full_sandbox/GTR2.exe.patch-recipe.json` (97 snapshots vs stock `GTR2.exe.bak`). Stock exe remains in read-only corpus. |
| Duplicate Proton tree `umu-gtr2/data/Steam/compatibilitytools.d/` | 1.4 GB | Unused duplicate; active PROTONPATH is absolute `${TMPDIR:-/tmp}/opencode/umu-gtr2/UMU-Proton-11.0-2e-x86_64`. Re-download/re-extract if ever needed. |
| `umu-gtr2/dl/` Proton tarball (484 MB), `cache/` (~30 MB shader/font caches) | ~0.5 GB | Re-download/cache regenerates. |
| `GE-Proton11-15-x86_64` (1.6 GB) + old prefixes `prefix_ge15`, `prefix.bak_ge`, `prefix_fresh_bad`, `prefix_gtr2config` (~0.9 GB) | ~2.5 GB | Experimental/failed alternative on this host (GLIBC/32-bit loader negative results); not part of working UMU-Proton stack. Re-download release if testing again; recreate prefix per docs. |
| 64-bit/root extracted NVIDIA files (1.2 GB) and original `NVIDIA-Linux-x86_64-580.196.07.run` (~379 MB in old cleanup) | ~1.6 GB | Host already has 64-bit driver/ICD; 32-bit extract + ICD needed for Wine is preserved. Re-download matching `.run` and extract 32-bit libs; re-add SteamRT i386 X11 libs per `docs/runtime-acceptance-harness.md`/runtime notes. |
| Duplicate runtime bundles: `dxvk32/` (63 MB), `d3dx9_all/` (58 MB), `mfc42_out/`, `gtr2config_sanity/` DLLs/binaries, `geproton/` trees | ~0.2 GB | Overlay preserves required DXVK/native DLLs; VCRedist/DirectX DLLs re-downloadable or already in overlay. |
| Uncited runtime probe screenshots (~360 PNGs, ~175 MB), giant probe logs (`srv_probe.log` ~525 MB, `token_probe.log` ~627 MB, `x11_probe.log` 12 MB, `vprot_gdb.log` 2.5 MB), intermediate logs/JSON | ~1.5 GB+ | Historical iteration noise; conclusions recorded in docs (`docs/format-findings.md`, `docs/runtime-validation.md`, `docs/negative-results-index.md`, etc.) and cited evidence/logs kept in the archive. |
| 115 `tmp*` test scratch dirs (~5.5 GB), old load/probe prefixes (`probe_*`, `gtr2_*_dxvk`, old `.deleteme` scratch), loose test files (`py_enc.gmt`, `dec_ref.gmt`, `*.tyr`, `*.strace`, etc.) | Several GB | Retry/bisect scratch; regenerate with commands/docs. |
| Stale `gsc_gmt_index_STALE_20261213.json` (34 MB), duplicate `f1c-mts-importer.zip` (25 KB), compiled experiment helpers (`wmsg*.exe/.so`, `win_*`, `send_key*`, `xclick*`, etc.), third-party `winetricks`, `python-embed.zip` (9.5 MB), `vcredist_x86.exe` (5 MB) | ~50 MB+ | Stale index superseded; importer source extracted in keep; C sources kept in `scripts/` so binaries regenerable; Python runtime kept extracted in `tools/python-win32/` (zip duplicate skipped); third-party tools re-downloadable. |

Also considered safe: `${TMPDIR:-/tmp}/.bun-*` caches (~21 MB) from the 2026-12-01/14
inventories; comment-only Bun runtime temp files, not part of project data.

## Explicit omissions — if something seems "missing"

These were deliberate; do not panic if gone:

- **Old intermediate screenshots/logs** — only docs-cited sequences and key
  logs were kept. If you need an uncited screenshot for a bug, it was not kept;
  rerun the sandbox and capture fresh evidence (runtime currently blocked at
  menu/session start).
- **Compiled experiment binaries** — source is in archive `tools-and-scripts/scripts/`; keep binaries
  might not run after environment changes and are regenerable (`winegcc` build
  workaround is in `tools-and-scripts/scripts/gtr2config_winegcc_nostdinc_build.sh`; host X11
  helpers are simple gcc programs). `noop.exe`, `win_*`, `wmsg*` were used for
  probes/fixes; fixes are recorded in docs.
- **Patched `GTR2.exe` snapshots** — game binaries intentionally not kept;
  `runtime-evidence/configs/gtr2_full_sandbox/GTR2.exe.patch-recipe.json` stores byte diff runs against
  the stock `GTR2.exe.bak` checksum/size so any experiment exe can be recreated
  from the read-only stock copy.
- **Old `gtr2_full_sandbox` state** — e.g. converted test cars/tracks installed
  inside the old sandbox/UserData, saves/screenshots not kept; rebuild from
  source corpora + converted packages from rerun. Only configs/PLR/DLL overlay
  kept.
- **GE-Proton and alternate runtimes** — documented failed/experimental on this
  host; not needed for the working stack. If a future host/runtime check needs
  them, re-download; exact version names/hashes are in
  `knowledge/topics/gtr2.1-runtime-reference.md` / runtime docs.
- **Full conversion outputs and package archives** — all regenerable; reports/
  manifests/audit JSONs kept as evidence. For exact old bytes, check out old
  converter commit with `git show <commit>:<file>`/worktree and rerun.
- **`tools/python-win32` original zip copy** — extracted runtime kept in keep
  folder; zip skipped as duplicate. If lost, official Python 3.12 embeddable
  zip is re-downloadable.

## If something critical is missing after deletion

Check in this order:

1. **Project archive manifest** — `grep -i '<name>' MANIFEST.json` or JSON
   search; confirm file exists under `../gtr2-project-archive/`. `README.md`
   explains category locations; `RESTORED_RUNTIME.md` explains runtime.
2. **Restored runtime** — `ls -l ${TMPDIR:-/tmp}/opencode`; compare sizes from table.
   Re-run the `cmd.exe /c ver` smoke command (env in `docs/gtr2-runtime-setup.md`
   or `RESTORED_RUNTIME.md`). Check prefix symlinks (`find ... -xtype l`) if
   you moved directories.
3. **Repo/docs/git** — `git log --all -- <path>`; old code via
   `git show <commit>:<path>`; conclusions in `docs/format-findings.md`,
   `docs/negative-results-index.md`, `docs/current-mission.md`,
   `docs/conversion-matrix.md`, `docs/status-handoff.md`, `CHANGES.md`,
   `knowledge/CHANGELOG.md`; reports in the archive.
4. **Read-only source corpora** — `../isimotor/` and sibling `../rfactortools/`
   were never part of TMPDIR cleanup. If those are missing, it is a separate
   storage/backup issue, not this cleanup.
5. **Rebuild** — runtime/sandbox per `docs/gtr2-runtime-setup.md` and
   `RESTORED_RUNTIME.md`; conversion outputs per `docs/current-mission.md`
   §12.4–§12.8 / `docs/full-conversion-plan.md` and kept scripts (copy scripts
   from `../gtr2-project-archive/tools-and-scripts/scripts/` into scratch if
   needed and adjust hard-coded paths).
6. **If it was truly omitted and not reconstructible** — record it in
   `docs/tmpdir-policy.md` + this retrospective/changelog with the exact path
   and why, so a future task does not chase it. Prefer evidence summaries in
   docs over recovering old scratch.

## Tool cheat-sheet from the project archive

Paths below are relative to `../gtr2-project-archive/`:

- `tools-and-scripts/scripts/start_gtr2.sh` — canonical sandbox launcher
  (expects `${TMPDIR:-/tmp}/opencode/gtr2_full_sandbox`; uses `umu-gtr2/prefix`).
- `tools-and-scripts/scripts/gtr2_nav.py`, `gtr2_nav2.py`, `gtr2_xtest.py`,
  `xtest_send.py`, `send_key*.c`, `xclick*.c`, `xkey*.c`, `xsend*.c`,
  `focus_send.c` — X11/XTest input automation/probes.
- `tools-and-scripts/tools/win_click.py` +
  `tools-and-scripts/tools/python-win32/` — Windows-side SendInput click
  helper (run under Wine/Proton in same prefix);
  `tools-and-scripts/tools/xdotool` — local XTest xdotool shim;
  `tools-and-scripts/scripts/send_enter.vbs` — AppActivate + Enter.
- `tools-and-scripts/scripts/wmsg*.c`, `win_sendseq*.c`, `win_keyd.c` —
  Win32 message/input probe source;
  `tools-and-scripts/scripts/run_with_keyd.bat` — old launcher.
- `tools-and-scripts/scripts/prefix_probe*.sh`, `gtr2_fault_capture.sh`,
  `gtr2_fault_catch.sh`, `watch*.sh`, `gdb_*.txt/.gdb`,
  `winedbg_wmcmd.py`, `run_winedbg_wmcmd.sh`, `catch*.sh`,
  `catch_clear*.py` — Wine/Proton fault, prefix and debugger tools; runtime
  crash helpers are also under `tools-and-scripts/runtime-debug-tools/`.
- `tools-and-scripts/scripts/run_*.sh`, `run_vehicle_samples.py`,
  `run_rf1_vehicle_batch.py`, `regen_batch2.sh`,
  `aggregate_track_packages.py`, `f1_coverage.py`, `f1_mts_coverage.py` —
  conversion/measurement runners (many hard-code old `${TMPDIR:-/tmp}/opencode` output
  paths); layout lists are under `conversion-reports/tracks/layout-lists/`.
- `tools-and-scripts/scripts/cabextract` — `7z`-backed fake cabextract.

## Caveats and known limitations

- **Project archive and restored runtime are not in git.** The archive is
  outside repo; runtime is under `${TMPDIR:-/tmp}/opencode` and can be removed by future
  scratch cleanup unless remembered. Copy them to durable storage if they
  matter long term.
- **Deletion authorization.** The agent did not delete `deleteme` during review
  passes; on 2026-12-15 it deleted `deleteme` only after explicit user
  authorization (moving runtime dirs/copying keep files were the earlier
  review actions).
- **Runtime blocker unchanged.** Smoke `cmd.exe /c ver` works, but full GTR2
  menu/session acceptance is still blocked by wineserver `\Device` denial
  (`null+0x36E`); do not treat restore as runtime acceptance.
- **Scripts have hard-coded paths** (`${TMPDIR:-/tmp}/opencode/...`,
  repo root); adjust when relocating, and
  rebuild sandbox directory before running `start_gtr2.sh`.
- **Outputs are version-sensitive.** Re-running tools from a newer commit may
  produce different bytes/materials than kept reports; reports record the exact
  verified run at that commit. If exact old output matters, checkout the
  matching commit and corpus is unchanged read-only.
- **Archive contains third-party/reference material outside repo**:
  `tools-and-scripts/reference-mts-importer/` source (read-only reference;
  license caveats per `knowledge/SOURCES.md`), Python 3.12 embeddable runtime
  under `tools-and-scripts/tools/python-win32/` (with its LICENSE), and
  game-derived screenshots/config/patch-recipe. Do not copy these into the git
  repo; if redistribution concerns arise, delete/rebuild them independently.
