# Local `../` reference folders (condensed)

All folders under `../` are **read-only reference material** available offline for
future tasks. Never copy game data, binaries, or third-party code into this repo.
`AGENTS.md` "Key locations" has longer per-folder notes and caveats; this file is
the quick-lookup index. Sizes/counts are approximate (surveyed 2026-11-23/24).

## Target format — GTR2

| Folder | Size / files | Key facts |
|---|---|---|
| `GTR2Steam/` | 1.6G / 3,964 | **Primary target reference.** 34 gzip `.hat` (`gMb1.000f`), 34 CUBEASF `.scn`/`.clf`; real `GameData` layout, `.car/.hdc/.eng/.tyr/.aud/.gdb/.trk/.gtr`, GMOTORMAS10 archives. GTR2's own configs are plain (JCA-encrypted ones belong to broader Race07-style installs). |

## ISIMotor source corpora (conversion inputs)

| Folder | Size / files | Key facts |
|---|---|---|
| `GTLSteam/` | 1.8G / 2,510 | GTL→GTR2 source. `.CAR` uppercase, `.gtl` type-0 archives, GTL-era GDB/classes. 3 plain `.aiw`, 31 plain `.aud`, 53 plain `.gdb`, 26 plain `.tyr`; 5 `.PHS` members (4 PAR2 recovery containers + opaque `PHYSICS.PHS`). |
| `RF1Vanilla/` | 1.5G / 2,688 | rFactor 1 vanilla: 85 type-1 `.mas`, 9,662 GMTs (9,630 old layout), 120 ISI-encrypted GMTs (skip=4), 904 archived `.anm` files (fully decoded). |
| `Race07Complete/` | 12G / 122k | Race 07 + DLC. Loose DDS in 3 variants incl. `RaceGMT\0`; **101/137 `.aud`, 45/77 `.dmg`, 92/124 `.eng`, 621/823 `.car`, 80/114 `.gdb`, 141/196 `.cam`, 60 `.tyr` JCA-encrypted**; 66,186 loose GMTs; 88 JCA cube maps; 192 JCA `.PSH` shaders; 136 gzip `.hat` track files (bare `Ver 0.08` header); 20,889 `.svm` car setups. |
| `Race07Vanilla/` | 2.7G / 40k | 21,687 loose JCA DDS, 2 small type-0 `.gtr`; 43/43 `.aud` JCA; 8 JCA cube maps; 192 JCA `.PSH`. |
| `BMWM3Challenge/` | 369M / 513 | 17 `.bmw` type-0 archives, loose `.gmt/.fxm/.fxa/.lma/.car/.hdc/.eng/.tyr/.trk/.aiw`, media; 2 plain `.aud`. |
| `VolvoTheGame/` | 504M / 4,639 | SimBin JCA with **custom `volvo` key**; 2,026 loose GMTs decrypt to GTR2 layout; 9/9 `.aud` JCA, 8 JCA cube maps. |
| `CopaPetrobrasdeMarcas/` | 2.2G / 718 | 50 type-1X `.mas` (Petrobras signature), 13,679 Game-Stock-Car-signature encrypted members. |
| `GameStockCar/` | 2.1G / 809 | 48 type-1 archives, 19,995 members, 19,987 GSC-encrypted. |
| `StockCarExtreme/` | 16G / 5,807 | 196 type-1 archives, 71,814 members, 62,522 encrypted members. |
| `Automobilista/` | 35G / 14,796 | 470 type-1 archives, 111,943 members, 91,974 old-layout GMTs (91,962 GSC-encrypted). |
| `FormulaTruck2013/` | 4.8G / 975 | **Formula Truck 2013 (Reiza), N36–N40 offline closure 2026-12-18, Level 4 offline packages only (runtime pending/separate, no playability claim)**: 19 location dirs (18 track locations + ReizaCommon), **26/26 AIW-bearing layouts clean** (32,342 TRK refs aggregate, 0 problems), **27/27 `.veh`** converted/audit-clean in 2 packages (26 FTruck2013 + 1 PaceCar `F_Truck_SC`; 0 invalid/errors, 0 audit problems, 1,348 meshes/1,830 archive members/148 textures), **28/28 `.rcd`** valid, 96 MAS archives all standard type-1 signature `c8cfd2d8...`, `FTruck.exe` AXS.GS.0 v2 82 resources (26 embedded `.scn` + 38 embedded vehicle configs 0 decode failures). Representative install tree audit ok (27 cars + CampoGrande + 28 Talent + GDB + shared metadata 729 files; 0 problems/collisions); audio/UI inventory/staging source-side missing/ambiguous residuals classified. Runtime cells FT-R1/R2/R3 PENDING_UNSPENT 0 attempts (`runtime-evidence/formula-truck-runtime-cells-pending-20261218/preregistration.json`); source read-only/no raw game data in git. See `knowledge/topics/formula-truck-2013.md` and `docs/isimotor-new-files-20261217.md`. |
| `NascarSimRacing/` | 1.9G / 7,965 | 311 type-3 archives, 26,473 CUBE MTS meshes incl. `CUBE_MTS_4.20` variant. 1,506 `.hdr`/`.dat` MP3 audio pairs (decoded by `media_tool.hdr_dat_mp3()`); 748 archived `.anm` animations. |

