#!/usr/bin/env python3
"""Hardware write-watchpoint for a running GTR2 (Wine) process.

Attaches with ptrace to every thread of the process whose name is GTR2.exe,
arms DR0/DR7 for a 4-byte write watchpoint at a guest address (host address
equals the guest address in the Wine WoW64 mapping; verified 2026-12-25), and
logs each hit: instruction pointer, stack pointer, DR6, and a short stack
window. Offline logic (address arithmetic, DR7 encoding) is unit-tested.

Usage:
  gtr2_write_watch.py --pid PID --static-va 0x947e48 --out LOG [--seconds 60]
  --static-va is the PE static address; the image base is read from
  /proc/PID/maps (first GTR2.exe mapping), so per-run ASLR is handled.

Safety: read-only attach/detach; never kills the game; detaches all threads on exit.
"""
from __future__ import annotations

import argparse
import ctypes
import os
import signal
import struct
import sys
import time

PTRACE_PEEKUSER = 3
PTRACE_POKEUSER = 6
PTRACE_CONT = 7
PTRACE_GETREGS = 12
PTRACE_ATTACH = 16
PTRACE_DETACH = 17
PTRACE_SEIZE = 0x4206
U_DEBUGREG_OFFSET = 848  # offsetof(struct user, u_debugreg) on x86_64

_libc = ctypes.CDLL(None, use_errno=True)
_libc.ptrace.restype = ctypes.c_long
_libc.ptrace.argtypes = [ctypes.c_long, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p]

PE_PREFERRED_BASE = 0x400000


def dr7_write_watch(slot: int = 0, length: int = 4) -> int:
    """DR7 value enabling a local write watchpoint in *slot* (0-3) for *length* bytes."""
    if slot not in (0, 1, 2, 3):
        raise ValueError("slot must be 0-3")
    if length not in (1, 2, 4):
        raise ValueError("length must be 1, 2 or 4 (8 needs 64-bit mode)")
    len_bits = {1: 0b00, 2: 0b01, 4: 0b11}[length]
    enable = 1 << (slot * 2)
    rw_bits = 0b01 << (16 + slot * 4)          # 01 = write
    len_field = len_bits << (18 + slot * 4)
    return enable | rw_bits | len_field


def dr7_exec_watch(slot: int = 0) -> int:
    """DR7 value for a local instruction-execution watchpoint (no memory writes)."""
    if slot not in (0, 1, 2, 3):
        raise ValueError("slot must be 0-3")
    return 1 << (slot * 2)


def guest_address(image_base: int, static_va: int) -> int:
    """Map a static PE VA to the run-time address given the image base."""
    if static_va < PE_PREFERRED_BASE:
        raise ValueError("static VA below preferred image base")
    return image_base + (static_va - PE_PREFERRED_BASE)


def image_base_from_maps(pid: int, name: str = "GTR2.exe") -> int:
    with open(f"/proc/{pid}/maps") as fh:
        for line in fh:
            parts = line.split()
            if parts[-1].endswith(name):
                return int(parts[0].split("-")[0], 16)
    raise RuntimeError(f"no {name} mapping in /proc/{pid}/maps")


def _ptrace(req: int, pid: int, addr: int = 0, data: int = 0) -> int:
    ctypes.set_errno(0)
    res = _libc.ptrace(req, pid, ctypes.c_void_p(addr), ctypes.c_void_p(data))
    if res == -1 and ctypes.get_errno():
        raise OSError(ctypes.get_errno(), os.strerror(ctypes.get_errno()))
    return res


def _poke_debugreg(tid: int, idx: int, value: int) -> None:
    _ptrace(PTRACE_POKEUSER, tid, U_DEBUGREG_OFFSET + idx * 8, value)


def _peek_debugreg(tid: int, idx: int) -> int:
    return _ptrace(PTRACE_PEEKUSER, tid, U_DEBUGREG_OFFSET + idx * 8, 0) & 0xFFFFFFFFFFFFFFFF


class Regs(ctypes.Structure):
    _fields_ = [(n, ctypes.c_ulonglong) for n in (
        "r15 r14 r13 r12 rbp rbx r11 r10 r9 r8 rax rcx rdx rsi rdi orig_rax "
        "rip cs eflags rsp ss fs_base gs_base ds es fs gs").split()]


def _getregs(tid: int) -> Regs:
    regs = Regs()
    _ptrace(PTRACE_GETREGS, tid, 0, ctypes.addressof(regs))
    return regs


def _threads(pid: int) -> list[int]:
    return sorted(int(t) for t in os.listdir(f"/proc/{pid}/task"))


def _read_mem(pid: int, addr: int, size: int) -> bytes | None:
    try:
        with open(f"/proc/{pid}/mem", "rb", buffering=0) as fh:
            fh.seek(addr)
            return fh.read(size)
    except OSError:
        return None


