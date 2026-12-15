# TMPDIR archive reorganization (2026-12-15)

## Purpose and decision

The user asked to either move the sibling `../tmpdir-cleanup-keeps-*` folders
back to `${TMPDIR:-/tmp}` in their old layout, or — if files in `${TMPDIR:-/tmp}` would just be
ignored/disposable — thoroughly organize them under `../` in directories that
describe what they actually contain. We chose the second option.

**Why not `${TMPDIR:-/tmp}`:** `${TMPDIR:-/tmp}` is disposable scratch subject to the 32 GB soft /
64 GB hard limit and review/staging policy in `AGENTS.md` and
`docs/tmpdir-policy.md`. The keep sets are curated evidence, reports, scripts,
source and runtime-adjacent tools collected during the 2026-12-01 → 2026-12-14
cleanup series; placing them back in TMPDIR would make them eligible for future
cleanup and risk losing them. Keeping them outside the repo under `../` follows
the existing keep-worthy-artifacts policy.

## Result

All three date-named folders were merged and reorganized into one descriptive
sibling archive:

```text
../gtr2-project-archive/
├── README.md                         archive guide + counts/rules
├── MANIFEST.json                     master manifest (1,596 entries, SHA-256)
├── RESTORED_RUNTIME.md               ${TMPDIR:-/tmp}/opencode runtime env manifest
├── conversion-reports/               JSON/TXT reports, audits, measurements
├── runtime-evidence/                 screenshots/logs/traces/configs
├── tools-and-scripts/                scripts, input helpers, ref MTS importer
├── cleanup-history/                  earlier cleanup manifests + old manifest/README
└── plan-drafts/                      historical §12 drafts
```

The old `../tmpdir-cleanup-keeps-20261201/`, `../tmpdir-cleanup-keeps-20261210/`
and `../tmpdir-cleanup-keeps-20261214/` folders no longer exist. The live
reusable runtime (~3.6 GB) was moved on 2026-12-15 from legacy `$HOME/tmp/opencode/`
to `/tmp/opencode/` (the `${TMPDIR:-/tmp}` fallback root while `TMPDIR` is
unset) and is **not** part of this archive; see
`../gtr2-project-archive/RESTORED_RUNTIME.md`.

| Metric | Before (3 keep folders) | After (`../gtr2-project-archive/`) |
|---|---:|---:|
| Files on disk | 1,594 (1,577 + 14 + 3) | 1,597 including `MANIFEST.json` |
| Manifest entries | 1,576 (2026-12-14 only; plus 14 + 3 unmanifested) | 1,596 (excludes manifest itself) |
| Bytes | ~102.2 MB (manifested subset 94.08 MB) | 102,591,917 bytes (~102.59 MB) |
| Sibling keep folders | 3 date-named `tmpdir-cleanup-keeps-*` | 1 descriptive `gtr2-project-archive` |

Category breakdown from `MANIFEST.json`:

| Category | Files | Bytes |
|---|---:|---:|
| `runtime-evidence/` | 191 | 65.29 MB |
| `tools-and-scripts/` | 270 | 19.31 MB |
| `conversion-reports/` | 1,120 | 17.80 MB |
| `cleanup-history/` | 7 | 0.15 MB |
| `plan-drafts/` | 6 | 0.03 MB |
| archive root (`README.md`, `RESTORED_RUNTIME.md`) | 2 | 0.01 MB |

## Before → after mapping

### Source folders merged

- `../tmpdir-cleanup-keeps-20261201/` (**14 files, ~896 KB**) — early whole-game
  report/manifest extracts moved intact to
  `conversion-reports/whole-game/20261201-early/`:
  `race07_whole`, `gsc_whole`, `gsc_whole_proto`, `gsc_whole_one`,
  `gtl_whole`, `gtl_whole_proto{,-2,-3}`, `rf1_whole`, `rf1_whole_proto`,
  `volvo_whole_proto` (empty prototype folders preserved as moved).
- `../tmpdir-cleanup-keeps-20261210/` (**3 files, ~7.2 MB**) — Race07
  `wholegame_tracks2` report/manifest/asset-cache moved intact to
  `conversion-reports/race07/20261210-wholegame-tracks2/`.
