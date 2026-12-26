"""Compare two fictional hulls without game data. For preview only."""

import json
from pathlib import Path
from tempfile import mkdtemp
from uuid import UUID

from gridforge import Plan
from gridforge.catalog import checked
from gridforge.comparison import compare
from gridforge.preview import preview
from gridforge.project import document


def hull(rows, wide):
    parts = []

    def box(x, y, z, width, height, length, paint):
        kind = f"Demo_{width}_{height}_{length}"
        if kind not in rows:
            rows[kind] = {
                "prefab": str(UUID(int=len(rows) + 1)),
                "min": [0, 0, 0],
                "size": [width, height, length],
                "faces": [],
            }
        parts.append((kind, x, y, z, paint))

    # Keep the cockpit, cargo bay and engine sizes fixed.
    box(-4, 0, 0, 8, 4, 32, "Steel")
    box(-3, 1, -4, 6, 3, 4, "Amber")
    box(-3, 4, 2, 6, 3, 8, "Coal")
    box(-3, 7, 5, 6, 1, 5, "Chalk")
    box(-5, 4, 10, 10, 5, 17, "Chalk")
    for z in (12, 23):
        box(-5, 9, z, 10, 1, 2, "Amber")
    span = 12 if wide else 3
    for side in (-1, 1):
        wing = 4 if side > 0 else -4 - span
        pod = 4 + span if side > 0 else -10 - span
        box(wing, 1, 12, span, 2, 14, "Chalk")
        box(wing, 1, 26, span, 2, 3, "Amber")
        start = 13 if wide else 1
        box(pod, 0, start, 6, 5, 30 - start, "Amber")
        box(pod, 0, 30, 6, 5, 4, "Coal")
        box(pod + 1, 1, 34, 4, 3, 1, "Red")
        box(pod + 2, 5, 21, 2, 8 if wide else 3, 9, "Steel")
    return parts


def main():
    Path("local").mkdir(exist_ok=True)
    folder = Path(mkdtemp(prefix="demo-", dir="local")).resolve()
    rows = {}
    designs = {"Compact": hull(rows, False), "Wide": hull(rows, True)}
    catalog = checked(rows)
    paths = []
    for name, parts in designs.items():
        plan = Plan(name, catalog=catalog, dynamic=True)
        for part in parts:
            plan.put(*part)
        path = folder / f"{name}.json"
        path.write_text(json.dumps(document(name, [plan]), indent=2), encoding="utf-8")
        paths.append(path)
        preview([plan], folder / name)
        print(folder / name / "preview.html")
    compare(paths, folder / "comparison.png", catalog=catalog)
    print(folder / "comparison.png")


if __name__ == "__main__":
    main()
