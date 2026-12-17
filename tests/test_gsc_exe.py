"""Quick-tier tests for the GSC-family EXE embedded-resource reader."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import gsc_exe_tool as gsc  # noqa: E402


class GscExeTest(unittest.TestCase):

    def test_marcas_resources_decode(self):
        exe = CORPUS_ROOT / "CopaPetrobrasdeMarcas" / "Marcas.exe"
        if not exe.is_file():
            self.skipTest("Marcas.exe not present")
        container = gsc.read_container(exe)
        self.assertEqual(container.version, 2)
        self.assertEqual(len(container.resources), 45)
        self.assertEqual(len(container.key_list()), 32)

        scn = container.get("Gamedata\\Locations\\Brasilia\\Brasilia\\Brasilia.scn")
        data, ok = gsc.decode_resource(scn, container.key_list()[1])
        self.assertTrue(ok)
        self.assertEqual(len(data), 161671)
        self.assertTrue(data.startswith(b"CUBEASF\r\n"))

    def test_marcas_embedded_scn_references(self):
        """All six embedded .scn resolve their MAS refs via EXE resources."""
        import simbin_text_tool as stt
        exe = CORPUS_ROOT / "CopaPetrobrasdeMarcas" / "Marcas.exe"
        if not exe.is_file():
            self.skipTest("Marcas.exe not present")
        container = gsc.read_container(exe)
        keys = container.key_list()
        key_index = 0
        scripts = []
        for res in container.resources:
            key = None
            if gsc.resource_encrypted(res):
                key = keys[min(key_index, len(keys) - 1)]
                key_index += 1
            if res.name.lower().endswith(".scn"):
                data, ok = gsc.decode_resource(res, key)
                self.assertTrue(ok, res.name)
                scripts.append(stt.parse_scn(data.decode("latin-1")))
        self.assertEqual(len(scripts), 6)
        refs = [value for info in scripts for value in info.mas_files]
        self.assertEqual(len(refs), 45)
        embedded = {res.name.replace("\\", "/").rsplit("/", 1)[-1].lower()
                    for res in container.resources}
        adpack = {v.lower() for v in refs if "adpackstockcar" in v.lower()}
        self.assertEqual(adpack, {"adpackstockcar.mas"})
        self.assertIn("adpackstockcar.mas", embedded)

    def test_marcas_embedded_vehicle_configs(self):
        """Embedded vehicle physics configs decode to rF1-era key vocabularies."""
        import re
        exe = CORPUS_ROOT / "CopaPetrobrasdeMarcas" / "Marcas.exe"
        if not exe.is_file():
            self.skipTest("Marcas.exe not present")
        container = gsc.read_container(exe)
        keys = container.key_list()
        key_index = 0
        by_ext: dict[str, list[set[str]]] = {}
        for res in container.resources:
            key = None
            if gsc.resource_encrypted(res):
                key = keys[min(key_index, len(keys) - 1)]
                key_index += 1
            ext = res.name.lower().rsplit(".", 1)[-1]
            if ext not in ("hdv", "gen", "tbc", "pm", "sfx"):
                continue
            data, ok = gsc.decode_resource(res, key)
            self.assertTrue(ok, res.name)
            by_ext.setdefault(ext, []).append({
                match.group(1).lower() for match in re.finditer(
                    r"(?m)^\s*([A-Za-z_]\w*)\s*=", data.decode("latin-1"))})
        self.assertEqual({ext: len(items) for ext, items in by_ext.items()},
                         {"gen": 6, "hdv": 5, "pm": 2, "tbc": 2, "sfx": 2})
        for ext, expected in (("hdv", 288), ("gen", 6), ("tbc", 38),
                              ("pm", 3), ("sfx", 116)):
            universal = set.intersection(*by_ext[ext])
            self.assertEqual(len(universal), expected, ext)

    def test_marcas_embedded_config_validators(self):
        """Embedded vehicle configs satisfy their own corpus-derived bounds."""
        import simbin_text_tool as stt
        exe = CORPUS_ROOT / "CopaPetrobrasdeMarcas" / "Marcas.exe"
        if not exe.is_file():
            self.skipTest("Marcas.exe not present")
        container = gsc.read_container(exe)
        keys = container.key_list()
        key_index = 0
        checked = 0
        for res in container.resources:
            key = None
            if gsc.resource_encrypted(res):
                key = keys[min(key_index, len(keys) - 1)]
                key_index += 1
            ext = res.name.lower().rsplit(".", 1)[-1]
            if ext not in stt.EMBEDDED_MARCAS_NUMERIC_BOUNDS:
                continue
            data, ok = gsc.decode_resource(res, key)
            self.assertTrue(ok, res.name)
            self.assertEqual(stt.validate_embedded_marcas_config(data, ext), [], res.name)
            checked += 1
        self.assertEqual(checked, 17)
        self.assertTrue(stt.validate_embedded_marcas_config(b"bumptravel=1", "hdv")[0].startswith(
            "hdv: bumptravel=1.0 outside"))
        self.assertEqual(stt.validate_embedded_marcas_config(b"x=1", "car"),
                         ["unsupported embedded config extension car"])

    def test_unsupported_family_is_raw(self):
        exe = CORPUS_ROOT / "StockCarExtreme" / "GSC.exe"
        if not exe.is_file():
            self.skipTest("StockCarExtreme GSC.exe not present")
        container = gsc.read_container(exe)
        res = container.get("GameData\\Locations\\Brasilia\\Brasilia\\Brasilia.scn")
        data, ok = gsc.decode_resource(res, container.key_list()[1])
        self.assertFalse(ok)
        self.assertEqual(data, res.data)

    def test_sce_resources_decode(self):
        """StockCarExtreme resources use the SCE key schedule (+11)."""
        exe = CORPUS_ROOT / "StockCarExtreme" / "GSC.exe"
        if not exe.is_file():
            self.skipTest("StockCarExtreme GSC.exe not present")
        container = gsc.read_container(exe)
        keys = container.key_list()
        scn = container.get("GameData\\Locations\\BolognaHistoric\\"
                            "BolognaHistoric\\bolognahistoric.scn")
        data, ok = gsc.decode_resource(scn, keys[11])
        self.assertTrue(ok)
        self.assertTrue(data.startswith(b"CUBEASF\r\n"))
        self.assertGreater(len(data), 100_000)

    def test_sce_scn_references(self):
        """All MASFile refs in 70 SCE embedded .scn resolve in-locale."""
        import os
        import simbin_text_tool as stt
        exe = CORPUS_ROOT / "StockCarExtreme" / "GSC.exe"
        if not exe.is_file():
            self.skipTest("StockCarExtreme GSC.exe not present")
        container = gsc.read_container(exe)
        keys = container.key_list()
        index = 0
        refs = []
        parsed = 0
        for res in container.resources:
            key = None
            if gsc.resource_encrypted(res):
                if res.kind == 1:
                    key = keys[index + 11]
                    index += 1
            if not res.name.lower().endswith(".scn"):
                continue
            data, ok = gsc.decode_resource(res, key)
            self.assertTrue(ok, res.name)
            refs.extend(stt.parse_scn(data.decode("latin-1")).mas_files)
            parsed += 1
        self.assertEqual(parsed, 70)
        self.assertEqual(len(refs), 543)
        loose = {os.path.basename(p).lower() for p in
                 (CORPUS_ROOT / "StockCarExtreme").glob("**/*") if p.is_file()}
        embedded = {res.name.replace("\\", "/").rsplit("/", 1)[-1].lower()
                    for res in container.resources}
        basenames = {os.path.basename(v.replace("\\", "/")).lower() for v in refs}
        self.assertEqual(basenames, basenames & (loose | embedded))
        self.assertEqual(len({v for v in refs if
                              os.path.basename(v.replace("\\", "/")).lower()
                              not in loose}), 2)

    def test_embedded_track_scenes_map_sce_and_ams_layouts(self):
        import source_vfs
        sce_exe = CORPUS_ROOT / "StockCarExtreme" / "GSC.exe"
        if sce_exe.is_file():
            scenes = source_vfs.load_embedded_track_scenes(sce_exe)
            self.assertEqual(len(scenes.scenes), 70)
            self.assertEqual(scenes.decode_failed, [])
            loc = CORPUS_ROOT / "StockCarExtreme" / "GameData" / "Locations"
            # Exact stem, then unique non-FT fallback for divergent names.
            found = source_vfs.embedded_track_scene_for_layout(
                loc / "InterlagosHistoric", loc / "InterlagosHistoric" / "Interlagos76")
            self.assertIsNotNone(found)
            self.assertTrue(found[1].lower().endswith("interlagos76.scn"))
            self.assertTrue(found[2].startswith(b"CUBEASF"))
            fallback = source_vfs.embedded_track_scene_for_layout(
                loc / "Curitiba", loc / "Curitiba" / "Curitiba1")
            self.assertIsNotNone(fallback)
            self.assertTrue(fallback[1].lower().endswith("curitiba.scn"))
            self.assertFalse(fallback[1].lower().endswith("curitibaft.scn"))
        else:
            self.skipTest("StockCarExtreme GSC.exe not present")
        ams_exe = CORPUS_ROOT / "Automobilista" / "AMS.exe"
        if not ams_exe.is_file():
            self.skipTest("AMS.exe not present")
        scenes = source_vfs.load_embedded_track_scenes(ams_exe)
        self.assertEqual(len(scenes.scenes), 171)
        self.assertEqual(scenes.decode_failed, [])
        loc = CORPUS_ROOT / "Automobilista" / "GameData" / "Locations"
        found = source_vfs.embedded_track_scene_for_layout(
            loc / "Interlagos2015", loc / "Interlagos2015" / "Interlagos")
        self.assertIsNotNone(found)
        self.assertTrue(found[1].lower().endswith("interlagos15.scn"))
        self.assertIsNone(source_vfs.embedded_track_scene_for_layout(
            loc / "Caruaru", loc / "Caruaru" / "Caruaru"))  # loose scene

    def test_embedded_location_archive_adpack_stockcar(self):
        import os
        import tempfile
        import mas_tool
        import source_vfs
        sce_exe = CORPUS_ROOT / "StockCarExtreme" / "GSC.exe"
        if not sce_exe.is_file():
            self.skipTest("StockCarExtreme GSC.exe not present")
        loc = (CORPUS_ROOT / "StockCarExtreme" / "GameData" /
               "Locations" / "InterlagosHistoric")
        found = source_vfs.embedded_location_archive_for_name(
            loc, "AdPackStockcar.MAS")
        self.assertIsNotNone(found)
        exe, display, data = found
        self.assertEqual(exe.name, "GSC.exe")
        self.assertIn("ReizaCommon", display)
        self.assertGreater(len(data), 1_000_000)
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            path = Path(td) / "AdPackStockcar.MAS"
            path.write_bytes(data)
            _mt, entries = mas_tool.read_archive(path, read_data=False)
            self.assertGreater(len(entries), 10)
            names = {e.name.lower() for e in entries}
            self.assertIn("advertisements.dds", names)
        self.assertIsNone(source_vfs.embedded_location_archive_for_name(
            CORPUS_ROOT / "Automobilista" / "GameData" / "Locations"
            / "InterlagosHistoric", "AdPackStockcar.MAS"))

    def test_ams_resources_decode_via_index_keys(self):
        """AMS keys resolve through .index GUIDs + .keyMan, then LZMA-decompress."""
        exe = CORPUS_ROOT / "Automobilista" / "AMS.exe"
        if not exe.is_file():
            self.skipTest("AMS.exe not present")
        container = gsc.read_container(exe)
        mapping = gsc.resource_key_map(container)
        self.assertEqual(len(mapping), 625)
        res = container.get("GameData\\Locations\\Adelaide\\Adelaide\\Adelaide.AIW")
        key = mapping.get(gsc._norm_resource_name(res.name))
        self.assertIsNotNone(key)
        data, ok = gsc.decode_resource(res, key, "AMS.exe")
        self.assertTrue(ok)
        self.assertTrue(data.startswith(b"//[[gMa1.002f"))
        self.assertIn(b"[Features]", data)
        self.assertEqual(len(data), 440129)

    def test_ams_vehicle_configs_decode_text(self):
        """All 365 AMS embedded vehicle config resources decode to valid text."""
        exe = CORPUS_ROOT / "Automobilista" / "AMS.exe"
        if not exe.is_file():
            self.skipTest("AMS.exe not present")
        container = gsc.read_container(exe)

        def wanted(res):
            name = res.name.replace("\\", "/").lower()
            return ("/vehicles/" in ("/" + name + "/")
                    and name.rsplit(".", 1)[-1] in
                    ("hdv", "gen", "sfx", "pm", "tbc", "ini"))

        results = gsc.decode_resources(container, wanted)
        self.assertEqual(len(results), 365)
        bad = [res.name for res, data, ok in results
               if not ok or b"=" not in data[:2048] or b"\0" in data[:2048]]
        self.assertEqual(bad, [])
        hdv = next(data for res, data, ok in results
                   if res.name.lower().endswith(".hdv"))
        self.assertIn(b"[GENERAL]", hdv)

    def test_index_key_map_matches_sce_and_marcas(self):
        """Index-based path→key mapping is consistent across GSC-family EXEs."""
        for title, exe_name, ci, ck in (
                ("StockCarExtreme", "GSC.exe", 205, 215),
                ("CopaPetrobrasdeMarcas", "Marcas.exe", 32, 32)):
            exe = CORPUS_ROOT / title / exe_name
            if not exe.is_file():
                continue
            with self.subTest(title=title):
                container = gsc.read_container(exe)
                self.assertEqual(len(container.key_list()), ck)
                mapping = gsc.resource_key_map(container)
                self.assertEqual(len(mapping), ci)
                res = next(r for r in container.resources
                           if r.name.lower().endswith(".scn"))
                key = mapping.get(gsc._norm_resource_name(res.name))
                self.assertIsNotNone(key)
                data, ok = gsc.decode_resource(res, key)
                self.assertTrue(ok)
                self.assertTrue(data.startswith(b"CUBEASF"))


if __name__ == "__main__":
    unittest.main()
