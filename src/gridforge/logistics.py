"""Screen conveyor runs using placed SDK sockets, independently of structural mounts."""

import os
from collections import defaultdict, deque
from math import isfinite

from ._sdk import SDK, _read, xyz
from .catalog import fingerprint
from .plan import PlanError
from .rotation import BY_DIRECTION, DIRECTION, rotate


def _role(kind, entry=None):
    if ":" in kind:
        return (entry or {}).get("role")
    # Semantics only. Dimensions, offsets, orientations and bore come from data.
    for role, prefixes in (
        ("sorter", ("ConveyorSorter",)),
        ("line", ("Conveyor", "WallInsertConveyor")),
        ("cargo", ("CargoContainer",)),
        ("connector", ("Connector",)),
        ("generator", ("O2H2Generator",)),
        ("tank", ("OxygenTank", "HydrogenTank")),
        ("hydrogen", ("HydrogenThruster",)),
        ("refill", ("MedicalRoom", "SurvivalKit")),
        ("production", ("Assembler", "Refinery", "Smelter", "Fabricator", "Gearforge")),
        (
            "service",
            (
                "TradeTerminal",
                "ContractBlock",
                "Reactor",
                "Drill",
                "Welder",
                "Grinder",
                "Gatling",
                "RockerLauncher",
                "RocketLauncher",
                "RocketTurret",
                "InteriorTurret",
            ),
        ),
        ("seat", ("Cockpit", "FighterCockpit")),
    ):
        if kind.startswith(prefixes):
            return role


def _normal(q):
    """Rotate local -Z by the dummy quaternion before applying the grid pose."""
    x, y, z, w = (float(q[k]) for k in "XYZW")
    if not abs(x * x + y * y + z * z + w * w - 1) < 0.001:
        raise ValueError("Invalid conveyor orientation")
    vector = (-2 * (x * z + y * w), -2 * (y * z - x * w), 2 * (x * x + y * y) - 1)
    if max(map(abs, vector)) < 0.999:
        raise ValueError("Oblique conveyor socket")
    return tuple(round(n) for n in vector)


def _local(sdk, plan, kind):
    _, _, model = sdk.definition(kind, plan.catalog[kind])
    changes = model.get("Dummies", {})
    rows = changes.get("Changed", []) if isinstance(changes, dict) else changes
    for row in rows:
        item = row.get("Value", row)
        name = item.get("Name") or ""
        if "conveyor" not in name.lower():
            continue
        t = item["Transform"]["Transform"]
        width, height, _ = xyz(item["Scale"])
        if not (isfinite(width) and width > 0 and width == height):
            raise ValueError(f"Unsupported conveyor socket on {kind}")
        position = xyz(t["Position"])
        if not all(map(isfinite, position)):
            raise ValueError(f"Invalid socket position on {kind}")
        yield name, position, _normal(t["Orientation"]), width


