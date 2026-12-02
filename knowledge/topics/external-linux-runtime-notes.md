# External Linux GTR2 rig notes

See `docs/runtime-validation.md` for `/home/agentshare/gog2portable` (readable; GOG→portable, no license): Wine 11.17 WoW64 + Xvfb + DXVK + UMU/Proton scratch recipe; reference only. (`../tiw-agent-linux-folder/linux/`)

Reviewed 2026-11-28. 66 MB / 138 files, no licence. These are an **external
agent's operating notes** from a working GTR2 VR/rig PC, not a GTR2 executable
reverse-engineering package. All paths below are relative to
`../tiw-agent-linux-folder/linux/`. Nothing was copied into this repo or any
game install; bundled MSIs, patched DLLs and binaries are **reference only**.

The top-level map is `gtr2-linux.md` (stack diagram, subsystem index, open
items). Subsystem notes: `prefix-wine-gtr2.md`, `prefix-wine-gtr2-next.md`,
`xr-notes.md`, `oxrmc-notes.md`, `controllers.md`,
`controller-calibration.md`, `cc.md`, `cc-sre.md`, `cc-audio-stutter.md`,
`simhub.md`, `simhub-motion.md`, `simhub-shakeit.md`, `dotnet64-proton.md`,
`pimax-hid-protocol.md`, `prefix-src/README.md`. Reproducible helpers:
`prepare-gtr2-prefix.sh`, `share/GTR2 Shared/*.sh`, `share/SimTools/*.sh`,
`wine_vr.reg`, `win-oxr.reg`, `win-vk-reshade.reg`, `dinput8-patched/`,
`sre-patched/`, `wineopexr-patched/`, `old-attempts/`.

## What is actually relevant to reverse engineering

The folder contains **no** GMT/HAT/MTS/f0/RaceGMT/replay file-format findings,
no `GTR2.exe` disassembly, addresses, sigs or structs. A keyword scan over all
text files found only runtime-protocol observations made by tracing the running
game and its plugins. The transferable items are:

1. **GTR2 DirectInput force-feedback protocol** (`controllers.md:168-231`):
   gMotor/GTR2 do **not** send steering as a ConstantForce. They send a
   **zero-magnitude `GUID_Sine` periodic effect** (`DIPERIODIC`), with the signed
   steering force in `DIPERIODIC.lOffset` (observed ±7600, median ~6507, max
   12192), `dwGain=10000`, `dir[0]=-1`, flags
   `DIEP_NORESTART|DIEP_TYPESPECIFICPARAMS` (`0x40000100`). Windows renders it;
   the Linux dead-wheel bug was in `hid-fanatecff.handle_pid_set_periodic()`
   treating any `magnitude==0` periodic as constant (union overlap made level
   0). This is a game-protocol fact from a kernel/DI trace, not a file format.
   Diagnostic pattern: `old-attempts/src/ffb-test/` contains standalone DI8
   probes that prove the runtime independently of the game.

2. **GTR2 command-line arguments used by the CCGEP plugin**
   (`share/GTR2 Shared/launch-*.sh`, `share/SimTools/gtr2-run*.sh`):
   `-ccnovr`, `-ccvr`, `-ccvm-w:<px>`, `-ccvm-h:<px>`, `-ccvm-bless`, `-cccon`,
   `-trace=<n>`, `-cclsr`. They are passed to `GTR2.exe` by the launchers; the
   shared plugin `Plugins/ccgep.dll` is linked by `place-links.sh:53`, so they
   should be treated as **plugin arguments**, not proven native engine options.
   `-ccvm-w/-ccvm-h` are a potentially useful video-mode override if that
   plugin is ever available in our sandbox; no claim that it bypasses the
   blank-UI blocker.

3. **GTR2 telemetry shared memory** (`cc.md:100-104`): CrewChief reads GTR2
   telemetry via **named shared memory** (`GTR2SharedMemoryReader.cs`), which
   requires the reader to share the same wineserver/prefix. Cross-prefix MMF
   bridging is discussed but not implemented. This is runtime state, not the
   `.VCR`/GTTF replay format.

4. **Shared target game data that GTR2 expects** (`place-links.sh:88-110`):
   `GameData/Locations/specialfx.tec`, `GameData/Teams/LENS_FLARE_SUN.dds`,
   and `GTR233_WIPER*` textures are treated as canonical shared assets linked
   into every bench. Relevant to material/shader and dependency work: converted
   trees deployed into a stock GTR2 install can rely on these stock files;
   `specialfx.tec` is the shader/behaviour source for material mapping.

