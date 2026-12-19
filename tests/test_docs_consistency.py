"""Quick-tier guards for cross-document, dashboard and archive truth consistency."""
import datetime
import hashlib
import json
import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import conversion_status as cs  # noqa: E402
from tests.test_planner_guidance import check_live_board  # noqa: E402

ARCHIVE = ROOT.parent / "gtr2-project-archive"


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


class DashboardTruthTest(unittest.TestCase):
    def test_dashboard_current_vehicle_and_gsc_facts(self):
        fams = cs.FAMILIES
        rf1 = next(f for f in fams
                   if f["family"] == "rFactor 1"
                   and f["format"] == "vehicle batch conversion")
        self.assertIn("full 13/13 model roots", rf1["coverage"])
        self.assertIn("272", rf1["coverage"])
        self.assertIn("1,535", rf1["coverage"])
        vehicle = next(f for f in fams
                       if f["format"] == "vehicle packaging + audit")
        self.assertIn("1,307/1,310", vehicle["coverage"])
        self.assertIn("AMS embedded EXE vehicle configs",
                      " ".join(f["gap"] for f in fams) + " " +
                      " ".join(b["issue"] for b in cs.BLOCKERS))
        gsc = next(f for f in fams if f["family"] == "GSC family")
        self.assertIn("GSC 13/13", gsc["coverage"])
        self.assertIn("Copa 2/2 (18/910/1,234/52 clean)", vehicle["coverage"])
        by_fmt = {(f["family"], f["format"]): f for f in fams}
        self.assertIn("29/29", by_fmt[("GT Legends", "vehicle batch conversion")]["coverage"])
        self.assertIn("19/19", by_fmt[("GTR 2004", "vehicle batch conversion")]["coverage"])
        self.assertIn("2/2", by_fmt[("Top Race 2009", "GMT meshes + track packages")]["coverage"])
        self.assertIn("2/2", by_fmt[("Superleague F2009", "config parsers + track packages")]["coverage"])
        self.assertIn("1/1", by_fmt[("TC 2000", "RCD/talent configs + track packages")]["coverage"])
        self.assertIn("1/1", by_fmt[("Lexus IS F Track Time", "old-layout GMTs")]["coverage"])
        blockers = " ".join(
            f"{b['issue']} {b['state']} {b['detail']}" for b in cs.BLOCKERS)
        self.assertIn("AMS embedded EXE vehicle configs", blockers)
        self.assertIn("resolved", blockers.lower())

    def test_dashboard_has_no_superseded_drift_claims(self):
        joined = " ".join(
            f"{f.get('coverage', '')} {f.get('gap', '')} "
            f"{f.get('validation', '')}" for f in cs.FAMILIES)
        blockers = " ".join(
            f"{b['issue']} {b['state']} {b['detail']}" for b in cs.BLOCKERS)
        text = joined + " " + blockers
        for stale in (
                "12-dir rerun pending",
                "GenString/numeric visual tokens and upgrade HDV physics lines open",
                "full 12-dir rerun pending",
                "AMS loose+embedded configs incomplete",
                "embedded AMS.exe configs encrypted/unsupported",
                "AMS encrypted configs fail the printable/text gate",
                "365 decode-failed AMS.exe resources",
                "365 embedded resources decode-failed",
                "per-vehicle GenString tokens pending",
                "representative vehicle packaging verified",
                "38/102/16 car stubs",
                "full post-packaging vehicle batch pending",
                "full post-packaging vehicle batches pending",
                "CUBE MTS 4.20 / skinned geometry",
                "complete artifact set re-run in progress"):
            self.assertNotIn(stale, text)


