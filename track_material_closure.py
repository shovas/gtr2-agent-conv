"""Active texture-record closure + provenance resolver for track packages.

Walks actual new-layout GMT material texture records (including gate>1 blob
strides) and resolves every referenced image basename against package/content
loose files and .gtr/.mas archives.  Missing names can be supplied from
read-only same-title source archives (exact or counter-suffix alias) with a
recorded source member/SHA-256, or mapped deterministically to an existing
package texture of the same role/family.  It never invents image bytes.
"""
from __future__ import annotations

import hashlib
import os
import re
import struct
from pathlib import Path

import gmt_format
import mas_tool

IMAGE_EXTENSIONS = ('.dds', '.tga', '.bmp', '.png', '.jpg', '.jpeg')
RESOLVER_VERSION = 'track-material-resolver-v3-20261228'

# Same-role/family fallback mappings for source assets absent from the whole
# read-only Formula Truck corpus (2026-12-18 §2.1). Targets must already exist in
# the package/content texture index.  Fields are remapped length-preservingly;
# no image data is fabricated.
FALLBACK_TEXTURE_MAP = {
    'flagb.dds': {
        'target': 'FLAGB00.DDS',
        'rationale': 'Static first-frame flag sheet FLAGB00.DDS from same source '
                     'family; exact FLAGB.DDS absent from whole source corpus.',
        'visual_fidelity': 'animated flag strip replaced by static first frame',
    },
    'flagbi.dds': {
        'target': 'FLAGBI00.DDS',
        'rationale': 'Static first-frame flag sheet FLAGBI00.DDS from same family.',
        'visual_fidelity': 'animated flag strip replaced by static first frame',
    },
    'flagc.dds': {
        'target': 'FLAGC00.DDS',
        'rationale': 'Static first-frame flag sheet FLAGC00.DDS from same family.',
        'visual_fidelity': 'animated flag strip replaced by static first frame',
    },
    'flagci.dds': {
        'target': 'FLAGCI00.DDS',
        'rationale': 'Static first-frame flag sheet FLAGCI00.DDS from same family.',
        'visual_fidelity': 'animated flag strip replaced by static first frame',
    },
    'flagd.dds': {
        'target': 'FLAGD00.DDS',
        'rationale': 'Static first-frame flag sheet FLAGD00.DDS from same family.',
        'visual_fidelity': 'animated flag strip replaced by static first frame',
    },
    'flagdi.dds': {
        'target': 'FLAGDI00.DDS',
        'rationale': 'Static first-frame flag sheet FLAGDI00.DDS from same family.',
        'visual_fidelity': 'animated flag strip replaced by static first frame',
    },
    'grlt.bmp': {
        'target': 'LIGHTFLAREGLO.TGA',
        'rationale': 'Generic source light-flare glow texture of the same role '
                     'as the absent green/red/yellow light BMPs.',
        'visual_fidelity': 'colour-specific glow bitmap replaced by shared flare glow',
    },
    'rdlt.bmp': {
        'target': 'LIGHTFLAREGLO.TGA',
        'rationale': 'Generic source light-flare glow texture of the same role.',
        'visual_fidelity': 'colour-specific glow bitmap replaced by shared flare glow',
    },
    'ylolt.bmp': {
        'target': 'LIGHTFLAREGLO.TGA',
        'rationale': 'Generic source light-flare glow texture of the same role.',
        'visual_fidelity': 'colour-specific glow bitmap replaced by shared flare glow',
    },
    'fencepole_s.dds': {
        'target': 'FENCEPOLE.DDS',
        'rationale': 'FENCEPOLE_S.DDS is absent from the whole read-only FT '
                     'source corpus (Interlagos/Caruaru/etc. provide FENCEPOLE, '
                     'FENCEPOLE_B and A..E diffuse/bump family members only); '
                     'use the same-material diffuse FENCEPOLE.DDS existing in '
                     'the package for the specular-map slot.',
        'visual_fidelity': 'specular map approximated by same-family fencepole '
                           'diffuse texture; pole detail kept, specular response inaccurate',
    },
    'rmbla_s.dds': {
        'target': 'RMBLA.DDS',
        'rationale': 'RMBLA_S.DDS is absent from the whole read-only FT source '
                     'corpus (source has RMBLA.DDS, RMBLA_B.DDS and '
                     'RMBLA_WORN.DDS only); use the same-material diffuse '
                     'RMBLA.DDS existing in the package for the specular-map slot.',
        'visual_fidelity': 'specular map approximated by same-family rumble-strip '
                           'diffuse texture; strip detail kept, specular response inaccurate',
    },
    'pitexit_conc_arrow.dds': {
        'target': 'CONC_STRIPED.DDS',
        'rationale': 'PITEXIT_CONC_ARROW.DDS is absent from the whole read-only '
                     'FT source corpus (only CONC_PITEXIT_ARROW.GMT references '
                     'it); use the same BuenosAires concrete pit-exit striped '
                     'texture CONC_STRIPED.DDS present in the package/content.',
        'visual_fidelity': 'missing concrete pit-exit arrow/stripe guide replaced '
                           'by striped concrete texture; arrow marking not reproduced',
    },
    'grass_multe.dds': {
        'target': 'GRASS_DIFFA.DDS',
        'rationale': 'GRASS_MULTE.DDS is absent from the whole read-only FT source '
                     'corpus (Salvador GRASSV2A terrain material references it; '
                     'GRASS_DIFFA/B/C/D are the available grass family members); '
                     'use the same-role grass diffuse GRASS_DIFFA.DDS present in '
                     'the package/content.',
        'visual_fidelity': 'missing grass multi/mask variation replaced by grass '
                           'diffuse A texture; terrain variation blending simplified',
    },
    'red-bricks.dds': {
        'target': 'REDBUILD_BRICKS.DDS',
        'rationale': 'RED-BRICKS.DDS is absent from the whole read-only FT source '
                     'corpus (Salvador ESTACIONAMENTO_BRICKS references it; source '
                     'provides REDBUILD_BRICKS/REDBUILD_BRICKS_B and BRICKS_2 '
                     'family members); use the same red-brick role texture '
                     'REDBUILD_BRICKS.DDS present in the package/content.',
        'visual_fidelity': 'missing red brick wall texture approximated by '
                           'same-family redbuild brick diffuse texture',
    },
    'fence_03.dds': {
        'target': 'FENCE_02.DDS',
        'rationale': 'RaceRoom2 source Imola_2008 Models/fence.gmt material '
                     'FENCE05 references FENCE_03.DDS, which is absent from the '
                     'whole RaceRoomTheGame2 source corpus (the location ships '
                     'FENCE_01/FENCE_02/FENCE_04_C/FENCE_05_C only); use the '
                     'same-family 512x512 chain-link FENCE_02.DDS present in the '
                     'package.',
        'visual_fidelity': 'missing chain-link fence variation replaced by '
                           'same-family chain-link fence diffuse; exact detail '
                           'pattern not reproduced',
    },
}


