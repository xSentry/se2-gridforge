"""Plan geometry uses minimum occupied corners in integer 25 cm cells."""

from itertools import product
from typing import NamedTuple

from .catalog import load_catalog
from .rotation import POSE

CUBE, WALL, FLOOR = "ArmorCubeLight50", "InteriorWallFlat250", "DeckPanel250"
DOOR, LIGHT = "SlidingDoorNarrow250", "InteriorLight50"
PAINTS = ("Coal", "Steel", "Red", "Amber", "Oxide", "Violet", "Chalk")


class Placement(NamedTuple):
    kind: str
    pivot: tuple
    forward: str
    up: str
    paint: str
    lower: tuple
    size: tuple


class PlanError(ValueError):
    def __init__(self, code, message, **context):
        self.detail = dict(code=code, message=message, **context)
        super().__init__(message)


def neighbours(cell):
    for axis, delta in product(range(3), (-1, 1)):
        yield (*cell[:axis], cell[axis] + delta, *cell[axis + 1 :])


class Plan:
    def __init__(self, name, *, catalog=None, dynamic=False):
        if type(dynamic) != bool:
            raise ValueError("dynamic must be boolean")
        self.name, self.dynamic = name, dynamic
        self.catalog = load_catalog(catalog)
        self.cells, self.parts, self.progress = {}, [], {}

    def put(self, kind, x, y, z, paint="Coal", pose="N", *, progress=1):
        lower = (x, y, z)
        if any(type(n) != int for n in lower):
            raise PlanError(
                "coordinates", "Use integer quarter-metre coordinates", at=lower
            )
        if type(progress) not in (int, float) or not 1e-45 <= progress <= 1:
            raise PlanError(
                "progress", "Use positive float32 progress up to 1", at=lower
            )
        if not isinstance(kind, str) or kind not in self.catalog:
            raise PlanError(
                "block",
                f"Unknown block {kind!r}. Query the catalogue for exact names",
                at=lower,
            )
        if not isinstance(pose, str) or pose not in POSE:
            raise PlanError(
                "pose", "Choose a supported pose", choices=list(POSE), at=lower
            )
        if paint not in PAINTS:
            raise PlanError(
                "paint", "Choose a runtime colour", choices=PAINTS, at=lower
            )
        block = self.catalog[kind]
        f, u, axes = POSE[pose]
        size, pivot = [], []
        for corner, axis in zip(lower, axes):
            i = abs(axis) - 1
            n, m = block["size"][i], block["min"][i]
            size.append(n)
            pivot.append(corner - (m if axis > 0 else 1 - m - n))
        if any(
            not -(2**31) <= v < 2**31
            for v in (*pivot, *lower, *(a + b - 1 for a, b in zip(lower, size)))
        ):
            raise PlanError(
                "range", "Move the grid origin closer to the placement", at=lower
            )
        cells = list(product(*(range(a, a + b) for a, b in zip(lower, size))))
        for cell in cells:
            if cell in self.cells:
                other = self.parts[self.cells[cell]]
                raise PlanError(
                    "overlap",
                    f"{kind} overlaps {other.kind} at {cell}",
                    at=cell,
                    existing=other.lower,
                    existing_index=self.cells[cell],
                    suggested_lower=(x, other.lower[1] + other.size[1], z),
                )
        if progress < 1:
            self.progress[len(self.parts)] = progress
        self.cells.update(dict.fromkeys(cells, len(self.parts)))
        self.parts.append(
            Placement(kind, tuple(pivot), f, u, paint, lower, tuple(size))
        )

    def deck(self, x, y, z, width, depth, paint="Coal"):
        if any(type(n) != int or n <= 0 for n in (width, depth)):
            raise ValueError("Deck dimensions must be positive tile counts")
        for i, j in product(range(width), range(depth)):
            self.put(FLOOR, x + 10 * i, y, z + 10 * j, paint)

    def validate(self):
        if not self.cells:
            raise PlanError("empty", "Place at least one block")
        # Each solid box is internally connected. A single shared face cell
        # joins two boxes, so only their positive exterior faces need probing.
        parents = list(range(len(self.parts)))

        def find(i):
            while parents[i] != i:
                parents[i] = parents[parents[i]]
                i = parents[i]
            return i

        for i, part in enumerate(self.parts):
            (x, y, z), (dx, dy, dz) = part.lower, part.size
            xs, ys, zs = range(x, x + dx), range(y, y + dy), range(z, z + dz)
            for face in (
                product((x + dx,), ys, zs),
                product(xs, (y + dy,), zs),
                product(xs, ys, (z + dz,)),
            ):
                for j in set(map(self.cells.get, face)):
                    if j is not None:
                        parents[find(j)] = find(i)
        for i, part in enumerate(self.parts):
            if find(i) != find(0):
                raise PlanError(
                    "isolated",
                    f"Block at {part.lower} is isolated. Bridge a face or use another root",
                    root=self.name,
                    index=i,
                    at=part.lower,
                )

    def source(
        self, start=0, *, namespace="GridForge.Generated", sdk=None, auto_groups=True
    ):
        from .export import source

        return source(
            self.name, [self], namespace, start=start, sdk=sdk, auto_groups=auto_groups
        )

    def export(
        self,
        output="generated",
        *,
        namespace="GridForge.Generated",
        sdk=None,
        auto_groups=True,
    ):
        from .export import export

        return export(
            self.name,
            [self],
            output,
            namespace=namespace,
            sdk=sdk,
            auto_groups=auto_groups,
        )
