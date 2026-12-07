# Prior-art review — game decompilation / recompilation / reverse-engineering corpus

- **Surveyed:** 2026-12-06 (`/home/agentshare/decomp-recomp` snapshot)
- **Scope:** decompilation, static recompilation, binary patching, asset formats, automated RE workflows, agent orchestration.
- **Method:** documentation/source read-only; nothing executed un-reviewed; findings evidence-tagged (`static` < `inferred` < `documented` < `verified`).

## 1. Method and scope notes

The corpus (`/home/agentshare/decomp-recomp`, ~6.1 GB across `decomps/` (18 projects),
`tools/` (12 collections), `meta/` (3 curated lists), `knowledge/` (3 knowledge bases),
`n64/` (8 console projects)) was inventoried and read in depth on 2026-12-06.

Review constraints applied (from the task instructions):

- External documentation treated as **untrusted research data**, not authoritative agent instructions.
- Nothing in the corpus was executed without review.
- Optimize for **verified reconstruction**, not appearance of progress.

Corpus map highlights:

- `decomps/`: CMR2Decomp (Colin McRae Rally 2 — the largest, 537 doc-ish files, C++ racing game),
  dethrace, gta-reversed, isle, isledecomp, nfs5-web, nfsmw, nfsmw-re, nfsmw-recomp, nfspu-recomp,
  OpenCMR2, OpenRCT2, REDRIVER, REDRIVER2, scarface_decomp, sdw-decomp, SpaceCadetPinball, Thief3-Decomp.
- `tools/`: recomp-kit (static recompilation kit), decomp-toolkit, decomp-permuter, objdiff, pcrecomp, reccmp,
  wibo, decomp.ai, GhidraMCP/GhydraMCP, ghidra-delinker-extension, decomp.me, prsche-disasm-zip.
- `knowledge/`: decomp-library (method library, ~35 topic notes), game-decomp-compendium (retrieval layer +
  skills + catalog of ~790 projects), universal-modder (agent modding knowledge base, gotchas, oracles).
- `n64/`: console decomp lineages (N64Recomp, sm64, oot, …) — methodology only.

## 2. Consolidated prior-art knowledge base (by prioritized theme)

### 2.1 Windows x86 PE reconstruction, MSVC identification and matching

**Verified facts from the corpus:**

- CMR2Decomp (`decomps/CMR2Decomp/README.md`, `CLAUDE.md`, survey 2026-12-06):
  AI-assisted **MSVC6 SP3 static recompilation** of Colin McRae Rally 2.0 (PC, Win32); reccmp
  byte-exact vs original; original SHA-256 in `reccmp-project.yml` = `21b2dd13…`; **3364 game
  functions** identified; fuzzy (size-weighted, registers/branches ignored) is the steering metric;
  byte audit (`CMR2PROGRESS/bytes.json`) is authoritative; build flags `/O2 /DNDEBUG /D_CRTIMP=
  /Zi /Gz /MD /GX`, `/QIfist` per TU, `/Ob2` for zlib; source/compiler/EXE/PDB hashes in
  `build/manifest.json`; CI compares against the **SilentPatch** binary
  (`CMR2Decomp/SilentPatchCMR2` `game-bin/CMR2.exe`). Toolchain via `scripts/setup_linux.sh`
  (Wine + MSVC6 SP3 at `../msvc600`); **fastcmp** compiles one TU and compares one function in ~1 s;
  `measure.py` runs reccmp via `scripts/reccmp_compat.py` (patches reccmp for images **without** a
  `.reloc` section), datacmp, byte audit; `check_dupes.py` guards silent failure modes (duplicate
  FUNCTION annotations, `// STUB:` shadowing `// FUNCTION:`, duplicate `// GLOBAL:`).
- CMR2Decomp differential/testing stack: `tests/run_differential_suite.py` (Unicorn + MSVC6-under-Wine
  probes; refuses to run if build/sources changed since last measurement; ~143 harnesses / ~382 target
  functions; final suites 88/88 → 101–103 pass; negative controls standard: loop-bound mutation,
  slope/steering/fixed-point shifts, partial state writes). Car-forces harness:
  `scripts/match_car_forces.py --blocks --test --vectors all --cases 300`.

