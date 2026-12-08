# Open-rFactor review — pertinent findings for GTR2 conversion

**Source:** `/home/agentshare/isimotor/Open-rFactor`, read-only review (no code
imported, nothing executed from that tree). Version `0.8.0`
(`VERSION`), git HEAD `152bfc8` (2026-12-06), remote
`github.com/retromodding90/Open-rFactor`. 821 files excluding `.git`
(game/ 329 files, docs/ incl. 79 specs, tools/, packs/, themes/,
platforms/pc). Engine GPL-3.0-or-later + NOTICE §7 terms (attribution,
modified-version marking); packs carry their own licences.

**What it is:** a clean-room recreation of **rFactor 1 (isiMotor1)** in C
with a Vulkan renderer — *not* GTR2/isiMotor2 code. It ships no game
files; it reads the player's own rF1 installation. Behaviour was derived
from the original exe/files and written down in `docs/specs/*.md`
(79 French-language spec files describing the *original* exe, `sub_*`
addresses as landmarks) before being programmed (`README.md` "How it's
made", `docs/PORTING.md`).

**File mapping to our world (by function):**

| Open-rFactor (rF1) | GTR2 (isiMotor2) | Notes |
|---|---|---|
| `.veh` | `.car` | vehicle description |
| `.hdv` (+ upgrade merge) | `.hdc` + setup ranges | one chassis/suspension/driveline file |
| engine `.ini` (`Normal=`) | `.eng` | inline splice semantics differ (§3) |
| gear `.ini` | `.grb` | |
| tyres `.tbc` | `.tyr` | registry by brand name (§3) |
| `.pm` (multibody) | `.sp` | BODY/BAR/JOINT records, same names |
| GEN (`Graphics=`) rewritten to temp scene | `.cas` rewritten to vehgen scene | GTR2 analog `sub_58C300` ≈ vehgen generation |
| `.scn` | track SCN | same scene reader family |

The terms `.hdc`/`.sp` do not occur in the tree (repo-wide search);
`.cas` handling does not exist there (grep hits are `GFX_SUN_CASCADES`).
Everything GTR2-specific below is marked *inference*.

---

## 1. GMT format (`game/gmt.c`, `game/gmt.h`, `spec_modeles_voiture.md` §4)

All stored offsets are **relative to file+4**.

- `+0x000` material-library offset; `+0x004` mesh flags (stored only;
  port uses only bit `0x4000000` = omni-lit; spec documents bit `0x20`
  = "prims are triangle lists" and notes header bit and prim bit
  `0x20000000` always agree in 151,194 stock car prims — **port never
  reads the header bit**).
- `+0x008/+0x0CC` sphere radius/centre; `+0x0E4/+0x0E8` GMT LODIn/LODOut
  (stock `0/10000`); `+0x0F8` 4×4 object matrix (row vectors, all-zero =
  identity); `+0x13C/+0x148` instance pose pos+angles (6 floats);
  `+0x174/+0x178` prim count/table offset; `+0x17C/+0x180` own triangle
  list (collision only); `+0x194` mesh name (64 B, upper-cased, replaced
  by MeshFile stem at load); `+0x1D4` coded version `GMOTOR_GMT_2.`
  (encrypted form: 16 B prefix, key word at +8, MAS flag `0x8000`).
  Plain parse requires size ≥ `0x2E4` and ≥1 kept primitive, else the
  mesh is refused. Port does not refuse a bad version string (only gates
  decryption probing); spec says the original game does.

**Primitive dispatch is the real gate** (`prim_check gmt.c:539-551`):

```c
if ((tag & 0x4001u) != 0x4001u || vc==0 || vc>65535 || ic<3) reject;
if (pos + vc*32 > size || io + ic*2 > size) reject;
if (uv && uv + vc*32 > size) uv = 0;            // prim kept, UV dropped
want = (tag & 0x20000000) ? list_tris(...) : strip_tris(...);  require want>=1;
```

- Tag bits: `0x1` positions, `0x2` 8-B stream, `0x4` bump, `0x10` UV,
  `0x20` 32-B stream, `0x20000000` indexed list (else strip). In code,
  UV presence = non-zero offset (not bit `0x10`); bump = bit `0x4` &&
  offset ≠ 0; bits `0x2`/`0x20` never read — fixed offsets assumed.
- `list_tris` returns 0 if **any index ≥ vc** → prim rejected;
  `strip_to_list` skips degenerate/out-of-range tris, needs ≥1.
- Stock tags: `20004011` (141,032 prims), `20004035`, `20004015`,
  `00004011`, … — our converter's `0x20004011` is the commonest stock
  value and internally consistent (list + UV + positions, no bump).
- Vertex stream is always **32 B/vertex**: xyz@0, normal@12, diffuse
  ARGB@24, specular@28. UV block **32 B/vertex = 4 (u,v) sets**; base
  set = `base_stage.index & 3`. Bump block 24 B/vertex when present.
- Prim record (0x84 B): tag@+0, pos_off@+4, uv_off@+0xC, bump_off@+0x14,
  vcount@+0x18, icount@+0x20, index_off@+0x24, material_index@+0x38
  (all +4-relative).

**Transferable:** converted GMTs pass the rF1 prim gate structurally
(tags, bounds, indices verified offline — max index = vc−1). If GTR2
dispatches list-vs-strip on the *header* word instead of the prim tag,
header bit and prim bit must agree with the actual index layout (ours
do). Header-flags flipping alone (0x20↔0x4000000) cannot change layout
reading in rF1 semantics — consistent with our negative flag tests.

## 2. MAS archives and search windows (`game/mas.c`, `spec_shared.md` §2)

- Directory: header 0x1C B, count @+20; records **256 B from 0x1C**;
  per record flags@0, name@+4 (to NUL, 0xEC B), offset@+0xF0 (from end
  of directory), unpacked@+0xF4, stored@+0xF8. **Flag `0x10` = zlib
  member**; without it stored raw. (Legacy sequential reader exists for
  UI/movie MAS only — not vehicles.)
- Member lookup by **base name only**, ASCII-case-insensitive (bytes
  ≥0x80 not folded), first same-name member wins (hash in directory
  order).
- Scene window (`MasSearch`, ≤16 dirs / ≤16 MAS): resolution order is
  **loose files first** (game root, then each `SearchPath` folder in
  order, bare names case-insensitive vs listing), **then MAS archives
  in `MASFile` order** (base-name). `SearchPath`/`MASFile` lines
  anywhere in the GEN/SCN apply to the whole file (window opened after
  the GEN is fully parsed).
- **Physics text files (.veh/.hdv/.ini/.pm/.tbc) are loose files only —
  never MAS members** (`read_file` is a plain open). MAS is graphics/
  scene-only. *[Inference for GTR2: .hdc/.sp/.eng/.tyr resolution is
  likewise loose-file with walk-up rules, §3.]*

## 3. Vehicle file resolution, parsing, defaults (`spec_shared.md`, `spec_physique_inventaire.md`, `physics.c`)

- **VEH references** (`HDVehicle`, `Graphics`, `Spinner`, `HeadPhysics`,
  `Sounds`, `Cameras`, …): name as written in the VEH's folder, then
  **each parent up to `VehiclesDir` included**; extension added iff the
  name contains no dot. Implementation `veh_ref_find fsutil.c:467-504`.
- **HDV-named files** (`DamageFile`, `PhysicalModelFile`, `GearFile`,
  `Normal`, `RestrictorPlate`): same walk-up starting from the **HDV's
  folder**; lines in file order, **last found wins** (missing file passed
  over, base file kept).
- **Engine is inline, not last-wins**: at the `Normal=` line (or
  `RestrictorPlate=` if GDB asks) the engine file is spliced in
  *at that point* — keys before are overwritten by the file, keys after
  win; `RPMTorque` points of the last file that has any replace the
  table. Not-found engine line is passed over.
- **Tyres by registry name**: every `*.tbc` under `VehiclesDir`
  (recursive) registered by basename (cut at last dot); lookup compares
  last `TireBrand` value (or GDB override) cut at last dot,
  case-insensitively, **first registered copy wins**; a value containing
  a folder never matches. Not found in-session: brand pointer empty,
  car not refused at that point (spec, medium certainty).
- **Merged HDV (upgrades)**: base + per-`UpgradeType` chosen level's
  `HDV=` lines appended (each preceded by empty line). Level choice:
  player installed levels / AI `AIUpgradeClass` / replay code / track
  config override; unlisted type = level 0.
- **Line semantics** (`parse_kv physics.c:1346-1412`): `//` comments
  stripped outside quotes; keys/sections case-insensitive; spaces in
  `( )` irrelevant; **empty line ends the section** (HDV/TBC);
  **last occurrence wins**; `+= -= *= /=` apply component-wise to the
  current value. Range settings: `XxxRange=(min,step,n)` +
  `XxxSetting=k` ⇒ `min+step·k`, k clamped `[0,n−1]`; angles °→rad.
- **Selected constructor defaults** (original `sub_5AA540/wm8330/583AE0`):
  Mass fallback 1000 kg; Inertia (1500,1700,400); CGHeight 0.2 m;
  FuelTankMotion (560,0.7); `AdjustSuspRates=1`; `AllowNoAntiSway=1`;
  anti-sway base/rate 0; 3rd-element all 0; `SpringMult/DamperMult=1.0`;
  wheel `Spring` fallback 50000 N/m; `PushrodSpindle=(0,−0.1,0)`,
  `PushrodBody=(0,0.2,0)` m; player `BumpStage2/ReboundStage2=0/0`
  (any v≠0 ⇒ fast damper); travels/bump-stops 0; CGRear/CGRight
  fallback 0.5; PM body defaults mass 1 kg / inertia (1,1,1) / pos 0;
  tyre defaults Radius 0.325 m, Width 0.365 m, SpringBase 50000,
  SpringkPa 1000, Damper 500, RollingResistance 1000.

**Verified against our converted BMW 320si** (offline audits): pushrod
Δ per corner sane (FL Δ=(−0.200,0.240,0), L=0.312 m, c=0.769);
`SpringMult=0.94` live (not commented); body-mass gate passes
(Mass 1140 − ΣPM 53 = 1087 kg ≫ 1); tyre curves valid (Step>0, first
point 0, max ≈1.0). No defect found in those items.

## 4. Suspension/corner solver (`spec_suspension_coins.md`, `physics.c:13952-14014`)

**Structural fact:** rF1 player placement is **closed-form, no
iteration** (`mb_setup physics.c:13408-14080`, 15 analytic steps). The
only solver is the per-step multibody constraint solve (midpoint,
1/360 s). GTR2's `0x446xxx` iterative convergence loop over 4 corner
objects (stride `0x500`) is an isiMotor2 replacement — *[inference]*
which is why NaN inputs spin forever there but would only store
garbage coefficients in rF1.

Per-corner inputs (wheel blocks): `PushrodSpindle/PushrodBody`
(strut endpoints `a=wc+PushrodSpindle`, `b=wc+PushrodBody`, added
unrotated), `SpringRange/Setting`, `SpringMult`, `SpringRubber*`,
dampers + `*Mult`, signed `BumpStage2/ReboundStage2`, travels, bump-stop
rates, packer/ride-height/camber/pressure. `[SUSPENSION]`:
`AdjustSuspRates`, toe/caster, `CorrectedInnerSuspHeight` (default −1
off), anti-sway, 3rd elements, `PhysicalModelFile`, wheel track/base
forcing, `AlignWheels` (def 1), `CenterWheelsOnBodyX` (def 0).

Formulas (verified):

```
c_i  = |Δy| / L                      Δ = PushrodBody − PushrodSpindle, L = |Δ|
s_i  = 1/c_i²  if AdjustSuspRates else 1
k_i  = Spring·SpringMult·s_i         (+ SpringRubber at notch>0)
dampers × DamperMult·s_i ; thresholds × s_i
axle bar factor a = ½(s_L + s_R);  bar K = ½·value·a
k_c,i = Spring·SpringMult + ½·3rdSpring(own axle)
δ_i   = W_i / k_c,i                  (static deflection)
L0_i  = L_i + W_i / (k_c,i · s_i · c_i)   (free length)
x_b,i = (BumpTravel + RH_i + δ_i − Packer_i)/√s_i
x_r,i = (ReboundTravel + RH_i + δ_i)/√s_i
```

Corner loads `W_i`: `W=(M_body+0.5)·g`, `M_body = Mass − Σ PM-body
masses except body/fuel_tank/driver_head` (tank forced 0.5 kg inside
the sum), distributed bilinearly by `CGRear/CGRight` (CGRight = share
on the *right* wheels) + unsprung/tank moments. Tyre deflection
`δp=(g·m_ns,i+W_i)/k_p`, `k_p=SpringBase+SpringkPa·Pressure`.
Algebraic cancellation: with `AdjustSuspRates=1`,
`W/(k_c·s·c) = W·c/k_c` — `L0` stays finite as `c→0`, but `k→∞`,
thresholds →0, and the strut unit vector `Δ/L` is undefined at `L=0`.

**Singular handling:** the *original* has no guard found in specs —
formulas applied raw (`c=0` ⇒ `s=∞`; `L=0` ⇒ `Δ/L` NaN; `k_c=0` ⇒
division by zero). Guards exist only in the port (`len>1e-4`, `c`
floored 0.05, `kc>1` else δ=0, `kp>1` else 275000, radius>0.1 else
0.325) — do not mistake them for original behaviour.

**Our audits:** BAR lengths sane (BMW min 0.262 m, stock min 0.207 m);
angles sane (min sin(angle) BMW 0.078 vs stock 0.057). No singular
geometry found by length or angle.

## 5. Vehicle creation sequence and failure fallbacks (`race.c`, `physics.c`, specs)

Player sequence (`race.c:9047-9063`, original `sub_581220`):

1. `phys_set_track(GDB)` (RestrictorPlate, TireBrandOverride, heat
   mults), `phys_set_upgrades(player levels)`.
2. **`spin_race_model(veh)` first** — race GEN with upgrade tokens;
   physics wheel centres come from it (§6).
3. **`phys_load(veh)`** → merged HDV parse → engine inline splice →
   gears → tyres by registry → PM → damage → register
   gear/finaldrive/compound settings → `phys_apply_settings()`
   (builds legs/bars/CG; ends with `mb_setup()+mb_place()` for player)
   → **player-only refusals** → tyre mount.

Failure fallbacks (verified):

- **Catalogue scan (before any session):** VEH ruled out entirely
  (never listed) if basename >23 chars or duplicate; no/unfindable
  `HDVehicle`; any file named by the *base* HDV not found (check stops
  at first missing); `Cameras`/`default.cam`, `HeadPhysics`, `Sounds`,
  `Graphics` or any GEN `MASFile` not found. No default substituted.
- **In-session player refusals** (load returns 0, session proceeds with
  whatever was previously in the player object): (a) mounted compound
  unusable — a wheel's `LatCurve/BrakingCurve/TractiveCurve` missing
  from the TBC, or a curve the reader left empty (Step≤0, <3 points,
  first point ≠0, or no positive value — original divides by max=0
  giving inf coefficients); (b) multibody refusal when `mb_setup`
  fails.
- **`mb_setup` failure conditions**: PM empty; any of
  `fl/fr/rl/rr_wheel` or carrier (`*_spindle`, or `rear_axle` for rear)
  missing; `body` missing; **body mass ≤1 kg**; link to unknown body;
  >48 links or self-link; wheel without both ball joint and hinge to
  its carrier. For AI cars these do *not* refuse (old single-body kept).
- **AI unreadable vehicle → player's car used** (`veh_for ai.c:3163`:
  *"vehicle not readable, player's car used"*). Safety car defaults to
  the player's vehicle if no SC VEH defined.
