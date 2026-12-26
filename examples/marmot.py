"""Marmot six-wheel hydrogen tender and three early proportions.

From a service gantry line up the aft coupling, lift the battery from
above, withdraw and drive out toward -Z. Work zones and a straight sweep
are declared. The service gantry, driver entry, road contact, transfer and
actual movement are untested. Only the final study has a service network.
"""

import argparse
import json
from pathlib import Path

from gridforge import CUBE, Plan
from gridforge.comparison import compare
from gridforge.engineering import analyze
from gridforge.mounts import disconnected
from gridforge.project import document


def tender(name="Marmot", catalog=None):
    p = Plan("Marmot", dynamic=True, catalog=catalog)
    put = p.put
    coal, amber, chalk, steel = "Coal", "Amber", "Chalk", "Steel"
    slope = "ArmorSlopeLight50"
    half = "ArmorHalfLight50"
    ramp = "ArmorHalfLongSlope50Light"

    def both(x, y, z, color=coal, kind=CUBE, pose="N", mirror=None):
        """Mirror two-cell-wide modules across the plane X = -0.5."""
        put(kind, x, y, z, color, pose)
        put(kind, -2 - x, y, z, color, mirror or pose)

    def bed(x, y, z, n, m, color=coal):
        for i in range(x, x + n, 2):
            for j in range(z, z + m, 2):
                put(CUBE, i, y, j, color)

    if name != "Marmot":
        bed(-5, 0, -2, 10, 40)
    for z in (4, 20, 32):
        both(5, 0, z, coal, "WheelCornerModule250", "S", "N")
    rear = 42 if name == "Marmot" else 40
    checks = {
        "clearance": [
            {
                "name": "rear operator approach",
                "lower": [-2, -3, rear],
                "size": [4, 8, 12],
            }
        ]
    }
    if name != "Marmot":
        put("Battery150", -3, 2, 10, steel, "U")
        if name == "Perch":
            bed(-5, 2, -2, 10, 10, steel)
            put("Cockpit150", -3, 4, 4, amber)
            put("HydrogenTank500", -5, 2, 14, chalk, "D")
        elif name == "Pylon":
            put("Cockpit150", -3, 2, -2, amber)
            put("HydrogenTank500", -5, 2, 22, chalk)
        elif name == "Saddle":
            put("Cockpit150", -3, 2, -2, amber)
            put("HydrogenTank500", -5, 2, 16, chalk, "D")
        else:
            raise ValueError(name)
        return p, checks

    # Keep a full-width path from the cockpit floor through the ice hold
    # to the coupling. The tank cannot serve as a pass-through conveyor.
    put("ConveyorCurve200", -3, 0, 0, steel, "S")
    put("ConveyorAdaptorStraight250", -3, 0, 8, steel)
    put("CargoContainer150", -3, 0, 18, steel)
    for z in (24, 26):
        put("ConveyorShort150", -3, 0, z, steel)
    put("ConveyorStraight250", -3, 0, 28, steel)
    put("Connector150", -3, 0, 38, amber, "S")
    put("Battery150", -3, 6, 38, steel, "U")
    # The adaptor's upper tap feeds the generator at the back of the cab.
    # A reducer meets the tank's forward socket above the chassis.
    for y in (6, 8):
        put("ConveyorStraight50", -1, y, 12, steel, "U")
    put("ConveyorNodeJunction50", -1, 10, 12, amber)
    put("O2H2Generator150", -3, 8, 8, steel)
    put("ConveyorStraight50", -1, 10, 14, steel)
    put("ConveyorAdaptorEnd150", -3, 8, 16, amber)
    put("HydrogenTank500", -5, 6, 18, chalk, "D")
    for z in range(0, 40, 2):
        both(3, 0, z)
        if z < 12 or z >= 16:
            both(3, 2, z)
            both(3, 4, z)
    # Push the glass above the tyre crown, then turn the brow over it.
    put("Cockpit150", -3, 8, 0, coal)
    for y in (0, 2, 4, 6):
        bed(-5, y, -2, 10, 2, amber if y == 6 else coal)
    for z in range(0, 10, 2):
        both(3, 6, z, amber)
    bed(-3, 6, 8, 6, 4)
    for y in (8, 10, 12):
        color = coal if y == 10 else amber
        bed(-5, y, 6, 10, 2, color)
        both(3, y, 8, color)
    for x in range(-5, 5, 2):
        for z in range(0, 8, 2):
            put(half, x, 14, z, amber, "D")
        put(ramp, x, 14, 8, amber, "S")
    for z in range(0, 6, 2):
        both(3, 8, z, coal)
        if z >= 4:
            both(3, 10, z, coal)
            both(3, 12, z, coal)
    both(3, 10, 2, coal, slope, "S")
    both(3, 12, 2, coal, slope, "Backward_Down")
    for x in range(-5, 5, 2):
        put("CornerLight50", x, 14, -1, steel)
    both(1, 15, 3, coal, "Spotlight50")
    both(1, 15, 5, coal, slope)
    # Double bumper and central dark grille.
    bed(-5, 0, -4, 10, 2, coal)
    bed(-3, 2, -4, 6, 2, steel)
    both(3, 2, -4, coal, "Spotlight50")
    for y in (4, 6):
        bed(-3, y, -4, 6, 2, coal)
        both(3, y, -4, amber)
    for x in range(-5, 5, 2):
        put(slope, x, 8, -2, amber, "S")
        put(half, x, 0, -5, coal)
    for x in range(-3, 3):
        for y in (4, 6):
            put("DetailingSlope25", x, y, -5, coal, "S")
    both(5, 2, -4, coal, "Spotlight50")
    both(5, 0, -5, amber, half)
    both(3, 4, -5, amber, half)
    both(3, 6, -5, amber, half)
    both(5, 4, -4, amber)
    both(5, 6, -4, amber, slope, "S")
    both(5, 0, -4, coal)
    both(5, 2, -2, coal)
    both(5, 4, -2, amber)
    both(5, 6, -2, amber)
    both(5, 8, -2, amber, slope, "S")
    # Thin mudguards sit above the swept wheels. The mount boxes alone
    # miss most of the tyre, especially under compression.
    for x in (5, 7, 9, 11):
        color = amber if x in (5, 11) else coal
        trim = max(0, x - 7)
        for z in range(trim, 12 - trim, 2):
            both(x, 9, z, amber, half, "D")
        if x > 5:
            both(x, 9, -2 + trim, amber, ramp)
        both(x, 9, 12 - trim, amber, ramp, "S")
        # Pull the outer lip in toward the two straps.
        trim = max(0, x - 7)
        for z in range(20 + trim, 36 - trim, 2):
            both(x, 9, z, color, half, "D")
        both(x, 9, 18 + trim, color, ramp)
        both(x, 9, 36 - trim, color, ramp, "S")
        if x in (5, 7, 9):
            edge = 2 if x == 9 else 0
            for z in range(2 + edge, 10 - edge, 2):
                both(x, 10, z, amber if x < 9 else coal, half, "D")
            both(x, 10, edge, amber, ramp)
            both(x, 10, 10 - edge, amber, ramp, "S")
    for z in range(6, 10, 2):
        both(5, 11, z, amber, slope, "W", "E")
    # Two hoops tie the fenders to the tank and bound the rub rails.
    for z in range(20, 36, 2):
        if z in (20, 32):
            both(5, 10, z, coal)
            both(5, 12, z, coal)
            both(5, 14, z, coal)
            both(5, 16, z, coal, ramp, "E", "W")
            for x in range(-5, 5, 2):
                put(half, x, 16, z, coal, "D")
            both(7, 10, z, amber, slope, "W", "E")
        else:
            both(5, 10, z, amber, slope, "W", "E")
    for z in range(22, 32, 2):
        both(7, 10, z, coal)
        both(9, 10, z, amber, ramp, "E", "W")
    # Service rack, paired running boards, aft work lights.
    # Steered tyres reached a previous full-width tread at Z=12.
    for y in (0, 4):
        both(5, y, 12, coal, half, "D")
        both(7, y, 13, amber, half, "D")
    both(3, 4, 12, coal, half, "D")
    both(5, 8, 14, amber)
    both(5, 10, 14, amber)
    both(5, 12, 14, amber, slope, "S")
    for y in (2, 4, 6):
        both(3, y, 14, coal)
        both(5, y, 14, coal, "TrussBlock50")

    # Carry the two tail guards past the tank cap, leaving the battery
    # open overhead. Recess the service lamps above a skid on either side.
    both(3, 0, 40, coal, slope, "Forward_Down")
    both(3, 2, 40, coal, "Spotlight50", "S")
    both(3, 4, 40, amber)
    for z in (38, 40):
        both(3, 6, z, amber)
        both(3, 8, z, amber)
        both(3, 10, z, coal)
        both(3, 12, z, amber, slope if z == 40 else CUBE)
    both(3, 14, 38, amber, slope)
    both(5, 8, 38, amber, slope, "W", "E")
    checks["clearance"] += [
        {
            "name": "coupling axis",
            "lower": [-3, 0, rear],
            "size": [6, 6, 12],
            "eye": [0, 3, 46],
            "target": [0, 3, 41],
            "reach": 6,
        },
        {
            "name": "battery lift",
            "lower": [-3, 12, 38],
            "size": [6, 10, 4],
            "eye": [0, 16, 39],
            "target": [0, 11, 39],
            "reach": 6,
        },
    ]
    # Reserve the corners of the forward tyre sweep next to the steps.
    # This is a local design allowance, not a model of suspension travel.
    for x in (-13, 7):
        checks["clearance"].append(
            {
                "name": f"front wheel margin at X={x}",
                "lower": [x, 0, 10],
                "size": [6, 9, 3],
            }
        )
    checks["sweeps"] = [
        {
            "name": "straight departure and reverse",
            "root": "Marmot",
            "size": [32, 24, 52],
            "points": [[-16, -5, -9], [-16, -5, -89], [-16, -5, -9]],
        }
    ]
    return p, checks


def studies(folder, catalog=None):
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for name in ("Pylon", "Perch", "Saddle", "Marmot"):
        p, checks = tender(name, catalog)
        p.validate()
        report = analyze([p], checks)
        if not report["ok"] or disconnected(p):
            raise ValueError(f"{name}: {report['issues']} detached {disconnected(p)}")
        path = folder / (name + ".json")
        with path.open("x", encoding="utf-8", newline="\n") as out:
            json.dump(document(name, [p], checks), out, indent=2)
            out.write("\n")
        paths.append(path)
    return compare(paths, folder / "tenders.png", catalog=catalog)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--catalog", type=Path)
    args = parser.parse_args()
    print(json.dumps(studies(args.folder, args.catalog)))