def is_image_name(name: str) -> bool:
    return bool(name) and name.lower().endswith(IMAGE_EXTENSIONS)


def _basename(name: str) -> str:
    return name.replace('\\', '/').rsplit('/', 1)[-1].strip().strip('"').lower()


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _trk_mesh_refs(trk_text: str) -> set[str]:
    """Unique lowercase MeshFile basenames from one TRK text."""
    refs = set()
    for raw in re.findall(r'(?im)^\s*MeshFile\s*=\s*(\S+)', trk_text):
        token = raw.strip().strip('"')
        if token:
            refs.add(_basename(token))
    return refs


def _package_trk_refs(package: Path) -> set[str]:
    refs: set[str] = set()
    trks = sorted(list(package.glob('*.trk')) + list(package.glob('*.TRK')))
    if trks:
        for trk in trks:
            refs |= _trk_mesh_refs(
                trk.read_text(encoding='latin-1', errors='replace'))
    return refs


def collect_package_gmts(package: Path,
                         content_dir: Path | None = None) -> dict[str, dict]:
    """Map lowercase GMT basename -> {label, data, archive, loose}."""
    package = Path(package)
    out: dict[str, dict] = {}
    roots = [package]
    if content_dir is not None and Path(content_dir).is_dir():
        roots.append(Path(content_dir))
    for root in roots:
        if not root.is_dir():
            continue
        for path in sorted(root.rglob('*')):
            if path.is_file() and path.suffix.lower() == '.gmt':
                rel = path.relative_to(root).as_posix()
                out.setdefault(path.name.lower(), {
                    'label': f'loose:{rel}', 'data': path.read_bytes(),
                    'archive': None, 'loose': str(path)})
    for root in roots:
        if not root.is_dir():
            continue
        for archive in sorted(list(root.glob('*.gtr'))
                              + list(root.glob('*.GTR'))
                              + list(root.glob('*.mas'))
                              + list(root.glob('*.MAS'))):
            try:
                _mt, entries = mas_tool.read_archive(archive)
            except Exception:
                continue
            for entry in entries:
                if not entry.name.lower().endswith('.gmt') or not entry.data:
                    continue
                key = _basename(entry.name)
                out.setdefault(key, {
                    'label': f'{archive.name}:{entry.name}',
                    'data': entry.data, 'archive': str(archive), 'loose': None})
    return out


def collect_package_texture_index(package: Path,
                                  content_dir: Path | None = None) -> set[str]:
    """All lowercase member/loose basenames available in package/content."""
    names: set[str] = set()
    roots = [Path(package)]
    if content_dir is not None and Path(content_dir).is_dir():
        roots.append(Path(content_dir))
    for root in roots:
        if not root.is_dir():
            continue
        for path in root.rglob('*'):
            if path.is_file() and path.suffix.lower() not in ('.gtr', '.mas'):
                names.add(path.name.lower())
        for archive in sorted(p for p in root.rglob('*')
                              if p.is_file() and p.suffix.lower() in ('.gtr', '.mas')):
            try:
                _mt, entries = mas_tool.read_archive(archive, read_data=False)
            except Exception:
                continue
            for entry in entries:
                names.add(_basename(entry.name))
    return names


