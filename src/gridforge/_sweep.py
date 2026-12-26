"""Continuous clearance of oriented catalogue boxes between linear keyframes."""

import math
from itertools import product
from types import SimpleNamespace

from ._joints import box, cross, dot, overlap
from .blueprint import matrix
from .rotation import DIRECTION


def shaft(part, travel):
    """Conservative telescoping envelope with the full base cross-section."""
    axis = DIRECTION[part.up]
    i = abs(axis) - 1
    lower, size = list(part.lower), list(part.size)
    lower[i] += size[i] if axis > 0 else -travel
    size[i] = travel
    return SimpleNamespace(lower=lower, size=size)


def geometry(parts, frames, travel, envelopes=None):
    rows = {i: matrix(q) for i, (_, q) in frames.items()}
    shapes = {}
    radii = {}
    for key, p in parts.items():
        i = key[0]
        shapes[key] = box(
            envelopes.get(key, p) if envelopes else p, frames[i][0], rows[i]
        )
        if key in travel:
            name = (*key, "shaft")
            shapes[name] = box(shaft(p, travel[key]), frames[i][0], rows[i])
    for key, shape in shapes.items():
        radii[key] = math.dist(shape[0], frames[key[0]][0]) + math.hypot(
            *(math.hypot(*v) for v in shape[2])
        )
    return shapes, radii


def bounds(curve, left, right, delta, scale):
    if not curve or len(curve) == 3:
        return abs(delta), 0.0
    start, dt, values, _ = curve
    k = math.floor(((left.time + right.time) * 0.5 - start) / dt)
    if not 0 <= k < len(values) - 1:
        return 0.0, 0.0
    ratio = (right.time - left.time) / dt
    change = scale * abs(values[k + 1] - values[k])
    # Max slopes of quintic ease and its first derivative.
    return 1.875 * ratio * change, 5.774 * ratio**2 * change


def acceleration(left, right):
    """Bounds per unit interval. A corner deviates from its chord by at most M/8.

    Each origin is a sum of rotated pivot vectors and a sliding axial vector.
    For a rotating vector r, bound |r''| by omega² |r| + 2 omega |r'|
    with omega the sum of absolute joint turns along its path.
    """
    rates = {i: 0 for i in left.frames}
    angular = rates.copy()
    accel = rates.copy()
    for child, (parent, index) in left.paths.items():
        i, j, base, head, d0, _ = left.edges[index]
        d1 = right.edges[index][4]
        key = left.keys[index]
        speed, spin = bounds(
            left.curves.get((key, "angle")),
            left,
            right,
            left.angles[index] - right.angles[index],
            math.pi / 180,
        )
        rates[child] = rates[parent] + speed
        angular[child] = angular[parent] + spin
        slide, change = bounds(
            left.curves.get(
                (key, "extension" if key in left.travel else "vertical_offset")
            ),
            left,
            right,
            d0 - d1,
            4,
        )
        a, b = rates[i], rates[j]
        # A rotated local half-cell offset can add or subtract on each axis.
        r = math.hypot(*(abs(v) + 0.5 for v in base.pivot))
        h = math.hypot(*(abs(v) + 0.5 for v in head.pivot))
        accel[child] = (
            accel[parent]
            + (a * a + angular[i]) * (r + max(abs(d0), abs(d1)))
            + (b * b + angular[j]) * h
            + 2 * a * slide
            + change
        )
    pad = {}
    for key, radius in left.radii.items():
        i = key[0]
        growth = (
            abs(left.travel[key[:2]] - right.travel[key[:2]]) if len(key) == 3 else 0
        )
        growth, extra = bounds(
            left.curves.get((key[:2], "extension")) if len(key) == 3 else None,
            left,
            right,
            growth,
            4,
        )
        pad[key] = (
            accel[i]
            + (rates[i] ** 2 + angular[i]) * max(radius, right.radii[key])
            + extra
            + 2 * rates[i] * growth
        ) / 8
    return pad


