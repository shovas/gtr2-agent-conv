#!/usr/bin/env python3
"""Content-addressed asset index for ISIMotor/SimBin source corpora.

Indexes files by normalized basename across one or more read-only roots and
resolves references with explicit confidence levels. Hashes are computed lazily
and cached on disk (keyed by path, size and mtime) so repeated whole-tree
conversions do not rehash unchanged corpora.

Resolution statuses:
  ``local``     reference supplied in a file's own directory
  ``search``    found in a caller-supplied ordered search path
  ``unique``    found corpus-wide with exactly one distinct content hash
  ``ambiguous`` multiple distinct payloads share the basename
  ``missing``   no candidate found

This module never writes into the indexed roots.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Resolution:
    status: str
    ref: str
    path: Path | None = None
    data: bytes | None = None
    detail: str = ""
    member: str = ""


def basename_stem(ref: str) -> str:
    """Basename without extension, lowercased, for extension-insensitive lookup.

    SimBin material strings routinely name a ``.tga`` while the shipped texture
    is a ``.dds`` with the same stem (97.6% of 1,327 distinct ``.tga`` refs in
    the GTR2Steam corpus have a ``.dds`` archive member; only 1.5% have an
    exact ``.tga`` member). Matching by stem is therefore the correct model.
    """
    name = str(ref).replace("\\", "/").split("/")[-1].lower()
    return name.rsplit(".", 1)[0] if "." in name else name


class AssetIndex:
    """Basename index with lazy, cached content hashes."""

    def __init__(self, roots, cache: str | Path | None = None,
                 suffixes: tuple[str, ...] | None = None,
                 decrypt=None, archives: bool = False):
        self.roots = [Path(r) for r in roots]
        self.cache = Path(cache) if cache else None
        self.suffixes = tuple(s.lower() for s in suffixes) if suffixes else None
        self.decrypt = decrypt or (lambda data: data)
        self.by_name: dict[str, list[Path]] = {}
        self.archived_by_name: dict[str, list[tuple[Path, str]]] = {}
        self._archive_cache: dict[str, tuple[int, dict[str, bytes]]] = {}
        self._hashes: dict[str, list[int, int, str]] = {}
        self._load_cache()
        self._scan()
        if archives:
            self._scan_archives()

    # ------------------------------------------------------------------ setup
    def _load_cache(self) -> None:
        if self.cache and self.cache.is_file():
            try:
                self._hashes = json.loads(self.cache.read_text())
            except (OSError, ValueError):
                self._hashes = {}

    def save_cache(self) -> int:
        if not self.cache:
            return 0
        self.cache.parent.mkdir(parents=True, exist_ok=True)
        self.cache.write_text(json.dumps(self._hashes, sort_keys=True))
        return len(self._hashes)

    def _scan(self) -> None:
        for root in self.roots:
            if not root.is_dir():
                continue
            for dirpath, _dirnames, filenames in os.walk(root):
                for filename in filenames:
                    suffix = Path(filename).suffix.lower()
                    if self.suffixes and suffix not in self.suffixes:
                        continue
                    self.by_name.setdefault(filename.lower(), []).append(
                        Path(dirpath) / filename)

    def _scan_archives(self) -> None:
        import mas_tool
        for root in self.roots:
            if not root.is_dir():
                continue
            for path in root.rglob("*"):
                if not path.is_file() or path.suffix.lower() not in (
                        ".gtr", ".gtl", ".mas"):
                    continue
                try:
                    _mtype, entries = mas_tool.read_archive(path)
                except Exception:
                    continue
                self._archive_cache[str(path)] = (
                    int(path.stat().st_mtime_ns),
                    {e.name.lower(): e.data or b"" for e in entries})
                for entry in entries:
                    key = entry.name.lower()
                    if self.suffixes and Path(key).suffix not in self.suffixes:
                        continue
                    self.archived_by_name.setdefault(key, []).append(
                        (path, entry.name))

    def archived_payload(self, archive: Path, member: str) -> bytes:
        cached = self._archive_cache.get(str(archive))
        if cached is None:
            import mas_tool
            try:
                _mtype, entries = mas_tool.read_archive(archive)
            except Exception:
                return b""
            cached = (int(archive.stat().st_mtime_ns),
                      {e.name.lower(): e.data or b"" for e in entries})
            self._archive_cache[str(archive)] = cached
        return self.decrypt(cached[1].get(member.lower(), b""))

    def resolve_archived(self, ref: str) -> Resolution:
        """Resolve a basename against indexed archive members only."""
        key = str(ref).replace("\\", "/").split("/")[-1].lower()
        candidates = self.archived_by_name.get(key, [])
        if not candidates:
            return Resolution("missing", ref)
        by_digest = {}
        for archive, member in candidates:
            digest = hashlib.sha256(
                self.archived_payload(archive, member)).hexdigest()
            by_digest.setdefault(digest, (archive, member))
        if len(by_digest) != 1:
            return Resolution("ambiguous", ref, detail="distinct archived payloads: " +
                              ", ".join(h[:12] for h in sorted(by_digest)))
        archive, member = next(iter(by_digest.values()))
        return Resolution("unique", ref, archive,
                          self.archived_payload(archive, member),
                          f"archive member {member}", member=member)

    def resolve_archived_stem(self, ref: str,
                              suffixes: tuple[str, ...] | None = None
                              ) -> Resolution:
        """Extension-insensitive archive lookup; needs one distinct payload."""
        key = basename_stem(ref)
        allowed = (tuple(s.lower() for s in suffixes) if suffixes
                   else self.suffixes)
        candidates = [(archive, member)
                      for name, values in self.archived_by_name.items()
                      if basename_stem(name) == key and
                      (not allowed or Path(name).suffix.lower() in allowed)
                      for archive, member in values]
        by_digest = {}
        for archive, member in candidates:
            digest = hashlib.sha256(
                self.archived_payload(archive, member)).hexdigest()
            by_digest.setdefault(digest, (archive, member))
        if not by_digest:
            return Resolution("missing", ref)
        if len(by_digest) != 1:
            return Resolution("ambiguous", ref, detail="distinct archived stems: " +
                              ", ".join(h[:12] for h in sorted(by_digest)))
        archive, member = next(iter(by_digest.values()))
        return Resolution("unique-stem", ref, archive,
                          self.archived_payload(archive, member),
                          f"archive member {member} (extension-insensitive)",
                          member=member)

    def resolve_stem(self, ref: str, allow_corpus: bool = True,
                     suffixes: tuple[str, ...] | None = None) -> Resolution:
        """Extension-insensitive corpus lookup; needs one distinct payload."""
        if not allow_corpus:
            return Resolution("missing", ref)
        key = basename_stem(ref)
        allowed = (tuple(s.lower() for s in suffixes) if suffixes
                   else self.suffixes)
        candidates = [path for name, paths in self.by_name.items()
                      if basename_stem(name) == key and
                      (not allowed or Path(name).suffix.lower() in allowed)
                      for path in paths]
        by_digest = {}
        for path in candidates:
            by_digest.setdefault(self.digest(path), path)
        if not by_digest:
            return Resolution("missing", ref)
        if len(by_digest) != 1:
            return Resolution("ambiguous", ref, detail="distinct stem hashes: " +
                              ", ".join(h[:12] for h in sorted(by_digest)))
        path = next(iter(by_digest.values()))
        return Resolution("unique-stem", ref, path, self.payload(path),
                          "extension-insensitive")

    # --------------------------------------------------------------- hashing
    def digest(self, path: Path) -> str:
        key = str(path)
        try:
            stat = path.stat()
        except OSError:
            return ""
        stamp = [int(stat.st_size), int(stat.st_mtime_ns)]
        cached = self._hashes.get(key)
        if cached and cached[0] == stamp[0] and cached[1] == stamp[1]:
            return cached[2]
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        self._hashes[key] = [stamp[0], stamp[1], digest]
        return digest

    def payload(self, path: Path) -> bytes:
        """Decrypted bytes for a candidate, hashed in its stored form."""
        return self.decrypt(path.read_bytes())

    # ------------------------------------------------------------ resolution
    def resolve(self, ref: str, local_dir: Path | None = None,
                search_dirs: tuple[Path, ...] | None = None,
                allow_corpus: bool = True) -> Resolution:
        """Resolve ``ref`` (a basename) with explicit confidence."""
        key = str(ref).replace("\\", "/").split("/")[-1].lower()
        if not key:
            return Resolution("missing", ref)
        if local_dir is not None and local_dir.is_dir():
            direct = local_dir / ref
            if direct.is_file():
                return Resolution("local", ref, direct, self.payload(direct))
            lowered = [p for p in local_dir.iterdir()
                       if p.is_file() and p.name.lower() == key]
            if lowered:
                return Resolution("local", ref, lowered[0], self.payload(lowered[0]))
        for directory in search_dirs or ():
            direct = directory / ref
            if direct.is_file():
                return Resolution("search", ref, direct, self.payload(direct))
            for candidate in self.by_name.get(key, []):
                if candidate.parent == directory:
                    return Resolution("search", ref, candidate,
                                      self.payload(candidate))
        if not allow_corpus:
            return Resolution("missing", ref)
        candidates = self.by_name.get(key, [])
        if not candidates:
            return Resolution("missing", ref)
        by_digest = {}
        for path in candidates:
            by_digest.setdefault(self.digest(path), path)
        if len(by_digest) == 1:
            path = next(iter(by_digest.values()))
            return Resolution("unique", ref, path, self.payload(path))
        hashes = sorted(by_digest)
        return Resolution("ambiguous", ref, detail="distinct hashes: " +
                          ", ".join(h[:12] for h in hashes))

    def report(self) -> dict:
        return {"roots": [str(r) for r in self.roots],
                "files": sum(len(v) for v in self.by_name.values()),
                "duplicate_basenames": sum(1 for v in self.by_name.values()
                                           if len(v) > 1),
                "hashes_cached": len(self._hashes)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("roots", nargs="+", help="read-only corpus roots to index")
    ap.add_argument("--cache", help="JSON cache path for content hashes")
    ap.add_argument("--suffix", action="append", default=[],
                    help="only index this suffix (repeatable)")
    ap.add_argument("--query", help="resolve one basename and print status")
    args = ap.parse_args(argv)
    index = AssetIndex(args.roots, cache=args.cache,
                       suffixes=tuple(args.suffix) if args.suffix else None)
    if args.query:
        result = index.resolve(args.query)
        print(result.status, result.path or result.detail)
    else:
        print(json.dumps(index.report(), indent=2))
    if args.cache:
        index.save_cache()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
