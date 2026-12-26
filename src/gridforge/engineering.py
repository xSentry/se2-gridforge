"""Conservative, read-only engineering checks in a shared 25 cm coordinate frame."""

from bisect import bisect_left
from collections import defaultdict
from fractions import Fraction
from functools import cache, cached_property
from heapq import heappop, heappush
from itertools import pairwise, product
from math import dist

from .export import validate_roots
from .mounts import contacts


def _fields(row, required, optional=()):
    if not isinstance(row, dict):
        raise ValueError("Expected an object for engineering checks")
    missing = set(required) - row.keys()
    unexpected = row.keys() - set(required) - set(optional)
    if missing or unexpected:
        raise ValueError(
            f"Missing keys {sorted(missing)}, unexpected keys {sorted(unexpected)}"
        )


def _vec(value, *, size=False):
    if (
        not isinstance(value, (tuple, list))
        or len(value) != 3
        or any(
            type(n) is not int or not -(2**31) <= n < 2**31 or (size and n <= 0)
            for n in value
        )
    ):
        raise ValueError(
            f"Expected three {'positive ' if size else ''}integers, got {value!r}"
        )
    return tuple(value)


def _points(row):
    points = row["points"]
    if not isinstance(points, (tuple, list)) or len(points) < 2:
        raise ValueError("Supply at least two points")
    return [_vec(p) for p in points]


def _amount(value):
    if type(value) not in (float, int) or not 0 <= value <= 1e308:
        raise ValueError("Expected a finite nonnegative amount")
    return value


def _issue(code, message, **info):
    return {"code": code, "message": message, **info}


def _box(lower, size):
    return lower, tuple(a + n for a, n in zip(lower, size))


def _contains(outer, inner):
    return all(a <= c and d <= b for a, b, c, d in zip(*outer, *inner))


def _frame(box, opening):
    """Split around a rectangular door opening, preserving the jambs."""
    if opening is None:
        yield box
        return
    lo, hi = map(list, box)
    for i, (left, right) in enumerate(zip(*opening)):
        if lo[i] < left:
            edge = hi.copy()
            edge[i] = left
            yield tuple(lo), tuple(edge)
            lo[i] = left
        if right < hi[i]:
            edge = lo.copy()
            edge[i] = right
            yield tuple(edge), tuple(hi)
            hi[i] = right


def _impact(start, end, size, box):
    """Earliest contact followed by positive overlap. Flush faces can slide."""
    enter, leave = 0, 1
    for a, b, n, low, high in zip(start, end, size, *box):
        if max(a, b) + n <= low or min(a, b) >= high:
            return None
        if b != a:
            first, last = sorted(
                (Fraction(low - a - n, b - a), Fraction(high - a, b - a))
            )
            enter, leave = max(first, enter), min(last, leave)
            if enter >= leave:
                return None
    return enter


