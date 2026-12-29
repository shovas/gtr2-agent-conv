# Volvo track material residuals (2026-12-29)

## Retrieval and scope

- Stock target: `../isimotor/GTR2Steam/gfx.gtr`, SHA-256
  `4a13d5f44113fce59171fdb4eabc9349c14ade6f8c63780bf42f4a708ea43010`.
  `mas_tool.read_archive()` plus `shader_stage_audit.parse_gfx_shaders()`
  finds 115 active `ShaderName` definitions. The latter reads GFX members;
  a stock GMT name census is incomplete as a shader-definition catalog.
- Volvo source/retained converted GMT comparison: decrypt source JCA GMTs with
  `raceroom_to_gtr2.decrypt_gmt`, then byte-compare the ten affected converted
  GMTs. All ten compared bytes match. Original report:
  `../gtr2-project-archive/conversion-reports/tracks/volvo_full_closure_audit_20261227.json`.
  Gothenburg's exact 854 package-member hashes also match the archived Wine
  Level 5 registration for Volvo S60 #00003 + Gothenburg; that run reached
  Restart, rendered a nonblack drive frame, and produced live car telemetry.

## Material facts

| Source | Target definition / evidence | Assessment |
|---|---|---|
| Gothenburg `Models/SKYBOXI.GMT`, `HORIZONBKA`, material offset `0x60dc`, stage-0 field `0x6174`, `t1=(0,1)` and `BKA.DDS` | `DIFFUSE.GFX` SHA-256 `33be73f2…`, `L0SkyMapT0` at GFX member byte `0xf332` / line 2257; one `DiffuseMap` stage | Name is defined in stock GTR2; the previous full-closure report's `unproven` flag was a catalog omission. |
| Gothenburg `Models/water.gmt`, `WATER_3`, material offset `0xb1c`, stage-2 field `0xdc4`, `t3=(5,6)`; five `X*` GMT instances use the same material at offset `0x72c` | `BUMPMAP.GFX` SHA-256 `63a57480…`, `L2BumpCmapSpecMapT0` at member byte `0x6433` / line 900; roles `DiffuseMap, SpecularMap, BumpMap, CubeMap, Math, Math`. Source texture sequence: `SEA1`, `WATER_R`, `WATER_B`, `KALLES_CUBE`, `MATH`, `MATH`. | Name and six-slot shape are defined in stock target. Local water appearance was not isolated in the Wine screenshot. |
| Gothenburg `bannerScaffoldMeca01/02.gmt`, `MATERIAL #103884498`, material offset `0xd5a8`, stage-2 field `0xd850`, `t3=(2,1)`, `REK_SET2.DDS` | `L2DiffuseT0Reflect` is absent from stock `gfx.gtr`; `L2DiffuseT0` is structurally compatible but has no established reflection equivalence. | Keep the two occurrences unproven. A guessed name remap could lose reflection fidelity; require a targeted visual or exact shader equivalence discriminator before changing converter output. |
| Chayka `Models/grdr_fence_01.gmt`, material offset `0x14dcc`, stage-2 field `0x15074`, `t3=(5,3)` | Stock `SPECULAR.GFX` SHA-256 `d5800ed4…`, `L2SpecularT0` at member byte `0xc03` / line 119 expects `DiffuseMap, Math, Math`; source has `GRDR_FENCE_01.DDS, MATH, GRDR_FENCE_01.DDS`. Slot 7 image is at `0x1564c`. | Source-authored stage-sequence mismatch; source-decrypted/converted GMT bytes match. Swapping with slot 4 would disturb the L1 specular-power slot, so no safe reorder is established. Runtime effect unknown. |

All offsets above are **GMT or GFX member byte offsets**, not PE VA/RVA.
The two stock-defined names prove target catalog membership and texture-stage
shape, not pixel fidelity for those surfaces. The Gothenburg pit stall is
separate: the same track stalled both the converted Volvo and a stock Ferrari;
the Volvo completed a lap on stock Anderstorp. Do not infer that these shader
residuals caused the pit issue.

## Follow-up

The full-closure audit should union parsed stock `gfx.gtr` names with the
static/runtime catalog when `gfx.gtr` is available, and identify that provenance
in its report. Retain the two genuine residual classes above. A targeted
controlled render of water/scaffold/fence is a new question only if it can
discriminate a proposed mapping or visible defect; avoid repeating a generic
load smoke that already passed.
