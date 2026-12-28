# Source Inventory — verified game corpora and reference installations

All folders under `../` are **read-only reference material** available offline for future tasks.
Never copy game data, binaries, or third-party code into this repo.

## Primary Source Corpora (verified, surveyed 2026-11-23/24)

| Folder | Size / files | Key facts | Conversion status |
|---|---|---|---|
| `GTR2Steam/` | 1.6G / 3,964 | Primary target reference. 34 gzip `.hat` (`gMb1.000f`), 34 CUBEASF `.scn`/`.clf`; real `GameData` layout, `.car/.hdc/.eng/.tyr/.aud/.gdb/.trk/.gtr`, GMOTORMAS10 archives. GTR2's own configs are plain (JCA-encrypted ones belong to broader Race07-style installs). | Target format |
| `GTLSteam/` | 1.8G / 2,510 | GTL→GTR2 source. `.CAR` uppercase, `.gtl` type-0 archives, GTL-era GDB/classes. 3 plain `.aiw`, 31 plain `.aud`, 53 plain `.gdb`, 26 plain `.tyr`; 5 `.PHS` members (4 PAR2 recovery containers + opaque `PHYSICS.PHS`). | 11/11 locations converted; whole-game driver verified |
| `RF1Vanilla/` | 1.5G / 2,688 | rFactor 1 vanilla: 85 type-1 `.mas`, 9,662 GMTs (9,630 old layout), 120 ISI-encrypted GMTs (skip=4), 904 archived `.anm` files (fully decoded). | 16/16 locations converted; whole-game driver verified |
| `Race07Complete/` | 12G / 122k | Race 07 + DLC. Loose DDS in 3 variants incl. `RaceGMT\0`; **101/137 `.aud`, 45/77 `.dmg`, 92/124 `.eng`, 621/823 `.car`, 80/114 `.gdb`, 141/196 `.cam`, 60 `.tyr` JCA-encrypted**; 66,186 loose GMTs (census: 66,185 geometry plus one UI/menu), five `crew.gtr` GMT members, 93 HATs; 88 JCA cube maps; 192 JCA `.PSH` shaders; 20,889 `.svm` car setups. | 67/67 tracks, 33/33 cars converted+validated; whole-game driver verified |
| `Race07Vanilla/` | 2.7G / 40k | 21,687 loose DDS; census: 21,686 geometry GMTs plus one UI/menu GMT, five geometry GMT members in `crew.gtr`, and 41 loose HATs; 2 small type-0 `.gtr`; 43/43 `.aud` JCA; 8 JCA cube maps; 192 JCA `.PSH`. | 24/24 tracks, 5/5 cars converted+validated; 21,691 geometry GMTs structurally read back offline |
| `BMWM3Challenge/` | 369M / 513 | 17 `.bmw` type-0 archives, loose `.gmt/.fxm/.fxa/.lma/.car/.hdc/.eng/.tyr/.trk/.aiw`, media; 2 plain `.aud`. | Dry-run: 0 locations discovered; format delta investigation needed |
| `VolvoTheGame/` | 504M / 4,639 | SimBin JCA with **custom `volvo` key**; classified census has 2,025 geometry GMTs, one UI/menu GMT, and two HATs (the prior 2,026-GMT total combined geometry and UI); 9/9 `.aud` JCA, 8 JCA cube maps. | Vehicle conversion infrastructure exists; geometry pass preregistered |
| `CopaPetrobrasdeMarcas/` | 2.2G / 718 | 50 type-1X `.mas` (Petrobras signature), 13,679 Game-Stock-Car-signature encrypted members; 12,990 physical GMT members across 27 archives and four loose gzip HATs. | 12,990/12,990 physical GMTs passed GSC-family conversion and chunked offline GTR readback; four HATs remain unassessed |
| `GameStockCar/` | 2.1G / 809 | 48 type-1 archives, 19,995 members, 19,987 GSC-encrypted. | 10/10 locations converted; whole-game driver verified |
| `StockCarExtreme/` | 16G / 5,807 | 196 type-1 archives, 71,814 members, 62,522 encrypted members; 60,841 physical GMT members in 121 archives and five loose HATs. | 60,841/60,841 physical GMTs passed GSC-family conversion and chunked offline GTR readback; five HATs remain unassessed |
| `Automobilista/` | 35G / 14,796 | 470 type-1 archives, 111,943 members, 91,974 old-layout GMTs (91,962 GSC-encrypted); separate physical track geometry census has 92,162 GMT members across 283 MAS archives plus one RAR. | GSC family converter verified; all 92,162 physical GMTs passed exact offline GTR readback; package/runtime remain separate |
| `FormulaTruck2013/` | 4.8G / 975 | **Formula Truck 2013 (Reiza), N36–N40 offline closure 2026-12-18, Level 4 offline packages only (runtime pending/separate, no playability claim)**: 19 location dirs (18 tracks + ReizaCommon), 26/26 AIW-bearing layouts clean (32,342 TRK refs aggregate, 0 problems), 27/27 `.veh` converted/audit-clean in 2 packages (26 FTruck2013 + 1 PaceCar `F_Truck_SC`; 0 invalid/errors, 0 audit problems, 1,348 meshes/1,830 archive members/148 textures), 28/28 `.rcd` valid, 96 MAS all type-1 signature `c8cfd2d8...`, `FTruck.exe` AXS.GS.0 v2 82 resources (26 embedded `.scn` + 38 embedded vehicle configs; 0 decode failures). Representative install tree audit ok (27 cars + CampoGrande + 28 Talent + shared metadata; 0 problems/collisions); audio/UI inventory/staging with source-side missing/ambiguous residuals classified; N40 truth/archive closure complete. Read-only source; no raw game data in git; runtime cells FT-R1/R2/R3 PENDING_UNSPENT 0 attempts (`runtime-evidence/formula-truck-runtime-cells-pending-20261218/preregistration.json`). See `knowledge/topics/formula-truck-2013.md`. | Offline Level 4 complete (tracks/vehicles/install/audio); runtime pending N17/N18 separate |
| `NascarSimRacing/` | 1.9G / 7,965 | 311 type-3 archives, 26,473 CUBE MTS meshes incl. `CUBE_MTS_4.20` variant. 1,506 `.hdr`/`.dat` MP3 audio pairs (decoded by `media_tool.hdr_dat_mp3()`); 748 archived `.anm` animations. | MTS 4.10/4.20 reader implemented; partial conversion |
| `RaceRoomTheGame/` | 497M / 6,756 | Early RaceRoom sim; 4,226 loose GMTs all **JCA-wrapped** (v1) and decryptable with the **volvo** key (not the `raceroom` keys) to plain ISI-magic@8 GMTs; `gmt_semantic.read_gmt()` finds real submeshes. 1,218 DDS, 645 TGA, 245 WAV, `.car/.gdb/.aiw/.cam/.aud/.lma/.fxm/.psh/.vsh`, `.rcs` control configs (text). | JCA decryption verified; GMT structural conversion exists |
| `RaceRoomTheGame2/` | 1.1G / 15,163 | Later RaceRoom sim; 10,376 physical loose JCA v1 GMTs plus one UI/menu GMT, six loose HATs; physical GMTs use the **volvo** key and decrypt to ISI-magic@8 GMTs with submeshes. 3,209 DDS, 681 TGA, 319 WAV, 102 `.car`, 21 `.svm`, `.skn`-like skin assets, `.rcs` configs. | 10,376/10,376 physical GMTs passed chunked offline GTR readback; six HATs remain unassessed; JCA decryption verified |
| `LexusIsfTrackTime/` | 233M / 412 | rF1-era single-car time-trial: 21 type-1 `.mas` archives (e.g. `commonmaps.mas`, 44 members), 148 WAV, 116 JPG, 11 `.veh`, 5 `.scn`/`.cam`, `.rfm` mod file, plugins (RealFeel, Internals). No loose GMTs. | Single-car conversion infrastructure exists |
| `TC2000/` | 1.4G / 938 | rF1-era Argentine touring-car sim: 34 type-1 `.mas`, 188 DDS, 158 WAV, 36 `.veh`, **35 `.rcd` with a distinct 12-key "talent" driver family** (no `reputation`/`courtesy`/`recovery`) now handled by `parse_rcd()`/`validate_rcd()`, 26 `.cam`/`.gdb`/`.aiw`, 14 `.hdv`, 12 `.svm`, `.tdf` text. | RCD/talent family parser implemented |
| `SimuladorTopRace2009/` | 2.1G / 1,084 | rF1-era: 26 type-1 `.mas`, 241 DDS, 158 WAV, 118 **uppercase `.GMT`** files carrying the known Top Race 2009 ISI signature (`0xde4139f961fa2817`, enctype 0); `isi_crypt` decrypts all 118 but none expose the standard GMT magic/submeshes (same unresolved post-decryption pattern as GSC GMTs) **— NOW DECODABLE via `read_gsc_geometry()` with `skip=4`. 41 `.veh`, 40 `.rcd`, 27 `.cam`, `.tdf`, Qt DLLs. | **GMT decoding now possible via GSC decoder path** (118/118 decodable, all finite+plausible) |
| `SuperleagueFormula2009/` | 717M / 568 | rF1-era sim; 28 type-1 MAS archives, of which 13 contain 3,773 geometry GMT members; 19 `.veh`, 18 `.rcd`, 9 `.cam`, 8 `.scn`, 6 `.vcr` replays / `.aiw`, `.gdb`, `.tdf`; ISI signature `0x38af3150902cc55b` is a known enctype-1 game in `isi_crypt.GAMES`. | 3,773/3,773 geometry GMT members structurally read back offline; package texture/shader residuals remain |
| `F12000/` | 471M / 570 | 118 type-2.5 (`CUBEMAS2.50`) archives, 30,909 members; `.scn/.aiw/.veh/.tgq`. | MAS type-5 reader implemented |
| `F12001/` | 453M / 647 | 80 type-6 (`CUBEMAS4.00/4.01`) archives, 16,720 members; CUBE MTS meshes (prefixed payloads). | MAS type-6 reader implemented; MTS decoded (6,030/6,032 track .mts valid; F12001 batch root pending) |
| `F12002/` | 600M / 1,065 | 63 type-3 (`CUBEMAS4.10`) archives, 19,235 members, 13,100 MTS meshes; `.anm` corpus. | MAS type-3 reader implemented; MTS partial |
| `F1C/` | 591M / 798 | 197 type-3 archives, 21,977 members, 14,834 MTS meshes; `.anm` (unparsed originally, now decoded); direct rFactor predecessor. | MAS/MTS/ANM decoders implemented |
| `NT2003/` | 722M / 2,968 | 179 type-3 archives, 19,006 members, 10,397 MTS; `.hdr/.dat` audio, `.veh/.hdv` text. | Full text/config decoders implemented |
| `NT2004/` | 632M / 2,108 | 136 type-3 archives, 20,414 members, 14,250 MTS; `.hdr` audio, `.skn`, `.djs`. | Full text/config decoders implemented |
| `GTR1Vanilla/` | 1.2G / 3,613 | 430 type-0 `.gtr`; 33,477 GMTs with third magic at +0x04 (decoder coverage proven 8,109/8,109); 3 use `OR_GMT_1.00`. | GTR1→GTR2 GMT converter implemented; descriptor fallback 36,125/36,128 written, 0 failures; 14/14 locations packaged |
| `SportsCarGtUsa/` | 338M / 993 | 61 signature-less type-2 `.mas` (16,070 members), `.vrl` meshes, 16-byte-header+zlib textures; **2 AMBC.BMP members decoded** as 16-byte header + 768 raw RGB (5 trailing bytes in inter-member gap). | VRL→GTR2 GMT converter implemented (25 round-trip tested) |