- **Wheel geometry missing from model** (port fallback pos
  (±0.75,0.3,∓1.3), r=0.32; original centres from tyre instances with
  no documented fallback).

*[Inference for GTR2]* Our symptom (telemetry permanently "2003
SafetyCar", rpm 0/origin when forced-active, NaN temps rewritten per
frame) matches the rF1 pattern "player physics object never
successfully replaced": a `load_files` refusal (compound-unusable or
PM/multibody) or a scan rule-out carried into the session, after which
the only bound object is the default/SC template. Sanitizing at solver
exit can't help because the live step recomputes force from stored
corner coefficients every frame.

## 6. GEN → scene (vehgen), materials, textures, LOD (`spin.c`, `matreg.c`, `shaders.c`)

**GEN semantics (verified):** VEH `Graphics=` → GEN rewritten
(`sub_58C300`: normalize lines, strip blanks/`//` outside quotes,
upper-case; expand upgrade tokens) into temp scene `VehGenN.scn`, read
by the same scene reader as track SCNs. `Instance=` opens a block
immediately (braces not counted); nesting ≤16. **`MeshFile=` token
leftovers rejected**: a filename containing `<` is dropped entirely
(unresolved upgrade token ⇒ mesh never requested). **Same GMT cited
twice is loaded twice** (no cache).

