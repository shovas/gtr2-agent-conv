# GSC shader family compatibility evidence audit (2026-12-01)

Read-only evidence audit. No remap/synthesis changes made.

## Scope

Requested 8 absent undefined GSC shader names (from prior archive scan): 
`L2BUMPSPECMAPT0SHADOW`, `L2BUMPSPECADDMULTT0`, `L2SPECULARMAPT0SHADOW`,
`L2DIFFUSET0REFLECT`, `L2CMAPSPECMAPADDGRAYSCALEREFLECTT0SHADOW`,
`L2CMAPADDALPHAREFLECTT0SHADOW`, `L2SPECULART0SHADOW`,
`L2DDIFDIFMASKMULTBUMPBUMPT0`.

## Local definition presence (negative)

- Archive scan (2026-12-01): 4,941 `.mas/.gtr/.gtl/.gfx` archives under
  `rfactortools2gtr2` tree; 0 member-data hits for these 8 names.
- Loose-file scan (2026-12-01): 4,216 `.fx/.fxh/.hlsl/.shader/.txt/.def` files;
  0 hits for these 8 names.
- Converted GSC output scan: 0 hits in `gsc_whole`, `gsc_whole_proto`,
  `project/hand_selected` for these 8 names.

## Current gsc_whole heuristic undefineds (byte scan, 2026-12-01)

Scanned `${TMPDIR:-/tmp}/opencode/gsc_whole` GMTs for `L[012][A-Z0-9_]+` shader-like tokens
not in `GTR2Steam/gfx.gtr` 143 ShaderName defs. Result: 7 names / 1463 instances.

| Name | Instances | Notes |
|---|---:|---|
| L1USEVERTEXONLY | 819 | Prior audit: engine/stage token present in stock GTR2 GMT materials; not a gfx ShaderName def. |
| L2BUMPSPECMAPT0MULT1MULT2CUSTOM | 486 | Known dominant unresolved; no exact GTR2 gfx def. |
| L2USEVERTEXPIXEL | 144 | Prior audit: engine/stage token present in stock GTR2 GMT materials. |
| L2SPECULART0XT1 | 7 | Real null-padded shader-name strings in GMT material data (7 raw occurrences: BrasiliaMesh PADDOCK5/COLLIDE/SHADOW, LondrinaMesh KART_BUILDING). gmt_format did not expose shader field in sampled parse. |
| L2BUMPSPECMAPT0MULT1CUSTOM | 5 | Real null-padded shader-name strings (5 occurrences: InterlagosMesh FENCEPOLEE04/WALL10/WALLA/WALLC01/WALLC02). |
| L2BUMPSPECMAPT0CUSTOM | 1 | Real null-padded shader-name string (BrasiliaMesh RADIOTOWER.GMT). |
| L0SCREENT0 | 1 | Real null-padded shader-name string (InterlagosMesh ROADSEAM02.GMT). |

Validation (2026-12-01): raw GMT byte context inspection confirmed all 14
small-count occurrences are null-padded shader-name strings in material records
(not random byte artifacts). `gmt_format.parse_gmt` does capture them in
`GmtMaterial.strings` (e.g. RADIOTOWER_FENCE includes `L2BUMPSPECMAPT0CUSTOM`),
but `GmtMaterial` has no dedicated `shader` field; the earlier sampled check used
`getattr(m,'shader','')` and therefore missed them. The byte-scan names are real
material shader references.

## Closest GTR2 gfx.gtr defs (name/structure evidence)

| Target | Closest gfx defs | Closest def evidence | Compatibility |
|---|---|---|---|
| L2BUMPSPECMAPT0SHADOW | L2BUMPSPECMAPT0, L2BUMPSPECT0 | L2BUMPSPECMAPT0: bump+spec map T0, NUMTEX 1, downgrade L1BumpSpecMapT0. No SHADOW variant. | No exact/compatible def evidence. |
| L2BUMPSPECADDMULTT0 | L2BUMPSPECMAPT0, L2BUMPSPECT0 | Same family, no ADD/MULT variant. | No evidence. |
| L2SPECULARMAPT0SHADOW | L2SPECULARMAPT0/XT1... | L2SPECULARMAPT0: spec map T0, NUMTEX 1,1. No SHADOW variant. | No evidence. |
| L2DIFFUSET0REFLECT | L2DIFFUSET0T1REFLECT, ... | L2DIFFUSET0T1REFLECT: reflective diffuse tex1+tex2, NUMTEX 2,4; different texture count/role than T0-only name. | No safe name-only remap. |
| L2CMAPSPECMAPADDGRAYSCALEREFLECTT0SHADOW | L2CMAPSPECMAPADDGRAYSCALEREFLECTT0, ... | Closest has cube/spec/add grayscale reflect T0, NUMTEX 1,1; target adds SHADOW suffix - no local def. | No evidence. |
| L2CMAPADDALPHAREFLECTT0SHADOW | L2CMAPADDALPHAREFLECTT0, ... | L2CMAPADDALPHAREFLECTT0: cube add alpha reflect T0, NUMTEX 1; no SHADOW variant. | No evidence. |
| L2SPECULART0SHADOW | L2SPECULARMAPT0/T0 family | L2SPECULART0: spec T0, NUMTEX 1,1; no SHADOW variant. | No evidence. |
| L2DDIFDIFMASKMULTBUMPBUMPT0 | (none close) | No close gfx def name. | No evidence. |

