# Formula Truck 2013 corpus (`../isimotor/FormulaTruck2013`)

Refresh date: **2026-12-17 22:22–22:28 -0500**. Read-only inventory/probe;
no source files were modified, extracted into the repo, or executed. This topic
answers what is present, what format evidence we have, what is still unknown,
and what it means for the project goal of converting every isiMotor-lineage
simulator to GTR2.

## 1. Identity and completeness

| Fact | Evidence |
|---|---|
| Location | `../isimotor/FormulaTruck2013/` resolves through the shared read-only `../isimotor` symlink (target path omitted) |
| Size / files | 4.8 GiB disk; **975 files**, **117 subdirectories**, 5,125,676,286 bytes total; mtime 2026-12-17 21:27:48 -0500 |
| Identity | Reiza Studios Ltda (`uiData/credits.txt`); `FTruck.exe` manifest: `FTruck Steam`, version 1.0.2.0, "Powered by GameShield" |
| Executable | `FTruck.exe` 2,719,760 B, PE32 GUI i386, PE timestamp 2013-03-06 13:51:55 UTC, SHA-256 `6761e54d2da5326e9897aa3859c834a4d3743ff15d895f8f1b4a56a4de8750ac` |
| Pristine archive | `../isimotor/Formula Truck 2013 - SteamPristine-261217.zip` 4,925,494,927 B; 975 files under `Formula Truck 2013/`; exact path+size match to extracted tree (0 mismatches), 4 sampled SHA-256 matches, no encryption |
| Root helpers | `../isimotor/FTruck Config.exe`, `FTruck Dedicated.exe`, `RealFeelPlugin.ini`, `G27Plugin.ini`, `TrackMapPlugin.ini`, plugins/DLLs, `Support/` (104 files incl. DirectX redistributables), `uiData/` (44 files incl. `UI.MAS`, `credits.txt`), `UserData/` 18, `Plugins/` 86, `ReplayFridge/` 4, `Music/` 8.5 MiB, `MovieFiles/` 7.3 MiB |

Completeness caveat: this is a structural inventory, not a conversion run or
runtime acceptance. The ZIP is the immutable pristine copy; the extracted tree
is read-only.

## 2. Content denominators (measured)

- **Tracks/locations:** `Gamedata/Locations/` has **19 directories** = 18 track
  locations + shared `ReizaCommon/`. There are **26 layouts**, all AIW-bearing,
  each containing `.AIW`, `.gdb`, `.cam`, `.cin`, loading JPG and mini TGA:

| Location | Layouts (26) |
|---|---|
| Brasilia | `BrasiliaFTruck`, `BrasiliaFTruckAlt` |
| BuenosAires | `BuenosAires`, `BuenosAires12`, `BuenosAires15`, `BuenosAires8` |
| CampoGrande | `CampoGrande` |
| Caruaru | `Caruaru` |
| Cascavel | `Cascavel` |
| Cordoba | `Cordoba` |
| Curitiba | `CuritibaFTruck`, `CuritibaFTruckAlt` |
| Floripa | `Floripa` |
| Goiania | `Goiania` |
| Guapore | `Guapore` |
| Interlagos | `InterlagosFTruck` |
| Jacarepagua | `Jacarepagua2005`, `JacarepaguaFTruck`, `JacarepaguaOval` |
| Londrina | `LondrinaFTruck` |
| Salvador | `Salvador` |
| SantaCruz | `SantaCruz` |
| Spielberg | `Spielberg`, `SpielbergShort` |
| Taruma | `Taruma` |
| Velopark | `VeloparkFTruck` |

  There are **0 loose track `.scn` and 0 loose `.trk` files**; the only loose
  `.scn` files are `Vehicles/MultiplayerVehicle.SCN` and `Vehicles/Vview.scn`.
  `Locations/` also has `commonmaps.MAS`, `terrain.tdf`, 19 `.tdf` total, and
  13 shared `ReizaCommon/` MAS sky/ad archives.
- **Vehicles:** **27 `.veh`** = 26 in `FTruck2013/` plus 1 PaceCar
  (`Vehicles/PaceCar/F_Truck_SC/F_Truck_SC.veh`). The 26 truck entries are
  spread across **6 makes / 15 teams**: FC (2 teams, 3 veh), Iveco (3, 4),
  Mannheim (3, 5), Skane (3, 5), Volvo (3, 4), VW (1, 5). Loose vehicle assets:
  147 DDS, 9 `.gen`, 28 `.ini`, 2 `.sfx`, 1 `.pm`, team `.mas` archives; 28
  `.rcd` driver files in `Talent/FTruck2013/`.
- **Audio:** `Gamedata/Sounds/` has 181 WAVs across Ambient (9)/CRASH (32)/
  Default (10)/`Formula_Truck` (113)/TireSurface (17), plus 1 non-WAV file in
  `Pit/`; 196 WAVs overall in the tree.
