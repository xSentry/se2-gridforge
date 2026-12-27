"""Read the static first LOD of a packaged Workshop model in a private helper."""

import json
import os
import tempfile
from pathlib import Path

from .mods import content_path, steam_libraries


def unpack(path):
    import numpy as np

    with path.open("rb") as stream:
        header = json.loads(stream.read(int.from_bytes(stream.read(4), "little")))
        vertices = np.fromfile(stream, dtype="<f4", count=header["count"] * 8).reshape(
            -1, 8
        )
        if not np.isfinite(vertices).all():
            raise ValueError("Invalid vertex data")
        chunks = []
        slots = {}
        for part in header["parts"]:
            name = part["name"]
            slots[name] = part["material"]
            count = part["count"]
            indices = np.fromfile(stream, dtype="<i4", count=count)
            if not count:
                continue
            if (
                len(indices) != count
                or count % 3
                or indices.min() < 0
                or indices.max() >= len(vertices)
            ):
                raise ValueError("Invalid mod model indices")
            used, local = np.unique(indices, return_inverse=True)
            chunks.append((name, vertices[used], local.astype("u4")))
        if stream.read(1):
            raise ValueError("Unexpected trailing mesh data")
    return slots, chunks


def prepare(sdk, plans, cmd=None):
    from .blueprint import build_reader
    from ._profile import batch
    from .installation import identity

    catalog = plans[0].catalog
    profile = catalog.profile
    kinds = {
        b.kind
        for p in plans
        for b in p.parts
        if b.kind and ":" in b.kind and not catalog[b.kind].get("stock")
    }
    if not kinds:
        return
    resources = profile.info["resources"]

    def resource(key):
        if key not in resources:
            raise ValueError(f"No packaged mesh for {key}")
        alias, relative = resources[key]
        return content_path(profile.indices[alias].content, relative)

    if not sdk.geometry_only:
        for index in profile.indices.values():
            for key, definition in index.values.items():
                if "ColorMetalTexture" in definition:
                    sdk.materials[key] = definition
        for key, (_, relative) in resources.items():
            if relative.lower().endswith(".dds"):
                sdk.textures[key] = resource(key)
    with tempfile.TemporaryDirectory() as tmp:
        temp = Path(tmp)
        if cmd is None:
            games = (
                [Path(os.environ["GRIDFORGE_GAME"])]
                if "GRIDFORGE_GAME" in os.environ
                else [
                    lib / "steamapps/common/SpaceEngineers2"
                    for lib in steam_libraries()
                ]
            )
            game = next(
                (
                    g
                    for g in games
                    if (g / "Game2/Game2.Simulation.dll").is_file()
                    and identity(g, catalog.build) == profile.info["installation"]
                ),
                None,
            )
            if not game:
                raise ValueError(
                    "Set GRIDFORGE_GAME to the profile's matching SE2 root"
                )
            cmd = build_reader(game, temp)
        files = sorted({resource(catalog[kind]["resource"]) for kind in kinds})
        requests = [(file, temp / str(i), "mesh") for i, file in enumerate(files)]
        batch(cmd, requests, temp)
        for file, target, _ in requests:
            sdk.packaged[file] = unpack(target)
        for kind in kinds:
            sdk.models[kind] = resource(catalog[kind]["resource"])
    sdk.notes.add(
        "Packaged mod models use static LOD 0. Scripted and moving parts are not simulated."
    )
