# Runtime fault debugging — `null+0x36E` under UMU-Proton

How to reproduce and continue the GDI-fault investigation (2026-12-12/13). All commands are
guarded per `docs/resource-limits.md` (`ulimit -u`, nice/ionice); clean up by scanning
`WINEPREFIX` in `/proc/<pid>/environ` and killing exact PIDs.

## The chain (decoded, in order)

1. Wineserver: `create_device_manager()` returns `ACCESS_DENIED` for the `\Device`
   manager. `alloc_handle` (wineserver symbol) reads the object SD, masks the access and
   calls `check_object_access(obj, token=NULL, &access)`; failure sets
   `global_error = 0xc0000022`. The process token user SID is normal
   (`S-1-5-21-3987300898-2457619554-1022-1000`), so this is an access-mask/SD mismatch.
2. MountMgr, winebus and nsi then log `c0000022` device-creation failures.
3. `win32u` never loads the X11 driver (`winex11` has 0 mentions in `+module` output; no
   `+x11drv` output at all), even though `DISPLAY=:79` is set and
   `/tmp/.X11-unix/X79` is visible inside the container.
4. `[PEB+0xF8]` (GdiSharedHandleTable) stays `0` (host Wine: `0xd50000`).
5. 64-bit `gdi32.GetStockObject` dereferences the null table: `null+0x36E` faults on a
   thread-spawn loop (each fault has a unique thread id).

## Reproduce each probe

### 1. The fault with the simplest subject

```bash
cat > ${TMPDIR:-/tmp}/probe.sh << 'SH'
#!/bin/bash
SCRATCH=${TMPDIR:-/tmp}
export XDG_DATA_HOME=$SCRATCH/opencode/umu-gtr2/data XDG_CACHE_HOME=$SCRATCH/opencode/umu-gtr2/cache
export UMU_FOLDERS_PATH=$SCRATCH/opencode/umu-gtr2/data
export WINEPREFIX=$SCRATCH/opencode/probe_runtime
export GAMEID=gtr2-smoke
export PROTONPATH=$SCRATCH/opencode/umu-gtr2/UMU-Proton-11.0-2e-x86_64
export UMU_RUNTIME_UPDATE=0 DISPLAY=:79 WINEDEBUG=-all
ulimit -u 400 2>/dev/null || true
cd $SCRATCH/opencode/gtr2_full_sandbox
timeout 60 nice -n 10 ionice -c 3 $HOME/.local/bin/umu-run notepad.exe
SH
chmod +x ${TMPDIR:-/tmp}/probe.sh
# X must be alive: Xvfb :79 -screen 0 1280x1024x24 -nolisten tcp &
${TMPDIR:-/tmp}/probe.sh 2>&1 | grep -c "page fault"
```

Host Wine comparison (0 faults): `WINEPREFIX=${TMPDIR:-/tmp}/opencode/probe_plain DISPLAY=:79 wine notepad.exe`.

### 2. `+server` trace (names the denied operation)

Run the probe with `WINEDEBUG=+server` and grep:

```bash
grep -E "create_device_manager|ACCESS_DENIED" OUT
# 004c: create_device_manager() = ACCESS_DENIED { handle=0000 }
```

### 3. `+module` trace (maps the fault address to a DLL)

Run with `WINEDEBUG=+module`, then map the fault address:

```bash
python3 - << 'PY'
import re
addr = 0x6FFFFDD0661E  # take from the page-fault line
pat = re.compile(r'mapping (?:PE file )?L?"?([^" ]+)"? at 0x([0-9a-f]+)-0x([0-9a-f]+)')
seen = {}
for line in open('OUT', errors='replace'):
    m = pat.search(line)
    if m:
        seen.setdefault(m.group(1), (int(m.group(2), 16), int(m.group(3), 16)))
print([(n, hex(lo), hex(hi)) for n, (lo, hi) in seen.items() if lo <= addr < hi])
PY
```

### 4. Live PEB read (dumpable processes only)

```bash
gdb -batch -p <pid> -ex 'set $teb=(unsigned long)$gs_base' \
  -ex 'set $peb=*(unsigned long*)($teb+0x60)' -ex 'x/2gx $peb+0xf8'
# host Wine: 0xd50000 ; UMU-Proton: 0
```

### 5. `+token` trace

`get_token_sid()` shows the token user SID (normal `isiconv` SID).

## Ruled out (with measurements)

Prefix corruption (fresh prefix faults), X access (socket visible inside), user-namespace
mismatch (all processes + wineserver share one), `/dev/shm` (16 GB writable tmpfs),
seccomp (Seccomp 0), uid mismatch (all uid 1022), a failing syscall (strace: no EPERM for
object creation), gdb attach (services.exe/wineserver not dumpable; faulting threads
short-lived), nsenter into the container (permission denied).

## Next options

- Run the debugger **inside** the pressure-vessel container (needs a runtime that exposes
  its namespaces).
- Try a different Proton build with a matching runtime (GE-Proton 11-15 needs a newer
  runtime than the available steamrt4; its 32-bit loader resolves host libc).
- Patch/inspect `win32u`'s driver load in the UMU-Proton build to see why `winex11` is
  never attempted.
