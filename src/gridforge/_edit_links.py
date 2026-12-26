"""Reposition the affected branches of a native mechanical assembly."""

from types import SimpleNamespace

from ._assembly import connect
from ._joints import align, clearance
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
        fields(row, ("base", "head"), ("angle", "extension", "velocity", "force"))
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
    parents = {}
    for key, head in links.items():
        if head is None:
            raise ValueError("Unresolved joint endpoint")
        parent, child = edit.destination(key), edit.destination(head)
        if (
            parent == child
            or child in parents
            or edit.scene["grids"][child]["motion"] != "Dynamic"
        ):
            raise ValueError("Expected distinct grids and one parent per dynamic child")
        parents[child] = parent
    for start in parents:
        seen = set()
        while start in parents:
            if start in seen:
                raise ValueError("Mechanical cycle")
            seen.add(start)
            start = parents[start]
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
    return devices, links, changes, dirty, parents


def reframe(edit, state, parts, changed):
    devices, links, changes, dirty, parents = state
    cat = edit.bridge.catalog
    grids = edit.scene["grids"]
    frames = {i: (tuple(x * 4 for x in g["p"]), g["q"]) for i, g in enumerate(grids)}
    queue = [i for i in frames if i not in parents]
    moved = set()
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
    while queue:
        parent = queue.pop()
        for key, head in links.items():
            if edit.destination(key) != parent:
                continue
            child = edit.destination(head)
            queue.append(child)
            pairs.add(frozenset((local[key], local[head])))
            base, top = parts[key], parts[head]
            motor = devices[key]
            if base.kind.startswith("Hinge"):
                bearings.update(((local[key], child), (local[head], parent)))
            if key not in dirty and parent not in moved:
                continue
            if motor.get("VerticalOffset"):
                raise ValueError("Unsupported joint offset")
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
                edit.lib.content / cat[top.kind]["source"],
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
            origin, rotation = align(frames[parent], base, top, distance, turn)
            frames[child] = origin, rotation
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
        clearance(plans, frames, pairs, bearings, changed=affected)
