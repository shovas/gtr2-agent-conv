# gtr2.1 runtime reference (agentshare/gtr2.1)

**Source:** `agentshare-gtr2.1 (read-only reference repo)` (read-only reference). A GTR2 decompilation/recompilation (B2B exact rebuild) project. Not a converter; useful here because it documents and scripts a proven Linux Wine/Proton/umu/DXVK runtime for running GTR2.

**Verified by reading:** `SETUP.md`, `AGENTS.md`, `README.md`, `scripts/umu_run_gtr2.sh`, `scripts/setup_gtr2.sh` (header/usage), `knowledge/LIVE-LANES.md`, `knowledge/WORKFLOW.md`, `knowledge/TARGET.md` presence. No GTR2 game launch was executed from gtr2.1 in this session; findings are documentation/script evidence.

## What it is

- Active route: B2B exact byte-identical rebuild of `GTR2.exe` from source (Ghidra MCP base 0). Playable cl16 lane removed from master.
- Has setup scripts for running Windows tools/GTR2 under Wine: `scripts/setup_gtr2.sh`, `scripts/umu_run_gtr2.sh`, `scripts/install_umu.sh`, `scripts/install_vs2010_cl.sh`, `scripts/make_recompile_world.sh`.
- `knowledge/LIVE-LANES.md` states: "The game runs here as a **32-bit Wine process** under `umu-run → GE-Proton → Wine`, rendered through **DXVK**". Live lanes include `/proc/<pid>/mem` sampling and gdb hbreak counters; uprobes/perf unusable due to anonymous mappings.

## Runtime stack (as documented)

| Component | gtr2.1 choice / note |
|---|---|
| Launcher | umu-launcher 1.4.0 zipapp, run with Python 3.10+; installed locally under deps (`umu/bin/umu-run`). Pinned commit `e17b257d4e6c06295e2ff607a6e9865d2033db43`. |
| Proton | GE-Proton11-15-x86_64 (official release). Archive SHA-256 `d02ff775a640943edbdea1d9b65b0f112e9e590eb317909ab7f0388a166cdeb2`. Extracted under deps; `PROTONPATH` points to it. |
| Runtime | SteamRT4 via umu (`steamrt4`); runtime cache isolated at `GTR2_UMU_DATA_HOME/umu/steamrt4` (`XDG_DATA_HOME` set only for umu process). |
| Prefix | Dedicated prefixes; never shared game prefix. Compiler prefix `vs2010-prefix`; B2B uses isolated prefixes under deps. Original shared prefix `<rig-shared-prefix> (example from external docs)` explicitly "do not copy, clean, or repurpose it". |
| Display | Offscreen Xvfb required: `DISPLAY=:99`, never `:0`. Headless/no-DISPLAY caused cmd.exe/Wine launches to time out/hang on their host. |
| Timeouts | "Bound every Wine invocation with `timeout`, because a modal dialog keeps `wine` alive forever." |
| DXVK | Pinned DXVK v3.2 x32 `d3d9.dll` (from `dxvk-3.2.tar.gz`, archive SHA-256 `17449ed21602377971289eb2984750699825ac1bac3bbfa2426b2bba0f355692`, extracted x32 DLL SHA-256 `6db168cd45c664e8143d69936f5f70bbb7e1f51e806537e1b95f21843bf2edfb`). Installed as `d3d9_dxvk.dll` in source game folder; B2B world links it as `d3d9.dll`. Setup validates PE32/i386. SETUP notes: "v3.2 library has been acquired for setup but has not yet been run with GTR2 in this B2B world" (setup-time note); LIVE-LANES separately states game runs rendered through DXVK. |
| Wine env | `WINEDEBUG=-all` for normal runs; `PROTON_VERB=run` default so compiler call can return while shared prefix wineserver stays active. `umu_run_gtr2.sh` preserves Windows-style `Z:\...` paths (translating to host `<host>/...` routed through `umu.exe` and stalled before `cl.exe` on their host). |
| Host deps | Rocky 9.9 host needed `glibc.i686`, `libgcc.i686`, `/lib/ld-linux.so.2` for pressure-vessel host-side i386 helper. Proton direct Wine binary needed newer glibc than host provided; umu+steamrt supplies Proton's own libs. |
| Session rules | One GTR2 session at a time across checkouts. Check session lock; kill to end. Bounded Wine calls. Offscreen Xvfb :99. |

## Key scripts/files

