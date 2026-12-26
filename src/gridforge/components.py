"""Parametric construction patterns. Origins are minimum corners in 25 cm cells."""

from random import Random

from .export import identifier, validate_roots
from .patterns import GLASS, RAIL
from .plan import CUBE, DOOR, FLOOR, LIGHT, PAINTS, WALL, Plan, PlanError
from .vehicle import axle


def _count(label, value, low, high, at):
    if type(value) is not int or not low <= value <= high:
        raise PlanError(
            "constraint",
            f"Use {low} to {high} for {label}",
            parameter=label,
            at=at,
            minimum=low,
            maximum=high,
        )


def bay(plan, x, y, z, *, finish="wall", rear=False, paint="Steel"):
    """Build a 10-cell facade segment. z is the interior boundary plane."""
    panels = {"window": GLASS, "door": DOOR, "wall": WALL}
    if not isinstance(finish, str) or finish not in panels or type(rear) is not bool:
        raise PlanError(
            "constraint", "Choose wall, window or door and boolean rear", at=(x, y, z)
        )
    depth = 2 if finish == "door" else 1
    lower_z = z if rear else z - depth
    index = len(plan.parts)
    pose = "S" if rear else "N"
    plan.put(panels[finish], x, y, lower_z, paint, pose)
    if finish == "door":
        # Explicit test aperture is narrower than the prefab's solid bounds.
        return {
            "root": plan.name,
            "index": index,
            "lower": [x + 3, y, lower_z],
            "size": [4, 8, 2],
            "open": True,
        }
    return None


def service_core(
    plan,
    x,
    y,
    z,
    *,
    bays=4,
    depth=3,
    entrance=1,
    exit_bay=1,
    paint="Amber",
    mirrored=False,
):
    """Build over an existing level deck. Return checks for ingress, work and egress."""
    origin = (x, y, z)
    _count("bays", bays, 3, 10, origin)
    _count("depth", depth, 3, 10, origin)
    _count("entrance", entrance, 1, bays - 2, (x, y, z - 2))
    _count("exit_bay", exit_bay, 1, bays - 2, (x, y, z + 10 * depth))
    if type(mirrored) is not bool:
        raise PlanError("constraint", "Use a boolean mirrored flag", at=origin)
    right, back = x + 10 * bays, z + 10 * depth
    doors = []
    for i in range(bays):
        bx = x + i * 10
        for rear, gate, boundary in ((False, entrance, z), (True, exit_bay, back)):
            finish = "door" if i == gate else "wall" if rear else "window"
            aperture = bay(
                plan,
                bx,
                y,
                boundary,
                finish=finish,
                rear=rear,
                paint=paint if i == gate else "Steel",
            )
            if aperture:
                doors.append(aperture)
        # Glass blocks reject inward lamps. Mount these on the overhead deck.
        plan.put(LIGHT, bx + 4, y + 9, z, "Steel", "S" if i == entrance else "D")
        plan.put(LIGHT, bx + 4, y + 9, back - 1, "Steel")
    for bz in range(z, back, 10):
        plan.put(WALL, x - 1, y, bz, paint, "W")
        plan.put(WALL, right, y, bz, paint, "E")
    plan.deck(x, y + 10, z, bays, depth)
    # The panel and status display share one wall facing the operator.
    face = "W" if mirrored else "E"
    panel = right - 1 if mirrored else x
    work = right - 6 if mirrored else x + 3
    plan.put("LCDWide150", panel, y + 3, z + 3, "Steel", face)
    plan.put("ControlPanel25", panel, y + 5, z + 9, paint, face)
    battery, cargo = (right - 8, x + 2) if mirrored else (x + 2, right - 8)
    plan.put("Battery150", battery, y, back - 8, "Steel")
    # Two accessible stores share opposed large ports along the back wall.
    for dx in (0, 6 if mirrored else -6):
        plan.put("CargoContainer150", cargo + dx, y, back - 8, paint, "E")
    entry, leave = x + 10 * entrance + 3, x + 10 * exit_bay + 3
    points = [
        [entry, y, z - 8],
        [entry, y, z - 2],
        [work, y, z + 8],
        [battery + 1, y, back - 13],
        [cargo + 1, y, back - 13],
        [leave, y, back],
        [leave, y, back + 5],
    ]
    return {
        "doors": doors,
        "routes": [
            {
                "name": "Approach, panel, power, storage and exit",
                "points": points,
                "size": [3, 8, 3],
                "step": 0,
            }
        ],
        "clearance": [
            {
                "name": "Operator",
                "lower": points[2],
                "size": [3, 8, 3],
                "eye": [work + 1, y + 6, z + 9],
                "target": [panel, y + 5, z + 9],
                "reach": 8,
            },
            {"name": "Battery service", "lower": points[3][:], "size": [3, 8, 3]},
            {"name": "Stock access", "lower": points[4][:], "size": [3, 8, 3]},
        ],
    }


