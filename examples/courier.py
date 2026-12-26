"""Three offline courier studies and one revision with fixed service approaches."""

import argparse
import json
from pathlib import Path

from gridforge import CUBE, Plan
from gridforge.comparison import compare
from gridforge.engineering import analyze
from gridforge.mounts import disconnected
from gridforge.project import document


def courier(name, catalog=None):
    p = Plan("Courier", dynamic=True, catalog=catalog)
    p.put("FighterCockpit300", -3, 0, 0, "Coal")
    # Keep both large hold sockets aligned with the cockpit. Service the
    # battery from below without removing the cargo or blocking the hatch.
    p.put("Battery150", -3, -4, 12, "Steel")
    p.put("CargoContainer150", -3, 0, 12, "Steel", "S")
    p.put("CargoContainer150", -3, 0, 18, "Steel", "S")
    checks = {
        "clearance": [
            {
                "name": "Suit approach from aft and withdrawal",
                "lower": [-2, 0, 24],
                "size": [4, 8, 14],
                "eye": [0, 4, 27],
                "target": [0, 3, 23],
                "reach": 6,
            },
            {"name": "Battery underside", "lower": [-2, -12, 12], "size": [4, 8, 6]},
            {"name": "Canopy", "lower": [-3, 8, 0], "size": [6, 8, 12]},
        ]
    }

    # Distance from the centre plane to the inboard edge of each paired strip.
    def pair(kind, offset, y, z, paint, pose="N"):
        width = p.catalog[kind]["size"][0]  # N and S preserve X
        for x in (offset, -offset - width):
            p.put(kind, x, y, z, paint, pose)

    def rail(offset, y, start, end, paint="Chalk"):
        for z in range(start, end, 2):
            pair(CUBE, offset, y, z, paint)

    if name == "Sleeve":
        # A deliberate control. The same section runs from nose to engines.
        for y in range(0, 8, 2):
            rail(3, y, 0, 24, "Amber" if y == 4 else "Chalk")
        pair("IonThruster150", 3, 2, 24, "Coal")
    elif name == "Stack":
        # Trade beam for height. Split the engines above and below the load.
        for y in (0, 4):
            rail(3, y, 4, 24)
        rail(3, 2, 8, 24, "Coal")
        for y in (-2, 6):
            rail(3, y, 12, 24, "Amber")
        for y in (-6, 8):
            p.put("IonThruster150", -3, y, 18, "Coal")
        for y in (-6, -4, 8, 10):
            rail(3, y, 16, 24)
    elif name in ("Yoke", "Swift"):
        # Taper the nose into a short transverse bridge. Leave air between
        # the two engine pods and the central payload, even at their tips.
        rail(3, 0, 2, 22, "Coal")
        rail(3, 2, 4, 20)
        rail(3, 4, 8, 18)
        rail(3, 6, 12, 16, "Amber")
        for offset in (5, 7, 9):
            rail(offset, 2, offset + 1, 18)
            rail(offset, 4, offset + 5, 16, "Amber")
        rail(5, 0, 10, 16, "Coal")
        rail(7, 0, 12, 26, "Coal")
        rail(9, 0, 14, 26)
        rail(11, 0, 16, 28)
        rail(11, 2, 14, 28, "Amber")
        rail(11, 4, 16, 26)
        rail(9, 4, 16, 26)
        rail(9, 6, 20, 26)
        rail(9, 8, 22, 26, "Amber" if name == "Yoke" else "Chalk")
        pair("IonThruster150", 5, 0, 26, "Coal")
        pair("Spotlight50", 9, 2, 8, "Coal")
        if name == "Swift":
            # Drop the keel below the canopy and taper the nose.
            slope = "ArmorSlopeLight50"
            rail(0, -2, -4, 12, "Coal")
            rail(2, -2, -2, 10)
            rail(0, 0, -2, 0)
            pair(slope, 0, 0, -4, "Chalk", "S")
            pair(slope, 0, 2, -2, "Chalk", "S")
            pair(slope, 2, 0, -2, "Steel", "S")
            pair(slope, 0, -2, -6, "Coal", "S")
            pair(slope, 0, -4, -2, "Steel", "Backward_Down")
            rail(0, -4, 0, 10, "Steel")
            rail(2, -4, 4, 8, "Amber")
            # Fair the shoulders, carry the pinstripe up the fins, expose
            # the ends of the drive units and mark the cargo lip from aft.
            rail(3, 4, 4, 8)
            rail(3, 6, 8, 12)
            rail(7, 2, 18, 24, "Steel")
            rail(9, 2, 18, 26, "Coal")
            rail(9, 6, 26, 30)
            rail(9, 8, 26, 30)
            rail(9, 10, 24, 30, "Amber")
            rail(9, 12, 26, 30, "Amber")
            rail(7, -2, 18, 28, "Steel")
            rail(9, -2, 22, 28, "Coal")
            pair("Gyroscope50", 3, 0, 22, "Amber")
            rail(3, 2, 20, 24, "Coal")
            rail(3, 4, 18, 24, "Amber")
            rail(1, 6, 18, 24)
            for y, z, color in [
                (6, 18, "Chalk"),
                (8, 20, "Chalk"),
                (10, 22, "Amber"),
                (12, 24, "Amber"),
            ]:
                pair(slope, 9, y, z, color, "S")
            for offset, y, z in [
                (3, 6, 6),
                (3, 4, 2),
                (3, 2, 0),
                (5, 4, 8),
                (7, 4, 10),
                (9, 4, 12),
                (11, 4, 14),
            ]:
                pair(slope, offset, y, z, "Chalk", "S")
            rail(3, 2, 2, 4)
            rail(3, 0, 0, 2, "Coal")
            pair(slope, 2, -2, -4, "Steel", "S")
            pair(slope, 3, 6, 16, "Amber")
            pair(slope, 1, 6, 16, "Chalk", "S")
            # Mirrored bevels leave the drive hardware and loading path exposed.
            for z in range(16, 26, 2):
                p.put(slope, 13, 2, z, "Coal", "W")
                p.put(slope, -15, 2, z, "Coal", "E")
    else:
        raise ValueError(f"Unknown study {name}")
    return p, checks


def studies(folder, catalog=None):
    paths = []
    folder.mkdir(parents=True, exist_ok=True)
    for name in ("Sleeve", "Stack", "Yoke", "Swift"):
        plan, checks = courier(name, catalog)
        report = analyze([plan], checks)
        if not report["ok"] or disconnected(plan):
            raise ValueError(
                f"Check clearances and mounts for {name}: {report['issues']}"
            )
        path = folder / f"{name}.json"
        with path.open("x", encoding="utf-8", newline="\n") as out:
            json.dump(document(name, [plan], checks), out, indent=2)
            out.write("\n")
        paths.append(path)
    return compare(paths, folder / "couriers.png", catalog=catalog)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--catalog", type=Path)
    args = parser.parse_args()
    print(json.dumps(studies(args.folder, args.catalog)))
