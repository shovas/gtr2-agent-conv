#!/usr/bin/env python3
"""Read and update the primary MACP board. See docs/multi-agent-protocol.md §3."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import difflib
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import warnings

BOARD = "docs/agent-board.json"
INDEX = "docs/planner-guidance/README.md"
ROLES = ("planner", "reviewer", "worker", "verifier", "integrator", "specialist")
STATES = {
    "in_progress": ("in_progress", "blocked", "parked", "handed_off", "complete"),
    "blocked": ("in_progress",),
    "parked": ("in_progress",),
    "handed_off": ("in_progress",),
    "complete": ("in_progress",),
}
RESOURCES = ("TEST", "RUNTIME", "ARCHIVE")
# Required command fields. A batch is validated and committed as one revision.
ACTIONS = {
    "open": "role task",
    "resume": "reason",
    "claim": "paths",
    "release": "paths",
    "start": "scope",
    "unit": "id status commits evidence blockers",
    "review": "id verdict evidence",
    "lock": "resource",
    "unlock": "resource outcome",
    "note": "text",
    "question": "id recipient evidence",
    "answer": "id evidence",
    "offer": "id recipient paths evidence",
    "accept": "id",
    "withdraw": "id reason",
    "decline": "id reason",
    "reserve": "scenario evidence",
    "launch": "scenario",
    "finish": "scenario outcome",
    "cancel": "scenario proof",
    "close": "outcome",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, f"duplicate key: {key}")
        obj[key] = value
    return obj


def loads(text):
    return json.loads(text, object_pairs_hook=unique)


def dump(board):
    return json.dumps(board, indent=2, sort_keys=True, ensure_ascii=False,
                      allow_nan=False) + "\n"


def fields(obj, names, where):
    require(isinstance(obj, dict), f"{where}: expected object")
    delta = set(names.split()) ^ set(obj)
    require(not delta, f"{where}: missing or unknown fields {sorted(delta)}")


def string(value):
    return isinstance(value, str) and bool(value.strip())


def strings(values):
    return isinstance(values, list) and all(map(string, values))


def timestamp(value):
    require(string(value), "expected timestamp with UTC offset")
    return datetime.strptime(value, "%Y-%m-%d %H:%M:%S %z")


def identifier(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", value)


def active_guidance(index):
    rows = re.findall(r"^\| (G\d+) \| \*\*([A-Z]+)\*\* \|", index, re.M)
    require(len(rows) == len(re.findall(r"^\| G", index, re.M)), "malformed guidance row")
    require(rows and len(dict(rows)) == len(rows), "missing or duplicate guidance rows")
    require(all(status in {"ACTIVE", "CONSUMED", "WITHDRAWN", "SUPERSEDED"}
                for _, status in rows), "unknown guidance status")
    return [gid for gid, status in rows if status == "ACTIVE"]


def has_result(evidence, previous=()):
    seen = {text.strip().casefold() for text in previous}
    return any(text.strip().casefold() not in seen | {"pending", "tbd", "none"}
               for text in evidence)


def validate(board, now=None):
    now = now or datetime.now(timezone.utc)
    tables = "sessions units locks handoffs budgets reservations"
    fields(board, "schema_version revision next_unit " + tables, "board")
    for name in ("schema_version", "revision", "next_unit"):
        require(type(board[name]) is int and board[name] >= 1, f"invalid {name}")
    require(board["schema_version"] in (2, 3), "unsupported schema_version")
    for name in tables.split():
        require(isinstance(board[name], dict) and all(map(identifier, board[name])),
                f"{name}: expected object with valid IDs")
    sessions = board["sessions"]

    def owner(record, live=True):
        key = record["owner"]
        require(identifier(key) and key in sessions, f"unknown owner: {key}")
        session = sessions[key]
        require(not live or session["closed"] is None, f"inactive owner: {key}")
        return session

    claims = {}
    for key, session in sessions.items():
        fields(session, "role task started closed claims notes", key)
        require(session["role"] in ROLES and string(session["task"]), f"{key}: role/task")
        start = timestamp(session["started"])
        require(start <= now, f"{key}: future start")
        require(strings(session["claims"]) and strings(session["notes"]), f"{key}: claims/notes")
        if session["closed"] is not None:
            require(start <= timestamp(session["closed"]) <= now and not session["claims"],
                    f"{key}: invalid close or unreleased files")
        for path in session["claims"]:
            require(not path.startswith("/") and "\\" not in path and
                    not any(x in ("", ".", "..") for x in path.split("/")) and
                    not any(c in path for c in "*?[]") and path != BOARD,
                    f"use explicit relative paths: {path}")
            require(path not in claims, f"{path} already claimed by {claims.get(path)}")
            if path.startswith("docs/planner-guidance/"):
                require(session["role"] in ("planner", "reviewer"),
                        f"{path}: Planner ownership required")
            claims[path] = key

    for uid, unit in board["units"].items():
        base_fields = "owner scope status commits evidence blockers verification review"
        fields(unit, base_fields + (" cycles" if board["schema_version"] == 3 else ""), uid)
        require(board["schema_version"] == 3 or "cycles" not in unit,
                f"{uid}: cycles require schema 3")
        require(re.fullmatch(r"WU-[1-9]\d*", uid) and int(uid[3:]) < board["next_unit"],
                f"{uid}: invalid unit number")
        state = unit["status"]
        require(string(state) and state in STATES and string(unit["scope"]), f"{uid}: status/scope")
        require(owner(unit, state == "in_progress")["role"] == "worker", f"{uid}: Worker required")
        for field in ("commits", "evidence", "blockers"):
            require(strings(unit[field]), f"{uid}: invalid {field}")
        require(all(re.fullmatch("[0-9a-f]{7,40}", c) for c in unit["commits"]),
                f"{uid}: expected commit hashes")
        require((state == "blocked") == bool(unit["blockers"]), f"{uid}: inconsistent blockers")
        verification = unit["verification"]
        cycles = unit.get("cycles", [])
        require(isinstance(cycles, list), f"{uid}: cycles must be an array")
        for index, cycle in enumerate(cycles):
            fields(cycle, "verification review", f"{uid}.cycles[{index}]")
            archived = cycle["verification"]
            fields(archived, "commit board_revision at result evidence",
                   f"{uid}.cycles[{index}].verification")
            require(re.fullmatch("[0-9a-f]{7,40}", archived["commit"])
                    and archived["commit"] in unit["commits"]
                    and type(archived["board_revision"]) is int
                    and 1 <= archived["board_revision"] <= board["revision"]
                    and string(archived["result"]) and string(archived["evidence"]),
                    f"{uid}: invalid archived verification")
            timestamp(archived["at"])
            archived_review = cycle["review"]
            if archived_review is not None:
                fields(archived_review, "commit board_revision verdict at evidence",
                       f"{uid}.cycles[{index}].review")
                require(archived_review["commit"] == archived["commit"]
                        and type(archived_review["board_revision"]) is int
                        and 1 <= archived_review["board_revision"] <= board["revision"]
                        and archived_review["verdict"] in ("accepted", "changes_requested", "rejected")
                        and string(archived_review["evidence"]),
                        f"{uid}: invalid archived review")
                timestamp(archived_review["at"])
        if state == "complete":
            verification_fields = "commit at result evidence"
            if board["schema_version"] == 3:
                verification_fields += " board_revision"
            fields(verification, verification_fields, uid + ".verification")
            require(verification["commit"] in unit["commits"]
                    and re.fullmatch("[0-9a-f]{7,40}", verification["commit"])
                    and (board["schema_version"] == 2 or
                         (type(verification["board_revision"]) is int
                          and 1 <= verification["board_revision"] <= board["revision"]))
                    and string(verification["result"])
                    and has_result(unit["evidence"]),
                    f"{uid}: completion needs revision-bound verification")
            timestamp(verification["at"])
        else:
            require(verification is None, f"{uid}: unfinished unit has verification")
        review = unit["review"]
        if review is not None:
            review_fields = "commit verdict at evidence"
            if board["schema_version"] == 3:
                review_fields += " board_revision"
            fields(review, review_fields, uid + ".review")
            require(state == "complete" and review["commit"] == verification["commit"]
                    and (board["schema_version"] == 2 or
                         (type(review["board_revision"]) is int
                          and 1 <= review["board_revision"] <= board["revision"]))
                    and review["verdict"] in ("accepted", "changes_requested", "rejected")
                    and string(review["evidence"]),
                    f"{uid}: invalid review record")
            timestamp(review["at"])

    require(not {"TEST", "RUNTIME"}.issubset(board["locks"]),
            "TEST and RUNTIME are mutually exclusive")
    for resource, lock in board["locks"].items():
        fields(lock, "owner since", resource)
        start = timestamp(lock["since"])
        require(resource in RESOURCES and timestamp(owner(lock)["started"]) <= start <= now,
                f"{resource}: invalid lock or timestamp")
        if now - start > timedelta(hours=2):
            warnings.warn(f"Inspect potentially stale {resource} lock held by {lock['owner']}")
    offered = set()
    for key, handoff in board["handoffs"].items():
        fields(handoff, "owner recipient paths evidence", key)
        session = owner(handoff, False)
        require(identifier(handoff["recipient"]) and string(handoff["evidence"]) and
                strings(handoff["paths"]) and set(handoff["paths"]) <= set(session["claims"]),
                f"{key}: invalid handoff")
        for path in handoff["paths"]:
            require(path not in offered, f"{path}: overlapping transfer offers")
            offered.add(path)
    for scenario, budget in board["budgets"].items():
        fields(budget, "limit used source", scenario)
        require(all(type(budget[k]) is int for k in ("limit", "used")) and
                0 <= budget["used"] <= budget["limit"] and string(budget["source"]),
                f"{scenario}: invalid budget")
    require(len(board["reservations"]) <= 1, "only one runtime reservation")
    for scenario, reservation in board["reservations"].items():
        fields(reservation, "owner ordinal launched evidence", scenario)
        owner(reservation)
        budget = board["budgets"].get(scenario)
        launched = reservation["launched"]
        require(budget and board["locks"].get("RUNTIME", {}).get("owner") == reservation["owner"]
                and type(launched) is bool and string(reservation["evidence"])
                and type(reservation["ordinal"]) is int
                and 1 <= reservation["ordinal"] == budget["used"] + (not launched) <= budget["limit"],
                f"{scenario}: invalid reservation")


def transition(before, actor, operations, now=None):
    """Return a new snapshot. Never mutate the caller's copy on failure."""
    now = now or datetime.now(timezone.utc)
    stamp = now.strftime("%Y-%m-%d %H:%M:%S %z")
    validate(before, now)
    require(before["schema_version"] == 3, "migrate schema 2 board before updates")
    require(identifier(actor), "invalid actor ID")
    require(isinstance(operations, list) and operations, "expected nonempty action array")
    result = deepcopy(before)
    result["revision"] += 1
    sessions, units = result["sessions"], result["units"]
    locks, offers = result["locks"], result["handoffs"]
    reservations = result["reservations"]
    runtime_action = None
    for args in operations:
        op = args.get("op") if isinstance(args, dict) else None
        require(string(op) and op in ACTIONS, f"unknown action: {op}")
        fields(args, "op " + ACTIONS[op], op)
        if op == "open":
            require(actor not in sessions, "session ID already used")
            sessions[actor] = dict(role=args["role"], task=args["task"], started=stamp,
                                   closed=None, claims=[], notes=[])
        session = sessions.get(actor)
        if op == "resume":
            require(session and session["closed"] is not None and string(args["reason"]),
                    "closed owner session and reason required")
            session["notes"].append(f"Resumed {stamp} after {session['closed']}: {args['reason']}")
            session["closed"] = None
        require(session and session["closed"] is None, "open a new session first")
        claims, notes = session["claims"], session["notes"]
        key = args.get("id")
        if "id" in args:
            require(identifier(key), "invalid record ID")
        if "paths" in args:
            require(strings(args["paths"]) and args["paths"], "expected paths")
        if op == "claim":
            claims.extend(args["paths"])
        elif op == "release":
            for path in args["paths"]:
                claims.remove(path)
        elif op == "start":
            uid = f"WU-{result['next_unit']}"
            result["next_unit"] += 1
            units[uid] = dict(owner=actor, scope=args["scope"], status="in_progress",
                              commits=[], evidence=[], blockers=[], verification=None, review=None,
                              cycles=[])
        elif op == "unit":
            unit = units.get(key)
            require(unit and unit["owner"] == actor, f"{key}: only owner may update")
            require(args["status"] in STATES[unit["status"]], f"{key}: invalid transition")
            for name in ("commits", "evidence"):
                require(strings(args[name]), f"{key}: expected {name} list")
            if args["status"] == "complete":
                require(args["commits"] and args["evidence"] and
                        has_result(args["evidence"][-1:], unit["evidence"]),
                        f"{key}: supply a verified commit and fresh evidence on completion")
            unit["commits"].extend(args["commits"])
            unit["commits"] = list(dict.fromkeys(unit["commits"]))
            unit["evidence"].extend(args["evidence"])
            if args["status"] == "in_progress" and unit["verification"] is not None:
                unit["cycles"].append(dict(verification=unit["verification"],
                                           review=unit["review"]))
                notes.append(f"{stamp} reopened {key}; archived verification/review cycle {len(unit['cycles'])}")
                unit["verification"] = None
                unit["review"] = None
            if args["status"] == "complete":
                unit["verification"] = dict(commit=args["commits"][-1],
                                            board_revision=result["revision"], at=stamp,
                                            result=args["evidence"][-1],
                                            evidence=args["evidence"][-1])
            unit.update(status=args["status"], blockers=args["blockers"])
        elif op == "review":
            unit = units.get(key)
            require(unit and unit["status"] == "complete", f"{key}: completed unit required")
            require(unit["review"] is None, f"{key}: already reviewed")
            require(actor != unit["owner"] and sessions[actor]["role"] in ("planner", "reviewer"),
                    "independent Planner/Reviewer required")
            unit["review"] = dict(commit=unit["verification"]["commit"],
                                  board_revision=result["revision"],
                                  verdict=args["verdict"], at=stamp,
                                  evidence=args["evidence"])
        elif op in ("lock", "unlock"):
            resource = args["resource"]
            require(resource in RESOURCES, "unknown resource")
            if op == "lock":
                require(resource not in locks, f"{resource} already held")
                locks[resource] = dict(owner=actor, since=stamp)
            else:
                require(locks.get(resource, {}).get("owner") == actor, "only holder may release")
                del locks[resource]
                require(string(args["outcome"]), "missing lock outcome")
                notes.append(f"{stamp} released {resource}: {args['outcome']}")
        elif op == "note":
            notes.append(args["text"])
        elif op == "question":
            require(key not in offers, "duplicate handoff")
            offers[key] = dict(owner=actor, recipient=args["recipient"], paths=[],
                               evidence=args["evidence"])
        elif op == "answer":
            question = offers.get(key)
            require(question and actor == question["recipient"] and not question["paths"]
                    and string(args["evidence"]), "named recipient and evidence required")
            notes.append(f"Answered {key} from {question['owner']}: {args['evidence']}")
            del offers[key]
        elif op == "offer":
            require(key not in offers and args["recipient"] != actor, "invalid offer")
            offers[key] = dict(owner=actor, recipient=args["recipient"],
                               paths=args["paths"], evidence=args["evidence"])
        elif op in ("withdraw", "decline"):
            offer = offers.get(key)
            party = "owner" if op == "withdraw" else "recipient"
            require(offer and offer["paths"] and actor == offer[party] and string(args["reason"]),
                    f"{op} requires the offer {party} and a reason")
            notes.append(f"{stamp} {op} {key} ({offer['owner']} to {offer['recipient']}, "
                         f"{', '.join(offer['paths'])}): {args['reason']}")
            del offers[key]
        elif op == "accept":
            offer = offers.get(key)
            require(offer and actor == offer["recipient"] and offer["paths"],
                    "explicit file transfer to this session required")
            for path in offer["paths"]:
                sessions[offer["owner"]]["claims"].remove(path)
                claims.append(path)
            notes.append(f"Accepted {key} from {offer['owner']}: {offer['evidence']}")
            del offers[key]
        elif op in ("reserve", "launch", "cancel", "finish"):
            require(runtime_action is None,
                    f"commit {runtime_action} separately before {op}")
            runtime_action = op
            scenario = args["scenario"]
            require(identifier(scenario) and scenario in result["budgets"], "unknown budget")
            budget = result["budgets"][scenario]
            if op == "reserve":
                require(not reservations and budget["used"] < budget["limit"], "busy or exhausted")
                reservations[scenario] = dict(owner=actor, ordinal=budget["used"] + 1,
                                              launched=False, evidence=args["evidence"])
            else:
                res = reservations.get(scenario)
                require(res and res["owner"] == actor, "reservation owner required")
                if op == "launch":
                    require(not res["launched"], "attempt already charged")
                    budget["used"] += 1
                    res["launched"] = True
                else:
                    require(res["launched"] == (op == "finish"), "invalid attempt disposition")
                    reason = args["outcome" if op == "finish" else "proof"]
                    require(string(reason), "missing disposition evidence")
                    notes.append(f"{scenario} {res['ordinal']} {op}: {reason}")
                    del reservations[scenario]
        elif op == "close":
            notes.append(args["outcome"])
            session["closed"] = stamp
        validate(result, now)
    return result


