"""Joint equilibrium, actuator effort and elastic load sharing."""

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
        fields(row, ("grid", "mass_kg", "center_m"), ("inertia_kg_m2",))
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
    dynamic = hasattr(pose, "inertia")
    if dynamic:
        from ._dynamics import inertial

        motion = inertial(pose, joints, rotations, loads)
    for i, (mass, centre) in loads.items():
        acceleration, moment = motion[i] if dynamic else (np.zeros(3), np.zeros(3))
        f = mass * (acceleration - np.array(gravity))
        n = rows[i]
        b[n : n + 3] = f
        b[n + 3 : n + 6] = np.cross(rotations[i] @ centre, f) + moment
    drives = getattr(pose, "drives", {})
    elastic = any(
        "stiffness_n_m" in row or "stiffness_nm_rad" in row for row in drives.values()
    )
    stiffness = np.ones(A.shape[1])
    axes = []
    for k, joint in enumerate(joints):
        i, j, base, head, _, _ = pose.edges[k]
        axis = DIRECTION[base.forward if joint.kind == "hinge" else base.up]
        axes.append(rotations[i][:, abs(axis) - 1] * (1 if axis > 0 else -1))
        offset = rotate((0.5, 0.5, 0.5), BY_DIRECTION[head.forward, head.up])
        pivot = positions[j] + rotations[j] @ ((np.array(head.pivot) + offset) * 0.25)
        col = width * k
        if elastic:
            drive = drives.get(joint.key, {})
            if "stiffness_n_m" not in drive or (
                width == 6 and "stiffness_nm_rad" not in drive
            ):
                raise ValueError(
                    "Supply stiffness for every joint, including rotational stiffness for rigid supports"
                )
            stiffness[col : col + 3] = drive["stiffness_n_m"]
            if width == 6:
                stiffness[col + 3 : col + 6] = drive["stiffness_nm_rad"]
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
    # Minimize complementary energy subject to equilibrium. Scaling each
    # column by sqrt(k) weights the redundant reactions by compliance.
    root = np.sqrt(stiffness)
    solution, _, rank, _ = np.linalg.lstsq(A * root, b, rcond=1e-10)
    solution *= root
    residual = A @ solution - b
    if np.linalg.norm(residual) > 1e-7 * max(1, np.linalg.norm(b)):
        return {"balanced": False, "residual": residual.reshape((-1, 6)).tolist()}
    result = []
    for idx, (joint, axis, wrench) in enumerate(
        zip(joints, axes, solution.reshape((-1, width)))
    ):
        force = wrench[:3]
        moment = wrench[3:] if width == 6 else np.zeros(3)
        piston = joint.kind == "piston"
        speed = pose.derivatives[idx][2 if piston else 0] if dynamic else 0.0
        motor = float(np.dot(axis, force if piston else -moment))
        drive = drives.get(joint.key, {})
        drag = float(np.sign(speed)) * drive.get("friction", 0) + speed * drive.get(
            "viscous", 0
        )
        effort = abs(motor + drag)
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
                friction_effort=drag,
                drive_power_w=(motor + drag) * speed,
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
    answer = dict(
        balanced=True,
        free_modes=int(A.shape[0] - rank),
        redundant=int(A.shape[1] - rank),
        reactions=result,
    )
    if dynamic:
        answer["accelerations_m_s2"] = {k: a.tolist() for k, (a, _) in motion.items()}
    if elastic:
        # External forces oppose the reaction at equilibrium.
        delta = np.linalg.lstsq(A.T, -solution / stiffness, rcond=1e-10)[0]
        answer["deflection"] = [
            dict(
                grid=i,
                translation_m=delta[n : n + 3].tolist(),
                rotation_rad=delta[n + 3 : n + 6].tolist(),
            )
            for i, n in rows.items()
        ]
    return answer
