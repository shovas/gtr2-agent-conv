# Prior-art review — game decompilation / recompilation / reverse-engineering corpus

Survey of `/home/agentshare/decomp-recomp` (2026-12-06), consolidated in
`docs/prior-art-review-decomp-recomp.md`. Use this topic when a future task
touches MSVC x86 reconstruction, RTTI/vtable recovery, differential testing
against the original binary, runtime oracle construction, static recompilation,
independent-function replacement, FP/physics fidelity, or agent-orchestrated RE
workflows.

## What it covers (priority order)

| Theme | Where it matters to us |
|---|---|
| Windows x86 PE / MSVC identification & matching | GTR2.exe compiler unknown (Rich header, `.comment`, `__ftol2`, `__real@`, `fnstsw ax/test ah,5`) — prerequisite for any byte-exact/recomp path; transferable MSVC6 idioms from CMR2Decomp |
| C++ classes / RTTI / vtables | `rtti_scan.py` static-recon pipeline (PE triage → RTTI → strings → signatures); live-vtable slot-patch precedent (D3D9 device on Prototype) for our internal engine vtables |
| Differential testing & oracles | byte-exact audits, reccmp/objdiff/asm-differ/decomp.me; oracle catalogue; verifier-gaming bans; circuit breaker ~3 identical failures |
| Static recompilation / incremental replacement | recomp-kit (x86→C, x87/CRT/D3D9 runtime, override→hook→redirect→interpreter→discovery/lazy_static ladder); our cave patching ≈ interpreter + operand patch |
| FP / physics fidelity | x87 control word `0x027f`/`0x007f`, `/QIfist`/FISTP, single precision, `FTOI`/`X87S_*`, physics semantics (suspension order, quarter-mass, grip limits) |
| Vehicle value porting | port contract with semantics column (empty meaning cell blocks implementation); derived vs extracted; units conversion at boundary; hub vs tread contact |
| Agent orchestration / persistent knowledge | swarm playbook (lead/worker/gate), defer slugs, MODLOG, our `knowledge/` write-back loop |
| Failed approaches / lessons | CMR2 parked probes (behaviour-equivalent source edits change bytes → source-shape fidelity), our VAL v1→v4 journey, heap-nondeterminism guards |

## Key transferables already committed

- `docs/prior-art-review-decomp-recomp.md` — full consolidated KB by theme, tooling inventory, gap analysis, prioritized roadmap, experiments E1–E5 with pass/fail criteria
- `knowledge/CHANGELOG.md` + `knowledge/SUMMARY.md` — prior-art review recorded

## Experiment pointers (from docs/prior-art-review-decomp-recomp.md §6)

- E1: GTR2.exe compiler identification (Rich header / `.comment` / x87 tells)
- E2: port-contract analysis of converted-car `arr244` tail divergence
- E3: internal vtable slot-patch trial (D3D9 live-vtable precedent)
- E4: automated oracle for cave patches (universal-modder oracle rules)
- E5: static recon of the actual GTR2.exe (`pe_info` → `rtti_scan` → `string_xrefs` → `aob_scan`)

Sources: `/home/agentshare/decomp-recomp/` (decomps/, tools/, meta/, knowledge/, n64/); `docs/prior-art-review-decomp-recomp.md`. Nothing external was imported; all findings were read-only and are marked as untrusted research data pending verification against our own binary.
