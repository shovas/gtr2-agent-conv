# Open-rFactor (rF1 clean-room recreation) — reference

Source corpus: `/home/agentshare/isimotor/Open-rFactor` (read-only;
v0.8.0, HEAD `152bfc8`, GPL-3.0-or-later + NOTICE §7). Full review:
[`docs/open-rfactor-review.md`](../../docs/open-rfactor-review.md).

## What it is

Clean-room reimplementation of **rFactor 1 (isiMotor1)** in C/Vulkan;
ships no game files, reads the player's rF1 install. Behaviour derived
from the original exe/files, specified in `docs/specs/*.md` (79 files,
French; game-behaviour claims authoritative, "Port:" notes dated) then
programmed. Physics verified by `tools/simtest` 32-mode byte-baselines.

## File mapping (by function)

`.veh`≈`.car`, `.hdv`≈`.hdc`+setup, engine `.ini` (`Normal=`)≈`.eng`,
gear `.ini`≈`.grb`, tyres `.tbc`≈`.tyr` (registry by brand name),
multibody `.pm`≈`.sp`, GEN rewritten to temp scene ≈ `.cas`→vehgen.
Physics files are **loose only** (never MAS); resolution walks up from
VEH folder (refs) or HDV folder (HDV-named files, last-found-wins);
engine splices *inline* at `Normal=`; tyres register by basename
anywhere under VehiclesDir (first wins; path in brand never matches).

## Key transferable facts

- **GMT**: offsets relative file+4; header flags word at +4 (port reads
  only `0x4000000` omni bit; `0x20` documented "prims are lists" but
  unused). Real dispatch is per-prim tag: **`tag & 0x4001` required**,
  `0x20000000` = indexed list (else strip), list index ≥ vc rejects the
  prim, out-of-bounds pos/index rejects, UV overrun drops UV only.
  Vertices always 32 B (xyz, normal, diffuse, specular ARGB); UV block
  32 B/vert = 4 sets; bump 24 B/vert when tag bit `0x4` + offset ≠ 0.
  Mesh refused if size < `0x2E4` or zero kept prims.
- **MAS**: 256 B directory records from 0x1C; flag `0x10` = zlib,
  `0x8000` = encrypted GMT; member lookup by base name,
  ASCII-case-insensitive, first wins. Scene window order: loose files
  (root, then SearchPaths) before MAS archives in declaration order;
  GEN parsed fully before window opens.
- **Materials**: registry by exact name, **first definition wins**
  (later replaced wholly incl. texture); stage-flag `0x100` =
  unique-per-load (never registered); 23 generic names renamed per car.
  Texture lookup: `<base>.DDS` then `<base><orig-ext>` over the whole
  window (no `_D` stripping). Miss ⇒ opaque still draws, blended
  skipped (rF1) — GTR2 template-id getter appears stricter (null ⇒
  prim dropped): our BODY nulls are `Andy Priaulx_body.bmp`,
  `00001_BMW_320si_body.bmp`, `DRIVER_BODY.TGA` at `0x5e70f0`.
- **Draw suppressors**: `ShadowObject=` (shadow-only — stock spinner
  GENs put BODY_HI there), empty LOD range (`LODOut≤LODIn` never draws;
  GMT `0/0` + no GEN keys traps), `VisGroups` bit outside mask,
  `Render/Visible≠True`, COCKPIT/MIRROR ancestor in spinner,
  unresolved `<token>` in MeshFile name (request dropped pre-load).
- **Suspension (closed-form in rF1; GTR2 solver is iterative)**:
  `c=|Δy|/L`, `s=1/c²` if AdjustSuspRates, `k=Spring·Mult·s`,
  `L0=L+W/(k_c·s·c)`, thresholds `/√s`; `W` from Mass−ΣPM (excl.
  body/tank/driver_head) bilinear by CG. Original has **no singular
  guards** (`c=0`⇒s=∞; `L=0`⇒Δ/L NaN; `k_c=0`⇒div0) — port adds
  floors (len>1e-4, c≥0.05, kc>1). Audited converted BMW: pushrod Δ
  sane, SpringMult live 0.94, mass gate 1087 kg, tyre curves valid,
  .sp graph complete, BAR lengths/angles sane.
- **Creation refusals (rF1)**: catalogue rule-outs (basename ≤23 chars,
  HDVehicle + base-HDV-named files + Cameras/HeadPhysics/Sounds/
  Graphics/MASFiles must exist); in-session player refusals =
  compound-unusable (missing/empty tyre curves) or multibody failure
  (missing wheel/carrier/body, body mass ≤1, dangling links, wheel
  without ball+hinge). Fallback leaves previous/template object bound —
  the pattern matching our SafetyCar telemetry symptom.
- **Telemetry**: no `$rFactorShared$` in rF1; plugin API
  (`tools/telemetry/rf1_plugin.hpp`): name@12, track@76, pos@140,
  vel@152, gear@236 (GTR2 consumers use @240 — isiMotor2 layout +4),
  rpm@240 (GTR2 @244), wheels@380.
- **Instances**: exact names `LFTIRE/RFTIRE/LRTIRE/RRTIRE` +
  `LFSPINDLE…`, first match; `*SPIN`/`*_B` don't count; physics wheel
  centre from tyre-instance bbox (`LODIn=0` meshes only);
  `<SPIN>/<NOTSPIN>` select GEN variant (race keeps NOTSPIN).
- **Car Tool**: public tree has only interface+stub (wipers module in
  closed `cartool.exe`); no `.car/.hdc/.sp` validation to mine —
  authority is engine readers + specs above.

## Not transferable / gaps

GTR2 iterative solver, template-id strictness, header-flag dispatch,
`.cas` generation specifics, `_D.DDS` conventions: no evidence in this
tree (all inference by analogy). Specs' "Port:" paragraphs are dated
snapshots; `docs/ROADMAP.md` is the current gaps list.
