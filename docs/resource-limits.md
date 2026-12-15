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
- Mitigations: process cap (`ulimit -u`), `nice`/`ionice` on launches, and debugger
  suppression in the prefix registry. **Measured (2026-12-12):** removing the `AeDebug
  Auto` value alone was **not** sufficient (a `winedbg` still spawned); setting
  `AeDebug Debugger` to a no-op (`/bin/true %ld %ld`) gave **0 winedbg processes** in a
  probe (4 faults, 4 debugger messages, 0 debugger processes). The **process cap is the
  hard guarantee**: with `ulimit -u 400` only one winedbg survived before the no-op fix.
  The same probe showed that **`reg.exe` faults at `null+0x36E` too** - the fault is
  prefix-wide, not GTR2-specific, which is why caps must guard *any* Wine launch in
  this prefix. To re-enable the debugger for a real debugging session, restore
  `system.reg.bak2-20261212`.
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

## Check limits before creating or running a tool

Always inspect the current limits before launching anything that can spawn many
processes, open many files or hold large buffers:

```bash
ulimit -a            # everything at a glance
ulimit -u            # max user processes (the storm guard)
ulimit -n            # open files
ulimit -s            # stack size per thread
ulimit -v; ulimit -m # virtual / resident memory caps (unlimited here)
```

Measured in this environment (2026-12-13): `nproc` soft 500 / hard 1000,
`nofile` 524,288, stack 8 MB, data/virtual memory unlimited, core dumps 0.

What matters for which tool class:

| Tool class | Limit to watch | Symptom when hit |
|---|---|---|
| Wine/GTR2 launches (any prefix) | `-u` (processes) | fork failures, `winedbg`/`conhost` storms (see the incident above) |
| `batch_to_gtr2` / whole-game drivers with `--jobs` | `-u`, memory | fork failures; OOM under 4 workers on huge archives |
| Conversions over 100k-file trees | `-n` (open files) | `Too many open files` |
| Threaded runtimes (`run_tests.py`) | `-u`, stack `-s` | worker crashes on deep recursion |
| Anything writing multi-GB output | disk (not ulimit) | see `df -h /home "${TMPDIR:-/tmp}"` first; respect filesystem max |

Rules:
- Lower `ulimit -u` for unattended Wine runs (never raise it); check the hard cap
  with `ulimit -Hu` because raising the soft limit above it silently fails.
- Check `df -h` before any full-corpus run that writes archives.
- If a tool may exceed a limit, bound its workers (`--jobs`) instead of raising limits.
- Record the measured limits in the run report when a job is long-lived.

## TMPDIR / shared scratch capacity (2026-12-15)

`${TMPDIR:-/tmp}` (currently `/tmp`) is a **shared filesystem with a hard
maximum size** (64 GB loop mount here). In addition to the process limits above:

- **Monitor usage:** check `df -h "${TMPDIR:-/tmp}"` before starting long/parallel
  runs and periodically during large writes; watch our own output with `du -sh`.
- **Clean as you go:** remove your own unneeded/old scratch files and folders
  during work and when free space starts running low; never delete other users'
  files or unclear-ownership items. Full cleanup/staging rules are in
  `docs/tmpdir-policy.md`.
- **Respect filesystem maximum:** never let our usage approach the filesystem
  cap (leave headroom for other users/system); bounded `--limit`/sample runs
  first, extract small reports, then clean large regenerable outputs.
- **Handle ENOSPC gracefully:** if space runs out, stop writes without corrupting
  existing outputs, preserve small reports/evidence, clean your own scratch,
  verify free space, then retry bounded (use documented resume/restart flags).
- **Secure random names:** because TMPDIR is shared, create scratch files/dirs
  with `mktemp` (`mktemp -d -p "${TMPDIR:-/tmp}" name.XXXXXX`) or Python
  `tempfile` — avoid predictable names.

## Rules

- Every long-running launcher gets a **process cap** (`ulimit -u`), a **nice/ionice
  setting**, a **`--jobs` cap**, and a log file.
- **Only ever lower the cap**: `ulimit -u N` fails (silently, under `|| true`) when N
  exceeds the hard limit, and raising the soft limit can starve the user's other
  sessions on a shared account. Prefer a value at or below the current soft limit.
- Verify kills by *cwd/env*, exclude `<defunct>` zombies, and exclude the grep command
  itself from "matches".
- Never run a crashing game under an auto-spawning debugger without a process cap.
- Conversion jobs default to 1 worker; opt in with `--jobs N` (N ≤ 4).
- For unattended Wine runs, set `AeDebug Debugger` to a no-op (or otherwise prevent
  `winedbg` from spawning) *and* keep the process cap; `Auto=0` alone is insufficient.
- Background corpus jobs belong in a dedicated long session, not a bounded turn.
- After aborting a background job, `kill -9` the whole tree and verify with `ps`
  (match on cwd or env, not only on the command name).
