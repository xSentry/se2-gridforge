"""Dart. A solo EVA response cutter for zero gravity. Service from below."""

import argparse
import json
from pathlib import Path

from gridforge import Plan
from gridforge.engineering import analyze
from gridforge.mounts import disconnected
from gridforge.project import document

CUBE = "ArmorCubeLight50"
SLOPE = "ArmorSlopeLight50"
WHITE, DARK, STEEL, RED = "Chalk", "Coal", "Steel", "Red"
CORNER = "ArmorCornerLight50"
INVERSE = "ArmorInvCornerLight50"


def dart(catalog=None):
    """Board from above. Load the belly locker and service the battery from below."""
    p = Plan("Rescue", dynamic=True, catalog=catalog)
    p.put("FighterCockpit300", -3, 0, 0, DARK)
    p.put("Battery150", -3, 0, 12, STEEL)
    p.put("IonThruster500", -5, -4, 18, DARK)
    p.put("CargoContainer150", -3, -6, 6, RED, "D")

    def pair(x, y, z, color=WHITE, kind=CUBE, pose="N", mirror=None):
        # Reflect the minimum corner using the posed width, even on a rolled block.
        p.put(kind, x, y, z, color, pose)
        p.put(kind, -x - p.parts[-1].size[0], y, z, color, mirror or pose)

    def span(x, y, z0, z1, color=WHITE, kind=CUBE, pose="N", mirror=None):
        for z in range(z0, z1, 2):
            pair(x, y, z, color, kind, pose, mirror)

    # Wing pods. A bank of braking jets, lateral jets and dorsal and ventral jets.
    jet = "IonThruster150"
    pair(9, -4, 8, DARK, jet, "S")
    pair(9, -4, 14, DARK, "Battery150")
    pair(9, -6, 20, STEEL, jet, "U")
    pair(9, -4, 24, STEEL, jet, "D")
    pair(9, -4, 28, DARK, jet, "W", "E")
    pair(3, -2, 12, RED, "Gyroscope50")
    pair(3, -2, 14, DARK, "Gyroscope50")
    pair(3, -2, 16, DARK, "Gyroscope50")
    pair(19, -2, 20, DARK, "Spotlight50")

    # Spanwise stations. Cut a slot between each jet pod and its outboard fin.
    # A single colour carries the sweep. The red field starts at the fin.
    for x in range(5, 27, 2):
        z0 = x - 3
        end = 36 if x < 15 else {15: 24, 17: 24, 19: 34}.get(x, 38)
        for z in range(z0, end, 2):
            if 9 <= x < 15 and 24 <= z < 28:
                continue  # dorsal nozzle
            if z == z0:
                pair(
                    x,
                    0,
                    z,
                    RED if x >= 21 else WHITE,
                    SLOPE,
                    "Backward_Right",
                    "Backward_Left",
                )
            elif z == end - 2:
                pair(
                    x, 0, z, DARK, CUBE if x == 21 else SLOPE
                )  # solid foot under the fin
            elif x == 21 and z < 26:
                pair(x, 0, z, RED)
            elif x == 25:
                pair(x, 0, z, RED, SLOPE, "W", "E")
            elif 9 <= x < 15 and z >= 22:
                pair(x, 0, z, DARK if z in (22, 28) else WHITE)
            else:
                pair(x, 0, z, WHITE if x < 23 else RED)

    # Mirrored fins with a single bevel at each tip.
    for y in range(4, 12, 2):
        color = RED if y >= 8 else WHITE
        pair(21, y, 24 + y - 2, color, SLOPE, "S")
        span(21, y, 24 + y, 38, color)
    pair(21, 12, 34, RED, SLOPE, "S")
    pair(21, 12, 36, RED, SLOPE, "N")
    span(19, 2, 26, 32, WHITE, SLOPE, "E", "W")
    span(23, 2, 26, 36, RED, SLOPE, "W", "E")
    pair(21, 2, 22, RED, SLOPE, "S")
    pair(21, 2, 24, RED)
    span(21, 2, 26, 38, WHITE)

    # Tuck the belly fairings into the wing roots.
    span(7, -2, 8, 32, WHITE)
    span(7, -4, 10, 30, WHITE, SLOPE, "Right_Down", "Left_Down")
    span(15, -2, 14, 22, WHITE)
    span(15, -4, 16, 22, RED, SLOPE, "Left_Down", "Right_Down")
    pair(7, -2, 6, WHITE, SLOPE, "Backward_Down")
    pair(7, -2, 32, WHITE, SLOPE, "Forward_Down")
    span(5, -2, 6, 32, WHITE)
    span(5, -4, 10, 32, STEEL)
    pair(5, -2, 4, WHITE, SLOPE, "Backward_Down")
    pair(5, -4, 8, STEEL, SLOPE, "Backward_Down")
    pair(5, -2, 32, WHITE, SLOPE, "Forward_Down")
    pair(5, -4, 32, STEEL, SLOPE, "Forward_Down")
    span(3, -2, -4, 12, WHITE)
    span(3, -4, 0, 6, WHITE, SLOPE, "Left_Down", "Right_Down")
    span(3, -4, 6, 16, WHITE)
    # Frame the recessed hatch in the same accent as the spine. It must
    # be legible from a suit under the keel, outside the studio key light.
    span(3, -6, 6, 12, RED, SLOPE, "Left_Down", "Right_Down")

    # Nose. Close the centre seam where the odd and even offsets meet.
    pair(4, 0, -2, WHITE, "ArmorHalfLongSlope50Light", "R", "L")
    span(3, 0, 0, 18, WHITE)
    span(0, -2, -14, 6, DARK)
    pair(2, -2, -10, WHITE, SLOPE, "Backward_Right", "Backward_Left")
    pair(2, 0, -10, WHITE, CORNER, "W", "S")
    span(2, -2, -8, -4, WHITE)
    span(0, -4, -10, 6, STEEL)
    span(2, -4, -8, 0, STEEL, SLOPE, "Left_Down", "Right_Down")
    pair(0, -6, 4, RED, SLOPE, "Backward_Down")
    span(0, 0, -10, 0, WHITE)
    span(2, 0, -8, -2, WHITE, SLOPE, "W", "E")
    pair(0, -2, -16, DARK, SLOPE, "S")
    pair(0, 0, -12, WHITE, SLOPE, "S")
    pair(0, 2, -2, WHITE, SLOPE, "S")
    pair(2, 2, -2, WHITE, CORNER, "W", "S")
    pair(0, -4, -12, STEEL, SLOPE, "Backward_Down")
    for z in range(-4, 6, 2):
        pair(2, -2, z, DARK, "ArmorHalfLight50", "E")
    pair(2, 0, -2, WHITE)

    # Join the canopy to the wing. Each step outboard or up moves the
    # cheek back by the same amount. Inverse corners complete the plane.
    span(3, 2, 6, 18)
    span(3, 4, 8, 18)
    for x in (3, 5):
        for y in (2, 4):
            z = x + y - 3
            pair(x, y, z, WHITE, CORNER, "W", "S")
            if x + y < 9:
                pair(x, y, z + 2, WHITE, INVERSE, "S", "E")
    span(5, 2, 8, 30)
    pair(5, 2, 30, WHITE, INVERSE, "W", "N")
    span(5, 4, 8, 30, WHITE, SLOPE, "W", "E")
    pair(5, 4, 30, WHITE, CORNER, "N", "E")
    pair(5, 2, 32, WHITE, CORNER, "N", "E")
    pair(3, 6, 12, RED, CORNER, "W", "S")
    pair(3, 6, 30, RED, CORNER, "N", "E")
    span(3, 6, 14, 30, RED, SLOPE, "W", "E")
    span(0, 4, 12, 18, DARK)
    span(0, 6, 14, 30, DARK)
    pair(0, 6, 12, DARK, SLOPE, "S")
    pair(0, 6, 30, DARK, SLOPE)
    for z in range(14, 30, 2):
        pair(2, 6, z, DARK, "ArmorHalfLight50", "E")
    for z in (14, 16):
        pair(2, 4, z, DARK, "ArmorHalfLight50", "E")
    span(7, 2, 8, 30, WHITE, SLOPE, "W", "E")
    pair(7, 2, 30, WHITE, CORNER, "N", "E")
    pair(7, 2, 6, WHITE, CORNER, "W", "S")
    pair(0, 8, 14, DARK, SLOPE, "S")
    span(0, 8, 16, 22, DARK)
    pair(0, 8, 22, DARK, SLOPE, "N")
    pair(2, 8, 14, DARK, CORNER, "W", "S")
    span(2, 8, 16, 22, DARK, SLOPE, "W", "E")
    pair(2, 8, 22, DARK, CORNER, "N", "E")

    checks = {
        "clearance": [
            {
                "name": "Battery service",
                "lower": [-2, -10, 12],
                "size": [4, 10, 6],
                "eye": [0, -4, 14],
                "target": [0, 0, 14],
                "reach": 6,
            },
            {
                "name": "Overhead ingress and departure",
                "lower": [-3, 8, 0],
                "size": [6, 10, 12],
                "eye": [0, 12, 6],
                "target": [0, 7, 6],
                "reach": 6,
            },
            {
                "name": "Cargo access",
                "lower": [-2, -16, 6],
                "size": [4, 10, 6],
                "eye": [0, -10, 8],
                "target": [0, -6, 8],
                "reach": 6,
            },
            {"name": "Motor outlet", "lower": [-5, -4, 38], "size": [10, 10, 20]},
        ]
    }
    return p, checks


def write(path, catalog=None):
    plan, checks = dart(catalog)
    report = analyze([plan], checks)
    if not report["ok"] or disconnected(plan):
        raise ValueError(f"Check Dart clearances and mounts: {report['issues']}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(document("Dart", [plan], checks), out, indent=2)
        out.write("\n")
    return {"plan": str(path), "blocks": len(plan.parts)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--catalog", type=Path)
    args = parser.parse_args()
    print(json.dumps(write(args.output, args.catalog)))