**Load loop**: window read → `gmt_parse_full_owned/heap` →
`matreg_mesh` → `tex_kind_mesh` → `adopt_mesh`. Mesh renamed after its
MeshFile (stem, upper-cased, ≤63 B) when that differs from header name
by more than case.

**Draw suppressors** (mesh may load but not draw): `VisGroups` bit
outside load mask (instance+children skipped); instance-line
`Render=False` (registered, undrawn); MeshFile-line
`Visible/Render≠True` (not drawn); `COCKPIT`/`MIRROR` ancestor in
spinner (registered, never drawn); **`ShadowObject=`/`ShadowCaster=`
⇒ shadow-only, no drawn part** (stock spinner GENs put BODY_HI on
`ShadowObject=` — prime "fragments only" pattern).

**Material registry** (`matreg.c`): global by **exact name** (`strcmp`);
first definition of a name wins, later definitions replaced wholly
(texture included). Skipped: empty name, or any stage flagged `0x100`
(unique-per-load). 23 generic names (`WCCARBODY`, `WCWINDOW`,
`WCDRIVER`, …) renamed `#%03d` per car at load end — shared inside a
car, never by the next. Our GTR2-side analogue is the template-id
getter (`0x5e53c0`): null return ⇒ material unregistered ⇒ mesh
skipped at setup (rF1 has no template-id; unknown shader falls back
level-by-level to `L0DiffuseT0`/`L0BumpT0`, `prog=-1` still draws —
*[inference]* GTR2 is stricter and drops prims whose material creation
fails).

