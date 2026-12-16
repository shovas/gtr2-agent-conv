#!/usr/bin/env python3
"""Synchronize the project archive MANIFEST.json and README counts.

Recomputes SHA-256 and byte sizes for every file under the archive (excluding
MANIFEST.json itself), updates ``MANIFEST.json``, and updates the README
provenance counts (``N files on disk``, ``N entries`` and ``N bytes``) to match.
This is a maintenance helper for the sibling ``../gtr2-project-archive``; it
does not touch the git repository or game corpora.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

_COUNT_RE = re.compile(
    r"(?P<disk>\*\*[0-9,]+ files on disk\*\*)|"
    r"(?P<entries>lists \*\*[0-9,]+ entries\*\*,)|"
    r"(?P<bytes>\*\*[0-9,]+ bytes \(~[0-9.]+ MB\)\*\*)")


def sync_archive(archive_root: str | Path) -> dict:
    root = Path(archive_root)
    manifest_path = root / "MANIFEST.json"
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        manifest = {"archive": root.name, "files": [], "counts": {}}
    entries = {}
    for p in root.rglob("*"):
        if not p.is_file() or p.name == "MANIFEST.json":
            continue
        rel = p.relative_to(root).as_posix()
        data = p.read_bytes()
        entries[rel] = {"path": rel, "bytes": len(data),
                        "sha256": hashlib.sha256(data).hexdigest()}
    readme = root / "README.md"
    if readme.is_file():
        for _ in range(8):
            total = sum(e["bytes"] for e in entries.values())
            count = len(entries)
            text = readme.read_text(encoding="utf-8")

            def replace(match: re.Match) -> str:
                if match.group("disk"):
                    return f"**{count + 1:,} files on disk**"
                if match.group("entries"):
                    return f"lists **{count:,} entries**,"
                return f"**{total:,} bytes (~{total / 1_000_000:.2f} MB)**"

            new_text = _COUNT_RE.sub(replace, text)
            if new_text != text:
                readme.write_text(new_text, encoding="utf-8")
            data = readme.read_bytes()
            entries["README.md"] = {
                "path": "README.md", "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest()}
            if (new_text == text
                    and sum(e["bytes"] for e in entries.values()) == total):
                break
    manifest["files"] = [entries[k] for k in sorted(entries)]
    manifest["counts"] = {
        "files": len(manifest["files"]),
        "bytes": sum(e["bytes"] for e in manifest["files"]),
    }
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8")
    return {"archive": str(root), **manifest["counts"]}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archive", help="archive root containing MANIFEST.json/README.md")
    args = ap.parse_args(argv)
    result = sync_archive(args.archive)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