## Secondary / Ancillary Reference Folders

| Folder | Size / files | Key facts |
|---|---|---|
| `ccgepmonitor/` | 2.7M / 65 | C# GTR2 telemetry monitor (reference only). |
| `open-rFactor/` | 14M / 22 | Educational rF1 distribution (no proprietary assets redistributed). |
| `tiw-agent-linux-folder/` | 66M / 138 | External notes from a working GTR2-on-Linux VR rig (reference only). |
| `rfactortools/` | 44M / 694 | Python package + C extension, GPLv3; source of parsing patterns; tests, CLI programs. |
| `gtr2-tools/` | 592M / 2,431 | Includes freeware `AIW Repair Utility v1.0` documenting rF1→SimBin AIW rules. |
| `guitarmaen-aiw-cam-editor-gtr2-qt/` | 9.6M / 73 | Qt5 AIW/CAM/GDB editor; authoritative Turbo Basic source for AIW/CAM field semantics. |
| `al.uigi-mirror-261124/` | 202M / 4,405 | Full Luigi Auriemma tool mirror (GPLv2 tools); reference only, no copying. |
| `quickbms_scripts/` | 13M / 2,745 | QuickBMS format scripts; `mas.bms` covers GMOTORMAS10/CUBEMAS4/ISI MAS. |
| `gtr2-agent-tools/` | 148M / 641 | CC BY-NC 4.0; `scripts/gtr2_driving/` parsers. |
| `rf2-developers-guide/` | 163M / 730 | Archived rF2 developer guide (HTML); GMT Converter.html, 3ds Max GMT file UVW Export.html. |
| `rf2-modding-resources/` | 79M / 445 | Archived studio-397.com resources; 11 rF2 PDFs. |
| `quickbts-mirror/` | 99M / 1,025 | Earlier subset of the same tool mirror. |
| `modding-tools-and-tutorials/` | 131M / 538 | Third-party tools/tutorials; `GTL2GTR2 Converter` (rename-only). |
| `Speednuts_mas_extract/` | 264K / 1 | C MAS extractor (GTR2/GTL/rF1); our `mas_tool.py` supersedes it. |
| `ac2gtr2/` | 1.5M / 32 working files (+`.git`) | External AC/rF1/SCE→GTR2 track converter repository; GPLv3, read-only reference (upstream `HelmetPlusOne/ac2gtr2`, HEAD `b5dc671`, tags `v20261124`–`v20261129`). Windows/Python 3.10+/NumPy; `texconv.exe`, Blender 3.6+ for AC, `masunpack.exe`/`rfactorcrypt.exe` for rF1/SCE. Documents GTR2 GMT v2.10 layout, stock shader/`MATH` stage remapping, `.trk`/skybox/shadow patterns, rF1/SCE material prefixes and HAT/runtime safety notes; do not invoke/copy in our Linux pipeline. Full inventory `docs/isimotor-new-files-20261217.md`; deep dive `knowledge/topics/ac2gtr2.md`. |
| `Race07Decryptor/` | 65M / 1 | .NET 8 JCA/Blowfish tool; reference only. |
| `Plugins-rFactorSharedMemoryMap.dll/` | 292K / 13 | rF1 telemetry shared-memory plugin source. |
| `Plugins-deltabest.dll/` | 444K / 22 | MIT-licensed delta-best plugin with D3D9 proxy DLL. |
| `ISI-Documentation-Archive/` | 2.5M / 17 | Archived ISI/Automobilista docs: `HDV File.md`, `Engine File (INI, ENG).md`, `SFX File.md`, `Gen File.md`. |
| `mojo66/` | 604K / 28 | Archived mojo66.de site including "How to Mod GTR Evolution". |
| `hand_selected/` | 29G / 24,943 | Curated samples (`.aud`, `.gtr`, `.car`, xval trees). Large generated output trees live here, outside the repo. |
| `legacy/` | 50M / 168 | Prior-attempt ad-hoc scripts/fixtures; hardcoded dead paths, imports absent from current `rfactortools`. |
| `old-tmp-files/` | 49M / 68 | More prior-attempt scratch: probes, GUI screenshots, `gMa1.002f` AIW fixture. |

