"""Typed native actions on explicit blocks within the new bundle."""

from ._prefabs import server_path
from ._outfit import component, definition, fields

SYSTEM = "Game2:Keen.Game2.Simulation.GameSystems.Toolbars."
ACTIONS = SYSTEM + "Actions."
DETAILS = "Keen.Game2.Simulation.StreamedUI.Terminal.ControlPanel.BlockDetails."
BUTTONS = (
    ("Door", "Door", ("open", "close")),
    ("TimerBlock", "Timer", ("start", "trigger", "pause", "reset", "restart")),
    ("Connector", "Connector", ("connect", "disconnect")),
    ("MagneticBlock", "Magnetic", ("lock", "unlock")),
)


def command(entity, action):
    if isinstance(entity, tuple):
        first = command(entity[0], action)
        if any(command(member, action) != first for member in entity[1:]):
            raise ValueError(f"Group members require different commands for {action}")
        return first
    if action in ("auto", "charge", "discharge"):
        component(entity, "ResourceContainer", "ResourceContainerInventory")
        return {
            "$Type": ACTIONS + "DetailModelSetToolbarAction",
            "DetailModelType": DETAILS + "ResourceContainerBlockDetailModel",
            "PropertyName": "Mode",
            "Value": {
                "$Type": "Game2:Keen.Game2.Simulation.WorldObjects.CubeBlocks.ResourceDistribution.Resources.ContainerMode",
                "$Value": action.capitalize(),
            },
        }
    if action in ("toggle", "on", "off"):
        component(entity, "PowerableBlock")
        operation = "Toggle" if action == "toggle" else "Set"
        result = {
            "$Type": ACTIONS + "DetailModel" + operation + "ToolbarAction",
            "DetailModelType": DETAILS + "PowerableBlockDetailModel",
            "PropertyName": "Enabled",
        }
        if operation == "Set":
            result["Value"] = {
                "$Type": "System.Runtime:System.Boolean",
                "$Value": action == "on",
            }
        return result
    if action == "reverse":
        motor = component(entity, "Piston", "Hinge")
        model = "Piston" if motor["$Type"].endswith(".PistonObjectBuilder") else "Hinge"
    else:
        for name, model, actions in BUTTONS:
            if action in actions:
                component(entity, name)
                break
        else:
            raise ValueError(f"Unknown toolbar action {action}")
    return {
        "$Type": ACTIONS + "DetailModelButtonToolbarAction",
        "DetailModelType": DETAILS + model + "BlockDetailModel",
        "MethodName": action.capitalize(),
    }


def slot_row(owner, page, slot):
    tiles = component(owner, "BlockToolbarServer")["Tiles"]
    if (
        type(page) != int
        or type(slot) != int
        or not 1 <= page <= len(tiles or [])
        or not 1 <= slot <= len(tiles[page - 1] or [])
    ):
        raise ValueError("Toolbar page or slot out of range")
    return tiles[page - 1]


def toolbar(owner, entries, resolve):
    if not isinstance(entries, list) or not entries:
        raise ValueError("Expected toolbar entries")
    for entry in entries:
        fields(entry, ("page", "slot", "target", "action"))
        page, slot = entry["page"], entry["slot"]
        row = slot_row(owner, page, slot)
        if row[slot - 1] is not None:
            raise ValueError("Occupied toolbar slot")
        icon, reference, entity = resolve(entry["target"])
        row[slot - 1] = {
            "$Type": ACTIONS + "ToolbarActionTile",
            "Icon": icon,
            "Overlays": [],
            "Reference": reference,
            "Action": command(entity, entry["action"]),
        }


def icon(lib, plan, index, entity):
    part = plan.parts[index]
    server = server_path(lib, plan.catalog[part.kind])
    block = component(entity, "PowerableBlock", "FunctionalBlock")
    suffix = (
        "PowerableBlockDefinition"
        if block["$Type"].endswith(".PowerableBlockObjectBuilder")
        else "FunctionalBlockDefinition"
    )
    return definition(lib, server, part.kind, suffix)["UIData"]["Icon"]


def group_reference(lib, plan, path, indices, children, grid, grid_id):
    members = tuple(children[plan.name, index] for index in indices)
    image = icon(lib, plan, indices[0], members[0])
    return (
        image,
        {
            "$Type": SYSTEM + "Targets.ToolbarActionGroup",
            "GroupName": list(path),
            "Grid": grid_id,
            "Label": {"RawText": path[-1]},
            "Valid": True,
            "GridName": component(grid, "CubeGrid")["DisplayName"],
            "GroupIcon": image,
        },
        members,
    )


def reference(lib, plan, index, entity, grid, grid_id, block_id):
    part = plan.parts[index]
    label = (
        component(entity, "PowerableBlock", "FunctionalBlock")["DisplayName"].get(
            "RawText"
        )
        or part.kind
    )
    return (
        icon(lib, plan, index, entity),
        {
            "$Type": SYSTEM + "Targets.ToolbarActionBlock",
            "Block": block_id,
            "Grid": grid_id,
            "OccupiedCell": dict(zip("XYZ", part.lower)),
            "Valid": True,
            "Label": {"RawText": label},
            "GridName": component(grid, "CubeGrid")["DisplayName"],
            "Composite": entity["Definition"],
        },
        entity,
    )
