"""Native XYZW frames, in 25 cm units until serialization."""

import itertools
import math
from collections import defaultdict, deque
from functools import lru_cache

from .blueprint import matrix
from .rotation import BY_DIRECTION

IDENTITY = (0, 0, 0, 1)


@lru_cache(maxsize=24)
def quaternion(axes):
    # The 24 proper rotations are half turns, quarter turns, and 120-degree turns.
    target = tuple(
        tuple((1 if a > 0 else -1) if abs(a) == i else 0 for i in (1, 2, 3))
        for a in axes
    )
    for v in itertools.product((0, 1, -1), repeat=4):
        n = math.hypot(*v)
        if not n:
            continue
        q = [x / n for x in v]
        if all(math.dist(a, b) < 1e-6 for a, b in zip(target, matrix(q))):
            return tuple(q)
    raise ValueError("Unsupported rotation")


def product(a, b):
    x, y, z, w = a
    i, j, k, r = b
    q = (
        w * i + x * r + y * k - z * j,
        w * j + y * r + z * i - x * k,
        w * k + z * r + x * j - y * i,
        w * r - x * i - y * j - z * k,
    )
    length = math.hypot(*q)
    return tuple(v / length for v in q)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def apply(rows, p):
    return tuple(dot(row, p) for row in rows)


def align(parent, base, head, distance, turn):
    """The joint axis crosses the local half-cell centre, not the block pivot."""
    origin, rotation = parent
    joint = product(rotation, quaternion(BY_DIRECTION[base.forward, base.up]))
    x, y, z, w = quaternion(BY_DIRECTION[head.forward, head.up])
    top = product(joint, turn)
    child = product(top, (-x, -y, -z, w))
    offset = tuple(
        o + b + d - h - c
        for o, b, d, h, c in zip(
            origin,
            apply(matrix(rotation), base.pivot),
            apply(matrix(joint), (0.5, 0.5 + distance, 0.5)),
            apply(matrix(child), head.pivot),
            apply(matrix(top), (0.5, 0.5, 0.5)),
        )
    )
    return offset, child


def solve(frames, constraints, anchors, *, paths=None):
    """Propagate rigid poses in both directions and check every closing edge.

    Positions use quarter-metre cells. Allow 0.1 mm translation and roughly
    0.001 degrees of rotation for native single-precision angle roundoff.
    """

    graph = defaultdict(list)
    for index, (parent, child, base, head, distance, turn) in enumerate(constraints):
        offset, q = align(((0, 0, 0), IDENTITY), base, head, distance, turn)
        inv = (-q[0], -q[1], -q[2], q[3])
        reverse = apply(matrix(inv), tuple(-x for x in offset))
        graph[parent].append((child, offset, q, index))
        graph[child].append((parent, reverse, inv, index))
    result = {name: frames[name] for name in frames if name in anchors}
    queue = deque(result)
    # A closed component can have no incoming fixed grid. Keep one original
    # pose rather than allowing all its grids to drift together.
    for seed in itertools.chain(anchors, frames):
        if seed not in result:
            result[seed] = frames[seed]
            queue.append(seed)
        while queue:
            node = queue.popleft()
            origin, rotation = result[node]
            for other, offset, relative, index in graph[node]:
                p = tuple(
                    a + b for a, b in zip(origin, apply(matrix(rotation), offset))
                )
                q = product(rotation, relative)
                if other not in result:
                    if paths is not None:
                        paths[other] = (node, index)
                    result[other] = (p, q)
                    queue.append(other)
                    continue
                pos, rot = result[other]
                error = math.dist(p, pos)
                delta = min(math.dist(q, rot), math.dist(q, tuple(-v for v in rot)))
                if error > 4e-4 or delta > 1e-5:
                    angle = math.degrees(4 * math.asin(min(1, delta / 2)))
                    raise ValueError(
                        f"Conflicting joint constraints between {node} and {other} "
                        f"({error * 250:.4g} mm, {angle:.4g} degrees)"
                    )
    return result


def cross(a, b):
    x, y, z = a
    i, j, k = b
    return y * k - z * j, z * i - x * k, x * j - y * i


def box(part, origin, rows):
    center = apply(rows, tuple(a + (n - 1) / 2 for a, n in zip(part.lower, part.size)))
    center = tuple(v + t for v, t in zip(center, origin))
    axes = tuple(zip(*rows))
    edges = tuple(tuple(v * n / 2 for v in axis) for n, axis in zip(part.size, axes))
    bounds = tuple(sum(map(abs, row)) for row in zip(*edges))
    return center, axes, edges, bounds


def overlap(a, b):
    # Separating axis test on oriented catalogue boxes. Face contact is allowed.
    delta = tuple(x - y for x, y in zip(a[0], b[0]))
    if any(abs(d) >= x + y - 1e-7 for d, x, y in zip(delta, a[3], b[3])):
        return False
    for axis in (*a[1], *b[1], *(cross(u, v) for u in a[1] for v in b[1])):
        length = math.hypot(*axis)
        if length > 1e-9 and abs(dot(delta, axis)) + 1e-7 * length >= sum(
            abs(dot(e, axis)) for e in a[2] + b[2]
        ):
            return False
    return True


def outside_bearing(bearing, other):
    # The hinge sweeps a round journal in XY. Its box corners can enter
    # the neighbouring mount even when the journal just touches that mount.
    delta = tuple(a - b for a, b in zip(bearing[0], other[0]))
    distance = math.hypot(
        *(
            max(0, abs(dot(delta, axis)) - math.hypot(*edge))
            for axis, edge in zip(other[1], other[2])
        )
    )
    return distance >= min(math.hypot(*edge) for edge in bearing[2]) - 1e-7


def clearance(plans, frames, pairs, bearings=(), *, changed=None):
    previous = []
    for plan in plans:
        origin, q = frames[plan.name]
        rows = matrix(q)
        current = []
        for i, part in enumerate(plan.parts):
            ref = (plan.name, i)
            shape = box(part, origin, rows)
            for other, other_shape in previous:
                if changed is not None and ref not in changed and other not in changed:
                    continue
                if overlap(shape, other_shape) and frozenset((ref, other)) not in pairs:
                    if (
                        (ref, other[0]) in bearings
                        and outside_bearing(shape, other_shape)
                    ) or (
                        (other, ref[0]) in bearings
                        and outside_bearing(other_shape, shape)
                    ):
                        continue
                    raise ValueError(f"Subgrid overlap between {other} and {ref}")
            current.append((ref, shape))
        previous.extend(current)
