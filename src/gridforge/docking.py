"""Screen a staged pair of connectors, the approach and both conveyor networks."""

import os

from ._sdk import SDK, _read
from .catalog import fingerprint
from .engineering import _box, _impact
from .export import validate_roots
from .logistics import logistics
from .rotation import DIRECTION


def _face(part, direction):
    """Cell centres are integers. Face centres can lie between them."""
    at = [lo + (n - 1) / 2 for lo, n in zip(part.lower, part.size)]
    axis = abs(direction) - 1
    at[axis] += part.size[axis] / 2 * (1 if direction > 0 else -1)
    return at


def _definition(sdk, plan, part, suffix):
    row = plan.catalog[part.kind]
    if ":" in part.kind:
        from .systems import Ratings

        ratings = Ratings(sdk)
        ratings.profile = row.profile
        keys = [key for key, typ in row["components"].items() if typ == suffix]
        if len(keys) != 1:
            raise ValueError(f"Missing or ambiguous {suffix}")
        return ratings.inherited(row.profile.path(keys[0], sdk.content))
    server = sdk.server(part.kind, plan.catalog[part.kind])
    return _read(server.with_name(f"{part.kind}_{suffix}.def"))


def _connector(sdk, plan, index):
    if type(index) is not int or not 0 <= index < len(plan.parts):
        raise ValueError(f"Unknown connector index on {plan.name}")
    part = plan.parts[index]
    if (
        part.kind not in ("Connector150", "Connector50")
        and plan.catalog[part.kind].get("role") != "connector"
    ):
        raise ValueError(
            f"Expected Connector150 or Connector50 at {plan.name}[{index}]"
        )
    spec = _definition(sdk, plan, part, "ConnectorDefinition")
    if not spec.get("ConnectorSize"):
        raise ValueError(f"Missing connector size for {part.kind}")
    return spec["ConnectorSize"], {
        "root": plan.name,
        "index": index,
        "kind": part.kind,
        "forward": part.forward,
        "face": _face(part, DIRECTION[part.forward]),
    }


def _blocked_gap(plans, part, axis, distance):
    start = list(part.lower)
    start[axis] += part.size[axis] if distance > 0 else distance
    size = list(part.size)
    size[axis] = abs(distance)
    for root in plans:
        for i, other in enumerate(root.parts):
            if _impact(start, start, size, _box(other.lower, other.size)) is not None:
                return {"code": "gap", "root": root.name, "index": i}


def _obstruction(plans, visitor, axis, distance):
    """Sweep individual occupied boxes from the staged pose out and back."""
    lower = [min(p.lower[i] for p in visitor.parts) for i in range(3)]
    end = [max(p.lower[i] + p.size[i] for p in visitor.parts) for i in range(3)]
    lower[axis] += min(0, distance)
    end[axis] += max(0, distance)
    for root in plans:
        if root is visitor:
            continue
        for i, part in enumerate(root.parts):
            if _impact(part.lower, part.lower, part.size, (lower, end)) is None:
                continue
            box = _box(part.lower, part.size)
            for j, moving in enumerate(visitor.parts):
                start = list(moving.lower)
                start[axis] += distance
                if _impact(start, moving.lower, moving.size, box) is not None:
                    return {
                        "code": "approach",
                        "root": root.name,
                        "index": i,
                        "visitor_index": j,
                    }


def dock(plans, host, visitor, *, gap, travel, sdk=None):
    """Check two (root name, placement index) references in a shared cell frame."""
    if type(gap) is not int or gap < 0 or type(travel) is not int or travel <= 0:
        raise ValueError("Supply a nonnegative gap and positive approach in cells")
    location = sdk or os.environ.get("GRIDFORGE_SDK")
    if not location:
        raise ValueError("Supply --sdk or GRIDFORGE_SDK with the Mod SDK folder")
    source = SDK(location)
    validate_roots(plans)
    roots = {p.name: p for p in plans}
    fixed, moving = roots[host[0]], roots[visitor[0]]
    if fixed is moving or not moving.dynamic:
        raise ValueError("Use a separate dynamic visitor")
    if fixed.progress or moving.progress:
        raise ValueError("Finish both roots before checking the berth")
    a, left = _connector(source, fixed, host[1])
    b, right = _connector(source, moving, visitor[1])
    direction = DIRECTION[left["forward"]]
    axis, sign = abs(direction) - 1, 1 if direction > 0 else -1
    target = left["face"].copy()
    target[axis] += sign * gap
    issues = []
    if a != b:
        issues.append({"code": "connector_size"})
    if direction != -DIRECTION[right["forward"]]:
        issues.append({"code": "opposition"})
    if target != right["face"]:
        issues.append({"code": "alignment", "expected_face": target})
    if gap and (hit := _blocked_gap(plans, fixed.parts[host[1]], axis, sign * gap)):
        issues.append(hit)
    if hit := _obstruction(plans, moving, axis, sign * travel):
        issues.append(hit)
    network = logistics([fixed, moving], sdk=location)
    issues.extend(network["issues"])
    for root, port in zip(network["roots"], (left, right)):
        device = next(d for d in root["devices"] if d["index"] == port["index"])
        port["cargo_path"] = device.get("large_path", device.get("cargo_path", []))
    return {
        "build": fixed.catalog.build,
        "catalog": fingerprint(fixed.catalog),
        "host": left,
        "visitor": right,
        "gap_cells": gap,
        "travel_cells": travel,
        "cargo_checked": True,
        "issues": issues,
        "ok": not issues,
        "assumptions": [
            "Local forward is the mating normal. Gap is authored, not a capture range.",
            "Fixed heading and occupied boxes only. Check moving parts and exhaust separately.",
            "No lock, transfer, power, mount or control simulation.",
        ],
    }