def stairs(plan, x, y, z, *, width=1, paint="Steel"):
    """Rise towards +Z. Tie the landing to an adjacent upper floor."""
    _count("width", width, 1, 8, (x, y, z))
    for i in range(width):
        plan.put("Stairs500", x + 10 * i, y, z, paint)
    plan.deck(x, y + 10, z + 20, width, 1, paint)
    plan.put(RAIL, x, y + 11, z + 20, paint)
    return {
        "name": "Upper landing beside guard rail",
        "lower": [x + 1, y + 11, z + 20],
        "size": [10 * width - 1, 8, 10],
    }


def landing_pad(plan, x, y, z, *, tiles=5, paint="Amber"):
    """Mark a square touchdown area and return its vertical clearance volume."""
    _count("pad", tiles, 3, 10, (x, y, z))
    for i in range(tiles):
        for j in range(tiles):
            edge = min(i, j, tiles - 1 - i, tiles - 1 - j) == 0
            plan.put(FLOOR, x + 10 * i, y - 1, z + 10 * j, paint if edge else "Coal")
    span = tiles * 10
    for px in (x, x + span - 2):
        for pz in (z, z + span - 2):
            plan.put(CUBE, px, y, pz, "Steel")
            plan.put(
                LIGHT,
                px,
                y + 1,
                pz + 2 if pz == z else pz - 1,
                paint,
                "S" if pz == z else "N",
            )
    return {
        "name": "Touchdown",
        "lower": [x + 4, y, z + 4],
        "size": [span - 8, 40, span - 8],
    }


def chassis(plan, x, y, z, *, axles=2, paint="Coal"):
    """Place a 10-cell-wide powered-wheel frame about x with its nose at z."""
    _count("axles", axles, 2, 3, (x, y, z))
    if not plan.dynamic:
        raise PlanError("constraint", "Use a dynamic root for a chassis", at=(x, y, z))
    length = 16 if axles == 2 else 22
    for dz in range(0, length, 2):
        for dx in range(-5, 5, 2):
            plan.put(CUBE, x + dx, y, z + dz, paint)
    for dz in (2, 12) if axles == 2 else (2, 10, 18):
        axle(plan, x, y, z + dz, paint)
    return length


def rover(plan, x, y, z, *, axles=2, paint="Amber"):
    """Populate a cab, battery, cargo and paired lights over the frame."""
    length = chassis(plan, x, y, z, axles=axles)
    plan.put("Cockpit150", x - 3, y + 2, z, paint)
    plan.put("Battery150", x - 3, y + 2, z + length - 4, "Steel", "D")
    # Align both large ports with the cab. Leave the sides clear for access.
    for dz in range(6, length - 4, 6):
        plan.put("CargoContainer150", x - 3, y + 2, z + dz, paint, "S")
    for dx in (-5, 3):
        plan.put("Gyroscope50", x + dx, y + 2, z + 4)
        plan.put(CUBE, x + dx, y + 2, z, paint)
        plan.put("Spotlight50", x + dx, y + 2, z - 2, "Steel")
    return length