## Newly added ISIMotor-era reference folders (reviewed 2026-11-25)

| Folder | Size / files | Key facts |
|---|---|---|
| `RaceRoomTheGame/` | 497M / 6,756 | Early RaceRoom sim; 4,226 loose GMTs all **JCA-wrapped** (v1) and decryptable with the **volvo** key (not the `raceroom` keys) to plain ISI-magic@8 GMTs; `gmt_semantic.read_gmt()` finds real submeshes. 1,218 DDS, 645 TGA, 245 WAV, `.car/.gdb/.aiw/.cam/.aud/.lma/.fxm/.psh/.vsh`, `.rcs` control configs (text). Full corpus converted 2026-12-12: 4,226/4,226 GMTs written, 0 errors. |
| `RaceRoomTheGame2/` | 1.1G / 15,163 | Later RaceRoom sim; 10,377 loose JCA v1 GMTs, also **volvo** key, decrypting to ISI-magic@8 GMTs with submeshes. 3,209 DDS, 681 TGA, 319 WAV, 102 `.car`, 21 `.svm`, `.skn`-like skin assets, `.rcs` configs. Full corpus converted 2026-12-12: 10,377/10,377 written (9,405 gtr2-layout + 972 racegmt-converted), 0 errors. |
| `LexusIsfTrackTime/` | 233M / 412 | rF1-era single-car time-trial: 21 type-1 `.mas` archives (e.g. `commonmaps.mas`, 44 members), 148 WAV, 116 JPG, 11 `.veh`, 5 `.scn`/`.cam`, `.rfm` mod file, plugins (RealFeel, Internals). No loose GMTs. 2026-12-12: 21/21 MAS read OK, 1,712 GMT members; `oldgmt` full run 1,712/1,712 written (98 already GTR2-layout passthrough; earlier 1,614 conversion count superseded); carryover 1,573 validated. |
| `TC2000/` | 1.4G / 938 | rF1-era Argentine touring-car sim: 34 type-1 `.mas`, 188 DDS, 158 WAV, 36 `.veh`, **35 `.rcd` with a distinct 12-key "talent" driver family** (no `reputation`/`courtesy`/`recovery`) now handled by `parse_rcd()`/`validate_rcd()`, 26 `.cam`/`.gdb`/`.aiw`, 14 `.hdv`, 12 `.svm`, `.tdf` text. 2026-12-12: 18,888 GMT members; full run 18,574 written (313 material-prefix notes). |
| `SimuladorTopRace2009/` | 2.1G / 1,084 | rF1-era: 26 type-1 `.mas`, 241 DDS, 158 WAV, 118 **uppercase `.GMT`** files carrying the known Top Race 2009 ISI signature (`0xde4139f961fa2817`, enctype 0); old-layout geometry decodes via the GSC skip=4 decoder (`decode_gsc_member`). 41 `.veh`, 40 `.rcd`, 27 `.cam`, `.tdf`, Qt DLLs. 2026-12-12: 24,807 MAS members incl 18,311 GMTs; full run 18,311 scanned -> 18,190 written (120 material-prefix notes, 1 no_gsc_geometry); 24/24 track packages complete (36,588 converted, 2 failed). |