**Texture matching** (`spin.c:1811-1825,1845-1909`): exactly two
candidates over the whole GEN window — `<base>.DDS`, then
`<base><orig-ext>` (animated: `<base>NN` first). Registry key = base
without extension, lower-cased (`m:<base>#<frame>`) — `.TGA`/`.DDS`
same texture. No `_D`/`_S`/`_B` suffix logic (suffixes are literal
base-name parts). Miss ⇒ `tex=0`; **opaque parts still draw**, only
blended (`mat flags 0x20|0x40000`) parts with no texture are skipped.
Spaces/non-ASCII preserved verbatim. Generic liveries: exact slot
names (`wccarbody`, `wcdriver`, …) get base stage replaced by VEH
`DefaultLivery`/`Skin` candidate; no candidate ⇒ keeps own texture.

**LOD**: GEN-line `LODIn/LODOut` else GMT header `0xE4/0xE8` (stock
0/10000). Draw iff `lod_in² ≤ d² < lod_out²` (distance from whole-mesh
centre; showroom-floor parts exempt). **`LODOut ≤ LODIn` kept as
written ⇒ never drawn** — a `0/0` header with no GEN keys falls into
exactly this trap. Chained LODs (Out≈next In ±1e-4) get `Out×1.0001`.

**Our GTR2 traces** (for cross-reference): SHOWROOM renders fragments
(roof/driver/lights) with BODY missing; template-id site `0x5e70f0`
returns null for `Andy Priaulx_body.bmp`, `00001_BMW_320si_body.bmp`,
`DRIVER_BODY.TGA` (stock returns 7); loose-file copies at the exact
lookup paths (`...\1\<name>`) fixed driver texture and
`00001_..._body.bmp` (only the space-containing `Andy Priaulx_body.bmp`
still nulls); stage-combo patch to stock values and material rename
both negative. Converted `.cas` BODY lines verified clean (no
`ShadowObject=` on BODY_A/B/C — only on BODY_SHADOW_A; LOD ranges sane;
no `VisGroups`/`Render` suppression). Remaining suspects in rF1 terms:
prim-level rejection (tag mask/bounds/index≥vc — audited sane offline),
or GTR2-stricter material creation dropping prims whose template lookup
fails (rF1 would draw them untextured/fallback-shader).

