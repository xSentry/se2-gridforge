"""Offline timed joint motion on verified native imports."""

import math
from dataclasses import dataclass
from types import SimpleNamespace

from ._assembly import joint_turn
from ._edit_geometry import placement
from ._edit_links import motors
from ._joints import IDENTITY, solve
from ._loads import load_case, reactions
from ._outfit import definition, fields
from ._prefabs import short
from ._sweep import geometry, sweep
from .blueprint import dump
from .rotation import DIRECTION
from .systems import number


@dataclass
class Joint:
    key: tuple
    head: tuple
    kind: str
    initial: dict
    limits: dict
    speed: tuple
    limit: float | None
    maximum: float


def mechanisms(edit):
    lib = edit.lib

    def path(key):
        return lib.content / edit.bridge.catalog[edit.blocks[key]["kind"]]["source"]

    result = []
    used = set()
    for key, motor in motors(edit):
        if motor.get("ConnectedEntity") is None:
            continue
        head = edit.addresses.get(motor["ConnectedEntity"])
        if not head or key[0] == head[0] or key in used or head in used:
            raise ValueError(f"Unresolved or shared joint at {key}")
        used.update((key, head))
        kind = edit.blocks[key]["kind"]
        piston = short(motor) == "PistonObjectBuilder"
        spec = definition(
            lib, path(key), kind, "PistonDefinition" if piston else "HingeDefinition"
        )
        if (
            not spec.get("TopPrefab")
            or spec["TopPrefab"] != lib.definition(path(head))["Guid"]
        ):
            raise ValueError(f"Incompatible joint head at {key}")
        if piston:
            category = "piston"
            initial = {"extension": motor["CurrentPosition"]}
            low, high = spec["DistanceMin"], spec["DistanceMax"]
            if motor.get("LocalDistanceMin") is not None:
                low = max(low, motor["LocalDistanceMin"])
            if motor.get("LocalDistanceMax") is not None:
                high = min(high, motor["LocalDistanceMax"])
            limits = {"extension": (low, high)}
        else:
            category = "rotor" if spec.get("WrapAngle") else "hinge"
            initial = {
                "angle": math.degrees(motor["Angle"]),
                "vertical_offset": motor.get("VerticalOffset", 0),
            }
            if category == "hinge" and spec.get("Limits") != {"X": 0, "Y": 180}:
                raise ValueError("Unsupported hinge geometry")
            low, high = (-360, 360) if category == "rotor" else (0, 180)
            if motor.get("EnableLocalLimits"):
                if motor.get("LocalMinLimit") is not None:
                    low = math.degrees(motor["LocalMinLimit"])
                if motor.get("LocalMaxLimit") is not None:
                    high = math.degrees(motor["LocalMaxLimit"])
            limits = {
                "angle": (low, high),
                "vertical_offset": (
                    spec.get("VerticalOffsetMin", 0),
                    spec.get("VerticalOffsetMax", 0),
                ),
            }
        result.append(
            Joint(
                key,
                head,
                category,
                initial,
                limits,
                (spec["VelocityMin"], spec["VelocityMax"]),
                motor.get("Force"),
                spec["ForceMax"],
            )
        )
    if not result:
        raise ValueError("No attached mechanical joints")
    return result


