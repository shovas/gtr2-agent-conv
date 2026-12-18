#!/usr/bin/env python3
"""Source-tree virtual filesystem for loose files, overlays and GSC EXE resources.

This module formalizes source file discovery so converters do not silently
depend on a particular ancestor layout or hardcoded game paths:
- loose source files are read lazily from a root directory;
- explicit in-memory overlays can supply missing files (for synthetic tests or
  caller-supplied extracted resources);
- GSC-family ``AXS.GS.0`` executable resources under ``GameData/Vehicles`` are
  decoded once per executable and exposed as case-insensitive virtual files
  mapped relative to the current vehicle source subtree.

No game data is copied into this repository; embedded payloads are held only
in memory/caller scratch for conversion.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, Mapping

import gsc_exe_tool

# Configuration resources that may be stored inside GSC-family game EXEs.
# Decoding is filtered by extension because vehicle conversion only needs
# configs, while key-schedule order must still account for every resource.
_EMBEDDED_CONFIG_SUFFIXES = frozenset({
    ".hdv", ".gen", ".sfx", ".pm", ".tbc", ".ini", ".txt", ".cam",
    ".rcd", ".veh", ".car", ".cas", ".aud", ".dmg", ".hed", ".sp",
})

_KNOWN_EMBEDDED_EXE_NAMES = ("ams.exe", "gsc.exe", "marcas.exe", "gsc2012.exe", "ftruck.exe")

# Cache decoded vehicle configs per executable path/mtime/size.
_EMBEDDED_CACHE: dict[tuple[str, int, int], "EmbeddedVehicleResources"] = {}
_EMBEDDED_SCENE_CACHE: dict[tuple[str, int, int], "EmbeddedTrackScenes"] = {}
_EMBEDDED_ARCHIVE_CACHE: dict[tuple[str, int, int, str],
                              tuple[Path, str, bytes] | None] = {}


@dataclass
class SourceEntry:
    """One source file available loosely or through an overlay."""

    rel: Path
    path: Path | None = None
    data: bytes | None = None
    provenance: str = ""

    def read(self) -> bytes:
        if self.data is not None:
            return self.data
        if self.path is None:
            raise FileNotFoundError(f"source entry has no payload: {self.rel}")
        return self.path.read_bytes()


@dataclass
class EmbeddedVehicleResources:
    exe: Path
    resources: dict[str, tuple[str, bytes]] = field(default_factory=dict)
    decode_failed: list[str] = field(default_factory=list)


@dataclass
class EmbeddedTrackScenes:
    """Decoded ``GameData/Locations/**/*.scn`` resources from one EXE."""
    exe: Path
    scenes: dict[str, tuple[str, bytes]] = field(default_factory=dict)
    decode_failed: list[str] = field(default_factory=list)

    def for_layout(self, location: str, layout: str
                   ) -> tuple[str, str, bytes] | None:
        """Return ``(display_name, password_key, data)`` for one layout scene.

        Resource paths are case-insensitive. Prefer the exact
        ``<layout>.scn`` name, then the non-``*FT.scn`` scene, then a
        deterministic sorted fallback.
        """
        prefix = (f"gamedata/locations/{location.lower()}/"
                  f"{layout.lower()}/")
        candidates = [(display, data)
                      for key, (display, data) in self.scenes.items()
                      if key.startswith(prefix)]
        if not candidates:
            return None
        exact = [c for c in candidates
                 if Path(c[0].replace("\\", "/")).name.lower()
                 == f"{layout.lower()}.scn"]
        if exact:
            display, data = exact[0]
            return display, display.lower(), data
        non_ft = [c for c in candidates
                  if not Path(c[0].replace("\\", "/")).name.lower()
                  .endswith("ft.scn")]
        pool = non_ft if non_ft else candidates
        display, data = sorted(pool, key=lambda c: c[0].lower())[0]
        return display, display.lower(), data


@dataclass
class SourceVFS:
    root: Path
    entries: dict[str, SourceEntry]
    embedded_exe: Path | None = None
    embedded_added: list[str] = field(default_factory=list)
    embedded_overridden: list[str] = field(default_factory=list)
    embedded_decode_failed: list[str] = field(default_factory=list)
    overlay_added: list[str] = field(default_factory=list)
    overlay_overridden: list[str] = field(default_factory=list)
    collisions: list[str] = field(default_factory=list)

    def files(self) -> list[SourceEntry]:
        return [self.entries[key] for key in sorted(self.entries)]

    def get(self, rel: str | Path) -> SourceEntry | None:
        key = Path(rel).as_posix().lower()
        return self.entries.get(key)

    def lookup(self, ref: str, from_rel: str | Path | None = None, *,
               allow_basename_fallback: bool = True
               ) -> tuple[SourceEntry | None, dict]:
        """Resolve a loose/overlay/embedded virtual reference deterministically.

        Precedence: exact relative path from ``from_rel``'s ancestors (nearest
        first), root-relative exact path, then basename fallback. Ambiguous
        basename matches are reported with candidate paths; deterministic
        tie-breaking prefers the candidate sharing more parent components with
        ``from_rel``, then lexical path order. All matching is case-insensitive.
        """
        import posixpath
        clean = str(ref).replace("\\", "/").strip().strip('"').split("//", 1)[0].strip()
        if not clean:
            return None, {"status": "missing", "ref": clean}
        base = (Path(str(from_rel).replace("\\", "/"))
                if from_rel is not None else None)
        candidates: list[tuple[str, str]] = []
        if base is not None:
            cur = base.parent
            while True:
                joined = posixpath.normpath((cur / clean).as_posix())
                candidates.append(("relative", joined.lower()))
                if cur.as_posix() in (".", "") or cur.parent == cur:
                    break
                cur = cur.parent
        root_rel = posixpath.normpath(clean)
        candidates.append(("root", root_rel.lower()))
        seen = set()
        for kind, key in candidates:
            if key in seen:
                continue
            seen.add(key)
            entry = self.entries.get(key)
            if entry is not None:
                return entry, {
                    "status": "relative" if kind == "relative" else "exact",
                    "path": entry.rel.as_posix(),
                    "provenance": entry.provenance,
                }
        if not allow_basename_fallback:
            return None, {"status": "missing", "ref": clean}
        name = clean.rsplit("/", 1)[-1].lower()
        matches = sorted(
            (entry for entry in self.entries.values()
             if entry.rel.name.lower() == name),
            key=lambda entry: entry.rel.as_posix().lower())
        if not matches:
            return None, {"status": "missing", "ref": clean}
        info = {"status": "basename" if len(matches) == 1 else "ambiguous",
                "candidate_count": len(matches),
                "candidates": [e.rel.as_posix() for e in matches[:10]]}
        if len(matches) == 1:
            entry = matches[0]
            info.update({"path": entry.rel.as_posix(),
                         "provenance": entry.provenance})
            return entry, info
        base_parts = set(base.parent.parts) if base is not None else set()
        matches.sort(key=lambda e: (
            -len(base_parts & set(e.rel.parent.parts)),
            e.rel.as_posix().lower()))
        chosen = matches[0]
        info["chosen"] = chosen.rel.as_posix()
        return chosen, info

    def provenance_summary(self) -> dict:
        return {
            "root": str(self.root),
            "embedded_exe": str(self.embedded_exe) if self.embedded_exe else None,
            "embedded_added": sorted(self.embedded_added),
            "embedded_overridden": sorted(self.embedded_overridden),
            "embedded_decode_failed_count": len(self.embedded_decode_failed),
            "embedded_decode_failed_sample": sorted(
                self.embedded_decode_failed)[:20],
            "overlay_added": sorted(self.overlay_added),
            "overlay_overridden": sorted(self.overlay_overridden),
            "collisions": sorted(self.collisions),
        }

    @classmethod
    def from_source(
        cls,
        source: str | Path,
        *,
        overlays: Mapping[str | Path, bytes] | None = None,
        embedded_exe: str | Path | None = None,
        auto_embedded: bool = True,
        prefer_embedded: bool = False,
        prefer_overlay: bool = False,
    ) -> "SourceVFS":
        root = Path(source)
        entries: dict[str, SourceEntry] = {}
        vfs_collisions: list[str] = []
        if root.is_dir():
            for path in sorted(root.rglob("*")):
                if not path.is_file():
                    continue
                rel = path.relative_to(root)
                key = rel.as_posix().lower()
                if key in entries:
                    vfs_collision_note = (
                        f"{rel.as_posix()}: loose case collision "
                        f"{entries[key].provenance} vs loose:{path}")
                    vfs_collisions.append(vfs_collision_note)
                entries[key] = SourceEntry(
                    rel=rel, path=path, provenance=f"loose:{path}")
        vfs = cls(root=root, entries=entries, collisions=list(vfs_collisions))

        explicit_overlays = Path(overlays) if isinstance(overlays, (str, Path)) else overlays
        if explicit_overlays:
            for raw_rel, payload in explicit_overlays.items():
                rel = Path(str(raw_rel).replace("\\", "/"))
                key = rel.as_posix().lower()
                entry = SourceEntry(
                    rel=rel, data=bytes(payload),
                    provenance=f"overlay:{rel.as_posix()}")
                if key in entries:
                    vfs.overlay_overridden.append(rel.as_posix())
                    vfs.collisions.append(
                        f"{rel.as_posix()}: {entries[key].provenance} vs "
                        f"{entry.provenance} ("
                        f"{'overlay wins' if prefer_overlay else 'loose wins'})")
                    if not prefer_overlay:
                        continue
                else:
                    vfs.overlay_added.append(rel.as_posix())
                entries[key] = entry

        exe_path: Path | None = None
        if embedded_exe is not None:
            exe_path = Path(embedded_exe)
            if not exe_path.is_file():
                raise FileNotFoundError(f"embedded EXE not found: {exe_path}")
        elif auto_embedded:
            exe_path = find_embedded_exe(root)
        if exe_path is not None:
            vfs.embedded_exe = exe_path
            embedded = load_embedded_vehicle_resources(exe_path)
            vfs.embedded_decode_failed = list(embedded.decode_failed)
            source_rel = source_relative_under_vehicles(root)
            for virt, (display, data) in embedded.resources.items():
                local_rel = embedded_resource_relative(
                    display, source_rel, root.name)
                if local_rel is None:
                    continue
                rel = local_rel
                key = rel.as_posix().lower()
                provenance = f"embedded:{exe_path.name}:{display}"
                if key in entries:
                    vfs.embedded_overridden.append(rel.as_posix())
                    vfs.collisions.append(
                        f"{rel.as_posix()}: {entries[key].provenance} vs "
                        f"{provenance} ("
                        f"{'embedded wins' if prefer_embedded else 'loose wins'})")
                    if not prefer_embedded:
                        continue
                else:
                    vfs.embedded_added.append(rel.as_posix())
                entries[key] = SourceEntry(
                    rel=rel, data=data,
                    provenance=provenance)
        return vfs


def source_relative_under_vehicles(source: str | Path) -> Path | None:
    """Return a source path relative to its nearest ``Vehicles`` ancestor.

    Returns an empty Path when ``source`` itself is the Vehicles directory,
    or ``None`` when no Vehicles ancestor is present.
    """
    parts = Path(source).resolve().parts
    for i in range(len(parts) - 1, -1, -1):
        if parts[i].lower() == "vehicles":
            tail = parts[i + 1:]
            return Path(*tail) if tail else Path()
    return None


def embedded_resource_relative(
    resource_name: str,
    source_rel: Path | None,
    source_name: str = "",
) -> Path | None:
    """Map an embedded resource virtual path to a path relative to source."""
    norm = resource_name.replace("\\", "/")
    parts = [p for p in norm.split("/") if p]
    if not parts:
        return None
    low = [p.lower() for p in parts]
    # Find the last "vehicles" component for GameData/Gamedata layouts.
    idx = None
    for i in range(len(low) - 1, -1, -1):
        if low[i] == "vehicles":
            idx = i
            break
    if idx is None:
        return None
    tail = parts[idx + 1:]
    if not tail:
        return None
    if source_rel is not None:
        pref = list(source_rel.parts)
        if not pref:
            return Path(*tail)
        if len(tail) <= len(pref):
            return None
        if [p.lower() for p in tail[:len(pref)]] != [p.lower() for p in pref]:
            return None
        return Path(*tail[len(pref):])
    # Fallback for relocated/extracted car folders with no Vehicles ancestor:
    # accept a unique first component matching the source directory name.
    if source_name and tail and tail[0].lower() == source_name.lower() \
            and len(tail) > 1:
        return Path(*tail[1:])
    return None


def find_embedded_exe(source: str | Path) -> Path | None:
    """Find a known GSC-family game EXE for a source path under GameData."""
    src = Path(source).resolve()
    for parent in [src, *src.parents]:
        if parent.name.lower() != "gamedata":
            continue
        game_root = parent.parent
        for child in sorted(game_root.iterdir()):
            if not child.is_file():
                continue
            if child.name.lower() not in _KNOWN_EMBEDDED_EXE_NAMES:
                continue
            try:
                with child.open("rb") as fh:
                    if gsc_exe_tool.CONTAINER_MAGIC in fh.read():
                        return child
            except OSError:
                continue
        return None
    return None


def _looks_like_text_config(data: bytes) -> bool:
    """Cheap sanity gate for decoded vehicle configs (rejects ciphertext)."""
    sample = data[:4096]
    if len(sample) < 8 or b"\x00" in sample:
        return False
    printable = sum(1 for b in sample if 32 <= b < 127 or b in (9, 10, 13))
    if printable / len(sample) < 0.85:
        return False
    return b"=" in sample or b"[" in sample


def load_embedded_vehicle_resources(exe_path: str | Path) -> EmbeddedVehicleResources:
    """Decode and cache vehicle-config resources from one GSC-family EXE."""
    exe = Path(exe_path)
    st = exe.stat()
    key = (str(exe.resolve()), st.st_mtime_ns, st.st_size)
    cached = _EMBEDDED_CACHE.get(key)
    if cached is not None:
        return cached
    container = gsc_exe_tool.read_container(exe)

    def wanted(res: gsc_exe_tool.Resource) -> bool:
        norm = res.name.replace("\\", "/")
        if "/vehicles/" not in ("/" + norm.lower() + "/"):
            return False
        return Path(norm).suffix.lower() in _EMBEDDED_CONFIG_SUFFIXES

    result = EmbeddedVehicleResources(exe=exe)
    for res, data, ok in gsc_exe_tool.decode_resources(container, wanted):
        display = res.name.replace("\\", "/")
        if not ok or not _looks_like_text_config(data):
            result.decode_failed.append(display)
            continue
        result.resources[display.lower()] = (display, data)
    _EMBEDDED_CACHE[key] = result
    return result


def load_embedded_track_scenes(exe_path: str | Path) -> EmbeddedTrackScenes:
    """Decode and cache ``GameData/Locations/**/*.scn`` EXE resources.

    Verified on StockCarExtreme/GSC.exe (70 scenes) and Automobilista/AMS.exe
    (171 scenes, including FT variants); layout folders missing a loose `.scn`
    use these embedded scenes rather than a synthesized empty TRK.
    """
    exe = Path(exe_path)
    st = exe.stat()
    key = (str(exe.resolve()), st.st_mtime_ns, st.st_size)
    cached = _EMBEDDED_SCENE_CACHE.get(key)
    if cached is not None:
        return cached
    container = gsc_exe_tool.read_container(exe)

    def wanted(res: gsc_exe_tool.Resource) -> bool:
        norm = res.name.replace("\\", "/").lower()
        return norm.endswith(".scn") and "/locations/" in ("/" + norm + "/")

    result = EmbeddedTrackScenes(exe=exe)
    for res, data, ok in gsc_exe_tool.decode_resources(container, wanted):
        display = res.name.replace("\\", "/")
        if not ok or not data.startswith(b"CUBEASF"):
            result.decode_failed.append(display)
            continue
        result.scenes[display.lower()] = (display, data)
    _EMBEDDED_SCENE_CACHE[key] = result
    return result


def embedded_location_archive_for_name(
        location: str | Path, name: str,
        exe_path: str | Path | None = None
) -> tuple[Path, str, bytes] | None:
    """Decode one EXE-embedded ``GameData/Locations/**`` archive by basename.

    Used for shared track archives absent from the loose tree (e.g. SCE
    ``ReizaCommon/AdPackStockcar.MAS`` lives inside GSC.exe). Returns
    ``(exe, display, decoded_bytes)`` or ``None`` when no matching resource
    exists; callers convert the payload to a target ``.gtr`` in scratch.
    """
    exe = (Path(exe_path) if exe_path is not None
           else find_embedded_exe(location))
    if exe is None:
        return None
    wanted_name = Path(name.replace("\\", "/")).name.lower()
    st = exe.stat()
    key = (str(exe.resolve()), st.st_mtime_ns, st.st_size, wanted_name)
    if key in _EMBEDDED_ARCHIVE_CACHE:
        return _EMBEDDED_ARCHIVE_CACHE[key]
    try:
        container = gsc_exe_tool.read_container(exe)
    except (OSError, ValueError):
        _EMBEDDED_ARCHIVE_CACHE[key] = None
        return None
    match = next(
        (res for res in container.resources
         if "/locations/" in ("/" + res.name.replace("\\", "/").lower())
         and Path(res.name.replace("\\", "/")).name.lower() == wanted_name),
        None)
    result = None
    if match is not None:
        for res, data, ok in gsc_exe_tool.decode_resources(
                container, predicate=lambda r: r is match):
            if ok and data:
                result = (exe, res.name.replace("\\", "/"), data)
    _EMBEDDED_ARCHIVE_CACHE[key] = result
    return result


def embedded_track_scene_for_layout(
        location: str | Path, layout: str | Path,
        exe_path: str | Path | None = None
) -> tuple[Path, str, bytes] | None:
    """Find an EXE-embedded scene matching one source layout directory."""
    loc = Path(location).name
    lay = Path(layout).name
    exe = (Path(exe_path) if exe_path is not None
           else find_embedded_exe(location))
    if exe is None:
        return None
    try:
        scenes = load_embedded_track_scenes(exe)
    except (OSError, ValueError):
        return None
    found = scenes.for_layout(loc, lay)
    if found is None:
        return None
    display, _key, data = found
    return exe, display, data
