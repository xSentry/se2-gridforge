"""Targeted edits on native components. Addresses use original grid and block indices."""

from types import SimpleNamespace

from ._prefabs import server_path
from ._groups import group_path
from ._outfit import (
    component,
    configure,
    definition,
    fields,
    inherited,
    item_index,
    native_metadata,
    special,
    stackable,
    stock,
)
from ._prefabs import short
from ._toolbar import group_reference, reference, slot_row, toolbar


def references(edit):
    for key, entity in edit.entities.items():
        if key in edit.removed:
            continue
        for c in entity["ObjectBuilders"]:
            if short(c["Value"]) == "BlockToolbarServerObjectBuilder":
                for page in c["Value"]["Tiles"] or []:
                    for tile in page or []:
                        ref = (tile or {}).get("Reference")
                        if isinstance(ref, dict):
                            yield ref


def groups(grid):
    return component(grid, "CubeGridGroupsComponent")


def find_group(grid, path):
    children = groups(grid).get("Groups") or []
    for name in path:
        matches = [node for node in children if node["DisplayName"] == name]
        if len(matches) != 1:
            raise ValueError(f"Unknown or ambiguous group {path}")
        node = matches[0]
        children = node["SubGroups"] or []
    return node


def member_ids(node):
    yield from node["Blocks"] or []
    for sub in node["SubGroups"] or []:
        yield from member_ids(sub)


def edit_group(edit, row):
    fields(row, ("grid", "path"), ("members", "rename", "remove", "show_in_terminal"))
    i = edit.grid(row["grid"])
    path = group_path(row["path"])
    parent = (
        find_group(edit.grids[i], path[:-1]) if len(path) > 1 else groups(edit.grids[i])
    )
    key = "SubGroups" if len(path) > 1 else "Groups"
    if parent.get(key) is None:
        parent[key] = []
    children = parent[key]
    existing = [v for v in children if v["DisplayName"] == path[-1]]
    if not existing:
        if "members" not in row or "rename" in row or "remove" in row:
            raise ValueError(f"Missing group {path}")
        node = {
            "DisplayName": path[-1],
            "Blocks": [],
            "SubGroups": [],
            "ShowInTerminal": True,
            "Depth": len(path),
        }
        children.append(node)
    else:
        node = find_group(edit.grids[i], path)
    if "remove" in row:
        if row["remove"] is not True or len(row) != 3:
            raise ValueError("Group removal requires remove=true only")
        children.remove(node)
        return
    name = group_path([row.get("rename", path[-1])])[0]
    if any(
        v is not node and v["DisplayName"].casefold() == name.casefold()
        for v in children
    ):
        raise ValueError(f"Duplicate group {name}")
    if name != path[-1]:
        node["DisplayName"] = name
        for ref in references(edit):
            old = ref.get("GroupName") or []
            if ref.get("Grid") == i and tuple(old[: len(path)]) == path:
                old[len(path) - 1] = name
                if len(old) == len(path) and ref.get("Label") == {"RawText": path[-1]}:
                    ref["Label"]["RawText"] = name
    if "show_in_terminal" in row:
        if type(row["show_in_terminal"]) != bool:
            raise ValueError("Expected boolean visibility")
        node["ShowInTerminal"] = row["show_in_terminal"]
    if "members" in row:
        if not isinstance(row["members"], list):
            raise ValueError("Expected member list")
        members = []
        for index in row["members"]:
            ref = edit.target(index if isinstance(index, list) else [i, index])
            if edit.destination(ref) != i:
                raise ValueError("Group member belongs to another grid")
            component(edit.entities[ref], "FunctionalBlock", "PowerableBlock")
            members.append(edit.proxy(ref))
        node["Blocks"] = members
    if not list(member_ids(node)):
        raise ValueError("Empty group")


