"""MACP schema, lifecycle and primary worktree tests using disposable repositories."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import macp_board as m


def act(op, **kwargs):
    return dict(op=op, **kwargs)


def empty_board():
    return dict(schema_version=1, revision=1, next_unit=1, sessions={}, units={},
                handoffs={}, locks={}, budgets={}, reservations={})


class BoardTest(unittest.TestCase):
    def setUp(self):
        self.board = m.transition(empty_board(), "a", [
            act("open", role="worker", task="Example"),
            act("start", scope="Pilot"),
            act("claim", paths=["one.py"]),
            act("lock", resource="TEST")])
        self.board = m.transition(self.board, "b", [act("open", role="worker", task="Other")])

    def test_schema(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            m.loads('{"units":{"WU-1":{},"WU-1":{}}}')
        for field, value in (("revision", True), ("next_unit", 1), ("schema_version", 2),
                             ("extra", 3), ("sessions", None)):
            with self.subTest(field=field), self.assertRaises(ValueError):
                m.validate({**self.board, field: value})
        for field, value in (("owner", "anonymous"), ("status", "DONE"),
                             ("evidence", None), ("evidence", "text"), ("commits", ["pending"])):
            board = deepcopy(self.board)
            board["units"]["WU-1"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                m.validate(board)
        del self.board["units"]["WU-1"]["evidence"]
        with self.assertRaisesRegex(ValueError, "evidence"):
            m.validate(self.board)

    def test_units(self):
        complete = act("unit", id="WU-1", status="complete", commits=["abc1234"],
                       evidence=["1/1 | vérifié"], blockers=[])
        for change in ({"commits": []}, {"evidence": []}, {"evidence": ["pending"]},
                       {"blockers": ["unknown"]}):
            with self.assertRaises(ValueError):
                m.transition(self.board, "a", [{**complete, **change}])
        with self.assertRaisesRegex(ValueError, "owner"):
            m.transition(self.board, "b", [complete])
        blocked = m.transition(self.board, "a", [{**complete, "status": "blocked",
                                                "blockers": ["needs source"]}])
        with self.assertRaisesRegex(ValueError, "transition"):
            m.transition(blocked, "a", [complete])
        new = m.transition(self.board, "a", [complete])
        self.assertIn("1/1 | vérifié", m.dump(new))
        self.assertEqual(new["sessions"], self.board["sessions"])
        self.assertEqual(new["units"]["WU-1"]["status"], "complete")
        self.assertEqual(self.board["units"]["WU-1"]["status"], "in_progress")
        self.assertEqual(m.loads(m.dump(new)), new)

    def test_claims_and_transfers(self):
        for op in [act("claim", paths=["one.py"]), act("claim", paths=["./one.py"]),
                   act("claim", paths=["/etc/file"]), act("release", paths=["one.py"]),
                   act("accept", id="other"), act("lock", resource="TEST"),
                   act("unlock", resource="TEST", outcome="unauthorized")]:
            with self.subTest(op=op), self.assertRaises(ValueError):
                m.transition(self.board, "b", [op])
        asked = m.transition(self.board, "a", [act("question", id="q", recipient="b",
                                                     evidence="which commit?")])
        answer = act("answer", id="q", evidence="abc1234")
        with self.assertRaises(ValueError):
            m.transition(asked, "a", [answer])
        self.assertFalse(m.transition(asked, "b", [answer])["handoffs"])
        offer = act("offer", id="handoff", paths=["one.py"], recipient="b", evidence="diff reviewed")
        board = m.transition(self.board, "a", [offer])
        board = m.transition(board, "b", [act("accept", id="handoff")])
        self.assertEqual(board["sessions"]["b"]["claims"], ["one.py"])
        self.assertEqual(board["sessions"]["a"]["claims"], [])

    def test_lock_age(self):
        now = datetime.now(timezone.utc)
        lock = self.board["locks"]["TEST"]
        for stamp in ("bad", (now + timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S %z")):
            lock["since"] = stamp
            with self.assertRaises(ValueError):
                m.validate(self.board, now)
        lock["since"] = self.board["sessions"]["a"]["started"]
        with self.assertWarnsRegex(UserWarning, "potentially stale"):
            m.validate(self.board, now + timedelta(hours=3))
        self.assertIn("TEST", self.board["locks"])

    def test_runtime_accounting(self):
        reserve = act("reserve", scenario="cell", evidence="authorized test fixture")
        with self.assertRaisesRegex(ValueError, "unknown budget"):
            m.transition(self.board, "a", [reserve])
        self.board["budgets"]["cell"] = dict(used=0, limit=1, source="fixture")
        with self.assertRaisesRegex(ValueError, "reservation"):
            m.transition(self.board, "a", [reserve])
        held = m.transition(self.board, "a", [act("lock", resource="RUNTIME"), reserve])
        cancel = act("cancel", scenario="cell", proof="never launched")
        unused = m.transition(held, "a", [cancel])
        self.assertEqual(unused["budgets"]["cell"]["used"], 0)
        started = m.transition(held, "a", [act("launch", scenario="cell")])
        with self.assertRaises(ValueError):
            m.transition(started, "a", [cancel])
        spent = m.transition(started, "a", [act("finish", scenario="cell", outcome="crashed")])
        with self.assertRaisesRegex(ValueError, "exhausted"):
            m.transition(spent, "a", [reserve])

    def test_close(self):
        with self.assertRaises(ValueError):
            m.transition(self.board, "a", [act("close", outcome="premature")])
        ended = m.transition(self.board, "b", [act("close", outcome="done")])
        with self.assertRaises(ValueError):
            m.transition(ended, "b", [act("note", text="closed")])
        resumed = m.transition(ended, "b", [act("resume", reason="correction")])
        self.assertIsNone(resumed["sessions"]["b"]["closed"])

    def test_interrupted_replace(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "board.json"
            path.write_text("previous")
            with patch.object(m.os, "replace", side_effect=OSError("interrupted")):
                with self.assertRaises(OSError):
                    m.replace_board(path, "next")
            self.assertEqual(path.read_text(), "previous")
            self.assertEqual(list(path.parent.iterdir()), [path])


class RepositoryTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "primary tree"
        self.root.mkdir()
        m.git(self.root, "init", "-q")
        for key, value in (("user.name", "MACP fixture"), ("user.email", "macp-fixture@users.noreply.github.com"),
                           ("commit.gpgsign", "false"), ("core.hooksPath", "/dev/null")):
            m.git(self.root, "config", key, value)
        path = self.root / m.BOARD
        path.parent.mkdir()
        path.write_text(m.dump(empty_board()))
        m.git(self.root, "add", "--", m.BOARD)
        m.git(self.root, "commit", "-qm", "fixture")
        self.actions = [act("open", role="worker", task="test"), act("lock", resource="TEST")]

    def test_linked_contention(self):
        linked = self.root.parent / "linked"
        m.git(self.root, "worktree", "add", "--detach", "-q", str(linked), "HEAD")
        self.assertEqual(m.primary(linked), self.root)
        diff = m.update(linked, 1, "dry", self.actions)
        self.assertIn("TEST", diff)
        self.assertEqual(m.snapshot(self.root), empty_board())
        (self.root / "unrelated").write_text("staged")
        m.git(self.root, "add", "--", "unrelated")

        def writer(actor):
            try:
                m.update(linked if actor == "a" else self.root, 1, actor, self.actions, True)
                return actor
            except ValueError as exc:
                self.assertIn("stale revision", str(exc))
                return None

        with ThreadPoolExecutor(max_workers=2) as pool:
            winners = list(filter(None, pool.map(writer, ["a", "b"])))
        self.assertEqual(len(winners), 1)
        board = m.snapshot(self.root)
        self.assertEqual(board["locks"]["TEST"]["owner"], winners[0])
        self.assertEqual(m.snapshot(linked), empty_board())
        self.assertEqual(m.git(self.root, "diff", "--cached", "--name-only"), "unrelated")
        with self.assertRaisesRegex(ValueError, "stale revision"):
            m.update(linked, 1, winners[0], [act("unlock", resource="TEST", outcome="late")], True)
        self.assertEqual(m.snapshot(self.root), board)

    def test_commit_failure_blocks_next_writer(self):
        real = m.git

        def fail(root, *args):
            if args[0] == "commit":
                raise OSError("simulated failure")
            return real(root, *args)

        with patch.object(m, "git", fail), self.assertRaises(OSError):
            m.update(self.root, 1, "a", self.actions, True)
        self.assertEqual(m.snapshot(self.root)["revision"], 2)
        with self.assertRaisesRegex(ValueError, "dirty board"):
            m.update(self.root, 2, "b", self.actions, True)
