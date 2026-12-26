"""JSON commands for agent workflows. Layouts are data, never imported scripts."""

import argparse
import json
import sys
from pathlib import Path

from . import PAINTS, POSE, PlanError, export, extract, load_catalog, validate_roots
from .catalog import fingerprint, snapshot
from .project import SCHEMA, diff, document, parse, read, repair


def write(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(value, out, sort_keys=True, indent=2, allow_nan=False)
        out.write("\n")


def run(args):
    command = args.command
    if command == "inspect":
        from .review import inspect_project

        result = inspect_project(
            args.file,
            args.output,
            catalog=args.catalog,
            isolated=args.isolated,
            mounts=args.mounts,
            cut=args.cut,
            highlights=args.highlight,
        )
        if not result["ok"]:
            raise PlanError("inspection", "Review the reported failures", **result)
        return result
    if command == "schema":
        from .schema import schema

        return schema()
    if command == "poses":
        return dict(schema=SCHEMA, poses=POSE, paints=PAINTS)
    if command == "diff":
        return diff(args.before, args.after)
    if command == "extract":
        data = extract(args.log, args.content)
        if args.expect is not None and len(data) != args.expect:
            raise ValueError(f"Expected {args.expect} prefabs, matched {len(data)}")
        write(
            args.output, snapshot(data, args.build) if args.build is not None else data
        )
        return dict(count=len(data), path=str(args.output), sha256=fingerprint(data))
    if command == "locate":
        from .preview import locate

        scene = read(args.file)
        result = locate(scene, args.cell)
        parts = [scene["parts"][i] for i in result["parts"]]
        result["placements"] = [
            dict(
                root=scene["roots"][p["root"]]["source_root"],
                index=p["source_index"],
                kind=p["kind"],
            )
            for p in parts
        ]
        return result
    data = load_catalog(args.catalog)
    if command == "render":
        from .render import render

        return render(
            args.file,
            args.output,
            catalog=data,
            sdk=args.sdk,
            root=args.root,
            views=args.view,
            width=args.width,
            resolution=args.texture,
            look=args.look,
            steer=args.steer,
            compression=args.compression,
            door_open=args.door_open,
            sun=args.sun,
            lamps=not args.lamps_off,
        )
    if command == "compare":
        from .comparison import compare

        return compare(args.files, args.output, catalog=data, root=args.root)
    if command == "npc":
        from .npc import simulate

        _, plans, checks = parse(read(args.file), data)
        report = simulate(plans, checks, read(args.scenario), replay=args.replay)
        if not report["ok"]:
            raise PlanError("npc", "Review NPC diagnostics", **report)
        return report
    if command == "query":
        return {
            key: value
            for key, value in data.items()
            if args.text.casefold() in key.casefold()
            and (not args.face or args.face in value["faces"])
        }
    if command == "repair":
        name, plans, checks, layout, edits = repair(read(args.file), data, args.limit)
    elif command == "generate":
        from .components import industrial

        options = read(args.options) if args.options else {}
        if not isinstance(options, dict) or set(options) - {
            "bays",
            "depth",
            "pad",
            "axles",
            "paint",
            "ratings",
        }:
            raise ValueError("Use bays, depth, pad, axles, paint or ratings")
        name = args.name
        plans, checks = industrial(name, catalog=data, seed=args.seed, **options)
        layout = document(name, plans, checks)
        name, plans, checks = parse(layout, data)
    else:
        name, plans, checks = parse(
            read(args.file), data, allow_overlap=command == "preview"
        )
    if command == "preview":
        from .preview import preview

        return preview(plans, args.output, cut=args.cut, highlights=args.highlight)
    validate_roots(plans, isolated=getattr(args, "isolated", False))
    result = dict(
        name=name,
        blocks=sum(len(p.parts) for p in plans),
        cells=sum(len(p.cells) for p in plans),
        schema=SCHEMA,
        roots=len(plans),
        catalog=fingerprint(data),
        build=data.build,
    )
    if checks or command == "analyze":
        from .engineering import analyze

        result["engineering"] = analyze(plans, checks)
        if not result["engineering"]["ok"]:
            raise PlanError("engineering", "Resolve failed design checks", **result)
    if command == "analyze" or getattr(args, "mounts", False):
        from .mounts import contacts, disconnected

        result["mounts"] = {
            p.name: dict(contacts=contacts(p), unreachable=sorted(disconnected(p)))
            for p in plans
        }
        if any(m["unreachable"] for m in result["mounts"].values()):
            raise PlanError("mounts", "Disconnected opposing mounts", **result)
    if command == "repair":
        result["edits"] = edits
    if command in ("generate", "repair"):
        write(args.output, layout)
        result["path"] = str(args.output)
    if command == "export":
        result["path"] = str(
            export(
                name, plans, args.output, namespace=args.namespace, target=args.target
            )
        )
    return result


def main():
    parser = argparse.ArgumentParser(prog="gridforge")
    parser.add_argument("--catalog", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("schema", help="emit the JSON project schema")
    commands.add_parser("poses", help="list supported rotations and paints")
    probe = commands.add_parser(
        "extract", help="join a completed probe log to Vanilla/Content"
    )
    for field in ("log", "content", "output"):
        probe.add_argument(field, type=Path)
    probe.add_argument("--expect", type=int)
    probe.add_argument("--build", help="record a game build and catalogue digest")
    compare = commands.add_parser("diff", help="compare two local catalogue snapshots")
    for field in ("before", "after"):
        compare.add_argument(field, type=Path)
    board = commands.add_parser(
        "compare", help="compare silhouettes and paint at matched scales"
    )
    board.add_argument("files", nargs="+", type=Path, help="one to four projects")
    board.add_argument("--root", help="show only this exact root in every project")
    board.add_argument("--output", required=True, type=Path, help="new PNG file")
    studio = commands.add_parser(
        "render", help="render installed Mod SDK meshes to PNG offline"
    )
    studio.add_argument("file", type=Path)
    studio.add_argument("--sdk", type=Path, help="Mod SDK root (or GRIDFORGE_SDK)")
    studio.add_argument("--root", help="show only this exact root")
    studio.add_argument("--output", required=True, type=Path, help="new directory")
    studio.add_argument("--width", type=int, default=960)
    studio.add_argument(
        "--steer", type=float, default=0, help="wheel angle in degrees, positive right"
    )
    studio.add_argument(
        "--compression",
        type=float,
        default=0,
        help="wheel travel in cells, positive up",
    )
    studio.add_argument(
        "--door-open", type=float, default=0, help="sliding door travel fraction 0 to 1"
    )
    studio.add_argument(
        "--sun", type=float, nargs=2, default=(-32, 45), metavar=("YAW", "ELEVATION")
    )
    studio.add_argument(
        "--lamps-off", action="store_true", help="omit local lamp illumination"
    )
    studio.add_argument(
        "--texture", type=int, default=1024, choices=[256, 512, 1024, 2048]
    )
    camera = studio.add_mutually_exclusive_group()
    camera.add_argument(
        "--view",
        type=float,
        nargs=2,
        action="append",
        metavar=("YAW", "ELEVATION"),
        help="repeat for custom angles in degrees, front at 0 0",
    )
    camera.add_argument(
        "--look",
        type=float,
        nargs=6,
        metavar=("X", "Y", "Z", "TX", "TY", "TZ"),
        help="perspective from eye to target in cell coordinates",
    )
    query = commands.add_parser("query")
    query.add_argument("text", nargs="?", default="")
    query.add_argument(
        "--face", choices=["Left", "Right", "Up", "Down", "Forward", "Backward"]
    )
    locate = commands.add_parser(
        "locate", help="find source rows and view coordinates for an occupied cell"
    )
    locate.add_argument("file", type=Path)
    locate.add_argument("cell", type=int, nargs=3)
    npc = commands.add_parser("npc", help="simulate declared NPC scenarios offline")
    npc.add_argument("file", type=Path)
    npc.add_argument("scenario", type=Path)
    npc.add_argument(
        "--replay", type=Path, help="write a local shift inspector to a fresh HTML file"
    )
    gen = commands.add_parser("generate", help="create a seeded industrial project")
    gen.add_argument("name")
    gen.add_argument("output", type=Path)
    gen.add_argument("--seed", type=int, default=0)
    gen.add_argument("--options", type=Path)
    for command in ("validate", "analyze", "export", "preview", "inspect", "repair"):
        sub = commands.add_parser(command)
        sub.add_argument("file", type=Path)
        if command in ("preview", "inspect"):
            sub.add_argument("--highlight", type=int, action="append", default=[])
            sub.add_argument("--cut", type=int)
            sub.add_argument(
                "--output",
                type=Path,
                default=Path(
                    "generated/preview" if command == "preview" else "generated/review"
                ),
            )
        if command != "preview":
            sub.add_argument("--isolated", action="store_true")
            if command != "analyze":
                sub.add_argument("--mounts", action="store_true")
        if command == "repair":
            sub.add_argument("output", type=Path)
            sub.add_argument("--limit", type=int, default=8)
        if command == "export":
            sub.add_argument("--output", type=Path, default=Path("generated"))
            sub.add_argument("--namespace", default="GridForge.Generated")
            sub.add_argument("--target", choices=["spawn", "builder"], default="spawn")
    args = parser.parse_args()
    try:
        print(json.dumps(run(args), sort_keys=True, allow_nan=False))
    except (ValueError, OSError, KeyError) as error:
        detail = (
            error.detail
            if isinstance(error, PlanError)
            else dict(code="input", message=str(error))
        )
        print(json.dumps({"error": detail}), file=sys.stderr)
        return 1
    return 0
