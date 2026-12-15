# Simulator coverage reconciliation and missing-corpus intake

Authoritative live status/plan remains `docs/current-mission.md` (§2/§10/§12/§13); the maturity table is `docs/conversion-matrix.md`. This page makes every declared simulator in `knowledge/topics/simulator-inventory.md` explicit with its local corpus folder(s), denominator/provenance, and status, and records intake prerequisites for declared simulators without a local corpus. It was reconciled against local corpora on 2026-12-15.

## Declared simulator -> local corpus reconciliation

| Declared simulator | Local corpus folder(s) | Measured denominator / coverage evidence | Track level | Car level | Provenance / notes |
|---|---|---|---|---|---|
| GTR2 (target) | - | reference corpus: `GTR2Steam/` (also target format reference) | reference | reference | Reference target; not a conversion source. |
| Sports Car GT | `SportsCarGtUsa/` | Tracks: 61/61 `.mas` archives packaged v3 (13,292 VRL converted, 1 failed `VEGA/FNCE02`, 2,588 copied, 15,880 written). Cars: legacy `dat/VEHICLE.MAS` parser/pairing done (56 `.VEH` + 1 `.VHS`, 6 CDB VRLs each); GTR2 car mapping open. | 4 | 0/1 partial | `docs/full-conversion-plan.md`; archive `scgt_vehicle_probe_20261215.json`; no loose `.veh/.car`. |
| F1 2000 | `F12000/` | Tracks: 17/17 layouts (14,177 converted, 0 failed, 17,898 written); shared CDB/CMAPS resolved. Cars: 50 archive members, 0 failed; 25,392/25,392 sampled VRLs decoded. | 4 | 3 | `docs/current-mission.md` §12.0/§13; `docs/conversion-matrix.md`. |
| F1 Championship Season 2000 | `F1CS2000/` | Byte-identical copy of F12000: 17/17 layouts (same counts); cars same batch path as F1 2000. | 4 | 3 | Identical source hashes verified 2026-12-12; `docs/conversion-matrix.md`. |
| F1 2001 | `F12001/` | Tracks: 17/17 layouts (13,803 converted, 3 failed malformed `.mts`, 19,172 written); cars: 29 archive members, 17 `.hdv`→`.hdc`. Family MTS batch 90,416/90,419 (3 `not_cube_mts`). | 4 | 3 | `docs/conversion-matrix.md`; `docs/current-mission.md` §12. |
| F1 2002 | `F12002/` | Tracks: 17/17 layouts (16,180 converted, 0 failed, 23,325 written); cars: 115 archive members, 129 textures, 13,100 MTS members. | 4 | 3 | `docs/conversion-matrix.md`; embedded MTS materials emitted (template fallback). |
| F1 Challenge 99-02 | `F1C/` | Tracks: 14,834 MTS members decoded; full MTS-family run wrote 90,416/90,419 (200/200 sampled re-parse). Cars: 42 archive members, 132 textures. | 3 | 3 | `docs/conversion-matrix.md`; `docs/current-mission.md` §2.2. |
| NASCAR Thunder 2003 | `NT2003/` | Tracks: 60/60 layouts v3 (25,968 converted, 0 failed, 56,692 written); cars: 760 archive members, 760 textures, 70/70 `.hdv`→`.hdc`. | 4 | 3 | `docs/conversion-matrix.md`; 2 source-side AIW bitfield warnings. |
| NASCAR Thunder 2004 | `NT2004/` | Tracks: 26 track folders v3 (14,095 converted, 0 failed, 18,542 written); cars: 236 archive members, 239 textures, 81 `.skn` skins parsed. | 4 | 3 | `docs/conversion-matrix.md`. |
| NASCAR SimRacing | `NascarSimRacing/` | Tracks: 125/125 layouts v3 (120,939 converted, 0 failed, 167,295 written); cars: 823 archive members, 1,533 textures. | 4 | 3 | `docs/conversion-matrix.md`; MTS 4.20 skinned vertex/bone decoding added 2026-12-13. |
| GTR (2004) | `GTR1Vanilla/` | Tracks: 14/14 locations packaged (33,127 converted, 6,875 copied, 3 failed `GMOTOR_GMT_1.00`, 40,002 written); cars: 232 car stubs, 960 archive members. | 4 | 3 | `docs/conversion-matrix.md`; reused TRKs rewired to GTR2 shared names. |
| GT Legends | `GTLSteam/` | Tracks: 11/11 locations whole-game (0 invalid; material parity 384/397 existing in stock GTR2); cars: 96 car stubs, 201 archive members. | 4 (historical Level 5 load/lap evidence) | 3 | `docs/conversion-matrix.md`; `knowledge/topics/vehicles.md`; GTL track historically loaded/lapped 2026-12-06 (runtime repro currently blocked). |
| Race – The WTCC Game | alias via `Race07Complete/` (no separate corpus) | Covered only as part of Race07Complete/Race07Vanilla family; no standalone local corpus. Not separately measured. | unmeasured | unmeasured | `docs/corpus-reference.md`; alias row (denominator not separable from Race 07). |
| Race 07 and all expansions | `Race07Complete/`, `Race07Vanilla/` | Tracks: 67/67 converted, 0 validation failures; 107 distinct/150 instance unresolved texture refs (44 missing source, 61 ambiguous cross-track, 2 fragment artifacts). Cars: 33/33 converted, 0 validation failures. | 4 | 4 | `docs/conversion-matrix.md`; `conversion_status.py`; cars accepted by client with binary patch (Level 5 partial). |
| GTR Evolution | alias via `Race07Complete/` | No standalone local corpus; content treated as part of Race07Complete family. Not separately measured. | alias/unmeasured | alias/unmeasured | Declared scope alias; `docs/conversion-matrix.md` absent-corpus note. |
| STCC titles | alias via `Race07Complete/` | No standalone local corpus; STCC-family content treated as part of Race07Complete family. Not separately measured. | alias/unmeasured | alias/unmeasured | Declared scope alias; `docs/conversion-matrix.md` absent-corpus note. |
| Race On | alias via `Race07Complete/` | No standalone local corpus; content treated as part of Race07Complete family. Not separately measured. | alias/unmeasured | alias/unmeasured | Declared scope alias; `docs/conversion-matrix.md` absent-corpus note. |
| BMW M3 Challenge | `BMWM3Challenge/` | Tracks: 1/1 track dir (GP+SP TRKs), 0 invalid; cars: 2/2 vehicle dirs (BMW M3 + Safetycar), 35 archive members, 33 textures, 0 failed. | 4 | 4 | `docs/conversion-matrix.md`; 26/26 same-name GMTs byte-identical to stock GTR2. |
| Volvo – The Game | `VolvoTheGame/` | Tracks: 2,026/2,026 GMTs written; Chayka 1,161 + Gothenburg 396 meshes packaged, 0 failed; cars: 454 meshes, 856 archive members, 0 failed. | 3 | 3 | `docs/conversion-matrix.md`; layout denominator beyond packaged layouts not yet counted. |
| RaceRoom The Game | `RaceRoomTheGame/` | Tracks: 4,226/4,226 GMTs written, 0 errors; Hockenheim GP/National/Short packages complete (4,009 GMTs each, 0 failed); cars: 202 meshes, 840 archive members, 0 failed. | 4 | 3 | `docs/conversion-matrix.md`; `.aiw` 51/53 shared keys, `.cam` 20/21, `.gdb` 86 shared. |
| RaceRoom The Game 2 | `RaceRoomTheGame2/` | Tracks: 10,377/10,377 written (9,405 as-is + 972 racegmt-converted), 0 errors; Hockenheim 3 layouts (12,045) + Imola/Laguna/Nurburgring (5,878) complete; cars: 469 meshes, 1,385 archive members. | 3 | 3 | `docs/conversion-matrix.md`; Hockenheim packages predate media fix—regenerate on demand. |
| rFactor | `RF1Vanilla/` | Tracks: 16/16 locations, 0 invalid/errors; source inventory 272 `.veh`, 23 `.hdv`, 18 `.pm`, 47 `.gen`, 42 `.scn`. Cars: representative `rTrainer` 24 `.veh`→`.car`, 51 meshes, 167 members, 6 `.cas`, 0 unresolved; older 12-dir batch rerun pending. | 4 | 4 representative | `docs/current-mission.md` §2.2; archive `rf1_rtrainer_batch_20261215.json`. |
| ARCA Sim Racing | ABSENT | No local corpus. Unmeasured; not a failure. | missing corpus | missing corpus | See missing-corpus intake checklist below. |
| Game Stock Car and subsequent releases | `GameStockCar/` | Tracks: 10/10 locations whole-game; 13/13 layouts complete (21,799 GMTs converted, 4,111 copied, 0 failed, 25,910 written). Cars: representative `PaceCar/VectraGT_SC` 1 `.car`, 117 meshes, 243 members, 4 `.gtr`, clean validation/physics (302.4 hp/1,540 kg); source vehicle denominator and full batch pending. | 4 | 4 representative | `docs/conversion-matrix.md`; archive reports; only one GSC folder present (`GameStockCar`). |
| Stock Car Extreme | `StockCarExtreme/` | Tracks: 70/70 layouts packaged (140,126 GMTs converted, 1,485 failed, 157,283 written). Cars: `.veh` packaging implemented; source incomplete 502/503 `.veh` reference `.hdv` absent (27 unique); strict validator rejects incomplete cars; representative `F_Classic` 14 cars/86 meshes/300 members clean. | 4 | 3 partial | `docs/current-mission.md` §2.2/§13 N1; archive `sce_fclassic_batch_20261215.json`. |
| Copa Petrobras de Marcas | `CopaPetrobrasdeMarcas/` | Tracks: 6/6 layouts packaged (12,038 converted, 28 failed). Cars: embedded EXE overlays decode 17 configs; representative `CamaroSS_SC` (1 car/129 meshes/231 members) and `Marcas` (17 cars/781 meshes/1,003 members, 0 unresolved after GenString tokens) clean. | 3 | 3 partial | `docs/corpus-reference.md`; archive `copa_marcas_batch_20261215.json`. |
| Automobilista | `Automobilista/` | Tracks: 122/122 layouts packaged (50,873 converted, 2,445 failed, 214,587 written); `Caruaru` v2 audit clean. Cars: `.veh` packaging implemented; 1,268/1,310 `.veh` reference missing `.hdv` (92 unique); embedded EXE configs encrypted/unsupported; `ARC_Camaro` correctly rejected. | 4 | 3 partial | `docs/current-mission.md` §2.2; archive `audio_ui_inventory_20261215.json`; AMS embedded blocker. |
| Lexus IS F Track Time | `LexusIsfTrackTime/` | Tracks: oldgmt 1,712/1,712 written; 3/3 layouts packaged (1,603 converted, 0 failed); carryover 1,573 validated; cars: 11 archive members, 0 failed. | 4 | 3 | `docs/conversion-matrix.md`; `docs/current-mission.md` §2.2. |
| Superleague Formula 2009 | `SuperleagueFormula2009/` | Tracks: 3,734/3,773 GMTs written; 6/6 layouts packaged (3,636 converted, 0 failed); cars: 91 archive members, 0 failed. | 3 | 3 | `docs/conversion-matrix.md`. |
| Top Race 2009 | `SimuladorTopRace2009/` | Tracks: 18,190/18,311 GMTs written; 24/24 layouts packaged (36,588 converted, 2 failed, 24 TRKs); cars: 118 meshes, 359 archive members, 0 failed. | 3 | 3 | `docs/conversion-matrix.md`; `skip=4` GSC geometry decoder. |
| TC 2000 | `TC2000/` | Tracks: 18,574/18,888 GMTs written; 24/24 layouts packaged (30,332 converted, 2 failed); cars: 156 archive members, 0 failed; 14 `.hdv`: 11 convert, 3 binary variant unsupported. | 3 | 3 | `docs/conversion-matrix.md`; 35 `.rcd` 12-key talent family handled by `parse_rcd()`. |
| Turismo Carretera titles (incl. Simulador Turismo Carretera and STC 2012) | ABSENT | No local corpus for Simulador Turismo Carretera or STC 2012. Unmeasured; not a failure. | missing corpus | missing corpus | See missing-corpus intake checklist below. |
| Formula Truck | ABSENT | No local corpus. Unmeasured; not a failure. | missing corpus | missing corpus | Listed in the absent-corpus reconciliation; see intake checklist. |
| rFactor 2 and other later isiMotor-derived titles | ABSENT for rFactor 2 | No local rF2 corpus; `MAS2Extract`/rf2 docs only reference tools. Unmeasured; not a failure. | missing corpus | missing corpus | See missing-corpus intake checklist below; rF2 `GMOTOR_MAS_2.90` reference only. |

