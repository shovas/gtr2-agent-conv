from __future__ import annotations

import gzip
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

import file_inventory
import mas_tool


class FileInventoryTest(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