def watch(pid: int, static_va: int, out_path: str, seconds: float,
          mode: str = "write") -> dict:
    base = image_base_from_maps(pid)
    target = guest_address(base, static_va)
    dr7 = dr7_write_watch(0, 4) if mode == "write" else dr7_exec_watch(0)
    attached: set[int] = set()
    hits: list[dict] = []
    deadline = time.monotonic() + seconds

    def arm(tid: int) -> None:
        _ptrace(PTRACE_ATTACH, tid, 0, 0)
        os.waitpid(tid, 0x40000000)  # __WALL: wait for the attach stop
        attached.add(tid)
        _poke_debugreg(tid, 0, target)
        _poke_debugreg(tid, 7, dr7)
        _ptrace(PTRACE_CONT, tid, 0, 0)

    with open(out_path, "w") as log:
        log.write(f"image_base={base:#x} static_va={static_va:#x} target={target:#x} dr7={dr7:#x}\n")
        for tid in _threads(pid):
            try:
                arm(tid)
            except OSError as exc:
                log.write(f"arm_fail tid={tid} {exc}\n")
        while time.monotonic() < deadline and attached:
            for tid in _threads(pid):
                if tid not in attached:
                    try:
                        arm(tid)
                        log.write(f"attached_new tid={tid}\n")
                    except OSError as exc:
                        log.write(f"attach_new_fail tid={tid} {exc}\n")
            for tid in list(attached):
                try:
                    wpid, status = os.waitpid(tid, os.WNOHANG | os.WUNTRACED | 0x40000000)
                except ChildProcessError:
                    attached.discard(tid)
                    continue
                if wpid == 0:
                    continue
                if os.WIFEXITED(status) or os.WIFSIGNALED(status):
                    attached.discard(tid)
                    continue
                if os.WIFSTOPPED(status):
                    sig = os.WSTOPSIG(status)
                    if sig == signal.SIGTRAP:
                        dr6 = _peek_debugreg(tid, 6)
                        regs = _getregs(tid)
                        window = _read_mem(pid, regs.rsp, 64) or b""
                        words = [struct.unpack_from("<I", window, o)[0]
                                 for o in range(0, len(window) - 3, 4)]
                        if mode == "exec":
                            ret = struct.unpack_from("<I", _read_mem(pid, regs.rsp, 4) or b"\0\0\0\0", 0)[0]
                            argp = struct.unpack_from("<I", _read_mem(pid, regs.rsp + 4, 4) or b"\0\0\0\0", 0)[0]
                            log.write(f"ENTRY tid={tid} return_addr={ret:#x} name_ptr={argp:#x}\n")
                            name = (_read_mem(pid, argp, 32) or b"").split(b"\0", 1)[0]
                            log.write(f"ENTRY_NAME {name!r}\n")
                            log.flush()
                        argp = struct.unpack_from("<I", _read_mem(pid, regs.rsp, 4) or b"\0\0\0\0", 0)[0]
                        argbytes = _read_mem(pid, argp, 32) if argp else None
                        arg_str = argbytes.split(b"\0", 1)[0].decode("latin-1", "replace") if argbytes else ""
                        hit = {"tid": tid, "rip": f"{regs.rip:#x}", "arg_str": arg_str,
                               "rsp": f"{regs.rsp:#x}", "dr6": f"{dr6:#x}",
                               "stack32": [f"{w:#x}" for w in words[:16]]}
                        hits.append(hit)
                        log.write(f"HIT tid={tid} rip={regs.rip:#x} rsp={regs.rsp:#x} dr6={dr6:#x} "
                                  f"eax={regs.rax & 0xFFFFFFFF:#x} esi={regs.rsi & 0xFFFFFFFF:#x} "
                                  f"ecx={regs.rcx & 0xFFFFFFFF:#x} edx={regs.rdx & 0xFFFFFFFF:#x} arg={arg_str!r}\n")
                        log.flush()
                        _poke_debugreg(tid, 6, 0)
                        _ptrace(PTRACE_CONT, tid, 0, 0)
                    else:
                        _ptrace(PTRACE_CONT, tid, 0, sig if sig != signal.SIGSTOP else 0)
            time.sleep(0.005)
        for tid in list(attached):
            try:
                _poke_debugreg(tid, 7, 0)
                _ptrace(PTRACE_DETACH, tid, 0, 0)
            except OSError:
                pass
        log.write(f"done hits={len(hits)}\n")
    return {"image_base": base, "target": target, "hits": hits}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--pid", type=int, required=True)
    ap.add_argument("--static-va", type=lambda s: int(s, 0), required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seconds", type=float, default=60.0)
    ap.add_argument("--mode", choices=("write", "exec"), default="write",
                    help="write: data write watch; exec: stop at entry of a function")
    args = ap.parse_args(argv)
    res = watch(args.pid, args.static_va, args.out, args.seconds, args.mode)
    print(f"target={res['target']:#x} hits={len(res['hits'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
