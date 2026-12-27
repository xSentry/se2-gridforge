"""Experimental offline staging. Never publish or replace a player's library item."""

import math
import os
import shutil
import tempfile
from hashlib import sha256
from pathlib import Path
from uuid import UUID

from ._assembly import assemble
from ._equipment import SIDECAR, annotations, equipment, load_annotations, payload
from ._joints import quaternion
from ._outfit import component
from ._prefabs import BLOCK_TYPES, Prefabs, instantiate, short, snapshot
from .blueprint import (
    Bridge,
    convert,
    dump,
    ensure_title,
    execute,
    game_code,
    select_game,
)
from .catalog import fingerprint
from .project import parse, read
from .render import PAINT
from .rotation import BY_DIRECTION

GRID_DEBUG_NAME = "Grid_ServerComposite"


def block_debug_name(kind, bridge=None):
    if ":" in kind and bridge:
        return Path(bridge.catalog[kind]["composition"]).stem
    return kind + "_ServerComposition"


def repair_names(scene, names, bridge):
    """Resolve missing native entity names without changing existing names."""
    repairs = {}
    for i, grid in enumerate(scene["grids"]):
        if not (names[str(i)] or "").strip():
            path = bridge.game / "GameData/Vanilla/Content/System/Grid/Grid_Server.def"
            if grid["id"] != read(path)["$Value"]["_entity"]["Definition"]:
                raise ValueError(f"Unknown grid DebugName at {i}")
            repairs[str(i)] = GRID_DEBUG_NAME
        for j, block in enumerate(grid["blocks"]):
            key = f"{i}/{j}"
            if (names[key] or "").strip():
                continue
            kind = bridge.index.get(block["id"])
            if not kind:
                raise ValueError(f"Unknown block DebugName at {key}")
            repairs[key] = block_debug_name(kind, bridge)
    return repairs


def paint_changes(data, original):
    changes = {}
    for i, grid in enumerate(data["grids"]):
        for j, block in enumerate(grid["blocks"]):
            if i >= len(original["grids"]) or j >= len(original["grids"][i]["blocks"]):
                raise ValueError("Grid membership changed")
            before = original["grids"][i]["blocks"][j]
            # Scenes imported before piston travel was exposed lack this field.
            if "extension" not in block:
                before.pop("extension", None)
            hsv = block["hsv"]
            if hsv != before["hsv"]:
                if (
                    not isinstance(hsv, list)
                    or len(hsv) != 4
                    or any(type(v) not in (int, float) or not 0 <= v <= 1 for v in hsv)
                ):
                    raise ValueError("Expected normalized HSVA")
                changes[f"{i}/{j}"] = hsv
                before["hsv"] = hsv
    if data["grids"] != original["grids"] or data["roots"] != original["roots"]:
        raise ValueError("Only hsv edits are supported on imported scenes")
    return changes


def structural_rows(spec):
    return {
        key: {"$Type": kind} if kind else None
        for key, kind in zip(spec["Components"], spec["ObjectBuilders"], strict=True)
    }


def factory(bridge, sdk):
    if not sdk:
        raise ValueError("Supply the Mod SDK with --sdk or GRIDFORGE_SDK")
    lib = Prefabs(bridge.game, sdk)
    lib.profile = getattr(getattr(bridge, "catalog", None), "profile", None)
    grid_path = "System/Grid/Grid_Server.def"
    root = lib.definition(lib.content / grid_path)["_entity"]["Definition"]
    grid, _ = lib.resolve(grid_path, GRID_DEBUG_NAME + ".def", root)
    schema = {
        "$Bundles": {
            "Game2": bridge.version,
            "VRage": bridge.version,
            "System.Runtime": "1.0.0.0",
        },
        "$Type": "VRage:Keen.VRage.DCS.Serialization.EOBUpdateContext",
        "$Value": {"Snapshots": {root: snapshot(root, grid)}},
    }
    return lib, grid, schema, root


