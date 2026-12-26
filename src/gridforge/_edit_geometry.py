"""Geometry edits in each root's local frame. Preserve existing native overlaps."""

import math
from uuid import UUID

from ._edit_links import connections, reframe
from ._joints import box, overlap, quaternion
from ._outfit import component, fields
from .blueprint import matrix
from .plan import Plan
from .rotation import BY_DIRECTION


def transform(entity):
    return component(entity, "ChildTransformComponent")["TransformWithEulerHint"][
        "Transform"
    ]


def same_transform(a, b):
    if not a or a["Position"] != b["Position"]:
        return False
    q, r = ([x["Orientation"][k] for k in "XYZW"] for x in (a, b))
    return min(math.dist(q, r), math.dist(q, [-v for v in r])) < 1e-5


def connected(parts, changed):
    """Sweep boxes for face contacts. Allow overlaps only between retained parts."""
    if not parts:
        raise ValueError("Cannot empty a grid")
    parent = {key: key for key in parts}

    def find(k):
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    active = []
    for key in sorted(parts, key=lambda k: parts[k].lower[0]):
        p = parts[key]
        lo = p.lower
        hi = tuple(a + b for a, b in zip(lo, p.size))
        active = [row for row in active if row[2][0] >= lo[0]]
        for other, left, right in active:
            spans = [min(a, b) - max(c, d) for a, b, c, d in zip(hi, right, lo, left)]
            if min(spans) < 0 or spans.count(0) > 1:
                continue
            if min(spans) > 0 and (key in changed or other in changed):
                raise ValueError(f"Overlap between {other} and {key}")
            parent[find(key)] = find(other)
        active.append((key, lo, hi))
    if len({find(k) for k in parts}) != 1:
        raise ValueError("Edit leaves disconnected blocks")


def placement(edit, kind, lower, pose, paint="Coal"):
    if not isinstance(lower, list) or len(lower) != 3:
        raise ValueError("Expected lower [x,y,z]")
    plan = Plan("Edit", catalog=edit.bridge.catalog)
    plan.put(kind, *lower, pose=pose, paint=paint)
    return plan


def add(edit, row):
    from .blueprint_write import create_grid

    fields(row, ("grid", "add", "kind", "lower"), ("pose", "paint"))
    i = edit.grid(row["grid"])
    label = row["add"]
    if not isinstance(label, str) or not label.strip() or (i, label) in edit.blocks:
        raise ValueError("Expected a unique new block label")
    plan = placement(
        edit, row["kind"], row["lower"], row.get("pose", "N"), row.get("paint", "Coal")
    )
    schema = {"$Bundles": edit.schema["$Bundles"], "$Value": {"Snapshots": {}}}
    bundle, blocks = create_grid(
        plan,
        edit.bridge,
        schema,
        edit.root,
        "Edit",
        lib=edit.lib,
        grid_rows=edit.grid_rows,
    )
    snapshots = edit.schema["$Value"]["Snapshots"]
    for k, spec in schema["$Value"]["Snapshots"].items():
        if snapshots.setdefault(k, spec) != spec:
            raise ValueError(f"Imported component schema conflicts with {row['kind']}")
    grid = bundle["$Value"]["Builders"][0]
    entry = component(grid, "HierarchyComponent")["Children"][0]
    children = edit.children[i]
    keys = {c["Key"] for c in children}
    n = len(children)
    while (key := str(UUID(bytes=bytes(8) + n.to_bytes(8, "little")))) in keys:
        n += 1
    entry["Key"] = key
    entry["Value"]["$ObjectId"] = edit.next_id
    edit.next_id += 1
    children.append(entry)
    ref = i, label
    edit.entities[ref] = entry["Value"]
    edit.blocks[ref] = {
        **blocks[0],
        "kind": row["kind"],
        "lower": row["lower"],
        "pose": row.get("pose", "N"),
    }
    edit.pcu += edit.lib.costs[blocks[0]["id"]]
    return ref


def resolve_part(edit, block):
    kind = block["kind"]
    if not kind:
        raise ValueError("Cannot resolve unknown block definition")
    return edit.lib.resolve(
        edit.bridge.catalog[kind]["source"],
        kind + "_ServerComposition.def",
        block["id"],
    )[1]


def geometry(edit, rows, links):
    if not rows and not links:
        return
    changed = set()
    affected = set()
    pivots = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Expected a block edit")
        if "add" in row:
            key = add(edit, row)
        else:
            moving = "move" in row
            action = "move" if moving else "remove"
            fields(row, (action,), ("lower", "pose", "grid") if moving else ())
            key = edit.target(row[action])
            if key in changed or key in edit.removed:
                raise ValueError("Duplicate block edit")
            entity = edit.entities[key]
            block = edit.blocks[key]
            if not block.get("pose"):
                raise ValueError("Cannot edit unknown or off-cell geometry")
            if moving and "grid" in row:
                dest = edit.grid(row["grid"])
                if dest != key[0]:
                    if "lower" not in row:
                        raise ValueError("Supply destination lower for a grid transfer")
                    edit.transfers[key] = dest
                    affected.add(dest)
            info = component(edit.grids[key[0]], "BuildingInfoComponent")
            tr = transform(entity)
            if same_transform(info.get("PivotTransform"), tr):
                pivots[key[0]] = key
            if moving:
                if len(row) == 1:
                    raise ValueError("Supply lower or pose")
                block.update({k: v for k, v in row.items() if k in ("lower", "pose")})
                part = placement(
                    edit, block["kind"], block["lower"], block["pose"]
                ).parts[0]
                block["p"] = [v * 0.25 for v in part.pivot]
                block["q"] = list(quaternion(BY_DIRECTION[part.forward, part.up]))
                tr.update(
                    Position=dict(zip("XYZ", block["p"])),
                    Orientation=dict(zip("XYZW", block["q"])),
                )
                edit.moved.add(key)
            else:
                resolve_part(edit, block)
                edit.pcu -= edit.lib.costs[block["id"]]
                edit.removed.add(key)
        affected.add(key[0])
        if key not in edit.removed:
            changed.add(key)

    state = connections(edit, links)
    all_parts = {}
    shapes = {}
    for i, grid in enumerate(edit.scene["grids"]):
        if i not in affected and not changed and state is None:
            continue
        origin = tuple(v * 4 for v in grid["p"])
        rotation = matrix(grid["q"])
        parts = {}
        for key, b in edit.blocks.items():
            if edit.destination(key) != i or key in edit.removed:
                continue
            if not b.get("pose"):
                raise ValueError(
                    "Cannot check clearance with unknown or off-cell blocks"
                )
            part = placement(edit, b["kind"], b["lower"], b["pose"]).parts[0]
            parts[key] = part
            all_parts[key] = part
            if state is None and len(edit.grids) > 1:
                shapes[key] = box(part, origin, rotation)
        if i in affected:
            connected(parts, changed)
        if i in pivots:
            pivot = pivots[i]
            info = component(edit.grids[i], "BuildingInfoComponent")
            if pivot in edit.removed or pivot in edit.transfers:
                pivot = next(iter(parts))
                info["PivotBlock"] = resolve_part(edit, edit.blocks[pivot])
            info["PivotTransform"] = transform(edit.entities[pivot])
    if state is not None:
        reframe(edit, state, all_parts, changed)
        return
    for key in changed:
        for other, shape in shapes.items():
            if edit.destination(key) != edit.destination(other) and overlap(
                shapes[key], shape
            ):
                raise ValueError(f"Subgrid overlap between {key} and {other}")