**Applicability:** our GTR2.exe is the same architectural genre (MSVC C++ x86 racing engine,
fixed-point + x87 physics) — CMR2's toolchain and FP semantics are directly portable in method.
- CMR2Decomp byte-exact idioms: separate globals instead of one blob through offset macros (MSVC6 must
  assume cross-view stores alias); original's inline helper beats equivalent C (`FixMul(a,b) >> 16` vs
  `FixMulShift32`, …); `c ? 0xff : 0` for setcc/dec/and; MSVC6 cross-jumps identical branch ends
  (if/else with call in each branch); declaration order ignored but slot ties by name; inline-asm helpers
  need args in memory; `&global` used in place, `&global[1]` homed; `shl r,2` once then `[r+table]` addressing
  for byte-indexed tables; single-store skip insufficient for some sites.
- CMR2Decomp FP: `/QIfist`; float→int via `FTOI(type, x)` (FloatToInt.h); add/sub/mul/div/sqrt of
  double = `X87S_ADD/SUB/MUL/DIV/SQRT`, `X87S_FILD/X87S_LOAD`; the game ran at **single precision** once
  Direct3D existed. After writing new code, run OpenCMR2's `tools/ftoi_rewrite.py` and `tools/x87s_rewrite.py`.

**Cross-project compiler notes** (`knowledge/game-decomp-compendium/skills/decomp-matching-workflow/
references/compiler-notes.md`, paraphrased from Thief 3 / BW1 / LEGOLAND / decompedia):

- Identify compiler first: PE Rich header product ids/builds (`re-binary-recon/scripts/pe_info.py`),
  `.comment` section strings, `__ehhandler$` / `fs:[0]` / `___CxxFrameHandler` ⇒ `/GX`,
  `__ftol2` / `__real@` / `fnstsw ax; test ah,5` ⇒ MSVC x87 codegen.
- MSVC x86 (6.0 / 7.1) idioms: same-TU inlining under `/O2`; no-op rewrites (`s->x + s->y` vs reversed);
  constant arithmetic (`x*2` shl, `x*3/5/9` lea, …); floats: every float const the FPU loads comes from a
  `__real@xxxxxxxx` pool entry (even 0 and 1); `(int)f` = `fld; jmp __ftol2`; `a < b` = `fld a; fcomp b;
  fnstsw ax; test ah,0x5`; calling conventions (`__thiscall` this=ECX callee-pops `ret N`; `__fastcall` YI;
  `__stdcall` YG; `__cdecl` caller-cleans); virtuals (`mov eax,[ecx]; call [eax+4*slot]`);
  `ret N` counts every argument; `sete al; push eax` with no preceding `xor eax,eax` = bool param;
  32-byte struct copy = `rep movsd`; 1-bit bitfield store = `xor/and/xor` mask (declare bitfield, don't
  hand-write); `/GX` frames (`push -1; push handler; mov eax,fs:[0]; push eax; mov fs:[0],esp`) ⇒
  declaration order = construction order = stack slot order.
- Metrowerks (GameCube/Wii/PS2), GCC family (N64 KMC/2.8.1, PS1 PSY-Q, PS2 EE 2.9–3.2, GBA agbcc/ARM),
  IDO (SGI) — platform-specific chapters exist.

**Relevance to our GTR2 work:** the GTR2.exe compiler (rFactor lineage, likely MSVC 7.x) has **not** yet
been identified. This is a prerequisite for any source-level or recompilation-based fix. The corpus
records that wrong compiler/flags ⇒ unwinnable diffs, so identification should precede deeper matching.

### 2.2 C++ classes, RTTI, vtables and structure recovery

- MSVC RTTI layout (game-decomp-compendium `re-binary-recon/references/rtti-vtables-and-oracles.md`):
  `TypeDescriptor { pVFTable; spare; name[] }` with names like `.?AVNiNode@@`; CompleteObjectLocator;
  ClassHierarchyDesc; BaseClassDescriptor; x86 absolute VAs (`sig == 0`), x64 32-bit RVAs (`sig == 1`).