def target_reference(edit, target):
    if isinstance(target, dict):
        fields(target, ("grid", "group"))
        i = edit.grid(target["grid"])
        path = group_path(target["group"])
        group = find_group(edit.grids[i], path)
        indices = []
        for proxy in member_ids(group):
            address = edit.addresses.get(proxy)
            if not address or edit.destination(address) != i or address in edit.removed:
                raise ValueError("Invalid group member")
            indices.append(address)
        if not indices:
            raise ValueError("Empty target group")
    else:
        ref = edit.target(target)
        i = edit.destination(ref)
        indices = [ref]
    plan = SimpleNamespace(name=i, catalog=edit.bridge.catalog, parts={})
    for index in indices:
        b = edit.blocks[index]
        if not b.get("pose"):
            raise ValueError("Unknown toolbar target geometry")
        plan.parts[index] = SimpleNamespace(kind=b["kind"], lower=b["lower"])
    if isinstance(target, dict):
        return group_reference(
            edit.lib,
            plan,
            path,
            indices,
            {(i, key): edit.entities[key] for key in indices},
            edit.grids[i],
            i,
        )
    return reference(
        edit.lib, plan, ref, edit.entities[ref], edit.grids[i], i, edit.proxy(ref)
    )


def edit_controls(edit, patch):
    previous = {}
    if patch.get("groups"):
        for ref in references(edit):
            if "GroupName" in ref and ref.get("Valid"):
                node = find_group(
                    edit.grids[edit.grid(ref["Grid"])], group_path(ref["GroupName"])
                )
                previous[id(ref)] = (ref, set(member_ids(node)))
    for row in patch.get("devices", []):
        fields(row, ("block", "settings"))
        configure(edit.entities[edit.target(row["block"])], row["settings"])
    for row in patch.get("groups", []):
        edit_group(edit, row)
    for row in patch.get("toolbar", []):
        clear = row.get("clear") is True
        fields(
            row,
            ("block", "page", "slot", *(("clear",) if clear else ("target", "action"))),
        )
        owner = edit.entities[edit.target(row["block"])]
        slots = slot_row(owner, row["page"], row["slot"])
        slots[row["slot"] - 1] = None
        if not clear:
            toolbar(
                owner,
                [{k: v for k, v in row.items() if k != "block"}],
                lambda t: target_reference(edit, t),
            )
    if patch.get("groups") or edit.removed or edit.transfers:
        for i, grid in enumerate(edit.grids):
            used = set()
            for group in groups(grid).get("Groups") or []:
                for proxy in member_ids(group):
                    if (
                        edit.addresses.get(proxy) in edit.transfers
                        and edit.transfers[edit.addresses[proxy]] != i
                    ):
                        raise ValueError(
                            "Update source group membership for transferred block"
                        )
                    if proxy in used or edit.addresses.get(proxy) in edit.removed:
                        raise ValueError(
                            f"Duplicate or removed member in grid {i}. Edit group membership."
                        )
                    used.add(proxy)
    for ref in references(edit):
        if "GroupName" in ref and patch.get("groups") and ref.get("Valid"):
            node = find_group(
                edit.grids[edit.grid(ref["Grid"])], group_path(ref["GroupName"])
            )
            members = set(member_ids(node))
            if not members or (id(ref) in previous and members - previous[id(ref)][1]):
                raise ValueError(
                    "Clear or reassign toolbar slots when adding members to a targeted group"
                )
        if "Block" in ref and type(ref["Block"]) == int:
            target = edit.addresses.get(ref["Block"])
            if target in edit.removed:
                raise ValueError(
                    "Clear or replace toolbar slots targeting a removed block"
                )
            if target in edit.transfers:
                i = edit.destination(target)
                ref.update(
                    Grid=i, GridName=component(edit.grids[i], "CubeGrid")["DisplayName"]
                )
            if target in edit.moved:
                ref["OccupiedCell"] = dict(zip("XYZ", edit.blocks[target]["lower"]))