Legend: levels follow `docs/conversion-matrix.md` (0–4 offline, 5–6 runtime blocked). `ABSENT` means no local corpus exists and the row is explicitly unmeasured rather than failed. Alias rows (Race – The WTCC Game, GTR Evolution, STCC titles, Race On) have no independent local corpus; their content is covered only through `Race07Complete`/`Race07Vanilla` and is not separately denominator-counted. `reference`/`unmeasured`/`partial` statuses are deliberate and must be refined only with new evidence.

## Missing-corpus intake checklist

No local corpus exists for the five titles below (also summarized in `docs/conversion-matrix.md`). Treat expected layout/format notes as **hypotheses to verify on intake**, not facts. All corpora are read-only reference material under `../isimotor/` (never copied into git); disk/process limits follow `docs/resource-limits.md` and scratch outputs follow `docs/tmpdir-policy.md`.

### ARCA Sim Racing

- **Expected layout (verify):** Likely rFactor-era ISI layout (`GameData/Vehicles` with `.veh/.hdv/.ini/.gen/.sfx/.pm/.tbc`, `GameData/Locations` with `.scn/.trk/.aiw/.gdb/.cam/.mas`); verify before relying on paths.
- **Likely format family (verify):** rF1-era text configs + ISI MAS (probably type-1 `.mas`); may include encrypted GMT payloads. Do not assume GSC/AMS keys until sample-verified.
- **Licensing/read-only:** keep source install read-only; no game data/binaries/third-party code in git; reports only under `../gtr2-project-archive/` with manifest update.
- **First inventory command:** Inventory with `python3 corpus_assets.py <root> --json` plus `mas_tool.py` archive read on a bounded sample; then classify tracks/cars with `track_to_gtr2.py` dry-run and `vehicle_batch.py --dry-run` once a root is known.
- **Acceptance criteria before converter claims:** record exact folder layout and source denominators per content type; classify archive/container and config formats with sample evidence; identify encryption/decryption keys or blockers; only then add a converter adapter/task card with bounded tests and archived report.