- `SETUP.md` - authoritative setup guide (GE-Proton/umu/steamrt4/DXVK/Xvfb/prefix/paths, hashes, troubleshooting).
- `scripts/umu_run_gtr2.sh` - wrapper: sources `setup.local.sh`, sets `XDG_DATA_HOME`, `PROTONPATH`, `PROTON_VERB=run`, selects Python>=3.10, `exec "$python" "$umu_run" "$@"`, preserves Z:\ paths.
- `scripts/setup_gtr2.sh` - guided setup: checks pinned target exe hash, backs up Steam exe, installs/verifies DXVK x32, creates B2B world, writes `setup.local.sh`.
- `scripts/make_recompile_world.sh` - builds isolated B2B world, excludes CCGEP/ReShade, links DXVK as `d3d9.dll`.
- `knowledge/LIVE-LANES.md` - live game process is 32-bit Wine under umu-run->GE-Proton->Wine, rendered through DXVK; `/proc/<pid>/mem` works; gdb hbreak proven; uprobes/perf impossible due to anonymous mappings; no ms/frame claims on this host.
- `AGENTS.md` - "Bound every Wine invocation with `timeout`... Offscreen Xvfb :99, never :0. One GTR2 session at a time."

## Comparison to our runtime setup (project)

| Area | Our setup (current) | gtr2.1 | Actionable delta |
|---|---|---|---|
| Proton | UMU-Proton-11.0-2e (smoke) ; GE-Proton11-15 available | GE-Proton11-15 pinned | We already have GE-Proton11-15; GE-Proton test gave no window after prefix touched by it - retry with clean prefix/isolated test. |
| DXVK source/version | Bundled with Proton; DXVK v2.7.1 observed in `GTR2_d3d9.log` | Pinned DXVK v3.2 x32 `d3d9.dll` placed next to game exe (hash-validated) | **High-value test**: place DXVK v3.2 x32 `d3d9.dll` in sandbox game dir (or WINEDLLOVERRIDES d3d9=n) with our 32-bit NVIDIA ICD env; compare session-load behavior. |
| DXVK placement | Proton/builtin DXVK | Explicit `d3d9.dll` in game/world dir | Same as above; game-dir DLL can override/standardize. |
| 32-bit NVIDIA ICD | Extracted NVIDIA 580.196.07 32-bit libs + SteamRT4 i386 X11 deps; `VK_ICD_FILENAMES` i686+x86_64; `LD_LIBRARY_PATH` extract/32; `PRESSURE_VESSEL_FILESYSTEMS_RO=/sb4tbusb` | Host needed glibc.i686/libgcc.i686 for PV i386 helper; umu/steamrt supplies Proton libs | Similar class of 32-bit PV/NVIDIA issues; our smoke fix worked. Keep. |
| Display | Xvfb :79 | Xvfb :99 | Equivalent. |
| Timeouts / WINEDEBUG | timeout bounded, WINEDEBUG=-all normal | timeout bounded, WINEDEBUG=-all | Equivalent. |
| Prefix | umu-gtr2/prefix (recreated after GE-Proton incompatibility) | Dedicated isolated prefixes; never shared | Equivalent practice; we already isolate. |
| Session-load crash | Silent exit on OPEN PRACTICE/menu transitions; DXVK log stays ~13KB; no seh/dump/trace | LIVE-LANES indicates game runs; SETUP caveats DXVK v3.2 "not yet run..." at setup time | gtr2.1 confirms stack is viable in principle; our blocker is likely env/DXVK/d3dx/input-path specific. Try DXVK v3.2 game-dir DLL and clean GE-Proton prefix test. |

## Actionable ideas for our blocker

1. **DXVK v3.2 x32 game-dir DLL**: download/verify same pinned DXVK v3.2 as gtr2.1 (or use existing cached copy if present), place as `d3d9.dll` in sandbox, set `WINEDLLOVERRIDES=d3d9=n,builtin` as appropriate, keep 32-bit NVIDIA ICD env. Retest session load.
2. **Clean GE-Proton11-15 prefix**: GE-Proton11-15 previously produced no window after touching UMU-Proton prefix; retry with fresh isolated prefix and same 32-bit ICD/DXVK env.
3. **Same-session deterministic input**: fix bat-launched keyd or use a persistent in-session helper to avoid flaky one-shot umu-run sendseq.
4. **Crash capture**: bounded `WINEDEBUG=+seh,+err,+warn,+loaddll`, `PROTON_LOG=1`, check `steam-*.log` around exit, Wine minidump/coredump, `winedbg --gdb` attach - before claiming crash cause.
5. **Do not claim in-game acceptance** without growing DXVK log + track/car/session evidence.

## Caveats

- gtr2.1 is a recompilation project; many docs concern B2B matching, not game runtime. Runtime evidence in SETUP is partly setup-time and host-specific.
- "GTR2 running" in LIVE-LANES is for their live instrumentation workflow; verify against our exact GTR2 sandbox and acceptance criteria.
- Do not copy gtr2.1 binaries/game data into this repo. Reference only.
