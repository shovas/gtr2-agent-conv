"""Conservative, versioned GSC/Formula Truck stage-2 shader compatibility map.

GTR2 material registration is name/template-driven.  Formula Truck (Reiza GSC
family) tracks use several stage-2 shader names that are absent from stock
GTR2 and from the runtime-proven converted GSC Velopark package.  Mapping is
data-driven, length-preserving (the fixed 64-byte shader-name field only), and
records a rationale + visual-fidelity caveat for every source->target pair.

The stock-GTR2 catalog below is the set of stage shader names observed in the
stock GTR2 track archives available in the standalone sandbox; the Velopark
catalog is the set observed in the E5 runtime-loaded converted Velopark
package.  Together they form the documented proven catalog used by the
full-closure audit.  Never fabricate a GTR2 template name: every map target is
checked to be in the proven catalog.
"""
from __future__ import annotations

import struct

import gmt_format
import gmt_layout

PROVEN_STAGE_CATALOG_VERSION = "stock-gtr2-plus-e5-velopark-20261218"
STAGE2_COMPAT_VERSION = "gsc-stage2-compat-v1-20261218"

STOCK_GTR2_STAGE_NAMES = (
    'L0CMAPT0', 'L0DIFFUSET0', 'L0DIFFUSET0LERPT1', 'L0DIFFUSET0T1',
    'L0DIFFUSET0XT1', 'L0NOLIGHTING', 'L0NONDIRECTIONALT0', 'L0SPECULART0',
    'L0SPECULART0XT1', 'L1BUMPSPECMAPT0', 'L1BUMPT0',
    'L1CMAPADDALPHAREFLECTT0', 'L1CMAPT0', 'L1DIFFUSET0', 'L1DIFFUSET0LERPT1',
    'L1DIFFUSET0T1', 'L1DIFFUSET0XT1', 'L1DIFFUSET0XT1T2',
    'L1DIFFUSET0XT1T2T3', 'L1DIFFUSET0XT1T2XT3', 'L1DIFFUSET0XT1XT2',
    'L1DIFFUSET0XT1XT2T3', 'L1NOLIGHTINGT0', 'L1SPECULARMAPT0',
    'L1SPECULART0', 'L1SPECULART0XT1', 'L1USEVERTEXONLY',
    'L2BUMPSPECMAPT0', 'L2BUMPSPECT0', 'L2BUMPT0',
    'L2CMAPADDALPHAREFLECTT0', 'L2CMAPSPECMAPADDGRAYSCALEREFLECTT0',
    'L2CMAPT0', 'L2DIFFUSET0', 'L2DIFFUSET0T1XT2XT3', 'L2DIFFUSET0XT1T2',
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

# All 15 stage-2 names catalogued by G100 as absent from stock GTR2 and the
# runtime-proven Velopark package.  Targets must remain in PROVEN_STAGE_NAMES.
STAGE2_COMPAT_MAP = {
    'DIFFUSENOFOG': {
        'target': 'L2DIFFUSET0',
        'rationale': 'Nearest stock glow material GPITGLOWA uses L2DIFFUSET0 '
                     'with the same 3-tier 1/1/1 shape and 3 texture entries; '
                     'G100 first candidate.',
        'visual_fidelity': 'stock diffuse glow stage; no fog attenuation',
    },
    'L2LIGHTFLAREHEADLIGHTS': {
        'target': 'L2DIFFUSET0',
        'rationale': 'Same 3-tier 1/1/1 shape (3 texture records) as stock '
                     'diffuse glow materials; no stock light-flare template '
                     'with matching slice count.',
        'visual_fidelity': 'glow billboards render as diffuse, flare effect lost',
    },
    'DIFFUSEALPHAMASK': {
        'target': 'DIFFUSEALPHASPEC',
        'rationale': 'Runtime-proven Velopark DIFFUSEALPHASPEC matches 3-tier '
                     '1/1/1 shape and alpha-diffuse role (crowd cutout).',
        'visual_fidelity': 'alpha diffuse/spec kept; mask-specific behavior approximated',
    },
    'RZSHADOWSHADER': {
        'target': 'L2DIFFUSET0',
        'rationale': 'Stock L2DIFFUSET0 matches 3-tier 1/1/1 shape (3 texture '
                     'records) and is runtime-proven on stock tracks.',
        'visual_fidelity': 'shadow planes render as diffuse dark surfaces',
    },
    'RZTS_FLAGANIMATION': {
        'target': 'DIFFUSEAOBUMPALPHASPEC',
        'rationale': 'Runtime-proven Velopark stage with exact 3-tier 1/1/3 '
                     'shape and 5 texture records for flag/crowd alpha-spec materials.',
        'visual_fidelity': 'flag texture animation not reproduced; static alpha-spec',
    },
    'RZGRASSSPRITES': {
        'target': 'DIFFUSEAOBUMPALPHASPEC',
        'rationale': 'Runtime-proven Velopark stage with exact 3-tier 1/1/3 '
                     'shape and 5 texture records for grass-blade alpha sprites.',
        'visual_fidelity': 'sprite-specific shader behavior simplified to alpha-spec',
    },
    'RZRUMBLESTRIP': {
        'target': 'DIFFUSEAOBUMPALPHASPEC',
        'rationale': 'Runtime-proven Velopark stage with exact 3-tier 1/1/3 '
                     'shape and 5 texture records; rumble alpha/diffuse role.',
        'visual_fidelity': 'rumble-strip specific effect simplified to alpha-spec',
    },
    'TERRAINV2BASIC': {
        'target': 'L2BUMPCMAPSPECMAPADDSPECULARREFLECTT0',
        'rationale': 'Runtime-proven Velopark stage with exact 3-tier 1/1/6 '
                     'shape and 8 texture records for terrain v2 material.',
        'visual_fidelity': 'terrain blend/normal map semantics approximated by stock-compatible stage',
    },
    'TREESHADERBB': {
        'target': 'ADVANCEDTREESHADER',
        'rationale': 'Runtime-proven Velopark tree stage with exact 3-tier '
                     '1/1/2 shape and 4 texture records (tree clusters).',
        'visual_fidelity': 'tree alpha/bb variant simplified to proven tree shader',
    },
    'TREESHADERALT': {
        'target': 'ADVANCEDTREESHADER',
        'rationale': 'Runtime-proven Velopark tree stage with exact 3-tier '
                     '1/1/2 shape and 4 texture records (bush clusters).',
        'visual_fidelity': 'alternate tree variant simplified to proven tree shader',
    },
    'ADVANCEDNONLINEDROADSHADERV2': {
        'target': 'ADVANCEDNONLINEDROADSHADER',
        'rationale': 'Runtime-proven Velopark stage with exact 3-tier 2/3/5 '
                     'shape and 10 texture records; V2 suffix dropped.',
        'visual_fidelity': 'V2 tweaks approximated by proven non-linear road shader',
    },
    'LINEDROADSHADERV2': {
        'target': 'LINEDROADSHADER',
        'rationale': 'Runtime-proven Velopark stage with exact 3-tier 2/3/5 '
                     'shape and 10 texture records; V2 suffix dropped.',
        'visual_fidelity': 'V2 tweaks approximated by proven lined road shader',
    },
    'SIMPLEROADSHADERV2': {
        'target': 'SIMPLEROADSHADER',
        'rationale': 'Runtime-proven Velopark stage with exact 3-tier 2/3/4 '
                     'shape and 9 texture records; V2 suffix dropped.',
        'visual_fidelity': 'V2 tweaks approximated by proven simple road shader',
    },
    'ADVANCEDROADSHADERV2': {
        'target': 'L2BUMPSPECMAPT0MULT1MULT2CUSTOM',
        'rationale': 'Runtime-proven Velopark stage with exact 3-tier 2/3/6 '
                     'shape and 11 texture records; no closer stock template.',
        'visual_fidelity': 'advanced road V2 details approximated; visual caveat',
    },
    'L2BUMPCMAPADDALPHAREFLECTT0': {
        'target': 'L2BUMPSPECMAPT0',
        'rationale': 'Stock/runtime-proven Velopark L2BUMPSPECMAPT0 matches '
                     'exact 3-tier 1/1/5 shape and 7 texture records.',
        'visual_fidelity': 'cubemap+alpha-reflect variant simplified to bump/spec template',
    },
}

# Assert every target is in the documented proven catalog at import time.
for _src, _entry in STAGE2_COMPAT_MAP.items():
    assert _entry['target'] in PROVEN_STAGE_NAMES, (_src, _entry['target'])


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


def apply_stage2_compat(data: bytes) -> tuple[bytes, list[dict]]:
    """Patch mapped stage-2 shader-name fields in one new-layout GMT.

    Returns ``(new_data, changes)``.  Only the exact 64-byte NUL-terminated
    shader field at material + 0x2a8 is touched; mesh/texture bytes are
    untouched.  Stock GTR2 data containing none of the map names is returned
    byte-identical.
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
    except Exception:
        return data, []
    out = bytearray(data)
    changes = []
    for start in starts:
        mat_base = obj_off + start
        field_off = (mat_base + gmt_format.MATERIAL_SHADER_OFF
                     + 2 * gmt_format.MATERIAL_SHADER_STRIDE)
        if field_off + 64 > len(out):
            continue
        src_name = data[field_off:field_off + 64].split(
            b'\0', 1)[0].decode('latin-1', 'replace').strip()
        entry = STAGE2_COMPAT_MAP.get(src_name.upper())
        if not entry:
            continue
        target = entry['target']
        raw_target = target.encode('ascii')
        if len(raw_target) >= 64:
            continue
        out[field_off:field_off + 64] = raw_target + b'\0' * (64 - len(raw_target))
        mat_name = tail[start:start + 64].split(
            b'\0', 1)[0].decode('latin-1', 'replace').strip()
        changes.append({
            'material': mat_name,
            'from': src_name,
            'to': target,
            'field_offset': field_off,
            'rationale': entry['rationale'],
            'visual_fidelity': entry['visual_fidelity'],
        })
    return (bytes(out) if changes else data), changes


def compatibility_report() -> dict:
    """Machine-readable map/provenance summary for build/evidence reports."""
    return {
        'version': STAGE2_COMPAT_VERSION,
        'proven_catalog_version': PROVEN_STAGE_CATALOG_VERSION,
        'proven_stage_count': len(PROVEN_STAGE_NAMES),
        'stock_stage_names': list(STOCK_GTR2_STAGE_NAMES),
        'velopark_runtime_proven_stage_names': list(
            VELOPARK_RUNTIME_PROVEN_STAGE_NAMES),
        'stage2_map': {
            src: dict(entry) for src, entry in sorted(STAGE2_COMPAT_MAP.items())
        },
    }