def create_grid(plan, bridge, schema, root, name, *, lib=None, grid_rows=None):
    """Build fresh entities from installed defaults or a legacy structural schema."""
    templates = schema["$Value"]["Snapshots"]
    lookup = {name: key for key, name in bridge.index.items()}
    blocks = []
    expected = []
    pivot = None
    cache = {}
    for i, p in enumerate(plan.parts):
        key = lookup[p.kind]
        if key not in cache:
            if lib is not None:
                rows, definition = lib.resolve(
                    bridge.catalog[p.kind]["source"],
                    block_debug_name(p.kind, bridge) + ".def",
                    key,
                )
                if not definition:
                    raise ValueError(f"No block component in {p.kind}")
                templates[key] = snapshot(key, rows)
            else:
                if key not in templates:
                    raise ValueError(f"Template lacks component schema for {p.kind}")
                rows = structural_rows(templates[key])
                if {short(v) for v in rows.values() if v} != {
                    "ChildTransformComponentObjectBuilder",
                    "HierarchyComponentObjectBuilder",
                    "CubeBlockObjectBuilder",
                }:
                    raise ValueError(
                        "Templates support structural blocks only. Omit --template and supply the SDK for equipment."
                    )
                definition = None
            cache[key] = rows, definition
        rows, definition = cache[key]
        block_type = next(short(v) for v in rows.values() if short(v) in BLOCK_TYPES)
        q = quaternion(BY_DIRECTION[p.forward, p.up])
        pos = [n * 0.25 for n in p.pivot]
        tr = {"Position": dict(zip("XYZ", pos)), "Orientation": dict(zip("XYZW", q))}
        if not i and lib is None:
            if ":" in p.kind:
                raise ValueError(
                    "Use installed mod defaults with --sdk for a modded pivot"
                )
            spec = templates[key]
            server = (
                bridge.game
                / "GameData/Vanilla/Content"
                / bridge.catalog[p.kind]["source"]
            )
            composite = read(
                server.with_name(block_debug_name(p.kind, bridge) + ".def")
            )["$Value"]
            if composite["Guid"] != key:
                raise ValueError("Pivot composite mismatch")
            components = composite["Components"]
            slot = next(
                j
                for j, t in enumerate(spec["ObjectBuilders"])
                if t and t.endswith(".CubeBlockObjectBuilder")
            )
            if components["Keys"] != spec["Components"]:
                raise ValueError("Stale pivot schema")
            defs = [
                x["Value"]["Definition"]
                for x in components["Changed"]
                if x["Index"] == slot
            ]
            if len(defs) != 1:
                raise ValueError("Cannot identify pivot block")
            definition = defs[0]
        if not i:
            pivot = {"PivotBlock": definition, "PivotTransform": tr}
        color = [*PAINT[p.paint], 1]
        values = {
            "ChildTransformComponentObjectBuilder": {
                "TransformWithEulerHint": {"Transform": tr}
            },
            "HierarchyComponentObjectBuilder": {"Children": []},
            block_type: {
                "Color": {"Values": dict(zip("XYZW", color))},
                "BuildProgress": 1,
                "HealthIntegrity": 1,
            },
        }
        entity = {
            "$ObjectId": i + 1,
            "Definition": key,
            "DebugName": block_debug_name(p.kind, bridge),
            "ObjectBuilders": instantiate(rows, values),
        }
        blocks.append(
            {
                "Key": str(UUID(bytes=bytes(8) + i.to_bytes(8, "little"))),
                "Value": entity,
            }
        )
        expected.append({"id": key, "p": pos, "q": q, "hsv": color, "progress": 1})
    values = {
        "WorldTransformComponentObjectBuilder": {
            "TransformWithEulerHint": {
                "Transform": {
                    "Position": {"X": 0, "Y": 0, "Z": 0},
                    "Orientation": {"X": 0, "Y": 0, "Z": 0, "W": 1},
                }
            }
        },
        "HierarchyComponentObjectBuilder": {"Children": blocks},
        "CubeGridObjectBuilder": {
            "DisplayName": {"RawText": name},
            "IsDampening": True,
            "IsTurnedOn": True,
            "AreLightsOn": True,
        },
        "GridPhysicsObjectBuilder": {
            "MotionType": "Dynamic" if plan.dynamic else "Static"
        },
        "BuildingInfoComponentObjectBuilder": pivot,
    }
    grid = {
        "$ObjectId": 0,
        "Definition": root,
        "DebugName": GRID_DEBUG_NAME,
        "ObjectBuilders": instantiate(
            grid_rows or structural_rows(templates[root]), values
        ),
    }
    schema["$Value"]["Snapshots"] = {
        key: templates[key]
        for key in sorted(templates if lib else {root, *(b["id"] for b in expected)})
    }
    return {
        "$Bundles": schema["$Bundles"],
        "$Type": "VRage:Keen.VRage.Core.Game.Systems.EntityBundle",
        "$Value": {"Roots": 1, "Entities": [0], "Builders": [grid]},
    }, expected


