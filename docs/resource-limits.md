# Resource limits (processes, jobs, nice/ionice)

Policy and incident record for keeping this project's workloads bounded on shared
machines. Applies to conversion jobs, test runs, and runtime launches.

## Incident record (2026-12-12)

- One bounded GTR2 launch under the UMU-Proton+DXVK runtime produced **4,564 page
  faults** at `null+0x36E` in 300 s. Wine's auto-debugger spawns a persistent
  `winedbg --auto` **plus a `conhost.exe` per fault**: 745 winedbg + 741 conhost were
  observed alive (~1,500 tasks from a single attempt); totals across attempts reached
  ~19,000 machine-wide.
- Root cause: the crash storm multiplied by the auto-debugger, not the conversion jobs.
- Mitigations: process cap (`ulimit -u`), `nice`/`ionice` on launches, removing the
  `AeDebug Auto` registry value. Note: removing `Auto` did not fully stop winedbg on the
  next attempt, so the **process cap is the hard guarantee** and the debugger switch
  still needs pinning down.
- The environment now sets **nproc soft 500 / hard 1000** (2026-12-12), which bounds any
  future storm on its own.

## Defaults by tool (reviewed 2026-12-12)

| Tool | Concurrency default | Hard cap | nice / ionice |
|---|---|---|---|
| `run_tests.py` | `default_jobs()` = physical core count | `--jobs` explicit | nice 10, ionice class 3 (idle) |
| `batch_convert.py` | `--jobs 1` | 4 (`min(jobs, cpu//2, 4)`) | inherits caller |
| `raceroom_to_gtr2.py` | `--jobs 1` | 4 (`min(jobs, cpu, 4)`) | inherits caller |
| `race07_whole_game.py` / `rf1_whole_game.py` / `gtl_whole_game.py` | serial / `--jobs` | 4 | inherits caller |
| `gsc_survey.py` | single-threaded | 1 | inherits caller |
| `vehicle_to_gtr2.py` | single-threaded | 1 | inherits caller |
| GTR2 runtime launch | see `docs/gtr2-runtime-setup.md` | `ulimit -u` | nice 5, ionice class 2 |

## Rules

- Every long-running launcher gets a **process cap** (`ulimit -u`, below the session
  hard limit), a **nice/ionice setting**, a **`--jobs` cap**, and a log file.
- Never run a crashing game under an auto-spawning debugger without a process cap.
- Conversion jobs default to 1 worker; opt in with `--jobs N` (N ≤ 4).
- Background corpus jobs belong in a dedicated long session, not a bounded turn.
- After aborting a background job, `kill -9` the whole tree and verify with `ps`
  (match on cwd or env, not only on the command name).
