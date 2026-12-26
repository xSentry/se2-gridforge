"""Deterministic duty rehearsal. One time step moves at most one quarter-metre cell."""

from functools import lru_cache
from itertools import combinations

from .engineering import _fields, _route, _Scene, _vec
from .export import validate_roots


def integer(n, low, high):
    if type(n) is not int or not low <= n <= high:
        raise ValueError(f"Expected an integer between {low} and {high}")
    return n


def simulate(plans, checks, scenario, *, replay=None):
    _fields(scenario, ("ticks", "actors"), ("events", "expect"))
    ticks = integer(scenario["ticks"], 1, 10000)
    actors = scenario["actors"]
    if not isinstance(actors, list) or not 1 <= len(actors) <= 32:
        raise ValueError("Supply 1 to 32 actors")
    for field in ("events", "expect"):
        if not isinstance(scenario.get(field, []), list):
            raise ValueError(f"{field} must be an array")  # noqa: TRY004 - CLI input error
    plans = list(plans)
    validate_roots(plans)
    scene = _Scene(plans, checks.get("doors", []))
    issues, traces, sizes, samples = [], {}, {}, {}

    @lru_cache(maxsize=256)
    def route(start, goal, size):
        return _route(scene, {"name": "duty", "points": [start, goal], "size": size})

    def sample_key(row):
        if not isinstance(row["actor"], str) or not row["actor"].strip():
            raise ValueError("Actor references must be strings")
        return row["actor"], integer(row["tick"], 0, ticks)

    events = {}
    for e in scenario.get("events", []):
        _fields(e, ("actor", "tick", "event"))
        key = sample_key(e)
        if key in events or e["event"] not in ("alarm", "clear", "casualty"):
            raise ValueError("Use one alarm, clear or casualty per actor per tick")
        events[key] = e["event"]

    for actor in actors:
        _fields(actor, ("id", "home", "stops"), ("size", "response"))
        name = actor["id"]
        if not isinstance(name, str) or not name.strip() or name in traces:
            raise ValueError("Choose distinct nonempty actor IDs")
        pos = home = _vec(actor["home"])
        size = sizes[name] = _vec(actor.get("size", [3, 8, 3]), size=True)
        if max(size) > 40:
            raise ValueError("Body dimensions exceed 40 cells")
        response = _vec(actor.get("response", home))
        stops = actor["stops"]
        if not isinstance(stops, list) or not 1 <= len(stops) <= 64:
            raise ValueError("Supply 1 to 64 stops per actor")
        jobs = []
        for stop in stops:
            _fields(stop, ("at", "task", "wait"))
            if not isinstance(stop["task"], str) or not stop["task"].strip():
                raise ValueError("Give each stop a task")
            jobs.append(
                (_vec(stop["at"]), stop["task"], integer(stop["wait"], 1, ticks))
            )
        jobs.append((home, "post", 1))
        # Preflight the full loop even when a short trace ends before the return.
        origin = home
        for goal, task, _ in jobs:
            _, failure = route(origin, goal, size)
            if failure:
                issues.append(dict(actor=name, task=task, **failure))
            origin = goal

        trace = traces[name] = []
        index = remaining = 0
        alarm = dead = False
        path = []
        for t in range(ticks + 1):
            event = events.get((name, t))
            if event:
                if (
                    dead
                    or (event == "clear" and not alarm)
                    or (event == "alarm" and alarm)
                ):
                    raise ValueError(f"Invalid {event} for {name} at {t}")
                dead = event == "casualty"
                alarm = event == "alarm"
                path = []
            goal, task, wait = jobs[index]
            if alarm:
                goal, task = response, "respond"
            if dead:
                state, task = "inactive", None
            elif pos == goal:
                state = "alert" if alarm else "work"
                if not alarm:
                    remaining = (remaining or wait) - 1
                    if not remaining:
                        index = (index + 1) % len(jobs)
            else:
                state = "responding" if alarm else "walking"
                if not path:
                    leg, failure = route(pos, goal, size)
                    if failure:
                        issues.append(dict(actor=name, tick=t, task=task, **failure))
                        state = "blocked"
                    else:
                        path = list(reversed(leg[1:]))
            if not trace or (state, task) != (trace[-1]["state"], trace[-1]["task"]):
                trace.append({"tick": t, "state": state, "task": task, "at": list(pos)})
            samples[name, t] = (state, task, pos)
            if state == "blocked":
                break
            if path:
                pos = tuple(path.pop())

    for actor, t in events:
        if actor not in traces:
            raise ValueError(f"Unknown actor {actor}")
    for a, b in combinations(traces, 2):
        for t in range(ticks + 1):
            if (a, t) not in samples or (b, t) not in samples:
                break
            sa, _, pa = samples[a, t]
            sb, _, pb = samples[b, t]
            if "inactive" in (sa, sb):
                break
            overlap = all(
                x < y + h and y < x + w
                for x, y, w, h in zip(pa, pb, sizes[a], sizes[b])
            )
            swap = t and samples[a, t - 1][2] == pb and samples[b, t - 1][2] == pa
            if overlap or swap:
                issues.append(
                    {"code": "traffic", "actors": [a, b], "tick": t, "at": [pa, pb]}
                )
                break
    for test in scenario.get("expect", []):
        _fields(test, ("actor", "tick", "state"), ("task", "at"))
        key = sample_key(test)
        if key[0] not in traces:
            raise ValueError(f"Unknown actor {key[0]}")
        if "at" in test:
            test = {**test, "at": list(_vec(test["at"]))}
        sample = samples.get(key)
        actual = (
            {"state": sample[0], "task": sample[1], "at": list(sample[2])}
            if sample
            else {}
        )
        if any(test[k] != actual.get(k) for k in ("state", "task", "at") if k in test):
            issues.append({"code": "expectation", "expected": test, "actual": actual})
    report = {
        "ok": not issues,
        "model": "offline",
        "ticks": ticks,
        "actors": traces,
        "issues": issues,
    }
    if replay is not None:
        from .shift_view import save

        save(replay, scene, samples, sizes, report)
        report["replay"] = str(replay)
    return report
