# TMPDIR cleanup retrospective and recovery guide (2026-12-01 → 2026-12-14)

This is the memory aid for the `~/tmp` cleanup series. It records what was
retained where, what was deliberately left for deletion, how to check whether
something still exists, and how to rebuild anything that is gone. It was written
on 2026-12-14 before `~/tmp/deleteme` was removed; the deletion was carried out
on 2026-12-15 (see Execution below).

> **Status update (2026-12-15 00:04 -0500):** the hard-limit policy was invoked while
> `~/tmp/deleteme` was ~207 GB (far above the 64 GB hard limit). After
> re-verifying the keep folder (1,576 manifest files, 0 missing) and restored
> runtime dirs (~3.6 GB), the user explicitly authorized deleting `deleteme`
> and it was removed. `/home` went from 193 GB free (90% used) to 393 GB free
> (79% used); `~/tmp` is now 3.6 GB (`opencode/` runtime + three `.bun-*`
> caches, well under the 32 GB soft limit). See "Execution 2026-12-15" below.
> The original pre-deletion snapshot follows as historical context.

Related records:
- `docs/tmpdir-policy.md` — scratch policy and detailed per-date inventory/review.
- `docs/tmpdir-cleanup-20261207.md` — earlier staging manifest.
- `../tmpdir-cleanup-keeps-20261214/README.md` — curated contents guide.
- `../tmpdir-cleanup-keeps-20261214/KEEP_MANIFEST.json` — every kept file + bytes.
- `../tmpdir-cleanup-keeps-20261214/RESTORED_RUNTIME.md` — restored runtime manifest.
- `docs/gtr2-runtime-setup.md` — working runtime/sandbox recipe.
- `docs/current-mission.md` §12 — conversion rerun commands and expected counts.

## TL;DR — where to look first

| If you are missing… | Look here / recovery |
|---|---|
| A script, probe, report, screenshot, config or note from `~/tmp` | Keep folder `../tmpdir-cleanup-keeps-20261214/`; search `KEEP_MANIFEST.json` |
| The Wine/UMU-Proton/DXVK environment | Restored under `~/tmp/opencode/`; see `RESTORED_RUNTIME.md` below |
| A converted track/car/MTS output tree | Intentionally deleted; regenerate from read-only `../isimotor/` with repo tools; reports in keep folder/docs give expected counts |
| The full playable `gtr2_full_sandbox` | Rebuild from read-only `../isimotor/GTR2Steam/` + `~/tmp/opencode/gtr2_runtime_overlay/` |
| A patched `GTR2.exe` experiment binary | Recreate from stock exe using keep folder `gtr2_full_sandbox/GTR2.exe.patch-recipe.json` |
| GE-Proton / duplicate caches / installers | Intentionally not kept; re-download or reconstruct from documented versions |
| An uncited probe screenshot or giant log | Intentionally omitted; conclusions are in committed docs and kept cited screenshots/logs |

## What happened — timeline

### Earlier staged cleanups (pre-2026-12-14)

- **2026-12-01** (`dc66490`, `4ca5731`, `b94a749`, `261b8b1`, `40bbad6`):
  `/home` was full; ~25.7 GB TMPDIR inventory taken. 933 old items staged into
  `~/tmp/cleanup-20261201-Y3Um.deleteme/` (move log `MOVED.txt`). Small
  whole-game reports/manifests extracted to `../tmpdir-cleanup-keeps-20261201/`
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
  `../tmpdir-cleanup-keeps-20261210/` (~7.2 MB).
- **2026-12-13**: `cleanup-20261213.deleteme/` (~15 GB) staged for old
  `wholegame_tracks2`/refresh scratch (see `docs/tmpdir-policy.md` review notes).

### 2026-12-14: user moved `~/tmp` to `~/tmp/deleteme`

The user moved the whole scratch tree to `~/tmp/deleteme` (211 GB total:
`opencode/` ~204 GB, 115 `tmp*` test dirs ~5.5 GB, old cleanup ~1.3 GB, etc.).
`~/tmp/opencode` was empty initially. The agent reviewed `deleteme` read-only and
built a compact keep folder:

