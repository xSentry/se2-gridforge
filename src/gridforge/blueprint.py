"""Private, offline SE2 interchange. No game launcher or library installer."""

import json
import math
import os
import shutil
import subprocess
import tempfile
from collections import Counter
from hashlib import sha256
from pathlib import Path
from uuid import UUID

from .catalog import fingerprint, load_catalog
from .project import read
from .rotation import POSE


def matrix(q):
    if len(q) != 4:
        raise ValueError("Expected XYZW rotation")
    length = math.hypot(*q)
    if not abs(length - 1) < 1e-4:
        raise ValueError("Invalid native quaternion")
    x, y, z, w = (v / length for v in q)
    return (
        (1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)),
        (2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)),
        (2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)),
    )


def placement(block, entry):
    rows = matrix(block["q"])
    axes = tuple(sum((i + 1) * round(x) for i, x in enumerate(row)) for row in rows)
    pivot = [round(x * 4) for x in block["p"]]
    if len(pivot) != 3 or any(abs(x * 4 - n) > 1e-3 for x, n in zip(block["p"], pivot)):
        raise ValueError("Off-cell pivot")
    if any(abs(x - round(x)) > 1e-4 for row in rows for x in row):
        raise ValueError("Non-cardinal orientation")
    pose = next(k for k, (_, _, a) in POSE.items() if a == axes)
    lower = []
    for p, a in zip(pivot, axes):
        i = abs(a) - 1
        m = entry["min"][i]
        lower.append(p + (m if a > 0 else 1 - m - entry["size"][i]))
    return {"pose": pose, "lower": lower}


def definitions(content, catalog):
    """Refresh identities from installed definitions, never assume dimensions."""
    index, by_id, changed = {}, {}, []
    for group in ("Armors", "Blocks"):
        for path in sorted((content / group).rglob("*_Server.def")):
            data = read(path)["$Value"]
            if "Definition" not in data.get("_entity", {}):
                continue
            key = str(UUID(data["_entity"]["Definition"]))
            source = path.relative_to(content).as_posix()
            by_id.setdefault(key, []).append(source)
            name = path.name.removesuffix("_Server.def")
            if name not in catalog or catalog[name].get("source") != source:
                continue
            if str(UUID(data["Guid"])) != catalog[name]["prefab"]:
                changed.append(name)
                continue
            if key in index:
                raise ValueError(
                    f"Ambiguous server composite for {name} and {index[key]}"
                )
            index[key] = name
    if getattr(catalog, "profile", None):
        for kind, entry in catalog.items():
            if ":" not in kind:
                continue
            key = entry["composite"]
            if key in by_id:
                raise ValueError(f"Ambiguous server composite for {kind}")
            index[key] = kind
            by_id[key] = [kind]
    return index, by_id, sorted(set(catalog) - set(index.values()) | set(changed))


def convert(data, catalog, index, by_id):
    missing, issues = Counter(), Counter()
    poses = Counter()
    for grid in data["grids"]:
        matrix(grid["q"])
        for block in grid["blocks"]:
            key = block["id"]
            if block.get("extension") is None:
                block.pop("extension", None)
            kind = index.get(key)
            block["kind"] = kind
            if not kind:
                missing[key] += 1
                continue
            try:
                block.update(placement(block, catalog[kind]))
                poses[block["pose"]] += 1
            except ValueError as exc:
                issues[str(exc)] += 1
    return {
        "blocks": sum(len(g["blocks"]) for g in data["grids"]),
        "poses": poses,
        "unknown": [
            {"id": k, "count": n, "sources": by_id.get(k, [])}
            for k, n in sorted(missing.items())
        ],
        "issues": issues,
    }


def dump(path, obj):
    with path.open("x", encoding="utf-8") as out:
        json.dump(obj, out, allow_nan=False, ensure_ascii=False, indent=2)


def metadata(folder):
    info = folder / ".container-info"
    if not info.exists():
        return {}
    return read(info)["$Value"]["Meta"]


def display_name(meta):
    current = meta.get("BaseMetadata") or {}
    legacy = meta.get("UserInfo") or {}
    return current.get("Title") or (legacy.get("DisplayName") or {}).get("RawText")


def ensure_title(meta, name=None):
    """SE2 loads the title from BaseMetadata even for a local blueprint."""
    if name is not None:
        name = name.strip()
        if not name:
            raise ValueError("Supply a display name")
    base = meta.get("BaseMetadata")
    if name is None and base and base.get("Title"):
        return
    title = name or display_name(meta)
    if not title:
        raise ValueError("Missing blueprint title. Supply a display name")
    legacy = meta.get("UserInfo")
    if base is None:
        meta["BaseMetadata"] = base = {
            "Description": (legacy or {}).get("Summary") or "",
            "Tags": (legacy or {}).get("Tags") or [],
            "Visiblity": "Private",  # Native UGC field spelling
            "Dependencies": [],
        }
    base["Title"] = title
    if legacy is not None:
        legacy["DisplayName"] = {"RawText": title}


