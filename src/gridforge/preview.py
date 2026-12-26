"""Offline orthographic views of conservative occupied boxes, independent of SE2."""

import json
from html import escape
from itertools import combinations, product
from math import prod, sqrt
from pathlib import Path

from ._viewer import VIEWER

# A brighter proxy palette keeps the Coal preset distinct from the canvas.
PALETTE = {
    "Coal": "#586c82",
    "Steel": "#a8bcd1",
    "Red": "#d34f45",
    "Amber": "#efaa34",
    "Oxide": "#d57648",
    "Violet": "#a18ad9",
    "Chalk": "#e6e9f4",
}
ISO = 1 / sqrt(2)
TILT = 1 / sqrt(6)
# Screen right, screen down, direction towards viewer.
VIEWS = {
    "front": ((-1, 0, 0), (0, -1, 0), (0, 0, -1)),
    "side": ((0, 0, -1), (0, -1, 0), (1, 0, 0)),
    "top": ((1, 0, 0), (0, 0, 1), (0, 1, 0)),
    "isometric": ((ISO, 0, -ISO), (TILT, -2 * TILT, TILT), (1, 1, 1)),
}


def _overlaps(parts):
    # A Plan already rejects self-intersections. Compare only distinct roots.
    by_root = {}
    for part in parts:
        by_root.setdefault(part["root"], []).append(part)
    for left, right in combinations(by_root.values(), 2):
        for a, b in product(left, right):
            if any(x >= y for x, y in zip(a["lower"], b["end"])) or any(
                x >= y for x, y in zip(b["lower"], a["end"])
            ):
                continue
            lo = list(map(max, a["lower"], b["lower"]))
            hi = list(map(min, a["end"], b["end"]))
            yield {
                "parts": [a["id"], b["id"]],
                "lower": lo,
                "end": hi,
                "cells": prod(h - l for l, h in zip(lo, hi)),
            }