def _machine(server, kind, role, entry=None, sdk=None):
    """Use only the converter and inventories registered on this server block."""
    if ":" not in kind:
        data = _read(server.with_name(kind + "_ServerComposition.def"))
        refs = {r["Value"].get("Definition") for r in data["Components"]["Changed"]}

    def component(suffix):
        if ":" not in kind:
            matches = [
                d
                for f in server.parent.glob(kind + "_*" + suffix + ".def")
                if (d := _read(f))["Guid"] in refs
            ]
        else:
            from .systems import Ratings

            ratings = Ratings(sdk)
            ratings.profile = entry.profile
            matches = [
                ratings.inherited(path)
                for path in entry.profile.component_paths(kind, sdk.content)
                if path.stem.rstrip().endswith(suffix.rstrip("*"))
                or entry["components"].get(_read(path)["Guid"]) == suffix.rstrip("*")
            ]
            for value in matches:
                if isinstance(value.get("WhitelistedItems"), list):
                    value["WhitelistedItems"] = {"Added": value["WhitelistedItems"]}
        if len(matches) != 1:
            raise ValueError(f"Expected one registered {suffix} for {kind}")
        return matches[0]

    if role == "generator":
        converter = component("ItemToResourceConverter")
        inventory = component("InventoryDefinition")
        if (
            inventory["MaxMass"] <= 0
            or converter["ItemConsumed"] not in inventory["WhitelistedItems"]["Added"]
        ):
            raise ValueError(f"Converter input rejected by {kind}")
        load = converter["PowerableBlockResourceRequiredToOperate"]
        result = {}, (set(), set())
    else:
        converter = component("ItemConverterDefinition")
        inbound = component("InventoryInDefinition")
        outbound = component("InventoryOutDefinition*")
        allowed = set(inbound.get("WhitelistedItems", {}).get("Added", []))
        produced = set(outbound["WhitelistedItems"]["Added"])
        recipes = {
            table
            for group in converter["RecipeDefinitions"]["ModifiedKeys"]
            for table in group["$Value"]
        }
        if (
            not recipes
            or converter["MaxQueueSize"] <= 0
            or not produced
            or min(inbound["MaxMass"], outbound["MaxMass"]) <= 0
            or not (allowed or inbound.get("WhitelistedTypes"))
        ):
            raise ValueError(
                f"Expected production recipes and usable inventories on {kind}"
            )
        load = converter["ConsumedResource"]
        result = {"recipe_groups": len(recipes)}, (allowed, produced)
    if type(load) not in (int, float) or not isfinite(load) or load < 0:
        raise ValueError(f"Invalid converter demand on {kind}")
    info, items = result
    info["converter_load"] = load
    return converter, info, items


def _gas(sdk, plan, kind, role, converter):
    """Match actual recipe and interaction resource IDs without exporting them."""
    if role == "hydrogen":
        return ["Hydrogen"]
    if role not in ("tank", "generator", "refill"):
        return []
    server = sdk.server(kind, plan.catalog[kind])
    gases = {
        _read(sdk.content / "System/ResourceTypes" / (name + ".def"))["Guid"]: name
        for name in ("Hydrogen", "Oxygen")
    }
    if role == "generator":
        ice = _read(sdk.content / "Items/Ores/IceOre/IceOreItem.def")
        if (
            converter["ItemConsumed"] != ice["Guid"]
            or converter["MaxItemsPerSecondConsumed"] <= 0
        ):
            raise ValueError(f"Expected a working ice conversion recipe for {kind}")
        ids = {
            r["Value"]["Resource"]
            for r in converter["ResourcesProduced"]["Changed"]
            if r["Value"]["ConversionRate"] > 0
        }
    else:
        stats = _read(server.with_name(kind + "_InteractionStatModifierDefinition.def"))
        ids = {
            r["Value"]["Resource"]
            for r in stats["Stats"]["Changed"]
            if r["Value"]["MaxRate"] > 0
        }
    names = sorted(gases[k] for k in gases.keys() & ids)
    expected = (
        ["Hydrogen" if kind.startswith("Hydrogen") else "Oxygen"]
        if role == "tank"
        else ["Hydrogen", "Oxygen"]
    )
    if names != expected:
        raise ValueError(f"Expected {' and '.join(expected)} resources for {kind}")
    return names


def _ports(block, local, role):
    axes = BY_DIRECTION[block.forward, block.up]
    for name, position, normal, bore in local:
        if role == "connector" and normal == (0, 0, -1):
            # The external coupling is tested separately by dock.
            continue
        direction = rotate(normal, axes)
        axis = next(i for i, v in enumerate(direction) if v)
        expected = (
            block.lower[axis] - 0.5 + (block.size[axis] if direction[axis] > 0 else 0)
        )
        world = [x + 4 * y for x, y in zip(block.pivot, rotate(position, axes))]
        centre = tuple(round(2 * v) / 2 for v in world)
        # Reject recessed markers rather than connecting across solid cells.
        usable = centre[axis] == expected and all(
            abs(x - y) <= (0.24 if along else 0.12)
            for x, y, along in zip(centre, world, direction)
        )
        usable = usable and all(
            block.lower[i] - 0.5 < centre[i] < block.lower[i] + block.size[i] - 0.5
            for i in range(3)
            if i != axis
        )
        yield {
            "name": name,
            "at": centre,
            "normal": direction,
            "width_m": bore,
            "usable": usable,
        }


