# `../ac2gtr2` — external converter, relevance to our goals (2026-11-29)

**Status:** read-only reference. GPLv3 (`LICENSE`), Windows/Python 3.10+, needs
NumPy, `texconv.exe`, Blender 3.6 for AC inputs, and `masunpack.exe` /
`rfactorcrypt.exe` for rF1/SCE inputs. No code, binaries or game data were
copied into this repository; its source and measurements are documented here
as facts only. Repo commits dated 2026-11-28/29.

## What it does

Converts Assetto Corsa (`.kn5`), rFactor 1 (`.scn` + `.gdb` + `.mas`) and Stock
Car Extreme / GSCE (Reiza assets) tracks into GTR2 locations: loose unencrypted
GMT v2.10 meshes, DX9 DDS textures, `.trk`, `.gdb`, `.grd`, `.AIW`, `.cam` and
composed menu images. Entry points: `build_track.py`, `convert_track.py`,
`rf1_track.py`, `gmt_gtr2.py`, `verify_install.py`; config `ac2gtr2.ini`.

## Verified format facts relevant to us (`NOTES.md`, `gmt_gtr2.py`)

- GTR2 GMT v2.10: 532-byte header, 108-byte mesh descriptors, 36-byte FaceData
  with mesh-local indices and plane distance `D`; magic at `0x08`. Aligns with
  our `gmt_format` structural model.
- Stock shader set in `GFX.GTR` includes `L2DIFFUSET0` (ColorKey `0x80` alpha
  test), `L2BUMPT0XT1` (3 stages), `L2BUMPSPECMAPT0` (5 stages with two `MATH`
  pseudo-textures). Our material-prefix checker covers only naming, not shader
  compatibility.
- `specialfx.tec` surface prefixes include `road`, `conc`, `rmbl`, `gras`,
  `grvl`/`grv`, `dirt`, `cwal`, `twall`, `grdr`. `gmt_gtr2.py` maps rF1 prefixes
  `rdax/rdta/rdcp/rged/stick → road_`, `grxs → gras_`,
  `dstg/gtrp → grvl_`, `twal → twall_`, `cem/wall/safer → cwal_`. This is a
  candidate source of *facts* for our 263 rF1 / 89 GTL / 5 GSC advisory
  material-name issues (reimplement independently; do not copy GPLv3 code).
- Stock tracks use `SearchPath=GAMEDATA\LOCATIONS\SHARED`, `MASFile=Skies_central.gtr`,
  `TeamMaps2.gtr`, `Misc.gtr` and an `Instance=skyboxi` with day/night/sun etc.
  Our TRK rewrites already reference `Misc.gtr`; skybox and instance checks are
  not in our validators.
- `Instance=` names must be ≤31 characters (gMotor 32-byte buffer); AIW
  `garagespots` must be 1..3; menu images follow `<layout[:4]>_LOD.jpg`,
  `<layout[:4]>_LOD_2.jpg`, `<layout[:3]>Thmb.tga`, `<layout>Track.bmp`.

## Concrete opportunities (not yet implemented)

1. **Material/shader adaptation:** our tree converters add absent GTR2 keys
   but do not remap rF1/GSCE custom shaders to stock `GFX.GTR` shaders or fix
   stage slicing. Their shader map is a format-fact reference for a future
   semantic material adapter — likely the largest remaining gap for in-game
   acceptance of converted tracks.
2. **Validator expansion:** `verify_install.py` checks referenced textures are
   installed, DDS files are loadable, alpha-test thresholds/ColorKey bits,
   upright normals, draw ranges, shadow receivers, missing companion files and
   31-char `Instance=`. Our `validate_output()` is much shallower; equivalent
   independently-written checks would raise confidence beyond parsing.
3. **Missing textures:** they recover shared Reiza textures from
   `ReizaCommon`/`commonmaps.MAS`/`AdPack*.MAS` and synthesize neutral 4×4
   DXT1 placeholders for any still missing. Our 44 unresolved Race07 refs are
   deliberately left unresolved; placeholders would change semantics and need
   an explicit decision before adoption.
4. **Multi-layout and SCE support:** their multi-layout isolation
   (`gmt_<layout>/`, `maps_<layout>/`) and venue-name sanitization are relevant
   to our documented Volvo/Automobilista coverage limits.

## Constraints

- GPLv3: reference only; implement any adopted behaviour independently.
- Windows-only external tools and NumPy/Blender dependencies mean its pipeline
  cannot be reproduced in this Linux environment; only its documented
  measurements and source-level format facts are usable.