1. `e5252d3` — record review + first evidence keep set.
2. `2ac0d5c` — refined keep set to 43.6 MB / 299 files.
3. `636eba2` — 46.7 MB / 1,346 files (reports, evidence dirs, configs, logs).
4. `897913a` — scripts/tools/reference MTS importer/notes added.
5. `1a54796` — non-regenerable additions: patched-exe byte-diff recipe
   (`gtr2_full_sandbox/GTR2.exe.patch-recipe.json`, 97 exe snapshots vs stock),
   docs-cited `pilot2*.png` + `pilot28b..55_*.png` screenshots,
   `start_gtr2.sh*` wrappers, `Config.ini.bak*`; total 75.1 MB / 1,505 files.
6. **User asked about the Wine environment** (`07dd715`): ~3.6 GB of reusable
   runtime assets moved back (same filesystem) to `~/tmp/opencode/`:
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

- **Trigger:** user asked to run the `~/tmp` hard-limit policy and explicitly
  authorized deleting `~/tmp/deleteme`. Pre-deletion check: `/home` 1.6T used /
  193G free (90%), `~/tmp/deleteme` 207G, `~/tmp/opencode` 3.6G; keep manifest
  1,576 files / 0 missing; all five restored runtime paths present; no process
  referencing `deleteme`; 286 top-level entries in `deleteme` (previously
  reviewed).
- **Command:** `nice -n 10 ionice -c 3 rm -rf -- /home/isiconv/tmp/deleteme`.
- **Result:** `deleteme` removed. `/home` is now 1.4T used / 393G free (79%);
  `~/tmp` is 3.6G (under 32 GB soft limit): `opencode/` runtime plus the three
  `.bun-*` caches (~21.6 MB, left in place, still safe delete candidates).
- **Post-check:** keep folder manifest still 1,576 files / 0 missing; restored
  runtime dirs `umu-gtr2`, `gtr2_gpu_probe`, `nvidia-580.196.07-extract/32`,
  `nvidia_icd.i686.json`, `gtr2_runtime_overlay` all present. No tests needed
  (cleanup + docs only).

## Preserved artifacts (do not delete when cleaning TMPDIR)

### 1. Curated keep folder — outside the repo

Path: `/home/isiconv/rfactortools2gtr2/tmpdir-cleanup-keeps-20261214/`
(`../tmpdir-cleanup-keeps-20261214/` from `project/`).

This folder is **not in git** (it contains game-derived screenshots/configs,
reference source and a third-party Python runtime, kept outside the repo per
no-game-data rules). It is on the same `/home` filesystem; if you want a safer
backup, copy it elsewhere.

Contents by category:

- **Runtime evidence screenshots/logs** — `gtr2_acceptance/` (79 files, ~45.6 MB;
  docs-cited `pilot2*.png`, `pilot{28b..55}_*.png`, controls/acceptance/drive
  shots); `gtr2_*_evidence/` dirs (`bmw`, `bmw2002`, `amazon`, `cadillac`,
  `brno`, `curitiba`, `Hill`, `Monza`, `seat`, etc.); `gtr2_fc_fix_verify2`,
  `blocker6_*`, runtime session/launch logs. Uncited ~360 probe PNGs (~175 MB)
  were omitted.
- **Scripts/tools/source** — `scripts/` (200 files, ~0.24 MB: root `.sh`, `.py`,
  `.c`, `.vbs`, `.bat`, gdb command files, run wrappers);
  `gtr2_gpu_probe/tools/` (runtime crash/debug scripts);
  `gtr2_gpu_probe/pfx/pfx/user.reg` (copy of working prefix registry);
  `tools/win_click.py`, `tools/xdotool` shim, `tools/python-win32/` (Python 3.12
  embeddable runtime, 19 MB, license included);
  `f1c_mts_importer/` (reference MTS importer source);
  `scripts/cabextract` (7z shim), `scripts/send_enter.vbs`,
  `scripts/run_with_keyd.bat`.
- **Reports/manifests/coverage** — `f1_coverage`, `gsc_full2/3`,
  `gsc_family_full`, `rr_full`, `f12000_vrl_full`, `f12002_mts_full`,
  `f1c_mts_full`, `mts_full`, `scgt_full`, `race07_full_count` (4 files,
  ~7.9 MB), `veh_family_batch`, `rf1_vehicle_batch`, per-layout final package
  report JSON/logs (1,014 files, ~0.66 MB across track-report dirs), top-level
  audit/diagnostic JSON/TXT (~67 files, ~1.7 MB), cleanup manifests.