## Additional rF1-era series folders (reviewed 2026-11-25)

| Folder | Size / files | Key facts |
|---|---|---|
| `SuperleagueFormula2009/` | 717M / 568 | rF1-era sim; 28 type-1 MAS archives, 19 `.veh`, 18 `.rcd`, 9 `.cam`, 8 `.scn`, 6 `.vcr` replays / `.aiw`, `.gdb`, `.tdf`; ISI signature `0x38af3150902cc55b` is a known enctype-1 game in `isi_crypt.GAMES`. 2026-12-12: 3,773 GMT members; full run 3,734 written (39 terrain material-prefix notes). |

## Additional reference tool (reviewed 2026-11-25)

| Folder | Size / files | Key facts |
|---|---|---|
| `ccgepmonitor/` | 2.7M / 65 | C# GTR2 telemetry monitor (no license — **reference only, do not copy**). `GTR2Data.cs` maps GTR2 shared-memory state: `$GTR2CrewChief_Telemetry$`/`Scoring`/`PitInfo`/`Extended`/`HWControl` buffers, enums for game phase, yellow flags, surface types, sectors, finish status, pit state. Runtime state only — useful as GTTF telemetry hypotheses cross-check, not file format specs. |

## Ancestral ISIMotor / format-evolution corpora

| Folder | Size / files | Key facts |
|---|---|---|
| `SportsCarGtUsa/` | 338M / 993 | 61 signature-less type-2 `.mas` (16,070 members), `.vrl` meshes, 16-byte-header+zlib textures; **2 AMBC.BMP members decoded** as 16-byte header + 768 raw RGB (5 trailing bytes in inter-member gap). |
| `F12000/` | 471M / 570 | 118 type-2.5 (`CUBEMAS2.50`) archives, 30,909 members; `.scn/.aiw/.veh/.tgq`. |
| `F12001/` | 453M / 647 | 80 type-6 (`CUBEMAS4.00/4.01`) archives, 16,720 members; CUBE MTS meshes (prefixed payloads). |
| `F12002/` | 600M / 1,065 | 63 type-3 (`CUBEMAS4.10`) archives, 19,235 members, 13,100 MTS meshes; `.anm` corpus. |
| `F1C/` | 591M / 798 | 197 type-3 archives, 21,977 members, 14,834 MTS meshes; `.anm` (unparsed originally, now decoded); direct rFactor predecessor. |
| `F1CS2000/` | 471M / 570 | Byte-identical copy of `F12000` — no new format work needed. 2026-12-12: 118 type-5 MAS all read OK; 100/100 sampled VRLs decode with the F1 2000 variant. |
| `NT2003/` | 722M / 2,968 | 179 type-3 archives, 19,006 members, 10,397 MTS; `.hdr/.dat` audio, `.veh/.hdv` text. 2026-12-12: 179/179 MAS read OK; MTS sample 296 v4.10 geometry, 20 triangles, 8 GMTs. |
| `NT2004/` | 632M / 2,108 | 136 type-3 archives, 20,414 members, 14,250 MTS; `.hdr` audio, `.skn`, `.djs`. 2026-12-12: 136/136 MAS read OK; MTS sample 300 v4.10, 0 triangles. |
| `GTR1Vanilla/` | 1.2G / 3,613 | 430 type-0 `.gtr`; **36,128/36,128 archive GMT members decode** (descriptor, object-mesh fallback, and 3 `GMOTOR_GMT_1.00` geometry containers; 14/14 locations packaged; `gtr1_gmotor_geometry_20261216.json`). |

