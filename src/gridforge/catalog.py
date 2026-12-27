"""Join server definitions with inclusive bounds logged by the simulation probe."""

import hashlib
import json
import os
import re
from pathlib import Path
from uuid import UUID

DIRECTIONS = {"Forward", "Backward", "Right", "Left", "Up", "Down"}


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate catalogue key {key!r}")
        result[key] = value
    return result


def checked(data, *, modded=False):
    if not isinstance(data, dict) or not data:
        raise ValueError("Expected a non-empty catalogue object")
    for name, row in data.items():
        valid = re.fullmatch(r"[a-zA-Z0-9_]+ *", name)
        if modded and ":" in name:
            valid = re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*:[^:/\\\x00-\x1f]+", name)
        if not valid or not isinstance(row, dict):
            raise ValueError(f"Invalid block {name!r}")
        for key in ("min", "size"):
            v = row.get(key)
            if (
                not isinstance(v, list)
                or len(v) != 3
                or any(type(i) != int for i in v)
                or (key == "size" and min(v) < 1)
            ):
                raise ValueError(f"Invalid {key} for {name}")
        faces = row.get("faces")
        if not isinstance(faces, list) or any(
            not isinstance(f, str) or f not in DIRECTIONS for f in faces
        ):
            raise ValueError(f"Invalid faces for {name}")
        mounts = row.get("mounts", {})
        if not isinstance(mounts, dict) or not set(mounts) <= set(faces):
            raise ValueError(f"Invalid mount directions for {name}")
        for face, points in mounts.items():
            if (
                not isinstance(points, list)
                or not points
                or any(
                    not isinstance(pt, list)
                    or len(pt) != 3
                    or any(
                        type(n) != int or n < m or n >= m + size
                        for n, m, size in zip(pt, row["min"], row["size"])
                    )
                    for pt in points
                )
            ):
                raise ValueError(f"Invalid {face} mount cells for {name}")
        guid = str(row.get("prefab"))
        if str(UUID(guid)) != guid.lower():
            raise ValueError(f"Invalid prefab for {name}")
    return Catalog(data)


class Catalog(dict):
    """Validated catalogue reusable across roots. Treat as read-only."""

    build = None
    profile = None


def fingerprint(rows):
    return hashlib.sha256(
        json.dumps(
            rows, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()


def snapshot(rows, build):
    if not isinstance(build, str) or not re.fullmatch(
        r"[0-9]+(?:[.][0-9]+){1,3}", build
    ):
        raise ValueError("Expected a numeric game build such as 4.1.1.97")
    return {"schema": 1, "build": build, "sha256": fingerprint(rows), "blocks": rows}


def load_catalog(path=None):
    if isinstance(path, Catalog):
        return path
    path = Path(path or os.environ.get("GRIDFORGE_CATALOG", "catalog.json"))
    data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    if isinstance(data, dict) and data.get("schema") == 2:
        from ._profile import restore

        return restore(data, path)
    if isinstance(data, dict) and "schema" in data and "blocks" in data:
        if type(data["schema"]) is not int or data["schema"] != 1:
            raise ValueError("Unsupported catalogue schema")
        rows = checked(data["blocks"])
        if snapshot(rows, data.get("build")) != data:
            raise ValueError("Catalogue digest or header mismatch")
        rows.build = data["build"]
        return rows
    return checked(data)


def probe_rows(log):
    rows = {}
    active = done = False
    with Path(log).open(encoding="utf-8-sig") as stream:
        for line in stream:
            _, tag, message = line.partition("[GridForge] ")
            if not tag:
                continue
            fields = message.split()
            if fields[:1] == ["start"]:
                rows.clear()
                active, done = True, False
            elif active and fields[:1] == ["catalog"]:
                if len(fields) not in (8, 9):
                    raise ValueError("Malformed catalogue row")
                guid = str(UUID(fields[1]))
                if guid in rows:
                    raise ValueError(f"Duplicate probe GUID {guid}")
                lo = list(map(int, fields[2:5]))
                hi = list(map(int, fields[5:8]))
                rows[guid] = {
                    "prefab": guid,
                    "min": lo,
                    "size": [b - a + 1 for a, b in zip(lo, hi)],
                    "faces": fields[8].rstrip(",").split(",")
                    if len(fields) == 9
                    else [],
                }
            elif active and fields[:1] == ["mount"]:
                if len(fields) != 6 or fields[2] not in DIRECTIONS:
                    raise ValueError("Malformed mount row")
                guid = str(UUID(fields[1]))
                if guid not in rows or fields[2] not in rows[guid]["faces"]:
                    raise ValueError("Unexpected mount reference")
                rows[guid].setdefault("mounts", {}).setdefault(fields[2], []).append(
                    list(map(int, fields[3:]))
                )
            elif active and fields == ["done"]:
                active, done = False, True
            elif active and fields[:1] == ["error"]:
                raise ValueError("Catalogue probe failed")
    if not done:
        raise ValueError("Incomplete catalogue run")
    if not rows:
        raise ValueError("Empty catalogue run")
    for row in rows.values():
        if "mounts" in row:
            row["mounts"] = {
                f: [list(pt) for pt in sorted(set(map(tuple, pts)))]
                for f, pts in row["mounts"].items()
            }
    return rows


def extract(log, content, *, records=None):
    rows = probe_rows(log) if records is None else records
    content = Path(content)
    result = {}
    for group in ("Armors", "Blocks"):
        folder = content / group
        if not folder.is_dir():
            raise ValueError(f"Missing content directory {folder}")
        for path in sorted(folder.rglob("*_Server.def")):
            definition = json.loads(path.read_text(encoding="utf-8-sig"))
            guid = str(UUID(str(definition.get("$Value", {}).get("Guid"))))
            if guid in rows:
                name = path.name.removesuffix("_Server.def")
                if name in result:
                    raise ValueError(f"Duplicate block {name}")
                result[name] = dict(
                    rows[guid], source=path.relative_to(content).as_posix()
                )
    return checked(result)
