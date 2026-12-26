"""Join independently validated plans in their own local coordinate frames."""

from math import pi

from ._outfit import component, configure, definition, fields, item_index, stock
from .rotation import BY_DIRECTION, rotate
from .systems import number

IDENTITY = (1, 2, 3)


def axes(part):
    return BY_DIRECTION[part.forward, part.up]


def align(parent, base, head, distance):
    """Align the head's local axes with the base and advance along base +Y."""
    origin, rotation = parent
    joint = rotate(axes(base), rotation)
    local = axes(head)
    inverse = tuple(
        next((i if a > 0 else -i) for i, a in enumerate(local, 1) if abs(a) == j)
        for j in IDENTITY
    )
    child = rotate(inverse, joint)
    offset = tuple(
        o + b + d - h
        for o, b, d, h in zip(
            origin,
            rotate(base.pivot, rotation),
            rotate((0, distance, 0), joint),
            rotate(head.pivot, child),
        )
    )
    return offset, child


def clearance(plans, frames, pairs):
    occupied = {}
    for plan in plans:
        origin, rotation = frames[plan.name]
        for cell, index in plan.cells.items():
            pos = tuple(x + y for x, y in zip(origin, rotate(cell, rotation)))
            ref = (plan.name, index)
            if pos in occupied and frozenset((occupied[pos], ref)) not in pairs:
                raise ValueError(
                    f"Subgrid overlap at {pos} between {occupied[pos]} and {ref}"
                )
            occupied[pos] = ref


def connect(lib, plan, base, entity, head_server, link):
    motor = component(entity, "Piston", "Hinge")
    server = lib.content / plan.catalog[base.kind]["source"]
    piston = motor["$Type"].endswith(".PistonObjectBuilder")
    spec = definition(
        lib, server, base.kind, "PistonDefinition" if piston else "HingeDefinition"
    )
    if (
        not spec.get("TopPrefab")
        or spec["TopPrefab"] != lib.definition(head_server)["Guid"]
    ):
        raise ValueError(f"Incompatible head for {base.kind}")
    if "velocity" in link:
        motor["Velocity"] = number(
            link["velocity"], "velocity", spec["VelocityMin"], spec["VelocityMax"]
        )
    if "force" in link:
        motor["Force"] = number(link["force"], "force", 0, spec["ForceMax"])
    if piston:
        extension = number(
            link.get("extension", 0),
            "extension",
            spec["DistanceMin"],
            spec["DistanceMax"],
        )
        if 4 * extension != int(4 * extension):
            raise ValueError("Use 0.25 m piston extension increments")
        motor["CurrentPosition"] = extension
        distance = plan.catalog[base.kind]["size"][1] + int(4 * extension)
    else:
        if "extension" in link:
            raise ValueError("Only pistons support extension")
        if spec.get("WrapAngle"):
            motor["Angle"] = 0
        elif spec.get("Limits") == {"X": 0, "Y": 180}:
            motor["Angle"] = pi / 2
        else:
            raise ValueError("Unsupported hinge limits")
        distance = 0
    return motor, distance


def assemble(plans, builders, lib, config):
    fields(config, (), ("devices", "links"))
    devices, links = config.get("devices", []), config.get("links", [])
    if not isinstance(devices, list) or not isinstance(links, list):
        raise ValueError("Expected arrays of devices and links")
    roots = {p.name: p for p in plans}
    children = {}
    next_id = 0
    for p, b in zip(plans, builders, strict=True):
        b["$ObjectId"] = next_id
        next_id += 1
        for i, row in enumerate(component(b, "HierarchyComponent")["Children"]):
            child = row["Value"]
            child["$ObjectId"] = next_id
            next_id += 1
            children[p.name, i] = child

    def target(ref):
        if (
            not isinstance(ref, list)
            or len(ref) != 2
            or not isinstance(ref[0], str)
            or type(ref[1]) != int
            or tuple(ref) not in children
        ):
            raise ValueError(f"Unknown [root,index] {ref}")
        return tuple(ref)

    seen = set()
    items = None
    for device in devices:
        fields(device, ("block", "kind"), ("settings", "inventory"))
        ref = target(device["block"])
        plan = roots[ref[0]]
        kind = plan.parts[ref[1]].kind
        if (
            ref in seen
            or device["kind"] != kind
            or not (device.get("settings") or "inventory" in device)
        ):
            raise ValueError(f"Duplicate, empty or mismatched device {ref}")
        seen.add(ref)
        configure(children[ref], device.get("settings", {}))
        if "inventory" in device:
            if items is None:
                items = item_index(lib)
            stock(
                lib,
                items,
                lib.content / plan.catalog[kind]["source"],
                kind,
                children[ref],
                device["inventory"],
            )

    frames = {plans[0].name: ((0, 0, 0), IDENTITY)}
    parents = set(frames)
    used = set()
    pairs = set()
    edges = {}
    references = []
    for link in links:
        fields(link, ("base", "head"), ("extension", "velocity", "force"))
        a, b = target(link["base"]), target(link["head"])
        parent, child = roots[a[0]], roots[b[0]]
        if (
            a in used
            or b in used
            or parent is child
            or child.name in parents
            or not child.dynamic
        ):
            raise ValueError("Expected unused endpoints and a new dynamic child")
        used.update((a, b))
        parents.add(child.name)
        pairs.add(frozenset((a, b)))
        base, head = parent.parts[a[1]], child.parts[b[1]]
        motor, distance = connect(
            lib,
            parent,
            base,
            children[a],
            lib.content / child.catalog[head.kind]["source"],
            link,
        )
        # Entity proxies index the bundle. Tail entries reference existing object IDs.
        motor["ConnectedEntity"] = len(builders) + len(references)
        references.append(children[b]["$ObjectId"])
        edges.setdefault(parent.name, []).append((child.name, base, head, distance))
    queue = [plans[0].name]
    while queue:
        name = queue.pop()
        for child, base, head, distance in edges.get(name, []):
            frames[child] = align(frames[name], base, head, distance)
            queue.append(child)
    if len(frames) != len(plans):
        raise ValueError("Link every subgrid in a tree from the first root")
    if links:
        clearance(plans, frames, pairs)
    builders.extend(references)
    return frames