- **Archives:** **96 MAS files** (68 `.MAS` + 28 `.mas`; 4,533,459,279 bytes):
  70 under `Locations/`, 23 under `Vehicles/`, 1 each under `Scripts/`,
  `Shared/`, and `uiData/UI.MAS`. Every one starts with the 16-byte signature
  `c8cfd2d8ced8e6c9caddd8bebba6bf90`, i.e. standard `mas_tool.MAS_TYPE1`
  (identical sampled signatures in `GameStockCar/`, `StockCarExtreme/`,
  `Automobilista/`; Copa uses the type-1X first-6-byte variant). Read-only
  `python3 mas_tool.py list .../Vehicles/cmaps.mas` works.

## 3. Format evidence and gaps

- **AIW/config text:** sampled layout AIW is plain text `//[[gMa1.002f (c)2007
  ...]]` with `[Features]`/`[GRID]` etc.; sample Brasilia AIW declares
  `waypointspan=4.90`, `pitlanes=1`, `startinggrid=104`, `pitspots=52`,
  `garagespots=3`, `auxspots=8`. Layouts also ship `.gdb`, `.cam`, `.cin` and
  `.tdf`.
- **Embedded EXE container is present and readable at directory level:**
  read-only `python3 gsc_exe_tool.py list ../isimotor/FormulaTruck2013/FTruck.exe`
  reports **AXS.GS.0 version 2, 82 resources**. These include **26 `.scn`
  track resources whose embedded paths match all 26 layout directories**
  (e.g. `Gamedata\Locations\Brasilia\BrasiliaFTruck\BrasiliaFTruck.scn`) and
  vehicle resources not loose on disk — `.hdv`/`.gen`/`.sfx`/`_Susp.pm` for
  the 6 makes, `FTruck2013_Tyres.tbc`, PaceCar `.gen`/`.hdv`/`.sfx`/`_susp.pm`/
  `_tires.tbc`, `Plugins\FTruck.dll`, `Plugins\ReizaFTruck.dll`,
  `rFm\reiza1.rfm`, `steam_api.dll`, `.keyMan`, `.globalSettings`, `.index`/
  metadata records.
- **Not verified yet:** we did not extract/decrypt AXS.GS.0 resources, so we
  cannot yet claim the embedded `.scn`/`.hdv` payloads decode cleanly or that
  the GSC/AMS key+mapping path applies unchanged. We did not probe member-level
  encryption/decryption of MAS payloads or GMT conversion counts. No packaged
  GTR2 tracks/cars exist and no runtime testing has been done.

## 4. What this means for our project goals

1. **Coverage denominator closes an `ABSENT` gap.** Formula Truck was a
   declared simulator with no local corpus; the source corpus is now present
   with measured denominators: **26 AIW-bearing track layouts in 18 locations**
   (plus shared ReizaCommon) and **27 `.veh` / 28 `.rcd`** vehicles/drivers.
   `docs/simulator-coverage.md` and `docs/conversion-matrix.md` now record it as
   **present, Level 1 source inventory**, not `ABSENT`; no conversion or runtime
   credit is implied.
2. **Strong Reiza/GSC-family reuse signal.** All 96 MAS archives are standard
   type-1 (`MAS_TYPE1`, identical header to GSC/SCE/AMS), layouts use
   AIW/GDB/CAM/CIN/TDF text configs, `.veh` entries use Reiza-style fields
   (`Classes="reiza2"`, `HDVehicle`, `Graphics`, `Sounds`, `Category="Formula
   Truck 2013, FC"`), and `FTruck.exe` is an AXS.GS.0 version-2 container. Our
   existing `mas_tool.py`, `simbin_text_tool.py`, `gsc_exe_tool.py`,
   `source_vfs.py`, `track_to_gtr2.py` embedded-scene path, and vehicle batch
   overlay architecture are the natural starting point. **This is a hypothesis
   to verify on intake, not a conversion claim.**
3. **The likely first blocker is the same embedded-resource problem solved
   for SCE/AMS.** There are no loose track `.scn` files and no loose `.hdv`
   vehicle physics files; both are present as named AXS.GS.0 resources in
   `FTruck.exe`. Until a bounded read-only extraction/decryption probe validates
   those 26 `.scn` and embedded `.hdv`/`.gen`/`.tbc` resources (keys, LZMA/LZ4
   modes, text/geometry sanity), track and car conversion claims must stay
   unmeasured.
4. **Next bounded work (not yet executed):** probe `gsc_exe_tool`/`source_vfs`
   embedded-resource resolution on one layout + one truck, confirm MAS member
   format/encryption and AIW/GDB text parse, then add Formula Truck to the
   coverage/denominator-driven conversion plan as a Reiza-family candidate
   workstream. Do not spend runtime attempts or claim playability from this
   inventory.

## 5. Related docs

- `docs/formula-truck-2013-integration-plan.md` — proposed N36–N40 / FT-1..FT-5
  execution mission plan, gates, denominators, budgets, and runtime handoff.
- `docs/isimotor-new-files-20261217.md` — full 65-entry root inventory (this
  corpus, pristine ZIP, RaceRoom installer ZIPs, `project/` snapshot, stale
  `dirs.list*`).
- `docs/simulator-coverage.md`, `docs/conversion-matrix.md` — declared-scope
  reconciliation and maturity levels.
- `knowledge/SOURCES.md`, `docs/corpus-reference.md` — source indexes.
- `docs/current-mission.md` §12 N11 (coverage reconciliation card).