def migrate_v2(board):
    """Upgrade the revision-bound review schema while preserving all records."""
    require(board.get("schema_version") == 2, "schema v2 board required")
    result = deepcopy(board)
    migration_revision = result["revision"] + 1
    for unit in result["units"].values():
        unit["cycles"] = []
        verification = unit["verification"]
        if verification is not None:
            verification["board_revision"] = migration_revision
        review = unit["review"]
        if review is not None:
            review["board_revision"] = migration_revision
    result["schema_version"] = 3
    result["revision"] += 1
    validate(result)
    return result


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def primary(root):
    worktrees = git(root, "worktree", "list", "--porcelain", "-z")
    path = worktrees.split("\0", 1)[0]
    require(path.startswith("worktree "), "cannot identify primary worktree")
    return Path(path[len("worktree "):])


def replace_board(path, text):
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".macp-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def snapshot(root):
    path = root / BOARD
    require(path.is_file() and not path.is_symlink(), "missing or symlinked board")
    board = loads(path.read_text(encoding="utf-8"))
    validate(board)
    return board


def primary_head(root):
    require(git(root, "branch", "--show-current") == "master",
            "primary worktree must be attached to master")
    gitdir = Path(git(root, "rev-parse", "--absolute-git-dir"))
    for marker in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "REBASE_HEAD",
                   "rebase-merge", "rebase-apply", "sequencer", "BISECT_START"):
        require(not (gitdir / marker).exists(), f"unfinished Git operation: {marker}")
    require(not git(root, "ls-files", "--unmerged"), "unresolved index conflicts")
    require(not git(root, "status", "--porcelain", "--", BOARD),
            "dirty board: reconcile before continuing")
    return git(root, "rev-parse", "HEAD")


