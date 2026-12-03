# Runtime Acceptance Harness & Definition of Done

This defines the **capable-host** runtime acceptance gate for converted ISIMotor-lineage content in GTR2. It is a checklist/protocol only; no in-game acceptance is claimed until evidence is captured on a capable host.

## Host requirements (blocking gate)

- **Capable host**: native Windows, or Linux with readable Vulkan-capable Wine/DXVK and native `d3dx9_*.dll` as needed. No-hardware Xvfb/software-only Wine is insufficient for GTR2 in-game acceptance.
- **Read-only source corpora**: never modify game installs/corpora. Use `runtime_sandbox.py` / isolated scratch dirs for mutable state.
- **Evidence capture**: save logs, screenshots/xwininfo/OCR where applicable, Config.ini before/after diffs, command lines, commit hash, and timestamps. Store outside repo (TMPDIR or named `../` artifact dir).

## Standard smoke test (minimum per converted item)

Run in an isolated sandbox/profile; record pass/fail/blocker with evidence.

1. **Launch**: GTR2 starts to main menu without crash/hang/error dialog. Capture launcher/log output.
2. **Menu presence**: converted track/car appears in expected menu/category. Screenshot.
3. **Track load**: track loads to track/monitor; no missing-critical-file crash. Capture `.log`/trace.
4. **Car load (if applicable)**: car loads in showroom/pit; no missing model/material crash.
5. **Short session**: start practice/race session; run >=30s or one lap where possible; no CTD, severe visual corruption blocking use, or physics/init failure. Capture screenshots/video/log.
6. **Replay (where applicable)**: save/load short replay if feature is in scope; note replay `small_b`/known gaps separately.
7. **Clean exit**: exit without leftover process corruption; note any warnings.

## Per-sim Definition of Done

A sim/title conversion is **offline-complete** only when all apply; **runtime-accepted** only when capable-host smoke evidence also exists.

- [ ] **Inventory/matrix**: supported title/variant/layout/crypto differences documented.
- [ ] **Offline conversion**: repeatable command/driver; manifest/report produced; dry-run supported where applicable.
- [ ] **Validation green**: `validate_conversion.py`, `validate_materials.py`, `validate_runtime_safety.py` (and sim-specific checks where evidence-backed) pass or have classified, documented non-critical warnings.
- [ ] **Critical refs resolved/classified**: no unresolved critical MAS/material/texture refs; unresolved items classified (format-unknown/missing evidence/unsupported encrypted/conversion bug/runtime blocker) with evidence.
- [ ] **Known limitations documented**: `CAPABILITIES.md`, `FEATURES.md`, `docs/status-handoff.md`, `knowledge/*` updated; no silent guesswork.
- [ ] **Regression coverage**: targeted tests for fixed bugs; quick suite green; normal for shared/risky code.
- [ ] **Runtime smoke evidence**: capable-host smoke test passed for representative track and car (or explicit reason if car/track not in scope). Evidence archived outside repo.
- [ ] **Reproducibility**: command lines, commit hash, source/target paths (redacted as needed), and report artifacts recorded.

## Failure taxonomy

Classify every failure/blocker; do not collapse unknowns into conversion bugs.

| Class | Meaning | Action |
|---|---|---|
| `format-unknown` | Field/format semantics not established | Bounded audit; record negatives; no speculative fix |
| `missing-evidence` | Needs corpus/runtime/spec evidence | Document gap; block claim |
| `unsupported-encrypted` | Key/material not available/decodable | Mark unsupported; never guess keys |
| `conversion-bug` | Our tool produces wrong output given known spec | Fix with regression test |
| `validation-bug` | Validator false positive/negative | Fix with evidence/regression |
| `runtime-blocker` | Requires capable host/manual runtime check | Capture protocol; block acceptance claim |

## Evidence report template

Store as JSON/text outside repo alongside artifacts:

```text
date: YYYY-MM-DD
commit: <hash>
host: native-windows|wine-dxvk (details)
gtr2: version/build
source: <sim/title/variant>
input: <track/car id>
command: <exact command>
offline_validation: pass/fail + report path
runtime_smoke: pass/fail/blocked
evidence: logs/screenshots/config-diff paths
issues: [taxonomy + description]
notes: limitations/non-claims
```

## Current env status

This workspace's current no-hardware Wine/Xvfb environment can run bounded GTR2Config checks but **cannot** provide GTR2 in-game/CUBERealtime acceptance evidence. Runtime acceptance tasks remain blocked until a capable host is available.