## 7. Telemetry (`tools/telemetry/rf1_plugin.hpp`, specs)

There is **no `$rFactorShared$` in Open-rFactor** (grep: no occurrence).
rF1 telemetry is the **internals-plugin API**: the game loads
`Plugins/*.dll`; V3 plugin gets `UpdateTelemetry(TelemInfoV2&)` **for
the player's car at each physics update** and `UpdateScoring` ~1 Hz for
all cars when opted in. `EnterRealtime()` = "the player is put in the
car".

Offsets (x86, `static_assert`-verified): `TelemInfoV2` (780 B):
`mVehicleName[64]`@12, `mTrackName[64]`@76, `mPos`@140, `mLocalVel`@152,
`mLocalAccel`@164, `mOriX/Y/Z`@176/188/200, `mLocalRot`@212,
**`mGear`@236** (−1 R, 0 N, ≥1), `mEngineRPM`@240 (layout-derived),
`mClutchRPM`@252, `mSteeringArmForce`@272, `mFuel`@276,
`mEngineMaxRPM`@280, `mWheel[4]`@380. `TelemWheelV2` (100 B): rotation,
deflection, ride height, load, lateral force, grip fract, brake temp,
pressure, temps[3], wear@44. `VehicleScoringInfoV2` (428 B):
`mDriverName[32]`@0, `mVehicleName[64]`@32, `mLapDist`@100,
**`mIsPlayer`@148**, `mInPits`@150, `mPlace`@151, `mPos`@204.
`ScoringInfoV2` (492 B): track@0, session@64, time@68, numVehicles@88,
gamePhase@92, vehicles@488.

