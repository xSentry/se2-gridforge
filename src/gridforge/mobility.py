"""Offline screening with local SDK ratings and explicit mission assumptions."""

import os
from collections import defaultdict
from itertools import pairwise
from math import ceil

from ._sdk import SDK, _read
from .catalog import fingerprint
from .engineering import analyze
from .logistics import screen
from .mounts import disconnected
from .rotation import DIRECTION


def _number(value, name, minimum=0):
    if type(value) not in (int, float) or not minimum <= value <= 1e15:
        raise ValueError(f"Expected {name} between {minimum} and 1e15")
    return value


def _ratings(sdk, kind, entry):
    """Use only the exact block's local definitions, never a similarly named sibling."""
    server = sdk.server(kind, entry)
    row = {}
    for path in sorted(server.parent.glob("*.def")):
        if not path.name.startswith(kind + "_"):
            continue
        # A definition suffix can have whitespace before the extension. Keep
        # the exact block prefix, including any trailing spaces in its key.
        name = path.stem.removeprefix(kind + "_").rstrip() + path.suffix
        if name == "ControllableSeatComponent.def":
            row["seat"] = True
        elif name.endswith("PowerableBlockDefinition.def"):
            use = _read(path).get("ConsumedResource") or {}
            row["load"] = row.get("load", 0) + _number(
                use.get("Amount", 0), "idle load"
            )
        elif name == "Battery_ResourceContainerInventoryDefinition.def":
            battery = _read(path)
            row["supply"] = _number(battery["MaxDischargeRate"], "rate")
            row["capacity"] = _number(battery["MaxCapacity"], "capacity")
        elif name == "ThrusterDefinition.def":
            motor = _read(path)
            if motor["ThrustClass"] != "Ion":
                raise ValueError(
                    f"Unsupported fuel model for {kind}. Use ion drives in vacuum"
                )
            row["force"] = _number(motor["ThrustPower"], "thrust", 1e-9)
            row["motor"] = _number(
                motor["ResourcesRequiredToThrust"], "drive demand", 1e-9
            )
        elif name == "GyroscopeDefinition.def":
            row["gyro"] = _number(_read(path)["MaxTorque"], "gyro torque")
        elif name == "WheelCornerModuleDefinition.def":
            wheel = _read(path)
            row["torque"] = _number(wheel["MaxTorque"], "wheel torque", 1e-9)
            row["motor"] = _number(
                wheel["PropulsionResourceConsumption"], "wheel demand", 1e-9
            )
            row["controller"] = wheel["PropulsionController"]
        elif name.endswith("WheelPropulsionControllerDefinition.def"):
            controller = _read(path)
            row["limit"] = _number(
                controller["PropulsionSpeedLimit"], "speed limit", 1e-9
            )
            row["driver"] = controller["Guid"]
    if "torque" in row and (
        not row["controller"] or row["controller"] != row.get("driver")
    ):
        raise ValueError(f"Missing matching wheel propulsion controller for {kind}")
    return row


def _blocker(plans, part, depth):
    """Full nozzle box, extending opposite thrust. Check neighbouring roots too."""
    direction = DIRECTION[part.forward]
    axis = abs(direction) - 1
    lo = list(part.lower)
    hi = [a + b for a, b in zip(lo, part.size)]
    if direction > 0:
        lo[axis], hi[axis] = lo[axis] - depth, lo[axis]
    else:
        lo[axis], hi[axis] = hi[axis], hi[axis] + depth
    for other in plans:
        for index, block in enumerate(other.parts):
            if all(
                a < d and a + n > c
                for a, n, c, d in zip(block.lower, block.size, lo, hi)
            ):
                return {"root": other.name, "index": index, "kind": block.kind}


def _flight(plans, devices, report, mass, gravity, speed, stop, exhaust):
    force = dict.fromkeys(DIRECTION, 0)
    issues = report["issues"]
    torque = sum(row.get("gyro", 0) for _, _, row in devices)
    if not torque:
        issues.append({"code": "gyro"})
    for i, part, row in devices:
        if "force" in row:
            hit = _blocker(plans, part, exhaust)
            if hit:
                issues.append({"code": "exhaust", "index": i, "blocker": hit})
            else:
                force[part.forward] += row["force"]
    acceleration = {key: f / mass for key, f in force.items()}
    acceleration["Up"] -= gravity
    acceleration["Down"] += gravity
    distance = {}
    for key, a in acceleration.items():
        # This is the braking direction, opposite to the velocity.
        distance[key] = speed**2 / (2 * a) if a > 0 else None
        if not force[key] or a <= 0:
            issues.append({"code": "thrust", "direction": key})
        elif distance[key] > stop:
            issues.append({"code": "braking", "direction": key})
    report["flight"] = {
        "thrust_n": force,
        "gyro_torque": torque,
        "net_m_s2": acceleration,
        "stop_m_by_braking_direction": distance,
        "exhaust_cells": exhaust,
    }