- **Configs/notes/drafts** — `gtr2_full_sandbox/Config.ini*`, `Shovas.PLR`,
  `GTR2.exe.patch-recipe.json`; `notes/gtr2config_snapshots/` (raw GTR2Config
  UI probe configs + `gtr2config_control_map.out`); `drafts/` (5 historical
  §12 plan drafts); `nvidia_icd.i686.json` copy; `README.md` + manifest.

Quick check that the keep folder is intact:

```bash
KEEP=$HOME/rfactortools2gtr2/tmpdir-cleanup-keeps-20261214
python3 - "$KEEP" <<'PY'
import json, sys
from pathlib import Path
k = Path(sys.argv[1])
m = json.loads((k / 'KEEP_MANIFEST.json').read_text())
missing = [f['path'] for f in m['files'] if not (k / f['path']).is_file()]
print(len(m['files']), 'manifest files; missing:', missing)
PY
```

### 2. Restored runtime environment — inside `~/tmp/opencode/` (3.6 GB)

Moved back from `deleteme` at the user's request because pins, registry tweaks
and absolute symlinks are hard to reconstruct. Full details and rebuild
commands are in `../tmpdir-cleanup-keeps-20261214/RESTORED_RUNTIME.md`.

| Path | Size | Why kept |
|---|---:|---|
| `~/tmp/opencode/umu-gtr2/` | 2.7 GB | `UMU-Proton-11.0-2e-x86_64` (pinned), `data/umu/steamrt4` platform `4.0.20261110.268882`, active `prefix` with `WineDbg AutoDebugger=0` + `AeDebug Debugger=/bin/true %ld %ld`, logs. Prefix symlinks are absolute to this exact path. |
| `~/tmp/opencode/gtr2_gpu_probe/` | 475 MB | Working prefix `pfx` (444 MB) with `Graphics=x11` and `winealsa.drv ALSAOutputDevices=null` (DRIVE/cockpit sound fix), tools/dlls/logs. |
| `~/tmp/opencode/nvidia-580.196.07-extract/32/` | 393 MB | Extracted NVIDIA 580.196.07 32-bit Vulkan/GL libs + SteamRT i386 X11 libs; host lacks system 32-bit NVIDIA ICD. |
| `~/tmp/opencode/nvidia_icd.i686.json` | 234 B | Absolute-path i686 ICD pointing at `.../32/libGLX_nvidia.so.0`. |
| `~/tmp/opencode/gtr2_runtime_overlay/` | 86 MB / 37 files | Game-dir overlay: DXVK v3.2 x86 `d3d9.dll`, native d3dx9/d3dxof/d3dcompiler/mfc/msvcr/msvcp + `DSETUP.dll`, `Config.ini`, `UserData/DedicatedServer.ini`, `UserData/Shovas/{Shovas.PLR,Shovas.gal}`, small helper exes. |

Outside `~/tmp` (still installed): `~/.local/bin/umu-run` and
`~/.local/lib/python3.11/site-packages/umu` (umu-launcher 1.4.0).

Verification performed during restore:

```text
umu-run cmd.exe /c ver -> Microsoft Windows 10.0.19045 (exit 0)
```

Log: `~/tmp/opencode/umu-gtr2/smoke_umu_restore.log`. Known runtime blocker
(wineserver `\Device` denial → `winex11` never loads → `null+0x36E` faults)
remains; in-game acceptance is still blocked. `umu-gtr2/prefix` has 0 broken
symlinks; `gtr2_gpu_probe/pfx` has only stale `/dev/sdd*` DOS-link targets.

Full sandbox `gtr2_full_sandbox` was **not** restored (game copy is regenerable):

```bash
SRC=$HOME/rfactortools2gtr2/isimotor/GTR2Steam
DST=$HOME/tmp/opencode/gtr2_full_sandbox
mkdir -p "$DST"
rsync -a --delete "$SRC/" "$DST/"
chmod -R u+w "$DST"
cp -a "$DST/GTR2.exe" "$DST/GTR2.exe.bak"
cp -a "$HOME/tmp/opencode/gtr2_runtime_overlay/." "$DST/"
```

