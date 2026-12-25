"""Conservative, versioned GSC/Formula Truck stage shader compatibility map.

GTR2 material registration is name/template-driven.  Formula Truck (Reiza GSC
family) tracks use shader names at stage levels 0/1/2 that are absent from stock
GTR2 and from the runtime-proven converted GSC Velopark package.  Mapping is
data-driven, length-preserving (the fixed 64-byte shader-name field only), and
records a rationale + visual-fidelity caveat for every source->target pair.

The stock-GTR2 catalog below is the set of stage shader names observed in the
stock GTR2 track archives available in the standalone sandbox; the Velopark
catalog is the set observed in the E5 runtime-loaded converted Velopark
package.  Together they form the documented proven catalog used by the
full-closure audit.  Never fabricate a GTR2 template name: every map target is
checked to be in the proven catalog.

2026-12-18 introduced the 15-entry stage-2 map. 2026-12-18 extended it to all additional
unproven stage names encountered across the 26-layout Formula Truck corpus
(stage levels 0/1/2). 2026-12-18 entries carry exact material-shape checks (stage
tail pairs, active texture-record count and record gates); a mapped field is
patched only when the material shape matches a recorded source shape whose
target shape exists in the proven catalog.  Names/shapes with no defensible
proven target are listed as explicit residuals in UNMAPPABLE_STAGE_NAMES or
entry 'residual_shapes' notes rather than guessed.
"""
from __future__ import annotations

import json
import struct

import gmt_format
import gmt_layout

PROVEN_STAGE_CATALOG_VERSION = "stock-gtr2-plus-e5-velopark-20261224"
STAGE2_COMPAT_VERSION = "gsc-stage-compat-v2-20261218"
STAGE_COMPAT_VERSION = STAGE2_COMPAT_VERSION

STOCK_GTR2_STAGE_NAMES = (
    'L0CMAPT0', 'L0DIFFUSET0', 'L0DIFFUSET0LERPT1', 'L0DIFFUSET0T1',
    'L0DIFFUSET0XT1', 'L0NOLIGHTING', 'L0NONDIRECTIONALT0', 'L0SPECULART0',
    'L0SPECULART0XT1', 'L1BUMPSPECMAPT0', 'L1BUMPT0',
    'L1CMAPADDALPHAREFLECTT0', 'L1CMAPT0', 'L1DIFFUSET0', 'L1DIFFUSET0LERPT1',
    'L1DIFFUSET0T1', 'L1DIFFUSET0XT1', 'L1DIFFUSET0XT1T2',
    'L1DIFFUSET0XT1T2T3', 'L1DIFFUSET0XT1T2XT3', 'L1DIFFUSET0XT1XT2',
    'L1DIFFUSET0XT1XT2T3', 'L1NOLIGHTINGT0', 'L1SPECULARMAPT0',
    'L1SPECULART0', 'L1SPECULART0XT1', 'L1USEVERTEXONLY',
    # Defined as active ShaderName entries in stock GTR2 gfx.gtr
    # (DIFFUSE.GFX and BUMPMAP.GFX); not observed in the sampled stock track
    # archives, but real GTR2 shaders (RaceRoom 2 Imola uses them).
    'L1DIFFUSET0T1XT2',
    'L2BUMPSPECMAPT0', 'L2BUMPSPECT0', 'L2BUMPT0', 'L2BUMPT0XT1',
    'L2CMAPADDALPHAREFLECTT0', 'L2CMAPSPECMAPADDGRAYSCALEREFLECTT0',
    'L2CMAPT0', 'L2DIFFUSET0', 'L2DIFFUSET0XT1XT2', 'L2DIFFUSET0T1XT2XT3', 'L2DIFFUSET0XT1T2',
    'L2SPECULARMAPT0', 'L2SPECULARMAPT0T1', 'L2SPECULARMAPT0XT1',
    'L2SPECULARMAPT0XT1T2', 'L2SPECULARMAPT0XT1XT2', 'L2SPECULART0',
    'L2SPECULART0T1T2', 'L2SPECULART0XT1T2', 'L2SPECULART0XT1XT2',
    'L2USEVERTEXPIXEL',
)

VELOPARK_RUNTIME_PROVEN_STAGE_NAMES = (
    'ADVANCEDNONLINEDROADSHADER', 'ADVANCEDTREESHADER', 'DIFFUSEALPHASPEC',
    'DIFFUSEAOBUMPALPHASPEC', 'DIFFUSEBUMPALPHASPEC', 'DIFFUSEBUMPSPECR',
    'GRASSSHADER', 'GRASSVERGESHADER', 'L2BUMPCMAPSPECMAPADDALPHAREFLECTT0',
    'L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0', 'L2BUMPSPECMAPT0MULT1MULT2CUSTOM',
    'L2CMAPADDT0', 'L2CMAPSPECADDT0', 'L2CMAPSPECT0', 'L2DIFFUSET0XT1',
    'LINEDROADSHADER', 'SIMPLEROADSHADER', 'TREESHADER',
)

PROVEN_STAGE_NAMES = frozenset(
    STOCK_GTR2_STAGE_NAMES + VELOPARK_RUNTIME_PROVEN_STAGE_NAMES)


def _shape(tails, records, gates=None):
    """Canonical 2026-12-18 material shape: per-level stage tail pairs + records/gates."""
    return {
        'tails': [[int(a), int(b)] for a, b in tails],
        'records': int(records),
        'gates': ([int(g) for g in gates] if gates is not None
                  else [1] * int(records)),
    }


