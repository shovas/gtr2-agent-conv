# Negative-results index

A searchable index of **rejected hypotheses** so future investigations do not
repeat exhausted work. Each row states what was tested, the decisive evidence,
and the condition that would justify revisiting it. Full experiment logs are in
`docs/open-issues-research.md`; verified facts are in `docs/format-findings.md`.
Fielded simulator/format/subsystem/symptom/hypothesis/technique retrieval is
available in [`negative-results-catalog.json`](negative-results-catalog.json).
This JSON file is a compact navigation catalog; the evidence and detailed
interpretation remain here.

## 1. GMT vertex `f0` exact encoding — unresolved

| Rejected hypothesis | Evidence | Reconsider when |
|---|---|---|
| Name/string hashes (CRC16/32, adler32, MD5 of member or material names) | Hit rates at or below chance; see "f0 vs CRC16 hashes", "f0 vs member filename" in the log | Producer code shows a hash |
| Simple material-name properties (length, prefix, character sums, vowels) | ~3–4%, same as shuffled controls | New implementation evidence |
| Cumulative vertex count of all preceding meshes | 17.5% vs 87.8% for the immediately preceding mesh | Producer code shows a running total |
| **Current mesh's** vertex count (instead of previous) | 6,705 stock GTR2 meshes: top `(vc-current-lo, vc-current-hi)` pair 3.0%; previous-mesh pairs 31.9% on the same sample | Producer trace showing a self-reference |
| Low byte from previous mesh, high byte from current (or vice versa) | 6,155 meshes: top cross pair 5.6% either way vs 39.3% for both bytes from the previous mesh | Producer trace showing a mixed source |
| Index count as an independent source | 65% "match" is explained by `index_count == vertex_count` on 2,006/2,007 affected meshes | Meshes with `ic != vc` show the same pattern |
| Stream3 presence as a deterministic selector | "stream3 → (2,1), else (1,4)" matches 25.8%, worse than constant (2,1) at 52.6% | Another discriminator is found from code |
| Exact halfword/material-index values | Below 25%, not equal to mesh ordinal or material index | Producer/consumer trace |
| Material texture-channel index as f0 predictor | R²=0.002 on 11,522 mesh/channel pairs | Producer/consumer trace |
| Literal u32 constant in GTR2.exe | Only trivial constants (1, 3, 4, 5, 202, -1) appear; no f0-specific table index | Code trace showing a literal lookup |

**Still standing (signals, not decoders):** both meaningful bytes are 1–4 below
the previous mesh's vertex count mod 256 (84.6% train / 82.6% holdout);
dominant pairs `(2,1)` and `(1,4)`; `(1,4)` is ~5–6× more common without
stream3; family-level material association excess ~1.2 bits. Preserving f0 is
sufficient for conversion as long as the word is authored-state data.

## 2. RaceGMT triangle column 4 — unresolved

- Geometric perimeter / max edge / min edge / XZ area of the record's triangle
  (1,206 decodable records): zero exact matches within 1e-5; median absolute
  errors 8.99 / 1.99 / 2.69 / 1.52 and maxima 116.0 / 25.8 / 27.3 / 630.7.
  No simple edge-length or area proxy explains column 4.

| Rejected hypothesis | Evidence | Reconsider when |
|---|---|---|
| Triangle area / edge lengths / y-span | r=+1.000 was collinearity; max errors 1.47 / 2.38 / 3.41 | New structural hypothesis |
| UV area / perimeter / mesh-center distance | r=0.768 / 0.766 / ~0; no exact fit | Same |
| Perpendicular texture-axis projection (`-cos*x + sin*y`) | r=-0.938, stable slope -0.049408 across files, but max error 0.265 and quadratic fit 0.242 | Consumer trace |
| Fixed linear combination of other record floats | max error 0.194 with unstable coefficients | Same |
| Exact equality with any vertex UV coordinate | 0 exact / 0 near matches across all vertices of 48 records | Consumer trace |
| f32 value as constant in Race EXEs | 0/259 distinct column-4 values appear in Race_Steam.exe or RaceDedicatedServer_Steam.exe | Consumer trace |
| `RaceGMT\0` string xref in `Race_Steam.exe` (radare2 `aa`/`axt`, with and without relocs) | string at RVA `0x3bd7e8` (VA `0x7bd7e8`); no xrefs found. The only embedded 4-byte VA occurrence is a misaligned byte sequence in `.text`, and no inline 64-bit magic constant exists | Producer/consumer disassembly from file-I/O imports, or a working runtime trace |
| CRC/hash/name-derived values | below chance | Same |
| Joint linear fit including perpendicular projection, x/y/z, texture U, intercept and per-group intercepts | 48 records: best max error 0.198 (MAE 0.091); per-group intercepts 0.575 | Structurally different producer hypothesis or consumer trace |

All 643/643 meshes convert without this field; it affects neither structural
validity nor byte preservation.

## 3. Replay `small_b` — unresolved

| Rejected hypothesis | Evidence | Reconsider when |
|---|---|---|
| Fixed-point quantization | no quantized structure | Paired telemetry or serializer trace |
| Smoothed steering (linear or filtered) | RMS error 0.0134 vs 0.09-wide signal for all window widths | Same |
| Yaw rate / curvature / v²·curvature | correlations +0.024 / +0.289 / +0.259 | Same |
| Wheel-speed-like u16 channels | all \|r\| < 0.18 | Same |
| Lagged versions of other channels | lag sweep −40…+40 stays below r=0.25 | Same |

## 4. CUBE MTS 4.20 geometry — RESOLVED (2026-12-13)

Superseded: the 4.20 vertex buffer uses the same geometry table as 4.10
(`CUBE_MTS` + 280) with stride-48 vertex records whose first three floats are
positions. `mts_format.cube_scene_to_gtr2_gmt()` converts 200/200 sampled files in
every corpus. The earlier "no positions" conclusion came from reading the descriptor
streams instead of the vertex buffer.

## 4b. CUBE MTS 4.20 geometry (historical entry, now resolved)

- Streams contain unit normals/UV triples with sentinel words (25,605 sampled files).
- No large finite f32 triples; quantized int16 scan found only two short runs
  overlapping the normal stream.
- **Conclusion:** positions require external bone/weight data absent from the MTS.
- **Reconsider when:** bone/skeleton resources are located in related releases,
  exporters, SDKs, or an engine-side skinning consumer is traced.

### CUBE skinning data search (2026-12-13)

Exhausted sources for per-vertex bone indices/weights: the MTS streams
(32-byte tails are zeros/unit basis, 16-byte tails are normals/sentinels, rig
triples index descriptor vertices 0..442 vs 443 entries), the ANM skeletons
(Biped bone names, local transforms <1 unit, no name overlap with MTS
submeshes), `.gen`/`.pm` files (`.pm` is a text physics config), the reference
projects (`open-rFactor`, `rfactortools`, `ac2gtr2`), the ISI documentation
archive and public web searches (no CUBE MTS references). Skinned CUBE positions
cannot be recovered from the available corpus data.

## 5. HAT leaf non-index fields — unresolved

- Leaf triples are decoded and spatially interpreted (see `docs/format-findings.md`).
- Extra fields are **not** triangle height-plane coefficients: all correlations
  with fitted `(a,b,c)` below |r|=0.24 on 2,000 leaves.
- Cached midpoint heights are **not** record-table subdivision vertices: median
  nearest-record distance 0.66 m; only 3-8% of midpoints have a record within
  0.05 m with the cached height (3ANDERSTORP, 3Brno, 250 leaves each).
- A 20-neighbour local quadratic surface fit at the midpoint did not beat the
  endpoint average (Anderstorp mean |error| 0.241 vs 0.000157), so no
  independently fitted terrain value was recovered at that precision.
- **Reconsider when:** terrain-height/collision query code is traced in GTR2/GTL.
- Practical generation uses `generate_hat_skeleton()` with locally faithful
  neighbor triangles; structurally valid but not semantically complete.

## HAT lateral corridor sampling — insufficient alone (2026-11-29)

- HAT records are **not** confined to the AIW racing-line corridor. Using
  segment projection and each waypoint's `wp_perp`/`wp_width`, the median
  `|lateral|/width` is 2.62 (Brno), 1.13 (Anderstorp) and 1.15 (Barcelona),
  with p90 8.10 / 11.54 / 4.09; only 14.8% / 23.1% / 29.2% of sampled records
  fall within one waypoint-width of the line. Median distance to the nearest
  waypoint segment is 21.2 / 7.0 / 7.6 m and p90 66.1 / 66.1 / 26.7 m.
- Long HAT triangles are **not** a shallow-tree artifact: leaf perimeters have
  p90 38.3 / 43.8 / 35.6 m at the modal tree depth (15 / 15 / 14), where 38%,
  65% and 54% of all leaves respectively sit. The tail comes from leaves that
  span distant samples, not from a few early splits.
- **Implication:** adding samples only at `wp_perp * wp_width` cannot reproduce
  the HAT height field or its long-triangle tail; off-line samples would have
  to extend to roughly 4–11× the waypoint width and their heights are not
  available in AIW. Revisit only with lateral terrain data or a producer-side
  tessellation rule.
- **Runtime-safety caveat (external source, 2026-11-29):** the GPLv3 `../ac2gtr2`
  changelog reports that GTR2's HTree explodes in memory in `SpecialFX::Init()`
  on zero-area faces, needle slivers (>50 m span, <10 m wide), >50 m terrain
  triangles and >200 m off-road terrain; it strips them to fix a crash. Corpus
  cross-check: real GTR2 HATs **do** contain 0.4–1.34% needle leaves and edges
  up to 126–150 m, so this is a converter-safety heuristic, not a universal
  engine rule. Do not blindly reproduce the long tail, but do not claim the
  tail is forbidden either. Sources: `knowledge/topics/ac2gtr2.md`,
  `docs/format-findings.md` §0b.

## 6. Runtime / client UI — configuration-specific blockers

**Scope note (2026-12-16):** these rows reject the **specific configurations and
attempts tested**, not Wine as a technology and not every Wine/Proton build.
Earlier Wine/Proton configurations on this host rendered menus, cockpits and
completed laps (`docs/runtime-validation.md`); the later UMU-Proton
pressure-vessel/steamrt4 GDI fault and the pre-existing host Wine 11.21 build
lack of Vulkan are separate configuration facts. A standalone, Vulkan-enabled
Wine build is a new test (`docs/wine-runtime-bootstrap.md`,
`docs/windows-dependency-classification.md`).

| Attempt | Result | Reconsider when |
|---|---|---|
| VRAM gate config sweep, native d3dx9_41, zink/lavapipe, null-deref patch | Client startup solved instead by `VIDEOMODE=0`; earlier attempts did not reach a session | Never as a startup fix — root cause is known |
| XTEST clicks/keys, Win32 `WM_LBUTTONDOWN`, DirectInput polling, vtable breakpoints, `+auto`, `+connect`, `RUNBENCHMARKS`, PLR edits | No session entry; screenshot changes are hover/animation, not navigation | A readable renderer under Wine/Proton (or native Windows as a reference comparison) |
| Dedicated server for geometry acceptance | Never opens track `.gtr` archives, even for stock tracks | Not applicable — harness property |
| UMU-Proton GDI fault explained by prefix corruption (2026-12-12) | Current UMU-Proton+steamrt4 configuration, alternate (`gtr2_gpu_probe/pfx`) and fresh prefixes all fault 144x at `null+0x36E` | A prefix-level or runtime-level fix that removes the faults |
| UMU-Proton GDI fault explained by missing X access (2026-12-12) | `DISPLAY=:79` is set and `/tmp/.X11-unix/X79` is visible inside the container; `winex11` is still never opened (0 mentions in `+module`) | Evidence that the driver is attempted and fails |
| UMU-Proton GDI fault explained by wineserver user-namespace mismatch (2026-12-12) | All Wine processes and the wineserver share one user namespace | New namespace-level evidence |
| UMU-Proton GDI fault explained by `/dev/shm` restrictions (2026-12-12) | `/dev/shm` is a writable 16 GB tmpfs inside the container | New mount evidence |
| nsenter into the pressure-vessel container to debug from inside (2026-12-13) | `nsenter -t <wine pid> -U -m` fails with `cannot open /proc/<pid>/ns/user: Permission denied` (non-dumpable processes); starting the wineserver under gdb outside the container fails because it needs the runtime's glibc 2.38 | A runtime that exposes its namespaces, or a wine build that is dumpable |
| A `winedbg --gdb` stub lets gdb catch the `null+0x36E` fault (2026-12-13) | `umu-run winedbg.exe --gdb notepad.exe` opened no gdb stub port; the fault storm continues, i.e. winedbg itself faults before it can listen | A runtime where winedbg starts cleanly |
| Attaching gdb to a persistent Wine process captures the `null+0x36E` fault (2026-12-13) | Persistent processes (services/winedevice/explorer) are idle in `NtWaitForMultipleObjects` - the faulting threads are short-lived (unique thread id per fault). `services.exe` refuses ptrace (not dumpable). `notepad.exe` exits before it can be attached. | A debugger started as the parent of the faulting process, or a Wine build with faulting-process symbol support |
| A failing syscall explains `c0000022` (2026-12-12) | Full `strace -f` of the probe shows only 13 real EACCES/EPERM results, all benign (build-machine source paths, `/sys/class/dmi` serials, sysrq); no syscall returns EPERM for the Wine object/device creation. A `+server` trace names the operation: `create_device_manager() = ACCESS_DENIED { handle=0000 }` (wineserver refuses to create the `\Device` manager; MountMgr/winebus/nsi then fail with c0000022) | A trace showing the denied syscall or a wineserver-side reason for the denial |
| A uid mismatch between wineserver and Wine processes explains the denial (2026-12-12) | wineserver and Wine processes share uid 1022 (checked via /proc/<pid>/status) | New credential-level evidence |
| Seccomp filtering explains `c0000022` (2026-12-12) | Wine processes inside the container report `Seccomp: 0` / `Seccomp_filters: 0` (no filter installed) | Evidence of an active seccomp policy |
| GE-Proton 11-15 paired with the then-available steamrt4 (2026-12-12) | That build's 32-bit loader resolved host `/lib64/libc.so.6` (exit 53, kernel32 c0000135); lib-path injection did not change it | A properly matched runtime/Proton pair or a standalone build |
| Host Wine 11.21 `~/wine` as the workaround runtime (2026-12-12) | That build has 0 GDI page faults but was compiled without Vulkan (`vulkan_init_once Wine was built without Vulkan support`); wined3d+llvmpipe exited before a trace was written | Any independently built Wine with Vulkan enabled and verified via capability probes — **tested 2026-12-16:** standalone Wine 11.22 + Vulkan passed 15/15 probes and rendered stock session/cockpit; this row rejects only the old Vulkan-disabled build |

**2026-12-16 environment update:** the standalone Wine 11.22 architecture
(`docs/wine-runtime-bootstrap.md`, `wine_runtime_probe.py`) removed the
configuration-specific UMU-Proton GDI fault as a project-wide blocker: 15/15
layers pass and stock client session/cockpit rendering works. Earlier rows in
this section remain valid only for the configurations named; do not quote them
as evidence that Wine generally cannot run GTR2 or that native Windows is
required.

## External Linux rig notes are not GTR2.exe RE (2026-11-28)

`../tiw-agent-linux-folder/linux/` was reviewed in full (all 20 Markdown notes,
scripts, patches and configs). It contains **no** `GTR2.exe` addresses, offsets,
signatures, structs or file-format findings — only runtime/peripheral
observations (DI8 FFB effect shape, CCGEP plugin arguments, Wine prefix/VR
setup, shared target assets). Do not re-mine it for GMT/HAT/f0/column-4/
`small_b` semantics; see `knowledge/topics/external-linux-runtime-notes.md`.

## 7. Other documented negatives

`docs/open-issues-research.md` also contains extensive rejected hypotheses for
GTTF telemetry fields, GSC region masks and opaque GMT masking, embedded physics
fields, encrypted `.svm` setups, and HAT stream-start/framing searches. Consult
it before designing new experiments in those areas.

## 8. Dominant GSC road shader has no safe stock rename — negative (2026-11-30)

| Rejected hypothesis | Evidence | Reconsider when |
|---|---|---|
| Rename `L2BUMPSPECMAPT0MULT1MULT2CUSTOM` to stock `L2BUMPSPECMAPT0` | Converted GSC stage slices are `(0,1)/(1,1)/(2,6)/(0,0)` with L0/L1 names `L0DIFFUSET0`/`L1DIFFUSET0`; dominant stock `L2BUMPSPECMAPT0` materials use stage2 count 5 under the same L0/L1 names (189 materials), not 6 | Producer trace or stage-synthesis evidence maps the six GSC slots |
| Rename it to the slice-compatible cubemap shader `L2BUMPCMAPSPECMAPADDALPHAREFLECTT0` | Exactly 1/623 stock archives has a material with the same stage slices and L0/L1 names; its stage2 textures are base/spec/bump/cube/MATH/MATH, while GSC's are base/detail/racing-line/line-detail/spec/bump | A GTR2 shader with those six slot semantics is identified |
| Any name-only substitution from ac2gtr2 | No published map exists for this label; all stock names with a plausible prefix have incompatible stage counts or semantics | Upstream map or `GFX.GTR` shader definitions become available |

Only explicit stage synthesis could still fix this label, and it would drop or
repurpose three road-detail textures; it is not a conservative conversion.

## 9. Converted-car vehgen global-material rejection (RPMLIGHT1 / WHEEL_STYLE1) — historical; current BMW sample passes (2026-12-28)

Full logs in `docs/format-findings.md` §15 Addenda 10–11, 13. The
converted BMW 320si fails vehgen/tmpvehicle with
`Error loading global material RPMLIGHT1` / `BMW_320SI_WHEEL_STYLE1`
unless those `.cas` instances are bypassed in the sandbox.

| Rejected hypothesis | Evidence | Reconsider when |
|---|---|---|
| Material header words (hdr0 bit16, @120/@124, @132, @136) | Transplanting stock RPMLIGHT1 values into converted records changes nothing (pilot38) | Trace shows a header word consumed as template id |
| Texture gate word / blob layout (gate=2 RPMLIGHT, gate=3 wheel) | Rebuilding all 119 gate>1 records in gate=1 layout (172 B) changes nothing; sequential parse resyncs every record either way | Serializer trace shows gate-dependent reads past the modeled consumption |
| Mesh-record word1 bit29 (`0x20004011` in all converted GMTs, `0x4011` in stock) | Clearing it in 101 mesh records changes nothing (pilot40) | Producer trace shows the bit gating material registration |
| GMT file flags word (`0x20` converted vs `0x0`/`0x4000000` stock) | Setting all 76 GMTs to `0x4000000` changes nothing (pilot42); converted body already passes at `0x20` | — |
| Missing texture members (`STYLE1` only as 00016/00017 variants, `MOTEC_LED_RED` absent, `BMW_320SI_LIGHTS`) | Adding prefixed/plain copies changes nothing (pilot41); audit: only 5 of 32 refs missing | Texture resolve shown to run before registration |
| Material/stage names (rename to a passing name, stage renames to stock) | Tested in earlier pilots (see §15 blocked hypotheses); `WC_TEAM_BODY` rename still rejected | — |
| Stock GMT bytes under BMW member names | Tested earlier: still rejected — registration is archive/scene-context dependent | — |

**2026-12-28 consumer recheck:** the accepted Race07 BMW 320si #2008 + stock
Anderstorp runtime cell-2 trace loaded the converted CAS, reached
`PlayerFile::Restart`, rendered and moved 22.77 m with zero minidumps; it has no
global-material/`vehgen.scn` error and used no `.cas` bypass. This supersedes
the old failure as a current blocker for that converter output. It does not
prove the 2026-12-06 generated-vehgen path or other car families are clear.

**Still unproven:** the instancing template fetch (`[ebx]` vtable `+0x278` →
`[esi+0x58]`, abort at `0x616109` when `0x5fa040` returns null) and the
`0x5e7f60` GMT include-lib mechanism. Do not repeat the rejected pilot variants
above. Reconsider only if a current exact package reproduces the error and a
stock-versus-converted trace can distinguish this context. Current BMW runtime
evidence: `../gtr2-project-archive/runtime-evidence/converted-bmw-anderstorp-20261216/cell2_summary.json` and `cell2_trace.txt`.

## 10. GSC-family track mesh rejects: `encrypted_no_submeshes` (2026-12-15; superseded 2026-12-16 by 0x20004031 magic fix)

**Correction 2026-12-16:** the earlier negative below was caused by an omission
from `gmt_semantic.MAGIC_LO` (`0x4031` / `0x20004031`), not by an undecodable
quality-gate class. Re-running `track_reject_triage.py` after adding that magic
(`../gtr2-project-archive/conversion-reports/coverage/track_reject_triage_20261216.json`)
gave **746 converted_ok / 0 failed** across the 9 sampled families (AMS 60,
Copa 44, GSC 128, Lexus 61, RF1 101, SCE 105, Superleague 81, TC2000 183, Top
Race 183), and targeted AMS Mendig 180 ok / 0 failed. Do not root-cause future
GSC-family mesh failures as a dead end without checking submesh-header magic
coverage first. Historical 2026-12-15 evidence remains archived as
`track_reject_triage_20261215.json` / `..._targeted_20261215.json`.

**Historical (superseded) 2026-12-15 note:** bounded read-only triage sampled
946 members (5 rejects) plus five top AMS/SCE layouts (1,037 members, 45
rejects): all 50 rejected as decrypted GMTs without submesh headers.

## External documentation survey (2026-11-28)

Studio-397 GMT/UVW exporter docs and SimGarage TrkMaker docs were reviewed:
they confirm the 65,535-vertex list limit and four exported UV sets, but give
**no** field-level description of GMT `f0` or RaceGMT column 4. See
`knowledge/SOURCES.md` for URLs. Do not expect these documents to resolve
either field.

## How to use this index