def schedule(joints, data):
    duration = number(data["seconds"], "seconds", 1e-6, 86400)
    tracks = data["tracks"]
    if not isinstance(tracks, list) or not tracks:
        raise ValueError("Supply at least one motion track")
    mapping = {j.key: j for j in joints}
    curves = {}
    warnings = []
    steps = data.get("steps", 32)
    if type(steps) != int or not 1 <= steps <= 2048:
        raise ValueError("Use 1 to 2048 intervals")
    times = {duration * k / steps for k in range(steps)} | {duration}
    for row in tracks:
        fields(
            row, ("base",), ("angle", "extension", "vertical_offset", "start", "end")
        )
        key = row["base"]
        if (
            not isinstance(key, list)
            or len(key) != 2
            or any(type(v) != int for v in key)
            or tuple(key) not in mapping
        ):
            raise ValueError(f"Unknown joint {key}")
        joint = mapping[tuple(key)]
        names = row.keys() - {"base", "start", "end"}
        if len(names) != 1:
            raise ValueError("One motion property per track")
        name = names.pop()
        if name not in joint.limits or (joint.key, name) in curves:
            raise ValueError("Duplicate or incompatible motion property")
        lo, hi = joint.limits[name]
        start = number(row.get("start", 0), "start", 0, duration)
        end = number(row.get("end", duration), "end", 0, duration)
        values = row[name]
        if values == "full":
            values = (
                [0, 360] if name == "angle" and (lo, hi) == (-360, 360) else [lo, hi]
            )
        if not isinstance(values, list) or not 2 <= len(values) <= 512 or start >= end:
            raise ValueError("Expected timed keyframes")
        for value in values:
            number(value, name, lo, hi)
        dt = (end - start) / (len(values) - 1)
        if dt < 1e-9:
            raise ValueError("Motion segments must be at least one nanosecond")
        for k, (a, b) in enumerate(zip(values, values[1:])):
            speed = (b - a) / dt
            if name == "angle":
                speed = math.radians(speed)
            if (
                name != "vertical_offset"
                and not joint.speed[0] <= speed <= joint.speed[1]
            ):
                warnings.append(
                    dict(
                        base=joint.key,
                        property=name,
                        segment=k,
                        requested=speed,
                        allowed=joint.speed,
                    )
                )
            n = max(1, math.ceil(abs(b - a) / (5 if name == "angle" else 0.1)))
            if n > 4096:
                raise ValueError("Motion interval too large")
            times.update(start + dt * (k + x / n) for x in range(n))
        times.add(end)
        curves[joint.key, name] = (start, dt, values)
    if len(times) > 4097:
        raise ValueError("Too many motion frames")
    return sorted(times), curves, warnings


def value(curve, t):
    start, dt, values = curve
    u = max(0, (t - start) / dt)
    k = int(u)
    if k >= len(values) - 1:
        return values[-1]
    return values[k] + (u - k) * (values[k + 1] - values[k])


class Mechanism:
    def __init__(self, parts, joints, frames, fixed, curves):
        self.parts, self.joints, self.frames, self.fixed, self.curves = (
            parts,
            joints,
            frames,
            fixed,
            curves,
        )
        self.excluded = set()
        for j in joints:
            self.excluded.add(frozenset((j.key, j.head)))
            if j.kind == "piston":
                for endpoint in (j.key, j.head):
                    self.excluded.add(frozenset(((*j.key, "shaft"), endpoint)))

    def pose(self, t):
        angles = []
        travel = {}
        states = []
        edges = []
        for j in self.joints:
            state = {
                name: value(self.curves[j.key, name], t)
                if (j.key, name) in self.curves
                else v
                for name, v in j.initial.items()
            }
            states.append(state)
            part = self.parts[j.key]
            angle = math.radians(state.get("angle", 0))
            angles.append(angle)
            if j.kind == "piston":
                travel[j.key] = 4 * state["extension"]

                distance = part.size[abs(DIRECTION[part.up]) - 1] + travel[j.key]
                turn = IDENTITY
            else:
                distance = 4 * state["vertical_offset"]
                turn = joint_turn(angle, j.kind == "rotor")
            edges.append(
                (j.key[0], j.head[0], part, self.parts[j.head], distance, turn)
            )
        paths = {}
        frames = solve(self.frames, edges, self.fixed, paths=paths)
        shapes, radii = geometry(self.parts, frames, travel)
        return SimpleNamespace(
            time=t,
            states=states,
            frames=frames,
            edges=edges,
            paths=paths,
            shapes=shapes,
            radii=radii,
            travel=travel,
            angles=angles,
            kinds=[j.kind for j in self.joints],
        )


def anchors(frames, joints, static, requested):
    if requested is None:
        requested = list(frames.keys() - {j.head[0] for j in joints})
    if not isinstance(requested, list) or any(
        type(i) != int or i not in frames for i in requested
    ):
        raise ValueError("Expected fixed grid indices")
    fixed = static | set(requested)
    graph = {i: set() for i in frames}
    for j in joints:
        a, b = j.key[0], j.head[0]
        graph[a].add(b)
        graph[b].add(a)
    seen = set()
    for node in frames:
        if node in seen:
            continue
        component = set()
        stack = [node]
        while stack:
            i = stack.pop()
            if i not in component:
                component.add(i)
                stack.extend(graph[i])
        if not component & fixed:
            fixed.add(node)
        seen.update(component)
    return fixed


