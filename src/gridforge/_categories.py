"""Stable K-menu labels shared by native blueprints and script exports."""

# Strip the numeric variant suffix for classification only. Geometry and
# prefab lookup always use the exact catalogue key.
FAMILIES = {
    "Thrusters": ("IonThruster", "AtmosphericThruster", "HydrogenThruster"),
    "Gatlings": ("GatlingCannon", "GatlingTurret"),
    "Rocket Launchers": ("RockerLauncher", "RocketLauncher"),
    "Rocket Turrets": ("RocketTurret",),
    "Interior Turrets": ("InteriorTurret",),
    "Warheads": ("Warhead",),
    "Hydrogen Tanks": ("HydrogenTank",),
    "Oxygen Tanks": ("OxygenTank",),
    "O2/H2 Generators": ("O2H2Generator",),
    "Batteries": ("Battery",),
    "Reactors": ("Reactor",),
    "Solar Panels": ("SolarPanel",),
    "Wind Turbines": ("WindTurbine",),
    "Gyroscopes": ("Gyroscope",),
    "Gravity Generators": ("GravityGenerator",),
    "Wheels": ("WheelCornerModule",),
    "Landing Gear": ("LandingGear", "MagneticPlate"),
    "Connectors": ("Connector",),
    "Cargo Containers": ("CargoContainer",),
    "Conveyor Sorters": ("ConveyorSorter",),
    "Drills": ("Drill",),
    "Grinders": ("Grinder",),
    "Welders": ("Welder",),
    "Assemblers": ("Assembler",),
    "Refineries": ("Refinery",),
    "Smelters": ("Smelter",),
    "Fabricators": ("Fabricator",),
    "Pistons": ("Piston",),
    "Rotors": ("Rotor",),
    "Hinges": ("Hinge",),
    "Lights": ("CornerLight", "InteriorLight", "LightPanel"),
    "Spotlights": ("Spotlight",),
    "Neon Lights": (
        "NeonTubeCurve",
        "NeonTubeFlat",
        "NeonTubeInnerCorner",
        "NeonTubeOuterCorner",
        "NeonTubeTJunction",
        "NeonTubeXJunction",
    ),
    "LCDs": ("LCDCorner", "LCDFlat", "LCDNarrow", "LCDWide"),
    "Doors": ("SlidingDoorNarrow",),
    "Antennas": ("Antenna",),
    "Ore Detectors": ("OreDetector",),
    "Sensors": ("Sensor",),
    "Timers": ("Timer",),
    "Event Controllers": ("EventController",),
    "Sound Blocks": ("SoundBlock",),
    "Cockpits": ("Cockpit", "FighterCockpit"),
    "Control Seats": ("ControlSeat", "FlightSeat"),
}
LABELS = {family: label for label, families in FAMILIES.items() for family in families}


def categories(plan, assigned=()):
    groups = {}
    for i, part in enumerate(plan.parts):
        if (plan.name, i) in assigned:
            continue
        label = LABELS.get(part.kind.rstrip("0123456789"))
        if label:
            groups.setdefault(label, []).append(i)
    return groups