- `../tmpdir-cleanup-keeps-20261214/` (**1,577 files incl. old manifest/README**)
  — items moved to the semantic locations below.

### 2026-12-14 keep-folder items → new paths

Paths below are relative to `../gtr2-project-archive/`.

**Conversion reports** — reports/logs/manifests only, not output archives:

- `conversion-reports/whole-game/`: old `bmw_whole_test`, `gtl_pilot_fix2`,
  `lexus_whole_refresh_20261201`, `volvo_whole_refresh_20261201` (same names);
  plus `20261201-early/` from the 2026-12-01 folder.
- `conversion-reports/race07/`: old `race07_full_count`,
  `race07_pilot_fix1..5`, `blocker6_more`, `blocker6_verify`,
  `blocker6_more.log`; `20261210-wholegame-tracks2/` from the 2026-12-10
  folder; and `unresolved-texture-audits/` containing
  `race07_ambig_same_track.json`, `race07_ambig_sourcefam.json`,
  `race07_missing_ref_audit.json`, `race07_missing_ref_inarchive.json`,
  `race07_unresolved_ctx_regen2.json`, `missing_refs43.txt`.
- `conversion-reports/corpus-runs/`: old `mts_full`, `f12000_vrl_full`,
  `f12002_mts_full`, `f1c_mts_full`, `f1_coverage`, `gsc_full2`, `gsc_full3`,
  `gsc_family_full`, `rr_full`, `scgt_full`, `gsc_sample_report.txt`,
  `survey_ams_check.json`.
- `conversion-reports/tracks/`: old `ams_bounded`, `ams_caruaru_v2`, `ams_full`,
  `copa_tracks`, `f12000_tracks_v4`, `f12001_tracks_v5`, `f12002_tracks_v5`,
  `f1cs2000_tracks_v4`, `gsc_tracks_v2`, `gtr1_tracks_v4`, `nsr_tracks_v3`,
  `nt2003_tracks_v3`, `nt2004_tracks_v3`, `rr2_tracks`,
  `rr_hockenheim_layouts`, `sce_tracks`, `scgt_tracks_v3`,
  `superleague_tracks`, `tc2000_fix_v2`, `tr2009_tracks`, `volvo_tracks`;
  `layout-lists/` (`gsc_layouts.txt`, `nsr_layouts.txt`, `nt2003_layouts.txt`);
  `standalone-reports/` (`ams_InterlagosHistoric_Interlagos76.json`,
  `ams_ibarra_full_report.json`, `ams_ibarra_test_report.json`,
  `f12002_cdb_test.json`, `lexus_essington_test.json`,
  `rr_hockenheim_full.json`, `rr_hockenheim_test.json`, `rr_media_check.json`,
  `rr_media_check2.json`, `scgt_test.json`, `tc2000_viedma_report.json`,
  `tr2009_bahia_v2.json`).
- `conversion-reports/vehicles/`: old `veh_family_batch`, `rf1_vehicle_batch`,
  `carryover_test`, `lexus_carryover_report.json`.
- `conversion-reports/validation/`: `gtr2_material_names.json`, `vm_p2.json`,
  `vm_parallel.json`, `vm_s2.json`, `vm_serial.json`.

**Runtime evidence and configs:**

- `runtime-evidence/acceptance/` ← old `gtr2_acceptance/`.
- `runtime-evidence/drive-evidence/{amazon,bmw,bmw2002,brno,cadillac,curitiba,seat}/`
  ← old `gtr2_{amazon,bmw,bmw2002,brno,cadillac,curitiba,seat}_evidence/`.
- `runtime-evidence/track-files/{Hill,Monza}/` ← old `gtr2_Hill_evidence/`,
  `gtr2_Monza_evidence/`.
- `runtime-evidence/fault-debugging/{fault-capture,fault-capture2,fault-catch,fc-fix-verify2,blocker3-attempt-20261212}/`
  ← old `gtr2_fault_capture`, `gtr2_fault_capture2`, `gtr2_fault_catch`,
  `gtr2_fc_fix_verify2`, `gtr2_blocker3_attempt_20261212`.