Note our GTR2 `$rFactorShared$` consumers use gear@240/rpm@244 —
**isiMotor2 layout differs from rF1 plugin offsets by +4** (gear 240 vs
236, rpm 244 vs 240). *[Inference]* A buffer still showing the template
name with gear 0 / rpm 0 / origin pos is diagnostic of *non-binding
upstream* (no player physics object created), not a telemetry-copy bug.

## 8. Wheel/tire/driver instance requirements (`spec_modeles_voiture.md`, `spec_placement.md`, `spin.c`)

- Instances found **by exact name** (first match under root `SLOT%03d`,
  strcmp on capitals): tyres `LFTIRE RFTIRE LRTIRE RRTIRE`, spindles
  `LFSPINDLE…RRSPINDLE`, plus `FWING RWING DEBRIS0..11 COCKPIT
  SUSPENSION HELMET ARMS BODY` (else `DRIVER`) `WHEEL BACKFIRE …`.
  **`LFTIRESPIN`, `LRSPINDLESPIN`, `LRTIRE_B` are NOT tyres/spindles** —
  they stay on the body.
- **Physics wheel centre = tyre instance origin after recentring** to
  the bounding-box centre of its meshes (best-mark meshes: `LODIn=0`
  filter). A tyre instance whose meshes all have `LODIn>0` yields no
  usable centre/box.
- `[SUSPENSION]` corrections after: `AlignWheels` (per-axle z mean + x
  recentre), `CenterWheelsOnBodyX`, and always-applied non-zero
  `Front/RearWheelTrack`, `Left/RightWheelBase` impose symmetrically.
- **`<SPIN>`/`<NOTSPIN>`** are GEN-rewriting tokens: if the race GEN
  contains either, showroom mode is chosen from the Spinner GEN; in
  race mode `<NOTSPIN>` content kept, `<SPIN>` commented. A wheel
  present only inside a `<SPIN>` block is absent from the race model.
- **Driver**: rF1 has no `FPDRIVER`; driver = `HELMET`, `BODY` (else
  `DRIVER`), `ARMS` instances, materials `WCDRIVER/WCHELMET/WCARMS`.
  PM body `driver_head` excluded from multibody and from Mass; head is
  a separate rigid body from `HeadPhysics`. Driver presence is never a
  physics-load gate in rF1 — *[inference]* if isiMotor2 gates binding
  on a driver object, rF1 gives no analogue (our FPDRIVER uncomment test
  was negative).

## 9. Specs inventory (79 files, `docs/specs/`)

Flagged pertinent (`[FMT]` formats · `[PHYS]` physics ·
`[SHADER]` materials · `[GEN]` vehgen/scene · `[TELEM]` telemetry ·
`[CREATE]` creation · `[LOD]` LOD/instances):

- **Formats/files:** `spec_shared.md` [FMT][CREATE] (resolution, catalogue
  acceptance, TBC registry), `spec_modeles_voiture.md` [FMT][GEN]
  [SHADER][CREATE][LOD] (car loading chain — central), `spec_circuits.md`
  [FMT][GEN][SHADER], `spec_scene_reflets.md` [FMT][GEN][SHADER],
  `spec_seances.md` [FMT], `spec_replay.md` [FMT] (.Vcr format).
- **Physics:** `spec_physique_inventaire.md` [PHYS][FMT] (22 groups,
  ~570 exe-read keys, defaults), `spec_suspension_coins.md` [PHYS]
  (corner formulas §2.2), `spec_multicorps.md` [PHYS], `spec_integrateur.md`
  [PHYS] (360 Hz midpoint/RK2), `spec_ai_physics.md` [PHYS][TELEM],
  `spec_pneu_joueur.md` [PHYS], `spec_transmission_joueur.md` [PHYS],
  `spec_freins_moteur.md` [PHYS], `spec_aero_joueur.md` [PHYS],
  `spec_collisions_joueur.md`/`spec_contact.md`/`spec_sol_hat.md`
  [PHYS], `spec_hdvkeys.md` [PHYS] (AI-only keys + defaults),
  `spec_garage.md`/`spec_ia_suspension.md`/`spec_ia_pneus.md` [PHYS].
- **Materials/shaders:** `spec_materiaux_textures.md` [FMT][SHADER]
  (registries by name, `<mat>_nnn` candidates, reduction; §12.1 missing/
  refused texture loses whole GMT in game), `spec_shaders.md` [SHADER]
  (register map c0–c23), `spec_shaders_restes.md` [SHADER],
  `spec_eclairage.md` [SHADER], `spec_ombres.md` [SHADER].
