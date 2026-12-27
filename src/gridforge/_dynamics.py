"""Inverse dynamics along a prescribed joint trajectory, SI units."""

import math

from ._outfit import fields, inherited, item_index
from ._prefabs import short
from .rotation import BY_DIRECTION, DIRECTION, rotate
from .systems import number


def settings(rows, joints):
    if not isinstance(rows, list):
        raise ValueError("Expected drives array")
    result = {}
    for row in rows:
        fields(
            row,
            ("base",),
            ("friction", "viscous", "stiffness_n_m", "stiffness_nm_rad", "delay_s"),
        )
        base = row["base"]
        if (
            not isinstance(base, list)
            or len(base) != 2
            or any(type(i) != int for i in base)
            or tuple(base) not in {j.key for j in joints}
            or tuple(base) in result
        ):
            raise ValueError("Unknown or duplicate drive")
        result[tuple(base)] = {
            k: number(v, k, 1e-9 if k.startswith("stiffness") else 0)
            for k, v in row.items()
            if k != "base"
        }
    return result


def component_mass(cells, modifier, minimum):
    return minimum + modifier * math.sqrt(cells) * math.log10(cells)


def estimate(edit, parts, fixed):
    """Use installed density curves, catalogue occupancy and inventory quantities."""
    import numpy as np

    lib = edit.lib
    root = lib.content
    minimum = lib.definition(
        root / "System/Configurations/CubeBlockMassConfiguration.def"
    )["MinBlockMass"]
    density = {}
    for file in (root / "Blocks/Shared/Density").glob("*.def"):
        row = lib.definition(file)
        density[row["Guid"]] = row["MassCurveModifier"]
    weights = {}
    cargo = None
    grids = {}
    for key, p in parts.items():
        if key[0] in fixed:
            continue
        if p.kind not in weights:
            src = edit.bridge.catalog[p.kind]["source"]
            _, guid = lib.resolve(
                src, p.kind + "_ServerComposition.def", edit.blocks[key]["id"]
            )
            if ":" in p.kind:
                path = lib.profile.path(guid, root)
            else:
                (path,) = [
                    f
                    for f in (root / src).parent.glob("*.def")
                    if lib.definition(f).get("Guid") == guid
                ]
            spec = inherited(lib, path)
            modifier = density[spec["Density"]] if spec.get("Density") else 0
            weights[p.kind] = component_mass(math.prod(p.size), modifier, minimum)
        extra = 0.0
        for item in edit.entities[key]["ObjectBuilders"]:
            if short(item["Value"]) != "InventoryObjectBuilder":
                continue
            for stack in item["Value"]["Items"] or []:
                if cargo is None:
                    cargo = {}
                    for paths in item_index(lib).values():
                        for path in paths:
                            spec = inherited(lib, path)
                            cargo[spec["Guid"]] = spec["MassPerUnit"]
                if stack["Definition"] not in cargo:
                    raise ValueError("Unknown inventory mass. Supply explicit loads.")
                extra += stack["Amount"] * cargo[stack["Definition"]]
        size = np.asarray(p.size) * 0.25
        center = (np.array(p.lower) + (np.array(p.size) - 1) * 0.5) * 0.25
        grids.setdefault(key[0], []).append((weights[p.kind], extra, center, size))
    result = []
    for grid, blocks in grids.items():
        mass = sum(m + e for m, e, _, _ in blocks)
        center = sum((m + e) * p for m, e, p, _ in blocks) / mass
        inertia = np.zeros((3, 3))
        for m, e, p, s in blocks:
            offset = p - center
            inertia += np.diag(m * ((s @ s) - s * s) / 12)
            inertia += (m + e) * (
                (offset @ offset) * np.eye(3) - np.outer(offset, offset)
            )
        result.append(
            dict(
                grid=grid,
                mass_kg=mass,
                center_m=center.tolist(),
                inertia_kg_m2=inertia.tolist(),
                inventory_kg=sum(e for m, e, p, s in blocks),
            )
        )
    return result