def parking(plan, x, y, z, *, axles=2, paint="Amber", travel=30):
    """Place a parked rover above a deck and reserve a straight wheel envelope."""
    _count("travel", travel, 1, 200, (x, y, z))
    length = rover(plan, x, y + 3, z, axles=axles, paint=paint)
    return {
        "name": "Roll out",
        "root": plan.name,
        "points": [[x - 10, y, z - 3], [x - 10, y, z - 3 - travel]],
        "size": [20, 14, length + 5],
    }


def _ratings(plans, ratings):
    if not isinstance(ratings, dict):
        raise ValueError("ratings must map exact prefab keys to a supply or load")
    result = []
    for kind, spec in ratings.items():
        if not isinstance(spec, dict) or set(spec) not in ({"supply"}, {"load"}):
            raise ValueError(f"Declare one supply or load for {kind}")
        value = next(iter(spec.values()))
        if type(value) not in (int, float) or not 0 <= value <= 1e308:
            raise ValueError(f"Invalid rating for {kind}")
        placements = [
            {"root": p.name, "index": i, **spec}
            for p in plans
            for i, part in enumerate(p.parts)
            if part.kind == kind
        ]
        if not placements:
            raise ValueError(f"No matching placements for rating {kind!r}")
        result.extend(placements)
    return result


def industrial(
    name,
    *,
    catalog=None,
    seed=0,
    bays=4,
    depth=3,
    pad=5,
    axles=2,
    paint=None,
    ratings=None,
):
    """Compose a shared-frame site and optional rover with machine-readable checks."""
    identifier(name)
    if type(seed) is not int:
        raise ValueError("Use an integer seed")
    _count("bays", bays, 3, 10, (0, 0, 0))
    _count("depth", depth, 3, 10, (0, 0, 0))
    _count("pad", pad, 3, 10, (10 * bays + 10, 0, -20))
    if type(axles) is not int or axles not in (0, 2, 3):
        raise PlanError(
            "constraint", "Choose 0, 2 or 3 axles", at=(-35, 0, 0), choices=[0, 2, 3]
        )
    rng = Random(seed)
    accent = rng.choice(("Amber", "Red", "Violet", "Oxide"))
    if paint is not None:
        if paint not in PAINTS:
            raise PlanError("paint", "Choose a runtime colour", choices=PAINTS)
        accent = paint
    site = Plan(name, catalog=catalog)
    plans = [site]
    site.deck(-20, -1, -20, bays + 3, depth + 4, "Steel")
    entrance, exit_bay = rng.randrange(1, bays - 1), rng.randrange(1, bays - 1)
    checks = service_core(
        site,
        0,
        0,
        0,
        bays=bays,
        depth=depth,
        entrance=entrance,
        exit_bay=exit_bay,
        paint=accent,
        mirrored=bool(rng.randrange(2)),
    )
    checks["clearance"].append(stairs(site, -20, 0, 0, paint=accent))
    site.deck(-10, 10, 20, 1, 1)
    east = 10 * bays + 10
    checks["clearance"].append(landing_pad(site, east, 0, -20, tiles=pad, paint=accent))
    start = checks["routes"][0]["points"][0]
    checks["routes"].append(
        {"name": "Pad to gate", "points": [[east + 6, 0, -10], start[:]]}
    )
    if axles:
        site.deck(-50, -1, -50, 3, 7)
        vehicle = Plan(name + "Rover", catalog=catalog, dynamic=True)
        plans.append(vehicle)
        checks["sweeps"] = [
            parking(
                vehicle, -35, 0, -8 if axles == 2 else -11, axles=axles, paint=accent
            )
        ]
        checks["routes"].append(
            {
                "name": "Driver and tailgate access",
                "points": [start[:], [-25, 0, -8], [-25, 0, 15], [-36, 0, 15]],
            }
        )
    if ratings is not None:
        checks["power"] = _ratings(plans, ratings)
    validate_roots(plans, isolated=True)
    return plans, checks