def _stock_shared_dir() -> Path | None:
    """GTR2 stock shared location archive directory (read-only reference)."""
    try:
        from corpus_paths import CORPUS_ROOT
    except Exception:
        return None
    shared = Path(CORPUS_ROOT) / "GTR2Steam" / "GameData" / "Locations" / "shared"
    return shared if shared.is_dir() else None


def _mounted_mas_names(package: Path) -> set[str]:
    """Lowercase archive names mounted by the package TRK ``MASFile=`` lines."""
    mounted: set[str] = set()
    for trk in sorted(list(Path(package).glob('*.trk'))
                      + list(Path(package).glob('*.TRK'))):
        try:
            text = trk.read_text(encoding='latin-1', errors='replace')
        except OSError:
            continue
        for match in re.finditer(r'(?im)^\s*MASFile\s*=\s*([^\s]+)\s*$', text):
            mounted.add(Path(match.group(1).replace('\\', '/')).name.lower())
    return mounted


def _mounted_stock_shared_members(package: Path) -> set[str]:
    """Basenames inside stock shared archives explicitly mounted by package TRKs.

    Loose RaceRoom/F1-style TRKs list ``MASFile=`` archives rather than
    exposing their members on disk.  Animated materials such as ``ptlit.tga``
    (gate 5) resolve their numbered frames (``PTLIT00.DDS``..) and skybox TRK
    refs such as ``day.gmt`` resolve only when the mounted archive actually
    contains them, so only archives named by the package's own TRK lines count.
    """
    mounted = _mounted_mas_names(package)
    if not mounted:
        return set()
    shared = _stock_shared_dir()
    if shared is None:
        return set()
    names: set[str] = set()
    try:
        archives = list(shared.iterdir())
    except OSError:
        return set()
    for archive in archives:
        if not archive.is_file() or archive.name.lower() not in mounted:
            continue
        try:
            _mt, entries = mas_tool.read_archive(archive, read_data=False)
        except Exception:
            continue
        for entry in entries:
            names.add(_basename(entry.name))
    return names