def _drive(devices, report, mass, gravity, speed, stop, radius, friction):
    axles = defaultdict(list)
    issues = report["issues"]
    wheels = [(i, p, r) for i, p, r in devices if "torque" in r]
    for i, p, r in wheels:
        x, y, z = (2 * a + n for a, n in zip(p.lower, p.size))
        axles[z].append((x, y, p.forward, p.up, p.kind))
        if speed > r["limit"]:
            issues.append({"code": "speed_limit", "index": i, "limit": r["limit"]})
    # Standard mirrored modules around a common chassis, Y up, nose toward -Z.
    stance = set()
    for z, pair in sorted(axles.items()):
        pair.sort()
        if (
            len(pair) != 2
            or pair[0][2:4] != ("Forward", "Up")
            or pair[1][2:4] != ("Backward", "Up")
            or pair[0][1] != pair[1][1]
            or pair[0][4] != pair[1][4]
        ):
            issues.append({"code": "wheel_pair", "z_cells": z / 2})
        else:
            stance.add((pair[0][0] + pair[1][0], pair[0][1], pair[0][4]))
    if len(stance) != 1 or len(axles) < 2:
        issues.append({"code": "stance"})
    positions = sorted(axles)
    if any((b - a) / 8 < 2 * radius for a, b in pairwise(positions)):
        issues.append({"code": "tyre_spacing"})
    torque = sum(row["torque"] for _, _, row in wheels)
    acceleration = min(torque / (radius * mass), friction * gravity)
    braking = speed**2 / (2 * acceleration) if acceleration > 0 else None
    if braking is None or braking > stop:
        issues.append({"code": "braking"})
    report["drive"] = {
        "wheels": len(wheels),
        "axles": len(axles),
        "radius_m": radius,
        "friction": friction,
        "torque": torque,
        "ideal_m_s2": acceleration,
        "ideal_stop_m": braking,
        "wheelbase_m": (max(axles) - min(axles)) / 8 if axles else None,
    }


def _return_trip(report, speed, plans, plan, checks):
    """Accelerate to speed, brake to rest, reverse and stop at the origin."""
    if "flight" in report:
        accel = report["flight"]["net_m_s2"]
        forward, reverse = accel["Forward"], accel["Backward"]
    else:
        forward = reverse = report["drive"]["ideal_m_s2"]
    if min(forward, reverse) <= 0:
        return
    out, back = speed / forward, speed / reverse
    far = speed * (out + back) / 2
    duration = 2 * (out + back)
    report["straight_trip"] = {
        "turnaround_m": far,
        "seconds": duration,
        "phases_s": {"accelerate": out, "brake": back, "reverse": back, "stop": out},
        "energy_at_full_load": duration * report["power"]["demand"],
    }
    if duration * report["power"]["demand"] > report["power"]["capacity"]:
        report["issues"].append({"code": "endurance"})

    # Sweep the entire occupied hull. Keep authored margins and door states.
    start = list(map(min, zip(*(b.lower for b in plan.parts))))
    high = [max(b.lower[i] + b.size[i] for b in plan.parts) for i in range(3)]
    end = start.copy()
    end[2] -= ceil(far * 4)
    sweep = {
        "name": "Accelerate, brake and return",
        "root": plan.name,
        "size": [b - a for a, b in zip(start, high)],
        "points": [start, end, start],
    }
    report["straight_trip"]["sweep"] = sweep
    if len(plans) > 1:
        result = analyze(plans, {"doors": checks.get("doors", []), "sweeps": [sweep]})
        report["issues"].extend(result["issues"])