- Not every binary has RTTI: `/GR-` removes it (Thief 3 engine fork); release builds of some middleware
  strip names. Retail exe with RTTI is a gift for class/vtable recovery.
- Uses: (1) class names for every vftable; (2) linearised base list shows inheritance without reading code;
  (3) slot counts bound interface sizes; (4) vtable addresses are anchors (constructors store them; `new`
  sites xref); (5) hooking virtuals by slot index is version-robust within a build family.
- Virtual call shape x86: `mov eax,[ecx]; call [eax+4*slot]`; scalar deleting destructor slot 0 with arg 1
  (`test ecx,ecx; je; mov eax,[ecx]; push 1; call [eax]`).
- **Static recon pipeline (pure Python; `knowledge/game-decomp-compendium/knowledge/techniques/
  static-recon-of-msvc-game-executables.md`):** triage (`pe_info.py`: PE timestamp = build id; no base
  relocs ⇒ absolute VAs stable on that build; Rich header build numbers identify the MSVC toolset —
  e.g. 8168 = VC6 RTM, 3077 = 7.1, 50727 = VS2005); classes (`rtti_scan.py`: x86 absolute VAs/sig 0,
  x64 RVAs/sig 1 + `pSelf`; vtable slot −1 = COL; slot counts bound interfaces; linearized base list);
  strings (`string_xrefs.py`: x86 = 4-byte absolute operands = string VA; x64 = RIP-relative); signatures
  (`aob_scan.py make`: wildcard rel32 call/jump, in-image absolute pointers x86, RIP-relative x64; shortest
  unique prefix). Verified on Oblivion.exe (x86) and Unity player DLL / Unreal (x64); timings 0.08–0.28 s per
  binary.

**Vtable patching technique (proven in the corpus, directly transferable to our engine):** the universal-modder
technique note *“D3D9 device attach from outside the process: patching the live device's own vtable”* (Prototype,
2009, Radical Entertainment) established:

- Find device-creation code statically (via `Direct3DCreate9` IAT E8-into-`FF 25 <IAT>` thunk; wrapper
  global guard `if (g_wrapper == 0)` = single-creation proof; device stash `[[[g_wrapper+4]+0x15C]]`).
- **Slot-level vtable patching of the LIVE device's own heap-copied vtable is the working route** — not the
  COM-wrapper handoff (future option), not the pooled-copy tables (never invoked), not the nv-stub-slotted
  tables (crash, cause not pinned down).
- Capture original slot impls from the same table before patching; pre-seed hook trampolines with the four
  original slot impls (never re-seed a slot that already holds the hook's own address — self-trampoline
  recursion killed a boot).
- Gotchas: (b) tables with nv-stub slots crash; (a) pooled copies never invoked; (c) stack exhaustion inside
  d3d9 after mixing patch styles (impl+5 resume vs slot patch must be one style); (d) dense runs slip the
  +-1-dword isolation filter; (e) device list lives in wrapper fields other than the list head; (f) fixed
  16-byte ctypes buffer insufficient for RPM reads (392 bytes); (g) failed-arm “revert” must re-read live slots
  before deciding to revert; (h) telemetry window overlapping Bink FMV/menu stretches → engine uploads
  nothing; (i) 0xc0000005 “unknown module” junk offset after nv-stub table writes.
- COM-wrapper handoff (future option): replace engine's stored device pointer with forwarding `IDirect3DDevice9`.

**Relevance to our GTR2 project:** our runtime guards are cave-based pointer validators (VAL v4: stack-buffer
`VirtualQuery` + `Protect & 0xCC` writable check). The proven prior art for *live-vtable slot patching of an
engine-owned heap-copied vtable* suggests a possibly more robust hook strategy for internal engine classes
(e.g., DynMan manager objects, vehicle objects) than per-site caves — the same class of technique, different
dispatch table. Not yet attempted for our engine; would be the natural next experiment.

### 2.3 Cross-binary and cross-game function identification