def collect_mounted_package_texture_index(
        package: Path, trk: Path | str | bytes,
        content_dir: Path | None = None) -> tuple[set[str], dict]:
    """Index loose images and archives mounted by exactly one TRK.

    Unlike :func:`collect_package_texture_index`, this does not make members
    of unreferenced package/content archives available. Archive references are
    resolved by an explicit path/SearchPath first, then by a unique basename
    across the permitted package/content roots. Duplicate basename candidates
    are reported and excluded. Only stock shared archives named by this TRK
    are considered. The returned index contains lowercase image basenames.
    """
    package = Path(package).resolve()
    content_root = (Path(content_dir).resolve()
                    if content_dir is not None
                    and Path(content_dir).is_dir() else None)
    roots = [package]
    if content_root is not None and content_root != package:
        roots.append(content_root)

    if isinstance(trk, bytes):
        text = trk.decode('latin-1', errors='replace')
        trk_label = '<bytes>'
    else:
        candidate = (Path(trk) if isinstance(trk, Path)
                     or '\n' not in str(trk) else None)
        if candidate is not None and candidate.is_file():
            text = candidate.read_text(encoding='latin-1', errors='replace')
            trk_label = str(candidate)
        else:
            text = str(trk)
            trk_label = '<text>'

    search_paths: list[str] = []
    mas_refs: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.split('//', 1)[0]
        match = re.match(r'^\s*(SearchPath|MASFile)\s*=\s*(.*?)\s*$',
                         line, re.I)
        if not match:
            continue
        value = match.group(2).strip().strip('"')
        if not value:
            continue
        if match.group(1).lower() == 'searchpath':
            search_paths.append(value)
        else:
            mas_refs.append(value)

    diagnostics = {
        'trk': trk_label,
        'search_paths': search_paths,
        'mounted_refs': [],
        'ambiguous_archives': [],
        'missing_archives': [],
        'unreadable_archives': [],
        'loose_image_files': 0,
        'indexed_archive_members': 0,
        'mounted_stock_archives': [],
        'mounted_stock_member_names': [],
        'mounted_stock_all_member_names': [],
    }
    loose_images = [
        path for root in roots for path in root.rglob('*')
        if path.is_file() and is_image_name(path.name)
    ]
    index = {path.name.lower() for path in loose_images}
    diagnostics['loose_image_files'] = len(loose_images)
    diagnostics['loose_image_names'] = len(index)

    archives: list[Path] = []
    for root in roots:
        archives.extend(path.resolve() for path in root.rglob('*')
                        if path.is_file()
                        and path.suffix.lower() in ('.gtr', '.mas'))
    archives = sorted(set(archives), key=lambda p: str(p).lower())
    by_basename: dict[str, list[Path]] = {}
    for archive in archives:
        by_basename.setdefault(archive.name.lower(), []).append(archive)

    def under(path: Path, root: Path) -> bool:
        try:
            path.relative_to(root)
            return True
        except ValueError:
            return False

    def explicit_candidates(ref: str) -> list[Path]:
        rel = Path(ref.replace('\\', '/'))
        found: list[Path] = []
        # Direct package/content-relative MASFile path.
        for root in roots:
            candidate = (root / rel).resolve()
            if under(candidate, root) and candidate.is_file():
                found.append(candidate)
        # TRK SearchPath order is used only when it uniquely selects an
        # archive path. Never search outside package/content roots.
        for search in search_paths:
            search_rel = Path(search.replace('\\', '/'))
            for root in roots:
                candidate = (root / search_rel / rel).resolve()
                if under(candidate, root) and candidate.is_file():
                    found.append(candidate)
        return sorted(set(p for p in found
                          if p.suffix.lower() in ('.gtr', '.mas')),
                      key=lambda p: str(p).lower())

    shared_root = _stock_shared_dir()
    seen_refs: set[str] = set()
    for raw_ref in mas_refs:
        ref = raw_ref.replace('\\', '/')
        basename = Path(ref).name.lower()
        if not basename:
            continue
        ref_key = ref.lower()
        if ref_key in seen_refs:
            continue
        seen_refs.add(ref_key)
        explicit = explicit_candidates(ref)
        candidates = explicit if explicit else by_basename.get(basename, [])
        # A named stock archive is eligible only when no local/content archive
        # resolves the same reference. This prevents shared fallback masking a
        # local ambiguous archive selection.
        shared = None
        if shared_root is not None:
            try:
                stock_candidates = sorted(
                    (path.resolve() for path in shared_root.iterdir()
                     if path.is_file() and path.name.lower() == basename),
                    key=lambda path: str(path).lower())
            except OSError:
                stock_candidates = []
            if len(stock_candidates) == 1:
                shared = stock_candidates[0]
            elif len(stock_candidates) > 1:
                diagnostics['ambiguous_archives'].append({
                    'reference': raw_ref,
                    'candidates': [str(path) for path in stock_candidates],
                    'source': 'stock_shared',
                })
        if len(candidates) > 1:
            diagnostics['ambiguous_archives'].append({
                'reference': raw_ref,
                'candidates': [str(path) for path in candidates],
            })
            continue
        archive = candidates[0] if candidates else shared
        if archive is None:
            diagnostics['missing_archives'].append(raw_ref)
            continue
        if archive == shared:
            diagnostics['mounted_stock_archives'].append(basename)
        diagnostics['mounted_refs'].append({
            'reference': raw_ref, 'archive': str(archive),
            'stock_shared': archive == shared,
        })
        try:
            _mt, entries = mas_tool.read_archive(archive, read_data=False)
        except Exception as exc:
            diagnostics['unreadable_archives'].append({
                'reference': raw_ref, 'archive': str(archive),
                'error': type(exc).__name__,
            })
            continue
        for entry in entries:
            name = _basename(entry.name)
            if archive == shared:
                diagnostics['mounted_stock_all_member_names'].append(name)
            if is_image_name(name):
                index.add(name)
                diagnostics['indexed_archive_members'] += 1
                if archive == shared:
                    diagnostics['mounted_stock_member_names'].append(name)

    return index, diagnostics


def active_texture_refs_in_gmt(label: str, data: bytes) -> list[dict]:
    """Return active texture-record refs from all materials in one GMT."""
    parsed = gmt_format.parse_gmt(label, data)
    refs = []
    for material in parsed.materials:
        for rec in gmt_format.material_texture_records(material):
            name = rec['name']
            if not is_image_name(name):
                continue
            refs.append({
                'gmt': label,
                'material': material.name,
                'slot': rec['slot'],
                'name': name,
                'basename': _basename(name),
                'gate': rec['gate'],
                'field_offset': rec['field_offset'],
                'record_length': rec['record_length'],
            })
    return refs


def _active_refs_by_name(package: Path,
                         content_dir: Path | None = None,
                         trk_refs: set[str] | None = None) -> dict[str, list[dict]]:
    gmts = collect_package_gmts(package, content_dir)
    if trk_refs is None:
        trk_refs = _package_trk_refs(Path(package))
    by_name: dict[str, list[dict]] = {}
    for key in sorted(gmts):
        if trk_refs and key not in trk_refs:
            continue
        entry = gmts[key]
        try:
            refs = active_texture_refs_in_gmt(entry['label'], entry['data'])
        except Exception:
            continue
        for ref in refs:
            by_name.setdefault(ref['basename'], []).append(ref)
    return by_name


# module-level source archive index cache: tuple(root strings) -> index dict
_SOURCE_INDEX_CACHE: dict[tuple[str, ...], dict[str, list[tuple[Path, str]]]] = {}


