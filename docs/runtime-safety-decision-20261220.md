# Runtime Safety Decision Record (2026-12-20)

**Status:** active decision record (offline; no runtime launch performed)  
**Scope:** GTR2 runtime validation attempts on this host (standalone Wine / UMU / wined3d) after G116–G129.  
**Evidence:** `docs/planner-guidance/G122-20261220-env-bisect-control-stall.md` through `G129-20261220-driver-downgrade-request.md`, `docs/planner-blocker-20261220-g129-local-workaround.md`, `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/`, `../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/summary.json` (last known-good proof), `docs/negative-results-index.md` (G122–G129).

## Decision

**Runtime is UNBLOCKED (reclassified 2026-12-21, G135).** The Dec 20-21 "known-bad environment" classification was a misdiagnosis: GTR2 was idle at the main menu while `trace.txt` stayed buffered, and the archived working Dec 16-18 logs already report NVIDIA 580.196.11. A working path is proven under lavapipe (software Vulkan), and the archived NVIDIA path remains valid when the menu is navigated. Keep the real safety posture: one game instance at a time, owned PIDs only, process caps/nice/ionice, prefix wineserver cleanup.

A run/recheck is allowed when one of:
- a user-provided known-working local launch path/script (exact command/env/sandbox/prefix/display) is reproduced; or
- a user-provided known-good local launch path is reproduced, or a runtime repair is proven by a minimal control preflight (driver version is not a supported discriminator: G134 shows the Dec 16-18 working logs already report 580.196.11); or
- a UMU/Proton runtime is repaired to a runnable local state (valid steamrt/toolmanifest) and passes a minimal control preflight.

## Known-bad environment matrix (do not repeat)

| Path | Result | Evidence / reason |
|---|---|---|
| Standalone Wine 11.22 + DXVK, existing sandbox/prefix | RECLASSIFIED 2026-12-21 (menu idle) | The 4x `tire_manager` + ~97-99% CPU state was GTR2 idle at the main menu with a buffered `trace.txt`; after menu navigation a session loads (`PlayerFile::Restart`) and drives. |
| Fresh Xvfb / no-trace / fresh sandbox copy / fresh Wine prefix (G122 E1-E4) | NOT A FAILURE (reclassified 2026-12-21) | The shared symptom was the menu-idle state above; these bisects did not prove Xvfb/trace/sandbox-copy/prefix drift. |
| Corrected 32-bit NVIDIA ICD / `VK_ICD_FILENAMES` (G124/G126) | BAD (stall) | ICD path fix alone did not clear hang. |
| 07/11 32-bit userspace extract + corrected ICD + `LD_LIBRARY_PATH` (G126/G129) | BAD (stall) | No improvement. |
| wined3d (`d3d9=b`) under Xvfb (G129) | BAD (no-render) | Avoids hang but no viable render under Xvfb; `.HDC` lines are known nonfatal setup lookups (G134 A1), the failure is video setup rejection. |
| 32-bit mesa + wined3d (G129) | BAD (no-render) | Same no-render outcome; `.HDC` nonfatal (G134 A1). |
| lavapipe (software Vulkan) + DXVK, R1 (G133) | BAD (no session) | No busy loop; `VidMan::Enter` -> `Game::Exit` with auto `GTR2Config.exe`; `.HDC` nonfatal (G134 A1). |
| lavapipe + DXVK identity override, R3a (G134) | BAD (no session) | `customVendorId/DeviceId` ineffective (reported 0x1002/0x73df); same `VidMan::Enter` exit. |
| lavapipe + GTR2Config-saved `VIDEOGUID`, R2 (G134) | PARTIAL->SESSION LOADED (2026-12-21) | Video device+swapchain created; menu navigation via click/hover; CONTINUE leads to `PlayerFile::Restart()` (240-line trace, LOADING screen) in a follow-through run. Driving/telemetry unproven; earlier 300 s no-session runs were menu-idle + trace buffering. |
| UMU-Proton fallback (G127A/G128) | BLOCKED (local state) | stale steamrt4 symlink repaired then umu-run failed (`toolmanifest.vdf` missing after recreate); original symlink restored. |
| Standalone Wine 11.22 + DXVK, NVIDIA 580.196.11 (2026-12-16 proof; driver version corrected by G134) | GOOD (historical) | 15/15 probes passed; Ferrari 360 drove 1093m. Not reproduced on current host. |

## Resource-limit / safety posture

- No hard runtime attempt-budget cap (G115 policy), but **one runtime launch at a time** only.
- **Owned PIDs only:** track the `GTR2.exe` PID you launched (or filter by same UID + sandbox path via `/proc/<pid>/status`/`cwd`); never `pgrep/pkill -x GTR2.exe` by name, which can kill another workspace's game.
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