def inventories(edit, rows, custom):
    # Keep annotations with the specific stack through removals and reindexing.
    if not rows and not edit.removed and not edit.transfers:
        return custom
    devices = {}

    def inventory(ref):
        if ref not in devices:
            storage = component(edit.entities[ref], "Inventory")
            if storage["Items"] is None:
                storage["Items"] = []
            devices[ref] = storage["Items"]
        return devices[ref]

    notes = {}
    for entry in custom:
        ref = tuple((entry["grid"], entry["block"]))
        if ref in edit.removed:
            continue
        index = entry["stack"]
        if type(index) != int or not 0 <= index < len(inventory(ref)):
            raise ValueError("Bad custom stack address")
        notes[ref, index] = entry["custom"]
    items = item_index(edit.lib) if rows else {}
    ids = {}
    for paths in items.values():
        for path in paths:
            item = inherited(edit.lib, path)
            if item["Guid"] in ids:
                raise ValueError("Ambiguous item definition")
            ids[item["Guid"]] = path, item
    removed = set()
    touched = set()
    for row in rows:
        ref = edit.target(row.get("block"))
        stacks = inventory(ref)
        kind = edit.blocks[ref]["kind"]
        if not kind:
            raise ValueError("Unknown inventory block")
        server = server_path(edit.lib, edit.bridge.catalog[kind])
        if "add" in row:
            touched.add(ref)
            fields(row, ("block", "add"))
            temp = {
                "ObjectBuilders": [
                    {
                        "Value": {
                            **component(edit.entities[ref], "Inventory"),
                            "Items": [],
                        }
                    }
                ]
            }
            stock(edit.lib, items, server, kind, temp, [row["add"]])
            if "custom" in row["add"]:
                notes[ref, len(stacks)] = row["add"]["custom"]
            stacks.extend(component(temp, "Inventory")["Items"])
            continue
        fields(
            row,
            ("block", "stack"),
            ("amount", "metadata", "remove", "custom", "clear_custom"),
        )
        index = row["stack"]
        if (
            type(index) != int
            or not 0 <= index < len(stacks)
            or (ref, index) in removed
        ):
            raise ValueError("Invalid stack index")
        stack = stacks[index]
        if "remove" in row:
            if len(row) != 3 or row["remove"] is not True:
                raise ValueError("Expected remove=true only")
            if not kind.startswith("CargoContainer") and stack["MetaData"] is not None:
                raise ValueError("Cannot remove an installed resource cell")
            removed.add((ref, index))
            continue
        if "custom" in row:
            notes[ref, index] = row["custom"]
        if "clear_custom" in row:
            if row["clear_custom"] is not True or "custom" in row:
                raise ValueError("Expected clear_custom=true only")
            notes.pop((ref, index), None)
        if "metadata" in row or "amount" in row:
            path, item = ids[stack["Definition"]]
            if "amount" in row:
                amount = row["amount"]
                if (
                    not stackable(item)
                    or type(amount) != int
                    or not 1 <= amount <= 2147483647
                ):
                    raise ValueError("Expected a positive stackable amount")
                if amount > stack["Amount"]:
                    touched.add(ref)
                stack["Amount"] = amount
            if "metadata" in row:
                spec = special(edit.lib, path, item)
                if not spec:
                    raise ValueError("Unsupported item metadata")
                meta = native_metadata(spec, row["metadata"])
                old = stack["MetaData"]
                if old and any(
                    old.get(k) != v
                    for k, v in spec[1].items()
                    if k not in ("FillRatio", "Ammo")
                ):
                    raise ValueError(
                        "Cannot replace a different metadata type or projectile"
                    )
                stack["MetaData"] = {**(old or {}), **meta}
    result = []
    for ref, stacks in devices.items():
        kept = []
        for index, stack in enumerate(stacks):
            if (ref, index) in removed:
                continue
            if (ref, index) in notes:
                result.append(
                    {
                        "grid": edit.destination(ref),
                        "block": edit.final_index(ref),
                        "stack": len(kept),
                        "custom": notes[ref, index],
                    }
                )
            kept.append(stack)
        stacks[:] = kept
        if ref in touched:
            kind = edit.blocks[ref]["kind"]
            server = server_path(edit.lib, edit.bridge.catalog[kind])
            limits = definition(edit.lib, server, kind, "InventoryDefinition")
            if limits.get("MaxVolume") or (
                limits.get("MaxStacks") is not None
                and len(stacks) > limits["MaxStacks"]
            ):
                raise ValueError("Unsupported volume or excessive stacks")
            seen = set()
            mass = 0
            for stack in stacks:
                item = ids[stack["Definition"]][1]
                if stackable(item) and item["Guid"] in seen:
                    raise ValueError("Change the existing stack amount instead")
                seen.add(item["Guid"])
                mass += item["MassPerUnit"] * stack["Amount"]
            if mass > limits["MaxMass"]:
                raise ValueError("Cargo exceeds container mass limit")
    return result