def _source_archive_index(source_roots: list[Path] | tuple[Path, ...]) -> dict[str, list[tuple[Path, str]]]:
    key = tuple(str(Path(r).resolve()) for r in source_roots)
    cached = _SOURCE_INDEX_CACHE.get(key)
    if cached is not None:
        return cached
    index: dict[str, list[tuple[Path, str]]] = {}
    for root in source_roots:
        root = Path(root)
        if not root.is_dir():
            continue
        # loose files
        for path in sorted(root.rglob('*')):
            if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS:
                index.setdefault(path.name.lower(), []).append((path, ''))
        # archives (header-only scan; data loaded only on match)
        for archive in sorted(
                list(root.rglob('*.mas')) + list(root.rglob('*.MAS'))
                + list(root.rglob('*.gtr')) + list(root.rglob('*.GTR'))
                + list(root.rglob('*.gtl')) + list(root.rglob('*.GTL'))):
            try:
                _mt, entries = mas_tool.read_archive(archive, read_data=False)
            except Exception:
                continue
            for entry in entries:
                base = _basename(entry.name)
                if is_image_name(base):
                    index.setdefault(base, []).append((archive, entry.name))
    _SOURCE_INDEX_CACHE[key] = index
    return index


def _load_source_candidate(path: Path, member: str,
                           media_key: str | None = None) -> tuple[bytes, int | None]:
    if not member:
        data, etype = path.read_bytes(), None
    else:
        _mt, entries = mas_tool.read_archive(path)
        data = etype = None
        for entry in entries:
            if entry.name == member and entry.data is not None:
                data, etype = entry.data, entry.type
                break
        if data is None:
            raise KeyError(f'{member} not found in {path}')
    # RaceRoom keeps loose media JCA-wrapped (the `volvo` key) while the same
    # title's MAS entries in other families are plain; decrypt only wrapped
    # candidates so copied bytes are valid GTR2 images.
    if media_key and data[:4] == b'\x0f\xb1\xff\xff':
        import media_tool
        data = media_tool.decrypt_jca_bytes(data, key_name=media_key)
    return data, etype


def animated_frame_names(name: str,
                        texture_index: set[str]) -> list[str]:
    """Numbered frame members satisfying an animated (gate>1) base texture.

    rF1/GTR2 animated materials keep the base name (e.g. ``FLAGBRIT.TGA``)
    in the material record and resolve numbered frames such as
    ``FLAGBRIT00.DDS`` / ``FLAGBRIT01.DDS`` at load time.  Remapping the field
    to a single frame would break that sequence, so closure treats the base
    as resolved when at least one numbered member exists.
    """
    stem, ext = os.path.splitext(name)
    stem = stem.lower()
    exts = [ext.lower()] + [e for e in IMAGE_EXTENSIONS
                            if e != ext.lower()]
    found = []
    for frame in ("00", "01", "02", "03"):
        for candidate_ext in exts:
            cand = stem + frame + candidate_ext
            if cand in texture_index and cand not in found:
                found.append(cand)
    return found


def _alias_names(name: str) -> list[str]:
    stem, ext = os.path.splitext(name)
    out = []
    for suffix in ('00', '01', '02', '_00', '_01', '_02'):
        out.append((stem + suffix + ext).lower())
    return out


def _alias_names_any_ext(name: str) -> list[str]:
    """Counter-suffix aliases across image extensions (e.g. TGA -> 00.DDS)."""
    stem, ext = os.path.splitext(name)
    ext = ext.lower()
    exts = [ext] + [e for e in IMAGE_EXTENSIONS if e != ext]
    out = []
    for suffix in ('00', '01', '02', '_00', '_01', '_02'):
        for candidate_ext in exts:
            out.append((stem + suffix + candidate_ext).lower())
    return out


def _choose_texture_archive(package: Path) -> tuple[Path | None, bool]:
    """Return (archive, exists) for adding resolved texture members."""
    best = None
    best_count = -1
    for archive in sorted(list(Path(package).glob('*.gtr'))
                          + list(Path(package).glob('*.GTR'))
                          + list(Path(package).glob('*.mas'))
                          + list(Path(package).glob('*.MAS'))):
        try:
            _mt, entries = mas_tool.read_archive(archive, read_data=False)
        except Exception:
            continue
        count = sum(1 for e in entries if is_image_name(_basename(e.name)))
        score = count * 2 + (100 if 'texture' in archive.name.lower() else 0)
        if score > best_count:
            best_count = score
            best = archive
    if best is not None:
        return best, True
    return None, False


def _append_trk_masfile(package: Path, archive_name: str) -> list[str]:
    changed = []
    for trk in sorted(list(Path(package).glob('*.trk'))
                      + list(Path(package).glob('*.TRK'))):
        text = trk.read_text(encoding='latin-1', errors='replace')
        if re.search(r'(?im)^\s*MASFile\s*=\s*' + re.escape(archive_name) + r'\s*$',
                     text):
            continue
        text = text.replace('\r\n', '\n')
        lines = text.splitlines()
        insert_at = None
        for i, line in enumerate(lines):
            if re.match(r'(?i)^\s*MASFile\s*=', line):
                insert_at = i + 1
        if insert_at is None:
            # Loose RaceRoom-style TRKs have SearchPath lines but no MASFile
            # header; never insert before the CUBEASF header line.
            for i, line in enumerate(lines):
                if re.match(r'(?i)^\s*SearchPath\s*=', line):
                    insert_at = i + 1
        if insert_at is None:
            insert_at = 1 if lines else 0
        lines.insert(insert_at, f'MASFile={archive_name}')
        trk.write_bytes(('\r\n'.join(lines) + '\r\n').encode('latin-1'))
        changed.append(trk.name)
    return changed