class DocsTruthTest(unittest.TestCase):
    def test_current_mission_is_expanded_and_current(self):
        doc = _read("docs/current-mission.md")
        for needle in ("N1–N34", "§13.4", "13.4.1",
                       "13.4.2", "13.4.3", "13.4.4", "N24", "N34"):
            self.assertIn(needle, doc)
        agents = _read("AGENTS.md")
        self.assertIn("docs/current-mission.md", agents)
        self.assertIn("N1–N34", agents)
        self.assertIn("§13.4", agents)
        # Multi-agent protocol must be referenced prominently in the agent
        # instructions every session auto-loads (top of AGENTS.md), so all
        # agents are implicitly aware of role hats / board claims.
        self.assertIn("docs/multi-agent-protocol.md", agents)
        self.assertIn("docs/agent-board.json", agents)
        check_live_board(_read("docs/agent-board.json"),
                         _read("docs/planner-guidance/README.md"))
        self.assertLess(agents.index("docs/multi-agent-protocol.md"), 4000)

    def test_simulator_coverage_rows_current(self):
        doc = _read("docs/simulator-coverage.md")
        for needle in ("1,307/1,310", "full 13/13 model roots",
                       "full 2/2 model roots", "21/21 model roots",
                       "364 embedded entries", "VEHICLE.MAS",
                       "29/29 model roots", "19/19 model roots",
                       "tc2000_full_batch_20261215.json"):
            self.assertIn(needle, doc)
        for stale in ("older 12-dir batch rerun pending",
                      "source vehicle denominator and full batch pending",
                      "AMS embedded configs encrypted/unsupported",
                      "365 embedded resources decode-failed",
                      "representative `PaceCar/VectraGT_SC`",
                      "full post-packaging vehicle batch pending (N3/N9)",
                      "old-format mapping open",
                      "mapping open",
                      "cars accepted by client with binary patch"):
            self.assertNotIn(stale, doc)

    def test_matrix_full_plan_capabilities_corpus_summary_current(self):
        matrix = _read("docs/conversion-matrix.md")
        for needle in ("1,307/1,310", "29/29 model roots",
                       "19/19 model roots", "toprace_full_batch_20261215.json",
                       "tc2000_full_batch_20261215.json"):
            self.assertIn(needle, matrix)
        self.assertNotIn("legacy car data uninvestigated", matrix)
        self.assertNotIn("full post-packaging batch pending", matrix)
        plan = _read("docs/full-conversion-plan.md")
        for stale in ("full 12-dir rerun pending",
                      "reused GTR1 TRKs still need GTR2 shared-name conventions",
                      "12/12 top-level dirs",
                      "strict post-packaging rerun pending"):
            self.assertNotIn(stale, plan)
        self.assertIn("1,307/1,310", plan)
        caps = _read("CAPABILITIES.md")
        for needle in ("90,419/90,419", "1,307/1,310", "resource_key_map",
                       "scgt_all_vehicles_20261216.json"):
            self.assertIn(needle, caps)
        for stale in ("pending inclusion in `batch_convert` roots",
                      "79,054/79,054", "WS4).",
                      "GTR2 config/physics mapping remains open"):
            self.assertNotIn(stale, caps)
        corpus = _read("docs/corpus-reference.md")
        self.assertIn("1,712/1,712", corpus)
        for stale in ("1,614 written", "none expose the standard GMT magic"):
            self.assertNotIn(stale, corpus)
        summary = _read("knowledge/SUMMARY.md")
        # SUMMARY was retired 2026-12-16 to a pure pointer (old mixed snapshot
        # preserved in git history); guard the redirect and absence of stale
        # snapshot claims rather than requiring retired figures.
        self.assertIn("Retired 2026-12-16", summary)
        self.assertIn("docs/current-mission.md", summary)
        for stale in ("CONVERTED CAR ACCEPTED", "90,419/90,419",
                      "MTS 4.20 geometry, and"):
            self.assertNotIn(stale, summary)
        for rel, doc in (("CHANGES.md", _read("CHANGES.md")),
                         ("knowledge/CHANGELOG.md",
                          _read("knowledge/CHANGELOG.md"))):
            blocks = re.split(r"(?m)(?=^## )", doc)[1:]
            self.assertTrue(blocks, f"{rel} must contain entries")
            stamps = []
            for block in blocks:
                lines = block.splitlines()
                m = re.match(
                    r"^## (\d{4}-\d{2}-\d{2})(?: (\d{2}:\d{2}:\d{2}))?\b",
                    lines[0])
                self.assertIsNotNone(
                    m, f"unparseable {rel} heading: {lines[0]}")
                stamps.append(datetime.datetime.strptime(
                    m.group(1) + " " + (m.group(2) or "00:00:00"),
                    "%Y-%m-%d %H:%M:%S"))
                self.assertTrue(any(line.strip() for line in lines[1:]),
                                f"empty {rel} entry: {lines[0]}")
            self.assertEqual(stamps, sorted(stamps, reverse=True),
                             f"{rel} entries must be newest-first")

    def test_readme_features_and_tracked_discipline_doc(self):
        readme = _read("README.md")
        for name in ("docs/handoff-20261215.md", "docs/simulator-coverage.md",
                     "docs/conversion-matrix.md", "docs/tmpdir-policy.md",
                     "docs/gtr2-runtime-setup.md",
                     "docs/negative-results-index.md",
                     "docs/archive-reorganization-20261215.md"):
            self.assertIn(name, readme)
        features = _read("FEATURES.md")
        nums = [m.group(1) for m in
                re.finditer(r"^## (\d+)\.", features, re.M)]
        self.assertEqual(len(nums), len(set(nums)), nums)
        discipline = ROOT / "docs" / "AGENT_EXECUTION_DISCIPLINE.md"
        self.assertTrue(discipline.is_file())
        self.assertNotIn("docs/AGENT_EXECUTION_DISCIPLINE.md",
                         _read(".gitignore"))