- **Creation/LOD:** `spec_objets_etat.md` [CREATE][LOD],
  `spec_perf.md` [LOD][GEN] (per-mesh sphere LOD, `LODMultiplier`),
  `spec_cameras.md` [GEN][LOD] (GEN detail tokens `<LOW>…<MAX>`),
  `spec_placement.md` [CREATE] (AIW placement),
  `spec_garage_moniteur.md` [CREATE] (settings/monitor),
  `spec_controle_ia.md` [CREATE] (AI takeover of player car).
- **Telemetry:** `spec_multijoueur.md` [TELEM], `spec_pc_entrees.md`
  [TELEM] (FFB = mean front-tyre lateral force × `SteeringFFBMult`),
  `spec_replacements.md` [TELEM] (material name read at +596F10),
  `spec_finitions_pc.md` [TELEM].
- **Rest** (gameplay/UI/sound, less pertinent): aides, aiguilles,
  annexes_physique, carriere, championnat, classement, ciel, commandes,
  commissaire, deformation, degats_ia, drapeaux(+joueur), effets(+restants),
  erreurs, formation(+stop), hud, interface_restante, lcd_tableau,
  menus_avant_piste, menus_seance_options, meteo, mods_seuls,
  nombre_adversaires, pages_osc, pc_entrees, pc_video, peloton(+2),
  penalites, phares, petits_systemes, reglages, retries_cockpit,
  safetycar, son, speed, stands, steer, tick, transmission_joueur
  (physics-relevant), freins_moteur, collisions_joueur, contact.

**Caution:** in-spec "Port:" paragraphs are dated snapshots (Nov–Dec
2026); `docs/PORTING.md` §14 state tables are a 2026-11-12 snapshot
superseded by later sections; `docs/ROADMAP.md` is the current gaps
list. Treat spec *game-behaviour* claims as authoritative for rF1;
treat "Port:" notes as dated.

## 10. Tools and verification method (`tools/`)

- **`tools/simtest/`**: physics test bench (only `physics.c`+`mbody.c`+
  `weather.c` et al., no race model). 32 reference modes (`wall,
  aicap, aibrake, aispin, hit, weather, tyre_*, mbrest_* ×5, collide,
  trans_*, aero_fb, drive, starter, burst, mbtime_*, aids_ham, …`)
  over 5 cars (stock Hammer/rTrainer + NSC06/AE86_N2/FBMW07 mods).
  Baselines are **locally generated, byte-compared** (`refs.sh`/
  `cmprefs.sh`, timing lines stripped); determinism claim =
  self-consistency on same machine + same `RFACTOR_ROOT` (float vs
  double builds differ legitimately in 14/32 modes). Extra modes:
  `inv` (every VEH, 3 s rest), `drive`, `mbgen`, `mbsteer`, `lat`,
  `collide`, `aitrace`, `aifuzz`, …
- **`tools/telemetry/`**: clean-room plugin ABI re-declaration
  (`rf1_plugin.hpp`, `static_assert` layouts) + recorder writing
  `rfvita_telem_%03d.csv` (player physics-update rate) and scoring
  companion (~1 Hz).
- **`tools/filefuzz/`**: fuzz targets for every reader (MAS/GMT/DDS/TGA/
  BMP/JPG/PNG/WAV/SFX/SCRIPT/ASM/SCN/AIW/COCKPIT/HLSL/STORE/WIRE/ZIP/
  NOTE) — standalone (zig cc + UBSan, guard-page inputs) and
  `--libfuzzer` (clang ASan/UBSan). Seeds are synthetic valid files.
- **`tools/check_build.py`** (compile-only gate, no game files),
  **`tools/smoke.py`** + **`tools/simlog_diff.py`** (headless run,
  sim lines byte-identical), `tools/ai_check.py`, `simscan.py`,
  `simreal_check.py`, `hatcheck.py`, `gen_physrp.py` (physics
  reference-point generator), `simlog` surveys (`tracksurvey_diff`,
  `upsurvey_diff`, `soundsurvey_diff`).