STAGE_COMPAT_MAP = {'DIFFUSENOFOG': {'target': 'L2DIFFUSET0',
                  'rationale': 'Nearest stock glow material GPITGLOWA uses L2DIFFUSET0 with the '
                               'same 3-tier 1/1/1 shape and 3 texture entries; 2026-12-18 first '
                               'candidate.',
                  'visual_fidelity': 'stock diffuse glow stage; no fog attenuation',
                  'levels': [2],
                  'shape': {'tails': [[1, 1], [2, 1], [0, 0]], 'records': 3, 'gates': [1, 1, 1]}},
 'L2LIGHTFLAREHEADLIGHTS': {'target': 'L2DIFFUSET0',
                            'rationale': 'Same 3-tier 1/1/1 shape (3 texture records) as stock '
                                         'diffuse glow materials; no stock light-flare template '
                                         'with matching slice count.',
                            'visual_fidelity': 'glow billboards render as diffuse, flare effect '
                                               'lost',
                            'levels': [2],
                            'shape': {'tails': [[1, 1], [2, 1], [0, 0]],
                                      'records': 3,
                                      'gates': [2, 2, 2]}},
 'DIFFUSEALPHAMASK': {'target': 'DIFFUSEALPHASPEC',
                      'rationale': 'Runtime-proven Velopark DIFFUSEALPHASPEC matches 3-tier 1/1/1 '
                                   'shape and alpha-diffuse role (crowd cutout).',
                      'visual_fidelity': 'alpha diffuse/spec kept; mask-specific behavior '
                                         'approximated',
                      'levels': [2],
                      'shape': {'tails': [[1, 1], [2, 1], [0, 0]],
                                'records': 3,
                                'gates': [1, 1, 1]}},
 'RZSHADOWSHADER': {'target': 'L2DIFFUSET0',
                    'rationale': 'Stock L2DIFFUSET0 matches 3-tier 1/1/1 shape (3 texture records) '
                                 'and is runtime-proven on stock tracks.',
                    'visual_fidelity': 'shadow planes render as diffuse dark surfaces',
                    'levels': [2],
                    'shape': {'tails': [[1, 1], [2, 1], [0, 0]], 'records': 3, 'gates': [1, 1, 1]}},
 'RZTS_FLAGANIMATION': {'target': 'DIFFUSEAOBUMPALPHASPEC',
                        'rationale': 'Runtime-proven Velopark stage with exact 3-tier 1/1/3 shape '
                                     'and 5 texture records for flag/crowd alpha-spec materials.',
                        'visual_fidelity': 'flag texture animation not reproduced; static '
                                           'alpha-spec',
                        'levels': [2],
                        'shape_targets': [{'target': 'DIFFUSEAOBUMPALPHASPEC',
                                           'shape': {'tails': [[1, 1], [2, 3], [0, 0]],
                                                     'records': 5,
                                                     'gates': [1, 18, 1, 1, 1]},
                                           'rationale': 'Runtime-proven Velopark stage with exact '
                                                        '3-tier 1/1/3 shape and 5 texture records '
                                                        'for flag/crowd alpha-spec materials.',
                                           'visual_fidelity': 'flag texture animation not '
                                                              'reproduced; static alpha-spec'},
                                          {'target': 'DIFFUSEAOBUMPALPHASPEC',
                                           'shape': {'tails': [[1, 1], [2, 3], [0, 0]],
                                                     'records': 5,
                                                     'gates': [1, 1, 1, 1, 1]},
                                           'rationale': 'Runtime-proven Velopark stage with exact '
                                                        '3-tier 1/1/3 shape and 5 texture records '
                                                        'for flag/crowd alpha-spec materials.',
                                           'visual_fidelity': 'flag texture animation not '
                                                              'reproduced; static alpha-spec'},
                                          {'target': 'DIFFUSEAOBUMPALPHASPEC',
                                           'shape': {'tails': [[1, 0], [1, 3], [0, 0]],
                                                     'records': 4,
                                                     'gates': [1, 1, 1, 1]},
                                           'rationale': '2026-12-18 full-corpus shape check: 206 flag '
                                                        'materials have the 4-record tails 1/0, '
                                                        '1/3 shape present in proven Velopark '
                                                        'DIFFUSEAOBUMPALPHASPEC.',
                                           'visual_fidelity': 'flag animation not reproduced; '
                                                              'static alpha-spec flag surface'}]},
 'RZGRASSSPRITES': {'target': 'DIFFUSEAOBUMPALPHASPEC',
                    'rationale': 'Runtime-proven Velopark stage with exact 3-tier 1/1/3 shape and '
                                 '5 texture records for grass-blade alpha sprites.',
                    'visual_fidelity': 'sprite-specific shader behavior simplified to alpha-spec',
                    'levels': [2],
                    'shape': {'tails': [[1, 1], [2, 3], [0, 0]],
                              'records': 5,
                              'gates': [1, 1, 1, 1, 1]}},
 'RZRUMBLESTRIP': {'target': 'DIFFUSEAOBUMPALPHASPEC',
                   'rationale': 'Runtime-proven Velopark stage with exact 3-tier 1/1/3 shape and 5 '
                                'texture records; rumble alpha/diffuse role.',
                   'visual_fidelity': 'rumble-strip specific effect simplified to alpha-spec',
                   'levels': [2],
                   'shape_targets': [{'target': 'DIFFUSEAOBUMPALPHASPEC',
                                      'shape': {'tails': [[1, 1], [2, 3], [0, 0]],
                                                'records': 5,
                                                'gates': [1, 1, 1, 1, 1]},
                                      'rationale': 'Runtime-proven Velopark stage with exact '
                                                   '3-tier 1/1/3 shape and 5 texture records; '
                                                   'rumble alpha/diffuse role.',
                                      'visual_fidelity': 'rumble-strip specific effect simplified '
                                                         'to alpha-spec'},
                                     {'target': 'L2SPECULARMAPT0XT1',
                                      'shape': {'tails': [[1, 4], [5, 3], [0, 0]],
                                                'records': 8,
                                                'gates': [1, 1, 1, 1, 1, 1, 1, 1]},
                                      'rationale': '2026-12-18 full-corpus shape check: 21 rumble-strip '
                                                   'materials have the 8-record tails 1/4, 5/3 '
                                                   'shape in proven L2SPECULARMAPT0XT1; the old '
                                                   '5-record alpha-spec target shape did not match '
                                                   'this variant.',
                                      'visual_fidelity': 'compact rumble-strip variant '
                                                         'approximated by proven specular-map XT1 '
                                                         'template; alpha/rumble behavior '
                                                         'simplified'}]},
 'TERRAINV2BASIC': {'target': 'L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0',
                    'rationale': 'Runtime-proven Velopark stage with exact 3-tier 1/1/6 shape and '
                                 '8 texture records for terrain v2 material.',
                    'visual_fidelity': 'terrain blend/normal map semantics approximated by '
                                       'stock-compatible stage',
                    'levels': [2],
                    'shape_targets': [{'target': 'L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0',
                                       'shape': {'tails': [[1, 1], [2, 6], [0, 0]],
                                                 'records': 8,
                                                 'gates': [1, 1, 1, 1, 1, 1, 1, 1]},
                                       'rationale': 'Runtime-proven Velopark stage with exact '
                                                    '3-tier 1/1/6 shape and 8 texture records for '
                                                    'terrain v2 material.',
                                       'visual_fidelity': 'terrain blend/normal map semantics '
                                                          'approximated by stock-compatible stage'},
                                      {'target': 'GRASSVERGESHADER',
                                       'shape': {'tails': [[2, 2], [4, 6], [0, 0]],
                                                 'records': 10,
                                                 'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]},
                                       'rationale': '2026-12-18 full-corpus shape check: 42 terrain-v2 '
                                                    'materials have the 10-record tails 2/2, 4/6 '
                                                    'shape present in proven Velopark '
                                                    'GRASSVERGESHADER (same '
                                                    'L0DIFFUSET0XT1/L1DIFFUSET0XT1 stage pair).',
                                       'visual_fidelity': 'terrain terrain-v2 blend approximated '
                                                          'by proven 10-record grass-verge '
                                                          'template; normal/terrain blend '
                                                          'semantics lost'}]},
 'TREESHADERBB': {'target': 'ADVANCEDTREESHADER',
                  'rationale': 'Runtime-proven Velopark tree stage with exact 3-tier 1/1/2 shape '
                               'and 4 texture records (tree clusters).',
                  'visual_fidelity': 'tree alpha/bb variant simplified to proven tree shader',
                  'levels': [2],
                  'shape': {'tails': [[1, 1], [2, 2], [0, 0]],
                            'records': 4,
                            'gates': [1, 1, 1, 1]}},
 'TREESHADERALT': {'target': 'ADVANCEDTREESHADER',
                   'rationale': 'Runtime-proven Velopark tree stage with exact 3-tier 1/1/2 shape '
                                'and 4 texture records (bush clusters).',
                   'visual_fidelity': 'alternate tree variant simplified to proven tree shader',
                   'levels': [2],
                   'shape': {'tails': [[1, 1], [2, 2], [0, 0]],
                             'records': 4,
                             'gates': [1, 1, 1, 1]}},
 'ADVANCEDNONLINEDROADSHADERV2': {'target': 'ADVANCEDNONLINEDROADSHADER',
                                  'rationale': 'Runtime-proven Velopark stage with exact 3-tier '
                                               '2/3/5 shape and 10 texture records; V2 suffix '
                                               'dropped.',
                                  'visual_fidelity': 'V2 tweaks approximated by proven non-linear '
                                                     'road shader',
                                  'levels': [2],
                                  'shape_targets': [{'target': 'L2BUMPSPECMAPT0',
                                                     'shape': {'tails': [[1, 1], [2, 5], [0, 0]],
                                                               'records': 7,
                                                               'gates': [1, 1, 1, 1, 1, 1, 1]},
                                                     'rationale': '2026-12-18 full-corpus shape check: '
                                                                  '1,238 V2-road materials have '
                                                                  'the 7-record tails 1/1, 2/5 '
                                                                  'shape present in proven '
                                                                  'L2BUMPSPECMAPT0; the old '
                                                                  '10-record advanced-road target '
                                                                  'shape did not match this '
                                                                  'variant.',
                                                     'visual_fidelity': '7-record V2 road variant '
                                                                        'approximated by proven '
                                                                        'bump/spec road template; '
                                                                        'non-linear road response '
                                                                        'simplified'},
                                                    {'target': 'ADVANCEDNONLINEDROADSHADER',
                                                     'shape': {'tails': [[2, 3], [5, 5], [0, 0]],
                                                               'records': 10,
                                                               'gates': [1,
                                                                         1,
                                                                         1,
                                                                         1,
                                                                         1,
                                                                         1,
                                                                         1,
                                                                         1,
                                                                         1,
                                                                         1]},
                                                     'rationale': 'Runtime-proven Velopark stage '
                                                                  'with exact 3-tier 2/3/5 shape '
                                                                  'and 10 texture records; V2 '
                                                                  'suffix dropped.',
                                                     'visual_fidelity': 'V2 tweaks approximated by '
                                                                        'proven non-linear road '
                                                                        'shader'}]},
 'LINEDROADSHADERV2': {'target': 'LINEDROADSHADER',
                       'rationale': 'Runtime-proven Velopark stage with exact 3-tier 2/3/5 shape '
                                    'and 10 texture records; V2 suffix dropped.',
                       'visual_fidelity': 'V2 tweaks approximated by proven lined road shader',
                       'levels': [2],
                       'shape_targets': [{'target': 'L2BUMPSPECMAPT0',
                                          'shape': {'tails': [[1, 1], [2, 5], [0, 0]],
                                                    'records': 7,
                                                    'gates': [1, 1, 1, 1, 1, 1, 1]},
                                          'rationale': '2026-12-18 full-corpus shape check: 76 V2 '
                                                       'lined-road materials have the 7-record '
                                                       'tails 1/1, 2/5 shape present in proven '
                                                       'L2BUMPSPECMAPT0; the old 10-record '
                                                       'lined-road target shape did not match this '
                                                       'variant.',
                                          'visual_fidelity': '7-record V2 lined-road variant '
                                                             'approximated by proven bump/spec '
                                                             'road template; lined-road response '
                                                             'simplified'},
                                         {'target': 'LINEDROADSHADER',
                                          'shape': {'tails': [[2, 3], [5, 5], [0, 0]],
                                                    'records': 10,
                                                    'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]},
                                          'rationale': 'Runtime-proven Velopark stage with exact '
                                                       '3-tier 2/3/5 shape and 10 texture records; '
                                                       'V2 suffix dropped.',
                                          'visual_fidelity': 'V2 tweaks approximated by proven '
                                                             'lined road shader'}]},
 'SIMPLEROADSHADERV2': {'target': 'SIMPLEROADSHADER',
                        'rationale': 'Runtime-proven Velopark stage with exact 3-tier 2/3/4 shape '
                                     'and 9 texture records; V2 suffix dropped.',
                        'visual_fidelity': 'V2 tweaks approximated by proven simple road shader',
                        'levels': [2],
                        'shape_targets': [{'target': 'L2BUMPSPECT0',
                                           'shape': {'tails': [[1, 1], [2, 4], [0, 0]],
                                                     'records': 6,
                                                     'gates': [1, 1, 1, 1, 1, 1]},
                                           'rationale': '2026-12-18 full-corpus shape check: 505 V2 '
                                                        'simple-road materials have the 6-record '
                                                        'tails 1/1, 2/4 shape present in proven '
                                                        'Velopark L2BUMPSPECT0 (same '
                                                        'L0DIFFUSET0/L1DIFFUSET0 stage pair); the '
                                                        'old 9-record simple-road target shape did '
                                                        'not match this variant.',
                                           'visual_fidelity': '6-record V2 simple-road variant '
                                                              'approximated by proven bump/spec '
                                                              'template; simple-road shading '
                                                              'simplified'},
                                          {'target': 'SIMPLEROADSHADER',
                                           'shape': {'tails': [[2, 3], [5, 4], [0, 0]],
                                                     'records': 9,
                                                     'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1]},
                                           'rationale': 'Runtime-proven Velopark stage with exact '
                                                        '3-tier 2/3/4 shape and 9 texture records; '
                                                        'V2 suffix dropped.',
                                           'visual_fidelity': 'V2 tweaks approximated by proven '
                                                              'simple road shader'}]},
 'ADVANCEDROADSHADERV2': {'target': 'L2BUMPSPECMAPT0MULT1MULT2CUSTOM',
                          'rationale': 'Runtime-proven Velopark stage with exact 3-tier 2/3/6 '
                                       'shape and 11 texture records; no closer stock template.',
                          'visual_fidelity': 'advanced road V2 details approximated; visual caveat',
                          'levels': [2],
                          'shape_targets': [{'target': 'L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0',
                                             'shape': {'tails': [[1, 1], [2, 6], [0, 0]],
                                                       'records': 8,
                                                       'gates': [1, 1, 1, 1, 1, 1, 1, 1]},
                                             'rationale': '2026-12-18 full-corpus shape check: 977 V2 '
                                                          'advanced-road materials have the '
                                                          '8-record tails 1/1, 2/6 shape present '
                                                          'in proven Velopark '
                                                          'L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0; '
                                                          'the old 11-record target shape did not '
                                                          'match this variant.',
                                             'visual_fidelity': '8-record advanced-road V2 variant '
                                                                'approximated by proven '
                                                                'bump/cube/specular-reflect '
                                                                'template; advanced-road layers '
                                                                'simplified'},
                                            {'target': 'L2BUMPSPECMAPT0MULT1MULT2CUSTOM',
                                             'shape': {'tails': [[2, 3], [5, 6], [0, 0]],
                                                       'records': 11,
                                                       'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]},
                                             'rationale': 'Runtime-proven Velopark stage with '
                                                          'exact 3-tier 2/3/6 shape and 11 texture '
                                                          'records; no closer stock template.',
                                             'visual_fidelity': 'advanced road V2 details '
                                                                'approximated; visual caveat'}]},
 'L2BUMPCMAPADDALPHAREFLECTT0': {'target': 'L2BUMPSPECMAPT0',
                                 'rationale': 'Stock/runtime-proven Velopark L2BUMPSPECMAPT0 '
                                              'matches exact 3-tier 1/1/5 shape and 7 texture '
                                              'records.',
                                 'visual_fidelity': 'cubemap+alpha-reflect variant simplified to '
                                                    'bump/spec template',
                                 'levels': [2],
                                 'shape_targets': [{'target': 'L2BUMPSPECMAPT0',
                                                    'shape': {'tails': [[1, 1], [2, 5], [0, 0]],
                                                              'records': 7,
                                                              'gates': [1, 1, 1, 1, 1, 1, 1]},
                                                    'rationale': 'Stock/runtime-proven Velopark '
                                                                 'L2BUMPSPECMAPT0 matches exact '
                                                                 '3-tier 1/1/5 shape and 7 texture '
                                                                 'records.',
                                                    'visual_fidelity': 'cubemap+alpha-reflect '
                                                                       'variant simplified to '
                                                                       'bump/spec template'},
                                                   {'target': 'L2BUMPSPECMAPT0',
                                                    'shape': {'tails': [[1, 4], [5, 5], [0, 0]],
                                                              'records': 10,
                                                              'gates': [1,
                                                                        1,
                                                                        1,
                                                                        1,
                                                                        1,
                                                                        1,
                                                                        1,
                                                                        1,
                                                                        1,
                                                                        1]},
                                                    'rationale': 'Stock/runtime-proven Velopark '
                                                                 'L2BUMPSPECMAPT0 matches exact '
                                                                 '3-tier 1/1/5 shape and 7 texture '
                                                                 'records.',
                                                    'visual_fidelity': 'cubemap+alpha-reflect '
                                                                       'variant simplified to '
                                                                       'bump/spec template'},
                                                   {'target': 'L2BUMPSPECMAPT0',
                                                    'shape': {'tails': [[2, 2], [4, 5], [0, 0]],
                                                              'records': 9,
                                                              'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1]},
                                                    'rationale': 'Stock/runtime-proven Velopark '
                                                                 'L2BUMPSPECMAPT0 matches exact '
                                                                 '3-tier 1/1/5 shape and 7 texture '
                                                                 'records.',
                                                    'visual_fidelity': 'cubemap+alpha-reflect '
                                                                       'variant simplified to '
                                                                       'bump/spec template'}]},
 'ADVANCEDRUNOFFNONLINEDROADSHADERV2': {'levels': [2],
                                        'target': 'L2BUMPSPECMAPT0',
                                        'shape': {'tails': [[1, 1], [2, 5], [0, 0]],
                                                  'records': 7,
                                                  'gates': [1, 1, 1, 1, 1, 1, 1]},
                                        'rationale': '2026-12-18 26-layout inventory: runoff road V2 '
                                                     'materials (21x Cascavel, 83x Interlagos; '
                                                     'L0DIFFUSET0/L1DIFFUSET0/stage-2) have exact '
                                                     'shape tails 1/1, 2/5 with 7 records; proven '
                                                     'L2BUMPSPECMAPT0 has the exact 7-record shape '
                                                     '(243 stock/Velopark catalog materials).',
                                        'visual_fidelity': 'nonlinear runoff V2 road response '
                                                           'approximated by proven bump/spec road '
                                                           'template; runoff-specific shading not '
                                                           'reproduced'},
 'AOBUMPSPECCUBEALPHAREFLECT': {'levels': [2],
                                'shape_targets': [{'target': 'GRASSVERGESHADER',
                                                   'shape': {'tails': [[2, 2], [4, 6], [0, 0]],
                                                             'records': 10,
                                                             'gates': [1,
                                                                       1,
                                                                       1,
                                                                       1,
                                                                       1,
                                                                       1,
                                                                       1,
                                                                       1,
                                                                       1,
                                                                       1]},
                                                   'rationale': '2026-12-18 inventory: Taruma '
                                                                'garage-floor '
                                                                'AO/bump/spec/cube/alpha-reflect '
                                                                'materials (3x, '
                                                                'L0DIFFUSET0XT1/L1DIFFUSET0XT1/stage-2) '
                                                                'have exact shape tails 2/2, 4/6 '
                                                                'with 10 records; proven Velopark '
                                                                'GRASSVERGESHADER has the exact '
                                                                'shape and same L0/L1 proven stage '
                                                                'pair.',
                                                   'visual_fidelity': 'garage-floor '
                                                                      'AO/cube/alpha-reflect '
                                                                      'surface approximated by '
                                                                      'proven 10-record '
                                                                      'grass-verge template; '
                                                                      'reflection semantics lost'},
                                                  {'target': 'L2BUMPCMAPSPECMAPADDALPHAREFLECTT0',
                                                   'shape': {'tails': [[1, 1], [2, 6], [0, 0]],
                                                             'records': 8,
                                                             'gates': [1, 1, 1, 1, 1, 1, 1, 1]},
                                                   'rationale': '2026-12-18 inventory: Londrina '
                                                                'building/window '
                                                                'AO/bump/spec/cube/alpha-reflect '
                                                                'materials (1x BUILDINGDWNDW; '
                                                                'L0DIFFUSET0/L1DIFFUSET0/stage-2) '
                                                                'have exact shape tails 1/1, 2/6 '
                                                                'with 8 records; proven Velopark '
                                                                'L2BUMPCMAPSPECMAPADDALPHAREFLECTT0 '
                                                                'has the exact shape and same '
                                                                'L0/L1 proven stage pair.',
                                                   'visual_fidelity': 'building '
                                                                      'AO/cube/alpha-reflect '
                                                                      'layers approximated by '
                                                                      'proven bump/cube/spec '
                                                                      'alpha-reflect template; AO '
                                                                      'layer not separately '
                                                                      'reproduced'}]},
 'DIFFUSEALPHASPECBUMPMAPSHADOWMAP': {'levels': [2],
                                      'target': 'DIFFUSEAOBUMPALPHASPEC',
                                      'shape': {'tails': [[1, 1], [2, 3], [0, 0]],
                                                'records': 5,
                                                'gates': [1, 1, 1, 1, 1]},
                                      'rationale': '2026-12-18 direct source scan: Salvador curb/road '
                                                   'materials (90x; '
                                                   'L0DIFFUSET0/L1DIFFUSET0/stage-2) have exact '
                                                   'shape tails 1/1, 2/3 with 5 records; proven '
                                                   'Velopark DIFFUSEAOBUMPALPHASPEC has the exact '
                                                   'shape and alpha/diffuse/bump/spec role.',
                                      'visual_fidelity': 'shadow-map projection part of the '
                                                         'material name is not reproduced; proven '
                                                         'alpha/bump/spec template used'},
 'DIFFUSEBUMPPARALLAXALPHASPEC': {'levels': [2],
                                  'target': 'DIFFUSEBUMPALPHASPEC',
                                  'shape': {'tails': [[1, 1], [2, 2], [0, 0]],
                                            'records': 4,
                                            'gates': [1, 1, 1, 1]},
                                  'rationale': '2026-12-18 inventory: parallax armco/building materials '
                                               '(Cascavel, Cordoba, Curitiba, Guapore, Interlagos; '
                                               'L0DIFFUSET0/L1DIFFUSET0/stage-2) have exact shape '
                                               'tails 1/1, 2/2 with 4 records; proven Velopark '
                                               'DIFFUSEBUMPALPHASPEC has the exact shape/stage '
                                               'pair and alpha/bump role.',
                                  'visual_fidelity': 'parallax offset omitted; alpha/bump/spec '
                                                     'diffuse role retained'},
 'GRASSSHADERALT': {'levels': [2],
                    'target': 'L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0',
                    'shape': {'tails': [[1, 1], [2, 6], [0, 0]],
                              'records': 8,
                              'gates': [1, 1, 1, 1, 1, 1, 1, 1]},
                    'rationale': '2026-12-18 direct source scan: Brasilia grass materials (4x '
                                 'OUTER26.GMT; L0DIFFUSET0/L1DIFFUSET0/stage-2) have exact shape '
                                 'tails 1/1, 2/6 with 8 records; proven '
                                 'L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0 has the exact shape and '
                                 'grass-detail bump/mix role is approximated.',
                    'visual_fidelity': 'alternate grass blend/detail shading approximated by '
                                       'proven bump/cube/specular-reflect template; grass-specific '
                                       'blend lost'},
 'GRASSSHADERSHAREDDETAIL': {'levels': [2],
                             'target': 'L2BUMPSPECMAPT0',
                             'shape': {'tails': [[1, 1], [2, 5], [0, 0]],
                                       'records': 7,
                                       'gates': [1, 1, 1, 1, 1, 1, 1]},
                             'rationale': '2026-12-18 direct source scan: Brasilia grass materials (4x '
                                          'OUTER26.GMT; L0DIFFUSET0/L1DIFFUSET0/stage-2) have '
                                          'exact shape tails 1/1, 2/5 with 7 records; proven '
                                          'L2BUMPSPECMAPT0 has the exact 7-record shape.',
                             'visual_fidelity': 'shared grass detail shading approximated by '
                                                'proven bump/spec template; grass-specific detail '
                                                'layer simplified'},
 'L0CMAPSPECT0': {'levels': [0],
                  'target': 'L0CMAPT0',
                  'shape': {'tails': [[3, 4], [7, 2], [0, 0]],
                            'records': 9,
                            'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1]},
                  'rationale': '2026-12-18 inventory: stage-0 cube+specular glass materials (Cascavel, '
                               'Goiania; 22x) have exact shape tails 3/4, 7/2 with 9 records; '
                               'proven L0CMAPT0 stage-0 template matches the exact shape and '
                               'cube-map role.',
                  'visual_fidelity': 'specular component merged into stock cube-map stage; glass '
                                     'specular highlights approximated'},
 'L0SCREENT0': {'levels': [2],
                'target': 'DIFFUSEALPHASPEC',
                'shape': {'tails': [[1, 1], [2, 1], [0, 0]], 'records': 3, 'gates': [1, 1, 1]},
                'rationale': '2026-12-18 direct source scan: Goiania people billboard materials (2x '
                             'TPEOPLE20.GMT PEOPLE.DDS; L0DIFFUSET0/L1DIFFUSET0/stage-2) have '
                             'exact shape tails 1/1, 2/1 with 3 records; proven Velopark '
                             'DIFFUSEALPHASPEC has the exact shape and alpha-diffuse billboard '
                             'role.',
                'visual_fidelity': 'screen/people billboard alpha diffuse kept via proven '
                                   'alpha-spec template; screen-specific numbering ignored'},
 'L0SPECULARMAPT0': {'levels': [0],
                     'shape_targets': [{'target': 'L0DIFFUSET0T1',
                                        'shape': {'tails': [[2, 4], [6, 5], [0, 0]],
                                                  'records': 11,
                                                  'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]},
                                        'rationale': '2026-12-18 inventory: 11-record stage-0 '
                                                     'specular-map variant (1x Goiania, 5 material '
                                                     'records context) has exact shape tails 2/4, '
                                                     '6/5 with 11 records; proven L0DIFFUSET0T1 '
                                                     'has the exact shape and level-0 template '
                                                     'role.',
                                        'visual_fidelity': 'specular-map stage approximated by '
                                                           'stock T1 diffuse template; exact '
                                                           'specular modulation lost'},
                                       {'target': 'L0SPECULART0XT1',
                                        'shape': {'tails': [[2, 4], [6, 3], [0, 0]],
                                                  'records': 9,
                                                  'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1]},
                                        'rationale': '2026-12-18 inventory: 9-record stage-0 '
                                                     'specular-map variant (1x Floripa) has exact '
                                                     'shape tails 2/4, 6/3 with 9 records; proven '
                                                     'L0SPECULART0XT1 has the exact shape and '
                                                     'specular level-0 role.',
                                        'visual_fidelity': 'specular-map stage mapped to proven '
                                                           'specular XT1 level-0 template; UV-set '
                                                           'details approximated'}],
                     'residual_shapes': [{'shape': {'tails': [[2, 4], [6, 6], [0, 0]],
                                                    'records': 12,
                                                    'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]},
                                          'count': 22,
                                          'reason': '22x Floripa shape tails 2/4, 6/6 with 12 '
                                                    'records has no exact target shape in the '
                                                    '64-name proven stock+Velopark catalog.'},
                                         {'shape': {'tails': [[2, 4], [6, 4], [0, 0]],
                                                    'records': 10,
                                                    'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]},
                                          'count': 2,
                                          'reason': '2x Floripa shape tails 2/4, 6/4 with 10 '
                                                    'records has no exact target shape in the '
                                                    'proven catalog.'},
                                         {'shape': {'tails': [[2, 4], [6, 1], [0, 0]],
                                                    'records': 7,
                                                    'gates': [1, 1, 1, 1, 1, 1, 1]},
                                          'count': 1,
                                          'reason': '1x Floripa shape tails 2/4, 6/1 with 7 '
                                                    'records has no exact target shape in the '
                                                    'proven catalog.'}]},
 'L1BUMPT0XT1': {'levels': [1],
                 'target': 'L1SPECULART0XT1',
                 'shape': {'tails': [[2, 4], [6, 3], [0, 0]],
                           'records': 9,
                           'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1]},
                 'rationale': '2026-12-18 inventory: stage-1 bump/XT1 materials (Cascavel, Floripa; 15x; '
                              'L0DIFFUSET0XT1/L1BUMPT0XT1/L2BUMPT0XT1) have exact shape tails 2/4, '
                              '6/3 with 9 records; proven L1SPECULART0XT1 has the exact '
                              'shape/level.',
                 'visual_fidelity': 'bump/XT1 stage approximated by proven specular XT1 stage; '
                                    'bump perturbation lost'},
 'L1CMAPLERPALPHAREFLECTT0': {'levels': [1],
                              'target': 'L1BUMPT0',
                              'shape': {'tails': [[1, 4], [5, 2], [0, 0]],
                                        'records': 7,
                                        'gates': [1, 1, 1, 1, 1, 1, 1]},
                              'rationale': '2026-12-18 inventory: Floripa window materials (3x; '
                                           'L0DIFFUSET0/L1CMAPLERPALPHAREFLECTT0/L2CMAPLERPALPHAREFLECTT0) '
                                           'have exact shape tails 1/4, 5/2 with 7 records; proven '
                                           'L1BUMPT0 has the exact shape/level in the proven '
                                           'L0DIFFUSET0/L1BUMPT0/L2BUMPT0 stock template.',
                              'visual_fidelity': 'cube-map lerp/alpha-reflect window effect not '
                                                 'reproduced; windows render with proven '
                                                 'bump-stage template'},
 'L1CMAPSPECT0': {'levels': [1],
                  'target': 'L1CMAPT0',
                  'shape': {'tails': [[3, 4], [7, 2], [0, 0]],
                            'records': 9,
                            'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1]},
                  'rationale': '2026-12-18 inventory: stage-1 cube+specular glass materials (Cascavel, '
                               'Goiania; 6x) have exact shape tails 3/4, 7/2 with 9 records; '
                               'proven L1CMAPT0 matches exact shape and level-1 cube-map role.',
                  'visual_fidelity': 'specular component merged into stock cube-map stage; glass '
                                     'specular highlights approximated'},
 'L1DIFFUSET0T1XT2': {'levels': [1],
                      'shape_targets': [{'target': 'L1DIFFUSET0XT1XT2',
                                         'shape': {'tails': [[2, 3], [5, 5], [0, 0]],
                                                   'records': 10,
                                                   'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]},
                                         'rationale': '2026-12-18 direct source scan: SantaCruz '
                                                      'helipad/road materials (66x; '
                                                      'L0DIFFUSET0XT1/L1DIFFUSET0T1XT2/LINEDROADSHADERV2) '
                                                      'have exact shape tails 2/3, 5/5 with 10 '
                                                      'records; proven Velopark L1DIFFUSET0XT1XT2 '
                                                      'has the exact shape and pairs with '
                                                      'L0DIFFUSET0XT1/LINEDROADSHADER.',
                                         'visual_fidelity': 'T1/XT2 ordering normalized to proven '
                                                            'XT1XT2 diffuse stage; road detail '
                                                            'response approximated'},
                                        {'target': 'L1DIFFUSET0XT1XT2',
                                         'shape': {'tails': [[2, 3], [5, 4], [0, 0]],
                                                   'records': 9,
                                                   'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1]},
                                         'rationale': '2026-12-18 direct source scan: SantaCruz road '
                                                      'materials (17x; '
                                                      'L0DIFFUSET0XT1/L1DIFFUSET0T1XT2/SIMPLEROADSHADERV2) '
                                                      'have exact shape tails 2/3, 5/4 with 9 '
                                                      'records; proven Velopark L1DIFFUSET0XT1XT2 '
                                                      'has the exact shape and pairs with '
                                                      'L0DIFFUSET0XT1/SIMPLEROADSHADER.',
                                         'visual_fidelity': 'T1/XT2 ordering normalized to proven '
                                                            'XT1XT2 diffuse stage; simple-road '
                                                            'detail response approximated'},
                                        {'target': 'L1DIFFUSET0XT1XT2',
                                         'shape': {'tails': [[2, 3], [5, 6], [0, 0]],
                                                   'records': 11,
                                                   'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]},
                                         'rationale': '2026-12-18 direct source scan: SantaCruz road '
                                                      'materials (9x; '
                                                      'L0DIFFUSET0XT1/L1DIFFUSET0T1XT2/ADVANCEDROADSHADERV2) '
                                                      'have exact shape tails 2/3, 5/6 with 11 '
                                                      'records; proven Velopark L1DIFFUSET0XT1XT2 '
                                                      'has the exact shape and pairs with '
                                                      'L0DIFFUSET0XT1/L2BUMPSPECMAPT0MULT1MULT2CUSTOM.',
                                         'visual_fidelity': 'T1/XT2 ordering normalized to proven '
                                                            'XT1XT2 diffuse stage; advanced-road '
                                                            'detail response approximated'}]},
 'L2BUMPCMAPSPECMAPT0': {'levels': [2],
                         'target': 'L2BUMPCMAPSPECMAPADDALPHAREFLECTT0',
                         'shape': {'tails': [[1, 1], [2, 6], [0, 0]],
                                   'records': 8,
                                   'gates': [1, 1, 1, 1, 1, 1, 1, 1]},
                         'rationale': '2026-12-18 inventory: Goiania PITBUILDING_GLASS materials (2x; '
                                      'L0DIFFUSET0/L1DIFFUSET0/stage-2) have exact shape tails '
                                      '1/1, 2/6 with 8 records; proven Velopark '
                                      'L2BUMPCMAPSPECMAPADDALPHAREFLECTT0 has the exact shape and '
                                      'GLASS_D/CUBEMAP alpha-reflect texture role.',
                         'visual_fidelity': 'glass cube/specular alpha-reflect approximated by '
                                            'proven alpha-reflect bump/cube/spec template'},
 'L2BUMPSPECMAPT0CUSTOM': {'levels': [2],
                           'target': 'L2BUMPSPECMAPT0',
                           'shape': {'tails': [[1, 1], [2, 5], [0, 0]],
                                     'records': 7,
                                     'gates': [1, 1, 1, 1, 1, 1, 1]},
                           'rationale': '2026-12-18 inventory: custom fence materials (Brasilia, '
                                        'Interlagos, 7x) have exact shape tails 1/1, 2/5 with 7 '
                                        'records; proven L2BUMPSPECMAPT0 has the exact shape and '
                                        'bump/spec family role.',
                           'visual_fidelity': 'custom parameter tweaks omitted; proven stock '
                                              'bump/spec template'},
 'L2BUMPSPECMAPT0MULT1CUSTOM': {'levels': [2],
                                'shape_targets': [{'target': 'L2BUMPSPECT0',
                                                   'shape': {'tails': [[1, 1], [2, 4], [0, 0]],
                                                             'records': 6,
                                                             'gates': [1, 1, 1, 1, 1, 1]},
                                                   'rationale': '2026-12-18 inventory: mult1-custom '
                                                                'wall/fence materials '
                                                                '(BuenosAires, Goiania, '
                                                                'Interlagos, Spielberg; 1,495+ '
                                                                'referenced materials) have exact '
                                                                'shape tails 1/1, 2/4 with 6 '
                                                                'records; proven Velopark '
                                                                'L2BUMPSPECT0 has the exact shape '
                                                                'and same L0DIFFUSET0/L1DIFFUSET0 '
                                                                'stage pair.',
                                                   'visual_fidelity': 'mult1/custom multiply/ao '
                                                                      'layers omitted; proven '
                                                                      'bump+spec template used'},
                                                  {'target': 'L2BUMPSPECT0',
                                                   'shape': {'tails': [[1, 4], [5, 4], [0, 0]],
                                                             'records': 9,
                                                             'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1]},
                                                   'rationale': '2026-12-18 inventory: 9-record '
                                                                'mult1-custom metal/gantry variant '
                                                                '(18x across BuenosAires, Goiania, '
                                                                'Interlagos, Spielberg; '
                                                                'L0DIFFUSET0/L1DIFFUSET0/stage-2) '
                                                                'has exact shape tails 1/4, 5/4 '
                                                                'with 9 records; proven Velopark '
                                                                'L2BUMPSPECT0 has the exact shape '
                                                                'and bump/spec family role.',
                                                   'visual_fidelity': 'mult1/custom multiply/ao '
                                                                      'layers omitted; 9-record '
                                                                      'variant approximated by '
                                                                      'proven bump+spec template'}],
                                'residual_shapes': [{'shape': {'tails': [[3, 4], [7, 4], [0, 0]],
                                                               'records': 11,
                                                               'gates': [1,
                                                                         1,
                                                                         1,
                                                                         1,
                                                                         1,
                                                                         1,
                                                                         1,
                                                                         1,
                                                                         1,
                                                                         1,
                                                                         1]},
                                                     'count': 10,
                                                     'reason': '10x Spielberg/GANTRY1 and other '
                                                               'layout materials '
                                                               '(L0DIFFUSET0T1/L1BUMPSPECMAPT0/L2BUMPSPECMAPT0MULT1CUSTOM) '
                                                               'have tails 3/4, 7/4 with 11 '
                                                               'records; no exact target shape '
                                                               'exists in the proven '
                                                               'stock+Velopark catalog.'}]},
 'L2BUMPT0XT1': {'levels': [2],
                 'shape_targets': [{'target': 'L2SPECULART0XT1T2',
                                    'shape': {'tails': [[2, 4], [6, 3], [0, 0]],
                                              'records': 9,
                                              'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1]},
                                    'rationale': '2026-12-18 inventory: Taruma CONC_PIT stage-2 bump/XT1 '
                                                 '(3x; L0DIFFUSET0XT1/L1BUMPT0XT1/L2BUMPT0XT1) has '
                                                 'exact shape tails 2/4, 6/3 with 9 records; '
                                                 'proven L2SPECULART0XT1T2 has the exact shape and '
                                                 'level-2 role.',
                                    'visual_fidelity': 'bump/XT1 stage approximated by proven '
                                                       'specular XT1-T2 stage; bump perturbation '
                                                       'lost'},
                                   {'target': 'DIFFUSEAOBUMPALPHASPEC',
                                    'shape': {'tails': [[1, 1], [2, 3], [0, 0]],
                                              'records': 5,
                                              'gates': [1, 1, 1, 1, 1]},
                                    'rationale': '2026-12-18 inventory: Londrina roof-support stage-2 '
                                                 'bump/XT1 (2x PIT_BUILDING_ROOF_SUPPORT; '
                                                 'L0DIFFUSET0/L1DIFFUSET0/stage-2) has exact shape '
                                                 'tails 1/1, 2/3 with 5 records; proven Velopark '
                                                 'DIFFUSEAOBUMPALPHASPEC has the exact shape and '
                                                 'same L0/L1 proven stage pair, retaining AO/bump '
                                                 'role.',
                                    'visual_fidelity': 'roof-support bump/XT1 with AO/normal maps '
                                                       'approximated by proven AO/bump/alpha/spec '
                                                       'template; XT1 coordinate detail lost'}]},
 'L2CMAPADDT0CUSTOM': {'levels': [2],
                       'target': 'L2CMAPADDALPHAREFLECTT0',
                       'shape': {'tails': [[3, 4], [7, 2], [0, 0]],
                                 'records': 9,
                                 'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1]},
                       'rationale': '2026-12-18 inventory: custom cube-map add/TV-screen materials '
                                    '(BuenosAires, Caruaru, Cordoba, Floripa, Goiania, Interlagos, '
                                    'etc.; 185x) have exact shape tails 3/4, 7/2 with 9 records; '
                                    'proven L2CMAPADDALPHAREFLECTT0 has the exact all-gates-1 '
                                    'shape and cube-map add/reflect family role.',
                       'visual_fidelity': 'custom cube-map add controls approximated by proven '
                                          'alpha-reflect cube-map add template'},
 'L2CMAPLERPALPHAREFLECTT0': {'levels': [2],
                              'target': 'L2BUMPT0',
                              'shape': {'tails': [[1, 4], [5, 2], [0, 0]],
                                        'records': 7,
                                        'gates': [1, 1, 1, 1, 1, 1, 1]},
                              'rationale': '2026-12-18 inventory: Floripa window materials (3x; '
                                           'L0DIFFUSET0/L1CMAPLERPALPHAREFLECTT0/L2CMAPLERPALPHAREFLECTT0) '
                                           'have exact shape tails 1/4, 5/2 with 7 records; proven '
                                           'L2BUMPT0 has the exact shape/level in the proven '
                                           'L0DIFFUSET0/L1BUMPT0/L2BUMPT0 stock template.',
                              'visual_fidelity': 'cube-map lerp/alpha-reflect window effect not '
                                                 'reproduced; windows render with proven '
                                                 'bump-stage template'},
 'L2CMAPSPECMAPADDALPHAREFLECTT0': {'levels': [2],
                                    'target': 'L2CMAPSPECMAPADDGRAYSCALEREFLECTT0',
                                    'shape': {'tails': [[1, 1], [2, 3], [0, 0]],
                                              'records': 5,
                                              'gates': [1, 1, 1, 1, 1]},
                                    'rationale': '2026-12-18 inventory: powerplant/glass '
                                                 'cube-map+spec-map+alpha-reflect materials '
                                                 '(Interlagos, 2x; '
                                                 'L0NOLIGHTING/L1DIFFUSET0/stage-2) have exact '
                                                 'shape tails 1/1, 2/3 with 5 records; proven '
                                                 'L2CMAPSPECMAPADDGRAYSCALEREFLECTT0 has the exact '
                                                 'shape and cube/spec/reflect family role.',
                                    'visual_fidelity': 'alpha-reflect-specific mask approximated '
                                                       'by proven grayscale-reflect cube/spec '
                                                       'template'},
 'L2CMAPSPECT0XT1': {'levels': [2],
                     'target': 'L2CMAPSPECMAPADDGRAYSCALEREFLECTT0',
                     'shape': {'tails': [[1, 1], [2, 3], [0, 0]],
                               'records': 5,
                               'gates': [1, 1, 1, 1, 1]},
                     'rationale': '2026-12-18 direct source scan: Spielberg window/glass materials (5x '
                                  'GNBLDG01.GMT MRSHLHTA/CUBEMAP_2; '
                                  'L0DIFFUSET0/L1DIFFUSET0/stage-2) have exact shape tails 1/1, '
                                  '2/3 with 5 records; proven L2CMAPSPECMAPADDGRAYSCALEREFLECTT0 '
                                  'has the exact shape and closest cube/specular-reflect family '
                                  'role.',
                     'visual_fidelity': 'cube-map specular XT1 glass approximated by proven '
                                        'grayscale-reflect cube/spec template; glass reflection '
                                        'approximated'},
 'L2CMAPT0XT1': {'levels': [2],
                 'target': 'L2CMAPSPECMAPADDGRAYSCALEREFLECTT0',
                 'shape': {'tails': [[1, 1], [2, 3], [0, 0]],
                           'records': 5,
                           'gates': [1, 1, 1, 1, 1]},
                 'rationale': '2026-12-18 inventory: cube-map/XT1 window materials (Brasilia, Guapore, '
                              '3x) have exact shape tails 1/1, 2/3 with 5 records; proven '
                              'L2CMAPSPECMAPADDGRAYSCALEREFLECTT0 is the only proven L2CMAP* '
                              'target with the exact shape.',
                 'visual_fidelity': 'XT1 cube-map stage approximated by proven '
                                    'cube/spec/grayscale-reflect template; XT1 coordinate behavior '
                                    'not reproduced'},
 'L2SPECULART0XT1': {'levels': [2],
                     'shape_targets': [{'target': 'L2DIFFUSET0XT1',
                                        'shape': {'tails': [[1, 1], [2, 2], [0, 0]],
                                                  'records': 4,
                                                  'gates': [1, 1, 1, 1]},
                                        'rationale': '2026-12-18 inventory: Brasilia door/metal '
                                                     'materials (8x; '
                                                     'L0DIFFUSET0/L1DIFFUSET0/L2SPECULART0XT1) '
                                                     'have exact shape tails 1/1, 2/2 with 4 '
                                                     'records; proven Velopark L2DIFFUSET0XT1 has '
                                                     'the exact shape and same L0/L1 stage pair.',
                                        'visual_fidelity': 'specular stage approximated by proven '
                                                           'diffuse XT1 stage; door/metal specular '
                                                           'response simplified'}],
                     'residual_shapes': [{'shape': {'tails': [[2, 4], [6, 2], [0, 0]],
                                                    'records': 8,
                                                    'gates': [1, 1, 1, 1, 1, 1, 1, 1]},
                                          'count': 2,
                                          'reason': '2x Taruma materials '
                                                    '(L0SPECULART0XT1/L1SPECULART0XT1/L2SPECULART0XT1) '
                                                    'have tails 2/4, 6/2 with 8 records; no exact '
                                                    'target shape exists in the proven '
                                                    'stock+Velopark catalog.'}]},
 'ROADSKIDOVERLAY': {'levels': [2],
                     'target': 'DIFFUSEALPHASPEC',
                     'shape': {'tails': [[1, 1], [2, 1], [0, 0]], 'records': 3, 'gates': [1, 1, 1]},
                     'rationale': '2026-12-18 inventory: road skid-overlay materials (Brasilia, Caruaru, '
                                  'Curitiba, Interlagos, etc.; L0DIFFUSET0/L1DIFFUSET0/stage-2) '
                                  'have exact shape tails 1/1, 2/1 with 3 records; proven Velopark '
                                  'DIFFUSEALPHASPEC has the exact shape and alpha-diffuse role.',
                     'visual_fidelity': 'skid-overlay blending mode approximated by proven '
                                        'alpha-spec diffuse stage; decals remain alpha textured'},
 'RZDIFFUSEAOBUMPSPECCUBESPECALPHAREFLECT': {'levels': [2],
                                             'target': 'L2BUMPSPECMAPT0',
                                             'shape': {'tails': [[1, 1], [2, 5], [0, 0]],
                                                       'records': 7,
                                                       'gates': [1, 1, 1, 1, 1, 1, 1]},
                                             'rationale': '2026-12-18 direct source scan: Spielberg '
                                                          'pit-building panel materials (55x '
                                                          'PITBUILDING.GMT; '
                                                          'L0DIFFUSET0/L1DIFFUSET0/stage-2) have '
                                                          'exact shape tails 1/1, 2/5 with 7 '
                                                          'records; proven L2BUMPSPECMAPT0 has the '
                                                          'exact 7-record shape and bump/spec '
                                                          'family role.',
                                             'visual_fidelity': 'AO/cube/specular/alpha-reflect '
                                                                'panel shading approximated by '
                                                                'proven bump/spec template; '
                                                                'reflection layers lost'},
 'RZDIFFUSESHADOWMAPALPHA': {'levels': [2],
                             'target': 'DIFFUSEBUMPALPHASPEC',
                             'shape': {'tails': [[1, 1], [2, 2], [0, 0]],
                                       'records': 4,
                                       'gates': [1, 1, 1, 1]},
                             'rationale': '2026-12-18 inventory: Cascavel road-verge shadow-map-alpha '
                                          'materials (4x; L0DIFFUSET0/L1DIFFUSET0/stage-2) have '
                                          'exact shape tails 1/1, 2/2 with 4 records; proven '
                                          'Velopark DIFFUSEBUMPALPHASPEC has the exact shape and '
                                          'alpha/bump role.',
                             'visual_fidelity': 'shadow-map alpha blending approximated by proven '
                                                'alpha bump/spec diffuse; soft shadow projection '
                                                'semantics lost'},
 'RZFLAGANIMATION': {'levels': [2],
                     'shape_targets': [{'target': 'DIFFUSEAOBUMPALPHASPEC',
                                        'shape': {'tails': [[1, 1], [2, 3], [0, 0]],
                                                  'records': 5,
                                                  'gates': [1, 1, 1, 1, 1]},
                                        'rationale': '2026-12-18 inventory: Floripa flag animation '
                                                     'materials (16x all-1 gates; '
                                                     'L0DIFFUSET0/L1DIFFUSET0/stage-2) have exact '
                                                     'shape tails 1/1, 2/3 with 5 records; proven '
                                                     'Velopark DIFFUSEAOBUMPALPHASPEC has the '
                                                     'exact shape/gates.',
                                        'visual_fidelity': 'flag animation not reproduced; static '
                                                           'alpha-spec flag surface'},
                                       {'target': 'DIFFUSEAOBUMPALPHASPEC',
                                        'shape': {'tails': [[1, 1], [2, 3], [0, 0]],
                                                  'records': 5,
                                                  'gates': [1, 18, 1, 1, 1]},
                                        'rationale': '2026-12-18 inventory: Floripa flag animation '
                                                     'materials (64x gates 1,18,1,1,1; '
                                                     'FLAGAI00/FLAG_SPEC/FLAG_NORM) have the exact '
                                                     'shape/gates present in proven Velopark '
                                                     'DIFFUSEAOBUMPALPHASPEC.',
                                        'visual_fidelity': 'flag animation not reproduced; static '
                                                           'alpha-spec flag surface with gate '
                                                           'stride preserved'}]},
 'RZFOILAGESPRITES': {'levels': [2],
                      'target': 'DIFFUSEALPHASPEC',
                      'shape': {'tails': [[1, 1], [2, 1], [0, 0]],
                                'records': 3,
                                'gates': [1, 1, 1]},
                      'rationale': '2026-12-18 inventory: Curitiba hedge/foliage sprites (24x; '
                                   'L0DIFFUSET0/L1DIFFUSET0/stage-2) have exact shape tails 1/1, '
                                   '2/1 with 3 records; proven Velopark DIFFUSEALPHASPEC has the '
                                   'exact shape and alpha sprite role.',
                      'visual_fidelity': 'foliage sprite-specific shader simplified to proven '
                                         'alpha diffuse/spec; static cutout leaves retained'},
 'RZGRASSDECAL': {'levels': [2],
                  'target': 'DIFFUSEALPHASPEC',
                  'shape': {'tails': [[1, 1], [2, 1], [0, 0]], 'records': 3, 'gates': [1, 1, 1]},
                  'rationale': '2026-12-18 direct source scan: Jacarepagua grass-blade decal materials '
                               '(6x GBLADE01.GMT GBLADEB.DDS; L0DIFFUSET0/L1DIFFUSET0/stage-2) '
                               'have exact shape tails 1/1, 2/1 with 3 records; proven Velopark '
                               'DIFFUSEALPHASPEC has the exact shape and alpha-diffuse decal role.',
                  'visual_fidelity': 'grass decal-specific shader simplified to proven alpha '
                                     'diffuse/spec; static blade cutout kept'},
 'RZGRASSSPRITES2': {'levels': [2],
                     'target': 'L2BUMPSPECMAPT0',
                     'shape': {'tails': [[1, 1], [2, 5], [0, 0]],
                               'records': 7,
                               'gates': [1, 1, 1, 1, 1, 1, 1]},
                     'rationale': '2026-12-18 inventory: grass sprite variant '
                                  '(L0DIFFUSET0/L1DIFFUSET0/stage-2) has exact shape tails 1/1, '
                                  '2/5 with 7 records; proven L2BUMPSPECMAPT0 has the exact '
                                  '7-record shape and proven L0/L1 stage pair.',
                     'visual_fidelity': 'grass alpha-sprite behavior simplified to proven '
                                        'bump/spec template; alpha blending may differ'},
 'RZROADONESURFACEAOALPHAMAP': {'levels': [2],
                                'target': 'L2BUMPSPECMAPT0',
                                'shape': {'tails': [[1, 1], [2, 5], [0, 0]],
                                          'records': 7,
                                          'gates': [1, 1, 1, 1, 1, 1, 1]},
                                'rationale': '2026-12-18 inventory: Cascavel road AO-alpha-map material '
                                             '(7x; L0DIFFUSET0/L1DIFFUSET0/stage-2) has exact '
                                             'shape tails 1/1, 2/5 with 7 records; proven '
                                             'L2BUMPSPECMAPT0 has the exact 7-record shape.',
                                'visual_fidelity': 'road AO/alpha-map behavior approximated by '
                                                   'proven bump/spec template; terrain-painting '
                                                   'blend caveat'},
 'RZROADONESURFACETWODIFFUSEGROOVED': {'levels': [2],
                                       'shape_targets': [{'target': 'L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0',
                                                          'shape': {'tails': [[1, 1],
                                                                              [2, 6],
                                                                              [0, 0]],
                                                                    'records': 8,
                                                                    'gates': [1,
                                                                              1,
                                                                              1,
                                                                              1,
                                                                              1,
                                                                              1,
                                                                              1,
                                                                              1]},
                                                          'rationale': '2026-12-18 inventory (8-record '
                                                                       'variant: 119x '
                                                                       'BuenosAires/Floripa/Goiania/Interlagos; '
                                                                       'L0DIFFUSET0/L1DIFFUSET0/stage-2) '
                                                                       'has exact shape tails 1/1, '
                                                                       '2/6 with 8 records; proven '
                                                                       'L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0 '
                                                                       'has the exact shape.',
                                                          'visual_fidelity': 'two-diffuse grooved '
                                                                             'road approximated by '
                                                                             'proven '
                                                                             'bump/cube/specular-reflect '
                                                                             'template; '
                                                                             'groove-specific '
                                                                             'diffuse layering '
                                                                             'simplified'},
                                                         {'target': 'L2BUMPSPECMAPT0MULT1MULT2CUSTOM',
                                                          'shape': {'tails': [[2, 3],
                                                                              [5, 6],
                                                                              [0, 0]],
                                                                    'records': 11,
                                                                    'gates': [1,
                                                                              1,
                                                                              1,
                                                                              1,
                                                                              1,
                                                                              1,
                                                                              1,
                                                                              1,
                                                                              1,
                                                                              1,
                                                                              1]},
                                                          'rationale': '2026-12-18 inventory (11-record '
                                                                       'variant: 560x BuenosAires '
                                                                       'etc.; '
                                                                       'L0DIFFUSET0XT1/L1DIFFUSET0XT1XT2/stage-2) '
                                                                       'has exact shape tails 2/3, '
                                                                       '5/6 with 11 records; '
                                                                       'proven Velopark '
                                                                       'L2BUMPSPECMAPT0MULT1MULT2CUSTOM '
                                                                       'has the exact shape.',
                                                          'visual_fidelity': 'two-diffuse grooved '
                                                                             'road approximated by '
                                                                             'proven mult-custom '
                                                                             'bump/spec template; '
                                                                             'groove-specific '
                                                                             'diffuse layering '
                                                                             'simplified'}]},
 'RZRUMBLESTRIPADVANCED': {'levels': [2],
                           'shape_targets': [{'target': 'DIFFUSEAOBUMPALPHASPEC',
                                              'shape': {'tails': [[1, 1], [2, 3], [0, 0]],
                                                        'records': 5,
                                                        'gates': [1, 1, 1, 1, 1]},
                                              'rationale': '2026-12-18 inventory (5-record variant: '
                                                           'Interlagos/Goiania etc.; '
                                                           'L0DIFFUSET0/L1DIFFUSET0/stage-2) has '
                                                           'exact shape tails 1/1, 2/3 with 5 '
                                                           'records; proven Velopark '
                                                           'DIFFUSEAOBUMPALPHASPEC has the exact '
                                                           'shape and alpha/diffuse rumble role.',
                                              'visual_fidelity': 'advanced rumble-strip effect '
                                                                 'simplified to proven alpha-spec '
                                                                 'bump template'},
                                             {'target': 'L2SPECULARMAPT0XT1',
                                              'shape': {'tails': [[1, 4], [5, 3], [0, 0]],
                                                        'records': 8,
                                                        'gates': [1, 1, 1, 1, 1, 1, 1, 1]},
                                              'rationale': '2026-12-18 inventory (8-record variant: '
                                                           'Interlagos; '
                                                           'L0DIFFUSET0/L1DIFFUSET0/stage-2) has '
                                                           'exact shape tails 1/4, 5/3 with 8 '
                                                           'records; proven L2SPECULARMAPT0XT1 has '
                                                           'the exact shape and level-2 role.',
                                              'visual_fidelity': 'advanced rumble-strip effect '
                                                                 'approximated by proven '
                                                                 'specular-map XT1 template'}]},
 'RZRUMBLESTRIPALT': {'levels': [2],
                      'shape_targets': [{'target': 'L2BUMPSPECT0',
                                         'shape': {'tails': [[1, 1], [2, 4], [0, 0]],
                                                   'records': 6,
                                                   'gates': [1, 1, 1, 1, 1, 1]},
                                         'rationale': '2026-12-18 inventory (6-record variant: 10x '
                                                      'Floripa CONCRDKG; '
                                                      'L0DIFFUSET0/L1DIFFUSET0/stage-2) has exact '
                                                      'shape tails 1/1, 2/4 with 6 records; proven '
                                                      'Velopark L2BUMPSPECT0 has the exact shape '
                                                      'and same L0/L1 stage pair.',
                                         'visual_fidelity': 'alternate rumble-strip effect '
                                                            'approximated by proven bump/spec '
                                                            'template'},
                                        {'target': 'L2BUMPSPECT0',
                                         'shape': {'tails': [[1, 4], [5, 4], [0, 0]],
                                                   'records': 9,
                                                   'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1]},
                                         'rationale': '2026-12-18 inventory (9-record variant: 32x '
                                                      'Interlagos RMBLA; '
                                                      'L0DIFFUSET0/L1BUMPSPECMAPT0/stage-2) has '
                                                      'exact shape tails 1/4, 5/4 with 9 records; '
                                                      'proven Velopark L2BUMPSPECT0 has the exact '
                                                      'shape.',
                                         'visual_fidelity': 'alternate rumble-strip effect '
                                                            'approximated by proven bump/spec '
                                                            'template'}]},
 'RZTREESHADERADV2': {'levels': [2],
                      'target': 'ADVANCEDTREESHADER',
                      'shape': {'tails': [[1, 1], [2, 2], [0, 0]],
                                'records': 4,
                                'gates': [1, 1, 1, 1]},
                      'rationale': '2026-12-18 inventory: tree-wall/tree-cluster materials (196x across '
                                   'BuenosAires, Caruaru, Cascavel, Cordoba, Curitiba, Goiania, '
                                   'Guapore, Interlagos, etc.; L0DIFFUSET0/L1DIFFUSET0/stage-2) '
                                   'have exact shape tails 1/1, 2/2 with 4 records; proven '
                                   'Velopark ADVANCEDTREESHADER has the exact shape and tree role.',
                      'visual_fidelity': 'ADV2 tree-shader tweaks approximated by proven advanced '
                                         'tree shader; tree alpha/foliage retained'},
 'RZTS_WATERADVSHADER': {'levels': [2],
                         'target': 'L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0',
                         'shape': {'tails': [[1, 1], [2, 6], [0, 0]],
                                   'records': 8,
                                   'gates': [1, 1, 1, 1, 1, 1, 1, 1]},
                         'rationale': '2026-12-18 inventory: advanced water materials (Interlagos, '
                                      'Floripa, BuenosAires; L0DIFFUSET0/L1DIFFUSET0/stage-2) have '
                                      'exact shape tails 1/1, 2/6 with 8 records; proven Velopark '
                                      'L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0 has the exact shape.',
                         'visual_fidelity': 'advanced water/reflection shading approximated by '
                                            'proven bump/cube/specular-reflect template; water '
                                            'animation not reproduced'},
 'RZTS_WATERSHADER': {'levels': [2],
                      'shape_targets': [{'target': 'ADVANCEDNONLINEDROADSHADER',
                                         'shape': {'tails': [[2, 3], [5, 5], [0, 0]],
                                                   'records': 10,
                                                   'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]},
                                         'rationale': '2026-12-18 inventory: water surface materials '
                                                      '(Caruaru, Guapore, Interlagos, Jacarepagua; '
                                                      'L0DIFFUSET0XT1/L1DIFFUSET0XT1XT2/stage-2) '
                                                      'have exact shape tails 2/3, 5/5 with 10 '
                                                      'records; proven Velopark '
                                                      'ADVANCEDNONLINEDROADSHADER has the exact '
                                                      'shape and same L0/L1 proven stage pair.',
                                         'visual_fidelity': 'water surface shading approximated by '
                                                            'proven non-linear road template; '
                                                            'water reflection/motion not '
                                                            'reproduced'},
                                        {'target': 'L2BUMPSPECMAPT0',
                                         'shape': {'tails': [[1, 1], [2, 5], [0, 0]],
                                                   'records': 7,
                                                   'gates': [1, 1, 1, 1, 1, 1, 1]},
                                         'rationale': '2026-12-18 inventory: Salvador water material (1x '
                                                      'OUTERROAD009.GMT; '
                                                      'L0DIFFUSET0/L1DIFFUSET0/stage-2) has exact '
                                                      'shape tails 1/1, 2/5 with 7 records; proven '
                                                      'Velopark L2BUMPSPECMAPT0 has the exact '
                                                      'shape and same L0/L1 proven stage pair.',
                                         'visual_fidelity': 'water surface shading approximated by '
                                                            'proven bump/spec template; water '
                                                            'reflection/motion not reproduced'}]},
 'SRPLL25SPECULARMAPT0': {'levels': [2],
                          'target': 'L2SPECULARMAPT0',
                          'shape': {'tails': [[1, 1], [2, 4], [0, 0]],
                                    'records': 6,
                                    'gates': [1, 1, 1, 1, 1, 1]},
                          'rationale': '2026-12-18 inventory: Interlagos powerplant specular-map '
                                       'materials (2x; L0NOLIGHTING/L1DIFFUSET0/stage-2) have '
                                       'exact shape tails 1/1, 2/4 with 6 records; proven '
                                       'L2SPECULARMAPT0 has the exact shape and specular-map role.',
                          'visual_fidelity': 'SRPLL25-specific modulation omitted; proven '
                                             'specular-map template',
                          'residual_shapes': [{'shape': {'tails': [[2, 4], [6, 4], [0, 0]],
                                                         'records': 10,
                                                         'gates': [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]},
                                               'count': 2,
                                               'reason': '2x Londrina FENCEE materials '
                                                         '(L0SPECULARMAPT0/L1SPECULARMAPT0/SRPLL25SPECULARMAPT0) '
                                                         'have tails 2/4, 6/4 with 10 records; no '
                                                         'exact target shape exists in the proven '
                                                         'catalog.'}]},
 'TERRAINV2ABC': {'levels': [2],
                  'target': 'L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0',
                  'shape': {'tails': [[1, 1], [2, 6], [0, 0]],
                            'records': 8,
                            'gates': [1, 1, 1, 1, 1, 1, 1, 1]},
                  'rationale': '2026-12-18 inventory: Curitiba terrain V2ABC blends (16x; '
                               'L0DIFFUSET0/L1DIFFUSET0/stage-2) have exact shape tails 1/1, 2/6 '
                               'with 8 records; proven Velopark '
                               'L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0 has the exact shape (same '
                               'family as 2026-12-18 TERRAINV2BASIC).',
                  'visual_fidelity': 'terrain blend/normal layers approximated by proven '
                                     'bump/cube/specular-reflect template; terrain blending '
                                     'simplified'},
 'TERRAINV2D': {'levels': [2],
                'target': 'L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0',
                'shape': {'tails': [[1, 1], [2, 6], [0, 0]],
                          'records': 8,
                          'gates': [1, 1, 1, 1, 1, 1, 1, 1]},
                'rationale': '2026-12-18 inventory: terrain V2D materials (Curitiba, Floripa, Guapore, '
                             'Interlagos; L0DIFFUSET0/L1DIFFUSET0/stage-2) have exact shape tails '
                             '1/1, 2/6 with 8 records; proven Velopark '
                             'L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0 has the exact shape (same as '
                             '2026-12-18 TERRAINV2BASIC).',
                'visual_fidelity': 'terrain V2D blend/normal semantics approximated by proven '
                                   'bump/cube/specular-reflect template'},
 'TLDIFFUSESPECULARALPHAMAP': {'levels': [2],
                               'target': 'DIFFUSEALPHASPEC',
                               'shape': {'tails': [[1, 1], [2, 1], [0, 0]],
                                         'records': 3,
                                         'gates': [1, 1, 1]},
                               'rationale': '2026-12-18 direct source scan: SantaCruz armco-post '
                                            'materials (2x ARMCOPOST01.GMT ARMCOPOST.DDS; '
                                            'L0DIFFUSET0/L1DIFFUSET0/stage-2) have exact shape '
                                            'tails 1/1, 2/1 with 3 records; proven Velopark '
                                            'DIFFUSEALPHASPEC has the exact shape and '
                                            'alpha-diffuse role.',
                               'visual_fidelity': 'specular/alpha-map armco nominal role '
                                                  'approximated by proven alpha-spec diffuse '
                                                  'template'},
 'TREESHADERBASIC': {'levels': [2],
                     'target': 'TREESHADER',
                     'shape': {'tails': [[1, 1], [2, 1], [0, 0]], 'records': 3, 'gates': [1, 1, 1]},
                     'rationale': '2026-12-18 inventory: basic tree materials (400x BuenosAires; '
                                  'L0DIFFUSET0/L1DIFFUSET0/stage-2) have exact shape tails 1/1, '
                                  '2/1 with 3 records; proven TREESHADER has the exact shape and '
                                  'tree role.',
                     'visual_fidelity': 'basic tree material simplified to proven tree shader; '
                                        'tree alpha/cutout retained'}}

# Names for which no complete shape-compatible proven target exists in the
# 2026-12-18 26-layout inventory. They are NOT mapped or guessed; audits keep
# reporting them as explicit residuals.  Partial shape-mapped names record
# their unmatched shapes in the map entry's 'residual_shapes' list instead.
UNMAPPABLE_STAGE_NAMES = {'TERRAINV2E': '2026-12-18 inventory: 1,378+ occurrences across 10+ layouts have shape tails 1/1, 2/7 '
               'with 9 records (L0DIFFUSET0/L1DIFFUSET0/TERRAINV2E); no exact target shape exists '
               'in the 64-name proven stock+Velopark catalog (nearest terrain/road target '
               'L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0 is 8 records, tails 1/1, 2/6). Left explicit '
               'residual rather than shape-mismatch guess.',
 'TERRAINV2EUABC': '2026-12-18 inventory: 124x BuenosAires materials with shape tails 1/1, 2/7 and 9 '
                   'records; no exact target shape exists in the proven catalog; left explicit '
                   'residual.',
 'TERRAINV2ROADVERGE': '2026-12-18 inventory: 70x Cascavel/Curitiba/Guapore materials with shape tails '
                       '1/1, 2/7 and 9 records; no exact target shape exists in the proven '
                       'catalog; left explicit residual.',
 'L1T0MULT1LERPT2T3ALPHACUSTOM': '2026-12-18 direct source scan: Interlagos GRASS00.GMT material has '
                                 'tails 2/4, 6/6 with 12 records; no exact target shape exists in '
                                 'the proven catalog; left explicit residual.',
 'TERRAINV2ALTERNATEMIX': '2026-12-18 direct source scan: SantaCruz/Velopark terrain materials have '
                          'shapes 1/1, 2/7 with 9 records and 2/2, 4/7 with 11 records; no exact '
                          'target shape exists in the proven catalog; left residual.',
 'TERRAINV2MAPPEDVC': '2026-12-18 inventory/source scan: Cascavel/Londrina/Salvador/Spielberg/Taruma '
                      'terrain materials have shapes 1/1, 2/7 with 9 records and 2/2, 4/7 with 11 '
                      'records; no exact target shape exists in the proven catalog; left explicit '
                      'residual.',
 'TERRAINV2MAPPEDVCABC': '2026-12-18 direct source scan: Spielberg terrain V2 mapped VC ABC materials '
                         'have shape 1/1, 2/7 with 9 records; no exact target shape exists in the '
                         'proven catalog; left explicit residual.',
 'TERRAINV2MAPPEDVCD': '2026-12-18 direct source scan: Taruma terrain V2 mapped VC D materials have '
                       'shape 1/1, 2/7 with 9 records; no exact target shape exists in the proven '
                       'catalog; left explicit residual.',
 'TERRAINV2ROCKROADVERGE': '2026-12-18 direct source scan: Velopark rock/road-verge terrain materials '
                           'have shape 1/1, 2/7 with 9 records; no exact target shape exists in '
                           'the proven catalog; left explicit residual.',
 'SRPLDX9MOON01': '2026-12-18 direct source scan: ReizaCommon sky moon material (not a TRK MeshFile in '
                  'the 2026-12-18 inventory); no semantic sky/moon target exists in the proven '
                  'stock/Velopark catalog; left explicit residual.',
 'SRPLDX9MOONGLOW01': '2026-12-18 direct source scan: ReizaCommon sky moon-glow material (not a TRK '
                      'MeshFile in the 2026-12-18 inventory); no semantic sky/moon-glow target exists in '
                      'the proven catalog; left explicit residual.',
 'SRPLDX9SKY': '2026-12-18 direct source scan: ReizaCommon sky dome material (not a TRK MeshFile in the '
               '2026-12-18 inventory); no semantic sky target exists in the proven catalog; left '
               'explicit residual.',
 'SRPLDX9SKY02': '2026-12-18 direct source scan: ReizaCommon sky dome variant (not a TRK MeshFile in the '
                 '2026-12-18 inventory); no semantic sky target exists in the proven catalog; left '
                 'explicit residual.',
 'SRPLDX9SUN01': '2026-12-18 direct source scan: ReizaCommon sky sun/glow material (not a TRK MeshFile '
                 'in the 2026-12-18 inventory); no semantic sky/sun target exists in the proven catalog; '
                 'left explicit residual.'}

STAGE2_COMPAT_MAP = STAGE_COMPAT_MAP  # backward-compatible alias

# Validate every map target against the proven catalog and basic provenance.
for _src, _entry in STAGE_COMPAT_MAP.items():
    _targets = ([_entry['target']] if 'target' in _entry else
                [_t['target'] for _t in _entry.get('shape_targets', [])])
    assert _targets, _src
    for _target in _targets:
        assert _target in PROVEN_STAGE_NAMES, (_src, _target)
        assert _target not in STAGE_COMPAT_MAP, (
            f'target {_target} must not be another source map key (idempotence)')
    assert _entry.get('rationale') or all(
        _t.get('rationale') for _t in _entry.get('shape_targets', [])), _src
    assert _entry.get('visual_fidelity') or all(
        _t.get('visual_fidelity') for _t in _entry.get('shape_targets', [])), _src
    assert _entry.get('levels') and all(
        lv in (0, 1, 2) for lv in _entry['levels']), _src


def material_stage_names(material) -> tuple[str, str, str]:
    """Return (stage0, stage1, stage2) shader strings for a material."""
    raw = bytes(getattr(material, 'raw', b''))
    names = []
    for level in range(3):
        off = (gmt_format.MATERIAL_SHADER_OFF
               + level * gmt_format.MATERIAL_SHADER_STRIDE)
        if off + 64 <= len(raw):
            names.append(
                raw[off:off + 64].split(b'\0', 1)[0].decode('latin-1', 'replace').strip())
        else:
            names.append('')
    return tuple(names)


def material_shape(material) -> dict:
    """Return the 2026-12-18 structural material shape.

    Shape = per-level (stage tail_u32_64, tail_u32_65) pairs for L0/L1/L2,
    active texture-record count and per-record gates.
    """
    tails = [[int(s.tail_u32_64), int(s.tail_u32_65)]
             for s in getattr(material, 'stages', [])[:3]]
    while len(tails) < 3:
        tails.append([0, 0])
    recs = gmt_format.material_texture_records(material)
    return {
        'tails': tails,
        'records': len(recs),
        'gates': [r['gate'] for r in recs],
    }


def _shape_key(shape: dict) -> str:
    return json.dumps(shape, sort_keys=True)


def _resolve_entry_target(entry: dict, shape: dict, level: int | None = None):
    """Return (target, rationale, fidelity, shape_checked) for one material."""
    if level is not None and level not in entry.get('levels', (0, 1, 2)):
        return None, None, None, False
    if 'shape_targets' in entry:
        sk = _shape_key(shape)
        for item in entry['shape_targets']:
            if _shape_key(item['shape']) == sk:
                return (item['target'],
                        item.get('rationale', entry.get('rationale', '')),
                        item.get('visual_fidelity', entry.get('visual_fidelity', '')),
                        True)
        return None, None, None, True
    if 'shape' in entry:
        if _shape_key(entry['shape']) != _shape_key(shape):
            return None, None, None, True
    return (entry['target'], entry.get('rationale', ''),
            entry.get('visual_fidelity', ''),
            bool('shape' in entry or 'shape_targets' in entry))


def apply_stage_compat(data: bytes) -> tuple[bytes, list[dict]]:
    """Patch mapped stage-name fields (levels 0/1/2) in one new-layout GMT.

    Returns ``(new_data, changes)``.  Only exact 64-byte NUL-terminated shader
    fields are touched; mesh/texture bytes are untouched. 2026-12-18 entries carry
    exact material-shape checks (tail pairs, record count, gates) and optional
    level restrictions, so an unexpected shape or stage position is left
    unchanged for the audit to report as a residual.  Stock GTR2 data
    containing none of the map names is returned byte-identical.
    """
    if not data or not gmt_layout.is_new(data):
        return data, []
    try:
        obj_off, _flags, _magic = struct.unpack_from('<II16s', data, 0)
        if obj_off < 8 or obj_off + 8 > len(data):
            return data, []
        tail = data[obj_off:]
        _h0, _h1, count = struct.unpack_from('<HHI', tail, 0)
        if count <= 0 or count > 4096:
            return data, []
        starts = gmt_format._find_material_starts(tail, count)
        if len(starts) != count:
            return data, []
        parsed = gmt_format.parse_gmt('stage_compat.gmt', data)
    except Exception:
        return data, []
    out = bytearray(data)
    changes = []
    for material, start in zip(parsed.materials, starts):
        shape = material_shape(material)
        mat_base = obj_off + start
        mat_name = tail[start:start + 64].split(
            b'\0', 1)[0].decode('latin-1', 'replace').strip()
        for level in range(3):
            field_off = (mat_base + gmt_format.MATERIAL_SHADER_OFF
                         + level * gmt_format.MATERIAL_SHADER_STRIDE)
            if field_off + 64 > len(out):
                continue
            src_name = data[field_off:field_off + 64].split(
                b'\0', 1)[0].decode('latin-1', 'replace').strip()
            if not src_name:
                continue
            entry = STAGE_COMPAT_MAP.get(src_name.upper())
            if not entry:
                continue
            target, rationale, fidelity, shape_checked = _resolve_entry_target(
                entry, shape, level)
            if not target:
                continue
            raw_target = target.encode('ascii')
            if len(raw_target) >= 64:
                continue
            out[field_off:field_off + 64] = raw_target + b'\0' * (64 - len(raw_target))
            changes.append({
                'material': mat_name,
                'level': level,
                'from': src_name,
                'to': target,
                'field_offset': field_off,
                'rationale': rationale,
                'visual_fidelity': fidelity,
                'shape_checked': shape_checked,
            })
    return (bytes(out) if changes else data), changes


def apply_stage2_compat(data: bytes) -> tuple[bytes, list[dict]]:
    """Backward-compatible alias for apply_stage_compat (all stage levels)."""
    return apply_stage_compat(data)


def compatibility_report() -> dict:
    """Machine-readable map/provenance summary for build/evidence reports."""
    partial = {
        src: [dict(item) for item in entry['residual_shapes']]
        for src, entry in sorted(STAGE_COMPAT_MAP.items())
        if entry.get('residual_shapes')
    }
    return {
        'version': STAGE_COMPAT_VERSION,
        'proven_catalog_version': PROVEN_STAGE_CATALOG_VERSION,
        'proven_stage_count': len(PROVEN_STAGE_NAMES),
        'stock_stage_names': list(STOCK_GTR2_STAGE_NAMES),
        'velopark_runtime_proven_stage_names': list(
            VELOPARK_RUNTIME_PROVEN_STAGE_NAMES),
        'stage2_map': {src: dict(entry)
                       for src, entry in sorted(STAGE_COMPAT_MAP.items())},
        'stage_compat_map': {src: dict(entry)
                             for src, entry in sorted(STAGE_COMPAT_MAP.items())},
        'stage_compat_map_count': len(STAGE_COMPAT_MAP),
        'shape_checked_entry_count': sum(
            1 for e in STAGE_COMPAT_MAP.values()
            if 'shape' in e or 'shape_targets' in e),
        'unmappable_stage_names': dict(sorted(UNMAPPABLE_STAGE_NAMES.items())),
        'partial_shape_residuals': partial,
    }
