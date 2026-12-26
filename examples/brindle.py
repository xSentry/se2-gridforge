"""Brindle. Reverse to the storehouse for loading. Board between the axles."""

import argparse
import json
from pathlib import Path

from gridforge import Plan
from gridforge.project import document
from gridforge.rotation import POSE, rotate

OXIDE, CHALK, AMBER, COAL, STEEL = "Oxide", "Chalk", "Amber", "Coal", "Steel"
CUBE, SLOPE, ROUND, CAP, RAMP = (
    "DetailingCube25",
    "DetailingSlope25",
    "ArmorRoundSlope25",
    "ArmorRoundCorner25",
    "ArmorHalfLongSlope50Light",
)


def build(catalog=None, *, rack=False):
    p = Plan("Brindle", dynamic=True, catalog=catalog)
    put = p.put

    def fill(x, y, z, w, h, d, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                for k in range(z, z + d):
                    put(CUBE, i, j, k, c)

    def skin(kind, x, y, z, c, to):
        normal = {
            ROUND: (-1, 1, 0),
            SLOPE: (0, 1, 1),
            CAP: (1, 1, -1),
        }[kind]
        pose = next(r for r, (_, _, axes) in POSE.items() if rotate(normal, axes) == to)
        put(kind, x, y, z, c, pose)

    put("Connector150", -3, 1, 0, AMBER, "S")
    put("CargoContainer150", -3, 1, -6, STEEL)
    put("Battery150", -3, 1, -18, COAL, "S")
    put("Cockpit150", -3, 5, -18, OXIDE)
    # Keep the six-cell cargo trunk full size. The cockpit is four cells
    # higher. Two adaptors and an S bend carry the smaller service branch.
    put("ConveyorAdaptorEnd150", -3, 1, -8, STEEL)
    put("ConveyorCurve50", -1, 3, -10, AMBER, "S")
    put("ConveyorStraight50", -1, 5, -10, AMBER, "U")
    put("ConveyorCurve50", -1, 7, -10, AMBER, "Forward_Down")
    put("ConveyorAdaptorEnd150", -3, 5, -12, STEEL, "S")
    for x in (-3, -1, 1):
        for z in (-12, -10):
            put("ArmorCube50Heavy", x, 1, z, COAL)
            if z == -12 or x != -1:
                put("ArmorCube50Heavy", x, 3, z, COAL)
        if x != -1:
            put("TrussBlock50", x, 5, -10, STEEL)
            put("TrussBlock50", x, 7, -10, STEEL)
        put(RAMP, x, 9, -10, OXIDE, "S")
        put(RAMP, x, 7, -8, OXIDE, "S")
    # Twin rails wrap the cargo bay
    for s in (-1, 1):

        def at(x, w=1, side=s):
            return x if side == 1 else -x - w

        for z in (-16, -4):
            put("WheelCornerModule100", at(3), 1, z, COAL, "S" if s == 1 else "N")
            for k in range(z - 2, z + 4):
                fill(at(3, 2), 5, k, 2, 1, 1, OXIDE)
                skin(ROUND, at(5), 5, k, OXIDE, (s, 1, 0))
            for k, sign in ((z - 3, -1), (z + 4, 1)):
                for x in (3, 4):
                    skin(SLOPE, at(x), 5, k, OXIDE, (0, 1, sign))
                skin(CAP, at(5), 5, k, OXIDE, (s, 1, sign))
        fill(at(3), 1, -11, 1, 4, 4, COAL)
        fill(at(4), 1, -11, 1, 1, 4, COAL)
        for z in range(-11, -7):
            skin(ROUND, at(5), 1, z, COAL, (s, -1, 0))
            skin(ROUND, at(4), 2, z, COAL, (s, -1, 0))
            skin(ROUND, at(4), 3, z, AMBER, (s, -1, 0))
        for z in range(-17, -12):
            skin(ROUND, at(3), 6, z, CHALK, (s, 1, 0))
        for z in range(-6, 1):
            skin(ROUND, at(3), 6, z, CHALK, (s, 1, 0))
        for z in range(-6, 2):
            skin(ROUND, at(2), 7, z, OXIDE, (s, 1, 0))
        put("InteriorLight50", at(3, 2), 4, -19, CHALK, "N")
        put("InteriorLight50", at(3, 2), 4, 1, OXIDE, "S")
        skin(ROUND, at(4), 3, 1, COAL, (s, 0, 1))
        fill(at(3), 3, 1, 1, 1, 1, STEEL)
        skin(SLOPE, at(3), 2, 1, COAL, (0, -1, 1))
        skin(CAP, at(2), 7, 2, OXIDE, (s, 1, 1))
        put("ControlPanel25", at(4), 4, -8, COAL, "E" if s == 1 else "W")
        # Rounded cab brow on two heavy side hoops
        for z in (-13, -12):
            fill(at(3), 7, z, 1, 3, 1, COAL)
            put(CUBE, at(3), 10, z, STEEL)
        for z in range(-17, -12):
            skin(ROUND, at(3), 11, z, OXIDE, (s, 1, 0))
        skin(CAP, at(3), 11, -18, OXIDE, (s, 1, -1))
        skin(CAP, at(3), 11, -12, OXIDE, (s, 1, 1))
        skin(CAP, at(3), 6, -18, CHALK, (s, 1, -1))
        put("FireExtinguisher", at(4), 8, -13, OXIDE, "E" if s == 1 else "W")
        skin(SLOPE, at(4), 10, -13, STEEL, (s, 1, 0))
        for x in (3, 4):
            skin(SLOPE, at(x), 3, -19, COAL, (0, -1, -1))
        skin(ROUND, at(3), 2, -19, STEEL, (s, 0, -1))
        skin(CAP, at(3), 1, -19, COAL, (s, -1, -1))
        put("InteriorLight50", at(1, 2), 11, -19, AMBER)
        for z in range(-5, -1):
            put(CUBE, at(1), 8, z, COAL)
        put("CornerLight50", at(0, 2), 7, 2, OXIDE, "S")
    # recessed battery service face
    fill(-3, 11, -17, 6, 1, 5, OXIDE)
    for x in range(-3, 3):
        put(CUBE, x, 11, -18, OXIDE)
        skin(SLOPE, x, 11, -12, OXIDE, (0, 1, 1))
        skin(SLOPE, x, 1, -19, COAL, (0, -1, -1))
        put(CUBE, x, 2, -19, STEEL)
        put(CUBE, x, 5, -19, OXIDE)
        skin(ROUND, x, 6, -19, OXIDE, (0, 1, -1))
    for x in range(-2, 2):
        fill(x, 7, -6, 1, 1, 8, COAL)
    for z in (-6, -1):
        for x in range(-2, 2):
            put(CUBE, x, 8, z, STEEL)
    put("Crate100", -2, 9, -5, OXIDE)
    for x in range(-2, 2):
        skin(SLOPE, x, 8, 0, STEEL, (0, 1, 1))
    # service vent and runner stripes
    for x in (-2, -1, 0, 1):
        if x in (-2, 1):
            s = 1 if x == 1 else -1
            skin(CAP, x, 12, -17, OXIDE, (s, 1, -1))
            skin(CAP, x, 12, -14, OXIDE, (s, 1, 1))
            for z in (-16, -15):
                skin(ROUND, x, 12, z, OXIDE, (s, 1, 0))
        else:
            skin(SLOPE, x, 12, -17, COAL, (0, 1, -1))
            skin(SLOPE, x, 12, -14, COAL, (0, 1, 1))
            fill(x, 12, -16, 1, 1, 2, COAL)
    for z in range(-5, -1):
        fill(-1, 8, z, 2, 1, 1, COAL)
    p.validate()
    checks = {
        "clearance": [
            {
                "name": "Driver step",
                "lower": [6, 0, -15],
                "size": [4, 10, 5],
                "eye": [6, 7, -14],
                "target": [2, 7, -14],
                "reach": 6,
            },
            {
                "name": "Battery face",
                "lower": [-2, 0, -25],
                "size": [4, 8, 6],
                "eye": [0, 4, -23],
                "target": [0, 4, -18],
                "reach": 6,
            },
        ],
        "sweeps": [
            {
                "name": "Pull away and reverse",
                "root": p.name,
                "size": [14, 14, 23],
                "points": [[-7, 0, -19], [-7, 0, -71], [-7, 0, -19]],
            }
        ],
    }
    if not rack:
        checks["clearance"].append(
            {"name": "Rear coupling", "lower": [-3, 1, 4], "size": [6, 6, 6]}
        )
        return document("Brindle", [p], checks)

    # At transfer the receiver fills the free coupling volume. Test the aisle
    # to the receiver instead. Row zero on each root is its mating connector.
    store = Plan("Store", catalog=p.catalog)
    store.put("Connector150", -3, 1, 4, AMBER)
    store.put("CargoContainer150", -3, 1, 8, STEEL)
    store.deck(-12, -1, -76, 3, 10, STEEL)
    for x in (-3, -1, 1):
        for z in range(8, 14, 2):
            store.put("ArmorHalfLight50", x, 0, z, COAL, "D")
    checks["routes"] = [
        {
            "name": "Collect and return",
            "points": [[7, 0, -14], [7, 0, 9], [7, 0, -14]],
            "support": ["DeckPanel250"],
        }
    ]
    checks["clearance"].append(
        {
            "name": "Receiving hatch",
            "lower": [5, 0, 8],
            "size": [5, 8, 6],
            "eye": [6, 5, 10],
            "target": [2, 4, 10],
            "reach": 6,
        }
    )
    return document("Transfer", [store, p], checks)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("output", type=Path)
    a.add_argument("--catalog", type=Path)
    a.add_argument(
        "--rack", action="store_true", help="stage the transfer with a receiving bin"
    )
    args = a.parse_args()
    args.output.write_text(
        json.dumps(build(args.catalog, rack=args.rack), indent=2) + "\n",
        encoding="utf-8",
    )