Note: `~/tmp/opencode` is still under TMPDIR. Future cleanup rules say TMPDIR is
disposable, so treat these paths as protected and update this doc if moved.

### 3. Data never in `~/tmp` (safe from this cleanup)

- Read-only reference corpora: `../isimotor/` (e.g. `GTR2Steam`, `F12001`,
  `F12002`, `GameStockCar`, `Automobilista`, `Race07Complete`, `GTLSteam`, …)
  and sibling `../rfactortools/`. **Never modified by cleanup.**
- Repo code/tools/tests/docs under `/home/isiconv/rfactortools2gtr2/project/`
  (Git history retains converter code at every commit). Do not expect scratch
  outputs in Git.
- Earlier keep folders `../tmpdir-cleanup-keeps-20261201/` (~896 KB) and
  `../tmpdir-cleanup-keeps-20261210/` (~7.2 MB) remain alongside the 2026-12-14
  folder; not touched by the 2026-12-14 review.

## Intentionally left in `~/tmp/deleteme` (safe to delete)

At time of writing (pre-deletion), ~207 GB remained after moving the 3.6 GB runtime back.
Categories and recovery notes:

| Category / examples | Approx. scale | Why omitted / how to reconstruct |
|---|---|---|
| Old staged cleanup trees: `cleanup-20261207.deleteme/` (old full sandbox ~30 GB, old Wine prefixes ~8 GB, refresh/whole-game outputs ~14 GB, NVIDIA `.run` installer, loose probes), `cleanup-20261213.deleteme/` (~15 GB), plus any surviving `cleanup-20261201-Y3Um.deleteme/` | Tens of GB | Explicitly staged earlier as regenerable; see `docs/tmpdir-cleanup-20261207.md` and `docs/tmpdir-policy.md`. Recreate with whole-game/batch drivers or ignore. Reports kept in 20261201/20261210 folders. |
| Converted output trees: `mts_full*`, `gsc_full2/3`, `sce_tracks`, `ams_full*`, `rr_full` output trees, `veh_family_batch` outputs, `nsr_tracks*`, `rf1_vehicle_batch`, final track package dirs (`gtr1_tracks_v4`, `f12000_tracks_v4`, `f12001_tracks_v5`, `f12002_tracks_v5`, `gsc_tracks_v2`, etc.), older versioned dirs | Most of remaining | Game-derived/regenerable from read-only corpora using repo tools; per-run reports + audits preserved in keep folder and docs. Rerun commands in `docs/current-mission.md` §12.4–§12.8 and kept `scripts/run_*.sh` / `run_vehicle_samples.py`. Outputs may differ across code commits; use reported counts in current-mission/matrix. |
| Full game sandbox `gtr2_full_sandbox/` (remaining ~2.5 GB) and all patched `GTR2.exe.bak-*` / `.patched_full` binaries | ~2.5 GB + ~350 MB | Copy of read-only `GTR2Steam`; rebuild with command above. Old exe experiment diffs are captured in `gtr2_full_sandbox/GTR2.exe.patch-recipe.json` (97 snapshots vs stock `GTR2.exe.bak`). Stock exe remains in read-only corpus. |
| Duplicate Proton tree `umu-gtr2/data/Steam/compatibilitytools.d/` | 1.4 GB | Unused duplicate; active PROTONPATH is absolute `~/tmp/opencode/umu-gtr2/UMU-Proton-11.0-2e-x86_64`. Re-download/re-extract if ever needed. |
| `umu-gtr2/dl/` Proton tarball (484 MB), `cache/` (~30 MB shader/font caches) | ~0.5 GB | Re-download/cache regenerates. |
| `GE-Proton11-15-x86_64` (1.6 GB) + old prefixes `prefix_ge15`, `prefix.bak_ge`, `prefix_fresh_bad`, `prefix_gtr2config` (~0.9 GB) | ~2.5 GB | Experimental/failed alternative on this host (GLIBC/32-bit loader negative results); not part of working UMU-Proton stack. Re-download release if testing again; recreate prefix per docs. |
| 64-bit/root extracted NVIDIA files (1.2 GB) and original `NVIDIA-Linux-x86_64-580.196.07.run` (~379 MB in old cleanup) | ~1.6 GB | Host already has 64-bit driver/ICD; 32-bit extract + ICD needed for Wine is preserved. Re-download matching `.run` and extract 32-bit libs; re-add SteamRT i386 X11 libs per `docs/runtime-acceptance-harness.md`/runtime notes. |
| Duplicate runtime bundles: `dxvk32/` (63 MB), `d3dx9_all/` (58 MB), `mfc42_out/`, `gtr2config_sanity/` DLLs/binaries, `geproton/` trees | ~0.2 GB | Overlay preserves required DXVK/native DLLs; VCRedist/DirectX DLLs re-downloadable or already in overlay. |
| Uncited runtime probe screenshots (~360 PNGs, ~175 MB), giant probe logs (`srv_probe.log` ~525 MB, `token_probe.log` ~627 MB, `x11_probe.log` 12 MB, `vprot_gdb.log` 2.5 MB), intermediate logs/JSON | ~1.5 GB+ | Historical iteration noise; conclusions recorded in docs (`docs/format-findings.md`, `docs/runtime-validation.md`, `docs/negative-results-index.md`, etc.) and cited evidence/logs kept in keep folder. |
| 115 `tmp*` test scratch dirs (~5.5 GB), old load/probe prefixes (`probe_*`, `gtr2_*_dxvk`, old `.deleteme` scratch), loose test files (`py_enc.gmt`, `dec_ref.gmt`, `*.tyr`, `*.strace`, etc.) | Several GB | Retry/bisect scratch; regenerate with commands/docs. |
| Stale `gsc_gmt_index_STALE_20261213.json` (34 MB), duplicate `f1c-mts-importer.zip` (25 KB), compiled experiment helpers (`wmsg*.exe/.so`, `win_*`, `send_key*`, `xclick*`, etc.), third-party `winetricks`, `python-embed.zip` (9.5 MB), `vcredist_x86.exe` (5 MB) | ~50 MB+ | Stale index superseded; importer source extracted in keep; C sources kept in `scripts/` so binaries regenerable; Python runtime kept extracted in `tools/python-win32/` (zip duplicate skipped); third-party tools re-downloadable. |

