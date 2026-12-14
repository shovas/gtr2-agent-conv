# $AGENTSHARE inventory (reference material)

**Scope:** read-only reference material under `$AGENTSHARE` (outside this repo). No game data/binaries/code copied into this repo. Re-check licenses before any reuse.

## Contents (verified 2026-12-04; refreshed 2026-12-13)

| Path | What it is | Reuse/licence note |
|---|---|---|
| `ccgep_sample_scripts/` | CCGEP launch sample scripts (Windows `.cmd` + `linux/` shell). Linux: `sim-start*.sh`, `sim-stop*.sh`, `gtr2-run*.sh`, `gtr2-procmon.sh`, `monado-start/stop*.sh`, `wayvr-start/stop.sh`, `motion-com-setup.sh`, `audio-setup.sh`, `logitech-k400-config.sh`, `ccd-masks.sh`, helper dirs (`CrewChiefV4`, `JoyToKey_en`, `SimHub`). `linux/readme`: "inspiration, I used them on X11 Debian based system, pulseaudio for audio." | Reference only; no licence file observed. |
| `gtr2-agent-conv/` | Snapshot/clone of this `rfactortools2gtr2` project (same tool/doc layout; minor local diffs like `__pycache__`, `README.md~`, session file). | Same project lineage; do not treat as authoritative over this repo. |
| `gtr2-agent-tools/` | Separate agent-tools repo for running GTR2 on Windows (launcher/nav/setup/vJoy/analog driving). Has `AGENTS.md`, `CLAUDE.md`, `docs/` (launcher/config, UI nav, driving, crash/compat, telemetry anomalies, etc.), `knowledge/` (own INDEX/SOURCES/SUMMARY/topics), `scripts/`, `Tools/`. README states agent-driven, tested on one Windows 10/Steam machine; license `LICENSE.md` (CC BY-NC 4.0 per repo notes). | Reference only; CC BY-NC 4.0. Useful for runtime/UI-nav/analog-driving ideas, not format conversion. |
| `gtr2-memory-operations-tool-wpf/` | SHO GTR2 Memory Operations Tool (C# WPF, .NET 10). Reads/writes GTR2 process memory via Win32 `OpenProcess`/`ReadProcessMemory`/`WriteProcessMemory`; targets Steam GTR2.EXE hash noted in README; includes `etc/GTR2.CT` Cheat Engine table and solution/project files. | Reference only; see `LICENSE.md` in that folder before reuse. |
| `simwiki-files/` | Local copy of sim/modding reference docs/assets (29 entries): GTR2 manual/server hosting/engineer's handbook/setup guide, ISIMOTOR2 AI guide, RFE manual/tire/weather dev docs, car setup guide PDF/XLS, track-conversion tutorial PDF, 3DSimED help, SHO packs (AI/FFB/weather/HD mirrors/PnG retrofit/Specialfx/SimHub overlays), `srpl-sstr-shaderpacks`, `WetTracks_rFTut.pdf`, etc. | Reference only; mixed third-party content/licences. Do not copy into repo. |
| `gog2portable/` | GOG offline-installer-to-portable ZIP converter (Python). See `knowledge/topics/gog2portable-runtime-reference.md`. | Reference only. |
| `gtr2.1/` | GTR2 decomp/recomp (B2B) repo; runtime/setup reference. See `knowledge/topics/gtr2.1-runtime-reference.md`. | Read-only reference; no game data/binaries copied. |
| `isimotor/` | ISI-related reference collection (refreshed 2026-12-13): `Image Space Inc. F1C Technical Documentation/` (official ISI F1C tech docs as .txt/.html/.doc/.odt/.rtf - CUBE toolchain, shader plugin, vehicles, MAS, cockpits, UI), `Blender-F1Challenge-MTS-Importer/` (local clone of the GPLv3 MTS importer, 2026-12-13), `Blender-GTR2-GMT-Importer/`, `CrewChiefV4/`, `ISI-Documentation-Archive/`, `ISIMOTOR2-AI-GUIDE/`, `Open-rFactor/` (updated 2026-12-11), `rF2SharedMemoryMapPlugin/`, `rFactorSharedMemoryMap/`, `rfactortools/`. | Reference only; mixed licences per sub-project. The F1C tech docs confirm `.mts` is the "mesh tri strip" format produced by ISI's 3DS Max plugins. |
| `gtl/` | GT Legends reference files: `GTL_AI_TEXTBOOK.md`, `GTLReflect.cpp` (102 KB), `HOW_WE_DID_IT.md`. | Reference only; no game data copied. |
| `gtr2/` | Empty directory. | Ignore. |
| `decomp-recomp/` | Decompilation/recompilation corpus and tooling (`decomps/`, `knowledge/`, `meta/`, `n64/`, `tools/`); see `topics/prior-art-decomp-recomp.md`. | Reference only. |
| `programming-vehicles-in-games/` | `wassimulator.com` vehicle-programming reference (added 2026-12-10). | Reference only. |
| `deleteme/` | Scratch discard area. | Ignore. |

## High-value picks for this project

- **CCGEP/runtime orchestration:** `ccgep_sample_scripts/` (especially `linux/`) complements `topics/external-linux-runtime-notes.md` with concrete start/stop sequencing.
- **GTR2 runtime/UI automation reference:** `gtr2-agent-tools/` docs/knowledge (launcher/Documents swap, VIDEOMODE, vJoy, navigator, telemetry anomalies) — useful when debugging runtime acceptance; license restricts reuse.
- **Memory/telemetry reverse engineering:** `gtr2-memory-operations-tool-wpf/` and its Cheat Engine table can help locate live GTR2 structures (but not a file-format spec).
- **Modding/domain docs:** `simwiki-files/` (ISIMOTOR2 AI guide, GTR2 manual/engineer handbook, RFE weather/tire docs, setup guides) — consult before guessing ISI/GTR2 semantics.
- **Official ISI tech docs:** `isimotor/Image Space Inc. F1C Technical Documentation/` (the `.txt` is the easiest to read) - asset pipeline, CUBE texture/material rules, vehicle and MAS layout.
- **Blender importers:** `isimotor/Blender-F1Challenge-MTS-Importer/` and `isimotor/Blender-GTR2-GMT-Importer/` - reference implementations for MTS/GMT semantics (GPLv3; read-only reference).

## Not examined deeply

- PDF/zip contents inside `simwiki-files/` (inventoried by filename only).
- Full source of `gtr2-agent-tools/scripts/Tools` and `gtr2-memory-operations-tool-wpf` code (README/structure only).
- `ccgep_sample_scripts` Windows cmd internals beyond listing.