def game_code(version):
    major, minor, patch, build = map(int, version.split("."))
    return (major * 1000000 + minor * 1000 + patch, build)


def execute(cmd):
    proc = subprocess.run(
        cmd, check=False, capture_output=True, text=True, errors="replace"
    )
    if proc.returncode:
        raise ValueError((proc.stderr or proc.stdout).strip()[-1500:])


def audit(game, catalog=None):
    """Compare installed identities without inferring which composites are placeable."""
    from .installation import game_version, identity

    game = game.resolve()
    build = game_version(game)
    key = identity(game, build)
    cached = (
        Path(os.environ.get("LOCALAPPDATA", "."))
        / "GridForge/catalogs"
        / key
        / "catalog.json"
    )
    if catalog is None and cached.is_file():
        catalog = cached
    rows = load_catalog(catalog)
    index, by_id, changed = definitions(game / "GameData/Vanilla/Content", rows)
    return {
        "build": build,
        "catalogue_build": rows.build,
        "matching_cache": cached.is_file()
        and fingerprint(load_catalog(cached)) == fingerprint(rows),
        "matched": len(index),
        "changed": changed,
        "unverified_servers": sorted(
            s for k, v in by_id.items() if k not in index for s in v
        ),
    }


def build_reader(game, temp, key="reader", profile=None):
    content = game / "GameData/Vanilla/Content"
    helper = temp / key
    helper.mkdir()
    for name in ("Bridge.csproj", "Program.cs"):
        shutil.copyfile(Path(__file__).with_name("bridge") / name, helper / name)
    types = {}
    projectiles = list(content.rglob("*Projectile*.def")) if key != "reader" else []
    if profile:
        for index in profile.indices.values():
            projectiles.extend(
                index.content / index.paths[key_]
                for key_, typ in index.types.items()
                if typ
                in ("HitscanProjectileDefinition", "SimulatedProjectileDefinition")
            )
    for path in projectiles:
        obj = read(path)
        kind = obj.get("$Type", "").split(":")[-1]
        if kind.endswith(
            (
                "HitscanProjectileDefinitionObjectBuilder",
                "SimulatedProjectileDefinitionObjectBuilder",
            )
        ):
            types[obj["$Value"]["Guid"]] = kind.removesuffix("ObjectBuilder")
    dump(helper / "types.json", types)
    binary = game / "Game2"
    runtime = read(binary / "SpaceEngineers2.runtimeconfig.json")["runtimeOptions"][
        "tfm"
    ]
    if runtime not in ("net9.0", "net10.0"):
        raise ValueError(f"Unsupported runtime {runtime}")
    execute(
        [
            "dotnet",
            "build",
            helper / "Bridge.csproj",
            "-o",
            helper / "out",
            f"-p:GameDir={binary}",
            f"-p:Playtest={str(runtime == 'net10.0').lower()}",
            f"-p:RestoreSources={helper}",
            "-p:NuGetAudit=false",
        ]
    )
    return ["dotnet", helper / "out/Bridge.dll", binary, helper / "types.json"]


