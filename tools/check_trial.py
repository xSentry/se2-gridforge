"""Recheck one standalone Threshold run from local native evidence."""

import json
import math
import re
import sys
from pathlib import Path


def messages(path):
    rows = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        _, tag, message = line.partition("[GridForge] ")
        if tag:
            if message.startswith("error"):
                raise ValueError(f"{path.name} contains a probe error")
            rows.append(message.strip())
    return rows


def snapshot(rows):
    line = next(row for row in rows if row.startswith("snapshot "))
    pose, paint = line.split(" paint=")
    values = [float(v) for v in re.findall(r"[XYZW]:([^ }]+)", pose)]
    if len(values) != 7 or len(paint.split(",")) != 33:
        raise ValueError("Invalid snapshot")
    return values, paint


def check(before, after):
    spawn = "spawn returned roots=1 blocks=33"
    if before.count(spawn) != 1 or before.count("autosave requested") != 1:
        raise ValueError("Expected one spawn and checkpoint")
    if any(row.startswith("spawn") for row in after) or not {
        "skipped occupied world",
        "reload verified",
    }.issubset(after):
        raise ValueError("Missing reload or duplicate spawn")
    for rows, ticks in (
        (before, (480, 600, 720, 840, 960, 1080, 1200, 1500)),
        (after, (360,)),
    ):
        for tick in ticks:
            power = tick not in (840, 960)
            opened = rows is after or tick in (600, 1200, 1500)
            state = "Open ratio=1" if opened else "Closed ratio=0"
            expected = f"tick={tick} blocks=33 door={state} supplied={power} lights={2 if power else 0}/2"
            if expected not in rows:
                raise ValueError(f"Missing observation: {expected}")
    a, first = snapshot(before)
    b, second = snapshot(after)
    if first != second or not math.dist(a[:3], b[:3]) < 0.001:
        raise ValueError("Paint or position changed on reload")
    if not math.isclose(abs(sum(x * y for x, y in zip(a[3:], b[3:]))), 1, abs_tol=1e-5):
        raise ValueError("Orientation changed on reload")


def verify(stage):
    catalog = json.loads((stage / "catalog.json").read_text(encoding="utf-8"))
    if len(catalog) != 361:
        raise ValueError("Review catalogue changes from SE2 4.1.1.97")
    check(messages(stage / "Threshold.log"), messages(stage / "Reload.log"))
    name = (stage / "Threshold.id").read_text().strip()
    for frame in (440, 570, 900, 1180, 1420):
        with (stage / f"{name}-{frame}.png").open("rb") as stream:
            if stream.read(8) != b"\x89PNG\r\n\x1a\n":
                raise ValueError(f"Invalid frame {frame}")
    print(
        "PASS: 361 prefabs, one 33-block grid, door cycle, power cut, recovery and reload. Inspect captures separately."
    )


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
