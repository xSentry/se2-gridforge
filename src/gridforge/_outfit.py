"""Typed overrides on private copies of installed server prefabs."""

from ._prefabs import short
from .project import read
from .systems import number


def component(entity, *names):
    types = {name + "ObjectBuilder" for name in names}
    matches = [
        r["Value"] for r in entity["ObjectBuilders"] if short(r["Value"]) in types
    ]
    if len(matches) != 1:
        raise ValueError(f"Expected one {' or '.join(names)} component")
    return matches[0]


def fields(row, required, optional=()):
    if (
        not isinstance(row, dict)
        or not set(required) <= row.keys()
        or row.keys() - set(required) - set(optional)
    ):
        raise ValueError(f"Expected {required} with optional {optional}")


def inherited(lib, path):
    result = {}
    for layer in reversed(list(lib.chain(path))):
        result.update(layer)
    return result


def definition(lib, server, kind, suffix):
    paths = [
        p
        for p in server.parent.glob("*.def")
        if p.stem.startswith(kind + "_") and p.stem.endswith(suffix)
    ]
    if ":" in kind:
        paths = [
            p
            for p in lib.profile.component_paths(kind, lib.content)
            if read(p)["$Type"].endswith(suffix + "ObjectBuilder")
        ]
    if len(paths) != 1:
        raise ValueError(f"Expected one {suffix} for {kind}")
    return inherited(lib, paths[0])


def item_index(lib):
    result = {}
    for folder in ("Items", "Components", "CharacterTools"):
        for path in (lib.content / folder).rglob("*.def"):
            row = read(path)["$Value"]
            if "MassPerUnit" in row and "DisplayName" in row:
                result.setdefault(row["DisplayName"], []).append(path)
    return result


def stackable(row):
    return (
        row.get("Flags") == "Stackable"
        and row.get("DefaultMetaData") is None
        and row.get("Type") in ("Component", "Item")
    )


def special(lib, path, row):
    meta = row.get("DefaultMetaData")
    if short(meta) == "ResourceContainerItemMetaData":
        return "fill_ratio", meta, 1
    for tool in ("Pistol", "Rifle", "RocketLauncher"):
        if row.get("DisplayName") != "Weapon" + tool:
            continue
        folder = lib.content / "CharacterTools" / tool
        servers = list(folder.rglob(tool + "_Server.def"))
        if not path.is_relative_to(folder) or len(servers) != 1:
            raise ValueError(f"Unresolved tool for {tool}")
        guns = [
            v
            for v in lib.rows(servers[0]).values()
            if short(v) == "ProjectileWeaponBaseComponentObjectBuilder"
        ]
        if (
            len(guns) != 1
            or not guns[0].get("Projectile")
            or type(guns[0].get("Ammo")) != int
        ):
            raise ValueError(f"Missing tool defaults for {tool}")
        return (
            "ammo",
            {
                "$Type": "Game2:Keen.Game2.Simulation.WorldObjects.Items.GunItemMetaData",
                "Projectile": guns[0]["Projectile"],
            },
            guns[0]["Ammo"],
        )


def available_items(lib):
    result = {}
    for name, paths in item_index(lib).items():
        if len(paths) == 1:
            row = inherited(lib, paths[0])
            if stackable(row):
                result[name] = {"type": row["Type"], "mass": row["MassPerUnit"]}
            elif spec := special(lib, paths[0], row):
                result[name] = {
                    "type": row["Type"],
                    "mass": row["MassPerUnit"],
                    "metadata": spec[0],
                    "maximum": spec[2],
                    "native": native_metadata(spec, {spec[0]: spec[2]}),
                }
    return result


def native_metadata(spec, data):
    """Accept the short form or a complete native record for this exact item."""
    field, defaults, limit = spec
    key = "Ammo" if field == "ammo" else "FillRatio"
    if isinstance(data, dict) and "$Type" in data:
        fields(data, set(defaults) | {key})
        if any(data[k] != v for k, v in defaults.items() if k != key):
            raise ValueError(
                "Metadata type or definition does not match installed item"
            )
        value = data[key]
    else:
        fields(data, (field,))
        value = data[field]
    number(value, field, 0, limit)
    if field == "ammo" and type(value) != int:
        raise ValueError("Expected integer ammo")
    # SE2 requires the type discriminator first, independent of input key order.
    return {"$Type": defaults["$Type"], **defaults, key: value}