Also considered safe: `~/tmp/.bun-*` caches (~21 MB) from the 2026-12-01/14
inventories; comment-only Bun runtime temp files, not part of project data.

## Explicit omissions — if something seems "missing"

These were deliberate; do not panic if gone:

- **Old intermediate screenshots/logs** — only docs-cited sequences and key
  logs were kept. If you need an uncited screenshot for a bug, it was not kept;
  rerun the sandbox and capture fresh evidence (runtime currently blocked at
  menu/session start).
- **Compiled experiment binaries** — source is in keep `scripts/`; keep binaries
  might not run after environment changes and are regenerable (`winegcc` build
  workaround is in `scripts/gtr2config_winegcc_nostdinc_build.sh`; host X11
  helpers are simple gcc programs). `noop.exe`, `win_*`, `wmsg*` were used for
  probes/fixes; fixes are recorded in docs.
- **Patched `GTR2.exe` snapshots** — game binaries intentionally not kept;
  `gtr2_full_sandbox/GTR2.exe.patch-recipe.json` stores byte diff runs against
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

1. **Keep folder manifest** — `grep -i '<name>' KEEP_MANIFEST.json` or JSON
   search; confirm file exists under keep folder. `README.md` explains category
   locations; `RESTORED_RUNTIME.md` explains runtime.
2. **Restored runtime** — `ls -l ~/tmp/opencode`; compare sizes from table.
   Re-run the `cmd.exe /c ver` smoke command (env in `docs/gtr2-runtime-setup.md`
   or `RESTORED_RUNTIME.md`). Check prefix symlinks (`find ... -xtype l`) if
   you moved directories.
3. **Repo/docs/git** — `git log --all -- <path>`; old code via
   `git show <commit>:<path>`; conclusions in `docs/format-findings.md`,
   `docs/negative-results-index.md`, `docs/current-mission.md`,
   `docs/conversion-matrix.md`, `docs/status-handoff.md`, `CHANGES.md`,
   `knowledge/CHANGELOG.md`; reports in keep folder.