def _split(boxes):
    """Build one camera-independent partition, shared by SVG and canvas.

    Split across an axis with at least one whole box on each side. This
    guarantees progress and avoids sorting large slabs by their centres.
    A leaf with multiple boxes contains mutually intersecting proxies.
    """
    best = None
    for axis in range(3):
        left = min(hi[axis] for _, lo, hi in boxes)
        right = max(lo[axis] for _, lo, hi in boxes)
        if left > right:
            continue
        middle = sorted(lo[axis] for _, lo, hi in boxes)[len(boxes) // 2]
        plane = max(left, min(middle, right))
        before = sum(hi[axis] <= plane for _, lo, hi in boxes)
        after = sum(lo[axis] >= plane for _, lo, hi in boxes)
        score = min(before, after) - 2 * (len(boxes) - before - after)
        if best is None or score > best[0]:
            best = score, axis, plane
    if best is None:
        return {"boxes": boxes}

    _, axis, plane = best
    low, high = [], []
    for i, lo, hi in boxes:
        if hi[axis] <= plane:
            low.append([i, lo, hi])
        elif lo[axis] >= plane:
            high.append([i, lo, hi])
        else:
            top, bottom = hi.copy(), lo.copy()
            top[axis] = bottom[axis] = plane
            low.append([i, lo, top])
            high.append([i, bottom, hi])
    return {"axis": axis, "low": _split(low), "high": _split(high)}


def _ordered(tree, eye):
    if "boxes" in tree:
        yield from tree["boxes"]
        return
    first, second = tree["low"], tree["high"]
    if eye[tree["axis"]] < 0:
        first, second = second, first
    yield from _ordered(first, eye)
    yield from _ordered(second, eye)


def _corners(lo, hi):
    return product(*zip(lo, hi))


def _projection(bounds, axes):
    lo, hi = bounds["lower"], bounds["end"]
    centre = [(a + b) / 2 for a, b in zip(lo, hi)]
    right, down, eye = axes
    size = [h - l for l, h in zip(lo, hi)]
    extents = [
        sum(abs(d) * s for d, s in zip(direction, size)) for direction in (right, down)
    ]
    scale = min(1060 / extents[0], 620 / extents[1])
    projection = {
        "size_px": [1200, 800],
        "centre": centre,
        "origin_px": [600, 400],
        "px_per_cell": scale,
        "right": list(right),
        "down": list(down),
        "eye": list(eye),
    }

    def project(p):
        return [
            round(
                offset
                + scale * sum((x - c) * d for x, c, d in zip(p, centre, direction)),
                3,
            )
            for offset, direction in zip(projection["origin_px"], (right, down))
        ]

    return projection, project


def _clipped(end, cut):
    return [end[0], min(end[1], cut + 1), end[2]]


def _face(lo, hi, axis, positive):
    a, b = (axis + 1) % 3, (axis + 2) % 3
    for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
        vertex = lo.copy()
        vertex[axis] = (hi if positive else lo)[axis]
        vertex[a], vertex[b] = (lo, hi)[i][a], (lo, hi)[j][b]
        yield vertex


def _edges(vertices, lower, end, axis):
    # Do not draw internal seams where a partition cut through one placement.
    result = []
    for i, p in enumerate(vertices):
        q = vertices[i - 1]
        if any(
            k != axis and p[k] == q[k] and p[k] in (lower[k], end[k]) for k in range(3)
        ):
            result.append(i)
    return result


def _image(name, scene, tree, sheet):
    view, project = _projection(scene["bounds"], VIEWS[name])
    eye = view["eye"]
    cut = scene["cut"]
    parts = scene["parts"]

    def rectangle(box):
        corners = _corners(box["lower"], _clipped(box["end"], cut))
        xs, ys = zip(*(project(p) for p in corners))
        return [min(xs), min(ys), max(xs), max(ys)]

    rectangles = {str(p["id"]): rectangle(p) for p in parts if p["lower"][1] <= cut}
    view["boxes_px"] = rectangles
    view["collisions_px"] = {
        str(i): rectangle(c)
        for i, c in enumerate(scene["collisions"])
        if c["lower"][1] <= cut
    }
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="800" viewBox="0 0 1200 800">',
        f"<title>GridForge {name} occupancy projection</title>",
        '<rect width="1200" height="800" fill="#111a24"/>',
        '<g stroke="#203041" stroke-width="1">',
        *(f'<path d="M{x} 72 V728"/>' for x in range(40, 1200, 40)),
        *(f'<path d="M40 {y} H1160"/>' for y in range(80, 721, 40)),
        "</g>",
    ]
    for i, lo, hi in _ordered(tree, eye):
        if lo[1] > cut:
            continue
        hi = _clipped(hi, cut)
        part = parts[i]
        lower, end = part["lower"], _clipped(part["end"], cut)
        for axis, d in enumerate(eye):
            if not d or (hi[axis] != end[axis] if d > 0 else lo[axis] != lower[axis]):
                continue
            vertices = list(_face(lo, hi, axis, d > 0))
            pixels = list(map(project, vertices))
            points = [f"{x},{y}" for x, y in pixels]
            edges = _edges(vertices, lower, end, axis)
            outline = " ".join(f"M{points[j - 1]} L{points[j]}" for j in edges)
            colour = part["colors"][axis]
            stroke = part["accent"] or "#0a141f"
            width = 2 if part["accent"] else 1
            if sheet:
                sheet.face(pixels, colour, stroke, edges)
            svg.append(
                f'<g data-part="{i}"><title>#{i} {escape(part["kind"])}</title>'
                f'<polygon points="{" ".join(points)}" fill="{colour}"/>'
                f'<path d="{outline}" fill="none" stroke="{stroke}" stroke-width="{width}"/></g>'
            )
    # Overlay the exact intersection, even for collisions buried behind a wall.
    for index, c in enumerate(scene["collisions"]):
        if c["lower"][1] > cut:
            continue
        for axis, d in enumerate(eye):
            if d:
                verts = _face(c["lower"], _clipped(c["end"], cut), axis, d > 0)
                pixels = list(map(project, verts))
                points = " ".join(f"{x},{y}" for x, y in pixels)
                if sheet:
                    sheet.face(pixels, "#ff5669", "#ffe0db", range(4))
                svg.append(
                    f'<polygon data-collision="{index}" points="{points}" '
                    'fill="#ff5669" fill-opacity=".72" stroke="#ffe0db"/>'
                )
    svg.extend(
        [
            '<g font-family="monospace" font-size="17" fill="#b9c9d8">',
            f'<text x="40" y="46" fill="#6de1c5">GRIDFORGE    /    {name.upper()}</text>',
            f'<text x="1160" y="46" text-anchor="end">{len(rectangles)} PARTS   /   Y &lt;= {cut}</text>',
            '<text x="40" y="768">OCCUPANCY    /    25 CM CELLS</text>',
            f'<text x="1160" y="768" text-anchor="end">{len(scene["collisions"])} OVERLAPS IN FULL PLAN</text>',
            "</g></svg>",
        ]
    )
    return view, "\n".join(svg) + "\n"


def _shades(color):
    rgb = [int(color[n : n + 2], 16) for n in (1, 3, 5)]
    return [
        "#" + "".join(f"{min(255, round(value * factor)):02x}" for value in rgb)
        for factor in (0.80, 1.12, 0.96)
    ]


