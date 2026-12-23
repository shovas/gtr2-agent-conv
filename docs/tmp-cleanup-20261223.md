# /tmp scratch cleanup — 2026-12-23 15:09 -0500

- **Trigger:** `/tmp` was at 52/64 GB used (81%, ~13 GB free), above the 32 GB
  soft limit; planner §13.5 step 1 directed reclaiming obsolete scratch before
  further runtime runs.
- **Before:** `/tmp` 55,160,565,760 bytes used / 13,491,802,112 avail (81%);
  owner uid 1022 (`isiconv`) for all reviewed scratch dirs; no `GTR2.exe`
  process running (`pgrep -a -x GTR2.exe` → none); no open handles under
  `lsof +D` for the reviewed dir.
- **Reviewed and deleted (owned scratch, obsolete/duplicated Dec 21–23 runs):**
  - `/tmp/opencode/g134_d18.BNGaVi` (20,504,545,095 bytes, old nav/sandbox runs)
  - `/tmp/opencode/g134_d11.BsA0Pr` (6,834,929,813 bytes)
  - `/tmp/opencode/g134_diag.RbqhM4` (6,834,168,799 bytes)
  - `/tmp/opencode/g134_drive.gn3W8g` (6,834,264,480 bytes)
  - `/tmp/opencode/g136_base.JFDpa6` (6,834,337,375 bytes)
  - 16 crash minidumps (9,635,182,496 bytes) under
    `/tmp/opencode/g136_n32rt.ryW6UR/sandbox/UserData/Log/Minidump/`
    (names in archive cleanup JSON). Minidump directory kept empty; future
    runs now have minidump baseline 0.
- **Kept:** `/tmp/opencode/gtr2_standalone_sandbox`, `gtr2_standalone_prefix`,
  `gtr2_runtime_overlay`, `gtr2_gpu_probe`, `umu-gtr2`, NVIDIA extracts,
  active sandbox `/tmp/opencode/g136_n32rt.ryW6UR`, and all other users' files.
- **After:** `/tmp` 45,489,840,128 bytes used / 23,162,527,744 avail (67%).
  (Deleted dirs were mostly hardlinked/shared with the kept standalone sandbox,
  so actual freed space is the 9.6 GB of unique minidump data.)
- **Record:** `../gtr2-project-archive/cleanup-history/scratch_cleanup_20261223.json`;
  archive manifest synced after adding it.
