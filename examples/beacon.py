"""Beacon exchange. Follow the amber rail to the terminal, then exit aft.

The public deck and service stop have explicit route checks. The upper gallery
is a silhouette study. Check Meridian's service walk with the kiosk closed
and its conveyor connections with gridforge logistics. Power is untested.
"""

import argparse
import json
from pathlib import Path

from gridforge import Plan
from gridforge.comparison import compare
from gridforge.engineering import analyze
from gridforge.mounts import disconnected
from gridforge.project import document

STEEL = "Steel"
WHITE = "Chalk"
GOLD = "Amber"
DARK = "Coal"
CUBE = "ArmorCubeLight250"
HALF = "ArmorHalfLight250"
TRUSS = "Truss250"
SLAB = "ArmorSlab50Light"
SLOPE = "ArmorSlopeLight250"
RAIL = "Handrail250"
GLASS = "WindowFlat250"

STUDIES = ("Beacon", "Gate", "Boom", "Meridian")


def beacon(name="Meridian", catalog=None):
    """The first three studies hold the kiosk and routes fixed. Meridian develops Boom."""
    if name not in STUDIES:
        raise ValueError(f"Unknown station study {name}")
    p = Plan("Exchange", catalog=catalog)
    finished = name == "Meridian"
    b = p.put
    high = name == "Beacon"
    gate = name == "Gate"
    checks = {
        "routes": [
            {
                "name": "Claim and cross",
                "points": [[-2, 0, -58], [15, 0, -1], [-2, 0, 45]],
                "support": ["DeckPanel250"],
            },
            {
                "name": "Battery service",
                "points": [[-2, 0, -58], [14, 0, 13], [-2, 0, 45]],
                "support": ["DeckPanel250"],
            },
        ],
        "clearance": [
            {
                "name": "Kiosk",
                "lower": [14, 0, -2],
                "size": [6, 8, 4],
                "eye": [16, 6, 0],
                "target": [20, 5, 0],
                "reach": 6,
            },
            {"name": "Lane", "lower": [-9, 0, -60], "size": [18, 18, 110]},
            {
                "name": "Battery",
                "lower": [14, 0, 12],
                "size": [6, 8, 6],
                "eye": [16, 6, 14],
                "target": [20, 5, 14],
                "reach": 6,
            },
        ],
    }
    p.deck(-40, -1, -20, 8, 4, STEEL)
    p.deck(-10, -1, -60, 2, 4, STEEL)
    p.deck(-10, -1, 20, 2, 3, STEEL)
    b("TradeTerminal250", 20, 0, -5, GOLD, "W")
    b("Battery250", 20, 0, 10, DARK)
    checks["doors"] = [
        {
            "root": p.name,
            "index": len(p.parts),
            "lower": [10, 0, -2],
            "size": [2, 8, 4],
            "open": True,
        }
    ]
    b("SlidingDoorNarrow250", 10, 0, -5, GOLD, "W")
    for z in (-6, 5):
        b("InteriorWallFlat250", 10, 0, z, DARK)

    # Carry the gallery load into a trussed keel on the long side.
    for x in range(-40, 40, 10):
        for z in (-20, -10, 0, 10):
            b(HALF, x, -6, z, DARK, "D")
    keel = range(-20, 20, 10) if finished else (-10, 0)
    for x in (-40, -30):
        for z in keel:
            b(TRUSS, x, -16, z, DARK)
            b(CUBE, x, -26, z, STEEL)
    for x in range(-20, 30, 10):
        b(TRUSS, x, -16, 0, DARK)
    for y in range(0, 60 if high else 30, 10):
        for z in (-10, 0):
            b(CUBE, -40, y, z, WHITE)
            b(TRUSS, -30, y, z, DARK)
    if gate:
        for y in (10, 20):
            for z in (-10, 0):
                b(CUBE, 30, y, z, WHITE)
    y = 60 if high else 30
    left, right = (-60, -10) if high else (-50, 40 if gate else 20)
    for x in range(left, right, 10):
        for z in (-10, 0):
            b(HALF, x, y, z, DARK, "D")
            b(SLAB, x, y + 15, z, WHITE, "D")
        for z in (-10, 9):
            b(GLASS, x, y + 5, z, DARK)
    if not finished:
        for x in (left - 1, right):
            for z in (-10, 0):
                b("InteriorWallFlat250", x, y + 5, z, DARK, "E")
    else:
        for x, pose in ((-60, "W"), (20, "E")):
            for z in (-10, 0):
                b("WindowSlope250", x, y + 5, z, DARK, pose)
                b(SLAB, x, y + 15, z, WHITE, "D")
                b(HALF, x, 30, z, GOLD, "D")
    b("Antenna1250", -40, y + (22 if finished else 17), 0, STEEL)
    if finished:
        _walkways(b)
        _tower(b)
        _gallery(b)
        _kiosk(b)
    # The short conveyor spans the two cells between the kiosk and storage.
    b("ConveyorShort150", 28, 2, -3, GOLD, "E")
    b("CargoContainer250", 30, 0, -5, STEEL, "E")
    if finished:
        _service_walk(p, checks)
        _outriggers(b)
        _lights(b)
    return p, checks


