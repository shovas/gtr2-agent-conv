# Runtime Safety Decision Record (2026-12-20)

**Status:** active decision record (offline; no runtime launch performed)  
**Scope:** GTR2 runtime validation attempts on this host (standalone Wine / UMU / wined3d) after G116–G129.  
**Evidence:** `docs/planner-guidance/G122-20261220-env-bisect-control-stall.md` through `G129-20261220-driver-downgrade-request.md`, `docs/planner-blocker-20261220-g129-local-workaround.md`, `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/`, `../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/summary.json` (last known-good proof), `docs/negative-results-index.md` (G122–G129).

## Decision

**Do not run further GTR2 control/runtime-conversion smokes on this host's current standalone Wine+DXVK environment.** The environment is classified **known-bad for GTR2 runtime validation** until a real environment change is made and evidenced.

A single recheck run is allowed only after one of:
- a user-provided known-working local launch path/script (exact command/env/sandbox/prefix/display) is reproduced; or
- NVIDIA driver/userspace is restored to a known-good state for this workload (2026-12-16 proof used driver 580.196.07; current host is 580.196.11) with evidence; or
- a UMU/Proton runtime is repaired to a runnable local state (valid steamrt/toolmanifest) and passes a minimal control preflight.

## Known-bad environment matrix (do not repeat)

| Path | Result | Evidence / reason |
|---|---|---|
| Standalone Wine 11.22 + DXVK, existing sandbox/prefix | BAD (stall) | Control VeloparkStockCar + BMW 320SI stalls at `Game::Setup()`/`Options::Setup()`; busy Wine IPC loop; CPU ~97-99%; no minidump/CUBE/material/parse error. |
| Fresh Xvfb / no-trace / fresh sandbox copy / fresh Wine prefix (G122 E1-E4) | BAD (stall) | Same symptom; not Xvfb/trace/sandbox-copy/prefix state. |
| Corrected 32-bit NVIDIA ICD / `VK_ICD_FILENAMES` (G124/G126) | BAD (stall) | ICD path fix alone did not clear hang. |
| 07/11 32-bit userspace extract + corrected ICD + `LD_LIBRARY_PATH` (G126/G129) | BAD (stall) | No improvement. |
| wined3d (`d3d9=b`) under Xvfb (G129) | BAD (no-render) | Avoids hang but exits at video init (`Could not find .HDC`); not a viable runtime. |
| 32-bit mesa + wined3d (G129) | BAD (no-render) | Same video-init failure class. |
| UMU-Proton fallback (G127A/G128) | BLOCKED (local state) | stale steamrt4 symlink repaired then umu-run failed (`toolmanifest.vdf` missing after recreate); original symlink restored. |
| Standalone Wine 11.22 + DXVK, NVIDIA 580.196.07 (2026-12-16 proof) | GOOD (historical) | 15/15 probes passed; Ferrari 360 drove 1093m. Not reproduced on current host. |

## Resource-limit / safety posture

- No hard runtime attempt-budget cap (G115 policy), but **one runtime launch at a time** only.
- Every launch must pre-register success/failure criteria and a max wall time; kill hung processes (no orphan wineserver/Xvfb on active display left behind).
- Apply process caps/nice/ionice where available; preserve traces/logs/minidumps/screenshots for evidence.
- Do not run runtime in parallel with quick/normal/full test tiers or refresh/conversion jobs.
- Treat "busy CPU + no trace progress + no minidump" as a hung-control failure class; capture minimal diagnostics (`strace -c` summary, process state) then stop — do not retry the same env.
- Keep `/tmp` scratch under policy (soft 32 GB / hard 64 GB); clean own scratch.

## Current blocked runtime targets

- SCGT experimental AIW runtime/semantic validation (N32) — blocked by env.
- G102 post-load crash experiments / FT-R2 etc. — blocked by env.
- G116/G119 SCGT ATLN4 smoke/bisect continuation — blocked until control baseline restored.

## Unblocked work (continue)

Offline conversion/tooling/docs work remains unblocked (G130): AIW generator/validator hardening and bulk structural reports, negative-results/docs hygiene, non-runtime harness preflight checks, packaging/audit improvements. Do not claim runtime acceptance from offline validation.
