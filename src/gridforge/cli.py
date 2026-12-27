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
    if command == "view":
        from .viewer import view

        return view(args)
    if args.catalog is None and hasattr(args, "file"):
        from ._profile import cached_for, MANIFEST

        source = args.file
        if source.is_dir():
            source = source / MANIFEST
        if source.is_file() and source.suffix.lower() == ".json":
            info = read(source)
            if isinstance(info, dict) and ("mods" in info or info.get("mod_profile")):
                if not (
                    command == "mods" and args.action == "check" and "profile" in info
                ):
                    args.catalog = cached_for(info)
    if command == "mods":
        from .mods import run as mod_command

        try:
            return mod_command(args)
        except (IndexError, TypeError, AttributeError) as exc:
            raise ValueError(f"Incomplete mod data: {exc}") from exc
    if command == "blueprint":
        from .blueprint import run_blueprint

        return run_blueprint(args)
    if command == "inspect":
        from .review import inspect_project

        result = inspect_project(
            args.file,
            args.output,
            catalog=args.catalog,
            sdk=args.sdk,
            isolated=args.isolated,
            mounts=args.mounts,
            cut=args.cut,
            highlights=args.highlight,
            glazing=args.glazing,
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
    if command == "logistics":
        from .logistics import logistics

        _, plans, _ = parse(read(args.file), data)
        validate_roots(plans)
        report = logistics(plans, sdk=args.sdk)
        if not report["ok"]:
            raise PlanError("logistics", "Repair the conveyor network", **report)
        return report
    if command == "dock":
        from .docking import dock

        _, plans, _ = parse(read(args.file), data)
        report = dock(
            plans,
            (args.host[0], int(args.host[1])),
            (args.visitor[0], int(args.visitor[1])),
            gap=args.gap,
            travel=args.travel,
            sdk=args.sdk,
        )
        if not report["ok"]:
            raise PlanError("dock", "Review the berth and approach", **report)
        return report
    if command == "operate":
        from .engineering import analyze

        _, plans, checks = parse(read(args.file), data)
        if args.profile:
            if "operations" in checks and not isinstance(checks["operations"], list):
                raise ValueError("Expected a list for operations")
            checks = {
                **checks,
                "operations": [*checks.get("operations", []), read(args.profile)],
            }
        if not checks.get("operations"):
            raise ValueError("Supply --profile or checks.operations")
        report = analyze(plans, checks, sdk=args.sdk)
        if not report["ok"]:
            raise PlanError("operations", "Review failed operating phases", **report)
        return report
    if command == "mobility":
        from .mobility import assess

        _, plans, checks = parse(read(args.file), data)
        report = assess(
            plans,
            checks,
            args.mode,
            root=args.root,
            sdk=args.sdk,
            mass=args.mass,
            gravity=args.gravity,
            speed=args.speed,
            stop=args.stop,
            exhaust=args.exhaust,
            radius=args.radius,
            friction=args.friction,
            disable=args.disable,
            auxiliary=args.auxiliary,
            density=args.density,
            seconds=args.seconds,
            margin=args.margin,
            charge=args.charge,
            hydrogen=args.hydrogen,
            stock=read(args.stock) if args.stock else {},
            sectors=args.sector,
            clearance=args.clearance,
        )
        if not report["ok"]:
            raise PlanError(
                "mobility",
                "Review the operating assumptions and failed checks",
                **report,
            )
        return report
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
            align=args.align,
            look=args.look,
            steer=args.steer,
            compression=args.compression,
            door_open=args.door_open,
            sun=args.sun,
            lamps=not args.lamps_off,
            finish=args.finish,
            network=args.network,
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
    if command == "search":
        from .mods import run as mod_command

        args.action = "search"
        args.local = []
        return {
            "catalog": [
                key
                for key, entry in data.items()
                if args.text.casefold()
                in (key + " " + str(entry.get("label", ""))).casefold()
            ],
            "installed": mod_command(args) if args.include_mods else [],
        }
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
        schema=2 if data.profile else SCHEMA,
        roots=len(plans),
        catalog=fingerprint(data),
        build=data.build,
    )
    if data.profile:
        result["mods"] = data.profile.requirements()
        result["limitations"] = ["Custom scripted behaviour is not simulated."]
    if checks or command == "analyze":
        from .engineering import analyze

        result["engineering"] = analyze(plans, checks, sdk=args.sdk)
        if not result["engineering"]["ok"]:
            raise PlanError("engineering", "Resolve failed design checks", **result)
    result["unassessed_roots"] = result.get("engineering", {}).get(
        "unassessed_roots", [p.name for p in plans]
    )
    if getattr(args, "require_operations", False) and result["unassessed_roots"]:
        raise PlanError(
            "unassessed", "Declare checks.operations for each root", **result
        )
    if command == "analyze" or getattr(args, "mounts", False):
        from .mounts import contacts, disconnected

        result["mounts"] = {
            p.name: dict(contacts=contacts(p), unreachable=sorted(disconnected(p)))
            for p in plans
        }
        if any(m["unreachable"] for m in result["mounts"].values()):
            raise PlanError("mounts", "Disconnected opposing mounts", **result)
    if command in ("validate", "analyze", "generate", "repair"):
        from .logistics import require_network

        result["logistics"] = require_network(plans, sdk=args.sdk)
    if command == "repair":
        result["edits"] = edits
    if command in ("generate", "repair"):
        write(args.output, layout)
        result["path"] = str(args.output)
    if command == "export":
        result["path"] = str(
            export(
                name,
                plans,
                args.output,
                namespace=args.namespace,
                target=args.target,
                auto_groups=not args.no_auto_groups,
                sdk=args.sdk,
            )
        )
    return result