class Bridge:
    """One trusted installation per helper build. Each input gets a fresh process."""

    def __init__(self, game, catalog, temp, *, preview=False):
        from .installation import game_version, identity

        self.game = Path(game).resolve()
        self.version = game_version(self.game)
        self.key = identity(self.game, self.version)
        root = Path(os.environ.get("LOCALAPPDATA", ".")) / "GridForge/catalogs"
        cached = root / self.key / "catalog.json"
        if catalog is None and cached.is_file():
            catalog = cached
        catalog = Path(catalog or os.environ.get("GRIDFORGE_CATALOG", "catalog.json"))
        self.catalog = load_catalog(catalog)
        if (
            self.catalog.profile
            and self.catalog.profile.info["installation"] != self.key
        ):
            raise ValueError("Mod profile belongs to a different installation")
        if self.catalog.build != self.version and not preview:
            raise ValueError(
                f"Catalogue {self.catalog.build} does not match {self.version}. Supply a matching catalogue. No game was started."
            )
        if self.catalog.build != self.version:
            self.status = "preview only, geometry from " + str(self.catalog.build)
        elif self.catalog.profile:
            self.status = (
                "mod profile, " + self.catalog.profile.info["geometry"] + " geometry"
            )
        elif catalog.resolve() == cached.resolve():
            self.status = "matching cache"
        else:
            if catalog.resolve().parent.parent == root.resolve():
                raise ValueError("Stale cached catalogue")
            self.status = "external catalogue, build checked only"
        content = self.game / "GameData/Vanilla/Content"
        self.index, self.sources, changed = definitions(content, self.catalog)
        if changed:
            raise ValueError(f"Stale catalogue entries: {changed}")
        self.cmd = build_reader(self.game, temp, self.key, self.catalog.profile)

    def load(self, folder, target, *, inspect_equipment=False):
        from ._equipment import SIDECAR, equipment, load_annotations
        from ._profile import MANIFEST
        from .installation import identity

        if (folder / MANIFEST).is_file():
            spec = read(folder / MANIFEST)
            if (
                not self.catalog.profile
                or self.catalog.profile.manifest(spec["blocks"]) != spec
            ):
                raise ValueError(
                    "Blueprint mod dependencies differ from selected profile"
                )
        meta = metadata(folder)
        if (meta.get("GameVersion", 0), meta.get("GameBuildNumber", 0)) > game_code(
            self.version
        ):
            raise ValueError("Blueprint is newer than the selected build")
        if target.exists():
            raise ValueError(f"Output already exists: {target}")
        target.parent.mkdir(exist_ok=True, parents=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
            stage = Path(tmp)
            native = stage / "native"
            native.mkdir()
            files = {}
            for name in (
                "grid.json",
                "grid.json.vrb",
                "snapshot.vrb",
                ".container-info",
                "icon.png",
                SIDECAR,
            ):
                if (folder / name).is_file():
                    shutil.copyfile(folder / name, native / name)
                    files[name] = sha256((native / name).read_bytes()).hexdigest()
            if "grid.json" in files and "grid.json.vrb" in files:
                raise ValueError("Ambiguous legacy and binary grids")
            if "grid.json.vrb" in files and "snapshot.vrb" not in files:
                raise ValueError("Missing snapshot.vrb")
            if not {"grid.json.vrb", "grid.json"}.intersection(files):
                raise ValueError("No grid payload found")
            raw = stage / "raw.json"
            rows = load_annotations(native, files)
            extra = stage / "bundle.json"
            command = [*self.cmd, native, raw]
            if rows or inspect_equipment:
                command.extend(["equipment", extra])
            execute(command)
            data = read(raw)
            raw.unlink()
            if not data["grids"] or not any(g["blocks"] for g in data["grids"]):
                raise ValueError("No supported grid builders")
            report = convert(data, self.catalog, self.index, self.sources)
            if (folder / MANIFEST).is_file():
                kinds = (
                    block["kind"] for grid in data["grids"] for block in grid["blocks"]
                )
                if spec != self.catalog.profile.manifest(kinds):
                    raise ValueError("Mod manifest does not describe the imported grid")
            if rows or inspect_equipment:
                details = equipment(read(extra)["$Value"], rows)
                extra.unlink()
                dump(stage / "equipment.json", details)
                report["equipment"] = {k: len(v) for k, v in details.items()}
                report["custom_items"] = len(rows)
            report.update(declared=meta.get("BlockCount"), catalogue=self.status)
            if report["declared"] not in (None, report["blocks"]):
                report["issues"]["Metadata block count differs"] = 1
            if identity(self.game, self.version) != self.key:
                raise ValueError("Installation changed during import")
            if self.catalog.profile:
                data["mod_profile"] = self.catalog.profile.info["id"]
            data.update(
                format="gridforge-blueprint-1",
                build=self.version,
                installation=self.key,
                catalogue=fingerprint(self.catalog),
                files=files,
                report=report,
            )
            dump(stage / "blueprint.json", data)
            stage.rename(target)
        return report


def scene(data, catalog, align=None):
    """Render native transforms without allocating the occupied volume of a ship."""
    from types import SimpleNamespace

    import numpy as np

    catalog = load_catalog(catalog)
    if fingerprint(catalog) != data["catalogue"]:
        raise ValueError("Use the catalogue selected during blueprint import")
    plans = []
    for i, grid in enumerate(data["grids"]):
        rotation = np.array(matrix(grid["q"]))
        parts = []
        for block in grid["blocks"]:
            kind = block["kind"]
            if kind is not None and kind not in catalog:
                raise ValueError(f"Unknown kind {kind}")
            hsv = block["hsv"] or [0, 0, 1, 1]
            pos = rotation @ block["p"] + grid["p"]
            if not np.isfinite(pos).all() or not all(math.isfinite(x) for x in hsv):
                raise ValueError("Invalid native values")
            parts.append(
                SimpleNamespace(
                    kind=kind,
                    origin=pos,
                    rotation=rotation @ matrix(block["q"]),
                    extension=block.get("extension", 0),
                    hsv=hsv[:3],
                )
            )
        plans.append(
            SimpleNamespace(name=f"Grid{i}", parts=parts, progress={}, catalog=catalog)
        )
    if not plans:
        raise ValueError("No native grids")
    if align is not None:
        i, j = align
        if not (0 <= i < len(plans) and 0 <= j < len(plans[i].parts)):
            raise ValueError("Invalid alignment grid or block")
        view = plans[i].parts[j].rotation.T
        for plan in plans:
            for part in plan.parts:
                part.rotation = view @ part.rotation
                part.origin = view @ part.origin
    return plans


def markers():
    from itertools import product

    import numpy as np

    # Octahedron centred on a missing pivot. Size is a visualization convention only.
    v = np.vstack((np.eye(3), -np.eye(3)))
    vertices = np.hstack((v * 0.2, v, np.zeros((6, 2)))).astype("f4")
    indices = np.array(list(product([0, 3], [1, 4], [2, 5])), dtype="u4")
    return [("Missing", vertices, indices)]


def project(data, catalog):
    """Explicit geometry-only conversion. Preserve original HSV in the native scene."""
    from colorsys import hsv_to_rgb

    from .plan import Plan
    from .project import document
    from .render import PAINT

    if len(data["grids"]) != 1 or data["roots"] != 1:
        raise ValueError(
            "A geometry plan requires one grid. Keep the native scene for subgrids."
        )
    motion = data["grids"][0].get("motion")
    if motion not in ("Dynamic", "Static"):
        raise ValueError("Unsupported grid motion. Keep the native scene.")
    plan = Plan("Grid", catalog=catalog, dynamic=motion == "Dynamic")
    if (
        data["catalogue"] != fingerprint(plan.catalog)
        or data["build"] != plan.catalog.build
    ):
        raise ValueError("Matching catalogue required")
    for i, b in enumerate(data["grids"][0]["blocks"]):
        if not b["kind"]:
            raise ValueError(f"Unknown block at row {i}. Keep the native scene.")
        pos = placement(b, plan.catalog[b["kind"]])
        rgb = hsv_to_rgb(*(b["hsv"] or [0, 0, 1])[:3])
        paint = min(PAINT, key=lambda p: math.dist(rgb, hsv_to_rgb(*PAINT[p])))
        plan.put(
            b["kind"],
            *pos["lower"],
            pose=pos["pose"],
            paint=paint,
            progress=b["progress"],
        )
    return document("Imported", [plan])


def select_game(games, meta, build=None):
    from .installation import game_version

    candidates = []
    required = meta.get("GameVersion", 0), meta.get("GameBuildNumber", 0)
    for game in games:
        current = game_version(game)
        if (not build or current == build) and game_code(current) >= required:
            candidates.append((game_code(current), game))
    if not candidates:
        raise ValueError(
            "No compatible installation supplied. Check retail and Playtest versions."
        )
    return min(candidates)[1]


def discover(folders):
    if not folders:
        home = Path(os.environ["APPDATA"])
        folders = [
            home / game / sub
            for game in ("SpaceEngineers2", "SpaceEngineers2_Playtest")
            for sub in ("AppData/Blueprints", "Temp/UGCContentCache/Steam")
        ]
    rows = []
    for path in sorted(
        {
            p.parent.resolve()
            for base in folders
            for p in base.rglob("grid.json*")
            if p.name in ("grid.json", "grid.json.vrb")
        }
    ):
        try:
            meta = metadata(path)
            rows.append(
                {
                    "folder": str(path),
                    "name": display_name(meta) or path.name,
                    "blocks": meta.get("BlockCount"),
                    "version": meta.get("GameVersion"),
                }
            )
        except (ValueError, OSError, KeyError, AttributeError) as exc:
            rows.append({"folder": str(path), "error": str(exc)})
    return rows


def run_blueprint(args):
    if args.action == "items":
        from ._outfit import available_items
        from ._prefabs import Prefabs

        return available_items(Prefabs(args.game, args.sdk))
    if args.action == "list":
        return discover(args.folders)
    if args.action == "catalog":
        return audit(args.game, args.catalog)
    if args.action == "plan":
        layout = project(read(args.file), args.catalog)
        dump(args.output, layout)
        return {
            "output": str(args.output),
            "note": "Geometry only. Colours matched to the nearest preset.",
        }
    with tempfile.TemporaryDirectory() as tmp:
        if args.action == "import":
            game = select_game(args.game, metadata(args.file))
            return Bridge(game, args.catalog, Path(tmp), preview=args.preview).load(
                args.file, args.output, inspect_equipment=args.equipment
            )
        from .blueprint_write import write_native

        return write_native(args, Path(tmp))