def _walkways(b):
    # The rail colour points to the kiosk. Leave the opposite side quieter.
    for z in range(-60, 50, 10):
        if -20 <= z < 20:
            continue
        for x in (-10, 0):
            if x < 0 or z not in (20, 30):
                b(
                    RAIL,
                    x if x < 0 else x + 9,
                    0,
                    z,
                    GOLD if x == 0 and z < 0 else STEEL,
                )
            b(SLAB, x, -3, z, WHITE if z < 0 else DARK, "D")
            b(TRUSS, x, -13, z, DARK)
    for x in (-20, 10, 20):
        b(RAIL, x, 0, -20, WHITE, "E")
    b(RAIL, -20, 0, 19, WHITE, "E")


def _tower(b):
    # Forward and rear piers hold the radio tower above the keel.
    for z in (-20, 10):
        for y in range(0, 30, 10):
            for x in (-40, -30):
                b(CUBE, x, y, z, WHITE if x == -40 else (GOLD if y == 20 else STEEL))
        for x in (-40, -30):
            b(HALF, x, 30, z, DARK, "D")
        for x in (20, 30):
            b(SLAB, x, 10, z, STEEL, "D")
    for z in range(-20, 20, 10):
        b(CUBE, -50, 20, z, WHITE)
        b(HALF, -50, 15, z, STEEL, "D")
        b(SLOPE, -20, 20, z, STEEL, "Left_Down")
        b(SLOPE, -20, -26, z, STEEL, "Left_Down")
        b(SLOPE, -50, -11, z, WHITE, "Right_Down")
        b(HALF, -50, -1, z, WHITE, "D")
        b(TRUSS, -50, 4, z, DARK)
        b("ArmorSlab25Light", -50, 14, z, GOLD, "D")
        for x in (-40, -30):
            b(HALF, x, -31, z, WHITE, "D")
        if z in (-20, 10):
            b("NeonTubeFlat250", 19, 10, z, GOLD, "W")
    for z in (-10, 0):
        b(SLAB, 10, 28, z, DARK, "D")
        b(SLOPE, -60, 20, z, WHITE, "Right_Down")
        b(SLOPE, 20, 20, z, WHITE, "Left_Down")


def _gallery(b):
    # Hold the viewing strip back one bay under a projecting eave.
    for x in range(-50, 20, 10):
        for z in (-20, 10):
            b(SLAB, x, 45, z, WHITE, "D")
            if x not in (-40, -30):
                b(HALF, x, 30, z, WHITE, "D")
            if x >= -20:
                b(
                    "NeonTubeFlat250",
                    x,
                    31,
                    -21 if z < 0 else 20,
                    GOLD,
                    "N" if z < 0 else "S",
                )
    for x in range(-50, -10, 10):
        b(HALF, x, 47, -10, WHITE, "D")
        b(HALF, x, 47, 0, WHITE, "D")
    for z in (-10, 0):
        b("ArmorHalfLongSlope250Light", -10, 47, z, WHITE, "E")
    for x in (-45, -30, -15, 0, 10):
        b("FlightSeat150", x, 35, -7, STEEL)


def _kiosk(b):
    # Keep the queue outside the lane. Wrap the recess in the rail colour.
    # Turn the incoming rail up into a projecting header on the approach
    # side only. Leave the service side open for a battery lift.
    b("InteriorWallPillarCurvedThin250", 16, 0, -15, GOLD)
    b(SLAB, 9, 10, -15, GOLD, "D")
    b(SLAB, 9, 12, -15, GOLD, "D")
    b("NeonTubeFlat250", 9, 10, -16, WHITE)
    for x in (20, 30):
        for z in (-10, 0):
            b(SLAB, x, 10, z, GOLD, "D")
    for z in (-10, 0):
        b(HALF, 20, 12, z, GOLD, "D")
        b("ArmorHalfLongSlope250Light", 30, 12, z, WHITE, "E")
    for z in (-15, 6):
        b("InteriorWallPillarCurvedThick250", 20, 0, z, GOLD)
    for z in (-8, 6):
        b("InteriorWallPillarCurvedThin250", 18, 0, z, GOLD)
    b(SLAB, 10, 10, -5, GOLD, "D")
    b(SLAB, 10, 12, -5, GOLD, "D")
    for z in (-10, 6):
        b("StructuralSupportWide", 10, 0, z, WHITE, "W" if z < 0 else "E")


