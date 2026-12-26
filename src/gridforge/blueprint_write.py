"""Experimental offline staging. Never publish or replace a player's library item."""

import itertools
import math
import shutil
import tempfile
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from uuid import UUID

from .blueprint import Bridge, convert, dump, execute, game_code, matrix, select_game
from .catalog import fingerprint
from .project import parse, read
from .render import PAINT
from .rotation import BY_DIRECTION


def paint_changes(data, original):
    changes = {}
    for i, grid in enumerate(data["grids"]):
        for j, block in enumerate(grid["blocks"]):
            if i >= len(original["grids"]) or j >= len(original["grids"][i]["blocks"]):
                raise ValueError("Grid membership changed")
            before = original["grids"][i]["blocks"][j]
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


@lru_cache(maxsize=24)
def quaternion(axes):
    # The 24 proper rotations are half turns, quarter turns, and 120-degree turns.
    target = tuple(
        tuple((1 if a > 0 else -1) if abs(a) == i else 0 for i in (1, 2, 3))
        for a in axes
    )
    for v in itertools.product((0, 1, -1), repeat=4):
        n = math.hypot(*v)
        if not n:
            continue
        q = [x / n for x in v]
        if all(math.dist(a, b) < 1e-6 for a, b in zip(target, matrix(q))):
            return tuple(q)
    raise ValueError("Unsupported rotation")


def builders(schema, values):
    rows = []
    for key, kind in zip(schema["Components"], schema["ObjectBuilders"], strict=True):
        name = kind.split(".")[-1] if kind else None
        value = {"$Type": kind, **values[name]} if name in values else None
        rows.append({"Key": key, "Value": value})
    return rows