def _patch_gmt_remaps(data: bytes, label: str, pending_remaps: dict[str, dict],
                      report: dict) -> tuple[bytes, bool]:
    """Apply length-preserving texture-name field remaps to one GMT blob."""
    try:
        obj_off, _flags, _magic = struct.unpack_from('<II16s', data, 0)
        if obj_off < 8 or obj_off + 8 > len(data):
            return data, False
        tail = data[obj_off:]
        _h0, _h1, count = struct.unpack_from('<HHI', tail, 0)
        if count <= 0 or count > 4096:
            return data, False
        starts = gmt_format._find_material_starts(tail, count)
        if len(starts) != count:
            return data, False
        parsed = gmt_format.parse_gmt(label, data)
        out = bytearray(data)
        changed = False
        for material, start in zip(parsed.materials, starts):
            for rec in gmt_format.material_texture_records(material):
                base = _basename(rec['name'])
                if base not in pending_remaps:
                    continue
                info = pending_remaps[base]
                field_abs = obj_off + start + rec['field_offset']
                target = info['target'].encode('ascii')[:63]
                out[field_abs:field_abs + 64] = (
                    target + b'\0' * (64 - len(target)))
                changed = True
                report['remapped_fields'].append({
                    'gmt': label, 'material': material.name,
                    'slot': rec['slot'], 'from': rec['name'],
                    'to': info['target'],
                    'rationale': info['rationale'],
                    'fidelity_caveat': info['fidelity_caveat'],
                })
        return (bytes(out) if changed else data), changed
    except Exception:
        return data, False