class _Scene:
    def __init__(self, plans, doors):
        self.plans = {p.name: p for p in plans}
        self.solid = {}
        self.boxes = []
        openings = {}
        for row in doors:
            _fields(row, ("root", "index", "lower", "size", "open"))
            ref = self.ref(row)
            part = self.part(ref)
            hole = _box(_vec(row["lower"]), _vec(row["size"], size=True))
            if (
                ref in openings
                or type(row["open"]) is not bool
                or not _contains(_box(part.lower, part.size), hole)
            ):
                raise ValueError(f"Expected one open/closed aperture within {ref}")
            openings[ref] = hole if row["open"] else None
        for plan in plans:
            for index, part in enumerate(plan.parts):
                ref = plan.name, index
                for box in _frame(_box(part.lower, part.size), openings.get(ref)):
                    self.boxes.append((ref, box))
                    cells = product(*(range(a, b) for a, b in zip(*box)))
                    self.solid.update(dict.fromkeys(cells, ref))

    @cached_property
    def columns(self):
        heights = defaultdict(list)
        for x, y, z in self.solid:
            heights[x, z].append(y)
        for ys in heights.values():
            ys.sort()
        return heights

    def root(self, name):
        if not isinstance(name, str) or name not in self.plans:
            raise ValueError(f"Unknown root {name!r}")
        return self.plans[name]

    def ref(self, row):
        plan = self.root(row["root"])
        i = row["index"]
        if type(i) is not int or not 0 <= i < len(plan.parts):
            raise ValueError(f"Invalid placement index {i!r} in {plan.name}")
        return plan.name, i

    def part(self, ref):
        return self.plans[ref[0]].parts[ref[1]]

    def blocker(self, ref):
        return {"root": ref[0], "index": ref[1], "kind": self.part(ref).kind}

    def hit(self, start, end, size, ignore=None):
        best = None
        for ref, box in self.boxes:
            if ref == ignore or ref[0] == ignore:
                continue
            t = _impact(start, end, size, box)
            if t is not None and (best is None or t < best[0]):
                at = [
                    max(c, min(d - 1, int((a + (b - a) * t) // 1)))
                    for a, b, c, d in zip(start, end, *box)
                ]
                best = t, at, ref
        if best:
            t, at, ref = best
            return {"at": at, "fraction": float(t), **self.blocker(ref)}

    def clearance(self, row):
        _fields(row, ("name", "lower", "size"), ("eye", "target", "reach"))
        at, size = _vec(row["lower"]), _vec(row["size"], size=True)
        eye = target = None
        if {"eye", "target", "reach"} & row.keys():
            if "eye" not in row or "target" not in row:
                raise ValueError("Provide both eye and target for service access")
            eye, target = _vec(row["eye"]), _vec(row["target"])
            reach = _amount(row.get("reach", 16))
            if not _contains(_box(at, size), _box(eye, (1, 1, 1))):
                raise ValueError("Eye must be inside service volume")
        hit = self.hit(at, at, size)
        if hit:
            return _issue(
                "clearance", "Move the obstruction outside the service volume", **hit
            )
        if eye:
            ref = self.solid.get(target)
            if not ref:
                return _issue(
                    "missing_target", "Select an occupied interaction cell", at=target
                )
            if dist(eye, target) > reach:
                return _issue(
                    "reach",
                    "Move the service position closer",
                    at=target,
                    distance=dist(eye, target),
                    reach=reach,
                    **self.blocker(ref),
                )
            # Use exact half cells to trace between eye and target centres.
            start, end = [
                tuple(Fraction(2 * v + 1, 2) for v in point) for point in (eye, target)
            ]
            hit = self.hit(start, end, (0, 0, 0), ignore=ref)
            if hit:
                return _issue("sight", "Clear the line from eye to target", **hit)

    def sweep(self, row):
        _fields(row, ("name", "size", "points"), ("root",))
        points, size = _points(row), _vec(row["size"], size=True)
        if "root" in row:
            plan = self.root(row["root"])
            if not plan.dynamic:
                raise ValueError("Only a dynamic root can move with a sweep")
            for index, part in enumerate(plan.parts):
                if not _contains(_box(points[0], size), _box(part.lower, part.size)):
                    return _issue(
                        "envelope",
                        "Expand the initial envelope to contain the moving root",
                        at=part.lower,
                        root=plan.name,
                        index=index,
                    )
        for i, (start, end) in enumerate(pairwise(points)):
            hit = self.hit(start, end, size, ignore=row.get("root"))
            if hit:
                return _issue(
                    "sweep", "Reroute the sweep or widen the lane", leg=i, **hit
                )


def _route(scene, row):
    _fields(row, ("name", "points"), ("size", "step", "support"))
    points = _points(row)
    width, height, depth = _vec(row.get("size", (3, 8, 3)), size=True)
    step = row.get("step", 0)
    if type(step) is not int or not 0 <= step < height:
        raise ValueError("Step must be a nonnegative integer below the body height")
    support = row.get("support")
    if "support" in row and (
        not isinstance(support, list)
        or not support
        or not all(isinstance(s, str) for s in support)
    ):
        raise ValueError("Supply a list of supported floor kinds")

    # Restrict vertical choices to existing surfaces, even for large step values.
    def levels(x, y, z):
        yield y
        if step:
            for floor in scene.columns.get((x, z), ()):
                if 0 < abs(floor + 1 - y) <= step:
                    yield floor + 1

    @cache
    def obstruction(point, extra=0):
        x, y, z = point
        for u in range(x, x + width):
            for w in range(z, z + depth):
                floor = (u, y - 1, w)
                ref = scene.solid.get(floor)
                if not ref or (support and scene.part(ref).kind not in support):
                    return _issue(
                        "support", "Place a continuous walking surface", at=floor
                    )
                ys = scene.columns[u, w]
                j = bisect_left(ys, y)
                if j < len(ys) and ys[j] < y + height + extra:
                    hit = u, ys[j], w
                    return _issue(
                        "headroom",
                        "Clear the route volume or check door aperture",
                        at=hit,
                        **scene.blocker(scene.solid[hit]),
                    )
        return None

    def path(start, end):
        def distance(p):
            return sum(abs(a - b) for a, b in zip(p, end))

        previous = {start: None}
        cost = {start: 0}
        queue = [(distance(start), 0, start)]
        best = None
        while queue:
            _, spent, here = heappop(queue)
            if here == end:
                result = []
                while here is not None:
                    result.append(here)
                    here = previous[here]
                return result[::-1], None
            if spent != cost[here]:
                continue
            x, y, z = here
            for dx, dz in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                for ny in levels(x + dx, y, z + dz):
                    dy = ny - y
                    nxt = (x + dx, ny, z + dz)
                    weight = spent + 1 + abs(dy)
                    if weight >= cost.get(nxt, float("inf")):
                        continue
                    problem = obstruction(nxt, max(0, -dy))
                    if not problem and dy > 0:
                        problem = obstruction(here, dy)
                    if problem:
                        score = distance(nxt), distance(here), spent
                        if best is None or score < best[0]:
                            best = (score, problem, here)
                        continue
                    previous[nxt], cost[nxt] = here, weight
                    heappush(queue, (weight + distance(nxt), weight, nxt))
        _, issue, near = best
        return [], {**issue, "near": near}

    result = [points[0]]
    for i, (start, end) in enumerate(pairwise(points)):
        problem = obstruction(start) or obstruction(end)
        if problem:
            return result, {**problem, "leg": i, "goal": end}
        leg, problem = path(start, end)
        if problem:
            return result, {**problem, "leg": i, "goal": end}
        result.extend(leg[1:])
    return result, None


def _components(plan, edges, removed, strict=False):
    graph = {i: set() for i in range(len(plan.parts)) if i not in removed}
    for a, b, status in edges:
        if (
            status == "blocked"
            or (strict and status != "confirmed")
            or a in removed
            or b in removed
        ):
            continue
        graph[a].add(b)
        graph[b].add(a)
    groups = []
    seen = set()
    for i in graph:
        if i in seen:
            continue
        group, pending = {i}, [i]
        while pending:
            found = graph[pending.pop()] - group
            pending.extend(found)
            group.update(found)
        groups.append(sorted(group))
        seen.update(group)
    return groups


def _balance(plan, indices, power, issues, **context):
    # Use decimal inputs exactly so 0.3 supply covers loads of 0.1 and 0.2.
    supply = sum(Fraction(str(power[i][0])) for i in indices if i in power)
    load = sum(Fraction(str(power[i][1])) for i in indices if i in power)
    if max(supply, load) > 1e308:
        raise ValueError("Power total exceeds numeric range")
    reserve = supply - load
    if reserve < 0:
        consumers = [i for i in indices if i in power and power[i][1] > 0]
        issues.append(
            _issue(
                "power",
                "Increase supply on this root or reduce demand",
                check="damage" if "scenario" in context else "power",
                root=plan.name,
                at=plan.parts[consumers[0]].lower,
                loads=consumers,
                deficit=float(-reserve),
                **context,
            )
        )
    return {"supply": float(supply), "load": float(load), "reserve": float(reserve)}


def _electrical(scene, checks, report):
    power = defaultdict(dict)
    for row in checks.get("power", []):
        _fields(row, ("root", "index"), ("supply", "load", "enabled"))
        name, i = scene.ref(row)
        enabled = row.get("enabled", True)
        if (
            i in power[name]
            or type(enabled) is not bool
            or not (row.keys() & {"supply", "load"})
        ):
            raise ValueError(
                f"Declare power once per placement with supply or load: {name} {i}"
            )
        power[name][i] = tuple(
            _amount(row.get(key, 0)) * enabled for key in ("supply", "load")
        )
    issues = report["issues"]
    for name, ratings in power.items():
        report["power"][name] = _balance(
            scene.root(name), list(ratings), ratings, issues
        )
    edges = {}
    for number, row in enumerate(checks.get("damage", [])):
        _fields(row, ("root", "remove"))
        plan = scene.root(row["root"])
        removed = row["remove"]
        if not isinstance(removed, list) or not removed:
            raise ValueError("Supply the indices to remove in this damage scenario")
        gone = {scene.ref({"root": plan.name, "index": i})[1] for i in removed}
        if len(gone) != len(removed):
            raise ValueError("Repeated removal in one scenario")
        if plan.name not in edges:
            edges[plan.name] = contacts(plan)
        groups = _components(plan, edges[plan.name], gone)
        confirmed = _components(plan, edges[plan.name], gone, strict=True)
        if len(groups) != 1:
            issues.append(
                _issue(
                    "split",
                    "Add a redundant mount path around the removed placements",
                    check="damage",
                    root=plan.name,
                    scenario=number,
                    at=plan.parts[removed[0]].lower,
                    components=len(groups),
                )
            )
        balances = (
            [
                _balance(
                    plan, g, power[plan.name], issues, scenario=number, component=j
                )
                for j, g in enumerate(groups)
            ]
            if plan.name in power
            else []
        )
        report["damage"].append(
            {
                "root": plan.name,
                "remove": sorted(gone),
                "components": groups,
                "uncertain": len(confirmed) != len(groups),
                "confirmed_components": confirmed,
                "power": balances,
            }
        )


def analyze(plans, checks, *, sdk=None):
    """Test declared scenarios on a shared grid, returning a JSON-ready diagnostic report."""
    plans = list(plans)
    validate_roots(plans)
    _fields(
        checks,
        (),
        ("routes", "doors", "clearance", "sweeps", "damage", "power", "operations"),
    )
    for name, rows in checks.items():
        if not isinstance(rows, list):
            raise ValueError(f"Expected a list for {name}")
        if name in ("routes", "clearance", "sweeps"):
            for row in rows:
                if (
                    not isinstance(row, dict)
                    or not isinstance(row.get("name"), str)
                    or not row["name"].strip()
                ):
                    raise ValueError(f"Supply a name for each check in {name}")
    scene = _Scene(plans, checks.get("doors", []))
    issues = []
    report = {
        "issues": issues,
        "routes": [],
        "power": {},
        "damage": [],
        "assumptions": [
            "Static occupancy boxes with declared door apertures and floor support",
            "Fixed vehicle orientation with linear translations",
            "Declared simultaneous power per root, independent damage scenarios",
            "Possible mount contacts may connect components. Native behaviour remains unverified.",
        ],
    }
    for kind, method in (("clearance", scene.clearance), ("sweeps", scene.sweep)):
        for n, row in enumerate(checks.get(kind, [])):
            issue = method(row)
            if issue:
                issues.append({"check": kind, "name": row["name"], "row": n, **issue})
    for n, row in enumerate(checks.get("routes", [])):
        path, issue = _route(scene, row)
        report["routes"].append({"name": row["name"], "path": path, "ok": not issue})
        if issue:
            issues.append({"check": "routes", "name": row["name"], "row": n, **issue})
    _electrical(scene, checks, report)
    if "operations" in checks:
        from .mobility import assess

        if not checks["operations"]:
            raise ValueError("Supply at least one operation")
        report["operations"] = []
        for i, scenario in enumerate(checks["operations"]):
            _fields(
                scenario,
                ("root", "mode", "phases"),
                (
                    "auxiliary",
                    "disable",
                    "stock",
                    "sectors",
                    "clearance",
                    "charge",
                    "hydrogen",
                    "end_charge",
                    "end_hydrogen",
                    "ammo_per_mount",
                    "mass",
                    "speed",
                    "stop",
                    "exhaust",
                    "margin",
                    "radius",
                    "friction",
                ),
            )
            if (
                not isinstance(scenario["root"], str)
                or not scenario["root"]
                or not isinstance(scenario["phases"], list)
                or not scenario["phases"]
            ):
                raise ValueError("Supply a root name and list of operating phases")
            result = assess(plans, {}, sdk=sdk, **scenario)
            report["operations"].append(result)
            for problem in result["issues"]:
                issues.append(
                    {
                        "check": "operations",
                        "scenario": i,
                        "root": scenario["root"],
                        **problem,
                    }
                )
    assessed = {r["root"] for r in report.get("operations", [])}
    report["unassessed_roots"] = [p.name for p in plans if p.name not in assessed]
    report["ok"] = not issues
    return report