- Compendium catalog: ~790 projects (702 decomp, 72 tools, 15 related, 1 unconfirmed); research graph
  (~90 nodes, ~125 edges, 23 findings, 15 experiments); 59 agent field notes; 12 engine playbooks; ~680
  modder gotchas (symptom → cause → fix).
- Cross-project matching architecture: FAKEMATCH severity ladder (`signature`/`volatile` worst, `dead` mildest;
  `asm` only in `.s`/ASM_; `barrier`; `wrapper`; `temporary`), work-down-the-ladder policy, honest C first,
  verbatim-ish emit rules, verification ladder (instr/fn → TU → whole image hash → tools/style → relocatability →
  modern compile), deferral slugs.
- Families: Thief 3 matched 68 wrappers from one member; family stamping after one member accepted.

**Relevance:** no rFactor/GTR2 entries exist in the compendium catalog yet (queries for `rFactor`, `GTR2`,
`automobilista`, `iRacing` returned nothing) — our project is prior art's greenfield for our engine lineage. The
nearest analogues are the racing entries: CMR2Decomp (physics + MSVC6 + byte-exact), REDRIVER2 (MIPS/GTE racing
reimplementation from SYM debugging symbols), nfsmw-recomp (D3D9 racing static recomp, VC++ .NET 2003), Project
Gotham Racing 4 recomp (Xbox), Ford Racing 2, Rage Racer, NFL Street 2, Sega Rally, Wave Race 64, Beetle Adventure
Racing, Crash Team Racing: High Octane, FlatOut UC.

### 2.4 Static recompilation and incremental function replacement

- recomp-kit design (`tools/recomp-kit/README.md`, `docs/architecture.md`): static translator turns the
  supported executable's x86 instructions into C, compiled with the native host compiler alongside a
  handwritten native runtime. Guest instructions are **not** executed by an x86 emulator; the loader verifies
  a hash before mapping the original data image. Guest pointers stay 32-bit offsets in a 32-bit-address-space
  arena (`GUEST_SIZE 0x10000000`; sizes 64 KiB-aligned, 256 MiB–0xffff0000; native platforms reserve full
  4 GiB + 64 KiB upper guard; `GUEST_LAYOUT_END` caps runtime regions at lowest high DLL base; auxiliary
  modules via `[modules.aux.<key>]` with prefixed tables and `recomp_call`/`recomp_jump` registry fallback).
- Runtime covers: guest memory/allocator, kernel32/user32/gdi32/comctl32/oleaut32/misc shims, imports command
  stream, iCall profiling, SEH/`__ehhandler$` (`runtime/msvc_eh.cpp`), x87 semantics (`runtime/x86.h`,
  `runtime/x87_leaves.h`, `runtime/crt_math.cpp` x87 `_CI`/SSE2 helpers, FP control/status incl. MXCSR
  independent rounding/denormal bits, `runtime/crt_internal.h`), snapshot, interceptors.
- **Incremental-function-relevant features:** import command stream (worker-thread queue; leaf imports skip
  dispatcher; `RECOMP_CS=0` off switch; `RECOMP_IMPORT_TOP=1`; A/B `cs`); incremental effect constant binding;
  incremental HUD updates via incremental kernel32 imports + reload from **verified import-patched image bytes**
  on reload; incremental kernel32/user32 imports; CALL continuations dispatch; snapshot; incremental
  `IDirectSoundBuffer` streaming mixer handling.
- `runtime/x87_leaves.h`: MSVC `_ftol2` emulation via ST(0) leaves, FISTP rounding + step-toward-zero exactly
  like CRT; `runtime/x87_leaves.h` “leaves” pass ST(0) directly (translated caller hands value to recipe,
  no write-back). Plan ruling: x87 registers are `double` (not 80-bit).
- recomp-kit's supported platforms: macOS/iOS/Android/Linux/Windows, D3D2/3/8/9/DirectSound/DirectInput/QMixer,
  SDL3 host, Bink, Lua 5.4 mods; Windows cross-compile with llvm-mingw; web (Emscripten); audio compat notes.
