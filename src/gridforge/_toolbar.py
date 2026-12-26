"""Typed native actions on explicit blocks within the new bundle."""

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


def toolbar(owner, entries, resolve):
    tiles = component(owner, "BlockToolbarServer")["Tiles"]
    if not isinstance(entries, list) or not entries:
        raise ValueError("Expected toolbar entries")
    for entry in entries:
        fields(entry, ("page", "slot", "target", "action"))
        page, slot = entry["page"], entry["slot"]
        if (
            type(page) != int
            or type(slot) != int
            or not 1 <= page <= len(tiles)
            or not 1 <= slot <= len(tiles[page - 1])
        ):
            raise ValueError("Toolbar page or slot out of range")
        row = tiles[page - 1]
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


def reference(lib, plan, index, entity, grid, grid_id, block_id):
    part = plan.parts[index]
    server = lib.content / plan.catalog[part.kind]["source"]
    ui = definition(lib, server, part.kind, "PowerableBlockDefinition")["UIData"]
    label = (
        component(entity, "PowerableBlock")["DisplayName"].get("RawText") or part.kind
    )
    return (
        ui["Icon"],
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