1. Search this file for the field or blocker you are investigating.
2. Read the linked section in `docs/open-issues-research.md` for conditions.
3. Only rerun an experiment if you have materially new evidence — typically
   producer/consumer code, a new corpus, or a changed environment.
4. Add a row here when a hypothesis is decisively rejected; include the
   discriminating measurement, not just "did not work".
5. Add or update the matching record in `negative-results-catalog.json` when
   the result is a reusable investigation. Keep the catalog descriptive and
   link to this file as the evidence source; do not copy full result narratives.

## Strict Delaunay HAT triangulation — negative (2026-11-28)

Real HAT leaves satisfy the empty-circumcircle criterion in only **~27–33%**
of seeded samples across three GTR2 HATs (91/300 Anderstorp, 78/300 Barcelona,
82/300 Brno), vs 2.5% (15/600) for local-random triples from the same samples.
They are Delaunay-like but not Delaunay; a pure Delaunay generator cannot
reproduce them. Reconsider only with evidence that the producer uses the
bisection-node tree recorded in `docs/open-issues-research.md`.


## 11. Converted GSC track 3D frame rendered black in Wine — RESOLVED by skybox normalization (2026-12-16)

Context: after fixing GMT header tables + generating Table A, converted GSC
Velopark loads a valid engine-generated HAT (`48,241/63,713/29,757`,
`validate_hat` clean) and enters/drives a session (telemetry gear 0->1, ~165 m,
0 minidumps; evidence `../gtr2-project-archive/runtime-evidence/converted-velopark-20261216/`).
The 2D HUD/PIT OUT overlay renders, but the 3D world and cockpit silhouette are
black. On the GRID screen the monitor preview shows the pit-lane scene.

| Rejected hypothesis | Evidence | Reconsider when |
|---|---|---|
| Only missing Table A / header pairs caused the failure | v4 package rebuilds real HAT and enters session with telemetry; residual is rendering only | — |
| TRK `View=mainview Clear=False` leaves stale GRID UI visible through the windshield; setting it to `Clear=True` fixes rendering | `Clear=True` clears to black (screenshot only PIT OUT overlay; 14 KB PNG) — does not restore world/cockpit; only removes stale-buffer evidence | Camera/renderer state trace |
| GSC GDB lighting keys (`*RGB`) are ignored by GTR2; renaming to `*Colour` restores lighting | Renamed all ambient/directional/fog keys (also set bright values), added `TestDayDay`/`TestDayStart=9:00` and `NorthDir`; screenshot still black | Shader state or light upload trace |
| TRK `Light=FDirect01 Type=Directional` corrupts light setup | Removed the block in sandbox; still black | In-game light list trace |
| Missing `VeloparkStockCar.ani` or missing light names `STLITE`/`PTLIT01`/`PTLIT02` explain black render | Warnings also occur in non-fatal loads; removing/isolating not yet shown; DXVK/trace show no material errors | Runtime trace showing world render skipped |
| Material disambiguation renames rejected by client | Velopark v4 with 5 group + 15 variant renames reaches session init with no `Material global/local mismatch` error | Per-class isolated runtime fixture |

**Pixel-stats discriminator (review):** stock stage-16 screenshot
(`stock_stage16_drive_success_20261216.png`, 1280x1024) has mean 79.4,
52,731 unique RGB colors, 99.4% non-black pixels; converted Velopark v4
session screenshot has mean 25.4, 11,903 colors, 71.4% pure black pixels
(non-black 28.6%), and with `Clear=True` 99.4% pure black / 697 colors (only
the PIT OUT overlay); the GRID monitor preview screenshot has mean 77.9,
32,601 colors, 93.2% non-black. This confirms the converted session frame is
not merely a dark render but missing the 3D world/cockpit pass.

**Discriminator attempts (3/4 budget used, one variable each):**
- **(a) pixel stats (zero conversion, no runtime):** stock stage-16 frame is
  99.4% non-black / 52,731 colors; converted v4 session is 71.4% pure black /
  11,903 colors; `Clear=True` is 99.4% pure black / 697 colors (only PIT OUT).
  Confirms missing 3D render pass, not merely dark lighting.
- **(b) material-disambiguation renames off (1 runtime attempt):** patched the
  20 v4 renames back to source names in sandbox `VeloparkMesh.gtr` (5 `_nc`
  group renames on `xfinish/xpitin/xpitout/xsector1/xsector2` `ROADA`; 15
  `_v2` variant renames on `pitstand*` `TEAM_*`; v4 archive preserved intact),
  rebuilt HAT cleared, session entered (`PlayerFile::Restart`, engine running,
  0 minidumps) and screenshot remained black: mean 26.16, 12,036 colors, 70.6%
  pure black (v4 control mean 25.38, 11,903 colors, 71.4% pure black) —
  **renames are not the cause**. Evidence archived
  `velopark_renames_off_black_3d.png`.
- **(c) material-flag clearing off (1 conversion + runtime attempt):** rebuilt
  Velopark with `gmt_layout.UNSUPPORTED_MAT_FLAGS=0` into new scratch
  (`velopark_variant_flags_kept`, 117 MB; only `VeloparkMesh.gtr` and
  `VeloparkStock.gtr` differ from v4; flags retained on `SKYBOXI.GMT` `BKA/BKB`
  `0x68940103` and `TEMPSTAND_1.GMT` `TEMPSTAND_FENCE` `0x68940003`). Client
  rejected the track before rendering with
  `vidman.cpp 1354: CUBE error loading TRK file UserData\Log\tmp.TRK:
  Material global/local mismatch.` then `Game::Exit`; 0 minidumps. Thus flag
  clearing is required for load and cannot be the black-frame cause. Variant
  dir removed after recording; report/trace archived
  (`velopark_variant_flags_kept_report.json`, `velopark_flags_kept_trace.txt`).

**Cell 2 narrowing (2026-12-16):** converted Race07 BMW 320si on stock
Anderstorp under the same standalone Wine 11.22/DXVK rendered cockpit normally
(43,677 colors, 97.4% non-black; vs stock 52,731/99.4%) and drove (telemetry
name `BMW 320si E90 2008`, gear 0->1, 22.77 m displacement, max 6.85 m/s, 0
minidumps; unpatched GTR2.exe SHA-256 `0d355d...`). Therefore the black frame is
**converted-track-specific**, not generic Wine or converted-car assets; narrows
remaining N35 hypotheses to track TRK/GMT/material/render state (camera/view,
skybox naming, tier-normalization, converted-GMT render state).

**Zero-attempt offline diffs (2026-12-16, after cell 2):** converted Velopark
TRK differs from stock Anderstorp in View/camera (`Clear=False`, FOV 50.75/40.5
vs 77.75/62.5, Clip 0.5/2000 vs 0.5/1500, rearview 512x64 vs 512x256),
skybox child hierarchy (stock `day/night/sunrise/sunset/sun/moon/dayR/...`
with `day.gmt`; converted `skyboxi.gmt Render=False` -> `CLOUDS` ->
`Sky.gmt`), extra `GroupMethod=Dynamic`/`MaxShadowRange`/`AmbientColor`/
`FogMode` lines, and packaging gaps (`Velopark.tdf` referenced by GDB,
`.ani`/`.grd`/loading images absent; 0 `No pit-spot assigned` warnings in
cell-2 trace). These give diff-backed candidates for the final N35 attempt
(1/4 remaining) without spending runtime yet: skybox naming/hierarchy first,
then View/clip/fog/ambient keys, then missing assets/GDB horizon keys.

**Final (4th) discriminator — skybox hierarchy normalization: SUCCESS
(2026-12-16).** Pre-flight confirmed `Skies_North.gtr` resolves via SearchPath
Shared and cell-2-identical pixel-stats method. A malformed first variant build
(TRK extraction truncation bug, unbalanced braces) crashed pre-render at
`0x45c793` with empty 123-byte HAT and was discarded as a harness bug. The
corrected variant replaced only the GSC `skyboxi Render=False -> CLOUDS -> Sky`
block with the stock GTR2 `skyboxi day/night/sunrise/sunset/sun/moon/dayR/
nightR/sunriseR/sunsetR` hierarchy and added `MASFile=skies_north.gtr`.
Converted Race07 BMW 320si + variant Velopark: session entered, HAT valid
`48241/63713/29757`, telemetry name `BMW 320si E90 2008`, gear 0->1, 17.18 m
displacement (17.24 m path), max 2.73 m/s, 0 minidumps; cockpit/world/sky
rendered **97.4% non-black / 22,405 colors** (mean 64.48) vs v4 control 28.6%
non-black / 11,903 / 25.38. Root cause was the converted track's skybox
hierarchy; permanent converter fix `track_to_gtr2._normalize_track_skybox`
(no-op for stock/no-skybox TRKs) regenerated Velopark v5 with
`skybox_normalization` fired; v5 TRK byte-identical to tested variant, other
files identical to v4. Evidence
`../gtr2-project-archive/runtime-evidence/converted-bmw-velopark-skybox-cell3-20261216/`.
Pit-spot `No pit-spot assigned` reproduced in cell 3 on Velopark (absent in
cell 2 Anderstorp) -> track-dependent; recorded on blocker #5. N35 resolved
2026-12-16 (4/4 valid discriminator budget used; malformed first variant
build was a harness bug, not counted). review post-resolution follow-up:
skybox scope check found GTL/Race07/RaceRoom source TRKs already stock-style
with `Instance=day`, while `track_to_gtr2` normalizes GSC/AMS/RF1/RAR; SCGT
old-schema adapter emits top-level `skyboxi` only (runtime unvalidated).
Velopark pit-spot warning offline root cause: converted PITS byte-identical
to GSC source, source lacks `TeamIndex=51` (34/34 stock) and `PitOrder`/
`NumberSharingPit` (32/34 stock). Converter fix (review):
`track_to_gtr2._normalize_aiw_pit_sentinel()` appends stock-shaped
`TeamIndex=51` record (record-only diff; 3x zero Gar/Scr fields pinned to
34/34 stock shape; idempotent; both AIW call sites); GDB PitOrder/
NumberSharingPit deferred. Velopark regen confirmed `aiw_pit_sentinel` fired
once (`TeamIndex=51` count 1; AIW sha256 `1ee1b9fd...`). Full-lap attempts
cell4/cell4b did not reach `LAP COMPLETE` (harness/path: pit-exit turn; main
wp146 stop); level 7 and pit-in runtime remain open (pit-in own budget;
full-lap attempt 3 separate with changed driver strategy). Evidence
`../gtr2-project-archive/runtime-evidence/velopark-pit-offline-diff-20261216/`,
`velopark-full-lap-attempts-20261216/`.

**review sentinel-only pit-in attempt 1 (2026-12-16):** sandbox AIW
`TeamIndex=51` count 1 (sha256 `1ee1b9fd...`), GDB unchanged (no
`PitOrder`/`NumberSharingPit`), TRK unchanged `e533ea94...`; session loaded
(`PlayerFile::Restart` 1, 0 minidumps, cockpit 97.4% non-black / 22,418
colors) but trace still has 1 `No pit-spot assigned` warning -> success
criteria not met; pre-registered fallback triggered: next single variable is
GDB `PitOrder`/`NumberSharingPit` tested alone (not bundled); pit-in completion
markers not evaluated (entry-level check). Pit-in/sentinel budget 1 attempt
spent; full-lap stays 2/4. Evidence
`../gtr2-project-archive/runtime-evidence/velopark-pit-sentinel-cell5-20261216/`.

**Pit-in attempt 2 — paired GDB PitOrder/NumberSharingPit (review,
2026-12-16):** source-derived paired keys (AIW regular TeamIndex 0..16 ->
17 entries, Vehicles=2; stock parity 32/34 paired, 32/32 co-occur, equal
PitGroup/Vehicles counts 32/32; Velopark regen PitOrder once, 17 entries,
40 added/0 removed GDB lines, other bytes unchanged) on top of sentinel AIW:
session loaded (`PlayerFile::Restart` 1, 0 minidumps, cockpit 97.4% non-black
/ 23,953 colors) but trace still 1 `No pit-spot assigned` -> negative.
Per review config-key synthesis stopped; GDB prototype
intentionally reverted/not shipped (disposition recorded);
next step WS1 debugger breakpoint on `0x403620` assignment, not a third
guessed key. Pit-in budget 2/4 spent; full-lap 2/4. Evidence
`../gtr2-project-archive/runtime-evidence/velopark-pit-order-cell6-20261216/`.

**Pit-spot debugger session (review, 2026-12-16):** bounded breakpoints
at `0x403620` / `0x42a1ea` on Wine 11.22 relocated PE (ASLR delta derived per
run) showed player id 51 PITS record resolves (`PitPos=(12.165,-0.046,
-114.202)`) and `0x4031a0` waypoint array is non-null count **745** (stride
0x140; filter id at +0x130); query filter id **157** has no candidate because
converted Velopark AIW `wp_branchID` max 122 (no 157); static team0 id106
succeeds (`eax=0x08b41654`) while player returns 0 -> warning. Discriminator:
not empty/unbuilt tree, not player-index mismatch; missing companion branch157
waypoint (b). Next fix class = companion sentinel waypoint registration, not
another GDB key. Evidence
`../gtr2-project-archive/runtime-evidence/velopark-pit-debugger-cell8-20261216/`.

**Resolved entry-level by branch-157 waypoint synthesis (review,
2026-12-16):** stock census pinned sentinel waypoint branch = base pitbox
branch+51 (27 files 106->157, 6 files 114->165, 1 special); implementation
`track_to_gtr2._normalize_aiw_sentinel_waypoint` appends cloned stock-shaped
branch157 waypoint at sentinel PitPos (existing blocks byte-identical,
number_waypoints+1, both AIW call sites); Velopark regen sentinel+waypoint
both fired once. Runtime attempt 3 with sentinel+branch157 AIW (`ab6182bd...`),
GDB source (`8efc0222...`), TRK skybox variant (`e533ea94...`): session
loaded (0 minidumps, 97.4% non-black/25,700 colors) and `No pit-spot
assigned` count **0** (was 1 in attempts 1-2). Pit-in completion markers not
evaluated (entry-level check); attempt3 spent, attempt4 reserved.
Evidence `../gtr2-project-archive/runtime-evidence/velopark-pit-branch157-cell10-20261216/`.

**Pit-in attempt 4 (review, 2026-12-16 23:05) — completion
criterion FAIL, budget exhausted:** branch157 AIW `ab6182bd...`, GDB
`8efc0222...`, TRK `e533ea94...`; session loaded (0 minidumps) with trace
0 `No pit-spot assigned` (warning criterion pass), but scratch driver
reached dist=4.92 m at ~6.9 m/s and overshot to stop at (6.60,-143.51),
dist=29.83 m from player PitPos (12.165,-114.202), hold printed 3.05 s.
Pre-registered completion criterion (stop within <=6 m at speed <0.5 m/s
>=3 s) not met; pit-in attempts 4/4 exhausted, no fifth attempt; full-lap
2/4; debugger 2/<=4. Evidence
`../gtr2-project-archive/runtime-evidence/velopark-pit-attempt4-cell11-20261216/`.
Next: full-lap attempt 3 driver change -> §3 reclaim -> §7 pass.

**Full-lap attempt 3 (review pre-registered, 2026-12-16 23:35) — FAIL:**
AI-control toggle key `i` strategy on branch157 AIW `ab6182bd...`, GDB
`8efc0222...`, TRK `e533ea94...`: session loaded (`PlayerFile::Restart` 1,
0 minidumps, 0 `No pit-spot assigned`, name `BMW 320si E90 2008`, rendered),
`send_key=True`, but 441 telemetry rows over 240 s show lap 0->0, gear 0,
rpm ~1857, speed 0.00, fixed pos (38.5,237.9), max speed 0.0 -> no lap
counter increment. Full-lap budget 3/4 spent; attempt 4 reserved for a
distinct strategy (grid-start/race-weekend AI or retuned scripted path);
pit-in closed 4/4; debugger 2/<=4. Evidence
`../gtr2-project-archive/runtime-evidence/velopark-fulllap-attempt3-cell12-20261216/`.

## 12. Vacuous track-package validation — synthesized empty TRKs (2026-12-17)

