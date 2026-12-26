"""Two compact systems tests. Assumed loads, stock and mass need native trials."""

import argparse
import json
from pathlib import Path

from gridforge import Plan
from gridforge.project import document


def mission(plan, profile):
    profile["root"] = plan.name
    return document(plan.name, [plan], {"operations": [profile]})


def battery_point(catalog=None):
    """Keep the reactor below the junction to leave the right sector clear."""
    p = Plan("BatteryPoint", catalog=catalog)
    put = p.put
    put("CargoContainer250", 0, 0, 0, "Coal")
    put("CargoContainer250", 10, 0, 0, "Coal")
    put("ConveyorNodeJunction250", 20, 0, 0, "Steel")
    put("InteriorTurret150", 2, 10, 2, "Chalk")
    put("RocketTurret250", 11, 10, 1, "Chalk")
    put("Reactor250", 20, -10, 0, "Steel")
    put("GatlingCannon200", 4, -2, -2, "Amber", "Forward_Down")
    put("Battery150", 12, -4, 2, "Coal")
    put("Connector150", 2, 2, 10, "Amber", "S")
    return mission(
        p,
        {
            "mode": "station",
            "charge": 0.5,
            "end_charge": 0.4,
            "stock": {
                "OreUranium": 100,
                "AmmoInteriorAmmoBox": 2,
                "AmmoRocket": 1,
                "AmmoGatlingAmmoBox": 4,
            },
            "sectors": ["Forward", "Right", "Left", "Backward"],
            "auxiliary": 3000,
            "phases": [{"name": "Watch", "seconds": 300}],
        },
    )


def crosswind(catalog=None):
    """Give the ice converter a separate feed around the tank."""
    p = Plan("Crosswind", catalog=catalog, dynamic=True)
    put = p.put
    put("CargoContainer250", 0, 0, 10, "Chalk")
    put("ConveyorNodeJunction250", 0, 0, 0, "Coal")
    put("ConveyorNodeJunction250", 0, 0, 20, "Coal")
    put("Cockpit150", 2, 10, 2, "Amber")
    put("HydrogenTank150", 2, 10, 22, "Steel")
    put("ConveyorAdaptorEnd150", 10, 2, 22, "Steel", "E")
    put("O2H2Generator150", 12, 2, 22, "Amber", "E")
    put("HydrogenThruster200", -8, 2, 2, "Chalk", "E")
    put("HydrogenThruster200", 10, 2, 2, "Chalk", "W")
    put("HydrogenThruster200", 2, 2, -8, "Chalk", "S")
    put("HydrogenThruster200", 2, 2, 30, "Chalk", "N")
    put("HydrogenThruster250", 0, -10, 0, "Chalk", "U")
    put("HydrogenThruster50", 4, 10, 14, "Chalk", "D")
    put("Battery250", 0, -10, 20, "Coal")
    put("Gyroscope50", 4, 10, 9, "Coal")
    put("AtmosphericThruster250", 0, -8, 12, "Amber", "U")
    put("IonThruster100", 7, -4, 13, "Steel", "U")
    return mission(
        p,
        {
            "mode": "flight",
            "mass": 40000,
            "auxiliary": 180,
            "hydrogen": 0.8,
            "end_hydrogen": 0.25,
            "end_charge": 0.5,
            "stock": {"OreIce": 200},
            "exhaust": 6,
            "margin": 0.2,
            "speed": 10,
            "stop": 45,
            "phases": [
                {
                    "name": "Lift",
                    "density": 1,
                    "end_density": 0.5,
                    "gravity": 9.81,
                    "seconds": 40,
                    "rise_m": 200,
                },
                {
                    "name": "Climb",
                    "density": 0.5,
                    "end_density": 0,
                    "gravity": 8,
                    "seconds": 40,
                    "rise_m": 200,
                },
                {
                    "name": "Return",
                    "density": 0,
                    "end_density": 1,
                    "gravity": 9.81,
                    "seconds": 70,
                    "rise_m": -400,
                },
            ],
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--catalog", type=Path)
    args = parser.parse_args()
    projects = battery_point(args.catalog), crosswind(args.catalog)
    args.output.mkdir(parents=True)
    for project in projects:
        path = args.output / (project["name"] + ".json")
        path.write_text(json.dumps(project, indent=2) + "\n", encoding="utf-8")