def _service_walk(p, checks):
    # The generator and tank meet opposite cargo faces. Keep the fourth
    # large port clear for loading ice from the service walk.
    b = p.put
    b("O2H2Generator250", 30, 0, -25, STEEL, "Right_Backward")
    b("HydrogenTank500", 30, 0, 5, STEEL, "Right_Forward")
    p.deck(40, -1, -30, 1, 7, STEEL)
    p.deck(30, -1, -30, 1, 1, STEEL)
    p.deck(10, -1, 20, 3, 2, STEEL)
    for z in range(-30, 40, 10):
        b(SLOPE, 40, -11, z, WHITE, "Left_Down")
        b(RAIL, 49, 0, z, WHITE)
    for x in (9, 19, 29, 39):
        b(RAIL, x, 0, 39, WHITE, "E")
    for x in (29, 39):
        b(RAIL, x, 0, -30, WHITE, "E")
    for x in (10, 20, 30):
        for z in (20, 30):
            b(HALF, x, -6, z, DARK, "D")
    b(HALF, 30, -6, -30, DARK, "D")
    for z, pose in ((-20, "N"), (10, "S")):
        b("ArmorHalfLongSlope250Light", 30, 12, z, WHITE, pose)
    # Stop in front of the tank's free end, the cargo hatch and the
    # generator controls, not halfway along either cylinder.
    stops = [
        ("Tank", [35, 6, 29], [35, 5, 24]),
        ("Cargo", [43, 6, 0], [39, 5, 0]),
        ("Generator", [43, 6, -21], [39, 5, -21]),
    ]
    entry = [-2, 0, 45]
    feet = [[x - 1, 0, z - 1] for _, (x, _, z), _ in stops]
    checks["routes"].append(
        {
            "name": "Load ice and service gas plant",
            "points": [entry, *feet, entry],
            "support": ["DeckPanel250"],
        }
    )
    for name, eye, target in stops:
        checks["clearance"].append(
            {
                "name": name,
                "lower": [eye[0] - 3, 0, eye[2] - 3],
                "size": [6, 8, 6],
                "eye": eye,
                "target": target,
                "reach": 6,
            }
        )


def _lights(b):
    b("InteriorLight50", 16, 9, -1, WHITE, "D")
    for x in (-45, -25, -5, 15):
        b("InteriorLight50", x, 44, 4, WHITE, "D")
    for z in (-50, -30, 20, 40):
        for x in (-10, 49 if z == 20 else 9):
            b("InteriorLight50", x, 4, z, WHITE, "Up_Left")
    for z in (-10, 8):
        b("InteriorLight50", 9, 9, z, WHITE, "W")
    for x in (-20, 10):
        b("InteriorLight50", x, 4, -20, WHITE, "U")


def _outriggers(b):
    # Brace the mast with two projecting outriggers.
    for z in (-40, -30, 20, 30, 40):
        for x in (-40, -30):
            b(CUBE, x, -6, z, DARK)
            b(TRUSS, x, -16, z, STEEL)
            b(TRUSS, x, 4, z, DARK)
            b(CUBE, x, 14, z, STEEL)
            b(HALF, x, 24, z, WHITE, "D")
        b(HALF, -50, 14, z, WHITE, "D")
        b("ArmorHalfLongSlope250Light", -50, 19, z, STEEL, "W")
        b("ArmorHalfLongSlope250Light", -20, 24, z, WHITE, "E")
        b("WallInsertVent", -20, 16, z + 2, DARK, "E")
    for z, pose in ((-50, "S"), (50, "N")):
        for x in (-40, -30):
            b(CUBE, x, -6, z, DARK)
            b(SLOPE, x, -16, z, WHITE, "Backward_Down" if z < 0 else "Forward_Down")
            b(SLOPE, x, 4, z, GOLD, pose)
    for z in (-30, 20):
        for x in (-40, -30):
            b(SLOPE, x, -26, z, WHITE, "Backward_Down" if z < 0 else "Forward_Down")
    for z in (-60, 40):
        for x in (-10, 0):
            b(
                "CableStraight250",
                x,
                -10,
                z - 1 if z < 0 else z + 10,
                WHITE,
                "N" if z < 0 else "S",
            )
    for z in (-20, 10):
        b("InteriorWallPillarCurvedThick250", -20, 0, z + 3, DARK)
        b("InteriorWallPillarCurvedThick250", -20, 10, z + 3, GOLD)
    for x in (-40, -30):
        b(SLAB, x, -6, -52, STEEL)
        b(SLAB, x, -6, 60, STEEL)
        b("WallInsertVent", x + 2, -4, -55, DARK)
        b("WallInsertVent", x + 2, -4, 62, DARK, "S")


def studies(folder, catalog=None):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for name in STUDIES:
        plan, checks = beacon(name, catalog)
        report = analyze([plan], checks)
        if not report["ok"] or disconnected(plan):
            raise ValueError(f"Check access and mounts for {name}: {report['issues']}")
        path = folder / f"{name}.json"
        with path.open("x", encoding="utf-8", newline="\n") as out:
            json.dump(document(name, [plan], checks), out, indent=2)
            out.write("\n")
        paths.append(path)
    return compare(paths, folder / "beacons.png", catalog=catalog)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--catalog", type=Path)
    args = parser.parse_args()
    print(json.dumps(studies(args.folder, args.catalog)))