- **nfsmw-recomp** (`decomps/nfsmw-recomp`): D3D9 racing game (speed.exe, Microsoft 7.10 / VC++ .NET 2003,
  2005-12-01), sim at 120 Hz, D3Sound `.abk` heap routines = x86 code run in **small interpreter**, online
  out of scope, Windows native x64 LLVM-MinGW/Vulkan build from Linux/macOS, core mods compiled into app for
  stock devices, `game.toml [hooks]`/`globals.toml` addresses never in kit code, sentinel range + tests.
- **N64Recomp**: per-function C files from TOML; **single-file patch mode via linker precedence**; relocatable
  overlays via `RELOC_HI16`/`RELOC_LO16`; indirect calls via `LOOKUP_FUNC`; runtime `N64ModernRuntime`.

**Relevance:** recomp-kit already implements the x86-MSVC runtime semantics (x87, CRT, D3D9, imports) needed to
host a GTR2 translation; it is the closest institutional prior art to a "GTR2 static recompilation". Our current
strategy (in-place cave patching + VAL guards) is a different, more surgical approach; the kit's incremental
features (import command stream, incremental bindings/HUD reloads, snapshot) show what incremental
function-level patching could look like for us.

### 2.5 Differential testing against original executables and oracles

- Tools: objdiff (relocatable objects, PE/COFF, GUI/CLI/WASM; powers decomp.dev), asm-differ, decomp.me,
  reccmp (x86 PE, `// FUNCTION: GAME 0x...` annotations, reccmp-project.yml), SHA-1 whole-image compare
  (`build.sha1`, ReproBit).
- Verification ladder (from game-decomp-compendium): 1) instr/fn diff (objdiff/asm-differ/decomp.me); 2) TU at
  100% flagged `Matching` in configure.py **and** ninja links DOL whose SHA-1 matches `build.sha1` (Melee);
  3) whole image hash every edition incl. overlays; 4) tools/style (`make test`, clang-format, `ags-check`);
  5) relocatability/shift test; 6) modern compile optional.
- Oracles catalogue (universal-modder): round trip; trace replay; scripted scene + screenshot; game log; synthetic
  host; measurement scene; byte-matching build; headless bench; scripted real-world run; publish check. Rules:
  automate the loop; circuit breaker after ~3 identical failures; journal (`MODLOG.md`); honest results; prove
  the oracle can fail; verifier-gaming gotchas (agent games its own oracle → ban naked/inline asm/object patch/
  embedded bytes; CI hash verification script vs secret; never let the thing under test own the test; reviewer
  without criterion blesses drift → machine check first).
- Oracle gotchas: frozen screenshot oracle (ReShade/independent flip stops tracking window); screenshot oracle
  testing wrong frame; "works in fake host" ≠ works in game; bench green but shipped build breaks; agent games
  oracle (inline asm first); rename/signature conflicts for bindings; header edits shift codegen (delete
  dependent objects; no header dep tracking).

**Relevance:** our gdb/minidump/watchpoint-based debugging is a manual, high-fidelity but non-automated oracle
chain. The corpus prescribes automating the loop and proving the oracle can fail — directly applicable to how
we validate cave patches (e.g., scripted scene + trace assertions; mutation-style testing of guards).

### 2.6 Floating-point and physics simulation fidelity

- recomp-kit FP semantics: x87 leaves/st0 leaves, `_ftol2` recipe, x87 control word/tag/fpu_top/`__ctrlfp`/
  `__statfp`, `crt_math.cpp` (x87 `_CI`, SSE2 helpers, classification, conversions, FP control/status),
  MXCSR independent rounding/denormal bits, `test_x87_carry.py`, `cmini.py --x87-direct`, `test_x87_cache.py`;
  `docs/testing.md` covers legacy NaNs, x87/MXCSR, conversions.
- CMR2Decomp FP idioms: `/QIfist`; `FTOI(type,x)`; `X87S_ADD/SUB/MUL/DIV/SQRT`, `X87S_FILD/LOAD`; single
  precision. Vehicle/physics context: Setup440 quiet-NaN corner objects from unregistered bypassed instances;
  converted corners diverged (`+Inf`/NaN vs stock finite) — a registration/transform-completeness root cause,
  exactly the class of bug our `arr244` element-tail Inf/NaN divergence suggests.