5. **Audio volume mapping** (`gtr2-run.sh:95-129`): CCGEP's
   `overrideMasterVolume` is a linear amplitude read from `Plugins/ccgep.ini`;
   PulseAudio raw volume is cubic, so `raw = 65536 * v^(1/3)`. Game stream is
   found by PulseAudio `application.name = "GTR2"`. CC may need allowing full
   access to GTR2's audio in Wine (CPL override) to control it.

6. **Location deduplication** (`optimize-locations.sh`): track files are
   byte-identical across benches and can be symlinked by SHA256; `HAT_Dedicated`
   is deliberately excluded. Consistent with our verified finding that HATs are
   layout/game specific while most other location assets are shared.

## Techniques worth reusing

- **Single-variable prefix tests overturned a wrong conclusion** (`cc.md`,
  `dotnet64-proton.md`, `prefix-wine-gtr2-next.md`): the same GE-Proton wine
  binary works with a clean `dotnet48` prefix and fails with a hand-assembled
  one. Controlled prefix rebuilds beat speculation about "the Wine build".
- **Cecil IL patching by reflection-field name** (`sre-patched/patch.cs`,
  `build-patch.sh`, `probe.cs`): `Microsoft.Speech` reads the native registry
  handle via `GetField("hkey")`; wine-mono names it `_hkey`, so a null
  `FieldInfo` caused the NRE. The patch injects a fallback and the rebuilt IL
  is verified with `monodis`. A reusable data-flow/reflection technique for
  managed DLLs, unrelated to GTR2 file formats.
- **Live registry queries** (`prepare-gtr2-prefix.sh:233-240`): `wine reg query`
  instead of grepping `system.reg`, which is only flushed on wineserver exit.
- **Wine OpenXR patch** (`wineopexr-patched/wineopenxr-patch.diff`): a 473 KB
  diff touching `wineopenxr/make_openxr`, `openxr.c`, `openxr_thunks.c` for an
  inline-unwrap and binding-alignment fix. Third-party Wine RE, not game RE.
- **Pimax HID protocol** (`pimax-hid-protocol.md`): 64-byte feature reports,
  report IDs `0xF0`/`0x02`/`0x11`, opcodes (`0x0C` init, `0x13` parallel
  projection off, `0x1E` power, `0x0D` keepalive), captured from Monado and
  pimax-utils. A good example of building a protocol model from captures; no
  bearing on ISIMotor formats.

## Explicit negatives (do not re-mine for format RE)

- No `GTR2.exe` address, offset, signature, function name, struct layout or
  disassembly listing appears in any note or script.
- No GMT, RaceGMT, HAT, MTS, f0, column-4, replay `small_b`, FXM or
  `specialfx.tec` field-level semantics are documented.
- `tiw-notes` contains one line: a `rundll32.exe` error when adding a binary to
  a prefix is caused by a non-full patched `dinput8.dll`, and is harmless.
- Most content is rig-specific: kernel 7.0.14, RTX 4090, Pimax 5K XR, Fanatec
  DD1, Heusinkveld pedals, SCN actuators, CrewChief/SimHub/WayVR. It is not
  applicable to our host (glibc 2.34, no 32-bit loader, Wine 11.21 without
  Vulkan) and provides no in-game acceptance evidence for converted content.

## Practical relevance to our backlog

- Runtime validation (§8 of the task list): the prefix builder pattern, native
  d3dx9 requirement and CCGEP argument list are useful **only if** a
  Vulkan-capable GE-Proton becomes usable here.
- Dependency/material work (§2/§5): the `specialfx.tec`, `LENS_FLARE_SUN.dds`
  and wiper shared-asset list corroborates target-side shared resources.
- Test/runtime tooling (§11): CCGEP's cubic volume mapping and the DI8 FFB
  protocol are candidate additions to isolated acceptance fixtures if we ever
  run the client with input/audio.

Sources: all files above, especially `gtr2-linux.md`, `controllers.md`,
`cc.md`, `place-links.sh`, `gtr2-run.sh`; see `knowledge/SOURCES.md` and
`docs/wine-runtime-guide.md` for the project-level summary.