def stock(lib, items, server, kind, entity, stacks):
    inventory = component(entity, "Inventory")
    if inventory["Items"] or not isinstance(stacks, list) or not stacks:
        raise ValueError("Supply stacks for an empty inventory")
    limits = definition(lib, server, kind, "InventoryDefinition")
    allowed = limits.get("WhitelistedItems")
    cargo = (
        kind.startswith("CargoContainer")
        and limits.get("WhitelistedTypes") == "PresetAll"
        and allowed == []
    )
    filtered = (
        limits.get("WhitelistedTypes") == "Item"
        and isinstance(allowed, list)
        and bool(allowed)
    )
    if not (cargo or filtered) or limits.get("MaxVolume", 0) != 0:
        raise ValueError("Unsupported cargo filter or volume limit")
    if limits["MaxStacks"] is not None and len(stacks) > limits["MaxStacks"]:
        raise ValueError("Too many stacks")
    mass = 0
    packed = []
    seen = set()
    for stack in stacks:
        fields(stack, ("item", "amount"), ("metadata", "custom"))
        name, amount = stack["item"], stack["amount"]
        if not isinstance(name, str) or len(items.get(name, ())) != 1:
            raise ValueError(f"Missing or ambiguous item {name}")
        row = inherited(lib, items[name][0])
        meta = None
        if stackable(row):
            if "metadata" in stack or row["Guid"] in seen:
                raise ValueError(f"Invalid metadata or duplicate stack {name}")
            seen.add(row["Guid"])
        else:
            spec = special(lib, items[name][0], row)
            if not spec or not cargo or amount != 1:
                raise ValueError(f"Unsupported item or quantity {name}")
            meta = native_metadata(spec, stack.get("metadata"))
        if filtered and (row["Type"] != "Item" or row["Guid"] not in allowed):
            raise ValueError(f"Inventory rejects {name}")
        if type(amount) != int or not 1 <= amount <= 2147483647:
            raise ValueError("Expected positive integer stack amount")
        mass += number(row["MassPerUnit"], "item mass", 1e-12) * amount
        packed.append(
            {
                "Definition": row["Guid"],
                "Amount": amount,
                "MetaData": meta,
            }
        )
    if mass > number(limits["MaxMass"], "cargo capacity"):
        raise ValueError("Cargo exceeds container mass limit")
    inventory["Items"] = packed


SWITCHES = {
    "enabled": (("PowerableBlock",), "Enabled"),
    "show_on_hud": (("PowerableBlock", "FunctionalBlock"), "ShowOnHud"),
    "cockpit_control": (("ToggleWithLightsServerComponent",), "CockpitControl"),
    "target_based_gyro": (("Cockpit",), "TargetBasedGyro"),
    "stall_warning": (("Cockpit",), "StallWarningEnabled"),
}


def configure(entity, settings):
    if not isinstance(settings, dict):
        raise ValueError("Expected device settings object")
    for key, v in settings.items():
        if key in SWITCHES:
            names, field = SWITCHES[key]
            if type(v) != bool:
                raise ValueError(f"Expected boolean {key}")
            component(entity, *names)[field] = v
        elif key == "name":
            if (
                not isinstance(v, str)
                or not v.strip()
                or len(v) > 128
                or not v.isprintable()
            ):
                raise ValueError("Expected printable device name up to 128 characters")
            component(entity, "PowerableBlock", "FunctionalBlock")["DisplayName"] = {
                "RawText": v
            }
        elif key == "brightness":
            component(entity, "Light")["LightBrightness"] = number(v, key, 0, 100)
        elif key == "color":
            if not isinstance(v, list) or len(v) != 3:
                raise ValueError("Expected normalized RGB")
            component(entity, "Light")["LightColor"] = dict(
                zip("XYZW", [number(x, key, 0, 1) for x in v] + [1])
            )
        elif key == "override_power":
            component(entity, "Thruster")["OverridePower"] = number(v, key, 0, 1)
        elif key == "fill_ratio":
            component(entity, "ResourceContainerInventory")
            items = component(entity, "Inventory")["Items"]
            if (
                len(items) != 1
                or short(items[0].get("MetaData")) != "ResourceContainerItemMetaData"
            ):
                raise ValueError("Expected one installed resource cell")
            items[0]["MetaData"]["FillRatio"] = number(v, key, 0, 1)
        else:
            raise ValueError(f"Unsupported setting {key}")