def derivative(curve, t):
    start, dt, values, *profile = curve
    u = (t - start) / dt
    if u < 0 or u >= len(values) - 1:
        return 0.0, 0.0
    k = int(u)
    x = u - k
    speed = (values[k + 1] - values[k]) / dt
    if not profile:
        return speed, 0.0
    return speed * 30 * x * x * (1 - x) ** 2, speed * 60 * x * (1 - x) * (
        1 - 2 * x
    ) / dt


def inertial(pose, joints, rotations, loads):
    """Propagate velocities and accelerations along the same spanning edges as pose."""
    import numpy as np

    def axis(grid, name):
        d = DIRECTION[name]
        return rotations[grid][:, abs(d) - 1] * (1 if d > 0 else -1)

    def spin(w, alpha, r):
        return np.cross(alpha, r) + np.cross(w, np.cross(w, r))

    states = {i: (np.zeros(3), np.zeros(3), np.zeros(3)) for i in pose.frames}
    for child, (parent, index) in pose.paths.items():
        i, j, base, head, d, _ = pose.edges[index]
        motor = joints[index]
        w, alpha, _ = states[parent]
        sign = 1 if i == parent else -1
        velocity, acc, linear, travel_acc = pose.derivatives[index]
        up = axis(i, base.up)
        turn = -axis(i, base.forward) if motor.kind == "hinge" else -up
        wc = w + sign * velocity * turn
        ac = alpha + sign * (acc * turn + velocity * np.cross(w, turn))
        states[child] = wc, ac, None
        wi, ai, _ = states[i]
        wj, aj, _ = states[j]

        def radius(k, p):
            center = rotate((0.5, 0.5, 0.5), BY_DIRECTION[p.forward, p.up])
            return rotations[k] @ ((np.array(p.pivot) + center) * 0.25)

        diff = spin(wi, ai, radius(i, base) + up * d * 0.25) - spin(
            wj, aj, radius(j, head)
        )
        diff += 2 * linear * np.cross(wi, up) + travel_acc * up
        states[child] = wc, ac, states[parent][2] + sign * diff
    output = {}
    for i, (_, center) in loads.items():
        w, a, origin = states[i]
        R = rotations[i]
        inertia = R @ pose.inertia[i] @ R.T
        output[i] = (
            origin + spin(w, a, R @ center),
            inertia @ a + np.cross(w, inertia @ w),
        )
    return output


def tensors(rows, parts):
    import numpy as np

    result = {}
    for row in rows:
        i = row["grid"]
        raw = row.get("inertia_kg_m2")
        if raw is None:
            # Uniform catalogue boxes scaled to the specified total mass,
            # measured about the supplied centre of mass.
            blocks = [p for key, p in parts.items() if key[0] == i]
            volume = sum(math.prod(p.size) for p in blocks)
            I = np.zeros((3, 3))
            for p in blocks:
                mass = row["mass_kg"] * math.prod(p.size) / volume
                size = np.asarray(p.size) * 0.25
                offset = (
                    np.asarray(p.lower) + (np.asarray(p.size) - 1) * 0.5
                ) * 0.25 - row["center_m"]
                I += np.diag(mass * ((size @ size) - size * size) / 12)
                I += mass * ((offset @ offset) * np.eye(3) - np.outer(offset, offset))
        else:
            try:
                I = np.asarray(raw)
                if I.dtype.kind not in "iuf":
                    raise ValueError("Non-numeric tensor")
                I = I.astype(float)
            except (TypeError, ValueError) as exc:
                raise ValueError("Expected numeric inertia") from exc
            if I.shape == (3,):
                I = np.diag(I)
            if I.shape != (3, 3) or not np.isfinite(I).all() or not np.allclose(I, I.T):
                raise ValueError("Expected a finite symmetric inertia tensor")
            a, b, c = np.linalg.eigvalsh(I)
            if a < 0 or a + b + 1e-8 < c:
                raise ValueError("Invalid principal inertia")
        result[i] = I
    return result
