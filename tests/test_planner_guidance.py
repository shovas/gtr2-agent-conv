"""Quick-tier guards for the versioned Planner -> Worker guidance lifecycle."""
from datetime import datetime, timedelta, timezone
import warnings
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


UNIT_STATUS = re.compile(
    r"IN PROGRESS(?: — checkpoint [0-9a-f]{7,40})?|COMMITTED \(checkpoint "
    r"[0-9a-f]{7,40}\)|BLOCKED \(needs: .+\)|COMPLETE \(review-ready\)|"
    r"HANDED OFF \(unverified\)|PARKED"
)


def check_live_board(board, index, now=None):
    """Check live records only. Age is a prompt to inspect, never a release."""
    now = now or datetime.now(timezone.utc)
    active = re.findall(r"^\| (G\d+) \| \*\*ACTIVE\*\* \|", index, re.M)
    pointers = re.findall(r"^Active guidance: (.*)$", board, re.M)
    if len(pointers) != 1 or sorted(pointers[0].split(", ")) != sorted(active or ["none"]):
        raise ValueError(f"Active guidance mismatch: {pointers} vs {active}")

    units, locks = set(), set()
    for line in board.splitlines():
        line = line.strip()
        if re.match(r"^\|\s*WU-", line):
            fields = [v.strip() for v in line.strip("|").split("|")]
            if len(fields) != 5 or not all(fields):
                raise ValueError(f"Malformed unit: {line}")
            unit, _, status, commits, evidence = fields
            if not re.fullmatch(r"WU-[1-9]\d*", unit) or unit in units:
                raise ValueError(f"Invalid or duplicate unit: {unit}")
            units.add(unit)
            if not UNIT_STATUS.fullmatch(status):
                raise ValueError(f"{unit}: invalid status {status}")
            if status == "COMPLETE (review-ready)" and (
                not re.search(r"\b[0-9a-f]{7,40}\b", commits)
                or evidence.lower() in {"pending", "tbd", "none"}
            ):
                raise ValueError(f"{unit}: completion needs a commit and evidence")
        elif line.startswith("Lock:"):
            resource, owner, stamp = (v.strip() for v in line[5:].split("|"))
            if not resource or not owner or resource in locks:
                raise ValueError(f"Invalid or duplicate lock: {line}")
            locks.add(resource)
            started = datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S %z")
            if started > now:
                raise ValueError(f"Future lock timestamp: {line}")
            if now - started > timedelta(hours=2):
                warnings.warn(f"Inspect potentially stale lock before takeover: {line}")


class PlannerGuidanceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = ROOT / "docs" / "planner-guidance"
        cls.readme = (cls.dir / "README.md").read_text(encoding="utf-8")
        cls.protocol = (ROOT / "docs" / "multi-agent-protocol.md").read_text(
            encoding="utf-8")
        cls.agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        cls.board = (ROOT / "docs" / "agent-board.md").read_text(encoding="utf-8")

    def _files(self):
        return sorted(p for p in self.dir.glob("G[0-9][0-9][0-9]-*.md")
                      if p.is_file())

    def _readme_rows(self):
        rows = {}
        for line in self.readme.splitlines():
            if not line.startswith("| G"):
                continue
            cols = [c.strip() for c in line.strip("|").split("|")]
            if len(cols) >= 7:
                gid = cols[0].strip("* ")
                self.assertNotIn(gid, rows, f"duplicate index row: {gid}")
                rows[gid] = cols
        return rows

    def test_guidance_directory_and_metadata(self):
        self.assertTrue((self.dir / "README.md").is_file())
        files = self._files()
        self.assertTrue(files, "at least one published guidance file expected")
        required = ("Guidance ID", "Status", "Published", "Updated", "Author",
                    "Scope", "Source commit", "Evidence base", "Supersedes",
                    "Superseded by")
        allowed = {"ACTIVE", "CONSUMED", "SUPERSEDED", "WITHDRAWN"}
        for p in files:
            text = p.read_text(encoding="utf-8")
            for field in required:
                self.assertRegex(text, rf"(?mi)^- \*\*{re.escape(field)}:\*\*",
                                 f"{p.name}: missing metadata field {field}")
            id_match = re.search(r"(?mi)^- \*\*Guidance ID:\*\*\s*(G\d{3})\b", text)
            self.assertIsNotNone(id_match, f"{p.name}: missing Guidance ID")
            gid = id_match.group(1)
            self.assertTrue(p.name.startswith(gid + "-"),
                            f"{p.name}: filename does not start with {gid}-")
            status = re.search(r"(?mi)^- \*\*Status:\*\*\s*`?([A-Z]+)`?", text)
            self.assertIsNotNone(status, f"{p.name}: missing Status")
            self.assertIn(status.group(1), allowed, f"{p.name}: bad Status")
        # The legacy broad note must be explicitly distinguishable as superseded.
        legacy = (ROOT / "docs" / "worker-guidance-20261217.md").read_text(
            encoding="utf-8")
        self.assertIn("SUPERSEDED", legacy.splitlines()[2])

    def test_readme_index_matches_files(self):
        rows = self._readme_rows()
        self.assertTrue(rows, "README index has no guidance rows")
        files = self._files()
        file_ids = {p.name.split("-", 1)[0] for p in files}
        self.assertEqual(len(files), len(file_ids), "duplicate guidance ID")
        self.assertEqual(set(rows), file_ids)
        for gid, cols in rows.items():
            self.assertIn(cols[1].replace("*", "").strip(),
                          {"ACTIVE", "CONSUMED", "SUPERSEDED", "WITHDRAWN"})
            link = re.search(r"\[[^\]]+\]\(([^)]+)\)", cols[6])
            self.assertIsNotNone(link, f"{gid}: missing file link in README")
            self.assertTrue((self.dir / link.group(1)).is_file(),
                            f"{gid}: linked file missing")
            p = next(p for p in files if p.name.startswith(gid + "-"))
            self.assertEqual(link.group(1), p.name)
            text = p.read_text(encoding="utf-8")
            m = re.search(r"(?mi)^- \*\*Status:\*\*\s*`?([A-Z]+)`?", text)
            self.assertEqual(m.group(1), cols[1].replace("*", "").strip(),
                             f"{gid}: README status != file status")

    def test_board_and_agents_point_to_guidance_index(self):
        self.assertIn("docs/planner-guidance/README.md", self.agents)
        self.assertIn("docs/planner-guidance/README.md", self.protocol)
        self.assertIn("planner-guidance/README.md", self.board.split("---", 1)[0])
        check_live_board(self.board, self.readme)
        now = datetime(2026, 12, 18, 12, tzinfo=timezone.utc)
        header = "Active guidance: none\n"
        unit = "| WU-1 | scope | COMPLETE (review-ready) | abc1234 | passed |\n"
        lock = "Lock: TEST | worker | 2026-12-18 12:00:00 +0000\n"
        check_live_board(header + unit + lock, "", now)
        for bad in (unit * 2, lock * 2, unit.replace("abc1234", "pending"),
                    unit.replace("COMPLETE (review-ready)", "DONE"),
                    lock.replace("12:00", "13:00"), lock.replace("12:00", "25:00")):
            with self.subTest(record=bad), self.assertRaises(ValueError):
                check_live_board(header + bad, "", now)
        with self.assertRaisesRegex(ValueError, "guidance mismatch"):
            check_live_board(header, "| G111 | **ACTIVE** |", now)
        with self.assertWarnsRegex(UserWarning, "potentially stale"):
            check_live_board(header + lock, "", now + timedelta(hours=3))
        # The protocol must keep the two Planner outputs separate and reject
        # duplicate-tick prompting.
        for needle in ("### 3.2", "### 3.3", "complete", "ACTIVE",
                       "SUPERSEDED", "no-op", "duplicate"):
            self.assertIn(needle.lower(), self.protocol.lower())


if __name__ == "__main__":
    unittest.main()