## Reference tools / code (reference only — check licenses, do not copy)

| Folder | Size / files | Key facts |
|---|---|---|
| `rfactortools/` | 44M / 694 | Python package + C extension, GPLv3; source of parsing patterns; **read before implementing converters**. Tests, CLI programs. |
| `gtr2-tools/` | 592M / 2,431 | Includes freeware `AIW Repair Utility v1.0` documenting rF1→SimBin AIW rules (scale `wp_galpha`×0.45, drop 12 rF1-only tags, `wp_cheat`→`wp_event=(1.000,0,0)`). Several third-party tools with unclear licences — do not copy. |
| `gtr2-agent-tools/` | 148M / 641 | CC BY-NC 4.0; `scripts/gtr2_driving/` parsers: `mas.py`, `gmt.py`, `trackmap.py` (AIW), `cargears.py`, `pitzones.py`; ghost-frame marker layout. |
| `guitarmaen-aiw-cam-editor-gtr2-qt/` | 9.6M / 73 | Qt5 AIW/CAM/GDB editor; **no license — reference only**. Vendors original Turbo Basic source `rF_AIW_CAM_422.x` (~9.6k lines) — authoritative for AIW/CAM field semantics/defaults (WP_PTRS classes, 4 paths, negated CAM coords, Flags1 bits, deactivation sentinel). |
| `rFactorSharedMemoryMap/` | 308K / 40 | GPLv2; `rfSharedStruct.hpp` documents rF1 runtime telemetry units/ranges (rad, m/s, gear −1/0/1+, throttle 0..1, steering −1..1). Not a file-format spec. |
| `rF2SharedMemoryMapPlugin/` | 3.1M / 71 | GPLv3; `rF2State.h` documents rF2 runtime telemetry fields. Useful for units only, not `.VCR` layout. |
| `quickbms_scripts/` | 13M / 2,745 | QuickBMS format scripts; `mas.bms` covers GMOTORMAS10/CUBEMAS4/ISI MAS. Spec cross-check. |
| `aluigi-mirror-261124/` | 202M / 4,405 | Full Luigi Auriemma tool mirror: `papers/` (rfactordec, **rfactorgmdec**, **wtcced**, QuickBMS source), `bms/` (2,762 scripts incl. `mas.bms`), `mytoolz/`, `adv/`, `patches/`. GPLv2 tools — reference only, no copying. Indexed in `docs/tools-reference.md`. |
| `quickbms-mirror/` | 99M / 1,025 | Earlier subset of the same mirror (`aluigi.altervista.org/`); contains identical rfactordec/rfactorgmdec/wtcced ZIPs and archived `papers.htm`. Indexed in `docs/tools-reference.md`. |
| `gtl-tools/` | 16K / 1 | `gtl_files.py`: GTL `.gtl` MAS list/extract + GTL-specific gMb crypt (distinct from rfactorgmdec); documents keys and that `.PHS` is not that cipher. Reference only. |
| `MAS2Extract/` | 312K / 38 | C# GPLv3 tool for rF2 `GMOTOR_MAS_2.90` only — not GMOTORMAS10/GTR2/GTL. |
| `ac2gtr2/` | 1.5M / 32 working files (+`.git`) | External AC/rF1/SCE→GTR2 track converter repository (GPLv3; read-only reference; upstream `HelmetPlusOne/ac2gtr2`, HEAD `b5dc671`, tags `v20261124`–`v20261129`). Windows/Python 3.10+/NumPy; `texconv.exe`, Blender 3.6+ for AC, `masunpack.exe`/`rfactorcrypt.exe` for rF1/SCE. Documents GTR2 GMT v2.10 layout, stock shaders/`MATH` stages, `.trk`/skybox/shadow patterns, rF1/SCE material-prefix remapping, HAT/runtime safety notes; **do not invoke or copy** into our Linux pipeline. Full per-file inventory: `docs/isimotor-new-files-20261217.md`; deep dive: `knowledge/topics/ac2gtr2.md`. |
| `Speednuts_mas_extract/` | 264K / 1 | C MAS extractor (GTR2/GTL/rF1); our `mas_tool.py` supersedes it. |
| `Race07Decryptor/` | 65M / 1 | .NET 8 JCA/Blowfish tool, no source; reference only. |
| `modding-tools-and-tutorials/` | 131M / 538 | Third-party tools/tutorials; `GTL2GTR2 Converter` (rename-only), RacerM notes, GMT hex-editing hints. Do not commit binaries. |