## L2BUMPSPECMAPT0MULT1MULT2CUSTOM stage-signature evidence (2026-12-01)

Read-only scan of staged `gsc_whole/Locations` converted GMTs (scratch output;
237 material matches sampled until 200+). No exact shader def found in scanned
GTR2/GTL/RF1/Race07/GSC archives or loose `.fx/.fxh/.hlsl/.shader/.txt/.def`
files.

| Materials | Stage 0 | Stage 1 | Stage 2 | Stage 3 |
|---:|---|---|---|---|
| 169 | `L0DIFFUSET0XT1` type 2, 0 tex | `L1DIFFUSET0XT1XT2` type 5, 0 tex | `L2BUMPSPECMAPT0MULT1MULT2CUSTOM` type 0, 0 tex | empty name, type 0, 2 tex refs |
| 68 | `L0DIFFUSET0` type 1, 0 tex | `L1DIFFUSET0` type 2, 0 tex | `L2BUMPSPECMAPT0MULT1MULT2CUSTOM` type 0, 0 tex | empty name, type 0, 2 tex refs |

Evidence is structural only; no safe GTR2-compatible remap/synthesis without
def/semantic compatibility proof.

## L1USEVERTEXONLY / L2USEVERTEXPIXEL stage-signature evidence (2026-12-01)

Read-only scan of staged `gsc_whole/Locations` (sampled up to 300/144 matches).
Both tokens are present in stock GTR2 GMT materials (not gfx.gtr ShaderName defs);
stage signatures observed in gsc_whole:

- `L1USEVERTEXONLY` (421 seen): commonly stage1 with `L0DIFFUSET0` + `TREESHADER` stage2 + empty stage3 tex (123 type 421373689, 84 type 407545593, 52 type 0/2 tex, 44 type 416786169...); also with `L2USEVERTEXPIXEL` stage2 (40) or `L2SPECULARMAPT0`/`L2DIFFUSET0`.
- `L2USEVERTEXPIXEL` (144 seen): mostly stage2 with `L0DIFFUSET0`/`L1USEVERTEXONLY` (101) or `L0NOLIGHTING`/`L1USEVERTEXONLY` (29); smaller variants with LERPT1/DIFFUSET0.

Evidence confirms they are real material-stage tokens in converted output; gfx-def absence is expected for engine/stage tokens.

## Small-count unresolved shader stage signatures (2026-12-01)

Read-only staged `gsc_whole/Locations` scan; gfx.gtr ShaderName def and stock
GTR2 GMT presence checked.

| Shader | Matches | In gfx defs | In stock GTR2 GMT | Stage signature(s) |
|---|---:|:---:|:---:|---|
| `L2SPECULART0XT1` | 7 | no | yes | `L0DIFFUSET0(1,0), L1DIFFUSET0(2,0), L2SPECULART0XT1(0,0), empty(0,2tex)` |
| `L2BUMPSPECMAPT0MULT1CUSTOM` | 5 | no | no | `L0DIFFUSET0(1,0), L1DIFFUSET0(2,0), L2BUMPSPECMAPT0MULT1CUSTOM(0,0), empty(0,2tex)` |
| `L2BUMPSPECMAPT0CUSTOM` | 1 | no | no | `L0DIFFUSET0(1,0), L1DIFFUSET0(2,0), L2BUMPSPECMAPT0CUSTOM(0,0), empty(0,2tex)` |
| `L0SCREENT0` | 1 | no | no | `L0DIFFUSET0XT1(2,0), L1DIFFUSET0XT1(4,0), L0SCREENT0(0,0), empty(0,2tex)` |

All are real material shader strings in converted GMTs; no safe GTR2-compatible
remap/synthesis without def/semantic evidence.

## Conclusion

No local shader definition evidence for the 8 requested names in scanned archives
or loose shader-def files. Closest GTR2 gfx defs differ by missing shadow/custom/mult
variants or texture-role/count; no safe remap/synthesis justified without
def-compatible semantic evidence. `L2BUMPSPECMAPT0MULT1MULT2CUSTOM` (dominant
gsc_whole unresolved) also has no local def; stage signatures recorded above.
