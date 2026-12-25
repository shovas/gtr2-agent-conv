#!/usr/bin/env python3
"""Write-watchpoint on the monitor slots [driver+0x4010 + 0xfc*i] (i=0..3).

Attaches to every GTR2.exe thread, arms DR0 for a 4-byte write watchpoint at a
host address, and logs every hit with registers and a short stack window.
Usage:
  gtr2_slot_watch.py --pid PID --host-addr ADDR [--slot-index 0] --out LOG [--seconds 60]
"""
from __future__ import annotations

import argparse
import os
import signal
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import gtr2_write_watch as w


def watch_slot(pid: int, host_addr: int, out_path: str, seconds: float) -> int:
    attached: set[int] = set()
    deadline = time.monotonic() + seconds
    hits = 0
    with open(out_path, "w") as log:
        log.write(f"pid={pid} host_addr={host_addr:#x} seconds={seconds}\n")
        for tid in sorted(int(t) for t in os.listdir(f"/proc/{pid}/task")):
            try:
                w._ptrace(w.PTRACE_ATTACH, tid, 0, 0)
                os.waitpid(tid, 0x40000000)
                attached.add(tid)
                w._poke_debugreg(tid, 0, host_addr)
                w._poke_debugreg(tid, 7, w.dr7_write_watch(0, 4))
                w._ptrace(w.PTRACE_CONT, tid, 0, 0)
            except OSError as exc:
                log.write(f"arm_fail tid={tid} {exc}\n")
        while time.monotonic() < deadline and attached:
            for tid in list(attached):
                try:
                    wp, st = os.waitpid(tid, os.WNOHANG | 0x40000000)
                except ChildProcessError:
                    attached.discard(tid)
                    continue
                if wp == 0:
                    continue
                if os.WIFEXITED(st) or os.WIFSIGNALED(st):
                    attached.discard(tid)
                    continue
                if os.WIFSTOPPED(st):
                    sig = os.WSTOPSIG(st)
                    if sig == signal.SIGTRAP:
                        regs = w._getregs(tid)
                        dr6 = w._peek_debugreg(tid, 6)
                        stack = w._read_mem(pid, regs.rsp, 64) or b""
                        words = [struct.unpack_from("<I", stack, o)[0]
                                 for o in range(0, len(stack) - 3, 4)]
                        log.write(f"HIT tid={tid} rip={regs.rip:#x} rsp={regs.rsp:#x} "
                                  f"eax={regs.rax & 0xFFFFFFFF:#x} ecx={regs.rcx & 0xFFFFFFFF:#x} "
                                  f"edx={regs.rdx & 0xFFFFFFFF:#x} esi={regs.rsi & 0xFFFFFFFF:#x} "
                                  f"edi={regs.rdi & 0xFFFFFFFF:#x} dr6={dr6:#x} stack={words[:16]}\n")
                        log.flush()
                        w._poke_debugreg(tid, 6, 0)
                        w._ptrace(w.PTRACE_CONT, tid, 0, 0)
                        hits += 1
                    else:
                        w._ptrace(w.PTRACE_CONT, tid, 0, sig if sig != signal.SIGSTOP else 0)
            time.sleep(0.005)
        for tid in list(attached):
            try:
                w._poke_debugreg(tid, 7, 0)
                w._ptrace(w.PTRACE_DETACH, tid, 0, 0)
            except OSError:
                pass
        log.write(f"done hits={hits}\n")
    return hits


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--pid", type=int, required=True)
    ap.add_argument("--host-addr", type=lambda s: int(s, 0), required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seconds", type=float, default=60.0)
    args = ap.parse_args(argv)
    n = watch_slot(args.pid, args.host_addr, args.out, args.seconds)
    print(f"hits={n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
