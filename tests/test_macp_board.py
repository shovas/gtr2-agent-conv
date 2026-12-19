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
    return dict(schema_version=3, revision=1, next_unit=1, sessions={}, units={},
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
        for field, value in (("revision", True), ("next_unit", 1), ("schema_version", 1),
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
        complete = dict(complete, evidence=["1/1 | fresh verified result"])
        new = m.transition(self.board, "a", [complete])
        self.assertIn("1/1 | fresh verified result", m.dump(new))
        self.assertEqual(new["sessions"], self.board["sessions"])
        self.assertEqual(new["units"]["WU-1"]["status"], "complete")
        self.assertEqual(new["units"]["WU-1"]["verification"]["commit"], "abc1234")
        self.assertIsNone(new["units"]["WU-1"]["review"])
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

    def test_completion_needs_new_evidence(self):
        checkpoint = act("unit", id="WU-1", status="in_progress", commits=["abc1234"],
                         evidence=["quick planned"], blockers=[])
        complete = dict(checkpoint, status="complete", evidence=["quick passed at first check"])
        progress = m.transition(self.board, "a", [checkpoint])
        with self.assertRaisesRegex(ValueError, "fresh evidence"):
            m.transition(progress, "a", [dict(complete, evidence=[])])
        done = m.transition(progress, "a", [complete])
        reopened = m.transition(done, "a", [dict(checkpoint, commits=[], evidence=[])])
        for args in [complete, dict(complete, commits=[], evidence=["new measurement"]),
                     dict(complete, evidence=[" PENDING "])]:
            with self.assertRaisesRegex(ValueError, "fresh evidence"):
                m.transition(reopened, "a", [args])
        verified = m.transition(reopened, "a", [dict(complete, evidence=["second check passed"])])
        self.assertEqual(verified["units"]["WU-1"]["evidence"],
                         ["quick planned", "quick passed at first check", "second check passed"])

    def test_exclusive_resources(self):
        runtime = act("lock", resource="RUNTIME")
        for actor in ("a", "b"):
            with self.assertRaisesRegex(ValueError, "mutually exclusive"):
                m.transition(self.board, actor, [runtime])
        held = m.transition(self.board, "a", [act("unlock", resource="TEST", outcome="done"),
                                                runtime])
        with self.assertRaisesRegex(ValueError, "mutually exclusive"):
            m.transition(held, "b", [act("lock", resource="TEST")])
        m.transition(held, "b", [act("lock", resource="ARCHIVE")])
        held["locks"]["TEST"] = self.board["locks"]["TEST"]
        with self.assertRaisesRegex(ValueError, "mutually exclusive"):
            m.validate(held)

    def test_transfer_recovery(self):
        offer = act("offer", id="first", recipient="b", paths=["one.py"], evidence="checkpoint")
        pending = m.transition(self.board, "a", [offer])
        with self.assertRaisesRegex(ValueError, "overlapping"):
            m.transition(pending, "a", [dict(offer, id="other", recipient="c")])
        for op, owner, wrong in [("decline", "b", "a"), ("withdraw", "a", "b")]:
            disposition = act(op, id="first", reason="reassigned")
            with self.assertRaises(ValueError):
                m.transition(pending, wrong, [disposition])
            freed = m.transition(pending, owner, [disposition])
            self.assertFalse(freed["handoffs"])
            self.assertIn("reassigned", freed["sessions"][owner]["notes"][-1])
            self.assertEqual(freed["sessions"]["a"]["claims"], ["one.py"])
            m.transition(freed, "a", [act("release", paths=["one.py"])])

    def test_planner_paths(self):
        claim = act("claim", paths=[m.INDEX])
        with self.assertRaisesRegex(ValueError, "Planner"):
            m.transition(self.board, "a", [claim])
        offer = act("offer", id="x", recipient="b", paths=[m.INDEX], evidence="fixture")
        pending = m.transition(self.board, "p", [
            act("open", role="planner", task="guidance"), claim, offer])
        with self.assertRaisesRegex(ValueError, "Planner"):
            m.transition(pending, "b", [act("accept", id="x")])
        self.assertEqual(pending["sessions"]["p"]["claims"], [m.INDEX])

    def test_review_tracks_revision_and_reopen_invalidates(self):
        reviewer = m.transition(self.board, "reviewer-c", [act("open", role="reviewer", task="Review")])
        complete = act("unit", id="WU-1", status="complete", commits=["abc1234"],
                       evidence=["quick verification passed"], blockers=[])
        complete_board = m.transition(reviewer, "a", [complete])
        self.assertEqual(m.pending({"head":"abc1234","active_guidance":[],"board":complete_board})["reviews"][0]["id"], "WU-1")
        review = act("review", id="WU-1", verdict="accepted", evidence="inspected diff and repro")
        with self.assertRaisesRegex(ValueError, "independent"):
            m.transition(complete_board, "a", [review])
        reviewed = m.transition(complete_board, "reviewer-c", [review])
        self.assertEqual(reviewed["units"]["WU-1"]["review"]["commit"], "abc1234")
        self.assertEqual(reviewed["units"]["WU-1"]["review"]["board_revision"],
                         reviewed["revision"])
        self.assertFalse(m.pending({"head":"abc1234","active_guidance":[],"board":reviewed})["reviews"])
        corrupted = deepcopy(reviewed)
        corrupted["units"]["WU-1"]["verification"]["commit"] = "def4567"
        with self.assertRaisesRegex(ValueError, "revision-bound verification"):
            m.validate(corrupted)
        reopened = m.transition(reviewed, "a", [act("unit", id="WU-1", status="in_progress",
                                                    commits=[], evidence=[], blockers=[])])
        self.assertIsNone(reopened["units"]["WU-1"]["verification"])
        self.assertIsNone(reopened["units"]["WU-1"]["review"])
        self.assertEqual(len(reopened["units"]["WU-1"]["cycles"]), 1)
        self.assertEqual(reopened["units"]["WU-1"]["cycles"][0]["review"]["verdict"],
                         "accepted")
        m.validate(reopened)

    def test_schema2_migration_preserves_current_records(self):
        completed = m.transition(self.board, "a", [act(
            "unit", id="WU-1", status="complete", commits=["abc1234"],
            evidence=["quick passed"], blockers=[])])
        legacy = deepcopy(completed)
        legacy["schema_version"] = 2
        legacy["units"]["WU-1"].pop("cycles")
        legacy["units"]["WU-1"]["verification"].pop("board_revision")
        m.validate(legacy)
        migrated = m.migrate_v2(legacy)
        self.assertEqual(migrated["schema_version"], 3)
        original_verification = deepcopy(legacy["units"]["WU-1"]["verification"])
        migrated_verification = deepcopy(migrated["units"]["WU-1"]["verification"])
        migrated_verification.pop("board_revision")
        self.assertEqual(migrated_verification, original_verification)
        self.assertEqual(migrated["units"]["WU-1"]["cycles"], [])
        self.assertEqual(migrated["revision"], legacy["revision"] + 1)
        self.assertEqual(migrated["units"]["WU-1"]["verification"]["board_revision"],
                         migrated["revision"])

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
        self.board = m.transition(self.board, "a", [act("unlock", resource="TEST", outcome="done")])
        self.board["budgets"]["cell"] = dict(used=0, limit=1, source="fixture")
        with self.assertRaisesRegex(ValueError, "reservation"):
            m.transition(self.board, "a", [reserve])
        held = m.transition(self.board, "a", [act("lock", resource="RUNTIME"), reserve])
        launch = act("launch", scenario="cell")
        cancel = act("cancel", scenario="cell", proof="never launched")
        with self.assertRaisesRegex(ValueError, "separately"):
            m.transition(self.board, "a", [act("lock", resource="RUNTIME"), reserve, launch])
        with self.assertRaisesRegex(ValueError, "separately"):
            m.transition(held, "a", [launch, act("finish", scenario="cell", outcome="done")])
        with self.assertRaisesRegex(ValueError, "separately"):
            m.transition(held, "a", [cancel, reserve])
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
        m.git(self.root, "init", "-q", "-b", "master")
        for key, value in (("user.name", "MACP fixture"), ("user.email", "macp-fixture@users.noreply.github.com"),
                           ("commit.gpgsign", "false"), ("core.hooksPath", "/dev/null")):
            m.git(self.root, "config", key, value)
        path = self.root / m.BOARD
        path.parent.mkdir()
        path.write_text(m.dump(empty_board()))
        index = self.root / m.INDEX
        index.parent.mkdir()
        index.write_text("| G001 | **ACTIVE** | fixture |\n")
        m.git(self.root, "add", "--", m.BOARD, m.INDEX)
        m.git(self.root, "commit", "-qm", "fixture")
        self.actions = [act("open", role="worker", task="test"), act("lock", resource="TEST")]

    def test_authoritative_branch(self):
        head = m.git(self.root, "rev-parse", "HEAD")
        for args in [("--detach",), ("-c", "other")]:
            m.git(self.root, "switch", "-q", *args)
            with self.assertRaisesRegex(ValueError, "master"):
                m.update(self.root, 1, "a", self.actions, True)
            with self.assertRaisesRegex(ValueError, "master"):
                m.read_status(self.root)
            self.assertEqual(m.git(self.root, "rev-parse", "HEAD"), head)
            self.assertEqual(m.snapshot(self.root), empty_board())
        m.git(self.root, "switch", "-q", "master")
        self.assertEqual(m.read_status(self.root)["head"], head)

    def test_unfinished_git_state(self):
        marker = self.root / ".git" / "MERGE_HEAD"
        marker.write_text(m.git(self.root, "rev-parse", "HEAD") + "\n")
        with self.assertRaisesRegex(ValueError, "MERGE_HEAD"):
            m.update(self.root, 1, "a", self.actions, True)
        self.assertEqual(m.snapshot(self.root), empty_board())

    def test_pinned_read(self):
        head = m.git(self.root, "rev-parse", "HEAD")
        (self.root / m.INDEX).write_text("| G002 | **ACTIVE** | draft |\n")
        with patch.object(m, "git", wraps=m.git) as calls:
            view = m.read_status(self.root)
        self.assertEqual(view["active_guidance"], ["G001"])
        for name in (m.BOARD, m.INDEX):
            calls.assert_any_call(self.root, "show", head + ":" + name)
        (self.root / m.BOARD).write_text("dirty")
        with self.assertRaisesRegex(ValueError, "dirty board"):
            m.read_status(self.root)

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
        self.assertEqual(m.read_status(linked)["board"], board)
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


class ViewsTest(BoardTest):
    def test_summary_pending_doctor(self):
        from datetime import datetime, timedelta
        now = datetime.now(timezone.utc)
        view = {"head": "abc1234", "active_guidance": ["G110"], "board": deepcopy(self.board)}
        view["board"]["handoffs"]["WU-33"] = dict(
            owner="a", recipient="b", paths=[], evidence="unresolved")
        view["board"]["locks"]["TEST"]["since"] = (
            now - timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S %z")
        view["board"]["sessions"]["a"]["closed"] = now.strftime("%Y-%m-%d %H:%M:%S %z")
        view["board"]["sessions"]["a"]["claims"] = []
        summary = m.summary(view, now)
        self.assertEqual(summary["open_units"], ["WU-1"])
        self.assertEqual(summary["unresolved_handoffs"], ["WU-33"])
        self.assertEqual(summary["stale_locks"], ["TEST"])
        self.assertEqual(summary["active_guidance"], ["G110"])
        pending = m.pending(view, now)
        self.assertEqual(pending["handoffs"][0]["id"], "WU-33")
        doctor = m.doctor(view, now)
        self.assertTrue(any(w["kind"] == "unavailable_handoff_party" for w in doctor["warnings"]))
        kinds = {warning["kind"] for warning in doctor["warnings"]}
        self.assertEqual(kinds, {"stale_lock", "open_handoff", "session_without_open_unit", "unavailable_handoff_party"})
        self.assertFalse(doctor["healthy"])
        self.assertIn("never releases", next(w["action"] for w in doctor["warnings"]
                                               if w["kind"] == "stale_lock"))

    def test_views_are_read_only(self):
        view = {"head": "abc1234", "active_guidance": [], "board": deepcopy(self.board)}
        before = deepcopy(view)
        m.summary(view)
        m.pending(view)
        m.doctor(view)
        self.assertEqual(view, before)