## Scratch / generated (treat as reference, not authoritative)

| Folder | Size / files | Key facts |
|---|---|---|
| `hand_selected/` | 29G / 24,943 | Curated samples (`.aud`, `.gtr`, `.car`, xval trees). Large generated output trees live here, outside the repo. |
| `legacy/` | 50M / 168 | Prior-attempt ad-hoc scripts/fixtures; hardcoded dead paths, imports absent from current `rfactortools`. |
| `old-tmp-files/` | 49M / 68 | More prior-attempt scratch: probes, GUI screenshots, `gMa1.002f` AIW fixture. Not ruled out — revisit for field-level work. |
| `tools.unsorted/` | — | Remaining large/irrelevant items (moved to `${TMPDIR:-/tmp}/tools.unsorted.irrelevant/`). |

## Verified format-identification coverage (2026-11-24)

`media_tool.identify()` is content-based across the corpora: 21,180 plain GMTs
(ISI magic @8), 45,359 JCA GMTs, 643 `RaceGMT\0`, 1,090 `.mas` + all
`.gtr`/`.gtl`/`.bmw` archives (6 variants), 1,640 PNG, 479 GIF (incl.
JPEG/PNG/HTML masquerading as `.gif`), 188 gzip `.hat`, 1,982 NASCAR
`.hdr`/`.dat`, 21,141 `.svm`, 2,763 `.veh`/156 `.hdv`/294 `.gen`,
123 `.scr`/409 `.cin`, 22 CUBEASF `.set`, plus plain config text families.
JCA configs decrypt via `decrypt_jca_text()`; parsers live in
`simbin_text_tool.py`, `isi_gm_crypt.py` decodes `//[[gM` setups (10 `.svm`,
18 `gMb1.002f`), and `gmt_semantic.decode_gsc_member()` decodes GSC-encrypted
GMT geometry (skip=4; 150/150 valid). Remaining opaque: GTTF fields
7/9/40/44/48/52/56/60, `PHYSICS.PHS`, `.hdr` index table, 4 E30 wiper FXM
files. Details: `docs/tools-reference.md`, `docs/format-findings.md`.

## Documentation / research reference folders (reviewed 2026-11-29)

None of these contain game data to copy; they are offline web/doc archives. All
are **read-only format references**, and several directly support ongoing work.