- **Car Tool correction:** no `.car`/`.hdc`/`.sp` handling in public
  sources. Public tree = interface + stub (`cartool_public.c` logs "Car
  Tool is not in this program…"); real Car Tool is closed `cartool.exe`
  (wipers module only in docs; "Create a car" greyed/`Soon`). Validation
  authority is the engine readers/specs, not Car Tool.

## 11. Transferable checklist for the converted BMW 320si

Ordered by "would produce NaN template fields + non-binding" in the
rF1 model (all mechanisms verified in port code/specs; GTR2 mapping by
function):

1. **Strut geometry**: audit per-corner `Δ=PushrodBody−PushrodSpindle`
   and `c=|Δy|/L`, `s=1/c²`. `L≈0` ⇒ unit vector NaN; `Δy≈0` ⇒
   `s→∞`, thresholds→0. **Already audited: sane** (FL Δ=(−0.200,0.240,0),
   L=0.312, c=0.769).
2. **Corner rate gate**: `k_c = Spring·SpringMult + ½·3rdSpring` must be
   >0 (original divides by zero). `SpringMult` must be live (comments
   ignored by parser). **Audited: live 0.94, SpringRange present.**
3. **Body-mass gate**: `Mass − ΣPM(except body/tank/driver_head) > 1`.
   **Audited: 1140−53=1087 kg.**
4. **PM graph integrity**: every BAR/JOINT endpoint names an existing
   body; each wheel needs ball+hinge (or JOINT&HINGE) to carrier.
   **Audited: complete, no dangling refs.**
5. **Tyre curves**: every wheel's `LatCurve/BrakingCurve/TractiveCurve`
   resolves with Step>0, ≥3 points, first point 0, positive max.
   **Audited: valid** (`Lateral`/`Default` curves present).
6. **File resolution**: physics files loose, walk-up from `.car`/`.hdc`
   folder; tyres by registry name anywhere under vehicles root (first
   copy wins; path-containing brand never matches). Files only inside
   MAS are invisible to physics. **Loose copies beside `.car` tested
   negative — refusal is in-content, not in-location.**
7. **Instance names in race variant**: exact `LFTIRE/RFTIRE/LRTIRE/
   RRTIRE` + spindles under root, ≥1 `LODIn=0` mesh each; suffixed
   variants (`*SPIN`, `*_B`) don't count; `<SPIN>`-only wheels absent
   from race model. **Pilots 240 finding (stock LOD wheel blocks fix
   BADs but hang solver) reads as: registration fixed ⇒ singular
   geometry now reaches solver — fix geometry (items 1–4), not
   registration.**
8. **Draw suppressors** (preview/session): `ShadowObject=` on BODY,
   empty LOD range (`LODOut≤LODIn` or GMT `0/0` without GEN keys),
   `VisGroups` exclusion, `Render=False`, unresolved `<token>` in
   MeshFile name. Check converted `.cas` BODY lines for all five.

Immediate offline checks suggested by this review (cheap, decisive):
- `.cas` BODY MeshFile lines: ShadowObject/VisGroups/Render/LOD ranges.
- GMT sphere/LOD header words (0xE4/0xE8 = 0/0 with GEN keys present?).
- `PushrodSpindle/Body` Δ and `c` per corner vs a stock GTR2 car.
- `SpringMult` uncommented; `Mass − ΣPM > 1`; tyre curve resolution.
- GEN instance names exact (`LFTIRE` etc.) with `LODIn=0` meshes.

Immediate in-game discriminators:
- Template-id getter (`0x5e53c0`) returns per material during SHOWROOM
  generation (BMW vs stock) — which BODY materials return null, and why
  (combo signature incl. texture names).
- GMT loader entry by filename (`BODY_A` vs `WINDOWS_A` open/read) during
  SHOWROOM — whether BODY GMTs are opened at all.
- Mega-function (`0x440xxx`) entry inputs: driver-object fields feeding
  temps (`[esi+0x24b0]` tire object +0x300 floats at `0x450f6d`).

## 12. Gaps / unverified

- GTR2 (isiMotor2) specifics have **no evidence in this tree**: iterative
  solver, template-id strictness, header-flag dispatch, `.cas`
  generation, `_D.DDS` conventions. All GTR2 statements herein are
  inference by analogy.
- Original exe vs port divergences noted where relevant (version-string
  refusal, header-flag reading, `0x100` unique suffixing, LOD multiplier
  in showroom, missing-texture policy).
- `track.c` SCN path surveyed for parity only; legacy MAS reader layout
  discrepancy (header 0x20-based) not line-audited.

*Method note: rF1 file mapping by function — `.veh`≈`.car`, `.hdv`≈
`.hdc`+setup, engine `.ini`≈`.eng`, gear `.ini`≈`.grb`, tyres
`.tbc`≈`.tyr`, multibody `.pm`≈`.sp`.*
