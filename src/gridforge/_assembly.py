"""Join independently validated plans in their own local coordinate frames."""

from math import cos, pi, radians, sin

from ._prefabs import server_path
from ._groups import References, build_groups, group_path
from ._joints import IDENTITY, clearance, solve
from ._outfit import component, configure, definition, fields, item_index, stock
from ._toolbar import group_reference, reference, toolbar
from .systems import number


def joint_turn(angle, wrap):
    if wrap:
        return (0, -sin(angle / 2), 0, cos(angle / 2))
    half = (angle - pi / 2) / 2
    return (0, 0, sin(half), cos(half))


def connect(lib, plan, base, entity, head_server, link, *, retain=False):
    motor = component(entity, "Piston", "Hinge")
    server = server_path(lib, plan.catalog[base.kind])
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
    turn = IDENTITY
    if piston:
        if "vertical_offset" in link:
            raise ValueError("Use extension for a piston")
        if "angle" in link:
            raise ValueError("Pistons do not rotate")
        keep_position = (
            retain and "extension" not in link and "CurrentPosition" in motor
        )
        extension = (
            motor["CurrentPosition"]
            if keep_position
            else number(
                link.get("extension", 0),
                "extension",
                spec["DistanceMin"],
                spec["DistanceMax"],
            )
        )
        if not keep_position and 4 * extension != int(4 * extension):
            raise ValueError("Use 0.25 m piston extension increments")
        motor["CurrentPosition"] = extension
        distance = plan.catalog[base.kind]["size"][1] + 4 * extension
    else:
        if "extension" in link:
            raise ValueError("Only pistons support extension")
        keep_angle = retain and "angle" not in link and "Angle" in motor
        if spec.get("WrapAngle"):
            angle = (
                motor["Angle"]
                if keep_angle
                else radians(number(link.get("angle", 0), "rotor degrees", -360, 360))
            )
        elif spec.get("Limits") == {"X": 0, "Y": 180}:
            angle = (
                motor["Angle"]
                if keep_angle
                else radians(number(link.get("angle", 90), "hinge degrees", 0, 180))
            )
        else:
            raise ValueError("Unsupported hinge limits")
        turn = joint_turn(angle, spec.get("WrapAngle"))
        motor["Angle"] = angle
        # Native vertical travel is in metres along the base pivot axis.
        offset = motor.get("VerticalOffset", 0) if retain else 0
        if "vertical_offset" in link:
            offset = number(
                link["vertical_offset"],
                "vertical_offset",
                spec.get("VerticalOffsetMin", 0),
                spec.get("VerticalOffsetMax", 0),
            )
            motor["VerticalOffset"] = offset
        distance = 4 * offset
    return motor, distance, turn


def assemble(plans, builders, lib, config):
    fields(config, (), ("devices", "links", "groups", "auto_groups"))
    automatic = config.get("auto_groups", True)
    if type(automatic) != bool:
        raise ValueError("Expected boolean auto_groups")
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
        fields(device, ("block", "kind"), ("settings", "inventory", "toolbar"))
        ref = target(device["block"])
        plan = roots[ref[0]]
        kind = plan.parts[ref[1]].kind
        if (
            ref in seen
            or device["kind"] != kind
            or not (
                device.get("settings") or "inventory" in device or "toolbar" in device
            )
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
                server_path(lib, plan.catalog[kind]),
                kind,
                children[ref],
                device["inventory"],
            )

    if any(not p.dynamic for p in plans[1:]):
        raise ValueError("Only the first grid can be static")
    frames = {plans[0].name: ((0, 0, 0), IDENTITY)}
    used = set()
    pairs = set()
    bearings = set()
    edges = []
    references = References(children, len(builders))
    for link in links:
        fields(
            link,
            ("base", "head"),
            ("extension", "velocity", "force", "angle", "vertical_offset"),
        )
        a, b = target(link["base"]), target(link["head"])
        parent, child = roots[a[0]], roots[b[0]]
        if a in used or b in used or parent is child:
            raise ValueError("Expected unused endpoints on distinct grids")
        used.update((a, b))
        pairs.add(frozenset((a, b)))
        base, head = parent.parts[a[1]], child.parts[b[1]]
        motor, distance, turn = connect(
            lib,
            parent,
            base,
            children[a],
            server_path(lib, child.catalog[head.kind]),
            link,
        )
        if "Angle" in motor and turn != IDENTITY and turn[2]:
            bearings.update(((a, b[0]), (b, a[0])))
        # Entity proxies index the bundle. Tail entries reference existing object IDs.
        motor["ConnectedEntity"] = references(b)
        component(children[b], "MechanicalBlock")["ConnectedEntity"] = references(a)
        edges.append((parent.name, child.name, base, head, distance, turn))
    frames = solve(frames, edges, set(frames))
    if len(frames) != len(plans):
        raise ValueError("Connect every subgrid to the first root")
    if links:
        clearance(plans, frames, pairs, bearings)
    grid_ids = {p.name: i for i, p in enumerate(plans)}
    groups = build_groups(
        config.get("groups", []),
        dict(zip(roots, builders, strict=True)),
        references,
        plans if automatic and lib is not None else (),
    )

    def resolve(ref):
        if isinstance(ref, dict):
            fields(ref, ("root", "group"))
            name, path = ref["root"], group_path(ref["group"])
            if not isinstance(name, str) or (name, path) not in groups:
                raise ValueError(f"Unknown group target {ref}")
            grid_id = grid_ids[name]
            indices = groups[name, path]
            return group_reference(
                lib, roots[name], path, indices, children, builders[grid_id], grid_id
            )
        key = target(ref)
        name, index = key
        grid_id = grid_ids[name]
        entity = children[key]
        return reference(
            lib,
            roots[name],
            index,
            entity,
            builders[grid_id],
            grid_id,
            references(key),
        )

    for device in devices:
        if "toolbar" in device:
            toolbar(children[target(device["block"])], device["toolbar"], resolve)
    builders.extend(references.aliases)
    return frames
