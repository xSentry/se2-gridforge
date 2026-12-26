"""Conservative mount graph. All reported pairs are zero-based part indices."""

from collections import Counter

from .rotation import BY_DIRECTION, DIRECTION, rotate


def _faces(plan, part):
    row = plan.catalog[part.kind]
    axes = BY_DIRECTION[part.forward, part.up]
    result = {}
    for face in row["faces"]:
        axis = DIRECTION[face]
        normal = next(
            i if a == axis else -i for i, a in enumerate(axes, 1) if abs(a) == abs(axis)
        )
        patch = row.get("mounts", {}).get(face)
        result[normal] = (
            None
            if patch is None
            else {
                tuple(a + b for a, b in zip(part.pivot, rotate(point, axes)))
                for point in patch
            }
        )
    return result


def surface_pairs(plan):
    """Count matching face cells and preserve rejected neighbours for diagnosis."""
    faces = [_faces(plan, part) for part in plan.parts]
    pairs = Counter()
    for i, part in enumerate(plan.parts):
        lo, size = part.lower, part.size
        for axis in range(3):
            a, b = (axis + 1) % 3, (axis + 2) % 3
            q = list(lo)
            q[axis] += size[axis]
            for q[a] in range(lo[a], lo[a] + size[a]):
                for q[b] in range(lo[b], lo[b] + size[b]):
                    other = tuple(q)
                    j = plan.cells.get(other)
                    if j is None:
                        continue
                    key = (i, j, axis)
                    pairs.setdefault(key, 0)
                    if axis + 1 not in faces[i] or -axis - 1 not in faces[j]:
                        continue
                    left, right = faces[i][axis + 1], faces[j][-axis - 1]
                    if right is not None and other not in right:
                        continue
                    if left is not None:
                        here = list(q)
                        here[axis] -= 1
                        if tuple(here) not in left:
                            continue
                    pairs[key] += 1
    return pairs


def contacts(plan):
    pairs = surface_pairs(plan)
    result = []
    for (i, j, axis), count in pairs.items():
        if not count:
            status = "blocked"
        elif (
            i in plan.progress
            or j in plan.progress
            or any(
                _faces(plan, plan.parts[k])[d] is None
                for k, d in ((i, axis + 1), (j, -axis - 1))
            )
        ):
            status = "possible"
        else:
            status = "confirmed"
        result.append((i, j, status))
    return result


def disconnected(plan, pairs=None):
    if pairs is None:
        pairs = surface_pairs(plan)
    graph = [set() for _ in plan.parts]
    for (i, j, _), count in pairs.items():
        if count:
            graph[i].add(j)
            graph[j].add(i)
    reached, pending = {0}, [0] if graph else []
    while pending:
        for j in graph[pending.pop()] - reached:
            reached.add(j)
            pending.append(j)
    return set(range(len(graph))) - reached
