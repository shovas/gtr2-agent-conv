from __future__ import annotations

import gzip
import json
import struct
import tempfile
import unittest
import zipfile
from pathlib import Path

import file_inventory
import mas_tool


class FileInventoryTest(unittest.TestCase):
    def test_classification_prioritizes_context_and_keeps_domains_separate(self):
        cases = [
            ({"record_kind": "loose_file", "relative_path": "uiData/vehicle.bmp",
              "extension": ".bmp"}, "ui_menu", "shared_game"),
            ({"record_kind": "archive_member",
              "relative_path": "GameData/Locations/Track/map.mas::ROAD.GMT",
              "archive_relative_path": "GameData/Locations/Track/map.mas",
              "member_name": "ROAD.GMT", "extension": ".gmt"},
             "geometry_mesh", "track"),
            ({"record_kind": "loose_file", "relative_path": "GameData/Sounds/Car/car.gpk",
              "extension": ".gpk", "archive_kind": "unsupported_container"},
             "archive_container", "shared_game"),
            ({"record_kind": "archive_member", "relative_path": "webhelp.jar::Help.class",
              "member_name": "Help.class", "extension": ".class"},
             "runtime_dependency", "runtime"),
            ({"record_kind": "archive_directory", "relative_path": "track.mas::Folder/",
              "extension": ""}, None, None),
            ({"record_kind": "loose_file", "relative_path": "opaque.odd",
              "extension": ".odd"}, "other_unclassified", "unknown"),
            ({"record_kind": "loose_file", "relative_path": "embedded/opaque-resource",
              "extension": "", "format_hint": "extensionless_unknown"},
             "other_unclassified", "unknown"),
            ({"record_kind": "loose_file", "relative_path": "support/opaque.pak",
              "extension": ".pak", "archive_kind": "unsupported_container"},
             "archive_container", "unknown"),
            ({"record_kind": "loose_file", "relative_path": "legacy/image.256",
              "extension": ".256", "format_hint": "bmp"}, "texture_material", "unknown"),
            ({"record_kind": "archive_member", "relative_path": "GameData/Locations/Track/data.hat",
              "extension": ".hat"}, "geometry_mesh", "track"),
            ({"record_kind": "loose_file", "relative_path": "UserData/ReplayFridge/session.vcr",
              "extension": ".vcr", "root_id": "Race07"}, "replay_telemetry", "session_global"),
            ({"record_kind": "loose_file", "relative_path": "Support/help/index.html",
              "extension": ".html"}, "documentation_localization", "unknown"),
            ({"record_kind": "loose_file", "relative_path": "Options/Options.apt",
              "extension": ".apt"}, "ui_menu", "shared_game"),
            ({"record_kind": "archive_member", "relative_path": "Support/DirectX/outer.cab::nested.cab",
              "extension": ".cab"}, "archive_container", "unknown"),
            ({"record_kind": "archive_member", "relative_path": "Plugins/Java/lib/tools.jar::com/tool.js",
              "extension": ".js"}, "runtime_dependency", "runtime"),
            ({"record_kind": "archive_member", "relative_path": "Plugins/DynHUD/lib/data.jar::net/app/commentary_info",
              "extension": ""}, "runtime_dependency", "runtime"),
            ({"record_kind": "archive_member", "relative_path": "Support/EA Help/ehlpdhtm.js",
              "extension": ".js"}, "runtime_dependency", "runtime"),
            ({"record_kind": "archive_member", "relative_path": "MoTeC/Interpreter/MOTEC7.WMF",
              "extension": ".wmf"}, "texture_material", "unknown"),
            ({"record_kind": "archive_member", "relative_path": "DIRECTX6/DRIVERS/ENG/REND2D.UC",
              "extension": ".uc"}, "runtime_dependency", "runtime"),
            ({"record_kind": "archive_member", "relative_path": "Support/vcredist.msi::0File",
              "extension": ""}, "configuration_other", "unknown"),
            ({"record_kind": "loose_file", "relative_path": "Plugins/DynHUD/Java/lib/classlist",
              "extension": ""}, "runtime_dependency", "runtime"),
            ({"record_kind": "loose_file", "relative_path": "Plugins/DynHUD/Java/LICENSE",
              "extension": ""}, "documentation_localization", "unknown"),
            ({"record_kind": "loose_file", "relative_path": "UserData/Player/Player_PLR_BAK_1",
              "extension": ""}, "configuration_other", "session_global"),
            ({"record_kind": "loose_file", "relative_path": "SeasonTool/icudtl.dat",
              "extension": ".dat"}, "runtime_dependency", "runtime"),
            ({"record_kind": "loose_file", "relative_path": "MoTeC/Interpreter/CHAN2.DAT",
              "extension": ".dat"}, "replay_telemetry", "unknown"),
            ({"record_kind": "loose_file", "relative_path": "Options/Basic Settings/Difficulty.dat",
              "extension": ".dat"}, "configuration_other", "unknown"),
            ({"record_kind": "archive_member", "relative_path": "SeasonTool/resources/app.asar::fontawesome.woff2",
              "extension": ".woff2"}, "ui_menu", "shared_game"),
            ({"record_kind": "loose_file", "relative_path": "autorun/Comic8i.ffn",
              "extension": ".ffn"}, "ui_menu", "shared_game"),
            ({"record_kind": "loose_file", "relative_path": "setup/ikernel.ex_",
              "extension": ".ex_"}, "runtime_dependency", "runtime"),
            ({"record_kind": "archive_member", "relative_path": "MoTeC/Channels/Master.chl",
              "extension": ".chl"}, "replay_telemetry", "unknown"),
            ({"record_kind": "archive_member", "relative_path": "GameData/Teams/Car/car_hpdriver_anim",
              "extension": ""}, "animation_camera", "vehicle"),
            ({"record_kind": "archive_member", "relative_path": "Support/vcredist.msi::FL_msdia71_dll_2_____X86",
              "extension": ".3643236f_fc70_11d3_a536_0090278a1bb8"}, "runtime_dependency", "runtime"),
            ({"record_kind": "loose_file", "relative_path": "SeasonTool/LICENSE",
              "extension": ""}, "documentation_localization", "unknown"),
            ({"record_kind": "loose_file", "relative_path": "SeasonTool/version",
              "extension": ""}, "configuration_other", "unknown"),
            ({"record_kind": "loose_file", "relative_path": "MoTeC/Interpreter/MATH5.BI1",
              "extension": ".bi1"}, "runtime_dependency", "runtime"),
            ({"record_kind": "loose_file", "relative_path": "MoTeC/Interpreter/MINT1.CF1",
              "extension": ".cf1"}, "runtime_dependency", "runtime"),
            ({"record_kind": "loose_file", "relative_path": "MoTeC/Interpreter/Mintwin.DEP",
              "extension": ".dep"}, "configuration_other", "unknown"),
            ({"record_kind": "loose_file", "relative_path": "MoTeC/Interpreter/MoTeC - Session Constants.xls",
              "extension": ".xls"}, "documentation_localization", "unknown"),
            ({"record_kind": "loose_file", "relative_path": "MoTeC/Logged Data/Sample.ld",
              "extension": ".ld"}, "replay_telemetry", "unknown"),
            ({"record_kind": "loose_file", "relative_path": "MoTeC/Interpreter/VDash.vws",
              "extension": ".vws"}, "replay_telemetry", "unknown"),
            ({"record_kind": "loose_file", "relative_path": "Audio/Commentary/eventdat/Events.cpp",
              "extension": ".cpp"}, "runtime_dependency", "runtime"),
            ({"record_kind": "loose_file", "relative_path": "Audio/Commentary/eventdat/Events.csi",
              "extension": ".csi"}, "audio_config", "shared_game"),
            ({"record_kind": "loose_file", "relative_path": "autorun.apm",
              "extension": ".apm"}, "ui_menu", "shared_game"),
            ({"record_kind": "archive_member", "relative_path": "Tracks/Malaysia/MALAYSIA MAIN 20SKYBOX.MAX",
              "extension": ".max"}, "geometry_mesh", "track"),
            ({"record_kind": "archive_member", "relative_path": "Options/options.mas::PMBELTITE.MAG",
              "extension": ".mag"}, "texture_material", "unknown"),
            ({"record_kind": "archive_member", "relative_path": "Tracks/Martinsville/map.mas::SDF",
              "extension": ""}, "texture_material", "track"),
            ({"record_kind": "archive_member", "relative_path": "Tracks/N_Carolina/map.mas::GRASSSHADER.MB",
              "extension": ".mb"}, "texture_material", "track"),
            ({"record_kind": "loose_file", "root_id": "SportsCarGtUsa",
              "relative_path": "Mas/GIZMO.FRN", "extension": ".frn"},
             "ui_menu", "shared_game"),
            ({"record_kind": "loose_file", "root_id": "SportsCarGtUsa",
              "relative_path": "Mas/options.frn", "extension": ".frn"},
             "ui_menu", "shared_game"),
            ({"record_kind": "loose_file", "relative_path": "dat/Matrix.mc",
              "extension": ".mc", "format_hint": "gzip"}, "configuration_other", "unknown"),
            ({"record_kind": "archive_member", "relative_path": "SeasonTool/resources/app.asar::main.bundle.js",
              "extension": ".js"}, "runtime_dependency", "runtime"),
            ({"record_kind": "archive_member", "relative_path": "SeasonTool/resources/app.asar::main.bundle.js.map",
              "extension": ".map"}, "runtime_dependency", "runtime"),
            ({"record_kind": "archive_member", "relative_path": "main.dmp::Telemetry/Tracks/1999_a1ring.dat",
              "extension": ".dat"}, "replay_telemetry", "track"),
            ({"record_kind": "embedded_resource", "relative_path": "Game.exe::.globalSettings",
              "extension": ""}, "runtime_dependency", "runtime"),
        ]
        for row, category, domain in cases:
            with self.subTest(row=row):
                result = file_inventory.classify_record(row)
                self.assertEqual(result["primary_category"], category)
                self.assertEqual(result["content_domains"], [] if domain is None else [domain])
        replay = file_inventory.classify_record({
            "record_kind": "loose_file", "root_id": "Race07",
            "relative_path": "UserData/ReplayFridge/session.vcr", "extension": ".vcr",
        })
        self.assertEqual(replay["source_role"], "runtime_user_data")
        opaque = file_inventory.classify_record({
            "record_kind": "loose_file", "relative_path": "support/opaque.pak",
            "extension": ".pak", "archive_kind": "unsupported_container",
        })
        self.assertIn("member_list_unavailable", opaque["classification_tags"])

    def test_scope_keeps_shared_alias_duplicate_and_absent_states(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Main").mkdir()
            (root / "Alias").mkdir()
            catalog = {
                "scope_open": True,
                "target": {"id": "gtr2", "source_roots": ["Target"]},
                "products": [
                    {"id": "a", "title": "A", "corpus_id": "a",
                     "corpus_state": "present_independent", "source_roots": ["Main"]},
                    {"id": "b", "title": "B", "corpus_id": "a",
                     "corpus_state": "present_shared", "source_roots": ["Main"]},
                    {"id": "a2", "title": "A2", "corpus_id": "a2",
                     "corpus_state": "present_independent", "source_roots": ["Alias"],
                     "same_content_as": "a"},
                    {"id": "missing", "title": "Missing", "corpus_id": None,
                     "corpus_state": "absent", "source_roots": []},
                ],
                "unresolved_scope": [],
            }
            scope = file_inventory.build_scope(catalog, root)
            self.assertEqual(scope["summary"]["products_total"], 4)
            self.assertEqual(scope["summary"]["products_present"], 3)
            self.assertEqual(scope["summary"]["products_absent"], 1)
            self.assertEqual(scope["summary"]["unique_source_roots"], 2)
            shared = next(r for r in scope["source_roots"] if r["root_id"] == "Main")
            self.assertTrue(shared["shared_product_root"])
            self.assertEqual(shared["product_ids"], ["a", "b"])

    def test_census_lists_loose_mas_zip_and_directories_without_extraction(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "Corpus"
            root.mkdir()
            (root / "loose.noext").write_bytes(b"BMtest")
            mas_path = root / "track.mas"
            payload = b"mesh"
            mas_tool.write_archive(mas_path, [mas_tool.Entry(
                "Meshes\\Road.gmt", 0, len(payload), len(payload), data=payload
            )], mas_type=0)
            with zipfile.ZipFile(root / "installer.zip", "w") as archive:
                archive.writestr("Installer/", "")
                archive.writestr("Installer/setup.ini", "x=1\n")
            with zipfile.ZipFile(root / "webhelp.jar", "w") as archive:
                archive.writestr("Help.class", b"class")
            (root / "opaque.pak").write_bytes(b"opaque")
            scope = {
                "summary": {"products_total": 1, "missing_source_roots": 0},
                "source_roots": [{"root_id": "Corpus", "relative_path": "Corpus",
                                  "observed_state": "present", "product_ids": ["g"]}],
            }
            scope_path = base / "scope.json"
            scope_path.write_text(json.dumps(scope), encoding="utf-8")
            output = base / "census.jsonl.gz"
            summary_path = base / "summary.json"
            summary = file_inventory.write_census(scope_path, output, summary_path, base)
            self.assertEqual(summary["loose_files"], 5)
            self.assertEqual(summary["archive_containers"], 4)
            self.assertEqual(summary["archive_members"], 3)
            self.assertEqual(summary["archive_directories"], 1)
            self.assertEqual(summary["unsupported_containers"], 1)
            self.assertEqual(summary["source_roots_partial"], 1)
            rows = [json.loads(line) for line in gzip.open(output, "rt", encoding="utf-8")]
            self.assertEqual(sum(r["record_kind"] == "archive_member" for r in rows), 3)
            self.assertEqual(sum(r["record_kind"] == "archive_directory" for r in rows), 1)
            self.assertEqual((root / "Installer" ).exists(), False)
            self.assertEqual(
                file_inventory._candidate_archive(Path("data.cab"), b"ISc(installshield"),
                "unsupported_installshield_cab",
            )

    def test_asar_member_index_is_listed_without_extracting_payloads(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "Corpus"
            root.mkdir()
            json_header = json.dumps({"files": {
                "index.html": {"size": 5, "offset": "0"},
                "assets": {"files": {
                    "logo.png": {"size": 4, "offset": "5"},
                    "native.dll": {"size": 6, "unpacked": True},
                }},
            }}, separators=(",", ":")).encode("utf-8")
            padded = json_header + b"\0" * ((-len(json_header)) % 4)
            pickle = struct.pack("<II", 4 + len(padded), len(json_header)) + padded
            (root / "app.asar").write_bytes(struct.pack("<II", 4, len(pickle)) + pickle + b"12345" + b"PNG!")
            unpacked = root / "app.asar.unpacked" / "assets"
            unpacked.mkdir(parents=True)
            (unpacked / "native.dll").write_bytes(b"binary")
            scope = {
                "summary": {"products_total": 1, "missing_source_roots": 0},
                "source_roots": [{"root_id": "Corpus", "relative_path": "Corpus",
                                  "observed_state": "present", "product_ids": ["g"]}],
            }
            scope_path = base / "scope.json"
            scope_path.write_text(json.dumps(scope), encoding="utf-8")
            summary_path = base / "summary.json"
            output = base / "census.jsonl.gz"
            summary = file_inventory.write_census(scope_path, output, summary_path, base)
            rows = [json.loads(line) for line in gzip.open(output, "rt", encoding="utf-8")]
        members = [row for row in rows if row.get("record_kind") == "archive_member"]
        self.assertEqual(summary["unsupported_containers"], 0)
        self.assertEqual(summary["archive_members"], 2)
        self.assertEqual({row["member_name"] for row in members}, {"index.html", "assets/logo.png"})
        self.assertEqual(file_inventory.classify_record(members[0])["primary_category"], "documentation_localization")
        self.assertTrue(any(row.get("relative_path") == "app.asar.unpacked/assets/native.dll" for row in rows))
        bad_header = json.dumps({"files": {"..": {"size": 1, "offset": "0"}}}).encode("utf-8")
        bad_padded = bad_header + b"\0" * ((-len(bad_header)) % 4)
        bad_pickle = struct.pack("<II", 4 + len(bad_padded), len(bad_header)) + bad_padded
        with tempfile.TemporaryDirectory() as bad_tmp:
            bad_asar = Path(bad_tmp) / "unsafe.asar"
            bad_asar.write_bytes(struct.pack("<II", 4, len(bad_pickle)) + bad_pickle + b"x")
            with self.assertRaisesRegex(ValueError, "unsafe ASAR member name"):
                file_inventory._archive_members(bad_asar, "asar")


if __name__ == "__main__":
    unittest.main()
