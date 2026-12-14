# Workstream status snapshot (historical, 2026-12-12)

Moved verbatim from `AGENTS.md` (2026-12-13). This is a **historical snapshot**;
the authoritative live status is `docs/current-mission.md` (§2 verified state,
§3 workstreams) and `docs/conversion-matrix.md`.

The project maintains multiple concurrent workstreams, each converting content
from a different simulator family. Snapshot contents:

- **Race07** (converted-track acceptance): wedge resolved, sky structurally fixed,
  session entry possible via v2.2; car acceptance achieved with binary patches;
  FootController crash fixed (6 critical HDC keys added); remaining: on-track
  driving, telemetry
- **rFactor 1**: 16/16 locations converted, whole-game driver verified; vehicle-side
  inventory complete (272 .veh, 23 .hdv, 18 .pm, 47 .gen, 42 .scn); all 12 critical
  Bip01/suspension/inertia HDV keys present in 96-100% of files
- **GTL**: 11/11 locations converted; whole-game driver verified; HAT generation
  operational
- **GameStockCar**: 10/10 locations converted; whole-game driver verified
- **Automobilista**: GSC-family converter verified; 91,962 old-layout GMTs addressed
  via batch conversion
- **RaceRoom**: converter `raceroom_to_gtr2.py` verified — loose JCA GMTs decrypt with
  `volvo` key to GTR2-layout (write as-is) or `RaceGMT\0` variant (via
  `race_gmt.to_gtr2_gmt`); 60/60 sampled across both games convert cleanly
- **BMW M3 Challenge**: format delta investigation needed
- **Top Race 2009**: GMT decoding complete — 118/118 decodable via
  `read_gsc_geometry()` with skip=4
- **Superleague Formula 2009**: full corpus coverage — 6 locations, 19 .veh
  (27 keys), 18 .rcd (talent, 15 values), 3 .cam, 6 .scn all parse successfully
- **TC 2000**: RCD/talent family parser implemented
- **F1 2000/2001/2002**: MAS archive readers implemented
- **NASCAR SimRacing**: MTS 4.10/4.20 readers implemented
- **VRL (SCGT)**: VRL→GTR2 GMT converter implemented

No single simulator needs to reach perfection before progressing on others. The
shared conversion infrastructure (MAS, GMT, JCA decryption, HAT, physics key
maps) is generalized across engine families where possible.