### Simulador Turismo Carretera

- **Expected layout (verify):** Likely rF1-era Argentine series layout (`GameData/Vehicles`, `GameData/Locations`, `.veh/.rcd/.hdv/.mas`); verify directory names from actual intake.
- **Likely format family (verify):** Likely rF1-era text configs + type-1 MAS; `.rcd` talent family should be probed with `simbin_text_tool.parse_rcd()` before conversion.
- **Licensing/read-only:** keep source install read-only; no game data/binaries/third-party code in git; reports only under `../gtr2-project-archive/` with manifest update.
- **First inventory command:** Run `corpus_assets.py` inventory, list `.veh/.rcd/.hdv/.mas` denominators, probe a bounded MAS sample with `mas_tool.py`, and compare with TC 2000 adapter behavior before assuming reuse.
- **Acceptance criteria before converter claims:** record exact folder layout and source denominators per content type; classify archive/container and config formats with sample evidence; identify encryption/decryption keys or blockers; only then add a converter adapter/task card with bounded tests and archived report.

### STC 2012

- **Expected layout (verify):** Likely rF1-era Brazilian Stock Car layout (`GameData/Vehicles`, `GameData/Locations`); verify from actual folder layout—do not assume it matches SCE/AMS.
- **Likely format family (verify):** Likely rF1-era configs + ISI MAS; possible GSC-family encrypted members. Verify signatures with `mas_tool.py`/`isi_crypt.py` sample before decoding.
- **Licensing/read-only:** keep source install read-only; no game data/binaries/third-party code in git; reports only under `../gtr2-project-archive/` with manifest update.
- **First inventory command:** Inventory with `corpus_assets.py`, sample archive read with `mas_tool.py`, and run bounded `vehicle_batch.py --dry-run` / track dry-run only after root/layout classification.
- **Acceptance criteria before converter claims:** record exact folder layout and source denominators per content type; classify archive/container and config formats with sample evidence; identify encryption/decryption keys or blockers; only then add a converter adapter/task card with bounded tests and archived report.

