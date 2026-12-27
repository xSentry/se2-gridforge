"""Apply a private edit script to the original native bundle, never a rebuilt plan."""

import os
import shutil
from hashlib import sha256
from uuid import UUID

from ._edit_equipment import edit_controls, inventories
from ._edit_geometry import geometry
from ._equipment import SIDECAR, equipment, load_annotations, payload
from ._outfit import component, fields
from ._prefabs import short
from .blueprint import convert, dump, execute
from .project import read


def children(grid):
    return component(grid, "HierarchyComponent")["Children"]


class Editor:
    def __init__(self, bridge, scene, bundle, schema, defaults):
        self.bridge, self.scene, self.schema = bridge, scene, schema
        self.lib, self.grid_rows, _, self.root = defaults
        self.bundle = bundle
        self.grids = bundle["Builders"][: bundle["Roots"]]
        self.children = [children(g) for g in self.grids]
        self.blocks = {}
        self.entities = {}
        self.removed = set()
        self.moved = set()
        self.pcu = 0
        self.transfers = {}
        oid = 0
        original = {}
        for i, (grid, source) in enumerate(
            zip(self.grids, scene["grids"], strict=True)
        ):
            if grid["$ObjectId"] != oid:
                raise ValueError("Unsupported grid object layout")
            oid += 1
            for j, (row, block) in enumerate(
                zip(self.children[i], source["blocks"], strict=True)
            ):
                key = i, j
                obj = row["Value"]
                if obj["$ObjectId"] != oid or children(obj):
                    raise ValueError("Unsupported nested child entities")
                self.entities[key] = obj
                self.blocks[key] = block
                original[oid] = key
                oid += 1
        self.next_id = oid
        n = len(self.grids)
        if bundle["Entities"] != list(range(len(bundle["Builders"]))):
            raise ValueError("Unsupported entity proxy layout")
        self.addresses = {}
        for proxy, alias in enumerate(bundle["Builders"][n:], n):
            if type(alias) != int or alias not in original:
                raise ValueError("Unsupported external entity alias")
            self.addresses[proxy] = original[alias]
        self.proxies = {v: k for k, v in self.addresses.items()}

    def destination(self, key):
        return self.transfers.get(key, key[0])

    def grid(self, i):
        if type(i) != int or not 0 <= i < len(self.grids):
            raise ValueError(f"Unknown grid {i}")
        return i

    def target(self, ref):
        if (
            not isinstance(ref, list)
            or len(ref) != 2
            or type(ref[0]) != int
            or type(ref[1]) not in (int, str)
            or tuple(ref) not in self.entities
            or tuple(ref) in self.removed
        ):
            raise ValueError(f"Missing or removed block {ref}")
        return tuple(ref)

    def proxy(self, key):
        if key not in self.proxies:
            index = len(self.grids) + len(self.addresses)
            self.proxies[key] = index
            self.addresses[index] = key
        return self.proxies[key]

    def final_index(self, ref):
        return self.order[self.destination(ref)].index(ref)

    def apply(self, patch, custom):
        fields(
            patch, (), ("blocks", "groups", "devices", "inventory", "toolbar", "links")
        )
        if any(
            not isinstance(rows, list) or any(not isinstance(r, dict) for r in rows)
            for rows in patch.values()
        ):
            raise ValueError("Expected arrays of edit objects")
        geometry(self, patch.get("blocks", []), patch.get("links", []))
        self.order = [[] for g in self.grids]
        for key in self.entities:
            if key not in self.removed and key not in self.transfers:
                self.order[key[0]].append(key)
        for key, dest in self.transfers.items():
            self.order[dest].append(key)
        edit_controls(self, patch)
        return inventories(self, patch.get("inventory", []), custom)

    def finish(self):
        # Keep child GUIDs and proxy IDs stable. $ObjectId is the serializer's
        # traversal ordinal and changes when earlier children are inserted or removed.
        entries = {
            id(row["Value"]): row for children in self.children for row in children
        }
        oid = 0
        for i, grid in enumerate(self.grids):
            grid["$ObjectId"] = oid
            oid += 1
            rows = [entries[id(self.entities[key])] for key in self.order[i]]
            used = set()
            for key, row in zip(self.order[i], rows):
                if row["Key"] in used:
                    if key not in self.transfers:
                        raise ValueError("Duplicate child key")
                    n = len(rows)
                    while (
                        guid := str(UUID(bytes=bytes(8) + n.to_bytes(8, "little")))
                    ) in used:
                        n += 1
                    row["Key"] = guid
                used.add(row["Key"])
            self.children[i][:] = rows
            self.scene["grids"][i]["blocks"] = [
                self.blocks[key] for key in self.order[i]
            ]
            for row in self.children[i]:
                row["Value"]["$ObjectId"] = oid
                oid += 1
        aliases = {
            k: self.entities[v]["$ObjectId"]
            for k, v in self.addresses.items()
            if v not in self.removed
        }
        self.bundle["Entities"] = [*range(len(self.grids)), *aliases]
        self.bundle["Builders"] = [*self.grids, *aliases.values()]


def keep_manifest(original, edited, order):
    """Tell the helper which component slots can reuse original binary objects."""
    rows = []

    def keep(i, old, new, before, after, dest):
        slots = []
        for k, r in enumerate(before["ObjectBuilders"]):
            if old < 0 and short(r["Value"]) == "HierarchyComponentObjectBuilder":
                continue
            if after is None or r == after["ObjectBuilders"][k]:
                slots.append(k)
        rows.append([i, old, new, dest, *slots])

    locations = {}
    for i in range(original["Roots"]):
        dest = edited["Builders"][i]
        keep(i, -1, -1, original["Builders"][i], dest, i)
        for j, row in enumerate(children(dest)):
            key = order[i][j]
            locations[key] = (i, j, row["Value"])
    for i in range(original["Roots"]):
        for j, row in enumerate(children(original["Builders"][i])):
            dest, index, entity = locations.get((i, j), (i, -2, None))
            keep(i, j, index, row["Value"], entity, dest)
    return rows