- `runtime-evidence/configs/gtr2_full_sandbox/` ← old `gtr2_full_sandbox/`
  (Config.ini history, Shovas.PLR, `GTR2.exe.patch-recipe.json`).
- `runtime-evidence/configs/gtr2_gpu_probe_user.reg` ← old
  `gtr2_gpu_probe/pfx/pfx/user.reg`.
- `runtime-evidence/configs/gtr2config-snapshots/` ← old
  `notes/gtr2config_snapshots/`.
- `runtime-evidence/configs/nvidia_icd.i686.json` ← old root
  `nvidia_icd.i686.json`.
- `runtime-evidence/diagnostics/` ← old root `gtr2_*.txt`, `gtr2_session.log`
  (base/bisect/clean-env/hang/capture/register logs).

**Tools and source:**

- `tools-and-scripts/scripts/` ← old `scripts/` (200 files; includes
  `start_gtr2.sh*`, navigation/input helpers, C/GDB/probe scripts, run
  scripts, `send_enter.vbs`, `cabextract`, `run_with_keyd.bat`).
- `tools-and-scripts/tools/` ← old `tools/` (`win_click.py`, `xdotool` shim,
  `python-win32/` embeddable runtime).
- `tools-and-scripts/runtime-debug-tools/` ← old `gtr2_gpu_probe/tools/`.
- `tools-and-scripts/reference-mts-importer/` ← old `f1c_mts_importer/`
  (contains nested package `f1c_mts_importer/`).

**Other:**

- `plan-drafts/` ← old `drafts/` (5 §12 drafts).
- `cleanup-history/cleanup-manifests/20261207/` ← old
  `cleanup-20261207.deleteme/` (`cleanup-manifest-20261207.txt`).
- `cleanup-history/cleanup-manifests/20261213/` ← old
  `cleanup-20261213.deleteme/` (manifest + `gsc_full/MEASUREMENT.md`,
  `report_run1_prefix_collisions.txt`).
- `cleanup-history/original-keep-manifest-20261214.json` ← old
  `KEEP_MANIFEST.json` preserved verbatim.
- `cleanup-history/README-20261214-original.md` ← old root `README.md` before
  rewrite.
- `README.md` and `RESTORED_RUNTIME.md` remain at archive root, rewritten/
  updated with new paths.
- New `MANIFEST.json` (master) and per-category `README.md` files added.

### Deduplicated exact copies

Four root-level copies in the 2026-12-14 keep folder were byte-identical
(SHA-256 verified) to existing copies in `scripts/`; the root copies were
removed to avoid redundancy and only the `tools-and-scripts/scripts/` copies
remain:

| Old root file | Remaining copy (relative to archive) | Bytes | SHA-256 |
|---|---|---:|---|
| `aggregate_track_packages.py` | `tools-and-scripts/scripts/aggregate_track_packages.py` | 3,614 | `77ea950e6698d7fb069b0df8d13dcd0531583c6a50814eade63e22409e8f1d19` |
| `f1_coverage.py` | `tools-and-scripts/scripts/f1_coverage.py` | 2,405 | `f059749e70d6db5f7af45ecf61bddfc49d76845db2bec5b71fdf1d0d3d389ccd` |
| `f1_mts_coverage.py` | `tools-and-scripts/scripts/f1_mts_coverage.py` | 2,564 | `974fa1ff27ff0b3678eb0c3405ac51a0a28c7a732fdee0ebd01444259b0b5db7` |
| `run_rr_full.sh` | `tools-and-scripts/scripts/run_rr_full.sh` | 426 | `6c684163892b9438eaff5be616e0d58d8514a238391997fccbb6d97b6bfe37e6` |

All other duplicate-content files in the archive (e.g. identical screenshots
across evidence dirs, F1 2000/F1CS2000 repeated reports, repeated cache JSONs)
were **kept in place** to preserve per-run/per-title context.

## Process performed

1. **Reviewed all sources read-only:** enumerated files/dirs in all three
   sibling keep folders, computed SHA-256 duplicate map (59 duplicate-content
   groups), inspected report/README/manifest metadata and old 2026-12-01/10
   folder purposes.