def resolve_package_active_textures(
        package: Path, source_roots: list[Path] | tuple[Path, ...],
        *, content_dir: Path | None = None,
        mounted_shared_from: Path | None = None,
        gmt_precedence_from: Path | None = None,
        fallback_map: dict[str, dict] | None = None,
        target_archive: Path | None = None,
        trk_refs: set[str] | None = None,
        source_media_key: str | None = None,
        exact_source_only: bool = False) -> dict:
    """Resolve all active texture refs above into a provenance report.

    By default, resolution may use source aliases and package-local/fallback
    field remaps after exact source members. With ``exact_source_only=True``,
    only unambiguous exact same-title source archive or loose-image members are
    added; animation sequences, counter aliases, same-stem extensions and
    fallback field patches are skipped and unresolved names remain unchanged.
    ``mounted_shared_from`` identifies the selected TRK directory when the
    output archive lives on a separate SearchPath.
    ``gmt_precedence_from`` places that selected layout's GMTs before sibling
    content with colliding basenames.
    """
    package = Path(package)
    fallback = fallback_map if fallback_map is not None else FALLBACK_TEXTURE_MAP
    trk_refs = trk_refs if trk_refs is not None else _package_trk_refs(package)
    gmt_package = gmt_precedence_from if gmt_precedence_from is not None else package
    by_name = _active_refs_by_name(gmt_package, content_dir, trk_refs)
    package_texture_index = collect_package_texture_index(package, content_dir)
    mounted_shared_index = _mounted_stock_shared_members(
        mounted_shared_from if mounted_shared_from is not None else package)
    texture_index = package_texture_index | mounted_shared_index
    frame_index = texture_index
    source_index = _source_archive_index(source_roots) if source_roots else {}
    missing = sorted(name for name in by_name if name not in texture_index)

    report = {
        'version': RESOLVER_VERSION,
        'package': str(package),
        'source_roots': [str(Path(r)) for r in source_roots],
        'trk_refs': len(trk_refs),
        'source_media_key': source_media_key,
        'exact_source_only': exact_source_only,
        'active_texture_names': len(by_name),
        'initial_missing': missing,
        'resolved': [],
        'added_members': [],
        'remapped_fields': [],
        'unresolved': [],
        'target_archive': None,
        'trk_changed': [],
        'no_fabrication': True,
    }
    if not missing:
        return report

    def add_member(name_lower: str, data: bytes, provenance: dict) -> dict:
        nonlocal target_archive
        archive = target_archive
        if archive is None:
            archive, exists = _choose_texture_archive(package)
            if archive is None:
                archive = package / 'ResolvedTextures.gtr'
                exists = False
            target_archive = archive
            report['target_archive'] = str(archive)
            if not exists:
                mas_tool.write_archive(archive, [], mas_type=0)
                report['trk_changed'] = _append_trk_masfile(
                    package, archive.name)
        try:
            mt, entries = mas_tool.read_archive(archive)
        except Exception:
            mt, entries = 0, []
        existing = {_basename(e.name): e for e in entries}
        if name_lower in existing:
            return {'name': existing[name_lower].name, 'already_present': True}
        display = provenance.get('display_name', name_lower)
        entry = mas_tool.Entry(
            name=display, offset=0, size=len(data), zsize=0,
            type=provenance.get('entry_type') or 0, flags=0, data=data)
        entries.append(entry)
        mas_tool.write_archive(archive, entries, mas_type=mt or 0)
        texture_index.add(name_lower)
        report['added_members'].append({
            'name': display, 'target_archive': archive.name,
            'bytes': len(data), 'sha256': _sha256(data)})
        return {'name': display, 'already_present': False}

    pending_remaps: dict[str, dict] = {}
    for name_lower in missing:
        sample = by_name[name_lower][0]
        display_name = Path(sample['name'].replace('\\', '/')).name
        # 1) exact source member (collect all variants, choose majority hash)
        candidates = []
        for path, member in source_index.get(name_lower, []):
            try:
                data, etype = _load_source_candidate(
                    path, member, source_media_key)
            except Exception:
                continue
            candidates.append((path, member, data, etype))
        if (not exact_source_only and not candidates
                and sample.get('gate', 1) > 1):
            frames = animated_frame_names(display_name, frame_index)
            if frames:
                report['resolved'].append({
                    'missing_name': display_name, 'action':
                    'animated_frame_sequence', 'fallback': False,
                    'frames': frames, 'target': display_name,
                    'target_basename': name_lower,
                    'occurrences': len(by_name[name_lower]),
                    'source': 'mounted_shared_mas'
                              if all(f not in package_texture_index for f in frames)
                              else 'package',
                    'fidelity_caveat': 'base name retained for engine '
                                       'numbered-frame animation',
                })
                continue
        alias_hit = None
        if not exact_source_only and not candidates:
            # 2) source counter-suffix alias (BASE00.EXT etc)
            for alias in _alias_names(display_name):
                if alias in source_index:
                    path, member = source_index[alias][0]
                    try:
                        data, etype = _load_source_candidate(
                            path, member, source_media_key)
                    except Exception:
                        continue
                    alias_hit = (alias, path, member, data, etype)
                    break
            if alias_hit is not None:
                alias, path, member, data, etype = alias_hit
                added = add_member(name_lower, data, {
                    'display_name': display_name, 'entry_type': etype})
                report['resolved'].append({
                    'missing_name': display_name, 'action': 'added_source_alias',
                    'fallback': False, 'source_alias': alias,
                    'source_path': str(path), 'source_member': member,
                    'source_sha256': _sha256(data), 'bytes': len(data),
                    'target_archive': report.get('target_archive') or '',
                    'target_member': added.get('name'),
                    'occurrences': len(by_name[name_lower]),
                    'fidelity_caveat': 'same-family counter-suffix source alias',
                })
                continue
        # 2b) package-local counter-suffix alias or same-stem image sibling
        if not exact_source_only and not candidates and not alias_hit:
            pkg_alias = next((a for a in _alias_names(display_name)
                              if a in texture_index), None)
            if pkg_alias is None:
                # Animated/series sheets often ship as DDS while the material
                # field keeps a source TGA/BMP extension (rF1 maps archives
                # ship ESSFLAG00.DDS/FLAGBRIT00.DDS for ESSFLAG.TGA/FLAGBRIT.TGA).
                pkg_alias = next(
                    (a for a in _alias_names_any_ext(display_name)
                     if a in texture_index), None)
            if pkg_alias:
                pending_remaps[name_lower] = {
                    'target': pkg_alias.upper(),
                    'target_basename': pkg_alias,
                    'rationale': 'package same-family counter-suffix texture',
                    'fidelity_caveat': 'same-family counter-suffix alias',
                    'display_name': display_name,
                    'occurrences': len(by_name[name_lower]),
                }
                continue
            stem = os.path.splitext(display_name)[0].lower()
            ext_order = ('.dds', '.tga', '.bmp', '.png', '.jpg', '.jpeg')
            siblings = sorted(
                (os.path.splitext(n)[1].lower(), n)
                for n in texture_index
                if is_image_name(n) and os.path.splitext(n)[0].lower() == stem)
            siblings.sort(key=lambda e: ext_order.index(e[0])
                          if e[0] in ext_order else len(ext_order))
            if siblings:
                target = siblings[0][1]
                pending_remaps[name_lower] = {
                    'target': target.upper(),
                    'target_basename': target,
                    'rationale': 'package same-stem texture with another '
                                 'image extension',
                    'fidelity_caveat': 'same material texture, extension alias',
                    'display_name': display_name,
                    'occurrences': len(by_name[name_lower]),
                }
                continue
        if candidates:
            by_hash: dict[str, list] = {}
            for c in candidates:
                by_hash.setdefault(_sha256(c[2]), []).append(c)
            if exact_source_only and len(by_hash) > 1:
                report['unresolved'].append({
                    'name': display_name, 'basename': name_lower,
                    'occurrences': len(by_name[name_lower]),
                    'reason': 'ambiguous_exact_source_payloads',
                    'source_variants': sorted(by_hash),
                    'samples': [{'gmt': r['gmt'], 'material': r['material'],
                                 'slot': r['slot']}
                                for r in by_name[name_lower][:4]],
                })
                continue
            # Majority variant wins; tie broken by lexicographically first path
            best_hash = sorted(
                by_hash, key=lambda h: (-len(by_hash[h]),
                                        str(by_hash[h][0][0]),
                                        str(by_hash[h][0][1])))[0]
            group = sorted(by_hash[best_hash],
                           key=lambda c: (str(c[0]), str(c[1])))
            path, member, data, etype = group[0]
            added = add_member(name_lower, data, {
                'display_name': display_name, 'entry_type': etype})
            variants = sorted(by_hash)
            report['resolved'].append({
                'missing_name': display_name, 'action': 'added_source_member',
                'fallback': False, 'source_path': str(path),
                'source_member': member, 'source_sha256': best_hash,
                'bytes': len(data), 'source_variants': variants,
                'variant_count': len(group), 'candidate_count': len(candidates),
                'target_archive': report.get('target_archive') or '',
                'target_member': added.get('name'),
                'occurrences': len(by_name[name_lower]),
                'fidelity_caveat': 'exact source member copied byte-for-byte',
            })
            continue
        # 3) package-local fallback mapping to existing same-role texture
        fb = None if exact_source_only else fallback.get(name_lower)
        if fb:
            target = fb['target']
            target_base = _basename(target)
            if target_base in texture_index:
                pending_remaps[name_lower] = {
                    'target': target,
                    'target_basename': target_base,
                    'rationale': fb.get('rationale', ''),
                    'fidelity_caveat': fb.get('visual_fidelity', ''),
                    'display_name': display_name,
                    'occurrences': len(by_name[name_lower]),
                }
                continue
        report['unresolved'].append({
            'name': display_name, 'basename': name_lower,
            'occurrences': len(by_name[name_lower]),
            'samples': [{'gmt': r['gmt'], 'material': r['material'],
                         'slot': r['slot']} for r in by_name[name_lower][:4]],
        })

    # Apply fallback field remaps to package archives and loose GMTs in place.
    if pending_remaps:
        for archive in sorted(list(package.glob('*.gtr'))
                              + list(package.glob('*.GTR'))
                              + list(package.glob('*.mas'))
                              + list(package.glob('*.MAS'))):
            try:
                mt, entries = mas_tool.read_archive(archive)
            except Exception:
                continue
            changed = False
            for entry in entries:
                if not entry.name.lower().endswith('.gmt') or not entry.data:
                    continue
                before = len(report['remapped_fields'])
                out, entry_changed = _patch_gmt_remaps(
                    entry.data, entry.name, pending_remaps, report)
                for item in report['remapped_fields'][before:]:
                    item['archive'] = archive.name
                if entry_changed:
                    entry.data = out
                    changed = True
            if changed:
                mas_tool.write_archive(archive, entries, mas_type=mt or 0)
        for gmt_path in sorted(package.rglob('*')):
            if not (gmt_path.is_file()
                    and gmt_path.suffix.lower() == '.gmt'):
                continue
            data = gmt_path.read_bytes()
            label = f'loose:{gmt_path.relative_to(package).as_posix()}'
            before = len(report['remapped_fields'])
            out, changed = _patch_gmt_remaps(
                data, label, pending_remaps, report)
            for item in report['remapped_fields'][before:]:
                item['file'] = str(gmt_path.relative_to(package))
            if changed:
                gmt_path.write_bytes(out)
        for name_lower, info in sorted(pending_remaps.items()):
            report['resolved'].append({
                'missing_name': info['display_name'],
                'action': 'remapped_field_to_existing',
                'fallback': True, 'target': info['target'],
                'target_basename': info['target_basename'],
                'rationale': info['rationale'],
                'fidelity_caveat': info['fidelity_caveat'],
                'occurrences': info['occurrences'],
            })

    # Re-scan to confirm closure and reject any silent unresolved leftovers.
    mounted_shared_after = _mounted_stock_shared_members(
        mounted_shared_from if mounted_shared_from is not None else package)
    texture_index_after = (collect_package_texture_index(package, content_dir)
                           | mounted_shared_after)
    frame_index_after = texture_index_after
    # Exact-only resolution adds image members but never patches a GMT field.
    # The initial active-ref index is therefore still authoritative, and
    # `texture_index_after` above verifies the newly written members. Avoid a
    # second full read/decompression of every package GMT in this mode. The
    # default path may patch fields, so it must rebuild the index after edits.
    by_name_after = (by_name if exact_source_only else
                     _active_refs_by_name(gmt_package, content_dir, trk_refs))
    still_missing = sorted(
        name for name in by_name_after
        if name not in texture_index_after
        and not any(r.get('gate', 1) > 1
                    and animated_frame_names(name, frame_index_after)
                    for r in by_name_after[name]))
    report['unresolved'] = sorted(
        {item['basename'] for item in report['unresolved']}
        | set(still_missing))
    report['active_texture_names_after'] = len(by_name_after)
    report['complete'] = not report['unresolved']
    return report
