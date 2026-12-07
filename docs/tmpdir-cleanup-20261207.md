# TMPDIR cleanup (2026-12-07)

## Why
`/home/isiconv/tmp/opencode` was on a 99%-full `/home` filesystem. Reproducible scratch was staged for user deletion to reclaim space.

## Staged for deletion (user action required)
Location: `/home/isiconv/tmp/opencode/cleanup-20261207.deleteme/` (~56G, same filesystem; space is reclaimed only after deletion).

Review, then delete at your leisure:
```sh
rm -rf /home/isiconv/tmp/opencode/cleanup-20261207.deleteme
```

## What was staged (all reproducible)
- `gtr2_gpu_probe/sandbox` (30G): old duplicate full sandbox copy. Repro: copy source GTR2 install (e.g. `../GTR2Steam`) to scratch, then follow `docs/gtr2-runtime-setup.md`.
- `gtr2_gpu_probe/wineprefix`, `wineprefix_gtr2config_alone`, `wineprefix_gog` (~3.3G): old Wine prefixes. Repro: recreate via umu-run/wine per `docs/gtr2-runtime-setup.md`.
- `gogwine`, `winefresh`, `winetricks_pfx`, `gtr2_plainwine_pfx`, `gtr2_prefix_win10` (~4.8G): old wine/proton experiment prefixes. Repro: recreate.
- `*_whole_refresh_*`, `race07_refresh_sample*`, `baires_debug*`, `rrtg2_nurb_debug`, `tc2000_potrero_postpass` (~14G): batch-convert/refresh scratch outputs. Repro: rerun `batch_convert.py` / refresh scripts against the corresponding source installs (`../Race07Complete`, `../Automobilista`, `../GSC2013`, `../Race07`, `../STCC2009`, `../TC2000`, `../RF1Vanilla`, `../GTLSteam`, etc.) with the same tool versions.
- `NVIDIA-Linux-x86_64-580.196.07.run` (379M): NVIDIA driver installer. Repro: re-download NVIDIA-Linux-x86_64-580.196.07. The extracted libs kept at `nvidia-580.196.07-extract/` are still required by the active sandbox.
- `loose/`: small probe screenshots/logs/bad-format test files.

## Kept (active)
- `gtr2_full_sandbox/` — active Phase 2 scratch sandbox (patched `GTR2.exe`, converted BMW installed).
- `gtr2_gpu_probe/pfx/` — active UMU-Proton wine prefix used by the sandbox.
- `gtr2_gpu_probe/tools,dlls,vc_red.cab,sandbox_fresh_attempt` and small probe files.
- `umu-gtr2/` — UMU-Proton-11.0-2e-x86_64 runtime.
- `nvidia-580.196.07-extract/` and `nvidia_icd.i686.json` — active 32-bit NVIDIA GL/Vulkan libs/ICD.
- `gtr2_acceptance/` — prior acceptance screenshots/evidence.
