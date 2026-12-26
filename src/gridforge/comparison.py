"""Compare occupied shapes before seams, paint or presentation hide the differences."""

from collections import Counter
from pathlib import Path

from ._sheet import Sheet
from .catalog import fingerprint, load_catalog
from .export import validate_roots
from .preview import (
    ISO,
    PALETTE,
    TILT,
    VIEWS,
    _corners,
    _face,
    _ordered,
    _shades,
    _split,
)
from .project import parse, read

# Each column keeps its own scale across the page. A long hull needs more
# room in profile than head on. The last two cameras look at opposite ends.
COLUMNS = {
    "front": (220, VIEWS["front"]),
    "side": (300, VIEWS["side"]),
    "top": (240, VIEWS["top"]),
    "front 3/4": (420, ((-ISO, 0, ISO), (-TILT, -2 * TILT, -TILT), (-1, 1, -1))),
    "rear 3/4": (420, VIEWS["isometric"]),
}
ROW = 330
HEADER = 48


def _profile(parts, boxes, eye):
    """Paint the nearest occupied cell per ray, with no raster rounding."""
    axis = next(i for i, d in enumerate(eye) if d)
    a, b = (axis + 1) % 3, (axis + 2) % 3
    sign = eye[axis]
    surface = {}
    for i, lo, hi in sorted(boxes, key=lambda box: sign * box[1][axis]):
        for u in range(lo[a], hi[a]):
            for v in range(lo[b], hi[b]):
                surface[u, v] = parts[i].paint
    return frozenset(surface), dict(Counter(surface.values()))


def _candidate(path, catalog, root):
    name, plans, _ = parse(read(path), catalog)
    validate_roots(plans)
    parts = [
        p for plan in plans if root is None or plan.name == root for p in plan.parts
    ]
    if not parts:
        raise ValueError(f"No root {root!r} in {name}")
    origin = list(map(min, zip(*(p.lower for p in parts))))
    boxes = []
    for i, part in enumerate(parts):
        lo = [x - o for x, o in zip(part.lower, origin)]
        boxes.append([i, lo, [x + n for x, n in zip(lo, part.size)]])
    row = {
        "name": name,
        "parts": len(parts),
        "size_cells": list(map(max, zip(*(hi for _, _, hi in boxes)))),
        "views": {},
    }
    return row, parts, boxes, _split(boxes)


def _project(point, axes):
    return tuple(sum(d * x for d, x in zip(axis, point)) for axis in axes[:2])


def _frame(boxes, axes):
    # Fit the projected shape itself, avoiding empty corners of its bounding box.
    xs, ys = zip(*(_project(p, axes) for _, lo, hi in boxes for p in _corners(lo, hi)))
    return (min(xs), min(ys), max(xs), max(ys))


def _draw(sheet, centre, scale, frame, axes, parts, tree, silhouette):
    x, y = centre
    left, top, right, bottom = frame
    eye = axes[2]

    def pixel(point):
        u, v = _project(point, axes)
        return x + (u - (left + right) / 2) * scale, y + (
            v - (top + bottom) / 2
        ) * scale

    for i, lo, hi in _ordered(tree, eye):
        colors = _shades(PALETTE[parts[i].paint])
        for axis, d in enumerate(eye):
            if d:
                vertices = [pixel(p) for p in _face(lo, hi, axis, d > 0)]
                sheet.polygon(vertices, "#dce6ef" if silhouette else colors[axis])


def compare(paths, output, *, catalog=None, root=None):
    """Write a new PNG in input order. Geometry only, no engineering verdict."""
    if not 1 <= len(paths) <= 4:
        raise ValueError("Compare one to four projects at a time")
    data = load_catalog(catalog)
    candidates = [_candidate(path, data, root) for path in paths]
    width = 64 + sum(w for w, _ in COLUMNS.values())
    sheet = Sheet(width, HEADER + ROW * len(paths))
    for i in range(len(paths)):
        y = HEADER + ROW * i
        sheet.label(16, y + ROW // 2 - 8, f"{i + 1:02}")
        sheet._span(0, y, width, b"\x39\x4c\x5f")

    start = 64
    for label, (span, axes) in COLUMNS.items():
        x = start + span // 2
        sheet.label(x - 6 * len(label), 16, label.upper())
        frames = [_frame(boxes, axes) for _, _, boxes, _ in candidates]
        scale = min(
            min((span - 32) / (r - l), (ROW - 40) / (b - t)) for l, t, r, b in frames
        )
        silhouette = label in ("front", "side", "top")
        previous = {}
        for i, ((row, parts, boxes, tree), frame) in enumerate(zip(candidates, frames)):
            centre = x, HEADER + ROW * i + ROW // 2
            _draw(sheet, centre, scale, frame, axes, parts, tree, silhouette)
            if silhouette:
                mask, paints = _profile(parts, boxes, axes[2])
                row["views"][label] = {
                    "visible_cells_by_paint": paints,
                    "same_silhouette_as": previous.get(mask),
                }
                previous.setdefault(mask, i + 1)
        start += span

    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as target:
        target.write(sheet.png())
    return {
        "board": str(path),
        "catalog": fingerprint(data),
        "root": root,
        "rows": [row for row, *_ in candidates],
    }