def verify(expected, actual):
    if expected["roots"] != actual["roots"] or len(expected["grids"]) != len(
        actual["grids"]
    ):
        raise ValueError("Root count changed")
    for a, b in zip(expected["grids"], actual["grids"]):
        if math.dist(a["q"], b["q"]) > 1e-5:
            raise ValueError("Grid orientation changed")
        if math.dist(a["p"], b["p"]) > 1e-5:
            raise ValueError("Grid position changed")
        for k in ("id", "motion"):
            if a[k] != b[k]:
                raise ValueError("Grid transform or identity changed")
        for x, y in zip(a["blocks"], b["blocks"], strict=True):
            if (
                x["id"] != y["id"]
                or x["p"] != y["p"]
                or x["progress"] != y["progress"]
                or math.dist(x["q"], y["q"]) > 1e-5
            ):
                raise ValueError("Block geometry changed")
            if x["hsv"] != y["hsv"] and (
                x["hsv"] is None
                or y["hsv"] is None
                or math.dist(x["hsv"], y["hsv"]) > 1e-5
            ):
                raise ValueError("Block paint changed")


def verify_fields(expected, actual, path="grid"):
    """Compare every authored field. Native serializers can add defaults."""
    if isinstance(expected, dict) and isinstance(actual, dict):
        for key, value in expected.items():
            if key not in actual:
                raise ValueError(f"Native reread lost {path}.{key}")
            verify_fields(value, actual[key], f"{path}.{key}")
        return
    if isinstance(expected, list) and isinstance(actual, list):
        if len(expected) != len(actual):
            raise ValueError(f"Native reread changed length of {path}")
        for index, (a, b) in enumerate(zip(expected, actual)):
            verify_fields(a, b, f"{path}[{index}]")
        return
    if (
        type(expected) in (float, int)
        and type(actual) in (float, int)
        and float in (type(expected), type(actual))
        and math.isclose(expected, actual, rel_tol=1e-6, abs_tol=1e-7)
    ):
        return
    if type(expected) != type(actual) or expected != actual:
        raise ValueError(f"Native reread changed {path}")


def create_bundle(plans, bridge, schema, root, name, lib, grid_rows, config):
    if lib is None and (len(plans) != 1 or config is not None):
        raise ValueError("Use the SDK for configured ships")
    builders = []
    grids = []
    for plan in plans:
        if plan.progress:
            raise ValueError("Supply completed grids")
        plan.validate()
        grid, blocks = create_grid(
            plan,
            bridge,
            schema,
            root,
            name if not builders else plan.name,
            lib=lib,
            grid_rows=grid_rows,
        )
        builders.extend(grid["$Value"]["Builders"])
        grids.append(
            {
                "id": root,
                "blocks": blocks,
                "motion": "Dynamic" if plan.dynamic else "Static",
            }
        )
    frames = assemble(plans, builders, lib, {} if config is None else config)
    for plan, b, g in zip(plans, builders, grids):
        origin, rotation = frames[plan.name]
        g["p"] = [v * 0.25 for v in origin]
        g["q"] = list(rotation)
        component(b, "WorldTransformComponent")["TransformWithEulerHint"][
            "Transform"
        ] = {
            "Position": dict(zip("XYZ", g["p"])),
            "Orientation": dict(zip("XYZW", g["q"])),
        }
    grid["$Value"] = {
        "Roots": len(plans),
        "Entities": list(range(len(builders))),
        "Builders": builders,
    }
    return grid, {"roots": len(plans), "grids": grids}


