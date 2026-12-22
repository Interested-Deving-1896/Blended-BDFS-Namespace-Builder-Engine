"""Deterministic, fail-closed namespace layer ordering and conflict detection."""
from __future__ import annotations

import posixpath
import re
from collections import defaultdict
from pathlib import PurePosixPath
from typing import Any


class LayerError(ValueError):
    """Raised for unsafe or malformed layer entries."""


def _validate_path(value: object) -> str:
    if not isinstance(value, str) or not value or "\\" in value:
        raise LayerError("path must be a non-empty POSIX relative path")
    path = PurePosixPath(value)
    if path.is_absolute() or any(part in {"", ".", ".."} for part in value.split("/")):
        raise LayerError(f"unsafe or non-canonical path: {value!r}")
    if re.match(r"^[A-Za-z]:", value):
        raise LayerError("drive-qualified paths are not portable namespace paths")
    return path.as_posix()


def resolve_layer_conflicts(
    entries: list[dict[str, Any]],
    resolutions: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Resolve identical objects and explicit higher-precedence path overrides.

    Conflicts are reported, never silently resolved. Structural file/parent
    collisions are always blockers. This is a metadata planner, not a tree writer.
    """
    resolutions = resolutions or {}
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    normalized: list[dict[str, Any]] = []
    for entry in entries:
        if not isinstance(entry, dict):
            raise LayerError("every layer entry must be an object")
        path = _validate_path(entry.get("path"))
        for field in ("source_id", "object_type", "digest"):
            if not isinstance(entry.get(field), str) or not entry[field]:
                raise LayerError(f"{field} must be a non-empty string")
        if entry["object_type"] == "symlink":
            target = entry.get("symlink_target")
            if not isinstance(target, str) or not target or chr(92) in target:
                raise LayerError("symlink entries require a non-empty POSIX symlink_target")
            if not target.startswith("/"):
                resolved_target = posixpath.normpath(posixpath.join(posixpath.dirname(path), target))
                if resolved_target == ".." or resolved_target.startswith("../"):
                    raise LayerError(f"symlink target escapes namespace root: {path!r}")
        precedence = entry.get("precedence", 0)
        if not isinstance(precedence, int) or isinstance(precedence, bool):
            raise LayerError("precedence must be an integer")
        item = dict(entry, path=path, precedence=precedence)
        normalized.append(item)
        grouped[path].append(item)

    selected: list[dict[str, Any]] = []
    conflicts: list[dict[str, Any]] = []
    for path in sorted(grouped):
        candidates = sorted(grouped[path], key=lambda item: (item["precedence"], item["source_id"], item["digest"]))
        signatures = {(item["object_type"], item["digest"]) for item in candidates}
        if len(signatures) == 1:
            selected.append({
                "path": path,
                "object_type": candidates[0]["object_type"],
                "digest": candidates[0]["digest"],
                "source_id": candidates[-1]["source_id"],
                "contributors": sorted({item["source_id"] for item in candidates}),
                "precedence": max(item["precedence"] for item in candidates),
                "resolution": "identical-content-coalesced",
                "symlink_target": candidates[0].get("symlink_target"),
            })
            continue
        winner_id = resolutions.get(path)
        if winner_id is None:
            conflicts.append({"path": path, "kind": "content-or-type-collision", "sources": [item["source_id"] for item in candidates]})
            continue
        winners = [item for item in candidates if item["source_id"] == winner_id]
        if len(winners) != 1:
            conflicts.append({"path": path, "kind": "invalid-resolution-winner", "sources": [item["source_id"] for item in candidates]})
            continue
        winner = winners[0]
        if any(winner["precedence"] <= item["precedence"] for item in candidates if item is not winner):
            conflicts.append({"path": path, "kind": "winner-not-strictly-higher-precedence", "sources": [item["source_id"] for item in candidates]})
            continue
        selected.append({
            "path": path,
            "object_type": winner["object_type"],
            "digest": winner["digest"],
            "source_id": winner_id,
            "contributors": [winner_id],
            "precedence": winner["precedence"],
            "resolution": "explicit-higher-precedence-override",
            "symlink_target": winner.get("symlink_target"),
        })

    by_path = {item["path"]: item for item in normalized}
    for path, item in sorted(by_path.items()):
        parts = PurePosixPath(path).parents
        for parent in parts:
            parent_name = parent.as_posix()
            if parent_name == ".":
                continue
            parent_item = by_path.get(parent_name)
            if parent_item and parent_item["object_type"] in {"file", "symlink"}:
                conflicts.append({"path": path, "kind": "structural-parent-collision", "parent": parent_name})
                break

    conflicts.sort(key=lambda item: (item["path"], item["kind"]))
    return {
        "ordered_sources": sorted({item["source_id"] for item in normalized}, key=lambda source_id: (
            min(item["precedence"] for item in normalized if item["source_id"] == source_id), source_id
        )),
        "selected": sorted(selected, key=lambda item: item["path"]),
        "conflicts": conflicts,
        "ready": not conflicts,
        "side_effects": False,
        "writes_performed": False,
    }