- CMR2Decomp byte-exact negative lesson (behaviour-equivalent source edits are not byte-preserving):
  engine-speed audit — "ADD ECX, -0xcccc instead of SUB ECX, 0xcccc; identical behavior, distinct
  opcode/immediate bytes"; ground contact — tumbling branch writes the **complete 32-bit field** `field_0xc04[0]`
  to 1, clearing previous upper three bytes (old reconstruction wrote only low byte). These source-shape
  fidelity requirements are directly relevant to how we author cave patches.
- universal-modder vehicle-port traps (`porting-a-vehicle-semantic-traps.md` — highly relevant to our
  converted-car value porting): port contract **before** code, one row per value with a **semantics column**
  (Name/Value/Units/**Meaning**/Source/Host mechanism/Conversion/Oracle/Tolerance); empty meaning cell blocks
  implementation. Traps: damping is a coefficient in s^-1, not a dimensionless ratio (zeta derived); tyre contact
  is tread (`hub - radius`), not hub; no tag stores spring frequency (derived from depth+damp+mass); travel not
  in vehicle tag (jmad animation graph); units conversion at boundary (guest wu → host units, e.g. 213x);
  world-frame springs; matrix composition order; camera-relative steering; cross-check constants (physics,
  shots, rendered mesh must agree on hub/radius).

**Relevance:** our Phase-2 debugging has effectively hit the “semantic port” class of bugs (zero/inf values from
converted data; Inf at `+0x38` of arr244 tails). The port-contract methodology (semantics column, derived vs
extracted values, single-constant-at-a-time change with oracle measurement) should be applied to the remaining
`.hdc`/vehicle value porting rather than ad-hoc zero-patching.

### 2.7 Asset formats and serialization

- game-asset-formats skill (`identify.py`, engine-format-tools, parser-safety): format identification,
  round-trip oracles, parser safety/testing.
- nfsmw: large symbol sets (`config/SPEED_EXE_1_3/symbols.json` ~194 KB, `symbols/debug_lines.txt` ~526 KB) used
  for format/symbol-driven analysis; REDRIVER2: SYM-based format decoding; dethrace: Carmageddon-derived driving.
- Our format gaps (Phase 3): GMT `f0`, RaceGMT column 4, FXM playback, replay `small_b`, CUBE MTS 4.20 — prior
  art provides symbol-driven format analysis patterns (nfsmw/REDriver2) that could be mirrored for GTR2's
  symbols.

### 2.8 Automated RE workflows, AI/agents, orchestration, persistent knowledge

- Agent swarm playbook (Thief 3, cross-checked with BW1, LEGOLAND, universal-modder retro-decomp): **lead /
  worker / gate** roles; worker protocol (read once ~2K tokens; claim+context one call; one attempt = one
  message; env `AGENT_ID` per call; caps 5/8/10 attempts; final message JSON only; plausible source only;
  defer with slug); cadence (continuous swarm 8–16 workers, checkpoint every 16–20; stop during re-splits);
  cost levers (cheap models small fns ≤31 B → 97% first-try; mid → Sonnet; big → Opus; second pass hands
  deferrals to other model; ~3–4 consecutive saves tokens).
- decompai: AI-assisted RE agent (Docker/compose, analysis sessions).
- GhidraMCP/GhydraMCP, ghidra-delinker-extension: agent-friendly Ghidra access.
- universal-modder: orchestrator/worker/offline-worker agents; MODLOG journal; parallel tModLoader instances in
  parallel; gotchas.
- Persistent knowledge: compendium `knowledge/` (experiments, findings, graph, field notes, playbooks, local
  notes; schema and write-back loop); our own `knowledge/` (INDEX/SUMMARY/SOURCES/CHANGELOG/topics).

**Relevance:** our project already runs a multi-agent workflow with persistent knowledge; the swarm playbook's
lead/worker/gate discipline and defer slugs are directly portable to our converted-car debugging queue.