| Rejected hypothesis | Evidence | Reconsider when |
|---|---|---|
| "Audit reports 0 problems / written counts match disk" proves a complete playable converted track | `track_package_report.audit_package` counted missing references but treated TRKs with zero `MeshFile` scene references as clean; archived reports show 24/24 old-failed SCE packages and 35/36 old-failed AMS packages had 0 `trk_mesh_refs` because source `Locations` has only 0 `.scn`/0 `.trk` across 70 SCE layouts and 2 `.scn` (Caruaru)/0 `.trk` across 151 AMS layouts. Converter synthesized minimal SCN/TRK placeholders; archives convert but no scene instances reference geometry. **Correction 2026-12-17:** scenes were not absent from the source — `GSC.exe` embeds **70 `.scn`** resources matching all 70 SCE layouts and `AMS.exe` embeds **171 `.scn`** resources matching 121/122 AIW-bearing AMS layouts (Caruaru is loose); `source_vfs.load_embedded_track_scenes`/`embedded_location_archive_for_name` decode them (plus SCE embedded `ReizaCommon/AdPackStockcar.MAS`) and `track_to_gtr2.build` now uses embedded scenes/shared archives when loose `.scn` is absent. Representative SCE `Ortona/Ortona1` build+audit is scene-complete/audit-clean: 1 TRK / 9 MAS refs / 668 mesh refs / 0 missing MAS/meshes/scene problems, 0 GDB/AIW/material problems, skybox normalized (`sce_ortonai_embedded_scene_20261217.json`); representative AMS `Ortona/Ortona1` (embedded AMS.exe scene + loose ReizaCommon archives, jobs=4, 64.8 s) is likewise audit-clean: 1 TRK / 8 MAS refs / 677 mesh refs / 0 missing MAS/meshes/scene/GDB/AIW/material problems (`ams_ortonai_embedded_scene_20261217.json`). Bounded review regen set (`sce_ams_embedded_scene_regen_set_20261217.json`): SCE `Salvador/SalvadorStockCar` 1 TRK / 8 MAS refs / 895 mesh refs (jobs=4, 96.5 s); AMS `Brasilia/Brasilia` 1 TRK / 9 MAS refs / 1,036 mesh refs (129.9 s, exact non-FT scene); AMS `Caruaru/Caruaru` loose-scene control 1 TRK / 9 MAS refs / 665 mesh refs (`scn_source=Caruaru.scn`); all 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized. Staged full-regeneration batch 1 (`reiza_track_regen_batch1_ortonai_brasilia_20261217.json`): SCE `Ortona/Ortona1-4` 668/667/664/639 mesh refs (before baseline 0; Ortona1 75.8 s, Ortona2-4 4.4-6.9 s via shared location content) + AMS `Brasilia/Brasilia` 1,036 mesh refs (98.1 s) + `BrasiliaAlt` 1,049 mesh refs (10.4 s content reuse), all 6 clean (aggregate after 4,723 mesh refs vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized). Staged regen batch 2 (`reiza_track_regen_batch2_granjaviana_20261217.json`): SCE Granja1-6 822/812/818/826/832/828 mesh refs (142.1 s first, 7.0-7.8 s reuse) + AMS Granja1-6 817/811/817/825/827/823 mesh refs (88.3 s first, 6.0-6.9 s reuse), all 12 clean (aggregate after 9,858 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized). Staged regen batch 3 (`reiza_track_regen_batch3_velocitta_goiania_20261217.json`): SCE VeloCitta/VeloCittaCD/VeloCittaTD 926/916/934 mesh refs (95.3 s first, 5.6-6.3 s reuse) + AMS Goiania/GoianiaOuter/GoianiaST/GoianiaShort 825/811/798/789 mesh refs (80.2 s first, 5.2-9.7 s reuse), all 7 clean (aggregate after 5,999 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized). Staged regen batch 4 (`reiza_track_regen_batch4_londrina_tykki_20261217.json`): SCE Londrina1/2 + LondrinaKart1-3 879/879/758/768/746 mesh refs (190.2 s first, 12.1-18.9 s reuse) + AMS Tykki1-4 719/706/736/791 mesh refs (78.6 s first, 9.1-9.3 s reuse), all 9 clean (aggregate after 6,982 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized). Staged regen batch 5 (`reiza_track_regen_batch5_spielberghistoric_foz_20261217.json`): SCE SpielbergHist/SpielbergVintage 1,064/1,061 mesh refs (122.3 s first, 9.0 s reuse) + AMS Foz/FozDrift 433/406 mesh refs (74.0 s first, 4.5 s reuse), all 4 clean (aggregate after 2,964 vs before baseline 0). Staged regen batch 6 (`reiza_track_regen_batch6_velopark_speedland_20261217.json`): SCE Velopark/Velopark2 1,146/1,145 mesh refs (95.4 s first, 9.2 s reuse, `Velopark1.scn` mapping) + AMS Speedland1-4 791/804/723/772 mesh refs (53.1 s first, 6.9-7.1 s reuse), all 6 clean (aggregate after 5,381 vs before baseline 0). Staged regen batch 7 (`reiza_track_regen_batch7_interlagos_20261217.json`): SCE Interlagos1/2/GP/Kart1-3 1,495/1,484/1,482/1,464/1,454/1,453 mesh refs (141.3 s first, 9.6-17.4 s reuse) + AMS Interlagos2015 Interlagos/17SC/GP/GP17/Kart1-3/SC 1,226/1,232/1,317/1,313/1,184/1,174/1,174/1,233 mesh refs (203.6 s first, 11.8-27.3 s reuse; non-exact `Interlagos15*.scn` mappings), all 14 clean (aggregate after 18,685 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized). Staged regen batch 8 (`reiza_track_regen_batch8_curitiba_hockenheim_20261217.json`): SCE Curitiba1/2/Alt 1,276/1,276/1,094 mesh refs (94.8 s first, 6.7-7.3 s reuse) + AMS Hockenheim/GP/GP17/Nat/RX/ShortA/ShortB 1,416/1,419/1,419/1,359/710/1,260/1,258 mesh refs (203.6 s first, 12.8-23.3 s reuse; source no-AIW `incomplete_no_aiw` layouts, 0 AIW files, outside 122 AIW-bearing denominator), all 10 clean (aggregate after 12,487 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 32/70, AMS 32/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 9 (`reiza_track_regen_batch9_kansai_20261217.json`): SCE Kansai/KansaiEast 1,807/1,193 mesh refs (160.4 s first, 15.9 s reuse) + AMS Kansai/Classic/Drift/East/GP/GP17/ST/West 1,924/1,912/1,318/1,295/1,926/1,926/1,310/1,521 mesh refs (195.5 s first, 12.3-21.3 s reuse; all AIW-bearing), all 10 clean (aggregate after 16,132 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 34/70, AMS 40/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 10 (`reiza_track_regen_batch10_buenosaires_20261217.json`): SCE BuenosAires/12/15/8 1,803/1,807/1,825/1,750 mesh refs (126.9 s first, 14.0-14.6 s reuse) + AMS BuenosAires/12/15/7/8/9 1,719/1,724/1,743/1,679/1,666/1,689 mesh refs (99.7 s first, 8.0-14.3 s reuse; all AIW-bearing), all 10 clean (aggregate after 17,405 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 38/70, AMS 46/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 11 (`reiza_track_regen_batch11_floripa_20261217.json`): SCE Floripa/FloripaKart1-4 1,273/958/958/958/958 mesh refs (115.3 s first, 7.4-14.2 s reuse) + AMS Floripa/FloripaKart1-4 1,394/973/973/973/973 mesh refs (131.6 s first, 8.8-15.8 s reuse; all AIW-bearing), all 10 clean (aggregate after 10,391 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 43/70, AMS 51/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 12 (`reiza_track_regen_batch12_jacarepagua_20261217.json`): SCE Jacarepagua1/2/2005/Oval 1,186/1,197/1,271/1,168 mesh refs (103.6 s first, 7.8-10.5 s reuse) + AMS Jacarepagua1/2/2005/Drift/Oval 1,146/1,202/1,273/1,229/1,042 mesh refs (96.2 s first, 8.5-14.0 s reuse; all AIW-bearing), all 9 clean (aggregate after 10,714 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 47/70, AMS 56/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 13 (`reiza_track_regen_batch13_spielberg_20261217.json`): SCE Spielberg/SpielbergShort 1,855/1,762 mesh refs (120.8 s first, 12.4 s reuse) + AMS Spielberg/GP/GP17/ST/Short 1,807/1,844/1,865/1,782/1,774 mesh refs (108.1 s first, 8.9-15.2 s reuse; all AIW-bearing), all 7 clean (aggregate after 12,689 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 49/70, AMS 61/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 14 (`reiza_track_regen_batch14_interlagoshistoric_20261217.json`): SCE Interlagos76/Outer/SC80 1,626/1,295/1,409 mesh refs (167.6 s first, 11.7-12.0 s reuse) + AMS Interlagos76/Outer/SC80 1,633/1,319/1,430 mesh refs (134.5 s first, 9.5-10.1 s reuse; all AIW-bearing; non-exact `Interlagossc80.scn` mapping), all 6 clean (aggregate after 8,712 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 52/70, AMS 64/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 15 (`reiza_track_regen_batch15_brasilia_londrina_20261217.json`): SCE Brasilia/Brasilia2/BrasiliaAlt 1,425/1,429/1,414 mesh refs (91.8 s first, 6.2-6.3 s reuse) + AMS Londrina1/2/Kart1-3 926/927/769/779/757 mesh refs (141.6 s first, 14.6-15.3 s reuse; all AIW-bearing), all 8 clean (aggregate after 8,426 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 55/70, AMS 69/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 16 (`reiza_track_regen_batch16_ribeirao_virginia_20261217.json`): SCE Ribeirao2012/RibeiraoStockCar 1,106/1,069 mesh refs (101.7 s first, 12.8 s reuse) + AMS Virginia/GrandCourse/North/Patriot/South 1,574/1,596/1,498/1,140/1,251 mesh refs (158.3 s first, 23.1-23.3 s reuse; all AIW-bearing), all 7 clean (aggregate after 9,234 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 57/70, AMS 74/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 17 (`reiza_track_regen_batch17_taruma_mendig_20261217.json`): SCE Taruma 660 mesh refs (105.7 s) + AMS Mendig1/3/4/Drift/ST 2,365/2,717/2,808/2,272/2,227 mesh refs (204.0 s first, 30.0-33.2 s reuse; all AIW-bearing; non-exact `Mendigst.scn` mapping), all 6 clean (aggregate after 13,049 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 58/70, AMS 79/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 18 (`reiza_track_regen_batch18_montreal_modern_20261217.json`): SCE Montreal 1,266 mesh refs (94.5 s; non-exact `montreal1988.scn` mapping) + AMS MontrealModern Montreal/GP/GP17/ST 1,454/1,457/1,457/1,466 mesh refs (82.2 s first, 6.3 s reuse; all AIW-bearing), all 5 clean (aggregate after 7,100 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 59/70, AMS 83/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 19 (`reiza_track_regen_batch19_santacruz_velocitta_20261217.json`): SCE SantaCruz 967 mesh refs (85.7 s) + AMS VeloCitta/VeloCittaCD/VeloCittaTD 933/926/941 mesh refs (88.9 s first, 5.6-8.8 s reuse; all AIW-bearing), all 4 clean (aggregate after 3,767 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 60/70, AMS 86/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 20 (`reiza_track_regen_batch20_campogrande_curitiba_20261217.json`): SCE CampoGrande 1,029 mesh refs (83.4 s) + AMS Curitiba1/Alt/ST 1,176/1,171/1,177 mesh refs (67.6 s first, 6.2-8.5 s reuse; all AIW-bearing), all 4 clean (aggregate after 4,553 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 61/70, AMS 89/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 21 (`reiza_track_regen_batch21_montrealmodern_ortona_20261217.json`): SCE MontrealModern/Montreal 1,415 mesh refs (88.9 s) + AMS Ortona2/3/4 676/673/648 mesh refs (52.4 s first, 3.9-6.7 s reuse; all AIW-bearing), all 4 clean (aggregate after 3,412 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 62/70, AMS 92/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 22 (`reiza_track_regen_batch22_bologna_velopark_20261217.json`): SCE BolognaHistoric 1,551 mesh refs (112.1 s) + AMS Velopark/Velopark2/VeloparkST 1,009/1,015/1,018 mesh refs (111.9 s first, 5.9-13.1 s reuse; all AIW-bearing; non-exact `Velopark1.scn` mapping), all 4 clean (aggregate after 4,593 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 63/70, AMS 95/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 23 (`reiza_track_regen_batch23_caruaru_buskerud_20261217.json`): SCE Caruaru 835 mesh refs (75.6 s) + AMS Buskerud1/2/Ice1 714/840/472 mesh refs (91.0 s first, 8.5-9.3 s reuse; all AIW-bearing), all 4 clean (aggregate after 2,861 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 64/70, AMS 98/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 24 (`reiza_track_regen_batch24_cascavel_20261217.json`): SCE Cascavel 853 mesh refs (146.4 s) + AMS Cascavel/CascavelST 914/920 mesh refs (92.8 s first, 6.7 s reuse; all AIW-bearing), all 3 clean (aggregate after 2,687 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 65/70, AMS 100/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 25 (`reiza_track_regen_batch25_cordoba_20261217.json`): SCE Cordoba 835 mesh refs (88.5 s) + AMS Cordoba/CordobaST 696/702 mesh refs (98.4 s first, 5.6 s reuse; all AIW-bearing), all 3 clean (aggregate after 2,233 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 66/70, AMS 102/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 26 (`reiza_track_regen_batch26_guapore_20261217.json`): SCE Guapore 1,040 mesh refs (96.1 s) + AMS Guapore/GuaporeST 965/971 mesh refs (104.1 s first, 6.5 s reuse; all AIW-bearing), all 3 clean (aggregate after 2,976 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 67/70, AMS 104/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 27 (`reiza_track_regen_batch27_goiania_spielberghistoric_20261217.json`): SCE Goiania 876 mesh refs (81.1 s) + AMS SpielbergHist/Vintage 1,082/1,079 mesh refs (104.7 s first, 12.6 s reuse; all AIW-bearing; non-exact `spielberghist.scn`/`spielbergvint.scn` mappings), all 3 clean (aggregate after 3,037 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 68/70, AMS 106/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 28 (`reiza_track_regen_batch28_jacarepaguahistoric_20261217.json`): SCE JacarepaguaHistoric/Jacarepagua 1,140 mesh refs (84.0 s) + AMS JacarepaguaHistoric/Jacarepagua 1,187 mesh refs (106.3 s; all AIW-bearing; non-exact `JacarepaguaHist.scn` mapping), both clean (aggregate after 2,327 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 69/70, AMS 107/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 29 (`reiza_track_regen_batch29_johannesburghistoric_20261217.json`): SCE JohannesburgHistoric/JohannesburgHistoric 1,302 mesh refs (182.0 s) + AMS JohannesburgHistoric/JohannesburgHistoric 1,174 mesh refs (171.2 s; both AIW-bearing; non-exact `JohannesburgHist.scn` mapping), both clean (aggregate after 2,476 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress **SCE 70/70 COMPLETE** (full scene-complete regen/audit) and AMS 108/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 30 (`reiza_track_regen_batch30_curvelo_ibarra_20261217.json`): AMS Curvelo/CurveloB 1,076/1,070 mesh refs + Ibarra/IbarraB 994/1,024 mesh refs (77.8 s / 76.1 s first, 9.9 s / 9.6 s reuse; all AIW-bearing), all 4 clean (aggregate after 4,164 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 70/70 COMPLETE, AMS 112/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 31 (`reiza_track_regen_batch31_salvador_taruma_20261217.json`): AMS Salvador/SalvadorST 803/816 mesh refs + Taruma/TarumaC 666/673 mesh refs (109.2 s / 65.8 s first, 10.2 s / 4.7 s reuse; all AIW-bearing), all 4 clean (aggregate after 2,958 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 70/70 COMPLETE, AMS 116/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Staged regen batch 32 (`reiza_track_regen_batch32_ribeirao_campogrande_20261217.json`): AMS ribeirao/Ribeirao/Ribeirao2012 939/971 mesh refs + CampoGrande 787 mesh refs (108.8 s / 100.0 s first, 10.6 s reuse; all AIW-bearing), all 3 clean (aggregate after 2,697 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); progress SCE 70/70 COMPLETE, AMS 119/122 AIW-bearing (+7 non-AIW Hockenheim packages clean). Final staged regen batch 33 (`reiza_track_regen_batch33_ascurra_montreal_santacruz_20261217.json`): AMS Ascurra 481 mesh refs (78.2 s) + Montreal 1,332 mesh refs (89.1 s; non-exact `montreal1988.scn` mapping) + SantaCruz 780 mesh refs (55.0 s; all AIW-bearing), all 3 clean (aggregate after 2,593 vs before baseline 0; 0 missing MAS/meshes/scene/GDB/AIW/material problems, skybox normalized); **SCE 70/70 and AMS 122/122 AIW-bearing layouts are now regenerated/audited clean** (129 AMS packages incl. 7 non-AIW Hockenheim; 21 remaining source no-AIW layouts tracked separately). Post-completion reconciliation (`reiza_track_regen_reconciliation_20261217.json`): 33 batch reports + 3 representative reports = 199 unique clean packages (SCE 70/70, 80,442 mesh refs; AMS 129 = 122/122 AIW-bearing/141,219 refs + 7 non-AIW Hockenheim/8,841 refs; combined 230,502 mesh refs, 0 problems); old-failed reports (SCE 24/24, AMS 36/36) are historical/structural-only and fully covered/superseded for scene completeness; AMS 28 source no-AIW layout dirs = 12 offline clean (7 Hockenheim + batch34 5 layouts `clean_no_aiw_source`, 6,142 mesh refs, non-raceable) + 16 remaining enumerated in report, tracked separately (`reiza_track_regen_batch34_source_no_aiw_adelaide_brandshatch_20261217.json`). Old pre-fix archived SCE/AMS packages remain historical/structural-only. Old pre-fix archived SCE/AMS packages remain empty/synthesized TRKs (structural/archive only) until regenerated; full-corpus regeneration and runtime acceptance remain pending. | Guard added: any TRK with zero `MeshFile` references is now a `trk_scene_problems` problem propagated through audit/harness/install-tree/rar/scgt summaries. Reconsider SCE/AMS scene/playability claims only after regenerating/auditing all layouts with embedded scenes and runtime validation; archive/GMT conversion alone remains structural only. |

## 13. Playability Phase 0 forensic audit — cell4b wall hypothesis refuted, controller deadlock + telemetry map artifact (2026-12-18, 2026-12-17)

| Rejected/revised hypothesis | Evidence | Reconsider when |
|---|---|---|
| Velopark cell4b stop at `(123,-278.5)` near main wp146 was a physical wall/barrier hit on converted track | Stop point maps to main wp146 `(120.12,-275.43)` lateral `-3.43 m` within right width `5.1 m` (on-track/rumble, aligned with local tangent); across all 242 TRK `CollTarget=True` GMTs in 7 archives (0 missing), only smooth `ROAD22` (d<=0.24 m, near-triangle y-spans 0.03-0.08 m), `RMBL01` rumble (d<=0.77 m, y-spans 0.04-0.10 m), and `GRASS12` (d<=1.87 m, y-spans 0.03-0.34 m) are within 8 m; nearest wall `TWALL01/TWALL02` is 13.66 m away; rebuilt HAT `48,241/63,713/29,757` and HAT_Dedicated `20,000/23,615/2,977` validate clean, terrain heights ~1.90-2.02 m across wp140-150 (flat/smooth). **Reproduced actual cause:** at the stop, current controller computes lookahead 8.34 m -> target `(130.84,-274.01)` -> heading error `-24.8 deg` -> `cmd=-0.99`; `gtr2_drive_linux.py:578-582` unconditionally forces `thr=0.0` and `clu>=0.5` when `|cmd|>0.5`; at speed~0 steering cannot reduce heading error, so the car is permanently deadlocked (logged `cmd=-1.00`, `thr=0.00`, `clutch=1.00`; 3 UNSTICK reversals return to same pose). Driver pursuit/duty/shift logic has no hunks in `git diff d208dad..HEAD -- gtr2_drive_linux.py` (changes confined to Telem scan, X11/PLR key handling, scratch paths, exit handling), so the failure is a controller robustness bug exposed by running wide (lat -2.77 to -3.43 m on wp132-146), not proof converted Velopark geometry is broken. Evidence `../gtr2-project-archive/runtime-evidence/playability-forensic-20261217/forensic_report.json`. | Reconsider only with new evidence of geometry/curb physics interaction; do not spend converted full-lap attempt 4 on a wall fix. Phase 2 controller fix (do not cut throttle at saturated steering/standstill; bounded recovery/lookahead/lateral logic) requires focused offline synthetic tests and Phase 1 control baseline first. |
| Cell4 post-112 s runaway telemetry (speed climbing to >200 m/s, frozen/drifting position, wild yaw) was a track/physics/collision event | `cell4_drive.out` keeps consistent pit telemetry through t=100.6 then speed jumps 6.84 -> 27.28 -> 45.97 -> >200 m/s while position stays near `(2.5,-430)` then drifts negative thousands, rpm pinned ~1862, yaw jumps every sample; driver feeds corrupted speed into shifts. `Telem.__init__` (`gtr2_drive_linux.py:12-35`) caches one 40960-byte map base and `read()` (`36-45`) preads fixed base with no mapping identity/revalidation or sanity bounds; cell4 base `0x7190000` vs cell4b `0x7990000`. Classified as cached/stale telemetry-map artifact, not physics failure. | E1 must validate/re-resolve telemetry mapping (vehicle/track strings, finite bounds, mapping still mapped) and abort/classify on divergence; treat cell4 physics diverging only after telemetry validity is ensured. |
| Attempt 3 "AI control failed/does not drive" was an AI/physics result | Current sandbox PLR line 47 `No AI Control="1"` ("AI never has control over car (except autopit)") forbids AI control in single-player; `Allow AI Control="1"` line 510 is under `[Multiplayer Options]`. `run_ai_control_cell12.py` sent key `i` via `nav.send_key` (binding line 665 `Control - Toggle AI Control="(0, 23)"`, DIK 23 -> X keycode 31 correct), but 441 rows/240 s stayed lap0/gear0/rpm~1857/speed0 fixed pos, and `gtr2_x11_nav.send_key` holds only 0.05 s vs docs' >=0.3-0.4 s toggle hold. Primary blocker PLR gate; secondary unverified short-tap input. | Resolve in E2 with scratch PLR copy `No AI Control="0"` (pristine backup) + verified >=0.3 s toggle hold and observable state change; do not conclude AI cannot drive from attempt 3. |
| `../gtr2-project-archive/runtime-evidence/configs/gtr2_full_sandbox/.../Shovas.PLR` is the Dec-05 successful driving PLR | That archived PLR is the **stock reference** profile: `Track File=Magny-Cours\3Magny.trk`, `AI Database File=Hockenheim\SHHockenheim.AIW` (layout mismatch), Lister Storm vehicle, `Basic Controls=2`, `Shift Mode=3`, `Auto Clutch=1`, `Mouse Steering=0`, `Mouse Throttle=0`, `No AI Control=1`. Documented historical successful driving preset (`docs/status-handoff.md:52,105-108,860`; `docs/gtr2-runtime-setup.md:365-430`) is `Basic Controls=1`, `Shift Mode=0`, `Auto Clutch=0`, `Mouse Steering=1`, `Mouse Throttle=1`, `No AI Control=0`. No preserved copy of that preset was found; current sandbox PLR matches mouse/shift fields but drifts `Basic Controls=1->2` and `No AI Control=0->1`. | E1 reconstructs a fresh scratch PLR from the documented preset values (leave reference/archive untouched) and records sanitized diff/hash; verify bindings and control response live. |

**Harness hardening follow-up (2026-12-18, 2026-12-18 Phase 1a + 2026-12-18 corrections):**
the two reproduced latent harness defects above are now fixed and
offline-tested in `gtr2_drive_linux.py`/`gtr2_x11_nav.py`
(`tests/test_runtime_harness.py`): low-speed saturated-steering escape keeps
modest throttle/controlled clutch slip while preserving high-speed
throttle/clutch cut; progress-aware unstick aborts
`no_progress_after_unstick` and an explicit `unstick_limit_exhausted`
structured `FAILURE` after 3 recoveries; `Telem` resolves/revalidates mapping
identity (keyword-tie ambiguous rejected unless `expected_name` disambiguates),
rejects cell4-style runaway/frozen telemetry via rolling-window cadence-aware
checks (**frozen detection cadence-verified at ~20 Hz wall reads over ~0.1 s
snapshots only after the 2026-12-18 rolling-window fix**; stationary stops and
archived E1 CSV replay pass), and setup/pre-loop telemetry failures emit
structured `FAILURE` with input/log cleanup; PLR scratch builder/validator
(`expected_sha256` supported) and default `send_key` long hold (`0.35 s`)
added; unverified converted-GTL `drive_pilotfix1` lap claim corrected in
`docs/runtime-acceptance-plan.md`/`docs/format-findings.md`. No runtime
attempts spent in the 2026-12-18 offline WU; hardened E1 regression attempt 2
failed only on a pre-fix validator false positive (archived), so retry
attempt 3/<=4 is gated on quick green with exact archived E1 PLR.

**E2 AI-control toggle bounded negative (2026-12-18, 2026-12-18 §4):** on exact E1
PLR (`c4ecbbc9...`, `No AI Control=0`), stock Ferrari 360 + stock Anderstorp
practice, under standalone Wine 11.22+DXVK, two bounded verification attempts
(0.35 s client-child focus; 0.50 s after top-level focus fix `ebc3d7b`)
logged `toggle_sent=True`/keycode31/focus with **zero driver throttle/brake/
steer/shift input after toggle**, 90 s each: static gear0/rpm~1926/speed0,
position unchanged, no motion/lap change, 0 minidumps, 0 trace
error/warning/fail lines (174 non-error setup `.HDC/.HED` lookups); telemetry
valid throughout. Bounded conclusion: **AI control not engaged under these
conditions**, not "AI cannot drive"; follow-ups are race/weekend session with
AI opponents/grid or verifying toggle action state via HUD/trace/Controls.
Evidence `../gtr2-project-archive/runtime-evidence/playability-e2-ai-control-20261218/`.

**E4 positive control follow-up (2026-12-18, 2026-12-18):** after E2's bounded AI
negative, the authorized separate E4 cell (converted Race07 BMW 320si on stock
Anderstorp, exact E1 PLR + 2-line Vehicle change, hardened driver `a116503`)
PASSED full-lap control on attempt 1/<=2 (`LAP COMPLETE 0->1` t=277.7 s, path
4,179.9 m, telemetry valid, 0 minidumps, 0 blocking trace errors, nonblack
97.1–97.8%, source-fidelity ratios verified). This does not alter the E2 AI
negative or prove converted-track/E5 Velopark playability (reserved attempt 4
remains gated) and is not native-Windows evidence. Evidence
`../gtr2-project-archive/runtime-evidence/playability-e4-converted-bmw-stock-anderstorp-20261218/attempt1_pass/`.

**E5 Velopark offline readiness residual (2026-12-18, 2026-12-18 §3, no runtime):**
sandbox Velopark package audit clean (1,392 mesh refs, AIW sentinel+branch157,
0 dangling ptrs, GDB clean, material 0, textures 35/35, skybox normalized), but
`HAT_Dedicated/VeloparkStockCar.hat` leaf safety reports 1,104/20,000
degenerate leaves (structurally valid counts 20,000/23,615/2,977; needle
0.00095; max edge 140 m) whereas runtime rebuilt `UserData/Log/HAT` HAT
(48,241/63,713/29,757) has 0 degenerate leaves (needle 0.00120, max edge
76.4 m) and was valid/active in cell3/attempt3. Do not assume HAT_Dedicated
leaf safety is benign without confirming which HAT runtime uses or
regenerating offline; E5 reserved converted attempt 4 remains not launched/
gated. Evidence
`../gtr2-project-archive/runtime-evidence/playability-e5-velopark-offline-readiness-20261218/`.

**E5 Velopark offline readiness STOP decision (2026-12-18, 2026-12-18):** strict
offline audit found package clean except HAT_Dedicated leaf safety
1,104/20,000 degenerate leaves vs stock HATs 0 and clean runtime rebuilt
UserData/Log/HAT 0/48,241; active HAT path uncertain. Per 2026-12-18, stopped before
launch, kept reserved converted attempt 4 unspent, did not edit package/assets;
proposed E5 PLR (exact 3-line diff from E4 PLR, sha `ecfe3a6a...`, validation
OK) and draft pre-registration archived. Await user decision +
offline HAT resolution before E5 launch.

**E5 converted BMW + Velopark attempt 4/4 FAIL (2026-12-18, 2026-12-18):** single
authorized launch consumed the sole reserved converted full-lap attempt 4/4
(now **4/4 spent, 0 remaining; no retry**). Preflight closure clean (package/
BMW hashes unchanged; client HAT archived/removed and rebuilt fresh identical
clean sha `ed0e5f21...`; exact 3-line PLR `ecfe3a6a...`, original restored;
driver unchanged). Session loaded Velopark (`PlayerFile::Restart`, 0
`No pit-spot assigned`), telemetry BMW/base `0x79e0000` stable, box/merge/pit
drove ~400 m; at narrow tight pit-exit turn (wp249-256) controller cut inside
beyond inner width (lat 2.51→3.80→4.79 m; yaw -23.2→-56.0→175.1), then speed
climbed 3.60→100.25 m/s while xz displacement ~1.9-3.7 m/s and rpm ~1821-1863
(off-ground free-fall-consistent; y not logged), validator aborted
`speed_out_of_range:100.25` at t=119.6 with no `LAP COMPLETE`; 0 minidumps,
0 blocking trace errors, screenshots nonblack 97.28-99.91%. First divergence
classified controller/off-track at pit-exit turn, not telemetry-map identity
corruption/HAT/PLR/pit-spot/deadlock. Converted Velopark playability remains
UNPROVEN; offline corridor/slowdown + collidable-surface/HAT audit needed
before any new budget decision. Evidence
`../gtr2-project-archive/runtime-evidence/playability-e5-velopark-attempt4-20261218/`.

**E5 pit-exit off-lane fall + offline hardening/geometry audit (2026-12-18,
2026-12-18; no runtime):** accepted E5 attempt 4/4 classification with no retry
under exhausted 4/4 budget. Offline hardening adds structured
`off_track_corridor` failure (pit/merge margin 1.5 m, main 2.0 m, box spawn
excluded), narrow/tight pit/merge/box lookahead+cap, low-speed pit steering
escape, bounded counter-steer, CSV `y,vy` and `off_surface_free_fall`
classification; E1/E4 archived CSV replays show 0 false off-lane, 0 duty/look/
cap/correction changes; E5 replay would fail `off_track_corridor` at t=106.66
wp253 (lat 3.80, left half-width 1.81, excess 1.99) before leaving road04.
Read-only geometry audit: 262/262 collidable meshes resolved in
VeloparkMesh.gtr; road04/road19 (collidable+HATTarget) cover wp249-256, but
off-lane t=108.68..119.17 is covered only by visual-only non-collidable/
non-HATTarget `outer35.gmt` GRASSD (no collision surface under the off-lane
area -> off-surface fall; not a visual void). Do not confuse this with missing
road geometry or retry E5; package/converter follow-up (whether off-lane
terrain should be collidable/HATTarget) remains offline. Evidence
`../gtr2-project-archive/runtime-evidence/playability-e5-offline-hardening-20261218/`
(`summary.json`, `replay_report.json`, `geometry_audit.json`, `quick_tier.log`).
Converted Velopark playability remains UNPROVEN; `HAT_Dedicated` degenerate-
leaf dedicated-server/offline-generator residual remains (client uses clean
rebuilt `UserData/Log/HAT`).

**Formula Truck 2013 source-side residuals / unsupported paths (2026-12-18, N38–N40):** offline N37/N38/N39/N40 results are Level 4 offline-complete (26/26 layouts, 27/27 `.veh`, 28/28 `.rcd`, 96 MAS, 82 EXE resources; install tree audit ok), not runtime acceptance. Source-side residuals must remain classified, never fabricated: (a) audio — source Gamedata/Sounds has 181 WAV +1 MP3 (113 Formula_Truck WAVs; 196 WAVs whole tree) and converted FormulaTruck `.aud` maps reference 12 unique missing source WAV names (`Formula_Truck/road_skid.wav`, `pitlimiter.wav`, `pitlimiter_ext.wav`, `Formula_Truck_scrub_int/ext.wav`, `Formula_Truck_skid_int/ext.wav`, `Formula_Truck_turbo_1/2.wav`, `wind_ext.wav`, `Secondary/seat.wav`, `Secondary/mirror.wav`) plus 4 unique ambiguous basenames (`CRASH/impact_wall_light.wav`, `Formula_Truck/Formula_Truck_idle.wav`, `Formula_Truck/Formula_Truck_starter.wav`, `Formula_Truck/Formula_Truck_startup.wav`); staging copied 121+40 referenced files, no invented audio, UI is stock-wired/inventory only (44 uiData files/1 `.uit`); (b) physics — 10 non-error validation warnings (GTR2 audio key names/HeadPhysics `freedamping` case) and 1 `selected gear ratios not decreasing` (source FTruck ratios 3.62,3.62,1.8,1.32,1.04,0.9), plus source-absent texture `vw_twall_b.dds`; no fabricated HDV/HCD/tyre values; embedded units/range review remains residual (physics_compat_report: 39 source files; no automatic rescale); (c) metadata — duplicate number `99` (PaceCar+truck) and missing `driver1` 27 (source uses `Driver=`) are source-schema observations; `F_Truck_SC` is unique in standalone tree but AMS corpus also has `PaceCar/F_Truck_SC` (combined-install collision must be resolved explicitly); (d) no runtime cell launched: FT-R1/R2/R3 pre-registered PENDING_UNSPENT 0 attempts in `../gtr2-project-archive/runtime-evidence/formula-truck-runtime-cells-pending-20261218/preregistration.json`; do not claim Level 5–7/playability, reuse E5 4/4 budget, or chase retries without user budget + RUNTIME lock. Offline evidence: `conversion-reports/vehicles/formula_truck_*_20261218.json`, `conversion-reports/tracks/formula_truck_track_regen_aggregate_20261218.json`, `formula_truck_n40_closure_summary_20261218.json`.

**2026-12-18 Phase A E1 stock regression attempt 4/<=4 FAIL — 2026-12-18 corridor threshold false positive (2026-12-18):** final E1 stock attempt consumed (E1 now **4/<=4 spent, 0 remaining**); FT-R2 <=2 gated on E1 PASS was **NOT launched (0 attempts)**. Stock Ferrari 360/Anderstorp with exact archived E1 PLR `c4ecbbc9...` (restored `6ae42ab9...`) and hardened driver `bd515cf` loaded/rendered/drove normally through box/merge/pit to t=47.9 s (telemetry Ferrari 360 Modena/base `0x7190000` valid 2,300 samples, 0 minidumps, 0 trace error/warning lines, screenshots nonblack 99.22-99.92%) but new `off_track_corridor` check fired at stock pit k=149: lateral -3.51 m, right half-width 1.88 m, excess 1.64 m > pit margin 1.5 m. Offline E1/E4 replay used 2 s CSV rows (max observed excess 1.33 m) and missed live 20 Hz transient peak; false positive is in 2026-12-18 corridor threshold, not stock content/physics/load/HAT/telemetry mapping. Do not claim FT-R2/got converted runtime acceptance; do not retry under existing budget without user decision; widen/geometry-condition pit margin and regress with live-rate replay offline first. Evidence `../gtr2-project-archive/runtime-evidence/playability-e1-stock-regression-attempt4-20261218/`.

**2026-12-18 E1-4 corridor false-positive offline resolution (2026-12-18, no runtime attempt):** do not classify valid stock Anderstorp pit-curve lateral -3.51 m at k149 (right half-width 1.875 m, excess 1.635 m) as off-track, and do not rely on 2 s CSV replay to calibrate live corridor thresholds (E1-4 live 20 Hz transient was missed by 2 s rows). 2026-12-18 supersedes the 2026-12-18 fixed pit/merge margin 1.5 m with width-aware `max(1.5, min(2.5, 0.5*(left+right)))` + `OffLaneDebouncer` (0.35 s, >=3 reads) while keeping narrow Velopark off-lane detection (wp253/254 margin 1.5 m, excess 1.99/2.82) and 3D `off_surface_free_fall` (synthetic free-fall detected t=1.7 speed16.78<100). Exact E1-4 pose passes new auto margin and still fails old margin 1.5; E1-3/E1-4/E4 archived replays 0 false failures; E5 archived sustained replay triggers t=111.13 wp255 lat8.03 excess6.23. No runtime launch in 2026-12-18 WU: E1 stock **4/<=4 spent** (no reset/retry), FT-R2 **0/<=2 unspent/gated** on user budget decision, E5 Velopark 4/4 and pit-in 4/4 untouched/not reusable; quick 473/59 0/0/8 40.1 s. Evidence `../gtr2-project-archive/runtime-evidence/playability-e1-corridor-fix-20261218/` (`replay_report.json`, `quick_tier.log`).

**2026-12-18 FT-R2 attempt 1/<=2 FAIL — converted CampoGrande TRK load fails on global material FL_PADDOCKGLOW before session/driving (2026-12-18):** stock Ferrari 360 + converted Formula Truck CampoGrande under RUNTIME lock/pre-reg (`1a2164f`), package built from N37 (`TRK sha c24937fc...`, 1,006 refs, 943 AIW wps, 30/30 sampled textures, audit 0 problems), exact 3-line E1-derived PLR `97f499e0...` validated (original `6ae42ab9...` restored), fixed driver `64794ad6...`; GTR2 practice selected `CIRCUIT: Campo Grande` then failed on CONTINUE at `vidman.cpp 1354: CUBE error loading TRK file UserData\\Log\\tmp.TRK: Error loading global material FL_PADDOCKGLOW`; no `PlayerFile::Restart`, driver/CSV not launched, 0 minidumps, 0 HAT rebuild. First divergence: converted package material/texture load failure at first track mesh `NIGHTLIGHT01GLOW.GMT` (TRK mesh index 11): `FL_PADDOCKGLOW` material (identical in 12 NIGHTLIGHTxxGLOW GMTs, stages L0DIFFUSET0/L1DIFFUSET0/DIFFUSENOFOG, flags 0x68900823) references `FLOODLIGHT_GLOW.DDS` (absent from package/source CampoGrandeTextures.MAS; present byte-identical 43,848 B in 5 sibling FT source tracks) + `STREETLIGHTGLOW.TGA` (present). Full active texture-record scan found 12 missing names in TRK-referenced GMTs (`FLOODLIGHT_GLOW.DDS`, `BUSHBLADE.DDS`, `PWALLMETAL2.DDS`, `FLAGB/BI/C/CI/D/DI.DDS`, `GRLT/RDLT/YLOLT.BMP`) vs `audit_package` 5-GMT sample reported unresolved [] — track audit gap; secondary unproven non-stock stage names DIFFUSENOFOG/L2LIGHTFLAREHEADLIGHTS. Not telemetry/PLR/HAT/controller/load-path; do not claim converted-track playability, do not blind-retry attempt 2, do not reuse E1/E5/pit-in/FT-R1/FT-R3 budgets. FT-R2 attempt 1 conservatively CONSUMED/FAIL; remaining 1 attempt unspent/gated on offline material/texture-closure fix+audit and fresh preflight/review. Evidence `../gtr2-project-archive/runtime-evidence/formula-truck-runtime-ft-r2-20261218/` (`summary.json`, `pre_launch_closure.json`, `missing_texture_scan.json`, `package_*`, `trace.txt`, `practice.png`, `run.log`).

**2026-12-18 offline material/texture-closure findings (2026-12-18; no runtime launch; FT-R2 attempt 2 frozen):** (a) Historical N37 "0 problems/30-of-30 textures resolved" for Formula Truck CampoGrande was a **5-GMT sample audit** and was false-clean for full runtime load; full TRK-referenced material/texture closure found 12 active missing texture names (`FLOODLIGHT_GLOW.DDS`, `BUSHBLADE.DDS`, `PWALLMETAL2.DDS`, `FLAGB/BI/C/CI/D/DI.DDS`, `GRLT/RDLT/YLOLT.BMP`) and 15 unproven stage-2 shader names (828 materials) in the old package. (b) GSC/Reiza 64-byte texture name fields can contain stale bytes after the C-string NUL (e.g. `MATH\0and_floor.dds`, `flagdi.dds\0S`, `cubemap_2.dds\0xtras.dds`); the active name is the first C-string only — do not join stale suffixes as texture refs; `MATH` is a pseudo-texture slot (ignored for image resolution). (c) Fixed gateway: active texture-record resolver with verified source provenance (`FLOODLIGHT_GLOW` from Floripa sibling source majority variant sha `aa088af6...`, `BUSHBLADE` Cordoba, `PWALLMETAL2` SantaCruz; flags source counter-suffix aliases FLAGB00/BI00/C00/CI00/D00/DI00; GRLT/RDLT/YLOLT.BMP field-remapped to existing LIGHTFLAREGLO.TGA with fidelity caveat; no fabricated images), versioned conservative stage-2 map (DIFFUSENOFOG->L2DIFFUSET0 etc; 15 names mapped to proven stock-GTR2/E5-Velopark templates; field-length-preserving), full TRK closure audit. CampoGrande candidate closure-clean (996 package GMTs+10 stock skybox refs, 2,152 materials, 10,451/10,451 active texture refs, 0 unresolved, 0 unproven2, TRK sha c24937fc unchanged). Bounded sweep 6/26 shows Interlagos residual `fencepole_s.dds`/`rmbla_s.dds` and additional unproven stage-2 names in 5 non-CampoGrande layouts; 20/26 layouts remain residual — do not claim full Formula Truck closure/playability. No runtime launch; FT-R2 remains 1/<=2 consumed with 1 attempt frozen; evidence `../gtr2-project-archive/conversion-reports/tracks/g100_formula_truck_20261218/`.

**2026-12-18 FT-R2 attempt 2/<=2 FAIL — converted CampoGrande loads (2026-12-18 material fix verified at load) then GTR2.exe client crashes after PlayerFile::Restart (2026-12-18; final remaining attempt consumed):** 2026-12-18-repaired full-closure-clean candidate (TRK `c24937fc...`, 10,451/10,451 active refs, 0 unresolved/unproven2) loaded converted CampoGrande successfully: menu/practice `CIRCUIT: Campo Grande`, `Game::Restart`/`PlayerFile::Restart`, 0 CUBE/TRK/material errors (attempt-1 `Error loading global material FL_PADDOCKGLOW` cleared), fresh `CampoGrande.hat` rebuilt (1,597,126 B, 40,292 leaves, 0 default safety problems). Client then crashed with minidump (821,886,430 B): exception `0xc0000005` read address `0x54`, EIP `0x61d61f` (loaded GTR2.exe base `0x500000`, RVA `0x11d61f`, null-pointer `[edx+0x54]` with edx=0); trace 240 lines ends at PlayerFile::Restart, no Game::Exit; grid/afterdrive/cockpit/end screenshots byte-identical frozen frames. Driver launched but failed setup `telemetry_mapping_ambiguous` (base 122748928, name empty) because game process had exited; no CSV/full lap; package unchanged; PLR restored `6ae42ab9...`. This is a post-load client crash (root cause unresolved; client render/geometry/audio/HAT/content or Wine/DXVK state), distinct from the attempt-1 material/texture closure defect and not a harness/telemetry false positive on a live game. **FT-R2 2/<=2 spent, 0 remaining, no retry**; E1 4/<=4/E5 4/4/pit-in 4/4/E2/E4/FT-R1/R3 unchanged; converted playability UNPROVEN; stage-2/alias/field-remap fidelity caveats remain. Evidence `runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/`; archive synced 2,313 entries / 1,024,047,512 bytes.


**2026-12-18 offline crash-triage findings — 2026-12-18 FT-R2 attempt2 post-load monitor-slot null deref (2026-12-18; no runtime):** compact report `runtime-evidence/formula-truck-runtime-ft-r2-attempt2-20261218/crash_triage/crash_report.json`. Verified: exception `0xc0000005` read 0x54 at EIP runtime 0x61d61f/static 0x51d61f (GTR2.exe base 0x500000, PE imagebase 0x400000, RVA 0x11d61f); `0x51d550` state-5 monitor 4-slot update called from 0x4338d4 loops `[driver+0x4010+i*0xfc]` stride 0xfc; slot0 pointer is null (EDI=0x8046b0, EDX=0) and all four slot pointers null; 0x51cfe0 slot0 completed (EAX=0xa46868 global 0x946868); active count 1, driver `Ferrari 360 Modena`, team `JMB Racing`, gate [0x947e48] nonzero; same-slot readers 0x4665f3/0x527d8a guard null but 0x51d550 does not; no direct store to disp 0x4010 in GTR2.exe.text (6 raw xrefs all reads/lea/copy-source). **Rejected as cause:** 2026-12-18 material/texture closure (load clean, 0 CUBE/TRK/material errors, Game::Restart/PlayerFile::Restart, fresh HAT valid 40,292 leaves/0 default safety problems), HAT invalid, harness click (crash ~1.5s after Restart/HAT before click), telemetry false positive (driver failed only because game exited). **Content correlation not proof:** CampoGrande GDB has `Filter Properties=FTruck *`, `PitStopStrategies`, Max Vehicles=34, lacks PitOrder/NumberSharingPit/SettingsCopy/SettingsAI/grip keys vs stock Anderstorp, but E5 Velopark passed monitor/started driving with `Filter Properties=StockV8 *` + converted BMW; no engine parser link to monitor slot population found. **Open blocker:** populator/writer of the four monitor slot objects and expected object/overlap type unlocated; no binary null-guard patch (prohibited), no content/config/harness change applied without evidence; FT-R2 2/<=2 spent 0 remaining; converted playability UNPROVEN.

**2026-12-18 offline final N37 full-closure residuals/findings (2026-12-18; no runtime launch):** (a) Do not map material shader stages whose structural shape has no exact shape/gate match in the 64-name proven stock-GTR2+E5-Velopark catalog: full 26-layout rebuild found no exact target shape for TERRAINV2E/TERRAINV2EUABC/TERRAINV2ROADVERGE/TERRAINV2MAPPEDVC/TERRAINV2ALTERNATEMIX/TERRAINV2ROCKROADVERGE 9/11-record terrain shapes (tails 1/1,2/7 9-rec or 2/2,4/7 11-rec), nor for partial variants L0SPECULARMAPT0 (12-rec 22x, 10-rec 4x, 7-rec 1x), L2BUMPSPECMAPT0MULT1CUSTOM (11-rec 3/4,7/4 10x), L2SPECULART0XT1 (8-rec 2/4,6/2 2x), SRPLL25SPECULARMAPT0 (10-rec 2/4,6/4 2x); shape-mismatched guesses were rejected and these remain explicit residuals. Final closure-clean 2/26 (CampoGrande, Jacarepagua2005); 24 residual layouts; 26/26 TRK SHA match N37; all 287,227 active texture refs resolved (0 unresolved). (b) 2026-12-18 15-entry map required full-corpus shape verification: 6 old entries had additional variants in the 26-layout corpus (RZRUMBLESTRIP 8-rec->L2SPECULARMAPT0XT1; TERRAINV2BASIC 10-rec->GRASSVERGESHADER; ADVANCEDNONLINEDROADSHADERV2/LINEDROADSHADERV2 7-rec->L2BUMPSPECMAPT0; SIMPLEROADSHADERV2 6-rec->L2BUMPSPECT0; ADVANCEDROADSHADERV2 8-rec->L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0) — old single-target assumptions were not shape-complete. (c) 5 absent source texture names resolved only by documented same-family field-remap fallbacks with no fabricated bytes (`fencepole_s.dds`->`FENCEPOLE.DDS`, `rmbla_s.dds`->`RMBLA.DDS`, `pitexit_conc_arrow.dds`->`CONC_STRIPED.DDS`, `grass_multe.dds`->`GRASS_DIFFA.DDS`, `red-bricks.dds`->`REDBUILD_BRICKS.DDS`); fidelity caveats remain (specular/mask/detail textures approximated). (d) 2026-12-18 crash blocker/open evidence preserved; no runtime launch/attempt/fresh budget; FT-R2 2/<=2 spent 0 remaining; playability UNPROVEN; evidence `../gtr2-project-archive/conversion-reports/tracks/formula_truck_track_closure_20261218/`; archive synced 2580 entries / 1,035,188,735 bytes.

**2026-12-18 N13 mesh-overlay/tolerance findings (2026-12-18; offline only, no runtime):** (a) Raw archive surface extraction is not a ground layer: on Donington `terrain_triangles_from_archive()` returned 412 terrain GMTs/223,979 triangles including 225 referenced `HATTarget=False CollTarget=False` background GMTs and 58 unreferenced GMTs; 230/965 AIW waypoints had overlapping background/road hits with ~18-28 m spread (e.g. ANNOUNCERSOUND03/CROWDSOUND03 `GRASSO` at +22.3/+18.7 m over TRACK00/08 ROAD/B1ROAD at ~-2.7/-1.3 m), and raw `selection=max`/`min` can bias by ~24 m. (b) Clustering without layer priority is unsafe: applying 2 m tolerance clustering to raw all-archive triangles degraded Donington AIW p90 0.105->0.703 m because background clusters can be largest; layer priority (`HATTarget=True` > `CollTarget=True` > unknown) must be applied before clustering. (c) New `trk_mesh_target_flags()`/`terrain_layers_from_archive()` + layered tolerance sampler gave 277 terrain GMTs/54,004 triangles (priority 2=28,392, 1=25,612; 58 unreferenced +225 background GMTs skipped; steep/sliver filtered), AIW max error 2.730->0.133 m (median 0.100/p90 0.102), deterministic 20,000-poly generation validate/safety clean (3,598 hits/26 missing/962,049 B; edge p50 10.99/p90 24.97/max 147.25 m; needle 0.002/0 degenerate unchanged; template p90 ~21 m still reflects stock-HAT height-field discrepancy; include_background recovers 3 hits without changing leaves). (d) Limits: layer metadata depends on usable TRK flags (fallback if none), leaf-tail/needle metrics unchanged (same greedy triangulation topology), runtime HAT loading remains unvalidated/blocked (N17/N18); generation remains opt-in, AIW default; probe `../gtr2-project-archive/conversion-reports/tracks/hat_mesh_overlay_tolerance_20261218.json`.

**2026-12-18 N13 cross-layout/multi-archive findings (2026-12-18; offline only, no runtime):** (a) Tolerance clustering is not a safe universal default: across Donington/Anderstorp/Enna tolerance 0/0.5/2/5 m was a no-op, on Monza it improved max AIW error 5.186->0.120 m (2 waypoints improved), but on Spa it worsened max 2.253->4.410 m (4 waypoints >0.1 m) and on Imola 2.337->4.573 m (5 >0.1 m, 3 >1 m), because same-priority overlapping clusters can flip selection; keep `cluster_tolerance=0.0` default/explicit (`TerrainSampler` raw API preserved). (b) Steep/sliver filters (`min_normal_up=0.5`, `min_projected_area=1e-4`) had zero AIW coverage/error delta vs no-filter on all six layouts while cutting triangles 40-58%, so they are safe geometry cleanup on this control set but not an accuracy improvement by themselves; layer priority is the accuracy lever (max error improvements Donington 2.730->0.133, Spa 6.949->2.253, Imola 10.323->2.337, Monza 18.856->5.186, Enna 5.987->0.118; Anderstorp 0.143 unchanged). (c) Single-archive extraction is incomplete for split-archive layouts: Spa TRK references `SpaP1.GTR` (one `track36.gmt` terrain mesh/1,787 triangles) plus `Spa.gtr` containing a duplicate `track36.gmt`; first-source precedence and duplicate/missing provenance are now recorded (`terrain_layers_from_archives`), while map archives contain 0 GMTs and missing refs are shared skybox names (9-10). (d) Enna old 2026-12-16 583-missing-waypoint outlier did not reproduce with current code/main archive (1158/1158 hits, max 5.987->0.118 m layered); Spa 1 missing persists (legitimate off-mesh). (e) Anderstorp generation passes default safety (0 degenerate/non-finite/repeated) but needle fraction 0.01945/389 leaves and max edge 202.73 m show layout-dependent long-edge/needle tail; runtime HAT loading remains unvalidated (N17/N18), generation opt-in/AIW default. Probe `../gtr2-project-archive/conversion-reports/tracks/hat_mesh_crosslayout_validation_20261218.json`; archive synced 2582 entries / 1,035,320,227 bytes.

**2026-12-18 N13 leaf-quality/coverage comparison (2026-12-18; offline only, no runtime):** (a) Reproducer confirmed: `hat_adjacent_triangles` can return a long thin triangle (`[(0,1,2)]`, span ~200 m, width ~0.5 m) for `edge_ratio` 2.0/1.5 because the third-edge limit is satisfied by triangle inequality; this is a documented limitation, not proof of runtime cause. (b) One deterministic opt-in variant (`rank="quality"`, default unchanged) ranked unique candidates once by `(needle, span, stable indices)` in anchor buckets and refill. It reduced needle metrics but regressed AIW XZ containment, so it is **not promoted**: Anderstorp tol0 389->104 needles (0.01945->0.0052), max_span 202.73->154.60, p90 35.01->25.43, edges>150 6->3, but covered 616/1114->515/1114 (lost 131/gained 30); Donington 40->13 needles (0.002->0.00065), max_span 147.25 unchanged, p90 24.97->20.19, but 596/965->588/965 (lost 62/gained 54). Degenerate/repeated/non-finite stayed 0. (c) Fixed-cap tradeoff: Anderstorp had 36,383 unique candidates pre-cap with 541 needles (1.487%); index cap selected 389 needles (1.945%) vs quality 104 (0.52%) at coverage cost. (d) Controls: Anderstorp tol2==tol0 for this case (cluster tolerance no-op here); AIW-control generation (index) 21 needles, 632/1114 covered. Synthetic gap/overpass showed XZ containment is diagnostic only. (e) Residual: non-stock N16-paired layout not executed (Race07 corpus path unavailable in env); no runtime HAT load/driving validation. Report `../gtr2-project-archive/conversion-reports/tracks/hat_mesh_g110_leaf_coverage_20261218.json`; archive synced 2585 entries / 1,035,384,864 bytes.

**2026-12-20 standalone Wine runtime control stall and environment bisect negatives (2026-12-20; no converted-runtime acceptance):** 2026-12-20 SCGT ATLN4 experimental-AIW runtime smokes (Wine 11.22 + DXVK, Xvfb :79, trace=1000) were inconclusive/stall: PLR keys corrected per 2026-12-20 (`Track File/AI Database File`), but GTR2 stalled at `Game::Setup()`/`Options::Setup()` (4x `tire_manager 1172: Non-existent tire brand ""`), CPU ~97-99%, no minidump/CUBE/AIW/material/parse error; traces in `../gtr2-project-archive/runtime-evidence/scgt-atln4-experimental-aiw-20261220/`. 2026-12-20 bisects (ATLN4 no-AIW + BMW 320si, ATLN4 no-AIW + stock 24H BMW M3 GTR, CHTA4 no-AIW + stock 24H) reproduced same stall (not SCGT AIW-specific). control run (VeloparkStockCar + BMW 320SI baseline) stalled identically (killed ~64s), so control baseline was broken on this host.

2026-12-20 env bisects (one run each): E1 fresh Xvfb, E2 fresh sandbox copy, E3 no-trace, E4 fresh Wine prefix all stalled at same point; not Xvfb/trace/sandbox-copy/prefix state. 2026-12-20 E5 diagnostic: corrected 32-bit NVIDIA ICD via `VK_ICD_FILENAMES` did not fix; `strace -c` showed busy IPC loop on fds 3/4 (rt_sigprocmask/read/writev/write), gdb bt unusable symbols. 2026-12-20 Part B comparison: Wine binary unchanged (11.22 same sha256) vs 2026-12-16 working proof (`../gtr2-project-archive/runtime-evidence/standalone-wine-20261216/summary.json`, driver 580.196.07, 15/15 probes, Ferrari 360 drove); deltas were NVIDIA driver 580.196.07->580.196.11 and broken user-local 32-bit ICD path. 2026-12-20: `LD_LIBRARY_PATH` to 07 extract + corrected ICD still stalled.

2026-12-20 UMU-Proton fallback blocked by local state: stale `~/.local/share/umu/steamrt4` symlink fixed to `/tmp/opencode/umu-gtr2/data/umu/steamrt4` but umu-run still failed (`toolmanifest.vdf` missing after recreate); original symlink restored. 2026-12-20 local no-root workarounds (one run each): wined3d (`d3d9=b`) avoided hang but exited at video init (`Could not find .HDC`) under Xvfb; Wine 11.21+11.22 prefix mismatch aborted; 580.196.11 32-bit userspace extract + corrected ICD/LD_LIBRARY_PATH still stalled; 32-bit mesa+wined3d also exited at video init. No non-root workaround found that both avoided hang and rendered GTR2.

**Resolved root cause (2026-12-21, 2026-12-21):** the shared "stall" was GTR2 idle at the main menu while `trace.txt` stayed buffered - not an NVIDIA driver regression and not environment drift; the archived working Dec 16-18 logs already report 580.196.11. A working path is proven under lavapipe (software Vulkan) with a GTR2Config-written `VIDEOGUID`; runtime validation (N32 semantics, 2026-12-18, N17/N18, FT-R2) is unblocked for execution. Keep the genuine negatives above: wined3d has no viable render under Xvfb, the old umu steamrt4 state needs `toolmanifest.vdf` repaired, and ICD-path fixes alone did not help. Do not use the `trace.txt` tail as a liveness check; use the window/screenshot.

**2026-12-18 monitor-slot populator bounded recheck (2026-12-20; offline, no new lead):** raw little-endian byte scan of GTR2.exe `.text` for displacement `0x4010` confirms exactly 6 occurrences, all reads/lea (`0x4665f6`/`0x46661f` indexed reads, `0x51d600` `add edi,0x4010` crash-loop base, `0x527d8c` read, `0x5842c0`/`0x59135a` copy-source `lea`); no store. A `0xfc`-stride region initializer at `0x51b0e3` writes several static object pointers into the per-wheel records (`+0x3f54`, `+0x3f58`,...) but not the `+0xbc` slot pointer (`+0x4010`). The populator remains unlocated; do not repeat the same displacement scan. Next ideas if revisited: trace the object constructor/copy path owning the `0xfc` records, or compare a working-session memory dump. Follow-up scan (same day): all `[reg+0xbc]` memory operands in `.text` were enumerated - the hits near the region (`0x51d159`, `0x51daaa`, `0x587a13`, `0x592152`) write floats or unrelated object fields, not the monitor slot pointer; a prologue/caller search around the `0x51b0e3` initializer found no call target, and raw occurrences of the `0x6fe28c` driver-pointer address (218) are dominated by immediate collisions. No converging populator lead; stop here without a working-session dump or a different object-layout lead.

**2026-12-21 R1 lavapipe (software Vulkan) DXVK control (2026-12-21; pre-registered, one run, no retry):** with `VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.x86_64.json` (+`LP_NUM_THREADS`) on the exact VeloparkStockCar + stock BMW 320si control setup, DXVK v3.2 selected `llvmpipe (LLVM 22.1.8, 256 bits) / llvmpipe 26.1.1` and created a D3D9 swapchain (800x600 windowed R5G6B5/D16). GTR2.exe **did not hang** (no pinned busy loop at `Game::Setup()`), but logged 160x `setup.cpp 1268: Could not find .HDC` and exited cleanly (`VidMan::Enter -> Game::Exit -> OSMan::Exit`), no minidump, no session/`PlayerFile::Restart`. The auto-launched `GTR2Config.exe` dialog spun at 99.4% CPU and was killed with the prefix wineserver. Premises corrected by 2026-12-21: `.HDC` lines are known nonfatal setup lookups (working traces contain the same block); R1 actually fails in `VidMan::Enter`, and the archived working Dec 16-18 logs already report NVIDIA 580.196.11, so 2026-12-20's driver-downgrade premise is unsupported. Follow-up: GTR2Config saved a new `VIDEOGUID`; with it GTR2 passed `VidMan::Enter`/`Game::Setup`/`Options::Setup` but still busy-looped (~94% CPU, 300 s timeout, no session), now under lavapipe too. Evidence `../gtr2-project-archive/runtime-evidence/g133-r1-lavapipe-20261221/` and `g134-r2-lavapipe-20261221/`.

**2026-12-21 follow-up lavapipe menu diagnostic (2026-12-21):** do not treat `trace.txt` tail as a hang indicator - in a 300 s sampled run at 640x480 with the R2 GUID the trace stayed at 192 lines while the GTR2 main menu rendered (38k-45k colors, animating) at ~90-95% CPU; the main thread was in the Wine message pump (`NtUserPeekMessage`/server wait/`sched_yield`) and llvmpipe threads rasterized. Keyboard `Return` reached the Race Weekend summary (Velopark), after which UI input stopped producing pixel changes. Absolute XTest mouse clicks are unreliable with GTR2's relative DirectInput mouse. Detailed values were not retained after scratch cleanup.

**2026-12-21 keyboard-only lavapipe navigation (2026-12-21):** `Return/Return/Tab/Return/Down/Return/Space` never left the single-player menu screens; the Race Weekend summary needed a hovered RACE WEEKEND item (mouse). Process profile stayed the same (~98.6% CPU, trace buffered at 192 lines, main thread in Wine server call, llvmpipe raster threads). No session loaded; the post-summary input freeze was not re-reached. Do not repeat keyboard-only navigation without a hover mechanism; relative-mouse or arrow-with-highlight evidence is needed.

**2026-12-21 relative-mouse lavapipe attempt (2026-12-21):** the navigation driver aborted after its first screenshot (helper error, stderr lost in detached run), so no relative-mouse hover/click evidence was produced; process profile stayed the same (~98.9% CPU, trace buffered at 192 lines, Wine server wait, llvmpipe raster). Do not repeat a detached blind launch: run the nav driver in the foreground with captured stderr or use `gtr2_drive_linux.py`.

**2026-12-21 corrected nav driver run (2026-12-21):** with fixed XTest argtypes the full key/click sequence was delivered but produced negligible screen changes (43/36/38/35 px) and no session; process profile was 6.3% CPU with the main thread in `enumerate_key`, unlike the earlier ~98% render loop, and `trace.txt` was 188 lines. The same RACE WEEKEND click had changed ~57,750 px in a previous run, so the startup/UI state is intermittent across runs (consistent with a startup race). Do not assume a deterministic menu state across launches; instrument each run.

**2026-12-21 lavapipe post-Restart loading stall (2026-12-21):** after `PlayerFile::Restart` (13 s after CONTINUE) the GTR2 LOADING screen stayed byte-identical for 180 s and `trace.txt` stayed at 240 lines (~21.3% CPU, alive). No monitor/DRIVE UI appeared and OCR found no text. Do not just wait longer; next try the monitor default `Return` action or identify DRIVE from the rendered frame. Evidence `../gtr2-project-archive/runtime-evidence/g134-lavapipe-loading-stall-20261221/`.

**2026-12-21 AI-control under lavapipe (2026-12-21):** with `No AI Control=0` in the scratch PLR and `i` (Toggle AI Control) pressed after the DRIVE spawn, the car stayed stationary at the pit position for 240 s (`lap=0 gear=0 rpm=1857 v=0.00 pos=(38.5,237.9)` in every 2 s telemetry sample). Do not rely on AI control to drive the car in this setup; the harness-driven path is the one that moved.

**2026-12-21 slowed lap attempt (speed-scale 0.7, 2026-12-21):** the run aborted with `stalled` in the box phase at t=8.0 (pos (38.3,237.2)) before reaching the k=98 corner, so speed scaling did not produce a lap and is not proven safe for the box phase. Do not assume a lower global cap fixes the corridor overshoot without re-testing the spawn.

**2026-12-21 cap-window lap attempt (98:10:0.55, 2026-12-21):** still failed at k=98 with `off_track_corridor` (lat 11.00 vs half_width 9.00 + margin 2.0, excess 2.00) right after pit exit; a local speed cap alone does not fix the overshoot. Next lever is steering/lookahead or the racing-line target, not more speed scaling.

**2026-12-21 widened frozen-position window (2026-12-21):** after widening the telemetry window 0.6 -> 2.0 s the rerun still flagged `frozen_position_while_moving_window:speed=10.9,disp=0.00,dt=3.99` - zero displacement over 4 s at speed is a real freeze, not slow-rendering lag. The unstick path cannot run because it requires speed<0.4; route the frozen condition to unstick instead of further widening.

**2026-12-21 DRIVE-retry lap (2026-12-21):** engine retry succeeded (`rpm=1857`), merge verified again (lat 3.5) but the driver overshot at k=129 (right side, lat -8.68 vs half_width 6.47, excess 2.21). No frozen wedge, no unstick needed. Next tune is stronger corridor counter-steer or lower near-edge speed.

**2026-12-21 unstick exercised at k=129 (2026-12-21):** the wedge routing ran (`UNSTICK #1 at (61,-329) reverse=2.0s`) but the car did not move afterwards (`no_progress_after_unstick`, pos unchanged, k=129). Reverse 2 s does not free this wedge; a lap is still not captured.

**2026-12-21 reworked-recovery lap (2026-12-21):** engine up via retry but the car stalled in the box phase (`FAILURE reason=stalled phase=box pos=(37.1,234.0)`, t=10.2), so the reworked unstick plan was not exercised. Intermittent spawn/drive variance; do not treat a single box stall as a recovery failure.

**2026-12-23 Barcelona pit-lane "physical block" refuted; harness steering coordinate/sign blockers recorded (2026-12-23):** the earlier archive note `runtime-evidence/barcelona-baseline-corridorsafe-20261223/pit_override_notes.txt` ("pit choke is a real physical block") is WRONG and must not be repeated: `barcelona_pit_override.csv` shows the car drove 14 minutes of 360° donuts at 3–5 m/s with `steer=+1.00` every tick (never physically stuck). Root causes: `gtr2_drive_linux.apply_steer()` hardcodes 1280×1024 mouse coordinates (`x=640+cmd*630`) on a 640×480 lavapipe display (so `cmd=0` = `+1.00` full lock), four corridor/pit steering overrides have inverted sign (`lat<0` needs `cmd<0`), and `curvature_aware_lookahead` is dead-coded by an `if`/`else` that overwrites `look` on main-lap ticks. Also recorded as open blockers in `docs/current-mission.md` §4 #15–#20: T1 Anderstorp lavapipe 32-bit `bad_alloc`/OOM load minidumps (use NVIDIA 1280×1024 + `SDNDTG.DYN`), no confirmed controllable on-mainline engine-on spawn (Barcelona grid spawn ~29 m off main line; rejoin stalls; ATLN4 main-start stalls/no-progress), ATLN4 Level 5 load/render/telemetry-movement only (no `LAP COMPLETE 0->1`; `vrl_to_gmt._normals()` inverted), `/tmp` at 52/64 GB (81%, 13 GB free), and no completed-lap baseline (`LAP COMPLETE 0->1` / `FROZEN_EVENTS UNRESOLVED=0`) captured. No further Barcelona pit-lane harness tuning before fixing #15/#16.

**2026-12-23 Formula Truck FT-R1 inertia warning negative controls (2026-12-23):** do not repeat these as fixes for the `hdvehicle.cp 3509` warning / `0x51d61f` crash: compacting or multiplying `[GENERAL].Inertia=(...)` by 10 in the converted HDC (huge 7e9 scale removed only the warning but still crashed); setting `[SUSPENSION].AlignWheels=0` or `AdjustSuspRates=1`; editing `BumpStopRisingSpring`, fuel-tank mass/inertia, or swapping in stock 360 `.sp` (masked warning/crash but collapsed wheel geometry). Actual root causes fixed in `03c4ce9d`: HDV duplicate corner-key collision in `convert_hdv_to_hdc` and origin-centred wheel/spindle GMTs needing translation to `.sp` wheel coordinates (`formula-truck-ft-r1-fixed-20261223/`).

**2026-12-23 GTR1 runtime-load blockers (2026-12-23):** do not treat external `.gtr` copying alone as sufficient for GTR1: `8dddc60f` fixed missing shared `24H_extras.gtr` and reduced unresolved refs to 0 for GT/Ferrari_550 and NGT/Ferrari_360, but runtime still fails. GT/Ferrari_550 now fails at material `WC_DRIVER_ARMS` (shared extra GMTs have an empty 4th stage) with 1 minidump before Restart; NGT/Ferrari_360 logs `tire_manager 1172: Non-existent tire brand ""` x4 and crashes `0xc0000005` read `0xbb9d31ff` at static `0x5e7036` before Restart (461 MB dump). Evidence `runtime-evidence/gtr1-runtime-load-fail-20261223/`. Fix material-stage layout and tire-brand resolution before retrying GTR1.

**2026-12-23 rF1 Essington converted-track runtime crash (2026-12-23):** do not retry the converted rF1 Essington Long package at static `0x51d61f` without a new hypothesis. Offline package is clean (closure 11,553/11,553, 0 audit problems, 103 GDB keys incl. `PitOrder`/`NumberSharingPit`, valid engine HAT), reaches `PlayerFile::Restart` in ~7 s, then 1 minidump `0xc0000005` read `0x54` at static `0x51d61f` (null monitor slot) with 0 CUBE/material errors. Ruled out: normalized/completed GDB, synthesized GDB, stock AIW, stock CAM, stock or converted Opala car, directory rename `EssingtonLong`, base flag texture names. Passing Goiania/AMS Velopark runs also log the `GenerateOpponents` filter, `Could not find light` and missing `.ani` warnings. Evidence `runtime-evidence/rf1-essington-track-runtime-fail-20261223/`.

**2026-12-23 Reiza projector texture runtime failure (2026-12-23):** do not treat an AMS/SCE package as loaded if trace has `Error creating projector HEADLIGHT` (CUBE error loading tmpvehicle.scn): source CAS `Projector=Headlight` references shared `Vehicles/night_lightfield.tga`, absent from the model root/CAS SearchPaths; before `6355cb74` Opala/StockV8 stopped before `PlayerFile::Restart` (StockV8 also 1 minidump). The converter now copies CAS `Texmap=` files from ancestor roots into the main archive; clean packages PASS. Empty `Non-existent tire brand ""` warnings still occur nonfatally in rF1/RaceRoom/AMS/SCE smokes (loaded with default tires).


**2026-12-23 GTR1 runtime root causes resolved; superseded hypotheses (2026-12-23):** Do not repeat these dead hypotheses: (1) the empty 4th material stage in the stock `M-FPDriver2.gmt` template is normal stock structure (the real `WC_DRIVER_ARMS` load failure was missing `DRIVER_ARMS_MASK.DDS`/`DRIVER_ARMS_BUMP2.DDS` after the stock driver material was reused; source-material conversion removes those refs); (2) adding more CAS `MASFile=` entries or copying sibling team archives does not help GTR1 and triggers GTR2 archive-handle list corruption at 24 entries (`0x63cfec`); (3) `F550_STEERINGWHEEL_B` `0x5e7036` was not geometry/Table A size but template multi-stream mesh flags (`0x20004035`) with a single-stream layout; (4) `ShadowObject=TRUE` failure was not a missing projector shader but legacy boolean syntax missing GTR2's tuple; (5) external `.gtr` resolution alone (`8dddc60f`) was necessary but not sufficient. Current clean GT/Ferrari_550 runtime-load smoke PASS (`gtr1-ferrari-550-runtime-load-20261223/`); NGT `052_SIM_NGT_FERRARI_360.CAR` reaches `PlayerFile::Restart` then hits the existing vehicle/class-dependent static `0x51d61f` monitor-slot crash (do not retry without a new hypothesis). GTR1 material shader/alpha/animation semantics remain simplified to the template chain (opaque/dark glass residual), and full-lap/movement is unproven.

**2026-12-24 RaceRoom Imola runtime attempt 2 — VidMan::Init minidump, unresolved (2026-12-24):** RaceRoom 2 `Imola_2008` package rebuilt clean offline (10,077/10,077 active texture refs resolved, 0 unresolved/unproven stages, 0 missing referenced GMTs, mounted `Misc.gtr` + `Skies_Central.gtr` + `ResolvedTextures.gtr`). Attempt 1 failed before restart with `CUBE error loading TRK ... Error loading mesh file DAY.GMT to memory` because the RaceRoom TRK had no mounted sky MAS; fixed by mounting GDB-region sky archive and hardening audit to count only TRK-mounted shared archives. Attempt 2 (after fix) had 0 CUBE/material/TRK errors but trace stopped at `Game::Init()`/`VidMan::Init()` and produced 1 minidump (563,280,614 B, sha256 `3788614614dc77c90cf943bd5f169090fd488997e2b24ec0c41173708e94bcb4`); no `PlayerFile::Restart`; process remained alive until owned PID killed. No trace error line. Not a missing-texture/material-name failure; cause unknown. Do not retry without a new hypothesis (possible directions: region sky archive mismatch vs stock Imola South, sky/texture compatibility, or other init-time content). Evidence `../gtr2-project-archive/runtime-evidence/rr2-imola-runtime-fail-20261224/`.

**2026-12-24 RaceRoom Imola runtime attempt 3 — same VidMan::Init AV after sky/tiers/flags fixes (2026-12-24):** Pre-registered attempt 3 rebuilt with `Skies_South.gtr` (matches stock Imola; planner claim that Central/South sky archives are identical was disproven by byte comparison) and converter fixes (`normalize_material_tiers`, clear non-stock `0x20000` material flag). Offline closure remained clean. Runtime result unchanged: 0 CUBE/material/TRK errors, trace stopped at `Game::Init()`/`VidMan::Init()`, minidump, no `PlayerFile::Restart`. Crash report extracted before dump deletion: AV read `0x000000D8` at `GTR2.exe+0x216146` (module base `0x110000`). Sky swap and tier/flag normalization did not fix it. Remaining suspects: SearchPath/loose-file pressure (15 SearchPaths, 1592 loose GMTs/305 textures), same-name material stage conflict, banner material name, missing Light blocks, or other init-time content issue; use crash offset for next diagnosis.

**2026-12-27 Kroger v5 HAT-query capture — auto-resume is not usable (inconclusive):** the rebased breakpoint at `0x58053c` auto-resumed into an access violation before `PlayerFile::Restart`; this is debugger perturbation, not a game result. Do not reuse the repeated auto-resume helper or spend the unrun NSR condition under v5. The separate four-wheel updater path is at `0x57f977/0x57f97e`; v2 breakpoints there were rebased correctly but had no hits. See `knowledge/topics/gtr2-runtime-re.md` and `runtime-evidence/kroger-query-capture-20261227/ferrari-control-v5/`.

**2026-12-27 Kroger v6 NSR breakpoint no-hit — invalid rebase, no query conclusion:** the temporary attach wrapper used `min(mapping_start - file_offset)` across GTR2 PE mappings, treating raw file offsets as RVAs. It reported base `0xbe0000`, while the NSR minidump's GTR2 module list gives `0x230000`; both registered breakpoints missed. Do not infer that the per-wheel updater did not execute or that its slot was null/non-null. V6 is closed and both conditions were spent once. A PE-section-aware resolver is now implemented and synthetic-tested (7/7), but has not been validated against v6 because raw map rows were not archived. Reopen only with a fresh registration that archives those rows and independently checks the resolver against that run’s minidump module list. Evidence: `knowledge/topics/gtr2-runtime-re.md` and `../gtr2-project-archive/runtime-evidence/kroger-query-capture-20261227/nsr-105-v6/`.

**2026-12-27 ATLN4 package-only BMP condition — AMBC failure; no archive lookup conclusion:** registered condition A opened `ATLNMAP.gtr`, then logged failed loose `AMBC.BMP` probes and `Error loading global material AMBC` before `PlayerFile::Restart`; no minidump or render. The trace did not establish whether GTR2 queried an archive member first. A separately registered fresh sandbox with only the reconstructed 822-byte `AMBC.BMP` added loose removed the AMBC error and reached Restart, but its screenshot did not show track surface. Treat this as evidence that the loose file changes load outcome, not proof that archive-internal BMP resolution is unsupported or that visible BMP rendering works. The stock `Zhuhai.gtr::SHED1.GMT` `TWRFENCE.BMP` record is not a matched payload control: no archive or loose payload was found in the scanned GTR2Steam tree. Do not generalize either negative to all BMPs. Evidence: `../gtr2-project-archive/runtime-evidence/atln4-bmp-runtime-20261227/`; static error-path limits: `knowledge/topics/gtr2-runtime-re.md`.

**2026-12-29 reconsideration:** a single-variable archive-only control kept AMBC's decoded 822 bytes identical but compressed its type-0 member to 798 bytes. It reached Restart with no AMBC error despite failed loose-file probes; the production writer now reproduces the exact tested archive. This supersedes the package-only load failure as the current ATLN4 archive-encoding outcome, while internal lookup, texture appearance and native-Windows behavior remain unverified. Evidence: `../gtr2-project-archive/runtime-evidence/atln4-ambc-compressed-member-20261229/`.

**2026-12-27 AMS no-AIW missing mesh provenance:** the 119 TRK mesh names missing from four source-no-AIW layout packages (Hockenheim1977: 44, Hockenheim1988: 73, Snetterton200: 1, Snetterton300: 1) are absent from both loose source files and all 12 MAS member tables in their corresponding location roots. The prior title-wide scan found 73/74 names somewhere in AMS, but those occurrences do not establish location ownership. Do not copy same-basename meshes from another AMS location without stronger provenance. Per-layout member-table evidence: `../gtr2-project-archive/conversion-reports/tracks/ams_noaiw_remaining_20261227.json`.

**2026-12-27 SCGT VEGA FNCE02 auxiliary-map bound — parser rejection corrected:** `VEGA.MAS::FNCE02.VRL` has valid vertex/index/UV/face ranges (24 vertices, 48 corners, 12 contiguous quads), but its auxiliary per-vertex map reaches 57. The previous parser compared that field with the distinct corner count and rejected the mesh. No conversion path consumes the map; the parser now retains its zero-origin check without that unsupported upper bound, and a real-member regression pins the measured structure. This supersedes the earlier statement that FNCE02 remains unparsed. No runtime or full 40-layout regeneration evidence is implied yet; see `knowledge/topics/scgt-track-runtime.md`.


**2026-12-30 SCGT car source-image absence claim corrected:** The earlier G01BMWA 16-image sample was incorrectly treated as source-absent. A full emitted-car GMT census found 364 unique active BMP names across 3,417 slots; every name has one exact member in source `Mas/Cmaps.mas`. The converter now packages per-car source-backed images, and an independent audit resolves 3,417/3,417 active slots through CAS-declared local archives. Do not repeat the old car-image absence claim or infer Wine loading from this offline closure. Evidence: `../gtr2-project-archive/conversion-reports/vehicles/scgt-car-material-20261230.imkgft7e/`.

**2026-12-27 SCGT sampled cloudb misses corrected by full package context:** the five-GMT sample reported `cloudb.bmp` unresolved in LIMV4/LIMW4/MOSP4/MOSW4/RMSP4, but serial full material closure across all 40 SCN4 packages resolved every active ref in those five. Do not repeat the sample as evidence of a source-absent cloud asset for those layouts. Full audit residuals are instead `FLGA.BMP`/`FLGB.BMP` in OCT/SEB; no cross-layout substitutions are justified. Evidence: `../gtr2-project-archive/conversion-reports/tracks/scgt_full_texture_closure_20261227.json`; mission record: `docs/current-mission.md`.


**2026-12-27 SCGT shared FLGA cross-map copy is evidence-gated and verified:** this supersedes the first full-closure audit's FLGA residual. Eight source map archives contain the same raw FLGA bytes (1,552 bytes, SHA-256 `bcc184452a6e9c0c93630fa6ef6860106d90da2df0d0cdbd03e9c17931916cbe`); the converter verifies all eight copies and limits insertion to OCT/SEB map outputs. Fresh 40-layout closure resolves all 52 FLGA refs, leaving 16 `FLGB.BMP` refs; no FLGB member exists in the 61 scanned SCGT MAS archives. The five cloudb sample warnings are also superseded by full package closure. Offline reference resolution does not prove runtime BMP rendering. Evidence: `../gtr2-project-archive/conversion-reports/tracks/scgt_full_texture_closure_20261227.json`.


**2026-12-27 F1C `PP916976.TGATEST` is not verified as a valid TGA:** the Austria MAS member has type 20, but its 18-byte TGA-like header claims 124×256×32 bpp (126,976 pixel bytes) while only 6,944 pixel bytes follow. `media_tool.read_tga()` returns a short buffer rather than rejecting it. Do not classify it as a valid texture or infer its test-fixture purpose from the extension/type; keep the census row unclassified until stronger format/semantic evidence exists. Source: `F1C/SeasonData/Circuits/Austria/Austriamap.mas::PP916976.TGATEST`; status: `docs/current-mission.md` N19 entry and `docs/progress-reporting.md`.

**2026-12-27 Race07Complete `audi_r8_hpdriver` has no established role:** the loose file is zero bytes and has no extension. A bounded same-directory search of adjacent non-mesh/non-archive files and common vehicle text/config extensions found no reference to its name. Empty content and filename context do not distinguish a marker, generated placeholder, or stale artifact; keep it `other_unclassified` and do not add a source-role rule. A whole-Race07 search was stopped as too broad for this one record. Evidence: `docs/current-mission.md`, N19 Audi R8 placeholder context check.


**2026-12-27 Superleague texture exact-name gap:** all 30 unique unresolved basenames from the six-layout full-closure sweep were absent from the recursive 59-file Superleague Locations inventory and all 14 MAS member tables. This rules out a same-name source asset in that Locations tree; it does not rule out GTR2-global assets or legitimate semantic aliases. Do not fabricate or cross-layout-copy textures. Exact-name scan of the stock GTR2 target corpus also found none in 3,985 files / 630 `.gtr` archives. Reconsider only with semantic-alias or runtime lookup evidence. Evidence: `../gtr2-project-archive/conversion-reports/tracks/superleague_source_texture_gap_inventory_20261227.json`; full closure: `../gtr2-project-archive/conversion-reports/tracks/superleague_full_material_closure_20261227.json`.


**2026-12-27 Top Race Baires stage-map candidates do not match:** after a fresh disposable conversion, applying `gsc_stage_compat.apply_stage_compat()` to every generated GMT in memory changed zero members and zero fields. Existing shape/level guards rejected both Baires closure labels. Do not bypass those guards or apply these map entries by name alone. Reconsider only with a matching shape or new validated target evidence. Scratch output was removed; archived baseline closure is `../gtr2-project-archive/conversion-reports/tracks/toprace_baires_full_closure_20261227.json`.

**2026-12-28 Top Race 2009 full-family closure remains material-partial:** all 24 layouts parse 27,488/27,488 referenced GMTs, but 16,188/133,733 active texture slots remain unresolved and 23 layouts have unproven shader stages, including 10 stage-2 occurrences. The misses are three exact basenames; this closure sweep does not establish their corpus-wide source absence or a semantic alias. Do not apply the rejected Baires stage maps by name alone, and do not synthesize textures. Runtime acceptance remains separate. Evidence: `../gtr2-project-archive/conversion-reports/tracks/toprace_family_full_material_closure_20261228.json`.

**2026-12-28 Top Race exact texture names absent in scoped corpora:** the full Top Race Locations tree (185 files, 15 MAS archives/23,581 member records) and stock GTR2 GameData (3,868 files, 623 GTR archives/36,174 member records) contain no exact case-insensitive member or loose-file match for `GRASS_MULTI_BAHIA.TGA`, `PPPFLASHX0.DDS`, or `raindrop0.DDS`; all scanned archives parsed. This rules out same-name payloads in those scopes only; semantic aliases and runtime resolution remain untested. Do not fabricate textures. Evidence: `../gtr2-project-archive/conversion-reports/tracks/toprace_texture_exact_name_inventory_20261228.json`.


**2026-12-27 TC 2000 Chaco exact-name texture gap:** `PPPFLASHX0.DDS` is referenced four times by animated-light materials, but no case-insensitive exact basename exists among 938 TC2000 source files/34 MAS archives or 3,985 stock GTR2 files/630 `.gtr` archives. Semantic aliases and runtime lookup were not tested; do not synthesize a payload. Evidence: `../gtr2-project-archive/conversion-reports/tracks/tc2000_chaco_texture_gap_inventory_20261227.json`; closure: `../gtr2-project-archive/conversion-reports/tracks/tc2000_chaco_full_closure_20261227.json`.

**2026-12-28 TC 2000 full-family material closure:** the initial archived closure had all 24 N28 layouts parse 30,659/30,659 TRK-referenced GMTs, with 12,730/123,822 active texture slots unresolved across 25 exact names; and 23 layouts have unproven shader-stage occurrences (22 have both texture and shader residuals). `raindrop0.DDS` accounts for 12,418 slots in 12 wet layouts; `PPPFLASHX0.DDS` accounts for 80 slots in 22 layouts. The later complete exact-name inventory found four residual names in the full source product, while the other 21 were absent from that source scope; none of the 25 occurs in stock GTR2. Semantic aliases and runtime lookup remain untested. No replacement/family promotion. Evidence: `../gtr2-project-archive/conversion-reports/tracks/tc2000_family_full_material_closure_20261228.json` and `tc2000_texture_exact_name_inventory_20261228.json`.

**2026-12-28 TC 2000 exact-name inventory and initial resolver probes (superseded in part by the family reconciliation below):** a complete scan parsed all 34 MAS archives / 23,604 members in 938 TC 2000 product files and all 623 stock GTR archives / 36,174 members in 3,868 GTR2 files. Four of the 25 residual names exist exactly in TC 2000 (`ROADVERDE.TGA`, `ROAD_GRILLA.TGA`, `ROAD_LISO.TGA`, `ROAD_MAIN.TGA`); the other 21 have no exact source match, and none of the 25 occurs in stock GTR2. The isolated SanMartin rebuild had no `ROADVERDE` residual and applied 16 package-local same-stem DDS remaps; the later 24-layout comparison showed the six `ROADVERDE` slots were in Cabalen, correcting the initial attribution. A fresh ElZonda baseline reproduced 3/5/8 slots for the three Santiago assets; the resolver copied those three source members exactly but also remapped 31 unrelated fields. `fallback_map={}` does not disable package-local extension remaps. The initial probes established why the default resolver could not be enabled family-wide; subsequent exact-source-only mode tests and family reconciliation are recorded below. Evidence: `../gtr2-project-archive/conversion-reports/tracks/tc2000_texture_exact_name_inventory_20261228.json`, `tc2000_sanmartin_source_texture_resolution_probe_20261228.json`, and `tc2000_elzonda_source_texture_resolution_probe_20261228.json`.


**2026-12-27 Copa Taruma exact-name texture gap:** `flagbi.dds` is referenced twice in the Taruma package but no case-insensitive exact basename was found among 718 Copa source files/50 MAS archives or 3,985 stock GTR2 files/630 `.gtr` archives. Semantic aliases and runtime lookup remain untested; do not fabricate a payload. Evidence: `../gtr2-project-archive/conversion-reports/tracks/copa_taruma_texture_gap_inventory_20261227.json`; closure: `../gtr2-project-archive/conversion-reports/tracks/copa_taruma_full_closure_20261227.json`.

**2026-12-28 Copa full-family material closure remains partial:** all six layouts parse 6,809/6,809 referenced GMTs, but 376/56,717 active texture slots remain unresolved across seven basenames, and all six have unproven shader stages including 13 stage-2 occurrences. Five layouts have texture residuals; Velopark has shader-only residuals. The eight `flagbi.dds` slots in Goiania and Taruma match a prior source/stock exact-name absence scan; other names are not classified absent. Do not fabricate textures or infer semantic aliases. Evidence: `../gtr2-project-archive/conversion-reports/tracks/copa_family_full_material_closure_20261228.json`.

**2026-12-28 Copa exact-name inventory and selected exact-source-only probes:** all 35 Copa Locations MAS archives / 13,810 member records and 623 stock GTR2 archives / 36,174 records parsed. The unique source payloads `GRASSBLADE.DDS`, `STARTLIGHT_GANTRY.DDS`, and `C_PITBUILDING_CEMENT.DDS` cleared 148/2/4 slots in the three selected packages with zero field remaps; 3,545/3,545 referenced GMTs parsed with zero structural/material audit problems. `FLOODLIGHT_GLOW.DDS` is not safe for exact-only selection because three Copa members have different payload hashes; it remains unresolved. `FENCEPOLE_S.DDS` and `RMBLA_S.DDS` have no Copa source match; the stock corpus has multiple non-identical `RMBLA_S.DDS` payloads, so no cross-track choice was made. `flagbi.dds` remains covered by the prior absence result. The six-layout full closure was not rerun; 56,495/56,717 is arithmetic only, assuming the other three packages are unchanged. Shader residuals and runtime remain separate. Evidence: `../gtr2-project-archive/conversion-reports/tracks/copa_texture_exact_name_inventory_20261228.json` and `copa_exact_only_material_probes_v2_20261228.json`.


**2026-12-27 AMS Velopark2 `CEMENT_NATURAL.DDS` is not a safe cross-layout carryover:** 102 active refs are unresolved in Velopark2. Exact-name scan found 32 copies in 258 AMS Locations MAS archives, but they span 21 SHA-256 payloads and none is in Velopark; the stock GTR2 corpus has no exact name across 3,985 files/630 `.gtr` archives. Do not copy a convenient same-name variant without material provenance or semantic evidence. Evidence: `../gtr2-project-archive/conversion-reports/tracks/ams_velopark2_texture_gap_inventory_20261227.json`; closure: `../gtr2-project-archive/conversion-reports/tracks/ams_velopark2_full_closure_20261227.json`.

**2026-12-29 RaceRoom 2 Hockenheim mesh absent from source:** all three Hockenheim layouts reference `3d_l_people48.gmt`, but the Hockenheim source root and a complete basename scan of all 12,247 files under the RaceRoom 2 `GameData/Locations` tree contain no matching file; the source tree has no MAS/GTR archives. The converted packages therefore retain one missing mesh each. Do not copy a same-name mesh from another layout or product without provenance. Reconsider only if a new, correctly attributed Hockenheim source payload or archive becomes available. Evidence: `rr2_exact_residual_provenance_20261229.json` and the three `rr2_hockenheim_*_full_closure_20261228.json` reports under `../gtr2-project-archive/conversion-reports/tracks/`.

**2026-12-29 RaceRoom 2 residual textures have no safe exact-source addition:** after exact-only probes, 1,681 active refs remain unresolved across 39 names in five layouts. A full exact-basename inventory of all 12,247 RaceRoom 2 Locations files found only four names (`flaggor_1.dds`, `flaggor_2.dds`, `flaggor_3.dds`, `structure_tents_01_c.dds`), each with multiple byte-distinct source payloads; none is safe for exact-only selection. Stock GTR2 contains three exact `driver_arms*.dds` payloads used by 831 of the residual slots, plus `marbles.dds` with conflicting stock payloads but zero active unresolved slots in the five audits. The other exact residual names are absent from both inventories. Do not select an ambiguous source/stock payload or assume global stock-archive visibility. Reconsider the four source names only with provenance that disambiguates their payloads; examine stock shared-archive visibility separately before any packaging change. Evidence: `rr2_remaining_texture_provenance_20261229.json` and `rr2_exact_texture_probe_20261229.json` under `../gtr2-project-archive/conversion-reports/tracks/`.

**2026-12-28 TC 2000 exact-only family reconciliation:** a registered serial rebuild matched all 24 archived per-layout unresolved-name maps, parsed 30,659/30,659 referenced GMTs with zero missing meshes/parse errors, and made zero field remaps. It added 10 exact source members across Cabalen dry/wet and ElZonda dry/wet, resolving 80 slots; aggregate is now 111,172/123,822 resolved with 12,650 residual slots across 21 names. The earlier isolated SanMartin discrepancy was an attribution error: six `ROADVERDE.TGA` slots are in Cabalen, none in SanMartin. Remaining texture and shader residuals still block family promotion; no runtime test was performed. Evidence: `../gtr2-project-archive/conversion-reports/tracks/tc2000_exact_only_family_reconciliation_20261228.json`.

## 12. Gothenburg pit-assignment diagnostic v2 blocked by occupied shared runtime slot (2026-12-28)

The one-shot registration's final guard found an active GTR2 runtime outside
this task's ownership. Private process details were inaccessible. No attach,
signal, launch, or other action against that runtime occurred; the task-owned
Xvfb display was stopped. The v2 registration is still unlaunched and has
consumed zero attempts. This is an environmental block, not evidence about the
pit lookup or any breakpoint. Do not retry until the shared slot is idle and
the exact registered input, Wine, display, free-space, and process checks pass.
The first registration's separate base-validation failure also remains a
negative diagnostic result; do not repeat it. See `docs/current-mission.md`,
`docs/format-findings.md`, and `knowledge/topics/gtr2-runtime-re.md`.

## 13. Gothenburg pit-assignment debugger v2/v3/v4 outcomes (2026-12-28)

V2 first encountered an unrelated active GTR2 process at the shared one-instance guard. After the slot was idle, the same registered wrapper reached its runner, which failed before starting GTR2 while writing the task-owned sandbox `Shovas.PLR` (owner mode `0444`). No GDB or breakpoint ran. V3 used a guarded temporary owner-write permission and restored the original bytes/hash and mode exactly. Its GTR2 session reached `PlayerFile::Restart` and rendered, but GDB stopped before site-byte checks because PE `.text` RVA `0x1000` was absent from the exact-path map list. V4 searched all parsed process maps and got the same empty result. Both v3/v4 sessions repeated `No pit-spot assigned`, had zero minidumps/CUBE errors, and reported speed/gear zero; this is not movement or pit-in evidence. Neither breakpoint was installed and no lookup result was captured. The mapping cause remains unknown. Do not repeat these registrations or infer that the source GDB/PitGroup is the cause. Reopen with a fresh registration that captures and independently reconciles the full live PE mapping before call-site validation. Evidence: `../gtr2-project-archive/runtime-evidence/pit-assignment-gothenburg-breakpoint-v2-20261228/`, `...breakpoint-v3-20261228/`, and `...breakpoint-v4-20261228/`.

**2026-12-29 Stock TALENT archive references do not establish track visibility:** a bounded inventory examined 34 stock TRKs, 57 car CAS files, 84 location archives (29,697 members), and parsed 13,528 track GMTs. No TRK mounted `Teams/TALENT.GTR`; all 57 stock car CAS files did. No parsed stock track GMT referenced `driver_arms.dds`, `driver_arms_bump2.dds`, or `driver_arms_mask.dds`; there were zero archive/GMT parse errors. This establishes only the scoped car-package mounting pattern, not engine-wide track lookup. The 831 RaceRoom 2 active slots remain unresolved; do not add a TALENT mount or claim visibility from payload presence. Reconsider only with a track-specific mount/use example or runtime evidence directly establishing lookup behavior. Evidence: `rr2_stock_shared_archive_visibility_20261229.json` under `../gtr2-project-archive/conversion-reports/tracks/`.

**2026-12-29 RaceRoom 2 root archive placement and unscoped source additions were false closure evidence:** initial exact-only probes found 1,957 resolvable slots but placed `ResolvedTextures.gtr` at a location root that selected nested Hockenheim TRKs did not mount; Nurburgring's flat TRK also does not search its root. A follow-up archive under the searched `Textures`/`TEXTURES` directory exposed two audit/resolver assumptions: the full-closure texture index skipped nested content archives, and resolver calls from an archive directory with no TRK missed selected stock mounts and scanned unreferenced GMTs. These could respectively undercount 312 National slots or copy stock-covered/unreferenced source textures. The production packager now uses each selected TRK's SearchPath, mount inventory and mesh references; five fresh packages re-audited at 58,059/59,740 with exact retained-member readback. Do not use the old root-archive probes as runtime visibility evidence. Reconsider runtime lookup only with a controlled Wine test of these fresh packages. Evidence: `rr2_exact_source_packager_five_layout_20261229.json` and distinct stopped-case reports under `../gtr2-project-archive/conversion-reports/tracks/`.

**2026-12-29 ATLN4 stock unlit single-BMP road-material variant did not reveal road:** A preregistered full-copy Wine cell changed only `atln.gtr::TRK10.gmt` material 0 to stock GTR2 Hockenheim `BIGSTAND02.GMT` material 8's `L0NOLIGHTING/L1DIFFUSET0/L2USEVERTEXPIXEL` profile, retaining `ROADA.BMP` and exact geometry/AIW. Independent 465-member readback found only that 1,144-byte material span changed. The variant reached Restart with Ferrari telemetry, unchanged HAT size, three changed cameras and zero minidumps/material errors, but the nose views still showed 100% near-black lower-center ground. Do not repeat this same profile variant or claim a general BMP/shader result. Reconsider material edits only with a fresh discriminator of BMP lookup versus scene/draw visibility or a different profile supported by evidence. Evidence: `../gtr2-project-archive/runtime-evidence/atln4-road-material-variant-20261229/`.

**2026-12-29 SCE/AMS four-case full-material pilot source gaps and shape no-go:** SCE Ortona1 and SalvadorStockCar and AMS Velopark1 and Caruaru all rebuilt with nonempty scenes, zero converter/structural problems and all 653/883/997/653 referenced GMTs parsed, but resolved only 6,166/6,208, 8,018/8,108, 8,089/8,191 and 6,031/6,079 active texture slots respectively. Ortona's 42, Salvador's 90 and Caruaru's 48 unresolved slots name textures absent from their location's source archives; same-name siblings have ambiguous or no provenance. Velopark1's 102 `CEMENT_NATURAL.DDS` slots repeat the already classified Velopark2 102-slot gap and 21-payload-hash ambiguity. Do not copy a convenient same-name asset across locations or repeat Velopark source scans without new attribution. Ortona `TERRAINV2EUD` has the same nine-texture `[[1,1],[2,7],[0,0]]` shape as documented no-go `TERRAINV2E`; no exact target mapping is proven, so do not rename it to an eight-slot shader. Stage-sequence warnings have no bounds/capacity overflow and do not justify heuristic reordering. Reconsider with attributable source assets or a validated exact-shape shader model. Evidence: `../gtr2-project-archive/conversion-reports/tracks/{sce_ortona1,sce_salvadorstockcar,ams_velopark1,ams_caruaru}_full_material_closure_20261229.json`.

**2026-12-29 ATLN4 SCGT group unwrapping did not reveal road:** A private TRK-only variant removed exactly ten source `Group=~atlndb*` name/open/close wrappers; all 432 ordered mesh refs, instances, mounts and other TRK lines were preserved. In one preregistered full-copy Wine run, Restart/HAT/Ferrari telemetry and three changed cameras reproduced with no minidump/material error, but the nose views still had 100% near-black lower-center ground. Do not add group stripping/unwrapping to the SCGT converter on this evidence or repeat this variant. Reopen only with a different discriminating render-state/lookup control. Evidence: `../gtr2-project-archive/runtime-evidence/atln4-group-unwrapped-20261229/`.
**2026-12-29 Volvo reflective scaffold and Chayka fence shader residuals:**
The prior Gothenburg `L0SKYMAPT0` and `L2BUMPCMAPSPECMAPT0` warnings were
false catalog negatives: both names exist in stock `gfx.gtr`, and the audit
now recognizes them. The remaining `L2DIFFUSET0REFLECT` on two scaffold
materials has no stock definition; a one-texture `L2DIFFUSET0` replacement
has compatible slot count but unproven reflection behavior. Chayka's
`grdr_fence_01.gmt` DX9 stage sequence conflicts with stock `L2SPECULART0`
roles in the original decrypted source and converted bytes; swapping records
would disturb an L1 specular-power slot. Do not apply a guessed remap or
reorder. Reconsider with an exact shader-equivalence proof or a targeted
controlled render that discriminates the affected material. Details:
`knowledge/topics/volvo-track-materials.md`; re-audit:
`../gtr2-project-archive/conversion-reports/tracks/volvo_stock_gfx_catalog_reaudit_20261229.json`.

**2026-12-29 AMS/SCE converted-pair full laps stopped at first-gear engagement:**
Fresh, hash-registered Wine Level 5 gates passed for AMS Velopark + Opala
Rafael Ribeiro and SCE Goiania + StockV8 Diego Nunes, but the common driver
stalled both cars at the first gear change (1,010→277 and 866→117 rpm).
Neither reached sustained movement or `LAP COMPLETE`; both had zero dumps,
CUBE errors, frozen events and unresolved telemetry events. Do not repeat
either unchanged full-lap condition, blame the AIW route, or edit source-
preserved engine/clutch values from this evidence. SCE's `Bad engine launch
range` warning was also present in its earlier Level 5 pass and remains a
separate lead. Reopen with the registered short neutral/fully clutched
first-gear telemetry probe to locate RPM collapse before/after release;
then make a bounded driver change only if the input-timing hypothesis survives.
Evidence: `../gtr2-project-archive/runtime-evidence/ams-velopark-opala-level6-20261229/`
and `../gtr2-project-archive/runtime-evidence/sce-goiania-stockv8-level6-20261229/`.

**2026-12-29 AMS launch-probe controls remain inconclusive:** The first
50 ms control loop aliased its 20 Hz throttle pulse; measured throttle was
zero during clutch release. A separately registered 10 ms control probe
held first gear at 3,003 rpm with clutch fully in and proved measured
throttle rose to 1.0, but its own high-RPM throttle-off command triggered
an unconditional dropout guard at 5,504 rpm. Measured clutch never fell
below 1.0 and motion was 0.03 m. Do not reuse either probe unchanged or
interpret its abort as a converter-physics failure. Reconsider with a new
condition whose guard separates commanded throttle-off from lost input and
whose clutch release is confirmed in telemetry. Evidence:
`../gtr2-project-archive/runtime-evidence/ams-velopark-launch-probe-20261229/`
and `../gtr2-project-archive/runtime-evidence/ams-velopark-launch-probe-corrected-20261229/`.

**2026-12-29 RF1 Essington legacy harness path is not material-closed:**
The 2026-12-16 `rf1_whole_game` 3-GMT sampled `clean` report cannot support
full material closure. A fresh 592/592-GMT full audit of that path resolves
185/11,559 active slots; every one of 136 missing texture basenames
(11,374 slots) has an exact-stem DDS member in Essington's source MAS
archives, but none has the TGA/BMP extension named in the old GMT material.
This rejects the hypothesis that those 136 names are absent source data.
The separate `track_to_gtr2.build` fixed6 package had 11,553/11,553
closure on 2026-12-23, so keep the paths and denominators distinct.
Reconsider the legacy-path result only after an exact-stem, source-backed
field-remap or current-converter routing fix and a fresh full audit.
Evidence: `../gtr2-project-archive/conversion-reports/tracks/harness_rf1_essington_long_full_material_20261229.json`
and `rf1_essington_fixed6_audit_20261223.json`.

**Superseded by the source-backed whole-game postpass (2026-12-29):**
The old 185/11,559 result describes only the prepatch output. The patched
Essington whole-game path resolves 11,559/11,559 active refs, and the
16-root/39-layout sweep resolves 309,852/309,852 layout-instance active
refs. Do not re-investigate missing TGA/BMP files as a source-asset gap.
Twenty-seven layouts still have shader diagnostics; Jacksonville has three
two-slot `WIRES` materials remapped to a one-slot stock shader. Reconsider
texture provenance only if a new source archive or mount context invalidates
the same-stem byte-identity control. Evidence:
`../gtr2-project-archive/conversion-reports/tracks/rf1_whole_texture_sweep_aggregate_20261229.json`.

**2026-12-29 Jacksonville specular-stage substitution rejected:** RF1
`coreshaders.mas::SPECULAR.GFX` defines `L0SpecularMapT0` as a two-stage
diffuse/specular-map shader; target `gfx.gtr` comments it out. Target
`L0SpecularT0` has one diffuse stage and `L0SpecularT0xT1` has two diffuse
stages; none of the 115 active target shader definitions has exactly two
stages including `SpecularMap`. Do not replace the source name with either
stock candidate merely to clear the unproven-name audit. Reconsider only
with a tested compatible shader implementation or controlled runtime
evidence establishing acceptable fallback/fidelity. The 23 retained source
occurrences remain explicit review items.

**2026-12-29 RaceRoom1 Hockenheim residual texture name substitutions
rejected:** The four remaining names (`GENERIC_TRUCK_01.DDS`,
`VEHICLE_LIFT_01.DDS`, `ROAD1_B.TGA`, `ROAD1_S.TGA`) have no exact filename
or same-stem DDS in the 6,756-file source title. None has an exact filename
in 3,868 stock GTR2 GameData files (623 archives inspected). Similar truck,
lift, and road images are not proven equivalent; the latter have multiple
different stock payloads outside Hockenheim's mounts. Do not rename these
76 active-reference layout instances merely to clear the audit. Reconsider
only with exact source bytes, a unique compatible mounted asset, or
controlled visual/semantic evidence. See `docs/current-mission.md` RaceRoom1
four-name discriminator and the archived Hockenheim material reports.

**2026-12-29 GTR1 Estoril exact-copy-only and template-image-slot assumptions rejected:** An exact-source-only copy pilot added zero members and changed zero fields while 370 distinct legacy image names remained unresolved; the source DDS members already existed under different extensions. The earlier GTR1 material writer also replaced both stock procedural `MATH` sentinel fields with the primary image, creating 2,215 shader sequence mismatches in the Estoril prechange full audit. Preserve the stock `MATH` fields and require a unique DDS member in the selected source TRK's mounts before an exact-name field rewrite. This is filename/role closure only: the source material shader and 133 Estoril three-texture source materials remain unproven, and 447 active Estoril slots remain unresolved after the repair. Evidence: `gtr1_estoril_exact_source_full_material_20261229.json`, `gtr1_estoril_mounted_dds_provenance_20261229.json`, and `gtr1_estoril_mounted_dds_full_material_20261229.json` in the sibling track-report archive.

**2026-12-30 GTR1 duplicate-GMT archive-order assumption rejected:** Six of 14 selected location roots mount archives with repeated referenced GMT basenames. The 37 Anderstorp source pairs all differ; exact converted-byte comparison across 18 TRKs admitted 1,351 per-TRK identical occurrences, while 1,442 divergent occurrences remain withheld. The HAT extractor's first-TRK-order rule is not a verified GTR2 loader rule. Do not use archive order or the package-wide auditor's first match to claim full strict material closure for divergent names. Exact converted-payload equality is now used for safe deduplication; reconsider the remaining divergent names only with controlled loader-precedence evidence. See `gtr1_strict_mounted_closure_20261230/aggregate.json` and per-root collision hashes in the sibling archive.

**2026-12-30 GTR1 multi-texture ordinal mapping not established:** Estoril,
Anderstorp and Barcelona source GMT samples support 84-byte texture records
for two/three-texture material spans, but neither count nor ordinal index
identifies source shader roles. The stock GTR2 target template's image stages
are diffuse/specular/bump. Do not route GTR1 record 1/2 to specular/bump
solely by position or claim that Estoril's 447 and the family's 6,456
unresolved active slots are caused by the omitted source records. Reconsider
only with source shader/slot evidence or a controlled consumer comparison.
Evidence: `conversion-reports/tracks/gtr1_multitexture_grammar_20261230/
report.json` in the sibling archive.

**2026-12-30 GTR1 Ferrari_550 short probe did not test loaded-clutch motion:**
The selected converted Ferrari passed the Wine Level 5 gate and held first
gear, but its first eight-second guarded clutch-release phase ended after
about 0.15 m drift. Measured clutch never fell below 0.875: only 22/160
release samples had throttle both commanded and measured on, so the
six-second effective release ramp accumulated just 1.055 s. This rejects
the inference that a failed >3 m launch here proves car physics or AIW
failure. Reconsider with an independently registered control profile that
actually reaches a substantially engaged measured clutch while retaining
RPM, input-feedback and stall guards; do not infer Level 6 from a short
probe. The exact executed runner bytes match the preregistered SHA-256 in
`run_launch_probe_executed.py`. See
`runtime-evidence/gtr1-f550-launch-probe-20261230/run1/`.

**2026-12-30 GTR1 exact-name source carryover explanation rejected for
remaining track texture slots:** A read-only survey reconciled all 6,456
unresolved package-union active slots across 14 location roots. Zero
residual names have an exact image member in their selected source TRK
mounts. Nine roots also have retained output mount lists: their 3,945 slots
are absent from the checked stock shared archives; stock visibility for
2,511 slots in five older roots remains unverified. Spa's five TRK variants
show no exact-name availability difference. Source tables contain a
different-extension same-stem image for 5,880 slots, but the undecoded
source material roles do not prove those images are interchangeable.
Do not add an exact-name carryover or guess extension substitutions to
clear these residuals. Reconsider with source-role decoding, exact selected
mount payload semantics, or controlled runtime/visual evidence. The
separate 1,442 divergent-GMT per-TRK occurrences are outside this
package-union denominator. Evidence:
`gtr1_residual_provenance_survey_20261230/report.json` in the sibling
track-report archive.

**2026-12-30 GTR1 Ferrari low-duty launch control did not reach neutral
RPM target:** A separately registered Wine condition used a 3,700–4,300 RPM
controller with 0.25–0.40 throttle pulse duty. It reached GTR2
`PlayerFile::Restart` and a nonblack drive view with no dump/CUBE error,
but in 120 neutral-target samples measured throttle never exceeded 0.25
and RPM never exceeded 1,752.4. First gear and clutch release were never
attempted; 0.0 m motion is a control-limit result, not a car/physics
failure. Do not repeat the same low-duty band. The prior 0.55-duty probe
did reach launch RPM but never lowered measured clutch below 0.875; a
future attempt requires a fresh immutable, registered controller combining
evidence-backed sufficient neutral throttle with a distinct safe clutch
release law. Evidence: sibling archive
`runtime-evidence/gtr1-f550-clutch-discriminator-20261230.069vgjv4/`.

**2026-12-30 GTR1 Ferrari stepped-duty neutral acquisition over-rev:** The
third registered short Wine condition started at duty 0.40 and stepped by
0.01/0.25 s, capped at 0.50, with a measured 3,700–4,300 RPM and throttle
>0.30 acquisition gate. At duty 0.47, RPM climbed from 1,706.5 to 5,824.5
in 0.251 s despite physical throttle-off above 4,300; the hard >5,500 guard
stopped before first gear. All 56 CSV rows were neutral, max displacement
0.001 m; clutch was never tested. Do not repeat fixed/stepped digital duty
in this range or infer a vehicle-physics defect. A future condition needs a
distinct, registered analog or predictive controller that demonstrates a
stable measured neutral gate before any clutch interpretation. Evidence:
`runtime-evidence/gtr1-f550-throttle-acquisition-20261230.wb78be0b/` in
the sibling archive (`outcome_review.json`, telemetry CSV, trace).

**2026-12-30 Lexus LISF #1 rising-duty neutral launch did not test
movement:** The exact converted Lexus/Orchard pair repeated Wine Level 5
without a new dump or blocking loader error. A registered 20 Hz digital
throttle condition raised duty from 0.20 to 0.41; 108 neutral-target samples
and 216 physical input transitions showed a brief measured throttle peak
of 0.525 and RPM peak of 955, then idle near 818. The neutral RPM gate
was not reached, so first gear, clutch release and movement were never
attempted. This rejects interpreting zero movement as a vehicle or track
physics failure and bars repeating the same rising-duty condition. A
separately registered neutral-only fixed-duty input transfer test or a
different actuation method would be needed before a guarded gear/clutch
trial. Evidence: `runtime-evidence/
lexus-controlled-launch-20261230.6pb8MsN4/` in the sibling archive.

**2026-12-30 F1 2002 Ferrari + Hungary normal-output pair stops before
session load:** The registered one-shot Wine 11.22 run of the fresh,
offline-audit-clean converted pair failed after `Options::Setup`, before
`Game::Init`, selected Ferrari CAS init, Hungary HAT or `PlayerFile::Restart`.
One minidump records static PE VA `0x4bfa20` (RVA `0xbfa20`, loaded base
`0xb30000`, runtime EIP `0xbefa20`, ECX=0); no material/CUBE loader error
preceded it. The four empty tire-brand warnings also occur in successful
controls. This matches the earlier F1 2001 Arrows signature and suggests an
ARMS/CATSTEER lookup issue: the selected CAS has `Instance=ARMS` but its
source/converted arm mesh has `FERRARI_ARMS`, not `CATSTEER`. The new dump's
caller was not retained, so this remains a hypothesis. Do not repeat the
identical package or change tyres based on this result; use a separately
preregistered one-variable ARMS diagnostic and source-backed target material
semantics before a converter edit. Evidence:
`runtime-evidence/f12002-ferrari-hungary-20261230.BdNBZC/run1/` in the
sibling archive.

**2026-12-30 F1 2002 ARMS-only diagnostic advances but still fails:** A
separately registered one-line private CAS rename to `F1_ARMS` passed the
menu-stage `0x4bfa20`, entered `Game::Init`, loaded the selected Ferrari CAS,
and built a nonempty Hungary HAT. It then crashed before
`PlayerFile::Restart` at static `0x44b748` in `DynMan::Restart` (EAX=0,
write to `0xb0`), with no drive view/telemetry. Stock-PE disassembly ties
the null to a `fuel_tank` body lookup; source `.pm` and emitted `.sp` are
byte-identical and lack both `fuel_tank` and `driver_head`. The first
condition's original CAS was restored. Do not call the rename a production
fix or the pair a Level 5 PASS. A target-standard two-body SP diagnostic
with all other inputs fixed is the reconsideration condition. Evidence:
`runtime-evidence/f12002-arms-cas-diagnostic-20261230.t0gcj29c/` in the
sibling archive.

**2026-12-30 F1 2002 target-body diagnostic advances but pair still
fails:** Holding the private `F1_ARMS` CAS diagnostic fixed and adding only
the two stock-standard `fuel_tank`/`driver_head` body records to the copied
SP advanced past `DynMan::Restart` and reached `PlayerFile::Restart` with
selected CAS, fresh Hungary HAT and 98.92% nonblack monitor. It then
minidumped at the already known `0x51d61f` monitor-slot null read before a
drive view/telemetry. The one-shot is spent; original CAS/SP/PLR restored.
Do not repeat this exact pair merely to rediscover `0x51d61f`, and do not
claim Level 5 from reaching Restart. The body gap is a separable target
compatibility issue; a reusable PM→SP fix can be tested offline, while
monitor-slot work requires a distinct evidence-backed discriminator.
Evidence: `runtime-evidence/
f12002-sp-target-bodies-diagnostic-20261230.qnqgde6h/` in the sibling
archive.

**2026-12-30 GTL stock truck source-fidelity limit:** all 15 source
`teammaps.gtl` `OBJ_TRUCKA/B*.DDS` payloads differ bytewise from the
same-named stock GTR2 `TeamMaps2.GTR` members. The opt-in stock alias closes
162 filename lookup slots offline, but cannot prove source-image fidelity.
The nine Donington/Hockenheim non-truck residual slots have no exact or
same-stem image member in their selected location/shared source or target
archive tables; do not fabricate a substitute. Spa's one `NIGHT.TGA` has a
separately identified identical source/stock `NIGHT.DDS` under its mounted
stock sky archive. Reconsider the nine only with new source provenance or
verified semantic mapping; reconsider Spa with a bounded stock-sky alias
that preserves the exact-name and mount guards. Evidence: GTL family
reports under `conversion-reports/tracks/gtl-full-closure-20261230.l8rjfzl3/`
in the sibling archive.

**2026-12-30 SCGT G01B first Wine cell failed before Restart, cause open:** The selected converted G01B CAS loaded on stock Anderstorp and a fresh 1,896,710-byte HAT was built, then GTR2.exe access violated on read `0x8c` at static PE VA `0x5d0f43` before drive/telemetry. The trace reported unknown `G01B_TIRES` and missing `G01B_ENGINE.ENG`; generated HDC names differed from emitted `G01B.tyr`/`G01B.eng`. The converter now corrects the three HDC basename fields for all 56 cars, with all other package files byte-identical and offline material closure unchanged. These reference defects do not yet prove the crash cause. Do not classify the family as Wine Level 5 or repeat the spent registration. Reconsider with one fresh exact-hash corrected-package run; if the same crash persists after warnings clear, investigate a distinct first divergence or pivot. Evidence: `../gtr2-project-archive/runtime-evidence/scgt-g01b-stock-20261230.PzcMgF/` and `../gtr2-project-archive/conversion-reports/vehicles/scgt-car-hdc-refs-20261230.TcmXUR/`.

**2026-12-30 SCGT G01B corrected-HDC rerun rejects missing stems as a sufficient crash explanation:** A fresh registered Wine condition selected G01B and stock Anderstorp, built the stock HAT, and produced zero G01B tire/engine missing-reference warnings, yet crashed before Restart at the same static PE VA `0x5d0f43` (RVA `0x1d0f43`, read `0x8c`). It had one minidump and no drive/telemetry. Prefix registry hashes changed between conditions; do not claim exact one-variable causality. Do not repeat either spent condition. Reconsider this runtime branch only with a new discriminator for the null owner at the fault site, source-to-target physics/scene mapping, or an independent passing control. Evidence: `../gtr2-project-archive/runtime-evidence/scgt-g01b-hdc-fixed-20261230.VZErE1/`.

**2026-12-30 F1 2001/2002 flat co-install collision and qualified-folder limit:** A 28-root dry run found exactly 12 duplicate `Teams/<team>` destinations and installed nothing. Private title-qualified full-copy staging enabled an offline install/audit of 28 roots, 58 cars and the Austria/Hungary tracks with zero folder conflicts and zero reported package problems, but the titles still share 15 casefold `.car` and 15 `.cas` basenames; a global UI/loader lookup might conflate them. The scratch tree also lacks stock global metadata/class GDB coverage. Do not use `--replace` to hide flat collisions or infer runtime co-selection from the qualified-folder audit. Reconsider with a registered two-title UI/loader discriminator and verified metadata wiring. The Austria source track fallback initially requested 22 active `RMBLA.TGA` slots while only stock `RMBLA.DDS` was shipped; a guarded exact-template correction now closes 966/966 refs without claiming its pixels match source `RMBLA.BMP`. Evidence: `../gtr2-project-archive/conversion-reports/install/f1-cross-title-20261230.couga4xi/`.

**2026-12-30 F1 2001/2002 CAS image-name collisions remain unresolved:** Full selected-CAS audits of all 28 retained roots found 55 ambiguous active image slots per title: FIA `TREAD.BMP` 32, School_Arrows `BLACK.BMP` 16, School_Minardi `BLACK.BMP` 7. In each case the selected CAS mounts both CMAPS and TEAM archives carrying distinct image payloads with the same basename. The source material field contains no archive identity; CAS mount order alone is insufficient proof of GTR2 lookup precedence or intended tyre/black-image choice. Do not deduplicate, rename, or choose a winner on this evidence. Reconsider only with authoritative loader precedence or a targeted runtime/material-source discriminator, then preserve source hashes and scope any correction to the proven context. Separate Benetton 2001/Renault 2002 mounted-inventory `BENBODY.BMP` misses occur only in unselected pit GMTs; the exact image name is absent from all 17 source vehicle MAS tables in each title. Do not fabricate an image or downgrade selected-car closure for those inventory-only slots. Evidence: `../gtr2-project-archive/conversion-reports/vehicles/f1-selected-material-20261230.3Lospp/`.

**2026-12-30 AMS Opala sampled clean does not mean full CAS material closure:** The retained 26-car package has zero problems in its five-GMT sample but a full selected-CAS audit finds 114 ambiguous mesh references (20 differing same-name GMT payloads in mounted Opala_src/OpalaUpdate archives). On the remaining 324 parsed selected GMTs, 240 active image slots ask for four tire-state TGA names absent from Opala's three source MAS tables and 623 target GTR2 GameData archives; 81 slots have differing duplicate mounted images. The only exact-name AMS archive source for all four tire images is unrelated F_Vee, and Kart loose copies differ, so do not borrow them into Opala. Source CAS mount order does not prove GTR2 winner for the GMT/image conflicts. Reconsider with authoritative source sharing or a controlled GTR2 lookup-order discriminator; preserve the measured partial result and existing representative Wine Level 5 load separately. Evidence: `../gtr2-project-archive/conversion-reports/vehicles/ams-opala-selected-material-20261230.dgxu6N/`.

**2026-12-30 SCE StockV8 sampled clean does not prove full selected material closure:** All 1,830 selected GMT occurrences parse, but 45 `MIRROR.BMP` active slots encounter two different CAS-mounted payloads, each exact to a distinct original StockV8 source image. The source layout contains the collision; choosing either by assumed MAS order or deleting one is unsupported. Another 90 active fields contain extensionless `stock_night_rearlight` at gate=3. Source maps hold an exact-stem DDS and numbered frames, but no controlled loader evidence proves the extensionless lookup or frame rule. Do not rewrite these GMT fields or mark them closed based only on stem matching. Reconsider with a controlled GTR2 lookup/animation discriminator; keep the representative Wine load separate from full coverage. Evidence: `../gtr2-project-archive/conversion-reports/vehicles/sce-stockv8-selected-material-20261230.0ex3d9/`.

**2026-12-30 NT2004 Aarons99 sampled clean does not prove full selected material closure:** A fresh one-car build is structurally clean, but 15 selected mesh references have different same-name GMT payloads in the source `cdb.mas` and `drivers.mas`; source GEN order alone does not prove the target winner. Of 110 active image slots in 53 unambiguous selected GMTs, 16 request `RMBLA.DDS` in TL* meshes. Those source MTS members contain no authored material tail or RMBLA token; the emitted field comes from the converter's stock GTR2 template. Do not copy either unrelated Checker500 source image of that name or assume source fidelity. Reconsider the image gap only via emit-time template provenance and exact guarded stock-template asset; reconsider mesh winner with a scoped loader test. Evidence: `../gtr2-project-archive/conversion-reports/vehicles/nt2004-aarons99-full-material-20261230.a0KGm4/`.

**2026-12-30 GSC StockV8 selected image closure is partial despite a clean five-GMT sample:** The fresh 34-car package parses 186/186 selected GMT occurrences, but 30 of 2,403 active image slots request three exact names absent from all nine readable Game Stock Car vehicle MAS tables and loose files under `GameData/Vehicles`: `CLEARLED.TGA`, `F309_WHEEL_B.DDS`, `F309_WHEEL_B_S.DDS`. These are repeated wheel material slots across three selected CAS files. Do not fabricate or borrow unrelated images; reconsider only with new source provenance or controlled target lookup. The representative Wine result and structural package pass remain separate. Evidence: `../gtr2-project-archive/conversion-reports/vehicles/gsc-stockv8-selected-material-20261230.eOanZH/`.

**2026-12-30 i386 Vulkan manifest-list hypothesis rejected locally:** A single registered helper invocation removed the host x86_64 NVIDIA JSON from `VK_ICD_FILENAMES` while retaining the private 580.196.11 i686 ICD and matched loader/library path. It still exited 1 at `vkCreateInstance` with `ERROR_INCOMPATIBLE_DRIVER (-9)` and enumerated no device. Do not repeat this one-variable probe or launch the BMW CAS A/B on the classifier's file-presence pass. Reconsider runtime only with a working independently verified i386 Vulkan stack or a new specific causal discriminator. Evidence: `../gtr2-project-archive/runtime-evidence/nvidia-i686-580.196.11-check-20261230/`.

**2026-12-30 TC 2000 sampled car materials do not establish full selected closure:** The fresh 36-car package parses 365/365 selected GMT occurrences. Its initial audit resolved 2,938/4,527 active image slots; a source/output byte comparison proved the 1,089 `f3_rtec_bar.tga0.tga` misses were constructed by the audit parser from unchanged GMT fields. A guarded parser correction passed the normal tier and resolves those 1,089 slots offline against exact `F3_RTEC_BAR.TGA`. The remaining 500 slots share two image names with byte-distinct `autos.mas` and `cmaps.mas` candidates. The encrypted `cmaps.mas` members decrypt exactly to the output payloads, so both candidates are source-authentic. CAS mount declaration order is insufficient to prove the target image loader's winner, including the differently ordered PACECAR. Do not collapse candidates, borrow images, or claim runtime/material fidelity from the 4,027/4,527 selected audit. Evidence: `../gtr2-project-archive/conversion-reports/vehicles/tc2000-selected-material-20261230.Qyl20n/` and `../gtr2-project-archive/conversion-reports/vehicles/tc2000-parser-audit-20261230.9ide2m/`.

**2026-12-30 RaceRoom2 FormulaRR selected image residual:** Five of six freshly built RaceRoom2 car roots have complete selected-CAS image closure; FormulaRR resolves 307/309 active slots, with two requests for `EXTHELMET_F3000.DDS`. The exact basename is absent from the entire 15,163-file RaceRoom2 product, the 6,756-file RaceRoom1 product and all 623 readable stock GTR2 GameData GTR tables; its mounted inventory has four misses. Do not substitute a same-stem or unrelated target image without new source or controlled semantic evidence. The other five roots' clean audits do not prove FormulaRR runtime/fidelity or BMW's two unselected alternate CASs. Evidence: `../gtr2-project-archive/conversion-reports/vehicles/raceroom2-five-root-selected-material-20261230.fh1h7gkx/`, `raceroom2-bmw320si-selected-material-20261230.b1o27_6t/` and `rr-texture-provenance-20261230.27_4x4oq/`.

**2026-12-30 RaceRoom1 full car batch has source-product image gaps despite clean samples:** All three roots rebuild structurally, but only Camaro_Race has full selected-CAS material closure. FormulaRR repeats the two `EXTHELMET_F3000.DDS` misses seen in RaceRoom2; SafetyCar has 97 selected misses across six `C30_*` names. None of the seven exact basenames occurs anywhere in the two complete RaceRoom product trees or stock GTR2 GameData's 623 readable GTR tables (zero archive errors). This is a bounded exact-name absence, not proof of intended source pixels or a safe alias. Do not synthesize or borrow an image from another car; reconsider with new source assets or a controlled semantic mapping. Evidence: `../gtr2-project-archive/conversion-reports/vehicles/raceroom1-three-root-selected-material-20261230.v2ydr8ns/` and `../gtr2-project-archive/conversion-reports/vehicles/rr-texture-provenance-20261230.27_4x4oq/`.

**2026-12-30 F1C Albert Park package-wide clean does not prove strict mounted GMT closure:** A fresh full material audit resolves 2,570/2,570 package-wide active refs, but the separately mounted selected-TRK check withholds 25 referenced GMT basenames with differing candidate payloads across mounts. It parses 720/720 unambiguous GMTs and resolves 2,370/2,370 active refs in that subset. Do not infer the client winner from availability or TRK MAS order; reconsider the withheld names only with loader precedence or a controlled material-source discriminator. The source-to-current count differences are classified, but historical package bytes were not compared. Evidence: `../gtr2-project-archive/conversion-reports/tracks/f1c-albert-full-material-20261230.HkOIJ0/`.

**2026-12-30 F1C stratified sample repeats strict duplicate-GMT gap:** Eight additional layouts pass package-wide full image/stage closure (16,174/16,174 active refs) but every separately mounted selected-TRK audit withholds same-name differing GMT candidates, 210 occurrences total. The unambiguous strict subset resolves 14,895/14,895 active refs. Do not extrapolate strict completeness from package-wide availability; the subsequently completed 58-layout remainder measures family breadth below. Reconsider collision winners with authoritative loader precedence or a controlled target discriminator, not assumed TRK MAS order. Evidence: `../gtr2-project-archive/conversion-reports/tracks/f1c-eight-full-material-20261230.D1GBE4cE/`.

**2026-12-30 F1C all-layout material sweep leaves four source-data misses and strict collisions:** Across 67 layouts, 63 pass package-wide full material closure and 122,445/122,449 active image-reference occurrences resolve. The four misses are the same `GRASS.BMP` slot in Suzuka 1999–2002 `JAPAN.gtr:SIDA49.gmt`. Exact-name search found none in Japan's mounted source archives, loose F1C files, or stock GTR2 GameData (F1C 798 files/197 MAS tables/21,977 members; GTR2 3,868 files/623 readable tables/36,174 members; zero table errors). F1C has only two unrelated `GRASS.BMP` members: a valid but unmounted Belgium image and a distinct, malformed Brazil BMP; neither establishes a Japan alias. Separately, only 6/67 layouts pass full strict selected-mount closure, with 940 differing same-basename GMT occurrences withheld. Do not copy an unrelated grass image or infer mount precedence. Reconsider on an authentic Japan payload, justified semantic substitution, or a controlled loader discriminator. Evidence: `../gtr2-project-archive/conversion-reports/tracks/f1c-fiftyeight-full-material-20261230.JxQtfRoZ/`.

**2026-12-30 F1 2000 generic vehicle-batch route is not the legacy package converter:** A bounded ARROWS `vehicle_batch.py --family f12000` trial returned `invalid=1` and emitted CAR stubs and GMTs without CAS/HDC/ENG. The archived 25/25 clean baseline was produced by `f12000_car_to_gtr2.py`, a separate `.VEH` adapter; the generic output is not a regression against that baseline or a material-audit candidate. Use the dedicated adapter for the current F1 2000/F1CS2000 car packages. Reconsider generic batch routing only with a separately planned shared-facade implementation and normal regression gate. Evidence: `../gtr2-project-archive/conversion-reports/vehicles/f12000-arrows-material-20261230.9B17S4/` (`car_batch.json`, `car_manifest.json`, `run_summary.json`).

**2026-12-30 F1 2000 local-only sampled texture residual is not mounted CAS failure:** The legacy converter's sampled `unresolved_texture_names` reads local archive names; it may still list `driver_arms*.dds` after the CAS explicitly mounts stock `TALENT.GTR`. A 25-car scratch A/B and a fresh post-gate 25-car production sweep per title prove selected-CAS closure only with an explicit stock Teams content root: 50/50 selected GMTs parsed, 150/150 active image refs resolved, zero ambiguity and structural issues. Do not use the sampled residual to reject the mounted result, or infer runtime/source fidelity from offline lookup. Reconsider runtime acceptance with a fresh registered Wine condition and matched control. Evidence: `../gtr2-project-archive/conversion-reports/vehicles/f12000-arrows-material-20261230.9B17S4/full-f12000-f1cs2000-summary.json`.

**2026-12-30 NT2004 Aarons99 template fallback is now scoped, but strict mesh closure remains open:** The earlier 16 `RMBLA.DDS` misses in 53 unambiguous selected GMTs were stock-template output fields, not authored source materials. A first provenance patch passed focused tests but did not affect the real package: it omitted proofs for external/shared `cdb.mas`, and wheel relocation changed the final GMT hashes. The corrected converter collects shared-archive proofs, revalidates final member identity and exact template material after relocation, preserves exact source-ancestor/alias precedence, and only then emits the hash-verified stock image. A fresh package differs from the prior control only by that image and resolves 110/110 selected active image slots, with 141 GMTs/268 archive members and zero structural problems. The 15 same-name GMT occurrences across selected mounts remain ambiguous; neither CAS order nor a clean image subset proves their target winner. Reconsider those mesh cases only with loader precedence or a controlled source-to-target discriminator. This stock image is target compatibility, not proven source fidelity; runtime effect is untested. Evidence: `../gtr2-project-archive/conversion-reports/vehicles/nt2004-aarons99-template.SRztYB/comparison-summary.json` and `full-material-complete.json`.

**2026-12-30 NT2004 family-wide image lookup does not prove selected mesh winners:** A fresh 68-root batch preserves all per-root mesh/member/texture counts and its opt-in selected-CAS audits resolve 7,399/7,399 active image refs across 3,560/3,560 parsed unambiguous GMT occurrences. Yet 1,007 selected same-name GMT occurrences have differing mounted payloads (15 in each of 67 regular cars, two in PaceCar); strict closure is 0/68. The audit CLI's exit 1 reflects these ambiguities, not missing images. Do not classify the whole family as strict material-complete or infer a CAS mount winner from the image totals. Reconsider only with a controlled GTR2 loader precedence result or other authoritative source-to-target discriminator. Evidence: `../gtr2-project-archive/conversion-reports/vehicles/nt2004-full-sweep.P6kJmr/aggregate.json` and raw full-material reports.

**2026-12-30 NT2003 sampled package cleanliness does not prove all selected mesh winners or the option's nested loose lookup:** Fresh five-root/69-car regular packages resolve 357/357 active image refs in 189 parsed unambiguous selected GMT occurrences, but four roots retain six differing same-name selected GMT occurrences (PaceCar alone is strict complete). The historical Options/Earnhardt3 package resolves only 82/83 refs under the auditor's deliberately narrow direct-CAS-directory rule: its nested `Chevy/chevy.cas` requests `RAINGLOW.TGA`, while the exact readable file sits at the package root and its `<TEAMDIR>..\`/`<VEHDIR>` token expansion is not established. Do not label this a proven target runtime miss or promote it by lexical path inference. Reconsider with a controlled nested CAR→CAS lookup discriminator or verified token expansion, and separately resolve same-name GMT winners through authoritative loader evidence. Evidence: `../gtr2-project-archive/conversion-reports/vehicles/nt2003-selected-material.i9QP4S/aggregate.json` and raw selected-CAS audits.

**2026-12-30 F1C 44-car-root sampled material checks hide a family-wide RMBLA gap:** The earlier 44-root/88-car batch sampled only a few GMTs and reported no missing sampled images. A fresh selected-CAS census parses 6,600/6,600 GMT occurrences but initially resolved 7,814/12,172 active refs; all 4,358 misses requested `RMBLA.DDS`. Exact source-to-output classification gave 2,526 pure target-template slots and 1,832 source-material slots with extensionless `CLEARGLOW`/`BRIDGESTONE`/`LCD`/`ARRGLOW`/`FERGLOW` tokens. A controlled source-material/selected-mount alias now resolves the 470 `BRIDGESTONE`/`LCD` slots, leaving 3,888 `RMBLA.DDS` misses across the same 12,172 refs. The NT2004 whole-package stock-image guard correctly declines because not every field has exact template-material provenance. Do not copy stock RMBLA into all F1C cars or infer that extensionless GLOW tokens name images. Reconsider the remaining slots with authentic source media or a target-compatible material strategy that preserves origin and fidelity limits. Evidence: `../gtr2-project-archive/conversion-reports/vehicles/f1c-selected-material.V0lWfb/aggregate.json`, `provenance-census.json`, and `../gtr2-project-archive/conversion-reports/vehicles/f1c-source-stem.X4qek2/audit-summary.json`.

**2026-12-30 GTR1 full selected-car material census rejects blanket residual fixes:** The fresh 19-root/232-car audit resolves 34,031/34,068 active refs but retains 18 Saleen `008_SALEEN_BODY1.DDS` misses, 19 template-inherited `DRIVER_ARMS*` misses, and six divergent same-name selected GMT occurrences. Saleen's exact source image is present in unmounted `008_tex.gtr` and `008_ultra_tex.gtr` with different payload hashes, while the shared CAS serves 007 and 008 cars. Globally mounting either archive or copying one image would guess the per-car winner. GTR1's source TALENT provides only `DRIVER_ARMS.DDS`; GTR2 stock TALENT provides three arms images but its diffuse payload differs, so silently mounting stock TALENT would mix source and stock materials. The six GMT collisions are divergent source members, not byte-equivalent aliases. The initial Ferrari pilot's 0/0 full-material result was an auditor lookup failure from case-variant local CAS names plus duplicate source-root basenames; the corrected unique-local resolver selects 285/285 GMTs and 3,306/3,306 image refs. Reconsider Saleen with a proven per-car livery/archive selector, arms with a controlled source/stock template strategy and runtime check, and duplicate GMTs with loader precedence evidence. Evidence: `../gtr2-project-archive/conversion-reports/vehicles/gtr1-selected-material.Z7tk19/`.
