"""Mission budgets in SDK units and coarse game-block firing clearances."""

from collections import Counter
from math import sqrt

from .rotation import DIRECTION
from .systems import number


def _blocked(plans, part, direction, distance):
    """Trace a central axis out of the weapon box, including grazing cells."""
    axis = abs(direction) - 1
    sign = 1 if direction > 0 else -1
    centre = [a + (n - 1) / 2 for a, n in zip(part.lower, part.size)]
    start = centre[axis] + sign * part.size[axis] / 2
    end = start + sign * distance * 4
    low, high = sorted((start, end))
    hits = []
    for root in plans:
        for i, b in enumerate(root.parts):
            if b is part:
                continue
            if any(
                not (a - 0.5 <= centre[j] <= a + n - 0.5)
                for j, (a, n) in enumerate(zip(b.lower, b.size))
                if j != axis
            ):
                continue
            lo = b.lower[axis] - 0.5
            hi = lo + b.size[axis]
            if lo < high and hi > low:
                hits.append(
                    (max(0, lo - start if sign > 0 else start - hi), root.name, i)
                )
    if hits:
        cells, root, index = min(hits)
        return {"root": root, "index": index, "distance_m": cells / 4}


def armament(plans, devices, stock, sectors, distance, issues, *, ammo_per_mount=1):
    if not isinstance(sectors, (list, tuple)) or any(
        not isinstance(d, str) or d not in DIRECTION for d in sectors
    ):
        raise ValueError("Request coverage with grid direction names")
    if len(set(sectors)) != len(sectors):
        raise ValueError("Duplicate sector")
    number(distance, "clearance in metres", 0.25)
    if type(ammo_per_mount) is not int or ammo_per_mount < 1:
        raise ValueError("Supply at least one ammunition item per weapon")
    coverage = {key: [] for key in DIRECTION}
    weapons = []
    need = Counter()
    for i, part, row in devices:
        if "ammo" not in row:
            continue
        ammo = row["ammo"]
        need[ammo] += ammo_per_mount
        ready = need[ammo] <= stock.get(ammo, 0)
        if not ready:
            issues.append({"code": "ammunition", "index": i, "item": ammo})
        turret = "range_m" in row
        in_range = not turret or row["range_m"] >= distance
        clear = []
        blocked = {}
        for name, direction in DIRECTION.items():
            if turret:
                up = DIRECTION[part.up]
                angle = 90 if direction == up else -90 if direction == -up else 0
                if not row["min_elevation"] <= angle <= row["max_elevation"]:
                    continue
            elif name != part.forward:
                continue
            hit = _blocked(plans, part, direction, distance)
            if hit:
                blocked[name] = hit
            else:
                clear.append(name)
                if ready and in_range:
                    coverage[name].append(i)
        if not in_range:
            issues.append(
                {"code": "weapon_range", "index": i, "range_m": row["range_m"]}
            )
        if not clear:
            issues.append({"code": "obstructed_weapon", "index": i})
        weapons.append(
            {
                "index": i,
                "item": ammo,
                "ready": ready and in_range and bool(clear),
                "reload_from_cargo": max(0, ammo_per_mount - row["ammo_slots"]),
                "clear": clear,
                "blocked": blocked,
                "mount": "turret" if turret else "fixed",
                "auto_range_m": row.get("range_m"),
            }
        )
    for sector in sectors:
        if not coverage[sector]:
            issues.append({"code": "coverage", "direction": sector})
    return {
        "weapons": weapons,
        "minimum_stock": dict(need),
        "coverage": coverage,
        "clearance_m": distance,
    }


def vertical_leg(flight, rise, speed, seconds, issues):
    """Rest-to-rest vertical run, limited by acceleration, braking and speed."""
    if not rise:
        return
    net = flight["net_m_s2"]
    if min(net["Up"], net["Down"]) <= 0:
        return
    inverse = 1 / net["Up"] + 1 / net["Down"]
    peak = min(speed, sqrt(2 * abs(rise) / inverse))
    duration = abs(rise) / peak + peak * inverse / 2
    flight.update(rise_m=rise, minimum_vertical_seconds=duration)
    if seconds < duration:
        issues.append({"code": "vertical_time", "minimum_s": duration})