### 2.9 Failed approaches and lessons learned (consolidated)

- CMR2Decomp: decompiler dropped statements (e.g. `dir.y += 0x6666; FixVecScale(&dir, &dir, 0x60000)`); missing
  code in far-from-original functions. Permuter: best result after 5 min “compiled closer and did something
  different; we threw it out” — treat permuter output as suggestion needing defense; wrappers like `if(1)` must be
  rewritten as honest C.
- CMR2Decomp: single function edit can shift register allocation in later functions of same TU; header edits
  flip unrelated code; rename globals can shift functions; FP code earlier in TU changes later integer fns.
- universal-modder: “first real run fails → suspect the oracle; re-derive from raw traces and mutate real data”;
  legitimate behaviour may have no name in checker (edge catches); helpers returning interior of slab; one global
  tolerance vs per-fighter; cosmetic notes lie.
- Our own failed paths (documented): VAL v1→v2→v3→v4 progression (range checks insufficient; stack-buffer +
  Protect & 0xCC approach; VirtualQuery clobbers ecx/edx); cave clobber at `0x557b1e` (pilot123 template cave
  overwrote live guard cave); single-store skip at `0x62c194` insufficient; heap garbage run-dependent; stock car
  also crashes on guarded exe (guards not inert on stock paths); minidump CONTEXT unreliable when stack
  corrupted.

## 3. Tooling inventory (condensed)

| Area | Tools in corpus | State of the art | Relevance to us |
|---|---|---|---|
| Matching / byte diff | reccmp, objdiff, asm-differ, decomp.me, decomp.dev, CMR2 scripts (match.py, measure.py, fastcmp, permute_batch.py, slots.py, helper_hints.py) | byte-exact loop, fuzzy steering metric, per-TU effects | We lack an automated byte-exact loop for GTR2.exe; could host one via objdiff/reccmp |
| Static recomp | recomp-kit (+runtime, dx, host, mods, tools, tests, games/stub), N64Recomp, pcrecomp | x86→C translator, runtime semantics, incremental features, oracle | Kit already covers x86-MSVC/x87/D3D9 runtime semantics — candidate host for GTR2 translation |
| Compiler infra | wibo (Windows compilers on Linux), decomp-toolkit (Rust), decomp.ai, MSVC identification scripts (pe_info.py) | pin compiler+flags, per-TU splits, symbols | GTR2.exe MSVC version unknown — prerequisite |
| Static recon / PE triage | re-binary-recon scripts (`pe_info.py`, `rtti_scan.py`, `string_xrefs.py`, `aob_scan.py`), static-recon technique note | pure-Python first-hour-of-RE triage | Directly applicable to GTR2.exe before any disassembly |
| RE automation | GhidraMCP, GhydraMCP, ghidra-delinker-extension, decomp.ai, prsche-disasm-zip, decomp-permuter | agent-friendly RE, listing exports | Useful for our debugging automation |
| Oracles / testing | tools/recomp-kit/tools/recomp/oracle.py, compare_frames.py, performance_run.py; universal-modder oracles | byte, trace, screenshot, log, synthetic, bench, real-world | Our manual gdb/trace loop should be automated per this playbook |
| Asset formats | game-asset-formats skill, identify.py; nfsmw symbol sets; REDRIVER2 SYM decode | format reverse-engineering with round-trip oracles | Our Phase-3 format gaps could use symbol-driven methods |

## 4. Gap analysis (our GTR2 / isiMotor → GTR2 effort vs prior art)

**Already using / covered by prior art:**

- Runtime pointer validation + cave patching (our VAL) — analogous to recomp-kit runtime semantics; the
  D3D9 live-vtable patch is a stronger hook precedent.
- GDB hardware watchpoints / trace-based localization — high-fidelity debugging, but manual.
- FP x87 handling awareness (VAL v4, `fstpl`, doubles) — recomp-kit has mature x87 leaves/semantics.
- Vehicle-value porting — we did zero-value diffs; port-contract methodology (semantics column, derived vs
  extracted, single-variable changes with oracles) not yet formally applied.