def locate(scene, cell):
    """Map a diagnostic cell to every occupying part and each fixed projection."""
    if len(cell) != 3 or any(type(c) is not int for c in cell):
        raise ValueError("Expected three integer cell coordinates")
    ids = [
        p["id"]
        for p in scene["parts"]
        if all(lo <= c < end for lo, c, end in zip(p["lower"], cell, p["end"]))
    ]
    points = {}
    if cell[1] <= scene["cut"]:
        for name, view in scene["views"].items():
            centred = [x + 0.5 - c for x, c in zip(cell, view["centre"])]
            points[name] = [
                round(
                    o
                    + view["px_per_cell"]
                    * sum(a * b for a, b in zip(centred, view[axis])),
                    3,
                )
                for o, axis in zip(view["origin_px"], ("right", "down"))
            ]
    return {"cell": list(cell), "parts": ids, "centre_px": points}


def preview(plans, output, *, cut=None, highlights=(), contact_sheet=False):
    """Write standalone HTML, four SVGs and preview.json. Y cut is inclusive."""
    roots, parts = [], []
    for root, plan in enumerate(plans):
        roots.append(
            {
                "name": plan.name,
                "dynamic": plan.dynamic,
                "count": len(plan.parts),
                "source_root": getattr(plan, "source_root", plan.name),
                "source_offset": getattr(plan, "source_offset", 0),
            }
        )
        for local, p in enumerate(plan.parts):
            parts.append(
                {
                    "id": len(parts),
                    "root": root,
                    "index": local,
                    "source_index": local + roots[-1]["source_offset"],
                    "kind": p.kind,
                    "lower": list(p.lower),
                    "size": list(p.size),
                    "end": [l + s for l, s in zip(p.lower, p.size)],
                    "pivot": list(p.pivot),
                    "forward": p.forward,
                    "up": p.up,
                    "paint": p.paint,
                    "progress": plan.progress.get(local, 1),
                    "colors": _shades(PALETTE[p.paint]),
                }
            )
    if not parts:
        raise ValueError("Preview requires at least one placement")
    highlights = list(highlights)
    if any(type(i) is not int or not 0 <= i < len(parts) for i in highlights):
        raise ValueError("Highlight must be a global placement index")
    bounds = {
        "lower": list(map(min, zip(*(p["lower"] for p in parts)))),
        "end": list(map(max, zip(*(p["end"] for p in parts)))),
    }
    if cut is None:
        cut = bounds["end"][1] - 1
    if type(cut) is not int or not bounds["lower"][1] <= cut < bounds["end"][1]:
        raise ValueError("Cut must be an occupied-range integer Y coordinate")

    collisions = list(_overlaps(parts))
    affected = {i for c in collisions for i in c["parts"]}
    selected = sorted(set(highlights))
    for p in parts:
        p["accent"] = (
            "#ff6475"
            if p["id"] in affected
            else "#60ffda"
            if p["id"] in selected
            else ""
        )
    tree = _split([[p["id"], p["lower"], p["end"]] for p in parts])
    folder = Path(output)
    folder.mkdir(parents=True, exist_ok=True)
    summary = {
        "counts": {
            "roots": len(roots),
            "parts": len(parts),
            "collisions": len(collisions),
        },
        "bounds": bounds,
        "cut": cut,
        "highlights": selected,
        "collisions": collisions,
        "files": [
            str(folder / n)
            for n in ("preview.html", "preview.json", *(f"{v}.svg" for v in VIEWS))
        ],
    }
    scene = {
        "schema": 1,
        "cell_m": 0.25,
        "roots": roots,
        "parts": parts,
        **{k: v for k, v in summary.items() if k != "files"},
    }
    payload = json.dumps({**scene, "tree": tree}, separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    html = VIEWER.replace("/*SCENE*/", payload)
    views = {}
    files = {"preview.html": html}
    sheet = None
    if contact_sheet:
        from ._sheet import Sheet

        sheet = Sheet()
    for i, name in enumerate(VIEWS):
        if sheet:
            sheet.tile(i, name, cut)
        views[name], files[f"{name}.svg"] = _image(name, scene, tree, sheet)
    if sheet:
        path = folder / "sheet.png"
        path.write_bytes(sheet.png())
        summary["files"].append(str(path))
    files["preview.json"] = json.dumps({**scene, "views": views}, indent=2) + "\n"
    for filename, data in files.items():
        (folder / filename).write_text(data, encoding="utf-8", newline="\n")
    return summary
