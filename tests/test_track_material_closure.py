"""Quick-tier tests for 2026-12-18/2026-12-18 track material/texture closure + stage compat."""
import os
import struct
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import gmt_format
import gmt_layout
import gsc_stage_compat
import mas_tool
import track_material_closure as tmc
import track_package_report as reporter
import track_to_gtr2

BASELINE_STAGE_COMPAT_KEYS = (
    'DIFFUSENOFOG', 'L2LIGHTFLAREHEADLIGHTS', 'DIFFUSEALPHAMASK',
    'RZSHADOWSHADER', 'RZTS_FLAGANIMATION', 'RZGRASSSPRITES',
    'RZRUMBLESTRIP', 'TERRAINV2BASIC', 'TREESHADERBB', 'TREESHADERALT',
    'ADVANCEDNONLINEDROADSHADERV2', 'LINEDROADSHADERV2',
    'SIMPLEROADSHADERV2', 'ADVANCEDROADSHADERV2',
    'L2BUMPCMAPADDALPHAREFLECTT0',
)

OBSERVED_UNPROVEN_STAGE_NAMES = (
    'ADVANCEDNONLINEDROADSHADERV2', 'ADVANCEDROADSHADERV2',
    'ADVANCEDRUNOFFNONLINEDROADSHADERV2', 'AOBUMPSPECCUBEALPHAREFLECT',
    'DIFFUSEALPHAMASK', 'DIFFUSEALPHASPECBUMPMAPSHADOWMAP',
    'DIFFUSEBUMPPARALLAXALPHASPEC', 'DIFFUSENOFOG', 'GRASSSHADERALT',
    'GRASSSHADERSHAREDDETAIL', 'L0CMAPSPECT0', 'L0SCREENT0',
    'L0SPECULARMAPT0', 'L1BUMPT0XT1', 'L1CMAPLERPALPHAREFLECTT0',
    'L1CMAPSPECT0', 'L1DIFFUSET0T1XT2', 'L1T0MULT1LERPT2T3ALPHACUSTOM',
    'L2BUMPCMAPADDALPHAREFLECTT0', 'L2BUMPCMAPSPECMAPT0',
    'L2BUMPSPECMAPT0CUSTOM', 'L2BUMPSPECMAPT0MULT1CUSTOM', 'L2BUMPT0XT1',
    'L2CMAPADDT0CUSTOM', 'L2CMAPLERPALPHAREFLECTT0',
    'L2CMAPSPECMAPADDALPHAREFLECTT0', 'L2CMAPSPECT0XT1', 'L2CMAPT0XT1',
    'L2LIGHTFLAREHEADLIGHTS', 'L2SPECULART0XT1', 'LINEDROADSHADERV2',
    'ROADSKIDOVERLAY', 'RZDIFFUSEAOBUMPSPECCUBESPECALPHAREFLECT',
    'RZDIFFUSESHADOWMAPALPHA', 'RZFLAGANIMATION', 'RZFOILAGESPRITES',
    'RZGRASSDECAL', 'RZGRASSSPRITES', 'RZGRASSSPRITES2',
    'RZROADONESURFACEAOALPHAMAP', 'RZROADONESURFACETWODIFFUSEGROOVED',
    'RZRUMBLESTRIP', 'RZRUMBLESTRIPADVANCED', 'RZRUMBLESTRIPALT',
    'RZSHADOWSHADER', 'RZTREESHADERADV2', 'RZTS_FLAGANIMATION',
    'RZTS_WATERADVSHADER', 'RZTS_WATERSHADER', 'SIMPLEROADSHADERV2',
    'SRPLDX9MOON01', 'SRPLDX9MOONGLOW01', 'SRPLDX9SKY', 'SRPLDX9SKY02',
    'SRPLDX9SUN01', 'SRPLL25SPECULARMAPT0', 'TERRAINV2ABC',
    'TERRAINV2ALTERNATEMIX', 'TERRAINV2BASIC', 'TERRAINV2D', 'TERRAINV2E',
    'TERRAINV2EUABC', 'TERRAINV2MAPPEDVC', 'TERRAINV2MAPPEDVCABC',
    'TERRAINV2MAPPEDVCD', 'TERRAINV2ROADVERGE', 'TERRAINV2ROCKROADVERGE',
    'TLDIFFUSESPECULARALPHAMAP', 'TREESHADERALT', 'TREESHADERBASIC',
    'TREESHADERBB',
)


def _gmt(materials, stage_tails=None, gates=None):
    """Build a minimal new-layout GMT with material texture records.

    materials: iterable of (name, stages, texture_names, extra_bytes).
    Optional stage_tails/gates set the 2026-12-18 material shape fields for all
    materials (defaults preserve the original 2026-12-18 fixture shape).
    """
    header = bytearray(0x174)
    struct.pack_into("<I", header, 0, 0x174)
    header[gmt_layout.MAGIC_OFF_NEW:gmt_layout.MAGIC_OFF_NEW + 16] = gmt_format.GMT_MAGIC
    struct.pack_into("<II", header, 0x16C, 0, 0x174)
    tail = bytearray(struct.pack("<HHI", 0, 0, len(materials)))
    for name, stages, textures, extra in materials:
        rec_lengths = []
        for i in range(len(textures)):
            gate = gates[i] if gates is not None and i < len(gates) else 1
            rec_lengths.append(172 + ((4 + 0 + 8) if gate > 1 else 0))
        rec_size = (gmt_format.MATERIAL_TEXCOUNT_OFF + 4
                    + sum(rec_lengths) + len(extra))
        rec = bytearray(rec_size)
        raw = name.encode("latin-1")[:63]
        rec[:len(raw)] = raw
        struct.pack_into("<I", rec, gmt_format.MATERIAL_FLAGS_OFF, 0x68900003)
        stages = list(stages) + [""] * 3
        for level in range(3):
            pos = gmt_format.MATERIAL_SHADER_OFF + level * gmt_format.MATERIAL_SHADER_STRIDE
            text = stages[level].encode("ascii")[:63]
            rec[pos:pos + len(text)] = text
        struct.pack_into("<II", rec, gmt_layout.MAT_T1_OFF, 0, 1)
        struct.pack_into("<II", rec, gmt_layout.MAT_T2_OFF, 1, 1)
        struct.pack_into("<II", rec, gmt_layout.MAT_T3_OFF, 2, 1)
        if stage_tails is not None:
            for level, (tail64, tail65) in enumerate(list(stage_tails)[:3]):
                pos = (gmt_format.MATERIAL_SHADER_OFF
                       + level * gmt_format.MATERIAL_SHADER_STRIDE + 256)
                struct.pack_into("<II", rec, pos, tail64, tail65)
        struct.pack_into("<I", rec, gmt_format.MATERIAL_TEXCOUNT_OFF, len(textures))
        off = gmt_format.MATERIAL_TEXCOUNT_OFF + 4
        for i, tex in enumerate(textures):
            tb = tex.encode("ascii")
            rec[off:off + len(tb)] = tb
            gate = gates[i] if gates is not None and i < len(gates) else 1
            struct.pack_into("<III", rec, off + 64, 0x18, 0xFFFFFFFF, gate)
            if gate > 1:
                struct.pack_into("<I", rec, off + 76, 0)
            off += rec_lengths[i]
        if extra:
            rec[rec_size - len(extra):] = extra
        tail += rec
    return bytes(header) + bytes(tail)