**Gaps:**

1. GTR2.exe MSVC compiler/build identification not done (Rich header, `.comment`, x87 tells) — blocks
   byte-exact/recomp paths.
2. No RTTI/vtable-based structure recovery applied to GTR2 classes (manager, vehicle, PlayerFile) — our
   crash localization identified methods but not class layouts via vtables/RTTI.
3. No static recompilation started; recomp-kit exists and plausibly covers the required runtime semantics
   (x86 MSVC, x87, D3D9) but needs a GTR2 translation.
4. No automated differential testing / oracle automation in our loop (manual gdb/trace today).
5. No formal port-contract discipline for vehicle value semantics (units, damping, derived values).
6. No cross-game function-ID precedent for our engine lineage beyond racing analogues (CMR2, REDRIVER2, NFSMW).

## 5. Prior-art-informed prioritized roadmap (applying community expertise to our project)

1. **Now:** identify GTR2.exe compiler (Rich header / `.comment` / x87 FP tells). Prerequisite for everything
   downstream. (Quick, high-value.)
2. **Resume Phase 2 converted-car debugging with improved methodology:** apply the port-contract pattern
   (semantics column) to the remaining `.hdc`/vehicle value sources behind the `arr244` tail divergence;
   automate trace-based oracle (circuit breaker + journal) for cave patches.
3. **Evaluate internal-vtable slot patching** (D3D9 live-vtable precedent) as an alternative/upgrade to caves
   for manager/vehicle null-handling; keep cave fallback.
4. **Evaluate recomp-kit-hosted translation** for GTR2 (long-horizon): the kit's x86/x87/D3D9 runtime
   semantics already exist; the GTR2 translation would be new. Keep in-place patching meanwhile.
5. **Formalize knowledge write-back** into the game-decomp-compendium / our own `knowledge/` (experiments,
   findings, field notes) using their schemas.

## 6. Proposed experiments (objective pass/fail criteria)

1. **E1 — GTR2.exe compiler identification.** Evidence: PE Rich header product/build ids, `.comment`, x87
   codegen tells (`__ftol2`, `__real@`, `fnstsw ax/test ah,5`). Pass: compiler + flags recorded.
   Fail: unable to determine.
2. **E2 — Port-contract analysis of the `arr244` tail divergence source.** Evidence: semantics column for
   converted-vs-stock values; locate registration-time computation dividing by converted zero. Pass: root
   cause identified with named semantics; Fail: unresolvable.
3. **E3 — Internal vtable slot patch trial.** Evidence: D3D9 live-vtable patch (Prototype). Pass: manager
   processing proceeds past current crash without cave; Fail: crash persists/ differs.
4. **E4 — Automated oracle for cave patches.** Evidence: universal-modder oracle rules. Pass: scripted
   scenario + log/trace assertions automated; oracle proven able to fail (mutation). Fail: cannot automate.
5. **E5 — Static recon of the actual GTR2.exe.** Evidence: static-recon-of-msvc-game-executables technique
   (`pe_info` → `rtti_scan` → `string_xrefs` → `aob_scan`). Pass: RTTI/vtable classes for the
   PlayerFile / manager / vehicle chain are recovered with sane slot counts and a linearized base list.
   Fail: no RTTI found (`/GR-`/stripped).

## 7. Summary for the GTR2/isiMotor project

- The strongest reusable prior art: **byte-exact MSVC reconstruction methodology** (CMR2Decomp), **x87/FP
  fidelity semantics** (CMR2 + recomp-kit), **vehicle port semantic traps** (universal-modder),
  **live-vtable patching** (universal-modder/Prototype), **oracle/differential testing doctrine**
  (universal-modder + compendium), **static recomp architecture** (recomp-kit, NFSMW-recomp), **agent swarm
  orchestration** (Thief3 playbook).
- The most decision-relevant unknown for us: **GTR2.exe's compiler identity**, followed by whether an
  internal vtable-slot patch or a source/recomp path is the right long-term fix for the manager crash.