def assess(
    plans,
    checks,
    mode,
    *,
    mass,
    gravity,
    speed,
    stop,
    root=None,
    sdk=None,
    exhaust=None,
    radius=None,
    friction=None,
    disable=(),
    auxiliary=0,
):
    """Return conditional estimates, never a native motion verdict."""
    location = sdk or os.environ.get("GRIDFORGE_SDK")
    if not location:
        raise ValueError("Supply --sdk or GRIDFORGE_SDK")
    source = SDK(location)
    plans = list(plans)
    choices = [p for p in plans if p.dynamic and (root is None or p.name == root)]
    if len(choices) != 1:
        raise ValueError("Select exactly one dynamic root using --root")
    plan = choices[0]
    for key, val in (("mass", mass), ("speed", speed), ("stop", stop)):
        _number(val, key, 1e-6)
    _number(auxiliary, "auxiliary")
    _number(gravity, "gravity", 1e-6 if mode == "drive" else 0)
    if mode == "flight":
        if (
            type(exhaust) is not int
            or exhaust < 1
            or radius is not None
            or friction is not None
        ):
            raise ValueError(
                "Flight requires --exhaust in positive cells and no wheel options"
            )
    elif mode == "drive":
        if exhaust is not None:
            raise ValueError("Drive requires positive gravity and no exhaust option")
        _number(radius, "tyre radius", 1e-6)
        _number(friction, "friction", 1e-6)
    else:
        raise ValueError("Choose flight or drive")
    if any(type(i) is not int or not 0 <= i < len(plan.parts) for i in disable) or len(
        set(disable)
    ) != len(disable):
        raise ValueError("Disable unique root-local placement indices")
    issues = []
    report = {
        "root": plan.name,
        "mode": mode,
        "catalog": fingerprint(plan.catalog),
        "build": plan.catalog.build,
        "loaded_kg": mass,
        "gravity_m_s2": gravity,
        "speed_m_s": speed,
        "max_stop_m": stop,
        "disabled": sorted(disable),
        "issues": issues,
        "assumptions": [
            "Offline estimate only. Full batteries, simultaneous rated motors, explicit SDK loads plus auxiliary.",
            "Loaded mass supplied by author. SDK forces, torque, speed and time interpreted in SI.",
            "No control simulation, native physics, battery state, network or component damage model.",
            (
                "Ion vacuum thrust along local forward, gravity along -Y, independent braking axes."
                if mode == "flight"
                else "Level ground, all wheels driven, ideal equal braking torque, no slip below traction cap. Steering and suspension untested."
            ),
        ],
    }
    engineering = analyze(plans, checks)
    issues.extend(engineering["issues"])
    report["logistics"] = network = screen([plan], sdk=location, disabled=disable)
    if network:
        issues.extend(network["issues"])
    if plan.progress:
        issues.append({"code": "unfinished"})
    missing = disconnected(plan)
    if missing:
        issues.append({"code": "mounts", "unreachable": sorted(missing)})
    ratings = {
        k: _ratings(source, k, plan.catalog[k])
        for k in sorted({p.kind for p in plan.parts})
    }
    devices = [
        (i, p, ratings[p.kind]) for i, p in enumerate(plan.parts) if i not in disable
    ]
    report["equipment"] = [
        {
            "index": i,
            "kind": p.kind,
            "forward": p.forward,
            "enabled": i not in disable,
            **{
                k: v
                for k, v in ratings[p.kind].items()
                if k not in ("controller", "driver")
            },
        }
        for i, p in enumerate(plan.parts)
        if ratings[p.kind]
    ]
    if not any(
        row.get("seat") and p.forward == "Forward" and p.up == "Up"
        for _, p, row in devices
    ):
        issues.append({"code": "control"})

    def total(key):
        return sum(row.get(key, 0) for _, _, row in devices)

    supply = total("supply")
    conversion = network["roots"][0]["converter_load"] if network else 0
    demand = total("load") + total("motor") + auxiliary + conversion
    capacity = total("capacity")
    report["power"] = {
        "supply": supply,
        "demand": demand,
        "auxiliary": auxiliary,
        "converter_load": conversion,
        "reserve": supply - demand,
        "capacity": capacity,
        "full_load_seconds": capacity / demand if demand and supply >= demand else None,
    }
    if supply <= 0 or capacity <= 0 or demand > supply:
        issues.append({"code": "battery"})
    if mode == "flight":
        _flight(plans, devices, report, mass, gravity, speed, stop, exhaust)
    else:
        _drive(devices, report, mass, gravity, speed, stop, radius, friction)
    if not issues:
        _return_trip(report, speed, plans, plan, checks)
    report["ok"] = not issues
    return report