def _paths(devices, edges, start, large=False):
    """An appliance can consume from a line but cannot join two lines."""
    found = {start: [start]}
    queue = deque([start])
    while queue:
        i = queue.popleft()
        for j, width in edges[i].items():
            if j in found or large and width < 1.5:
                continue
            found[j] = [*found[i], j]
            if devices[j]["role"] in ("line", "cargo", "connector"):
                queue.append(j)
    return found


def _front_obstruction(plan, part):
    """Reserve the mating face on this grid even before a visitor is staged."""
    direction = DIRECTION[part.forward]
    axis = abs(direction) - 1
    a, b = (axis + 1) % 3, (axis + 2) % 3
    cell = list(part.lower)
    cell[axis] += part.size[axis] if direction > 0 else -1
    for u in range(part.lower[a], part.lower[a] + part.size[a]):
        cell[a] = u
        for v in range(part.lower[b], part.lower[b] + part.size[b]):
            cell[b] = v
            other = plan.cells.get(tuple(cell))
            if other is not None:
                return other


def _network(plan, sdk, cache, disabled):
    devices = {}
    products = {}
    by_position = defaultdict(list)
    issues = []

    def problem(i, code, message):
        issues.append(
            {
                "code": code,
                "message": message,
                "root": plan.name,
                "index": i,
                "kind": plan.parts[i].kind,
                "at": plan.parts[i].lower,
            }
        )

    for i, block in enumerate(plan.parts):
        kind = block.kind
        role = _role(kind, plan.catalog[kind])
        if not role:
            continue
        key = kind, plan.catalog[kind]["prefab"], plan.catalog[kind].get("source")
        if key not in cache:
            local = list(_local(sdk, plan, kind))
            converter, info, items = None, {}, None
            if role in ("production", "generator"):
                converter, info, items = _machine(
                    sdk.server(kind, plan.catalog[kind]),
                    kind,
                    role,
                    plan.catalog[kind],
                    sdk,
                )
            cache[key] = local, _gas(sdk, plan, kind, role, converter), info, items
        local, gases, info, items = cache[key]
        if role == "production":
            products[i] = items
        ports = list(_ports(block, local, role))
        devices[i] = {"index": i, "role": role, "kind": kind, "ports": ports, **info}
        if gases:
            if role == "generator":
                devices[i].update(feed="Ice", produces=gases)
            else:
                devices[i]["requires"] = gases
        if i in disabled:
            problem(i, "disabled", "Disabled equipment cannot provide service")
            continue
        if i in plan.progress:
            problem(i, "unfinished_line", "Finish the block before testing flow")
            continue
        if role == "sorter":
            problem(
                i, "sorter", "Filter and direction require independent verification"
            )
            continue
        if role == "connector":
            blocker = _front_obstruction(plan, block)
            if blocker is not None:
                problem(i, "blocked_face", f"Clear row {blocker} from the mating face")
        for port in ports:
            if port["usable"]:
                by_position[port["at"]].append((i, port))

    edges = defaultdict(dict)
    for group in by_position.values():
        if len(group) < 2:
            continue
        if len(group) != 2:
            problem(
                group[0][0],
                "ambiguous_port",
                "More than two markers share this position",
            )
            continue
        (i, a), (j, b) = group
        if i == j or a["normal"] != tuple(-v for v in b["normal"]):
            continue
        if a["width_m"] != b["width_m"]:
            problem(
                i,
                "bore",
                f"Port at {a['at']} faces a different width on row {j}. Use an adaptor",
            )
            continue
        a["peer"], b["peer"] = j, i
        edges[i][j] = edges[j][i] = max(a["width_m"], edges[i].get(j, 0))

    stores = [i for i, d in devices.items() if d["role"] == "cargo"]
    supply = [i for i, d in devices.items() if d["role"] == "generator"]
    if (
        len(stores) == 1
        and all(d["role"] in ("cargo", "line") for d in devices.values())
        and edges[stores[0]]
    ):
        problem(
            stores[0], "no_destination", "Connect this run to a second store or service"
        )
    anchor = stores[0] if stores else None
    paths = _paths(devices, edges, anchor) if stores else {}
    wide = _paths(devices, edges, anchor, large=True) if stores else {}
    for i, d in devices.items():
        role = d["role"]
        if role == "line" and len(edges[i]) < 2:
            problem(
                i,
                "dead_end",
                "Connect both ends of this run or remove the unused segment",
            )
        if i not in paths or not edges[i]:
            problem(
                i, "unserved", "Route a usable conveyor path to common cargo storage"
            )
        else:
            d["cargo_path"] = paths[i][::-1]
            if i in wide:
                d["large_path"] = wide[i][::-1]
            elif role in ("cargo", "production", "connector") and any(
                p["width_m"] >= 1.5 for p in d["ports"]
            ):
                problem(
                    i,
                    "restricted",
                    "Provide a large-port route to storage for full-size items",
                )
        if role in ("tank", "hydrogen", "refill"):
            reachable = _paths(devices, edges, i)
            source = next(
                (
                    j
                    for j in supply
                    if j in reachable
                    and j in paths
                    and set(d["requires"]) <= set(devices[j]["produces"])
                ),
                None,
            )
            if source is None:
                problem(
                    i, "gas_supply", "Connect an O2/H2 generator with a feed from cargo"
                )
            else:
                d["generator_path"] = reachable[source]
    # Shared inventory IDs identify potential handoffs. Actual recipe inputs
    # and counts still need checking against the intended job.
    transfers = []
    for i, (_, outputs) in products.items():
        reachable = _paths(devices, edges, i, large=True)
        for j, (inputs, _) in products.items():
            shared = outputs & inputs
            if i != j and shared and j in reachable:
                transfers.append(
                    {"path": reachable[j], "compatible_items": len(shared)}
                )
    return {
        "root": plan.name,
        "devices": list(devices.values()),
        "issues": issues,
        "production_links": transfers,
        "converter_load": sum(
            d.get("converter_load", 0) for i, d in devices.items() if i not in disabled
        ),
    }