class Reserves:
    """Carry stored energy and stock between successive mission phases."""

    def __init__(self, devices, stock, charge, hydrogen, converter, auxiliary):
        self.total = Counter()
        reactors_by_fuel = {}
        for _, _, row in devices:
            for key in (
                "motor",
                "load",
                "tank",
                "discharge",
                "gas_rate",
                "gas_output",
                "supply",
                "capacity",
                "charge_limit",
                "solar",
                "wind",
            ):
                self.total[key] += row.get(key, 0)
            if "gas_per_ice" in row:
                self.total["yield"] = min(
                    self.total.get("yield", row["gas_per_ice"]), row["gas_per_ice"]
                )
            if "fuel" in row:
                fuel = row["fuel"]
                reactors_by_fuel.setdefault(fuel, []).append(row)
        # Distribute whole items before dispatch. One item cannot run two reactors.
        self.units = []
        for fuel, reactors in sorted(reactors_by_fuel.items()):
            count = stock.get(fuel, 0)
            for i, unit in enumerate(sorted(reactors, key=lambda r: r["fuel_slots"])):
                remaining = len(reactors) - i
                share = min(unit["fuel_slots"], (count + remaining - 1) // remaining)
                count -= share
                self.units.append(
                    (fuel, unit["reactor"], share * unit["energy_per_item"])
                )
        self.battery = self.total["capacity"] * number(charge, "initial charge", 0, 1)
        self.gas = self.total["tank"] * number(hydrogen, "initial tank fill", 0, 1)
        self.ice = stock.get("OreIce", 0)
        self.converter = converter
        self.auxiliary = auxiliary

    def phase(self, seconds, solar, wind, issues):
        t = self.total
        sun = t["solar"] * solar
        turbine = t["wind"] * wind
        demand = t["load"] + t["motor"] + self.converter + self.auxiliary
        remaining = demand - sun - turbine
        nuclear = 0
        available = 0
        fuel_left = Counter()
        for i, (fuel, output, energy) in enumerate(self.units):
            # Uniform dispatch across the phase. Never assume a reload from cargo.
            rate = min(output, energy / seconds)
            available += rate
            used = max(0, min(remaining, rate))
            energy = max(0, energy - used * seconds)
            self.units[i] = (fuel, output, energy)
            fuel_left[fuel] += energy
            remaining -= used
            nuclear += used
        supply = t["supply"] + sun + turbine + available
        start = self.battery
        if supply <= 0 or remaining > t["supply"] + 1e-8:
            issues.append({"code": "battery", "deficit": max(0, demand - supply)})
        if remaining * seconds > start + 1e-8:
            issues.append(
                {"code": "endurance", "shortfall": remaining * seconds - start}
            )
        self.battery = min(
            t["capacity"], max(0, start - max(remaining, -t["charge_limit"]) * seconds)
        )
        power = {
            "supply": supply,
            "demand": demand,
            "auxiliary": self.auxiliary,
            "converter_load": self.converter,
            "reserve": supply - demand,
            "capacity": t["capacity"],
            "solar": sun,
            "wind": turbine,
            "reactor": nuclear,
            "remaining_fuel_energy": dict(fuel_left),
            "stored_before": start,
            "stored_after": self.battery,
            "net_battery_draw": (start - self.battery) / seconds,
            "full_load_seconds": start / remaining
            if not nuclear and 0 < remaining <= t["supply"]
            else None,
        }
        gas_rate = t["gas_rate"]
        if gas_rate and not t["tank"]:
            issues.append({"code": "hydrogen_storage"})
        before = self.gas
        made = min(gas_rate, t["gas_output"], self.ice * t["yield"] / seconds)
        if made:
            self.ice = max(0, self.ice - made * seconds / t["yield"])
        draw = gas_rate - made
        if draw > t["discharge"]:
            issues.append({"code": "hydrogen_rate", "deficit": draw - t["discharge"]})
        if draw * seconds > before + 1e-8:
            issues.append(
                {"code": "hydrogen_endurance", "shortfall": draw * seconds - before}
            )
        self.gas = max(0, before - draw * seconds)
        gas = {
            "demand": gas_rate,
            "generated": made,
            "stored_before": before,
            "stored_after": self.gas,
            "capacity": t["tank"],
            "discharge_limit": t["discharge"],
            "ice_left": self.ice,
        }
        return power, gas
