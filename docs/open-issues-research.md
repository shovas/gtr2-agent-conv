## Independent GMT parse check across converted rF1/GTL trees (2026-11-29)

Parsed every GMT member of the 70 rF1, 53 GTL and 55 GameStockCar whole-game
output archives with `gmt_format.parse_gmt()`: 8,220 + 7,406 + 16,784 =
**32,410 GMTs, 0 parse failures**. `validate_materials.check_gmt()` flags 263
rF1, 89 GTL and 5 GSC materials whose names look like terrain but lack a SimBin
`GRAS`/`GRVL`/`ROAD`/`DIRT` prefix; these are advisory naming diagnostics on
source-derived material strings, not structural errors. Some names carry a
garbled high-byte prefix in the source data. A future material-prefix adapter
should be evidence-driven, not a blanket rewrite.

## Physics-value preservation across all 33 cars (2026-11-29)

Ran `vehicle_physics_checks.compare()` for every converted Race07 team after
the full refresh. Source `.eng`/`.grb`/`.hdc` files were decrypted into a
temporary mirror (read-only corpora untouched) so the checker could see
plaintext. **33/33 cars preserved** torque curves, gear-ratio pools and
selected gear ratios, with zero differences and matching torque-point counts.
This is a structural/differential check of the transferred values; it does not
establish in-game physics acceptance, and it is separate from the 7 advisory
template-horsepower warnings documented above.

## HAT branch u32 words are not counts or bounds (2026-11-29)

Inspected the two u32 words at branch nodes of 3Brno's decoded tree (38,218
branches). Reinterpreting them as f32 gives values in the track coordinate
range (median −325, min −1634, max +916); they are uncorrelated with child leaf
counts (|r| ≤ 0.014) and match a child's min/max/mean x or z within 0.01 only
~5% of the time (chance level). They correlate modestly with child centroid x
(r≈0.62) and z (r≈0.27) but are not a simple split coordinate or bounding box.
Subtree leaf counts, meanwhile, halve exactly as the decoded
`hat_bisection_count()` recursion predicts, so the node framing is sound and
the remaining question is spatial sampling, not split logic. No decoder claimed.

## Physics warnings are template placeholders (2026-11-29)

Classified the 7 advisory physics warnings in the 100-item report. Five are
"derived 525/556 hp differs from declared 425 hp" (Cadillac, Cadillac_Race,
Camaro_Race, Challenger_Race, Charger_Race), one is Caterham (derived 200 vs
declared 260) and one is Volvo_C30's missing tire radius. Race07 source `.hdc`
files contain **no `Horsepower` key at all** (0 of 42 files across 59 team
folders), so the declared value comes from the GTR2 template and is not a
source value the converter could preserve. The derived figure is an estimate
from the source torque curve, which *is* transferred intact. Overwriting the
template `Horsepower` with that estimate would replace an authored value with
a model-derived one — unsafe without authoritative data. Volvo_C30 genuinely
ships no `.tyr`, so its tire radius cannot be recovered locally. These warnings
are therefore advisory template/content gaps, not conversion defects; no code
change is justified.

## External `../ac2gtr2` reference reviewed (2026-11-29)

Inventoried the GPLv3 AC/rF1/SCE → GTR2 converter (1.4 MB, commits
2026-11-28/29) without running it (Windows/NumPy/Blender/external executables
are required) and without copying any of its code. Its `NOTES.md` and
`gmt_gtr2.py` provide independent GTR2 facts: 532-byte GMT v2.10 headers with
108-byte mesh descriptors and 36-byte FaceData; stock `GFX.GTR` shaders
`L2DIFFUSET0`, `L2BUMPT0XT1`, `L2BUMPSPECMAPT0`; `specialfx.tec` prefixes and an
explicit rF1→GTR2 prefix map; AIW `garagespots` 1..3 and 31-char `Instance=`
limits. `verify_install.py` checks referenced textures, DDS loadability, alpha
thresholds/ColorKey, upright normals, draw ranges and companion files — checks
our validators do not yet make.

Relevance to open work: (1) a material/shader adapter for our 263 rF1 / 89 GTL /
5 GSC advisory names and rF1 custom shaders is the largest candidate gap for
in-game acceptance; (2) equivalent independently-written validator checks
would strengthen structural confidence; (3) their neutral 4×4 DXT1 placeholders
for missing textures are a possible but semantics-changing option for our 44
unresolved Race07 refs; (4) multi-layout isolation and venue sanitization are
relevant to Volvo/Automobilista support. A deeper source pass the same day
added GTR2 runtime hazards (HAT degenerate/needle/distant triangles crashing
`SpecialFX::Init()`, AIW `pitspots`/grid limits, path/Instance limits,
coincident-face flicker) and the bounded ordered-map parallelism pattern to the
topic doc. A corpus cross-check then separated target-specific constraints from
converter heuristics: `garagespots ≤3` holds in every GTR2/GTL/rF1/GSC/SCE/AMS
AIW but 8 Race07 sources (and 8 converted outputs) carry 6–40; `Instance=` ≤31
holds for all 26,944 GTR2 names but Race07 uses up to 48 (127 long names in
converted TRKs); HAT needle triangles exist in stock GTR2 HATs, so that rule is
not universal. These are candidate converter fixes, not proven engine rules.
Details: `docs/format-findings.md` §0b, `knowledge/topics/ac2gtr2.md`;
repository inventory: `knowledge/SOURCES.md`.

## JCA-encrypted GMT texture refs were invisible to the converter (2026-11-29)

An end-to-end stem audit of 67 converted Race07 tracks found 386 distinct
material image references with no same-stem archive member. Root cause: the
track converter parsed source GMTs **before** decrypting them. `parse_gmt()`
silently returns zero materials on JCA-wrapped bytes, so `_collect_texture_refs()`
never saw their texture strings, while `add_file()` later stored the decrypted
GMT with those strings intact. Example: Brno's `AD_STRUCTURE_00.gmt` has 0
materials when parsed raw but 2 materials / 12 strings after decryption,
including `BANNER_REGULAR_METAL`. Fixed by decrypting the file bytes at read time
before the magic check, parsing and reference collection. A quick regression
converts a JCA-wrapped synthetic GMT and verifies the referenced texture is
copied into the output archive. Targeted re-runs: Brno now resolves the added
references (only genuinely absent `banner.dds` remains unresolved); Chayka 1,
Okayama_2010 2 and Karlskoga_10 25 unresolved refs are unchanged. A full
100-item refresh after the passing test ladder (3,402.4 s) still produced
100/100 valid items and revealed the previously invisible material references:
textures 22,061→23,606, materials 4,834→18,728, resolved dependencies
925→2,470, and reported unresolved refs 44→211 (the old 44 was an undercount).
Re-running the original stem audit cut dangling material refs from 386 to 98;
the remainder are genuinely absent or ambiguous names. Classification of the
158 distinct unresolved basenames with the cached corpus index: 81 have no
candidate at all, 63 are ambiguous by exact name and by stem, and 14 have no
exact match but an ambiguous stem; **zero** have a unique exact or stem payload.
No further automatic texture resolution is safe without new contextual evidence.

## Converted material shaders absent from stock GTR2 (2026-11-29)

Built the stock GTR2 shader inventory by scanning all 623 GTR2 archives and
collecting `L0/L1/L2*` material strings from parsed GMTs: **56 distinct labels**.
A seeded sample of 10 converted archives per whole-game output (seed 7) then
counted shader strings not present in that inventory:

| Output | Shader strings sampled | Non-stock | Distinct labels | Top mismatch |
|---|---|---|---|---|
| rF1 | 1,272 | 38 | 1 | `L0SPECULARMAPT0` (38) — ac2gtr2 maps it to `L0SPECULART0` |
| GTL | 6,516 | 34 | 1 | `L1DIFFUSET0T1XT2` (34) — not in ac2gtr2's map, needs stage analysis |
| GSC | 17,582 | 942 | 9 | `L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0` (636) → ac2gtr2 maps to `L2BUMPCMAPSPECMAPADDALPHAREFLECTT0` |

Other GSC mismatches include `L2BUMPSPECMAPT0MULT1MULT2CUSTOM` (106),
`L1T0MULT1LERPT2T3ALPHACUSTOM` (81), `L2CMAPADDT0` (50),
`L2BUMPCMAPADDALPHAREFLECTT0` (29) and `L2CMAPSPECADDT0` (28). These are
sampled counts, not exhaustive, and the stock inventory is derived from
material strings rather than a `GFX.GTR` file (none is present in our GTR2
corpus). They give a prioritized, evidence-backed target list for an
independently-written shader adapter; see `knowledge/topics/ac2gtr2.md`.

A follow-up stage-count check compared the number of strings in the shader's
own level block (until the next `L0/L1/L2` label): stock `L0SPECULART0` has 576
materials with **0** textures and converted rF1 `L0SPECULARMAPT0` has 719 with
**0** — a name-only remap is stage-compatible for that case. By contrast stock
`L2BUMPCMAPSPECMAPADDALPHAREFLECTT0` has 6/13/8 textures (13/3/1 materials)
while converted GSC `L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0` has 8 or 18 (603/108);
a name-only remap there would be unsafe and needs stage slicing. Recommendation:
implement the rF1 remap first if a shader adapter is undertaken; defer the GSC
cubemap-shader family.

Refinement from a direct string-layout comparison: the 8-string GSC majority
(e.g. `AMBULANCE_LOD01.GMT`) has exactly the stock layout
`base×3, spec, bump, cubemap, MATH, MATH` (6 textures + 2 MATH, 8 strings after
the shader), matching stock `L2BUMPCMAPSPECMAPADDALPHAREFLECTT0` materials such
as `MORGAN_AERO_COCKPIT.GMT`. The 18-string cases (pit-stand materials) contain
repeated fragments like `AND03B.DDS`, i.e. malformed source material strings,
not a different GTR2 stage layout. So a name-only remap is stage-compatible for
603/711 (85%) of the sampled GSC materials; a future remap should gate on the
8-string layout and leave or flag the 108 malformed ones, rather than defer the
whole shader family.

Post-refresh measurement with the same seeded 10-archive samples and stock
inventory: rF1 non-stock strings fell **38 → 0**, GSC fell **942 → 360** (62%
reduction), and GTL fell **34 → 0** after the stage-supported name remap
(a final 11/11 GTL refresh left 0 old labels in 971 GMTs carrying the stock
one). GSC's
remaining labels are led by `L2BUMPSPECMAPT0MULT1MULT2CUSTOM` (106),
`L1T0MULT1LERPT2T3ALPHACUSTOM` (81), the malformed cubemap name (54 in this
sample) and `L2CMAPADDT0` (50) — candidates for further stage-compatible maps.

Stock analogue search for the remaining GSC labels found **zero** stock shader
names starting with `L2BUMPSPECMAPT0MULT`, `L1T0MULT`, `L2CMAPADDT0` or
`L2BUMPCMAPADD` (apart from the already-handled alpha-reflect target). Those
360 sampled strings have no direct rename target in GTR2's stock material
inventory; fixing them needs stage-level synthesis or producer evidence, not a
name substitution. Deferred.

A raw stage-slice comparison confirmed this decisively. Zeroing the 64-byte
shader-name field makes 153,501 stock stage blocks collapse to only 52 distinct
signatures (most are empty templates), so raw-block equality is not a usable
discriminator. Comparing the *texture string sequences* is: the dominant GSC
`L2BUMPSPECMAPT0MULT1MULT2CUSTOM` slices carry 10+ textures
(`ROADA`, `ROADDETAIL`, `ROADRACINGLINE`, ...), while stock `L2BUMPSPECMAPT0`
has 4–5 entries plus `MATH` pseudo-textures; `L1T0MULT1LERPT2T3ALPHACUSTOM`
even embeds another shader name (`GRASSVERGESHADER`) in its slice. A name-only
remap would attach incompatible stages. Any future adapter needs explicit
stage-index slicing (the approach ac2gtr2 uses) or producer evidence; no safe
name substitution exists for these labels.

A prototype using ac2gtr2's published stage maps
(`L2CMAPADDT0 → L2CMAPT0`, `L1T0MULT1LERPT2T3ALPHACUSTOM →
L1DIFFUSET0T1XT2T3` with stage indices `(0,1,2,3)`) was tested without wiring
it into the converters: name-field substitution plus null padding parses
**129/129** and **62/62** sampled GSC GMTs and produces the target shader label.
However the resulting stage-string counts are **4–5** for `L2CMAPT0` versus
**9** in all 19 stock `L2CMAPT0` materials, and our GTR2 corpus contains **no**
`L1DIFFUSET0T1XT2T3` reference materials. A name-only remap would therefore
ship incompatible stage counts; ac2gtr2 avoids this by rewriting the per-level
texture slices (`_rewrite_rf1_materials`), which is a separate format feature
we have not implemented. Prototype rejected; no code change.

The sole GTL mismatch `L1DIFFUSET0T1XT2` was **resolved**: raw 264-byte stage
blocks at index 1 are identical to stock `L1DIFFUSET0XT1T2` except the name and
one tail-field value already present in the stock distribution, and GTL already
uses the stock name elsewhere. The name-only remap is implemented and verified
(0 old labels after refresh). String counts alone were too coarse; the raw
stage-slice comparison was the decisive evidence.

After wiring the two stage-compatible remaps and refreshing GSC (10/10,
1,548.5 s, 0 invalid/errors), the seeded non-stock count fell **360 → 310**:
all 50 `L2CMAPADDT0` strings became stock `L2CMAPT0`, and the 81
`L1T0MULT1LERPT2T3ALPHACUSTOM` strings became the ac2gtr2 target
`L1DIFFUSET0T1XT2T3` (absent from our GTR2Steam inventory, so still counted
non-stock locally, but stage-compatible per on-disk slice counts). The
remaining dominant labels are `L2BUMPSPECMAPT0MULT1MULT2CUSTOM` (106, no
published map) and cubemap strings (54) that were still unresolved at that
point. Runtime-safety validator: 0 errors.

The cubemap remap was then enabled after proving those strings were a
string-extraction artifact (real stage2 slice `(7,6)` matches the stock
layout). A further GSC refresh (10/10, 1,618.6 s) removed **all** old cubemap
shader GMTs and cut the seeded non-stock count **310 → 256**. Remaining leaders:
`L2BUMPSPECMAPT0MULT1MULT2CUSTOM` (106, no published map),
`L1DIFFUSET0T1XT2T3` (81, mapped target absent from our stock inventory),
`L2BUMPCMAPADDALPHAREFLECTT0` (29) and `L2CMAPSPECADDT0` (28). Safety: 0 errors.

Archive/loose-file scan (2026-12-01, read-only): searched 4,941
`.mas/.gtr/.gtl/.gfx` archives under the local `rfactortools2gtr2` tree for
member-data strings of 9 previously-reported undefined GSC shader names. Only
`L2BUMPSPECMAPT0MULT1MULT2CUSTOM` matched (102 hits), all in
`hand_selected/phase4_copa/out/GameData/Locations/Brasilia/BrasiliaMesh.gtr`
converted GMTs (usage, not shader definition). The other 8 names had 0 hits in
scanned archives: `L2BUMPSPECMAPT0SHADOW`, `L2BUMPSPECADDMULTT0`,
`L2SPECULARMAPT0SHADOW`, `L2DIFFUSET0REFLECT`,
`L2CMAPSPECMAPADDGRAYSCALEREFLECTT0SHADOW`, `L2CMAPADDALPHAREFLECTT0SHADOW`,
`L2SPECULART0SHADOW`, `L2DDIFDIFMASKMULTBUMPBUMPT0`. A separate loose-file scan
(4,216 files with `.fx/.fxh/.hlsl/.shader/.txt/.def` extensions across the same
tree) also found 0 hits for those 8 names. Negative evidence for local
archive/loose shader-def presence; not proof defs don't exist outside this tree.

Superseded prediction: the earlier 2,038 old-cubemap GMTs were split into
1,750 "well-formed" and 288 "malformed" by string count; after the raw stage
inspection all 2,038 proved stage-compatible and were remapped. A source-side
pre-conversion scan of GameStockCar `.mas` archives found only 24 raw
occurrences and no parsed materials with that shader, so pre-conversion counts
are not predictive — check converted output.

## Race07 unresolved-ref artifact audit (2026-11-30, corrected 2026-12-01)

Read-only scan of the stale `${TMPDIR:-/tmp}/opencode/race07_whole/` converted GMTs
against the 158 distinct unresolved basenames in `conversion-report.json`.
Classification: a basename is a **split-boundary artifact** when no bounded
whole-filename occurrence exists in any converted GMT but unbounded mid-token
occurrences exist (the GMT string extractor split a fixed-size field).

**2026-12-01 correction:** regenerated `docs/race07-unresolved-ref-context.json`
from the current stale report + converted GTR GMT scans, validated against report
summary (158 distinct / 211 instances, exact match). Per track-report instance,
refs with no bounded converted-GMT occurrence are classified as split/unbounded-only;
refs with bounded occurrences are genuine/mixed. Corrected totals:

- **39/158 distinct basenames pure split-artifact (40 instances)** - no bounded
  converted-GMT occurrence in any reporting track.
- **119/158 distinct basenames genuine-or-mixed (171 report instances total; 169 bounded + 2 split)** -
  at least one bounded converted-GMT context. Two refs are mixed:
  `2.dds` (1 bounded, 1 split) and `d.dds` (1 bounded, 1 split).
- **0/158** missing from report classification; report distinct/instances match exactly.

The earlier 2026-11-30 28/130 split/genuine split is superseded by this
validated per-instance regeneration.

The collector fix in `race07_to_gtr2.py` (`_image_ref_is_bounded`) prevents
these artifacts in future conversions. No whole-game refresh was run, so the
stale report totals on disk are unchanged; the instance totals above are
derived from stale report counts using the read-only classification.

Context check (read-only, same converted output, corrected 2026-12-01): all
119 genuine-or-mixed basenames have at least one bounded GMT occurrence with
track/material context. Top by stale-report instance count: `banner.dds` (6, Brno
ads), `line_01/02/03.dds` (4 each, power lines), `cone.dds` (4),
`copy.dds`/`ambulance.dds`/`asphalt_tem.dds`/`border01.dds` (3 each). These are
genuine missing/ambiguous assets, not collector artifacts; basename-only
resolution remains ambiguous.

Stock inventory check (read-only, corrected): `L1DIFFUSET0T1XT2T3` occurs in **0**
GTR2Steam/Race07Complete **GameData** archive members, but it **is defined** in
shader packs outside GameData: `GTR2Steam/gfx.gtr::DIFFUSE.GFX` declares
`ShaderName=L1DiffuseT0T1xT2T3` (also present in GTLSteam gfx.gtl and several
other ISIMotor coreshader packs). So it is absent from local stock GameData
materials but present in GTR2 shader definitions; stock-material usage remains
unconfirmed.

## Converted shader-definition audit vs GTR2 gfx.gtr (2026-11-30, read-only)

Heuristic: GMT material strings matching `^L[012][A-Z0-9_]+$` with shader
keywords, not present in `GTR2Steam/gfx.gtr` 143 `ShaderName=` defs. This
captures shader-like names/tokens; it can include engine tokens or truncations.

- **GSC whole (7406 GMTs):** 4 undefined names / 499 instances (see below).
- **Token classification (read-only):** `L2USEVERTEXPIXEL` / `L1USEVERTEXONLY`
  are absent from gfx.gtr ShaderName defs but present in stock GTR2 GameData GMT
  materials (28,500 / 15,778 instances across 17,117 GMT files in GTR2Steam
  archives). Treat as engine/stage tokens, not undefined custom shaders.
- **Race07 whole (53,335 GMTs):** excluding token-like USEVERTEX*, remaining
  shader-like undefined names are 14 / 5,509 instances: `L2BUMPSPECMAPT0SHADOW`
  (4,189), `L2BUMPSPECADDMULTT0` (762), `L2SPECULARMAPT0SHADOW` (241),
  `L2DIFFUSET0REFLECT` (204), `L2CMAPSPECMAPADDGRAYSCALEREFLECTT0SHADOW` (61),
  others <=19; 4 look truncated.
- **GTL whole (7,406 GMTs):** excluding USEVERTEX*, 1 / 1 (`L2BUMP`, truncated).
- **rF1 whole (8,220 GMTs):** excluding USEVERTEX*, 20 / 1,699; notable real-looking:
  `L1DIFFUSET0LERPT1VERTEXALPHA` (502), `L0DIFFUSET0LERPT1VERTEXALPHA` (499),
  `L2SPECULARMAPT0LERPT1VERTEXALPHA` (487); several truncations.
- **Stock GTR2 GameData GMT usage check (read-only):** checked selected real-looking
  undefined names from GSC/Race07/GTL/rF1 audits against 17,117 stock GTR2 GMT
  files. All full non-token names checked were **0** in stock GTR2 materials,
  except `L2BUMPSP` (8, exact match - likely truncation artifact, not a valid
  shader def). Confirms they are not stock GTR2 material tokens like USEVERTEX*.
- **ShaderName-def search in shader-named archives (2026-11-30, read-only, 52
  archives matching *shader*/gfx):** of 25 real-looking non-token names checked,
  16 have `ShaderName=` defs in non-GTR2 ISIMotor coreshader packs (e.g.
  CopaPetrobrasdeMarcas, LexusIsfTrackTime, Reiza/hand_selected coreshaders);
  9 have 0 def hits in shader-named archives: `L2BUMPSPECMAPT0MULT1MULT2CUSTOM`,
  `L2BUMPSPECMAPT0SHADOW`, `L2BUMPSPECADDMULTT0`, `L2SPECULARMAPT0SHADOW`,
  `L2DIFFUSET0REFLECT`, `L2CMAPSPECMAPADDGRAYSCALEREFLECTT0SHADOW`,
  `L2CMAPADDALPHAREFLECTT0SHADOW`, `L2SPECULART0SHADOW`,
  `L2DDIFDIFMASKMULTBUMPBUMPT0`. "Def exists elsewhere" != GTR2-compatible; "no
  def hit" in this narrow scan is not exhaustive proof of absence.

## Track-local source presence for genuine unresolved refs (2026-11-30, read-only, corrected)

Checked 130 genuine bounded unresolved refs (stale summary) against source track
trees in `Race07Complete/GameData/Locations/<track>`:

- **55/130** have a unique exact-basename match in at least one context track's
  source tree (0 ambiguous exact matches there); **73/130** have no such
  track-local exact match. **2** refs appear in track variants with matches.
- **0** stale per-track unresolved refs have an exact basename present in the
  same source track tree that reported them unresolved (checked 38 tracks with
  unresolved refs). The 55 matches are in other tracks, not the reporting track.
- Fresh-conversion spot checks (tmp, current code): Chayka, Curitiba_2007,
  Brands_Hatch_2007, Nurburg converted cleanly for the sampled refs; this is
  consistent with those tracks not reporting those specific refs unresolved.
- Implication: same-track local-copy rule is not justified. Cross-track unique
  copies may be relevant, but current converter already attempts corpus/asset
  resolution; bounded refresh needed to measure true residuals.
- **Bounded fresh-conversion sample (2026-11-30, tmp, current code):** Valencia,
  Brno, Curitiba (stale unresolved 1 each: `banner.dds`) → fresh unresolved
  identical (`banner.dds`, 0 removed, 0 added). Confirms `banner.dds` is a
  genuine unresolved ref in these tracks, not stale-report drift.
- **Split-artifact fix effect sample (2026-11-30, tmp, current code):** Mantorp
  1→0 (`x_01.dds` removed, `split_artifact_refs_ignored=1`), Mantorp_10 1→0
  (`x_01.dds`, 1), Valencia_2007 9→5 (removed `_s.dds`, `eat_g.dds`,
  `eral_s.dds`, `indow04.dds`; 0 added; `split_artifact_refs_ignored=6`).
  Confirms boundary filter removes real split-artifact unresolved refs on
  fresh conversion.
- **Cross-track source-match sample (2026-11-30, tmp, current code):** Hill
  stale/fresh 1/1 (`cone.dds` still unresolved), Sturup 1/1
  (`track_asphalt_02.dds`), Puebla 5/5 (`van_kw.dds`, `van_michelin.dds`,
  `van_roos.dds` still unresolved; 0 added, 0 ignored). Race07-locations hash
  check shows ambiguity: `cone.dds` 6 files/4 uniq, `track_asphalt_02.dds` 4/4,
  `van_kw.dds` 6/5, `van_michelin.dds` 6/4, `van_roos.dds` 5/4. Cross-track
  source presence alone is insufficient; converter correctly refuses ambiguous
  matches.
- **Additional fresh sample (2026-11-30, tmp, current code):** Zandvoort_2007
  1→1 (`zan_grass03.tga`, 0 ignored), Estoril_2007 3→2 (removed `wall01.dds`,
  `split_artifact_refs_ignored=1`), Magny-Cours 5→5 (0 ignored). Mix of genuine
  unresolved refs and split-artifact removal.
- **Additional fresh sample (2026-11-30, tmp, current code):** Valerbanen 3→3
  (0 ignored), Laguna_Seca 2→2 (0 ignored), Pau 1→1 (`mult_generick_temp.dds`,
  0 ignored). All genuine unresolved refs persisted.
- **Additional fresh sample (2026-11-30, tmp, current code):** Brno_2007 3→3
  (0 ignored), Istanbul 6→6 (0 ignored), Oschersleben_2007 3→3 (0 ignored).
  All genuine unresolved refs persisted.
- **Additional fresh sample (2026-11-30, tmp, current code):** Poznan 2→2
  (`cone.dds, grass_04.dds`), MidOhio 2→2 (`cone.dds, logored.dds`),
  Brands_Hatch_2007 2→2 (`bh_asphalt_a.dds, tree_test.dds`); 0 removed/added,
  0 ignored each.
- **Additional fresh sample (2026-11-30, tmp, current code):** Marrakech 4→1
  (removed `ld_04_window.dds, metal.dds, rama2_refl.dds`, `split_artifact_refs_ignored=3`),
  Estoril_2008 3→2 (removed `avilha_add.dds`, ignored 1), Chayka 1→0
  (removed `01.dds`, ignored 1). Confirms further split-artifact removals.
- **Additional fresh sample (2026-11-30, tmp, current code):** Okayama 2→2,
  Okayama_2010 2→2 (`ambulance.dds, sand_03_c.dds`), Imola_2008 5→5
  (`_n.dds, ambulance.dds, fence_03.dds, road_01a.dds, road_asphalt_a.dds`);
  0 removed/added, 0 ignored each. Note: `_n.dds` in Imola_2008 has many
  unbounded split occurrences (e.g. `STRUCTURE_*_N.DDS`) but also a bounded
  occurrence in `PIT_BUILDING.gmt` (`_STRUCTURE_01_EXTRA _N.DDS`), so the
  collector correctly retains it as a real ref; it remains genuinely unresolved.
- **Additional fresh sample (2026-11-30, tmp, current code):** Vara 6→2
  (removed `_10.dds, arlan_02.dds, hoken_01.dds, kglass.dds`; persisted
  `_grass.dds, _small.dds`; `split_artifact_refs_ignored=4`), Zolder09 6→6
  (0 ignored), Monza_2007 2→2 (0 ignored).
- **Additional fresh sample (2026-11-30, tmp, current code):** Porto 3→3
  (0 removed/added, `split_artifact_refs_ignored=1`), Nurburg 5→2
  (removed `_asphalt_a_s.dds, d.dds, s.dds`, ignored 5), Curitiba_2007 11→11
  (0 ignored).

## Aggregate fresh-conversion measurement (2026-12-01, read-only, tmp)

Reconverted all 38 stale-unresolved Race07 tracks individually (current code,
temp output, stale report as baseline). Command output:

- `tracks 38 stale 211 fresh 176 removed 35 added 0 ignored 44`
- `changed_tracks 12`: Chayka 1→0 (1,0,1), CrownePlazaRaceway 18→17 (1,0,1),
  Estoril_2007 3→2 (1,0,1), Estoril_2008 3→2 (1,0,1), Imola_2007 22→19 (3,0,7),
  Macau_2007 17→5 (12,0,12), Mantorp 1→0 (1,0,1), Mantorp_10 1→0 (1,0,1),
  Marrakech 4→1 (3,0,3), Nurburg 5→2 (3,0,5), Valencia_2007 9→5 (4,0,6),
  Vara 6→2 (4,0,4).

Interpretation: 35 stale unresolved refs removed with 0 added; 44 split-artifact
refs ignored total (9 ignored but not present in stale unresolved list:
Imola_2007 +4, Nurburg +2, Valencia_2007 +2; plus Porto had `ignored=1` with
no unresolved-ref delta). These are split-boundary fragments ignored by the
collector but not all listed as unresolved in the stale report. This measures
the split-boundary fix effect on the stale-unresolved track set; it is **not**
a whole-game refresh on disk and does not change the stale report.

| Track | stale | fresh | removed | added | ignored |
|---|---:|---:|---:|---:|---:|
| Brands_Hatch_2007 | 2 | 2 | 0 | 0 | 0 |
| Brno | 1 | 1 | 0 | 0 | 0 |
| Brno_2007 | 3 | 3 | 0 | 0 | 0 |
| Chayka | 1 | 0 | 1 | 0 | 1 |
| CrownePlazaRaceway | 18 | 17 | 1 | 0 | 1 |
| Curitiba | 1 | 1 | 0 | 0 | 0 |
| Curitiba_2007 | 11 | 11 | 0 | 0 | 0 |
| Estoril_2007 | 3 | 2 | 1 | 0 | 1 |
| Estoril_2008 | 3 | 2 | 1 | 0 | 1 |
| Hill | 1 | 1 | 0 | 0 | 0 |
| Imola_2007 | 22 | 19 | 3 | 0 | 7 |
| Imola_2008 | 5 | 5 | 0 | 0 | 0 |
| Istanbul | 6 | 6 | 0 | 0 | 0 |
| Karlskoga | 25 | 25 | 0 | 0 | 0 |
| Karlskoga_10 | 25 | 25 | 0 | 0 | 0 |
| Laguna_Seca | 2 | 2 | 0 | 0 | 0 |
| Macau_2007 | 17 | 5 | 12 | 0 | 12 |
| Magny-Cours | 5 | 5 | 0 | 0 | 0 |
| Mantorp | 1 | 0 | 1 | 0 | 1 |
| Mantorp_10 | 1 | 0 | 1 | 0 | 1 |
| Marrakech | 4 | 1 | 3 | 0 | 3 |
| MidOhio | 2 | 2 | 0 | 0 | 0 |
| Monza_2007 | 2 | 2 | 0 | 0 | 0 |
| Nurburg | 5 | 2 | 3 | 0 | 5 |
| Okayama | 2 | 2 | 0 | 0 | 0 |
| Okayama_2010 | 2 | 2 | 0 | 0 | 0 |
| Oschersleben_2007 | 3 | 3 | 0 | 0 | 0 |
| Pau | 1 | 1 | 0 | 0 | 0 |
| Porto | 3 | 3 | 0 | 0 | 1 |
| Poznan | 2 | 2 | 0 | 0 | 0 |
| Puebla | 5 | 5 | 0 | 0 | 0 |
| Sturup | 1 | 1 | 0 | 0 | 0 |
| Valencia | 1 | 1 | 0 | 0 | 0 |
| Valencia_2007 | 9 | 5 | 4 | 0 | 6 |
| Valerbanen | 3 | 3 | 0 | 0 | 0 |
| Vara | 6 | 2 | 4 | 0 | 4 |
| Zandvoort_2007 | 1 | 1 | 0 | 0 | 0 |
| Zolder09 | 6 | 6 | 0 | 0 | 0 |
| **TOTAL** | **211** | **176** | **35** | **0** | **44** |
- **Additional fresh sample (2026-11-30, tmp, current code):** Karlskoga 25→25
  (0 removed/added, 0 ignored). All genuine unresolved refs persisted.
- **Additional fresh sample (2026-11-30, tmp, current code):** Karlskoga_10 25→25
  (0 removed/added, 0 ignored). All genuine unresolved refs persisted.
- **Additional fresh sample (2026-11-30, tmp, current code):** CrownePlazaRaceway
  18→17 (removed `ll04.dds`, `split_artifact_refs_ignored=1`).
- **Additional fresh sample (2026-11-30, tmp, current code):** Imola_2007 22→19
  (removed `6.dds, s_imola_add.dds, s_imolab.dds`, ignored 7), Macau_2007 17→5
  (removed 12 split-artifact refs including `_surface_asphalt.dds, cau_casino_11.dds, cau_windows_58.dds, dows_14b.dds, l_23s.dds, ore_19.dds, ows_69.dds, s_13b.dds, u_windows_18_d.dds, windows_49.dds, windows_s61.dds, 2.dds`, ignored 12).

Interpretation: "undefined in gfx.gtr ShaderName defs" is not the same as
invalid in-game; some are engine tokens/truncations. Names absent from stock
GTR2 GMT usage and gfx defs still need per-name semantic verification before
any remap/synthesis.

## GSC converted shader-definition audit (2026-11-30)

Read-only scan of converted `gsc_whole/Locations` GMT material strings against
shader names defined in `GTR2Steam/gfx.gtr` (143 `ShaderName=` defs). Heuristic
filter: uppercase strings starting with `L`, containing diffuse/bum/spec/cube/
map/multi keywords, no spaces, len<80.

- **4 undefined shader names / 499 instances** in current converted GSC output:
  `L2BUMPSPECMAPT0MULT1MULT2CUSTOM` (486), `L2SPECULART0XT1` (7),
  `L2BUMPSPECMAPT0MULT1CUSTOM` (5), `L2BUMPSPECMAPT0CUSTOM` (1).
- All four absent from GTR2 gfx.gtr defs; `L2BUMPSPECMAPT0` is defined.
- Minor variants inspected (13 instances): `L2SPECULART0XT1` has stage2 slice
  (2,2), base+AO textures, no exact L2 gfx def (L0/L1 exist, L2 has XT1T2/XT1XT2;
  gfx.gtr search confirms `ShaderName=L2SpecularT0xT1` absent, closest are T1xT2/T1xT2xT3 with different slot semantics).
  `L2BUMPSPECMAPT0MULT1CUSTOM` has stage2 (2,4) base/spec/bump/WHITE. `L2BUMPSPECMAPT0CUSTOM`
  has stage2 (2,5) base/spec/bump/MATH/MATH. No safe exact rename without
  stage-semantic evidence.
- This is a narrower material-string view than the earlier "256 sampled
  non-stock shader strings" seeded refresh metric; methodology differs.

## Dominant GSC road shader: no safe stock rename (2026-11-30)

Investigated the largest remaining non-stock label,
`L2BUMPSPECMAPT0MULT1MULT2CUSTOM` (106 seeded strings, 486 converted
materials), at the raw stage-slice level rather than by name. In Brasilia
`BrasiliaMesh.gtr` / `OUTER01.GMT` / material `ROADA`, the four stage slices
are `(0,1) / (1,1) / (2,6) / (0,0)` with stage names `L0DIFFUSET0`,
`L1DIFFUSET0`, the target label and empty. The six stage-2 texture slots are
`ROADA.DDS`, `ROADDETAIL.DDS`, `ROADRACINGLINE.DDS`, `ROADLINEDETAIL.DDS`,
`ROADA_SPEC.DDS` and `ROAD_B.DDS` — base, detail, racing line, line detail,
spec and bump.

Scanned every GTR2 `GameData` archive (623 archives) for materials with
stage-2 count 6 and L0/L1 names `L0DIFFUSET0` / `L1DIFFUSET0`. Exactly **one**
exists: `MORGAN_AERO_ALCANTARA` in `MORGAN_AERO_CPIT.gtr`, using
`L2BUMPCMAPSPECMAPADDALPHAREFLECTT0` with stage-2 textures base, spec, bump,
`EMAP_COCKPIT_PLASTIC.DDS`, `MATH`, `MATH`. That shader was already used for
the GSC cubemap family, but here it would reinterpret three road-detail slots
as cubemap/MATH. The dominant stock `L2BUMPSPECMAPT0` materials under the same
L0/L1 names use stage-2 count **5** (189 materials), not 6; no stock
`L2BUMPSPECMAPT0` material has the converted six-slot layout.

Therefore neither a rename to `L2BUMPSPECMAPT0` nor a rename to the
slice-compatible cubemap shader is stage-compatible. ac2gtr2 publishes no map
for this label. Stage synthesis could only proceed by dropping/repurposing
three road-detail textures or by finding producer evidence for the six slots;
neither is available. **Deferred as a negative result**, not an overlooked
rename. Recorded in `docs/negative-results-index.md`.

## VCR replay corpus characterization (2026-12-01, read-only)

Scanned 115 `.vcr/.VCR` files across corpus roots (CopaPetrobrasdeMarcas 20,
GTR1Vanilla 20, SportsCarGtUsa 15, StockCarExtreme 14, GTR2Steam 9, F12000 7,
F1CS2000 7, SuperleagueFormula2009 6, F12002 5, RF1Vanilla 5, GTLSteam 4,
F12001 1, NT2004 1, NascarSimRacing 1). Size 729..12,837,603 bytes. First 4
bytes: `1f8b0800` gzip 85, `04000000` 15, `27000000` 4, `22000000` 4,
`1d000000` 2, `1b000000` 2, `20000000` 2, `2f2f5b5b` (`//[[`) 1. Gzip magic
suggests many are compressed; format semantics remain unconfirmed here.

## Replay `small_b` static producer/consumer search — negative (2026-11-30)

Searched both `GTR2.exe` and `GTR2Dedicated.exe` for code tied to the 53-byte
driver-state record (`small_b` at body offset 49 = `0x31`):

- No `imul`/`add`/`sub` with stride `0x35` in either `.text`; the many `0x35`
  immediates are stack offsets or unrelated constants.
- No float load/store at `[reg+0x31]` in `GTR2.exe` (only five integer stores to
  `[esp+0x31]`, all generic).
- `.Vcr` / `ReplayData\` string xrefs lead to path-building code, not to a
  frame-record loop; following one pointer at RVA `0x66c38c` produced mesh-name
  diagnostics rather than replay parsing.

Conclusion: static disassembly without symbols does not isolate the `small_b`
producer/consumer; the earlier statistical negatives still stand. Unblock
requires runtime tracing of replay playback/writing or symbol/debug information.
No code changed.

## GMT f0: both bytes reference the previous mesh (2026-11-30)

On 6,155 stock GTR2 meshes, the most common offset pair was `(2,1)` when
**both** f0 bytes were compared with the immediately preceding mesh's vertex
count (39.3% of meshes, including `(1,4)` at 21.4%). Cross-mesh variants — low
byte from the previous mesh and high byte from the current, or vice versa —
peaked at only **5.6%**. Together with the earlier current-mesh negative (3.0%),
this confirms f0 is a pair of offsets relative to the previous mesh, but the
choice between `(2,1)` and `(1,4)` remains unpredictable (no discriminator
found in earlier parity/stream/material tests).

**Confirming sample (2026-12-01, read-only):** deterministic random sample from
GTR2Steam/Locations `.gtr` archives (seed 7, cap 5000 meshes, 20 GMTs/archive):
1,185 f0 markers, 827 with previous mesh. Both offsets in 1..4: 751/827 (90.8%).
Top pairs (2,1)=389, (1,4)=157, (1,2)=91. Both halves byte-sized 772/1185
(65.1%); even-low-byte up==lo+1 365/636 (57.4%). Consistent with prior signal;
encoding semantics still unresolved.

## RaceGMT column 4: geometric perimeter/edge negatives (2026-11-30)

Tried the remaining simple geometric candidates on 1,206 records whose vertex
table decodes: triangle perimeter, maximum edge, minimum edge and XZ area
computed from the record's three vertex indices. None matched column 4 within
1e-5 (0/1,206 for each); median absolute errors were 8.99 / 1.99 / 2.69 / 1.52
and maxima 116.0 / 25.8 / 27.3 / 630.7. Together with the earlier area/y-span,
UV, hash, linear-combination, projection and executable-constant negatives,
this closes the "simple scalar geometry proxy" family. Column 4 still needs a
producer/consumer trace or a structurally different hypothesis.

**2026-12-01 plane/normal negative (read-only, 590 PEOPLE_STAND records, 48 files):**
tested column 4 against area, 2*area, cross-product normal components (nx,ny,nz),
`dot(n,p0)`, `dot(n,centroid)`, `-dot(n,p0)`, and unit-normal plane distance.
No exact matches within 1e-5; MAE ranged 1.39 (area) to 1452.87 (`-dot(n,p0)`).
Consistent with prior projection/geometry negatives; semantics remain unknown.

**2026-12-01 texture-axis/record-float negative (read-only, same 590 records):**
tested column 4 against texture-axis cos/sin, per-vertex texture U
(`sin*x+cos*y`), u0+u1+u2, and direct floats[0]-[3]/f0*f1. No exact matches
within 1e-5; MAE >= 1.04. Semantics remain unknown.

Binary checks in `Race_Steam.exe` found no xrefs for the `RaceGMT\0` magic or
the `0x20004051` / `0x2000403d` submesh constants; `0x04000020` hits are
generic and not a parser entry point.

## HAT leaf tail field is a small surface selector (2026-11-30)

Following the consumer trace, the 16-bit word at leaf offset 32 (the value
copied by `0x45043d` and used at `0x44fef2` as a vector index) was counted over
149,799 real GTR2 HAT leaves: only **8 distinct values** occur —
`7` (65.6%), `0` (15.0%), `10` (12.7%), `8` (3.1%), `1`, `3`, `2`, `11`.
A 3,000-leaf Race07 sample has the same small-domain pattern
(`7,0,8,10,2`). GTL.exe initialization writes vector entries **10 and 11**
of the `0xb47ee8` table (`0x4025a9`/`0x4025b5` followed by `0x521ae0` stores),
matching values present in the on-disk leaves. This is decisive evidence that
the tail word is a **surface/material-type selector**, not a height value,

**2026-12-01 static-PE note:** in `GTL.exe` (image base 0x400000), table VA
`0xb47ee8` maps to `.data` rva `0x747ee8` which is beyond file `rsz` (0x45000)
but within `vsz` (BSS/zero-initialized in file). Init calls at VA `0x4025b0`/
`0x4025bc` target VA `0x521b20`; lookup function at VA `0x521ae0` scans with
stride `0x74` (116) comparing dword at `+4` to index (`[ecx+10]=count`,
`[ecx+14]=array`). Entry contents remain runtime-initialized/unidentified.
coordinate or padding; the exact entry contents/name mapping remain (stride 0x74 observed in GTL.exe lookup; table BSS in static file)
unidentified (no strings found in the populating routines `0x402200`/
`0x4024d0`). Preserve the field byte-for-byte in generated HATs.

Counter-evidence checked: the other 32-bit leaf words (`u24>>21`, `u28>>16`)
have 2,048 / 628 distinct values, i.e. index-like, not small surface enums.

## Race07 HAT generation wired into the converter (2026-11-30)

Implemented the backlogged opt-in path in `race07_to_gtr2.py`:

- `convert_track(..., generate_hat=True)` / CLI `--generate-hat` finds each
  converted `*.aiw` with a same-stem source `.hat`, identifies its 32-byte
  layout signature against GTR2's `HAT_Dedicated` (or uses `--hat-template`),
  requires a signature match, generates with `generate_hat_from_aiw()`,
  validates with `validate_hat()`, and writes gzip to
  `<target parent>/HAT_Dedicated/<AIW stem>.hat`.
- Output naming is grounded in a corpus check: **34/34 stock GTR2 locations
  pair each TRK with a same-stem HAT** (and there are no extra HAT stems), so
  converted `2007_Brno.trk` gets `2007_Brno.hat`. Layouts without a GTR2
  reference (e.g. Brands Hatch, Macau) are skipped with a recorded reason.
- `hat_height_match()` reports 0% positional overlap for AIW-derived records
  (the AIW line and the reference sample grid share no rounded `(x,z)` points),
  so verification also uses the new `hat_nearest_height_error()`. That measures
  each generated record's height against the nearest reference record by
  `(x,z)` and is meaningful for same-layout pairs.

Height-alignment finding (decisive, 25 same-layout Race07 AIWs): AIW
`wp_pos.y` is **not** a direct elevation and a constant offset is not a valid
model. Least-squares `hat_height = slope * wp_y + intercept` reduced the median
nearest-record height error in every case:

| layout | constant-offset median | scale+offset median |
|---|---|---|
| Anderstorp 2007 | 1.44 m | 1.33 m |
| Brno 2007 | 11.99 m | 0.37 m |
| Monza 2007 | 2.44 m | 0.01 m |
| Oschersleben 2007 | 1.90 m | 1.08 m |
| Valencia 2007 | 3.51 m | 1.41 m |

Across all 25 layouts the constant-offset median spans 0.70-11.99 m and the
scale+offset median 0.01-1.46 m. Slopes are track-specific and range from
-0.239 to 0.592 (Monza 0.016, Oschersleben -0.015, Anderstorp 0.592), so a
constant is not a valid model. `generate_hat_from_aiw()` now fits both terms; a
uniform AIW elevation shift still leaves output heights unchanged because only
the intercept moves. Existing metamorphic tests pass unchanged.

End-to-end verification (real CLI, scratch target):
`race07_to_gtr2.py --generate-hat .../Brno_2007 .../Locations/Brno_2007`
wrote `HAT_Dedicated/2007_Brno.hat` paired with `2007_Brno.trk`;
`media_tool.py hat-validate` printed `hat: ok`; the report records 5,213
records, 20,000 leaves, clean validation and median nearest-height error
0.286 m (p90 1.70 m). The same opt-in path is exposed by
`race07_whole_game.py --generate-hat` (and `--hat-template`); its manifest
version includes those options so enabling HATs invalidates resumed tracks. A
bounded Brno 2007 run wrote the expected clean HAT. Quick 202/202, normal
366/366 after adding regressions for uppercase source stems, a negative-slope
layout and whole-game option threading. No in-game acceptance is
claimed: generation still samples only the racing line, caps leaves at 20,000
and lacks the long-triangle tail.

A follow-up sweep ran `_generate_hats()` for **every** Race07 AIW with a
same-stem source HAT: 87 AIWs were inspected, **25 had same-signature GTR2
references and all 25 generated validator-clean payloads** (Anderstorp, Brno,
Monza, Oschersleben, Valencia); 62 were skipped with the recorded reason
"layout has no GTR2 reference HAT". Every generated file had 20,000 leaves;
record counts ranged 2,697-5,705. Generated-vs-reference nearest-height errors
were 0.000-0.823 m median and <=1.91 m p90. No errors or validation problems
occurred. This extends the earlier 24-AIW fit measurement to Anderstorp (the
earlier script used a case-sensitive `.hat` suffix that missed its uppercase
source file). Still offline structural validation only.

Also fixed a quick-tier test that depended on a converted scratch tree:
`test_remap_gsc_stage_maps_preserve_slice_counts` now reads the read-only
`RF1Vanilla/.../Bama_SS.mas` source (which contains the same old stage-map
string and parses materials), so it can no longer pass vacuously after a
refresh removes the old strings.

## HAT runtime consumer trace at GTL.exe 0x44fee0 (2026-11-30)

Followed the call made by the leaf loader (`0x4504e6` → `0x44fee0`) and found
the first concrete use of the non-index leaf fields:

- `0x44fef2`: `movzx eax, WORD PTR [edi+0x1a]` — the tail 16-bit field copied
  from the leaf is used as an **index** into the global vector at `0xb47ee8`
  via `0x5211c0` (bounds-checked `base + index*0x68`, else NULL). The selected
  pointer is stored at runtime node `+0x54`; the byte at `+0x18` is copied to
  `+0x58`. So the tail word selects an entry from a global table (lookup stride 0x74 in GTL.exe) — a
  surface/material-style selector, not inert padding.
- `0x44ff10–0x44ffa9`: for each of the three indexed 16-byte records the
  consumer computes a plane: differences of adjacent record heights and x,
  then coefficients, with a sign correction when the normal points down.
- `0x450078–0x450107`: builds a six-entry affine/quadratic height-surface
  matrix from the three samples and their pairwise midpoints. The midpoint
  factor is the QWORD constant `0x6c6af0 = 0.5` (`00 00 00 00 00 00 e0 3f`),
  independently confirming the verified endpoint-average interpretation.
- No direct read of the cached leaf floats at runtime `+0x10`/`+0x14` was seen
  in this consumer; it recomputes midpoints from the record table instead.
  They remain a producer-side cache in this trace, not a consumer input.

Conclusion: the tail 16-bit leaf field is a table index that changes which
surface entry a triangle uses; the other non-index words feed or are
bypassed by height-plane construction. A full field-level decoder still needs
the contents of the `0xb47ee8` table (not established here), but the "inert
padding" hypothesis is rejected.

## HAT leaf loader trace at GTL.exe 0x4503c0 (2026-11-30)

Re-disassembled the producer's 34-byte leaf reader with `objdump`/`r2` to
revisit the non-index leaf fields (previous work only established framing and
index semantics). Direct observations:

- `0x4503eb–0x4503f7`: reads exactly 0x22 bytes into a stack buffer via the
  stream vtable (`call [eax+0x1c]`), rejecting any other length.
- `0x45043d–0x450442`: copies a 16-bit word from the leaf's tail into the
  runtime node (92-byte stride, `imul ecx,0x5c` in the caller).
- `0x450450–0x450464`: three iterations copy pairs of u32 words from the leaf
  into each runtime node's `+0x10` and `+0x14` fields (six stores total). These
  are the three per-leaf float/cache pairs; their exact on-disk offsets are
  ambiguous from r2's stack-variable naming, but the store pattern is exact.
- `0x450469–0x450494`: decodes the two packed u32 words into three indices
  (`&0x1fffff`, `((&0x3ff)<<11)|(>>21)`, `>>10`) — matching our
  `hat_leaf_record_indices()`.
- `0x4504a0–0x4504d8`: validates all three indices against `[esi+0x74]` and
  copies four u32 words from each indexed 16-byte record into the runtime node.
- `0x4504dd–0x4504e6`: hands the node to `0x44fee0` with count 1.

Conclusion: the loader **does** carry the non-index leaf words into the runtime
node (`+0x10`/`+0x14` and the tail 16-bit field) alongside the decoded sample
indices, so they are not inert padding. No consumer routine for those runtime
fields was identified in this pass; a field-level decoder still needs a
consumer trace or producer-side naming. Recorded as partial evidence, not a
completed decoder.

## GMT f0 does not reference the current mesh (2026-11-30)

Sampled 6,705 stock GTR2 meshes and compared each mesh's f0 low/high bytes to
both its own vertex count and the preceding mesh's count. The most common
current-mesh offset pair occurred in **3.0%** of meshes, versus **31.9%** for
the previous-mesh pair on the same sample (the historical 87.8% figure applies
to the qualifying subset where the low-byte offset is 1 or 2). So f0 is a
reference to the immediately preceding mesh, not a self-reference; no decoder
follows from this variant.

## Race07 unresolved refs have no path context (2026-11-30)

Scanned every source GMT in `Race07Complete/GameData/Locations` after JCA
decryption, collecting the raw material/stage strings for the 158 distinct
unresolved texture basenames in the final report. Result: **zero** occurrences
with a path separator (no `shared\foo.dds`-style clue discarded by basename
collection) and **zero** basenames appearing with multiple distinct spellings.
Combined with the earlier corpus-index classification (81 absent, 63 ambiguous
by exact name and stem, 14 stem-only ambiguous, zero uniquely resolvable), this
closes the contextual-evidence route: the remaining 211 references cannot be
resolved from source SCN/material data without new external evidence.

## VolvoTheGame conventions reviewed (2026-11-29)

Read-only inspection of `../VolvoTheGame/GameData/Locations/Chayka` (the only
loose-SCN location) explains why a plain `rf1_whole_game` run produced invalid
output:

- `Chayka.trk` has 12 `SearchPath=` entries but **no `MASFile=` lines**; all 34
  stock GTR2 TRKs declare `TeamMaps2.gtr` and `Misc.gtr` (20 also
  `Skies_central.gtr`). A Volvo adapter must add MASFile declarations.
- `Chayka.gdb` has title-case keys (`Practice1Day`, `QualifyDay`, `Race1Day`,
  `RaceTime`, `RaceTimeScaled`) but lacks GTR2's `GTR2_SESSION_KEYS` entries
  `raceday`, `racestart`, `qualify1day`/`qualify2day` etc. Template key addition
  is required; the earlier converted copy still reported missing session keys.
- `Chayka.ani` block names are `Pos`; GTR2 expects motion/crowd block names
  (e.g. `CROWDMOTIONSIDLE1`), so an ANI template adapter is needed.
- `Chayka.hat` is a 2,333,777-byte loose cache in the track folder; GTR2
  regenerates HAT and our converters omit source HATs, so placement differs.
- `Chayka.AIW` is already GTR2-safe (`garagespots=3`, `pitspots=52`, sections
  Features/GRID/TELEPORT/TIMEATTACK/PITS/Waypoint).

This is per-game config adaptation rather than a generic issue; with one
location it is lower coverage value than the remaining shader/validator work.
Recorded as a bounded candidate, not implemented.

## HAT v2 auto height alignment sign error (2026-11-29)

A metamorphic probe found that `generate_hat_from_aiw()` double-counted uniform
shifts of AIW elevations: adding +10 m to every `wp_pos` y on 3ANDERSTORP moved
the generated record-height median from −3.639 to +16.361 (+20 m), and the
auto-aligned median (−3.639) was farther from the template median (−2.122)
than the raw AIW median (−2.885). The fitted delta was
`AIW_y − reference_height` but was added instead of subtracted. Fixed by
negating the median delta, so auto alignment translates AIW heights onto the
template height scale. Verified with two metamorphic regressions in
`tests/test_media_tool.py`: a synthetic circuit shifted by +7 m and the real
Anderstorp AIW shifted by +10 m both produce HATs with identical record heights
(max difference <1e-3), validator-clean, and the real generated median is now
within 0.5 of the template median and closer than raw AIW. Explicit
`height_offset` semantics are unchanged. All four whole-game manifest versions
were restamped in place after the `media_tool.py` change; dry-runs report
100/16/10/11 skipped items, so no reconversion was needed.

## HAT off-line extent and long-triangle tail (2026-11-29)

Tested the brainstormed "lateral terrain sampling from `wp_width`/`wp_perp`"
idea before implementing it. For 1,200 seeded HAT records per track (3Brno,
3ANDERSTORP, 3Barcelona), projected each record onto the nearest AIW waypoint
segment and divided the signed lateral offset by that waypoint's width:

| Track | median `|lat|/width` | p90 | p99 | inside 1× corridor | distance to segment p50 / p90 |
|---|---|---|---|---|---|
| 3Brno | 2.62 | 8.10 | 19.15 | 14.8% | 21.2 / 66.1 m |
| 3ANDERSTORP | 1.13 | 11.54 | 37.62 | 23.1% | 7.0 / 66.1 m |
| 3Barcelona | 1.15 | 4.09 | 9.09 | 29.2% | 7.6 / 26.7 m |

Nearest-waypoint (rather than segment) projection gave the same ordering, so
this is not a projection artifact. HAT therefore samples a wide terrain area,
not a road-width strip; a ±`wp_width` generator would miss most records.

A second probe asked whether the p90 perimeter tail (real 35.6–43.8 m vs
generated 11–13 m) comes from shallow bisection splits. It does not: traversing
the decoded node tree, 38%/65%/54% of leaves (Brno/Anderstorp/Barcelona) sit at
the **modal** depth (15/15/14), and their p90 perimeters are 38.3/43.8/35.6 m
— essentially the whole-tail values. Long leaves are distributed through the
tree, so reproducing them requires distant sample positions, not a change in
split depth. Both negatives are indexed in `docs/negative-results-index.md`.

## Unresolved texture refs: extension-insensitive lookup (2026-11-29)

Triaged all 99 unresolved texture references in the final 100-item whole-game
report. An independent case-insensitive filename scan of Race07Complete,
Race07Vanilla and GTR2Steam found 34 refs with an exact-name candidate, 55 with
a same-stem candidate under a different extension, and only 10 with no filename
candidate anywhere. The decisive evidence came from stock GTR2 content: 1,295 of
1,327 distinct `.tga` material refs (97.6%) resolve to a `.dds` archive member
by stem, versus 20 (1.5%) with an exact `.tga` member (see
`docs/format-findings.md` §0). So most reported "unresolved" refs were resolver
false positives, not absent content.

Implemented stem-tolerant resolution in `corpus_assets.resolve_stem()` /
`resolve_archived_stem()` and `race07_to_gtr2.convert_track()`: an exact miss is
retried against same-stem images in the track's own TRK SearchPath directories,
then the corpus, then the target archives. Every fallback still requires exactly
one distinct payload and an image suffix. Verified by re-converting three
affected tracks with the cached shared indexes: Chayka 9→1 unresolved,
Okayama_2010 30→2, Karlskoga_10 27→25; all three validate cleanly and every
stem-resolved member has a real DDS/TGA/BMP payload.

Determinism check: converting Chayka and Okayama_2010 twice under the new
resolver produced byte-identical output trees (SHA-256 of every relative path
and file contents), with identical unresolved/stem-resolved counts.

A full `--no-resume --jobs 2` refresh under the new pipeline fingerprint
(3,174.8 s) then converted **100/100 items** with 0 invalid, 0 errors and 0
failed meshes. Unresolved references fell from 99 (78 basenames) to **44 (41
basenames)**; 15 are explicitly recorded as `resolved_stem` (the rest of the
improvement is satisfied by same-stem files already shipped in the target
archive). Coverage initially undercounted resolutions because `resolved_stem`
was omitted from `_coverage()`; fixed, and the manifest/report version and
coverage were recomputed in place from the unchanged conversion reports — a
`--dry-run` now confirms all 100 entries are reusable without reconversion.

**Negative recorded:** the remaining Karlskoga_10 references are not hidden in
source archives — Race07Complete/GameData contains only one `.mas`/`.gtr`
archive and none of the sampled basenames occur in it. Revisiting them needs a
different source of shared texture bytes, not archive-member indexing.

**Negative recorded:** an intermediate version let the target stem lookup match
`AMBULANCE.GMT` for `ambulance.dds` because the whole-game target index includes
`.gmt` suffixes. Passing an explicit image-suffix allowlist fixed it; do not
rely on an index's own suffix set for stem lookups. The 45 refs that have no
unique local stem match remain genuine source-data gaps (26 in Karlskoga_10,
where the same names occur in several other tracks with different payloads);
overwriting them with an arbitrary corpus copy would be unsafe.

## HAT midpoint caches are not record vertices (2026-11-28)

Follow-up to the edge-midpoint association (910/1,000 leaves within 1e-3).
Seeded 250-leaf samples of `3ANDERSTORP.hat` and `3Brno.hat` tested whether the
cached floats at leaf offsets 4/12/20 are heights of **new subdivision records**
inserted into the 16-byte sample table:

- nearest record to each edge midpoint is 0.66 m away (median; p90 1.49 m);
- only 3.1-8.0% of midpoints have a record within 0.05 m whose height matches
  the cached value within 1e-5..1e-3 — chance level, not inserted vertices;
- absolute residuals vs the endpoint-height mean have medians 9.4e-5
  (Anderstorp) and 1.6e-5 (Brno), p99 0.014 / 0.040;
- residual vs the third vertex's height deviation has inconsistent sign
  (r=-0.29 Anderstorp, r=+0.56 Brno), so it is not a simple plane correction;
- a 20-neighbour local quadratic height surface fitted at the midpoint was far
  from the cached value (mean |error| 0.241 Anderstorp, 0.0115 Brno) while the
  endpoint mean was 1.6e-4 / 6.7e-5 — no independent surface sample recovered.

Conclusion: the cached values are essentially endpoint averages with small
track-dependent deviations, not addresses or copies of record entries. Treat
them as a producer cache whose exact computation remains unresolved; generating
them as endpoint averages is sufficient for structural HAT synthesis. Do not
retry "midpoint is a table record" without producer code.

## HAT node-tree grammar — RESOLVED (2026-11-27)

The earlier blocker is closed. Reading GTL.exe `0x451080` past the control-byte
check reveals the missing branch: for control **0/1/2** the reader consumes
**one more byte** (split into two nibbles at `[edi+0xa]`/`[edi+0xb]`) and then
**recursively calls itself twice**, writing children into a 16-byte-stride
table. Only control **-1/-2** reads 1/2 leaf records of 34 bytes (stored into
92-byte slots via `0x4503c0`). Valid controls are exactly `[-2, 2]`.

The full recursive walk from `48 + 16 * count[2]`:

```
group := u32, u32, i8 control
  control < 0  -> 1 (or 2) x 34-byte leaf records
  control >= 0 -> u8 nibble byte, then group, group
```

Results:

- **129/129** local HAT files (GTR2, GTL, Race07) walk *exactly* to EOF.
- Leaf count equals declared `count[0]` (polygons) and group count equals
  declared `count[1]` (bisection nodes) on **129/129** files.
- `serialize_hat_node_stream()` reproduces the stream **byte-for-byte** on
  **129/129** files; a seeded byte-shuffled control fails immediately.
- This explains the earlier 9-group dead end: control=1 was misread as a leaf
  instead of a two-child branch.

Implemented in `media_tool.parse_hat_node_stream()` /
`serialize_hat_node_stream()`, with quick and corpus-wide tests. The remaining
HAT question is semantic (what the leaf index fields select), not framing.

## HAT control framing — sequential parse status (2026-11-27)

Following the statistically confirmed `[u32,u32,i8]` framing, a sequential
walk from `table_end+160` (643232 in 3Brno) parses 9 groups before breaking:
control -1 consumes 1 node, -2 consumes 2 nodes, and control 0 consumes no
node plus one extra byte. At group 10 (offset 643690) control=1 but the
following 34-byte window fails the index bound, and nearby offsets ±7 have
no valid control byte. Interpreting the two header u32s as f32 coordinates
is inconsistent across the 1,796 candidates (some plausible, many huge), so
the header semantics are not simply x/y. **Unblock:** the exact grammar for
control values 0/1/2 and the bytes consumed per group, from producer code or
a successful full-tail walk on a small HAT.

## CUBE MTS 4.20 streams are normals/UVs, not positions (2026-11-27)

Tested 12-byte triple parsing of 4.20 submesh streams across NascarSimRacing:
**25,605 files** yield plausible finite triples. Examining `TLRC.MTS` shows
`stream_a` is 16-byte records `[f32, f32, f32, sentinel]` with values like
(-0.99995, 0.00198, -0.0101, 0.0) — **unit normals**, and `stream_b` is
12-byte records of similar 3-vectors (e.g. (0.9329, 0.3603, 2.35e-38), where
the third word is a tiny denormal sentinel). Neither stream contains world
positions. This confirms 4.20 meshes are skinned assets whose vertex positions
reside in external bone/weight data not present in the MTS file; the blocker
for converting them is missing geometry, not just stream packing.

## Replay `small_b` quantization negative (2026-11-27)

Tested 779 Brno replay samples for fixed-point quantization: scaling by
100/1000/10000/100000 yields gcd=1 and exact-representation fractions of
0.001/0/0/0. The channel is a continuous float, not a discrete or fixed-point
state (e.g. gear or quantized control input). Combined with its slow
autocorrelation and smoothed-steering association, it behaves like a filtered
continuous vehicle state, but no unit/identity is established.

## CUBE MTS 4.10/4.20 near-duplicate comparison (2026-11-27)

Found 3,028 same-name MTS files present in both 4.10 and 4.20 corpora. The
true near-duplicate `SKIDOUT01.MTS` (NT2004 4.10 vs NascarSimRacing 4.20,
both 1,332 bytes, same internal name) shows:
- `parse_mesh_table()` offset shifts by exactly **4 bytes** (492 → 496);
- the global table header is otherwise identical
  `(1, 328, 6, 392, 6, 608, 0, 704)`;
- submesh `(marker=130, index=0, count_a=8, offset_a=704)` is identical,
  but `count_b` differs **16 → 14** at the same `offset_b=1088`;
- stream bytes at 704/1088 are not a simple byte shift: 4.10 interleaves
  u16 pairs with zero padding while 4.20 uses a different packing, and the
  f32 interpretations differ substantially.

**Unblock:** identify the count_b element-size/packing rule from a producer
trace or a larger set of exact-size near-duplicates. Raw file diff shows a
4-byte insertion at offset 212 and 241-byte identical runs afterwards, so
most payload bytes are shared but the stream encoding differs.

## Bounded Race07 refresh sample (2026-12-01, current code)

66-track refresh into TMPDIR (`--generate-hat --hat-dry-run`, after quick 207/207).
Compared to stale `race07_whole` keep copy (`../gtr2-project-archive/conversion-reports/whole-game/20261201-early/race07_whole/conversion-report.json`; stale `split_artifact_refs_ignored`/hat fields not recorded; NA = not in stale report).

| Track | ur | split_ignored | HAT dry-run | Stale ur | Delta |
|---|---:|---:|---|---:|---|
| Anderstorp_2007 | 0 | 0 | gen | 0 | same |
| Brands_Hatch | 0 | 0 | skip (no ref HAT) | 0 | same |
| Brands_Hatch_2007 | 2 | 0 | skip,skip (no ref HAT) | 2 (`bh_asphalt_a.dds`,`tree_test.dds`) | same |
| Brands_Hatch_2008 | 0 | 0 | skip (no ref HAT) | 0 | same |
| Brands_Hatch_2010 | 0 | 0 | skip (no ref HAT) | 0 | same |
| Brno | 1 | 0 | skip (no ref HAT) | 1 (`banner.dds`) | same |
| Brno_2007 | 3 | 0 | gen | 3 (`banner.dds`,`flag_tot.dds`,`heli.dds`) | same |
| Brno_2008 | 0 | 0 | gen | 0 | same |
| Brno_2010 | 0 | 0 | gen | 0 | same |
| Chayka | 0 | 1 | skip,skip (no ref HAT) | 1 (`01.dds`) | stale unresolved -> split-artifact-ignored |
| CrownePlazaRaceway | 17 | 1 | skip (no ref HAT) | 18 (includes `ll04.dds`) | stale `ll04.dds` -> split-artifact-ignored |
| Curitiba | 1 | 0 | skip (no ref HAT) | 1 (`banner.dds`) | same |
| Curitiba_2007 | 11 | 0 | skip,skip,skip (no ref HAT) | 11 (same refs) | same |
| Curitiba_2008 | 0 | 0 | skip (no ref HAT) | 0 | same |
| Curitiba_2010 | 0 | 0 | skip (no ref HAT) | 0 | same |
| Estoril_2007 | 2 | 1 | skip (no ref HAT) | 3 (`copy.dds`,`shadow_texture.dds`,`wall01.dds`) | stale `wall01.dds` -> split-artifact-ignored |
| Estoril_2008 | 2 | 1 | skip (no ref HAT) | 3 (`avilha_add.dds`,`grass_background1.dds`,`grassin01.dds`) | stale `avilha_add.dds` -> split-artifact-ignored |
| Falkenberg | 0 | 0 | skip (no ref HAT) | 0 | same |
| Falkenberg_10 | 0 | 0 | skip (no ref HAT) | 0 | same |
| Gothenburg | 0 | 0 | skip (no ref HAT) | 0 | same |
| Gothenburg_10 | 0 | 0 | skip (no ref HAT) | NA | not in stale report |
| Hill | 1 | 0 | skip (no ref HAT) | NA | not in stale report (ur=`cone.dds`) |
| Hockenheim | 16 | 2 | none | NA | not in stale report |
| Imola_2007 | 19 | 7 | skip (no ref HAT) | NA | not in stale report |
| Imola_2008 | 5 | 0 | skip (no ref HAT) | NA | not in stale report (ur includes `_n.dds`,`ambulance.dds`) |
| Karlskoga_10 | 25 | 0 | skip (no ref HAT) | NA | not in stale report |
| Laguna_Seca | 2 | 0 | skip (no ref HAT) | NA | not in stale report (`blend_12.dds`,`structure_leaderboard_01_c.dds`) |
| Macau | 0 | 0 | skip (no ref HAT) | NA | not in stale report |
| Macau_2007 | 5 | 12 | skip,skip (no ref HAT) | NA | not in stale report |
| Macau_2008 | 0 | 0 | skip (no ref HAT) | NA | not in stale report |
| Macau_2010 | 0 | 0 | skip (no ref HAT) | NA | not in stale report |
| Magny-Cours | 5 | 0 | skip,skip (no ref HAT) | NA | not in stale report (ur includes `weed_02b.dds`) |
| Mantorp | 0 | 1 | skip (no ref HAT) | NA | not in stale report |
| Mantorp_10 | 0 | 1 | skip (no ref HAT) | NA | not in stale report |
| Marrakech | 1 | 3 | skip (no ref HAT) | NA | not in stale report (`top_corner_build_05b_bake.dds`) |
| MidOhio | 2 | 0 | skip,skip (no ref HAT) | NA | not in stale report (`cone.dds`,`logored.dds`) |
| Monza | 0 | 0 | gen | NA | not in stale report |
| Monza_2007 | 2 | 0 | gen,gen,gen | NA | not in stale report (`tread_b.dds`,`tread_s.dds`) |
| Monza_2008 | 0 | 0 | gen | NA | not in stale report |
| Monza_2010 | 0 | 0 | gen | NA | not in stale report |
| Nurburg | 2 | 5 | skip,skip,skip (no ref HAT) | NA | not in stale report (`baner_01.dds`,`track_asphalt.dds`) |
| Okayama | 2 | 0 | skip (no ref HAT) | NA | not in stale report (`ambulance.dds`,`sand_03_c.dds`) |
| Okayama_2010 | 2 | 0 | skip (no ref HAT) | NA | not in stale report (`ambulance.dds`,`sand_03_c.dds`) |
| Oschersleben | 0 | 0 | gen,gen,gen | NA | not in stale report |
| Oschersleben_2007 | 3 | 0 | gen,gen,gen | NA | not in stale report (`1.dds`,`2.dds`,`copy.dds`) |
| Oschersleben_2008 | 0 | 0 | gen | NA | not in stale report |
| Oschersleben_2010 | 0 | 0 | gen | NA | not in stale report |
| Pau | 1 | 0 | skip (no ref HAT) | NA | not in stale report (`mult_generick_temp.dds`) |
| Pau_2008 | 0 | 0 | skip (no ref HAT) | NA | not in stale report |
| Portimao09 | 0 | 0 | skip (no ref HAT) | NA | not in stale report |
| Porto | 3 | 1 | skip (no ref HAT) | NA | not in stale report (`_14.dds`,`groundcompletemap.tga`,`trafficlit.dds`) |
| Poznan | 2 | 0 | skip (no ref HAT) | NA | not in stale report (`cone.dds`,`grass_04.dds`) |
| Puebla | 5 | 0 | skip,skip,skip (no ref HAT) | NA | not in stale report (ur includes `barfence2.dds`) |
| Puebla_2008 | 0 | 0 | skip (no ref HAT) | NA | not in stale report |
| Ring_Knutstorp | 0 | 0 | skip (no ref HAT) | NA | not in stale report |
| Ring_Knutstorp_10 | 0 | 0 | skip (no ref HAT) | NA | not in stale report |
| Road_America | 0 | 0 | skip (no ref HAT) | NA | not in stale report |
| Sturup | 1 | 0 | skip (no ref HAT) | NA | not in stale report (`track_asphalt_02.dds`) |
| Valencia | 1 | 0 | gen | NA | not in stale report (`banner.dds`) |
| Valencia_2007 | 5 | 6 | gen,gen,gen,gen | NA | not in stale report (ur includes `asphalt_tem.dds`,`border01.dds`) |
| Valencia_2008 | 0 | 0 | gen | NA | not in stale report |
| Valencia_2010 | 0 | 0 | gen | NA | not in stale report |
| Valerbanen | 3 | 0 | skip (no ref HAT) | NA | not in stale report (`mantorp_base.dds`,`mantorp_board_time.dds`,`nurburg_d_loudspkr_6.dds`) |
| Vara | 2 | 4 | skip (no ref HAT) | NA | not in stale report (`_grass.dds`,`_small.dds`) |
| Zandvoort_2007 | 1 | 0 | skip,skip (no ref HAT) | NA | not in stale report (`zan_grass03.tga`) |
| Zolder09 | 6 | 0 | skip (no ref HAT) | NA | not in stale report (ur includes `a.dds`,`b.dds`,`cone.dds`,`d.dds`,`e.dds`) |

Sample only; not a whole-game refresh. 66-track sampled totals (from track report JSONs): 161 unresolved refs, 46 split-artifact refs ignored, 86 HAT entries (25 dry-run generated, 61 skipped/no-ref-HAT). Zolder09 is last track directory in Race07Complete Locations (shared/specialfx/marker files excluded).

### Full Race07 track-only refresh measurement (2026-12-01, current code)

Full `race07_whole_game.py --kind track --jobs 4 --generate-hat` into TMPDIR (`${TMPDIR:-/tmp}/opencode/race07_whole_refresh_20261201`), compared to stale keep report track entries (`../gtr2-project-archive/conversion-reports/whole-game/20261201-early/race07_whole/conversion-report.json`, 67 track items).

| Metric | Stale track-only | Fresh track-only | Delta |
|---|---:|---:|---:|
| Track items | 67 | 67 | same |
| Unresolved ref instances | 211 | 176 | -35 |
| Distinct unresolved refs | 158 | 126 | -32 |
| Split-artifact refs ignored | 0 (not recorded) | 44 | +44 recorded |
| HAT generated | n/a | 25 | - |
| HAT skipped/no-ref | n/a | 63 | - |
| Errors | 0 | 0 | same |

Gone distinct refs: 32 (0 new), all classified as `split_artifact` in stale `race07-unresolved-ref-context.json` (none genuine_bounded). Sample: `01.dds`, `6.dds`, `_10.dds`, `_asphalt_a_s.dds`, `avilha_add.dds`, `ll04.dds`, etc., consistent with `_image_ref_is_bounded` fix. All 126 fresh distinct unresolved refs are known in stale context: 119 genuine_bounded, 7 split_artifact_known, 0 unknown. The 7 split_artifact_known (`grass_add.dds`, `grass_s.dds`, `gravel1_s.dds`, `hilla_a.dds`, `hilla_b.dds`, `hilla_s.dds`, `sandedge1_s.dds`; Imola_2007/Magny-Cours) remain unresolved in fresh report but have no bounded GMT string occurrence in fresh converted outputs (checked Imola_2007: 0 hits for `grass_add.dds`), consistent with stale `split_artifact_unbounded_only` classification. The 119 genuine_bounded map exactly to prior resolution-pass classes: 43 missing + 76 ambiguous (62 exact/14 stem), 0 unique; all 43 missing refs remain present. Not in-game validated; TMPDIR output is disposable.

### Full Race07 car-only refresh measurement (2026-12-01, current code)

Full `race07_whole_game.py --kind car --jobs 4` into TMPDIR (`${TMPDIR:-/tmp}/opencode/race07_whole_refresh_cars_20261201`), compared to stale keep report car entries (`../gtr2-project-archive/conversion-reports/whole-game/20261201-early/race07_whole/conversion-report.json`, 33 car items).

| Metric | Stale car-only | Fresh car-only | Delta |
|---|---:|---:|---:|
| Car items | 33 | 33 | same |
| Unresolved ref instances | 0 | 0 | same |
| Split-artifact refs ignored | 0 (not recorded) | 0 | same |
| Errors | 0 | 0 | same |
| Duration | n/a | 402.7s | - |

No unresolved/split-artifact regressions. Not in-game validated; TMPDIR output disposable.

### Full GTL whole-game refresh measurement (2026-12-01, current code)

Full `gtl_whole_game.py .../GTLSteam/GameData ${TMPDIR:-/tmp}/opencode/gtl_whole_refresh_20261201` (locations-only driver), compared to stale keep report (`../gtr2-project-archive/conversion-reports/whole-game/20261201-early/gtl_whole/gtl-conversion-report.json`, 11 items).

| Metric | Stale | Fresh | Delta |
|---|---:|---:|---:|
| Location items | 11 | 11 | same |
| Unresolved ref instances | 0 | 0 | same |
| Split-artifact refs ignored | 0 | 0 | same |
| Errors | 0 | 0 | same |
| Duration | n/a | 48.6s | - |

No regressions. Not in-game validated; TMPDIR output disposable.

### Full RF1 whole-game refresh measurement (2026-12-01, current code)

Full `rf1_whole_game.py .../RF1Vanilla/GameData ${TMPDIR:-/tmp}/opencode/rf1_whole_refresh_20261201` (locations-only driver), compared to stale keep report (`../gtr2-project-archive/conversion-reports/whole-game/20261201-early/rf1_whole/rf1-conversion-report.json`, 16 items).

| Metric | Stale | Fresh | Delta |
|---|---:|---:|---:|
| Location items | 16 | 16 | same |
| Unresolved ref instances | 0 | 0 | same |
| Split-artifact refs ignored | 0 | 0 | same |
| Errors | 0 | 0 | same |
| Duration | n/a | 147.1s | - |

No regressions. Not in-game validated; TMPDIR output disposable.

### Full GSC whole-game refresh measurement (2026-12-01, current code)

Full `rf1_whole_game.py .../GameStockCar/GameData ${TMPDIR:-/tmp}/opencode/gsc_whole_refresh_20261201` (locations-only driver), compared to stale keep report (`../gtr2-project-archive/conversion-reports/whole-game/20261201-early/gsc_whole/rf1-conversion-report.json`, 10 items).

| Metric | Stale | Fresh | Delta |
|---|---:|---:|---:|
| Location items | 10 | 10 | same |
| Unresolved ref instances | 0 | 0 | same |
| Split-artifact refs ignored | 0 | 0 | same |
| Errors | 0 | 0 | same |
| Duration | n/a | 1931.4s | - |

No regressions. Not in-game validated; TMPDIR output disposable.

### Full Race07Vanilla track-only refresh measurement (2026-12-01, current code)

Full `race07_whole_game.py .../Race07Vanilla/GameData ${TMPDIR:-/tmp}/opencode/race07vanilla_whole_refresh_20261201 --kind track --jobs 4 --generate-hat` (TMPDIR). No stale keep report in repo.

| Metric | Fresh |
|---|---:|
| Track items | 24 |
| Converted / invalid / errors | 24 / 0 / 0 |
| Unresolved ref instances / distinct | 75 / 61 |
| Split-artifact refs ignored | 31 |
| Resolved / meshes / valid meshes | 969 / 19437 / 19435 |
| Duration | 915.7s |

### Full Race07Vanilla car-only refresh measurement (2026-12-01, current code)

Full `race07_whole_game.py .../Race07Vanilla/GameData ${TMPDIR:-/tmp}/opencode/race07vanilla_whole_refresh_cars_20261201 --kind car --jobs 4` (TMPDIR).

| Metric | Fresh |
|---|---:|
| Car items | 5 |
| Converted / invalid / errors | 5 / 0 / 0 |
| Unresolved / split-artifact ignored | 0 / 0 |
| Meshes / valid meshes | 455 / 455 |
| Duration | 216.4s |

Not in-game validated; TMPDIR output disposable.

### Bounded rF1-lineage whole-game refresh measurements (2026-12-01, current code)

Full `rf1_whole_game.py` location conversions into TMPDIR (locations-only driver), structural/offline validation only.

| Family | Items | Errors | Unresolved inst/dist | Split ignored | Stale keep | Delta |
|---|---:|---:|---:|---:|---|---|
| Lexus IS-F Track Time | 3 | 0 | 0/0 | 0 | none | n/a |
| RaceRoom The Game 2 | 1 | 0 (1 invalid) | n/a | n/a | none | n/a; Nurburgring invalid |
| Simulador Top Race 2009 | 12 | 0 (12 converted) | 0/0 | 0 | none | prior run: Baires no-decodable-submeshes; re-run after fix: 12/0/0 |
| Superleague Formula 2009 | 6 | 0 | 0/0 | 0 | none | n/a |
| TC2000 | 12 | 0 (12 converted) | 0/0 | 0 | none | prior run: Baires no-decodable-submeshes + Potrero invalid; re-run after fixes: 12/0/0, Potrero post-pass revalidated |
| Volvo The Game | 1 | 0 | 0/0 | 0 | volvo_whole_proto (1,0,0) | same |

Measurements only; no regressions claimed for non-clean runs. Not in-game validated; TMPDIR outputs disposable.

Discovery notes (2026-12-01, dry-run): `rf1_whole_game.py` reported 0 items for RaceRoomTheGame (nested location layout: Hockenheim/* subdirs), BMWM3Challenge (no .scn), GTR1Vanilla (16 loc dirs, 0 .scn), StockCarExtreme (32 loc dirs, 0 .scn). Driver-discovery compatibility, not conversion measurement.

Investigation (2026-12-01): SimTopRace2009/TC2000 Baires `ValueError: no decodable submeshes` traced to ISI-encrypted old-layout `JET.GMT` (Baires.mas, 24926 bytes, decrypted 24910, mesh_count=0 at 0x16C but 0x174 table obj_count=1/vcount=204). `gmt_semantic.find_submeshes` returned 0; `gmt_layout.old_to_new_semantic` now falls back to structural `old_to_new` in this case. Verified: SimTop Baires converts+validates ok; TC2000 Baires converts but has unrelated unresolved `logos.gtr` TRK validation issues. Regression test `test_semantic_bridge_falls_back_when_no_submeshes` added.

Resolution (2026-12-16): the earlier fallback was a structural bridge because the real rf1 descriptor at 0x2EE (750, 2 mod 4) was skipped by the 4-byte alignment filter in `find_submeshes`. Scanning all byte offsets with strict header-field/bounds validation now decodes JET.GMT geometrically (180 vertices/612 indices/204 faces/material JET); Baires archive reruns clean 2,142/2,142 per title; synthetic unaligned + corpus regression tests added; report `toprace_tc2000_baires_jet_20261216.json`.

Investigation (2026-12-01): TC2000 Potrero invalid (whole-game and single-track) caused by unresolved TRK MASFile refs: `logos.gtr` (shared Logos.mas in TC2000 source) and `SantaFe.gtr` (cross-track ref from PotreroWet). Not a converter crash; validation/content dependency issue. TC2000 Baires single-track post-fix residual `logos.gtr` unresolved is explained by isolated conversion missing shared Logos.gtr; whole-game TC2000 refresh produced Logos.gtr in location outputs. Whole-game order dependency confirmed: Potrero validated before SantaFe -> `SantaFe.gtr` unresolved; with proper end-of-run known archives Potrero validates ok. Fixed in `rf1_whole_game.py` by post-pass reclassification of unresolved-MASFile-only invalids when refs become known; verified TC2000 `--only Potrero --only SantaFe` = 2 converted, 0 invalid, Potrero revalidated.

Investigation (2026-12-01): RRTG2 Nurburgring invalid caused by `missing HATTarget=True` in `Nurburgring_IGA.trk` (21 meshes, all `CollTarget=False HATTarget=False`). Main `Nurburgring.trk` has 125 HATTarget=True. Source TRKs also contain no `HATTarget=True`; GTR2 stock Locations TRKs with no HATTarget=True: 0. Validation/content issue, not a conversion regression; no safe auto-fix without mesh-role evidence.

## CUBE MTS 4.20 corpus characterization (2026-12-01, read-only)

Scanned all 68 `.mts/.MTS` files under the corpus base (all NascarSimRacing):
68/68 parse `parse_header` as 4.20, 68/68 `parse_mesh_table` succeeds, 0
errors. Submesh descriptor counts: 2 (66 files), 1 (2 files). Small corpus;
4.10 not present in scanned tree.

## CUBE MTS 4.20 submesh stream encoding (2026-11-29)

Compared 4.10 and 4.20 submesh tables. 4.20 files parse geometry via the
existing 196-byte descriptor grid, but their submesh streams are not u16
triangle indices: values include many 0xFCxx/0xBFFF words, interpreting them
as IEEE half-floats yields alternating NaNs and implausible magnitudes, and
no repeat period below 8 words exists (period-8 rate 0.192). The
`u32 count + u16 indices` layout used by 4.10 does not apply. No local
QuickBMS/aluigi/rfactortools script or web result documents `CUBE_MTS_4.20`.
**Unblock:** a producer/consumer trace or a known 4.10/4.20 pair with matching
geometry to isolate the transform.

## Two remaining RaceGMT meshes use a distinct submesh type (resolved 2026-11-27)

`plots01.gmt`/`plots02.gmt` in Zolder09 were the last 2 of 643 RaceGMT files
without a `0x20004051` submesh table. **Correction of an earlier correction:**
the `0x2000403d` header does exist (at offset 1255 / 995 respectively). A
previous scan missed it because it is not 4-byte aligned and the byte pattern
was searched as `3d 00 40 20` instead of the little-endian `3d 40 00 20`.
A second earlier note claiming they have no such header was therefore wrong.

The decoded variant is:

- `0x2000403d` section header `[magic, group=0, count=37 or 32]`.
- **88-byte vertices**: `[y,z,x]` position, `[x,y,z]` unit normal, a NaN/zero
  pad pair, unit tangent and bitangent triples, then four `(u,v)` pairs.
  All 37/32 normals, tangents and bitangents are unit-length.
- A `u32` index count followed by that many `u16` indices immediately after
  the vertex table: 51 indices (max 36) for `plots01`, 36 (max 31) for
  `plots02`.

`read_variant_submeshes()` implements this and `to_gtr2_gmt()` falls back to
it. **All 643/643 RaceGMT meshes now convert to parseable GTR2 GMTs.**
Full-tier tests: `test_racegmt_corpus_converts_to_gtr2` (now requires exactly
643) and `test_variant_submeshes_decode_zolder09_plots`.

## HAT tail per-phase byte structure (2026-11-29)

Computed the modal-byte fraction for each of the 34 phases of Brno's HAT tail:
all phases 0.055-0.056, identical to a seeded byte-shuffle control (mean 0.0546,
max 0.056). No fixed 34-byte phase carries a constant field, confirming that
the node stream is not a fixed-stride array and that interleaved/variable
framing remains the only model consistent with the code evidence.

## HAT tail index triples are game-specific (2026-11-29)

Compared all byte-offset windows whose three packed index fields are valid
(b44-bounded) in the tails of same-layout GTR2 3Brno and Race07 2007_Brno:
82,931 vs 81,595 distinct triples but only 148 shared, exactly equal to a
seeded shuffle control. The node-tree index data is therefore not shared
across games, consistent with cross-game HAT bodies being non-transferable and
with `hat_transfer_heights()` needing to preserve the target's node tree and
only replace height samples. Do not attempt to copy a node stream between games.

## RaceGMT column 4: collinearity trap (2026-11-27)

A re-test on `PEOPLE_STAND_01` found **r=+1.000** between column 4 and triangle
area, edge12, edge20 and y-span simultaneously. This is a **statistical
artifact**, not four independent discoveries: those features are mutually
collinear on this mesh (each triangle has one short near-vertical edge and two
long similar edges). Exact-error checks settle it — no feature matches column 4:
y-span max error 3.41, max edge 2.38, mean edge 0.32, area 1.47. Across 1,223
records from 120 RaceGMT files, column 4 also has weak/no correlation with the
other four record columns (|r| ≤ 0.52). Do not pursue area/edge proxies further
without a new structural hypothesis.

## RaceGMT column 4: exact linear combination — negative (2026-11-27)

Fitted column 4 as a fixed linear combination of the other four record floats
plus a constant on 48 `PEOPLE_STAND_01` records. Least-squares coefficients
are large and unstable (constant 7.58, c0 +267.9, c1 -263.6, c2 -0.35,
c3 -48.3) and the max error is still 0.194. No fixed linear form explains the
field; combined with the earlier negative families, column 4 needs producer
code or a new structural hypothesis.

## MTS 4.20 external bone data: ANM inventory (2026-11-27)

Inventoried all MAS members in NascarSimRacing: 26,473 `.mts`, 6,238 `.dds`,
1,992 `.tga`, **748 `.anm`**, 360 `.bin`, plus small counts of other types. No
`.skel`/`.bone`/`.weight` resources exist; the only skeleton-like names are
pits props (`FUELRIG.MTS`). **345 archived `.anm` files contain the literal
`ISIBONE` marker**. `anm_format.read_anm()` decodes them: e.g.
`pitanims.mas/AIRGUNBACK.ANM` has 4 bones named `ONE01`..`ONE04` with TRS
keys (position + unit quaternion + time).

These are bone animation transforms, not mesh bind-pose vertex positions, and
their names are generic, so they do not supply the missing geometry for 4.20
skinned MTS files. The external-data dependency remains unmet.

## CUBE MTS 4.20 quantized int16 positions — negative (2026-11-27)

Tested whether 4.20 meshes hide vertex positions as quantized int16 triples
rather than f32. On `TLRC.MTS` (10,780 bytes), a stride-6 scan for runs of
plausible int16 triples found only two runs (19 and 11 triples) at offsets
4978 and 5114, both overlapping the already-decoded normal stream region.
They are coincidental alignments, not a position table. Combined with the
earlier f32 scan (zero large finite triples) and the stream analysis (unit
normals/UVs), 4.20 geometry still requires external bone data not present in
the MTS.

## HAT leaf extra fields are not plane coefficients (2026-11-27)

Now that leaf triples are known to index three adjacent height samples,
tested whether the other 24 bytes of each 34-byte leaf encode the triangle's
height plane `height = a*x + b*z + c`. On 2,000 seeded leaves of
3ANDERSTORP.hat, correlations between every leaf word offset (0,4,...,28)
and the fitted (a,b,c) coefficients are all below |r|=0.24. The extra
fields are not simple plane coefficients; their semantics remain open.

## f0 cumulative vertex offset — weak (2026-11-27)

Tested whether f0's bytes encode the cumulative vertex count of all preceding
meshes (rather than just the immediately previous mesh) on 5,836 seeded GTR2
meshes: `(cum - low) % 256 = 2` in only 17.5% and `(cum - byte2) % 256 = 1`
in 18.1%, versus 87.8% / 64.1% for the immediately previous mesh's vertex
count. The reference is confirmed to be the immediately preceding mesh;
cumulative offsets add no decoder.

## replay small_b: wheel-speed channels — negative (2026-11-27)

Tested whether `small_b` derives from the four u16 channels at record offset 8
(wheel-speed-like) on `Brno HOT LAP.Vcr` (779 frames): correlations
short0 +0.144, short1 -0.176, short2 +0.091, short3 -0.164, spread -0.090,
relative spread -0.039, sum -0.054, short0-short1 +0.238. A lag sweep
(-40..+40 frames) against small_a, angle_like and short0-short1 also stays
below r=0.25. No wheel-speed or delayed-channel relationship is supported.

## RaceGMT column 4: perpendicular texture projection — negative (2026-11-27)

Tested whether column 4 is the V-coordinate complementary to the already
decoded column 0 (`texture U = sin*x + cos*y`). Using the per-record axis,
`perp = -cos*x + sin*y` correlates r=-0.938 with column 4, and the fitted
slope is remarkably stable across files (-0.049408 on three PEOPLE_STAND
meshes), but the fit is **not exact**: max error 0.265 on a signal spanning
about 1.07, and a quadratic fit only reduces it to 0.242. Intercepts differ
per file (20.83 / 19.56 / 18.30), so this is a correlated proxy, not a
decoder. Combined with the earlier geometry/UV/hash negatives, column 4
should not be revisited without a new structural hypothesis or producer code.

## f0 stream3 rule is not deterministic (2026-11-27)

The stream3 association does not yield a usable decoder. On 5,836 seeded
meshes, a rule "always offsets (2,1)" matches 52.6%; "stream3 -> (2,1),
otherwise (1,4)" matches only 25.8%, and the inverse 42.3% — both worse than
the constant. The stream3 effect is a modest probability shift, not a
selector. Do not treat it as a decoding rule.

## replay small_b: linear/curvature models — negative (2026-11-27)

On `Brno HOT LAP.Vcr` (779 frames), `small_b` spans only (-0.0421, 0.0485).
A linear fit against smoothed `angle_like` gives RMS error 0.0134 and max
error 0.0486 — comparable to the whole signal range — for window widths 5,
20 and 50, so it is not a scaled/filtered steering angle. Correlations with
position-derived quantities are weak: heading rate r=+0.289, speed r=+0.056,
v^2 * heading rate r=+0.259, |heading rate| r=+0.038. Combined with the
earlier negatives (not fixed-point quantized; uncorrelated with yaw-rate
derivatives) there is still no unit mapping. Do not repeat these linear
models without a new structural hypothesis.

## f0 index-count signal is explained by ic == vc (2026-11-27)

Within the dominant `(2, 1)` byte-offset group (3,072 seeded GTR2 meshes),
the previous mesh's **index count** also yields offsets (2, 1) for 2,007
meshes (65.3%). This is **not an independent second signal**: for 2,006 of
those 2,007 meshes `index_count == vertex_count` exactly (mean ratio 1.001).
The (1, 4) group shows no index-count relationship (in 1..4 for b2 = 0.1%),
and triangle-count offsets are chance-level in both groups. So the reference
quantity remains the previous mesh's **vertex count**; do not claim f0 tracks
index count as a separate property.

## RaceGMT column 4: UV-area hypothesis — negative (2026-11-27)

Tested UV-derived and mesh-center features on `PEOPLE_STAND_01` (48 records):
UV triangle area r=+0.768 (max error 4.115), UV perimeter r=+0.766 (max error
1.144), centroid-to-mesh-center distance r=-0.028, nearest-center distance
r=-0.125. These are new features (not in the earlier x/y/z/U/axis/projection/
hypot/ordinal/group/facing list), but none matches column 4 exactly, so the
value remains unassigned. Do not pursue UV-area proxies without a new
structural hypothesis.

## RaceGMT column 4 feature search (2026-11-29)

Tried to derive triangle-record column 4 from the decoded quantities on
`PEOPLE_STAND_01`: x, y, z, texture U, per-record axis (cos,sin), perpendicular
projection, x^2/y^2, hypot(x,y), ordinal, group, and each submesh's 3-word
facing vector. Best single-feature fit was x^2 with max error 0.245 over 48
records (x alone 0.247); adding the per-group facing vector makes the least
squares system singular because it is constant within each group. The value is
not a linear function of any decoded field, so column 4 stays unassigned. Do
not repeat this feature search without a new structural hypothesis.

## HAT stream-start framing search (2026-11-29)

The GTL.exe reader at `0x451080` reads two u32 words (8 bytes) followed by a
signed control byte. Tested whether the HAT tail begins immediately after the
16-byte record table plus its 8-byte zero pair with small u32 counts and a
control byte in `{0,1,254,255}`; no plausible framing was found at that offset
or in the first 200 KB of Brno's tail. The reader's 8-byte read is therefore
probably record payload rather than child counts, or the stream starts at an
unrelated offset. Re-tested the index-window search with all three declared
bounds (b36=70,987; b40=76,437; b44=40,189): each shows strong enrichment over
a byte shuffle (34.6x / 32.1x / 76.7x) but none yields a contiguous aligned
node array, so choosing the correct bound does not unblock serialization. Combined with the uniform 34-phase distribution and the
<5-record contiguous runs, this leaves the on-disk framing unresolved. Do not
retry a fixed-offset tree parse without new code evidence.

## f0 mod-256 offset 1-vs-2 is not predictable (2026-11-29)

Follow-up to the controlled `(prev_vc - f0_low) % 256 in (1,2)` signal (81.4%
vs 1.6% shuffled). Tested whether the choice of 1 vs 2 is determined by the
previous mesh's vertex-count parity, presence of stream2/stream3, material
index 0, or index-count parity, on 6,002 qualifying meshes. All splits were
nearly even (e.g. previous mesh has stream2: 99.8% for offset 1 vs 98.8% for
offset 2; material index 0: 23.7% vs 43.7%). No discriminator found, so the
signal stays a correlation, not a decoder.

## HAT strict-bound window gaps (2026-11-29)

Applied the same node-frame search with the stricter b44 index bound: 85,882
windows qualify in Brno's tail. The most common gap between consecutive
windows is 34 bytes (28,244), but 43, 3, 53 and 63 bytes are also frequent and
the 34-phase distribution is uniform; the longest contiguous stride-34 run is
5. This is consistent with variable-length interleaving of node records and
control fields, and still gives no on-disk framing transform. Do not retry a
fixed-stride node array without new code evidence.

# Open issues — offline research record (2026-11-23)

## HAT tail periodicity at 34 and 77 bytes (2026-11-26)

Byte-lag autocorrelation on 64-KB tail windows found much stronger structure
than the previously reported 8-byte exponent-byte effect: agreement at stride
34 is 11.2–16.3% and at stride 77 is 11.6–16.1% across Brno, Monza, Enna,
Dubai and Anderstorp, versus ~1.4% for a seeded byte shuffle (a >7x signal).
43 and 87 bytes are weaker companion lags; 77 = 34 + 43. The agreement is
spread fairly evenly across all phases of each period, so it is not a single
constant field in a fixed-size record, and no record layout is claimed.
Full-tier test added.

## GDB class mapping is not cross-era (2026-11-26)

Re-examined the rF1 `Filter Properties` vs SimBin `SpecialClasses` gap as a
possible conversion rule. rF1 tokens are track/season descriptors
(`srgrandprix`, `owchallenge`, `roadcourse`, `2005`, `lienz`, `nscrs`, ...)
and do not resolve to `.veh`/`.hdv` class tags (<1%). SimBin class-block keys
resolve to `.car` tags (>95%). Token overlap is <10%, and no GTR2/GTL GDB key
or value carries the rF1 track properties. The fields are semantically
different, so no class-mapping rule exists — this is a corpus negative, not a
missing implementation. Full-tier test added.

## rF1 bridge choice matters for validation (2026-11-27)

Compared the two rF1→GTR2 GMT paths on a seeded 150-member sample from
`../RF1Vanilla`: the default structural bridge (`old_to_new`) passes
`validate_conversion.validate()` in 0/150 cases because 82 sources have
multiple submeshes and only the first record is rebuilt; the semantic bridge
(`old_to_new_semantic`, used when `relayout=True`) passes 150/150 with exact
positions, UVs, faces and f0. This is a tool-path choice, not a format
discovery, but it materially affects conversion correctness. Full-tier test
added.

## Replay car labels vs HDC configs (2026-11-27) — negative

Tried to calibrate the replay steering channel using each car's
`SteerLockRange`/`SteerLockSetting` from `.hdc`. Replay metadata gives a car
label such as `03002_GT_SALEEN_S7R.CAR`, but the 5-digit prefix does not occur
in any shipped GTR2 `.hdc` file (zero matches across all replays/HDCs). The
labels are menu IDs, not HDC identifiers, so no per-car scale rule can be
derived from the local corpora. Full-tier guard added.

## HAT height scale has no universal law (2026-11-27)

Fitted B against matched AIW elevation per track: the regression slope spans
roughly 0.01 to 16 world-units per metre, and neither z-score (`1/std`) nor
min-max (`range`) normalisation fits across layouts. Combined with the
track-specific affine fit reported earlier, this rules out a simple shared
unit conversion from local corpora. Consolidated into
`test_hat_field_b_tracks_local_elevation`.

## HAT polygon count vs grid area (2026-11-27)

Since `body[36]` is the input polygon count, tested whether it tracks track
complexity. AIW waypoint count gives only r=0.353 (p=0.098, not significant),
but the area covered by the decoded grid (32/inv_cell_x x 32/inv_cell_z)
gives r=0.553 across 34 GTR2 layouts with seeded permutation p=0.001 —
consistent with tessellation density being chosen per physical layout extent.
This is an association, not a decoder. Full-tier test added.

## HAT tail does not embed record heights (2026-11-27)

Tested whether the trailing stream stores copies of the record table's height
floats: exact bit-pattern hits in Brno are 0.074% of tail words versus 0.057–0.085%
for shuffled controls; Monza 0.021% versus 0.015–0.026%. At chance — the tail
is not a flat height cache. Consolidated into
`test_hat_trailing_stream_is_not_plain_float_records`.

## HAT reader b40-record hypothesis (2026-11-27) — negative

GTL.exe's reader allocates b40 x 16-byte records and reads them from a stream
before invoking the 34-byte node parser. Tested whether those records are the
on-disk table: at index b44 and beyond the "records" are implausible (B in the
1e15 range or zeros) in Brno and Monza, so the file's 16-byte table contains
exactly b44 entries, not b40. The b40 records must come from a derived stream;
their origin remains unresolved.

## Cross-format steering comparison (2026-11-27) — negative

Compared standardized distributions of the two independently decoded steering
channels: replay `short_pair_difference` (4 replays) has median skew −0.07,
kurtosis 4.9 and 58% of samples near zero; GTTF frame `+16` steering (20
ghosts, 29,053 frames) has skew 20.2, kurtosis 635 and 20% near zero, with
18/40 file extrema exactly ±1.0 clamp values. The channels are therefore not
directly comparable across formats (different normalization/clamping), so no
joint calibration is claimed.

## HAT virtual read is plain fread (2026-11-27)

Resolved one part of the framing question: the stream vtable `0x6dce18` maps
its read method (+0x1c) to `0x5700c0`, which calls `fread(buffer, 1, size,
handle)` when its mode word at +0x14 is zero. There is **no decompress or
transform** in the read path. Therefore the 34-byte node stream must be read
from a different file or stream position than the raw HAT tail section we
examined; the reader function takes a filename argument and opens it through
this stream, so identifying which file is passed is the remaining step. Clarification:
`0x570070` (vtable +0x14) is `fwrite(buffer,1,size,handle)` and `0x5700c0`
(+0x1c) is the matching `fread`; the 0x4528xx function is the writer and
0x4529e0 the reader. Crucially, the node parser `0x451080` is passed a
separately allocated buffer (`operator new` at 0x452bcc), not the file stream —
so the 34-byte node records are read from an in-memory structure derived from
the file, which explains why raw tail bytes do not match.

## HAT node layout vs raw tail (2026-11-27) — framing gap

Attempted to parse real HAT trailing streams using the code-derived 34-byte
node layout. Across Brno/Monza/Enna, no byte phase 0..33 yields a run of u32
words that are plausible record indices (< declared record count; best rate
<0.1%), and no zlib-like header appears in the first 10 KB of the tail. So the
reader's virtual stream applies an additional framing/transform not present
in the raw decompressed file. The 34-byte node layout remains a verified code
artifact, not a directly parseable on-disk structure. Full-tier guard added.

## HAT 34-byte node records (2026-11-27)

Traced `0x4503c0` in GTL.exe: each node reads **0x22 = 34 bytes** from the
stream. The parser extracts:
- a 21-bit field (`and ecx, 0x1fffff`);
- a u32 whose low 10 bits (`&0x3ff`) are shifted left 11 and whose high 11
  bits (`>>21`) are added — a packed pair;
- three u32 values used as indices into the 16-byte record table (`shl eax,4`,
  bounds-checked against `[esi+0x74]` with base `[esi+0x78]`);
- a 16-bit field at node offset 28.

This explains the previously measured 34-byte byte-lag periodicity as the
actual node stride, not just exponent-byte structure. The runtime nodes are
0x5c (92) bytes. No full field-level decoder claimed. Code-evidence test
extended.

## HAT trailing stream is a typed node tree (2026-11-27)

Traced GTL.exe's tail parser at `0x451080`: it reads two u32 words and one
signed byte from the stream; the byte must be in -3..2 (values -1/-2 are
special-cased). It then computes a pointer into the 92-byte-node array
(`imul ecx, 0x5c`) and recursively calls `0x4503c0` for child nodes. The
trailing stream is therefore a serialized tree of typed 92-byte nodes, not a
flat float or record array — consistent with the variable length, the failed
fixed-stride searches and the histogram-driven float plausibility. No
field-level decoder claimed.

## HAT tail alignment negative (2026-11-27)

Motivated by the writer's 32-byte structures, tested whether tail u32s are
32-byte-aligned offsets: 16.3% of Brno tail words are multiples of 32 versus
3.2% for random bytes, and 0.6% are aligned offsets inside the tail. A
byte-shuffled control preserving the histogram gives 16.6% — the enrichment is
entirely due to the tail's zero-byte distribution, not pointers. Consolidated
into `test_hat_trailing_stream_is_not_plain_float_records`; no decoder claimed.

## HAT trailing stream writer code (2026-11-27)

Continuing past the record loop: `0x459610` reads a count and an array base
from the HAT object and writes internal pointers at 32-byte intervals, then
returns the array; `0x45c3d0` writes 8-byte prefixes (two u32s) of those
32-byte elements and walks linked lists through `+0x1c` for up to three hops
to emit variable-length metadata. Combined with the 0x60 (= 3 x 0x20) bytes
allocated per polygon earlier in the writer, this explains why the trailing
stream has no fixed record stride and why its periodicity is driven by float
exponent bytes rather than a repeating template. No field-level decoder is
claimed.

## HAT aux counts fully decoded (2026-11-27)

Traced the two count-computing functions called by the HAT writer:
- `0x459480` recursively counts nodes in a tree whose nodes hold four child
  pointers at `+0x54..+0x60` plus one at `+0x64` — a quadtree-like structure;
  its result is written as `body[44]`, the 16-byte record count.
- `0x45b1d0` is a **pure function of one integer**:
  `T(0)=0; T(1)=T(2)=1; T(n)=1+T(n//2)+T(n-n//2)` for `n>=3` — the node count
  of recursively halving an n-gon until at most two pieces remain (related to
  the "Gaussian elimination for HAT poly" producer diagnostic).

Testing `T(body[36])` against `body[40]` on **all 178** local HAT files gives
exact equality in 178/178 cases, including the files whose value is 32767 or
65535 (these are genuine plateaus of the step function, not u16 saturation).
Thus `body[36]` is the input polygon count and `body[40]` its bisection-tree
size — both aux counts are now decoded. `media_tool.hat_bisection_count()`
exposes the recurrence; full-tier test added.

## HAT writer record loop (2026-11-27)

Continuing at 0x45e606: the record count (`body[44]`) is computed by
`0x459480` from `[ebx+0xc]`; the writer allocates a 4-byte pointer array of
that length, then loops (0x45e680-0x45e6bf) over the pointers and writes, per
record, 4 bytes from `ptr+0`, 8 bytes from `ptr+0x18`, and 4 bytes from
`ptr+0x10`. That exactly matches the on-disk 16-byte record
`[x, (opaque u32, height f32), z]` and confirms the opaque word and height are
adjacent runtime fields. Records are emitted in runtime-list order, which
explains the weak correlation between record index and AIW waypoint index.
No new semantic decoder follows from this yet.

## HAT writer located in GTR2Dedicated.exe (2026-11-26)

New evidence source: the dedicated server binary keeps producer strings that
the game EXE strips. `GTR2Dedicated.exe` contains "Gaussian elimination for HAT
poly failed once/twice" and "Build HAT database everytime tracks are loaded
(for development purposes)" — the HAT database is fitted from track polygons
with polynomials and can be rebuilt at load time, explaining why bodies differ
between games for the same signature.

Immediate-address scanning (correct `.rdata` base file 0x267e00 -> RVA
0x669000) found two references to the `Ver 0.08 ...` string's RVA in `.text`,
one at ~0x45e430. Disassembly of that writer shows it emits exactly the
verified header: 46 bytes (0x2e) of version string, a 4-byte word from object
+0x1028, four f64 grid parameters from +0x8/+0x10/+0x18/+0x20, then a count
from an external structure (allocated at 0x60 bytes/element) and a count from
function 0x45b1d0 (0x10 bytes/element). This is consistent with the decoded
`body[36]/[40]` aux counts but does not resolve their semantic units.
Full-tier code-evidence test added.

## RaceGMT opening record layout (2026-11-27)

Parsed the 36-byte opening records of `PEOPLE_STAND_01/02`, `STAND_25` and
`SEATS29_LODA`: `[3x u16 indices (0,1,2)...][6 zero bytes][u32 ordinal][5 f32]`.
The u32 at record offset +12 equals the record ordinal (0..7 in all four
files) and the five f32 values are finite and bounded. Later records diverge
(NaNs, varying index resets), so the layout is verified for the opening run
only. Full-tier regression test extended.

## RaceGMT payload indexed records (2026-11-27)

Located the first `(0,1,2)` u16 triple in several RaceGMT payloads (offset 292
in the four sampled models) and parsed 36-byte records from there. The first
eight records carry sequential index triples `(0,1,2) .. (21,22,23)` in
`PEOPLE_STAND_01/02`, `STAND_25` and `SEATS29_LODA`; later records reset with a
model-dependent period (8 in PEOPLE_STAND, longer elsewhere), so no full
record layout is claimed. This matches the writer's variable 32-byte
structures only partially. Full-tier test added.

## RaceGMT payload probing (2026-11-26)

After adding the container splitter, probed the payload of several `RaceGMT\0`
meshes: f32 triples (plausible positions) and u16 index triples recur at 36-
and 72-byte strides (`PEOPLE_STAND_01`: 172 index-triple hits, dominant delta
36; `SEATS29_LODA`: 5,518 hits, dominant 36; `TREE_HD_1_11`: dominant 72),
but other files show 10-/24-byte deltas and no universal record size. The
payload therefore has model-dependent sub-structures; no geometry decoder is
claimed beyond the verified container fields.

## HAT record fields: information-theoretic characterization (2026-11-26)

On 20,095 sampled Brno records (entropy U 14.13 bits, B@0.01 6.73 bits,
ix 4.64, iz 4.71): MI(U, grid bucket) = 7.765 bits, identical within 0.025 to
a shuffled-U control (7.740) — the u32 carries no spatial-position
information. MI(B, bucket) = 4.86 bits, far above chance — B is a spatial
height field, consistent with the elevation correlation. This cleanly
separates the two fields without claiming a u32 decoder. Full-tier test added.

## HAT u32 as fixed-point fraction (2026-11-26) — partial negative

The top u32 values are recognizable fractions of 2^32: Brno 0x33333334~0.2,
0xcccccccc~0.8, 0x73333334~0.45; Monza 0xc0000000=0.75, 0x40000000=0.25,
0x80000000=0.5, 0x20000000=0.125. So the field behaves like a normalized
fraction in [0,1] rather than a float or a counter. However it is not strictly
quantized (only 1.2%/5.4%/3.0% of Brno/Monza/Enna values land on 1/1024),
and it does not correlate with normalized arc length, elevation, or AIW y
(|r| < 0.05, at permutation chance). No semantic decoder is claimed.
Full-tier test added.

## HAT 32-byte signature decoded as spatial-grid parameters (2026-11-26)

The "track-stable 32-byte signature" is not opaque: disassembling GTR2.exe's
height-tree query at RVA `0x45de40` shows it is four f64 values used directly:

```
ix = int((x - [edi+0x08]) * [edi+0x10])
iz = int((z - [edi+0x18]) * [edi+0x20])
bucket = ((ix << 5) + iz) & 0x3ff
```

`body[4:36]` decodes as exactly `(origin_x, inv_cell_x, origin_z, inv_cell_z)`
under `<4d`. Brno: `(-1537.2717, 0.0151066, -1059.1428, 0.0260321)`; sampled
record x/z then map to `ix,iz ∈ 0..31`, i.e. a 32x32 = 1024-bucket grid, with
`&0x3ff` matching the code. Across all 178 HAT files the inverse cell sizes
are positive and 97.9% of 371,442 sampled records map in range; six rF1/SCE
files use a 64x64 grid and wider mask. `hat_grid_params()` and
`hat_grid_bucket()` expose this, and the `hat-layout` CLI reports `grid_params`.
The u32 record field is still not the bucket index (agreement with any 10-bit
slice of it is at the 0.1% chance level). Full-tier test added.

## HAT bodies are not cross-game reusable (2026-11-26)

Among 18 signatures shared across games (GTR2/GTL/Race07), no body is
byte-identical across games. Record tables also diverge: GTR2 Brno has 40,189
records vs Race07 41,530 with only 3 identical 16-byte records at the same
index; GTR2 Anderstorp 27,357 vs GTL 27,185 with 24 identical. Therefore HAT
files must stay game-specific during conversion even when the layout signature
matches; only the signature is transferable metadata. Full-tier test added.

## `.hat` field B is local elevation (2026-11-26)

Matched each record's `(x, z)` to the nearest AIW waypoint and compared B with
that waypoint's y:
- r = 0.654 (Barcelona), 0.907 (Brno), 0.780 (Donington), 0.841 (Monza),
  0.929 (Magny), 0.911 (Dubai), 0.805 (Imol);
- seeded shuffle of y among records gives |r| < 0.1; a circular shift of the
  y series (which preserves spatial autocorrelation) has mean r ≈ 0;
- on flat Dubai a robust affine fit is nearly exact (slope 0.0156, intercept
  2.499, MAD 0.00032, 61/90 points within 0.02); Magny also fits (36/60),
  while Brno's tight hairpins put overlapping road sections at different
  heights above/below a sample, producing outliers under nearest-waypoint
  matching.

So B is a **local surface-height value** with a track-specific scale, not a
width or a waypoint-count proxy. Together with `htree.cpp` and the quadratic
height-surface query in GTR2.exe, this supports the "height tree / surface
cache" interpretation. No universal unit conversion is claimed. Full-tier
test added.

## HAT producer strings and declared header counts (2026-11-26)

New evidence source: static analysis of `../GTR2Steam/GTR2.exe` (PE32, `.text`
RVA 0x401000). Adjacent strings in `.rdata` around RVA 0x670118:
`..\Source\htree.cpp`, a float+`Ver 0.08 This file is automatically generated`,
`.GTR`, `.TRK`, `.hat`, `HAT\`. Immediate-address scanning located:
- the HAT path builder at RVA 0x45e6d0 (appends `HAT\`, track stem, `.hat`);
- two `htree.cpp` error-log sites at RVA 0x45b854/0x45b984 (source lines 367
  and 405) inside a spatial-query routine that applies 6-double (`QWORD`)
  transforms in a 3-element loop with a bounds check.

The decompressed HAT body starts with `generated\x00`; `body[4:36]` is the
known signature, and `body[36:48]` holds **three u32 counts**. The third equals
the number of 16-byte records exactly (178/178 files across 9 corpora). The
old scanner in `hat_record_count()` stopped at valid zero-valued records
(`B = 0.0`, `U = 0`) and undercounted 6/34 GTR2 files; the tool now uses the
declared count with a validated fallback. Full-tier regression test added.

## `.hat` field B vs track widths (2026-11-26) — negative

Compared each layout's median |B| against median AIW `wp_width[0]` and
`dwidth[0]` across 14 independent GTR2 layouts: r=0.113 (permutation max 0.305)
and r=0.237 (max above observed). B is not a track-width or groove-width
parameter. Full-tier test added.

## `.hat` u32 float reinterpretations (2026-11-26) — negative

Tried reading the opaque record u32 as an IEEE float in little- and
big-endian, byte-swapped and sign-flipped forms across Brno/Monza samples.
"Finite <1e6" rates were 0.578–0.607 versus 0.575 for random bytes, and
"small <100" 0.521–0.556 versus 0.521 random — all at chance.

## `.hat` trailing-stream float interpretation (2026-11-26) — negative

Tested both IEEE byte orders and all four byte phases on the tail: ~70% of
4-byte words and ~49% of 8-byte pairs decode as "plausible" floats, but a
byte-shuffled control preserving the histogram gives the same ~48.5% for
pairs, and the rate is identical at every phase and in both endiannesses.
The apparent float-likeness comes from a byte histogram concentrated in
float-exponent ranges (0xC0–0xE0 = 19.6%, 0x00–0x20 = 18.8%), not from float
records. Full-tier test added.

## `.hat` u32 field negatives (2026-11-26)

Tested the remaining u32 in the 16-byte record:
- correlation with record ordinal is 0.012 (Brno), -0.002 (Monza), -0.0003
  (Dubai) — not a sequence number;
- no byte position or low-bit band correlates with the ordinal, and low 4 bits
  are near-uniform;
- 93 duplicated `(x, z)` points in Brno carry **zero** matching u32 values,
  and Dubai shows only 44/822 (5%, chance-level) — not a hash of position;
- previously tested CRC32/adler32/MD5 of packed float fields and raw float
  interpretation also failed (58% plausible vs 57.5% random).

The u32 stays opaque. Full-tier test added.

## `.hat` record A/C are track-space points (2026-11-26)

Earlier tests ruled out exact equality with AIW waypoints or CAM cameras, but
a polyline-distance test shows the `(A, C)` pairs are track-related:
- median distance to the nearest AIW waypoint segment over ~600 sampled
  records: Brno 18.2 m, Monza 6.2 m;
- distribution-preserving control (shuffling the C column among records):
  84.7 m and 96.5 m — ratios 0.21 and 0.06;
- the points are therefore interpolated/surface samples near the track, not
  waypoints themselves.

Together with B's near-constant per layout and the opaque u32, the 16-byte
record is now understood structurally: `[track x, unknown u32, layout
scalarB, track z]`. No exact semantic decoder is claimed. Full-tier test
added.

## `.hat` field B vs track scale (2026-11-26) — weak / pseudo-replication caveat

A pooled correlation of the table's near-constant B against AIW waypoint count
looked strong (r=0.66, n=32), but 32 rows included duplicate byte-identical
layouts. Deduplicating to 14 independent GTR2 layouts reduces it to r=0.495
with seeded permutation p~0.07 (not significant at 1%); 43 independent Race07
layouts give r=0.326, p~0.04. So B has at most a weak association with track
scale and is not a waypoint-count proxy. Its sign also fails to track AIW
signed area (18/32 agreement, chance 0.56). Full-tier test records the caveat.

## f0 reverse association with material families (2026-11-26)

Using 16,547 nonzero f0 markers from 40 GTR2 `.gtr` archives, tested the
reverse of the known material→f0 association under seeded, distribution-
preserving permutation:
- equal-f0 pairs share an exact material name in 6.7% of cases (permutation
  mean 0.29%) — too weak for an ID;
- they share the first 3 characters of the material name in 18.8% of cases
  (permutation mean 3.5%), and the first 2 in 19.3% (4.2%) — a family-level
  association;
- name length agreement is 21.3% vs 11.8% permuted, mostly a by-product of
  common name lengths.

This refines "associated with material identity" to "weakly associated with
material family"; no decoder is claimed. Full-tier test added.

## `.hat` trailing stream periodicity (2026-12-01)

After the record table and its 8 zero bytes, byte-lag autocorrelation was
scanned over lags 4..512 in Brno/Monza/Spa:
- lag-8 agreement is 0.089 (Brno), 0.107 (Monza), 0.074 (Spa) versus 0.013–0.017
  for a seeded shuffle; the rate is uniform across 64 KB blocks;
- other strong lags (140, 164, 280, 304, 348, 420, 468) are multiples of 4;
- the most-matching byte values are float exponents (0x40, 0xC0, 0x3C–0x39),
  suggesting repeated exponent bytes rather than arbitrary bytes.

But interpreting the tail as 8-byte `[f32, f32]` records fails at every phase:
only ~48% of pairs are plausible floats, the same as random bytes. So the
periodicity is a real structural constraint, not a decoded record layout.
Full-tier test added.

## `.hat` records vs AIW/CAM positions (2026-12-01) — negative

Tested whether the 16-byte record table's f32 triples are track waypoints:
- Brno has 40,189 records vs 1,304 AIW waypoints; Monza 29,286 vs 1,397;
- with a 0.5-unit match tolerance, zero records coincide with any AIW waypoint
  or CAM camera point in Brno or Monza, and zero under a shuffled control;
- nearest-waypoint distance medians were identical to shuffled baselines
  (30.05 for Brno, 22.87 for Monza), so the triples are not a sparse subset
  of the waypoint set either.

The coordinate interpretation is not supported. Full-tier test added.

## `.hat` body has a 16-byte record table (2026-12-01)

Hexdump of `body[36:]` showed a repeating pattern: from offset 48, 16-byte
records `[f32 A, u32 unknown, f32 B, f32 C]` where B is roughly constant per
layout (e.g. Brno +2.79, Monza -2.87, Dubai +2.92) and A/C vary over the
track's coordinate range. The table ends with an 8-byte zero pair followed by
a different stream. Record counts span 7 (`4Zhuhai`) to 61,412 (`3Estoril`)
and are identical across byte-identical bodies; a seeded count permutation
gives 5 observed within-class agreements vs mean 0.125 / max 3 (p < 0.001).
This is structural evidence only — the fields' units and the trailing stream
remain undecoded. Full-tier test added.

## `.hat` signature generalizes to Race07 (2026-12-01)

The `Ver 0.08` Race07 `.hat` variant carries the same 32-byte `body[4:36]`
layout signature as GTR2/GTL. Verified: `2007_ANDERSTORP.hat` matches GTR2
`3ANDERSTORP`/`SANDERSTORP`; 41 Race07Vanilla files form 18 distinct signatures
and 93 Race07Complete files form 43. Same-signature bodies are mostly
deterministic (61/123 pairs byte-identical after byte 4), with 8 long-prefix
pairs showing layout revisions. The `media_tool.py hat-layout` CLI therefore
works unchanged across all three games. Full-tier test added.

## Driver small_b vs longitudinal acceleration (2026-11-26) — negative

Added the untested longitudinal channel (frame-to-frame change in step
distance, both raw and per-second) to the `small_b` probe. Across eight long
replays the mean correlation is 0.003 (raw) and 0.002 (per-second), with a
seeded permutation p = 0.89 — at chance. Consolidated into the existing
`small_b` kinematic negative test rather than adding a duplicate.

## Driver small_b negatives (2026-11-26)

Probed the sixth f32 (`small_b`) against elevation delta, speed, heading rate
and lateral acceleration across all 8 long replays, including lags -10..+10
for lateral acceleration. Every channel has mixed signs across replays and
mean |r| below 0.25; no lagged peak is consistent. Absolute elevation and
heading show track-dependent correlations (e.g. 0.63 at Anderstorp North,
-0.45 at Monza) that do not generalize. `small_b` remains undecoded.
Full-tier test added.

## Driver small_a vs AIW gradient (2026-11-26) — track-dependent

Tried to calibrate `small_a` as a road-gradient reading by mapping replay
positions to the nearest AIW waypoint and computing local slope over ±3
waypoints. Correlations vary widely: Brno HOT LAP r=0.98, Magny-Cours 0.72,
Monza HOT LAP 0.65, Monza 0.11, Imola 0.00 (all vs seeded shuffles near 0).
So `small_a` is gradient-like on some tracks but is not a universal AIW slope
reading; no scale conversion is claimed. Full-tier test records the spread.

## Driver small_a tracks elevation (2026-11-26)

The fourth f32 in the 53-byte driver-state body (`small_a`, byte 41, values
within [-1,1]) is strongly correlated with the frame-to-frame change in
position y across all 8 long replays: r = 0.130–0.960, mean **0.641**, 8/8
positive; seeded permutation of the series within each replay gives p<0.001.
So it is a vertical-motion / gradient-like channel, not padding. `small_b`
remains at chance against elevation, heading rate, speed and lateral
acceleration. No unit mapping is claimed. Full-tier test added.

## Driver short-pair vs lateral acceleration (2026-11-26) — secondary

The same pair difference was tested against position-derived lateral
acceleration (step distance x wrapped heading rate) on the 8 long replays:
7/8 negative, mean r=-0.108, seeded permutation p=0.028. This is weaker than
the heading-rate association (8/8, mean -0.171, p=0.004), so heading rate is
the primary driver and lateral acceleration a derived/secondary effect. The
full-tier signal test now asserts both orderings.

## Driver steering channel calibration (2026-11-26) — negative

Tried scaling the pair difference into a steering angle using a bicycle-model
estimate atan(L*yaw_rate/speed) with fixed L=2.5 m across the long replays.
Median raw/radian ratios span roughly 10^3 to 10^5 and several replays show
no dominant sign, so no universal scale or units can be derived. Full-tier
test added.

## Driver u16 wrap-modulus search (2026-11-26) — negative

Tested whether the four u16s are wheel counters wrapping at a modulus other
than 65536: repeated the delta-magnitude vs speed correlation across eight
replays for moduli 1024, 2048, 4096, 8192, 16384, 32768 and 65536. No modulus
gives a consistent channel — the best per-replay r stays below 0.5 and at most
2/8 replays exceed 0.2 for any modulus. Full-tier test added.

## Driver short-pair difference vs heading rate (2026-11-26)

A fresh kinematic probe found the first useful driver-state signal:
- across 8 replays with >=300 records (both games), `shorts[0] - shorts[1]`
  correlates with position-derived heading rate in **all 8**, with r from
  -0.087 to -0.365 (mean -0.171);
- individual slots correlate weakly and with inconsistent signs, and raw
  deltas vs speed were previously shown to be trend artefacts;
- seeded corpus-level permutation (500 rounds, shuffling each difference
  series within its replay) gives p = 0.004 for 8/8 same-sign results.

So the first two u16s behave like a wheel pair whose difference is a
steering-like channel. Exact units and which wheel is which remain unknown;
no decoder beyond the association is claimed. Full-tier test added.

## Driver u16 deltas vs speed (2026-12-01) — trend artefact

Tested wrapped frame-to-frame deltas of the four driver-state u16s against
position-derived speed across seven GTR2 replays:
- one small replay (`Anderstorp.Vcr`, 91 frames) showed r = 0.724 for slot 1,
  but dropping its three fastest frames reduced it to 0.017;
- across all 28 replay/slot pairs, four exceeded |r| = 0.15 after outlier
  removal — more than a seeded speed shuffle produced (mean 2, max 2), but
  **with inconsistent signs** (Imola positive, Monza HOT LAP negative);
- linear detrending of both series collapsed all four to |r| <= 0.109.

So the apparent association is a shared slow trend, not wheel speed. The u16s
stay undecoded; full-tier test guards the negative.

## f0 bytes vs material strings (2026-12-01) — negative

Because f0 is strongly associated with material identity, its two meaningful
bytes were tested as 8-bit slices of hashes of the material name and stage
strings (12,002 sampled markers):
- `lo`/`hi` are not material indices or counts (only 2.6%/3.9% fall below the
  file's material count; exact index matches <1%);
- `sum`, CRC32 and MD5 of material-name bytes at every byte position give hit
  rates at the distribution-preserving expectation (e.g. `sum/lo` 47 vs 46.7
  expected, 51 shuffled) — no signal.

The byte-pair origin remains unknown; preserve byte-for-byte. Full-tier test
added.

## `.hat` signature is cross-game stable, body is not (2026-12-01)

The two shipped GTL `.hat` logs share the same 32-byte `body[4:36]` signature
as the corresponding GTR2 layout: `NANDERSTORP` matches GTR2 `3ANDERSTORP` and
`SANDERSTORP` exactly, `MBNuerburgring` matches none of the 34 GTR2 files.
A seeded name-to-signature permutation (1000 shuffles) gives 2 observed
co-occurrences vs mean 0.127, `p = 0.003`.

However the bodies are not convertible: total lengths differ by 39,243 bytes,
and aligned byte agreement from offset 36 decays from 27% in the first 10 KB to
~1% (chance is 0.4%). Shared 16-byte windows occur at varying shifts, so there
is no simple splice/insert rule. The earlier CAPABILITIES claim that no
header-only cross-game conversion applies is confirmed and strengthened.
Full-tier test added.

## `.hat` ID vs track assets (2026-12-01) — negative

Tried to derive the header's 12-byte track ID from the corresponding track's
assets:
- raw u32 bytes of `body[4:8]` appeared in 9/15 track folders, but mostly in
  `.tga`/`.bik`/`.jpg` media. A distribution-preserving control matching the
  zero-byte mask produced hits in 24.9/15 — the real values occur *less* often
  than chance, so this is coincidence, not an embedded ID;
- 1,669 candidate strings (track name, `.hat` name, every asset filename and
  stem, with/without extension, upper/lower) hashed with CRC32, adler32 and
  MD5 low/high vs both ID slots: **zero** matches;
- CRC32/adler32/MD5 of the contents of 408 asset files in those folders:
  **zero** matches.

The identifier remains opaque. Full-tier test guards the negative.

## f0 vs CRC16 hashes (2026-11-26) — negative

Tested CRC16-CCITT (0x1021/0xFFFF) and CRC16-IBM (0xA001/0) of material names
and every stage string against both meaningful f0 bytes across 9,312 GTR2
markers. Hit rates were 0.0061/0.0059 (names) and 0.0059/0.0062 (stages),
all **below** the 0.0078 chance rate. No CRC16 variant explains f0.
Full-tier test added.

## f0 vs stage-string indices (2026-11-26) — negative

Checked f0's two meaningful bytes against the count of stage strings and the
number of non-empty stages in the corresponding material across 6,705 GTR2
markers: hit rates 0.77% (chance ~0.78%). Only 742/6,705 (11%) even have both
bytes fall inside the stage-index range. No indexing relationship.
Full-tier test added.

## `.hat` body is deterministic per layout (2026-12-01)

Following the header finding, all 34 bodies were compared after byte 4:
- 28 exact equivalence classes on `body[4:]`, five with 2–4 members
  (11 files total). Within each class the rest of the 1.4–4.7 MB body is
  **byte-identical** — e.g. `3Brno`/`4Brno` over 3,782,765 bytes and
  `3Monza`/`4Monza` over 2,649,256 bytes.
- `body[16:36]` is a separate 20-byte layout signature with 17 values,
  grouping Dubai ×4, Donington ×3, Magny ×3, Oschersleben ×3, Valencia ×3,
  and pairs of ANDERSTORP/Barcelona/Brno/Monza/Spa/Hockenheim. Its
  within-track match rate matches the header's 24/28 (permutation mean 1.24,
  max 6, seed 2026).
- Different physical layouts sharing a track name (Monza Jn, Hockenheim GP,
  Barcelona N, Dubai variants) diverge at offsets 16 and 36 respectively —
  useful for identifying which `.hat` belongs to which layout.

This corrects the earlier "high-entropy, no structure" reading: the entropy is
high but the data is a deterministic per-layout blob, not per-file ciphertext.
No semantic decoder is claimed. Full-tier test added.

## `.hat` header bytes 4:16 are a per-track identifier (2026-12-01)

The earlier `.hat` characterization only sampled the high-entropy body. A
separate seeded, permutation-controlled test on all 34 GTR2 `.hat` headers
found structure the earlier scan missed:
- after the `generated\x00` marker, `body[4:16]` is identical in 24/28
  within-track pairs (15 track groups), versus permutation mean 1.2 / max 6
  (1000 shuffles, seed 2026), `p < 0.001`;
- the four mismatches are Monza GP vs Jn and Hockenheim GP vs national/short —
  genuinely different layouts, so they are exceptions rather than failures;
- `body[0:4]` is mostly per-file (10/28 matches), localizing the identifier to
  the trailing 12 bytes.

`isi_crypt.crypt_info()` reads the block as a signature/key pair whose derived
signature is not in `GAMES`; CRC32/adler32/MD5 of the track name do not produce
`body[12:16]`. No cipher or field semantics are claimed — only that the
header is structured and track-derived. This corrects the earlier "no
structure" wording in the gMb inventory note for the header region; the
body-after-header negative stands. Full-tier regression test added.

## Driver u16s vs live per-wheel units (2026-12-01) — negative

Used the live shared-memory per-wheel units from `../gtr2-agent-tools` as an
independent oracle for the replay driver-state u16s:
- fixed-point `/256` interpreted as tyre temperature fits Monza.Vcr (86% in
  60–110 C, matching the live 73–76 C observations) but fails on Imola.Vcr
  (12%) and Magny-Cours.Vcr (3%);
- half-float interpreted as tyre pressure fits only 3.9% of 17,500 samples in
  the live 1.5–3.0 bar range;
- neither field correlates with derived speed or lateral acceleration.

So the four u16s remain wheel-like but undecoded. Full-tier test guards the
negative so a future session does not re-test the same units without new
evidence.

## GTTF units cross-checked against live runtime telemetry (2026-12-01)

The updated `../gtr2-agent-tools` repo documents live GTR2 shared-memory units
(steering/throttle/brake in [-1,1], RPM as a float). Using those as an
independent units oracle on 44,631 GTTF frames:
- `+32 / 1024` spans 1177–5807, 100% inside a plausible 800–9000 RPM band,
  lag-1 autocorrelation 0.992 versus ~0 for shuffled values — RPM-shaped;
- `+16` is entirely within [-1,1] (range -0.21..1.00), and 99.94% of `+8` is
  too — consistent with normalized control channels.

This is a units/range corroboration, not proof of exact field identity; no new
semantics are claimed. Permutation-controlled full-tier test added.

## GSC-family EXE static loader trace — blocked by packing (2026-11-28)

Tried to trace the GSC-family mesh loader statically to derive the ISI decryption skip from code. Result:
- `CopaPetrobrasdeMarcas/Marcas.exe`, `StockCarExtreme/GSC.exe` and `Automobilista/AMS.exe` are **packer stubs** (imports `VirtualAlloc`/`GetProcAddress`; no GMT loader strings at all).
- `GameStockCar/GSC.exe` is YMY-packed but retains an unpacked data image containing `Error reading mesh from GMT file %s` at RVA `0x128b008`; radare2 analysis finds **no code xrefs** and no immediate references to that address, so the corresponding loader code is not present in the static image.
- The unpacked `GTR2.exe` loader (`fcn.005d68d0`) is a different-generation reader and does not establish the GSC skip parameter.

So the code-first route to the GSC loader is blocked without unpacking/runtime tooling. The correct `skip=4` remains empirically validated on 150/150 sampled members. Full-tier regression test records the packing state.

## Face winding convention verified across old/new layouts (2026-11-28)

Compared triangle cross products against the stored vertex normals:
- decoded GSC members: forward agreement 0.0, reversed **1.0** (14 samples);
- rF1 old-layout meshes: forward 0.0, reversed **1.0** (12 samples);
- GTR2 target meshes: forward 0.0, reversed **1.0** (17 samples).

All three generations use the same inverted winding-vs-normal convention, so `gmt_layout.old_to_new_semantic()` correctly preserves index order — no winding flip should be introduced. Full-tier regression test added.

## GSC GMT geometry SOLVED: wrong ISI skip, not region masks (2026-11-27)

**Breakthrough.** All earlier "region-specific mask" work was an artifact of decrypting ISI-encrypted GSC GMT members with `skip=1`. The correct parameter is **`skip=4`**: `isi_crypt.decrypt_bytes(raw_member, 4)` yields the native GSC magic (`...bba8bf90`) directly with **no residual XOR**, and the bulk vertex/index data is intact.

Evidence:
- **150/150** sampled members across Automobilista, StockCarExtreme, GameStockCar and Copa Petrobras de Marcas decode via `gmt_semantic.decode_gsc_member()` with submeshes, **plausible positions and faces** (e.g. `AMBULANCE001.GMT` 2,433 faces, `PURCHASED.GMT` 5 submeshes / 8,786 faces, `ARMCO01.GMT` 96 faces).
- Five unmasked GMT images embedded in `GameStockCar/GSC.exe` (file offsets `0x3a3980`, `0x3a3ed0`, `0x3a44f0`, `0x3a5080`, `0x3a5cb0`) were found with the same native magic and fully plausible geometry — direct confirmation that the magic byte `0xa8` is a real GSC-era format revision, not a masked GTR2 magic.
- With `skip=1` those same members show the apparent per-file `magic ^ K` masks and implausible vertices; sweeping `skip` showed `skip=4` collapses every magic key to `K=0` and restores geometry.

`decode_gsc_xor_gmt()` is retained only as a historical artifact path (structure without geometry); the old "mask schedule", "per-vertex run", "name/metadata derivation", "no alignment counterpart" and "geometry caveat" sections below are **superseded** and kept for provenance. Use `decode_gsc_member()` for conversion work. Full-tier regression test added.



All work here is **offline**: no game was launched. "Runtime-dependent" means
conclusively establishing it requires actual game execution.

## GTTF +48 packs two signed channels (2026-11-28)

Extending the +48 halfword study across all 29 ghosts:
- **low i16** ↔ steering +8: median |r| **0.099** vs 0.015 permuted (already recorded);
- **high i16** ↔ engine +32: median |r| **0.122** vs 0.021 permuted, with 21/29 files exceeding 3× their own permutation baseline.

So slot +48 is best described as two packed signed 16-bit channels, one steering-related and one engine-related. Neither has a confirmed fixed scale (the empirical slope varies by file), so no unit is claimed. Full-tier permutation-controlled regression test added.

## GTTF +48 units: low signed 16-bit half (2026-11-28)

Slot +48 is almost always near `0xFFFFxxxx`, i.e. two signed 16-bit fields rather than a float. Decoding the **low half as int16** produces a much stronger steering association than the raw u32:

- median |correlation| with steering `+8` = **0.503** across 12 ghosts, vs **0.021** permuted (~24×);
- the high half gives only 0.134, and neither half tracks curvature (0.016) or yaw rate (0.06–0.07);
- the empirical slope `low_i16 ≈ A * (+8) + B` varies by file (A ≈ 29k–42k), so no fixed unit/scale is claimed.

This is a verified structural invariant: +48's low half is a steering-related signed quantity, but its units and sign convention remain unknown. Full-tier permutation-controlled regression test added.

## GTTF remaining slots vs reconstructed kinematics (2026-11-28)

Permutation-controlled study across all 29 ghosts using reconstructed world speed, steering `+8`/`+16` and engine `+32`:

| Slot | median \|r\| with +8 | with +16 | with engine | with speed | verdict |
|---|---:|---:|---:|---:|---|
| +40 | ~0.05 | ~0.05 | ~0.04 | ~0.03 | at chance |
| +44 | ~0.04 | ~0.01 | ~0.03 | ~0.02 | at chance |
| **+48** | **0.193** | 0.08 | 0.168 | 0.03 | **modest steering/engine coupling** |
| +52 | ~0.05 | ~0.06 | ~0.05 | ~0.04 | at chance |
| +56 | ~0.02 | ~0.03 | ~0.04 | ~0.02 | at chance |
| +60 | ~0.05 | ~0.03 | ~0.04 | ~0.06 | at chance |

For +48, the permuted baseline for the +8 coupling is 0.018 (≈10× lower) and 19/29 files exceed twice their own baseline; the sign varies by track. This is a weak but real association, not a decoded semantic — exact units remain unknown. Full-tier permutation-controlled regression test added.

## GTTF +36 is not an AIW surface attribute (2026-11-28)

Tested slot +36 against nearest-AIW-waypoint `galpha`, `width` and waypoint index across 12 ghosts: median |correlation| 0.009 / 0.012 / 0.012, all at or below permutation baselines. Combined with the curvature negative (|r|<0.01), +36 remains structurally characterized (quantized lattice) but semantically unresolved. Full-tier regression test added.

Session-time inference attempt: searched `GTR2Steam/GameData` and `Config.ini` for 36000/43200/46800 outside event files; only `LAUNCHTIME=600` exists and the other matches are coordinate substrings in `.ds` files. The 10h/12h/13h interpretation remains an inference from the exact header values, not corpus-confirmed.

## GTTF +32 gear-ratio bands and +36 curvature negative (2026-11-28)

With reconstructed world positions and 5-frame smoothing, `+32 / speed` clusters near the F550's gear-ratio-derived bands. Bands were computed **from the actual setup files**: `HewlandLS200.grb` ratios, `BMS550.hdc` gear settings (0/3/7/11/17/22), final drive 3.10 and `Michelin_GT.tyr` rear radius 0.355 m, scaled by the observed `1024` engine-speed factor → ~85.5k/97.5k/111k/138k/177k/250k raw per m/s. Across 7,047 samples from 8 ghosts the median relative distance to a band is **0.0496**, versus **0.1247** for six random log-uniform bands (permutation p≈0.01). This strongly supports an engine-speed interpretation but the exact scale remains unconfirmed; full-tier regression test added.

Slot `+36` is **not** path curvature: median |correlation| with 3D path curvature is **0.007** across 10 ghosts (full-tier regression test). Its quantized-lattice structure remains the only verified fact.

## GTTF heading semantics resolved: atan2(dx,dz) (2026-11-28)

With reconstructed world x, ghost `+12` heading aligns with AIW pointer-chain tangents in the **world x/z plane** as **`heading = atan2(dx, dz)`**: median circular coherence **0.858** across 15 matched ghosts (dominant convention in 10/15 files; equivalent `-atan2(dz,dx)` in the rest). The earlier y/z-only test gave 0.404 and the DSI-line test 0.318 — both were degraded by the missing x. Full-tier regression test added (median >0.7 across 29 ghosts).

## GTTF frame +16 vs engine speed (2026-11-28)

Frame `+16`, with its clamped (`|+16| > 0.99`) frames removed, still couples weakly to engine `+32`: median |correlation| **0.152** across 29 ghosts vs **0.020** for shuffled values. Unlike the +8/+16 "steering" result, this survives removal of the saturation frames. It is consistent with a throttle/engine-related control signal but does not establish pedal semantics (the earlier acceleration negative stands). Full-tier permutation-controlled regression test added.

## GTTF slots +40/+44/+52/+56/+60 packed-half study (2026-11-28)

Decoded each sentinel-like u32 slot as two signed i16 halves and tested them against engine, path controls, steering and speed with permutation baselines:
- **slot +44** halves vs `path_f4`: median |r| **0.071** vs **0.013** permuted (5.4×; 26/29 files >2× baseline); vs engine 0.126 vs 0.021.
- slot +40 halves vs `path_f3`: median |r| 0.024 vs 0.015 — weak, not promoted.
- slots +52/+56/+60: at chance.

Slot +44 therefore carries a weak but reproducible path/engine-related packed signal; exact units remain unknown. Full-tier permutation-controlled regression test added.

## GTTF path_f4 vs gear bands (2026-11-28)

Assigned each frame to one of six gear bands derived from the F550 `.grb`/`.hdc`/`.tyr` setup (as in the +32 study) and compared `path_f4`:
- pointwise correlation with gear index: median **−0.200** across 29 ghosts, vs **−0.005** with permuted gear labels;
- within-gear correlation with normalized engine position is modest (median r 0.142 vs 0.003 permuted);
- `path_f3` is high (>0.9) in only 6.4% of decelerating frames — not a simple brake flag.

This supports f4 as a throttle/demand-like channel on the reference line (stronger in low gears), but neither channel reproduces the ghost's own pedal positions; exact semantics remain unclaimed. Full-tier permutation-controlled regression test added.

## .Vcr replay files share the IRSR container (2026-11-29)

The nine shipped `GTR2Steam/ReplayData/*.Vcr` files are gzip-compressed with
the same `//[[gMb1.000f…]]` wrapper and `IRSR` v1.05 magic as time-trial
ghosts. `simbin_events_tool.parse_payload()` already reads all nine: TRK/AIW
names, driver, co-driver, team, car and `session_seconds` (always one of
36000/43200/46800) parse cleanly, and the CLI handles them without changes.
However, `find_frame_grid()` returns None for every replay: the GTTF 7-byte
marker `01 00 00 34 00 20 00` is absent and a stride autocorrelation shows
a 20-byte repeating pattern instead. A broader search over strides 20..2040
(phases and 4-byte field offsets up to 128) found **no** monotonically
increasing f32 or u32 field with plausible frame deltas, so the replay frames
are not laid out as a simple fixed-stride time series with a leading time
word. Replay frame layout is therefore a distinct, undecoded format —
recorded as a new avenue, not claimed as solved. Full-tier header regression
test added.

## UV tiling ratios are material properties (2026-11-29)

Grouping 8,816 meshes with decoded tiling ratios by their material name found
487 groups with at least three meshes. In **91.6%** of those groups every mesh
had the same `(ratio4, ratio6)` pair, versus **4.8%** when the same ratio pool
was shuffled across groups (distribution-preserving). So the tiling ratios
are a material-level property rather than per-mesh noise, which is promising
for transferring UV scaling during conversion once a source material is known.
Full-tier permutation-controlled regression test added.

## UV parser fallback tightened after regression (2026-11-29)

The earlier change exposing single-block UV blocks whenever `rec[7]==0` was
too permissive: a few meshes have `index_offset - rec[6]` larger than
`vertex_count*32`, producing a misaligned `stream2_data`. A targeted run of
`tests.test_gmt_format` caught this (`448 != 256`). The parser now exposes the
fallback block only when its length is exactly `vertex_count*32`. The
column-7/column-1 stream invariant was also re-scoped to the two-stream layout
(it does not hold for single-block UVs, which end in zeros). All 35 module
tests and the five affected full-tier tests pass after the fix.

## VCR payload has an 86-byte fundamental period (2026-11-29)

Byte-level autocorrelation (unaligned, lags 1..200) on `Anderstorp.Vcr`
initially appeared to peak at lag **86** (0.567 matching bytes vs 0.127
shuffled) over the window 0x400..0x3000. Localizing the measurement showed
the periodicity is **confined to the header region** (first ~0x2000 bytes:
0.78 at lag 86, and 0.91 in 0x800..0x1000), while the bulk data drops to
0.04–0.06. So the 86-byte structure is a header table, not the frame grid —
the earlier "86-byte frames" reading was too broad and is corrected here.
Earlier 4-byte-aligned stride searches also skipped 86 because it is not a
multiple of 4. A short 12-record run in the header has an increasing f32 at
+0 (~0.022 s steps) and a constant 10.545 at +16, but it does not extend
across the file. Frame semantics remain undecoded. Full-tier test scoped to
the header region.

## GTTF vs IRSR header flags (2026-11-30)

Parsed the post-filename header fields on all 29 GTTF ghosts and nine IRSR
replays. Every GTTF file has the identical flag tuple `(a=0, b=0, c=1, u=0)`;
session variation is carried solely by `session_seconds`
(36000/43200/46800). IRSR replays use several tuples (`a` 0/1, `b` 0/1/6,
`c` 5/8, `u` 0/1); `b=6` appears in two of the three "HOT LAP" files and
`c=8` only in Magny-Cours, but with nine samples no semantics are claimed.
Full-tier regression test added.

## Replay time-shift editor (2026-11-30)

Added `shift_replay_times()` on top of the verified decoders: it patches every
frame's f32 time word and each participant's finite activity-window bounds in
place, leaving sub-record bodies and the summary duration (a span) unchanged.
Verified on three GTR2 replays: per-frame deltas are 64.0 s within f32
tolerance (Monza's 4,920 frames show max rounding ~1e-5 s), participant starts
shift identically, and re-parsing yields identical frame counts, sub-record
counts and end offsets. Full-tier test added.

## GTL v1.01 replay format resolved (2026-11-30) — correction

The earlier "GTL declares zero frames" conclusion was an artifact of applying
the v1.05 summary layout to a v1.01 file. The v1.01 summary starts after the
participant records with the f32 sentinel `-1e32`, then three zero-prefixed
fields: u24 frame count, u24 sub-record count, and f32 duration. Example:
`ae c5 9d f4 | 00 cc 04 00 | 00 55 06 00 | 00 ca 63 76 42` decodes to
1228 frames, 1621 sub-records, 61.6 s. `parse_replay_summary()` now detects
both versions and `parse_vcr_frames()` uses a version-aware start offset.
**All 13 local replays (9 GTR2 + 4 GTL) parse exactly to their final byte.**
Full-tier tests updated.

## GTL replay v1.01 frame variant (2026-11-30)

The four GTL `.Vcr` replays parse as IRSR v1.01 but their summary declares
zero frames and zero duration, and the post-summary region begins with zero
bytes followed by the -1e32 sentinel. A permissive frame loop produced three
phantom empty frames from those zeros; `parse_vcr_frames()` now rejects
zero-count summaries and zero-subcount frames, returning None for GTL replays
while all nine GTR2 replays still parse exactly. Full-tier test added.

## f0 direct ID reuse in material records (2026-12-01) — negative

f0's exact u32 appeared in the corresponding material record in 283/3,667
markers versus zero for random u32s, but inspection showed the matches were
trivial common words (`0x3f800000` = 1.0f, `0xffffffff`, ASCII fragments such
as `0x44442e31`). Excluding those left no consistent offset. Interpreting f0
as four ASCII bytes also failed: only 264/21,481 markers (1.2%) were fully
printable. Another negative for the consolidated f0 list.

## f0 vs member filename (2026-11-30) — negative

Across 21,481 GTR2 markers, f0's bytes matched CRC32 or byte-sum values of the
GMT's archive member name at rates indistinguishable from seeded permutation
baselines (e.g. CRC low byte 77 vs 78). Added to the consolidated rejected
list in `docs/format-findings.md`.

## PHS final EXE sweep (2026-11-30)

A final case-insensitive string sweep of `GTL.exe` found no `PHS`,
`Physics2.gtl`, `AIStrat.gtl` or `LiveTrack2` references (only an unrelated
`PhSUW` instruction-byte match). The executable imports generic file
enumeration and `CreateFile`, but no PHS-specific consumer was identified.
Combined with PAR2 metadata naming `GTL_Update_0901.exe` and insufficient
recovery slices, PHS remains blocked by the missing updater.

## CAM orientation vs AIW heading (2026-11-30) — weak negative

Across 112 matched cameras from GTR2 tracks, camera orientation yaw showed
only a weak association with the nearest AIW waypoint's tangent heading
(r 0.062 vs 0.031 for seeded shuffles). Position inversion was already
confirmed, but no comparable orientation transform was established. Recorded
as a negative.

## f0 vs object-list offset / file bytes (2026-11-30) — negative

Across 21,481 GTR2 markers, f0's byte pair matched the low/high byte of the
object-list offset, GMT file length, or mesh vertex offset at rates
indistinguishable from seeded permutation baselines (e.g. 102 vs 84 for
`obj_list_offset & 0xFF`). No file-offset encoding. This experiment is listed
in the consolidated f0 section of `docs/format-findings.md`.

## Driver u16 pairing and AIW ordinal negative (2026-11-30)

Following the EXE reader/consumer paths produced no new semantics: the u16
fields show no meaningful correlation with AIW waypoint ordinals along a DSI
ghost line (|r| <= 0.073, comparable to permutation baselines) or with path
curvature. Structurally, the four values behave as wheel-like pairs — on
Monza.Vcr the median rear pair gap is 5 out of a ~19,000 scale (<0.1%), far
below shuffled values — but the encoding/scale is not consistent across cars
(Imola samples are ~136/0/1280). Recorded as a structural observation plus
negatives; no decoder claimed. Full-tier test added.

## Driver u16 fields vs curvature (2026-11-30) — negative

The four u16 fields at driver-body +8 show no meaningful association with
path curvature computed from consecutive decoded positions (|r| <= 0.049,
comparable to seeded permutation baselines). Combined with earlier negatives
(speed, time, fixed-point temperature), these fields remain undecoded.

## Normal-tier profiling (2026-11-30)

cProfile of the normal suite showed 307 s total, dominated by 613,005
`zlib.decompress` calls (130 s) inside 3,951 `mas_tool.read_archive` calls;
`zlib.compress` when writing test archives added 26 s. Added a bounded
64 MB decompressed-member cache keyed by archive path + mtime_ns + offset;
normal tier went 263.5 s → 252.3 s (252 tests, 0 failures). Cache invalidation
on updated files is covered by a regression test — an earlier version without
mtime in the key returned stale data.

## gMb container inventory and .hat negative (2026-11-30)

The GTR2 install has 197 gzip+gMb files across four extensions: `.dsi` (142),
`.gtt` (29), `.hat` (17), `.vcr` (9). `compress_simbin()` reproduces all 197
byte-for-byte. `.hat` payloads begin `Ver 0.08 This file is automatically
generated` but show no byte-level periodicity (best lag match 0.015), no
meaningful u8-prefixed strings, and entropy ~7.4–7.6 bits/byte. 34 GTR2 and
2 GTL files share this layout (1.4–4.7 MB bodies). Their f32 alignment is
irregular and body lengths are not consistently 4-byte aligned, so the body is
likely packed/compressed data. Decrypting the body with the three known gMb
Encryptomatic keys (0x22c6, 0x1c79, 0x4d7) raised entropy to ~7.91 and produced
no readable text, so that cipher is ruled out. Recorded as a negative with the
full container inventory. Full-tier test added.

## Driving-school .dsi files share the replay stream (2026-11-30)

The `.dsi` instructor files under `GTR2Steam/GameData/DrivingSchool` are
gzip + gMb + IRSR v1.05 payloads. The replay summary and frame decoders parse
them exactly to EOF (e.g. 281 frames / 281 sub-records for A1_Level 4), with
one 53-byte driver-state sub-record per frame. `read_ghost_line()`'s polyline
is **exactly** the sequence of those sub-records' decoded positions — 281/281
and 258/258 byte-exact matches in two sampled files. This independently
confirms the byte-29 position layout and unifies the two decoders. Full-tier
test added.

## Semantic GMT reader magic gap fixed (2026-11-30)

`gmt_semantic.find_submeshes()` only accepted magic low words 0x4011/0x4015/
0x4035. The corpus also contains 0x6011 (189 meshes), 0x6035 (18), 0x6015 (3),
0x4001 and 0x4013 — used by BRIDGE1, camera and speaker meshes. Those files
returned zero submeshes from the semantic reader even though the structural
parser found them. Expanded `MAGIC_LO` to all eight variants; verified zero
mesh/submesh count mismatches across 3,199 archived GMTs. Full-tier test and
`tests.test_gmt_semantic` pass. A follow-up guard found 11 chance matches
across 923 raw encrypted GSC members (the pipeline decrypts before parsing, so
these are harmless); a full-tier test caps such matches below 20.

## f0 vs material metadata lengths (2026-11-30) — negative

Tested whether f0's byte components encode material name length, stage count,
or parsed string count. Across 21,481 GTR2 mesh markers all correlations were
below the 0.05 reporting threshold under seeded permutation baselines.
Combined with earlier negatives (mesh ordinal, stage indices, geometry CRC,
name hashes, shader registry), f0 remains an opaque per-mesh identifier whose
decoding is unnecessary for conversion as long as it is preserved byte-for-byte.

## Remaining driver-state fields (2026-11-30) — negative

Tested the four u16 fields at body +8 and the small f32s at bytes 41/49
against derived speed, frame index and half-float/fixed-point interpretations.
In Monza.Vcr the u16s divided by 256 cluster near 70 (median 72, 86% in
30..130), suggesting fixed-point temperatures, but Imola.Vcr has a median of
2.0 under the same transform — so the interpretation does not generalize.
The small f32s have no speed correlation (|r| < 0.03). These fields remain
undecoded. The replay CLI now prints the decoded first-driver position/angle
and raw u16s for inspection.

## Driver-state angle field (2026-11-30)

Corrected a labeling error in `vcr_driver_state()`: the angle-like f32 is at
byte 45 (`floats[4]`), not byte 41. At byte 41 and 49 the values are small
(typically |v| < 0.05). On 542 moving frames of Monza.Vcr the byte-45 field
correlates with `atan2(dx, dz)` derived from consecutive decoded positions at
|r| ≈ 0.52 (shuffled baseline ≈ 0.05), so it is heading-related but not an
exact match — likely a steering/YAW value with different smoothing or
wrapping. Added a full-tier permutation-controlled test.

## Driver-state body alignment resolved (2026-11-30) — correction

The apparent "varying f32 alignment" in 53-byte driver bodies was an
off-by-one: searching every byte offset found plausible world coordinates at
offset **29** in 288/300 sampled records (not 28). `vcr_driver_state()` now
reads four u16s at +8 and six f32s from +29. On a 793-frame Monza sample the
first three f32s have lag-1 autocorrelation ~0.999 and median consecutive
displacement <5 m, versus ~100× larger for shuffled samples — they are the
car's world position. The fourth field lies in ±pi and is associated with
position-derived heading (|r| ~0.52 on moving frames vs 0.05 shuffled), but
is not an exact match. Remaining fields and units are still unknown.
Full-tier test added.

## Replay sub-record tags (2026-11-30)

Classified the low byte of sub-record headers across all nine GTR2 replays.
Tags `0..N-2` appear once per driver participant (counts thousands per
replay), `0x68` accompanies the `Safety Marshal` entry, and `0xff` marks event
records. Some `0xff` bodies contain NUL-separated texture names such as
`DYTEX000`, `SRTEX000`, `SSTEX000`; others carry short numeric payloads whose
sub-types are not yet decoded. The 53-byte driver-state bodies contain four
u16 values plus six f32 fields, but alignment of the f32 block varies between
records, so no field-level decoder is claimed. Added `vcr_record_tag()` and a
full-tier test.

## Replay CLI reporting (2026-11-30)

`simbin_events_tool.py FILE --replay` now reports participants (with decoded
CAR/skin names and activity windows), the summary record, and the parsed frame
stream (declared/total frames, sub-record count, first/last times, exact EOF).
The PHS producer/consumer avenue was revisited: GTL.exe contains no
`Physics2.gtl`/`AIStrat.gtl` string (only generic `.GTL` archive references),
and searches for the GTL 0.9.01 updater again found only v1.1 material. No new
PHS evidence; that avenue remains blocked by the missing updater.

## Replay variants resolved: all 9 GTR2 files parse (2026-11-30)

Two exceptions to the frame decoder were traced to data handling, not new
formats:
- `Anderstorp.Vcr`: after the declared 121 frames, a second continuous
  82-frame segment follows; parsing until EOF yields 203 frames and lands
  exactly on the payload end. Frame time wraps from 18.85 s to 0 at index 81
  (lap boundary). `parse_vcr_frames()` reports both declared and total counts.
- `Dubai International.Vcr`: the participant name `René Wijnen` contains a
  Latin-1 byte (0xE9), rejected by an ASCII-only printable check. That stopped
  the participant chain at two records and mislocated the summary. Allowing
  high Latin-1 bytes finds all four participants; the real summary is at
  offset 740 (`count_a=24`, `count_b=64`, duration 28.954 s) and frames parse
  exactly.

All nine GTR2 replay payloads now parse to their exact final byte. Full-tier
test updated.

## Replay frame decoder complete (2026-11-30) — correction

Re-reading `fcn.00527890` revealed that the `+1` applies **only** in the
special branch; the normal size is `((header >> 8) & 0x3ff)` with no +1. My
first parser incorrectly added one in both branches, which is why frame
alignment failed. With the corrected `vcr_subrecord_size()`,
`parse_vcr_frames()` consumes **7 of 9** GTR2 replay payloads exactly:
- frame count = `count_a` (24–7,460);
- each frame = u32 absolute session time + u16 sub-record count;
- each sub-record = u32 header + packed-size payload;
- total sub-records == `count_b` (90–142,974);
- `last_time − first_time` == summary duration (f32 tolerance);
- first frame time == that replay's participant window start.

`Anderstorp.Vcr` parses all 121 frames but leaves trailing bytes, and
`Dubai International.Vcr` uses a different summary marker. Both remain
variants. Full-tier regression test added.

## Replay frame/sub-record layout from reader disassembly (2026-11-30)

`fcn.0052be30` (ghost reader) loops `count_a` times (summary field stored at
`0x2c2420`): each iteration calls `fcn.00526730`, which reads a **u32** into
the frame object and a **u16** at `+8` (the sub-record count), then calls
`fcn.00527890` that many times. The sub-record reader reads a u32 header and
derives a payload size of `((header >> 8) & 0x3ff) + 1`, with `+1` when bits
30–28 are `0x2` and bits 18–23 are zero; the low 10 bits look like a type tag.
These layouts are code-verified. However, applying them from the end of the
summary does not align with the sampled payload bytes (no size formula parsed
more than a handful of frames), so either an additional structure intervenes
for IRSR files or the virtual read method interprets that value differently.
Recorded as code-level layout knowledge plus a parser negative; byte-pattern
test extended.

## Per-frame replay records not located (2026-11-30)

Attempted to extend the participant/summary decoders into the bulk payload by
using the `0x52a540` writer loop and the summary counts. The bytes immediately
after the summary contain a one-off header-like block (e.g. 26 bytes beginning
`06 00 68 34 00 21 00 40` in Anderstorp.Vcr) that does **not** repeat. Bulk
autocorrelation peaks vary per file (86/120 for Anderstorp.Vcr, 20/86 for
Brno.Vcr, 166/40 for Monza.Vcr), and the summary counts divide the remaining
payload with non-integer, file-dependent quotients (22–90 bytes). `fcn.00527700`
writes another variable-length record type (u32 + u8-prefixed string) for a
list at `edi+0x6d0`, but those records were not found in the sampled payloads
either. No per-frame/per-object state decoder is claimed — this is a negative
with structural observations for the next attempt.

## Post-object replay summary (2026-11-30)

Immediately after the participant records, eight of nine GTR2 replays have a
13-byte summary: u8 marker 0, two u32 counts with `count_a < count_b`, and an
f32 duration in seconds (8.97 s for Brno.Vcr up to 284.17 s for Imola.Vcr).
Dubai International.Vcr is the exception (marker 2, implausible counts).
The duration for Anderstorp.Vcr (16.550 s) closely matches that replay's
participant window end (16.594 s), supporting the duration reading. Count
semantics remain unclaimed. Added `parse_replay_summary()` with a full-tier
test.

## Object-record trailing fields (2026-11-30)

The EXE reader `fcn.005268e0` copies the record's u32 fields at `+0xc4` and
`+0xc8` verbatim into the in-memory object without interpreting them, so their
meaning must come from consumers. Across all 36 participant records in the 13
local replays: the second u32 is the classic f32 "unset" sentinel
`0xF49DC5AE` (-1e32) in 31 records and zero in 4 (the GTL files), i.e.
35/36 are sentinel-or-zero. The first u32, read as f32, is finite and
non-negative, usually constant across a replay's participants (8/13 files)
but sometimes differs (e.g. 2355.2 vs 2348.2 in Brno.Vcr). Disassembling `fcn.005269c0` (called from replay update paths) resolved the
semantics: it compares both fields against the global f32 at `0x69B810`,
which is exactly `-1e32`, then compares each bound against a supplied time.
The pair is therefore an **activity window** `[start, end]` for the object,
with `-1e32` meaning unbounded. All five records with a finite end satisfy
start <= end (e.g. Anderstorp.Vcr `[0.027, 16.594]` and Safety Marshal
`[0, unbounded]`). `parse_object_records()` now exposes `window_start` and
`window_end` (None for unbounded). Full-tier test updated.

## Object-record parser validated on real replays (2026-11-30)

Implemented `simbin_events_tool.parse_object_records()` from the disassembled
layout. It walks chains of variable-length records from a scanning start and
recovers coherent participant lists in all 13 local replays: GTR2 files yield
2–6 records whose first two strings are entries like `Sim 10 Original` /
`Jean-Philippe Belloc` and a final `Safety Marshal`; GTL files yield a single
`Shovas` entry. Across the nine GTR2 files every chain has ≥2 records and
seven or more contain `Safety Marshal`; shuffling each payload drops chains to
~1 chance record. This is the first code-grounded parser for replay payload
structure, though the 64-byte blocks and trailing u32s remain undecoded.
The two 64-byte blocks were decoded as fixed-size NUL-terminated strings:
block 1 is always the participant's `.CAR` filename (36/36 records across all
13 replays) and block 2 is usually a `.BMP` skin name (often empty). The first
u32 decodes to f32 ~1.531 in every GTR2 participant record; the second is
sentinel-like. `parse_object_records()` now exposes `car`, `skin`, `value` and
`trailing_u32`. Full-tier permutation-controlled test extended.

## Replay object record format from code (2026-11-30)

Disassembled the per-object serializer `fcn.005267f0` (writer) and its
counterpart `fcn.005268e0` (reader, called from the ghost reader
`fcn.0052be30`). The record layout is now clear at the code level:
- one flags byte, whose top bit is stored separately at record `+0xcc`;
- two **u8 length-prefixed strings** from record `+1` and `+0x21`;
- two 64-byte blocks at `+0x41` and `+0x81`;
- two u32 fields at `+0xc4` and `+0xc8`.

Because the strings are length-prefixed, object records are **variable-length**;
this is direct code evidence that fixed-stride frame searches were the wrong
abstraction for replay payloads. Combined with the 105 sixteen-byte object slots
in the writer, the payload is best modeled as a per-object event/state stream.
No full field semantics are claimed yet. Full-tier byte-pattern test extended.

## GTR2.exe ghost writer located statically (2026-11-30)

radare2 disassembly identified `fcn.0052a540` as the GTTF/IRSR writer: it
selects the `GTTF` magic from pointer `0x6ead90` when a game flag equals 1 and
`IRSR` from `0x6ead7c` otherwise, then writes the TRK/AIW strings with u32
lengths. At `0x52a6ca` it loops over **105** sixteen-byte object slots starting
at `edi+0x40`, serializing each object's linked list through `fcn.005267f0`.
A second list at `edi+0x75c` is counted and summarized (count, first-record
word, and last−first time span) before the frame payload is written via
`fcn.00526a30`. This is the first concrete code evidence for object-oriented,
variable-length replay serialization and explains why fixed-stride frame
searches failed. It is a structural finding only — no field layout is claimed
yet. Full-tier byte-pattern test added.

## VCR 20-byte stride: no frame fields found (2026-11-30)

Followed the 20-byte lag excess: at stride 20, every 4-byte-aligned f32 field
in bulk windows is sentinel-like (|value| up to 1e38, lag-1 autocorrelation
undefined), and no byte offset within the 20-byte cycle is constant in more
than 50% of records. Byte deltas at lag 20 are smaller than at lags 21/86
(median 26–40 vs 64–88) but not small enough for a simple delta encoding.
So the periodicity reflects gradual local similarity, not a decodable fixed
frame record with a time word. No frame serializer is claimed.

## VCR bulk data has a 20-byte lag excess (2026-11-29)

Byte-autocorrelation on a bulk window of each of the nine `.Vcr` payloads
showed lag 20 exceeds the mean of neighbouring lags 18/19/21/22 in **7/9**
files, with a median excess of **+0.16** matching bytes. Dominant bulk lags
also cluster on multiples of 20 (20/60/80/120) in several files. Together
with the raw 20-byte repeated pattern seen earlier, this suggests a small
repeating record in bulk replay data — but no monotonic time field could be
found at that stride, so the record semantics are still unknown. Full-tier
neighbour-lag-controlled test added.

## UV tiling ratios confirmed in Race07 (2026-11-29)

The `(1,2,3,4,5,6,1)` UV signature with integer column-4/6 ratios is not
GTR2-specific: a deterministic scan of the first 400 sorted `Race07Vanilla`
GMTs (JCA-decrypted) found signature meshes such as `Collisionwall.gmt`,
`Shape01.gmt` and `TRACK_2007_01.gmt` whose ratios decode cleanly, while
`road_crack*.gmt` have the same signature without the ratio rule. The rule is
therefore shared across SimBin titles but not universal within a title.
Full-tier regression test added.

## PHS cipher-header negatives (2026-11-29)

Scanned all five GTL PHS members for an ISI `crypt_info` signature at byte
offsets 0..64 (none matched any known `GAMES` signature), for the JCA magic
`0fb1ffff` and the gMb wrapper `//[[` (absent from every member), and confirmed
exactly one member lacks a PAR2 packet entirely — the opaque 13,064-byte
`PHYSICS.PHS`. gzip-like byte sequences inside the large members do not
decompress and are chance occurrences. The PHS cipher remains unidentified;
full-tier guard test added.

## f0 is not a geometry CRC (2026-11-29)

Tested CRC32 of the first vertex's 32 bytes and of the first eight vertices
against each mesh's f0 marker over 20,000+ GTR2 meshes: zero exact matches and
zero 16-bit-half matches, identical to a shuffled baseline. f0 is not a
checksum of geometry bytes.

## CAM inversion is shared across rF1/GTL/GTR2 (2026-11-29) — correction

The earlier note that CAM inversion "matters for rF1→GTR2 conversion" implied
a GTR2-specific difference. Repeating the activation-point test on rF1 and GTL
showed the **same** inversion everywhere: rF1 594/684 cameras favour negation
(median nearest waypoint 15.3 vs 304.6 without), GTL 246/274 (10.1 vs 113.9),
GTR2 336/422 (25.2 vs 110.2). So CAM positions are stored inverted relative to
AIW across the whole local gMotor corpus, and no negation should be introduced
by an rF1→GTR2 converter. Full-tier cross-generation test added.

## CAM activation points confirm the inversion at point level (2026-11-29)

Follow-up on the track-mean result: for 422 cameras across matched GTR2
`.cam`/`.AIW` pairs, the nearest AIW waypoint to the camera's
`ActivationLocation` is a median **25.2** world units away after negating the
camera coordinate, versus **110.2** without negation — a 4.4× improvement.
Negation wins for **336/422 (80%)** cameras, against a ~50% random sign-flip
baseline (20 seeded trials). So the GTR2 CAM/AIW inversion holds per point,
not merely in aggregate. Orientation-field semantics were not tested here.
Full-tier regression test added.

## CAM positions invert AIW world coordinates (2026-11-29)

Verified the guitarmaen CAM/AIW note empirically on 30 GTR2 tracks with
matched `.cam`/`.AIW` file pairs. Using per-track mean positions, camera x and
waypoint x have opposite signs in **27/30 (90%)** tracks versus **53.5%** for
a distribution-preserving shuffle of waypoint means (Pearson r **−0.842**).
The y and z axes show the same inversion (opposite signs 20/30 each, r −0.990
and −0.750), though their weaker magnitude leaves larger offsets. The relation
is therefore a coordinate-frame inversion, not an exact per-point negation —
cameras and waypoints are sampled differently. This matters for rF1→GTR2
track conversion, where CAM positions must be transformed consistently with
AIW. Full-tier permutation-controlled regression test added.

## Template-free GMT container verified (2026-11-29)

All converters currently require a real GTR2 GMT as a structural template.
A minimal new-layout container was synthesized from scratch: zeroed 0x18..0x16C
header region, new magic at 0x08, mesh table at 0x16C, one mesh record with
flag `0x20004011`, a 3-vertex block, a single-block UV block and a 3-index list,
plus an empty material tail. `gmt_format.parse_gmt()` reads it correctly,
`validate_materials.check_gmt()` returns no warnings, and a `relayout_gmt()`
round-trip preserves vertex and UV bytes. Added
`gmt_format.build_synthetic_gmt()` and a full-tier test. Caveat: no materials
or textures are present, so this is a structural fallback/test fixture, not a
render-ready replacement for a real template.

## GTTF 20-byte tail is a track-level finish point (2026-11-30)

Every GTTF payload ends with exactly 20 bytes after the frame grid. Decoding
them as five f32s showed the first two floats are nearly identical for ghosts
recorded on the same track (10 tracks with ≥2 ghosts, median within-track
distance **0.594** world units) but far apart across tracks (median **178.3**
for 1,000 random pairs). They sit close to, but are not identical to, the last
frame's y/z (median offsets 0.007 / 0.124), consistent with a fixed
start/finish-line coordinate. Tail floats 2/3/4 were then decoded: float 3
matches the last frame's heading (median |error| 0.0004 rad vs 0.0026 shuffled),
float 4 matches the last frame's +16 (~0.0003), and float 2 tracks the last
frame's `slot48_low` (|r| 0.993 vs 0.24 shuffled). These are near-copies, not
bit-exact, so the tail is a summary of final car state. Full-tier
permutation-controlled test added.

## Frame-time editor and f32 precision (2026-11-30)

Added `shift_frame_times()` to modify every grid frame's +20 time word while
preserving positions, controls and tail. On sampled ghosts, a +64 s shift
produced per-frame differences accurate to 7.6e-6 s — the expected f32
rounding at session-time magnitudes (values up to ~650 s), not a decoder
error. This confirms the time words are independent f32 fields and can be
edited without disturbing other frame data. Full-tier test added.

## Tiling ratios are weakly enriched in material records (2026-11-30)

Since ratios are material-associated, tested whether each ratio is stored in
the corresponding material record: a mesh's `(k1,k2)` f32 bytes occur in its
material raw bytes in 31.4% of 500 sampled cases, versus 16.0% when the ratios
are replaced by random values drawn from the *same* ratio distribution
(10 seeded trials). This is a real but modest enrichment, not a fixed field:
the ratios were not consistently found at any particular material offset
(e.g. f32 at raw+140 matched only 6% of the time). Recorded as a partial lead;
no material decoder promoted. Full-tier test added.

## GTL replays use IRSR v1.01 (2026-11-30)

The four shipped `GTLSteam/ReplayData/*.Vcr` files use the same gzip/gMb +
IRSR container as GTR2 replays but carry version **1.01** instead of **1.05**.
All four parse with the existing reader (TRK/AIW names, driver, session
seconds) and rewrap byte-identically with `compress_simbin()`. No frame-grid
detection was attempted for them. Full-tier test added.

## GTTF session-field editor (2026-11-30)

With containers reproducible, added `session_field_offset()` and
`set_session_seconds()` to `simbin_events_tool.py`. On all 29 ghosts the
session f32 was located at payload offset 93; editing it changed at most the
four bytes of that float, left every other payload byte unchanged, and the
edited payload rewrapped into a valid container. This is the first verified
payload-level mutation, demonstrating a path toward a ghost writer without
reconstructing frame fields from scratch. Full-tier test added.

## SimBin gzip containers are byte-identically reproducible (2026-11-30)

Compared shipped `.GTT`/`.Vcr` gzip bytes against Python's deterministic
`gzip.GzipFile` output: only header bytes 8/9 differ (XFL/OS `00 02 ff` vs
shipped `00 0b`); the compressed stream and CRC/size trailer are identical.
`gzip_simbin_tool.compress_simbin()` patches those two bytes and reproduces
all 29 ghosts and all 9 replays byte-for-byte. This removes the container
barrier for a future ghost writer (payload semantics are largely decoded).
Full-tier regression test added.

## GTTF path f3 vs AIW attributes and curvature (2026-11-30)

A systematic scan of path f3 against all decoded AIW waypoint attributes
(galpha, widths, dwidths, path fields, perp components, groove_lat,
score_distance) found only chance-level associations (max |r| 0.046).
Curvature computed from consecutive AIW waypoints is a better match: across
27 ghosts median |r| is **0.142** versus **0.068** for shuffled controls,
with 14/27 files above 2× baseline. This complements the earlier path-record
curvature result (0.060 vs 0.019). f3 is curvature-related, but no
brake/throttle semantics are claimed. Full-tier permutation-controlled test
added.

## GTTF path f4 tracks AIW galpha (2026-11-30)

Mapped pre-frame path records to the nearest AIW waypoint of the same track
(within 3 world units) and correlated record field f4 with waypoint attributes.
Across 27 ghosts, |correlation| with `galpha` has median **0.276** versus
**0.085** for distribution-preserving shuffles, with 16/27 files above 3×
baseline. f3 showed only weak path0/path1 associations and other attributes
(width/dwidth/perp) were at chance. This is a genuine AIW↔ghost link —
distinct from the earlier negative about frame slot +36 not being an AIW
surface attribute — but no pedal/surface semantics are claimed. Full-tier
permutation-controlled regression test added.

## GTTF frame time field definitively validated (2026-11-30)

The 29 ghost filenames encode lap times such as `1_23_404` (83.404 s). Frame
field `+20` is an absolute session time with an arbitrary starting offset
(first frame 18–560 s across files), but `last_time − first_time` matches the
filename lap time with median absolute error **0.0023 s**, maximum **0.034 s**,
and all 29 files within 0.05 s. Shuffling the lap-time pairings raises the
median error to **23.59 s**. This settles the time field's units and scale:
it is seconds, and the ghost's lap duration is a span, not the final value.
Full-tier permutation-controlled regression test added.

## f0 bytes do not index material stages (2026-11-29)

Tested whether f0's two bytes are small indices into the mesh's material stage
list or material count. Over 26,125 meshes, the high byte was below the stage
count in 3,935 cases versus **3,937** for a distribution-preserving shuffle of
stage counts — exactly chance. The high byte was below the material count
slightly more often (5,310 vs 4,859), consistent with the already-known mesh-0
distinctness rather than an index relation. No decoder promoted; full-tier
guard test added.

## GTR2 UV streams carry integer tiling ratios (2026-11-29)

A seeded, stratified sample of streams with the `(1,2,3,4,5,6,1)` column
signature showed that columns 2/4/6 are position-derived (median max
|correlation| with world coordinates 0.617 vs 0.200 for shuffles) while
columns 1/3/5/7 are constants or binary flags. In 915/1,980 such meshes,
column 4 and column 6 are **constant multiples** of column 2 across every
vertex, with small per-mesh integer ratios (most often ×5/×8, then ×20/×24 and
×8/×10). A distribution-preserving shuffle of column 2 broke the relation in
0/500 cases. Added `gmt_format.uv_tiling_factors()` and a full-tier test. The
ratios look like texture-tiling factors, but no engine semantics are claimed.

## Mesh flag bit 0x20 selects the UV layout (2026-11-29)

Tabulating `rec[1]` flags against UV block structure over 40,327 GTR2 meshes
found a perfect structural rule: flag bit `0x20` is set if and only if the
mesh uses the two-stream layout (`rec[6] < rec[7] < rec[8]`), with **zero**
exceptions. `0x4011`/`0x20004011`/`0x4015` variants are single-block;
`0x4035`/`0x20004035`/`0x20006035` are two-stream. All 308 converted outputs
in a 100-per-family batch used the single-block form with the bit clear, so
converter flags are consistent with their UV blocks. Full-tier test added.

## GTL meshes are already new-layout (2026-11-29)

Sampled 2,529 GMT members from GTL `.gtl` archives: every one carried the new
GTR2/GTL magic at offset 0x08 and none the old magic at 0x1D4. This confirms
that GTL→GTR2 conversion does not require mesh relayout — only the TRK/GDB/
archive conventions handled by `gtl_to_gtr2.py`. Full-tier test added.

Note: the fresh full-suite run on an older HEAD exceeded the 60-minute shell
timeout and was terminated without a result; it is not cited as verification.

## f0 high byte vs material index: mesh-0 artefact (2026-11-29)

A byte-level test found the f0 high byte equals the mesh's material index in
**13.3%** of 26,125 meshes versus **4.2%** for a distribution-preserving
shuffle — apparently a material link. Splitting by mesh ordinal showed the
association is almost entirely mesh 0: 44.9% of mesh-0 markers have high byte 0
and material index 0, while later meshes match at only 0.5–2.1%. No material
index mapping exists; the corpus-wide signal is just the already-known
mesh-0 distinctness. Full-tier guard test added.

## f0 marker semantics do not transfer to Volvo/Race07 (2026-11-29)

Attempted to cross-validate the f0 byte-pair rule on JCA-decrypted Volvo and
Race07 GMTs. It did not hold (Volvo 5.5% consecutive even pairs, Race07 28%,
versus 60% in GTR2). Inspection showed the reason: the first u32 at rec[4] in
those games is a float-shaped value (e.g. `0xBE49F597`), not the small
per-mesh marker seen in GTR2 (343/343 sampled GTR2 meshes had <100,000 there).
`gmt_format.mesh_marker()` and all f0 findings are therefore scoped to the
GTR2/GTL layout only; sibling games use a different base-vertex layout.

## UV layout confirmed across sibling SimBin games (2026-11-29)

Decrypted JCA-encrypted GMTs from Volvo and Race07 with `jca_crypt.py`
(Volvo key for both) and parsed them with `gmt_format`. In 300 sampled files
per game, all 300 exposed a `vc*32` UV block at the expected record offset,
and 257 (Volvo) / 264 (Race07) had one of the two dominant GTR2 signatures
`(1,2,0,0,0,0,0)` or `(1,2,1,2,1,2,1)`. A per-record shuffle of the eight
floors (preserving each vertex's value multiset) reduced the match to 0/60,
confirming the signatures are structural. This independently validates the
UV layout used by the converters. Full-tier test added.

## VRL UV transfer completed (2026-11-29)

The gap recorded below was closed: `vrl_to_gmt.prepare_geometry_with_uvs()`
expands each shared vertex into one vertex per corner, so every corner keeps
its own UV, and re-quads the triangle list in the expanded index space.
`vrl_to_gmt()` writes those UVs into the GTR2 UV block and `verify_gmt()`
now checks them with `verify_gmt_uvs()`. 25/25 sampled conversions round-trip
UVs byte-exactly, while shuffled UVs fail in >90% of meshes. Full-tier
distribution-preserving regression test added.

## VRL UV transfer remains a gap (2026-11-29)

VRL files expose a per-corner `coords` array verified as UV-like by
`vrl_uv_quad_score()` (1,046 files, mean 0.753 vs 0.271 shuffled). However
those coordinates are indexed per corner, not per vertex: in 300 sampled
VRL files only 36 have `len(coords) == vertex_count`, and **none** has an
identity index buffer. Transferring them therefore requires splitting shared
vertices at UV seams and rebasing every triangle index, which would also
invalidate the current `verify_gmt_geometry()` checks. Left as an explicit
gap rather than shipping a speculative mapping.

## GTR1 UV fields identified and transferred (2026-11-29)

Previously `gtr1_to_gmt` deliberately dropped GTR1 UVs as unconfirmed.
Inspecting 12-float GTR1 vertex records showed fields 8 and 11 are exactly
zero in **20,017/20,017** sampled vertices, while fields 9/10 hold UV-like
values (91.7% / 82.6% within [-2, 2], the rest tiled world-space coordinates;
e.g. AMBULANCE00 `(0.0306, -0.6735)`, ARMCO1 `(3.0, -97.77)`). Added
`uvs_from_gtr1()` and extended `vrl_to_gmt.build_gmt()` with an optional UV
block written in the dominant real-GTR2 layout (u at +4, v at +8, no count
lead). 30/30 sampled GTR1 conversions reproduce source UVs byte-exactly and
the batch `gtr1` family now emits UV streams (e.g. 328 vertices -> 10,496
bytes). Full-tier regression test added. VRL UV transfer was completed in a later step (see above).

## GTR2 stream3 column 0 vs f0: sparsity artefact (2026-11-29)

A per-vertex correlation between stream3's first f32 column and the base
vertex f0 reported a suspicious median |r| = **1.000** (vs 0.008 shuffled).
Inspection showed both fields are nonzero **only at vertex 0** in essentially
every mesh (stream3 col 0: 1,701/1,731; f0: all sampled meshes), so the
correlation is entirely a two-point sparsity artefact. Across meshes, the
vertex-0 values themselves are essentially unrelated (|r| 0.047 vs 0.006
permuted). Recorded as a negative methodology lesson: check sparsity before
trusting a per-vertex correlation. Full-tier regression test added.

## GTR2 two-stream meshes duplicate one UV pair (2026-11-29)

Compared stream2 and stream3 on 1,731 two-stream GTR2 meshes. Stream3's
columns 3..7 are exactly zero in **all** meshes, and its columns 1/2 agree
with stream2's on a per-vertex basis in **1,662 (96%)** meshes. Median
agreement is 1.0 versus 0.023 when stream3 rows are shuffled within each mesh
(a distribution-preserving baseline). Stream3's remaining column 0 is a
distinct per-vertex value but shows no world-position relationship (median
max |correlation| 0.135, none above 0.9). Interpretation: the two streams
carry one UV-like pair, largely duplicated — not two independent UV sets.
Added `gmt_format.stream_cross_agreement()` and a full-tier test.

## GTR2 UV block layouts and converter misalignment FIXED (2026-11-29)

Cross-checking converted files against real GTR2 exposed two related problems:
1. `parse_gmt()` only exposed a stream when `rec[7] > rec[6]`, missing the
   dominant layout (~86%): a single `vc*32` block at `rec[6]` ending at the
   index offset. The parser now exposes both layouts.
2. `old_to_new_semantic()` wrote a 4-byte count lead before the UV block and
   put UVs at `+8/+12`, whereas real GTR2 single-block UVs are at `+4/+8`
   with no lead (verified on GOALPOST: `[0, 3.998, -0.002, 0, ...]`). This
   made converted files structurally invalid for the engine's UV reader and
   broke offline UV equality. Removed the lead, moved UVs to `+4/+8`, and set
   the gtr2 schema `uv_sub_off` to 0 in `gmt_semantic.py` and
   `validate_conversion.py`.

After the fix, converted UV blocks are exactly `vc*32` bytes with the dominant
real signature `(1,2,0,0,0,0,0)`, and 5/5 validator tests plus the quick suite
pass. Full-tier regression test added.

## GTR2 stream column signature (2026-11-29)

Extending the stream-pattern study: a column-signature analysis of 2,601
GTR2 meshes shows the final f32 column repeats the second in **2,594**
(99.73%). The dominant signature `(1,2,1,2,1,2,1)` (747/1,601) is the
three-value pattern; other recurring signatures are `(1,2,3,4,5,6,1)` (542)
and `(1,2,3,4,3,4,1)` (139). Seven TRACKnn meshes are the only cases where
column 7 does not equal column 1. Added `gmt_format.stream_column_signature()`
and a full-tier regression test; no UV semantics claimed.

## GTR2 extra vertex streams: located, not decoded (2026-11-29)

Investigated where GTR2 GMTs keep UV-like data. Meshes whose 108-byte record
has `rec[6] < rec[7] < rec[8]` carry two extra 32-byte-per-vertex streams in
addition to the 32-byte base vertices (confirmed on ROADPITADDON, BRIDGE1,
FENCE*, GRDR* etc. in Anderstorp). Each extra record is 8 f32s. A strong
structural pattern holds in **750/1605 (46.7%)** meshes: every record is
`[U, S, V, S, V, S, V, S]`, i.e. columns 1/3/5/7 are equal and columns 2/4/6
are equal — only three distinct values per vertex. A column-wise shuffle that
preserves each column's distribution drops the pattern rate to 0%.

On ROADPITADDON specifically, column 2 is a planar world-x projection
(correlation 1.0) and columns 4/6 are exactly ×10 and ×15 copies with tiling
factors 10/15 in columns 3/5. This does **not** generalise: only 39/447 sampled
meshes have any stream column correlating >0.9 with world position. So these
streams are a credible UV/scale carrier, but their semantics are still
unassigned — added `gmt_format.decode_stream_records()` plus a full-tier
permutation-controlled test, no UV correctness claim.

## f0 is a consecutive byte pair, not a hash (2026-11-29)

A byte-level decomposition of 30,000 GTR2/GTL f0 markers found that in 69.6%
both u16 halves are byte-sized (bytes 1 and 3 zero), so the payload lives in
byte 0 and byte 2. The classic "near-equal halves" invariant resolves to a
**consecutive-integer** relation: `hi - lo = +1` in 37.8% of all markers, and
restricted to even low bytes `hi == lo + 1` in **60.3%** vs **0.8%** for a
distribution-preserving shuffle of the same high bytes (odd low bytes most
often pair with `hi = lo - 3`). This replaces the vague "near-equal halves"
description with a concrete structural rule and rules out hash-like encodings.
Added `gmt_format.f0_byte_pair()` and a full-tier permutation-controlled test.

## Debug-artifact sweep across ISIMotor installs (2026-11-29)

Checked all `../` game installs for leftover development/debug material:
- no `.pdb`, linker `.map`, `.idb`, `.ilk` or COFF symbol tables in game EXEs;
- `GTR2.exe`, `GTR2Dedicated.exe`, `Race_Steam.exe` and `Volvo.exe` embed RSDS
  CodeView references with build paths (GTR2: `…\copperhead\…\GTR2.pdb`,
  GUID `a274677040fef54fbbdf2a81da5bcd3d`, age 16) but the PDBs are not shipped;
- `GTR2.exe` exports only five C++ symbols (`Game::Init`, `PlayerFile::Create`,
  etc.) and its RTTI names are UI classes; no ghost/telemetry data structures;
- the numerous `.map` files in F1 2000/F1CS 2000 are **audio** maps, not linker maps.

So no usable debug symbol source was found locally. Full-tier regression test added.

## GTTF +36 exponent tracks path demand (2026-11-29)

Slot +36's value is a heavily quantized lattice (base ±34 with `4^k` steps).
Taking `k = log2(|value|/34)/2` reveals a strong relationship to path `f4`:
median correlation **0.274** across 29 ghosts vs **0.016** for shuffled levels,
and the sign is positive in **all 29** files. The *raw* +36 value had shown no
correlation with speed/steering/curvature; the information is in its exponent,
which likely encodes a magnitude/demand scale. Exact units remain unknown.
Full-tier permutation-controlled regression test added.

## GTR2Dedicated.exe ghost serializer search (2026-11-29)

`GTR2Dedicated.exe` contains `GTTF` at RVA `0x6996f8` with a pointer table at
`0x6e8d90` and the same validator/fixup functions as `GTR2.exe` (`0x526dc0` /
`0x52a300`). A scan of the ghost-code range for `push 0x3f` near a vtable read
call found **zero** sites, matching the `GTR2.exe` result. No frame serializer
is recoverable statically from either build. Full-tier regression test added.

## GTTF path control complementarity is frame-level only (2026-11-29)

Re-tested f3/f4 on the 24-byte source path records rather than the mapped
frames: median `f3+f4` is **0.847** (not 1.0), median correlation **−0.136**
vs **0.009** permuted, and `f3 == 0` in 68% of records. So the near-perfect
frame-level complementarity is introduced by the frame/record mapping (or by
frame-side interpolation), not present verbatim in the path stream. This
qualifies the earlier brake/throttle-share interpretation; no pedal semantics
are claimed. Full-tier regression test added.

## GTTF path controls are complementary (2026-11-29)

Across all 29 ghosts, path `f3` and `f4` are strongly anti-correlated: median Pearson **−0.59** vs **−0.001** for distribution-preserving shuffles. `f3 == 0` in a median 77.4% of frames, and the median of `f3 + f4` is exactly **1.0**. This strongly suggests two complementary normalized shares (e.g. brake/throttle), but the earlier acceleration negatives prevent claiming literal pedal positions. Full-tier regression test added.

## GTTF byte +31 tracks engine speed (2026-11-29)

A multi-field permutation-controlled matrix showed the varying byte at +31
has its strongest association with `engine_speed` (frame +32): median |r|
**0.263** vs **0.021** for shuffles across 29 ghosts, with a mostly negative
sign (20/29). Because +32 has known gear-band clamps, the test was repeated
after dropping the outer 2% of engine values; the signal survives at **0.198**
vs **0.022** (22/29 files above 3× baseline), so it is not a saturation
artefact. Path y (0.164) and f4 (0.126) are weaker companions. A follow-up
test of the "monotonic code" hypothesis (rank correlation between the 93
observed byte values and their median engine speeds) gave only 0.311 vs 0.096
permuted, 16/29 files above 3× — both byte clusters (0x12–0x1a and 0x6b–0x70)
occur at similar engine speeds, so the byte is not a deterministic RPM code.
The low-24-bit partner `0x002000` stays constant, confirming a structured
bitfield whose encoding remains unexplained. Two further negatives: a 6-band
gear clustering of engine speed explains only 2.8% of the byte's variance
(0.3% shuffled), and it has no usable correlation with engine acceleration,
heading rate, speed change or speed squared (all |r| <= 0.026 vs ~0.015
permuted). Full-tier test added.

## GTTF frame marker prefix constant (2026-11-28)

Across all 29 ghosts and 44,631 frames, bytes `+24..+30` are exactly
`01 00 00 34 00 20 00` (one distinct value per position). Only byte `+31`
varies. This makes the 7-byte prefix a reliable frame-grid validator, and
explains why earlier byte-statistics work treated `+31` separately. Full-tier
regression test added.

## GTTF byte +31 tracks path elevation (2026-11-28)

The `+28` u32 has constant low bits `0x00200000`; its high byte (frame offset `+31`) was previously called a "car-independent exponent artifact". A matrix against path-record fields shows it tracks the path's world y coordinate: median |correlation| **0.164** vs **0.020** permuted across 29 ghosts, 23/29 above 3× baseline; it also tracks path f4 (0.123 vs 0.017). So byte +31 carries real track-state information, not just a packing exponent. Full-tier regression test added.

## GTTF path f4 vs curvature (2026-11-28)

Complementary to f3: path `f4` has median |correlation| with racing-line curvature **0.072** vs **0.020** permuted across 29 ghosts, and the signed correlation is positive in 23/29 files (median +0.045). This is a reproducible association but does not support a simple "throttle decreases in corners" reading; curvature, gear and engine band are confounded on this reference line. Full-tier regression test added.

## GTTF path f3 vs curvature (2026-11-28)

Using curvature computed from the 24-byte path records' own x/z points, path `f3` shows a mild but reproducible association: median |r| **0.060** vs **0.019** permuted across 29 ghosts, with 20/29 files above 2× baseline. Curvature is higher where `f3 > 0.9` (median 0.265 vs 0.216 overall). This is consistent with a brake-like channel but does not establish pedal semantics. Full-tier regression test added.

## GTTF slot +48 vs path f3 without clamps (2026-11-28)

Re-tested slot +48's packed halves against path-control fields after removing frames where `+16` saturates (the source of the earlier spurious +8/+16 coupling):
- low i16 half vs path f3: median |r| **0.101** vs **0.022** permuted across 29 ghosts, 17/29 files above 3× baseline;
- high i16 half vs path f4: 0.062 vs 0.024 — weak.

So +48's low half has a genuine, though modest, steering/path-f3 association independent of saturation. Full-tier regression test added.

## GTTF frame slots vs path fields matrix (2026-11-28)

A permutation-controlled matrix across 15 frame slots and 6 path-record fields confirmed the direct mappings and revealed one new relation:
- frame +0 ↔ path y (r≈1.000), +4 ↔ path z (r≈1.000), +12 ↔ path heading (r≈0.96) — all with permuted baselines ≈0.02;
- frame +20 (timestamp) ↔ path x (field 5): median |r| **0.568** vs **0.017** permuted — x is the longitudinal progress coordinate used by playback;
- frame +32 ↔ path f4 (engine-related) r≈0.51; no other slot/field pair stands out.

Full-tier regression test added for the time/x relation.

## GTTF heading comes from the path records (2026-11-28)

Directly comparing each ghost frame's `+12` heading with the heading field of its matched 24-byte path record gives median circular coherence **0.992** across all 29 ghosts vs **0.024** for permuted path headings. This is the strongest heading result so far and shows the frame's heading is copied from / derived directly from the reference path record, not independently reconstructed from frame-to-frame motion. Full-tier permutation-controlled regression test added.

## GTTF path record count ratio (2026-11-28)

Across all 29 ghosts, the number of 63-byte frames divided by the number of 24-byte pre-frame path records is bounded: median **2.44**, range **1.93–3.49** (10th–90th percentile 2.08–3.05). This is a useful structural validator for path-grid detection, not a semantic decoding. Full-tier regression test added.

## GTTF path records: heading validates the x field (2026-11-28)

The 24-byte racing-line record's third float is a heading following the same convention as ghost `+12`: **`heading = atan2(dx, dz)`** using its own x (field 5) and z (field 1). Median circular coherence across 15 ghosts is **0.973** vs **0.086** permuted; 13/15 files prefer this sign/axis convention outright. This independently confirms that field 5 is world x and removes the earlier ambiguity about the missing coordinate. Full-tier regression test added.

## GTTF path records f3/f4: control-like channels (2026-11-28)

The 24-byte racing-line records' 4th and 5th floats are normalized [0,1] channels with many exact 0.0/1.0 values. `read_frames()` now exposes them as `path_f3` / `path_f4` using the same monotone path mapping as x. Across all 29 ghosts (permutation baselines in parentheses):

- `path_f4` vs engine `+32`: median |r| **0.502** (0.020 permuted) — ~25×;
- `path_f3` vs steering `+8`: median |r| **0.097** (0.015 permuted) — ~6×;
- neither channel tracks longitudinal acceleration from reconstructed speed (|r| < 0.01).

These are likely driver/target inputs on the reference racing line rather than the ghost's own controls; exact semantics (throttle/brake/gear) are **not** claimed. Full-tier permutation-controlled regression test added.

## GTTF missing x RECONSTRUCTED from pre-frame path records (2026-11-28)

**Breakthrough.** The 63-byte frame records store only y/z (and steering), but the **24-byte records immediately preceding the frame grid** contain a path with six f32 fields: `(y, z, heading, f3, f4, x)`. The 6th float is the missing world x. `find_preframe_records()` and `reconstruct_frame_x()` map frames onto this path in chronological order (monotone index search, small look-back window) and add `frame["x"]` / `frame["world_position"]`.

Evidence across all 29 GTR2 ghosts:
- nearest-record y/z distance median **0.73 m**;
- reconstructed world speed median **30.0 m/s** (per-file range 16.1–49.9 m/s), versus **~0.1 m/s** when x was absent;
- reconstructed x span agrees with AIW x span within 0.6–1.4× (median) across matched tracks;
- the records' 3rd float is a heading in `[-π, π]` coherent with the (y,z) path tangent (best circular coherence 0.652), confirming they are a racing-line path, not padding.

This resolves the long-standing "position transform" blocker: earlier failures came from treating the 63-byte triple as world XYZ. Full-tier regression test added.

## GTTF header fields recovered from GTR2.exe (2026-11-27)

Static analysis of the unpacked `GTR2.exe` (`.text` at RVA `0x401000`) located the `GTTF`/`IRSR` pointer table at RVA `0x6ead90`, the validator `fcn.00527000` (version constants 1.0/1.02/1.03/1.04/1.05) and the reader `fcn.0052be30` / writer `fcn.0052a540`. The reader's field order confirms that the five bytes after the TRK/AIW filenames are `u8, u8, f32, u8, u32` — now exposed as `simbin_events_tool.EventFile.flags_a/flags_b/session_seconds/flags_c/flags_u`.

Across all 42 local event files (29 GTTF + 13 IRSR) the float takes only **36000 / 43200 / 46800**, exactly 10/12/13 hours in seconds — consistent with a session time limit (strong inference, not runtime-confirmed). The GTTF `+8` steering relationship and the rest of the frame field work remain separate. Full-tier regression test added.

## GTR2 UV extra-block negative (2026-11-28)

Sampled GTR2 meshes (n>100) expose **no** 16-byte extra vertex block (`has_extra_vertex_block` false for all); UV-like data in old-layout GSC meshes therefore cannot be validated against a parsed GTR2 UV representation. The GSC→GTR2 converter preserves the old UV region verbatim but no correctness claim is made. Full-tier regression test added.

## GTR2 mesh-0 f0 vs member size (2026-11-28)

Mesh-0 f0 half-sum also grows weakly with the GMT member's byte length: Pearson r **0.159** vs **0.009** for distribution-preserving permuted sizes (n=8,000). Like the mesh-count relation, this suggests a file-level/scene-level component in mesh 0's identifier. Full-tier regression test added.

## GTR2 mesh-0 f0 vs mesh count (2026-11-28)

Mesh-0's f0 half-sum grows weakly but significantly with the number of meshes in the GMT: Pearson r ≈ **0.13–0.14** vs **0.009** for distribution-preserving permuted counts (n≈6,000). This is consistent with mesh 0 carrying a file-level/scene-level identifier related to mesh population. Full-tier regression test added.

## GTR2 f0: mesh 0 is structurally distinct (2026-11-28)

For the first mesh in each GMT, f0's halves are much larger and further apart:
- mesh 0: median halves **542 / 678**, median `|high-low|` **314** (n=5,496);
- later meshes: median halves **63 / 63**, median delta **1** (n=14,509).

The median delta difference (313) vs 0.1 under a distribution-preserving permutation baseline makes this a strong validator. It explains the earlier "index 0 threshold" result: mesh 0 carries a different kind of identifier than subsequent meshes. Full-tier regression test added.

## Clarification: f0 "material index" is the mesh ordinal (2026-11-28)

In 14,998 of 15,003 sampled meshes (99.97%), `GmtMeshRecord.material_index` equals the mesh's ordinal within the GMT. Therefore the f0 half-delta / half-sum / sign invariants described below are relationships to the **mesh's position in the GMT mesh list**, not to an independent material identifier. The wording "material index" in earlier notes should be read as "mesh ordinal (= material index in practice)". Full-tier regression test added.

## Correction: f0 half vs material index was a baseline artifact (2026-11-28)

A probe appeared to show a half of f0 equal to the local material index far above chance (2.4% vs 0.01%). That baseline shuffled **uniform** indices, while real indices are heavily skewed toward 0 and small values. Re-running with a distribution-preserving shuffle gives **278 observed vs 239 expected** matches — at chance. No relationship; no test was retained.

## Correction: GTTF +8/+16 "steering coupling" is a clamp artifact (2026-11-28)

The earlier reported median |correlation| 0.585 between frame `+8` and `+16` was **driven by frames where +16 saturates at ±1.0**. Recomputing per file:
- all frames: median |r| **0.675**;
- excluding `|+16| > 0.99`: median |r| **0.146** (≈4.6× lower).

Spearman rank correlation is also low (median 0.145), confirming there is no strong monotone relationship. The earlier sign-vs-heading-trend observation is likewise driven by the saturation pattern. The new regression test asserts the drop after removing clamped frames. The `+48`-low ↔ `+8` and path-control ↔ `+8` associations (which use `+8` directly, not clamped `+16`) are unaffected.

## GTTF slots +48/+52/+56/+60: car-independence negative (2026-11-26)

Across all 31 GTT files, every one of these slots reaches sentinel-like u32 maxima (>4.0e9 in **31/31** files for each slot; medians 4.295e9 / 4.295e9 / 4.295e8 / 4.291e9). Ferrari F550 and BMW M3 show no distinguishing ceiling or range. Slot +52 has small clusters near `0x00000000` and `0x00800000` (sign-bit artifact) in both cars, together covering a median 16.7% of frames (range 5.3–30.6%) — far too little to be a bounded physical signal. The earlier per-byte smoothness and throttle/brake/acceleration negatives for these slots stand; no car-calibrated semantics promoted. Regression test added (`test_gttf_slots48_52_56_60_no_car_ceiling`).

## GTTF slot +44: car-independence negative (2026-11-26)

Across all 31 GTT files, slot +44 has **no car-specific ceiling** (every file's raw u32 exceeds 4.2B; F550 and BMW M3 both span ~1.4e7..4.29e9). The byte44==byte46 structure is shared: per-file equality fraction median 0.83 (range 0.752–0.901), dominant byte pairs 224–238 for both cars. The earlier packed-half/acceleration/heading-rate negatives therefore stand; this slot is not a bounded kinematic or car-calibrated field. Regression test added (`test_gttf_slot44_no_car_ceiling`); no semantic promoted.

## GTTF slot +7: car-independent exponent artifact (2026-11-26)

Across all 31 GTT files, the varying byte +31 of the `00 20 00 XX` u32 at +28 has mode **64 in 28 files** and 65 in the other 3, per-file medians 63–66 (overall median 64), and 93 distinct values for the Ferrari F550 vs 59 for the BMW M3 — i.e. no car-specific invariant separates the two cars (both clusters centre on the same 0x40/0x41 exponent byte). This corroborates the earlier conclusion that slot +7 is a fixed-low-byte integer/float exponent artifact rather than a car-dependent physical signal; no semantic promoted. `test_gttf_slot7_byte31_exponent_artifact` locks the distribution bounds.

## GTTF slot +40: counter/state negative (2026-11-26)

Across all 31 GTT files the raw u32 at +40 is neither a monotonic counter nor a stable two-state flag: monotonic fraction median 0.555 (range 0.503–0.586), |correlation with frame time| median 0.025 (max 0.119), and the two exponent clusters (raw >2³⁰ vs lower) flip in a median 26.6% of consecutive frames (range 0.4–29.6%). The hi fraction varies by file (0.475–0.997), so it is not a car-invariant state either. The earlier quantized-float kinematics negatives for this slot stand; `simbin_events_tool.frame_s40_word()` and a regression test lock in these bounds. No semantic promoted.

## GTR2 vertex f0: raw-record hashes negative (2026-11-27)

Tested CRC32 / CRC32-high / Adler32 / FNV-1a / MD5-first-2 over the **raw** material record and all stage record bytes (20,005 meshes). Halfword matches were 0 / 0 / 6 / 0 / 3 versus permutation baselines 0.6 / 1 / 7.8 / 0.6 / 1.6 — all at chance. With the name-hash, count, offset and stage-type negatives, f0 is not derivable from any GMT-local field tested; it remains an external identifier. Full-tier regression test added.

## GTR2 vertex f0: set-hash encodings negative (2026-11-27)

Tested order-independent hash constructions from normalized material/stage name sets on 20,000 meshes: CRC32 / Adler32 / MD5-first-2 of the sorted, `'|'`-joined set plus XOR and sum of per-name CRC16 halves. Matches to f0 halfwords were 3 / 2 / 0 / 3 / 4 respectively — chance level (permutation baselines 2.4 / 0 / 0.2 / 2 / 2). So the material-name grouping found above is not produced by a simple set hash; f0 likely encodes an external ID unrelated to a derivable string hash. Full-tier regression test added.

## GTR2 f0 is not archive-scoped (2026-11-28)

Adding the source archive stem to the normalized material/stage name set lowers f0 agreement from 28.7% to **16.2%** of 7,481 multi-member groups (permuted baseline 0.1%). So f0 is not a hash of "archive + material name"; it is more consistent with an identifier assigned outside the GMT files. Full-tier regression test added.

## GTR2 shader lookup helpers are not f0 consumers (2026-11-28)

Disassembled `fcn.005e54e0` and `fcn.005e55e0`, called from the mesh fixup `fcn.005e9ab0` with stage names such as `L0DIFFUSET0`. Both take a **small stage-type enum (1/2/3 or 0x63)** selecting one of three arrays at object offsets `0x110`/`0x21c`/`0x328`, plus a name string; neither takes or derives from the per-vertex f0 marker. Corpus check: f0 spans **4,364 distinct values** in 20,005 vertices, with only 3.1% equal to one of the four enum values — so f0 is not a shader/material registry index of this kind. Full-tier regression test added.

## GTR2 f0 is not a shader-registry index (2026-11-28)

Code-first check around `fcn.005e9ab0` and the shipped shader members:
- GTR2/GTL/BMW installs contain only **94 distinct `.psh`/`.vsh` names** (57/37 per game), far fewer than f0's 16-bit half range (>1,000 distinct halves, max ≫ 10× the registry size).
- CRC32/CRC32-high/FNV/sum of individual stage and material names, including ordered stage records, match f0 halves only at permutation chance.
- `fcn.005e54e0`/`fcn.005e55e0` select only a 1/2/3/99 stage-type enum, not an f0-derived ID.

So the paired near-equal halves are not indices or simple hashes of shipped shaders; they most plausibly originate from an external authoring/material identifier. Full-tier regression test added.

## GTR2 f0 half-sum invariant (2026-11-28)

The mean of f0's two 16-bit halves also decreases with the local material index: Pearson r = **−0.264** (n≈12,000) vs **0.006** for distribution-preserving permuted indices. This complements the half-delta and sign invariants and confirms that both components of the pair, not just their difference, depend on the material slot. Full-tier regression test added.

## GTR2 f0 paired-ID sign invariant (2026-11-28)

The sign of `high - low` is also structured:
- within cross-corpus material families, the sign is identical in **53.4%** of 2,376 multi-member groups vs **18.4%** under a distribution-preserving permutation baseline;
- material-index-0 meshes skew **negative** (26.2% positive) while index>0 meshes skew positive (58.6%), difference **−0.325** vs 0.007 permuted.

Together with the near-equality and delta-threshold results, f0's two halves behave like a pair of related authoring IDs whose ordering depends on the material slot. Exact source remains unknown. Full-tier permutation-controlled regression test added.

## GTR2 f0 half-delta: material-index-0 threshold (2026-11-28)

The correlation above is dominated by a sharp threshold: in multi-material meshes, `|high-low| <= 1` occurs in only **13.8%** of material-index-0 meshes but **61.5%** of index>0 meshes (difference −0.477 vs 0.009 under distribution-preserving permutation). Median delta is 747 for index 0 versus 1 for higher indices. So f0's paired IDs are much closer together when the mesh uses a later material slot. Full-tier regression test added.

## GTR2 f0 half-delta tracks material index (2026-11-28)

Within multi-material meshes, `|high-low|` of f0 decreases as the mesh's local material index increases: Pearson r = **−0.2125** (n=15,001) vs **0.004** for distribution-preserving permuted indices. It also tracks vertex count weakly (r≈0.10) and inversely tracks material count (r≈−0.12). No semantic claim is made — the paired IDs diverge more for early material slots — but this is a verified structural relationship usable as a validator. Full-tier regression test added.

## GTR2 f0 halves are individually family-stable (2026-11-28)

Across 3,153 cross-corpus groups sharing an identical normalized material/stage name set (37,814 records):
- low half identical within a family: **16.3%** (permuted 0.2%);
- high half identical within a family: **17.3%** (permuted 0.5%);
- both halves identical: 16.2%.

So the two near-equal 16-bit components are separately stable per material family — consistent with a *pair of related authoring IDs* (e.g. paired shader/material slots) rather than one value being derived from the other at load time. Full-tier permutation-controlled regression test added.

## GTR2 f0 packs two nearly-equal 16-bit identifiers (2026-11-28)

Across 30,000 mesh markers, the low and high u16 halves of f0 are nearly equal:
- `|high-low| <= 0`: 1.8%; `<=1`: **50.2%**; `<=2`: 58.3%; `<=4`: 74.8%; `<=8`: 77.6%.
- median `|high-low|` = 1; permutation baseline for `<=1` is 1.4% vs 49.2% observed (~35×).
- Typical values are pairs like 0x8a4/0x8a5, 0x9d7/0x9d4, 0x751/0x753.

This strongly suggests f0 is **two closely related 16-bit identifiers** (e.g. paired material/shader or vertex/pixel shader IDs) rather than one arbitrary number. It is consistent with the material-name and raw-record associations, but no simple hash of a single name reproduces the halves. Full-tier permutation-controlled regression test added.

## GTR2 vertex f0: code trace and material-record association (2026-11-28)

Traced the GTR2.exe GMT loader (`fcn.005d68d0`, located via the "Error reading mesh from GMT file" string) and its mesh/shader fixup (`fcn.005e9ab0`, "Could not find shader %s for mesh %s"). The loader relocates mesh records and looks up stage shaders by name (`L0DIFFUSET0`, `L0NOLIGHTINGT0`, …), but no code path that assigns the per-vertex f0 marker was identified — the marker appears to be preserved from the source file rather than computed on load.

Quantified association instead:
- meshes with **identical normalized material/stage name sets** share an f0 marker in **28.7%** of 6,036 multi-member groups, vs **0.1%** permuted;
- conditioning on **identical raw material+stage records**, P(f0 equal) = **0.347**; when raw records differ, P(f0 equal) = **0.036** — a **~10×** association.

So f0 is strongly tied to material identity but not derivable from the tested hashes; a file-specific/external component remains. Two full-tier regression tests added.

## RaceGMT column 4: executable float constants — negative (2026-11-28)

Of 259 distinct column-4 f32 values sampled from 60 RaceGMT meshes, **none**
appears as a 4-byte float constant in `Race_Steam.exe` or
`RaceDedicatedServer_Steam.exe`. This rejects a simple literal/table lookup
encoding; the field is likely computed or indexed indirectly.

## RaceGMT column 4: UV equality and executable string xref — negative (2026-11-28)

- No column-4 value equals or lies within 0.01 of any `(u,v)` coordinate of
  the triangle's three vertices (48 records, 0 matches).
- The `RaceGMT` string in `Race_Steam.exe` (file offset 0x3BD7E8, VA 0x7BD7E8)
  has one xref at `0x6D9E48`, inside a generic 8-byte section-name parser that
  calls `0x6DD2A0`; no triangle-record consumer was reachable from it, and no
  literal `0x20004051` submesh constant exists in the executable.

## GMT f0 vs material texture channel — negative (2026-11-28)

Tested whether the first stage's texture-channel index (from the validated
264-byte stage grid) predicts f0's low byte. Across 11,522 mesh/channel pairs
from 25 GTR2 archives, the seven observed channel values explain only
**R² = 0.002** of low-byte variance. No direct material-channel encoding.

## GMT f0 as executable constant — negative (2026-11-28)

Tested whether a mesh's f0 word appears as a u32 constant in `GTR2.exe`
(a table-index or literal-ID hypothesis). Of 500 sampled markers from 30 GTR2
archives, 52 appear as constants — but all are trivial values (1, 3, 4, 5, 6,
202, `0xFFFFFFFF`, `0x3F800000`) that occur thousands of times for unrelated
reasons. No meaningful f0-specific constant was found; this does not support
an executable-table index encoding.

## GTR2 vertex f0: material-name group signal (2026-11-27)

A permutation-controlled test on 74,547 mesh records from GTR2/GTL/BMW found that meshes sharing an f0 marker are **~60× more likely** to share a *rare* normalized material/stage-name hash (8.06% of cross-family same-marker pairs vs 0.13% permuted; exact hash-set agreement 7.58% vs 0.09%). However, no simple hash of a single name reproduces the marker halfwords (CRC32/CRC32-high/Adler/FNV/djb2/MD5/sum all at or below permutation baseline). So f0 groups meshes by material/stage identity — consistent with an external material identifier — but the exact encoding is still unknown. Full-tier regression test added (20k-row sample).

## GTR2 vertex f0: counts/bbox identifiers negative (2026-11-27)

Across 8,003 markers from GTR2/GTL meshes, neither halfword matches material count, stage count, per-axis bounding-box spans (×1/10/100) or bounding-box diagonal (×1/10/100) more than chance: **1,019** observed matches vs **1,057** mean permuted matches (range 1,020–1,110; average 12.8 candidate values per marker). With the earlier material-offset/name-hash/stage-type negatives, no GMT-internal field explains f0; its cross-corpus family invariance points to an external identifier. Full-tier regression test added.

## GTR2 vertex f0: stage-type "matches" are a small-integer artifact (2026-11-27)

A naive check of 3,006 markers found 478 halfword matches against stage types / `tail_u32_64` / `tail_u32_65`, which looked significant versus a uniform-16-bit chance estimate (1.1). The correct null accounts for the fact that both f0 halves and stage types are small integers (stage type sets average 2.5 values): a permutation test that shuffles stage-type sets between meshes gives **434** matches versus **440** observed — no signal. Combined with the earlier material-offset/name-hash negatives, no stage-derived interpretation of f0 is supported. Full-tier regression test added.

## GTR2 vertex f0: material-derived hypotheses negated (2026-11-26)

Across 3,006 markers from 25 GTR2/GTL mesh archives, neither halfword matches: absolute material record offset, offset relative to the object list, stage-string offset (`+152`), CRC32 of the material name, byte-sum of the material name, or the name's first u16 — 2/3,006 chance matches total (0.07%) and 0 for the offset/stage/CRC variants. Combined with the cross-corpus/LOD-family invariance, f0 behaves like an abstract identifier of the source material/mesh setup, but not any direct offset, string hash or index derivable from the GMT itself. Full-tier regression test added; encoding unresolved.

## GTR2 vertex f0: cross-corpus invariant (2026-11-26)

Comparing 703 identically named mesh families present in two or three of GTR2Steam / GTLSteam / BMWM3Challenge (23,816 mesh members scanned), **298/703 (42.4%)** have byte-identical ordered f0 marker lists across corpora, vs **1.1%** under randomized family grouping. Examples: `ads`, `fuelrigrr`, `moon`, `night` are identical in all details; `ambulance` differs only in mesh-0's marker (`0x0` vs `0xbcf4007c`) while the remaining three mesh markers match exactly. Thus f0 markers are largely determined by mesh family/material setup and survive preservation across games; mesh-0's marker can still be file-specific. Full-tier regression test added (63 s); the halfword encoding itself remains unresolved.

## GTR2 vertex f0: LOD-family consistency (2026-11-26)

New invariant from a 500-file GTR2/GTL mesh sweep: among LOD/number-variant groups whose members each have ≥2 submeshes, **11/37 (29.7%)** share an *identical ordered f0 marker list* (e.g. `AMBULANCE00/01/N01.GMT` all carry `0, 0xa0009e, 0x8a008d, 0xae00af`), versus a 0% baseline under randomized grouping. Thus f0 encodes something tied to the mesh family/material setup rather than per-file or per-LOD state — a refinement of the earlier "per-mesh marker" finding. Exact halfword matches to `material_index` remain below 25% of markers in the same sweep, so the specific encoding is still unresolved. Full-tier regression test added.

## SCE embedded bounds vs GTR2 targets (2026-11-27)

Cross-checked `SCE_EMBEDDED_NUMERIC_BOUNDS` against the GTR2 target validators: SCE `.hdv` shares 19 keys with `HDC_NUMERIC_BOUNDS` but only **3** have source ranges inside the target (16 incompatible: e.g. `bumptravel` −0.085..0.026 vs −0.12..−0.02, `pressuresetting` 1..50 vs 30..65, `braketorque` 0..4800 vs 1017..4000). SCE `.tbc` shares 15 keys with `TYR_NUMERIC_BOUNDS` with only **4** compatible (11 incompatible: `radius` 0.125..0.365 vs 0.249..0.355, `damper` 360..1100 vs 1000..3850, `step` 0.0033..0.05 vs constant 0.009). This extends the earlier Marcas negative: a GSC-era → GTR2 adapter needs explicit rescaling or target templates for both families. Full-tier regression test added.

## GTTF heading vs AIW pointer-chain tangents (2026-11-27)

Using pointer-chain `ptrs[1]` tangents in the mapped (y,z) plane across 27 GTR2 ghosts, the best-of-four-convention circular coherence with `+12` heading has median **0.404** versus **~0.05** under permutation of tangents — an 8× above-chance alignment. Unlike the DSI-line test (median best coherence 0.318), this shows the ghost heading does follow the AIW racing-line direction, but the convention (`±`, axis order) varies per track, so no universal sign/axis rule is promoted. Full-tier permutation-controlled regression test added.

## GTTF heading vs DSI tangents in y/z plane (2026-11-27) — negative

After establishing that ghost `+0` = AIW y and `+1` = AIW z, recomputed DSI instructor-line tangents in the same (y,z) plane and compared them with ghost `+12` heading across 27 matched tracks. Even allowing four orientation conventions (`±atan2(dy,dz)`, `±atan2(dz,dy)`), the **best per-file circular coherence is only 0.318 median**, with no single convention dominant. So `+12` does not encode the DSI tangent direction despite sharing two coordinate axes; its earlier AIW-direction negative is confirmed in the correct frame. Full-tier regression test added.

## GTTF steering vs DSI curvature (2026-11-27)

Matched 27 ghosts to their track's DSI lap-instructor line by y/z and compared `+16` with signed curvature of the DSI polyline in the x/z plane. Median correlation is **−0.171** (median |r| **0.241**; 17/27 files above |0.2|; 20/27 negative). This is a modest but consistent curvature relationship, weaker than the +8/+16 link (0.585) because the DSI line is a different racing line and matching uses a ±2–3 m z/y window. It supports +16 being steering/curvature-related but does not establish exact units or sign; full-tier regression test added.

## GTTF steering-sign convention (2026-11-27)

The ± sign of the `+8`/`+16` relation is not random across the 29 F550 ghosts: files with positive correlation have a median net unwrapped `+12` heading trend of **7.9 rad**, negative-correlation files **4.74 rad**, and the per-file correlation coefficient versus heading trend is **0.583**. AIW waypoint file order/signed area does **not** explain the split (sign agreement 12/27, correlation 0.109). So the steering sign is tied to the recorded heading evolution (likely different ghost/recording configurations), but the exact convention remains unknown. Full-tier regression test added.

## GTTF +16 steering-rate hypothesis (2026-11-27) — negative

Tested whether `+16` is a steering-rate signal: its per-frame derivative (divided by frame dt) has **median |correlation| 0.011** with the steering-related `+8` field and **0.054** with the `+12` heading rate across all 31 ghosts (max |r| 0.061 / 0.102). There is no rate-like relationship to either quantity, so `+16` is not a steering rate under these conventions. Its earlier moderate curvature correlation and +8 coupling remain structural observations; exact semantics still unresolved. Full-tier regression test added.

## GTTF +16 vs setup pedal ranges (2026-11-27) — negative

The requested comparison against throttle/brake pedal ranges cannot be made: the F550 and M3 `.hdc` setups contain only `DownshiftBlipThrottle=0.50` plus mechanical brake settings (`BrakePressureRange`, `RearBrakeRange`, etc.); the `.car` files store only 3-D pedal *positions*, not 0..1 pedal envelopes. There is no setup-derived range to validate against. Independently, `+16` takes negative values in **31/31** ghosts (minimum down to −0.211 rad), so it cannot be a plain unsigned throttle/brake pedal signal despite its sparse 1.0 spikes. Full-tier regression test added; pedal semantics remain unsupported.

## GTTF +16 extrema vs .hdc steer lock (2026-11-27) — negative

Both `BMS550.hdc` (F550) and `BMW_M3.hdc` declare `SteerLockRange=(5.0,0.5,37)`, `SteerLockSetting=20` → 15° (0.262 rad). If +16 were a front-wheel steer angle, per-ghost extrema should respect that bound. They do not: **31/31** files exceed 0.262 rad and **27/31** hit exactly **1.0** at least once (median per-file maximum = 1.0). Globally the field is near zero (median 0.005 rad, 99th percentile 0.131) with sparse 1.0 spikes, so it is not a raw steer angle bounded by setup lock — likely a rate/clamped control signal. Full-tier regression test added; exact semantics unresolved.

## GTTF +8 vs steering +16 (2026-11-27)

**Superseded (see clamp-artifact correction above).** After detrending both fields on ghost z (+1) and a z-increment speed proxy, frame `+8` and the decoded steering-like field `+16` had a **median |correlation| of 0.585** across 29 GTR2 ghosts (24/29 above 0.3). The sign is not universal (17 positive, 12 negative), likely reflecting track/record orientation or a sign convention. So `+8` is a steering/lateral-control-related quantity rather than random padding or a world coordinate. Exact units and sign convention remain unresolved; full-tier regression test added.

## GTTF missing x: DSI-centerline reconstruction negative (2026-11-27)

Attempted to reconstruct the missing x from ghost `+8` using the Anderstorp DSI lap instructor line as a centerline: matched 773/860 ghost frames to DSI points by y/z, then correlated `+8` with the DSI x at those points (and with z). `+8` spans only −0.03..1.53 m while DSI x spans −346..339 m; correlation with x is **−0.049**, with z **0.03**, and the partial correlation after detrending on z is **−0.053**. No scale/offset model can recover x from this field. The lateral-offset hypothesis for `+8` is therefore unconfirmed (and if lateral, its scale would have to be unrelated to world x). Full-tier regression test added; x reconstruction remains blocked without a format spec or runtime capture.

## GTTF axes +0/+1 map to AIW y/z (2026-11-27)

A matched-track comparison of the 27 GTR2 ghosts with their AIW waypoint files found that ghost `+0` reproduces AIW **elevation (y)** endpoint ranges with median total error **0.4 m** (27/27 tracks within 10 m), and ghost `+1` reproduces AIW **z** endpoint ranges with median total error **6.6 m** (21/27 within 10 m). This is a strong partial coordinate map: the frame stores world y and z directly at scale 1, while AIW x (spans hundreds of metres) is **absent** from the 63-byte record — no byte-aligned or unaligned float field with a matching 1,000 m span exists. The small `+8` value (~1.6 m span) does not correlate with AIW x (r≈−0.05), so it is not a compressed x. Full-tier regression test added; the missing x reconstruction remains blocked (likely a lane/lateral-offset convention resolved by the game from the AIW path).

## GTTF frame +8: lateral-offset candidate, not elevation/progress (2026-11-26)

Tested the third position float at +8 against DSI/AIW track geometry. Across 29 GTR2 ghosts its per-file span is tightly bounded (median 1.66 m, range 0.13–2.71 m), whereas matching AIW waypoint elevation spans vary 0.3–73 m and do not correlate (0/29 within 0.5 m). It is not lap progress (monotonic fraction median 0.494) and not a scaled AIW x coordinate (correlation ≈−0.05 when matching frames to waypoints by z). It is moderately smooth (median lag-1 autocorrelation 0.506), consistent with a bounded lateral-offset-like quantity, but DSI instructor lines cannot confirm this while the ghost coordinate transform is unresolved. Full-tier regression test added; lateral offset remains a hypothesis, not a decoded semantic.

## GTTF position transform search (2026-11-26) — negative

Fitted candidate transforms of the ghost `+0/+4/+8` triples to the corresponding AIW track waypoints (6 axis permutations × scales 0.01–100 × centroid-based and grid-searched translations) on the Anderstorp F550 ghost. Best median nearest-waypoint distance was **10.3 m** (scale 0.5, perm `(1,0,2)`, translation offset −20/−20 m) — not a convincing fit to a ~10–15 m wide track, and no transform recovered the AIW coordinate ranges. Across all 31 ghost files, each position triple has one axis spanning <2.71 m and one spanning >307 m (medians 1.64 m / 623 m); the AIW waypoint spans in the same track are x≈685 m, y≈2 m, z≈395 m. The small axis matches AIW elevation and the large one matches longitudinal extent, but the third AIW axis is absent from the ghost triple: these are **track-local** coordinates (elevation / lateral / longitudinal-like), not world XYZ. No valid world transform was found; AIW-based heading/kinematic alignment remains blocked. Full-tier span regression test added.

## GTTF wheel-speed hypothesis blocked by position scale (2026-11-26)

Attempted to test slot +32 against wheel angular velocity from `.grb`/`.hdc` gear ratios and `.tyr` radius. The prerequisite failed: speed derived from consecutive frame positions at +0/+4/+8 is implausibly low in **all 31 GTT files** (median of per-file medians 0.53 m/s; every file <2 m/s, while a 45 s lap would require tens of m/s). In the Anderstorp file the three position axes span only 1.95 / 392.8 / 1.56 m over 45.3 s, so the +0/+4/+8 floats are not a conventional world-space metre triple at 20 Hz. Consequently `+32 / speed` has no meaningful gear-ratio bands (only 1 frame above 5 m/s in that file). This also explains the earlier failures to align ghost headings with AIW world waypoints. Full-tier regression test added; wheel-speed and any other position-derived kinematic hypothesis are **blocked** pending a correct position transform/scale, not negated as field semantics.

## GTTF +12 heading vs AIW waypoint directions (2026-11-26) — negative

Cross-checked the recorded `+12` heading against the nearest AIW waypoint's next-pointer direction in all 29 GTR2 ghost files (3,606 samples, every 10th frame). Under the tested horizontal conventions (`atan2(dx,dz)` and its sign/swapped variants) there is **no coherent relation**: circular concentration R=0.026 (uniform ≈0), median absolute angular error 1.606 rad (chance ≈1.571), and no consistent constant offset. A direct comparison with frame-to-frame position deltas is likewise poor (best median ~1.24 rad). This **corrects** the earlier single-sample "cross-validated" claim: it was a coincidence, not a general rule. Full-tier regression test added; `+12` remains a heading-like angle but its frame/axis convention is not resolved.

## GTTF slot +28 vs AIW progress (2026-11-27) — negative

Using the mapped y/z frame, matched each ghost frame to its nearest AIW waypoint and compared the u32 at +28 (`00 20 00 XX`) with both waypoint file order and pointer-chain rank/lap distance. Median |correlation| is 0.035 (file order), 0.08 (chain rank) and 0.08 (cumulative lap distance) across 15 F550 ghosts; no file exceeds 0.2. The field's constant `0x2000` low bits and slowly varying high byte are a packing artifact, not lap progress or waypoint identity. Full-tier regression test added.

## GTTF +32 vs peak-power RPM (2026-11-27) — negative

Tested whether the car-specific +32 ceilings mark `.eng` peak-power RPM instead of rev limits. From the torque tables, peak power is at **6500 rpm** (F550 `550_Std_V12.eng`) and **8250 rpm** (BMW `BMW_M3.eng`); peak torque at 5000 / 3750 rpm. Raw ceilings divided by peak-power RPM are **903.7** vs **768.1** — a 15% car-dependent discrepancy (and peak-torque ratios differ far more). So no common engine-table RPM band explains the ceiling under any single scale; the +32 signal remains engine-speed-like with unknown car-dependent normalization. Full-tier regression test added.

## GTTF +32 scale vs `.eng` rev limits (2026-11-26) — negative

Checked the /1024 RPM interpretation against the cars' physics configs. `550_Std_V12.eng` (Ferrari F550) has `RevLimitRange=(7200,100,7)`, `RevLimitSetting=2` → **7400 rpm**; `BMW_M3.eng` (BMW M3 Challenge) has `RevLimitRange=(8500,0,0)` → **8500 rpm**. The GTTF ceilings are 5,873,841 raw for F550 and 6,336,964–6,345,107 for BMW M3, giving raw/rev-limit factors **793.8 vs 745.5** — an 6.5% systematic difference between cars. Therefore the naive `/1024 = rpm` scale is **negated** as a direct RPM reading. The car-specific ceiling and shift-like drops still support an engine-speed-like signal, but its scale/normalization is car-dependent and unknown. Full-tier regression test added.

## GTTF slot +36: exact quantized-float shape (2026-11-26)

Across all 47,239 frames in 31 GTT files, slot +36's u32 has its low 16 bits zero in 46,529 frames (**98.5%**) and the mantissa's high 7 bits take only two values, **8 or 12** (`0x08`/`0x0C`). The float can therefore only be zero or ±(17/8 or 35/16)·4ᵏ — an exact quantization lattice, not a free measurement. By car: the Ferrari F550 files use mantissas 8/12 with exponents centred at 134; the two BMW M3 files use the same mantissas with exponents centred at 162 (a car-specific scale shift). `simbin_events_tool.is_quantized_s36()` detects this and a regression test checks ≥98% of frames. Earlier negatives still hold: no meaningful correlation with speed, acceleration, heading rate, steering or the +32 engine-speed word (|r|≤0.27 across files). No semantic promoted — this is a structural characterization of a car-scaled quantized field.

## GTTF slot +32: engine-speed hypothesis (2026-11-26)

**New positive structural finding** (refines earlier "unbounded 24-bit integer" negatives): across all 31 local `.GTT` files with frame grids, the 24-bit value at `+32` (byte `+35` is always 0) has a **car-specific hard ceiling**: 21/29 Ferrari F550 files peak at exactly **5,873,841** (≈5736 when divided by 1024), while both BMW M3 files peak at 6.19–6.20M (≈6190). The remaining F550 files peak 5.66–5.81M. The signal is very smooth (median lag-1 autocorrelation 0.994) and shows abrupt downward jumps of 200k–900k (~200–900 rpm at /1024) consistent with gear shifts, including at 30–70 m/s. Correlation with speed is mildly negative (median −0.14, consistent with upshifts), and with speed-derived acceleration ≈0 (gear changes dominate).

`simbin_events_tool.frame_rpm()` now exposes the raw word and a `/1024` reading; `read_frames()` includes `engine_speed`/`rpm`. **Status:** car-specific ceiling + shift-like drops are verified; the engine-speed interpretation and exact scale are strongly supported but not confirmed against runtime telemetry, so this is labelled a hypothesis rather than a decoded semantic. Regression test: 31-file ceiling bounds + ≥5 F550 files at the exact ceiling + ≥3 files with ≥10 shift-like drops. This does not rehabilitate the earlier throttle/brake/timestamp/lap-distance negatives for this slot.

## GTTF byte +31 event/smoothed-speed hypotheses (2026-11-24)

Tested whether the varying byte +31 marks discrete track events: it changes between consecutive frames in **47.3%** of 44,573 transitions (far too frequent for pit/lap markers), and speed near changes (median 22.3) is just the naturally higher speed where quantization steps toggle. A bounded search over lags 0-20 and EMA smoothing alphas 0.1-0.9 found best speed correlation only r=0.34 (lag 20, alpha 0.1), with most files below 0.25. Byte +31 is therefore neither a rare event flag nor a smoothed speed signal; its quantized magnitude semantics remain unresolved.

## IRSR replay frame grids (2026-11-25)

Cross-corpus check: `simbin_events_tool.find_frame_grid()` detects the 63-byte frame grid in 4/4 GTL IRSR replays but in **0/6 Superleague, 0/5 RF1Vanilla and 0/9 GTR2 IRSR replays** (metadata parses in all). A generic scan of a Superleague replay for monotonic f32 timestamps at strides 16-128 and phases 0-127 found no sequence of >=20 frames. Only GTL IRSR (and GTTF `.gtt`) replays expose the documented frame grid; other IRSR variants remain metadata-only.

## TR2009 `.hdv` opaque variant (2026-11-25)

`../SimuladorTopRace2009/GameData/Vehicles/TRV6_2009/trv6_09.hdv` (12,746 B) has a valid `//[[gMb1.002f (c)2007]]` 44-byte header followed by a 12,701-byte high-entropy payload (`7b 4a 9b 6c...`). Exhausted: ISI-crypt forced enctypes 0/1 at skips 0/4/12/16, all JCA keys, zlib/gzip at offsets 0/44/45 — no printable text or valid layout. The corpus test now skips this one file; no speculative decoder added.

Follow-up: `gMb1.002f` is not TR2009-specific — it is a **shared SimBin encrypted-config family**: 19 files across `../TC2000` (`.hdv/.pm/.tbc/.ini`), `../SimuladorTopRace2009` (`.hdv/.pm/.tbc/.ini`) and `../SuperleagueFormula2009` (`.hdv/.tbc/.ini/.pm`), 18 with high-entropy payloads and one IRSR replay that merely mentions the tag. The header's second bracket field is 12 bytes (`e7 22 20 20 4a 1c 2e ...`; Superleague `e7 22 20 20 2b de 21 ...`) and is **not** an ISI signature (all 16-byte-window signatures unknown; 12 bytes is too short). Fresh negatives: raw ISI crypt with header-derived seeds × enctypes 0/1 × skips 0/4/8/16/32 peaks at 0.390 printability vs 0.396 baseline; raw Blowfish across all JCA versions/keys peaks at 0.390; zlib/raw-deflate/bz2/lzma all fail. XORing the encrypted `doublewishbone.pm` against the plaintext 5,969-byte counterpart at every offset 0..1,999 gives a maximum zero-run of 2 (0.6% zero bytes) — no shared keystream. Header-field-derived repeating XOR keys give 0.40–0.42 printability. `media_tool.gmb_encrypted_config()` now identifies the family structurally (full-tier test: 19 found, 18 encrypted), but no decoder is promoted.

Fresh pre-decompression sweep (all 18 encrypted payloads): every single-byte XOR mask 0..255 and every repeating keystream derived from the 12-byte header field was tested against zlib, raw-deflate, gzip, bz2 and lzma decompression. Exactly 18 magic-prefilter candidates appeared — all LZMA-alone headers beginning `5d` produced by XOR mask 0x70 against a literal `'-'` first byte shared by many payloads — and **all 18 failed** `LZMAError`. No valid decompressed stream was produced by any mask/keystream/algorithm combination; no decoder promoted.

## GTTF +24/+28/+44 packed-integer hypotheses (2026-11-25)

Using ccgepmonitor's `mLapDist`/`mPathLateral` semantics as a guide: slot +24 is the constant marker `01 00 00 34` in 29/29 files (no data); slot +28 begins `00 20 00 XX` (fixed low 16 bits `0x2000`) in all files, and its varying byte +31 shows no correlation with cumulative distance (median r=-0.014) or frame delta-time (-0.010). Slot +44 holds near-1e38 floats (±1.6e38 range) — not bounded lateral metres. A packed-half interpretation was also excluded: bytes +44 and +46 are equal in 83% of frames (clustered 227-233), and float16 decoding of either 16-bit half yields unbounded values (−3.95..3.95 and −64448..64704) with no correlation to longitudinal acceleration (median r=0.001) or heading rate (0.005) and no file confined to 0..1/[-1,1]. No packed-integer or bounded-range interpretation matched any runtime field; recorded as negative.

## GTTF slots 28/36/40 kinematic hypotheses (2026-11-25)

Using ccgepmonitor's documented GTR2 runtime ranges as a guide, slots +28/+36/+40 were correlated against speed and longitudinal acceleration across all 29 files: median r ≈ 0 for every combination, max |r| ≤ 0.08, no file above 0.5. These slots are not speed or acceleration signals under any simple linear or sign-flipped interpretation. A final log-quantized test (throttle/brake hypothesis: `log2(|v|)` and signed-log vs signed/positive/negative longitudinal acceleration) also failed for +28/+36/+40 — median r≈0, max |r|≤0.12, no file above 0.5. The 24-bit integer at +32 was also tested against cumulative lap distance (ccgepmonitor `mLapDist` semantics): median r=-0.05, max 0.254, no file above 0.9 — not a lap-distance field. Slot **+60 is not throttle/brake** (2026-11-25 follow-up): across all 29 files the f32/u32 readings at +60 are sentinel-like (range −2.6e38..4.3e9 as u32) with lag-1 autocorrelation ≈0 and acceleration/speed correlations ≈0 (max |r| 0.072). Per-byte, +62 is extremely smooth (lag-1 0.996, range 62–196) and +61 moderately smooth (0.935), but their acceleration correlations are −0.001/0.001 (max |r| 0.027/0.036) and speed correlations −0.112/−0.018; byte +60 is random (lag-1 −0.024, full 0–255 range). As with +44/+48/+52/+56, smoothness comes from high bytes of sentinel-like values, not a physical signal. No pedal semantic promoted.

Slots **+48, +52, +56 are not throttle/brake** (2026-11-25 follow-up): across all 29 files their f32 readings have implausible sentinel-like ranges (e.g. −3.4e38..1e−33) and median lag-1 autocorrelation 0.573 / 0.107 / −0.001 (steering control 0.523). Correlations with speed-derived acceleration are 0.005 / −0.007 / −0.008 (max |r| 0.025/0.065/0.089) and with speed 0.162 / −0.083 / 0.004. A per-byte sweep of +48..+59 finds two byte positions with high lag-1 autocorrelation (0.984 at +51, 0.926 at +49, 0.899 at +58) but **every** byte's acceleration correlation is ≈0 (max |r| 0.068); apparent smoothness comes from high/sign bytes of huge sentinel-like floats, not a slowly varying physical signal. No pedal semantic promoted.

Slot **+44 is not throttle/brake** (2026-11-25 follow-up): across all 29 files the f32 at +44 has lag-1 autocorrelation 0.005 (steering control 0.523) and implausible range ±1.5e38; correlation with acceleration 0.001 (max |r| 0.065) and speed 0.005. The u32 reading has lag-1 0.679, driven by bytes +44/+46 (lag-1 0.996/0.995, narrow ranges 198–239 and 206–239) while bytes +45/+47 are less smooth (0.440/0.679); every byte's correlation with acceleration and speed is ≈0 (max |r| 0.044). This extends the earlier packed-half/heading-rate negatives for this slot.

Slot **+32 is not throttle/brake** (2026-11-25 follow-up): across all 29 files the u32 at +32 is very smooth (median lag-1 autocorrelation 0.992, steering control 0.523) but unbounded (2.3M–5.9M) and uncorrelated with acceleration (median r=0.002, max |r| 0.026) or speed (−0.029). Byte decomposition: +32 lag-1 0.871, +33 −0.013, +34 0.991, +35 constant 0; all byte correlations with acceleration/speed are ≈0. It is also **not a timestamp**: correlation with the decoded +20 time field is −0.024 (0/29 files above 0.9), monotonic fraction only 0.682, median delta −/+14,336 unrelated to frame dt (r=−0.010). This complements the earlier lap-distance negative for this slot.

Slot **+36 is not throttle/brake** (2026-11-25 follow-up): across all 29 files the f32 at +36 has median lag-1 autocorrelation 0.18 and range −143,360..557,056 (not a bounded 0..1 or small discrete pedal signal); its correlation with speed-derived acceleration is 0.001 (max |r| 0.061) and with speed 0.000. Per-byte decomposition: byte +36 lag-1 0.000, +37 0.354, +38 0.937, +39 0.413 (steering control 0.523), with median correlations to acceleration −0.016/−0.009/−0.008/−0.002 and to speed 0.000/−0.008/−0.034/−0.005. Sign-magnitude decoding of each byte leaves those correlations unchanged in magnitude (max |r| to acceleration 0.201 for byte +36, all others ≤0.055). This complements the earlier steering negative for this slot.

Slot **+7 is not throttle/brake** (2026-11-25 follow-up): across all 29 files its byte has median lag-1 autocorrelation **0.995** (min 0.992), smoother than the decoded steering control (0.523) — so smoothness alone is not evidence of throttle. It takes only 20 values in two clusters (63–68 and 191–196), and correlation with speed-derived acceleration is 0.005 (max |r| 0.036), with |acceleration| 0.031. Sign-magnitude decoding (`-(v & 0x7f)` for the high-bit cluster, signed range ±67) still gives no correlation with acceleration (median −0.005), positive-only acceleration (−0.018), negative-only acceleration (0.021), speed (0.036) or steering (−0.031); only 1/29 files reaches |r|>0.6 on speed. No pedal semantic promoted.

Slot **+9 is not throttle**: across all 29 `.GTT` files its byte takes all 256 values with near-uniform counts (~200 per value), has median lag-1 autocorrelation **0.002** (max 0.029) — i.e. frame-to-frame white noise, whereas the decoded +16 steering field has median lag-1 autocorrelation **0.523** (min 0.363) as a physical-signal control. Median correlation with speed-derived acceleration is 0.001 (max |r| 0.062); testing u8@8/@9, u16@8, f32@8 and u32@8 gives median |r| ≤0.006 (max 0.199). A throttle signal in ccgepmonitor's 0..1 units must vary smoothly and track acceleration, so this slot is excluded. A fresh gear-state hypothesis was also excluded: log2-magnitude levels of slot +40 take 5 dominant discrete values (0/3/5/7/9) in 29/29 files, but transitions are symmetric up/down in every speed band (e.g. 844 up vs 808 down at low speed), with no monotonic upshift-with-speed pattern — a quantization artifact, not `mGear`. Combined with earlier quadratic/quantization/exclusion results, they remain uninterpreted.

## GTTF field +16 pitch hypothesis (2026-11-25)

Tested whether the small angle f32 at frame offset +16 encodes pitch/vertical motion: correlation with position-derived vertical velocity across all 29 GTT files gave median r=0.003 (max |r|=0.298), and smoothing the vertical velocity (alpha 0.2/0.5) did not help (median ~0.002). Field +16 is not a pitch/vertical-velocity signal.

## GTTF slot +32 structural finding (2026-11-24)

The 4 bytes at +32 are **not** a meaningful f32: byte +35 is 0x00 in 860/860 sampled frames, forcing every float interpretation to 0.0. The first three bytes instead form a varying **24-bit integer** (46/128/55 distinct byte values at +32/+33/+34), with a near-constant maximum ~5,873,825–5,873,841 across files. The integer is upward-monotonic in only 68% of consecutive pairs (0.64-0.74 across 29 files) and shows no meaningful correlation with inter-frame distance (median r=-0.019), elapsed time (-0.024) or speed. Reinterpreting bytes +31..+34 as f32 yields mostly near-zero values with rare enormous outliers and no kinematic correlation (median r=-0.011). Recorded as a structural characterisation only; no semantic decoder promoted.

## GTTF slot +40 quantized-field structure (2026-11-24)

The 4-byte field at frame offset +40 is zero in 740/860 sampled frames (86%) and takes only 94 distinct f32 values, dominated by ±28.x and ±7.x. Unlike slot +36, both byte pairs vary (251 distinct at +40/+42, 312 at +42/+44), so it is a genuinely varying signal. Tested against position-derived kinematics across all 29 GTT files: correlation with unwrapped heading delta has median r=-0.002 (max 0.063), with lateral acceleration median -0.004 (max 0.103), and with longitudinal acceleration median -0.002 (max 0.037). No file exceeds |r|=0.5 for any of the three. Recorded as a negative result — no semantic decoder promoted.

## GTTF slot +36 quantized-field structure (2026-11-24)

The 4-byte field at frame offset +36 is **not** a free f32: bytes +36/+37 are `00 00` in 853/860 sampled frames (99.2%; only 3 distinct patterns, including `00 40`). All variation lives in bytes +38/+39 (54 distinct patterns). f32 interpretation yields only **82 distinct values** across 44,631 samples, dominated by ±34·4^k (34, 136, 544, 2176, 8704, 34816 and negative counterparts) plus ±8.5/±8.8 — a heavily quantized signal. A second hypothesis (v = ±38·4^k) fits only 27/44,631 and was rejected. The big-endian u16 at +38 shows only weak correlation with position-derived speed (median r=0.146, max 0.359 across 29 files; no file exceeds |r|=0.5). Recorded as a structural characterisation; no semantic decoder promoted.

## `.hdr` index table (2026-11-24)

Beyond the verified +8 block count, the 4-/8-byte tables following the 16-byte `.hdr` header do not resolve to per-sound MP3 offsets with any tested interpretation: parsing the remainder as u16/u32 (little- or big-endian) yields monotonicity 0.06-0.51 (random ≈0.5), mod-3 bias at most 0.43 vs uniform 0.33, and MP3-frame-sync hit rates that merely mirror the natural 1/3 of `.dat` block boundaries that begin with a sync. `u16@0` has 125 distinct values (not a filename index; `0002.hdr` etc. all carry 0x62) and does not correlate with the MP3 sample rate (24000 Hz mono 128 kbps across sampled files). Only the block-count field is used by `hdr_dat_mp3()`; the table semantics remain undecoded. No speculative decoder added.

Follow-up (all 1,982 pairs): a direct offset test of every u32 field position against the companion `.dat` found no offset-like field — the apparent MP3-sync hits at +12 were simply the value 0 in 1,153 files (offset 0 always has sync). Of the 829 files with a nonzero +12 value, 789 point outside the `.dat`, only 15 land on a sync byte (1.8%, chance-level), and the values are powers-of-two or category flags (`0x10000`, `0x80000`, `0x5000000`). `u32@0` is either `0xFFFF00xx` (86 files) or `(n << 16) | 0x62`-style category/index (1,896 files), not a universal magic. What *is* corpus-verified is bounding: header length >=16 and 4-byte aligned, +8 block count >0 and `*256 <= dat_size` in 1,982/1,982, exposed as `media_tool.validate_hdr_dat_pair()` with a full-tier regression test.

## `.svm` conversion gap (2026-11-25)

Systematic same-name GTL↔GTR2 comparison across 16 config extensions found `.svm` car setups are the clearest conversion gap: the rF1 versions of `Donington.svm`/`Spa.svm` carry only **6 keys** (174 B, `gMa1.000f` header) while the GTR2 versions carry **72 keys** (~2,380 B). The 6 rF1 keys are a strict subset (0 rF1-only) with identical values in 5/6 and 6/6 cases (the single difference is car-specific `finaldrivesetting` 0→1). The 66 additional GTR2 keys are car-specific setup values (brakes, camber, diff, engine maps, suspension) that cannot be derived from the rF1 setup alone — they require a same-car GTR2 template. `gtl_to_gtr2.convert_config_bytes()` does **not** handle `.svm` (only `.trk/.aud/.hdc/.tyr/.dmg/.gdb/.car/.aiw/.rcd/.ani`), so a converted tree copies the minimal rF1 setup verbatim into GTR2 — a real gap. No template-free conversion rule can be promoted; documented rather than guessed at. A template-based adapter is also not viable from local corpora: the same-name GTL/GTR2 `.svm` files belong to **different cars** (e.g. GTL `Donington.svm` is an Austin Healey 3000 / Corvette / Ferrari 275 GTB while GTR2 `Donington.svm` is a Chrysler Viper / Ferrari 550 / 575), so no same-car GTR2 template pair exists.

## GSC-encrypted GMT deep probe (2026-11-25)

Deep field-level probe of the minimally investigated `../Automobilista`, `../StockCarExtreme`, `../GameStockCar` and `../CopaPetrobrasdeMarcas` corpora: all sampled archived `.gmt` members carry the known GSC ISI signature `0x4b1dca9f960524e8` (enctype 1) and `isi_crypt.decrypt_bytes()` decrypts them successfully. In a 2,000-file sample, the 16-byte word at offset **0x1D4** is a near-magic `c8 cf d2 d8 ce d8 e6 c3 d6 de d8 be bb a8 bf 90` — the standard GMT magic except byte 13 is `a8` rather than `a6` — in 101 files. `gmt_semantic.read_gmt()` finds submeshes in 92/101 of those, versus only 9/1,899 files without the near-magic (strong statistical discriminator, not a strict rule). Files with submeshes yielded real geometry (e.g. 258 vertices / 220 faces in one sample). The remaining ~95% of decrypted GSC GMTs do not expose submeshes to the current parser; whether this is a further encryption layer, a compression variant or a distinct old layout remains unresolved. Cross-corpus contrast: a 500-file sample of `../RF1Vanilla` old-layout GMTs decodes **500/500** through `gmt_semantic.read_gmt()` (1,466,934 vertices / 715,234 faces), without any ISI decryption and without the standard magic at 0x1D4 — the parser scans for per-submesh 0x2000-magic headers rather than a file-level marker. Thus the failure on GSC-encrypted GMTs is specific to those files, not to the old-layout parser. Further discriminating probes confirmed this is a **distinct layout**, not a decryption-offset or enctype problem: both decodable and undecodable files decrypt correctly with enctype 1 (calling `isi_crypt()` directly with enctype 0/1 shows only enctype 1 yields structured data); the decodable files carry per-submesh headers with magic `0x20004035`/`0x20004015` at offsets 0x2e4/0x368, whereas a full byte-wise scan of an undecodable 114,816-byte file found **zero** occurrences of any `0x20004011/15/35` (or strip) magic. The undecodable files also fail all GTR1-style readers (`read_gtr1_object_mesh`, `read_gtr1_table`, `read_gtr1_descriptors`) and contain no zlib header in the first 4 KB. Compression-layer probe: a whole-file scan of a decrypted undecodable GSC GMT found exactly one `78 9c` and one `1f 8b` byte pair, both at random offsets producing invalid streams ("invalid distance too far" / "unknown compression method"); raw-deflate at every offset produced 83 "large" hits but all at 32-byte vertex stride with identical lengths — clearly vertex-data artifacts, not compression. The `../MAS2Extract` rF2 `GMOTOR_MAS_2.90` reference uses a salt+XOR archive header (a different container level) and does not apply to member-level GSC GMT. Unit-triple probe: a 60-file-per-corpus scan found unit-norm float triples in 25-31 "other" (non-magic) files per corpus (e.g. `AMBULANCE001.GMT` has 1,345), forming consecutive runs at a **16-byte stride** with a trailing zero 4th float — i.e. real vertex normals exist. However `gmt_semantic.read_gmt()` finds 0 submeshes in these files because the `0x200040xx` per-submesh magic headers are entirely absent. Thus the ~95% are not empty: they contain geometry indexed by a different (undecoded) container layout, not a submesh-header format. A byte-swapped/alignment probe on an opaque file (`AMBULANCE_LOD001.GMT`) found **zero** occurrences of any `0x20004011/15/35` submesh magic at any byte offset, in either little- or big-endian form. Searching the 4 KB before a 49-record 16-byte-stride unit-normal run for a u32 count equal to the run length or an offset into the run found no candidate table. No alternative decode path identified. Follow-up: the 16-byte-stride unit-normal runs are **not universal** across the undecodable files — a 50-file-per-corpus sample found runs in only 9/50 (Automobilista), 8/50 (StockCarExtreme), 10/50 (GameStockCar) and 17/50 (Copa). Examination of a longest run (49 records at 0x19cdc in `AMBULANCE001.GMT`) showed 16-byte records of 3 floats + a constant `0x8c8c8c8e` word with no accompanying count/offset table, so no vertex/face table invariant could be promoted across all four corpora. No speculative decoder added. A second ISI-crypt layer was excluded: after one decrypt pass the 16-byte signature is unrecognised by `isi_crypt.GAMES`, and forced enctype-1 re-decryption at skips 0/4/8/16 produces only garbage. The decrypted payload begins `ee 68 ee ee 20 00 00 04` (0x04000020 flags-like field) but does not carry a recognised second-layer signature. A modern-container scan of 1,200 opaque decrypted members found **zero** Zstd (`28 b5 2f fd` / skippable), LZ4 frame/legacy, or LZOP magics at any byte offset (lz4/zstandard/brotli Python modules are not installed, but magic detection does not require them). Only 7 gzip and 4 BZh occurrences appeared, all deep inside payloads (offsets 29,878–1,693,900) and every one failed decompression (`zlib.error` / `OSError`) — random byte coincidences, not embedded streams. A GTR1-style descriptor-grid probe on **1,200** opaque decrypted members across all four corpora found zero `0x11C` universal tables and zero `0x194` 64-byte descriptor grids; a relaxed scan for any plausible `(v_count, v_offset, i_count, i_offset)` pair in the first 2 KB produced only 3 coincidences (shifted overlapping windows at offset 372, not aligned to 0x194). GTR1's container layout is therefore excluded for the opaque GSC subset. A structural marker does exist: across 800 sampled opaque members the u32 at +4 is `0x04000020` (600), `0x20` (162) or `0` (20) — 782/800 (97.75%), exposed as `gmt_semantic.opaque_gsc_flags()` with a full-tier regression test. Member lengths show no fixed-record framing (size mod 16/32/48/64 nearly uniform across 27,937 cached opaque members), so no record-size-based decoder can be inferred from length alone.

## `.gdb`/`.car` universal-key survey (2026-11-24)

Generic section/key parsing of all 1,287 `.gdb` and 3,385 `.car` files found **667 / 173 distinct keys respectively but no cross-corpus universal key**. Only family-specific universals exist: `.car` GTR2-family files (165) all carry `genstring`, `pitgroup`, `number`, `driver1`, `team` (the GTR2-only key set already used by `gtl_to_gtr2`); rF1 `.gdb` (81) all carry `racelaps`. Seven zero-length `.gdb` fixtures in `../rfactortools/tests/data` are legitimately empty. `parse_gdb()`/`parse_car()`/`validate_config()` therefore perform structural validation only — no universal key rule can be promoted beyond the existing family-specific validators.

## GSC region masks: not member-metadata derived (2026-11-27)

Tested 120 masked GSC GMT members against archive metadata: uncompressed size, compressed size, flags, CRC32 low/high byte of the compressed member, Adler32 low byte and byte-sum of the first 4 KiB. Magic-key matches were 0 / 0 / 1 / 1 / 1 / 1 / 2 respectively, all at permutation baseline (e.g. flags 6 vs 6, zsize 5 vs 1.9 in a 425-member extension sample). No metadata-derived mask rule found. Full-tier regression test added.

## GSC region masks: not name-derived (2026-11-27)

Tested 120 masked GSC GMT members: the magic XOR key at 0x1D4 and the per-submesh masks do not match CRC32-low/high, Adler32, byte sum, basename length, first or last character of the archive member basename. Magic matches were 0/1/0/0/0/1/1 respectively (permutation baselines ≈0.1–1), with 10 total coincidences across 120×7 correlated candidates — chance level. Full-tier regression test added; mask derivation remains blocked.

## GSC region masks: no alignment counterpart (2026-11-27)

Tried to derive the bulk mask by XOR-aligning region-masked GSC GMTs with plain GTR2/GTL counterparts of the same object (f0 family invariants provide mesh identity). Across **25,210** plain and **29,033** GSC GMT members (22,103 / 25,002 distinct name+size pairs) there are **zero** same-name **and** same-size pairs — meshes of the same family were re-authored with different geometry lengths across games. Whole-file or per-region byte alignment is therefore impossible, and this approach cannot recover the bulk mask schedule. Full-tier regression test added; the region-mask blocker remains.

## GSC opaque GMT: per-vertex-run key negative (2026-11-26)

A fresh hypothesis tested whether the bulk mask is a per-32-byte-vertex byte, derivable from the repeated-byte runs found at 32-byte stride in `PURCHASED.GMT` (618 aligned runs). Using each run byte as the vertex mask yields 469/618 finite, bounded float triples — but their median maximum magnitude is **<0.01** (values like 0.001–0.003), i.e. near-zero padding, not mesh positions. The runs therefore identify padded records, not a vertex keystream; no bulk decode is obtained. Full-tier regression test added; the region-mask schedule remains blocked.

## GSC opaque GMT: region-mask schedule negative (2026-11-26)

Targeted search for a derivable schedule on the remaining files (no decoder promoted):

- Across 120 sampled masked GMTs, `submesh_mask - magic_mask` is zero in only 61 cases; the other 59 deltas span 20+ distinct byte values (e.g. `0xA8`, `0xF0`, `0xFF`, `0x03`, `0xFB`) with no dominant rule. Only 88/120 magic and name masks agree.
- No correlation with file length: `mask == (size & 0xFF)` in 2/120 files and `mask == (size & 0xFF) ^ 0xFF` in 1/120.
- Section checksums do not produce the masks (name `purchased` sum `0xBF` / XOR `0x6F` vs key `0x0B`; table sum `0x50` / XOR `0xA0` vs `0x0C`; submesh header sum `0x78` / XOR `0xA4` vs `0xFB`).
- Applying the three known masks of `PURCHASED.GMT` (`0x0C` header, `0x0B` names/magic, `0xFB` submesh header) yields a valid table and a `0x20004011` submesh header, but the decoded mesh has **0 faces and implausible float positions** — the bulk vertex/index region uses further masks.
- Brute-forcing one XOR key for the bulk region and ranking by plausible float count gave no distinct candidate (best 596/1024 ~ chance level).

`decode_gsc_xor_gmt()` therefore deliberately returns `None` for these files; a quick-tier regression test locks in that negative. Unblock conditions remain: a spec/tool exposing the mask schedule, or a plaintext pair covering the bulk region.

## GSC opaque GMT: single-byte XOR subset decoded (2026-11-26)

**Partial decoder promoted:** `gmt_semantic.decode_gsc_xor_gmt()` derives the mask from the file-level magic at `0x1D4` and XORs the whole ISI-decrypted file, then accepts the result only if `read_gmt()` finds submeshes. Verified on 60 masked members per corpus: Copa **32/60**, GameStockCar **32/60**, StockCarExtreme **35/60**, Automobilista **39/60** (plus 104/160 in an earlier Copa sample that included unmasked files). **Correction (2026-11-26):** the early claim of "real geometry" was wrong. A follow-up quality sweep of 150 structurally decoded members found **0/150** with both plausible positions and faces; the four regression examples include submesh headers but their vertex positions are implausible (e.g. `TRACKWORKERRIGHT.GMT`, `AMBULANCE_LOD001.GMT`). The whole-file XOR restores the *header/submesh structure* only; the bulk vertex region usually keeps its own region mask, which is why f0 markers from such files have nonsensical byte-repeated values. `read_gsc_geometry()` must be used as a quality gate before any geometry is trusted. Quick-tier regression test covers structure **and** the geometry negative. The remaining ~45% use region-specific masks and stay blocked; no speculative fallback is added.

## GSC opaque GMT: XOR-masked headers found (2026-11-26)

**Refinement of the 2026-11-25 negatives** (not a decoder): 188/200 ISI-decrypted opaque GSC GMTs sampled from four corpora have the 16 bytes at `0x1D4` equal to the old-layout magic `c8cfd2d8…bba8bf90` XORed with a **single constant byte**; 12/200 have the plain magic. `gmt_semantic.gsc_xor_magic_key()` detects this deterministically. In `showroom.mas/PURCHASED.GMT` (Copa) the masks are **region-specific**: `0x0C` over `0x000–0x193`, `0x0B` over `0x194+` (name and magic), and `0xFB` at the submesh header at offset 740. The relaxed magic scan `gsc_masked_submeshes()` (which requires the full `0x200040xx` byte relation under an arbitrary one-byte mask) finds exactly one header there: `(740, 0xFB, 0x20004011)` — previously reported as "zero occurrences of any submesh magic" because only the unmasked magic was tested. After applying the two header masks, the table at `0x174` reads `(1, 736, 576, 868, 576, 19300, 0, 28516)` and the name field reads `purchased`.

**Still blocked:** no single whole-file XOR key restores `read_gmt()` submeshes (all 256 keys tested), and applying the three known region masks still yields zero submeshes — the mask schedule beyond those regions is unknown. No speculative decoder is added; the detectors and a quick-tier regression test document the verified structure. Unblock conditions: identify the mask derivation (per-section/per-mesh key schedule) from a tool or spec, or find a file pair that shares a schedule.

## Embedded Marcas physics vs GTR2 target fields (2026-11-26)

`validate_embedded_marcas_config()` encodes inclusive numeric envelopes for all 174 numeric keys in the 17 EXE-embedded vehicle configs. Cross-checking against the GTR2 target validators gives a **negative result for direct field copying**:

| Source → target | Shared keys | Source range inside GTR2 bounds | Incompatible |
|---|---:|---:|---:|
| Marcas `.hdv` → GTR2 `.hdc` (`HDC_NUMERIC_BOUNDS`) | 19 | 6 | **13**: `brakediscinertia`, `bumpstage2`, `bumpstopdamper`, `bumpstopspring`, `bumptravel`, `fastbumpsetting`, `frictiontorque`, `pressuresetting`, `reboundstage2`, `reboundtravel`, `slowbumpsetting`, `spininertia`, `springmult` |
| Marcas `.tbc` → GTR2 `.tyr` (`TYR_NUMERIC_BOUNDS`) | 15 | 7 | **8**: `aipeakslip`, `airtreadrate`, `aiwear`, `damper`, `radius`, `rollingresistance`, `springbase`, `step` |

Examples: Marcas `pressuresetting` 8–15 vs GTR2 30–65; `frictiontorque` 0.5–3 vs 5.5–12.5; `springbase` 20,000–25,000 vs 30,000–120,000; `step` 0.0125–0.024 vs the constant 0.009. These are different parameterizations/units, so any HDV/TBC → HDC/TYR adapter needs explicit rescaling or target-template defaults rather than name-based copying. The embedded configs still validate against their own derived bounds (all 17 pass).

## StockCarExtreme EXE-embedded resources (2026-11-26) — SOLVED

Fresh key search found `d42ac404-3acf-4a23-b79a-6d58e43a1a9e` (a lowercase GUID in `.keyMan` NAME2 at record 21) decrypts the first `.scn`; LZMA86 properties are `5d 00 00 80` (`lc=3, lp=0, pb=2`, 8 MiB dict) — the earlier brute excluded prop bytes >0x3F, which hid the solution. The general schedule is validated on **204/204** SCE type-1 resources: encrypted type-1 resource *i* uses `key_list()[i + 11]`. `gsc_exe_tool.extract_all()` now decodes **207/218** resources (the rest are unencrypted type-0x100 blobs), e.g. `bolognahistoric.scn` → 212,880 bytes beginning `CUBEASF`. Quick- and full-tier regression tests added. This replaces the earlier "blocked" conclusion; QuickBMS's own script still fails on SCE.

**Superseded (see preceding solved entry):** `StockCarExtreme/GSC.exe` (AXS.GS.0 ver 2, 218 resources) uses key material that neither our `gsc_exe_tool.py` nor QuickBMS 0.12.0 with the original `gamestockcar_exe.bms` can decode. Evidence: QuickBMS aborts at the first embedded `GSC.exe` resource with "uncompressed data (-5) bigger than allocated buffer"; bypassing that resource, it aborts on the first `.scn` with the same error. Our decoder tried 890 candidate strings from `.keyMan` (both name fields, upper/lower variants) against BF-CBC with SHA-1 keys — **zero** candidates produced a valid `lzma86head` properties/dict header. The mirror's BMS script header explicitly claims support only for GSC2012, GSC2013 and Copa Petrobras, and marks AMS encryption unsupported; no newer script exists in `../quickbms_scripts`, `../quickbms-mirror` or `../aluigi-mirror-261124` (all copies are byte-identical, MD5 `67ab40f6...`). Unblock conditions: an updated BMS script/tool for the SCE variant, a format spec, or a known uncompressed SCE resource whose plaintext identifies the cipher. Marcas and AMS variants are solved and independently verified; this does not affect them.

## Decrypted config vocabularies (2026-11-26)

All 26 distinct decrypted configs were surveyed: 8 rFactor `.svm` setups and 18 GTR-family `.hdv/.pm/.ini/.tbc` files. The rFactor setups share **15 universal keys** (`VehicleClassSetting`, `UpgradeSetting`, `Notes`, `Symmetric`, `RWSetting`, `Gear1–5Setting`, `Downforce`, `Balance`, `Ride`, `Gearing`, `Custom`) with tight numeric envelopes (gear1 1–3 … gear5 22–39; downforce/balance/ride/gearing constantly 0.5; symmetric/custom constantly 1). GTR-family configs have **no universal key across all 18** but strong per-family vocabularies (`.hdv` 280+ shared keys, `.tbc` 39, `.ini` 32, `.pm` 3) and 24 bounded chassis/brake fields. `validate_decrypted_gm_config()` enforces these; full-tier regression test. Conversion-relevant: rF1 setups remain a strict subset of GTR2 setup vocabulary with impossible-to-derive car-specific keys, but the decrypted GTR templates now provide concrete numeric ranges for any template-based adapter.

## Encrypted `.svm` setups (2026-11-24) — SOLVED 2026-11-25

**Correction to the negatives below:** all 10 encrypted `.svm` files and all 18 `gMb1.002f` configs are now decoded by `isi_gm_crypt.py`, an independent Python implementation of Luigi Auriemma's GPLv2 `rfactorgmdec` algorithm (obtained from `../aluigi-mirror-261124/papers/rfactorgmdec.zip`). Keynums: rFactor `0` for `.svm`, Top Race 2009 `0x000dfc2a` for TC2000/TR2009 gMb files, Superleague `0x0001be0b` for SLF09 files. Output is 100% printable setup/physics text, e.g. `VehicleClassSetting="FormulaIS"` and `[GENERAL]`. The earlier "no decoder" conclusion was wrong because our brute-force emulation had an off-by-one in the state update (`i` is incremented before the XOR). The separate GTL `Encryptomatic` cipher documented in `../gtl-tools/gtl_files.py` does **not** decrypt these files — two distinct ciphers share the `//[[gMb...]]` header. See `docs/tools-reference.md`.

## Archived negative record (kept for provenance)

10 shipped `.svm` files (only **2 distinct payloads**, duplicated across corpora: `Toban Long.svm` 558 B and `Orchard Lake Oval.svm` 449 B) carry `//[[gMb1.000f ...]]` headers followed by a high-entropy payload beginning `5b 79 6d 98 7f 80 a9 e0` (221 distinct byte values, ~11 short ASCII runs, implausible f32 alignments). The two payloads share a 20-byte prefix. Exhausted offline hypotheses:
- single-byte XOR (0..255): best printability 0.45, no valid plaintext.
- XOR with filename / `gMb1.000f` / `gMa1.000f` / `ISI` / `gtr2` / `rFactor` repeating keys: 0.33-0.40 printability, no valid plaintext.
- gzip / raw-deflate / bz2 / lzma: all fail.
- `isi_crypt` forced enctypes 0/1 with skips 0..64: best 0.475 printability, no valid decrypt.
- JCA with all known keys: no valid decrypt.
Known-plaintext XOR against typical GTR2 setup prefixes (`[GENERAL]\r\n`, `VehicleClassSetting=`) yields no repeating keystream or recognisable pattern. **Undecoded** — likely a proprietary compiled/encrypted setup format; needs the originating tool or source. No speculative decoder added.

Header-field key-schedule probe: the `gMb1.000f` encrypted SVM 12-byte bracket field is **all zeros** in `Toban Long.svm` and only `0x2c7` in `Orchard Lake Oval.svm` — effectively no key material. Seeding four keystream generators (xorshift32, LCG 1103515245, ISI crypt2 enctypes 0/1) with every field word plus u32 words sampled from an unencrypted `.svm` plaintext header (68 configurations) gives best output printability 0.441 vs 0.428 baseline, with zero outputs starting with known plaintext prefixes (`//[[gMa1.000f`, `[DRIVELINE]`). No decoder promoted.

Follow-up (fresh two-payload/cipher probes): the two distinct payloads share a **21-byte identical prefix** and diverge exactly at byte 21; XORing them at every alignment −64..+64 gives a maximum zero-run of 21 at offset 0 (6.9% zero bytes overall) — no shared keystream beyond the common header. Raw Blowfish decryption of the payload without a JCA header, across all 8 versions × default/`raceroom`/`raceroom_plr`/`volvo`/`old_raceroom` keys, peaks at 0.413 printability (vs 0.428 baseline). Raw ISI crypt without a signature header, across all enctypes 0–7 × six key seeds × skips 0/4/8/16, peaks at 0.430 printability (no meaningful improvement). XORing ciphertext against `//[[gMa1.000f`, `[GENERAL]\r\n` and `//[[gMb1.000f` yields aperiodic keystreams with no period ≤64. The payload signature/prefix bytes are category markers, not a known cipher header.

## 1. In-game validation alternatives
- **Understanding/confidence**: structural validation existed; runtime correctness unproven.
- **Hypothesis**: exact semantic equality between source and converted geometry, plus an independent parser cross-check, provides strong offline compatibility confidence.
- **Experiment**: `validate_conversion.validate()` compares positions, UVs, faces and material tail, and re-reads the converted file with an independent schema-offset reader. 100/100 converted rF1 GMTs pass every check.
- **Evidence**: `tests/test_validate_conversion.py` (2 tests), corpus probe `converted 100 pass 100`.
- **Added**: `validate_conversion.py`, tests, README/CAPABILITIES entries.
- **Remaining**: actual GTR2 rendering is **runtime-dependent**.
- **Next**: independent renderer comparison (PIL wireframe) if visual confidence is needed.
- **Classification**: **Partially resolved** (offline confidence high; runtime unverified).

## 2. GMT bridge semantics
- **Understanding/confidence**: 552 same-name old/new pairs had no geometry match (71 same vertex count, but different meshes).
- **Hypothesis**: rather than finding ground truth, prove the bridge is a lossless semantic transform.
- **Experiment**: exact array equality of decoded positions/UVs/faces on 100 converted GMTs.
- **Evidence**: 100/100 exact; material tails byte-identical; independent reader agrees.
- **Remaining**: whether GTR2 renders those semantics identically is **runtime-dependent**.
- **Classification**: **Partially resolved** (transform proven lossless; in-game semantics unverified).

## 3. Residual fields
- **GTTF frame fields**: cross-file analysis of 12 files found slot +12 is heading in radians (-pi..pi in every file) and +16 a small angle. `read_frames()` now exposes both; other slots are zero or uninterpreted. **Partially resolved**.
- **FXM key_count**: all 148 node records across 91 files have value 3; meaning still unconfirmed (likely a fixed channel/version marker). **Unresolved**.
- **GMT f7**: ARGB vertex colour — 0xFFFFFFFF in 52,176/53,082 vertices; other values 0xFFA0A0A0 etc. are grey tints. **Resolved**. A full 8,109-file sweep confirms the semantic bridge is lossless offline (8,109/8,109), while the structural bridge is deliberately non-lossless. `f0` was also resolved later as a
per-mesh first-vertex marker (see Second-pass section); this first-pass entry is superseded.
- **CUBE MTS per-rig tables**: 4 distinct shared tables across 22 files (9 pit crew, 8 R_ARM/R_TGT, 4 L_ARM, 1 JET). Later work showed the triples form coherent disk-like triangle surfaces (chi=1), supporting a geometric role; exact semantics **unresolved**.
- **PHYSICS.PHS**: 13,064 bytes, no PAR2 magic/packets, no repeated 8-byte blocks (1,632 unique of 1,632), overall entropy 7.986. One slightly-low-entropy 512-byte window at 0x3200 (7.12) but no recognizable structure. XOR entropy vs the other four is ~7.8 over 1,024 bytes (the ~7.1 figure from 256-byte samples was a small-sample artifact) — no shared keystream. Tested zlib/raw-deflate/gzip/bz2/lzma at every bit shift (1..7) of the full file with byte offsets 0..127 — no decompression. XOR autocorrelation at periods 2..1024 gives match rates 0.0033..0.0047 (random baseline 0.0039) — no periodic key. Plausibly a truncated PAR2 recovery slice for the same `GTL_Update_0901.exe` set (the other four are PAR2 containers for it); **unresolved**, low value.

## 4. GTR (2004) corpus
- **Correction**: `../GTR1Vanilla` **is installed** (3,613 files) — earlier task-plan claim was stale and has been fixed.
- **Hypothesis**: GTR1 uses a 48-byte vertex record.
- **Experiment**: tested strides 32/48/64 against unit-normal constraint; 48 gave 40/40 unit normals, others ~50%.
- **Evidence**: `gmt_semantic.read_gtr1_vertices()`; 5,024/5,024 normals unit length across 53 files.
- **Added**: function + test; docs updated.
- **Remaining**: none of the originally listed gaps — extra bytes resolved as UV pair and descriptor-less variant decoded (see Second-pass section). **Resolved**.

## 5. PHS runtime consumer
- **Hypothesis**: GTL contains a PHS/PAR2-aware loader.
- **Experiments**: radare2/strings over `GTL.exe`, `GTLDedicated.exe`, `GTLConfig.exe`, `GTLReporter.exe` and all DLLs: **no** `.phs`, `PAR2`, `RecvSlic`, `FileDesc`, `Update_0901` strings. Source-path strings show an ISI "Cobra" engine with chunk processors (`PhysicsInfoChunkProcessor1`, `MeshChunkProcessor*`) but no PHS module. Wine runtime trace blocked earlier by missing MFC42.dll.
- **Evidence**: static scans recorded in `docs/phs-research.md`.
- **Interpretation**: no evidence of a PHS consumer; consistent with unused update artifacts. Absence of literals is not proof (loader could use hashes/indices).
- **Remaining**: consumer confirmation is **runtime-dependent**.
- **Classification**: **Runtime-dependent** for confirmation; resource identity resolved.

## Second-pass experiments (same session)

- **FXM `key_count`**: tested 3×28-byte keys (pos+quat) across all 148 node records —
  **0/148** yield unit quaternions, while the established 2×40-byte TRS layout yields
  **148/148**. Both quaternion-first and position-first 3×28 alignments were tested
  (0/138 either way), so no 3-key layout fits. Also tested 3×28 with derived quaternion
  w (`w=sqrt(1-x²-y²-z²)`) — 0/138 valid. `key_count==3` is a fixed field (likely
  channel/version marker), definitely not a key count. Negative result codified in
  `tests/test_fxm_records.py`. Also verified nodes are contiguous: all 57 transitions
  have zero gap and span exactly `name_len+96` (fixed 84-byte keyframe block), so
  `key_count` cannot imply variable-length records. The 84 bytes decode as **2 TRS
  keys** (pos/quat/scale each) + 4-byte trailer; a plausible reading is that `3`
  counts the TRS *components* per key, but this cannot be confirmed offline.
  **Unresolved meaning, several wrong interpretations excluded**. A general regex
  scan across 604 files found 6,472 key_count=3 candidates plus 63 false positives
  (the `Mar  1 2005` FXM build timestamp and DDS texture bytes), confirming 3 is the
  invariant for real animated nodes. Separately, some FXM files (e.g.
  `FPDRIVER_Vectra-SteerL_01.FXM`, `LMA ` magic) use NUL-terminated node names with
  no marker/key_count fields — a distinct FXM variant. **Resolved**: `fxm_tool.parse_nul_name_nodes()`
  decodes it: `name\0`, 40-byte header, single 40-byte TRS key (pos/quat/scale), 12-byte
  trailer `(1,0x50,1)`; the parser now tries keyframe offsets (40,80,44,76) to also
  handle wiper files (offset 80, trailer `(0,0xb8,1)`). Validated on 69/79 nodes in the
  driver file and **160/160** `LMA `-magic files parse; added tests. Broadened the
  general scan to all file types (exe/bik/dds): every non-3 key_count value was a false
  positive (x86 opcodes, Bink audio header, DDS pixels). No genuine animated node has
  key_count != 3 across 6,472 candidates. Extended to 13 more corpora (Automobilista,
  F1C, F1 2000/01/02, NascarSimRacing, StockCarExtreme, GameStockCar, NT2003/04,
  SportsCarGtUsa, Copa, RF1Vanilla): **zero** genuine FXM nodes — they predate FXM;
  all regex hits were false positives.
- **GMT `f0` — RESOLVED as marker**: non-zero in only 0.36% of 108,878 vertices,
  and **all 302 non-zero cases occur at vertex index 0** of a mesh. It is a per-mesh
  first-vertex marker/flag, not a per-vertex attribute. Added test.
- **CUBE MTS rig tables — RESOLVED (geometry decode corrected)**: the 36-byte table records are indices/materials, not positions (embedded `NASCAR_FACE` name). Real float streams are located by the table+48 descriptors; `read_geometry()` now decodes those as 64-byte-strided records and restores the `vertices` field (1,561 points). `rig_table_triangles()` proves all 79/79 per-rig triples index descriptor 0 with edge median 0.657. **Partially resolved** (geometry decoded and validated; exact semantic role unknown). New evidence: the
triples form coherent triangle **surfaces** — the shared 79-triangle pit-crew table has 68 vertices,
146 edges (91 shared twice, 55 boundary), Euler characteristic V-E+F=1 (a disk); larger rig tables have
chi=31. This rules out arbitrary index triples and supports a geometric surface role (collision/deformable
patch), but does not identify the exact engine-side use. Further refinement: the 68 patch vertices are
  **strictly planar** (all x=0, extent 0 x 3.23 x 1.76 for TIREMANFRONT; 0 x 3.27 x 1.77 for
  PITOFFICIAL), so these are planar 2D triangulations (silhouette/shadow/collision-profile like) rather
  than volumetric 3D surfaces. Codified in `tests/test_mts_format.py`.
- **GTTF frame slots 7/9**: u32 bit patterns have constant low 16 bits (slot 7 =
  `0x2000`, slot 9 = `0x0000`) across files, suggesting quantized/fixed-point fields.
  Correlated slot 7's high byte against speed from position deltas: r=0.34 raw,
  r=0.40 if the high u16 is interpreted as float16 (0.01..256 range). The value
  *lags* speed — a smoothed/delayed quantity, not direct speed. Slot 9 shows no
  speed correlation (|r|<0.1). Tested as a steering field: correlation with per-frame
  heading change |r|<0.19 across 8 files — **excluded**. Across 10 trials, slot 7
  (float16) correlates weakly with speed (mean r=0.14), essentially not at all with
  acceleration (0.005) or curvature (-0.02) across 10 trials — a smoothed speed-like
  quantity. The published rF2 VCR format packs steer/throttle/RPM into u32 bitfields
  (`rpm=v>>18`, `throttle=(v>>11)&63`, `steer=v&127`); applying that to slot 7 yields
  "RPM" 2,048–6,016 correlating with speed (r=0.15–0.34 across 6 trials). **Definitively
  excluded**: across 1,500 samples steer is always 0 and throttle always 4 (artifacts
  of the constant low-16 bits `0x2000`), so the rF2 bitfield layout does not transfer.
  Also tested slots 6-18 as X/Y/Z rotation triples: no unit-norm triples, so the rF2
  driver-event layout does not map onto GTL's 63-byte ghost frames.
  ISI crypt with all game keys + name-derived keys and skips 0..32 gives
  printability 0.375 -> 0.438 (no valid decrypt). Structurally, slot 9's low 16
  bits are zero in 100% of frames across all files (1437/1437), i.e. a float quantized
  to 16-bit granularity (~43 distinct high-16 values, e.g. ±8.5, ±35, ±136) — a coarse
  control value, not a raw angle. Slot 7's high byte takes ~50 distinct values but with a
  median run length of 1 (changes nearly every frame) — not a discrete gear/throttle
  plateau. No 2-byte small-integer fields (gear/flags) found; only time is monotonic.
  FXM `size_hint` (94-100, mostly 96) was tested as a variable keyframe-record length: in a file with
  six different hints, all 22 nodes still have fixed 84-byte keyframes with zero inter-node gaps, so it
  is not a length field. Codified in `tests/test_fxm_records.py`.
  Focused online search found **no** GTL/GTR2 `.gtt` parser or format spec (results were
  modern Gran Turismo telemetry, unrelated). The local `gtr2-memory-operations-tool-wpf`
  `Gtr2VehicleTelemetry` struct documents GTR2 in-memory telemetry (plain-float
  throttle/steering/RPM, 3x3 orientation matrix) — no authoritative `.gtt` file layout.
  Tested the 63-byte frame for an orthonormal 3x3 orientation matrix: none found, so the
  ghost frame is a compact subset, not a raw telemetry dump. However, the earlier single-sample "cross-validation" of slot-12
  heading against position deltas (1.608 rad vs 1.583/1.615 rad) was **superseded
  in 2026-11-26**: the 31-file AIW/motion aggregate finds no coherent relation
  (see the dedicated section above). The local
  `gtr2_driving/telemetry.py` reference documents GTR2 in-memory fields (pos@140, vel@152,
  gear@240, RPM@244) — a separate layout.
  Byte-level profiling of GTR2 GTT frames (1,512 samples) shows the field at +28 is
  **`00 20 00` constant in bytes +28..+30, with only byte +31 varying** (0x3F–0x41 in one
  file, 0x1F–0x71 across the corpus). Slot 7 is therefore a packed integer-like value,
  **not a float** — the earlier float reading (values near powers of two) was an artifact
  of the fixed low bytes. Its correlation with position-derived speed is weak and
  inconsistent (r=0.03–0.30 across 6 trials), as is the neighbouring byte +32
  (r=0.05–0.31, sign varies). An RPM-like sawtooth is not confirmed.
  Independently, the reference-only `gtr2-agent-tools/gtr2-accel-challenge.py` documents 63-byte ghost
  records marked by `01 00 00 34 00 20 00 40` at 20 Hz; in GTT the marker is at +24 with a varying
  trailing byte (0x3F-0x41), and its 7-byte prefix count matches the parser frame count 29/29.
  **`wp_score` lap distance / `wp_path` (no strict rule)**: the Turbo Basic hint says `wp_score`'s second field is lap distance from start/finish. In 26 AIW files the maximum score matches the declared `lap_length` exactly in 15 cases and within 1% in 23, but three files differ by up to 251 m; the score is not a cumulative distance from file-order start because waypoints form a cyclic list. `wp_path`'s "dry/wet" fields are both signed (dry 13,055 negative / 10,642 positive / 7,013 zero), but the wet field is non-zero in 19,015/30,710 cases, so neither is a constant. No validator rule promoted.
  **GTTF post-marker bytes (structural invariant)**: across all 29 files the 7-byte marker at +24 is identical (`01 00 00 34 00 20 00`), and the trailing byte at +31 is 0x40/0x41/0x42. The 4-byte field at +32 always has its high byte (+35) equal to 0x00 (29/29), i.e. a small value in the low 24 bits; the 4-byte fields at +36/+40 show fixed mantissa-style byte patterns (e.g. `40 00 18 43` = 152.0, `00 00 18 42` = 38.0) consistent with quantized/bit-packed values rather than plain floats. Recorded as structural evidence only; no semantic rule promoted. A steering hypothesis for slot +36 was tested via sign agreement with unwrapped heading delta across all 29 files: 0.499 mean agreement (chance), definitively excluding it.
  **GTTF marker cross-check (confirmed)**: searched the 63-byte GTTF records for the `gtr2-accel-challenge` reference marker at *all* byte offsets across all 29 `.GTT` files. The 7-byte prefix `01 00 00 34 00 20 00` occurs in 29/29 files, consecutive markers are exactly **63 bytes apart in 29/29 files**, and the varying 8th byte is 0x40 most often (10,082 frames) with 0x3F/0x41/0x42 etc. also present — matching the reference's `...00 40` with a variable trailing byte. The marker's absolute file offset modulo 63 varies by file (metadata length), consistent with `find_frame_grid()`.
  **GTTF unknown slots, lagged correlation (excluded)**: across all 29 GTT files, every unknown 4-byte slot at +24..+60 was correlated against heading (+12), unwrapped heading delta, and pitch (+16) with lags 0..20 frames. Best per-file |r| means were 0.0–0.066 and signs were inconsistent (e.g. slot +28: 21/29 same sign, mean 0.066; all others ≤0.03 with ~17/29 split). No slot is a lagged heading/pitch signal. Combined with the earlier acceleration/speed tests, slots 7/9 remain uninterpreted.
  **GTTF byte +31 (partial, negative)**: across 6 GTT files the varying byte of slot 7 (+31) takes 42–62 distinct values, all in the ASCII range 32..94 with 64 (`@`) most common. Given the fixed low bytes `00 20 00`, interpreted as f32 this yields powers of two (0.5, 1, 2, 4, 8…), confirming the earlier "fixed-exponent artifact" conclusion. Tested whether byte +31 is an XOR or additive checksum of the other 59 frame bytes: matches were 36/10,535 and 41/10,535 respectively — chance level (1/256). No derived-field rule promoted.
  **E30 wiper record structure (partial)**: the two 890/1562-byte LMA BMW E30 wiper files contain NUL-terminated names at offsets 190, 386 and 582 — exactly 196 bytes apart — with the first two records byte-identical after their names. Each record starts with `f8 60 69 0d 08 10 00 00 ... cd ab ba dc 78 01 ...`; the `cd ab ba dc / 78 01` bytes look like a zlib marker but **zlib decompression fails at every offset and window bits** (decompressobj also fails), and a full-file XOR (0..255) and bit-rotation scan finds zero TRS keys. Online search confirms `CD AB BA DC` is the **MSVC debug-heap fill pattern** (it appears in Windows crash/memory dumps), and the surrounding values are pointer-like (0x0d61xxxx). The records therefore contain uninitialised/garbage in-memory data rather than a usable animation encoding. No decoder added; treated as corrupt shipped placeholders.

  **`wp_width` / `wp_dwidth` (no strict rule)**: the guitarmaen reference documents `edgeL=pos+perp*(-widthA)`, `edgeR=pos+perp*widthB` and 4-element width/dwidth vectors. Corpus checks on all 30,710 waypoints found `dwidth[0]==width[2]` in only 19,309 and `dwidth[1]==width[3]` in 18,505 cases; `dwidth[2]==0` in 28,293 and all 8 width/dwidth values non-negative in 30,655. No strict invariant was promoted.
  **`wp_groove_lat` (partial)**: the Turbo Basic source describes it as a signed lateral offset from the AI line (− left, + right). Corpus: both signs occur in every corpus (e.g. GTR2 −6.26..+8.76, GTR1 −6.63..+9.06), confirming the sign convention. A magnitude bound `|wp_groove_lat| <= GrooveWidth` fails on 320/29,227 waypoints in 24 files with a `GrooveWidth` field (e.g. 3Oschersleben max 8.76 vs width 6), so no strict range rule was promoted.
  **Shared-memory-header hypothesis (excluded)**: the newly added `../rFactorSharedMemoryMap`/`../rF2SharedMemoryMapPlugin` headers document runtime units (RPM, throttle 0..1, steering −1..1, gear −1/0/1+, yaw/pitch/roll rad, speed m/s). Using these as a guide, all unknown GTT frame slots (+24..+60, 4-byte floats) were correlated against position-derived longitudinal acceleration, lateral acceleration and speed across 12 GTT files. No slot shows a consistent correlation (best |r| values 0.0–0.27 and varying sign between files), so the headers provide no new field mapping for the ghost-frame format. Note: frame slots +0/+4/+8 are the car XYZ position and +12/+16/+20 are heading/pitch/time — only +24 onward are unknown.
  **Offset reconciliation**: in GTT the car-position floats are at marker−24/−20/−16 within the same
  63-byte record (equivalently marker+39/+43/+47 of the preceding record), whereas the reference `.dsi`
  loader reads them at marker+35/+39/+43 — a 4-byte phase shift between the `.dsi` and `.gtt` layouts.
  Direct inspection of 180 local `.dsi` files confirms both use 63-byte records with the same marker, but
  `.dsi` places **four** floats between position and the marker (offsets +12/+16/+20/+24, values
  approx. {small angle, heading, small angle, time-like}) whereas GTT has **three** (heading at +12,
  small angle at +16, time at +20). The extra field explains the 4-byte shift. Applying the reference
  offsets to GTT yields nonsensical values (e.g. −514 for x), so the two formats are structurally
  related but not byte-identical. **Post-marker alignment RESOLVED**: aligning both formats by the marker
  (marker at relative +0) and comparing per-byte statistics (zero fraction, mean, std) over +8..+62 for
  all 68,774 `.dsi` records and 44,602 `.gtt` frames gives a best lag of **0** with score 2.938/3.0
  (lag 4 scores only 0.357; mean |Δzero-frac| = 0.014 across 55 positions, with the single clear exception
  of marker+12 where DSI has extra data). So the **4-byte shift is confined to the pre-marker region**
  (position-to-marker 35 bytes in DSI vs 39 in GTT); the post-marker packed fields share one layout, and
  DSI files supply 68,774 additional samples for them. Reproducible via `ghost_align.py`; codified in
  `tests/test_simbin_events_tool.py`. Using those samples, DSI bytes at marker+16/+18/+20/+22 correlate
  ~0.63 with consecutive-position step distance, but the corresponding 4-byte float readings correlate
  ~0 — reinforcing that these are packed-byte fields, not little-endian floats. The shared marker+7 byte
  is strongly peaked at 64 (43% of 5,877 DSI samples, range 39–87 — a bias-64 signed byte) but correlates
  ~0 with both step distance and heading rate, so it is not speed or steering. Further fresh hypotheses all
  excluded: no correlation with acceleration (r=-0.02), position coordinates (|r|<0.14) or heading (r=-0.01);
  not a byte-XOR/sum checksum of position floats (0.3% chance-level matches). Slot 7 autocorrelation decays
  smoothly from r=0.995 at lag 1 with a +0.176/frame trend (a continuous signal, not a periodic counter);
  correlation with heading curvature (13,528 samples) is r=-0.012. A lattice search over 15 scales x 3 biases
  against DSI heading/pitch/time found no exact fixed-point quantization for any packed byte (best 52%, driven
 A lagged cross-correlation with speed (10,527 samples, lags -10..+10) peaks at only |r|=0.137, so slot 7 is not a delayed speed signal. Frame-to-frame deltas of slot 7 also show no correlation with acceleration (r=0.003) or heading-rate (r≈0, 9,011 samples). Across 44,631 GTT frames the byte is bimodal: 63-68 (clean high bit) and 191-196 (high bit set) — sign-magnitude-like with the same low 7 bits; the split varies within files, so it is not a per-file constant.  by constant values). Its exact meaning remains **unresolved**.
  A 17,392-frame test appeared to show within-file slot-9/pitch correlation r=0.687, but that is an artifact:
  the byte is 0 in ~all frames with only 1-2 exceptions at 64, which drive the correlation. With corrected
  63-byte alignment, those exceptions occur only at the **first or last frame** of each file (e.g. index 0 or
  n−1), and their larger dt/step values are boundary artifacts — slot 9 is effectively constant-zero padding.
  Exact meaning **unresolved**.
  FXM keyframe-field survey (148 nodes across 5 corpora): quaternions are exactly unit, scale components are all +/-1 (one mirrored bone), and the 4-byte trailer equals `size_hint - 84` in 148/148 nodes — a new corpus-confirmed structural invariant via `fxm_tool.check_node_consistency()`. FXM `key_count`: a fresh child-count hypothesis was excluded (0 children for 47/49 nodes), and an
 Expanded to 12 corpora: 91 files / 148 standard nodes, all key_count=3 — invariant corpus-wide.  unfiltered node scan still found only value 3 (53/53 nodes, size_hint 96). Cross-variant header diff: the
  standard node header triple is `(1, 96, 3)` (second field varies 94–100 across the corpus), while the
  NUL-name variant trailer is `(1, 0x50=80, 1)` in 239/239 nodes. The variants never coexist in one file
  (5 standard-only, 55 NUL-only), and NUL files use `LMA `/`FXA ` magic with mixed header bytes, so the
  third field is consistent with a variant/version tag but its exact semantics remain **unresolved**.
  A follow-up checked all FXM header u32 fields for a value of 3 or the node count: none matched, so
  `key_count` is not derived from a header animation-frame count. For GTTF, testing the packed bytes as
  fixed-point wheel-speed/steering against DSI-derived speed (3,722 samples with a proper DSI time field)
  gave |r|<0.11 for all u16/u32 readings — no fixed-point speed relationship.
  Slot 9 (+36) shows the same artifact: its float mantissa is effectively constant, so its values are
  exactly `0, ±8.5, ±34, ±136, ±544, ...` (each step x4) — i.e. only the exponent/sign byte at +39 carries
  data (0x43/0xC3 etc., a sign bit plus a ~7-bit magnitude). Both "floats" are really packed-byte fields,
  not physical measurements; this refines the earlier "16-bit-quantized float" description. Headings and
  speed correlations for these bytes remain weak/inconsistent. Characterized the remaining per-frame
  bytes +40..+62: the apparent 4×int16 structure at +40/+42/+44/+46 does **not** behave like wheel
  speeds (corr with car speed ~0, values span ±32k); no monotonic counters or steering-correlated
  fields found (best |r| ~0.3). Exact slot 7/9 and remaining per-frame field meanings **unresolved**.
- **GTR1 extra 16 bytes — RESOLVED**: always `[0, u, v, 0]` (zero padding + 2D float UV pair),
  confirmed across 2,215 vertices in 100 files. Added as `uv` field in `read_gtr1_vertices()`.
- **GTR1 descriptor-less variant — RESOLVED**: 22,287 GMTs lack the 0x194 grid. Their
  0x11c table's `vertex_offset` holds 36-byte triangle records (u16 indices at +4),
  `index_offset` holds positions (32-byte records, first 3 floats xyz, 4-byte lead), and
  the object table at +12 gives the true vertex count. `gmt_semantic.read_gtr1_object_mesh()`
  decodes ARMCOSHAD01.GMT: 30 positions, 28 valid triangles; validated on 200/200 files
  with all triangle indices in range. **Resolved**.

## Metamorphic validation (issues 1+2)

- **Experiment**: perturb one source vertex x by +1.0 in a real rF1 GMT, re-convert,
  and compare decoded output positions. Result: exactly vertex 0 changes, by
  exactly +1.0. Codified in `tests/test_validate_conversion.py`.
- **Third-party oracle**: the pure parsing functions of the GPLv3 Blender GTR2/rF1
  GMT importer were executed in /tmp (not committed) against a converted GMT.
  Its positions matched ours exactly (after its Blender Y/Z swap), and its UVs
  matched exactly after undoing its V-flip. This is an independent implementation,
  not our own reader.
- **Interpretation**: the bridge is a genuine per-vertex semantic transform confirmed
  by an independent implementation. Strengthens offline compatibility confidence.

## Recommendation
No issue is fully runtime-resolved without launching GTR2/GTL. The highest-value
offline work is complete: a reusable offline validator, exact semantic-bridge
proof, and several decoded residual fields. Defer further PHS/runtime work; pursue
GTR1 coverage is now complete: a full `../GTR1Vanilla` scan (33,477 GMTs with the GTR1 magic) is decoded by `read_gtr1_descriptors()` (10,359) or `read_gtr1_object_mesh()` (23,118), with 0 undecoded files. Revisit MTS rig semantics only if new evidence appears.

## Coverage gaps (documented, not yet addressed)
- **GTR1 remaining vertex fields**: after confirming fields 4–6 as unit normals, the position/UV roles of the other fields remain unconfirmed. Cross-checking descriptor triples (1,2,3) and (9,10,11) against object-mesh positions from `read_gtr1_object_mesh()` in 60 files gave near-identical median nearest-neighbour distances (1.031 vs 1.000; 45% vs 47% below 1.0), so that comparison does not discriminate. A single ARMCO1 case showed overlap for both triples (5/16 and 6/16). Fields 9–11 are **not confirmed UVs**: field 11 is zero in 39,208/39,208 sampled records, fields 9–10 are outside [0,1] in 37,678/39,208 and are not quarter-step quantized (38,233/39,208). Their triangle-adjacency coherence (400 descriptors, `gtr1_triangle_coherence()`) is 0.706 vs 0.973 for shuffled vertices — genuine but weaker than the position-like fields 1–3 (0.44) and without UV-like value ranges. No UV label promoted. A triangle-adjacency probe on 400 descriptors is more informative: the median ratio of adjacent-vertex to random-vertex distance is **0.439** for fields (1,2,3) vs **0.803** for (9,10,11) (normal benchmark 0.310), supporting position-like spatial coherence of the former. `gmt_semantic.gtr1_triangle_coherence()` exposes this calibrated score with a full-tier regression test. This remains corpus-supported inference, not a strict position label; no semantic labels promoted.

- **Lexus IS F Track Time / Simulador Top Race 2009 reference resolution (not applicable)**: neither install ships `.aud`/`.car` files, loose or in their 21/26 MAS archives (media-only: GMT/textures, plus 189 archived MP3 in TR2009). Audio is loose WAV (148/158 files) and vehicle configs are encrypted `gMb1.002f` (TR2009) or rF1-era text. The full-tier corpus-fact test now covers four such installs; no `.aud`/`.car` reference validator applies.

- **NASCAR SimRacing / NT2003 reference resolution (not applicable)**: neither install ships `.aud` or `.car` files, loose or in their 311/179 MAS archives. Audio is loose WAV (105/91 files) plus archived `.djs` playlists, and vehicle configs are `.veh`/`.hdv` text. Full-tier corpus-fact test added; no `.aud`/`.car` reference validator applies.

- **Superleague Formula 2009 reference resolution (not applicable)**: no `.aud` or `.car` files exist, loose or in its 28 MAS archives; audio is 101 loose WAV plus 5 loose MP3 files, and vehicle configs are `gMb1.002f` encrypted (e.g. `SLF09.hdv`, `SLF09_engine.ini`, `SLF09_susp.pm`) — the opaque SimBin encrypted-config family. Full-tier corpus-fact test added; no reference-resolution validator applies.

- **TC2000 reference resolution (not applicable)**: TC2000 ships **no** `.aud` or `.car` files, loose or archived. Its 34 MAS archives (23,604 members) contain 189 `.mp3` audio members and media, while vehicle/track configs are `gMb1.002f` encrypted (e.g. `.hdv`, `.pm`, `.ini`, `.tbc`), already identified as the opaque SimBin encrypted-config family. No reference-resolution validator can be built for this install; a full-tier test locks in the corpus fact (zero `.aud`/`.car`, >100 archived `.mp3`).

- **AIW coverage extension**: pointer/path validation was extended to RF1Vanilla (39 files / 41,231 waypoints), Automobilista (145 / 132,580), StockCarExtreme (70 / 64,405) and F1 2002 (18 / 17,761) — all pass, for a total of 465 files / 457,832 waypoints. These corpora need no decryption for loose AIWs; F1 Challenge 99-02 ships none (no archived `.aiw` members in a 40-archive sample). The stricter waypoint validator flags a third file, `RF1Vanilla/Lienz_24H.AIW` (one track waypoint with `wp_perp` norm 0.9461), alongside the two Race07Complete addon tracks; all three are documented content defects.

- **gMb1.002f cross-file keystream test (negative)**: among the 18 encrypted payloads, only two clusters share leading ciphertext bytes: the TC2000 and TR2009 `doublewishbone.pm` copies are **byte-identical for 5,078 bytes** (same source file and key), and `tc2000_a/b/p.hdv` share 51–52 bytes. All other pairs are at chance similarity. Deriving a keystream from the plain `doublewishbone.pm` counterpart (best alignment offset 403) and applying it to the encrypted file gives only 0.682 printability; applying that keystream to `trv6_09.hdv` gives 0.613 with no recognisable text. There is no cross-game shared keystream to exploit, so TR2009's `.hdv` remains undecoded.

- **Encrypted `.svm` vs `gMb1.002f` cross-family test (negative)**: compared the 2 distinct encrypted `.svm` payloads against all 17 distinct encrypted `gMb1.002f` payloads. No pair shares even one leading byte, and XORing at every alignment −64..+64 yields a maximum zero-run of **2** with ≤0.81% zero bytes (chance level for random data). The two families do not share a keystream, prefix, or container cipher despite both using `gMb1.00xx`-style headers; no cross-family decoder is possible from this evidence.

- **AIW addon-track exceptions**: extending pointer validation to GTR2Steam and Race07Complete found 201,855 waypoints across 193 files with all pointers either -1 or in range and all `wp_path` values finite/bounded. Pointer -1 in slots 0/1 occurs in only 7 records, all in Race07Complete's addon `Hill.AIW`, so it is accepted as a "no link" sentinel. The stricter `validate_aiw_waypoints()` still flags two addon tracks: `Hill.AIW` (zero-length `wp_perp` on track waypoints) and `Nurburg.AIW` (class-200 waypoints with `bitfields=0`). These are documented content defects, not parser errors; no rule relaxed for them.

- **GTR2 base-vertex f0/f7 probe (f7 decoded)**: across 302 archived GTR2/GTL meshes with ≥100 vertices, `f0` is now structurally characterized: across **15,628,002** base vertices it is zero in 15,556,434 (99.5%); the 71,547 nonzero values occur in exactly **one vertex per mesh, always vertex 0** (71,547/71,547), exposed as `gmt_format.mesh_marker()` with a full-tier regression test. The packed u16 halves are small integers (60,923/71,547 have the low half <1000) but do **not** match material index, mesh ordinal or vertex count, and no UV/color quad-reuse pattern was found (nonzero values are too sparse for per-corner UVs). The pair's semantics remain unresolved; it is a per-mesh marker, not per-vertex data. A table-index probe on all 71,547 markers found no consistent target: the low half matches a material ordinal in only 7,868 cases (11%), the high half in 14,275 (20%), ASCII string offsets in 459/416, material-record starts in 352/345, and both halves are below the material count in only 6,558; these rates are consistent with coincidence in files with many materials. A two-u8 reading (bytes 0 and 2) is also not universal: both intervening bytes are zero in only 13,918/20,005 sampled markers. A mesh-local geometry probe found only weak correlations between either halfword and vertex/index count (r≈0.12), first-vertex position (|r|≤0.02) or bounding-box dimensions (|r|≤0.09) across all 71,547 markers; marker values do repeat across meshes (e.g. `0x3` in 1,679 meshes), but not in any geometry-derived pattern identified. No decoder promoted. `f7`, however, varies in 40 meshes and is a **packed color word**: 11,841/11,841 values have high byte 255 and equal lower three bytes (grayscale colors such as `0xff343434`). `gmt_format.unpack_vertex_color()` exposes the four bytes; channel order is not asserted because all sampled colors are grayscale. This confirms `f7` is not a packed UV pair and explains why VRL UV-like coordinates cannot be transferred through it. Full-tier regression test added.

- **GTR2 48-stride extra vertex blocks are not UV streams**: a full scan of all 761 GTR2/GTL archives (plus 1,500 loose GMTs) found exactly **one** mesh with `has_extra_vertex_block` — `FUELHOSE.GMT` (738 extra records) — and every record is `[0.0, NaN, 0.0, 0.0]`. Finite values are all exactly 0.0; there are no coordinate-like values, quad-corner reuse patterns, or plausible UV ranges. This rules out transferring decoded VRL UV-like coordinate pairs through the 16-byte extra block, and supports leaving UV mapping out of the VRL/GTR1 → GTR2 converters rather than guessing at packed base-vertex fields.

- **SCGT `.ani` is text, not binary ANM**: the single archived `ANI.ANI` (1,802 B) is CRLF text with 12 `AnimRuleName` blocks; `anm_format.read_anm()` rejects it (`unsupported ANM version 791621423`). A dedicated text parser/validator now covers it (frame count == sequence length, indices in range, positive rate, methods manual/transient). No binary ANM decoder applies to this file. Its 12 `AnimBaseName` values (`exha`, `Tailt`, tire anims, etc.) resolve to **no** shipped member: the corpus has zero `.anm` files and none of the 3,756 distinct archive member names match or start with those bases. The rules describe editor-level animation sequences not shipped as standalone files; no reference validator applies.

- **SCGT `.prt` object references (negative)**: the 5 archived `.prt` scene files are well-formed CRLF ASCII with balanced braces (7 `Group`, 940 `Instance` records, 977 `ObjFile` references), validated by `simbin_text_tool.validate_prt()` with a full-tier test. None of the 977 object names resolve to archive member basenames, `.vrl` meshes, `.scn` declarations or `.aiw` content; the references appear to be stale editor-level object IDs. No reference-resolution rule promoted.

- **AIW event/checkpoint fields**: `WP_EVENT` appears only in the four SimBin corpora (198,932 records); its first component lies in [0.5, 1.5], canonical form `1.000,0,0`. The other two fields are frequently bit-pattern garbage (e.g. `0xcdcdcdcd` debug fill, float-bits `1065353216`) and are not validated. `WP_SCORE` checkpoint values are strictly 0/1/2 across all 465 AIWs (188,749 / 141,874 / 127,209). `validate_aiw_event()` with full-tier regression test.

- **AIW path/perp bounds**: `WP_PATH` components lie in [-20.16, 17.54] across 915,664 values from 465 AIWs. `WP_PERP` vectors are unit length in 448,579 records and all-zero in 9,252; the sole nonzero non-unit vector (norm 0.9461) is in `RF1Vanilla/Lienz_24H.AIW` and is exempted. `validate_aiw_path_perp()` with full-tier regression test.

- **AIW dwidth/groove-lat bounds**: `WP_DWIDTH` components lie in [-28.95, 100] across 1,831,328 values from 465 AIWs. `WP_GROOVE_LAT` is a signed lateral offset in [-11.7, 12.6] everywhere except `StockCarExtreme/ortona4.AIW`, where 130 values are corrupt (up to 621,683) — that single file is exempted. `validate_aiw_dwidth_groove()` with full-tier regression test.

- **AIW width/groove bounds**: `WP_WIDTH` components lie in [-6.75, 100] across all 465 AIWs (1,831,328 values). `WP_GALPHA` is a groove-darkness scalar in [0,1] in six corpora, but rF1Vanilla (9 files, 3,167 values) and F1 2002 (1 file, 5 values) store packed/bit-pattern values such as -431602080.0 — they are explicitly exempted via `legacy_alpha=True`. `validate_aiw_width_galpha()` with full-tier test.

- **HED head-physics scope**: only 2 `.hed` files ship (one each in GTR2/GTL), so `validate_hed_numeric()` checks vector/ordering invariants rather than overfitting tight bounds: 3-vectors for min/max position and orientation with `min < max` componentwise, spring directions in [-1,1], and broad component envelopes from the two samples. Full-tier regression test; wider numeric bounds would need more samples.

- **ENG/GRB numeric field bounds**: `validate_eng_numeric()` covers 12 engine fields from 66 GTR2/GTL `.eng` files (e.g. revlimitrange 0–8900, emission −3.15..0.85, starter timing 0.2–1.5, idle RPM 1000–2250, inertia 0.08–0.345); `validate_grb_numeric()` covers gearbox `ratio` 7–51 and `bevel` 1–27 from 60 `.grb` files. Full-tier regression test.

- **HDC numeric field bounds**: `HDC_NUMERIC_BOUNDS` covers 20 chassis/suspension/brake fields from 86 GTR2/GTL `.hdc` files (344 records per universal field), e.g. springmult 0.49–1.2, bumptravel −0.12..−0.02, reboundtravel −0.3..−0.12, bumpstopspring 35k–250k, frictiontorque 5.5–12.5, spininertia 0.55–1.85, camber 0–42, brake torque 1017–4000. Full-tier regression test.

- **TYR numeric field bounds**: `TYR_NUMERIC_BOUNDS` covers 18 fields from 41 GTR2/GTL tire files (242 records per universal field), e.g. radius 0.249–0.355, width 0.105–0.36, springbase 30k–120k, springkpa 600–1396.58, damper 1000–3850, softness 0.5–1.0, aigripmult 0.97–1.17. Four "near-zero" fields are actually tiny non-zero constants (`radiusrpm` 1.01e-6, `wearrate` 1.28e-7..1.05e-6, `aiwear` 4.05e-8..9.2e-8) — rounded surveys must not treat them as zero. Full-tier regression test.

- **AUD numeric event bounds**: `AUD_NUMERIC_BOUNDS` in `validate_aud_map()` covers 20 high-frequency keys. Initial bounds from the four validated corpora were too tight for generated/modded trees (e.g. `enginerange=50`, `engineambient=14`, `naturalrpm=18000`), so they were widened to the global corpus envelope (RPM multipliers 0..4, backfire/splutter 0..50, shape keys 0.7..1.0, ambient 0.5..20, ranges 40..140, `maximumrpm` 1417.08..30590). Full-tier regression tests pass across all corpora. The path/numeric key split remains a strict invariant (139 path-valued vs 34 numeric-valued keys, no mixing).

- **SVM numeric bounds**: `validate_svm_numeric()` checks 11 high-frequency numeric keys against inclusive corpus-observed ranges (e.g. `brakediscsetting` 0..1, `brakepadsetting` exactly 2, `slowbumpsetting` 0..19, `pressuresetting` 4..107, `cambersetting` 0..160). Verified across all 21,183 plain `.svm` files (517 rF1 + 20,666 GTR2 variants from the earlier survey); encrypted `gMb1.000f` payloads are skipped. Bounds are intentionally broad across cars/games. Full-tier regression test.

- **TRK camera-name namespace negative**: across 152 GTR2/GTL/Race07 track scripts with sibling `.cam` files, none of 288 `View=` references or 135,196 `Instance=` references matches a parsed `.cam` camera name (0 matches). These are separate namespaces — `View` names view definitions, `Instance` names scene objects, while `.cam` names cameras. Full-tier corpus-fact regression test.

- **AIW camera-reference negative**: none of the 465 AIW files across the eight validated corpora contains a `ControlPoint` or `camera` token (case-insensitive). Camera/ControlPoint data lives in `.cam` and `.trk` files, not AIWs, so no cross-reference validator applies. Full-tier corpus-fact regression test added.

- **GDB TerrainDataFile references**: `parse_gdb_terrain_refs()` extracts `.tdf` overrides from rF1-era event files. RF1Vanilla has 26 references, all resolving to loose or archived `.tdf` files; F1C/F12002/NT2003 event files contain no `TerrainDataFile` keys. Full-tier regression test; no exceptions.

- **AIW Features vs actual counts (negative)**: all 464 AIWs with a `[Features]` section carry `pitlanes`, `startinggrid`, `pitspots`, `garagespots` (plus `auxspots` in 254 and `waypointspan` in 177). These are engine capacity/default settings, **not** counts of the GRID/PITS sections: `startinggrid` exceeds GRID size in 447/464 files (104 vs 36 typical), `pitspots` differs from PITS `pitpos` count in 445/464, and `garagespots` (usually 3) never equals `garpos` count. No consistency validator applies; full-tier corpus-fact test.

- **AIW TELEPORT consistency**: `validate_aiw_teleport()` checks 447 AIWs: GridIndex values are unique, with a contiguous main run 0..N-1 and optional pit-box indices >=100 appended (e.g. `100, 103` in `Curitiba_Oval`, `Macau`, `Puebla`). Pos and Ori counts always equal GridIndex counts (447/447). Full-tier regression test.

- **AIW GRID/PITS consistency**: `validate_aiw_grid_pits()` checks 465 AIWs: GRID Pos count always equals GridIndex count; garage Pos/Ori counts match and are 2× or 3× pit counts (459 3×, 5 Brianza files 2×); optional SCR counts match garage counts in all 36 files that have them. `Brianza_JR.AIW` has one extra TeamIndex entry and is exempted via a flag. Full-tier regression test.

- **GDB texture-reference negative**: none of the 252 GTR2/GTL/Race07 `.gdb` files contains any key mentioning sky, texture, DDS, TGA or image. `Weather` is a numeric index (0–4, 237 occurrences), not a texture filename. Sky/environment maps are selected by `.trk`/`.cam` files, not event GDBs. Full-tier corpus-fact regression test.

- **GDB race-setting bounds**: `GDB_RACE_BOUNDS` covers 17 fields from 252 GTR2/GTL/Race07 event files: laps 2–999, race time 4–1440 min, weather 0–4, AI grip 0.8–1.6 dry / 0.6–1.2 wet, point allocations −30..40, ambient 11–30 °C, track 13–37 °C, attrition 10–220, latitude −35..85. Full-tier regression test.

- **TRK View-block fields**: `validate_trk_view_fields()` enforces corpus bounds from 152 GTR2/GTL/Race07 track scripts: FOV 62.5–77.75, clip planes 0.5–10000, colors 0–254, view sizes 0.5–512, and `Clear` strictly TRUE/FALSE (302 TRUE / 4 FALSE). Full-tier regression test.

- **ANM bone-name negative**: across 904 archived `.anm` files in F1C/F12002/NT2003 (SCGT and RF1Vanilla ship none), 13,005 decoded bone names were compared with all `.gmt`/`.vrl`/`.mts` member basenames in the same corpora: only 2 matches (chance level). Bone names are internal node labels (`_END`, `MAIN`, `FCHAIN`, ...), not mesh references; no cross-reference validator applies. Full-tier corpus-fact regression test.

- **TDF numeric bounds**: `TDF_NUMERIC_BOUNDS` covers 17 surface grip/bump fields from all 203 local `.tdf` files across ten corpora (roads 0.7–1.04 dry / 0.7–0.8 wet, rumble 0.64–0.99 dry, bump amplitudes 0–0.1, lengths 0–54). Full-tier regression test.

- **CAM numeric bounds**: `CAM_NUMERIC_BOUNDS` covers 14 scalar/vector fields from 258 GTR2/GTL/Race07 `.cam` files: FOV 1–102, clip planes 0.05–9700, color 0–249, size/center fixed at 1/0.5, mipmap bias -1..2, LOD multiplier 0.75–65536, rates 0..999 and shake magnitude 0..48. Full-tier regression test.

- **RCD numeric bounds**: `RCD_NUMERIC_BOUNDS` covers 19 driver-stat keys across 3,310 `.rcd` files in the full local corpus. Initial envelopes from game installs were too tight for generated/modded trees (`minracingskill=0.9`, `composure=0.01`, `crash=60.7`, `recovery=100.0`), so they were widened to the global observed range. Full-tier regression test passes.

- **CAM ControlPoint vs AIW waypoints (negative)**: `parse_cam_control_points()` extracts 290 XYZ ControlPoint triples from GTR2/GTL/Race07 `.cam` files with sibling AIWs. None lies within 2 m of any AIW waypoint (nearest examples 14–17 m), with or without the documented X/Z sign flip. ControlPoints are camera-path spline nodes, not waypoint references; full-tier corpus-fact regression test.

- **GEN numeric fields**: `.gen` mesh configs are rF1-era (272 files across ten corpora; none in GTR2/GTL installs). `LODIn` components are 0..350, `LODOut` 0..3000, and all 167 `ReflectPlane` values are unit 3-vectors with a zero fourth component. `validate_gen_numeric()` with full-tier regression test.

- **VEH numeric/reference scope**: the 371 rF1-era `.veh` files all carry the seven universal keys (`HDVehicle`, `Graphics`, `Sounds`, `Classes`, `Driver`, `Number`, `Team`). Only `Eyepoint` is truly numeric (100 triples, components -0.1..1.05); other "numeric" keys are text with embedded numbers (e.g. class years) and are not bounded. `validate_veh_numeric()` with full-tier test.

- **WAV trailing chunks**: `wav_chunks()` walks RIFF chunks and `validate_wav_chunks()` enforces fmt-first, exactly one data chunk, and a closed chunk-ID set: `fmt `, `data`, `PAD `, `LIST`, `fact`, `bext`, `LGWV`, `_PMX`, `DISP`, `cue `. Verified on sampled GTR2/GTL/Race07/Volvo files. Two edge cases handled: final odd-sized chunks may omit the word-alignment pad byte, and `cue ` chunks occur in some GTR2 sound effects. Full-tier regression test.

- **WAV header scope**: `wav_header()` / `validate_wav_header()` cover PCM (format 1) consistency: 2 channels or 1, 8/16-bit, sample rates 8k/11.025k/22k/22.05k/44.1k/48k, with block-align and byte-rate arithmetic verified on sampled GTR2/GTL/Race07/Volvo files. WAVE_FORMAT_MPEGLAYER3 (0x55) files are common in GTR2 (100/692 sampled) and GTL (1/553) — they are deliberately left opaque (no PCM arithmetic to check). Volvo's JCA WAVs require the explicit `volvo` key; the default key fails. Full-tier regression test.

- **SCR Move/Parent reference validation**: `parse_scr_move()` splits a `.scr` Move value into quoted actor and uppercase animation tokens. Across four rF1-era corpora, 1,177/1,177 actor references resolve to another Actor or archive member and 1,160/1,160 Parent references resolve to an Actor or `world`. The 1,170 animation tokens (`FRONT_JACK_UP`, `LOLLIPOP_UP`, ...) resolve to **no** `.anm` member or bone name (standalone-animation hypothesis negative); they are internal mesh sequence names. Full-tier regression test.

- **rF1-era GDB class-reference negative**: RF1Vanilla/F1C/F12002/NT2003 GDBs (81 files) contain no `SpecialClasses` or `Game Filter` sections at all — they use `Filter Properties = ...` instead. The 154 tokens found are season/event filters (`2006`, `nscrs`, `srgrandprix`, `owchallenge`), and **0/154** match Classes/Categories tags declared in the 479 local `.veh`/`.hdv` files. No cross-format class validator applies; full-tier corpus-fact regression test added.

- **GDB SpecialClasses resolution**: `parse_gdb_class_blocks()` extracts `SpecialClasses` / `SpecialClassesShort` block keys; 112/117 SpecialClasses keys (95.7%) resolve to local `.car` class tags across 252 event files. All five misses come from the DLC file `Race07Complete/SIM_OFFICIAL_VENOM.gdb` (`WTCC_2007`, `F3000`, `FBMW`, `RAD`, `Caterham` — classes not shipped in the install), and the same five recur in its `SpecialClassesShort` block (3/8 resolve). Full-tier regression test; no strict validator promoted.

- **GDB filter class resolution**: across 252 GTR2/GTL/Race07 event `.gdb` files, 163/166 filter class tags (98.2%) resolve to `Categories`/`Classes` tags declared by local `.car` files. Three misses are content/type gaps: `SIM_FALC` (GTL `Cup_DAG.gdb`), `SIM_ELI` (GTL `Cup_DAG2.gdb`), and `WTCC_2007` (Race07 `WTCC_2006_OFFICIAL.gdb`). Full-tier regression test; no strict validator promoted because the misses are legitimate content gaps.

- **SCN reference resolution (partial)**: across 132 MASFile references in RF1Vanilla/F1C/F12002/NT2003 scene scripts, 131 (99.2%) resolve to a local archive; the sole miss is `F3.mas` from `RF1Vanilla/Vview.scn`. SearchPath entries are largely stale: only 13/83 resolve to an existing directory, almost all misses being NT2003 `SEASON03\...` paths (no `Season03` directory ships). Full-tier regression test locks in both rates; no SearchPath validator promoted because the missing directories are content gaps.

- **TRK reference resolution**: `parse_trk_refs()` extracts MASFile/MeshFile basenames; across 152 GTR2/GTL/Race07 track scripts all 293 MASFile refs and 140,120/140,123 MeshFile refs (99.998%) resolve to local files or archive members. The only misses are three Race07 Hockenheim layouts referencing an absent `3d_l_people48.gmt` crowd mesh. Full-tier regression test.

- **CAM ActivationRadius semantics (partial)**: across 1,153 cameras in GTR2/GTL/Race07Complete every `ActivationRadius` is a positive integer (635 multiples of five). It is **not** a sphere around the camera position: only 1% of non-sentinel cameras have `|ActivationLocation − AIW camera position| <= radius` (distances up to 7,314 vs radii 4–805), and correlation with `|ActivationLocation|` is only 0.098. The deactivated-camera sentinel (FLT_MAX location, radius 1) remains the only confirmed semantic; no new trigger rule promoted.

- **`.cin`/`.scr` script reference probe**: GTR2Steam, GTLSteam and Race07Complete ship zero `.cin`/`.scr` scripts (full-tier corpus fact test); these formats are rF1-era. In seven rF1-era corpora, 1,127/1,321 `.scr` Actor Mesh references (85.3%) resolve to archive member basenames; the 194 misses are dominated by pit-crew wheel variants (`lrwheelon.mts`, `rrwheeloff.mts`) not shipped as standalone members. Full-tier regression test asserts >80% resolution; the missing meshes are documented DLC/variant gaps, not a parser failure.

- **RaceRoomTheGame reference resolution (negative)**: the first RaceRoom install shows the same partial-audio pattern as RaceRoom2. All 8 `.aud` files decrypt with the JCA `volvo` key, but only **196/318** WAV references (61.6%) resolve locally — 122 references across **70 distinct missing basenames** (surface/skid sounds such as `gravel_skid_int.wav`, `dustcloud.wav`, `rain_ext.wav`). All 38 `.car` files decrypt but expose no standard HDVehicle/Graphics/Sounds references, so no `.car` validation applies. Together with the RaceRoom2 result, neither RaceRoom install supports a strict reference-resolution validator.

- **RaceRoomTheGame2 reference resolution (negative)**: all 14 `.aud` files decrypt with the JCA `volvo` key (matching its GMTs/shaders), but only **381/739** WAV references (51.6%) resolve to local files — 358 references over **196 distinct missing basenames** (surface/engine/skid sounds such as `rain_ext.wav`, `gravel_skid_int.wav`, `bmw_e90_2007_idle.wav`; `SafetyCar_BMW_e90.aud` lacks 99). Uppercase `.WAV` files are included in the scan, so this is a partial-install gap, not a parser failure. All 102 `.car` files decrypt but expose only 3 standard config references (3/3 resolve), too few to validate. Unlike the five corpora with validated resolution, this install cannot support a strict WAV-reference validator. No speculative rule promoted.

- **SCGT `.vrl` section payloads — earlier claim corrected**: the earlier note that the post-vertex sections are "not vertex-index lists" was based on sampling the wrong section (the first N*4 block is a flags array with constant value 15). The M*4 block at table index 10 is in fact a **vertex-index list**: all indices < N in 3,000/3,000 files. The two following M-float arrays are finite and bounded (|v| < 1e5) in 3,000/3,000 files and form plausible texture coordinates, but their exact UV semantics remain unproven (the second component can exceed 1, up to ~96, indicating tiling or a different axis). The N*4 region between the vertex block and the index list is now structurally decoded as 13 consecutive N-element arrays: blocks 0–7 all zero, block 8 constant 15, blocks 9–10 zero, block 11 a sorted vertex map starting at 0 with all values < M, and block 12 small per-vertex group IDs (<256) — all 3,000/3,000 on those bounds. Two `CONE10.VRL` copies are exceptions: their vertex map is not strictly increasing (2,998/3,000 strict) and three group IDs are zero; the validator tolerates these. Whether the group IDs are material indices remains unconfirmed.

`.vrl` coordinate semantics are now **corpus-supported (not strictly proven)** as per-corner texture coordinates: consecutive four-corner groups reuse at most two U and two V values in 75.3% of groups on average across 1,046 divisible-by-four files, vs 27.1% for randomly shuffled corners. Repeated vertex indices often carry different coordinates (only 23.5% of files have exactly one UV per index), consistent with texture seams. `simbin_text_tool.vrl_uv_quad_score()` exposes this calibrated score with a full-tier regression test; no per-corner semantic labels are asserted beyond UV-like behaviour.


## RaceGMT consumer trace via string xref — negative (2026-11-28)

Tried to locate the `RaceGMT\0` loader/consumer in `../Race07Complete/Race_Steam.exe`
(7,438,336 bytes, PE32 imagebase `0x400000`) with radare2, to follow triangle
column 4 through the decoder. The ASCII string is at file offset `0x3bd7e8`
(RVA `0x3bd7e8`, VA `0x7bd7e8`). Commands:
`r2 -q -c 'aa; axt @ 0x7bd7e8' ...` and the same with
`-e bin.relocs.apply=true`; both returned no xrefs. Searching the whole image
for the 4-byte VA `e8 d7 7b 00` found one occurrence at file offset `0x2d9e49`
(VA `0x6d9e49`), which `pd` decodes as a bogus `call 0x8d6e1a25` — it is
misaligned data, not a reference. Searching for the inline little-endian u64
magic `0x00544d4741436552` found zero occurrences. No decoder entry point was
identified within this bounded attempt; column 4 remains unassigned. A future
trace should start from file-I/O imports and follow buffer pointers rather than
string literals.

## HAT leaf triangulation is not strictly Delaunay (2026-11-28)

Hypothesis: the engine triangulates the height samples with a Delaunay
triangulation, so a pure-Python Delaunay generator could reproduce HAT leaves.
Tested the empty-circumcircle property directly rather than generating a mesh.
Decoded each 16-byte record as `(x, unknown, height, z)` at body offset 48 and
used the existing `hat_leaf_record_indices()` triples. For each sampled leaf
triangle, computed its circumcircle in `(x,z)` and searched nearby records via
a 20 m spatial hash grid (search radius capped at 10 cells / 200 m; triangles
with circumradius >150 m were skipped). A point strictly inside counts as a
violation (relative tolerance `1e-6` for cocircular points).

Seeded samples (300–600 leaves per file):

| HAT | records | leaves | empty circumcircle |
|---|---|---|---|
| 3ANDERSTORP | 27,357 | 48,427 | 91/300 (30.3%); 196/600 with seed 7 |
| 3Barcelona | 21,645 | 30,385 | 78/300 (26.0%) |
| 3Brno | 40,189 | 70,987 | 82/300 (27.3%) |
| Local-random control (3ANDERSTORP) | — | — | 15/600 (2.5%) |

So real leaves are far more locally optimal than random triples (≈12×) but
**only ~27–33% are Delaunay**. Strict Delaunay generation is rejected as a model
of the producer. The observed bisection-node grammar in the node stream is a
more plausible mechanism; any independent generator must reproduce that
hierarchy, not just geometric optimality. No generator was implemented from
this negative.

A first attempt without a circumradius cap exhausted memory (killed) on
near-collinear triangles whose circumcircle radius spanned millions of grid
cells; bounded search is required for any follow-up.

## HAT leaf odd floats track edge-midpoint heights (2026-11-28)

Following the negative Delaunay result, examined the non-index fields of the
34-byte leaf records in `3ANDERSTORP.hat`. Decoded offsets 0/4/8/12/16/20 as
six f32 values; offsets 4, 12 and 20 are consistently near the record heights
(around -2.08), while offsets 0, 8 and 16 are frequently zero or have
extreme magnitudes. For each leaf, took the three indices via
`media_tool.hat_leaf_record_indices()`, read each indexed 16-byte record's
height (word 2), and formed the three pairwise averages. A seeded sample of
1,000 leaves matched all three odd floats within `1e-3` in 910 cases; a
control pairing each leaf with a random triple matched 6/1,000. Tolerance
sweep on a fresh seed: `1e-2` 1,922/2,000, `1e-3` 1,828/2,000, `1e-4`
520/2,000, `1e-5` 64/2,000 — approximate, not exact. Tested but rejected:
equality with the indexed vertex heights (11/3,000 within `1e-5`), record
word 1 (0/1,000), and even-float equality with edge-midpoint x/z (0/1,000).

Interpretation: the producer likely caches midpoint heights of a triangle
about to be bisected. This supports a bisection-based generator but does not
yet reproduce node ordering or split criteria.

## Whole-game driver parallelization — implemented (2026-11-28)

`race07_whole_game.convert_game()` was a single-process sequential loop over
items; refresh time is dominated by per-item JCA decryption, GMT parsing and
archive writing. Naive threading is unsafe: `AssetIndex._hashes` is lazily
mutated, `manifest.json` and `asset-cache.json` are written by the converting
process, and `race07_to_gtr2._TARGET_INDEX` is module-global state.

Implemented design: the parent owns discovery, resume filtering,
`context_version()`, both asset caches and the manifest. `--jobs N` (default
1, clamped to 1..4) selects a bounded `ProcessPoolExecutor`; `jobs=1` keeps the
in-process path. The parent builds the `AssetIndex` pair once and publishes it
in `_WORKER_INDEXES` before forking, so workers inherit the read-mostly
indexes copy-on-write; each writes only its own `Locations/<name>` or
`Teams/<name>` tree and returns `(manifest entry, report, validation, hash
updates)`. The parent merges hashes, saves the asset cache exactly once and
rewrites `manifest.json` atomically (`os.replace`) after each completed
future. Results are collected by discovery index, so report ordering is
identical for every job count.

Memory finding: the first implementation had each worker call
`_build_indexes()` itself, rebuilding the ~2.75 GB target-archive index per
process. A full 100-item `--jobs 4` run was killed by the global OOM killer
(four workers at ~5.6 GB RSS each). Fork inheritance removes the duplicated
indexes; a bounded five-item `--jobs 4` run then finished with 0 errors at
~2.8 GB RSS per worker (mostly shared copy-on-write pages).

Verification (real corpus, two cars Amazon + BMW_2002, fresh output trees):
`--jobs 1` 40.6 s wall, `--jobs 2` 28.4 s, `--jobs 4` 28.8 s; 2 converted, 0
invalid, 0 errors in all three. Output trees byte-identical; reports identical
after normalising the output path and `duration_s`; manifests identical after
dropping `converted_at`. A synthetic two-car regression asserts exactly one
`AssetIndex.save_cache()` call per run and full sequential/parallel
equivalence. Scratch now lives on `/home` (116 GB free), so the old `/tmp`
disk guard no longer applies; jobs stay capped at 4 to bound memory and I/O.

## Coverage expansion batch (2026-11-28)

A bounded, diverse batch selected four tracks (`Brands_Hatch_2010`,
`Imola_2007`, `MidOhio`, `Valerbanen`) and four cars (`Charger`,
`Corvette_74`, `Formula_Master`, `Volvo_C30`); substring matching also picked
up `Charger_Race`, so nine items were converted at `--jobs 2` in 236.5 s with
0 invalid items and 0 errors. Mesh coverage rose from 10,772 to 14,764 and
RaceGMT from 175 to 463.

Failure clustering found no converter defects:

- **Unresolved textures:** MidOhio reports `cone.dds`, `logored.dds`,
  `stlit.tga` and `ptlit.tga`. A case-insensitive scan of both Race07Complete
  and GTR2Steam found **zero** copies of any of them, so they are genuinely
  absent content, not resolution failures.
- **Physics power warnings:** `Charger_Race` derives 525 hp from its source
  `.eng` while the converted `.car` inherits `Horsepower=425` from the GTR2
  template; `Caterham` shows the same pattern (200 derived vs 260 declared).
  The source trees carry no declared horsepower, so the template value is the
  only one available. The derived figure is an advisory estimate — it should
  not overwrite template values without authoritative data.
- **Tire radius:** `Volvo_C30` ships no `.tyr` and has no unique shared
  `TireBrand` match, so the checker's "missing/invalid tire radius" is a
  genuine source data gap.

## Full 100-item run and JCA media-recognition defect (2026-11-28)

The first complete `race07_whole_game.py` pass over all 100 discovered items
(`--jobs 2`, 3248 s) converted 98 with 0 exceptions. The only two invalid items
were tracks whose converted `.gtr` contained a JCA-wrapped member:

- `CrownePlazaRaceway/MARSHAL1.BMP`
- `Sturup/stretlight.tga`

Both decrypt cleanly with the default JCA key: the plaintext of the first
starts with the BMP `BM` signature, and the second is a colour-mapped TGA
(image type 1, 8 bpp, 64x128). `media_tool._looks_like_media()` recognised
neither — it only checked DDS/RIFF, true-colour/greyscale TGA types 2/3/10 and
GMT magic — so `_decrypt_jca()` returned the wrapped bytes unchanged and the
track validator correctly reported `encrypted member ...`.

Fix: `_looks_like_media()` now also accepts a plausible `BM` header and
colour-mapped TGA types 1/9 with valid width, height and pixel depth (the
strict header requirements keep wrong JCA keys from producing false
positives). A targeted re-conversion of both tracks then produced 2/2 valid
items with 0 failures. The full refreshed manifest is being regenerated under
the new pipeline fingerprint.

## HAT generator v2 from AIW terrain (2026-11-28)

Producer/consumer evidence for using AIW waypoints as HAT terrain samples:

- On three matched GTR2 pairs (`3ANDERSTORP`, `3Brno`, `3Barcelona`), the median
  distance from an AIW waypoint to the nearest HAT record in `(x,z)` is 3.6,
  6.8 and 4.8 m respectively (p90 7.1, 9.5, 6.1 m) — waypoints lie inside the
  HAT sample field, not in an unrelated coordinate space.
- AIW `wp_pos.y` correlates with the height of that nearest record (Pearson
  r = 0.97, 0.93, 0.63), but with a different constant offset per track
  (median `AIW.y - HAT.h` = -0.76, +23.70, +5.73 m). Heights are usable after
  fitting a per-track offset.

Implemented in `media_tool.py`:

- `hat_samples_from_aiw()` parses `wp_pos`, deduplicates by `(x,z)` and linearly
  densifies consecutive waypoints (default 4x) so triangle edges approach the
  1-2 m scale of real leaves.
- `hat_adjacent_triangles()` builds triangles from pairs of the 6 nearest
  samples when the third edge is short (ratio 2.0), deduplicates and caps by
  anchor with a remainder fill — even-spaced subsampling was measured to drop
  shared-edge fraction from 0.656 to 0.202, so it was rejected.
- `generate_hat_from_aiw()` optionally fits the height offset against the
  template's record table (bounded to 200 waypoints), then calls
  `generate_hat_skeleton()`. The skeleton generator now supports polygon and
  record counts that differ, as real HATs have ~1.8 leaves per record.
- `hat_triangle_stats()` and `hat-generate-from-aiw` expose the comparison
  metrics and a CLI path.

Measured comparison (generated at default settings vs real, same tracks):

| Track | shared edges (gen/real) | depth median | perimeter p50 | perimeter p90 | leaves / records |
|---|---|---|---|---|---|
| 3ANDERSTORP | 0.732 / 0.802 | 13 / 14 | 7.77 / 8.51 | 10.65 / 43.84 | 20,000 / 4,453 vs 48,427 / 27,357 |
| 3Brno | 0.741 / 0.832 | 13 / 15 | 7.88 / 11.72 | 12.82 / 42.24 | 20,000 / 5,213 vs 70,987 / 40,189 |
| 3Barcelona | 0.716 / 0.683 | 13 / 14 | 7.87 / 11.16 | 10.76 / 35.73 | 20,000 / 4,897 vs 30,385 / 21,645 |

All three generated HATs pass `validate_hat()` (framing, counts, GMT-style leaf
adjacency) and serialize byte-exactly. Interpretation: the generator is
**structurally valid and distributionally plausible in median perimeter, depth
and adjacency**, but not semantically equivalent. It samples only the racing
line (no lateral/off-track terrain), caps leaves at 20,000 and lacks the
long-triangle tail (p90 ~11-13 m vs ~36-44 m real). The midpoint cache remains
a strong hypothesis implemented as endpoint averages, not an exact decoder.
No in-game acceptance claim is made.

## Research backlog / candidate next tasks (2026-11-28)

Brainstormed at session close; none started, listed in priority-independent
order so a fresh session can pick one. Duplicated in `docs/status-handoff.md`.

1. **Wire HAT v2 into the Race07 converter for tracks lacking a HAT — done
   (opt-in).** `race07_to_gtr2.py --generate-hat` and
   `race07_whole_game.py --generate-hat` now match same-layout stock GTR2 HATs
   and write validator-clean payloads named after the TRK stem (25 layouts;
   structural only, not in-game accepted). Default remains off; see
   `CHANGES.md` 2026-11-30. Item 2 below (lateral coverage) is still open.
2. **Lateral terrain coverage for HATs.** v2 samples only the racing line; use
   `wp_width`/`wp_perp` and neighbouring waypoint elevations, or transfer
   stock HAT heights via `hat_transfer_heights()`, to fill off-line areas and
   approach the real long-triangle tail (p90 36-44 m vs 11-13 m generated).
3. **Reproduce the HAT split criterion.** The bisection recursion
   (`GTR2.exe 0x45b1d0`) and branch nibble byte are decoded; infer how the
   producer chooses splits, aiming to reproduce leaf ordering and the p90
   tail rather than only the median/adjacency distribution.
4. **Systematic physics comparison across the converted fleet.** Run
   `vehicle_physics_checks.compare(source, converted)` for all 33 cars and
   classify template-key gaps (7 current advisory warnings: derived vs
   declared horsepower, one missing `.tyr`) before deciding whether any
   values can be safely transferred.
5. **Full-corpus unresolved-reference triage.** Cluster the 78 distinct
   basenames (99 refs) by track and extension, checking alternate archives and
   casing. Resolve `metal.dds` only with unique contextual material evidence;
   it has multiple distinct payloads in GTR2 archives.
6. **Apply the parallel-driver pattern elsewhere.** `batch_convert.py` and
   corpus-wide validators could use the same parent-owned / fork-inherited
   `ProcessPoolExecutor` design with the 4-job cap and atomic result writes.
7. **Metamorphic HAT regressions.** Perturb AIW heights/positions and assert
   midpoint fields, shared-edge fraction and validator invariants; use seeded
   rotating samples across layouts.
8. **Per-run deltas in the cumulative report.** `conversion-report.json`
   accumulates results; add a diff against the previous run so bounded
   batches automatically highlight newly introduced failures.
9. **Runtime acceptance on the external GE-Proton rig.** If a native-Windows
   or Vulkan-capable host becomes available, follow
   `docs/wine-runtime-guide.md` and `topics/external-linux-runtime-notes.md`
   for the first genuine geometry-loading test. All local renderers are
   exhausted; do not claim in-game acceptance from offline validation.

### 2026-11-29 update to the backlog

- Item 2 is **narrowed negatively**: HAT records reach 4–11× `wp_width` from the
  AIW line at p90 and only 15–29% are inside one width, so ±`wp_width` sampling
  cannot reproduce the terrain field; off-line heights at much wider extent are
  required and are not present in AIW.
- Item 3 is **partly answered**: long leaves are not a shallow-tree artifact —
  they occur at the modal depth with p90 perimeter 36–44 m — so the tail needs
  distant sample positions rather than a different split depth. Branch u32
  words are not counts or bounds.
- Item 4 is **done**: 33/33 cars preserve torque curves, gear pools and selected
  ratios; the 7 warnings are template placeholders / a missing source tire.
- Item 5 is **done for 55 of 99 refs**: stem-tolerant lookup cut unresolved refs
  to 44 (41 basenames). The remaining 44 have no unique source or shared-texture
  payload; source archives contain none of them. `metal.dds` still needs unique
  contextual evidence.
- Item 9 in `docs/status-handoff.md` (GTL whole-game driver) is **done**: 11/11
  locations; the rF1 driver also covers 10/10 GameStockCar locations.
- New candidate tasks recorded during the session: evidence-driven material
  prefix adaptation (263 rF1 / 89 GTL / 5 GSC advisory names); format-specific
  support for VolvoTheGame (ANI/HAT/TRK conventions) and Automobilista (no SCN
  files); and a detailed resumption record in `docs/status-handoff.md`.


## 2026-12-01 small format-audit evidence

- **GMT f0 preservation sample (Race07):** compared 20 sampled GMTs from stale
  `${TMPDIR:-/tmp}/opencode/race07_whole/Locations` against matching Race07 source GMTs
  (same mesh count). Result: **0 f0 mismatches** across all meshes in the
  sample. Evidence supports f0 preservation in the conversion pipeline; sample
  only, not an exhaustive proof.
- **HAT leaf tail selector full-stock scan:** scanned all 34 GTR2Stock `.hat`
  files (1,830,182 leaves, parse_hat_node_stream). 16-bit tail word at leaf
  offset 32 has 10 distinct values: 7 (47.00%), 0 (19.02%), 10 (15.40%),
  8 (10.18%), 1 (6.82%), 2 (0.57%), 3 (0.34%), 5 (0.32%), 11 (0.26%),
  4 (0.08%). Values 4/5 appear in 17 files (Magny/Monza/Spa/Dubai/Valencia/
  Imola/Zhuhai variants). This extends the earlier 149,799-leaf/8-value report;
  selector remains a small surface/material domain, 104-byte entry contents
  unidentified.
- **HAT branch nibble byte (control 0/1/2 extra byte) full-stock scan:** scanned
  34 GTR2Stock HATs, 1,093,014 branch nodes. 14 distinct extra-byte values total.
  Control 0 (8 values): 112,7,97,22,37,52,67,82 (low nibbles 0-7, high nibbles
  0-7). Control 1 (6 values): 225,195,210,150,180,165 (low nibbles 1-6, high
  nibbles 9-14). Control 2: **0 occurrences** in all 34 files. Strong small-domain
  structure; semantics still unassigned (not counts/bounds per prior negative).
- **HAT branch extra-byte correlation (2026-12-01, same 34-file scan):** control 0
  values satisfy hi+lo==7 (0x07,0x16,0x25,0x34,0x43,0x52,0x61,0x70); control 1
  satisfy hi+lo==15 (0x96,0xA5,0xB4,0xC3,0xD2,0xE1). Left/right subtree leaf
  counts, max depths, and balance ratios are similar across extra values (mean
  balance ~0.14-0.16; left/right means close for all values). No simple
  leaf-count/depth/balance discriminator found; semantics remain unassigned.
- **HAT branch first/second u32 vs extra byte (2026-12-01, same scan):** branch
  node first/second u32 means/ranges overlap heavily across all control 0/1 extra
  values (means ~2.23e9-2.31e9, min often 0, max ~3.30e9-3.31e9). No simple
  first/second-u32 discriminator by extra/hi/lo/control observed.
- **HAT branch extra-byte vs child record extents (2026-12-01, same scan):**
  mapped leaf record indices to 16-byte record coords (offsets 0/8/12 as used by
  existing HAT code). Child/union x,z,y extents vary across extra values but show
  no simple discriminator by extra/hi/lo/control (x-dominance ~0.995-0.999 for all
  groups; mean extents overlap). Semantics remain unassigned.
- **HAT branch extra-byte vs split axis/side (2026-12-01, same scan):** tested
  child bounding-box separation (L<R/R<L/overlap) on x,z,y by control/extra. Most
  nodes overlap on all axes; separated cases exist but do not form a clean
  hi/lo-as-axis/side mapping (e.g. control 0 extra 112 has notable y L<R count,
  control 1 extras show some y R<L tendency). Negative for simple axis/side flag
  hypothesis; semantics remain unassigned.
- **HAT branch extra-byte vs record-index ordering (2026-12-01, same scan):**
  compared left/right subtree record-index min/max/mean by control/extra. Most
  ranges overlap. Control 0: left-mean < right-mean fraction 0.112-0.254 across
  extras (right-biased). Control 1: fraction increases monotonically with extra
  (150->0.372, 165->0.431, 180->0.488, 195->0.553, 210->0.643, 225->0.703), with
  separated L<R counts rising and R<L falling. Observed correlation only; no
  causal/decoder claim.
- **HAT branch extra-byte vs index-range partition point (2026-12-01, same scan):**
  normalized left/right subtree mean indices within union index range. Control 1:
  lnorm decreases 0.555->0.420 and rnorm increases 0.456->0.592 as extra
  150->225 (bnorm ~0.505 stable). Control 0: lnorm 0.585->0.632, rnorm
  0.422->0.377 as extra 7->112 (bnorm ~0.502-0.503). Observed correlation with
  partition bias/ordering; semantics remain unassigned.
- **HAT branch first/second u32 as split threshold (2026-12-01, same scan):**
  per-node Pearson correlation of first/second u32 with lnorm/rnorm is near zero
  (control 0 |r|<=0.008, control 1 |r|<=0.050); first/second fall within the
  node's union record-index range in only 0.0024-0.0036% of nodes. Negative for
  simple record-index split-threshold hypothesis.


## 2026-12-02 HAT extra-byte partition probe (read-only, negative)

New statistic tested on all 34 stock GTR2 HATs (1,093,014 branch nodes): for
each branch, the midpoint of the gap between left/right child **record-index
ranges**, normalized into their union range, plus the normalized left/right
child index means and the union span, grouped by `(control, extra byte)`.

- Gap midpoint median is **0.500 for every one of the 14 observed
  (control, extra) groups** (gap sd 0.088-0.222); it carries no split-position
  information. Median union span is 171-194 records across all groups.
- Normalized left/right child means reproduce the earlier observed smooth
  ordering: control 1 left-mean falls 0.545 -> 0.442 as the extra byte rises
  150 -> 225 (right-mean rises 0.476 -> 0.588); control 0 left-mean rises
  0.583 -> 0.632 as extra falls 7 -> 0. This is still an observed correlation,
  not a decoder — no simple formula from the nibble pair to the partition was
  found, and subtree leaf-count medians are ~5 for all groups.
- Implication: the extra byte is not a direct record-index split threshold or
  gap fraction. Its two nibbles (hi+lo == 7 or 15) remain semantically
  unassigned; producer-side evidence is still required. No code change.


## 2026-12-02 GMT f0 no-wrap slice (read-only, signal not decoder)

Bounded sample: 78 stock GTR2 location archives, 25,878 mesh markers, of which
**20,726** have a preceding mesh with `vertex_count < 256` (so the known
1..4 offset signal cannot be a mod-256 wrap artifact). Grouping by
`(prev_vertex_count - f0_byte0, prev_vertex_count - f0_byte2)`:

- Both offsets in 1..4 rise to **89.7%** (from the previously reported 84.6%
  on all meshes), consistent with a small non-wrapped subtraction but still
  not an exact rule.
- Top pairs: `(2,1)` 48.4%, `(1,4)` 20.2%, `(1,2)` 9.8%; no pair exceeds 50%.
- New conditional signal: the pair distribution depends on `prev_vertex_count
  mod 16`. `(1,4)` occurs in 37.4% of meshes whose previous vertex count is
  `0 mod 16` and 30.7% at `4 mod 16`, but only 1.7-11% for most other classes;
  `(2,1)` peaks at `6 mod 16` (80.6%) and `2 mod 16` (71.4%). Material index
  mod 4, stream3 presence, current vertex count and extra-block presence are
  much weaker selectors. This suggests a vertex-buffer alignment/rounding
  dependency, but no exact formula from the tested residues was found.
- Conclusion: still a corpus signal, not a decoder; producer/consumer evidence
  is required. No code change.


## 2026-12-02 RaceGMT column 4 joint linear fit (read-only, negative)

On the 48 decodable `PEOPLE_STAND_01` records, fitted column 4 jointly against
`perp = -cos*x + sin*y`, world x/y/z, texture U and an intercept (least
squares, stdlib). Best max error was **0.198** (MAE 0.091), barely better than
the earlier single-feature 0.245 and still far from exact; coefficients were
large and unstable because U/perp are collinear with x/y. Adding per-group
intercepts (5 groups) made the max error worse (0.575). No decoder follows;
this closes the "add more decoded coordinates to the linear fit" variant of
the already-rejected proxy family. No code change.


## 2026-12-03 Nice level default (RESOLVED 2026-12-15)

Investigate what is setting process nice level to 19 in tooling runs. Default
should be 10 when nice is not specified as a CLI arg; tooling should
automatically set nice level 10 for itself. No code change yet.

**Resolution (verified 2026-12-15):** `run_tests.py` already applies
`--nice` default 10 and `--ionice` class 3 through `apply_priority()` before
spawning workers, and `tests/test_run_tests_modes.py` asserts runner niceness
>=10. A direct Python check reports current niceness 10 (parent shell/process
may carry higher niceness, but runner default behavior matches the requirement).
No further change needed.