## Additional documented reference entries (reconciled 2026-12-17)

| Folder / file | Size / files | Key facts |
|---|---|---|
| `F1CS2000/` | 471M / 570 | Byte-identical copy of `F12000/` (118 type-5 MAS read OK; same VRL format). |
| `aluigi-mirror-261124/` | 202M / 4,405 | Full Luigi Auriemma mirror (GPLv2 tools; `papers/`, `bms/`, `mytoolz/`; reference only). |
| `quickbms-mirror/` | 99M / 1,025 | Earlier subset of the same mirror; identical rfactordec/rfactorgmdec/wtcced ZIPs. |
| `quickbms_scripts/` | 13M / 2,745 | QuickBMS scripts including `mas.bms` format spec cross-check. |
| `gtl-tools/` | 16K / 1 | `gtl_files.py`: GTL `.gtl` MAS list/extract + gMb crypt notes. |
| `hat-files/` | 12K / 2 | Two text notes on GTR2 HAT purpose/generation (synthesized from AIW+TRK+GDB on first load). |
| `rF2SharedMemoryMapPlugin/` | 3.1M / 71 | GPLv3 rF2 shared-memory plugin sources; units reference only. |
| `rF2_onlineTools/` | 6.7M / 40 | Archived ISI "Creating Tracks" guide (HAT/Collide/instance flags). |
| `tools.unsorted/` | — | Remaining irrelevant scratch moved to `${TMPDIR:-/tmp}/tools.unsorted.irrelevant/`. |
| `Formula Truck 2013 - SteamPristine-261217.zip` | 4.59G / 975 files (1,093 entries incl. dirs) | Pristine archive with single top dir `Formula Truck 2013/`; uncompressed 5,125,676,286 B; exact paths+sizes match `FormulaTruck2013/` (0 mismatches), 4 sampled SHA-256 matches; no encryption. Read-only; full inventory `docs/isimotor-new-files-20261217.md`. |
| `RaceRoom_The_Game_1.zip` | 555M / 1 file | Single deflated PE installer `RRG_Setup.exe` (604,369,079 B, CRC `0x6673d6f8`, member date 2010-12-01); installer archive for already-documented `RaceRoomTheGame/` (497M / 6,756 files). Unextracted/unrun. |
| `RaceRoom_The_Game_2.zip` | 1.12G / 1 file | Single deflated PE installer `RRG_2_Setup.exe` (1,232,306,884 B, CRC `0x3682d7dd`, member date 2011-11-11); installer archive for already-documented `RaceRoomTheGame2/` (1.1G / 15,163 files). Unextracted/unrun. |
| `project/` | 155M / 284 working files (`.git` 108M) | Historical read-only git snapshot of this repository: branch `master` ahead 5 of `origin/master`, HEAD `94c1fb4` (2026-12-01), 1,416 commits, origin `shovas/gtr2-agent-conv`; 166 tracked + 118 ignored files (113 `.pyc`, 2 cache JSONs, `AGENTS.md~`, 2 uninspected `session-*.md` transcripts), mode-only dirty `hooks/pre-push`. Not game corpus/current evidence; do not copy. |
| `dirs.list` / `dirs.list~` | 867 B / 875 B | Stale read-only top-level name snapshots in `/isimotor` root (2026-11-27); both omit `ac2gtr2`, `tiw-agent-linux-folder`, `dirs.list~`, and four new entries (`FormulaTruck2013/`, `Formula Truck 2013 - SteamPristine-261217.zip`, `RaceRoom_The_Game_1.zip`, `RaceRoom_The_Game_2.zip`); `dirs.list` omits `project` while `dirs.list~` keeps stale `project`. Not authoritative; see `docs/isimotor-new-files-20261217.md`. |