class ArchiveConsistencyTest(unittest.TestCase):
    def test_sync_archive_helper_updates_manifest_and_readme(self):
        import tempfile
        import archive_manifest_sync as sync
        with tempfile.TemporaryDirectory(
                dir=os.environ.get("TMPDIR") or "/tmp") as td:
            root = Path(td)
            (root / "README.md").write_text(
                "Archive holds **1 files on disk**; lists **0 entries**, "
                "**0 bytes (~0.00 MB)**.\n", encoding="utf-8")
            (root / "a.txt").write_bytes(b"abc")
            result = sync.sync_archive(root)
            self.assertEqual(result["files"], 2)
            readme = (root / "README.md").read_text(encoding="utf-8")
            self.assertIn("**3 files on disk**", readme)
            self.assertIn("lists **2 entries**,", readme)
            self.assertIn(f"**{result['bytes']:,} bytes", readme)
            again = sync.sync_archive(root)
            self.assertEqual(result, again)

    def test_manifest_and_readme_consistent(self):
        manifest_path = ARCHIVE / "MANIFEST.json"
        if not manifest_path.is_file():
            self.skipTest("project archive not present")
        manifest = json.loads(manifest_path.read_text())
        files = manifest["files"]
        counts = manifest["counts"]
        self.assertEqual(counts["files"], len(files))
        self.assertEqual(counts["bytes"], sum(e["bytes"] for e in files))
        on_disk = set()
        for p in ARCHIVE.rglob("*"):
            if p.is_file() and p.name != "MANIFEST.json":
                on_disk.add(p.relative_to(ARCHIVE).as_posix())
        listed = {e["path"] for e in files}
        self.assertEqual(listed, on_disk)
        # Verify hashes/bytes for all entries (archive is ~100 MB).
        for e in files:
            p = ARCHIVE / e["path"]
            data = p.read_bytes()
            self.assertEqual(len(data), e["bytes"], e["path"])
            self.assertEqual(hashlib.sha256(data).hexdigest(),
                             e["sha256"], e["path"])
        readme = (ARCHIVE / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"{counts['files']:,} entries", readme)
        self.assertIn(f"{counts['bytes']:,} bytes", readme)


if __name__ == "__main__":
    unittest.main()