@contextmanager
def coordinated(root, *, write):
    root = primary(root)
    common = Path(git(root, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    with (common / "macp.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX if write else fcntl.LOCK_SH)
        head = primary_head(root)
        board = snapshot(root)
        require(board == loads(git(root, "show", head + ":" + BOARD)),
                "board differs from committed snapshot")
        yield root, head, board


def read_status(root):
    """Read the board and the guidance registry at a single primary commit."""
    with coordinated(root, write=False) as (root, head, board):
        active = active_guidance(git(root, "show", head + ":" + INDEX))
        require(primary_head(root) == head, "base changed: retry from fresh status")
        return {"head": head, "active_guidance": active, "board": board}



def summary(view, now=None):
    now = now or datetime.now(timezone.utc)
    board = view["board"]
    active = [dict(id=sid, role=s["role"], task=s["task"], started=s["started"],
                   units=[uid for uid, u in board["units"].items()
                          if u["owner"] == sid and u["status"] != "complete"])
              for sid, s in sorted(board["sessions"].items()) if s["closed"] is None]
    stale = [name for name, lock in board["locks"].items()
             if now - timestamp(lock["since"]) > timedelta(hours=2)]
    return {
        "head": view["head"],
        "revision": board["revision"],
        "active_agents": active,
        "available_resources": sorted(set(RESOURCES) - set(board["locks"])),
        "held_resources": board["locks"],
        "pending_reviews": sorted(uid for uid, u in board["units"].items()
                                  if u["status"] == "complete" and u["review"] is None),
        "open_units": sorted(uid for uid, u in board["units"].items()
                             if u["status"] != "complete"),
        "unresolved_handoffs": sorted(board["handoffs"]),
        "active_guidance": view["active_guidance"],
        "stale_locks": stale,
    }


def pending(view, now=None):
    board = view["board"]
    return {
        "head": view["head"],
        "revision": board["revision"],
        "reviews": [{"id": uid, **unit} for uid, unit in sorted(board["units"].items())
                    if unit["status"] == "complete" and unit["review"] is None],
        "units": [{"id": uid, **unit} for uid, unit in sorted(board["units"].items())
                  if unit["status"] != "complete"],
        "handoffs": [{"id": key, **value} for key, value in sorted(board["handoffs"].items())],
        "reservations": [{"scenario": key, **value}
                         for key, value in sorted(board["reservations"].items())],
        "stale_locks": summary(view, now)["stale_locks"],
    }


def doctor(view, now=None):
    board = view["board"]
    warnings_found = []
    for resource, lock in board["locks"].items():
        age = (now or datetime.now(timezone.utc)) - timestamp(lock["since"])
        if age > timedelta(hours=2):
            warnings_found.append(dict(kind="stale_lock", id=resource, owner=lock["owner"],
                                       since=lock["since"], seconds=int(age.total_seconds()),
                                       action="inspect process and activity; age alone never releases"))
    for key, handoff in board["handoffs"].items():
        owner_session = board["sessions"].get(handoff["owner"])
        recipient = handoff["recipient"]
        if owner_session is None or owner_session["closed"] is not None or recipient not in board["sessions"]:
            warnings_found.append(dict(kind="unavailable_handoff_party", id=key,
                                       owner=handoff["owner"], recipient=recipient,
                                       action="ask user to identify parties; never reassign automatically"))
        warnings_found.append(dict(kind="open_handoff", id=key, owner=handoff["owner"],
                                   recipient=handoff["recipient"],
                                   action="ask named parties; never reassign automatically"))
    for sid, session in board["sessions"].items():
        if session["closed"] is None and not any(u["owner"] == sid and u["status"] != "complete"
                                                  for u in board["units"].values()):
            warnings_found.append(dict(kind="session_without_open_unit", id=sid,
                                       action="status alone cannot establish abandonment"))
    return {"head": view["head"], "revision": board["revision"],
            "healthy": not warnings_found, "warnings": warnings_found}


def update(root, revision, actor, operations, apply=False):
    """Run from any linked worktree. A failed commit leaves evidence for recovery."""
    with coordinated(root, write=True) as (root, head, before):
        require(before["revision"] == revision, "stale revision: reread status")
        after = transition(before, actor, operations)
        text = dump(after)
        diff = "".join(difflib.unified_diff(dump(before).splitlines(True),
                                           text.splitlines(True), BOARD, BOARD))
        for action in operations:
            if action["op"] == "unit":
                for commit in action["commits"]:
                    git(root, "rev-parse", "--verify", commit + "^{commit}")
        if apply:
            require(primary_head(root) == head, "base changed: retry from fresh status")
            replace_board(root / BOARD, text)
            role = after["sessions"][actor]["role"]
            summary = ", ".join(action["op"] for action in operations)
            git(root, "commit", "--only", "-m", f"[{role}] MACP {actor}: {summary}", "--", BOARD)
            require(not git(root, "status", "--porcelain", "--", BOARD),
                    "board dirty after commit: inspect before continuing")
        return diff


def migrate_schema2(root):
    """Migrate the committed board and commit only that file under its lock."""
    root = primary(root)
    common = Path(git(root, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    with (common / "macp.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        head = primary_head(root)
        before = loads((root / BOARD).read_text(encoding="utf-8"))
        require(before == loads(git(root, "show", head + ":" + BOARD)),
                "board differs from committed snapshot")
        after = migrate_v2(before)
        replace_board(root / BOARD, dump(after))
        git(root, "commit", "--only", "-m", "[worker] Migrate MACP review history schema",
            "--", BOARD)
        require(not git(root, "status", "--porcelain", "--", BOARD),
                "board dirty after migration commit: inspect before continuing")
        return after["revision"]


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog="Action fields (plus op):\n" +
        "\n".join(f"  {name}: {keys}" for name, keys in ACTIONS.items()),
        formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status")
    commands.add_parser("summary")
    commands.add_parser("pending")
    commands.add_parser("doctor")
    commands.add_parser("validate")
    commands.add_parser("migrate-schema2", help="migrate the primary committed board to schema 3")
    change = commands.add_parser("update", help="preview by default, --apply writes and commits")
    change.add_argument("actor")
    change.add_argument("revision", type=int)
    change.add_argument("actions", help="JSON array of operations")
    change.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        root = Path(__file__).resolve().parent
        if args.command == "migrate-schema2":
            print(f"Migrated MACP board to revision {migrate_schema2(root)}")
            return
        if args.command == "update":
            print(update(root, args.revision, args.actor, loads(args.actions), args.apply), end="")
        else:
            view = read_status(root)
            if args.command == "status":
                output = view
            elif args.command == "summary":
                output = summary(view)
            elif args.command == "pending":
                output = pending(view)
            elif args.command == "doctor":
                output = doctor(view)
            else:
                print(f"Valid primary board revision {view['board']['revision']}, "
                      f"active guidance {view['active_guidance']}")
                return
            print(dump(output), end="")
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
