"""Identify local designs without resolving the SDK or deserializing native grids."""

import os
import stat
from pathlib import Path

from .project import read


def _linked(path):
    try:
        info = path.lstat()
    except OSError:
        return True
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def title(path):
    if path.is_dir():
        from .blueprint import display_name, metadata

        try:
            name = display_name(metadata(path))
            if isinstance(name, str) and name.strip():
                return " ".join(name.split())[:256]
        except (ValueError, KeyError, TypeError, OSError, AttributeError):
            pass
        return path.name
    if path.name.lower() == "blueprint.json" and path.parent.name:
        return path.parent.name
    return path.stem


def _kind(path):
    try:
        data = read(path)
    except (OSError, ValueError, RecursionError):
        return None
    if not isinstance(data, dict):
        return None
    if (
        data.get("format") == "gridforge-blueprint-1"
        and isinstance(data.get("grids"), list)
        and data["grids"]
    ):
        return "import"
    if (
        path.name.lower() == "grid.json"
        and isinstance(data.get("$Value"), dict)
        and "Entities" in data["$Value"]
    ):
        return "native"
    if not isinstance(data.get("name"), str) or data.get("schema", 1) not in (1, 2):
        return None
    roots = data.get("roots", [data])
    if not isinstance(roots, list) or not roots:
        return None
    for root in roots:
        if not isinstance(root, dict) or not isinstance(root.get("blocks"), list):
            return None
        blocks = root["blocks"]
        if not blocks or not isinstance(blocks[0], dict) or "kind" not in blocks[0]:
            return None
    return "plan"


def _scan(base):
    documents = []
    native = []
    for directory, children, files in os.walk(base):
        folder = Path(directory)
        children[:] = sorted(
            (
                name
                for name in children
                if not name.startswith(".")
                and name not in ("__pycache__", "node_modules")
                and not _linked(folder / name)
            ),
            key=str.casefold,
        )
        binary = "grid.json.vrb" in files and "snapshot.vrb" in files
        if binary and not any(
            _linked(folder / name) for name in ("grid.json.vrb", "snapshot.vrb")
        ):
            native.append(folder)
        for name in sorted(files, key=str.casefold):
            if name.startswith(".") or not name.lower().endswith(".json"):
                continue
            path = folder / name
            if _linked(path) or not path.is_file():
                continue
            kind = _kind(path)
            if kind == "native":
                native.append(folder)
            elif kind:
                documents.append(path)
                if kind == "import":
                    # The importer keeps a private copy of the exact same grid.
                    children[:] = [
                        child for child in children if child.lower() != "native"
                    ]
    # Prefer immediately viewable inputs before folders requiring the .NET bridge.
    return documents + native


def collect(sources):
    """Expand collections, preserving explicit input order and native folder semantics."""
    paths = {}
    folders = []
    for source in sources:
        path = Path(os.path.abspath(source))
        if path.is_dir() and not (
            (path / "grid.json.vrb").is_file()
            or (
                (path / "grid.json").is_file() and _kind(path / "grid.json") == "native"
            )
        ):
            folders.append(path)
            for item in _scan(path):
                paths[item] = None
        else:
            paths[path] = None
    if not paths:
        raise ValueError(
            "No GridForge plans or SE2 blueprints found in the selected folders"
        )
    return list(paths), folders