def logistics(plans, *, sdk=None, disabled=()):
    plans = list(plans)
    if not plans or (disabled and len(plans) != 1):
        raise ValueError("Supply roots and disable equipment only on a single root")
    if any(type(i) is not int or not 0 <= i < len(plans[0].parts) for i in disabled):
        raise ValueError("Disable by root-local placement index")
    location = sdk or os.environ.get("GRIDFORGE_SDK")
    if not location:
        raise ValueError("Supply --sdk or GRIDFORGE_SDK to verify conveyor sockets")
    source = SDK(location)
    cache = {}
    try:
        roots = [_network(p, source, cache, disabled) for p in plans]
    except (TypeError, KeyError, AttributeError, OverflowError) as error:
        raise ValueError(
            f"Incomplete SDK conveyor or resource data: {error}"
        ) from error
    issues = [issue for root in roots for issue in root["issues"]]
    return {
        "ok": not issues,
        "issues": issues,
        "roots": roots,
        "catalog": fingerprint(plans[0].catalog),
        "build": plans[0].catalog.build,
        "assumptions": [
            "Static SDK conveyor sockets on each root independently.",
            "No live transfer, recipe, ownership, power, gas pressure or inventory simulation.",
        ],
    }


def screen(plans, *, sdk=None, disabled=()):
    """No SDK dependency for geometry without logistics equipment."""
    if any(_role(b.kind, p.catalog[b.kind]) for p in plans for b in p.parts):
        return logistics(plans, sdk=sdk, disabled=disabled)


def require_network(plans, *, sdk=None):
    report = screen(plans, sdk=sdk)
    if report and not report["ok"]:
        raise PlanError("logistics", "Repair the conveyor network", **report)
    return report
