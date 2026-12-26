"""Quasi-static load sharing at the declared centres of mass."""

from ._outfit import fields
from .blueprint import matrix
from .rotation import BY_DIRECTION, DIRECTION, rotate
from .systems import number


def vector(data, name):
    if not isinstance(data, list) or len(data) != 3:
        raise ValueError(f"Expected {name} vector")
    return [number(x, name, -1e10, 1e10) for x in data]


def load_case(data, grids, fixed):
    rows = data.get("loads", [])
    if not isinstance(rows, list):
        raise ValueError("Expected loads array")
    loads = {}
    for row in rows:
        fields(row, ("grid", "mass_kg", "center_m"))
        i = row["grid"]
        if type(i) != int or i not in grids or i in fixed or i in loads:
            raise ValueError("Expected a unique moving grid for each load")
        loads[i] = (
            number(row["mass_kg"], "mass", 0),
            vector(row["center_m"], "centre"),
        )
    if not loads:
        return None
    if set(loads) != set(grids) - fixed:
        raise ValueError("Declare combined mass and centre for every free grid")
    model = data.get("supports", "rigid")
    if model not in ("pinned", "rigid"):
        raise ValueError("Use pinned or rigid supports")
    return loads, vector(data.get("gravity_m_s2", [0, -9.81, 0]), "gravity"), model


def reactions(pose, joints, case):
    """Minimum-norm reactions. Rigid moments use a 1 m reference arm."""
    try:
        import numpy as np
    except ImportError as exc:
        raise ValueError("Install NumPy for load sharing") from exc
    loads, gravity, model = case
    width = 3 if model == "pinned" else 6
    rows = {grid: 6 * n for n, grid in enumerate(loads)}
    A = np.zeros((6 * len(rows), width * len(joints)))
    b = np.zeros(6 * len(rows))
    positions = {i: np.array(p) * 0.25 for i, (p, q) in pose.frames.items()}
    rotations = {i: np.array(matrix(q)) for i, (p, q) in pose.frames.items()}
    for i, (mass, centre) in loads.items():
        f = -mass * np.array(gravity)
        n = rows[i]
        b[n : n + 3] = f
        b[n + 3 : n + 6] = np.cross(rotations[i] @ centre, f)
    axes = []
    for k, joint in enumerate(joints):
        i, j, base, head, _, _ = pose.edges[k]
        axis = DIRECTION[base.forward if joint.kind == "hinge" else base.up]
        axes.append(rotations[i][:, abs(axis) - 1] * (1 if axis > 0 else -1))
        offset = rotate((0.5, 0.5, 0.5), BY_DIRECTION[head.forward, head.up])
        pivot = positions[j] + rotations[j] @ ((np.array(head.pivot) + offset) * 0.25)
        col = width * k
        for grid, sign in ((i, -1), (j, 1)):
            if grid not in rows:
                continue
            n = rows[grid]
            x, y, z = pivot - positions[grid]
            A[n : n + 3, col : col + 3] = sign * np.eye(3)
            A[n + 3 : n + 6, col : col + 3] = sign * np.array(
                [[0, -z, y], [z, 0, -x], [-y, x, 0]]
            )
            if width == 6:
                A[n + 3 : n + 6, col + 3 : col + 6] = sign * np.eye(3)
    solution, _, rank, _ = np.linalg.lstsq(A, b, rcond=1e-10)
    residual = A @ solution - b
    if np.linalg.norm(residual) > 1e-7 * max(1, np.linalg.norm(b)):
        return {"balanced": False, "residual": residual.reshape((-1, 6)).tolist()}
    result = []
    for joint, axis, wrench in zip(joints, axes, solution.reshape((-1, width))):
        force = wrench[:3]
        moment = wrench[3:] if width == 6 else np.zeros(3)
        effort = abs(float(np.dot(axis, force if joint.kind == "piston" else moment)))
        limit = joint.limit
        # Forces are world-space reactions applied to the head. Report the
        # corresponding component supporting each free grid against gravity.
        g2 = float(np.dot(gravity, gravity))
        shares = []
        for grid, sign in ((joint.key[0], -1), (joint.head[0], 1)):
            if grid in loads and g2 and loads[grid][0]:
                shares.append(
                    dict(
                        grid=grid,
                        fraction=-sign
                        * float(np.dot(force, gravity))
                        / (g2 * loads[grid][0]),
                    )
                )
        result.append(
            dict(
                shares=shares,
                installed_max_exceeded=effort > joint.maximum + 1e-7,
                base=joint.key,
                force_n=force.tolist(),
                moment_nm=moment.tolist(),
                effort=effort,
                unit="N" if joint.kind == "piston" else "Nm",
                limit=limit,
                overload=effort > limit + 1e-7 if limit is not None else None,
            )
        )
    return dict(balanced=True, redundant=int(A.shape[1] - rank), reactions=result)