def simulate(system, times, case):
    frames = []
    hits = []
    previous = None
    count = 0
    conflict = None

    def pose(t):
        nonlocal count, conflict
        count += 1
        try:
            return system.pose(t)
        except ValueError as exc:
            if "Conflicting joint" not in str(exc):
                raise
            conflict = dict(seconds=t, reason=str(exc))
            raise

    for t in times:
        try:
            current = pose(t)
            if previous:
                hits.extend(sweep(previous, current, pose, system.excluded))
        except ValueError:
            if conflict:
                break
            raise
        frame = dict(
            seconds=t,
            joints=current.states,
            grids=[
                dict(p=[v * 0.25 for v in current.frames[i][0]], q=current.frames[i][1])
                for i in system.frames
            ],
        )
        if case:
            frame["load"] = reactions(current, system.joints, case)
        frames.append(frame)
        previous = current
    events = []
    for pair, status, start, end in sorted(hits):
        if (
            events
            and events[-1]["blocks"] == pair
            and events[-1]["status"] == status
            and start <= events[-1]["end"] + 1e-8
        ):
            events[-1]["end"] = max(end, events[-1]["end"])
        else:
            events.append(dict(blocks=pair, status=status, start=start, end=end))
    return frames, sorted(events, key=lambda e: e["start"]), conflict, count


def run_motion(edit, data, out):
    fields(
        data,
        ("seconds", "tracks"),
        ("steps", "fixed", "loads", "gravity_m_s2", "supports"),
    )
    parts = {}
    for key, b in edit.blocks.items():
        if not b.get("pose"):
            raise ValueError(f"Unknown or off-cell geometry at {key}")
        parts[key] = placement(edit, b["kind"], b["lower"], b["pose"]).parts[0]
    joints = mechanisms(edit)
    times, curves, warnings = schedule(joints, data)
    grids = edit.scene["grids"]
    initial = {i: (tuple(4 * v for v in g["p"]), g["q"]) for i, g in enumerate(grids)}
    fixed = anchors(
        initial,
        joints,
        {i for i, g in enumerate(grids) if g["motion"] != "Dynamic"},
        data.get("fixed"),
    )
    case = load_case(data, initial, fixed)
    system = Mechanism(parts, joints, initial, fixed, curves)
    frames, events, conflict, count = simulate(system, times, case)
    overloaded = any(
        (r["overload"] or r["installed_max_exceeded"])
        for f in frames
        for r in f.get("load", {}).get("reactions", [])
    )
    balanced = all(f.get("load", {}).get("balanced", True) for f in frames)
    summary = dict(
        frames=len(frames),
        poses_checked=count,
        synchronization="conflict" if conflict else "sampled compatible",
        speed_violations=len(warnings),
        collisions=sum(e["status"] == "collision" for e in events),
        unresolved=sum(e["status"] == "unresolved" for e in events),
        loads="not evaluated"
        if not case or not frames
        else "unbalanced"
        if not balanced
        else "overload"
        if overloaded
        else "balanced",
    )
    summary["coverage_seconds"] = frames[-1]["seconds"] if frames else 0
    summary["review_required"] = bool(
        conflict or warnings or events or overloaded or not balanced
    )
    peaks = []
    if case:
        for index, j in enumerate(joints):
            samples = [
                (f["load"]["reactions"][index], f["seconds"])
                for f in frames
                if f["load"]["balanced"]
            ]
            if samples:
                peak, t = max(samples, key=lambda item: item[0]["effort"])
                peaks.append(
                    dict(
                        base=j.key,
                        effort=peak["effort"],
                        unit=peak["unit"],
                        seconds=t,
                        peak_force_n=max(math.hypot(*v["force_n"]) for v, _ in samples),
                    )
                )
    report = dict(
        peaks=peaks,
        summary=summary,
        scenario=data,
        blocks=[dict(address=key, kind=edit.blocks[key]["kind"]) for key in parts],
        fixed=sorted(fixed),
        joints=[vars(j) for j in joints],
        speed_violations=warnings,
        events=events,
        conflict=conflict,
        frames=frames,
        assumptions=[
            "Oriented catalogue boxes, full-width piston shafts, mating pairs excluded. Rotating event times are brackets.",
            "Constraint closure and static load estimates are sampled. Motion follows requested tracks even if speed limits are exceeded.",
            "Only declared masses contribute. Rigid support moments use a 1 m reference arm. No inertia, compliance or live physics.",
        ],
    )
    dump(out / "motion.json", report)
    if frames:
        from ._motion_view import replay

        replay(out, parts, report)
    return summary