| Folder | Size / files | Key facts |
|---|---|---|
| `hat-files/` | 12K / 2 | Two text notes on HAT purpose. HAT = **Height Above Terrain** cache synthesized from `AIW + TRK + GDB`, generated on first track load, must be deleted after track edits; no public binary spec. Forum report: GTR2-generated HATs work in Race07, rF1-generated ones do not. Supports our `docs/format-findings.md` HAT section. |
| `rF2_onlineTools/` | 6.7M / 40 | Archived meetme.bplaced.net ISI **"Creating Tracks"** guide. `HATTarget=True` on track MTS instance definitions is what feeds HAT generation; HAT is a collision model generated on first load, and `Always Rebuild HAT` in the PLR forces refresh. Directly relevant to HAT investigation. |
| `race07-info/` | 213M / 959 | `race07-materials.txt` forum thread plus a `specialfx.tec` research pack (456 DDS, 310 GMT, 160 WAV, PSDs). Documents material-name→grip/bump mapping (`RoadDryGrip`, `RoadWetGrip`, `RoadBumpAmp`, …) and "undefined" material prefixes (MAT/TEX/OBJ/ELEM/digits). Directly relevant to material-prefix and RaceGMT work. |
| `ISI-Documentation-Archive/` | 2.5M / 17 | Archived ISI/Automobilista docs: `HDV File.md`, `Engine File (INI, ENG).md`, `SFX File.md`, `Gen File.md`, Niels Heusinkveld tire/engine PDFs, sound docs. Cross-check for `simbin_text_tool` config semantics. |
| `rf2-developers-guide/` | 163M / 730 | Archived docs.studio-397.com rF2 developer guide (HTML): `GMT Converter.html`, `3ds Max GMT file UVW Export.html`. Contains the "Max List Verts 65535" note already recorded in `docs/format-findings.md`. rF2 reference only. |
| `rf2-modding-resources/` | 79M / 445 | Archived studio-397.com resources, re-processed 2026-11-29: 11 rF2 PDFs (AIW/terrain/car/tire guides), 2 HTML articles, 3 ODS tire tools, sample plugins/ZIPs. Also 45 relevant pages in `rf2-developers-guide/` + ISI FAQ: GMT 65535-vertex list limit, HAT/Collide/Deform instance flags, 4 UV sets A-D, vertex colour/alpha but no vertex illumination, BC7 colour/BC5 normal DDS guidance. Most physics/chassis detail is rF2-only. |
| `mojo66/` | 604K / 28 | Archived mojo66.de site (HTML/JS/images), including "How to Mod GTR Evolution" cited for cross-game HAT compatibility. Reference only. |

## Newly appeared folders (2026-11-27)

Three folders appeared after the original index. All are **read-only reference**:

| Folder | Size / files | Key facts |
|---|---|---|
| `open-rFactor/` | 14M / 22 | Educational rF1 distribution ("made for education purposes only", no proprietary assets redistributed). Has a different `rFactor.exe` build than `RF1Vanilla`, Miles audio filters, language dictionaries, `Support/rFactorManual.pdf`. No format spec beyond what ISI-Documentation-Archive already covers. |
| `Plugins-rFactorSharedMemoryMap.dll/` | 292K / 13 | rF1 telemetry shared-memory plugin source. `Include/rfSharedStruct.hpp` is sha256-identical to the already-indexed `../rFactorSharedMemoryMap/`, so no new field semantics. |
| `Plugins-deltabest.dll/` | 444K / 22 | MIT-licensed delta-best plugin with a D3D9 proxy DLL and `InternalsPlugin.hpp`. Its telemetry field definitions match the indexed plugin modulo whitespace; `LapInterval`/`LapTime` structs describe lap-delta logging (meters around track, elapsed, speed). Useful cross-check only. |

## Newly appeared folder (2026-11-28)

| Folder | Size / files | Key facts |
|---|---|---|
| `tiw-agent-linux-folder/linux/` | 66M / 138 | External notes from a **working** GTR2-on-Linux VR rig (not reproduced here): GE-Proton 11 prefix builder (`prepare-gtr2-prefix.sh`), DXVK + **native MS d3dx9**, Monado/OpenXR stack. No licence — bundled binaries/MSIs/DLLs are **reference only**. Details: `knowledge/SOURCES.md`, `docs/wine-runtime-guide.md`. |

## Newly added Formula Truck corpus, installer archives, and project snapshot (2026-12-17)

