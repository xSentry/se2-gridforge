"""Offline screening with local SDK ratings and explicit mission assumptions."""

import os
from collections import defaultdict
from itertools import pairwise
from math import ceil

from ._sdk import SDK
from .catalog import fingerprint
from .engineering import analyze
from .logistics import screen
from .mounts import disconnected
from .operations import Reserves, armament, vertical_leg
from .rotation import DIRECTION
from .systems import Ratings, efficiency
from .systems import number as _number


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


def _flight(
    plans,
    devices,
    report,
    mass,
    gravity,
    speed,
    stop,
    exhaust,
    curves,
    density,
    end,
    margin,
):
    # A sum of linear ramps can bottom out between the two endpoints.
    lo, hi = sorted((density, end))
    samples = sorted(
        {lo, hi} | {x for curve in curves.values() for x in curve if lo < x < hi}
    )
    thrust = {sample: dict.fromkeys(DIRECTION, 0) for sample in samples}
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
                for sample in samples:
                    thrust[sample][part.forward] += row["force"] * efficiency(
                        curves[row["class"]], sample
                    )
    force = {key: min(row[key] for row in thrust.values()) for key in DIRECTION}
    if gravity and force["Up"] < mass * gravity * (1 + margin):
        issues.append(
            {"code": "lift_margin", "required_n": mass * gravity * (1 + margin)}
        )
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
        "density_samples": [{"density": x, "thrust_n": y} for x, y in thrust.items()],
        "lift_ratio": force["Up"] / (mass * gravity) if gravity else None,
        "hover_mass_kg": force["Up"] / gravity if gravity else None,
        "thrust_deficit_n": {
            key: max(0, mass * (speed**2 / (2 * stop) - a))
            for key, a in acceleration.items()
        },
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
    }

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


def _phases(rows, mode, gravity, density, seconds):
    if rows is None:
        rows = [{"seconds": seconds, "gravity": gravity, "density": density}]
    if not isinstance(rows, list) or not 1 <= len(rows) <= 64:
        raise ValueError("Supply 1 to 64 operating phases")
    result = []
    for i, phase in enumerate(rows):
        if not isinstance(phase, dict) or set(phase) - {
            "name",
            "gravity",
            "density",
            "end_density",
            "seconds",
            "solar",
            "wind",
            "rise_m",
        }:
            raise ValueError("Unexpected phase fields")
        if mode == "flight" and not {"gravity", "density"} <= phase.keys():
            raise ValueError("Declare gravity and density for each flight phase")
        name = phase.get("name", str(i + 1))
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Name each operating phase")
        g = _number(
            phase.get("gravity", gravity), "gravity", 1e-6 if mode == "drive" else 0
        )
        air = _number(phase.get("density", density), "air density", 0, 1)
        end = _number(phase.get("end_density", air), "end density", 0, 1)
        if mode == "flight" and result and result[-1]["end_density"] != air:
            raise ValueError("Join successive air densities with end_density")
        sun = _number(phase.get("solar", 0), "solar factor", 0, 1)
        wind = _number(phase.get("wind", 0), "wind factor", 0, 1)
        rise = _number(phase.get("rise_m", 0), "vertical travel", -1e9, 1e9)
        duration = _number(phase.get("seconds"), "phase seconds", 1e-6, 1e9)
        if rise and mode != "flight":
            raise ValueError("Vertical legs require flight")
        if wind and min(air, end) <= 0:
            raise ValueError("A wind scenario requires air")
        result.append(
            {
                "name": name,
                "gravity": g,
                "density": air,
                "end_density": end,
                "solar": sun,
                "wind": wind,
                "rise_m": rise,
                "seconds": duration,
            }
        )
    return result


