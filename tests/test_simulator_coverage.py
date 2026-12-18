"""Quick-tier consistency checks for simulator coverage reconciliation docs."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402


class SimulatorCoverageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = (ROOT / "docs" / "simulator-coverage.md").read_text(encoding="utf-8")
        cls.matrix = (ROOT / "docs" / "conversion-matrix.md").read_text(encoding="utf-8")
        cls.inventory = (ROOT / "knowledge" / "topics" /
                         "simulator-inventory.md").read_text(encoding="utf-8")

    def _rows(self):
        rows = {}
        for line in self.doc.splitlines():
            if not line.startswith("| ") or line.startswith("| Declared") or line.startswith("|---"):
                continue
            cols = [c.strip() for c in line.strip("|").split("|")]
            if len(cols) == 6:
                rows[cols[0]] = cols
        return rows

    def test_all_declared_simulators_present(self):
        rows = self._rows()
        required = [
            "Sports Car GT", "F1 2000", "F1 Championship Season 2000",
            "F1 2001", "F1 2002", "F1 Challenge 99-02",
            "NASCAR Thunder 2003", "NASCAR Thunder 2004",
            "NASCAR SimRacing", "GTR (2004)", "GT Legends",
            "Race – The WTCC Game", "Race 07 and all expansions",
            "GTR Evolution", "STCC titles", "Race On",
            "BMW M3 Challenge", "Volvo – The Game",
            "RaceRoom The Game", "RaceRoom The Game 2",
            "rFactor", "ARCA Sim Racing",
            "Game Stock Car and subsequent releases",
            "Stock Car Extreme", "Copa Petrobras de Marcas",
            "Automobilista", "Lexus IS F Track Time",
            "Superleague Formula 2009", "Top Race 2009", "TC 2000",
            "Turismo Carretera titles (incl. Simulador Turismo Carretera and STC 2012)",
            "rFactor 2 and other later isiMotor-derived titles",
            "Formula Truck", "GTR2 (target)",
        ]
        for name in required:
            self.assertIn(name, rows, f"missing simulator row: {name}")

    def test_local_corpus_folders_and_absences(self):
        rows = self._rows()
        absent = []
        for name, cols in rows.items():
            local = cols[1]
            if local.startswith("ABSENT"):
                absent.append(name)
                continue
            if "alias via" in local:
                continue
            if name == "GTR2 (target)":
                self.assertIn("GTR2Steam", cols[2])
                self.assertTrue((CORPUS_ROOT / "GTR2Steam").is_dir())
                continue
            folders = re.findall(r"`([A-Za-z0-9_]+)/`", local)
            self.assertTrue(folders, f"no local corpus folder parsed for {name}")
            for folder in folders:
                self.assertTrue((CORPUS_ROOT / folder).is_dir(),
                                f"declared local corpus missing: {folder} ({name})")
        joined = " ".join(absent)
        for expected in ("ARCA Sim Racing", "Turismo Carretera", "rFactor 2"):
            self.assertIn(expected, joined)
        # Matrix absent section and coverage page agree on the four still-missing titles.
        for title in ("ARCA Sim", "Turismo Carretera", "STC 2012", "rFactor 2"):
            self.assertIn(title, self.matrix)
            self.assertIn(title, self.doc)
        # Formula Truck 2013 arrived 2026-12-17: present Level-1 row, not ABSENT.
        formula = rows["Formula Truck"]
        self.assertNotIn("ABSENT", formula[1])
        self.assertIn("FormulaTruck2013/", formula[1])
        self.assertTrue((CORPUS_ROOT / "FormulaTruck2013").is_dir())
        self.assertIn("26 AIW-bearing layouts", " ".join(formula))

    def test_alias_scope_is_explicit(self):
        rows = self._rows()
        for name in ("Race – The WTCC Game", "GTR Evolution", "STCC titles", "Race On"):
            self.assertIn("alias", rows[name][1].lower())
        # Every present local corpus folder appears in the matrix table text
        # or in its absent-corpus paragraph.
        for name, cols in rows.items():
            if cols[1].startswith("ABSENT"):
                continue
            base = name.split(" and ")[0].split(" (")[0]
            if base in ("GTR2", "Race – The WTCC Game", "GTR Evolution",
                        "STCC titles", "Race On"):
                continue
            self.assertTrue(base.split()[0] in self.matrix,
                            f"matrix lacks corpus mention for {name}")

    def test_n28_harness_audit_table_covers_every_present_track_title(self):
        marker = "## Track audit harness coverage (N28/N15, 2026-12-16)"
        self.assertIn(marker, self.doc)
        section = self.doc.split(marker, 1)[1].split(
            "## Missing-corpus intake checklist", 1)[0]
        required = (
            "Game Stock Car and subsequent releases", "F1 2000",
            "F1 Championship Season 2000", "F1 2001", "F1 2002",
            "F1 Challenge 99-02", "NASCAR Thunder 2003",
            "NASCAR Thunder 2004", "NASCAR SimRacing", "GTR (2004)",
            "GT Legends", "Race 07 and all expansions", "BMW M3 Challenge",
            "Volvo – The Game", "RaceRoom The Game",
            "RaceRoom The Game 2", "rFactor", "Sports Car GT",
            "Stock Car Extreme", "Copa Petrobras de Marcas",
            "Automobilista", "Lexus IS F Track Time",
            "Superleague Formula 2009", "Top Race 2009", "TC 2000")
        for title in required:
            self.assertIn(f"| {title} |", section, f"harness table missing {title}")
        # Dated reports and source-side classifications are present.
        self.assertIn("harness_gsc_velopark_20261216.json", section)
        self.assertIn("harness_f12000_montreal_20261216.json", section)
        self.assertIn("f12001_track_packages_v6_20261216.json", section)
        self.assertIn("3d_l_people48.gmt", section)
        self.assertIn("trk_scene_problems", section)
        self.assertIn("26 cases across 25 track titles covered through", section)
        self.assertIn("Formula Truck 2013\nis newly present", section)

    def test_source_track_denominators_refreshed(self):
        rows = self._rows()
        volvo = " ".join(rows["Volvo – The Game"])
        self.assertIn("2/2 layouts packaged", volvo)
        self.assertIn("2/2 counted", volvo)
        self.assertNotIn("layout denominator beyond packaged layouts", volvo)
        rr1 = " ".join(rows["RaceRoom The Game"])
        self.assertIn("1 location / 3 layouts", rr1)
        self.assertIn("3/3 layouts packaged", rr1)
        rr2 = " ".join(rows["RaceRoom The Game 2"])
        self.assertIn("4 locations / 6 layouts", rr2)
        self.assertIn("6/6 layouts packaged", rr2)
        self.assertNotIn("not yet counted", self.doc)

    def test_stale_f1_scgt_and_runtime_rows_refreshed(self):
        rows = self._rows()
        for name in ("F1 2000", "F1 Championship Season 2000"):
            row = " ".join(rows[name])
            self.assertIn("25/25", row)
            self.assertIn("f12000_car_to_gtr2.py", row)
            self.assertIn("audit-clean", row)
            for stale in ("mapping open", "old-format mapping open",
                          "batch probe 13 model roots"):
                self.assertNotIn(stale, row)
        race07 = " ".join(rows["Race 07 and all expansions"])
        self.assertNotIn("with binary patch", race07)
        self.assertIn("without binary patch", race07)
        self.assertNotIn("mapping open", self.doc)
        # Companion docs reconciled with the same verified batch evidence.
        plan = (ROOT / "docs" / "full-conversion-plan.md").read_text(
            encoding="utf-8")
        self.assertNotIn("strict post-packaging rerun pending", plan)
        self.assertIn("gtr1_full_batch_20261215.json", plan)
        self.assertIn("56/56", plan)
        caps = (ROOT / "CAPABILITIES.md").read_text(encoding="utf-8")
        self.assertNotIn("GTR2 config/physics mapping remains open", caps)
        self.assertIn("scgt_all_vehicles_20261216.json", caps)
        vehicles = (ROOT / "knowledge" / "topics" /
                    "vehicles.md").read_text(encoding="utf-8")
        self.assertNotIn("GTR2 conversion mapping open", vehicles)
        self.assertIn("scgt_all_vehicles_20261216.json", vehicles)

    def test_formula_truck_n37_n38_n39_offline_guards(self):
        rows = self._rows()
        row = " ".join(rows["Formula Truck"])
        for token in ("N36", "N37", "N38", "N39",
                      "26/26", "27/27", "28/28",
                      "formula_truck_track_regen_aggregate_20261218.json",
                      "formula_truck_vehicle_full_batch_20261218.json",
                      "formula_truck_install_audit_20261218.json",
                      "formula_truck_audio_ui_inventory_20261218.json",
                      "no playability claim"):
            self.assertIn(token, row, f"Formula Truck row missing {token!r}")
        plan = ROOT / "docs" / "formula-truck-2013-integration-plan.md"
        self.assertTrue(plan.is_file())
        self.assertIn("N38 / FT-3", plan.read_text(encoding="utf-8"))
        mission = (ROOT / "docs" / "current-mission.md").read_text(
            encoding="utf-8")
        self.assertIn("| N39 |", mission)
        self.assertIn("N39 / FT-4 (DONE OFFLINE", mission)
        topic = (ROOT / "knowledge" / "topics" /
                 "formula-truck-2013.md").read_text(encoding="utf-8")
        self.assertIn("N39/FT-4", topic)
        self.assertIn("formula_truck_install_audit_20261218.json", topic)
        import vehicle_batch
        self.assertIn("formula_truck", vehicle_batch.FAMILIES)

    def test_formula_truck_n40_closure_truth_guards(self):
        mission = (ROOT / "docs" / "current-mission.md").read_text(
            encoding="utf-8")
        self.assertIn("| N40 |", mission)
        self.assertIn("N40 / FT-5 (DONE OFFLINE", mission)
        self.assertIn(
            "formula-truck-runtime-cells-pending-20261218/preregistration.json",
            mission)
        self.assertIn("PENDING_UNSPENT", mission)
        for rel in ("knowledge/SOURCES.md", "docs/corpus-reference.md"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            formula_line = next(
                (line for line in text.splitlines()
                 if "FormulaTruck2013/" in line and line.startswith("| `FormulaTruck2013/`")),
                "")
            self.assertTrue(formula_line, rel)
            self.assertIn("Level 4 offline", formula_line)
            self.assertIn("26/26", formula_line)
            self.assertIn("27/27", formula_line)
            self.assertIn("28/28", formula_line)
            self.assertNotIn("source inventory 2026-12-17 only", formula_line)
            self.assertNotIn("no conversion/runtime run", formula_line)
            self.assertNotIn("conversion not yet run", formula_line)
        cap = (ROOT / "CAPABILITIES.md").read_text(encoding="utf-8")
        self.assertNotIn("Formula Truck and rFactor 2 have no local corpus", cap)
        self.assertIn("Formula Truck 2013", cap)
        neg = (ROOT / "docs" / "negative-results-index.md").read_text(
            encoding="utf-8")
        self.assertIn("Formula Truck 2013 source-side residuals", neg)
        topic = (ROOT / "knowledge" / "topics" /
                 "formula-truck-2013.md").read_text(encoding="utf-8")
        self.assertIn("N40/FT-5 COMPLETE OFFLINE", topic)
        self.assertIn("PENDING_UNSPENT", topic)
        self.assertIn("Level 4 offline-complete", topic)


if __name__ == "__main__":
    unittest.main()