2. **Decided against returning to `${TMPDIR:-/tmp}`:** applied the TMPDIR policy (soft
   32 GB / hard 64 GB, disposable scratch); chose `../gtr2-project-archive/`
   with semantic top-level directories instead.
3. **Moved on the same filesystem** using Python `shutil.move` (no copies
   across filesystems), preserving file metadata. Split old `gtr2_gpu_probe`
   into config registry evidence and runtime-debug tools; merged old
   2026-12-01/10 folders into conversion-report subfolders; removed empty old
   keep-folder directories after verifying all files moved.
4. **Deduplicated** the four hash-identical root script copies above.
5. **Wrote catalog docs:** archive root + five category READMEs, updated
   archive `RESTORED_RUNTIME.md` references, preserved original README/manifest
   under `cleanup-history/`.
6. **Generated master manifest:** `MANIFEST.json` with relative path, bytes and
   SHA-256 for every file except itself; metadata records source folders and
   dedup list.
7. **Verified:**
   - Old 2026-12-14 manifest entries: **1,576/1,576 mapped, 0 missing, 0 size
     mismatches** (expected rewrites: root `README.md` and
     `RESTORED_RUNTIME.md`; 4 dedup copies verified by size/SHA);
   - Merged 2026-12-01 folder: **14 files present**; merged 2026-12-10 folder:
     **3 files present**;
   - `MANIFEST.json` self-check: **1,596 listed = 1,596 actual files excluding
     manifest; 0 bad/unlisted**;
   - Old sibling `tmpdir-cleanup-keeps-*` directories removed; only
     `project/`, the `isimotor` symlink and `gtr2-project-archive/` remain in
     the parent directory (`../`).
8. **Updated repository docs/paths** across `AGENTS.md`, `CHANGES.md`,
   `docs/open-issues-research.md`, `docs/tmpdir-policy.md`,
   `docs/runtime-acceptance-harness.md`, `docs/gtr2-runtime-setup.md`,
   `docs/current-mission.md`, `docs/tmp-cleanup-20261214.md`,
   `knowledge/CHANGELOG.md`, plus this doc and `knowledge/INDEX.md`. Old
   `tmpdir-cleanup-keeps-*` path references were replaced with the new archive
   paths; original path mapping is recorded above and the old manifest is
   preserved in `cleanup-history/`.

## Verification commands

```bash
A=$HOME/rfactortools2gtr2/gtr2-project-archive
# List organization
find "$A" -maxdepth 2 -type d | sort
# Verify manifest integrity
python3 - "$A" <<'PY'
import json, sys
from pathlib import Path
A = Path(sys.argv[1])
m = json.loads((A / 'MANIFEST.json').read_text())
bad = [f['path'] for f in m['files']
       if not (A / f['path']).is_file()
       or (A / f['path']).stat().st_size != f['bytes']]
actual = sorted(str(p.relative_to(A)) for p in A.rglob('*')
                if p.is_file() and p.name != 'MANIFEST.json')
listed = sorted(f['path'] for f in m['files'])
print(len(listed), 'listed;', len(actual), 'actual; bad:', bad,
      'unlisted:', sorted(set(actual) - set(listed)))
PY
```

Knowledge-base quick reference / finding guide: `knowledge/topics/tmp-cleanup-archive.md`
(indexed in `knowledge/INDEX.md`).

## Notes / rules going forward

- **Do not move this archive back into `${TMPDIR:-/tmp}`**; TMPDIR remains disposable
  scratch. If temporary copies are needed, copy them out without deleting the
  archive.
- Archive is outside git intentionally (game-derived screenshots/configs/diffs,
  read-only reference MTS importer source, third-party Python embeddable runtime
  with license); don't copy those files into the repo.
- The restored Wine/UMU-Proton/DXVK environment stays at `${TMPDIR:-/tmp}/opencode/`
  (~3.6 GB); see `../gtr2-project-archive/RESTORED_RUNTIME.md` and
  `docs/gtr2-runtime-setup.md`.
- Scripts inside `tools-and-scripts/` may still contain old hard-coded scratch
  paths; adjust when reusing.
- Update `MANIFEST.json` and this doc if the archive is ever reorganized again,
  and update repo references (grep for `gtr2-project-archive`) in the same
  change.