### Formula Truck

- **Expected layout (verify):** Likely Reiza GSC-family layout (`GameData/Vehicles`, `GameData/Locations`, possibly EXE-embedded vehicle configs); verify paths and EXE resource container first.
- **Likely format family (verify):** Likely GSC-family type-1X MAS and text configs; embedded EXE config decryption may be encrypted (same class as AMS blocker)—do not assume decodable until byte sanity passes `gsc_exe_tool`/`source_vfs` text gate.
- **Licensing/read-only:** keep source install read-only; no game data/binaries/third-party code in git; reports only under `../gtr2-project-archive/` with manifest update.
- **First inventory command:** Inventory directories with `corpus_assets.py`, identify executable/resources with `gsc_exe_tool.py` list bounded sample, and run `source_vfs.load_embedded_vehicle_resources()` sanity check before conversion claims.
- **Acceptance criteria before converter claims:** record exact folder layout and source denominators per content type; classify archive/container and config formats with sample evidence; identify encryption/decryption keys or blockers; only then add a converter adapter/task card with bounded tests and archived report.

### rFactor 2

- **Expected layout (verify):** `Packages/*.rfcmp` / installed `Installed/Vehicles` + `Installed/Locations` layout, not original rF1 GameData; `.mas` v2.90 (`GMOTOR_MAS_2.90`) containers.
- **Likely format family (verify):** rF2 MAS 2.90 and rF2-specific `.veh`/`.hdv`/`.gmt`/`.mas` semantics; current converters target rF1/ISI-era formats and `MAS2Extract` is reference-only. No conversion claim until format-specific work is planned.
- **Licensing/read-only:** keep source install read-only; no game data/binaries/third-party code in git; reports only under `../gtr2-project-archive/` with manifest update.
- **First inventory command:** Inventory `.rfcmp`/Installed tree with `corpus_assets.py --suffix`, read sample MAS 2.90 headers with `mas_tool.py` to confirm unsupported/known variant, then create dedicated task card only with evidence.
- **Acceptance criteria before converter claims:** record exact folder layout and source denominators per content type; classify archive/container and config formats with sample evidence; identify encryption/decryption keys or blockers; only then add a converter adapter/task card with bounded tests and archived report.

## Consistency notes

- The declared scope list lives in `knowledge/topics/simulator-inventory.md`; all bullets there map to rows above (including explicit alias/absent rows).
- Local corpus folder existence is checked by `tests/test_simulator_coverage.py`; absent rows are the only rows allowed to say `ABSENT`.
- `docs/conversion-matrix.md` rows for present corpora must correspond to rows here; update both together when new measurements land.
- `docs/full-conversion-plan.md`, `knowledge/SOURCES.md`, and `docs/corpus-reference.md` remain the detailed per-corpus format/plan references.
