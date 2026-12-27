#!/usr/bin/env python3
"""Hardware write-watchpoint for a running GTR2 (Wine) process.

Attaches with ptrace to every thread of the process whose name is GTR2.exe,
arms DR0/DR7 for a 4-byte write watchpoint at a guest address (host address
equals the guest address in the Wine WoW64 mapping; verified 2026-12-25), and
logs each hit: instruction pointer, stack pointer, DR6, and a short stack
window. Offline logic (address arithmetic, DR7 encoding) is unit-tested.

Usage:
  gtr2_write_watch.py --pid PID --static-va 0x947e48 --out LOG [--seconds 60]
  --static-va is the PE static address; the image base is resolved from the
  mapped PE sections' RVA/file-offset relation in /proc/PID/maps.

Safety: read-only attach/detach; never kills the game; detaches all threads on exit.
"""
from __future__ import annotations

import argparse
from collections import Counter
import ctypes
import os
from pathlib import Path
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


def _pe_image_layout(path: str | os.PathLike[str]) -> tuple[int, int, int, list[tuple[int, int, int]]]:
    """Return PE image base, header size, file alignment and section raw/RVA spans."""
    data = Path(path).read_bytes()
    if len(data) < 0x40 or data[:2] != b"MZ":
        raise ValueError(f"not a PE image: {path}")
    pe_offset = struct.unpack_from("<I", data, 0x3C)[0]
    if pe_offset + 24 > len(data) or data[pe_offset:pe_offset + 4] != b"PE\0\0":
        raise ValueError(f"invalid PE signature: {path}")
    coff = pe_offset + 4
    section_count = struct.unpack_from("<H", data, coff + 2)[0]
    optional_size = struct.unpack_from("<H", data, coff + 16)[0]
    optional = coff + 20
    if optional + optional_size > len(data) or optional_size < 64:
        raise ValueError(f"truncated PE optional header: {path}")
    magic = struct.unpack_from("<H", data, optional)[0]
    if magic != 0x10B:
        raise ValueError(f"expected PE32 image, got optional-header magic {magic:#x}")
    image_base = struct.unpack_from("<I", data, optional + 28)[0]
    file_alignment = struct.unpack_from("<I", data, optional + 36)[0]
    size_of_headers = struct.unpack_from("<I", data, optional + 60)[0]
    if not file_alignment or not size_of_headers:
        raise ValueError("invalid PE file alignment or header size")
    section_table = optional + optional_size
    sections = []
    for index in range(section_count):
        pos = section_table + index * 40
        if pos + 40 > len(data):
            raise ValueError("truncated PE section table")
        virtual_size, virtual_address, raw_size, raw_pointer = struct.unpack_from(
            "<IIII", data, pos + 8)
        if raw_size:
            sections.append((raw_pointer, raw_size, virtual_address))
    if image_base != PE_PREFERRED_BASE:
        raise ValueError(f"unexpected GTR2 PE preferred base {image_base:#x}")
    return image_base, size_of_headers, sections


def image_base_from_map_lines(lines: list[str], pe_path: str | os.PathLike[str],
                              page_size: int = 4096, name: str = "GTR2.exe") -> int:
    """Resolve a PE load base from file-backed map rows using section RVA/raw offsets."""
    if page_size <= 0 or page_size & (page_size - 1):
        raise ValueError("page_size must be a positive power of two")
    _image_base, header_size, sections = _pe_image_layout(pe_path)
    section_candidates: list[int] = []
    header_candidates: list[int] = []
    saw_module = False
    for line in lines:
        fields = line.split(maxsplit=5)
        mapped_path = fields[5].strip() if len(fields) >= 6 else ""
        if not mapped_path.removesuffix(" (deleted)").endswith(name):
            continue
        saw_module = True
        try:
            start = int(fields[0].split("-", 1)[0], 16)
            offset = int(fields[2], 16)
        except (ValueError, IndexError) as exc:
            raise ValueError(f"malformed map row: {line.rstrip()}") from exc
        map_size = int(fields[0].split("-", 1)[1], 16) - start
        if offset < header_size and map_size <= page_size:
            header_candidates.append(start - offset)
        for raw_pointer, raw_size, virtual_address in sections:
            raw_page = raw_pointer & -page_size
            raw_end = (raw_pointer + raw_size + page_size - 1) & -page_size
            rva_page = virtual_address & -page_size
            # Page-rounded tails can overlap the next PE section's first page.
            # Prefer section-page starts; only accept later offsets when they
            # lie inside the section's exact raw byte range.
            exact_section_offset = (
                offset == raw_page
                or (raw_pointer <= offset < raw_pointer + raw_size
                    and offset < raw_end)
            )
            if exact_section_offset and raw_page <= offset < raw_end:
                section_candidates.append(start - rva_page - (offset - raw_page))
    if not saw_module:
        raise RuntimeError(f"no {name} mapping in process maps")
    candidates = section_candidates or header_candidates
    counts = Counter(base for base in candidates
                     if base >= 0 and base % page_size == 0)
    if not counts:
        raise RuntimeError(f"PE section mappings for {name} yielded no page-aligned base")
    best_count = max(counts.values())
    winners = [base for base, count in counts.items() if count == best_count]
    if len(winners) != 1 or best_count < 2:
        raise RuntimeError(
            f"PE section mappings for {name} resolve ambiguously: "
            f"{sorted(counts.items())!r}; need a unique base supported by two mappings")
    base = winners[0]
    return base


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
    with open(f"/proc/{pid}/maps", encoding="utf-8") as fh:
        lines = fh.readlines()
    rows = [line.split(maxsplit=5) for line in lines]
    module_paths = {row[5].strip().removesuffix(" (deleted)") for row in rows
                    if len(row) >= 6 and row[5].strip().removesuffix(" (deleted)").endswith(name)}
    if len(module_paths) != 1:
        raise RuntimeError(f"expected one mapped {name} path, found {sorted(module_paths)!r}")
    path = module_paths.pop()
    return image_base_from_map_lines(lines, path, os.sysconf("SC_PAGE_SIZE"), name)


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
