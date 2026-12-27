"""Generate JSON Schema for tools that constrain model output or validate editor input."""

from .export import KEYWORDS
from .plan import PAINTS, POSE
from .project import SCHEMA


def schema():
    def record(required, **fields):
        return {
            "type": "object",
            "properties": fields,
            "required": required.split(),
            "additionalProperties": False,
        }

    def array(item, minimum=0):
        return {"type": "array", "items": item, "minItems": minimum}

    def vector(low):
        return {
            **array({"type": "integer", "minimum": low, "maximum": 2**31 - 1}, 3),
            "maxItems": 3,
        }

    name = {
        "type": "string",
        "pattern": "^[a-zA-Z_][a-zA-Z0-9_]*$",
        "not": {"enum": sorted(KEYWORDS)},
    }
    label = {"type": "string", "pattern": r"\S"}
    index = {"type": "integer", "minimum": 0}
    point = vector(-(2**31))
    size = vector(1)
    amount = {"type": "number", "minimum": 0, "maximum": 1e308}
    boolean = {"type": "boolean"}
    reference = {"root": name, "index": index}
    block = record(
        "kind x y z",
        kind=label,
        x=point["items"],
        y=point["items"],
        z=point["items"],
        paint={"enum": list(PAINTS)},
        pose={"enum": list(POSE)},
        progress={"type": "number", "minimum": 1e-45, "maximum": 1},
    )
    clearance = record(
        "name lower size",
        name=label,
        lower=point,
        size=size,
        eye=point,
        target=point,
        reach=amount,
    )
    clearance["dependentRequired"] = {
        "eye": ["target"],
        "target": ["eye"],
        "reach": ["eye", "target"],
    }
    power = record(
        "root index", **reference, supply=amount, load=amount, enabled=boolean
    )
    power["anyOf"] = [{"required": ["supply"]}, {"required": ["load"]}]
    fraction = {"type": "number", "minimum": 0, "maximum": 1}
    phase = record(
        "seconds",
        name=label,
        seconds={"type": "number", "exclusiveMinimum": 0},
        gravity=amount,
        density=fraction,
        end_density=fraction,
        rise_m={"type": "number"},
        solar=fraction,
        wind=fraction,
    )
    operation = record(
        "root mode phases",
        root=name,
        mode={"enum": ["station", "flight", "drive"]},
        phases=array(phase, 1),
        charge=fraction,
        hydrogen=fraction,
        end_charge=fraction,
        end_hydrogen=fraction,
        ammo_per_mount={"type": "integer", "minimum": 1},
        auxiliary=amount,
        disable=array(index),
        sectors=array(label),
        clearance=amount,
        mass=amount,
        speed=amount,
        stop=amount,
        exhaust=index,
        radius=amount,
        friction=amount,
        margin=amount,
        stock={"type": "object", "additionalProperties": index},
    )
    operation["if"] = {"properties": {"mode": {"const": "flight"}}}
    operation["then"] = {
        "required": ["mass", "speed", "stop", "exhaust"],
        "properties": {"phases": {"items": {"required": ["density", "gravity"]}}},
    }
    checks = record(
        "",
        operations=array(operation, 1),
        doors=array(
            record(
                "root index lower size open",
                **reference,
                lower=point,
                size=size,
                open=boolean,
            )
        ),
        routes=array(
            record(
                "name points",
                name=label,
                points=array(point, 2),
                size=size,
                step=index,
                support=array(label, 1),
            )
        ),
        clearance=array(clearance),
        sweeps=array(
            record(
                "name points size",
                name=label,
                points=array(point, 2),
                size=size,
                root=name,
            )
        ),
        power=array(power),
        damage=array(
            record(
                "root remove",
                root=name,
                remove={**array(index, 1), "uniqueItems": True},
            )
        ),
    )
    common = {"schema": {"const": SCHEMA}, "checks": {"$ref": "#/$defs/checks"}}
    root = {
        "name": name,
        "blocks": array({"$ref": "#/$defs/block"}, 1),
        "dynamic": boolean,
    }
    requirement = record(
        "",
        project=label,
        workshop={"type": "string", "pattern": "^[0-9]+$"},
        sha256={"type": "string", "pattern": "^[0-9a-f]{64}$"},
    )
    requirement["anyOf"] = [{"required": ["workshop"]}, {"required": ["project"]}]
    modded = {
        **common,
        "schema": {"const": 2},
        "mods": {
            "type": "object",
            "minProperties": 1,
            "propertyNames": {"pattern": "^[a-zA-Z_][a-zA-Z0-9_]*$"},
            "additionalProperties": requirement,
        },
    }
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "GridForge project",
        "$defs": {
            "block": block,
            "root": record("name blocks", **root),
            "checks": checks,
        },
        "oneOf": [
            record("name blocks", **common, **root),
            record("name blocks schema mods", **modded, **root),
            record(
                "name roots schema mods",
                **modded,
                name=name,
                roots=array({"$ref": "#/$defs/root"}, 1),
            ),
            record(
                "name roots",
                **common,
                name=name,
                roots=array({"$ref": "#/$defs/root"}, 1),
            ),
        ],
    }