def main():
    parser = argparse.ArgumentParser(prog="gridforge")
    parser.add_argument("--catalog", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    from .mods import commands as mod_commands

    mod_commands(
        commands.add_parser("mods", help="discover and index installed mod projects")
    )
    bp = commands.add_parser("blueprint", help="offline native SE2 blueprint tools")
    actions = bp.add_subparsers(dest="action", required=True)
    listing = actions.add_parser("list")
    listing.add_argument("folders", type=Path, nargs="*")
    actions.add_parser("catalog").add_argument("--game", type=Path, required=True)
    items = actions.add_parser(
        "items", help="list stockable item names and unit masses"
    )
    items.add_argument("--game", type=Path, required=True)
    items.add_argument("--sdk", type=Path, required=True)
    for action in ("import", "plan", "export", "create", "edit", "motion"):
        sub = actions.add_parser(action)
        sub.add_argument("file", type=Path)
        sub.add_argument("--output", type=Path, required=True)
        if action != "plan":
            sub.add_argument("--game", type=Path, action="append", required=True)
        if action in ("create", "export", "edit", "motion"):
            sub.add_argument(
                "--sdk",
                type=Path,
                help="Mod SDK root for prefab inheritance and thumbnail rendering",
            )
        if action == "motion":
            sub.add_argument(
                "--scenario",
                type=Path,
                required=True,
                help="synchronized motion tracks and loads",
            )
        if action == "edit":
            sub.add_argument(
                "--patch",
                type=Path,
                required=True,
                help="edits addressed to the original import",
            )
            sub.add_argument("--name", help="optional new local display name")
            sub.add_argument(
                "--no-thumbnail",
                action="store_true",
                help="keep the original icon instead of rendering",
            )
        if action == "import":
            sub.add_argument(
                "--equipment",
                action="store_true",
                help="write a local group and inventory report",
            )
            sub.add_argument(
                "--preview",
                action="store_true",
                help="allow different catalogue build for viewing only",
            )
        if action == "create":
            sub.add_argument(
                "--no-auto-groups",
                action="store_true",
                help="only create explicitly configured groups",
            )
            sub.add_argument(
                "--config",
                type=Path,
                help="devices, groups, cargo and subgrid links JSON",
            )
            sub.add_argument(
                "--no-thumbnail",
                action="store_true",
                help="skip the optional SDK renderer",
            )
            sub.add_argument(
                "--template",
                type=Path,
                help="legacy structural-only schema source (omit for equipment)",
            )
        if action == "export":
            sub.add_argument("--name", required=True)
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
    network = commands.add_parser(
        "logistics", help="trace cargo and gas networks through SDK sockets"
    )
    network.add_argument("file", type=Path)
    network.add_argument("--sdk", type=Path)
    berth = commands.add_parser(
        "dock", help="check a connector pair and straight approach"
    )
    berth.add_argument("file", type=Path)
    for side in ("host", "visitor"):
        berth.add_argument(
            "--" + side, nargs=2, metavar=("ROOT", "INDEX"), required=True
        )
    berth.add_argument(
        "--gap", type=int, required=True, help="empty cells between faces"
    )
    berth.add_argument(
        "--travel", type=int, required=True, help="visitor approach in cells"
    )
    berth.add_argument("--sdk", type=Path, help="Mod SDK root (or GRIDFORGE_SDK)")
    operate = commands.add_parser(
        "operate",
        help="test stationary, flight and drive missions with staged power and supplies",
    )
    operate.add_argument("file", type=Path)
    operate.add_argument("--sdk", type=Path)
    operate.add_argument(
        "--profile", type=Path, help="additional JSON scenario for one root"
    )
    motion = commands.add_parser(
        "mobility", help="screen flight or wheel drive against local SDK ratings"
    )
    motion.add_argument("file", type=Path)
    motion.add_argument("mode", choices=["flight", "drive"])
    motion.add_argument("--root", help="dynamic root to test")
    motion.add_argument("--sdk", type=Path, help="Mod SDK root (or GRIDFORGE_SDK)")
    for key, help_text in (
        ("mass", "loaded kg"),
        ("gravity", "downward m/s²"),
        ("speed", "test m/s"),
        ("stop", "maximum stopping distance in metres"),
    ):
        motion.add_argument("--" + key, type=float, required=True, help=help_text)
    motion.add_argument(
        "--auxiliary",
        type=float,
        default=0,
        help="extra simultaneous demand in SDK rate units",
    )
    motion.add_argument(
        "--stock", type=Path, help="JSON item counts by SDK display key"
    )
    motion.add_argument(
        "--density", type=float, default=0, help="air density 0..1, default vacuum"
    )
    motion.add_argument(
        "--seconds", type=float, default=1, help="minimum full load duration"
    )
    motion.add_argument(
        "--charge", type=float, default=1, help="initial battery fraction"
    )
    motion.add_argument(
        "--hydrogen", type=float, default=0, help="initial tank fraction"
    )
    motion.add_argument(
        "--margin", type=float, default=0, help="minimum fractional lift reserve"
    )
    motion.add_argument(
        "--sector", action="append", default=[], help="required clear weapon direction"
    )
    motion.add_argument(
        "--clearance", type=float, default=25, help="firing clearance metres"
    )
    motion.add_argument("--exhaust", type=int, help="flight exhaust depth in cells")
    motion.add_argument("--radius", type=float, help="drive tyre radius in metres")
    motion.add_argument("--friction", type=float, help="drive traction coefficient")
    motion.add_argument(
        "--disable",
        type=int,
        action="append",
        default=[],
        help="disable one root-local device index, repeatable",
    )
    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument("--sdk", type=Path, help="Mod SDK root (or GRIDFORGE_SDK)")
    shared.add_argument(
        "--align",
        type=int,
        nargs=2,
        metavar=("GRID", "BLOCK"),
        help="align blueprint camera to a zero-based block",
    )
    shared.add_argument(
        "--network",
        action="store_true",
        help="isolate conveyor equipment, including broken runs",
    )
    shared.add_argument("--root", help="show only this exact root")
    shared.add_argument(
        "--finish",
        choices=("studio", "clay", "silhouette"),
        default="studio",
        help="inspect materials, unpainted surfaces or the actual mesh outline",
    )
    shared.add_argument(
        "--steer", type=float, default=0, help="wheel angle in degrees, positive right"
    )
    shared.add_argument(
        "--compression",
        type=float,
        default=0,
        help="wheel travel in cells, positive up",
    )
    shared.add_argument(
        "--door-open", type=float, default=0, help="sliding door travel fraction 0 to 1"
    )
    shared.add_argument(
        "--sun", type=float, nargs=2, default=(-32, 45), metavar=("YAW", "ELEVATION")
    )
    shared.add_argument(
        "--lamps-off", action="store_true", help="omit local lamp illumination"
    )
    texture_sizes = (256, 512, 1024, 2048)
    viewer = commands.add_parser(
        "view",
        parents=[shared],
        help="open an interactive 3D window for a design or folder of designs",
    )
    viewer.add_argument("--texture", type=int, default=512, choices=texture_sizes)
    viewer.add_argument(
        "file",
        type=Path,
        help="plan, imported JSON, trusted blueprint or folder to search recursively",
    )
    viewer.add_argument(
        "--game",
        type=Path,
        help="matching SE2 root for native folders (or GRIDFORGE_GAME)",
    )
    viewer.add_argument(
        "more", nargs="*", type=Path, help="additional designs or folders"
    )
    launch = viewer.add_mutually_exclusive_group()
    launch.add_argument(
        "--link",
        action="store_true",
        help="return a local launch URL for these inputs, valid for eight hours",
    )
    launch.add_argument(
        "--detach",
        action="store_true",
        help="return after the first frame, leaving the viewer open",
    )
    studio = commands.add_parser(
        "render",
        parents=[shared],
        help="render installed Mod SDK meshes to PNG offline",
    )
    studio.add_argument("--texture", type=int, default=1024, choices=texture_sizes)
    studio.add_argument("file", type=Path)
    studio.add_argument("--output", required=True, type=Path, help="new directory")
    studio.add_argument("--width", type=int, default=960)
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
        action="append",
        type=float,
        nargs=6,
        metavar=("X", "Y", "Z", "TX", "TY", "TZ"),
        help="repeat for a perspective walkthrough, eye and target in cells",
    )
    search = commands.add_parser("search")
    search.add_argument("text")
    search.add_argument("--include-mods", action="store_true")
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
    gen.add_argument("--sdk", type=Path, help="Mod SDK root (or GRIDFORGE_SDK)")
    gen.add_argument("--seed", type=int, default=0)
    gen.add_argument("--options", type=Path)
    for command in ("validate", "analyze", "export", "preview", "inspect", "repair"):
        sub = commands.add_parser(command)
        sub.add_argument("file", type=Path)
        if command != "preview":
            sub.add_argument("--sdk", type=Path, help="Mod SDK root (or GRIDFORGE_SDK)")
        if command == "inspect":
            sub.add_argument(
                "--glazing",
                action="store_true",
                help="require SDK mesh checks for sloped window contacts",
            )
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
        if command in ("validate", "analyze", "export"):
            sub.add_argument(
                "--require-operations",
                action="store_true",
                help="require a passing operating profile for every root",
            )
        if command == "repair":
            sub.add_argument("output", type=Path)
            sub.add_argument("--limit", type=int, default=8)
        if command == "export":
            sub.add_argument(
                "--no-auto-groups",
                action="store_true",
                help="omit automatic terminal groups",
            )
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