def _write_archive(path: Path, members: dict[str, bytes]) -> None:
    mas_tool.write_archive(
        path,
        [mas_tool.Entry(name=n, offset=0, size=len(d), zsize=0, data=d)
         for n, d in sorted(members.items())],
        mas_type=0)


def _package(root: Path, gmt_members: dict[str, bytes], textures: dict[str, bytes]):
    pkg = root / "Track"
    pkg.mkdir(parents=True)
    _write_archive(pkg / "Track.gtr", {**gmt_members, **textures})
    (pkg / "Track.trk").write_text(
        "CUBEASF\r\nMASFile=Track.gtr\r\n"
        + "".join(f"MeshFile={name}\r\n" for name in sorted(gmt_members))
        + "  MeshFile=day.gmt\r\n",
        encoding="latin-1")
    return pkg


class MountedPackageTextureIndexTest(unittest.TestCase):
    def _write(self, path: Path, members: dict[str, bytes]) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        _write_archive(path, members)
        return path

    def test_only_selected_trk_local_archive_is_indexed(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = root / "Track"
            pkg.mkdir()
            mounted = self._write(pkg / "Track.gtr", {"ROAD.DDS": b"road"})
            self._write(pkg / "LowTex.gtr", {"ONLY_LOW.DDS": b"low"})
            (pkg / "Loose.dds").write_bytes(b"loose")
            trk = pkg / "Track.trk"
            trk.write_text("SearchPath=Locations/Track\nMASFile=Track.gtr\n",
                           encoding="latin-1")

            names, diag = tmc.collect_mounted_package_texture_index(pkg, trk)

            self.assertIn("road.dds", names)
            self.assertIn("loose.dds", names)
            self.assertNotIn("only_low.dds", names)
            self.assertEqual(diag["mounted_refs"][0]["archive"], str(mounted.resolve()))
            self.assertEqual(diag["missing_archives"], [])

    def test_nested_content_archive_resolves_through_searchpath(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = root / "Track"
            pkg.mkdir()
            content = root / "Content"
            archive = self._write(content / "Shared" / "Shared.gtr",
                                  {"NESTED.DDS": b"nested"})
            trk = pkg / "Track.trk"
            trk.write_text("SearchPath=Shared\nMASFile=Shared.gtr\n",
                           encoding="latin-1")

            names, diag = tmc.collect_mounted_package_texture_index(
                pkg, trk, content)

            self.assertIn("nested.dds", names)
            self.assertEqual(diag["mounted_refs"][0]["archive"],
                             str(archive.resolve()))

    def test_ambiguous_nested_same_basename_archives_are_excluded(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = root / "Track"
            pkg.mkdir()
            content = root / "Content"
            self._write(content / "One" / "Shared.gtr", {"ONE.DDS": b"one"})
            self._write(content / "Two" / "Shared.gtr", {"TWO.DDS": b"two"})
            trk = pkg / "Track.trk"
            trk.write_text("MASFile=Shared.gtr\n", encoding="latin-1")

            names, diag = tmc.collect_mounted_package_texture_index(
                pkg, trk, content)

            self.assertNotIn("one.dds", names)
            self.assertNotIn("two.dds", names)
            self.assertEqual(len(diag["ambiguous_archives"]), 1)
            self.assertEqual(diag["mounted_refs"], [])

    def test_separate_trks_do_not_cross_mount_archives(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = root / "Track"
            pkg.mkdir()
            self._write(pkg / "A.gtr", {"A.DDS": b"a"})
            self._write(pkg / "B.gtr", {"B.DDS": b"b"})
            trk_a = pkg / "A.trk"
            trk_b = pkg / "B.trk"
            trk_a.write_text("MASFile=A.gtr\n", encoding="latin-1")
            trk_b.write_text("MASFile=B.gtr\n", encoding="latin-1")

            names_a, _ = tmc.collect_mounted_package_texture_index(pkg, trk_a)
            names_b, _ = tmc.collect_mounted_package_texture_index(pkg, trk_b)

            self.assertIn("a.dds", names_a)
            self.assertNotIn("b.dds", names_a)
            self.assertIn("b.dds", names_b)
            self.assertNotIn("a.dds", names_b)

    def test_explicitly_mounted_stock_shared_archive_is_indexed(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = root / "Track"
            pkg.mkdir()
            shared = root / "StockShared"
            self._write(shared / "Skies_Central.gtr", {
                "SKY.DDS": b"sky", "DAY.GMT": b"day mesh"})
            trk = pkg / "Track.trk"
            trk.write_text("MASFile=skies_central.gtr\n", encoding="latin-1")

            with mock.patch.object(tmc, "_stock_shared_dir", return_value=shared):
                names, diag = tmc.collect_mounted_package_texture_index(pkg, trk)

            self.assertIn("sky.dds", names)
            self.assertEqual(diag["mounted_stock_archives"],
                             ["skies_central.gtr"])
            self.assertIn("sky.dds", diag["mounted_stock_member_names"])
            self.assertIn("day.gmt", diag["mounted_stock_all_member_names"])


class Stage2CompatTest(unittest.TestCase):
    def test_map_catalog_g103_and_all_targets_proven(self):
        self.assertGreaterEqual(len(gsc_stage_compat.STAGE_COMPAT_MAP), 15)
        old_entries = 0
        for src, entry in gsc_stage_compat.STAGE_COMPAT_MAP.items():
            targets = ([entry['target']] if 'target' in entry else
                       [it['target'] for it in entry.get('shape_targets', [])])
            self.assertTrue(targets, src)
            for target in targets:
                self.assertIn(target, gsc_stage_compat.PROVEN_STAGE_NAMES,
                              (src, target))
                self.assertNotIn(target, gsc_stage_compat.STAGE_COMPAT_MAP)
            rationale = entry.get('rationale') or all(
                it.get('rationale') for it in entry.get('shape_targets', []))
            fidelity = entry.get('visual_fidelity') or all(
                it.get('visual_fidelity') for it in entry.get('shape_targets', []))
            self.assertTrue(rationale, src)
            self.assertTrue(fidelity, src)
            self.assertTrue(entry.get('levels'), src)
            self.assertTrue(all(lv in (0, 1, 2) for lv in entry['levels']))
            shapes = []
            if 'shape' in entry:
                shapes.append((entry['target'], entry['shape']))
            for item in entry.get('shape_targets', []):
                shapes.append((item['target'], item['shape']))
            if not shapes:
                old_entries += 1
            for _tgt, shape in shapes:
                self.assertEqual(set(shape), {'tails', 'records', 'gates'})
                self.assertEqual(len(shape['tails']), 3)
                self.assertEqual(len(shape['gates']), shape['records'])
        self.assertEqual(old_entries, 0)
        self.assertEqual(gsc_stage_compat.STAGE_COMPAT_MAP.keys() & set(
            BASELINE_STAGE_COMPAT_KEYS), set(BASELINE_STAGE_COMPAT_KEYS))
        self.assertIn('DIFFUSENOFOG', gsc_stage_compat.STAGE_COMPAT_MAP)
        self.assertEqual(
            gsc_stage_compat.STAGE_COMPAT_MAP['DIFFUSENOFOG']['target'],
            'L2DIFFUSET0')
        for name in ('TERRAINV2E', 'TERRAINV2EUABC', 'TERRAINV2ROADVERGE',
                     'TERRAINV2MAPPEDVC', 'TERRAINV2ALTERNATEMIX'):
            self.assertIn(name, gsc_stage_compat.UNMAPPABLE_STAGE_NAMES)
            self.assertTrue(gsc_stage_compat.UNMAPPABLE_STAGE_NAMES[name])
            self.assertNotIn(name, gsc_stage_compat.STAGE_COMPAT_MAP)

    def test_map_completeness_all_g103_observed_unproven_names(self):
        mapped = set(gsc_stage_compat.STAGE_COMPAT_MAP)
        residual = set(gsc_stage_compat.UNMAPPABLE_STAGE_NAMES)
        self.assertFalse(mapped & residual)
        self.assertEqual(mapped | residual, set(OBSERVED_UNPROVEN_STAGE_NAMES))
        for src, entry in gsc_stage_compat.STAGE_COMPAT_MAP.items():
            self.assertTrue('shape' in entry or 'shape_targets' in entry, src)
            if entry.get('residual_shapes'):
                for item in entry['residual_shapes']:
                    self.assertTrue(item['reason'])
                    self.assertGreater(item['count'], 0)

    def test_apply_length_preserving_preserves_mesh_texture_and_is_idempotent(self):
        for src, entry in sorted(gsc_stage_compat.STAGE_COMPAT_MAP.items()):
            level = entry['levels'][0]
            shapes = []
            if 'shape' in entry:
                shapes.append((entry['target'], entry['shape']))
            shapes.extend((it['target'], it['shape'])
                          for it in entry.get('shape_targets', []))
            if not shapes:
                shapes.append((entry['target'], None))
            for target, shape in shapes:
                if shape is None:
                    tails = [[1, 1], [2, 1], [0, 0]]
                    gates = [1]
                    textures = ("TEX.DDS",)
                else:
                    tails = shape['tails']
                    gates = shape['gates']
                    textures = tuple(f'TEX{i}.DDS' for i in range(shape['records']))
                stages = ['', '', '']
                stages[level] = src
                material = ('ROAD', tuple(stages), textures, b'')
                data = _gmt([material], stage_tails=tails, gates=gates)
                out, changes = gsc_stage_compat.apply_stage_compat(data)
                self.assertEqual(len(out), len(data))
                self.assertEqual(len(changes), 1, (src, target, shape))
                self.assertEqual(changes[0]['from'], src)
                self.assertEqual(changes[0]['to'], target)
                self.assertEqual(changes[0]['level'], level)
                self.assertEqual(changes[0]['shape_checked'], shape is not None)
                parsed = gmt_format.parse_gmt('m.gmt', out)
                self.assertEqual(
                    gsc_stage_compat.material_stage_names(parsed.materials[0])[level],
                    target)
                recs = gmt_format.material_texture_records(parsed.materials[0])
                self.assertEqual(tuple(r['name'] for r in recs), textures)
                out2, changes2 = gsc_stage_compat.apply_stage_compat(out)
                self.assertEqual(changes2, [])
                self.assertEqual(out2, out)
                if shape is not None:
                    # _convert_member_bytes applies the same map for new data,
                    # plus normalize_material_tiers (local/global flag handling).
                    converted = track_to_gtr2._convert_member_bytes('m.gmt', data)
                    expected = gmt_layout.normalize_material_tiers(out)
                    self.assertEqual(converted, expected)

    def test_shape_mismatch_wrong_level_and_partial_residuals_not_patched(self):
        # Wrong shape for a shape-checked entry: left unchanged.
        src = 'L2BUMPSPECMAPT0CUSTOM'
        data = _gmt([('MAT', ('L0DIFFUSET0', 'L1DIFFUSET0', src),
                      ('TEX.DDS',), b'')])
        out, changes = gsc_stage_compat.apply_stage_compat(data)
        self.assertEqual(changes, [])
        self.assertEqual(out, data)
        # Wrong stage level for a level-restricted entry: left unchanged.
        entry = gsc_stage_compat.STAGE_COMPAT_MAP[src]
        shape = entry['shape']
        data = _gmt([('MAT', (src, 'L1DIFFUSET0', 'L2DIFFUSET0'),
                      tuple(f'T{i}.DDS' for i in range(shape['records'])), b'')],
                    stage_tails=shape['tails'], gates=shape['gates'])
        out, changes = gsc_stage_compat.apply_stage_compat(data)
        self.assertEqual(changes, [])
        self.assertEqual(out, data)
        # Partial-shape residual variants remain unpatched and audit-visible.
        for name, part in sorted(
                gsc_stage_compat.STAGE_COMPAT_MAP.items()):
            if not part.get('residual_shapes'):
                continue
            level = part['levels'][0]
            for residual in part['residual_shapes']:
                shape = residual['shape']
                stages = ['', '', '']
                stages[level] = name
                textures = tuple(f'R{i}.DDS' for i in range(shape['records']))
                data = _gmt([('MAT', tuple(stages), textures, b'')],
                            stage_tails=shape['tails'], gates=shape['gates'])
                out, changes = gsc_stage_compat.apply_stage_compat(data)
                self.assertEqual(changes, [], (name, residual))
                self.assertEqual(out, data)
                self.assertTrue(residual['reason'])


class FullClosureAuditTest(unittest.TestCase):
    def test_full_closure_indexes_nested_content_archive(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = _package(root, {"m.gmt": _gmt([
                ("M", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                 ("NESTED.DDS",), b"")])}, {})
            content = root / "content"
            textures = content / "TEXTURES"
            textures.mkdir(parents=True)
            _write_archive(textures / "ResolvedTextures.gtr",
                           {"NESTED.DDS": b"source"})
            with mock.patch.object(tmc, "_mounted_stock_shared_members",
                                   return_value={"day.gmt"}):
                full = reporter.audit_package(
                    pkg, content_dir=content, sample_gmt=0,
                    full_material_closure=True)
            self.assertEqual(full["material_closure"]["active_texture_refs"], 1)
            self.assertEqual(full["material_closure"]["resolved_active_texture_refs"], 1)

    def test_full_closure_recognizes_stock_gfx_names_missing_from_static_catalog(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            pkg = _package(Path(td), {"m.gmt": _gmt([
                ("SKY", ("L0SKYMAPT0", "L1DIFFUSET0", "L2DIFFUSET0"),
                 ("PRESENT.DDS",), b""),
                ("WATER", ("L0DIFFUSET0", "L1DIFFUSET0",
                           "L2BUMPCMAPSPECMAPT0"), ("PRESENT.DDS",), b""),
                ("BANNER", ("L0DIFFUSET0", "L1DIFFUSET0",
                            "L2DIFFUSET0REFLECT"), ("PRESENT.DDS",), b""),
            ])}, {"PRESENT.DDS": b"present"})
            empty_stage_audit = {
                "over_capacity_dx9": [], "over_capacity_lower": [],
                "bounds_overflow": [], "sequence_mismatches": [],
            }
            with mock.patch("shader_stage_audit.parse_gfx_shaders",
                            return_value={"L0SkyMapT0": {},
                                          "L2BumpCmapSpecMapT0": {}}), \
                 mock.patch("shader_stage_audit.audit_gmt_shader_stages",
                            return_value=empty_stage_audit), \
                 mock.patch.object(tmc, "_mounted_stock_shared_members",
                                   return_value={"day.gmt"}):
                full = reporter.audit_package(
                    pkg, sample_gmt=0, full_material_closure=True)
            mc = full["material_closure"]
            self.assertEqual(mc["referenced_gmt_files_parsed"], 1)
            self.assertEqual(mc["resolved_active_texture_refs"], 3)
            self.assertEqual(mc["unproven_stage_names"].keys(),
                             {"L2DIFFUSET0REFLECT"})
            self.assertEqual(mc["unproven_stage_count"], 1)
            self.assertTrue(mc["proven_stage_catalog_version"].endswith(
                "+stock-gfx-gtr"))

    def test_full_closure_catches_missing_texture_past_first_five_gmts(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            gmts = {}
            for i in range(5):
                gmts[f"a{i:02d}.gmt"] = _gmt([
                    (f"M{i}", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                     ("PRESENT.DDS",), b"")])
            gmts["z_nightlight01glow.gmt"] = _gmt([
                ("FL_PADDOCKGLOW",
                 ("L0DIFFUSET0", "L1DIFFUSET0", "DIFFUSENOFOG"),
                 ("MISSING_GLOW.DDS",), b"INACTIVE.DDS\x00")])
            pkg = _package(root, gmts, {"PRESENT.DDS": b"present"})
            with mock.patch.object(tmc, "_mounted_stock_shared_members",
                                   return_value={"day.gmt"}):
                sampled = reporter.audit_package(pkg, sample_gmt=5)
                self.assertNotIn("material_closure", sampled)
                full = reporter.audit_package(
                    pkg, sample_gmt=5, full_material_closure=True)
            mc = full["material_closure"]
            self.assertEqual(mc["mode"], "full")
            self.assertEqual(mc["referenced_gmt_files"], 6)
            self.assertEqual(mc["materials_scanned"], 6)
            self.assertEqual(mc["active_texture_refs"], 6)
            self.assertEqual(mc["resolved_active_texture_refs"], 5)
            self.assertIn("missing_glow.dds", mc["unresolved_active_texture_names"])
            self.assertNotIn("inactive.dds", mc["unresolved_active_texture_names"])
            self.assertEqual(mc["shared_stock_meshes"], ["day.gmt"])
            self.assertEqual(mc["missing_referenced_gmts"], [])
            self.assertIn("DIFFUSENOFOG", mc["unproven_stage2_names"])
            self.assertEqual(mc["unproven_stage2_names"]["DIFFUSENOFOG"]["count"], 1)
            self.assertFalse(mc["clean"])
            self.assertEqual(full["full_closure_unresolved_texture_count"], 1)
            self.assertEqual(full["full_closure_unproven_stage2_count"], 1)

    def test_stale_bytes_after_nul_are_not_active_texture_refs(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            left = _gmt([("M", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                             ("MATH\x00and_floor.dds", "flagdi.dds\x00S"), b"")])
            # Both NUL-stale suffixes must not become active texture names;
            # the real first C-string names are MATH (pseudo, ignored) and
            # flagdi.dds (missing image).
            pkg = _package(root, {"stale.gmt": left}, {})
            res = reporter.audit_package(
                pkg, sample_gmt=0, full_material_closure=True)
            mc = res["material_closure"]
            self.assertEqual(mc["active_texture_refs"], 1)
            self.assertIn("flagdi.dds", mc["unresolved_active_texture_names"])
            self.assertNotIn("and_floor.dds", mc["unresolved_active_texture_names"])
            parsed = gmt_format.parse_gmt("stale.gmt", left)
            names = [r["name"] for r in gmt_format.material_texture_records(
                parsed.materials[0])]
            self.assertEqual(names, ["MATH", "flagdi.dds"])

    def test_full_closure_clean_after_texture_resolve_and_stage_mapping(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            gmts = {"night.gmt": _gmt([
                ("FL_PADDOCKGLOW",
                 ("L0DIFFUSET0", "L1DIFFUSET0", "DIFFUSENOFOG"),
                 ("MISSING_GLOW.DDS", "PRESENT.DDS", "PRESENT2.DDS"), b"")],
                stage_tails=[[1, 1], [2, 1], [0, 0]], gates=[1, 1, 1])}
            pkg = _package(root, gmts, {"PRESENT.DDS": b"present",
                                        "PRESENT2.DDS": b"present2"})
            src = root / "source"
            src.mkdir()
            _write_archive(src / "sibling.mas", {
                "Sub/MISSING_GLOW.DDS": b"glow-bytes"})
            # Stage map is applied by the converter; simulate direct mapping.
            _mt, entries = mas_tool.read_archive(pkg / "Track.gtr")
            for e in entries:
                if e.name.lower() == "night.gmt":
                    e.data, _ch = gsc_stage_compat.apply_stage2_compat(e.data)
            mas_tool.write_archive(pkg / "Track.gtr", entries, mas_type=0)
            res = tmc.resolve_package_active_textures(pkg, [src])
            self.assertTrue(res["complete"])
            self.assertEqual(res["resolved"][0]["source_member"],
                             "Sub/MISSING_GLOW.DDS")
            self.assertEqual(res["resolved"][0]["source_sha256"],
                             tmc._sha256(b"glow-bytes"))
            self.assertEqual(res["unresolved"], [])
            with mock.patch.object(tmc, "_mounted_stock_shared_members",
                                   return_value={"day.gmt"}):
                full = reporter.audit_package(
                    pkg, sample_gmt=5, full_material_closure=True)
            mc = full["material_closure"]
            self.assertTrue(mc["clean"])
            self.assertEqual(mc["unresolved_active_texture_names"], {})
            self.assertEqual(mc["unproven_stage2_names"], {})

    def test_unmounted_stock_shared_mesh_is_reported_missing(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = _package(root, {
                "M.gmt": _gmt([
                    ("M", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                     ("PRESENT.DDS", "PRESENT.DDS", "PRESENT.DDS"), b"")])},
                {"PRESENT.DDS": b"present"})
            with mock.patch.object(tmc, "_mounted_stock_shared_members",
                                   return_value=set()):
                full = reporter.audit_package(
                    pkg, sample_gmt=0, full_material_closure=True)
            mc = full["material_closure"]
            self.assertFalse(mc["clean"])
            self.assertIn("day.gmt", mc["missing_referenced_gmts"])
            with mock.patch.object(tmc, "_mounted_stock_shared_members",
                                   return_value={"day.gmt"}):
                full2 = reporter.audit_package(
                    pkg, sample_gmt=0, full_material_closure=True)
            mc2 = full2["material_closure"]
            self.assertTrue(mc2["clean"])
            self.assertEqual(mc2["shared_stock_meshes"], ["day.gmt"])
            self.assertEqual(mc2["missing_referenced_gmts"], [])


class TextureResolverTest(unittest.TestCase):
    def test_archive_directory_uses_selected_trk_shared_mounts(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            selected = _package(root, {"m.gmt": _gmt([
                ("M", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                 ("SHARED.DDS",), b"")])}, {})
            archive_dir = selected / "Textures"
            archive_dir.mkdir()
            source = root / "source"
            source.mkdir()
            (source / "SHARED.DDS").write_bytes(b"different source payload")
            with mock.patch.object(
                    tmc, "_mounted_stock_shared_members",
                    side_effect=lambda p: {"shared.dds"} if p == selected else set()):
                result = tmc.resolve_package_active_textures(
                    archive_dir, [source], content_dir=selected,
                    mounted_shared_from=selected, exact_source_only=True)
            self.assertEqual(result["added_members"], [])
            self.assertEqual(result["unresolved"], [])
            self.assertFalse((archive_dir / "ResolvedTextures.gtr").exists())

    def test_animated_gate_keeps_base_name_and_resolves_frames(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = _package(root, {
                "flags.gmt": _gmt([
                    ("UNIONJACK", ("L0DIFFUSET0", "L1USEVERTEXONLY",
                                   "L2USEVERTEXPIXEL"),
                     ("FLAGX.TGA",), b"")], gates=[9])},
                {"FLAGX00.DDS": b"frame0", "FLAGX01.DDS": b"frame1"})
            res = tmc.resolve_package_active_textures(pkg, [])
            self.assertTrue(res["complete"])
            self.assertEqual(res["unresolved"], [])
            actions = [r for r in res["resolved"]
                       if r["missing_name"].lower() == "flagx.tga"]
            self.assertEqual(actions[0]["action"], "animated_frame_sequence")
            self.assertEqual(actions[0]["frames"],
                             ["flagx00.dds", "flagx01.dds"])
            _mt, entries = mas_tool.read_archive(pkg / "Track.gtr")
            gmt_entry = next(e for e in entries if e.name.lower() == "flags.gmt")
            parsed = gmt_format.parse_gmt("flags.gmt", gmt_entry.data)
            recs = gmt_format.material_texture_records(parsed.materials[0])
            self.assertEqual(recs[0]["name"], "FLAGX.TGA")
            aud = reporter.audit_package(pkg, content_dir=pkg,
                                         sample_gmt=1,
                                         full_material_closure=True)
            mc = aud["material_closure"]
            self.assertEqual(mc["active_texture_refs"], 1)
            self.assertEqual(mc["resolved_active_texture_refs"], 1)
            self.assertEqual(mc["unresolved_active_texture_count"], 0)

    def test_exact_nested_sibling_alias_content_and_no_fabrication(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = _package(root, {
                "mesh.gmt": _gmt([
                    ("M", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                     ("EXACT.DDS", "ALIAS.DDS", "SHARED.DDS", "UNKNOWN.DDS"),
                     b"")])}, {})
            content = root / "content"
            content.mkdir()
            _write_archive(content / "shared.gtr", {"SHARED.DDS": b"shared"})
            src = root / "source"
            (src / "sibling" / "Sub").mkdir(parents=True)
            _write_archive(src / "sibling" / "Sibling.MAS", {
                "Sub/EXACT.DDS": b"exact-data",
                "ALIAS00.DDS": b"alias-data",
            })
            res = tmc.resolve_package_active_textures(
                pkg, [src], content_dir=content)
            self.assertFalse(res["complete"])
            self.assertEqual(res["unresolved"], ["unknown.dds"])
            actions = {r["missing_name"].upper(): r["action"]
                       for r in res["resolved"]}
            self.assertEqual(actions["EXACT.DDS"], "added_source_member")
            self.assertEqual(actions["ALIAS.DDS"], "added_source_alias")
            self.assertNotIn("UNKNOWN.DDS", actions)
            # Exact bytes landed in the target archive; unknown not invented.
            _mt, entries = mas_tool.read_archive(pkg / "Track.gtr")
            names = {e.name.lower(): e.data for e in entries}
            self.assertEqual(names["exact.dds"], b"exact-data")
            self.assertEqual(names["alias.dds"], b"alias-data")
            self.assertNotIn("unknown.dds", names)
            # Content/shared ref was already resolved and not added.
            self.assertNotIn("shared.dds", names)

    def test_exact_source_only_skips_aliases_and_field_remaps(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = _package(root, {
                "mesh.gmt": _gmt([
                    ("M", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                     ("EXACT.DDS", "ALIAS.DDS", "SIBLING.TGA",
                      "FALLBACK.TGA"), b"")])},
                {"SIBLING.DDS": b"sibling", "SAFE.DDS": b"fallback"})
            src = root / "source"
            src.mkdir()
            _write_archive(src / "Source.MAS", {
                "EXACT.DDS": b"exact", "ALIAS00.DDS": b"alias"})

            with mock.patch.object(
                    tmc, "_active_refs_by_name",
                    wraps=tmc._active_refs_by_name) as active_ref_scan:
                res = tmc.resolve_package_active_textures(
                    pkg, [src], exact_source_only=True,
                    fallback_map={"fallback.tga": {
                        "target": "SAFE.DDS", "rationale": "test"}})

            # Exact-only adds archive members without modifying any GMT field,
            # so the initial active-reference collection remains authoritative.
            self.assertEqual(active_ref_scan.call_count, 1)
            self.assertTrue(res["exact_source_only"])
            self.assertEqual([r["missing_name"] for r in res["resolved"]],
                             ["EXACT.DDS"])
            self.assertEqual(res["unresolved"], [
                "alias.dds", "fallback.tga", "sibling.tga"])
            self.assertEqual(res["remapped_fields"], [])
            _mt, entries = mas_tool.read_archive(pkg / "Track.gtr")
            names = {e.name.lower() for e in entries}
            self.assertIn("exact.dds", names)
            self.assertNotIn("alias.dds", names)
            mesh = next(e for e in entries if e.name.lower() == "mesh.gmt")
            parsed = gmt_format.parse_gmt("mesh.gmt", mesh.data)
            recs = gmt_format.material_texture_records(parsed.materials[0])
            self.assertEqual([r["name"] for r in recs], [
                "EXACT.DDS", "ALIAS.DDS", "SIBLING.TGA", "FALLBACK.TGA"])

    def test_exact_source_only_rejects_conflicting_exact_payloads(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = _package(root, {
                "mesh.gmt": _gmt([
                    ("M", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                     ("EXACT.DDS",), b"")])}, {})
            src = root / "source"
            src.mkdir()
            _write_archive(src / "A.MAS", {"EXACT.DDS": b"first"})
            _write_archive(src / "B.MAS", {"EXACT.DDS": b"second"})

            res = tmc.resolve_package_active_textures(
                pkg, [src], exact_source_only=True)

            self.assertEqual(res["unresolved"], ["exact.dds"])
            self.assertEqual(res["added_members"], [])
            self.assertEqual(res["remapped_fields"], [])
            _mt, entries = mas_tool.read_archive(pkg / "Track.gtr")
            self.assertNotIn("exact.dds", {e.name.lower() for e in entries})

    def test_package_counter_suffix_alias_across_extension_remaps_field(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = _package(root, {
                "flags.gmt": _gmt([
                    ("UNIONJACK", ("L0DIFFUSET0", "L1DIFFUSET0",
                                   "L2DIFFUSET0"),
                     ("FLAGBRIT.TGA", "ESSFLAG.TGA"), b"")])},
                {"FLAGBRIT00.DDS": b"brit-flag", "ESSFLAG00.DDS": b"ess-flag"})
            res = tmc.resolve_package_active_textures(pkg, [])
            self.assertTrue(res["complete"])
            self.assertEqual(res["unresolved"], [])
            actions = {r["missing_name"].upper(): r for r in res["resolved"]}
            self.assertEqual(actions["FLAGBRIT.TGA"]["action"],
                             "remapped_field_to_existing")
            self.assertEqual(actions["FLAGBRIT.TGA"]["target"],
                             "FLAGBRIT00.DDS")
            self.assertEqual(actions["ESSFLAG.TGA"]["target"],
                             "ESSFLAG00.DDS")
            _mt, entries = mas_tool.read_archive(pkg / "Track.gtr")
            gmt_entry = next(e for e in entries
                             if e.name.lower() == "flags.gmt")
            parsed = gmt_format.parse_gmt("flags.gmt", gmt_entry.data)
            recs = gmt_format.material_texture_records(parsed.materials[0])
            self.assertEqual([r["name"] for r in recs],
                             ["FLAGBRIT00.DDS", "ESSFLAG00.DDS"])
            self.assertNotIn("flagbrit.tga",
                             {e.name.lower() for e in entries})

    def test_fallback_field_remap_and_absent_no_fabrication(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = _package(root, {
                "flag.gmt": _gmt([
                    ("FLAG", ("L0DIFFUSET0", "L1DIFFUSET0",
                              "DIFFUSENOFOG"),
                     ("flagb.dds", "ABSENT.DDS"), b"")])},
                {"FLAGB00.DDS": b"flag-sheet"})
            res = tmc.resolve_package_active_textures(pkg, [])
            self.assertFalse(res["complete"])
            self.assertEqual(res["unresolved"], ["absent.dds"])
            remaps = [r for r in res["resolved"]
                      if r["missing_name"].lower() == "flagb.dds"]
            self.assertEqual(len(remaps), 1)
            self.assertTrue(remaps[0]["fallback"])
            self.assertEqual(remaps[0]["target"], "FLAGB00.DDS")
            _mt, entries = mas_tool.read_archive(pkg / "Track.gtr")
            gmt_entry = next(e for e in entries if e.name.lower() == "flag.gmt")
            parsed = gmt_format.parse_gmt("flag.gmt", gmt_entry.data)
            recs = gmt_format.material_texture_records(parsed.materials[0])
            self.assertEqual(recs[0]["name"], "FLAGB00.DDS")
            self.assertEqual(recs[1]["name"], "ABSENT.DDS")
            # No fabricated image member for absent.dds.
            self.assertNotIn("absent.dds",
                             {e.name.lower() for e in entries})
            res2 = tmc.resolve_package_active_textures(pkg, [])
            self.assertEqual(res2["resolved"], [])
            self.assertEqual(res2["unresolved"], ["absent.dds"])

    def test_new_g103_fallbacks_remap_to_existing_package_textures(self):
        expected = {
            "fencepole_s.dds": "FENCEPOLE.DDS",
            "rmbla_s.dds": "RMBLA.DDS",
            "pitexit_conc_arrow.dds": "CONC_STRIPED.DDS",
            "grass_multe.dds": "GRASS_DIFFA.DDS",
            "red-bricks.dds": "REDBUILD_BRICKS.DDS",
        }
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = _package(root, {
                "closure.gmt": _gmt([
                    ("M", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                     tuple(expected), b"")])},
                {target: b"existing-" + target.lower().encode("ascii")
                 for target in expected.values()})
            _mt0, entries0 = mas_tool.read_archive(pkg / "Track.gtr")
            gmt_before = next(e.data for e in entries0
                              if e.name.lower() == "closure.gmt")
            res = tmc.resolve_package_active_textures(pkg, [])
            self.assertTrue(res["complete"])
            self.assertEqual(res["unresolved"], [])
            by_missing = {r["missing_name"].lower(): r for r in res["resolved"]}
            for missing, target in expected.items():
                self.assertIn(missing, by_missing)
                self.assertEqual(by_missing[missing]["action"],
                                 "remapped_field_to_existing")
                self.assertTrue(by_missing[missing]["fallback"])
                self.assertEqual(by_missing[missing]["target"], target)
            _mt, entries = mas_tool.read_archive(pkg / "Track.gtr")
            gmt_entry = next(e for e in entries if e.name.lower() == "closure.gmt")
            parsed = gmt_format.parse_gmt("closure.gmt", gmt_entry.data)
            recs = gmt_format.material_texture_records(parsed.materials[0])
            self.assertEqual([r["name"] for r in recs],
                             list(expected.values()))
            # Only field bytes changed: same GMT length, no members added.
            self.assertEqual(len(gmt_entry.data), len(gmt_before))
            self.assertEqual(len(entries), len(expected) + 1)
            res2 = tmc.resolve_package_active_textures(pkg, [])
            self.assertEqual(res2["resolved"], [])
            self.assertEqual(res2["unresolved"], [])

    def test_loose_gmt_fallback_remap_closes_without_archive(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = root / "LooseTrack"
            (pkg / "Models").mkdir(parents=True)
            (pkg / "Textures").mkdir()
            gmt_path = pkg / "Models" / "fence.gmt"
            before = _gmt([
                ("FENCE05", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                 ("FENCE_02.DDS", "FENCE_03.DDS"), b"")])
            gmt_path.write_bytes(before)
            (pkg / "Textures" / "FENCE_02.DDS").write_bytes(b"fence")
            (pkg / "Track.trk").write_text(
                "CUBEASF\r\n// comment\r\n"
                "SearchPath=GAMEDATA\\LOCATIONS\\LooseTrack\r\n"
                "SearchPath=GAMEDATA\\LOCATIONS\\LooseTrack\\MODELS\r\n"
                "View=mainview\r\n{ Clear=True }\r\n",
                encoding="latin-1")
            res = tmc.resolve_package_active_textures(pkg, [])
            self.assertTrue(res["complete"])
            self.assertEqual(res["unresolved"], [])
            action = next(r for r in res["resolved"]
                          if r["missing_name"].upper() == "FENCE_03.DDS")
            self.assertEqual(action["action"], "remapped_field_to_existing")
            self.assertEqual(action["target"], "FENCE_02.DDS")
            self.assertEqual(len(res["remapped_fields"]), 1)
            self.assertEqual(res["remapped_fields"][0]["file"],
                             "Models/fence.gmt")
            after = gmt_path.read_bytes()
            self.assertEqual(len(after), len(before))
            parsed = gmt_format.parse_gmt("fence.gmt", after)
            recs = gmt_format.material_texture_records(parsed.materials[0])
            self.assertEqual([r["name"] for r in recs],
                             ["FENCE_02.DDS", "FENCE_02.DDS"])
            self.assertEqual(list(pkg.glob("*.gtr")), [])
            self.assertNotIn("MASFile=", (pkg / "Track.trk").read_text(
                encoding="latin-1"))

    def test_loose_source_member_decrypts_and_trk_gets_masfile(self):
        import jca_crypt
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = root / "LooseTrack"
            (pkg / "Models").mkdir(parents=True)
            (pkg / "Models" / "mesh.gmt").write_bytes(_gmt([
                ("M", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                 ("MISSING.DDS",), b"")]))
            trk_path = pkg / "Track.trk"
            trk_path.write_text(
                "CUBEASF\r\n"
                "SearchPath=GAMEDATA\\LOCATIONS\\LooseTrack\r\n"
                "SearchPath=GAMEDATA\\LOCATIONS\\LooseTrack\\MODELS\r\n"
                "View=mainview\r\n{ Clear=True }\r\n",
                encoding="latin-1")
            src = root / "source"
            src.mkdir()
            plain = b"DDS " + b"decrypted-texture" * 4
            enc = jca_crypt.encrypt_bytes(
                plain, custom_key=jca_crypt.CUSTOM_KEYS["volvo"])
            (src / "MISSING.DDS").write_bytes(enc)
            res = tmc.resolve_package_active_textures(
                pkg, [src], source_media_key="volvo")
            self.assertTrue(res["complete"])
            self.assertEqual(res["source_media_key"], "volvo")
            action = res["resolved"][0]
            self.assertEqual(action["action"], "added_source_member")
            self.assertEqual(action["source_sha256"], tmc._sha256(plain))
            archive = pkg / "ResolvedTextures.gtr"
            self.assertTrue(archive.is_file())
            _mt, entries = mas_tool.read_archive(archive)
            self.assertEqual({e.name.upper(): e.data for e in entries},
                             {"MISSING.DDS": plain})
            lines = trk_path.read_text(encoding="latin-1").splitlines()
            self.assertEqual(lines[0], "CUBEASF")
            self.assertIn("MASFile=ResolvedTextures.gtr", lines)
            mas_i = lines.index("MASFile=ResolvedTextures.gtr")
            sp_i = max(i for i, line in enumerate(lines)
                       if line.startswith("SearchPath="))
            self.assertGreater(mas_i, sp_i)

    def test_mounted_stock_shared_mas_resolves_animated_frames(self):
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            pkg = root / "LooseTrack"
            (pkg / "Models").mkdir(parents=True)
            (pkg / "Models" / "mesh.gmt").write_bytes(_gmt([
                ("M", ("L0DIFFUSET0", "L1DIFFUSET0", "L2DIFFUSET0"),
                 ("ptlit.tga", "ptlit.tga", "ptlit.tga"), b"")],
                gates=(5, 5, 5)))
            trk_path = pkg / "Track.trk"
            trk_body = (
                "CUBEASF\r\n"
                "SearchPath=GAMEDATA\\LOCATIONS\\LooseTrack\r\n"
                "SearchPath=GAMEDATA\\LOCATIONS\\SHARED\r\n")
            trk_tail = (
                "Instance=Mesh\r\n"
                "MeshFile=mesh.gmt CollTarget=False HATTarget=False\r\n")
            trk_path.write_text(trk_body + trk_tail, encoding="latin-1")
            shared = root / "shared"
            shared.mkdir()
            _write_archive(shared / "Misc.gtr", {
                "PTLIT00.DDS": b"f0", "PTLIT01.DDS": b"f1"})
            with mock.patch.object(tmc, "_stock_shared_dir",
                                   return_value=shared):  # noqa: E501
                res = tmc.resolve_package_active_textures(pkg, [])
                self.assertFalse(res["complete"])
                self.assertEqual(res["unresolved"], ["ptlit.tga"])
                trk_path.write_text(
                    trk_body + "MASFile=Misc.gtr\r\n" + trk_tail,
                    encoding="latin-1")
                res2 = tmc.resolve_package_active_textures(pkg, [])
                self.assertTrue(res2["complete"])
                self.assertEqual(res2["unresolved"], [])
                action = next(r for r in res2["resolved"]
                              if r["missing_name"].upper() == "PTLIT.TGA")
                self.assertEqual(action["action"], "animated_frame_sequence")
                self.assertEqual(action["source"], "mounted_shared_mas")
                self.assertEqual(action["frames"], ["ptlit00.dds", "ptlit01.dds"])


if __name__ == "__main__":
    unittest.main()