## External agentshare workspace (`$AGENTSHARE`) — reference only

Shared read-only workspace outside `../`; **thorough hidden/permission-aware
refresh 2026-12-17 22:44–22:47 -0500**: final stable root **31 entries** (17
visible dirs + 3 hidden dirs + 11 hidden files; root dynamic due concurrent
shell/profile edits). **9 permission-gated root paths** (`.cache/`/`.ssh/` 700
unreadable; 7 files 600: `.bash_history`, `.gitconfig`, `.lesshst`,
`.wget-hsts`, `.viminfo`, `.bashrc_bak_26121`, `.bashrc_bak_261217`) and 4
dangling symlinks (3 `isimotor/rfactortools` git-annex pointers +
`decomp-recomp/tools/decompai/decompai_analysis_sessions`) — contents not
inspected. Accessible tree ≈336,343 files / 14,197,075,862 B incl. `.git` (80
`.git` dirs). New since 2026-12-13: `3dsimed/`, `blender/`, `forzatech/`,
`rennsport/`; refreshed `isimotor/` (21 subdirs incl. importer/tools clones and
`CrewChiefV4`), `gog2portable/` (`4d29cce`), `gtr2-agent-tools/` (`9ca43a1`),
`gtr2-agent-conv/` (`2ad7c283`), `gtr2.1/`, `decomp-recomp/`,
`gtr2-memory-operations-tool-wpf/` (68 pre-existing dirty entries),
`simwiki-files/`, `ccgep_sample_scripts/`, `gtl/`, `gtr2/` (empty),
`deleteme/`, `programming-vehicles-in-games/`. Full measured tables,
git states, licences and access limits: `knowledge/topics/agentshare-inventory.md`.
No game data/binaries/code/private state copied or executed.