def interval(a, b, c, d, pad):
    """Intersect the possible times of overlap on each separating axis.

    With fixed orientations, support projections vary linearly and this is
    exact. Otherwise endpoint extrema plus chord error enclose each corner.
    """
    start, end = 0.0, 1.0
    for axis in (*a[1], *b[1], *(cross(u, v) for u, v in product(a[1], b[1]))):
        n = math.hypot(*axis)
        if n < 1e-10:
            continue
        x = dot(axis, a[0]) - dot(axis, b[0])
        y = dot(axis, c[0]) - dot(axis, d[0])
        r = sum(abs(dot(axis, e)) for e in a[2] + b[2]) + n * (pad - 1e-7)
        s = sum(abs(dot(axis, e)) for e in c[2] + d[2]) + n * (pad - 1e-7)
        for f, g in ((r + x, s + y), (r - x, s - y)):
            if f <= 0 and g <= 0:
                return None
            if f <= 0:
                start = max(start, f / (f - g))
            if g <= 0:
                end = min(end, f / (f - g))
            if start >= end:
                return None
    return start, end


def candidates(left, right, pad, excluded):
    # Sweep inflated world-axis bounds, retaining only cross-grid pairs and
    # telescoping shafts that can hit their own grid.
    bounds = []
    for key, a in left.shapes.items():
        b = right.shapes[key]
        lo = tuple(
            min(a[0][i] - a[3][i], b[0][i] - b[3][i]) - pad[key] for i in range(3)
        )
        hi = tuple(
            max(a[0][i] + a[3][i], b[0][i] + b[3][i]) + pad[key] for i in range(3)
        )
        bounds.append((lo, hi, key))
    active = []
    for lo, hi, key in sorted(bounds):
        active = [row for row in active if row[1][0] > lo[0]]
        for x, y, other in active:
            if key[0] == other[0] and len(key) == len(other) == 2:
                continue
            if frozenset((key, other)) in excluded:
                continue
            if all(x[i] < hi[i] and y[i] > lo[i] for i in (1, 2)):
                yield tuple(sorted((key, other)))
        active.append((lo, hi, key))


def axial_gap(left, right, i, j):
    """Projection along a direct joint axis is linear even during a turn.
    Only use a spanning edge, never infer clearance from a loop closing edge.
    """
    if len(i) == 3 or len(j) == 3:
        return False
    if i[0] == j[0]:
        return False
    for child, parent in ((i[0], j[0]), (j[0], i[0])):
        path = left.paths.get(child)
        if path is None or path[0] != parent:
            continue
        idx = path[1]
        base_grid, _, base, *_ = left.edges[idx]
        axis = (
            abs(DIRECTION[base.forward if left.kinds[idx] == "hinge" else base.up]) - 1
        )
        separations = []
        for pose in (left, right):
            normal = tuple(row[axis] for row in matrix(pose.frames[base_grid][1]))
            a, b = pose.shapes[i], pose.shapes[j]
            delta = dot(normal, a[0]) - dot(normal, b[0])
            r = sum(abs(dot(normal, e)) for e in a[2] + b[2])
            separations.append((delta - r, -delta - r))
        return any(min(gap) >= -1e-7 for gap in zip(*separations))
    return False


def sweep(left, right, pose, excluded, depth=6, pairs=None):
    padding = acceleration(left, right)
    if pairs is None:
        pairs = candidates(left, right, padding, excluded)
    uncertain = []
    result = []
    dt = right.time - left.time
    for pair in pairs:
        i, j = pair
        if any(
            len(k) == 3 and left.travel[k[:2]] == right.travel[k[:2]] == 0 for k in pair
        ):
            continue
        a, b = left.shapes[i], left.shapes[j]
        c, d = right.shapes[i], right.shapes[j]
        pad = padding[i] + padding[j]
        span = interval(a, b, c, d, pad)
        if span is None:
            continue
        if pad and axial_gap(left, right, i, j):
            continue
        if i in left.hulls or j in left.hulls:
            from ._colliders import refine

            spans = refine(left, right, i, j, pad)
            if not spans:
                continue
            first = any(x[2] for x in spans)
            last = any(x[3] for x in spans)
        else:
            spans = [span]
            first, last = overlap(a, b), overlap(c, d)
        if not pad:
            for x in spans:
                result.append(
                    (pair, "collision", left.time + dt * x[0], left.time + dt * x[1])
                )
        elif (first and last) or (not depth and (first or last)):
            result.append((pair, "collision", left.time, right.time))
        elif depth:
            uncertain.append(pair)
        else:
            result.append((pair, "unresolved", left.time, right.time))
    if uncertain:
        mid = pose((left.time + right.time) / 2)
        for first, last in ((left, mid), (mid, right)):
            result.extend(sweep(first, last, pose, excluded, depth - 1, uncertain))
    return result
