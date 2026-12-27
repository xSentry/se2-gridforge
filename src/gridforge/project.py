"""Versioned JSON interchange, shared by the CLI and editor integrations."""

import json
from pathlib import Path

from .catalog import fingerprint, load_catalog, unique
from .export import identifier
from .plan import POSE, Plan, PlanError

SCHEMA = 1
INVERSE = {(f, u): k for k, (f, u, _) in POSE.items()}


def _invalid(token):
    raise ValueError(f"Invalid JSON number {token}")


def read(path):
    return json.loads(
        Path(path).read_text(encoding="utf-8-sig"),
        object_pairs_hook=unique,
        parse_constant=_invalid,
    )


def diff(before, after):
    a, b = load_catalog(before), load_catalog(after)
    changed = {}
    for k in sorted(a.keys() & b.keys()):
        changes = {
            field: {"before": a[k].get(field), "after": b[k].get(field)}
            for field in sorted(a[k].keys() | b[k].keys())
            if a[k].get(field) != b[k].get(field)
        }
        if changes:
            changed[k] = changes
    return {
        "schema": SCHEMA,
        "from_build": a.build,
        "to_build": b.build,
        "before": fingerprint(a),
        "after": fingerprint(b),
        "removed": sorted(a.keys() - b.keys()),
        "added": sorted(b.keys() - a.keys()),
        "changed": changed,
    }


def document(name, plans, checks=None):
    """Return a lossless authoring document. No prefab data is embedded."""
    plans = list(plans)
    roots = []
    for p in plans:
        blocks = [
            dict(
                kind=b.kind,
                x=b.lower[0],
                y=b.lower[1],
                z=b.lower[2],
                paint=b.paint,
                pose=INVERSE[b.forward, b.up],
                progress=p.progress.get(i, 1),
            )
            for i, b in enumerate(p.parts)
        ]
        roots.append(dict(name=p.name, dynamic=p.dynamic, blocks=blocks))
    profile = plans[0].catalog.profile if plans else None
    return dict(
        schema=2 if profile else SCHEMA,
        **({"mods": profile.requirements()} if profile else {}),
        name=name,
        roots=roots,
        checks=checks if checks is not None else {},
    )


def parse(data, catalog=None, *, allow_overlap=False):
    """Preview may split rejected parts into separate roots to retain collision evidence."""
    if (
        not isinstance(data, dict)
        or type(data.get("schema", 1)) is not int
        or data.get("schema", 1) not in (SCHEMA, 2)
    ):
        raise ValueError("Expected a schema 1 or 2 layout")
    if data.get("schema") == 2:
        from ._profile import cached_for

        catalog = load_catalog(catalog if catalog is not None else cached_for(data))
        if not catalog.profile:
            raise ValueError("Schema 2 requires a mod profile")
        data = data.copy()
        catalog.profile.check(data.pop("mods", None))
    name = identifier(data.get("name"))
    checks = data.get("checks", {})
    if not isinstance(checks, dict):
        raise ValueError("checks must be an object")
    if "roots" in data:
        if set(data) - {"name", "roots", "schema", "checks"}:
            raise ValueError("Expected name, schema, roots and checks")
        roots = data["roots"]
    else:
        roots = [{k: v for k, v in data.items() if k not in ("schema", "checks")}]
    if not isinstance(roots, list) or not roots:
        raise ValueError("Expected a non-empty roots array")
    catalog = load_catalog(catalog)
    if catalog.profile and data.get("schema") != 2:
        raise ValueError("Declare the loaded mod profile using schema 2 and mods")
    plans = []
    names = set()
    for root in roots:
        if (
            not isinstance(root, dict)
            or set(root) - {"name", "dynamic", "blocks"}
            or not isinstance(root.get("blocks"), list)
        ):
            raise ValueError("Expected name, optional dynamic and a blocks array")
        key = identifier(root.get("name"))
        if key in names:
            raise ValueError(f"Duplicate root {key}")
        names.add(key)
        plan = Plan(key, catalog=catalog, dynamic=root.get("dynamic", False))
        plans.append(plan)
        if not root["blocks"]:
            raise PlanError("empty", "Place at least one block", root=key)
        for index, block in enumerate(root["blocks"]):
            try:
                plan.put(**block)
            except PlanError as error:
                error.detail.update(index=index, root=key)
                if not allow_overlap or error.detail["code"] != "overlap":
                    raise
                # Preserve insertion order (global IDs) while separating colliding boxes.
                plan = Plan(
                    key + f"_overlap_{index}", catalog=catalog, dynamic=plan.dynamic
                )
                plan.source_root = key
                plan.source_offset = index
                plans.append(plan)
                plan.put(**block)
            except TypeError as error:
                raise ValueError(
                    f"Invalid block {key}[{index}] fields: {error}"
                ) from error
    return name, plans, checks


def repair(data, catalog, limit=8):
    """Propose vertical shifts on a copy. Never alter the input or drop a block."""
    from copy import deepcopy

    if type(limit) is not int or not 1 <= limit <= 32:
        raise ValueError("Choose 1 to 32 repair attempts")
    layout = deepcopy(data)
    edits = []
    while True:
        try:
            name, plans, checks = parse(layout, catalog)
            return name, plans, checks, layout, edits
        except PlanError as error:
            detail = error.detail
            if detail["code"] != "overlap" or len(edits) >= limit:
                detail["attempted"] = edits
                raise
            root = next(
                r for r in layout.get("roots", [layout]) if r["name"] == detail["root"]
            )
            row = root["blocks"][detail["index"]]
            edits.append(
                {
                    "root": detail["root"],
                    "index": detail["index"],
                    "before": [row[k] for k in ("x", "y", "z")],
                    "after": detail["suggested_lower"],
                }
            )
            row["x"], row["y"], row["z"] = detail["suggested_lower"]
