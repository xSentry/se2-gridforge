"""Reposition the affected branches of a native mechanical assembly."""

from types import SimpleNamespace

from ._prefabs import server_path
from ._assembly import connect
from ._joints import clearance, solve
from ._outfit import component, fields
from ._prefabs import short


def motors(edit):
    for key, entity in edit.entities.items():
        for row in entity["ObjectBuilders"]:
            motor = row["Value"]
            if short(motor) in ("HingeObjectBuilder", "PistonObjectBuilder"):
                yield key, motor


def connections(edit, rows):
    """Apply explicit overrides first so two motors can swap heads atomically."""
    devices = dict(motors(edit))
    # Clear previous head references before assigning replacements. Native
    # downloads can contain reciprocal links, older imports may be one-sided.
    old_heads = {
        key: edit.addresses.get(motor.get("ConnectedEntity"))
        for key, motor in devices.items()
    }
    changes = {}
    for row in rows:
        fields(
            row,
            ("base", "head"),
            ("angle", "extension", "velocity", "force", "vertical_offset"),
        )
        key = edit.target(row["base"])
        if key not in devices or key in changes:
            raise ValueError("Expected one edit per motor base")
        motor = devices[key]
        if row["head"] is None:
            if len(row) != 2:
                raise ValueError("Cannot set motion while detaching")
            motor["ConnectedEntity"] = None
            motor["AttachSpawnTopOnSpawn"] = False
        else:
            head = edit.target(row["head"])
            motor["ConnectedEntity"] = edit.proxy(head)
            motor["AttachSpawnTopOnSpawn"] = True
        changes[key] = row

    links = {}
    dirty = set()
    for key, motor in devices.items():
        proxy = motor.get("ConnectedEntity")
        if proxy is None:
            continue
        head = edit.addresses.get(proxy)
        if key in edit.removed or head in edit.removed:
            raise ValueError(
                "Detach or rewire before removing an attached joint endpoint"
            )
        if key in changes or key in edit.moved or head in edit.moved:
            dirty.add(key)
        links[key] = head
    if not changes and not dirty:
        return None
    used = set()
    downstream = {}
    for key, head in links.items():
        if head is None:
            raise ValueError("Unresolved joint endpoint")
        parent, child = edit.destination(key), edit.destination(head)
        if parent == child or key in used or head in used:
            raise ValueError("Expected distinct grids and unique joint endpoints")
        used.update((key, head))
        downstream.setdefault(parent, set()).add(child)
    # All incoming joints constrain a moved grid, even when only one was edited.
    moving = set()
    todo = [edit.destination(links[key]) for key in dirty]
    while todo:
        node = todo.pop()
        if node not in moving:
            moving.add(node)
            todo.extend(downstream.get(node, ()))
    for key in changes:
        old = old_heads[key]
        if old is not None and old not in edit.removed:
            top = component(edit.entities[old], "MechanicalBlock")
            if (
                top.get("ConnectedEntity") is not None
                and edit.addresses.get(top["ConnectedEntity"]) != key
            ):
                raise ValueError("Inconsistent original head reference")
            top["ConnectedEntity"] = None
    return devices, links, changes, moving


def reframe(edit, state, parts, changed):
    devices, links, changes, moving = state
    cat = edit.bridge.catalog
    grids = edit.scene["grids"]
    frames = {i: (tuple(x * 4 for x in g["p"]), g["q"]) for i, g in enumerate(grids)}
    constraints = []
    pairs = set()
    bearings = set()
    local = {}
    plans = []
    for i in frames:
        blocks = []
        for key, part in parts.items():
            if edit.destination(key) == i:
                local[key] = (i, len(blocks))
                blocks.append(part)
        plans.append(SimpleNamespace(name=i, parts=blocks, catalog=cat))
    for key, head in links.items():
        parent, child = edit.destination(key), edit.destination(head)
        pairs.add(frozenset((local[key], local[head])))
        base, top = parts[key], parts[head]
        motor = devices[key]
        if base.kind.startswith("Hinge"):
            bearings.update(((local[key], child), (local[head], parent)))
        if child not in moving:
            continue
        options = dict(changes.get(key, {}))
        back = component(edit.entities[head], "MechanicalBlock")
        if (
            back.get("ConnectedEntity") is not None
            and edit.addresses.get(back["ConnectedEntity"]) != key
        ):
            raise ValueError("Joint head is already attached")
        back["ConnectedEntity"] = edit.proxy(key)
        _, distance, turn = connect(
            edit.lib,
            plans[parent],
            base,
            edit.entities[key],
            server_path(edit.lib, cat[top.kind]),
            options,
            retain=True,
        )
        if "angle" in options and motor.get("EnableLocalLimits"):
            for field, sign in (("LocalMinLimit", -1), ("LocalMaxLimit", 1)):
                limit = motor.get(field)
                if limit is not None and sign * (motor["Angle"] - limit) > 1e-6:
                    raise ValueError("Angle outside local joint limits")
        if "extension" in options:
            for field, sign in (("LocalDistanceMin", -1), ("LocalDistanceMax", 1)):
                limit = motor.get(field)
                if limit is not None and sign * (options["extension"] - limit) > 0:
                    raise ValueError("Extension outside local travel limits")
        constraints.append((parent, child, base, top, distance, turn))
    anchors = {i for i in frames if i not in moving or grids[i]["motion"] != "Dynamic"}
    solved = solve(frames, constraints, anchors)
    moved = set()
    for child in moving - anchors:
        origin, rotation = solved[child]
        if (origin, rotation) == frames[child]:
            continue
        moved.add(child)
        scene = grids[child]
        scene.update(p=[x * 0.25 for x in origin], q=list(rotation))
        tr = component(edit.grids[child], "WorldTransformComponent")[
            "TransformWithEulerHint"
        ]["Transform"]
        tr.update(
            Position=dict(zip("XYZ", scene["p"])),
            Orientation=dict(zip("XYZW", rotation)),
        )
    affected = {ref for key, ref in local.items() if key in changed or ref[0] in moved}
    if affected:
        clearance(plans, solved, pairs, bearings, changed=affected)