def render_icon(actual, bridge, temp, out, sdk):
    from .render import render

    convert(actual, bridge.catalog, bridge.index, bridge.sources)
    actual.update(
        format="gridforge-blueprint-1",
        catalogue=fingerprint(bridge.catalog),
        report={"catalogue": bridge.status},
    )
    dump(temp / "preview.json", actual)
    render(
        temp / "preview.json",
        temp / "views",
        catalog=bridge.catalog,
        sdk=sdk,
        views=[(35, 22)],
        reader=bridge.cmd,
        width=600,
        resolution=256,
    )
    from PIL import Image, ImageChops, ImageOps

    with Image.open(temp / "views/view-01.png") as image:
        rgb = image.convert("RGB")
        background = rgb.getpixel((0, 0))
        mask = ImageChops.difference(
            rgb, Image.new("RGB", rgb.size, background)
        ).convert("L")
        bounds = mask.point(lambda x: 255 if x > 4 else 0).getbbox()
        if not bounds:
            raise ValueError("Empty blueprint thumbnail")
        subject = ImageOps.contain(
            rgb.crop(bounds), (270, 270), Image.Resampling.LANCZOS
        )
        icon = Image.new("RGB", (300, 300), background)
        icon.paste(subject, ((300 - subject.width) // 2, (300 - subject.height) // 2))
        icon.resize((200, 200), Image.Resampling.LANCZOS).save(out / "icon.png")


def write_native(args, temp):
    from .installation import identity

    create = args.action == "create"
    edit = args.action in ("edit", "motion")
    thumbnail = args.sdk and not getattr(args, "no_thumbnail", False)
    if args.output.exists():
        raise ValueError("Choose a new staging folder")
    lib = grid_rows = None
    repairs = {}
    if create and not args.template:
        game = select_game(args.game, {})
        bridge = Bridge(game, args.catalog, temp)
        lib, grid_rows, schema, root = factory(
            bridge, args.sdk or os.environ.get("GRIDFORGE_SDK")
        )
    else:
        source = args.template if create else args.file
        data = read(source)
        native = source.parent / "native"
        for file in ("grid.json.vrb", "snapshot.vrb"):
            if (
                file not in data["files"]
                or sha256((native / file).read_bytes()).hexdigest()
                != data["files"][file]
            ):
                raise ValueError("An intact binary import is required")
        game = select_game(args.game, {}, data["build"])
        bridge = Bridge(game, args.catalog, temp)
        if (
            bridge.key != data["installation"]
            or fingerprint(bridge.catalog) != data["catalogue"]
        ):
            raise ValueError("Installation or catalogue changed since import")
        execute(
            [
                *bridge.cmd,
                native,
                temp / "original.json",
                "baseline" if edit else "schema",
                temp / "snapshot.json",
                *([temp / "original-grid.json"] if edit else []),
            ]
        )
        original = read(temp / "original.json")
        schema = read(temp / "snapshot.json")
    args.output.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        out = Path(tmp)
        if edit:
            from ._edit import stage_edit

            return stage_edit(args, bridge, temp, native, data, original, schema, out)
        if create:
            name, plans, _ = parse(read(args.file), bridge.catalog)
            if lib is None:
                if not original["grids"]:
                    raise ValueError("No grid schema in template")
                root = original["grids"][0]["id"]
            config = read(args.config) if getattr(args, "config", None) else None
            if getattr(args, "config", None) and not isinstance(config, dict):
                raise ValueError("Expected configuration object")
            if lib is not None and getattr(args, "no_auto_groups", False):
                config = {**(config or {}), "auto_groups": False}
            grid, expected = create_bundle(
                plans, bridge, schema, root, name, lib, grid_rows, config
            )
            custom = annotations(config, plans)
            stage = temp / "input"
            stage.mkdir()
            dump(stage / "grid.json", grid)
            dump(stage / "snapshot.json", schema)
            execute([*bridge.cmd, stage, temp / "written.json", "create", out])
        else:
            custom = load_annotations(native, data["files"])
            name = args.name.strip()
            if not name:
                raise ValueError("Supply a local display name")
            convert(original, bridge.catalog, bridge.index, bridge.sources)
            names = original.pop("debugNames")
            repairs = repair_names(original, names, bridge)
            changes = paint_changes(data, original)
            dump(temp / "paint.json", changes)
            expected = original
            shutil.copyfile(native / "snapshot.vrb", out / "snapshot.vrb")
            if changes or repairs:
                dump(temp / "names.json", repairs)
                execute(
                    [
                        *bridge.cmd,
                        native,
                        temp / "written.json",
                        "paint",
                        out,
                        temp / "paint.json",
                        temp / "names.json",
                    ]
                )
            else:
                shutil.copyfile(native / "grid.json.vrb", out / "grid.json.vrb")
        check = [*bridge.cmd, out, temp / "reread.json"]
        if create:
            check.extend(
                ["verify", temp / "verified-schema.json", temp / "verified-grid.json"]
            )
        else:
            check.append("named")
            if custom:
                check.append(temp / "verified-grid.json")
        execute(check)
        actual = read(temp / "reread.json")
        if not create and actual.pop("debugNames") != names | repairs:
            raise ValueError("Native reread changed entity DebugName")
        verify(expected, actual)
        if create:
            if schema["$Value"] != read(temp / "verified-schema.json")["$Value"]:
                raise ValueError("Native snapshot changed on reread")
            verified = read(temp / "verified-grid.json")["$Value"]
            verify_fields(grid["$Value"], verified)
        if custom:
            if not create:
                verified = read(temp / "verified-grid.json")["$Value"]
            equipment(verified, custom)
            dump(out / SIDECAR, payload(out, custom))
        count = sum(len(g["blocks"]) for g in actual["grids"])
        version, build = game_code(bridge.version)
        meta = {
            "UserInfo": {"Summary": "", "Tags": []},
            "GameVersion": version,
            "GameBuildNumber": build,
            "BlockCount": count,
        }
        ensure_title(meta, name)
        if lib is not None:
            meta["PCU"] = sum(
                lib.costs[b["id"]] for g in expected["grids"] for b in g["blocks"]
            )
        info = native / ".container-info" if not create else None
        if (
            not create
            and info.is_file()
            and sha256(info.read_bytes()).hexdigest() == data["files"].get(info.name)
        ):
            old = read(info)["$Value"]["Meta"]
            if old.get("BlockCount") == count and type(old.get("PCU")) is int:
                meta["PCU"] = old["PCU"]
        if thumbnail:
            render_icon(actual, bridge, temp, out, args.sdk)
        dump(
            out / ".container-info",
            {
                "$Bundles": schema["$Bundles"],
                "$Type": "VRage:Keen.VRage.Library.Filesystem.StorageManagers.ContainerInfo`1<Game2:Keen.Game2.Client.GameSystems.Blueprints.BlueprintMetadata>",
                "$Value": {"Meta": meta, "AdditionalData": None},
            },
        )
        if identity(bridge.game, bridge.version) != bridge.key:
            raise ValueError("Installation changed during export")
        from ._profile import save_manifest

        save_manifest(bridge, actual, out)
        out.rename(args.output)
    return {
        "blocks": count,
        "repaired_debug_names": len(repairs),
        "roots": actual["roots"],
        "custom_items": len(custom),
        "output": str(args.output),
        "verified": (
            "offline grid fields and snapshot" if create else "offline reread only"
        ),
        "thumbnail": bool(thumbnail),
        "pcu": meta.get("PCU"),
        "note": "Experimental local payload. Game acceptance untested.",
    }