def assess(
    plans,
    checks,
    mode,
    *,
    mass=None,
    gravity=0,
    speed=None,
    stop=None,
    root=None,
    sdk=None,
    exhaust=None,
    radius=None,
    friction=None,
    disable=(),
    auxiliary=0,
    density=0,
    seconds=1,
    charge=1,
    hydrogen=0,
    stock=None,
    sectors=(),
    clearance=25,
    phases=None,
    margin=0,
    end_charge=0,
    end_hydrogen=0,
    ammo_per_mount=1,
):
    """Estimate a stationary shift, flight or drive, carrying reserves between phases."""
    location = sdk or os.environ.get("GRIDFORGE_SDK")
    if not location:
        raise ValueError("Supply --sdk or GRIDFORGE_SDK")
    ratings = Ratings(SDK(location))
    plans = list(plans)
    choices = [
        p
        for p in plans
        if (p.dynamic or mode == "station") and (root is None or p.name == root)
    ]
    if len(choices) != 1:
        raise ValueError("Select exactly one eligible root using --root")
    plan = choices[0]
    if mode not in ("flight", "drive", "station"):
        raise ValueError("Choose flight, drive or station")
    if mode != "station":
        for key, val in (("mass", mass), ("speed", speed), ("stop", stop)):
            _number(val, key, 1e-6)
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
            raise ValueError("Drive does not use exhaust")
        _number(radius, "tyre radius", 1e-6)
        _number(friction, "friction", 1e-6)
    elif any(x is not None for x in (radius, friction, mass, speed, stop, exhaust)):
        raise ValueError("Station checks do not use motion parameters")
    if (
        not isinstance(disable, (list, tuple))
        or any(type(i) is not int or not 0 <= i < len(plan.parts) for i in disable)
        or len(set(disable)) != len(disable)
    ):
        raise ValueError("Disable unique root-local placement indices")
    if stock is None:
        stock = {}
    if not isinstance(stock, dict) or any(
        not isinstance(k, str) or type(v) is not int or not 0 <= v <= 10**12
        for k, v in stock.items()
    ):
        raise ValueError("Supply whole nonnegative stock counts by SDK item name")
    _number(auxiliary, "auxiliary")
    _number(margin, "lift margin", 0, 10)
    _number(end_charge, "battery reserve fraction", 0, 1)
    _number(end_hydrogen, "tank reserve fraction", 0, 1)
    profile = _phases(phases, mode, gravity, density, seconds)
    issues = []
    report = {
        "root": plan.name,
        "mode": mode,
        "catalog": fingerprint(plan.catalog),
        "build": plan.catalog.build,
        "loaded_kg": mass,
        "gravity_m_s2": profile[0]["gravity"],
        "speed_m_s": speed,
        "max_stop_m": stop,
        "disabled": sorted(disable),
        "issues": issues,
        "phases": [],
        "stock": stock,
        "assumptions": [
            "Static SDK estimates. Declared mass includes supplies and payload.",
            "Simultaneous rated motors and converters, stated solar and wind availability. Include unlisted loads in auxiliary.",
            "No live inventory, power switching, drag, attitude control, terrain, targeting or firing simulation.",
            "Weapons use cardinal centre lines and a declared stock of ammunition items per mount. Check turret sweep, reload and protected lanes separately.",
            (
                "Local forward thrust, fixed upright attitude. Piecewise linear density response, gravity along -Y."
                if mode == "flight"
                else "Level ground and equal ideal braking torque."
                if mode == "drive"
                else "Stationary load case."
            ),
        ],
    }
    engineering = analyze(plans, checks, sdk=location)
    issues.extend(engineering["issues"])
    report["logistics"] = network = screen([plan], sdk=location, disabled=disable)
    if network:
        issues.extend(network["issues"])
    if plan.progress:
        issues.append({"code": "unfinished"})
    missing = disconnected(plan)
    if missing:
        issues.append({"code": "mounts", "unreachable": sorted(missing)})
    try:
        table = {
            k: ratings.equipment(k, plan.catalog[k])
            for k in sorted({p.kind for p in plan.parts})
        }
        devices = [
            (i, p, table[p.kind]) for i, p in enumerate(plan.parts) if i not in disable
        ]
        families = {r["class"] for _, _, r in devices if "class" in r}
        curves = {}
        if mode == "flight":
            for family in families:
                curves[family] = ratings.curve(family)
    except (TypeError, KeyError, AttributeError, StopIteration) as error:
        raise ValueError(f"Incomplete SDK operating data: {error}") from error
    report["equipment"] = [
        {
            "index": i,
            "kind": p.kind,
            "forward": p.forward,
            "enabled": i not in disable,
            **{
                k: v
                for k, v in table[p.kind].items()
                if k not in ("controller", "driver")
            },
        }
        for i, p in enumerate(plan.parts)
        if table[p.kind]
    ]
    if mode != "station" and not any(
        r.get("seat") and p.forward == "Forward" and p.up == "Up" for _, p, r in devices
    ):
        issues.append({"code": "control"})
    if mode == "station" and plan.dynamic:
        raise ValueError("Station checks require a static root")
    stock_types = {r[k] for r in table.values() for k in ("ammo", "fuel") if k in r}
    if any("gas_output" in r for r in table.values()):
        stock_types.add("OreIce")
    for item in sorted(set(stock) - stock_types):
        issues.append({"code": "unrecognised_stock", "item": item})
    report["armament"] = armament(
        plans, devices, stock, sectors, clearance, issues, ammo_per_mount=ammo_per_mount
    )
    conversion = network["roots"][0]["converter_load"] if network else 0
    stores = Reserves(devices, stock, charge, hydrogen, conversion, auxiliary)
    for phase in profile:
        result = {**phase, "issues": []}
        failures = result["issues"]
        g = phase["gravity"]
        if mode == "flight":
            _flight(
                plans,
                devices,
                result,
                mass,
                g,
                speed,
                stop,
                exhaust,
                curves,
                phase["density"],
                phase["end_density"],
                margin,
            )
            vertical_leg(
                result["flight"], phase["rise_m"], speed, phase["seconds"], failures
            )
        elif mode == "drive":
            _drive(devices, result, mass, g, speed, stop, radius, friction)
        duration = phase["seconds"]
        if mode != "station" and phases is None and not failures:
            _return_trip(result, speed, plans, plan, checks)
            duration = max(duration, result["straight_trip"]["seconds"])
        if plan.dynamic and phase["wind"]:
            failures.append({"code": "mobile_wind"})
        result["budget_seconds"] = duration
        power, gas = stores.phase(
            duration, phase["solar"], 0 if plan.dynamic else phase["wind"], failures
        )
        result.update(power=power, hydrogen=gas)
        if "straight_trip" in result:
            result["straight_trip"]["energy_at_full_load"] = (
                result["straight_trip"]["seconds"] * power["demand"]
            )
        report["phases"].append(result)
        issues.extend(
            failures
            if len(profile) == 1
            else [dict(x, phase=phase["name"]) for x in failures]
        )
    if len(profile) == 1:
        for key in ("power", "flight", "drive", "straight_trip", "hydrogen"):
            if key in result:
                report[key] = result[key]
    for code, remaining, capacity, fraction in (
        ("battery_reserve", stores.battery, stores.total["capacity"], end_charge),
        ("hydrogen_reserve", stores.gas, stores.total["tank"], end_hydrogen),
    ):
        if fraction and (not capacity or remaining < capacity * fraction):
            issues.append(
                {"code": code, "remaining": remaining, "required_fraction": fraction}
            )
    report["ok"] = not issues
    return report
