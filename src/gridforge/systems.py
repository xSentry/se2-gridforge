"""Read local SE2 definitions for operating estimates. No bundled game data."""

from functools import cached_property

from ._sdk import _read


def number(value, name, minimum=0, maximum=1e15):
    if type(value) not in (int, float) or not minimum <= value <= maximum:
        raise ValueError(f"Expected {name} between {minimum} and {maximum}")
    return value


class Ratings:
    def __init__(self, sdk):
        self.sdk = sdk
        self.profile = None
        self.content = sdk.content

    @cached_property
    def templates(self):
        return {
            _read(p)["Guid"]: p for p in (self.content / "Templates").rglob("*.def")
        }

    @cached_property
    def items(self):
        result = {}
        for folder in ("Items", "Components"):
            for p in (self.content / folder).rglob("*.def"):
                row = _read(p)
                if "MassPerUnit" in row and "DisplayName" in row:
                    result[row["Guid"]] = row
        return result

    def chain(self, path):
        seen = set()
        while path not in seen:
            seen.add(path)
            record = _read(path)
            if self.profile and record.get("Guid") in self.profile.overrides:
                override = self.profile.path(
                    self.profile.overrides[record["Guid"]], self.content
                )
                if override not in seen:
                    yield _read(override)
            yield record
            if self.profile and not path.is_relative_to(self.content):
                parent = self.profile.info["parents"].get(record["Guid"])
                if not parent:
                    return
                path = self.profile.path(parent, self.content)
                continue
            partial = (self.sdk.assets / path.relative_to(self.content)).with_suffix(
                ".partialdef"
            )
            if not partial.is_file():
                return
            path = self.templates[_read(partial)["BaseDefinition"]]
        raise ValueError("Cycle in SDK template definitions")

    def inherited(self, path):
        """Resolve scalar overrides and the two list deltas used by these blocks."""
        result = {}
        for row in reversed(list(self.chain(path))):
            for key, v in row.items():
                if key == "WhitelistedItems" and isinstance(v, dict):
                    v = sorted(
                        (set(result.get(key, ())) - set(v.get("Removed", ())))
                        | set(v.get("Added", ()))
                    )
                elif key == "AmmoTypes" and isinstance(v, dict):
                    if v.get("Removed"):
                        raise ValueError("Unsupported ammo removal")
                    ammo = list(result.get(key, ()))
                    for change in v["Changed"]:
                        i = change["Index"]
                        if change["Kind"] != "Update" or not 0 <= i < len(ammo):
                            raise ValueError("Unknown ammo override")
                        ammo[i] = {"Value": change["Value"]}
                    v = ammo
                elif key == "ConsumedResource" and isinstance(v, dict):
                    v = (result.get(key) or {}) | v
                result[key] = v
        return result

    def item(self, guid, inventory):
        if guid not in inventory["WhitelistedItems"]:
            raise ValueError("Supply item rejected by inventory")
        if self.profile and guid in self.profile.owners:
            item = self.inherited(self.profile.path(guid, self.content))
        else:
            item = self.items[guid]
        mass = number(item["MassPerUnit"], "item mass", 1e-12)
        capacity = int(number(inventory["MaxMass"], "inventory limit") / mass)
        if not capacity:
            raise ValueError("Item exceeds inventory limit")
        return item["DisplayName"], capacity

    @cached_property
    def curves(self):
        path = self.content / "System/Configurations/ThrustClassesConfiguration.def"
        return {r["$Key"]: r["$Value"] for r in _read(path)["ThrustClasses"]}

    def curve(self, kind):
        if kind not in ("Atmospheric", "Ion", "Hydrogen"):
            raise ValueError(f"Unsupported thrust class {kind}")
        row = self.curves[kind]
        low = number(row["MinThrustAirDensity"], "minimum thrust density", -1)
        high = number(row["MaxThrustAirDensity"], "maximum thrust density", -1)
        if low == high or row.get("WaterOnly"):
            raise ValueError("Unsupported thrust curve")
        return (low, high)

    def equipment(self, kind, entry):
        self.profile = getattr(entry, "profile", None)
        server = self.sdk.server(kind, entry)
        defs = {
            p.stem[len(kind) + 1 :].rstrip(): p
            for p in server.parent.glob("*.def")
            if p.name.startswith(kind + "_")
        }

        if ":" in kind:
            defs = {}
            for key, typ in entry["components"].items():
                name = typ if typ not in defs else key + "_" + typ
                defs[name] = self.profile.path(
                    self.profile.overrides.get(key, key), self.content
                )

        def one(suffix):
            paths = [path for name, path in defs.items() if name.endswith(suffix)]
            if len(paths) != 1:
                raise ValueError(f"Expected one {suffix} for {kind}")
            return self.inherited(paths[0])

        row = {}
        for name, path in defs.items():
            if name.endswith("PowerableBlockDefinition"):
                use = self.inherited(path).get("ConsumedResource") or {}
                row["load"] = row.get("load", 0) + number(
                    use.get("Amount", 0), "idle load"
                )
            elif name == "ControllableSeatComponent":
                row["seat"] = True
            elif name == "Battery_ResourceContainerInventoryDefinition":
                battery = self.inherited(path)
                row["supply"] = number(battery["MaxDischargeRate"], "battery discharge")
                row["capacity"] = number(battery["MaxCapacity"], "battery capacity")
                row["charge_limit"] = number(
                    battery.get("MaxChargingRate", 0), "charging rate"
                )
            elif name.endswith("ThrusterDefinition"):
                motor = self.inherited(path)
                family = motor["ThrustClass"]
                if motor.get("ThrustDirection", "Forward") != "Forward":
                    raise ValueError("Unsupported thrust axis")
                row["class"] = family
                row["force"] = number(motor["ThrustPower"], "thrust", 1e-9)
                key = "gas_rate" if family == "Hydrogen" else "motor"
                row[key] = number(
                    motor["ResourcesRequiredToThrust"], "drive demand", 1e-9
                )
            elif name == "GyroscopeDefinition":
                row["gyro"] = number(_read(path)["MaxTorque"], "gyro torque")
            elif name == "WheelCornerModuleDefinition":
                wheel = _read(path)
                row["torque"] = number(wheel["MaxTorque"], "wheel torque", 1e-9)
                row["motor"] = number(
                    wheel["PropulsionResourceConsumption"], "wheel demand", 1e-9
                )
                row["controller"] = wheel["PropulsionController"]
            elif name.endswith("WheelPropulsionControllerDefinition"):
                controller = _read(path)
                row["limit"] = number(
                    controller["PropulsionSpeedLimit"], "speed limit", 1e-9
                )
                row["driver"] = controller["Guid"]
            elif name == "SolarGeneratorDefinition":
                row["solar"] = number(
                    self.inherited(path)["MaxOutput"], "solar output", 1e-9
                )
            elif name == "TanksResourceContainer" and kind.startswith("HydrogenTank"):
                tank = self.inherited(path)
                row["tank"] = number(tank["MaxCapacity"], "gas capacity", 1e-9)
                row["discharge"] = number(
                    tank["MaxDischargeRate"], "gas discharge", 1e-9
                )
            elif name == "ItemToResourceConverter":
                converter = self.inherited(path)
                if kind.startswith("Reactor"):
                    fuel, limit = self.item(
                        converter["ItemConsumed"], one("ReactorInventory")
                    )
                    row.update(
                        fuel=fuel,
                        fuel_slots=limit,
                        reactor=number(
                            converter["MaxResourceProduction"], "output", 1e-9
                        ),
                        energy_per_item=number(
                            converter["ResourcesPerItem"], "energy per item", 1e-9
                        ),
                    )
                elif kind.startswith("O2H2Generator"):
                    gas = _read(self.content / "System/ResourceTypes/Hydrogen.def")[
                        "Guid"
                    ]
                    rate = next(
                        c["Value"]["ConversionRate"]
                        for c in converter["ResourcesProduced"]["Changed"]
                        if c["Value"]["Resource"] == gas
                    )
                    row["gas_per_ice"] = number(rate, "conversion", 1e-9)
                    row["gas_output"] = min(
                        number(converter["MaxResourceProduction"], "gas output"),
                        number(converter["MaxItemsPerSecondConsumed"], "ice rate")
                        * rate,
                    )
            elif name.endswith("ProjectileWeaponDefinition"):
                weapon = self.inherited(path)
                ids = {item["Value"] for item in weapon["AmmoTypes"]}
                if len(ids) != 1:
                    raise ValueError(f"Ambiguous ammunition for {kind}")
                ammo, slots = self.item(ids.pop(), one("InventoryDefinition"))
                row.update(
                    ammo=ammo,
                    ammo_slots=slots,
                    rpm=number(weapon["RoundsPerMinute"], "cycle rate", 1e-9),
                )
                if any(n.endswith("AutoTargetingDefinition") for n in defs):
                    target = one("AutoTargetingDefinition")
                    row.update(
                        min_elevation=number(
                            target["MinElevation"], "minimum elevation", -90, 90
                        ),
                        max_elevation=number(
                            target["MaxElevation"], "maximum elevation", -90, 90
                        ),
                        range_m=number(
                            target["MaxEngagementRange"], "engagement range", 1e-9
                        ),
                    )
        if "torque" in row and (
            not row["controller"] or row["controller"] != row.get("driver")
        ):
            raise ValueError(f"Missing matching wheel propulsion controller for {kind}")
        if kind.startswith("WindTurbine"):
            wind = _read(
                self.content
                / "Templates/Blocks/BaseDefinitions/WindTurbine_WindTurbineDefinition.def"
            )

            def refs(d):
                rows = d["Components"]
                return rows.get("Changed", []) if isinstance(rows, dict) else rows

            if not any(
                r["Value"].get("Definition") == wind["Guid"]
                for layer in self.chain(defs["ServerComposition"])
                for r in refs(layer)
            ):
                raise ValueError("Missing server wind generator")
            row["wind"] = number(wind["MaxOutput"], "wind output", 1e-9)
        for prefix, key in (
            (
                (
                    "Gatling",
                    "RockerLauncher",
                    "RocketLauncher",
                    "RocketTurret",
                    "InteriorTurret",
                ),
                "ammo",
            ),
            (("AtmosphericThruster", "HydrogenThruster", "IonThruster"), "force"),
            ("HydrogenTank", "tank"),
            ("Reactor", "reactor"),
            ("SolarPanel", "solar"),
            ("O2H2Generator", "gas_output"),
        ):
            if kind.startswith(prefix) and key not in row:
                raise ValueError(f"Missing {key} for {kind}")
        return row


def efficiency(curve, density):
    low, high = curve
    return min(1, max(0, (density - low) / (high - low)))
