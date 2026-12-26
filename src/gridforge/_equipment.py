"""Private equipment reports and GridForge-only stack annotations."""

from hashlib import sha256
from math import degrees

from ._outfit import component, fields
from ._prefabs import short
from .project import read

SIDECAR = "gridforge-items.json"


def annotations(config, plans):
    indices = {p.name: i for i, p in enumerate(plans)}
    result = []
    for device in (config or {}).get("devices", []):
        name, index = device["block"]
        for i, stack in enumerate(device.get("inventory", [])):
            if "custom" in stack:
                result.append(
                    {
                        "grid": indices[name],
                        "block": index,
                        "stack": i,
                        "custom": stack["custom"],
                    }
                )
    return result


def payload(folder, rows):
    return {
        "format": "gridforge-items-1",
        "grid_sha256": sha256((folder / "grid.json.vrb").read_bytes()).hexdigest(),
        "items": rows,
    }


def load_annotations(folder, files):
    path = folder / SIDECAR
    if SIDECAR not in files and not path.exists():
        return []
    if not path.is_file() or sha256(path.read_bytes()).hexdigest() != files.get(
        SIDECAR
    ):
        raise ValueError("Missing or modified GridForge item file")
    data = read(path)
    fields(data, ("format", "grid_sha256", "items"))
    if (
        not isinstance(data["items"], list)
        or not data["items"]
        or data != payload(folder, data["items"])
    ):
        raise ValueError("GridForge item file does not match the binary grid")
    return data["items"]


def attach(rows, stacks):
    for row in rows:
        fields(row, ("grid", "block", "stack", "custom"))
        key = tuple(row[k] for k in ("grid", "block", "stack"))
        if (
            any(type(i) != int or i < 0 for i in key)
            or key not in stacks
            or "custom" in stacks[key]
        ):
            raise ValueError("Unknown or duplicate custom item address")
        stacks[key]["custom"] = row["custom"]


def equipment(bundle, rows):
    """Resolve bundle aliases to [grid, block] addresses without moving entities."""
    builders = bundle["Builders"]
    grids = builders[: bundle["Roots"]]
    result = {
        "grids": [],
        "groups": [],
        "toolbar_groups": [],
        "toolbar": [],
        "links": [],
        "items": [],
    }
    proxies = dict(
        zip(bundle.get("Entities", range(len(builders))), builders, strict=True)
    )
    addresses = {}
    stacks = {}
    for i, grid in enumerate(grids):
        result["grids"].append(component(grid, "CubeGrid")["DisplayName"])
        for j, child in enumerate(component(grid, "HierarchyComponent")["Children"]):
            entity = child["Value"]
            addresses[entity["$ObjectId"]] = [i, j]
            inventory = 0
            for part in entity["ObjectBuilders"]:
                value = part["Value"]
                if short(value) in ("HingeObjectBuilder", "PistonObjectBuilder"):
                    link = {
                        "base": [i, j],
                        "head": value.get("ConnectedEntity"),
                        "velocity": value.get("Velocity"),
                        "force": value.get("Force"),
                    }
                    if "Angle" in value:
                        link["angle"] = degrees(value["Angle"])
                        link["vertical_offset"] = value.get("VerticalOffset", 0)
                    else:
                        link["extension"] = value.get("CurrentPosition")
                    result["links"].append(link)
                if short(value) == "InventoryObjectBuilder":
                    for k, s in enumerate(value["Items"] or []):
                        key = i, j, k
                        record = {
                            "grid": i,
                            "block": j,
                            "inventory": inventory,
                            "stack": k,
                            "definition": s["Definition"],
                            "amount": s["Amount"],
                            "metadata": s["MetaData"],
                        }
                        result["items"].append(record)
                        if inventory == 0:
                            stacks[key] = record
                    inventory += 1
                if short(value) == "BlockToolbarServerObjectBuilder":
                    for page, tiles in enumerate(value["Tiles"] or [], 1):
                        for slot, tile in enumerate(tiles or [], 1):
                            if tile is None:
                                continue
                            target = (tile or {}).get("Reference") or {}
                            result["toolbar"].append(
                                {
                                    "owner": [i, j],
                                    "page": page,
                                    "slot": slot,
                                    "action": tile.get("Action"),
                                    "reference": target,
                                }
                            )
                            if "GroupName" in target:
                                result["toolbar_groups"].append(
                                    {
                                        "owner": [i, j],
                                        "page": page,
                                        "slot": slot,
                                        "grid": target["Grid"],
                                        "group": target["GroupName"],
                                        "action": tile["Action"],
                                    }
                                )
    attach(rows, stacks)
    for link in result["links"]:
        oid = proxies.get(link["head"])
        link["head"] = addresses.get(oid) if type(oid) == int else None
    for tile in result["toolbar"]:
        target = tile["reference"]
        oid = proxies.get(target.get("Block"))
        if type(oid) == int:
            tile["target"] = addresses.get(oid)

    def visit(i, groups, parent):
        for group in groups or []:
            path = parent + [group["DisplayName"]]
            members = []
            for ref in group["Blocks"] or []:
                oid = proxies.get(ref) if type(ref) == int else None
                members.append(addresses.get(oid) if type(oid) == int else None)
            result["groups"].append(
                {
                    "grid": i,
                    "path": path,
                    "members": members,
                    "show_in_terminal": group["ShowInTerminal"],
                }
            )
            visit(i, group["SubGroups"], path)

    for i, grid in enumerate(grids):
        for part in grid["ObjectBuilders"]:
            if short(part["Value"]) == "CubeGridGroupsComponentObjectBuilder":
                visit(i, part["Value"]["Groups"], [])
    return result