4. **Read-only source corpora** — `../isimotor/` and sibling `../rfactortools/`
   were never part of TMPDIR cleanup. If those are missing, it is a separate
   storage/backup issue, not this cleanup.
5. **Rebuild** — runtime/sandbox per `docs/gtr2-runtime-setup.md` and
   `RESTORED_RUNTIME.md`; conversion outputs per `docs/current-mission.md`
   §12.4–§12.8 / `docs/full-conversion-plan.md` and kept scripts (copy scripts
   from keep `scripts/` into scratch if needed and adjust hard-coded paths).
6. **If it was truly omitted and not reconstructible** — record it in
   `docs/tmpdir-policy.md` + this retrospective/changelog with the exact path
   and why, so a future task does not chase it. Prefer evidence summaries in
   docs over recovering old scratch.

## Tool cheat-sheet from the keep folder

Paths below are relative to `../tmpdir-cleanup-keeps-20261214/`:

- `scripts/start_gtr2.sh` — canonical sandbox launcher (expects
  `$HOME/tmp/opencode/gtr2_full_sandbox`; uses `umu-gtr2/prefix`).
- `scripts/gtr2_nav.py`, `gtr2_nav2.py`, `gtr2_xtest.py`, `xtest_send.py`,
  `send_key*.c`, `xclick*.c`, `xkey*.c`, `xsend*.c`, `focus_send.c` —
  X11/XTest input automation/probes.
- `tools/win_click.py` + `tools/python-win32/` — Windows-side SendInput click
  helper (run under Wine/Proton in same prefix); `tools/xdotool` — local XTest
  xdotool shim; `scripts/send_enter.vbs` — AppActivate + Enter.
- `scripts/wmsg*.c`, `win_sendseq*.c`, `win_keyd.c` — Win32 message/input
  probe source; `scripts/run_with_keyd.bat` — old launcher.
- `scripts/prefix_probe*.sh`, `gtr2_fault_capture.sh`, `gtr2_fault_catch.sh`,
  `watch*.sh`, `gdb_*.txt/.gdb`, `winedbg_wmcmd.py`, `run_winedbg_wmcmd.sh`,
  `catch*.sh`, `catch_clear*.py` — Wine/Proton fault, prefix and debugger tools.
- `scripts/run_*.sh`, `run_vehicle_samples.py`, `run_rf1_vehicle_batch.py`,
  `regen_batch2.sh`, `aggregate_track_packages.py`, `f1_coverage.py`,
  `f1_mts_coverage.py`, `gsc_layouts.txt` etc. — conversion/measurement runners
  and manifests (many hard-code old `/home/isiconv/tmp/opencode` output paths).
- `scripts/cabextract` — `7z`-backed fake cabextract.

## Caveats and known limitations

- **Keep folder and restored runtime are not in git.** Keep folder is outside
  repo; runtime is under `~/tmp/opencode` and can be removed by future scratch
  cleanup unless remembered. Copy them to durable storage if they matter long
  term.
- **No agent deletions.** User reviewed/deleted `deleteme`; agent only moved
  selected runtime dirs and copied files.
- **Runtime blocker unchanged.** Smoke `cmd.exe /c ver` works, but full GTR2
  menu/session acceptance is still blocked by wineserver `\Device` denial
  (`null+0x36E`); do not treat restore as runtime acceptance.
- **Scripts have hard-coded paths** (`/home/isiconv/tmp/opencode/...`,
  `/home/isiconv/rfactortools2gtr2/project`); adjust when relocating, and
  rebuild sandbox directory before running `start_gtr2.sh`.
- **Outputs are version-sensitive.** Re-running tools from a newer commit may
  produce different bytes/materials than kept reports; reports record the exact
  verified run at that commit. If exact old output matters, checkout the
  matching commit and corpus is unchanged read-only.
- **Keep folder contains third-party/reference material outside repo**:
  `f1c_mts_importer` source (read-only reference; license caveats per
  `knowledge/SOURCES.md`), Python 3.12 embeddable runtime (with its LICENSE),
  and game-derived screenshots/config/patch-recipe. Do not copy these into the
  git repo; if redistribution concerns arise, delete/rebuild them independently.
