"""Recheck one standalone Threshold run from local native evidence."""

import hashlib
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
    entries = [row for row in rows if row.startswith("snapshot ")]
    if len(entries) != 1:
        raise ValueError("Expected exactly one snapshot")
    line = entries[0]
    pose, paint = line.split(" paint=")
    values = [float(v) for v in re.findall(r"[XYZW]:([^ }]+)", pose)]
    if len(values) != 7 or len(paint.split(",")) != 33:
        raise ValueError("Invalid snapshot")
    return values, paint


def check(before, after):
    spawn = "spawn returned roots=1 blocks=33"
    if [r for r in before if r.startswith("spawn")] != [spawn] or before.count(
        "autosave requested"
    ) != 1:
        raise ValueError("Expected one spawn and checkpoint")
    if any(row.startswith("spawn") for row in after) or not {
        "skipped occupied world",
        "reload verified",
    }.issubset(after):
        raise ValueError("Missing reload or duplicate spawn")
    # The simulation can report further complete samples while the launcher
    # closes. Require the exact callback cadence and identical saved state.
    cadence = (360, 480, 600, 720, 840, 960, 1080, 1200, 1500)
    count = after.count("reload verified")
    if (
        len(after) != 1 + 3 * count
        or count > len(cadence)
        or after[0] != "skipped occupied world"
    ):
        raise ValueError("Incomplete reload observations")
    for index, tick in enumerate(cadence[:count]):
        offset = 1 + 3 * index
        if after[offset : offset + 3] != [
            f"tick={tick} blocks=33 door=Open ratio=1 supplied=True lights=2/2",
            after[2],
            "reload verified",
        ]:
            raise ValueError(f"Inconsistent reload observation at {tick}")
    samples = [row for row in before if row.startswith("tick=")]
    observed = [int(row.split()[0].split("=")[1]) for row in samples]
    if observed not in (list(cadence), list(cadence[1:])):
        raise ValueError("Missing, repeated or out-of-order power observations")
    for tick in cadence[1:]:
        power = tick not in (840, 960)
        state = "Open ratio=1" if tick in (600, 1200, 1500) else "Closed ratio=0"
        expected = f"tick={tick} blocks=33 door={state} supplied={power} lights={2 if power else 0}/2"
        if expected not in before:
            raise ValueError(f"Missing observation: {expected}")
    a, first = snapshot(before)
    b, second = snapshot(after[:4])
    if first != second or not math.dist(a[:3], b[:3]) < 0.001:
        raise ValueError("Paint or position changed on reload")
    if not math.isclose(abs(sum(x * y for x, y in zip(a[3:], b[3:]))), 1, abs_tol=1e-5):
        raise ValueError("Orientation changed on reload")


def archive(stage):
    """Match phase IDs, hashes and source revision within one recorded build."""
    meta = json.loads((stage / "manifest.json").read_text(encoding="utf-8"))
    token = meta["run"]
    if (
        meta["build"] != "4.1.1.97"
        or not re.fullmatch("[a-f0-9]{32}", token)
        or not re.fullmatch("[a-f0-9]{40}", meta["revision"])
    ):
        raise ValueError("Unknown build or invalid run identity")
    names = ["catalog.json", "generated/Forge.cs", "generated/Layout_Threshold.cs"]
    for phase in ("Catalog", "Threshold", "Reload"):
        label = f"GF-{phase}-{token}"
        log = stage / f"{phase}.log"
        if (stage / f"{phase}.id").read_text().strip() != label:
            raise ValueError(f"{phase} marker mismatch")
        with log.open(encoding="utf-8-sig") as stream:
            if not any(f"-start:{label} " in stream.readline() for _ in range(12)):
                raise ValueError(f"{phase} log belongs to another run")
        names.append(log.name)
    names.extend(
        f"GF-Threshold-{token}-{frame}.png" for frame in (440, 570, 900, 1180, 1420)
    )
    for name in names:
        if hashlib.sha256((stage / name).read_bytes()).hexdigest() != meta["files"].get(
            name
        ):
            raise ValueError(f"Evidence changed: {name}")
    return meta


def verify(stage):
    meta = archive(stage)
    if "done" not in messages(stage / "Catalog.log"):
        raise ValueError("Missing completed catalogue")
    from gridforge import load_catalog

    catalog = load_catalog(stage / "catalog.json")
    if catalog.build not in (None, meta["build"]) or len(catalog) != 361:
        raise ValueError("Review catalogue changes from SE2 4.1.1.97")
    check(messages(stage / "Threshold.log"), messages(stage / "Reload.log"))
    name = (stage / "Threshold.id").read_text().strip()
    for frame in (440, 570, 900, 1180, 1420):
        with (stage / f"{name}-{frame}.png").open("rb") as stream:
            if stream.read(8) != b"\x89PNG\r\n\x1a\n":
                raise ValueError(f"Invalid frame {frame}")
    print(
        f"REPLAY {meta['revision']}: 361 prefabs, one 33-block grid, door cycle, power cut, recovery and reload. Inspect captures separately."
    )


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
