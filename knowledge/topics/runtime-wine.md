# Runtime under Wine

- **Client startup fixed**: `VIDEOMODE=0`. Root cause: index `0x6FCD44`, written
  from the VIDEOMODE config key, was dereferenced unchecked at `0x59D46C` in
  `TvOverlayMan::CreateOverlays`. Re-check Config.ini — dialogs can rewrite it.
- Setup: Wine 11.21, fresh prefix, `mfc100.dll`, registry `Graphics=x11`,
  **persistent** Xvfb (`xvfb-run` unreliable), Mesa llvmpipe.
- `GTR2Dedicated.exe`: full session; consumes converted TRK/AIW; **never** opens
  track `.gtr` archives, even for stock content.
- `GTR2.exe`: starts with a D3D context but the in-game `CUBERealtime` UI is
  blank; Win32 dialogs render correctly. No session entry achieved. Native
  Windows or a Vulkan-capable Wine build is the unblock.
- Complete recipe: `docs/wine-runtime-guide.md`; helpers `tools/ui_probe.cpp`
  and `tools/ui_click_id.cpp`; acceptance via
  `runtime_sandbox.acceptance_report()` / `conversion_status.py --runtime-results`.

To-do: a local 32-bit-loader workaround exists (extract `libc6-i386` into
`/tmp`, `patchelf` Proton8's 32-bit `wine` interpreter). It gets Wine 8 running
but GTR2 still fails on DLL imports; see `docs/wine-runtime-guide.md`.

- **External working stack (read-only reference, 2026-11-28):**
  `../tiw-agent-linux-folder/linux/` documents GTR2 2D+VR running on a
  *different* rig with GE-Proton 11, DXVK and **native MS d3dx9** (builtin
  Wine stubs crash GTR2), plus a reproducible prefix builder. Not reproduced
  here (glibc 2.34, no 32-bit loader, Wine 11.21 without Vulkan) and not
  evidence for acceptance of converted content. See `docs/wine-runtime-guide.md`
  and the full inventory/negative in `topics/external-linux-runtime-notes.md`.

Sources: `runtime_sandbox.py`, `docs/runtime-validation.md`, `docs/wine-runtime-guide.md`.
