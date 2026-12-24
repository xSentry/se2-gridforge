"""JSON commands for agent workflows. Layouts are data, never imported scripts."""

import argparse
import json
import sys
from pathlib import Path

from . import Plan, PlanError, extract, load_catalog
from .catalog import unique


def invalid_number(value):
    raise ValueError(f"Invalid JSON number {value}")


def layout(path, catalog):
    data = json.loads(
        path.read_text(encoding="utf-8-sig"),
        object_pairs_hook=unique,
        parse_constant=invalid_number,
    )
    if (
        not isinstance(data, dict)
        or set(data) - {"name", "dynamic", "blocks"}
        or not isinstance(data.get("blocks"), list)
    ):
        raise ValueError("Expected name, optional dynamic and a blocks array")
    plan = Plan(data["name"], catalog=catalog, dynamic=data.get("dynamic", False))
    for index, block in enumerate(data["blocks"]):
        try:
            plan.put(**block)
        except PlanError as error:
            error.detail["index"] = index
            raise
        except TypeError as error:
            raise ValueError(f"Invalid block {index} fields: {error}") from error
    plan.validate()
    return plan


def run(args):
    if args.command == "extract":
        data = extract(args.log, args.content)
        with args.output.open("x", encoding="utf-8", newline="\n") as out:
            json.dump(data, out, sort_keys=True, indent=2)
            out.write("\n")
        return {"count": len(data), "path": str(args.output)}
    if args.command == "query":
        data = load_catalog(args.catalog)
        return {
            key: value
            for key, value in data.items()
            if args.text.casefold() in key.casefold()
        }
    plan = layout(args.file, args.catalog)
    result = {"name": plan.name, "blocks": len(plan.parts), "cells": len(plan.cells)}
    if args.command == "export":
        result["path"] = str(plan.export(args.output, namespace=args.namespace))
    else:
        plan.source()
    return result


def main():
    parser = argparse.ArgumentParser(prog="gridforge")
    parser.add_argument("--catalog", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    probe = commands.add_parser(
        "extract", help="join a completed probe log to Vanilla/Content"
    )
    probe.add_argument("log", type=Path)
    probe.add_argument("content", type=Path)
    probe.add_argument("output", type=Path)
    commands.add_parser("query").add_argument("text", nargs="?", default="")
    commands.add_parser("validate").add_argument("file", type=Path)
    emit = commands.add_parser("export")
    emit.add_argument("file", type=Path)
    emit.add_argument("--output", type=Path, default=Path("generated"))
    emit.add_argument("--namespace", default="GridForge.Generated")
    args = parser.parse_args()
    try:
        print(json.dumps(run(args), sort_keys=True))
    except (ValueError, OSError, KeyError) as error:
        detail = (
            error.detail
            if isinstance(error, PlanError)
            else {"code": "input", "message": str(error)}
        )
        print(json.dumps({"error": detail}), file=sys.stderr)
        return 1
    return 0