def create_grid(plan, bridge, schema, root, name):
    """Use only the component schemas from a local example, never its entities."""
    templates = schema["$Value"]["Snapshots"]
    lookup = {name: key for key, name in bridge.index.items()}
    blocks = []
    expected = []
    pivot = None
    for i, p in enumerate(plan.parts):
        key = lookup[p.kind]
        if key not in templates:
            raise ValueError(f"Template lacks component schema for {p.kind}")
        spec = templates[key]
        kinds = {t.split(".")[-1] for t in spec["ObjectBuilders"] if t}
        if kinds != {
            "ChildTransformComponentObjectBuilder",
            "HierarchyComponentObjectBuilder",
            "CubeBlockObjectBuilder",
        }:
            raise ValueError(
                f"New builds support plain structural blocks only: {p.kind}"
            )
        q = quaternion(BY_DIRECTION[p.forward, p.up])
        pos = [n * 0.25 for n in p.pivot]
        tr = {"Position": dict(zip("XYZ", pos)), "Orientation": dict(zip("XYZW", q))}
        if not i:
            server = (
                bridge.game
                / "GameData/Vanilla/Content"
                / bridge.catalog[p.kind]["source"]
            )
            composite = read(server.with_name(p.kind + "_ServerComposition.def"))[
                "$Value"
            ]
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
            pivot = {"PivotBlock": defs[0], "PivotTransform": tr}
        color = [*PAINT[p.paint], 1]
        values = {
            "ChildTransformComponentObjectBuilder": {
                "TransformWithEulerHint": {"Transform": tr}
            },
            "HierarchyComponentObjectBuilder": {"Children": []},
            "CubeBlockObjectBuilder": {
                "Color": {"Values": dict(zip("XYZW", color))},
                "BuildProgress": 1,
                "HealthIntegrity": 1,
            },
        }
        entity = {
            "$ObjectId": i + 1,
            "Definition": key,
            "ObjectBuilders": builders(spec, values),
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
        "ObjectBuilders": builders(templates[root], values),
    }
    schema["$Value"]["Snapshots"] = {
        key: templates[key] for key in sorted({root, *(b["id"] for b in expected)})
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
        for k in ("id", "p", "q", "motion"):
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


def write_native(args, temp):
    from .installation import identity

    create = args.action == "create"
    source = args.template if create else args.file
    data = read(source)
    native = source.parent / "native"
    for file in ("grid.json.vrb", "snapshot.vrb"):
        if (
            file not in data["files"]
            or sha256((native / file).read_bytes()).hexdigest() != data["files"][file]
        ):
            raise ValueError("An intact binary import is required")
    if args.output.exists():
        raise ValueError("Choose a new staging folder")
    game = select_game(args.game, {}, data["build"])
    bridge = Bridge(game, args.catalog, temp)
    if (
        bridge.key != data["installation"]
        or fingerprint(bridge.catalog) != data["catalogue"]
    ):
        raise ValueError("Installation or catalogue changed since import")
    execute(
        [*bridge.cmd, native, temp / "original.json", "schema", temp / "snapshot.json"]
    )
    original = read(temp / "original.json")
    schema = read(temp / "snapshot.json")
    args.output.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        out = Path(tmp)
        if create:
            name, plans, _ = parse(read(args.file), bridge.catalog)
            if len(plans) != 1 or plans[0].progress:
                raise ValueError("Supply one completed structural grid")
            plans[0].validate()
            if not original["grids"]:
                raise ValueError("No grid schema in template")
            root = original["grids"][0]["id"]
            grid, blocks = create_grid(plans[0], bridge, schema, root, name)
            stage = temp / "input"
            stage.mkdir()
            dump(stage / "grid.json", grid)
            dump(stage / "snapshot.json", schema)
            expected = {
                "roots": 1,
                "grids": [
                    {
                        "id": root,
                        "p": [0, 0, 0],
                        "q": [0, 0, 0, 1],
                        "blocks": blocks,
                        "motion": "Dynamic" if plans[0].dynamic else "Static",
                    }
                ],
            }
            execute([*bridge.cmd, stage, temp / "written.json", "create", out])
        else:
            name = args.name.strip()
            if not name:
                raise ValueError("Supply a local display name")
            convert(original, bridge.catalog, bridge.index, bridge.sources)
            changes = paint_changes(data, original)
            dump(temp / "paint.json", changes)
            expected = original
            shutil.copyfile(native / "snapshot.vrb", out / "snapshot.vrb")
            if changes:
                execute(
                    [
                        *bridge.cmd,
                        native,
                        temp / "written.json",
                        "paint",
                        out,
                        temp / "paint.json",
                    ]
                )
            else:
                shutil.copyfile(native / "grid.json.vrb", out / "grid.json.vrb")
        execute([*bridge.cmd, out, temp / "reread.json"])
        actual = read(temp / "reread.json")
        verify(expected, actual)
        count = sum(len(g["blocks"]) for g in actual["grids"])
        version, build = game_code(bridge.version)
        meta = {
            "UserInfo": {"DisplayName": {"RawText": name}, "Summary": "", "Tags": []},
            "GameVersion": version,
            "GameBuildNumber": build,
            "BlockCount": count,
        }
        info = native / ".container-info"
        if (
            not create
            and info.is_file()
            and sha256(info.read_bytes()).hexdigest() == data["files"].get(info.name)
        ):
            old = read(info)["$Value"]["Meta"]
            if old.get("BlockCount") == count and type(old.get("PCU")) is int:
                meta["PCU"] = old["PCU"]
        if args.sdk:
            from .render import render

            convert(actual, bridge.catalog, bridge.index, bridge.sources)
            actual.update(
                format="gridforge-blueprint-1",
                catalogue=data["catalogue"],
                report={"catalogue": bridge.status},
            )
            dump(temp / "preview.json", actual)
            render(
                temp / "preview.json",
                temp / "views",
                catalog=bridge.catalog,
                sdk=args.sdk,
                views=[(35, 22)],
                width=300,
                resolution=256,
            )
            from PIL import Image

            with Image.open(temp / "views/view-01.png") as image:
                icon = Image.new("RGB", (300, 300), "#0f141c")
                icon.paste(image, (0, (300 - image.height) // 2))
                icon.resize((200, 200), Image.Resampling.LANCZOS).save(out / "icon.png")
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
        out.rename(args.output)
    return {
        "blocks": count,
        "output": str(args.output),
        "verified": "offline reread only",
        "thumbnail": bool(args.sdk),
        "pcu": meta.get("PCU"),
        "note": "Experimental local payload. Game acceptance untested.",
    }