| Folder / file | Size / files | Key facts |
|---|---|---|
| `Formula Truck 2013 - SteamPristine-261217.zip` | 4.59G / 975 files (1,093 zip entries incl. 118 dirs) | Pristine archive with single top dir `Formula Truck 2013/`; uncompressed 5,125,676,286 B; paths+sizes exactly match `FormulaTruck2013/` (0 mismatches), 4 sampled SHA-256 matches; no encryption/comment. Read-only. |
| `RaceRoom_The_Game_1.zip` | 555M / 1 file | Deflated PE installer `RRG_Setup.exe` (604,369,079 B uncompressed, CRC `0x6673d6f8`, member date 2010-12-01); original installer archive alongside already-documented `RaceRoomTheGame/` (497M / 6,756 files). Unextracted/unrun; no new conversion scope. |
| `RaceRoom_The_Game_2.zip` | 1.12G / 1 file | Deflated PE installer `RRG_2_Setup.exe` (1,232,306,884 B uncompressed, CRC `0x3682d7dd`, member date 2011-11-11); original installer archive alongside already-documented `RaceRoomTheGame2/` (1.1G / 15,163 files). Unextracted/unrun; no new conversion scope. |
| `project/` | 155M / 284 working files (166 tracked + 118 ignored; `.git` 108M) | Historical read-only git snapshot of this repository (branch `master` tracking `origin/master` ahead 5, HEAD `94c1fb4` 2026-12-01, 1,416 commits, origin `shovas/gtr2-agent-conv`). Ignored files: 113 `.pyc`, 2 `.cache` JSONs, `AGENTS.md~`, 2 uninspected `session-*.md` transcripts; only pre-existing `hooks/pre-push` mode change. Not game data; do not copy/use as current evidence. |

## Content-based text-format survey (2026-11-29)

A content-first pass (printable ratio + no NULs, **not** file extension) sampled
261,308 files from all `../` folders and found 301 folder/extension groups with
format-relevant text. Most are already known config families (`.scn`, `.trk`,
`.gdb`, `.veh`, `.gen`, `.aiw`, `.tdf`, `.cas`, `.hdc`, `.tyr`, `.ani`, `.cam`,
`.tec`). Previously unidentified text formats now labelled by
`media_tool.identify()`: `.plr` (gMa plain player config, incl.
`Always Rebuild HAT`), `.dic` (language dictionary), `.sci`/`.prt` (scene
fragments with `Instance=` blocks), `.tod` (time-of-day scene config), `.tec`
(specialfx terrain/effects config), plus `.dsi`/`.gtt`/`.vcr` gzip containers,
`.fxm`/`.lma` animations, `.ds`/`.dst` Driving School files, and
`.hdv`/`.eng`/`.aud`/`.ani` physics/audio configs (see above sections).
Third-party text (tool docs, README/FAQ/tutorial HTML/PDF, `.bms` scripts) is
catalogued in `docs/tools-reference.md`; game content is never copied here.

## Root helper files in `../isimotor/` (documented 2026-12-17)

| File | Size / lines | Key facts |
|---|---|---|
| `dirs.list` | 867 B / 57 lines | Stale hand-maintained listing of `../isimotor` top level (mtime 2026-11-27 22:05:47). Lists `dirs.list` itself; omits current `ac2gtr2/`, `tiw-agent-linux-folder/`, `dirs.list~`, `project/`, and four new entries (`FormulaTruck2013/`, `Formula Truck 2013 - SteamPristine-261217.zip`, `RaceRoom_The_Game_1.zip`, `RaceRoom_The_Game_2.zip`). Read-only; do not use as authoritative inventory. |
| `dirs.list~` | 875 B / 58 lines | Backup of an earlier `dirs.list` (mtime 2026-11-27 22:05:40), identical except for one extra stale `project` entry; omits `ac2gtr2/`, `tiw-agent-linux-folder/`, `dirs.list~`, and the four new Formula Truck/RaceRoom entries. Read-only. |

Complete 65-entry top-level and per-item inventory (including `ac2gtr2` per-file
detail, `FormulaTruck2013`, the pristine/installer ZIPs, and `project/`):
`docs/isimotor-new-files-20261217.md`; Formula Truck facts:
`knowledge/topics/formula-truck-2013.md`.

## Practical rules

- These folders are **always available** for reference, lookup, and cross-checking during any task.
- Prefer native Python in this repo / `rfactortools` for pipeline integration; use third-party tools only as format oracles.
- Record new verified findings from these corpora in `CAPABILITIES.md`, `docs/binary-formats.md`, `docs/file-formats.md`, or `docs/open-issues-research.md` as appropriate, and update this index when a folder's role changes.