## Documentation / Research Reference Folders (all read-only)

| Folder | Size / files | Key facts |
|---|---|---|
| `race07-info/` | 213M / 959 | Forum thread plus `specialfx.tec` research pack (456 DDS, 310 GMT, 160 WAV, PSDs). Documents material-name→grip/bump mapping. |
| `rf2-onlineTools/` | 6.7M / 40 | Archived rF2 "Creating Tracks" guide. `HATTarget=True` on track MTS instance definitions feeds HAT generation. |
| `ISI-Documentation-Archive/` | 2.5M / 17 | Cross-check for `simbin_text_tool` config semantics. |

## Format Identification Coverage (2026-11-24)

`media_tool.identify()` is content-based across the corpora:
- 21,180 plain GMTs (ISI magic @8)
- 45,359 JCA GMTs
- 643 `RaceGMT\0`
- 1,090 `.mas` + all `.gtr`/`.gtl`/`.bmw` archives (6 variants)
- 1,640 PNG, 479 GIF (incl. JPEG/PNG/HTML masquerading as `.gif`)
- 188 gzip `.hat`
- 1,982 NASCAR `.hdr`/`.dat`
- 21,141 `.svm`
- 2,763 `.veh`/156 `.hdv`/294 `.gen`
- 123 `.scr`/409 `.cin`
- 22 CUBEASF `.set`
- Plus plain config text families

JCA configs decrypt via `decrypt_jca_text()`; parsers live in `simbin_text_tool.py`, `isi_gm_crypt.py` decodes `//[[gM` setups (10 `.svm`, 18 `gMb1.002f`), and `gmt_semantic.decode_gsc_member()` decodes GSC-encrypted GMT geometry (skip=4; 150/150 valid).

**Top Race 2009 GMTs**: 118/118 decodable via `read_gsc_geometry()` with `skip=4` — all have finite and plausible geometry. Same ISI 16-byte header encryption pattern as GSC GMTs.

Remaining opaque: GTTF fields 7/9/40/44/48/52/56/60, `PHYSICS.PHS`, `.hdr` index table, 4 E30 wiper FXM files.

## Runtimes

- GTR2 Dedicated.exe runs a full session under Wine and consumed converted TRK/AIW
- GTR2Config.exe (Wine 11.21, Xvfb, no-hardware) save/OK persists verified Config.ini diffs
- UMU-Proton+DXVK sandbox loads menus/monitor, enters cockpit, drives full lap plus pit-in bonus
- DISPLAY:79 available via Xvfb :79 (1280x1024x24, -nolisten tcp)