def stage_edit(args, bridge, temp, native, data, original, schema, out):
    from .blueprint_write import (
        factory,
        paint_changes,
        repair_names,
        verify,
        verify_fields,
    )
    from .installation import identity

    files = data["files"]
    allowed = {"grid.json.vrb", "snapshot.vrb", "icon.png", ".container-info", SIDECAR}
    for path in native.iterdir():
        if (
            path.name not in allowed
            or not path.is_file()
            or sha256(path.read_bytes()).hexdigest() != files.get(path.name)
        ):
            raise ValueError("Unexpected or changed file in imported native folder")
    if set(files) != {p.name for p in native.iterdir()}:
        raise ValueError("Missing import files")
    convert(original, bridge.catalog, bridge.index, bridge.sources)
    if paint_changes(data, original):
        raise ValueError(
            "Use the original imported scene and specify changes in the patch"
        )
    raw = temp / "original-grid.json"
    grid = read(raw)
    editor = Editor(
        bridge,
        original,
        grid["$Value"],
        schema,
        factory(bridge, args.sdk or os.environ.get("GRIDFORGE_SDK")),
    )
    if args.action == "motion":
        from .motion import run_motion

        summary = run_motion(editor, read(args.scenario), out)
        if identity(bridge.game, bridge.version) != bridge.key:
            raise ValueError("Installation changed during motion check")
        out.rename(args.output)
        return dict(output=str(args.output), **summary)
    patch = read(args.patch)
    custom = load_annotations(native, files)
    if custom:
        equipment(grid["$Value"], custom)
    notes = editor.apply(patch, custom)
    editor.finish()
    source = read(raw)["$Value"]
    edited = source != editor.bundle
    entities = {str(i): grid for i, grid in enumerate(editor.grids)}
    for i, rows in enumerate(editor.children):
        for j, row in enumerate(rows):
            entities[f"{i}/{j}"] = row["Value"]
    repairs = repair_names(
        original, {key: obj.get("DebugName") for key, obj in entities.items()}, bridge
    )
    for key, name in repairs.items():
        entities[key]["DebugName"] = name
    changed = edited or bool(repairs)
    count = sum(len(r) for r in editor.order)
    if not changed:
        shutil.copyfile(native / "grid.json.vrb", out / "grid.json.vrb")
        shutil.copyfile(native / "snapshot.vrb", out / "snapshot.vrb")
    else:
        stage = temp / "input"
        stage.mkdir()
        dump(stage / "grid.json", grid)
        dump(stage / "snapshot.json", schema)
        dump(stage / "keep.json", keep_manifest(source, editor.bundle, editor.order))
        dump(stage / "ids.json", editor.bundle["Entities"])
        execute(
            [
                *bridge.cmd,
                stage,
                temp / "edited.json",
                "edit",
                out,
                native,
                raw,
                stage / "keep.json",
            ]
        )
        if schema == read(temp / "snapshot.json"):
            shutil.copyfile(native / "snapshot.vrb", out / "snapshot.vrb")
        execute(
            [
                *bridge.cmd,
                out,
                temp / "reread.json",
                "review",
                temp / "verified-schema.json",
                temp / "verified-grid.json",
                stage / "ids.json",
            ]
        )
        verify(original, read(temp / "reread.json"))
        if schema["$Value"] != read(temp / "verified-schema.json")["$Value"]:
            raise ValueError("Edited snapshot changed on reread")
        actual = read(temp / "verified-grid.json")["$Value"]
        verify_fields(editor.bundle, actual)
        if notes:
            equipment(actual, notes)
    if notes:
        if notes == custom and not changed:
            shutil.copyfile(native / SIDECAR, out / SIDECAR)
        else:
            dump(out / SIDECAR, payload(out, notes))
    refresh = edited and not args.no_thumbnail
    if refresh:
        from .blueprint_write import render_icon

        render_icon(
            read(temp / "reread.json"),
            bridge,
            temp,
            out,
            args.sdk or os.environ.get("GRIDFORGE_SDK"),
        )
    elif "icon.png" in files:
        shutil.copyfile(native / "icon.png", out / "icon.png")
    if ".container-info" in files:
        info = read(native / ".container-info")
        meta = info["$Value"]["Meta"]
        if args.name is not None:
            if not args.name.strip():
                raise ValueError("Supply a display name")
            meta["UserInfo"]["DisplayName"] = {"RawText": args.name.strip()}
        if editor.removed or any("add" in row for row in patch.get("blocks", [])):
            meta["BlockCount"] = count
            if type(meta.get("PCU")) == int:
                meta["PCU"] += editor.pcu
        if info == read(native / ".container-info"):
            shutil.copyfile(native / ".container-info", out / ".container-info")
        else:
            dump(out / ".container-info", info)
    elif args.name is not None:
        raise ValueError("Source has no container metadata to rename")
    if identity(bridge.game, bridge.version) != bridge.key:
        raise ValueError("Installation changed during edit")
    from ._profile import save_manifest

    save_manifest(bridge, original, out)
    out.rename(args.output)
    return {
        "output": str(args.output),
        "blocks": count,
        "repaired_debug_names": len(repairs),
        "roots": len(editor.grids),
        "custom_items": len(notes),
        "verified": "offline native fields and snapshot"
        if changed
        else "original binary pair copied",
        "thumbnail": refresh,
        "original_icon": not refresh and "icon.png" in files,
    }
