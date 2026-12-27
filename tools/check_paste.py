"""Stage a trusted binary and compare SE2's settled server grid after visual review."""

import argparse
import hashlib
import json
import re
import tempfile
from collections import Counter
from pathlib import Path

from gridforge._profile import MANIFEST, cached_for
from gridforge.blueprint import Bridge
from gridforge.project import read
from gridforge.rotation import POSE


def expected(data):
    report = data["report"]
    if (
        data["roots"] != 1
        or len(data["grids"]) != 1
        or report["issues"]
        or report["unknown"]
        or not report["blocks"]
        or report["declared"] != report["blocks"]
        or not {"grid.json.vrb", "snapshot.vrb", ".container-info"}
        <= data["files"].keys()
    ):
        raise ValueError("Paste requires one complete, resolved binary grid")
    blocks = data["grids"][0]["blocks"]
    if len(blocks) != report["blocks"] or any(b["progress"] != 1 for b in blocks):
        raise ValueError("Expected fully built blocks")
    return Counter((b["id"], *b["lower"], *POSE[b["pose"]][:2]) for b in blocks)


def prepare(args):
    manifest = args.blueprint / MANIFEST
    info = read(args.blueprint / ".container-info")["$Value"]["Meta"]
    if not (info.get("BaseMetadata") or {}).get("Title"):
        raise ValueError("Missing SE2 title. Repair with blueprint edit before pasting")
    catalog = args.catalog
    if manifest.is_file() and not catalog:
        catalog = cached_for(read(manifest))
    with tempfile.TemporaryDirectory() as tmp:
        bridge = Bridge(args.game, catalog, Path(tmp))
        profile = bridge.catalog.profile
        if bool(profile) != manifest.is_file():
            raise ValueError("Modded paste requires a matching manifest and profile")
        roots = (
            [profile.roots[m["alias"]].resolve() for m in profile.info["mods"]]
            if profile
            else []
        )
        if roots != [p.resolve().parent for p in args.projects]:
            raise ValueError("Supply the exact profile projects in dependency order")
        bridge.load(args.blueprint, args.stage / "review")
    data = read(args.stage / "review/blueprint.json")
    expected(data)
    if manifest.is_file():
        # Keep the dependency declaration in the private evidence.
        (args.stage / MANIFEST).write_text(
            json.dumps(
                profile.manifest(b["kind"] for b in data["grids"][0]["blocks"]),
                indent=2,
            ),
            encoding="utf-8",
        )


def check(data, label, rows):
    want = expected(data)
    count = want.total()
    events = []
    actual = Counter()
    for line in rows:
        if line.startswith("block "):
            _, key, x, y, z, forward, up = line.split()
            actual[key, int(x), int(y), int(z), forward, up] += 1
        else:
            events.append(line)
    if events != [
        f"empty {label}",
        f"loaded {label} {count}",
        # Zero drag volume places one copy of the bundle. Count individual
        # blocks from the server sample below, independently of this result.
        f"placed {label} 1",
        f"paste sampled {label}",
    ]:
        raise ValueError("Missing or repeated load, placement or server sample")
    if actual != want:
        raise ValueError(f"Missing {want - actual}, unexpected {actual - want}")
    return count


def verify(stage):
    from check_trial import messages

    label = (stage / "Paste.id").read_text().strip()
    if not re.fullmatch(r"GF-Paste-[0-9a-f]{32}", label):
        raise ValueError("Invalid run ID")
    log = stage / "Paste.log"
    with log.open(encoding="utf-8-sig") as stream:
        if not any(f"-start:{label} " in stream.readline() for _ in range(12)):
            raise ValueError("Wrong launch record")
    for frame in (570, 900):
        with (stage / f"{label}-{frame}.png").open("rb") as stream:
            if stream.read(8) != b"\x89PNG\r\n\x1a\n":
                raise ValueError("Invalid capture")
    data = read(stage / "review/blueprint.json")
    for name in ("grid.json.vrb", "snapshot.vrb", ".container-info"):
        file = stage / "review/native" / name
        if hashlib.sha256(file.read_bytes()).hexdigest() != data["files"][name]:
            raise ValueError(f"Input changed: {name}")
    count = check(data, label, messages(log))
    print(
        f"SE2 pasted one grid with {count} matching block identities, cells and orientations."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    stage = sub.add_parser("prepare")
    stage.add_argument("stage", type=Path)
    stage.add_argument("game", type=Path)
    stage.add_argument("blueprint", type=Path)
    stage.add_argument("projects", nargs="*", type=Path)
    stage.add_argument("--catalog", type=Path)
    sub.add_parser("verify").add_argument("stage", type=Path)
    args = parser.parse_args()
    if args.action == "prepare":
        prepare(args)
    else:
        verify(args.stage)
